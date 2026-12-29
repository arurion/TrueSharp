#!/usr/bin/env python3
"""compiler134 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on fonts/examples
different from compiler130-133 (fib+Collatz, bubble sort,
Rule 110, Game of Life; DejaVu/Liberation Sans/FreeMono Bold):

1. Turing-complete play: a Brainfuck interpreter in prep running
   ++++++[>+++++++<-]>. (6*7=42, 75 steps), outline borrowed
   from Liberation Mono Bold Italic glyph B; the answer drives
   cast<px>(answer % 5) = 2px of displacement.
2. Easier hinting: lowercase b/d/p/q (ascender/descender bowls)
   from Liberation Serif Italic, token stem width on b, ppem
   bands, per-contour extremes.
3. Modifying an existing font: Noto Serif Regular (UPEM 1000,
   3,256 glyphs) glyphs S and 2, keep-append.

Friction found was diagnostic, not semantic.  The natural b
hinting (stem Width.ConstrainTo plus Extremes.Left on the same
stem edge) failed TH068 with no explanation of the duplicate;
XHeight/Ascender/Descender/Overshoot selectors, Extremes.TopLeft
and Baseline.Width got generic hints; '+' as a character code
was told to use double quotes; switch/do-while/let/mut/0b/array
literals, uninitialized vars, untyped fn parameters and when
else/single/inequality arms were bare TH001; float/double types
were told to add .px; px/int tokens got a cast hint that cannot
fix them; AlignToGrid(1.px)/ShiftX(a,b) were generic TH016;
tape t[4] never named the tape length; negative advance was a
bare TH063.  These tests pin the diag-catalog fixes; normal-input
output bytes are unchanged (hashes compared in the report).
Not a GA/freeze/completion declaration.
"""
from __future__ import annotations
import hashlib, json, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
MONO_BI = Path("/usr/share/fonts/truetype/liberation/"
               "LiberationMono-BoldItalic.ttf")
SERIF_IT = Path("/usr/share/fonts/truetype/liberation/"
                "LiberationSerif-Italic.ttf")
NOTO_SERIF = Path("/usr/share/fonts/truetype/noto/"
                  "NotoSerif-Regular.ttf")
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, cwd=None):
    r = subprocess.run(CLI + args, capture_output=True, text=True,
                       cwd=cwd or ROOT)
    return r.returncode, r.stdout, r.stderr


BF = """\
// Brainfuck interpreter: program ++++++[>+++++++<-]>.  (6*7=42)
// prog[] holds ASCII codes, cells[] is the BF tape, both in one tape.
tape<int, 64> mem;
fpgm {
  fn is_open(code: int) -> int {
    if (code == 91) { return 1; }
    return 0;
  }
}
prep {
  mem[0] = 43; mem[1] = 43; mem[2] = 43; mem[3] = 43;
  mem[4] = 43; mem[5] = 43; mem[6] = 91; mem[7] = 62;
  mem[8] = 43; mem[9] = 43; mem[10] = 43; mem[11] = 43;
  mem[12] = 43; mem[13] = 43; mem[14] = 43; mem[15] = 60;
  mem[16] = 45; mem[17] = 93; mem[18] = 62; mem[19] = 46;
  var pc: int = 0;
  var ptr: int = 32;
  var steps: int = 0;
  while (pc < 20) {
    var code: int = mem[pc];
    steps += 1;
    if (code == 43) { mem[ptr] += 1; }
    if (code == 45) { mem[ptr] -= 1; }
    if (code == 62) { ptr += 1; }
    if (code == 60) { ptr -= 1; }
    if (is_open(code) == 1 && mem[ptr] == 0) {
      var depth: int = 1;
      while (depth > 0) {
        pc += 1;
        if (mem[pc] == 91) { depth += 1; }
        if (mem[pc] == 93) { depth -= 1; }
      }
    }
    if (code == 93 && mem[ptr] != 0) {
      var back: int = 1;
      while (back > 0) {
        pc -= 1;
        if (mem[pc] == 93) { back += 1; }
        if (mem[pc] == 91) { back -= 1; }
      }
    }
    pc += 1;
  }
  mem[48] = mem[ptr];
  mem[49] = steps;
  mem[50] = ptr - 32;
}
glyph("B") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
  Contour[2].Extremes.Left.AlignToGrid();
  Contour[2].Extremes.Bottom.AlignToGrid();
  compute {
    var answer: int = mem[48];
    Contour[0].Extremes.Left.ShiftX(cast<px>(answer % 5));
  }
}
glyph("space") {}
"""

BDPQ = """\
tokens {
  val stem = 260.funits;
}
glyph("b") {
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
  when (ppem) {
    in 9..12 => VerticalPair.Leftmost.Inner.ShiftX(0.5.px);
    in 13..20 => VerticalPair.Leftmost.Inner.ShiftX(0.25.px);
  }
}
glyph("d") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
}
glyph("p") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
}
glyph("q") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
}
glyph("space") {}
"""

