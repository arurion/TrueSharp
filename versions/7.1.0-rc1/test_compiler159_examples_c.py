#!/usr/bin/env python3
"""compiler159 system C: khmer-letters example.

Pins the measured behaviour documented for
examples/khmer-letters.tsharp (literal ក / ខ / គ / ង /
ច / ន / ម, ka / kha / ko / ngo / ca / no / mo):
the example compiles warning-free and reads back with
the documented glyph order (uniXXXX post names), bboxes,
instruction lengths, hmtx, vertical metrics and no
GSUB/GPOS/GDEF/COLR/CPAL table; cmap Format 4 and 12
both bind the 8 documented codepoints; coeng subscript
clusters, vowel-sign placement/reordering and the
register / robat / silencer / lek-too signs are not
made (no GSUB/GPOS/GDEF), the qa / vowel-sign /
nikahit / reahmuk / register-shifter / bantoc / robat /
toandakhiat / coeng / khan / camnuc-pii-kuuh /
lek-too / riel / digit-zero / inherent forms bind
separately, sequence names (vowel signs, nikahit,
reahmuk, register shifters, bantoc, robat, silencer,
coeng clusters, ZWJ, stacked nikahit) are dead while
the parts bind separately; no letter/script name, bare
transliteration, vowel/mark name, digit/currency name
or uni/u name binds, but a / e / i / o / u bind ASCII
(a coexisting next to literal ា, o next to អ),
zero..nine bind U+0030..U+0039 and period / comma /
hyphen / asterisk / bar / slash / brackets / parens /
backslash / ellipsis / colon bind their ASCII / U+2026
codepoints (period coexisting next to literal ។, colon
next to ៖, zero next to ០, dead riel next to literal
៛); uni1780 declared next to literal ក stops with
TH050 while khmerka coexists dead, suffixed literals
bind nothing and ក.alt coexists next to ក; the same
literal twice is TH050; the rest of the block (114
assigned in three runs) binds literally, the unassigned
gaps U+17DE / U+17DF / U+17EA..U+17EF /
U+17FA..U+17FF bind too, and no advance is automatic
(combining forms and coeng included); ZWSP/ZWNJ/ZWJ
bind only as literal characters; OS/2 ulUnicodeRange
0x1 and ulCodePageRange 0 split as ក (and vowel sign
i / coeng / khan / digit zero / riel sign) alone 0/0,
space alone 0x1/0, Latin A alone 0x1/0x20000001;
omitting metrics() drops only the asymmetric ម
1200 -> 1160, advance 4096 warns TH202 and 700 warns
TH201 + TH202 but both build; Baseline is accepted on
ក / ខ / ង / ច / ន / ម (replacing Extremes.Bottom, ខ
and ន despite their 260 / -420 parts) but TH004 on គ;
CapHeight is accepted only on ក (top 1720 =
head.yMax, replacing Extremes.Top, sCapHeight stays 0)
and TH004 on the rest at top 1560; XHeight / Descender
are TH004 on all seven (Descender including ន at
-420); HorizontalBar.Middle is accepted on ខ / ន / ម
(replacing Extremes.Bottom), TH068 on ក / គ and TH004
on ង / ច; VerticalPair.Leftmost is accepted on all
seven and replacing Extremes.Left works on all seven;
and the examples/ file list, setup.py EXAMPLES and
MANIFEST.in examples entries agree mechanically
(checked with no generated file left in examples/).

Counts here are this suite only.  Not a GA/freeze/
completion declaration; beta2 maintenance mode, version
unchanged.  Shaper behaviour (coeng subscript clusters,
vowel-sign placement and preposed-vowel reordering,
register shifters, robat, silencer, lek too repetition,
word breaking at ZWSP, fallback) and rasterizer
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
EXAMPLE = ROOT / "examples" / "khmer-letters.tsharp"
OUTLINE = ROOT / "examples" / "outline-khmer.json"
RESULTS = []
GLYPHS = ["ក", "ខ", "គ", "ង", "ច", "ន", "ម"]
POST = ["uni1780", "uni1781", "uni1782", "uni1784",
        "uni1785", "uni1793", "uni1798"]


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
    shape = outline["glyphs"]["គ"]
    return {"unitsPerEm": 2048,
            "glyphs": {n: copy.deepcopy(shape) for n in names}}


def main():
    src = EXAMPLE.read_text(encoding="utf-8")
    code = src[src.index('metrics("ក")'):]
    outline = json.loads(OUTLINE.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "khmer.ttf"
        r = run_cli(EXAMPLE, OUTLINE, out)
        check("khmer example compiles warning-free",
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
    expected_cmap = {0x20: "space", 0x1780: "uni1780",
                     0x1781: "uni1781", 0x1782: "uni1782",
                     0x1784: "uni1784", 0x1785: "uni1785",
                     0x1793: "uni1793", 0x1798: "uni1798"}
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

    # Omitting metrics(): only asymmetric ម drops.
    no_metrics = re.sub(r'metrics\("[^"]+"\) \{[^}]*\}\n',
                        "", code)
    rc, out, font = run_variant(no_metrics, outline)
    check("no metrics: ម 1200->1160, rest reproduced",
          rc == 0 and "warning" not in out.lower()
          and font["hmtx"]["uni1798"] == (1160, 200)
          and font["hmtx"]["uni1780"] == (1200, 200)
          and font["hmtx"]["uni1793"] == (1200, 200)
          and font["hmtx"]["space"] == (512, 0),
          f"rc={rc}")

    for value, codes in (("4096", ("TH202",)),
                         ("700", ("TH201", "TH202"))):
        old = 'metrics("ម") {\n  advance = 1200'
        assert code.count(old) == 1
        variant = code.replace(
            old, f'metrics("ម") {{\n  advance = {value}', 1)
        rc, out, font = run_variant(variant, outline)
        check(f"ម advance {value} (rsb 240) -> "
              f"{'+'.join(codes)} but builds",
              rc == 0 and all(c in out for c in codes)
              and font["hmtx"]["uni1798"] == (int(value), 200),
              f"rc={rc}")

    # No letter/script/transliteration/vowel/mark/digit/
    # currency/uni name binds.
    dead_batches = (
        ("letter/script/transliteration names bind nothing",
         ["khmerka", "khmerkha", "khmerko", "khmerngo",
          "khmerca", "khmerno", "khmermo", "letterka",
          "ka-khmer", "khmer-ka", "kakhmer", "khmer",
          "khmerletterka", "KhmerKa", "KHMERKA", "ka",
          "kha", "ko", "ngo", "ca", "cha", "co", "cho",
          "nyo", "da", "ta", "tha", "to", "tho", "no",
          "ba", "pha", "po", "pho", "mo", "yo", "ro",
          "lo", "vo", "sa", "ha", "la", "qa", "khmugo"]),
        ("vowel/mark names bind nothing",
         ["vowelsignaa", "vowelsigni", "vowelsignii",
          "vowelsignu", "vowelsignuu", "vowelsigne",
          "vowelsignae", "vowelsignai", "vowelsignoo",
          "vowelsignau", "aasign", "isign", "usign",
          "esign", "osign", "coeng", "signcoeng",
          "khmercoeng", "subscript", "nikahit",
          "reahmuk", "muusikatoan", "triisap", "bantoc",
          "robat", "toandakhiat", "kakabat", "ahsda",
          "samyoksannya", "viriam", "bathamasat", "khan",
          "bariyoosan", "camnucpiikuuh", "lektoo",
          "beyyal", "phnaekmuan", "koomuut",
          "avakrahasanya", "atthacan", "inherent",
          "inherentaq", "inherentaa"]),
        ("digit/currency/uni names bind nothing",
         ["khmerdigitzero", "khmerzero", "khmerdigitone",
          "digitzero", "riel", "rielsign", "khmerriel",
          "currencyriel", "lekattak", "lekattakson",
          "fullstop", "verticalbar", "uni1780", "u1780",
          "uni1781", "uni17B7", "uni17D2", "uni17D4",
          "uni17DB", "uni17E0"]),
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
    check("a/e/i/o/u bind ASCII, not Khmer vowel signs",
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
    check("zero..nine bind U+0030..U+0039, not Khmer",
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
    for label, names, order, cmap in (
            ("a coexists next to literal ា (U+0061+U+17B6)",
             ["a", "ា"], [".notdef", "a", "uni17B6"],
             {0x0061: "a", 0x17B6: "uni17B6"}),
            ("o coexists next to literal អ (U+006F+U+17A2)",
             ["o", "អ"], [".notdef", "o", "uni17A2"],
             {0x006F: "o", 0x17A2: "uni17A2"}),
            ("period coexists next to literal ។",
             ["period", "។"],
             [".notdef", "period", "uni17D4"],
             {0x002E: "period", 0x17D4: "uni17D4"}),
            ("colon coexists next to literal ៖",
             ["colon", "៖"],
             [".notdef", "colon", "uni17D6"],
             {0x003A: "colon", 0x17D6: "uni17D6"}),
            ("zero coexists next to literal ០",
             ["zero", "០"], [".notdef", "zero", "uni17E0"],
             {0x0030: "zero", 0x17E0: "uni17E0"}),
            ("riel dead next to literal ៛",
             ["riel", "៛"], [".notdef", "riel", "uni17DB"],
             {0x17DB: "uni17DB"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")

    rc, out, _ = run_variant(
        named_src(["uni1780", "ក"]),
        named_outline(outline, ["uni1780", "ក"]))
    check("uni1780 + literal ក -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["khmerka", "ក"]),
        named_outline(outline, ["khmerka", "ក"]))
    check("khmerka dead next to literal ក",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "khmerka",
                                "uni1780"]
          and cmap_by_format(font).get(4) == {0x1780: "uni1780"},
          f"rc={rc}")
    suffixed = ["ក.alt", "ក.mark", "ក.sub", "ក.blwf",
                "ក.pstf", "ក.vert", "ម.alt"]
    rc, out, font = run_variant(
        named_src(suffixed), named_outline(outline, suffixed))
    check("suffixed literals bind nothing, _1780.alt posts",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_1780.alt",
                                "_1780.mark", "_1780.sub",
                                "_1780.blwf", "_1780.pstf",
                                "_1780.vert", "_1798.alt"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["ក.alt", "ក"]),
        named_outline(outline, ["ក.alt", "ក"]))
    check("ក.alt dead next to literal ក",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_1780.alt",
                                "uni1780"]
          and cmap_by_format(font).get(4) == {0x1780: "uni1780"},
          f"rc={rc}")
    rc, out, _ = run_variant(
        named_src(["ក", "ក"]), named_outline(outline, ["ក"]))
    check("same literal twice -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")

    # Other forms bind separately; sequences dead.
    others = ["ក", "ខ", "អ", "ា", "ិ", "ី", "ុ", "ូ",
              "េ", "ែ", "ៃ", "ោ", "ៅ", "ំ", "ះ", "៉",
              "៊", "់", "៌", "៍", "្", "។", "៖", "ៗ",
              "៛", "០", "឴", "឵"]
    rc, out, font = run_variant(
        named_src(others), named_outline(outline, others))
    check("ក/ខ/អ/ា/ិ/ី/ុ/ូ/េ/ែ/ៃ/ោ/ៅ/ំ/ះ/៉/៊/់/៌/៍/្/។/៖/ៗ/៛/០/឴/឵ bind separately",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [
              ".notdef", "uni1780", "uni1781", "uni17A2",
              "uni17B6", "uni17B7", "uni17B8", "uni17BB",
              "uni17BC", "uni17C1", "uni17C2", "uni17C3",
              "uni17C4", "uni17C5", "uni17C6", "uni17C7",
              "uni17C9", "uni17CA", "uni17CB", "uni17CC",
              "uni17CD", "uni17D2", "uni17D4", "uni17D6",
              "uni17D7", "uni17DB", "uni17E0", "uni17B4",
              "uni17B5"]
          and cmap_by_format(font).get(4) == {
              0x1780: "uni1780", 0x1781: "uni1781",
              0x17A2: "uni17A2", 0x17B6: "uni17B6",
              0x17B7: "uni17B7", 0x17B8: "uni17B8",
              0x17BB: "uni17BB", 0x17BC: "uni17BC",
              0x17C1: "uni17C1", 0x17C2: "uni17C2",
              0x17C3: "uni17C3", 0x17C4: "uni17C4",
              0x17C5: "uni17C5", 0x17C6: "uni17C6",
              0x17C7: "uni17C7", 0x17C9: "uni17C9",
              0x17CA: "uni17CA", 0x17CB: "uni17CB",
              0x17CC: "uni17CC", 0x17CD: "uni17CD",
              0x17D2: "uni17D2", 0x17D4: "uni17D4",
              0x17D6: "uni17D6", 0x17D7: "uni17D7",
              0x17DB: "uni17DB", 0x17E0: "uni17E0",
              0x17B4: "uni17B4", 0x17B5: "uni17B5"},
          f"rc={rc}")
    sequences = ["កា", "កិ", "កី", "កុ", "កេ", "កែ", "កៃ",
                 "កោ", "កៅ", "កំ", "កះ", "ក៉", "ក៊",
                 "ក់", "ក៌", "ក៍", "ក្ក", "ក្ខ", "ក្ម",
                 "ក្រ", "ក្ល", "ក្វ", "ក្ស", "ក្កា",
                 "ក្កិ", "គេ", "ក‍ិ", "ក្កំ"]
    rc, out, font = run_variant(
        named_src(sequences),
        named_outline(outline, sequences))
    check("sequence names bind nothing",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [
              ".notdef", "_1780_17B6", "_1780_17B7",
              "_1780_17B8", "_1780_17BB", "_1780_17C1",
              "_1780_17C2", "_1780_17C3", "_1780_17C4",
              "_1780_17C5", "_1780_17C6", "_1780_17C7",
              "_1780_17C9", "_1780_17CA", "_1780_17CB",
              "_1780_17CC", "_1780_17CD",
              "_1780_17D2_1780", "_1780_17D2_1781",
              "_1780_17D2_1798", "_1780_17D2_179A",
              "_1780_17D2_179B", "_1780_17D2_179C",
              "_1780_17D2_179F", "_1780_17D2_1780_17B6",
              "_1780_17D2_1780_17B7", "_1782_17C1",
              "_1780_200D_17B7", "_1780_17D2_1780_17C6"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    for label, names, order, cmap in (
            ("កា dead next to ក and ា, parts bind",
             ["កា", "ក", "ា"],
             [".notdef", "_1780_17B6", "uni1780", "uni17B6"],
             {0x1780: "uni1780", 0x17B6: "uni17B6"}),
            ("កិ dead next to ក and ិ, parts bind",
             ["កិ", "ក", "ិ"],
             [".notdef", "_1780_17B7", "uni1780", "uni17B7"],
             {0x1780: "uni1780", 0x17B7: "uni17B7"}),
            ("កេ dead next to ក and េ, parts bind",
             ["កេ", "ក", "េ"],
             [".notdef", "_1780_17C1", "uni1780", "uni17C1"],
             {0x1780: "uni1780", 0x17C1: "uni17C1"}),
            ("ក្ក dead next to ក and ្, parts bind",
             ["ក្ក", "ក", "្"],
             [".notdef", "_1780_17D2_1780", "uni1780",
              "uni17D2"],
             {0x1780: "uni1780", 0x17D2: "uni17D2"}),
            ("ក្ម dead next to ក/្/ម, parts bind",
             ["ក្ម", "ក", "្", "ម"],
             [".notdef", "_1780_17D2_1798", "uni1780",
              "uni17D2", "uni1798"],
             {0x1780: "uni1780", 0x1798: "uni1798",
              0x17D2: "uni17D2"}),
            ("ក់ dead next to ក and ់, parts bind",
             ["ក់", "ក", "់"],
             [".notdef", "_1780_17CB", "uni1780", "uni17CB"],
             {0x1780: "uni1780", 0x17CB: "uni17CB"}),
            ("កំ dead next to ក and ំ, parts bind",
             ["កំ", "ក", "ំ"],
             [".notdef", "_1780_17C6", "uni1780", "uni17C6"],
             {0x1780: "uni1780", 0x17C6: "uni17C6"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")

    # Rest of the block binds literally (114 assigned in
    # three runs); unassigned gaps bind too (assignment
    # not checked).
    for label, cps, first, last in (
            ("U+1780..17DD (94) bind",
             list(range(0x1780, 0x17DE)),
             (0x1780, "uni1780"), (0x17DD, "uni17DD")),
            ("U+17E0..17E9 (10) bind",
             list(range(0x17E0, 0x17EA)),
             (0x17E0, "uni17E0"), (0x17E9, "uni17E9")),
            ("U+17F0..17F9 (10) bind",
             list(range(0x17F0, 0x17FA)),
             (0x17F0, "uni17F0"), (0x17F9, "uni17F9"))):
        names = [chr(cp) for cp in cps]
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        cmap = cmap_by_format(font).get(4, {}) if font else {}
        check(label,
              rc == 0 and len(cmap) == len(names)
              and cmap.get(first[0]) == first[1]
              and cmap.get(last[0]) == last[1],
              f"rc={rc} cmap={len(cmap)}")
    gaps = [chr(cp) for cp in
            [0x17DE, 0x17DF] + list(range(0x17EA, 0x17F0))
            + list(range(0x17FA, 0x1800))]
    rc, out, font = run_variant(
        named_src(gaps), named_outline(outline, gaps))
    check("unassigned gaps bind too",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "uni17DE",
                                "uni17DF", "uni17EA",
                                "uni17EB", "uni17EC",
                                "uni17ED", "uni17EE",
                                "uni17EF", "uni17FA",
                                "uni17FB", "uni17FC",
                                "uni17FD", "uni17FE",
                                "uni17FF"]
          and cmap_by_format(font).get(4) == {
              0x17DE: "uni17DE", 0x17DF: "uni17DF",
              0x17EA: "uni17EA", 0x17EB: "uni17EB",
              0x17EC: "uni17EC", 0x17ED: "uni17ED",
              0x17EE: "uni17EE", 0x17EF: "uni17EF",
              0x17FA: "uni17FA", 0x17FB: "uni17FB",
              0x17FC: "uni17FC", 0x17FD: "uni17FD",
              0x17FE: "uni17FE", 0x17FF: "uni17FF"},
          f"rc={rc}")
    # No automatic advance, combining forms included.
    auto = ["ក", "ិ", "ុ", "់", "ា", "េ", "្", "០"]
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
               ("uni1780", "uni17B7", "uni17BB", "uni17CB",
                "uni17B6", "uni17C1", "uni17D2", "uni17E0")]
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

    # Range bits isolated.
    for label, names, ur, cp in (
            ("ក alone", ["ក"], (0, 0, 0, 0), (0, 0)),
            ("vowel sign i alone", ["ិ"],
             (0, 0, 0, 0), (0, 0)),
            ("coeng alone", ["្"], (0, 0, 0, 0), (0, 0)),
            ("khan alone", ["។"], (0, 0, 0, 0), (0, 0)),
            ("digit zero alone", ["០"], (0, 0, 0, 0), (0, 0)),
            ("riel sign alone", ["៛"], (0, 0, 0, 0), (0, 0)),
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

    for glyph in ("ក", "ខ", "ង", "ច", "ន", "ម"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "Baseline"), outline)
        check(f"{glyph} Baseline accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        insert_selector("គ", "Baseline"), outline)
    check("គ Baseline -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        insert_selector("ក", "CapHeight"), outline)
    check("ក CapHeight accepted, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("ខ", "គ", "ង", "ច", "ន", "ម"):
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
    for glyph in ("ខ", "ន", "ម"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    for glyph in ("ក", "គ"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle -> TH068",
              rc == 1 and "TH068" in out, f"rc={rc}")
    for glyph in ("ង", "ច"):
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

    for glyph in ("ក", "ខ", "ង", "ច", "ន", "ម"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "Baseline", "Bottom"),
            outline)
        check(f"{glyph} Baseline replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        replace_selector("គ", "Baseline", "Bottom"), outline)
    check("គ Baseline replacing Extremes.Bottom -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        replace_selector("ក", "CapHeight", "Top"), outline)
    check("ក CapHeight replaces Extremes.Top, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("ខ", "ន", "ម"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "HorizontalBar.Middle",
                             "Bottom"),
            outline)
        check(f"{glyph} HorizontalBar replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    for glyph, diag in (("ក", "TH068"), ("គ", "TH068"),
                        ("ង", "TH004"), ("ច", "TH004")):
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
        check(f"{doc} mentions khmer example",
              "khmer-letters.tsharp" in text
              and "outline-khmer.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
