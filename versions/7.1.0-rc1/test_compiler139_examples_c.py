#!/usr/bin/env python3
"""compiler139 system C: whitespace example.

Pins the measured behaviour documented for
examples/whitespace.tsharp (space / NBSP U+00A0 / en U+2002 /
em U+2003 / figure U+2007 / punctuation U+2008 / thin U+2009 /
zero width space U+200B, all blank with explicit advances):
the example compiles warning-free and reads back with the
documented glyph order, 0 contours and empty glyf records,
cmap (Format 4 and 12), hmtx advances with lsb 0, vertical
metrics from the automatic .notdef, and no prep/fpgm/GPOS/
GDEF table; omitting metrics() keeps only space/NBSP at 512
and ZWSP at 0 while en/figure/punctuation/thin default to
2048; the conventional advances are not enforced (em space
at 512 or 4096 compiles warning-free); the names nbspace /
emspace / uni00A0 compile but bind no codepoint, nbspace
next to the escape form coexists with only the escape
binding, literal whitespace characters bind (post names
uni2003 and the literal NBSP), and literal plus escape of
one codepoint is TH050; a blank glyph takes no constraint
(TH004) and no compute (TH069), no outline input is TH002,
a missing outline item is TH071, and lsb/rsb on a blank
glyph warns TH202 but still builds; and the examples/ file
list, setup.py EXAMPLES and MANIFEST.in examples entries
agree mechanically.

Counts here are this suite only.  Not a GA/freeze/completion
declaration; beta2 maintenance mode, version unchanged.
Line breaking, justification, shaping and rasterizer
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
OUTLINE = ROOT / "examples" / "outline-whitespace.json"
RESULTS = []

SPEC = [
    ("space", 0x0020, 512),
    (r"\u{00A0}", 0x00A0, 512),
    (r"\u{2002}", 0x2002, 1024),
    (r"\u{2003}", 0x2003, 2048),
    (r"\u{2007}", 0x2007, 1200),
    (r"\u{2008}", 0x2008, 600),
    (r"\u{2009}", 0x2009, 410),
    (r"\u{200B}", 0x200B, 0),
]
NAMES = [n for n, _, _ in SPEC]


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
        "cmap": dict(f.getBestCmap()),
        "cmap_subs": [(t.format, dict(t.cmap))
                      for t in f["cmap"].tables],
        "hmtx": {g: f["hmtx"][g] for g in f.getGlyphOrder()},
        "contours": {g: f["glyf"][g].numberOfContours
                     for g in f.getGlyphOrder()},
        "loca": list(f["loca"].locations),
        "head_bbox": (f["head"].xMin, f["head"].yMin,
                      f["head"].xMax, f["head"].yMax),
        "hhea": (f["hhea"].ascent, f["hhea"].descent,
                 f["hhea"].advanceWidthMax),
        "os2": (f["OS/2"].sTypoAscender, f["OS/2"].sTypoDescender,
                f["OS/2"].usWinAscent, f["OS/2"].usWinDescent,
                f["OS/2"].sxHeight, f["OS/2"].sCapHeight),
        "tables": set(f.keys()),
        "bytes": len(data),
        "checksum": checksum,
    }


def run_variant(src, glyph_names="__all__"):
    """Compile a variant; glyph_names None means no outline."""
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        (td / "probe.tsharp").write_text(src, encoding="utf-8")
        outline_path = None
        if glyph_names is not None:
            if glyph_names == "__all__":
                glyph_names = NAMES
            outline_path = td / "probe.json"
            outline_path.write_text(json.dumps(
                {"unitsPerEm": 2048, "glyphs": {
                    n: {"contours": []} for n in glyph_names}},
                ensure_ascii=False), encoding="utf-8")
        r = run_cli(td / "probe.tsharp", outline_path,
                    td / "out.ttf")
        font = (materialise(td / "out.ttf")
                if r.returncode == 0 else None)
        return r.returncode, r.stdout + r.stderr, font


def metrics_src(pairs):
    return "".join(
        f'metrics("{n}") {{ advance = {a}.funits; }}\n'
        for n, a in pairs)


def glyph_src(names):
    return "".join(f'glyph("{n}") {{}}\n' for n in names)


def main():
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "whitespace.ttf"
        r = run_cli(ROOT / "examples" / "whitespace.tsharp",
                    OUTLINE, out)
        check("whitespace example compiles warning-free",
              r.returncode == 0 and "warning" not in
              (r.stdout + r.stderr).lower(),
              f"rc={r.returncode}")
        font = materialise(out)
    check("glyph order", font["order"] == [".notdef"] + NAMES,
          f"{font['order']}")
    check("all whitespace glyphs have 0 contours",
          all(font["contours"][n] == 0 for n in NAMES)
          and font["contours"][".notdef"] == 2)
    check("whitespace glyf records are empty (loca equal)",
          len(set(font["loca"][1:])) == 1
          and font["loca"][0] == 0,
          f"loca={font['loca']}")
    expected_cmap = {cp: n for n, cp, _ in SPEC}
    check("cmap binds the eight codepoints",
          font["cmap"] == expected_cmap, f"{font['cmap']}")
    check("cmap Format 4 and 12 agree",
          sorted(fmt for fmt, _ in font["cmap_subs"]) == [4, 12]
          and all(c == expected_cmap
                  for _, c in font["cmap_subs"]))
    check("hmtx advances with lsb 0",
          all(font["hmtx"][n] == (a, 0) for n, _, a in SPEC),
          f"{font['hmtx']}")
    check("head bbox from automatic .notdef",
          font["head_bbox"] == (100, 0, 924, 1400),
          f"{font['head_bbox']}")
    check("hhea ascent/descent/advanceWidthMax",
          font["hhea"] == (1400, 0, 2048), f"{font['hhea']}")
    check("OS/2 typo/win/x-height/cap-height",
          font["os2"] == (1400, 0, 1400, 0, 0, 0),
          f"{font['os2']}")
    check("no prep/fpgm/GPOS/GDEF table",
          not ({"prep", "fpgm", "GPOS", "GDEF"}
               & font["tables"]),
          f"{sorted(font['tables'])}")
    check("overall checksum 0xB1B0AFBA",
          font["checksum"] == 0xB1B0AFBA,
          f"{font['checksum']:#010x} bytes={font['bytes']}")

    # Omitting metrics(): only space/NBSP (512) and ZWSP (0)
    # keep their values; the rest default to 2048.
    rc, out, font = run_variant(glyph_src(NAMES))
    defaults = {"space": 512, r"\u{00A0}": 512, r"\u{2002}": 2048,
                r"\u{2003}": 2048, r"\u{2007}": 2048,
                r"\u{2008}": 2048, r"\u{2009}": 2048,
                r"\u{200B}": 0}
    check("no metrics: defaults 512/512/2048x5/0 warning-free",
          rc == 0 and "warning" not in out.lower()
          and all(font["hmtx"][n] == (a, 0)
                  for n, a in defaults.items()),
          f"rc={rc}")

    # Conventional advances are not enforced.
    for adv in (512, 4096):
        rc, out, font = run_variant(
            metrics_src([(r"\u{2003}", adv)])
            + glyph_src([r"\u{2003}"]), [r"\u{2003}"])
        check(f"em space advance {adv} compiles warning-free",
              rc == 0 and "warning" not in out.lower()
              and font["hmtx"][r"\u{2003}"] == (adv, 0),
              f"rc={rc}")

    # Familiar names that are not in the AGL table bind nothing.
    unbound = ["nbspace", "emspace", "uni00A0"]
    rc, out, font = run_variant(
        metrics_src([(n, 512) for n in unbound])
        + glyph_src(unbound), unbound)
    check("nbspace/emspace/uni00A0 bind no codepoint",
          rc == 0 and "warning" not in out.lower()
          and font["cmap"] == {},
          f"rc={rc} cmap={font['cmap'] if font else None}")

    # nbspace next to the escape form: only the escape binds.
    rc, out, font = run_variant(
        glyph_src(["nbspace", r"\u{00A0}"]),
        ["nbspace", r"\u{00A0}"])
    check("nbspace + escape coexists, only escape binds",
          rc == 0 and "warning" not in out.lower()
          and font["cmap"] == {0x00A0: r"\u{00A0}"},
          f"rc={rc}")

    # Literal whitespace characters bind; post names differ.
    literal = ["\u00a0", "\u2003"]
    rc, out, font = run_variant(
        metrics_src([(literal[0], 512), (literal[1], 2048)])
        + glyph_src(literal), literal)
    check("literal NBSP/EM bind, post names literal/uni2003",
          rc == 0
          and font["cmap"] == {0x00A0: "\u00a0",
                               0x2003: "uni2003"},
          f"rc={rc} cmap={font['cmap'] if font else None}")

    # Literal plus escape of one codepoint: TH050.
    rc, out, _ = run_variant(
        glyph_src(["\u00a0", r"\u{00A0}"]),
        ["\u00a0", r"\u{00A0}"])
    check("literal + escape NBSP -> TH050",
          rc == 1 and "TH050" in out, f"rc={rc}")

    # Blank glyphs take no constraint and no side effect.
    rc, out, _ = run_variant(
        'glyph("space") { Baseline.AlignToGrid(); }\n', ["space"])
    check("Baseline in blank glyph -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, _ = run_variant(
        'glyph("space") { compute { var x: int = 1; } }\n',
        ["space"])
    check("compute in blank glyph -> TH069",
          rc == 1 and "TH069" in out, f"rc={rc}")

    # Outline input is what makes a glyph blank.
    rc, out, _ = run_variant('glyph("space") {}\n', None)
    check("empty body without outline input -> TH002",
          rc == 1 and "TH002" in out, f"rc={rc}")
    rc, out, _ = run_variant(
        glyph_src(["space", "nbspace"]), ["space"])
    check("missing outline item -> TH071",
          rc == 1 and "TH071" in out, f"rc={rc}")

    # lsb/rsb on a blank glyph: TH202, but still builds.
    rc, out, font = run_variant(
        r'metrics("\u{2003}") { advance = 2048.funits;'
        r' lsb = 100.funits; rsb = 100.funits; }' + "\n"
        + glyph_src([r"\u{2003}"]), [r"\u{2003}"])
    check("lsb/rsb on blank glyph -> TH202 but builds",
          rc == 0 and "TH202" in out
          and font["hmtx"][r"\u{2003}"] == (2048, 100),
          f"rc={rc}")

    # Mechanical list agreement: examples/ == setup.py EXAMPLES
    # (+ README.md, sdist-only) == MANIFEST.in examples entries.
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
        check(f"{doc} mentions whitespace example",
              "whitespace.tsharp" in text
              and "outline-whitespace.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
