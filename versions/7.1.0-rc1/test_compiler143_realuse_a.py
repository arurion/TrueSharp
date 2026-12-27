#!/usr/bin/env python3
"""compiler143 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on fonts/examples
different from compiler130-142 (fib+Collatz, bubble sort, Rule 110,
Game of Life, Brainfuck, Langton's ant, Minsky machine, abelian
sandpile, busy beaver, Tower of Hanoi, Josephus, KMP, Dijkstra;
DejaVu/Liberation/Free/Noto Sans+Serif Regular/cmr10/cmmi10/
msam10/msbm10/cmsy10/OpenSymbol/eufm10 faces already used there):

1. Turing-complete play: 0/1 knapsack, items (w,v) (2,3) (3,4)
   (4,6) (5,7) (6,8), capacity 10, DP table flattened onto a
   tape (optimum 14 from items 3+4, verified against an
   independent brute-force Python simulation), outline borrowed
   from esint10 glyph "!" (varoiint, 4 contours; esint10's
   "space" is dispfint with a contour, so no empty space glyph
   is declared).
2. Easier hinting: lessequal/greaterequal/notequal/infinity
   from DejaVu Sans Mono Bold (2/2/1/3 contours), a stem token
   on lessequal, ppem bands on infinity.
   HorizontalBar.Middle does not exist on lessequal (TH004);
   VerticalPair.Leftmost.Width does.
3. Modifying an existing font: Noto Sans Mono Regular (UPEM
   1000, 3,787 glyphs) glyphs radical and multiply,
   keep-append.

Friction found was diagnostic, not semantic.  Probing the
natural next spellings showed bare/generic or misleading
diagnostics for: Math.max/Math.min, range(), dp[i][c]
two-dimensional indexing, tape record fields data.weight
(did-you-meaned to Height) / data.value,
LessEqual/NotEqual/Infinity/Angle/Radical/SquareRoot/Times/
Multiply selectors (sent to raw_pt), and glyph("less-equal"/
"leq"/"<="/"greater-equal"/"geq"/"not-equal"/"neq"/"inf"/
"infinity-sign"/"sqrt"/"root"/"times"/"multiply-sign").
These tests pin the diag-catalog fixes; normal-input output
bytes are unchanged (hashes compared against the pre-edit
baseline).  Not a GA/freeze/completion declaration.
"""
from __future__ import annotations
import hashlib, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
ESINT = Path("/usr/share/fonts/truetype/lyx/esint10.ttf")
MONO_BOLD = Path("/usr/share/fonts/truetype/dejavu/"
                 "DejaVuSansMono-Bold.ttf")
NOTO_MONO = Path("/usr/share/fonts/truetype/noto/"
                 "NotoSansMono-Regular.ttf")
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, cwd=None):
    r = subprocess.run(CLI + args, capture_output=True, text=True,
                       cwd=cwd or ROOT)
    return r.returncode, r.stdout, r.stderr


KNAPSACK = """\
// 0/1 knapsack: items (w,v) (2,3) (3,4) (4,6) (5,7) (6,8),
// capacity 10. DP table dp[i][c] flattened as data[i*11+c].
tape<int, 128> data;
tape<int, 4> result;
prep {
  var i: int = 0;
  while (i < 128) { data[i] = 0; i += 1; }
  data[100]=2; data[101]=3; data[102]=4; data[103]=5; data[104]=6;
  data[110]=3; data[111]=4; data[112]=6; data[113]=7; data[114]=8;
  i = 1;
  while (i <= 5) {
    var c: int = 0;
    while (c <= 10) {
      var skip: int = data[(i-1)*11+c];
      var take: int = 0 - 1;
      if (data[99+i] <= c) {
        take = data[(i-1)*11 + c - data[99+i]] + data[109+i];
      }
      if (take > skip) { data[i*11+c] = take; }
      else { data[i*11+c] = skip; }
      c += 1;
    }
    i += 1;
  }
  result[0] = data[5*11+10];
  result[1] = data[5*11+7];
  result[2] = data[3*11+10];
}
glyph("!") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
  Contour[2].Extremes.Left.AlignToGrid();
  Contour[2].Extremes.Bottom.AlignToGrid();
  Contour[3].Extremes.Left.AlignToGrid();
  Contour[3].Extremes.Bottom.AlignToGrid();
  compute {
    Contour[0].Extremes.Left.ShiftX(cast<px>(result[0] % 4));
  }
}
"""

