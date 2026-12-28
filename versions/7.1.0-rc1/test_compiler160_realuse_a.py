#!/usr/bin/env python3
"""compiler160 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on examples
different from compiler130-159 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck, Langton's ant, Minsky
machine, abelian sandpile, busy beaver, Tower of Hanoi,
Josephus, KMP, Dijkstra, knapsack, BFS maze, Kruskal,
Levenshtein, Mandelbrot, 8-queens, perceptron, Huffman,
CRC-16, toy RSA, xorshift shuffle, quicksort, heapsort,
mergesort, radix sort, Floyd-Warshall, sieve):

1. Turing-complete play: Sobel-X image convolution over a
   5x5 grayscale image flattened into tape<int, 25> with a
   3x3 kernel in tape<int, 9> (four nested while loops
   y/x/ky/kx, no recursion), giving interior outputs
   [80, 720, 720] x3, total 4560, peak 720, verified
   against an independent Python simulation (the output
   list itself is pinned too).  Outline borrowed from
   Liberation Sans Regular (UPEM 2048) glyph # (2
   contours; that file had not been used before).
2. Easier hinting: old permic letters an/bur/gai/doi in
   Noto Sans Old Permic Regular (UPEM 1000, 56 glyphs,
   no cvt/fpgm/prep/instructions at all initially;
   contours 1/3/1/1), ppem bands on an, a stem token
   70.funits on bur (VerticalPair.Leftmost.Width), via
   Modify keep-append.  A cvt holding just [70] is
   created; still no fpgm/prep.  That file had not been
   used before.
3. Modifying an existing font: Noto Sans Deseret Regular
   (UPEM 1000, 85 glyphs, already hinted with
   cvt/fpgm/prep) glyphs uni10400 (capital long i,
   2 contours, 62->123 bytes) and uni10401 (capital
   long e, 1 contour, 63->118 bytes), keep-append;
   glyph count and cvt unchanged.  That file had not
   been used before.

Friction found was diagnostic, not semantic.  Probing the
natural next spellings showed bare/generic diagnostics
for: image/pixel/kernel/convolution/sobel/grayscale/
bitmap/framebuffer/canvas/filter/blur/sharpen/edge_map
declarations (bare TH001), the same names as var types
(bare TH051; pixel already explained itself as the px
quantity), convolve/convolution/sobel/blur/sharpen/
grayscale/edge_detect/filter_image builtins (bare
TH057; clamp/abs already explained themselves as
generic fn definitions), tape fields pixels/pixel/
kernel/rows/cols/channels/stride/convolution/sobel/
blurred/grayscale (bare TH059) and width/height
(did-you-meaned to the Width/Height selectors; .edge
already explained itself in the graph context),
OldPermic/Permic/An/Bur/Gai/Doi/Ef/Ya and Deseret/
LongI/LongE/ShortOo/Pee/Ef/Thee/Er/Eng/Oi selectors
(generic TH004; An/Ya/Ef are shared with
Mandaic/Tifinagh/other scripts, so the glyph range on
the line decides), and glyph("old-permic-an"/
"old-permic-combining-sii"/"deseret-capital-long-i"/
"deseret-small-ew") (generic TH071).  Bare letter names
and the capital/small-ambiguous deseret-long-i are not
decoded in TH071.  These tests pin the diag-catalog
fixes; normal-input output bytes are unchanged (hashes
compared against the pre-edit baseline).  Not a
GA/freeze/completion declaration.
"""
from __future__ import annotations
import hashlib, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
LIB_SANS = Path("/usr/share/fonts/truetype/liberation/"
                "LiberationSans-Regular.ttf")
IPA_P = Path("/usr/share/fonts/opentype/ipafont-gothic/ipagp.ttf")
PERMIC = Path("/usr/share/fonts/truetype/noto/"
              "NotoSansOldPermic-Regular.ttf")
DESERET = Path("/usr/share/fonts/truetype/noto/"
               "NotoSansDeseret-Regular.ttf")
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


IMG = [10, 20, 30, 200, 210,
       15, 25, 35, 205, 215,
       20, 30, 40, 210, 220,
       25, 35, 45, 215, 225,
       30, 40, 50, 220, 230]
KERN = [-1, 0, 1, -2, 0, 2, -1, 0, 1]
_INIT = "\n".join(f"  img[{i}] = {v};" for i, v in enumerate(IMG))
_KINIT = "\n".join(f"  kern[{i}] = {v};" for i, v in enumerate(KERN))

