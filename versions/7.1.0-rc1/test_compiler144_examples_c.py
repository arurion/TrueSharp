#!/usr/bin/env python3
"""compiler144 system C: brackets example.

Pins the measured behaviour documented for
examples/brackets.tsharp (parenleft / parenright /
bracketleft / bracketright / braceleft / braceright):
the example compiles warning-free and reads back with
the documented glyph order, tall bboxes (y -300..1700),
instruction lengths, hmtx, vertical metrics and no
GSUB/GPOS/GDEF/COLR/CPAL table; cmap Format 4 and 12
both bind the 7 documented codepoints; literal '(' /
'[' / '{' duplicate their name bindings (TH040); the
look-alike names and the large-bracket piece names bind
nothing and uni0028 coexists as a dead glyph;
angleleft / angleright bind U+2329 / U+232A (not the
mathematical U+27E8 / U+27E9, whose literal binds with
post name uni27E8), guilsingl and guillemot names bind
theirs, the CJK corner-bracket names bind nothing
while the literal corner bracket binds U+300C and the
literal fullwidth parenthesis U+FF08, and the .full
suffixed names bind nothing; OS/2 ulUnicodeRange 0x1
and ulCodePageRange 0x20000001 come from the ASCII
brackets (parenleft alone gives the same pair, space
alone gives codepage 0); omitting metrics() drops only
the asymmetric braceright 1000 -> 900, advance 4096
warns TH202 and 650 warns TH201 + TH202 but both build;
Baseline is TH004 on all three shapes, CapHeight is
TH004 on parenleft but accepted on bracketleft /
braceleft (band follows head.yMax 1700, sCapHeight
stays 0), HorizontalBar.Middle is TH004 on all three
shapes, Descender / XHeight are TH004 on bracketleft,
and VerticalPair.Leftmost is accepted on all three
shapes; and the examples/ file list, setup.py EXAMPLES
and MANIFEST.in examples entries agree mechanically.

Counts here are this suite only.  Not a GA/freeze/
completion declaration; beta2 maintenance mode, version
unchanged.  Shaper behaviour (bracket pairing, mirroring
in right-to-left text, line-height clipping, fallback)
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
EXAMPLE = ROOT / "examples" / "brackets.tsharp"
OUTLINE = ROOT / "examples" / "outline-brackets.json"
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
    shape = outline["glyphs"]["bracketleft"]
    return {"unitsPerEm": 2048,
            "glyphs": {n: copy.deepcopy(shape) for n in names}}


def main():
    src = EXAMPLE.read_text(encoding="utf-8")
    code = src[src.index('metrics("parenleft")'):]
    outline = json.loads(OUTLINE.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "brackets.ttf"
        r = run_cli(EXAMPLE, OUTLINE, out)
        check("brackets example compiles warning-free",
              r.returncode == 0 and "warning" not in
              (r.stdout + r.stderr).lower(),
              f"rc={r.returncode}")
        font = materialise(out)
    check("glyph order",
          font["order"] == [".notdef", "parenleft",
                            "parenright", "bracketleft",
                            "bracketright", "braceleft",
                            "braceright", "space"],
          f"{font['order']}")
    subs = {(fmt, pid, eid) for fmt, pid, eid, _
            in font["cmap_subs"]}
    check("cmap subtable formats/platforms",
          subs == {(4, 3, 1), (12, 3, 10)}, f"{subs}")
    expected_cmap = {0x20: "space", 0x28: "parenleft",
                     0x29: "parenright", 0x5B: "bracketleft",
                     0x5D: "bracketright", 0x7B: "braceleft",
                     0x7D: "braceright"}
    by_fmt = cmap_by_format(font)
    check("Format 4 and 12 both bind the 7 codepoints",
          by_fmt.get(4) == expected_cmap
          and by_fmt.get(12) == expected_cmap,
          f"{by_fmt}")
    check("tall bboxes y -300..1700",
          all(font["bbox"][g] == (250, -300, 650, 1700)
              for g in ("parenleft", "parenright",
                        "bracketleft", "bracketright"))
          and all(font["bbox"][g] == (200, -300, 700, 1700)
                  for g in ("braceleft", "braceright")),
          f"{font['bbox']}")
    check("instruction lengths all 14",
          all(font["instr"][g] == 14
              for g in ("parenleft", "parenright",
                        "bracketleft", "bracketright",
                        "braceleft", "braceright")),
          f"{font['instr']}")
    check("hmtx",
          font["hmtx"]["parenleft"] == (900, 250)
          and font["hmtx"]["parenright"] == (900, 250)
          and font["hmtx"]["bracketleft"] == (900, 250)
          and font["hmtx"]["bracketright"] == (900, 250)
          and font["hmtx"]["braceleft"] == (900, 200)
          and font["hmtx"]["braceright"] == (1000, 200)
          and font["hmtx"]["space"] == (512, 0),
          f"{font['hmtx']}")
    check("head bbox", font["head_bbox"] == (100, -300, 924, 1700),
          f"{font['head_bbox']}")
    check("hhea ascent/descent/advanceWidthMax",
          font["hhea"] == (1700, -300, 1024), f"{font['hhea']}")
    check("OS/2 typo/win/x-height/cap-height",
          font["os2"] == (1700, -300, 1700, 300, 0, 0),
          f"{font['os2']}")
    check("ulUnicodeRange 0x1/0/0/0",
          font["unicode_ranges"] == (0x1, 0, 0, 0),
          f"{[hex(x) for x in font['unicode_ranges']]}")
    check("ulCodePageRange 0x20000001/0",
          font["codepage_ranges"] == (0x20000001, 0),
          f"{[hex(x) for x in font['codepage_ranges']]}")
    check("no GSUB/GPOS/GDEF/COLR/CPAL table",
          not ({"GSUB", "GPOS", "GDEF", "COLR", "CPAL"}
               & font["tables"]),
          f"{sorted(font['tables'])}")
    check("1428 bytes, overall checksum 0xB1B0AFBA",
          font["bytes"] == 1428
          and font["checksum"] == 0xB1B0AFBA,
          f"{font['checksum']:#010x} bytes={font['bytes']}")

    # Omitting metrics(): only asymmetric braceright drops.
    no_metrics = re.sub(r'metrics\("[^"]+"\) \{[^}]*\}\n',
                        "", code)
    rc, out, font = run_variant(no_metrics, outline)
    check("no metrics: braceright 1000->900, rest reproduced",
          rc == 0 and "warning" not in out.lower()
          and font["hmtx"]["braceright"] == (900, 200)
          and font["hmtx"]["braceleft"] == (900, 200)
          and font["hmtx"]["parenleft"] == (900, 250)
          and font["hmtx"]["bracketright"] == (900, 250)
          and font["hmtx"]["space"] == (512, 0),
          f"rc={rc}")

    for value, codes in (("4096", ("TH202",)),
                         ("650", ("TH201", "TH202"))):
        variant = code.replace("advance = 1000",
                               f"advance = {value}", 1)
        rc, out, font = run_variant(variant, outline)
        check(f"braceright advance {value} -> "
              f"{'+'.join(codes)} but builds",
              rc == 0 and all(c in out for c in codes)
              and font["hmtx"]["braceright"] == (int(value), 200),
              f"rc={rc}")

    # Literals duplicate their name bindings.
    for label, pair in (("literal ( + parenleft",
                         ["(", "parenleft"]),
                        ("literal [ + bracketleft",
                         ["[", "bracketleft"]),
                        ("literal { + braceleft",
                         ["{", "braceleft"])):
        rc, out, _ = run_variant(
            named_src(pair), named_outline(outline, pair))
        check(f"{label} -> TH040",
              rc == 1 and "TH040" in out, f"rc={rc}")

    # Look-alike and piece names bind nothing; uni0028
    # coexists dead next to parenleft.
    dead = ["parenLeft", "leftparen", "parenthesisleft",
            "bracketLeft", "squarebracketleft", "braceLeft",
            "curlybracketleft", "uni0028", "uni005B",
            "uni007B"]
    rc, out, font = run_variant(
        named_src(dead), named_outline(outline, dead))
    check("look-alike names bind no codepoint",
          rc == 0 and "warning" not in out.lower()
          and cmap_by_format(font).get(4) == {}
          and cmap_by_format(font).get(12) == {},
          f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["parenleft", "uni0028"]),
        named_outline(outline, ["parenleft", "uni0028"]))
    check("uni0028 coexists with parenleft as dead glyph",
          rc == 0 and "warning" not in out.lower()
          and cmap_by_format(font).get(4)
          == {0x28: "parenleft"},
          f"rc={rc}")
    pieces = ["parenlefttp", "parenleftex", "parenleftbt",
              "bracketlefttp", "bracketleftex",
              "bracketleftbt", "bracelefttp", "braceleftmid",
              "braceleftbt", "braceex"]
    rc, out, font = run_variant(
        named_src(pieces), named_outline(outline, pieces))
    check("large-bracket piece names bind no codepoint",
          rc == 0 and "warning" not in out.lower()
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")

    # Angle/guil names bind theirs (angle at U+2329/232A);
    # the literal mathematical angle bracket coexists.
    others = ["angleleft", "angleright", "guilsinglleft",
              "guilsinglright", "guillemotleft",
              "guillemotright"]
    rc, out, font = run_variant(
        named_src(others), named_outline(outline, others))
    check("angle/guil names bind their codepoints",
          rc == 0 and cmap_by_format(font).get(4) == {
              0xAB: "guillemotleft", 0xBB: "guillemotright",
              0x2039: "guilsinglleft",
              0x203A: "guilsinglright",
              0x2329: "angleleft", 0x232A: "angleright"},
          f"rc={rc}")
    names = ["⟨", "angleleft"]
    rc, out, font = run_variant(
        named_src(names), named_outline(outline, names))
    check("literal U+27E8 coexists with angleleft",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "uni27E8",
                                "angleleft"]
          and cmap_by_format(font).get(4) == {
              0x2329: "angleleft", 0x27E8: "uni27E8"},
          f"rc={rc}")

    # CJK names dead; literal corner/fullwidth bind and
    # coexist; .full suffixed names dead.
    cjk = ["cornerbracketleft", "cornerbracketright",
           "whitecornerbracketleft",
           "whitecornerbracketright",
           "blacklenticularbracketleft",
           "blacklenticularbracketright",
           "tortoiseshellbracketleft",
           "tortoiseshellbracketright"]
    rc, out, font = run_variant(
        named_src(cjk), named_outline(outline, cjk))
    check("CJK bracket names bind no codepoint",
          rc == 0 and "warning" not in out.lower()
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    names = ["「", "cornerbracketleft"]
    rc, out, font = run_variant(
        named_src(names), named_outline(outline, names))
    check("literal corner bracket binds U+300C, coexists",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "uni300C",
                                "cornerbracketleft"]
          and cmap_by_format(font).get(4)
          == {0x300C: "uni300C"},
          f"rc={rc}")
    names = ["（", "parenleft"]
    rc, out, font = run_variant(
        named_src(names), named_outline(outline, names))
    check("literal fullwidth paren binds U+FF08, coexists",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "uniFF08",
                                "parenleft"]
          and cmap_by_format(font).get(4) == {
              0x28: "parenleft", 0xFF08: "uniFF08"},
          f"rc={rc}")
    full = ["parenleft.full", "bracketleft.full",
            "braceleft.full"]
    rc, out, font = run_variant(
        named_src(full), named_outline(outline, full))
    check(".full suffixed names bind no codepoint",
          rc == 0 and "warning" not in out.lower()
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")

    # Range bits isolated: parenleft alone gives the pair,
    # space alone gives only the 0x1 bit.
    for label, names, ur, cp in (
            ("parenleft alone", ["parenleft"],
             (0x1, 0, 0, 0), (0x20000001, 0)),
            ("space alone", ["space"],
             (0x1, 0, 0, 0), (0, 0))):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(f"range bits: {label}",
              rc == 0 and font["unicode_ranges"] == ur
              and font["codepage_ranges"] == cp,
              f"rc={rc} ur={font['unicode_ranges'] if font else None}")

    # Anchors follow the geometry: no horizontal edge at
    # y = 0 (Baseline TH004 everywhere), CapHeight band
    # follows head.yMax 1700 so only shapes with a
    # horizontal top edge accept it, serifs are not a
    # horizontal bar, VerticalPair.Leftmost works.
    def insert_selector(glyph, selector):
        old = f'glyph("{glyph}") {{\n  Contour[0].Extremes.Left'
        new = (f'glyph("{glyph}") {{\n'
               f'  {selector}.AlignToGrid();\n'
               '  Contour[0].Extremes.Left')
        assert code.count(old) == 1, (glyph, selector)
        return code.replace(old, new, 1)

    for glyph in ("parenleft", "bracketleft", "braceleft"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "Baseline"), outline)
        check(f"{glyph} Baseline -> TH004",
              rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, _ = run_variant(
        insert_selector("parenleft", "CapHeight"), outline)
    check("parenleft CapHeight -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    for glyph in ("bracketleft", "braceleft"):
        rc, out, font = run_variant(
            insert_selector(glyph, "CapHeight"), outline)
        check(f"{glyph} CapHeight accepted, sCapHeight 0",
              rc == 0 and "warning" not in out.lower()
              and font["os2"][5] == 0,
              f"rc={rc}")
    for glyph in ("parenleft", "bracketleft", "braceleft"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle -> TH004",
              rc == 1 and "TH004" in out, f"rc={rc}")
    for selector in ("Descender", "XHeight"):
        rc, out, _ = run_variant(
            insert_selector("bracketleft", selector), outline)
        check(f"bracketleft {selector} -> TH004",
              rc == 1 and "TH004" in out, f"rc={rc}")
    for glyph in ("parenleft", "bracketleft", "braceleft"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "VerticalPair.Leftmost"),
            outline)
        check(f"{glyph} VerticalPair.Leftmost accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")

    # Replacement forms documented in the example header.
    old = ('glyph("bracketleft") {\n'
           '  Contour[0].Extremes.Left.AlignToGrid();\n'
           '  Contour[0].Extremes.Bottom.AlignToGrid();\n'
           '  Contour[0].Extremes.Top.AlignToGrid();')
    new = ('glyph("bracketleft") {\n'
           '  Contour[0].Extremes.Left.AlignToGrid();\n'
           '  Contour[0].Extremes.Bottom.AlignToGrid();\n'
           '  CapHeight.AlignToGrid();')
    assert code.count(old) == 1
    rc, out, font = run_variant(code.replace(old, new, 1),
                                outline)
    check("bracketleft CapHeight replaces Extremes.Top",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("parenleft", "braceleft"):
        old = (f'glyph("{glyph}") {{\n'
               '  Contour[0].Extremes.Left.AlignToGrid();')
        new = (f'glyph("{glyph}") {{\n'
               '  VerticalPair.Leftmost.AlignToGrid();')
        assert code.count(old) == 1, glyph
        rc, out, _ = run_variant(code.replace(old, new, 1),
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
        check(f"{doc} mentions brackets example",
              "brackets.tsharp" in text
              and "outline-brackets.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
