#!/usr/bin/env python3
"""compiler138 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on fonts/examples
different from compiler130-137 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck, Langton's ant, Minsky
machine, abelian sandpile; DejaVu/Liberation/Free/Noto/cmr10
faces already used there):

1. Turing-complete play: a 3-state busy-beaver-style machine
   (A/B/C/halt) on a 41-cell tape; it halts in 13 steps with
   six 1s (verified against an independent Python simulation),
   outline borrowed from cmmi10 glyph x.
2. Easier hinting: alpha/beta/pi from OpenSymbol (2/1/2
   contours, per-contour extremes), a stem token on beta,
   ppem bands on alpha.  glyph("alpha") also resolves there
   (post name), so no fix was needed for that spelling.
3. Modifying an existing font: DejaVu Sans Mono Oblique
   (UPEM 2048, 2,710 glyphs) glyphs oslash and sterling,
   keep-append.

Friction found was diagnostic, not semantic.  Probing the
natural next spellings showed bare/generic diagnostics for:
halt/pass/nil/undefined, function/def, void/int before a
function name, global/local/yield/async/end/then, singular
token, <> and ===, as/C-style/comma casts, x.toPx(),
x <- 2, Crossbar/HorizontalStem/Curve/Tail selectors,
StemPair as a selector, TranslateX/OffsetX/MoveTo/Link/
SetWidth methods, Width = Tokens.stem, when (ppem) with
case arms or [9..11] brackets, and glyph("pound"/"GBP"/
"o-slash"/"Greek_alpha").  Two were actively misleading:
when-case was sent to if/else if, and if-then was told the
braces were missing although they were present.  These tests
pin the diag-catalog fixes; normal-input output bytes are
unchanged (hashes compared in the report).  The // floor-
division hint inside strings/comments is system B's item and
is deliberately not touched or tested here.
Not a GA/freeze/completion declaration.
"""
from __future__ import annotations
import hashlib, json, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
CMMI = Path("/usr/share/fonts/truetype/lyx/cmmi10.ttf")
OPEN = Path("/usr/share/fonts/truetype/libreoffice/opens___.ttf")
DV_OBL = Path("/usr/share/fonts/truetype/dejavu/"
              "DejaVuSansMono-Oblique.ttf")
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, cwd=None):
    r = subprocess.run(CLI + args, capture_output=True, text=True,
                       cwd=cwd or ROOT)
    return r.returncode, r.stdout, r.stderr


BEAVER = """\
// 3-state busy-beaver-style machine on a 41-cell tape.
// A=0 B=1 C=2 halt=3. Halts in 13 steps with six 1s.
tape<int, 41> tape_cells;
prep {
  var i: int = 0;
  while (i < 41) { tape_cells[i] = 0; i += 1; }
  var pos: int = 20;
  var state: int = 0;
  var steps: int = 0;
  while (state < 3) {
    var cur: int = tape_cells[pos];
    tape_cells[pos] = 1;
    steps += 1;
    if (state == 0) {
      if (cur == 0) { pos += 1; state = 1; }
      else { pos -= 1; state = 2; }
    } else {
      if (state == 1) {
        if (cur == 0) { pos -= 1; state = 0; }
        else { pos += 1; state = 1; }
      } else {
        if (cur == 0) { pos -= 1; state = 1; }
        else { pos += 1; state = 3; }
      }
    }
  }
  tape_cells[40] = steps;
}
glyph("x") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  compute {
    var ones: int = 0;
    var j: int = 0;
    while (j < 40) { ones += tape_cells[j]; j += 1; }
    Contour[0].Extremes.Left.ShiftX(cast<px>(ones % 3));
  }
}
glyph("space") {}
"""

GREEK = """\
tokens {
  val stem = 110.funits;
}
glyph("α") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
  when (ppem) {
    in 9..11 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 12..18 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }
}
glyph("β") {
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
}
glyph("π") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
}
glyph("space") {}
"""

