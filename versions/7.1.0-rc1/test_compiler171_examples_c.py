#!/usr/bin/env python3
"""compiler171 system C: syriac-letters example.

Pins the measured behaviour documented for
examples/syriac-letters.tsharp (literal U+0710 / U+0712 /
U+0715 / U+0718 / U+0724 / U+0730 / U+0741, alaph / beth /
dalath / waw / final semkath / pthaha above / qushshaya):
warning-free 1612-byte output, glyph order (uniXXXX post
names), bboxes, instruction lengths, hmtx, vertical
metrics, no GSUB/GPOS/GDEF/COLR/CPAL; cmap Format 4 and
12 both bind the 8 documented codepoints; joining-form
selection, the lamadh-alaph ligature and vowel-point /
hard-dot / soft-dot placement are not made (no
GSUB/GPOS/GDEF), other forms bind separately, sequence
names are dead while parts bind separately; no
letter/script name, bare transliteration (aleph aside),
vowel-point/punctuation/joining name, digit/currency name
or uni/u name binds, but aleph binds U+2135, a/e/i/o/u and
A/E/I/O/U bind ASCII, zero..nine bind U+0030..U+0039, and
punctuation and currency names bind elsewhere, coexisting
next to literal Syriac glyphs where documented; uni0710
next to literal U+0710 stops with TH050 while syriacbeth,
beth and alaph coexist dead, suffixed literals (joining
suffixes included) bind nothing, same literal twice is
TH050; the whole Syriac block U+0700..U+074F (80,
unassigned gaps included) binds literally in two runs,
and no advance is automatic (vowel point and hard dot
included); ZWSP/ZWNJ/ZWJ bind only as literals; OS/2
range bits split as documented; omitting metrics() drops
only asymmetric U+0724 1200 -> 1160, advance 4096 warns
TH202 and 700 warns TH201 + TH202 but both build;
Baseline/CapHeight/XHeight/Descender/HorizontalBar/
VerticalPair acceptance follows the geometry as
documented; and examples/, setup.py EXAMPLES and
MANIFEST.in agree mechanically.

Counts here are this suite only.  Not a GA/freeze/
completion declaration; beta2 maintenance mode, version
unchanged.  Shaper behaviour (joining-form selection,
lamadh-alaph ligature, vowel-point/hard-dot/soft-dot and
two-dots placement, ZWJ/ZWNJ joining control, RTL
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
EXAMPLE = ROOT / "examples" / "syriac-letters.tsharp"
OUTLINE = ROOT / "examples" / "outline-syriac.json"
RESULTS = []
AL = "\u0710"; BE = "\u0712"; DA = "\u0715"; WA = "\u0718"
FS = "\u0724"; PT = "\u0730"; QU = "\u0741"
GLYPHS = [AL, BE, DA, WA, FS, PT, QU]
POST = ["uni0710", "uni0712", "uni0715", "uni0718",
        "uni0724", "uni0730", "uni0741"]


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
    shape = outline["glyphs"][DA]
    return {"unitsPerEm": 2048,
            "glyphs": {n: copy.deepcopy(shape) for n in names}}


def main():
    src = EXAMPLE.read_text(encoding="utf-8")
    code = src[src.index(f'\nmetrics("{AL}")') + 1:]
    outline = json.loads(OUTLINE.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "syriac.ttf"
        r = run_cli(EXAMPLE, OUTLINE, out)
        check("syriac example compiles warning-free",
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
              (200, 320, 1000, 1560), (200, 0, 1000, 1560),
              (200, 0, 960, 1560), (200, 0, 1000, 1560),
              (200, -340, 1000, 1560)],
          f"{font['bbox']}")
    check("instruction lengths 26/26/14/14/14/26/14",
          [font["instr"][g] for g in POST]
          == [26, 26, 14, 14, 14, 26, 14],
          f"{font['instr']}")
    check("hmtx (vowel point/hard dot also 1200)",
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
    check("1612 bytes, overall checksum 0xB1B0AFBA",
          font["bytes"] == 1612
          and font["checksum"] == 0xB1B0AFBA,
          f"{font['checksum']:#010x} bytes={font['bytes']}")

    # Omitting metrics(): only asymmetric FS drops.
    no_metrics = re.sub(r'metrics\("[^"]+"\) \{[^}]*\}\n',
                        "", code)
    rc, out, font = run_variant(no_metrics, outline)
    check("no metrics: FS 1200->1160, rest reproduced",
          rc == 0 and "warning" not in out.lower()
          and font["hmtx"]["uni0724"] == (1160, 200)
          and font["hmtx"]["uni0710"] == (1200, 200)
          and font["hmtx"]["uni0741"] == (1200, 200)
          and font["hmtx"]["space"] == (512, 0),
          f"rc={rc}")
    for value, codes in (("4096", ("TH202",)),
                         ("700", ("TH201", "TH202"))):
        old = f'metrics("{FS}") {{\n  advance = 1200'
        assert code.count(old) == 1
        variant = code.replace(
            old, f'metrics("{FS}") {{\n  advance = {value}', 1)
        rc, out, font = run_variant(variant, outline)
        check(f"FS advance {value} (rsb 240) -> "
              f"{'+'.join(codes)} but builds",
              rc == 0 and all(c in out for c in codes)
              and font["hmtx"]["uni0724"] == (int(value), 200),
              f"rc={rc}")

    # Dead names (aleph aside: it binds U+2135, below).
    dead_batches = (
        ("letter/script names bind nothing",
         "syriacalaph syriacbeth syriacdalath syriacwaw "
         "syriacfinalsemkath syriacpthaha syriacqushshaya "
         "alaph-syriac syriac-alaph alaph syriac "
         "syriacletteralaph letteralaph syriacpthahaabove "
         "pthahaabove pthaha qushshaya rukkakha seyame "
         "garshuni estrangelo serto madnhaya "
         "abbreviationmark contraction".split()),
        ("bare transliterations bind nothing (aleph aside)",
         "beth gamal dalath he waw zain heth teth yudh kaph "
         "lamadh mim nun semkath pe sadhe qaph rish shin taw "
         "alef bet gimel dalet vav zayin het tet yod kaf "
         "lamed mem samekh ayin peh tsadi qof resh tav".split()),
        ("vowel-point/punctuation/joining names bind nothing",
         "zqapha rbasa zlama hbasa esasa rwaha femininedot "
         "supralinearfullstop sublinearfullstop "
         "supralinearcolon horizontalcolon harkleanobelus "
         "barrekh music finalsemkath dotlessdalathrish "
         "superscriptalaph gamalgarshuni tethgarshuni yudhhe "
         "reversedpe persianbheth sogdianzhain pthahabelow "
         "pthahadotted zqaphaabove hbasaabove esasaabove "
         "twodotsabove threedotsabove obliquelineabove "
         "vowelpoint harddot softdot pluraldots lamadhalaph "
         "ligature joining initial medial final "
         "isolated".split()),
        ("digit/currency/uni names bind nothing",
         "syriacdigitone digitone syriacone rupee rupees "
         "paisa cents dollars uni0710 u0710 uni0712 uni0715 "
         "uni0724 uni0730 uni0741".split()),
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
            ("aleph binds U+2135, not Syriac",
             ["aleph"], {0x2135: "aleph"}),
            ("a/e/i/o/u bind ASCII, not Syriac",
             ["a", "e", "i", "o", "u"],
             {ord(c): c for c in "aeiou"}),
            ("A/E/I/O/U bind ASCII, not Syriac",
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
            ("a coexists next to literal U+0710",
             ["a", AL], [".notdef", "a", "uni0710"],
             {0x0061: "a", 0x0710: "uni0710"}),
            ("A coexists next to literal U+0710",
             ["A", AL], [".notdef", "A", "uni0710"],
             {0x0041: "A", 0x0710: "uni0710"}),
            ("aleph coexists next to literal U+0710",
             ["aleph", AL], [".notdef", "aleph", "uni0710"],
             {0x2135: "aleph", 0x0710: "uni0710"}),
            ("zero coexists next to supralinear full stop",
             ["zero", "\u0701"],
             [".notdef", "zero", "uni0701"],
             {0x0030: "zero", 0x0701: "uni0701"}),
            ("period coexists next to literal beth",
             ["period", BE],
             [".notdef", "period", "uni0712"],
             {0x002E: "period", 0x0712: "uni0712"}),
            ("dollar coexists next to literal beth",
             ["dollar", BE],
             [".notdef", "dollar", "uni0712"],
             {0x0024: "dollar", 0x0712: "uni0712"}),
            ("cent coexists next to literal beth",
             ["cent", BE], [".notdef", "cent", "uni0712"],
             {0x00A2: "cent", 0x0712: "uni0712"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")

    rc, out, _ = run_variant(
        named_src(["uni0710", AL]),
        named_outline(outline, ["uni0710", AL]))
    check("uni0710 + literal U+0710 -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")
    for dead, lit, post in (("syriacbeth", BE, "uni0712"),
                            ("beth", BE, "uni0712"),
                            ("alaph", AL, "uni0710")):
        rc, out, font = run_variant(
            named_src([dead, lit]),
            named_outline(outline, [dead, lit]))
        check(f"{dead} dead next to literal {post}",
              rc == 0 and "warning" not in out.lower()
              and font["order"] == [".notdef", dead, post]
              and cmap_by_format(font).get(4) == {ord(lit): post},
              f"rc={rc}")
    suffixed = [AL + ".alt", AL + ".init", BE + ".init",
                BE + ".medi", BE + ".fina", DA + ".alt",
                PT + ".alt", QU + ".alt", FS + ".alt"]
    rc, out, font = run_variant(
        named_src(suffixed), named_outline(outline, suffixed))
    check("suffixed literals bind nothing, _0712.init posts",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_0710.alt",
                                "_0710.init", "_0712.init",
                                "_0712.medi", "_0712.fina",
                                "_0715.alt", "_0730.alt",
                                "_0741.alt", "_0724.alt"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    rc, out, font = run_variant(
        named_src([BE + ".init", BE]),
        named_outline(outline, [BE + ".init", BE]))
    check("beth.init dead next to literal beth",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_0712.init",
                                "uni0712"]
          and cmap_by_format(font).get(4) == {0x0712: "uni0712"},
          f"rc={rc}")
    rc, out, _ = run_variant(
        named_src([BE, BE]), named_outline(outline, [BE]))
    check("same literal twice -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")

    # Other forms bind separately; sequences dead.
    others = [chr(cp) for cp in (
        0x0700, 0x0701, 0x0702, 0x0703, 0x0704, 0x0705,
        0x0706, 0x0707, 0x0708, 0x0709, 0x070a, 0x070b,
        0x070c, 0x070d, 0x070f, 0x0710, 0x0711, 0x0712,
        0x0713, 0x0714, 0x0715, 0x0716, 0x0717, 0x0718,
        0x0719, 0x071a, 0x071b, 0x071c, 0x071d, 0x071e,
        0x071f, 0x0720, 0x0721, 0x0722, 0x0723, 0x0724,
        0x0725, 0x0726, 0x0727, 0x0728, 0x0729, 0x072a,
        0x072b, 0x072c, 0x072d, 0x072e, 0x072f, 0x0730,
        0x0731, 0x0732, 0x0733, 0x0734, 0x0735, 0x0736,
        0x0737, 0x0738, 0x0739, 0x073a, 0x073b, 0x073c,
        0x073d, 0x073e, 0x073f, 0x0740, 0x0741, 0x0742,
        0x0743, 0x0744, 0x0745, 0x0746, 0x0747, 0x0748,
        0x0749, 0x074a, 0x074d, 0x074e, 0x074f)]
    rc, out, font = run_variant(
        named_src(others), named_outline(outline, others))
    check("other Syriac forms bind separately",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef"] + [
              f"uni{ord(c):04X}" for c in others]
          and cmap_by_format(font).get(4) == {
              ord(c): f"uni{ord(c):04X}" for c in others},
          f"rc={rc}")
    sequences = [BE + AL, BE + BE, "\u0720" + AL, BE + PT,
                 BE + "\u0731", BE + QU, BE + "\u0742",
                 DA + "\u0743", BE + "\u200d",
                 BE + "\u200c" + BE, BE + "\u0301", AL + BE,
                 BE + "\u0703", BE + "\u070f", BE + "\u0740",
                 "\u0717" + WA, "\u071d\u0717", BE + "\u073a",
                 BE + "\u073e", "\u072b" + PT, BE + "\u0745",
                 AL + PT, "\u0720" + AL + PT, BE + PT + QU]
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
            ("beth+alaph dead next to beth/alaph, parts bind",
             [BE + AL, BE, AL],
             [".notdef", "_0712_0710", "uni0712", "uni0710"],
             {0x0712: "uni0712", 0x0710: "uni0710"}),
            ("lamadh-alaph dead next to lamadh/alaph",
             ["\u0720" + AL, "\u0720", AL],
             [".notdef", "_0720_0710", "uni0720", "uni0710"],
             {0x0720: "uni0720", 0x0710: "uni0710"}),
            ("beth+pthaha dead next to beth and pthaha",
             [BE + PT, BE, PT],
             [".notdef", "_0712_0730", "uni0712", "uni0730"],
             {0x0712: "uni0712", 0x0730: "uni0730"}),
            ("beth+qushshaya dead next to beth and qushshaya",
             [BE + QU, BE, QU],
             [".notdef", "_0712_0741", "uni0712", "uni0741"],
             {0x0712: "uni0712", 0x0741: "uni0741"}),
            ("dalath+two-dots dead next to dalath and dots",
             [DA + "\u0743", DA, "\u0743"],
             [".notdef", "_0715_0743", "uni0715", "uni0743"],
             {0x0715: "uni0715", 0x0743: "uni0743"}),
            ("beth+ZWJ dead next to beth and ZWJ",
             [BE + "\u200d", BE, "\u200d"],
             [".notdef", "_0712_200D", "uni0712", "uni200D"],
             {0x0712: "uni0712", 0x200d: "uni200D"}),
            ("yudh+he dead next to yudh/he/yudh-he",
             ["\u071d\u0717", "\u071d", "\u0717", "\u071e"],
             [".notdef", "_071D_0717", "uni071D", "uni0717",
              "uni071E"],
             {0x071d: "uni071D", 0x0717: "uni0717",
              0x071e: "uni071E"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")

    # Whole block binds literally (80 in two runs).
    for label, cps, first, last in (
            ("U+0700..072F (48) bind",
             list(range(0x0700, 0x0730)),
             (0x0700, "uni0700"), (0x072f, "uni072F")),
            ("U+0730..074F (32) bind",
             list(range(0x0730, 0x0750)),
             (0x0730, "uni0730"), (0x074f, "uni074F"))):
        names = [chr(cp) for cp in cps]
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        cmap = cmap_by_format(font).get(4, {}) if font else {}
        check(label,
              rc == 0 and len(cmap) == len(names)
              and cmap.get(first[0]) == first[1]
              and cmap.get(last[0]) == last[1],
              f"rc={rc} cmap={len(cmap)}")
    # No automatic advance, vowel point/hard dot included.
    auto = [AL, BE, DA, WA, FS, PT, QU]
    rect = {"contours": [[
        {"x": 150, "y": 0, "onCurve": True},
        {"x": 950, "y": 0, "onCurve": True},
        {"x": 950, "y": 700, "onCurve": True},
        {"x": 150, "y": 700, "onCurve": True}]]}
    rc, out, font = run_variant(
        named_src(auto),
        {"unitsPerEm": 2048,
         "glyphs": {n: copy.deepcopy(rect) for n in auto}})
    check("advance is not automatic (1100, point/dot too)",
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
            ("U+0710 alone", [AL], (0, 0, 0, 0), (0, 0)),
            ("beth alone", [BE], (0, 0, 0, 0), (0, 0)),
            ("dalath alone", [DA], (0, 0, 0, 0), (0, 0)),
            ("waw alone", [WA], (0, 0, 0, 0), (0, 0)),
            ("final semkath alone", [FS], (0, 0, 0, 0), (0, 0)),
            ("pthaha alone", [PT], (0, 0, 0, 0), (0, 0)),
            ("qushshaya alone", [QU], (0, 0, 0, 0), (0, 0)),
            ("aleph alone", ["aleph"], (0, 0, 0, 0), (0, 0)),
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
                  and names[0] != "space"
                  else 0x2135 if names[0] == "aleph" else 0x20:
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

    for glyph in (AL, BE, WA, FS, PT, QU):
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
        insert_selector(DA, "Baseline"), outline)
    check("dalath Baseline -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, _ = run_variant(
        replace_selector(DA, "Baseline", "Bottom"), outline)
    check("dalath Baseline replacing Extremes.Bottom -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        insert_selector(AL, "CapHeight"), outline)
    check("U+0710 CapHeight accepted, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0, f"rc={rc}")
    rc, out, font = run_variant(
        replace_selector(AL, "CapHeight", "Top"), outline)
    check("U+0710 CapHeight replaces Extremes.Top, "
          "sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0, f"rc={rc}")
    for glyph in (BE, DA, WA, FS, PT, QU):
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
    for glyph in (FS, QU):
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
    for glyph, diag in ((AL, "TH068"), (BE, "TH068"),
                        (DA, "TH068"), (WA, "TH004"),
                        (PT, "TH004")):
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
        check(f"{doc} mentions syriac example",
              "syriac-letters.tsharp" in text
              and "outline-syriac.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
