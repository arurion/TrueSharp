#!/usr/bin/env python3
"""compiler151 system C: hangul-syllables example.

Pins the measured behaviour documented for
examples/hangul-syllables.tsharp (literal 가 / 나 / 다 /
라 / 마 / 바 / 사): the example compiles warning-free and
reads back with the documented glyph order (uniXXXX post
names), bboxes, instruction lengths, hmtx, vertical
metrics and no GSUB/GPOS/GDEF/COLR/CPAL table; cmap
Format 4 and 12 both bind the 8 documented codepoints;
advance 1200 is not the fullwidth 2048 and that convention
is not enforced (사 at 2048 + rsb 1098 warning-free, at
2048 with rsb 250 left TH202); jamo composition is not
made (no GSUB/GPOS/GDEF), sequence names (decomposed
가 / 한, compatibility ㄱㅏ, 각, 한글 / 가나) are
dead while the parts bind separately and neither form is
normalised into the other; no romanisation, jamo, filler,
tone-mark, won-sign (won included) or uni/u name binds;
uniAC00 declared next to literal 가 stops with TH050
while ga and 가.alt coexist dead; the same literal twice
is TH050; the rest of the script (all 11172 syllables
with empty contours, jamo, compatibility jamo, Extended
-A/B, halfwidth letters, tone marks) binds literally,
jamo get no automatic advance, and the won signs bind
only as literals; OS/2 ulUnicodeRange 0x1 and
ulCodePageRange 0 split as 가 (and 힣 / ㄱ / ᄀ / ᅡ / ᆨ /
₩ / ￦ / halfwidth / Extended-A/B) alone 0/0, space alone
0x1/0, Latin A alone 0x1/0x20000001; omitting metrics()
drops only the asymmetric 사 1200 -> 1150, advance 4096
warns TH202 and 700 warns TH201 + TH202 but both build;
Baseline is accepted on 가 / 나 / 라 / 마 / 바 / 사
(replacing Extremes.Bottom, 나 and 바 despite their
300 / -500 parts) but TH004 on 다; CapHeight is accepted
only on 가 (top 1750 = head.yMax, replacing Extremes.Top,
sCapHeight stays 0) and TH004 on the rest at top 1600;
XHeight / Descender are TH004 on all seven (Descender
including 바 at -500); HorizontalBar.Middle is accepted
on 나 / 바 / 사 (replacing Extremes.Bottom), TH068 on
가 / 다 and TH004 on 라 / 마; VerticalPair.Leftmost is
accepted on all seven and replacing Extremes.Left works
on all seven; and the examples/ file list, setup.py
EXAMPLES and MANIFEST.in examples entries agree
mechanically (checked with no generated file left in
examples/).

Counts here are this suite only.  Not a GA/freeze/
completion declaration; beta2 maintenance mode, version
unchanged.  Shaper behaviour (jamo composition and
decomposition, NFC/NFD normalisation, compatibility jamo
handling, filler insertion, tone-mark placement,
fallback) and rasterizer rendering (including vertical
writing) are not verified by this suite.
"""
from __future__ import annotations

import ast
import copy
import json
import re
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
EXAMPLE = ROOT / "examples" / "hangul-syllables.tsharp"
OUTLINE = ROOT / "examples" / "outline-hangul.json"
RESULTS = []
GLYPHS = ["가", "나", "다", "라", "마", "바", "사"]
POST = ["uniAC00", "uniB098", "uniB2E4", "uniB77C",
        "uniB9C8", "uniBC14", "uniC0AC"]


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run_cli(src_path, outline_path, out_path):
    cmd = CLI + ["--no-config", str(src_path)]
    if outline_path is not None:
        cmd += ["--outline-json", str(outline_path)]
    cmd += ["-o", str(out_path)]
    return subprocess.run(cmd, capture_output=True, text=True,
                          cwd=ROOT)


