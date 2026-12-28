#!/usr/bin/env python3
"""compiler159 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on examples
different from compiler130-158 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck, Langton's ant, Minsky
machine, abelian sandpile, busy beaver, Tower of Hanoi,
Josephus, KMP, Dijkstra, knapsack, BFS maze, Kruskal,
Levenshtein, Mandelbrot, 8-queens, perceptron, Huffman,
CRC-16, toy RSA, xorshift shuffle, quicksort, heapsort,
mergesort, radix sort, Floyd-Warshall):

1. Turing-complete play: sieve of Eratosthenes up to 100
   (composite table flattened into tape<int, 101>, nested
   while loops, no recursion) giving 25 primes summing to
   1060, largest 97, 74 marked composites, verified
   against an independent Python simulation (the prime
   list itself is pinned too).  Outline borrowed from
   DejaVu Serif Bold (UPEM 2048) glyph P (2 contours;
   that file was used before for G/Q outlines, not P).
2. Easier hinting: samaritan letters alaf/bit/gaman/dalat
   in Noto Sans Samaritan Regular (UPEM 1000, 68 glyphs,
   no cvt/fpgm/prep/instructions at all initially;
   contours 1/2/1/2), ppem bands on alaf, a stem token
   65.funits on bit (VerticalPair.Leftmost.Width), via
   Modify keep-append.  A cvt holding just [65] is
   created; still no fpgm/prep.  That file had not been
   used before.
3. Modifying an existing font: Noto Sans Old Turkic
   Regular (UPEM 1000, 78 glyphs, already hinted with
   cvt/fpgm/prep) glyphs u10C00 (orkhon a, 1 contour,
   41->96 bytes) and u10C01 (yenisei a, 1 contour,
   41->96 bytes), keep-append; glyph count and cvt
   unchanged.  That file had not been used before.

Friction found was diagnostic, not semantic.  Probing the
natural next spellings showed bare/generic diagnostics
for: sieve/primes/composite/multiple/divisor/factor/
eratosthenes/bitset/boolean_array declarations (bare
TH001; prime already explained itself in the RSA
context), the same names as var types (bare TH051),
sieve/primes/eratosthenes/next_prime/prime_count/
is_composite/mark_multiples builtins (bare TH057;
is_prime already explained), tape fields primes/is_prime/
composite/marked/largest/sieve/multiples (bare TH059;
.prime and .count already explained themselves in other
contexts), Samaritan/Alaf/Bit/Gaman/Dalat/In/It/Nun/
Dagesh and OldTurkic/Turkic/Orkhon/Yenisei/OrkhonA/
YeniseiA/OrkhonB/OrkhonBash selectors (sent to raw_pt;
the generic names Mim/Nun/It/In are shared with
Mandaic/Hebrew, so the glyph range on the line decides),
and glyph("samaritan-alaf"/"samaritan-mark-dagesh"/
"old-turkic-orkhon-a"/"old-turkic-yenisei-esh"/
"old-turkic-orkhon-bash") (generic TH071).  Bare letter
names are not decoded in TH071.  These tests pin the
diag-catalog fixes; normal-input output bytes are
unchanged (hashes compared against the pre-edit
baseline).  Not a GA/freeze/completion declaration.
"""
from __future__ import annotations
import hashlib, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
SERIF_B = Path("/usr/share/fonts/truetype/dejavu/"
               "DejaVuSerif-Bold.ttf")
IPA_P = Path("/usr/share/fonts/opentype/ipafont-gothic/ipagp.ttf")
SAMARITAN = Path("/usr/share/fonts/truetype/noto/"
                 "NotoSansSamaritan-Regular.ttf")
TURKIC = Path("/usr/share/fonts/truetype/noto/"
              "NotoSansOldTurkic-Regular.ttf")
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


SIEVE = """\
// Sieve of Eratosthenes up to 100.
tape<int, 101> is_composite;
tape<int, 4> stats;
prep {
  var p: int = 2;
  var marked: int = 0;
  while (p * p <= 100) {
    if (is_composite[p] == 0) {
      var m: int = p * p;
      while (m <= 100) {
        if (is_composite[m] == 0) { marked = marked + 1; }
        is_composite[m] = 1;
        m = m + p;
      }
    }
    p = p + 1;
  }
  var count: int = 0;
  var total: int = 0;
  var largest: int = 0;
  var i: int = 2;
  while (i <= 100) {
    if (is_composite[i] == 0) {
      count = count + 1;
      total = total + i;
      largest = i;
    }
    i = i + 1;
  }
  stats[0] = count; stats[1] = total;
  stats[2] = largest; stats[3] = marked;
}
glyph("P") {
""" + aligns(2) + """
  compute {
    Contour[0].Extremes.Left.ShiftX(cast<px>(stats[0] % 4));
  }
}
glyph("space") {}
"""

