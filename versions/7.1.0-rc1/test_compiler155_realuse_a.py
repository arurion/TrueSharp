#!/usr/bin/env python3
"""compiler155 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on examples
different from compiler130-154 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck, Langton's ant, Minsky
machine, abelian sandpile, busy beaver, Tower of Hanoi,
Josephus, KMP, Dijkstra, knapsack, BFS maze, Kruskal,
Levenshtein, Mandelbrot, 8-queens, perceptron, Huffman,
CRC-16, toy RSA, xorshift shuffle, quicksort):

1. Turing-complete play: heapsort (max-heap on a tape,
   sift-down inlined in a phase loop; no recursion)
   sorting [31, 8, 47, 15, 62, 4, 28, 53, 19, 40] ->
   [4, 8, 15, 19, 28, 31, 40, 47, 53, 62] with 38
   comparisons and 26 swaps, verified against an
   independent Python simulation.  Outline borrowed from
   DejaVu Sans Mono Bold (UPEM 2048) glyph K (1 contour;
   that file was used before for hinting symbols, not
   for a K outline).
2. Easier hinting: lydian letters a/b/g/d in Noto Sans
   Lydian Regular (UPEM 1000, 32 glyphs, no cvt/fpgm/
   instructions at all initially; contours 2/3/1/1),
   ppem bands on a, a stem token 80.funits on g
   (VerticalPair.Leftmost.Width), via Modify
   keep-append.  A cvt holding just [80] is created;
   still no fpgm.  That file had not been used before.
3. Modifying an existing font: Noto Sans Old Italic
   Regular (UPEM 1000, 65 glyphs, likewise unhinted)
   glyphs u10300 (letter a, 2 contours, 0->61 bytes)
   and u10301 (letter be, 3 contours, 0->67 bytes),
   keep-append; glyph count unchanged, still no
   cvt/fpgm.  That file had not been used before.

Friction found was diagnostic, not semantic.  Probing the
natural next spellings showed bare/generic or misleading
diagnostics for: heapsort/heap_sort/sift/siftdown/
heapify/maxheap/minheap/priorityqueue declarations
(bare TH001; heap already explained tape), the same
names as var types (bare TH051), heapsort/heapify/
make_heap/sort_heap/sift/sift_down/siftdown/
extract_max/push_heap/pop_heap builtins (bare TH057;
priority_queue/heappush/heappop already explained
themselves), tape fields heap/extract (bare TH059;
sift was did-you-meaned to the Shift selector method;
root/child/parent/max/min already explained), Lydian/
A/B/G/D/SS/TT/AN/EN/LY/NN/Triangular and OldItalic/
Italic/A/BE/KE/DE/THE/EN/YE/Numeral selectors (sent to
raw_pt; EN is a letter name in both scripts, so the
glyph range on the line decides), and glyph("lydian-a"/
"lydian-ss"/"lydian-triangular-mark"/"old-italic-a"/
"old-italic-be"/"old-italic-the"/
"old-italic-numeral-one"/"olditalic-a") (generic
TH071).  Bare "italic-a" is deliberately not decoded in
TH071 (italic is also a style name) and the generic
selector names are gated on a glyph of that script on
the same line.  These tests pin the diag-catalog fixes;
normal-input output bytes are unchanged (hashes compared
against the pre-edit baseline).  Not a GA/freeze/
completion declaration.
"""
from __future__ import annotations
import hashlib, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
MONO = Path("/usr/share/fonts/truetype/dejavu/"
            "DejaVuSansMono-Bold.ttf")
IPA_P = Path("/usr/share/fonts/opentype/ipafont-gothic/ipagp.ttf")
LYDIAN = Path("/usr/share/fonts/truetype/noto/"
              "NotoSansLydian-Regular.ttf")
OLDITALIC = Path("/usr/share/fonts/truetype/noto/"
                 "NotoSansOldItalic-Regular.ttf")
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