def materialise(path):
    from fontTools.ttLib import TTFont
    f = TTFont(str(path))
    data = Path(path).read_bytes()
    checksum = sum(
        struct.unpack(">I", data[i:i + 4])[0]
        for i in range(0, len(data) // 4 * 4, 4)) & 0xFFFFFFFF
    return {
        "order": f.getGlyphOrder(),
        "cmap_subs": [(t.format, t.platformID, t.platEncID,
                       dict(t.cmap))
                      for t in f["cmap"].tables],
        "hmtx": {g: f["hmtx"][g] for g in f.getGlyphOrder()},
        "bbox": {g: (f["glyf"][g].xMin, f["glyf"][g].yMin,
                     f["glyf"][g].xMax, f["glyf"][g].yMax)
                 if f["glyf"][g].numberOfContours else None
                 for g in f.getGlyphOrder()},
        "instr": {g: len(f["glyf"][g].program.bytecode)
                  if getattr(f["glyf"][g], "program", None)
                  else 0
                  for g in f.getGlyphOrder()},
        "head_bbox": (f["head"].xMin, f["head"].yMin,
                      f["head"].xMax, f["head"].yMax),
        "hhea": (f["hhea"].ascent, f["hhea"].descent,
                 f["hhea"].advanceWidthMax),
        "os2": (f["OS/2"].sTypoAscender,
                f["OS/2"].sTypoDescender,
                f["OS/2"].usWinAscent, f["OS/2"].usWinDescent,
                f["OS/2"].sxHeight, f["OS/2"].sCapHeight),
        "unicode_ranges": (f["OS/2"].ulUnicodeRange1,
                           f["OS/2"].ulUnicodeRange2,
                           f["OS/2"].ulUnicodeRange3,
                           f["OS/2"].ulUnicodeRange4),
        "codepage_ranges": (f["OS/2"].ulCodePageRange1,
                            f["OS/2"].ulCodePageRange2),
        "tables": set(f.keys()),
        "bytes": len(data),
        "checksum": checksum,
    }


def cmap_by_format(font):
    return {fmt: cmap for fmt, _, _, cmap in font["cmap_subs"]}


def run_variant(src, outline):
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        (td / "probe.tsharp").write_text(src, encoding="utf-8")
        outline_path = None
        if outline is not None:
            outline_path = td / "probe.json"
            outline_path.write_text(
                json.dumps(outline, ensure_ascii=False),
                encoding="utf-8")
        r = run_cli(td / "probe.tsharp", outline_path,
                    td / "out.ttf")
        font = (materialise(td / "out.ttf")
                if r.returncode == 0 else None)
        return r.returncode, r.stdout + r.stderr, font


ANCHORS = ("Contour[0].Extremes.Left.AlignToGrid(); "
           "Contour[0].Extremes.Bottom.AlignToGrid();")


def named_src(names):
    return "".join(f'glyph("{n}") {{ {ANCHORS} }}\n'
                   for n in names)


def named_outline(outline, names):
    shape = outline["glyphs"]["다"]
    return {"unitsPerEm": 2048,
            "glyphs": {n: copy.deepcopy(shape) for n in names}}


def main():
    src = EXAMPLE.read_text(encoding="utf-8")
    code = src[src.index('metrics("가")'):]
    outline = json.loads(OUTLINE.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "hangul.ttf"
        r = run_cli(EXAMPLE, OUTLINE, out)
        check("hangul example compiles warning-free",
              r.returncode == 0 and "warning" not in
              (r.stdout + r.stderr).lower(),
              f"rc={r.returncode}")
        font = materialise(out)
    check("glyph order (uniXXXX post names)",
          font["order"] == [".notdef"] + POST + ["space"],
          f"{font['order']}")
    subs = {(fmt, pid, eid) for fmt, pid, eid, _
            in font["cmap_subs"]}
    check("cmap subtable formats/platforms",
          subs == {(4, 3, 1), (12, 3, 10)}, f"{subs}")
    expected_cmap = {0x20: "space", 0xAC00: "uniAC00",
                     0xB098: "uniB098", 0xB2E4: "uniB2E4",
                     0xB77C: "uniB77C", 0xB9C8: "uniB9C8",
                     0xBC14: "uniBC14", 0xC0AC: "uniC0AC"}
    by_fmt = cmap_by_format(font)
    check("Format 4 and 12 both bind the 8 codepoints",
          by_fmt.get(4) == expected_cmap
          and by_fmt.get(12) == expected_cmap,
          f"{by_fmt}")
    check("bboxes",
          [font["bbox"][g] for g in POST] == [
              (200, 0, 1000, 1750), (200, 0, 1000, 1600),
              (200, 350, 1000, 1600), (200, 0, 1000, 1600),
              (200, 0, 1000, 1600), (200, -500, 1000, 1600),
              (200, 0, 950, 1600)],
          f"{font['bbox']}")
    check("instruction lengths 26/26/14/14/26/14/14",
          [font["instr"][g] for g in POST]
          == [26, 26, 14, 14, 26, 14, 14],
          f"{font['instr']}")
    check("hmtx",
          [font["hmtx"][g] for g in POST + ["space"]] == [
              (1200, 200)] * 7 + [(512, 0)],
          f"{font['hmtx']}")
    check("head bbox",
          font["head_bbox"] == (100, -500, 1000, 1750),
          f"{font['head_bbox']}")
    check("hhea ascent/descent/advanceWidthMax",
          font["hhea"] == (1750, -500, 1200), f"{font['hhea']}")
    check("OS/2 typo/win/x-height/cap-height",
          font["os2"] == (1750, -500, 1750, 500, 0, 0),
          f"{font['os2']}")
    check("ulUnicodeRange 0x1/0/0/0",
          font["unicode_ranges"] == (0x1, 0, 0, 0),
          f"{[hex(x) for x in font['unicode_ranges']]}")
    check("ulCodePageRange 0/0",
          font["codepage_ranges"] == (0, 0),
          f"{font['codepage_ranges']}")
    check("no GSUB/GPOS/GDEF/COLR/CPAL table",
          not ({"GSUB", "GPOS", "GDEF", "COLR", "CPAL"}
               & font["tables"]),
          f"{sorted(font['tables'])}")
    check("1608 bytes, overall checksum 0xB1B0AFBA",
          font["bytes"] == 1608
          and font["checksum"] == 0xB1B0AFBA,
          f"{font['checksum']:#010x} bytes={font['bytes']}")

    # Omitting metrics(): only asymmetric 사 drops.
    no_metrics = re.sub(r'metrics\("[^"]+"\) \{[^}]*\}\n',
                        "", code)
    rc, out, font = run_variant(no_metrics, outline)
    check("no metrics: 사 1200->1150, rest reproduced",
          rc == 0 and "warning" not in out.lower()
          and font["hmtx"]["uniC0AC"] == (1150, 200)
          and font["hmtx"]["uniAC00"] == (1200, 200)
          and font["hmtx"]["uniBC14"] == (1200, 200)
          and font["hmtx"]["space"] == (512, 0),
          f"rc={rc}")

    # Fullwidth convention not enforced.
    old = ('metrics("사") {\n  advance = 1200.funits;\n'
           '  lsb = 200.funits;\n  rsb = 250.funits;')
    assert code.count(old) == 1
    variant = code.replace(
        old, 'metrics("사") {\n  advance = 2048.funits;\n'
             '  lsb = 200.funits;\n  rsb = 1098.funits;', 1)
    rc, out, font = run_variant(variant, outline)
    check("사 advance 2048 + rsb 1098 warning-free",
          rc == 0 and "warning" not in out.lower()
          and font["hmtx"]["uniC0AC"] == (2048, 200),
          f"rc={rc}")
    for value, codes in (("2048", ("TH202",)),
                         ("4096", ("TH202",)),
                         ("700", ("TH201", "TH202"))):
        old = 'metrics("사") {\n  advance = 1200'
        assert code.count(old) == 1
        variant = code.replace(
            old, f'metrics("사") {{\n  advance = {value}', 1)
        rc, out, font = run_variant(variant, outline)
        check(f"사 advance {value} (rsb 250) -> "
              f"{'+'.join(codes)} but builds",
              rc == 0 and all(c in out for c in codes)
              and font["hmtx"]["uniC0AC"] == (int(value), 200),
              f"rc={rc}")

    # No romanisation / jamo / filler / tone / won / uni
    # name binds.
    dead_batches = (
        ("romanisation names bind nothing",
         ["ga", "na", "da", "ra", "ma", "ba", "sa",
          "hangulga", "ga-hangul", "hangul-ga", "syllablega",
          "hangulsyllablega", "gahangul",
          "ga-hangul-syllable", "hangul-syllable-ga",
          "hangul", "syllable", "hangeul", "hanguljamo",
          "jamo", "choseong", "jungseong", "jongseong",
          "batchim"]),
        ("jamo names bind nothing",
         ["kiyeok", "nieun", "tikeut", "rieul", "mieum",
          "pieup", "sios", "giyeok", "giyeog",
          "choseongkiyeok", "jungseonga",
          "jongseongkiyeok", "hangulkiyeok",
          "hangulletterkiyeok", "letterkiyeok",
          "kiyeokhangul", "kiyeok-a", "a-hangul",
          "hangula"]),
        ("filler/tone-mark names bind nothing",
         ["filler", "choseongfiller", "jungseongfiller",
          "hangulfiller", "hangulsingledottonemark",
          "singledottonemark", "doubledottonemark",
          "tonemark"]),
        ("won-sign names bind nothing (won too)",
         ["won", "Won", "wonsign", "won-sign", "wonhangul",
          "hangulwon", "koreanwon", "won-kr", "krw", "KRW"]),
        ("uni/u names bind nothing",
         ["uniAC00", "uAC00", "uniB098", "uB098",
          "uni1100", "uni3131"]),
    )
    for label, names in dead_batches:
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and cmap_by_format(font).get(4) == {}
              and cmap_by_format(font).get(12) == {},
              f"rc={rc}")

    rc, out, _ = run_variant(
        named_src(["uniAC00", "가"]),
        named_outline(outline, ["uniAC00", "가"]))
    check("uniAC00 + literal 가 -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["ga", "가"]),
        named_outline(outline, ["ga", "가"]))
    check("ga dead next to literal 가",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "ga", "uniAC00"]
          and cmap_by_format(font).get(4) == {0xAC00: "uniAC00"},
          f"rc={rc}")
    suffixed = ["가.alt", "가.mark", "사.alt"]
    rc, out, font = run_variant(
        named_src(suffixed), named_outline(outline, suffixed))
    check("suffixed literals bind nothing, _AC00.alt posts",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_AC00.alt",
                                "_AC00.mark", "_C0AC.alt"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["가.alt", "가"]),
        named_outline(outline, ["가.alt", "가"]))
    check("가.alt dead next to 가",
          rc == 0 and font["order"] == [".notdef", "_AC00.alt",
                                        "uniAC00"]
          and cmap_by_format(font).get(4) == {0xAC00: "uniAC00"},
          f"rc={rc}")
    sequences = ["가", "한", "ㄱㅏ", "각",
                 "한글", "가나"]
    rc, out, font = run_variant(
        named_src(sequences),
        named_outline(outline, sequences))
    check("decomposed/compat/two-syllable names bind nothing",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [
              ".notdef", "_1100_1161", "_1112_1161_11AB",
              "_3131_314F", "_AC00_11A8", "_D55C_AE00",
              "_AC00_B098"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    for label, names, order, cmap in (
            ("가 dead next to ᄀ, ᅡ and 가, parts bind",
             ["가", "ᄀ", "ᅡ", "가"],
             [".notdef", "_1100_1161", "uni1100", "uni1161",
              "uniAC00"],
             {0x1100: "uni1100", 0x1161: "uni1161",
              0xAC00: "uniAC00"}),
            ("한 dead next to ᄒ, ᅡ, ᆫ and 한, parts bind",
             ["한", "ᄒ", "ᅡ", "ᆫ", "한"],
             [".notdef", "_1112_1161_11AB", "uni1112",
              "uni1161", "uni11AB", "uniD55C"],
             {0x1112: "uni1112", 0x1161: "uni1161",
              0x11AB: "uni11AB", 0xD55C: "uniD55C"}),
            ("ㄱㅏ dead next to ㄱ, ㅏ and 가, parts bind",
             ["ㄱㅏ", "ㄱ", "ㅏ", "가"],
             [".notdef", "_3131_314F", "uni3131", "uni314F",
              "uniAC00"],
             {0x3131: "uni3131", 0x314F: "uni314F",
              0xAC00: "uniAC00"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")
    rc, out, _ = run_variant(
        named_src(["가", "가"]), named_outline(outline, ["가"]))
    check("same literal twice -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")

    # Rest of the script binds literally (unassigned
    # codepoints not included).  All syllables at once
    # with empty contours.
    syllables = [chr(cp) for cp in range(0xAC00, 0xD7A4)]
    rc, out, font = run_variant(
        "".join(f'glyph("{n}") {{}}\n' for n in syllables),
        {"unitsPerEm": 2048,
         "glyphs": {n: {"contours": []} for n in syllables}})
    cmap = cmap_by_format(font).get(4, {}) if font else {}
    check("all syllables U+AC00..U+D7A3 (11172) bind",
          rc == 0 and len(cmap) == 11172
          and cmap.get(0xAC00) == "uniAC00"
          and cmap.get(0xD7A3) == "uniD7A3",
          f"rc={rc} cmap={len(cmap)}")
    halfwidth = [cp for a, b in
                 [(0xFFA0, 0xFFBE), (0xFFC2, 0xFFC7),
                  (0xFFCA, 0xFFCF), (0xFFD2, 0xFFD7),
                  (0xFFDA, 0xFFDC)]
                 for cp in range(a, b + 1)]
    for label, cps, first, last in (
            ("jamo U+1100..U+11FF (256) bind",
             range(0x1100, 0x1200),
             (0x1100, "uni1100"), (0x11FF, "uni11FF")),
            ("compat jamo U+3131..U+318E (94) bind",
             range(0x3131, 0x318F),
             (0x3131, "uni3131"), (0x318E, "uni318E")),
            ("jamo Extended-A U+A960..U+A97C (29) bind",
             range(0xA960, 0xA97D),
             (0xA960, "uniA960"), (0xA97C, "uniA97C")),
            ("jamo Extended-B (72) bind",
             list(range(0xD7B0, 0xD7C7))
             + list(range(0xD7CB, 0xD7FC)),
             (0xD7B0, "uniD7B0"), (0xD7FB, "uniD7FB")),
            ("halfwidth letters (52) bind",
             halfwidth,
             (0xFFA0, "uniFFA0"), (0xFFDC, "uniFFDC")),
            ("tone marks U+302E/U+302F bind",
             [0x302E, 0x302F],
             (0x302E, "uni302E"), (0x302F, "uni302F")),
            ("won signs U+20A9/U+FFE6 bind literally",
             [0x20A9, 0xFFE6],
             (0x20A9, "uni20A9"), (0xFFE6, "uniFFE6"))):
        names = [chr(cp) for cp in cps]
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        cmap = cmap_by_format(font).get(4, {}) if font else {}
        check(label,
              rc == 0 and len(cmap) == len(names)
              and cmap.get(first[0]) == first[1]
              and cmap.get(last[0]) == last[1],
              f"rc={rc} cmap={len(cmap)}")
    # Jamo: no automatic advance.
    jamo = ["ᄀ", "ᅡ", "ᆨ", "ㄱ", "ㅏ"]
    rect = {"contours": [[
        {"x": 150, "y": 0, "onCurve": True},
        {"x": 950, "y": 0, "onCurve": True},
        {"x": 950, "y": 700, "onCurve": True},
        {"x": 150, "y": 700, "onCurve": True}]]}
    rc, out, font = run_variant(
        named_src(jamo),
        {"unitsPerEm": 2048,
         "glyphs": {n: copy.deepcopy(rect) for n in jamo}})
    check("jamo advance is not automatic (1100)",
          rc == 0 and "warning" not in out.lower()
          and [font["hmtx"][g] for g in
               ("uni1100", "uni1161", "uni11A8", "uni3131",
                "uni314F")]
          == [(1100, 150)] * 5,
          f"rc={rc}")

    # Range bits isolated.
    for label, names, ur, cp in (
            ("가 alone", ["가"], (0, 0, 0, 0), (0, 0)),
            ("힣 alone", ["힣"], (0, 0, 0, 0), (0, 0)),
            ("compat ㄱ alone", ["ㄱ"], (0, 0, 0, 0), (0, 0)),
            ("choseong ᄀ alone", ["ᄀ"], (0, 0, 0, 0), (0, 0)),
            ("jungseong ᅡ alone", ["ᅡ"], (0, 0, 0, 0), (0, 0)),
            ("jongseong ᆨ alone", ["ᆨ"], (0, 0, 0, 0), (0, 0)),
            ("won sign alone", ["₩"], (0, 0, 0, 0), (0, 0)),
            ("fullwidth won alone", ["￦"],
             (0, 0, 0, 0), (0, 0)),
            ("halfwidth letter alone", ["ﾡ"],
             (0, 0, 0, 0), (0, 0)),
            ("Extended-A jamo alone", ["ꥠ"],
             (0, 0, 0, 0), (0, 0)),
            ("Extended-B jamo alone", ["ퟰ"],
             (0, 0, 0, 0), (0, 0)),
            ("space alone", ["space"], (0x1, 0, 0, 0), (0, 0)),
            ("Latin A alone", ["A"],
             (0x1, 0, 0, 0), (0x20000001, 0))):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(f"range bits: {label}",
              rc == 0 and font["unicode_ranges"] == ur
              and font["codepage_ranges"] == cp,
              f"rc={rc} ur={font['unicode_ranges'] if font else None}")

    # Anchors follow the geometry.
    def insert_selector(glyph, selector):
        old = f'glyph("{glyph}") {{\n  Contour[0].Extremes.Left'
        new = (f'glyph("{glyph}") {{\n'
               f'  {selector}.AlignToGrid();\n'
               '  Contour[0].Extremes.Left')
        assert code.count(old) == 1, (glyph, selector)
        return code.replace(old, new, 1)

    for glyph in ("가", "나", "라", "마", "바", "사"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "Baseline"), outline)
        check(f"{glyph} Baseline accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        insert_selector("다", "Baseline"), outline)
    check("다 Baseline -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        insert_selector("가", "CapHeight"), outline)
    check("가 CapHeight accepted, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("나", "다", "라", "마", "바", "사"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "CapHeight"), outline)
        check(f"{glyph} CapHeight -> TH004",
              rc == 1 and "TH004" in out, f"rc={rc}")
    for selector in ("XHeight", "Descender"):
        for glyph in GLYPHS:
            rc, out, _ = run_variant(
                insert_selector(glyph, selector), outline)
            check(f"{glyph} {selector} -> TH004",
                  rc == 1 and "TH004" in out, f"rc={rc}")
    for glyph in ("나", "바", "사"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    for glyph in ("가", "다"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle -> TH068",
              rc == 1 and "TH068" in out, f"rc={rc}")
    for glyph in ("라", "마"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle -> TH004",
              rc == 1 and "TH004" in out, f"rc={rc}")
    for glyph in GLYPHS:
        rc, out, _ = run_variant(
            insert_selector(glyph, "VerticalPair.Leftmost"),
            outline)
        check(f"{glyph} VerticalPair.Leftmost accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")

    # Replacement forms documented in the example header.
    def replace_selector(glyph, selector, extreme):
        old = f"  Contour[0].Extremes.{extreme}.AlignToGrid();"
        i = code.index(f'glyph("{glyph}")')
        j = code.index(old, i)
        return (code[:j] + f"  {selector}.AlignToGrid();"
                + code[j + len(old):])

    for glyph in ("가", "나", "라", "마", "바", "사"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "Baseline", "Bottom"),
            outline)
        check(f"{glyph} Baseline replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        replace_selector("다", "Baseline", "Bottom"), outline)
    check("다 Baseline replacing Extremes.Bottom -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        replace_selector("가", "CapHeight", "Top"), outline)
    check("가 CapHeight replaces Extremes.Top, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("나", "바", "사"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "HorizontalBar.Middle",
                             "Bottom"),
            outline)
        check(f"{glyph} HorizontalBar replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    for glyph, diag in (("가", "TH068"), ("다", "TH068"),
                        ("라", "TH004"), ("마", "TH004")):
        rc, out, _ = run_variant(
            replace_selector(glyph, "HorizontalBar.Middle",
                             "Bottom"),
            outline)
        check(f"{glyph} HorizontalBar replacing Bottom -> {diag}",
              rc == 1 and diag in out, f"rc={rc}")
    for glyph in GLYPHS:
        rc, out, _ = run_variant(
            replace_selector(glyph, "VerticalPair.Leftmost",
                             "Left"),
            outline)
        check(f"{glyph} VerticalPair replaces Extremes.Left",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")

    # Mechanical list agreement: examples/ == setup.py
    # EXAMPLES (+ README.md, sdist-only) == MANIFEST.in
    # examples entries.  No generated file may be left in
    # examples/ when this runs.
    on_disk = {p.name for p in (ROOT / "examples").iterdir()
               if p.is_file()}
    tree = ast.parse((ROOT / "setup.py").read_text(encoding="utf-8"))
    examples_list = None
    for node in tree.body:
        if (isinstance(node, ast.Assign)
                and any(isinstance(t, ast.Name)
                        and t.id == "EXAMPLES"
                        for t in node.targets)):
            examples_list = ast.literal_eval(node.value)
    check("setup.py EXAMPLES == examples/ minus README.md",
          examples_list is not None
          and set(examples_list) == on_disk - {"README.md"}
          and len(examples_list) == len(set(examples_list)),
          f"disk={len(on_disk)} setup={len(examples_list or [])}")
    manifest = set(re.findall(
        r"examples/([A-Za-z0-9._-]+)",
        (ROOT / "MANIFEST.in").read_text(encoding="utf-8")))
    check("MANIFEST.in examples entries == examples/ files",
          manifest == on_disk,
          f"manifest={len(manifest)} disk={len(on_disk)}")

    for doc in ("examples/README.md", "docs/examples.md",
                "docs/tutorial.md", "docs/faq.md"):
        text = (ROOT / doc).read_text(encoding="utf-8")
        check(f"{doc} mentions hangul example",
              "hangul-syllables.tsharp" in text
              and "outline-hangul.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
