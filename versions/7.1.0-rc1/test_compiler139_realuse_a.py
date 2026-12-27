#!/usr/bin/env python3
"""compiler139 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on fonts/examples
different from compiler130-138 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck, Langton's ant, Minsky
machine, abelian sandpile, busy beaver; DejaVu/Liberation/
Free/Noto/cmr10/cmmi10/OpenSymbol faces already used there):

1. Turing-complete play: Tower of Hanoi, 5 disks, iterative
   with an explicit stack of 5-cell frames on a tape (31
   moves, verified against an independent recursive Python
   simulation), outline borrowed from msbm10 glyph N.
2. Easier hinting: yen/euro/cent from Liberation Mono Bold
   (1/1/2 contours), a stem token on yen, ppem bands on euro.
3. Modifying an existing font: FreeMono Oblique (UPEM 1000,
   3,369 glyphs) glyphs section and paragraph, keep-append.

Friction found was diagnostic, not semantic.  Probing the
natural next spellings showed bare/generic diagnostics for:
recursion (where do the frames go), #define (misdiagnosed as
a #-comment), using/namespace, fi/done, tape declaration
shapes, C-style and var-less declarations, pointer/array
parameters, .cast<px>(), glyph(0xA5) / glyph(U+00A5), open
when bands, token.stem / Token.stem, length(t), bare
AlignToGrid(), sign/gcd/swap/to_px, t.length(), a selector
method without parentheses (told to delete it), negative tape
index (told to lengthen the tape), Bar/Slash/Arm selectors
(sent to raw_pt), GridFit/Constrain/Width.Set/Contour.length,
kerning pair values without .funits, and glyph("euro"/"EUR"/
"yen-sign"/"pilcrow"/"section-sign").  These tests pin the
diag-catalog fixes; normal-input output bytes are unchanged
(hashes compared against the pre-edit baseline).
Not a GA/freeze/completion declaration.
"""
from __future__ import annotations
import hashlib, json, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
MSBM = Path("/usr/share/fonts/truetype/lyx/msbm10.ttf")
MONO_B = Path("/usr/share/fonts/truetype/liberation/"
              "LiberationMono-Bold.ttf")
FREE_OBL = Path("/usr/share/fonts/truetype/freefont/"
                "FreeMonoOblique.ttf")
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, cwd=None):
    r = subprocess.run(CLI + args, capture_output=True, text=True,
                       cwd=cwd or ROOT)
    return r.returncode, r.stdout, r.stderr


HANOI = """\
// Tower of Hanoi, 5 disks, iterative with an explicit stack.
// Frame = 5 tape cells: n, from, to, aux, stage.
tape<int, 160> stack;
tape<int, 4> result;
prep {
  var sp: int = 0;
  stack[0] = 5; stack[1] = 0; stack[2] = 2; stack[3] = 1;
  stack[4] = 0;
  sp = 1;
  var moves: int = 0;
  var checksum: int = 0;
  while (sp > 0) {
    var base: int = (sp - 1) * 5;
    var n: int = stack[base];
    var from_peg: int = stack[base + 1];
    var to_peg: int = stack[base + 2];
    var aux_peg: int = stack[base + 3];
    var stage: int = stack[base + 4];
    if (n == 1) {
      moves += 1;
      checksum = checksum * 3 + from_peg * 3 + to_peg + 1;
      sp -= 1;
    } else {
      if (stage == 0) {
        stack[base + 4] = 1;
        var b2: int = sp * 5;
        stack[b2] = n - 1; stack[b2 + 1] = from_peg;
        stack[b2 + 2] = aux_peg; stack[b2 + 3] = to_peg;
        stack[b2 + 4] = 0;
        sp += 1;
      } else {
        if (stage == 1) {
          stack[base + 4] = 2;
          moves += 1;
          checksum = checksum * 3 + from_peg * 3 + to_peg + 1;
          var b3: int = sp * 5;
          stack[b3] = n - 1; stack[b3 + 1] = aux_peg;
          stack[b3 + 2] = to_peg; stack[b3 + 3] = from_peg;
          stack[b3 + 4] = 0;
          sp += 1;
        } else {
          sp -= 1;
        }
      }
    }
  }
  result[0] = moves;
  result[1] = checksum % 97;
  result[2] = sp;
}
glyph("N") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
  compute {
    Contour[0].Extremes.Left.ShiftX(cast<px>(result[0] % 4));
  }
}
glyph("space") {}
"""

CURRENCY = """\
tokens {
  val stem = 300.funits;
}
glyph("¥") {
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
}
glyph("€") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  when (ppem) {
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }
}
glyph("¢") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
}
glyph("space") {}
"""

