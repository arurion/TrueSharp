#!/usr/bin/env python3
"""compiler140 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on fonts/examples
different from compiler130-139 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck, Langton's ant, Minsky
machine, abelian sandpile, busy beaver, Tower of Hanoi;
DejaVu/Liberation/Free/Noto/cmr10/cmmi10/msbm10/OpenSymbol
faces already used there):

1. Turing-complete play: Josephus J(41,3) on a 41-cell alive
   tape (40 eliminations, survivor index 30, verified against
   an independent Python simulation), outline borrowed from
   cmsy10 glyph A (2 contours).
2. Easier hinting: guillemets/bar from Liberation Serif Bold
   (2/2/1 contours), a stem token on bar, ppem bands on the
   left guillemet.
3. Modifying an existing font: FreeSerif (UPEM 1000, 13,477
   glyphs) glyphs dagger and daggerdbl, keep-append.

Friction found was diagnostic, not semantic.  Probing the
natural next spellings showed bare/generic or misleading
diagnostics for: tape aggregates alive.sum()/count(1)/any()
(did-you-meaned to the Baseline selector), sum(alive) /
count(alive) / mod(a, b), chained comparison 0 <= idx < 41
(reported as a unit mismatch), Chevron/Pipe/Quote/
AngleBracket selectors (sent to raw_pt), Mirror/FlipX/
SameAs/AlignWith, MatchWidth (did-you-meaned to Width),
Contour[i].Width / Extremes.Width, when comma bands and a
same-line else arm, unit suffixes without the dot (280fu /
1px), and glyph("<<"/"pipe"/"vertical-bar"/
"left-guillemet"/"guillemetleft"/"double-dagger"/
"ddagger").  These tests pin the diag-catalog fixes;
normal-input output bytes are unchanged (hashes compared
against the pre-edit baseline).
Not a GA/freeze/completion declaration.
"""
from __future__ import annotations
import hashlib, json, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
CMSY = Path("/usr/share/fonts/truetype/lyx/cmsy10.ttf")
SERIF_B = Path("/usr/share/fonts/truetype/liberation/"
               "LiberationSerif-Bold.ttf")
FREE_SERIF = Path("/usr/share/fonts/truetype/freefont/"
                  "FreeSerif.ttf")
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, cwd=None):
    r = subprocess.run(CLI + args, capture_output=True, text=True,
                       cwd=cwd or ROOT)
    return r.returncode, r.stdout, r.stderr


JOSEPHUS = """\
// Josephus J(41,3): every 3rd living person eliminated.
tape<int, 41> alive;
tape<int, 4> result;
prep {
  var i: int = 0;
  while (i < 41) { alive[i] = 1; i += 1; }
  var remaining: int = 41;
  var idx: int = 0;
  var checksum: int = 0;
  while (remaining > 1) {
    var count: int = 0;
    while (count < 3) {
      if (alive[idx] == 1) { count += 1; }
      if (count < 3) {
        idx += 1;
        if (idx == 41) { idx = 0; }
      }
    }
    alive[idx] = 0;
    remaining -= 1;
    checksum = checksum * 3 + idx + 1;
    idx += 1;
    if (idx == 41) { idx = 0; }
  }
  var survivor: int = 0;
  i = 0;
  while (i < 41) {
    if (alive[i] == 1) { survivor = i; }
    i += 1;
  }
  result[0] = survivor;
  result[1] = 40;
  result[2] = checksum % 97;
}
glyph("A") {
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

QUOTES = """\
tokens {
  val stem = 280.funits;
}
glyph("«") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
  when (ppem) {
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }
}
glyph("»") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
}
glyph("|") {
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
}
glyph("space") {}
"""

MODIFY = """\
glyph("†") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
}
glyph("‡") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')
BAR = ('tokens { val stem = 280.funits; }\n'
       'glyph("|") { VerticalPair.Leftmost.Width.'
       'ConstrainTo(Tokens.stem);'
       ' Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid(); }\n'
       'glyph("space") {}\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')
