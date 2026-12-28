#!/usr/bin/env python3
"""compiler161 system C: sinhala-letters example.

Pins the measured behaviour documented for
examples/sinhala-letters.tsharp (literal ක / ඛ / ග / ඞ /
ච / න / ම, ka / kha / ga / nga / ca / na / ma): the
example compiles warning-free and reads back with the
documented glyph order (uniXXXX post names), bboxes,
instruction lengths, hmtx, vertical metrics and no
GSUB/GPOS/GDEF/COLR/CPAL table; cmap Format 4 and 12
both bind the 8 documented codepoints; al-lakuna
conjuncts (ZWJ forms included: kssa, rakaransaya,
yansaya, repaya), preposed-vowel reordering and
vowel-sign placement are not made (no GSUB/GPOS/GDEF),
the independent-vowel / vowel-sign / anusvaraya /
visargaya / candrabindu / al-lakuna / lith-digit-zero /
kunddaliya forms bind separately, sequence names
(vowel signs, anusvaraya, visargaya, al-lakuna
conjuncts with and without ZWJ, gayanukitta) are dead
while the parts bind separately; no letter/script
name, bare transliteration, vowel/mark name,
digit/currency name or uni/u name binds, but
a / e / i / o / u bind ASCII (coexisting next to the
literal independent vowels), zero..nine bind
U+0030..U+0039, period / comma / hyphen / asterisk /
bar / slash / brackets / parens / backslash / ellipsis
/ colon bind their ASCII / U+2026 codepoints (period
coexisting next to literal ෴, zero next to ෦) and cent
binds U+00A2 instead of dying (coexisting next to
literal ක, rupee dead next to it); uni0D9A declared
next to literal ක stops with TH050 while sinhalaka and
rupee coexist dead, suffixed literals bind nothing and
ක.alt coexists next to ක; the same literal twice is
TH050; the whole block U+0D80..U+0DFF (128, unassigned
gaps included) binds literally in two runs, and no
advance is automatic (combining forms and al-lakuna
included); ZWSP/ZWNJ/ZWJ bind only as literal
characters; OS/2 ulUnicodeRange 0x1 and
ulCodePageRange 0 split as ක (and vowel sign ketti
is-pilla / al-lakuna / kunddaliya / lith digit zero /
anusvaraya) alone 0/0, space alone 0x1/0, Latin A
alone 0x1/0x20000001; omitting metrics() drops only
the asymmetric ම 1200 -> 1170, advance 4096 warns
TH202 and 700 warns TH201 + TH202 but both build;
Baseline is accepted on ක / ඛ / ඞ / ච / න / ම
(replacing Extremes.Bottom, ඛ and න despite their
280 / -400 parts) but TH004 on ග; CapHeight is
accepted only on ක (top 1740 = head.yMax, replacing
Extremes.Top, sCapHeight stays 0) and TH004 on the
rest at top 1580; XHeight / Descender are TH004 on
all seven (Descender including න at -400);
HorizontalBar.Middle is accepted on න / ම (replacing
Extremes.Bottom), TH068 on ක / ඛ / ග and TH004 on
ඞ / ච; VerticalPair.Leftmost is accepted on all
seven and replacing Extremes.Left works on all seven;
and the examples/ file list, setup.py EXAMPLES and
MANIFEST.in examples entries agree mechanically
(checked with no generated file left in examples/).

Counts here are this suite only.  Not a GA/freeze/
completion declaration; beta2 maintenance mode, version
unchanged.  Shaper behaviour (al-lakuna conjuncts with
and without ZWJ, rakaransaya / yansaya / repaya,
preposed-vowel reordering and two-part vowel signs,
vowel-sign placement, anusvaraya / visargaya /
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
EXAMPLE = ROOT / "examples" / "sinhala-letters.tsharp"
OUTLINE = ROOT / "examples" / "outline-sinhala.json"
RESULTS = []
GLYPHS = ["ක", "ඛ", "ග", "ඞ", "ච", "න", "ම"]
POST = ["uni0D9A", "uni0D9B", "uni0D9C", "uni0D9E",
        "uni0DA0", "uni0DB1", "uni0DB8"]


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
    shape = outline["glyphs"]["ග"]
    return {"unitsPerEm": 2048,
            "glyphs": {n: copy.deepcopy(shape) for n in names}}



def main():
    src = EXAMPLE.read_text(encoding="utf-8")
    code = src[src.index('metrics("ක")'):]
    outline = json.loads(OUTLINE.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "sinhala.ttf"
        r = run_cli(EXAMPLE, OUTLINE, out)
        check("sinhala example compiles warning-free",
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
    expected_cmap = {0x20: "space", 0x0D9A: "uni0D9A",
                     0x0D9B: "uni0D9B", 0x0D9C: "uni0D9C",
                     0x0D9E: "uni0D9E", 0x0DA0: "uni0DA0",
                     0x0DB1: "uni0DB1", 0x0DB8: "uni0DB8"}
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
    check("1568 bytes, overall checksum 0xB1B0AFBA",
          font["bytes"] == 1568
          and font["checksum"] == 0xB1B0AFBA,
          f"{font['checksum']:#010x} bytes={font['bytes']}")

    # Omitting metrics(): only asymmetric ම drops.
    no_metrics = re.sub(r'metrics\("[^"]+"\) \{[^}]*\}\n',
                        "", code)
    rc, out, font = run_variant(no_metrics, outline)
    check("no metrics: ම 1200->1170, rest reproduced",
          rc == 0 and "warning" not in out.lower()
          and font["hmtx"]["uni0DB8"] == (1170, 200)
          and font["hmtx"]["uni0D9A"] == (1200, 200)
          and font["hmtx"]["uni0DB1"] == (1200, 200)
          and font["hmtx"]["space"] == (512, 0),
          f"rc={rc}")

    for value, codes in (("4096", ("TH202",)),
                         ("700", ("TH201", "TH202"))):
        old = 'metrics("ම") {\n  advance = 1200'
        assert code.count(old) == 1
        variant = code.replace(
            old, f'metrics("ම") {{\n  advance = {value}', 1)
        rc, out, font = run_variant(variant, outline)
        check(f"ම advance {value} (rsb 230) -> "
              f"{'+'.join(codes)} but builds",
              rc == 0 and all(c in out for c in codes)
              and font["hmtx"]["uni0DB8"] == (int(value), 200),
              f"rc={rc}")

    # No letter/script/transliteration/vowel/mark/digit/
    # currency/uni name binds.  (cent is the exception
    # below: it binds U+00A2.)
    dead_batches = (
        ("letter/script/transliteration names bind nothing",
         ["sinhalaka", "sinhalakha", "sinhalaga", "sinhalanga",
         "sinhalaca", "sinhalana", "sinhalama", "sinhaleseka",
         "letterka", "ka-sinhala", "sinhala-ka", "kasinhala",
         "sinhala", "sinhalese", "sinhalaletterka", "SinhalaKa",
         "SINHALAKA", "ka", "kha", "ga", "gha", "nga", "ca",
         "cha", "ja", "jha", "nya", "tta", "ttha", "dda",
         "ddha", "nna", "ta", "tha", "da", "dha", "na", "pa",
         "pha", "ba", "bha", "ma", "ya", "ra", "la", "va", "sa",
         "ha", "lla", "fa", "alpapraanakayanna", "kayanna",
         "gayanna", "mayanna", "nayanna", "cayanna", "ayanna",
         "aayanna", "aeyanna", "iyanna", "uyanna", "eyanna",
         "oyanna", "kantajanaasikyaya", "sanyakagayanna",
         "ambabayanna"]),
        ("vowel/mark names bind nothing",
         ["aelapilla", "aedapilla", "ketiaedapilla",
         "digaaedapilla", "ispilla", "ketiispilla",
         "digaispilla", "paapilla", "ketipaapilla",
         "digapaapilla", "kombuva", "digakombuva", "kombudeka",
         "kombuvahaaaelapilla", "gayanukitta",
         "digagayanukitta", "gaettapilla", "digagaettapilla",
         "allakuna", "al-lakuna", "signallakuna", "virama",
         "anusvaraya", "visargaya", "candrabindu",
         "signanusvaraya", "signvisargaya", "signcandrabindu",
         "vowelsignaelapilla", "vowelsignkombuva",
         "vowelsignispilla", "vowelsignpaapilla", "aasign",
         "isign", "usign", "esign", "osign", "anusvara",
         "visarga", "kunddaliya", "punctuationkunddaliya",
         "repaya", "yansaya", "rakaransaya", "bandi",
         "touching", "conjunct", "halant"]),
        ("digit/currency/uni names bind nothing",
         ["sinhaladigitzero", "sinhalalithdigitzero",
         "lithdigitzero", "lithzero", "sinhalazero",
         "digitzero", "rupee", "rupees", "srilankanrupee", "rs",
         "cents", "uni0D9A", "u0D9A", "uni0D9B", "uni0DCA",
         "uni0DCF", "uni0DD9", "uni0DE6", "uni0DF4"]),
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
    check("a/e/i/o/u bind ASCII, not Sinhala vowels",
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
    check("zero..nine bind U+0030..U+0039, not lith digits",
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
    check("cent binds U+00A2, not a Sinhala cent",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "cent"]
          and cmap_by_format(font).get(4) == {0x00A2: "cent"}
          and cmap_by_format(font).get(12) == {0x00A2: "cent"},
          f"rc={rc}")
    for label, names, order, cmap in (
            ("a coexists next to literal අ (U+0061+U+0D85)",
             ["a", "අ"], [".notdef", "a", "uni0D85"],
             {0x0061: "a", 0x0D85: "uni0D85"}),
            ("e coexists next to literal එ (U+0065+U+0D91)",
             ["e", "එ"], [".notdef", "e", "uni0D91"],
             {0x0065: "e", 0x0D91: "uni0D91"}),
            ("i coexists next to literal ඉ (U+0069+U+0D89)",
             ["i", "ඉ"], [".notdef", "i", "uni0D89"],
             {0x0069: "i", 0x0D89: "uni0D89"}),
            ("o coexists next to literal ඔ (U+006F+U+0D94)",
             ["o", "ඔ"], [".notdef", "o", "uni0D94"],
             {0x006F: "o", 0x0D94: "uni0D94"}),
            ("u coexists next to literal උ (U+0075+U+0D8B)",
             ["u", "උ"], [".notdef", "u", "uni0D8B"],
             {0x0075: "u", 0x0D8B: "uni0D8B"}),
            ("period coexists next to literal ෴",
             ["period", "෴"],
             [".notdef", "period", "uni0DF4"],
             {0x002E: "period", 0x0DF4: "uni0DF4"}),
            ("zero coexists next to literal ෦",
             ["zero", "෦"], [".notdef", "zero", "uni0DE6"],
             {0x0030: "zero", 0x0DE6: "uni0DE6"}),
            ("cent coexists next to literal ක",
             ["cent", "ක"],
             [".notdef", "cent", "uni0D9A"],
             {0x00A2: "cent", 0x0D9A: "uni0D9A"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")

    rc, out, _ = run_variant(
        named_src(["uni0D9A", "ක"]),
        named_outline(outline, ["uni0D9A", "ක"]))
    check("uni0D9A + literal ක -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["sinhalaka", "ක"]),
        named_outline(outline, ["sinhalaka", "ක"]))
    check("sinhalaka dead next to literal ක",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "sinhalaka",
                                "uni0D9A"]
          and cmap_by_format(font).get(4) == {0x0D9A: "uni0D9A"},
          f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["rupee", "ක"]),
        named_outline(outline, ["rupee", "ක"]))
    check("rupee dead next to literal ක",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "rupee", "uni0D9A"]
          and cmap_by_format(font).get(4) == {0x0D9A: "uni0D9A"},
          f"rc={rc}")
    suffixed = ["ක.alt", "ක.mark", "ක.half", "ක.blws",
                "ක.abvs", "ක.pstf", "ක.pres", "ම.alt"]
    rc, out, font = run_variant(
        named_src(suffixed), named_outline(outline, suffixed))
    check("suffixed literals bind nothing, _0D9A.alt posts",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_0D9A.alt",
                                "_0D9A.mark", "_0D9A.half",
                                "_0D9A.blws", "_0D9A.abvs",
                                "_0D9A.pstf", "_0D9A.pres",
                                "_0DB8.alt"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["ක.alt", "ක"]),
        named_outline(outline, ["ක.alt", "ක"]))
    check("ක.alt dead next to literal ක",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_0D9A.alt",
                                "uni0D9A"]
          and cmap_by_format(font).get(4) == {0x0D9A: "uni0D9A"},
          f"rc={rc}")
    rc, out, _ = run_variant(
        named_src(["ක", "ක"]), named_outline(outline, ["ක"]))
    check("same literal twice -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")

    # Other forms bind separately; sequences dead.
    others = ["ක", "ඛ", "අ", "ආ", "ඇ", "ඉ", "උ", "එ", "ඔ", "ා", "ැ",
         "ි", "ී", "ු", "ූ", "ෘ", "ෙ", "ේ", "ෛ", "ො", "ෝ", "ෞ",
         "ෟ", "ං", "ඃ", "ඁ", "්", "෦", "෴"]
    rc, out, font = run_variant(
        named_src(others), named_outline(outline, others))
    check("ක/ඛ/අ/ආ/ඇ/ඉ/උ/එ/ඔ/ා/ැ/ි/ී/ු/ූ/ෘ/ෙ/ේ/ෛ/ො/ෝ/ෞ/ෟ/ං/ඃ/ඁ/්/෦/෴ bind separately",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef"] + [
              "uni0D9A", "uni0D9B", "uni0D85", "uni0D86",
              "uni0D87", "uni0D89", "uni0D8B", "uni0D91",
              "uni0D94", "uni0DCF", "uni0DD0", "uni0DD2",
              "uni0DD3", "uni0DD4", "uni0DD6", "uni0DD8",
              "uni0DD9", "uni0DDA", "uni0DDB", "uni0DDC",
              "uni0DDD", "uni0DDE", "uni0DDF", "uni0D82",
              "uni0D83", "uni0D81", "uni0DCA", "uni0DE6",
              "uni0DF4"]
          and cmap_by_format(font).get(4) == {
              ord(c): f"uni{ord(c):04X}" for c in others},
          f"rc={rc}")
    sequences = ["කා", "කි", "කී", "කු", "කූ", "කෙ", "කේ", "කෛ", "කො",
         "කෝ", "කෞ", "කැ", "කෑ", "කෘ", "කං", "කඃ", "ක්", "ක්ක",
         "ක්\u200dක", "ක්\u200dෂ", "ත්\u200dර", "ක්\u200dර",
         "ක්\u200dය", "ර්\u200dක", "ර්\u200dය", "ක\u200dි",
         "කෟ", "කෲ"]
    rc, out, font = run_variant(
        named_src(sequences),
        named_outline(outline, sequences))
    check("sequence names bind nothing",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef"] + [
              "_0D9A_0DCF", "_0D9A_0DD2", "_0D9A_0DD3",
              "_0D9A_0DD4", "_0D9A_0DD6", "_0D9A_0DD9",
              "_0D9A_0DDA", "_0D9A_0DDB", "_0D9A_0DDC",
              "_0D9A_0DDD", "_0D9A_0DDE", "_0D9A_0DD0",
              "_0D9A_0DD1", "_0D9A_0DD8", "_0D9A_0D82",
              "_0D9A_0D83", "_0D9A_0DCA", "_0D9A_0DCA_0D9A",
              "_0D9A_0DCA_200D_0D9A", "_0D9A_0DCA_200D_0DC2",
              "_0DAD_0DCA_200D_0DBB", "_0D9A_0DCA_200D_0DBB",
              "_0D9A_0DCA_200D_0DBA", "_0DBB_0DCA_200D_0D9A",
              "_0DBB_0DCA_200D_0DBA", "_0D9A_200D_0DD2",
              "_0D9A_0DDF", "_0D9A_0DF2"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    for label, names, order, cmap in (
            ("කා dead next to ක and ා, parts bind",
             ["කා", "ක", "ා"],
             [".notdef", "_0D9A_0DCF", "uni0D9A", "uni0DCF"],
             {0x0D9A: "uni0D9A", 0x0DCF: "uni0DCF"}),
            ("කි dead next to ක and ි, parts bind",
             ["කි", "ක", "ි"],
             [".notdef", "_0D9A_0DD2", "uni0D9A", "uni0DD2"],
             {0x0D9A: "uni0D9A", 0x0DD2: "uni0DD2"}),
            ("කෙ dead next to ක and ෙ, parts bind",
             ["කෙ", "ක", "ෙ"],
             [".notdef", "_0D9A_0DD9", "uni0D9A", "uni0DD9"],
             {0x0D9A: "uni0D9A", 0x0DD9: "uni0DD9"}),
            ("කො dead next to ක and ො, parts bind",
             ["කො", "ක", "ො"],
             [".notdef", "_0D9A_0DDC", "uni0D9A", "uni0DDC"],
             {0x0D9A: "uni0D9A", 0x0DDC: "uni0DDC"}),
            ("ක් dead next to ක and ්, parts bind",
             ["ක්", "ක", "්"],
             [".notdef", "_0D9A_0DCA", "uni0D9A", "uni0DCA"],
             {0x0D9A: "uni0D9A", 0x0DCA: "uni0DCA"}),
            ("ක්ක dead next to ක and ්, parts bind",
             ["ක්ක", "ක", "්"],
             [".notdef", "_0D9A_0DCA_0D9A", "uni0D9A",
              "uni0DCA"],
             {0x0D9A: "uni0D9A", 0x0DCA: "uni0DCA"}),
            ("ක්\u200dෂ dead next to ක/්/ෂ, parts bind",
             ["ක්\u200dෂ", "ක", "්", "ෂ"],
             [".notdef", "_0D9A_0DCA_200D_0DC2", "uni0D9A",
              "uni0DCA", "uni0DC2"],
             {0x0D9A: "uni0D9A", 0x0DCA: "uni0DCA",
              0x0DC2: "uni0DC2"}),
            ("ත්\u200dර dead next to ත/්/ර, parts bind",
             ["ත්\u200dර", "ත", "්", "ර"],
             [".notdef", "_0DAD_0DCA_200D_0DBB", "uni0DAD",
              "uni0DCA", "uni0DBB"],
             {0x0DAD: "uni0DAD", 0x0DCA: "uni0DCA",
              0x0DBB: "uni0DBB"}),
            ("ර්\u200dක dead next to ර/්/ක, parts bind",
             ["ර්\u200dක", "ර", "්", "ක"],
             [".notdef", "_0DBB_0DCA_200D_0D9A", "uni0DBB",
              "uni0DCA", "uni0D9A"],
             {0x0D9A: "uni0D9A", 0x0DCA: "uni0DCA",
              0x0DBB: "uni0DBB"}),
            ("කං dead next to ක and ං, parts bind",
             ["කං", "ක", "ං"],
             [".notdef", "_0D9A_0D82", "uni0D9A", "uni0D82"],
             {0x0D82: "uni0D82", 0x0D9A: "uni0D9A"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")

    # Whole block binds literally (128 in two runs;
    # unassigned gaps in U+0D80..U+0DFF bind too).
    for label, cps, first, last in (
            ("U+0D80..0DBF (64) bind",
             list(range(0x0D80, 0x0DC0)),
             (0x0D80, "uni0D80"), (0x0DBF, "uni0DBF")),
            ("U+0DC0..0DFF (64) bind",
             list(range(0x0DC0, 0x0E00)),
             (0x0DC0, "uni0DC0"), (0x0DFF, "uni0DFF"))):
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
    auto = ["ක", "ි", "ු", "ා", "ෙ", "්", "ං", "෦", "෴", "ැ"]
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
               ("uni0D9A", "uni0DD2", "uni0DD4", "uni0DCF",
                "uni0DD9", "uni0DCA", "uni0D82", "uni0DE6",
                "uni0DF4", "uni0DD0")]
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
            ("ක alone", ["ක"], (0, 0, 0, 0), (0, 0)),
            ("vowel sign ketti is-pilla alone", ["ි"],
             (0, 0, 0, 0), (0, 0)),
            ("al-lakuna alone", ["්"], (0, 0, 0, 0), (0, 0)),
            ("kunddaliya alone", ["෴"], (0, 0, 0, 0), (0, 0)),
            ("lith digit zero alone", ["෦"], (0, 0, 0, 0), (0, 0)),
            ("anusvaraya alone", ["ං"], (0, 0, 0, 0), (0, 0)),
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

    for glyph in ("ක", "ඛ", "ඞ", "ච", "න", "ම"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "Baseline"), outline)
        check(f"{glyph} Baseline accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        insert_selector("ග", "Baseline"), outline)
    check("ග Baseline -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        insert_selector("ක", "CapHeight"), outline)
    check("ක CapHeight accepted, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("ඛ", "ග", "ඞ", "ච", "න", "ම"):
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
    for glyph in ("න", "ම"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    for glyph in ("ක", "ඛ", "ග"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle -> TH068",
              rc == 1 and "TH068" in out, f"rc={rc}")
    for glyph in ("ඞ", "ච"):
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

    for glyph in ("ක", "ඛ", "ඞ", "ච", "න", "ම"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "Baseline", "Bottom"),
            outline)
        check(f"{glyph} Baseline replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        replace_selector("ග", "Baseline", "Bottom"), outline)
    check("ග Baseline replacing Extremes.Bottom -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        replace_selector("ක", "CapHeight", "Top"), outline)
    check("ක CapHeight replaces Extremes.Top, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("න", "ම"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "HorizontalBar.Middle",
                             "Bottom"),
            outline)
        check(f"{glyph} HorizontalBar replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    for glyph, diag in (("ක", "TH068"), ("ඛ", "TH068"),
                        ("ග", "TH068"), ("ඞ", "TH004"),
                        ("ච", "TH004")):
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
        check(f"{doc} mentions sinhala example",
              "sinhala-letters.tsharp" in text
              and "outline-sinhala.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
