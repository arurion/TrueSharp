#!/usr/bin/env python3
"""compiler168 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on examples
different from compiler130-167 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck, Langton's ant, Minsky
machine, abelian sandpile, busy beaver, Tower of Hanoi,
Josephus, KMP, Dijkstra, knapsack, BFS maze, Kruskal,
Levenshtein, Mandelbrot, 8-queens, perceptron, Huffman,
CRC-16, toy RSA, xorshift shuffle, quicksort, heapsort,
mergesort, radix sort, Floyd-Warshall, sieve, Sobel
convolution, Base64, run-length encoding, LEB128,
UTF-8, Hamming(7,4), Kahn topological sort, LIS):

1. Turing-complete play: max flow by Edmonds-Karp on a
   6-node network (capacities 16/13/10/4/12/9/14/7/20/4)
   in tape<int, 36> capacity/flow matrices plus parent,
   queue and seen tapes: max flow 23, augmentations
   12+4+7, 132 edge scans, weighted flow checksum -575,
   verified against an independent Python Edmonds-Karp
   simulation and a brute-force min-cut enumeration
   (min cut 23, source side {0, 1, 2, 4}; while loops,
   no recursion).  Outline borrowed from Liberation
   Mono Regular (UPEM 2048) glyph * (1 contour; every
   UPEM 2048 outline font on this machine has been used
   by compiler130-167, so the file is reused with a
   glyph and role not used before).
2. Easier hinting: Rejang letters ka/na/ga/ta in Noto
   Sans Rejang Regular (UPEM 1000, 46 glyphs, no
   cvt/fpgm/prep/instructions at all initially;
   contours 1/1/1/2), ppem bands on ka, a stem token
   70.funits on na (VerticalPair.Leftmost.Width), via
   Modify keep-append.  A cvt holding just [70] is
   created; still no fpgm/prep.  That file had not
   been used before (checked against compiler130-167
   tests and reports).  Letter ba (1 contour) gave
   TH004 UndefinedSelector for VerticalPair, so the
   stem target is na.
3. Modifying an existing font: Noto Sans Vai Regular
   (UPEM 1000, 305 glyphs, already hinted with
   cvt/fpgm/prep) glyphs uA502 (syllable hee, 1
   contour, 72->127 bytes) and uA503 (syllable wee, 2
   contours, 135->196 bytes), keep-append; glyph count
   and cvt unchanged.  That file had not been used
   before.

Friction found was diagnostic, not semantic.  Probing the
natural next spellings showed bare/generic diagnostics
for: max_flow/flow/residual/capacity/network/source/
sink/augmenting_path/edmonds_karp/ford_fulkerson/
min_cut/bottleneck declarations (bare TH001),
max_flow/flow/residual/capacity/source/sink as var
types (bare TH051), max_flow/edmonds_karp/
ford_fulkerson/augment/min_cut/bfs builtins (bare
TH057), tape fields flow/residual/source/sink/
bottleneck/max_flow (bare TH059; .capacity already
explains itself as the tape-length guess and .parent
in the union-find context), Rejang/Ka/Ga/Nga/Ta/Da/Na/
Pa/Ba/Ma/Ca/Ja/Nya/Sa/Ra/La/Ya/Wa/Ha/Mba/Ngga/Nda/
VowelSign/Virama and Vai/Syllable/Ee/Hee/Wee/Pee/Bee/
Mbee/Kpee/Gbee/Fee/Vee/Tee/Dee/Ndee/See/Shee/Zee/Yee/
Jee/Gee/Lee/Ree/Dhee selectors (generic TH004,
Syllable on a Vai line even got the Cherokee guidance;
the letter names are shared with other scripts or plain
English, so the glyph range on the line decides), and
glyph("rejang-ka"/"vai-hee"/"vai-syllable-hee") etc.
(generic TH071).  Bare letter names are not decoded in
TH071.  These tests pin the diag-catalog fixes;
normal-input output bytes are unchanged (hashes compared
against the pre-edit baseline).  Not a GA/freeze/
completion declaration.
"""
from __future__ import annotations
import hashlib, itertools, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
LIB_MONO = Path("/usr/share/fonts/truetype/liberation/"
                "LiberationMono-Regular.ttf")
IPA_P = Path("/usr/share/fonts/opentype/ipafont-gothic/ipagp.ttf")
REJANG = Path("/usr/share/fonts/truetype/noto/"
              "NotoSansRejang-Regular.ttf")
