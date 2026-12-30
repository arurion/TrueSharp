#!/usr/bin/env python3
"""compiler181 Track B (F10): formal-version acceptance set, executable form.

Definition: docs/formal-acceptance.md.  Every case runs the public
CLI (truesharp.py) as a subprocess; no internal API is used to
decide PASS/FAIL.  Input fonts for the main set are synthesized in
this file with fontTools FontBuilder (deterministic, no external
font), and outline input comes from examples/outline-H.json or
JSON built here, so the main set does not depend on system fonts.

Denominators are kept separate and must not be added together:
  - main formal set: FA-U (mandatory 3 uses) 8, FA-N (negative) 10,
    FA-B (boundary) 14, FA-O (out-of-scope safe stop) 12 = 44
  - real-font set: FA-R 2 (DejaVuSans; missing font is FAIL in
    this denominator only, never a silent skip)
  - the existing kit/harness/acceptance.py set (31 cases) is NOT
    run or counted here; it keeps its own denominator of 31.
Exit code is non-zero if any case in either denominator FAILs.
This suite passing is not a formal-completion / GA / freeze
declaration (independent verification and the owner's final
declaration remain, see docs/formal-acceptance.md gate F10).
"""
import hashlib
import io
import json
import os
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = ROOT / "truesharp.py"
DEJAVU = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")

H_PTS = [(100, 0), (400, 0), (400, 600), (1000, 600), (1000, 0),
         (1300, 0), (1300, 1400), (1000, 1400), (1000, 800),
         (400, 800), (400, 1400), (100, 1400)]
HINT_H = ('glyph("H") {\n  VerticalPair.Leftmost.AlignToGrid();\n'
          '  Baseline.AlignToGrid();\n}\n')


# --- synthetic input font (no external font dependency) -----------
def _poly(pen, pts):
    pen.moveTo(pts[0])
    for p in pts[1:]:
        pen.lineTo(p)
    pen.closePath()


