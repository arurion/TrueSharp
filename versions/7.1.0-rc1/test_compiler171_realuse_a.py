#!/usr/bin/env python3
"""compiler171 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on examples
different from compiler130-170 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck, Langton's ant, Minsky
machine, abelian sandpile, busy beaver, Tower of Hanoi,
Josephus, KMP, Dijkstra, knapsack, BFS maze, Kruskal,
Levenshtein, Mandelbrot, 8-queens, perceptron, Huffman,
CRC-16, toy RSA, xorshift shuffle, quicksort, heapsort,
mergesort, radix sort, Floyd-Warshall, sieve, Sobel
convolution, Base64, run-length encoding, LEB128,
UTF-8, Hamming(7,4), Kahn topological sort, LIS,
max flow, Bellman-Ford, Viterbi):

1. Turing-complete play: A* search on a 7x5 weighted
   grid (terrain cost 1 or 9 to enter, start cell 14,
   goal cell 20, Manhattan heuristic; cost/g-score/
   came-from/open-closed state in tape<int, 35>).
   Path 14/15/16/17/24/25/26/19/20, cost 8, 12 nodes
   expanded (Dijkstra expands 24 for the same optimum),
   weighted checksum 944, verified against an
   independent Python A* scan and a heapq Dijkstra
   (while loops, no recursion, no priority queue: the
   open set is scanned for the minimum f = g + h).
   Outline borrowed from Liberation Mono Regular
   (UPEM 2048) glyph J (1 contour; every UPEM 2048
   outline font on this machine has been used by
   compiler130-170, so the file is reused with a glyph
   and role not used before).
2. Easier hinting: Lepcha letters ka/ta/kha/na in Noto
   Sans Lepcha Regular (UPEM 1000, 141 glyphs, no
   cvt/fpgm/prep/instructions at all initially;
   contours 1/1/1/1), ppem bands on ka, a stem token
   70.funits on ta (VerticalPair.Leftmost.Width), via
   Modify keep-append.  A cvt holding just [70] is
   created; still no fpgm/prep.  That file had not
   been used before (checked against compiler130-170
   tests and reports; the word lepcha only occurred
   as a CLI flag name in compiler160).
3. Modifying an existing font: Noto Sans Bamum Regular
   (UPEM 1000, 662 glyphs, already hinted with
   cvt/fpgm/prep) glyphs uniA6A0 (a, 1 contour,
   51->106 bytes) and uniA6A1 (ka, 1 contour,
   35->90 bytes), keep-append; glyph count and cvt
   unchanged.  That file had not been used before.

Friction found was diagnostic, not semantic.  Probing the
natural next spellings showed bare/generic diagnostics
for: astar/a_star/heuristic/open_list/closed_list/
priority_queue/grid/pathfinding/manhattan declarations
(bare TH001), astar/heuristic/open_list/closed_list/
grid/cost as var types (bare TH051; node already
explains itself), astar/a_star/heuristic/manhattan/
find_path builtins (bare TH057; shortest_path already
explains itself), tape fields astar/heuristic/
open_list/closed_list/g_score/f_score/came_from/
expanded (bare TH059; .parent/.cost already explain
themselves), Lepcha letter selectors and Bamum letter
selectors (generic TH004; the letter names are shared
with other scripts, so the glyph range on the line
decides), and glyph("lepcha-ka"/"bamum-a") etc.
(generic TH071).  Bare letter names are not decoded in
TH071.  These tests pin the diag-catalog fixes;
normal-input output bytes are unchanged (hashes
compared against the pre-edit baseline).  Not a
GA/freeze/completion declaration.
"""
from __future__ import annotations
import hashlib, heapq, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
LIB_MONO = Path("/usr/share/fonts/truetype/liberation/"
                "LiberationMono-Regular.ttf")
LEPCHA = Path("/usr/share/fonts/truetype/noto/"
              "NotoSansLepcha-Regular.ttf")
BAMUM = Path("/usr/share/fonts/truetype/noto/"
             "NotoSansBamum-Regular.ttf")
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


COST = [1, 1, 9, 1, 1, 1, 1,
        1, 9, 9, 1, 9, 1, 9,
        1, 1, 1, 1, 9, 1, 1,
        9, 1, 9, 1, 1, 1, 9,
        1, 1, 1, 9, 1, 1, 1]
START, GOAL, W, H = 14, 20, 7, 5


def inittape(name, vals):
    return "\n  ".join(f"{name}[{i}] = {v};"
                       for i, v in enumerate(vals))


