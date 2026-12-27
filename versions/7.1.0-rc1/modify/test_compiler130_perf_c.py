#!/usr/bin/env python3
"""Compiler130 系統C (性能): 結果不変の高速化の検証。

reports/compiler130-perf-c.md の4件が結果を変えないことを確かめる:
- _check_glyph_compile の type が Glyph のグリフに対するクラス側
  判定の呼出内保持 (影・Glyph 自体への差し替え・None 代入・削除・
  サブクラス上書き・内部影の扱いが従来どおりであること)。
- _collect_orphan_references の blocked 集合の件数化
  (旧来の全チャンク和集合と、FDEF バイトのあるチャンクでは
  完全一致し、無いチャンクでは読まれない空集合であること)。
- _scan_fdef_ids / _scan_constant_resources の内容アドレス保持
  (保持なし版と同一結果、ids の複製、鍵にできない型の素通し、
  上限)。
- _fast_compile_coordinates の zip 読み (stock と同一バイト列、
  繰り返し・大デルタ・負の小数座標・余分な座標・短い座標列)。
- 全量パイプライン出力 SHA-256 が高速化前のアンカーと同一。

Counts are this suite only; not added to acceptance 31.
Not a GA/freeze/completion/performance-guarantee declaration.
"""
from __future__ import annotations

import hashlib
import sys
import tempfile
import types
from array import array
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
WORKSPACE = ROOT.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "kit" / "patched"))
import modify_proto as mp  # noqa: E402
import source as msrc  # noqa: E402
from fontTools.ttLib.tables._g_l_y_f import (  # noqa: E402
    Glyph, GlyphCoordinates)

SAZANAMI = (WORKSPACE / "projects/github-review/OpenSyobonAction"
            / "res/sazanami-gothic.ttf")
DEJAVU = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
# 高速化前 (compiler130 着手前) の実測アンカー。
DEJAVU_H_SHA256 = (
    "a44655de8212ebc828373a292d1b7892f679649248b79b774a2f53856833b55c")
EXTREMES_KANJI_SHA256 = (
    "755a4630cc12fac97bc0009807ff88a4638412bf5f686e64154994bad36a4748")
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append(bool(cond))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def glyph_compile_error(font):
    """_check_glyph_compile の (code, message) または None。"""
    try:
        mp._check_glyph_compile(font)
    except mp.ModifyError as e:
        return e.code, str(e)
    return None


def test_glyph_compile_exact_path():
    font = mp.open_input(DEJAVU)
    try:
        glyphs = font["glyf"].glyphs
        check("glyph compile: real font passes",
              glyph_compile_error(font) is None)
        # インスタンス影 (exact type) は従来どおり TH070。
        glyph = glyphs["H"]
        glyph.compile = lambda *a, **k: b"EVIL"
        try:
            err = glyph_compile_error(font)
        finally:
            del glyph.compile
        check("glyph compile: instance shadow raises",
              err is not None and err[0] == mp.TH070
              and "'H' の compile" in err[1], str(err))
        # 内部影 (高速 compileCoordinates) は従来どおり受理。
        glyph.compileCoordinates = types.MethodType(
            mp._fast_compile_coordinates, glyph)
        try:
            check("glyph compile: internal shadow passes",
                  glyph_compile_error(font) is None)
        finally:
            del glyph.compileCoordinates
        # サブクラス上書きは従来経路で TH070、無上書きは受理。
        class EvilGlyph(Glyph):
            def compile(self, *a, **k):
                return b"EVIL"

        class PlainGlyph(Glyph):
            pass

        original = glyphs["H"]
        evil = EvilGlyph()
        evil.__dict__.update(original.__dict__)
        glyphs["H"] = evil
        try:
            err = glyph_compile_error(font)
        finally:
            glyphs["H"] = original
        check("glyph compile: subclass override raises",
              err is not None and err[0] == mp.TH070
              and "'H' の compile" in err[1], str(err))
        plain = PlainGlyph()
        plain.__dict__.update(original.__dict__)
        glyphs["H"] = plain
        try:
            check("glyph compile: plain subclass passes",
                  glyph_compile_error(font) is None)
        finally:
            glyphs["H"] = original
        # Glyph 自体への差し替え・None 代入・削除。保持は呼出内
        # だけなので、呼出を跨いだ差し替えは毎回検出される。
        saved = Glyph.compile
        try:
            Glyph.compile = lambda *a, **k: b"EVIL"
            err = glyph_compile_error(font)
            check("glyph compile: Glyph.compile replaced raises",
                  err is not None and err[0] == mp.TH070
                  and "の compile" in err[1], str(err))
            Glyph.compile = None
            err = glyph_compile_error(font)
            check("glyph compile: Glyph.compile=None raises",
                  err is not None and err[0] == mp.TH070, str(err))
            del Glyph.compile
            check("glyph compile: Glyph.compile deleted passes",
                  glyph_compile_error(font) is None)
        finally:
            Glyph.compile = saved
        check("glyph compile: restored passes",
              glyph_compile_error(font) is None)
    finally:
        font.close()