def make_font(upem=2048, composite=False, scale=1.0):
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen

    def s(pts):
        return [(int(x * scale), int(y * scale)) for x, y in pts]

    def rect(x0, y0, x1, y1):
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

    order = [".notdef", "space", "H", "I", "E", "L", "A", "acute",
             "Aacute"]
    fb = FontBuilder(upem, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap({0x20: "space", 0x48: "H", 0x49: "I",
                          0x45: "E", 0x4C: "L", 0x41: "A"})
    fb.font["cmap"].tables = [
        t for t in fb.font["cmap"].tables if t.format == 4]
    shapes = {
        ".notdef": rect(100, 0, 900, 1400),
        "H": H_PTS,
        "I": rect(400, 0, 650, 1400),
        "E": [(200, 0), (1000, 0), (1000, 250), (450, 250),
              (450, 600), (900, 600), (900, 800), (450, 800),
              (450, 1150), (1000, 1150), (1000, 1400), (200, 1400)],
        "L": [(200, 0), (1000, 0), (1000, 250), (450, 250),
              (450, 1400), (200, 1400)],
        "A": rect(100, 0, 1300, 1400),
        "acute": rect(400, 0, 700, 300),
    }
    glyphs = {}
    for name, pts in shapes.items():
        pen = TTGlyphPen(None)
        _poly(pen, s(pts))
        glyphs[name] = pen.glyph()
    glyphs["space"] = TTGlyphPen(None).glyph()
    if composite:
        pen = TTGlyphPen({"A": None, "acute": None})
        pen.addComponent("A", (1, 0, 0, 1, 0, 0))
        pen.addComponent("acute", (1, 0, 0, 1, int(400 * scale),
                                   int(1550 * scale)))
        glyphs["Aacute"] = pen.glyph()
    else:
        pen = TTGlyphPen(None)
        _poly(pen, s(rect(100, 0, 1300, 1800)))
        glyphs["Aacute"] = pen.glyph()
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(
        {n: (int(1500 * scale) or 1, int(200 * scale)) for n in order})
    fb.setupHorizontalHeader(ascent=int(1600 * scale) or 1,
                             descent=int(-400 * scale))
    fb.setupNameTable({"familyName": "F10Test", "styleName": "Regular",
                       "uniqueFontIdentifier": "F10Test",
                       "fullName": "F10 Test", "psName": "F10Test"})
    fb.setupOS2(sTypoAscender=int(1600 * scale) or 1,
                sTypoDescender=int(-400 * scale),
                usWinAscent=int(1600 * scale) or 1,
                usWinDescent=int(400 * scale))
    fb.setupPost()
    fb.font["post"].formatType = 2.0
    fb.setupMaxp()
    fb.setupHead(unitsPerEm=upem)
    fb.font["head"].created = 3800000000
    fb.font["head"].modified = 3800000000
    buf = io.BytesIO()
    fb.font.save(buf)
    return buf.getvalue()


def _parse_dir(data):
    num = struct.unpack(">H", data[4:6])[0]
    rec = {}
    for i in range(num):
        off = 12 + 16 * i
        tag = data[off:off + 4].decode("latin-1")
        rec[tag] = struct.unpack(">III", data[off + 4:off + 16])[1:]
    return rec


def _csum(data):
    data = data + b"\0" * ((-len(data)) % 4)
    return sum(struct.unpack(">%dI" % (len(data) // 4), data)) & 0xFFFFFFFF


def rebuild_with_tables(data, additions):
    """Return sfnt bytes with extra raw tables and fixed checksums."""
    tables = {tag: data[o:o + l]
              for tag, (o, l) in _parse_dir(data).items()}
    tables.update(additions)
    tags = sorted(tables)
    num = len(tags)
    max_pow, selector = 1, 0
    while max_pow * 2 <= num:
        max_pow *= 2
        selector += 1
    out = struct.pack(">IHHHH", struct.unpack(">I", data[:4])[0], num,
                      max_pow * 16, selector, num * 16 - max_pow * 16)
    offset = 12 + 16 * num
    recs = body = b""
    for tag in tags:
        payload = tables[tag]
        pad = (-len(payload)) % 4
        recs += tag.encode("latin-1") + struct.pack(
            ">III", 0, offset, len(payload))
        body += payload + b"\0" * pad
        offset += len(payload) + pad
    data = bytearray(out + recs + body)
    head_off = None
    for i, tag in enumerate(tags):
        o, l = _parse_dir(bytes(data))[tag]
        payload = bytearray(data[o:o + l])
        if tag == "head":
            payload[8:12] = b"\0" * 4
            head_off = o
        struct.pack_into(">I", data, 12 + 16 * i + 4,
                         _csum(bytes(payload)))
    data[head_off + 8:head_off + 12] = b"\0" * 4
    struct.pack_into(">I", data, head_off + 8,
                     (0xB1B0AFBA - _csum(bytes(data))) & 0xFFFFFFFF)
    return bytes(data)


# --- CLI runner -----------------------------------------------------
class Runner:
    def __init__(self, tmp):
        self.tmp = Path(tmp)
        self.n = 0

    def run(self, source=None, source_path=None, font_bytes=None,
            args=(), stdin_text=None):
        """Run CLI once in a fresh subdir; return (rc, text, out_path,
        input_font_path).  Output path never pre-exists."""
        self.n += 1
        work = self.tmp / f"case{self.n}"
        work.mkdir()
        if source_path is None:
            source_path = work / "src.tsharp"
            source_path.write_text(source, encoding="utf-8")
        out = work / "out.ttf"
        cmd = [sys.executable, str(CLI), "--no-config",
               str(source_path), "-o", str(out)]
        font_path = None
        if font_bytes is not None:
            font_path = work / "input.ttf"
            font_path.write_bytes(font_bytes)
            cmd += ["--input-font", str(font_path)]
        cmd += [str(a) for a in args]
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True,
                           text=True, timeout=180,
                           input=stdin_text)
        return r.returncode, r.stdout + r.stderr, out, font_path


def is_ttf(path):
    return (path.exists() and path.stat().st_size > 0
            and path.read_bytes()[:4] == b"\x00\x01\x00\x00")


def expect_ok(rc, text, out):
    return rc == 0 and is_ttf(out), f"rc={rc} out={out.exists()}"


def expect_diag(rc, text, out, code):
    ok = rc == 1 and code in text and not out.exists()
    return ok, f"rc={rc} code={code} present={code in text} " \
               f"out={out.exists()}"


# --- case definitions (IDs match docs/formal-acceptance.md) -------
def build_cases(r, base):
    cases = []  # (id, category, fn -> (ok, detail))

    def add(cid, cat, fn):
        cases.append((cid, cat, fn))

    ex = ROOT / "examples"
    outline_h = ex / "outline-H.json"

    # FA-U: mandatory 3 uses
    add("FA-U01", "U", lambda: expect_ok(*r.run(
        source_path=ex / "compute.trs")[:3]))
    add("FA-U02", "U", lambda: expect_ok(*r.run(
        source_path=ex / "turing-sieve.trs",
        args=["--outline-json", outline_h])[:3]))
    add("FA-U03", "U", lambda: expect_ok(*r.run(
        source_path=ex / "standalone-H.tsharp",
        args=["--outline-json", outline_h])[:3]))
    add("FA-U04", "U", lambda: expect_ok(*r.run(
        source_path=ex / "hint-ppem.tsharp",
        args=["--outline-json", outline_h])[:3]))

    def u05():
        before = hashlib.sha256(base).hexdigest()
        rc, text, out, font_path = r.run(source=HINT_H, font_bytes=base)
        after = hashlib.sha256(font_path.read_bytes()).hexdigest()
        ok, detail = expect_ok(rc, text, out)
        return ok and before == after, detail + f" input_unchanged={before == after}"
    add("FA-U05", "U", u05)
    add("FA-U06", "U", lambda: expect_ok(*r.run(
        source_path=ex / "modify-capitals.tsharp",
        font_bytes=base)[:3]))
    add("FA-U07", "U", lambda: expect_ok(*r.run(
        source=HINT_H, font_bytes=base,
        args=["--mode", "replace"])[:3]))

    def u08():
        font_path = r.tmp / "borrow.ttf"
        font_path.write_bytes(base)
        return expect_ok(*r.run(source=HINT_H, args=[
            "--outline-font", font_path])[:3])
    add("FA-U08", "U", u08)

    # FA-N: negative (invalid input stops with a diagnostic)
    add("FA-N01", "N", lambda: expect_diag(*r.run(
        source='glyph("H") { Baseline.AlignToGrid( }')[:3], "TH001"))
    add("FA-N02", "N", lambda: expect_diag(*r.run(
        source='glyph("H") { compute { var x: int = zz + 1; } }')[:3],
        "TH010"))
    add("FA-N03", "N", lambda: expect_diag(*r.run(
        source='glyph("H") { compute { var x: int = 1.funits; } }')[:3],
        "TH104"))
    add("FA-N04", "N", lambda: expect_diag(
        *r.run(source="fpgm { fn f(p: int) -> int { return f(p); } } "
                      'glyph("H") {}')[:3], "TH019"))
    add("FA-N05", "N", lambda: expect_diag(*r.run(
        source='glyph("A") {} glyph("B") {} glyph("C") '
               '{ compose("A"); compose("B"); }')[:3], "TH050"))
    add("FA-N06", "N", lambda: expect_diag(*r.run(
        source='glyph("H") { XHeight.AlignToGrid(); }')[:3], "TH004"))
    add("FA-N07", "N", lambda: expect_diag(*r.run(
        source='glyph("H") { compute { var s = "hi"; } }')[:3],
        "TH001"))

    def outline_case(obj):
        p = r.tmp / f"outline-{r.n}.json"
        p.write_text(json.dumps(obj), encoding="utf-8")
        return r.run(source=HINT_H, args=["--outline-json", p])[:3]
    add("FA-N08", "N", lambda: expect_diag(*outline_case(
        {"unitsPerEm": 2048, "glyphs": {}}), "TH071"))
    add("FA-N09", "N", lambda: expect_diag(*outline_case(
        {"unitsPerEm": 2048,
         "glyphs": {"H": {"contours": []}}, "bogus": 1}), "TH070"))
    add("FA-N10", "N", lambda: expect_diag(*r.run(
        source='glyph("Z") { Baseline.AlignToGrid(); }',
        font_bytes=base)[:3], "TH071"))

    # FA-B: boundary (limits and edges)
    align_i = ('glyph("I") { Contour[0].Extremes.Left.AlignToGrid(); '
               'Contour[0].Extremes.Bottom.AlignToGrid(); }')
    add("FA-B01", "B", lambda: expect_ok(*r.run(
        source=align_i,
        font_bytes=make_font(upem=16, scale=16 / 2048))[:3]))
    add("FA-B02", "B", lambda: expect_ok(*r.run(
        source=align_i,
        font_bytes=make_font(upem=16384, scale=8.0))[:3]))
    add("FA-B03", "B", lambda: expect_diag(*r.run(
        source=align_i,
        font_bytes=make_font(upem=15, scale=15 / 2048))[:3], "TH070"))
    add("FA-B04", "B", lambda: expect_diag(*r.run(
        source=align_i,
        font_bytes=make_font(upem=16385, scale=8.0))[:3], "TH070"))
    add("FA-B05", "B", lambda: expect_diag(*outline_case(
        {"unitsPerEm": 1000,
         "glyphs": {"H": {"contours": []}}}), "TH070"))

    def b06():
        # H with a real contour plus space with empty contours.
        data = json.loads(outline_h.read_text(encoding="utf-8"))
        return expect_ok(*r.run(
            source_path=ex / "standalone-H.tsharp",
            args=["--outline-json", outline_h])[:3]) \
            if data["glyphs"]["space"]["contours"] == [] \
            else (False, "outline-H.json space is not empty")
    add("FA-B06", "B", b06)

    def b07():
        rc, text, out, _ = r.run(source=HINT_H, font_bytes=base,
                                 args=["--check"])
        return rc == 0 and not out.exists(), \
            f"rc={rc} out_written={out.exists()}"
    add("FA-B07", "B", b07)

    def b08():
        work = r.tmp / "same-path"
        work.mkdir(exist_ok=True)
        font_path = work / "input.ttf"
        font_path.write_bytes(base)
        src = work / "src.tsharp"
        src.write_text(HINT_H, encoding="utf-8")
        before = hashlib.sha256(base).hexdigest()
        p = subprocess.run(
            [sys.executable, str(CLI), "--no-config", str(src),
             "-o", str(font_path), "--input-font", str(font_path)],
            cwd=ROOT, capture_output=True, text=True, timeout=180)
        after = hashlib.sha256(font_path.read_bytes()).hexdigest()
        return p.returncode == 2 and before == after, \
            f"rc={p.returncode} input_unchanged={before == after}"
    add("FA-B08", "B", b08)

    def b09():
        pts = [{"x": i % 1000, "y": (i // 1000) * 10, "onCurve": True}
               for i in range(20004)]  # > 16,384 vertex limit
        return expect_diag(*outline_case(
            {"unitsPerEm": 2048,
             "glyphs": {"H": {"contours": [pts]}}}), "TH075")
    add("FA-B09", "B", b09)

    def b10():
        rc, text, out, _ = r.run(source=(
            'glyph("A") { VerticalPair.Leftmost.AlignToGrid(); '
            'HorizontalBar.Middle.AlignToGrid(); compute { '
            'var i: int = 0; var s: int = 0; '
            'while (i < 200000) { s = s + i % 7; i = i + 1; } } }'))
        ok = (rc == 0 and is_ttf(out) and "TH239" in text
              and "no completion guarantee" in text)
        return ok, f"rc={rc} TH239={'TH239' in text} out={out.exists()}"
    add("FA-B10", "B", b10)

    def b11():
        p = subprocess.run(
            [sys.executable, str(CLI), "--no-config",
             str(ex / "hello.tsharp"), "--format", "yaml"],
            cwd=ROOT, capture_output=True, text=True, timeout=180)
        return p.returncode == 2, f"rc={p.returncode}"
    add("FA-B11", "B", b11)

    def b12():
        rc, text, out, _ = r.run(
            source='glyph("H") { compute { var x: int = zz; } }',
            args=["--format", "json"])
        try:
            summary = json.loads(text)
            codes = [d["code"] for d in summary["diagnostics"]]
        except Exception as e:  # unparsable JSON is a FAIL
            return False, f"rc={rc} json_error={e}"
        return rc == 1 and codes == ["TH010"] and not out.exists(), \
            f"rc={rc} codes={codes}"
    add("FA-B12", "B", b12)

    colr = rebuild_with_tables(
        base, {"COLR": struct.pack(">HHHHI", 0, 0, 0, 0, 0)})
    add("FA-B13", "B", lambda: expect_ok(*r.run(
        source=HINT_H, font_bytes=colr)[:3]))
    dsig_dummy = rebuild_with_tables(
        base, {"DSIG": struct.pack(">IHH", 1, 0, 0)})
    add("FA-B14", "B", lambda: expect_ok(*r.run(
        source=HINT_H, font_bytes=dsig_dummy)[:3]))

    # FA-O: out-of-scope safe stop (diagnostic, no output)
    for cid, magic in [("FA-O01", b"OTTO"), ("FA-O03", b"ttcf"),
                       ("FA-O04", b"wOF2"), ("FA-O05", b"wOFF")]:
        add(cid, "O", (lambda m: lambda: expect_diag(*r.run(
            source=HINT_H, font_bytes=m + base[4:])[:3], "TH070"))(magic))
    cff = rebuild_with_tables(base, {"CFF ": b"\x01\x00\x04\x02"})
    add("FA-O02", "O", lambda: expect_diag(*r.run(
        source=HINT_H, font_bytes=cff)[:3], "TH070"))
    fvar = (struct.pack(">HHHHHHHH", 1, 0, 16, 2, 1, 20, 0, 0)
            + b"wght"
            + struct.pack(">iiiHH", 100 << 16, 400 << 16, 900 << 16,
                          0, 256))
    add("FA-O06", "O", lambda: expect_diag(*r.run(
        source=HINT_H,
        font_bytes=rebuild_with_tables(base, {"fvar": fvar}))[:3],
        "TH070"))
    dsig_signed = rebuild_with_tables(base, {"DSIG": (
        struct.pack(">IHH", 1, 1, 0)
        + struct.pack(">III", 1, 8, 20) + b"\0" * 8)})
    add("FA-O07", "O", lambda: expect_diag(*r.run(
        source=HINT_H, font_bytes=dsig_signed)[:3], "TH070"))
    add("FA-O08", "O", lambda: expect_diag(*r.run(
        source='glyph("Aacute") { Baseline.AlignToGrid(); }',
        font_bytes=make_font(composite=True))[:3], "TH032"))
    add("FA-O09", "O", lambda: expect_diag(*r.run(
        source='glyph("A") {} glyph("C") { compose("A"); '
               'Baseline.AlignToGrid(); }')[:3], "TH032"))

    def o10():
        font_path = r.tmp / "borrow1000.ttf"
        font_path.write_bytes(make_font(upem=1000, scale=1000 / 2048))
        return expect_diag(*r.run(source=HINT_H, args=[
            "--outline-font", font_path])[:3], "TH070")
    add("FA-O10", "O", o10)
    add("FA-O11", "O", lambda: expect_diag(*r.run(
        source=HINT_H, font_bytes=base[:100])[:3], "TH070"))
    add("FA-O12", "O", lambda: expect_diag(*r.run(
        source=HINT_H, font_bytes=b"")[:3], "TH070"))

    order = {"U": 0, "N": 1, "B": 2, "O": 3}
    cases.sort(key=lambda c: (order[c[1]], c[0]))
    return cases


def build_real_cases(r):
    """FA-R: real-font set, separate denominator (2)."""
    cases = []

    def add(cid, fn):
        cases.append((cid, "R", fn))

    def real(source_name):
        if not DEJAVU.is_file():
            return False, f"real font missing: {DEJAVU} (FAIL, not skip)"
        return expect_ok(*r.run(
            source_path=ROOT / "examples" / source_name,
            font_bytes=DEJAVU.read_bytes())[:3])
    add("FA-R01", lambda: real("hint-H.tsharp"))
    add("FA-R02", lambda: real("modify-capitals.tsharp"))
    return cases


def main():
    base = make_font()
    with tempfile.TemporaryDirectory(prefix="f10-acceptance-") as tmp:
        r = Runner(tmp)
        groups = [("main formal set", build_cases(r, base)),
                  ("real-font set (separate denominator)",
                   build_real_cases(r))]
        any_fail = False
        for label, cases in groups:
            by_cat = {}
            for cid, cat, fn in cases:
                try:
                    ok, detail = fn()
                except Exception as e:  # failure is failure
                    ok, detail = False, f"exception {type(e).__name__}: {e}"
                by_cat.setdefault(cat, [0, 0])
                by_cat[cat][0 if ok else 1] += 1
                print(f"{'PASS' if ok else 'FAIL'} {cid} {detail}")
                any_fail = any_fail or not ok
            total_pass = sum(v[0] for v in by_cat.values())
            total_fail = sum(v[1] for v in by_cat.values())
            cat_order = {"U": 0, "N": 1, "B": 2, "O": 3, "R": 4}
            cats = " / ".join(
                f"FA-{c} PASS {v[0]} FAIL {v[1]} 全{v[0] + v[1]}件"
                for c, v in sorted(
                    by_cat.items(), key=lambda kv: cat_order[kv[0]]))
            print(f"[{label}] {cats}")
            print(f"[{label}] PASS {total_pass} / FAIL {total_fail} "
                  f"/ 全{total_pass + total_fail}件")
        print("note: kit/harness/acceptance.py 31件は本スイートの"
              "分母に含めない（別分母で単独実行する）")
        print("note: 本結果は正式完成・GA・凍結の宣言ではない")
    sys.exit(1 if any_fail else 0)


if __name__ == "__main__":
    main()
