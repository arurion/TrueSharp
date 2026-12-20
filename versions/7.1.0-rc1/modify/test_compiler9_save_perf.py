#!/usr/bin/env python3
"""Compiler round 9 (save performance): result-invariant speedups.

Verifies the three changes in reports/compiler9-save-perf.md keep
results identical:
- _fast_expand_simple_glyph / _fast_compile_coordinates produce
  exactly the glyph state and bytes fontTools Glyph.expand /
  Glyph.compileCoordinates produce, for every glyph of Sazanami
  Gothic (13,584 glyphs, real CJK glyf; verification use only) and
  DejaVu Sans (composite/instruction heavy), plus synthetic edge
  shapes.  Non-target shapes fall back untouched.
- _save_font_preserving_table_order writes byte-identical output
  to font.save(reorderTables=False) in one pass, including table
  addition/deletion, metrics/kerning/gasp cases; unsupported
  premises fall back without writing.
- _checksum_mismatches_cached is content-addressed: repeat opens
  of identical bytes do not recompute, changed bytes do, and the
  allow_checksum_mismatch decision stays per-call.
- Full pipeline output SHA-256 matches the pre-change anchor
  (compiler8) and a stock-compile reference implementation.

Counts are this suite only; not added to acceptance 31.
Not a GA/freeze/completion/performance-guarantee declaration.
"""
from __future__ import annotations

import hashlib
import struct
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
WORKSPACE = ROOT.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "kit" / "patched"))
import modify_proto as mp  # noqa: E402
import source as msrc  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402
from fontTools.ttLib.tables._g_l_y_f import Glyph  # noqa: E402

SAZANAMI = (WORKSPACE / "projects/github-review/OpenSyobonAction"
            / "res/sazanami-gothic.ttf")
DEJAVU = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
# compiler8 実測アンカー (高速化前の出力と同一であること)。
# compiler57 旧期待追随: Sazanami の hhea.minRightSideBearing
# 宣言 -51 はグリフヘッダ bbox 基準の実態 -53 (copyright /
# registered のヘッダが座標より左右1ずつ広い) を包含しておらず、
# head/hhea 宣言修復で -53 へ広がるためアンカーを更新した
# (変化は同欄とチェックサムのみ。期待の緩和ではない)。
EXTREMES_KANJI_SHA256 = (
    "755a4630cc12fac97bc0009807ff88a4638412bf5f686e64154994bad36a4748")
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append(bool(cond))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def glyph_signature(glyph):
    """展開後状態の署名 (高速展開と従来展開の同一性照合用)。"""
    coords = getattr(glyph, "coordinates", None)
    flags = getattr(glyph, "flags", None)
    program = getattr(glyph, "program", None)
    components = getattr(glyph, "components", None)
    return (
        glyph.numberOfContours,
        getattr(glyph, "xMin", None), getattr(glyph, "yMin", None),
        getattr(glyph, "xMax", None), getattr(glyph, "yMax", None),
        tuple(getattr(glyph, "endPtsOfContours", ())),
        bytes(flags) if flags is not None else None,
        tuple(coords) if coords is not None else None,
        program.getBytecode() if program is not None else None,
        tuple((c.glyphName, c.flags) for c in components)
        if components is not None else None,
    )


def all_glyphs_fast_vs_stock(path, label, min_fast):
    """全グリフで高速展開の状態・高速コンパイルのバイト列を照合。"""
    stock_font = TTFont(str(path), lazy=True, recalcBBoxes=False)
    stock_glyf = stock_font["glyf"]
    stock_sig = {}
    stock_compile = {}
    for name in stock_font.getGlyphOrder():
        glyph = stock_glyf[name]
        stock_sig[name] = glyph_signature(glyph)
        stock_compile[name] = glyph.compile(stock_glyf, False)
    stock_font.close()

    font = TTFont(str(path), lazy=True, recalcBBoxes=False)
    glyf = font["glyf"]
    fast = fallback = untouched = 0
    sig_mismatch = compile_mismatch = 0
    for name in font.getGlyphOrder():
        glyph = glyf.glyphs[name]
        raw_before = glyph.__dict__.get("data")
        if mp._fast_expand_simple_glyph(glyph):
            fast += 1
            if glyph_signature(glyph) != stock_sig[name]:
                sig_mismatch += 1
            header = struct.pack(
                ">hhhhh", glyph.numberOfContours, glyph.xMin,
                glyph.yMin, glyph.xMax, glyph.yMax)
            if header + mp._fast_compile_coordinates(glyph) \
                    != stock_compile[name]:
                compile_mismatch += 1
        else:
            fallback += 1
            # 対象外では glyph を一切変更していないこと。
            if glyph.__dict__.get("data") is raw_before:
                untouched += 1
            glyph = glyf[name]  # 従来展開
            if glyph_signature(glyph) != stock_sig[name]:
                sig_mismatch += 1
    check(f"{label}: fast expand state == stock (all glyphs)",
          sig_mismatch == 0 and fast >= min_fast,
          f"fast={fast} fallback={fallback} mismatch={sig_mismatch}")
    check(f"{label}: fast compile bytes == stock (fast glyphs)",
          compile_mismatch == 0, f"mismatch={compile_mismatch}")
    check(f"{label}: fallback leaves glyph untouched",
          untouched == fallback, f"untouched={untouched}/{fallback}")
    font.close()
    return fast, fallback


