#!/usr/bin/env python3
"""compiler131 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on fonts/examples
different from compiler130 (which used DejaVu Sans/Serif, fib+
Collatz, one-axis TH002, modify-capitals):

1. Turing-complete play: bubble sort on a tape + weighted
   checksum driving a displacement, outline borrowed from
   Liberation Serif glyph E.
2. Easier hinting: lowercase n/x plus curved zero from
   Liberation Serif, token stem width, ppem bands, and
   per-contour Contour[i].Extremes anchors for zero.
3. Modifying an existing font: Noto Sans (UPEM 1000) glyph n
   through a discovered truesharp.toml, plus replace-mode
   --list-references enumeration.

Friction found was diagnostic, not semantic: TH002 said "add the
missing axis" for a zero that already had both axes (the inner
counter contour was the unconstrained one), TH051 suggested
`px` for the variable name `x` instead of `int` for `integr`,
typo'd variable/function/token names got no did-you-mean even
with the declaration in the same source, TH001 gave no hint for
single quotes / `if (x = 1)` / a missing semicolon reported at
the next statement, the caret drifted left after tabs and
wide (Japanese) characters, and CFF/TTC TH070 had no next step.
These tests pin the CLI/diag-catalog fixes; normal-input output
bytes are unchanged (hashes compared in the report).
Not a GA/freeze/completion declaration.
"""
from __future__ import annotations
import json, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
LIB_SERIF = Path(
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf")
NOTO_SANS = Path("/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf")
LOMA_OTF = Path("/usr/share/fonts/opentype/tlwg/Loma.otf")
NOTO_TTC = Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, cwd=None):
    r = subprocess.run(CLI + args, capture_output=True, text=True,
                       cwd=cwd or ROOT)
    return r.returncode, r.stdout, r.stderr


SORT = """\
// Bubble-sort 8 values on a tape; weighted checksum moves E.
tape<int, 16> a;
fpgm {
  fn swap_if_needed(idx: int) -> int {
    if (a[idx] > a[idx + 1]) {
      var tmp: int = a[idx];
      a[idx] = a[idx + 1];
      a[idx + 1] = tmp;
      return 1;
    }
    return 0;
  }
}
prep {
  a[0] = 42; a[1] = 7; a[2] = 19; a[3] = 73;
  a[4] = 3; a[5] = 58; a[6] = 26; a[7] = 11;
  for (var pass_no: int = 0; pass_no < 7; pass_no += 1) {
    for (var j: int = 0; j < 7; j += 1) {
      a[15] += swap_if_needed(j);
    }
  }
}
glyph("E") {
  VerticalPair.Leftmost.AlignToGrid();
  Baseline.AlignToGrid();
  compute {
    var checksum: int = 0;
    var k: int = 0;
    while (k < 8) {
      checksum += a[k] * (k + 1);
      k += 1;
    }
    a[14] = checksum;
    VerticalPair.Leftmost.Inner.ShiftX(cast<px>(checksum % 2));
  }
}
glyph("space") {}
"""

LOWER = """\
tokens {
  val stem = 180.funits;
}
glyph("n") {
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
  VerticalPair.Rightmost.AlignToGrid();
  Baseline.AlignToGrid();
  when (ppem) {
    in 9..12 => VerticalPair.Leftmost.Inner.ShiftX(0.5.px);
    in 13..18 => VerticalPair.Leftmost.Inner.ShiftX(0.25.px);
  }
}
glyph("x") {
  VerticalPair.Leftmost.AlignToGrid();
  Baseline.AlignToGrid();
}
glyph("zero") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
}
glyph("space") {}
"""


