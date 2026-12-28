#!/usr/bin/env python3
"""compiler167 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on examples
different from compiler130-166 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck, Langton's ant, Minsky
machine, abelian sandpile, busy beaver, Tower of Hanoi,
Josephus, KMP, Dijkstra, knapsack, BFS maze, Kruskal,
Levenshtein, Mandelbrot, 8-queens, perceptron, Huffman,
CRC-16, toy RSA, xorshift shuffle, quicksort, heapsort,
mergesort, radix sort, Floyd-Warshall, sieve, Sobel
convolution, Base64, run-length encoding, LEB128,
UTF-8, Hamming(7,4), Kahn topological sort):

1. Turing-complete play: longest increasing subsequence
   by O(n^2) DP over [0, 8, 4, 12, 2, 10, 6, 14, 1, 9,
   5, 13, 3, 11, 7, 15] in tape<int, 16> (input, dp
   table, predecessors), reconstruction by following
   predecessors into tape<int, 6>: length 6, subsequence
   [0, 4, 6, 9, 13, 15], weighted checksum 217,
   120 comparisons, 36 updates, dp sum 52, verified
   against an independent Python DP simulation and the
   patience-sorting length (while loops, no recursion).
   Outline borrowed from Liberation Mono Regular
   (UPEM 2048) glyph $ (3 contours; every UPEM 2048
   outline font on this machine has been used by
   compiler130-166, so the file is reused with a glyph
   and role not used before -- it previously only
   supplied brackets for hinting in compiler141, @ for
   LEB128 in compiler163, # for UTF-8 in compiler164,
   ? for Hamming in compiler165 and ! for topological
   sort in compiler166).
2. Easier hinting: Tagbanwa letters a/ba/u/ka in Noto
   Sans Tagbanwa Regular (UPEM 1000, 29 glyphs, no
   cvt/fpgm/prep/instructions at all initially;
   contours 1/2/1/1), ppem bands on a, a stem token
   70.funits on ba (VerticalPair.Leftmost.Width), via
   Modify keep-append.  A cvt holding just [70] is
   created; still no fpgm/prep.  That file had not
   been used before (checked against compiler130-166
   tests and reports).  Letter i (2 contours) gave
   TH002 UnresolvedDoF on Contour[1].Extremes.Bottom,
   so the stem target is ba, as with Tagalog i in
   compiler166.
3. Modifying an existing font: Noto Sans Tai Viet
   Regular (UPEM 1000, 83 glyphs, already hinted with
   cvt/fpgm/prep) glyphs uniAA80 (letter low ko,
   1 contour, 36->91 bytes) and uniAA81 (letter high
   ko, 2 contours, 39->100 bytes), keep-append; glyph
   count and cvt unchanged.  That file had not been
   used before.

Friction found was diagnostic, not semantic.  Probing the
natural next spellings showed bare/generic diagnostics
for: lis/subsequence/increasing/patience/tails/
predecessor/dp/dynamic_programming/longest declarations
(bare TH001; sequence already explained itself in the
run-length context), lis/subsequence/patience/tails/
predecessor as var types (bare TH051), lis/
longest_increasing_subsequence/lis_length/
patience_sort/subsequence_length/
increasing_subsequence builtins (bare TH057), tape
fields lis/subsequence/tails/predecessor/pred/dp/best
(bare TH059; .length is a real tape member), Tagbanwa/
Ka/Ga/Nga/Ta/Da/Na/Pa/Ba/Ma/Ya/La/Wa/Sa/VowelSign and
TaiViet/Tai/Viet/Ko/Kho/Khho/Go/Ngo/Co/Cho/So/Nyo/Do/
To/Tho/No/Bo/Po/Pho/Fo/Mo/Yo/Ro/Lo/Vo/Ho/Tone/MaiEk
selectors (generic TH004, Tone even did-you-meaned to
Tokens; the letter names are shared with other scripts
or plain English, so the glyph range on the line
decides), and glyph("tagbanwa-a"/"tagbanwa-ka"/
"tai-viet-low-ko"/"tai-viet-high-ko") (generic
TH071).  Bare letter names are not decoded in TH071.
These tests pin the diag-catalog fixes; normal-input
output bytes are unchanged (hashes compared against the
pre-edit baseline).  Not a GA/freeze/completion
declaration.
"""
from __future__ import annotations
import bisect, hashlib, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
LIB_MONO = Path("/usr/share/fonts/truetype/liberation/"
                "LiberationMono-Regular.ttf")
