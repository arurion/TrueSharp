#!/usr/bin/env python3
"""compiler152 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on examples
different from compiler130-151 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck, Langton's ant, Minsky
machine, abelian sandpile, busy beaver, Tower of Hanoi,
Josephus, KMP, Dijkstra, knapsack, BFS maze, Kruskal,
Levenshtein, Mandelbrot, 8-queens, perceptron, Huffman,
CRC-16):

1. Turing-complete play: toy RSA (p=61, q=53, n=3233,
   e=17, d=2753; m=65 -> c=2790 -> m=65) with modular
   exponentiation as an fpgm square-and-multiply fn,
   verified against Python's built-in pow().  Outline
   borrowed from Liberation Serif Italic glyph P
   (2 contours; that face appeared in compiler134 for
   hinting b/d/p/q, so the new parts are the example
   and the glyph).
2. Easier hinting: phoenician letters alf/bet/gaml/delt
   in Noto Sans Phoenician Regular (UPEM 1000, 34 glyphs,
   no fpgm, instructions initially empty; contours
   2/2/1/2), a stem token on alf
   (VerticalPair.Leftmost.Width; the Contour[0] left
   align is omitted as it conflicts, TH068), ppem bands
   on bet, via Modify keep-append.
3. Modifying an existing font: Noto Sans Tifinagh
   Regular (UPEM 1000, 164 glyphs) glyphs uni2D30
   (ya, 2 contours, 43->104 bytes) and uni2D31 (yab,
   3 contours, 62->129 bytes), keep-append; glyph count
   and fpgm length (3,596 bytes) unchanged.

Friction found was diagnostic, not semantic.  Probing the
natural next spellings showed bare/generic or misleading
diagnostics for: rsa/prime/keypair/bigint/bignum/modulus/
ciphertext/plaintext/public_key/private_key/key
declarations (bare TH001), the same names as var types
(bare TH051; bigint did-you-meaned to int), rsa/encrypt/
decrypt/modpow/powmod/mod_inverse/inverse_mod/keygen/
generate_key/is_prime/prime builtins (bare TH057), tape
fields ciphertext/plaintext/modulus/exponent/key/prime/
public/private/cipher/message (bare TH059), Alf/Bet/
Gaml/Delt/Phoenician/Ox/House/Camel/Door and Ya/Yab/
Yag/Yad/Yaz/Tifinagh/Triangle/Amazigh selectors (sent to
raw_pt), and glyph("alf"/"gaml"/"delt"/"phoenician-alf"/
"phoenician-bet"/"ya"/"yab"/"yag"/"yad"/"yaz"/
"tifinagh-ya"/"tifinagh-yaz") (generic TH071).  Bare
"bet" is deliberately not decoded in TH071 (also a
Hebrew letter name) and Bet/Ox/House/Camel/Door and
Ya/Triangle/Amazigh selectors are gated on a glyph of
that script on the same line.  pow/gcd builtins and
Circle/Dot selectors already explained themselves.
These tests pin the diag-catalog fixes; normal-input
output bytes are unchanged (hashes compared against the
pre-edit baseline).  Not a GA/freeze/completion
declaration.
"""
from __future__ import annotations
import hashlib, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
SERIF_IT = Path("/usr/share/fonts/truetype/liberation/"
                "LiberationSerif-Italic.ttf")
PHOENICIAN = Path("/usr/share/fonts/truetype/noto/"
                  "NotoSansPhoenician-Regular.ttf")
TIFINAGH = Path("/usr/share/fonts/truetype/noto/"
                "NotoSansTifinagh-Regular.ttf")
IPA = Path("/usr/share/fonts/opentype/ipafont-gothic/ipagp.ttf")
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, cwd=None):
    r = subprocess.run(CLI + args, capture_output=True, text=True,
                       cwd=cwd or ROOT)
    return r.returncode, r.stdout, r.stderr