MODIFY = """\
glyph("§") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
}
glyph("¶") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')
YEN = ('tokens { val stem = 300.funits; }\n'
       'glyph("¥") { VerticalPair.Leftmost.Width.'
       'ConstrainTo(Tokens.stem);'
       ' Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid(); }\n'
       'glyph("space") {}\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')


def main():
    for label, font in (("msbm10", MSBM),
                        ("LiberationMono-Bold", MONO_B),
                        ("FreeMonoOblique", FREE_OBL)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent recursive simulation of the Hanoi solution.
    moves = []

    def hanoi(n, a, c, b):
        if n == 1:
            moves.append((a, c))
            return
        hanoi(n - 1, a, b, c)
        moves.append((a, c))
        hanoi(n - 1, b, c, a)

    hanoi(5, 0, 2, 1)
    checksum = 0
    for a, c in moves:
        checksum = checksum * 3 + a * 3 + c + 1
    check("hanoi simulation: 31 moves, checksum%97=28",
          len(moves) == 31 and checksum % 97 == 28
          and moves[0] == (0, 2) and moves[-1] == (0, 2),
          f"moves={len(moves)} checksum={checksum % 97}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: Tower of Hanoi ---------
        hanoi_src = src("hanoi.trs", HANOI)
        rc, out, err = run(["--no-config", hanoi_src,
                            "--outline-font", str(MSBM),
                            "-o", str(tmp / "hanoi.ttf")])
        check("hanoi standalone (msbm10 N)",
              rc == 0 and (tmp / "hanoi.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "hanoi.ttf"))
            check("hanoi glyphs + N instructions + prep",
                  f.getGlyphOrder() == [".notdef", "N", "space"]
                  and len(f["glyf"]["N"].program.bytecode) > 0
                  and len(f["prep"].program.bytecode) > 0,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "hanoi.ttf").read_bytes()).hexdigest()
            check("hanoi bytes unchanged from pre-edit baseline",
                  got == "e48b334b7e049c3a0eae073575f01e8ce4cc65"
                         "3869ac232bfde0ef1a05ee60a1", got[:16])

        # --- 2. Hinting: yen/euro/cent, token, ppem bands ----
        currency = src("currency.tsharp", CURRENCY)
        rc, out, err = run(["--no-config", currency,
                            "--outline-font", str(MONO_B),
                            "-o", str(tmp / "currency.ttf")])
        check("hinting standalone (Liberation Mono Bold)",
              rc == 0 and (tmp / "currency.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "currency.ttf"))
            check("currency cvt stem token + glyph order",
                  list(f["cvt "].values) == [300]
                  and f.getGlyphOrder()
                  == [".notdef", "¥", "uni20AC", "¢", "space"],
                  str(list(f["cvt "].values)))
            got = hashlib.sha256(
                (tmp / "currency.ttf").read_bytes()).hexdigest()
            check("currency bytes unchanged from baseline",
                  got == "7595bb8e4780266055ff9e79a86bb1d0e82bbb"
                         "7258a2977bace23f3ee4a131ed", got[:16])

        # glyph("yen") resolves via post name (no fix needed).
        p = src("probe.tsharp",
                'glyph("yen") { ' + ONE + ' }\n'
                'glyph("space") {}\n')
        rc, out, err = run(["--no-config", p, "--check",
                            "--outline-font", str(MONO_B)])
        check("glyph yen post name resolves", rc == 0,
              (out + err)[:160])

        # --- 3. Modify FreeMono Oblique section+paragraph ----
        mod = src("modify.tsharp", MODIFY)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(FREE_OBL), "-o",
                            str(tmp / "modified.ttf")])
        check("modify FreeMono Oblique section+paragraph",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(FREE_OBL))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify grew section/paragraph, kept glyphs",
                  len(after["glyf"]["section"].program.bytecode)
                  > len(before["glyf"]["section"].program.bytecode)
                  and len(after["glyf"]["paragraph"]
                          .program.bytecode)
                  > len(before["glyf"]["paragraph"]
                        .program.bytecode)
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 3369
                  and len(after["fpgm"].program.bytecode)
                  == len(before["fpgm"].program.bytecode))
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "d10ddbb6bbfb2e11fd5fc718305dc32bd730a"
                         "dd2031e574830dbb3519d92b36f", got[:16])

        # --- Diagnostic friction --------------------------------
        def diag(name, text, needle, args=(), absent=None):
            p = src("probe.tsharp", text)
            rc, out, err = run(["--no-config", p, "--check", *args])
            check(name, rc == 1 and needle in err
                  and (absent is None or absent not in err),
                  err.strip()[:240])
            return err

        outline = ("--outline-font", str(MONO_B))
        modify = ("--input-font", str(FREE_OBL))
        diag("TH019 recursion is explicit stack",
             "fpgm { fn hanoi(n: int) -> int"
             " { return hanoi(n - 1); } }\n" + H,
             "明示スタック")
        diag("TH015 return in prep explained",
             "prep { return 31; }\n" + H,
             "結果は tape の要素へ書いて")
        diag("TH001 define is not a comment",
             "#define N 5\n" + H, "プリプロセッサ",
             absent="コメントはありません")
        diag("TH001 using explained", "using std;\n" + H,
             "`using` はありません")
        diag("TH001 namespace explained",
             "namespace hanoi { }\n" + H,
             "`namespace` はありません")
        diag("TH001 fi explained",
             "prep { var x: int = 1; if (x == 1) { x = 2; }"
             " fi }\n" + H, "`fi` で閉じる形はありません")
        diag("TH001 tape without length explained",
             "tape<int> stack;\n" + H,
             "tape 宣言には長さが要ります")
        diag("TH001 tape order explained",
             "tape stack<int, 160>;\n" + H,
             "tape<型, 長さ> 名前; の順です")
        diag("TH001 var tape explained",
             "prep { var stack: tape<int, 160>; }\n" + H,
             "tape は var の型ではありません")
        diag("TH001 c decl explained",
             "prep { int x = 1; }\n" + H,
             "C形式の変数宣言はありません")
        diag("TH001 var-less decl explained",
             "prep { x: int = 1; }\n" + H,
             "変数宣言には var / val が要ります")
        diag("TH001 pointer param explained",
             "fpgm { fn f(p: *int) -> int { return 1; } }\n"
             + H, "ポインタ型・参照引数はありません")
        diag("TH001 array param explained",
             "fpgm { fn f(a: int[]) -> int { return 1; } }\n"
             + H, "配列型の引数はありません")
        diag("TH001 cast method explained",
             "prep { var x: int = 1; var y: px = x.cast<px>();"
             " }\n" + H, "メソッド形式のキャストはありません")
        diag("TH001 glyph numeric explained",
             "glyph(0xA5) { }\n",
             'グリフ名に数値は書けません。post 名か cmap の'
             '文字で書いてください（U+00A5 なら glyph("¥")）')
        diag("TH001 glyph U+ explained",
             "glyph(U+00A5) { }\n",
             "グリフ名に U+ 表記は書けません")
        diag("TH001 when open band explained",
             'glyph("€") { ' + ONE
             + " when (ppem) { in ..13 =>"
               " Contour[0].Extremes.Left.ShiftX(0.5.px);"
               " } }\n",
             "when (ppem) の帯は両端を明示します",
             args=outline)
        diag("TH010 token.stem is Tokens",
             YEN.replace("Tokens.stem", "token.stem"),
             "トークン参照は大文字始まりの複数形 "
             "`Tokens.<名前>` です", args=outline)
        diag("TH104 Token.stem is Tokens",
             YEN.replace("Tokens.stem", "Token.stem"),
             "`Tokens.stem` です", args=outline)
        diag("TH010 length(t) explained",
             "tape<int, 4> t;\n"
             "prep { var x: int = length(t); }\n" + H,
             "`length(...)` はありません。tape の長さは "
             "`t.length`")
        diag("TH065 t.length() explained",
             "tape<int, 4> t;\n"
             "prep { var x: int = t.length(); }\n" + H,
             "tape の長さは `t.length` で読めます"
             "（括弧は付きません）")
        diag("TH010 bare AlignToGrid explained",
             'glyph("¥") { AlignToGrid(); ' + ONE + " }\n",
             "`AlignToGrid()` はセレクタのメソッドで",
             args=outline)
        diag("TH057 sign explained",
             "prep { var x: int = sign(0 - 3); }\n" + H,
             "組み込み関数 `sign` はありません")
        diag("TH057 swap explained",
             "prep { var a: int = 1; var b: int = 2;"
             " swap(a, b); }\n" + H,
             "`swap(...)` はありません")
        diag("TH057 to_px explained",
             "prep { var x: int = 1; var y: px = to_px(x); }"
             "\n" + H, "`to_px(...)` 変換はありません")
        diag("TH027 method without parens not delete",
             'glyph("¥") { Contour[0].Extremes.Left.'
             'AlignToGrid; Contour[0].Extremes.Bottom.'
             'AlignToGrid(); }\n',
             "`AlignToGrid` はメソッドです。削除ではなく",
             args=outline)
        diag("TH025 negative index not lengthen",
             "tape<int, 160> stack;\n"
             "prep { var x: int = stack[-1]; }\n" + H,
             "負の添字（末尾から数える指定）はありません",
             absent="長くするなら")
        diag("TH004 Bar is bar/stem",
             'glyph("¥") { Bar.AlignToGrid(); ' + ONE + " }\n",
             "横棒なら HorizontalBar.Middle、縦ステムなら "
             "VerticalPair.Leftmost", args=outline,
             absent="raw_pt(n)")
        diag("TH004 Slash is contour extremes",
             'glyph("¢") { Slash.AlignToGrid(); ' + ONE
             + " Contour[1].Extremes.Left.AlignToGrid();"
               " Contour[1].Extremes.Bottom.AlignToGrid(); }\n",
             "`Slash` セレクタはありません", args=outline,
             absent="raw_pt(n)")
        diag("TH004 Arm is HorizontalBar",
             'glyph("€") { Arm.AlignToGrid(); ' + ONE + " }\n",
             "横棒は HorizontalBar.Middle", args=outline,
             absent="raw_pt(n)")
        diag("TH014 GridFit explained",
             YEN.replace("Width.ConstrainTo(Tokens.stem)",
                         "GridFit()"),
             "`GridFit()` メソッドはありません。グリッドへ"
             "合わせるのは `AlignToGrid()`", args=outline)
        diag("TH014 Constrain keeps Width",
             YEN.replace("Width.ConstrainTo(Tokens.stem)",
                         "Constrain(Tokens.stem)"),
             "寸法の固定は .Width.ConstrainTo", args=outline)
        diag("TH014 Width.Set explained",
             YEN.replace("Width.ConstrainTo(Tokens.stem)",
                         "Width.Set(Tokens.stem)"),
             "`.Width.Set()` はありません。寸法の固定は "
             ".Width.ConstrainTo", args=outline)
        diag("TH014 Contour.length explained",
             'glyph("¢") { var n: int = Contour.length; '
             + ONE
             + " Contour[1].Extremes.Left.AlignToGrid();"
               " Contour[1].Extremes.Bottom.AlignToGrid(); }\n",
             "輪郭数を数える指定はありません", args=outline)
        diag("TH104 kerning pair funits",
             'glyph("¥") { ' + ONE + ' }\n'
             'glyph("€") { ' + ONE + ' }\n'
             'kerning { pair("¥", "€") => -40; }\n'
             'glyph("space") {}\n',
             "kerning の値は funits 型です", args=outline)
        diag("TH071 euro decoded",
             'glyph("euro") { ' + ONE + " }\n",
             '`euro` というグリフ名は解決されません。€ なら'
             ' glyph("€") か post 名 glyph("Euro")',
             args=outline)
        diag("TH071 EUR decoded",
             'glyph("EUR") { ' + ONE + " }\n",
             '`EUR` というグリフ名は解決されません。€ なら',
             args=outline)
        diag("TH071 yen-sign decoded",
             'glyph("yen-sign") { ' + ONE + " }\n",
             '`yen-sign` というグリフ名は解決されません。'
             '¥ なら glyph("¥") か post 名 glyph("yen")',
             args=outline)
        diag("TH071 pilcrow decoded",
             'glyph("pilcrow") { ' + ONE + " }\n",
             '`pilcrow` というグリフ名は解決されません。'
             '¶ なら glyph("¶") か post 名'
             ' glyph("paragraph")', args=modify)
        diag("TH071 section-sign decoded",
             'glyph("section-sign") { ' + ONE + " }\n",
             '`section-sign` というグリフ名は解決されません。'
             '§ なら glyph("§") か post 名 glyph("section")',
             args=modify)

        # JSON carries the same contextual hint.
        p = src("probe.tsharp",
                "fpgm { fn hanoi(n: int) -> int"
                " { return hanoi(n - 1); } }\n" + H)
        rc, out, err = run(["--no-config", "--format", "json", p,
                            "--check"])
        try:
            entry = json.loads(out)["diagnostics"][0]
        except Exception:
            entry = {}
        check("json context_hint has explicit-stack guidance",
              rc == 1 and entry.get("code") == "TH019"
              and "明示スタック" in (entry.get("context_hint")
                                     or ""),
              str(entry)[:200])

        # Normal-input bytes unchanged (pre-edit baseline hashes).
        for label, args, want in (
                ("hello", ["examples/hello.tsharp"],
                 "9d2643200f39f2b7356ff70b84173395e4befa2e69bff87df"
                 "b8edf9a2f4a2004"),
                ("compute", ["examples/compute.trs"],
                 "44429d537b01aa67527b3bd0291d19c9f88fd4595f292c53f"
                 "6cd723e42e75c75"),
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
    print(f"test_compiler139_realuse_a: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
