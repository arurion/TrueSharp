#!/usr/bin/env python3
"""compiler166 system C: gurmukhi-letters example.

Pins the measured behaviour documented for
examples/gurmukhi-letters.tsharp (literal U+0A05 / U+0A06 /
U+0A15 / U+0A30 / U+0A3F / U+0A4D / U+0A71, a / aa / ka /
ra / vowel sign i / virama / addak): the example compiles
warning-free and reads back with the documented glyph order
(uniXXXX post names), bboxes, instruction lengths, hmtx,
vertical metrics and no GSUB/GPOS/GDEF/COLR/CPAL table;
cmap Format 4 and 12 both bind the 8 documented
codepoints; conjuncts, pairin (subjoined) forms, pre-base
vowel-sign (sihari) reordering, addak gemination,
tippi/bindi placement and nukta sequences are
not made (no GSUB/GPOS/GDEF), the other forms bind
separately, sequence names (conjunct, pairin ra/ha, vowel signs,
addak gemination, nukta sequences, tippi/bindi,
ZWJ/ZWNJ, combining acute) are dead
while the parts and the nukta parts bind separately; no
letter/script name, bare transliteration (e/o aside),
vowel-sign name, digit/currency name or uni/u name binds,
but a/e/i/o/u and A/E/I/O/U bind ASCII, zero..nine bind
U+0030..U+0039, period / comma / hyphen / asterisk / bar /
slash / brackets / parens / backslash / ellipsis / colon /
question / exclam / quotedbl / quotesingle / semicolon bind
their ASCII / U+2026 codepoints, and dollar / cent /
sterling / Euro / yen bind U+0024 / U+00A2 / U+00A3 /
U+20AC / U+00A5 (coexisting next to literal Gurmukhi glyphs
where documented); uni0A05 declared next to literal U+0A05
stops with TH050 while gurmukhika and ka coexist dead,
suffixed literals bind nothing and U+0A15.half coexists
next to U+0A15; the same literal twice is TH050; the whole
Gurmukhi block U+0A00..U+0A7F (128, unassigned gaps
included) binds literally in two runs, and no advance is
automatic (vowel sign and virama included, no zero
advance); ZWSP/ZWNJ/ZWJ bind only as literal characters;
OS/2 ulUnicodeRange 0x1 and ulCodePageRange 0 split as
U+0A05 (and U+0A15 / U+0A3F / U+0A4D / U+0A71 / U+0A66 /
U+0A74) alone 0/0, space alone 0x1/0, Latin A / a alone
0x1/0x20000001; omitting metrics() drops only the
asymmetric U+0A71 1200 -> 1170, advance 4096 warns TH202
and 700 warns TH201 + TH202 but both build; Baseline is
accepted on U+0A05 / U+0A06 / U+0A30 / U+0A3F / U+0A4D /
U+0A71 (replacing Extremes.Bottom, U+0A06 and U+0A4D
despite their 280 / -400 parts) but TH004 on U+0A15;
CapHeight is accepted only on U+0A05 (top 1740 =
head.yMax, replacing Extremes.Top, sCapHeight stays 0)
and TH004 on the rest at top 1580; XHeight / Descender
are TH004 on all seven (Descender including U+0A4D at
-400); HorizontalBar.Middle is accepted on U+0A4D /
U+0A71 (replacing Extremes.Bottom), TH068 on U+0A05 /
U+0A06 / U+0A15 and TH004 on U+0A30 / U+0A3F;
VerticalPair.Leftmost is accepted on all seven and
replacing Extremes.Left works on all seven; and the
examples/ file list, setup.py EXAMPLES and MANIFEST.in
examples entries agree mechanically (checked with no
generated file left in examples/).

Counts here are this suite only.  Not a GA/freeze/
completion declaration; beta2 maintenance mode, version
unchanged.  Shaper behaviour (conjunct and pairin
formation, pre-base vowel-sign reordering, addak
gemination, tippi/bindi placement, nukta-sequence
handling, virama + ZWJ /
ZWNJ handling, combining-acute placement, fallback) and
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
EXAMPLE = ROOT / "examples" / "gurmukhi-letters.tsharp"
OUTLINE = ROOT / "examples" / "outline-gurmukhi.json"
RESULTS = []
A = "\u0a05"; AA = "\u0a06"; KA = "\u0a15"; RA = "\u0a30"
ISIGN = "\u0a3f"; VIR = "\u0a4d"; ADDAK = "\u0a71"
GLYPHS = [A, AA, KA, RA, ISIGN, VIR, ADDAK]
POST = ["uni0A05", "uni0A06", "uni0A15", "uni0A30",
        "uni0A3F", "uni0A4D", "uni0A71"]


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
    shape = outline["glyphs"][KA]
    return {"unitsPerEm": 2048,
            "glyphs": {n: copy.deepcopy(shape) for n in names}}


def main():
    src = EXAMPLE.read_text(encoding="utf-8")
    code = src[src.index(f'metrics("{A}")'):]
    outline = json.loads(OUTLINE.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "gurmukhi.ttf"
        r = run_cli(EXAMPLE, OUTLINE, out)
        check("gurmukhi example compiles warning-free",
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
              (200, 0, 1000, 1740), (200, 0, 1000, 1580),
              (200, 380, 1000, 1580), (200, 0, 1000, 1580),
              (200, 0, 1000, 1580), (200, -400, 1000, 1580),
              (200, 0, 970, 1580)],
          f"{font['bbox']}")
    check("instruction lengths 26/26/14/14/26/14/14",
          [font["instr"][g] for g in POST]
          == [26, 26, 14, 14, 26, 14, 14],
          f"{font['instr']}")
    check("hmtx (vowel sign/virama also 1200)",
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
    check("1588 bytes, overall checksum 0xB1B0AFBA",
          font["bytes"] == 1588
          and font["checksum"] == 0xB1B0AFBA,
          f"{font['checksum']:#010x} bytes={font['bytes']}")

    # Omitting metrics(): only asymmetric ADDAK drops.
    no_metrics = re.sub(r'metrics\("[^"]+"\) \{[^}]*\}\n',
                        "", code)
    rc, out, font = run_variant(no_metrics, outline)
    check("no metrics: ADDAK 1200->1170, rest reproduced",
          rc == 0 and "warning" not in out.lower()
          and font["hmtx"]["uni0A71"] == (1170, 200)
          and font["hmtx"]["uni0A05"] == (1200, 200)
          and font["hmtx"]["uni0A4D"] == (1200, 200)
          and font["hmtx"]["space"] == (512, 0),
          f"rc={rc}")

    for value, codes in (("4096", ("TH202",)),
                         ("700", ("TH201", "TH202"))):
        old = f'metrics("{ADDAK}") {{\n  advance = 1200'
        assert code.count(old) == 1
        variant = code.replace(
            old, f'metrics("{ADDAK}") {{\n  advance = {value}', 1)
        rc, out, font = run_variant(variant, outline)
        check(f"ADDAK advance {value} (rsb 230) -> "
              f"{'+'.join(codes)} but builds",
              rc == 0 and all(c in out for c in codes)
              and font["hmtx"]["uni0A71"] == (int(value), 200),
              f"rc={rc}")

    # No letter/script/transliteration/vowel-sign/digit/
    # currency/uni name binds.  (e / o are the exceptions
    # below: they bind U+0065 / U+006F.)
    dead_batches = (
        ("letter/script names bind nothing",
         "gurmukhia gurmukhika gurmukhira gurmukhii "
         "gurmukhivirama gurmukhinukta ka-gurmukhi gurmukhi-ka "
         "kagurmukhi gurmukhi gurmukhiletterka letterka "
         "gurmukhisignvirama signvirama virama halant "
         "nukta tippi addak bindi adakbindi visarga udaat "
         "yakash ekonkar ikoankar iri ura sihari pairin "
         "abbreviation punjabi punjabika".split()),
        ("bare transliterations bind nothing (e/o aside)",
         "aa ii uu ee ai oo au ka kha ga gha nga ca cha ja "
         "jha nya tta ttha dda ddha nna ta tha da dha na pa "
         "pha ba bha ma ya ra la lla va sha sa ha khha ghha "
         "za rra fa".split()),
        ("vowel-sign names bind nothing",
         "vowelsignaa vowelsigni vowelsignii vowelsignu "
         "vowelsignuu vowelsignee vowelsignai vowelsignoo "
         "vowelsignau matra aakar".split()),
        ("digit/currency/uni names bind nothing",
         "gurmukhidigitzero digitzero gurmukhizero "
         "rupee rupees gurmukhirupee paisa cents dollars "
         "apostrophe uni0A05 u0a05 uni0A15 uni0A3F uni0A4D "
         "uni0A71 uni0A66 uni0A74".split()),
    )
    for label, names in dead_batches:
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and cmap_by_format(font).get(4) == {}
              and cmap_by_format(font).get(12) == {},
              f"rc={rc}")

    # But singles/digits/punctuation/currency bind
    # elsewhere.
    singles = ["a", "e", "i", "o", "u"]
    rc, out, font = run_variant(
        named_src(singles), named_outline(outline, singles))
    check("a/e/i/o/u bind ASCII, not Gurmukhi",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef"] + singles
          and cmap_by_format(font).get(4) == {
              ord(c): c for c in singles}
          and cmap_by_format(font).get(12) == {
              ord(c): c for c in singles},
          f"rc={rc}")
    uppers = ["A", "E", "I", "O", "U"]
    rc, out, font = run_variant(
        named_src(uppers), named_outline(outline, uppers))
    check("A/E/I/O/U bind ASCII, not Gurmukhi",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef"] + uppers
          and cmap_by_format(font).get(4) == {
              ord(c): c for c in uppers}
          and cmap_by_format(font).get(12) == {
              ord(c): c for c in uppers},
          f"rc={rc}")
    digits = ["zero", "one", "two", "three", "four", "five",
              "six", "seven", "eight", "nine"]
    rc, out, font = run_variant(
        named_src(digits), named_outline(outline, digits))
    check("zero..nine bind U+0030..U+0039",
          rc == 0 and "warning" not in out.lower()
          and cmap_by_format(font).get(4) == {
              0x30 + i: name for i, name in enumerate(digits)},
          f"rc={rc}")
    punct = ["period", "comma", "hyphen", "asterisk", "bar",
             "slash", "bracketleft", "bracketright",
             "parenleft", "parenright", "backslash",
             "ellipsis", "colon", "question", "exclam",
             "quotedbl", "quotesingle", "semicolon"]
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
              0x003A: "colon", 0x003F: "question",
              0x0021: "exclam", 0x0022: "quotedbl",
              0x0027: "quotesingle", 0x003B: "semicolon"},
          f"rc={rc}")
    currency = ["dollar", "cent", "sterling", "Euro", "yen"]
    rc, out, font = run_variant(
        named_src(currency), named_outline(outline, currency))
    check("dollar/cent/sterling/Euro/yen bind elsewhere",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef"] + currency
          and cmap_by_format(font).get(4) == {
              0x0024: "dollar", 0x00A2: "cent",
              0x00A3: "sterling", 0x20AC: "Euro",
              0x00A5: "yen"}
          and cmap_by_format(font).get(12) == {
              0x0024: "dollar", 0x00A2: "cent",
              0x00A3: "sterling", 0x20AC: "Euro",
              0x00A5: "yen"},
          f"rc={rc}")
    for label, names, order, cmap in (
            ("a coexists next to literal U+0A05",
             ["a", A], [".notdef", "a", "uni0A05"],
             {0x0061: "a", 0x0A05: "uni0A05"}),
            ("A coexists next to literal U+0A05",
             ["A", A], [".notdef", "A", "uni0A05"],
             {0x0041: "A", 0x0A05: "uni0A05"}),
            ("i coexists next to literal vowel sign i",
             ["i", ISIGN], [".notdef", "i", "uni0A3F"],
             {0x0069: "i", 0x0A3F: "uni0A3F"}),
            ("zero coexists next to literal digit zero",
             ["zero", "\u0a66"],
             [".notdef", "zero", "uni0A66"],
             {0x0030: "zero", 0x0A66: "uni0A66"}),
            ("period coexists next to literal ka",
             ["period", KA],
             [".notdef", "period", "uni0A15"],
             {0x002E: "period", 0x0A15: "uni0A15"}),
            ("dollar coexists next to literal ka",
             ["dollar", KA],
             [".notdef", "dollar", "uni0A15"],
             {0x0024: "dollar", 0x0A15: "uni0A15"}),
            ("cent coexists next to literal ka",
             ["cent", KA], [".notdef", "cent", "uni0A15"],
             {0x00A2: "cent", 0x0A15: "uni0A15"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")

    rc, out, _ = run_variant(
        named_src(["uni0A05", A]),
        named_outline(outline, ["uni0A05", A]))
    check("uni0A05 + literal U+0A05 -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")
    for dead in ("gurmukhika", "ka"):
        rc, out, font = run_variant(
            named_src([dead, KA]),
            named_outline(outline, [dead, KA]))
        check(f"{dead} dead next to literal ka",
              rc == 0 and "warning" not in out.lower()
              and font["order"] == [".notdef", dead, "uni0A15"]
              and cmap_by_format(font).get(4) == {0x0A15: "uni0A15"},
              f"rc={rc}")
    suffixed = [A + ".alt", A + ".half", KA + ".half",
                KA + ".alt", KA + ".init", ISIGN + ".alt",
                VIR + ".alt", ADDAK + ".alt"]
    rc, out, font = run_variant(
        named_src(suffixed), named_outline(outline, suffixed))
    check("suffixed literals bind nothing, _0A15.half posts",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_0A05.alt",
                                "_0A05.half", "_0A15.half",
                                "_0A15.alt", "_0A15.init",
                                "_0A3F.alt", "_0A4D.alt",
                                "_0A71.alt"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    rc, out, font = run_variant(
        named_src([KA + ".half", KA]),
        named_outline(outline, [KA + ".half", KA]))
    check("ka.half dead next to literal ka",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_0A15.half",
                                "uni0A15"]
          and cmap_by_format(font).get(4) == {0x0A15: "uni0A15"},
          f"rc={rc}")
    rc, out, _ = run_variant(
        named_src([KA, KA]), named_outline(outline, [KA]))
    check("same literal twice -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")

    # Other forms bind separately; sequences dead.
    others = [chr(cp) for cp in (
        0x0A05, 0x0A06, 0x0A07, 0x0A0F, 0x0A13, 0x0A15,
        0x0A16, 0x0A17, 0x0A21, 0x0A22, 0x0A24, 0x0A2A,
        0x0A2E, 0x0A2F, 0x0A30, 0x0A32, 0x0A33, 0x0A38,
        0x0A39, 0x0A3C, 0x0A3E, 0x0A3F, 0x0A40, 0x0A41,
        0x0A47, 0x0A48, 0x0A4B, 0x0A4C, 0x0A4D, 0x0A51,
        0x0A59, 0x0A5B, 0x0A5C, 0x0A5E, 0x0A66, 0x0A67,
        0x0A6F, 0x0A70, 0x0A71, 0x0A72, 0x0A73, 0x0A74,
        0x0A75, 0x0A76, 0x0A01, 0x0A02, 0x0A03)]
    rc, out, font = run_variant(
        named_src(others), named_outline(outline, others))
    check("other Gurmukhi forms bind separately",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef"] + [
              f"uni{ord(c):04X}" for c in others]
          and cmap_by_format(font).get(4) == {
              ord(c): f"uni{ord(c):04X}" for c in others},
          f"rc={rc}")
    sequences = [KA + VIR + KA, KA + VIR + RA,
                 KA + VIR + "\u0a39", KA + ISIGN,
                 KA + "\u0a3e",
                 "\u0a2a" + ADDAK + KA + "\u0a3e",
                 "\u0a16\u0a3c", "\u0a32\u0a3c",
                 KA + VIR + "\u200d",
                 KA + VIR + "\u200c" + KA, KA + "\u0301",
                 "\u0a24" + VIR + "\u200d", KA + "\u0a41",
                 A + AA, KA + "\u0a70", KA + "\u0a02",
                 "\u0a17\u0a3c"]
    rc, out, font = run_variant(
        named_src(sequences),
        named_outline(outline, sequences))
    check("sequence names bind nothing",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef"] + [
              "_0A15_0A4D_0A15", "_0A15_0A4D_0A30",
              "_0A15_0A4D_0A39", "_0A15_0A3F",
              "_0A15_0A3E", "_0A2A_0A71_0A15_0A3E",
              "_0A16_0A3C", "_0A32_0A3C",
              "_0A15_0A4D_200D", "_0A15_0A4D_200C_0A15",
              "_0A15_0301", "_0A24_0A4D_200D",
              "_0A15_0A41", "_0A05_0A06",
              "_0A15_0A70", "_0A15_0A02", "_0A17_0A3C"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    for label, names, order, cmap in (
            ("conjunct dead next to ka and virama, parts bind",
             [KA + VIR + KA, KA, VIR],
             [".notdef", "_0A15_0A4D_0A15", "uni0A15",
              "uni0A4D"],
             {0x0A15: "uni0A15", 0x0A4D: "uni0A4D"}),
            ("ka+i-sign dead next to ka and i-sign, parts bind",
             [KA + ISIGN, KA, ISIGN],
             [".notdef", "_0A15_0A3F", "uni0A15", "uni0A3F"],
             {0x0A15: "uni0A15", 0x0A3F: "uni0A3F"}),
            ("kha+nukta dead next to kha/nukta/khha, parts bind",
             ["\u0a16\u0a3c", "\u0a16", "\u0a3c", "\u0a59"],
             [".notdef", "_0A16_0A3C", "uni0A16",
              "uni0A3C", "uni0A59"],
             {0x0A16: "uni0A16", 0x0A3C: "uni0A3C",
              0x0A59: "uni0A59"}),
            ("la+nukta dead next to la/nukta/lla, parts bind",
             ["\u0a32\u0a3c", "\u0a32", "\u0a3c", "\u0a33"],
             [".notdef", "_0A32_0A3C", "uni0A32",
              "uni0A3C", "uni0A33"],
             {0x0A32: "uni0A32", 0x0A3C: "uni0A3C",
              0x0A33: "uni0A33"}),
            ("addak seq dead next to pa/addak/ka, parts bind",
             ["\u0a2a" + ADDAK + KA + "\u0a3e", "\u0a2a",
              ADDAK, KA],
             [".notdef", "_0A2A_0A71_0A15_0A3E", "uni0A2A",
              "uni0A71", "uni0A15"],
             {0x0A2A: "uni0A2A", 0x0A71: "uni0A71",
              0x0A15: "uni0A15"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")

    # Whole block binds literally (128 in two runs;
    # unassigned gaps bind too).
    for label, cps, first, last in (
            ("U+0A00..0A3F (64) bind",
             list(range(0x0A00, 0x0A40)),
             (0x0A00, "uni0A00"), (0x0A3F, "uni0A3F")),
            ("U+0A40..0A7F (64) bind",
             list(range(0x0A40, 0x0A80)),
             (0x0A40, "uni0A40"), (0x0A7F, "uni0A7F"))):
        names = [chr(cp) for cp in cps]
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        cmap = cmap_by_format(font).get(4, {}) if font else {}
        check(label,
              rc == 0 and len(cmap) == len(names)
              and cmap.get(first[0]) == first[1]
              and cmap.get(last[0]) == last[1],
              f"rc={rc} cmap={len(cmap)}")
    # No automatic advance, vowel sign/virama included.
    auto = [A, KA, ISIGN, VIR, ADDAK, "\u0a66", "\u0a74"]
    rect = {"contours": [[
        {"x": 150, "y": 0, "onCurve": True},
        {"x": 950, "y": 0, "onCurve": True},
        {"x": 950, "y": 700, "onCurve": True},
        {"x": 150, "y": 700, "onCurve": True}]]}
    rc, out, font = run_variant(
        named_src(auto),
        {"unitsPerEm": 2048,
         "glyphs": {n: copy.deepcopy(rect) for n in auto}})
    check("advance is not automatic (1100, sign/virama too)",
          rc == 0 and "warning" not in out.lower()
          and [font["hmtx"][g] for g in
               ("uni0A05", "uni0A15", "uni0A3F", "uni0A4D",
                "uni0A71", "uni0A66", "uni0A74")]
          == [(1100, 150)] * 7,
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
            ("U+0A05 alone", [A], (0, 0, 0, 0), (0, 0)),
            ("ka alone", [KA], (0, 0, 0, 0), (0, 0)),
            ("vowel sign i alone", [ISIGN], (0, 0, 0, 0), (0, 0)),
            ("virama alone", [VIR], (0, 0, 0, 0), (0, 0)),
            ("addak alone", [ADDAK], (0, 0, 0, 0), (0, 0)),
            ("digit zero alone", ["\u0a66"], (0, 0, 0, 0), (0, 0)),
            ("ek onkar alone", ["\u0a74"], (0, 0, 0, 0), (0, 0)),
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
                  and names[0] != "space" else 0x20:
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

    for glyph in (A, AA, RA, ISIGN, VIR, ADDAK):
        rc, out, _ = run_variant(
            insert_selector(glyph, "Baseline"), outline)
        check(f"U+{ord(glyph):04X} Baseline accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        insert_selector(KA, "Baseline"), outline)
    check("ka Baseline -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        insert_selector(A, "CapHeight"), outline)
    check("U+0A05 CapHeight accepted, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in (AA, KA, RA, ISIGN, VIR, ADDAK):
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
    for glyph in (VIR, ADDAK):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"U+{ord(glyph):04X} HorizontalBar.Middle accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    for glyph in (A, AA, KA):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"U+{ord(glyph):04X} HorizontalBar.Middle -> TH068",
              rc == 1 and "TH068" in out, f"rc={rc}")
    for glyph in (RA, ISIGN):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"U+{ord(glyph):04X} HorizontalBar.Middle -> TH004",
              rc == 1 and "TH004" in out, f"rc={rc}")
    for glyph in GLYPHS:
        rc, out, _ = run_variant(
            insert_selector(glyph, "VerticalPair.Leftmost"),
            outline)
        check(f"U+{ord(glyph):04X} VerticalPair.Leftmost accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")

    # Replacement forms documented in the example header.
    def replace_selector(glyph, selector, extreme):
        old = f"  Contour[0].Extremes.{extreme}.AlignToGrid();"
        i = code.index(f'glyph("{glyph}")')
        j = code.index(old, i)
        return (code[:j] + f"  {selector}.AlignToGrid();"
                + code[j + len(old):])

    for glyph in (A, AA, RA, ISIGN, VIR, ADDAK):
        rc, out, _ = run_variant(
            replace_selector(glyph, "Baseline", "Bottom"),
            outline)
        check(f"U+{ord(glyph):04X} Baseline replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        replace_selector(KA, "Baseline", "Bottom"), outline)
    check("ka Baseline replacing Extremes.Bottom -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        replace_selector(A, "CapHeight", "Top"), outline)
    check("U+0A05 CapHeight replaces Extremes.Top, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in (VIR, ADDAK):
        rc, out, _ = run_variant(
            replace_selector(glyph, "HorizontalBar.Middle",
                             "Bottom"),
            outline)
        check(f"U+{ord(glyph):04X} HorizontalBar replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    for glyph, diag in ((A, "TH068"), (AA, "TH068"),
                        (KA, "TH068"), (RA, "TH004"),
                        (ISIGN, "TH004")):
        rc, out, _ = run_variant(
            replace_selector(glyph, "HorizontalBar.Middle",
                             "Bottom"),
            outline)
        check(f"U+{ord(glyph):04X} HorizontalBar replacing Bottom -> {diag}",
              rc == 1 and diag in out, f"rc={rc}")
    for glyph in GLYPHS:
        rc, out, _ = run_variant(
            replace_selector(glyph, "VerticalPair.Leftmost",
                             "Left"),
            outline)
        check(f"U+{ord(glyph):04X} VerticalPair replaces Extremes.Left",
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
        check(f"{doc} mentions gurmukhi example",
              "gurmukhi-letters.tsharp" in text
              and "outline-gurmukhi.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
