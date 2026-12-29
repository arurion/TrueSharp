#!/usr/bin/env python3
"""compiler170 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on examples
different from compiler130-169 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck, Langton's ant, Minsky
machine, abelian sandpile, busy beaver, Tower of Hanoi,
Josephus, KMP, Dijkstra, knapsack, BFS maze, Kruskal,
Levenshtein, Mandelbrot, 8-queens, perceptron, Huffman,
CRC-16, toy RSA, xorshift shuffle, quicksort, heapsort,
mergesort, radix sort, Floyd-Warshall, sieve, Sobel
convolution, Base64, run-length encoding, LEB128,
UTF-8, Hamming(7,4), Kahn topological sort, LIS,
max flow, Bellman-Ford):

1. Turing-complete play: Viterbi decoding of a 3-state
   HMM over 6 observations (integer log scores in
   tape<int, 9> transition/emission tapes, dp/backpointer
   tapes of 18): best score -32, state sequence
   0/1/1/1/0/2, weighted checksum 21, verified against
   an independent Python DP and brute-force enumeration
   of all 3**6 paths (while loops, no recursion).
   Outline borrowed from Liberation Mono Regular
   (UPEM 2048) glyph F (1 contour; every UPEM 2048
   outline font on this machine has been used by
   compiler130-169, so the file is reused with a glyph
   and role not used before).
2. Easier hinting: Brahmi letters a/ha/e/ba in Noto
   Sans Brahmi Regular (UPEM 1000, 257 glyphs, no
   cvt/fpgm/prep/instructions at all initially;
   contours 1/1/2/2), ppem bands on a, a stem token
   70.funits on ha (VerticalPair.Leftmost.Width; the
   same stem on ka was refused as ambiguous TH067, so
   ha carries it), via Modify keep-append.  A cvt
   holding just [70] is created; still no fpgm/prep.
   That file had not been used before (checked against
   compiler130-169 tests and reports).
3. Modifying an existing font: Noto Sans Osage Regular
   (UPEM 1000, 82 glyphs, already hinted with
   cvt/fpgm/prep) glyphs u104B0 (capital a, 1 contour,
   33->88 bytes) and u104B9 (capital ha, 1 contour,
   78->133 bytes), keep-append; glyph count and cvt
   unchanged.  That file had not been used before.

Friction found was diagnostic, not semantic.  Probing the
natural next spellings showed bare/generic diagnostics
for: viterbi/hmm/hidden_markov/markov_chain/emission/
transition/observation/state_sequence/backpointer/
trellis declarations (bare TH001), viterbi/hmm/emission/
transition/observation/probability/log_probability as
var types (bare TH051; state already explains itself),
viterbi/forward_backward/baum_welch/most_likely_path
builtins (bare TH057; decode already explains itself),
tape fields viterbi/emission/transition/observation(s)/
backpointer(s)/state_sequence/trellis/log_probability/
states (bare TH059; .path already explains itself),
Brahmi letter selectors and Osage letter selectors
(generic TH004, Capital even did-you-meaned to
CapHeight; the letter names are shared with other
scripts, so the glyph range on the line decides), and
glyph("brahmi-a"/"osage-capital-a") etc. (generic
TH071).  Bare letter names are not decoded in TH071.
These tests pin the diag-catalog fixes; normal-input
output bytes are unchanged (hashes compared against the
pre-edit baseline).  Not a GA/freeze/completion
declaration.
"""
from __future__ import annotations
import hashlib, itertools, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
LIB_MONO = Path("/usr/share/fonts/truetype/liberation/"
                "LiberationMono-Regular.ttf")
BRAHMI = Path("/usr/share/fonts/truetype/noto/"
              "NotoSansBrahmi-Regular.ttf")
OSAGE = Path("/usr/share/fonts/truetype/noto/"
             "NotoSansOsage-Regular.ttf")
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


INITP = [-2, -5, -9]
TRANS = [-1, -4, -6, -5, -1, -4, -6, -3, -1]
EMIT = [-1, -6, -9, -7, -2, -6, -9, -5, -1]
OBS = [0, 1, 2, 1, 0, 2]


def inittape(name, vals):
    return "\n  ".join(f"{name}[{i}] = {v};"
                       for i, v in enumerate(vals))


