#!/usr/bin/env python3
"""compiler157 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on examples
different from compiler130-156 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck, Langton's ant, Minsky
machine, abelian sandpile, busy beaver, Tower of Hanoi,
Josephus, KMP, Dijkstra, knapsack, BFS maze, Kruskal,
Levenshtein, Mandelbrot, 8-queens, perceptron, Huffman,
CRC-16, toy RSA, xorshift shuffle, quicksort, heapsort,
mergesort):

1. Turing-complete play: LSD radix sort (base 10, three
   counting passes, no comparisons, no recursion)
   sorting [170, 45, 75, 90, 802, 24, 2, 66] ->
   [2, 24, 45, 66, 75, 90, 170, 802] with 24 scatter
   moves, verified against an independent Python
   simulation (per-pass intermediates pinned too).
   Outline borrowed from Liberation Sans Italic
   (UPEM 2048) glyph K (1 contour; that file was used
   before for lowercase a/t/s hinting, not for a K
   outline).
2. Easier hinting: palmyrene letters aleph/beth/gimel/
   resh in Noto Sans Palmyrene Regular (UPEM 1000,
   57 glyphs, no cvt/fpgm/prep/instructions at all
   initially; contours 1/1/1/2), ppem bands on aleph,
   a stem token 70.funits on gimel
   (VerticalPair.Leftmost.Width), via Modify
   keep-append.  A cvt holding just [70] is created;
   still no fpgm.  That file had not been used before.
3. Modifying an existing font: Noto Sans Nabataean
   Regular (UPEM 1000, 45 glyphs, likewise unhinted)
   glyphs u10880 (letter final aleph, 1 contour,
   0->55 bytes) and u10881 (letter aleph, 2 contours,
   0->61 bytes), keep-append; glyph count unchanged,
   still no cvt/fpgm.  That file had not been used
   before.

Friction found was diagnostic, not semantic.  Probing the
natural next spellings showed bare/generic or misleading
diagnostics for: radix/radix_sort/counting/counting_sort/
bucket/bucket_sort/digit/pass/histogram declarations
(bare TH001; frequency already explained tape), the same
names as var types (bare TH051), radix_sort/counting_sort/
bucket_sort/radix/bucket/digit_of builtins (bare TH057;
count already explained tape aggregation), tape fields
bucket/buckets/counts/pass/radix/histogram (bare TH059)
and digit (did-you-meaned to the Right selector),
Palmyrene/Aleph/FinalNun/LeftPointingFleuron/NumberTwenty
and Nabataean/FinalAleph/Aleph/FinalShin/
CruciformNumberFour/NumberHundred selectors (sent to
raw_pt; the generic letter names are shared with
Imperial Aramaic/Ugaritic/Hebrew, so the glyph range on
the line decides), and glyph("palmyrene-aleph"/
"palmyrene-final-nun"/"nabataean-final-aleph"/
"nabataean-number-hundred") (generic TH071).  Bare letter
names are not decoded in TH071.  These tests pin the
diag-catalog fixes; normal-input output bytes are
unchanged (hashes compared against the pre-edit
baseline).  Not a GA/freeze/completion declaration.
"""
from __future__ import annotations
import hashlib, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
SANS_I = Path("/usr/share/fonts/truetype/liberation/"
              "LiberationSans-Italic.ttf")
IPA_P = Path("/usr/share/fonts/opentype/ipafont-gothic/ipagp.ttf")
PALMYRENE = Path("/usr/share/fonts/truetype/noto/"
                 "NotoSansPalmyrene-Regular.ttf")
NABATAEAN = Path("/usr/share/fonts/truetype/noto/"
                 "NotoSansNabataean-Regular.ttf")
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


RADIX = """\
// LSD radix sort, base 10, counting passes, no recursion.
tape<int, 8> a;
tape<int, 8> out;
tape<int, 10> cnt;
tape<int, 8> stats;
prep {
  a[0]=170; a[1]=45; a[2]=75; a[3]=90;
  a[4]=802; a[5]=24; a[6]=2; a[7]=66;
  var moves: int = 0;
  var exp: int = 1;
  var pass: int = 0;
  while (pass < 3) {
    var d: int = 0;
    while (d < 10) { cnt[d] = 0; d = d + 1; }
    var i: int = 0;
    while (i < 8) {
      var dig: int = (a[i] / exp) % 10;
      cnt[dig] = cnt[dig] + 1;
      i = i + 1;
    }
    var s: int = 0;
    d = 0;
    while (d < 10) { var t: int = cnt[d]; cnt[d] = s; s = s + t; d = d + 1; }
    i = 0;
    while (i < 8) {
      var dig2: int = (a[i] / exp) % 10;
      out[cnt[dig2]] = a[i];
      cnt[dig2] = cnt[dig2] + 1;
      moves = moves + 1;
      i = i + 1;
    }
    i = 0;
    while (i < 8) { a[i] = out[i]; i = i + 1; }
    exp = exp * 10;
    pass = pass + 1;
  }
  stats[0]=moves; stats[1]=a[0]; stats[2]=a[7]; stats[3]=pass;
}
glyph("K") {
""" + aligns(1) + """
  compute {
    Contour[0].Extremes.Left.ShiftX(cast<px>(stats[0] % 4));
  }
}
glyph("space") {}
"""

