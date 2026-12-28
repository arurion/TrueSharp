#!/usr/bin/env python3
"""compiler163 system C: cherokee-letters example.

Pins the measured behaviour documented for
examples/cherokee-letters.tsharp (literal Ꭰ / Ꭱ / Ꭲ /
Ꭳ / Ꭴ / Ꭵ / Ꭶ, a / e / i / o / u / v / ga): the
example compiles warning-free and reads back with the
documented glyph order (uniXXXX post names), bboxes,
instruction lengths, hmtx, vertical metrics and no
GSUB/GPOS/GDEF/COLR/CPAL table; cmap Format 4 and 12
both bind the 8 documented codepoints and no small
letter comes along; case conversion (uppercase does
not bring the U+AB70.. small letters, a small letter
alone does not bind its uppercase partner, ye..mv
small letters live at U+13F8.. in the main block while
a..ya small letters live in the Supplement) and
syllable decomposition are not made (no GSUB/GPOS/
GDEF), the small / ka..gv / s / ye..mv forms bind
separately, sequence names (syllable pairs, combining
acute, ZWJ/ZWNJ) are dead while the parts and the
case pairs bind separately; no letter/script name,
bare transliteration, digit/currency name or uni/u
name binds, but mu / nu bind U+00B5 / U+03BD
(coexisting next to literal Ꮍ / Ꮔ), a/e/i/o/u/v/s and
A/E/I/O/U/V/S bind ASCII (coexisting next to the
literal Cherokee letters), zero..nine bind
U+0030..U+0039, period / comma / hyphen / asterisk /
bar / slash / brackets / parens / backslash / ellipsis
/ colon / question / exclam / quotedbl / quotesingle /
semicolon bind their ASCII / U+2026 codepoints, and
dollar / cent bind U+0024 / U+00A2 (all coexisting
next to literal Ꭰ where documented); uni13A0 declared
next to literal Ꭰ stops with TH050 while cherokeega
and ga coexist dead, suffixed literals bind nothing
and Ꭰ.alt coexists next to Ꭰ; the same literal twice
is TH050; the whole Cherokee block U+13A0..U+13FF
(96, unassigned gaps included) and Cherokee
Supplement U+AB70..U+ABBF (80) bind literally in two
runs each, and no advance is automatic (small letters
included); ZWSP/ZWNJ/ZWJ bind only as literal
characters; OS/2 ulUnicodeRange 0x1 and
ulCodePageRange 0 split as Ꭰ (and ꭰ / Ᏸ / ᏸ / Ꮝ / ꮝ)
alone 0/0, space alone 0x1/0, Latin A / a alone
0x1/0x20000001; omitting metrics() drops only the
asymmetric Ꭶ 1200 -> 1170, advance 4096 warns TH202
and 700 warns TH201 + TH202 but both build; Baseline
is accepted on Ꭰ / Ꭱ / Ꭳ / Ꭴ / Ꭵ / Ꭶ (replacing
Extremes.Bottom, Ꭱ and Ꭵ despite their 280 / -400
parts) but TH004 on Ꭲ; CapHeight is accepted only on
Ꭰ (top 1740 = head.yMax, replacing Extremes.Top,
sCapHeight stays 0) and TH004 on the rest at top
1580; XHeight / Descender are TH004 on all seven
(Descender including Ꭵ at -400); HorizontalBar.Middle
is accepted on Ꭵ / Ꭶ (replacing Extremes.Bottom),
TH068 on Ꭰ / Ꭱ / Ꭲ and TH004 on Ꭳ / Ꭴ;
VerticalPair.Leftmost is accepted on all seven and
replacing Extremes.Left works on all seven; and the
examples/ file list, setup.py EXAMPLES and
MANIFEST.in examples entries agree mechanically
(checked with no generated file left in examples/).

Counts here are this suite only.  Not a GA/freeze/
completion declaration; beta2 maintenance mode, version
unchanged.  Shaper behaviour (case conversion and case
folding, syllable decomposition or joining,
combining-acute placement, ZWJ / ZWNJ handling,
fallback) and rasterizer rendering are not verified
by this suite.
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
EXAMPLE = ROOT / "examples" / "cherokee-letters.tsharp"
OUTLINE = ROOT / "examples" / "outline-cherokee.json"
RESULTS = []
GLYPHS = ["Ꭰ", "Ꭱ", "Ꭲ", "Ꭳ", "Ꭴ", "Ꭵ", "Ꭶ"]
POST = ["uni13A0", "uni13A1", "uni13A2", "uni13A3",
        "uni13A4", "uni13A5", "uni13A6"]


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
    shape = outline["glyphs"]["Ꭲ"]
    return {"unitsPerEm": 2048,
            "glyphs": {n: copy.deepcopy(shape) for n in names}}



def main():
    src = EXAMPLE.read_text(encoding="utf-8")
    code = src[src.index('metrics("Ꭰ")'):]
    outline = json.loads(OUTLINE.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "cherokee.ttf"
        r = run_cli(EXAMPLE, OUTLINE, out)
        check("cherokee example compiles warning-free",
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
                     **{0x13A0 + i: f"uni{0x13A0 + i:04X}"
                        for i in range(7)}}
    by_fmt = cmap_by_format(font)
    check("Format 4 and 12 both bind the 8 codepoints "
          "(no small letters come along)",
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
    check("1488 bytes, overall checksum 0xB1B0AFBA",
          font["bytes"] == 1488
          and font["checksum"] == 0xB1B0AFBA,
          f"{font['checksum']:#010x} bytes={font['bytes']}")

    # Omitting metrics(): only asymmetric Ꭶ drops.
    no_metrics = re.sub(r'metrics\("[^"]+"\) \{[^}]*\}\n',
                        "", code)
    rc, out, font = run_variant(no_metrics, outline)
    check("no metrics: Ꭶ 1200->1170, rest reproduced",
          rc == 0 and "warning" not in out.lower()
          and font["hmtx"]["uni13A6"] == (1170, 200)
          and font["hmtx"]["uni13A0"] == (1200, 200)
          and font["hmtx"]["uni13A5"] == (1200, 200)
          and font["hmtx"]["space"] == (512, 0),
          f"rc={rc}")

    for value, codes in (("4096", ("TH202",)),
                         ("700", ("TH201", "TH202"))):
        old = 'metrics("Ꭶ") {\n  advance = 1200'
        assert code.count(old) == 1
        variant = code.replace(
            old, f'metrics("Ꭶ") {{\n  advance = {value}', 1)
        rc, out, font = run_variant(variant, outline)
        check(f"Ꭶ advance {value} (rsb 230) -> "
              f"{'+'.join(codes)} but builds",
              rc == 0 and all(c in out for c in codes)
              and font["hmtx"]["uni13A6"] == (int(value), 200),
              f"rc={rc}")

    # No letter/script/transliteration/digit/currency/uni
    # name binds.  (mu / nu are the exceptions below: they
    # bind U+00B5 / U+03BD.)
    dead_batches = (
        ("letter/script names bind nothing",
         "cherokeea cherokeee cherokeei cherokeeo cherokeeu "
         "cherokeev cherokeega cherokeeka cherokeesmallga "
         "smallga letterga ga-cherokee cherokee-ga gacherokee "
         "cherokee tsalagi cherokeeletterga CherokeeGa "
         "CHEROKEEGA cherokeesyllabary sequoyah "
         "cherokeesmallletterga smallletterga".split()),
        ("bare transliterations bind nothing (mu/nu aside)",
         "ga ka ge gi go gu gv ha he hi ho hu hv la le li lo "
         "lu lv ma me mi mo na hna nah ne ni no nv qua que "
         "qui quo quu quv sa se si so su sv da ta de te di ti "
         "do du dv dla tla tle tli tlo tlu tlv tsa tse tsi "
         "tso tsu tsv wa we wi wo wu wv ya ye yi yo yu yv "
         "mv".split()),
        ("digit/currency/uni names bind nothing",
         "cherokeedigitzero digitzero cherokeezero numberten "
         "numberhundred rupee rupees cents dollars apostrophe "
         "uni13A0 "
         "u13A0 uni13A6 uniAB70 uniAB76 uni13F8 uni13CD "
         "uni13F5".split()),
    )
    for label, names in dead_batches:
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and cmap_by_format(font).get(4) == {}
              and cmap_by_format(font).get(12) == {},
              f"rc={rc}")

    # But singles/digits/punctuation/mu/nu/dollar/cent
    # bind elsewhere.
    singles = ["a", "e", "i", "o", "u", "v", "s"]
    rc, out, font = run_variant(
        named_src(singles), named_outline(outline, singles))
    check("a/e/i/o/u/v/s bind ASCII, not Cherokee",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef"] + singles
          and cmap_by_format(font).get(4) == {
              ord(c): c for c in singles}
          and cmap_by_format(font).get(12) == {
              ord(c): c for c in singles},
          f"rc={rc}")
    uppers = ["A", "E", "I", "O", "U", "V", "S"]
    rc, out, font = run_variant(
        named_src(uppers), named_outline(outline, uppers))
    check("A/E/I/O/U/V/S bind ASCII, not Cherokee",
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
    rc, out, font = run_variant(
        named_src(["mu", "nu"]),
        named_outline(outline, ["mu", "nu"]))
    check("mu binds U+00B5, nu binds U+03BD",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "mu", "nu"]
          and cmap_by_format(font).get(4) == {
              0x00B5: "mu", 0x03BD: "nu"}
          and cmap_by_format(font).get(12) == {
              0x00B5: "mu", 0x03BD: "nu"},
          f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["dollar", "cent"]),
        named_outline(outline, ["dollar", "cent"]))
    check("dollar binds U+0024, cent binds U+00A2",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "dollar", "cent"]
          and cmap_by_format(font).get(4) == {
              0x0024: "dollar", 0x00A2: "cent"}
          and cmap_by_format(font).get(12) == {
              0x0024: "dollar", 0x00A2: "cent"},
          f"rc={rc}")
    for label, names, order, cmap in (
            ("a coexists next to literal ꭰ (U+0061+U+AB70)",
             ["a", "ꭰ"], [".notdef", "a", "uniAB70"],
             {0x0061: "a", 0xAB70: "uniAB70"}),
            ("a coexists next to literal Ꭰ (U+0061+U+13A0)",
             ["a", "Ꭰ"], [".notdef", "a", "uni13A0"],
             {0x0061: "a", 0x13A0: "uni13A0"}),
            ("A coexists next to literal Ꭰ (U+0041+U+13A0)",
             ["A", "Ꭰ"], [".notdef", "A", "uni13A0"],
             {0x0041: "A", 0x13A0: "uni13A0"}),
            ("v coexists next to literal Ꭵ",
             ["v", "Ꭵ"], [".notdef", "v", "uni13A5"],
             {0x0076: "v", 0x13A5: "uni13A5"}),
            ("v coexists next to literal ꭵ",
             ["v", "ꭵ"], [".notdef", "v", "uniAB75"],
             {0x0076: "v", 0xAB75: "uniAB75"}),
            ("s coexists next to literal Ꮝ",
             ["s", "Ꮝ"], [".notdef", "s", "uni13CD"],
             {0x0073: "s", 0x13CD: "uni13CD"}),
            ("s coexists next to literal ꮝ",
             ["s", "ꮝ"], [".notdef", "s", "uniAB9D"],
             {0x0073: "s", 0xAB9D: "uniAB9D"}),
            ("dollar coexists next to literal Ꭰ",
             ["dollar", "Ꭰ"],
             [".notdef", "dollar", "uni13A0"],
             {0x0024: "dollar", 0x13A0: "uni13A0"}),
            ("cent coexists next to literal Ꭰ",
             ["cent", "Ꭰ"], [".notdef", "cent", "uni13A0"],
             {0x00A2: "cent", 0x13A0: "uni13A0"}),
            ("zero coexists next to literal Ꭰ",
             ["zero", "Ꭰ"], [".notdef", "zero", "uni13A0"],
             {0x0030: "zero", 0x13A0: "uni13A0"}),
            ("period coexists next to literal Ꭰ",
             ["period", "Ꭰ"],
             [".notdef", "period", "uni13A0"],
             {0x002E: "period", 0x13A0: "uni13A0"}),
            ("mu coexists next to literal Ꮍ",
             ["mu", "Ꮍ"], [".notdef", "mu", "uni13BD"],
             {0x00B5: "mu", 0x13BD: "uni13BD"}),
            ("nu coexists next to literal Ꮔ",
             ["nu", "Ꮔ"], [".notdef", "nu", "uni13C4"],
             {0x03BD: "nu", 0x13C4: "uni13C4"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")

    rc, out, _ = run_variant(
        named_src(["uni13A0", "Ꭰ"]),
        named_outline(outline, ["uni13A0", "Ꭰ"]))
    check("uni13A0 + literal Ꭰ -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")
    for dead in ("cherokeega", "ga"):
        rc, out, font = run_variant(
            named_src([dead, "Ꭶ"]),
            named_outline(outline, [dead, "Ꭶ"]))
        check(f"{dead} dead next to literal Ꭶ",
              rc == 0 and "warning" not in out.lower()
              and font["order"] == [".notdef", dead, "uni13A6"]
              and cmap_by_format(font).get(4) == {0x13A6: "uni13A6"},
              f"rc={rc}")
    suffixed = ["Ꭰ.alt", "Ꭰ.smcp", "Ꭰ.case", "Ꭰ.sups",
                "Ꭰ.init", "Ꭶ.alt", "ꭰ.alt"]
    rc, out, font = run_variant(
        named_src(suffixed), named_outline(outline, suffixed))
    check("suffixed literals bind nothing, _13A0.alt posts",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_13A0.alt",
                                "_13A0.smcp", "_13A0.case",
                                "_13A0.sups", "_13A0.init",
                                "_13A6.alt", "_AB70.alt"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["Ꭰ.alt", "Ꭰ"]),
        named_outline(outline, ["Ꭰ.alt", "Ꭰ"]))
    check("Ꭰ.alt dead next to literal Ꭰ",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_13A0.alt",
                                "uni13A0"]
          and cmap_by_format(font).get(4) == {0x13A0: "uni13A0"},
          f"rc={rc}")
    rc, out, _ = run_variant(
        named_src(["Ꭰ", "Ꭰ"]), named_outline(outline, ["Ꭰ"]))
    check("same literal twice -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")

    # Other forms bind separately; sequences dead.
    others = list("ᎠᎡꭰꭱꭲꭳꭴꭵꭶᎧᎨᎩᎪᎫᎬᏍꮝᏰᏱᏲᏳᏴᏵᏸᏹᏺᏻᏼᏽ")
    rc, out, font = run_variant(
        named_src(others), named_outline(outline, others))
    check("Ꭰ/Ꭱ/ꭰ..ꭶ/Ꭷ..Ꭼ/Ꮝ/ꮝ/Ᏸ..Ᏽ/ᏸ..ᏽ bind separately",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef"] + [
              f"uni{ord(c):04X}" for c in others]
          and cmap_by_format(font).get(4) == {
              ord(c): f"uni{ord(c):04X}" for c in others},
          f"rc={rc}")
    sequences = ["ᎠᎡ", "ᎦᎠ", "Ꭶꭰ", "ꭶꭰ", "Ꭰ\u0301",
                 "Ꭶ\u0301", "Ꭰ\u200dᎡ", "ᎦᎦ", "ꭰꭱ",
                 "ᏍᎠ", "ᎧᎠ", "Ꭰ\u200cᎡ"]
    rc, out, font = run_variant(
        named_src(sequences),
        named_outline(outline, sequences))
    check("sequence names bind nothing",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef"] + [
              "_13A0_13A1", "_13A6_13A0", "_13A6_AB70",
              "_AB76_AB70", "_13A0_0301", "_13A6_0301",
              "_13A0_200D_13A1", "_13A6_13A6", "_AB70_AB71",
              "_13CD_13A0", "_13A7_13A0", "_13A0_200C_13A1"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    for label, names, order, cmap in (
            ("ᎦᎠ dead next to Ꭶ and Ꭰ, parts bind",
             ["ᎦᎠ", "Ꭶ", "Ꭰ"],
             [".notdef", "_13A6_13A0", "uni13A6", "uni13A0"],
             {0x13A0: "uni13A0", 0x13A6: "uni13A6"}),
            ("Ꭰ+acute dead next to Ꭰ and acute, parts bind",
             ["Ꭰ\u0301", "Ꭰ", "\u0301"],
             [".notdef", "_13A0_0301", "uni13A0", "uni0301"],
             {0x0301: "uni0301", 0x13A0: "uni13A0"}),
            ("small ꭶ and Ꭶ coexist, both bind",
             ["ꭶ", "Ꭶ"], [".notdef", "uniAB76", "uni13A6"],
             {0x13A6: "uni13A6", 0xAB76: "uniAB76"}),
            ("small ꭰ and Ꭰ coexist, both bind",
             ["ꭰ", "Ꭰ"], [".notdef", "uniAB70", "uni13A0"],
             {0x13A0: "uni13A0", 0xAB70: "uniAB70"}),
            ("small ᏸ and Ᏸ coexist, both bind",
             ["ᏸ", "Ᏸ"], [".notdef", "uni13F8", "uni13F0"],
             {0x13F0: "uni13F0", 0x13F8: "uni13F8"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")

    # Both blocks bind literally (96 + 80 in two runs
    # each; unassigned gaps in U+13A0..U+13FF bind too).
    for label, cps, first, last in (
            ("U+13A0..13CF (48) bind",
             list(range(0x13A0, 0x13D0)),
             (0x13A0, "uni13A0"), (0x13CF, "uni13CF")),
            ("U+13D0..13FF (48) bind",
             list(range(0x13D0, 0x1400)),
             (0x13D0, "uni13D0"), (0x13FF, "uni13FF")),
            ("U+AB70..AB97 (40) bind",
             list(range(0xAB70, 0xAB98)),
             (0xAB70, "uniAB70"), (0xAB97, "uniAB97")),
            ("U+AB98..ABBF (40) bind",
             list(range(0xAB98, 0xABC0)),
             (0xAB98, "uniAB98"), (0xABBF, "uniABBF"))):
        names = [chr(cp) for cp in cps]
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        cmap = cmap_by_format(font).get(4, {}) if font else {}
        check(label,
              rc == 0 and len(cmap) == len(names)
              and cmap.get(first[0]) == first[1]
              and cmap.get(last[0]) == last[1],
              f"rc={rc} cmap={len(cmap)}")
    # No automatic advance, small letters included.
    auto = ["Ꭰ", "ꭰ", "Ꭶ", "ꭶ", "Ᏸ", "ᏸ", "Ꮝ", "ꮝ"]
    rect = {"contours": [[
        {"x": 150, "y": 0, "onCurve": True},
        {"x": 950, "y": 0, "onCurve": True},
        {"x": 950, "y": 700, "onCurve": True},
        {"x": 150, "y": 700, "onCurve": True}]]}
    rc, out, font = run_variant(
        named_src(auto),
        {"unitsPerEm": 2048,
         "glyphs": {n: copy.deepcopy(rect) for n in auto}})
    check("advance is not automatic (1100, small too)",
          rc == 0 and "warning" not in out.lower()
          and [font["hmtx"][g] for g in
               ("uni13A0", "uniAB70", "uni13A6", "uniAB76",
                "uni13F0", "uni13F8", "uni13CD", "uniAB9D")]
          == [(1100, 150)] * 8,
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

    # Range bits isolated; a single declaration also
    # proves the case partner does not come along.
    for label, names, ur, cp in (
            ("Ꭰ alone (no ꭰ)", ["Ꭰ"], (0, 0, 0, 0), (0, 0)),
            ("ꭰ alone (no Ꭰ)", ["ꭰ"], (0, 0, 0, 0), (0, 0)),
            ("Ᏸ alone", ["Ᏸ"], (0, 0, 0, 0), (0, 0)),
            ("ᏸ alone", ["ᏸ"], (0, 0, 0, 0), (0, 0)),
            ("Ꮝ alone", ["Ꮝ"], (0, 0, 0, 0), (0, 0)),
            ("ꮝ alone", ["ꮝ"], (0, 0, 0, 0), (0, 0)),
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

    for glyph in ("Ꭰ", "Ꭱ", "Ꭳ", "Ꭴ", "Ꭵ", "Ꭶ"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "Baseline"), outline)
        check(f"{glyph} Baseline accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        insert_selector("Ꭲ", "Baseline"), outline)
    check("Ꭲ Baseline -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        insert_selector("Ꭰ", "CapHeight"), outline)
    check("Ꭰ CapHeight accepted, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("Ꭱ", "Ꭲ", "Ꭳ", "Ꭴ", "Ꭵ", "Ꭶ"):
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
    for glyph in ("Ꭵ", "Ꭶ"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    for glyph in ("Ꭰ", "Ꭱ", "Ꭲ"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle -> TH068",
              rc == 1 and "TH068" in out, f"rc={rc}")
    for glyph in ("Ꭳ", "Ꭴ"):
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

    for glyph in ("Ꭰ", "Ꭱ", "Ꭳ", "Ꭴ", "Ꭵ", "Ꭶ"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "Baseline", "Bottom"),
            outline)
        check(f"{glyph} Baseline replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        replace_selector("Ꭲ", "Baseline", "Bottom"), outline)
    check("Ꭲ Baseline replacing Extremes.Bottom -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        replace_selector("Ꭰ", "CapHeight", "Top"), outline)
    check("Ꭰ CapHeight replaces Extremes.Top, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("Ꭵ", "Ꭶ"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "HorizontalBar.Middle",
                             "Bottom"),
            outline)
        check(f"{glyph} HorizontalBar replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    for glyph, diag in (("Ꭰ", "TH068"), ("Ꭱ", "TH068"),
                        ("Ꭲ", "TH068"), ("Ꭳ", "TH004"),
                        ("Ꭴ", "TH004")):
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
        check(f"{doc} mentions cherokee example",
              "cherokee-letters.tsharp" in text
              and "outline-cherokee.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