CONV = f"""\
tape<int, 25> img;
tape<int, 9> kern;
tape<int, 9> out;
tape<int, 4> stats;
prep {{
{_INIT}
{_KINIT}
  var total: int = 0;
  var peak: int = 0;
  var y: int = 1;
  while (y < 4) {{
    var x: int = 1;
    while (x < 4) {{
      var acc: int = 0;
      var ky: int = 0;
      while (ky < 3) {{
        var kx: int = 0;
        while (kx < 3) {{
          acc = acc + kern[ky * 3 + kx]
            * img[(y + ky - 1) * 5 + (x + kx - 1)];
          kx = kx + 1;
        }}
        ky = ky + 1;
      }}
      out[(y - 1) * 3 + (x - 1)] = acc;
      total = total + acc;
      if (acc > peak) {{ peak = acc; }}
      x = x + 1;
    }}
    y = y + 1;
  }}
  stats[0] = total; stats[1] = peak;
  stats[2] = out[4]; stats[3] = out[8];
}}
glyph("#") {{
""" + aligns(2) + """
  compute {
    Contour[0].Extremes.Left.ShiftX(cast<px>(stats[0] % 4));
  }
}
glyph("space") {}
"""

PERMIC_SRC = f"""\
tokens {{
  val stem = 70.funits;
}}
glyph("\U00010350") {{
{aligns(1)}
  when (ppem) {{
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }}
}}
glyph("\U00010351") {{
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
{aligns(3, skip=((0, "Left"),))}
}}
glyph("\U00010352") {{
{aligns(1)}
}}
glyph("\U00010353") {{
{aligns(1)}
}}
"""

