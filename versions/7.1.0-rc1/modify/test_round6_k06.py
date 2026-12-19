#!/usr/bin/env python3
"""round6 K06/Modify: maxSizeOfInstructions 裁定と入力側輪郭0保持。

(1) maxSizeOfInstructions はグリフ命令列のみの最大長とし、prep/fpgm
    を算入しない (仕様5.2節の式が規範。5.7.8節の prep 算入は誤り)。
    根拠: OpenType maxp の定義 "Maximum byte count for glyph
    instructions" (maxStackElements が fpgm/prep/グリフを通算すると
    明記するのと対照的)、Standalone fullfont.py の既存算定、実
    フォント (DejaVuSans: グリフ最大534・prep1384・入力 maxSize534)
    の一致。FreeType は maxSize を信頼せず実命令長で確保するため、
    prep 算入は過大申告になるだけで安全側の利点もない。
(2) 入力側の輪郭数0グリフ埋め込み命令 (生 glyf のヘッダ +
    instructionLength + 命令列) は既存命令として保持する。
    fontTools は展開時に捨てるため生バイト列で捕捉し、出力へ
    splice で保存する。解釈できない埋め込みは TH070 で止め、
    黙って捨てない。True# 生成分の追加は従来どおり TH069。
    Replace 空列の明示対象指定のみ明示削除として扱う。
    保持される埋め込み命令は保存されるグリフ命令列として
    maxSizeOfInstructions に算入し、孤立参照判定にも含める。
"""
from __future__ import annotations

import hashlib
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import modify_proto as mp
import vtlib
from fontTools.ttLib import TTFont

SRC = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
RESULTS: list[tuple[str, bool, str]] = []
NOP = b"\x01"  # SVTCA[x]


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def raw_glyph_slice(path: Path, gid: int, num_glyphs: int) -> bytes:
    """生 sfnt から loca 経由でグリフ生データを取り出す。"""
    data = path.read_bytes()
    num_tables = struct.unpack(">H", data[4:6])[0]
    tables = {}
    for i in range(num_tables):
        entry = 12 + 16 * i
        tag = data[entry:entry + 4].decode("latin-1")
        tables[tag] = struct.unpack(">III", data[entry + 4:entry + 16])
    head_off = tables["head"][1]
    loc_format = struct.unpack(
        ">h", data[head_off + 50:head_off + 52])[0]
    loca_off = tables["loca"][1]
    if loc_format == 0:
        loca = [struct.unpack(">H", data[loca_off + 2 * i:
                                          loca_off + 2 * i + 2])[0] * 2
                for i in range(num_glyphs + 1)]
    else:
        loca = [struct.unpack(">I", data[loca_off + 4 * i:
                                          loca_off + 4 * i + 4])[0]
                for i in range(num_glyphs + 1)]
    glyf_off = tables["glyf"][1]
    return data[glyf_off + loca[gid]:glyf_off + loca[gid + 1]]


def make_embedded_font(path: Path, instr: bytes,
                       header: tuple[int, int, int, int] = (0, 0, 0, 0),
                       trailing: bytes = b"",
                       declared_len: int | None = None) -> int:
    """space (輪郭数0) に生埋め込み命令を持つ入力フォントを作る。"""
    font = TTFont(SRC)
    order = font.getGlyphOrder()
    space_gid = order.index(font.getBestCmap()[0x20])
    raw = struct.pack(">hhhhh", 0, *header) + struct.pack(
        ">H", len(instr) if declared_len is None else declared_len) \
        + instr + trailing
    raw += b"\0" * ((4 - len(raw) % 4) % 4)
    glyph = font["glyf"][order[space_gid]]
    glyph.compile = lambda glyfTable, recalcBBoxes=True, \
        boundsDone=None, raw=raw: raw
    font.save(str(path))
    return space_gid


def checksum_ok(path: Path) -> bool:
    data = path.read_bytes()
    padded = data + b"\0" * ((4 - len(data) % 4) % 4)
    total = 0
    for i in range(0, len(padded), 4):
        total = (total + struct.unpack(">I", padded[i:i + 4])[0]) \
            & 0xFFFFFFFF
    return total == 0xB1B0AFBA


