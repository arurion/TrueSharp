#!/usr/bin/env python3
"""compiler161 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on examples
different from compiler130-160 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck, Langton's ant, Minsky
machine, abelian sandpile, busy beaver, Tower of Hanoi,
Josephus, KMP, Dijkstra, knapsack, BFS maze, Kruskal,
Levenshtein, Mandelbrot, 8-queens, perceptron, Huffman,
CRC-16, toy RSA, xorshift shuffle, quicksort, heapsort,
mergesort, radix sort, Floyd-Warshall, sieve, Sobel
convolution):

1. Turing-complete play: Base64 encoding of the 8 input
   bytes of "hinting!" held in tape<int, 8>, packed three
   bytes at a time into a 24-bit triple and split into
   6-bit sextets in tape<int, 12> (while loops, no
   recursion), then mapped to character codes by range
   branches, giving "aGludGluZyE=" (11 sextets summing
   to 312, one pad, weighted code checksum 6428),
   verified against Python's base64 module (the output
   string itself is pinned too).  Outline borrowed from
   DejaVu Sans Bold (UPEM 2048) glyph @ (2 contours;
   that file had not been used before).
2. Easier hinting: old south arabian letters
   he/lamed/heth/mem in Noto Sans Old South Arabian
   Regular (UPEM 1000, 37 glyphs, no cvt/fpgm/prep/
   instructions at all initially; contours 1/1/1/3),
   ppem bands on he, a stem token 65.funits on lamed
   (VerticalPair.Leftmost.Width), via Modify
   keep-append.  A cvt holding just [65] is created;
   still no fpgm/prep.  That file had not been used
   before.
3. Modifying an existing font: Noto Sans Avestan
   Regular (UPEM 1000, 76 glyphs, already hinted with
   cvt/fpgm/prep) glyphs u10B00 (letter a, 1 contour,
   52->107 bytes) and u10B10 (letter ke, 2 contours,
   38->99 bytes), keep-append; glyph count and cvt
   unchanged.  That file had not been used before.

Friction found was diagnostic, not semantic.  Probing the
natural next spellings showed bare/generic diagnostics
for: base64/byte/bytes/string/char/text/ascii/alphabet/
sextet/encoding/b64/codepoint/unicode declarations
(bare TH001; octet already explained itself in the CRC
context), the same names as var types (bare TH051 for
base64/bytes/ascii/alphabet/sextet/encoding/b64/
codepoint/unicode; byte/string/char/text already
explained themselves), base64_encode/encode_base64/
b64encode/base64_decode/decode_base64/b64decode/
to_base64/from_base64 builtins (bare TH057; encode/
decode already explained themselves in the Huffman
context, ord/chr as int character codes), tape fields
bytes/chars/text/encoded/decoded/alphabet/padding/
sextets/base64/ascii (bare TH059; .byte/.codes already
explained themselves in the CRC/Huffman contexts and
.length is the tape length), OldSouthArabian/He/Lamed/
Mem/Aleph and Avestan/Aao/Xve/Ngve/He selectors
(generic TH004; He/Mem/Aleph/An/Fe are shared with
Imperial Aramaic/Palmyrene/Nabataean/Hatran/Mandaic/Old
Permic/Hebrew, so the glyph range on the line decides),
and glyph("old-south-arabian-he"/"avestan-a"/
"avestan-he") (generic TH071).  Bare letter names are
not decoded in TH071.  These tests pin the diag-catalog
fixes; normal-input output bytes are unchanged (hashes
compared against the pre-edit baseline).  Not a
GA/freeze/completion declaration.
"""
from __future__ import annotations
import base64, hashlib, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
DEJAVU_BOLD = Path("/usr/share/fonts/truetype/dejavu/"
                   "DejaVuSans-Bold.ttf")
IPA_P = Path("/usr/share/fonts/opentype/ipafont-gothic/ipagp.ttf")
OSA = Path("/usr/share/fonts/truetype/noto/"
           "NotoSansOldSouthArabian-Regular.ttf")
AVESTAN = Path("/usr/share/fonts/truetype/noto/"
               "NotoSansAvestan-Regular.ttf")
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


DATA = list(b"hinting!")
_INIT = "\n".join(f"  data[{i}] = {v};" for i, v in enumerate(DATA))