def test_orphan_blocked_equivalence():
    font = mp.open_input(DEJAVU)
    try:
        config = mp.ModifyConfig(mode="replace")
        plan = mp.plan_bases(font, config, False)
        gid_h = mp.resolve_glyph(font, name="H")
        payload = mp.Payload(
            new_functions=3,
            glyph_instr={gid_h: bytes([0xB0, 0x01, 0x2C, 0x2D])})
        captured = []
        original = mp._retained_fdef_ids

        def capturing(label, bc, blocked_ops=frozenset(),
                      blocked_all=False):
            captured.append((label, bc, frozenset(blocked_ops),
                             blocked_all))
            return original(label, bc, blocked_ops, blocked_all)

        mp._retained_fdef_ids = capturing
        try:
            references, maxima = mp._collect_orphan_references(
                font, plan, payload)
            references2, maxima2 = mp._collect_orphan_references(
                font, plan, payload)
        finally:
            mp._retained_fdef_ids = original
        check("orphan: repeat collect identical",
              references == references2 and maxima == maxima2,
              f"refs={len(references)}")
        # 旧来の全チャンク和集合で期待値を独立に作る。
        modes = plan.modes
        targets = set(payload.glyph_instr.keys())
        chunks = list(mp._retained_chunks(font, modes, targets))
        chunk_idef = []
        for _label, bc, _is_fpgm, _gid, _name in chunks:
            if bc is not None and 0x89 in bc:
                _i, _e, defined, dynamic = mp._scan_fdef_ids(bc)
                chunk_idef.append((defined, dynamic))
            else:
                chunk_idef.append((frozenset(), False))
        payload_idef = {"fpgm": (set(), False),
                        "prep": (set(), False),
                        "glyph": (set(), False)}
        payload_chunks = []
        if modes["fpgm"] != "keep" and payload.fpgm:
            payload_chunks.append(("fpgm", payload.fpgm))
        if modes["prep"] != "keep" and payload.prep:
            payload_chunks.append(("prep", payload.prep))
        if modes["glyph_instr"] != "keep":
            payload_chunks.extend(
                ("glyph", bc) for bc in payload.glyph_instr.values()
                if bc)
        for kind, bc in payload_chunks:
            if 0x89 not in bc:
                continue
            _i, _e, defined, dynamic = mp._scan_fdef_ids(bc)
            payload_idef[kind][0].update(defined)
            payload_idef[kind] = (payload_idef[kind][0],
                                  payload_idef[kind][1] or dynamic)
        # 捕捉は2回分。1回分だけを、グリフチャンクについて照合する。
        glyph_calls = []
        seen = {}
        for label, bc, blocked, blocked_all in captured:
            seen.setdefault(label, []).append((bc, blocked,
                                               blocked_all))
        mismatch = []
        compared_fdef = 0
        for index, (label, bc, is_fpgm, gid, _name) in \
                enumerate(chunks):
            if bc is None or is_fpgm or gid is None:
                continue
            calls = seen.get(label)
            if not calls:
                mismatch.append((label, "not called"))
                continue
            _bc, blocked, blocked_all = calls[0]
            glyph_calls.append(label)
            if 0x2C not in bc:
                if blocked != frozenset() or blocked_all is not False:
                    mismatch.append((label, "non-FDEF blocked"))
                if original(label, bc, blocked, blocked_all) \
                        != ([], None):
                    mismatch.append((label, "non-FDEF result"))
                continue
            compared_fdef += 1
            expected_blocked = set()
            for n, (defined, _dyn) in enumerate(chunk_idef):
                if n != index:
                    expected_blocked |= defined
            for kind in ("fpgm", "prep", "glyph"):
                expected_blocked |= payload_idef[kind][0]
            expected_all = payload_idef["fpgm"][1] \
                or payload_idef["prep"][1] \
                or payload_idef["glyph"][1] or any(
                    dyn for n, (_d, dyn) in enumerate(chunk_idef)
                    if n != index)
            if blocked != frozenset(expected_blocked) \
                    or blocked_all != expected_all:
                mismatch.append((label, "blocked mismatch"))
        check("orphan: blocked equals naive union",
              not mismatch and glyph_calls,
              f"glyph_calls={len(glyph_calls)} "
              f"fdef_compared={compared_fdef} mismatch={mismatch[:3]}")
    finally:
        font.close()


