#!/usr/bin/env python3
"""compiler148 system C: arabic-letters example.

Pins the measured behaviour documented for
examples/arabic-letters.tsharp (literal ا / ب / س / ع /
ل / م / ه): the example compiles warning-free and reads
back with the documented glyph order (uni06xx post
names), bboxes, instruction lengths, hmtx, vertical
metrics and no GSUB/GPOS/GDEF/COLR/CPAL table; cmap
Format 4 and 12 both bind the 8 documented codepoints;
joining forms are not separate glyphs (no GSUB), while
the 28 presentation forms including lam-alef U+FEFB /
U+FEFC bind literally as separate codepoints and the
two-letter name لا is dead (_0644_0627); no
transliteration, -ar, joining-form (beh.init etc.),
lam-alef or afii/uni name binds; uni0627 declared next
to literal ا stops with TH050 while beh and ب.init
coexist dead; the same literal twice is TH050; the rest
of the block (U+0621..U+064A including tatweel,
harakat, both digit sets, punctuation/signs, extended
Persian/Urdu letters) binds literally, and the joining
controls U+200C/U+200D bind only as literals (zwnj/zwj
dead); OS/2 ulUnicodeRange 0x1 and ulCodePageRange 0
split as Arabic ا alone 0/0, space alone 0x1/0, Latin A
alone 0x1/0x20000001; omitting metrics() drops only
the asymmetric ل 1150 -> 1100, advance 4096 warns
TH202 and 650 warns TH201 + TH202 but both build;
Baseline is accepted on ا / ب / س / ل / ه (replacing
Extremes.Bottom, ب despite its dot below) but TH004 on
ع / م; CapHeight is accepted only on ا (top 1750 =
head.yMax, replacing Extremes.Top, sCapHeight stays 0)
and TH004 on the rest including ل at 1500; XHeight /
Descender are TH004 on all seven (Descender including
ع / م at -650); HorizontalBar.Middle is accepted only
on س (replacing Extremes.Bottom), TH068 on ا / ب / م /
ه and TH004 on ع / ل; VerticalPair.Leftmost is
accepted except on م (TH068), and replacing
Extremes.Left works except on ع (TH002, upper hook)
and م (TH068); and the examples/ file list, setup.py
EXAMPLES and MANIFEST.in examples entries agree
mechanically.

Counts here are this suite only.  Not a GA/freeze/
completion declaration; beta2 maintenance mode, version
unchanged.  Shaper behaviour (right-to-left layout,
joining-form selection, lam-alef ligature formation,
harakat placement, tatweel stretching, fallback) and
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
EXAMPLE = ROOT / "examples" / "arabic-letters.tsharp"
OUTLINE = ROOT / "examples" / "outline-arabic.json"
RESULTS = []
GLYPHS = ["ا", "ب", "س", "ع", "ل", "م", "ه"]
POST = ["uni0627", "uni0628", "uni0633", "uni0639",
        "uni0644", "uni0645", "uni0647"]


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
    shape = outline["glyphs"]["س"]
    return {"unitsPerEm": 2048,
            "glyphs": {n: copy.deepcopy(shape) for n in names}}



def main():
    src = EXAMPLE.read_text(encoding="utf-8")
    code = src[src.index('metrics("ا")'):]
    outline = json.loads(OUTLINE.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "arabic.ttf"
        r = run_cli(EXAMPLE, OUTLINE, out)
        check("arabic example compiles warning-free",
              r.returncode == 0 and "warning" not in
              (r.stdout + r.stderr).lower(),
              f"rc={r.returncode}")
        font = materialise(out)
    check("glyph order (uni06xx post names)",
          font["order"] == [".notdef"] + POST + ["space"],
          f"{font['order']}")
    subs = {(fmt, pid, eid) for fmt, pid, eid, _
            in font["cmap_subs"]}
    check("cmap subtable formats/platforms",
          subs == {(4, 3, 1), (12, 3, 10)}, f"{subs}")
    expected_cmap = {0x20: "space", 0x627: "uni0627",
                     0x628: "uni0628", 0x633: "uni0633",
                     0x639: "uni0639", 0x644: "uni0644",
                     0x645: "uni0645", 0x647: "uni0647"}
    by_fmt = cmap_by_format(font)
    check("Format 4 and 12 both bind the 8 codepoints",
          by_fmt.get(4) == expected_cmap
          and by_fmt.get(12) == expected_cmap,
          f"{by_fmt}")
    check("bboxes",
          [font["bbox"][g] for g in POST] == [
              (400, 0, 700, 1750), (150, -450, 950, 550),
              (150, 0, 950, 700), (200, -650, 900, 1400),
              (200, 0, 900, 1500), (300, -650, 800, 1400),
              (200, 0, 900, 1100)],
          f"{font['bbox']}")
    check("instruction lengths 14/26/14/26/14/26/26",
          [font["instr"][g] for g in POST]
          == [14, 26, 14, 26, 14, 26, 26],
          f"{font['instr']}")
    check("hmtx",
          [font["hmtx"][g] for g in POST + ["space"]] == [
              (1100, 400), (1100, 150), (1100, 150),
              (1100, 200), (1150, 200), (1100, 300),
              (1100, 200), (512, 0)],
          f"{font['hmtx']}")
    check("head bbox",
          font["head_bbox"] == (100, -650, 950, 1750),
          f"{font['head_bbox']}")
    check("hhea ascent/descent/advanceWidthMax",
          font["hhea"] == (1750, -650, 1150), f"{font['hhea']}")
    check("OS/2 typo/win/x-height/cap-height",
          font["os2"] == (1750, -650, 1750, 650, 0, 0),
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
    check("1564 bytes, overall checksum 0xB1B0AFBA",
          font["bytes"] == 1564
          and font["checksum"] == 0xB1B0AFBA,
          f"{font['checksum']:#010x} bytes={font['bytes']}")

    # Omitting metrics(): only asymmetric ل drops.
    no_metrics = re.sub(r'metrics\("[^"]+"\) \{[^}]*\}\n',
                        "", code)
    rc, out, font = run_variant(no_metrics, outline)
    check("no metrics: ل 1150->1100, rest reproduced",
          rc == 0 and "warning" not in out.lower()
          and font["hmtx"]["uni0644"] == (1100, 200)
          and font["hmtx"]["uni0627"] == (1100, 400)
          and font["hmtx"]["uni0645"] == (1100, 300)
          and font["hmtx"]["space"] == (512, 0),
          f"rc={rc}")

    for value, codes in (("4096", ("TH202",)),
                         ("650", ("TH201", "TH202"))):
        variant = code.replace("advance = 1150",
                               f"advance = {value}", 1)
        rc, out, font = run_variant(variant, outline)
        check(f"ل advance {value} -> "
              f"{'+'.join(codes)} but builds",
              rc == 0 and all(c in out for c in codes)
              and font["hmtx"]["uni0644"] == (int(value), 200),
              f"rc={rc}")

    # No transliteration / -ar / joining-form / uni name.
    dead_batches = (
        ("transliteration names bind nothing",
         ["alef", "beh", "seen", "ain", "lam", "meem",
          "heh", "teh", "jeem", "dal", "reh", "kaf",
          "noon", "waw", "yeh"]),
        ("-ar names bind nothing",
         ["alef-ar", "beh-ar", "seen-ar", "ain-ar",
          "lam-ar", "meem-ar", "heh-ar", "teh-ar",
          "jeem-ar", "dal-ar", "reh-ar", "kaf-ar",
          "noon-ar", "waw-ar", "yeh-ar"]),
        ("joining-form and lam-alef names bind nothing",
         ["beh.init", "beh.medi", "beh.fina", "beh.isol",
          "alef.fina", "lam-alef", "lam_alef", "lamalef",
          "beh-ar.init", "beh-ar.medi"]),
        ("afii/uni/u names bind nothing",
         ["afii57409", "afii57410", "uni0627", "uni0628",
          "u0627", "uni0644", "alefarabic", "arabicalef"]),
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
        named_src(["uni0627", "ا"]),
        named_outline(outline, ["uni0627", "ا"]))
    check("uni0627 + literal ا -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["beh", "ب"]),
        named_outline(outline, ["beh", "ب"]))
    check("beh dead next to literal ب",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "beh", "uni0628"]
          and cmap_by_format(font).get(4) == {0x628: "uni0628"},
          f"rc={rc}")
    suffixed = ["ب.init", "ب.medi", "ا.fina"]
    rc, out, font = run_variant(
        named_src(suffixed), named_outline(outline, suffixed))
    check("suffixed literals bind nothing, _0628.init posts",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_0628.init",
                                "_0628.medi", "_0627.fina"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["ب.init", "ب"]),
        named_outline(outline, ["ب.init", "ب"]))
    check("ب.init dead next to ب",
          rc == 0 and font["order"] == [".notdef", "_0628.init",
                                        "uni0628"]
          and cmap_by_format(font).get(4) == {0x628: "uni0628"},
          f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["لا", "ل", "ا"]),
        named_outline(outline, ["لا", "ل", "ا"]))
    check("two-letter لا dead next to ل and ا",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_0644_0627",
                                "uni0644", "uni0627"]
          and cmap_by_format(font).get(4)
          == {0x627: "uni0627", 0x644: "uni0644"},
          f"rc={rc}")
    rc, out, _ = run_variant(
        named_src(["ب", "ب"]), named_outline(outline, ["ب"]))
    check("same literal twice -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")

    # Presentation forms are separate codepoints.
    pres_cps = [0xFE8D, 0xFE8E, 0xFE8F, 0xFE90, 0xFE91,
                0xFE92, 0xFEB1, 0xFEB2, 0xFEB3, 0xFEB4,
                0xFEC9, 0xFECA, 0xFECB, 0xFECC, 0xFEDD,
                0xFEDE, 0xFEDF, 0xFEE0, 0xFEE1, 0xFEE2,
                0xFEE3, 0xFEE4, 0xFEE9, 0xFEEA, 0xFEEB,
                0xFEEC, 0xFEFB, 0xFEFC]
    pres = [chr(cp) for cp in pres_cps]
    rc, out, font = run_variant(
        named_src(pres), named_outline(outline, pres))
    cmap = cmap_by_format(font).get(4, {}) if font else {}
    check("28 presentation forms bind literally",
          rc == 0 and len(pres) == 28 and len(cmap) == 28
          and cmap.get(0xFE8F) == "uniFE8F"
          and cmap.get(0xFE92) == "uniFE92"
          and cmap.get(0xFEFB) == "uniFEFB"
          and cmap.get(0xFEFC) == "uniFEFC",
          f"rc={rc} cmap={len(cmap)}")

    # Rest of the block binds literally.
    basic = [chr(cp) for cp in range(0x621, 0x64B)]
    rc, out, font = run_variant(
        named_src(basic), named_outline(outline, basic))
    cmap = cmap_by_format(font).get(4, {}) if font else {}
    check("U+0621..U+064A (42, incl. tatweel) bind",
          rc == 0 and len(cmap) == 42
          and cmap.get(0x621) == "uni0621"
          and cmap.get(0x640) == "uni0640"
          and cmap.get(0x64A) == "uni064A",
          f"rc={rc} cmap={len(cmap)}")
    marks_digits = ([chr(cp) for cp in range(0x64B, 0x653)]
                    + [chr(cp) for cp in range(0x660, 0x66A)]
                    + [chr(cp) for cp in range(0x6F0, 0x6FA)])
    rc, out, font = run_variant(
        named_src(marks_digits),
        named_outline(outline, marks_digits))
    cmap = cmap_by_format(font).get(4, {}) if font else {}
    check("harakat and both digit sets bind",
          rc == 0 and len(cmap) == 28
          and cmap.get(0x64B) == "uni064B"
          and cmap.get(0x669) == "uni0669"
          and cmap.get(0x6F9) == "uni06F9",
          f"rc={rc} cmap={len(cmap)}")
    punct = [chr(cp) for cp in (0x60C, 0x61B, 0x61F, 0x66A,
                                0x66B, 0x66C, 0x6DD, 0x6DE,
                                0x6E9, 0xFDF2, 0xFDFD)]
    rc, out, font = run_variant(
        named_src(punct), named_outline(outline, punct))
    cmap = cmap_by_format(font).get(4, {}) if font else {}
    check("punctuation and signs bind",
          rc == 0 and len(cmap) == 11
          and cmap.get(0x60C) == "uni060C"
          and cmap.get(0xFDFD) == "uniFDFD",
          f"rc={rc} cmap={len(cmap)}")
    extended = list("پچگڧڭڨٹڈڑےھ")
    rc, out, font = run_variant(
        named_src(extended),
        named_outline(outline, extended))
    cmap = cmap_by_format(font).get(4, {}) if font else {}
    check("extended Persian/Urdu letters bind",
          rc == 0 and len(cmap) == 11
          and cmap.get(0x67E) == "uni067E"
          and cmap.get(0x6BE) == "uni06BE",
          f"rc={rc} cmap={len(cmap)}")
    controls = ["\u200c", "\u200d", "zwnj", "zwj",
                "zerowidthnonjoiner"]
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
            ("Arabic ا alone", ["ا"], (0, 0, 0, 0), (0, 0)),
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

    for glyph in ("ا", "ب", "س", "ل", "ه"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "Baseline"), outline)
        check(f"{glyph} Baseline accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    for glyph in ("ع", "م"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "Baseline"), outline)
        check(f"{glyph} Baseline -> TH004",
              rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        insert_selector("ا", "CapHeight"), outline)
    check("ا CapHeight accepted, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("ب", "س", "ع", "ل", "م", "ه"):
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
    rc, out, _ = run_variant(
        insert_selector("س", "HorizontalBar.Middle"), outline)
    check("س HorizontalBar.Middle accepted",
          rc == 0 and "warning" not in out.lower(),
          f"rc={rc}")
    for glyph in ("ا", "ب", "م", "ه"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle -> TH068",
              rc == 1 and "TH068" in out, f"rc={rc}")
    for glyph in ("ع", "ل"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle -> TH004",
              rc == 1 and "TH004" in out, f"rc={rc}")
    for glyph in ("ا", "ب", "س", "ع", "ل", "ه"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "VerticalPair.Leftmost"),
            outline)
        check(f"{glyph} VerticalPair.Leftmost accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        insert_selector("م", "VerticalPair.Leftmost"), outline)
    check("م VerticalPair.Leftmost -> TH068",
          rc == 1 and "TH068" in out, f"rc={rc}")

    # Replacement forms documented in the example header.
    def replace_selector(glyph, selector, extreme):
        old = f"  Contour[0].Extremes.{extreme}.AlignToGrid();"
        i = code.index(f'glyph("{glyph}")')
        j = code.index(old, i)
        return (code[:j] + f"  {selector}.AlignToGrid();"
                + code[j + len(old):])

    for glyph in ("ا", "ب", "س", "ل", "ه"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "Baseline", "Bottom"),
            outline)
        check(f"{glyph} Baseline replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, font = run_variant(
        replace_selector("ا", "CapHeight", "Top"), outline)
    check("ا CapHeight replaces Extremes.Top, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    rc, out, _ = run_variant(
        replace_selector("س", "HorizontalBar.Middle", "Bottom"),
        outline)
    check("س HorizontalBar replaces Extremes.Bottom",
          rc == 0 and "warning" not in out.lower(),
          f"rc={rc}")
    for glyph in ("ا", "ب", "س", "ل", "ه"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "VerticalPair.Leftmost",
                             "Left"),
            outline)
        check(f"{glyph} VerticalPair replaces Extremes.Left",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        replace_selector("ع", "VerticalPair.Leftmost", "Left"),
        outline)
    check("ع VerticalPair replacing Extremes.Left -> TH002",
          rc == 1 and "TH002" in out, f"rc={rc}")
    rc, out, _ = run_variant(
        replace_selector("م", "VerticalPair.Leftmost", "Left"),
        outline)
    check("م VerticalPair replacing Extremes.Left -> TH068",
          rc == 1 and "TH068" in out, f"rc={rc}")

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
        check(f"{doc} mentions arabic example",
              "arabic-letters.tsharp" in text
              and "outline-arabic.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
