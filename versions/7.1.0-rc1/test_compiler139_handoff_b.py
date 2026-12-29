#!/usr/bin/env python3
"""compiler139 system B: handoff processing (beta2 maintenance).

The compiler138 handoffs this processes (no version,
specification, diagnostic-code, semantics, exit-code, or
generated-byte change anywhere):

- Floor-division ``//`` relocation is extended only where
  the whole comment tail is uniquely identifiable as the
  swallowed code tail: an expression right-hand side
  (``7 // y + 1; }``, call/index/member/parenthesised
  forms, following-line and EOF reports) and a
  semicolon-less tail ending in a closer when the
  expression is compound, numeric, or a compound
  assignment (``7 // y + 1 }``, EOF ``7 // 2 }``,
  ``x //= 2 }``).  A bare identifier without semicolon
  (``7 // y }`` / ``7 // TODO }``) and a bare EOF tail
  with no closer (``7 // 2``) stay unrelocated and
  hint-free: they are indistinguishable from prose, so
  relocating them needs a mis-relocation tolerance
  decision that is not made here.  The extension lives in
  truesharp.py's display layer this round because
  diag_catalog.py is being edited by system A; it reuses
  diag_catalog's guards and hint text (see
  _floor_div_extended_position), and the proper home for
  the wider tail grammar is diag_catalog itself.
  compiler138's two pins for the expression and
  EOF-semicolon-less shapes are superseded by this
  extension (integration updates them; this system was
  restricted to truesharp.py and this file).
- Empty-value CLI options (``--output=`` and friends)
  silently falling back to defaults is an acceptance-range
  change, so it is not decided here; the current behaviour
  of every value option is pinned as decision material,
  including the inconsistencies (empty outline options
  clear a config value, empty output/input-font let the
  config fill in, empty config-file strings are already
  rejected, choice options already reject empty).
- Multiple compose statements (TH050), TH068 exact
  counterpart naming, TH002 reclassification, height
  selectors, string/character literals, and tokens px
  values remain core / specification decisions, not made
  here; current behaviour is re-pinned only.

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

        def diag_json(path):
            rc, stdout, err = run(
                ["--no-config", "--format", "json", path,
                 "--check"])
            doc = json.loads(stdout) if stdout.strip() else {}
            return rc, (doc.get("diagnostics") or [{}])[0], err

        # --- expression RHS: whole tail is code (following) ---
        expr = src("expr.tsharp",
                   "prep { var y: int = 2; "
                   "var x: int = 7 // y + 1; }\n" + H)
        rc, stdout, err = run(["--no-config", expr, "--check"])
        lines = err.splitlines()
        check("7 // y + 1; } relocated to // (1:39) with hint",
              rc == 1
              and lines[0].endswith(
                  ":1:39: error: TH001 SyntaxError [lexical]")
              and lines[2] == " " * 40 + "^"
              and HINT in err
              and "報告位置は2行目1列目" in err,
              err.strip()[:300])
        rc, diag, err = diag_json(expr)
        check("expr JSON line/column at //, reported_* + hint",
              rc == 1 and diag.get("code") == "TH001"
              and diag.get("line") == 1
              and diag.get("column") == 39
              and diag.get("reported_line") == 2
              and diag.get("reported_column") == 1
              and "床除算" in (diag.get("context_hint") or "")
              and "寄せました" in (diag.get("cli_note") or ""),
              str(diag)[:300])
        for name, text, pos in [
                ("7 // f(y); } relocated",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // f(y); }\n" + H, ":1:39:"),
                ("7 // a[0]; } relocated",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // a[0]; }\n" + H, ":1:39:"),
                ("7 // y.z; } relocated",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // y.z; }\n" + H, ":1:39:"),
                ("7 // (y + 1); } relocated",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // (y + 1); }\n" + H, ":1:39:"),
                ("7 // -y + 1; } relocated",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // -y + 1; }\n" + H, ":1:39:"),
                ("7 // y + 1 } (no semicolon) relocated",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // y + 1 }\n" + H, ":1:39:"),
                ("7 // f(y) } (no semicolon) relocated",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // f(y) }\n" + H, ":1:39:")]:
            path = src(f"expr-{len(RESULTS)}.tsharp", text)
            rc, stdout, err = run(["--no-config", path, "--check"])
            check(name,
                  rc == 1 and pos + " error: TH001" in err
                  and HINT in err and "寄せました" in err,
                  err.strip()[:240])

        # --- EOF: expression tail and semicolon-less closer ---
        for name, text, pos in [
                ("EOF 7 // y + 1; } relocated",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // y + 1; }", ":1:39:"),
                ("EOF 7 // y + 1 } relocated",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // y + 1 }", ":1:39:"),
                ("EOF 7 // 2 } relocated",
                 "prep { var x: int = 7 // 2 }", ":1:23:"),
                ("EOF 7 // 2 + 1 } relocated",
                 "prep { var x: int = 7 // 2 + 1 }", ":1:23:"),
                ("EOF x //= 2 } relocated",
                 "prep { var x: int = 7; x //= 2 }", ":1:26:"),
                ("EOF (7) // 2 } relocated",
                 "prep { var x: int = (7) // 2 }", ":1:25:"),
                ("EOF 7 // 2 } with trailing comment lines",
                 "prep { var x: int = 7 // 2 }\n// end\n",
                 ":1:23:")]:
            path = src(f"eof-{len(RESULTS)}.tsharp", text)
            rc, stdout, err = run(["--no-config", path, "--check"])
            check(name,
                  rc == 1 and pos + " error: TH001" in err
                  and HINT in err and "寄せました" in err,
                  err.strip()[:240])
        rc, diag, err = diag_json(src(
            "eof-json.tsharp", "prep { var x: int = 7 // 2 }"))
        check("EOF nosemi JSON at //, reported_* + hint kept",
              rc == 1 and diag.get("code") == "TH001"
              and diag.get("line") == 1
              and diag.get("column") == 23
              and diag.get("reported_line") == 1
              and diag.get("reported_column") == 21
              and "床除算" in (diag.get("context_hint") or ""),
              str(diag)[:300])

        # --- prose tails relocate regardless of tail shape
        # (compiler178 F2); juxtaposition guard stays ---
        for name, text, pos in [
                ("7 // y } (bare ident, no semi) relocated (compiler178)",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // y }\n" + H, ":1:39:"),
                ("7 // TODO } (prose word) relocated (compiler178)",
                 "prep { var x: int = 7 // TODO }\n" + H,
                 ":1:23:"),
                ("7 // y + 1 counters; } relocated (compiler178)",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // y + 1 counters; }\n" + H,
                 ":1:39:"),
                ("7 // y + ; } (trailing op) relocated (compiler178)",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // y + ; }\n" + H, ":1:39:"),
                ("7 // y ++; } relocated (compiler178)",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // y ++; }\n" + H, ":1:39:"),
                ("7 // y + 1;; } relocated (compiler178)",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // y + 1;; }\n" + H, ":1:39:"),
                ("EOF 7 // y } relocated (compiler178)",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // y }", ":1:39:"),
                ("EOF 7 // TODO } relocated (compiler178)",
                 "prep { var x: int = 7 // TODO }", ":1:23:"),
                ("EOF 7 // 2 (no closer) relocated (compiler178)",
                 "prep { var x: int = 7 // 2", ":1:23:"),
                ("EOF 7 // y (no closer) relocated (compiler178)",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // y", ":1:39:"),
                ("EOF 7 // 2 counters } relocated (compiler178)",
                 "prep { var x: int = 7 // 2 counters }",
                 ":1:23:"),
                ("EOF juxtaposition 7 8 // 2 } not relocated",
                 "prep { var x: int = 7 8 // 2 }", ":1:23:")]:
            path = src(f"prose-{len(RESULTS)}.tsharp", text)
            rc, stdout, err = run(["--no-config", path, "--check"])
            relocated = "juxtaposition" not in name
            check(name,
                  rc == 1 and pos + " error: TH001" in err
                  and (HINT in err) == relocated
                  and ("寄せました" in err) == relocated,
                  err.strip()[:240])

        # --- guards still hold for the extended shapes ---
        for name, text, pos in [
                ("string // y + 1; } draws no hint",
                 'glyph("H// y + 1; }") { VerticalPair.'
                 "Leftmost.AlignToGrid(); Baseline."
                 "AlignToGrid(); }\n@@@\n", ":2:1:"),
                ("block comment // y + 1; } draws no hint",
                 "prep { var x: int = 7; /* a // y + 1; } */ }\n"
                 "@@@\n" + H, ":2:1:"),
                ("semicolon trailing // y + 1; } no hint",
                 "prep { var y: int = 2; var x: int = 7; "
                 "// y + 1; }\n@@@\n" + H, ":2:1:")]:
            path = src(f"guard-{len(RESULTS)}.tsharp", text)
            rc, stdout, err = run(["--no-config", path, "--check"])
            check(name,
                  rc == 1 and pos + " error: TH001" in err
                  and HINT not in err
                  and "寄せました" not in err,
                  err.strip()[:240])

        if DEJAVU.is_file():
            rc, stdout, err = run(
                ["--no-config", expr, "--input-font",
                 str(DEJAVU), "--check"])
            check("Modify route expr tail also at // (1:39)",
                  rc == 1 and ":1:39: error: TH001" in err
                  and HINT in err
                  and "報告位置は2行目1列目" in err,
                  err.strip()[:240])

        # --- empty-value CLI options: current behaviour pinned ---
        # Decision material only; acceptance range unchanged.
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
        check("--output= falls back to default hello.ttf",
              rc == 0 and err == ""
              and doc.get("output") == "hello.ttf"
              and doc.get("diagnostics") == []
              and "warnings" not in doc
              and (d / "hello.ttf").exists(),
              stdout.strip()[:240])
        d = cli_dir("empty-output-short")
        rc, stdout, err = run(
            ["--no-config", "hello.tsharp", "-o", ""], cwd=d)
        check("-o '' falls back to default hello.ttf",
              rc == 0 and (d / "hello.ttf").exists(),
              (stdout + err).strip()[:200])
        d = cli_dir("empty-output-stdin")
        rc, stdout, err = run(
            ["--no-config", "-", "--output="], cwd=d,
            stdin=hello_text)
        check("stdin --output= still requires -o (rc 2)",
              rc == 2
              and "-o/--output is required" in err,
              err.strip()[:200])
        d = cli_dir("empty-config", 'output = "cfgout.ttf"\n')
        rc, stdout, err = run(
            ["hello.tsharp", "--config="], cwd=d)
        check("--config= discovers truesharp.toml as usual",
              rc == 0 and (d / "cfgout.ttf").exists()
              and not (d / "hello.ttf").exists(),
              (stdout + err).strip()[:200])
        d = cli_dir("empty-config-noconfig")
        rc, stdout, err = run(
            ["hello.tsharp", "--check", "--config=",
             "--no-config"], cwd=d)
        check("--config= + --no-config is not a combination "
              "error", rc == 0, (stdout + err).strip()[:200])
        d = cli_dir("empty-input")
        rc, stdout, err = run(
            ["--no-config", "hello.tsharp", "--check",
             "--input-font="], cwd=d)
        check("--input-font= runs standalone (rc 0)",
              rc == 0 and "standalone" in stdout,
              (stdout + err).strip()[:200])
        rc, stdout, err = run(
            ["--no-config", "hello.tsharp", "--check",
             "--profile=modify", "--input-font="], cwd=d)
        check("--profile=modify --input-font= requires font",
              rc == 2 and "requires --input-font" in err,
              err.strip()[:200])
        for opt in ("--outline-json=", "--outline-font="):
            rc, stdout, err = run(
                ["--no-config", "hello.tsharp", "--check", opt],
                cwd=d)
            check(f"{opt} ignored, placeholder outline (rc 0)",
                  rc == 0, (stdout + err).strip()[:200])
        rc, stdout, err = run(
            ["--no-config", "hello.tsharp", "--check",
             "--outline-json=", "--outline-font=x.ttf"], cwd=d)
        check("--outline-json= + --outline-font=x: not-found, "
              "no combination error",
              rc == 2 and "outline input not found" in err
              and "cannot be combined" not in err,
              err.strip()[:200])
        for opt in ("--profile=", "--mode=", "--format=",
                    "--stab-host-time=", "--selector-band="):
            rc, stdout, err = run(
                ["--no-config", "hello.tsharp", "--check", opt],
                cwd=d)
            check(f"{opt} already rejected (rc 2)",
                  rc == 2 and "truesharp: error:" in err,
                  err.strip()[:200])
        d = cli_dir("empty-output-cfg",
                    'output = "cfgout.ttf"\n')
        rc, stdout, err = run(
            ["hello.tsharp", "--output="], cwd=d)
        check("config output fills in under --output=",
              rc == 0 and (d / "cfgout.ttf").exists()
              and not (d / "hello.ttf").exists(),
              (stdout + err).strip()[:200])
        d = cli_dir("empty-outline-cfg",
                    'outline_json = "nope.json"\n')
        rc, stdout, err = run(
            ["hello.tsharp", "--check", "--outline-json="],
            cwd=d)
        check("--outline-json= clears config outline_json",
              rc == 0, (stdout + err).strip()[:200])
        d = cli_dir("empty-input-cfg",
                    '[modify]\ninput = "nope.ttf"\n')
        rc, stdout, err = run(
            ["hello.tsharp", "--check", "--input-font="], cwd=d)
        check("config modify.input fills in under "
              "--input-font=",
              rc == 2 and "input font not found" in err,
              err.strip()[:200])
        d = cli_dir("empty-cfg-value", 'output = ""\n')
        rc, stdout, err = run(["hello.tsharp", "--check"], cwd=d)
        check('config output = "" already rejected (rc 2)',
              rc == 2 and "must be a non-empty string" in err,
              err.strip()[:240])
        d = cli_dir("empty-source")
        rc, stdout, err = run(
            ["--no-config", "", "--check"], cwd=d)
        check("empty source '' is rc 2 cannot-read",
              rc == 2 and "cannot read source" in err,
              err.strip()[:200])
        d = cli_dir("space-output")
        rc, stdout, err = run(
            ["--no-config", "hello.tsharp", "--output= "], cwd=d)
        check("--output=' ' writes a file named space",
              rc == 0 and (d / " ").exists(),
              (stdout + err).strip()[:200])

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
