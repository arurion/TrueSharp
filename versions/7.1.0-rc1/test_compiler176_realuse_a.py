#!/usr/bin/env python3
"""compiler176 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on examples
different from compiler130-175 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck, Langton's ant, Minsky
machine, abelian sandpile, busy beaver, Tower of Hanoi,
Josephus, KMP, Dijkstra, knapsack, BFS maze, Kruskal,
Levenshtein, Mandelbrot, 8-queens, perceptron, Huffman,
CRC-16, toy RSA, xorshift shuffle, quicksort, heapsort,
mergesort, radix sort, Floyd-Warshall, sieve, Sobel
convolution, Base64, run-length encoding, LEB128,
UTF-8, Hamming(7,4), Kahn topological sort, LIS,
max flow, Bellman-Ford, Viterbi, A* search, Manacher,
Fenwick tree, minimax, Tarjan SCC; the Z algorithm was
checked unused by grep over reports/compiler1*.md and
the real-use tests -- no hit at all -- and was adopted
here):

1. Turing-complete play: Z algorithm over the string
   "aab#aabaabaaab" (pattern "aab", separator, text;
   a=1, b=2, #=0 in a tape).  The string and the Z
   array are tapes; the Z-box left/right ends, the
   match count and the statistics are ints.  No
   recursion: a while loop copies z[i-l] clipped to
   the box when i is inside it, then extends by
   comparing s[z[i]] with s[i+z[i]].  Result:
   z [0,1,0,0,3,1,0,3,1,0,2,3,1,0], matches of the
   full pattern at 4, 7, 11 (text offsets 0, 3, 7),
   z sum 15, weighted z sum 127, max 3, final box
   [11,13], verified against a naive per-position
   longest-common-prefix computation, an overlapping
   substring search, and a statement-by-statement
   mirror of the TrueSharp source.  Outline borrowed
   from Liberation Mono Regular (UPEM 2048) glyph Z
   (1 contour; every UPEM 2048 outline font on this
   machine has been used by compiler130-175, so the
   file is reused with a glyph and role not used
   before -- glyph("Z") did not occur in earlier
   real-use tests).  Displacement is max-z - 2.
2. Easier hinting: Mayan numerals zero / one / five /
   ten in Noto Sans Mayan Numerals Regular (UPEM
   1000, 25 glyphs, no cvt/fpgm/prep/instructions at
   all initially; contours 6/1/1/2), ppem bands on
   zero, a stem token 80.funits on one
   (VerticalPair.Leftmost.Width), via Modify
   keep-append.  A cvt holding just [80] is created;
   still no fpgm/prep.  That file had not been used
   before (checked against compiler130-175 tests and
   reports; it only occurred in compiler175-a.md as
   a named unused candidate).
3. Modifying an existing font: Noto Sans Indic Siyaq
   Numbers Regular (UPEM 1000, 95 glyphs, already
   hinted with cvt/fpgm/prep) glyphs one_siyaq
   (number one, 2 contours, 135->196 bytes) and
   fifty_siyaq (number fifty, 3 contours, 56->123
   bytes), keep-append; glyph count and cvt
   unchanged.  That file had not been used before
   either (only named as a candidate in
   compiler175-a.md).

Friction found was diagnostic, not semantic.  Probing
the natural next spellings showed bare/generic
diagnostics for: zalgorithm/z_algorithm/zarray/
z_array/zbox/z_box/lcp/longest_common_prefix/
prefix_match/pattern_matching/string_matching/
zfunction/z_function declarations (bare TH001),
zalgorithm/z_algorithm/zarray/z_array/zbox/z_box/
lcp/zfunction/z_function as var types (bare TH051),
zalgorithm/z_algorithm/z_array/zarray/lcp/
longest_common_prefix/pattern_match/find_pattern/
zbox/compute_z/z_function builtins (bare TH057),
tape fields zalgorithm/z/zarray/z_array/zbox/z_box/
lcp/match/matches/pattern/window (bare TH059;
.prefix/.text/.left/.right already explain
themselves in Fenwick/Base64/Huffman contexts),
Mayan Numerals selectors and Indic Siyaq Numbers
selectors (generic TH004 raw_pt hint, Ten even
did-you-meaned to Tokens; the numeral names are
shared with other scripts, so the glyph range on
the line decides), and glyph("mayan-numeral-zero"/
"indic-siyaq-number-one") etc. (generic TH071).
Bare numeral names are not decoded in TH071.  These
tests pin the diag-catalog fixes (all in the new
_compiler176_realuse_a_hint, called from
contextual_hint); normal-input output bytes are
unchanged (hashes compared against the pre-edit
baseline).  Not a GA/freeze/completion declaration.
"""
from __future__ import annotations
import hashlib, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
LIB_MONO = Path("/usr/share/fonts/truetype/liberation/"
                "LiberationMono-Regular.ttf")
