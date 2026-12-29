#!/usr/bin/env python3
"""compiler173 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on examples
different from compiler130-172 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck, Langton's ant, Minsky
machine, abelian sandpile, busy beaver, Tower of Hanoi,
Josephus, KMP, Dijkstra, knapsack, BFS maze, Kruskal,
Levenshtein, Mandelbrot, 8-queens, perceptron, Huffman,
CRC-16, toy RSA, xorshift shuffle, quicksort, heapsort,
mergesort, radix sort, Floyd-Warshall, sieve, Sobel
convolution, Base64, run-length encoding, LEB128,
UTF-8, Hamming(7,4), Kahn topological sort, LIS,
max flow, Bellman-Ford, Viterbi, A* search, Manacher;
minimax, Fenwick and Tarjan were all checked unused as
executed examples by grep over reports/tests -- they
only occurred in compiler172 as names of unused
candidates -- and Fenwick was adopted):

1. Turing-complete play: Fenwick tree (binary indexed
   tree) over a = [3,1,4,1,5,9,2,6,5,3,5,8] in
   tape<int, 12>, BIT array in tape<int, 13> with
   1-based indices advanced/retreated by lowbit
   j & (0 - j) inline (fn definitions live in fpgm
   only, so no lowbit helper).  Built by point
   updates, then add(3, +7) and add(10, -2);
   bit = [0,3,4,11,16,5,14,2,38,5,6,5,19],
   prefix sums [0,3,4,15,16,21,30,32,38,43,44,49,57],
   total 57, range sum 4..9 = 28, kth (25) = 6 and
   kth (50) = 12 by binary lifting, weighted
   checksum 1051, verified against an independent
   Python Fenwick and brute-force prefix sums
   (while loops, no recursion).  Outline borrowed
   from Liberation Mono Regular (UPEM 2048) glyph T
   (1 contour; every UPEM 2048 outline font on this
   machine has been used by compiler130-172, so the
   file is reused with a glyph and role not used
   before).
2. Easier hinting: Miao letters PA/BA/YI PA/MA in
   Noto Sans Miao Regular (UPEM 1000, 365 glyphs, no
   cvt/fpgm/prep/instructions at all initially;
   contours 1/2/1/1), ppem bands on PA, a stem token
   70.funits on BA (VerticalPair.Leftmost.Width),
   via Modify keep-append.  A cvt holding just [70]
   is created; still no fpgm/prep.  That file had
   not been used before (checked against
   compiler130-172 tests and reports; the word miao
   only occurred as a CLI flag name in compiler160).
3. Modifying an existing font: Noto Sans Hanifi
   Rohingya Regular (UPEM 1000, 179 glyphs, already
   hinted with cvt/fpgm/prep) glyphs ma-rohg (MA,
   3 contours, 95->162 bytes) and zero-rohg (digit
   zero, 2 contours, 49->110 bytes), keep-append;
   glyph count and cvt unchanged.  That file had
   not been used before (the words hanifi/rohingya
   only occurred as a CLI flag name in compiler161).

Friction found was diagnostic, not semantic.  Probing
the natural next spellings showed bare/generic
diagnostics for: fenwick/binary_indexed_tree/
prefix_sum/lowbit/range_sum/point_update/find_kth/
index_tree declarations (bare TH001; bit/tree already
explain themselves), fenwick/prefix_sum/lowbit/
range_sum as var types (bare TH051; bit/tree already
explain themselves), fenwick/prefix_sum/range_sum/
point_update/lowbit/find_kth/add/update/query
builtins (bare TH057; sum already explains itself),
tape fields fenwick/bit/prefix_sum/prefix/lowbit/
range_sum/total/find_kth/kth (bare TH059; find_kth
did-you-meaned to Width; .length is real and .size
already explains itself), Miao letter selectors and
Hanifi Rohingya letter selectors (generic TH004
raw_pt hint; Tone did-you-meaned to Tokens; the
letter names are shared with other scripts, so the
glyph range on the line decides), and
glyph("miao-letter-pa"/"hanifi-rohingya-letter-ma")
etc. (generic TH071).  Bare letter names are not
decoded in TH071.  These tests pin the diag-catalog
fixes; normal-input output bytes are unchanged
(hashes compared against the pre-edit baseline).
Not a GA/freeze/completion declaration.
"""
from __future__ import annotations
import hashlib, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
LIB_MONO = Path("/usr/share/fonts/truetype/liberation/"
                "LiberationMono-Regular.ttf")