ASTAR = f"""\
tape<int, 35> cost;
tape<int, 35> gscore;
tape<int, 35> came;
tape<int, 35> state;
tape<int, 9> path;
tape<int, 5> stats;
prep {{
  {inittape("cost", COST)}
  var i: int = 0;
  while (i < 35) {{ gscore[i] = 999; came[i] = 0 - 1; state[i] = 0; i = i + 1; }}
  gscore[14] = 0; state[14] = 1;
  var expanded: int = 0;
  var done: int = 0;
  while (done == 0) {{
    var u: int = 0 - 1;
    var bestf: int = 9999;
    i = 0;
    while (i < 35) {{
      if (state[i] == 1) {{
        var hx: int = (i % 7) - 6;
        if (hx < 0) {{ hx = 0 - hx; }}
        var hy: int = (i / 7) - 2;
        if (hy < 0) {{ hy = 0 - hy; }}
        var f: int = gscore[i] + hx + hy;
        if (f < bestf) {{ bestf = f; u = i; }}
      }}
      i = i + 1;
    }}
    if (u < 0) {{ done = 1; }}
    if (u >= 0) {{
      state[u] = 2; expanded = expanded + 1;
      if (u == 20) {{ done = 1; }}
      if (u != 20) {{
        var dir: int = 0;
        while (dir < 4) {{
          var vx: int = u % 7;
          var vy: int = u / 7;
          if (dir == 0) {{ vx = vx + 1; }}
          if (dir == 1) {{ vx = vx - 1; }}
          if (dir == 2) {{ vy = vy + 1; }}
          if (dir == 3) {{ vy = vy - 1; }}
          if (vx >= 0 && vx < 7 && vy >= 0 && vy < 5) {{
            var v: int = vy * 7 + vx;
            if (state[v] != 2) {{
              var ng: int = gscore[u] + cost[v];
              if (ng < gscore[v]) {{
                gscore[v] = ng; came[v] = u; state[v] = 1;
              }}
            }}
          }}
          dir = dir + 1;
        }}
      }}
    }}
  }}
  var n: int = 20;
  var plen: int = 0;
  while (n >= 0) {{
    path[8 - plen] = n; plen = plen + 1; n = came[n];
  }}
  var checksum: int = 0;
  i = 0;
  while (i < 9) {{ checksum = checksum + path[i] * (i + 1); i = i + 1; }}
  stats[0] = gscore[20]; stats[1] = plen;
  stats[2] = expanded; stats[3] = checksum;
  stats[4] = path[0];
}}
glyph("J") {{
""" + aligns(1) + """
  compute {
    Contour[0].Extremes.Left.ShiftX(cast<px>(stats[2] - 12));
  }
}
glyph("space") {}
"""

LEPCHA_SRC = f"""\
tokens {{
  val stem = 70.funits;
}}
glyph("\u1c00") {{
{aligns(1)}
  when (ppem) {{
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }}
}}
glyph("\u1c0a") {{
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
{aligns(1, skip=((0, "Left"),))}
}}
glyph("\u1c02") {{
{aligns(1)}
}}
glyph("\u1c0d") {{
{aligns(1)}
}}
"""

BAMUM_SRC = f"""\
glyph("\ua6a0") {{
{aligns(1)}
}}
glyph("\ua6a1") {{
{aligns(1)}
}}
"""

H_SRC = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
         ' Baseline.AlignToGrid(); }\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')


def neighbours(u):
    x, y = u % W, u // W
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        vx, vy = x + dx, y + dy
        if 0 <= vx < W and 0 <= vy < H:
            yield vy * W + vx


