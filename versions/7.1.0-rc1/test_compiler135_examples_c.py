#!/usr/bin/env python3
"""compiler135 system C: punctuation example.

Pins the measured behaviour documented for
examples/punctuation.tsharp (period/comma/hyphen): the example
compiles warning-free and reads back with the documented
glyph order, bboxes, hmtx, cmap and vertical metrics; the
documented failure shapes (Baseline on comma/hyphen -> TH004,
HorizontalBar.Top -> TH014, period + "." -> TH040) fire as
written; omitting metrics() gives the documented completion
advances; and the examples/ file list, setup.py EXAMPLES and
MANIFEST.in examples entries agree mechanically.

Counts here are this suite only.  Not a GA/freeze/completion
declaration; beta2 maintenance mode, version unchanged.
"""
from __future__ import annotations

import ast
import json
import re
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
OUTLINE = ROOT / "examples" / "outline-punctuation.json"
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run_cli(src_path, outline_path, out_path):
    return subprocess.run(
        CLI + ["--no-config", str(src_path),
               "--outline-json", str(outline_path),
               "-o", str(out_path)],
        capture_output=True, text=True, cwd=ROOT)


def run_variant(src, glyph_map=None):
    """Compile a variant source; return (rc, combined output, font)."""
    outline = json.loads(OUTLINE.read_text(encoding="utf-8"))
    if glyph_map is not None:
        outline = {"unitsPerEm": 2048, "glyphs": {
            k: outline["glyphs"][v] for k, v in glyph_map.items()}}
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        (td / "probe.tsharp").write_text(src, encoding="utf-8")
        (td / "probe.json").write_text(json.dumps(outline),
                                       encoding="utf-8")
        r = run_cli(td / "probe.tsharp", td / "probe.json",
                    td / "out.ttf")
        font = None
        if r.returncode == 0:
            from fontTools.ttLib import TTFont
            font = TTFont(str(td / "out.ttf"))
            # Materialise what the checks need before td vanishes.
            font = {
                "order": font.getGlyphOrder(),
                "cmap": dict(font.getBestCmap()),
                "hmtx": {g: font["hmtx"][g]
                         for g in font.getGlyphOrder()},
            }
        return r.returncode, r.stdout + r.stderr, font


