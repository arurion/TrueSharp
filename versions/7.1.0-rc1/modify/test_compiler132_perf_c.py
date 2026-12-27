#!/usr/bin/env python3
"""Compiler132 系統C (性能): 結果不変の高速化の検証。

reports/compiler132-perf-c.md の各件が結果を変えないことを確かめる:
- 高速展開と同時に作る再コンパイル結果の保持 (内容ダイジェスト
  一致時のみ命中し、座標・フラグ・endPts・program の書換えや
  optimizeSize/extended 指定では従来経路へ戻る)。
- _check_glyph_compile / _check_glyph_structure の通常形短絡
  (影・差し替え・併存・ヘッダ不一致・欠落の文面と優先順)。
- _outline_maxp_actual / generate 側超過判定の単純生グリフ
  インライン化 (点数・輪郭数・超過欄の優先順、切断形は不明)。
- _repair_glyph_header_bboxes の分類保持と制御点 bbox 判定。
- cmap 最小コード収集の正確型経路と post 形式3 再導出名列の
  内容鍵保持 (AGL 表の書換えも反映する)。
- loca 値の一括判定 (外れた形は従来文面)、glyf.glyphOrder と
  グリフ名重複・空名の一括判定 (先頭文面の優先順)。
- 全量パイプライン出力 SHA-256 が高速化前のアンカーと同一。

Counts are this suite only; not added to acceptance 31.
Not a GA/freeze/completion/performance-guarantee declaration.
"""
from __future__ import annotations

import hashlib
import struct
import sys
import tempfile
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
WORKSPACE = ROOT.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "kit" / "patched"))
import generate as gen  # noqa: E402
import modify_proto as mp  # noqa: E402
import source as msrc  # noqa: E402
from fontTools.ttLib.tables._g_l_y_f import Glyph  # noqa: E402

SAZANAMI = (WORKSPACE / "projects/github-review/OpenSyobonAction"
            / "res/sazanami-gothic.ttf")
DEJAVU = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
# 高速化前 (compiler132 着手前) の実測アンカー。
ANCHORS = {
    "dejavu_H": "a44655de8212ebc828373a292d1b7892f679649248b79b774a2f53856833b55c",
    "saz_extremes": "755a4630cc12fac97bc0009807ff88a4638412bf5f686e64154994bad36a4748",
    "saz_selector": "979bca4d7af5c6a6e7bb576b8afbde0e88830c02d9807e4b79dea1f9144d1f88",
    "dejavu_capitals": "45f50a50eabff0674c37f1f84f79a233cab9d2b40430e221945eb31b24c96397",
}
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append(bool(cond))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def synthetic_raw():
    """非貪欲符号化・長デルタ・cubic フラグを含む単純グリフ。

    点列 (0,0) (300,0) (300,10) (290,10)。dx=0/dy=0 を int16 で
    書く非貪欲形であり、再コンパイルは貪欲形へ寄る。
    """
    header = struct.pack(">hhhhh", 1, 0, 0, 300, 10)
    ends = struct.pack(">H", 3)
    flags = bytes([0x01, 0xA1, 0x35, 0x23])
    xs = struct.pack(">hh", 0, 300) + bytes([10])
    ys = struct.pack(">h", 0) + bytes([10])
    return header + ends + b"\0\0" + flags + xs + ys


