#!/usr/bin/env python3
"""compiler135 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on fonts/examples
different from compiler130-134 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck; DejaVu/Liberation/FreeMono
Bold/Noto Serif):

1. Turing-complete play: Langton's ant, 60 steps on a flattened
   15x15 tape grid (14 black cells, ant at (8,7) facing north,
   verified against an independent Python simulation), outline
   borrowed from DejaVu Serif Bold glyph G; the black count
   drives cast<px>(black % 4) = 2px of displacement.
2. Easier hinting: lowercase e/g/r from Liberation Sans Bold
   Italic, token stem width on e, ppem bands, per-contour
   extremes for the e/g counters.
3. Modifying an existing font: FreeSans Bold Oblique (UPEM
   1000, 3,613 glyphs) glyphs Z and 7, keep-append.

Friction found was diagnostic, not semantic.  A compute local
shadowing a prep global was TH011 with no scope named; the e
counter contour's missing X anchor was TH002 (already explained
per-contour).  Probing the natural next spellings showed active
misguidance: grid[y, x] and x, y = ... were called trailing
commas, Extremes.Left.SnapToGrid() blamed the valid Left and
suggested Leftmost (Left/Right/Inner/Outer were missing from
the member list), Counter did-you-meaned to Contour, and
grid[y][x] was a bare TH004 at the tape declaration.  2-D tape
declarations, tape<tape<...>>, enum/struct, tuple returns,
destructuring, t.size, for-in ranges, repeat, !int flips,
const-in-prep, static, uint/char/string types, LeftStem/Bowl,
when (ppem < 13), in 9...12, ConstrainTo(Tokens.stem / 2), a
bare token reference inside tokens, glyph("\\u005A"), kerning
of undeclared glyphs and a missing-return path were all bare
or generic.  These tests pin the diag-catalog fixes;
normal-input output bytes are unchanged (hashes compared in
the report).  Not a GA/freeze/completion declaration.
"""
from __future__ import annotations
import hashlib, json, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
SERIF_B = Path("/usr/share/fonts/truetype/dejavu/"
               "DejaVuSerif-Bold.ttf")
SANS_BI = Path("/usr/share/fonts/truetype/liberation/"
               "LiberationSans-BoldItalic.ttf")
FREE_BI = Path("/usr/share/fonts/truetype/freefont/"
               "FreeSansBoldOblique.ttf")
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, cwd=None):
    r = subprocess.run(CLI + args, capture_output=True, text=True,
                       cwd=cwd or ROOT)
    return r.returncode, r.stdout, r.stderr


ANT = """\
// Langton's ant on a 15x15 tape grid, 60 steps.
tape<int, 256> grid;
fpgm {
  fn turn_right(d: int) -> int { return (d + 1) % 4; }
  fn turn_left(d: int) -> int { return (d + 3) % 4; }
}
prep {
  var x: int = 7;
  var y: int = 7;
  var dir: int = 0;
  for (var step: int = 0; step < 60; step += 1) {
    var idx: int = y * 15 + x;
    if (grid[idx] == 0) {
      dir = turn_right(dir);
      grid[idx] = 1;
    } else {
      dir = turn_left(dir);
      grid[idx] = 0;
    }
    if (dir == 0) { y -= 1; }
    if (dir == 1) { x += 1; }
    if (dir == 2) { y += 1; }
    if (dir == 3) { x -= 1; }
  }
  var black: int = 0;
  for (var i: int = 0; i < 225; i += 1) { black += grid[i]; }
  grid[240] = black;
  grid[241] = x;
  grid[242] = y;
  grid[243] = dir;
}
glyph("G") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  compute {
    var blacks: int = grid[240];
    Contour[0].Extremes.Left.ShiftX(cast<px>(blacks % 4));
  }
}
glyph("space") {}
"""

EGR = """\
tokens {
  val stem = 300.funits;
}
glyph("e") {
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
  when (ppem) {
    in 9..12 => VerticalPair.Leftmost.Inner.ShiftX(0.5.px);
    in 13..20 => VerticalPair.Leftmost.Inner.ShiftX(0.25.px);
  }
}
glyph("g") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
}
glyph("r") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
}
glyph("space") {}
"""

