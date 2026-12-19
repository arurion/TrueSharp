#!/usr/bin/env python3
"""Standalone outline-input CLI tests (--outline-json / --outline-font).

Verifies by measurement that the generated font's glyph outlines
(coordinates, on-curve flags, contour end points) equal the outline
input, and that spec 1.1.2 schema/profile violations are diagnosed
(TH070/TH071/TH072/TH063), never silently rescaled or guessed.
Counts here are this suite only; do not add to acceptance headline.
Not a GA/freeze/completion declaration."""
from __future__ import annotations
import json, shutil, struct, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py"), "--no-config"]
DEJAVU = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
NOTO = Path("/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf")
RESULTS = []

def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")

def run(args, stdin=None):
    r = subprocess.run(CLI + args, input=stdin, capture_output=True,
                       text=True, cwd=ROOT)
    return r.returncode, r.stdout, r.stderr

def checksum_ok(path):
    data = Path(path).read_bytes()
    data += b"\0" * ((4 - len(data) % 4) % 4)
    total = 0
    for i in range(0, len(data), 4):
        total = (total + struct.unpack(">I", data[i:i + 4])[0]) & 0xFFFFFFFF
    return total == 0xB1B0AFBA

def outline_of(font_path, glyph):
    """(coords, endPts, flags) of a glyph, or None if blank."""
    from fontTools.ttLib import TTFont
    f = TTFont(str(font_path))
    g = f["glyf"][glyph]
    if g.numberOfContours == 0:
        return None
    coords, end_pts, flags = g.getCoordinates(f["glyf"])
    return ([tuple(c) for c in coords], list(end_pts),
            [int(x) & 1 for x in flags])

def json_outline(glyphs):
    return {"unitsPerEm": 2048, "glyphs": {
        name: {"contours": [[{"x": x, "y": y, "onCurve": bool(on)}
                             for x, y, on in contour]
                            for contour in contours]}
        for name, contours in glyphs.items()}}

def expect_outline(glyphs, name):
    coords, end_pts, flags, n = [], [], [], 0
    for contour in glyphs[name]:
        coords += [(x, y) for x, y, _ in contour]
        flags += [int(on) for _, _, on in contour]
        n += len(contour)
        end_pts.append(n - 1)
    return coords, end_pts, flags

H = [[(100, 0, 1), (400, 0, 1), (400, 600, 1), (1000, 600, 1),
      (1000, 0, 1), (1300, 0, 1), (1300, 1400, 1), (1000, 1400, 1),
      (1000, 800, 1), (400, 800, 1), (400, 1400, 1), (100, 1400, 1)]]
O = [[(700, 0, 1), (1200, 0, 0), (1400, 700, 1), (1200, 1400, 0),
      (700, 1400, 1), (200, 1400, 0), (0, 700, 1), (200, 0, 0)]]

