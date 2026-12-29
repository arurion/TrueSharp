#!/usr/bin/env python3
"""compiler175 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on examples
different from compiler130-174 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck, Langton's ant, Minsky
machine, abelian sandpile, busy beaver, Tower of Hanoi,
Josephus, KMP, Dijkstra, knapsack, BFS maze, Kruskal,
Levenshtein, Mandelbrot, 8-queens, perceptron, Huffman,
CRC-16, toy RSA, xorshift shuffle, quicksort, heapsort,
mergesort, radix sort, Floyd-Warshall, sieve, Sobel
convolution, Base64, run-length encoding, LEB128,
UTF-8, Hamming(7,4), Kahn topological sort, LIS,
max flow, Bellman-Ford, Viterbi, A* search, Manacher,
Fenwick tree, minimax; Tarjan was checked unused as an
executed example by grep over reports/tests -- it only
occurred in compiler172-174 as a name of an unused
candidate -- and was adopted here):

1. Turing-complete play: Tarjan SCC over a 9-vertex
   digraph (edges 0->1,3 1->2 2->0,3 3->4 4->5
   5->3,6 6->7 7->6 8->6).  Adjacency offsets/targets,
   discovery times, lowlinks, on-stack flags, component
   ids, the Tarjan stack and explicit DFS frames
   (vertex + next-edge index) are tapes; the time
   counter, stack pointer and component count are ints.
   No recursion: a while loop over the frame stack
   descends on undiscovered edges, lowers low[] on
   on-stack back edges, and cuts a component whenever
   low[v] == disc[v].  Result: disc 0..8,
   low [0,0,0,3,3,3,6,6,8], comp [2,2,2,1,1,1,0,0,3]
   (4 components of sizes 2,3,3,1 in cut order),
   weighted comp sum 54, weighted low sum 207,
   verified against an independent recursive Python
   Tarjan, a Kosaraju cross-check (components
   {8},{0,1,2},{3,4,5},{6,7} in finish order), and an
   iterative frame-stack mirror of the TrueSharp
   source.  Outline borrowed from Liberation Mono
   Regular (UPEM 2048) glyph C (1 contour; every
   UPEM 2048 outline font on this machine has been
   used by compiler130-174, so the file is reused
   with a glyph and role not used before -- glyph("C")
   did not occur in earlier real-use tests).
   Displacement is component-count - 4.
2. Easier hinting: Pahawh Hmong vowel KEEB / consonant
   VAU / consonant HAU / digit ZERO in Noto Sans
   Pahawh Hmong Regular (UPEM 1000, 135 glyphs, no
   cvt/fpgm/prep/instructions at all initially;
   contours 2/1/2/1), ppem bands on KEEB, a stem token
   80.funits on VAU (VerticalPair.Leftmost.Width),
   via Modify keep-append.  A cvt holding just [80]
   is created; still no fpgm/prep.  That file had
   not been used before (checked against
   compiler130-174 tests and reports; only the CLI
   flag spelling --pahaw-hmong occurred).
3. Modifying an existing font: Noto Sans Syloti Nagri
   Regular (UPEM 1000, 87 glyphs, already hinted
   with cvt/fpgm/prep) glyphs uniA800 (letter A,
   1 contour, 135->190 bytes) and uniA805 (letter O,
   3 contours, 100->167 bytes), keep-append; glyph
   count and cvt unchanged.  That file had not been
   used before (only the CLI flag spelling
   --syloti-nagari occurred in compiler130-174).

Friction found was diagnostic, not semantic.  Probing
the natural next spellings showed bare/generic
diagnostics for: tarjan/scc/strongly_connected/
strongly_connected_components/lowlink/discovery/
on_stack/onstack/component/components/kosaraju/
condensation/dfs_tree/back_edge/cross_edge
declarations (bare TH001), tarjan/scc/lowlink/
component/kosaraju/discovery_time/on_stack as var
types (bare TH051), tarjan/scc/
strongly_connected_components/kosaraju/lowlink/dfs/
strongconnect/find_scc/components builtins (bare
TH057), tape fields tarjan/scc/lowlink/low/disc/
discovery/index/onstack/on_stack/component/
components/comp/kosaraju/condensation (bare TH059;
.stack already explains itself in the quicksort
context), Pahawh Hmong selectors and Syloti Nagri
selectors (generic TH004 raw_pt hint; the letter
names are shared with other scripts, so the glyph
range on the line decides, and Hmong alone is gated
too), and glyph("pahawh-hmong-vowel-keeb"/
"syloti-nagri-letter-a") etc. (generic TH071).
Bare letter names are not decoded in TH071.  These
tests pin the diag-catalog fixes; normal-input output
bytes are unchanged (hashes compared against the
pre-edit baseline).  Not a GA/freeze/completion
declaration.
"""
from __future__ import annotations
import hashlib, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
LIB_MONO = Path("/usr/share/fonts/truetype/liberation/"
                "LiberationMono-Regular.ttf")