VIT = f"""\
tape<int, 3> initp;
tape<int, 9> trans;
tape<int, 9> emit;
tape<int, 6> obs;
tape<int, 18> dp;
tape<int, 18> bp;
tape<int, 6> path;
tape<int, 5> stats;
prep {{
  {inittape("initp", INITP)}
  {inittape("trans", TRANS)}
  {inittape("emit", EMIT)}
  {inittape("obs", OBS)}
  var s: int = 0;
  while (s < 3) {{
    dp[s] = initp[s] + emit[s * 3 + obs[0]];
    bp[s] = 0 - 1; s = s + 1;
  }}
  var t: int = 1;
  while (t < 6) {{
    var cur: int = 0;
    while (cur < 3) {{
      var best: int = dp[(t - 1) * 3] + trans[cur];
      var arg: int = 0; var prev: int = 1;
      while (prev < 3) {{
        var cand: int = dp[(t - 1) * 3 + prev]
          + trans[prev * 3 + cur];
        if (cand > best) {{ best = cand; arg = prev; }}
        prev = prev + 1;
      }}
      dp[t * 3 + cur] = best + emit[cur * 3 + obs[t]];
      bp[t * 3 + cur] = arg;
      cur = cur + 1;
    }}
    t = t + 1;
  }}
  var last: int = 0; var q: int = 1;
  while (q < 3) {{
    if (dp[15 + q] > dp[15 + last]) {{ last = q; }}
    q = q + 1;
  }}
  var score: int = dp[15 + last];
  var state: int = last; var tt: int = 5;
  while (tt >= 0) {{
    path[tt] = state;
    state = bp[tt * 3 + state]; tt = tt - 1;
  }}
  var checksum: int = 0; var k: int = 0;
  while (k < 6) {{
    checksum = checksum + path[k] * (k + 1); k = k + 1;
  }}
  stats[0] = score; stats[1] = path[5];
  stats[2] = checksum; stats[3] = last;
  stats[4] = path[0];
}}
glyph("F") {{
""" + aligns(1) + """
  compute {
    Contour[0].Extremes.Left.ShiftX(cast<px>(stats[2] - 18));
  }
}
glyph("space") {}
"""

BRAHMI_SRC = f"""\
tokens {{
  val stem = 70.funits;
}}
glyph("\U00011005") {{
{aligns(1)}
  when (ppem) {{
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }}
}}
glyph("\U00011033") {{
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
{aligns(1, skip=((0, "Left"),))}
}}
glyph("\U0001100f") {{
{aligns(2)}
}}
glyph("\U00011029") {{
{aligns(2)}
}}
"""

