#!/usr/bin/env python3
"""compiler143 system C: math-operators example.

Pins the measured behaviour documented for
examples/math-operators.tsharp (plus / minus / multiply /
divide / equal / less / greater / plusminus): the example
compiles warning-free and reads back with the documented
glyph order, bboxes, instruction lengths, hmtx, vertical
metrics and no GSUB/GPOS/GDEF/COLR/CPAL table; cmap
Format 4 and 12 both bind the 9 documented codepoints,
with minus at U+2212 and no U+002D at all; the literal
'-' binds U+002D and coexists with minus, while literal
'+', literal minus sign, multiplication sign, plus-minus
sign and '=' duplicate their name bindings (TH040); the
look-alike names minusplus / hyphenminus / times /
division / notsign / not / uni2212 / uni00D7 bind nothing
and uni2212 coexists as a dead glyph, other measured
operator names bind theirs, exists / forall bind nothing
and logicalnot binds U+00AC; OS/2 ulUnicodeRange 0x3 and
ulCodePageRange 0x20000001 come from the ASCII and
Latin-1 operators, not from minus (isolated by variant);
omitting metrics() drops only the asymmetric plusminus
1500 -> 1400, advance 4096 warns TH202 and 1100 warns
TH201 + TH202 but both build; Baseline on plus/minus,
CapHeight on plus and HorizontalBar.Middle on multiply /
less are TH004, and HorizontalBar.Middle on the two-bar
equal is TH067; and the examples/ file list, setup.py
EXAMPLES and MANIFEST.in examples entries agree
mechanically.

Counts here are this suite only.  Not a GA/freeze/completion
declaration; beta2 maintenance mode, version unchanged.
Shaper behaviour (hyphen-minus substitution, operator
spacing, fallback) and rasterizer rendering are not
verified by this suite.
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
EXAMPLE = ROOT / "examples" / "math-operators.tsharp"
OUTLINE = ROOT / "examples" / "outline-math.json"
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
    shape = outline["glyphs"]["minus"]
    return {"unitsPerEm": 2048,
            "glyphs": {n: copy.deepcopy(shape) for n in names}}


def main():
    src = EXAMPLE.read_text(encoding="utf-8")
    code = src[src.index('metrics("plus")'):]
    outline = json.loads(OUTLINE.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "math.ttf"
        r = run_cli(EXAMPLE, OUTLINE, out)
        check("math example compiles warning-free",
              r.returncode == 0 and "warning" not in
              (r.stdout + r.stderr).lower(),
              f"rc={r.returncode}")
        font = materialise(out)
    check("glyph order",
          font["order"] == [".notdef", "plus", "minus",
                            "multiply", "divide", "equal",
                            "less", "greater", "plusminus",
                            "space"],
          f"{font['order']}")
    subs = {(fmt, pid, eid) for fmt, pid, eid, _
            in font["cmap_subs"]}
    check("cmap subtable formats/platforms",
          subs == {(4, 3, 1), (12, 3, 10)}, f"{subs}")
    expected_cmap = {0x20: "space", 0x2B: "plus",
                     0x3C: "less", 0x3D: "equal",
                     0x3E: "greater", 0xB1: "plusminus",
                     0xD7: "multiply", 0xF7: "divide",
                     0x2212: "minus"}
    by_fmt = cmap_by_format(font)
    check("Format 4 and 12 both bind the 9 codepoints",
          by_fmt.get(4) == expected_cmap
          and by_fmt.get(12) == expected_cmap,
          f"{by_fmt}")
    check("no U+002D in cmap",
          0x2D not in by_fmt.get(4, {}),
          f"{sorted(hex(k) for k in by_fmt.get(4, {}))}")
    check("bboxes",
          font["bbox"]["plus"] == (200, 100, 1200, 1100)
          and font["bbox"]["minus"] == (200, 500, 1200, 700)
          and font["bbox"]["multiply"] == (300, 250, 1100, 950)
          and font["bbox"]["divide"] == (200, 150, 1200, 1050)
          and font["bbox"]["equal"] == (200, 350, 1200, 850)
          and font["bbox"]["less"] == (300, 250, 1100, 950)
          and font["bbox"]["greater"] == (300, 250, 1100, 950)
          and font["bbox"]["plusminus"] == (200, 200, 1200, 1100),
          f"{font['bbox']}")
    check("instruction lengths",
          font["instr"]["plus"] == 37
          and font["instr"]["minus"] == 29
          and font["instr"]["multiply"] == 14
          and font["instr"]["divide"] == 41
          and font["instr"]["equal"] == 18
          and font["instr"]["less"] == 14
          and font["instr"]["greater"] == 14
          and font["instr"]["plusminus"] == 22,
          f"{font['instr']}")
    check("hmtx",
          font["hmtx"]["plus"] == (1400, 200)
          and font["hmtx"]["minus"] == (1400, 200)
          and font["hmtx"]["multiply"] == (1400, 300)
          and font["hmtx"]["divide"] == (1400, 200)
          and font["hmtx"]["equal"] == (1400, 200)
          and font["hmtx"]["less"] == (1400, 300)
          and font["hmtx"]["greater"] == (1400, 300)
          and font["hmtx"]["plusminus"] == (1500, 200)
          and font["hmtx"]["space"] == (512, 0),
          f"{font['hmtx']}")
    check("head bbox", font["head_bbox"] == (100, 0, 1200, 1400),
          f"{font['head_bbox']}")
    check("hhea ascent/descent/advanceWidthMax",
          font["hhea"] == (1400, 0, 1500), f"{font['hhea']}")
    check("OS/2 typo/win/x-height/cap-height",
          font["os2"] == (1400, 0, 1400, 0, 0, 0),
          f"{font['os2']}")
    check("ulUnicodeRange 0x3/0/0/0",
          font["unicode_ranges"] == (0x3, 0, 0, 0),
          f"{[hex(x) for x in font['unicode_ranges']]}")
    check("ulCodePageRange 0x20000001/0",
          font["codepage_ranges"] == (0x20000001, 0),
          f"{[hex(x) for x in font['codepage_ranges']]}")
    check("no GSUB/GPOS/GDEF/COLR/CPAL table",
          not ({"GSUB", "GPOS", "GDEF", "COLR", "CPAL"}
               & font["tables"]),
          f"{sorted(font['tables'])}")
    check("1656 bytes, overall checksum 0xB1B0AFBA",
          font["bytes"] == 1656
          and font["checksum"] == 0xB1B0AFBA,
          f"{font['checksum']:#010x} bytes={font['bytes']}")

    # Omitting metrics(): only asymmetric plusminus drops.
    no_metrics = re.sub(r'metrics\("[^"]+"\) \{[^}]*\}\n',
                        "", code)
    rc, out, font = run_variant(no_metrics, outline)
    check("no metrics: plusminus 1500->1400, rest reproduced",
          rc == 0 and "warning" not in out.lower()
          and font["hmtx"]["plusminus"] == (1400, 200)
          and font["hmtx"]["plus"] == (1400, 200)
          and font["hmtx"]["multiply"] == (1400, 300)
          and font["hmtx"]["less"] == (1400, 300)
          and font["hmtx"]["space"] == (512, 0),
          f"rc={rc}")

    for value, codes in (("4096", ("TH202",)),
                         ("1100", ("TH201", "TH202"))):
        variant = code.replace("advance = 1500",
                               f"advance = {value}", 1)
        rc, out, font = run_variant(variant, outline)
        check(f"plusminus advance {value} -> "
              f"{'+'.join(codes)} but builds",
              rc == 0 and all(c in out for c in codes)
              and font["hmtx"]["plusminus"] == (int(value), 200),
              f"rc={rc}")

    # Literal '-' fills the missing U+002D and coexists
    # with minus; other literals duplicate their names.
    names = ["minus", "-"]
    rc, out, font = run_variant(
        named_src(names), named_outline(outline, names))
    check("literal '-' coexists with minus at U+002D",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "minus", "-"]
          and cmap_by_format(font).get(4) == {
              0x2D: "-", 0x2212: "minus"},
          f"rc={rc}")
    for label, pair in (("literal + + plus", ["+", "plus"]),
                        ("literal − + minus", ["−", "minus"]),
                        ("literal × + multiply",
                         ["×", "multiply"]),
                        ("literal ± + plusminus",
                         ["±", "plusminus"]),
                        ("literal = + equal", ["=", "equal"])):
        rc, out, _ = run_variant(
            named_src(pair), named_outline(outline, pair))
        check(f"{label} -> TH040",
              rc == 1 and "TH040" in out, f"rc={rc}")

    # Look-alike names bind nothing; uni2212 coexists dead.
    dead = ["minusplus", "hyphenminus", "times", "division",
            "notsign", "not", "uni2212", "uni00D7"]
    rc, out, font = run_variant(
        named_src(dead), named_outline(outline, dead))
    check("look-alike names bind no codepoint",
          rc == 0 and "warning" not in out.lower()
          and cmap_by_format(font).get(4) == {}
          and cmap_by_format(font).get(12) == {},
          f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["minus", "uni2212"]),
        named_outline(outline, ["minus", "uni2212"]))
    check("uni2212 coexists with minus as dead glyph",
          rc == 0 and "warning" not in out.lower()
          and cmap_by_format(font).get(4)
          == {0x2212: "minus"},
          f"rc={rc}")

    # Other operator names; exists/forall dead; logicalnot.
    others = ["notequal", "lessequal", "greaterequal",
              "approxequal", "infinity", "radical",
              "summation", "product"]
    rc, out, font = run_variant(
        named_src(others), named_outline(outline, others))
    check("other operator names bind their codepoints",
          rc == 0 and cmap_by_format(font).get(4) == {
              0x220F: "product", 0x2211: "summation",
              0x221A: "radical", 0x221E: "infinity",
              0x2248: "approxequal", 0x2260: "notequal",
              0x2264: "lessequal", 0x2265: "greaterequal"},
          f"rc={rc}")
    more = ["integral", "element", "emptyset",
            "asteriskmath", "proportional", "logicalnot",
            "exists", "forall"]
    rc, out, font = run_variant(
        named_src(more), named_outline(outline, more))
    check("integral/element/etc bind, exists/forall dead",
          rc == 0 and cmap_by_format(font).get(4) == {
              0xAC: "logicalnot", 0x2205: "emptyset",
              0x2208: "element", 0x2217: "asteriskmath",
              0x221D: "proportional", 0x222B: "integral"},
          f"rc={rc}")

    # Range bits isolated: minus sets none, plus sets 0x1
    # and the whole codepage value, multiply sets 0x2 and
    # codepage 1, space+minus only 0x1.
    for label, names, ur, cp in (
            ("minus alone", ["minus"],
             (0, 0, 0, 0), (0, 0)),
            ("plus alone", ["plus"],
             (0x1, 0, 0, 0), (0x20000001, 0)),
            ("multiply alone", ["multiply"],
             (0x2, 0, 0, 0), (1, 0)),
            ("space+minus", ["space", "minus"],
             (0x1, 0, 0, 0), (0, 0))):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(f"range bits: {label}",
              rc == 0 and font["unicode_ranges"] == ur
              and font["codepage_ranges"] == cp,
              f"rc={rc} ur={font['unicode_ranges'] if font else None}")

    # Anchors follow the geometry: floating ink has no
    # Baseline/CapHeight edge, a single bar takes
    # HorizontalBar.Middle, two bars make it ambiguous.
    selector_variants = (
        ("plus Baseline", "TH004",
         'glyph("plus") {\n  Contour[0].Extremes.Left',
         'glyph("plus") {\n  Baseline.AlignToGrid();\n'
         '  Contour[0].Extremes.Left'),
        ("minus Baseline", "TH004",
         'glyph("minus") {\n  Contour[0].Extremes.Left',
         'glyph("minus") {\n  Baseline.AlignToGrid();\n'
         '  Contour[0].Extremes.Left'),
        ("plus CapHeight", "TH004",
         'glyph("plus") {\n  Contour[0].Extremes.Left',
         'glyph("plus") {\n  CapHeight.AlignToGrid();\n'
         '  Contour[0].Extremes.Left'),
        ("multiply HorizontalBar.Middle", "TH004",
         'glyph("multiply") {\n  Contour[0].Extremes.Left',
         'glyph("multiply") {\n'
         '  HorizontalBar.Middle.AlignToGrid();\n'
         '  Contour[0].Extremes.Left'),
        ("less HorizontalBar.Middle", "TH004",
         'glyph("less") {\n  Contour[0].Extremes.Left',
         'glyph("less") {\n'
         '  HorizontalBar.Middle.AlignToGrid();\n'
         '  Contour[0].Extremes.Left'),
        ("equal HorizontalBar.Middle", "TH067",
         'glyph("equal") {\n  // Two bars: '
         'HorizontalBar.Middle is ambiguous (TH067),\n'
         '  // so each contour is anchored on its own.\n'
         '  Contour[0].Extremes.Left',
         'glyph("equal") {\n'
         '  HorizontalBar.Middle.AlignToGrid();\n'
         '  Contour[0].Extremes.Left'),
    )
    for label, diag, old, new in selector_variants:
        assert code.count(old) == 1, label
        rc, out, _ = run_variant(code.replace(old, new, 1),
                                 outline)
        check(f"{label} -> {diag}",
              rc == 1 and diag in out, f"rc={rc}")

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
        check(f"{doc} mentions math example",
              "math-operators.tsharp" in text
              and "outline-math.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