def test_expand_compile_cache():
    glyph = Glyph()
    glyph.data = synthetic_raw()
    check("expand: synthetic succeeds",
          mp._fast_expand_simple_glyph(glyph) is True)
    cached = glyph.__dict__.get("_ts_fast_compiled")
    check("expand: compiled cache stored",
          type(cached) is tuple and len(cached) == 2
          and type(cached[0]) is bytes and len(cached[0]) == 32
          and cached[1] == mp._stock_compile_coordinates(glyph))
    check("compile: cache hit equals stock",
          mp._fast_compile_coordinates(glyph)
          == mp._stock_compile_coordinates(glyph))
    check("compile: optimizeSize=False equals stock",
          mp._fast_compile_coordinates(glyph, optimizeSize=False)
          == mp._stock_compile_coordinates(
              glyph, optimizeSize=False))
    check("compile: extended=False equals stock",
          mp._fast_compile_coordinates(glyph, extended=False)
          == mp._stock_compile_coordinates(glyph, extended=False))
    # 座標の書換えはダイジェスト不一致で従来ループへ戻る。
    glyph.coordinates._a[0] = 5.0
    check("compile: mutated coordinates recomputed",
          mp._fast_compile_coordinates(glyph)
          == mp._stock_compile_coordinates(glyph)
          and mp._fast_compile_coordinates(glyph) != cached[1])
    glyph.coordinates._a[0] = 0.0
    check("compile: restored coordinates hit again",
          mp._fast_compile_coordinates(glyph) == cached[1])
    # フラグ・endPts の差し替えも従来経路へ戻る。
    saved_flags = glyph.flags
    glyph.flags = bytearray([0, 0x80, 0, 0])
    check("compile: mutated flags recomputed",
          mp._fast_compile_coordinates(glyph)
          == mp._stock_compile_coordinates(glyph))
    glyph.flags = saved_flags
    glyph.endPtsOfContours = [1, 3]
    check("compile: mutated endPts recomputed",
          mp._fast_compile_coordinates(glyph)
          == mp._stock_compile_coordinates(glyph))
    glyph.endPtsOfContours = [3]
    # program がある形は stock へ委譲する。
    glyph.program.fromBytecode(b"\x00")
    check("compile: program present equals stock",
          mp._fast_compile_coordinates(glyph)
          == mp._stock_compile_coordinates(glyph))
    glyph.program.fromBytecode(b"")
    # 偽の保持値 (ダイジェスト不一致) は使われない。
    glyph._ts_fast_compiled = (b"\0" * 32, b"EVIL")
    check("compile: forged cache ignored",
          mp._fast_compile_coordinates(glyph)
          == mp._stock_compile_coordinates(glyph))


def test_expand_compile_real_font():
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


def glyph_compile_error(font):
    try:
        mp._check_glyph_compile(font)
    except mp.ModifyError as e:
        return e.code, str(e)
    return None


def test_glyph_compile_shortcuts():
    font = mp.open_input(DEJAVU)
    try:
        order = list(font.getGlyphOrder())
        check("glyph compile: real font passes",
              glyph_compile_error(font) is None)
        # 順にあって辞書に無い名は従来どおり飛ばす。
        font.glyphOrder = order + ["MISSING132"]
        try:
            check("glyph compile: missing glyph skipped",
                  glyph_compile_error(font) is None)
        finally:
            font.glyphOrder = order
        glyph = font["glyf"].glyphs["H"]
        glyph.compile = lambda *a, **k: b"EVIL"
        try:
            err = glyph_compile_error(font)
        finally:
            del glyph.compile
        check("glyph compile: instance shadow raises",
              err is not None and err[0] == mp.TH070
              and "'H' の compile" in err[1], str(err))
        glyph.compileCoordinates = types.MethodType(
            mp._fast_compile_coordinates, glyph)
        try:
            check("glyph compile: internal shadow passes",
                  glyph_compile_error(font) is None)
        finally:
            del glyph.compileCoordinates
        saved = Glyph.compile
        try:
            Glyph.compile = lambda *a, **k: b"EVIL"
            err = glyph_compile_error(font)
        finally:
            Glyph.compile = saved
        check("glyph compile: Glyph.compile replaced raises",
              err is not None and err[0] == mp.TH070, str(err))
    finally:
        font.close()


def structure_error(font):
    try:
        mp._check_glyph_structure(font)
    except mp.ModifyError as e:
        return e.code, str(e)
    return None


