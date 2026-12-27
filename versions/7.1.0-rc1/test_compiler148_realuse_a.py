#!/usr/bin/env python3
"""compiler148 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on examples
different from compiler130-147 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck, Langton's ant, Minsky
machine, abelian sandpile, busy beaver, Tower of Hanoi,
Josephus, KMP, Dijkstra, knapsack, BFS maze, Kruskal,
Levenshtein, Mandelbrot):

1. Turing-complete play: 8-queens by iterative backtracking
   (explicit row index, no recursion; 92 solutions, first
   solution columns [0,4,7,5,2,6,1,3], verified against an
   independent recursive Python simulation), outline
   borrowed from DejaVu Serif Bold glyph Q.
2. Easier hinting: zodiac signs Aries/Taurus/Gemini/Cancer
   in DejaVu Sans (UPEM 2048, 6,253 glyphs, sign
   instructions initially empty; contours 1/2/2/4), a stem
   token on Taurus (VerticalPair.Leftmost.Width), ppem
   bands on Aries, via Modify keep-append.
3. Modifying an existing font: FreeSerif (UPEM 1000,
   13,477 glyphs) glyphs flagblack (1 contour, 61->116
   bytes) and flagwhite (2 contours, 115->176 bytes),
   keep-append; glyph count and fpgm length (613 bytes)
   unchanged.

Friction found was diagnostic, not semantic.  Probing the
natural next spellings showed bare/generic or misleading
diagnostics for: board<int, 8> / Board declarations (bare
TH001), var b: board / var q: queens (bare TH051),
queens/n_queens/solve/backtrack/place/is_safe/conflicts
builtins (bare TH057), tape fields row/column/diagonal/
solutions (bare TH059), Aries/Taurus/Gemini/Cancer/Horn/
Claw/Zodiac and Pole/Flagpole/Banner/Pennant selectors
(sent to raw_pt; Flag on a flag glyph was explained as a
music-note flag), and glyph("aries"/"taurus"/"gemini"/
"cancer"/"zodiac-aries"/"black-flag"/"white-flag"/"flag"/
"flag-black"/"flag-white") (generic TH071).  These tests
pin the diag-catalog fixes; normal-input output bytes are
unchanged (hashes compared against the pre-edit baseline).
Not a GA/freeze/completion declaration.
"""
from __future__ import annotations
import hashlib, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
SERIFB = Path("/usr/share/fonts/truetype/dejavu/"
              "DejaVuSerif-Bold.ttf")
DEJAVU = Path("/usr/share/fonts/truetype/dejavu/"
              "DejaVuSans.ttf")
FREESERIF = Path("/usr/share/fonts/truetype/freefont/"
                 "FreeSerif.ttf")
IPA = Path("/usr/share/fonts/opentype/ipafont-gothic/ipagp.ttf")
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, cwd=None):
    r = subprocess.run(CLI + args, capture_output=True, text=True,
                       cwd=cwd or ROOT)
    return r.returncode, r.stdout, r.stderr


QUEENS = """\
// 8-queens: iterative backtracking, count solutions and
// keep the first solution (column per row) in result.
tape<int, 8> col;
tape<int, 8> result;
tape<int, 2> stats;
prep {
  var row: int = 0;
  var count: int = 0;
  var first: int = 0;
  var guard: int = 0;
  while (row >= 0) {
    if (guard < 100000) {
      guard += 1;
      if (row == 8) {
        count += 1;
        if (first == 0) {
          first = 1;
          var k: int = 0;
          while (k < 8) { result[k] = col[k]; k += 1; }
        }
        row -= 1;
        col[row] += 1;
      }
      if (row < 8) {
        if (col[row] >= 8) {
          col[row] = 0;
          row -= 1;
          if (row >= 0) { col[row] += 1; }
        }
        if (row >= 0) {
          if (col[row] < 8) {
            var ok: int = 1;
            var r: int = 0;
            while (r < row) {
              var d: int = col[row] - col[r];
              if (d < 0) { d = 0 - d; }
              if (col[r] == col[row]) { ok = 0; }
              if (d == row - r) { ok = 0; }
              r += 1;
            }
            if (ok == 1) {
              row += 1;
              if (row < 8) { col[row] = 0; }
            }
            if (ok == 0) { col[row] += 1; }
          }
        }
      }
    }
    if (guard >= 100000) { row = 0 - 1; }
  }
  stats[0] = count;
  stats[1] = guard;
}
glyph("Q") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
  compute {
    Contour[0].Extremes.Left.ShiftX(cast<px>(result[1] % 4));
  }
}
glyph("space") {}
"""


