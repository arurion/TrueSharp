#!/usr/bin/env python3
"""compiler141 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on fonts/examples
different from compiler130-140 (fib+Collatz, bubble sort, Rule 110,
Game of Life, Brainfuck, Langton's ant, Minsky machine, abelian
sandpile, busy beaver, Tower of Hanoi, Josephus;
DejaVu/Liberation/Free/Noto/cmr10/cmmi10/msbm10/cmsy10/OpenSymbol
faces already used there):

1. Turing-complete play: KMP string matching (pattern ABABC in
   text ABABABCABABABC; failure table [0,0,1,2,0], occurrences at
   2 and 9, verified against an independent Python simulation),
   outline borrowed from msam10 glyph K.
2. Easier hinting: brackets ( ) [ ] from Liberation Mono Regular
   (1 contour each), a stem token on [, ppem bands on (.
3. Modifying an existing font: FreeSerif Italic (UPEM 1000,
   5,103 glyphs) glyphs degree and plusminus, keep-append.

Friction found was diagnostic, not semantic.  Probing the
natural next spellings showed bare/generic or misleading
diagnostics for: ord/chr/search/substring/strlen builtins,
tape search/slice/stack methods data.indexOf/contains/slice/
push/pop (contains did-you-meaned to ConstrainTo, pop to Top),
counting a bool into an int (generic cast hint, although no
cast fixes it), if (data[0]) (only the bare-name form was
explained), Paren/Bracket/Ring/PlusSign/TopBar selectors (sent
to raw_pt), HorizontalPair.Middle/.Top, PairWith/EqualHeight
methods, VerticalPair.Leftmost.Height, HorizontalBar.Middle.
Width (sent to a VerticalPair stem although the bar thickness
is its Height), when bands joined with ||, glyph("left-paren"/
"left-bracket"/"degree-sign"/"plus-minus"/"()"/"parenleft-alt"),
and TH108 naming the valid Contour[0] on the same line instead
of the offending Contour[1].  These tests pin the diag-catalog
fixes; normal-input output bytes are unchanged (hashes compared
against the pre-edit baseline).
Not a GA/freeze/completion declaration.
"""
from __future__ import annotations
import hashlib, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
MSAM = Path("/usr/share/fonts/truetype/lyx/msam10.ttf")
MONO = Path("/usr/share/fonts/truetype/liberation/"
            "LiberationMono-Regular.ttf")
SERIF_IT = Path("/usr/share/fonts/truetype/freefont/"
                "FreeSerifItalic.ttf")
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, cwd=None):
    r = subprocess.run(CLI + args, capture_output=True, text=True,
                       cwd=cwd or ROOT)
    return r.returncode, r.stdout, r.stderr


KMP = """\
// KMP search: pattern ABABC in text ABABABCABABABC.
tape<int, 64> data;
tape<int, 4> result;
prep {
  data[0]=1; data[1]=2; data[2]=1; data[3]=2; data[4]=1;
  data[5]=2; data[6]=3; data[7]=1; data[8]=2; data[9]=1;
  data[10]=2; data[11]=1; data[12]=2; data[13]=3;
  data[20]=1; data[21]=2; data[22]=1; data[23]=2; data[24]=3;
  var len: int = 0;
  var i: int = 1;
  data[30] = 0;
  while (i < 5) {
    if (data[20 + i] == data[20 + len]) {
      len += 1;
      data[30 + i] = len;
      i += 1;
    } else {
      if (len > 0) { len = data[30 + len - 1]; }
      else { data[30 + i] = 0; i += 1; }
    }
  }
  var found: int = 0;
  var first: int = 99;
  var last: int = 99;
  var j: int = 0;
  i = 0;
  while (i < 14) {
    if (data[i] == data[20 + j]) {
      i += 1; j += 1;
      if (j == 5) {
        if (found == 0) { first = i - 5; }
        last = i - 5;
        found += 1;
        j = data[30 + j - 1];
      }
    } else {
      if (j > 0) { j = data[30 + j - 1]; }
      else { i += 1; }
    }
  }
  result[0] = found;
  result[1] = first;
  result[2] = last;
  result[3] = data[34];
}
glyph("K") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  compute {
    Contour[0].Extremes.Left.ShiftX(cast<px>(result[0] % 3));
  }
}
glyph("space") {}
"""