IPA_P = Path("/usr/share/fonts/opentype/ipafont-gothic/ipagp.ttf")
TAGBANWA = Path("/usr/share/fonts/truetype/noto/"
                "NotoSansTagbanwa-Regular.ttf")
TAI_VIET = Path("/usr/share/fonts/truetype/noto/"
                "NotoSansTaiViet-Regular.ttf")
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


SEQ = [0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15]
INIT = " ".join(f"a[{i}] = {v};" for i, v in enumerate(SEQ))
LIS = f"""\
tape<int, 16> a;
tape<int, 16> dp;
tape<int, 16> pred;
tape<int, 6> sub;
tape<int, 5> stats;
prep {{
  {INIT}
  var i: int = 0; var comparisons: int = 0; var updates: int = 0;
  while (i < 16) {{
    dp[i] = 1; pred[i] = 0 - 1;
    var j: int = 0;
    while (j < i) {{
      comparisons = comparisons + 1;
      if (a[j] < a[i]) {{
        if (dp[j] + 1 > dp[i]) {{
          dp[i] = dp[j] + 1; pred[i] = j;
          updates = updates + 1;
        }}
      }}
      j = j + 1;
    }}
    i = i + 1;
  }}
  var best: int = 0; var k: int = 1;
  while (k < 16) {{
    if (dp[k] > dp[best]) {{ best = k; }}
    k = k + 1;
  }}
  var len: int = dp[best]; var cur: int = best; var pos: int = len - 1;
  while (cur >= 0) {{
    sub[pos] = a[cur]; pos = pos - 1; cur = pred[cur];
  }}
  var checksum: int = 0; var t: int = 0;
  while (t < len) {{
    checksum = checksum + sub[t] * (t + 1); t = t + 1;
  }}
  var dpsum: int = 0; var s: int = 0;
  while (s < 16) {{ dpsum = dpsum + dp[s]; s = s + 1; }}
  stats[0] = len; stats[1] = checksum; stats[2] = comparisons;
  stats[3] = updates; stats[4] = dpsum;
}}
glyph("$") {{
""" + aligns(3) + """
  compute {
    Contour[0].Extremes.Left.ShiftX(cast<px>(stats[1] % 4));
  }
}
glyph("space") {}
"""

TAGBANWA_SRC = f"""\
tokens {{
  val stem = 70.funits;
}}
glyph("\u1760") {{
{aligns(1)}
  when (ppem) {{
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }}
}}
glyph("\u176a") {{
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
{aligns(2, skip=((0, "Left"),))}
}}
glyph("\u1762") {{
{aligns(1)}
}}
glyph("\u1763") {{
{aligns(1)}
}}
"""

