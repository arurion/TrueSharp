#!/usr/bin/env python3
"""compiler174 system C: ogham-letters example.

Pins the measured behaviour documented for
examples/ogham-letters.tsharp (literal U+1680 / U+1681 /
U+1682 / U+1685 / U+1690 / U+169B / U+169C, space mark /
letter beith / letter luis / letter nion / letter ailm /
feather mark / reversed feather mark): warning-free
1552-byte output, glyph order (uniXXXX post names),
bboxes, instruction lengths, hmtx, vertical metrics, no
GSUB/GPOS/GDEF/COLR/CPAL; cmap Format 4 and 12 both bind
the 8 documented codepoints; stem-line joining, vertical
layout and ligature shaping are not made (no GSUB/GPOS/
GDEF), other letters bind separately, sequence names are
dead while parts bind separately; no letter/script name,
mark/stem name, multi-letter transliteration, digit/
currency name or uni/u name binds, but single
transliteration letters bind ASCII, zero..nine bind
U+0030..U+0039, alpha/beta/lambda/nu/pi/omega bind
Greek, mu binds U+00B5, aleph binds U+2135, space binds
U+0020 (not U+1680), bracketleft/bracketright/bar bind
U+005B/U+005D/U+007C, and punctuation and currency names
bind elsewhere, coexisting next to literal Ogham glyphs
where documented; uni1681 next to literal U+1681 stops
with TH050 while beith, spacemark and feathermark
coexist dead, suffixed literals bind nothing, same
literal twice is TH050; the whole Ogham block
U+1680..U+169F (32, unassigned gaps included) binds
literally, and no advance is automatic (space mark and
feather marks included); ZWSP/ZWNJ/ZWJ bind only as
literals; OS/2 range bits split as documented; omitting
metrics() drops only asymmetric U+1685 1200 -> 1160,
advance 4096 warns TH202 and 700 warns TH201 + TH202 but
both build; Baseline/CapHeight/XHeight/Descender/
HorizontalBar/VerticalPair acceptance follows the
geometry as documented; and examples/, setup.py EXAMPLES
and MANIFEST.in agree mechanically.

Counts here are this suite only.  Not a GA/freeze/
completion declaration; beta2 maintenance mode, version
unchanged.  Shaper behaviour (stem-line joining,
feather-mark enclosure, vertical layout, ligature
shaping, ZWJ/ZWNJ control, combining-acute placement,
fallback) and rasterizer rendering are not verified by
this suite.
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
EXAMPLE = ROOT / "examples" / "ogham-letters.tsharp"
OUTLINE = ROOT / "examples" / "outline-ogham.json"
RESULTS = []
SM = "\u1680"; BE = "\u1681"; LU = "\u1682"; NI = "\u1685"
AI = "\u1690"; FE = "\u169b"; RF = "\u169c"
GLYPHS = [SM, BE, LU, NI, AI, FE, RF]
POST = ["uni1680", "uni1681", "uni1682", "uni1685",
        "uni1690", "uni169B", "uni169C"]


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
    shape = outline["glyphs"][SM]
    return {"unitsPerEm": 2048,
            "glyphs": {n: copy.deepcopy(shape) for n in names}}


def main():
    src = EXAMPLE.read_text(encoding="utf-8")
    code = src[src.index(f'\nmetrics("{SM}")') + 1:]
    outline = json.loads(OUTLINE.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "ogham.ttf"
        r = run_cli(EXAMPLE, OUTLINE, out)
        check("ogham example compiles warning-free",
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
              (200, 320, 1000, 1560), (200, 0, 1000, 1720),
              (200, 0, 1000, 1560), (200, 0, 960, 1560),
              (200, 0, 1000, 1560), (200, 0, 1000, 1560),
              (200, -340, 1000, 1560)],
          f"{font['bbox']}")
    check("instruction lengths 14/26/26/14/26/14/14",
          [font["instr"][g] for g in POST]
          == [14, 26, 26, 14, 26, 14, 14],
          f"{font['instr']}")
    check("hmtx (space/feather marks also 1200)",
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
    check("1552 bytes, overall checksum 0xB1B0AFBA",
          font["bytes"] == 1552
          and font["checksum"] == 0xB1B0AFBA,
          f"{font['checksum']:#010x} bytes={font['bytes']}")

    # Omitting metrics(): only asymmetric NI drops.
    no_metrics = re.sub(r'metrics\("[^"]+"\) \{[^}]*\}\n',
                        "", code)
    rc, out, font = run_variant(no_metrics, outline)
    check("no metrics: NI 1200->1160, rest reproduced",
          rc == 0 and "warning" not in out.lower()
          and font["hmtx"]["uni1685"] == (1160, 200)
          and font["hmtx"]["uni1680"] == (1200, 200)
          and font["hmtx"]["uni169C"] == (1200, 200)
          and font["hmtx"]["space"] == (512, 0),
          f"rc={rc}")
    for value, codes in (("4096", ("TH202",)),
                         ("700", ("TH201", "TH202"))):
        old = f'metrics("{NI}") {{\n  advance = 1200'
        assert code.count(old) == 1
        variant = code.replace(
            old, f'metrics("{NI}") {{\n  advance = {value}', 1)
        rc, out, font = run_variant(variant, outline)
        check(f"NI advance {value} (rsb 240) -> "
              f"{'+'.join(codes)} but builds",
              rc == 0 and all(c in out for c in codes)
              and font["hmtx"]["uni1685"] == (int(value), 200),
              f"rc={rc}")

    # Dead names (single letters/mu/space aside: they bind).
    dead_batches = (
        ("letter names bind nothing",
         "oghambeith beith luis fearn sail nion uath dair "
         "tinne coll ceirt muin gort ngeadal straif ruis "
         "ailm onn ur eadhadh iodhadh eabhadh or uilleann "
         "ifin eamhancholl peith".split()),
        ("script/mark/stem names bind nothing",
         "ogham oghamspacemark spacemark feathermark "
         "reversedfeathermark feather stemline stem forfeda "
         "aicme ogam oghamletterbeith letterbeith vertical "
         "upright inscription joining ligature".split()),
        ("multi-letter transliterations bind nothing",
         "ng st ea oi ui ia blfsn".split()),
        ("digit/currency/uni names bind nothing",
         "uni1680 uni1681 uni1682 uni1685 uni1690 uni169B "
         "uni169C u1681 digitone oneogham pound pounds "
         "cents dollars".split()),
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
            ("alpha/beta/lambda/nu/pi/omega bind Greek",
             ["alpha", "beta", "lambda", "nu", "pi", "omega"],
             {0x03B1: "alpha", 0x03B2: "beta",
              0x03BB: "lambda", 0x03BD: "nu",
              0x03C0: "pi", 0x03C9: "omega"}),
            ("mu binds U+00B5, aleph binds U+2135",
             ["mu", "aleph"],
             {0x00B5: "mu", 0x2135: "aleph"}),
            ("b/l/f/s/n/h/d/t/c/m/g/r/p bind ASCII",
             list("blfsnhdtcmgrp"),
             {ord(c): c for c in "blfsnhdtcmgrp"}),
            ("a/o/u/e/i bind ASCII, not Ogham vowels",
             list("aouei"), {ord(c): c for c in "aouei"}),
            ("B/L/N/A/O/U/E/I bind ASCII",
             list("BLNAOUEI"),
             {ord(c): c for c in "BLNAOUEI"}),
            ("zero..nine bind U+0030..U+0039",
             ["zero", "one", "two", "three", "four", "five",
              "six", "seven", "eight", "nine"],
             {0x30 + i: n for i, n in enumerate(
                 ["zero", "one", "two", "three", "four",
                  "five", "six", "seven", "eight", "nine"])}),
            ("space/period/comma/hyphen/bar/brackets/etc",
             ["space", "period", "comma", "hyphen",
              "asterisk", "bar", "slash", "bracketleft",
              "bracketright", "parenleft", "parenright",
              "backslash", "ellipsis", "colon", "question",
              "exclam", "quotedbl", "quotesingle",
              "quoteleft", "quoteright", "semicolon",
              "underscore"],
             {0x0020: "space", 0x002E: "period",
              0x002C: "comma", 0x002D: "hyphen",
              0x002A: "asterisk", 0x007C: "bar",
              0x002F: "slash", 0x005B: "bracketleft",
              0x005D: "bracketright", 0x0028: "parenleft",
              0x0029: "parenright", 0x005C: "backslash",
              0x2026: "ellipsis", 0x003A: "colon",
              0x003F: "question", 0x0021: "exclam",
              0x0022: "quotedbl", 0x0027: "quotesingle",
              0x2018: "quoteleft", 0x2019: "quoteright",
              0x003B: "semicolon", 0x005F: "underscore"}),
            ("dollar/cent/sterling/Euro/yen/franc elsewhere",
             ["dollar", "cent", "sterling", "Euro", "yen",
              "franc"],
             {0x0024: "dollar", 0x00A2: "cent",
              0x00A3: "sterling", 0x20AC: "Euro",
              0x00A5: "yen", 0x20A3: "franc"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == [".notdef"] + names
              and cmap_by_format(font).get(4) == cmap
              and cmap_by_format(font).get(12) == cmap,
              f"rc={rc}")

    for label, names, order, cmap in (
            ("space coexists next to literal space mark",
             ["space", SM], [".notdef", "space", "uni1680"],
             {0x0020: "space", 0x1680: "uni1680"}),
            ("b coexists next to literal beith",
             ["b", BE], [".notdef", "b", "uni1681"],
             {0x0062: "b", 0x1681: "uni1681"}),
            ("l coexists next to literal luis",
             ["l", LU], [".notdef", "l", "uni1682"],
             {0x006C: "l", 0x1682: "uni1682"}),
            ("n coexists next to literal nion",
             ["n", NI], [".notdef", "n", "uni1685"],
             {0x006E: "n", 0x1685: "uni1685"}),
            ("a coexists next to literal ailm",
             ["a", AI], [".notdef", "a", "uni1690"],
             {0x0061: "a", 0x1690: "uni1690"}),
            ("bracketleft coexists next to feather mark",
             ["bracketleft", FE],
             [".notdef", "bracketleft", "uni169B"],
             {0x005B: "bracketleft", 0x169B: "uni169B"}),
            ("bracketright coexists next to reversed feather",
             ["bracketright", RF],
             [".notdef", "bracketright", "uni169C"],
             {0x005D: "bracketright", 0x169C: "uni169C"}),
            ("bar coexists next to literal beith",
             ["bar", BE], [".notdef", "bar", "uni1681"],
             {0x007C: "bar", 0x1681: "uni1681"}),
            ("mu coexists next to literal muin",
             ["mu", "\u168b"],
             [".notdef", "mu", "uni168B"],
             {0x00B5: "mu", 0x168B: "uni168B"}),
            ("alpha coexists next to literal ailm",
             ["alpha", AI], [".notdef", "alpha", "uni1690"],
             {0x03B1: "alpha", 0x1690: "uni1690"}),
            ("dollar coexists next to literal beith",
             ["dollar", BE],
             [".notdef", "dollar", "uni1681"],
             {0x0024: "dollar", 0x1681: "uni1681"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")

    rc, out, _ = run_variant(
        named_src(["uni1681", BE]),
        named_outline(outline, ["uni1681", BE]))
    check("uni1681 + literal U+1681 -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")
    for dead, lit, post in (("beith", BE, "uni1681"),
                            ("spacemark", SM, "uni1680"),
                            ("feathermark", FE, "uni169B")):
        rc, out, font = run_variant(
            named_src([dead, lit]),
            named_outline(outline, [dead, lit]))
        check(f"{dead} dead next to literal {post}",
              rc == 0 and "warning" not in out.lower()
              and font["order"] == [".notdef", dead, post]
              and cmap_by_format(font).get(4) == {ord(lit): post},
              f"rc={rc}")
    suffixed = [BE + ".alt", BE + ".init", LU + ".alt",
                NI + ".alt", AI + ".alt", FE + ".alt",
                RF + ".alt", SM + ".alt", BE + ".vert"]
    rc, out, font = run_variant(
        named_src(suffixed), named_outline(outline, suffixed))
    check("suffixed literals bind nothing, _1681.alt posts",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_1681.alt",
                                "_1681.init", "_1682.alt",
                                "_1685.alt", "_1690.alt",
                                "_169B.alt", "_169C.alt",
                                "_1680.alt", "_1681.vert"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    rc, out, font = run_variant(
        named_src([BE + ".vert", BE]),
        named_outline(outline, [BE + ".vert", BE]))
    check("beith.vert dead next to literal beith",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_1681.vert",
                                "uni1681"]
          and cmap_by_format(font).get(4) == {0x1681: "uni1681"},
          f"rc={rc}")
    rc, out, _ = run_variant(
        named_src([BE, BE]), named_outline(outline, [BE]))
    check("same literal twice -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")

    # Other letters bind separately; sequences dead.
    others = [chr(cp) for cp in range(0x1680, 0x169D)
              if chr(cp) not in GLYPHS]
    rc, out, font = run_variant(
        named_src(others), named_outline(outline, others))
    check("other Ogham letters bind separately",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef"] + [
              f"uni{ord(c):04X}" for c in others]
          and cmap_by_format(font).get(4) == {
              ord(c): f"uni{ord(c):04X}" for c in others},
          f"rc={rc}")
    sequences = [FE + BE, BE + LU, SM + BE, BE + SM,
                 AI + "\u1691", BE + BE, FE + BE + LU + RF,
                 BE + "\u200d", BE + "\u200c" + LU,
                 BE + "\u0301", RF + BE, BE + AI,
                 "\u1692" + AI, BE + "\u168b",
                 AI + "\u1691\u1692", FE + RF, NI + AI,
                 LU + NI, BE + FE, SM + SM,
                 "\u1683\u1684", BE + "\u169a",
                 FE + BE + RF, AI + "\u1693"]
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
            ("feather+be+lu+rev dead next to its parts",
             [FE + BE + LU + RF, FE, BE, LU, RF],
             [".notdef", "_169B_1681_1682_169C", "uni169B",
              "uni1681", "uni1682", "uni169C"],
             {0x169B: "uni169B", 0x1681: "uni1681",
              0x1682: "uni1682", 0x169C: "uni169C"}),
            ("space-mark+beith dead next to its parts",
             [SM + BE, SM, BE],
             [".notdef", "_1680_1681", "uni1680", "uni1681"],
             {0x1680: "uni1680", 0x1681: "uni1681"}),
            ("beith+space-mark dead next to its parts",
             [BE + SM, BE, SM],
             [".notdef", "_1681_1680", "uni1681", "uni1680"],
             {0x1681: "uni1681", 0x1680: "uni1680"}),
            ("beith+luis dead next to beith and luis",
             [BE + LU, BE, LU],
             [".notdef", "_1681_1682", "uni1681", "uni1682"],
             {0x1681: "uni1681", 0x1682: "uni1682"}),
            ("ailm+onn dead next to ailm and onn",
             [AI + "\u1691", AI, "\u1691"],
             [".notdef", "_1690_1691", "uni1690", "uni1691"],
             {0x1690: "uni1690", 0x1691: "uni1691"}),
            ("beith+ZWJ dead next to beith and ZWJ",
             [BE + "\u200d", BE, "\u200d"],
             [".notdef", "_1681_200D", "uni1681", "uni200D"],
             {0x1681: "uni1681", 0x200d: "uni200D"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")

    # Whole block binds literally (32 in one run).
    names = [chr(cp) for cp in range(0x1680, 0x16A0)]
    rc, out, font = run_variant(
        named_src(names), named_outline(outline, names))
    cmap = cmap_by_format(font).get(4, {}) if font else {}
    check("U+1680..169F (32) bind",
          rc == 0 and len(cmap) == 32
          and cmap.get(0x1680) == "uni1680"
          and cmap.get(0x169F) == "uni169F",
          f"rc={rc} cmap={len(cmap)}")
    # No automatic advance, space/feather marks included.
    rect = {"contours": [[
        {"x": 150, "y": 0, "onCurve": True},
        {"x": 950, "y": 0, "onCurve": True},
        {"x": 950, "y": 700, "onCurve": True},
        {"x": 150, "y": 700, "onCurve": True}]]}
    rc, out, font = run_variant(
        named_src(GLYPHS),
        {"unitsPerEm": 2048,
         "glyphs": {n: copy.deepcopy(rect) for n in GLYPHS}})
    check("advance is not automatic (1100, marks too)",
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
            ("U+1680 alone", [SM], (0, 0, 0, 0), (0, 0)),
            ("beith alone", [BE], (0, 0, 0, 0), (0, 0)),
            ("luis alone", [LU], (0, 0, 0, 0), (0, 0)),
            ("nion alone", [NI], (0, 0, 0, 0), (0, 0)),
            ("ailm alone", [AI], (0, 0, 0, 0), (0, 0)),
            ("feather mark alone", [FE],
             (0, 0, 0, 0), (0, 0)),
            ("reversed feather alone", [RF],
             (0, 0, 0, 0), (0, 0)),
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

    for glyph in (BE, LU, NI, AI, FE, RF):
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
        insert_selector(SM, "Baseline"), outline)
    check("space mark Baseline -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, _ = run_variant(
        replace_selector(SM, "Baseline", "Bottom"), outline)
    check("space mark Baseline replacing Extremes.Bottom "
          "-> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        insert_selector(BE, "CapHeight"), outline)
    check("U+1681 CapHeight accepted, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0, f"rc={rc}")
    rc, out, font = run_variant(
        replace_selector(BE, "CapHeight", "Top"), outline)
    check("U+1681 CapHeight replaces Extremes.Top, "
          "sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0, f"rc={rc}")
    for glyph in (SM, LU, NI, AI, FE, RF):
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
    for glyph in (NI, RF):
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
    for glyph, diag in ((SM, "TH068"), (BE, "TH068"),
                        (LU, "TH068"), (AI, "TH004"),
                        (FE, "TH004")):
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
        check(f"{doc} mentions ogham example",
              "ogham-letters.tsharp" in text
              and "outline-ogham.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
