#!/usr/bin/env python3
"""compiler156 system C: mongolian-letters example.

Pins the measured behaviour documented for
examples/mongolian-letters.tsharp (literal ᠠ / ᠡ / ᠢ /
ᠣ / ᠤ / ᠥ / ᠦ, a / e / i / o / u / oe / ue): the
example compiles warning-free and reads back with the
documented glyph order (uniXXXX post names), bboxes,
instruction lengths, hmtx, vertical metrics and no
GSUB/GPOS/GDEF/COLR/CPAL/vhea/vmtx/VORG table; cmap
Format 4 and 12 both bind the 8 documented codepoints;
contextual forms are not made (no GSUB/GPOS/GDEF, no
vertical metrics), the ee / na / FVS1..4 / vowel
separator / nirugu / soft hyphen / birga / ellipsis /
digit-zero forms bind separately, sequence names (ᠠ+FVS1
/ ᠠ+FVS2 / ᠠ+vowel-separator+ᠡ / ᠠ+nirugu+ᠨ /
ᠠ+ZWJ+ᠡ / ᠨᠠ / ᠠᠡ) are dead while the parts bind
separately; no letter/script name, control/punctuation
name, transliteration digraph or uni/u name binds, but
a / e / i / o / u bind ASCII, oe binds U+0153 (both
coexisting next to literal ᠠ / ᠥ), zero..nine bind
U+0030..U+0039 and ellipsis / comma / colon / hyphen /
period bind U+2026 / U+002C / U+003A / U+002D / U+002E
(ellipsis / comma coexisting next to literal ᠁ / ᠂);
uni1820 declared next to literal ᠠ stops with TH050
while mongoliana coexists dead and suffixed literals
bind nothing; the same literal twice is TH050; the rest
of the block (158 assigned: U+1800..U+1819,
U+1820..U+1878, U+1880..U+18AA) binds literally, the
unassigned gaps U+181A / U+1879 / U+18AB bind too, and
no advance is automatic (controls included); OS/2
ulUnicodeRange 0x1 and ulCodePageRange 0 split as ᠠ
(and FVS1 / vowel separator / nirugu) alone 0/0, space
alone 0x1/0, Latin A alone 0x1/0x20000001, oe alone
0/0; omitting metrics() drops only the asymmetric ᠦ
1200 -> 1120, advance 4096 warns TH202 and 700 warns
TH201 + TH202 but both build; Baseline is accepted on
ᠠ / ᠡ / ᠣ / ᠤ / ᠥ / ᠦ (replacing Extremes.Bottom, ᠡ
and ᠥ despite their 280 / -420 parts) but TH004 on ᠢ;
CapHeight is accepted only on ᠠ (top 1650 = head.yMax,
replacing Extremes.Top, sCapHeight stays 0) and TH004
on the rest at top 1500; XHeight / Descender are TH004
on all seven (Descender including ᠥ at -420);
HorizontalBar.Middle is accepted on ᠡ / ᠥ / ᠦ
(replacing Extremes.Bottom), TH068 on ᠠ / ᠢ and TH004
on ᠣ / ᠤ; VerticalPair.Leftmost is accepted on all
seven and replacing Extremes.Left works on all seven;
and the examples/ file list, setup.py EXAMPLES and
MANIFEST.in examples entries agree mechanically
(checked with no generated file left in examples/).

Counts here are this suite only.  Not a GA/freeze/
completion declaration; beta2 maintenance mode, version
unchanged.  Shaper behaviour (contextual form selection,
free variation selectors, vowel separator, nirugu
joining, vertical layout, fallback) and rasterizer
rendering are not verified by this suite.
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
EXAMPLE = ROOT / "examples" / "mongolian-letters.tsharp"
OUTLINE = ROOT / "examples" / "outline-mongolian.json"
RESULTS = []
GLYPHS = ["ᠠ", "ᠡ", "ᠢ", "ᠣ", "ᠤ", "ᠥ", "ᠦ"]
POST = ["uni1820", "uni1821", "uni1822", "uni1823",
        "uni1824", "uni1825", "uni1826"]


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}", flush=True)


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
    shape = outline["glyphs"]["ᠢ"]
    return {"unitsPerEm": 2048,
            "glyphs": {n: copy.deepcopy(shape) for n in names}}


def main():
    src = EXAMPLE.read_text(encoding="utf-8")
    code = src[src.index('metrics("ᠠ")'):]
    outline = json.loads(OUTLINE.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "mongolian.ttf"
        r = run_cli(EXAMPLE, OUTLINE, out)
        check("mongolian example compiles warning-free",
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
    expected_cmap = {0x20: "space", 0x1820: "uni1820",
                     0x1821: "uni1821", 0x1822: "uni1822",
                     0x1823: "uni1823", 0x1824: "uni1824",
                     0x1825: "uni1825", 0x1826: "uni1826"}
    by_fmt = cmap_by_format(font)
    check("Format 4 and 12 both bind the 8 codepoints",
          by_fmt.get(4) == expected_cmap
          and by_fmt.get(12) == expected_cmap,
          f"{by_fmt}")
    check("bboxes",
          [font["bbox"][g] for g in POST] == [
              (200, 0, 1000, 1650), (200, 0, 1000, 1500),
              (200, 380, 1000, 1500), (200, 0, 1000, 1500),
              (200, 0, 1000, 1500), (200, -420, 1000, 1500),
              (200, 0, 920, 1500)],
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
          font["head_bbox"] == (100, -420, 1000, 1650),
          f"{font['head_bbox']}")
    check("hhea ascent/descent/advanceWidthMax",
          font["hhea"] == (1650, -420, 1200), f"{font['hhea']}")
    check("OS/2 typo/win/x-height/cap-height",
          font["os2"] == (1650, -420, 1650, 420, 0, 0),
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
    check("no vhea/vmtx/VORG table (no vertical metrics)",
          not ({"vhea", "vmtx", "VORG"} & font["tables"]),
          f"{sorted(font['tables'])}")
    check("1492 bytes, overall checksum 0xB1B0AFBA",
          font["bytes"] == 1492
          and font["checksum"] == 0xB1B0AFBA,
          f"{font['checksum']:#010x} bytes={font['bytes']}")

    # Omitting metrics(): only asymmetric ᠦ drops.
    no_metrics = re.sub(r'metrics\("[^"]+"\) \{[^}]*\}\n',
                        "", code)
    rc, out, font = run_variant(no_metrics, outline)
    check("no metrics: ᠦ 1200->1120, rest reproduced",
          rc == 0 and "warning" not in out.lower()
          and font["hmtx"]["uni1826"] == (1120, 200)
          and font["hmtx"]["uni1820"] == (1200, 200)
          and font["hmtx"]["uni1825"] == (1200, 200)
          and font["hmtx"]["space"] == (512, 0),
          f"rc={rc}")

    for value, codes in (("4096", ("TH202",)),
                         ("700", ("TH201", "TH202"))):
        old = 'metrics("ᠦ") {\n  advance = 1200'
        assert code.count(old) == 1
        variant = code.replace(
            old, f'metrics("ᠦ") {{\n  advance = {value}', 1)
        rc, out, font = run_variant(variant, outline)
        check(f"ᠦ advance {value} (rsb 280) -> "
              f"{'+'.join(codes)} but builds",
              rc == 0 and all(c in out for c in codes)
              and font["hmtx"]["uni1826"] == (int(value), 200),
              f"rc={rc}")

    # No letter/script/control/digraph/uni name binds.
    dead_batches = (
        ("letter/script names bind nothing",
         ["mongoliana", "mongoliane", "mongoliani",
          "mongoliano", "mongolianu", "mongolianoe",
          "mongolianue", "mongolianlettera", "lettera",
          "a-mongolian", "mongolian-a", "mongolian",
          "mongol", "MongolianA", "MONGOLIANA", "todo",
          "sibe", "manchu", "aligali", "cha",
          "chawithtwodots", "anusvara", "baluda", "lha",
          "a.mongolian", "a.init", "a.medi", "a.fina",
          "a.isol", "a.vert"]),
        ("control/punctuation names bind nothing",
         ["fvs1", "fvs", "freevariationselectorone",
          "vowelseparator", "mongolianvowelseparator",
          "nirugu", "mongoliannirugu", "birga",
          "mongolianbirga", "fullstop", "fourdots",
          "softhyphen", "mongoliancomma",
          "mongolianfullstop", "mongoliancolon",
          "mongolianellipsis", "mongolianfourdots",
          "manchucomma", "manchufullstop",
          "sibesyllableboundarymarker", "todosofthyphen",
          "mongoliandigitzero", "mongolianzero"]),
        ("transliteration digraphs bind nothing",
         ["ue", "ee", "na", "ang", "ba", "pa", "qa", "ga",
          "ma", "la"]),
        ("uni/u names bind nothing",
         ["uni1820", "u1820", "uni1821", "uni180B",
          "uni180E", "uni180A", "uni00F3"]),
    )
    for label, names in dead_batches:
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and cmap_by_format(font).get(4) == {}
              and cmap_by_format(font).get(12) == {},
              f"rc={rc}")

    # But singles/oe/digits/punctuation bind elsewhere.
    singles = ["a", "e", "i", "o", "u", "oe"]
    rc, out, font = run_variant(
        named_src(singles), named_outline(outline, singles))
    check("a/e/i/o/u bind ASCII, oe binds U+0153",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef"] + singles
          and cmap_by_format(font).get(4) == {
              0x61: "a", 0x65: "e", 0x69: "i", 0x6F: "o",
              0x75: "u", 0x0153: "oe"}
          and cmap_by_format(font).get(12) == {
              0x61: "a", 0x65: "e", 0x69: "i", 0x6F: "o",
              0x75: "u", 0x0153: "oe"},
          f"rc={rc}")
    digits = ["zero", "one", "two", "three", "four", "five",
              "six", "seven", "eight", "nine"]
    rc, out, font = run_variant(
        named_src(digits), named_outline(outline, digits))
    check("zero..nine bind U+0030..U+0039, not Mongolian",
          rc == 0 and "warning" not in out.lower()
          and cmap_by_format(font).get(4) == {
              0x30 + i: name for i, name in enumerate(digits)},
          f"rc={rc}")
    punct = ["ellipsis", "comma", "colon", "hyphen", "period"]
    rc, out, font = run_variant(
        named_src(punct), named_outline(outline, punct))
    check("ellipsis/comma/colon/hyphen/period bind elsewhere",
          rc == 0 and "warning" not in out.lower()
          and cmap_by_format(font).get(4) == {
              0x2026: "ellipsis", 0x002C: "comma",
              0x003A: "colon", 0x002D: "hyphen",
              0x002E: "period"},
          f"rc={rc}")
    for label, names, order, cmap in (
            ("oe coexists next to literal ᠥ (U+0153+U+1825)",
             ["oe", "ᠥ"], [".notdef", "oe", "uni1825"],
             {0x0153: "oe", 0x1825: "uni1825"}),
            ("a coexists next to literal ᠠ (U+0061+U+1820)",
             ["a", "ᠠ"], [".notdef", "a", "uni1820"],
             {0x0061: "a", 0x1820: "uni1820"}),
            ("ellipsis coexists next to literal ᠁",
             ["ellipsis", "᠁"],
             [".notdef", "ellipsis", "uni1801"],
             {0x2026: "ellipsis", 0x1801: "uni1801"}),
            ("comma coexists next to literal ᠂",
             ["comma", "᠂"], [".notdef", "comma", "uni1802"],
             {0x002C: "comma", 0x1802: "uni1802"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")

    rc, out, _ = run_variant(
        named_src(["uni1820", "ᠠ"]),
        named_outline(outline, ["uni1820", "ᠠ"]))
    check("uni1820 + literal ᠠ -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["mongoliana", "ᠠ"]),
        named_outline(outline, ["mongoliana", "ᠠ"]))
    check("mongoliana dead next to literal ᠠ",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "mongoliana",
                                "uni1820"]
          and cmap_by_format(font).get(4) == {0x1820: "uni1820"},
          f"rc={rc}")
    suffixed = ["ᠠ.alt", "ᠠ.init", "ᠠ.medi", "ᠠ.fina",
                "ᠠ.isol", "ᠠ.vert", "ᠠ.vrt2"]
    rc, out, font = run_variant(
        named_src(suffixed), named_outline(outline, suffixed))
    check("suffixed literals bind nothing, _1820.alt posts",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_1820.alt",
                                "_1820.init", "_1820.medi",
                                "_1820.fina", "_1820.isol",
                                "_1820.vert", "_1820.vrt2"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    rc, out, _ = run_variant(
        named_src(["ᠠ", "ᠠ"]), named_outline(outline, ["ᠠ"]))
    check("same literal twice -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")

    # Other forms bind separately; sequences dead.
    others = ["ᠠ", "ᠧ", "ᠨ", "᠋", "᠌", "᠍", "᠏",
              "᠎", "᠊", "᠆", "᠀", "᠁", "᠐"]
    rc, out, font = run_variant(
        named_src(others), named_outline(outline, others))
    check("ᠠ/ᠧ/ᠨ/FVS1-4/᠎/᠊/᠆/᠀/᠁/᠐ bind separately",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [
              ".notdef", "uni1820", "uni1827", "uni1828",
              "uni180B", "uni180C", "uni180D", "uni180F",
              "uni180E", "uni180A", "uni1806", "uni1800",
              "uni1801", "uni1810"]
          and cmap_by_format(font).get(4) == {
              0x1820: "uni1820", 0x1827: "uni1827",
              0x1828: "uni1828", 0x180B: "uni180B",
              0x180C: "uni180C", 0x180D: "uni180D",
              0x180F: "uni180F", 0x180E: "uni180E",
              0x180A: "uni180A", 0x1806: "uni1806",
              0x1800: "uni1800", 0x1801: "uni1801",
              0x1810: "uni1810"},
          f"rc={rc}")
    sequences = ["ᠠ᠋", "ᠠ᠌", "ᠠ᠎ᠡ", "ᠠ᠊ᠨ",
                 "ᠠ‍ᠡ", "ᠨᠠ", "ᠠᠡ"]
    rc, out, font = run_variant(
        named_src(sequences),
        named_outline(outline, sequences))
    check("sequence names bind nothing",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [
              ".notdef", "_1820_180B", "_1820_180C",
              "_1820_180E_1821", "_1820_180A_1828",
              "_1820_200D_1821", "_1828_1820", "_1820_1821"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    for label, names, order, cmap in (
            ("ᠠ+FVS1 dead next to ᠠ and ᠋, parts bind",
             ["ᠠ᠋", "ᠠ", "᠋"],
             [".notdef", "_1820_180B", "uni1820", "uni180B"],
             {0x1820: "uni1820", 0x180B: "uni180B"}),
            ("ᠠ+᠎+ᠡ dead next to parts, parts bind",
             ["ᠠ᠎ᠡ", "ᠠ", "᠎", "ᠡ"],
             [".notdef", "_1820_180E_1821", "uni1820",
              "uni180E", "uni1821"],
             {0x1820: "uni1820", 0x180E: "uni180E",
              0x1821: "uni1821"}),
            ("ᠠ+᠊+ᠨ dead next to parts, parts bind",
             ["ᠠ᠊ᠨ", "ᠠ", "᠊", "ᠨ"],
             [".notdef", "_1820_180A_1828", "uni1820",
              "uni180A", "uni1828"],
             {0x1820: "uni1820", 0x180A: "uni180A",
              0x1828: "uni1828"}),
            ("ZWJ sequence dead next to ᠠ and ᠡ",
             ["ᠠ‍ᠡ", "ᠠ", "ᠡ"],
             [".notdef", "_1820_200D_1821", "uni1820",
              "uni1821"],
             {0x1820: "uni1820", 0x1821: "uni1821"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")

    # Rest of the block binds literally (158 assigned);
    # unassigned gaps bind too (assignment not checked).
    for label, cps, first, last in (
            ("punct/controls/digits U+1800..1819 (26) bind",
             list(range(0x1800, 0x181A)),
             (0x1800, "uni1800"), (0x1819, "uni1819")),
            ("letters U+1820..1878 (89) bind",
             list(range(0x1820, 0x1879)),
             (0x1820, "uni1820"), (0x1878, "uni1878")),
            ("ali gali letters U+1880..18AA (43) bind",
             list(range(0x1880, 0x18AB)),
             (0x1880, "uni1880"), (0x18AA, "uni18AA"))):
        names = [chr(cp) for cp in cps]
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        cmap = cmap_by_format(font).get(4, {}) if font else {}
        check(label,
              rc == 0 and len(cmap) == len(names)
              and cmap.get(first[0]) == first[1]
              and cmap.get(last[0]) == last[1],
              f"rc={rc} cmap={len(cmap)}")
    gaps = ["\u181a", "\u1879", "\u18ab"]
    rc, out, font = run_variant(
        named_src(gaps), named_outline(outline, gaps))
    check("unassigned U+181A/1879/18AB bind literally too",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "uni181A",
                                "uni1879", "uni18AB"]
          and cmap_by_format(font).get(4) == {
              0x181A: "uni181A", 0x1879: "uni1879",
              0x18AB: "uni18AB"},
          f"rc={rc}")
    # No automatic advance, controls included.
    auto = ["ᠠ", "᠋", "᠎", "᠊", "᠐"]
    rect = {"contours": [[
        {"x": 150, "y": 0, "onCurve": True},
        {"x": 950, "y": 0, "onCurve": True},
        {"x": 950, "y": 700, "onCurve": True},
        {"x": 150, "y": 700, "onCurve": True}]]}
    rc, out, font = run_variant(
        named_src(auto),
        {"unitsPerEm": 2048,
         "glyphs": {n: copy.deepcopy(rect) for n in auto}})
    check("advance is not automatic (1100, controls too)",
          rc == 0 and "warning" not in out.lower()
          and [font["hmtx"][g] for g in
               ("uni1820", "uni180B", "uni180E", "uni180A",
                "uni1810")]
          == [(1100, 150)] * 5,
          f"rc={rc}")

    # Range bits isolated.
    for label, names, ur, cp in (
            ("ᠠ alone", ["ᠠ"], (0, 0, 0, 0), (0, 0)),
            ("FVS1 alone", ["᠋"], (0, 0, 0, 0), (0, 0)),
            ("vowel separator alone", ["᠎"],
             (0, 0, 0, 0), (0, 0)),
            ("nirugu alone", ["᠊"], (0, 0, 0, 0), (0, 0)),
            ("space alone", ["space"], (0x1, 0, 0, 0), (0, 0)),
            ("Latin A alone", ["A"],
             (0x1, 0, 0, 0), (0x20000001, 0)),
            ("oe alone", ["oe"], (0, 0, 0, 0), (0, 0))):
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

    for glyph in ("ᠠ", "ᠡ", "ᠣ", "ᠤ", "ᠥ", "ᠦ"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "Baseline"), outline)
        check(f"{glyph} Baseline accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        insert_selector("ᠢ", "Baseline"), outline)
    check("ᠢ Baseline -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        insert_selector("ᠠ", "CapHeight"), outline)
    check("ᠠ CapHeight accepted, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("ᠡ", "ᠢ", "ᠣ", "ᠤ", "ᠥ", "ᠦ"):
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
    for glyph in ("ᠡ", "ᠥ", "ᠦ"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    for glyph in ("ᠠ", "ᠢ"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle -> TH068",
              rc == 1 and "TH068" in out, f"rc={rc}")
    for glyph in ("ᠣ", "ᠤ"):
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

    for glyph in ("ᠠ", "ᠡ", "ᠣ", "ᠤ", "ᠥ", "ᠦ"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "Baseline", "Bottom"),
            outline)
        check(f"{glyph} Baseline replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        replace_selector("ᠢ", "Baseline", "Bottom"), outline)
    check("ᠢ Baseline replacing Extremes.Bottom -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        replace_selector("ᠠ", "CapHeight", "Top"), outline)
    check("ᠠ CapHeight replaces Extremes.Top, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("ᠡ", "ᠥ", "ᠦ"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "HorizontalBar.Middle",
                             "Bottom"),
            outline)
        check(f"{glyph} HorizontalBar replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    for glyph, diag in (("ᠠ", "TH068"), ("ᠢ", "TH068"),
                        ("ᠣ", "TH004"), ("ᠤ", "TH004")):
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
        check(f"{doc} mentions mongolian example",
              "mongolian-letters.tsharp" in text
              and "outline-mongolian.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
