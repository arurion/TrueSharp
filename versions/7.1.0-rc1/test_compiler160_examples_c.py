#!/usr/bin/env python3
"""compiler160 system C: myanmar-letters example.

Pins the measured behaviour documented for
examples/myanmar-letters.tsharp (literal က / ခ / ဂ / င /
စ / န / မ, ka / kha / ga / nga / ca / na / ma): the
example compiles warning-free and reads back with the
documented glyph order (uniXXXX post names), bboxes,
instruction lengths, hmtx, vertical metrics and no
GSUB/GPOS/GDEF/COLR/CPAL table; cmap Format 4 and 12
both bind the 8 documented codepoints; kinzi, stacked
consonants at virama, asat finals, medial attachment
and vowel-sign placement/reordering are not made (no
GSUB/GPOS/GDEF), the independent-vowel / vowel-sign /
anusvara / dot-below / visarga / virama / asat /
medial / great-sa / digit-zero / little-section /
section / aforementioned / genitive forms bind
separately, sequence names (vowel signs, anusvara, dot
below, visarga, asat, medials, kinzi, stacked, ZWJ,
great-sa) are dead while the parts bind separately; no
letter/script name, bare transliteration, vowel/mark
name, digit/currency name or uni/u name binds, but
a / e / i / o / u bind ASCII (coexisting next to the
literal independent vowels), zero..nine bind
U+0030..U+0039, period / comma / hyphen / asterisk /
bar / slash / brackets / parens / backslash / ellipsis
/ colon bind their ASCII / U+2026 codepoints (period
coexisting next to literal ။, comma next to ၊, zero
next to ၀) and section binds U+00A7 instead of dying
(coexisting next to literal ။); uni1000 declared next
to literal က stops with TH050 while myanmarka and
kyat coexist dead, suffixed literals bind nothing and
က.alt coexists next to က; the same literal twice is
TH050; the whole block U+1000..U+109F (160, no
unassigned gap) binds literally in three runs, and no
advance is automatic (combining forms, virama, asat
and medial ya included); ZWSP/ZWNJ/ZWJ bind only as
literal characters; OS/2 ulUnicodeRange 0x1 and
ulCodePageRange 0 split as က (and vowel sign i /
virama / section ။ / digit zero / shan exclamation)
alone 0/0, space alone 0x1/0, Latin A alone
0x1/0x20000001; omitting metrics() drops only the
asymmetric မ 1200 -> 1160, advance 4096 warns TH202
and 700 warns TH201 + TH202 but both build; Baseline
is accepted on က / ခ / င / စ / န / မ (replacing
Extremes.Bottom, ခ and န despite their 260 / -420
parts) but TH004 on ဂ; CapHeight is accepted only on
က (top 1720 = head.yMax, replacing Extremes.Top,
sCapHeight stays 0) and TH004 on the rest at top
1560; XHeight / Descender are TH004 on all seven
(Descender including န at -420); HorizontalBar.Middle
is accepted on န / မ (replacing Extremes.Bottom),
TH068 on က / ခ / ဂ and TH004 on င / စ;
VerticalPair.Leftmost is accepted on all seven and
replacing Extremes.Left works on all seven; and the
examples/ file list, setup.py EXAMPLES and MANIFEST.in
examples entries agree mechanically (checked with no
generated file left in examples/).

Counts here are this suite only.  Not a GA/freeze/
completion declaration; beta2 maintenance mode, version
unchanged.  Shaper behaviour (kinzi, stacked
consonants, asat finals, medial attachment, vowel-sign
placement and preposed-vowel reordering, anusvara /
dot below / visarga, word breaking at ZWSP, fallback)
and rasterizer rendering are not verified by this
suite.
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
EXAMPLE = ROOT / "examples" / "myanmar-letters.tsharp"
OUTLINE = ROOT / "examples" / "outline-myanmar.json"
RESULTS = []
GLYPHS = ["က", "ခ", "ဂ", "င", "စ", "န", "မ"]
POST = ["uni1000", "uni1001", "uni1002", "uni1004",
        "uni1005", "uni1014", "uni1019"]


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
    shape = outline["glyphs"]["ဂ"]
    return {"unitsPerEm": 2048,
            "glyphs": {n: copy.deepcopy(shape) for n in names}}


def main():
    src = EXAMPLE.read_text(encoding="utf-8")
    code = src[src.index('metrics("က")'):]
    outline = json.loads(OUTLINE.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "myanmar.ttf"
        r = run_cli(EXAMPLE, OUTLINE, out)
        check("myanmar example compiles warning-free",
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
    expected_cmap = {0x20: "space", 0x1000: "uni1000",
                     0x1001: "uni1001", 0x1002: "uni1002",
                     0x1004: "uni1004", 0x1005: "uni1005",
                     0x1014: "uni1014", 0x1019: "uni1019"}
    by_fmt = cmap_by_format(font)
    check("Format 4 and 12 both bind the 8 codepoints",
          by_fmt.get(4) == expected_cmap
          and by_fmt.get(12) == expected_cmap,
          f"{by_fmt}")
    check("bboxes",
          [font["bbox"][g] for g in POST] == [
              (200, 0, 1000, 1720), (200, 0, 1000, 1560),
              (200, 360, 1000, 1560), (200, 0, 1000, 1560),
              (200, 0, 1000, 1560), (200, -420, 1000, 1560),
              (200, 0, 960, 1560)],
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
          font["head_bbox"] == (100, -420, 1000, 1720),
          f"{font['head_bbox']}")
    check("hhea ascent/descent/advanceWidthMax",
          font["hhea"] == (1720, -420, 1200), f"{font['hhea']}")
    check("OS/2 typo/win/x-height/cap-height",
          font["os2"] == (1720, -420, 1720, 420, 0, 0),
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

    # Omitting metrics(): only asymmetric မ drops.
    no_metrics = re.sub(r'metrics\("[^"]+"\) \{[^}]*\}\n',
                        "", code)
    rc, out, font = run_variant(no_metrics, outline)
    check("no metrics: မ 1200->1160, rest reproduced",
          rc == 0 and "warning" not in out.lower()
          and font["hmtx"]["uni1019"] == (1160, 200)
          and font["hmtx"]["uni1000"] == (1200, 200)
          and font["hmtx"]["uni1014"] == (1200, 200)
          and font["hmtx"]["space"] == (512, 0),
          f"rc={rc}")

    for value, codes in (("4096", ("TH202",)),
                         ("700", ("TH201", "TH202"))):
        old = 'metrics("မ") {\n  advance = 1200'
        assert code.count(old) == 1
        variant = code.replace(
            old, f'metrics("မ") {{\n  advance = {value}', 1)
        rc, out, font = run_variant(variant, outline)
        check(f"မ advance {value} (rsb 240) -> "
              f"{'+'.join(codes)} but builds",
              rc == 0 and all(c in out for c in codes)
              and font["hmtx"]["uni1019"] == (int(value), 200),
              f"rc={rc}")

    # No letter/script/transliteration/vowel/mark/digit/
    # currency/uni name binds.  (section is the exception
    # below: it binds U+00A7.)
    dead_batches = (
        ("letter/script/transliteration names bind nothing",
         ["myanmarka", "myanmarkha", "myanmarga",
          "myanmarnga", "myanmarca", "myanmarna",
          "myanmama", "burmeseka", "letterka", "ka-myanmar",
          "myanmar-ka", "kamyanmar", "myanmar", "burmese",
          "myanmarletterka", "MyanmarKa", "MYANMARKA", "ka",
          "kha", "ga", "gha", "nga", "ca", "cha", "ja",
          "jha", "nya", "nnya", "tta", "ttha", "dda",
          "ddha", "nna", "ta", "tha", "da", "dha", "na",
          "pa", "pha", "ba", "bha", "ma", "ya", "ra", "la",
          "wa", "sa", "ha", "lla", "shana", "mone",
          "greatsa"]),
        ("vowel/mark names bind nothing",
         ["vowelsigntallaa", "vowelsignaa", "vowelsigni",
          "vowelsignii", "vowelsignu", "vowelsignuu",
          "vowelsigne", "vowelsignai", "aasign", "isign",
          "usign", "esign", "anusvara", "dotbelow",
          "visarga", "virama", "asat", "medialya",
          "medialra", "medialwa", "medialha",
          "consonantsignmedialya", "kinzi", "signvirama",
          "signasat", "signanusvara", "signdotbelow",
          "signvisarga", "littlesection", "locative",
          "completed", "aforementioned", "genitive",
          "symbolgenitive", "shanone", "shanexclamation",
          "tone1", "hathi"]),
        ("digit/currency/uni names bind nothing",
         ["myanmardigitzero", "myanmarzero",
          "myanmardigitone", "digitzero", "kyat",
          "kyatsign", "myanmarkyat", "currencykyat", "pya",
          "shandigitzero", "uni1000", "u1000", "uni1001",
          "uni102D", "uni1039", "uni103A", "uni1040",
          "uni104B"]),
    )
    for label, names in dead_batches:
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and cmap_by_format(font).get(4) == {}
              and cmap_by_format(font).get(12) == {},
              f"rc={rc}")

    # But singles/digits/punctuation/section bind elsewhere.
    singles = ["a", "e", "i", "o", "u"]
    rc, out, font = run_variant(
        named_src(singles), named_outline(outline, singles))
    check("a/e/i/o/u bind ASCII, not Myanmar vowels",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef"] + singles
          and cmap_by_format(font).get(4) == {
              0x61: "a", 0x65: "e", 0x69: "i", 0x6F: "o",
              0x75: "u"}
          and cmap_by_format(font).get(12) == {
              0x61: "a", 0x65: "e", 0x69: "i", 0x6F: "o",
              0x75: "u"},
          f"rc={rc}")
    digits = ["zero", "one", "two", "three", "four", "five",
              "six", "seven", "eight", "nine"]
    rc, out, font = run_variant(
        named_src(digits), named_outline(outline, digits))
    check("zero..nine bind U+0030..U+0039, not Myanmar",
          rc == 0 and "warning" not in out.lower()
          and cmap_by_format(font).get(4) == {
              0x30 + i: name for i, name in enumerate(digits)},
          f"rc={rc}")
    punct = ["period", "comma", "hyphen", "asterisk", "bar",
             "slash", "bracketleft", "bracketright",
             "parenleft", "parenright", "backslash",
             "ellipsis", "colon"]
    rc, out, font = run_variant(
        named_src(punct), named_outline(outline, punct))
    check("period/comma/hyphen/asterisk/bar/etc bind elsewhere",
          rc == 0 and "warning" not in out.lower()
          and cmap_by_format(font).get(4) == {
              0x002E: "period", 0x002C: "comma",
              0x002D: "hyphen", 0x002A: "asterisk",
              0x007C: "bar", 0x002F: "slash",
              0x005B: "bracketleft", 0x005D: "bracketright",
              0x0028: "parenleft", 0x0029: "parenright",
              0x005C: "backslash", 0x2026: "ellipsis",
              0x003A: "colon"},
          f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["section"]),
        named_outline(outline, ["section"]))
    check("section binds U+00A7, not U+104B",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "section"]
          and cmap_by_format(font).get(4) == {0x00A7: "section"}
          and cmap_by_format(font).get(12) == {0x00A7: "section"},
          f"rc={rc}")
    for label, names, order, cmap in (
            ("a coexists next to literal အ (U+0061+U+1021)",
             ["a", "အ"], [".notdef", "a", "uni1021"],
             {0x0061: "a", 0x1021: "uni1021"}),
            ("e coexists next to literal ဧ (U+0065+U+1027)",
             ["e", "ဧ"], [".notdef", "e", "uni1027"],
             {0x0065: "e", 0x1027: "uni1027"}),
            ("i coexists next to literal ဣ (U+0069+U+1023)",
             ["i", "ဣ"], [".notdef", "i", "uni1023"],
             {0x0069: "i", 0x1023: "uni1023"}),
            ("o coexists next to literal ဩ (U+006F+U+1029)",
             ["o", "ဩ"], [".notdef", "o", "uni1029"],
             {0x006F: "o", 0x1029: "uni1029"}),
            ("u coexists next to literal ဥ (U+0075+U+1025)",
             ["u", "ဥ"], [".notdef", "u", "uni1025"],
             {0x0075: "u", 0x1025: "uni1025"}),
            ("period coexists next to literal ။",
             ["period", "။"],
             [".notdef", "period", "uni104B"],
             {0x002E: "period", 0x104B: "uni104B"}),
            ("comma coexists next to literal ၊",
             ["comma", "၊"],
             [".notdef", "comma", "uni104A"],
             {0x002C: "comma", 0x104A: "uni104A"}),
            ("zero coexists next to literal ၀",
             ["zero", "၀"], [".notdef", "zero", "uni1040"],
             {0x0030: "zero", 0x1040: "uni1040"}),
            ("section coexists next to literal ။",
             ["section", "။"],
             [".notdef", "section", "uni104B"],
             {0x00A7: "section", 0x104B: "uni104B"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")

    rc, out, _ = run_variant(
        named_src(["uni1000", "က"]),
        named_outline(outline, ["uni1000", "က"]))
    check("uni1000 + literal က -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["myanmarka", "က"]),
        named_outline(outline, ["myanmarka", "က"]))
    check("myanmarka dead next to literal က",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "myanmarka",
                                "uni1000"]
          and cmap_by_format(font).get(4) == {0x1000: "uni1000"},
          f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["kyat", "က"]),
        named_outline(outline, ["kyat", "က"]))
    check("kyat dead next to literal က",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "kyat", "uni1000"]
          and cmap_by_format(font).get(4) == {0x1000: "uni1000"},
          f"rc={rc}")
    suffixed = ["က.alt", "က.mark", "က.sub", "က.blwf",
                "က.pstf", "က.vert", "က.abvm", "မ.alt"]
    rc, out, font = run_variant(
        named_src(suffixed), named_outline(outline, suffixed))
    check("suffixed literals bind nothing, _1000.alt posts",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_1000.alt",
                                "_1000.mark", "_1000.sub",
                                "_1000.blwf", "_1000.pstf",
                                "_1000.vert", "_1000.abvm",
                                "_1019.alt"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["က.alt", "က"]),
        named_outline(outline, ["က.alt", "က"]))
    check("က.alt dead next to literal က",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_1000.alt",
                                "uni1000"]
          and cmap_by_format(font).get(4) == {0x1000: "uni1000"},
          f"rc={rc}")
    rc, out, _ = run_variant(
        named_src(["က", "က"]), named_outline(outline, ["က"]))
    check("same literal twice -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")

    # Other forms bind separately; sequences dead.
    others = ["က", "ခ", "အ", "ဣ", "ဥ", "ဧ", "ဩ", "ါ",
              "ာ", "ိ", "ီ", "ု", "ူ", "ေ", "ဲ", "ံ",
              "့", "း", "္", "်", "ျ", "ြ", "ွ", "ှ",
              "ဿ", "၀", "၊", "။", "၎", "၏"]
    rc, out, font = run_variant(
        named_src(others), named_outline(outline, others))
    check("က/ခ/အ/ဣ/ဥ/ဧ/ဩ/ါ/ာ/ိ/ီ/ု/ူ/ေ/ဲ/ံ/့/း/္/်/ျ/ြ/ွ/ှ/ဿ/၀/၊/။/၎/၏ bind separately",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [
              ".notdef", "uni1000", "uni1001", "uni1021",
              "uni1023", "uni1025", "uni1027", "uni1029",
              "uni102B", "uni102C", "uni102D", "uni102E",
              "uni102F", "uni1030", "uni1031", "uni1032",
              "uni1036", "uni1037", "uni1038", "uni1039",
              "uni103A", "uni103B", "uni103C", "uni103D",
              "uni103E", "uni103F", "uni1040", "uni104A",
              "uni104B", "uni104E", "uni104F"]
          and cmap_by_format(font).get(4) == {
              0x1000: "uni1000", 0x1001: "uni1001",
              0x1021: "uni1021", 0x1023: "uni1023",
              0x1025: "uni1025", 0x1027: "uni1027",
              0x1029: "uni1029", 0x102B: "uni102B",
              0x102C: "uni102C", 0x102D: "uni102D",
              0x102E: "uni102E", 0x102F: "uni102F",
              0x1030: "uni1030", 0x1031: "uni1031",
              0x1032: "uni1032", 0x1036: "uni1036",
              0x1037: "uni1037", 0x1038: "uni1038",
              0x1039: "uni1039", 0x103A: "uni103A",
              0x103B: "uni103B", 0x103C: "uni103C",
              0x103D: "uni103D", 0x103E: "uni103E",
              0x103F: "uni103F", 0x1040: "uni1040",
              0x104A: "uni104A", 0x104B: "uni104B",
              0x104E: "uni104E", 0x104F: "uni104F"},
          f"rc={rc}")
    sequences = ["ကာ", "ကိ", "ကီ", "ကု", "ကေ", "ကဲ", "ကံ",
                 "က့", "ကား", "က်", "ကျ", "ကြ", "ကွ",
                 "ကှ", "ကြွ", "ကြှ", "ကျာ", "ကြာ", "ကော",
                 "ကော်", "င်္က", "င်္", "က္က", "က္", "မ္မ",
                 "က‍ိ", "ကျော်", "ဿာ"]
    rc, out, font = run_variant(
        named_src(sequences),
        named_outline(outline, sequences))
    check("sequence names bind nothing",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [
              ".notdef", "_1000_102C", "_1000_102D",
              "_1000_102E", "_1000_102F", "_1000_1031",
              "_1000_1032", "_1000_1036", "_1000_1037",
              "_1000_102C_1038", "_1000_103A", "_1000_103B",
              "_1000_103C", "_1000_103D", "_1000_103E",
              "_1000_103C_103D", "_1000_103C_103E",
              "_1000_103B_102C", "_1000_103C_102C",
              "_1000_1031_102C", "_1000_1031_102C_103A",
              "_1004_103A_1039_1000", "_1004_103A_1039",
              "_1000_1039_1000", "_1000_1039",
              "_1019_1039_1019", "_1000_200D_102D",
              "_1000_103B_1031_102C_103A", "_103F_102C"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    for label, names, order, cmap in (
            ("ကာ dead next to က and ာ, parts bind",
             ["ကာ", "က", "ာ"],
             [".notdef", "_1000_102C", "uni1000", "uni102C"],
             {0x1000: "uni1000", 0x102C: "uni102C"}),
            ("ကိ dead next to က and ိ, parts bind",
             ["ကိ", "က", "ိ"],
             [".notdef", "_1000_102D", "uni1000", "uni102D"],
             {0x1000: "uni1000", 0x102D: "uni102D"}),
            ("ကေ dead next to က and ေ, parts bind",
             ["ကေ", "က", "ေ"],
             [".notdef", "_1000_1031", "uni1000", "uni1031"],
             {0x1000: "uni1000", 0x1031: "uni1031"}),
            ("ကျ dead next to က and ျ, parts bind",
             ["ကျ", "က", "ျ"],
             [".notdef", "_1000_103B", "uni1000", "uni103B"],
             {0x1000: "uni1000", 0x103B: "uni103B"}),
            ("ကြွ dead next to က/ြ/ွ, parts bind",
             ["ကြွ", "က", "ြ", "ွ"],
             [".notdef", "_1000_103C_103D", "uni1000",
              "uni103C", "uni103D"],
             {0x1000: "uni1000", 0x103C: "uni103C",
              0x103D: "uni103D"}),
            ("က် dead next to က and ်, parts bind",
             ["က်", "က", "်"],
             [".notdef", "_1000_103A", "uni1000", "uni103A"],
             {0x1000: "uni1000", 0x103A: "uni103A"}),
            ("က္က dead next to က and ္, parts bind",
             ["က္က", "က", "္"],
             [".notdef", "_1000_1039_1000", "uni1000",
              "uni1039"],
             {0x1000: "uni1000", 0x1039: "uni1039"}),
            ("င်္က dead next to င/်/္/က, parts bind",
             ["င်္က", "င", "်", "္", "က"],
             [".notdef", "_1004_103A_1039_1000", "uni1004",
              "uni103A", "uni1039", "uni1000"],
             {0x1000: "uni1000", 0x1004: "uni1004",
              0x1039: "uni1039", 0x103A: "uni103A"}),
            ("က့ dead next to က and ့, parts bind",
             ["က့", "က", "့"],
             [".notdef", "_1000_1037", "uni1000", "uni1037"],
             {0x1000: "uni1000", 0x1037: "uni1037"}),
            ("ကံ dead next to က and ံ, parts bind",
             ["ကံ", "က", "ံ"],
             [".notdef", "_1000_1036", "uni1000", "uni1036"],
             {0x1000: "uni1000", 0x1036: "uni1036"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")

    # Whole block binds literally (160 in three runs; the
    # Myanmar block U+1000..U+109F has no unassigned gap).
    for label, cps, first, last in (
            ("U+1000..103F (64) bind",
             list(range(0x1000, 0x1040)),
             (0x1000, "uni1000"), (0x103F, "uni103F")),
            ("U+1040..107F (64) bind",
             list(range(0x1040, 0x1080)),
             (0x1040, "uni1040"), (0x107F, "uni107F")),
            ("U+1080..109F (32) bind",
             list(range(0x1080, 0x10A0)),
             (0x1080, "uni1080"), (0x109F, "uni109F"))):
        names = [chr(cp) for cp in cps]
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        cmap = cmap_by_format(font).get(4, {}) if font else {}
        check(label,
              rc == 0 and len(cmap) == len(names)
              and cmap.get(first[0]) == first[1]
              and cmap.get(last[0]) == last[1],
              f"rc={rc} cmap={len(cmap)}")
    # No automatic advance, combining forms included.
    auto = ["က", "ိ", "ု", "့", "ာ", "ေ", "္", "်", "ျ", "၀"]
    rect = {"contours": [[
        {"x": 150, "y": 0, "onCurve": True},
        {"x": 950, "y": 0, "onCurve": True},
        {"x": 950, "y": 700, "onCurve": True},
        {"x": 150, "y": 700, "onCurve": True}]]}
    rc, out, font = run_variant(
        named_src(auto),
        {"unitsPerEm": 2048,
         "glyphs": {n: copy.deepcopy(rect) for n in auto}})
    check("advance is not automatic (1100, combining too)",
          rc == 0 and "warning" not in out.lower()
          and [font["hmtx"][g] for g in
               ("uni1000", "uni102D", "uni102F", "uni1037",
                "uni102C", "uni1031", "uni1039", "uni103A",
                "uni103B", "uni1040")]
          == [(1100, 150)] * 10,
          f"rc={rc}")
    # ZWSP/ZWNJ/ZWJ: literal only.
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
            ("က alone", ["က"], (0, 0, 0, 0), (0, 0)),
            ("vowel sign i alone", ["ိ"],
             (0, 0, 0, 0), (0, 0)),
            ("virama alone", ["္"], (0, 0, 0, 0), (0, 0)),
            ("section ။ alone", ["။"], (0, 0, 0, 0), (0, 0)),
            ("digit zero alone", ["၀"], (0, 0, 0, 0), (0, 0)),
            ("shan exclamation alone", ["႟"],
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

    for glyph in ("က", "ခ", "င", "စ", "န", "မ"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "Baseline"), outline)
        check(f"{glyph} Baseline accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        insert_selector("ဂ", "Baseline"), outline)
    check("ဂ Baseline -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        insert_selector("က", "CapHeight"), outline)
    check("က CapHeight accepted, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("ခ", "ဂ", "င", "စ", "န", "မ"):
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
    for glyph in ("န", "မ"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    for glyph in ("က", "ခ", "ဂ"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle -> TH068",
              rc == 1 and "TH068" in out, f"rc={rc}")
    for glyph in ("င", "စ"):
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

    for glyph in ("က", "ခ", "င", "စ", "န", "မ"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "Baseline", "Bottom"),
            outline)
        check(f"{glyph} Baseline replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        replace_selector("ဂ", "Baseline", "Bottom"), outline)
    check("ဂ Baseline replacing Extremes.Bottom -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        replace_selector("က", "CapHeight", "Top"), outline)
    check("က CapHeight replaces Extremes.Top, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("န", "မ"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "HorizontalBar.Middle",
                             "Bottom"),
            outline)
        check(f"{glyph} HorizontalBar replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    for glyph, diag in (("က", "TH068"), ("ခ", "TH068"),
                        ("ဂ", "TH068"), ("င", "TH004"),
                        ("စ", "TH004")):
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
        check(f"{doc} mentions myanmar example",
              "myanmar-letters.tsharp" in text
              and "outline-myanmar.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