RSA = """\
// Toy RSA: p=61 q=53 n=3233 e=17 d=2753, m=65 -> c=2790 -> m.
tape<int, 6> stats;
fpgm {
  fn modpow(base: int, exp: int, mod: int) -> int {
    var result: int = 1;
    var b: int = base % mod;
    var e: int = exp;
    while (e > 0) {
      if ((e % 2) == 1) {
        result = (result * b) % mod;
      }
      b = (b * b) % mod;
      e = e / 2;
    }
    return result;
  }
}
prep {
  var c: int = modpow(65, 17, 3233);
  var m: int = modpow(c, 2753, 3233);
  stats[0] = c;
  stats[1] = m;
  stats[2] = c / 256;
  stats[3] = c % 256;
  stats[4] = 61 * 53;
  stats[5] = (17 * 2753) % 3120;
}
glyph("P") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
  compute {
    Contour[0].Extremes.Left.ShiftX(cast<px>(stats[2] % 4));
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


PHOENICIAN_SRC = f"""\
tokens {{
  val stem = 80.funits;
}}
glyph("\U00010900") {{
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
{aligns(2, skip=((0, "Left"),))}
}}
glyph("\U00010901") {{
{aligns(2)}
  when (ppem) {{
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }}
}}
glyph("\U00010902") {{
{aligns(1)}
}}
glyph("\U00010903") {{
{aligns(2)}
}}
"""

TIFINAGH_SRC = f"""\
glyph("ⴰ") {{
{aligns(2)}
}}
glyph("ⴱ") {{
{aligns(3)}
}}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')