MODIFY = """\
glyph("Z") {
  VerticalPair.Leftmost.AlignToGrid();
  Baseline.AlignToGrid();
  CapHeight.AlignToGrid();
}
glyph("7") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')


def main():
    for label, font in (("DejaVuSerif-Bold", SERIF_B),
                        ("LiberationSans-BoldItalic", SANS_BI),
                        ("FreeSansBoldOblique", FREE_BI)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: Langton's ant ----------
        ant = src("ant.trs", ANT)
        rc, out, err = run(["--no-config", ant, "--outline-font",
                            str(SERIF_B), "-o", str(tmp / "ant.ttf")])
        check("langton ant standalone (DejaVu Serif Bold G)",
              rc == 0 and (tmp / "ant.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "ant.ttf"))
            check("ant glyphs + G instructions + fpgm/prep",
                  f.getGlyphOrder() == [".notdef", "G", "space"]
                  and len(f["glyf"]["G"].program.bytecode) > 0
                  and len(f["fpgm"].program.bytecode) > 0
                  and len(f["prep"].program.bytecode) > 0,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "ant.ttf").read_bytes()).hexdigest()
            check("ant bytes unchanged from pre-edit baseline",
                  got == "71c5e3945fb2164fe80d6edc685ae690f4e5da7"
                         "04033406a6e7c21f5158cd921", got[:16])

        # --- 2. Hinting: e/g/r, token, ppem bands --------------
        egr = src("egr.tsharp", EGR)
        rc, out, err = run(["--no-config", egr, "--outline-font",
                            str(SANS_BI), "-o",
                            str(tmp / "egr.ttf")])
        check("e/g/r hinting standalone (Liberation Sans Bold Italic)",
              rc == 0 and (tmp / "egr.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "egr.ttf"))
            check("egr cvt stem token + glyph order",
                  list(f["cvt "].values) == [300]
                  and f.getGlyphOrder()
                  == [".notdef", "e", "g", "r", "space"],
                  str(list(f["cvt "].values)))
            got = hashlib.sha256(
                (tmp / "egr.ttf").read_bytes()).hexdigest()
            check("egr bytes unchanged from pre-edit baseline",
                  got == "92c90b441c2c53cee83ea524239a90df6cc8ef2"
                         "48f6e3452679ff9517bc92ad5", got[:16])

        # --- 3. Modify FreeSans Bold Oblique Z + 7 -------------
        mod = src("modify.tsharp", MODIFY)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(FREE_BI), "-o",
                            str(tmp / "FreeSans-hinted.ttf")])
        check("modify FreeSans Bold Oblique Z+7", rc == 0
              and (tmp / "FreeSans-hinted.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(FREE_BI))
            after = TTFont(str(tmp / "FreeSans-hinted.ttf"))
            check("modify grew Z/seven instructions, kept glyph count",
                  len(after["glyf"]["Z"].program.bytecode)
                  > len(before["glyf"]["Z"].program.bytecode)
                  and len(after["glyf"]["seven"].program.bytecode)
                  > len(before["glyf"]["seven"].program.bytecode)
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs
                  and len(after["fpgm"].program.bytecode)
                  == len(before["fpgm"].program.bytecode))
            got = hashlib.sha256(
                (tmp / "FreeSans-hinted.ttf").read_bytes()
            ).hexdigest()
            check("modify bytes unchanged from pre-edit baseline",
                  got == "073bf5566be322c5f91299653a1e4f6864e5662"
                         "11e997dd5b5dcee23882595a3", got[:16])

        # --- Diagnostic friction --------------------------------
        def diag(name, text, needle, args=(), absent=None):
            p = src("probe.tsharp", text)
            rc, out, err = run(["--no-config", p, "--check", *args])
            check(name, rc == 1 and needle in err
                  and (absent is None or absent not in err),
                  err.strip()[:240])
            return err

        outline = ("--outline-font", str(SANS_BI))
        diag("TH001 2d tape decl explained",
             "tape<int, 15> grid[15];\n" + H, "2次元 tape はありません")
        diag("TH103 tape of tape explained",
             "tape<tape<int, 15>, 15> grid;\n" + H,
             "要素型に tape は使えません")
        diag("TH001 multi index not trailing comma",
             "tape<int, 225> g;\nprep { g[7, 7] = 1; }\n" + H,
             "多次元インデックス", absent="末尾カンマ")
        diag("TH004 nested index explained",
             "tape<int, 225> g;\nprep { g[7][7] = 1; }\n" + H,
             "多重インデックス `grid[y][x]`")
        diag("TH001 enum explained",
             "enum Dir { North, East, South, West }\n" + H,
             "`enum` はありません")
        diag("TH001 struct explained",
             "struct Ant { x: int, y: int }\n" + H,
             "`struct` はありません")
        diag("TH001 tuple return explained",
             "fpgm { fn mv(x: int) -> (int, int) "
             "{ return (x, x); } }\n" + H,
             "タプル戻り値はありません")
        diag("TH001 destructure not trailing comma",
             "prep { var x: int = 0; var y: int = 0; "
             "x, y = y, x; }\n" + H,
             "分割代入はありません", absent="末尾カンマ")
        diag("TH001 trailing comma still explained",
             "fpgm { fn f(a: int) -> int { return a; } }\n"
             "prep { var x: int = f(1,); }\n" + H, "末尾カンマ")
        diag("TH059 tape size explained",
             "tape<int, 4> t;\nprep { var n: int = t.size; }\n" + H,
             "tape `t` の長さは `t.length`")
        diag("TH001 for range explained",
             "prep { for step in 0..60 { var q: int = step; } }\n"
             + H, "for-in / 範囲ループはありません")
        diag("TH001 repeat explained",
             "prep { var x: int = 0; repeat 3 { x += 1; } }\n" + H,
             "`repeat` はありません")
        diag("TH024 not-int flip explained",
             "tape<int, 4> t;\nprep { t[0] = !t[0]; }\n" + H,
             "`!` は bool 専用")
        diag("TH001 const in prep explained",
             "prep { const n: int = 3; var x: int = n; }\n" + H,
             "const ではなく val")
        diag("TH001 static explained",
             "prep { static var x: int = 0; }\n" + H,
             "`static` はありません")
        diag("TH051 uint explained",
             "prep { var x: uint = 0; }\n" + H,
             "`uint` 型はありません。整数は符号付き")
        diag("TH051 char explained",
             "prep { var c: char = 65; }\n" + H,
             "`char` 型はありません")
        diag("TH020 missing return path named",
             "fpgm { fn f(a: int) -> int "
             "{ if (a > 0) { return 1; } } }\n"
             "prep { var x: int = f(1); }\n" + H,
             "関数 `f` に return しない制御パス")
        diag("TH011 compute shadow named",
             "prep { var black: int = 1; }\n"
             'glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
             " Baseline.AlignToGrid();"
             " compute { var black: int = 2; } }\n",
             "`black` は既に宣言されています")
        diag("TH004 LeftStem explained",
             'glyph("r") { LeftStem.AlignToGrid();'
             " Baseline.AlignToGrid(); }\n",
             "`LeftStem` セレクタはありません", args=outline)
        diag("TH004 Bowl explained",
             'glyph("e") { Bowl.AlignToGrid();'
             " Baseline.AlignToGrid(); }\n",
             "`Bowl` セレクタはありません", args=outline)
        diag("TH004 Counter not Contour",
             'glyph("e") { Counter.AlignToGrid();'
             " Baseline.AlignToGrid(); }\n",
             "`Counter` セレクタはありません", args=outline,
             absent="もしかして `Contour`")
        diag("TH014 SnapToGrid not Leftmost",
             'glyph("r") { Contour[0].Extremes.Left.'
             "SnapToGrid(); Contour[0].Extremes.Bottom."
             "AlignToGrid(); }\n",
             "`SnapToGrid()` メソッドはありません", args=outline,
             absent="もしかして `Leftmost`")
        diag("TH001 when condition explained",
             'glyph("r") { Contour[0].Extremes.Left.'
             "AlignToGrid(); Contour[0].Extremes.Bottom."
             "AlignToGrid(); when (ppem < 13) {"
             " Contour[0].Extremes.Left.ShiftX(0.5.px); } }\n",
             "when の条件は ppem の帯だけです", args=outline)
        diag("TH001 when three dots explained",
             'glyph("r") { Contour[0].Extremes.Left.'
             "AlignToGrid(); Contour[0].Extremes.Bottom."
             "AlignToGrid(); when (ppem) { in 9...12 =>"
             " Contour[0].Extremes.Left.ShiftX(0.5.px); } }\n",
             "ドット2つ", args=outline)
        diag("TH104 ConstrainTo arithmetic explained",
             "tokens { val stem = 300.funits; }\n"
             'glyph("r") { VerticalPair.Leftmost.Width.'
             "ConstrainTo(Tokens.stem / 2);"
             " Baseline.AlignToGrid(); }\n",
             "派生トークンを宣言してください", args=outline)
        diag("TH010 bare token in tokens explained",
             "tokens { val stem = 300.funits;"
             " val half = stem / 2; }\n" + H,
             "トークン `stem` の参照は裸の名前ではなく")
        diag("TH001 unicode glyph name explained",
             'glyph("\\u005A") { Contour[0].Extremes.Left.'
             "AlignToGrid(); Contour[0].Extremes.Bottom."
             "AlignToGrid(); }\n",
             "エスケープはありません")
        diag("TH033 kerning undeclared explained",
             'kerning { pair("Z", "7") => -40.funits; }\n' + H,
             "`Z`・`7` は宣言済みグリフにありません")

        # JSON carries the same contextual hint.
        p = src("probe.tsharp",
                "tape<int, 4> t;\nprep { var n: int = t.size; }\n"
                + H)
        rc, out, err = run(["--no-config", "--format", "json", p,
                            "--check"])
        try:
            entry = json.loads(out)["diagnostics"][0]
        except Exception:
            entry = {}
        check("json context_hint has tape length guidance",
              rc == 1 and entry.get("code") == "TH059"
              and "t.length" in (entry.get("context_hint") or ""),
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
    print(f"test_compiler135_realuse_a: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
