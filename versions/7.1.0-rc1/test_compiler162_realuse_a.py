#!/usr/bin/env python3
"""compiler162 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on examples
different from compiler130-161 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck, Langton's ant, Minsky
machine, abelian sandpile, busy beaver, Tower of Hanoi,
Josephus, KMP, Dijkstra, knapsack, BFS maze, Kruskal,
Levenshtein, Mandelbrot, 8-queens, perceptron, Huffman,
CRC-16, toy RSA, xorshift shuffle, quicksort, heapsort,
mergesort, radix sort, Floyd-Warshall, sieve, Sobel
convolution, Base64 encoding):

1. Turing-complete play: run-length encoding of the 10
   input codes of "aaabbbbcdd" held in tape<int, 10>,
   counted into counts/symbols tapes (runs
   (3,97) (4,98) (1,99) (2,100), while loops, no
   recursion), then decoded back into tape<int, 10>
   (10 codes, weighted checksum 5430, verified against
   an independent Python simulation).  Outline borrowed
   from IPAGothic (fonts-japanese-gothic.ttf, UPEM 2048)
   glyph # (2 contours; that file had not been used
   before).
2. Easier hinting: old north arabian letters
   heh/lam/hah/meem in Noto Sans Old North Arabian
   Regular (UPEM 1000, 37 glyphs, no cvt/fpgm/prep/
   instructions at all initially; contours 1/1/1/1),
   ppem bands on heh, a stem token 70.funits on lam
   (VerticalPair.Leftmost.Width), via Modify
   keep-append.  A cvt holding just [70] is created;
   still no fpgm/prep.  That file had not been used
   before.
3. Modifying an existing font: Noto Sans Shavian
   Regular (UPEM 1000, 53 glyphs, already hinted with
   cvt/fpgm/prep) glyphs u10450 (letter peep, 1
   contour, 64->119 bytes) and u10459 (letter hung, 2
   contours, 29->90 bytes), keep-append; glyph count
   and cvt unchanged.  That file had not been used
   before.

Friction found was diagnostic, not semantic.  Probing the
natural next spellings showed bare/generic diagnostics
for: rle/runs/runlength/compress/compression/packed/
pair/pairs/symbol/symbols/count/counts/repeats/sequence
declarations (bare TH001; run/repeat already explained
themselves), the same names minus pair plus repeat as
var types (bare TH051; pair is the kerning keyword and
was bare TH001, run already explained itself in the
mergesort context), rle_encode/encode_rle/run_length_encode/
compress_rle/rle_decode/decode_rle/run_length_decode/
decompress_rle/pack_runs/unpack_runs builtins (bare
TH057; encode/decode already explained themselves in the
Huffman context), tape fields runs/symbols/packed/
compressed/runlength/repeats/pairs/run_count/
encoded_length (bare TH059; .counts already explained
itself in the radix context and .count as tape length),
OldNorthArabian/Heh/Lam/Meem/Alef and Shavian/Peep/
Hung/Array/Ear selectors (generic TH004; Waw/Alef/Ain/
NumberOne/Nun and So/If/On/Up/Or/Are/Ear are shared
with other scripts or plain English, so the glyph range
on the line decides), and glyph("old-north-arabian-heh"/
"shavian-peep"/"shavian-ha-ha") (generic TH071).  Bare
letter names are not decoded in TH071.  These tests pin
the diag-catalog fixes; normal-input output bytes are
unchanged (hashes compared against the pre-edit
baseline).  Not a GA/freeze/completion declaration.
"""
from __future__ import annotations
import hashlib, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
IPA_GOTHIC = Path("/usr/share/fonts/truetype/"
                  "fonts-japanese-gothic.ttf")
IPA_P = Path("/usr/share/fonts/opentype/ipafont-gothic/ipagp.ttf")
ONA = Path("/usr/share/fonts/truetype/noto/"
           "NotoSansOldNorthArabian-Regular.ttf")
SHAVIAN = Path("/usr/share/fonts/truetype/noto/"
               "NotoSansShavian-Regular.ttf")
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


DATA = list(b"aaabbbbcdd")
_INIT = "\n".join(f"  data[{i}] = {v};" for i, v in enumerate(DATA))

RLE = f"""\
tape<int, 10> data;
tape<int, 4> counts;
tape<int, 4> symbols;
tape<int, 10> decoded;
tape<int, 4> stats;
prep {{
{_INIT}
  var runs: int = 0;
  var i: int = 0;
  while (i < 10) {{
    var sym: int = data[i];
    var cnt: int = 1;
    i = i + 1;
    while (i < 10 && data[i] == sym) {{
      cnt = cnt + 1;
      i = i + 1;
    }}
    counts[runs] = cnt;
    symbols[runs] = sym;
    runs = runs + 1;
  }}
  var pos: int = 0;
  var r: int = 0;
  var checksum: int = 0;
  while (r < runs) {{
    var k: int = 0;
    while (k < counts[r]) {{
      decoded[pos] = symbols[r];
      checksum = checksum + symbols[r] * (pos + 1);
      pos = pos + 1;
      k = k + 1;
    }}
    r = r + 1;
  }}
  stats[0] = runs; stats[1] = pos;
  stats[2] = checksum; stats[3] = counts[1];
}}
glyph("#") {{
""" + aligns(2) + """
  compute {
    Contour[0].Extremes.Left.ShiftX(cast<px>(stats[2] % 4));
  }
}
glyph("space") {}
"""

