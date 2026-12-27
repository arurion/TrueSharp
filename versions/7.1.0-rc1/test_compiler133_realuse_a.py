#!/usr/bin/env python3
"""compiler133 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on fonts/examples
different from compiler130 (DejaVu Sans/Serif, fib+Collatz),
compiler131 (Liberation Serif / Noto Sans, bubble sort, n/x/zero)
and compiler132 (Liberation Sans Bold / FreeSans, Rule 110,
m/u/k):

1. Turing-complete play: Conway's Game of Life glider on an 8x8
   torus for 4 generations (live=5, weighted index sum=107, so
   the displacement is cast<px>(107 % 3) = 2px), outline borrowed
   from DejaVu Sans Mono glyph Q.
2. Easier hinting: lowercase a/t/s from Liberation Sans Italic,
   token stem width on t, ppem bands, per-contour extremes on
   the curved a/s.
3. Modifying an existing font: FreeMono Bold (UPEM 1000, 3,488
   glyphs) glyphs M and w, keep-append.

Friction found was diagnostic, not semantic.  The italic "a"
first failed TH002 at its closing brace without naming the
glyph; Extremes.Leftmost and VerticalPair.Leftmost.ShiftX (no
.Inner) got no hint at all; unit-suffix slips (180.funit,
180.pt, 1.pixels) were a bare TH059; metrics advance without
.funits got no hint (with .px, a misleading cast hint);
var x: px = 1 got no hint; and a second batch of other-language
habits (elif, ternary, # comment, 1_000, glyph(H), fn outside
fpgm, px(x) cast style, True/None, len/min/abs/print, for-in,
undeclared loop variable, trailing comma, ";" after a block,
metrics ":", kerning "=", string variable, duplicate glyph,
if (x)) all read as generic errors.  These tests pin the
diag-catalog fixes; normal-input output bytes are unchanged
(hashes compared in the report).
Not a GA/freeze/completion declaration.
"""
from __future__ import annotations
import hashlib, json, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
MONO = Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf")
ITALIC = Path(
    "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf")
FREEMONO_BOLD = Path(
    "/usr/share/fonts/truetype/freefont/FreeMonoBold.ttf")
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, cwd=None):
    r = subprocess.run(CLI + args, capture_output=True, text=True,
                       cwd=cwd or ROOT)
    return r.returncode, r.stdout, r.stderr


LIFE = """\
// Conway's Game of Life: glider on an 8x8 torus, 4 generations
// (a glider returns to its shape translated by (+1,+1)).
tape<int, 130> board;
fpgm {
  fn next_state(alive: int, neighbours: int) -> int {
    if (alive == 1) {
      if (neighbours == 2) { return 1; }
      if (neighbours == 3) { return 1; }
      return 0;
    }
    if (neighbours == 3) { return 1; }
    return 0;
  }
}
prep {
  board[1] = 1;
  board[10] = 1;
  board[16] = 1;
  board[17] = 1;
  board[18] = 1;
  for (var gen: int = 0; gen < 4; gen += 1) {
    for (var y: int = 0; y < 8; y += 1) {
      for (var x: int = 0; x < 8; x += 1) {
        var n: int = 0;
        for (var dy: int = 0; dy < 3; dy += 1) {
          for (var dx: int = 0; dx < 3; dx += 1) {
            if (dx != 1 || dy != 1) {
              var nx: int = (x + dx + 7) % 8;
              var ny: int = (y + dy + 7) % 8;
              n += board[ny * 8 + nx];
            }
          }
        }
        board[64 + y * 8 + x] = next_state(board[y * 8 + x], n);
      }
    }
    for (var i: int = 0; i < 64; i += 1) {
      board[i] = board[64 + i];
    }
  }
}
glyph("Q") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
  compute {
    var live: int = 0;
    var weighted: int = 0;
    var k: int = 0;
    while (k < 64) {
      live += board[k];
      weighted += board[k] * k;
      k += 1;
    }
    board[128] = live;
    board[129] = weighted;
    Contour[0].Extremes.Left.ShiftX(cast<px>(weighted % 3));
  }
}
glyph("space") {}
"""

ITALIC_SRC = """\
tokens {
  val stem = 240.funits;
}
glyph("a") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
  when (ppem) {
    in 9..12 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 13..20 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }
}
glyph("t") {
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
  VerticalPair.Rightmost.AlignToGrid();
  Baseline.AlignToGrid();
  when (ppem) {
    in 9..12 => VerticalPair.Leftmost.Inner.ShiftX(0.5.px);
  }
}
glyph("s") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
}
glyph("space") {}
"""

