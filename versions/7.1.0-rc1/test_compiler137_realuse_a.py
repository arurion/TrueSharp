#!/usr/bin/env python3
"""compiler137 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on fonts/examples
different from compiler130-136 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck, Langton's ant, Minsky
machine; DejaVu/Liberation/Free/Noto faces already used there):

1. Turing-complete play: an abelian sandpile (64 chips on the
   centre of a 9x9 grid, stabilised by repeated toppling;
   final centre 0, max 2, total 64, verified against an
   independent Python simulation), outline borrowed from
   Liberation Serif Bold Italic glyph R.  A first attempt with
   Noto Serif Display Bold was refused for UPEM 1000 != 2048
   with a specific hint (already good, no fix needed).
2. Easier hinting: $ / ? / # from cmr10 (Computer Modern,
   3/2/2 contours, per-contour extremes), a stem token on #,
   ppem bands on $.
3. Modifying an existing font: DejaVu Sans Bold (UPEM 2048,
   6,196 glyphs) glyphs germandbls and ae, keep-append.
   An IPA Gothic attempt was refused over its post '.null'
   name with a specific hint (already good, no fix needed).

Friction found was diagnostic, not semantic.  Probing the
natural next spellings showed bare/generic diagnostics for:
not/and/or landing on the following token, elsif/unless,
foreach, try/catch/throw, import/include, access modifiers,
lambdas, 1e3, 0o17, .5.px, Array/Vec tape guesses, ${...}
interpolation, $names, spread/varargs ..., in/is operators,
Go-style fn return types, when (size), println/assert/sqrt/
pow/clamp/exit/Anchor builtins, console.log, Point[n], a
bare token in ConstrainTo(stem), Dot/*Edge/StemWidth/Bounds
selectors (generic hint sent them to raw_pt), .Points[n],
Extremes.Left.X, MoveX/Nudge/Pin/SnapToPixel methods
(ShiftLeft did-you-meaned to Shift, dropping the direction),
glyph("ss"), and TH040 twins beyond digits (ß/germandbls,
æ/ae, §/section).  These tests pin the diag-catalog fixes;
normal-input output bytes are unchanged (hashes compared in
the report).  Not a GA/freeze/completion declaration.
"""
from __future__ import annotations
import hashlib, json, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
SERIF_BI = Path("/usr/share/fonts/truetype/liberation/"
                "LiberationSerif-BoldItalic.ttf")
CMR = Path("/usr/share/fonts/truetype/lyx/cmr10.ttf")
DV_BOLD = Path("/usr/share/fonts/truetype/dejavu/"
               "DejaVuSans-Bold.ttf")
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, cwd=None):
    r = subprocess.run(CLI + args, capture_output=True, text=True,
                       cwd=cwd or ROOT)
    return r.returncode, r.stdout, r.stderr


SANDPILE = """\
// Abelian sandpile: 64 chips on centre of 9x9, stabilise.
tape<int, 81> grid;
prep {
  var i: int = 0;
  while (i < 81) { grid[i] = 0; i += 1; }
  grid[40] = 64;
  var changed: int = 1;
  var rounds: int = 0;
  while (changed > 0) {
    changed = 0;
    rounds += 1;
    var y: int = 1;
    while (y < 8) {
      var x: int = 1;
      while (x < 8) {
        var idx: int = y * 9 + x;
        if (grid[idx] >= 4) {
          var give: int = grid[idx] / 4;
          grid[idx] -= give * 4;
          grid[idx - 9] += give;
          grid[idx + 9] += give;
          grid[idx - 1] += give;
          grid[idx + 1] += give;
          changed = 1;
        }
        x += 1;
      }
      y += 1;
    }
  }
  grid[80] = rounds;
}
glyph("R") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
  compute {
    var centre: int = grid[40];
    Contour[0].Extremes.Left.ShiftX(cast<px>(centre % 3));
  }
}
glyph("space") {}
"""

HINT = """\
tokens {
  val stem = 90.funits;
}
glyph("$") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
  Contour[2].Extremes.Left.AlignToGrid();
  Contour[2].Extremes.Bottom.AlignToGrid();
  when (ppem) {
    in 9..12 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 13..20 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }
}
glyph("?") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
}
glyph("#") {
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
}
glyph("space") {}
"""

