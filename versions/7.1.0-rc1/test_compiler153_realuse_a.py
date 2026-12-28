#!/usr/bin/env python3
"""compiler153 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on examples
different from compiler130-152 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck, Langton's ant, Minsky
machine, abelian sandpile, busy beaver, Tower of Hanoi,
Josephus, KMP, Dijkstra, knapsack, BFS maze, Kruskal,
Levenshtein, Mandelbrot, 8-queens, perceptron, Huffman,
CRC-16, toy RSA):

1. Turing-complete play: xorshift16 PRNG (seed 44257,
   first value 54031) driving a Fisher-Yates shuffle of
   deck 0..7 -> [5, 3, 6, 1, 4, 0, 2, 7], final state
   1013, verified against an independent Python
   simulation.  Outline borrowed from IPA Gothic
   (ipag.ttf, UPEM 2048) glyph U+3042 (3 contours);
   that file had not been used before (the P Gothic
   ipagp.ttf is the usual probe outline font).
2. Easier hinting: lycian letters a/e/b/bh in Noto Sans
   Lycian Regular (UPEM 1000, 34 glyphs, no fpgm,
   instructions initially empty; contours 2/1/3/1),
   ppem bands on a, a stem token 80.funits on e
   (VerticalPair.Leftmost.Width; the same token on a
   and b is ambiguous, TH067, so it sits on e), via
   Modify keep-append.
3. Modifying an existing font: Noto Sans Cherokee
   Regular (UPEM 1000, 273 glyphs) glyphs uni13A0
   (a, 2 contours, 51->112 bytes) and uni13A1
   (e, 2 contours, 156->217 bytes), keep-append;
   glyph count and fpgm length (3,596 bytes) unchanged.

Friction found was diagnostic, not semantic.  Probing the
natural next spellings showed bare/generic or misleading
diagnostics for: random/rng/prng/seed/shuffle/deck/card/
generator/state declarations (bare TH001), the same names
as var types (bare TH051), random/rand/randint/shuffle/
srand/seed/xorshift/choice/sample/next_random/draw/deal
builtins (bare TH057), tape fields state/random/deck/
card/draw/shuffle/next/rng (bare TH059; .seed was
explained only as a CRC initial value), Ahsa/Bairkan/
Giba/Dags/Gothic/Rune, Lycian/Bh and Cherokee/Syllable/
Syllabary/Ga/Ka/A/E selectors (sent to raw_pt), and
glyph("ahsa"/"bairkan"/"gothic-ahsa"/"lycian-a"/
"lycian-bh"/"cherokee-a"/"cherokee-e"/"syllable-a")
(generic TH071).  Stem/Stroke selectors already explained
themselves.  Bare "ga"/"ka" are deliberately not decoded
in TH071 (also kana romanisation / other syllabaries)
and Rune/Bh/Ga/Ka/A/E selectors are gated on a glyph of
that script on the same line.  These tests pin the
diag-catalog fixes; normal-input output bytes are
unchanged (hashes compared against the pre-edit
baseline).  Not a GA/freeze/completion declaration.
"""
from __future__ import annotations
import hashlib, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
IPA = Path("/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf")
IPA_P = Path("/usr/share/fonts/opentype/ipafont-gothic/ipagp.ttf")
LYCIAN = Path("/usr/share/fonts/truetype/noto/"
              "NotoSansLycian-Regular.ttf")
CHEROKEE = Path("/usr/share/fonts/truetype/noto/"
                "NotoSansCherokee-Regular.ttf")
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


XORSHIFT = """\
// xorshift16 seed 44257 + Fisher-Yates shuffle of 0..7.
tape<int, 8> deck;
tape<int, 8> stats;
fpgm {
  fn next16(state: int) -> int {
    var x: int = state;
    x = (x ^ ((x << 7) & 65535)) & 65535;
    x = x ^ (x >> 9);
    x = (x ^ ((x << 8) & 65535)) & 65535;
    return x;
  }
}
prep {
  var s: int = 44257;
  var i: int = 0;
  while (i < 8) { deck[i] = i; i = i + 1; }
  i = 7;
  while (i > 0) {
    s = next16(s);
    var j: int = s % (i + 1);
    var t: int = deck[i];
    deck[i] = deck[j];
    deck[j] = t;
    i = i - 1;
  }
  stats[0] = s;
  stats[1] = deck[0];
  stats[2] = next16(44257);
}
glyph("あ") {
""" + aligns(3) + """
  compute {
    Contour[0].Extremes.Left.ShiftX(cast<px>(deck[0] % 4));
  }
}
glyph("space") {}
"""

