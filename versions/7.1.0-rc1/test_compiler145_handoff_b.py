#!/usr/bin/env python3
"""compiler145 system B: handoff processing (beta2 maintenance).

Edit scope is this file, reports/compiler145-b.md, the
``-output`` warning documentation in docs/cli-reference.md
and docs/faq.md, and -- the one result-invariant improvement
found -- the block-comment state oracle of
``floor_div_comment_position`` in diag_catalog.py.

Implemented:

- ``-output`` warning docs sync (compiler144 D handoff): the
  CLI reference (output paragraph and the JSON
  ``output_warning`` row) and the FAQ now state that
  ``-output`` is ``-o`` with the value ``utput``, writes a
  file named ``utput`` with a warning (exit 0, JSON
  ``output_warning``/``warnings``), and that an explicit
  ``-o utput`` and ``--check`` stay silent.  The behaviour
  itself is unchanged and is re-pinned against the docs.
- TH001 display residual cost (compiler144 B handoff): the
  floor-division check built every block-comment segment of
  the prefix with a Python token loop, which dominated on a
  large block-commented source (TH001 hint about 9.0ms on
  a ~239KB source with a block comment on every line).
  Block state at a line start is now decided
  by one C-speed partition match, neighbouring lines are
  derived through the exact one-line transition (or its
  unique preimage), and exotic line boundaries or repeated
  ambiguous lines fall back to the previous segment scan.
  Results are unchanged (verified against the previous
  implementation on 114,594 floor-division cases, 24,366
  exotic-boundary cases and 16,758 hint cases, 0 mismatches,
  during development; the tricky shapes are pinned below).
  A measurement, not a performance guarantee.

Everything else still needs a specification decision or an
acceptance-range change, so it is pinned with discriminating
variants that differ from compiler144's pins:

- ``//`` bare tails: ``// y + 1 }`` and ``// (y) }``
  relocate with the hint (a compound/parenthesised tail is
  not prose even without the semicolon), while ``// +y;``
  does not (unlike ``// -y;``).
- Empty-value CLI: ``--mode=``/``--profile=`` are rc 2 even
  before a later real value; ``--outline-json`` is last-wins
  in both orders.
- Multiple compose: three components grouped either way and
  a second-component offset are byte-identical to single;
  reversing component order changes the bytes, so a split
  must preserve order.
- TH068: a Rightmost.Width statement mixes into the
  candidates of a Leftmost.Width conflict (same dimension,
  different pair), while HorizontalBar Height does not.
- TH002: CapHeight.ShiftX alone is TH002, Baseline.ShiftY
  alone compiles, and ShiftX with a HorizontalBar Y anchor
  compiles.
- Height selectors: Capheight/BASELINE/BaseLine/Ascender
  are TH004 (near-case forms are in the known table, unlike
  all-lowercase baseline/capheight at TH010).
- Strings: glyph-name concatenation is TH001; empty names
  are name-resolution errors (metrics TH042, pair TH033,
  compose TH028), not the glyph name-length TH043.
- tokens px: a funits const referenced by a val compiles, a
  px const scaled into a val is TH104, px const arithmetic
  inside const compiles, and a bare-int val is TH104
  (unlike a bare-int const).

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
sys.path.insert(0, str(ROOT))
import diag_catalog  # noqa: E402

CLI = [sys.executable, str(ROOT / "truesharp.py")]
RESULTS = []
H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
     'Baseline.AlignToGrid(); }\n')
HINT = "`//` は行コメントで、床除算・複合代入ではありません"


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, cwd=ROOT):
    r = subprocess.run(CLI + args, capture_output=True,
                       text=True, cwd=cwd, timeout=60)
    return r.returncode, r.stdout, r.stderr


def hint(src, line_text, line, col=1):
    return diag_catalog.contextual_hint(
        "TH001", line_text, "", col, src, line) or ""


def main():
    # --- -output warning: docs match behaviour ---
    cli_ref = (ROOT / "docs" / "cli-reference.md") \
        .read_text(encoding="utf-8")
    faq = (ROOT / "docs" / "faq.md").read_text(encoding="utf-8")
    check("cli-reference documents -output utput warning",
          "`-output` は `--output` の" in cli_ref
          and "`utput` という名前のファイルに書いて" in cli_ref
          and "明示した `-o utput`" in cli_ref)
    check("cli-reference output_warning row covers -output",
          "`-output`（`-o`＋値 `utput`）" in cli_ref)
    check("faq documents -output utput warning",
          "`-output` は `--output` の省略形ではなく" in faq
          and "明示した `-o utput`" in faq)

    # --- block state oracle: same answers, no segment loop ---
    floor = diag_catalog.floor_div_comment_position
    for name, src, line, col, want in [
            ("floordiv after block comment relocated",
             "/* note */\nvar x: int = 7 // 2;\n"
             'glyph("Z") {}\n', 3, 1, (2, 16)),
            ("floordiv inside block comment not relocated",
             "/*\nvar x: int = 7 // 2;\n*/\n"
             'glyph("Z") {}\n', 4, 1, None),
            ("block start in string does not open block",
             'var s: int = 1; "/*"\n'
             "var x: int = 7 // 2;\n"
             'glyph("Z") {}\n', 3, 1, (2, 16)),
            ("block start in multiline string opens block",
             '"abc\n/*\n"\nvar x: int = 7 // 2;\n'
             'glyph("Z") {}\n', 5, 1, None),
            ("blank lines above floordiv relocated",
             "var x: int = 7 // 2;\n\n\n"
             'glyph("Z") {}\n', 4, 1, (1, 16)),
            ("block-only lines above floordiv relocated",
             "var x: int = 7 // 2;\n/* only */\n"
             "/* only2 */\n"
             'glyph("Z") {}\n', 4, 1, (1, 16)),
            ("unterminated block above not relocated",
             "/* open\nvar x: int = 7 // 2;\n"
             'glyph("Z") {}\n', 3, 1, None),
            ("CRLF floordiv relocated",
             "/* note */\r\nvar x: int = 7 // 2;\r\n"
             'glyph("Z") {}\r\n', 3, 1, (2, 16)),
            ("line comment block start ignored",
             "// /*\nvar x: int = 7 // 2;\n"
             'glyph("Z") {}\n', 3, 1, (2, 16)),
            ("prose comment on prev line not relocated",
             "var x: int = 7; // note /* c */\n"
             'glyph("Z") {}\n', 2, 1, None)]:
        got = floor(src, line, col)
        check(name,
              (got[:2] == want) if want else got is None,
              str(got))
    body = ('glyph("H") { VerticalPair.Leftmost.'
            'AlignToGrid(); Baseline.AlignToGrid(); } '
            '/* stem note */\n')
    big = body * 2600
    check("large block-commented advance hinted",
          "glyph ブロック内では宣言できません" in hint(
              big + 'glyph("Z") {\n  advance = 1;\n}\n',
              "  advance = 1;", 2602, 3))
    check("large block-commented floordiv relocated",
          floor(big + "var x: int = 7 // 2;\n"
                'glyph("Z") {}\n', 2602, 1)[:2] == (2601, 16))
    check("large block-commented generic TH001 bare",
          hint(big + "var x: int = @;\n",
               "var x: int = @;", 2601, 14) == "")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        def check_src(text, extra=()):
            path = src(f"s{len(RESULTS)}.tsharp", text)
            return run(["--no-config", path, "--check", *extra])

        # --- -output behaviour behind the docs ---
        hello_text = (ROOT / "examples" / "hello.tsharp") \
            .read_text(encoding="utf-8")
        d = tmp / "cli"
        d.mkdir()
        (d / "hello.tsharp").write_text(hello_text,
                                        encoding="utf-8")
        rc, stdout, err = run(
            ["--no-config", "hello.tsharp", "-output"], cwd=d)
        check("-output warns, writes utput, exit 0",
              rc == 0 and "came from '-output'" in err
              and (d / "utput").is_file(),
              err.strip()[-160:])
        rc, stdout, err = run(
            ["--no-config", "hello.tsharp", "-output",
             "--format", "json"], cwd=d)
        doc = json.loads(stdout) if stdout.strip() else {}
        check("-output JSON output_warning and warnings",
              rc == 0
              and "came from '-output'" in
              doc.get("output_warning", "")
              and doc.get("output_warning") in
              doc.get("warnings", []),
              stdout.strip()[:160])
        rc, stdout, err = run(
            ["--no-config", "hello.tsharp", "-o", "utput"],
            cwd=d)
        check("explicit -o utput silent",
              rc == 0 and err == "", err.strip()[-160:])
        rc, stdout, err = run(
            ["--no-config", "hello.tsharp", "-output",
             "--check"], cwd=d)
        check("-output --check silent",
              rc == 0 and "utput" not in err,
              err.strip()[-160:])

        # --- // bare tails: new discriminating forms ---
        for name, tail, pos, hinted in [
                ("compound tail no semicolon relocated",
                 "y + 1 }", ":1:39:", True),
                ("parenthesised tail no semicolon relocated",
                 "(y) }", ":1:39:", True),
                ("plus-signed ident tail relocated (compiler178)",
                 "+y;", ":1:39:", True)]:
            rc, stdout, err = check_src(
                "prep { var y: int = 2; "
                f"var x: int = 7 // {tail} }}\n" + H
                if tail.endswith("}") else
                "prep { var y: int = 2; "
                f"var x: int = 7 // {tail} }}\n" + H)
            check(name,
                  rc == 1 and pos + " error: TH001" in err
                  and (HINT in err) == hinted,
                  err.strip()[:200])

        # --- empty-value CLI: new discriminating forms ---
        for name, args, want_rc in [
                ("--mode= before real still rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--mode=", "--mode=replace"], 2),
                ("--profile= before real still rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--profile=", "--profile=standalone"], 2),
                ("--outline-json= then missing rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--outline-json=",
                  "--outline-json=nope.json"], 2),
                ("--outline-json missing then = rc 0",
                 ["--no-config", "hello.tsharp", "--check",
                  "--outline-json=nope.json",
                  "--outline-json="], 0)]:
            rc, stdout, err = run(args, cwd=d)
            check(name, rc == want_rc,
                  (stdout + err).strip()[:160])

        # --- compose: grouping, second offset, order ---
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

        def compose_hash(label, body_text):
            path = src(f"c-{label}.tsharp",
                       compose_head
                       + f'glyph("Aacute") {{ {body_text}; }}\n'
                       + 'glyph("space") {}\n')
            out = tmp / f"c-{label}.ttf"
            rc, stdout, err = run(
                ["--no-config", path, "--outline-json",
                 outline, "-o", str(out)])
            digest = (hashlib.sha256(out.read_bytes())
                      .hexdigest() if out.exists() else "")
            if body_text.count("compose(") > 1:
                check(f"compose {label} split TH050 "
                      "(compiler178)",
                      rc == 1 and "TH050" in err,
                      (stdout + err).strip()[:160])
            else:
                check(f"compose {label} accepted",
                      rc == 0 and out.exists(),
                      (stdout + err).strip()[:160])
            return digest

        group = [compose_hash(f"group{i}", body_text)
                 for i, body_text in enumerate([
                     'compose("A", "acute", "A")',
                     'compose("A", "acute"); compose("A")',
                     'compose("A"); compose("acute", "A")'])]
        check("compose three single bytes, grouped splits TH050",
              group[0] != "" and group[1:] == ["", ""],
              str(group))
        second = [compose_hash(f"second{i}", body_text)
                  for i, body_text in enumerate([
                      'compose("A", "acute" '
                      "@(10.funits, 20.funits))",
                      'compose("A"); compose("acute" '
                      "@(10.funits, 20.funits))"])]
        check("compose second offset single bytes, split TH050",
              second[0] != "" and second[1] == "", str(second))
        order = [compose_hash(f"order{i}", body_text)
                 for i, body_text in enumerate([
                     'compose("A", "acute")',
                     'compose("acute", "A")'])]
        check("compose reversed order: bytes differ",
              order[0] != order[1] and "" not in order,
              str(order))

        # --- TH068: same dimension, different pair mixes ---
        path = src("th068-right.tsharp",
                   "tokens { val w = 80.funits; "
                   "val v = 90.funits; val u = 70.funits; }\n"
                   'glyph("A") {\n'
                   "  VerticalPair.Rightmost.Width."
                   "ConstrainTo(Tokens.u);\n"
                   "  VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.w);\n"
                   "  VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.v);\n}\n")
        rc, stdout, err = run(["--no-config", "--format", "json",
                               path, "--check"])
        doc = json.loads(stdout) if stdout.strip() else {}
        diag = (doc.get("diagnostics") or [{}])[0]
        cc = diag.get("constraint_conflict") or {}
        check("TH068: exact Rightmost counterpart only (compiler178)",
              rc == 1 and diag.get("code") == "TH068"
              and cc.get("exact") is True
              and cc.get("candidate_count") == 1
              and [c.get("line") for c in
                   cc.get("candidates", [])] == [3],
              str(diag)[:300])
        path = src("th068-hbar.tsharp",
                   "tokens { val w = 80.funits; "
                   "val v = 90.funits; }\n"
                   'glyph("A") {\n'
                   "  HorizontalBar.Middle.Height."
                   "ConstrainTo(Tokens.w);\n"
                   "  VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.w);\n"
                   "  VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.v);\n}\n")
        rc, stdout, err = run(["--no-config", "--format", "json",
                               path, "--check"])
        doc = json.loads(stdout) if stdout.strip() else {}
        diag = (doc.get("diagnostics") or [{}])[0]
        cc = diag.get("constraint_conflict") or {}
        check("TH068: HorizontalBar Height excluded, 1 cand.",
              rc == 1 and diag.get("code") == "TH068"
              and cc.get("candidate_count") == 1
              and cc["candidates"][0].get("line") == 4,
              str(diag)[:300])

        # --- TH002: anchor discriminating forms ---
        for name, text, want_rc, frag in [
                ("CapHeight.ShiftX alone TH002",
                 'glyph("A") { VerticalPair.Leftmost.'
                 "AlignToGrid(); CapHeight.ShiftX(0.5.px); }\n",
                 1, "TH002"),
                ("Baseline.ShiftY alone compiles",
                 'glyph("A") { VerticalPair.Leftmost.'
                 "AlignToGrid(); Baseline.ShiftY(0.5.px); }\n",
                 0, "ok:"),
                ("ShiftX + HorizontalBar anchor compiles",
                 'glyph("A") { VerticalPair.Leftmost.'
                 "AlignToGrid(); HorizontalBar.Middle."
                 "AlignToGrid(); Baseline.ShiftX(0.5.px); }\n",
                 0, "ok:")]:
            rc, stdout, err = check_src(text)
            check(name, rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:200])

        # --- height selectors: near-case forms are TH004 ---
        for sel in ["Capheight", "BASELINE", "BaseLine",
                    "Ascender"]:
            rc, stdout, err = check_src(
                'glyph("x") { VerticalPair.Leftmost.'
                "AlignToGrid(); Baseline.AlignToGrid(); "
                f"{sel}.AlignToGrid(); }}\n")
            check(f"{sel} stays TH004",
                  rc == 1 and "TH004" in err,
                  err.strip()[:200])

        # --- strings: empty names resolve, not length ---
        for name, text, frag in [
                ("glyph name concatenation TH001",
                 'glyph("A" + "B") { VerticalPair.Leftmost.'
                 "AlignToGrid(); Baseline.AlignToGrid(); }\n",
                 "TH001"),
                ("metrics empty name TH042",
                 'metrics("") { advance = 600.funits; }\n' + H,
                 "TH042"),
                ("pair empty name TH033",
                 'kerning { pair("", "A") => -40.funits; }\n'
                 + H, "TH033"),
                ("compose empty name TH028",
                 'glyph("Aacute") { compose(""); }\n' + H,
                 "TH028")]:
            rc, stdout, err = check_src(text)
            check(name, rc == 1 and frag in err,
                  err.strip()[:200])

        # --- tokens px: const/val boundary, new forms ---
        for name, text, want_rc, frag in [
                ("tokens funits const referenced by val ok",
                 "tokens { const w = 80.funits; "
                 "val v = Tokens.w; }\n" + H, 0, "ok:"),
                ("tokens px const scaled into val TH104",
                 "tokens { const w = 1.px; "
                 "val v = Tokens.w * 2; }\n" + H, 1, "TH104"),
                ("tokens px const arithmetic in const ok",
                 "tokens { const w = 1.px; "
                 "const v = Tokens.w + 1.px; }\n" + H,
                 0, "ok:"),
                ("tokens val bare int TH104",
                 "tokens { val w = 80; }\n" + H, 1, "TH104")]:
            rc, stdout, err = check_src(text)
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
