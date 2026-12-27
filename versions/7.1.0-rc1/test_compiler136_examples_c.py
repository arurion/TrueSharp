#!/usr/bin/env python3
"""compiler136 system C: tabular digits example.

Pins the measured behaviour documented for
examples/tabular-digits.tsharp (one/seven at one advance):
the example compiles warning-free and reads back with the
documented glyph order, bboxes, hmtx, cmap and vertical
metrics; the documented failure shapes (VerticalPair /
HorizontalBar / Diagonal on the diagonal digit -> TH004,
one + "1" -> TH040) fire as written; omitting metrics()
breaks the tabular advance (1000/1200) and unequal declared
advances compile warning-free; literal names bind the same
codepoints; and the examples/ file list, setup.py EXAMPLES
and MANIFEST.in examples entries agree mechanically.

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
OUTLINE = ROOT / "examples" / "outline-digits.json"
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
        out = Path(td) / "tabular-digits.ttf"
        r = run_cli(ROOT / "examples" / "tabular-digits.tsharp",
                    OUTLINE, out)
        check("tabular-digits example compiles warning-free",
              r.returncode == 0 and "warning" not in
              (r.stdout + r.stderr).lower(),
              f"rc={r.returncode}")
        data = out.read_bytes()
        check("output is 1108 bytes", len(data) == 1108,
              f"bytes={len(data)}")
        words = struct.unpack(">%dI" % (len(data) // 4),
                              data[:len(data) // 4 * 4])
        check("overall checksum is 0xB1B0AFBA",
              (sum(words) & 0xFFFFFFFF) == 0xB1B0AFBA)

        from fontTools.ttLib import TTFont
        f = TTFont(str(out))
        check("glyph order",
              f.getGlyphOrder() == [".notdef", "one", "seven",
                                    "space"],
              str(f.getGlyphOrder()))
        want_cmap = {0x20: "space", 0x31: "one", 0x37: "seven"}
        fmts = {st.format: dict(st.cmap)
                for st in f["cmap"].tables}
        check("cmap Format 4 and 12 bind space/one/seven",
              fmts.get(4) == want_cmap and fmts.get(12) == want_cmap,
              str(fmts))
        check("hmtx tabular advance 1200 for both digits",
              {g: f["hmtx"][g] for g in f.getGlyphOrder()} == {
                  ".notdef": (1024, 100), "one": (1200, 100),
                  "seven": (1200, 100), "space": (512, 0)})
        bbox = {}
        instr = {}
        for g in ("one", "seven"):
            gl = f["glyf"][g]
            bbox[g] = (gl.xMin, gl.yMin, gl.xMax, gl.yMax)
            instr[g] = len(gl.program.bytecode)
        check("bboxes (ink widths differ, height 0..1400)",
              bbox == {"one": (100, 0, 900, 1400),
                       "seven": (100, 0, 1100, 1400)}, str(bbox))
        check("instruction lengths 41/26",
              instr == {"one": 41, "seven": 26}, str(instr))
        head = f["head"]
        check("head bbox",
              (head.xMin, head.yMin, head.xMax, head.yMax)
              == (100, 0, 1100, 1400))
        check("hhea ascent/descent 1400/0",
              (f["hhea"].ascent, f["hhea"].descent) == (1400, 0))
        os2 = f["OS/2"]
        check("OS/2 typo/win metrics, sxHeight/sCapHeight 0",
              (os2.sTypoAscender, os2.sTypoDescender,
               os2.usWinAscent, os2.usWinDescent,
               os2.sxHeight, os2.sCapHeight)
              == (1400, 0, 1400, 0, 0, 0))

    # Documented failure shapes: no selector names the diagonal
    # or the cut top bar of "seven", nor the foot of "one".
    rc, out, _ = run_variant(
        'glyph("seven") { VerticalPair.Leftmost.AlignToGrid();'
        ' Baseline.AlignToGrid(); }\nglyph("space") {}\n',
        {"seven": "seven", "space": "space"})
    check("seven VerticalPair.Leftmost -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, _ = run_variant(
        'glyph("seven") { Contour[0].Extremes.Left.AlignToGrid();'
        ' HorizontalBar.Middle.AlignToGrid(); }'
        '\nglyph("space") {}\n',
        {"seven": "seven", "space": "space"})
    check("seven HorizontalBar.Middle -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, _ = run_variant(
        'glyph("one") { VerticalPair.Leftmost.AlignToGrid();'
        ' HorizontalBar.Middle.AlignToGrid(); }'
        '\nglyph("space") {}\n',
        {"one": "one", "space": "space"})
    check("one HorizontalBar.Middle -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, _ = run_variant(
        'glyph("seven") { Contour[0].Extremes.Left.AlignToGrid();'
        ' Diagonal.AlignToGrid(); }\nglyph("space") {}\n',
        {"seven": "seven", "space": "space"})
    check("Diagonal selector -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, _ = run_variant(
        'glyph("one") { VerticalPair.Leftmost.AlignToGrid();'
        ' Baseline.AlignToGrid(); }\n'
        'glyph("1") { VerticalPair.Leftmost.AlignToGrid();'
        ' Baseline.AlignToGrid(); }\nglyph("space") {}\n',
        {"one": "one", "1": "one", "space": "space"})
    check('one + "1" -> TH040', rc == 1 and "TH040" in out,
          f"rc={rc}")

    # Tabular advance is not enforced: omitting metrics() gives
    # 1000/1200, and unequal declared advances pass silently.
    rc, _out, font = run_variant(
        'glyph("one") { VerticalPair.Leftmost.AlignToGrid();'
        ' Baseline.AlignToGrid(); CapHeight.AlignToGrid(); }\n'
        'glyph("seven") { Contour[0].Extremes.Left.AlignToGrid();'
        ' Baseline.AlignToGrid(); CapHeight.AlignToGrid(); }\n'
        'glyph("space") {}\n')
    check("no metrics(): advances one 1000 / seven 1200",
          rc == 0 and font is not None
          and font["hmtx"]["one"][0] == 1000
          and font["hmtx"]["seven"][0] == 1200,
          f"rc={rc}")
    rc, out, font = run_variant(
        'metrics("one") { advance = 1200.funits;'
        ' lsb = 100.funits; rsb = 300.funits; }\n'
        'metrics("seven") { advance = 1300.funits;'
        ' lsb = 100.funits; rsb = 200.funits; }\n'
        'glyph("one") { VerticalPair.Leftmost.AlignToGrid();'
        ' Baseline.AlignToGrid(); }\n'
        'glyph("seven") { Contour[0].Extremes.Left.AlignToGrid();'
        ' Baseline.AlignToGrid(); }\n'
        'glyph("space") {}\n')
    check("unequal advances 1200/1300 compile warning-free",
          rc == 0 and "warning" not in out.lower()
          and font is not None
          and font["hmtx"]["one"][0] == 1200
          and font["hmtx"]["seven"][0] == 1300,
          f"rc={rc}")

    # Literal names bind the same codepoints.
    rc, _out, font = run_variant(
        'glyph("1") { VerticalPair.Leftmost.AlignToGrid();'
        ' Baseline.AlignToGrid(); }\n'
        'glyph("7") { Contour[0].Extremes.Left.AlignToGrid();'
        ' Baseline.AlignToGrid(); }\n'
        'glyph("space") {}\n',
        {"1": "one", "7": "seven", "space": "space"})
    check('literal "1"/"7" bind U+0031/U+0037',
          rc == 0 and font is not None
          and font["cmap"].get(0x31) == "1"
          and font["cmap"].get(0x37) == "7",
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
        check(f"{doc} mentions tabular-digits example",
              "tabular-digits.tsharp" in text
              and "outline-digits.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())