MODIFY = """\
glyph("M") {
  VerticalPair.Leftmost.AlignToGrid();
  VerticalPair.Rightmost.AlignToGrid();
  Baseline.AlignToGrid();
}
glyph("w") {
  VerticalPair.Leftmost.AlignToGrid();
  VerticalPair.Rightmost.AlignToGrid();
  Baseline.AlignToGrid();
}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')


def main():
    for label, font in (("DejaVuSansMono", MONO),
                        ("LiberationSans-Italic", ITALIC),
                        ("FreeMonoBold", FREEMONO_BOLD)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: Game of Life glider -------
        life = src("life.trs", LIFE)
        rc, out, err = run(["--no-config", life, "--outline-font",
                            str(MONO), "-o", str(tmp / "life.ttf")])
        check("life glider standalone (DejaVu Sans Mono Q)",
              rc == 0 and (tmp / "life.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "life.ttf"))
            check("life glyphs + Q instructions + fpgm/prep",
                  f.getGlyphOrder() == [".notdef", "Q", "space"]
                  and len(f["glyf"]["Q"].program.bytecode) > 0
                  and len(f["fpgm"].program.bytecode) > 0
                  and len(f["prep"].program.bytecode) > 0,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "life.ttf").read_bytes()).hexdigest()
            check("life bytes unchanged from pre-edit baseline",
                  got == "2a4bbffb12276bec16c5f5f5cce6ffe860102c"
                         "bb1b73a955aa32d75dad61a3a4", got[:16])

        # --- 2. Hinting: italic a/t/s, token, ppem bands --------
        ital = src("italic.tsharp", ITALIC_SRC)
        rc, out, err = run(["--no-config", ital, "--outline-font",
                            str(ITALIC), "-o",
                            str(tmp / "italic.ttf")])
        check("a/t/s hinting standalone (Liberation Sans Italic)",
              rc == 0 and (tmp / "italic.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "italic.ttf"))
            check("italic cvt stem token + glyph order",
                  list(f["cvt "].values) == [240]
                  and f.getGlyphOrder()
                  == [".notdef", "a", "t", "s", "space"],
                  str(list(f["cvt "].values)))

        # The TH002 that led here must name the glyph.
        bad_a = src("bad-a.tsharp",
                    'glyph("a") {\n'
                    '  VerticalPair.Leftmost.AlignToGrid();\n'
                    '  Baseline.AlignToGrid();\n'
                    '}\nglyph("space") {}\n')
        rc, out, err = run(["--no-config", bad_a, "--outline-font",
                            str(ITALIC), "--check"])
        check("TH002 names the failing glyph",
              rc == 1 and "TH002" in err
              and "グリフ `a` で未拘束" in err,
              err.strip()[:200])

        # --- 3. Modify FreeMono Bold M + w ----------------------
        mod = src("modify.tsharp", MODIFY)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(FREEMONO_BOLD), "-o",
                            str(tmp / "FreeMonoBold-hinted.ttf")])
        check("modify FreeMono Bold M+w", rc == 0
              and (tmp / "FreeMonoBold-hinted.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(FREEMONO_BOLD))
            after = TTFont(str(tmp / "FreeMonoBold-hinted.ttf"))
            check("modify grew M/w instructions, kept glyph count",
                  len(after["glyf"]["M"].program.bytecode)
                  > len(before["glyf"]["M"].program.bytecode)
                  and len(after["glyf"]["w"].program.bytecode)
                  > len(before["glyf"]["w"].program.bytecode)
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs
                  and len(after["fpgm"].program.bytecode)
                  == len(before["fpgm"].program.bytecode))

        # --- Diagnostic friction --------------------------------
        def diag(name, text, needle, args=()):
            p = src("probe.tsharp", text)
            rc, out, err = run(["--no-config", p, "--check", *args])
            check(name, rc == 1 and needle in err,
                  err.strip()[:240])
            return err

        diag("TH014 Extremes.Leftmost explained",
             'glyph("H") { Contour[0].Extremes.Leftmost'
             '.AlignToGrid(); Baseline.AlignToGrid(); }\n',
             "`Extremes.Left`")
        diag("TH014 ShiftX without Inner explained",
             'glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
             ' Baseline.AlignToGrid();'
             ' VerticalPair.Leftmost.ShiftX(0.5.px); }\n',
             "VerticalPair.Leftmost.Inner.ShiftX")
        diag("TH014 HorizontalBar.Top explained",
             'glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
             ' HorizontalBar.Top.AlignToGrid(); }\n',
             "HorizontalBar のメンバーは Middle")
        diag("TH059 180.funit explained",
             "tokens { val stem = 180.funit; }\n" + H,
             "単位サフィックス `.funit`")
        diag("TH059 1.pixels explained",
             'glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
             ' Baseline.AlignToGrid();'
             ' VerticalPair.Leftmost.Inner.ShiftX(1.pixels); }\n',
             "フォント単位は `.funits`")
        diag("TH104 metrics advance bare number explained",
             'metrics("H") { advance = 1400; }\n' + H,
             "metrics の advance は funits 型")
        diag("TH104 metrics advance px explained as funits",
             'metrics("H") { advance = 1400.px; }\n' + H,
             "metrics の advance は funits 型")
        diag("TH104 var px = 1 explained",
             "prep { var x: px = 1; }\n" + H, "例: 1.px")
        diag("TH104 var funits = 180 explained",
             "prep { var x: funits = 180; }\n" + H,
             "例: 180.funits")
        diag("TH001 elif explained",
             "prep { var x: int = 1; if (x == 1) { x = 2; }"
             " elif (x == 2) { x = 3; } }\n" + H, "`else if")
        diag("TH001 ternary explained",
             "prep { var x: int = 1;"
             " var y: int = x > 0 ? 1 : 2; }\n" + H,
             "三項演算子")
        diag("TH001 hash comment explained",
             "# hello\n" + H, "`//`")
        diag("TH001 underscore number explained",
             "prep { var x: int = 1_000; }\n" + H, "`_` 区切り")
        diag("TH001 glyph(H) explained",
             "glyph(H) { VerticalPair.Leftmost.AlignToGrid();"
             " Baseline.AlignToGrid(); }\n", 'glyph("H")')
        diag("TH001 fn in prep explained",
             "prep { fn f(a: int) -> int { return a; }"
             " var x: int = f(1); }\n" + H,
             "関数定義は fpgm ブロックの中だけ")
        diag("TH001 px(x) cast style explained",
             "prep { var x: int = 1; var y: px = px(x); }\n" + H,
             "`cast<px>(...)`")
        diag("TH001 for-in explained",
             "prep { var s: int = 0;"
             " for (i in 0..3) { s += i; } }\n" + H,
             "for-in / 範囲ループはありません")
        diag("TH001 if without parens explained",
             "prep { var x: int = 1; if x > 0 { x = 2; } }\n" + H,
             "条件は括弧で囲みます")
        diag("TH001 pow explained",
             "prep { var x: int = 2 ** 3; }\n" + H, "累乗演算子")
        diag("TH001 metrics colon explained",
             'metrics("H") { advance: 1400.funits; }\n' + H,
             "`advance = 1400.funits;`")
        diag("TH001 kerning = explained",
             'kerning { pair("H", "H") = -40.funits; }\n' + H,
             "`=>`")
        diag("TH001 string variable explained",
             'prep { var s: int = "hi"; }\n' + H,
             "文字列型はありません")
        diag("TH001 semicolon after block explained",
             H.rstrip() + " ;\n", "セミコロンは付けません")
        diag("TH001 trailing comma explained",
             "fpgm { fn f(a: int) -> int { return a; } }\n"
             "prep { var x: int = f(1,); }\n" + H, "末尾カンマ")
        diag("TH010 True explained",
             "prep { var b: bool = True; }\n" + H, "`true`")
        diag("TH010 None explained",
             "prep { var x: int = None; }\n" + H,
             "null / None に当たる値はなく")
        diag("TH010 undeclared loop variable explained",
             "prep { var s: int = 0;"
             " for (i = 0; i < 3; i += 1) { s += i; } }\n" + H,
             "for (var i: int = 0;")
        diag("TH057 len explained",
             "tape<int, 4> t;\nprep { var x: int = len(t); }\n" + H,
             "`t.length`")
        diag("TH057 min explained",
             "prep { var x: int = min(1, 2); }\n" + H,
             "組み込み関数 `min` はありません")
        diag("TH050 duplicate glyph named",
             H + H, "グリフ `H` の宣言が重複")
        diag("TH107 if (x) explained",
             "prep { var x: int = 1; if (x) { x = 2; } }\n" + H,
             "if (x != 0)")

        # JSON carries the same contextual hint.
        p = src("probe.tsharp",
                'metrics("H") { advance = 1400; }\n' + H)
        rc, out, err = run(["--no-config", "--format", "json", p,
                            "--check"])
        try:
            entry = json.loads(out)["diagnostics"][0]
        except Exception:
            entry = {}
        check("json context_hint has metrics funits guidance",
              rc == 1 and entry.get("code") == "TH104"
              and "funits 型" in (entry.get("context_hint") or ""),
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
    print(f"test_compiler133_realuse_a: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
