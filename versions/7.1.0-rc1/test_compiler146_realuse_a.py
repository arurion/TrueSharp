#!/usr/bin/env python3
"""compiler146 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on examples
different from compiler130-145 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck, Langton's ant, Minsky
machine, abelian sandpile, busy beaver, Tower of Hanoi,
Josephus, KMP, Dijkstra, knapsack, BFS maze, Kruskal):

1. Turing-complete play: Levenshtein edit distance
   kitten -> sitting (DP table flattened to a 7x8 tape,
   strings as int code sections; distance 3, dp[3][3]=1,
   dp[6][4]=3, verified against an independent Python DP),
   outline borrowed from DejaVu Sans Bold glyph E (that face
   was a Modify target in compiler137; the standalone
   UPEM-2048 faces on this system have all appeared in some
   role in compiler130-145, so the example/glyph are new
   rather than the face).
2. Easier hinting: card suits spade/heart/diamond/club in
   Noto Sans Symbols2 Regular (UPEM 1000, 2,674 glyphs, no
   fpgm, suit instructions initially empty), a stem token
   on spade (VerticalPair.Leftmost.Width), ppem bands on
   diamond, via Modify keep-append.
3. Modifying an existing font: Noto Sans Math Regular
   (UPEM 1000, 2,655 glyphs) glyphs universal (2 contours,
   45->106 bytes) and summation (1 contour, 55->110 bytes),
   keep-append; glyph count and fpgm length (3,596 bytes)
   unchanged.

Friction found was diagnostic, not semantic.  Probing the
natural next spellings showed bare/generic or misleading
diagnostics for: string/str declarations and a C array
int dp[7][8]; (bare TH001), levenshtein/edit_distance/
editDistance builtins (bare TH057), tape fields/accessors
distance/char_at/charAt/substring (bare TH059),
Spade/Heart/Diamond/Club/Suit/Lobe and Universal/ForAll/
Quantifier/Summation/Sigma selectors (sent to raw_pt), and
glyph("black-spade-suit"/"spade-suit"/"black-heart-suit"/
"heart-suit"/"black-diamond-suit"/"black-club-suit"/
"for-all"/"universal-quantifier"/"summation-sign"/
"n-ary-summation"/"exists"/"existential-quantifier"/
"there-exists") (generic TH071).  These tests pin the
diag-catalog fixes; normal-input output bytes are unchanged
(hashes compared against the pre-edit baseline).
Not a GA/freeze/completion declaration.
"""
from __future__ import annotations
import hashlib, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
DV_BOLD = Path("/usr/share/fonts/truetype/dejavu/"
               "DejaVuSans-Bold.ttf")
SYM2 = Path("/usr/share/fonts/truetype/noto/"
            "NotoSansSymbols2-Regular.ttf")
MATH = Path("/usr/share/fonts/truetype/noto/"
            "NotoSansMath-Regular.ttf")
IPA = Path("/usr/share/fonts/opentype/ipafont-gothic/ipagp.ttf")
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, cwd=None):
    r = subprocess.run(CLI + args, capture_output=True, text=True,
                       cwd=cwd or ROOT)
    return r.returncode, r.stdout, r.stderr


LEV = """\
// Levenshtein kitten -> sitting. a=kitten(6) b=sitting(7)
// dp flattened 7 rows x 8 cols at data[0..55],
// strings as codes at data[100..]/data[120..]
tape<int, 160> data;
tape<int, 4> result;
prep {
  data[100]=107; data[101]=105; data[102]=116;
  data[103]=116; data[104]=101; data[105]=110;
  data[120]=115; data[121]=105; data[122]=116;
  data[123]=116; data[124]=105; data[125]=110;
  data[126]=103;
  var i: int = 0;
  while (i <= 6) { data[i * 8] = i; i += 1; }
  var j: int = 0;
  while (j <= 7) { data[j] = j; j += 1; }
  i = 1;
  while (i <= 6) {
    j = 1;
    while (j <= 7) {
      var cost: int = 1;
      if (data[99 + i] == data[119 + j]) { cost = 0; }
      var best: int = data[(i - 1) * 8 + j] + 1;
      if (data[i * 8 + j - 1] + 1 < best) {
        best = data[i * 8 + j - 1] + 1;
      }
      if (data[(i - 1) * 8 + j - 1] + cost < best) {
        best = data[(i - 1) * 8 + j - 1] + cost;
      }
      data[i * 8 + j] = best;
      j += 1;
    }
    i += 1;
  }
  result[0] = data[6 * 8 + 7];
  result[1] = data[3 * 8 + 3];
  result[2] = data[6 * 8 + 4];
}
glyph("E") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  compute {
    Contour[0].Extremes.Left.ShiftX(cast<px>(result[0] % 4));
  }
}
glyph("space") {}
"""

