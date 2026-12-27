#!/usr/bin/env python3
"""compiler149 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on examples
different from compiler130-148 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck, Langton's ant, Minsky
machine, abelian sandpile, busy beaver, Tower of Hanoi,
Josephus, KMP, Dijkstra, knapsack, BFS maze, Kruskal,
Levenshtein, Mandelbrot, 8-queens):

1. Turing-complete play: a perceptron trained on AND
   (weights and bias in one tape, data rows flattened into
   another; 6 epochs, 10 updates, final weights [2, 1, -2],
   predictions [0, 0, 0, 1], verified against an independent
   Python simulation), outline borrowed from Liberation
   Sans Bold glyph N.
2. Easier hinting: dice faces 1-4 in Noto Sans Symbols2
   (UPEM 1000, 2,674 glyphs, face instructions initially
   empty; contours 3/4/5/6), a stem token on face 2
   (VerticalPair.Leftmost.Width; the Contour[1] left align
   is omitted as it conflicts, TH068), ppem bands on face 1,
   via Modify keep-append.
3. Modifying an existing font: Noto Sans Georgian Regular
   (UPEM 1000, 225 glyphs) glyphs uni10D0 (ani, 1 contour,
   76->131 bytes) and uni10D1 (bani, 2 contours, 38->99
   bytes), keep-append; glyph count and fpgm length
   (3,596 bytes) unchanged.

Friction found was diagnostic, not semantic.  Probing the
natural next spellings showed bare/generic or misleading
diagnostics for: neuron/Perceptron/tensor/matrix/model/
dataset/vector declarations (bare TH001), var w: neuron /
vector / weights (bare TH051; vector did-you-meaned to
Selector), sigmoid/relu/train/fit/predict/classify/dot
builtins (bare TH057), tape fields bias/weights/epoch/loss/
accuracy (bare TH059; weights/epoch did-you-meaned to
Height/Touch), Die/Dice/Pip/Pips/Face/Border/Frame/Corner/
Rounded and Ani/Bani/Gani/Doni/Mkhedruli/Georgian/
Asomtavruli selectors (sent to raw_pt; Corner
did-you-meaned to Contour), and glyph("die-1"/"dice-2"/
"die-one"/"dice-face-1"/"face-1"/"ani"/"bani"/"gani"/
"georgian-ani"/"mkhedruli-ani") (generic TH071).  These
tests pin the diag-catalog fixes; normal-input output
bytes are unchanged (hashes compared against the pre-edit
baseline).  Not a GA/freeze/completion declaration.
"""
from __future__ import annotations
import hashlib, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
LIBSANSB = Path("/usr/share/fonts/truetype/liberation/"
                "LiberationSans-Bold.ttf")
SYM2 = Path("/usr/share/fonts/truetype/noto/"
            "NotoSansSymbols2-Regular.ttf")
GEORGIAN = Path("/usr/share/fonts/truetype/noto/"
                "NotoSansGeorgian-Regular.ttf")
IPA = Path("/usr/share/fonts/opentype/ipafont-gothic/ipagp.ttf")
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, cwd=None):
    r = subprocess.run(CLI + args, capture_output=True, text=True,
                       cwd=cwd or ROOT)
    return r.returncode, r.stdout, r.stderr