TWO = (ONE + ' Contour[1].Extremes.Left.AlignToGrid();'
       ' Contour[1].Extremes.Bottom.AlignToGrid();')


def main():
    for label, font in (("cmsy10", CMSY),
                        ("LiberationSerif-Bold", SERIF_B),
                        ("FreeSerif", FREE_SERIF)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent simulation of Josephus J(41,3).
    alive = list(range(41))
    idx = 0
    order = []
    while len(alive) > 1:
        idx = (idx + 2) % len(alive)
        order.append(alive.pop(idx))
    checksum = 0
    for x in order:
        checksum = checksum * 3 + x + 1
    check("josephus simulation: survivor 30, checksum%97=91",
          alive == [30] and len(order) == 40
          and order[0] == 2 and order[-1] == 15
          and checksum % 97 == 91,
          f"survivor={alive} checksum={checksum % 97}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: Josephus ---------------
        josephus_src = src("josephus.trs", JOSEPHUS)
        rc, out, err = run(["--no-config", josephus_src,
                            "--outline-font", str(CMSY),
                            "-o", str(tmp / "josephus.ttf")])
        check("josephus standalone (cmsy10 A)",
              rc == 0 and (tmp / "josephus.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "josephus.ttf"))
            check("josephus glyphs + A instructions + prep",
                  f.getGlyphOrder() == [".notdef", "A", "space"]
                  and len(f["glyf"]["A"].program.bytecode) > 0
                  and len(f["prep"].program.bytecode) > 0,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "josephus.ttf").read_bytes()).hexdigest()
            check("josephus bytes unchanged from pre-edit baseline",
                  got == "68a876859a3939e6a0ab7c2c27a5ebeb09d769"
                         "4e864e991e5cf2497a8061a41b", got[:16])

        # --- 2. Hinting: guillemets/bar, token, ppem bands ---
        quotes = src("quotes.tsharp", QUOTES)
        rc, out, err = run(["--no-config", quotes,
                            "--outline-font", str(SERIF_B),
                            "-o", str(tmp / "quotes.ttf")])
        check("hinting standalone (Liberation Serif Bold)",
              rc == 0 and (tmp / "quotes.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "quotes.ttf"))
            check("quotes cvt stem token + glyph order",
                  list(f["cvt "].values) == [280]
                  and f.getGlyphOrder()
                  == [".notdef", "«", "»", "|", "space"],
                  str(list(f["cvt "].values)))
            got = hashlib.sha256(
                (tmp / "quotes.ttf").read_bytes()).hexdigest()
            check("quotes bytes unchanged from baseline",
                  got == "48cda77c60c73c1ea086f801373c7a656e819"
                         "71fb0a6ed5c16428b45d4a1b379", got[:16])

        # glyph("bar") / glyph("guillemotleft") resolve via
        # post name (no fix needed).
        p = src("probe.tsharp",
                'glyph("bar") { ' + ONE + ' }\n'
                'glyph("guillemotleft") { ' + TWO + ' }\n'
                'glyph("space") {}\n')
        rc, out, err = run(["--no-config", p, "--check",
                            "--outline-font", str(SERIF_B)])
        check("glyph bar/guillemotleft post names resolve",
              rc == 0, (out + err)[:160])

        # --- 3. Modify FreeSerif dagger/daggerdbl ------------
        mod = src("modify.tsharp", MODIFY)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(FREE_SERIF), "-o",
                            str(tmp / "modified.ttf")])
        check("modify FreeSerif dagger+daggerdbl",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(FREE_SERIF))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify grew dagger/daggerdbl, kept glyphs",
                  len(after["glyf"]["dagger"].program.bytecode)
                  > len(before["glyf"]["dagger"].program.bytecode)
                  and len(after["glyf"]["daggerdbl"]
                          .program.bytecode)
                  > len(before["glyf"]["daggerdbl"]
                        .program.bytecode)
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 13477
                  and len(after["fpgm"].program.bytecode)
                  == len(before["fpgm"].program.bytecode))
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "585b99726c555e5aabd7ee7acc1854b60ccee"
                         "43fe639782f7bee66994230e4a3", got[:16])

        # --- Diagnostic friction --------------------------------
        def diag(name, text, needle, args=(), absent=None):
            p = src("probe.tsharp", text)
            rc, out, err = run(["--no-config", p, "--check", *args])
            check(name, rc == 1 and needle in err
                  and (absent is None or absent not in err),
                  err.strip()[:240])
            return err

        outline = ("--outline-font", str(SERIF_B))
        modify = ("--input-font", str(FREE_SERIF))
        tape = "tape<int, 41> alive;\n"
        diag("TH059 alive.sum is a loop, not Baseline",
             tape + "prep { var s: int = alive.sum(); }\n" + H,
             "tape に集計メソッド `.sum()` はありません",
             absent="もしかして `Baseline`")
        diag("TH059 alive.count(1) is a loop",
             tape + "prep { var s: int = alive.count(1); }\n" + H,
             "tape に集計メソッド `.count()` はありません",
             absent="もしかして `Baseline`")
        diag("TH059 alive.any is a loop",
             tape + "prep { var s: bool = alive.any(); }\n" + H,
             "tape に集計メソッド `.any()` はありません",
             absent="もしかして `Baseline`")
        diag("TH057 sum(alive) explained",
             tape + "prep { var s: int = sum(alive); }\n" + H,
             "組み込み関数 `sum` はありません")
        diag("TH057 count(alive) explained",
             tape + "prep { var s: int = count(alive); }\n" + H,
             "組み込み関数 `count` はありません")
        diag("TH057 mod explained",
             "prep { var x: int = mod(50, 41); }\n" + H,
             "`mod(...)` はありません。剰余は `%`")
        diag("TH023 chained comparison explained",
             "prep { var i: int = 0;"
             " if (0 <= i < 41) { i = 1; } }\n" + H,
             "比較の連鎖（0 <= idx < 41 の形）はありません")
        diag("TH004 Chevron is contours",
             'glyph("«") { Chevron.AlignToGrid(); ' + TWO + " }\n",
             "`Chevron` セレクタはありません",
             args=outline, absent="raw_pt(n)")
        diag("TH004 Pipe is VerticalPair",
             'glyph("|") { Pipe.AlignToGrid(); ' + ONE + " }\n",
             "縦棒のステムは VerticalPair.Leftmost",
             args=outline, absent="raw_pt(n)")
        diag("TH004 Quote is contours",
             'glyph("«") { Quote.AlignToGrid(); ' + TWO + " }\n",
             "`Quote` セレクタはありません",
             args=outline, absent="raw_pt(n)")
        diag("TH004 AngleBracket is contours",
             'glyph("«") { AngleBracket.AlignToGrid(); '
             + TWO + " }\n",
             "`AngleBracket` セレクタはありません",
             args=outline, absent="raw_pt(n)")
        diag("TH014 Mirror explained",
             'glyph("»") { Contour[0].Mirror(Contour[1]); '
             + TWO + " }\n",
             "`Mirror()` メソッドはありません", args=outline)
        diag("TH014 FlipX explained",
             'glyph("»") { Contour[0].Extremes.Left.FlipX(); '
             + TWO + " }\n",
             "`FlipX()` メソッドはありません", args=outline)
        diag("TH014 SameAs explained",
             'glyph("»") { Contour[1].Extremes.Left.'
             'SameAs(Contour[0].Extremes.Left); ' + ONE
             + " Contour[1].Extremes.Bottom.AlignToGrid(); }\n",
             "`SameAs()` メソッドはありません", args=outline)
        diag("TH014 AlignWith explained",
             'glyph("»") { Contour[1].Extremes.Left.'
             'AlignWith(Contour[0].Extremes.Left); ' + ONE
             + " Contour[1].Extremes.Bottom.AlignToGrid(); }\n",
             "`AlignWith()` メソッドはありません", args=outline)
        diag("TH014 MatchWidth keeps Width.ConstrainTo",
             BAR.replace("Width.ConstrainTo(Tokens.stem)",
                         "MatchWidth(Tokens.stem)"),
             "寸法の固定は .Width.ConstrainTo", args=outline,
             absent="もしかして `Width`")
        diag("TH014 Contour.Width explained",
             'glyph("|") { Contour[0].Width.'
             'ConstrainTo(280.funits); ' + ONE + " }\n",
             "輪郭・辺に `.Width` は付きません", args=outline)
        diag("TH014 Extremes.Width explained",
             'glyph("|") { Contour[0].Extremes.Width.'
             'ConstrainTo(280.funits); ' + ONE + " }\n",
             "輪郭・辺に `.Width` は付きません", args=outline)
        diag("TH001 when comma bands explained",
             'glyph("«") { ' + TWO
             + " when (ppem) { in 9..13, 14..24 =>"
               " Contour[0].Extremes.Left.ShiftX(0.5.px);"
               " } }\n",
             "when (ppem) の帯はカンマで並べられません",
             args=outline)
        diag("TH001 when else arm explained",
             'glyph("«") { ' + TWO
             + " when (ppem) { in 9..13 =>"
               " Contour[0].Extremes.Left.ShiftX(0.5.px);"
               " else =>"
               " Contour[0].Extremes.Left.ShiftX(0.25.px);"
               " } }\n",
             "when (ppem) に else / default アームは"
             "ありません", args=outline)
        diag("TH001 280fu explained",
             BAR.replace("280.funits", "280fu"),
             "単位サフィックスはドット付きです"
             "（`.funits`。例: 280.funits）", args=outline)
        diag("TH001 1px explained",
             'glyph("|") { ' + ONE
             + " Contour[0].Extremes.Left.ShiftX(1px); }\n",
             "単位サフィックスはドット付きです"
             "（`.px`。例: 0.5.px）", args=outline)
        diag("TH071 << decoded",
             'glyph("<<") { ' + ONE + " }\n",
             '`<<` というグリフ名は解決されません。« なら'
             ' glyph("«") か post 名'
             ' glyph("guillemotleft")', args=outline)
        diag("TH071 pipe decoded",
             'glyph("pipe") { ' + ONE + " }\n",
             '`pipe` というグリフ名は解決されません。| なら'
             ' glyph("|") か post 名 glyph("bar")',
             args=outline)
        diag("TH071 vertical-bar decoded",
             'glyph("vertical-bar") { ' + ONE + " }\n",
             '`vertical-bar` というグリフ名は解決されません。'
             '| なら glyph("|") か post 名 glyph("bar")',
             args=outline)
        diag("TH071 left-guillemet decoded",
             'glyph("left-guillemet") { ' + ONE + " }\n",
             '`left-guillemet` というグリフ名は解決され'
             'ません。« なら glyph("«") か post 名'
             ' glyph("guillemotleft")', args=outline)
        diag("TH071 guillemetleft decoded",
             'glyph("guillemetleft") { ' + TWO + " }\n",
             '`guillemetleft` というグリフ名は解決され'
             'ません。« なら glyph("«") か post 名'
             ' glyph("guillemotleft")', args=outline)
        diag("TH071 double-dagger decoded",
             'glyph("double-dagger") { ' + ONE + " }\n",
             '`double-dagger` というグリフ名は解決され'
             'ません。‡ なら glyph("‡") か post 名'
             ' glyph("daggerdbl")', args=modify)
        diag("TH071 ddagger decoded",
             'glyph("ddagger") { ' + ONE + " }\n",
             '`ddagger` というグリフ名は解決されません。'
             '‡ なら glyph("‡") か post 名'
             ' glyph("daggerdbl")', args=modify)

        # JSON carries the same contextual hint.
        p = src("probe.tsharp",
                tape + "prep { var s: int = alive.sum(); }\n"
                + H)
        rc, out, err = run(["--no-config", "--format", "json", p,
                            "--check"])
        try:
            entry = json.loads(out)["diagnostics"][0]
        except Exception:
            entry = {}
        check("json context_hint has tape-aggregate guidance",
              rc == 1 and entry.get("code") == "TH059"
              and "集計メソッド" in (entry.get("context_hint")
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
    print(f"test_compiler140_realuse_a: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
