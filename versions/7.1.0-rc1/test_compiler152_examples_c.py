#!/usr/bin/env python3
"""compiler152 system C: georgian-letters example.

Pins the measured behaviour documented for
examples/georgian-letters.tsharp (literal ა / ბ / გ / დ /
ე / ვ / ზ): the example compiles warning-free and reads
back with the documented glyph order (uniXXXX post
names), bboxes, instruction lengths, hmtx, vertical
metrics and no GSUB/GPOS/GDEF/COLR/CPAL table; cmap
Format 4 and 12 both bind the 8 documented codepoints;
case/script conversion is not made (no GSUB/GPOS/GDEF),
the Mtavruli / Asomtavruli / Nuskhuri forms bind
separately, sequence names (ააბ / აბგ / ა + combining
diaeresis / Აა / Ⴀⴀ) are dead while the parts bind
separately; no letter name (fi included), script name,
lari-sign name or uni/u name binds; uni10D0 declared
next to literal ა stops with TH050 while an coexists
dead and suffixed literals bind nothing; the same
literal twice is TH050; the rest of the script
(Asomtavruli 40, Mkhedruli + separator + modifier 48,
Mtavruli 46, Nuskhuri 40, lari sign) binds literally
and no advance is automatic; OS/2 ulUnicodeRange 0x1
and ulCodePageRange 0 split as ა (and Ა / Ⴀ / ⴀ / ₾ /
ჼ / ჻) alone 0/0, space alone 0x1/0, Latin A alone
0x1/0x20000001; omitting metrics() drops only the
asymmetric ზ 1200 -> 1150, advance 4096 warns TH202
and 700 warns TH201 + TH202 but both build; Baseline
is accepted on ა / ბ / დ / ე / ვ / ზ (replacing
Extremes.Bottom, ბ and ვ despite their 300 / -500
parts) but TH004 on გ; CapHeight is accepted only on
ა (top 1750 = head.yMax, replacing Extremes.Top,
sCapHeight stays 0) and TH004 on the rest at top 1600;
XHeight / Descender are TH004 on all seven (Descender
including ვ at -500); HorizontalBar.Middle is accepted
on ბ / ვ / ზ (replacing Extremes.Bottom), TH068 on
ა / გ and TH004 on დ / ე; VerticalPair.Leftmost is
accepted on all seven and replacing Extremes.Left works
on all seven; and the examples/ file list, setup.py
EXAMPLES and MANIFEST.in examples entries agree
mechanically (checked with no generated file left in
examples/).

Counts here are this suite only.  Not a GA/freeze/
completion declaration; beta2 maintenance mode, version
unchanged.  Shaper behaviour (case conversion between
Mkhedruli, Mtavruli, Asomtavruli and Nuskhuri,
small-cap substitution, combining-mark placement,
fallback) and rasterizer rendering (including vertical
writing) are not verified by this suite.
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
EXAMPLE = ROOT / "examples" / "georgian-letters.tsharp"
OUTLINE = ROOT / "examples" / "outline-georgian.json"
RESULTS = []
GLYPHS = ["ა", "ბ", "გ", "დ", "ე", "ვ", "ზ"]
POST = ["uni10D0", "uni10D1", "uni10D2", "uni10D3",
        "uni10D4", "uni10D5", "uni10D6"]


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
    shape = outline["glyphs"]["გ"]
    return {"unitsPerEm": 2048,
            "glyphs": {n: copy.deepcopy(shape) for n in names}}


def main():
    src = EXAMPLE.read_text(encoding="utf-8")
    code = src[src.index('metrics("ა")'):]
    outline = json.loads(OUTLINE.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "georgian.ttf"
        r = run_cli(EXAMPLE, OUTLINE, out)
        check("georgian example compiles warning-free",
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
    expected_cmap = {0x20: "space", 0x10D0: "uni10D0",
                     0x10D1: "uni10D1", 0x10D2: "uni10D2",
                     0x10D3: "uni10D3", 0x10D4: "uni10D4",
                     0x10D5: "uni10D5", 0x10D6: "uni10D6"}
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
    check("1488 bytes, overall checksum 0xB1B0AFBA",
          font["bytes"] == 1488
          and font["checksum"] == 0xB1B0AFBA,
          f"{font['checksum']:#010x} bytes={font['bytes']}")

    # Omitting metrics(): only asymmetric ზ drops.
    no_metrics = re.sub(r'metrics\("[^"]+"\) \{[^}]*\}\n',
                        "", code)
    rc, out, font = run_variant(no_metrics, outline)
    check("no metrics: ზ 1200->1150, rest reproduced",
          rc == 0 and "warning" not in out.lower()
          and font["hmtx"]["uni10D6"] == (1150, 200)
          and font["hmtx"]["uni10D0"] == (1200, 200)
          and font["hmtx"]["uni10D5"] == (1200, 200)
          and font["hmtx"]["space"] == (512, 0),
          f"rc={rc}")

    for value, codes in (("4096", ("TH202",)),
                         ("700", ("TH201", "TH202"))):
        old = 'metrics("ზ") {\n  advance = 1200'
        assert code.count(old) == 1
        variant = code.replace(
            old, f'metrics("ზ") {{\n  advance = {value}', 1)
        rc, out, font = run_variant(variant, outline)
        check(f"ზ advance {value} (rsb 250) -> "
              f"{'+'.join(codes)} but builds",
              rc == 0 and all(c in out for c in codes)
              and font["hmtx"]["uni10D6"] == (int(value), 200),
              f"rc={rc}")

    # No letter / script / lari / uni name binds.
    dead_batches = (
        ("letter names bind nothing (fi too)",
         ["an", "ban", "gan", "don", "en", "vin", "zen",
          "tan", "in", "kan", "las", "man", "nar", "on",
          "par", "zhar", "rae", "san", "tar", "un", "phar",
          "khar", "ghan", "qar", "shin", "chin", "can",
          "jil", "cil", "char", "xan", "jhan", "hae", "he",
          "hie", "we", "har", "hoe", "fi", "yn", "elifi",
          "ain", "aen"]),
        ("script names bind nothing",
         ["georgianan", "an-georgian", "georgian-an",
          "angeorgian", "georgian", "mkhedruli", "mtavruli",
          "asomtavruli", "nuskhuri", "anmkhedruli",
          "mkhedrulian", "capitalan", "an.capital", "An",
          "AN", "Ban", "a-georgian", "georgian-a",
          "letteran", "anletter"]),
        ("lari-sign names bind nothing (lari too)",
         ["lari", "Lari", "larisign", "lari-sign", "gel",
          "GEL", "georgianlari"]),
        ("uni/u names bind nothing",
         ["uni10D0", "u10D0", "uni1C90", "uni10A0",
          "uni2D00", "uni20BE"]),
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
        named_src(["uni10D0", "ა"]),
        named_outline(outline, ["uni10D0", "ა"]))
    check("uni10D0 + literal ა -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["an", "ა"]),
        named_outline(outline, ["an", "ა"]))
    check("an dead next to literal ა",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "an", "uni10D0"]
          and cmap_by_format(font).get(4) == {0x10D0: "uni10D0"},
          f"rc={rc}")
    suffixed = ["ა.alt", "ა.capital", "ა.sc", "ა.smcp"]
    rc, out, font = run_variant(
        named_src(suffixed), named_outline(outline, suffixed))
    check("suffixed literals bind nothing, _10D0.alt posts",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_10D0.alt",
                                "_10D0.capital", "_10D0.sc",
                                "_10D0.smcp"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    rc, out, _ = run_variant(
        named_src(["ა", "ა"]), named_outline(outline, ["ა"]))
    check("same literal twice -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")

    # Case/script forms bind separately; sequences dead.
    rc, out, font = run_variant(
        named_src(["ა", "Ა", "Ⴀ", "ⴀ"]),
        named_outline(outline, ["ა", "Ა", "Ⴀ", "ⴀ"]))
    check("ა/Ა/Ⴀ/ⴀ bind separately",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "uni10D0",
                                "uni1C90", "uni10A0", "uni2D00"]
          and cmap_by_format(font).get(4) == {
              0x10D0: "uni10D0", 0x1C90: "uni1C90",
              0x10A0: "uni10A0", 0x2D00: "uni2D00"},
          f"rc={rc}")
    sequences = ["ააბ", "აბგ", "ა̈", "Აა", "Ⴀⴀ"]
    rc, out, font = run_variant(
        named_src(sequences),
        named_outline(outline, sequences))
    check("sequence names bind nothing",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [
              ".notdef", "_10D0_10D0_10D1", "_10D0_10D1_10D2",
              "_10D0_0308", "_1C90_10D0", "_10A0_2D00"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    for label, names, order, cmap in (
            ("ააბ dead next to ა and ბ, parts bind",
             ["ააბ", "ა", "ბ"],
             [".notdef", "_10D0_10D0_10D1", "uni10D0",
              "uni10D1"],
             {0x10D0: "uni10D0", 0x10D1: "uni10D1"}),
            ("Აა dead next to Ა and ა, parts bind",
             ["Აა", "Ა", "ა"],
             [".notdef", "_1C90_10D0", "uni1C90", "uni10D0"],
             {0x1C90: "uni1C90", 0x10D0: "uni10D0"}),
            ("Ⴀⴀ dead next to Ⴀ and ⴀ, parts bind",
             ["Ⴀⴀ", "Ⴀ", "ⴀ"],
             [".notdef", "_10A0_2D00", "uni10A0", "uni2D00"],
             {0x10A0: "uni10A0", 0x2D00: "uni2D00"}),
            ("diaeresis sequence dead next to ა",
             ["ა̈", "ა"],
             [".notdef", "_10D0_0308", "uni10D0"],
             {0x10D0: "uni10D0"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")

    # Rest of the script binds literally (unassigned
    # codepoints not included).
    for label, cps, first, last in (
            ("asomtavruli (40) bind",
             list(range(0x10A0, 0x10C6)) + [0x10C7, 0x10CD],
             (0x10A0, "uni10A0"), (0x10CD, "uni10CD")),
            ("mkhedruli+separator+modifier (48) bind",
             list(range(0x10D0, 0x10FB)) + [0x10FB, 0x10FC]
             + list(range(0x10FD, 0x1100)),
             (0x10D0, "uni10D0"), (0x10FF, "uni10FF")),
            ("mtavruli (46) bind",
             list(range(0x1C90, 0x1CBB))
             + list(range(0x1CBD, 0x1CC0)),
             (0x1C90, "uni1C90"), (0x1CBF, "uni1CBF")),
            ("nuskhuri (40) bind",
             list(range(0x2D00, 0x2D26)) + [0x2D27, 0x2D2D],
             (0x2D00, "uni2D00"), (0x2D2D, "uni2D2D")),
            ("lari sign U+20BE binds literally",
             [0x20BE],
             (0x20BE, "uni20BE"), (0x20BE, "uni20BE"))):
        names = [chr(cp) for cp in cps]
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        cmap = cmap_by_format(font).get(4, {}) if font else {}
        check(label,
              rc == 0 and len(cmap) == len(names)
              and cmap.get(first[0]) == first[1]
              and cmap.get(last[0]) == last[1],
              f"rc={rc} cmap={len(cmap)}")
    # No automatic advance.
    auto = ["ჼ", "჻", "ა", "Ა", "Ⴀ", "ⴀ"]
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
               ("uni10FC", "uni10FB", "uni10D0", "uni1C90",
                "uni10A0", "uni2D00")]
          == [(1100, 150)] * 6,
          f"rc={rc}")

    # Range bits isolated.
    for label, names, ur, cp in (
            ("ა alone", ["ა"], (0, 0, 0, 0), (0, 0)),
            ("Ა alone", ["Ა"], (0, 0, 0, 0), (0, 0)),
            ("Ⴀ alone", ["Ⴀ"], (0, 0, 0, 0), (0, 0)),
            ("ⴀ alone", ["ⴀ"], (0, 0, 0, 0), (0, 0)),
            ("lari sign alone", ["₾"], (0, 0, 0, 0), (0, 0)),
            ("modifier alone", ["ჼ"], (0, 0, 0, 0), (0, 0)),
            ("separator alone", ["჻"], (0, 0, 0, 0), (0, 0)),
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

    for glyph in ("ა", "ბ", "დ", "ე", "ვ", "ზ"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "Baseline"), outline)
        check(f"{glyph} Baseline accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        insert_selector("გ", "Baseline"), outline)
    check("გ Baseline -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        insert_selector("ა", "CapHeight"), outline)
    check("ა CapHeight accepted, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("ბ", "გ", "დ", "ე", "ვ", "ზ"):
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
    for glyph in ("ბ", "ვ", "ზ"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    for glyph in ("ა", "გ"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle -> TH068",
              rc == 1 and "TH068" in out, f"rc={rc}")
    for glyph in ("დ", "ე"):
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

    for glyph in ("ა", "ბ", "დ", "ე", "ვ", "ზ"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "Baseline", "Bottom"),
            outline)
        check(f"{glyph} Baseline replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        replace_selector("გ", "Baseline", "Bottom"), outline)
    check("გ Baseline replacing Extremes.Bottom -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        replace_selector("ა", "CapHeight", "Top"), outline)
    check("ა CapHeight replaces Extremes.Top, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("ბ", "ვ", "ზ"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "HorizontalBar.Middle",
                             "Bottom"),
            outline)
        check(f"{glyph} HorizontalBar replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    for glyph, diag in (("ა", "TH068"), ("გ", "TH068"),
                        ("დ", "TH004"), ("ე", "TH004")):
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
        check(f"{doc} mentions georgian example",
              "georgian-letters.tsharp" in text
              and "outline-georgian.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