VAI = Path("/usr/share/fonts/truetype/noto/"
           "NotoSansVai-Regular.ttf")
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


EDGES = [(0, 1, 16), (0, 2, 13), (1, 2, 10), (2, 1, 4),
         (1, 3, 12), (3, 2, 9), (2, 4, 14), (4, 3, 7),
         (3, 5, 20), (4, 5, 4)]
INIT = "\n  ".join(f"cap[{u * 6 + v}] = {c};"
                   for u, v, c in EDGES)
FLOW = f"""\
tape<int, 36> cap;
tape<int, 36> flow;
tape<int, 6> parent;
tape<int, 6> queue;
tape<int, 6> seen;
tape<int, 4> stats;
prep {{
  {INIT}
  var total: int = 0; var augs: int = 0;
  var scans: int = 0; var done: int = 0;
  while (done == 0) {{
    var i: int = 0;
    while (i < 6) {{
      parent[i] = 0 - 1; seen[i] = 0; i = i + 1;
    }}
    var qh: int = 0; var qt: int = 0;
    queue[qt] = 0; qt = qt + 1; seen[0] = 1;
    while (qh < qt) {{
      var u: int = queue[qh]; qh = qh + 1;
      var v: int = 0;
      while (v < 6) {{
        scans = scans + 1;
        if (seen[v] == 0
            && cap[u * 6 + v] - flow[u * 6 + v] > 0) {{
          seen[v] = 1; parent[v] = u;
          queue[qt] = v; qt = qt + 1;
        }}
        v = v + 1;
      }}
    }}
    if (parent[5] < 0) {{
      done = 1;
    }} else {{
      var bottle: int = 1000000; var cur: int = 5;
      while (cur != 0) {{
        var p: int = parent[cur];
        var resid: int = cap[p * 6 + cur]
                         - flow[p * 6 + cur];
        if (resid < bottle) {{ bottle = resid; }}
        cur = p;
      }}
      cur = 5;
      while (cur != 0) {{
        var p2: int = parent[cur];
        flow[p2 * 6 + cur] = flow[p2 * 6 + cur] + bottle;
        flow[cur * 6 + p2] = flow[cur * 6 + p2] - bottle;
        cur = p2;
      }}
      total = total + bottle; augs = augs + 1;
    }}
  }}
  var checksum: int = 0; var k: int = 0;
  while (k < 36) {{
    checksum = checksum + flow[k] * (k + 1); k = k + 1;
  }}
  stats[0] = total; stats[1] = augs;
  stats[2] = scans; stats[3] = checksum;
}}
glyph("*") {{
""" + aligns(1) + """
  compute {
    Contour[0].Extremes.Left.ShiftX(cast<px>(stats[0] % 4));
  }
}
glyph("space") {}
"""

REJANG_SRC = f"""\
tokens {{
  val stem = 70.funits;
}}
glyph("\ua930") {{
{aligns(1)}
  when (ppem) {{
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }}
}}
glyph("\ua935") {{
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
{aligns(1, skip=((0, "Left"),))}
}}
glyph("\ua931") {{
{aligns(1)}
}}
glyph("\ua933") {{
{aligns(2)}
}}
"""

