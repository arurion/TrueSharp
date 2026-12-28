#!/usr/bin/env python3
"""compiler162 system C: malayalam-letters example.

Pins the measured behaviour documented for
examples/malayalam-letters.tsharp (literal ക / ഖ / ഗ / ങ /
ച / ന / മ, ka / kha / ga / nga / ca / na / ma): the
example compiles warning-free and reads back with the
documented glyph order (uniXXXX post names), bboxes,
instruction lengths, hmtx, vertical metrics and no
GSUB/GPOS/GDEF/COLR/CPAL table; cmap Format 4 and 12
both bind the 8 documented codepoints; chandrakkala
(virama) conjuncts, chillu formation from consonant +
virama + ZWJ, dot-reph handling, preposed-vowel
reordering and vowel-sign placement are not made (no
GSUB/GPOS/GDEF), the independent-vowel / vowel-sign /
anusvara / visarga / candrabindu / virama / dot-reph /
atomic chillu / digit-zero / date-mark / fraction-half
/ para forms bind separately, sequence names (vowel
signs, anusvara, visarga, conjuncts, chillu sequences
with ZWJ, dot reph + ka) are dead while the parts (and
the atomic chillu) bind separately; no letter/script
name, bare transliteration, vowel/mark/chillu name,
digit/fraction/currency name or uni/u name binds, but
a / e / i / o / u bind ASCII (coexisting next to the
literal independent vowels), zero..nine bind
U+0030..U+0039, period / comma / hyphen / asterisk /
bar / slash / brackets / parens / backslash / ellipsis
/ colon bind their ASCII / U+2026 codepoints (period
coexisting next to literal ൹, zero next to ൦), cent
binds U+00A2 instead of dying (coexisting next to
literal ക, rupee dead next to it) and onequarter /
onehalf / threequarters / oneeighth / fraction bind
U+00BC / U+00BD / U+00BE / U+215B / U+2044, not the
Malayalam fractions (coexisting next to the literal
൳ / ൴ / ൵); uni0D15 declared next to literal ക stops
with TH050 while malayalamka and rupee coexist dead,
suffixed literals bind nothing and ക.alt coexists next
to ക; the same literal twice is TH050; the whole block
U+0D00..U+0D7F (128, unassigned gaps included) binds
literally in two runs, and no advance is automatic
(combining forms and virama included); ZWSP/ZWNJ/ZWJ
bind only as literal characters; OS/2 ulUnicodeRange
0x1 and ulCodePageRange 0 split as ക (and vowel sign
i / virama / date mark / digit zero / anusvara /
chillu n / dot reph) alone 0/0, space alone 0x1/0,
Latin A alone 0x1/0x20000001; omitting metrics() drops
only the asymmetric മ 1200 -> 1170, advance 4096 warns
TH202 and 700 warns TH201 + TH202 but both build;
Baseline is accepted on ക / ഖ / ങ / ച / ന / മ
(replacing Extremes.Bottom, ഖ and ന despite their
280 / -400 parts) but TH004 on ഗ; CapHeight is
accepted only on ക (top 1740 = head.yMax, replacing
Extremes.Top, sCapHeight stays 0) and TH004 on the
rest at top 1580; XHeight / Descender are TH004 on
all seven (Descender including ന at -400);
HorizontalBar.Middle is accepted on ന / മ (replacing
Extremes.Bottom), TH068 on ക / ഖ / ഗ and TH004 on
ങ / ച; VerticalPair.Leftmost is accepted on all
seven and replacing Extremes.Left works on all seven;
and the examples/ file list, setup.py EXAMPLES and
MANIFEST.in examples entries agree mechanically
(checked with no generated file left in examples/).

Counts here are this suite only.  Not a GA/freeze/
completion declaration; beta2 maintenance mode, version
unchanged.  Shaper behaviour (chandrakkala conjuncts,
chillu formation with ZWJ and atomic chillu, dot reph,
preposed-vowel reordering and two-part vowel signs,
vowel-sign placement, anusvara / visarga /
candrabindu, fallback) and rasterizer rendering are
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
EXAMPLE = ROOT / "examples" / "malayalam-letters.tsharp"
OUTLINE = ROOT / "examples" / "outline-malayalam.json"
RESULTS = []
GLYPHS = ["ക", "ഖ", "ഗ", "ങ", "ച", "ന", "മ"]
POST = ["uni0D15", "uni0D16", "uni0D17", "uni0D19",
        "uni0D1A", "uni0D28", "uni0D2E"]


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
    shape = outline["glyphs"]["ഗ"]
    return {"unitsPerEm": 2048,
            "glyphs": {n: copy.deepcopy(shape) for n in names}}



def main():
    src = EXAMPLE.read_text(encoding="utf-8")
    code = src[src.index('metrics("ക")'):]
    outline = json.loads(OUTLINE.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "malayalam.ttf"
        r = run_cli(EXAMPLE, OUTLINE, out)
        check("malayalam example compiles warning-free",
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
    expected_cmap = {0x20: "space", 0x0D15: "uni0D15",
                     0x0D16: "uni0D16", 0x0D17: "uni0D17",
                     0x0D19: "uni0D19", 0x0D1A: "uni0D1A",
                     0x0D28: "uni0D28", 0x0D2E: "uni0D2E"}
    by_fmt = cmap_by_format(font)
    check("Format 4 and 12 both bind the 8 codepoints",
          by_fmt.get(4) == expected_cmap
          and by_fmt.get(12) == expected_cmap,
          f"{by_fmt}")
    check("bboxes",
          [font["bbox"][g] for g in POST] == [
              (200, 0, 1000, 1740), (200, 0, 1000, 1580),
              (200, 380, 1000, 1580), (200, 0, 1000, 1580),
              (200, 0, 1000, 1580), (200, -400, 1000, 1580),
              (200, 0, 970, 1580)],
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
          font["head_bbox"] == (100, -400, 1000, 1740),
          f"{font['head_bbox']}")
    check("hhea ascent/descent/advanceWidthMax",
          font["hhea"] == (1740, -400, 1200), f"{font['hhea']}")
    check("OS/2 typo/win/x-height/cap-height",
          font["os2"] == (1740, -400, 1740, 400, 0, 0),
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
    check("1548 bytes, overall checksum 0xB1B0AFBA",
          font["bytes"] == 1548
          and font["checksum"] == 0xB1B0AFBA,
          f"{font['checksum']:#010x} bytes={font['bytes']}")

    # Omitting metrics(): only asymmetric മ drops.
    no_metrics = re.sub(r'metrics\("[^"]+"\) \{[^}]*\}\n',
                        "", code)
    rc, out, font = run_variant(no_metrics, outline)
    check("no metrics: മ 1200->1170, rest reproduced",
          rc == 0 and "warning" not in out.lower()
          and font["hmtx"]["uni0D2E"] == (1170, 200)
          and font["hmtx"]["uni0D15"] == (1200, 200)
          and font["hmtx"]["uni0D28"] == (1200, 200)
          and font["hmtx"]["space"] == (512, 0),
          f"rc={rc}")

    for value, codes in (("4096", ("TH202",)),
                         ("700", ("TH201", "TH202"))):
        old = 'metrics("മ") {\n  advance = 1200'
        assert code.count(old) == 1
        variant = code.replace(
            old, f'metrics("മ") {{\n  advance = {value}', 1)
        rc, out, font = run_variant(variant, outline)
        check(f"മ advance {value} (rsb 230) -> "
              f"{'+'.join(codes)} but builds",
              rc == 0 and all(c in out for c in codes)
              and font["hmtx"]["uni0D2E"] == (int(value), 200),
              f"rc={rc}")

    # No letter/script/transliteration/vowel/mark/digit/
    # currency/uni name binds.  (cent is the exception
    # below: it binds U+00A2.)
    dead_batches = (
        ("letter/script/transliteration names bind nothing",
         ["malayalamka", "malayalamkha", "malayalamga", "malayalamnga",
         "malayalamca", "malayalamna", "malayalamma", "letterka",
         "ka-malayalam", "malayalam-ka", "kamalayalam", "malayalam",
         "malayalee", "malayalamletterka", "MalayalamKa",
         "MALAYALAMKA", "ka", "kha", "ga", "gha", "nga", "ca", "cha",
         "ja", "jha", "nya", "tta", "ttha", "dda", "ddha", "nna", "ta",
         "tha", "da", "dha", "na", "nnna", "pa", "pha", "ba", "bha",
         "ma", "ya", "ra", "rra", "la", "lla", "llla", "va", "sha",
         "ssa", "sa", "ha", "ttta"]),
        ("vowel/mark/chillu names bind nothing",
         ["aasign", "isign", "iisign", "usign", "uusign",
         "vocalicrsign", "esign", "eesign", "aisign", "osign",
         "oosign", "ausign", "aulengthmark", "vowelsignaa",
         "vowelsigni", "vowelsigne", "vowelsigno", "chandrakkala",
         "virama", "signvirama", "anusvara", "visarga", "candrabindu",
         "combininganusvaraabove", "signanusvara", "signvisarga",
         "signcandrabindu", "dotreph", "reph", "letterdotreph",
         "chillu", "chillunn", "chillun", "chillurr", "chillul",
         "chillull", "chilluk", "chillum", "chilluy", "chillulll",
         "letterchillun", "avagraha", "signavagraha",
         "verticalbarvirama", "circularvirama", "para", "signpara",
         "datemark"]),
        ("digit/fraction/currency/uni names bind nothing",
         ["malayalamdigitzero", "digitzero", "malayalamzero",
         "numberten", "numberhundred", "numberthousand",
         "malayalamfractiononehalf", "fractiononehalf",
         "fractiononequarter", "rupee", "rupees", "indianrupee",
         "rupeesymbol", "rs", "cents", "uni0D15", "u0D15", "uni0D16",
         "uni0D4D", "uni0D3E", "uni0D46", "uni0D7B", "uni0D4E",
         "uni0D66", "uni0D79"]),
    )
    for label, names in dead_batches:
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and cmap_by_format(font).get(4) == {}
              and cmap_by_format(font).get(12) == {},
              f"rc={rc}")

    # But singles/digits/punctuation/cent bind elsewhere.
    singles = ["a", "e", "i", "o", "u"]
    rc, out, font = run_variant(
        named_src(singles), named_outline(outline, singles))
    check("a/e/i/o/u bind ASCII, not Malayalam vowels",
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
    check("zero..nine bind U+0030..U+0039, not Malayalam digits",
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
        named_src(["cent"]),
        named_outline(outline, ["cent"]))
    check("cent binds U+00A2, not a Malayalam cent",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "cent"]
          and cmap_by_format(font).get(4) == {0x00A2: "cent"}
          and cmap_by_format(font).get(12) == {0x00A2: "cent"},
          f"rc={rc}")

    fractions = ["onequarter", "onehalf", "threequarters",
                 "oneeighth", "fraction"]
    rc, out, font = run_variant(
        named_src(fractions),
        named_outline(outline, fractions))
    check("onequarter/onehalf/etc bind vulgar fractions, "
          "not Malayalam fractions",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef"] + fractions
          and cmap_by_format(font).get(4) == {
              0x00BC: "onequarter", 0x00BD: "onehalf",
              0x00BE: "threequarters", 0x215B: "oneeighth",
              0x2044: "fraction"}
          and cmap_by_format(font).get(12) == {
              0x00BC: "onequarter", 0x00BD: "onehalf",
              0x00BE: "threequarters", 0x215B: "oneeighth",
              0x2044: "fraction"},
          f"rc={rc}")
    for label, names, order, cmap in (
            ("a coexists next to literal അ (U+0061+U+0D05)",
             ["a", "അ"], [".notdef", "a", "uni0D05"],
             {0x0061: "a", 0x0D05: "uni0D05"}),
            ("e coexists next to literal എ (U+0065+U+0D0E)",
             ["e", "എ"], [".notdef", "e", "uni0D0E"],
             {0x0065: "e", 0x0D0E: "uni0D0E"}),
            ("i coexists next to literal ഇ (U+0069+U+0D07)",
             ["i", "ഇ"], [".notdef", "i", "uni0D07"],
             {0x0069: "i", 0x0D07: "uni0D07"}),
            ("o coexists next to literal ഒ (U+006F+U+0D12)",
             ["o", "ഒ"], [".notdef", "o", "uni0D12"],
             {0x006F: "o", 0x0D12: "uni0D12"}),
            ("u coexists next to literal ഉ (U+0075+U+0D09)",
             ["u", "ഉ"], [".notdef", "u", "uni0D09"],
             {0x0075: "u", 0x0D09: "uni0D09"}),
            ("period coexists next to literal ൹",
             ["period", "൹"],
             [".notdef", "period", "uni0D79"],
             {0x002E: "period", 0x0D79: "uni0D79"}),
            ("zero coexists next to literal ൦",
             ["zero", "൦"], [".notdef", "zero", "uni0D66"],
             {0x0030: "zero", 0x0D66: "uni0D66"}),
            ("cent coexists next to literal ക",
             ["cent", "ക"],
             [".notdef", "cent", "uni0D15"],
             {0x00A2: "cent", 0x0D15: "uni0D15"}),
            ("onequarter coexists next to literal ൳",
             ["onequarter", "൳"],
             [".notdef", "onequarter", "uni0D73"],
             {0x00BC: "onequarter", 0x0D73: "uni0D73"}),
            ("onehalf coexists next to literal ൴",
             ["onehalf", "൴"],
             [".notdef", "onehalf", "uni0D74"],
             {0x00BD: "onehalf", 0x0D74: "uni0D74"}),
            ("threequarters coexists next to literal ൵",
             ["threequarters", "൵"],
             [".notdef", "threequarters", "uni0D75"],
             {0x00BE: "threequarters", 0x0D75: "uni0D75"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")

    rc, out, _ = run_variant(
        named_src(["uni0D15", "ക"]),
        named_outline(outline, ["uni0D15", "ക"]))
    check("uni0D15 + literal ക -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["malayalamka", "ക"]),
        named_outline(outline, ["malayalamka", "ക"]))
    check("malayalamka dead next to literal ക",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "malayalamka",
                                "uni0D15"]
          and cmap_by_format(font).get(4) == {0x0D15: "uni0D15"},
          f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["rupee", "ക"]),
        named_outline(outline, ["rupee", "ക"]))
    check("rupee dead next to literal ക",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "rupee", "uni0D15"]
          and cmap_by_format(font).get(4) == {0x0D15: "uni0D15"},
          f"rc={rc}")
    suffixed = ["ക.alt", "ക.mark", "ക.half", "ക.blws",
                "ക.abvs", "ക.pstf", "ക.pres", "മ.alt"]
    rc, out, font = run_variant(
        named_src(suffixed), named_outline(outline, suffixed))
    check("suffixed literals bind nothing, _0D15.alt posts",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_0D15.alt",
                                "_0D15.mark", "_0D15.half",
                                "_0D15.blws", "_0D15.abvs",
                                "_0D15.pstf", "_0D15.pres",
                                "_0D2E.alt"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["ക.alt", "ക"]),
        named_outline(outline, ["ക.alt", "ക"]))
    check("ക.alt dead next to literal ക",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_0D15.alt",
                                "uni0D15"]
          and cmap_by_format(font).get(4) == {0x0D15: "uni0D15"},
          f"rc={rc}")
    rc, out, _ = run_variant(
        named_src(["ക", "ക"]), named_outline(outline, ["ക"]))
    check("same literal twice -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")

    # Other forms bind separately; sequences dead.
    others = ["ക", "ഖ", "അ", "ആ", "ഇ", "ഉ", "എ", "ഒ", "ാ", "ി", "ീ", "ു",
         "ൂ", "ൃ", "െ", "േ", "ൈ", "ൊ", "ോ", "ൌ", "ൗ", "ം", "ഃ", "ഁ",
         "്", "ൎ", "ൻ", "ർ", "ൽ", "ൾ", "ൿ", "൦", "൹", "൴", "൏"]
    rc, out, font = run_variant(
        named_src(others), named_outline(outline, others))
    check("ക/ഖ/അ/ആ/ഇ/ഉ/എ/ഒ/ാ/ി/ീ/ു/ൂ/ൃ/െ/േ/ൈ/ൊ/ോ/ൌ/ൗ/ം/ഃ/ഁ/്/ൎ/ൻ/ർ/ൽ/ൾ/ൿ/൦/൹/൴/൏ bind separately",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef"] + [
              "uni0D15", "uni0D16", "uni0D05", "uni0D06", "uni0D07",
              "uni0D09", "uni0D0E", "uni0D12", "uni0D3E", "uni0D3F",
              "uni0D40", "uni0D41", "uni0D42", "uni0D43", "uni0D46",
              "uni0D47", "uni0D48", "uni0D4A", "uni0D4B", "uni0D4C",
              "uni0D57", "uni0D02", "uni0D03", "uni0D01", "uni0D4D",
              "uni0D4E", "uni0D7B", "uni0D7C", "uni0D7D", "uni0D7E",
              "uni0D7F", "uni0D66", "uni0D79", "uni0D74", "uni0D4F"]
          and cmap_by_format(font).get(4) == {
              ord(c): f"uni{ord(c):04X}" for c in others},
          f"rc={rc}")
    sequences = ["കാ", "കി", "കീ", "കു", "കൂ", "കൃ", "കെ", "കേ", "കൈ",
         "കൊ", "കോ", "കൌ", "കൗ", "കം", "കഃ", "ക്", "ക്ക", "ക്ഷ", "ങ്ക",
         "മ്പ", "ന്റ", "ന്\u200d", "ര്\u200d", "ല്\u200d", "ള്\u200d",
         "ണ്\u200d", "ക്\u200d", "ര്\u200dക", "ൎക", "ക\u200dി"]
    rc, out, font = run_variant(
        named_src(sequences),
        named_outline(outline, sequences))
    check("sequence names bind nothing",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef"] + [
              "_0D15_0D3E", "_0D15_0D3F", "_0D15_0D40", "_0D15_0D41",
              "_0D15_0D42", "_0D15_0D43", "_0D15_0D46", "_0D15_0D47",
              "_0D15_0D48", "_0D15_0D4A", "_0D15_0D4B", "_0D15_0D4C",
              "_0D15_0D57", "_0D15_0D02", "_0D15_0D03", "_0D15_0D4D",
              "_0D15_0D4D_0D15", "_0D15_0D4D_0D37", "_0D19_0D4D_0D15",
              "_0D2E_0D4D_0D2A", "_0D28_0D4D_0D31", "_0D28_0D4D_200D",
              "_0D30_0D4D_200D", "_0D32_0D4D_200D", "_0D33_0D4D_200D",
              "_0D23_0D4D_200D", "_0D15_0D4D_200D",
              "_0D30_0D4D_200D_0D15", "_0D4E_0D15", "_0D15_200D_0D3F"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    for label, names, order, cmap in (
            ("കാ dead next to ക and ാ, parts bind",
             ["കാ", "ക", "ാ"],
             [".notdef", "_0D15_0D3E", "uni0D15", "uni0D3E"],
             {0x0d15: "uni0D15", 0x0d3e: "uni0D3E"}),
            ("കി dead next to ക and ി, parts bind",
             ["കി", "ക", "ി"],
             [".notdef", "_0D15_0D3F", "uni0D15", "uni0D3F"],
             {0x0d15: "uni0D15", 0x0d3f: "uni0D3F"}),
            ("കെ dead next to ക and െ, parts bind",
             ["കെ", "ക", "െ"],
             [".notdef", "_0D15_0D46", "uni0D15", "uni0D46"],
             {0x0d15: "uni0D15", 0x0d46: "uni0D46"}),
            ("കൊ dead next to ക and ൊ, parts bind",
             ["കൊ", "ക", "ൊ"],
             [".notdef", "_0D15_0D4A", "uni0D15", "uni0D4A"],
             {0x0d15: "uni0D15", 0x0d4a: "uni0D4A"}),
            ("ക് dead next to ക and ്, parts bind",
             ["ക്", "ക", "്"],
             [".notdef", "_0D15_0D4D", "uni0D15", "uni0D4D"],
             {0x0d15: "uni0D15", 0x0d4d: "uni0D4D"}),
            ("ക്ക dead next to ക and ്, parts bind",
             ["ക്ക", "ക", "്"],
             [".notdef", "_0D15_0D4D_0D15", "uni0D15", "uni0D4D"],
             {0x0d15: "uni0D15", 0x0d4d: "uni0D4D"}),
            ("ക്ഷ dead next to ക/്/ഷ, parts bind",
             ["ക്ഷ", "ക", "്", "ഷ"],
             [".notdef", "_0D15_0D4D_0D37", "uni0D15", "uni0D4D", "uni0D37"],
             {0x0d15: "uni0D15", 0x0d4d: "uni0D4D", 0x0d37: "uni0D37"}),
            ("ന്\\u200d dead next to atomic chillu ൻ, chillu binds",
             ["ന്\u200d", "ൻ"],
             [".notdef", "_0D28_0D4D_200D", "uni0D7B"],
             {0x0d7b: "uni0D7B"}),
            ("ൎക dead next to ൎ and ക, parts bind",
             ["ൎക", "ൎ", "ക"],
             [".notdef", "_0D4E_0D15", "uni0D4E", "uni0D15"],
             {0x0d15: "uni0D15", 0x0d4e: "uni0D4E"}),
            ("കം dead next to ക and ം, parts bind",
             ["കം", "ക", "ം"],
             [".notdef", "_0D15_0D02", "uni0D15", "uni0D02"],
             {0x0d02: "uni0D02", 0x0d15: "uni0D15"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")

    # Whole block binds literally (128 in two runs;
    # unassigned gaps in U+0D00..U+0D7F bind too).
    for label, cps, first, last in (
            ("U+0D00..0D3F (64) bind",
             list(range(0x0D00, 0x0D40)),
             (0x0D00, "uni0D00"), (0x0D3F, "uni0D3F")),
            ("U+0D40..0D7F (64) bind",
             list(range(0x0D40, 0x0D80)),
             (0x0D40, "uni0D40"), (0x0D7F, "uni0D7F"))):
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
    auto = ["ക", "ി", "ു", "ാ", "െ", "്", "ം", "൦", "൹", "ൻ"]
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
               ("uni0D15", "uni0D3F", "uni0D41", "uni0D3E",
                "uni0D46", "uni0D4D", "uni0D02", "uni0D66",
                "uni0D79", "uni0D7B")]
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
            ("ക alone", ["ക"], (0, 0, 0, 0), (0, 0)),
            ("vowel sign i alone", ["ി"], (0, 0, 0, 0), (0, 0)),
            ("virama alone", ["്"], (0, 0, 0, 0), (0, 0)),
            ("date mark alone", ["൹"], (0, 0, 0, 0), (0, 0)),
            ("digit zero alone", ["൦"], (0, 0, 0, 0), (0, 0)),
            ("anusvara alone", ["ം"], (0, 0, 0, 0), (0, 0)),
            ("chillu n alone", ["ൻ"], (0, 0, 0, 0), (0, 0)),
            ("dot reph alone", ["ൎ"], (0, 0, 0, 0), (0, 0)),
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

    for glyph in ("ക", "ഖ", "ങ", "ച", "ന", "മ"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "Baseline"), outline)
        check(f"{glyph} Baseline accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        insert_selector("ഗ", "Baseline"), outline)
    check("ഗ Baseline -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        insert_selector("ക", "CapHeight"), outline)
    check("ക CapHeight accepted, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("ഖ", "ഗ", "ങ", "ച", "ന", "മ"):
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
    for glyph in ("ന", "മ"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    for glyph in ("ക", "ഖ", "ഗ"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle -> TH068",
              rc == 1 and "TH068" in out, f"rc={rc}")
    for glyph in ("ങ", "ച"):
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

    for glyph in ("ക", "ഖ", "ങ", "ച", "ന", "മ"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "Baseline", "Bottom"),
            outline)
        check(f"{glyph} Baseline replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        replace_selector("ഗ", "Baseline", "Bottom"), outline)
    check("ഗ Baseline replacing Extremes.Bottom -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        replace_selector("ക", "CapHeight", "Top"), outline)
    check("ക CapHeight replaces Extremes.Top, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("ന", "മ"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "HorizontalBar.Middle",
                             "Bottom"),
            outline)
        check(f"{glyph} HorizontalBar replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    for glyph, diag in (("ക", "TH068"), ("ഖ", "TH068"),
                        ("ഗ", "TH068"), ("ങ", "TH004"),
                        ("ച", "TH004")):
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
        check(f"{doc} mentions malayalam example",
              "malayalam-letters.tsharp" in text
              and "outline-malayalam.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
