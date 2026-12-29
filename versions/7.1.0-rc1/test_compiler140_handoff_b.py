#!/usr/bin/env python3
"""compiler140 system B: handoff processing (beta2 maintenance).

The compiler139 handoffs this processes (no version,
specification, diagnostic-code, semantics, exit-code, or
generated-byte change anywhere; diag_catalog.py untouched,
the extension stays in truesharp.py's display layer):

- Floor-division ``//`` relocation is widened under the
  same whole-comment-tail-is-code criterion as
  compiler138/139, to shapes that are still uniquely
  identifiable as the swallowed code tail: comparison /
  logical / bitwise / shift operators and unary ``!`` /
  ``~`` (``7 // y > 1; }``, ``7 // y && z; }``,
  ``7 // y << 1; }``), closers before the semicolon
  (``max(3, 7 // y + 1); }``, ``a[7 // y]; }``, a bare
  identifier before ``);`` relocating like ``y; }``), an
  argument comma continuation when a closer follows
  (``max(7 // y, 3); }``; a prose enumeration
  ``7 // y, z; }`` stays unrelocated), closers followed
  by a further operator (``(7 // y) > 1; }``), and a
  condition opener ending (``if (7 // y > 1) {`` with the
  block body on following lines; statements after ``{``
  on the same line stay unrelocated, a bounded-grammar
  limit, not a decision).  A ternary tail stays
  unrelocated: the language has no ternary operator.
- Decision items are NOT decided here; current behaviour
  is re-pinned only, as decision material:
  * bare identifier without semicolon (``7 // y }``,
    ``7 // TODO }``, EOF ``max(3, 7 // y)``,
    ``if (7 // y) {``) and bare EOF tail with no closer
    (``7 // 2``): indistinguishable from prose, needs a
    mis-relocation tolerance decision.
  * empty-value CLI options (``--output=`` falls back to
    the default / config, ``--outline-json=`` clears a
    config value, choice options and empty config strings
    already reject): acceptance-range change.  The full
    per-option matrix is pinned in
    test_compiler139_handoff_b.py; representative pins
    are repeated here.
  * multiple compose statements (TH050 core fix),
    TH068 exact counterpart naming (diagnostic-detail
    extension), TH002 reclassification, height selectors
    (XHeight stays TH004), string/character literals,
    tokens px values (TH104): core / specification
    decisions.

Normal-input bytes are pinned to the pre-change SHA-256.
Counts here are this suite only; do not add to acceptance
headline.  Not a GA/freeze/completion declaration.
"""
from __future__ import annotations
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
DEJAVU = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
RESULTS = []
H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
     'Baseline.AlignToGrid(); }\nglyph("space") {}\n')
HINT = "`//` は行コメントで、床除算・複合代入ではありません"


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, cwd=ROOT, stdin=None):
    r = subprocess.run(CLI + args, capture_output=True, text=True,
                       cwd=cwd, input=stdin)
    return r.returncode, r.stdout, r.stderr


