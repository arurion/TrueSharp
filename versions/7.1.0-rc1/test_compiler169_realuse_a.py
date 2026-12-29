#!/usr/bin/env python3
"""compiler169 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on examples
different from compiler130-168 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck, Langton's ant, Minsky
machine, abelian sandpile, busy beaver, Tower of Hanoi,
Josephus, KMP, Dijkstra, knapsack, BFS maze, Kruskal,
Levenshtein, Mandelbrot, 8-queens, perceptron, Huffman,
CRC-16, toy RSA, xorshift shuffle, quicksort, heapsort,
mergesort, radix sort, Floyd-Warshall, sieve, Sobel
convolution, Base64, run-length encoding, LEB128,
UTF-8, Hamming(7,4), Kahn topological sort, LIS,
max flow):

1. Turing-complete play: Bellman-Ford shortest paths on
   a 5-node, 10-edge directed graph with negative edges
   (weights 6/7/8/5/-4/-3/9/-2/2/7) in tape<int, 10>
   edge tapes plus a tape<int, 5> distance tape:
   distances 0/2/7/4/-2, 7 relaxations, 40 edge scans,
   weighted checksum 31, no negative cycle, verified
   against an independent Python Bellman-Ford simulation
   and a brute-force enumeration of all simple paths
   (while loops, no recursion).  Outline borrowed from
   Liberation Mono Regular (UPEM 2048) glyph V
   (1 contour; every UPEM 2048 outline font on this
   machine has been used by compiler130-168, so the
   file is reused with a glyph and role not used
   before).
2. Easier hinting: Batak letters a/ha/pa/ba in Noto
   Sans Batak Regular (UPEM 1000, 66 glyphs, no
   cvt/fpgm/prep/instructions at all initially;
   contours 1/1/1/2), ppem bands on a, a stem token
   65.funits on ha (VerticalPair.Leftmost.Width), via
   Modify keep-append.  A cvt holding just [65] is
   created; still no fpgm/prep.  That file had not
   been used before (checked against compiler130-168
   tests and reports).
3. Modifying an existing font: Noto Sans Ol Chiki
   Regular (UPEM 1000, 55 glyphs, already hinted with
   cvt/fpgm/prep) glyphs uni1C5A (letter la, 2
   contours, 70->131 bytes) and uni1C5C (letter ag, 1
   contour, 80->135 bytes), keep-append; glyph count
   and cvt unchanged.  That file had not been used
   before.

Friction found was diagnostic, not semantic.  Probing the
natural next spellings showed bare/generic diagnostics
for: bellman_ford/shortest_path/negative_cycle/
relaxation/distances/edge_weight/weighted_graph
declarations (bare TH001; distance/graph/predecessor
already explain themselves), bellman_ford/
shortest_path/negative_cycle/weight as var types (bare
TH051), bellman_ford/relax_edges/negative_cycle/
dijkstra builtins (bare TH057; shortest_path/relax
already explain themselves in the Floyd context), tape
fields distances/negative_cycle/shortest_path/relax
(bare TH059), Batak letter selectors and Ol Chiki
letter/digit selectors (generic TH004; the letter names
are shared with other scripts or plain English, so the
glyph range on the line decides), and
glyph("batak-a"/"ol-chiki-la") etc. (generic TH071).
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
IPA_P = Path("/usr/share/fonts/opentype/ipafont-gothic/ipagp.ttf")
BATAK = Path("/usr/share/fonts/truetype/noto/"
             "NotoSansBatak-Regular.ttf")
OLCHIKI = Path("/usr/share/fonts/truetype/noto/"
               "NotoSansOlChiki-Regular.ttf")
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


EDGES = [(0, 1, 6), (0, 2, 7), (1, 2, 8), (1, 3, 5),
         (1, 4, -4), (2, 3, -3), (2, 4, 9), (3, 1, -2),
         (4, 0, 2), (4, 3, 7)]
INIT = "\n  ".join(f"eu[{i}] = {u}; ev[{i}] = {v}; "
                   f"ew[{i}] = {w};"
                   for i, (u, v, w) in enumerate(EDGES))
BF = f"""\
tape<int, 10> eu;
tape<int, 10> ev;
tape<int, 10> ew;
tape<int, 5> dist;
tape<int, 5> stats;
prep {{
  {INIT}
  var i: int = 0;
  while (i < 5) {{ dist[i] = 1000000; i = i + 1; }}
  dist[0] = 0;
  var relax: int = 0; var scans: int = 0;
  var round: int = 0;
  while (round < 4) {{
    var e: int = 0;
    while (e < 10) {{
      scans = scans + 1;
      if (dist[eu[e]] + ew[e] < dist[ev[e]]) {{
        dist[ev[e]] = dist[eu[e]] + ew[e];
        relax = relax + 1;
      }}
      e = e + 1;
    }}
    round = round + 1;
  }}
  var neg: int = 0; var e2: int = 0;
  while (e2 < 10) {{
    if (dist[eu[e2]] + ew[e2] < dist[ev[e2]]) {{ neg = 1; }}
    e2 = e2 + 1;
  }}
  var checksum: int = 0; var k: int = 0;
  while (k < 5) {{
    checksum = checksum + dist[k] * (k + 1); k = k + 1;
  }}
  stats[0] = dist[4]; stats[1] = relax; stats[2] = scans;
  stats[3] = checksum; stats[4] = neg;
}}
glyph("V") {{
""" + aligns(1) + """
  compute {
    Contour[0].Extremes.Left.ShiftX(cast<px>(stats[0] + 4));
  }
}
glyph("space") {}
"""

BATAK_SRC = f"""\
tokens {{
  val stem = 65.funits;
}}
glyph("\u1bc0") {{
{aligns(1)}
  when (ppem) {{
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }}
}}
glyph("\u1bc2") {{
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
{aligns(1, skip=((0, "Left"),))}
}}
glyph("\u1bc7") {{
{aligns(1)}
}}
glyph("\u1bc5") {{
{aligns(2)}
}}
"""

OL_SRC = f"""\
glyph("\u1c5a") {{
{aligns(2)}
}}
glyph("\u1c5c") {{
{aligns(1)}
}}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')


def main():
    for label, font in (("LiberationMono", LIB_MONO),
                        ("NotoSansBatak", BATAK),
                        ("NotoSansOlChiki", OLCHIKI)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent Bellman-Ford cross-check (same edge
    # order), plus brute-force simple-path enumeration.
    dist = [10 ** 9] * 5
    dist[0] = 0
    relax = scans = 0
    for _ in range(4):
        for u, v, w in EDGES:
            scans += 1
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                relax += 1
    neg = any(dist[u] + w < dist[v] for u, v, w in EDGES)
    best = {0: 0}

    def dfs(u, seen, cost):
        for a, v, w in EDGES:
            if a == u and v not in seen:
                if v not in best or cost + w < best[v]:
                    best[v] = cost + w
                dfs(v, seen | {v}, cost + w)

    dfs(0, {0}, 0)
    check("bellman-ford simulation: dist, relax, paths",
          dist == [0, 2, 7, 4, -2] and relax == 7
          and scans == 40 and not neg
          and [best[i] for i in range(5)] == dist
          and sum(d * (i + 1) for i, d in enumerate(dist))
          == 31,
          f"{dist} relax={relax}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: Bellman-Ford -----
        bf_src = src("bf.tsharp", BF)
        rc, out, err = run(["--no-config", bf_src,
                            "--outline-font", str(LIB_MONO),
                            "-o", str(tmp / "bf.ttf")])
        check("bellman-ford standalone (Liberation Mono V)",
              rc == 0 and (tmp / "bf.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "bf.ttf"))
            check("bellman-ford glyphs + instructions + prep",
                  f.getGlyphOrder() == [".notdef", "V", "space"]
                  and instr(f, "V") == 104
                  and len(f["prep"].program.bytecode) == 1223
                  and (tmp / "bf.ttf").stat().st_size
                  == 2300,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "bf.ttf").read_bytes()).hexdigest()
            check("bellman-ford bytes unchanged from baseline",
                  got == "279853947415bc6d9790ff3d5be3b901"
                         "4ef5c028f82e47c14c5f35fc86a54a79",
                  got[:16])

        # --- 2. Hinting: batak letters -----------------
        bat = src("batak.tsharp", BATAK_SRC)
        rc, out, err = run(["--no-config", bat,
                            "--input-font", str(BATAK),
                            "-o", str(tmp / "batak.ttf")])
        check("hinting batak (Noto Sans Batak)",
              rc == 0 and (tmp / "batak.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(BATAK))
            after = TTFont(str(tmp / "batak.ttf"))
            check("batak cvt created, instructions added",
                  "cvt " not in before and "fpgm" not in before
                  and "prep" not in before
                  and list(after["cvt "].values) == [65]
                  and "fpgm" not in after
                  and "prep" not in after
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 66
                  and [instr(before, g) for g in
                       ("uni1BC0", "uni1BC2", "uni1BC7",
                        "uni1BC5")]
                  == [0, 0, 0, 0]
                  and [instr(after, g) for g in
                       ("uni1BC0", "uni1BC2", "uni1BC7",
                        "uni1BC5")]
                  == [169, 76, 55, 61]
                  and (tmp / "batak.ttf").stat().st_size
                  == 15484)
            got = hashlib.sha256(
                (tmp / "batak.ttf").read_bytes()).hexdigest()
            check("batak bytes unchanged from baseline",
                  got == "7c05957fc3ea1f2b183f49b017d86c0a"
                         "21a47202b0572bd4019275f646bd351f",
                  got[:16])

        # Post names resolve as written (no fix needed).
        p = src("probe.tsharp",
                'glyph("uni1BC0") {\n' + aligns(1) + "\n}\n"
                'glyph("uni1BC2") {\n' + aligns(1) + "\n}\n"
                'glyph("uni1BC7") {\n' + aligns(1) + "\n}\n"
                'glyph("uni1BC5") {\n' + aligns(2) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(BATAK)])
        check("uni1BC0/uni1BC2/uni1BC7/uni1BC5 resolve",
              rc == 0, (out + err)[:160])
        p = src("probe.tsharp",
                'glyph("uni1C5A") {\n' + aligns(2) + "\n}\n"
                'glyph("uni1C5C") {\n' + aligns(1) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(OLCHIKI)])
        check("uni1C5A/uni1C5C post names resolve",
              rc == 0, (out + err)[:160])

        # --- 3. Modify Noto Sans Ol Chiki la/ag --------
        mod = src("modify.tsharp", OL_SRC)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(OLCHIKI), "-o",
                            str(tmp / "modified.ttf")])
        check("modify Noto Sans Ol Chiki la+ag",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(OLCHIKI))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify appended instructions, kept glyphs",
                  instr(before, "uni1C5A") == 70
                  and instr(after, "uni1C5A") == 131
                  and instr(before, "uni1C5C") == 80
                  and instr(after, "uni1C5C") == 135
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 55
                  and list(after["cvt "].values)
                  == list(before["cvt "].values)
                  and (tmp / "modified.ttf").stat().st_size
                  == 15232)
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "44240300aabbf93237a8ebaa8bbdd8cba"
                         "41633212227af552c73fc49a14555ed",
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
        for t in ("bellman_ford", "shortest_path",
                  "negative_cycle", "relaxation",
                  "distances", "edge_weight",
                  "weighted_graph"):
            diag(f"TH001 {t} decl explained",
                 f"{t} x;\n" + H,
                 f"`{t}` 型はありません。"
                 "最短路型自体が無く")
        for t in ("bellman_ford", "shortest_path",
                  "negative_cycle", "weight"):
            diag(f"TH051 var {t} explained",
                 f"prep {{ var x: {t} = 0; }}\n" + H,
                 f"`{t}` 型はありません。"
                 "距離・辺の端点・重みは",
                 absent="もしかして")
        for fn in ("bellman_ford", "relax_edges",
                   "negative_cycle", "dijkstra"):
            diag(f"TH057 {fn} explained",
                 f"prep {{ var x: int = {fn}(1); }}\n" + H,
                 f"組み込み関数 `{fn}` はありません。"
                 "最短路は while")
        for field in ("distances", "negative_cycle",
                      "shortest_path", "relax"):
            diag(f"TH059 {field} is tape elements",
                 "tape<int, 5> dist;\n"
                 f"prep {{ var x: int = dist.{field}; }}\n" + H,
                 f"tape に `.{field}` フィールドはありません"
                 "（最短路・",
                 absent="もしかして")
        for sel in ("Batak", "A", "Ha", "Ba", "Pa", "Na",
                    "Wa", "Ga", "Ja", "Da", "Ra", "Ma",
                    "Ta", "Sa", "Ya", "Nga", "La", "Nya",
                    "Ca", "Nda", "Mba", "I", "U",
                    "Simalungun", "Mandailing", "Karo",
                    "Pakpak", "VowelSign", "Pangolat",
                    "Bindu"):
            diag(f"TH004 batak {sel} is contours",
                 f'glyph("\u1bc0") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "Batak文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        # (At already gets its own specific guidance
        # from an earlier block, so it is not pinned here.)
        for sel in ("OlChiki", "Ol", "Chiki", "La",
                    "Ag", "Ang", "Al", "Laa", "Aak", "Aaj",
                    "Aam", "Aaw", "Li", "Is", "Ih", "Iny",
                    "Ir", "Lu", "Uc", "Ud", "Unn", "Uy",
                    "Le", "Ep", "Edd", "En", "Err", "Lo",
                    "Ott", "Ob", "Ov", "Oh", "Digit",
                    "Zero", "One", "Mucaad", "Ttuddag"):
            diag(f"TH004 ol chiki {sel} is contours",
                 f'glyph("\u1c5a") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "Ol Chiki文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        # Shared names still resolve by the glyph line:
        # Rejang La and Cherokee A unchanged.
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
                ("batak-a", "\u1bc0", "uni1BC0"),
                ("batak-ha", "\u1bc2", "uni1BC2"),
                ("batak-ba", "\u1bc5", "uni1BC5"),
                ("batak-pa", "\u1bc7", "uni1BC7"),
                ("batak-na", "\u1bc9", "uni1BC9"),
                ("batak-wa", "\u1bcb", "uni1BCB"),
                ("batak-ga", "\u1bce", "uni1BCE"),
                ("batak-nga", "\u1bdd", "uni1BDD"),
                ("batak-nya", "\u1be0", "uni1BE0"),
                ("batak-mba", "\u1be3", "uni1BE3"),
                ("batak-vowel-sign-e",
                 "\u1be7", "uni1BE7"),
                ("batak-pangolat", "\u1bf2", "uni1BF2"),
                ("ol-chiki-la", "\u1c5a", "uni1C5A"),
                ("ol-chiki-at", "\u1c5b", "uni1C5B"),
                ("ol-chiki-ag", "\u1c5c", "uni1C5C"),
                ("ol-chiki-ang", "\u1c5d", "uni1C5D"),
                ("ol-chiki-laa", "\u1c5f", "uni1C5F"),
                ("ol-chiki-digit-zero",
                 "\u1c50", "uni1C50")):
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
