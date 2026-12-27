#!/usr/bin/env python3
"""compiler147 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on examples
different from compiler130-146 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck, Langton's ant, Minsky
machine, abelian sandpile, busy beaver, Tower of Hanoi,
Josephus, KMP, Dijkstra, knapsack, BFS maze, Kruskal,
Levenshtein):

1. Turing-complete play: Mandelbrot escape iterations for
   c = (0,0), (0.5,0.5), (-1.6,0.1), (1,1) in fixed point
   (scale 1000, cap 32; escapes 32/5/6/2, verified against
   an independent Python simulation with truncating
   division), outline borrowed from Liberation Serif Bold
   glyph M.
2. Easier hinting: chess pieces pawn/knight/rook/bishop
   in Noto Sans Symbols2 Regular (UPEM 1000, 2,674 glyphs,
   no fpgm, piece instructions initially empty; contours
   2/5/7/8), a stem token on the pawn
   (VerticalPair.Leftmost.Width, Contour[1] left align
   omitted after a TH068 conflict), ppem bands on the
   knight, via Modify keep-append.
3. Modifying an existing font: FreeSans (UPEM 1000,
   8,536 glyphs) glyphs sun_black_rays (1 contour,
   49->104 bytes) and uni2606 white star (2 contours,
   143->204 bytes), keep-append; glyph count and fpgm
   length (613 bytes) unchanged.

Friction found was diagnostic, not semantic.  Probing the
natural next spellings showed bare/generic or misleading
diagnostics for: complex/Complex declarations (bare
TH001), var z: complex (bare TH051), float x = 0.5
(TH029 pointing at the literal with an add-.px hint),
mandelbrot/escape_time/escapeTime/iterate builtins (bare
TH057), tape fields real/imag/magnitude/escape (bare
TH059), King/Queen/Rook/Bishop/Knight/Pawn/Crown/Base
and Sun/Ray/Star/Cloud/Umbrella/Snowman selectors (sent
to raw_pt), and glyph("white-chess-pawn"/"chess-pawn"/
"white-knight"/"black-chess-knight"/"chess-knight"/
"white-rook"/"black-sun-with-rays"/"sun"/"white-star"/
"black-star"/"cloud"/"umbrella"/"snowman"/
"white-chess-king") (generic TH071).  These tests pin the
diag-catalog fixes; normal-input output bytes are unchanged
(hashes compared against the pre-edit baseline).
Not a GA/freeze/completion declaration.
"""
from __future__ import annotations
import hashlib, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
SERIFB = Path("/usr/share/fonts/truetype/liberation/"
              "LiberationSerif-Bold.ttf")
SYM2 = Path("/usr/share/fonts/truetype/noto/"
            "NotoSansSymbols2-Regular.ttf")
FREESANS = Path("/usr/share/fonts/truetype/freefont/"
                "FreeSans.ttf")
IPA = Path("/usr/share/fonts/opentype/ipafont-gothic/ipagp.ttf")
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, cwd=None):
    r = subprocess.run(CLI + args, capture_output=True, text=True,
                       cwd=cwd or ROOT)
    return r.returncode, r.stdout, r.stderr


MANDEL = """\
// Mandelbrot escape iterations, fixed point scale 1000.
// c pairs at data[2p]/data[2p+1], cap 32 iterations.
tape<int, 16> data;
tape<int, 4> result;
prep {
  data[0]=0; data[1]=0;
  data[2]=500; data[3]=500;
  data[4]=-1600; data[5]=100;
  data[6]=1000; data[7]=1000;
  var p: int = 0;
  while (p < 4) {
    var cx: int = data[p * 2];
    var cy: int = data[p * 2 + 1];
    var x: int = 0;
    var y: int = 0;
    var i: int = 0;
    while (i < 32) {
      if (x * x + y * y > 4000000) { i = 100; }
      if (i < 32) {
        var nx: int = (x * x - y * y) / 1000 + cx;
        y = (2 * x * y) / 1000 + cy;
        x = nx;
        i += 1;
      }
    }
    if (i > 32) { i = i - 100; }
    result[p] = i;
    p += 1;
  }
}
glyph("M") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  compute {
    Contour[0].Extremes.Left.ShiftX(cast<px>(result[3] % 4));
  }
}
glyph("space") {}
"""