MAYAN = Path("/usr/share/fonts/truetype/noto/"
             "NotoSansMayanNumerals-Regular.ttf")
SIYAQ = Path("/usr/share/fonts/truetype/noto/"
             "NotoSansIndicSiyaqNumbers-Regular.ttf")
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}",
          flush=True)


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


ZALG = """\
tape<int, 14> s;
tape<int, 14> z;
tape<int, 6> stats;
prep {
  s[0] = 1; s[1] = 1; s[2] = 2; s[3] = 0;
  s[4] = 1; s[5] = 1; s[6] = 2; s[7] = 1;
  s[8] = 1; s[9] = 2; s[10] = 1; s[11] = 1;
  s[12] = 1; s[13] = 2;
  var n: int = 14;
  var i: int = 1;
  var l: int = 0;
  var r: int = 0;
  var k: int = 0;
  var t: int = 0;
  var matches: int = 0;
  var zsum: int = 0;
  var weighted: int = 0;
  var zmax: int = 0;
  var done: int = 0;
  z[0] = 0;
  while (i < n) {
    if (i <= r) {
      k = z[i - l];
      if (r - i + 1 < k) { k = r - i + 1; }
      z[i] = k;
    }
    done = 0;
    while (done == 0) {
      if (i + z[i] >= n) { done = 1; }
      else {
        if (s[z[i]] == s[i + z[i]]) {
          z[i] = z[i] + 1;
        } else { done = 1; }
      }
    }
    if (i + z[i] - 1 > r) { l = i; r = i + z[i] - 1; }
    i = i + 1;
  }
  while (t < n) {
    zsum = zsum + z[t];
    weighted = weighted + (t + 1) * z[t];
    if (z[t] > zmax) { zmax = z[t]; }
    if (z[t] == 3) { matches = matches + 1; }
    t = t + 1;
  }
  stats[0] = matches;
  stats[1] = zsum;
  stats[2] = weighted;
  stats[3] = zmax;
  stats[4] = l;
  stats[5] = r;
}
glyph("Z") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  compute {
    Contour[0].Extremes.Left.ShiftX(cast<px>(stats[3] - 2));
  }
}
glyph("space") {}
"""


MAYAN_SRC = f"""\
tokens {{
  val stem = 80.funits;
}}
glyph("\U0001d2e0") {{
{aligns(6)}
  when (ppem) {{
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }}
}}
glyph("\U0001d2e1") {{
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
{aligns(1, skip=((0, "Left"),))}
}}
glyph("\U0001d2e5") {{
{aligns(1)}
}}
glyph("\U0001d2ea") {{
{aligns(2)}
}}
"""

SIYAQ_SRC = f"""\
glyph("\U0001ec71") {{
{aligns(2)}
}}
glyph("\U0001ec7e") {{
{aligns(3)}
}}
"""

H_SRC = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
         ' Baseline.AlignToGrid(); }\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')
TEXT = "aab#aabaabaaab"


