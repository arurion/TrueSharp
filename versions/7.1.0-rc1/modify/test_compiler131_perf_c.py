#!/usr/bin/env python3
"""Compiler131 系統C (性能): 結果不変の高速化の検証。

reports/compiler131-perf-c.md の各件が結果を変えないことを確かめる:
- _check_glyph_compile の正確型経路 (影・内部影・Glyph 自体への
  差し替え/None/削除・__getattr__ 追加・サブクラス、影とクラス側
  不正が併存する場合のメソッド順の優先)。
- _check_glyph_structure の生グリフ内容キャッシュ (単純の点数、
  複合の参照 gid 列と範囲判定・文面が命中時も従来どおり)。
- _raw_glyph_instructions の内容キャッシュ (命中・bytearray 経路・
  上限)。
- _outline_maxp_actual / generate 側超過判定の展開 (欄の優先順と
  stop_at_overflow 時の途中までの要求量)。
- _check_cmap_dict の形式6範囲追跡の限定 (キー形・範囲・文面)。
- 高速展開/コンパイルの endPts Struct 保持 (輪郭数の異なる形で
  stock と同一)。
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
# 高速化前 (compiler131 着手前) の実測アンカー。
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


def glyph_compile_error(font):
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

        class EvilGlyph(Glyph):
            def compile(self, *a, **k):
                return b"EVIL"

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
        # Glyph 自体への差し替え・None・削除・__getattr__ 追加。
        saved = Glyph.compile
        try:
            Glyph.compile = lambda *a, **k: b"EVIL"
            err = glyph_compile_error(font)
            check("glyph compile: Glyph.compile replaced raises",
                  err is not None and err[0] == mp.TH070
                  and "の compile" in err[1], str(err))
            # 影 (後順位) とクラス側不正 (先順位) の併存では
            # メソッド順で先のクラス側 compile が立つ。
            glyph.getMaxpValues = lambda *a, **k: None
            try:
                err = glyph_compile_error(font)
            finally:
                del glyph.getMaxpValues
            check("glyph compile: class-bad before late shadow",
                  err is not None and "の compile" in err[1],
                  str(err))
            Glyph.compile = None
            err = glyph_compile_error(font)
            check("glyph compile: Glyph.compile=None raises",
                  err is not None and err[0] == mp.TH070, str(err))
            del Glyph.compile
            check("glyph compile: Glyph.compile deleted passes",
                  glyph_compile_error(font) is None)
        finally:
            Glyph.compile = saved
        saved_expand = Glyph.expand
        try:
            Glyph.expand = lambda *a, **k: None
            # 影 (compile, 先順位) とクラス側不正 (expand) の
            # 併存では影が立つ。対象グリフは順序上 H より前の
            # グリフでクラス側 expand が先に立つため、影は
            # 順序先頭のグリフへ付ける。
            first_name = font.getGlyphOrder()[0]
            first = glyphs[first_name]
            first.compile = lambda *a, **k: b"EVIL"
            try:
                err = glyph_compile_error(font)
            finally:
                del first.compile
            check("glyph compile: early shadow before class-bad",
                  err is not None
                  and f"{first_name!r} の compile" in err[1],
                  str(err))
        finally:
            Glyph.expand = saved_expand
        try:
            # fontTools モジュール配下のクラスの __getattr__ は
            # 従来判定でも免除される (正確型経路でも同じ)。
            Glyph.__getattr__ = lambda self, name: None
            err = glyph_compile_error(font)
            check("glyph compile: Glyph.__getattr__ exempt",
                  err is None, str(err))
        finally:
            del Glyph.__getattr__
        check("glyph compile: restored passes",
              glyph_compile_error(font) is None)
    finally:
        font.close()


def test_raw_structure_cache():
    mp._GLYPH_RAW_OK_CACHE.clear()
    font = mp.open_input(DEJAVU)
    try:
        mp._check_glyph_structure(font)
        cache_size = len(mp._GLYPH_RAW_OK_CACHE)
        kinds = {type(v).__name__
                 for v in mp._GLYPH_RAW_OK_CACHE.values()}
        check("raw cache: populated with points and composites",
              cache_size > 1000 and kinds == {"int", "tuple"},
              f"size={cache_size} kinds={kinds}")
        mp._check_glyph_structure(font)   # 命中経路
        check("raw cache: repeat structure passes", True)
        # 命中時も gid 範囲判定と文面は従来どおり。順序を短く
        # すると、キャッシュ済み複合の参照が範囲外になる。
        order = font.getGlyphOrder()
        glyphs = font["glyf"].glyphs
        composite_name = next(
            name for name in order
            if glyphs[name].__dict__.get("data")
            and len(glyphs[name].__dict__["data"]) >= 10
            and glyphs[name].__dict__["data"][:2] == b"\xff\xff")
        font.glyphOrder = [composite_name]
        try:
            mp._check_glyph_structure(font)
            err = None
        except mp.ModifyError as e:
            err = (e.code, str(e))
        finally:
            font.glyphOrder = order
        check("raw cache: composite gid range on hit",
              err is not None and err[0] == mp.TH070
              and "範囲外" in err[1], str(err))
    finally:
        font.close()


def test_raw_instructions_cache():
    font = mp.open_input(DEJAVU)
    try:
        glyphs = font["glyf"].glyphs
        samples = [glyphs[name] for name in
                   font.getGlyphOrder()[:200]]
        expected = [mp._raw_glyph_instructions_uncached(
            g.__dict__["data"]) if g.__dict__.get("data")
            and len(g.__dict__["data"]) >= 10 else
            mp._raw_glyph_instructions(g) for g in samples]
        mp._RAW_GLYPH_INSTR_CACHE.clear()
        first = [mp._raw_glyph_instructions(g) for g in samples]
        calls = {"n": 0}
        original = mp._raw_glyph_instructions_uncached

        def counting(raw):
            calls["n"] += 1
            return original(raw)

        mp._raw_glyph_instructions_uncached = counting
        try:
            second = [mp._raw_glyph_instructions(g)
                      for g in samples]
            # bytearray は鍵にせず直接読む。
            raw_glyph = next(
                g for g in samples if g.__dict__.get("data"))
            clone = Glyph()
            clone.data = bytearray(raw_glyph.__dict__["data"])
            via_bytearray = mp._raw_glyph_instructions(clone)
        finally:
            mp._raw_glyph_instructions_uncached = original
        check("raw instr cache: equal and hit avoids rescan",
              first == expected and second == expected
              and calls["n"] == 1, str(calls))
        check("raw instr cache: bytearray path equal",
              via_bytearray == mp._raw_glyph_instructions(
                  raw_glyph))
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


def test_outline_maxp_unroll():
    glyph = Glyph()
    glyph.data = raw_simple(2, 65535)      # 65536点・2輪郭
    font = StubFont([".notdef", "H"],
                    {".notdef": Glyph(), "H": glyph})
    req, overflow = mp._outline_maxp_actual(
        font, stop_at_overflow=True)
    check("outline maxp: stop at first overflow field",
          overflow == ("H", "maxPoints")
          and req == (65536, 0, 0, 0, 0, 0),
          f"req={req} overflow={overflow}")
    req, overflow = mp._outline_maxp_actual(font)
    check("outline maxp: full requirements",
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


def test_cmap_dict():
    order_set = {"H", "I"}
    mp._check_cmap_dict(4, {0x48: "H", 0x49: "I"}, order_set, "cmap")
    check("cmap dict: valid passes", True)
    for fmt, cmap, label in (
            (4, {True: "H"}, "bool key"),
            (4, {"x": "H"}, "str key"),
            (4, {0x10000: "H"}, "key range"),
            (4, {0x48: "Z"}, "unknown name"),
            (6, {0: "H", 0x10000: "I"}, "format6 range")):
        try:
            mp._check_cmap_dict(fmt, cmap, order_set, "cmap")
            err = None
        except mp.ModifyError as e:
            err = e.code
        check(f"cmap dict: {label} raises TH070",
              err == mp.TH070, str(err))


def test_fast_expand_compile_struct_cache():
    font = mp.open_input(DEJAVU)
    try:
        glyf = font["glyf"]
        compared = mismatch = 0
        contour_counts = set()
        for name in font.getGlyphOrder():
            glyph = mp._expand_glyph(glyf, name)
            if not getattr(glyph, "_ts_fast_expanded", False):
                continue
            compared += 1
            contour_counts.add(len(glyph.endPtsOfContours))
            if mp._fast_compile_coordinates(glyph) \
                    != mp._stock_compile_coordinates(glyph):
                mismatch += 1
        check("fast compile: equals stock (DejaVu all)",
              compared > 1000 and mismatch == 0
              and len(contour_counts) > 3,
              f"compared={compared} mismatch={mismatch} "
              f"contours={sorted(contour_counts)[:8]}")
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
    test_glyph_compile_exact_path()
    test_raw_structure_cache()
    test_raw_instructions_cache()
    test_outline_maxp_unroll()
    test_cmap_dict()
    test_fast_expand_compile_struct_cache()
    test_pipeline_anchors()
    print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
    return 0 if all(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
