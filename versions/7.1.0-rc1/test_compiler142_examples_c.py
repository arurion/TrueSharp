#!/usr/bin/env python3
"""compiler142 system C: greek-letters example.

Pins the measured behaviour documented for
examples/greek-letters.tsharp (Alpha / Delta / Omega /
alpha / omega / mu / sigma / sigma1): the example compiles
warning-free and reads back with the documented glyph
order, bboxes, instruction lengths, hmtx, vertical metrics
and no GSUB/GPOS/GDEF/COLR/CPAL table; cmap Format 4 and
12 both bind the 9 documented codepoints, with Delta at
U+2206, Omega at U+2126 and mu at U+00B5 and no U+0394 /
U+03A9 / U+03BC at all; the literal Delta / Omega / mu
bind the missing Greek codepoints and coexist with the
names, while literal Alpha + Alpha and literal final
sigma + sigma1 are TH040; the look-alike names ohm /
micro / finalsigma / uni0394 / uni03A9 / uni03BC /
Delta1 / alphaacute bind nothing and uni03A9 coexists as
a dead glyph, other measured Greek names bind their
Greek-block codepoints, tonos names bind, and theta1 /
phi1 / partialdiff bind their symbol codepoints; OS/2
ulUnicodeRange 0x3 and ulCodePageRange 1 come from space
and mu, not from the Greek letters (isolated by variant);
omitting metrics() drops only the asymmetric Alpha
1700 -> 1600, advance 4096 warns TH202 and 1200 warns
TH201 + TH202 but both build; CapHeight on the pointed
Delta and on alpha, XHeight, Descender and Baseline on
sigma1 are TH004; and the examples/ file list, setup.py
EXAMPLES and MANIFEST.in examples entries agree
mechanically.

Counts here are this suite only.  Not a GA/freeze/completion
declaration; beta2 maintenance mode, version unchanged.
Shaper behaviour (Greek text, final sigma, U+2126/U+00B5
normalisation, fallback) and rasterizer rendering are not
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
EXAMPLE = ROOT / "examples" / "greek-letters.tsharp"
OUTLINE = ROOT / "examples" / "outline-greek.json"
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
    shape = outline["glyphs"]["Alpha"]
    return {"unitsPerEm": 2048,
            "glyphs": {n: copy.deepcopy(shape) for n in names}}


def main():
    src = EXAMPLE.read_text(encoding="utf-8")
    code = src[src.index('metrics("Alpha")'):]
    outline = json.loads(OUTLINE.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "greek.ttf"
        r = run_cli(EXAMPLE, OUTLINE, out)
        check("greek example compiles warning-free",
              r.returncode == 0 and "warning" not in
              (r.stdout + r.stderr).lower(),
              f"rc={r.returncode}")
        font = materialise(out)
    check("glyph order",
          font["order"] == [".notdef", "Alpha", "Delta",
                            "Omega", "alpha", "omega", "mu",
                            "sigma", "sigma1", "space"],
          f"{font['order']}")
    subs = {(fmt, pid, eid) for fmt, pid, eid, _
            in font["cmap_subs"]}
    check("cmap subtable formats/platforms",
          subs == {(4, 3, 1), (12, 3, 10)}, f"{subs}")
    expected_cmap = {0x20: "space", 0xB5: "mu",
                     0x391: "Alpha", 0x3B1: "alpha",
                     0x3C2: "sigma1", 0x3C3: "sigma",
                     0x3C9: "omega", 0x2126: "Omega",
                     0x2206: "Delta"}
    by_fmt = cmap_by_format(font)
    check("Format 4 and 12 both bind the 9 codepoints",
          by_fmt.get(4) == expected_cmap
          and by_fmt.get(12) == expected_cmap,
          f"{by_fmt}")
    check("no U+0394/U+03A9/U+03BC in cmap",
          not ({0x394, 0x3A9, 0x3BC} & set(by_fmt.get(4, {}))),
          f"{sorted(hex(k) for k in by_fmt.get(4, {}))}")
    check("bboxes",
          font["bbox"]["Alpha"] == (200, 0, 1400, 1400)
          and font["bbox"]["Delta"] == (200, 0, 1400, 1400)
          and font["bbox"]["Omega"] == (200, 0, 1400, 1400)
          and font["bbox"]["alpha"] == (200, 0, 1000, 1000)
          and font["bbox"]["omega"] == (200, 0, 1200, 1000)
          and font["bbox"]["mu"] == (200, -400, 1100, 1000)
          and font["bbox"]["sigma"] == (200, 0, 1100, 1000)
          and font["bbox"]["sigma1"] == (200, -400, 1100, 1000),
          f"{font['bbox']}")
    check("instruction lengths",
          font["instr"]["Alpha"] == 34
          and font["instr"]["Delta"] == 28
          and font["instr"]["Omega"] == 34
          and font["instr"]["alpha"] == 20
          and font["instr"]["omega"] == 24
          and font["instr"]["mu"] == 24
          and font["instr"]["sigma"] == 20
          and font["instr"]["sigma1"] == 14,
          f"{font['instr']}")
    check("hmtx",
          font["hmtx"]["Alpha"] == (1700, 200)
          and font["hmtx"]["Delta"] == (1600, 200)
          and font["hmtx"]["Omega"] == (1600, 200)
          and font["hmtx"]["alpha"] == (1200, 200)
          and font["hmtx"]["omega"] == (1400, 200)
          and font["hmtx"]["mu"] == (1300, 200)
          and font["hmtx"]["sigma"] == (1300, 200)
          and font["hmtx"]["sigma1"] == (1300, 200)
          and font["hmtx"]["space"] == (512, 0),
          f"{font['hmtx']}")
    check("head bbox", font["head_bbox"] == (100, -400, 1400, 1400),
          f"{font['head_bbox']}")
    check("hhea ascent/descent/advanceWidthMax",
          font["hhea"] == (1400, -400, 1700), f"{font['hhea']}")
    check("OS/2 typo/win/x-height/cap-height",
          font["os2"] == (1400, -400, 1400, 400, 0, 0),
          f"{font['os2']}")
    check("ulUnicodeRange 0x3/0/0/0",
          font["unicode_ranges"] == (0x3, 0, 0, 0),
          f"{[hex(x) for x in font['unicode_ranges']]}")
    check("ulCodePageRange 1/0",
          font["codepage_ranges"] == (1, 0),
          f"{font['codepage_ranges']}")
    check("no GSUB/GPOS/GDEF/COLR/CPAL table",
          not ({"GSUB", "GPOS", "GDEF", "COLR", "CPAL"}
               & font["tables"]),
          f"{sorted(font['tables'])}")
    check("1708 bytes, overall checksum 0xB1B0AFBA",
          font["bytes"] == 1708
          and font["checksum"] == 0xB1B0AFBA,
          f"{font['checksum']:#010x} bytes={font['bytes']}")

    # Omitting metrics(): only asymmetric Alpha drops.
    no_metrics = re.sub(r'metrics\("[^"]+"\) \{[^}]*\}\n',
                        "", code)
    rc, out, font = run_variant(no_metrics, outline)
    check("no metrics: Alpha 1700->1600, rest reproduced",
          rc == 0 and "warning" not in out.lower()
          and font["hmtx"]["Alpha"] == (1600, 200)
          and font["hmtx"]["Delta"] == (1600, 200)
          and font["hmtx"]["alpha"] == (1200, 200)
          and font["hmtx"]["mu"] == (1300, 200)
          and font["hmtx"]["space"] == (512, 0),
          f"rc={rc}")

    for value, codes in (("4096", ("TH202",)),
                         ("1200", ("TH201", "TH202"))):
        variant = code.replace("advance = 1700",
                               f"advance = {value}", 1)
        rc, out, font = run_variant(variant, outline)
        check(f"Alpha advance {value} -> "
              f"{'+'.join(codes)} but builds",
              rc == 0 and all(c in out for c in codes)
              and font["hmtx"]["Alpha"] == (int(value), 200),
              f"rc={rc}")

    # Literal Delta/Omega/mu bind the missing codepoints
    # and coexist with the names.
    chars = ["Δ", "Ω", "μ"]
    rc, out, font = run_variant(
        named_src(chars), named_outline(outline, chars))
    check("literal Δ/Ω/μ bind U+0394/U+03A9/U+03BC",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "uni0394",
                                "uni03A9", "uni03BC"]
          and cmap_by_format(font).get(4) == {
              0x394: "uni0394", 0x3A9: "uni03A9",
              0x3BC: "uni03BC"},
          f"rc={rc}")
    names = ["Delta", "Δ", "Omega", "Ω", "mu", "μ"]
    rc, out, font = run_variant(
        named_src(names), named_outline(outline, names))
    check("name + literal coexist for Delta/Omega/mu",
          rc == 0 and "warning" not in out.lower()
          and cmap_by_format(font).get(4) == {
              0xB5: "mu", 0x394: "uni0394",
              0x3A9: "uni03A9", 0x3BC: "uni03BC",
              0x2126: "Omega", 0x2206: "Delta"},
          f"rc={rc}")
    for label, pair in (("literal Α + Alpha", ["Α", "Alpha"]),
                        ("literal ς + sigma1", ["ς", "sigma1"])):
        rc, out, _ = run_variant(
            named_src(pair), named_outline(outline, pair))
        check(f"{label} -> TH040",
              rc == 1 and "TH040" in out, f"rc={rc}")

    # Look-alike names bind nothing; uni03A9 coexists dead.
    dead = ["ohm", "micro", "finalsigma", "uni0394",
            "uni03A9", "uni03BC", "Delta1", "alphaacute"]
    rc, out, font = run_variant(
        named_src(dead), named_outline(outline, dead))
    check("look-alike names bind no codepoint",
          rc == 0 and "warning" not in out.lower()
          and cmap_by_format(font).get(4) == {}
          and cmap_by_format(font).get(12) == {},
          f"rc={rc}")
    rc, out, font = run_variant(
        named_src(["Omega", "uni03A9"]),
        named_outline(outline, ["Omega", "uni03A9"]))
    check("uni03A9 coexists with Omega as dead glyph",
          rc == 0 and "warning" not in out.lower()
          and cmap_by_format(font).get(4)
          == {0x2126: "Omega"},
          f"rc={rc}")

    # Other Greek names, tonos names, symbol variants.
    others = ["Beta", "Gamma", "Epsilon", "Theta", "Lambda",
              "Pi", "Sigma", "Phi", "Psi", "beta", "gamma",
              "delta", "epsilon", "theta", "lambda", "pi",
              "phi", "psi"]
    rc, out, font = run_variant(
        named_src(others), named_outline(outline, others))
    check("other Greek names bind Greek-block codepoints",
          rc == 0 and cmap_by_format(font).get(4) == {
              0x392: "Beta", 0x393: "Gamma", 0x395: "Epsilon",
              0x398: "Theta", 0x39B: "Lambda", 0x3A0: "Pi",
              0x3A3: "Sigma", 0x3A6: "Phi", 0x3A8: "Psi",
              0x3B2: "beta", 0x3B3: "gamma", 0x3B4: "delta",
              0x3B5: "epsilon", 0x3B8: "theta",
              0x3BB: "lambda", 0x3C0: "pi", 0x3C6: "phi",
              0x3C8: "psi"},
          f"rc={rc}")
    tonos = ["alphatonos", "Alphatonos", "omegatonos"]
    rc, out, font = run_variant(
        named_src(tonos), named_outline(outline, tonos))
    check("tonos names bind",
          rc == 0 and cmap_by_format(font).get(4) == {
              0x386: "Alphatonos", 0x3AC: "alphatonos",
              0x3CE: "omegatonos"},
          f"rc={rc}")
    symbols = ["theta1", "phi1", "partialdiff"]
    rc, out, font = run_variant(
        named_src(symbols), named_outline(outline, symbols))
    check("theta1/phi1/partialdiff bind symbol codepoints",
          rc == 0 and cmap_by_format(font).get(4) == {
              0x3D1: "theta1", 0x3D5: "phi1",
              0x2202: "partialdiff"},
          f"rc={rc}")

    # Range bits isolated: Greek alone sets none, space
    # sets 0x1, mu sets 0x2 and codepage 1.
    for label, names, ur, cp in (
            ("alpha/omega/sigma alone",
             ["alpha", "omega", "sigma"], (0, 0, 0, 0), (0, 0)),
            ("space+alpha", ["space", "alpha"],
             (0x1, 0, 0, 0), (0, 0)),
            ("mu alone", ["mu"], (0x2, 0, 0, 0), (1, 0))):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(f"range bits: {label}",
              rc == 0 and font["unicode_ranges"] == ur
              and font["codepage_ranges"] == cp,
              f"rc={rc} ur={font['unicode_ranges'] if font else None}")

    # Anchors follow the geometry.
    selector_variants = (
        ("Delta CapHeight",
         'glyph("Delta") {\n  Baseline.AlignToGrid();\n'
         '  // Pointed apex: no CapHeight edge, '
         'Extremes.Top instead.\n'
         '  Contour[0].Extremes.Top',
         'glyph("Delta") {\n  Baseline.AlignToGrid();\n'
         '  CapHeight'),
        ("alpha CapHeight",
         'glyph("alpha") {\n  Baseline.AlignToGrid();\n'
         '  Contour[0].Extremes.Top',
         'glyph("alpha") {\n  Baseline.AlignToGrid();\n'
         '  CapHeight'),
        ("alpha XHeight",
         'glyph("alpha") {\n  Baseline.AlignToGrid();\n'
         '  Contour[0].Extremes.Top',
         'glyph("alpha") {\n  Baseline.AlignToGrid();\n'
         '  XHeight'),
        ("mu Descender",
         'glyph("mu") {\n  Baseline.AlignToGrid();\n'
         '  Contour[0].Extremes.Bottom',
         'glyph("mu") {\n  Baseline.AlignToGrid();\n'
         '  Descender'),
        ("sigma1 Baseline",
         'glyph("sigma1") {\n  Contour[0].Extremes.Bottom',
         'glyph("sigma1") {\n  Baseline'),
    )
    for label, old, new in selector_variants:
        assert code.count(old) == 1, label
        rc, out, _ = run_variant(code.replace(old, new, 1),
                                 outline)
        check(f"{label} -> TH004",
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
        check(f"{doc} mentions greek example",
              "greek-letters.tsharp" in text
              and "outline-greek.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