def main():
    for label, font in (("LiberationSerif", LIB_SERIF),
                        ("NotoSans", NOTO_SANS)):
        check(f"real font present {label}", font.is_file(), str(font))

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: sort + checksum -----------
        sort = src("sort.trs", SORT)
        rc, out, err = run(["--no-config", sort, "--outline-font",
                            str(LIB_SERIF), "-o",
                            str(tmp / "sort.ttf")])
        check("bubble sort standalone (Liberation Serif E)",
              rc == 0 and (tmp / "sort.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "sort.ttf"))
            check("sort output glyphs + E instructions",
                  f.getGlyphOrder() == [".notdef", "E", "space"]
                  and len(f["glyf"]["E"].program.bytecode) > 0,
                  str(f.getGlyphOrder()))

        # --- 2. Hinting: n/x/zero, token, ppem bands ------------
        lower = src("lower.tsharp", LOWER)
        rc, out, err = run(["--no-config", lower, "--outline-font",
                            str(LIB_SERIF), "-o",
                            str(tmp / "lower.ttf")])
        check("lowercase+zero hinting standalone", rc == 0
              and (tmp / "lower.ttf").is_file(), (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "lower.ttf"))
            check("lower cvt stem token + zero contours",
                  list(f["cvt "].values) == [180]
                  and f["glyf"]["zero"].numberOfContours == 2,
                  str(list(f["cvt "].values)))

        # The TH002 that led here: zero with both axes already.
        zero = src("zero.tsharp",
                   'glyph("zero") { VerticalPair.Leftmost.AlignToGrid();'
                   ' Baseline.AlignToGrid(); }\n')
        rc, out, err = run(["--no-config", zero, "--outline-font",
                            str(LIB_SERIF), "--check"])
        check("TH002 explains per-contour anchors + unsafe form",
              rc == 1 and "TH002" in err and "X軸・Y軸" in err
              and "輪郭ごと" in err
              and "Contour[i].Extremes.Left" in err
              and 'unsafe(IgnoreDof) glyph("...")' in err,
              err.strip()[:200])

        # --- 3. Modify via discovered config + list-references --
        proj = tmp / "proj"
        (proj / "fonts").mkdir(parents=True)
        (proj / "fonts" / "NotoSans-Regular.ttf").write_bytes(
            NOTO_SANS.read_bytes())
        (proj / "hint-n.tsharp").write_text(
            'glyph("n") {\n'
            '  VerticalPair.Leftmost.AlignToGrid();\n'
            '  VerticalPair.Rightmost.AlignToGrid();\n'
            '  Baseline.AlignToGrid();\n}\n', encoding="utf-8")
        (proj / "truesharp.toml").write_text(
            '[modify]\n'
            'input = "fonts/NotoSans-Regular.ttf"\n'
            'output = "build/NotoSans-hinted.ttf"\n'
            'mode = "keep-append"\n', encoding="utf-8")
        rc, out, err = run(["hint-n.tsharp"], cwd=proj)
        hinted = proj / "build" / "NotoSans-hinted.ttf"
        check("modify Noto Sans n via config", rc == 0
              and hinted.is_file(), (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(NOTO_SANS))
            after = TTFont(str(hinted))
            check("modify grew n instructions, kept glyph count",
                  len(after["glyf"]["n"].program.bytecode)
                  > len(before["glyf"]["n"].program.bytecode)
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs)
        rc, out, err = run(
            ["--no-config", str(proj / "hint-n.tsharp"),
             "--input-font", str(NOTO_SANS), "--mode", "replace",
             "--list-references"])
        check("replace --list-references enumerates orphans",
              rc == 1 and "orphan references:" in out
              and "[[modify.glyphs]]" in out, out[:160])

        # --- Diagnostic friction --------------------------------
        def diag(name, text, needle, args=()):
            p = src("probe.tsharp", text)
            rc, out, err = run(["--no-config", p, "--check", *args])
            check(name, rc == 1 and needle in err,
                  err.strip()[:240])
            return err

        diag("TH010 var typo did-you-mean from own declaration",
             "prep {\n  var count: int = 1;\n  cuont = 2;\n}\n"
             'glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
             ' Baseline.AlignToGrid(); }\n',
             "もしかして `count`")
        diag("TH057 fn typo did-you-mean from own declaration",
             "fpgm { fn double_it(p: int) -> int { return p*2; } }\n"
             "prep { var x: int = doubleit(2); }\n"
             'glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
             ' Baseline.AlignToGrid(); }\n',
             "もしかして `double_it`")
        diag("TH005 token typo did-you-mean from own declaration",
             "tokens { val stem = 180.funits; }\n"
             'glyph("H") {\n'
             "  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stme);\n"
             "  Baseline.AlignToGrid(); }\n",
             "もしかして `stem`")
        err = diag("TH051 type typo suggests int, not px for x",
                   "prep { var x: integr = 1; }\n"
                   'glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
                   ' Baseline.AlignToGrid(); }\n',
                   "`integr` は既知の型ではありません。もしかして `int`")
        check("TH051 no longer suggests px", "もしかして `px`" not in err)
        diag("TH001 single quotes explained",
             "glyph('H') { VerticalPair.Leftmost.AlignToGrid();"
             " Baseline.AlignToGrid(); }\n",
             "二重引用符")
        diag("TH001 if (x = 1) explained as ==",
             "prep { var x: int = 1; if (x = 1) { x = 2; } }\n"
             'glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
             ' Baseline.AlignToGrid(); }\n',
             "等値比較は `==`")
        diag("TH001 missing semicolon points at previous line",
             'glyph("H") {\n'
             "  VerticalPair.Leftmost.AlignToGrid()\n"
             "  Baseline.AlignToGrid();\n}\n",
             "直前行の末尾にセミコロン")

        # Caret alignment: tab indent and wide characters.
        err = diag("tab-indented source still diagnoses",
                   'glyph("H") {\n'
                   "\tVerticalPair.Leftmost.AlignToGrid()\n"
                   "\tBaseline.AlignToGrid();\n}\n",
                   "TH001")
        check("caret under Baseline after tab (8 cells)",
              "\n        ^\n" in err, repr(err[:200]))
        err = diag("wide-char comment still diagnoses",
                   'glyph("H") { /* あいう */ Nope.AlignToGrid();'
                   ' Baseline.AlignToGrid(); }\n',
                   "TH004")
        caret = next((ln for ln in err.splitlines()
                      if ln.strip() == "^"), "")
        check("caret shifted by wide chars (28 cells)",
              caret == " " * 28 + "^", repr(caret))

        # JSON carries the same contextual hint.
        p = src("probe.tsharp",
                "prep {\n  var count: int = 1;\n  cuont = 2;\n}\n"
                'glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
                ' Baseline.AlignToGrid(); }\n')
        rc, out, err = run(["--no-config", "--format", "json", p,
                            "--check"])
        try:
            entry = json.loads(out)["diagnostics"][0]
        except Exception:
            entry = {}
        check("json context_hint has did-you-mean + position",
              rc == 1 and entry.get("line") == 3
              and entry.get("column") == 3
              and "count" in (entry.get("context_hint") or ""),
              str(entry)[:200])

        # Unsupported containers get a next step (TH070).
        for label, font, needle in (
                ("CFF otf", LOMA_OTF, "glyf 輪郭"),
                ("TTC", NOTO_TTC, "単体 TrueType")):
            if not font.is_file():
                check(f"TH070 {label} hint (font present)", False,
                      str(font))
                continue
            rc, out, err = run(
                ["--no-config", str(ROOT / "examples/hint-H.tsharp"),
                 "--input-font", str(font), "--check"])
            check(f"TH070 {label} contextual hint",
                  rc == 1 and "TH070" in err and needle in err,
                  err.strip()[:200])

        # Glyph name with trailing space is called out.
        p = src("probe.tsharp",
                'glyph("H ") { VerticalPair.Leftmost.AlignToGrid();'
                ' Baseline.AlignToGrid(); }\n')
        rc, out, err = run(["--no-config", p, "--input-font",
                            str(NOTO_SANS), "--check"])
        check("TH071 trailing-space glyph name explained",
              rc == 1 and "TH071" in err and "空白" in err,
              err.strip()[:200])

    passed = sum(1 for _, ok in RESULTS if ok)
    print(f"test_compiler131_realuse_a: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