def main():
    rc, out, _ = run(["--help"])
    check("help documents outline options",
          rc == 0 and "--outline-json" in out
          and "--outline-font" in out)

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def write(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return p

        # --- JSON outline: exact coordinates/flags/endPts ---
        src = write("h.ts", 'glyph("H") {'
                    ' VerticalPair.Leftmost.AlignToGrid();'
                    ' Baseline.AlignToGrid(); }\n'
                    'glyph("space") {}\n')
        oj = write("h.json", json.dumps(
            json_outline({"H": H, "space": []})))
        out_ttf = tmp / "h.ttf"
        rc, out, err = run([str(src), "--outline-json", str(oj),
                            "-o", str(out_ttf), "--format", "json"])
        try:
            doc = json.loads(out)
        except Exception:
            doc = {}
        check("json outline compiles + summary",
              rc == 0 and doc.get("ok") is True
              and doc.get("outline", {}).get("kind") == "json"
              and doc.get("outline", {}).get("glyphs") == 2,
              (out + err).strip()[:160])
        check("json outline H coordinates exact",
              outline_of(out_ttf, "H") == expect_outline({"H": H}, "H"),
              str(outline_of(out_ttf, "H")))
        check("json outline blank space + checksum + order",
              outline_of(out_ttf, "space") is None
              and checksum_ok(out_ttf))
        from fontTools.ttLib import TTFont
        f = TTFont(str(out_ttf))
        check("json outline glyph order/UPEM/cmap",
              f.getGlyphOrder() == [".notdef", "H", "space"]
              and f["head"].unitsPerEm == 2048
              and f.getBestCmap().get(72) == "H")
        # advance is metrics completion (5.2.2), not borrowed:
        # lsb=xmin=100, width=1200, rsb=100 -> 1400.
        check("json outline advance derived (not in schema)",
              f["hmtx"]["H"] == (1400, 100), str(f["hmtx"]["H"]))

        # curved outline, off-curve flags preserved exactly
        src_o = write("o.ts", 'unsafe(IgnoreDof) glyph("O") {}\n')
        oj_o = write("o.json", json.dumps(json_outline({"O": O})))
        rc, out, err = run([str(src_o), "--outline-json", str(oj_o),
                            "-o", str(tmp / "o.ttf")])
        check("json curved outline exact (off-curve flags)",
              rc == 0 and outline_of(tmp / "o.ttf", "O")
              == expect_outline({"O": O}, "O"), (out + err)[:160])

        # extra item ignored; undeclared .notdef item ignored
        oj_x = write("x.json", json.dumps(json_outline(
            {"H": H, "space": [], "B": H,
             ".notdef": [[(0, 0, 1), (10, 0, 1), (10, 10, 1)]]})))
        rc, out, err = run([str(src), "--outline-json", str(oj_x),
                            "-o", str(tmp / "x.ttf")])
        f = TTFont(str(tmp / "x.ttf")) if rc == 0 else None
        check("json extra items ignored (1.1.2(4))",
              rc == 0 and f.getGlyphOrder() == [".notdef", "H", "space"]
              and f["hmtx"][".notdef"][0] == 1024, (out + err)[:160])

        # --check writes nothing
        rc, out, _ = run([str(src), "--outline-json", str(oj),
                          "--check"])
        check("json outline --check", rc == 0 and "check only" in out
              and not (tmp / "h2.ttf").exists(), out.strip())

        # --- JSON diagnostics ---
        def bad_json(name, text, code, source=None):
            p = write(name + ".json", text)
            rc, out, err = run([str(source or src),
                                "--outline-json", str(p),
                                "-o", str(tmp / (name + ".ttf"))])
            check(f"json {name} -> {code} exit1 no-output",
                  rc == 1 and code in err
                  and not (tmp / (name + ".ttf")).exists(),
                  err.strip().splitlines()[0] if err else "")

        bad_json("missing", json.dumps(json_outline({"space": []})),
                 "TH071")
        doc = json_outline({"H": H, "space": []})
        doc["unitsPerEm"] = 1000
        bad_json("upem", json.dumps(doc), "TH070")
        doc = json_outline({"H": H, "space": []})
        doc["phantomPoints"] = []
        bad_json("unknown-field", json.dumps(doc), "TH070")
        bad_json("oncurve-omitted",
                 '{"unitsPerEm":2048,"glyphs":{"H":{"contours":'
                 '[[{"x":0,"y":0}]]},"space":{"contours":[]}}}',
                 "TH070")
        bad_json("empty-contour",
                 json.dumps({"unitsPerEm": 2048, "glyphs": {
                     "H": {"contours": [[]]},
                     "space": {"contours": []}}}), "TH070")
        bad_json("duplicate",
                 '{"unitsPerEm":2048,"glyphs":'
                 '{"H":{"contours":[]},"H":{"contours":[]}}}',
                 "TH072")
        big = [[(100, 0, 1), (40000, 0, 1), (40000, 1400, 1),
                (100, 1400, 1)]]
        bad_json("coord-overflow", json.dumps(
            json_outline({"H": big, "space": []})), "TH063")
        bad_json("malformed", "{not json", "TH070")
        # composite glyph given non-empty outline -> TH072;
        # empty item for it is fine.
        src_c = write("c.ts", 'glyph("H") {'
                      ' VerticalPair.Leftmost.AlignToGrid();'
                      ' Baseline.AlignToGrid(); }\n'
                      'glyph("B") { compose("H"); }\n')
        bad_json("composite-nonempty", json.dumps(
            json_outline({"H": H, "B": H})), "TH072", source=src_c)
        oj_c = write("c.json", json.dumps(
            json_outline({"H": H, "B": []})))
        rc, out, err = run([str(src_c), "--outline-json", str(oj_c),
                            "-o", str(tmp / "c.ttf")])
        check("json composite empty item ok", rc == 0,
              (out + err)[:160])
        # source syntax error wins over outline schema error
        src_bad = write("bad.ts", 'glyph("H") {\n')
        bad = write("bad.json", json.dumps(
            {"unitsPerEm": 1000, "glyphs": {}}))
        rc, out, err = run([str(src_bad), "--outline-json", str(bad),
                            "-o", str(tmp / "bad.ttf")])
        check("syntax error before outline TH070",
              rc == 1 and "TH001" in err and "TH070" not in err,
              err.strip().splitlines()[0] if err else "")

        # --- outline-font borrowing ---
        for label, font in (("DejaVuSans", DEJAVU), ("NotoSans", NOTO)):
            check(f"real font present {label}", font.is_file(),
                  str(font))
        if DEJAVU.is_file():
            rc, out, err = run([str(ROOT / "examples/standalone-H.tsharp"),
                                "--outline-font", str(DEJAVU),
                                "-o", str(tmp / "borrow.ttf")])
            check("outline-font DejaVu H compiles", rc == 0,
                  (out + err)[:160])
            check("outline-font H coordinates exact vs source font",
                  outline_of(tmp / "borrow.ttf", "H")
                  == outline_of(DEJAVU, "H"),
                  str(outline_of(tmp / "borrow.ttf", "H")))
            check("outline-font checksum",
                  checksum_ok(tmp / "borrow.ttf"))
            f = TTFont(str(tmp / "borrow.ttf"))
            check("outline-font output is declared glyphs only",
                  f.getGlyphOrder() == [".notdef", "H", "space"])
            # composite glyph in source font (eacute) expands
            src_e = write("e.ts",
                          'unsafe(IgnoreDof) glyph("é") {}\n')
            rc, out, err = run([str(src_e), "--outline-font",
                                str(DEJAVU), "-o", str(tmp / "e.ttf")])
            check("outline-font composite expanded exact",
                  rc == 0 and outline_of(tmp / "e.ttf", "é")
                  == outline_of(DEJAVU, "eacute"), (out + err)[:160])
            # AGL name resolves through cmap
            src_a = write("acute.ts",
                          'unsafe(IgnoreDof) glyph("acute") {}\n')
            rc, out, err = run([str(src_a), "--outline-font",
                                str(DEJAVU),
                                "-o", str(tmp / "acute.ttf")])
            check("outline-font AGL name exact",
                  rc == 0 and outline_of(tmp / "acute.ttf", "acute")
                  == outline_of(DEJAVU, "acute"), (out + err)[:160])
            # declared glyph absent from font -> TH071
            src_z = write("z.ts", 'unsafe(IgnoreDof)'
                          ' glyph("nonexistentglyph") {}\n')
            rc, out, err = run([str(src_z), "--outline-font",
                                str(DEJAVU), "-o", str(tmp / "z.ttf")])
            check("outline-font missing glyph TH071",
                  rc == 1 and "TH071" in err
                  and not (tmp / "z.ttf").exists(), err[:160])
            # OTS acceptance (missing binary = FAIL, never skip)
            ots = ROOT / "kit/tools/ots-build/build/ots-sanitize"
            check("ots-sanitize present", ots.is_file(), str(ots))
            if ots.is_file():
                r = subprocess.run([str(ots), str(tmp / "borrow.ttf"),
                                    str(tmp / "ots.ttf")],
                                   capture_output=True, text=True)
                check("OTS accepts outline-font output",
                      r.returncode == 0,
                      (r.stdout + r.stderr).strip()[:160])
        if NOTO.is_file():
            rc, out, err = run([str(src), "--outline-font", str(NOTO),
                                "-o", str(tmp / "noto.ttf")])
            check("outline-font UPEM1000 TH070 (no rescaling)",
                  rc == 1 and "TH070" in err
                  and not (tmp / "noto.ttf").exists(), err[:200])
        notfont = tmp / "not.ttf"
        notfont.write_bytes(b"not a font at all")
        rc, out, err = run([str(src), "--outline-font", str(notfont),
                            "-o", str(tmp / "nf.ttf")])
        check("outline-font non-font TH070",
              rc == 1 and "TH070" in err, err[:160])

        # --- usage errors / placeholder unchanged ---
        rc, _, _ = run([str(src), "--outline-json",
                        str(tmp / "absent.json")])
        check("missing outline file exit2", rc == 2)
        rc, _, _ = run([str(src), "--outline-json", str(oj),
                        "--outline-font", str(DEJAVU)])
        check("both outline options exit2", rc == 2)
        rc, _, _ = run([str(src), "--outline-json", str(oj),
                        "--input-font", str(DEJAVU),
                        "-o", str(tmp / "m.ttf")])
        check("outline + modify exit2", rc == 2)
        borrowed = tmp / "borrowed.ttf"
        if DEJAVU.is_file():
            shutil.copy(DEJAVU, borrowed)
            rc, _, _ = run([str(src), "--outline-font", str(borrowed),
                            "-o", str(borrowed)])
            check("output==outline-font refused exit2", rc == 2)
        rc, out, err = run([str(ROOT / "examples/hello.tsharp"),
                            "-o", str(tmp / "hello.ttf")])
        rect = ([(100, 0), (900, 0), (900, 1400), (100, 1400)],
                [3], [1, 1, 1, 1])
        check("no outline input still placeholder RECT",
              rc == 0 and outline_of(tmp / "hello.ttf", "A") == rect,
              str(outline_of(tmp / "hello.ttf", "A")))

    passed = sum(1 for _, ok in RESULTS if ok)
    print(f"test_outline_cli: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1

if __name__ == "__main__":
    raise SystemExit(main())