OSAGE_SRC = f"""\
glyph("\U000104b0") {{
{aligns(1)}
}}
glyph("\U000104b9") {{
{aligns(1)}
}}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')


def main():
    for label, font in (("LiberationMono", LIB_MONO),
                        ("NotoSansBrahmi", BRAHMI),
                        ("NotoSansOsage", OSAGE)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent Viterbi cross-check (same tables),
    # plus brute-force enumeration of all 3**6 paths.
    trans = [TRANS[i * 3:(i + 1) * 3] for i in range(3)]
    emit = [EMIT[i * 3:(i + 1) * 3] for i in range(3)]
    dp = [INITP[s] + emit[s][OBS[0]] for s in range(3)]
    bps = []
    for t in range(1, 6):
        nd, nb = [], []
        for cur in range(3):
            prev = max(range(3),
                       key=lambda p: dp[p] + trans[p][cur])
            nd.append(dp[prev] + trans[prev][cur]
                      + emit[cur][OBS[t]])
            nb.append(prev)
        dp, bps = nd, bps + [nb]
    last = max(range(3), key=lambda s: dp[s])
    path = [last]
    for nb in reversed(bps):
        last = nb[last]
        path.append(last)
    path.reverse()
    def score_of(p):
        return (INITP[p[0]] + emit[p[0]][OBS[0]]
                + sum(trans[p[t - 1]][p[t]]
                      + emit[p[t]][OBS[t]]
                      for t in range(1, 6)))
    optima = [p for p in itertools.product(range(3), repeat=6)
              if score_of(p) == -32]
    check("viterbi simulation: score, path, brute force",
          max(dp) == -32 and path == [0, 1, 1, 1, 0, 2]
          and tuple(path) in optima and len(optima) == 5
          and sum(v * (i + 1) for i, v in enumerate(path))
          == 21,
          f"{path} score={max(dp)}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: Viterbi ----------
        vit_src = src("vit.tsharp", VIT)
        rc, out, err = run(["--no-config", vit_src,
                            "--outline-font", str(LIB_MONO),
                            "-o", str(tmp / "vit.ttf")])
        check("viterbi standalone (Liberation Mono F)",
              rc == 0 and (tmp / "vit.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "vit.ttf"))
            check("viterbi glyphs + instructions + prep",
                  f.getGlyphOrder() == [".notdef", "F", "space"]
                  and instr(f, "F") == 104
                  and len(f["prep"].program.bytecode) == 2039
                  and (tmp / "vit.ttf").stat().st_size
                  == 3240,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "vit.ttf").read_bytes()).hexdigest()
            check("viterbi bytes unchanged from baseline",
                  got == "b7d3b540a0180d17bde96aa6bf5a66c"
                         "ce9386757ea8cf1ac372e0f909a776796",
                  got[:16])

        # --- 2. Hinting: brahmi letters ----------------
        bra = src("brahmi.tsharp", BRAHMI_SRC)
        rc, out, err = run(["--no-config", bra,
                            "--input-font", str(BRAHMI),
                            "-o", str(tmp / "brahmi.ttf")])
        check("hinting brahmi (Noto Sans Brahmi)",
              rc == 0 and (tmp / "brahmi.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(BRAHMI))
            after = TTFont(str(tmp / "brahmi.ttf"))
            check("brahmi cvt created, instructions added",
                  "cvt " not in before and "fpgm" not in before
                  and "prep" not in before
                  and list(after["cvt "].values) == [70]
                  and "fpgm" not in after
                  and "prep" not in after
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 257
                  and [instr(before, g) for g in
                       ("brm_A", "brm_HA", "brm_E", "brm_BA")]
                  == [0, 0, 0, 0]
                  and [instr(after, g) for g in
                       ("brm_A", "brm_HA", "brm_E", "brm_BA")]
                  == [169, 76, 61, 61]
                  and (tmp / "brahmi.ttf").stat().st_size
                  == 42304)
            got = hashlib.sha256(
                (tmp / "brahmi.ttf").read_bytes()).hexdigest()
            check("brahmi bytes unchanged from baseline",
                  got == "891cf21904c6885040bf637d3c3dae4"
                         "cb7327880ac758a1d3e10c5295446c76f",
                  got[:16])

        # Post names resolve as written (no fix needed).
        p = src("probe.tsharp",
                'glyph("brm_A") {\n' + aligns(1) + "\n}\n"
                'glyph("brm_HA") {\n' + aligns(1) + "\n}\n"
                'glyph("brm_E") {\n' + aligns(2) + "\n}\n"
                'glyph("brm_BA") {\n' + aligns(2) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(BRAHMI)])
        check("brm_A/brm_HA/brm_E/brm_BA resolve",
              rc == 0, (out + err)[:160])
        p = src("probe.tsharp",
                'glyph("u104B0") {\n' + aligns(1) + "\n}\n"
                'glyph("u104B9") {\n' + aligns(1) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(OSAGE)])
        check("u104B0/u104B9 post names resolve",
              rc == 0, (out + err)[:160])

        # --- 3. Modify Noto Sans Osage capital a/ha ----
        mod = src("modify.tsharp", OSAGE_SRC)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(OSAGE), "-o",
                            str(tmp / "modified.ttf")])
        check("modify Noto Sans Osage capital a+ha",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(OSAGE))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify appended instructions, kept glyphs",
                  instr(before, "u104B0") == 33
                  and instr(after, "u104B0") == 88
                  and instr(before, "u104B9") == 78
                  and instr(after, "u104B9") == 133
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 82
                  and list(after["cvt "].values)
                  == list(before["cvt "].values)
                  and (tmp / "modified.ttf").stat().st_size
                  == 21068)
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "e3c814bdf9895a4e3cf16ba8fb6dacb"
                         "fa65df3dd08decb6a2fa4e2cf343e3792",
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
        for t in ("viterbi", "hmm", "hidden_markov",
                  "markov_chain", "emission", "transition",
                  "observation", "state_sequence",
                  "backpointer", "trellis"):
            diag(f"TH001 {t} decl explained",
                 f"{t} x;\n" + H,
                 f"`{t}` 型はありません。"
                 "隠れマルコフ型自体が無く")
        for t in ("viterbi", "hmm", "emission",
                  "transition", "observation",
                  "probability", "log_probability"):
            diag(f"TH051 var {t} explained",
                 f"prep {{ var x: {t} = 0; }}\n" + H,
                 f"`{t}` 型はありません。"
                 "初期・遷移・出力スコア",
                 absent="もしかして")
        for fn in ("viterbi", "forward_backward",
                   "baum_welch", "most_likely_path"):
            diag(f"TH057 {fn} explained",
                 f"prep {{ var x: int = {fn}(1); }}\n" + H,
                 f"組み込み関数 `{fn}` はありません。"
                 "Viterbi復号は while")
        for field in ("viterbi", "emission", "transition",
                      "observation", "observations",
                      "backpointer", "backpointers",
                      "state_sequence", "trellis",
                      "log_probability", "states"):
            diag(f"TH059 {field} is tape elements",
                 "tape<int, 18> dp;\n"
                 f"prep {{ var x: int = dp.{field}; }}\n" + H,
                 f"tape に `.{field}` フィールドはありません"
                 "（隠れマルコフ・",
                 absent="もしかして")
        for sel in ("Brahmi", "Ka", "Kha", "Ga", "Gha",
                    "Nga", "Ca", "Cha", "Ja", "Jha",
                    "Nya", "Tta", "Ttha", "Dda", "Ddha",
                    "Nna", "Ta", "Tha", "Da", "Dha",
                    "Na", "Pa", "Pha", "Ba", "Bha",
                    "Ma", "Ya", "Ra", "La", "Va",
                    "Sha", "Ssa", "Sa", "Ha", "Lla",
                    "Aa", "Ai", "Au", "Virama", "Danda",
                    "Candrabindu", "Anusvara", "Visarga",
                    "Vocalic", "Digit"):
            diag(f"TH004 brahmi {sel} is contours",
                 f'glyph("\U00011005") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "Brahmi文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        for sel in ("Osage", "Capital", "Small", "Ai",
                    "Ain", "Ah", "Bra", "Cha", "Ehcha",
                    "Ein", "Ha", "Hya", "Ka", "Ehka",
                    "Kya", "La", "Ma", "Na", "Oin",
                    "Pa", "Ehpa", "Sa", "Sha", "Ta",
                    "Ehta", "Tsa", "Ehtsa", "Tsha",
                    "Dha", "Wa", "Kha", "Gha", "Za",
                    "Zha"):
            diag(f"TH004 osage {sel} is contours",
                 f'glyph("\U000104b0") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "Osage文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        # Shared names still resolve by the glyph line:
        # Batak Ha, Rejang La and Cherokee A unchanged.
        diag("TH004 batak Ha unchanged",
             'glyph("\u1bc0") { Ha.AlignToGrid(); '
             + ONE + " }\n",
             "`Ha` セレクタはありません。"
             "Batak文字は文字名では選べず",
             args=outline)
        diag("TH004 rejang La unchanged",
             'glyph("\ua930") { La.AlignToGrid(); '
             + ONE + " }\n",
             "`La` セレクタはありません。"
             "Rejang文字は文字名では選べず",
             args=outline)
        diag("TH004 cherokee A unchanged",
             'glyph("\u13a0") { A.AlignToGrid(); '
             + ONE + " }\n",
             "`A` セレクタはありません。"
             "チェロキー文字は音節名では選べず",
             args=outline)
        for name, char, post in (
                ("brahmi-a", "\U00011005", "brm_A"),
                ("brahmi-ka", "\U00011013", "brm_KA"),
                ("brahmi-ha", "\U00011033", "brm_HA"),
                ("brahmi-e", "\U0001100f", "brm_E"),
                ("brahmi-ba", "\U00011029", "brm_BA"),
                ("brahmi-virama",
                 "\U00011046", "brm_virama"),
                ("brahmi-digit-zero",
                 "\U00011066", "brm_digit0"),
                ("osage-capital-a",
                 "\U000104b0", "u104B0"),
                ("osage-capital-ha",
                 "\U000104b9", "u104B9"),
                ("osage-capital-ai",
                 "\U000104b1", "u104B1"),
                ("osage-small-a",
                 "\U000104d8", "u104D8")):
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