PAHAWH = Path("/usr/share/fonts/truetype/noto/"
              "NotoSansPahawhHmong-Regular.ttf")
SYLOTI = Path("/usr/share/fonts/truetype/noto/"
              "NotoSansSylotiNagri-Regular.ttf")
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


TARJAN = """\
tape<int, 10> adj_off;
tape<int, 12> adj;
tape<int, 9> disc;
tape<int, 9> low;
tape<int, 9> onstack;
tape<int, 9> comp;
tape<int, 9> stack;
tape<int, 9> frame_v;
tape<int, 9> frame_e;
tape<int, 6> stats;
prep {
  adj_off[0] = 0; adj_off[1] = 2; adj_off[2] = 3;
  adj_off[3] = 5; adj_off[4] = 6; adj_off[5] = 7;
  adj_off[6] = 9; adj_off[7] = 10; adj_off[8] = 11;
  adj_off[9] = 12;
  adj[0] = 1; adj[1] = 3; adj[2] = 2; adj[3] = 0;
  adj[4] = 3; adj[5] = 4; adj[6] = 5; adj[7] = 3;
  adj[8] = 6; adj[9] = 7; adj[10] = 6; adj[11] = 6;
  var counter: int = 0;
  var sp: int = 0;
  var fp: int = 0;
  var compcount: int = 0;
  var s: int = 0;
  var v: int = 0;
  var w: int = 0;
  var u: int = 0;
  var ei: int = 0;
  var done: int = 0;
  var parent: int = 0;
  while (s < 9) {
    disc[s] = 0 - 1;
    low[s] = 0;
    onstack[s] = 0;
    comp[s] = 0 - 1;
    s = s + 1;
  }
  s = 0;
  while (s < 9) {
    if (disc[s] == 0 - 1) {
      disc[s] = counter;
      low[s] = counter;
      counter = counter + 1;
      stack[sp] = s;
      sp = sp + 1;
      onstack[s] = 1;
      frame_v[fp] = s;
      frame_e[fp] = adj_off[s];
      fp = fp + 1;
      while (fp > 0) {
        v = frame_v[fp - 1];
        ei = frame_e[fp - 1];
        if (ei < adj_off[v + 1]) {
          frame_e[fp - 1] = ei + 1;
          w = adj[ei];
          if (disc[w] == 0 - 1) {
            disc[w] = counter;
            low[w] = counter;
            counter = counter + 1;
            stack[sp] = w;
            sp = sp + 1;
            onstack[w] = 1;
            frame_v[fp] = w;
            frame_e[fp] = adj_off[w];
            fp = fp + 1;
          }
          if (disc[w] != 0 - 1) {
            if (onstack[w] == 1) {
              if (disc[w] < low[v]) {
                low[v] = disc[w];
              }
            }
          }
        }
        if (ei >= adj_off[v + 1]) {
          if (low[v] == disc[v]) {
            done = 0;
            while (done == 0) {
              sp = sp - 1;
              u = stack[sp];
              onstack[u] = 0;
              comp[u] = compcount;
              if (u == v) { done = 1; }
            }
            compcount = compcount + 1;
          }
          fp = fp - 1;
          if (fp > 0) {
            parent = frame_v[fp - 1];
            if (low[v] < low[parent]) {
              low[parent] = low[v];
            }
          }
        }
      }
    }
    s = s + 1;
  }
  var weighted: int = 0;
  var lowsum: int = 0;
  var t: int = 0;
  while (t < 9) {
    weighted = weighted + (t + 1) * comp[t];
    lowsum = lowsum + (t + 1) * low[t];
    t = t + 1;
  }
  stats[0] = compcount;
  stats[1] = weighted;
  stats[2] = lowsum;
  stats[3] = comp[0];
  stats[4] = comp[8];
  stats[5] = counter;
}
glyph("C") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  compute {
    Contour[0].Extremes.Left.ShiftX(cast<px>(stats[0] - 4));
  }
}
glyph("space") {}
"""


