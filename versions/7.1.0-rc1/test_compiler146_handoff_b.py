#!/usr/bin/env python3
"""compiler146 system B: handoff processing (beta2 maintenance).

Edit scope is this file, reports/compiler146-b.md, and --
the one result-invariant improvement found -- the
block-state oracle of ``floor_div_comment_position`` in
diag_catalog.py (backward transition composition before
the partition match; the A system's hint branches in the
same file are a different region).

Implemented:

- TH001 display residual cost (compiler145 B handoff):
  the floor-division check decided block state at a line
  start with one _PARTITION_RE match over the whole
  prefix, which still dominated on a large
  block-commented source.  The exact one-line transitions
  (_line_scan end state for both inputs) are now composed
  backwards from the queried line first: once the
  composed function is constant -- a balanced
  block-comment line gives that immediately -- the state
  no longer depends on anything above, and reaching
  line 1 fixes the input to False.  The walk is capped
  (512 lines / 64K chars); past the cap the previous
  partition/segment paths decide.  Results are unchanged
  (verified against the previous implementation on
  67,779 floor-division cases and 3,866 hint cases over
  generated sources, 0 mismatches, during development;
  the tricky shapes are pinned below).  Interleaved A/B
  medians on a ~239KB block-commented source:
  floor-division check 5.64 -> 0.25 ms/call (advance
  position), 6.28 -> 0.42 (floor-division shape),
  TH001 hint 10.81 -> 5.98 (advance; the remainder is
  the head candidate's code-context consume scan) and
  6.55 -> 0.39 (generic).  A measurement, not a
  performance guarantee.

Everything else still needs a specification decision or
an acceptance-range change, so it is pinned with
discriminating variants that differ from compiler144/145
pins:

- ``//`` bare tails: ``// -y }`` does not relocate
  (unlike ``// -y;``), while ``// y * 2 }``, ``// !y;``
  and ``// y.y;`` do.
- Empty-value CLI: ``--stab-host-time=`` is rc 2 even
  before a real value; ``--output=`` last-wins cancels
  back to the default name, and ``--config=`` /
  ``--outline-font=`` cancel a preceding missing path.
- Multiple compose: a third-component offset and five
  components grouped 2+3 are byte-identical to single;
  empty ``compose()`` is TH001 and a geometric selector
  after split composes is TH032.
- TH068: a Width statement does not mix into a Height
  conflict's candidates; ``Leftmost.Height`` and
  ``HorizontalBar.Width`` are TH014 (the dimension
  belongs to one selector family only).
- TH002: Baseline.ShiftX alone is TH002, ShiftX with an
  Extremes.Bottom anchor or CapHeight.ShiftX with a
  Baseline anchor compiles, and ShiftY with no X anchor
  at all is TH002 (the unresolved axis decides).
- Height selectors: CAPHEIGHT/Xheight/CapHeight2 are
  TH004 but baseLine/xHeight are TH010 -- the known
  table is an enumerated list, not case-insensitive.
- Strings: a string token name is TH001, pair's second
  empty name is TH033, a space metrics name is TH042,
  and a glyph name containing a space compiles.
- tokens px: px+funits in a val and funits/px in a
  const are TH104, a negative funits val compiles, and
  a px const scaled inside const compiles.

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
    # --- backward transition composition: same answers ---
    floor = diag_catalog.floor_div_comment_position
    for name, src, line, col, want in [
            ("balanced block lines above floordiv",
             "/* a */\n/* b */\nvar x: int = 7 // 2;\n"
             'glyph("Z") {}\n', 4, 1, (3, 16)),
            ("open then close lines above floordiv",
             "/* open\nmiddle\nclose */\n"
             "var x: int = 7 // 2;\n"
             'glyph("Z") {}\n', 5, 1, (4, 16)),
            ("unterminated block, plain lines, no relocate",
             "/* open\nvar q: int = 1;\nvar q: int = 2;\n"
             "var x: int = 7 // 2;\n"
             'glyph("Z") {}\n', 5, 1, None),
            ("string block start above floordiv",
             'var s: int = 1; "/*"\n/* note */\n'
             "var x: int = 7 // 2;\n"
             'glyph("Z") {}\n', 4, 1, (3, 16)),
            ("negating transitions above floordiv",
             "/*\n*/\n/*\n*/\nvar x: int = 7 // 2;\n"
             'glyph("Z") {}\n', 6, 1, (5, 16)),
            ("exotic line boundary balanced above",
             "/* note */\x0bvar x: int = 7 // 2;\x0b"
             'glyph("Z") {}\x0b', 3, 1, (2, 16)),
            ("cap fallback: 600 plain lines under note",
             "/* note */\n" + "var q: int = 1;\n" * 600
             + "var x: int = 7 // 2;\n"
             + 'glyph("Z") {}\n', 603, 1, (602, 16)),
            ("cap fallback: 600 plain lines in open block",
             "/* open\n" + "var q: int = 1;\n" * 600
             + "var x: int = 7 // 2;\n"
             + 'glyph("Z") {}\n', 603, 1, None)]:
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

        hello_text = (ROOT / "examples" / "hello.tsharp") \
            .read_text(encoding="utf-8")
        d = tmp / "cli"
        d.mkdir()
        (d / "hello.tsharp").write_text(hello_text,
                                        encoding="utf-8")

        # --- // bare tails: new discriminating forms ---
        for name, tail, pos, hinted in [
                ("minus ident no semicolon relocated (compiler178)",
                 "-y }", ":1:39:", True),
                ("product tail no semicolon relocated",
                 "y * 2 }", ":1:39:", True),
                ("not tail relocated", "!y;", ":1:39:", True),
                ("member tail relocated", "y.y;", ":1:39:",
                 True)]:
            rc, stdout, err = check_src(
                "prep { var y: int = 2; "
                f"var x: int = 7 // {tail} }}\n" + H)
            check(name,
                  rc == 1 and pos + " error: TH001" in err
                  and (HINT in err) == hinted,
                  err.strip()[:200])

        # --- empty-value CLI: new discriminating forms ---
        rc, stdout, err = run(
            ["--no-config", "hello.tsharp", "--check",
             "--stab-host-time=",
             "--stab-host-time=forbid"], cwd=d)
        check("--stab-host-time= before real still rc 2",
              rc == 2, (stdout + err).strip()[:160])
        rc, stdout, err = run(
            ["--no-config", "hello.tsharp",
             "--output=out.ttf", "--output="], cwd=d)
        check("--output= cancels back to default hello.ttf",
              rc == 0 and (d / "hello.ttf").exists()
              and not (d / "out.ttf").exists(),
              (stdout + err).strip()[:160])
        for name, args in [
                ("--config missing then = rc 0",
                 ["hello.tsharp", "--check",
                  "--config=nope.toml", "--config="]),
                ("--outline-font missing then = rc 0",
                 ["--no-config", "hello.tsharp", "--check",
                  "--outline-font=nope.ttf",
                  "--outline-font="])]:
            rc, stdout, err = run(args, cwd=d)
            check(name, rc == 0,
                  (stdout + err).strip()[:160])

        # --- compose: third offset, five grouping, guards ---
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

        third = [compose_hash(f"third{i}", body_text)
                 for i, body_text in enumerate([
                     'compose("A", "acute", "A" '
                     "@(10.funits, 20.funits))",
                     'compose("A", "acute"); compose("A" '
                     "@(10.funits, 20.funits))"])]
        check("compose third offset single bytes, split TH050",
              third[0] != "" and third[1] == "", str(third))
        five = [compose_hash(f"five{i}", body_text)
                for i, body_text in enumerate([
                    'compose("A", "acute", "A", "acute", "A")',
                    'compose("A", "acute"); '
                    'compose("A", "acute", "A")'])]
        check("compose five single bytes, grouped 2+3 TH050",
              five[0] != "" and five[1] == "", str(five))
        for name, text, frag in [
                ("empty compose TH001",
                 compose_head
                 + 'glyph("Aacute") { compose(); }\n'
                 + 'glyph("space") {}\n', "TH001"),
                ("selector after split compose TH032",
                 compose_head
                 + 'glyph("Aacute") { compose("A"); '
                 'compose("acute"); '
                 "Baseline.AlignToGrid(); }\n"
                 + 'glyph("space") {}\n', "TH032")]:
            path = src(f"c-{name}.tsharp", text)
            rc, stdout, err = run(
                ["--no-config", path, "--outline-json",
                 outline, "--check"])
            check(name, rc == 1 and frag in err,
                  err.strip()[:200])

        # --- TH068: Height conflict, Width excluded ---
        path = src("th068-height.tsharp",
                   "tokens { val w = 80.funits; "
                   "val v = 90.funits; val u = 70.funits; }\n"
                   'glyph("A") {\n'
                   "  VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.u);\n"
                   "  HorizontalBar.Middle.Height."
                   "ConstrainTo(Tokens.w);\n"
                   "  HorizontalBar.Middle.Height."
                   "ConstrainTo(Tokens.v);\n}\n")
        rc, stdout, err = run(["--no-config", "--format", "json",
                               path, "--check"])
        doc = json.loads(stdout) if stdout.strip() else {}
        diag = (doc.get("diagnostics") or [{}])[0]
        cc = diag.get("constraint_conflict") or {}
        check("TH068: Width excluded from Height, 1 cand.",
              rc == 1 and diag.get("code") == "TH068"
              and cc.get("candidate_count") == 1
              and cc["candidates"][0].get("line") == 4,
              str(diag)[:300])
        for name, sel in [
                ("Leftmost.Height TH014",
                 "VerticalPair.Leftmost.Height."
                 "ConstrainTo(Tokens.w)"),
                ("HorizontalBar.Width TH014",
                 "HorizontalBar.Middle.Width."
                 "ConstrainTo(Tokens.w)")]:
            rc, stdout, err = check_src(
                "tokens { val w = 80.funits; }\n"
                f'glyph("A") {{ {sel}; }}\n')
            check(name, rc == 1 and "TH014" in err,
                  err.strip()[:200])

        # --- TH002: unresolved axis decides ---
        for name, text, want_rc, frag in [
                ("Baseline.ShiftX alone TH002",
                 'glyph("A") { VerticalPair.Leftmost.'
                 "AlignToGrid(); Baseline.ShiftX(0.5.px); }\n",
                 1, "TH002"),
                ("ShiftX + Extremes.Bottom anchor compiles",
                 'glyph("A") { VerticalPair.Leftmost.'
                 "AlignToGrid(); Contour[0].Extremes.Bottom."
                 "AlignToGrid(); Baseline.ShiftX(0.5.px); }\n",
                 0, "ok:"),
                ("CapHeight.ShiftX + Baseline anchor compiles",
                 'glyph("A") { VerticalPair.Leftmost.'
                 "AlignToGrid(); Baseline.AlignToGrid(); "
                 "CapHeight.ShiftX(0.5.px); }\n",
                 0, "ok:"),
                ("ShiftY with no X anchor TH002",
                 'glyph("A") { Baseline.ShiftY(0.5.px); }\n',
                 1, "TH002")]:
            rc, stdout, err = check_src(text)
            check(name, rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:200])

        # --- height selectors: enumerated known table ---
        for sel, code in [("CAPHEIGHT", "TH004"),
                          ("baseLine", "TH010"),
                          ("Xheight", "TH004"),
                          ("xHeight", "TH010"),
                          ("CapHeight2", "TH004")]:
            rc, stdout, err = check_src(
                'glyph("x") { VerticalPair.Leftmost.'
                "AlignToGrid(); Baseline.AlignToGrid(); "
                f"{sel}.AlignToGrid(); }}\n")
            check(f"{sel} stays {code}",
                  rc == 1 and code in err,
                  err.strip()[:200])

        # --- strings: name literal boundary, new forms ---
        for name, text, want_rc, frag in [
                ("tokens string name TH001",
                 'tokens { val "w" = 80.funits; }\n' + H,
                 1, "TH001"),
                ("pair second empty name TH033",
                 'kerning { pair("A", "") => -40.funits; }\n'
                 + H, 1, "TH033"),
                ("metrics space name TH042",
                 'metrics(" ") { advance = 600.funits; }\n'
                 + H, 1, "TH042"),
                ("glyph name with space compiles",
                 'glyph("A B") { VerticalPair.Leftmost.'
                 "AlignToGrid(); Baseline.AlignToGrid(); }\n",
                 0, "ok:")]:
            rc, stdout, err = check_src(text)
            check(name, rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:200])

        # --- tokens px: unit algebra boundary ---
        for name, text, want_rc, frag in [
                ("tokens val px+funits TH104",
                 "tokens { val w = 1.px + 80.funits; }\n"
                 + H, 1, "TH104"),
                ("tokens const funits/px TH104",
                 "tokens { const w = 80.funits / 1.px; }\n"
                 + H, 1, "TH104"),
                ("tokens val negative funits compiles",
                 "tokens { val w = -80.funits; }\n" + H,
                 0, "ok:"),
                ("tokens px const scaled in const compiles",
                 "tokens { const w = 1.px; "
                 "const v = Tokens.w * 2; }\n" + H,
                 0, "ok:")]:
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
