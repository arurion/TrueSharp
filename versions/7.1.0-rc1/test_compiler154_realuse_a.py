#!/usr/bin/env python3
"""compiler154 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on examples
different from compiler130-153 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck, Langton's ant, Minsky
machine, abelian sandpile, busy beaver, Tower of Hanoi,
Josephus, KMP, Dijkstra, knapsack, BFS maze, Kruskal,
Levenshtein, Mandelbrot, 8-queens, perceptron, Huffman,
CRC-16, toy RSA, xorshift shuffle):

1. Turing-complete play: iterative quicksort (Lomuto
   partition, explicit pending-range stack on a tape; no
   recursion) sorting [42, 7, 19, 73, 3, 58, 25, 11, 90,
   34] -> [3, 7, 11, 19, 25, 34, 42, 58, 73, 90] with
   19 comparisons and 14 swaps, verified against an
   independent Python simulation.  Outline borrowed from
   Liberation Mono Bold Italic (UPEM 2048) glyph Q
   (2 contours); that file had not been used before.
2. Easier hinting: carian letters a/p2/d/l in Noto Sans
   Carian Regular (UPEM 1000, 54 glyphs; contours
   2/3/1/2, instructions initially 44/57/55/43 bytes),
   ppem bands on a, a stem token 70.funits on d
   (VerticalPair.Leftmost.Width; the same token on p2
   is ambiguous, TH067, and on a is TH004, so it sits
   on d), via Modify keep-append.  The existing CVT
   gains the token value at its end.
3. Modifying an existing font: Noto Sans Cypriot
   Regular (UPEM 1000, 60 glyphs) glyphs u10800
   (syllable a, 1 contour, 38->93 bytes) and u10801
   (syllable e, 1 contour, 55->110 bytes), keep-append;
   glyph count and fpgm length (3,596 bytes) unchanged.

Friction found was diagnostic, not semantic.  Probing the
natural next spellings showed bare/generic or misleading
diagnostics for: sort/quicksort/stack/pivot/partition/
array/list declarations (bare TH001; stack<...> and
list<...> already explained tape), the same names as var
types (bare TH051), quicksort/partition/compare/push/
pop/reverse builtins (bare TH057; sort/swap already
explained themselves), tape fields pivot/stack/sorted/
swap (bare TH059; .top was did-you-meaned to the Top
selector, .push/.pop/.size already explained), Carian/
A/D/L/P2 and Cypriot/Syllable/A/E/Pa/Ta selectors (sent
to raw_pt; Syllable on a Cypriot line was claimed by
the Cherokee branch), and glyph("carian-a"/"carian-p2"/
"carian-d"/"carian-l"/"cypriot-a"/"cypriot-e"/
"cypriot-pa"/"syllable-pa") (generic TH071).  Bare
"a"/"pa"/"ta" are deliberately not decoded in TH071
(also other scripts' names) and A/D/L/P2/A/E/Pa/Ta
selectors are gated on a glyph of that script on the
same line.  These tests pin the diag-catalog fixes;
normal-input output bytes are unchanged (hashes compared
against the pre-edit baseline).  Not a GA/freeze/
completion declaration.
"""
from __future__ import annotations
import hashlib, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
LIB = Path("/usr/share/fonts/truetype/liberation/"
           "LiberationMono-BoldItalic.ttf")
IPA_P = Path("/usr/share/fonts/opentype/ipafont-gothic/ipagp.ttf")
CARIAN = Path("/usr/share/fonts/truetype/noto/"
              "NotoSansCarian-Regular.ttf")
CYPRIOT = Path("/usr/share/fonts/truetype/noto/"
               "NotoSansCypriot-Regular.ttf")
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


QS = """\
// iterative quicksort, explicit stack of lo/hi ranges.
tape<int, 10> a;
tape<int, 20> st;
tape<int, 8> stats;
prep {
  a[0]=42; a[1]=7; a[2]=19; a[3]=73; a[4]=3;
  a[5]=58; a[6]=25; a[7]=11; a[8]=90; a[9]=34;
  var sp: int = 0;
  st[0]=0; st[1]=9; sp=2;
  var cmp: int = 0;
  var swp: int = 0;
  while (sp > 0) {
    sp = sp - 2;
    var lo: int = st[sp];
    var hi: int = st[sp+1];
    if (lo < hi) {
      var pivot: int = a[hi];
      var i: int = lo - 1;
      var j: int = lo;
      while (j < hi) {
        cmp = cmp + 1;
        if (a[j] <= pivot) {
          i = i + 1;
          var t: int = a[i]; a[i]=a[j]; a[j]=t;
          swp = swp + 1;
        }
        j = j + 1;
      }
      var t2: int = a[i+1]; a[i+1]=a[hi]; a[hi]=t2;
      swp = swp + 1;
      var p: int = i + 1;
      st[sp]=lo; st[sp+1]=p-1; sp=sp+2;
      st[sp]=p+1; st[sp+1]=hi; sp=sp+2;
    }
  }
  stats[0]=cmp; stats[1]=swp; stats[2]=a[0]; stats[3]=a[9];
}
glyph("Q") {
""" + aligns(2) + """
  compute {
    Contour[0].Extremes.Left.ShiftX(cast<px>(stats[0] % 4));
  }
}
glyph("space") {}
"""

