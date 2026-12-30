#!/usr/bin/env python3
"""compiler182 Track A: Gemini adversarial tests AT-01..AT-10.

Source: reports/gemini-independent-verification-2026-12-30.md
(AT-01..AT-10 table).  Every case runs the public CLI
(truesharp.py) as a subprocess with inputs synthesized here;
no internal API decides PASS/FAIL.  AT-10 additionally loads
the generated TTF through FreeType via ctypes
(libfreetype.so.6, the same means as
kit/patched/a01_a05_layout.py:freetype_load); if libfreetype
is unavailable that check FAILs loudly instead of skipping.

Each AT pins the safe behaviour observed on 7.1.0rc1:
diagnostic stop (exit 1, no output) or documented acceptance
(exit 0 with a TrueType sfnt), never an uncaught exception
(exit 3 / traceback) and never silent corrupt output.
Expectations are not loosened to make a case pass; a changed
behaviour FAILs here and must be triaged (see
reports/compiler182-a.md).

Known observability limits (recorded, not hidden):
- AT-01/AT-02: the type-alternative union cap (256) and the
  tz_* final-value path live in the downstream type checker
  (modify/generate.py) / internal tape zero-init helpers.
  The source frontend rejects the unit contradiction with
  TH104 before that machinery can pass it through, and tz_*
  names are not exposed to source (TH057).  These cases pin
  the CLI-visible fail-closed behaviour; they do not prove
  the downstream union/tz paths themselves are fail-closed
  for the internal (non-public) Program API.
- AT-08: TH075 covers both the 16,384-vertex cap and the
  80,000,000-unit work cap.  A non-degenerate 16,384-vertex
  contour (circle / rectangle perimeter, measured separately
  for the report) trips the work cap and also stops with
  TH075 after ~60-80 s, so it is not part of this suite.
  The suite isolates the vertex cap itself with a degenerate
  contour: 16,384 stops with TH004 (not TH075), 16,385 with
  TH075.

Exit code is non-zero if any check FAILs.  Passing this
suite is not a formal-completion / GA / freeze declaration.
"""
import copy
import ctypes
import json
import os
import struct
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = ROOT / "truesharp.py"
OUTLINE_H = ROOT / "examples" / "outline-H.json"

ALIGN = ("VerticalPair.Leftmost.AlignToGrid(); "
         "HorizontalBar.Middle.AlignToGrid(); ")
GLYPH_A = 'glyph("A") { %s%s }'
H_SRC = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
         'Baseline.AlignToGrid(); %s } glyph("space") {}')

FAILURES = []
RECORDS = []


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name
          + ((" :: " + detail) if detail and not cond else ""))
    if not cond:
        FAILURES.append(name)


class Result:
    def __init__(self, label, proc, out_path, elapsed):
        self.label = label
        self.rc = proc.returncode
        self.elapsed = elapsed
        self.stderr = proc.stderr
        self.out_exists = out_path.exists()
        self.out_size = out_path.stat().st_size \
            if self.out_exists else None
        self.sfnt = None
        if self.out_exists and self.out_size >= 4:
            self.sfnt = struct.unpack(
                ">I", out_path.read_bytes()[:4])[0]
        try:
            doc = json.loads(proc.stdout)
        except Exception:
            doc = {}
        self.doc = doc
        self.codes = [d.get("code")
                      for d in doc.get("diagnostics", [])]
        self.estimate = doc.get("instruction_estimate") or {}
        RECORDS.append(self)
        print("  [%s] exit=%d codes=%s output=%s elapsed=%.2fs"
              % (label, self.rc, self.codes,
                 ("%dB" % self.out_size) if self.out_exists
                 else "none", elapsed))