def aligns(n):
    return "\n".join(
        f"  Contour[{i}].Extremes.Left.AlignToGrid();\n"
        f"  Contour[{i}].Extremes.Bottom.AlignToGrid();"
        for i in range(n))


ZODIAC = f"""\
tokens {{
  val stem = 180.funits;
}}
glyph("♈") {{
{aligns(1)}
  when (ppem) {{
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }}
}}
glyph("♉") {{
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
}}
glyph("♊") {{
{aligns(2)}
}}
glyph("♋") {{
{aligns(4)}
}}
"""

MODIFY = f"""\
glyph("⚑") {{
{aligns(1)}
}}
glyph("⚐") {{
{aligns(2)}
}}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')


def main():
    for label, font in (("DejaVuSerif-Bold", SERIFB),
                        ("DejaVuSans", DEJAVU),
                        ("FreeSerif", FREESERIF)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent 8-queens cross-check (recursive, unlike
    # the iterative prep program above).
    sols = []

    def rec(row, col):
        if row == 8:
            sols.append(tuple(col))
            return
        for c in range(8):
            if all(col[r] != c and abs(c - col[r]) != row - r
                   for r in range(row)):
                col.append(c)
                rec(row + 1, col)
                col.pop()

    rec(0, [])
    check("8-queens simulation: 92 solutions, first "
          "[0,4,7,5,2,6,1,3]",
          len(sols) == 92
          and sols[0] == (0, 4, 7, 5, 2, 6, 1, 3),
          f"{len(sols)} {sols[0] if sols else None}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: 8-queens -------------
        queens = src("queens.tsharp", QUEENS)
        rc, out, err = run(["--no-config", queens,
                            "--outline-font", str(SERIFB),
                            "-o", str(tmp / "queens.ttf")])
        check("8-queens standalone (DejaVu Serif Bold Q)",
              rc == 0 and (tmp / "queens.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "queens.ttf"))
            check("8-queens glyphs + Q instructions + prep",
                  f.getGlyphOrder() == [".notdef", "Q", "space"]
                  and len(f["glyf"]["Q"].program.bytecode)
                  == 114
                  and len(f["prep"].program.bytecode) > 0,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "queens.ttf").read_bytes()).hexdigest()
            check("8-queens bytes unchanged from baseline",
                  got == "5a01956a45ad8d560d2322ce5e9665d65"
                         "de90c49568d235e78d4f08cd68d6221",
                  got[:16])

        # --- 2. Hinting: zodiac signs, token, ppem bands ---
        zodiac = src("zodiac.tsharp", ZODIAC)
        rc, out, err = run(["--no-config", zodiac,
                            "--input-font", str(DEJAVU),
                            "-o", str(tmp / "zodiac.ttf")])
        check("hinting zodiac signs (DejaVu Sans)",
              rc == 0 and (tmp / "zodiac.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(DEJAVU))
            after = TTFont(str(tmp / "zodiac.ttf"))
            check("zodiac cvt stem token + instructions added",
                  len(after["cvt "].values)
                  == len(before["cvt "].values) + 1 == 256
                  and list(after["cvt "].values)[-1] == 180
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 6253
                  and [len(after["glyf"][g].program.bytecode)
                       for g in ("uni2648", "uni2649",
                                 "uni264A", "uni264B")]
                  == [169, 80, 61, 73],
                  str(list(after["cvt "].values)[-3:]))
            got = hashlib.sha256(
                (tmp / "zodiac.ttf").read_bytes()).hexdigest()
            check("zodiac bytes unchanged from baseline",
                  got == "5845e2c6592659e671ebdb7072ddd416"
                         "30ddcbcacddd0ecea17286f4831ea3cf",
                  got[:16])

        # Post names resolve as written (no fix needed).
        p = src("probe.tsharp",
                'glyph("uni2648") {\n' + aligns(1) + "\n}\n"
                'glyph("uni2649") {\n' + aligns(2) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(DEJAVU)])
        check("uni2648/uni2649 post names resolve",
              rc == 0, (out + err)[:160])
        p = src("probe.tsharp",
                'glyph("flagblack") {\n' + aligns(1)
                + "\n}\n"
                'glyph("flagwhite") {\n' + aligns(2) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(FREESERIF)])
        check("flagblack/flagwhite post names resolve",
              rc == 0, (out + err)[:160])

        # --- 3. Modify FreeSerif black/white flags ---------
        mod = src("modify.tsharp", MODIFY)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(FREESERIF), "-o",
                            str(tmp / "modified.ttf")])
        check("modify FreeSerif black+white flags",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(FREESERIF))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify grew flags, kept glyphs",
                  len(after["glyf"]["flagblack"]
                      .program.bytecode) == 116
                  and len(before["glyf"]["flagblack"]
                          .program.bytecode) == 61
                  and len(after["glyf"]["flagwhite"]
                          .program.bytecode) == 176
                  and len(before["glyf"]["flagwhite"]
                          .program.bytecode) == 115
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 13477
                  and len(after["fpgm"].program.bytecode)
                  == len(before["fpgm"].program.bytecode)
                  == 613)
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "c53fc7e11776ddbdedbfc551910e7e15"
                         "cefe2259ede9ed2c8daf461b937e9582",
                  got[:16])

        # --- Diagnostic friction ----------------------------
        def diag(name, text, needle, args=(), absent=None):
            p = src("probe.tsharp", text)
            rc, out, err = run(["--no-config", p, "--check",
                                *args])
            check(name, rc == 1 and needle in err
                  and (absent is None or absent not in err),
                  err.strip()[:240])
            return err

        outline = ("--outline-font", str(IPA))
        tape = "tape<int, 8> col;\n"
        diag("TH001 board decl explained",
             "board<int, 8> col;\n" + H,
             "`board` 型はありません。盤面型自体が無く")
        diag("TH001 Board decl explained",
             "prep { Board board; }\n" + H,
             "`Board` 型はありません。盤面型自体が無く")
        diag("TH051 var board explained",
             "prep { var b: board = 0; }\n" + H,
             "`board` 型はありません。盤面は行ごとの")
        diag("TH051 var queens explained",
             "prep { var q: queens = 0; }\n" + H,
             "`queens` 型はありません。盤面は行ごとの")
        for fn in ("queens", "n_queens", "solve", "backtrack",
                   "place", "is_safe", "conflicts"):
            diag(f"TH057 {fn} explained",
                 f"prep {{ var x: int = {fn}(8); }}\n" + H,
                 f"組み込み関数 `{fn}` はありません。"
                 "探索は while ループで書いてください")
        for field in ("row", "column", "diagonal",
                      "solutions"):
            diag(f"TH059 {field} is a tape element",
                 tape + f"prep {{ var x: int = col.{field}; }}"
                 "\n" + H,
                 f"tape に `.{field}` フィールドはありません")
        for sel, glyph in (("Aries", "♈"), ("Taurus", "♉"),
                           ("Gemini", "♊"), ("Cancer", "♋"),
                           ("Horn", "♈"), ("Claw", "♋"),
                           ("Zodiac", "♈")):
            diag(f"TH004 {sel} is contours",
                 f'glyph("{glyph}") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "黄道十二宮の記号は角・はさみも含めて"
                 "輪郭の集まりです",
                 args=outline, absent="raw_pt(n)")
        for sel, glyph in (("Pole", "⚑"), ("Flagpole", "⚑"),
                           ("Banner", "⚑"),
                           ("Pennant", "⚑"), ("Flag", "⚑")):
            diag(f"TH004 {sel} is contours",
                 f'glyph("{glyph}") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "旗は竿も布も輪郭の集まりです",
                 args=outline, absent="raw_pt(n)")
        for name, char, post in (
                ("aries", "♈", "uni2648"),
                ("taurus", "♉", "uni2649"),
                ("gemini", "♊", "uni264A"),
                ("cancer", "♋", "uni264B"),
                ("zodiac-aries", "♈", "uni2648"),
                ("black-flag", "⚑", "flagblack"),
                ("white-flag", "⚐", "flagwhite"),
                ("flag", "⚑", "flagblack"),
                ("flag-black", "⚑", "flagblack"),
                ("flag-white", "⚐", "flagwhite")):
            diag(f"TH071 {name} decoded",
                 f'glyph("{name}") {{ ' + ONE + " }\n",
                 f'`{name}` というグリフ名は解決されません。'
                 f'{char} なら glyph("{char}") か post 名 '
                 f'glyph("{post}")', args=outline)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