CARIAN_SRC = f"""\
tokens {{
  val stem = 70.funits;
}}
glyph("\U000102a0") {{
{aligns(2)}
  when (ppem) {{
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }}
}}
glyph("\U000102a1") {{
{aligns(3)}
}}
glyph("\U000102a2") {{
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
{aligns(1, skip=((0, "Left"),))}
}}
glyph("\U000102a3") {{
{aligns(2)}
}}
"""

CYPRIOT_SRC = f"""\
glyph("\U00010800") {{
{aligns(1)}
}}
glyph("\U00010801") {{
{aligns(1)}
}}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')


def main():
    for label, font in (("LiberationMonoBoldItalic", LIB),
                        ("NotoSansCarian", CARIAN),
                        ("NotoSansCypriot", CYPRIOT)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent iterative-quicksort cross-check.
    a = [42, 7, 19, 73, 3, 58, 25, 11, 90, 34]
    stack = [(0, 9)]
    cmp = swp = 0
    while stack:
        lo, hi = stack.pop()
        if lo < hi:
            pivot = a[hi]
            i = lo - 1
            for j in range(lo, hi):
                cmp += 1
                if a[j] <= pivot:
                    i += 1
                    a[i], a[j] = a[j], a[i]
                    swp += 1
            a[i + 1], a[hi] = a[hi], a[i + 1]
            swp += 1
            p = i + 1
            stack.append((lo, p - 1))
            stack.append((p + 1, hi))
    check("quicksort simulation: sorted, cmp, swp",
          a == [3, 7, 11, 19, 25, 34, 42, 58, 73, 90]
          and cmp == 19 and swp == 14,
          f"{a} {cmp} {swp}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: quicksort -----------
        qs_src = src("quicksort.tsharp", QS)
        rc, out, err = run(["--no-config", qs_src,
                            "--outline-font", str(LIB),
                            "-o", str(tmp / "quicksort.ttf")])
        check("quicksort standalone (Liberation Mono BI Q)",
              rc == 0 and (tmp / "quicksort.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "quicksort.ttf"))
            check("quicksort glyphs + instructions + prep",
                  f.getGlyphOrder() == [".notdef", "Q", "space"]
                  and len(f["glyf"]["Q"].program.bytecode) == 114
                  and len(f["prep"].program.bytecode) == 795,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "quicksort.ttf").read_bytes()).hexdigest()
            check("quicksort bytes unchanged from baseline",
                  got == "639140e8ef4406b914c3d6b8ecf3f4c01"
                         "cf44f64fc28384aa69f310d94302074",
                  got[:16])

        # --- 2. Hinting: carian letters, token, bands -----
        car = src("carian.tsharp", CARIAN_SRC)
        rc, out, err = run(["--no-config", car,
                            "--input-font", str(CARIAN),
                            "-o", str(tmp / "carian.ttf")])
        check("hinting carian letters (Noto Sans Carian)",
              rc == 0 and (tmp / "carian.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(CARIAN))
            after = TTFont(str(tmp / "carian.ttf"))
            check("carian cvt stem token + instructions added",
                  list(after["cvt "].values)
                  == list(before["cvt "].values) + [70]
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 54
                  and [len(before["glyf"][g].program.bytecode)
                       for g in ("u102A0", "u102A1",
                                 "u102A2", "u102A3")]
                  == [44, 57, 55, 43]
                  and [len(after["glyf"][g].program.bytecode)
                       for g in ("u102A0", "u102A1",
                                 "u102A2", "u102A3")]
                  == [219, 124, 131, 104]
                  and len(after["fpgm"].program.bytecode)
                  == len(before["fpgm"].program.bytecode)
                  == 3596)
            got = hashlib.sha256(
                (tmp / "carian.ttf").read_bytes()).hexdigest()
            check("carian bytes unchanged from baseline",
                  got == "5248392802d6b90fe1a6496651b334cd2"
                         "a70df93de7dd6de93f44f7a232247a0",
                  got[:16])

        # Post names resolve as written (no fix needed).
        p = src("probe.tsharp",
                'glyph("u102A0") {\n' + aligns(2) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(CARIAN)])
        check("u102A0 post name resolves",
              rc == 0, (out + err)[:160])
        p = src("probe.tsharp",
                'glyph("u10800") {\n' + aligns(1) + "\n}\n"
                'glyph("u10801") {\n' + aligns(1) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(CYPRIOT)])
        check("u10800/u10801 post names resolve",
              rc == 0, (out + err)[:160])

        # --- 3. Modify Noto Sans Cypriot a/e --------------
        mod = src("modify.tsharp", CYPRIOT_SRC)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(CYPRIOT), "-o",
                            str(tmp / "modified.ttf")])
        check("modify Noto Sans Cypriot a+e",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(CYPRIOT))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify grew a/e, kept glyphs",
                  len(after["glyf"]["u10800"]
                      .program.bytecode) == 93
                  and len(before["glyf"]["u10800"]
                          .program.bytecode) == 38
                  and len(after["glyf"]["u10801"]
                      .program.bytecode) == 110
                  and len(before["glyf"]["u10801"]
                          .program.bytecode) == 55
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 60
                  and len(after["fpgm"].program.bytecode)
                  == len(before["fpgm"].program.bytecode)
                  == 3596)
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "c4a18a097881384dba00db591a91a91c2"
                         "ecfa335c887acd12e157a24af6fd4a2",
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
        for t in ("quicksort", "sort", "stack", "pivot",
                  "partition", "array", "list"):
            diag(f"TH001 {t} decl explained",
                 f"{t} x;\n" + H,
                 f"`{t}` 型はありません。配列・スタック・ソート型自体が無く")
        for t in ("quicksort", "stack", "pivot", "array",
                  "list"):
            diag(f"TH051 var {t} explained",
                 f"prep {{ var x: {t} = 0; }}\n" + H,
                 f"`{t}` 型はありません。対象列と",
                 absent="もしかして")
        for fn, tail in (("quicksort", "分割は while ループで"),
                         ("partition", "分割は while ループで"),
                         ("compare", "分割は while ループで"),
                         ("push", "スタックは tape と添字変数で"),
                         ("pop", "スタックは tape と添字変数で"),
                         ("reverse", "逆順は両端の添字を")):
            diag(f"TH057 {fn} explained",
                 f"prep {{ var x: int = {fn}(1); }}\n" + H,
                 f"組み込み関数 `{fn}` はありません。{tail}")
        for field in ("pivot", "stack", "sorted", "swap",
                      "top"):
            diag(f"TH059 {field} is a tape element",
                 "tape<int, 8> a;\n"
                 f"prep {{ var x: int = a.{field}; }}\n" + H,
                 f"tape に `.{field}` フィールドはありません"
                 "（配列・スタック・",
                 absent="もしかして")
        for sel in ("Carian", "A", "D", "L", "P2"):
            diag(f"TH004 carian {sel} is contours",
                 f'glyph("\U000102a0") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "カリア文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        for sel in ("Cypriot", "Syllable", "A", "E", "Pa",
                    "Ta"):
            diag(f"TH004 cypriot {sel} is contours",
                 f'glyph("\U00010800") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "キプロス音節文字は音節名では選べず",
                 args=outline, absent="チェロキー")
        # Cherokee Syllable guidance is unchanged.
        diag("TH004 cherokee Syllable unchanged",
             'glyph("Ꭰ") { Syllable.AlignToGrid(); '
             + ONE + " }\n",
             "`Syllable` セレクタはありません。"
             "チェロキー文字は音節名では選べず",
             args=outline)
        for name, char, post in (
                ("carian-a", "\U000102a0", "u102A0"),
                ("carian-p2", "\U000102a1", "u102A1"),
                ("carian-d", "\U000102a2", "u102A2"),
                ("carian-l", "\U000102a3", "u102A3"),
                ("cypriot-a", "\U00010800", "u10800"),
                ("cypriot-e", "\U00010801", "u10801"),
                ("cypriot-i", "\U00010802", "u10802"),
                ("cypriot-o", "\U00010803", "u10803"),
                ("cypriot-pa", "\U0001081e", "u1081E"),
                ("cypriot-ta", "\U0001082d", "u1082D"),
                ("syllable-pa", "\U0001081e", "u1081E")):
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
