#!/usr/bin/env python3
"""compiler138 system B: handoff processing (beta2 maintenance).

The compiler137 handoffs this processes (no diagnostic code,
semantics, exit-code, or generated-byte change anywhere):

- The `//` floor-division contextual hint in diag_catalog.py
  used to search every preceding line's raw text, so a `//2`
  inside a string or block comment, or an unrelated error
  after a continuation line, also drew the hint.  The hint
  now shares the display layer's conservative shape test
  (diag_catalog.floor_div_comment_position), so hint and
  position relocation fire under exactly the same conditions.
- Identifier right-hand side (`7 // y; }`) and the EOF
  report are extended only where the shape is uniquely
  identifiable: the whole comment text must be the swallowed
  code tail (`y;` / `2;` plus closing brackets), and for EOF
  the reported column must sit on the single last code token
  before the `//` with no code after that line.  Prose
  comments (`// y is the divisor`, `// TODO`, `// 2
  counters`) and a bare identifier without semicolon stay
  unrelocated and hint-free.  (compiler139 extended this:
  a compound identifier expression (`// y + 1; }`) and a
  semicolon-less numeric tail ending in a closer at EOF
  (`// 2 }`) now relocate; the two pins below follow the
  new behaviour.  A bare identifier without semicolon and
  a bare EOF tail with no closer still do not.)
- Multiple compose statements (TH050), TH068 exact
  counterpart naming, TH002 reclassification, height
  selectors, string/character literals, and tokens px values
  remain core / specification decisions, not made here;
  current behaviour is re-pinned only.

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

        def diag_json(path):
            rc, stdout, err = run(
                ["--no-config", "--format", "json", path,
                 "--check"])
            doc = json.loads(stdout) if stdout.strip() else {}
            return rc, (doc.get("diagnostics") or [{}])[0], err

        # --- hint false positives removed (position/code same) ---
        false_positives = [
            ("string //2 draws no hint, stays 2:1",
             'glyph("H//2") { VerticalPair.Leftmost.'
             "AlignToGrid(); Baseline.AlignToGrid(); }\n@@@\n",
             ":2:1: error: TH001"),
            ("block comment //2 draws no hint, stays 2:1",
             "prep { var x: int = 7; /* a //2 */ }\n@@@\n" + H,
             ":2:1: error: TH001"),
            ("multiline block //2 draws no hint, stays 3:1",
             "prep { var x: int = 7; /* note\n"
             " a //2 still comment */ }\n@@@\n" + H,
             ":3:1: error: TH001"),
            ("continuation mid-line error draws no hint",
             "prep { var x: int = 7 // 2 counters\n"
             " + 1; var y: int = ; }\n" + H,
             ":2:20: error: TH001"),
            ("error after continuation draws no hint",
             "prep { var x: int = 7 // 2 counters\n"
             " + 1; }\n@@@\n" + H,
             ":3:1: error: TH001"),
            ("semicolon trailing comment draws no hint",
             "prep { var x: int = 7; //2 counters\n@@@\n" + H,
             ":2:1: error: TH001"),
        ]
        for i, (name, text, pos) in enumerate(false_positives):
            path = src(f"fp{i}.tsharp", text)
            rc, stdout, err = run(["--no-config", path, "--check"])
            check(name,
                  rc == 1 and pos in err and HINT not in err
                  and "寄せました" not in err,
                  err.strip()[:240])
        rc, diag, err = diag_json(src(
            "fp-json.tsharp",
            'glyph("H//2") { VerticalPair.Leftmost.'
            "AlignToGrid(); Baseline.AlignToGrid(); }\n@@@\n"))
        check("JSON: no context_hint/reported_* for string //2",
              rc == 1 and diag.get("code") == "TH001"
              and diag.get("line") == 2
              and "context_hint" not in diag
              and "reported_line" not in diag
              and "cli_note" not in diag,
              str(diag)[:280])

        # --- hint + relocation still fire for the real shape ---
        numeric = src("numeric.tsharp",
                      "prep { var x: int = 7 // 2; }\n" + H)
        rc, stdout, err = run(["--no-config", numeric, "--check"])
        check("7 // 2 hint and relocation unchanged (1:23)",
              rc == 1 and ":1:23: error: TH001" in err
              and HINT in err
              and "報告位置は2行目1列目" in err,
              err.strip()[:240])

        # --- identifier RHS: uniquely identifiable tail only ---
        ident = src("ident.tsharp",
                    "prep { var y: int = 2; "
                    "var x: int = 7 // y; }\n" + H)
        rc, stdout, err = run(["--no-config", ident, "--check"])
        lines = err.splitlines()
        check("7 // y; } relocated to // (1:39) with hint",
              rc == 1
              and lines[0].endswith(
                  ":1:39: error: TH001 SyntaxError [lexical]")
              and lines[2] == " " * 40 + "^"
              and HINT in err
              and "報告位置は2行目1列目" in err,
              err.strip()[:300])
        rc, diag, err = diag_json(ident)
        check("ident JSON line/column at //, reported_* kept",
              rc == 1 and diag.get("code") == "TH001"
              and diag.get("line") == 1
              and diag.get("column") == 39
              and diag.get("reported_line") == 2
              and diag.get("reported_column") == 1
              and "床除算" in (diag.get("context_hint") or ""),
              str(diag)[:300])
        for name, text, pos in [
                ("7 // y; (no brace) relocated",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // y;\n" + H, ":1:39:"),
                ("7 // -y; } relocated",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // -y; }\n" + H, ":1:39:"),
                ("x //= y; } still relocated",
                 "prep { var y: int = 2; var x: int = 7; "
                 "x //= y; }\n" + H, ":1:42:")]:
            path = src(f"ident-{len(RESULTS)}.tsharp", text)
            rc, stdout, err = run(["--no-config", path, "--check"])
            check(name,
                  rc == 1 and pos + " error: TH001" in err
                  and HINT in err and "寄せました" in err,
                  err.strip()[:240])
        for name, text, pos in [
                ("7 // y } (no semicolon) relocated (compiler178)",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // y }\n" + H, ":1:39:"),
                ("7 // y is the divisor (prose) relocated (compiler178)",
                 "prep { var x: int = 7 // y is the divisor\n"
                 "@@@\n" + H, ":1:23:")]:
            path = src(f"prose-{len(RESULTS)}.tsharp", text)
            rc, stdout, err = run(["--no-config", path, "--check"])
            check(name,
                  rc == 1 and pos + " error: TH001" in err
                  and HINT in err
                  and "寄せました" in err,
                  err.strip()[:240])

        # compiler139: expression RHS now relocates (was pinned
        # unrelocated above in compiler138).
        path = src("expr139.tsharp",
                   "prep { var y: int = 2; "
                   "var x: int = 7 // y + 1; }\n" + H)
        rc, stdout, err = run(["--no-config", path, "--check"])
        check("7 // y + 1; } (expression) relocated (compiler139)",
              rc == 1 and ":1:39: error: TH001" in err
              and HINT in err and "寄せました" in err,
              err.strip()[:240])

        # --- EOF report: exact swallowed tail only ---
        eof = src("eof.tsharp", "prep { var x: int = 7 // 2; }")
        rc, stdout, err = run(["--no-config", eof, "--check"])
        check("EOF 7 // 2; } relocated to // (1:23) with hint",
              rc == 1 and ":1:23: error: TH001" in err
              and HINT in err
              and "報告位置は1行目21列目" in err,
              err.strip()[:300])
        rc, diag, err = diag_json(eof)
        check("EOF JSON line/column at //, reported_* kept",
              rc == 1 and diag.get("code") == "TH001"
              and diag.get("line") == 1
              and diag.get("column") == 23
              and diag.get("reported_line") == 1
              and diag.get("reported_column") == 21
              and "床除算" in (diag.get("context_hint") or ""),
              str(diag)[:300])
        for name, text, pos in [
                ("EOF ident tail relocated",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // y; }", ":1:39:"),
                ("EOF compound tail relocated",
                 "prep { var x: int = 7; x //= 2; }", ":1:26:"),
                ("EOF (7) tail relocated",
                 "prep { var x: int = (7) // 2; }", ":1:25:"),
                ("EOF tail with trailing comment lines",
                 "prep { var x: int = 7 // 2; }\n// end\n",
                 ":1:23:"),
                ("EOF tail without semicolon relocated (compiler139)",
                 "prep { var x: int = 7 // 2 }", ":1:23:")]:
            path = src(f"eof-{len(RESULTS)}.tsharp", text)
            rc, stdout, err = run(["--no-config", path, "--check"])
            check(name,
                  rc == 1 and pos + " error: TH001" in err
                  and HINT in err and "寄せました" in err,
                  err.strip()[:240])
        for name, text, pos in [
                ("EOF prose comment relocated (compiler178)",
                 "prep { var x: int = 7 // TODO finish",
                 ":1:23:"),
                ("EOF numeric prose relocated (compiler178)",
                 "prep { var x: int = 7 // 2 counters",
                 ":1:23:"),
                ("EOF juxtaposition 7 8 // 2; } not relocated",
                 "prep { var x: int = 7 8 // 2; }", ":1:23:")]:
            path = src(f"eof-{len(RESULTS)}.tsharp", text)
            rc, stdout, err = run(["--no-config", path, "--check"])
            relocated = "juxtaposition" not in name
            check(name,
                  rc == 1 and pos + " error: TH001" in err
                  and (HINT in err) == relocated
                  and ("寄せました" in err) == relocated,
                  err.strip()[:240])

        if DEJAVU.is_file():
            rc, stdout, err = run(
                ["--no-config", ident, "--input-font",
                 str(DEJAVU), "--check"])
            check("Modify route ident tail also at // (1:39)",
                  rc == 1 and ":1:39: error: TH001" in err
                  and "報告位置は2行目1列目" in err,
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
