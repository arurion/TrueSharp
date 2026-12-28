#!/usr/bin/env python3
"""compiler151 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on examples
different from compiler130-150 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck, Langton's ant, Minsky
machine, abelian sandpile, busy beaver, Tower of Hanoi,
Josephus, KMP, Dijkstra, knapsack, BFS maze, Kruskal,
Levenshtein, Mandelbrot, 8-queens, perceptron, Huffman):

1. Turing-complete play: CRC-16/CCITT-FALSE of "123456789"
   (poly 0x1021, init 0xFFFF, byte codes in a tape, the
   remainder register an int variable, 72 bit steps, check
   value 0x29B1 = 10673, verified against an independent
   Python simulation), outline borrowed from Liberation
   Sans Italic glyph R (2 contours).
2. Easier hinting: ogham letters beith/luis/fearn/sail in
   Noto Sans Ogham Regular (UPEM 1000, 34 glyphs, no fpgm,
   instructions initially empty; 1 contour each), a stem
   token on beith (VerticalPair.Leftmost.Width; the
   Contour[0] left align is omitted as it conflicts,
   TH068), ppem bands on luis, via Modify keep-append.
3. Modifying an existing font: Noto Sans Coptic Regular
   (UPEM 1000, 224 glyphs) glyphs uni2C81 (small alfa,
   2 contours, 108->169 bytes) and uni2C83 (small vida,
   3 contours, 57->124 bytes), keep-append; glyph count
   and fpgm length (3,596 bytes) unchanged.

Friction found was diagnostic, not semantic.  Probing the
natural next spellings showed bare/generic or misleading
diagnostics for: crc16/checksum/polynomial/register/
digest/octet declarations (bare TH001), var x: crc16 /
checksum / polynomial (bare TH051), crc16/checksum/hash/
xor/rotate_left/shift_left/polynomial/crc_table builtins
(bare TH057), tape fields crc/checksum/polynomial/table/
byte (bare TH059), Beith/Luis/Ogham/Notch/Feather and
Alfa/Vida/Gamma/Coptic selectors (sent to raw_pt), and
glyph("beith"/"luis"/"fearn"/"sail"/"ogham-beith"/
"alfa"/"small-alfa"/"coptic-alfa"/"vida"/"small-vida")
(generic TH071).  Hex literals (0xFFFF/0x1021), the 0b
and digit-separator rejections, and Stem/Stroke already
explained themselves.  These tests pin the diag-catalog
fixes; normal-input output bytes are unchanged (hashes
compared against the pre-edit baseline).  Not a
GA/freeze/completion declaration.
"""
from __future__ import annotations
import hashlib, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
SANS_IT = Path("/usr/share/fonts/truetype/liberation/"
               "LiberationSans-Italic.ttf")
OGHAM = Path("/usr/share/fonts/truetype/noto/"
             "NotoSansOgham-Regular.ttf")
COPTIC = Path("/usr/share/fonts/truetype/noto/"
              "NotoSansCoptic-Regular.ttf")
IPA = Path("/usr/share/fonts/opentype/ipafont-gothic/ipagp.ttf")
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, cwd=None):
    r = subprocess.run(CLI + args, capture_output=True, text=True,
                       cwd=cwd or ROOT)
    return r.returncode, r.stdout, r.stderr


