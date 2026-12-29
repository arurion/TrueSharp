#!/usr/bin/env python3
"""compiler169 system C: kannada-letters example.

Pins the measured behaviour documented for
examples/kannada-letters.tsharp (literal U+0C85 / U+0C86 /
U+0C95 / U+0CB0 / U+0CBF / U+0CCD / U+0CB1, a / aa / ka /
ra / vowel sign i / virama / rra): warning-free
1588-byte output, glyph order (uniXXXX post names),
bboxes, instruction lengths, hmtx, vertical metrics, no
GSUB/GPOS/GDEF/COLR/CPAL; cmap Format 4 and 12 both bind
the 8 documented codepoints; conjuncts (ksha/jna/
arkavattu), vowel-sign reordering/splitting (including
the U+0CCA/U+0CCB/U+0CC7/U+0CC8/U+0CC0 decompositions
with length marks) and anusvara/visarga placement are
not made (no GSUB/GPOS/GDEF), other forms bind
separately, sequence names are dead while parts bind
separately; no letter/script name, bare transliteration
(e/o aside), vowel-sign/length-mark name, digit/currency
name or uni/u name binds, but a/e/i/o/u and A/E/I/O/U
bind ASCII, zero..nine bind U+0030..U+0039, and
punctuation and currency names bind elsewhere,
coexisting next to literal Kannada glyphs where
documented; uni0C85 next to literal U+0C85 stops with
TH050 while kannadaka and ka coexist dead, suffixed
literals bind nothing, same literal twice is TH050; the
whole Kannada block U+0C80..U+0CFF (128, unassigned
gaps included) binds literally in two runs, and no
advance is automatic (vowel sign and virama included);
ZWSP/ZWNJ/ZWJ bind only as literals; OS/2 range bits
split as documented; omitting metrics() drops only
asymmetric U+0CB1 1200 -> 1180, advance 4096 warns
TH202 and 700 warns TH201 + TH202 but both build;
Baseline/CapHeight/XHeight/Descender/HorizontalBar/
VerticalPair acceptance follows the geometry as
documented; and examples/, setup.py EXAMPLES and
MANIFEST.in agree mechanically.

Counts here are this suite only.  Not a GA/freeze/
completion declaration; beta2 maintenance mode, version
unchanged.  Shaper behaviour (conjunct formation incl.
ksha/jna/arkavattu, vowel-sign reordering/splitting and
placement, anusvara/visarga/nukta handling, virama +
ZWJ/ZWNJ, combining-acute placement, fallback) and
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
EXAMPLE = ROOT / "examples" / "kannada-letters.tsharp"
OUTLINE = ROOT / "examples" / "outline-kannada.json"
RESULTS = []
A = "\u0c85"; AA = "\u0c86"; KA = "\u0c95"; RA = "\u0cb0"
ISIGN = "\u0cbf"; VIR = "\u0ccd"; RRA = "\u0cb1"
GLYPHS = [A, AA, KA, RA, ISIGN, VIR, RRA]
POST = ["uni0C85", "uni0C86", "uni0C95", "uni0CB0",
        "uni0CBF", "uni0CCD", "uni0CB1"]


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
    shape = outline["glyphs"][KA]
    return {"unitsPerEm": 2048,
            "glyphs": {n: copy.deepcopy(shape) for n in names}}


def main():
    src = EXAMPLE.read_text(encoding="utf-8")
    code = src[src.index(f'\nmetrics("{A}")') + 1:]
    outline = json.loads(OUTLINE.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "kannada.ttf"
        r = run_cli(EXAMPLE, OUTLINE, out)
        check("kannada example compiles warning-free",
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
              (200, 340, 1000, 1580), (200, 0, 1000, 1580),
              (200, 0, 1000, 1580), (200, -360, 1000, 1580),
              (200, 0, 980, 1580)],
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
          font["head_bbox"] == (100, -360, 1000, 1740),
          f"{font['head_bbox']}")
    check("hhea ascent/descent/advanceWidthMax",
          font["hhea"] == (1740, -360, 1200), f"{font['hhea']}")
    check("OS/2 typo/win/x-height/cap-height",
          font["os2"] == (1740, -360, 1740, 360, 0, 0),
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

    # Omitting metrics(): only asymmetric RRA drops.
    no_metrics = re.sub(r'metrics\("[^"]+"\) \{[^}]*\}\n',
                        "", code)
    rc, out, font = run_variant(no_metrics, outline)
    check("no metrics: RRA 1200->1180, rest reproduced",
          rc == 0 and "warning" not in out.lower()
          and font["hmtx"]["uni0CB1"] == (1180, 200)
          and font["hmtx"]["uni0C85"] == (1200, 200)
          and font["hmtx"]["uni0CCD"] == (1200, 200)
          and font["hmtx"]["space"] == (512, 0),
          f"rc={rc}")
    for value, codes in (("4096", ("TH202",)),
                         ("700", ("TH201", "TH202"))):
        old = f'metrics("{RRA}") {{\n  advance = 1200'
        assert code.count(old) == 1
        variant = code.replace(
            old, f'metrics("{RRA}") {{\n  advance = {value}', 1)
        rc, out, font = run_variant(variant, outline)
        check(f"RRA advance {value} (rsb 220) -> "
              f"{'+'.join(codes)} but builds",
              rc == 0 and all(c in out for c in codes)
              and font["hmtx"]["uni0CB1"] == (int(value), 200),
              f"rc={rc}")

    # Dead names (e/o aside: they bind ASCII, below).
    dead_batches = (
        ("letter/script names bind nothing",
         "kannadaa kannadaka kannadara kannadai "
         "kannadavirama ka-kannada kannada-ka kakannada "
         "kannada kannadalettera letterka "
         "kannadasignvirama signvirama virama halant pulli "
         "arkavattu reph ksha jna om siddham avagraha "
         "jihvamuliya upadhmaniya candrabindu anusvara "
         "visarga nukta".split()),
        ("bare transliterations bind nothing (e/o aside)",
         "aa ii uu ee ai oo au ka kha ga nga ca ja nya tta "
         "nna ta na pa ma ya ra rra la lla va sha ssa sa "
         "ha fa".split()),
        ("vowel-sign/length-mark names bind nothing",
         "vowelsignaa vowelsigni vowelsignii vowelsignu "
         "vowelsignuu vowelsigne vowelsignee vowelsignai "
         "vowelsigno vowelsignoo vowelsignau matra aakar "
         "lengthmark ailengthmark".split()),
        ("digit/currency/uni names bind nothing",
         "kannadadigitone digitone kannadaone rupee "
         "rupees kannadarupee paisa cents dollars uni0C85 "
         "u0c85 uni0C95 uni0CBF uni0CCD uni0CB1 "
         "uni0CE7".split()),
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
            ("a/e/i/o/u bind ASCII, not Kannada",
             ["a", "e", "i", "o", "u"],
             {ord(c): c for c in "aeiou"}),
            ("A/E/I/O/U bind ASCII, not Kannada",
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
            ("a coexists next to literal U+0C85",
             ["a", A], [".notdef", "a", "uni0C85"],
             {0x0061: "a", 0x0C85: "uni0C85"}),
            ("A coexists next to literal U+0C85",
             ["A", A], [".notdef", "A", "uni0C85"],
             {0x0041: "A", 0x0C85: "uni0C85"}),
            ("i coexists next to literal vowel sign i",
             ["i", ISIGN], [".notdef", "i", "uni0CBF"],
             {0x0069: "i", 0x0CBF: "uni0CBF"}),
            ("zero coexists next to literal digit one",
             ["zero", "\u0ce7"],
             [".notdef", "zero", "uni0CE7"],
             {0x0030: "zero", 0x0CE7: "uni0CE7"}),
            ("period coexists next to literal ka",
             ["period", KA],
             [".notdef", "period", "uni0C95"],
             {0x002E: "period", 0x0C95: "uni0C95"}),
            ("dollar coexists next to literal ka",
             ["dollar", KA],
             [".notdef", "dollar", "uni0C95"],
             {0x0024: "dollar", 0x0C95: "uni0C95"}),
            ("cent coexists next to literal ka",
             ["cent", KA], [".notdef", "cent", "uni0C95"],
             {0x00A2: "cent", 0x0C95: "uni0C95"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")

    rc, out, _ = run_variant(
        named_src(["uni0C85", A]),
        named_outline(outline, ["uni0C85", A]))
    check("uni0C85 + literal U+0C85 -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")
    for dead in ("kannadaka", "ka"):
        rc, out, font = run_variant(
            named_src([dead, KA]),
            named_outline(outline, [dead, KA]))
        check(f"{dead} dead next to literal ka",
              rc == 0 and "warning" not in out.lower()
              and font["order"] == [".notdef", dead, "uni0C95"]
              and cmap_by_format(font).get(4) == {0x0C95: "uni0C95"},
              f"rc={rc}")
    suffixed = [A + ".alt", A + ".half", KA + ".half",
                KA + ".alt", KA + ".init", ISIGN + ".alt",
                VIR + ".alt", RRA + ".alt"]
    rc, out, font = run_variant(
        named_src(suffixed), named_outline(outline, suffixed))
    check("suffixed literals bind nothing, _0C95.half posts",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_0C85.alt",
                                "_0C85.half", "_0C95.half",
                                "_0C95.alt", "_0C95.init",
                                "_0CBF.alt", "_0CCD.alt",
                                "_0CB1.alt"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    rc, out, font = run_variant(
        named_src([KA + ".half", KA]),
        named_outline(outline, [KA + ".half", KA]))
    check("ka.half dead next to literal ka",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_0C95.half",
                                "uni0C95"]
          and cmap_by_format(font).get(4) == {0x0C95: "uni0C95"},
          f"rc={rc}")
    rc, out, _ = run_variant(
        named_src([KA, KA]), named_outline(outline, [KA]))
    check("same literal twice -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")

    # Other forms bind separately; sequences dead.
    others = [chr(cp) for cp in (
        0x0C80, 0x0C81, 0x0C82, 0x0C83, 0x0C84, 0x0C85,
        0x0C86, 0x0C87, 0x0C8E, 0x0C92, 0x0C95, 0x0C99,
        0x0C9A, 0x0C9C, 0x0C9E, 0x0C9F, 0x0CA3, 0x0CA4,
        0x0CA8, 0x0CAA, 0x0CAE, 0x0CAF, 0x0CB0, 0x0CB1,
        0x0CB2, 0x0CB3, 0x0CB5, 0x0CB6, 0x0CB7, 0x0CB8,
        0x0CB9, 0x0CBC, 0x0CBD, 0x0CBE, 0x0CBF, 0x0CC0,
        0x0CC1, 0x0CC6, 0x0CC7, 0x0CC8, 0x0CCA, 0x0CCB,
        0x0CCC, 0x0CCD, 0x0CD5, 0x0CD6, 0x0CE7, 0x0CEF,
        0x0CF1, 0x0CF2)]
    rc, out, font = run_variant(
        named_src(others), named_outline(outline, others))
    check("other Kannada forms bind separately",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef"] + [
              f"uni{ord(c):04X}" for c in others]
          and cmap_by_format(font).get(4) == {
              ord(c): f"uni{ord(c):04X}" for c in others},
          f"rc={rc}")
    sequences = [KA + VIR + KA, KA + VIR + "\u0cb7",
                 "\u0c9c" + VIR + "\u0c9e", RA + VIR + KA,
                 KA + ISIGN, KA + "\u0cc6", KA + "\u0cca",
                 KA + "\u0ccc", KA + VIR + "\u200d",
                 KA + VIR + "\u200c" + KA, KA + "\u0301",
                 KA + "\u0cc1", A + AA, KA + "\u0c82",
                 KA + "\u0c83", KA + "\u0cc0",
                 KA + "\u0cc7", KA + "\u0cc8",
                 KA + "\u0ccb", "\u0c99" + VIR + KA,
                 "\u0c9f" + VIR + "\u0c9f",
                 KA + "\u0cbc", "\u0c93\u0c82"]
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
            ("conjunct dead next to ka and virama, parts bind",
             [KA + VIR + KA, KA, VIR],
             [".notdef", "_0C95_0CCD_0C95", "uni0C95",
              "uni0CCD"],
             {0x0C95: "uni0C95", 0x0CCD: "uni0CCD"}),
            ("ksha dead next to ka/virama/ssa, parts bind",
             [KA + VIR + "\u0cb7", KA, VIR, "\u0cb7"],
             [".notdef", "_0C95_0CCD_0CB7", "uni0C95",
              "uni0CCD", "uni0CB7"],
             {0x0C95: "uni0C95", 0x0CCD: "uni0CCD",
              0x0CB7: "uni0CB7"}),
            ("arkavattu dead next to ra/virama/ka, parts bind",
             [RA + VIR + KA, RA, VIR, KA],
             [".notdef", "_0CB0_0CCD_0C95", "uni0CB0",
              "uni0CCD", "uni0C95"],
             {0x0CB0: "uni0CB0", 0x0CCD: "uni0CCD",
              0x0C95: "uni0C95"}),
            ("ka+i-sign dead next to ka and i-sign, parts bind",
             [KA + ISIGN, KA, ISIGN],
             [".notdef", "_0C95_0CBF", "uni0C95", "uni0CBF"],
             {0x0C95: "uni0C95", 0x0CBF: "uni0CBF"}),
            ("ko dead next to ka/e-sign/uu-sign/o-sign",
             [KA + "\u0cca", KA, "\u0cc6", "\u0cc2",
              "\u0cca"],
             [".notdef", "_0C95_0CCA", "uni0C95", "uni0CC6",
              "uni0CC2", "uni0CCA"],
             {0x0C95: "uni0C95", 0x0CC6: "uni0CC6",
              0x0CC2: "uni0CC2", 0x0CCA: "uni0CCA"}),
            ("koo dead next to ka/o-sign/length/oo-sign",
             [KA + "\u0ccb", KA, "\u0cca", "\u0cd5",
              "\u0ccb"],
             [".notdef", "_0C95_0CCB", "uni0C95", "uni0CCA",
              "uni0CD5", "uni0CCB"],
             {0x0C95: "uni0C95", 0x0CCA: "uni0CCA",
              0x0CD5: "uni0CD5", 0x0CCB: "uni0CCB"}),
            ("kai dead next to ka/e-sign/ai-length/ai-sign",
             [KA + "\u0cc8", KA, "\u0cc6", "\u0cd6",
              "\u0cc8"],
             [".notdef", "_0C95_0CC8", "uni0C95", "uni0CC6",
              "uni0CD6", "uni0CC8"],
             {0x0C95: "uni0C95", 0x0CC6: "uni0CC6",
              0x0CD6: "uni0CD6", 0x0CC8: "uni0CC8"}),
            ("ka+anusvara dead next to ka and anusvara",
             [KA + "\u0c82", KA, "\u0c82"],
             [".notdef", "_0C95_0C82", "uni0C95", "uni0C82"],
             {0x0C95: "uni0C95", 0x0C82: "uni0C82"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")

    # Whole block binds literally (128 in two runs).
    for label, cps, first, last in (
            ("U+0C80..0CBF (64) bind",
             list(range(0x0C80, 0x0CC0)),
             (0x0C80, "uni0C80"), (0x0CBF, "uni0CBF")),
            ("U+0CC0..0CFF (64) bind",
             list(range(0x0CC0, 0x0D00)),
             (0x0CC0, "uni0CC0"), (0x0CFF, "uni0CFF"))):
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
    auto = [A, KA, ISIGN, VIR, RRA, "\u0ce7", "\u0c82"]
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
               ("uni0C85", "uni0C95", "uni0CBF", "uni0CCD",
                "uni0CB1", "uni0CE7", "uni0C82")]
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
            ("U+0C85 alone", [A], (0, 0, 0, 0), (0, 0)),
            ("ka alone", [KA], (0, 0, 0, 0), (0, 0)),
            ("vowel sign i alone", [ISIGN], (0, 0, 0, 0), (0, 0)),
            ("virama alone", [VIR], (0, 0, 0, 0), (0, 0)),
            ("rra alone", [RRA], (0, 0, 0, 0), (0, 0)),
            ("digit one alone", ["\u0ce7"], (0, 0, 0, 0), (0, 0)),
            ("anusvara alone", ["\u0c82"], (0, 0, 0, 0), (0, 0)),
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

    def replace_selector(glyph, selector, extreme):
        old = f"  Contour[0].Extremes.{extreme}.AlignToGrid();"
        i = code.index(f'glyph("{glyph}")')
        j = code.index(old, i)
        return (code[:j] + f"  {selector}.AlignToGrid();"
                + code[j + len(old):])

    for glyph in (A, AA, RA, ISIGN, VIR, RRA):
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
        insert_selector(KA, "Baseline"), outline)
    check("ka Baseline -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, _ = run_variant(
        replace_selector(KA, "Baseline", "Bottom"), outline)
    check("ka Baseline replacing Extremes.Bottom -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        insert_selector(A, "CapHeight"), outline)
    check("U+0C85 CapHeight accepted, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0, f"rc={rc}")
    rc, out, font = run_variant(
        replace_selector(A, "CapHeight", "Top"), outline)
    check("U+0C85 CapHeight replaces Extremes.Top, "
          "sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0, f"rc={rc}")
    for glyph in (AA, KA, RA, ISIGN, VIR, RRA):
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
    for glyph in (VIR, RRA):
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
    for glyph, diag in ((A, "TH068"), (AA, "TH068"),
                        (KA, "TH068"), (RA, "TH004"),
                        (ISIGN, "TH004")):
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
        check(f"{doc} mentions kannada example",
              "kannada-letters.tsharp" in text
              and "outline-kannada.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
