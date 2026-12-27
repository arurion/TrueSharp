#!/usr/bin/env python3
"""compiler138 system C: combining marks example.

Pins the measured behaviour documented for
examples/combining-marks.tsharp (acutecomb U+0301 /
gravecomb U+0300 at advance 0 with ink left of the origin,
distinct from the spacing acute U+00B4 of compose-acute):
the example compiles warning-free and reads back with the
documented glyph order, bboxes, hmtx (0, -700), cmap and
vertical metrics, and with no GPOS/GDEF table (no mark
attachment is generated); omitting metrics() compiles
warning-free at advance 600 (spacing, not combining) and
advance = 0 alone still reads back (0, -700); a wrong rsb
or a positive advance brings back TH201+TH202 but still
builds; ink drawn at positive x with advance 0 also
compiles warning-free; the spacing name "acute" binds
U+00B4 even at advance 0, the literal combining character
binds U+0301 as uni0301, and declaring it next to
acutecomb is TH040; Baseline / VerticalPair.Leftmost /
HorizontalBar.Middle are TH004 on the floating slanted
mark; and the examples/ file list, setup.py EXAMPLES and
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
OUTLINE = ROOT / "examples" / "outline-marks.json"
RESULTS = []

METRICS = (
    'metrics("acutecomb") { advance = 0.funits;'
    ' lsb = -700.funits; rsb = 100.funits; }\n'
    'metrics("gravecomb") { advance = 0.funits;'
    ' lsb = -700.funits; rsb = 100.funits; }\n'
    'metrics("space") { advance = 512.funits; }\n'
)
BODY = (
    'glyph("acutecomb") { Contour[0].Extremes.Left.AlignToGrid();'
    ' Contour[0].Extremes.Bottom.AlignToGrid();'
    ' Contour[0].Extremes.Top.AlignToGrid(); }\n'
    'glyph("gravecomb") { Contour[0].Extremes.Left.AlignToGrid();'
    ' Contour[0].Extremes.Bottom.AlignToGrid();'
    ' Contour[0].Extremes.Top.AlignToGrid(); }\n'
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


def run_variant(src, glyph_map=None, shift_x=0):
    """Compile a variant source; return (rc, combined output, font)."""
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        (td / "probe.tsharp").write_text(src, encoding="utf-8")
        data = json.loads(OUTLINE.read_text(encoding="utf-8"))
        if glyph_map is not None:
            data = {"unitsPerEm": 2048, "glyphs": {
                k: data["glyphs"][v]
                for k, v in glyph_map.items()}}
        if shift_x:
            for glyph in data["glyphs"].values():
                for contour in glyph["contours"]:
                    for pt in contour:
                        pt["x"] += shift_x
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
                "tables": set(f.keys()),
            }
        return r.returncode, r.stdout + r.stderr, font


def main():
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "combining-marks.ttf"
        r = run_cli(ROOT / "examples" / "combining-marks.tsharp",
                    OUTLINE, out)
        check("combining-marks example compiles warning-free",
              r.returncode == 0 and "warning" not in
              (r.stdout + r.stderr).lower(),
              f"rc={r.returncode}")
        data = out.read_bytes()
        check("output is 1064 bytes", len(data) == 1064,
              f"bytes={len(data)}")
        words = struct.unpack(">%dI" % (len(data) // 4),
                              data[:len(data) // 4 * 4])
        check("overall checksum is 0xB1B0AFBA",
              (sum(words) & 0xFFFFFFFF) == 0xB1B0AFBA)

        from fontTools.ttLib import TTFont
        f = TTFont(str(out))
        check("glyph order",
              f.getGlyphOrder() == [".notdef", "acutecomb",
                                    "gravecomb", "space"],
              str(f.getGlyphOrder()))
        want_cmap = {0x20: "space", 0x300: "gravecomb",
                     0x301: "acutecomb"}
        fmts = {st.format: dict(st.cmap)
                for st in f["cmap"].tables}
        check("cmap Format 4 and 12 bind space/gravecomb/acutecomb",
              fmts.get(4) == want_cmap
              and fmts.get(12) == want_cmap,
              str(fmts))
        check("hmtx advance 0, lsb -700 for both marks",
              {g: f["hmtx"][g] for g in f.getGlyphOrder()}
              == {".notdef": (1024, 100),
                  "acutecomb": (0, -700),
                  "gravecomb": (0, -700),
                  "space": (512, 0)})
        bbox = {}
        instr = {}
        for g in ("acutecomb", "gravecomb"):
            gl = f["glyf"][g]
            bbox[g] = (gl.xMin, gl.yMin, gl.xMax, gl.yMax)
            instr[g] = len(gl.program.bytecode)
        check("bboxes (ink left of origin, above baseline)",
              bbox == {"acutecomb": (-700, 1250, -100, 1550),
                       "gravecomb": (-700, 1250, -100, 1550)},
              str(bbox))
        check("instruction lengths 14/14",
              instr == {"acutecomb": 14, "gravecomb": 14},
              str(instr))
        head = f["head"]
        check("head bbox (negative xMin from the marks)",
              (head.xMin, head.yMin, head.xMax, head.yMax)
              == (-700, 0, 924, 1550))
        check("hhea ascent/descent 1550/0",
              (f["hhea"].ascent, f["hhea"].descent) == (1550, 0))
        os2 = f["OS/2"]
        check("OS/2 typo/win metrics, sxHeight/sCapHeight 0",
              (os2.sTypoAscender, os2.sTypoDescender,
               os2.usWinAscent, os2.usWinDescent,
               os2.sxHeight, os2.sCapHeight)
              == (1550, 0, 1550, 0, 0, 0))
        check("no GPOS/GDEF table (no mark attachment generated)",
              "GPOS" not in f and "GDEF" not in f,
              str(sorted(f.keys())))

    # Combining is not enforced: omitting metrics() is spacing
    # (advance 600, warning-free); advance = 0 alone suffices.
    rc, out, font = run_variant(BODY)
    check("no metrics(): advances 600/600, warning-free",
          rc == 0 and "warning" not in out.lower()
          and font is not None
          and font["hmtx"]["acutecomb"] == (600, -700)
          and font["hmtx"]["gravecomb"] == (600, -700),
          f"rc={rc}")
    rc, out, font = run_variant(
        'metrics("acutecomb") { advance = 0.funits; }\n'
        'metrics("gravecomb") { advance = 0.funits; }\n'
        'metrics("space") { advance = 512.funits; }\n' + BODY)
    check("advance = 0 alone: hmtx (0, -700), warning-free",
          rc == 0 and "warning" not in out.lower()
          and font is not None
          and font["hmtx"]["acutecomb"] == (0, -700),
          f"rc={rc}")
    # The TH201 exception is narrow: wrong rsb or positive
    # advance warns TH201+TH202 but still builds.
    rc, out, font = run_variant(
        METRICS.replace("rsb = 100", "rsb = 300") + BODY)
    check("rsb 300 compiles with TH201+TH202",
          rc == 0 and "TH201" in out and "TH202" in out
          and font is not None
          and font["hmtx"]["acutecomb"] == (0, -700),
          f"rc={rc}")
    rc, out, font = run_variant(
        METRICS.replace("advance = 0", "advance = 512") + BODY)
    check("advance 512 compiles with TH201+TH202",
          rc == 0 and "TH201" in out and "TH202" in out
          and font is not None
          and font["hmtx"]["acutecomb"] == (512, -700),
          f"rc={rc}")
    # Ink side is not checked either: positive-x ink at
    # advance 0 (lsb 100, rsb -700) is warning-free.
    rc, out, font = run_variant(
        'metrics("acutecomb") { advance = 0.funits;'
        ' lsb = 100.funits; rsb = -700.funits; }\n'
        'metrics("space") { advance = 512.funits; }\n'
        'glyph("acutecomb") { Contour[0].Extremes.Left.AlignToGrid();'
        ' Contour[0].Extremes.Bottom.AlignToGrid(); }\n'
        'glyph("space") {}\n',
        {"acutecomb": "acutecomb", "space": "space"},
        shift_x=800)
    check("positive-x ink at advance 0 compiles warning-free",
          rc == 0 and "warning" not in out.lower()
          and font is not None
          and font["hmtx"]["acutecomb"] == (0, 100),
          f"rc={rc}")

    # The name decides the codepoint: spacing "acute" binds
    # U+00B4 even at advance 0; the literal combining
    # character binds U+0301 as uni0301; both names together
    # duplicate the mapping (TH040).
    rc, _out, font = run_variant(
        'metrics("acute") { advance = 0.funits; }\n'
        'metrics("space") { advance = 512.funits; }\n'
        'glyph("acute") { Contour[0].Extremes.Left.AlignToGrid();'
        ' Contour[0].Extremes.Bottom.AlignToGrid(); }\n'
        'glyph("space") {}\n',
        {"acute": "acutecomb", "space": "space"})
    check('"acute" at advance 0 binds spacing U+00B4',
          rc == 0 and font is not None
          and font["cmap"] == {0x20: "space", 0xB4: "acute"},
          f"rc={rc} cmap={font and font['cmap']}")
    rc, _out, font = run_variant(
        'metrics("́") { advance = 0.funits; }\n'
        'metrics("space") { advance = 512.funits; }\n'
        'glyph("́") { Contour[0].Extremes.Left.AlignToGrid();'
        ' Contour[0].Extremes.Bottom.AlignToGrid(); }\n'
        'glyph("space") {}\n',
        {"́": "acutecomb", "space": "space"})
    check("literal combining character binds U+0301 as uni0301",
          rc == 0 and font is not None
          and font["cmap"] == {0x20: "space", 0x301: "uni0301"},
          f"rc={rc} cmap={font and font['cmap']}")
    rc, out, _ = run_variant(
        METRICS + BODY
        + 'glyph("́") { Contour[0].Extremes.Left.AlignToGrid();'
          ' Contour[0].Extremes.Bottom.AlignToGrid(); }\n',
        {"acutecomb": "acutecomb", "gravecomb": "gravecomb",
         "́": "acutecomb", "space": "space"})
    check("acutecomb + literal combining character -> TH040",
          rc == 1 and "TH040" in out, f"rc={rc}")

    # Anchor shapes: the floating slanted mark has no
    # Baseline, vertical stem pair or horizontal bar.
    for label, old, new in (
            ("Baseline", "Contour[0].Extremes.Bottom.AlignToGrid();",
             "Baseline.AlignToGrid();"),
            ("VerticalPair.Leftmost",
             "Contour[0].Extremes.Left.AlignToGrid();",
             "VerticalPair.Leftmost.AlignToGrid();"),
            ("HorizontalBar.Middle",
             "Contour[0].Extremes.Bottom.AlignToGrid();",
             "HorizontalBar.Middle.AlignToGrid();")):
        rc, out, _ = run_variant(
            METRICS + BODY.replace(old, new, 1))
        check(f"acutecomb {label} -> TH004",
              rc == 1 and "TH004" in out, f"rc={rc}")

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
        check(f"{doc} mentions combining-marks example",
              "combining-marks.tsharp" in text
              and "outline-marks.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