B64 = f"""\
tape<int, 8> data;
tape<int, 12> sext;
tape<int, 12> codes;
tape<int, 4> stats;
prep {{
{_INIT}
  var i: int = 0;
  var o: int = 0;
  var pads: int = 0;
  while (i < 8) {{
    var rem: int = 8 - i;
    var b0: int = data[i];
    var b1: int = 0;
    var b2: int = 0;
    if (rem > 1) {{ b1 = data[i + 1]; }}
    if (rem > 2) {{ b2 = data[i + 2]; }}
    var triple: int = (b0 << 16) | (b1 << 8) | b2;
    var take: int = rem + 1;
    if (take > 4) {{ take = 4; }}
    var k: int = 0;
    while (k < take) {{
      sext[o + k] = (triple >> (18 - 6 * k)) & 63;
      k = k + 1;
    }}
    pads = pads + (4 - take);
    o = o + 4;
    i = i + 3;
  }}
  var checksum: int = 0;
  var sextsum: int = 0;
  var j: int = 0;
  while (j < 11) {{
    var s: int = sext[j];
    var code: int = 47;
    if (s < 26) {{ code = 65 + s; }}
    if (s >= 26 && s < 52) {{ code = 97 + s - 26; }}
    if (s >= 52 && s < 62) {{ code = 48 + s - 52; }}
    if (s == 62) {{ code = 43; }}
    codes[j] = code;
    checksum = checksum + code * (j + 1);
    sextsum = sextsum + s;
    j = j + 1;
  }}
  codes[11] = 61;
  stats[0] = checksum; stats[1] = sextsum;
  stats[2] = pads; stats[3] = codes[0];
}}
glyph("@") {{
""" + aligns(2) + """
  compute {
    Contour[0].Extremes.Left.ShiftX(cast<px>(stats[0] % 4));
  }
}
glyph("space") {}
"""

OSA_SRC = f"""\
tokens {{
  val stem = 65.funits;
}}
glyph("\U00010a60") {{
{aligns(1)}
  when (ppem) {{
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }}
}}
glyph("\U00010a61") {{
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
{aligns(1, skip=((0, "Left"),))}
}}
glyph("\U00010a62") {{
{aligns(1)}
}}
glyph("\U00010a63") {{
{aligns(3)}
}}
"""

