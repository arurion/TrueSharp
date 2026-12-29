#!/usr/bin/env python3
"""compiler141 system B: handoff processing (beta2 maintenance).

Edit scope for this system is this file and
reports/compiler141-b.md only; no code (diag_catalog.py
included), docs, or examples are touched, so no display
improvement is implemented here.  Every handoff item needs
an acceptance-range change, a core fix, or a specification
decision, so none is decided: this suite pins current
behaviour with fresh discriminating variants that sharpen
the decision material beyond compiler139/140's pins:

- ``//`` bare tails: declared vs undeclared identifier are
  treated identically (the display layer has no symbol
  table, so it cannot use declaration as the prose/code
  discriminator), ``-y`` bare stays unrelocated while
  ``(y)`` and ``x //= y }`` relocate, and ``x //= y`` at
  bare EOF does not -- the residual is exactly the shapes
  with no closer/semicolon/operator structure.
- Empty-value CLI options: last occurrence wins, so a
  trailing empty value discards an earlier real one
  (``-o real.ttf --output=`` writes the default;
  ``--outline-json=nope.json --outline-json=`` clears),
  ``--outline-font=`` also clears a config value, and a
  whitespace value is NOT empty (it is a literal path and
  fails not-found) -- any "empty means unset/clear/error"
  decision must also say what whitespace and repetition do.
- Multiple compose statements: the single-statement
  multi-component form is byte-identical to the split form
  (a migration path exists if TH050 is enforced), split-3
  is accepted, and errors inside split compose surface as
  TH028/TH032, never TH050 -- enforcing TH050 is a
  name-resolution-phase core change with phase-priority
  consequences, not a display change.
- TH068: the JSON ``constraint_conflict`` object carries
  glyph/statement_line/candidate_count/candidates only --
  no vertex, axis, kind, or counterpart field exists for
  the display layer to name exactly.
- TH002: ``Baseline.ShiftX`` with a Y anchor and
  ``Baseline.ShiftY`` alone both compile, so ShiftX is a
  valid operation and only the missing Y anchor is
  diagnosed; reclassifying the lone form would split one
  operation across two codes by context.
- Height selectors: XHeight/Ascender/Descender are TH004
  with selector-specific guidance, lowercase ``xHeight``
  is TH010 (name resolution, not geometry), and
  Baseline/CapHeight compile -- adding a selector is a
  geometry/specification addition, not a rename.
- String/character literals: strings are accepted only
  as names (glyph/metrics), ``"hi"``/``""`` in prep are
  TH001, ``'+'`` is TH001 with code 43, and ``'\\n'``
  gets a different hint with no code -- a literal
  feature would need type/escape semantics decided.
- tokens px: px, px expressions, and bare int are all
  TH104 in tokens, funits expressions compile, and the
  same px value in prep compiles -- tokens is a CVT
  (funits) registry, so px there is a unit-system
  decision, not a parser gap.

Normal-input bytes are pinned to the known SHA-256.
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
RESULTS = []
H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
     'Baseline.AlignToGrid(); }\nglyph("space") {}\n')
H_ONLY = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
          'Baseline.AlignToGrid(); }\n')
HINT = "`//` は行コメントで、床除算・複合代入ではありません"


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, cwd=ROOT, stdin=None):
    r = subprocess.run(CLI + args, capture_output=True, text=True,
                       cwd=cwd, input=stdin, timeout=60)
    return r.returncode, r.stdout, r.stderr


def main():
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        def check_src(name, text, extra=()):
            path = src(f"s{len(RESULTS)}.tsharp", text)
            return run(["--no-config", path, "--check", *extra])

        # --- // bare tails: what discriminates, what does not ---
        for name, text, pos, relocated in [
                ("declared bare ident relocated (compiler178)",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // y }\n" + H, ":1:39:", True),
                ("undeclared bare ident relocated (compiler178)",
                 "prep { var x: int = 7 // y }\n" + H,
                 ":1:23:", True),
                ("bare -y relocated (compiler178)",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // -y }\n" + H, ":1:39:", True),
                ("bare (y) relocated (closer structure)",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // (y) }\n" + H, ":1:39:", True),
                ("x //= y } relocated",
                 "prep { var y: int = 2; var x: int = 7; "
                 "x //= y }\n" + H, ":1:42:", True),
                ("EOF x //= y bare relocated (compiler178)",
                 "prep { var y: int = 2; var x: int = 7; "
                 "x //= y", ":1:42:", True),
                ("EOF bare ident relocated (compiler178)",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // y", ":1:39:", True),
                ("EOF bare number relocated (compiler178)",
                 "prep { var x: int = 7 // 2", ":1:23:", True),
                ("EOF number+brace relocated",
                 "prep { var x: int = 7 // 2 }", ":1:23:", True),
                ("prose after semicolon unrelocated",
                 "prep { var y: int = 2; var x: int = 7; "
                 "// y }\n" + H, ":2:1:", False)]:
            rc, stdout, err = check_src(name, text)
            check(name,
                  rc == 1 and pos + " error: TH001" in err
                  and (HINT in err) == relocated
                  and ("寄せました" in err) == relocated,
                  err.strip()[:200])

        path = src("bare-json.tsharp",
                   "prep { var y: int = 2; "
                   "var x: int = 7 // y }\n" + H)
        rc, stdout, err = run(["--no-config", "--format", "json",
                               path, "--check"])
        doc = json.loads(stdout) if stdout.strip() else {}
        diag = (doc.get("diagnostics") or [{}])[0]
        check("bare ident JSON: relocated, reported_*/hint/note kept",
              rc == 1 and diag.get("code") == "TH001"
              and diag.get("line") == 1
              and diag.get("column") == 39
              and diag.get("reported_line") == 2
              and diag.get("reported_column") == 1
              and "床除算" in (diag.get("context_hint") or "")
              and "寄せました" in (diag.get("cli_note") or ""),
              str(diag)[:240])

        # --- empty-value CLI: repetition and whitespace ---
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

        d = cli_dir("out-empty-then-real")
        rc, stdout, err = run(
            ["--no-config", "hello.tsharp", "--output=",
             "-o", "real.ttf"], cwd=d)
        check("--output= then -o real: real wins",
              rc == 0 and (d / "real.ttf").exists()
              and not (d / "hello.ttf").exists(),
              (stdout + err).strip()[:160])
        d = cli_dir("out-real-then-empty")
        rc, stdout, err = run(
            ["--no-config", "hello.tsharp", "-o", "real.ttf",
             "--output="], cwd=d)
        check("-o real then --output=: empty discards real",
              rc == 0 and (d / "hello.ttf").exists()
              and not (d / "real.ttf").exists(),
              (stdout + err).strip()[:160])
        d = cli_dir("outline-real-then-empty")
        rc, stdout, err = run(
            ["--no-config", "hello.tsharp", "--check",
             "--outline-json=nope.json", "--outline-json="],
            cwd=d)
        check("--outline-json=nope then =: cleared, rc 0",
              rc == 0, (stdout + err).strip()[:160])
        rc, stdout, err = run(
            ["--no-config", "hello.tsharp", "--check",
             "--outline-json=", "--outline-json=nope.json"],
            cwd=d)
        check("--outline-json= then =nope: not-found rc 2",
              rc == 2 and "outline input not found" in err,
              err.strip()[:160])
        d = cli_dir("outline-font-cfg",
                    'outline_font = "nope.ttf"\n')
        rc, stdout, err = run(
            ["hello.tsharp", "--check", "--outline-font="],
            cwd=d)
        check("--outline-font= clears config value",
              rc == 0, (stdout + err).strip()[:160])
        for name, args, frag in [
                ("--outline-json=' ' is literal path, rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--outline-json= "],
                 "outline input not found"),
                ("--input-font=' ' is literal path, rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--input-font= "],
                 "input font not found"),
                ("--config=' ' is literal path, rc 2",
                 ["hello.tsharp", "--check", "--config= "],
                 "config file not found"),
                ("--format=' ' rejected, rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--format= "],
                 "truesharp: error:"),
                ("--selector-band= rejected, rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--selector-band="],
                 "truesharp: error:")]:
            rc, stdout, err = run(args, cwd=d)
            check(name, rc == 2 and frag in err,
                  err.strip()[:160])

        # --- multiple compose: migration path + phase material ---
        compose_head = (
            'glyph("A") { Contour[0].Extremes.Left.'
            "AlignToGrid(); Contour[0].Extremes.Bottom."
            "AlignToGrid(); Contour[1].Extremes.Left."
            "AlignToGrid(); Contour[1].Extremes.Bottom."
            "AlignToGrid(); }\n"
            'glyph("acute") { Contour[0].Extremes.Left.'
            "AlignToGrid(); Contour[0].Extremes.Bottom."
            "AlignToGrid(); }\n")
        outline = str(ROOT / "examples" / "outline-compose.json")
        hashes = {}
        for name, body in [
                ("single", 'glyph("Aacute") { compose("A", '
                 '"acute" @(400.funits, 1550.funits)); }\n'),
                ("split", 'glyph("Aacute") { compose("A"); '
                 'compose("acute" @(400.funits, '
                 "1550.funits)); }\n")]:
            path = src(f"compose-{name}.tsharp",
                       compose_head + body
                       + 'glyph("space") {}\n')
            out = tmp / f"compose-{name}.ttf"
            rc, stdout, err = run(
                ["--no-config", path, "--outline-json", outline,
                 "-o", str(out)])
            hashes[name] = (hashlib.sha256(
                out.read_bytes()).hexdigest()
                if out.exists() else "")
            if name == "split":
                check("compose split form TH050 (compiler178)",
                      rc == 1 and "TH050" in err,
                      (stdout + err).strip()[:160])
            else:
                check(f"compose {name} form accepted",
                      rc == 0 and err == "" and out.exists(),
                      (stdout + err).strip()[:160])
        check("single compose bytes pinned, split TH050",
              hashes["single"].startswith("f42ba1e79a56674b")
              and hashes["split"] == "",
              str(hashes))
        for name, body, want_rc, frag in [
                ("split-3 compose TH050 (compiler178)",
                 'glyph("Aacute") { compose("A"); '
                 'compose("acute"); compose("A"); }\n'
                 'glyph("space") {}\n', 1, "TH050"),
                ("split unknown component is TH028 not TH050",
                 'glyph("Aacute") { compose("A"); '
                 'compose("nope"); }\n'
                 'glyph("space") {}\n', 1, "TH028"),
                ("split + selector is TH050 before TH032",
                 'glyph("Aacute") { compose("A"); '
                 'compose("acute"); '
                 "Baseline.AlignToGrid(); }\n"
                 'glyph("space") {}\n', 1, "TH050"),
                ("two glyphs each one compose accepted",
                 'glyph("Aacute") { compose("A", "acute"); }\n'
                 'glyph("A2") { compose("A"); }\n'
                 'glyph("space") {}\n', 0, "ok:")]:
            path = src(f"c{len(RESULTS)}.tsharp",
                       compose_head + body)
            rc, stdout, err = run(
                ["--no-config", path, "--check",
                 "--outline-json", outline])
            check(name,
                  rc == want_rc and frag in (stdout + err)
                  and (frag == "TH050" or "TH050" not in err),
                  (stdout + err).strip()[:200])

        # --- TH068: JSON detail has no exact-counterpart field ---
        path = src("th068.tsharp",
                   "tokens { val w = 80.funits; }\n"
                   'glyph("A") {\n'
                   "  VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.w);\n"
                   "  VerticalPair.Leftmost.Inner."
                   "AlignToGrid();\n}\n")
        rc, stdout, err = run(["--no-config", "--format", "json",
                               path, "--check"])
        doc = json.loads(stdout) if stdout.strip() else {}
        diag = (doc.get("diagnostics") or [{}])[0]
        cc = diag.get("constraint_conflict") or {}
        check("TH068 JSON: exact counterpart data (compiler178)",
              rc == 1 and diag.get("code") == "TH068"
              and set(cc) == {"glyph", "statement_line", "exact",
                              "candidate_count", "candidates",
                              "conflicts"}
              and cc.get("exact") is True
              and cc.get("candidate_count") == 1
              and cc["candidates"][0].get("line") == 3
              and cc.get("conflicts") == [
                  {"vertex": 1, "axis": "X", "kind": "static",
                   "candidate_line": 3}]
              and "競合する相手は 3行目"
                  in (diag.get("cli_note") or ""),
              str(diag)[:300])

        # --- TH002: ShiftX valid, only missing anchor diagnosed ---
        for name, text, want_rc, frag in [
                ("Baseline.ShiftX alone stays TH002 + note",
                 'glyph("A") { VerticalPair.Leftmost.'
                 "AlignToGrid(); Baseline.ShiftX(0.5.px); }\n",
                 1, "TH002"),
                ("CapHeight.ShiftX alone stays TH002",
                 'glyph("A") { VerticalPair.Leftmost.'
                 "AlignToGrid(); CapHeight.ShiftX(0.5.px); }\n",
                 1, "TH002"),
                ("ShiftX with Y anchor compiles",
                 'glyph("A") { VerticalPair.Leftmost.'
                 "AlignToGrid(); Baseline.AlignToGrid(); "
                 "Baseline.ShiftX(0.5.px); }\n", 0, "ok:"),
                ("Baseline.ShiftY alone compiles",
                 'glyph("A") { VerticalPair.Leftmost.'
                 "AlignToGrid(); Baseline.ShiftY(0.5.px); }\n",
                 0, "ok:")]:
            rc, stdout, err = check_src(name, text)
            check(name, rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:200])

        # --- height selectors ---
        for sel, code in [("XHeight", "TH004"),
                          ("Ascender", "TH004"),
                          ("Descender", "TH004"),
                          ("xHeight", "TH010")]:
            rc, stdout, err = check_src(
                sel,
                'glyph("x") { VerticalPair.Leftmost.'
                f"AlignToGrid(); {sel}.AlignToGrid(); }}\n")
            check(f"{sel} selector stays {code}",
                  rc == 1 and code in err
                  and "セレクタはありません" in err,
                  err.strip()[:200])
        for sel in ("Baseline", "CapHeight"):
            rc, stdout, err = check_src(
                sel,
                'glyph("x") { VerticalPair.Leftmost.'
                f"AlignToGrid(); {sel}.AlignToGrid(); }}\n")
            check(f"{sel} selector compiles",
                  rc == 0, (stdout + err).strip()[:160])

        # --- string / character literals ---
        rc, stdout, err = check_src("glyph name string", H_ONLY)
        check("string as glyph name compiles",
              rc == 0, (stdout + err).strip()[:160])
        for name, text, frag in [
                ("prep string TH001, no string type",
                 'prep { var s: int = "hi"; }\n' + H_ONLY,
                 "文字列型はありません"),
                ("prep empty string TH001, same hint",
                 'prep { var s: int = ""; }\n' + H_ONLY,
                 "文字列型はありません"),
                ("char '+' TH001 with code 43",
                 "prep { var c: int = '+'; }\n" + H_ONLY,
                 "43"),
                ("char escape TH001, quote hint, no code",
                 r"prep { var c: int = '\n'; }" + "\n" + H_ONLY,
                 "二重引用符")]:
            rc, stdout, err = check_src(name, text)
            check(name, rc == 1 and "TH001" in err
                  and frag in err, err.strip()[:200])

        # --- tokens px: unit-system boundary ---
        for name, text, want_rc, frag in [
                ("tokens px TH104",
                 "tokens { val w = 0.5.px; }\n" + H_ONLY,
                 1, "TH104"),
                ("tokens px expression TH104",
                 "tokens { val w = 1.px + 1.px; }\n" + H_ONLY,
                 1, "TH104"),
                ("tokens bare int TH104",
                 "tokens { val w = 80; }\n" + H_ONLY,
                 1, "TH104"),
                ("tokens funits expression compiles",
                 "tokens { val w = 40.funits + 40.funits; }\n"
                 + H_ONLY, 0, "ok:"),
                ("same px value in prep compiles",
                 "prep { val w = 0.5.px; }\n" + H_ONLY,
                 0, "ok:")]:
            rc, stdout, err = check_src(name, text)
            check(name, rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:200])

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

    passed = sum(1 for _name, ok in RESULTS if ok)
    print(f"{passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