def main():
    for label, font in (("LiberationSerif-Italic", SERIF_IT),
                        ("NotoSansPhoenician", PHOENICIAN),
                        ("NotoSansTifinagh", TIFINAGH)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent toy-RSA cross-check (built-in pow).
    c = pow(65, 17, 3233)
    check("rsa simulation: c 2790, back to 65, n, ed, hi/lo",
          c == 2790 and pow(c, 2753, 3233) == 65
          and 61 * 53 == 3233 and (17 * 2753) % 3120 == 1
          and c // 256 == 10 and c % 256 == 230,
          f"{c}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: toy RSA -------------
        rsa_src = src("rsa.tsharp", RSA)
        rc, out, err = run(["--no-config", rsa_src,
                            "--outline-font", str(SERIF_IT),
                            "-o", str(tmp / "rsa.ttf")])
        check("toy rsa standalone (Liberation Serif Italic P)",
              rc == 0 and (tmp / "rsa.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "rsa.ttf"))
            check("rsa glyphs + P instructions + prep",
                  f.getGlyphOrder() == [".notdef", "P", "space"]
                  and len(f["glyf"]["P"].program.bytecode)
                  == 114
                  and len(f["prep"].program.bytecode) > 0,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "rsa.ttf").read_bytes()).hexdigest()
            check("rsa bytes unchanged from baseline",
                  got == "b4284ac21a8d5ed66e17bbe6871b26ed"
                         "633749e649f02182479da5957441f5b2",
                  got[:16])

        # --- 2. Hinting: phoenician letters, token, bands -
        pho = src("phoenician.tsharp", PHOENICIAN_SRC)
        rc, out, err = run(["--no-config", pho,
                            "--input-font", str(PHOENICIAN),
                            "-o", str(tmp / "phoenician.ttf")])
        check("hinting phoenician letters (Noto Sans Phoenician)",
              rc == 0 and (tmp / "phoenician.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(PHOENICIAN))
            after = TTFont(str(tmp / "phoenician.ttf"))
            check("phoenician cvt stem token + instructions added",
                  "cvt " not in before
                  and list(after["cvt "].values) == [80]
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 34
                  and [len(after["glyf"][g].program.bytecode)
                       for g in ("u10900", "u10901",
                                 "u10902", "u10903")]
                  == [80, 175, 55, 61]
                  and "fpgm" not in after)
            got = hashlib.sha256(
                (tmp / "phoenician.ttf").read_bytes()).hexdigest()
            check("phoenician bytes unchanged from baseline",
                  got == "11d898143f8956d9b41b7631700c95fd"
                         "60cd09ebf7687271c8ac53e4f17c8312",
                  got[:16])

        # Post names resolve as written (no fix needed).
        p = src("probe.tsharp",
                'glyph("u10900") {\n' + aligns(2) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(PHOENICIAN)])
        check("u10900 post name resolves",
              rc == 0, (out + err)[:160])
        p = src("probe.tsharp",
                'glyph("uni2D30") {\n' + aligns(2) + "\n}\n"
                'glyph("uni2D31") {\n' + aligns(3) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(TIFINAGH)])
        check("uni2D30/uni2D31 post names resolve",
              rc == 0, (out + err)[:160])

        # --- 3. Modify Noto Sans Tifinagh ya/yab ----------
        mod = src("modify.tsharp", TIFINAGH_SRC)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(TIFINAGH), "-o",
                            str(tmp / "modified.ttf")])
        check("modify Noto Sans Tifinagh ya+yab",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(TIFINAGH))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify grew ya/yab, kept glyphs",
                  len(after["glyf"]["uni2D30"]
                      .program.bytecode) == 104
                  and len(before["glyf"]["uni2D30"]
                          .program.bytecode) == 43
                  and len(after["glyf"]["uni2D31"]
                      .program.bytecode) == 129
                  and len(before["glyf"]["uni2D31"]
                          .program.bytecode) == 62
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 164
                  and len(after["fpgm"].program.bytecode)
                  == len(before["fpgm"].program.bytecode)
                  == 3596)
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "606624850f37176b7aa120cd2d865b94"
                         "d4e204a87f484cd15810ed510a9a10c9",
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
        for t in ("rsa", "prime", "keypair", "bigint",
                  "modulus", "ciphertext", "public_key"):
            diag(f"TH001 {t} decl explained",
                 f"{t} x;\n" + H,
                 f"`{t}` 型はありません。RSA・鍵・多倍長整数型自体が無く")
        for t in ("rsa", "bigint", "keypair"):
            diag(f"TH051 var {t} explained",
                 f"prep {{ var x: {t} = 0; }}\n" + H,
                 f"`{t}` 型はありません。素数・法・指数・鍵・平文・暗号文は",
                 absent="もしかして")
        for fn, tail in (("rsa", "冪剰余は fpgm 内 fn"),
                         ("encrypt", "冪剰余は fpgm 内 fn"),
                         ("decrypt", "冪剰余は fpgm 内 fn"),
                         ("modpow", "冪剰余は fpgm 内 fn"),
                         ("powmod", "冪剰余は fpgm 内 fn"),
                         ("mod_inverse", "法逆元は拡張ユークリッド"),
                         ("keygen", "鍵生成・素数判定は無く"),
                         ("is_prime", "鍵生成・素数判定は無く")):
            diag(f"TH057 {fn} explained",
                 f"prep {{ var x: int = {fn}(1); }}\n" + H,
                 f"組み込み関数 `{fn}` はありません。{tail}")
        for field in ("ciphertext", "plaintext", "modulus",
                      "exponent", "key", "prime"):
            diag(f"TH059 {field} is a tape element",
                 "tape<int, 6> stats;\n"
                 f"prep {{ var x: int = stats.{field}; }}\n" + H,
                 f"tape に `.{field}` フィールドはありません"
                 "（RSA・鍵・レコード型は",
                 absent="もしかして")
        for sel in ("Alf", "Bet", "Gaml", "Delt",
                    "Phoenician", "Ox", "House", "Camel",
                    "Door"):
            diag(f"TH004 {sel} is contours",
                 f'glyph("\U00010900") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "フェニキア文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        for sel in ("Ya", "Yab", "Yag", "Yad", "Yaz",
                    "Tifinagh", "Triangle", "Amazigh"):
            diag(f"TH004 {sel} is contours",
                 f'glyph("ⴰ") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "ティフィナグ文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        for name, char, post in (
                ("alf", "\U00010900", "u10900"),
                ("gaml", "\U00010902", "u10902"),
                ("delt", "\U00010903", "u10903"),
                ("phoenician-alf", "\U00010900", "u10900"),
                ("phoenician-bet", "\U00010901", "u10901"),
                ("ya", "ⴰ", "uni2D30"),
                ("yab", "ⴱ", "uni2D31"),
                ("yag", "ⴳ", "uni2D33"),
                ("yad", "ⴷ", "uni2D37"),
                ("yaz", "ⵣ", "uni2D63"),
                ("tifinagh-ya", "ⴰ", "uni2D30"),
                ("tifinagh-yaz", "ⵣ", "uni2D63")):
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
