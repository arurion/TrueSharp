#!/usr/bin/env python3
"""compiler156 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on examples
different from compiler130-155 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck, Langton's ant, Minsky
machine, abelian sandpile, busy beaver, Tower of Hanoi,
Josephus, KMP, Dijkstra, knapsack, BFS maze, Kruskal,
Levenshtein, Mandelbrot, 8-queens, perceptron, Huffman,
CRC-16, toy RSA, xorshift shuffle, quicksort, heapsort):

1. Turing-complete play: bottom-up mergesort (run width
   doubling 1/2/4/8, auxiliary tape, no recursion)
   sorting [38, 27, 43, 3, 9, 82, 10, 55, 21, 64] ->
   [3, 9, 10, 21, 27, 38, 43, 55, 64, 82] with 26
   comparisons and 40 moves, verified against an
   independent Python simulation.  Outline borrowed from
   Liberation Serif Bold Italic (UPEM 2048) glyph M
   (1 contour; that file was used before, not for an M
   outline).
2. Easier hinting: ugaritic letters alpa/beta/gamla/ho
   in Noto Sans Ugaritic Regular (UPEM 1000, 36 glyphs,
   no cvt/fpgm/instructions at all initially; contours
   1/1/1/3), ppem bands on alpa, a stem token
   75.funits on gamla (VerticalPair.Leftmost.Width),
   via Modify keep-append.  A cvt holding just [75] is
   created; still no fpgm.  That file had not been used
   before.
3. Modifying an existing font: Noto Sans Imperial
   Aramaic Regular (UPEM 1000, 36 glyphs, likewise
   unhinted) glyphs u10840 (letter aleph, 1 contour,
   0->55 bytes) and u10841 (letter beth, 1 contour,
   0->55 bytes), keep-append; glyph count unchanged,
   still no cvt/fpgm.  That file had not been used
   before.

Friction found was diagnostic, not semantic.  Probing the
natural next spellings showed bare/generic or misleading
diagnostics for: mergesort/merge_sort/merge/auxiliary/
buffer/run/stable_sort/msort declarations (bare TH001;
sort already explained tape), the same names as var
types (bare TH051), mergesort/merge_sort/msort/
stable_sort/split/divide builtins (bare TH057; merge
already explained itself as Huffman tree construction),
tape fields merge/aux/buffer/run/mid/left_half/
right_half/merged (bare TH059), Ugaritic/Alpa/Beta/
Gamla/Ho/Shin/Thanna/To/I/U/WordDivider and
ImperialAramaic/Aramaic/Aleph/Beth/He/Pe/Shin/Taw/
NumberOne selectors (sent to raw_pt; Shin/Mem/Nun are
letter names in both scripts, so the glyph range on the
line decides), and glyph("ugaritic-alpa"/"ugaritic-ho"/
"ugaritic-word-divider"/"alpa"/
"imperial-aramaic-aleph"/"aramaic-aleph") (generic
TH071).  Bare "aleph" already resolves as a post name
in IPA P Gothic and bare "beth" is also a Hebrew letter
name, so neither is decoded in TH071; the generic
selector names are gated on a glyph of that script on
the same line.  These tests pin the diag-catalog fixes;
normal-input output bytes are unchanged (hashes compared
against the pre-edit baseline).  Not a GA/freeze/
completion declaration.
"""
from __future__ import annotations
import hashlib, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
SERIF_BI = Path("/usr/share/fonts/truetype/liberation/"
                "LiberationSerif-BoldItalic.ttf")
IPA_P = Path("/usr/share/fonts/opentype/ipafont-gothic/ipagp.ttf")
UGARITIC = Path("/usr/share/fonts/truetype/noto/"
                "NotoSansUgaritic-Regular.ttf")
ARAMAIC = Path("/usr/share/fonts/truetype/noto/"
               "NotoSansImperialAramaic-Regular.ttf")
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, cwd=None):
    r = subprocess.run(CLI + args, capture_output=True, text=True,
                       cwd=cwd or ROOT)
    return r.returncode, r.stdout, r.stderr