SUITS = """\
tokens {
  val stem = 120.funits;
}
glyph("♠") {
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
}
glyph("♥") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
}
glyph("♦") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  when (ppem) {
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }
}
glyph("♣") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
}
"""

MODIFY = """\
glyph("∀") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
}
glyph("∑") {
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


def main():
    for label, font in (("DejaVuSans-Bold", DV_BOLD),
                        ("NotoSansSymbols2", SYM2),
                        ("NotoSansMath", MATH)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent Levenshtein cross-check of the DP above.
    a, b = "kitten", "sitting"
    dp = [[0] * 8 for _ in range(7)]
    for i in range(7):
        dp[i][0] = i
    for j in range(8):
        dp[0][j] = j
    for i in range(1, 7):
        for j in range(1, 8):
            dp[i][j] = min(dp[i - 1][j] + 1,
                           dp[i][j - 1] + 1,
                           dp[i - 1][j - 1]
                           + (a[i - 1] != b[j - 1]))
    check("Levenshtein simulation: 3, dp[3][3]=1, "
          "dp[6][4]=3",
          (dp[6][7], dp[3][3], dp[6][4]) == (3, 1, 3),
          f"{dp[6][7]} {dp[3][3]} {dp[6][4]}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: Levenshtein ----------
        lev = src("lev.tsharp", LEV)
        rc, out, err = run(["--no-config", lev,
                            "--outline-font", str(DV_BOLD),
                            "-o", str(tmp / "lev.ttf")])
        check("Levenshtein standalone (DejaVu Sans Bold E)",
              rc == 0 and (tmp / "lev.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "lev.ttf"))
            check("Levenshtein glyphs + E instructions + prep",
                  f.getGlyphOrder() == [".notdef", "E", "space"]
                  and len(f["glyf"]["E"].program.bytecode) > 0
                  and len(f["prep"].program.bytecode) > 0,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "lev.ttf").read_bytes()).hexdigest()
            check("Levenshtein bytes unchanged from baseline",
                  got == "e37a81233a93c22e1ad034ca703e4ee083f"
                         "14b61929df400ad3c8cbf77eaba41",
                  got[:16])

        # --- 2. Hinting: card suits, token, ppem bands -----
        suits = src("suits.tsharp", SUITS)
        rc, out, err = run(["--no-config", suits,
                            "--input-font", str(SYM2),
                            "-o", str(tmp / "suits.ttf")])
        check("hinting suits (Noto Sans Symbols2)",
              rc == 0 and (tmp / "suits.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(SYM2))
            after = TTFont(str(tmp / "suits.ttf"))
            check("suits cvt stem token + instructions added",
                  list(after["cvt "].values) == [120]
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 2674
                  and all(
                      len(after["glyf"][g].program.bytecode) > 0
                      for g in ("spade", "heart", "diamond",
                                "club")),
                  str(list(after["cvt "].values)))
            got = hashlib.sha256(
                (tmp / "suits.ttf").read_bytes()).hexdigest()
            check("suits bytes unchanged from baseline",
                  got == "9bc4ae402c27218358c2e1328aaaedd529e"
                         "62910687d60e496a73d77b5f611cc",
                  got[:16])

        # Post names resolve as written (no fix needed).
        p = src("probe.tsharp",
                'glyph("spade") { ' + ONE + ' }\n'
                'glyph("heart") { ' + ONE + ' }\n'
                'glyph("diamond") { ' + ONE + ' }\n'
                'glyph("club") { ' + ONE + ' }\n')
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(SYM2)])
        check("spade/heart/diamond/club post names resolve",
              rc == 0, (out + err)[:160])
        p = src("probe.tsharp",
                'glyph("universal") { ' + TWO + ' }\n'
                'glyph("summation") { ' + ONE + ' }\n'
                'glyph("existential") { ' + ONE + ' }\n')
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(MATH)])
        check("universal/summation/existential post names "
              "resolve", rc == 0, (out + err)[:160])

        # --- 3. Modify Noto Sans Math universal/summation --
        mod = src("modify.tsharp", MODIFY)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(MATH), "-o",
                            str(tmp / "modified.ttf")])
        check("modify Noto Sans Math universal+summation",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(MATH))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify grew universal/summation, kept "
                  "glyphs",
                  len(after["glyf"]["universal"]
                      .program.bytecode) == 106
                  and len(before["glyf"]["universal"]
                          .program.bytecode) == 45
                  and len(after["glyf"]["summation"]
                          .program.bytecode) == 110
                  and len(before["glyf"]["summation"]
                          .program.bytecode) == 55
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 2655
                  and len(after["fpgm"].program.bytecode)
                  == len(before["fpgm"].program.bytecode)
                  == 3596)
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "cf8d09240cdce42ab65abb844bb881b2d87"
                         "a0673b0c237a50464db9c9320b443",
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
        tape = "tape<int, 64> data;\n"
        diag("TH001 string decl explained",
             'string a = "kitten";\n' + H,
             "`string` 型はありません。文字列型自体が無く")
        diag("TH001 str decl explained",
             'str a = "kitten";\n' + H,
             "`str` 型はありません。文字列型自体が無く")
        diag("TH001 C array decl explained",
             "prep { int dp[7][8]; }\n" + H,
             "C 式の配列宣言 `int dp[...]` はありません。"
             "配列は tape だけです")
        diag("TH057 levenshtein explained",
             "prep { var x: int = levenshtein(1, 2); }\n" + H,
             "組み込み関数 `levenshtein` はありません。"
             "編集距離は DP 表を1次元 tape へ平坦化")
        diag("TH057 edit_distance explained",
             "prep { var x: int = edit_distance(1, 2); }\n"
             + H, "組み込み関数 `edit_distance` はありません")
        diag("TH057 editDistance explained",
             "prep { var x: int = editDistance(1, 2); }\n" + H,
             "組み込み関数 `editDistance` はありません")
        diag("TH059 distance is a DP element",
             tape + "prep { var x: int = data.distance; }\n"
             + H, "tape に `.distance` フィールドは"
             "ありません")
        diag("TH059 char_at is a tape element",
             tape + "prep { var x: int = data.char_at(0); }\n"
             + H, "tape に文字列操作 `.char_at()` は"
             "ありません")
        diag("TH059 charAt is a tape element",
             tape + "prep { var x: int = data.charAt(0); }\n"
             + H, "tape に文字列操作 `.charAt()` は"
             "ありません")
        diag("TH059 substring is a tape section",
             tape + "prep { var x: int = "
             "data.substring(0, 2); }\n" + H,
             "tape に文字列操作 `.substring()` はありません")
        diag("TH004 Spade is one contour",
             'glyph("♠") { Spade.AlignToGrid(); ' + ONE
             + " }\n",
             "`Spade` セレクタはありません。"
             "トランプのスートは茎・丸みも含めて1つの輪郭です",
             args=outline, absent="raw_pt(n)")
        diag("TH004 Heart is one contour",
             'glyph("♥") { Heart.AlignToGrid(); ' + ONE
             + " }\n", "`Heart` セレクタはありません",
             args=outline, absent="raw_pt(n)")
        diag("TH004 Diamond is one contour",
             'glyph("♦") { Diamond.AlignToGrid(); ' + ONE
             + " }\n", "`Diamond` セレクタはありません",
             args=outline, absent="raw_pt(n)")
        diag("TH004 Club is one contour",
             'glyph("♣") { Club.AlignToGrid(); ' + ONE + " }\n",
             "`Club` セレクタはありません",
             args=outline, absent="raw_pt(n)")
        diag("TH004 Suit is one contour",
             'glyph("♠") { Suit.AlignToGrid(); ' + ONE + " }\n",
             "`Suit` セレクタはありません",
             args=outline, absent="raw_pt(n)")
        diag("TH004 Lobe is one contour",
             'glyph("♣") { Lobe.AlignToGrid(); ' + ONE + " }\n",
             "`Lobe` セレクタはありません",
             args=outline, absent="raw_pt(n)")
        diag("TH004 Universal is contours",
             'glyph("∀") { Universal.AlignToGrid(); ' + ONE
             + " }\n",
             "`Universal` セレクタはありません。"
             "量化子・総和記号は独立した輪郭です",
             args=outline, absent="raw_pt(n)")
        diag("TH004 ForAll is contours",
             'glyph("∀") { ForAll.AlignToGrid(); ' + ONE
             + " }\n", "`ForAll` セレクタはありません",
             args=outline, absent="raw_pt(n)")
        diag("TH004 Quantifier is contours",
             'glyph("∀") { Quantifier.AlignToGrid(); ' + ONE
             + " }\n", "`Quantifier` セレクタはありません",
             args=outline, absent="raw_pt(n)")
        diag("TH004 Summation is a contour",
             'glyph("∑") { Summation.AlignToGrid(); ' + ONE
             + " }\n", "`Summation` セレクタはありません",
             args=outline, absent="raw_pt(n)")
        diag("TH004 Sigma is not summation",
             'glyph("∑") { Sigma.AlignToGrid(); ' + ONE
             + " }\n",
             "∑ はギリシャ文字 Σ とは別のグリフで",
             args=outline, absent="raw_pt(n)")
        diag("TH071 black-spade-suit decoded",
             'glyph("black-spade-suit") { ' + ONE + " }\n",
             '`black-spade-suit` というグリフ名は解決され'
             'ません。♠ なら glyph("♠") か post 名 '
             'glyph("spade")', args=outline)
        diag("TH071 spade-suit decoded",
             'glyph("spade-suit") { ' + ONE + " }\n",
             '`spade-suit` というグリフ名は解決されません。'
             '♠ なら glyph("♠") か post 名 glyph("spade")',
             args=outline)
        diag("TH071 black-heart-suit decoded",
             'glyph("black-heart-suit") { ' + ONE + " }\n",
             '`black-heart-suit` というグリフ名は解決され'
             'ません。♥ なら glyph("♥") か post 名 '
             'glyph("heart")', args=outline)
        diag("TH071 heart-suit decoded",
             'glyph("heart-suit") { ' + ONE + " }\n",
             '`heart-suit` というグリフ名は解決されません。'
             '♥ なら glyph("♥") か post 名 glyph("heart")',
             args=outline)
        diag("TH071 black-diamond-suit decoded",
             'glyph("black-diamond-suit") { ' + ONE + " }\n",
             '`black-diamond-suit` というグリフ名は解決され'
             'ません。♦ なら glyph("♦") か post 名 '
             'glyph("diamond")', args=outline)
        diag("TH071 black-club-suit decoded",
             'glyph("black-club-suit") { ' + ONE + " }\n",
             '`black-club-suit` というグリフ名は解決され'
             'ません。♣ なら glyph("♣") か post 名 '
             'glyph("club")', args=outline)
        diag("TH071 for-all decoded",
             'glyph("for-all") { ' + TWO + " }\n",
             '`for-all` というグリフ名は解決されません。'
             '∀ なら glyph("∀") か post 名 '
             'glyph("universal")', args=outline)
        diag("TH071 universal-quantifier decoded",
             'glyph("universal-quantifier") { ' + TWO + " }\n",
             '`universal-quantifier` というグリフ名は解決'
             'されません。∀ なら glyph("∀") か post 名 '
             'glyph("universal")', args=outline)
        diag("TH071 summation-sign decoded",
             'glyph("summation-sign") { ' + ONE + " }\n",
             '`summation-sign` というグリフ名は解決され'
             'ません。∑ なら glyph("∑") か post 名 '
             'glyph("summation")', args=outline)
        diag("TH071 n-ary-summation decoded",
             'glyph("n-ary-summation") { ' + ONE + " }\n",
             '`n-ary-summation` というグリフ名は解決され'
             'ません。∑ なら glyph("∑") か post 名 '
             'glyph("summation")', args=outline)
        diag("TH071 exists decoded",
             'glyph("exists") { ' + ONE + " }\n",
             '`exists` というグリフ名は解決されません。'
             '∃ なら glyph("∃") か post 名 '
             'glyph("existential")', args=outline)
        diag("TH071 existential-quantifier decoded",
             'glyph("existential-quantifier") { ' + ONE
             + " }\n",
             '`existential-quantifier` というグリフ名は解決'
             'されません。∃ なら glyph("∃") か post 名 '
             'glyph("existential")', args=outline)
        diag("TH071 there-exists decoded",
             'glyph("there-exists") { ' + ONE + " }\n",
             '`there-exists` というグリフ名は解決されません。'
             '∃ なら glyph("∃") か post 名 '
             'glyph("existential")', args=outline)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