def main() -> int:
    src = Path(SRC)
    src_hash = hashlib.sha256(src.read_bytes()).hexdigest()
    font = TTFont(SRC)
    order = font.getGlyphOrder()
    space_gid = order.index(font.getBestCmap()[0x20])
    a_gid = order.index(font.getBestCmap()[0x41])
    prep_len = len(font["prep"].program.getBytecode())
    fpgm_len = len(font["fpgm"].program.getBytecode())
    glyph_max = max(
        len(font["glyf"][name].program.getBytecode())
        for name in order if hasattr(font["glyf"][name], "program"))
    check("前提 prep はグリフ最大より長い (算入有無で値が変わる)",
          prep_len > glyph_max,
          f"(prep={prep_len} fpgm={fpgm_len} glyph_max={glyph_max} "
          f"入力maxSize={font['maxp'].maxSizeOfInstructions})")
    check("前提 入力 maxSize はグリフ最大と一致する",
          font["maxp"].maxSizeOfInstructions == glyph_max)

    tmp = Path(tempfile.mkdtemp(prefix="modify-round6-k06-test-"))
    seq = 0

    def run(inp, config, payload, expect_code=None, label=""):
        nonlocal seq
        seq += 1
        out = tmp / f"out{seq}.ttf"
        try:
            mp.modify_file(inp, out, config, payload)
        except mp.ModifyError as e:
            check(label, expect_code is not None
                  and e.code == expect_code and not out.exists(),
                  f"({e.code}: {e.message}; out_exists={out.exists()})")
            return None
        except Exception as e:  # noqa: BLE001
            check(label, False,
                  f"(想定外例外 {type(e).__name__}: {e})")
            return None
        check(label, expect_code is None and out.exists(),
              f"(成功; 期待={expect_code})")
        return out if expect_code is None else None

    # --- (1) maxSize: prep/fpgm を算入しない ---
    out = run(src, mp.ModifyConfig(), mp.Payload(),
              label="無変更 Modify が成功する")
    if out is not None:
        f2 = TTFont(str(out))
        check("maxSize はグリフ最大 (prep1384 を算入しない)",
              f2["maxp"].maxSizeOfInstructions == glyph_max,
              f"(maxSize={f2['maxp'].maxSizeOfInstructions} "
              f"glyph_max={glyph_max} prep={prep_len})")
        check("無変更 Modify の全体チェックサムが正しい",
              checksum_ok(out))

    # prep を大きく追加しても maxSize はグリフ最大のまま
    out = run(src, mp.ModifyConfig(),
              mp.Payload(prep=NOP * 5000),
              label="prep 5000B 追加 Modify が成功する")
    if out is not None:
        f2 = TTFont(str(out))
        new_prep = len(f2["prep"].program.getBytecode())
        check("prep 追加後も maxSize はグリフ最大のまま",
              new_prep > 5000
              and f2["maxp"].maxSizeOfInstructions == glyph_max,
              f"(prep={new_prep} "
              f"maxSize={f2['maxp'].maxSizeOfInstructions})")

    # fpgm を大きく追加しても同様
    out = run(src, mp.ModifyConfig(),
              mp.Payload(fpgm=NOP * 5000),
              label="fpgm 5000B 追加 Modify が成功する")
    if out is not None:
        f2 = TTFont(str(out))
        new_fpgm = len(f2["fpgm"].program.getBytecode())
        check("fpgm 追加後も maxSize はグリフ最大のまま",
              new_fpgm > 5000
              and f2["maxp"].maxSizeOfInstructions == glyph_max,
              f"(fpgm={new_fpgm} "
              f"maxSize={f2['maxp'].maxSizeOfInstructions})")

    # グリフ命令が prep より長ければその長さになる
    out = run(src, mp.ModifyConfig(
                  components={"glyph_instr": "replace"}),
              mp.Payload(glyph_instr={a_gid: NOP * 6000}),
              label="A 6000B Replace が成功する")
    if out is not None:
        f2 = TTFont(str(out))
        check("maxSize は最長グリフ命令 6000",
              f2["maxp"].maxSizeOfInstructions == 6000,
              f"(maxSize={f2['maxp'].maxSizeOfInstructions})")

    # --- (2) 入力側輪郭0埋め込み命令の保持 ---
    instr = NOP * 6000
    embedded_src = tmp / "embedded.ttf"
    gid = make_embedded_font(embedded_src, instr,
                             header=(10, -20, 30, 40))
    check("前提 埋め込み入力の space 生データに命令列がある",
          gid == space_gid
          and raw_glyph_slice(embedded_src, space_gid, len(order))
          .rstrip(b"\0").endswith(instr))
    opened = mp.open_input(embedded_src)
    check("open_input が埋め込み命令を捕捉する",
          opened._ts_zero_contour_instr.get(space_gid, b"")[12:] == instr)
    check("埋め込み命令は孤立参照判定に見える",
          mp.has_existing_instructions(
              opened, set(range(len(order))) - {space_gid})
          and not mp.has_existing_instructions(
              opened, set(range(len(order)))))

    out = run(embedded_src, mp.ModifyConfig(), mp.Payload(),
              label="埋め込み入力の無変更 Modify が成功する")
    if out is not None:
        raw_out = raw_glyph_slice(out, space_gid, len(order))
        expected = struct.pack(">hhhhh", 0, 10, -20, 30, 40) \
            + struct.pack(">H", len(instr)) + instr
        check("埋め込み命令列とヘッダがそのまま保持される",
              raw_out.rstrip(b"\0") == expected,
              f"(raw_len={len(raw_out)} expected_len={len(expected)})")
        f2 = TTFont(str(out))
        check("保持された埋め込み命令は maxSize に算入される",
              f2["maxp"].maxSizeOfInstructions == len(instr),
              f"(maxSize={f2['maxp'].maxSizeOfInstructions})")
        check("保持出力の全体チェックサムが正しい", checksum_ok(out))
        for binary in ("ftrun", "ftrun2121"):
            vtlib.FTRUN = str(Path(__file__).parent.parent
                              / "kit" / "patched" / binary)
            result, _ = vtlib.run(str(out), ppem=32, interp=35,
                                  flags=vtlib.NOAUTO | 0x80,
                                  gids=(space_gid,))
            check(f"保持出力が FreeType {binary} pedantic で err=0",
                  result[0]["err"] == 0, f"({result[0]})")
        # 再入力しても保持が続く (往復)
        out2 = run(out, mp.ModifyConfig(), mp.Payload(),
                   label="保持出力の再 Modify が成功する")
        if out2 is not None:
            check("往復後も埋め込み命令列が保持される",
                  raw_glyph_slice(out2, space_gid, len(order))
                  .rstrip(b"\0") == expected)

    # 他グリフへの追加と併存する
    out = run(embedded_src, mp.ModifyConfig(),
              mp.Payload(glyph_instr={a_gid: NOP * 10}),
              label="他グリフ追加と埋め込み保持が併存する")
    if out is not None:
        check("他グリフ追加後も埋め込み命令列が保持される",
              raw_glyph_slice(out, space_gid, len(order))
              .rstrip(b"\0").endswith(instr))

    # True# 追加分は従来どおり TH069 (保持と生成禁止は別)
    run(embedded_src, mp.ModifyConfig(
            components={"glyph_instr": "keep-append"}),
        mp.Payload(glyph_instr={space_gid: NOP}), mp.TH069,
        "埋め込みありでも Keep+Append 追加は TH069")
    run(embedded_src, mp.ModifyConfig(
            components={"glyph_instr": "replace"}),
        mp.Payload(glyph_instr={space_gid: NOP}), mp.TH069,
        "埋め込みありでも Replace 非空は TH069")

    # Replace 空列の明示対象指定は明示削除
    out = run(embedded_src, mp.ModifyConfig(
                  components={"glyph_instr": "replace"}),
              mp.Payload(glyph_instr={space_gid: b""}),
              label="Replace 空列の明示指定は受理される (明示削除)")
    if out is not None:
        check("明示削除後は space 生データが空になる",
              raw_glyph_slice(out, space_gid, len(order)) == b"")
        f2 = TTFont(str(out))
        check("明示削除後の maxSize はグリフ最大に戻る",
              f2["maxp"].maxSizeOfInstructions == glyph_max,
              f"(maxSize={f2['maxp'].maxSizeOfInstructions})")

    # fpgm/cvt 置換時の非対象埋め込み命令は、参照の無さを静的証明
    # できれば保持して受理する (仕様5.7.6.1、コンパイラ第二弾 B)。
    # ここの埋め込みは SVTCA[x] のみで旧 FDEF/CVT/Storage を参照
    # しないため、全グリフ対象 + space 非対象でも成功し、埋め込みは
    # そのまま保持される。参照あり (CALL 等) の埋め込みが TH073 に
    # なることは test_compiler2_replace.py の合成ケースで固定する
    # (埋め込み経路も同じ _retained_chunks を通る)。
    all_targets = {i: b"" for i in range(len(order))
                   if font["glyf"][order[i]].numberOfContours != 0}
    out = run(embedded_src, mp.ModifyConfig(
            components={"fpgm": "replace", "prep": "replace",
                        "cvt": "replace", "glyph_instr": "replace"}),
        mp.Payload(glyph_instr=all_targets), None,
        "参照なし埋め込みは fpgm/cvt 置換でも保持して受理")
    if out is not None:
        check("置換後も参照なし埋め込みが保持される",
              raw_glyph_slice(out, space_gid, len(order))
              .rstrip(b"\0").endswith(instr)
              and checksum_ok(out))

    # 32,768B 超の埋め込み命令も保持する (instructionLength は uint16)
    big_instr = NOP * 40000
    big_src = tmp / "embedded-big.ttf"
    make_embedded_font(big_src, big_instr)
    out = run(big_src, mp.ModifyConfig(), mp.Payload(),
              label="40000B 埋め込み入力の Modify が成功する")
    if out is not None:
        check("40000B 埋め込み命令列が保持される",
              raw_glyph_slice(out, space_gid, len(order))
              .rstrip(b"\0").endswith(big_instr))
        f2 = TTFont(str(out))
        check("40000B 埋め込みは maxSize=40000",
              f2["maxp"].maxSizeOfInstructions == 40000,
              f"(maxSize={f2['maxp'].maxSizeOfInstructions})")

    # 命令長0のヘッダのみは保持対象なしとして正規化する (命令なし)
    empty_src = tmp / "embedded-empty.ttf"
    make_embedded_font(empty_src, b"", header=(10, -20, 30, 40))
    out = run(empty_src, mp.ModifyConfig(), mp.Payload(),
              label="命令長0ヘッダのみの入力 Modify が成功する")
    if out is not None:
        check("命令長0は空グリフへ正規化される",
              raw_glyph_slice(out, space_gid, len(order)) == b"")

    # 解釈できない埋め込みは黙って捨てず TH070
    truncated_src = tmp / "embedded-truncated.ttf"
    make_embedded_font(truncated_src, NOP * 4, declared_len=100)
    try:
        mp.open_input(truncated_src)
        check("命令長が範囲を超える埋め込みは TH070", False,
              "(エラーにならなかった)")
    except mp.ModifyError as e:
        check("命令長が範囲を超える埋め込みは TH070",
              e.code == mp.TH070, f"({e.code}: {e.message})")

    trailing_src = tmp / "embedded-trailing.ttf"
    make_embedded_font(trailing_src, NOP * 4, trailing=b"\x01\x02")
    try:
        mp.open_input(trailing_src)
        check("命令列後の非ゼロ余分バイトは TH070", False,
              "(エラーにならなかった)")
    except mp.ModifyError as e:
        check("命令列後の非ゼロ余分バイトは TH070",
              e.code == mp.TH070, f"({e.code}: {e.message})")

    check("入力ファイル不変",
          hashlib.sha256(src.read_bytes()).hexdigest() == src_hash)

    fails = [r for r in RESULTS if not r[1]]
    print(f"{'FAIL' if fails else 'PASS'} round6-k06 "
          f"({len(RESULTS) - len(fails)}/{len(RESULTS)})")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