def test_glyph_structure_shortcuts():
    font = mp.open_input(DEJAVU)
    try:
        check("structure: real font passes",
              structure_error(font) is None)
        check("structure: repeat (cache hit) passes",
              structure_error(font) is None)
        glyphs = font["glyf"].glyphs
        glyph = glyphs["H"]
        # data のみ形へ余分キーを足すと併存判定が立つ。
        glyph.coordinates = None
        try:
            err = structure_error(font)
        finally:
            del glyph.coordinates
        check("structure: hybrid extra key raises",
              err is not None and err[0] == mp.TH070
              and "併存" in err[1], str(err))
        # ヘッダ欄の併存不一致も従来どおり。
        glyph.xMin = glyph.__dict__.get("xMin", 0) + 9999
        try:
            err = structure_error(font)
        finally:
            del glyph.xMin
        check("structure: hybrid header mismatch raises",
              err is not None and err[0] == mp.TH070
              and "xMin" in err[1], str(err))
        # 順にあって辞書に無いグリフは文面どおり止まる。
        order = list(font.getGlyphOrder())
        font.glyphOrder = order + ["MISSING132"]
        try:
            err = structure_error(font)
        finally:
            font.glyphOrder = order
        check("structure: missing glyph raises",
              err is not None and err[0] == mp.TH070
              and "glyf 辞書にグリフがない" in err[1], str(err))
    finally:
        font.close()


class StubFont(dict):
    def __init__(self, order, glyphs):
        super().__init__(glyf=types.SimpleNamespace(
            glyphs=glyphs))
        self._order = order

    def getGlyphOrder(self):
        return self._order


def raw_simple(n_contours, last_end):
    header = struct.pack(">hhhhh", n_contours, 0, 0, 0, 0)
    ends = b"".join(struct.pack(">H", last_end)
                    for _ in range(n_contours))
    return header + ends + b"\0\0"


def test_outline_maxp_inline():
    glyph = Glyph()
    glyph.data = raw_simple(2, 65535)      # 65536点・2輪郭
    empty = Glyph()
    empty.data = b""
    truncated = Glyph()
    truncated.data = struct.pack(">hhhhh", 5, 0, 0, 0, 0)
    font = StubFont(
        [".notdef", "H", "T"],
        {".notdef": empty, "H": glyph, "T": truncated})
    req, overflow = mp._outline_maxp_actual(
        font, stop_at_overflow=True)
    check("outline maxp: stop at first overflow field",
          overflow == ("H", "maxPoints")
          and req == (65536, 0, 0, 0, 0, 0),
          f"req={req} overflow={overflow}")
    req, overflow = mp._outline_maxp_actual(font)
    check("outline maxp: full requirements (truncated unknown)",
          req == (65536, 2, 0, 0, 0, 0)
          and overflow == ("H", "maxPoints"), f"req={req}")
    try:
        gen._check_outline_maxp_overflow(font)
        err = None
    except gen.GenerateError as e:
        err = (e.code, str(e))
    check("generate outline: maxPoints before maxContours",
          err is not None and err[0] == "TH063"
          and "maxPoints" in err[1], str(err))
    # 超過のない単純・空・切断だけでは止まらない。
    ok_font = StubFont(
        [".notdef", "T"], {".notdef": empty, "T": truncated})
    try:
        gen._check_outline_maxp_overflow(ok_font)
        err = None
    except gen.GenerateError as e:
        err = (e.code, str(e))
    check("generate outline: truncated unknown passes",
          err is None, str(err))


def test_repair_bboxes():
    glyph = Glyph()
    glyph.data = synthetic_raw()
    assert mp._fast_expand_simple_glyph(glyph)
    font = StubFont(["H"], {"H": glyph})
    # ヘッダが制御点 bbox を包含すれば修復しない。
    check("repair: containing header untouched",
          mp._repair_glyph_header_bboxes(font) == 0
          and (glyph.xMin, glyph.yMin, glyph.xMax, glyph.yMax)
          == (0, 0, 300, 10))
    # ヘッダが実態より小さい辺だけ広げる。
    glyph.xMin, glyph.yMin, glyph.xMax, glyph.yMax = \
        100, 5, 200, 8
    repaired = mp._repair_glyph_header_bboxes(font)
    check("repair: shrunk header widened",
          repaired == 1
          and (glyph.xMin, glyph.yMin, glyph.xMax, glyph.yMax)
          == (0, 0, 300, 10),
          f"repaired={repaired} header="
          f"{(glyph.xMin, glyph.yMin, glyph.xMax, glyph.yMax)}")
    # float の整数値ヘッダは従来どおり受理する。
    glyph.xMin = 0.0
    check("repair: float integral header accepted",
          mp._repair_glyph_header_bboxes(font) == 0)


