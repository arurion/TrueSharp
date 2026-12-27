#!/usr/bin/env python3
"""compiler150 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on examples
different from compiler130-149 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck, Langton's ant, Minsky
machine, abelian sandpile, busy beaver, Tower of Hanoi,
Josephus, KMP, Dijkstra, knapsack, BFS maze, Kruskal,
Levenshtein, Mandelbrot, 8-queens, perceptron):

1. Turing-complete play: Huffman coding for 6 symbols with
   frequencies 5/9/12/13/16/45 (nodes are tape indices;
   weight/left/right/parent/active are separate tapes;
   merges 5+9, 12+13, 14+16, 25+30, 45+55, code lengths
   [4,4,3,3,3,1], weighted path length 224, a 7-symbol
   message encodes to 19 bits, verified against an
   independent Python heapq simulation), outline borrowed
   from eufm10 (Euler Fraktur) glyph H.
2. Easier hinting: runic letters fehu/v/uruz/yr in Noto
   Sans Runic Regular (UPEM 1000, 94 glyphs, no fpgm,
   instructions initially empty; contours 1/2/1/2), a stem
   token on fehu (VerticalPair.Leftmost.Width; the
   Contour[0] left align is omitted as it conflicts,
   TH068), ppem bands on v, via Modify keep-append.
3. Modifying an existing font: Noto Sans Armenian Regular
   (UPEM 1000, 107 glyphs) glyphs uni0561 (small ayb,
   1 contour, 93->148 bytes) and uni0562 (small ben,
   1 contour, 116->171 bytes), keep-append; glyph count
   and fpgm length (3,596 bytes) unchanged.

Friction found was diagnostic, not semantic.  Probing the
natural next spellings showed bare/generic or misleading
diagnostics for: huffman/tree/node/heap/codebook/
frequency/leaf declarations (bare TH001), var x: tree /
node / codebook (bare TH051), huffman/build_tree/merge/
encode/decode/compress/frequency builtins (bare TH057),
tape fields left/right/children/depth/frequency (bare
TH059; left/right/depth did-you-meaned to Left/Right/
Width), Fehu/Uruz/Staff/Branch/Rune and Ayb/Ben/
Armenian/Azu/Buky/Glagolitic selectors (sent to raw_pt),
and glyph("fehu"/"uruz"/"thurisaz"/"rune-fehu"/"ayb"/
"small-ayb"/"small-ben"/"armenian-ayb"/"azu"/
"glagolitic-azu") (generic TH071).  These tests pin the
diag-catalog fixes; normal-input output bytes are
unchanged (hashes compared against the pre-edit
baseline).  Not a GA/freeze/completion declaration.
"""
from __future__ import annotations
import hashlib, heapq, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
EUFM = Path("/usr/share/fonts/truetype/lyx/eufm10.ttf")
RUNIC = Path("/usr/share/fonts/truetype/noto/"
             "NotoSansRunic-Regular.ttf")
ARM = Path("/usr/share/fonts/truetype/noto/"
           "NotoSansArmenian-Regular.ttf")
IPA = Path("/usr/share/fonts/opentype/ipafont-gothic/ipagp.ttf")
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, cwd=None):
    r = subprocess.run(CLI + args, capture_output=True, text=True,
                       cwd=cwd or ROOT)
    return r.returncode, r.stdout, r.stderr


HUFF = """\
// Huffman coding: 6 symbols, frequencies 5/9/12/13/16/45.
// Nodes 0..5 leaves, 6..10 internal; parent/left/right tapes.
tape<int, 11> weight;
tape<int, 11> left;
tape<int, 11> right;
tape<int, 11> parent;
tape<int, 11> active;
tape<int, 6> depth;
tape<int, 4> stats;
prep {
  weight[0] = 5; weight[1] = 9; weight[2] = 12;
  weight[3] = 13; weight[4] = 16; weight[5] = 45;
  var i: int = 0;
  while (i < 11) {
    left[i] = -1; right[i] = -1; parent[i] = -1;
    active[i] = 0;
    if (i < 6) { active[i] = 1; }
    i += 1;
  }
  var next: int = 6;
  var merges: int = 0;
  while (next < 11) {
    var a: int = -1;
    var b: int = -1;
    var j: int = 0;
    while (j < next) {
      if (active[j] == 1) {
        if (a < 0) { a = j; }
        else if (weight[j] < weight[a]) { b = a; a = j; }
        else if (b < 0) { b = j; }
        else if (weight[j] < weight[b]) { b = j; }
      }
      j += 1;
    }
    weight[next] = weight[a] + weight[b];
    left[next] = a; right[next] = b;
    parent[a] = next; parent[b] = next;
    active[a] = 0; active[b] = 0; active[next] = 1;
    merges += 1;
    next += 1;
  }
  var wpl: int = 0;
  var maxlen: int = 0;
  var s: int = 0;
  while (s < 6) {
    var d: int = 0;
    var node: int = s;
    while (parent[node] >= 0) {
      d += 1;
      node = parent[node];
    }
    depth[s] = d;
    wpl += weight[s] * d;
    if (d > maxlen) { maxlen = d; }
    s += 1;
  }
  var bits: int = depth[5] + depth[0] + depth[1] + depth[2]
                + depth[3] + depth[4] + depth[5];
  stats[0] = merges;
  stats[1] = weight[10];
  stats[2] = wpl;
  stats[3] = bits + maxlen;
}
glyph("H") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  compute {
    Contour[0].Extremes.Left.ShiftX(cast<px>(stats[0] % 4));
  }
}
glyph("space") {}
"""


