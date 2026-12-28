#!/usr/bin/env python3
"""compiler157 system C: tibetan-letters example.

Pins the measured behaviour documented for
examples/tibetan-letters.tsharp (literal ཀ / ཁ / ག /
གྷ / ང / ཅ / ཆ, ka / kha / ga / gha / nga / ca / cha):
the example compiles warning-free and reads back with
the documented glyph order (uniXXXX post names), bboxes,
instruction lengths, hmtx, vertical metrics and no
GSUB/GPOS/GDEF/COLR/CPAL table; cmap Format 4 and 12
both bind the 8 documented codepoints; stacking and
vowel-sign placement are not made (no GSUB/GPOS/GDEF),
the subjoined / vowel-sign / halanta / tsheg / shad /
om / digit-zero / rjes / letter-a forms bind separately,
sequence names (stack, vowel signs, halanta, om
sequence, tsheg, ZWJ, prefix and fixed-form stacks) are
dead while the parts bind separately; no letter/script
name, bare transliteration, subjoined/vowel name, digit/
punctuation name or uni/u name binds, but a / e / i / o /
u bind ASCII (a coexisting next to literal ཨ),
zero..nine bind U+0030..U+0039 and period / comma /
hyphen / asterisk / bar / slash / brackets / parens /
backslash bind their ASCII codepoints (period / bar /
asterisk / zero coexisting next to literal ་ / ། /
ༀ / ༠); uni0F40 declared next to literal ཀ stops
with TH050 while tibetanka coexists dead and suffixed
literals bind nothing; the same literal twice is TH050;
the rest of the block (211 assigned in six runs) binds
literally, the unassigned gaps U+0F48 / U+0F6D /
U+0F98 / U+0FBD / U+0FCD / U+0FDB bind too, and no
advance is automatic (combining forms included); OS/2
ulUnicodeRange 0x1 and ulCodePageRange 0 split as ཀ
(and subjoined ka / vowel sign i / tsheg / shad / om)
alone 0/0, space alone 0x1/0, Latin A alone
0x1/0x20000001; omitting metrics() drops only the
asymmetric ཆ 1200 -> 1150, advance 4096 warns TH202
and 700 warns TH201 + TH202 but both build; Baseline
is accepted on ཀ / ཁ / གྷ / ང / ཅ / ཆ (replacing
Extremes.Bottom, ཁ and ཅ despite their 280 / -480
parts) but TH004 on ག; CapHeight is accepted only on
ཀ (top 1700 = head.yMax, replacing Extremes.Top,
sCapHeight stays 0) and TH004 on the rest at top 1550;
XHeight / Descender are TH004 on all seven (Descender
including ཅ at -480); HorizontalBar.Middle is accepted
on ཁ / ཅ / ཆ (replacing Extremes.Bottom), TH068 on
ཀ / ག and TH004 on གྷ / ང; VerticalPair.Leftmost is
accepted on all seven and replacing Extremes.Left works
on all seven; and the examples/ file list, setup.py
EXAMPLES and MANIFEST.in examples entries agree
mechanically (checked with no generated file left in
examples/).

Counts here are this suite only.  Not a GA/freeze/
completion declaration; beta2 maintenance mode, version
unchanged.  Shaper behaviour (subjoined stacking,
vowel-sign placement, conjunct formation, halanta,
tsheg syllable breaking, fallback) and rasterizer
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
EXAMPLE = ROOT / "examples" / "tibetan-letters.tsharp"
OUTLINE = ROOT / "examples" / "outline-tibetan.json"
RESULTS = []
GLYPHS = ["ཀ", "ཁ", "ག", "གྷ", "ང", "ཅ", "ཆ"]
POST = ["uni0F40", "uni0F41", "uni0F42", "uni0F43",
        "uni0F44", "uni0F45", "uni0F46"]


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
    shape = outline["glyphs"]["ག"]
    return {"unitsPerEm": 2048,
            "glyphs": {n: copy.deepcopy(shape) for n in names}}



def main():
    src = EXAMPLE.read_text(encoding="utf-8")
    code = src[src.index('metrics("ཀ")'):]
    outline = json.loads(OUTLINE.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "tibetan.ttf"
        r = run_cli(EXAMPLE, OUTLINE, out)
        check("tibetan example compiles warning-free",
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
    expected_cmap = {0x20: "space", 0x0F40: "uni0F40",
                     0x0F41: "uni0F41", 0x0F42: "uni0F42",
                     0x0F43: "uni0F43", 0x0F44: "uni0F44",
                     0x0F45: "uni0F45", 0x0F46: "uni0F46"}
    by_fmt = cmap_by_format(font)
    check("Format 4 and 12 both bind the 8 codepoints",
          by_fmt.get(4) == expected_cmap
          and by_fmt.get(12) == expected_cmap,
          f"{by_fmt}")
    check("bboxes",
          [font["bbox"][g] for g in POST] == [
              (200, 0, 1000, 1700), (200, 0, 1000, 1550),
              (200, 350, 1000, 1550), (200, 0, 1000, 1550),
              (200, 0, 1000, 1550), (200, -480, 1000, 1550),
              (200, 0, 950, 1550)],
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
          font["head_bbox"] == (100, -480, 1000, 1700),
          f"{font['head_bbox']}")
    check("hhea ascent/descent/advanceWidthMax",
          font["hhea"] == (1700, -480, 1200), f"{font['hhea']}")
    check("OS/2 typo/win/x-height/cap-height",
          font["os2"] == (1700, -480, 1700, 480, 0, 0),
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
    check("1492 bytes, overall checksum 0xB1B0AFBA",
          font["bytes"] == 1492
          and font["checksum"] == 0xB1B0AFBA,
          f"{font['checksum']:#010x} bytes={font['bytes']}")

    # Omitting metrics(): only asymmetric ཆ drops.
    no_metrics = re.sub(r'metrics\("[^"]+"\) \{[^}]*\}\n',
                        "", code)
    rc, out, font = run_variant(no_metrics, outline)
    check("no metrics: ཆ 1200->1150, rest reproduced",
          rc == 0 and "warning" not in out.lower()
          and font["hmtx"]["uni0F46"] == (1150, 200)
          and font["hmtx"]["uni0F40"] == (1200, 200)
          and font["hmtx"]["uni0F45"] == (1200, 200)
          and font["hmtx"]["space"] == (512, 0),
          f"rc={rc}")

    for value, codes in (("4096", ("TH202",)),
                         ("700", ("TH201", "TH202"))):
        old = 'metrics("ཆ") {\n  advance = 1200'
        assert code.count(old) == 1
        variant = code.replace(
            old, f'metrics("ཆ") {{\n  advance = {value}', 1)
        rc, out, font = run_variant(variant, outline)
        check(f"ཆ advance {value} (rsb 250) -> "
              f"{'+'.join(codes)} but builds",
              rc == 0 and all(c in out for c in codes)
              and font["hmtx"]["uni0F46"] == (int(value), 200),
              f"rc={rc}")

    # No letter/script/transliteration/subjoined/vowel/
    # digit/punctuation/uni name binds.
    dead_batches = (
        ("letter/script/transliteration names bind nothing",
         ["tibetanka", "tibetankha", "tibetanga",
          "tibetangha", "tibetannga", "tibetanca",
          "tibetancha", "letterka", "ka-tibetan",
          "tibetan-ka", "katibetan", "tibetan", "tibet",
          "TibetanKa", "TIBETANKA", "ka", "kha", "ga",
          "gha", "nga", "ca", "cha", "ja", "nya", "tta",
          "ttha", "dda", "ddha", "nna", "ta", "tha", "da",
          "dha", "na", "pa", "pha", "ba", "bha", "ma",
          "tsa", "tsha", "dza", "dzha", "wa", "zha", "za",
          "ya", "ra", "la", "sha", "ssa", "sa", "ha",
          "kssa", "kka", "rra"]),
        ("subjoined/vowel/sign names bind nothing",
         ["subjoinedka", "subjoinedkha", "kasubjoined",
          "ka.sub", "ka.subjoined", "ka.stack", "stackedka",
          "fixedformwa", "vowelsignaa", "vowelsigni",
          "vowelsignu", "vowelsigne", "vowelsigno",
          "aasign", "isign", "usign", "esign", "osign",
          "aa-matra", "i-matra", "matra", "halanta",
          "virama", "tsheg", "intersyllabictsheg", "shad",
          "nyisshad", "om", "aum", "anusvara", "rjes",
          "candrabindu", "visarga", "nukta", "danda",
          "paluta", "lce", "mchu"]),
        ("digit/punctuation/uni names bind nothing",
         ["tibetandigitzero", "tibetanzero",
          "tibetandigitone", "digitzero", "halfone",
          "tibetanhalfone", "fullstop", "verticalbar",
          "uni0F40", "u0F40", "uni0F41", "uni0F90",
          "uni0F72", "uni0F0B", "uni0F84", "uni00F3"]),
    )
    for label, names in dead_batches:
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and cmap_by_format(font).get(4) == {}
              and cmap_by_format(font).get(12) == {},
              f"rc={rc}")

    # But singles/digits/punctuation bind elsewhere.
    singles = ["a", "e", "i", "o", "u"]
    rc, out, font = run_variant(
        named_src(singles), named_outline(outline, singles))
    check("a/e/i/o/u bind ASCII, not Tibetan vowel signs",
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
    check("zero..nine bind U+0030..U+0039, not Tibetan",
          rc == 0 and "warning" not in out.lower()
          and cmap_by_format(font).get(4) == {
              0x30 + i: name for i, name in enumerate(digits)},
          f"rc={rc}")
    punct = ["period", "comma", "hyphen", "asterisk", "bar",
             "slash", "bracketleft", "bracketright",
             "parenleft", "parenright", "backslash"]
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
              0x005C: "backslash"},
          f"rc={rc}")
    for label, names, order, cmap in (
            ("a coexists next to literal ཨ (U+0061+U+0F68)",
             ["a", "ཨ"], [".notdef", "a", "uni0F68"],
             {0x0061: "a", 0x0F68: "uni0F68"}),
            ("period coexists next to literal ་",
             ["period", "་"],
             [".notdef", "period", "uni0F0B"],
             {0x002E: "period", 0x0F0B: "uni0F0B"}),
            ("bar coexists next to literal །",
             ["bar", "།"], [".notdef", "bar", "uni0F0D"],
             {0x007C: "bar", 0x0F0D: "uni0F0D"}),
            ("asterisk coexists next to literal ༀ",
             ["asterisk", "ༀ"],
             [".notdef", "asterisk", "uni0F00"],
             {0x002A: "asterisk", 0x0F00: "uni0F00"}),
            ("zero coexists next to literal ༠",
             ["zero", "༠"], [".notdef", "zero", "uni0F20"],
             {0x0030: "zero", 0x0F20: "uni0F20"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")

    rc, out, _ = run_variant(
        named_src(["uni0F40", "ཀ"]),
        named_outline(outline, ["uni0F40", "ཀ"]))
    check("uni0F40 + literal ཀ -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["tibetanka", "ཀ"]),
        named_outline(outline, ["tibetanka", "ཀ"]))
    check("tibetanka dead next to literal ཀ",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "tibetanka",
                                "uni0F40"]
          and cmap_by_format(font).get(4) == {0x0F40: "uni0F40"},
          f"rc={rc}")
    suffixed = ["ཀ.alt", "ཀ.sub", "ཀ.subjoined",
                "ཀ.stack", "ཀ.init", "ཀ.medi", "ཀ.fina",
                "ཀ.vert"]
    rc, out, font = run_variant(
        named_src(suffixed), named_outline(outline, suffixed))
    check("suffixed literals bind nothing, _0F40.alt posts",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_0F40.alt",
                                "_0F40.sub", "_0F40.subjoined",
                                "_0F40.stack", "_0F40.init",
                                "_0F40.medi", "_0F40.fina",
                                "_0F40.vert"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    rc, out, _ = run_variant(
        named_src(["ཀ", "ཀ"]), named_outline(outline, ["ཀ"]))
    check("same literal twice -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")

    # Other forms bind separately; sequences dead.
    others = ["ཀ", "ཁ", "ྐ", "ྑ", "ྒ", "ཱ", "ི",
              "ུ", "ེ", "ོ", "྄", "་", "།", "ༀ",
              "༠", "ཾ", "ཨ"]
    rc, out, font = run_variant(
        named_src(others), named_outline(outline, others))
    check("ཀ/ཁ/ྐ/ྑ/ྒ/ཱ/ི/ུ/ེ/ོ/྄/་/།/ༀ/༠/ཾ/ཨ bind separately",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [
              ".notdef", "uni0F40", "uni0F41", "uni0F90",
              "uni0F91", "uni0F92", "uni0F71", "uni0F72",
              "uni0F74", "uni0F7A", "uni0F7C", "uni0F84",
              "uni0F0B", "uni0F0D", "uni0F00", "uni0F20",
              "uni0F7E", "uni0F68"]
          and cmap_by_format(font).get(4) == {
              0x0F40: "uni0F40", 0x0F41: "uni0F41",
              0x0F90: "uni0F90", 0x0F91: "uni0F91",
              0x0F92: "uni0F92", 0x0F71: "uni0F71",
              0x0F72: "uni0F72", 0x0F74: "uni0F74",
              0x0F7A: "uni0F7A", 0x0F7C: "uni0F7C",
              0x0F84: "uni0F84", 0x0F0B: "uni0F0B",
              0x0F0D: "uni0F0D", 0x0F00: "uni0F00",
              0x0F20: "uni0F20", 0x0F7E: "uni0F7E",
              0x0F68: "uni0F68"},
          f"rc={rc}")
    sequences = ["ཀྐ", "ཀྒ", "ཀི", "ཀུ", "ཀེ", "ཀོ",
                 "ཀ྄", "ཨོཾ", "ཀ་ཀ", "ཀ‍ྐ",
                 "བཀ", "རྒྱ", "ཀྲ", "ཀྱ"]
    rc, out, font = run_variant(
        named_src(sequences),
        named_outline(outline, sequences))
    check("sequence names bind nothing",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [
              ".notdef", "_0F40_0F90", "_0F40_0F92",
              "_0F40_0F72", "_0F40_0F74", "_0F40_0F7A",
              "_0F40_0F7C", "_0F40_0F84", "_0F68_0F7C_0F7E",
              "_0F40_0F0B_0F40", "_0F40_200D_0F90",
              "_0F56_0F40", "_0F62_0F92_0FB1", "_0F40_0FB2",
              "_0F40_0FB1"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    for label, names, order, cmap in (
            ("ཀྐ dead next to ཀ and ྐ, parts bind",
             ["ཀྐ", "ཀ", "ྐ"],
             [".notdef", "_0F40_0F90", "uni0F40", "uni0F90"],
             {0x0F40: "uni0F40", 0x0F90: "uni0F90"}),
            ("ཀི dead next to ཀ and ི, parts bind",
             ["ཀི", "ཀ", "ི"],
             [".notdef", "_0F40_0F72", "uni0F40", "uni0F72"],
             {0x0F40: "uni0F40", 0x0F72: "uni0F72"}),
            ("ཀ྄ dead next to ཀ and ྄, parts bind",
             ["ཀ྄", "ཀ", "྄"],
             [".notdef", "_0F40_0F84", "uni0F40", "uni0F84"],
             {0x0F40: "uni0F40", 0x0F84: "uni0F84"}),
            ("ཀ་ཀ dead next to ཀ and ་, parts bind",
             ["ཀ་ཀ", "ཀ", "་"],
             [".notdef", "_0F40_0F0B_0F40", "uni0F40",
              "uni0F0B"],
             {0x0F40: "uni0F40", 0x0F0B: "uni0F0B"}),
            ("ZWJ sequence dead next to ཀ and ྐ",
             ["ཀ‍ྐ", "ཀ", "ྐ"],
             [".notdef", "_0F40_200D_0F90", "uni0F40",
              "uni0F90"],
             {0x0F40: "uni0F40", 0x0F90: "uni0F90"}),
            ("ཨོཾ dead next to ཨ/ོ/ཾ/ༀ, parts bind",
             ["ཨོཾ", "ཨ", "ོ", "ཾ", "ༀ"],
             [".notdef", "_0F68_0F7C_0F7E", "uni0F68",
              "uni0F7C", "uni0F7E", "uni0F00"],
             {0x0F68: "uni0F68", 0x0F7C: "uni0F7C",
              0x0F7E: "uni0F7E", 0x0F00: "uni0F00"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")

    # Rest of the block binds literally (211 assigned in
    # six runs); unassigned gaps bind too (assignment not
    # checked).
    for label, cps, first, last in (
            ("U+0F00..0F47 (72) bind",
             list(range(0x0F00, 0x0F48)),
             (0x0F00, "uni0F00"), (0x0F47, "uni0F47")),
            ("U+0F49..0F6C (36) bind",
             list(range(0x0F49, 0x0F6D)),
             (0x0F49, "uni0F49"), (0x0F6C, "uni0F6C")),
            ("U+0F71..0F97 (39) bind",
             list(range(0x0F71, 0x0F98)),
             (0x0F71, "uni0F71"), (0x0F97, "uni0F97")),
            ("U+0F99..0FBC (36) bind",
             list(range(0x0F99, 0x0FBD)),
             (0x0F99, "uni0F99"), (0x0FBC, "uni0FBC")),
            ("U+0FBE..0FCC (15) bind",
             list(range(0x0FBE, 0x0FCD)),
             (0x0FBE, "uni0FBE"), (0x0FCC, "uni0FCC")),
            ("U+0FCE..0FDA (13) bind",
             list(range(0x0FCE, 0x0FDB)),
             (0x0FCE, "uni0FCE"), (0x0FDA, "uni0FDA"))):
        names = [chr(cp) for cp in cps]
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        cmap = cmap_by_format(font).get(4, {}) if font else {}
        check(label,
              rc == 0 and len(cmap) == len(names)
              and cmap.get(first[0]) == first[1]
              and cmap.get(last[0]) == last[1],
              f"rc={rc} cmap={len(cmap)}")
    gaps = ["\u0f48", "\u0f6d", "\u0f98", "\u0fbd",
            "\u0fcd", "\u0fdb"]
    rc, out, font = run_variant(
        named_src(gaps), named_outline(outline, gaps))
    check("unassigned U+0F48/6D/98/BD/CD/DB bind too",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "uni0F48",
                                "uni0F6D", "uni0F98",
                                "uni0FBD", "uni0FCD",
                                "uni0FDB"]
          and cmap_by_format(font).get(4) == {
              0x0F48: "uni0F48", 0x0F6D: "uni0F6D",
              0x0F98: "uni0F98", 0x0FBD: "uni0FBD",
              0x0FCD: "uni0FCD", 0x0FDB: "uni0FDB"},
          f"rc={rc}")
    # No automatic advance, combining forms included.
    auto = ["ཀ", "ྐ", "ི", "྄", "་", "༠"]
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
               ("uni0F40", "uni0F90", "uni0F72", "uni0F84",
                "uni0F0B", "uni0F20")]
          == [(1100, 150)] * 6,
          f"rc={rc}")

    # Range bits isolated.
    for label, names, ur, cp in (
            ("ཀ alone", ["ཀ"], (0, 0, 0, 0), (0, 0)),
            ("subjoined ka alone", ["ྐ"],
             (0, 0, 0, 0), (0, 0)),
            ("vowel sign i alone", ["ི"],
             (0, 0, 0, 0), (0, 0)),
            ("tsheg alone", ["་"], (0, 0, 0, 0), (0, 0)),
            ("shad alone", ["།"], (0, 0, 0, 0), (0, 0)),
            ("om alone", ["ༀ"], (0, 0, 0, 0), (0, 0)),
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

    for glyph in ("ཀ", "ཁ", "གྷ", "ང", "ཅ", "ཆ"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "Baseline"), outline)
        check(f"{glyph} Baseline accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        insert_selector("ག", "Baseline"), outline)
    check("ག Baseline -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        insert_selector("ཀ", "CapHeight"), outline)
    check("ཀ CapHeight accepted, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("ཁ", "ག", "གྷ", "ང", "ཅ", "ཆ"):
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
    for glyph in ("ཁ", "ཅ", "ཆ"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    for glyph in ("ཀ", "ག"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle -> TH068",
              rc == 1 and "TH068" in out, f"rc={rc}")
    for glyph in ("གྷ", "ང"):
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

    for glyph in ("ཀ", "ཁ", "གྷ", "ང", "ཅ", "ཆ"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "Baseline", "Bottom"),
            outline)
        check(f"{glyph} Baseline replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        replace_selector("ག", "Baseline", "Bottom"), outline)
    check("ག Baseline replacing Extremes.Bottom -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        replace_selector("ཀ", "CapHeight", "Top"), outline)
    check("ཀ CapHeight replaces Extremes.Top, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("ཁ", "ཅ", "ཆ"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "HorizontalBar.Middle",
                             "Bottom"),
            outline)
        check(f"{glyph} HorizontalBar replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    for glyph, diag in (("ཀ", "TH068"), ("ག", "TH068"),
                        ("གྷ", "TH004"), ("ང", "TH004")):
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
        check(f"{doc} mentions tibetan example",
              "tibetan-letters.tsharp" in text
              and "outline-tibetan.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
