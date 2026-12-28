#!/usr/bin/env python3
"""compiler155 system C: runic-letters example.

Pins the measured behaviour documented for
examples/runic-letters.tsharp (literal ᚠ / ᚢ / ᚦ / ᚨ /
ᚱ / ᚲ / ᚷ, fehu / uruz / thurisaz / ansuz / raido /
kauna / gebo): the example compiles warning-free and
reads back with the documented glyph order (uniXXXX post
names), bboxes, instruction lengths, hmtx, vertical
metrics and no GSUB/GPOS/GDEF/COLR/CPAL table; cmap
Format 4 and 12 both bind the 8 documented codepoints;
bind-rune composition is not made (no GSUB/GPOS/GDEF),
the V letter / punctuation / arlaug forms bind
separately, sequence names (ᚠᚢ / ᚠᚢᚦ / ᚨᚱ /
ᚠ + single punctuation / ᚠ + ZWJ + ᚢ) are dead while
the parts bind separately; no rune name, script name,
punctuation name or uni/u name binds, but thorn / eth /
ae / oe bind the Latin letters U+00FE / U+00F0 /
U+00E6 / U+0153 (thorn coexisting next to literal ᚦ)
and the single transliteration letters bind ASCII;
uni16A0 declared next to literal ᚠ stops with TH050
while fehu coexists dead and suffixed literals bind
nothing; the same literal twice is TH050; the rest of
the block (89 assigned U+16A0..U+16F8) binds literally
and no advance is automatic; OS/2 ulUnicodeRange 0x1
and ulCodePageRange 0 split as ᚠ (and ᚡ / ᛫ / ᛮ)
alone 0/0, space alone 0x1/0, Latin A alone
0x1/0x20000001, thorn alone 0x2/0x1; omitting
metrics() drops only the asymmetric ᚷ 1200 -> 1120,
advance 4096 warns TH202 and 700 warns TH201 + TH202
but both build; Baseline is accepted on ᚠ / ᚢ / ᚨ /
ᚱ / ᚲ / ᚷ (replacing Extremes.Bottom, ᚢ and ᚲ
despite their 280 / -420 parts) but TH004 on ᚦ;
CapHeight is accepted only on ᚠ (top 1650 = head.yMax,
replacing Extremes.Top, sCapHeight stays 0) and TH004
on the rest at top 1500; XHeight / Descender are TH004
on all seven (Descender including ᚲ at -420);
HorizontalBar.Middle is accepted on ᚢ / ᚲ / ᚷ
(replacing Extremes.Bottom), TH068 on ᚠ / ᚦ and TH004
on ᚨ / ᚱ; VerticalPair.Leftmost is accepted on all
seven and replacing Extremes.Left works on all seven;
and the examples/ file list, setup.py EXAMPLES and
MANIFEST.in examples entries agree mechanically
(checked with no generated file left in examples/).

Counts here are this suite only.  Not a GA/freeze/
completion declaration; beta2 maintenance mode, version
unchanged.  Shaper behaviour (bind-rune joining,
punctuation handling, variant selection, fallback) and
rasterizer rendering (including vertical writing) are
not verified by this suite.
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
EXAMPLE = ROOT / "examples" / "runic-letters.tsharp"
OUTLINE = ROOT / "examples" / "outline-runic.json"
RESULTS = []
GLYPHS = ["ᚠ", "ᚢ", "ᚦ", "ᚨ", "ᚱ", "ᚲ", "ᚷ"]
POST = ["uni16A0", "uni16A2", "uni16A6", "uni16A8",
        "uni16B1", "uni16B2", "uni16B7"]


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
    shape = outline["glyphs"]["ᚦ"]
    return {"unitsPerEm": 2048,
            "glyphs": {n: copy.deepcopy(shape) for n in names}}


def main():
    src = EXAMPLE.read_text(encoding="utf-8")
    code = src[src.index('metrics("ᚠ")'):]
    outline = json.loads(OUTLINE.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "runic.ttf"
        r = run_cli(EXAMPLE, OUTLINE, out)
        check("runic example compiles warning-free",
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
    expected_cmap = {0x20: "space", 0x16A0: "uni16A0",
                     0x16A2: "uni16A2", 0x16A6: "uni16A6",
                     0x16A8: "uni16A8", 0x16B1: "uni16B1",
                     0x16B2: "uni16B2", 0x16B7: "uni16B7"}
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
    check("1592 bytes, overall checksum 0xB1B0AFBA",
          font["bytes"] == 1592
          and font["checksum"] == 0xB1B0AFBA,
          f"{font['checksum']:#010x} bytes={font['bytes']}")

    # Omitting metrics(): only asymmetric ᚷ drops.
    no_metrics = re.sub(r'metrics\("[^"]+"\) \{[^}]*\}\n',
                        "", code)
    rc, out, font = run_variant(no_metrics, outline)
    check("no metrics: ᚷ 1200->1120, rest reproduced",
          rc == 0 and "warning" not in out.lower()
          and font["hmtx"]["uni16B7"] == (1120, 200)
          and font["hmtx"]["uni16A0"] == (1200, 200)
          and font["hmtx"]["uni16B2"] == (1200, 200)
          and font["hmtx"]["space"] == (512, 0),
          f"rc={rc}")

    for value, codes in (("4096", ("TH202",)),
                         ("700", ("TH201", "TH202"))):
        old = 'metrics("ᚷ") {\n  advance = 1200'
        assert code.count(old) == 1
        variant = code.replace(
            old, f'metrics("ᚷ") {{\n  advance = {value}', 1)
        rc, out, font = run_variant(variant, outline)
        check(f"ᚷ advance {value} (rsb 280) -> "
              f"{'+'.join(codes)} but builds",
              rc == 0 and all(c in out for c in codes)
              and font["hmtx"]["uni16B7"] == (int(value), 200),
              f"rc={rc}")

    # No rune / script / punctuation / uni name binds.
    dead_batches = (
        ("rune names bind nothing",
         ["fehu", "feoh", "uruz", "thurisaz", "thurs",
          "ansuz", "raido", "rad", "reid", "kauna", "cen",
          "kaun", "gebo", "gyfu", "wunjo", "wynn",
          "hagalaz", "haegl", "naudiz", "isaz", "jeran",
          "iwaz", "eoh", "pertho", "peorth", "algiz",
          "sowilo", "sigel", "tiwaz", "tir", "tyr",
          "berkanan", "beorc", "ehwaz", "mannaz", "laukaz",
          "lagu", "ingwaz", "dagaz", "daeg", "othalan",
          "ethel", "cweorth", "calc", "stan", "arlaug",
          "tvimadur", "belgthor"]),
        ("script names bind nothing",
         ["Fehu", "FEHU", "Uruz", "fehu-runic",
          "runic-fehu", "runicfehu", "fehurunic", "runic",
          "runes", "rune", "futhark", "elderfuthark",
          "youngerfuthark", "letterfehu", "fehu-letter",
          "capitalfehu", "fehu.capital", "smallfehu",
          "longbranch", "shorttwig", "long-branch-oss",
          "short-twig-oss", "dotted-n", "bindrune",
          "bind-rune"]),
        ("punctuation names bind nothing",
         ["singlepunctuation", "multiplepunctuation",
          "crosspunctuation", "runicsinglepunctuation",
          "runicmultiplepunctuation",
          "runiccrosspunctuation", "runicpunctuation",
          "worddivider", "word-divider"]),
        ("uni/u names bind nothing",
         ["uni16A0", "u16A0", "uni16A2", "uni16EB",
          "uni16EC", "uni16EE", "uni16F1", "uni00FE"]),
    )
    for label, names in dead_batches:
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and cmap_by_format(font).get(4) == {}
              and cmap_by_format(font).get(12) == {},
              f"rc={rc}")

    # But thorn/eth/ae/oe bind Latin, singles bind ASCII.
    traps = ["thorn", "eth", "ae", "oe"]
    rc, out, font = run_variant(
        named_src(traps), named_outline(outline, traps))
    check("thorn/eth/ae/oe bind Latin U+00FE/F0/E6/0153",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef"] + traps
          and cmap_by_format(font).get(4) == {
              0x00FE: "thorn", 0x00F0: "eth",
              0x00E6: "ae", 0x0153: "oe"}
          and cmap_by_format(font).get(12) == {
              0x00FE: "thorn", 0x00F0: "eth",
              0x00E6: "ae", 0x0153: "oe"},
          f"rc={rc}")
    singles = ["f", "u", "a", "r", "k", "g", "v", "w",
               "y", "q", "x"]
    rc, out, font = run_variant(
        named_src(singles), named_outline(outline, singles))
    check("single transliteration letters bind ASCII",
          rc == 0 and "warning" not in out.lower()
          and cmap_by_format(font).get(4) == {
              ord(c): c for c in singles},
          f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["thorn", "ᚦ"]),
        named_outline(outline, ["thorn", "ᚦ"]))
    check("thorn coexists next to literal ᚦ (U+00FE+U+16A6)",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "thorn", "uni16A6"]
          and cmap_by_format(font).get(4) == {
              0x00FE: "thorn", 0x16A6: "uni16A6"},
          f"rc={rc}")

    rc, out, _ = run_variant(
        named_src(["uni16A0", "ᚠ"]),
        named_outline(outline, ["uni16A0", "ᚠ"]))
    check("uni16A0 + literal ᚠ -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["fehu", "ᚠ"]),
        named_outline(outline, ["fehu", "ᚠ"]))
    check("fehu dead next to literal ᚠ",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "fehu", "uni16A0"]
          and cmap_by_format(font).get(4) == {0x16A0: "uni16A0"},
          f"rc={rc}")
    suffixed = ["ᚠ.alt", "ᚠ.capital", "ᚠ.sc", "ᚠ.smcp"]
    rc, out, font = run_variant(
        named_src(suffixed), named_outline(outline, suffixed))
    check("suffixed literals bind nothing, _16A0.alt posts",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_16A0.alt",
                                "_16A0.capital", "_16A0.sc",
                                "_16A0.smcp"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    rc, out, _ = run_variant(
        named_src(["ᚠ", "ᚠ"]), named_outline(outline, ["ᚠ"]))
    check("same literal twice -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")

    # V/punctuation/arlaug bind separately; sequences dead.
    rc, out, font = run_variant(
        named_src(["ᚠ", "ᚡ", "᛫", "᛬", "ᛮ"]),
        named_outline(outline, ["ᚠ", "ᚡ", "᛫", "᛬", "ᛮ"]))
    check("ᚠ/ᚡ/᛫/᛬/ᛮ bind separately",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "uni16A0",
                                "uni16A1", "uni16EB",
                                "uni16EC", "uni16EE"]
          and cmap_by_format(font).get(4) == {
              0x16A0: "uni16A0", 0x16A1: "uni16A1",
              0x16EB: "uni16EB", 0x16EC: "uni16EC",
              0x16EE: "uni16EE"},
          f"rc={rc}")
    sequences = ["ᚠᚢ", "ᚠᚢᚦ", "ᚨᚱ", "ᚠ᛫", "ᚠ\u200dᚢ"]
    rc, out, font = run_variant(
        named_src(sequences),
        named_outline(outline, sequences))
    check("sequence names bind nothing",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [
              ".notdef", "_16A0_16A2", "_16A0_16A2_16A6",
              "_16A8_16B1", "_16A0_16EB", "_16A0_200D_16A2"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    for label, names, order, cmap in (
            ("ᚠᚢᚦ dead next to ᚠ ᚢ ᚦ, parts bind",
             ["ᚠᚢᚦ", "ᚠ", "ᚢ", "ᚦ"],
             [".notdef", "_16A0_16A2_16A6", "uni16A0",
              "uni16A2", "uni16A6"],
             {0x16A0: "uni16A0", 0x16A2: "uni16A2",
              0x16A6: "uni16A6"}),
            ("ᚨᚱ dead next to ᚨ and ᚱ, parts bind",
             ["ᚨᚱ", "ᚨ", "ᚱ"],
             [".notdef", "_16A8_16B1", "uni16A8", "uni16B1"],
             {0x16A8: "uni16A8", 0x16B1: "uni16B1"}),
            ("ᚠ᛫ dead next to ᚠ and ᛫, parts bind",
             ["ᚠ᛫", "ᚠ", "᛫"],
             [".notdef", "_16A0_16EB", "uni16A0", "uni16EB"],
             {0x16A0: "uni16A0", 0x16EB: "uni16EB"}),
            ("ZWJ sequence dead next to ᚠ and ᚢ",
             ["ᚠ\u200dᚢ", "ᚠ", "ᚢ"],
             [".notdef", "_16A0_200D_16A2", "uni16A0",
              "uni16A2"],
             {0x16A0: "uni16A0", 0x16A2: "uni16A2"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")

    # Rest of the block binds literally (89 assigned).
    def assigned(ranges):
        cps = []
        for lo, hi in ranges:
            cps.extend(range(lo, hi + 1))
        return cps

    for label, cps, first, last, fmt in (
            ("runic letters U+16A0..16EA (75) bind",
             assigned([(0x16A0, 0x16EA)]),
             (0x16A0, "uni16A0"), (0x16EA, "uni16EA"), 4),
            ("runic punctuation U+16EB..16ED (3) binds",
             assigned([(0x16EB, 0x16ED)]),
             (0x16EB, "uni16EB"), (0x16ED, "uni16ED"), 4),
            ("arlaug/tvimadur/belgthor (3) bind",
             assigned([(0x16EE, 0x16F0)]),
             (0x16EE, "uni16EE"), (0x16F0, "uni16F0"), 4),
            ("runic letters U+16F1..16F8 (8) bind",
             assigned([(0x16F1, 0x16F8)]),
             (0x16F1, "uni16F1"), (0x16F8, "uni16F8"), 4)):
        names = [chr(cp) for cp in cps]
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        cmap = cmap_by_format(font).get(fmt, {}) if font else {}
        check(label,
              rc == 0 and len(cmap) == len(names)
              and cmap.get(first[0]) == first[1]
              and cmap.get(last[0]) == last[1],
              f"rc={rc} cmap={len(cmap)}")
    # No automatic advance.
    auto = ["ᚠ", "ᚡ", "᛫", "᛬", "ᛮ"]
    rect = {"contours": [[
        {"x": 150, "y": 0, "onCurve": True},
        {"x": 950, "y": 0, "onCurve": True},
        {"x": 950, "y": 700, "onCurve": True},
        {"x": 150, "y": 700, "onCurve": True}]]}
    rc, out, font = run_variant(
        named_src(auto),
        {"unitsPerEm": 2048,
         "glyphs": {n: copy.deepcopy(rect) for n in auto}})
    check("advance is not automatic (1100)",
          rc == 0 and "warning" not in out.lower()
          and [font["hmtx"][g] for g in
               ("uni16A0", "uni16A1", "uni16EB", "uni16EC",
                "uni16EE")]
          == [(1100, 150)] * 5,
          f"rc={rc}")

    # Range bits isolated.
    for label, names, ur, cp in (
            ("ᚠ alone", ["ᚠ"], (0, 0, 0, 0), (0, 0)),
            ("ᚡ alone", ["ᚡ"], (0, 0, 0, 0), (0, 0)),
            ("single punctuation alone", ["᛫"],
             (0, 0, 0, 0), (0, 0)),
            ("arlaug alone", ["ᛮ"], (0, 0, 0, 0), (0, 0)),
            ("space alone", ["space"], (0x1, 0, 0, 0), (0, 0)),
            ("Latin A alone", ["A"],
             (0x1, 0, 0, 0), (0x20000001, 0)),
            ("thorn alone", ["thorn"],
             (0x2, 0, 0, 0), (0x1, 0))):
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

    for glyph in ("ᚠ", "ᚢ", "ᚨ", "ᚱ", "ᚲ", "ᚷ"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "Baseline"), outline)
        check(f"{glyph} Baseline accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        insert_selector("ᚦ", "Baseline"), outline)
    check("ᚦ Baseline -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        insert_selector("ᚠ", "CapHeight"), outline)
    check("ᚠ CapHeight accepted, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("ᚢ", "ᚦ", "ᚨ", "ᚱ", "ᚲ", "ᚷ"):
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
    for glyph in ("ᚢ", "ᚲ", "ᚷ"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    for glyph in ("ᚠ", "ᚦ"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle -> TH068",
              rc == 1 and "TH068" in out, f"rc={rc}")
    for glyph in ("ᚨ", "ᚱ"):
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

    for glyph in ("ᚠ", "ᚢ", "ᚨ", "ᚱ", "ᚲ", "ᚷ"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "Baseline", "Bottom"),
            outline)
        check(f"{glyph} Baseline replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        replace_selector("ᚦ", "Baseline", "Bottom"), outline)
    check("ᚦ Baseline replacing Extremes.Bottom -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        replace_selector("ᚠ", "CapHeight", "Top"), outline)
    check("ᚠ CapHeight replaces Extremes.Top, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("ᚢ", "ᚲ", "ᚷ"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "HorizontalBar.Middle",
                             "Bottom"),
            outline)
        check(f"{glyph} HorizontalBar replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    for glyph, diag in (("ᚠ", "TH068"), ("ᚦ", "TH068"),
                        ("ᚨ", "TH004"), ("ᚱ", "TH004")):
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
        check(f"{doc} mentions runic example",
              "runic-letters.tsharp" in text
              and "outline-runic.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
