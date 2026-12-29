#!/usr/bin/env python3
"""compiler172 system C: thaana-letters example.

Pins the measured behaviour documented for
examples/thaana-letters.tsharp (literal U+0780 / U+0781 /
U+0782 / U+0784 / U+07A6 / U+07A8 / U+07B0, haa /
shaviyani / noonu / baa / abafili / ibifili / sukun):
warning-free 1572-byte output, glyph order (uniXXXX post
names), bboxes, instruction lengths, hmtx, vertical
metrics, no GSUB/GPOS/GDEF/COLR/CPAL; cmap Format 4 and
12 both bind the 8 documented codepoints; fili placement
above/below, sukun placement, alifu vowel-carrier
composition and joining/ligature shaping are not made
(no GSUB/GPOS/GDEF), other letters and fili bind
separately, sequence names are dead while parts bind
separately; no letter/script name, fili/sukun name, bare
or short transliteration, digit/currency name or uni/u
name binds, but a/e/i/o/u and A/E/I/O/U bind ASCII,
zero..nine bind U+0030..U+0039, alpha/nu/pi/omega bind
Greek, mu binds U+00B5, aleph binds U+2135, and
punctuation and currency names bind elsewhere, coexisting
next to literal Thaana glyphs where documented; uni0780
next to literal U+0780 stops with TH050 while thaanahaa,
haa and abafili coexist dead, suffixed literals bind
nothing, same literal twice is TH050; the whole Thaana
block U+0780..U+07BF (64, unassigned gaps included)
binds literally in two runs, and no advance is automatic
(fili and sukun included); ZWSP/ZWNJ/ZWJ bind only as
literals; OS/2 range bits split as documented; omitting
metrics() drops only asymmetric U+0784 1200 -> 1160,
advance 4096 warns TH202 and 700 warns TH201 + TH202 but
both build; Baseline/CapHeight/XHeight/Descender/
HorizontalBar/VerticalPair acceptance follows the
geometry as documented; and examples/, setup.py EXAMPLES
and MANIFEST.in agree mechanically.

Counts here are this suite only.  Not a GA/freeze/
completion declaration; beta2 maintenance mode, version
unchanged.  Shaper behaviour (fili placement above/below,
sukun placement, alifu vowel-carrier composition,
joining/ligature shaping, ZWJ/ZWNJ control, RTL
reordering, combining-acute placement, fallback) and
rasterizer rendering are not verified by this suite.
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
EXAMPLE = ROOT / "examples" / "thaana-letters.tsharp"
OUTLINE = ROOT / "examples" / "outline-thaana.json"
RESULTS = []
HA = "\u0780"; SH = "\u0781"; NO = "\u0782"; BA = "\u0784"
AB = "\u07a6"; IB = "\u07a8"; SU = "\u07b0"
GLYPHS = [HA, SH, NO, BA, AB, IB, SU]
POST = ["uni0780", "uni0781", "uni0782", "uni0784",
        "uni07A6", "uni07A8", "uni07B0"]


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}",
          flush=True)


def run_cli(src_path, outline_path, out_path):
    cmd = CLI + ["--no-config", str(src_path)]
    if outline_path is not None:
        cmd += ["--outline-json", str(outline_path)]
    cmd += ["-o", str(out_path)]
    return subprocess.run(cmd, capture_output=True,
                          text=True, cwd=ROOT)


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
                  else 0 for g in f.getGlyphOrder()},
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
    shape = outline["glyphs"][NO]
    return {"unitsPerEm": 2048,
            "glyphs": {n: copy.deepcopy(shape) for n in names}}


def main():
    src = EXAMPLE.read_text(encoding="utf-8")
    code = src[src.index(f'\nmetrics("{HA}")') + 1:]
    outline = json.loads(OUTLINE.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "thaana.ttf"
        r = run_cli(EXAMPLE, OUTLINE, out)
        check("thaana example compiles warning-free",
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
    expected_cmap = {0x20: "space",
                     **{ord(g): p for g, p in zip(GLYPHS, POST)}}
    by_fmt = cmap_by_format(font)
    check("Format 4 and 12 both bind the 8 codepoints",
          by_fmt.get(4) == expected_cmap
          and by_fmt.get(12) == expected_cmap,
          f"{by_fmt}")
    check("bboxes",
          [font["bbox"][g] for g in POST] == [
              (200, 0, 1000, 1720), (200, 0, 1000, 1560),
              (200, 320, 1000, 1560), (200, 0, 960, 1560),
              (200, 0, 1000, 1560), (200, 0, 1000, 1560),
              (200, -340, 1000, 1560)],
          f"{font['bbox']}")
    check("instruction lengths 26/26/14/14/26/14/14",
          [font["instr"][g] for g in POST]
          == [26, 26, 14, 14, 26, 14, 14],
          f"{font['instr']}")
    check("hmtx (fili/sukun also 1200)",
          [font["hmtx"][g] for g in POST + ["space"]] == [
              (1200, 200)] * 7 + [(512, 0)],
          f"{font['hmtx']}")
    check("head bbox",
          font["head_bbox"] == (100, -340, 1000, 1720),
          f"{font['head_bbox']}")
    check("hhea ascent/descent/advanceWidthMax",
          font["hhea"] == (1720, -340, 1200), f"{font['hhea']}")
    check("OS/2 typo/win/x-height/cap-height",
          font["os2"] == (1720, -340, 1720, 340, 0, 0),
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
    check("1572 bytes, overall checksum 0xB1B0AFBA",
          font["bytes"] == 1572
          and font["checksum"] == 0xB1B0AFBA,
          f"{font['checksum']:#010x} bytes={font['bytes']}")

    # Omitting metrics(): only asymmetric BA drops.
    no_metrics = re.sub(r'metrics\("[^"]+"\) \{[^}]*\}\n',
                        "", code)
    rc, out, font = run_variant(no_metrics, outline)
    check("no metrics: BA 1200->1160, rest reproduced",
          rc == 0 and "warning" not in out.lower()
          and font["hmtx"]["uni0784"] == (1160, 200)
          and font["hmtx"]["uni0780"] == (1200, 200)
          and font["hmtx"]["uni07B0"] == (1200, 200)
          and font["hmtx"]["space"] == (512, 0),
          f"rc={rc}")
    for value, codes in (("4096", ("TH202",)),
                         ("700", ("TH201", "TH202"))):
        old = f'metrics("{BA}") {{\n  advance = 1200'
        assert code.count(old) == 1
        variant = code.replace(
            old, f'metrics("{BA}") {{\n  advance = {value}', 1)
        rc, out, font = run_variant(variant, outline)
        check(f"BA advance {value} (rsb 240) -> "
              f"{'+'.join(codes)} but builds",
              rc == 0 and all(c in out for c in codes)
              and font["hmtx"]["uni0784"] == (int(value), 200),
              f"rc={rc}")

    # Dead names (alpha/mu/aleph aside: they bind, below).
    dead_batches = (
        ("letter/script names bind nothing",
         "thaanahaa thaanashaviyani thaanaabafili thaanasukun "
         "haa-thaana thaana-haa haa thaana dhivehi maldivian "
         "maldives rufiyaa laari fili".split()),
        ("fili/sukun/shaping names bind nothing",
         "abafili aabaafili ibifili eebeefili ubufili "
         "ooboofili ebefili eybeyfili obofili oaboafili sukun "
         "vowelmark prenasal gemination ligature joining "
         "initial medial final isolated rtl "
         "righttoleft".split()),
        ("bare transliterations bind nothing",
         "shaviyani noonu raa baa lhaviyani kaafu alifu vaavu "
         "meemu faafu dhaalu thaa laamu gaafu gnaviyani seenu "
         "daviyani zaviyani taviyani yaa paviyani javiyani "
         "chaviyani ttaa hhaa khaa thaalu zaa sheenu saadhu "
         "daadhu to zo ainu ghainu qaafu waavu naa".split()),
        ("short transliterations bind nothing",
         "ha sha no ra ba lha kaa ali vaa mee faa dhaa laa "
         "gaa gna see da za ta pa ja cha tta hha kha shee saa "
         "daa ai ghai qaa waa na".split()),
        ("digit/currency/uni names bind nothing",
         "thaanadigitone digitone thaanaone rupee rupees "
         "paisa cents dollars uni0780 u0780 uni0781 uni0782 "
         "uni0784 uni07A6 uni07A8 uni07B0".split()),
    )
    for label, names in dead_batches:
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and cmap_by_format(font).get(4) == {}
              and cmap_by_format(font).get(12) == {},
              f"rc={rc}")

    # Names that bind elsewhere.
    for label, names, cmap in (
            ("alpha/nu/pi/omega bind Greek, not Thaana",
             ["alpha", "nu", "pi", "omega"],
             {0x03B1: "alpha", 0x03BD: "nu",
              0x03C0: "pi", 0x03C9: "omega"}),
            ("mu binds U+00B5, aleph binds U+2135",
             ["mu", "aleph"],
             {0x00B5: "mu", 0x2135: "aleph"}),
            ("a/e/i/o/u bind ASCII, not Thaana",
             ["a", "e", "i", "o", "u"],
             {ord(c): c for c in "aeiou"}),
            ("A/E/I/O/U bind ASCII, not Thaana",
             ["A", "E", "I", "O", "U"],
             {ord(c): c for c in "AEIOU"}),
            ("zero..nine bind U+0030..U+0039",
             ["zero", "one", "two", "three", "four", "five",
              "six", "seven", "eight", "nine"],
             {0x30 + i: n for i, n in enumerate(
                 ["zero", "one", "two", "three", "four",
                  "five", "six", "seven", "eight", "nine"])}),
            ("period/comma/hyphen/asterisk/bar/etc elsewhere",
             ["period", "comma", "hyphen", "asterisk", "bar",
              "slash", "bracketleft", "bracketright",
              "parenleft", "parenright", "backslash",
              "ellipsis", "colon", "question", "exclam",
              "quotedbl", "quotesingle", "semicolon"],
             {0x002E: "period", 0x002C: "comma",
              0x002D: "hyphen", 0x002A: "asterisk",
              0x007C: "bar", 0x002F: "slash",
              0x005B: "bracketleft", 0x005D: "bracketright",
              0x0028: "parenleft", 0x0029: "parenright",
              0x005C: "backslash", 0x2026: "ellipsis",
              0x003A: "colon", 0x003F: "question",
              0x0021: "exclam", 0x0022: "quotedbl",
              0x0027: "quotesingle", 0x003B: "semicolon"}),
            ("dollar/cent/sterling/Euro/yen elsewhere",
             ["dollar", "cent", "sterling", "Euro", "yen"],
             {0x0024: "dollar", 0x00A2: "cent",
              0x00A3: "sterling", 0x20AC: "Euro",
              0x00A5: "yen"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == [".notdef"] + names
              and cmap_by_format(font).get(4) == cmap
              and cmap_by_format(font).get(12) == cmap,
              f"rc={rc}")

    for label, names, order, cmap in (
            ("a coexists next to literal U+0780",
             ["a", HA], [".notdef", "a", "uni0780"],
             {0x0061: "a", 0x0780: "uni0780"}),
            ("A coexists next to literal U+0780",
             ["A", HA], [".notdef", "A", "uni0780"],
             {0x0041: "A", 0x0780: "uni0780"}),
            ("alpha coexists next to literal U+0780",
             ["alpha", HA], [".notdef", "alpha", "uni0780"],
             {0x03B1: "alpha", 0x0780: "uni0780"}),
            ("mu coexists next to literal abafili",
             ["mu", AB], [".notdef", "mu", "uni07A6"],
             {0x00B5: "mu", 0x07A6: "uni07A6"}),
            ("zero coexists next to literal alifu",
             ["zero", "\u0787"],
             [".notdef", "zero", "uni0787"],
             {0x0030: "zero", 0x0787: "uni0787"}),
            ("period coexists next to literal shaviyani",
             ["period", SH],
             [".notdef", "period", "uni0781"],
             {0x002E: "period", 0x0781: "uni0781"}),
            ("dollar coexists next to literal shaviyani",
             ["dollar", SH],
             [".notdef", "dollar", "uni0781"],
             {0x0024: "dollar", 0x0781: "uni0781"}),
            ("cent coexists next to literal shaviyani",
             ["cent", SH], [".notdef", "cent", "uni0781"],
             {0x00A2: "cent", 0x0781: "uni0781"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")

    rc, out, _ = run_variant(
        named_src(["uni0780", HA]),
        named_outline(outline, ["uni0780", HA]))
    check("uni0780 + literal U+0780 -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")
    for dead, lit, post in (("thaanahaa", HA, "uni0780"),
                            ("haa", HA, "uni0780"),
                            ("abafili", AB, "uni07A6")):
        rc, out, font = run_variant(
            named_src([dead, lit]),
            named_outline(outline, [dead, lit]))
        check(f"{dead} dead next to literal {post}",
              rc == 0 and "warning" not in out.lower()
              and font["order"] == [".notdef", dead, post]
              and cmap_by_format(font).get(4) == {ord(lit): post},
              f"rc={rc}")
    suffixed = [HA + ".alt", HA + ".init", SH + ".init",
                SH + ".medi", SH + ".fina", NO + ".alt",
                AB + ".alt", SU + ".alt", BA + ".alt"]
    rc, out, font = run_variant(
        named_src(suffixed), named_outline(outline, suffixed))
    check("suffixed literals bind nothing, _0781.init posts",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_0780.alt",
                                "_0780.init", "_0781.init",
                                "_0781.medi", "_0781.fina",
                                "_0782.alt", "_07A6.alt",
                                "_07B0.alt", "_0784.alt"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    rc, out, font = run_variant(
        named_src([SH + ".init", SH]),
        named_outline(outline, [SH + ".init", SH]))
    check("shaviyani.init dead next to literal shaviyani",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_0781.init",
                                "uni0781"]
          and cmap_by_format(font).get(4) == {0x0781: "uni0781"},
          f"rc={rc}")
    rc, out, _ = run_variant(
        named_src([SH, SH]), named_outline(outline, [SH]))
    check("same literal twice -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")

    # Other letters/fili bind separately; sequences dead.
    others = [chr(cp) for cp in range(0x0780, 0x07B2)]
    rc, out, font = run_variant(
        named_src(others), named_outline(outline, others))
    check("other Thaana letters/fili bind separately",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef"] + [
              f"uni{ord(c):04X}" for c in others]
          and cmap_by_format(font).get(4) == {
              ord(c): f"uni{ord(c):04X}" for c in others},
          f"rc={rc}")
    sequences = [HA + AB, HA + IB, HA + SU, HA + HA,
                 "\u0787" + AB, "\u0787" + IB,
                 "\u0787\u07ac\u07b0", NO + SU, NO + AB,
                 BA + AB, SH + IB,
                 "\u078b\u07a8\u0788\u07ac" + HA + IB,
                 "\u078c\u07a7" + NO + AB,
                 HA + "\u200d", HA + "\u200c" + HA,
                 HA + "\u0301", AB + HA, HA + AB + SU,
                 HA + "\u07a7", HA + "\u07aa", HA + "\u07ac",
                 NO + SU + NO, HA + SU + HA,
                 "\u0787" + SU]
    rc, out, font = run_variant(
        named_src(sequences),
        named_outline(outline, sequences))
    check("sequence names bind nothing",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef"] + [
              "_" + "_".join(f"{ord(c):04X}" for c in s)
              for s in sequences]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    for label, names, order, cmap in (
            ("haa+abafili dead next to haa/abafili, parts bind",
             [HA + AB, HA, AB],
             [".notdef", "_0780_07A6", "uni0780", "uni07A6"],
             {0x0780: "uni0780", 0x07A6: "uni07A6"}),
            ("haa+ibifili dead next to haa and ibifili",
             [HA + IB, HA, IB],
             [".notdef", "_0780_07A8", "uni0780", "uni07A8"],
             {0x0780: "uni0780", 0x07A8: "uni07A8"}),
            ("haa+sukun dead next to haa and sukun",
             [HA + SU, HA, SU],
             [".notdef", "_0780_07B0", "uni0780", "uni07B0"],
             {0x0780: "uni0780", 0x07B0: "uni07B0"}),
            ("alifu+abafili dead next to alifu/abafili",
             ["\u0787" + AB, "\u0787", AB],
             [".notdef", "_0787_07A6", "uni0787", "uni07A6"],
             {0x0787: "uni0787", 0x07A6: "uni07A6"}),
            ("noonu+sukun dead next to noonu and sukun",
             [NO + SU, NO, SU],
             [".notdef", "_0782_07B0", "uni0782", "uni07B0"],
             {0x0782: "uni0782", 0x07B0: "uni07B0"}),
            ("thaana word dead next to its parts",
             ["\u078c\u07a7" + NO + AB, "\u078c", "\u07a7",
              NO, AB],
             [".notdef", "_078C_07A7_0782_07A6", "uni078C",
              "uni07A7", "uni0782", "uni07A6"],
             {0x078C: "uni078C", 0x07A7: "uni07A7",
              0x0782: "uni0782", 0x07A6: "uni07A6"}),
            ("haa+ZWJ dead next to haa and ZWJ",
             [HA + "\u200d", HA, "\u200d"],
             [".notdef", "_0780_200D", "uni0780", "uni200D"],
             {0x0780: "uni0780", 0x200d: "uni200D"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")

    # Whole block binds literally (64 in two runs).
    for label, cps, first, last in (
            ("U+0780..079F (32) bind",
             list(range(0x0780, 0x07A0)),
             (0x0780, "uni0780"), (0x079f, "uni079F")),
            ("U+07A0..07BF (32) bind",
             list(range(0x07A0, 0x07C0)),
             (0x07a0, "uni07A0"), (0x07bf, "uni07BF"))):
        names = [chr(cp) for cp in cps]
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        cmap = cmap_by_format(font).get(4, {}) if font else {}
        check(label,
              rc == 0 and len(cmap) == len(names)
              and cmap.get(first[0]) == first[1]
              and cmap.get(last[0]) == last[1],
              f"rc={rc} cmap={len(cmap)}")
    # No automatic advance, fili/sukun included.
    auto = [HA, SH, NO, BA, AB, IB, SU]
    rect = {"contours": [[
        {"x": 150, "y": 0, "onCurve": True},
        {"x": 950, "y": 0, "onCurve": True},
        {"x": 950, "y": 700, "onCurve": True},
        {"x": 150, "y": 700, "onCurve": True}]]}
    rc, out, font = run_variant(
        named_src(auto),
        {"unitsPerEm": 2048,
         "glyphs": {n: copy.deepcopy(rect) for n in auto}})
    check("advance is not automatic (1100, fili/sukun too)",
          rc == 0 and "warning" not in out.lower()
          and [font["hmtx"][g] for g in POST]
          == [(1100, 150)] * 7,
          f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["\u200b", "\u200c", "\u200d"]),
        named_outline(outline, ["\u200b", "\u200c", "\u200d"]))
    check("ZWSP/ZWNJ/ZWJ literals bind",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "uni200B",
                                "uni200C", "uni200D"]
          and cmap_by_format(font).get(4) == {
              0x200B: "uni200B", 0x200C: "uni200C",
              0x200D: "uni200D"},
          f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["zwsp", "zwnj", "zwj"]),
        named_outline(outline, ["zwsp", "zwnj", "zwj"]))
    check("zwsp/zwnj/zwj names bind nothing",
          rc == 0 and "warning" not in out.lower()
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")

    # Range bits isolated.
    for label, names, ur, cp in (
            ("U+0780 alone", [HA], (0, 0, 0, 0), (0, 0)),
            ("shaviyani alone", [SH], (0, 0, 0, 0), (0, 0)),
            ("noonu alone", [NO], (0, 0, 0, 0), (0, 0)),
            ("baa alone", [BA], (0, 0, 0, 0), (0, 0)),
            ("abafili alone", [AB], (0, 0, 0, 0), (0, 0)),
            ("ibifili alone", [IB], (0, 0, 0, 0), (0, 0)),
            ("sukun alone", [SU], (0, 0, 0, 0), (0, 0)),
            ("alpha alone", ["alpha"], (0, 0, 0, 0), (0, 0)),
            ("space alone", ["space"], (0x1, 0, 0, 0), (0, 0)),
            ("Latin A alone", ["A"],
             (0x1, 0, 0, 0), (0x20000001, 0)),
            ("Latin a alone", ["a"],
             (0x1, 0, 0, 0), (0x20000001, 0))):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(f"range bits: {label}",
              rc == 0 and font["unicode_ranges"] == ur
              and font["codepage_ranges"] == cp
              and cmap_by_format(font).get(4) == {
                  ord(names[0]) if len(names[0]) == 1
                  else 0x03B1 if names[0] == "alpha" else 0x20:
                  font["order"][1]},
              f"rc={rc} ur={font['unicode_ranges'] if font else None}")

    # Anchors follow the geometry.
    def insert_selector(glyph, selector):
        old = f'glyph("{glyph}") {{\n  Contour[0].Extremes.Left'
        new = (f'glyph("{glyph}") {{\n'
               f'  {selector}.AlignToGrid();\n'
               '  Contour[0].Extremes.Left')
        assert code.count(old) == 1, (glyph, selector)
        return code.replace(old, new, 1)

    def replace_selector(glyph, selector, extreme):
        old = f"  Contour[0].Extremes.{extreme}.AlignToGrid();"
        i = code.index(f'glyph("{glyph}")')
        j = code.index(old, i)
        return (code[:j] + f"  {selector}.AlignToGrid();"
                + code[j + len(old):])

    for glyph in (HA, SH, BA, AB, IB, SU):
        rc, out, _ = run_variant(
            insert_selector(glyph, "Baseline"), outline)
        check(f"U+{ord(glyph):04X} Baseline accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
        rc, out, _ = run_variant(
            replace_selector(glyph, "Baseline", "Bottom"),
            outline)
        check(f"U+{ord(glyph):04X} Baseline replaces "
              "Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        insert_selector(NO, "Baseline"), outline)
    check("noonu Baseline -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, _ = run_variant(
        replace_selector(NO, "Baseline", "Bottom"), outline)
    check("noonu Baseline replacing Extremes.Bottom -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        insert_selector(HA, "CapHeight"), outline)
    check("U+0780 CapHeight accepted, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0, f"rc={rc}")
    rc, out, font = run_variant(
        replace_selector(HA, "CapHeight", "Top"), outline)
    check("U+0780 CapHeight replaces Extremes.Top, "
          "sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0, f"rc={rc}")
    for glyph in (SH, NO, BA, AB, IB, SU):
        rc, out, _ = run_variant(
            insert_selector(glyph, "CapHeight"), outline)
        check(f"U+{ord(glyph):04X} CapHeight -> TH004",
              rc == 1 and "TH004" in out, f"rc={rc}")
    for selector in ("XHeight", "Descender"):
        for glyph in GLYPHS:
            rc, out, _ = run_variant(
                insert_selector(glyph, selector), outline)
            check(f"U+{ord(glyph):04X} {selector} -> TH004",
                  rc == 1 and "TH004" in out, f"rc={rc}")
    for glyph in (BA, SU):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"U+{ord(glyph):04X} HorizontalBar.Middle "
              "accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
        rc, out, _ = run_variant(
            replace_selector(glyph, "HorizontalBar.Middle",
                             "Bottom"), outline)
        check(f"U+{ord(glyph):04X} HorizontalBar replaces "
              "Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    for glyph, diag in ((HA, "TH068"), (SH, "TH068"),
                        (NO, "TH068"), (AB, "TH004"),
                        (IB, "TH004")):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"U+{ord(glyph):04X} HorizontalBar.Middle "
              f"-> {diag}",
              rc == 1 and diag in out, f"rc={rc}")
        rc, out, _ = run_variant(
            replace_selector(glyph, "HorizontalBar.Middle",
                             "Bottom"), outline)
        check(f"U+{ord(glyph):04X} HorizontalBar replacing "
              f"Bottom -> {diag}",
              rc == 1 and diag in out, f"rc={rc}")
    for glyph in GLYPHS:
        rc, out, _ = run_variant(
            insert_selector(glyph, "VerticalPair.Leftmost"),
            outline)
        check(f"U+{ord(glyph):04X} VerticalPair.Leftmost "
              "accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
        rc, out, _ = run_variant(
            replace_selector(glyph, "VerticalPair.Leftmost",
                             "Left"), outline)
        check(f"U+{ord(glyph):04X} VerticalPair replaces "
              "Extremes.Left",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")

    # Mechanical list agreement.
    on_disk = {p.name for p in (ROOT / "examples").iterdir()
               if p.is_file()}
    tree = ast.parse((ROOT / "setup.py").read_text(
        encoding="utf-8"))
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
        check(f"{doc} mentions thaana example",
              "thaana-letters.tsharp" in text
              and "outline-thaana.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
