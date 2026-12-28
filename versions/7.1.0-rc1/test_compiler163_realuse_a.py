#!/usr/bin/env python3
"""compiler163 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on examples
different from compiler130-162 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck, Langton's ant, Minsky
machine, abelian sandpile, busy beaver, Tower of Hanoi,
Josephus, KMP, Dijkstra, knapsack, BFS maze, Kruskal,
Levenshtein, Mandelbrot, 8-queens, perceptron, Huffman,
CRC-16, toy RSA, xorshift shuffle, quicksort, heapsort,
mergesort, radix sort, Floyd-Warshall, sieve, Sobel
convolution, Base64 encoding, run-length encoding):

1. Turing-complete play: unsigned LEB128 varint encoding
   of the 7 values [0, 63, 127, 128, 300, 16384, 1000000]
   held in tape<int, 7>, encoded into tape<int, 13>
   (13 bytes, while loops, no recursion), then decoded
   back into tape<int, 7> (7 values, weighted checksum
   8745, verified against an independent Python
   simulation).  Outline borrowed from Liberation Mono
   Regular (UPEM 2048) glyph @ (2 contours; every UPEM
   2048 outline font on this machine has been used by
   compiler130-162, so the file is reused with a glyph
   and role not used before -- it previously only
   supplied brackets for hinting in compiler141).
2. Easier hinting: elymaic letters aleph/beth/gimel/
   daleth in Noto Sans Elymaic Regular (UPEM 1000, 46
   glyphs, no cvt/fpgm/prep/instructions at all
   initially; contours 2/1/1/1), ppem bands on aleph, a
   stem token 70.funits on beth
   (VerticalPair.Leftmost.Width), via Modify
   keep-append.  A cvt holding just [70] is created;
   still no fpgm/prep.  That file had not been used
   before.
3. Modifying an existing font: Noto Sans Elbasan
   Regular (UPEM 1000, 79 glyphs, already hinted with
   cvt/fpgm/prep) glyphs u10500 (letter a, 1 contour,
   61->116 bytes) and u10501 (letter be, 2 contours,
   57->118 bytes), keep-append; glyph count and cvt
   unchanged.  That file had not been used before.

Friction found was diagnostic, not semantic.  Probing the
natural next spellings showed bare/generic diagnostics
for: varint/leb128/uleb128/sleb128/zigzag/continuation/
payload/chunk/encoded declarations (bare TH001; byte/
bytes/octet already explained themselves), the same
names as var types (bare TH051; varint did-you-meaned
to int), encode_varint/decode_varint/varint_encode/
varint_decode/leb128_encode/encode_leb128/decode_leb128/
write_varint/read_varint/zigzag_encode/zigzag_decode/
encode_uleb128 builtins (bare TH057; encode/decode
already explained themselves in the Huffman context),
tape fields varint/leb128/encoded_bytes/byte_count/
continuation/payload/zigzag/octets/chunks (bare TH059;
.bytes/.encoded already explained themselves in the
Base64 context), Elymaic/Aleph/Beth/Waw/Lamedh/Sadhe
and Elbasan/Be/Che/Gje/Lle/Ghamma/A selectors (generic
TH004; He/Waw/Mem/Nun/Ayin/Pe/Shin and Be/Ce/De/Fe/Ge/
Je/Ke/Le/Me/Ne/Pe/Re/Se/Te/The/Ve/Xe/Ze/He plus the
single letters A/E/I/O/U/Y are shared with other
scripts or plain English, so the glyph range on the
line decides), and glyph("elymaic-aleph"/
"elymaic-ligature-zayin-yodh"/"elbasan-a"/
"elbasan-ghamma") (generic TH071).  Bare letter names
are not decoded in TH071.  These tests pin the
diag-catalog fixes; normal-input output bytes are
unchanged (hashes compared against the pre-edit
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
ELYMAIC = Path("/usr/share/fonts/truetype/noto/"
               "NotoSansElymaic-Regular.ttf")
ELBASAN = Path("/usr/share/fonts/truetype/noto/"
               "NotoSansElbasan-Regular.ttf")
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


VALUES = [0, 63, 127, 128, 300, 16384, 1000000]
_INIT = "\n".join(f"  values[{i}] = {v};"
                  for i, v in enumerate(VALUES))

LEB128 = f"""\
tape<int, 7> values;
tape<int, 13> encoded;
tape<int, 7> decoded;
tape<int, 4> stats;
prep {{
{_INIT}
  var pos: int = 0;
  var i: int = 0;
  while (i < 7) {{
    var v: int = values[i];
    var more: int = 1;
    while (more == 1) {{
      var b: int = v & 127;
      v = v >> 7;
      if (v == 0) {{
        encoded[pos] = b;
        more = 0;
      }} else {{
        encoded[pos] = b | 128;
      }}
      pos = pos + 1;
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
  var cur: int = 0;
  var mult: int = 1;
  var k: int = 0;
  while (k < pos) {{
    var byte: int = encoded[k];
    cur = cur + (byte & 127) * mult;
    if ((byte & 128) == 0) {{
      decoded[out] = cur;
      out = out + 1;
      cur = 0;
      mult = 1;
    }} else {{
      mult = mult * 128;
    }}
    k = k + 1;
  }}
  stats[0] = pos; stats[1] = out;
  stats[2] = checksum; stats[3] = decoded[6] % 1000;
}}
glyph("@") {{
""" + aligns(2) + """
  compute {
    Contour[0].Extremes.Left.ShiftX(cast<px>(stats[2] % 4));
  }
}
glyph("space") {}
"""

ELYMAIC_SRC = f"""\
tokens {{
  val stem = 70.funits;
}}
glyph("\U00010fe0") {{
{aligns(2)}
  when (ppem) {{
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }}
}}
glyph("\U00010fe1") {{
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
{aligns(1, skip=((0, "Left"),))}
}}
glyph("\U00010fe2") {{
{aligns(1)}
}}
glyph("\U00010fe3") {{
{aligns(1)}
}}
"""

ELBASAN_SRC = f"""\
glyph("\U00010500") {{
{aligns(1)}
}}
glyph("\U00010501") {{
{aligns(2)}
}}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')


def main():
    for label, font in (("LiberationMono", LIB_MONO),
                        ("NotoSansElymaic", ELYMAIC),
                        ("NotoSansElbasan", ELBASAN)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent LEB128 cross-check.
    enc = []
    for v in VALUES:
        while True:
            b = v & 0x7F
            v >>= 7
            if v:
                enc.append(b | 0x80)
            else:
                enc.append(b)
                break
    dec = []
    cur = shift = 0
    for b in enc:
        cur |= (b & 0x7F) << shift
        if b & 0x80:
            shift += 7
        else:
            dec.append(cur)
            cur = shift = 0
    check("leb128 simulation: bytes, decode, checksum",
          enc == [0, 63, 127, 128, 1, 172, 2, 128, 128, 1,
                  192, 132, 61]
          and dec == VALUES
          and sum(b * (i + 1)
                  for i, b in enumerate(enc)) == 8745,
          f"{enc}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: LEB128 -------------
        leb_src = src("leb128.tsharp", LEB128)
        rc, out, err = run(["--no-config", leb_src,
                            "--outline-font", str(LIB_MONO),
                            "-o", str(tmp / "leb128.ttf")])
        check("leb128 standalone (Liberation Mono @)",
              rc == 0 and (tmp / "leb128.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "leb128.ttf"))
            check("leb128 glyphs + instructions + prep",
                  f.getGlyphOrder() == [".notdef", "@", "space"]
                  and instr(f, "@") == 114
                  and len(f["prep"].program.bytecode) == 959,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "leb128.ttf").read_bytes()).hexdigest()
            check("leb128 bytes unchanged from baseline",
                  got == "ea2000f94f7dbb9a151096d77e9dda2"
                         "970abbe38fb36cacf78ca7cf9e62eb677",
                  got[:16])

        # --- 2. Hinting: elymaic letters -----------------
        ely = src("elymaic.tsharp", ELYMAIC_SRC)
        rc, out, err = run(["--no-config", ely,
                            "--input-font", str(ELYMAIC),
                            "-o", str(tmp / "elymaic.ttf")])
        check("hinting elymaic (Noto Sans Elymaic)",
              rc == 0 and (tmp / "elymaic.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(ELYMAIC))
            after = TTFont(str(tmp / "elymaic.ttf"))
            check("elymaic cvt created, instructions added",
                  "cvt " not in before and "fpgm" not in before
                  and "prep" not in before
                  and list(after["cvt "].values) == [70]
                  and "fpgm" not in after
                  and "prep" not in after
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 46
                  and [instr(before, g) for g in
                       ("u10FE0", "u10FE1", "u10FE2",
                        "u10FE3")]
                  == [0, 0, 0, 0]
                  and [instr(after, g) for g in
                       ("u10FE0", "u10FE1", "u10FE2",
                        "u10FE3")]
                  == [175, 72, 55, 55])
            got = hashlib.sha256(
                (tmp / "elymaic.ttf").read_bytes()).hexdigest()
            check("elymaic bytes unchanged from baseline",
                  got == "26806e2454556edfa6b21a737503b85"
                         "4aa2410029acd35b1a7d7837c48bb26ae",
                  got[:16])

        # Post names resolve as written (no fix needed).
        p = src("probe.tsharp",
                'glyph("u10FE0") {\n' + aligns(2) + "\n}\n"
                'glyph("u10FE1") {\n' + aligns(1) + "\n}\n"
                'glyph("u10FE2") {\n' + aligns(1) + "\n}\n"
                'glyph("u10FE3") {\n' + aligns(1) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(ELYMAIC)])
        check("u10FE0..u10FE3 post names resolve",
              rc == 0, (out + err)[:160])
        p = src("probe.tsharp",
                'glyph("u10500") {\n' + aligns(1) + "\n}\n"
                'glyph("u10501") {\n' + aligns(2) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(ELBASAN)])
        check("u10500/u10501 post names resolve",
              rc == 0, (out + err)[:160])

        # --- 3. Modify Noto Sans Elbasan a/be ------------
        mod = src("modify.tsharp", ELBASAN_SRC)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(ELBASAN), "-o",
                            str(tmp / "modified.ttf")])
        check("modify Noto Sans Elbasan a+be",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(ELBASAN))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify appended instructions, kept glyphs",
                  instr(before, "u10500") == 61
                  and instr(after, "u10500") == 116
                  and instr(before, "u10501") == 57
                  and instr(after, "u10501") == 118
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 79
                  and list(after["cvt "].values)
                  == list(before["cvt "].values))
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "e7aa2ee0acc525ee0b7a5c44af190e7"
                         "6e1988389fa1ffb53f41c06177cb06ebd",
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
        for t in ("varint", "leb128", "uleb128",
                  "sleb128", "zigzag", "continuation",
                  "payload", "chunk", "encoded"):
            diag(f"TH001 {t} decl explained",
                 f"{t} x;\n" + H,
                 f"`{t}` 型はありません。可変長符号化・"
                 "バイト列型自体が無く")
        for t in ("varint", "leb128", "uleb128",
                  "sleb128", "zigzag", "continuation",
                  "payload", "chunk", "encoded"):
            diag(f"TH051 var {t} explained",
                 f"prep {{ var x: {t} = 0; }}\n" + H,
                 f"`{t}` 型はありません。元の値・",
                 absent="もしかして")
        for fn in ("encode_varint", "decode_varint",
                   "varint_encode", "varint_decode",
                   "leb128_encode", "encode_leb128",
                   "decode_leb128", "write_varint",
                   "read_varint", "zigzag_encode",
                   "zigzag_decode", "encode_uleb128"):
            diag(f"TH057 {fn} explained",
                 f"prep {{ var x: int = {fn}(1); }}\n" + H,
                 f"組み込み関数 `{fn}` はありません。"
                 "LEB128可変長符号化は while ループで")
        for field in ("varint", "leb128", "encoded_bytes",
                      "byte_count", "continuation",
                      "payload", "zigzag", "octets",
                      "chunks"):
            diag(f"TH059 {field} is tape elements",
                 "tape<int, 13> data;\n"
                 f"prep {{ var x: int = data.{field}; }}\n" + H,
                 f"tape に `.{field}` フィールドはありません"
                 "（可変長符号化・",
                 absent="もしかして")
        for sel in ("Elymaic", "Aleph", "Beth", "Gimel",
                    "Daleth", "Waw", "Zayin", "Lamedh",
                    "Samekh", "Sadhe", "Qoph", "Ligature"):
            diag(f"TH004 elymaic {sel} is contours",
                 f'glyph("\U00010fe0") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "Elymaic文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        for sel in ("Elbasan", "A", "Be", "Che", "Nde",
                    "Dhe", "Gje", "Lle", "Nje", "Rre",
                    "She", "Ghamma", "Khe"):
            diag(f"TH004 elbasan {sel} is contours",
                 f'glyph("\U00010500") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "Elbasan文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        # Shared names still resolve by the glyph line:
        # Avestan He and Old South Arabian Waw unchanged.
        diag("TH004 avestan He unchanged",
             'glyph("\U00010b35") { He.AlignToGrid(); '
             + ONE + " }\n",
             "`He` セレクタはありません。"
             "アヴェスター文字は文字名では選べず",
             args=outline)
        diag("TH004 old south arabian Waw unchanged",
             'glyph("\U00010a65") { Waw.AlignToGrid(); '
             + ONE + " }\n",
             "`Waw` セレクタはありません。"
             "古代南アラビア文字は文字名では選べず",
             args=outline)
        for name, char, post in (
                ("elymaic-aleph",
                 "\U00010fe0", "u10FE0"),
                ("elymaic-beth",
                 "\U00010fe1", "u10FE1"),
                ("elymaic-he",
                 "\U00010fe4", "u10FE4"),
                ("elymaic-waw",
                 "\U00010fe5", "u10FE5"),
                ("elymaic-lamedh",
                 "\U00010feb", "u10FEB"),
                ("elymaic-pe",
                 "\U00010ff0", "u10FF0"),
                ("elymaic-taw",
                 "\U00010ff5", "u10FF5"),
                ("elymaic-ligature-zayin-yodh",
                 "\U00010ff6", "u10FF6"),
                ("elbasan-a",
                 "\U00010500", "u10500"),
                ("elbasan-be",
                 "\U00010501", "u10501"),
                ("elbasan-gje",
                 "\U0001050b", "u1050B"),
                ("elbasan-he",
                 "\U0001050c", "u1050C"),
                ("elbasan-o",
                 "\U00010516", "u10516"),
                ("elbasan-pe",
                 "\U00010517", "u10517"),
                ("elbasan-ghamma",
                 "\U00010526", "u10526"),
                ("elbasan-khe",
                 "\U00010527", "u10527")):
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
