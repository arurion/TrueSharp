#!/usr/bin/env python3
"""compiler166 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on examples
different from compiler130-165 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck, Langton's ant, Minsky
machine, abelian sandpile, busy beaver, Tower of Hanoi,
Josephus, KMP, Dijkstra, knapsack, BFS maze, Kruskal,
Levenshtein, Mandelbrot, 8-queens, perceptron, Huffman,
CRC-16, toy RSA, xorshift shuffle, quicksort, heapsort,
mergesort, radix sort, Floyd-Warshall, sieve, Sobel
convolution, Base64, run-length encoding, LEB128,
UTF-8, Hamming(7,4)):

1. Turing-complete play: Kahn topological sort of a
   7-vertex DAG with 9 edges held as flattened
   (from, to) pairs in tape<int, 18>; indegrees
   [2, 1, 1, 0, 1, 2, 2] in tape<int, 7>, a queue tape
   with head/tail indices, order [3, 1, 4, 2, 0, 6, 5],
   weighted checksum 96 and packed order 3142065,
   verified against an independent Python simulation
   (while loops, no recursion).  Outline borrowed from
   Liberation Mono Regular (UPEM 2048) glyph !
   (2 contours; every UPEM 2048 outline font on this
   machine has been used by compiler130-165, so the
   file is reused with a glyph and role not used
   before -- it previously only supplied brackets for
   hinting in compiler141, @ for LEB128 in
   compiler163, # for UTF-8 in compiler164 and ? for
   Hamming in compiler165).
2. Easier hinting: Tagalog letters a/ba/u/ka in Noto
   Sans Tagalog Regular (UPEM 1000, 31 glyphs, no
   cvt/fpgm/prep/instructions at all initially;
   contours 1/2/1/1), ppem bands on a, a stem token
   70.funits on ba (VerticalPair.Leftmost.Width), via
   Modify keep-append.  A cvt holding just [70] is
   created; still no fpgm/prep.  That file had not
   been used before (checked against compiler130-165
   tests and reports).
3. Modifying an existing font: Noto Sans Tai Le
   Regular (UPEM 1000, 71 glyphs, already hinted with
   cvt/fpgm/prep) glyphs uni1950 (letter ka,
   1 contour, 41->96 bytes) and uni1951 (letter xa,
   2 contours, 171->232 bytes), keep-append; glyph
   count and cvt unchanged.  That file had not been
   used before.

Friction found was diagnostic, not semantic.  Probing the
natural next spellings showed bare/generic diagnostics
for: topological/toposort/topo_sort/dag/indegree/
vertices/kahn/dependency/dependencies/prerequisite/
prerequisites declarations (bare TH001;
vertex/adjacency/graph/node/edge already explained
themselves in the graph contexts), the same names as
var types (bare TH051), topological_sort/toposort/
topo_sort/kahn_sort/sort_topological/indegree_of/
is_dag/has_cycle/find_cycle/dependency_order/
topo_order builtins (bare TH057), tape fields
indegree/topo_order/topological_order/order/dag/
vertices/dependencies/prerequisites/visited/queue
(bare TH059), Tagalog/Virama/Ka/Nga/VowelSign and
TaiLe/Tai/Le/Ka/Xa/Tsa/Tha/Pha/Qa/Kha/Tsha/Tone
selectors (generic TH004; the letter names are shared
with other scripts or plain English, so the glyph
range on the line decides), and
glyph("tagalog-a"/"tagalog-ka"/"tai-le-ka"/
"tai-le-xa") (generic TH071).  Bare letter names are
not decoded in TH071.  These tests pin the
diag-catalog fixes; normal-input output bytes are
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
IPA_P = Path("/usr/share/fonts/opentype/ipafont-gothic/ipagp.ttf")
TAGALOG = Path("/usr/share/fonts/truetype/noto/"
               "NotoSansTagalog-Regular.ttf")
TAI_LE = Path("/usr/share/fonts/truetype/noto/"
              "NotoSansTaiLe-Regular.ttf")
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


TOPO = """\
tape<int, 18> edges;
tape<int, 7> indeg;
tape<int, 7> queue;
tape<int, 7> order;
tape<int, 4> stats;
prep {
  edges[0] = 3; edges[1] = 1; edges[2] = 3; edges[3] = 4;
  edges[4] = 1; edges[5] = 0; edges[6] = 1; edges[7] = 2;
  edges[8] = 4; edges[9] = 0; edges[10] = 4; edges[11] = 6;
  edges[12] = 0; edges[13] = 6; edges[14] = 2; edges[15] = 5;
  edges[16] = 6; edges[17] = 5;
  var e: int = 0;
  while (e < 9) {
    indeg[edges[e * 2 + 1]] = indeg[edges[e * 2 + 1]] + 1;
    e = e + 1;
  }
  var head: int = 0; var tail: int = 0; var v: int = 0;
  while (v < 7) {
    if (indeg[v] == 0) { queue[tail] = v; tail = tail + 1; }
    v = v + 1;
  }
  var done: int = 0;
  while (head < tail) {
    var u: int = queue[head]; head = head + 1;
    order[done] = u; done = done + 1;
    var k: int = 0;
    while (k < 9) {
      if (edges[k * 2] == u) {
        var w: int = edges[k * 2 + 1];
        indeg[w] = indeg[w] - 1;
        if (indeg[w] == 0) {
          queue[tail] = w; tail = tail + 1;
        }
      }
      k = k + 1;
    }
  }
  var checksum: int = 0; var i: int = 0;
  while (i < 7) {
    checksum = checksum + order[i] * (i + 1);
    i = i + 1;
  }
  stats[0] = done; stats[1] = checksum;
  stats[2] = order[0] * 1000000 + order[1] * 100000
    + order[2] * 10000 + order[3] * 1000
    + order[4] * 100 + order[5] * 10 + order[6];
  stats[3] = indeg[0] + indeg[1] + indeg[2] + indeg[3]
    + indeg[4] + indeg[5] + indeg[6];
}
glyph("!") {
""" + aligns(2) + """
  compute {
    Contour[0].Extremes.Left.ShiftX(cast<px>(stats[1] % 4));
  }
}
glyph("space") {}
"""

TAGALOG_SRC = f"""\
tokens {{
  val stem = 70.funits;
}}
glyph("\u1700") {{
{aligns(1)}
  when (ppem) {{
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }}
}}
glyph("\u170a") {{
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
{aligns(2, skip=((0, "Left"),))}
}}
glyph("\u1702") {{
{aligns(1)}
}}
glyph("\u1703") {{
{aligns(1)}
}}
"""

TAI_LE_SRC = f"""\
glyph("\u1950") {{
{aligns(1)}
}}
glyph("\u1951") {{
{aligns(2)}
}}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')