MIAO = Path("/usr/share/fonts/truetype/noto/"
            "NotoSansMiao-Regular.ttf")
ROHG = Path("/usr/share/fonts/truetype/noto/"
            "NotoSansHanifiRohingya-Regular.ttf")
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


FENWICK = """\
tape<int, 12> a;
tape<int, 13> bit;
tape<int, 13> pref;
tape<int, 6> stats;
prep {
  a[0] = 3; a[1] = 1; a[2] = 4; a[3] = 1;
  a[4] = 5; a[5] = 9; a[6] = 2; a[7] = 6;
  a[8] = 5; a[9] = 3; a[10] = 5; a[11] = 8;
  var i: int = 1;
  while (i <= 12) {
    var j: int = i;
    while (j <= 12) {
      bit[j] = bit[j] + a[i - 1];
      j = j + (j & (0 - j));
    }
    i = i + 1;
  }
  var j2: int = 3;
  while (j2 <= 12) {
    bit[j2] = bit[j2] + 7; j2 = j2 + (j2 & (0 - j2));
  }
  a[2] = a[2] + 7;
  var j3: int = 10;
  while (j3 <= 12) {
    bit[j3] = bit[j3] - 2; j3 = j3 + (j3 & (0 - j3));
  }
  a[9] = a[9] - 2;
  var q: int = 0;
  while (q <= 12) {
    var s: int = 0;
    var j4: int = q;
    while (j4 > 0) {
      s = s + bit[j4]; j4 = j4 - (j4 & (0 - j4));
    }
    pref[q] = s;
    q = q + 1;
  }
  var idx: int = 0;
  var kk: int = 25;
  var step: int = 16;
  while (step > 0) {
    var nxt: int = idx + step;
    if (nxt <= 12) {
      if (bit[nxt] < kk) { kk = kk - bit[nxt]; idx = nxt; }
    }
    step = step / 2;
  }
  var idx2: int = 0;
  var kk2: int = 50;
  step = 16;
  while (step > 0) {
    var nxt2: int = idx2 + step;
    if (nxt2 <= 12) {
      if (bit[nxt2] < kk2) { kk2 = kk2 - bit[nxt2]; idx2 = nxt2; }
    }
    step = step / 2;
  }
  var checksum: int = 0;
  var t: int = 0;
  while (t <= 12) {
    checksum = checksum + (t + 1) * bit[t];
    t = t + 1;
  }
  stats[0] = pref[12];
  stats[1] = pref[9] - pref[3];
  stats[2] = idx + 1;
  stats[3] = idx2 + 1;
  stats[4] = checksum;
  stats[5] = bit[8];
}
glyph("T") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  compute {
    Contour[0].Extremes.Left.ShiftX(cast<px>(stats[0] - 57));
  }
}
glyph("space") {}
"""

MIAO_SRC = f"""\
tokens {{
  val stem = 70.funits;
}}
glyph("\U00016f00") {{
{aligns(1)}
  when (ppem) {{
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }}
}}
glyph("\U00016f01") {{
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
{aligns(2, skip=((0, "Left"),))}
}}
glyph("\U00016f02") {{
{aligns(1)}
}}
glyph("\U00016f04") {{
{aligns(1)}
}}
"""

ROHG_SRC = f"""\
glyph("\U00010d14") {{
{aligns(3)}
}}
glyph("\U00010d30") {{
{aligns(2)}
}}
"""