DESERET_SRC = f"""\
glyph("\U00010400") {{
{aligns(2)}
}}
glyph("\U00010401") {{
{aligns(1)}
}}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')


def main():
    for label, font in (("LiberationSans", LIB_SANS),
                        ("NotoSansOldPermic", PERMIC),
                        ("NotoSansDeseret", DESERET)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent Sobel cross-check.
    outs = []
    for y in range(1, 4):
        for x in range(1, 4):
            outs.append(sum(
                KERN[ky * 3 + kx]
                * IMG[(y + ky - 1) * 5 + x + kx - 1]
                for ky in range(3) for kx in range(3)))
    check("sobel simulation: outputs, total, peak",
          outs == [80, 720, 720, 80, 720, 720, 80, 720, 720]
          and sum(outs) == 4560
          and max(outs) == 720,
          f"{outs}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: Sobel convolution --
        cv_src = src("conv.tsharp", CONV)
        rc, out, err = run(["--no-config", cv_src,
                            "--outline-font", str(LIB_SANS),
                            "-o", str(tmp / "conv.ttf")])
        check("sobel standalone (Liberation Sans #)",
              rc == 0 and (tmp / "conv.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "conv.ttf"))
            check("sobel glyphs + instructions + prep",
                  f.getGlyphOrder() == [".notdef", "#", "space"]
                  and instr(f, "#") == 114
                  and len(f["prep"].program.bytecode) == 1303,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "conv.ttf").read_bytes()).hexdigest()
            check("sobel bytes unchanged from baseline",
                  got == "81b0572936bd12af0a38092a0a3e2ff8"
                         "bdc1daf77ff892659dce1755cae14142",
                  got[:16])

        # --- 2. Hinting: old permic letters, token, bands
        pe = src("permic.tsharp", PERMIC_SRC)
        rc, out, err = run(["--no-config", pe,
                            "--input-font", str(PERMIC),
                            "-o", str(tmp / "permic.ttf")])
        check("hinting old permic letters (Noto Sans Old Permic)",
              rc == 0 and (tmp / "permic.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(PERMIC))
            after = TTFont(str(tmp / "permic.ttf"))
            check("permic cvt created, instructions added",
                  "cvt " not in before and "fpgm" not in before
                  and "prep" not in before
                  and list(after["cvt "].values) == [70]
                  and "fpgm" not in after
                  and "prep" not in after
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 56
                  and [instr(before, g) for g in
                       ("u10350", "u10351",
                        "u10352", "u10353")]
                  == [0, 0, 0, 0]
                  and [instr(after, g) for g in
                       ("u10350", "u10351",
                        "u10352", "u10353")]
                  == [169, 88, 55, 55])
            got = hashlib.sha256(
                (tmp / "permic.ttf").read_bytes()).hexdigest()
            check("permic bytes unchanged from baseline",
                  got == "956a15248ce9ea486f2e02ff8642a50"
                         "110174ca8bc8d7e4e671d775c5fe90d53",
                  got[:16])

        # Post names resolve as written (no fix needed).
        p = src("probe.tsharp",
                'glyph("u10350") {\n' + aligns(1) + "\n}\n"
                'glyph("u10351") {\n' + aligns(3) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(PERMIC)])
        check("u10350/u10351 post names resolve",
              rc == 0, (out + err)[:160])
        p = src("probe.tsharp",
                'glyph("uni10400") {\n' + aligns(2) + "\n}\n"
                'glyph("uni10401") {\n' + aligns(1) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(DESERET)])
        check("uni10400/uni10401 post names resolve",
              rc == 0, (out + err)[:160])

        # --- 3. Modify Noto Sans Deseret long-i/long-e ---
        mod = src("modify.tsharp", DESERET_SRC)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(DESERET), "-o",
                            str(tmp / "modified.ttf")])
        check("modify Noto Sans Deseret capital-long-i+e",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(DESERET))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify appended instructions, kept glyphs",
                  instr(before, "uni10400") == 62
                  and instr(after, "uni10400") == 123
                  and instr(before, "uni10401") == 63
                  and instr(after, "uni10401") == 118
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 85
                  and list(after["cvt "].values)
                  == list(before["cvt "].values))
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "361a01b8a675dbdce649f10ae8b29f38"
                         "57ac227e7038fe35a2de7e06288a2567",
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
        for t in ("image", "pixel", "kernel",
                  "convolution", "sobel", "grayscale",
                  "bitmap", "framebuffer", "canvas",
                  "filter", "blur", "sharpen", "edge_map"):
            diag(f"TH001 {t} decl explained",
                 f"{t} x;\n" + H,
                 f"`{t}` 型はありません。画像・カーネル・フィルタ型自体が無く")
        for t in ("image", "kernel", "convolution",
                  "sobel", "grayscale", "bitmap", "filter"):
            diag(f"TH051 var {t} explained",
                 f"prep {{ var x: {t} = 0; }}\n" + H,
                 f"`{t}` 型はありません。画素は",
                 absent="もしかして")
        for fn in ("convolve", "convolution", "sobel",
                   "blur", "sharpen", "grayscale",
                   "edge_detect", "filter_image"):
            diag(f"TH057 {fn} explained",
                 f"prep {{ var x: int = {fn}(1); }}\n" + H,
                 f"組み込み関数 `{fn}` はありません。"
                 "畳み込みは while ループで")
        for field in ("pixels", "pixel", "kernel",
                      "width", "height", "rows", "cols",
                      "channels", "stride", "convolution",
                      "sobel", "blurred", "grayscale"):
            diag(f"TH059 {field} is tape elements",
                 "tape<int, 25> img;\n"
                 f"prep {{ var x: int = img.{field}; }}\n" + H,
                 f"tape に `.{field}` フィールドはありません"
                 "（画像・",
                 absent="もしかして")
        for sel in ("OldPermic", "Permic", "An", "Bur",
                    "Gai", "Doi", "Zhoi", "Koke",
                    "Menoe", "Ef", "Ya", "Ia"):
            diag(f"TH004 permic {sel} is contours",
                 f'glyph("\U00010350") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "古代ペルミ文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        for sel in ("Deseret", "LongI", "LongE",
                    "CapitalLongI", "SmallLongE",
                    "ShortOo", "Pee", "Ef", "Thee",
                    "Er", "Eng", "Oi"):
            diag(f"TH004 deseret {sel} is contours",
                 f'glyph("\U00010400") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "デセレット文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        # Mandaic / Tifinagh guidance unchanged.
        diag("TH004 mandaic An unchanged",
             'glyph("\u084d") { An.AlignToGrid(); '
             + ONE + " }\n",
             "`An` セレクタはありません。"
             "マンダ文字は文字名では選べず",
             args=outline)
        diag("TH004 tifinagh Ya unchanged",
             'glyph("\u2d30") { Ya.AlignToGrid(); '
             + ONE + " }\n",
             "`Ya` セレクタはありません。"
             "ティフィナグ文字は文字名では選べず",
             args=outline)
        for name, char, post in (
                ("old-permic-an", "\U00010350", "u10350"),
                ("old-permic-bur", "\U00010351", "u10351"),
                ("old-permic-gai", "\U00010352", "u10352"),
                ("old-permic-doi", "\U00010353", "u10353"),
                ("old-permic-ia", "\U00010375", "u10375"),
                ("old-permic-combining-an",
                 "\U00010376", "u10376"),
                ("old-permic-combining-sii",
                 "\U0001037a", "u1037A"),
                ("deseret-capital-long-i",
                 "\U00010400", "uni10400"),
                ("deseret-capital-long-e",
                 "\U00010401", "uni10401"),
                ("deseret-capital-pee",
                 "\U00010411", "uni10411"),
                ("deseret-capital-ef",
                 "\U00010419", "uni10419"),
                ("deseret-capital-ew",
                 "\U00010427", "uni10427"),
                ("deseret-small-long-i",
                 "\U00010428", "uni10428"),
                ("deseret-small-ew",
                 "\U0001044f", "uni1044F")):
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