def main():
    for label, font in (("LiberationMono", LIB_MONO),
                        ("NotoSansLepcha", LEPCHA),
                        ("NotoSansBamum", BAMUM)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent A* cross-check (same scan/tie-break as
    # the TrueSharp source), plus heapq Dijkstra for the
    # optimum and its expanded count.
    def heur(n):
        return abs(n % W - GOAL % W) + abs(n // W - GOAL // W)
    g = [999] * 35
    came = [-1] * 35
    state = [0] * 35
    g[START] = 0
    state[START] = 1
    expanded = 0
    while True:
        cand = [n for n in range(35) if state[n] == 1]
        if not cand:
            break
        u = min(cand, key=lambda n: (g[n] + heur(n), n))
        state[u] = 2
        expanded += 1
        if u == GOAL:
            break
        for v in neighbours(u):
            if state[v] != 2 and g[u] + COST[v] < g[v]:
                g[v] = g[u] + COST[v]
                came[v] = u
                state[v] = 1
    path = []
    n = GOAL
    while n >= 0:
        path.append(n)
        n = came[n]
    path.reverse()
    dist = {START: 0}
    pq = [(0, START)]
    dij_expanded = 0
    while pq:
        d, u = heapq.heappop(pq)
        if d != dist.get(u):
            continue
        dij_expanded += 1
        if u == GOAL:
            break
        for v in neighbours(u):
            nd = d + COST[v]
            if nd < dist.get(v, 999):
                dist[v] = nd
                heapq.heappush(pq, (nd, v))
    check("astar simulation: path, cost, expanded vs dijkstra",
          path == [14, 15, 16, 17, 24, 25, 26, 19, 20]
          and g[GOAL] == 8 and expanded == 12
          and dist[GOAL] == 8 and dij_expanded == 24
          and sum(p * (i + 1) for i, p in enumerate(path))
          == 944,
          f"{path} cost={g[GOAL]} expanded={expanded}"
          f"/{dij_expanded}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: A* ---------------
        astar_src = src("astar.tsharp", ASTAR)
        rc, out, err = run(["--no-config", astar_src,
                            "--outline-font", str(LIB_MONO),
                            "-o", str(tmp / "astar.ttf")])
        check("astar standalone (Liberation Mono J)",
              rc == 0 and (tmp / "astar.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "astar.ttf"))
            check("astar glyphs + instructions + prep",
                  f.getGlyphOrder() == [".notdef", "J", "space"]
                  and instr(f, "J") == 104
                  and len(f["prep"].program.bytecode) == 1697
                  and (tmp / "astar.ttf").stat().st_size
                  == 6316,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "astar.ttf").read_bytes()).hexdigest()
            check("astar bytes unchanged from baseline",
                  got == "17546f7a92b3e4b01062be458f32da14"
                         "e3d2bc338a4b277216f7c0f2668e2157",
                  got[:16])

        # --- 2. Hinting: lepcha letters ----------------
        lep = src("lepcha.tsharp", LEPCHA_SRC)
        rc, out, err = run(["--no-config", lep,
                            "--input-font", str(LEPCHA),
                            "-o", str(tmp / "lepcha.ttf")])
        check("hinting lepcha (Noto Sans Lepcha)",
              rc == 0 and (tmp / "lepcha.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(LEPCHA))
            after = TTFont(str(tmp / "lepcha.ttf"))
            check("lepcha cvt created, instructions added",
                  "cvt " not in before and "fpgm" not in before
                  and "prep" not in before
                  and list(after["cvt "].values) == [70]
                  and "fpgm" not in after
                  and "prep" not in after
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 141
                  and [instr(before, g) for g in
                       ("uni1C00", "uni1C0A", "uni1C02",
                        "uni1C0D")]
                  == [0, 0, 0, 0]
                  and [instr(after, g) for g in
                       ("uni1C00", "uni1C0A", "uni1C02",
                        "uni1C0D")]
                  == [169, 76, 55, 55]
                  and (tmp / "lepcha.ttf").stat().st_size
                  == 24832)
            got = hashlib.sha256(
                (tmp / "lepcha.ttf").read_bytes()).hexdigest()
            check("lepcha bytes unchanged from baseline",
                  got == "6cb8955d236192f857a4176dbadc8ee22"
                         "6083244b4f6de6ea81e0cc22c38723b",
                  got[:16])

        # Post names resolve as written (no fix needed).
        p = src("probe.tsharp",
                'glyph("uni1C00") {\n' + aligns(1) + "\n}\n"
                'glyph("uni1C0A") {\n' + aligns(1) + "\n}\n"
                'glyph("uni1C02") {\n' + aligns(1) + "\n}\n"
                'glyph("uni1C0D") {\n' + aligns(1) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(LEPCHA)])
        check("uni1C00/uni1C0A/uni1C02/uni1C0D resolve",
              rc == 0, (out + err)[:160])
        p = src("probe.tsharp",
                'glyph("uniA6A0") {\n' + aligns(1) + "\n}\n"
                'glyph("uniA6A1") {\n' + aligns(1) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(BAMUM)])
        check("uniA6A0/uniA6A1 post names resolve",
              rc == 0, (out + err)[:160])

        # --- 3. Modify Noto Sans Bamum a/ka ------------
        mod = src("modify.tsharp", BAMUM_SRC)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(BAMUM), "-o",
                            str(tmp / "modified.ttf")])
        check("modify Noto Sans Bamum a+ka",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(BAMUM))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify appended instructions, kept glyphs",
                  instr(before, "uniA6A0") == 51
                  and instr(after, "uniA6A0") == 106
                  and instr(before, "uniA6A1") == 35
                  and instr(after, "uniA6A1") == 90
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 662
                  and list(after["cvt "].values)
                  == list(before["cvt "].values)
                  and (tmp / "modified.ttf").stat().st_size
                  == 228064)
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "f64aafbebd14b2e6145ce9d0774ad2bf8"
                         "15633c36ebcb9a95ea61e0a2c868717",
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
        for t in ("astar", "a_star", "heuristic",
                  "open_list", "closed_list",
                  "priority_queue", "grid",
                  "pathfinding", "manhattan"):
            diag(f"TH001 {t} decl explained",
                 f"{t} x;\n" + H_SRC,
                 f"`{t}` 型はありません。"
                 "A*探索型自体が無く")
        for t in ("astar", "heuristic", "open_list",
                  "closed_list", "grid", "cost"):
            diag(f"TH051 var {t} explained",
                 f"prep {{ var x: {t} = 0; }}\n" + H_SRC,
                 f"`{t}` 型はありません。"
                 "地形コスト・gスコア",
                 absent="もしかして")
        for fn in ("astar", "a_star", "heuristic",
                   "manhattan", "find_path"):
            diag(f"TH057 {fn} explained",
                 f"prep {{ var x: int = {fn}(1); }}\n" + H_SRC,
                 f"組み込み関数 `{fn}` はありません。"
                 "A*探索は while")
        for field in ("astar", "heuristic", "open_list",
                      "closed_list", "g_score", "f_score",
                      "came_from", "expanded"):
            diag(f"TH059 {field} is tape elements",
                 "tape<int, 35> grid;\n"
                 f"prep {{ var x: int = grid.{field}; }}\n"
                 + H_SRC,
                 f"tape に `.{field}` フィールドはありません"
                 "（A*探索・",
                 absent="もしかして")
        for sel in ("Lepcha", "Ka", "Kla", "Kha", "Ga",
                    "Gla", "Nga", "Ca", "Cha", "Ja",
                    "Nya", "Ta", "Tha", "Da", "Na",
                    "Pa", "Pla", "Pha", "Fa", "Fla",
                    "Ba", "Bla", "Ma", "Mla", "Tsa",
                    "Tsha", "Dza", "Ya", "Ra", "La",
                    "Ha", "Hla", "Va", "Sa", "Sha",
                    "Wa", "A", "Vowel", "Sign",
                    "Subjoined"):
            diag(f"TH004 lepcha {sel} is contours",
                 f'glyph("\u1c00") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "Lepcha文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        for sel in ("Bamum", "A", "Ka", "U", "Ku", "Ee",
                    "Ree", "Tae", "O", "Nyi", "I",
                    "La", "Pa", "Rii", "M", "Njaem",
                    "Samba", "Koghom", "Koqndon",
                    "Njaemli"):
            diag(f"TH004 bamum {sel} is contours",
                 f'glyph("\ua6a0") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "Bamum文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        # Shared names still resolve by the glyph line:
        # Batak Ha, Rejang La, Cherokee A, Brahmi Ka and
        # Osage Ha unchanged.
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
        diag("TH004 brahmi Ka unchanged",
             'glyph("\U00011013") { Ka.AlignToGrid(); '
             + ONE + " }\n",
             "`Ka` セレクタはありません。"
             "Brahmi文字は文字名では選べず",
             args=outline)
        diag("TH004 osage Ha unchanged",
             'glyph("\U000104b9") { Ha.AlignToGrid(); '
             + ONE + " }\n",
             "`Ha` セレクタはありません。"
             "Osage文字は文字名では選べず",
             args=outline)
        for name, char, post in (
                ("lepcha-ka", "\u1c00", "uni1C00"),
                ("lepcha-ta", "\u1c0a", "uni1C0A"),
                ("lepcha-kha", "\u1c02", "uni1C02"),
                ("lepcha-na", "\u1c0d", "uni1C0D"),
                ("lepcha-a", "\u1c23", "uni1C23"),
                ("lepcha-subjoined-ya",
                 "\u1c24", "uni1C24"),
                ("lepcha-vowel-sign-aa",
                 "\u1c26", "uni1C26"),
                ("lepcha-digit-zero",
                 "\u1c40", "uni1C40"),
                ("bamum-a", "\ua6a0", "uniA6A0"),
                ("bamum-ka", "\ua6a1", "uniA6A1"),
                ("bamum-koghom", "\ua6ef", "uniA6EF"),
                ("bamum-combining-mark-koqndon",
                 "\ua6f0", "uniA6F0")):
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