def raw_simple_glyph(deltas, on_curve=None, extra_flags=None,
                     instr=b"", trailing=b"", noncanonical=False):
    """合成単純グリフ生データ。deltas は (dx, dy) 列、1輪郭。"""
    n = len(deltas)
    flags = bytearray()
    xs = bytearray()
    ys = bytearray()
    for i, (dx, dy) in enumerate(deltas):
        flag = 0x01 if on_curve is None or on_curve[i] else 0x00
        if extra_flags:
            flag |= extra_flags[i]
        if noncanonical and dx == 0:
            flag |= 0x02 | 0x10  # short 0 (正規形は same のみ)
            xs.append(0)
        elif dx == 0:
            flag |= 0x10
        elif noncanonical and -255 <= dx <= 255:
            xs += struct.pack(">h", dx)  # int16 (正規形は short)
        elif -255 <= dx <= 255:
            flag |= 0x02
            if dx > 0:
                flag |= 0x10
                xs.append(dx)
            else:
                xs.append(-dx)
        else:
            xs += struct.pack(">h", dx)
        if dy == 0:
            flag |= 0x20
        elif -255 <= dy <= 255:
            flag |= 0x04
            if dy > 0:
                flag |= 0x20
                ys.append(dy)
            else:
                ys.append(-dy)
        else:
            ys += struct.pack(">h", dy)
        flags.append(flag)
    header = struct.pack(">hhhhh", 1, -100, -100, 100, 100)
    return (header + struct.pack(">H", n - 1)
            + struct.pack(">H", len(instr)) + instr
            + bytes(flags) + bytes(xs) + bytes(ys) + trailing)


def synthetic_cases():
    cases = [
        ("delta extremes",
         raw_simple_glyph([(0, 0), (1, -1), (255, -255), (-255, 255),
                           (256, -256), (-256, 256), (32767, -32768),
                           (-32768, 32767)]), True),
        ("noncanonical encodings",
         raw_simple_glyph([(0, 5), (5, 0), (-5, -5), (0, 0)],
                          noncanonical=True), True),
        ("reserved flag bits",
         raw_simple_glyph([(10, 10), (-10, 0)],
                          extra_flags=[0xC0, 0x40]), True),
        ("off-curve points",
         raw_simple_glyph([(10, 0), (0, 10), (-10, -10)],
                          on_curve=[True, False, True]), True),
        ("trailing excess bytes",
         raw_simple_glyph([(10, 10), (-10, -10)],
                          trailing=b"\0\0\0\0\0"), True),
        ("instruction present (fallback)",
         raw_simple_glyph([(10, 10)], instr=b"\x01"), False),
        ("instruction length >= 32768 (fallback)",
         struct.pack(">hhhhh", 1, 0, 0, 1, 1) + struct.pack(">H", 0)
         + struct.pack(">H", 0x8000) + b"\x01" * 4, False),
        ("truncated coordinates (fallback)",
         raw_simple_glyph([(1000, 1000), (1000, 1000)])[:-3], False),
        ("zero contour (fallback)",
         struct.pack(">hhhhh", 0, 0, 0, 0, 0), False),
        ("composite (fallback)",
         struct.pack(">hhhhh", -1, 0, 0, 10, 10)
         + struct.pack(">HHhh", 0x0001, 5, 0, 0), False),
        ("empty (fallback)", b"", False),
    ]
    # repeat フラグが 255 を超える同一フラグ列 (300点、dx=dy=0)。
    header = struct.pack(">hhhhh", 1, 0, 0, 0, 0)
    repeat_raw = (header + struct.pack(">H", 299) + b"\0\0"
                  + bytes([0x31 | 0x08, 255, 0x31 | 0x08, 43]))
    cases.append(("repeat run 300 points", repeat_raw, True))
    # フラグ過剰 (点数より多い repeat)。
    overrun_raw = (header + struct.pack(">H", 2) + b"\0\0"
                   + bytes([0x31 | 0x08, 10]))
    cases.append(("flag overrun (fallback)", overrun_raw, False))

    for label, raw, want_fast in cases:
        glyph = Glyph(raw)
        data_before = glyph.__dict__.get("data")
        got_fast = mp._fast_expand_simple_glyph(glyph)
        if want_fast:
            stock = Glyph(raw)
            stock.expand(None)
            stock_sig = glyph_signature(stock)
            stock_bytes = stock.compile(None, False)
            ok = (got_fast and glyph_signature(glyph) == stock_sig
                  and struct.pack(">hhhhh", glyph.numberOfContours,
                                  glyph.xMin, glyph.yMin, glyph.xMax,
                                  glyph.yMax)
                  + mp._fast_compile_coordinates(glyph) == stock_bytes)
        else:
            ok = (not got_fast
                  and glyph.__dict__.get("data") is data_before)
        check(f"synthetic: {label}", ok, f"fast={got_fast}")