PERC = """\
// Perceptron for AND: weights w[0], w[1], bias w[2];
// data rows are (x1, x2, y) flattened into one tape.
tape<int, 3> w;
tape<int, 12> data;
tape<int, 4> pred;
tape<int, 3> stats;
prep {
  data[0] = 0; data[1] = 0; data[2] = 0;
  data[3] = 0; data[4] = 1; data[5] = 0;
  data[6] = 1; data[7] = 0; data[8] = 0;
  data[9] = 1; data[10] = 1; data[11] = 1;
  var epoch: int = 0;
  var updates: int = 0;
  var errors: int = 1;
  while (errors > 0) {
    if (epoch < 100) {
      epoch += 1;
      errors = 0;
      var i: int = 0;
      while (i < 4) {
        var s: int = w[0] * data[i * 3] + w[1] * data[i * 3 + 1] + w[2];
        var p: int = 0;
        if (s > 0) { p = 1; }
        var y: int = data[i * 3 + 2];
        if (p != y) {
          errors += 1;
          updates += 1;
          var d: int = y - p;
          w[0] += d * data[i * 3];
          w[1] += d * data[i * 3 + 1];
          w[2] += d;
        }
        i += 1;
      }
    }
    if (epoch >= 100) { errors = 0; }
  }
  var j: int = 0;
  while (j < 4) {
    var s2: int = w[0] * data[j * 3] + w[1] * data[j * 3 + 1] + w[2];
    pred[j] = 0;
    if (s2 > 0) { pred[j] = 1; }
    j += 1;
  }
  stats[0] = epoch;
  stats[1] = updates;
  stats[2] = w[0] + w[1] + w[2];
}
glyph("N") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  compute {
    Contour[0].Extremes.Left.ShiftX(cast<px>(stats[0] % 4));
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


DICE = f"""\
tokens {{
  val stem = 90.funits;
}}
glyph("⚀") {{
{aligns(3)}
  when (ppem) {{
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }}
}}
glyph("⚁") {{
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
{aligns(4, skip=((1, "Left"),))}
}}
glyph("⚂") {{
{aligns(5)}
}}
glyph("⚃") {{
{aligns(6)}
}}
"""

GEO = f"""\
glyph("ა") {{
{aligns(1)}
}}
glyph("ბ") {{
{aligns(2)}
}}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')


