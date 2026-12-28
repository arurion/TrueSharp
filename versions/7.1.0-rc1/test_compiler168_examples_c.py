#!/usr/bin/env python3
"""compiler168 system C: tamil-letters example.

Pins the measured behaviour documented for
examples/tamil-letters.tsharp (literal U+0B85 / U+0B86 /
U+0B95 / U+0BB0 / U+0BBF / U+0BCD / U+0BB1, a / aa / ka /
ra / vowel sign i / virama (pulli) / rra): warning-free
1584-byte output, glyph order (uniXXXX post names),
bboxes, instruction lengths, hmtx, vertical metrics, no
GSUB/GPOS/GDEF/COLR/CPAL; cmap Format 4 and 12 both bind
the 8 documented codepoints; conjuncts (ksha/sri),
pre-base vowel-sign reordering, two-part vowel signs,
akh and au-length-mark sequences are not made (no
GSUB/GPOS/GDEF), other forms bind separately, sequence
names are dead while parts bind separately; no
letter/script name, bare transliteration (e/o aside),
vowel-sign name, digit/currency/number-sign name or
uni/u name binds, but a/e/i/o/u and A/E/I/O/U bind
ASCII, zero..nine bind U+0030..U+0039, punctuation and
currency names bind elsewhere, and numbersign binds
U+0023 (not U+0BFA), coexisting next to literal Tamil
glyphs where documented; uni0B85 next to literal U+0B85
stops with TH050 while tamilka and ka coexist dead,
suffixed literals bind nothing, same literal twice is
TH050; the whole Tamil block U+0B80..U+0BFF (128,
unassigned gaps included) binds literally in two runs,
and no advance is automatic (vowel sign and virama
included); ZWSP/ZWNJ/ZWJ bind only as literals; OS/2
range bits split as documented; omitting metrics()
drops only asymmetric U+0BB1 1200 -> 1160, advance 4096
warns TH202 and 700 warns TH201 + TH202 but both build;
Baseline/CapHeight/XHeight/Descender/HorizontalBar/
VerticalPair acceptance follows the geometry as
documented; and examples/, setup.py EXAMPLES and
MANIFEST.in agree mechanically.

Counts here are this suite only.  Not a GA/freeze/
completion declaration; beta2 maintenance mode, version
unchanged.  Shaper behaviour (conjunct formation incl.
ksha/sri, pre-base reordering, two-part splitting and
placement, akh/au-length-mark handling, virama +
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
EXAMPLE = ROOT / "examples" / "tamil-letters.tsharp"
OUTLINE = ROOT / "examples" / "outline-tamil.json"
RESULTS = []
A = "\u0b85"; AA = "\u0b86"; KA = "\u0b95"; RA = "\u0bb0"
ISIGN = "\u0bbf"; VIR = "\u0bcd"; RRA = "\u0bb1"
GLYPHS = [A, AA, KA, RA, ISIGN, VIR, RRA]
POST = ["uni0B85", "uni0B86", "uni0B95", "uni0BB0",
        "uni0BBF", "uni0BCD", "uni0BB1"]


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
        out = Path(td) / "tamil.ttf"
        r = run_cli(EXAMPLE, OUTLINE, out)
        check("tamil example compiles warning-free",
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
              (200, 360, 1000, 1560), (200, 0, 1000, 1560),
              (200, 0, 1000, 1560), (200, -380, 1000, 1560),
              (200, 0, 960, 1560)],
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
          font["head_bbox"] == (100, -380, 1000, 1720),
          f"{font['head_bbox']}")
    check("hhea ascent/descent/advanceWidthMax",
          font["hhea"] == (1720, -380, 1200), f"{font['hhea']}")
    check("OS/2 typo/win/x-height/cap-height",
          font["os2"] == (1720, -380, 1720, 380, 0, 0),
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
    check("1584 bytes, overall checksum 0xB1B0AFBA",
          font["bytes"] == 1584
          and font["checksum"] == 0xB1B0AFBA,
          f"{font['checksum']:#010x} bytes={font['bytes']}")

    # Omitting metrics(): only asymmetric RRA drops.
    no_metrics = re.sub(r'metrics\("[^"]+"\) \{[^}]*\}\n',
                        "", code)
    rc, out, font = run_variant(no_metrics, outline)
    check("no metrics: RRA 1200->1160, rest reproduced",
          rc == 0 and "warning" not in out.lower()
          and font["hmtx"]["uni0BB1"] == (1160, 200)
          and font["hmtx"]["uni0B85"] == (1200, 200)
          and font["hmtx"]["uni0BCD"] == (1200, 200)
          and font["hmtx"]["space"] == (512, 0),
          f"rc={rc}")
    for value, codes in (("4096", ("TH202",)),
                         ("700", ("TH201", "TH202"))):
        old = f'metrics("{RRA}") {{\n  advance = 1200'
        assert code.count(old) == 1
        variant = code.replace(
            old, f'metrics("{RRA}") {{\n  advance = {value}', 1)
        rc, out, font = run_variant(variant, outline)
        check(f"RRA advance {value} (rsb 240) -> "
              f"{'+'.join(codes)} but builds",
              rc == 0 and all(c in out for c in codes)
              and font["hmtx"]["uni0BB1"] == (int(value), 200),
              f"rc={rc}")

    # Dead names (e/o aside: they bind ASCII, below).
    dead_batches = (
        ("letter/script names bind nothing",
         "tamila tamilka tamilra tamili tamilvirama "
         "tamilpulli ka-tamil tamil-ka katamil tamil "
         "tamillettera letterka tamilsignvirama signvirama "
         "virama pulli akh aytham aytam grantha ksha sri "
         "om".split()),
        ("bare transliterations bind nothing (e/o aside)",
         "aa ii uu ee ai oo au ka nga ca nya tta nna ta na "
         "pa ma ya ra rra la lla zha va ja ssa sa ha "
         "sha".split()),
        ("vowel-sign names bind nothing",
         "vowelsignaa vowelsigni vowelsignii vowelsignu "
         "vowelsignuu vowelsignee vowelsignai vowelsignoo "
         "vowelsignau matra aakar aulengthmark".split()),
        ("digit/currency/uni names bind nothing",
         "tamildigitone digitone tamilone rupee rupees "
         "tamilrupee paisa cents dollars uni0B85 u0b85 "
         "uni0B95 uni0BBF uni0BCD uni0BB1 uni0BE7 "
         "numberten numberhundred numberthousand ten "
         "hundred thousand daysign monthsign yearsign "
         "debitsign creditsign".split()),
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
            ("a/e/i/o/u bind ASCII, not Tamil",
             ["a", "e", "i", "o", "u"],
             {ord(c): c for c in "aeiou"}),
            ("A/E/I/O/U bind ASCII, not Tamil",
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
              0x00A5: "yen"}),
            ("numbersign binds U+0023, not U+0BFA",
             ["numbersign"], {0x0023: "numbersign"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == [".notdef"] + names
              and cmap_by_format(font).get(4) == cmap
              and cmap_by_format(font).get(12) == cmap,
              f"rc={rc}")

    for label, names, order, cmap in (
            ("a coexists next to literal U+0B85",
             ["a", A], [".notdef", "a", "uni0B85"],
             {0x0061: "a", 0x0B85: "uni0B85"}),
            ("A coexists next to literal U+0B85",
             ["A", A], [".notdef", "A", "uni0B85"],
             {0x0041: "A", 0x0B85: "uni0B85"}),
            ("i coexists next to literal vowel sign i",
             ["i", ISIGN], [".notdef", "i", "uni0BBF"],
             {0x0069: "i", 0x0BBF: "uni0BBF"}),
            ("zero coexists next to literal digit one",
             ["zero", "\u0be7"],
             [".notdef", "zero", "uni0BE7"],
             {0x0030: "zero", 0x0BE7: "uni0BE7"}),
            ("period coexists next to literal ka",
             ["period", KA],
             [".notdef", "period", "uni0B95"],
             {0x002E: "period", 0x0B95: "uni0B95"}),
            ("dollar coexists next to literal ka",
             ["dollar", KA],
             [".notdef", "dollar", "uni0B95"],
             {0x0024: "dollar", 0x0B95: "uni0B95"}),
            ("cent coexists next to literal ka",
             ["cent", KA], [".notdef", "cent", "uni0B95"],
             {0x00A2: "cent", 0x0B95: "uni0B95"}),
            ("numbersign coexists next to literal U+0BFA",
             ["numbersign", "\u0bfa"],
             [".notdef", "numbersign", "uni0BFA"],
             {0x0023: "numbersign", 0x0BFA: "uni0BFA"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")

    rc, out, _ = run_variant(
        named_src(["uni0B85", A]),
        named_outline(outline, ["uni0B85", A]))
    check("uni0B85 + literal U+0B85 -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")
    for dead in ("tamilka", "ka"):
        rc, out, font = run_variant(
            named_src([dead, KA]),
            named_outline(outline, [dead, KA]))
        check(f"{dead} dead next to literal ka",
              rc == 0 and "warning" not in out.lower()
              and font["order"] == [".notdef", dead, "uni0B95"]
              and cmap_by_format(font).get(4) == {0x0B95: "uni0B95"},
              f"rc={rc}")
    suffixed = [A + ".alt", A + ".half", KA + ".half",
                KA + ".alt", KA + ".init", ISIGN + ".alt",
                VIR + ".alt", RRA + ".alt"]
    rc, out, font = run_variant(
        named_src(suffixed), named_outline(outline, suffixed))
    check("suffixed literals bind nothing, _0B95.half posts",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_0B85.alt",
                                "_0B85.half", "_0B95.half",
                                "_0B95.alt", "_0B95.init",
                                "_0BBF.alt", "_0BCD.alt",
                                "_0BB1.alt"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    rc, out, font = run_variant(
        named_src([KA + ".half", KA]),
        named_outline(outline, [KA + ".half", KA]))
    check("ka.half dead next to literal ka",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_0B95.half",
                                "uni0B95"]
          and cmap_by_format(font).get(4) == {0x0B95: "uni0B95"},
          f"rc={rc}")
    rc, out, _ = run_variant(
        named_src([KA, KA]), named_outline(outline, [KA]))
    check("same literal twice -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")

    # Other forms bind separately; sequences dead.
    others = [chr(cp) for cp in (
        0x0B83, 0x0B85, 0x0B86, 0x0B87, 0x0B8E, 0x0B92,
        0x0B95, 0x0B99, 0x0B9A, 0x0B9C, 0x0B9E, 0x0B9F,
        0x0BA3, 0x0BA4, 0x0BA8, 0x0BAA, 0x0BAE, 0x0BAF,
        0x0BB0, 0x0BB1, 0x0BB2, 0x0BB3, 0x0BB4, 0x0BB5,
        0x0BB6, 0x0BB7, 0x0BB8, 0x0BB9, 0x0BBE, 0x0BBF,
        0x0BC0, 0x0BC1, 0x0BC6, 0x0BC7, 0x0BC8, 0x0BCA,
        0x0BCB, 0x0BCC, 0x0BCD, 0x0BD0, 0x0BD7, 0x0BE7,
        0x0BEF, 0x0BF0, 0x0BF9, 0x0BFA)]
    rc, out, font = run_variant(
        named_src(others), named_outline(outline, others))
    check("other Tamil forms bind separately",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef"] + [
              f"uni{ord(c):04X}" for c in others]
          and cmap_by_format(font).get(4) == {
              ord(c): f"uni{ord(c):04X}" for c in others},
          f"rc={rc}")
    sequences = [KA + VIR + KA, KA + VIR + "\u0bb7",
                 "\u0bb8" + VIR + RA + "\u0bc0",
                 KA + ISIGN, KA + "\u0bc6", KA + "\u0bca",
                 KA + "\u0bcc", KA + VIR + "\u200d",
                 KA + VIR + "\u200c" + KA, KA + "\u0301",
                 KA + "\u0bc1", A + AA, "\u0b83" + KA,
                 KA + "\u0bcc\u0bd7", "\u0b99" + VIR + KA,
                 "\u0b9f" + VIR + "\u0b9f", RA + VIR + KA,
                 KA + "\u0bc8", "\u0bb4" + VIR]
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
             [".notdef", "_0B95_0BCD_0B95", "uni0B95",
              "uni0BCD"],
             {0x0B95: "uni0B95", 0x0BCD: "uni0BCD"}),
            ("ksha dead next to ka/virama/ssa, parts bind",
             [KA + VIR + "\u0bb7", KA, VIR, "\u0bb7"],
             [".notdef", "_0B95_0BCD_0BB7", "uni0B95",
              "uni0BCD", "uni0BB7"],
             {0x0B95: "uni0B95", 0x0BCD: "uni0BCD",
              0x0BB7: "uni0BB7"}),
            ("ka+i-sign dead next to ka and i-sign, parts bind",
             [KA + ISIGN, KA, ISIGN],
             [".notdef", "_0B95_0BBF", "uni0B95", "uni0BBF"],
             {0x0B95: "uni0B95", 0x0BBF: "uni0BBF"}),
            ("ko dead next to ka/e-sign/aa-sign/o-sign",
             [KA + "\u0bca", KA, "\u0bc6", "\u0bbe",
              "\u0bca"],
             [".notdef", "_0B95_0BCA", "uni0B95", "uni0BC6",
              "uni0BBE", "uni0BCA"],
             {0x0B95: "uni0B95", 0x0BC6: "uni0BC6",
              0x0BBE: "uni0BBE", 0x0BCA: "uni0BCA"}),
            ("sri dead next to sa/virama/ra/ii-sign",
             ["\u0bb8" + VIR + RA + "\u0bc0", "\u0bb8", VIR,
              RA, "\u0bc0"],
             [".notdef", "_0BB8_0BCD_0BB0_0BC0", "uni0BB8",
              "uni0BCD", "uni0BB0", "uni0BC0"],
             {0x0BB8: "uni0BB8", 0x0BCD: "uni0BCD",
              0x0BB0: "uni0BB0", 0x0BC0: "uni0BC0"}),
            ("akh+ka dead next to akh and ka, parts bind",
             ["\u0b83" + KA, "\u0b83", KA],
             [".notdef", "_0B83_0B95", "uni0B83", "uni0B95"],
             {0x0B83: "uni0B83", 0x0B95: "uni0B95"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")

    # Whole block binds literally (128 in two runs).
    for label, cps, first, last in (
            ("U+0B80..0BBF (64) bind",
             list(range(0x0B80, 0x0BC0)),
             (0x0B80, "uni0B80"), (0x0BBF, "uni0BBF")),
            ("U+0BC0..0BFF (64) bind",
             list(range(0x0BC0, 0x0C00)),
             (0x0BC0, "uni0BC0"), (0x0BFF, "uni0BFF"))):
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
    auto = [A, KA, ISIGN, VIR, RRA, "\u0be7", "\u0bf9"]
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
               ("uni0B85", "uni0B95", "uni0BBF", "uni0BCD",
                "uni0BB1", "uni0BE7", "uni0BF9")]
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
            ("U+0B85 alone", [A], (0, 0, 0, 0), (0, 0)),
            ("ka alone", [KA], (0, 0, 0, 0), (0, 0)),
            ("vowel sign i alone", [ISIGN], (0, 0, 0, 0), (0, 0)),
            ("virama alone", [VIR], (0, 0, 0, 0), (0, 0)),
            ("rra alone", [RRA], (0, 0, 0, 0), (0, 0)),
            ("digit one alone", ["\u0be7"], (0, 0, 0, 0), (0, 0)),
            ("rupee sign alone", ["\u0bf9"], (0, 0, 0, 0), (0, 0)),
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
    check("U+0B85 CapHeight accepted, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0, f"rc={rc}")
    rc, out, font = run_variant(
        replace_selector(A, "CapHeight", "Top"), outline)
    check("U+0B85 CapHeight replaces Extremes.Top, "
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
        check(f"{doc} mentions tamil example",
              "tamil-letters.tsharp" in text
              and "outline-tamil.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
