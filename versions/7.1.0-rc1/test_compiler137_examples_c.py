#!/usr/bin/env python3
"""compiler137 system C: fullwidth kana example.

Pins the measured behaviour documented for
examples/fullwidth-kana.tsharp (あ U+3042 / ー U+30FC at
advance == unitsPerEm): the example compiles warning-free
and reads back with the documented glyph order (post names
uni3042/uni30FC), bboxes, hmtx, cmap and vertical metrics;
omitting metrics() overshoots the em (advance 2050) and a
half-em advance compiles with warning TH201; declaring the
uniXXXX names keeps the post names but drops the cmap
bindings; the escape form binds without outline input but
matches an outline-JSON item only under the same escape key
(literal key TH071) and then keeps the literal string as its
post name, and duplicates the literal form (TH050); the floating bar rejects Baseline
(TH004), a second contour without its own anchors is TH002,
and CapHeight compiles in place of Extremes.Top; and the
examples/ file list, setup.py EXAMPLES and MANIFEST.in
examples entries agree mechanically.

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
OUTLINE = ROOT / "examples" / "outline-kana.json"
RESULTS = []

BODY = (
    'glyph("あ") { Contour[0].Extremes.Left.AlignToGrid();'
    ' Baseline.AlignToGrid();'
    ' Contour[0].Extremes.Top.AlignToGrid();'
    ' Contour[1].Extremes.Left.AlignToGrid();'
    ' Contour[1].Extremes.Bottom.AlignToGrid(); }\n'
    'glyph("ー") { Contour[0].Extremes.Left.AlignToGrid();'
    ' HorizontalBar.Middle.AlignToGrid(); }\n'
    'glyph("space") {}\n'
)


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


def run_variant(src, glyph_map=None, outline=True):
    """Compile a variant source; return (rc, combined output, font)."""
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        (td / "probe.tsharp").write_text(src, encoding="utf-8")
        outline_path = None
        if outline:
            data = json.loads(OUTLINE.read_text(encoding="utf-8"))
            if glyph_map is not None:
                data = {"unitsPerEm": 2048, "glyphs": {
                    k: data["glyphs"][v]
                    for k, v in glyph_map.items()}}
            outline_path = td / "probe.json"
            outline_path.write_text(
                json.dumps(data, ensure_ascii=False),
                encoding="utf-8")
        r = run_cli(td / "probe.tsharp", outline_path,
                    td / "out.ttf")
        font = None
        if r.returncode == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(td / "out.ttf"))
            # Materialise what the checks need before td vanishes.
            font = {
                "order": f.getGlyphOrder(),
                "cmap": dict(f.getBestCmap()),
                "hmtx": {g: f["hmtx"][g]
                         for g in f.getGlyphOrder()},
            }
        return r.returncode, r.stdout + r.stderr, font


def main():
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "fullwidth-kana.ttf"
        r = run_cli(ROOT / "examples" / "fullwidth-kana.tsharp",
                    OUTLINE, out)
        check("fullwidth-kana example compiles warning-free",
              r.returncode == 0 and "warning" not in
              (r.stdout + r.stderr).lower(),
              f"rc={r.returncode}")
        data = out.read_bytes()
        check("output is 1124 bytes", len(data) == 1124,
              f"bytes={len(data)}")
        words = struct.unpack(">%dI" % (len(data) // 4),
                              data[:len(data) // 4 * 4])
        check("overall checksum is 0xB1B0AFBA",
              (sum(words) & 0xFFFFFFFF) == 0xB1B0AFBA)

        from fontTools.ttLib import TTFont
        f = TTFont(str(out))
        check("glyph order (post names uni3042/uni30FC)",
              f.getGlyphOrder() == [".notdef", "uni3042",
                                    "uni30FC", "space"],
              str(f.getGlyphOrder()))
        want_cmap = {0x20: "space", 0x3042: "uni3042",
                     0x30FC: "uni30FC"}
        fmts = {st.format: dict(st.cmap)
                for st in f["cmap"].tables}
        check("cmap Format 4 and 12 bind space/あ/ー",
              fmts.get(4) == want_cmap
              and fmts.get(12) == want_cmap,
              str(fmts))
        check("hmtx advance == unitsPerEm 2048 for both kana",
              f["head"].unitsPerEm == 2048
              and {g: f["hmtx"][g] for g in f.getGlyphOrder()}
              == {".notdef": (1024, 100),
                  "uni3042": (2048, 200),
                  "uni30FC": (2048, 200),
                  "space": (512, 0)})
        bbox = {}
        instr = {}
        for g in ("uni3042", "uni30FC"):
            gl = f["glyf"][g]
            bbox[g] = (gl.xMin, gl.yMin, gl.xMax, gl.yMax)
            instr[g] = len(gl.program.bytecode)
        check("bboxes (ink inside the em box)",
              bbox == {"uni3042": (200, 0, 1850, 1800),
                       "uni30FC": (200, 950, 1850, 1150)},
              str(bbox))
        check("instruction lengths 28/25",
              instr == {"uni3042": 28, "uni30FC": 25},
              str(instr))
        head = f["head"]
        check("head bbox",
              (head.xMin, head.yMin, head.xMax, head.yMax)
              == (100, 0, 1850, 1800))
        check("hhea ascent/descent 1800/0",
              (f["hhea"].ascent, f["hhea"].descent) == (1800, 0))
        os2 = f["OS/2"]
        check("OS/2 typo/win metrics, sxHeight/sCapHeight 0",
              (os2.sTypoAscender, os2.sTypoDescender,
               os2.usWinAscent, os2.usWinDescent,
               os2.sxHeight, os2.sCapHeight)
              == (1800, 0, 1800, 0, 0, 0))

    # Fullwidth is not enforced: omitting metrics() overshoots
    # the em (2050), a half-em advance warns TH201 but builds.
    rc, _out, font = run_variant(BODY)
    check("no metrics(): advances 2050/2050 (past the em)",
          rc == 0 and font is not None
          and font["hmtx"]["uni3042"][0] == 2050
          and font["hmtx"]["uni30FC"][0] == 2050,
          f"rc={rc}")
    rc, out, font = run_variant(
        'metrics("あ") { advance = 1024.funits; }\n'
        'metrics("ー") { advance = 1024.funits; }\n' + BODY)
    check("advance 1024 compiles with warning TH201",
          rc == 0 and "TH201" in out and font is not None
          and font["hmtx"]["uni3042"][0] == 1024,
          f"rc={rc}")

    # uniXXXX declaration names: same post names, no cmap.
    rc, _out, font = run_variant(
        BODY.replace("あ", "uni3042").replace("ー", "uni30FC"),
        {"uni3042": "あ", "uni30FC": "ー", "space": "space"})
    check("uni3042/uni30FC names bind no codepoint",
          rc == 0 and font is not None
          and font["order"] == [".notdef", "uni3042",
                                "uni30FC", "space"]
          and font["cmap"] == {0x20: "space"},
          f"rc={rc} cmap={font and font['cmap']}")

    # Escape form: binds without outline input; with outline
    # input it matches only the same escape key (literal key
    # TH071) and keeps the literal string as post name; and it
    # duplicates the literal declaration (TH050).
    esc = ('glyph("\\u{3042}") {'
           ' VerticalPair.Leftmost.AlignToGrid();'
           ' Baseline.AlignToGrid(); }\n')
    rc, _out, font = run_variant(esc, outline=False)
    check('escape "\\u{3042}" binds U+3042 without outline',
          rc == 0 and font is not None
          and 0x3042 in font["cmap"], f"rc={rc}")
    rc, out, _ = run_variant(
        BODY.replace('glyph("あ")', 'glyph("\\u{3042}")'))
    check("escape name + literal outline key -> TH071",
          rc == 1 and "TH071" in out, f"rc={rc}")
    rc, _out, font = run_variant(
        BODY.replace('glyph("あ")', 'glyph("\\u{3042}")'),
        {"\\u{3042}": "あ", "ー": "ー", "space": "space"})
    check("escape name + escape key: post name stays literal",
          rc == 0 and font is not None
          and font["cmap"].get(0x3042) == "\\u{3042}",
          f"rc={rc} cmap={font and font['cmap']}")
    rc, out, _ = run_variant(
        'glyph("あ") { VerticalPair.Leftmost.AlignToGrid();'
        ' Baseline.AlignToGrid(); }\n' + esc, outline=False)
    check("literal + escape declaration -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")

    # Anchor shapes: floating bar rejects Baseline; the second
    # contour needs its own anchors; CapHeight compiles in
    # place of Extremes.Top (documented, not recommended).
    rc, out, _ = run_variant(BODY.replace(
        "HorizontalBar.Middle.AlignToGrid();",
        "Baseline.AlignToGrid();"))
    check("ー Baseline -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, _ = run_variant(BODY.replace(
        " Contour[1].Extremes.Left.AlignToGrid();"
        " Contour[1].Extremes.Bottom.AlignToGrid();", ""))
    check("あ second contour unanchored -> TH002",
          rc == 1 and "TH002" in out, f"rc={rc}")
    rc, _out, font = run_variant(BODY.replace(
        "Contour[0].Extremes.Top.AlignToGrid();",
        "CapHeight.AlignToGrid();"))
    check("あ CapHeight in place of Extremes.Top compiles",
          rc == 0 and font is not None, f"rc={rc}")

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
        check(f"{doc} mentions fullwidth-kana example",
              "fullwidth-kana.tsharp" in text
              and "outline-kana.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