def main():
    for label, font in (("LiberationMono", LIB_MONO),
                        ("NotoSansMayanNumerals", MAYAN),
                        ("NotoSansIndicSiyaqNumbers", SIYAQ)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent naive LCP per position, overlapping
    # substring search, and a mirror of the TrueSharp
    # source statement by statement.
    naive = []
    for i in range(len(TEXT)):
        k = 0
        while i + k < len(TEXT) and TEXT[k] == TEXT[i + k]:
            k += 1
        naive.append(k if i else 0)
    found = []
    start = 0
    while True:
        j = TEXT.find("aab", start)
        if j < 0:
            break
        if j >= 4:
            found.append(j)
        start = j + 1

    s = [1, 1, 2, 0, 1, 1, 2, 1, 1, 2, 1, 1, 1, 2]
    n = 14
    z = [0] * 14
    l = r = 0
    i = 1
    while i < n:
        if i <= r:
            k = z[i - l]
            if r - i + 1 < k:
                k = r - i + 1
            z[i] = k
        done = 0
        while done == 0:
            if i + z[i] >= n:
                done = 1
            elif s[z[i]] == s[i + z[i]]:
                z[i] += 1
            else:
                done = 1
        if i + z[i] - 1 > r:
            l, r = i, i + z[i] - 1
        i += 1

    check("z algorithm simulation: z/matches/box",
          z == [0, 1, 0, 0, 3, 1, 0, 3, 1, 0, 2, 3, 1, 0]
          and naive == z
          and found == [4, 7, 11]
          and [i for i, v in enumerate(z) if v == 3]
          == found
          and sum(z) == 15
          and sum((i + 1) * v for i, v in enumerate(z))
          == 127
          and max(z) == 3 and (l, r) == (11, 13),
          f"z={z} found={found} box=({l},{r})")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: z algorithm ------
        z_src = src("zalg.tsharp", ZALG)
        rc, out, err = run(["--no-config", z_src,
                            "--outline-font", str(LIB_MONO),
                            "-o", str(tmp / "zalg.ttf")])
        check("z algorithm standalone (Liberation Mono Z)",
              rc == 0 and (tmp / "zalg.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "zalg.ttf"))
            check("z algorithm glyphs + instructions + prep",
                  f.getGlyphOrder() == [".notdef", "Z", "space"]
                  and instr(f, "Z") == 104
                  and len(f["prep"].program.bytecode) == 1029
                  and (tmp / "zalg.ttf").stat().st_size
                  == 2104,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "zalg.ttf").read_bytes()).hexdigest()
            check("z algorithm bytes unchanged from baseline",
                  got == "95eaf055763e462a90fb24536e05162"
                         "aedfd3c5cd39b8227851fbcba4d8a0187",
                  got[:16])

        # --- 2. Hinting: mayan numerals ----------------
        may = src("mayan.tsharp", MAYAN_SRC)
        rc, out, err = run(["--no-config", may,
                            "--input-font", str(MAYAN),
                            "-o", str(tmp / "mayan.ttf")])
        check("hinting mayan (Noto Sans Mayan Numerals)",
              rc == 0 and (tmp / "mayan.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(MAYAN))
            after = TTFont(str(tmp / "mayan.ttf"))
            check("mayan cvt created, instructions added",
                  "cvt " not in before and "fpgm" not in before
                  and "prep" not in before
                  and list(after["cvt "].values) == [80]
                  and "fpgm" not in after
                  and "prep" not in after
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 25
                  and [instr(before, g) for g in
                       ("u1D2E0", "u1D2E1", "u1D2E5",
                        "u1D2EA")]
                  == [0, 0, 0, 0]
                  and [instr(after, g) for g in
                       ("u1D2E0", "u1D2E1", "u1D2E5",
                        "u1D2EA")]
                  == [199, 76, 55, 61]
                  and (tmp / "mayan.ttf").stat().st_size
                  == 5128)
            got = hashlib.sha256(
                (tmp / "mayan.ttf").read_bytes()).hexdigest()
            check("mayan bytes unchanged from baseline",
                  got == "5a5d3b420a9b941a2b8a7eb4cecd3e"
                         "38d03b5eec212e8ef400b36b59de7528d4",
                  got[:16])

        # Post names resolve as written (no fix needed).
        p = src("probe.tsharp",
                'glyph("u1D2E0") {\n' + aligns(6) + "\n}\n"
                'glyph("u1D2E1") {\n' + aligns(1) + "\n}\n"
                'glyph("u1D2E5") {\n' + aligns(1) + "\n}\n"
                'glyph("u1D2EA") {\n' + aligns(2) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(MAYAN)])
        check("u1D2E0/u1D2E1/u1D2E5/u1D2EA post names resolve",
              rc == 0, (out + err)[:160])
        p = src("probe.tsharp",
                'glyph("one_siyaq") {\n' + aligns(2) + "\n}\n"
                'glyph("fifty_siyaq") {\n' + aligns(3)
                + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(SIYAQ)])
        check("one_siyaq/fifty_siyaq post names resolve",
              rc == 0, (out + err)[:160])

        # --- 3. Modify Noto Sans Indic Siyaq Numbers ---
        mod = src("modify.tsharp", SIYAQ_SRC)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(SIYAQ), "-o",
                            str(tmp / "modified.ttf")])
        check("modify Noto Sans Indic Siyaq Numbers one+fifty",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(SIYAQ))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify appended instructions, kept glyphs",
                  instr(before, "one_siyaq") == 135
                  and instr(after, "one_siyaq") == 196
                  and instr(before, "fifty_siyaq") == 56
                  and instr(after, "fifty_siyaq") == 123
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 95
                  and list(after["cvt "].values)
                  == list(before["cvt "].values)
                  and (tmp / "modified.ttf").stat().st_size
                  == 32700)
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "48ef55b4b28fd81556e72eb000eecd1"
                         "f1ad364861aece196837f8373d88cf10e",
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

        outline = ("--outline-font", str(LIB_MONO))
        for t in ("zalgorithm", "z_algorithm", "zarray",
                  "z_array", "zbox", "z_box", "lcp",
                  "longest_common_prefix", "prefix_match",
                  "pattern_matching", "string_matching",
                  "zfunction", "z_function"):
            diag(f"TH001 {t} decl explained",
                 f"{t} x;\n" + H_SRC,
                 f"`{t}` 型はありません。"
                 "Zアルゴリズム型自体が無く")
        for t in ("zalgorithm", "z_algorithm", "zarray",
                  "z_array", "zbox", "z_box", "lcp",
                  "zfunction", "z_function"):
            diag(f"TH051 var {t} explained",
                 f"prep {{ var x: {t} = 0; }}\n" + H_SRC,
                 f"`{t}` 型はありません。"
                 "文字列・Z配列は tape の要素の int",
                 absent="もしかして")
        for fn in ("zalgorithm", "z_algorithm", "z_array",
                   "zarray", "lcp", "longest_common_prefix",
                   "pattern_match", "find_pattern", "zbox",
                   "compute_z", "z_function"):
            diag(f"TH057 {fn} explained",
                 f"prep {{ var x: int = {fn}(1); }}\n" + H_SRC,
                 f"組み込み関数 `{fn}` はありません。"
                 "Zアルゴリズムは while ループで")
        for field in ("zalgorithm", "z", "zarray", "z_array",
                      "zbox", "z_box", "lcp", "match",
                      "matches", "pattern", "window"):
            diag(f"TH059 {field} is tape elements",
                 "tape<int, 14> z;\n"
                 f"prep {{ var x: int = z.{field}; }}\n"
                 + H_SRC,
                 f"tape に `.{field}` フィールドはありません"
                 "（Zアルゴリズム・レコード型は無く",
                 absent="もしかして")
        for sel in ("Mayan", "Numeral", "Numerals", "Zero",
                    "One", "Two", "Three", "Four", "Five",
                    "Six", "Seven", "Eight", "Nine", "Ten",
                    "Eleven", "Twelve", "Thirteen",
                    "Fourteen", "Fifteen", "Sixteen",
                    "Seventeen", "Eighteen", "Nineteen",
                    "Number", "Digit"):
            diag(f"TH004 mayan {sel} is contours",
                 f'glyph("\U0001d2e0") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "Mayan Numerals文字は数字名では選べず",
                 args=outline, absent="raw_pt(n)")
        for sel in ("Indic", "Siyaq", "Number", "Numbers",
                    "One", "Two", "Three", "Four", "Five",
                    "Six", "Seven", "Eight", "Nine", "Ten",
                    "Twenty", "Thirty", "Forty", "Fifty",
                    "Sixty", "Seventy", "Eighty", "Ninety",
                    "Hundred", "Thousand", "Lakh", "Lakhan",
                    "Karor", "Karoran", "Prefixed",
                    "Placeholder", "Fraction", "Quarter",
                    "Half", "Quarters", "Rupee", "Mark",
                    "Alternate"):
            diag(f"TH004 siyaq {sel} is contours",
                 f'glyph("\U0001ec71") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "Indic Siyaq Numbers文字は数字名では選べず",
                 args=outline, absent="raw_pt(n)")
        # Shared names still resolve by the glyph line:
        # Zero/Number/Ten are Pahawh/Mayan/Siyaq,
        # Mark/Alternate are Syloti/Siyaq, Digit/One
        # are Adlam/Mayan/Siyaq (pinned above in the
        # new contexts); the older contexts are
        # unchanged.
        diag("TH004 pahawh Zero unchanged",
             'glyph("\U00016b50") { Zero.AlignToGrid(); '
             + ONE + " }\n",
             "`Zero` セレクタはありません。"
             "Pahawh Hmong文字は文字名では選べず",
             args=outline)
        diag("TH004 pahawh Number unchanged",
             'glyph("\U00016b50") { Number.AlignToGrid(); '
             + ONE + " }\n",
             "`Number` セレクタはありません。"
             "Pahawh Hmong文字は文字名では選べず",
             args=outline)
        diag("TH004 pahawh Ten unchanged",
             'glyph("\U00016b50") { Ten.AlignToGrid(); '
             + ONE + " }\n",
             "`Ten` セレクタはありません。"
             "Pahawh Hmong文字は文字名では選べず",
             args=outline)
        diag("TH004 syloti Mark unchanged",
             'glyph("\ua800") { Mark.AlignToGrid(); '
             + ONE + " }\n",
             "`Mark` セレクタはありません。"
             "Syloti Nagri文字は文字名では選べず",
             args=outline)
        diag("TH004 syloti Alternate unchanged",
             'glyph("\ua800") { Alternate.AlignToGrid(); '
             + ONE + " }\n",
             "`Alternate` セレクタはありません。"
             "Syloti Nagri文字は文字名では選べず",
             args=outline)
        diag("TH004 adlam Digit unchanged",
             'glyph("\U0001e900") { Digit.AlignToGrid(); '
             + ONE + " }\n",
             "`Digit` セレクタはありません。"
             "Adlam文字は文字名では選べず",
             args=outline)
        for name, char, post in (
                ("mayan-numeral-zero",
                 "\U0001d2e0", "u1D2E0"),
                ("mayan-numeral-one",
                 "\U0001d2e1", "u1D2E1"),
                ("mayan-numeral-five",
                 "\U0001d2e5", "u1D2E5"),
                ("mayan-numeral-ten",
                 "\U0001d2ea", "u1D2EA"),
                ("mayan-numeral-nineteen",
                 "\U0001d2f3", "u1D2F3"),
                ("indic-siyaq-number-one",
                 "\U0001ec71", "one_siyaq"),
                ("indic-siyaq-number-fifty",
                 "\U0001ec7e", "fifty_siyaq"),
                ("indic-siyaq-number-ninety",
                 "\U0001ec82", "ninety_siyaq"),
                ("indic-siyaq-number-one-hundred",
                 "\U0001ec83", "one_hundred_siyaq"),
                ("indic-siyaq-number-lakh",
                 "\U0001ec9e", "lakh_siyaq"),
                ("indic-siyaq-lakh-mark",
                 "\U0001eca0", "lakh_mark_siyaq"),
                ("indic-siyaq-number-karor",
                 "\U0001eca1", "karor_siyaq"),
                ("indic-siyaq-number-prefixed-one",
                 "\U0001eca3", "prefixed_one_siyaq"),
                ("indic-siyaq-placeholder",
                 "\U0001ecac", "placeholder_siyaq"),
                ("indic-siyaq-fraction-one-half",
                 "\U0001ecae", "onehalf_siyaq"),
                ("indic-siyaq-alternate-lakh-mark",
                 "\U0001ecb4", "lakh_mark.alt_siyaq")):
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
