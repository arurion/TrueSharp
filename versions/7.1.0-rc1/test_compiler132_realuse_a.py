#!/usr/bin/env python3
"""compiler132 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on fonts/examples
different from compiler130 (DejaVu Sans/Serif, fib+Collatz) and
compiler131 (Liberation Serif / Noto Sans, bubble sort, n/x/zero,
config-file Modify):

1. Turing-complete play: Rule 110 cellular automaton on a
   12-cell ring for 6 generations (live=5, weighted=26, so the
   displacement is cast<px>(26 % 3) = 2px), outline borrowed
   from Liberation Sans Bold glyph R.  R's VerticalPair.Leftmost
   is genuinely ambiguous (TH067), so both contours are anchored
   with Contour[i].Extremes instead.
2. Easier hinting: lowercase m/u/k from Liberation Sans Bold,
   token stem width, ppem bands.
3. Modifying an existing font: FreeSans (UPEM 1000, 8,536
   glyphs) glyphs R (per-contour extremes) and k, keep-append.

Friction found was diagnostic, not semantic: the TH004/TH067
hint said "use raw_pt(...)" without the unsafe(RawPoints)
placement form, and following it literally landed on TH007,
whose hint also omitted the form; the natural placements
(glyph("R") unsafe(...), a bare unsafe(...) statement) gave a
generic TH001.  ShiftX(1) and ConstrainTo(180) gave a generic
TH104, `baseline` got no did-you-mean for Baseline, the old
TH020/TH021 hints named a `void` type that does not exist
(following them landed on TH051), argument-count and
metrics/kerning glyph typos stated neither side, .Width.AlignToGrid
was unexplained, and C/Python habits (x++, and/or/not, when
bands as `in 9-12`, tokens.stem, tape initializer lists,
top-level const) all read as generic syntax errors.  These
tests pin the diag-catalog fixes; normal-input output bytes are
unchanged (hashes compared in the report).
Not a GA/freeze/completion declaration.
"""
from __future__ import annotations
import hashlib, json, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
LIB_SANS_BOLD = Path(
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf")
FREESANS = Path("/usr/share/fonts/truetype/freefont/FreeSans.ttf")
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, cwd=None):
    r = subprocess.run(CLI + args, capture_output=True, text=True,
                       cwd=cwd or ROOT)
    return r.returncode, r.stdout, r.stderr


RULE110 = """\
// Rule 110 on a 12-cell ring, 6 generations; weighted count
// of live cells drives the displacement of R.
tape<int, 32> cells;
fpgm {
  fn next_cell(left: int, center: int, right: int) -> int {
    var pattern: int = left * 4 + center * 2 + right;
    if (pattern == 6) { return 0; }
    if (pattern == 5) { return 1; }
    if (pattern == 4) { return 1; }
    if (pattern == 3) { return 1; }
    if (pattern == 2) { return 1; }
    if (pattern == 1) { return 1; }
    return 0;
  }
}
prep {
  cells[5] = 1;
  for (var gen: int = 0; gen < 6; gen += 1) {
    for (var i: int = 0; i < 12; i += 1) {
      var l: int = cells[(i + 11) % 12];
      var c: int = cells[i];
      var r: int = cells[(i + 1) % 12];
      cells[16 + i] = next_cell(l, c, r);
    }
    for (var j: int = 0; j < 12; j += 1) {
      cells[j] = cells[16 + j];
    }
  }
}
glyph("R") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
  compute {
    var live: int = 0;
    var weighted: int = 0;
    var k: int = 0;
    while (k < 12) {
      live += cells[k];
      weighted += cells[k] * (k + 1);
      k += 1;
    }
    cells[30] = live;
    cells[31] = weighted;
    Contour[0].Extremes.Left.ShiftX(cast<px>(weighted % 3));
  }
}
glyph("space") {}
"""

MUK = """\
tokens {
  val stem = 340.funits;
}
glyph("m") {
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
  VerticalPair.Rightmost.AlignToGrid();
  Baseline.AlignToGrid();
  when (ppem) {
    in 9..12 => VerticalPair.Leftmost.Inner.ShiftX(0.5.px);
    in 13..20 => VerticalPair.Leftmost.Inner.ShiftX(0.25.px);
  }
}
glyph("u") {
  VerticalPair.Leftmost.AlignToGrid();
  VerticalPair.Rightmost.AlignToGrid();
  Baseline.AlignToGrid();
}
glyph("k") {
  VerticalPair.Leftmost.AlignToGrid();
  Baseline.AlignToGrid();
}
glyph("space") {}
"""