CRC = """\
// CRC-16/CCITT-FALSE of "123456789": poly 0x1021, init 0xFFFF.
tape<int, 9> data;
tape<int, 4> stats;
prep {
  var i: int = 0;
  while (i < 9) {
    data[i] = 49 + i;
    i += 1;
  }
  var crc: int = 65535;
  var steps: int = 0;
  var n: int = 0;
  while (n < 9) {
    crc = crc ^ (data[n] << 8);
    var bit: int = 0;
    while (bit < 8) {
      if ((crc & 32768) != 0) {
        crc = ((crc << 1) ^ 4129) & 65535;
      } else {
        crc = (crc << 1) & 65535;
      }
      steps += 1;
      bit += 1;
    }
    n += 1;
  }
  stats[0] = crc;
  stats[1] = crc >> 8;
  stats[2] = crc & 255;
  stats[3] = steps;
}
glyph("R") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
  compute {
    Contour[0].Extremes.Left.ShiftX(cast<px>(stats[1] % 4));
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


OGHAM_SRC = f"""\
tokens {{
  val stem = 70.funits;
}}
glyph("ᚁ") {{
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
{aligns(1, skip=((0, "Left"),))}
}}
glyph("ᚂ") {{
{aligns(1)}
  when (ppem) {{
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }}
}}
glyph("ᚃ") {{
{aligns(1)}
}}
glyph("ᚄ") {{
{aligns(1)}
}}
"""

COPTIC_SRC = f"""\
glyph("ⲁ") {{
{aligns(2)}
}}
glyph("ⲃ") {{
{aligns(3)}
}}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')