def main():
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- new uniquely-code tails: relocated to // ---
        for name, text, pos in [
                ("7 // y > 1; } relocated",
                 "prep { var y: int = 2; "
                 "var b: bool = 7 // y > 1; }\n" + H, ":1:40:"),
                ("7 // y == 3; } relocated",
                 "prep { var y: int = 2; "
                 "var b: bool = 7 // y == 3; }\n" + H, ":1:40:"),
                ("7 // y > 1 && y < 9; } relocated",
                 "prep { var y: int = 2; var b: bool = "
                 "7 // y > 1 && y < 9; }\n" + H, ":1:40:"),
                ("7 // y << 1; } relocated",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // y << 1; }\n" + H, ":1:39:"),
                ("7 // y >> 1; } relocated",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // y >> 1; }\n" + H, ":1:39:"),
                ("7 // y & 3; } relocated",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // y & 3; }\n" + H, ":1:39:"),
                ("7 // y | 3; } relocated",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // y | 3; }\n" + H, ":1:39:"),
                ("7 // y ^ 3; } relocated",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // y ^ 3; }\n" + H, ":1:39:"),
                ("7 // !y; } relocated",
                 "prep { var y: int = 2; "
                 "var b: bool = 7 // !y; }\n" + H, ":1:40:"),
                ("7 // ~y; } relocated",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // ~y; }\n" + H, ":1:39:"),
                ("max(7 // y, 3); } comma arg relocated",
                 "prep { var y: int = 2; var x: int = "
                 "max(7 // y, 3); }\n" + H, ":1:43:"),
                ("max(7 // y + 1, 3); } relocated",
                 "prep { var y: int = 2; var x: int = "
                 "max(7 // y + 1, 3); }\n" + H, ":1:43:"),
                ("max(3, 7 // y + 1); } closer-semi relocated",
                 "prep { var y: int = 2; var x: int = "
                 "max(3, 7 // y + 1); }\n" + H, ":1:46:"),
                ("max(3, 7 // y); } bare before ); relocated",
                 "prep { var y: int = 2; var x: int = "
                 "max(3, 7 // y); }\n" + H, ":1:46:"),
                ("a[7 // y + 1]; } relocated",
                 "prep { var y: int = 2; var x: int = "
                 "a[7 // y + 1]; }\n" + H, ":1:41:"),
                ("a[7 // y]; } bare before ]; relocated",
                 "prep { var y: int = 2; var x: int = "
                 "a[7 // y]; }\n" + H, ":1:41:"),
                ("(7 // y + 1); } relocated",
                 "prep { var y: int = 2; var x: int = "
                 "(7 // y + 1); }\n" + H, ":1:40:"),
                ("max(3, (7 // y + 1)); } relocated",
                 "prep { var y: int = 2; var x: int = "
                 "max(3, (7 // y + 1)); }\n" + H, ":1:47:"),
                ("(7 // y) > 1; } closer-operator relocated",
                 "prep { var y: int = 2; var b: bool = "
                 "(7 // y) > 1; }\n" + H, ":1:41:"),
                ("max((7 // y), 3); } closer-comma relocated",
                 "prep { var y: int = 2; var x: int = "
                 "max((7 // y), 3); }\n" + H, ":1:44:"),
                ("7 // y > 1 } (no semicolon) relocated",
                 "prep { var y: int = 2; "
                 "var b: bool = 7 // y > 1 }\n" + H, ":1:40:"),
                ("if (7 // y > 1) { opener relocated",
                 "prep { var y: int = 2; var x: int = 0; "
                 "if (7 // y > 1) {\n x = 2; } }\n" + H,
                 ":1:46:"),
                ("while (7 // y > 1) { opener relocated",
                 "prep { var y: int = 2; var x: int = 0; "
                 "while (7 // y > 1) {\n x = 2; } }\n" + H,
                 ":1:49:"),
                ("EOF max(3, 7 // y + 1); } relocated",
                 "prep { var y: int = 2; var x: int = "
                 "max(3, 7 // y + 1); }", ":1:46:"),
                ("EOF 7 // y > 1; } relocated",
                 "prep { var y: int = 2; "
                 "var b: bool = 7 // y > 1; }", ":1:40:"),
                ("EOF max(7 // y, 3); } relocated",
                 "prep { var y: int = 2; var x: int = "
                 "max(7 // y, 3); }", ":1:43:"),
                ("EOF a[7 // y + 1] relocated",
                 "prep { var y: int = 2; var x: int = "
                 "a[7 // y + 1]", ":1:41:"),
                ("7 // 0x10 + y; } hex compound relocated",
                 "prep { var y: int = 2; var x: int = "
                 "7 // 0x10 + y; }\n" + H, ":1:39:")]:
            path = src(f"new-{len(RESULTS)}.tsharp", text)
            rc, stdout, err = run(["--no-config", path, "--check"])
            check(name,
                  rc == 1 and pos + " error: TH001" in err
                  and HINT in err and "寄せました" in err,
                  err.strip()[:240])

        cmp_path = src("cmp-json.tsharp",
                       "prep { var y: int = 2; "
                       "var b: bool = 7 // y > 1; }\n" + H)
        rc, stdout, err = run(
            ["--no-config", "--format", "json", cmp_path,
             "--check"])
        doc = json.loads(stdout) if stdout.strip() else {}
        diag = (doc.get("diagnostics") or [{}])[0]
        check("cmp JSON at //, reported_* + hint kept",
              rc == 1 and diag.get("code") == "TH001"
              and diag.get("line") == 1
              and diag.get("column") == 40
              and diag.get("reported_line") == 2
              and diag.get("reported_column") == 1
              and "床除算" in (diag.get("context_hint") or "")
              and "寄せました" in (diag.get("cli_note") or ""),
              str(diag)[:300])
        if DEJAVU.is_file():
            rc, stdout, err = run(
                ["--no-config", cmp_path, "--input-font",
                 str(DEJAVU), "--check"])
            check("Modify route cmp tail also at // (1:40)",
                  rc == 1 and ":1:40: error: TH001" in err
                  and HINT in err
                  and "報告位置は2行目1列目" in err,
                  err.strip()[:240])

        # --- prose tails relocate regardless of tail shape
        # (compiler178 F2) ---
        for name, text, pos in [
                ("7 // y } bare ident relocated (compiler178)",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // y }\n" + H, ":1:39:"),
                ("7 // TODO } prose relocated (compiler178)",
                 "prep { var x: int = 7 // TODO }\n" + H,
                 ":1:23:"),
                ("EOF 7 // 2 bare relocated (compiler178)",
                 "prep { var x: int = 7 // 2", ":1:23:"),
                ("EOF max(3, 7 // y) bare closer relocated (compiler178)",
                 "prep { var y: int = 2; var x: int = "
                 "max(3, 7 // y)", ":1:46:"),
                ("if (7 // y) { bare opener relocated (compiler178)",
                 "prep { var y: int = 2; var x: int = 0; "
                 "if (7 // y) {\n x = 2; } }\n" + H, ":1:46:"),
                ("7 // y > 1 counters; } relocated (compiler178)",
                 "prep { var y: int = 2; var b: bool = "
                 "7 // y > 1 counters; }\n" + H, ":1:40:"),
                ("7 // y && ; } trailing op relocated (compiler178)",
                 "prep { var y: int = 2; var b: bool = "
                 "7 // y && ; }\n" + H, ":1:40:"),
                ("7 // y > ; } trailing op relocated (compiler178)",
                 "prep { var y: int = 2; var b: bool = "
                 "7 // y > ; }\n" + H, ":1:40:"),
                ("7 // y, z; } prose enumeration relocated (compiler178)",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // y, z; }\n" + H, ":1:39:"),
                ("7 // y | ; } trailing op relocated (compiler178)",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // y | ; }\n" + H, ":1:39:"),
                ("ternary tail relocated (compiler178) (no ternary)",
                 "prep { var y: int = 2; var x: int = "
                 "7 // y > 1 ? 3 : 4; }\n" + H, ":1:39:"),
                ("7 // .5; } relocated (compiler178) (no .5 literal)",
                 "prep { var x: int = 7 // .5; }\n" + H,
                 ":1:23:"),
                ('7 // f("a"); } string arg relocated (compiler178)',
                 'prep { var x: int = 7 // f("a"); }\n' + H,
                 ":1:23:"),
                ("cond same-line statements relocated (compiler178)",
                 "prep { var y: int = 2; var x: int = 0; "
                 "if (7 // y > 1) { x = 2; } }\n" + H, ":1:46:"),
                ("7 // y } + 1; } brace-continuation relocated (compiler178)",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // y } + 1; }\n" + H, ":1:39:"),
                ("7 // y ++; } relocated (compiler178)",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // y ++; }\n" + H, ":1:39:")]:
            path = src(f"prose-{len(RESULTS)}.tsharp", text)
            rc, stdout, err = run(["--no-config", path, "--check"])
            check(name,
                  rc == 1 and pos + " error: TH001" in err
                  and HINT in err
                  and "寄せました" in err,
                  err.strip()[:240])

        # --- guards still hold for the widened shapes ---
        for name, text, pos in [
                ("string // y > 1; } draws no hint",
                 'glyph("H// y > 1; }") { VerticalPair.'
                 "Leftmost.AlignToGrid(); Baseline."
                 "AlignToGrid(); }\n@@@\n", ":2:1:"),
                ("block comment // y > 1; } draws no hint",
                 "prep { var x: int = 7; /* a // y > 1; } */ }\n"
                 "@@@\n" + H, ":2:1:"),
                ("semicolon trailing // y > 1; } no hint",
                 "prep { var y: int = 2; var x: int = 7; "
                 "// y > 1; }\n@@@\n" + H, ":2:1:")]:
            path = src(f"guard-{len(RESULTS)}.tsharp", text)
            rc, stdout, err = run(["--no-config", path, "--check"])
            check(name,
                  rc == 1 and pos + " error: TH001" in err
                  and HINT not in err
                  and "寄せました" not in err,
                  err.strip()[:240])

        # --- empty-value CLI options: representative re-pins ---
        hello_text = (ROOT / "examples" / "hello.tsharp") \
            .read_text(encoding="utf-8")

        def cli_dir(name, cfg=None):
            d = tmp / name
            d.mkdir()
            (d / "hello.tsharp").write_text(
                hello_text, encoding="utf-8")
            if cfg is not None:
                (d / "truesharp.toml").write_text(
                    cfg, encoding="utf-8")
            return d

        d = cli_dir("empty-output")
        rc, stdout, err = run(
            ["--no-config", "--format", "json", "hello.tsharp",
             "--output="], cwd=d)
        doc = json.loads(stdout) if stdout.strip() else {}
        check("--output= still falls back to hello.ttf",
              rc == 0 and doc.get("output") == "hello.ttf"
              and (d / "hello.ttf").exists(),
              stdout.strip()[:200])
        d = cli_dir("empty-outline-cfg",
                    'outline_json = "nope.json"\n')
        rc, stdout, err = run(
            ["hello.tsharp", "--check", "--outline-json="],
            cwd=d)
        check("--outline-json= still clears config value",
              rc == 0, (stdout + err).strip()[:200])
        rc, stdout, err = run(
            ["--no-config", "hello.tsharp", "--check",
             "--format="], cwd=d)
        check("--format= still rejected (rc 2)",
              rc == 2 and "truesharp: error:" in err,
              err.strip()[:200])
        d = cli_dir("empty-cfg-value", 'output = ""\n')
        rc, stdout, err = run(["hello.tsharp", "--check"], cwd=d)
        check('config output = "" still rejected (rc 2)',
              rc == 2 and "must be a non-empty string" in err,
              err.strip()[:200])

        # --- core / specification decisions: re-pinned only ---
        compose_head = (
            'glyph("A") { Contour[0].Extremes.Left.'
            "AlignToGrid(); Contour[0].Extremes.Bottom."
            "AlignToGrid(); Contour[1].Extremes.Left."
            "AlignToGrid(); Contour[1].Extremes.Bottom."
            "AlignToGrid(); }\n"
            'glyph("acute") { Contour[0].Extremes.Left.'
            "AlignToGrid(); Contour[0].Extremes.Bottom."
            "AlignToGrid(); }\n")
        split = src("compose-split.tsharp", compose_head +
                    'glyph("Aacute") { compose("A"); '
                    'compose("acute" @(400.funits, '
                    "1550.funits)); }\n"
                    'glyph("space") {}\n')
        out = tmp / "compose-split.ttf"
        rc, stdout, err = run(
            ["--no-config", split, "--outline-json",
             str(ROOT / "examples" / "outline-compose.json"),
             "-o", str(out)])
        check("split compose is TH050 (compiler178)",
              rc == 1 and "TH050" in err,
              (stdout + err).strip()[:200])

        th068 = src("th068.tsharp",
                    "tokens { val w = 80.funits; }\n"
                    'glyph("A") {\n'
                    "  VerticalPair.Leftmost.Width."
                    "ConstrainTo(Tokens.w);\n"
                    "  VerticalPair.Leftmost.Inner."
                    "AlignToGrid();\n"
                    "}\n")
        rc, stdout, err = run(["--no-config", th068, "--check"])
        check("TH068 note names exact counterpart (compiler178)",
              rc == 1 and "TH068" in err
              and "競合する相手は 3行目" in err
              and "競合し得る候補" not in err,
              err.strip()[-300:])

        shiftx = src("shiftx.tsharp",
                     'glyph("A") {\n'
                     "  VerticalPair.Leftmost.AlignToGrid();\n"
                     "  Baseline.ShiftX(0.5.px);\n"
                     "}\n")
        rc, stdout, err = run(["--no-config", shiftx, "--check"])
        check("Baseline.ShiftX alone stays TH002",
              rc == 1 and "TH002" in err, err.strip()[:200])

        xheight = src("xheight.tsharp",
                      'glyph("x") {\n'
                      "  VerticalPair.Leftmost.AlignToGrid();\n"
                      "  XHeight.AlignToGrid();\n"
                      "}\n")
        rc, stdout, err = run(["--no-config", xheight, "--check"])
        check("XHeight selector stays TH004 (not added)",
              rc == 1 and "TH004" in err, err.strip()[:200])

        char = src("char.tsharp",
                   'glyph("A") {\n'
                   "  VerticalPair.Leftmost.AlignToGrid();\n"
                   "  HorizontalBar.Middle.AlignToGrid();\n"
                   "  compute { val c = '+'; }\n"
                   "}\n")
        rc, stdout, err = run(["--no-config", char, "--check"])
        check("character literal stays TH001 with code hint",
              rc == 1 and "TH001" in err and "43" in err,
              err.strip()[:240])

        string = src("string.tsharp",
                     'prep { var s: int = "hi"; }\n' + H)
        rc, stdout, err = run(["--no-config", string, "--check"])
        check("string literal stays TH001 (no string type)",
              rc == 1 and "TH001" in err
              and "文字列型はありません" in err,
              err.strip()[:240])

        tokens_px = src("tokens-px.tsharp",
                        "tokens { val w = 0.5.px; }\n" + H)
        rc, stdout, err = run(
            ["--no-config", tokens_px, "--check"])
        check("tokens px value stays TH104 (funits only)",
              rc == 1 and "TH104" in err
              and "tokens の val（CVT登録）に置けるのは funits の値だけ" in err
              and "const に置けます"
                  in err,
              err.strip()[:240])

        # --- normal-input bytes pinned ---
        hello = str(ROOT / "examples" / "hello.tsharp")
        out = tmp / "hello.ttf"
        rc, stdout, err = run(
            ["--no-config", "--format", "json", hello,
             "-o", str(out)])
        doc = json.loads(stdout) if stdout.strip() else {}
        check("hello bytes pinned, no diagnostics",
              rc == 0 and err == "" and out.exists()
              and doc.get("diagnostics") == []
              and hashlib.sha256(
                  out.read_bytes()).hexdigest().startswith(
                      "9d2643200f39f2b7"),
              stdout.strip()[:200])
        standalone = str(ROOT / "examples" / "standalone-H.tsharp")
        out = tmp / "standalone-h.ttf"
        rc, stdout, err = run(
            ["--no-config", standalone, "--outline-json",
             str(ROOT / "examples" / "outline-H.json"),
             "-o", str(out)])
        check("standalone-H bytes pinned",
              rc == 0 and err == "" and out.exists()
              and hashlib.sha256(
                  out.read_bytes()).hexdigest().startswith(
                      "ef754e1d799e2955"),
              (stdout + err).strip()[:200])

    passed = sum(1 for _name, ok in RESULTS if ok)
    print(f"{passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