def main():
    for label, font in (("LiberationSans-Bold", LIBSANSB),
                        ("NotoSansSymbols2", SYM2),
                        ("NotoSansGeorgian", GEORGIAN)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent perceptron cross-check.
    data = [(0, 0, 0), (0, 1, 0), (1, 0, 0), (1, 1, 1)]
    w = [0, 0, 0]
    epochs = updates = 0
    errors = 1
    while errors > 0 and epochs < 100:
        epochs += 1
        errors = 0
        for x1, x2, y in data:
            p = 1 if w[0] * x1 + w[1] * x2 + w[2] > 0 else 0
            if p != y:
                errors += 1
                updates += 1
                d = y - p
                w[0] += d * x1
                w[1] += d * x2
                w[2] += d
    pred = [1 if w[0] * a + w[1] * b + w[2] > 0 else 0
            for a, b, _ in data]
    check("perceptron simulation: 6 epochs, w [2,1,-2], "
          "10 updates, pred [0,0,0,1]",
          epochs == 6 and w == [2, 1, -2] and updates == 10
          and pred == [0, 0, 0, 1],
          f"{epochs} {w} {updates} {pred}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: perceptron ----------
        perc = src("perc.tsharp", PERC)
        rc, out, err = run(["--no-config", perc,
                            "--outline-font", str(LIBSANSB),
                            "-o", str(tmp / "perc.ttf")])
        check("perceptron standalone (Liberation Sans Bold N)",
              rc == 0 and (tmp / "perc.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "perc.ttf"))
            check("perceptron glyphs + N instructions + prep",
                  f.getGlyphOrder() == [".notdef", "N", "space"]
                  and len(f["glyf"]["N"].program.bytecode)
                  == 106
                  and len(f["prep"].program.bytecode) > 0,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "perc.ttf").read_bytes()).hexdigest()
            check("perceptron bytes unchanged from baseline",
                  got == "830c7f257b9cc609e7cd992b6627c1b"
                         "ac7b5d5be1462c079f99c6f4e79509c1a",
                  got[:16])

        # --- 2. Hinting: dice faces, token, ppem bands ----
        dice = src("dice.tsharp", DICE)
        rc, out, err = run(["--no-config", dice,
                            "--input-font", str(SYM2),
                            "-o", str(tmp / "dice.ttf")])
        check("hinting dice faces (Noto Sans Symbols2)",
              rc == 0 and (tmp / "dice.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(SYM2))
            after = TTFont(str(tmp / "dice.ttf"))
            check("dice cvt stem token + instructions added",
                  "cvt " not in before
                  and list(after["cvt "].values) == [90]
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 2674
                  and [len(after["glyf"][g].program.bytecode)
                       for g in ("uni2680", "uni2681",
                                 "uni2682", "uni2683")]
                  == [181, 90, 79, 85]
                  and "fpgm" not in after)
            got = hashlib.sha256(
                (tmp / "dice.ttf").read_bytes()).hexdigest()
            check("dice bytes unchanged from baseline",
                  got == "80c84253eaa31b8129f429217d31018b"
                         "9afbb8782def2c84e59ca9699b15b64a",
                  got[:16])

        # Post names resolve as written (no fix needed).
        p = src("probe.tsharp",
                'glyph("uni2680") {\n' + aligns(3) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(SYM2)])
        check("uni2680 post name resolves",
              rc == 0, (out + err)[:160])
        p = src("probe.tsharp",
                'glyph("uni10D0") {\n' + aligns(1) + "\n}\n"
                'glyph("uni10D1") {\n' + aligns(2) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(GEORGIAN)])
        check("uni10D0/uni10D1 post names resolve",
              rc == 0, (out + err)[:160])

        # --- 3. Modify Noto Sans Georgian ani/bani --------
        mod = src("modify.tsharp", GEO)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(GEORGIAN), "-o",
                            str(tmp / "modified.ttf")])
        check("modify Noto Sans Georgian ani+bani",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(GEORGIAN))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify grew ani/bani, kept glyphs",
                  len(after["glyf"]["uni10D0"]
                      .program.bytecode) == 131
                  and len(before["glyf"]["uni10D0"]
                          .program.bytecode) == 76
                  and len(after["glyf"]["uni10D1"]
                      .program.bytecode) == 99
                  and len(before["glyf"]["uni10D1"]
                          .program.bytecode) == 38
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 225
                  and len(after["fpgm"].program.bytecode)
                  == len(before["fpgm"].program.bytecode)
                  == 3596)
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "580e2bd15fed00692fe43a6fde39766"
                         "1e41e69690a6508909a9b7f1d97158fd9",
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
        diag("TH001 neuron decl explained",
             "neuron w;\n" + H,
             "`neuron` 型はありません。モデル・テンソル型自体が無く")
        diag("TH001 Perceptron decl explained",
             "prep { Perceptron p; }\n" + H,
             "`Perceptron` 型はありません。モデル・テンソル型自体が無く")
        for t in ("neuron", "vector", "weights"):
            diag(f"TH051 var {t} explained",
                 f"prep {{ var w: {t} = 0; }}\n" + H,
                 f"`{t}` 型はありません。重みとバイアスは",
                 absent="Selector")
        for fn, tail in (("sigmoid", "活性化は閾値比較"),
                         ("relu", "活性化は閾値比較"),
                         ("train", "学習は while ループ"),
                         ("fit", "学習は while ループ"),
                         ("predict", "推論は重み付き和"),
                         ("classify", "推論は重み付き和"),
                         ("dot", "推論は重み付き和")):
            diag(f"TH057 {fn} explained",
                 f"prep {{ var x: int = {fn}(1); }}\n" + H,
                 f"組み込み関数 `{fn}` はありません。{tail}")
        for field in ("bias", "weights", "epoch", "loss",
                      "accuracy"):
            diag(f"TH059 {field} is a tape element",
                 "tape<int, 3> w;\n"
                 f"prep {{ var x: int = w.{field}; }}\n" + H,
                 f"tape に `.{field}` フィールドはありません",
                 absent="Height")
        for sel in ("Die", "Pip", "Face", "Corner", "Border"):
            diag(f"TH004 {sel} is contours",
                 f'glyph("⚀") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "サイコロの面は外枠も目",
                 args=outline, absent="raw_pt(n)")
        for sel in ("Ani", "Bani", "Mkhedruli", "Georgian"):
            diag(f"TH004 {sel} is contours",
                 f'glyph("ა") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "ジョージア文字はムヘドルリ等の書体名や",
                 args=outline, absent="raw_pt(n)")
        for name, char, post in (
                ("die-1", "⚀", "uni2680"),
                ("dice-2", "⚁", "uni2681"),
                ("die-one", "⚀", "uni2680"),
                ("dice-face-1", "⚀", "uni2680"),
                ("face-1", "⚀", "uni2680"),
                ("ani", "ა", "uni10D0"),
                ("bani", "ბ", "uni10D1"),
                ("gani", "გ", "uni10D2"),
                ("georgian-ani", "ა", "uni10D0"),
                ("mkhedruli-ani", "ა", "uni10D0")):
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
