#!/usr/bin/env python3
"""compiler136 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on fonts/examples
different from compiler130-135 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck, Langton's ant;
DejaVu/Liberation/Free/Noto faces already used there):

1. Turing-complete play: a two-counter (Minsky) machine
   computing 12 * 9 = 108 by repeated counter transfer
   (final counters [0, 9, 108, 0], verified against an
   independent Python simulation), outline borrowed from
   Liberation Mono Italic glyph Q; the result drives
   cast<px>(result % 5) = 3px of displacement.
2. Easier hinting: @ / % / & from DejaVu Sans Mono Bold
   Oblique (2/5/2 contours, per-contour extremes), a stem
   token on &, ppem bands on @.
3. Modifying an existing font: FreeSerif Bold Italic
   (UPEM 1000, 3,998 glyphs) glyphs W and 4, keep-append.
   W's pointed bottom (y=-18) misses the Baseline band, so
   the working form anchors Contour[0].Extremes.Bottom/Top.

Friction found was diagnostic, not semantic.  Probing the
natural next spellings showed active misguidance: prefix ++x
and c.push(1) were TH027 "side-effect-free statement" (delete
it), Center did-you-meaned to Contour, AlignLeft to Left,
Hint to Height, x?.z / x ?? 1 were called ternary operators,
and 7 // 2 was a bare TH001 on the following line (// is a
comment).  Labels/goto/break-label, loop/until/match, ref
parameters, default/named arguments, braceless if/while/else,
chained assignment, assignment in a condition, the comma
operator, multi-variable declarations, dict literals, :=,
a missing semicolon after a declaration line, Extremes.Center,
VerticalPair.Middle, LeftSideBearing/AdvanceWidth selectors,
Contour[-1] / Contour[0..4] / Contour.All, advance inside a
glyph, metrics width, kerning inside a glyph, in 9..=12,
tokens without val / with a type annotation, uni0057 /
U+0057 / W.alt glyph names, glyph("4") + glyph("four"),
function overloads, a bare return in an int function and a
range expression were all bare or generic.  These tests pin
the diag-catalog fixes; normal-input output bytes are
unchanged (hashes compared in the report).  Not a GA/freeze/
completion declaration.
"""
from __future__ import annotations
import hashlib, json, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
MONO_I = Path("/usr/share/fonts/truetype/liberation/"
              "LiberationMono-Italic.ttf")
MONO_BO = Path("/usr/share/fonts/truetype/dejavu/"
               "DejaVuSansMono-BoldOblique.ttf")
SERIF_BI = Path("/usr/share/fonts/truetype/freefont/"
                "FreeSerifBoldItalic.ttf")
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, cwd=None):
    r = subprocess.run(CLI + args, capture_output=True, text=True,
                       cwd=cwd or ROOT)
    return r.returncode, r.stdout, r.stderr


MINSKY = """\
// Two-counter (Minsky) machine: 12 * 9 by repeated transfer.
tape<int, 8> c;
prep {
  c[0] = 12;
  c[1] = 9;
  c[2] = 0;
  c[3] = 0;
  while (c[0] > 0) {
    c[0] -= 1;
    while (c[1] > 0) {
      c[1] -= 1;
      c[2] += 1;
      c[3] += 1;
    }
    while (c[3] > 0) {
      c[3] -= 1;
      c[1] += 1;
    }
  }
}
glyph("Q") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
  compute {
    var result: int = c[2];
    Contour[0].Extremes.Left.ShiftX(cast<px>(result % 5));
  }
}
glyph("space") {}
"""

HINT = """\
tokens {
  val stem = 280.funits;
}
glyph("@") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
  when (ppem) {
    in 9..12 => Contour[1].Extremes.Left.ShiftX(0.5.px);
    in 13..20 => Contour[1].Extremes.Left.ShiftX(0.25.px);
  }
}
glyph("%") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
  Contour[2].Extremes.Left.AlignToGrid();
  Contour[2].Extremes.Bottom.AlignToGrid();
  Contour[3].Extremes.Left.AlignToGrid();
  Contour[3].Extremes.Bottom.AlignToGrid();
  Contour[4].Extremes.Left.AlignToGrid();
  Contour[4].Extremes.Bottom.AlignToGrid();
}
glyph("&") {
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
}
glyph("space") {}
"""

