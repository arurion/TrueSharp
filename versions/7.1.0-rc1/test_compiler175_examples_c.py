#!/usr/bin/env python3
"""compiler175 system C: tifinagh-letters example.

Pins the measured behaviour documented for
examples/tifinagh-letters.tsharp (literal U+2D30 / U+2D31 /
U+2D33 / U+2D3B / U+2D49 / U+2D70 / U+2D7F, letter ya /
letter yab / letter yag / letter yey / letter yi /
separator mark / consonant joiner): warning-free
1592-byte output, glyph order (uniXXXX post names),
bboxes, instruction lengths, hmtx, vertical metrics, no
GSUB/GPOS/GDEF/COLR/CPAL; cmap Format 4 and 12 both bind
the 8 documented codepoints; consonant joining, separator
handling and ligature shaping are not made (no GSUB/GPOS/
GDEF), other letters bind separately, sequence names are
dead while parts bind separately; no letter/script name,
mark/joiner name, multi-letter transliteration, digit/
currency name or uni/u name binds, but single
transliteration letters bind ASCII, zero..nine bind
U+0030..U+0039, alpha/beta/lambda/nu/pi/omega bind
Greek, mu binds U+00B5, aleph binds U+2135, space binds
U+0020 (not U+2D70), colon/plus bind U+003A/U+002B (not
the separator mark), and punctuation and currency names
bind elsewhere, coexisting next to literal Tifinagh
glyphs where documented; uni2D30 next to literal U+2D30
stops with TH050 while ya, separatormark and
consonantjoiner coexist dead, suffixed literals bind
nothing, same literal twice is TH050; the whole Tifinagh
block U+2D30..U+2D7F (80, unassigned gaps included) binds
literally, and no advance is automatic (separator mark
and consonant joiner included); ZWSP/ZWNJ/ZWJ bind only
as literals; OS/2 range bits split as documented;
omitting metrics() drops only asymmetric U+2D3B
1200 -> 1160, advance 4096 warns TH202 and 700 warns
TH201 + TH202 but both build; Baseline/CapHeight/
XHeight/Descender/HorizontalBar/VerticalPair acceptance
follows the geometry as documented; and examples/,
setup.py EXAMPLES and MANIFEST.in agree mechanically.

Counts here are this suite only.  Not a GA/freeze/
completion declaration; beta2 maintenance mode, version
unchanged.  Shaper behaviour (consonant joining,
separator handling, labialization-mark placement,
ligature shaping, ZWJ/ZWNJ control, combining-acute
placement, fallback) and rasterizer rendering are not
verified by this suite.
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
EXAMPLE = ROOT / "examples" / "tifinagh-letters.tsharp"
OUTLINE = ROOT / "examples" / "outline-tifinagh.json"
RESULTS = []
YA = "\u2d30"; YB = "\u2d31"; YG = "\u2d33"; YE = "\u2d3b"
YI = "\u2d49"; SEP = "\u2d70"; JOIN = "\u2d7f"
GLYPHS = [YA, YB, YG, YE, YI, SEP, JOIN]
POST = ["uni2D30", "uni2D31", "uni2D33", "uni2D3B",
        "uni2D49", "uni2D70", "uni2D7F"]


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
    shape = outline["glyphs"][YA]
    return {"unitsPerEm": 2048,
            "glyphs": {n: copy.deepcopy(shape) for n in names}}


def main():
    src = EXAMPLE.read_text(encoding="utf-8")
    code = src[src.index(f'\nmetrics("{YA}")') + 1:]
    outline = json.loads(OUTLINE.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "tifinagh.ttf"
        r = run_cli(EXAMPLE, OUTLINE, out)
        check("tifinagh example compiles warning-free",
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
    check("hmtx (separator/joiner also 1200)",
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
    check("1592 bytes, overall checksum 0xB1B0AFBA",
          font["bytes"] == 1592
          and font["checksum"] == 0xB1B0AFBA,
          f"{font['checksum']:#010x} bytes={font['bytes']}")

    # Omitting metrics(): only asymmetric YE drops.
    no_metrics = re.sub(r'metrics\("[^"]+"\) \{[^}]*\}\n',
                        "", code)
    rc, out, font = run_variant(no_metrics, outline)
    check("no metrics: YE 1200->1160, rest reproduced",
          rc == 0 and "warning" not in out.lower()
          and font["hmtx"]["uni2D3B"] == (1160, 200)
          and font["hmtx"]["uni2D30"] == (1200, 200)
          and font["hmtx"]["uni2D7F"] == (1200, 200)
          and font["hmtx"]["space"] == (512, 0),
          f"rc={rc}")
    for value, codes in (("4096", ("TH202",)),
                         ("700", ("TH201", "TH202"))):
        old = f'metrics("{YE}") {{\n  advance = 1200'
        assert code.count(old) == 1
        variant = code.replace(
            old, f'metrics("{YE}") {{\n  advance = {value}', 1)
        rc, out, font = run_variant(variant, outline)
        check(f"YE advance {value} (rsb 240) -> "
              f"{'+'.join(codes)} but builds",
              rc == 0 and all(c in out for c in codes)
              and font["hmtx"]["uni2D3B"] == (int(value), 200),
              f"rc={rc}")

    # Dead names (single letters/mu/space aside: they bind).
    dead_batches = (
        ("letter names bind nothing",
         "tifinaghya ya yab yabh yag yaghh yaj yad yadh "
         "yadd yaddh yey yaf yak yakhh yah yahh yaa yakh "
         "yaq yi yazh yal yam yan yap yu yar yarr yagh yas "
         "yass yash yat yath yach yatt yav yaw yay yaz "
         "yazz ye yo".split()),
        ("script/mark/joiner names bind nothing",
         "tifinagh tifinaghletterya letterya separatormark "
         "consonantjoiner joiner separator labializationmark "
         "modifierletterlabializationmark berber amazigh "
         "tuareg ahaggar ayer tawellemet berberacademy "
         "academy labialization modifier punctuation "
         "ligature joining".split()),
        ("multi-letter transliterations bind nothing",
         "gh kh zh sh ch tt ss rr dd tifinaghletters".split()),
        ("digit/currency/uni names bind nothing",
         "uni2D30 uni2D31 uni2D33 uni2D3B uni2D49 uni2D70 "
         "uni2D7F u2d30 digitone onetifinagh pound pounds "
         "cents dollars dirham dinar".split()),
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
            ("a/b/g/d/e/f/k/h/q/i/l/m/n/p/r/s/t/v/w/y/z ASCII",
             list("abgdefkhqilmnprstvwyz"),
             {ord(c): c for c in "abgdefkhqilmnprstvwyz"}),
            ("A/B/G/D/E/I/K/L/M/N/P/R/S/T/V/Y/Z bind ASCII",
             list("ABGDEIKLMNPRSTVYZ"),
             {ord(c): c for c in "ABGDEIKLMNPRSTVYZ"}),
            ("zero..nine bind U+0030..U+0039",
             ["zero", "one", "two", "three", "four", "five",
              "six", "seven", "eight", "nine"],
             {0x30 + i: n for i, n in enumerate(
                 ["zero", "one", "two", "three", "four",
                  "five", "six", "seven", "eight", "nine"])}),
            ("space/period/comma/colon/plus/etc bind elsewhere",
             ["space", "period", "comma", "hyphen",
              "asterisk", "bar", "slash", "bracketleft",
              "bracketright", "parenleft", "parenright",
              "backslash", "ellipsis", "colon", "question",
              "exclam", "quotedbl", "quotesingle",
              "quoteleft", "quoteright", "semicolon",
              "underscore", "plus", "equal", "numbersign",
              "percent", "ampersand", "at"],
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
              0x003B: "semicolon", 0x005F: "underscore",
              0x002B: "plus", 0x003D: "equal",
              0x0023: "numbersign", 0x0025: "percent",
              0x0026: "ampersand", 0x0040: "at"}),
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
            ("space coexists next to literal separator mark",
             ["space", SEP], [".notdef", "space", "uni2D70"],
             {0x0020: "space", 0x2D70: "uni2D70"}),
            ("a coexists next to literal ya",
             ["a", YA], [".notdef", "a", "uni2D30"],
             {0x0061: "a", 0x2D30: "uni2D30"}),
            ("b coexists next to literal yab",
             ["b", YB], [".notdef", "b", "uni2D31"],
             {0x0062: "b", 0x2D31: "uni2D31"}),
            ("g coexists next to literal yag",
             ["g", YG], [".notdef", "g", "uni2D33"],
             {0x0067: "g", 0x2D33: "uni2D33"}),
            ("e coexists next to literal yey",
             ["e", YE], [".notdef", "e", "uni2D3B"],
             {0x0065: "e", 0x2D3B: "uni2D3B"}),
            ("i coexists next to literal yi",
             ["i", YI], [".notdef", "i", "uni2D49"],
             {0x0069: "i", 0x2D49: "uni2D49"}),
            ("colon coexists next to separator mark",
             ["colon", SEP], [".notdef", "colon", "uni2D70"],
             {0x003A: "colon", 0x2D70: "uni2D70"}),
            ("plus coexists next to separator mark",
             ["plus", SEP], [".notdef", "plus", "uni2D70"],
             {0x002B: "plus", 0x2D70: "uni2D70"}),
            ("mu coexists next to literal yam",
             ["mu", "\u2d4e"],
             [".notdef", "mu", "uni2D4E"],
             {0x00B5: "mu", 0x2D4E: "uni2D4E"}),
            ("alpha coexists next to literal ya",
             ["alpha", YA], [".notdef", "alpha", "uni2D30"],
             {0x03B1: "alpha", 0x2D30: "uni2D30"}),
            ("dollar coexists next to literal yab",
             ["dollar", YB],
             [".notdef", "dollar", "uni2D31"],
             {0x0024: "dollar", 0x2D31: "uni2D31"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")

    rc, out, _ = run_variant(
        named_src(["uni2D30", YA]),
        named_outline(outline, ["uni2D30", YA]))
    check("uni2D30 + literal U+2D30 -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")
    for dead, lit, post in (("ya", YA, "uni2D30"),
                            ("separatormark", SEP, "uni2D70"),
                            ("consonantjoiner", JOIN, "uni2D7F")):
        rc, out, font = run_variant(
            named_src([dead, lit]),
            named_outline(outline, [dead, lit]))
        check(f"{dead} dead next to literal {post}",
              rc == 0 and "warning" not in out.lower()
              and font["order"] == [".notdef", dead, post]
              and cmap_by_format(font).get(4) == {ord(lit): post},
              f"rc={rc}")
    suffixed = [YA + ".alt", YA + ".init", YB + ".alt",
                YG + ".alt", YE + ".alt", YI + ".alt",
                SEP + ".alt", JOIN + ".alt", YB + ".vert"]
    rc, out, font = run_variant(
        named_src(suffixed), named_outline(outline, suffixed))
    check("suffixed literals bind nothing, _2D30.alt posts",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_2D30.alt",
                                "_2D30.init", "_2D31.alt",
                                "_2D33.alt", "_2D3B.alt",
                                "_2D49.alt", "_2D70.alt",
                                "_2D7F.alt", "_2D31.vert"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    rc, out, font = run_variant(
        named_src([YB + ".vert", YB]),
        named_outline(outline, [YB + ".vert", YB]))
    check("yab.vert dead next to literal yab",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_2D31.vert",
                                "uni2D31"]
          and cmap_by_format(font).get(4) == {0x2D31: "uni2D31"},
          f"rc={rc}")
    rc, out, _ = run_variant(
        named_src([YA, YA]), named_outline(outline, [YA]))
    check("same literal twice -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")

    # Other letters bind separately; sequences dead.
    assigned = (list(range(0x2D30, 0x2D68))
                + [0x2D6F, 0x2D70, 0x2D7F])
    others = [chr(cp) for cp in assigned
              if chr(cp) not in GLYPHS]
    rc, out, font = run_variant(
        named_src(others), named_outline(outline, others))
    check("other Tifinagh letters bind separately (52)",
          rc == 0 and "warning" not in out.lower()
          and len(others) == 52
          and font["order"] == [".notdef"] + [
              f"uni{ord(c):04X}" for c in others]
          and cmap_by_format(font).get(4) == {
              ord(c): f"uni{ord(c):04X}" for c in others},
          f"rc={rc}")
    sequences = [YB + JOIN + YG, YB + YG, YA + YB, YB + YA,
                 YI + "\u2d53", YB + YB, YB + JOIN,
                 YB + "\u200d", YB + "\u200c" + YG,
                 YB + "\u0301", SEP + YB, YB + SEP,
                 YE + YI, YA + "\u2d66", YB + "\u2d4e",
                 YI + "\u2d67", SEP + JOIN, JOIN + YB,
                 YB + "\u2d6f", "\u2d6f" + YB, YA + YA,
                 YB + "\u2d63", YB + JOIN + YG + SEP,
                 YI + "\u2d53\u2d54"]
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
            ("yab+joiner+yag dead next to its parts",
             [YB + JOIN + YG, YB, JOIN, YG],
             [".notdef", "_2D31_2D7F_2D33", "uni2D31",
              "uni2D7F", "uni2D33"],
             {0x2D31: "uni2D31", 0x2D7F: "uni2D7F",
              0x2D33: "uni2D33"}),
            ("separator+yab dead next to its parts",
             [SEP + YB, SEP, YB],
             [".notdef", "_2D70_2D31", "uni2D70", "uni2D31"],
             {0x2D70: "uni2D70", 0x2D31: "uni2D31"}),
            ("yab+separator dead next to its parts",
             [YB + SEP, YB, SEP],
             [".notdef", "_2D31_2D70", "uni2D31", "uni2D70"],
             {0x2D31: "uni2D31", 0x2D70: "uni2D70"}),
            ("yab+yag dead next to yab and yag",
             [YB + YG, YB, YG],
             [".notdef", "_2D31_2D33", "uni2D31", "uni2D33"],
             {0x2D31: "uni2D31", 0x2D33: "uni2D33"}),
            ("yi+yu dead next to yi and yu",
             [YI + "\u2d53", YI, "\u2d53"],
             [".notdef", "_2D49_2D53", "uni2D49", "uni2D53"],
             {0x2D49: "uni2D49", 0x2D53: "uni2D53"}),
            ("yab+ZWJ dead next to yab and ZWJ",
             [YB + "\u200d", YB, "\u200d"],
             [".notdef", "_2D31_200D", "uni2D31", "uni200D"],
             {0x2D31: "uni2D31", 0x200d: "uni200D"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")

    # Whole block binds literally (80 in one run).
    names = [chr(cp) for cp in range(0x2D30, 0x2D80)]
    rc, out, font = run_variant(
        named_src(names), named_outline(outline, names))
    cmap = cmap_by_format(font).get(4, {}) if font else {}
    check("U+2D30..2D7F (80) bind",
          rc == 0 and len(cmap) == 80
          and cmap.get(0x2D30) == "uni2D30"
          and cmap.get(0x2D7F) == "uni2D7F",
          f"rc={rc} cmap={len(cmap)}")
    # No automatic advance, separator/joiner included.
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
            ("U+2D30 alone", [YA], (0, 0, 0, 0), (0, 0)),
            ("yab alone", [YB], (0, 0, 0, 0), (0, 0)),
            ("yag alone", [YG], (0, 0, 0, 0), (0, 0)),
            ("yey alone", [YE], (0, 0, 0, 0), (0, 0)),
            ("yi alone", [YI], (0, 0, 0, 0), (0, 0)),
            ("separator mark alone", [SEP],
             (0, 0, 0, 0), (0, 0)),
            ("consonant joiner alone", [JOIN],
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

    for glyph in (YB, YG, YE, YI, SEP, JOIN):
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
        insert_selector(YA, "Baseline"), outline)
    check("ya Baseline -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, _ = run_variant(
        replace_selector(YA, "Baseline", "Bottom"), outline)
    check("ya Baseline replacing Extremes.Bottom "
          "-> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        insert_selector(YB, "CapHeight"), outline)
    check("U+2D31 CapHeight accepted, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0, f"rc={rc}")
    rc, out, font = run_variant(
        replace_selector(YB, "CapHeight", "Top"), outline)
    check("U+2D31 CapHeight replaces Extremes.Top, "
          "sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0, f"rc={rc}")
    for glyph in (YA, YG, YE, YI, SEP, JOIN):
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
    for glyph in (YE, JOIN):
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
    for glyph, diag in ((YA, "TH068"), (YB, "TH068"),
                        (YG, "TH068"), (YI, "TH004"),
                        (SEP, "TH004")):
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
        check(f"{doc} mentions tifinagh example",
              "tifinagh-letters.tsharp" in text
              and "outline-tifinagh.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