MODIFY = """\
glyph("S") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
}
glyph("2") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')


def main():
    for label, font in (("LiberationMono-BoldItalic", MONO_BI),
                        ("LiberationSerif-Italic", SERIF_IT),
                        ("NotoSerif-Regular", NOTO_SERIF)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: Brainfuck interpreter ---
        bf = src("bf.trs", BF)
        rc, out, err = run(["--no-config", bf, "--outline-font",
                            str(MONO_BI), "-o", str(tmp / "bf.ttf")])
        check("brainfuck standalone (Liberation Mono Bold Italic B)",
              rc == 0 and (tmp / "bf.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "bf.ttf"))
            check("bf glyphs + B instructions + fpgm/prep",
                  f.getGlyphOrder() == [".notdef", "B", "space"]
                  and len(f["glyf"]["B"].program.bytecode) > 0
                  and len(f["fpgm"].program.bytecode) > 0
                  and len(f["prep"].program.bytecode) > 0,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "bf.ttf").read_bytes()).hexdigest()
            check("bf bytes unchanged from pre-edit baseline",
                  got == "bf4a32eacc108020ba0edfb0436de4c714892d9"
                         "1144b36b91e33e6bda68364a7", got[:16])

        # --- 2. Hinting: b/d/p/q, token, ppem bands ------------
        bdpq = src("bdpq.tsharp", BDPQ)
        rc, out, err = run(["--no-config", bdpq, "--outline-font",
                            str(SERIF_IT), "-o",
                            str(tmp / "bdpq.ttf")])
        check("b/d/p/q hinting standalone (Liberation Serif Italic)",
              rc == 0 and (tmp / "bdpq.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "bdpq.ttf"))
            check("bdpq cvt stem token + glyph order",
                  list(f["cvt "].values) == [260]
                  and f.getGlyphOrder()
                  == [".notdef", "b", "d", "p", "q", "space"],
                  str(list(f["cvt "].values)))
            got = hashlib.sha256(
                (tmp / "bdpq.ttf").read_bytes()).hexdigest()
            check("bdpq bytes unchanged from pre-edit baseline",
                  got == "0623a8476fb13aa5f4a2aeaaffcf5abd8ccc80"
                         "5f55ade573f21fb6e5d1b3b392", got[:16])

        # The TH068 that led here must explain the duplicate.
        bad_b = src("bad-b.tsharp",
                    "tokens { val stem = 260.funits; }\n"
                    'glyph("b") {\n'
                    "  VerticalPair.Leftmost.Width."
                    "ConstrainTo(Tokens.stem);\n"
                    "  Contour[0].Extremes.Bottom.AlignToGrid();\n"
                    "  Contour[1].Extremes.Left.AlignToGrid();\n"
                    "  Contour[1].Extremes.Bottom.AlignToGrid();\n"
                    "}\n")
        rc, out, err = run(["--no-config", bad_b, "--outline-font",
                            str(SERIF_IT), "--check"])
        check("TH068 explains Width + Extremes duplicate",
              rc == 1 and "TH068" in err
              and "Width.ConstrainTo" in err
              and "どちらか一方を外して" in err,
              err.strip()[:200])

        # --- 3. Modify Noto Serif S + 2 ------------------------
        mod = src("modify.tsharp", MODIFY)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(NOTO_SERIF), "-o",
                            str(tmp / "NotoSerif-hinted.ttf")])
        check("modify Noto Serif S+2", rc == 0
              and (tmp / "NotoSerif-hinted.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(NOTO_SERIF))
            after = TTFont(str(tmp / "NotoSerif-hinted.ttf"))
            check("modify grew S/two instructions, kept glyph count",
                  len(after["glyf"]["S"].program.bytecode)
                  > len(before["glyf"]["S"].program.bytecode)
                  and len(after["glyf"]["two"].program.bytecode)
                  > len(before["glyf"]["two"].program.bytecode)
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs
                  and len(after["fpgm"].program.bytecode)
                  == len(before["fpgm"].program.bytecode))
            got = hashlib.sha256(
                (tmp / "NotoSerif-hinted.ttf").read_bytes()
            ).hexdigest()
            check("modify bytes unchanged from pre-edit baseline",
                  got == "cf4ba2ea9280374d8cfe043cc676eb231fd61d2"
                         "761cc0c762a1e6868dd3d5ad2", got[:16])

        # --- Diagnostic friction --------------------------------
        def diag(name, text, needle, args=()):
            p = src("probe.tsharp", text)
            rc, out, err = run(["--no-config", p, "--check", *args])
            check(name, rc == 1 and needle in err,
                  err.strip()[:240])
            return err

        diag("TH001 char literal explained as code",
             "prep { var c: int = '+'; }\n" + H, "'+' は 43")
        diag("TH001 one-char string explained as code",
             'prep { var x: int = 43; if (x == "+") { x = 2; } }\n'
             + H, '"+" は 43')
        diag("TH001 switch explained",
             "prep { var x: int = 1; switch (x) { case 1: x = 2; }"
             " }\n" + H, "`switch` / `case` はありません")
        diag("TH001 do-while explained",
             "prep { var x: int = 0; do { x += 1; }"
             " while (x < 3); }\n" + H, "do-while はありません")
        diag("TH001 array literal explained",
             "tape<int, 4> t;\nprep { t = [1, 2, 3, 4]; }\n" + H,
             "配列リテラルはありません")
        diag("TH001 binary literal explained",
             "prep { var x: int = 0b101; }\n" + H, "2進リテラル")
        diag("TH001 let explained",
             "prep { let x: int = 1; }\n" + H, "`let` はありません")
        diag("TH001 mut explained",
             "prep { var mut x: int = 1; }\n" + H,
             "`mut` はありません")
        diag("TH001 uninitialized var explained",
             "prep { var x: int; }\n" + H, "初期値が要ります")
        diag("TH001 untyped fn parameter explained",
             "fpgm { fn f(a) -> int { return a; } }\n"
             "prep { var x: int = f(1); }\n" + H,
             "仮引数には型注釈が要ります")
        when_head = ('glyph("H") {\n'
                     "  VerticalPair.Leftmost.AlignToGrid();\n"
                     "  Baseline.AlignToGrid();\n"
                     "  when (ppem) {\n"
                     "    in 9..12 => VerticalPair.Leftmost.Inner."
                     "ShiftX(0.5.px);\n")
        diag("TH001 when else arm explained",
             when_head
             + "    else => VerticalPair.Leftmost.Inner."
               "ShiftX(0.px);\n  }\n}\n",
             "else / default アームはありません")
        diag("TH001 when single value explained",
             when_head.replace("in 9..12", "in 12") + "  }\n}\n",
             "in 12..12")
        diag("TH001 when inequality band explained",
             when_head.replace("in 9..12", "in <=12") + "  }\n}\n",
             "帯に不等号は使えません")
        diag("TH004 XHeight explained",
             'glyph("x") { VerticalPair.Leftmost.AlignToGrid();'
             " XHeight.AlignToGrid(); }\n",
             "`XHeight` セレクタはありません")
        diag("TH010 xHeight explained",
             'glyph("x") { VerticalPair.Leftmost.AlignToGrid();'
             " xHeight.AlignToGrid(); }\n",
             "`xHeight` セレクタはありません")
        diag("TH004 Descender explained",
             'glyph("p") { VerticalPair.Leftmost.AlignToGrid();'
             " Descender.AlignToGrid(); }\n",
             "ディセンダーの下端は Contour[i].Extremes.Bottom")
        diag("TH014 Extremes.TopLeft explained",
             'glyph("H") { Contour[0].Extremes.TopLeft.'
             "AlignToGrid(); Baseline.AlignToGrid(); }\n",
             "角のメンバーはありません")
        diag("TH014 Baseline.Width explained",
             "tokens { val stem = 260.funits; }\n"
             'glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
             " Baseline.Width.ConstrainTo(Tokens.stem); }\n",
             "`Baseline` は水平線で")
        diag("TH016 AlignToGrid arg explained",
             'glyph("H") { VerticalPair.Leftmost.'
             "AlignToGrid(1.px); Baseline.AlignToGrid(); }\n",
             "`AlignToGrid()` は引数を取りません")
        diag("TH016 ShiftX two args explained",
             'glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
             " Baseline.AlignToGrid();"
             " VerticalPair.Leftmost.Inner.ShiftX(0.5.px,"
             " 0.5.px); }\n",
             "引数は変位量1つだけ")
        diag("TH025 tape length named",
             "tape<int, 4> t;\nprep { t[4] = 1; }\n" + H,
             "tape `t` の長さは 4 で、添字は 0..3")
        diag("TH029 float type explained",
             "prep { var x: float = 1.5; }\n" + H,
             "`float` 型はありません")
        diag("TH063 negative advance explained",
             'metrics("H") { advance = -100.funits; }\n' + H,
             "advance は負にできません")
        diag("TH104 px token explained",
             "tokens { val shift = 0.5.px; }\n" + H,
             "tokens の val（CVT登録）に置けるのは funits の値だけ")
        diag("TH104 int token explained",
             "tokens { val n = 3; }\n" + H,
             "tokens の val（CVT登録）に置けるのは funits の値だけ")

        # JSON carries the same contextual hint.
        p = src("probe.tsharp",
                "tokens { val shift = 0.5.px; }\n" + H)
        rc, out, err = run(["--no-config", "--format", "json", p,
                            "--check"])
        try:
            entry = json.loads(out)["diagnostics"][0]
        except Exception:
            entry = {}
        check("json context_hint has tokens funits guidance",
              rc == 1 and entry.get("code") == "TH104"
              and "funits の値だけ" in (entry.get("context_hint")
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
    print(f"test_compiler134_realuse_a: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