def aligns(n, skip=()):
    out = []
    for i in range(n):
        if (i, "Left") not in skip:
            out.append(f"  Contour[{i}].Extremes.Left.AlignToGrid();")
        if (i, "Bottom") not in skip:
            out.append(f"  Contour[{i}].Extremes.Bottom.AlignToGrid();")
    return "\n".join(out)


def instr(font, glyph):
    gl = font["glyf"][glyph]
    if hasattr(gl, "program") and gl.program:
        return len(gl.program.bytecode)
    return 0


MS = """\
// bottom-up mergesort, auxiliary tape, no recursion.
tape<int, 10> a;
tape<int, 10> tmp;
tape<int, 8> stats;
prep {
  a[0]=38; a[1]=27; a[2]=43; a[3]=3; a[4]=9;
  a[5]=82; a[6]=10; a[7]=55; a[8]=21; a[9]=64;
  var cmp: int = 0;
  var moves: int = 0;
  var width: int = 1;
  while (width < 10) {
    var lo: int = 0;
    while (lo < 10) {
      var mid: int = lo + width;
      if (mid > 10) { mid = 10; }
      var hi: int = lo + 2 * width;
      if (hi > 10) { hi = 10; }
      var i: int = lo;
      var j: int = mid;
      var k: int = lo;
      while (k < hi) {
        var take_left: int = 0;
        if (i < mid) {
          if (j >= hi) { take_left = 1; } else {
            cmp = cmp + 1;
            if (a[i] <= a[j]) { take_left = 1; }
          }
        }
        if (take_left == 1) { tmp[k] = a[i]; i = i + 1; }
        else { tmp[k] = a[j]; j = j + 1; }
        moves = moves + 1;
        k = k + 1;
      }
      var c: int = lo;
      while (c < hi) { a[c] = tmp[c]; c = c + 1; }
      lo = lo + 2 * width;
    }
    width = width * 2;
  }
  stats[0]=cmp; stats[1]=moves; stats[2]=a[0]; stats[3]=a[9];
}
glyph("M") {
""" + aligns(1) + """
  compute {
    Contour[0].Extremes.Left.ShiftX(cast<px>(stats[0] % 4));
  }
}
glyph("space") {}
"""

UGARITIC_SRC = f"""\
tokens {{
  val stem = 75.funits;
}}
glyph("\U00010380") {{
{aligns(1)}
  when (ppem) {{
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }}
}}
glyph("\U00010381") {{
{aligns(1)}
}}
glyph("\U00010382") {{
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
{aligns(1, skip=((0, "Left"),))}
}}
glyph("\U00010385") {{
{aligns(3)}
}}
"""