AVESTAN_SRC = f"""\
glyph("\U00010b00") {{
{aligns(1)}
}}
glyph("\U00010b10") {{
{aligns(2)}
}}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')


def main():
    for label, font in (("DejaVuSans-Bold", DEJAVU_BOLD),
                        ("NotoSansOldSouthArabian", OSA),
                        ("NotoSansAvestan", AVESTAN)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent Base64 cross-check.
    encoded = base64.b64encode(b"hinting!")
    alpha = ("ABCDEFGHIJKLMNOPQRSTUVWXYZ"
             "abcdefghijklmnopqrstuvwxyz0123456789+/")
    sextets = [alpha.index(chr(c)) for c in encoded[:11]]
    check("base64 simulation: string, sextets, checksum",
          encoded == b"aGludGluZyE="
          and sextets == [26, 6, 37, 46, 29, 6, 37, 46,
                          25, 50, 4]
          and sum(sextets) == 312
          and sum(c * (i + 1)
                  for i, c in enumerate(encoded[:11])) == 6428,
          f"{encoded} {sextets}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: Base64 encoding ----
        b64_src = src("b64.tsharp", B64)
        rc, out, err = run(["--no-config", b64_src,
                            "--outline-font", str(DEJAVU_BOLD),
                            "-o", str(tmp / "b64.ttf")])
        check("base64 standalone (DejaVu Sans Bold @)",
              rc == 0 and (tmp / "b64.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "b64.ttf"))
            check("base64 glyphs + instructions + prep",
                  f.getGlyphOrder() == [".notdef", "@", "space"]
                  and instr(f, "@") == 114
                  and len(f["prep"].program.bytecode) == 1060,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "b64.ttf").read_bytes()).hexdigest()
            check("base64 bytes unchanged from baseline",
                  got == "664d8b68e8e29148500d219ab392499"
                         "5c95c896017dd17f67ccc39f786bbc02f",
                  got[:16])

        # --- 2. Hinting: old south arabian letters -------
        osa = src("osa.tsharp", OSA_SRC)
        rc, out, err = run(["--no-config", osa,
                            "--input-font", str(OSA),
                            "-o", str(tmp / "osa.ttf")])
        check("hinting old south arabian (Noto Sans Old "
              "South Arabian)",
              rc == 0 and (tmp / "osa.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(OSA))
            after = TTFont(str(tmp / "osa.ttf"))
            check("osa cvt created, instructions added",
                  "cvt " not in before and "fpgm" not in before
                  and "prep" not in before
                  and list(after["cvt "].values) == [65]
                  and "fpgm" not in after
                  and "prep" not in after
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 37
                  and [instr(before, g) for g in
                       ("He", "Lamed", "Het", "Mem")]
                  == [0, 0, 0, 0]
                  and [instr(after, g) for g in
                       ("He", "Lamed", "Het", "Mem")]
                  == [169, 72, 55, 67])
            got = hashlib.sha256(
                (tmp / "osa.ttf").read_bytes()).hexdigest()
            check("osa bytes unchanged from baseline",
                  got == "a8b7ceee8142e8e4db500994baa24a77"
                         "a9dd15e134ebda527dde58596d5ba1e5",
                  got[:16])

        # Post names resolve as written (no fix needed).
        p = src("probe.tsharp",
                'glyph("He") {\n' + aligns(1) + "\n}\n"
                'glyph("Lamed") {\n' + aligns(1) + "\n}\n"
                'glyph("Het") {\n' + aligns(1) + "\n}\n"
                'glyph("Mem") {\n' + aligns(3) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(OSA)])
        check("He/Lamed/Het/Mem post names resolve",
              rc == 0, (out + err)[:160])
        p = src("probe.tsharp",
                'glyph("u10B00") {\n' + aligns(1) + "\n}\n"
                'glyph("u10B10") {\n' + aligns(2) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(AVESTAN)])
        check("u10B00/u10B10 post names resolve",
              rc == 0, (out + err)[:160])

        # --- 3. Modify Noto Sans Avestan a/ke ------------
        mod = src("modify.tsharp", AVESTAN_SRC)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(AVESTAN), "-o",
                            str(tmp / "modified.ttf")])
        check("modify Noto Sans Avestan a+ke",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(AVESTAN))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify appended instructions, kept glyphs",
                  instr(before, "u10B00") == 52
                  and instr(after, "u10B00") == 107
                  and instr(before, "u10B10") == 38
                  and instr(after, "u10B10") == 99
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 76
                  and list(after["cvt "].values)
                  == list(before["cvt "].values))
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "2c5de4137e1c0fdb9e5584a13c9a038"
                         "e7bb122540e2f5bbfeac75f57a41bf364",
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
        for t in ("base64", "byte", "bytes", "string",
                  "char", "text", "ascii", "alphabet",
                  "sextet", "encoding", "b64",
                  "codepoint", "unicode"):
            diag(f"TH001 {t} decl explained",
                 f"{t} x;\n" + H,
                 f"`{t}` 型はありません。文字列・バイト列・符号化型自体が無く")
        for t in ("base64", "bytes", "ascii", "alphabet",
                  "sextet", "encoding", "b64",
                  "codepoint", "unicode"):
            diag(f"TH051 var {t} explained",
                 f"prep {{ var x: {t} = 0; }}\n" + H,
                 f"`{t}` 型はありません。入力バイト・",
                 absent="もしかして")
        for fn in ("base64_encode", "encode_base64",
                   "b64encode", "base64_decode",
                   "decode_base64", "b64decode",
                   "to_base64", "from_base64"):
            diag(f"TH057 {fn} explained",
                 f"prep {{ var x: int = {fn}(1); }}\n" + H,
                 f"組み込み関数 `{fn}` はありません。"
                 "Base64符号化は while ループで")
        for field in ("bytes", "chars", "text", "encoded",
                      "decoded", "alphabet", "padding",
                      "sextets", "base64", "ascii"):
            diag(f"TH059 {field} is tape elements",
                 "tape<int, 8> data;\n"
                 f"prep {{ var x: int = data.{field}; }}\n" + H,
                 f"tape に `.{field}` フィールドはありません"
                 "（文字列・",
                 absent="もしかして")
        for sel in ("OldSouthArabian", "SouthArabian",
                    "He", "Lamed", "Lamedh", "Het",
                    "Mem", "Qoph", "Waw", "Shin",
                    "Aleph", "Ayn"):
            diag(f"TH004 osa {sel} is contours",
                 f'glyph("\U00010a60") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "古代南アラビア文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        for sel in ("Avestan", "Aa", "Aao", "An", "Aee",
                    "Xve", "Ngve", "The", "She", "He",
                    "Fe", "Nne"):
            diag(f"TH004 avestan {sel} is contours",
                 f'glyph("\U00010b00") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "アヴェスター文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        # Imperial Aramaic / Old Permic guidance unchanged.
        diag("TH004 imperial aramaic He unchanged",
             'glyph("\U00010848") { He.AlignToGrid(); '
             + ONE + " }\n",
             "`He` セレクタはありません。"
             "帝国アラム文字は文字名では選べず",
             args=outline)
        diag("TH004 old permic An unchanged",
             'glyph("\U00010350") { An.AlignToGrid(); '
             + ONE + " }\n",
             "`An` セレクタはありません。"
             "古代ペルミ文字は文字名では選べず",
             args=outline)
        for name, char, post in (
                ("old-south-arabian-he",
                 "\U00010a60", "He"),
                ("old-south-arabian-lamedh",
                 "\U00010a61", "Lamed"),
                ("old-south-arabian-heth",
                 "\U00010a62", "Het"),
                ("old-south-arabian-mem",
                 "\U00010a63", "Mem"),
                ("old-south-arabian-alef",
                 "\U00010a71", "Aleph"),
                ("old-south-arabian-numeric-indicator",
                 "\U00010a7f", "NumberMarker"),
                ("avestan-a", "\U00010b00", "u10B00"),
                ("avestan-aa", "\U00010b01", "u10B01"),
                ("avestan-aao", "\U00010b03", "u10B03"),
                ("avestan-ke", "\U00010b10", "u10B10"),
                ("avestan-xve", "\U00010b13", "u10B13"),
                ("avestan-ngve", "\U00010b24", "u10B24"),
                ("avestan-shye", "\U00010b33", "u10B33"),
                ("avestan-he", "\U00010b35", "u10B35")):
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
