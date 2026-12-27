#!/usr/bin/env python3
"""compiler141 system C: arrows example.

Pins the measured behaviour documented for
examples/arrows.tsharp (arrowleft / arrowright / arrowup /
arrowdown, U+2190 / U+2192 / U+2191 / U+2193): the example
compiles warning-free and reads back with the documented
glyph order, bboxes, instruction lengths, hmtx, vertical
metrics and no GSUB/GPOS/GDEF/COLR/CPAL table; cmap
Format 4 and 12 both bind U+0020 and U+2190..U+2193, and
OS/2 ulUnicodeRange sets only the Basic Latin bit from
space, no Arrows-block bit; omitting metrics() reproduces
advance 1800 only because the bearings are symmetric
(shifting the arrowright ink 100 funits right makes the
default 2000), advance 4096 warns TH202 and advance 1200
warns TH201 + TH202 but both build, and swapping the
left/right outlines compiles warning-free (direction is
not checked); the literal characters bind with uniXXXX
post names, literal plus AGL name is TH040, the look-alike
names uni2190 / leftarrow / rightarrow / arrow-left bind
nothing and uni2190 coexists as a dead glyph, arrowboth /
arrowupdn / arrowdblleft bind by name while the diagonal
names and dblarrowleft do not and literal diagonal /
double / long arrows bind; Baseline / CapHeight /
VerticalPair on the horizontal pair and HorizontalBar /
Baseline / CapHeight on the vertical pair are TH004; and
the examples/ file list, setup.py EXAMPLES and
MANIFEST.in examples entries agree mechanically.

Counts here are this suite only.  Not a GA/freeze/completion
declaration; beta2 maintenance mode, version unchanged.
Shaper fallback, RTL mirroring and rasterizer rendering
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
EXAMPLE = ROOT / "examples" / "arrows.tsharp"
OUTLINE = ROOT / "examples" / "outline-arrows.json"
RESULTS = []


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
    shape = outline["glyphs"]["arrowright"]
    return {"unitsPerEm": 2048,
            "glyphs": {n: copy.deepcopy(shape) for n in names}}


def main():
    src = EXAMPLE.read_text(encoding="utf-8")
    code = src[src.index('metrics("arrowleft")'):]
    outline = json.loads(OUTLINE.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "arrows.ttf"
        r = run_cli(EXAMPLE, OUTLINE, out)
        check("arrows example compiles warning-free",
              r.returncode == 0 and "warning" not in
              (r.stdout + r.stderr).lower(),
              f"rc={r.returncode}")
        font = materialise(out)
    check("glyph order",
          font["order"] == [".notdef", "arrowleft",
                            "arrowright", "arrowup",
                            "arrowdown", "space"],
          f"{font['order']}")
    subs = {(fmt, pid, eid) for fmt, pid, eid, _
            in font["cmap_subs"]}
    check("cmap subtable formats/platforms",
          subs == {(4, 3, 1), (12, 3, 10)}, f"{subs}")
    expected_cmap = {0x20: "space", 0x2190: "arrowleft",
                     0x2191: "arrowup", 0x2192: "arrowright",
                     0x2193: "arrowdown"}
    by_fmt = cmap_by_format(font)
    check("Format 4 and 12 both bind space + four arrows",
          by_fmt.get(4) == expected_cmap
          and by_fmt.get(12) == expected_cmap,
          f"{by_fmt}")
    check("bboxes",
          font["bbox"]["arrowleft"] == (200, 350, 1600, 1250)
          and font["bbox"]["arrowright"] == (200, 350, 1600, 1250)
          and font["bbox"]["arrowup"] == (350, 100, 1450, 1500)
          and font["bbox"]["arrowdown"] == (350, 100, 1450, 1500),
          f"{font['bbox']}")
    check("instruction lengths 29 each",
          all(font["instr"][g] == 29 for g in
              ("arrowleft", "arrowright", "arrowup",
               "arrowdown")),
          f"{font['instr']}")
    check("hmtx",
          font["hmtx"]["arrowleft"] == (1800, 200)
          and font["hmtx"]["arrowright"] == (1800, 200)
          and font["hmtx"]["arrowup"] == (1800, 350)
          and font["hmtx"]["arrowdown"] == (1800, 350)
          and font["hmtx"]["space"] == (512, 0),
          f"{font['hmtx']}")
    check("head bbox", font["head_bbox"] == (100, 0, 1600, 1500),
          f"{font['head_bbox']}")
    check("hhea ascent/descent/advanceWidthMax",
          font["hhea"] == (1500, 0, 1800), f"{font['hhea']}")
    check("OS/2 typo/win/x-height/cap-height",
          font["os2"] == (1500, 0, 1500, 0, 0, 0),
          f"{font['os2']}")
    check("ulUnicodeRange: Basic Latin bit only",
          font["unicode_ranges"] == (0x1, 0, 0, 0),
          f"{[hex(x) for x in font['unicode_ranges']]}")
    check("ulCodePageRange 0/0",
          font["codepage_ranges"] == (0, 0),
          f"{font['codepage_ranges']}")
    check("no GSUB/GPOS/GDEF/COLR/CPAL table",
          not ({"GSUB", "GPOS", "GDEF", "COLR", "CPAL"}
               & font["tables"]),
          f"{sorted(font['tables'])}")
    check("overall checksum 0xB1B0AFBA",
          font["checksum"] == 0xB1B0AFBA,
          f"{font['checksum']:#010x} bytes={font['bytes']}")

    # Omitting metrics(): symmetric bearings reproduce 1800.
    no_metrics = re.sub(r'metrics\("[^"]+"\) \{[^}]*\}\n',
                        "", code)
    rc, out, font = run_variant(no_metrics, outline)
    check("no metrics: advances 1800x4/512 warning-free",
          rc == 0 and "warning" not in out.lower()
          and font["hmtx"]["arrowright"] == (1800, 200)
          and font["hmtx"]["arrowup"] == (1800, 350)
          and font["hmtx"]["space"] == (512, 0),
          f"rc={rc}")
    shifted = copy.deepcopy(outline)
    for contour in shifted["glyphs"]["arrowright"]["contours"]:
        for point in contour:
            point["x"] += 100
    rc, out, font = run_variant(no_metrics, shifted)
    check("no metrics, ink shifted +100: default advance 2000",
          rc == 0 and "warning" not in out.lower()
          and font["hmtx"]["arrowright"] == (2000, 300),
          f"rc={rc}")

    # Advance changes on arrowright (second metrics block):
    # declared rsb no longer matches, ink may not fit.
    starts = [m.start() for m in
              re.finditer(r"advance = 1800", code)]
    for value, codes in (("4096", ("TH202",)),
                         ("1200", ("TH201", "TH202"))):
        variant = (code[:starts[1]] + f"advance = {value}"
                   + code[starts[1] + len("advance = 1800"):])
        rc, out, font = run_variant(variant, outline)
        check(f"arrowright advance {value} -> "
              f"{'+'.join(codes)} but builds",
              rc == 0 and all(c in out for c in codes)
              and font["hmtx"]["arrowright"]
              == (int(value), 200),
              f"rc={rc}")

    # Direction is not checked: swapped outlines build.
    swapped = copy.deepcopy(outline)
    (swapped["glyphs"]["arrowleft"],
     swapped["glyphs"]["arrowright"]) = (
        swapped["glyphs"]["arrowright"],
        swapped["glyphs"]["arrowleft"])
    rc, out, font = run_variant(code, swapped)
    check("swapped left/right outlines compile warning-free",
          rc == 0 and "warning" not in out.lower()
          and cmap_by_format(font).get(4) == expected_cmap,
          f"rc={rc}")

    # Literal characters bind with uniXXXX post names.
    literal = {"arrowleft": "←", "arrowright": "→",
               "arrowup": "↑", "arrowdown": "↓"}
    lit_src = code
    for name, char in literal.items():
        lit_src = lit_src.replace(name, char)
    lit_outline = copy.deepcopy(outline)
    lit_outline["glyphs"] = {
        literal.get(k, k): v
        for k, v in outline["glyphs"].items()}
    rc, out, font = run_variant(lit_src, lit_outline)
    check("literal arrows bind, post names uni2190..uni2193",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "uni2190",
                                "uni2192", "uni2191",
                                "uni2193", "space"]
          and cmap_by_format(font).get(4) == {
              0x20: "space", 0x2190: "uni2190",
              0x2191: "uni2191", 0x2192: "uni2192",
              0x2193: "uni2193"},
          f"rc={rc}")

    # Literal plus AGL name of one arrow: TH040.
    rc, out, _ = run_variant(
        named_src(["←", "arrowleft"]),
        named_outline(outline, ["←", "arrowleft"]))
    check("literal + arrowleft -> TH040",
          rc == 1 and "TH040" in out, f"rc={rc}")

    # Look-alike names bind nothing; uni2190 coexists dead.
    for name in ("uni2190", "leftarrow", "rightarrow",
                 "arrow-left"):
        rc, out, font = run_variant(
            named_src([name]), named_outline(outline, [name]))
        check(f"{name} binds no codepoint",
              rc == 0 and "warning" not in out.lower()
              and cmap_by_format(font).get(4) == {}
              and cmap_by_format(font).get(12) == {},
              f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["arrowleft", "uni2190"]),
        named_outline(outline, ["arrowleft", "uni2190"]))
    check("uni2190 coexists with arrowleft as dead glyph",
          rc == 0 and "warning" not in out.lower()
          and cmap_by_format(font).get(4)
          == {0x2190: "arrowleft"},
          f"rc={rc}")

    # Beyond the cardinal four: some names bind, diagonal
    # names do not, literal forms bind.
    rc, out, font = run_variant(
        named_src(["arrowboth", "arrowupdn", "arrowdblleft"]),
        named_outline(outline, ["arrowboth", "arrowupdn",
                                "arrowdblleft"]))
    check("arrowboth/arrowupdn/arrowdblleft bind by name",
          rc == 0 and cmap_by_format(font).get(4) == {
              0x2194: "arrowboth", 0x2195: "arrowupdn",
              0x21D0: "arrowdblleft"},
          f"rc={rc}")
    dead = ["arrowne", "arrowse", "arrowsw", "arrownw",
            "dblarrowleft"]
    rc, out, font = run_variant(
        named_src(dead), named_outline(outline, dead))
    check("diagonal names + dblarrowleft bind nothing",
          rc == 0 and "warning" not in out.lower()
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    chars = ["↖", "↗", "↘", "↙", "⇐", "⇑", "⇒", "⇓",
             "⟵", "⟶"]
    rc, out, font = run_variant(
        named_src(chars), named_outline(outline, chars))
    check("literal diagonal/double/long arrows bind",
          rc == 0 and cmap_by_format(font).get(4) == {
              ord(c): f"uni{ord(c):04X}" for c in chars},
          f"rc={rc}")

    # Anchors follow the shaft.
    for selector in ("Baseline", "CapHeight",
                     "VerticalPair.Leftmost"):
        rc, out, _ = run_variant(
            code.replace("HorizontalBar.Middle", selector, 1),
            outline)
        check(f"horizontal pair {selector} -> TH004",
              rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, _ = run_variant(
        code.replace("VerticalPair.Leftmost",
                     "HorizontalBar.Middle", 1), outline)
    check("vertical pair HorizontalBar.Middle -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, _ = run_variant(
        code.replace("Contour[0].Extremes.Bottom",
                     "Baseline", 1), outline)
    check("vertical pair Baseline -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, _ = run_variant(
        code.replace("Contour[0].Extremes.Top",
                     "CapHeight", 1), outline)
    check("vertical pair CapHeight -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")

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
        check(f"{doc} mentions arrows example",
              "arrows.tsharp" in text
              and "outline-arrows.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