VAI_SRC = f"""\
glyph("\ua502") {{
{aligns(1)}
}}
glyph("\ua503") {{
{aligns(2)}
}}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')


def main():
    for label, font in (("LiberationMono", LIB_MONO),
                        ("NotoSansRejang", REJANG),
                        ("NotoSansVai", VAI)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent max-flow cross-check (Edmonds-Karp in
    # the same scan order, plus brute-force min cut).
    cap = [[0] * 6 for _ in range(6)]
    flow = [[0] * 6 for _ in range(6)]
    for u, v, c in EDGES:
        cap[u][v] = c
    total = augs = scans = 0
    bottles = []
    while True:
        parent = [-1] * 6
        seen = [0] * 6
        queue = [0]
        seen[0] = 1
        qh = 0
        while qh < len(queue):
            u = queue[qh]
            qh += 1
            for v in range(6):
                scans += 1
                if not seen[v] and cap[u][v] - flow[u][v] > 0:
                    seen[v] = 1
                    parent[v] = u
                    queue.append(v)
        if parent[5] < 0:
            break
        bottle = 10 ** 6
        cur = 5
        path = []
        while cur != 0:
            p = parent[cur]
            path.append((p, cur))
            bottle = min(bottle, cap[p][cur] - flow[p][cur])
            cur = p
        for p, cur in path:
            flow[p][cur] += bottle
            flow[cur][p] -= bottle
        bottles.append(bottle)
        total += bottle
        augs += 1
    mincut = min(
        sum(cap[u][v] for u in side for v in range(6)
            if v not in side)
        for r in range(5)
        for rest in itertools.combinations(range(1, 5), r)
        for side in [set(rest) | {0}])
    check("max flow simulation: total, bottles, min cut",
          total == 23 and augs == 3 and scans == 132
          and bottles == [12, 4, 7] and mincut == 23
          and sum(flow[i][j] * (i * 6 + j + 1)
                  for i in range(6) for j in range(6))
          == -575
          and all(flow[i][j] == -flow[j][i]
                  for i in range(6) for j in range(6))
          and all(flow[i][j] <= cap[i][j]
                  for i in range(6) for j in range(6)),
          f"{total} {bottles} cut={mincut}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: Edmonds-Karp -------
        flow_src = src("flow.tsharp", FLOW)
        rc, out, err = run(["--no-config", flow_src,
                            "--outline-font", str(LIB_MONO),
                            "-o", str(tmp / "flow.ttf")])
        check("max flow standalone (Liberation Mono *)",
              rc == 0 and (tmp / "flow.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "flow.ttf"))
            check("max flow glyphs + instructions + prep",
                  f.getGlyphOrder() == [".notdef", "*", "space"]
                  and instr(f, "*") == 106
                  and len(f["prep"].program.bytecode) == 1790
                  and (tmp / "flow.ttf").stat().st_size
                  == 6024,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "flow.ttf").read_bytes()).hexdigest()
            check("max flow bytes unchanged from baseline",
                  got == "6bf92a88c4610b3a0c1945b4f42332f"
                         "fd760204387fd4cbd3fcab42049950b74",
                  got[:16])

        # --- 2. Hinting: rejang letters ------------------
        rej = src("rejang.tsharp", REJANG_SRC)
        rc, out, err = run(["--no-config", rej,
                            "--input-font", str(REJANG),
                            "-o", str(tmp / "rejang.ttf")])
        check("hinting rejang (Noto Sans Rejang)",
              rc == 0 and (tmp / "rejang.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(REJANG))
            after = TTFont(str(tmp / "rejang.ttf"))
            check("rejang cvt created, instructions added",
                  "cvt " not in before and "fpgm" not in before
                  and "prep" not in before
                  and list(after["cvt "].values) == [70]
                  and "fpgm" not in after
                  and "prep" not in after
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 46
                  and [instr(before, g) for g in
                       ("uniA930", "uniA935", "uniA931",
                        "uniA933")]
                  == [0, 0, 0, 0]
                  and [instr(after, g) for g in
                       ("uniA930", "uniA935", "uniA931",
                        "uniA933")]
                  == [169, 76, 55, 61]
                  and (tmp / "rejang.ttf").stat().st_size
                  == 7956)
            got = hashlib.sha256(
                (tmp / "rejang.ttf").read_bytes()).hexdigest()
            check("rejang bytes unchanged from baseline",
                  got == "8c96903dc006ff8df834ed6437e77e25"
                         "1df3da827627fe6b9c304f1932478a3f",
                  got[:16])

        # Post names resolve as written (no fix needed).
        p = src("probe.tsharp",
                'glyph("uniA930") {\n' + aligns(1) + "\n}\n"
                'glyph("uniA935") {\n' + aligns(1) + "\n}\n"
                'glyph("uniA931") {\n' + aligns(1) + "\n}\n"
                'glyph("uniA933") {\n' + aligns(2) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(REJANG)])
        check("uniA930/uniA935/uniA931/uniA933 resolve",
              rc == 0, (out + err)[:160])
        p = src("probe.tsharp",
                'glyph("uA502") {\n' + aligns(1) + "\n}\n"
                'glyph("uA503") {\n' + aligns(2) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(VAI)])
        check("uA502/uA503 post names resolve",
              rc == 0, (out + err)[:160])

        # --- 3. Modify Noto Sans Vai hee/wee -------------
        mod = src("modify.tsharp", VAI_SRC)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(VAI), "-o",
                            str(tmp / "modified.ttf")])
        check("modify Noto Sans Vai hee+wee",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(VAI))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify appended instructions, kept glyphs",
                  instr(before, "uA502") == 72
                  and instr(after, "uA502") == 127
                  and instr(before, "uA503") == 135
                  and instr(after, "uA503") == 196
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 305
                  and list(after["cvt "].values)
                  == list(before["cvt "].values)
                  and (tmp / "modified.ttf").stat().st_size
                  == 91524)
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "79e12a36e6584fb1ceec2c405ef79528"
                         "f703a09e51ad8fdc6edb7c7177053c03",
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
        for t in ("max_flow", "flow", "residual",
                  "capacity", "network", "source",
                  "sink", "augmenting_path",
                  "edmonds_karp", "ford_fulkerson",
                  "min_cut", "bottleneck"):
            diag(f"TH001 {t} decl explained",
                 f"{t} x;\n" + H,
                 f"`{t}` 型はありません。"
                 "ネットワークフロー型自体が無く")
        for t in ("max_flow", "flow", "residual",
                  "capacity", "source", "sink"):
            diag(f"TH051 var {t} explained",
                 f"prep {{ var x: {t} = 0; }}\n" + H,
                 f"`{t}` 型はありません。"
                 "容量・流量・親・キューは",
                 absent="もしかして")
        for fn in ("max_flow", "edmonds_karp",
                   "ford_fulkerson", "augment",
                   "min_cut", "bfs"):
            diag(f"TH057 {fn} explained",
                 f"prep {{ var x: int = {fn}(1); }}\n" + H,
                 f"組み込み関数 `{fn}` はありません。"
                 "最大フローは while")
        for field in ("flow", "residual", "source",
                      "sink", "bottleneck", "max_flow"):
            diag(f"TH059 {field} is tape elements",
                 "tape<int, 36> cap;\n"
                 f"prep {{ var x: int = cap.{field}; }}\n" + H,
                 f"tape に `.{field}` フィールドはありません"
                 "（ネットワークフロー・",
                 absent="もしかして")
        for sel in ("Rejang", "Ka", "Ga", "Nga",
                    "Ta", "Da", "Na", "Pa", "Ba", "Ma",
                    "Ca", "Ja", "Nya", "Sa", "Ra", "La",
                    "Ya", "Wa", "Ha", "Mba", "Ngga",
                    "Nda", "VowelSign", "Virama"):
            diag(f"TH004 rejang {sel} is contours",
                 f'glyph("\ua930") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "Rejang文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        for sel in ("Vai", "Syllable", "Ee", "Hee",
                    "Wee", "Pee", "Bee", "Mbee",
                    "Kpee", "Gbee", "Fee", "Vee",
                    "Tee", "Dee", "Ndee", "See",
                    "Shee", "Zee", "Yee", "Jee",
                    "Gee", "Lee", "Ree", "Dhee"):
            diag(f"TH004 vai {sel} is contours",
                 f'glyph("\ua502") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "Vai文字は音節名では選べず",
                 args=outline, absent="raw_pt(n)")
        # Shared names still resolve by the glyph line:
        # Cherokee Syllable and Tagbanwa Ka unchanged.
        diag("TH004 cherokee Syllable unchanged",
             'glyph("\u13a0") { Syllable.AlignToGrid(); '
             + ONE + " }\n",
             "`Syllable` セレクタはありません。"
             "チェロキー文字は音節名では選べず",
             args=outline)
        diag("TH004 tagbanwa Ka unchanged",
             'glyph("\u1760") { Ka.AlignToGrid(); '
             + ONE + " }\n",
             "`Ka` セレクタはありません。"
             "Tagbanwa文字は文字名では選べず",
             args=outline)
        for name, char, post in (
                ("rejang-ka", "\ua930", "uniA930"),
                ("rejang-ga", "\ua931", "uniA931"),
                ("rejang-nga", "\ua932", "uniA932"),
                ("rejang-ta", "\ua933", "uniA933"),
                ("rejang-na", "\ua935", "uniA935"),
                ("rejang-ba", "\ua937", "uniA937"),
                ("rejang-nya", "\ua93b", "uniA93B"),
                ("rejang-sa", "\ua93c", "uniA93C"),
                ("rejang-a", "\ua946", "uniA946"),
                ("rejang-vowel-sign-i",
                 "\ua947", "uniA947"),
                ("rejang-virama", "\ua953", "uniA953"),
                ("vai-ee", "\ua500", "uA500"),
                ("vai-hee", "\ua502", "uA502"),
                ("vai-wee", "\ua503", "uA503"),
                ("vai-bee", "\ua507", "uA507"),
                ("vai-syllable-ee", "\ua500", "uA500"),
                ("vai-syllable-hee", "\ua502", "uA502"),
                ("vai-syllable-wee", "\ua503", "uA503")):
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