def run_cli(tmp, label, source, outline=None, outline_path=None,
            timeout=180):
    src = tmp / (label + ".tsharp")
    src.write_text(source, encoding="utf-8")
    out = tmp / (label + ".ttf")
    args = [sys.executable, str(CLI), "--no-config",
            "--format", "json", str(src), "-o", str(out)]
    if outline is not None:
        op = tmp / (label + ".json")
        op.write_text(outline, encoding="utf-8")
        args += ["--outline-json", str(op)]
    elif outline_path is not None:
        args += ["--outline-json", str(outline_path)]
    start = time.time()
    proc = subprocess.run(args, cwd=ROOT, capture_output=True,
                          text=True, timeout=timeout)
    return Result(label, proc, out, time.time() - start), out


def expect_diag(tmp, label, source, code, **kw):
    r, _ = run_cli(tmp, label, source, **kw)
    check(label + " diag " + code,
          r.rc == 1 and r.codes[:1] == [code]
          and not r.out_exists and "Traceback" not in r.stderr,
          "rc=%d codes=%s out=%s stderr=%r"
          % (r.rc, r.codes, r.out_exists, r.stderr[:200]))
    return r


def expect_ok(tmp, label, source, codes=None, **kw):
    r, out = run_cli(tmp, label, source, **kw)
    check(label + " accepted",
          r.rc == 0 and r.out_exists
          and r.sfnt == 0x00010000
          and "Traceback" not in r.stderr
          and (codes is None or r.codes == codes),
          "rc=%d codes=%s out=%s sfnt=%r stderr=%r"
          % (r.rc, r.codes, r.out_exists, r.sfnt,
             r.stderr[:200]))
    return r, out


def outline_h(mutator=None):
    doc = json.loads(OUTLINE_H.read_text(encoding="utf-8"))
    if mutator is not None:
        mutator(doc)
    return json.dumps(doc)


