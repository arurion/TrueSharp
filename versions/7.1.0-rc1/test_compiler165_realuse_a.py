#!/usr/bin/env python3
"""compiler165 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on examples
different from compiler130-164 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck, Langton's ant, Minsky
machine, abelian sandpile, busy beaver, Tower of Hanoi,
Josephus, KMP, Dijkstra, knapsack, BFS maze, Kruskal,
Levenshtein, Mandelbrot, 8-queens, perceptron, Huffman,
CRC-16, toy RSA, xorshift shuffle, quicksort, heapsort,
mergesort, radix sort, Floyd-Warshall, sieve, Sobel
convolution, Base64 encoding, run-length encoding,
LEB128 varint encoding, UTF-8 encoding):

1. Turing-complete play: Hamming(7,4) error correction.
   Data bits [1, 0, 1, 1] in tape<int, 4> are encoded
   into tape<int, 7> (codeword [0, 1, 1, 0, 0, 1, 1],
   parity bits as sums % 2, while loops, no recursion),
   bit 5 (index 4) is flipped, the syndrome
   s1 + s2 * 2 + s3 * 4 = 5 locates the error, it is
   flipped back, and the decoded value 11, weighted
   checksum 18 and codeword integer 51 are verified
   against an independent Python implementation.
   Outline borrowed from Liberation Mono Regular
   (UPEM 2048) glyph ? (2 contours; every UPEM 2048
   outline font on this machine has been used by
   compiler130-164, so the file is reused with a glyph
   and role not used before -- it previously only
   supplied brackets for hinting in compiler141, @ for
   LEB128 in compiler163 and # for UTF-8 in
   compiler164).
2. Easier hinting: Hanunoo letters a/i/u/ka in Noto
   Sans Hanunoo Regular (UPEM 1000, 48 glyphs, no
   cvt/fpgm/prep/instructions at all initially;
   contours 1/2/1/2), ppem bands on a, a stem token
   70.funits on i (VerticalPair.Leftmost.Width), via
   Modify keep-append.  A cvt holding just [70] is
   created; still no fpgm/prep.  That file had not
   been used before (checked against compiler130-164
   tests and reports).
3. Modifying an existing font: Noto Sans Osmanya
   Regular (UPEM 1000, 45 glyphs, already hinted with
   cvt/fpgm/prep) glyphs u10480 (letter alef,
   2 contours, 42->103 bytes) and u10483 (letter ja,
   1 contour, 74->129 bytes), keep-append; glyph
   count and cvt unchanged.  That file had not been
   used before.

Friction found was diagnostic, not semantic.  Probing the
natural next spellings showed bare/generic diagnostics
for: hamming/codeword/parity/syndrome/ecc/bit/bits/
data_bits/parity_bit/hamming74/sec/secded declarations
(bare TH001; checksum already explained itself in the
CRC context), the same names minus hamming74/sec/secded
as var types (bare TH051, except bit/bits which
did-you-meaned to int/funits), hamming_encode/
hamming_decode/encode_hamming/parity_bit/syndrome_of/
correct_error/error_correct/ecc_encode/popcount/
parity_of/check_parity/flip_bit builtins (bare TH057),
tape fields parity/syndrome/codeword/data_bits/
parity_bits/hamming/ecc/corrected (bare TH059;
.checksum/.errors already explained themselves in the
CRC / perceptron contexts), Hanunoo/Pamudpod/Ka/Nga/
VowelSign and Osmanya/Alef/Ba/Ja/Shiin/Waw/Aa
selectors (generic TH004; Ka/Ga/Ta/Da/Na/Pa/Ba/Ma/Ya/
Ra/La/Wa/Sa/Ha/A/I/U/VowelSign and Ba/Ta/Ja/Xa/Ra/Sa/
Ga/Fa/Ha/Ya/Waw/Aa/Ee/Oo/A/E/I/O/U are shared with
other scripts or plain English, so the glyph range on
the line decides), and glyph("hanunoo-a"/"hanunoo-ka"/
"osmanya-alef"/"osmanya-ja") (generic TH071).  Bare
letter names are not decoded in TH071.  These tests
pin the diag-catalog fixes; normal-input output bytes
are unchanged (hashes compared against the pre-edit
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
HANUNOO = Path("/usr/share/fonts/truetype/noto/"
               "NotoSansHanunoo-Regular.ttf")
OSMANYA = Path("/usr/share/fonts/truetype/noto/"
               "NotoSansOsmanya-Regular.ttf")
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


HAMMING = """\
tape<int, 4> data;
tape<int, 7> code;
tape<int, 7> received;
tape<int, 4> decoded;
tape<int, 4> stats;
prep {
  data[0] = 1; data[1] = 0; data[2] = 1; data[3] = 1;
  code[0] = (data[0] + data[1] + data[3]) % 2;
  code[1] = (data[0] + data[2] + data[3]) % 2;
  code[2] = data[0];
  code[3] = (data[1] + data[2] + data[3]) % 2;
  code[4] = data[1]; code[5] = data[2]; code[6] = data[3];
  var i: int = 0;
  while (i < 7) { received[i] = code[i]; i = i + 1; }
  received[4] = 1 - received[4];
  var s1: int = (received[0] + received[2]
    + received[4] + received[6]) % 2;
  var s2: int = (received[1] + received[2]
    + received[5] + received[6]) % 2;
  var s3: int = (received[3] + received[4]
    + received[5] + received[6]) % 2;
  var syndrome: int = s1 + s2 * 2 + s3 * 4;
  if (syndrome > 0) {
    received[syndrome - 1] = 1 - received[syndrome - 1];
  }
  decoded[0] = received[2]; decoded[1] = received[4];
  decoded[2] = received[5]; decoded[3] = received[6];
  var checksum: int = 0;
  var j: int = 0;
  while (j < 7) {
    checksum = checksum + received[j] * (j + 1);
    j = j + 1;
  }
  stats[0] = syndrome;
  stats[1] = decoded[0] * 8 + decoded[1] * 4
    + decoded[2] * 2 + decoded[3];
  stats[2] = checksum;
  stats[3] = code[0] * 64 + code[1] * 32 + code[2] * 16
    + code[3] * 8 + code[4] * 4 + code[5] * 2 + code[6];
}
glyph("?") {
""" + aligns(2) + """
  compute {
    Contour[0].Extremes.Left.ShiftX(cast<px>(stats[2] % 4));
  }
}
glyph("space") {}
"""

HANUNOO_SRC = f"""\
tokens {{
  val stem = 70.funits;
}}
glyph("\u1720") {{
{aligns(1)}
  when (ppem) {{
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }}
}}
glyph("\u1721") {{
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
{aligns(2, skip=((0, "Left"),))}
}}
glyph("\u1722") {{
{aligns(1)}
}}
glyph("\u1723") {{
{aligns(2)}
}}
"""

OSMANYA_SRC = f"""\
glyph("\U00010480") {{
{aligns(2)}
}}
glyph("\U00010483") {{
{aligns(1)}
}}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')


