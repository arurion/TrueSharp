#!/usr/bin/env python3
"""compiler149 system C: devanagari-letters example.

Pins the measured behaviour documented for
examples/devanagari-letters.tsharp (literal अ / क / ग /
त / न / म / र): the example compiles warning-free and
reads back with the documented glyph order (uni09xx post
names), bboxes, instruction lengths, hmtx, vertical
metrics and no GSUB/GPOS/GDEF/COLR/CPAL table; cmap
Format 4 and 12 both bind the 8 documented codepoints;
half forms and conjuncts are not made (no GSUB/GPOS/
GDEF), sequence names (का / कि / क़ / क् / क्ष and
क + virama + ZWJ/ZWNJ) are dead while the parts क and
virama bind separately; no -deva, hyphenless, bare,
half-form/conjunct, matra/sign, digit or uni/u name
binds; uni0915 declared next to literal क stops with
TH050 while kadeva and क.half coexist dead; the same
literal twice is TH050; the rest of the block
(independent vowels, consonants, matras + virama,
signs/nukta/avagraha/om/accents, danda + digits,
precomposed nukta letters, extra vowels, Devanagari
Extended) binds literally, matras/signs get no
automatic zero advance, Devanagari Extended-A binds
only in cmap Format 12, and the joining controls
U+200C/U+200D bind only as literals (zwnj/zwj dead);
OS/2 ulUnicodeRange 0x1 and ulCodePageRange 0 split as
Devanagari क alone 0/0, space alone 0x1/0, Latin A
alone 0x1/0x20000001; omitting metrics() drops only
the asymmetric र 1200 -> 1150, advance 4096 warns
TH202 and 700 warns TH201 + TH202 but both build;
Baseline is accepted on अ / क / त / न / म / र
(replacing Extremes.Bottom, क and म despite their
300 / -500 parts) but TH004 on ग; CapHeight is
accepted only on अ (top 1750 = head.yMax, replacing
Extremes.Top, sCapHeight stays 0) and TH004 on the
rest at headline top 1600; XHeight / Descender are
TH004 on all seven (Descender including म at -500);
HorizontalBar.Middle is accepted on क / म / र
(replacing Extremes.Bottom), TH068 on अ / ग and
TH004 on त / न; VerticalPair.Leftmost is accepted on
all seven and replacing Extremes.Left works on all
seven; and the examples/ file list, setup.py EXAMPLES
and MANIFEST.in examples entries agree mechanically.

Counts here are this suite only.  Not a GA/freeze/
completion declaration; beta2 maintenance mode, version
unchanged.  Shaper behaviour (half-form and conjunct
formation, reph/rakar placement, i-matra reordering,
nukta composition, headline joining, fallback) and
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
EXAMPLE = ROOT / "examples" / "devanagari-letters.tsharp"
OUTLINE = ROOT / "examples" / "outline-devanagari.json"
RESULTS = []
GLYPHS = ["अ", "क", "ग", "त", "न", "म", "र"]
POST = ["uni0905", "uni0915", "uni0917", "uni0924",
        "uni0928", "uni092E", "uni0930"]


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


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
    shape = outline["glyphs"]["ग"]
    return {"unitsPerEm": 2048,
            "glyphs": {n: copy.deepcopy(shape) for n in names}}



def main():
    src = EXAMPLE.read_text(encoding="utf-8")
    code = src[src.index('metrics("अ")'):]
    outline = json.loads(OUTLINE.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "devanagari.ttf"
        r = run_cli(EXAMPLE, OUTLINE, out)
        check("devanagari example compiles warning-free",
              r.returncode == 0 and "warning" not in
              (r.stdout + r.stderr).lower(),
              f"rc={r.returncode}")
        font = materialise(out)
    check("glyph order (uni09xx post names)",
          font["order"] == [".notdef"] + POST + ["space"],
          f"{font['order']}")
    subs = {(fmt, pid, eid) for fmt, pid, eid, _
            in font["cmap_subs"]}
    check("cmap subtable formats/platforms",
          subs == {(4, 3, 1), (12, 3, 10)}, f"{subs}")
    expected_cmap = {0x20: "space", 0x905: "uni0905",
                     0x915: "uni0915", 0x917: "uni0917",
                     0x924: "uni0924", 0x928: "uni0928",
                     0x92E: "uni092E", 0x930: "uni0930"}
    by_fmt = cmap_by_format(font)
    check("Format 4 and 12 both bind the 8 codepoints",
          by_fmt.get(4) == expected_cmap
          and by_fmt.get(12) == expected_cmap,
          f"{by_fmt}")
    check("bboxes",
          [font["bbox"][g] for g in POST] == [
              (200, 0, 1000, 1750), (200, 0, 1000, 1600),
              (200, 350, 1000, 1600), (200, 0, 1000, 1600),
              (200, 0, 1000, 1600), (200, -500, 1000, 1600),
              (200, 0, 950, 1600)],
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
          font["head_bbox"] == (100, -500, 1000, 1750),
          f"{font['head_bbox']}")
    check("hhea ascent/descent/advanceWidthMax",
          font["hhea"] == (1750, -500, 1200), f"{font['hhea']}")
    check("OS/2 typo/win/x-height/cap-height",
          font["os2"] == (1750, -500, 1750, 500, 0, 0),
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
    check("1596 bytes, overall checksum 0xB1B0AFBA",
          font["bytes"] == 1596
          and font["checksum"] == 0xB1B0AFBA,
          f"{font['checksum']:#010x} bytes={font['bytes']}")

    # Omitting metrics(): only asymmetric र drops.
    no_metrics = re.sub(r'metrics\("[^"]+"\) \{[^}]*\}\n',
                        "", code)
    rc, out, font = run_variant(no_metrics, outline)
    check("no metrics: र 1200->1150, rest reproduced",
          rc == 0 and "warning" not in out.lower()
          and font["hmtx"]["uni0930"] == (1150, 200)
          and font["hmtx"]["uni0905"] == (1200, 200)
          and font["hmtx"]["uni092E"] == (1200, 200)
          and font["hmtx"]["space"] == (512, 0),
          f"rc={rc}")

    for value, codes in (("4096", ("TH202",)),
                         ("700", ("TH201", "TH202"))):
        old = 'metrics("र") {\n  advance = 1200'
        assert code.count(old) == 1
        variant = code.replace(
            old, f'metrics("र") {{\n  advance = {value}', 1)
        rc, out, font = run_variant(variant, outline)
        check(f"र advance {value} -> "
              f"{'+'.join(codes)} but builds",
              rc == 0 and all(c in out for c in codes)
              and font["hmtx"]["uni0930"] == (int(value), 200),
              f"rc={rc}")

    # No -deva / bare / half-form / matra / digit / uni name.
    dead_batches = (
        ("-deva and hyphenless names bind nothing",
         ["a-deva", "ka-deva", "ga-deva", "ta-deva",
          "na-deva", "ma-deva", "ra-deva", "adeva",
          "kadeva", "gadeva", "tadeva", "nadeva",
          "madeva", "radeva"]),
        ("bare and devanagari names bind nothing",
         ["ka", "ga", "ta", "na", "ma", "ra", "devanagari",
          "devanagariletterka", "letterka", "devanagari-ka",
          "ka-devanagari"]),
        ("half-form and conjunct names bind nothing",
         ["ka.half", "kadeva.half", "ka-deva.half",
          "halfka", "ksha", "kshadeva", "kSha", "jnya",
          "tra", "gya", "dya", "rka", "reph", "rakar",
          "halant", "virama"]),
        ("matra and sign names bind nothing",
         ["aa-matra", "aamatra", "matraaa", "i-matra",
          "u-matra", "virama-deva", "nukta", "anusvara",
          "candrabindu", "visarga", "danda",
          "doubledanda", "om", "aum"]),
        ("digit names bind nothing",
         ["zero-deva", "one-deva", "zerodeva", "onedeva",
          "devanagaridigitone", "digitone"]),
        ("uni/u names bind nothing",
         ["uni0905", "uni0915", "u0905", "u0915",
          "uni092E", "uni0930"]),
    )
    for label, names in dead_batches:
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and cmap_by_format(font).get(4) == {}
              and cmap_by_format(font).get(12) == {},
              f"rc={rc}")

    rc, out, _ = run_variant(
        named_src(["uni0915", "क"]),
        named_outline(outline, ["uni0915", "क"]))
    check("uni0915 + literal क -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["kadeva", "क"]),
        named_outline(outline, ["kadeva", "क"]))
    check("kadeva dead next to literal क",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "kadeva", "uni0915"]
          and cmap_by_format(font).get(4) == {0x915: "uni0915"},
          f"rc={rc}")
    suffixed = ["क.half", "क.alt", "अ.alt"]
    rc, out, font = run_variant(
        named_src(suffixed), named_outline(outline, suffixed))
    check("suffixed literals bind nothing, _0915.half posts",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_0915.half",
                                "_0915.alt", "_0905.alt"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["क.half", "क"]),
        named_outline(outline, ["क.half", "क"]))
    check("क.half dead next to क",
          rc == 0 and font["order"] == [".notdef", "_0915.half",
                                        "uni0915"]
          and cmap_by_format(font).get(4) == {0x915: "uni0915"},
          f"rc={rc}")
    sequences = ["\u0915\u093e", "\u0915\u093f",
                 "\u0915\u0940", "\u0915\u0941",
                 "\u0915\u0947", "\u0915\u0948",
                 "\u0915\u094b", "\u0915\u0902",
                 "\u0915\u0903", "\u0915\u093c",
                 "\u0915\u094d\u200d", "\u0915\u094d\u200c"]
    rc, out, font = run_variant(
        named_src(sequences),
        named_outline(outline, sequences))
    check("matra/nukta/ZWJ sequence names bind nothing",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [
              ".notdef", "_0915_093E", "_0915_093F",
              "_0915_0940", "_0915_0941", "_0915_0947",
              "_0915_0948", "_0915_094B", "_0915_0902",
              "_0915_0903", "_0915_093C", "_0915_094D_200D",
              "_0915_094D_200C"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    conjuncts = ["\u0915\u094d",
                 "\u0915\u094d\u0937",
                 "\u0924\u094d\u0930",
                 "\u091c\u094d\u091e",
                 "\u0915\u094d\u0930",
                 "\u0930\u094d\u0915"]
    rc, out, font = run_variant(
        named_src(conjuncts),
        named_outline(outline, conjuncts))
    check("virama/conjunct sequence names bind nothing",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [
              ".notdef", "_0915_094D", "_0915_094D_0937",
              "_0924_094D_0930", "_091C_094D_091E",
              "_0915_094D_0930", "_0930_094D_0915"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["\u0915\u094d", "क", "\u094d"]),
        named_outline(outline,
                      ["\u0915\u094d", "क", "\u094d"]))
    check("क् dead next to क and virama, parts bind",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_0915_094D",
                                "uni0915", "uni094D"]
          and cmap_by_format(font).get(4)
          == {0x915: "uni0915", 0x94D: "uni094D"},
          f"rc={rc}")
    rc, out, _ = run_variant(
        named_src(["क", "क"]), named_outline(outline, ["क"]))
    check("same literal twice -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")

    # Rest of the block binds literally.
    vowels = [chr(cp) for cp in range(0x904, 0x915)]
    rc, out, font = run_variant(
        named_src(vowels), named_outline(outline, vowels))
    cmap = cmap_by_format(font).get(4, {}) if font else {}
    check("independent vowels U+0904..U+0914 (17) bind",
          rc == 0 and len(cmap) == 17
          and cmap.get(0x904) == "uni0904"
          and cmap.get(0x914) == "uni0914",
          f"rc={rc} cmap={len(cmap)}")
    consonants = [chr(cp) for cp in range(0x915, 0x93A)]
    rc, out, font = run_variant(
        named_src(consonants),
        named_outline(outline, consonants))
    cmap = cmap_by_format(font).get(4, {}) if font else {}
    check("consonants U+0915..U+0939 (37) bind",
          rc == 0 and len(cmap) == 37
          and cmap.get(0x915) == "uni0915"
          and cmap.get(0x939) == "uni0939",
          f"rc={rc} cmap={len(cmap)}")
    matras = [chr(cp) for cp in range(0x93E, 0x94E)]
    rc, out, font = run_variant(
        named_src(matras), named_outline(outline, matras))
    cmap = cmap_by_format(font).get(4, {}) if font else {}
    check("matras and virama U+093E..U+094D (16) bind",
          rc == 0 and len(cmap) == 16
          and cmap.get(0x93E) == "uni093E"
          and cmap.get(0x93F) == "uni093F"
          and cmap.get(0x94D) == "uni094D",
          f"rc={rc} cmap={len(cmap)}")
    signs = [chr(cp) for cp in (0x900, 0x901, 0x902, 0x903,
                                0x93C, 0x93D, 0x950, 0x951,
                                0x952, 0x953, 0x954)]
    rc, out, font = run_variant(
        named_src(signs), named_outline(outline, signs))
    cmap = cmap_by_format(font).get(4, {}) if font else {}
    check("signs/nukta/avagraha/om/accents bind",
          rc == 0 and len(cmap) == 11
          and cmap.get(0x902) == "uni0902"
          and cmap.get(0x93C) == "uni093C"
          and cmap.get(0x950) == "uni0950",
          f"rc={rc} cmap={len(cmap)}")
    digits = [chr(cp) for cp in range(0x964, 0x970)]
    rc, out, font = run_variant(
        named_src(digits), named_outline(outline, digits))
    cmap = cmap_by_format(font).get(4, {}) if font else {}
    check("danda pair and digits U+0964..U+096F bind",
          rc == 0 and len(cmap) == 12
          and cmap.get(0x964) == "uni0964"
          and cmap.get(0x966) == "uni0966"
          and cmap.get(0x96F) == "uni096F",
          f"rc={rc} cmap={len(cmap)}")
    nukta = [chr(cp) for cp in range(0x958, 0x962)]
    rc, out, font = run_variant(
        named_src(nukta), named_outline(outline, nukta))
    cmap = cmap_by_format(font).get(4, {}) if font else {}
    check("precomposed nukta letters U+0958..U+0961 bind",
          rc == 0 and len(cmap) == 10
          and cmap.get(0x958) == "uni0958"
          and cmap.get(0x961) == "uni0961",
          f"rc={rc} cmap={len(cmap)}")
    extra = [chr(cp) for cp in range(0x972, 0x978)]
    rc, out, font = run_variant(
        named_src(extra), named_outline(outline, extra))
    cmap = cmap_by_format(font).get(4, {}) if font else {}
    check("extra vowels U+0972..U+0977 bind",
          rc == 0 and len(cmap) == 6
          and cmap.get(0x972) == "uni0972"
          and cmap.get(0x977) == "uni0977",
          f"rc={rc} cmap={len(cmap)}")
    extended = [chr(cp) for cp in (0xA8E0, 0xA8F1, 0xA8F2,
                                   0xA8FE, 0xA8FF)]
    rc, out, font = run_variant(
        named_src(extended),
        named_outline(outline, extended))
    cmap = cmap_by_format(font).get(4, {}) if font else {}
    check("Devanagari Extended signs bind",
          rc == 0 and len(cmap) == 5
          and cmap.get(0xA8E0) == "uniA8E0"
          and cmap.get(0xA8FF) == "uniA8FF",
          f"rc={rc} cmap={len(cmap)}")
    # Matras/signs get no automatic zero advance.
    marks = ["\u093e", "\u093f", "\u0902", "\u094d"]
    rect = {"contours": [[
        {"x": 150, "y": 0, "onCurve": True},
        {"x": 950, "y": 0, "onCurve": True},
        {"x": 950, "y": 700, "onCurve": True},
        {"x": 150, "y": 700, "onCurve": True}]]}
    rc, out, font = run_variant(
        named_src(marks),
        {"unitsPerEm": 2048,
         "glyphs": {n: copy.deepcopy(rect) for n in marks}})
    check("matra/sign advance is not auto-zero (1100)",
          rc == 0 and "warning" not in out.lower()
          and [font["hmtx"][g] for g in
               ("uni093E", "uni093F", "uni0902", "uni094D")]
          == [(1100, 150)] * 4,
          f"rc={rc}")
    ext_a = [chr(cp) for cp in (0x11B00, 0x11B09, 0x11B5F)]
    rc, out, font = run_variant(
        named_src(ext_a), named_outline(outline, ext_a))
    check("Extended-A binds in Format 12 only",
          rc == 0 and cmap_by_format(font).get(4) == {}
          and cmap_by_format(font).get(12) == {
              0x11B00: "u11B00", 0x11B09: "u11B09",
              0x11B5F: "u11B5F"}
          and font["unicode_ranges"] == (0, 0x2000000, 0, 0),
          f"rc={rc}")
    controls = ["\u200c", "\u200d", "zwnj", "zwj"]
    rc, out, font = run_variant(
        named_src(controls),
        named_outline(outline, controls))
    check("joining controls literal-only, zwnj/zwj dead",
          rc == 0 and "warning" not in out.lower()
          and cmap_by_format(font).get(4)
          == {0x200C: "uni200C", 0x200D: "uni200D"},
          f"rc={rc}")

    # Range bits isolated.
    for label, names, ur, cp in (
            ("Devanagari क alone", ["क"], (0, 0, 0, 0), (0, 0)),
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

    for glyph in ("अ", "क", "त", "न", "म", "र"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "Baseline"), outline)
        check(f"{glyph} Baseline accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        insert_selector("ग", "Baseline"), outline)
    check("ग Baseline -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        insert_selector("अ", "CapHeight"), outline)
    check("अ CapHeight accepted, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("क", "ग", "त", "न", "म", "र"):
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
    for glyph in ("क", "म", "र"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    for glyph in ("अ", "ग"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle -> TH068",
              rc == 1 and "TH068" in out, f"rc={rc}")
    for glyph in ("त", "न"):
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

    for glyph in ("अ", "क", "त", "न", "म", "र"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "Baseline", "Bottom"),
            outline)
        check(f"{glyph} Baseline replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        replace_selector("ग", "Baseline", "Bottom"), outline)
    check("ग Baseline replacing Extremes.Bottom -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        replace_selector("अ", "CapHeight", "Top"), outline)
    check("अ CapHeight replaces Extremes.Top, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("क", "म", "र"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "HorizontalBar.Middle",
                             "Bottom"),
            outline)
        check(f"{glyph} HorizontalBar replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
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
    # examples entries.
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
        check(f"{doc} mentions devanagari example",
              "devanagari-letters.tsharp" in text
              and "outline-devanagari.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