LYCIAN_SRC = f"""\
tokens {{
  val stem = 80.funits;
}}
glyph("\U00010280") {{
{aligns(2)}
  when (ppem) {{
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }}
}}
glyph("\U00010281") {{
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
{aligns(1, skip=((0, "Left"),))}
}}
glyph("\U00010282") {{
{aligns(3)}
}}
glyph("\U00010283") {{
{aligns(1)}
}}
"""

CHEROKEE_SRC = f"""\
glyph("Ꭰ") {{
{aligns(2)}
}}
glyph("Ꭱ") {{
{aligns(2)}
}}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')


def main():
    for label, font in (("IPAGothic", IPA),
                        ("NotoSansLycian", LYCIAN),
                        ("NotoSansCherokee", CHEROKEE)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent xorshift16 + Fisher-Yates cross-check.
    def nxt(x):
        x = (x ^ ((x << 7) & 0xFFFF)) & 0xFFFF
        x = x ^ (x >> 9)
        x = (x ^ ((x << 8) & 0xFFFF)) & 0xFFFF
        return x

    deck = list(range(8))
    s = 44257
    for i in range(7, 0, -1):
        s = nxt(s)
        j = s % (i + 1)
        deck[i], deck[j] = deck[j], deck[i]
    check("xorshift simulation: first, deck, final state",
          nxt(44257) == 54031
          and deck == [5, 3, 6, 1, 4, 0, 2, 7]
          and s == 1013,
          f"{deck} {s}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: xorshift shuffle ----
        xor_src = src("xorshift.tsharp", XORSHIFT)
        rc, out, err = run(["--no-config", xor_src,
                            "--outline-font", str(IPA),
                            "-o", str(tmp / "xorshift.ttf")])
        check("xorshift shuffle standalone (IPA Gothic U+3042)",
              rc == 0 and (tmp / "xorshift.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "xorshift.ttf"))
            check("xorshift glyphs + instructions + prep",
                  f.getGlyphOrder() == [".notdef", "uni3042",
                                        "space"]
                  and len(f["glyf"]["uni3042"]
                          .program.bytecode) == 122
                  and len(f["prep"].program.bytecode) > 0,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "xorshift.ttf").read_bytes()).hexdigest()
            check("xorshift bytes unchanged from baseline",
                  got == "ff9f7c11a22f2e78bd3f06b8e29e57b"
                         "225e9b32beb02963bf86b8bf9df745149",
                  got[:16])

        # --- 2. Hinting: lycian letters, token, bands -----
        lyc = src("lycian.tsharp", LYCIAN_SRC)
        rc, out, err = run(["--no-config", lyc,
                            "--input-font", str(LYCIAN),
                            "-o", str(tmp / "lycian.ttf")])
        check("hinting lycian letters (Noto Sans Lycian)",
              rc == 0 and (tmp / "lycian.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(LYCIAN))
            after = TTFont(str(tmp / "lycian.ttf"))
            check("lycian cvt stem token + instructions added",
                  "cvt " not in before
                  and list(after["cvt "].values) == [80]
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 34
                  and [len(after["glyf"][g].program.bytecode)
                       for g in ("u10280", "u10281",
                                 "u10282", "u10283")]
                  == [175, 72, 67, 55]
                  and "fpgm" not in after)
            got = hashlib.sha256(
                (tmp / "lycian.ttf").read_bytes()).hexdigest()
            check("lycian bytes unchanged from baseline",
                  got == "9a4a93e143543d4258696bd3f131d3ad"
                         "71ae5163e8a1b170ed548d40c940b07f",
                  got[:16])

        # Post names resolve as written (no fix needed).
        p = src("probe.tsharp",
                'glyph("u10280") {\n' + aligns(2) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(LYCIAN)])
        check("u10280 post name resolves",
              rc == 0, (out + err)[:160])
        p = src("probe.tsharp",
                'glyph("uni13A0") {\n' + aligns(2) + "\n}\n"
                'glyph("uni13A1") {\n' + aligns(2) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(CHEROKEE)])
        check("uni13A0/uni13A1 post names resolve",
              rc == 0, (out + err)[:160])

        # --- 3. Modify Noto Sans Cherokee a/e -------------
        mod = src("modify.tsharp", CHEROKEE_SRC)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(CHEROKEE), "-o",
                            str(tmp / "modified.ttf")])
        check("modify Noto Sans Cherokee a+e",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(CHEROKEE))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify grew a/e, kept glyphs",
                  len(after["glyf"]["uni13A0"]
                      .program.bytecode) == 112
                  and len(before["glyf"]["uni13A0"]
                          .program.bytecode) == 51
                  and len(after["glyf"]["uni13A1"]
                      .program.bytecode) == 217
                  and len(before["glyf"]["uni13A1"]
                          .program.bytecode) == 156
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 273
                  and len(after["fpgm"].program.bytecode)
                  == len(before["fpgm"].program.bytecode)
                  == 3596)
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "838aabd90c89a116a2d7aeae2e635867"
                         "8803d0c9fd1e7ce45d03031f253ab00d",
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
        for t in ("random", "rng", "prng", "seed",
                  "shuffle", "deck", "card", "generator"):
            diag(f"TH001 {t} decl explained",
                 f"{t} x;\n" + H,
                 f"`{t}` 型はありません。乱数生成器・山札型自体が無く")
        for t in ("random", "rng", "seed", "deck"):
            diag(f"TH051 var {t} explained",
                 f"prep {{ var x: {t} = 0; }}\n" + H,
                 f"`{t}` 型はありません。種・状態は int 変数",
                 absent="もしかして")
        for fn, tail in (("random", "真の乱数源は無く"),
                         ("rand", "真の乱数源は無く"),
                         ("randint", "真の乱数源は無く"),
                         ("xorshift", "真の乱数源は無く"),
                         ("next_random", "真の乱数源は無く"),
                         ("srand", "種は int 変数の初期値"),
                         ("seed", "種は int 変数の初期値"),
                         ("shuffle", "シャッフル・抽選は"),
                         ("choice", "シャッフル・抽選は"),
                         ("sample", "シャッフル・抽選は"),
                         ("draw", "シャッフル・抽選は"),
                         ("deal", "シャッフル・抽選は")):
            diag(f"TH057 {fn} explained",
                 f"prep {{ var x: int = {fn}(1); }}\n" + H,
                 f"組み込み関数 `{fn}` はありません。{tail}")
        for field in ("seed", "state", "random", "deck",
                      "card", "draw", "shuffle", "next",
                      "rng"):
            diag(f"TH059 {field} is a tape element",
                 "tape<int, 8> stats;\n"
                 f"prep {{ var x: int = stats.{field}; }}\n" + H,
                 f"tape に `.{field}` フィールドはありません"
                 "（乱数生成器・山札・",
                 absent="もしかして")
        for sel in ("Ahsa", "Bairkan", "Giba", "Dags",
                    "Gothic", "Rune"):
            diag(f"TH004 {sel} is contours",
                 f'glyph("\U00010330") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "ゴート文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        for sel in ("Lycian", "Bh"):
            diag(f"TH004 {sel} is contours",
                 f'glyph("\U00010280") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "リュキア文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        for sel in ("Cherokee", "Syllable", "Syllabary",
                    "Ga", "Ka", "A", "E"):
            diag(f"TH004 {sel} is contours",
                 f'glyph("Ꭰ") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "チェロキー文字は音節名では選べず",
                 args=outline, absent="raw_pt(n)")
        for name, char, post in (
                ("ahsa", "\U00010330", "u10330"),
                ("bairkan", "\U00010331", "u10331"),
                ("giba", "\U00010332", "u10332"),
                ("dags", "\U00010333", "u10333"),
                ("gothic-ahsa", "\U00010330", "u10330"),
                ("lycian-a", "\U00010280", "u10280"),
                ("lycian-e", "\U00010281", "u10281"),
                ("lycian-b", "\U00010282", "u10282"),
                ("lycian-bh", "\U00010283", "u10283"),
                ("lycian-g", "\U00010284", "u10284"),
                ("cherokee-a", "Ꭰ", "uni13A0"),
                ("cherokee-e", "Ꭱ", "uni13A1"),
                ("cherokee-i", "Ꭲ", "uni13A2"),
                ("cherokee-o", "Ꭳ", "uni13A3"),
                ("syllable-a", "Ꭰ", "uni13A0")):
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