ONA_SRC = f"""\
tokens {{
  val stem = 70.funits;
}}
glyph("\U00010a80") {{
{aligns(1)}
  when (ppem) {{
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }}
}}
glyph("\U00010a81") {{
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
{aligns(1, skip=((0, "Left"),))}
}}
glyph("\U00010a82") {{
{aligns(1)}
}}
glyph("\U00010a83") {{
{aligns(1)}
}}
"""

SHAVIAN_SRC = f"""\
glyph("\U00010450") {{
{aligns(1)}
}}
glyph("\U00010459") {{
{aligns(2)}
}}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')


def main():
    for label, font in (("IPAGothic", IPA_GOTHIC),
                        ("NotoSansOldNorthArabian", ONA),
                        ("NotoSansShavian", SHAVIAN)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent RLE cross-check.
    runs = []
    for v in DATA:
        if runs and runs[-1][1] == v:
            runs[-1][0] += 1
        else:
            runs.append([1, v])
    decoded = [s for c, s in runs for _ in range(c)]
    check("rle simulation: runs, decode, checksum",
          runs == [[3, 97], [4, 98], [1, 99], [2, 100]]
          and decoded == DATA
          and sum(v * (i + 1)
                  for i, v in enumerate(decoded)) == 5430,
          f"{runs}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: RLE ----------------
        rle_src = src("rle.tsharp", RLE)
        rc, out, err = run(["--no-config", rle_src,
                            "--outline-font", str(IPA_GOTHIC),
                            "-o", str(tmp / "rle.ttf")])
        check("rle standalone (IPAGothic #)",
              rc == 0 and (tmp / "rle.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "rle.ttf"))
            check("rle glyphs + instructions + prep",
                  f.getGlyphOrder() == [".notdef", "#", "space"]
                  and instr(f, "#") == 114
                  and len(f["prep"].program.bytecode) == 738,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "rle.ttf").read_bytes()).hexdigest()
            check("rle bytes unchanged from baseline",
                  got == "49886772db8164fee87ba12eeffa9dd1"
                         "2555aee3601afeba32b4bcef76fdf06c",
                  got[:16])

        # --- 2. Hinting: old north arabian letters -------
        ona = src("ona.tsharp", ONA_SRC)
        rc, out, err = run(["--no-config", ona,
                            "--input-font", str(ONA),
                            "-o", str(tmp / "ona.ttf")])
        check("hinting old north arabian (Noto Sans Old "
              "North Arabian)",
              rc == 0 and (tmp / "ona.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(ONA))
            after = TTFont(str(tmp / "ona.ttf"))
            check("ona cvt created, instructions added",
                  "cvt " not in before and "fpgm" not in before
                  and "prep" not in before
                  and list(after["cvt "].values) == [70]
                  and "fpgm" not in after
                  and "prep" not in after
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 37
                  and [instr(before, g) for g in
                       ("u10A80", "u10A81", "u10A82",
                        "u10A83")]
                  == [0, 0, 0, 0]
                  and [instr(after, g) for g in
                       ("u10A80", "u10A81", "u10A82",
                        "u10A83")]
                  == [169, 84, 55, 55])
            got = hashlib.sha256(
                (tmp / "ona.ttf").read_bytes()).hexdigest()
            check("ona bytes unchanged from baseline",
                  got == "cc00e07952513792b3fcf80be0172d34"
                         "ee101aca2fb51ef19fa46cbc661aaf25",
                  got[:16])

        # Post names resolve as written (no fix needed).
        p = src("probe.tsharp",
                'glyph("u10A80") {\n' + aligns(1) + "\n}\n"
                'glyph("u10A81") {\n' + aligns(1) + "\n}\n"
                'glyph("u10A82") {\n' + aligns(1) + "\n}\n"
                'glyph("u10A83") {\n' + aligns(1) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(ONA)])
        check("u10A80..u10A83 post names resolve",
              rc == 0, (out + err)[:160])
        p = src("probe.tsharp",
                'glyph("u10450") {\n' + aligns(1) + "\n}\n"
                'glyph("u10459") {\n' + aligns(2) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(SHAVIAN)])
        check("u10450/u10459 post names resolve",
              rc == 0, (out + err)[:160])

        # --- 3. Modify Noto Sans Shavian peep/hung -------
        mod = src("modify.tsharp", SHAVIAN_SRC)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(SHAVIAN), "-o",
                            str(tmp / "modified.ttf")])
        check("modify Noto Sans Shavian peep+hung",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(SHAVIAN))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify appended instructions, kept glyphs",
                  instr(before, "u10450") == 64
                  and instr(after, "u10450") == 119
                  and instr(before, "u10459") == 29
                  and instr(after, "u10459") == 90
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 53
                  and list(after["cvt "].values)
                  == list(before["cvt "].values))
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "19ddb2c7dcd356a2f905e9045e5b5018"
                         "75902b353cf9692cab65b74a37c6eae3",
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
        for t in ("rle", "runs", "runlength", "compress",
                  "compression", "packed", "pair", "pairs",
                  "symbol", "symbols", "count", "counts",
                  "repeats", "sequence"):
            diag(f"TH001 {t} decl explained",
                 f"{t} x;\n" + H,
                 f"`{t}` 型はありません。圧縮・ラン・組・列型自体が無く")
        for t in ("rle", "runs", "runlength", "compress",
                  "compression", "packed", "pairs",
                  "symbol", "symbols", "count", "counts",
                  "repeats", "sequence", "repeat"):
            diag(f"TH051 var {t} explained",
                 f"prep {{ var x: {t} = 0; }}\n" + H,
                 f"`{t}` 型はありません。入力記号・",
                 absent="もしかして")
        # pair is the kerning keyword (TH001, not TH051);
        # run already explains itself (mergesort context).
        diag("TH001 var pair explained",
             "prep { var x: pair = 0; }\n" + H,
             "`pair` 型はありません（pair は"
             "カーニング指定の予約語です）")
        diag("TH051 var run unchanged",
             "prep { var x: run = 0; }\n" + H,
             "`run` 型はありません。対象列と"
             "補助配列は tape の要素")
        for fn in ("rle_encode", "encode_rle",
                   "run_length_encode", "compress_rle",
                   "rle_decode", "decode_rle",
                   "run_length_decode", "decompress_rle",
                   "pack_runs", "unpack_runs"):
            diag(f"TH057 {fn} explained",
                 f"prep {{ var x: int = {fn}(1); }}\n" + H,
                 f"組み込み関数 `{fn}` はありません。"
                 "ランレングス符号化は while ループで")
        for field in ("runs", "symbols", "packed",
                      "compressed", "runlength", "repeats",
                      "pairs", "run_count",
                      "encoded_length"):
            diag(f"TH059 {field} is tape elements",
                 "tape<int, 10> data;\n"
                 f"prep {{ var x: int = data.{field}; }}\n" + H,
                 f"tape に `.{field}` フィールドはありません"
                 "（圧縮・ラン・",
                 absent="もしかして")
        for sel in ("OldNorthArabian", "NorthArabian",
                    "Heh", "Lam", "Hah", "Meem", "Qaf",
                    "Es2", "Alef", "Geem", "NumberTen",
                    "Waw"):
            diag(f"TH004 ona {sel} is contours",
                 f'glyph("\U00010a80") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "古代北アラビア文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        for sel in ("Shavian", "Peep", "Tot", "Kick",
                    "Fee", "Thigh", "Hung", "HaHa",
                    "Loll", "Mime", "Array", "Ear"):
            diag(f"TH004 shavian {sel} is contours",
                 f'glyph("\U00010450") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "Shavian文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        # Old South Arabian guidance unchanged on its line.
        diag("TH004 old south arabian Waw unchanged",
             'glyph("\U00010a65") { Waw.AlignToGrid(); '
             + ONE + " }\n",
             "`Waw` セレクタはありません。"
             "古代南アラビア文字は文字名では選べず",
             args=outline)
        for name, char, post in (
                ("old-north-arabian-heh",
                 "\U00010a80", "u10A80"),
                ("old-north-arabian-lam",
                 "\U00010a81", "u10A81"),
                ("old-north-arabian-hah",
                 "\U00010a82", "u10A82"),
                ("old-north-arabian-meem",
                 "\U00010a83", "u10A83"),
                ("old-north-arabian-es-2",
                 "\U00010a86", "u10A86"),
                ("old-north-arabian-alef",
                 "\U00010a91", "u10A91"),
                ("old-north-arabian-number-twenty",
                 "\U00010a9f", "u10A9F"),
                ("shavian-peep",
                 "\U00010450", "u10450"),
                ("shavian-tot",
                 "\U00010451", "u10451"),
                ("shavian-hung",
                 "\U00010459", "u10459"),
                ("shavian-ha-ha",
                 "\U00010463", "u10463"),
                ("shavian-array",
                 "\U0001047c", "u1047C"),
                ("shavian-ear",
                 "\U0001047d", "u1047D"),
                ("shavian-yew",
                 "\U0001047f", "u1047F")):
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
