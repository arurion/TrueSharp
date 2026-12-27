#!/usr/bin/env python3
"""compiler137 system B: handoff processing (beta2 maintenance).

The compiler136 handoff this processes (no diagnostic code,
semantics, exit-code, or generated-byte change anywhere):

- `//` floor-division diagnostic position: `7 // 2` /
  `x //= 2` is a line comment, so the parser reports TH001
  at the first token of a following line.  The display
  layer now points the header/caret and the JSON
  line/column at the `//` itself when the shape is
  unambiguous, keeping the parser's reported position in
  the note text and in JSON reported_line/reported_column.
  Conservative non-matches (semicolon-terminated trailing
  comment, `//` inside a string or block comment,
  intervening code, mid-line error) keep the reported
  position exactly.  (compiler138 later extended the
  uniquely identifiable identifier-tail and EOF-tail
  shapes; the two affected pins below were updated.)
- Multiple compose statements (TH050), TH068 exact
  counterpart naming, TH002 reclassification, height
  selectors, and string/character literals remain core /
  specification decisions, not made here; current
  behaviour is re-pinned only.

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


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args):
    r = subprocess.run(CLI + args, capture_output=True, text=True,
                       cwd=ROOT)
    return r.returncode, r.stdout, r.stderr


def main():
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- // floor division: position moves to the // ---
        floordiv = src("floordiv.tsharp",
                       "prep { var x: int = 7 // 2; }\n" + H)
        rc, stdout, err = run(["--no-config", floordiv, "--check"])
        lines = err.splitlines()
        check("text header/caret point at // (1:23), exit 1",
              rc == 1
              and lines[0].endswith(
                  ":1:23: error: TH001 SyntaxError [lexical]")
              and lines[1] == "  prep { var x: int = 7 // 2; }"
              and lines[2] == " " * 24 + "^"
              and "診断位置は原因の `//`（1行目）へ寄せました"
                  "（パーサの報告位置は2行目1列目です）" in err,
              err.strip()[:300])
        rc, stdout, err = run(
            ["--no-config", "--format", "json", floordiv,
             "--check"])
        doc = json.loads(stdout) if stdout.strip() else {}
        diag = (doc.get("diagnostics") or [{}])[0]
        check("JSON line/column at //, reported_* preserved",
              rc == 1 and diag.get("code") == "TH001"
              and diag.get("line") == 1
              and diag.get("column") == 23
              and diag.get("reported_line") == 2
              and diag.get("reported_column") == 1
              and "床除算" in (diag.get("context_hint") or "")
              and "報告位置は2行目1列目" in
                  (diag.get("cli_note") or ""),
              str(diag)[:300])

        compound = src(
            "compound.tsharp",
            "prep { var x: int = 7; x //= 2; }\n" + H)
        rc, stdout, err = run(["--no-config", compound, "--check"])
        check("x //= 2 header points at // (1:26)",
              rc == 1 and ":1:26: error: TH001" in err
              and "報告位置は2行目1列目" in err,
              err.strip()[:240])

        blank = src("blank.tsharp",
                    "prep { var x: int = 7 // 2; }\n\n\n"
                    "// note\n" + H)
        rc, stdout, err = run(["--no-config", blank, "--check"])
        check("blank/comment lines between: still the // line",
              rc == 1 and ":1:23: error: TH001" in err
              and "報告位置は5行目1列目" in err,
              err.strip()[:240])

        paren = src("paren.tsharp",
                    "prep { var x: int = (7) // 2; }\n" + H)
        rc, stdout, err = run(["--no-config", paren, "--check"])
        check("(7) // 2 also relocated, note explains //",
              rc == 1 and ":1:25: error: TH001" in err
              and "床除算・複合代入ではない" in err,
              err.strip()[:240])

        negative = src("negative.tsharp",
                       "prep { var x: int = 7 // -2; }\n" + H)
        rc, stdout, err = run(["--no-config", negative, "--check"])
        check("7 // -2 relocated",
              rc == 1 and ":1:23: error: TH001" in err,
              err.strip()[:200])

        if DEJAVU.is_file():
            rc, stdout, err = run(
                ["--no-config", floordiv, "--input-font",
                 str(DEJAVU), "--check"])
            check("Modify route header also at // (1:23)",
                  rc == 1 and ":1:23: error: TH001" in err
                  and "報告位置は2行目1列目" in err,
                  err.strip()[:240])
            rc, stdout, err = run(
                ["--no-config", "--format", "json", floordiv,
                 "--input-font", str(DEJAVU), "--check"])
            doc = json.loads(stdout) if stdout.strip() else {}
            diag = (doc.get("diagnostics") or [{}])[0]
            check("Modify JSON line/reported_* match standalone",
                  rc == 1 and diag.get("line") == 1
                  and diag.get("column") == 23
                  and diag.get("reported_line") == 2
                  and diag.get("reported_column") == 1,
                  str(diag)[:280])

        # --- conservative non-matches keep reported position ---
        legit = src("legit.tsharp",
                    "prep { var x: int = 7; // 2 counters\n"
                    "@@@\n" + H)
        rc, stdout, err = run(["--no-config", legit, "--check"])
        check("semicolon trailing comment not relocated",
              rc == 1 and ":2:1: error: TH001" in err
              and "寄せました" not in err,
              err.strip()[:240])

        in_string = src(
            "string.tsharp",
            'glyph("H//2") { VerticalPair.Leftmost.'
            "AlignToGrid(); Baseline.AlignToGrid(); }\n@@@\n")
        rc, stdout, err = run(
            ["--no-config", "--format", "json", in_string,
             "--check"])
        doc = json.loads(stdout) if stdout.strip() else {}
        diag = (doc.get("diagnostics") or [{}])[0]
        check("// inside a string not relocated, no cli_note",
              rc == 1 and diag.get("line") == 2
              and "reported_line" not in diag
              and "cli_note" not in diag,
              str(diag)[:280])

        in_block = src(
            "block.tsharp",
            "prep { var x: int = 7; /* a // 2 */ }\n@@@\n" + H)
        rc, stdout, err = run(["--no-config", in_block, "--check"])
        check("// inside a block comment not relocated",
              rc == 1 and ":2:1: error: TH001" in err
              and "寄せました" not in err,
              err.strip()[:240])

        intervening = src(
            "intervening.tsharp",
            "prep { var x: int = 7 // 2 counters\n"
            " + 1; }\n@@@\n" + H)
        rc, stdout, err = run(
            ["--no-config", intervening, "--check"])
        check("intervening continuation code not relocated",
              rc == 1 and ":3:1: error: TH001" in err
              and "寄せました" not in err,
              err.strip()[:240])

        midline = src(
            "midline.tsharp",
            "prep { var x: int = 7 // 2 counters\n"
            " + 1; var y: int = ; }\n" + H)
        rc, stdout, err = run(["--no-config", midline, "--check"])
        check("mid-line error after continuation not relocated",
              rc == 1 and ":2:20: error: TH001" in err
              and "寄せました" not in err,
              err.strip()[:240])

        ident_rhs = src("ident.tsharp",
                        "prep { var y: int = 2; "
                        "var x: int = 7 // y; }\n" + H)
        rc, stdout, err = run(
            ["--no-config", ident_rhs, "--check"])
        # compiler138 superseded the two conservative pins
        # below: an identifier tail that is exactly the
        # swallowed `y; }` and the EOF tail `2; }` are now
        # uniquely identifiable and relocate to the //.
        check("identifier RHS tail relocated (compiler138)",
              rc == 1 and ":1:39: error: TH001" in err
              and "報告位置は2行目1列目" in err,
              err.strip()[:240])

        eof = src("eof.tsharp", "prep { var x: int = 7 // 2; }")
        rc, stdout, err = run(["--no-config", eof, "--check"])
        check("EOF tail relocated to // (compiler138)",
              rc == 1 and ":1:23: error: TH001" in err
              and "報告位置は1行目21列目" in err,
              err.strip()[:240])

        # --- decisions not made: current behaviour re-pinned ---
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
        check("split compose still accepted (TH050 core wait)",
              rc == 0 and err == "" and out.exists()
              and hashlib.sha256(
                  out.read_bytes()).hexdigest().startswith(
                      "f42ba1e79a56674b"),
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
        check("TH068 note remains candidate, not assertion",
              rc == 1 and "TH068" in err
              and "競合し得る候補" in err
              and "断定ではありません" in err,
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

        # --- normal-input bytes pinned ---
        hello = str(ROOT / "examples" / "hello.tsharp")
        out = tmp / "hello.ttf"
        rc, stdout, err = run(
            ["--no-config", "--format", "json", hello,
             "-o", str(out)])
        doc = json.loads(stdout) if stdout.strip() else {}
        check("hello bytes pinned, no reported_* fields",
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
        if DEJAVU.is_file():
            out = tmp / "hint-h.ttf"
            rc, stdout, err = run(
                ["--no-config",
                 str(ROOT / "examples" / "hint-H.tsharp"),
                 "--input-font", str(DEJAVU), "-o", str(out)])
            check("hint-H Modify bytes pinned",
                  rc == 0 and err == "" and out.exists()
                  and hashlib.sha256(
                      out.read_bytes()).hexdigest().startswith(
                          "a44655de8212ebc8"),
                  (stdout + err).strip()[:200])

    passed = sum(1 for _name, ok in RESULTS if ok)
    print(f"{passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