def test_cmap_and_post3():
    order = [".notdef", "H", "I"]
    order_index = {name: gid for gid, name in enumerate(order)}

    class FakeSub:
        pass

    from fontTools.ttLib.tables._c_m_a_p import cmap_classes

    def materialized(cmap, fmt=4):
        sub = cmap_classes[fmt](fmt)
        sub.__dict__.update(
            format=fmt, platformID=3, platEncID=1, language=0,
            data=b"", cmap=cmap)
        table = mp.table__c_m_a_p()
        table.__dict__.update(tableVersion=0, tables=[sub])
        return table

    min_codes = [None] * 3
    check("cmap materialized: exact types",
          mp._cmap_min_codes_materialized(
              materialized({0x48: "H", 0x49: "I"}),
              order, min_codes) is True
          and min_codes == [None, 0x48, 0x49], str(min_codes))

    class IntSub(int):
        pass

    class StrSub(str):
        pass

    min_codes = [None] * 3
    check("cmap materialized: int/str subclasses accepted",
          mp._cmap_min_codes_materialized(
              materialized({IntSub(0x48): StrSub("H")}),
              order, min_codes) is True
          and min_codes[1] == 0x48, str(min_codes))
    for cmap, label in (({True: "H"}, "bool key"),
                        ({0x48: "Z"}, "unknown name"),
                        ({0x10000: "H"}, "key range")):
        check(f"cmap materialized: {label} rejected",
              mp._cmap_min_codes_materialized(
                  materialized(cmap), order, [None] * 3) is False)
    del order_index

    font = mp.open_input(SAZANAMI)
    try:
        order = font.getGlyphOrder()
        first = mp._post3_derived_order(font, order)
        second = mp._post3_derived_order(font, order)
        check("post3 derived: repeat equal",
              first == second and first == list(order))
        second[0] = "POISON"
        third = mp._post3_derived_order(font, order)
        check("post3 derived: returned list is a copy",
              third == first)
        gid = order.index("uni6F22")
        mp._agl.UV2AGL[0x6F22] = "ZZZTEST132"
        try:
            changed = mp._post3_derived_order(font, order)
        finally:
            del mp._agl.UV2AGL[0x6F22]
        check("post3 derived: AGL change reflected",
              changed[gid] == "ZZZTEST132", changed[gid])
        check("post3 derived: AGL restored",
              mp._post3_derived_order(font, order) == first)
    finally:
        font.close()


def loca_error(values, loc_format):
    try:
        mp._check_loca_values_slow(values, loc_format, "loca")
    except mp.ModifyError as e:
        return str(e)
    return None


def test_loca_values_bulk():
    # 一括判定が通る形は従来ループでも通る (対照)。
    for values, fmt, label in (
            ([0, 40, 66, 92], 1, "long valid"),
            ([0, 40, 66, 92], 0, "short valid"),
            ([0], 1, "single")):
        check(f"loca slow: {label} passes",
              loca_error(values, fmt) is None)
    # 外れた形の文面 (一括判定経由でも同じになることは
    # パイプラインと下の直接呼出で担保する)。
    cases = [
        ([0, 41], 0, "短形式 loca で"),
        ([0, True], 1, "整数でなく"),
        ([0, 1.5], 1, "整数でなく"),
        ([0, 92, 66], 1, "逆転し"),
        ([0, 0x100000000], 1, "長形式 loca で"),
        ([-2, 0], 0, "短形式 loca で"),
    ]
    for values, fmt, fragment in cases:
        err = loca_error(values, fmt)
        check(f"loca slow: {values} fmt{fmt} raises",
              err is not None and fragment in err, str(err))
    # int サブクラスは一括判定を外れて従来ループで受理される。
    class IntSub(int):
        pass

    check("loca slow: int subclass accepted",
          loca_error([IntSub(0), IntSub(40)], 1) is None)
    # 生 glyf バイト列は bytes なら複製しない。
    data = b"x" * 100
    check("glyf raw bytes: bytes not copied",
          mp._glyf_raw_bytes(None, (100, data, None)) is data)
    byte_data = bytearray(data)
    copied = mp._glyf_raw_bytes(None, (100, byte_data, None))
    check("glyf raw bytes: bytearray copied",
          copied == data and copied is not byte_data)


