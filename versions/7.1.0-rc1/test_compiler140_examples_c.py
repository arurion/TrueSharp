#!/usr/bin/env python3
"""compiler140 system C: astral-plane example.

Pins the measured behaviour documented for
examples/astral-plane.tsharp (U+20000 CJK Extension B and
U+1D11E Musical Symbol G Clef, both above U+FFFF): the
example compiles warning-free and reads back with the
documented glyph order (post names u20000 / u1D11E),
bboxes, instruction lengths, hmtx, vertical metrics driven
by the clef, and no GSUB/GPOS/GDEF/COLR/CPAL table; cmap
Format 4 binds only U+0020 while Format 12 (platform 3,
encoding 10) binds all three codepoints, and OS/2
ulUnicodeRange sets only the generic Non-Plane 0 bit (57),
not the CJK Extension B (59) or Musical Symbols (88)
block bits; omitting metrics() gives advances 2050 / 1350,
and advance 1024 on the ideograph warns TH201 + TH202 but
still builds; the names u20000 / u1D11E and uni20000 /
uni1D11E compile warning-free but bind no codepoint (and
ulUnicodeRange2 drops to 0), the escape form binds with
the escape string as post name, escape source against a
literal outline key is TH071, literal plus escape is
TH050, a surrogate escape and an out-of-range escape are
TH001 while U+10FFFF binds in Format 12 only, and
Baseline on the clef (no edge in its band) is TH004; and
the examples/ file list, setup.py EXAMPLES and
MANIFEST.in examples entries agree mechanically.

Counts here are this suite only.  Not a GA/freeze/completion
declaration; beta2 maintenance mode, version unchanged.
Shaper fallback, colour presentation and rasterizer
rendering are not verified by this suite.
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
EXAMPLE = ROOT / "examples" / "astral-plane.tsharp"
OUTLINE = ROOT / "examples" / "outline-astral.json"
CJK = "\U00020000"
CLEF = "\U0001d11e"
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


def remap_outline(mapping):
    outline = json.loads(OUTLINE.read_text(encoding="utf-8"))
    outline["glyphs"] = {mapping.get(k, k): v
                         for k, v in outline["glyphs"].items()}
    return outline


def rect_outline(names):
    rect = [{"x": x, "y": y, "onCurve": True}
            for x, y in [(100, 0), (900, 0), (900, 1400),
                         (100, 1400)]]
    return {"unitsPerEm": 2048, "glyphs": {
        n: {"contours": [rect]} for n in names}}


def main():
    src = EXAMPLE.read_text(encoding="utf-8")
    outline = json.loads(OUTLINE.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "astral-plane.ttf"
        r = run_cli(EXAMPLE, OUTLINE, out)
        check("astral-plane example compiles warning-free",
              r.returncode == 0 and "warning" not in
              (r.stdout + r.stderr).lower(),
              f"rc={r.returncode}")
        font = materialise(out)
    check("glyph order with uXXXXX post names",
          font["order"] == [".notdef", "u20000", "u1D11E",
                            "space"],
          f"{font['order']}")
    subs = {(fmt, pid, eid) for fmt, pid, eid, _
            in font["cmap_subs"]}
    check("cmap subtable formats/platforms",
          subs == {(4, 3, 1), (12, 3, 10)}, f"{subs}")
    by_fmt = cmap_by_format(font)
    check("Format 4 binds only U+0020",
          by_fmt.get(4) == {0x20: "space"}, f"{by_fmt.get(4)}")
    check("Format 12 binds space + both astral codepoints",
          by_fmt.get(12) == {0x20: "space",
                             0x1D11E: "u1D11E",
                             0x20000: "u20000"},
          f"{by_fmt.get(12)}")
    check("bboxes", font["bbox"]["u20000"] == (200, 0, 1850, 1800)
          and font["bbox"]["u1D11E"] == (250, -250, 1100, 1850),
          f"{font['bbox']}")
    check("instruction lengths 20/14",
          font["instr"]["u20000"] == 20
          and font["instr"]["u1D11E"] == 14,
          f"{font['instr']}")
    check("hmtx", font["hmtx"]["u20000"] == (2048, 200)
          and font["hmtx"]["u1D11E"] == (1400, 250)
          and font["hmtx"]["space"] == (512, 0),
          f"{font['hmtx']}")
    check("head bbox", font["head_bbox"] == (100, -250, 1850, 1850),
          f"{font['head_bbox']}")
    check("hhea ascent/descent/advanceWidthMax",
          font["hhea"] == (1850, -250, 2048), f"{font['hhea']}")
    check("OS/2 typo/win/x-height/cap-height",
          font["os2"] == (1850, -250, 1850, 250, 0, 0),
          f"{font['os2']}")
    check("ulUnicodeRange: Non-Plane 0 bit only",
          font["unicode_ranges"] == (0x1, 0x02000000, 0, 0),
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

    # Omitting metrics(): completion mirrors lsb as rsb.
    no_metrics = (
        f'glyph("{CJK}") {{ Contour[0].Extremes.Left'
        f'.AlignToGrid(); Baseline.AlignToGrid();'
        f' Contour[0].Extremes.Top.AlignToGrid(); }}\n'
        f'glyph("{CLEF}") {{ Contour[0].Extremes.Left'
        f'.AlignToGrid(); Contour[0].Extremes.Bottom'
        f'.AlignToGrid(); Contour[0].Extremes.Top'
        f'.AlignToGrid(); }}\n'
        'glyph("space") {}\n')
    rc, out, font = run_variant(no_metrics, outline)
    check("no metrics: advances 2050/1350/512 warning-free",
          rc == 0 and "warning" not in out.lower()
          and font["hmtx"]["u20000"] == (2050, 200)
          and font["hmtx"]["u1D11E"] == (1350, 250)
          and font["hmtx"]["space"] == (512, 0),
          f"rc={rc}")

    # Advance too small for the ink: TH201 + TH202, builds.
    rc, out, font = run_variant(
        src.replace("advance = 2048", "advance = 1024"), outline)
    check("ideograph advance 1024 -> TH201+TH202 but builds",
          rc == 0 and "TH201" in out and "TH202" in out
          and font["hmtx"]["u20000"] == (1024, 200),
          f"rc={rc}")

    # uXXXXX / uniXXXXX declaration names bind nothing.
    for cjk_name, clef_name in (("u20000", "u1D11E"),
                                ("uni20000", "uni1D11E")):
        variant = src.replace(CJK, cjk_name).replace(CLEF, clef_name)
        rc, out, font = run_variant(
            variant, remap_outline({CJK: cjk_name,
                                    CLEF: clef_name}))
        check(f"{cjk_name}/{clef_name} names bind no codepoint",
              rc == 0 and "warning" not in out.lower()
              and cmap_by_format(font).get(12) == {0x20: "space"}
              and font["unicode_ranges"][1] == 0,
              f"rc={rc} cmap12={cmap_by_format(font).get(12) if font else None}")

    # Escape form binds; post names stay the escape strings.
    esc_src = (src.replace(CJK, r"\u{20000}")
               .replace(CLEF, r"\u{1D11E}"))
    rc, out, font = run_variant(
        esc_src, remap_outline({CJK: r"\u{20000}",
                                CLEF: r"\u{1D11E}"}))
    check("escape form binds in Format 12, post name is escape",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", r"\u{20000}",
                                r"\u{1D11E}", "space"]
          and cmap_by_format(font).get(4) == {0x20: "space"}
          and cmap_by_format(font).get(12) == {
              0x20: "space", 0x1D11E: r"\u{1D11E}",
              0x20000: r"\u{20000}"},
          f"rc={rc}")

    # Escape source against literal outline keys: TH071.
    rc, out, _ = run_variant(esc_src, outline)
    check("escape source + literal outline key -> TH071",
          rc == 1 and "TH071" in out, f"rc={rc}")

    # Literal plus escape of one codepoint: TH050.
    both = (f'glyph("{CJK}") {{ Contour[0].Extremes.Left'
            f'.AlignToGrid(); Baseline.AlignToGrid(); }}\n'
            r'glyph("\u{20000}") { Contour[0].Extremes.Left'
            r'.AlignToGrid(); Baseline.AlignToGrid(); }' + "\n")
    rc, out, _ = run_variant(
        both, rect_outline([CJK, r"\u{20000}"]))
    check("literal + escape U+20000 -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")

    # Escapes are scalar values: surrogate / out of range
    # are TH001; the maximum U+10FFFF binds Format 12 only.
    for esc in (r"\u{D83D}", r"\u{110000}"):
        rc, out, _ = run_variant(
            f'glyph("{esc}") {{ Contour[0].Extremes.Left'
            f'.AlignToGrid(); Baseline.AlignToGrid(); }}\n',
            rect_outline([esc]))
        check(f"escape {esc} -> TH001",
              rc == 1 and "TH001" in out, f"rc={rc}")
    rc, out, font = run_variant(
        r'glyph("\u{10FFFF}") { Contour[0].Extremes.Left'
        r'.AlignToGrid(); Baseline.AlignToGrid(); }' + "\n",
        rect_outline([r"\u{10FFFF}"]))
    check("escape U+10FFFF binds in Format 12 only",
          rc == 0
          and cmap_by_format(font).get(4) == {}
          and cmap_by_format(font).get(12) == {
              0x10FFFF: r"\u{10FFFF}"},
          f"rc={rc}")

    # Baseline on the clef: no edge in the band, TH004.
    rc, out, _ = run_variant(
        src.replace("Contour[0].Extremes.Bottom.AlignToGrid();",
                    "Baseline.AlignToGrid();"),
        outline)
    check("Baseline on clef -> TH004",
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
        check(f"{doc} mentions astral-plane example",
              "astral-plane.tsharp" in text
              and "outline-astral.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
