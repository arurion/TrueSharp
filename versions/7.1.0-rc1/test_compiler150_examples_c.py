#!/usr/bin/env python3
"""compiler150 system C: thai-letters example.

Pins the measured behaviour documented for
examples/thai-letters.tsharp (literal ก / ข / ค / ง /
จ / น / ม): the example compiles warning-free and reads
back with the documented glyph order (uni0Exx post
names), bboxes, instruction lengths, hmtx, vertical
metrics and no GSUB/GPOS/GDEF/COLR/CPAL table; cmap
Format 4 and 12 both bind the 8 documented codepoints;
mark positioning/stacking and clusters are not made (no
GSUB/GPOS/GDEF), sequence names (กา / กิ / เก / กำ /
กํา / ก์ and clusters กร / ทร) are dead while the parts
bind separately; no hyphenated, camelCase, concatenated,
bare, vowel/mark, digit/sign/currency (baht included)
or uni/u name binds; uni0E01 declared next to literal ก
stops with TH050 while kokai and ก.alt coexist dead; the
same literal twice is TH050; the rest of the block
(consonants, paiyannoi/sara group, above/below marks,
baht, preposed vowels, tone marks, fongman/digits/signs)
binds literally, combining marks and spacing vowels get
no automatic zero advance, and the word-break/joining
controls U+200B/U+200C/U+200D bind only as literals
(zwsp/zwnj/zwj dead); OS/2 ulUnicodeRange 0x1 and
ulCodePageRange 0 split as Thai ก (and baht / a Thai
digit) alone 0/0, space alone 0x1/0, Latin A alone
0x1/0x20000001; omitting metrics() drops only the
asymmetric ม 1200 -> 1150, advance 4096 warns TH202 and
700 warns TH201 + TH202 but both build; Baseline is
accepted on ก / ข / ง / จ / น / ม (replacing
Extremes.Bottom, ข and น despite their 300 / -500 parts)
but TH004 on ค; CapHeight is accepted only on ก (top
1750 = head.yMax, replacing Extremes.Top, sCapHeight
stays 0) and TH004 on the rest at top 1600; XHeight /
Descender are TH004 on all seven (Descender including
น at -500); HorizontalBar.Middle is accepted on
ข / น / ม (replacing Extremes.Bottom), TH068 on ก / ค
and TH004 on ง / จ; VerticalPair.Leftmost is accepted
on all seven and replacing Extremes.Left works on all
seven; and the examples/ file list, setup.py EXAMPLES
and MANIFEST.in examples entries agree mechanically.

Counts here are this suite only.  Not a GA/freeze/
completion declaration; beta2 maintenance mode, version
unchanged.  Shaper behaviour (above/below mark and
tone-mark positioning and stacking, preposed-vowel
placement, sara am decomposition, thanthakhat
silencing, cluster formation, word breaking at ZWSP,
fallback) and rasterizer rendering are not verified by
this suite.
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
EXAMPLE = ROOT / "examples" / "thai-letters.tsharp"
OUTLINE = ROOT / "examples" / "outline-thai.json"
RESULTS = []
GLYPHS = ["ก", "ข", "ค", "ง", "จ", "น", "ม"]
POST = ["uni0E01", "uni0E02", "uni0E04", "uni0E07",
        "uni0E08", "uni0E19", "uni0E21"]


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
    shape = outline["glyphs"]["ค"]
    return {"unitsPerEm": 2048,
            "glyphs": {n: copy.deepcopy(shape) for n in names}}


def main():
    src = EXAMPLE.read_text(encoding="utf-8")
    code = src[src.index('metrics("ก")'):]
    outline = json.loads(OUTLINE.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "thai.ttf"
        r = run_cli(EXAMPLE, OUTLINE, out)
        check("thai example compiles warning-free",
              r.returncode == 0 and "warning" not in
              (r.stdout + r.stderr).lower(),
              f"rc={r.returncode}")
        font = materialise(out)
    check("glyph order (uni0Exx post names)",
          font["order"] == [".notdef"] + POST + ["space"],
          f"{font['order']}")
    subs = {(fmt, pid, eid) for fmt, pid, eid, _
            in font["cmap_subs"]}
    check("cmap subtable formats/platforms",
          subs == {(4, 3, 1), (12, 3, 10)}, f"{subs}")
    expected_cmap = {0x20: "space", 0x0E01: "uni0E01",
                     0x0E02: "uni0E02", 0x0E04: "uni0E04",
                     0x0E07: "uni0E07", 0x0E08: "uni0E08",
                     0x0E19: "uni0E19", 0x0E21: "uni0E21"}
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
    check("1568 bytes, overall checksum 0xB1B0AFBA",
          font["bytes"] == 1568
          and font["checksum"] == 0xB1B0AFBA,
          f"{font['checksum']:#010x} bytes={font['bytes']}")

    # Omitting metrics(): only asymmetric ม drops.
    no_metrics = re.sub(r'metrics\("[^"]+"\) \{[^}]*\}\n',
                        "", code)
    rc, out, font = run_variant(no_metrics, outline)
    check("no metrics: ม 1200->1150, rest reproduced",
          rc == 0 and "warning" not in out.lower()
          and font["hmtx"]["uni0E21"] == (1150, 200)
          and font["hmtx"]["uni0E01"] == (1200, 200)
          and font["hmtx"]["uni0E19"] == (1200, 200)
          and font["hmtx"]["space"] == (512, 0),
          f"rc={rc}")

    for value, codes in (("4096", ("TH202",)),
                         ("700", ("TH201", "TH202"))):
        old = 'metrics("ม") {\n  advance = 1200'
        assert code.count(old) == 1
        variant = code.replace(
            old, f'metrics("ม") {{\n  advance = {value}', 1)
        rc, out, font = run_variant(variant, outline)
        check(f"ม advance {value} -> "
              f"{'+'.join(codes)} but builds",
              rc == 0 and all(c in out for c in codes)
              and font["hmtx"]["uni0E21"] == (int(value), 200),
              f"rc={rc}")

    # No hyphenated / concatenated / bare / mark / baht /
    # uni name binds.
    dead_batches = (
        ("hyphenated and camelCase names bind nothing",
         ["ko-thai", "kho-thai", "ngo-thai", "cho-thai",
          "no-thai", "mo-thai", "ko-kai", "kho-khai",
          "kho-khwai", "ngo-ngu", "cho-chan", "no-nu",
          "mo-ma", "koKai", "khoKhai", "khoKhwai",
          "ngoNgu", "choChan", "noNu", "moMa"]),
        ("concatenated names bind nothing",
         ["kokai", "khokhai", "khokhwai", "ngongu",
          "chochan", "nonu", "moma", "kothai", "khothai",
          "ngothai", "chothai", "nothai", "mothai",
          "kokai-thai", "thaikokai"]),
        ("bare and thai names bind nothing",
         ["ko", "kho", "ngo", "cho", "no", "mo", "thai",
          "thailetterkokai", "letterkokai", "thai-kokai",
          "thai-ko-kai"]),
        ("vowel and mark names bind nothing",
         ["saraaa", "sara-aa", "saraa", "sarai", "sara-i",
          "saraii", "saraam", "sara-am", "maiek", "mai-ek",
          "maitho", "mai-tho", "maitri", "maichattawa",
          "thanthakhat", "nikhahit", "phinthu",
          "maihanakat", "maitaikhu", "sarae", "sara-e",
          "saraae", "sarao", "sara-o", "saraaimaimuan",
          "saraaimaimalai", "lakkhangyao", "yamakkan"]),
        ("digit/sign/currency names bind nothing (baht too)",
         ["zerothai", "one-thai", "onethai",
          "thaidigitone", "digitone", "baht", "bahtthai",
          "thai-baht", "paiyannoi", "maiyamok", "fongman",
          "angkhankhu", "khomut", "ru", "lu"]),
        ("uni/u names bind nothing",
         ["uni0E01", "uni0E02", "u0E01", "u0E02",
          "uni0E19", "uni0E21"]),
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
        named_src(["uni0E01", "ก"]),
        named_outline(outline, ["uni0E01", "ก"]))
    check("uni0E01 + literal ก -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["kokai", "ก"]),
        named_outline(outline, ["kokai", "ก"]))
    check("kokai dead next to literal ก",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "kokai", "uni0E01"]
          and cmap_by_format(font).get(4) == {0x0E01: "uni0E01"},
          f"rc={rc}")
    suffixed = ["ก.alt", "ก.mark", "ม.alt"]
    rc, out, font = run_variant(
        named_src(suffixed), named_outline(outline, suffixed))
    check("suffixed literals bind nothing, _0E01.alt posts",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_0E01.alt",
                                "_0E01.mark", "_0E21.alt"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["ก.alt", "ก"]),
        named_outline(outline, ["ก.alt", "ก"]))
    check("ก.alt dead next to ก",
          rc == 0 and font["order"] == [".notdef", "_0E01.alt",
                                        "uni0E01"]
          and cmap_by_format(font).get(4) == {0x0E01: "uni0E01"},
          f"rc={rc}")
    sequences = ["\u0e01\u0e32", "\u0e01\u0e34",
                 "\u0e01\u0e35", "\u0e01\u0e38",
                 "\u0e40\u0e01", "\u0e41\u0e01",
                 "\u0e42\u0e01", "\u0e44\u0e01",
                 "\u0e01\u0e33", "\u0e01\u0e4d\u0e32",
                 "\u0e01\u0e48", "\u0e01\u0e4a",
                 "\u0e01\u0e4c", "\u0e01\u0e3a"]
    rc, out, font = run_variant(
        named_src(sequences),
        named_outline(outline, sequences))
    check("vowel/preposed/am/tone sequence names bind nothing",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [
              ".notdef", "_0E01_0E32", "_0E01_0E34",
              "_0E01_0E35", "_0E01_0E38", "_0E40_0E01",
              "_0E41_0E01", "_0E42_0E01", "_0E44_0E01",
              "_0E01_0E33", "_0E01_0E4D_0E32", "_0E01_0E48",
              "_0E01_0E4A", "_0E01_0E4C", "_0E01_0E3A"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    clusters = ["\u0e01\u0e23", "\u0e01\u0e27",
                "\u0e01\u0e25", "\u0e17\u0e23",
                "\u0e2d\u0e22", "\u0e23\u0e23",
                "\u0e01\u0e23\u0e30"]
    rc, out, font = run_variant(
        named_src(clusters),
        named_outline(outline, clusters))
    check("cluster sequence names bind nothing",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [
              ".notdef", "_0E01_0E23", "_0E01_0E27",
              "_0E01_0E25", "_0E17_0E23", "_0E2D_0E22",
              "_0E23_0E23", "_0E01_0E23_0E30"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    for label, names, order, cmap in (
            ("กา dead next to ก and า, parts bind",
             ["\u0e01\u0e32", "ก", "\u0e32"],
             [".notdef", "_0E01_0E32", "uni0E01", "uni0E32"],
             {0x0E01: "uni0E01", 0x0E32: "uni0E32"}),
            ("เก dead next to เ and ก, parts bind",
             ["\u0e40\u0e01", "\u0e40", "ก"],
             [".notdef", "_0E40_0E01", "uni0E40", "uni0E01"],
             {0x0E01: "uni0E01", 0x0E40: "uni0E40"}),
            ("กำ dead next to ก and ำ, parts bind",
             ["\u0e01\u0e33", "ก", "\u0e33"],
             [".notdef", "_0E01_0E33", "uni0E01", "uni0E33"],
             {0x0E01: "uni0E01", 0x0E33: "uni0E33"}),
            ("กํา dead next to ก, ํ and า, parts bind",
             ["\u0e01\u0e4d\u0e32", "ก", "\u0e4d", "\u0e32"],
             [".notdef", "_0E01_0E4D_0E32", "uni0E01",
              "uni0E4D", "uni0E32"],
             {0x0E01: "uni0E01", 0x0E32: "uni0E32",
              0x0E4D: "uni0E4D"})):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and font["order"] == order
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")
    rc, out, _ = run_variant(
        named_src(["ก", "ก"]), named_outline(outline, ["ก"]))
    check("same literal twice -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")

    # Rest of the block binds literally (unassigned
    # U+0E3B..U+0E3E not included).
    for label, cps, first, last in (
            ("consonants U+0E01..U+0E2E (46) bind",
             range(0x0E01, 0x0E2F),
             (0x0E01, "uni0E01"), (0x0E2E, "uni0E2E")),
            ("paiyannoi/sara group U+0E2F..U+0E33 (5) bind",
             range(0x0E2F, 0x0E34),
             (0x0E2F, "uni0E2F"), (0x0E33, "uni0E33")),
            ("above/below marks U+0E34..U+0E3A (7) bind",
             range(0x0E34, 0x0E3B),
             (0x0E34, "uni0E34"), (0x0E3A, "uni0E3A")),
            ("baht sign U+0E3F binds",
             [0x0E3F], (0x0E3F, "uni0E3F"),
             (0x0E3F, "uni0E3F")),
            ("preposed vowels etc U+0E40..U+0E46 (7) bind",
             range(0x0E40, 0x0E47),
             (0x0E40, "uni0E40"), (0x0E46, "uni0E46")),
            ("tone marks etc U+0E47..U+0E4E (8) bind",
             range(0x0E47, 0x0E4F),
             (0x0E47, "uni0E47"), (0x0E4E, "uni0E4E")),
            ("fongman/digits/signs U+0E4F..U+0E5B (13) bind",
             range(0x0E4F, 0x0E5C),
             (0x0E4F, "uni0E4F"), (0x0E5B, "uni0E5B"))):
        names = [chr(cp) for cp in cps]
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        cmap = cmap_by_format(font).get(4, {}) if font else {}
        check(label,
              rc == 0 and len(cmap) == len(names)
              and cmap.get(first[0]) == first[1]
              and cmap.get(last[0]) == last[1],
              f"rc={rc} cmap={len(cmap)}")
    # Combining marks / spacing vowels: no auto zero.
    marks = ["\u0e34", "\u0e38", "\u0e48", "\u0e4c",
             "\u0e32", "\u0e40"]
    rect = {"contours": [[
        {"x": 150, "y": 0, "onCurve": True},
        {"x": 950, "y": 0, "onCurve": True},
        {"x": 950, "y": 700, "onCurve": True},
        {"x": 150, "y": 700, "onCurve": True}]]}
    rc, out, font = run_variant(
        named_src(marks),
        {"unitsPerEm": 2048,
         "glyphs": {n: copy.deepcopy(rect) for n in marks}})
    check("mark/spacing-vowel advance is not auto-zero (1100)",
          rc == 0 and "warning" not in out.lower()
          and [font["hmtx"][g] for g in
               ("uni0E34", "uni0E38", "uni0E48", "uni0E4C",
                "uni0E32", "uni0E40")]
          == [(1100, 150)] * 6,
          f"rc={rc}")
    controls = ["\u200b", "\u200c", "\u200d",
                "zwsp", "zwnj", "zwj"]
    rc, out, font = run_variant(
        named_src(controls),
        named_outline(outline, controls))
    check("ZWSP/ZWNJ/ZWJ literal-only, names dead",
          rc == 0 and "warning" not in out.lower()
          and cmap_by_format(font).get(4)
          == {0x200B: "uni200B", 0x200C: "uni200C",
              0x200D: "uni200D"},
          f"rc={rc}")

    # Range bits isolated.
    for label, names, ur, cp in (
            ("Thai ก alone", ["ก"], (0, 0, 0, 0), (0, 0)),
            ("baht sign alone", ["\u0e3f"],
             (0, 0, 0, 0), (0, 0)),
            ("Thai digit alone", ["\u0e51"],
             (0, 0, 0, 0), (0, 0)),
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

    for glyph in ("ก", "ข", "ง", "จ", "น", "ม"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "Baseline"), outline)
        check(f"{glyph} Baseline accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        insert_selector("ค", "Baseline"), outline)
    check("ค Baseline -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        insert_selector("ก", "CapHeight"), outline)
    check("ก CapHeight accepted, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("ข", "ค", "ง", "จ", "น", "ม"):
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
    for glyph in ("ข", "น", "ม"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    for glyph in ("ก", "ค"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle -> TH068",
              rc == 1 and "TH068" in out, f"rc={rc}")
    for glyph in ("ง", "จ"):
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

    for glyph in ("ก", "ข", "ง", "จ", "น", "ม"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "Baseline", "Bottom"),
            outline)
        check(f"{glyph} Baseline replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        replace_selector("ค", "Baseline", "Bottom"), outline)
    check("ค Baseline replacing Extremes.Bottom -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        replace_selector("ก", "CapHeight", "Top"), outline)
    check("ก CapHeight replaces Extremes.Top, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("ข", "น", "ม"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "HorizontalBar.Middle",
                             "Bottom"),
            outline)
        check(f"{glyph} HorizontalBar replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    for glyph, diag in (("ก", "TH068"), ("ค", "TH068"),
                        ("ง", "TH004"), ("จ", "TH004")):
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
        check(f"{doc} mentions thai example",
              "thai-letters.tsharp" in text
              and "outline-thai.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