BRACKETS = """\
tokens {
  val stem = 240.funits;
}
glyph("(") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  when (ppem) {
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }
}
glyph(")") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
}
glyph("[") {
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
}
glyph("]") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
}
glyph("space") {}
"""

MODIFY = """\
glyph("°") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
}
glyph("±") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')
TWO = (ONE + ' Contour[1].Extremes.Left.AlignToGrid();'
       ' Contour[1].Extremes.Bottom.AlignToGrid();')


def main():
    for label, font in (("msam10", MSAM),
                        ("LiberationMono-Regular", MONO),
                        ("FreeSerifItalic", SERIF_IT)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent KMP simulation.
    text, pat = "ABABABCABABABC", "ABABC"
    pi = [0] * len(pat)
    length = 0
    for i in range(1, len(pat)):
        while length and pat[i] != pat[length]:
            length = pi[length - 1]
        if pat[i] == pat[length]:
            length += 1
        pi[i] = length
    hits = [i for i in range(len(text) - len(pat) + 1)
            if text[i:i + len(pat)] == pat]
    check("kmp simulation: pi + occurrences 2,9",
          pi == [0, 0, 1, 2, 0] and hits == [2, 9],
          f"pi={pi} hits={hits}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: KMP -------------------
        kmp_src = src("kmp.trs", KMP)
        rc, out, err = run(["--no-config", kmp_src,
                            "--outline-font", str(MSAM),
                            "-o", str(tmp / "kmp.ttf")])
        check("kmp standalone (msam10 K)",
              rc == 0 and (tmp / "kmp.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "kmp.ttf"))
            check("kmp glyphs + K instructions + prep",
                  f.getGlyphOrder() == [".notdef", "K", "space"]
                  and len(f["glyf"]["K"].program.bytecode) > 0
                  and len(f["prep"].program.bytecode) > 0,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "kmp.ttf").read_bytes()).hexdigest()
            check("kmp bytes unchanged from pre-edit baseline",
                  got == "c124865688c33bd4698a40631ed5c9787182"
                         "3178427137bfc3eb460235218a8a", got[:16])

        # --- 2. Hinting: brackets, token, ppem bands --------
        brackets = src("brackets.tsharp", BRACKETS)
        rc, out, err = run(["--no-config", brackets,
                            "--outline-font", str(MONO),
                            "-o", str(tmp / "brackets.ttf")])
        check("hinting standalone (Liberation Mono Regular)",
              rc == 0 and (tmp / "brackets.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "brackets.ttf"))
            check("brackets cvt stem token + glyph order",
                  list(f["cvt "].values) == [240]
                  and f.getGlyphOrder()
                  == [".notdef", "(", ")", "[", "]", "space"],
                  str(list(f["cvt "].values)))
            got = hashlib.sha256(
                (tmp / "brackets.ttf").read_bytes()).hexdigest()
            check("brackets bytes unchanged from baseline",
                  got == "3d29c5b808ecf4bc355754d5db7d25f20443"
                         "13404ce1fe581f268cbf2089b7c1", got[:16])

        # Post names and the horizontal-bar thickness form
        # resolve as written (no fix needed).
        p = src("probe.tsharp",
                'tokens { val stem = 240.funits; }\n'
                'glyph("parenleft") { ' + ONE + ' }\n'
                'glyph("degree") { ' + TWO + ' }\n'
                'glyph("plusminus") { HorizontalBar.Middle.'
                'Height.ConstrainTo(Tokens.stem); ' + TWO
                + ' }\n'
                'glyph("space") {}\n')
        rc, out, err = run(["--no-config", p, "--check",
                            "--outline-font", str(MONO)])
        check("parenleft/degree/plusminus + bar Height resolve",
              rc == 0, (out + err)[:160])

        # --- 3. Modify FreeSerif Italic degree/plusminus ----
        mod = src("modify.tsharp", MODIFY)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(SERIF_IT), "-o",
                            str(tmp / "modified.ttf")])
        check("modify FreeSerif Italic degree+plusminus",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(SERIF_IT))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify grew degree/plusminus, kept glyphs",
                  len(after["glyf"]["degree"].program.bytecode)
                  > len(before["glyf"]["degree"]
                        .program.bytecode)
                  and len(after["glyf"]["plusminus"]
                          .program.bytecode)
                  > len(before["glyf"]["plusminus"]
                        .program.bytecode)
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 5103
                  and len(after["fpgm"].program.bytecode)
                  == len(before["fpgm"].program.bytecode))
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "995037495d9c4c7afbbb70708577f38de106"
                         "edbd787cf61984bbf9afc2f37373", got[:16])

        # --- Diagnostic friction ----------------------------
        def diag(name, text, needle, args=(), absent=None):
            p = src("probe.tsharp", text)
            rc, out, err = run(["--no-config", p, "--check",
                                *args])
            check(name, rc == 1 and needle in err
                  and (absent is None or absent not in err),
                  err.strip()[:240])
            return err

        outline = ("--outline-font", str(MONO))
        tape = "tape<int, 64> data;\n"
        diag("TH057 ord explained",
             tape + "prep { var c: int = ord(65); }\n" + H,
             "組み込み関数 `ord` はありません")
        diag("TH057 search explained",
             tape + "prep { var p: int = search(data, 3); }\n"
             + H, "組み込み関数 `search` はありません")
        diag("TH057 substring explained",
             tape + "prep { var p: int = substring(data, 0, 5);"
             " }\n" + H,
             "組み込み関数 `substring` はありません")
        diag("TH057 strlen is t.length",
             tape + "prep { var p: int = strlen(data); }\n" + H,
             "`strlen(...)` はありません。tape の長さは "
             "`t.length`")
        diag("TH059 data.indexOf is a loop",
             tape + "prep { var p: int = data.indexOf(3); }\n"
             + H, "tape に検索メソッド `.indexOf()` はありません")
        diag("TH059 data.contains is a loop",
             tape + "prep { var p: bool = data.contains(3); }\n"
             + H, "tape に検索メソッド `.contains()` はありません",
             absent="もしかして `ConstrainTo`")
        diag("TH059 data.slice explained",
             tape + "prep { var p: int = data.slice(0, 5); }\n"
             + H, "tape に `.slice()` はありません")
        diag("TH059 data.push is manual sp",
             tape + "prep { var p: int = data.push(1); }\n" + H,
             "tape に `.push()` はありません（長さ固定です）")
        diag("TH059 data.pop is manual sp",
             tape + "prep { var p: int = data.pop(); }\n" + H,
             "tape に `.pop()` はありません（長さ固定です）",
             absent="もしかして `Top`")
        diag("TH104 bool counted into int",
             tape + "prep { var f: int = 0;"
             " f += (data[0] == 1); }\n" + H,
             "bool は int へ代入・加算できません")
        diag("TH104 bool assigned to int",
             tape + "prep { var f: int = (data[0] == 1); }\n"
             + H, "bool は int へ代入・加算できません")
        diag("TH107 if (data[0]) explained",
             tape + "prep { if (data[0]) { data[1] = 1; } }\n"
             + H, "`data[0]` の真偽判定はありません")
        diag("TH004 Paren is contours",
             'glyph("(") { Paren.AlignToGrid(); ' + ONE + " }\n",
             "`Paren` セレクタはありません", args=outline,
             absent="raw_pt(n)")
        diag("TH004 Bracket is contours/stem",
             'glyph("[") { Bracket.AlignToGrid(); ' + ONE
             + " }\n", "`Bracket` セレクタはありません",
             args=outline, absent="raw_pt(n)")
        diag("TH004 Ring is contours",
             'glyph("°") { Ring.AlignToGrid(); ' + TWO + " }\n",
             "度記号の輪は外側・内側とも独立した輪郭です",
             args=outline, absent="raw_pt(n)")
        diag("TH004 TopBar is bar/contours",
             'glyph("±") { TopBar.AlignToGrid(); ' + TWO
             + " }\n", "横棒は HorizontalBar.Middle",
             args=outline, absent="raw_pt(n)")
        diag("TH004 HorizontalPair.Middle decoded",
             'glyph("±") { HorizontalPair.Middle.AlignToGrid(); '
             + TWO + " }\n",
             "横棒の中央は `HorizontalBar.Middle` です",
             args=outline)
        diag("TH004 HorizontalPair.Top decoded",
             'glyph("±") { HorizontalPair.Top.AlignToGrid(); '
             + TWO + " }\n",
             "横棒は HorizontalBar.Middle だけです",
             args=outline)
        diag("TH014 PairWith explained",
             'glyph("(") { Contour[0].Extremes.Left.'
             'PairWith(Contour[0].Extremes.Right); ' + ONE
             + " }\n", "`PairWith()` メソッドはありません",
             args=outline, absent="もしかして `Width`")
        diag("TH014 EqualHeight explained",
             'glyph("(") { Contour[0].Extremes.Left.'
             'EqualHeight(Contour[0].Extremes.Right); ' + ONE
             + " }\n", "`EqualHeight()` メソッドはありません",
             args=outline, absent="もしかして `Height`")
        diag("TH014 VerticalPair Height is Width/extremes",
             'glyph("[") { VerticalPair.Leftmost.Height.'
             'ConstrainTo(Tokens.stem); ' + ONE + " }\n",
             "縦ステムに `.Height` は付きません", args=outline)
        diag("TH014 HorizontalBar Width is Height",
             'glyph("±") { HorizontalBar.Middle.Width.'
             'ConstrainTo(Tokens.stem); ' + TWO + " }\n",
             "横棒の太さは `.Width` ではなく "
             "`HorizontalBar.Middle.Height.ConstrainTo",
             args=outline)
        diag("TH001 when || bands explained",
             'glyph("(") { ' + ONE
             + " when (ppem) { in 9..13 || in 20..24 =>"
               " Contour[0].Extremes.Left.ShiftX(0.5.px);"
               " } }\n",
             "when (ppem) の帯は `||` でつなげません",
             args=outline)
        diag("TH108 names Contour[1], not Contour[0]",
             'glyph("parenleft") { ' + TWO + " }\n",
             "Contour[1] はグリフ `parenleft` の輪郭数の"
             "範囲外です", args=outline,
             absent="Contour[0] は")
        diag("TH071 left-paren decoded",
             'glyph("left-paren") { ' + ONE + " }\n",
             '`left-paren` というグリフ名は解決されません。'
             '( なら glyph("(") か post 名 '
             'glyph("parenleft")', args=outline)
        diag("TH071 left-bracket decoded",
             'glyph("left-bracket") { ' + ONE + " }\n",
             '`left-bracket` というグリフ名は解決されません。'
             '[ なら glyph("[") か post 名 '
             'glyph("bracketleft")', args=outline)
        diag("TH071 degree-sign decoded",
             'glyph("degree-sign") { ' + TWO + " }\n",
             '`degree-sign` というグリフ名は解決されません。'
             '° なら glyph("°") か post 名 glyph("degree")',
             args=outline)
        diag("TH071 plus-minus decoded",
             'glyph("plus-minus") { ' + TWO + " }\n",
             '`plus-minus` というグリフ名は解決されません。'
             '± なら glyph("±") か post 名 '
             'glyph("plusminus")', args=outline)
        diag("TH071 () pair decoded",
             'glyph("()") { ' + ONE + " }\n",
             '`()` のような対のグリフ名はありません',
             args=outline)
        diag("TH071 parenleft-alt decoded",
             'glyph("parenleft-alt") { ' + ONE + " }\n",
             '`parenleft-alt` のような代替名（.alt 等）は'
             '自動解決されません', args=outline)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