ARAMAIC_SRC = f"""\
glyph("\U00010840") {{
{aligns(1)}
}}
glyph("\U00010841") {{
{aligns(1)}
}}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')


def main():
    for label, font in (("LiberationSerifBoldItalic", SERIF_BI),
                        ("NotoSansUgaritic", UGARITIC),
                        ("NotoSansImperialAramaic", ARAMAIC)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent bottom-up mergesort cross-check.
    a = [38, 27, 43, 3, 9, 82, 10, 55, 21, 64]
    cmp = moves = 0
    width = 1
    while width < 10:
        lo = 0
        while lo < 10:
            mid = min(lo + width, 10)
            hi = min(lo + 2 * width, 10)
            i, j = lo, mid
            tmp = a[:]
            for k in range(lo, hi):
                take_left = False
                if i < mid:
                    if j >= hi:
                        take_left = True
                    else:
                        cmp += 1
                        take_left = a[i] <= a[j]
                if take_left:
                    tmp[k] = a[i]
                    i += 1
                else:
                    tmp[k] = a[j]
                    j += 1
                moves += 1
            a[lo:hi] = tmp[lo:hi]
            lo += 2 * width
        width *= 2
    check("mergesort simulation: sorted, cmp, moves",
          a == [3, 9, 10, 21, 27, 38, 43, 55, 64, 82]
          and cmp == 26 and moves == 40,
          f"{a} {cmp} {moves}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: mergesort -----------
        ms_src = src("mergesort.tsharp", MS)
        rc, out, err = run(["--no-config", ms_src,
                            "--outline-font", str(SERIF_BI),
                            "-o", str(tmp / "mergesort.ttf")])
        check("mergesort standalone (Liberation Serif Bold Italic M)",
              rc == 0 and (tmp / "mergesort.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "mergesort.ttf"))
            check("mergesort glyphs + instructions + prep",
                  f.getGlyphOrder() == [".notdef", "M", "space"]
                  and instr(f, "M") == 106
                  and len(f["prep"].program.bytecode) == 977,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "mergesort.ttf").read_bytes()).hexdigest()
            check("mergesort bytes unchanged from baseline",
                  got == "9f873b992e119c4bc7013780bafb4a3f"
                         "0db59cb93f078dff44181b789b89ccc1",
                  got[:16])

        # --- 2. Hinting: ugaritic letters, token, bands ---
        ug = src("ugaritic.tsharp", UGARITIC_SRC)
        rc, out, err = run(["--no-config", ug,
                            "--input-font", str(UGARITIC),
                            "-o", str(tmp / "ugaritic.ttf")])
        check("hinting ugaritic letters (Noto Sans Ugaritic)",
              rc == 0 and (tmp / "ugaritic.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(UGARITIC))
            after = TTFont(str(tmp / "ugaritic.ttf"))
            check("ugaritic cvt created, instructions added",
                  "cvt " not in before and "fpgm" not in before
                  and list(after["cvt "].values) == [75]
                  and "fpgm" not in after
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 36
                  and [instr(before, g) for g in
                       ("u10380", "u10381", "u10382", "u10385")]
                  == [0, 0, 0, 0]
                  and [instr(after, g) for g in
                       ("u10380", "u10381", "u10382", "u10385")]
                  == [169, 55, 92, 67])
            got = hashlib.sha256(
                (tmp / "ugaritic.ttf").read_bytes()).hexdigest()
            check("ugaritic bytes unchanged from baseline",
                  got == "05b2562d16b175df890f35b1d6c12445"
                         "c5cad111381d4b76b86af815a19b6aab",
                  got[:16])

        # Post names resolve as written (no fix needed).
        p = src("probe.tsharp",
                'glyph("u10380") {\n' + aligns(1) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(UGARITIC)])
        check("u10380 post name resolves",
              rc == 0, (out + err)[:160])
        p = src("probe.tsharp",
                'glyph("u10840") {\n' + aligns(1) + "\n}\n"
                'glyph("u10841") {\n' + aligns(1) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(ARAMAIC)])
        check("u10840/u10841 post names resolve",
              rc == 0, (out + err)[:160])

        # --- 3. Modify Noto Sans Imperial Aramaic aleph/beth
        mod = src("modify.tsharp", ARAMAIC_SRC)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(ARAMAIC), "-o",
                            str(tmp / "modified.ttf")])
        check("modify Noto Sans Imperial Aramaic aleph+beth",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(ARAMAIC))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify added aleph/beth instructions, kept glyphs",
                  instr(before, "u10840") == 0
                  and instr(after, "u10840") == 55
                  and instr(before, "u10841") == 0
                  and instr(after, "u10841") == 55
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 36
                  and "cvt " not in after
                  and "fpgm" not in after)
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "84c6d39ea6d72de14a092f74f234760b"
                         "47919b766a15698b6042cc6e948ca335",
                  got[:16])

        # --- Diagnostic friction ---------------------------
        def diag(name, text, needle, args=(), absent=None):
            p = src("probe.tsharp", text)
            rc, out, err = run(["--no-config", p, "--check",
                                *args])
            check(name, rc == 1 and needle in err
                  and (absent is None or absent not in err),
                  err.strip()[:240])
            return err

        outline = ("--outline-font", str(IPA_P))
        for t in ("mergesort", "merge_sort", "merge",
                  "auxiliary", "buffer", "run",
                  "stable_sort", "msort"):
            diag(f"TH001 {t} decl explained",
                 f"{t} x;\n" + H,
                 f"`{t}` 型はありません。マージ・ソート・補助配列型自体が無く")
        for t in ("mergesort", "merge", "buffer", "run",
                  "stable_sort"):
            diag(f"TH051 var {t} explained",
                 f"prep {{ var x: {t} = 0; }}\n" + H,
                 f"`{t}` 型はありません。対象列と補助配列は tape",
                 absent="もしかして")
        for fn, tail in (
                ("mergesort", "併合・並べ替えは while ループで"),
                ("merge_sort", "併合・並べ替えは while ループで"),
                ("msort", "併合・並べ替えは while ループで"),
                ("stable_sort", "併合・並べ替えは while ループで"),
                ("split", "分割は添字計算で"),
                ("divide", "分割は添字計算で")):
            diag(f"TH057 {fn} explained",
                 f"prep {{ var x: int = {fn}(1); }}\n" + H,
                 f"組み込み関数 `{fn}` はありません。{tail}")
        for field in ("merge", "aux", "buffer", "run",
                      "mid", "left_half", "right_half",
                      "merged"):
            diag(f"TH059 {field} is tape elements",
                 "tape<int, 8> a;\n"
                 f"prep {{ var x: int = a.{field}; }}\n" + H,
                 f"tape に `.{field}` フィールドはありません"
                 "（マージ・",
                 absent="もしかして")
        for sel in ("Ugaritic", "Alpa", "Beta", "Gamla",
                    "Ho", "Shin", "Thanna", "To", "I", "U",
                    "WordDivider"):
            diag(f"TH004 ugaritic {sel} is contours",
                 f'glyph("\U00010380") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "ウガリット文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        for sel in ("ImperialAramaic", "Aramaic", "Aleph",
                    "Beth", "He", "Pe", "Shin", "Taw",
                    "NumberOne"):
            diag(f"TH004 imperial aramaic {sel} is contours",
                 f'glyph("\U00010840") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "帝国アラム文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        # Lydian A guidance is unchanged.
        diag("TH004 lydian A unchanged",
             'glyph("\U00010920") { A.AlignToGrid(); '
             + ONE + " }\n",
             "`A` セレクタはありません。"
             "リュディア文字は文字名では選べず",
             args=outline)
        for name, char, post in (
                ("ugaritic-alpa", "\U00010380", "u10380"),
                ("ugaritic-beta", "\U00010381", "u10381"),
                ("ugaritic-gamla", "\U00010382", "u10382"),
                ("ugaritic-ho", "\U00010385", "u10385"),
                ("ugaritic-shin", "\U0001038c", "u1038C"),
                ("ugaritic-thanna", "\U00010398", "u10398"),
                ("ugaritic-word-divider",
                 "\U0001039f", "u1039F"),
                ("alpa", "\U00010380", "u10380"),
                ("imperial-aramaic-aleph",
                 "\U00010840", "u10840"),
                ("imperial-aramaic-beth",
                 "\U00010841", "u10841"),
                ("imperial-aramaic-taw",
                 "\U00010855", "u10855"),
                ("imperial-aramaic-number-one",
                 "\U00010858", "u10858"),
                ("aramaic-aleph", "\U00010840", "u10840")):
            diag(f"TH071 {name} decoded",
                 f'glyph("{name}") {{ ' + ONE + " }\n",
                 f'`{name}` というグリフ名は解決されません。'
                 f'{char} なら glyph("{char}") か post 名 '
                 f'glyph("{post}")', args=outline)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
