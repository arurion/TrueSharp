#!/usr/bin/env python3
"""compiler158 system C: lao-letters example.

Pins the measured behaviour documented for
examples/lao-letters.tsharp (literal ກ / ຂ / ຄ / ງ / ຈ /
ນ / ມ, ko / kho sung / kho tam / ngo / co / no / mo):
the example compiles warning-free and reads back with
the documented glyph order (uniXXXX post names), bboxes,
instruction lengths, hmtx, vertical metrics and no
GSUB/GPOS/GDEF/COLR/CPAL table; cmap Format 4 and 12
both bind the 8 documented codepoints; mark placement,
preposed-vowel reordering and clusters are not made
(no GSUB/GPOS/GDEF), the vowel-sign / tone / cancellation
/ niggahita / semivowel / ko-la / ellipsis / digit-zero /
ho-no / ho-mo / letter-o forms bind separately, sequence
names (spacing and combining vowel signs, preposed
vowels, am and its decomposition, tone marks,
cancellation, ho clusters, semivowel cluster, ZWJ,
stacked tone) are dead while the parts bind separately;
no letter/script name, bare transliteration, vowel/mark
name, digit/currency name or uni/u name binds, but
a / e / i / o / u bind ASCII (o coexisting next to
literal ອ), zero..nine bind U+0030..U+0039 and period /
comma / hyphen / asterisk / bar / slash / brackets /
parens / backslash / ellipsis bind their ASCII / U+2026
codepoints (period / ellipsis coexisting next to literal
ຯ, zero next to ໐, dead kip next to literal ₭);
uni0E81 declared next to literal ກ stops with TH050
while laoko coexists dead, suffixed literals bind
nothing and ກ.alt coexists next to ກ; the same literal
twice is TH050; the rest of the block (83 assigned in
eleven runs) binds literally, the unassigned gaps
U+0E80 / U+0E83 / U+0E85 / U+0E8B / U+0EA4 / U+0EA6 /
U+0EBE / U+0EC5 / U+0EC7 / U+0ECF / U+0EDA bind too,
and no advance is automatic (combining forms included);
ZWSP/ZWNJ/ZWJ bind only as literal characters; OS/2
ulUnicodeRange 0x1 and ulCodePageRange 0 split as ກ
(and vowel sign i / tone mai ek / ellipsis / digit zero /
kip sign) alone 0/0, space alone 0x1/0, Latin A alone
0x1/0x20000001; omitting metrics() drops only the
asymmetric ມ 1200 -> 1140, advance 4096 warns TH202
and 700 warns TH201 + TH202 but both build; Baseline
is accepted on ກ / ຂ / ງ / ຈ / ນ / ມ (replacing
Extremes.Bottom, ຂ and ນ despite their 260 / -460
parts) but TH004 on ຄ; CapHeight is accepted only on
ກ (top 1680 = head.yMax, replacing Extremes.Top,
sCapHeight stays 0) and TH004 on the rest at top 1520;
XHeight / Descender are TH004 on all seven (Descender
including ນ at -460); HorizontalBar.Middle is accepted
on ຂ / ນ / ມ (replacing Extremes.Bottom), TH068 on
ກ / ຄ and TH004 on ງ / ຈ; VerticalPair.Leftmost is
accepted on all seven and replacing Extremes.Left works
on all seven; and the examples/ file list, setup.py
EXAMPLES and MANIFEST.in examples entries agree
mechanically (checked with no generated file left in
examples/).

Counts here are this suite only.  Not a GA/freeze/
completion declaration; beta2 maintenance mode, version
unchanged.  Shaper behaviour (above/below vowel-sign
and tone-mark placement and stacking, preposed-vowel
reordering, am decomposition, ho-no/ho-mo substitution,
cancellation, ko la, word breaking at ZWSP, fallback)
and rasterizer rendering are not verified by this suite.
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
EXAMPLE = ROOT / "examples" / "lao-letters.tsharp"
OUTLINE = ROOT / "examples" / "outline-lao.json"
RESULTS = []
GLYPHS = ["ກ", "ຂ", "ຄ", "ງ", "ຈ", "ນ", "ມ"]
POST = ["uni0E81", "uni0E82", "uni0E84", "uni0E87",
        "uni0E88", "uni0E99", "uni0EA1"]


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
    shape = outline["glyphs"]["ຄ"]
    return {"unitsPerEm": 2048,
            "glyphs": {n: copy.deepcopy(shape) for n in names}}

def main():
    src = EXAMPLE.read_text(encoding="utf-8")
    code = src[src.index('metrics("ກ")'):]
    outline = json.loads(OUTLINE.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "lao.ttf"
        r = run_cli(EXAMPLE, OUTLINE, out)
        check("lao example compiles warning-free",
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
    expected_cmap = {0x20: "space", 0x0E81: "uni0E81",
                     0x0E82: "uni0E82", 0x0E84: "uni0E84",
                     0x0E87: "uni0E87", 0x0E88: "uni0E88",
                     0x0E99: "uni0E99", 0x0EA1: "uni0EA1"}
    by_fmt = cmap_by_format(font)
    check("Format 4 and 12 both bind the 8 codepoints",
          by_fmt.get(4) == expected_cmap
          and by_fmt.get(12) == expected_cmap,
          f"{by_fmt}")
    check("bboxes",
          [font["bbox"][g] for g in POST] == [
              (200, 0, 1000, 1680), (200, 0, 1000, 1520),
              (200, 340, 1000, 1520), (200, 0, 1000, 1520),
              (200, 0, 1000, 1520), (200, -460, 1000, 1520),
              (200, 0, 940, 1520)],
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
          font["head_bbox"] == (100, -460, 1000, 1680),
          f"{font['head_bbox']}")
    check("hhea ascent/descent/advanceWidthMax",
          font["hhea"] == (1680, -460, 1200), f"{font['hhea']}")
    check("OS/2 typo/win/x-height/cap-height",
          font["os2"] == (1680, -460, 1680, 460, 0, 0),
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
    check("1572 bytes, overall checksum 0xB1B0AFBA",
          font["bytes"] == 1572
          and font["checksum"] == 0xB1B0AFBA,
          f"{font['checksum']:#010x} bytes={font['bytes']}")

    # Omitting metrics(): only asymmetric ມ drops.
    no_metrics = re.sub(r'metrics\("[^"]+"\) \{[^}]*\}\n',
                        "", code)
    rc, out, font = run_variant(no_metrics, outline)
    check("no metrics: ມ 1200->1140, rest reproduced",
          rc == 0 and "warning" not in out.lower()
          and font["hmtx"]["uni0EA1"] == (1140, 200)
          and font["hmtx"]["uni0E81"] == (1200, 200)
          and font["hmtx"]["uni0E99"] == (1200, 200)
          and font["hmtx"]["space"] == (512, 0),
          f"rc={rc}")

    for value, codes in (("4096", ("TH202",)),
                         ("700", ("TH201", "TH202"))):
        old = 'metrics("ມ") {\n  advance = 1200'
        assert code.count(old) == 1
        variant = code.replace(
            old, f'metrics("ມ") {{\n  advance = {value}', 1)
        rc, out, font = run_variant(variant, outline)
        check(f"ມ advance {value} (rsb 260) -> "
              f"{'+'.join(codes)} but builds",
              rc == 0 and all(c in out for c in codes)
              and font["hmtx"]["uni0EA1"] == (int(value), 200),
              f"rc={rc}")

    # No letter/script/transliteration/vowel/mark/digit/
    # currency/uni name binds.
    dead_batches = (
        ("letter/script/transliteration names bind nothing",
         ["laoko", "laokhosung", "laokhotam", "laongo",
          "laoco", "laono", "laomo", "letterko", "ko-lao",
          "lao-ko", "kolao", "lao", "laoletterko", "LaoKo",
          "LAOKO", "ko", "kho", "khosung", "khotam", "ngo",
          "co", "so", "nyo", "do", "to", "tho", "no", "bo",
          "po", "pho", "fo", "mo", "yo", "lo", "wo", "ho",
          "khmugo"]),
        ("vowel/mark names bind nothing",
         ["vowelsigna", "vowelsignaa", "vowelsignam",
          "vowelsigni", "vowelsignu", "vowelsigne",
          "vowelsigno", "vowelsignai", "aasign", "isign",
          "usign", "esign", "osign", "aisign", "maiek",
          "mai-ek", "maitho", "mai-tho", "maiti",
          "maicatawa", "tonemaiek", "cancellationmark",
          "niggahita", "yamakkan", "semivowelsignlo",
          "hono", "homo", "kola", "laokola", "ellipsislao",
          "laoellipsis"]),
        ("digit/currency/uni names bind nothing",
         ["laodigitzero", "laozero", "laodigitone",
          "digitzero", "kip", "kipsign", "laokip",
          "currencykip", "fullstop", "verticalbar",
          "uni0E81", "u0E81", "uni0E82", "uni0EB4",
          "uni0EC8", "uni0ED0", "uni20AD"]),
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
    check("a/e/i/o/u bind ASCII, not Lao vowel signs",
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
    check("zero..nine bind U+0030..U+0039, not Lao",
          rc == 0 and "warning" not in out.lower()
          and cmap_by_format(font).get(4) == {
              0x30 + i: name for i, name in enumerate(digits)},
          f"rc={rc}")
    punct = ["period", "comma", "hyphen", "asterisk", "bar",
             "slash", "bracketleft", "bracketright",
             "parenleft", "parenright", "backslash",
             "ellipsis"]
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
              0x005C: "backslash", 0x2026: "ellipsis"},
          f"rc={rc}")
    for label, names, order, cmap in (
            ("o coexists next to literal ອ (U+006F+U+0EAD)",
             ["o", "ອ"], [".notdef", "o", "uni0EAD"],
             {0x006F: "o", 0x0EAD: "uni0EAD"}),
            ("period coexists next to literal ຯ",
             ["period", "ຯ"],
             [".notdef", "period", "uni0EAF"],
             {0x002E: "period", 0x0EAF: "uni0EAF"}),
            ("ellipsis coexists next to literal ຯ",
             ["ellipsis", "ຯ"],
             [".notdef", "ellipsis", "uni0EAF"],
             {0x2026: "ellipsis", 0x0EAF: "uni0EAF"}),
            ("zero coexists next to literal ໐",
             ["zero", "໐"], [".notdef", "zero", "uni0ED0"],
             {0x0030: "zero", 0x0ED0: "uni0ED0"}),
            ("kip dead next to literal ₭",
             ["kip", "₭"], [".notdef", "kip", "uni20AD"],
             {0x20AD: "uni20AD"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")

    rc, out, _ = run_variant(
        named_src(["uni0E81", "ກ"]),
        named_outline(outline, ["uni0E81", "ກ"]))
    check("uni0E81 + literal ກ -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["laoko", "ກ"]),
        named_outline(outline, ["laoko", "ກ"]))
    check("laoko dead next to literal ກ",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "laoko",
                                "uni0E81"]
          and cmap_by_format(font).get(4) == {0x0E81: "uni0E81"},
          f"rc={rc}")
    suffixed = ["ກ.alt", "ກ.mark", "ກ.init", "ກ.medi",
                "ກ.fina", "ກ.vert", "ມ.alt"]
    rc, out, font = run_variant(
        named_src(suffixed), named_outline(outline, suffixed))
    check("suffixed literals bind nothing, _0E81.alt posts",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_0E81.alt",
                                "_0E81.mark", "_0E81.init",
                                "_0E81.medi", "_0E81.fina",
                                "_0E81.vert", "_0EA1.alt"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["ກ.alt", "ກ"]),
        named_outline(outline, ["ກ.alt", "ກ"]))
    check("ກ.alt dead next to literal ກ",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_0E81.alt",
                                "uni0E81"]
          and cmap_by_format(font).get(4) == {0x0E81: "uni0E81"},
          f"rc={rc}")
    rc, out, _ = run_variant(
        named_src(["ກ", "ກ"]), named_outline(outline, ["ກ"]))
    check("same literal twice -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")

    # Other forms bind separately; sequences dead.
    others = ["ກ", "ຂ", "ະ", "າ", "ຳ", "ິ", "ີ", "ຸ",
              "ູ", "ເ", "ແ", "ໂ", "ໃ", "ໄ", "່", "້",
              "໌", "ໍ", "ຼ", "ໆ", "ຯ", "໐", "ໜ", "ໝ",
              "ອ"]
    rc, out, font = run_variant(
        named_src(others), named_outline(outline, others))
    check("ກ/ຂ/ະ/າ/ຳ/ິ/ີ/ຸ/ູ/ເ/ແ/ໂ/ໃ/ໄ/່/້/໌/ໍ/ຼ/ໆ/ຯ/໐/ໜ/ໝ/ອ bind separately",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [
              ".notdef", "uni0E81", "uni0E82", "uni0EB0",
              "uni0EB2", "uni0EB3", "uni0EB4", "uni0EB5",
              "uni0EB8", "uni0EB9", "uni0EC0", "uni0EC1",
              "uni0EC2", "uni0EC3", "uni0EC4", "uni0EC8",
              "uni0EC9", "uni0ECC", "uni0ECD", "uni0EBC",
              "uni0EC6", "uni0EAF", "uni0ED0", "uni0EDC",
              "uni0EDD", "uni0EAD"]
          and cmap_by_format(font).get(4) == {
              0x0E81: "uni0E81", 0x0E82: "uni0E82",
              0x0EB0: "uni0EB0", 0x0EB2: "uni0EB2",
              0x0EB3: "uni0EB3", 0x0EB4: "uni0EB4",
              0x0EB5: "uni0EB5", 0x0EB8: "uni0EB8",
              0x0EB9: "uni0EB9", 0x0EC0: "uni0EC0",
              0x0EC1: "uni0EC1", 0x0EC2: "uni0EC2",
              0x0EC3: "uni0EC3", 0x0EC4: "uni0EC4",
              0x0EC8: "uni0EC8", 0x0EC9: "uni0EC9",
              0x0ECC: "uni0ECC", 0x0ECD: "uni0ECD",
              0x0EBC: "uni0EBC", 0x0EC6: "uni0EC6",
              0x0EAF: "uni0EAF", 0x0ED0: "uni0ED0",
              0x0EDC: "uni0EDC", 0x0EDD: "uni0EDD",
              0x0EAD: "uni0EAD"},
          f"rc={rc}")
    sequences = ["ກາ", "ກິ", "ກີ", "ກຸ", "ເກ", "ແກ", "ໂກ",
                 "ໄກ", "ໃກ", "ກຳ", "ກໍາ", "ກ່", "ກ້",
                 "ກ໌", "ຫນ", "ຫມ", "ຫຼ", "ກວ", "ກ‍ິ",
                 "ກາ່"]
    rc, out, font = run_variant(
        named_src(sequences),
        named_outline(outline, sequences))
    check("sequence names bind nothing",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [
              ".notdef", "_0E81_0EB2", "_0E81_0EB4",
              "_0E81_0EB5", "_0E81_0EB8", "_0EC0_0E81",
              "_0EC1_0E81", "_0EC2_0E81", "_0EC4_0E81",
              "_0EC3_0E81", "_0E81_0EB3", "_0E81_0ECD_0EB2",
              "_0E81_0EC8", "_0E81_0EC9", "_0E81_0ECC",
              "_0EAB_0E99", "_0EAB_0EA1", "_0EAB_0EBC",
              "_0E81_0EA7", "_0E81_200D_0EB4",
              "_0E81_0EB2_0EC8"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    for label, names, order, cmap in (
            ("ກາ dead next to ກ and າ, parts bind",
             ["ກາ", "ກ", "າ"],
             [".notdef", "_0E81_0EB2", "uni0E81", "uni0EB2"],
             {0x0E81: "uni0E81", 0x0EB2: "uni0EB2"}),
            ("ເກ dead next to ເ and ກ, parts bind",
             ["ເກ", "ເ", "ກ"],
             [".notdef", "_0EC0_0E81", "uni0EC0", "uni0E81"],
             {0x0E81: "uni0E81", 0x0EC0: "uni0EC0"}),
            ("ກຳ dead next to ກ and ຳ, parts bind",
             ["ກຳ", "ກ", "ຳ"],
             [".notdef", "_0E81_0EB3", "uni0E81", "uni0EB3"],
             {0x0E81: "uni0E81", 0x0EB3: "uni0EB3"}),
            ("ກໍາ dead next to ກ/ໍ/າ, parts bind",
             ["ກໍາ", "ກ", "ໍ", "າ"],
             [".notdef", "_0E81_0ECD_0EB2", "uni0E81",
              "uni0ECD", "uni0EB2"],
             {0x0E81: "uni0E81", 0x0EB2: "uni0EB2",
              0x0ECD: "uni0ECD"}),
            ("ຫນ dead next to ຫ/ນ/ໜ, parts bind",
             ["ຫນ", "ຫ", "ນ", "ໜ"],
             [".notdef", "_0EAB_0E99", "uni0EAB", "uni0E99",
              "uni0EDC"],
             {0x0E99: "uni0E99", 0x0EAB: "uni0EAB",
              0x0EDC: "uni0EDC"}),
            ("ຫຼ dead next to ຫ and ຼ, parts bind",
             ["ຫຼ", "ຫ", "ຼ"],
             [".notdef", "_0EAB_0EBC", "uni0EAB", "uni0EBC"],
             {0x0EAB: "uni0EAB", 0x0EBC: "uni0EBC"}),
            ("ກ່ dead next to ກ and ່, parts bind",
             ["ກ່", "ກ", "່"],
             [".notdef", "_0E81_0EC8", "uni0E81", "uni0EC8"],
             {0x0E81: "uni0E81", 0x0EC8: "uni0EC8"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")

    # Rest of the block binds literally (83 assigned in
    # eleven runs); unassigned gaps bind too (assignment
    # not checked).
    for label, cps, first, last in (
            ("U+0E81..0E82 (2) bind",
             list(range(0x0E81, 0x0E83)),
             (0x0E81, "uni0E81"), (0x0E82, "uni0E82")),
            ("U+0E84 (1) binds",
             [0x0E84], (0x0E84, "uni0E84"),
             (0x0E84, "uni0E84")),
            ("U+0E86..0E8A (5) bind",
             list(range(0x0E86, 0x0E8B)),
             (0x0E86, "uni0E86"), (0x0E8A, "uni0E8A")),
            ("U+0E8C..0EA3 (24) bind",
             list(range(0x0E8C, 0x0EA4)),
             (0x0E8C, "uni0E8C"), (0x0EA3, "uni0EA3")),
            ("U+0EA5 (1) binds",
             [0x0EA5], (0x0EA5, "uni0EA5"),
             (0x0EA5, "uni0EA5")),
            ("U+0EA7..0EBD (23) bind",
             list(range(0x0EA7, 0x0EBE)),
             (0x0EA7, "uni0EA7"), (0x0EBD, "uni0EBD")),
            ("U+0EC0..0EC4 (5) bind",
             list(range(0x0EC0, 0x0EC5)),
             (0x0EC0, "uni0EC0"), (0x0EC4, "uni0EC4")),
            ("U+0EC6 (1) binds",
             [0x0EC6], (0x0EC6, "uni0EC6"),
             (0x0EC6, "uni0EC6")),
            ("U+0EC8..0ECE (7) bind",
             list(range(0x0EC8, 0x0ECF)),
             (0x0EC8, "uni0EC8"), (0x0ECE, "uni0ECE")),
            ("U+0ED0..0ED9 (10) bind",
             list(range(0x0ED0, 0x0EDA)),
             (0x0ED0, "uni0ED0"), (0x0ED9, "uni0ED9")),
            ("U+0EDC..0EDF (4) bind",
             list(range(0x0EDC, 0x0EE0)),
             (0x0EDC, "uni0EDC"), (0x0EDF, "uni0EDF"))):
        names = [chr(cp) for cp in cps]
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        cmap = cmap_by_format(font).get(4, {}) if font else {}
        check(label,
              rc == 0 and len(cmap) == len(names)
              and cmap.get(first[0]) == first[1]
              and cmap.get(last[0]) == last[1],
              f"rc={rc} cmap={len(cmap)}")
    gaps = ["\u0e80", "\u0e83", "\u0e85", "\u0e8b",
            "\u0ea4", "\u0ea6", "\u0ebe", "\u0ec5",
            "\u0ec7", "\u0ecf", "\u0eda"]
    rc, out, font = run_variant(
        named_src(gaps), named_outline(outline, gaps))
    check("unassigned gaps bind too",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "uni0E80",
                                "uni0E83", "uni0E85",
                                "uni0E8B", "uni0EA4",
                                "uni0EA6", "uni0EBE",
                                "uni0EC5", "uni0EC7",
                                "uni0ECF", "uni0EDA"]
          and cmap_by_format(font).get(4) == {
              0x0E80: "uni0E80", 0x0E83: "uni0E83",
              0x0E85: "uni0E85", 0x0E8B: "uni0E8B",
              0x0EA4: "uni0EA4", 0x0EA6: "uni0EA6",
              0x0EBE: "uni0EBE", 0x0EC5: "uni0EC5",
              0x0EC7: "uni0EC7", 0x0ECF: "uni0ECF",
              0x0EDA: "uni0EDA"},
          f"rc={rc}")
    # No automatic advance, combining forms included.
    auto = ["ກ", "ິ", "ຸ", "່", "າ", "ເ", "໐"]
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
               ("uni0E81", "uni0EB4", "uni0EB8", "uni0EC8",
                "uni0EB2", "uni0EC0", "uni0ED0")]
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
            ("ກ alone", ["ກ"], (0, 0, 0, 0), (0, 0)),
            ("vowel sign i alone", ["ິ"],
             (0, 0, 0, 0), (0, 0)),
            ("tone mai ek alone", ["່"],
             (0, 0, 0, 0), (0, 0)),
            ("ellipsis alone", ["ຯ"], (0, 0, 0, 0), (0, 0)),
            ("digit zero alone", ["໐"], (0, 0, 0, 0), (0, 0)),
            ("kip sign alone", ["₭"], (0, 0, 0, 0), (0, 0)),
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

    for glyph in ("ກ", "ຂ", "ງ", "ຈ", "ນ", "ມ"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "Baseline"), outline)
        check(f"{glyph} Baseline accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        insert_selector("ຄ", "Baseline"), outline)
    check("ຄ Baseline -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        insert_selector("ກ", "CapHeight"), outline)
    check("ກ CapHeight accepted, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("ຂ", "ຄ", "ງ", "ຈ", "ນ", "ມ"):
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
    for glyph in ("ຂ", "ນ", "ມ"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    for glyph in ("ກ", "ຄ"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle -> TH068",
              rc == 1 and "TH068" in out, f"rc={rc}")
    for glyph in ("ງ", "ຈ"):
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

    for glyph in ("ກ", "ຂ", "ງ", "ຈ", "ນ", "ມ"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "Baseline", "Bottom"),
            outline)
        check(f"{glyph} Baseline replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        replace_selector("ຄ", "Baseline", "Bottom"), outline)
    check("ຄ Baseline replacing Extremes.Bottom -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        replace_selector("ກ", "CapHeight", "Top"), outline)
    check("ກ CapHeight replaces Extremes.Top, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("ຂ", "ນ", "ມ"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "HorizontalBar.Middle",
                             "Bottom"),
            outline)
        check(f"{glyph} HorizontalBar replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    for glyph, diag in (("ກ", "TH068"), ("ຄ", "TH068"),
                        ("ງ", "TH004"), ("ຈ", "TH004")):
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
        check(f"{doc} mentions lao example",
              "lao-letters.tsharp" in text
              and "outline-lao.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