PALMYRENE_SRC = f"""\
tokens {{
  val stem = 70.funits;
}}
glyph("\U00010860") {{
{aligns(1)}
  when (ppem) {{
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }}
}}
glyph("\U00010861") {{
{aligns(1)}
}}
glyph("\U00010862") {{
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
{aligns(1, skip=((0, "Left"),))}
}}
glyph("\U00010874") {{
{aligns(2)}
}}
"""

NABATAEAN_SRC = f"""\
glyph("\U00010880") {{
{aligns(1)}
}}
glyph("\U00010881") {{
{aligns(2)}
}}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')


def main():
    for label, font in (("LiberationSansItalic", SANS_I),
                        ("NotoSansPalmyrene", PALMYRENE),
                        ("NotoSansNabataean", NABATAEAN)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent LSD radix-sort cross-check.
    a = [170, 45, 75, 90, 802, 24, 2, 66]
    moves = 0
    exp = 1
    passes = []
    for _ in range(3):
        cnt = [0] * 10
        for v in a:
            cnt[(v // exp) % 10] += 1
        s = 0
        for d in range(10):
            t = cnt[d]
            cnt[d] = s
            s += t
        out = [0] * 8
        for v in a:
            dig = (v // exp) % 10
            out[cnt[dig]] = v
            cnt[dig] += 1
            moves += 1
        a = out[:]
        passes.append(a[:])
        exp *= 10
    check("radix simulation: passes, sorted, moves",
          passes == [[170, 90, 802, 2, 24, 45, 75, 66],
                     [802, 2, 24, 45, 66, 170, 75, 90],
                     [2, 24, 45, 66, 75, 90, 170, 802]]
          and moves == 24,
          f"{passes} {moves}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: radix sort ----------
        rs_src = src("radix.tsharp", RADIX)
        rc, out, err = run(["--no-config", rs_src,
                            "--outline-font", str(SANS_I),
                            "-o", str(tmp / "radix.ttf")])
        check("radix standalone (Liberation Sans Italic K)",
              rc == 0 and (tmp / "radix.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "radix.ttf"))
            check("radix glyphs + instructions + prep",
                  f.getGlyphOrder() == [".notdef", "K", "space"]
                  and instr(f, "K") == 106
                  and len(f["prep"].program.bytecode) == 872,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "radix.ttf").read_bytes()).hexdigest()
            check("radix bytes unchanged from baseline",
                  got == "46ed9bc49c02fd0eb80d585189865b09"
                         "3eeffc9a67dbe847e7d3ec62ef31d192",
                  got[:16])

        # --- 2. Hinting: palmyrene letters, token, bands --
        pa = src("palmyrene.tsharp", PALMYRENE_SRC)
        rc, out, err = run(["--no-config", pa,
                            "--input-font", str(PALMYRENE),
                            "-o", str(tmp / "palmyrene.ttf")])
        check("hinting palmyrene letters (Noto Sans Palmyrene)",
              rc == 0 and (tmp / "palmyrene.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(PALMYRENE))
            after = TTFont(str(tmp / "palmyrene.ttf"))
            check("palmyrene cvt created, instructions added",
                  "cvt " not in before and "fpgm" not in before
                  and list(after["cvt "].values) == [70]
                  and "fpgm" not in after
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 57
                  and [instr(before, g) for g in
                       ("u10860", "u10861", "u10862", "u10874")]
                  == [0, 0, 0, 0]
                  and [instr(after, g) for g in
                       ("u10860", "u10861", "u10862", "u10874")]
                  == [169, 55, 72, 61])
            got = hashlib.sha256(
                (tmp / "palmyrene.ttf").read_bytes()).hexdigest()
            check("palmyrene bytes unchanged from baseline",
                  got == "26d30e50155ddb84f1c57341918aa6e00"
                         "6daaadb9e74aa53a71cbeefde9467df",
                  got[:16])

        # Post names resolve as written (no fix needed).
        p = src("probe.tsharp",
                'glyph("u10860") {\n' + aligns(1) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(PALMYRENE)])
        check("u10860 post name resolves",
              rc == 0, (out + err)[:160])
        p = src("probe.tsharp",
                'glyph("u10880") {\n' + aligns(1) + "\n}\n"
                'glyph("u10881") {\n' + aligns(2) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(NABATAEAN)])
        check("u10880/u10881 post names resolve",
              rc == 0, (out + err)[:160])

        # --- 3. Modify Noto Sans Nabataean final-aleph/aleph
        mod = src("modify.tsharp", NABATAEAN_SRC)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(NABATAEAN), "-o",
                            str(tmp / "modified.ttf")])
        check("modify Noto Sans Nabataean final-aleph+aleph",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(NABATAEAN))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify added instructions, kept glyphs",
                  instr(before, "u10880") == 0
                  and instr(after, "u10880") == 55
                  and instr(before, "u10881") == 0
                  and instr(after, "u10881") == 61
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 45
                  and "cvt " not in after
                  and "fpgm" not in after)
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "729e81faad7f7db50bf8305632fb3d15"
                         "3e84a51c8410bb588ed79e7f31c3a709",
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
        for t in ("radix", "radix_sort", "counting",
                  "counting_sort", "bucket", "bucket_sort",
                  "digit", "pass", "histogram"):
            diag(f"TH001 {t} decl explained",
                 f"{t} x;\n" + H,
                 f"`{t}` 型はありません。基数・バケット・度数型自体が無く")
        for t in ("radix", "bucket", "digit", "pass",
                  "histogram"):
            diag(f"TH051 var {t} explained",
                 f"prep {{ var x: {t} = 0; }}\n" + H,
                 f"`{t}` 型はありません。対象列・出力先・度数表は tape",
                 absent="もしかして")
        for fn, tail in (
                ("radix_sort", "桁ごとの並べ替えは while ループで"),
                ("counting_sort", "桁ごとの並べ替えは while ループで"),
                ("bucket_sort", "桁ごとの並べ替えは while ループで"),
                ("radix", "桁ごとの並べ替えは while ループで"),
                ("bucket", "桁ごとの並べ替えは while ループで"),
                ("digit_of", "桁は整数演算で取り出して")):
            diag(f"TH057 {fn} explained",
                 f"prep {{ var x: int = {fn}(1); }}\n" + H,
                 f"組み込み関数 `{fn}` はありません。{tail}")
        for field in ("bucket", "buckets", "counts",
                      "digit", "pass", "radix", "histogram"):
            diag(f"TH059 {field} is tape elements",
                 "tape<int, 8> a;\n"
                 f"prep {{ var x: int = a.{field}; }}\n" + H,
                 f"tape に `.{field}` フィールドはありません"
                 "（基数・",
                 absent="もしかして")
        for sel in ("Palmyrene", "Aleph", "Beth", "Gimel",
                    "FinalNun", "Shin", "Taw",
                    "LeftPointingFleuron", "Fleuron",
                    "NumberOne", "NumberTwenty"):
            diag(f"TH004 palmyrene {sel} is contours",
                 f'glyph("\U00010860") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "パルミラ文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        for sel in ("Nabataean", "FinalAleph", "Aleph",
                    "FinalBeth", "FinalHe", "FinalShin",
                    "Shin", "Taw", "CruciformNumberFour",
                    "NumberHundred"):
            diag(f"TH004 nabataean {sel} is contours",
                 f'glyph("\U00010880") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "ナバテア文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        # Imperial Aramaic / Ugaritic guidance is unchanged.
        diag("TH004 imperial aramaic Aleph unchanged",
             'glyph("\U00010840") { Aleph.AlignToGrid(); '
             + ONE + " }\n",
             "`Aleph` セレクタはありません。"
             "帝国アラム文字は文字名では選べず",
             args=outline)
        diag("TH004 ugaritic Shin unchanged",
             'glyph("\U00010380") { Shin.AlignToGrid(); '
             + ONE + " }\n",
             "`Shin` セレクタはありません。"
             "ウガリット文字は文字名では選べず",
             args=outline)
        for name, char, post in (
                ("palmyrene-aleph", "\U00010860", "u10860"),
                ("palmyrene-beth", "\U00010861", "u10861"),
                ("palmyrene-final-nun",
                 "\U0001086d", "u1086D"),
                ("palmyrene-resh", "\U00010874", "u10874"),
                ("palmyrene-left-pointing-fleuron",
                 "\U00010877", "u10877"),
                ("palmyrene-number-twenty",
                 "\U0001087f", "u1087F"),
                ("nabataean-final-aleph",
                 "\U00010880", "u10880"),
                ("nabataean-aleph", "\U00010881", "u10881"),
                ("nabataean-final-beth",
                 "\U00010882", "u10882"),
                ("nabataean-final-shin",
                 "\U0001089c", "u1089C"),
                ("nabataean-cruciform-number-four",
                 "\U000108ab", "u108AB"),
                ("nabataean-number-one-hundred",
                 "\U000108af", "u108AF"),
                ("nabataean-number-hundred",
                 "\U000108af", "u108AF")):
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
