#!/usr/bin/env python3
"""compiler158 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on examples
different from compiler130-157 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck, Langton's ant, Minsky
machine, abelian sandpile, busy beaver, Tower of Hanoi,
Josephus, KMP, Dijkstra, knapsack, BFS maze, Kruskal,
Levenshtein, Mandelbrot, 8-queens, perceptron, Huffman,
CRC-16, toy RSA, xorshift shuffle, quicksort, heapsort,
mergesort, radix sort):

1. Turing-complete play: Floyd-Warshall all-pairs shortest
   paths (5 nodes, distance matrix flattened into one
   tape<int, 25>, triple while loop, no recursion) giving
   rows [0,3,4,6,9] / [3,0,1,3,6] / [4,1,0,2,5] /
   [6,3,2,0,3] / [9,6,5,3,0], 20 relaxations, distance
   sum 84, verified against an independent Python
   simulation (per-via-vertex intermediates pinned too).
   Outline borrowed from Liberation Sans Italic
   (UPEM 2048) glyph M (1 contour; that file was used
   before for lowercase a/t/s hinting and a K outline,
   not for an M outline).
2. Easier hinting: hatran letters aleph/beth/gimel/shin
   in Noto Sans Hatran Regular (UPEM 1000, 32 glyphs,
   no cvt/fpgm/prep/instructions at all initially;
   contours 1/1/1/2), ppem bands on aleph, a stem token
   70.funits on beth (VerticalPair.Leftmost.Width;
   gimel has no vertical pair), via Modify keep-append.
   A cvt holding just [70] is created; still no
   fpgm/prep.  That file had not been used before.
3. Modifying an existing font: Noto Sans Mandaic
   Regular (UPEM 1000, 132 glyphs, already hinted with
   cvt/fpgm/prep) glyphs uni0840 (letter halqa,
   2 contours, 49->110 bytes) and uni0841 (letter ab,
   1 contour, 58->113 bytes), keep-append; glyph count
   unchanged.  That file had not been used before.

Friction found was diagnostic, not semantic.  Probing the
natural next spellings showed bare/generic diagnostics
for: floyd/warshall/graph/distance/vertex/edge/path/
adjacency/relax declarations (bare TH001; matrix already
explained tape), the same names as var types (bare
TH051), floyd_warshall/shortest_path/all_pairs/relax/
distance builtins (bare TH057), tape fields dist/path/
vertex/edge/matrix/graph/prev (bare TH059; .distance and
.next already explained themselves in other contexts),
Hatran/Aleph/DalethResh/Zayn/Ayn/NumberFive and
Mandaic/Halqa/Ab/Ushenna/Dushenna/AffricationMark/Ain
selectors (sent to raw_pt; the generic letter names are
shared with Imperial Aramaic/Palmyrene/Nabataean/
Ugaritic/Hebrew, so the glyph range on the line
decides), and glyph("hatran-aleph"/"hatran-daleth-resh"/
"hatran-number-five"/"mandaic-halqa"/"mandaic-ab"/
"mandaic-ushenna"/"mandaic-affrication-mark") (generic
TH071).  Bare letter names are not decoded in TH071.
These tests pin the diag-catalog fixes; normal-input
output bytes are unchanged (hashes compared against the
pre-edit baseline).  Not a GA/freeze/completion
declaration.
"""
from __future__ import annotations
import hashlib, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
SANS_I = Path("/usr/share/fonts/truetype/liberation/"
              "LiberationSans-Italic.ttf")
IPA_P = Path("/usr/share/fonts/opentype/ipafont-gothic/ipagp.ttf")
HATRAN = Path("/usr/share/fonts/truetype/noto/"
              "NotoSansHatran-Regular.ttf")
MANDAIC = Path("/usr/share/fonts/truetype/noto/"
               "NotoSansMandaic-Regular.ttf")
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


FLOYD = """\
// Floyd-Warshall all-pairs, 5 nodes, flattened 5x5 tape.
tape<int, 25> d;
tape<int, 4> stats;
prep {
  var i: int = 0;
  while (i < 25) { d[i] = 999; i = i + 1; }
  i = 0;
  while (i < 5) { d[i * 5 + i] = 0; i = i + 1; }
  d[0 * 5 + 1] = 3; d[1 * 5 + 0] = 3;
  d[0 * 5 + 2] = 8; d[2 * 5 + 0] = 8;
  d[1 * 5 + 2] = 1; d[2 * 5 + 1] = 1;
  d[1 * 5 + 3] = 4; d[3 * 5 + 1] = 4;
  d[2 * 5 + 3] = 2; d[3 * 5 + 2] = 2;
  d[2 * 5 + 4] = 7; d[4 * 5 + 2] = 7;
  d[3 * 5 + 4] = 3; d[4 * 5 + 3] = 3;
  d[0 * 5 + 4] = 12; d[4 * 5 + 0] = 12;
  var relax: int = 0;
  var k: int = 0;
  while (k < 5) {
    var a: int = 0;
    while (a < 5) {
      var b: int = 0;
      while (b < 5) {
        var via: int = d[a * 5 + k] + d[k * 5 + b];
        if (via < d[a * 5 + b]) {
          d[a * 5 + b] = via;
          relax = relax + 1;
        }
        b = b + 1;
      }
      a = a + 1;
    }
    k = k + 1;
  }
  var total: int = 0;
  i = 0;
  while (i < 25) { total = total + d[i]; i = i + 1; }
  stats[0] = relax; stats[1] = total;
  stats[2] = d[0 * 5 + 4]; stats[3] = d[2 * 5 + 4];
}
glyph("M") {
""" + aligns(1) + """
  compute {
    Contour[0].Extremes.Left.ShiftX(cast<px>(stats[0] % 4));
  }
}
glyph("space") {}
"""