def test_scan_caches():
    samples = [
        b"",
        bytes([0xB0, 0x01, 0x2C, 0x2D]),          # FDEF 1
        bytes([0xB0, 0x89, 0x89, 0x2D]),          # IDEF opcode 0x89
        bytes([0xB1, 0x00, 0x05, 0x42, 0x2C, 0x2D]),
        bytes(range(256)),
        bytes([0x40, 0x03, 1, 2, 3, 0x58, 0x59]),
    ]
    blocked_variants = [frozenset(), frozenset({0x42}),
                        frozenset({0xB0, 0x89})]
    ok = True
    for bc in samples:
        for blocked in blocked_variants:
            for blocked_all in (False, True):
                if mp._scan_fdef_ids(bc, blocked, blocked_all) \
                        != mp._scan_fdef_ids_uncached(
                            bc, blocked, blocked_all):
                    ok = False
                if mp._scan_constant_resources(
                        bc, blocked, blocked_all) \
                        != mp._scan_constant_resources_uncached(
                            bc, blocked, blocked_all):
                    ok = False
    check("scan caches: equal to uncached", ok)
    # 保持が実際に効くこと (保持なし版の呼出回数)。
    mp._SCAN_FDEF_IDS_CACHE.clear()
    mp._SCAN_CONSTANT_RESOURCES_CACHE.clear()
    calls = {"fdef": 0, "const": 0}
    orig_fdef = mp._scan_fdef_ids_uncached
    orig_const = mp._scan_constant_resources_uncached

    def counting_fdef(bc, blocked_ops=frozenset(),
                      blocked_all=False):
        calls["fdef"] += 1
        return orig_fdef(bc, blocked_ops, blocked_all)

    def counting_const(bc, ops=frozenset(), blocked_all=False):
        calls["const"] += 1
        return orig_const(bc, ops, blocked_all)

    mp._scan_fdef_ids_uncached = counting_fdef
    mp._scan_constant_resources_uncached = counting_const
    try:
        bc = bytes([0xB0, 0x07, 0x2C, 0x2D])
        first = mp._scan_fdef_ids(bc)
        first[0].append(999)               # 戻り値の変更
        second = mp._scan_fdef_ids(bc)
        mp._scan_constant_resources(bc)
        mp._scan_constant_resources(bc)
        # 鍵にできない型は素通しで毎回走査する。
        mp._scan_fdef_ids(bytearray(bc))
        mp._scan_constant_resources(bytearray(bc))
    finally:
        mp._scan_fdef_ids_uncached = orig_fdef
        mp._scan_constant_resources_uncached = orig_const
    check("scan caches: hit avoids rescan, ids copied",
          calls == {"fdef": 2, "const": 2}
          and second[0] == [7], str(calls))
    # 上限 (FIFO)。
    saved_limit = mp._SCAN_CACHE_LIMIT
    mp._SCAN_CACHE_LIMIT = 4
    mp._SCAN_CONSTANT_RESOURCES_CACHE.clear()
    try:
        for i in range(10):
            mp._scan_constant_resources(bytes([0xB0, i, 0x42]))
        bounded = len(mp._SCAN_CONSTANT_RESOURCES_CACHE) <= 4
    finally:
        mp._SCAN_CACHE_LIMIT = saved_limit
        mp._SCAN_CONSTANT_RESOURCES_CACHE.clear()
    check("scan caches: bounded size", bounded)