def main():
    for label, font in (("LiberationMono", LIB_MONO),
                        ("NotoSansHanunoo", HANUNOO),
                        ("NotoSansOsmanya", OSMANYA)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent Hamming(7,4) cross-check.
    d = [1, 0, 1, 1]
    code = [(d[0] + d[1] + d[3]) % 2,
            (d[0] + d[2] + d[3]) % 2, d[0],
            (d[1] + d[2] + d[3]) % 2, d[1], d[2], d[3]]
    recv = code[:]
    recv[4] = 1 - recv[4]
    syn = ((recv[0] + recv[2] + recv[4] + recv[6]) % 2
           + 2 * ((recv[1] + recv[2] + recv[5]
                   + recv[6]) % 2)
           + 4 * ((recv[3] + recv[4] + recv[5]
                   + recv[6]) % 2))
    recv[syn - 1] = 1 - recv[syn - 1]
    check("hamming simulation: code, syndrome, decode",
          code == [0, 1, 1, 0, 0, 1, 1] and syn == 5
          and recv == code
          and [recv[2], recv[4], recv[5], recv[6]] == d
          and recv[2] * 8 + recv[4] * 4 + recv[5] * 2
          + recv[6] == 11
          and sum(b * (i + 1)
                  for i, b in enumerate(recv)) == 18
          and sum(b << (6 - i)
                  for i, b in enumerate(code)) == 51,
          f"{code} syn={syn}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: Hamming(7,4) -------
        ham_src = src("hamming.tsharp", HAMMING)
        rc, out, err = run(["--no-config", ham_src,
                            "--outline-font", str(LIB_MONO),
                            "-o", str(tmp / "hamming.ttf")])
        check("hamming standalone (Liberation Mono ?)",
              rc == 0 and (tmp / "hamming.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "hamming.ttf"))
            check("hamming glyphs + instructions + prep",
                  f.getGlyphOrder() == [".notdef", "?", "space"]
                  and instr(f, "?") == 114
                  and len(f["prep"].program.bytecode) == 2108
                  and (tmp / "hamming.ttf").stat().st_size
                  == 6264,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "hamming.ttf").read_bytes()).hexdigest()
            check("hamming bytes unchanged from baseline",
                  got == "4c1ab588bb819bb279090d4f5d8accf4"
                         "debd274c39a36e33273b330c0da5221b",
                  got[:16])

        # --- 2. Hinting: hanunoo letters -----------------
        han = src("hanunoo.tsharp", HANUNOO_SRC)
        rc, out, err = run(["--no-config", han,
                            "--input-font", str(HANUNOO),
                            "-o", str(tmp / "hanunoo.ttf")])
        check("hinting hanunoo (Noto Sans Hanunoo)",
              rc == 0 and (tmp / "hanunoo.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(HANUNOO))
            after = TTFont(str(tmp / "hanunoo.ttf"))
            check("hanunoo cvt created, instructions added",
                  "cvt " not in before and "fpgm" not in before
                  and "prep" not in before
                  and list(after["cvt "].values) == [70]
                  and "fpgm" not in after
                  and "prep" not in after
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 48
                  and [instr(before, g) for g in
                       ("uni1720", "uni1721", "uni1722",
                        "uni1723")]
                  == [0, 0, 0, 0]
                  and [instr(after, g) for g in
                       ("uni1720", "uni1721", "uni1722",
                        "uni1723")]
                  == [169, 78, 55, 61]
                  and (tmp / "hanunoo.ttf").stat().st_size
                  == 8232)
            got = hashlib.sha256(
                (tmp / "hanunoo.ttf").read_bytes()).hexdigest()
            check("hanunoo bytes unchanged from baseline",
                  got == "157581ba366f16caf2810e4843f4ad9d"
                         "9fb9e2632dceed200baeff8172a19945",
                  got[:16])

        # Post names resolve as written (no fix needed).
        p = src("probe.tsharp",
                'glyph("uni1720") {\n' + aligns(1) + "\n}\n"
                'glyph("uni1721") {\n' + aligns(2) + "\n}\n"
                'glyph("uni1722") {\n' + aligns(1) + "\n}\n"
                'glyph("uni1723") {\n' + aligns(2) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(HANUNOO)])
        check("uni1720-uni1723 post names resolve",
              rc == 0, (out + err)[:160])
        p = src("probe.tsharp",
                'glyph("u10480") {\n' + aligns(2) + "\n}\n"
                'glyph("u10483") {\n' + aligns(1) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(OSMANYA)])
        check("u10480/u10483 post names resolve",
              rc == 0, (out + err)[:160])

        # --- 3. Modify Noto Sans Osmanya alef/ja ---------
        mod = src("modify.tsharp", OSMANYA_SRC)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(OSMANYA), "-o",
                            str(tmp / "modified.ttf")])
        check("modify Noto Sans Osmanya alef+ja",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(OSMANYA))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify appended instructions, kept glyphs",
                  instr(before, "u10480") == 42
                  and instr(after, "u10480") == 103
                  and instr(before, "u10483") == 74
                  and instr(after, "u10483") == 129
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 45
                  and list(after["cvt "].values)
                  == list(before["cvt "].values)
                  and (tmp / "modified.ttf").stat().st_size
                  == 17084)
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "5b37956e820f1f3161377d3289772057"
                         "4e251b5edcfe042ac92f56cc7ea6f79e",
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
        for t in ("hamming", "codeword", "parity",
                  "syndrome", "ecc", "bit", "bits",
                  "data_bits", "parity_bit", "hamming74",
                  "sec", "secded"):
            diag(f"TH001 {t} decl explained",
                 f"{t} x;\n" + H,
                 f"`{t}` 型はありません。"
                 "誤り訂正符号・ビット列型自体が無く")
        for t in ("hamming", "codeword", "parity",
                  "syndrome", "ecc", "bit", "bits",
                  "data_bits", "parity_bit"):
            diag(f"TH051 var {t} explained",
                 f"prep {{ var x: {t} = 0; }}\n" + H,
                 f"`{t}` 型はありません。"
                 "データビット・符号語・訂正後は",
                 absent="もしかして")
        for fn in ("hamming_encode", "hamming_decode",
                   "encode_hamming", "parity_bit",
                   "syndrome_of", "correct_error",
                   "error_correct", "ecc_encode",
                   "popcount", "parity_of",
                   "check_parity", "flip_bit"):
            diag(f"TH057 {fn} explained",
                 f"prep {{ var x: int = {fn}(1); }}\n" + H,
                 f"組み込み関数 `{fn}` はありません。"
                 "Hamming符号化・誤り訂正は while")
        for field in ("parity", "syndrome", "codeword",
                      "data_bits", "parity_bits",
                      "hamming", "ecc", "corrected"):
            diag(f"TH059 {field} is tape elements",
                 "tape<int, 7> data;\n"
                 f"prep {{ var x: int = data.{field}; }}\n" + H,
                 f"tape に `.{field}` フィールドはありません"
                 "（誤り訂正符号・",
                 absent="もしかして")
        for sel in ("Hanunoo", "Pamudpod", "Ka", "Nga",
                    "Ta", "Pa", "Ba", "Ma", "Wa", "Sa",
                    "Ha", "VowelSign"):
            diag(f"TH004 hanunoo {sel} is contours",
                 f'glyph("\u1720") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "Hanunoo文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        for sel in ("Osmanya", "Alef", "Ba", "Ta", "Ja",
                    "Xa", "Kha", "Deel", "Shiin", "Dha",
                    "Cayn", "Qaaf", "Waw", "Aa"):
            diag(f"TH004 osmanya {sel} is contours",
                 f'glyph("\U00010480") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "Osmanya文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        # Shared names still resolve by the glyph line:
        # Buhid Ka, Bassa Vah Ba and Elbasan A unchanged.
        diag("TH004 buhid Ka unchanged",
             'glyph("\u1740") { Ka.AlignToGrid(); '
             + ONE + " }\n",
             "`Ka` セレクタはありません。"
             "Buhid文字は文字名では選べず",
             args=outline)
        diag("TH004 bassa vah Ba unchanged",
             'glyph("\U00016ad0") { Ba.AlignToGrid(); '
             + ONE + " }\n",
             "`Ba` セレクタはありません。"
             "Bassa Vah文字は文字名では選べず",
             args=outline)
        diag("TH004 elbasan A unchanged",
             'glyph("\U00010500") { A.AlignToGrid(); '
             + ONE + " }\n",
             "`A` セレクタはありません。"
             "Elbasan文字は文字名では選べず",
             args=outline)
        for name, char, post in (
                ("hanunoo-a", "\u1720", "uni1720"),
                ("hanunoo-i", "\u1721", "uni1721"),
                ("hanunoo-ka", "\u1723", "uni1723"),
                ("hanunoo-nga", "\u1725", "uni1725"),
                ("hanunoo-pa", "\u1729", "uni1729"),
                ("hanunoo-ha", "\u1731", "uni1731"),
                ("hanunoo-vowel-sign-i",
                 "\u1732", "uni1732"),
                ("hanunoo-sign-pamudpod",
                 "\u1734", "uni1734"),
                ("osmanya-alef",
                 "\U00010480", "u10480"),
                ("osmanya-ba",
                 "\U00010481", "u10481"),
                ("osmanya-ja",
                 "\U00010483", "u10483"),
                ("osmanya-shiin",
                 "\U00010489", "u10489"),
                ("osmanya-qaaf",
                 "\U0001048e", "u1048E"),
                ("osmanya-aa",
                 "\U0001049b", "u1049B"),
                ("osmanya-oo",
                 "\U0001049d", "u1049D"),
                ("osmanya-digit-zero",
                 "\U000104a0", "u104A0")):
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
