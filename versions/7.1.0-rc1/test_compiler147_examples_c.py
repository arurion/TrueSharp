#!/usr/bin/env python3
"""compiler147 system C: hebrew-letters example.

Pins the measured behaviour documented for
examples/hebrew-letters.tsharp (literal א / ב / ה / ל /
מ / ם / ן): the example compiles warning-free and reads
back with the documented glyph order (uni05xx post
names), bboxes, instruction lengths, hmtx, vertical
metrics and no GSUB/GPOS/GDEF/COLR/CPAL table; cmap
Format 4 and 12 both bind the 8 documented codepoints;
regular/final pairs (מ/ם, כ/ך, נ/ן, פ/ף, צ/ץ) bind
their own codepoints; no transliteration, final-form or
uni name binds (alef-style, kaf-final-style, uni05D0 /
u05D0 all dead), while aleph binds U+2135 and tau binds
U+03C4; uni05D0 declared next to literal א stops with
TH050 while alef and א.alt coexist dead; the same
literal twice is TH050; the rest of the block (all 27
letters, niqqud U+05B0..U+05BD, punctuation, Alphabetic
Presentation Forms sample) binds literally with
uni05xx / uniFBxx post names; OS/2 ulUnicodeRange 0x1
and ulCodePageRange 0 split as Hebrew א alone 0/0,
space alone 0x1/0, Latin A alone 0x1/0x20000001;
omitting metrics() drops only the asymmetric ב
1150 -> 1100, advance 4096 warns TH202 and 650 warns
TH201 + TH202 but both build; Baseline is accepted on
א / ב / ה / ל / מ / ם (replacing Extremes.Bottom) but
TH004 on ן whose stem passes y = 0 without an edge;
CapHeight is accepted only on ל (top 1750 = head.yMax,
replacing Extremes.Top, sCapHeight stays 0) and TH004
on the rest; XHeight / Descender are TH004 on all
seven (Descender including ן at -650);
HorizontalBar.Middle is accepted on none (TH004 on
א / ב / ל, TH068 on ה / מ / ם / ן);
VerticalPair.Leftmost is accepted on ב / ה / ל / מ /
ם / ן but TH004 on א, and replacing Extremes.Left
works except on ה (TH002, separate left leg); and the
examples/ file list, setup.py EXAMPLES and MANIFEST.in
examples entries agree mechanically.

Counts here are this suite only.  Not a GA/freeze/
completion declaration; beta2 maintenance mode, version
unchanged.  Shaper behaviour (right-to-left layout,
final-form selection, niqqud placement, fallback) and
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
EXAMPLE = ROOT / "examples" / "hebrew-letters.tsharp"
OUTLINE = ROOT / "examples" / "outline-hebrew.json"
RESULTS = []
GLYPHS = ["א", "ב", "ה", "ל", "מ", "ם", "ן"]
POST = ["uni05D0", "uni05D1", "uni05D4", "uni05DC",
        "uni05DE", "uni05DD", "uni05DF"]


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
    shape = outline["glyphs"]["ב"]
    return {"unitsPerEm": 2048,
            "glyphs": {n: copy.deepcopy(shape) for n in names}}


def main():
    src = EXAMPLE.read_text(encoding="utf-8")
    code = src[src.index('metrics("א")'):]
    outline = json.loads(OUTLINE.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "hebrew.ttf"
        r = run_cli(EXAMPLE, OUTLINE, out)
        check("hebrew example compiles warning-free",
              r.returncode == 0 and "warning" not in
              (r.stdout + r.stderr).lower(),
              f"rc={r.returncode}")
        font = materialise(out)
    check("glyph order (uni05xx post names)",
          font["order"] == [".notdef"] + POST + ["space"],
          f"{font['order']}")
    subs = {(fmt, pid, eid) for fmt, pid, eid, _
            in font["cmap_subs"]}
    check("cmap subtable formats/platforms",
          subs == {(4, 3, 1), (12, 3, 10)}, f"{subs}")
    expected_cmap = {0x20: "space", 0x5D0: "uni05D0",
                     0x5D1: "uni05D1", 0x5D4: "uni05D4",
                     0x5DC: "uni05DC", 0x5DD: "uni05DD",
                     0x5DE: "uni05DE", 0x5DF: "uni05DF"}
    by_fmt = cmap_by_format(font)
    check("Format 4 and 12 both bind the 8 codepoints",
          by_fmt.get(4) == expected_cmap
          and by_fmt.get(12) == expected_cmap,
          f"{by_fmt}")
    check("bboxes",
          [font["bbox"][g] for g in POST] == [
              (100, 0, 1000, 1400), (200, 0, 900, 1400),
              (150, 0, 950, 1400), (300, 0, 800, 1750),
              (150, 0, 950, 1400), (200, 0, 900, 1400),
              (350, -650, 750, 1400)],
          f"{font['bbox']}")
    check("instruction lengths 14/14/26/14/26/26/14",
          [font["instr"][g] for g in POST]
          == [14, 14, 26, 14, 26, 26, 14],
          f"{font['instr']}")
    check("hmtx",
          [font["hmtx"][g] for g in POST + ["space"]] == [
              (1100, 100), (1150, 200), (1100, 150),
              (1100, 300), (1100, 150), (1100, 200),
              (1100, 350), (512, 0)],
          f"{font['hmtx']}")
    check("head bbox",
          font["head_bbox"] == (100, -650, 1000, 1750),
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
    check("1536 bytes, overall checksum 0xB1B0AFBA",
          font["bytes"] == 1536
          and font["checksum"] == 0xB1B0AFBA,
          f"{font['checksum']:#010x} bytes={font['bytes']}")

    # Omitting metrics(): only asymmetric ב drops.
    no_metrics = re.sub(r'metrics\("[^"]+"\) \{[^}]*\}\n',
                        "", code)
    rc, out, font = run_variant(no_metrics, outline)
    check("no metrics: ב 1150->1100, rest reproduced",
          rc == 0 and "warning" not in out.lower()
          and font["hmtx"]["uni05D1"] == (1100, 200)
          and font["hmtx"]["uni05D0"] == (1100, 100)
          and font["hmtx"]["uni05DC"] == (1100, 300)
          and font["hmtx"]["space"] == (512, 0),
          f"rc={rc}")

    for value, codes in (("4096", ("TH202",)),
                         ("650", ("TH201", "TH202"))):
        variant = code.replace("advance = 1150",
                               f"advance = {value}", 1)
        rc, out, font = run_variant(variant, outline)
        check(f"ב advance {value} -> "
              f"{'+'.join(codes)} but builds",
              rc == 0 and all(c in out for c in codes)
              and font["hmtx"]["uni05D1"] == (int(value), 200),
              f"rc={rc}")

    # No transliteration / final-form / uni name binds.
    dead_batches = (
        ("transliteration names bind nothing",
         ["alef", "bet", "gimel", "dalet", "he", "vav",
          "zayin", "het", "tet", "yod", "kaf", "lamed",
          "mem", "nun", "samekh", "ayin", "pe", "tsadi",
          "qof", "resh", "shin", "tav"]),
        ("final-form names bind nothing",
         ["kaf-final", "mem-final", "nun-final", "pe-final",
          "tsadi-final", "kaffinal", "memfinal", "nunfinal",
          "pefinal", "tsadifinal", "finalkaf", "finalmem"]),
        ("uni/u names bind nothing",
         ["uni05D0", "uni05D1", "u05D0", "uni05DA",
          "uni05DD"]),
    )
    for label, names in dead_batches:
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and cmap_by_format(font).get(4) == {}
              and cmap_by_format(font).get(12) == {},
              f"rc={rc}")

    # Near-miss spellings bind elsewhere or nowhere.
    near = ["aleph", "beth", "gimmel", "daleth", "heh",
            "waw", "zain", "cheth", "teth", "yodh", "kaph",
            "lamedh", "samech", "ain", "phe", "tzadi", "kof",
            "sin", "tau", "alef-hb", "alefhebrew",
            "hebrew-alef"]
    rc, out, font = run_variant(
        named_src(near), named_outline(outline, near))
    check("aleph -> U+2135, tau -> U+03C4, rest dead",
          rc == 0 and "warning" not in out.lower()
          and cmap_by_format(font).get(4)
          == {0x2135: "aleph", 0x3C4: "tau"},
          f"rc={rc} cmap={cmap_by_format(font).get(4) if font else None}")

    rc, out, _ = run_variant(
        named_src(["uni05D0", "א"]),
        named_outline(outline, ["uni05D0", "א"]))
    check("uni05D0 + literal א -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["alef", "א"]),
        named_outline(outline, ["alef", "א"]))
    check("alef dead next to literal א",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "alef", "uni05D0"]
          and cmap_by_format(font).get(4) == {0x5D0: "uni05D0"},
          f"rc={rc}")
    suffixed = ["א.alt", "ב.small", "uni05D0.alt", "alef.alt"]
    rc, out, font = run_variant(
        named_src(suffixed), named_outline(outline, suffixed))
    check("suffixed names bind nothing, _05D0.alt post names",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_05D0.alt",
                                "_05D1.small", "uni05D0.alt",
                                "alef.alt"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["א.alt", "א"]),
        named_outline(outline, ["א.alt", "א"]))
    check("א.alt dead next to א",
          rc == 0 and font["order"] == [".notdef", "_05D0.alt",
                                        "uni05D0"]
          and cmap_by_format(font).get(4) == {0x5D0: "uni05D0"},
          f"rc={rc}")
    rc, out, _ = run_variant(
        named_src(["א", "א"]), named_outline(outline, ["א"]))
    check("same literal twice -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")

    # Regular/final pairs are separate glyphs.
    pairs = ["מ", "ם", "נ", "ן", "פ", "ף", "כ", "ך", "צ", "ץ"]
    rc, out, font = run_variant(
        named_src(pairs), named_outline(outline, pairs))
    cmap = cmap_by_format(font).get(4, {}) if font else {}
    check("5 regular/final pairs bind own codepoints",
          rc == 0 and "warning" not in out.lower()
          and len(cmap) == 10
          and cmap.get(0x5DE) == "uni05DE"
          and cmap.get(0x5DD) == "uni05DD"
          and cmap.get(0x5E0) == "uni05E0"
          and cmap.get(0x5DF) == "uni05DF"
          and cmap.get(0x5DA) == "uni05DA"
          and cmap.get(0x5E5) == "uni05E5",
          f"rc={rc} cmap={len(cmap)}")

    # Rest of the block binds literally.
    letters = list("אבגדהוזחטיךכלםמןנסעףפץצקרשת")
    rc, out, font = run_variant(
        named_src(letters), named_outline(outline, letters))
    cmap = cmap_by_format(font).get(4, {}) if font else {}
    check("all 27 letter literals bind",
          rc == 0 and len(cmap) == 27
          and cmap.get(0x5D0) == "uni05D0"
          and cmap.get(0x5EA) == "uni05EA",
          f"rc={rc} cmap={len(cmap)}")
    marks = [chr(cp) for cp in range(0x5B0, 0x5BE)]
    rc, out, font = run_variant(
        named_src(marks), named_outline(outline, marks))
    cmap = cmap_by_format(font).get(4, {}) if font else {}
    check("niqqud U+05B0..U+05BD bind",
          rc == 0 and len(cmap) == 14
          and cmap.get(0x5B0) == "uni05B0"
          and cmap.get(0x5BD) == "uni05BD",
          f"rc={rc} cmap={len(cmap)}")
    punct = list("־׃׀׆׳״")
    rc, out, font = run_variant(
        named_src(punct), named_outline(outline, punct))
    cmap = cmap_by_format(font).get(4, {}) if font else {}
    check("punctuation literals bind",
          rc == 0 and len(cmap) == 6
          and cmap.get(0x5BE) == "uni05BE"
          and cmap.get(0x5F4) == "uni05F4",
          f"rc={rc} cmap={len(cmap)}")
    pres = list("ﬠﬡﬢﬣﬤﬥﬦﬧﬨ﬩שׁשׂשּׁשּׂאַאָאּבּגּדּהּוּזּטּיּךּכּלּמּ"
                "נּסּ﭂ףּפּצּקּרּשּתּוֹבֿכֿפֿﭏ")
    rc, out, font = run_variant(
        named_src(pres), named_outline(outline, pres))
    cmap = cmap_by_format(font).get(4, {}) if font else {}
    check("presentation forms sample binds",
          rc == 0 and len(pres) == 44 and len(cmap) == 44
          and cmap.get(0xFB20) == "uniFB20"
          and cmap.get(0xFB4F) == "uniFB4F",
          f"rc={rc} cmap={len(cmap)}")

    # Range bits isolated.
    for label, names, ur, cp in (
            ("Hebrew א alone", ["א"], (0, 0, 0, 0), (0, 0)),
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

    for glyph in ("א", "ב", "ה", "ל", "מ", "ם"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "Baseline"), outline)
        check(f"{glyph} Baseline accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        insert_selector("ן", "Baseline"), outline)
    check("ן Baseline -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, font = run_variant(
        insert_selector("ל", "CapHeight"), outline)
    check("ל CapHeight accepted, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("א", "ב", "ה", "מ", "ם", "ן"):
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
    for glyph in ("א", "ב", "ל"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle -> TH004",
              rc == 1 and "TH004" in out, f"rc={rc}")
    for glyph in ("ה", "מ", "ם", "ן"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle -> TH068",
              rc == 1 and "TH068" in out, f"rc={rc}")
    for glyph in ("ב", "ה", "ל", "מ", "ם", "ן"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "VerticalPair.Leftmost"),
            outline)
        check(f"{glyph} VerticalPair.Leftmost accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        insert_selector("א", "VerticalPair.Leftmost"), outline)
    check("א VerticalPair.Leftmost -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")

    # Replacement forms documented in the example header.
    def replace_selector(glyph, selector, extreme):
        old = f"  Contour[0].Extremes.{extreme}.AlignToGrid();"
        i = code.index(f'glyph("{glyph}")')
        j = code.index(old, i)
        return (code[:j] + f"  {selector}.AlignToGrid();"
                + code[j + len(old):])

    for glyph in ("א", "ב", "ה", "ל", "מ", "ם"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "Baseline", "Bottom"),
            outline)
        check(f"{glyph} Baseline replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, font = run_variant(
        replace_selector("ל", "CapHeight", "Top"), outline)
    check("ל CapHeight replaces Extremes.Top, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("ב", "ל", "מ", "ם", "ן"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "VerticalPair.Leftmost",
                             "Left"),
            outline)
        check(f"{glyph} VerticalPair replaces Extremes.Left",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        replace_selector("ה", "VerticalPair.Leftmost", "Left"),
        outline)
    check("ה VerticalPair replacing Extremes.Left -> TH002",
          rc == 1 and "TH002" in out, f"rc={rc}")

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
        check(f"{doc} mentions hebrew example",
              "hebrew-letters.tsharp" in text
              and "outline-hebrew.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