def main():
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "punctuation.ttf"
        r = run_cli(ROOT / "examples" / "punctuation.tsharp",
                    OUTLINE, out)
        check("punctuation example compiles warning-free",
              r.returncode == 0 and "warning" not in
              (r.stdout + r.stderr).lower(),
              f"rc={r.returncode}")
        data = out.read_bytes()
        check("output is 1104 bytes", len(data) == 1104,
              f"bytes={len(data)}")
        words = struct.unpack(">%dI" % (len(data) // 4),
                              data[:len(data) // 4 * 4])
        check("overall checksum is 0xB1B0AFBA",
              (sum(words) & 0xFFFFFFFF) == 0xB1B0AFBA)

        from fontTools.ttLib import TTFont
        f = TTFont(str(out))
        check("glyph order",
              f.getGlyphOrder() == [".notdef", "period", "comma",
                                    "hyphen", "space"],
              str(f.getGlyphOrder()))
        want_cmap = {0x20: "space", 0x2C: "comma",
                     0x2D: "hyphen", 0x2E: "period"}
        fmts = {st.format: dict(st.cmap)
                for st in f["cmap"].tables}
        check("cmap Format 4 and 12 bind space/comma/hyphen/period",
              fmts.get(4) == want_cmap and fmts.get(12) == want_cmap,
              str(fmts))
        check("hmtx",
              {g: f["hmtx"][g] for g in f.getGlyphOrder()} == {
                  ".notdef": (1024, 100), "period": (600, 150),
                  "comma": (600, 100), "hyphen": (800, 100),
                  "space": (512, 0)})
        bbox = {}
        instr = {}
        for g in ("period", "comma", "hyphen"):
            gl = f["glyf"][g]
            bbox[g] = (gl.xMin, gl.yMin, gl.xMax, gl.yMax)
            instr[g] = len(gl.program.bytecode)
        check("bboxes",
              bbox == {"period": (150, 0, 450, 300),
                       "comma": (100, -300, 450, 300),
                       "hyphen": (100, 600, 700, 800)}, str(bbox))
        check("instruction lengths 16/14/25",
              instr == {"period": 16, "comma": 14, "hyphen": 25},
              str(instr))
        head = f["head"]
        check("head bbox (ascent/xMax from .notdef)",
              (head.xMin, head.yMin, head.xMax, head.yMax)
              == (100, -300, 924, 1400))
        check("hhea ascent/descent 1400/-300",
              (f["hhea"].ascent, f["hhea"].descent) == (1400, -300))
        os2 = f["OS/2"]
        check("OS/2 typo/win metrics, sxHeight/sCapHeight 0",
              (os2.sTypoAscender, os2.sTypoDescender,
               os2.usWinAscent, os2.usWinDescent,
               os2.sxHeight, os2.sCapHeight)
              == (1400, -300, 1400, 300, 0, 0))

    # Documented failure shapes.
    rc, out, _ = run_variant(
        'glyph("comma") { Contour[0].Extremes.Left.AlignToGrid();'
        ' Baseline.AlignToGrid(); }\nglyph("space") {}\n',
        {"comma": "comma", "space": "space"})
    check("comma Baseline -> TH004", rc == 1 and "TH004" in out,
          f"rc={rc}")
    rc, out, _ = run_variant(
        'glyph("hyphen") { Contour[0].Extremes.Left.AlignToGrid();'
        ' Baseline.AlignToGrid(); }\nglyph("space") {}\n',
        {"hyphen": "hyphen", "space": "space"})
    check("hyphen Baseline -> TH004", rc == 1 and "TH004" in out,
          f"rc={rc}")
    rc, out, _ = run_variant(
        'glyph("hyphen") { Contour[0].Extremes.Left.AlignToGrid();'
        ' HorizontalBar.Top.AlignToGrid(); }\nglyph("space") {}\n',
        {"hyphen": "hyphen", "space": "space"})
    check("HorizontalBar.Top -> TH014",
          rc == 1 and "TH014" in out, f"rc={rc}")
    rc, out, _ = run_variant(
        'glyph("period") { Contour[0].Extremes.Left.AlignToGrid();'
        ' Baseline.AlignToGrid(); }\n'
        'glyph(".") { Contour[0].Extremes.Left.AlignToGrid();'
        ' Baseline.AlignToGrid(); }\nglyph("space") {}\n',
        {"period": "period", ".": "period", "space": "space"})
    check('period + "." -> TH040', rc == 1 and "TH040" in out,
          f"rc={rc}")

    # metrics() omitted: rsb mirrors lsb (comma advance 550).
    rc, _out, font = run_variant(
        'glyph("period") { Contour[0].Extremes.Left.AlignToGrid();'
        ' Baseline.AlignToGrid(); }\n'
        'glyph("comma") { Contour[0].Extremes.Left.AlignToGrid();'
        ' Contour[0].Extremes.Bottom.AlignToGrid();'
        ' Contour[0].Extremes.Top.AlignToGrid(); }\n'
        'glyph("hyphen") { Contour[0].Extremes.Left.AlignToGrid();'
        ' HorizontalBar.Middle.AlignToGrid(); }\n'
        'glyph("space") {}\n')
    check("no metrics(): advances period 600 / comma 550 / "
          "hyphen 800",
          rc == 0 and font is not None
          and font["hmtx"]["period"][0] == 600
          and font["hmtx"]["comma"][0] == 550
          and font["hmtx"]["hyphen"][0] == 800,
          f"rc={rc}")

    # Mechanical list agreement: examples/ == setup.py EXAMPLES
    # (+ README.md, sdist-only) == MANIFEST.in examples entries.
    on_disk = {p.name for p in (ROOT / "examples").iterdir()
               if p.is_file()}
    tree = ast.parse((ROOT / "setup.py").read_text(encoding="utf-8"))
    examples_list = None
    for node in tree.body:
        if (isinstance(node, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == "EXAMPLES"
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
        check(f"{doc} mentions punctuation example",
              "punctuation.tsharp" in text
              and "outline-punctuation.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