def test_glyph_order_bulk():
    font = mp.open_input(DEJAVU)
    try:
        orig = list(font.getGlyphOrder())
        cases = []
        mut = list(orig)
        mut[10] = mut[5]
        cases.append(("duplicate", mut, "重複し"))
        mut = list(orig)
        mut[5] = ""
        cases.append(("empty", mut, "空のグリフ名"))
        mut = list(orig)
        mut[3] = mut[2]
        mut[5] = ""
        cases.append(("dup before empty", mut, "重複し"))
        mut = list(orig)
        mut[2] = ""
        mut[5] = mut[4]
        cases.append(("empty before dup", mut, "空のグリフ名"))
        for label, mut, fragment in cases:
            font.glyphOrder = mut
            try:
                mp._check_glyph_order(font)
                err = None
            except mp.ModifyError as e:
                err = str(e)
            check(f"glyph order: {label} raises first",
                  err is not None and fragment in err, str(err))
        font.glyphOrder = orig
        # glyf.glyphOrder: 同一オブジェクト・等しい別列は通る。
        glyf = font["glyf"]
        saved = glyf.glyphOrder
        try:
            glyf.glyphOrder = font.glyphOrder
            mp._check_glyf_glyph_order(font)
            glyf.glyphOrder = list(orig)
            mp._check_glyf_glyph_order(font)
            check("glyf order: same/equal order passes", True)
            glyf.glyphOrder = list(reversed(orig))
            try:
                mp._check_glyf_glyph_order(font)
                err = None
            except mp.ModifyError as e:
                err = str(e)
            check("glyf order: reversed raises with detail",
                  err is not None and "gid=0" in err, str(err))
            glyf.glyphOrder = saved
            glyphs = glyf.glyphs
            glyphs["EXTRA132"] = Glyph()
            try:
                mp._check_glyf_glyph_order(font)
                err = None
            except mp.ModifyError as e:
                err = str(e)
            finally:
                del glyphs["EXTRA132"]
            check("glyf order: extra glyph raises",
                  err is not None and "余分な項目が1件" in err
                  and "EXTRA132" in err, str(err))
        finally:
            glyf.glyphOrder = saved
    finally:
        font.close()


def test_pipeline_anchors():
    cases = [
        ("dejavu_H", DEJAVU,
         'glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
         'Baseline.AlignToGrid(); }'),
        ("dejavu_capitals", DEJAVU,
         (ROOT / "examples/modify-capitals.tsharp").read_text()),
        ("saz_extremes", SAZANAMI,
         'glyph("uni6F22") { ' + " ".join(
             f"Contour[{i}].Extremes.{side}.AlignToGrid();"
             for i in range(7) for side in ("Left", "Top"))
         + " }"),
        ("saz_selector", SAZANAMI,
         'unsafe(IgnoreDof) glyph("uni6F22") { '
         'VerticalPair.Leftmost.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid(); }'),
    ]
    with tempfile.TemporaryDirectory() as td:
        for label, font_path, src in cases:
            out = Path(td) / f"{label}.ttf"
            msrc.modify_source(font_path, out,
                               mp.ModifyConfig(), src)
            digest = hashlib.sha256(out.read_bytes()).hexdigest()
            check(f"pipeline anchor SHA-256 ({label})",
                  digest == ANCHORS[label], digest[:16])


def main():
    test_expand_compile_cache()
    test_expand_compile_real_font()
    test_glyph_compile_shortcuts()
    test_glyph_structure_shortcuts()
    test_outline_maxp_inline()
    test_repair_bboxes()
    test_cmap_and_post3()
    test_loca_values_bulk()
    test_glyph_order_bulk()
    test_pipeline_anchors()
    print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
    return 0 if all(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