def main():
    with tempfile.TemporaryDirectory(prefix="at182a-") as td:
        tmp = Path(td)

        # ---- AT-01: type-alternative union over 256 ----------
        # 260 distinct funits endpoints branch-assigned into one
        # variable, then used where int is required.  The
        # frontend stops it with TH104 (see docstring limit).
        def union_src(n, ty, val):
            decls = " ".join("var a%d: %s = %s;" % (i, ty, val)
                             for i in range(n))
            branches = " ".join(
                "if (g > %d) { c = a%d; }" % (i, i)
                for i in range(n))
            return ("prep { var g: int = 1; %s var c = 0; %s "
                    "var d: int = c; } " % (decls, branches)
                    + GLYPH_A % (ALIGN, ""))
        r = expect_diag(tmp, "at01_union260_funits",
                        union_src(260, "funits", "100.funits"),
                        "TH104")
        check("at01 no hang", r.elapsed < 60,
              "elapsed=%.2f" % r.elapsed)
        # Control: same shape, all-int endpoints, must compile
        # (the >256 shape itself is not blanket-rejected).
        expect_ok(tmp, "at01_union260_int",
                  union_src(260, "int", "1"), codes=[])

        # ---- AT-02: tz_* final value -------------------------
        # tape<...,4096> zero-init uses the internal tz_*
        # hierarchy (N > 16); the final tape value flowing into
        # an int / px context must not pass silently.
        expect_diag(
            tmp, "at02_tape_funits_to_int",
            "tape<funits, 4096> t; prep { t[0] = 100.funits; "
            "var d: int = t[1]; } " + GLYPH_A % (ALIGN, ""),
            "TH104")
        expect_diag(
            tmp, "at02_tape_funits_add_px",
            "tape<funits, 4096> t; prep { var d = t[1] + 1.px; } "
            + GLYPH_A % (ALIGN, ""), "TH104")
        expect_ok(
            tmp, "at02_tape_int_ok",
            "tape<int, 4096> t; prep { t[0] = 1; "
            "var d: int = t[1]; } " + GLYPH_A % (ALIGN, ""),
            codes=[])
        # tz_* helpers are not nameable from source.
        expect_diag(
            tmp, "at02_tz_name",
            "prep { var d: int = tz_0(1); } "
            + GLYPH_A % (ALIGN, ""), "TH057")

        # ---- AT-03: when with 500 arms + deep nesting --------
        arms = " ".join(
            "in %d..%d => VerticalPair.Leftmost.Inner."
            "ShiftX(0.5.px);" % (i, i) for i in range(9, 509))
        r, _ = expect_ok(tmp, "at03_when500", H_SRC % (
            "when (ppem) { %s }" % arms),
            outline_path=OUTLINE_H)
        check("at03 only TH206 warnings",
              set(r.codes) <= {"TH206"}, "codes=%s" % r.codes[:5])
        check("at03 no hang", r.elapsed < 60,
              "elapsed=%.2f" % r.elapsed)
        deep = "(" * 200 + "1" + ")" * 200
        expect_ok(tmp, "at03_deep_expr", GLYPH_A % (
            ALIGN, "compute { var x: int = %s; }" % deep),
            codes=[])

        # ---- AT-04: asm WS[] abnormal index / value ----------
        def asm_src(body):
            return ("prep { var g: int = 7; } "
                    + GLYPH_A % (ALIGN,
                                 "unsafe(AllowStackGlitch) { "
                                 "asm { %s } }" % body))
        # Negative slot (constant-folded 1-2) and huge slot.
        expect_diag(tmp, "at04_slot_negative",
                    asm_src("PUSHB[0] 42; PUSHB[0] 1; "
                            "PUSHB[0] 2; SUB[]; WS[];"),
                    "TH116")
        expect_diag(tmp, "at04_slot_32767",
                    asm_src("PUSHB[0] 42; PUSHW[0] 32767; WS[];"),
                    "TH116")
        # 2**31-1 as a literal slot / value: rejected, no crash.
        expect_diag(tmp, "at04_slot_literal_2_31",
                    asm_src("PUSHB[0] 42; "
                            "PUSHW[0] 2147483647; WS[];"),
                    "TH001")
        expect_diag(tmp, "at04_value_literal_2_31",
                    asm_src("PUSHW[0] 2147483647; "
                            "PUSHB[0] 1; WS[];"),
                    "TH001")
        # Runtime-unknown slot (MPPEM): fail-closed TH116 here.
        expect_diag(tmp, "at04_slot_mppem",
                    asm_src("PUSHB[0] 42; MPPEM[]; WS[];"),
                    "TH116")
        # Runtime huge value into an owned slot: unsafe
        # boundary, accepted with a well-formed sfnt.
        dbl = "DUP[]; ADD[]; " * 16
        expect_ok(tmp, "at04_value_huge_runtime",
                  asm_src("MPPEM[]; %s PUSHB[0] 1; WS[];" % dbl),
                  codes=[])

        # ---- AT-05: outline-json bool / NaN / Infinity -------
        expect_diag(tmp, "at05_bool_upem", H_SRC % "",
                    "TH070",
                    outline=outline_h(
                        lambda d: d.__setitem__(
                            "unitsPerEm", True)))
        expect_diag(
            tmp, "at05_nan", H_SRC % "", "TH070",
            outline='{"unitsPerEm":2048,"glyphs":{"H":'
                    '{"contours":[[{"x":NaN,"y":0,'
                    '"onCurve":true},{"x":100,"y":0,'
                    '"onCurve":true},{"x":100,"y":100,'
                    '"onCurve":true}]]},"space":'
                    '{"contours":[]}}}')
        expect_diag(
            tmp, "at05_infinity", H_SRC % "", "TH070",
            outline='{"unitsPerEm":2048,"glyphs":{"H":'
                    '{"contours":[[{"x":Infinity,"y":0,'
                    '"onCurve":true},{"x":100,"y":0,'
                    '"onCurve":true},{"x":100,"y":100,'
                    '"onCurve":true}]]},"space":'
                    '{"contours":[]}}}')
        expect_diag(
            tmp, "at05_bool_coord", H_SRC % "", "TH070",
            outline=outline_h(lambda d: d["glyphs"]["H"]
                              ["contours"][0][0]
                              .__setitem__("x", True)))

        # ---- AT-06: int16-exceeding / fractional coords ------
        def set_xy(x, y):
            def mut(d):
                p = d["glyphs"]["H"]["contours"][0][0]
                p["x"], p["y"] = x, y
            return mut
        expect_diag(tmp, "at06_coord_40000", H_SRC % "",
                    "TH063", outline=outline_h(
                        set_xy(40000, -40000)))
        expect_diag(tmp, "at06_coord_frac", H_SRC % "",
                    "TH070", outline=outline_h(
                        set_xy(100.5, 0)))
        # int16 edge itself passes outline validation; the
        # huge geometry then stops downstream with TH111
        # (BytecodeOverflow), still exit 1 with no output.
        expect_diag(tmp, "at06_coord_int16_edge", H_SRC % "",
                    "TH111", outline=outline_h(
                        set_xy(32767, -32768)))

        # ---- AT-07: degenerate / zero-area contours ----------
        zero = json.dumps({
            "unitsPerEm": 2048,
            "glyphs": {"H": {"contours": [[
                {"x": 0, "y": 0, "onCurve": True}
                for _ in range(4)]]},
                "space": {"contours": []}}})
        line = json.dumps({
            "unitsPerEm": 2048,
            "glyphs": {"H": {"contours": [[
                {"x": i * 100, "y": 0, "onCurve": True}
                for i in range(5)]]},
                "space": {"contours": []}}})
        expect_diag(tmp, "at07_zero_leftmost", H_SRC % "",
                    "TH004", outline=zero)
        expect_diag(tmp, "at07_collinear", H_SRC % "",
                    "TH004", outline=line)
        expect_diag(
            tmp, "at07_zero_extremes",
            'glyph("H") { val q = Contour[0].Extremes.Top; '
            'Baseline.AlignToGrid(); '
            'VerticalPair.Leftmost.AlignToGrid(); } '
            'glyph("space") {}', "TH004", outline=zero)
        expect_diag(
            tmp, "at07_zero_stem",
            'tokens { val stem = 300.funits; } '
            'glyph("H") { VerticalPair.Leftmost.Width.'
            'ConstrainTo(Tokens.stem); '
            'Baseline.AlignToGrid(); } glyph("space") {}',
            "TH004", outline=zero)

        # ---- AT-08: vertex cap boundary 16384 / 16385 --------
        def degenerate(n):
            return json.dumps({
                "unitsPerEm": 2048,
                "glyphs": {"H": {"contours": [[
                    {"x": 100, "y": 100, "onCurve": True}
                    for _ in range(n)]]},
                    "space": {"contours": []}}})
        r = expect_diag(tmp, "at08_vertices_16384", H_SRC % "",
                        "TH004", outline=degenerate(16384))
        check("at08 16384 not TH075", "TH075" not in r.codes,
              "codes=%s" % r.codes)
        expect_diag(tmp, "at08_vertices_16385", H_SRC % "",
                    "TH075", outline=degenerate(16385))

        # ---- AT-09: huge constant-bound loops ----------------
        r, _ = expect_ok(tmp, "at09_loop_2_31", GLYPH_A % (
            ALIGN,
            "compute { var x: int = 0; var i: int = 0; "
            "while (i < 2147483647) { x = x + 1; "
            "i = i + 1; } }"), codes=["TH239"])
        check("at09 completion not guaranteed",
              r.estimate.get("completion_guaranteed") is False,
              "estimate=%r" % (r.estimate,))
        check("at09 no hang", r.elapsed < 60,
              "elapsed=%.2f" % r.elapsed)
        expect_diag(tmp, "at09_loop_1e18", GLYPH_A % (
            ALIGN,
            "compute { var x: int = 0; var i: int = 0; "
            "while (i < 1000000000000000000) { x = x + 1; "
            "i = i + 1; } }"), "TH049")

        # ---- AT-10: >1.5M runtime instructions + FreeType ----
        # At 16 ppem: 1600 outer x 1000 inner = 1.6M loop
        # iterations (each several VM instructions), bound
        # depends on ppem at runtime.
        r, out = expect_ok(
            tmp, "at10_runtime_loop",
            H_SRC % ("compute { var n: int = ppem * 100; "
                     "var x: int = 0; var i: int = 0; "
                     "while (i < n) { var j: int = 0; "
                     "while (j < 1000) { x = x + 1; "
                     "j = j + 1; } i = i + 1; } }"),
            outline_path=OUTLINE_H)
        check("at10 completion not guaranteed",
              r.estimate.get("completion_guaranteed") is False,
              "estimate=%r" % (r.estimate,))
        freetype_check(out)

    print("records: %d CLI runs" % len(RECORDS))
    if FAILURES:
        print("FAILURES: %d %s" % (len(FAILURES), FAILURES))
        return 1
    print("ALL PASS")
    return 0