MODIFY = """\
glyph("W") {
  VerticalPair.Leftmost.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[0].Extremes.Top.AlignToGrid();
}
glyph("4") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')
AMP = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();'
       ' Contour[1].Extremes.Left.AlignToGrid();'
       ' Contour[1].Extremes.Bottom.AlignToGrid();')


def main():
    for label, font in (("LiberationMono-Italic", MONO_I),
                        ("DejaVuSansMono-BoldOblique", MONO_BO),
                        ("FreeSerifBoldItalic", SERIF_BI)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent simulation of the counter machine.
    c = [12, 9, 0, 0]
    while c[0] > 0:
        c[0] -= 1
        while c[1] > 0:
            c[1] -= 1
            c[2] += 1
            c[3] += 1
        while c[3] > 0:
            c[3] -= 1
            c[1] += 1
    check("minsky simulation 12*9", c == [0, 9, 108, 0], str(c))

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: Minsky machine ----------
        minsky = src("minsky.trs", MINSKY)
        rc, out, err = run(["--no-config", minsky,
                            "--outline-font", str(MONO_I),
                            "-o", str(tmp / "minsky.ttf")])
        check("minsky standalone (Liberation Mono Italic Q)",
              rc == 0 and (tmp / "minsky.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "minsky.ttf"))
            check("minsky glyphs + Q instructions + prep",
                  f.getGlyphOrder() == [".notdef", "Q", "space"]
                  and len(f["glyf"]["Q"].program.bytecode) > 0
                  and len(f["prep"].program.bytecode) > 0,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "minsky.ttf").read_bytes()).hexdigest()
            check("minsky bytes unchanged from pre-edit baseline",
                  got == "61c0583a248e7ef85196c61273ee8dfea8576"
                         "459e86cd4564836f04ac91bb71f", got[:16])

        # --- 2. Hinting: @/%/&, token, ppem bands --------------
        hint = src("hint.tsharp", HINT)
        rc, out, err = run(["--no-config", hint,
                            "--outline-font", str(MONO_BO),
                            "-o", str(tmp / "hint.ttf")])
        check("hinting standalone (DejaVu Sans Mono Bold Oblique)",
              rc == 0 and (tmp / "hint.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "hint.ttf"))
            check("hint cvt stem token + glyph order",
                  list(f["cvt "].values) == [280]
                  and f.getGlyphOrder()
                  == [".notdef", "@", "%", "&", "space"],
                  str(list(f["cvt "].values)))
            got = hashlib.sha256(
                (tmp / "hint.ttf").read_bytes()).hexdigest()
            check("hint bytes unchanged from pre-edit baseline",
                  got == "ddf7a7753c6409ca622141bfaae2fd34b048e"
                         "fcc3717d0f7deb2bfddef3597f2", got[:16])

        # --- 3. Modify FreeSerif Bold Italic W + 4 -------------
        mod = src("modify.tsharp", MODIFY)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(SERIF_BI), "-o",
                            str(tmp / "FreeSerif-hinted.ttf")])
        check("modify FreeSerif Bold Italic W+4", rc == 0
              and (tmp / "FreeSerif-hinted.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(SERIF_BI))
            after = TTFont(str(tmp / "FreeSerif-hinted.ttf"))
            check("modify grew W/four instructions, kept glyphs",
                  len(after["glyf"]["W"].program.bytecode)
                  > len(before["glyf"]["W"].program.bytecode)
                  and len(after["glyf"]["four"].program.bytecode)
                  > len(before["glyf"]["four"].program.bytecode)
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs
                  and len(after["fpgm"].program.bytecode)
                  == len(before["fpgm"].program.bytecode))
            got = hashlib.sha256(
                (tmp / "FreeSerif-hinted.ttf").read_bytes()
            ).hexdigest()
            check("modify bytes unchanged from pre-edit baseline",
                  got == "c9dd5de4d11627a809e4f1cc9ddb4d2278a047"
                         "9b8029328487ccbb21b3b79e63", got[:16])

        # --- Diagnostic friction --------------------------------
        def diag(name, text, needle, args=(), absent=None):
            p = src("probe.tsharp", text)
            rc, out, err = run(["--no-config", p, "--check", *args])
            check(name, rc == 1 and needle in err
                  and (absent is None or absent not in err),
                  err.strip()[:240])
            return err

        outline = ("--outline-font", str(MONO_BO))
        modify = ("--input-font", str(SERIF_BI))
        diag("TH001 label explained",
             "prep { outer: while (true) { break; } }\n" + H,
             "ラベルはありません")
        diag("TH001 goto explained",
             "prep { var x: int = 0; goto done; x = 1; }\n" + H,
             "`goto` / ラベルはありません")
        diag("TH001 break label explained",
             "prep { while (true) { break outer; } }\n" + H,
             "ラベル付き break はありません")
        diag("TH027 prefix increment not deletable",
             "prep { var x: int = 0; ++x; }\n" + H,
             "`++` はありません（前置・後置とも）")
        diag("TH001 floor division is comment",
             "prep { var x: int = 7 // 2; }\n" + H,
             "`//` は行コメントで、床除算")
        diag("TH001 ref parameter explained",
             "fpgm { fn dec(ref x: int) { x -= 1; } }\n"
             "prep { var a: int = 3; dec(a); }\n" + H,
             "参照引数はありません")
        diag("TH001 default argument explained",
             "fpgm { fn f(x: int = 0) -> int { return x; } }\n"
             "prep { var a: int = f(); }\n" + H,
             "仮引数の既定値はありません")
        diag("TH001 named argument explained",
             "fpgm { fn f(x: int) -> int { return x; } }\n"
             "prep { var a: int = f(x: 1); }\n" + H,
             "名前付き引数はありません")
        diag("TH001 braceless if explained",
             "prep { var x: int = 0; if (x == 0) x = 1; }\n" + H,
             "if の本体には波括弧が要ります")
        diag("TH001 braceless while explained",
             "prep { var x: int = 3; while (x > 0) x -= 1; }\n"
             + H, "while の本体には波括弧が要ります")
        diag("TH001 braceless else explained",
             "prep { var x: int = 0; if (x == 0) { x = 1; }"
             " else x = 2; }\n" + H,
             "else の本体にも波括弧が要ります")
        diag("TH001 chained assignment explained",
             "prep { var a: int = 1; var b: int = 2;"
             " a = b = 0; }\n" + H, "連鎖代入はありません")
        diag("TH001 assignment in condition explained",
             "prep { var x: int = 3;"
             " while ((x -= 1) >= 0) { } }\n" + H,
             "条件式の中では代入・複合代入はできません")
        diag("TH001 comma operator explained",
             "prep { var a: int = 0; var b: int = 0;"
             " a = 1, b = 2; }\n" + H, "カンマ演算子はありません")
        diag("TH001 multi declaration explained",
             "prep { var a: int = 12, b: int = 9; }\n" + H,
             "変数は1宣言に1つだけです")
        diag("TH001 dict literal explained",
             "prep { var x: int = {0: 12}; }\n" + H,
             "辞書・マップ・集合リテラルはありません")
        diag("TH027 tape push not deletable",
             "tape<int, 8> c;\nprep { c.push(1); }\n" + H,
             "tape に `push()` はありません")
        diag("TH001 loop explained",
             "prep { var x: int = 0; loop { x += 1;"
             " if (x > 2) { break; } } }\n" + H,
             "`loop` はありません")
        diag("TH001 until explained",
             "prep { var x: int = 3; until (x == 0)"
             " { x -= 1; } }\n" + H, "`until` はありません")
        diag("TH001 match explained",
             "prep { var x: int = 1; match x"
             " { 1 => { x = 2; } } }\n" + H,
             "`match` はありません")
        diag("TH001 walrus explained",
             "prep { a := 12; }\n" + H, "`:=` 宣言はありません")
        diag("TH001 missing semicolon after declaration",
             "prep {\n var a: int = 12\n var b: int = 9\n}\n" + H,
             "直前行の末尾にセミコロン")
        diag("TH001 null coalesce not ternary",
             "prep { var x: int = 0; var y: int = x ?? 1; }\n"
             + H, "`??` はありません", absent="三項演算子")
        diag("TH001 range expression explained",
             "prep { var r: int = 0..3; }\n" + H,
             "範囲式は when (ppem) の帯")
        diag("TH018 overload explained",
             "fpgm { fn f(x: int) -> int { return x; }"
             " fn f(x: int, y: int) -> int"
             " { return x + y; } }\n" + H,
             "オーバーロードはありません")
        diag("TH021 bare return in int fn explained",
             "fpgm { fn f() -> int { return; } }\n" + H,
             "return には値が要ります")
        diag("TH004 Center not Contour",
             'glyph("@") { Center.AlignToGrid();'
             " Baseline.AlignToGrid(); }\n",
             "`Center` セレクタはありません", args=outline,
             absent="もしかして `Contour`")
        diag("TH014 Extremes.Center explained",
             'glyph("@") { Contour[0].Extremes.Center.'
             "AlignToGrid(); " + AMP + " }\n",
             "Extremes に中央のメンバーはありません",
             args=outline)
        diag("TH014 VerticalPair.Middle explained",
             'glyph("&") { VerticalPair.Middle.AlignToGrid();'
             " Baseline.AlignToGrid(); }\n",
             "VerticalPair のメンバーは Leftmost",
             args=outline)
        diag("TH004 LeftSideBearing is metrics",
             'glyph("&") { LeftSideBearing.AlignToGrid();'
             " Baseline.AlignToGrid(); }\n",
             "`LeftSideBearing` セレクタはありません",
             args=outline)
        diag("TH014 AlignLeft not Left",
             'glyph("&") { Contour[0].Extremes.Left.'
             "AlignLeft(); " + AMP + " }\n",
             "`AlignLeft()` メソッドはありません",
             args=outline, absent="もしかして `Left`")
        diag("TH108 negative contour explained",
             'glyph("%") { Contour[-1].Extremes.Left.'
             "AlignToGrid(); Baseline.AlignToGrid(); }\n",
             "Contour の負の添字 `-1` はありません",
             args=outline)
        diag("TH001 contour range explained",
             'glyph("%") { Contour[0..4].Extremes.Left.'
             "AlignToGrid(); Baseline.AlignToGrid(); }\n",
             "Contour の範囲指定はありません", args=outline)
        diag("TH014 Contour.All explained",
             'glyph("%") { Contour.All.Extremes.Left.'
             "AlignToGrid(); Baseline.AlignToGrid(); }\n",
             "全輪郭一括指定はありません", args=outline)
        diag("TH001 advance in glyph explained",
             'glyph("&") { advance = 600.funits; ' + AMP
             + " }\n",
             "`advance` は glyph ブロック内では宣言できません",
             args=outline)
        diag("TH001 metrics width explained",
             'metrics("&") { width = 600.funits; }\n'
             'glyph("&") { ' + AMP + " }\n",
             "metrics の送り幅は width ではなく advance",
             args=outline)
        diag("TH001 kerning in glyph explained",
             'glyph("&") { kerning { pair("&", "@")'
             " => -40.funits; } " + AMP + " }\n",
             "kerning は glyph ブロック内ではなく",
             args=outline)
        diag("TH001 when inclusive range explained",
             'glyph("&") { ' + AMP
             + " when (ppem) { in 9..=12 =>"
             " Contour[0].Extremes.Left.ShiftX(0.5.px); } }\n",
             "when (ppem) の帯は両端含みで `..` です",
             args=outline)
        diag("TH001 token without val explained",
             "tokens { stem = 280.funits; }\n" + H,
             "tokens 内の宣言には val / const が要ります")
        diag("TH001 token type annotation explained",
             "tokens { val stem: funits = 280.funits; }\n" + H,
             "トークン宣言に型注釈は付きません")
        diag("TH071 uni glyph name decoded",
             'glyph("uni0057") { Contour[0].Extremes.Left.'
             "AlignToGrid(); Contour[0].Extremes.Bottom."
             "AlignToGrid(); }\n",
             '`uni0057` 形式のグリフ名は解決されません',
             args=modify)
        diag("TH071 alt glyph name explained",
             'glyph("W.alt") { Contour[0].Extremes.Left.'
             "AlignToGrid(); Contour[0].Extremes.Bottom."
             "AlignToGrid(); }\n",
             "代替名（.alt 等）は自動解決されません",
             args=modify)
        diag("TH040 four and 4 same codepoint",
             'glyph("4") { ' + AMP + " }\n"
             'glyph("four") { ' + AMP + " }\n",
             "`four` と `4` は同じコードポイント U+0034",
             args=modify)

        # JSON carries the same contextual hint.
        p = src("probe.tsharp",
                "tape<int, 8> c;\nprep { c.push(1); }\n" + H)
        rc, out, err = run(["--no-config", "--format", "json", p,
                            "--check"])
        try:
            entry = json.loads(out)["diagnostics"][0]
        except Exception:
            entry = {}
        check("json context_hint has tape push guidance",
              rc == 1 and entry.get("code") == "TH027"
              and "push()" in (entry.get("context_hint") or ""),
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
    print(f"test_compiler136_realuse_a: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