def reference_modify_file(input_path, output_path, config, payload):
    """高速化前の書出経路 (従来展開相当の状態 + stock save)。

    apply_modify 自体は高速展開を使うが、展開後状態は従来と同一
    (all_glyphs_fast_vs_stock で照合) であり、保存は高速
    コンパイルを差し替えず font.save(reorderTables=False) を使う。
    """
    font = mp.open_input(
        input_path,
        allow_checksum_mismatch=config.allow_checksum_mismatch)
    for tag in ("head", "maxp", "glyf", "fpgm", "prep", "cvt ", "gasp"):
        if tag in font:
            _ = font[tag]
    extra = []
    if payload.metrics:
        extra += ["hmtx", "hhea"]
    if payload.kerning:
        extra += ["GPOS", "kern"]
    for tag in extra:
        if tag in font:
            _ = font[tag]
    plan = mp.make_plan(font, config, payload)
    mp.apply_modify(font, config, payload, plan)
    font.save(str(output_path), reorderTables=False)
    font.close()


def pipeline_case(label, input_path, config, payload, tmp):
    out_fast = tmp / f"{label}-fast.ttf"
    out_ref = tmp / f"{label}-ref.ttf"
    mp.modify_file(input_path, out_fast, config, payload)
    reference_modify_file(input_path, out_ref, config, payload)
    fast_bytes = out_fast.read_bytes()
    ref_bytes = out_ref.read_bytes()
    check(f"pipeline SHA-256 identical: {label}",
          fast_bytes == ref_bytes,
          f"sha256={hashlib.sha256(fast_bytes).hexdigest()[:16]} "
          f"size={len(fast_bytes)}")