def aligns(n, skip=()):
    out = []
    for i in range(n):
        if (i, "Left") not in skip:
            out.append(f"  Contour[{i}].Extremes.Left.AlignToGrid();")
        if (i, "Bottom") not in skip:
            out.append(f"  Contour[{i}].Extremes.Bottom.AlignToGrid();")
    return "\n".join(out)


RUNE = f"""\
tokens {{
  val stem = 80.funits;
}}
glyph("ᚠ") {{
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
{aligns(1, skip=((0, "Left"),))}
}}
glyph("ᚡ") {{
{aligns(2)}
  when (ppem) {{
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }}
}}
glyph("ᚢ") {{
{aligns(1)}
}}
glyph("ᚣ") {{
{aligns(2)}
}}
"""

ARM_SRC = f"""\
glyph("ա") {{
{aligns(1)}
}}
glyph("բ") {{
{aligns(1)}
}}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')


def main():
    for label, font in (("eufm10", EUFM),
                        ("NotoSansRunic", RUNIC),
                        ("NotoSansArmenian", ARM)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent Huffman cross-check (heapq).
    freq = [5, 9, 12, 13, 16, 45]
    heap = [(w, i) for i, w in enumerate(freq)]
    heapq.heapify(heap)
    parent = {}
    merges = []
    nxt = 6
    while len(heap) > 1:
        wa, a = heapq.heappop(heap)
        wb, b = heapq.heappop(heap)
        merges.append((wa, wb, wa + wb))
        parent[a] = nxt
        parent[b] = nxt
        heapq.heappush(heap, (wa + wb, nxt))
        nxt += 1
    depths = []
    for s in range(6):
        d = 0
        n = s
        while n in parent:
            d += 1
            n = parent[n]
        depths.append(d)
    wpl = sum(w * d for w, d in zip(freq, depths))
    bits = (depths[5] + depths[0] + depths[1] + depths[2]
            + depths[3] + depths[4] + depths[5])
    check("huffman simulation: merges, depths [4,4,3,3,3,1], "
          "wpl 224, bits 19",
          merges == [(5, 9, 14), (12, 13, 25), (14, 16, 30),
                     (25, 30, 55), (45, 55, 100)]
          and depths == [4, 4, 3, 3, 3, 1]
          and wpl == 224 and bits == 19,
          f"{merges} {depths} {wpl} {bits}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: Huffman -------------
        huff = src("huff.tsharp", HUFF)
        rc, out, err = run(["--no-config", huff,
                            "--outline-font", str(EUFM),
                            "-o", str(tmp / "huff.ttf")])
        check("huffman standalone (eufm10 H)",
              rc == 0 and (tmp / "huff.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "huff.ttf"))
            check("huffman glyphs + H instructions + prep",
                  f.getGlyphOrder() == [".notdef", "H", "space"]
                  and len(f["glyf"]["H"].program.bytecode)
                  == 106
                  and len(f["prep"].program.bytecode) > 0,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "huff.ttf").read_bytes()).hexdigest()
            check("huffman bytes unchanged from baseline",
                  got == "851647af5fa61b8564504a49157545871"
                         "c1be836826a9b53c042f5b567ba1a8a",
                  got[:16])

        # --- 2. Hinting: runic letters, token, ppem bands -
        rune = src("rune.tsharp", RUNE)
        rc, out, err = run(["--no-config", rune,
                            "--input-font", str(RUNIC),
                            "-o", str(tmp / "rune.ttf")])
        check("hinting runic letters (Noto Sans Runic)",
              rc == 0 and (tmp / "rune.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(RUNIC))
            after = TTFont(str(tmp / "rune.ttf"))
            check("runic cvt stem token + instructions added",
                  "cvt " not in before
                  and list(after["cvt "].values) == [80]
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 94
                  and [len(after["glyf"][g].program.bytecode)
                       for g in ("uni16A0", "uni16A1",
                                 "uni16A2", "uni16A3")]
                  == [80, 175, 55, 61]
                  and "fpgm" not in after)
            got = hashlib.sha256(
                (tmp / "rune.ttf").read_bytes()).hexdigest()
            check("runic bytes unchanged from baseline",
                  got == "33e15bbf01f2aa1f19e132fad7cd36cb"
                         "0701de5cb5385ab95dd1f788ea68880e",
                  got[:16])

        # Post names resolve as written (no fix needed).
        p = src("probe.tsharp",
                'glyph("uni16A0") {\n' + aligns(1) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(RUNIC)])
        check("uni16A0 post name resolves",
              rc == 0, (out + err)[:160])
        p = src("probe.tsharp",
                'glyph("uni0561") {\n' + aligns(1) + "\n}\n"
                'glyph("uni0562") {\n' + aligns(1) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(ARM)])
        check("uni0561/uni0562 post names resolve",
              rc == 0, (out + err)[:160])

        # --- 3. Modify Noto Sans Armenian small ayb/ben ---
        mod = src("modify.tsharp", ARM_SRC)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(ARM), "-o",
                            str(tmp / "modified.ttf")])
        check("modify Noto Sans Armenian ayb+ben",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(ARM))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify grew ayb/ben, kept glyphs",
                  len(after["glyf"]["uni0561"]
                      .program.bytecode) == 148
                  and len(before["glyf"]["uni0561"]
                          .program.bytecode) == 93
                  and len(after["glyf"]["uni0562"]
                      .program.bytecode) == 171
                  and len(before["glyf"]["uni0562"]
                          .program.bytecode) == 116
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 107
                  and len(after["fpgm"].program.bytecode)
                  == len(before["fpgm"].program.bytecode)
                  == 3596)
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "ebf67ce3a714a6d36cf48b424f9b05c2"
                         "10f0165fcb6e1e76366302a5d7105bdb",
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

        outline = ("--outline-font", str(IPA))
        diag("TH001 huffman decl explained",
             "huffman h;\n" + H,
             "`huffman` 型はありません。木・ヒープ・符号表型自体が無く")
        diag("TH001 tree decl explained",
             "prep { tree t; }\n" + H,
             "`tree` 型はありません。木・ヒープ・符号表型自体が無く")
        diag("TH001 heap decl explained",
             "heap h;\n" + H,
             "`heap` 型はありません。木・ヒープ・符号表型自体が無く")
        for t in ("tree", "node", "codebook"):
            diag(f"TH051 var {t} explained",
                 f"prep {{ var x: {t} = 0; }}\n" + H,
                 f"`{t}` 型はありません。節点は tape の")
        for fn, tail in (("huffman", "木の構築は while ループ"),
                         ("build_tree", "木の構築は while ループ"),
                         ("merge", "木の構築は while ループ"),
                         ("encode", "符号化は葉から親を辿る経路"),
                         ("decode", "符号化は葉から親を辿る経路"),
                         ("compress", "符号化は葉から親を辿る経路"),
                         ("frequency", "頻度は重み tape の要素そのもの")):
            diag(f"TH057 {fn} explained",
                 f"prep {{ var x: int = {fn}(1); }}\n" + H,
                 f"組み込み関数 `{fn}` はありません。{tail}")
        for field in ("left", "right", "depth", "children",
                      "frequency"):
            diag(f"TH059 {field} is a tape element",
                 "tape<int, 11> node;\n"
                 f"prep {{ var x: int = node.{field}; }}\n" + H,
                 f"tape に `.{field}` フィールドはありません"
                 "（木・符号表・構造体型は",
                 absent="もしかして")
        for sel in ("Fehu", "Uruz", "Staff", "Branch", "Rune"):
            diag(f"TH004 {sel} is contours",
                 f'glyph("ᚠ") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "ルーン文字は主幹（ステイヴ）も枝も輪郭の",
                 args=outline, absent="raw_pt(n)")
        for sel, tail in (("Ayb", "アルメニア文字は文字名では選べず"),
                          ("Armenian",
                           "アルメニア文字は文字名では選べず"),
                          ("Azu", "グラゴル文字は文字名では選べず"),
                          ("Glagolitic",
                           "グラゴル文字は文字名では選べず")):
            diag(f"TH004 {sel} is contours",
                 f'glyph("ա") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。{tail}",
                 args=outline, absent="raw_pt(n)")
        for name, char, post in (
                ("fehu", "ᚠ", "uni16A0"),
                ("uruz", "ᚢ", "uni16A2"),
                ("thurisaz", "ᚦ", "uni16A6"),
                ("rune-fehu", "ᚠ", "uni16A0"),
                ("ayb", "Ա", "uni0531"),
                ("small-ayb", "ա", "uni0561"),
                ("small-ben", "բ", "uni0562"),
                ("armenian-ayb", "Ա", "uni0531"),
                ("azu", "Ⰰ", "uni2C00"),
                ("glagolitic-azu", "Ⰰ", "uni2C00")):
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