MODIFY = """\
glyph("R") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
}
glyph("k") {
  VerticalPair.Leftmost.AlignToGrid();
  Baseline.AlignToGrid();
}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')


def main():
    for label, font in (("LiberationSans-Bold", LIB_SANS_BOLD),
                        ("FreeSans", FREESANS)):
        check(f"real font present {label}", font.is_file(), str(font))

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: Rule 110 ------------------
        rule = src("rule110.trs", RULE110)
        rc, out, err = run(["--no-config", rule, "--outline-font",
                            str(LIB_SANS_BOLD), "-o",
                            str(tmp / "rule110.ttf")])
        check("rule110 standalone (Liberation Sans Bold R)",
              rc == 0 and (tmp / "rule110.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "rule110.ttf"))
            check("rule110 glyphs + R instructions + fpgm",
                  f.getGlyphOrder() == [".notdef", "R", "space"]
                  and len(f["glyf"]["R"].program.bytecode) > 0
                  and len(f["fpgm"].program.bytecode) > 0,
                  str(f.getGlyphOrder()))

        # The TH067 that led here must carry the raw_pt form.
        amb = src("amb.tsharp",
                  'glyph("R") { VerticalPair.Leftmost.AlignToGrid();'
                  ' Baseline.AlignToGrid(); }\n')
        rc, out, err = run(["--no-config", amb, "--outline-font",
                            str(LIB_SANS_BOLD), "--check"])
        check("TH067 hint carries unsafe(RawPoints) form",
              rc == 1 and "TH067" in err
              and 'unsafe(RawPoints) glyph("...")' in err
              and "0始まり" in err, err.strip()[:200])

        # --- 2. Hinting: m/u/k, token, ppem bands ---------------
        muk = src("muk.tsharp", MUK)
        rc, out, err = run(["--no-config", muk, "--outline-font",
                            str(LIB_SANS_BOLD), "-o",
                            str(tmp / "muk.ttf")])
        check("m/u/k hinting standalone", rc == 0
              and (tmp / "muk.ttf").is_file(), (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "muk.ttf"))
            check("muk cvt stem token + glyph order",
                  list(f["cvt "].values) == [340]
                  and f.getGlyphOrder()
                  == [".notdef", "m", "u", "k", "space"],
                  str(list(f["cvt "].values)))

        # --- 3. Modify FreeSans R + k ---------------------------
        mod = src("modify.tsharp", MODIFY)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(FREESANS), "-o",
                            str(tmp / "FreeSans-hinted.ttf")])
        check("modify FreeSans R+k", rc == 0
              and (tmp / "FreeSans-hinted.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(FREESANS))
            after = TTFont(str(tmp / "FreeSans-hinted.ttf"))
            check("modify grew R/k instructions, kept glyph count",
                  len(after["glyf"]["R"].program.bytecode)
                  > len(before["glyf"]["R"].program.bytecode)
                  and len(after["glyf"]["k"].program.bytecode)
                  > len(before["glyf"]["k"].program.bytecode)
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs)

        # --- Diagnostic friction --------------------------------
        def diag(name, text, needle, args=()):
            p = src("probe.tsharp", text)
            rc, out, err = run(["--no-config", p, "--check", *args])
            check(name, rc == 1 and needle in err,
                  err.strip()[:240])
            return err

        diag("TH007 hint carries unsafe placement form",
             'glyph("R") { raw_pt(0).AlignToGrid();'
             ' Baseline.AlignToGrid(); }\n',
             'unsafe(RawPoints) glyph("...")',
             ("--outline-font", str(LIB_SANS_BOLD)))
        diag("TH001 misplaced unsafe explained",
             'glyph("R") unsafe(RawPoints) { raw_pt(0).AlignToGrid();'
             ' Baseline.AlignToGrid(); }\n',
             "グリフ宣言の前")
        diag("TH104 ShiftX(1) explains px amount",
             'glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
             ' Baseline.AlignToGrid();'
             ' VerticalPair.Leftmost.Inner.ShiftX(1); }\n',
             "変位量は px 型")
        diag("TH104 ConstrainTo(180) explains token",
             'glyph("H") { VerticalPair.Leftmost.Width'
             '.ConstrainTo(180); Baseline.AlignToGrid(); }\n',
             "ConstrainTo(Tokens.stem)")
        diag("TH010 baseline did-you-mean Baseline",
             'glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
             ' baseline.AlignToGrid(); }\n',
             "`baseline` セレクタはありません")
        diag("TH051 void is not a type",
             "fpgm { fn f(a: int) -> void { return a; } }\n" + H,
             "`void` 型はありません")
        diag("TH021 missing return type explained",
             "fpgm { fn f(a: int) { return a; } }\n"
             "prep { var x: int = f(1); }\n" + H,
             "戻り値型が省略されている")
        diag("TH016 states both arities",
             "fpgm { fn add2(a: int, b: int) -> int"
             " { return a + b; } }\n"
             "prep { var x: int = add2(1); }\n" + H,
             "引数2個の関数ですが、この呼び出しは1個")
        diag("TH042 metrics glyph typo did-you-mean",
             'metrics("Hh") { advance = 1400.funits; }\n' + H,
             "もしかして `H`")
        diag("TH033 kerning glyph typo did-you-mean",
             'kerning { pair("H", "Hh") => -40.funits; }\n' + H,
             "もしかして `H`")
        diag("TH014 Width.AlignToGrid explained",
             'glyph("H") { VerticalPair.Leftmost.Width'
             '.AlignToGrid(); Baseline.AlignToGrid(); }\n',
             "ステムの寸法")
        diag("TH001 x++ explained",
             "prep { var x: int = 0; x++; }\n" + H, "`x += 1;`")
        diag("TH001 and explained",
             "prep { var x: int = 1;"
             " if (x == 1 and x > 0) { x = 2; } }\n" + H,
             "`&&`")
        diag("TH001 when band dash explained",
             'glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
             ' Baseline.AlignToGrid(); when (ppem) {'
             ' in 9-12 => VerticalPair.Leftmost.Inner'
             '.ShiftX(0.5.px); } }\n',
             "in 9..12 =>")
        diag("TH001 tokens.stem lowercase explained",
             "tokens { val stem = 180.funits; }\n"
             'glyph("H") { VerticalPair.Leftmost.Width'
             '.ConstrainTo(tokens.stem);'
             ' Baseline.AlignToGrid(); }\n',
             "`Tokens.<名前>`")
        diag("TH001 tape initializer list explained",
             "tape<int, 4> t = [1, 2, 3, 4];\n" + H,
             "初期値リストは書けません")
        diag("TH001 top-level const explained",
             "const limit: int = 10;\n" + H,
             "トップレベルに const 宣言はありません")

        # JSON carries the same contextual hint.
        p = src("probe.tsharp",
                'glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
                ' Baseline.AlignToGrid();'
                ' VerticalPair.Leftmost.Inner.ShiftX(1); }\n')
        rc, out, err = run(["--no-config", "--format", "json", p,
                            "--check"])
        try:
            entry = json.loads(out)["diagnostics"][0]
        except Exception:
            entry = {}
        check("json context_hint has px amount guidance",
              rc == 1 and entry.get("code") == "TH104"
              and "px 型" in (entry.get("context_hint") or ""),
              str(entry)[:200])

        # Normal-input bytes unchanged (pre-edit baseline hashes).
        for label, args, want in (
                ("hello", ["examples/hello.tsharp"],
                 "9d2643200f39f2b7356ff70b84173395e4befa2e69bff87df"
                 "b8edf9a2f4a2004"),
                ("sieve", ["examples/turing-sieve.trs"],
                 "b066db33e566e7054167b5ba3e54625735ade33e68a0dc03"
                 "9527d5cbe53e2f31")):
            outp = tmp / f"{label}.ttf"
            rc, out, err = run(["--no-config", *args, "-o", str(outp)])
            got = (hashlib.sha256(outp.read_bytes()).hexdigest()
                   if outp.is_file() else "")
            check(f"normal input bytes unchanged {label}",
                  rc == 0 and got == want, got[:16])

    passed = sum(1 for _, ok in RESULTS if ok)
    print(f"test_compiler132_realuse_a: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