HS = """\
// heapsort, max-heap on tape, sift-down inlined.
tape<int, 10> a;
tape<int, 8> stats;
prep {
  a[0]=31; a[1]=8; a[2]=47; a[3]=15; a[4]=62;
  a[5]=4; a[6]=28; a[7]=53; a[8]=19; a[9]=40;
  var cmp: int = 0;
  var swp: int = 0;
  var phase: int = 0;
  while (phase < 2) {
    var start: int = 4;
    var last: int = 9;
    if (phase == 1) { start = 8; }
    var step: int = 0;
    while (step < 9) {
      var root: int = 0;
      var end: int = 9;
      var active: int = 0;
      if (phase == 0) {
        if (step < 5) { root = start - step; end = 9; active = 1; }
      } else {
        if (step < 9) {
          end = last - step;
          var t0: int = a[0]; a[0]=a[end]; a[end]=t0;
          swp = swp + 1;
          root = 0; end = end - 1; active = 1;
        }
      }
      if (active == 1) {
        var done: int = 0;
        while (done == 0) {
          var child: int = 2 * root + 1;
          if (child > end) { done = 1; } else {
            if (child + 1 <= end) {
              cmp = cmp + 1;
              if (a[child] < a[child+1]) { child = child + 1; }
            }
            cmp = cmp + 1;
            if (a[root] < a[child]) {
              var t: int = a[root]; a[root]=a[child]; a[child]=t;
              swp = swp + 1;
              root = child;
            } else { done = 1; }
          }
        }
      }
      step = step + 1;
    }
    phase = phase + 1;
  }
  stats[0]=cmp; stats[1]=swp; stats[2]=a[0]; stats[3]=a[9];
}
glyph("K") {
""" + aligns(1) + """
  compute {
    Contour[0].Extremes.Left.ShiftX(cast<px>(stats[0] % 4));
  }
}
glyph("space") {}
"""

LYDIAN_SRC = f"""\
tokens {{
  val stem = 80.funits;
}}
glyph("\U00010920") {{
{aligns(2)}
  when (ppem) {{
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }}
}}
glyph("\U00010921") {{
{aligns(3)}
}}
glyph("\U00010922") {{
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
{aligns(1, skip=((0, "Left"),))}
}}
glyph("\U00010923") {{
{aligns(1)}
}}
"""