HINT = """\
tokens {
  val stem = 260.funits;
}
glyph("≤") {
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
}
glyph("≥") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
}
glyph("≠") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
}
glyph("∞") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
  Contour[2].Extremes.Left.AlignToGrid();
  Contour[2].Extremes.Bottom.AlignToGrid();
  when (ppem) {
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }
}
glyph("space") {}
"""

MODIFY = """\
glyph("√") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
}
glyph("×") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')
TWO = (ONE + ' Contour[1].Extremes.Left.AlignToGrid();'
       ' Contour[1].Extremes.Bottom.AlignToGrid();')
THREE = (TWO + ' Contour[2].Extremes.Left.AlignToGrid();'
         ' Contour[2].Extremes.Bottom.AlignToGrid();')


def main():
    for label, font in (("esint10", ESINT),
                        ("DejaVuSansMono-Bold", MONO_BOLD),
                        ("NotoSansMono-Regular", NOTO_MONO)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent knapsack brute force + DP cross-check.
    items = [(2, 3), (3, 4), (4, 6), (5, 7), (6, 8)]
    best = max(sum(v for w, v in s)
               for mask in range(32)
               for s in [[items[i] for i in range(5)
                          if mask >> i & 1]]
               if sum(w for w, v in s) <= 10)
    dp = [[0] * 11 for _ in range(6)]
    for i, (w, v) in enumerate(items, 1):
        for c in range(11):
            dp[i][c] = dp[i - 1][c]
            if w <= c:
                dp[i][c] = max(dp[i][c], dp[i - 1][c - w] + v)
    check("knapsack simulation: optimum 14, dp[5][7]=10, "
          "dp[3][10]=13",
          best == 14 and dp[5][10] == 14 and dp[5][7] == 10
          and dp[3][10] == 13,
          f"best={best} dp5={dp[5]}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: knapsack DP ----------
        k_src = src("knapsack.trs", KNAPSACK)
        rc, out, err = run(["--no-config", k_src,
                            "--outline-font", str(ESINT),
                            "-o", str(tmp / "knapsack.ttf")])
        check("knapsack standalone (esint10 !)",
              rc == 0 and (tmp / "knapsack.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "knapsack.ttf"))
            check("knapsack glyphs + ! instructions + prep",
                  f.getGlyphOrder() == [".notdef", "!"]
                  and len(f["glyf"]["!"].program.bytecode) > 0
                  and len(f["prep"].program.bytecode) > 0,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "knapsack.ttf").read_bytes()).hexdigest()
            check("knapsack bytes unchanged from baseline",
                  got == "ebb4e21e08ddf97c0c3c67785c1ab676e33a"
                         "f4f921990951cf6a65da206f4597", got[:16])

        # --- 2. Hinting: ≤ ≥ ≠ ∞, token, ppem bands ----------
        hint = src("hint.tsharp", HINT)
        rc, out, err = run(["--no-config", hint,
                            "--outline-font", str(MONO_BOLD),
                            "-o", str(tmp / "hint.ttf")])
        check("hinting standalone (DejaVu Sans Mono Bold)",
              rc == 0 and (tmp / "hint.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "hint.ttf"))
            check("hint cvt stem token + glyph order",
                  list(f["cvt "].values) == [260]
                  and f.getGlyphOrder()
                  == [".notdef", "uni2264", "uni2265",
                      "uni2260", "uni221E", "space"],
                  str(list(f["cvt "].values)))
            got = hashlib.sha256(
                (tmp / "hint.ttf").read_bytes()).hexdigest()
            check("hint bytes unchanged from baseline",
                  got == "e38f36e9e91216f8f6575f8ca057485c6176"
                         "b61351e7757ec3730066142d8127", got[:16])

        # Post names resolve as written (no fix needed).
        p = src("probe.tsharp",
                'glyph("lessequal") { ' + TWO + ' }\n'
                'glyph("greaterequal") { ' + TWO + ' }\n'
                'glyph("notequal") { ' + ONE + ' }\n'
                'glyph("infinity") { ' + THREE + ' }\n'
                'glyph("space") {}\n')
        rc, out, err = run(["--no-config", p, "--check",
                            "--outline-font", str(MONO_BOLD)])
        check("lessequal/greaterequal/notequal/infinity post "
              "names resolve", rc == 0, (out + err)[:160])

        # --- 3. Modify Noto Sans Mono radical/multiply ------
        mod = src("modify.tsharp", MODIFY)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(NOTO_MONO), "-o",
                            str(tmp / "modified.ttf")])
        check("modify Noto Sans Mono radical+multiply",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(NOTO_MONO))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify grew radical/multiply, kept glyphs",
                  len(after["glyf"]["radical"].program.bytecode)
                  > len(before["glyf"]["radical"]
                        .program.bytecode)
                  and len(after["glyf"]["multiply"]
                          .program.bytecode)
                  > len(before["glyf"]["multiply"]
                        .program.bytecode)
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 3787
                  and len(after["fpgm"].program.bytecode)
                  == len(before["fpgm"].program.bytecode))
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "2e46188be902527b96bdb2efc13b335c11f05"
                         "3ea0da2820f53ba18c922315d59", got[:16])

        # --- Diagnostic friction ----------------------------
        def diag(name, text, needle, args=(), absent=None):
            p = src("probe.tsharp", text)
            rc, out, err = run(["--no-config", p, "--check",
                                *args])
            check(name, rc == 1 and needle in err
                  and (absent is None or absent not in err),
                  err.strip()[:240])
            return err

        outline = ("--outline-font", str(MONO_BOLD))
        tape = "tape<int, 128> data;\n"
        diag("TH010 Math.max explained",
             tape + "prep { var x: int = Math.max(1, 2); }\n"
             + H, "`Math.max` はありません（名前空間は無く")
        diag("TH010 Math.min explained",
             tape + "prep { var x: int = Math.min(1, 2); }\n"
             + H, "`Math.min` はありません（名前空間は無く")
        diag("TH057 range explained",
             tape + "prep { var x: int = range(5); }\n" + H,
             "組み込み関数 `range` はありません")
        diag("TH066 dp[i][c] is flattening",
             tape + "prep { var x: int = data[1][2]; }\n" + H,
             "2次元インデックス `dp[i][c]` はありません。"
             "1次元 tape を平坦化")
        diag("TH059 data.weight is not Height",
             tape + "prep { var x: int = data.weight; }\n" + H,
             "tape に `.weight` フィールドはありません",
             absent="もしかして `Height`")
        diag("TH059 data.value explained",
             tape + "prep { var x: int = data.value; }\n" + H,
             "tape に `.value` フィールドはありません")
        diag("TH004 LessEqual is contours",
             'glyph("≤") { LessEqual.AlignToGrid(); ' + TWO
             + " }\n", "`LessEqual` セレクタはありません。"
             "不等号の山形も下の横棒も独立した輪郭です",
             args=outline, absent="raw_pt(n)")
        diag("TH004 GreaterEqual is contours",
             'glyph("≥") { GreaterEqual.AlignToGrid(); ' + TWO
             + " }\n", "`GreaterEqual` セレクタはありません",
             args=outline, absent="raw_pt(n)")
        diag("TH004 NotEqual is contours",
             'glyph("≠") { NotEqual.AlignToGrid(); ' + ONE
             + " }\n", "等号の横棒も斜線も独立した輪郭です",
             args=outline, absent="raw_pt(n)")
        diag("TH004 Infinity is contours",
             'glyph("∞") { Infinity.AlignToGrid(); ' + THREE
             + " }\n", "無限大の左右の輪も内側のカウンター"
             "も独立した輪郭です",
             args=outline, absent="raw_pt(n)")
        diag("TH004 Angle is contours",
             'glyph("≤") { Angle.AlignToGrid(); ' + TWO + " }\n",
             "`Angle` セレクタはありません",
             args=outline, absent="raw_pt(n)")
        diag("TH004 Radical is contours",
             'glyph("√") { Radical.AlignToGrid(); ' + ONE
             + " }\n", "`Radical` セレクタはありません。"
             "根号の各部は独立した輪郭です",
             args=outline, absent="raw_pt(n)")
        diag("TH004 SquareRoot is contours",
             'glyph("√") { SquareRoot.AlignToGrid(); ' + ONE
             + " }\n", "`SquareRoot` セレクタはありません",
             args=outline, absent="raw_pt(n)")
        diag("TH004 Times is contours",
             'glyph("×") { Times.AlignToGrid(); ' + ONE + " }\n",
             "乗算記号の斜線は独立した輪郭です",
             args=outline, absent="raw_pt(n)")
        diag("TH004 Multiply is contours",
             'glyph("×") { Multiply.AlignToGrid(); ' + ONE
             + " }\n", "`Multiply` セレクタはありません",
             args=outline, absent="raw_pt(n)")
        diag("TH071 less-equal decoded",
             'glyph("less-equal") { ' + TWO + " }\n",
             '`less-equal` というグリフ名は解決されません。'
             '≤ なら glyph("≤") か post 名 '
             'glyph("lessequal")', args=outline)
        diag("TH071 leq decoded",
             'glyph("leq") { ' + TWO + " }\n",
             '`leq` というグリフ名は解決されません。'
             '≤ なら glyph("≤") か post 名 '
             'glyph("lessequal")', args=outline)
        diag("TH071 <= decoded",
             'glyph("<=") { ' + TWO + " }\n",
             '`<=` というグリフ名は解決されません。'
             '≤ なら glyph("≤") か post 名 '
             'glyph("lessequal")', args=outline)
        diag("TH071 greater-equal decoded",
             'glyph("greater-equal") { ' + TWO + " }\n",
             '`greater-equal` というグリフ名は解決され'
             'ません。≥ なら glyph("≥") か post 名 '
             'glyph("greaterequal")', args=outline)
        diag("TH071 geq decoded",
             'glyph("geq") { ' + TWO + " }\n",
             '`geq` というグリフ名は解決されません。'
             '≥ なら glyph("≥") か post 名 '
             'glyph("greaterequal")', args=outline)
        diag("TH071 not-equal decoded",
             'glyph("not-equal") { ' + ONE + " }\n",
             '`not-equal` というグリフ名は解決されません。'
             '≠ なら glyph("≠") か post 名 '
             'glyph("notequal")', args=outline)
        diag("TH071 neq decoded",
             'glyph("neq") { ' + ONE + " }\n",
             '`neq` というグリフ名は解決されません。'
             '≠ なら glyph("≠") か post 名 '
             'glyph("notequal")', args=outline)
        diag("TH071 inf decoded",
             'glyph("inf") { ' + THREE + " }\n",
             '`inf` というグリフ名は解決されません。'
             '∞ なら glyph("∞") か post 名 '
             'glyph("infinity")', args=outline)
        diag("TH071 infinity-sign decoded",
             'glyph("infinity-sign") { ' + THREE + " }\n",
             '`infinity-sign` というグリフ名は解決され'
             'ません。∞ なら glyph("∞") か post 名 '
             'glyph("infinity")', args=outline)
        diag("TH071 sqrt decoded",
             'glyph("sqrt") { ' + ONE + " }\n",
             '`sqrt` というグリフ名は解決されません。'
             '√ なら glyph("√") か post 名 '
             'glyph("radical")', args=outline)
        diag("TH071 root decoded",
             'glyph("root") { ' + ONE + " }\n",
             '`root` というグリフ名は解決されません。'
             '√ なら glyph("√") か post 名 '
             'glyph("radical")', args=outline)
        diag("TH071 times decoded",
             'glyph("times") { ' + ONE + " }\n",
             '`times` というグリフ名は解決されません。'
             '× なら glyph("×") か post 名 '
             'glyph("multiply")', args=outline)
        diag("TH071 multiply-sign decoded",
             'glyph("multiply-sign") { ' + ONE + " }\n",
             '`multiply-sign` というグリフ名は解決され'
             'ません。× なら glyph("×") か post 名 '
             'glyph("multiply")', args=outline)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
