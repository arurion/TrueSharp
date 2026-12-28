#!/usr/bin/env python3
"""compiler154 system C: ethiopic-syllables example.

Pins the measured behaviour documented for
examples/ethiopic-syllables.tsharp (literal ሀ / ሁ / ሂ /
ሃ / ሄ / ህ / ሆ, the ha vowel-order series U+1200..U+1206):
the example compiles warning-free and reads back with the
documented glyph order (uniXXXX post names), bboxes,
instruction lengths, hmtx, vertical metrics and no
GSUB/GPOS/GDEF/COLR/CPAL table; cmap Format 4 and 12 both
bind the 8 documented codepoints; syllable composition /
decomposition and combining-mark positioning are not made
(no GSUB/GPOS/GDEF), the hoa syllable / wordspace / full
stop / digit forms bind separately, sequence names
(ሀሀሁ / ሀሁሂ / ሃሄ / ሀ + combining gemination mark /
ሀ + wordspace) are dead while the parts bind separately;
no syllable name, script name, punctuation/digit/birr
name (wordspace and birr included) or uni/u name binds;
uni1200 declared next to literal ሀ stops with TH050 while
ha coexists dead and suffixed literals bind nothing; the
same literal twice is TH050; the rest of the script
(Ethiopic block 358, Supplement 26, Extended 79,
Extended-A 32, Extended-B 28) binds literally and no
advance is automatic (combining mark included); OS/2
ulUnicodeRange 0x1 and ulCodePageRange 0 split as ሀ
(and ሇ / ፡ / ፩ / combining mark) alone 0/0, space alone
0x1/0, Latin A alone 0x1/0x20000001; omitting metrics()
drops only the asymmetric ሆ 1200 -> 1120, advance 4096
warns TH202 and 700 warns TH201 + TH202 but both build;
Baseline is accepted on ሀ / ሁ / ሃ / ሄ / ህ / ሆ (replacing
Extremes.Bottom, ሁ and ህ despite their 280 / -420 parts)
but TH004 on ሂ; CapHeight is accepted only on ሀ (top
1650 = head.yMax, replacing Extremes.Top, sCapHeight
stays 0) and TH004 on the rest at top 1500; XHeight /
Descender are TH004 on all seven (Descender including ህ
at -420); HorizontalBar.Middle is accepted on ሁ / ህ / ሆ
(replacing Extremes.Bottom), TH068 on ሀ / ሂ and TH004
on ሃ / ሄ; VerticalPair.Leftmost is accepted on all
seven and replacing Extremes.Left works on all seven;
and the examples/ file list, setup.py EXAMPLES and
MANIFEST.in examples entries agree mechanically
(checked with no generated file left in examples/).

Counts here are this suite only.  Not a GA/freeze/
completion declaration; beta2 maintenance mode, version
unchanged.  Shaper behaviour (syllable composition,
combining-mark placement, wordspace handling, fallback)
and rasterizer rendering (including vertical writing)
are not verified by this suite.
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
EXAMPLE = ROOT / "examples" / "ethiopic-syllables.tsharp"
OUTLINE = ROOT / "examples" / "outline-ethiopic.json"
RESULTS = []
GLYPHS = ["ሀ", "ሁ", "ሂ", "ሃ", "ሄ", "ህ", "ሆ"]
POST = ["uni1200", "uni1201", "uni1202", "uni1203",
        "uni1204", "uni1205", "uni1206"]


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
    shape = outline["glyphs"]["ሂ"]
    return {"unitsPerEm": 2048,
            "glyphs": {n: copy.deepcopy(shape) for n in names}}


def main():
    src = EXAMPLE.read_text(encoding="utf-8")
    code = src[src.index('metrics("ሀ")'):]
    outline = json.loads(OUTLINE.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "ethiopic.ttf"
        r = run_cli(EXAMPLE, OUTLINE, out)
        check("ethiopic example compiles warning-free",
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
    expected_cmap = {0x20: "space", 0x1200: "uni1200",
                     0x1201: "uni1201", 0x1202: "uni1202",
                     0x1203: "uni1203", 0x1204: "uni1204",
                     0x1205: "uni1205", 0x1206: "uni1206"}
    by_fmt = cmap_by_format(font)
    check("Format 4 and 12 both bind the 8 codepoints",
          by_fmt.get(4) == expected_cmap
          and by_fmt.get(12) == expected_cmap,
          f"{by_fmt}")
    check("bboxes",
          [font["bbox"][g] for g in POST] == [
              (200, 0, 1000, 1650), (200, 0, 1000, 1500),
              (200, 380, 1000, 1500), (200, 0, 1000, 1500),
              (200, 0, 1000, 1500), (200, -420, 1000, 1500),
              (200, 0, 920, 1500)],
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
          font["head_bbox"] == (100, -420, 1000, 1650),
          f"{font['head_bbox']}")
    check("hhea ascent/descent/advanceWidthMax",
          font["hhea"] == (1650, -420, 1200), f"{font['hhea']}")
    check("OS/2 typo/win/x-height/cap-height",
          font["os2"] == (1650, -420, 1650, 420, 0, 0),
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
    check("1484 bytes, overall checksum 0xB1B0AFBA",
          font["bytes"] == 1484
          and font["checksum"] == 0xB1B0AFBA,
          f"{font['checksum']:#010x} bytes={font['bytes']}")

    # Omitting metrics(): only asymmetric ሆ drops.
    no_metrics = re.sub(r'metrics\("[^"]+"\) \{[^}]*\}\n',
                        "", code)
    rc, out, font = run_variant(no_metrics, outline)
    check("no metrics: ሆ 1200->1120, rest reproduced",
          rc == 0 and "warning" not in out.lower()
          and font["hmtx"]["uni1206"] == (1120, 200)
          and font["hmtx"]["uni1200"] == (1200, 200)
          and font["hmtx"]["uni1205"] == (1200, 200)
          and font["hmtx"]["space"] == (512, 0),
          f"rc={rc}")

    for value, codes in (("4096", ("TH202",)),
                         ("700", ("TH201", "TH202"))):
        old = 'metrics("ሆ") {\n  advance = 1200'
        assert code.count(old) == 1
        variant = code.replace(
            old, f'metrics("ሆ") {{\n  advance = {value}', 1)
        rc, out, font = run_variant(variant, outline)
        check(f"ሆ advance {value} (rsb 280) -> "
              f"{'+'.join(codes)} but builds",
              rc == 0 and all(c in out for c in codes)
              and font["hmtx"]["uni1206"] == (int(value), 200),
              f"rc={rc}")

    # No letter / script / ligature-dram / uni name binds.
    dead_batches = (
        ("syllable names bind nothing",
         ["ha", "hu", "hi", "haa", "hee", "he", "ho",
          "hoa", "hha", "la", "ma", "sa", "ra", "ba",
          "ta", "na", "ka", "wa", "za", "ya", "da",
          "ga", "pa", "fa", "va", "qa", "xa", "ca",
          "ja", "nya", "tza", "tsa", "ppa"]),
        ("script names bind nothing",
         ["Ha", "HA", "Hu", "ha-ethiopic", "ethiopic-ha",
          "ethiopicha", "haethiopic", "ethiopic",
          "amharic", "geez", "fidel", "syllableha",
          "ha-syllable", "letterha", "ha-letter",
          "capitalha", "ha.capital", "smallha"]),
        ("punctuation/digit/birr names bind nothing",
         ["wordspace", "ethiopicwordspace", "word-space",
          "ethiopic-wordspace", "fullstop",
          "ethiopicfullstop", "sectionmark", "digitone",
          "ethiopicdigitone", "numberten", "birr", "Birr",
          "ETB", "etb", "ethiopianbirr", "gemination",
          "vowellength"]),
        ("uni/u names bind nothing",
         ["uni1200", "u1200", "uni1207", "uni1361",
          "uni1362", "uni1369", "uni135F", "uni2D80",
          "uniAB01"]),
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
        named_src(["uni1200", "ሀ"]),
        named_outline(outline, ["uni1200", "ሀ"]))
    check("uni1200 + literal ሀ -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["ha", "ሀ"]),
        named_outline(outline, ["ha", "ሀ"]))
    check("ha dead next to literal ሀ",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "ha", "uni1200"]
          and cmap_by_format(font).get(4) == {0x1200: "uni1200"},
          f"rc={rc}")
    suffixed = ["ሀ.alt", "ሀ.capital", "ሀ.sc", "ሀ.smcp"]
    rc, out, font = run_variant(
        named_src(suffixed), named_outline(outline, suffixed))
    check("suffixed literals bind nothing, _1200.alt posts",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_1200.alt",
                                "_1200.capital", "_1200.sc",
                                "_1200.smcp"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    rc, out, _ = run_variant(
        named_src(["ሀ", "ሀ"]), named_outline(outline, ["ሀ"]))
    check("same literal twice -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")

    # Hoa/wordspace/full-stop/digit bind separately;
    # sequences dead.
    rc, out, font = run_variant(
        named_src(["ሀ", "ሇ", "፡", "።", "፩"]),
        named_outline(outline, ["ሀ", "ሇ", "፡", "።", "፩"]))
    check("ሀ/ሇ/፡/።/፩ bind separately",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "uni1200",
                                "uni1207", "uni1361",
                                "uni1362", "uni1369"]
          and cmap_by_format(font).get(4) == {
              0x1200: "uni1200", 0x1207: "uni1207",
              0x1361: "uni1361", 0x1362: "uni1362",
              0x1369: "uni1369"},
          f"rc={rc}")
    sequences = ["ሀሀሁ", "ሀሁሂ", "ሃሄ", "ሀ\u135f", "ሀ፡"]
    rc, out, font = run_variant(
        named_src(sequences),
        named_outline(outline, sequences))
    check("sequence names bind nothing",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [
              ".notdef", "_1200_1200_1201", "_1200_1201_1202",
              "_1203_1204", "_1200_135F", "_1200_1361"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    for label, names, order, cmap in (
            ("ሀሁሂ dead next to ሀ ሁ ሂ, parts bind",
             ["ሀሁሂ", "ሀ", "ሁ", "ሂ"],
             [".notdef", "_1200_1201_1202", "uni1200",
              "uni1201", "uni1202"],
             {0x1200: "uni1200", 0x1201: "uni1201",
              0x1202: "uni1202"}),
            ("ሃሄ dead next to ሃ and ሄ, parts bind",
             ["ሃሄ", "ሃ", "ሄ"],
             [".notdef", "_1203_1204", "uni1203", "uni1204"],
             {0x1203: "uni1203", 0x1204: "uni1204"}),
            ("ሀ፡ dead next to ሀ and ፡, parts bind",
             ["ሀ፡", "ሀ", "፡"],
             [".notdef", "_1200_1361", "uni1200", "uni1361"],
             {0x1200: "uni1200", 0x1361: "uni1361"}),
            ("gemination sequence dead next to ሀ",
             ["ሀ\u135f", "ሀ"],
             [".notdef", "_1200_135F", "uni1200"],
             {0x1200: "uni1200"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")

    # Rest of the script binds literally (unassigned
    # codepoints not included).
    def assigned(ranges):
        cps = []
        for lo, hi in ranges:
            cps.extend(range(lo, hi + 1))
        return cps

    for label, cps, first, last, fmt in (
            ("Ethiopic syllables U+1200..1248 (73) bind",
             assigned([(0x1200, 0x1248)]),
             (0x1200, "uni1200"), (0x1248, "uni1248"), 4),
            ("Ethiopic syllables with gaps (16) bind",
             assigned([(0x124A, 0x124D), (0x1250, 0x1256),
                       (0x1258, 0x1258), (0x125A, 0x125D)]),
             (0x124A, "uni124A"), (0x125D, "uni125D"), 4),
            ("Ethiopic syllables U+1260..1288 (41) bind",
             assigned([(0x1260, 0x1288)]),
             (0x1260, "uni1260"), (0x1288, "uni1288"), 4),
            ("Ethiopic syllables with gaps (68) bind",
             assigned([(0x128A, 0x128D), (0x1290, 0x12B0),
                       (0x12B2, 0x12B5), (0x12B8, 0x12BE),
                       (0x12C0, 0x12C0), (0x12C2, 0x12C5),
                       (0x12C8, 0x12D6)]),
             (0x128A, "uni128A"), (0x12D6, "uni12D6"), 4),
            ("Ethiopic syllables U+12D8..1310 (57) bind",
             assigned([(0x12D8, 0x1310)]),
             (0x12D8, "uni12D8"), (0x1310, "uni1310"), 4),
            ("Ethiopic syllables with gaps (71) bind",
             assigned([(0x1312, 0x1315), (0x1318, 0x135A)]),
             (0x1312, "uni1312"), (0x135A, "uni135A"), 4),
            ("combining/punctuation/digits (32) bind",
             assigned([(0x135D, 0x137C)]),
             (0x135D, "uni135D"), (0x137C, "uni137C"), 4),
            ("Ethiopic Supplement (26) binds",
             assigned([(0x1380, 0x1399)]),
             (0x1380, "uni1380"), (0x1399, "uni1399"), 4),
            ("Ethiopic Extended (79) binds",
             assigned([(0x2D80, 0x2D96), (0x2DA0, 0x2DA6),
                       (0x2DA8, 0x2DAE), (0x2DB0, 0x2DB6),
                       (0x2DB8, 0x2DBE), (0x2DC0, 0x2DC6),
                       (0x2DC8, 0x2DCE), (0x2DD0, 0x2DD6),
                       (0x2DD8, 0x2DDE)]),
             (0x2D80, "uni2D80"), (0x2DDE, "uni2DDE"), 4),
            ("Ethiopic Extended-A (32) binds",
             assigned([(0xAB01, 0xAB06), (0xAB09, 0xAB0E),
                       (0xAB11, 0xAB16), (0xAB20, 0xAB26),
                       (0xAB28, 0xAB2E)]),
             (0xAB01, "uniAB01"), (0xAB2E, "uniAB2E"), 4),
            ("Ethiopic Extended-B (28) binds in Format 12",
             assigned([(0x1E7E0, 0x1E7E6), (0x1E7E8, 0x1E7EB),
                       (0x1E7ED, 0x1E7EE), (0x1E7F0, 0x1E7FE)]),
             (0x1E7E0, "u1E7E0"), (0x1E7FE, "u1E7FE"), 12)):
        names = [chr(cp) for cp in cps]
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        cmap = cmap_by_format(font).get(fmt, {}) if font else {}
        check(label,
              rc == 0 and len(cmap) == len(names)
              and cmap.get(first[0]) == first[1]
              and cmap.get(last[0]) == last[1],
              f"rc={rc} cmap={len(cmap)}")
    # No automatic advance.
    auto = ["\u135f", "ሀ", "ሇ", "፡", "።", "፩"]
    rect = {"contours": [[
        {"x": 150, "y": 0, "onCurve": True},
        {"x": 950, "y": 0, "onCurve": True},
        {"x": 950, "y": 700, "onCurve": True},
        {"x": 150, "y": 700, "onCurve": True}]]}
    rc, out, font = run_variant(
        named_src(auto),
        {"unitsPerEm": 2048,
         "glyphs": {n: copy.deepcopy(rect) for n in auto}})
    check("advance is not automatic (1100)",
          rc == 0 and "warning" not in out.lower()
          and [font["hmtx"][g] for g in
               ("uni135F", "uni1200", "uni1207", "uni1361",
                "uni1362", "uni1369")]
          == [(1100, 150)] * 6,
          f"rc={rc}")

    # Range bits isolated.
    for label, names, ur, cp in (
            ("ሀ alone", ["ሀ"], (0, 0, 0, 0), (0, 0)),
            ("ሇ alone", ["ሇ"], (0, 0, 0, 0), (0, 0)),
            ("wordspace alone", ["፡"], (0, 0, 0, 0), (0, 0)),
            ("digit alone", ["፩"], (0, 0, 0, 0), (0, 0)),
            ("combining alone", ["\u135f"], (0, 0, 0, 0), (0, 0)),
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

    for glyph in ("ሀ", "ሁ", "ሃ", "ሄ", "ህ", "ሆ"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "Baseline"), outline)
        check(f"{glyph} Baseline accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        insert_selector("ሂ", "Baseline"), outline)
    check("ሂ Baseline -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        insert_selector("ሀ", "CapHeight"), outline)
    check("ሀ CapHeight accepted, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("ሁ", "ሂ", "ሃ", "ሄ", "ህ", "ሆ"):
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
    for glyph in ("ሁ", "ህ", "ሆ"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    for glyph in ("ሀ", "ሂ"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle -> TH068",
              rc == 1 and "TH068" in out, f"rc={rc}")
    for glyph in ("ሃ", "ሄ"):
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

    for glyph in ("ሀ", "ሁ", "ሃ", "ሄ", "ህ", "ሆ"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "Baseline", "Bottom"),
            outline)
        check(f"{glyph} Baseline replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        replace_selector("ሂ", "Baseline", "Bottom"), outline)
    check("ሂ Baseline replacing Extremes.Bottom -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        replace_selector("ሀ", "CapHeight", "Top"), outline)
    check("ሀ CapHeight replaces Extremes.Top, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("ሁ", "ህ", "ሆ"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "HorizontalBar.Middle",
                             "Bottom"),
            outline)
        check(f"{glyph} HorizontalBar replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    for glyph, diag in (("ሀ", "TH068"), ("ሂ", "TH068"),
                        ("ሃ", "TH004"), ("ሄ", "TH004")):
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
        check(f"{doc} mentions ethiopic example",
              "ethiopic-syllables.tsharp" in text
              and "outline-ethiopic.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