H_SRC = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
         ' Baseline.AlignToGrid(); }\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')
A0 = [3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5, 8]


def main():
    for label, font in (("LiberationMono", LIB_MONO),
                        ("NotoSansMiao", MIAO),
                        ("NotoSansHanifiRohingya", ROHG)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent Fenwick cross-check, plus brute-force
    # prefix sums / kth as a second check.
    a = list(A0)
    n = len(a)
    bit = [0] * (n + 1)

    def add(i, d):
        while i <= n:
            bit[i] += d
            i += i & -i

    def pref(i):
        s = 0
        while i > 0:
            s += bit[i]
            i -= i & -i
        return s

    for i, v in enumerate(a, 1):
        add(i, v)
    add(3, 7)
    a[2] += 7
    add(10, -2)
    a[9] -= 2

    def kth(k):
        idx, step = 0, 16
        while step:
            nxt = idx + step
            if nxt <= n and bit[nxt] < k:
                k -= bit[nxt]
                idx = nxt
            step //= 2
        return idx + 1

    def kth_brute(k):
        return next(i + 1 for i in range(n)
                    if sum(a[:i + 1]) >= k)

    check("fenwick simulation: bit, prefixes, kth vs brute",
          a == [3, 1, 11, 1, 5, 9, 2, 6, 5, 1, 5, 8]
          and bit == [0, 3, 4, 11, 16, 5, 14, 2, 38,
                      5, 6, 5, 19]
          and [pref(i) for i in range(n + 1)]
          == [sum(a[:i]) for i in range(n + 1)]
          == [0, 3, 4, 15, 16, 21, 30, 32, 38, 43,
              44, 49, 57]
          and pref(12) == 57
          and pref(9) - pref(3) == sum(a[3:9]) == 28
          and kth(25) == kth_brute(25) == 6
          and kth(50) == kth_brute(50) == 12
          and sum((i + 1) * bit[i] for i in range(n + 1))
          == 1051 and bit[8] == 38,
          f"bit={bit}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: Fenwick ----------
        fen_src = src("fenwick.tsharp", FENWICK)
        rc, out, err = run(["--no-config", fen_src,
                            "--outline-font", str(LIB_MONO),
                            "-o", str(tmp / "fenwick.ttf")])
        check("fenwick standalone (Liberation Mono T)",
              rc == 0 and (tmp / "fenwick.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "fenwick.ttf"))
            check("fenwick glyphs + instructions + prep",
                  f.getGlyphOrder() == [".notdef", "T", "space"]
                  and instr(f, "T") == 104
                  and len(f["prep"].program.bytecode) == 1279
                  and (tmp / "fenwick.ttf").stat().st_size
                  == 9884,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "fenwick.ttf").read_bytes()).hexdigest()
            check("fenwick bytes unchanged from baseline",
                  got == "8dded7c199c74a54fad7c861671b7a5"
                         "bf46384743cfca00a1cea7e76c6cbc01b",
                  got[:16])

        # --- 2. Hinting: miao letters ------------------
        mia = src("miao.tsharp", MIAO_SRC)
        rc, out, err = run(["--no-config", mia,
                            "--input-font", str(MIAO),
                            "-o", str(tmp / "miao.ttf")])
        check("hinting miao (Noto Sans Miao)",
              rc == 0 and (tmp / "miao.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(MIAO))
            after = TTFont(str(tmp / "miao.ttf"))
            check("miao cvt created, instructions added",
                  "cvt " not in before and "fpgm" not in before
                  and "prep" not in before
                  and list(after["cvt "].values) == [70]
                  and "fpgm" not in after
                  and "prep" not in after
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 365
                  and [instr(before, g) for g in
                       ("u16F00", "u16F01", "u16F02",
                        "u16F04")]
                  == [0, 0, 0, 0]
                  and [instr(after, g) for g in
                       ("u16F00", "u16F01", "u16F02",
                        "u16F04")]
                  == [169, 78, 55, 55]
                  and (tmp / "miao.ttf").stat().st_size
                  == 36652)
            got = hashlib.sha256(
                (tmp / "miao.ttf").read_bytes()).hexdigest()
            check("miao bytes unchanged from baseline",
                  got == "0215de3af76c5229099afffac05232d"
                         "d4aeb977f5c32f6ea93ee3ff940fc1f50",
                  got[:16])

        # Post names resolve as written (no fix needed).
        p = src("probe.tsharp",
                'glyph("u16F00") {\n' + aligns(1) + "\n}\n"
                'glyph("u16F01") {\n' + aligns(2) + "\n}\n"
                'glyph("u16F02") {\n' + aligns(1) + "\n}\n"
                'glyph("u16F04") {\n' + aligns(1) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(MIAO)])
        check("u16F00/u16F01/u16F02/u16F04 resolve",
              rc == 0, (out + err)[:160])
        p = src("probe.tsharp",
                'glyph("ma-rohg") {\n' + aligns(3) + "\n}\n"
                'glyph("zero-rohg") {\n' + aligns(2) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(ROHG)])
        check("ma-rohg/zero-rohg post names resolve",
              rc == 0, (out + err)[:160])

        # --- 3. Modify Noto Sans Hanifi Rohingya -------
        mod = src("modify.tsharp", ROHG_SRC)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(ROHG), "-o",
                            str(tmp / "modified.ttf")])
        check("modify Noto Sans Hanifi Rohingya MA+zero",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(ROHG))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify appended instructions, kept glyphs",
                  instr(before, "ma-rohg") == 95
                  and instr(after, "ma-rohg") == 162
                  and instr(before, "zero-rohg") == 49
                  and instr(after, "zero-rohg") == 110
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 179
                  and list(after["cvt "].values)
                  == list(before["cvt "].values)
                  and (tmp / "modified.ttf").stat().st_size
                  == 27236)
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "969a5ef47fe958ab01ab63cd1ffdb8b"
                         "4dc818d25e8bb5960ef580930d0ba12e5",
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
        for t in ("fenwick", "binary_indexed_tree",
                  "prefix_sum", "lowbit", "range_sum",
                  "point_update", "find_kth", "index_tree"):
            diag(f"TH001 {t} decl explained",
                 f"{t} x;\n" + H_SRC,
                 f"`{t}` 型はありません。"
                 "Fenwick木（binary indexed tree）")
        for t in ("fenwick", "prefix_sum", "lowbit",
                  "range_sum"):
            diag(f"TH051 var {t} explained",
                 f"prep {{ var x: {t} = 0; }}\n" + H_SRC,
                 f"`{t}` 型はありません。"
                 "元の配列・bit配列・累積和",
                 absent="もしかして")
        for fn in ("fenwick", "prefix_sum", "range_sum",
                   "point_update", "lowbit", "find_kth",
                   "add", "update", "query"):
            diag(f"TH057 {fn} explained",
                 f"prep {{ var x: int = {fn}(1); }}\n" + H_SRC,
                 f"組み込み関数 `{fn}` はありません。"
                 "Fenwick木は while")
        for field in ("fenwick", "bit", "prefix_sum",
                      "prefix", "lowbit", "range_sum",
                      "total", "find_kth", "kth"):
            diag(f"TH059 {field} is tape elements",
                 "tape<int, 13> bit;\n"
                 f"prep {{ var x: int = bit.{field}; }}\n"
                 + H_SRC,
                 f"tape に `.{field}` フィールドはありません"
                 "（Fenwick木・",
                 absent="もしかして")
        for sel in ("Miao", "Letter", "Sign", "Vowel",
                    "Tone", "Archaic", "Reformed",
                    "Aspiration", "Nasalization", "Pa",
                    "Ba", "Yi", "Pla", "Ma", "Mha", "Fa",
                    "Va", "Ta", "Da", "Tta", "Na", "La",
                    "Ka", "Ga", "Qa", "Nga", "Ha", "Xa",
                    "Sha", "Tsa", "Sa", "Wa", "Ah", "A",
                    "Aa", "O", "E", "I", "U"):
            diag(f"TH004 miao {sel} is contours",
                 f'glyph("\U00016f00") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "Miao文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        for sel in ("Hanifi", "Rohingya", "Letter", "A",
                    "Ba", "Pa", "Ta", "Tta", "Ja", "Ca",
                    "Ha", "Kha", "Fa", "Da", "Dda", "Ra",
                    "Rra", "Za", "Sa", "Sha", "Ka", "Ga",
                    "La", "Ma", "Na", "Wa", "Kinna", "Ya",
                    "Nga", "Nya", "Va", "Vowel", "I", "U",
                    "E", "O", "Mark", "Sakin", "Khonna",
                    "Harbahay", "Tahala", "Tana", "Tassi",
                    "Digit", "Zero", "One", "Nine"):
            diag(f"TH004 rohg {sel} is contours",
                 f'glyph("\U00010d14") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "Hanifi Rohingya文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        # Shared names still resolve by the glyph line:
        # Pa/Ba/Ma/Ta are both Miao and Hanifi Rohingya
        # (pinned above in both contexts); Lepcha Aa,
        # Cherokee A, Osage Capital and Warang/Chakma
        # Ngaa unchanged.
        diag("TH004 lepcha Aa unchanged",
             'glyph("\u1c23") { Aa.AlignToGrid(); '
             + ONE + " }\n",
             "`Aa` セレクタはありません。"
             "Lepcha文字は文字名では選べず",
             args=outline)
        diag("TH004 cherokee A unchanged",
             'glyph("\u13a0") { A.AlignToGrid(); '
             + ONE + " }\n",
             "`A` セレクタはありません。"
             "チェロキー文字は音節名では選べず",
             args=outline)
        diag("TH004 osage Capital unchanged",
             'glyph("\U000104b0") { Capital.AlignToGrid(); '
             + ONE + " }\n",
             "`Capital` セレクタはありません。"
             "Osage文字は文字名では選べず",
             args=outline)
        diag("TH004 warang Ngaa unchanged",
             'glyph("\U000118a0") { Ngaa.AlignToGrid(); '
             + ONE + " }\n",
             "`Ngaa` セレクタはありません。"
             "Warang Citi文字は文字名では選べず",
             args=outline)
        diag("TH004 chakma Ngaa unchanged",
             'glyph("\U00011103") { Ngaa.AlignToGrid(); '
             + ONE + " }\n",
             "`Ngaa` セレクタはありません。"
             "Chakma文字は文字名では選べず",
             args=outline)
        for name, char, post in (
                ("miao-letter-pa",
                 "\U00016f00", "u16F00"),
                ("miao-letter-ba",
                 "\U00016f01", "u16F01"),
                ("miao-letter-yi-pa",
                 "\U00016f02", "u16F02"),
                ("miao-letter-ma",
                 "\U00016f04", "u16F04"),
                ("miao-sign-aspiration",
                 "\U00016f51", "u16F51"),
                ("miao-vowel-sign-a",
                 "\U00016f54", "u16F54"),
                ("miao-tone-right",
                 "\U00016f8f", "u16F8F"),
                ("miao-letter-reformed-tone-8",
                 "\U00016f9f", "u16F9F"),
                ("hanifi-rohingya-letter-a",
                 "\U00010d00", "a-rohg"),
                ("hanifi-rohingya-letter-ma",
                 "\U00010d14", "ma-rohg"),
                ("hanifi-rohingya-vowel-a",
                 "\U00010d1d", "avowel-rohg"),
                ("hanifi-rohingya-mark-sakin",
                 "\U00010d22", "sakin-rohg"),
                ("hanifi-rohingya-digit-zero",
                 "\U00010d30", "zero-rohg"),
                ("hanifi-rohingya-digit-nine",
                 "\U00010d39", "nine-rohg")):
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