def main():
    for label, font in (("LiberationSans-Italic", SANS_IT),
                        ("NotoSansOgham", OGHAM),
                        ("NotoSansCoptic", COPTIC)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent CRC-16/CCITT-FALSE cross-check.
    crc = 0xFFFF
    steps = 0
    for b in b"123456789":
        crc ^= b << 8
        for _ in range(8):
            crc = (((crc << 1) ^ 0x1021) & 0xFFFF
                   if crc & 0x8000 else (crc << 1) & 0xFFFF)
            steps += 1
    check("crc simulation: 0x29B1, hi 41, lo 177, 72 steps",
          crc == 0x29B1 == 10673 and crc >> 8 == 41
          and crc & 255 == 177 and steps == 72,
          f"{crc:#06x} {steps}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: CRC-16 --------------
        crc_src = src("crc.tsharp", CRC)
        rc, out, err = run(["--no-config", crc_src,
                            "--outline-font", str(SANS_IT),
                            "-o", str(tmp / "crc.ttf")])
        check("crc16 standalone (Liberation Sans Italic R)",
              rc == 0 and (tmp / "crc.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "crc.ttf"))
            check("crc glyphs + R instructions + prep",
                  f.getGlyphOrder() == [".notdef", "R", "space"]
                  and len(f["glyf"]["R"].program.bytecode)
                  == 114
                  and len(f["prep"].program.bytecode) > 0,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "crc.ttf").read_bytes()).hexdigest()
            check("crc bytes unchanged from baseline",
                  got == "34d44b329940f70256aec70a7beb40a5"
                         "d8588dfe9a7f4ae20b6afe00700e0b1a",
                  got[:16])

        # --- 2. Hinting: ogham letters, token, ppem bands -
        ogh = src("ogham.tsharp", OGHAM_SRC)
        rc, out, err = run(["--no-config", ogh,
                            "--input-font", str(OGHAM),
                            "-o", str(tmp / "ogham.ttf")])
        check("hinting ogham letters (Noto Sans Ogham)",
              rc == 0 and (tmp / "ogham.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(OGHAM))
            after = TTFont(str(tmp / "ogham.ttf"))
            check("ogham cvt stem token + instructions added",
                  "cvt " not in before
                  and list(after["cvt "].values) == [70]
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 34
                  and [len(after["glyf"][g].program.bytecode)
                       for g in ("uni1681", "uni1682",
                                 "uni1683", "uni1684")]
                  == [72, 169, 55, 55]
                  and "fpgm" not in after)
            got = hashlib.sha256(
                (tmp / "ogham.ttf").read_bytes()).hexdigest()
            check("ogham bytes unchanged from baseline",
                  got == "ec00c38595d4f5cf75e5009b1b31753"
                         "7548f813b26d274d997d5bf48d49dc528",
                  got[:16])

        # Post names resolve as written (no fix needed).
        p = src("probe.tsharp",
                'glyph("uni1681") {\n' + aligns(1) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(OGHAM)])
        check("uni1681 post name resolves",
              rc == 0, (out + err)[:160])
        p = src("probe.tsharp",
                'glyph("uni2C81") {\n' + aligns(2) + "\n}\n"
                'glyph("uni2C83") {\n' + aligns(3) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(COPTIC)])
        check("uni2C81/uni2C83 post names resolve",
              rc == 0, (out + err)[:160])

        # --- 3. Modify Noto Sans Coptic small alfa/vida ---
        mod = src("modify.tsharp", COPTIC_SRC)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(COPTIC), "-o",
                            str(tmp / "modified.ttf")])
        check("modify Noto Sans Coptic alfa+vida",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(COPTIC))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify grew alfa/vida, kept glyphs",
                  len(after["glyf"]["uni2C81"]
                      .program.bytecode) == 169
                  and len(before["glyf"]["uni2C81"]
                          .program.bytecode) == 108
                  and len(after["glyf"]["uni2C83"]
                      .program.bytecode) == 124
                  and len(before["glyf"]["uni2C83"]
                          .program.bytecode) == 57
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 224
                  and len(after["fpgm"].program.bytecode)
                  == len(before["fpgm"].program.bytecode)
                  == 3596)
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "979fa65c60958fe45df745b022c45561"
                         "6a5592a21751ab237fe2f2d3e7534c82",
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
        diag("TH001 crc16 decl explained",
             "crc16 c;\n" + H,
             "`crc16` 型はありません。CRC・チェックサム型自体が無く")
        diag("TH001 checksum decl explained",
             "checksum c;\n" + H,
             "`checksum` 型はありません。CRC・チェックサム型自体が無く")
        diag("TH001 register decl explained",
             "prep { register r; }\n" + H,
             "`register` 型はありません。CRC・チェックサム型自体が無く")
        for t in ("crc16", "checksum", "polynomial"):
            diag(f"TH051 var {t} explained",
                 f"prep {{ var x: {t} = 0; }}\n" + H,
                 f"`{t}` 型はありません。剰余レジスタは")
        for fn, tail in (("crc16", "CRC は while ループ"),
                         ("checksum", "CRC は while ループ"),
                         ("hash", "CRC は while ループ"),
                         ("xor", "ビット演算は演算子 `^`"),
                         ("shift_left", "ビット演算は演算子 `<<`"),
                         ("rotate_left", "ローテートはシフトとマスク"),
                         ("polynomial", "生成多項式は int 定数"),
                         ("crc_table", "生成多項式は int 定数")):
            diag(f"TH057 {fn} explained",
                 f"prep {{ var x: int = {fn}(1); }}\n" + H,
                 f"組み込み関数 `{fn}` はありません。{tail}")
        for field in ("crc", "checksum", "polynomial",
                      "table", "byte"):
            diag(f"TH059 {field} is a tape element",
                 "tape<int, 9> data;\n"
                 f"prep {{ var x: int = data.{field}; }}\n" + H,
                 f"tape に `.{field}` フィールドはありません"
                 "（CRC・レジスタ型は",
                 absent="もしかして")
        for sel in ("Beith", "Luis", "Ogham", "Notch",
                    "Feather"):
            diag(f"TH004 {sel} is contours",
                 f'glyph("ᚁ") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "オガム文字は主幹も刻み",
                 args=outline, absent="raw_pt(n)")
        for sel in ("Alfa", "Vida", "Gamma", "Coptic"):
            diag(f"TH004 {sel} is contours",
                 f'glyph("ⲁ") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "コプト文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        for name, char, post in (
                ("beith", "ᚁ", "uni1681"),
                ("luis", "ᚂ", "uni1682"),
                ("fearn", "ᚃ", "uni1683"),
                ("sail", "ᚄ", "uni1684"),
                ("ogham-beith", "ᚁ", "uni1681"),
                ("alfa", "Ⲁ", "uni2C80"),
                ("small-alfa", "ⲁ", "uni2C81"),
                ("coptic-alfa", "Ⲁ", "uni2C80"),
                ("vida", "Ⲃ", "uni2C82"),
                ("small-vida", "ⲃ", "uni2C83")):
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