TAI_VIET_SRC = f"""\
glyph("\uaa80") {{
{aligns(1)}
}}
glyph("\uaa81") {{
{aligns(2)}
}}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')


def main():
    for label, font in (("LiberationMono", LIB_MONO),
                        ("NotoSansTagbanwa", TAGBANWA),
                        ("NotoSansTaiViet", TAI_VIET)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent LIS cross-check (DP + patience length).
    dp = [1] * 16
    pred = [-1] * 16
    comparisons = updates = 0
    for i in range(16):
        for j in range(i):
            comparisons += 1
            if SEQ[j] < SEQ[i] and dp[j] + 1 > dp[i]:
                dp[i] = dp[j] + 1
                pred[i] = j
                updates += 1
    best = max(range(16), key=lambda i: dp[i])
    sub, cur = [], best
    while cur != -1:
        sub.append(SEQ[cur])
        cur = pred[cur]
    sub = sub[::-1]
    tails = []
    for x in SEQ:
        i = bisect.bisect_left(tails, x)
        if i == len(tails):
            tails.append(x)
        else:
            tails[i] = x
    it = iter(SEQ)
    check("lis simulation: dp, subsequence, counts",
          dp == [1, 2, 2, 3, 2, 3, 3, 4,
                 2, 4, 3, 5, 3, 5, 4, 6]
          and sub == [0, 4, 6, 9, 13, 15]
          and len(sub) == len(tails) == 6
          and all(x < y for x, y in zip(sub, sub[1:]))
          and all(any(v == x for v in it) for x in sub)
          and comparisons == 120 and updates == 36
          and sum(dp) == 52
          and sum(v * (i + 1)
                  for i, v in enumerate(sub)) == 217,
          f"{dp} {sub}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: LIS DP -------------
        lis_src = src("lis.tsharp", LIS)
        rc, out, err = run(["--no-config", lis_src,
                            "--outline-font", str(LIB_MONO),
                            "-o", str(tmp / "lis.ttf")])
        check("lis standalone (Liberation Mono $)",
              rc == 0 and (tmp / "lis.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "lis.ttf"))
            check("lis glyphs + instructions + prep",
                  f.getGlyphOrder() == [".notdef", "$", "space"]
                  and instr(f, "$") == 122
                  and len(f["prep"].program.bytecode) == 1174
                  and (tmp / "lis.ttf").stat().st_size
                  == 5404,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "lis.ttf").read_bytes()).hexdigest()
            check("lis bytes unchanged from baseline",
                  got == "2aa4e115fd8960e7033d1471c4f90c54"
                         "f532e61cefe64768b75ca9610314aafd",
                  got[:16])

        # --- 2. Hinting: tagbanwa letters ----------------
        tag = src("tagbanwa.tsharp", TAGBANWA_SRC)
        rc, out, err = run(["--no-config", tag,
                            "--input-font", str(TAGBANWA),
                            "-o", str(tmp / "tagbanwa.ttf")])
        check("hinting tagbanwa (Noto Sans Tagbanwa)",
              rc == 0 and (tmp / "tagbanwa.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(TAGBANWA))
            after = TTFont(str(tmp / "tagbanwa.ttf"))
            check("tagbanwa cvt created, instructions added",
                  "cvt " not in before and "fpgm" not in before
                  and "prep" not in before
                  and list(after["cvt "].values) == [70]
                  and "fpgm" not in after
                  and "prep" not in after
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 29
                  and [instr(before, g) for g in
                       ("uni1760", "uni176A", "uni1762",
                        "uni1763")]
                  == [0, 0, 0, 0]
                  and [instr(after, g) for g in
                       ("uni1760", "uni176A", "uni1762",
                        "uni1763")]
                  == [169, 82, 55, 55]
                  and (tmp / "tagbanwa.ttf").stat().st_size
                  == 6600)
            got = hashlib.sha256(
                (tmp / "tagbanwa.ttf").read_bytes()).hexdigest()
            check("tagbanwa bytes unchanged from baseline",
                  got == "8ddafd009168b15da0f9f3aceeea9ff8"
                         "da2e5a31238fe6040b996ca4bc24709b",
                  got[:16])

        # Post names resolve as written (no fix needed).
        p = src("probe.tsharp",
                'glyph("uni1760") {\n' + aligns(1) + "\n}\n"
                'glyph("uni176A") {\n' + aligns(2) + "\n}\n"
                'glyph("uni1762") {\n' + aligns(1) + "\n}\n"
                'glyph("uni1763") {\n' + aligns(1) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(TAGBANWA)])
        check("uni1760/uni176A/uni1762/uni1763 resolve",
              rc == 0, (out + err)[:160])
        p = src("probe.tsharp",
                'glyph("uniAA80") {\n' + aligns(1) + "\n}\n"
                'glyph("uniAA81") {\n' + aligns(2) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(TAI_VIET)])
        check("uniAA80/uniAA81 post names resolve",
              rc == 0, (out + err)[:160])

        # --- 3. Modify Noto Sans Tai Viet low/high ko ----
        mod = src("modify.tsharp", TAI_VIET_SRC)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(TAI_VIET), "-o",
                            str(tmp / "modified.ttf")])
        check("modify Noto Sans Tai Viet low+high ko",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(TAI_VIET))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify appended instructions, kept glyphs",
                  instr(before, "uniAA80") == 36
                  and instr(after, "uniAA80") == 91
                  and instr(before, "uniAA81") == 39
                  and instr(after, "uniAA81") == 100
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 83
                  and list(after["cvt "].values)
                  == list(before["cvt "].values)
                  and (tmp / "modified.ttf").stat().st_size
                  == 31012)
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "f6307fb3d79655cfd9d7c49b51afff13"
                         "ad91ce23f88f2cf6f4026c73b4169dca",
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
        for t in ("lis", "subsequence", "increasing",
                  "patience", "tails", "predecessor",
                  "dp", "dynamic_programming", "longest"):
            diag(f"TH001 {t} decl explained",
                 f"{t} x;\n" + H,
                 f"`{t}` 型はありません。"
                 "部分列・動的計画法型自体が無く")
        for t in ("lis", "subsequence", "patience",
                  "tails", "predecessor"):
            diag(f"TH051 var {t} explained",
                 f"prep {{ var x: {t} = 0; }}\n" + H,
                 f"`{t}` 型はありません。"
                 "入力列・dp表・前任者・部分列は",
                 absent="もしかして")
        for fn in ("lis",
                   "longest_increasing_subsequence",
                   "lis_length", "patience_sort",
                   "subsequence_length",
                   "increasing_subsequence"):
            diag(f"TH057 {fn} explained",
                 f"prep {{ var x: int = {fn}(1); }}\n" + H,
                 f"組み込み関数 `{fn}` はありません。"
                 "最長増加部分列は while")
        for field in ("lis", "subsequence", "tails",
                      "predecessor", "pred", "dp",
                      "best"):
            diag(f"TH059 {field} is tape elements",
                 "tape<int, 16> data;\n"
                 f"prep {{ var x: int = data.{field}; }}\n" + H,
                 f"tape に `.{field}` フィールドはありません"
                 "（部分列・動的計画法・",
                 absent="もしかして")
        for sel in ("Tagbanwa", "Ka", "Ga", "Nga",
                    "Ta", "Da", "Na", "Pa", "Ba", "Ma",
                    "Ya", "La", "Wa", "Sa", "VowelSign"):
            diag(f"TH004 tagbanwa {sel} is contours",
                 f'glyph("\u1760") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "Tagbanwa文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        for sel in ("TaiViet", "Tai", "Viet", "Ko",
                    "Kho", "Khho", "Go", "Ngo", "Co",
                    "Cho", "So", "Nyo", "Do", "To",
                    "Tho", "No", "Bo", "Po", "Pho",
                    "Fo", "Mo", "Yo", "Ro", "Lo",
                    "Vo", "Ho", "Tone", "MaiEk"):
            diag(f"TH004 tai viet {sel} is contours",
                 f'glyph("\uaa80") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "Tai Viet文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        # Shared names still resolve by the glyph line:
        # Tagalog Ka, Tai Le Ka and Osmanya Ba unchanged.
        diag("TH004 tagalog Ka unchanged",
             'glyph("\u1700") { Ka.AlignToGrid(); '
             + ONE + " }\n",
             "`Ka` セレクタはありません。"
             "Tagalog文字は文字名では選べず",
             args=outline)
        diag("TH004 tai le Ka unchanged",
             'glyph("\u1950") { Ka.AlignToGrid(); '
             + ONE + " }\n",
             "`Ka` セレクタはありません。"
             "Tai Le文字は文字名では選べず",
             args=outline)
        diag("TH004 osmanya Ba unchanged",
             'glyph("\U00010480") { Ba.AlignToGrid(); '
             + ONE + " }\n",
             "`Ba` セレクタはありません。"
             "Osmanya文字は文字名では選べず",
             args=outline)
        for name, char, post in (
                ("tagbanwa-a", "\u1760", "uni1760"),
                ("tagbanwa-i", "\u1761", "uni1761"),
                ("tagbanwa-ka", "\u1763", "uni1763"),
                ("tagbanwa-nga", "\u1765", "uni1765"),
                ("tagbanwa-ba", "\u176a", "uni176A"),
                ("tagbanwa-sa", "\u1770", "uni1770"),
                ("tagbanwa-vowel-sign-i",
                 "\u1772", "uni1772"),
                ("tagbanwa-vowel-sign-u",
                 "\u1773", "uni1773"),
                ("tai-viet-low-ko", "\uaa80", "uniAA80"),
                ("tai-viet-high-ko", "\uaa81", "uniAA81"),
                ("tai-viet-low-khho", "\uaa84", "uniAA84"),
                ("tai-viet-high-ngo", "\uaa89", "uniAA89"),
                ("tai-viet-low-cho", "\uaa8c", "uniAA8C"),
                ("tai-viet-high-tho", "\uaa97", "uniAA97"),
                ("tai-viet-low-pho", "\uaa9e", "uniAA9E"),
                ("tai-viet-high-o", "\uaaaf", "uniAAAF")):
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