def main():
    for label, font in (("LiberationMono", LIB_MONO),
                        ("NotoSansTagalog", TAGALOG),
                        ("NotoSansTaiLe", TAI_LE)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent Kahn topological-sort cross-check.
    edges = [(3, 1), (3, 4), (1, 0), (1, 2), (4, 0),
             (4, 6), (0, 6), (2, 5), (6, 5)]
    indeg = [0] * 7
    for u, v in edges:
        indeg[v] += 1
    indeg0 = indeg[:]
    queue = [i for i in range(7) if indeg[i] == 0]
    order = []
    while queue:
        u = queue.pop(0)
        order.append(u)
        for a, b in edges:
            if a == u:
                indeg[b] -= 1
                if indeg[b] == 0:
                    queue.append(b)
    check("topo simulation: indegrees, order, checksum",
          indeg0 == [2, 1, 1, 0, 1, 2, 2]
          and order == [3, 1, 4, 2, 0, 6, 5]
          and indeg == [0] * 7
          and sum(v * (i + 1)
                  for i, v in enumerate(order)) == 96
          and int("".join(map(str, order))) == 3142065
          and all(order.index(a) < order.index(b)
                  for a, b in edges),
          f"{indeg0} {order}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: Kahn topo sort -----
        topo_src = src("topo.tsharp", TOPO)
        rc, out, err = run(["--no-config", topo_src,
                            "--outline-font", str(LIB_MONO),
                            "-o", str(tmp / "topo.ttf")])
        check("topo standalone (Liberation Mono !)",
              rc == 0 and (tmp / "topo.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "topo.ttf"))
            check("topo glyphs + instructions + prep",
                  f.getGlyphOrder() == [".notdef", "!", "space"]
                  and instr(f, "!") == 114
                  and len(f["prep"].program.bytecode) == 2000
                  and (tmp / "topo.ttf").stat().st_size
                  == 6200,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "topo.ttf").read_bytes()).hexdigest()
            check("topo bytes unchanged from baseline",
                  got == "923cc8c68a514c843debbb6ae6b682ee7"
                         "3a4dd7daf71c9d7d2e51559105fcf85",
                  got[:16])

        # --- 2. Hinting: tagalog letters -----------------
        tag = src("tagalog.tsharp", TAGALOG_SRC)
        rc, out, err = run(["--no-config", tag,
                            "--input-font", str(TAGALOG),
                            "-o", str(tmp / "tagalog.ttf")])
        check("hinting tagalog (Noto Sans Tagalog)",
              rc == 0 and (tmp / "tagalog.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(TAGALOG))
            after = TTFont(str(tmp / "tagalog.ttf"))
            check("tagalog cvt created, instructions added",
                  "cvt " not in before and "fpgm" not in before
                  and "prep" not in before
                  and list(after["cvt "].values) == [70]
                  and "fpgm" not in after
                  and "prep" not in after
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 31
                  and [instr(before, g) for g in
                       ("uni1700", "uni170A", "uni1702",
                        "uni1703")]
                  == [0, 0, 0, 0]
                  and [instr(after, g) for g in
                       ("uni1700", "uni170A", "uni1702",
                        "uni1703")]
                  == [169, 82, 55, 55]
                  and (tmp / "tagalog.ttf").stat().st_size
                  == 6988)
            got = hashlib.sha256(
                (tmp / "tagalog.ttf").read_bytes()).hexdigest()
            check("tagalog bytes unchanged from baseline",
                  got == "947579b3563b8fa9aebd50950eb8a7d4"
                         "b074a732496ab2f6d22220488d91efce",
                  got[:16])

        # Post names resolve as written (no fix needed).
        p = src("probe.tsharp",
                'glyph("uni1700") {\n' + aligns(1) + "\n}\n"
                'glyph("uni170A") {\n' + aligns(2) + "\n}\n"
                'glyph("uni1702") {\n' + aligns(1) + "\n}\n"
                'glyph("uni1703") {\n' + aligns(1) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(TAGALOG)])
        check("uni1700/uni170A/uni1702/uni1703 resolve",
              rc == 0, (out + err)[:160])
        p = src("probe.tsharp",
                'glyph("uni1950") {\n' + aligns(1) + "\n}\n"
                'glyph("uni1951") {\n' + aligns(2) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(TAI_LE)])
        check("uni1950/uni1951 post names resolve",
              rc == 0, (out + err)[:160])

        # --- 3. Modify Noto Sans Tai Le ka/xa ------------
        mod = src("modify.tsharp", TAI_LE_SRC)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(TAI_LE), "-o",
                            str(tmp / "modified.ttf")])
        check("modify Noto Sans Tai Le ka+xa",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(TAI_LE))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify appended instructions, kept glyphs",
                  instr(before, "uni1950") == 41
                  and instr(after, "uni1950") == 96
                  and instr(before, "uni1951") == 171
                  and instr(after, "uni1951") == 232
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 71
                  and list(after["cvt "].values)
                  == list(before["cvt "].values)
                  and (tmp / "modified.ttf").stat().st_size
                  == 19844)
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "46c534c5e03fd1ab14090afbfb0f462a"
                         "deb761e9f44dcf9770ac8e07a9a4b5dc",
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
        for t in ("topological", "toposort", "topo_sort",
                  "dag", "indegree", "vertices", "kahn",
                  "dependency", "dependencies",
                  "prerequisite", "prerequisites"):
            diag(f"TH001 {t} decl explained",
                 f"{t} x;\n" + H,
                 f"`{t}` 型はありません。"
                 "有向グラフ・依存関係型自体が無く")
        for t in ("topological", "toposort", "topo_sort",
                  "dag", "indegree", "vertices",
                  "dependency", "dependencies",
                  "prerequisite", "prerequisites",
                  "kahn"):
            diag(f"TH051 var {t} explained",
                 f"prep {{ var x: {t} = 0; }}\n" + H,
                 f"`{t}` 型はありません。"
                 "辺・入次数・順序・キューは",
                 absent="もしかして")
        for fn in ("topological_sort", "toposort",
                   "topo_sort", "kahn_sort",
                   "sort_topological", "indegree_of",
                   "is_dag", "has_cycle", "find_cycle",
                   "dependency_order", "topo_order"):
            diag(f"TH057 {fn} explained",
                 f"prep {{ var x: int = {fn}(1); }}\n" + H,
                 f"組み込み関数 `{fn}` はありません。"
                 "トポロジカルソートは while")
        for field in ("indegree", "topo_order",
                      "topological_order", "order", "dag",
                      "vertices", "dependencies",
                      "prerequisites", "visited",
                      "queue"):
            diag(f"TH059 {field} is tape elements",
                 "tape<int, 7> data;\n"
                 f"prep {{ var x: int = data.{field}; }}\n" + H,
                 f"tape に `.{field}` フィールドはありません"
                 "（有向グラフ・依存",
                 absent="もしかして")
        for sel in ("Tagalog", "Virama", "Ka", "Nga",
                    "Ta", "Pa", "Ba", "Ma", "Wa", "Sa",
                    "Ha", "VowelSign"):
            diag(f"TH004 tagalog {sel} is contours",
                 f'glyph("\u1700") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "Tagalog文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        for sel in ("TaiLe", "Tai", "Le", "Ka", "Xa",
                    "Tsa", "Tha", "Pha", "Qa", "Kha",
                    "Tsha", "Tone", "Ee", "Oo"):
            diag(f"TH004 tai le {sel} is contours",
                 f'glyph("\u1950") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "Tai Le文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        # Shared names still resolve by the glyph line:
        # Hanunoo Ka, Osmanya Ba and Buhid Ka unchanged.
        diag("TH004 hanunoo Ka unchanged",
             'glyph("\u1720") { Ka.AlignToGrid(); '
             + ONE + " }\n",
             "`Ka` セレクタはありません。"
             "Hanunoo文字は文字名では選べず",
             args=outline)
        diag("TH004 osmanya Ba unchanged",
             'glyph("\U00010480") { Ba.AlignToGrid(); '
             + ONE + " }\n",
             "`Ba` セレクタはありません。"
             "Osmanya文字は文字名では選べず",
             args=outline)
        diag("TH004 buhid Ka unchanged",
             'glyph("\u1740") { Ka.AlignToGrid(); '
             + ONE + " }\n",
             "`Ka` セレクタはありません。"
             "Buhid文字は文字名では選べず",
             args=outline)
        for name, char, post in (
                ("tagalog-a", "\u1700", "uni1700"),
                ("tagalog-i", "\u1701", "uni1701"),
                ("tagalog-ka", "\u1703", "uni1703"),
                ("tagalog-nga", "\u1705", "uni1705"),
                ("tagalog-ba", "\u170a", "uni170A"),
                ("tagalog-ha", "\u1711", "uni1711"),
                ("tagalog-vowel-sign-i",
                 "\u1712", "uni1712"),
                ("tagalog-sign-virama",
                 "\u1714", "uni1714"),
                ("tai-le-ka", "\u1950", "uni1950"),
                ("tai-le-xa", "\u1951", "uni1951"),
                ("tai-le-tsa", "\u1953", "uni1953"),
                ("tai-le-tha", "\u1957", "uni1957"),
                ("tai-le-pha", "\u195a", "uni195A"),
                ("tai-le-qa", "\u195f", "uni195F"),
                ("tai-le-aue", "\u196c", "uni196C"),
                ("tai-le-tone-2", "\u1970", "uni1970")):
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
