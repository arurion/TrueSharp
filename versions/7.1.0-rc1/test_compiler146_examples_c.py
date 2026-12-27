#!/usr/bin/env python3
"""compiler146 system C: cyrillic-letters example.

Pins the measured behaviour documented for
examples/cyrillic-letters.tsharp (literal А / Б / В / Г /
Д / Ё / Ж): the example compiles warning-free and reads
back with the documented glyph order (uni04xx post
names), bboxes, instruction lengths, hmtx, vertical
metrics and no GSUB/GPOS/GDEF/COLR/CPAL table; cmap
Format 4 and 12 both bind the 8 documented codepoints;
no ASCII name binds (Acy-style, hyphenated, afii legacy,
uni0410 / u0410 / cyrA all dead), uni0410 declared next
to literal А stops with TH050 while Acy and А.alt
coexist dead; Latin/Cyrillic homoglyph pairs (11 upper,
7 lower) coexist binding their own codepoints; the same
literal twice is TH050; the rest of the block (Russian
uppercase, Ukrainian/Serbian/Macedonian, pre-reform,
combining marks U+0483..U+0489) binds literally with
uni04xx post names; OS/2 ulUnicodeRange 0x1 and
ulCodePageRange 0 split as Cyrillic А alone 0/0, space
alone 0x1/0, Latin A alone 0x1/0x20000001; omitting
metrics() drops only the asymmetric Б 1150 -> 1100,
advance 4096 warns TH202 and 650 warns TH201 + TH202
but both build; Baseline is accepted on all seven
(including Д with feet at y = -200, replacing
Extremes.Bottom on all seven); CapHeight is accepted
only on Ё (dot tops 1750 = head.yMax, replacing
Extremes.Top, sCapHeight stays 0) and TH004 on the
rest; XHeight / Descender are TH004 on all seven;
HorizontalBar.Middle is accepted on Б / Ё / Ж but
TH004 on А and TH068 on В / Г / Д;
VerticalPair.Leftmost is accepted on Г / Д / Ж but
TH004 on А and TH067 on Б / В / Ё; and the examples/
file list, setup.py EXAMPLES and MANIFEST.in examples
entries agree mechanically.

Counts here are this suite only.  Not a GA/freeze/
completion declaration; beta2 maintenance mode, version
unchanged.  Shaper behaviour (Russian/Ukrainian layout,
fallback, homoglyph handling) and rasterizer rendering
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
EXAMPLE = ROOT / "examples" / "cyrillic-letters.tsharp"
OUTLINE = ROOT / "examples" / "outline-cyrillic.json"
RESULTS = []
GLYPHS = ["А", "Б", "В", "Г", "Д", "Ё", "Ж"]
POST = ["uni0410", "uni0411", "uni0412", "uni0413",
        "uni0414", "uni0401", "uni0416"]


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
    shape = outline["glyphs"]["Г"]
    return {"unitsPerEm": 2048,
            "glyphs": {n: copy.deepcopy(shape) for n in names}}


def main():
    src = EXAMPLE.read_text(encoding="utf-8")
    code = src[src.index('metrics("А")'):]
    outline = json.loads(OUTLINE.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "cyrillic.ttf"
        r = run_cli(EXAMPLE, OUTLINE, out)
        check("cyrillic example compiles warning-free",
              r.returncode == 0 and "warning" not in
              (r.stdout + r.stderr).lower(),
              f"rc={r.returncode}")
        font = materialise(out)
    check("glyph order (uni04xx post names)",
          font["order"] == [".notdef"] + POST + ["space"],
          f"{font['order']}")
    subs = {(fmt, pid, eid) for fmt, pid, eid, _
            in font["cmap_subs"]}
    check("cmap subtable formats/platforms",
          subs == {(4, 3, 1), (12, 3, 10)}, f"{subs}")
    expected_cmap = {0x20: "space", 0x401: "uni0401",
                     0x410: "uni0410", 0x411: "uni0411",
                     0x412: "uni0412", 0x413: "uni0413",
                     0x414: "uni0414", 0x416: "uni0416"}
    by_fmt = cmap_by_format(font)
    check("Format 4 and 12 both bind the 8 codepoints",
          by_fmt.get(4) == expected_cmap
          and by_fmt.get(12) == expected_cmap,
          f"{by_fmt}")
    check("bboxes",
          [font["bbox"][g] for g in POST] == [
              (150, 0, 950, 1450), (200, 0, 900, 1400),
              (200, 0, 850, 1400), (200, 0, 900, 1400),
              (100, -200, 1000, 1400), (200, 0, 850, 1750),
              (100, 0, 1000, 1400)],
          f"{font['bbox']}")
    check("instruction lengths 26/26/38/14/26/38/14",
          [font["instr"][g] for g in POST]
          == [26, 26, 38, 14, 26, 38, 14],
          f"{font['instr']}")
    check("hmtx",
          [font["hmtx"][g] for g in POST + ["space"]] == [
              (1100, 150), (1150, 200), (1050, 200),
              (1100, 200), (1100, 100), (1050, 200),
              (1100, 100), (512, 0)],
          f"{font['hmtx']}")
    check("head bbox", font["head_bbox"] == (100, -200, 1000, 1750),
          f"{font['head_bbox']}")
    check("hhea ascent/descent/advanceWidthMax",
          font["hhea"] == (1750, -200, 1150), f"{font['hhea']}")
    check("OS/2 typo/win/x-height/cap-height",
          font["os2"] == (1750, -200, 1750, 200, 0, 0),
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
    check("1628 bytes, overall checksum 0xB1B0AFBA",
          font["bytes"] == 1628
          and font["checksum"] == 0xB1B0AFBA,
          f"{font['checksum']:#010x} bytes={font['bytes']}")

    # Omitting metrics(): only asymmetric Б drops.
    no_metrics = re.sub(r'metrics\("[^"]+"\) \{[^}]*\}\n',
                        "", code)
    rc, out, font = run_variant(no_metrics, outline)
    check("no metrics: Б 1150->1100, rest reproduced",
          rc == 0 and "warning" not in out.lower()
          and font["hmtx"]["uni0411"] == (1100, 200)
          and font["hmtx"]["uni0410"] == (1100, 150)
          and font["hmtx"]["uni0401"] == (1050, 200)
          and font["hmtx"]["space"] == (512, 0),
          f"rc={rc}")

    for value, codes in (("4096", ("TH202",)),
                         ("650", ("TH201", "TH202"))):
        variant = code.replace("advance = 1150",
                               f"advance = {value}", 1)
        rc, out, font = run_variant(variant, outline)
        check(f"Б advance {value} -> "
              f"{'+'.join(codes)} but builds",
              rc == 0 and all(c in out for c in codes)
              and font["hmtx"]["uni0411"] == (int(value), 200),
              f"rc={rc}")

    # No ASCII name binds.
    dead_batches = (
        ("Acy-style names bind nothing",
         ["Acy", "Becy", "Vecy", "Gecy", "Decy", "Zhecy",
          "Iocy", "acy", "becy", "vecy", "gecy", "decy",
          "zhecy", "iocy"]),
        ("hyphenated names bind nothing",
         ["A-cy", "Be-cy", "Ve-cy", "Ghe-cy", "De-cy",
          "Zhe-cy", "Io-cy", "a-cy", "be-cy"]),
        ("afii/uni/u/cyr names bind nothing",
         ["afii10017", "afii10018", "afii10019",
          "afii10020", "afii10021", "afii10022",
          "afii10023", "uni0410", "uni0411", "u0410",
          "cyrA", "CyrillicA"]),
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
        named_src(["uni0410", "А"]),
        named_outline(outline, ["uni0410", "А"]))
    check("uni0410 + literal А -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["Acy", "А"]),
        named_outline(outline, ["Acy", "А"]))
    check("Acy dead next to literal А",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "Acy", "uni0410"]
          and cmap_by_format(font).get(4) == {0x410: "uni0410"},
          f"rc={rc}")
    suffixed = ["А.alt", "Б.small", "uni0410.alt", "Acy.alt"]
    rc, out, font = run_variant(
        named_src(suffixed), named_outline(outline, suffixed))
    check("suffixed names bind nothing, _0410.alt post names",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "_0410.alt",
                                "_0411.small", "uni0410.alt",
                                "Acy.alt"]
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["А.alt", "А"]),
        named_outline(outline, ["А.alt", "А"]))
    check("А.alt dead next to А",
          rc == 0 and font["order"] == [".notdef", "_0410.alt",
                                        "uni0410"]
          and cmap_by_format(font).get(4) == {0x410: "uni0410"},
          f"rc={rc}")
    rc, out, _ = run_variant(
        named_src(["А", "А"]), named_outline(outline, ["А"]))
    check("same literal twice -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")

    # Homoglyphs coexist, each binding its own codepoint.
    upper = []
    for lat, cyr in zip("ABCEHKMOPTX", "АВСЕНКМОРТХ"):
        upper += [lat, cyr]
    rc, out, font = run_variant(
        named_src(upper), named_outline(outline, upper))
    cmap = cmap_by_format(font).get(4, {}) if font else {}
    check("11 upper homoglyph pairs coexist",
          rc == 0 and "warning" not in out.lower()
          and len(cmap) == 22
          and cmap.get(0x41) == "A" and cmap.get(0x410) == "uni0410"
          and cmap.get(0x42) == "B" and cmap.get(0x412) == "uni0412"
          and cmap.get(0x50) == "P" and cmap.get(0x420) == "uni0420"
          and cmap.get(0x58) == "X" and cmap.get(0x425) == "uni0425",
          f"rc={rc} cmap={len(cmap)}")
    lower = []
    for lat, cyr in zip("aceopxy", "асеорху"):
        lower += [lat, cyr]
    rc, out, font = run_variant(
        named_src(lower), named_outline(outline, lower))
    cmap = cmap_by_format(font).get(4, {}) if font else {}
    check("7 lower homoglyph pairs coexist",
          rc == 0 and "warning" not in out.lower()
          and len(cmap) == 14
          and cmap.get(0x61) == "a" and cmap.get(0x430) == "uni0430"
          and cmap.get(0x70) == "p" and cmap.get(0x440) == "uni0440"
          and cmap.get(0x79) == "y" and cmap.get(0x443) == "uni0443",
          f"rc={rc} cmap={len(cmap)}")

    # Rest of the block binds literally.
    russian = list("АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ")
    rc, out, font = run_variant(
        named_src(russian), named_outline(outline, russian))
    cmap = cmap_by_format(font).get(4, {}) if font else {}
    check("Russian uppercase literals all bind",
          rc == 0 and len(cmap) == 33
          and cmap.get(0x401) == "uni0401"
          and cmap.get(0x42F) == "uni042F",
          f"rc={rc} cmap={len(cmap)}")
    others = list("ҐЄІЇЎЏЂЃЅЈЉЊЋЌ") + list("ґєіїў")
    rc, out, font = run_variant(
        named_src(others), named_outline(outline, others))
    cmap = cmap_by_format(font).get(4, {}) if font else {}
    check("Ukrainian/Serbian/Macedonian literals bind",
          rc == 0 and len(cmap) == len(others)
          and cmap.get(0x490) == "uni0490"
          and cmap.get(0x404) == "uni0404"
          and cmap.get(0x45E) == "uni045E",
          f"rc={rc} cmap={len(cmap)}")
    old = list("ѢѲѴѣѳѵҀҁ")
    rc, out, font = run_variant(
        named_src(old), named_outline(outline, old))
    cmap = cmap_by_format(font).get(4, {}) if font else {}
    check("pre-reform literals bind",
          rc == 0 and len(cmap) == 8
          and cmap.get(0x462) == "uni0462"
          and cmap.get(0x481) == "uni0481",
          f"rc={rc} cmap={len(cmap)}")
    marks = [chr(cp) for cp in range(0x483, 0x48A)]
    rc, out, font = run_variant(
        named_src(marks), named_outline(outline, marks))
    cmap = cmap_by_format(font).get(4, {}) if font else {}
    check("combining marks U+0483..U+0489 bind",
          rc == 0 and len(cmap) == 7
          and cmap.get(0x483) == "uni0483"
          and cmap.get(0x489) == "uni0489",
          f"rc={rc} cmap={len(cmap)}")

    # Range bits isolated.
    for label, names, ur, cp in (
            ("Cyrillic А alone", ["А"], (0, 0, 0, 0), (0, 0)),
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

    for glyph in GLYPHS:
        rc, out, _ = run_variant(
            insert_selector(glyph, "Baseline"), outline)
        check(f"{glyph} Baseline accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, font = run_variant(
        insert_selector("Ё", "CapHeight"), outline)
    check("Ё CapHeight accepted, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("А", "Б", "В", "Г", "Д", "Ж"):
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
    for glyph in ("Б", "Ё", "Ж"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        insert_selector("А", "HorizontalBar.Middle"), outline)
    check("А HorizontalBar.Middle -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    for glyph in ("В", "Г", "Д"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle -> TH068",
              rc == 1 and "TH068" in out, f"rc={rc}")
    for glyph in ("Г", "Д", "Ж"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "VerticalPair.Leftmost"),
            outline)
        check(f"{glyph} VerticalPair.Leftmost accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        insert_selector("А", "VerticalPair.Leftmost"), outline)
    check("А VerticalPair.Leftmost -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    for glyph in ("Б", "В", "Ё"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "VerticalPair.Leftmost"),
            outline)
        check(f"{glyph} VerticalPair.Leftmost -> TH067",
              rc == 1 and "TH067" in out, f"rc={rc}")

    # Replacement forms documented in the example header.
    def replace_selector(glyph, selector, extreme):
        old = f"  Contour[0].Extremes.{extreme}.AlignToGrid();"
        i = code.index(f'glyph("{glyph}")')
        j = code.index(old, i)
        return (code[:j] + f"  {selector}.AlignToGrid();"
                + code[j + len(old):])

    for glyph in GLYPHS:
        rc, out, _ = run_variant(
            replace_selector(glyph, "Baseline", "Bottom"),
            outline)
        check(f"{glyph} Baseline replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, font = run_variant(
        replace_selector("Ё", "CapHeight", "Top"), outline)
    check("Ё CapHeight replaces Extremes.Top, sCapHeight 0",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("Б", "Ё", "Ж"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "HorizontalBar.Middle",
                             "Bottom"),
            outline)
        check(f"{glyph} HorizontalBar replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    for glyph in ("Г", "Д", "Ж"):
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
        check(f"{doc} mentions cyrillic example",
              "cyrillic-letters.tsharp" in text
              and "outline-cyrillic.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
