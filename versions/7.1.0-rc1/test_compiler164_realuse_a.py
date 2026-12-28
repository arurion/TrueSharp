#!/usr/bin/env python3
"""compiler164 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on examples
different from compiler130-163 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck, Langton's ant, Minsky
machine, abelian sandpile, busy beaver, Tower of Hanoi,
Josephus, KMP, Dijkstra, knapsack, BFS maze, Kruskal,
Levenshtein, Mandelbrot, 8-queens, perceptron, Huffman,
CRC-16, toy RSA, xorshift shuffle, quicksort, heapsort,
mergesort, radix sort, Floyd-Warshall, sieve, Sobel
convolution, Base64 encoding, run-length encoding,
LEB128 varint encoding):

1. Turing-complete play: UTF-8 encoding of the 5 code
   points [65, 233, 8364, 12354, 128512] (A, e-acute,
   euro sign, hiragana a, grinning face) held in
   tape<int, 5>, encoded into tape<int, 13> (13 bytes,
   range branches, while loops, no recursion), then
   decoded back into tape<int, 5> (5 values, weighted
   checksum 14976, verified against Python's own UTF-8
   codec).  Outline borrowed from Liberation Mono
   Regular (UPEM 2048) glyph # (2 contours; every UPEM
   2048 outline font on this machine has been used by
   compiler130-163, so the file is reused with a glyph
   and role not used before -- it previously only
   supplied brackets for hinting in compiler141 and @
   for LEB128 in compiler163).
2. Easier hinting: Bassa Vah letters enni/ka/dhii/hwah
   in Noto Sans Bassa Vah Regular (UPEM 1000, 45
   glyphs, no cvt/fpgm/prep/instructions at all
   initially; contours 1/1/2/2), ppem bands on enni, a
   stem token 70.funits on ka
   (VerticalPair.Leftmost.Width), via Modify
   keep-append.  A cvt holding just [70] is created;
   still no fpgm/prep.  That file had not been used
   before (checked against compiler130-163 tests and
   reports).
3. Modifying an existing font: Noto Sans Buhid Regular
   (UPEM 1000, 44 glyphs, already hinted with
   cvt/fpgm/prep) glyphs uni1740 (letter a, 1 contour,
   43->98 bytes) and uni1741 (letter i, 2 contours,
   59->120 bytes), keep-append; glyph count and cvt
   unchanged.  That file had not been used before.

Friction found was diagnostic, not semantic.  Probing the
natural next spellings showed bare/generic diagnostics
for: utf8/utf_8/code_point/scalar/surrogate/utf16/
utf32/rune/char32/lead_byte/trail_byte declarations
(bare TH001; codepoint/unicode/encoding already
explained themselves in the Base64 context), the same
names minus scalar as var types (bare TH051; scalar
already explained itself as a plain int quantity),
encode_utf8/decode_utf8/utf8_encode/utf8_decode/
to_utf8/from_utf8/encode_codepoint/decode_codepoint/
codepoint_of/char_from/utf8_length/lead_byte builtins
(bare TH057; encode/decode already explained
themselves in the Huffman context, ord/chr as int
character codes), tape fields utf8/codepoints/
codepoint/unicode/scalar/surrogate/encoding/
utf8_bytes/byte_length/lead/trailing (bare TH059;
.bytes/.encoded already explained themselves in the
Base64 context), BassaVah/Enni/Ka/Mbe/Dhii/Kpah/Hwah/
Gbu/Uwu/Wadda/Oo/Ee/HighTone and Buhid/A/Ka/Ga/Nga/
Ta/Pa/Ba/Ma/Wa/Sa/Ha/VowelSign selectors (generic
TH004; Ka/Se/Fa/Wa/Ba/Pa/A/O/U/E/I and Ka/Ga/Ta/Da/
Na/Pa/Ba/Ma/Ya/Ra/La/Wa/Sa/Ha/A/I/U are shared with
other scripts or plain English, so the glyph range on
the line decides), and glyph("bassa-vah-enni"/
"bassa-vah-a"/"buhid-a"/"buhid-nga") (generic TH071).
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
BASSA = Path("/usr/share/fonts/truetype/noto/"
             "NotoSansBassaVah-Regular.ttf")
BUHID = Path("/usr/share/fonts/truetype/noto/"
             "NotoSansBuhid-Regular.ttf")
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


POINTS = [65, 233, 8364, 12354, 128512]
_INIT = "\n".join(f"  points[{i}] = {v};"
                  for i, v in enumerate(POINTS))

UTF8 = f"""\
tape<int, 5> points;
tape<int, 13> encoded;
tape<int, 5> decoded;
tape<int, 4> stats;
prep {{
{_INIT}
  var pos: int = 0;
  var i: int = 0;
  while (i < 5) {{
    var cp: int = points[i];
    if (cp < 128) {{
      encoded[pos] = cp; pos = pos + 1;
    }} else {{
      if (cp < 2048) {{
        encoded[pos] = 192 | (cp >> 6);
        encoded[pos + 1] = 128 | (cp & 63);
        pos = pos + 2;
      }} else {{
        if (cp < 65536) {{
          encoded[pos] = 224 | (cp >> 12);
          encoded[pos + 1] = 128 | ((cp >> 6) & 63);
          encoded[pos + 2] = 128 | (cp & 63);
          pos = pos + 3;
        }} else {{
          encoded[pos] = 240 | (cp >> 18);
          encoded[pos + 1] = 128 | ((cp >> 12) & 63);
          encoded[pos + 2] = 128 | ((cp >> 6) & 63);
          encoded[pos + 3] = 128 | (cp & 63);
          pos = pos + 4;
        }}
      }}
    }}
    i = i + 1;
  }}
  var checksum: int = 0;
  var j: int = 0;
  while (j < pos) {{
    checksum = checksum + encoded[j] * (j + 1);
    j = j + 1;
  }}
  var out: int = 0;
  var k: int = 0;
  while (k < pos) {{
    var b: int = encoded[k];
    if (b < 128) {{
      decoded[out] = b; k = k + 1;
    }} else {{
      if (b < 224) {{
        decoded[out] = (b & 31) * 64
          + (encoded[k + 1] & 63);
        k = k + 2;
      }} else {{
        if (b < 240) {{
          decoded[out] = (b & 15) * 4096
            + (encoded[k + 1] & 63) * 64
            + (encoded[k + 2] & 63);
          k = k + 3;
        }} else {{
          decoded[out] = (b & 7) * 262144
            + (encoded[k + 1] & 63) * 4096
            + (encoded[k + 2] & 63) * 64
            + (encoded[k + 3] & 63);
          k = k + 4;
        }}
      }}
    }}
    out = out + 1;
  }}
  stats[0] = pos; stats[1] = out;
  stats[2] = checksum; stats[3] = decoded[4] % 1000;
}}
glyph("#") {{
""" + aligns(2) + """
  compute {
    Contour[0].Extremes.Left.ShiftX(cast<px>(stats[2] % 4));
  }
}
glyph("space") {}
"""

BASSA_SRC = f"""\
tokens {{
  val stem = 70.funits;
}}
glyph("\U00016ad0") {{
{aligns(1)}
  when (ppem) {{
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }}
}}
glyph("\U00016ad1") {{
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
{aligns(1, skip=((0, "Left"),))}
}}
glyph("\U00016ad7") {{
{aligns(2)}
}}
glyph("\U00016ada") {{
{aligns(2)}
}}
"""

BUHID_SRC = f"""\
glyph("\u1740") {{
{aligns(1)}
}}
glyph("\u1741") {{
{aligns(2)}
}}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')


def main():
    for label, font in (("LiberationMono", LIB_MONO),
                        ("NotoSansBassaVah", BASSA),
                        ("NotoSansBuhid", BUHID)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent UTF-8 cross-check (Python's own codec).
    text = "".join(chr(cp) for cp in POINTS)
    enc = list(text.encode("utf-8"))
    check("utf8 simulation: bytes, decode, checksum",
          enc == [65, 195, 169, 226, 130, 172, 227, 129,
                  130, 240, 159, 152, 128]
          and [ord(c) for c in
               bytes(enc).decode("utf-8")] == POINTS
          and sum(b * (i + 1)
                  for i, b in enumerate(enc)) == 14976,
          f"{enc}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: UTF-8 --------------
        utf_src = src("utf8.tsharp", UTF8)
        rc, out, err = run(["--no-config", utf_src,
                            "--outline-font", str(LIB_MONO),
                            "-o", str(tmp / "utf8.ttf")])
        check("utf8 standalone (Liberation Mono #)",
              rc == 0 and (tmp / "utf8.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "utf8.ttf"))
            check("utf8 glyphs + instructions + prep",
                  f.getGlyphOrder() == [".notdef", "#", "space"]
                  and instr(f, "#") == 114
                  and len(f["prep"].program.bytecode) == 1842,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "utf8.ttf").read_bytes()).hexdigest()
            check("utf8 bytes unchanged from baseline",
                  got == "570ccc4aa22bebe9b92985a45ae0fab4"
                         "faf4487dd79f48e24fc2d14cff49ab5d",
                  got[:16])

        # --- 2. Hinting: bassa vah letters ---------------
        bas = src("bassa.tsharp", BASSA_SRC)
        rc, out, err = run(["--no-config", bas,
                            "--input-font", str(BASSA),
                            "-o", str(tmp / "bassa.ttf")])
        check("hinting bassa vah (Noto Sans Bassa Vah)",
              rc == 0 and (tmp / "bassa.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(BASSA))
            after = TTFont(str(tmp / "bassa.ttf"))
            check("bassa cvt created, instructions added",
                  "cvt " not in before and "fpgm" not in before
                  and "prep" not in before
                  and list(after["cvt "].values) == [70]
                  and "fpgm" not in after
                  and "prep" not in after
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 45
                  and [instr(before, g) for g in
                       ("u16AD0", "u16AD1", "u16AD7",
                        "u16ADA")]
                  == [0, 0, 0, 0]
                  and [instr(after, g) for g in
                       ("u16AD0", "u16AD1", "u16AD7",
                        "u16ADA")]
                  == [169, 76, 61, 61])
            got = hashlib.sha256(
                (tmp / "bassa.ttf").read_bytes()).hexdigest()
            check("bassa bytes unchanged from baseline",
                  got == "61b41607851912437e9a79f164b0466d"
                         "04676f7b5d4ff01b6e02a28361f52534",
                  got[:16])

        # Post names resolve as written (no fix needed).
        p = src("probe.tsharp",
                'glyph("u16AD0") {\n' + aligns(1) + "\n}\n"
                'glyph("u16AD1") {\n' + aligns(1) + "\n}\n"
                'glyph("u16AD7") {\n' + aligns(2) + "\n}\n"
                'glyph("u16ADA") {\n' + aligns(2) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(BASSA)])
        check("u16AD0/u16AD1/u16AD7/u16ADA post names resolve",
              rc == 0, (out + err)[:160])
        p = src("probe.tsharp",
                'glyph("uni1740") {\n' + aligns(1) + "\n}\n"
                'glyph("uni1741") {\n' + aligns(2) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(BUHID)])
        check("uni1740/uni1741 post names resolve",
              rc == 0, (out + err)[:160])

        # --- 3. Modify Noto Sans Buhid a/i ---------------
        mod = src("modify.tsharp", BUHID_SRC)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(BUHID), "-o",
                            str(tmp / "modified.ttf")])
        check("modify Noto Sans Buhid a+i",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(BUHID))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify appended instructions, kept glyphs",
                  instr(before, "uni1740") == 43
                  and instr(after, "uni1740") == 98
                  and instr(before, "uni1741") == 59
                  and instr(after, "uni1741") == 120
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 44
                  and list(after["cvt "].values)
                  == list(before["cvt "].values))
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "4bf0f435eb2bee571980bf29ed8320e7"
                         "f16a46982617346256e954825ef75e45",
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
        for t in ("utf8", "utf_8", "code_point", "scalar",
                  "surrogate", "utf16", "utf32", "rune",
                  "char32", "lead_byte", "trail_byte"):
            diag(f"TH001 {t} decl explained",
                 f"{t} x;\n" + H,
                 f"`{t}` 型はありません。UTF-8・文字列・"
                 "バイト列型自体が無く")
        for t in ("utf8", "utf_8", "utf16", "utf32",
                  "code_point", "surrogate", "rune",
                  "char32", "lead_byte", "trail_byte"):
            diag(f"TH051 var {t} explained",
                 f"prep {{ var x: {t} = 0; }}\n" + H,
                 f"`{t}` 型はありません。"
                 "コードポイント・",
                 absent="もしかして")
        for fn in ("encode_utf8", "decode_utf8",
                   "utf8_encode", "utf8_decode", "to_utf8",
                   "from_utf8", "encode_codepoint",
                   "decode_codepoint", "codepoint_of",
                   "char_from", "utf8_length", "lead_byte"):
            diag(f"TH057 {fn} explained",
                 f"prep {{ var x: int = {fn}(1); }}\n" + H,
                 f"組み込み関数 `{fn}` はありません。"
                 "UTF-8符号化は while ループで")
        for field in ("utf8", "codepoints", "codepoint",
                      "unicode", "scalar", "surrogate",
                      "encoding", "utf8_bytes",
                      "byte_length", "lead", "trailing"):
            diag(f"TH059 {field} is tape elements",
                 "tape<int, 13> data;\n"
                 f"prep {{ var x: int = data.{field}; }}\n" + H,
                 f"tape に `.{field}` フィールドはありません"
                 "（UTF-8・",
                 absent="もしかして")
        for sel in ("BassaVah", "Enni", "Ka", "Mbe",
                    "Dhii", "Kpah", "Hwah", "Gbu", "Uwu",
                    "Wadda", "Oo", "HighTone"):
            diag(f"TH004 bassa vah {sel} is contours",
                 f'glyph("\U00016ad0") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "Bassa Vah文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        for sel in ("Buhid", "A", "Ka", "Ga", "Nga", "Ta",
                    "Pa", "Ba", "Ma", "Wa", "Sa", "Ha",
                    "VowelSign"):
            diag(f"TH004 buhid {sel} is contours",
                 f'glyph("\u1740") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "Buhid文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        # Shared names still resolve by the glyph line:
        # Elbasan A and Cherokee Ka unchanged.
        diag("TH004 elbasan A unchanged",
             'glyph("\U00010500") { A.AlignToGrid(); '
             + ONE + " }\n",
             "`A` セレクタはありません。"
             "Elbasan文字は文字名では選べず",
             args=outline)
        diag("TH004 cherokee Ka unchanged",
             'glyph("\u13a0") { Ka.AlignToGrid(); '
             + ONE + " }\n",
             "`Ka` セレクタはありません。"
             "チェロキー文字は音節名では選べず",
             args=outline)
        for name, char, post in (
                ("bassa-vah-enni",
                 "\U00016ad0", "u16AD0"),
                ("bassa-vah-ka",
                 "\U00016ad1", "u16AD1"),
                ("bassa-vah-dhii",
                 "\U00016ad7", "u16AD7"),
                ("bassa-vah-hwah",
                 "\U00016ada", "u16ADA"),
                ("bassa-vah-a",
                 "\U00016ae7", "u16AE7"),
                ("bassa-vah-oo",
                 "\U00016ae9", "u16AE9"),
                ("bassa-vah-i",
                 "\U00016aed", "u16AED"),
                ("bassa-vah-combining-high-tone",
                 "\U00016af0", "u16AF0"),
                ("bassa-vah-full-stop",
                 "\U00016af5", "u16AF5"),
                ("buhid-a",
                 "\u1740", "uni1740"),
                ("buhid-i",
                 "\u1741", "uni1741"),
                ("buhid-ka",
                 "\u1743", "uni1743"),
                ("buhid-nga",
                 "\u1745", "uni1745"),
                ("buhid-pa",
                 "\u1749", "uni1749"),
                ("buhid-ha",
                 "\u1751", "uni1751"),
                ("buhid-vowel-sign-i",
                 "\u1752", "uni1752")):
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