PAHAWH_SRC = f"""\
tokens {{
  val stem = 80.funits;
}}
glyph("\U00016b00") {{
{aligns(2)}
  when (ppem) {{
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }}
}}
glyph("\U00016b1c") {{
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
{aligns(1, skip=((0, "Left"),))}
}}
glyph("\U00016b1f") {{
{aligns(2)}
}}
glyph("\U00016b50") {{
{aligns(1)}
}}
"""

SYLOTI_SRC = f"""\
glyph("\ua800") {{
{aligns(1)}
}}
glyph("\ua805") {{
{aligns(3)}
}}
"""

H_SRC = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
         ' Baseline.AlignToGrid(); }\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')
ADJ = {0: [1, 3], 1: [2], 2: [0, 3], 3: [4], 4: [5],
       5: [3, 6], 6: [7], 7: [6], 8: [6]}


def main():
    for label, font in (("LiberationMono", LIB_MONO),
                        ("NotoSansPahawhHmong", PAHAWH),
                        ("NotoSansSylotiNagri", SYLOTI)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent recursive Tarjan, Kosaraju
    # cross-check, and an iterative frame-stack mirror
    # of the TrueSharp source.
    disc, low, comp = {}, {}, {}
    onstack, stack = set(), []
    counter, compcount = [0], [0]

    def strongconnect(v):
        disc[v] = low[v] = counter[0]
        counter[0] += 1
        stack.append(v)
        onstack.add(v)
        for w in ADJ[v]:
            if w not in disc:
                strongconnect(w)
                low[v] = min(low[v], low[w])
            elif w in onstack:
                low[v] = min(low[v], disc[w])
        if low[v] == disc[v]:
            while True:
                u = stack.pop()
                onstack.discard(u)
                comp[u] = compcount[0]
                if u == v:
                    break
            compcount[0] += 1

    for v in range(9):
        if v not in disc:
            strongconnect(v)

    visited, order = set(), []

    def dfs(v):
        visited.add(v)
        for w in ADJ[v]:
            if w not in visited:
                dfs(w)
        order.append(v)

    for v in range(9):
        if v not in visited:
            dfs(v)
    radj = {i: [] for i in range(9)}
    for v in ADJ:
        for w in ADJ[v]:
            radj[w].append(v)
    seen, kosaraju = set(), []
    for v in reversed(order):
        if v not in seen:
            cur, st = [], [v]
            seen.add(v)
            while st:
                u = st.pop()
                cur.append(u)
                for w in radj[u]:
                    if w not in seen:
                        seen.add(w)
                        st.append(w)
            kosaraju.append(sorted(cur))

    # Frame-stack mirror, mirroring the TrueSharp
    # source statement by statement.
    adj_off = [0, 2, 3, 5, 6, 7, 9, 10, 11, 12]
    adj = [1, 3, 2, 0, 3, 4, 5, 3, 6, 7, 6, 6]
    m_disc = [-1] * 9
    m_low = [0] * 9
    m_on = [0] * 9
    m_comp = [-1] * 9
    m_stack = [0] * 9
    frame_v = [0] * 9
    frame_e = [0] * 9
    m_counter = m_sp = m_fp = m_cc = 0
    for s in range(9):
        if m_disc[s] == -1:
            m_disc[s] = m_low[s] = m_counter
            m_counter += 1
            m_stack[m_sp] = s
            m_sp += 1
            m_on[s] = 1
            frame_v[m_fp] = s
            frame_e[m_fp] = adj_off[s]
            m_fp += 1
            while m_fp > 0:
                v = frame_v[m_fp - 1]
                ei = frame_e[m_fp - 1]
                if ei < adj_off[v + 1]:
                    frame_e[m_fp - 1] = ei + 1
                    w = adj[ei]
                    if m_disc[w] == -1:
                        m_disc[w] = m_low[w] = m_counter
                        m_counter += 1
                        m_stack[m_sp] = w
                        m_sp += 1
                        m_on[w] = 1
                        frame_v[m_fp] = w
                        frame_e[m_fp] = adj_off[w]
                        m_fp += 1
                    if m_disc[w] != -1 and m_on[w] == 1 \
                            and m_disc[w] < m_low[v]:
                        m_low[v] = m_disc[w]
                if ei >= adj_off[v + 1]:
                    if m_low[v] == m_disc[v]:
                        done = 0
                        while done == 0:
                            m_sp -= 1
                            u = m_stack[m_sp]
                            m_on[u] = 0
                            m_comp[u] = m_cc
                            if u == v:
                                done = 1
                        m_cc += 1
                    m_fp -= 1
                    if m_fp > 0:
                        parent = frame_v[m_fp - 1]
                        if m_low[v] < m_low[parent]:
                            m_low[parent] = m_low[v]

    check("tarjan simulation: disc/low/comp, kosaraju",
          [disc[i] for i in range(9)] == list(range(9))
          and [low[i] for i in range(9)]
          == [0, 0, 0, 3, 3, 3, 6, 6, 8]
          and [comp[i] for i in range(9)]
          == [2, 2, 2, 1, 1, 1, 0, 0, 3]
          and compcount[0] == 4
          and [sum(1 for i in range(9) if comp[i] == c)
               for c in range(4)] == [2, 3, 3, 1]
          and sum((i + 1) * comp[i] for i in range(9)) == 54
          and sum((i + 1) * low[i] for i in range(9)) == 207
          and kosaraju == [[8], [0, 1, 2], [3, 4, 5],
                           [6, 7]]
          and m_disc == [disc[i] for i in range(9)]
          and m_low == [low[i] for i in range(9)]
          and m_comp == [comp[i] for i in range(9)]
          and m_cc == 4 and m_counter == 9,
          f"comp={[comp[i] for i in range(9)]} "
          f"kosaraju={kosaraju}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: tarjan -----------
        tj_src = src("tarjan.tsharp", TARJAN)
        rc, out, err = run(["--no-config", tj_src,
                            "--outline-font", str(LIB_MONO),
                            "-o", str(tmp / "tarjan.ttf")])
        check("tarjan standalone (Liberation Mono C)",
              rc == 0 and (tmp / "tarjan.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "tarjan.ttf"))
            check("tarjan glyphs + instructions + prep",
                  f.getGlyphOrder() == [".notdef", "C", "space"]
                  and instr(f, "C") == 104
                  and len(f["prep"].program.bytecode) == 2048
                  and (tmp / "tarjan.ttf").stat().st_size
                  == 3160,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "tarjan.ttf").read_bytes()).hexdigest()
            check("tarjan bytes unchanged from baseline",
                  got == "3f8a5c49a652e3f63fea64e55a0ee016a"
                         "7811790796b394b002e7af18c8dbad9",
                  got[:16])

        # --- 2. Hinting: pahawh hmong letters ----------
        pah = src("pahawh.tsharp", PAHAWH_SRC)
        rc, out, err = run(["--no-config", pah,
                            "--input-font", str(PAHAWH),
                            "-o", str(tmp / "pahawh.ttf")])
        check("hinting pahawh (Noto Sans Pahawh Hmong)",
              rc == 0 and (tmp / "pahawh.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(PAHAWH))
            after = TTFont(str(tmp / "pahawh.ttf"))
            check("pahawh cvt created, instructions added",
                  "cvt " not in before and "fpgm" not in before
                  and "prep" not in before
                  and list(after["cvt "].values) == [80]
                  and "fpgm" not in after
                  and "prep" not in after
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 135
                  and [instr(before, g) for g in
                       ("u16B00", "u16B1C", "u16B1F",
                        "u16B50")]
                  == [0, 0, 0, 0]
                  and [instr(after, g) for g in
                       ("u16B00", "u16B1C", "u16B1F",
                        "u16B50")]
                  == [175, 80, 61, 55]
                  and (tmp / "pahawh.ttf").stat().st_size
                  == 18688)
            got = hashlib.sha256(
                (tmp / "pahawh.ttf").read_bytes()).hexdigest()
            check("pahawh bytes unchanged from baseline",
                  got == "12dede2505740997d8fc58b17be14fb51"
                         "ba83ad20797ad5c8a875c522276935b",
                  got[:16])

        # Post names resolve as written (no fix needed).
        p = src("probe.tsharp",
                'glyph("u16B00") {\n' + aligns(2) + "\n}\n"
                'glyph("u16B1C") {\n' + aligns(1) + "\n}\n"
                'glyph("u16B1F") {\n' + aligns(2) + "\n}\n"
                'glyph("u16B50") {\n' + aligns(1) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(PAHAWH)])
        check("u16B00/u16B1C/u16B1F/u16B50 post names resolve",
              rc == 0, (out + err)[:160])
        p = src("probe.tsharp",
                'glyph("uniA800") {\n' + aligns(1) + "\n}\n"
                'glyph("uniA805") {\n' + aligns(3) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(SYLOTI)])
        check("uniA800/uniA805 post names resolve",
              rc == 0, (out + err)[:160])

        # --- 3. Modify Noto Sans Syloti Nagri ----------
        mod = src("modify.tsharp", SYLOTI_SRC)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(SYLOTI), "-o",
                            str(tmp / "modified.ttf")])
        check("modify Noto Sans Syloti Nagri A+O",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(SYLOTI))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify appended instructions, kept glyphs",
                  instr(before, "uniA800") == 135
                  and instr(after, "uniA800") == 190
                  and instr(before, "uniA805") == 100
                  and instr(after, "uniA805") == 167
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 87
                  and list(after["cvt "].values)
                  == list(before["cvt "].values)
                  and (tmp / "modified.ttf").stat().st_size
                  == 26724)
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "127e12a6278bd07640883905da5cd580"
                         "76f1f188b5c60305a3670af8e4f65778",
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
        for t in ("tarjan", "scc", "strongly_connected",
                  "strongly_connected_components",
                  "lowlink", "discovery", "on_stack",
                  "onstack", "component", "components",
                  "kosaraju", "condensation", "dfs_tree",
                  "back_edge", "cross_edge"):
            diag(f"TH001 {t} decl explained",
                 f"{t} x;\n" + H_SRC,
                 f"`{t}` 型はありません。"
                 "Tarjan（強連結成分）")
        for t in ("tarjan", "scc", "lowlink",
                  "component", "kosaraju",
                  "discovery_time", "on_stack"):
            diag(f"TH051 var {t} explained",
                 f"prep {{ var x: {t} = 0; }}\n" + H_SRC,
                 f"`{t}` 型はありません。"
                 "隣接リスト・発見時刻",
                 absent="もしかして")
        for fn in ("tarjan", "scc",
                   "strongly_connected_components",
                   "kosaraju", "lowlink", "dfs",
                   "strongconnect", "find_scc",
                   "components"):
            diag(f"TH057 {fn} explained",
                 f"prep {{ var x: int = {fn}(1); }}\n" + H_SRC,
                 f"組み込み関数 `{fn}` はありません。"
                 "Tarjan法は while")
        for field in ("tarjan", "scc", "lowlink", "low",
                      "disc", "discovery", "index",
                      "onstack", "on_stack", "component",
                      "components", "comp", "kosaraju",
                      "condensation"):
            diag(f"TH059 {field} is tape elements",
                 "tape<int, 9> disc;\n"
                 f"prep {{ var x: int = disc.{field}; }}\n"
                 + H_SRC,
                 f"tape に `.{field}` フィールドはありません"
                 "（Tarjan・強連結成分",
                 absent="もしかして")
        for sel in ("Pahawh", "Hmong", "Vowel",
                    "Consonant", "Mark", "Sign", "Digit",
                    "Number", "Clan", "Keeb", "Keev",
                    "Kib", "Vau", "Ntsau", "Lau", "Hau",
                    "Cim", "Tub", "So", "Vos", "Thom",
                    "Xyeem", "Tsheej", "Zero", "Nine",
                    "Tens", "Hundreds", "Millions",
                    "Trillions", "Lub", "Xyoo", "Hli",
                    "Tau", "Los", "Mus"):
            diag(f"TH004 pahawh {sel} is contours",
                 f'glyph("\U00016b00") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "Pahawh Hmong文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        for sel in ("Syloti", "Nagri", "Letter", "Sign",
                    "Vowel", "Poetry", "Mark",
                    "Alternate", "Hasanta", "Dvisvara",
                    "Anusvara", "Ko", "Kho", "Go",
                    "Gho", "Co", "Cho", "Jo", "Tto",
                    "To", "Tho", "Do", "No", "Po",
                    "Pho", "Bo", "Mo", "Ro", "Lo", "So",
                    "Ho", "A", "I", "U", "E", "O", "Oo"):
            diag(f"TH004 syloti {sel} is contours",
                 f'glyph("\ua800") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "Syloti Nagri文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        # Shared names still resolve by the glyph line:
        # Sign/Letter are Wancho/Adlam/Pahawh/Syloti,
        # A is Cherokee/Syloti, Ko is Tai Viet/Syloti
        # (pinned above in the new contexts); the
        # older contexts are unchanged.
        diag("TH004 wancho Sign unchanged",
             'glyph("\U0001e2ff") { Sign.AlignToGrid(); '
             + ONE + " }\n",
             "`Sign` セレクタはありません。"
             "Wancho文字は文字名では選べず",
             args=outline)
        diag("TH004 adlam Letter unchanged",
             'glyph("\U0001e900") { Letter.AlignToGrid(); '
             + ONE + " }\n",
             "`Letter` セレクタはありません。"
             "Adlam文字は文字名では選べず",
             args=outline)
        diag("TH004 cherokee A unchanged",
             'glyph("\u13a0") { A.AlignToGrid(); '
             + ONE + " }\n",
             "`A` セレクタはありません。"
             "チェロキー文字は音節名では選べず",
             args=outline)
        diag("TH004 tai-viet Ko unchanged",
             'glyph("\uaa80") { Ko.AlignToGrid(); '
             + ONE + " }\n",
             "`Ko` セレクタはありません。"
             "Tai Viet文字は文字名では選べず",
             args=outline)
        diag("TH004 miao Pa unchanged",
             'glyph("\U00016f00") { Pa.AlignToGrid(); '
             + ONE + " }\n",
             "`Pa` セレクタはありません。"
             "Miao文字は文字名では選べず",
             args=outline)
        for name, char, post in (
                ("pahawh-hmong-vowel-keeb",
                 "\U00016b00", "u16B00"),
                ("pahawh-hmong-consonant-vau",
                 "\U00016b1c", "u16B1C"),
                ("pahawh-hmong-consonant-hau",
                 "\U00016b1f", "u16B1F"),
                ("pahawh-hmong-mark-cim-tub",
                 "\U00016b30", "u16B30"),
                ("pahawh-hmong-sign-vos-thom",
                 "\U00016b37", "u16B37"),
                ("pahawh-hmong-digit-zero",
                 "\U00016b50", "u16B50"),
                ("pahawh-hmong-digit-nine",
                 "\U00016b59", "u16B59"),
                ("pahawh-hmong-number-tens",
                 "\U00016b5b", "u16B5B"),
                ("pahawh-hmong-clan-sign-tsheej",
                 "\U00016b7d", "u16B7D"),
                ("syloti-nagri-letter-a",
                 "\ua800", "uniA800"),
                ("syloti-nagri-letter-o",
                 "\ua805", "uniA805"),
                ("syloti-nagri-letter-ko",
                 "\ua807", "uniA807"),
                ("syloti-nagri-sign-hasanta",
                 "\ua806", "uniA806"),
                ("syloti-nagri-vowel-sign-a",
                 "\ua823", "uniA823"),
                ("syloti-nagri-poetry-mark-1",
                 "\ua828", "uniA828"),
                ("syloti-nagri-sign-alternate-hasanta",
                 "\ua82c", "uniA82C")):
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
