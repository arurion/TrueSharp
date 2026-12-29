#!/usr/bin/env python3
"""compiler173 system C: nko-letters example.

Pins the measured behaviour documented for
examples/nko-letters.tsharp (literal U+07CA / U+07D3 /
U+07DE / U+07DF / U+07EB / U+07F2 / U+07F4, letter a /
ba / ka / la / combining short high tone / combining
nasalization mark / high tone apostrophe):
warning-free 1592-byte output, glyph order (uniXXXX post
names), bboxes, instruction lengths, hmtx, vertical
metrics, no GSUB/GPOS/GDEF/COLR/CPAL; cmap Format 4 and
12 both bind the 8 documented codepoints; joining-form
selection, tone/nasalization mark placement and ligature
shaping are not made (no GSUB/GPOS/GDEF), other letters
and marks bind separately, sequence names are dead while
parts bind separately; no letter/script name, tone/mark
name, bare transliteration, digit/currency name or uni/u
name binds, but a/e/i/o/u, A/E/I/O/U and n/N bind ASCII,
zero..nine bind U+0030..U+0039, alpha/nu/pi/omega bind
Greek, mu binds U+00B5, aleph binds U+2135, comma/exclam
bind U+002C/U+0021, franc binds U+20A3, and punctuation
and currency names bind elsewhere, coexisting next to
literal NKo glyphs where documented; uni07CA next to
literal U+07CA stops with TH050 while nkoa, ba and
shorthightone coexist dead, suffixed literals bind
nothing, same literal twice is TH050; the whole NKo
block U+07C0..U+07FF (64, unassigned gaps included)
binds literally in two runs, and no advance is automatic
(combining marks included); ZWSP/ZWNJ/ZWJ bind only as
literals; OS/2 range bits split as documented; omitting
metrics() drops only asymmetric U+07DF 1200 -> 1160,
advance 4096 warns TH202 and 700 warns TH201 + TH202 but
both build; Baseline/CapHeight/XHeight/Descender/
HorizontalBar/VerticalPair acceptance follows the
geometry as documented; and examples/, setup.py EXAMPLES
and MANIFEST.in agree mechanically.

Counts here are this suite only.  Not a GA/freeze/
completion declaration; beta2 maintenance mode, version
unchanged.  Shaper behaviour (joining-form selection,
tone/nasalization mark placement, high tone apostrophe /
lajanyalan / dantayalan handling, ligature shaping,
ZWJ/ZWNJ control, RTL reordering, combining-acute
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
EXAMPLE = ROOT / "examples" / "nko-letters.tsharp"
OUTLINE = ROOT / "examples" / "outline-nko.json"
RESULTS = []
A = "\u07ca"; BA = "\u07d3"; KA = "\u07de"; LA = "\u07df"
HT = "\u07eb"; NS = "\u07f2"; AP = "\u07f4"
GLYPHS = [A, BA, KA, LA, HT, NS, AP]
POST = ["uni07CA", "uni07D3", "uni07DE", "uni07DF",
        "uni07EB", "uni07F2", "uni07F4"]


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
        out = Path(td) / "nko.ttf"
        r = run_cli(EXAMPLE, OUTLINE, out)
        check("nko example compiles warning-free",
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
              (200, 320, 1000, 1560), (200, 0, 960, 1560),
              (200, 0, 1000, 1560), (200, 0, 1000, 1560),
              (200, -340, 1000, 1560)],
          f"{font['bbox']}")
    check("instruction lengths 26/26/14/14/26/14/14",
          [font["instr"][g] for g in POST]
          == [26, 26, 14, 14, 26, 14, 14],
          f"{font['instr']}")
    check("hmtx (combining marks also 1200)",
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

    # Omitting metrics(): only asymmetric LA drops.
    no_metrics = re.sub(r'metrics\("[^"]+"\) \{[^}]*\}\n',
                        "", code)
    rc, out, font = run_variant(no_metrics, outline)
    check("no metrics: LA 1200->1160, rest reproduced",
          rc == 0 and "warning" not in out.lower()
          and font["hmtx"]["uni07DF"] == (1160, 200)
          and font["hmtx"]["uni07CA"] == (1200, 200)
          and font["hmtx"]["uni07F4"] == (1200, 200)
          and font["hmtx"]["space"] == (512, 0),
          f"rc={rc}")
    for value, codes in (("4096", ("TH202",)),
                         ("700", ("TH201", "TH202"))):
        old = f'metrics("{LA}") {{\n  advance = 1200'
        assert code.count(old) == 1
        variant = code.replace(
            old, f'metrics("{LA}") {{\n  advance = {value}', 1)
        rc, out, font = run_variant(variant, outline)
        check(f"LA advance {value} (rsb 240) -> "
              f"{'+'.join(codes)} but builds",
              rc == 0 and all(c in out for c in codes)
              and font["hmtx"]["uni07DF"] == (int(value), 200),
              f"rc={rc}")

    # Dead names (alpha/mu/franc aside: they bind, below).
    dead_batches = (
        ("letter/script names bind nothing",
         "nkoa nkoee nkoi nkoe nkou nkooo nkoo nkoba nkoka "
         "nkola nko-a a-nko nko maninka manding mandingo "
         "bambara dyula guinea mali".split()),
        ("tone/mark/shaping names bind nothing",
         "shorthightone shortlowtone shortrisingtone "
         "longdescendingtone longhightone longlowtone "
         "longrisingtone nasalization nasalisation "
         "nasalizationmark doubledotabove hightoneapostrophe "
         "lowtoneapostrophe lajanyalan dantayalan oodennen "
         "gbakurunen joining initial medial final isolated "
         "cursive ligature rtl righttoleft vowelmark "
         "tonemark lengthmark tone high low rising descending "
         "apostrophe".split()),
        ("bare transliterations bind nothing",
         "ee oo dagbasinna ba pa ta ja cha da ra rra sa gba "
         "fa ka la nawoloso ma nya na ha wa ya nyawoloso "
         "jonaja jonacha jonara".split()),
        ("digit/currency/uni names bind nothing",
         "nkodigitone digitone nkoone dorome taman francs "
         "cfa cents dollars uni07CA u07CA uni07D3 uni07DE "
         "uni07DF uni07EB uni07F2 uni07F4".split()),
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
            ("alpha/nu/pi/omega bind Greek, not NKo",
             ["alpha", "nu", "pi", "omega"],
             {0x03B1: "alpha", 0x03BD: "nu",
              0x03C0: "pi", 0x03C9: "omega"}),
            ("mu binds U+00B5, aleph binds U+2135",
             ["mu", "aleph"],
             {0x00B5: "mu", 0x2135: "aleph"}),
            ("a/e/i/o/u bind ASCII, not NKo",
             ["a", "e", "i", "o", "u"],
             {ord(c): c for c in "aeiou"}),
            ("A/E/I/O/U bind ASCII, not NKo",
             ["A", "E", "I", "O", "U"],
             {ord(c): c for c in "AEIOU"}),
            ("n/N bind ASCII, not NKo letter n",
             ["n", "N"], {0x006E: "n", 0x004E: "N"}),
            ("zero..nine bind U+0030..U+0039",
             ["zero", "one", "two", "three", "four", "five",
              "six", "seven", "eight", "nine"],
             {0x30 + i: n for i, n in enumerate(
                 ["zero", "one", "two", "three", "four",
                  "five", "six", "seven", "eight", "nine"])}),
            ("period/comma/exclam/quote/etc elsewhere",
             ["period", "comma", "hyphen", "asterisk", "bar",
              "slash", "bracketleft", "bracketright",
              "parenleft", "parenright", "backslash",
              "ellipsis", "colon", "question", "exclam",
              "quotedbl", "quotesingle", "quoteleft",
              "quoteright", "semicolon"],
             {0x002E: "period", 0x002C: "comma",
              0x002D: "hyphen", 0x002A: "asterisk",
              0x007C: "bar", 0x002F: "slash",
              0x005B: "bracketleft", 0x005D: "bracketright",
              0x0028: "parenleft", 0x0029: "parenright",
              0x005C: "backslash", 0x2026: "ellipsis",
              0x003A: "colon", 0x003F: "question",
              0x0021: "exclam", 0x0022: "quotedbl",
              0x0027: "quotesingle", 0x2018: "quoteleft",
              0x2019: "quoteright", 0x003B: "semicolon"}),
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
            ("a coexists next to literal U+07CA",
             ["a", A], [".notdef", "a", "uni07CA"],
             {0x0061: "a", 0x07CA: "uni07CA"}),
            ("A coexists next to literal U+07CA",
             ["A", A], [".notdef", "A", "uni07CA"],
             {0x0041: "A", 0x07CA: "uni07CA"}),
            ("n coexists next to literal letter n",
             ["n", "\u07d2"],
             [".notdef", "n", "uni07D2"],
             {0x006E: "n", 0x07D2: "uni07D2"}),
            ("alpha coexists next to literal U+07CA",
             ["alpha", A], [".notdef", "alpha", "uni07CA"],
             {0x03B1: "alpha", 0x07CA: "uni07CA"}),
            ("mu coexists next to literal short high tone",
             ["mu", HT], [".notdef", "mu", "uni07EB"],
             {0x00B5: "mu", 0x07EB: "uni07EB"}),
            ("zero coexists next to literal digit one",
             ["zero", "\u07c1"],
             [".notdef", "zero", "uni07C1"],
             {0x0030: "zero", 0x07C1: "uni07C1"}),
            ("comma coexists next to literal NKo comma",
             ["comma", "\u07f8"],
             [".notdef", "comma", "uni07F8"],
             {0x002C: "comma", 0x07F8: "uni07F8"}),
            ("exclam coexists next to literal NKo exclam",
             ["exclam", "\u07f9"],
             [".notdef", "exclam", "uni07F9"],
             {0x0021: "exclam", 0x07F9: "uni07F9"}),
            ("franc coexists next to literal dorome sign",
             ["franc", "\u07fe"],
             [".notdef", "franc", "uni07FE"],
             {0x20A3: "franc", 0x07FE: "uni07FE"}),
            ("dollar coexists next to literal ba",
             ["dollar", BA],
             [".notdef", "dollar", "uni07D3"],
             {0x0024: "dollar", 0x07D3: "uni07D3"}),
            ("cent coexists next to literal ba",
             ["cent", BA], [".notdef", "cent", "uni07D3"],
             {0x00A2: "cent", 0x07D3: "uni07D3"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")

    rc, out, _ = run_variant(
        named_src(["uni07CA", A]),
        named_outline(outline, ["uni07CA", A]))
    check("uni07CA + literal U+07CA -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")
    for dead, lit, post in (("nkoa", A, "uni07CA"),
                            ("ba", BA, "uni07D3"),
                            ("shorthightone", HT, "uni07EB")):
        rc, out, font = run_variant(
            named_src([dead, lit]),
            named_outline(outline, [dead, lit]))
        check(f"{dead} dead next to literal {post}",
              rc == 0 and "warning" not in out.lower()
              and font["order"] == [".notdef", dead, post]
              and cmap_by_format(font).get(4) == {ord(lit): post},
              f"rc={rc}")
    suffixed = [A + ".alt", A + ".init", BA + ".init",
                BA + ".medi", BA + ".fina", KA + ".alt",
                HT + ".alt", AP + ".alt", LA + ".alt"]
    rc, out, font = run_variant(
        named_src(suffixed), named_outline(outline, suffixed))
    check("suffixed literals bind nothing, _07D3.init posts",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_07CA.alt",
                                "_07CA.init", "_07D3.init",
                                "_07D3.medi", "_07D3.fina",
                                "_07DE.alt", "_07EB.alt",
                                "_07F4.alt", "_07DF.alt"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    rc, out, font = run_variant(
        named_src([BA + ".init", BA]),
        named_outline(outline, [BA + ".init", BA]))
    check("ba.init dead next to literal ba",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_07D3.init",
                                "uni07D3"]
          and cmap_by_format(font).get(4) == {0x07D3: "uni07D3"},
          f"rc={rc}")
    rc, out, _ = run_variant(
        named_src([BA, BA]), named_outline(outline, [BA]))
    check("same literal twice -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")

    # Other letters/marks bind separately; sequences dead.
    others = [chr(cp) for cp in range(0x07C0, 0x0800)
              if cp not in (0x07FB, 0x07FC)]
    rc, out, font = run_variant(
        named_src(others), named_outline(outline, others))
    check("other NKo letters/marks bind separately",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef"] + [
              f"uni{ord(c):04X}" for c in others]
          and cmap_by_format(font).get(4) == {
              ord(c): f"uni{ord(c):04X}" for c in others},
          f"rc={rc}")
    sequences = [A + HT, A + NS, BA + A, BA + KA, KA + LA,
                 A + A, A + AP, A + "\u07f5", A + "\u07fa",
                 A + "\u07fd", "\u07d2" + KA + "\u07d0",
                 BA + HT + LA + "\u07cc", A + "\u200d",
                 BA + "\u200c" + BA, A + "\u0301", HT + A,
                 A + HT + NS, A + "\u07ec", A + "\u07f3",
                 KA + HT + KA, "\u07c1\u07c2", A + "\u07f8",
                 A + "\u07f9", "\u07fe\u07ff"]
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
            ("a+tone dead next to a/tone, parts bind",
             [A + HT, A, HT],
             [".notdef", "_07CA_07EB", "uni07CA", "uni07EB"],
             {0x07CA: "uni07CA", 0x07EB: "uni07EB"}),
            ("a+nasal dead next to a and nasalization",
             [A + NS, A, NS],
             [".notdef", "_07CA_07F2", "uni07CA", "uni07F2"],
             {0x07CA: "uni07CA", 0x07F2: "uni07F2"}),
            ("ba+a dead next to ba and a",
             [BA + A, BA, A],
             [".notdef", "_07D3_07CA", "uni07D3", "uni07CA"],
             {0x07D3: "uni07D3", 0x07CA: "uni07CA"}),
            ("ba+ka dead next to ba and ka",
             [BA + KA, BA, KA],
             [".notdef", "_07D3_07DE", "uni07D3", "uni07DE"],
             {0x07D3: "uni07D3", 0x07DE: "uni07DE"}),
            ("a+apostrophe dead next to a/apostrophe",
             [A + AP, A, AP],
             [".notdef", "_07CA_07F4", "uni07CA", "uni07F4"],
             {0x07CA: "uni07CA", 0x07F4: "uni07F4"}),
            ("n+ka+o dead next to its parts",
             ["\u07d2" + KA + "\u07d0", "\u07d2", KA,
              "\u07d0"],
             [".notdef", "_07D2_07DE_07D0", "uni07D2",
              "uni07DE", "uni07D0"],
             {0x07D2: "uni07D2", 0x07DE: "uni07DE",
              0x07D0: "uni07D0"}),
            ("a+ZWJ dead next to a and ZWJ",
             [A + "\u200d", A, "\u200d"],
             [".notdef", "_07CA_200D", "uni07CA", "uni200D"],
             {0x07CA: "uni07CA", 0x200d: "uni200D"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")

    # Whole block binds literally (64 in two runs).
    for label, cps, first, last in (
            ("U+07C0..07DF (32) bind",
             list(range(0x07C0, 0x07E0)),
             (0x07C0, "uni07C0"), (0x07DF, "uni07DF")),
            ("U+07E0..07FF (32) bind",
             list(range(0x07E0, 0x0800)),
             (0x07E0, "uni07E0"), (0x07FF, "uni07FF"))):
        names = [chr(cp) for cp in cps]
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        cmap = cmap_by_format(font).get(4, {}) if font else {}
        check(label,
              rc == 0 and len(cmap) == len(names)
              and cmap.get(first[0]) == first[1]
              and cmap.get(last[0]) == last[1],
              f"rc={rc} cmap={len(cmap)}")
    # No automatic advance, combining marks included.
    auto = GLYPHS
    rect = {"contours": [[
        {"x": 150, "y": 0, "onCurve": True},
        {"x": 950, "y": 0, "onCurve": True},
        {"x": 950, "y": 700, "onCurve": True},
        {"x": 150, "y": 700, "onCurve": True}]]}
    rc, out, font = run_variant(
        named_src(auto),
        {"unitsPerEm": 2048,
         "glyphs": {n: copy.deepcopy(rect) for n in auto}})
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
            ("U+07CA alone", [A], (0, 0, 0, 0), (0, 0)),
            ("ba alone", [BA], (0, 0, 0, 0), (0, 0)),
            ("ka alone", [KA], (0, 0, 0, 0), (0, 0)),
            ("la alone", [LA], (0, 0, 0, 0), (0, 0)),
            ("short high tone alone", [HT],
             (0, 0, 0, 0), (0, 0)),
            ("nasalization alone", [NS],
             (0, 0, 0, 0), (0, 0)),
            ("high tone apostrophe alone", [AP],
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

    for glyph in (A, BA, LA, HT, NS, AP):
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
    check("U+07CA CapHeight accepted, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0, f"rc={rc}")
    rc, out, font = run_variant(
        replace_selector(A, "CapHeight", "Top"), outline)
    check("U+07CA CapHeight replaces Extremes.Top, "
          "sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0, f"rc={rc}")
    for glyph in (BA, KA, LA, HT, NS, AP):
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
    for glyph in (LA, AP):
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
    for glyph, diag in ((A, "TH068"), (BA, "TH068"),
                        (KA, "TH068"), (HT, "TH004"),
                        (NS, "TH004")):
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
        check(f"{doc} mentions nko example",
              "nko-letters.tsharp" in text
              and "outline-nko.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
