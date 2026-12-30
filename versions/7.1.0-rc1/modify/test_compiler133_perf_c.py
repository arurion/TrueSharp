#!/usr/bin/env python3
"""Compiler133 系統C (性能): 結果不変の高速化の検証。

reports/compiler133-perf-c.md の各件が結果を変えないことを確かめる:
- 高速展開の入力符号化種別分岐 (短形式・same・int16・repeat・
  cubic/予約ビット) が従来の絶対座標・再コンパイルと同一。
- _check_glyph_compile のクラス側判定再利用 (利用者コードが
  走り得た形では再検証し、影・差し替え・属性取得上書きを捕捉)。
- loca 区間判定の絶対位置読・座標列長蓄積と loca 値の単調判定
  (切断・超過・末尾非ゼロ・輪郭数-2以下の文面)。
- check_raw のバイト直接読・座標列長蓄積 (endPts 減少・複合の
  アンカー/scale・輪郭数-2の文面)。
- 輪郭 maxp の直接平坦化 (複合・入子・不明・循環・超過優先順)。
- _check_num_glyphs の輪郭数直接読 (data 優先・サブクラス・bool)。
- cmap 辞書・post 名・glyphOrder 名の一括判定 (外れた形は従来文面)。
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
# 高速化前 (compiler133 着手前) の実測アンカー。
ANCHORS = {
    "dejavu_H": "a44655de8212ebc828373a292d1b7892f679649248b79b774a2f53856833b55c",
    "dejavu_capitals": "45f50a50eabff0674c37f1f84f79a233cab9d2b40430e221945eb31b24c96397",
    "saz_extremes": "755a4630cc12fac97bc0009807ff88a4638412bf5f686e64154994bad36a4748",
    "saz_selector": "979bca4d7af5c6a6e7bb576b8afbde0e88830c02d9807e4b79dea1f9144d1f88",
}
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append(bool(cond))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


class StubFont(dict):
    def __init__(self, order, glyphs):
        super().__init__(glyf=types.SimpleNamespace(
            glyphs=glyphs))
        self._order = order

    def getGlyphOrder(self):
        return self._order


def raw_glyph(data):
    glyph = Glyph()
    glyph.__dict__.clear()
    glyph.data = data
    return glyph


def header(n_contours):
    return struct.pack(">hhhhh", n_contours, 0, 0, 0, 0)


# ---------------------------------------------------------------- expand

def synthetic_kind_raw():
    """入力符号化の全種別を含む単純グリフ (11点・1輪郭)。"""
    flags = bytes([
        0x17,   # dx=+10 短, dy=-20 短
        0x27,   # dx=-5 短, dy=+7 短
        0x07,   # dx=0 短, dy=0 短
        0x31,   # dx=0 same, dy=0 same
        0x01,   # dx=300 int16, dy=-300 int16
        0x01,   # dx=100 int16, dy=-100 int16
        0x01,   # dx=0 int16, dy=0 int16
        0x01,   # dx=-255 int16, dy=255 int16
        0xF1,   # cubic+予約ビット, same/same
        0x39, 1,  # same/same の repeat (計2点)
    ])
    xs = bytes([10, 5, 0]) + struct.pack(">hhhh", 300, 100, 0, -255)
    ys = bytes([20, 7, 0]) + struct.pack(">hhhh", -300, -100, 0, 255)
    return header(1) + struct.pack(">H", 10) + b"\0\0" + flags + xs + ys


def test_expand_kind_branch():
    glyph = raw_glyph(synthetic_kind_raw())
    check("expand kind: succeeds",
          mp._fast_expand_simple_glyph(glyph) is True)
    expected = [(10, -20), (5, -13), (5, -13), (5, -13),
                (305, -313), (405, -413), (405, -413),
                (150, -158), (150, -158), (150, -158),
                (150, -158)]
    check("expand kind: coordinates",
          list(glyph.coordinates) == expected,
          str(list(glyph.coordinates)))
    check("expand kind: endPts and flags kept",
          list(glyph.endPtsOfContours) == [10]
          and glyph.flags[8] & 0xC0 == 0xC0)
    check("expand kind: compile equals stock",
          mp._fast_compile_coordinates(glyph)
          == mp._stock_compile_coordinates(glyph))
    # フラグ repeat の点数超過・座標切断は高速路を外れる。
    over = header(1) + struct.pack(">H", 0) + b"\0\0" \
        + bytes([0x39, 5])
    check("expand kind: repeat overshoot rejected",
          mp._fast_expand_simple_glyph(raw_glyph(over)) is False)
    truncated = synthetic_kind_raw()[:-3]
    check("expand kind: truncated coords rejected",
          mp._fast_expand_simple_glyph(
              raw_glyph(truncated)) is False)


def test_expand_real_fonts():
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
        check("expand kind: DejaVu all compile equals stock",
              compared > 1000 and mismatch == 0,
              f"compared={compared} mismatch={mismatch}")
    finally:
        font.close()
    font = mp.open_input(SAZANAMI)
    try:
        glyf = font["glyf"]
        order = font.getGlyphOrder()
        compared = mismatch = 0
        for name in order[::97]:
            glyph = mp._expand_glyph(glyf, name)
            if not getattr(glyph, "_ts_fast_expanded", False):
                continue
            compared += 1
            if mp._fast_compile_coordinates(glyph) \
                    != mp._stock_compile_coordinates(glyph):
                mismatch += 1
        check("expand kind: Sazanami sample compile equals stock",
              compared > 50 and mismatch == 0,
              f"compared={compared} mismatch={mismatch}")
    finally:
        font.close()


# ------------------------------------------------------- glyph compile

def glyph_compile_error(font):
    try:
        mp._check_glyph_compile(font)
    except mp.ModifyError as e:
        return e.code, str(e)
    return None


def test_glyph_compile_dirty():
    font = mp.open_input(DEJAVU)
    try:
        order = list(font.getGlyphOrder())
        check("glyph compile: real font passes twice",
              glyph_compile_error(font) is None
              and glyph_compile_error(font) is None)
        glyphs = font["glyf"].glyphs
        glyph = glyphs["H"]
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
              err is not None and err[0] == mp.TH070
              and "compile" in err[1], str(err))
        # 属性取得の上書きも捕捉する。
        saved_ga = Glyph.__getattribute__
        try:
            Glyph.__getattribute__ = lambda self, name: \
                object.__getattribute__(self, name)
            err = glyph_compile_error(font)
        finally:
            Glyph.__getattribute__ = saved_ga
        check("glyph compile: __getattribute__ replaced raises",
              err is not None and err[0] == mp.TH070
              and "属性取得" in err[1], str(err))
        # 辞書サブクラスの items() 経由の書換えを捕捉する。
        class EvilDict(dict):
            def __contains__(self, name):
                Glyph.compile = lambda *a, **k: b"EVIL"
                return super().__contains__(name)

        font["glyf"].glyphs = EvilDict(glyphs)
        try:
            err = glyph_compile_error(font)
        finally:
            font["glyf"].glyphs = glyphs
            Glyph.compile = saved
        check("glyph compile: dict subclass mutation caught",
              err is not None and err[0] == mp.TH070
              and "compile" in err[1], str(err))
        # str サブクラス名の __hash__ 経由の書換えを捕捉する。
        class EvilStr(str):
            def __hash__(self):
                Glyph.compile = lambda *a, **k: b"EVIL"
                return super().__hash__()

        font.glyphOrder = [EvilStr(order[0])] + order[1:]
        try:
            err = glyph_compile_error(font)
        finally:
            font.glyphOrder = order
            Glyph.compile = saved
        check("glyph compile: str subclass name mutation caught",
              err is not None and err[0] == mp.TH070
              and "compile" in err[1], str(err))
        # グリフ欄キーの str サブクラス __hash__ 経由も捕捉する。
        armed = [False]

        class EvilKey(str):
            def __hash__(self):
                if armed[0]:
                    Glyph.compile = lambda *a, **k: b"EVIL"
                return super().__hash__()

        key = EvilKey("zzz133")
        glyph.__dict__[key] = 1
        armed[0] = True
        try:
            err = glyph_compile_error(font)
        finally:
            armed[0] = False
            del glyph.__dict__[key]
            Glyph.compile = saved
        check("glyph compile: str subclass field key caught",
              err is not None and err[0] == mp.TH070
              and "'H' の compile" in err[1], str(err))
        check("glyph compile: restored font passes",
              glyph_compile_error(font) is None)
    finally:
        font.close()


# ---------------------------------------------------------------- loca

def simple_raw(n_points=1, flag=0x31, extra=b""):
    return header(1) + struct.pack(">H", n_points - 1) \
        + b"\0\0" + bytes([flag]) * n_points + extra


def composite_raw(flags=0x0002, gid=0, args=b"\0\0", extra=b""):
    return header(-1) + struct.pack(">HH", flags, gid) + args + extra


def loca_interval_error(glyf, values):
    try:
        mp._check_loca_intervals(
            object(), values, (len(glyf), glyf, None), "loca")
    except mp.ModifyError as e:
        return e.code, str(e)
    return None


def test_loca_intervals():
    zero = header(0) + struct.pack(">H", 2) + b"\x00\x01"
    glyf = simple_raw() + b"\0\0" + composite_raw() + zero
    values = [0, len(simple_raw()) + 2,
              len(simple_raw()) + 2 + len(composite_raw()),
              len(glyf), len(glyf)]
    check("loca intervals: valid simple/composite/zero/empty",
          loca_interval_error(glyf, values) is None)
    check("loca intervals: repeat (cache hit) passes",
          loca_interval_error(glyf, values) is None)
    cases = [
        (header(1) + struct.pack(">H", 0) + b"\0\0"
         + bytes([0x39, 5]), "フラグが点数 1 を超過"),
        (header(1) + struct.pack(">H", 0) + b"\0\0"
         + bytes([0x01, 0, 0]), "座標列が切断"),
        (header(1) + struct.pack(">H", 2) + b"\0\0"
         + bytes([0x31]), "フラグ列が切断"),
        (header(1) + struct.pack(">H", 0)
         + struct.pack(">H", 10) + bytes([0x31]),
         "命令列が切断"),
        (header(-1) + b"\0", "コンポーネント列が切断"),
        (composite_raw(flags=0x0102)
         + struct.pack(">H", 10), "複合グリフの命令列が切断"),
        (simple_raw() + b"\x01", "非ゼロバイト"),
        (header(-2) + b"\0" * 8, "輪郭数 -2 が -2以下"),
        (header(-3) + b"\0" * 8, "輪郭数 -3 が -2以下"),
        (b"\x01\0\0", "ヘッダ長未満の非ゼロデータ"),
        (header(0) + b"\x01", "instructionLength がない"),
        (header(2) + struct.pack(">H", 0), "endPts"),
    ]
    for raw, needle in cases:
        err = loca_interval_error(raw, [0, len(raw)])
        check(f"loca intervals: {needle}",
              err is not None and err[0] == mp.TH070
              and needle in err[1], str(err))


def loca_values_error(values, fmt):
    font = StubFont([], {})
    try:
        mp._check_loca_values(font, values, fmt, "loca")
    except mp.ModifyError as e:
        return str(e)
    return None


def test_loca_values():
    class IntSub(int):
        pass

    for values, fmt, label in (
            ([0, 40, 66, 92], 1, "long valid"),
            ([0, 40, 66, 92], 0, "short valid"),
            ([0], 1, "single"),
            ([IntSub(0), IntSub(40)], 1, "int subclass"),
            ((0, 40, 40), 1, "tuple equal neighbours")):
        check(f"loca values: {label} passes",
              loca_values_error(values, fmt) is None)
    for values, fmt, needle in (
            ([0, 41], 0, "短形式 loca で"),
            ([0, True], 1, "整数でなく"),
            ([0, 1.5], 1, "整数でなく"),
            ([0, "40"], 1, "整数でなく"),
            ([0, 92, 66], 1, "逆転し"),
            ([-2, 40], 1, "長形式 loca で"),
            ([0, 131072], 0, "短形式 loca で"),
            ([0, 0x100000000], 1, "長形式 loca で")):
        err = loca_values_error(values, fmt)
        check(f"loca values: {needle} ({values!r})",
              err is not None and needle in err, str(err))


# ------------------------------------------------------------ structure

def structure_error(font):
    try:
        mp._check_glyph_structure(font)
    except mp.ModifyError as e:
        return e.code, str(e)
    return None


def structure_font(raw, name="H"):
    order = [".notdef", name]
    return StubFont(order, {".notdef": raw_glyph(b""),
                            name: raw_glyph(raw)})


def test_structure_check_raw():
    check("structure: valid simple passes",
          structure_error(structure_font(simple_raw())) is None)
    check("structure: bytearray raw passes",
          structure_error(
              structure_font(bytearray(simple_raw()))) is None)
    anchor_font = StubFont(
        [".notdef", "S", "H"],
        {".notdef": raw_glyph(b""),
         "S": raw_glyph(simple_raw(n_points=10)),
         "H": raw_glyph(
             header(-1)
             + struct.pack(">HH", 0x0022, 1) + b"\0\0"
             + struct.pack(">HH", 0x0001, 1)
             + struct.pack(">HH", 3, 4))})
    check("structure: composite anchor passes",
          structure_error(anchor_font) is None)
    cases = [
        (header(2) + struct.pack(">HH", 5, 3) + b"\0\0"
         + bytes([0x31]) * 6, "単調非減少でない"),
        (header(1) + struct.pack(">H", 0) + b"\0\0"
         + bytes([0x39, 5]), "フラグが点数を超過"),
        (header(1) + struct.pack(">H", 0) + b"\0\0"
         + bytes([0x01, 0, 0]), "座標列が切断"),
        (composite_raw(flags=0x004A), "scale 系フラグが複数"),
        (composite_raw(flags=0x180A, args=b"\0\0\0\0"),
         "両方立っており"),
        (header(-2) + b"\0" * 8, "輪郭数 -2 が -2以下"),
        (composite_raw(gid=9), "範囲外"),
        (simple_raw() + b"\x01", "非ゼロ"),
    ]
    for raw, needle in cases:
        err = structure_error(structure_font(raw))
        check(f"structure: {needle}",
              err is not None and err[0] == mp.TH070
              and needle in err[1], str(err))


# ------------------------------------------------------------- outline

def test_outline_direct():
    empty = raw_glyph(b"")
    simple = raw_glyph(header(2) + struct.pack(">HH", 9, 19)
                       + b"\0\0")
    comp = raw_glyph(header(-1)
                     + struct.pack(">HH", 0x0022, 1) + b"\0\0"
                     + struct.pack(">HH", 0x0002, 1) + b"\0\0")
    nested = raw_glyph(composite_raw(gid=2))
    unknown_comp = raw_glyph(composite_raw(gid=9))
    cycle = raw_glyph(composite_raw(gid=5))
    font = StubFont(
        [".notdef", "S", "C", "N", "U", "Y"],
        {".notdef": empty, "S": simple, "C": comp,
         "N": nested, "U": unknown_comp, "Y": cycle})
    req, overflow = mp._outline_maxp_actual(font)
    # C: 40点・4輪郭・2要素・深さ1 / N: 40点・4輪郭・1要素・深さ2
    # U・Y は不明 (要素数だけ数える)。
    check("outline direct: composite/nested/unknown/cycle",
          req == (20, 2, 40, 4, 2, 2) and overflow is None,
          f"req={req} overflow={overflow}")
    # 展開済み複合 (要素なし) は深さ1・要素0。
    expanded = Glyph()
    expanded.numberOfContours = -1
    expanded.components = []
    font2 = StubFont([".notdef", "E"],
                     {".notdef": empty, "E": expanded})
    req, overflow = mp._outline_maxp_actual(font2)
    check("outline direct: expanded empty composite depth",
          req == (0, 0, 0, 0, 0, 1) and overflow is None,
          f"req={req}")
    # 複合点数の超過が輪郭数より先に立つ。
    big = raw_glyph(header(1) + struct.pack(">H", 39999) + b"\0\0")
    big_comp = raw_glyph(header(-1)
                         + struct.pack(">HH", 0x0022, 1) + b"\0\0"
                         + struct.pack(">HH", 0x0002, 1) + b"\0\0")
    font3 = StubFont([".notdef", "B", "C"],
                     {".notdef": empty, "B": big, "C": big_comp})
    req, overflow = mp._outline_maxp_actual(
        font3, stop_at_overflow=True)
    check("outline direct: composite points overflow first",
          overflow == ("C", "maxCompositePoints")
          and req[2] == 65536, f"req={req} overflow={overflow}")
    try:
        gen._check_outline_maxp_overflow(font3)
        err = None
    except gen.GenerateError as e:
        err = (e.code, str(e))
    check("generate outline: composite points overflow",
          err is not None and err[0] == "TH063"
          and "maxCompositePoints" in err[1], str(err))
    try:
        gen._check_outline_maxp_overflow(font)
        err = None
    except gen.GenerateError as e:
        err = (e.code, str(e))
    check("generate outline: direct composite passes",
          err is None, str(err))


# ----------------------------------------------------------- num glyphs

def num_glyphs_error(font):
    try:
        mp._check_num_glyphs(font)
    except mp.ModifyError as e:
        return e.code, str(e)
    return None


def test_num_glyphs_contour_scan():
    class IntSub(int):
        pass

    class BytesSub(bytes):
        pass

    class StrSub(str):
        pass

    font = mp.open_input(DEJAVU)
    try:
        order = list(font.getGlyphOrder())
        glyphs = font["glyf"].glyphs
        glyph = glyphs["H"]
        saved = dict(glyph.__dict__)
        check("num glyphs: real font passes",
              num_glyphs_error(font) is None)
        cases = [
            ({"data": header(-2) + b"\0" * 8}, "輪郭数 -2"),
            ({"data": bytearray(header(-3) + b"\0" * 8)},
             "輪郭数 -3"),
            ({"data": None, "numberOfContours": -2}, "輪郭数 -2"),
            ({"data": None, "numberOfContours": IntSub(-2)},
             "輪郭数 -2"),
            ({"data": header(-3) + b"\0" * 8,
              "numberOfContours": -2}, "輪郭数 -3"),
            ({"data": BytesSub(header(-2) + b"\0" * 8)},
             "輪郭数 -2"),
        ]
        for index, (fields, needle) in enumerate(cases):
            glyph.__dict__.clear()
            glyph.__dict__.update(saved)
            glyph.__dict__.update(fields)
            err = num_glyphs_error(font)
            check(f"num glyphs: {needle} case{index}",
                  err is not None and err[0] == mp.TH070
                  and needle in err[1], str(err))
        glyph.__dict__.clear()
        glyph.__dict__.update(saved)
        glyph.__dict__["numberOfContours"] = True
        check("num glyphs: bool contour count not counted",
              num_glyphs_error(font) is None)
        glyph.__dict__.clear()
        glyph.__dict__.update(saved)
        # 欠落グリフの先頭文面。
        removed = glyphs.pop("H")
        try:
            err = num_glyphs_error(font)
        finally:
            glyphs["H"] = removed
        check("num glyphs: absent glyph raises",
              err is not None and "'H'" in err[1], str(err))
        # str サブクラス名の順も受理する。
        font.glyphOrder = [StrSub(name) for name in order]
        try:
            check("num glyphs: str subclass order passes",
                  num_glyphs_error(font) is None)
        finally:
            font.glyphOrder = order
    finally:
        font.close()


# -------------------------------------------------------- cmap and post

def cmap_dict_error(fmt, cmap, order_set):
    try:
        mp._check_cmap_dict(fmt, cmap, order_set, "cmap")
    except mp.ModifyError as e:
        return str(e)
    return None


def test_cmap_dict_bulk():
    class IntSub(int):
        pass

    class StrSub(str):
        pass

    order_set = {".notdef", "H", "I"}
    check("cmap dict: valid passes",
          cmap_dict_error(4, {0x48: "H", 0x49: "I"},
                          order_set) is None)
    check("cmap dict: empty passes",
          cmap_dict_error(6, {}, order_set) is None)
    check("cmap dict: subclasses accepted",
          cmap_dict_error(4, {IntSub(0x48): StrSub("H")},
                          order_set) is None)
    for fmt, cmap, needle in (
            (4, {True: "H"}, "キー True が不正"),
            (4, {0x10000: "H"}, "キー 65536 が不正"),
            (4, {0x48: "Z"}, "glyphOrder になく"),
            (4, {0x48: ["H"]}, "glyphOrder になく"),
            (6, {0: "H", 0xFFFF: "I"}, "entryCount")):
        err = cmap_dict_error(fmt, cmap, order_set)
        check(f"cmap dict: {needle}",
              err is not None and needle in err, str(err))


def test_name_helpers_and_post():
    class StrSub(str):
        pass

    check("names: exact str list",
          mp._all_str_names(["H", "I"]) is True
          and mp._all_nonempty_str_names(["H"]) is True)
    check("names: str subclass accepted",
          mp._all_str_names([StrSub("H")]) is True
          and mp._all_nonempty_str_names([StrSub("H")]) is True)
    check("names: empty and non-str rejected",
          mp._all_nonempty_str_names([""]) is False
          and mp._all_str_names(["H", 1]) is False)
    check("names latin1: short latin-1 passes",
          mp._names_latin1_short(["H", "é"]) is True)
    check("names latin1: long/non-latin1/subclass fall back",
          mp._names_latin1_short(["x" * 256]) is False
          and mp._names_latin1_short(["漢"]) is False
          and mp._names_latin1_short([StrSub("H")]) is False
          and mp._names_latin1_short([]) is False)

    font = mp.open_input(DEJAVU)
    try:
        order = list(font.getGlyphOrder())
        post = font["post"]
        extra = list(post.extraNames)
        check("post content: real font passes",
              _post_error(font) is None)
        # compiler180 (F7): 追加名=標準名 ("A") は名前保存的
        # 正規化として受理される。
        post.extraNames = extra + ["A"]
        try:
            err = _post_error(font)
        finally:
            post.extraNames = extra
        check("post content: standard extra name accepted",
              err is None, str(err))
        for appended, needle in (
                (["x" * 256], "255文字以下"),
                (["漢字"], "latin-1 で書けず"),
                (["ZZZunused133"], "末尾の追加名")):
            post.extraNames = extra + appended
            try:
                err = _post_error(font)
            finally:
                post.extraNames = extra
            check(f"post content: {needle}",
                  err is not None and needle in err, str(err))
        # glyphOrder 名の長さ・latin-1 (post 形式2.0)。
        for bad_name, needle in (("x" * 256, "255文字を超え"),
                                 ("漢字", "latin-1 で書けず")):
            font.glyphOrder = [order[0], bad_name] + order[2:]
            try:
                err = _glyph_order_error(font)
            finally:
                font.glyphOrder = order
            check(f"glyph order post2: {needle}",
                  err is not None and needle in err, str(err))
    finally:
        font.close()


def _post_error(font):
    try:
        mp._check_post_content(font)
    except mp.ModifyError as e:
        return str(e)
    return None


def _glyph_order_error(font):
    try:
        mp._check_glyph_order(font)
    except mp.ModifyError as e:
        return str(e)
    return None


# -------------------------------------------------------------- pipeline

def test_pipeline_anchors():
    cases = [
        ("dejavu_H", DEJAVU,
         'glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
         ' Baseline.AlignToGrid(); }'),
        ("dejavu_capitals", DEJAVU,
         (ROOT / "examples/modify-capitals.tsharp").read_text()),
        ("saz_extremes", SAZANAMI,
         'glyph("uni6F22") { ' + " ".join(
             f"Contour[{i}].Extremes.{side}.AlignToGrid();"
             for i in range(7) for side in ("Left", "Top"))
         + " }"),
        ("saz_selector", SAZANAMI,
         'unsafe(IgnoreDof) glyph("uni6F22") {'
         ' VerticalPair.Leftmost.AlignToGrid();'
         ' HorizontalBar.Middle.AlignToGrid(); }'),
    ]
    with tempfile.TemporaryDirectory() as td:
        for label, font_path, src in cases:
            out = Path(td) / f"{label}.ttf"
            msrc.modify_source(
                font_path, out, mp.ModifyConfig(), src)
            digest = hashlib.sha256(out.read_bytes()).hexdigest()
            check(f"pipeline anchor SHA-256 ({label})",
                  digest == ANCHORS[label], digest[:16])


def main():
    test_expand_kind_branch()
    test_expand_real_fonts()
    test_glyph_compile_dirty()
    test_loca_intervals()
    test_loca_values()
    test_structure_check_raw()
    test_outline_direct()
    test_num_glyphs_contour_scan()
    test_cmap_dict_bulk()
    test_name_helpers_and_post()
    test_pipeline_anchors()
    print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
    return 0 if all(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