def aligns(n):
    return "\n".join(
        f"  Contour[{i}].Extremes.Left.AlignToGrid();\n"
        f"  Contour[{i}].Extremes.Bottom.AlignToGrid();"
        for i in range(n))


CHESS = f"""\
tokens {{
  val stem = 90.funits;
}}
glyph("♙") {{
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
}}
glyph("♘") {{
{aligns(5)}
  when (ppem) {{
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }}
}}
glyph("♖") {{
{aligns(7)}
}}
glyph("♗") {{
{aligns(8)}
}}
"""

MODIFY = f"""\
glyph("☀") {{
{aligns(1)}
}}
glyph("☆") {{
{aligns(2)}
}}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')


def main():
    for label, font in (("LiberationSerif-Bold", SERIFB),
                        ("NotoSansSymbols2", SYM2),
                        ("FreeSans", FREESANS)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent Mandelbrot cross-check (truncating
    # division, matching the int arithmetic above).
    def trunc(a, b):
        q = abs(a) // abs(b)
        return q if (a < 0) == (b < 0) else -q

    def esc(cx, cy, lim=32):
        x = y = i = 0
        while i < lim and x * x + y * y <= 4_000_000:
            nx = trunc(x * x - y * y, 1000) + cx
            y = trunc(2 * x * y, 1000) + cy
            x = nx
            i += 1
        return i

    got = [esc(*p) for p in
           [(0, 0), (500, 500), (-1600, 100), (1000, 1000)]]
    check("Mandelbrot simulation: 32/5/6/2",
          got == [32, 5, 6, 2], str(got))

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: Mandelbrot ----------
        mandel = src("mandel.tsharp", MANDEL)
        rc, out, err = run(["--no-config", mandel,
                            "--outline-font", str(SERIFB),
                            "-o", str(tmp / "mandel.ttf")])
        check("Mandelbrot standalone (Liberation Serif Bold M)",
              rc == 0 and (tmp / "mandel.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "mandel.ttf"))
            check("Mandelbrot glyphs + M instructions + prep",
                  f.getGlyphOrder() == [".notdef", "M", "space"]
                  and len(f["glyf"]["M"].program.bytecode) > 0
                  and len(f["prep"].program.bytecode) > 0,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "mandel.ttf").read_bytes()).hexdigest()
            check("Mandelbrot bytes unchanged from baseline",
                  got == "6189fc7ccb59baa97c3666a2a47cfccab476"
                         "9887318e3e78b7f0809870473cce",
                  got[:16])

        # --- 2. Hinting: chess pieces, token, ppem bands ---
        chess = src("chess.tsharp", CHESS)
        rc, out, err = run(["--no-config", chess,
                            "--input-font", str(SYM2),
                            "-o", str(tmp / "chess.ttf")])
        check("hinting chess pieces (Noto Sans Symbols2)",
              rc == 0 and (tmp / "chess.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(SYM2))
            after = TTFont(str(tmp / "chess.ttf"))
            check("chess cvt stem token + instructions added",
                  list(after["cvt "].values) == [90]
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 2674
                  and [len(after["glyf"][g].program.bytecode)
                       for g in ("uni2659", "uni2658",
                                 "uni2656", "uni2657")]
                  == [80, 193, 91, 97],
                  str(list(after["cvt "].values)))
            got = hashlib.sha256(
                (tmp / "chess.ttf").read_bytes()).hexdigest()
            check("chess bytes unchanged from baseline",
                  got == "fe838fde5125cba14cdc945b183abcd71b50"
                         "eaa8c3dfd2fb1d983035441c3e2f",
                  got[:16])

        # Post names resolve as written (no fix needed).
        p = src("probe.tsharp",
                'glyph("uni2659") {\n' + aligns(2) + "\n}\n"
                'glyph("uni2658") {\n' + aligns(5) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(SYM2)])
        check("uni2659/uni2658 post names resolve",
              rc == 0, (out + err)[:160])
        p = src("probe.tsharp",
                'glyph("sun_black_rays") {\n' + aligns(1)
                + "\n}\n"
                'glyph("uni2606") {\n' + aligns(2) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(FREESANS)])
        check("sun_black_rays/uni2606 post names resolve",
              rc == 0, (out + err)[:160])

        # --- 3. Modify FreeSans sun + white star -----------
        mod = src("modify.tsharp", MODIFY)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(FREESANS), "-o",
                            str(tmp / "modified.ttf")])
        check("modify FreeSans sun+white-star",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(FREESANS))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify grew sun/star, kept glyphs",
                  len(after["glyf"]["sun_black_rays"]
                      .program.bytecode) == 104
                  and len(before["glyf"]["sun_black_rays"]
                          .program.bytecode) == 49
                  and len(after["glyf"]["uni2606"]
                          .program.bytecode) == 204
                  and len(before["glyf"]["uni2606"]
                          .program.bytecode) == 143
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 8536
                  and len(after["fpgm"].program.bytecode)
                  == len(before["fpgm"].program.bytecode)
                  == 613)
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "4fd7780830992e51ff94e1eaccaaf1e6a2c1"
                         "af65aada77072722aa9599b12688",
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
        tape = "tape<int, 16> data;\n"
        diag("TH001 complex decl explained",
             "complex z = 0;\n" + H,
             "`complex` 型はありません。複素数型自体が無く")
        diag("TH001 Complex decl explained",
             "prep { Complex z; }\n" + H,
             "`Complex` 型はありません。複素数型自体が無く")
        diag("TH051 var complex explained",
             "prep { var z: complex = 0; }\n" + H,
             "`complex` 型はありません。複素数は実部と")
        diag("TH029 float decl explained",
             "prep { float x = 0.5; }\n" + H,
             "`float` 型はありません。計算は int")
        diag("TH057 mandelbrot explained",
             "prep { var x: int = mandelbrot(0, 0); }\n" + H,
             "組み込み関数 `mandelbrot` はありません。"
             "反復は while ループで書いてください")
        diag("TH057 escape_time explained",
             "prep { var x: int = escape_time(0, 0); }\n" + H,
             "組み込み関数 `escape_time` はありません")
        diag("TH057 escapeTime explained",
             "prep { var x: int = escapeTime(0, 0); }\n" + H,
             "組み込み関数 `escapeTime` はありません")
        diag("TH057 iterate explained",
             "prep { var x: int = iterate(0, 0); }\n" + H,
             "組み込み関数 `iterate` はありません")
        diag("TH059 real is a fixed-point pair",
             tape + "prep { var x: int = data.real; }\n" + H,
             "tape に `.real` フィールドはありません")
        diag("TH059 imag is a fixed-point pair",
             tape + "prep { var x: int = data.imag; }\n" + H,
             "tape に `.imag` フィールドはありません")
        diag("TH059 magnitude is x*x+y*y",
             tape + "prep { var x: int = data.magnitude; }\n"
             + H, "tape に `.magnitude` フィールドは"
             "ありません")
        diag("TH059 escape is the iteration count",
             tape + "prep { var x: int = data.escape; }\n" + H,
             "tape に `.escape` フィールドはありません")
        for sel, glyph in (("King", "♔"), ("Queen", "♕"),
                           ("Rook", "♖"), ("Bishop", "♗"),
                           ("Knight", "♘"), ("Pawn", "♙"),
                           ("Crown", "♔"), ("Base", "♙")):
            diag(f"TH004 {sel} is contours",
                 f'glyph("{glyph}") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "チェスの駒は冠・台座も含めて輪郭の集まりです",
                 args=outline, absent="raw_pt(n)")
        for sel, glyph in (("Sun", "☀"), ("Ray", "☀"),
                           ("Star", "☆"), ("Cloud", "☁"),
                           ("Umbrella", "☂"),
                           ("Snowman", "☃")):
            diag(f"TH004 {sel} is contours",
                 f'glyph("{glyph}") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "太陽・雲・傘・雪だるま・星は独立した輪郭です",
                 args=outline, absent="raw_pt(n)")
        for name, char, post in (
                ("white-chess-pawn", "♙", "uni2659"),
                ("chess-pawn", "♙", "uni2659"),
                ("white-knight", "♘", "uni2658"),
                ("black-chess-knight", "♞", "uni265E"),
                ("chess-knight", "♘", "uni2658"),
                ("white-rook", "♖", "uni2656"),
                ("black-sun-with-rays", "☀",
                 "sun_black_rays"),
                ("sun", "☀", "sun_black_rays"),
                ("white-star", "☆", "uni2606"),
                ("black-star", "★", "uni2605"),
                ("cloud", "☁", "uni2601"),
                ("umbrella", "☂", "uni2602"),
                ("snowman", "☃", "uni2603"),
                ("white-chess-king", "♔", "uni2654")):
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