HATRAN_SRC = f"""\
tokens {{
  val stem = 70.funits;
}}
glyph("\U000108e0") {{
{aligns(1)}
  when (ppem) {{
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }}
}}
glyph("\U000108e1") {{
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
{aligns(1, skip=((0, "Left"),))}
}}
glyph("\U000108e2") {{
{aligns(1)}
}}
glyph("\U000108f4") {{
{aligns(2)}
}}
"""

MANDAIC_SRC = f"""\
glyph("\u0840") {{
{aligns(2)}
}}
glyph("\u0841") {{
{aligns(1)}
}}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')


def main():
    for label, font in (("LiberationSansItalic", SANS_I),
                        ("NotoSansHatran", HATRAN),
                        ("NotoSansMandaic", MANDAIC)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent Floyd-Warshall cross-check.
    INF, n = 999, 5
    d = [[INF] * n for _ in range(n)]
    for i in range(n):
        d[i][i] = 0
    for u, v, w in ((0, 1, 3), (0, 2, 8), (1, 2, 1),
                    (1, 3, 4), (2, 3, 2), (2, 4, 7),
                    (3, 4, 3), (0, 4, 12)):
        d[u][v] = d[v][u] = w
    relax, passes = 0, []
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if d[i][k] + d[k][j] < d[i][j]:
                    d[i][j] = d[i][k] + d[k][j]
                    relax += 1
        passes.append([row[:] for row in d])
    check("floyd simulation: passes, matrix, relax, sum",
          passes[1] == [[0, 3, 4, 7, 12],
                        [3, 0, 1, 4, 15],
                        [4, 1, 0, 2, 7],
                        [7, 4, 2, 0, 3],
                        [12, 15, 7, 3, 0]]
          and d == [[0, 3, 4, 6, 9], [3, 0, 1, 3, 6],
                    [4, 1, 0, 2, 5], [6, 3, 2, 0, 3],
                    [9, 6, 5, 3, 0]]
          and relax == 20
          and sum(sum(row) for row in d) == 84
          and d[0][4] == 9 and d[2][4] == 5,
          f"{d} relax={relax}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: Floyd-Warshall ----
        fw_src = src("floyd.tsharp", FLOYD)
        rc, out, err = run(["--no-config", fw_src,
                            "--outline-font", str(SANS_I),
                            "-o", str(tmp / "floyd.ttf")])
        check("floyd standalone (Liberation Sans Italic M)",
              rc == 0 and (tmp / "floyd.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "floyd.ttf"))
            check("floyd glyphs + instructions + prep",
                  f.getGlyphOrder() == [".notdef", "M", "space"]
                  and instr(f, "M") == 106
                  and len(f["prep"].program.bytecode) == 2678,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "floyd.ttf").read_bytes()).hexdigest()
            check("floyd bytes unchanged from baseline",
                  got == "3dcd3922a9ca6974a88b713419657d2b"
                         "6decdeffa3cbdde0cc59924478980731",
                  got[:16])

        # --- 2. Hinting: hatran letters, token, bands ---
        ha = src("hatran.tsharp", HATRAN_SRC)
        rc, out, err = run(["--no-config", ha,
                            "--input-font", str(HATRAN),
                            "-o", str(tmp / "hatran.ttf")])
        check("hinting hatran letters (Noto Sans Hatran)",
              rc == 0 and (tmp / "hatran.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(HATRAN))
            after = TTFont(str(tmp / "hatran.ttf"))
            check("hatran cvt created, instructions added",
                  "cvt " not in before and "fpgm" not in before
                  and "prep" not in before
                  and list(after["cvt "].values) == [70]
                  and "fpgm" not in after
                  and "prep" not in after
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 32
                  and [instr(before, g) for g in
                       ("u108E0", "u108E1", "u108E2", "u108F4")]
                  == [0, 0, 0, 0]
                  and [instr(after, g) for g in
                       ("u108E0", "u108E1", "u108E2", "u108F4")]
                  == [169, 76, 55, 61])
            got = hashlib.sha256(
                (tmp / "hatran.ttf").read_bytes()).hexdigest()
            check("hatran bytes unchanged from baseline",
                  got == "1ffb63ff7713775152c54b554b38bf806"
                         "5e79297cff69e31f72070575f0ad0a0",
                  got[:16])

        # Post names resolve as written (no fix needed).
        p = src("probe.tsharp",
                'glyph("u108E0") {\n' + aligns(1) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(HATRAN)])
        check("u108E0 post name resolves",
              rc == 0, (out + err)[:160])
        p = src("probe.tsharp",
                'glyph("uni0840") {\n' + aligns(2) + "\n}\n"
                'glyph("uni0841") {\n' + aligns(1) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(MANDAIC)])
        check("uni0840/uni0841 post names resolve",
              rc == 0, (out + err)[:160])

        # --- 3. Modify Noto Sans Mandaic halqa/ab -------
        mod = src("modify.tsharp", MANDAIC_SRC)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(MANDAIC), "-o",
                            str(tmp / "modified.ttf")])
        check("modify Noto Sans Mandaic halqa+ab",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(MANDAIC))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify appended instructions, kept glyphs",
                  instr(before, "uni0840") == 49
                  and instr(after, "uni0840") == 110
                  and instr(before, "uni0841") == 58
                  and instr(after, "uni0841") == 113
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 132
                  and list(after["cvt "].values)
                  == list(before["cvt "].values))
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "ddbd1eb422fbc957067eb5c990469909"
                         "c21700c7bd1478fee6ba1eb8588fe650",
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
        for t in ("floyd", "warshall", "graph", "distance",
                  "vertex", "edge", "path", "adjacency",
                  "relax"):
            diag(f"TH001 {t} decl explained",
                 f"{t} x;\n" + H,
                 f"`{t}` 型はありません。グラフ・距離行列型自体が無く")
        for t in ("floyd", "graph", "distance", "vertex",
                  "path"):
            diag(f"TH051 var {t} explained",
                 f"prep {{ var x: {t} = 0; }}\n" + H,
                 f"`{t}` 型はありません。距離行列は",
                 absent="もしかして")
        for fn in ("floyd_warshall", "shortest_path",
                   "all_pairs", "relax", "distance"):
            diag(f"TH057 {fn} explained",
                 f"prep {{ var x: int = {fn}(1); }}\n" + H,
                 f"組み込み関数 `{fn}` はありません。"
                 "全点対最短路・緩和は三重 while")
        for field in ("dist", "path", "vertex", "edge",
                      "matrix", "graph", "prev"):
            diag(f"TH059 {field} is tape elements",
                 "tape<int, 25> d;\n"
                 f"prep {{ var x: int = d.{field}; }}\n" + H,
                 f"tape に `.{field}` フィールドはありません"
                 "（グラフ・",
                 absent="もしかして")
        for sel in ("Hatran", "Aleph", "Beth", "Gimel",
                    "DalethResh", "Zayn", "Ayn", "Shin",
                    "Taw", "NumberOne", "NumberFive"):
            diag(f"TH004 hatran {sel} is contours",
                 f'glyph("\U000108e0") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "ハトラ文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        for sel in ("Mandaic", "Halqa", "Ab", "Ushenna",
                    "Dushenna", "AffricationMark", "Ain",
                    "Kad", "Punctuation"):
            diag(f"TH004 mandaic {sel} is contours",
                 f'glyph("\u0840") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "マンダ文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        # Palmyrene / Nabataean / Ugaritic guidance unchanged.
        diag("TH004 palmyrene Aleph unchanged",
             'glyph("\U00010860") { Aleph.AlignToGrid(); '
             + ONE + " }\n",
             "`Aleph` セレクタはありません。"
             "パルミラ文字は文字名では選べず",
             args=outline)
        diag("TH004 nabataean Aleph unchanged",
             'glyph("\U00010880") { Aleph.AlignToGrid(); '
             + ONE + " }\n",
             "`Aleph` セレクタはありません。"
             "ナバテア文字は文字名では選べず",
             args=outline)
        diag("TH004 ugaritic Ain unchanged",
             'glyph("\U00010380") { Ain.AlignToGrid(); '
             + ONE + " }\n",
             "`Ain` セレクタはありません。"
             "ウガリット文字は文字名では選べず",
             args=outline)
        for name, char, post in (
                ("hatran-aleph", "\U000108e0", "u108E0"),
                ("hatran-beth", "\U000108e1", "u108E1"),
                ("hatran-daleth-resh",
                 "\U000108e3", "u108E3"),
                ("hatran-shin", "\U000108f4", "u108F4"),
                ("hatran-number-five",
                 "\U000108fc", "u108FC"),
                ("hatran-number-one-hundred",
                 "\U000108ff", "u108FF"),
                ("hatran-number-hundred",
                 "\U000108ff", "u108FF"),
                ("mandaic-halqa", "\u0840", "uni0840"),
                ("mandaic-ab", "\u0841", "uni0841"),
                ("mandaic-ushenna", "\u0845", "uni0845"),
                ("mandaic-dushenna", "\u0856", "uni0856"),
                ("mandaic-affrication-mark",
                 "\u0859", "uni0859"),
                ("mandaic-punctuation",
                 "\u085e", "uni085E")):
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