def synthetic_glyph(points, flags, end_pts, extra=0):
    glyph = Glyph()
    glyph.numberOfContours = len(end_pts)
    coords = GlyphCoordinates()
    flat = []
    for x, y in points:
        flat.extend([x, y])
    flat.extend([0.0] * extra)
    coords._a = array("d", flat)
    glyph.coordinates = coords
    glyph.flags = bytearray(flags)
    glyph.endPtsOfContours = list(end_pts)
    from fontTools.ttLib.tables import ttProgram
    glyph.program = ttProgram.Program()
    glyph.program.fromBytecode(b"")
    return glyph


def test_fast_compile_coordinates():
    cases = [
        ([(0, 0), (100, 0), (100, 100), (0, 100)],
         [1, 1, 1, 1], [3]),
        ([(0.4, -0.6), (300.5, -300.5), (300.5, 700),
          (-1000, 700), (-1000, -1000)],
         [1, 0, 1, 0, 1], [4]),
        ([(10, 10)] * 300, [1] * 300, [299]),       # repeat > 255
        ([(i % 7, i % 5) for i in range(64)],
         [1, 0] * 32, [31, 63]),
    ]
    ok = True
    for points, flags, end_pts in cases:
        glyph = synthetic_glyph(points, flags, end_pts)
        if mp._fast_compile_coordinates(glyph) \
                != mp._stock_compile_coordinates(glyph):
            ok = False
    check("fast compile: equals stock (synthetic)", ok)
    # 余分な座標要素1件は従来の高速経路どおり読まれない
    # (stock は IndexError になる形であり、高速経路の既存挙動)。
    glyph = synthetic_glyph([(0, 0), (50, 50)], [1, 1], [1],
                            extra=1)
    plain = synthetic_glyph([(0, 0), (50, 50)], [1, 1], [1])
    check("fast compile: extra coord element ignored",
          mp._fast_compile_coordinates(glyph)
          == mp._fast_compile_coordinates(plain))
    # 点数に対して短い座標列 (__len__ だけ合う形) は従来どおり
    # IndexError。
    class ShortCoordinates(GlyphCoordinates):
        def __len__(self):
            return 2

    glyph = synthetic_glyph([(0, 0), (50, 50)], [1, 1], [1])
    short = ShortCoordinates()
    short._a = array("d", [0.0, 0.0, 50.0])
    glyph.coordinates = short
    try:
        mp._fast_compile_coordinates(glyph)
        raised = None
    except IndexError:
        raised = "IndexError"
    check("fast compile: short coords raise IndexError",
          raised == "IndexError", str(raised))
    # 実フォント全グリフ (高速展開分) で stock と同一。
    font = mp.open_input(DEJAVU)
    try:
        glyf = font["glyf"]
        compared = mismatch = 0
        for name in font.getGlyphOrder():
            glyph = mp._expand_glyph(glyf, name)
            if not getattr(glyph, "_ts_fast_expanded", False):
                continue
            compared += 1
            if mp._fast_compile_coordinates(glyph) \
                    != mp._stock_compile_coordinates(glyph):
                mismatch += 1
        check("fast compile: equals stock (DejaVu all)",
              compared > 1000 and mismatch == 0,
              f"compared={compared} mismatch={mismatch}")
    finally:
        font.close()


def test_pipeline_anchors():
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        out = tmp / "dejavu.ttf"
        msrc.modify_source(
            DEJAVU, out, mp.ModifyConfig(),
            'glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
            'Baseline.AlignToGrid(); }')
        digest = hashlib.sha256(out.read_bytes()).hexdigest()
        check("pipeline anchor SHA-256 (DejaVu H)",
              digest == DEJAVU_H_SHA256, digest[:16])
        body = " ".join(
            f"Contour[{i}].Extremes.{side}.AlignToGrid();"
            for i in range(7) for side in ("Left", "Top"))
        out = tmp / "sazanami.ttf"
        msrc.modify_source(SAZANAMI, out, mp.ModifyConfig(),
                           f'glyph("uni6F22") {{ {body} }}')
        digest = hashlib.sha256(out.read_bytes()).hexdigest()
        check("pipeline anchor SHA-256 (Sazanami extremes)",
              digest == EXTREMES_KANJI_SHA256, digest[:16])


def main():
    test_glyph_compile_exact_path()
    test_orphan_blocked_equivalence()
    test_scan_caches()
    test_fast_compile_coordinates()
    test_pipeline_anchors()
    print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
    return 0 if all(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