SAMARITAN_SRC = f"""\
tokens {{
  val stem = 65.funits;
}}
glyph("\u0800") {{
{aligns(1)}
  when (ppem) {{
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }}
}}
glyph("\u0801") {{
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
{aligns(2, skip=((0, "Left"),))}
}}
glyph("\u0802") {{
{aligns(1)}
}}
glyph("\u0803") {{
{aligns(2)}
}}
"""

TURKIC_SRC = f"""\
glyph("\U00010c00") {{
{aligns(1)}
}}
glyph("\U00010c01") {{
{aligns(1)}
}}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')


def main():
    for label, font in (("DejaVuSerifBold", SERIF_B),
                        ("NotoSansSamaritan", SAMARITAN),
                        ("NotoSansOldTurkic", TURKIC)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent sieve cross-check.
    comp = [0] * 101
    marked, p = 0, 2
    while p * p <= 100:
        if comp[p] == 0:
            m = p * p
            while m <= 100:
                if comp[m] == 0:
                    marked += 1
                comp[m] = 1
                m += p
        p += 1
    primes = [i for i in range(2, 101) if comp[i] == 0]
    check("sieve simulation: primes, count, sum, marked",
          primes == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29,
                     31, 37, 41, 43, 47, 53, 59, 61, 67,
                     71, 73, 79, 83, 89, 97]
          and len(primes) == 25
          and sum(primes) == 1060
          and max(primes) == 97
          and marked == 74,
          f"{primes} marked={marked}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: sieve -------------
        sv_src = src("sieve.tsharp", SIEVE)
        rc, out, err = run(["--no-config", sv_src,
                            "--outline-font", str(SERIF_B),
                            "-o", str(tmp / "sieve.ttf")])
        check("sieve standalone (DejaVu Serif Bold P)",
              rc == 0 and (tmp / "sieve.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "sieve.ttf"))
            check("sieve glyphs + instructions + prep",
                  f.getGlyphOrder() == [".notdef", "P", "space"]
                  and instr(f, "P") == 114
                  and len(f["prep"].program.bytecode) == 502,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "sieve.ttf").read_bytes()).hexdigest()
            check("sieve bytes unchanged from baseline",
                  got == "56e322fbf296c76949a22b5c15240df3"
                         "204fc5d878bbfe0efe7e27b4eec0f2f3",
                  got[:16])

        # --- 2. Hinting: samaritan letters, token, bands -
        sa = src("samaritan.tsharp", SAMARITAN_SRC)
        rc, out, err = run(["--no-config", sa,
                            "--input-font", str(SAMARITAN),
                            "-o", str(tmp / "samaritan.ttf")])
        check("hinting samaritan letters (Noto Sans Samaritan)",
              rc == 0 and (tmp / "samaritan.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(SAMARITAN))
            after = TTFont(str(tmp / "samaritan.ttf"))
            check("samaritan cvt created, instructions added",
                  "cvt " not in before and "fpgm" not in before
                  and "prep" not in before
                  and list(after["cvt "].values) == [65]
                  and "fpgm" not in after
                  and "prep" not in after
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 68
                  and [instr(before, g) for g in
                       ("uni0800", "uni0801",
                        "uni0802", "uni0803")]
                  == [0, 0, 0, 0]
                  and [instr(after, g) for g in
                       ("uni0800", "uni0801",
                        "uni0802", "uni0803")]
                  == [169, 82, 55, 61])
            got = hashlib.sha256(
                (tmp / "samaritan.ttf").read_bytes()).hexdigest()
            check("samaritan bytes unchanged from baseline",
                  got == "f1569370a222a5339b85426886f7846e"
                         "b641de38a03355a33f64461696e4729b",
                  got[:16])

        # Post names resolve as written (no fix needed).
        p = src("probe.tsharp",
                'glyph("uni0800") {\n' + aligns(1) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(SAMARITAN)])
        check("uni0800 post name resolves",
              rc == 0, (out + err)[:160])
        p = src("probe.tsharp",
                'glyph("u10C00") {\n' + aligns(1) + "\n}\n"
                'glyph("u10C01") {\n' + aligns(1) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(TURKIC)])
        check("u10C00/u10C01 post names resolve",
              rc == 0, (out + err)[:160])

        # --- 3. Modify Noto Sans Old Turkic a/a ---------
        mod = src("modify.tsharp", TURKIC_SRC)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(TURKIC), "-o",
                            str(tmp / "modified.ttf")])
        check("modify Noto Sans Old Turkic orkhon-a+yenisei-a",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(TURKIC))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify appended instructions, kept glyphs",
                  instr(before, "u10C00") == 41
                  and instr(after, "u10C00") == 96
                  and instr(before, "u10C01") == 41
                  and instr(after, "u10C01") == 96
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 78
                  and list(after["cvt "].values)
                  == list(before["cvt "].values))
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "ddf19b979097e6259438fa9236b38f4"
                         "7fd840aa52eb88aae86c5cc03776ba9e5",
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
        for t in ("sieve", "primes", "composite",
                  "multiple", "divisor", "factor",
                  "eratosthenes", "bitset",
                  "boolean_array"):
            diag(f"TH001 {t} decl explained",
                 f"{t} x;\n" + H,
                 f"`{t}` 型はありません。篩・素数表・ビット集合型自体が無く")
        for t in ("sieve", "composite", "multiple",
                  "bitset", "eratosthenes"):
            diag(f"TH051 var {t} explained",
                 f"prep {{ var x: {t} = 0; }}\n" + H,
                 f"`{t}` 型はありません。合成数表は",
                 absent="もしかして")
        for fn in ("sieve", "primes", "eratosthenes",
                   "next_prime", "prime_count",
                   "is_composite", "mark_multiples"):
            diag(f"TH057 {fn} explained",
                 f"prep {{ var x: int = {fn}(1); }}\n" + H,
                 f"組み込み関数 `{fn}` はありません。"
                 "篩は while ループで")
        for field in ("primes", "is_prime", "composite",
                      "marked", "largest", "sieve",
                      "multiples"):
            diag(f"TH059 {field} is tape elements",
                 "tape<int, 101> c;\n"
                 f"prep {{ var x: int = c.{field}; }}\n" + H,
                 f"tape に `.{field}` フィールドはありません"
                 "（篩・",
                 absent="もしかして")
        for sel in ("Samaritan", "Alaf", "Bit", "Gaman",
                    "Dalat", "Iy", "Zen", "It", "In",
                    "Nun", "Dagesh"):
            diag(f"TH004 samaritan {sel} is contours",
                 f'glyph("\u0800") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "サマリア文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        for sel in ("OldTurkic", "Turkic", "Orkhon",
                    "Yenisei", "OrkhonA", "YeniseiA",
                    "OrkhonB", "YeniseiE", "OrkhonBash"):
            diag(f"TH004 turkic {sel} is contours",
                 f'glyph("\U00010c00") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "古代テュルク文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        # Mandaic / Hatran guidance unchanged.
        diag("TH004 mandaic It unchanged",
             'glyph("\u0847") { It.AlignToGrid(); '
             + ONE + " }\n",
             "`It` セレクタはありません。"
             "マンダ文字は文字名では選べず",
             args=outline)
        diag("TH004 mandaic In unchanged",
             'glyph("\u0850") { In.AlignToGrid(); '
             + ONE + " }\n",
             "`In` セレクタはありません。"
             "マンダ文字は文字名では選べず",
             args=outline)
        diag("TH004 hatran Aleph unchanged",
             'glyph("\U000108e0") { Aleph.AlignToGrid(); '
             + ONE + " }\n",
             "`Aleph` セレクタはありません。"
             "ハトラ文字は文字名では選べず",
             args=outline)
        for name, char, post in (
                ("samaritan-alaf", "\u0800", "uni0800"),
                ("samaritan-bit", "\u0801", "uni0801"),
                ("samaritan-gaman", "\u0802", "uni0802"),
                ("samaritan-dalat", "\u0803", "uni0803"),
                ("samaritan-taaf", "\u0815", "uni0815"),
                ("samaritan-mark-dagesh",
                 "\u0819", "uni0819"),
                ("old-turkic-orkhon-a",
                 "\U00010c00", "u10C00"),
                ("old-turkic-yenisei-a",
                 "\U00010c01", "u10C01"),
                ("old-turkic-yenisei-e",
                 "\U00010c05", "u10C05"),
                ("old-turkic-orkhon-ag",
                 "\U00010c0d", "u10C0D"),
                ("old-turkic-orkhon-ent",
                 "\U00010c26", "u10C26"),
                ("old-turkic-yenisei-esh",
                 "\U00010c42", "u10C42"),
                ("old-turkic-orkhon-bash",
                 "\U00010c48", "u10C48")):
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