OLDITALIC_SRC = f"""\
glyph("\U00010300") {{
{aligns(2)}
}}
glyph("\U00010301") {{
{aligns(3)}
}}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')


def main():
    for label, font in (("DejaVuSansMonoBold", MONO),
                        ("NotoSansLydian", LYDIAN),
                        ("NotoSansOldItalic", OLDITALIC)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent heapsort cross-check.
    a = [31, 8, 47, 15, 62, 4, 28, 53, 19, 40]
    cmp = swp = 0

    def sift(root, end):
        nonlocal cmp, swp
        while True:
            child = 2 * root + 1
            if child > end:
                break
            if child + 1 <= end:
                cmp += 1
                if a[child] < a[child + 1]:
                    child += 1
            cmp += 1
            if a[root] < a[child]:
                a[root], a[child] = a[child], a[root]
                swp += 1
                root = child
            else:
                break

    for s in range(4, -1, -1):
        sift(s, 9)
    for end in range(9, 0, -1):
        a[0], a[end] = a[end], a[0]
        swp += 1
        sift(0, end - 1)
    check("heapsort simulation: sorted, cmp, swp",
          a == [4, 8, 15, 19, 28, 31, 40, 47, 53, 62]
          and cmp == 38 and swp == 26,
          f"{a} {cmp} {swp}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: heapsort ------------
        hs_src = src("heapsort.tsharp", HS)
        rc, out, err = run(["--no-config", hs_src,
                            "--outline-font", str(MONO),
                            "-o", str(tmp / "heapsort.ttf")])
        check("heapsort standalone (DejaVu Sans Mono Bold K)",
              rc == 0 and (tmp / "heapsort.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "heapsort.ttf"))
            check("heapsort glyphs + instructions + prep",
                  f.getGlyphOrder() == [".notdef", "K", "space"]
                  and instr(f, "K") == 106
                  and len(f["prep"].program.bytecode) == 868,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "heapsort.ttf").read_bytes()).hexdigest()
            check("heapsort bytes unchanged from baseline",
                  got == "b19069ae36095ef93736987aaf8633328"
                         "d6a1a3284f8385eeb65e770926cfb92",
                  got[:16])

        # --- 2. Hinting: lydian letters, token, bands -----
        lyd = src("lydian.tsharp", LYDIAN_SRC)
        rc, out, err = run(["--no-config", lyd,
                            "--input-font", str(LYDIAN),
                            "-o", str(tmp / "lydian.ttf")])
        check("hinting lydian letters (Noto Sans Lydian)",
              rc == 0 and (tmp / "lydian.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(LYDIAN))
            after = TTFont(str(tmp / "lydian.ttf"))
            check("lydian cvt created, instructions added",
                  "cvt " not in before and "fpgm" not in before
                  and list(after["cvt "].values) == [80]
                  and "fpgm" not in after
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 32
                  and [instr(before, g) for g in
                       ("u10920", "u10921", "u10922", "u10923")]
                  == [0, 0, 0, 0]
                  and [instr(after, g) for g in
                       ("u10920", "u10921", "u10922", "u10923")]
                  == [175, 67, 76, 55])
            got = hashlib.sha256(
                (tmp / "lydian.ttf").read_bytes()).hexdigest()
            check("lydian bytes unchanged from baseline",
                  got == "0104dcc3ea43fb3126554edfa627e7edc"
                         "6c122ddb604e4b7777e22f6816bbb44",
                  got[:16])

        # Post names resolve as written (no fix needed).
        p = src("probe.tsharp",
                'glyph("u10920") {\n' + aligns(2) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(LYDIAN)])
        check("u10920 post name resolves",
              rc == 0, (out + err)[:160])
        p = src("probe.tsharp",
                'glyph("u10300") {\n' + aligns(2) + "\n}\n"
                'glyph("u10301") {\n' + aligns(3) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(OLDITALIC)])
        check("u10300/u10301 post names resolve",
              rc == 0, (out + err)[:160])

        # --- 3. Modify Noto Sans Old Italic a/be ----------
        mod = src("modify.tsharp", OLDITALIC_SRC)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(OLDITALIC), "-o",
                            str(tmp / "modified.ttf")])
        check("modify Noto Sans Old Italic a+be",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(OLDITALIC))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify added a/be instructions, kept glyphs",
                  instr(before, "u10300") == 0
                  and instr(after, "u10300") == 61
                  and instr(before, "u10301") == 0
                  and instr(after, "u10301") == 67
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 65
                  and "cvt " not in after
                  and "fpgm" not in after)
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "0bdb42203283df173f0a294203aab380"
                         "b382bd4b3a3055387d7d79609610f344",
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
        for t in ("heapsort", "heap_sort", "sift",
                  "heapify", "maxheap", "priorityqueue"):
            diag(f"TH001 {t} decl explained",
                 f"{t} x;\n" + H,
                 f"`{t}` 型はありません。ヒープ・ソート型自体が無く")
        for t in ("heapsort", "sift", "heapify",
                  "maxheap", "priorityqueue"):
            diag(f"TH051 var {t} explained",
                 f"prep {{ var x: {t} = 0; }}\n" + H,
                 f"`{t}` 型はありません。対象列は tape",
                 absent="もしかして")
        for fn, tail in (
                ("heapsort", "ヒープ構築・並べ替えは while ループで"),
                ("heapify", "ヒープ構築・並べ替えは while ループで"),
                ("make_heap", "ヒープ構築・並べ替えは while ループで"),
                ("sort_heap", "ヒープ構築・並べ替えは while ループで"),
                ("sift_down", "sift-down は while ループで"),
                ("siftdown", "sift-down は while ループで"),
                ("extract_max", "最大値の取り出し・追加は tape の要素と"),
                ("pop_heap", "最大値の取り出し・追加は tape の要素と")):
            diag(f"TH057 {fn} explained",
                 f"prep {{ var x: int = {fn}(1); }}\n" + H,
                 f"組み込み関数 `{fn}` はありません。{tail}")
        for field in ("heap", "sift", "extract"):
            diag(f"TH059 {field} is tape elements",
                 "tape<int, 8> a;\n"
                 f"prep {{ var x: int = a.{field}; }}\n" + H,
                 f"tape に `.{field}` フィールドはありません"
                 "（ヒープ・",
                 absent="もしかして")
        for sel in ("Lydian", "A", "B", "G", "D", "SS",
                    "TT", "EN", "Triangular"):
            diag(f"TH004 lydian {sel} is contours",
                 f'glyph("\U00010920") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "リュディア文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        for sel in ("OldItalic", "Italic", "A", "BE",
                    "KE", "THE", "EN", "YE", "Numeral"):
            diag(f"TH004 old italic {sel} is contours",
                 f'glyph("\U00010300") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "古イタリック文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        # Cherokee A / Syllable guidance is unchanged.
        diag("TH004 cherokee A unchanged",
             'glyph("Ꭰ") { A.AlignToGrid(); '
             + ONE + " }\n",
             "`A` セレクタはありません。"
             "チェロキー文字は音節名では選べず",
             args=outline)
        for name, char, post in (
                ("lydian-a", "\U00010920", "u10920"),
                ("lydian-b", "\U00010921", "u10921"),
                ("lydian-ss", "\U0001092e", "u1092E"),
                ("lydian-tt", "\U00010934", "u10934"),
                ("lydian-an", "\U00010935", "u10935"),
                ("lydian-triangular-mark",
                 "\U0001093f", "u1093F"),
                ("old-italic-a", "\U00010300", "u10300"),
                ("old-italic-be", "\U00010301", "u10301"),
                ("old-italic-the", "\U00010308", "u10308"),
                ("old-italic-ye", "\U0001032d", "u1032D"),
                ("old-italic-numeral-one",
                 "\U00010320", "u10320"),
                ("olditalic-a", "\U00010300", "u10300")):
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