def freetype_check(ttf_path):
    """Load H at 16 ppem through FreeType (ctypes).

    Default load must not crash the process; pedantic load
    (FT_LOAD_PEDANTIC = 0x80) surfaces the VM instruction
    cap as error 139 instead of running unbounded.
    """
    try:
        ft = ctypes.CDLL("libfreetype.so.6")
    except OSError as exc:
        check("at10 freetype available", False, str(exc))
        return
    lib = ctypes.c_void_p()
    err = ft.FT_Init_FreeType(ctypes.byref(lib))
    check("at10 FT_Init_FreeType", err == 0, "err=%d" % err)
    if err != 0:
        return
    major, minor, patch = (ctypes.c_int(), ctypes.c_int(),
                           ctypes.c_int())
    ft.FT_Library_Version(lib, ctypes.byref(major),
                          ctypes.byref(minor),
                          ctypes.byref(patch))
    print("  [at10] FreeType %d.%d.%d"
          % (major.value, minor.value, patch.value))
    data = Path(ttf_path).read_bytes()
    buf = ctypes.create_string_buffer(data, len(data))
    face = ctypes.c_void_p()
    err = ft.FT_New_Memory_Face(lib, buf, len(data), 0,
                                ctypes.byref(face))
    check("at10 FT_New_Memory_Face", err == 0, "err=%d" % err)
    if err == 0:
        err = ft.FT_Set_Pixel_Sizes(face, 0, 16)
        check("at10 FT_Set_Pixel_Sizes 16ppem", err == 0,
              "err=%d" % err)
        gid = ft.FT_Get_Char_Index(face, ord("H"))
        check("at10 H glyph index", gid != 0, "gid=%d" % gid)
        start = time.time()
        err = ft.FT_Load_Glyph(face, gid, 0)
        elapsed = time.time() - start
        print("  [at10] FT_Load_Glyph default err=%d "
              "elapsed=%.3fs" % (err, elapsed))
        check("at10 FT default load safe",
              err == 0 and elapsed < 30,
              "err=%d elapsed=%.3f" % (err, elapsed))
        start = time.time()
        err = ft.FT_Load_Glyph(face, gid, 0x80)  # PEDANTIC
        elapsed = time.time() - start
        print("  [at10] FT_Load_Glyph pedantic err=%d "
              "elapsed=%.3fs" % (err, elapsed))
        check("at10 FT pedantic VM cap stop",
              err == 139 and elapsed < 30,
              "err=%d elapsed=%.3f" % (err, elapsed))
        ft.FT_Done_Face(face)
    ft.FT_Done_FreeType(lib)


if __name__ == "__main__":
    sys.exit(main())