MODIFY = """\
glyph("ø") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
  Contour[2].Extremes.Left.AlignToGrid();
  Contour[2].Extremes.Bottom.AlignToGrid();
}
glyph("£") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')
AMP = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();'
       ' Contour[1].Extremes.Left.AlignToGrid();'
       ' Contour[1].Extremes.Bottom.AlignToGrid();')
BETA = ('Contour[0].Extremes.Left.AlignToGrid();'
        ' Contour[0].Extremes.Bottom.AlignToGrid();')


def main():
    for label, font in (("cmmi10", CMMI), ("OpenSymbol", OPEN),
                        ("DejaVuSansMono-Oblique", DV_OBL)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent simulation of the 3-state machine.
    table = {(0, 0): (1, 1, 1), (0, 1): (1, -1, 2),
             (1, 0): (1, -1, 0), (1, 1): (1, 1, 1),
             (2, 0): (1, -1, 1), (2, 1): (1, 1, 3)}
    tape = [0] * 41
    pos = state = steps = 0
    pos = 20
    while state < 3:
        write, move, state = table[(state, tape[pos])]
        tape[pos] = write
        pos += move
        steps += 1
    check("busy-beaver simulation halts",
          steps == 13 and sum(tape) == 6,
          f"steps={steps} ones={sum(tape)}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: busy beaver -------------
        beaver = src("beaver.trs", BEAVER)
        rc, out, err = run(["--no-config", beaver,
                            "--outline-font", str(CMMI),
                            "-o", str(tmp / "beaver.ttf")])
        check("beaver standalone (cmmi10 x)",
              rc == 0 and (tmp / "beaver.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "beaver.ttf"))
            check("beaver glyphs + x instructions + prep",
                  f.getGlyphOrder() == [".notdef", "x", "space"]
                  and len(f["glyf"]["x"].program.bytecode) > 0
                  and len(f["prep"].program.bytecode) > 0,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "beaver.ttf").read_bytes()).hexdigest()
            check("beaver bytes unchanged from pre-edit baseline",
                  got == "9ae957627d41cee4fcd891442a081c86e5cbf"
                         "0bee07e2fa1779e863c2c39c5f2", got[:16])

        # --- 2. Hinting: alpha/beta/pi, token, ppem bands -----
        greek = src("greek.tsharp", GREEK)
        rc, out, err = run(["--no-config", greek,
                            "--outline-font", str(OPEN),
                            "-o", str(tmp / "greek.ttf")])
        check("hinting standalone (OpenSymbol)",
              rc == 0 and (tmp / "greek.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "greek.ttf"))
            check("greek cvt stem token + glyph order",
                  list(f["cvt "].values) == [110]
                  and f.getGlyphOrder()
                  == [".notdef", "uni03B1", "uni03B2",
                      "uni03C0", "space"],
                  str(list(f["cvt "].values)))
            got = hashlib.sha256(
                (tmp / "greek.ttf").read_bytes()).hexdigest()
            check("greek bytes unchanged from pre-edit baseline",
                  got == "742f8dbb70e314f829daa66f08532e283249"
                         "370c2ebd241d7ac43aceb835b70c", got[:16])

        # glyph("alpha") resolves via post name (no fix needed).
        p = src("probe.tsharp",
                'glyph("alpha") { ' + AMP + ' }\n'
                'glyph("space") {}\n')
        rc, out, err = run(["--no-config", p, "--check",
                            "--outline-font", str(OPEN)])
        check("glyph alpha post name resolves", rc == 0,
              (out + err)[:160])

        # --- 3. Modify DejaVu Sans Mono Oblique oslash+sterling
        mod = src("modify.tsharp", MODIFY)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(DV_OBL), "-o",
                            str(tmp / "modified.ttf")])
        check("modify DejaVu Sans Mono Oblique oslash+sterling",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(DV_OBL))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify grew oslash/sterling, kept glyphs",
                  len(after["glyf"]["oslash"].program.bytecode)
                  > len(before["glyf"]["oslash"].program.bytecode)
                  and len(after["glyf"]["sterling"].program.bytecode)
                  > len(before["glyf"]["sterling"].program.bytecode)
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs
                  and len(after["fpgm"].program.bytecode)
                  == len(before["fpgm"].program.bytecode))
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from pre-edit baseline",
                  got == "4a427e92c6419dd2bbe761ca845526fbf770"
                         "73cba5b69ca897c3bb7e2786e605", got[:16])

        # --- Diagnostic friction --------------------------------
        def diag(name, text, needle, args=(), absent=None):
            p = src("probe.tsharp", text)
            rc, out, err = run(["--no-config", p, "--check", *args])
            check(name, rc == 1 and needle in err
                  and (absent is None or absent not in err),
                  err.strip()[:240])
            return err

        outline = ("--outline-font", str(OPEN))
        modify = ("--input-font", str(DV_OBL))
        diag("TH010 halt explained",
             "prep { var s: int = 0; while (s < 3)"
             " { halt; } }\n" + H, "`halt` 文はありません")
        diag("TH010 pass explained",
             "prep { if (1 == 1) { pass; } }\n" + H,
             "`pass` 文はありません")
        diag("TH010 nil explained",
             "prep { var x: int = nil; }\n" + H,
             "nil / undefined に当たる値はなく")
        diag("TH010 undefined explained",
             "prep { var x: int = undefined; }\n" + H,
             "nil / undefined に当たる値はなく")
        diag("TH001 function explained",
             "function step() { }\n" + H, "`function` はありません")
        diag("TH001 def explained",
             "def step():\n" + H, "`def` はありません")
        diag("TH001 void fn explained",
             "fpgm { void step() { } }\n" + H,
             "関数の戻り値型を名前の前に書く形はありません")
        diag("TH001 c fn explained",
             "fpgm { int step() { return 1; } }\n" + H,
             "関数の戻り値型を名前の前に書く形はありません")
        diag("TH001 global explained",
             "prep { global x; }\n" + H, "`global` 宣言はありません")
        diag("TH001 local explained",
             "prep { local x: int = 1; }\n" + H,
             "`local` 宣言はありません")
        diag("TH001 yield explained",
             "prep { yield 1; }\n" + H, "`yield` はありません")
        diag("TH001 async explained",
             "fpgm { async fn f() -> int { return 1; } }\n" + H,
             "`async` / `await` はありません")
        diag("TH001 end explained",
             "prep { var x: int = 1; if (x == 1) { x = 2; }"
             " end if }\n" + H, "`end` で閉じる形はありません")
        diag("TH001 then explained, not missing brace",
             "prep { var x: int = 1; if (x == 1) then"
             " { x = 2; } }\n" + H, "`then` はありません",
             absent="本体には波括弧が要ります")
        diag("TH001 singular token explained",
             "token stem = 110.funits;\n" + H,
             "トークン宣言は tokens ブロックの中です")
        diag("TH001 angle neq explained",
             "prep { var s: int = 0; var b: bool = s <> 3; }\n"
             + H, "不等号に `<>` はありません")
        diag("TH001 triple eq explained",
             "prep { var s: int = 0; var b: bool = s === 3; }\n"
             + H, "`===` / `!==` はありません")
        diag("TH001 as cast explained",
             "prep { var x: int = 1; var y: px = x as px; }\n"
             + H, "`as` キャストはありません")
        diag("TH001 c cast explained",
             "prep { var x: int = 1; var y: px = (px)x; }\n" + H,
             "C形式のキャストはありません")
        diag("TH001 cast comma explained",
             "prep { var x: int = 1; var y: px = cast(px, x); }\n"
             + H, "cast の型は山括弧で書きます")
        diag("TH059 toPx explained",
             "prep { var x: int = 1; var y: px = x.toPx(); }\n"
             + H, "`.toPx()` 変換はありません")
        diag("TH027 arrow assign explained",
             "prep { var x: int = 1; x <- 2; }\n" + H,
             "`<-` 代入はありません")
        diag("TH004 Crossbar is HorizontalBar",
             'glyph("π") { Crossbar.AlignToGrid(); ' + AMP
             + " }\n", "横棒は HorizontalBar.Middle",
             args=outline, absent="raw_pt(n)")
        diag("TH004 HorizontalStem is HorizontalBar",
             'glyph("π") { HorizontalStem.AlignToGrid(); '
             + AMP + " }\n", "横棒は HorizontalBar.Middle",
             args=outline)
        diag("TH004 Curve is contour extremes",
             'glyph("α") { Curve.AlignToGrid(); ' + AMP + " }\n",
             "`Curve` セレクタはありません", args=outline,
             absent="raw_pt(n)")
        diag("TH004 Tail is contour extremes",
             'glyph("β") { Tail.AlignToGrid(); ' + BETA + " }\n",
             "`Tail` セレクタはありません", args=outline,
             absent="raw_pt(n)")
        diag("TH010 StemPair is a type name",
             'glyph("β") { StemPair.Left.AlignToGrid(); '
             + BETA + " }\n",
             "`StemPair` は型の名前で", args=outline)
        diag("TH014 TranslateX explained",
             'glyph("α") { ' + AMP
             + " Contour[0].Extremes.Left.TranslateX(0.5.px); }\n",
             "`TranslateX()` メソッドはありません。変位は ShiftX",
             args=outline)
        diag("TH014 OffsetY explained",
             'glyph("α") { ' + AMP
             + " Contour[0].Extremes.Left.OffsetY(0.5.px); }\n",
             "`OffsetY()` メソッドはありません。変位は ShiftY",
             args=outline)
        diag("TH014 MoveTo explained",
             'glyph("α") { ' + AMP
             + " Contour[0].Extremes.Left.MoveTo(0.5.px); }\n",
             "`MoveTo()` メソッドはありません", args=outline)
        diag("TH014 Link explained",
             'glyph("α") { ' + AMP
             + " Contour[0].Extremes.Left.Link("
               "Contour[1].Extremes.Left); }\n",
             "`Link()` メソッドはありません", args=outline)
        diag("TH014 SetWidth keeps verb",
             "tokens { val stem = 110.funits; }\n"
             'glyph("β") { VerticalPair.Leftmost.SetWidth'
             "(Tokens.stem); " + BETA + " }\n",
             "寸法の固定は .Width.ConstrainTo", args=outline,
             absent="もしかして `Width`")
        diag("TH008 Width assign explained",
             "tokens { val stem = 110.funits; }\n"
             'glyph("β") { VerticalPair.Leftmost.Width = '
             "Tokens.stem; " + BETA + " }\n",
             "`.Width` へは代入できません", args=outline)
        diag("TH001 when case is band, not switch",
             'glyph("α") { ' + AMP
             + " when (ppem) { case 9..11 =>"
               " Contour[0].Extremes.Left.ShiftX(0.5.px); } }\n",
             "when (ppem) のアームに case は要りません",
             args=outline, absent="switch")
        diag("TH001 when bracket explained",
             'glyph("α") { ' + AMP
             + " when (ppem) { in [9..11] =>"
               " Contour[0].Extremes.Left.ShiftX(0.5.px); } }\n",
             "when (ppem) の帯に角括弧は付きません",
             args=outline)
        diag("TH071 pound decoded",
             'glyph("pound") { ' + BETA + " }\n",
             '`pound` というグリフ名は解決されません。£ なら'
             ' glyph("£") か post 名 glyph("sterling")',
             args=modify)
        diag("TH071 GBP decoded",
             'glyph("GBP") { ' + BETA + " }\n",
             '`GBP` というグリフ名は解決されません。£ なら',
             args=modify)
        diag("TH071 o-slash decoded",
             'glyph("o-slash") { ' + BETA + " }\n",
             '`o-slash` というグリフ名は解決されません。ø なら'
             ' glyph("ø") か post 名 glyph("oslash")',
             args=modify)
        diag("TH071 Greek_alpha decoded",
             'glyph("Greek_alpha") { ' + AMP + " }\n",
             '`Greek_alpha` というグリフ名は解決されません。'
             'α なら glyph("α") か post 名 glyph("alpha")',
             args=outline)

        # JSON carries the same contextual hint.
        p = src("probe.tsharp",
                "prep { var s: int = 0; while (s < 3)"
                " { halt; } }\n" + H)
        rc, out, err = run(["--no-config", "--format", "json", p,
                            "--check"])
        try:
            entry = json.loads(out)["diagnostics"][0]
        except Exception:
            entry = {}
        check("json context_hint has halt guidance",
              rc == 1 and entry.get("code") == "TH010"
              and "halt" in (entry.get("context_hint") or ""),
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
    print(f"test_compiler138_realuse_a: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