def main():
    check("Sazanami Gothic present", SAZANAMI.is_file(), str(SAZANAMI))
    check("DejaVu Sans present", DEJAVU.is_file(), str(DEJAVU))
    if not (SAZANAMI.is_file() and DEJAVU.is_file()):
        print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
        return 1

    all_glyphs_fast_vs_stock(SAZANAMI, "Sazanami", min_fast=13000)
    all_glyphs_fast_vs_stock(DEJAVU, "DejaVu", min_fast=2000)
    synthetic_cases()

    # 高速コンパイルの前提崩れでは従来実装へ落ちて同一バイト列。
    glyph = Glyph(raw_simple_glyph([(10, 10), (-10, -10)]))
    assert mp._fast_expand_simple_glyph(glyph)
    from fontTools.ttLib.tables import ttProgram
    prog = ttProgram.Program()
    prog.fromBytecode(b"\x01")
    glyph.program = prog
    check("fast compile fallback: program present",
          mp._fast_compile_coordinates(glyph)
          == Glyph.compileCoordinates(glyph))
    prog.fromBytecode(b"")
    glyph.coordinates[0] = (10.5, -10.5)  # otRound 境界
    check("fast compile rounding == stock toInt",
          mp._fast_compile_coordinates(glyph)
          == Glyph.compileCoordinates(glyph))

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        # 新規テーブル追加 (fpgm/prep/cvt/kern) + metrics + gasp
        # replace + 対象グリフ命令を Sazanami 全量で一括照合。
        font = mp.open_input(SAZANAMI)
        gid_kanji = mp.resolve_glyph(font, name="uni6F22")
        gid_ji = mp.resolve_glyph(font, name="uni5B57")
        font.close()
        pipeline_case(
            "sazanami-add-tables", SAZANAMI,
            mp.ModifyConfig(components={"gasp": "replace"}),
            mp.Payload(
                fpgm=bytes([0xB0, 0, 0x2C, 0x2D]),
                prep=bytes([0x01]), cvt=[100, -200],
                glyph_instr={gid_kanji: bytes([0x01, 0xB0, 0, 0x2F])},
                gasp=[(9, 15), (65535, 15)],
                metrics={gid_kanji: (1024, 10)},
                kerning=[(gid_kanji, gid_ji, -20)],
                new_functions=1, new_storage=4),
            tmp)
        # DejaVu: 既存 fpgm/prep/cvt への keep-append + metrics/
        # kerning/gasp。
        font = mp.open_input(DEJAVU)
        gid_a = mp.resolve_glyph(font, unicode_cp=0x41)
        gid_v = mp.resolve_glyph(font, unicode_cp=0x56)
        probe = mp.make_plan(
            font, mp.ModifyConfig(),
            mp.Payload(new_functions=1, new_storage=4, cvt=[100, 200]))
        font.close()
        pipeline_case(
            "dejavu-keep-append", DEJAVU,
            mp.ModifyConfig(components={"gasp": "replace"}),
            mp.Payload(
                fpgm=bytes([0xB0, probe.base_fdef, 0x2C, 0x2D]),
                prep=bytes([0x01]), cvt=[100, 200],
                glyph_instr={gid_a: bytes([0x01, 0xB0, 0, 0x2F])},
                gasp=[(65535, 15)],
                metrics={gid_a: (1400, 5)},
                kerning=[(gid_a, gid_v, -80)],
                new_functions=1, new_storage=4),
            tmp)
        # DejaVu: gasp テーブル削除 (replace + 空リスト)。
        pipeline_case(
            "dejavu-gasp-delete", DEJAVU,
            mp.ModifyConfig(components={"gasp": "replace"}),
            mp.Payload(glyph_instr={gid_a: bytes([0x01])}, gasp=[]),
            tmp)

        # 1パス保存の前提崩れでは書かずに False (従来 save へ)。
        font = mp.open_input(DEJAVU)
        _ = font["glyf"]
        font.recalcTimestamp = True
        out = tmp / "fallback.ttf"
        check("single-pass save fallback: recalcTimestamp",
              mp._save_font_preserving_table_order(font, out) is False
              and not out.exists())
        font.recalcTimestamp = False
        font.flavor = "woff"
        check("single-pass save fallback: flavor",
              mp._save_font_preserving_table_order(font, out) is False
              and not out.exists())
        font.flavor = None
        check("single-pass save accepted: plain font",
              mp._save_font_preserving_table_order(font, out) is True
              and out.is_file())
        font.close()

        # チェックサムキャッシュ: 内容アドレスで再計算を省く。
        mp._CHECKSUM_MISMATCH_CACHE.clear()
        calls = []
        original = mp.checksum_mismatches

        def counting(data):
            calls.append(len(data))
            return original(data)

        mp.checksum_mismatches = counting
        try:
            f1 = mp.open_input(DEJAVU)
            f1.close()
            f2 = mp.open_input(DEJAVU)
            f2.close()
            check("checksum cache: repeat open does not recompute",
                  len(calls) == 1, f"calls={len(calls)}")
            mutated = bytearray(DEJAVU.read_bytes())
            mutated[-1] ^= 0xFF  # 末尾テーブルのチェックサム不一致化
            mutated_path = tmp / "mutated.ttf"
            mutated_path.write_bytes(bytes(mutated))
            f3 = mp.open_input(mutated_path,
                               allow_checksum_mismatch=True)
            f3.close()
            check("checksum cache: changed content recomputes",
                  len(calls) == 2, f"calls={len(calls)}")
            try:
                mp.open_input(mutated_path)
                raised = None
            except mp.ModifyError as e:
                raised = e.code
            check("checksum cache: mismatch decision stays per-call",
                  raised == mp.TH070 and len(calls) == 2,
                  f"code={raised} calls={len(calls)}")
            for i in range(6):
                variant = bytearray(DEJAVU.read_bytes())
                variant[-1 - i] ^= 0x01
                variant_path = tmp / f"variant{i}.ttf"
                variant_path.write_bytes(bytes(variant))
                fv = mp.open_input(variant_path,
                                   allow_checksum_mismatch=True)
                fv.close()
            check("checksum cache: bounded size",
                  len(mp._CHECKSUM_MISMATCH_CACHE) <= 4,
                  f"entries={len(mp._CHECKSUM_MISMATCH_CACHE)}")
        finally:
            mp.checksum_mismatches = original
            mp._CHECKSUM_MISMATCH_CACHE.clear()

        # 全量パイプラインのアンカー (compiler8 と同一 SHA-256)。
        body = " ".join(
            f"Contour[{i}].Extremes.{side}.AlignToGrid();"
            for i in range(7) for side in ("Left", "Top"))
        out = tmp / "anchor.ttf"
        msrc.modify_source(SAZANAMI, out, mp.ModifyConfig(),
                           f'glyph("uni6F22") {{ {body} }}')
        digest = hashlib.sha256(out.read_bytes()).hexdigest()
        check("pipeline anchor SHA-256 (compiler8)",
              digest == EXTREMES_KANJI_SHA256, digest[:16])

    print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
    return 0 if all(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