MODIFY = """\
glyph("ß") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
}
glyph("æ") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
  Contour[2].Extremes.Left.AlignToGrid();
  Contour[2].Extremes.Bottom.AlignToGrid();
}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')
AMP = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();'
       ' Contour[1].Extremes.Left.AlignToGrid();'
       ' Contour[1].Extremes.Bottom.AlignToGrid();')


def main():
    for label, font in (("LiberationSerif-BoldItalic", SERIF_BI),
                        ("cmr10", CMR),
                        ("DejaVuSans-Bold", DV_BOLD)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent simulation of the sandpile.
    g = [0] * 81
    g[40] = 64
    rounds = 0
    while True:
        changed = 0
        rounds += 1
        for y in range(1, 8):
            for x in range(1, 8):
                idx = y * 9 + x
                if g[idx] >= 4:
                    give = g[idx] // 4
                    g[idx] -= give * 4
                    for d in (-9, 9, -1, 1):
                        g[idx + d] += give
                    changed = 1
        if not changed:
            break
    check("sandpile simulation stabilises",
          rounds == 6 and g[40] == 0 and sum(g) == 64
          and max(g) == 2, f"rounds={rounds} centre={g[40]}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: abelian sandpile -------
        pile = src("sandpile.trs", SANDPILE)
        rc, out, err = run(["--no-config", pile,
                            "--outline-font", str(SERIF_BI),
                            "-o", str(tmp / "sandpile.ttf")])
        check("sandpile standalone (Liberation Serif Bold Italic R)",
              rc == 0 and (tmp / "sandpile.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "sandpile.ttf"))
            check("sandpile glyphs + R instructions + prep",
                  f.getGlyphOrder() == [".notdef", "R", "space"]
                  and len(f["glyf"]["R"].program.bytecode) > 0
                  and len(f["prep"].program.bytecode) > 0,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "sandpile.ttf").read_bytes()).hexdigest()
            check("sandpile bytes unchanged from pre-edit baseline",
                  got == "01241d4a12dd94e89c872fb1c3ebb7ee7fb4d"
                         "fe914306b69a3a692a40032bfb3", got[:16])

        # --- 2. Hinting: $/?/#, token, ppem bands --------------
        hint = src("hint.tsharp", HINT)
        rc, out, err = run(["--no-config", hint,
                            "--outline-font", str(CMR),
                            "-o", str(tmp / "hint.ttf")])
        check("hinting standalone (cmr10)",
              rc == 0 and (tmp / "hint.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "hint.ttf"))
            check("hint cvt stem token + glyph order",
                  list(f["cvt "].values) == [90]
                  and f.getGlyphOrder()
                  == [".notdef", "$", "?", "#", "space"],
                  str(list(f["cvt "].values)))
            got = hashlib.sha256(
                (tmp / "hint.ttf").read_bytes()).hexdigest()
            check("hint bytes unchanged from pre-edit baseline",
                  got == "2c108a600933df59d1f3c68a5f49da44767f6"
                         "c2042555d9e8bad2144493eccb8", got[:16])

        # --- 3. Modify DejaVu Sans Bold germandbls + ae --------
        mod = src("modify.tsharp", MODIFY)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(DV_BOLD), "-o",
                            str(tmp / "DejaVuBold-hinted.ttf")])
        check("modify DejaVu Sans Bold germandbls+ae", rc == 0
              and (tmp / "DejaVuBold-hinted.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(DV_BOLD))
            after = TTFont(str(tmp / "DejaVuBold-hinted.ttf"))
            check("modify grew germandbls/ae instructions, kept glyphs",
                  len(after["glyf"]["germandbls"].program.bytecode)
                  > len(before["glyf"]["germandbls"].program.bytecode)
                  and len(after["glyf"]["ae"].program.bytecode)
                  > len(before["glyf"]["ae"].program.bytecode)
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs
                  and len(after["fpgm"].program.bytecode)
                  == len(before["fpgm"].program.bytecode))
            got = hashlib.sha256(
                (tmp / "DejaVuBold-hinted.ttf").read_bytes()
            ).hexdigest()
            check("modify bytes unchanged from pre-edit baseline",
                  got == "432da9104ac35c456b3b23877dbf4efee47a3"
                         "bdc7975cc5525f3f5ac02a83bc3", got[:16])

        # --- Diagnostic friction --------------------------------
        def diag(name, text, needle, args=(), absent=None):
            p = src("probe.tsharp", text)
            rc, out, err = run(["--no-config", p, "--check", *args])
            check(name, rc == 1 and needle in err
                  and (absent is None or absent not in err),
                  err.strip()[:240])
            return err

        outline = ("--outline-font", str(CMR))
        modify = ("--input-font", str(DV_BOLD))
        diag("TH001 not explained at following token",
             "prep { var b: bool = not true; }\n" + H,
             "論理演算子に `not` はありません")
        diag("TH001 elsif explained",
             "prep { var x: int = 1; if (x == 0) { x = 2; }"
             " elsif (x == 1) { x = 3; } }\n" + H,
             "`elsif` はありません")
        diag("TH001 unless explained",
             "prep { var x: int = 1; unless (x == 0)"
             " { x = 2; } }\n" + H, "`unless` はありません")
        diag("TH001 foreach explained",
             "tape<int, 9> g;\n"
             "prep { foreach (var v: int in g) { } }\n" + H,
             "foreach / for-each はありません")
        diag("TH001 try explained",
             "prep { try { var x: int = 1; } catch { } }\n" + H,
             "例外（try / catch / throw）はありません")
        diag("TH001 import explained",
             "import foo;\n" + H, "import / include はありません")
        diag("TH001 public explained",
             "fpgm { public fn f() -> int { return 1; } }\n" + H,
             "アクセス修飾子（public / private 等）はありません")
        diag("TH001 lambda explained",
             "prep { var f: int = (x) => x + 1; }\n" + H,
             "ラムダ式はありません")
        diag("TH001 scientific explained",
             "prep { var x: int = 1e3; }\n" + H,
             "指数表記（1e3 等）はありません")
        diag("TH001 octal explained",
             "prep { var x: int = 0o17; }\n" + H,
             "8進リテラル `0o...` はありません")
        diag("TH001 leading dot explained",
             'glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
             " Baseline.AlignToGrid(); when (ppem)"
             " { in 9..12 => VerticalPair.Leftmost.Inner."
             "ShiftX(.5.px); } }\n",
             "小数点から始まるリテラル（.5.px 等）はありません")
        diag("TH001 Array tape explained",
             "Array<int, 81> g;\n" + H, "配列型は tape だけです")
        diag("TH001 Vec tape explained",
             "Vec<int> g;\n" + H, "配列型は tape だけです")
        diag("TH001 interpolation explained",
             'prep { var x: int = 1; var s: int = "${x}"; }\n'
             + H, "文字列補間 `${...}` はありません")
        diag("TH001 dollar var explained",
             "prep { var $x: int = 1; }\n" + H,
             "`$` 始まりの名前はありません")
        diag("TH001 spread explained",
             "fpgm { fn f(a: int) -> int { return a; } }\n"
             "prep { var x: int = f(...1); }\n" + H,
             "`...`（スプレッド / 可変長引数）はありません")
        diag("TH001 varargs explained",
             "fpgm { fn f(...xs: int) -> int { return 1; } }\n"
             + H, "`...`（スプレッド / 可変長引数）はありません")
        diag("TH001 in operator explained",
             "tape<int, 9> g;\nprep { var b: bool = 1 in g; }\n"
             + H, "所属演算子 `in` はありません")
        diag("TH001 is operator explained",
             "prep { var x: int = 1; var b: bool = x is 1; }\n"
             + H, "`is` 演算子はありません")
        diag("TH001 go return type explained",
             "fpgm { fn f() int { return 1; } }\n" + H,
             "戻り値型は矢印で書きます")
        diag("TH001 when size explained",
             'glyph("$") { ' + AMP
             + " Contour[2].Extremes.Left.AlignToGrid();"
             " Contour[2].Extremes.Bottom.AlignToGrid();"
             " when (size) { in 9..12 =>"
             " Contour[0].Extremes.Left.ShiftX(0.5.px); } }\n",
             "when の条件は ppem の帯だけです", args=outline)
        diag("TH057 println explained",
             "prep { println(64); }\n" + H,
             "組み込み関数 `println` はありません")
        diag("TH057 assert explained",
             "prep { var x: int = 64; assert(x == 64); }\n" + H,
             "`assert` はありません")
        diag("TH057 sqrt explained",
             "prep { var x: int = sqrt(64); }\n" + H,
             "組み込み関数 `sqrt` はありません")
        diag("TH057 clamp explained",
             "prep { var x: int = clamp(64, 0, 9); }\n" + H,
             "組み込み関数 `clamp` はありません")
        diag("TH057 exit explained",
             "prep { exit(0); }\n" + H, "`exit` はありません")
        diag("TH057 Anchor explained",
             'glyph("$") { Anchor(0).AlignToGrid();'
             " Baseline.AlignToGrid(); }\n",
             "`Anchor(...)` セレクタはありません", args=outline)
        diag("TH010 console.log explained",
             "prep { console.log(64); }\n" + H,
             "`console.log` のような出力手段はありません")
        diag("TH010 Point index explained",
             'glyph("$") { Point[0].AlignToGrid();'
             " Baseline.AlignToGrid(); }\n",
             "`Point[n]` のような頂点指定はありません",
             args=outline)
        diag("TH010 bare token in ConstrainTo explained",
             "tokens { val stem = 90.funits; }\n"
             'glyph("#") { VerticalPair.Leftmost.Width.'
             "ConstrainTo(stem); " + AMP + " }\n",
             "トークン `stem` の参照は裸の名前ではなく"
             " `Tokens.stem` です", args=outline)
        diag("TH004 Dot is a contour",
             'glyph("?") { Dot.AlignToGrid(); ' + AMP + " }\n",
             "`Dot` セレクタはありません。点（ドット）は"
             "独立した輪郭です", args=outline,
             absent="raw_pt(n)")
        diag("TH004 TopEdge is Extremes side",
             'glyph("$") { TopEdge.AlignToGrid();'
             " Baseline.AlignToGrid(); }\n",
             "`TopEdge` セレクタはありません", args=outline,
             absent="raw_pt(n)")
        diag("TH004 StemWidth is VerticalPair width",
             'glyph("#") { StemWidth.ConstrainTo(Tokens.stem);'
             " Baseline.AlignToGrid(); }\n",
             "ステム幅は VerticalPair.Leftmost.Width."
             "ConstrainTo", args=outline, absent="raw_pt(n)")
        diag("TH004 Bounds is Extremes",
             'glyph("$") { Bounds.Left.AlignToGrid();'
             " Baseline.AlignToGrid(); }\n",
             "`Bounds` セレクタはありません", args=outline,
             absent="raw_pt(n)")
        diag("TH014 Points member explained",
             'glyph("$") { Contour[0].Points[0].AlignToGrid();'
             " Baseline.AlignToGrid(); }\n",
             "`.Points[n]` のような頂点指定はありません",
             args=outline)
        diag("TH014 Extremes.Left.X explained",
             'glyph("$") { Contour[0].Extremes.Left.X.'
             "AlignToGrid(); Baseline.AlignToGrid(); }\n",
             "辺に `.X` は付きません", args=outline)
        diag("TH014 MoveX explained",
             'glyph("$") { ' + AMP
             + " Contour[0].Extremes.Left.MoveX(0.5.px); }\n",
             "`MoveX()` メソッドはありません。変位は ShiftX",
             args=outline)
        diag("TH014 ShiftLeft keeps direction",
             'glyph("$") { ' + AMP
             + " Contour[0].Extremes.Left.ShiftLeft(0.5.px); }\n",
             "向きは負の量の符号で表してください", args=outline,
             absent="もしかして `Shift`")
        diag("TH014 Pin explained",
             'glyph("$") { Contour[0].Extremes.Left.Pin();'
             " Baseline.AlignToGrid(); }\n",
             "`Pin()` メソッドはありません", args=outline)
        diag("TH014 SnapToPixel explained",
             'glyph("$") { Contour[0].Extremes.Left.'
             "SnapToPixel(); Baseline.AlignToGrid(); }\n",
             "`SnapToPixel()` メソッドはありません",
             args=outline)
        diag("TH040 germandbls and ß same codepoint",
             'glyph("ß") { Contour[0].Extremes.Left.'
             "AlignToGrid(); Contour[0].Extremes.Bottom."
             "AlignToGrid(); }\n"
             'glyph("germandbls") { Contour[0].Extremes.Left.'
             "AlignToGrid(); Contour[0].Extremes.Bottom."
             "AlignToGrid(); }\n",
             "`germandbls` と `ß` は同じコードポイント U+00DF",
             args=modify)
        diag("TH040 ae and æ same codepoint",
             MODIFY + 'glyph("ae") { Contour[0].Extremes.Left.'
             "AlignToGrid(); Contour[0].Extremes.Bottom."
             "AlignToGrid(); Contour[1].Extremes.Left."
             "AlignToGrid(); Contour[1].Extremes.Bottom."
             "AlignToGrid(); Contour[2].Extremes.Left."
             "AlignToGrid(); Contour[2].Extremes.Bottom."
             "AlignToGrid(); }\n",
             "`ae` と `æ` は同じコードポイント U+00E6",
             args=modify)
        diag("TH040 section and § same codepoint",
             'glyph("§") { ' + AMP + " }\n"
             'glyph("section") { ' + AMP + " }\n",
             "`section` と `§` は同じコードポイント U+00A7",
             args=modify)
        diag("TH071 ss digraph decoded",
             'glyph("ss") { Contour[0].Extremes.Left.'
             "AlignToGrid(); Contour[0].Extremes.Bottom."
             "AlignToGrid(); }\n",
             '`ss` というグリフ名は解決されません。ß なら'
             ' glyph("ß") か post 名 glyph("germandbls")',
             args=modify)

        # JSON carries the same contextual hint.
        p = src("probe.tsharp", "prep { println(64); }\n" + H)
        rc, out, err = run(["--no-config", "--format", "json", p,
                            "--check"])
        try:
            entry = json.loads(out)["diagnostics"][0]
        except Exception:
            entry = {}
        check("json context_hint has println guidance",
              rc == 1 and entry.get("code") == "TH057"
              and "println" in (entry.get("context_hint") or ""),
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
    print(f"test_compiler137_realuse_a: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
