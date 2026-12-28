#!/usr/bin/env python3
"""compiler153 system C: armenian-letters example.

Pins the measured behaviour documented for
examples/armenian-letters.tsharp (literal ա / բ / գ / դ /
ե / զ / է): the example compiles warning-free and reads
back with the documented glyph order (uniXXXX post
names), bboxes, instruction lengths, hmtx, vertical
metrics and no GSUB/GPOS/GDEF/COLR/CPAL table; cmap
Format 4 and 12 both bind the 8 documented codepoints;
case conversion and ligature substitution are not made
(no GSUB/GPOS/GDEF), the capital / ligature / dram forms
bind separately, sequence names (աաբ / աբգ / եւ / Աա /
ա + combining diaeresis) are dead while the parts bind
separately; no letter name, script/case name,
ligature/dram name (ev and dram included) or uni/u name
binds; uni0561 declared next to literal ա stops with
TH050 while ayb coexists dead and suffixed literals bind
nothing; the same literal twice is TH050; the rest of
the script (capitals 38, modifier/punctuation 7,
small+ligature 41, punctuation/eternity/dram 5,
presentation-form ligatures 5) binds literally and no
advance is automatic; OS/2 ulUnicodeRange 0x1 and
ulCodePageRange 0 split as ա (and Ա / և / ֏ / ՙ) alone
0/0, space alone 0x1/0, Latin A alone 0x1/0x20000001;
omitting metrics() drops only the asymmetric է
1200 -> 1100, advance 4096 warns TH202 and 700 warns
TH201 + TH202 but both build; Baseline is accepted on
ա / բ / դ / ե / զ / է (replacing Extremes.Bottom, բ and
զ despite their 300 / -450 parts) but TH004 on գ;
CapHeight is accepted only on ա (top 1700 = head.yMax,
replacing Extremes.Top, sCapHeight stays 0) and TH004
on the rest at top 1550; XHeight / Descender are TH004
on all seven (Descender including զ at -450);
HorizontalBar.Middle is accepted on բ / զ / է
(replacing Extremes.Bottom), TH068 on ա / գ and TH004
on դ / ե; VerticalPair.Leftmost is accepted on all
seven and replacing Extremes.Left works on all seven;
and the examples/ file list, setup.py EXAMPLES and
MANIFEST.in examples entries agree mechanically
(checked with no generated file left in examples/).

Counts here are this suite only.  Not a GA/freeze/
completion declaration; beta2 maintenance mode, version
unchanged.  Shaper behaviour (case conversion, ligature
substitution of ե + ւ to և, small-cap substitution,
combining-mark placement, fallback) and rasterizer
rendering (including vertical writing) are not verified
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
EXAMPLE = ROOT / "examples" / "armenian-letters.tsharp"
OUTLINE = ROOT / "examples" / "outline-armenian.json"
RESULTS = []
GLYPHS = ["ա", "բ", "գ", "դ", "ե", "զ", "է"]
POST = ["uni0561", "uni0562", "uni0563", "uni0564",
        "uni0565", "uni0566", "uni0567"]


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
    shape = outline["glyphs"]["գ"]
    return {"unitsPerEm": 2048,
            "glyphs": {n: copy.deepcopy(shape) for n in names}}


def main():
    src = EXAMPLE.read_text(encoding="utf-8")
    code = src[src.index('metrics("ա")'):]
    outline = json.loads(OUTLINE.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "armenian.ttf"
        r = run_cli(EXAMPLE, OUTLINE, out)
        check("armenian example compiles warning-free",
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
    expected_cmap = {0x20: "space", 0x561: "uni0561",
                     0x562: "uni0562", 0x563: "uni0563",
                     0x564: "uni0564", 0x565: "uni0565",
                     0x566: "uni0566", 0x567: "uni0567"}
    by_fmt = cmap_by_format(font)
    check("Format 4 and 12 both bind the 8 codepoints",
          by_fmt.get(4) == expected_cmap
          and by_fmt.get(12) == expected_cmap,
          f"{by_fmt}")
    check("bboxes",
          [font["bbox"][g] for g in POST] == [
              (200, 0, 1000, 1700), (200, 0, 1000, 1550),
              (200, 400, 1000, 1550), (200, 0, 1000, 1550),
              (200, 0, 1000, 1550), (200, -450, 1000, 1550),
              (200, 0, 900, 1550)],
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
          font["head_bbox"] == (100, -450, 1000, 1700),
          f"{font['head_bbox']}")
    check("hhea ascent/descent/advanceWidthMax",
          font["hhea"] == (1700, -450, 1200), f"{font['hhea']}")
    check("OS/2 typo/win/x-height/cap-height",
          font["os2"] == (1700, -450, 1700, 450, 0, 0),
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

    # Omitting metrics(): only asymmetric է drops.
    no_metrics = re.sub(r'metrics\("[^"]+"\) \{[^}]*\}\n',
                        "", code)
    rc, out, font = run_variant(no_metrics, outline)
    check("no metrics: է 1200->1100, rest reproduced",
          rc == 0 and "warning" not in out.lower()
          and font["hmtx"]["uni0567"] == (1100, 200)
          and font["hmtx"]["uni0561"] == (1200, 200)
          and font["hmtx"]["uni0566"] == (1200, 200)
          and font["hmtx"]["space"] == (512, 0),
          f"rc={rc}")

    for value, codes in (("4096", ("TH202",)),
                         ("700", ("TH201", "TH202"))):
        old = 'metrics("է") {\n  advance = 1200'
        assert code.count(old) == 1
        variant = code.replace(
            old, f'metrics("է") {{\n  advance = {value}', 1)
        rc, out, font = run_variant(variant, outline)
        check(f"է advance {value} (rsb 300) -> "
              f"{'+'.join(codes)} but builds",
              rc == 0 and all(c in out for c in codes)
              and font["hmtx"]["uni0567"] == (int(value), 200),
              f"rc={rc}")

    # No letter / script / ligature-dram / uni name binds.
    dead_batches = (
        ("letter names bind nothing",
         ["ayb", "ben", "gim", "da", "ech", "za", "eh",
          "et", "to", "zhe", "ini", "liwn", "xeh", "ca",
          "ken", "ho", "ja", "ghad", "cheh", "men", "yi",
          "now", "sha", "vo", "cha", "peh", "jheh", "ra",
          "seh", "vew", "tiwn", "reh", "co", "yiwn",
          "piwr", "keh", "oh", "feh"]),
        ("script/case names bind nothing",
         ["Ayb", "Ben", "AYB", "ayb-armenian",
          "armenian-ayb", "armenianayb", "armenian",
          "aybarmenian", "capitalayb", "ayb.capital",
          "a-armenian", "armenian-a", "letterayb",
          "aybletter", "smallayb", "ayb.small"]),
        ("ligature/dram names bind nothing (ev/dram too)",
         ["echyiwn", "ech-yiwn", "ech_yiwn", "ev", "dram",
          "Dram", "dramsign", "dram-sign", "amd", "AMD",
          "armeniandram", "mennow", "menech", "menini",
          "vewnow", "menxeh"]),
        ("uni/u names bind nothing",
         ["uni0561", "u0561", "uni0531", "uni0587",
          "uni058F", "uniFB13"]),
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
        named_src(["uni0561", "ա"]),
        named_outline(outline, ["uni0561", "ա"]))
    check("uni0561 + literal ա -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["ayb", "ա"]),
        named_outline(outline, ["ayb", "ա"]))
    check("ayb dead next to literal ա",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "ayb", "uni0561"]
          and cmap_by_format(font).get(4) == {0x561: "uni0561"},
          f"rc={rc}")
    suffixed = ["ա.alt", "ա.capital", "ա.sc", "ա.smcp"]
    rc, out, font = run_variant(
        named_src(suffixed), named_outline(outline, suffixed))
    check("suffixed literals bind nothing, _0561.alt posts",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_0561.alt",
                                "_0561.capital", "_0561.sc",
                                "_0561.smcp"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    rc, out, _ = run_variant(
        named_src(["ա", "ա"]), named_outline(outline, ["ա"]))
    check("same literal twice -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")

    # Capital/ligature/dram bind separately; sequences dead.
    rc, out, font = run_variant(
        named_src(["ա", "Ա", "և", "֏"]),
        named_outline(outline, ["ա", "Ա", "և", "֏"]))
    check("ա/Ա/և/֏ bind separately",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "uni0561",
                                "uni0531", "uni0587", "uni058F"]
          and cmap_by_format(font).get(4) == {
              0x561: "uni0561", 0x531: "uni0531",
              0x587: "uni0587", 0x58F: "uni058F"},
          f"rc={rc}")
    sequences = ["աաբ", "աբգ", "եւ", "Աա", "ա\u0308"]
    rc, out, font = run_variant(
        named_src(sequences),
        named_outline(outline, sequences))
    check("sequence names bind nothing",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [
              ".notdef", "_0561_0561_0562", "_0561_0562_0563",
              "_0565_0582", "_0531_0561", "_0561_0308"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    for label, names, order, cmap in (
            ("եւ dead next to ե and ւ, parts bind",
             ["եւ", "ե", "ւ"],
             [".notdef", "_0565_0582", "uni0565", "uni0582"],
             {0x565: "uni0565", 0x582: "uni0582"}),
            ("աաբ dead next to ա and բ, parts bind",
             ["աաբ", "ա", "բ"],
             [".notdef", "_0561_0561_0562", "uni0561",
              "uni0562"],
             {0x561: "uni0561", 0x562: "uni0562"}),
            ("Աա dead next to Ա and ա, parts bind",
             ["Աա", "Ա", "ա"],
             [".notdef", "_0531_0561", "uni0531", "uni0561"],
             {0x531: "uni0531", 0x561: "uni0561"}),
            ("diaeresis sequence dead next to ա",
             ["ա\u0308", "ա"],
             [".notdef", "_0561_0308", "uni0561"],
             {0x561: "uni0561"})):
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
            ("capitals (38) bind",
             list(range(0x531, 0x557)),
             (0x531, "uni0531"), (0x556, "uni0556")),
            ("modifier/punctuation (7) bind",
             list(range(0x559, 0x560)),
             (0x559, "uni0559"), (0x55F, "uni055F")),
            ("turned/small/ligature (41) bind",
             list(range(0x560, 0x589)),
             (0x560, "uni0560"), (0x588, "uni0588")),
            ("punctuation/eternity/dram (5) bind",
             [0x589, 0x58A, 0x58D, 0x58E, 0x58F],
             (0x589, "uni0589"), (0x58F, "uni058F")),
            ("presentation-form ligatures (5) bind",
             list(range(0xFB13, 0xFB18)),
             (0xFB13, "uniFB13"), (0xFB17, "uniFB17"))):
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
    auto = ["ՙ", "ա", "Ա", "և", "֏", "ե"]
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
               ("uni0559", "uni0561", "uni0531", "uni0587",
                "uni058F", "uni0565")]
          == [(1100, 150)] * 6,
          f"rc={rc}")

    # Range bits isolated.
    for label, names, ur, cp in (
            ("ա alone", ["ա"], (0, 0, 0, 0), (0, 0)),
            ("Ա alone", ["Ա"], (0, 0, 0, 0), (0, 0)),
            ("և alone", ["և"], (0, 0, 0, 0), (0, 0)),
            ("֏ alone", ["֏"], (0, 0, 0, 0), (0, 0)),
            ("modifier alone", ["ՙ"], (0, 0, 0, 0), (0, 0)),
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

    for glyph in ("ա", "բ", "դ", "ե", "զ", "է"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "Baseline"), outline)
        check(f"{glyph} Baseline accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        insert_selector("գ", "Baseline"), outline)
    check("գ Baseline -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        insert_selector("ա", "CapHeight"), outline)
    check("ա CapHeight accepted, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("բ", "գ", "դ", "ե", "զ", "է"):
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
    for glyph in ("բ", "զ", "է"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    for glyph in ("ա", "գ"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle -> TH068",
              rc == 1 and "TH068" in out, f"rc={rc}")
    for glyph in ("դ", "ե"):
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

    for glyph in ("ա", "բ", "դ", "ե", "զ", "է"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "Baseline", "Bottom"),
            outline)
        check(f"{glyph} Baseline replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        replace_selector("գ", "Baseline", "Bottom"), outline)
    check("գ Baseline replacing Extremes.Bottom -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        replace_selector("ա", "CapHeight", "Top"), outline)
    check("ա CapHeight replaces Extremes.Top, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("բ", "զ", "է"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "HorizontalBar.Middle",
                             "Bottom"),
            outline)
        check(f"{glyph} HorizontalBar replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    for glyph, diag in (("ա", "TH068"), ("գ", "TH068"),
                        ("դ", "TH004"), ("ե", "TH004")):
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
        check(f"{doc} mentions armenian example",
              "armenian-letters.tsharp" in text
              and "outline-armenian.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
