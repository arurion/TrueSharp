#!/usr/bin/env python3
"""compiler130 system A: real-use verification (beta2 maintenance).

The three required uses -- Turing-complete play, easier hinting,
modifying an existing font -- were run end to end on real fonts.
The friction found was diagnostic, not semantic: every Modify
source diagnostic collapsed to ``ソース診断 THxxx (pos=N)`` with
no line/column/caret and no contextual hint, a parameter/global
name collision (TH011) and a reserved word used as a name (TH001)
gave no usable next step, and a missing declared glyph (TH071)
pointed at [[modify.glyphs]] config instead of naming the glyph.
These tests pin the CLI/diag-catalog fixes; normal-input output
bytes are unchanged (checked against the pre-fix examples by the
existing suites).  Not a GA/freeze/completion declaration.
"""
from __future__ import annotations
import json, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
DEJAVU = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
SERIF = Path("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf")
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, stdin=None):
    r = subprocess.run(CLI + args, input=stdin, capture_output=True,
                       text=True, cwd=ROOT)
    return r.returncode, r.stdout, r.stderr


def main():
    sys.path.insert(0, str(ROOT))
    import diag_catalog

    # TH070 contextual hints (unit level; no font needed)
    check("TH070 unitsPerEm hint",
          "2048" in (diag_catalog.contextual_hint(
              "TH070", "", "unitsPerEm 1000 != 2048") or ""))
    check("TH070 malformed outline JSON hint",
          "JSON" in (diag_catalog.contextual_hint(
              "TH070", "", "outline JSON is malformed: x") or ""))
    check("TH070 post-name hint",
          "post" in (diag_catalog.contextual_hint(
              "TH070", "", "post 形式2.0 の追加名 '.null' が") or ""))
    # TH071 names the declaration at the column, not the first
    # glyph on a shared line.
    hint = diag_catalog.contextual_hint(
        "TH071", 'glyph("H") {} glyph("NoSuchXYZ") {}', "",
        column=15) or ""
    check("TH071 column picks second declaration",
          "NoSuchXYZ" in hint, hint)

    for label, font in (("DejaVuSans", DEJAVU), ("DejaVuSerif", SERIF)):
        check(f"real font present {label}", font.is_file(), str(font))

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- Modify source diagnostic keeps its position --------
        typo = src("typo.tsharp",
                   'glyph("H") { Basline.AlignToGrid(); }\n')
        rc, out, err = run(["--no-config", typo, "--input-font",
                            str(DEJAVU), "--check"])
        check("modify typo TH004 line:col + caret + did-you-mean",
              rc == 1 and ":1:14:" in err and "^" in err
              and "もしかして `Baseline`" in err
              and "pos=" not in err, err.strip()[:200])
        rc, out, err = run(["--no-config", "--format", "json", typo,
                            "--input-font", str(DEJAVU), "--check"])
        try:
            diag = json.loads(out)["diagnostics"][0]
        except Exception:
            diag = {}
        check("modify typo json line/column/detail/context_hint",
              rc == 1 and diag.get("line") == 1
              and diag.get("column") == 14
              and diag.get("detail") == "ソース診断 TH004 (pos=13)"
              and "Baseline" in (diag.get("context_hint") or ""),
              str(diag)[:200])

        # serif TH067 (genuine ambiguity, kept) now points at the
        # selector instead of a bare byte offset.
        rc, out, err = run(["--no-config",
                            str(ROOT / "examples/hint-H.tsharp"),
                            "--input-font", str(SERIF), "--check"])
        check("serif TH067 position + selector line",
              rc == 1 and "TH067" in err and ":6:3:" in err
              and "VerticalPair.Leftmost" in err
              and "Contour[i].Extremes" in err, err.strip()[:200])

        # missing declared glyph is named, not sent to config
        miss = src("miss.tsharp",
                   'glyph("H") { Baseline.AlignToGrid(); '
                   'VerticalPair.Leftmost.AlignToGrid(); }\n'
                   'glyph("NoSuchXYZ") { Baseline.AlignToGrid(); }\n')
        rc, out, err = run(["--no-config", miss, "--input-font",
                            str(DEJAVU), "--check"])
        check("modify TH071 names missing glyph at its line",
              rc == 1 and "TH071" in err and ":2:1:" in err
              and "`NoSuchXYZ`" in err, err.strip()[:200])

        # --- Turing-complete play: name-collision friction ------
        collide = src(
            "collide.tsharp",
            "fpgm { fn f(n: int) -> int { return n + 1; } }\n"
            "prep { var n: int = 1; n = f(n); }\n"
            'glyph("H") { Baseline.AlignToGrid(); '
            "VerticalPair.Leftmost.AlignToGrid(); }\n")
        rc, out, err = run(["--no-config", collide, "--check"])
        check("TH011 param/global collision explained",
              rc == 1 and "TH011" in err
              and "シャドーイングは全面禁止" in err
              and "`n`" in err, err.strip()[:200])

        reserved = src(
            "reserved.tsharp",
            "fpgm { fn select(p: int) -> int { return p; } }\n"
            'glyph("H") { Baseline.AlignToGrid(); '
            "VerticalPair.Leftmost.AlignToGrid(); }\n")
        rc, out, err = run(["--no-config", reserved, "--check"])
        check("TH001 reserved word as fn name explained",
              rc == 1 and "TH001" in err and "予約語" in err
              and "`select`" in err, err.strip()[:200])

        # fib + Collatz through tape/fn/while, standalone + modify
        fib = src(
            "fib.tsharp",
            "tape<int, 16> t;\n"
            "fpgm { fn collatz_step(n: int) -> int { "
            "if (n % 2 == 0) { return n / 2; } "
            "return n * 3 + 1; } }\n"
            "prep { var a: int = 0; var b: int = 1; "
            "var i: int = 0;\n"
            "  while (i < 10) { var c: int = a + b; a = b; "
            "b = c; t[i] = a; i = i + 1; }\n"
            "  var nn: int = 27; var steps: int = 0;\n"
            "  while (nn != 1) { nn = collatz_step(nn); "
            "steps = steps + 1; }\n"
            "  t[15] = steps; }\n"
            'glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
            "Baseline.AlignToGrid();\n"
            "  compute { var x: int = t[15]; "
            "while (x > 0) { x = x - 1; } } }\n")
        rc, out, err = run(["--no-config", fib, "-o",
                            str(tmp / "fib.ttf")])
        check("fib+collatz standalone", rc == 0
              and (tmp / "fib.ttf").is_file(), (out + err)[:160])
        rc, out, err = run(["--no-config", fib, "--input-font",
                            str(DEJAVU), "-o",
                            str(tmp / "fib-modify.ttf")])
        check("fib+collatz modify real font", rc == 0
              and (tmp / "fib-modify.ttf").is_file(),
              (out + err)[:160])

        # --- hinting friction: one axis only -> TH002 -----------
        one_axis = src("one.tsharp",
                       'glyph("H") { Baseline.AlignToGrid(); '
                       "CapHeight.AlignToGrid(); }\n")
        rc, out, err = run(["--no-config", one_axis, "--check"])
        check("TH002 hint names both axes",
              rc == 1 and "TH002" in err and "X軸・Y軸" in err,
              err.strip()[:200])

        # --- CLI flag typo --------------------------------------
        rc, out, err = run(["--inputfont", str(DEJAVU), typo])
        check("CLI --inputfont did-you-mean",
              rc == 2 and "did you mean --input-font?" in err,
              err.strip()[-160:])
        rc, out, err = run(["--bogus", typo])
        check("CLI --bogus unchanged (no suggestion)",
              rc == 2 and "unrecognized arguments: --bogus" in err
              and "did you mean" not in err, err.strip()[-160:])

    passed = sum(1 for _, ok in RESULTS if ok)
    print(f"test_compiler130_realuse_a: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
