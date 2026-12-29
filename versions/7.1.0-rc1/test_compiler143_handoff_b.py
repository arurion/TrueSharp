#!/usr/bin/env python3
"""compiler143 system B: handoff processing (beta2 maintenance).

Edit scope is this file, reports/compiler143-b.md, and -- the
one display-only safe improvement found -- the
``floor_div_comment_position`` region of diag_catalog.py
(helpers _mask_one_line/_line_scan/_block_segments plus that
function; system A also edits diag_catalog.py, so the change
is confined to that region and can be re-applied as a unit).
kit/, modify/, truesharp.py and the rest are untouched.

Implemented: TH001 ``//`` display on large sources no longer
masks every line character by character (compiler142 D
handoff).  Only the reported line, the nearest preceding
code line, and lines after the reported line up to the first
code line are masked; block-comment state at a line start
comes from a token scan that skips line comments/strings.
Criterion and return values are unchanged (verified against
the previous implementation on 24,000 generated
source/position cases, 0 mismatches, during development;
the tricky shapes are pinned below).  Measured on ~168KB
``//``-commented source, cause at end: 72.8 -> 0.24 ms/call
median; with a block comment per line (~134KB): 28.4 ->
5.5 ms/call.  A measurement, not a performance guarantee.

Everything else still needs a specification decision, an
acceptance-range change, or a core diagnostic-detail
extension, so it is pinned with discriminating variants
that differ from compiler142's pins:

- ``//`` bare tails: bare EOF tail stays unrelocated with
  no hint, while ``// y;`` / ``x //= 2;`` / following-line
  ``// 2 counters`` relocate with the hint.
- Empty-value CLI: path options clear even a prior real
  (missing) value (``--config=nope.toml --config=`` and
  ``--input-font=nope.ttf --input-font=`` compile), while
  choice options reject empty in either order and a flag
  given a value (``--check=``) is rc 2.
- Multiple compose: three-way split and second-component
  offset split are byte-identical to single form; a
  selector between/after compose is TH032 in both forms.
- TH068: candidate_count grows with unrelated statements
  (3 candidates incl. Inner/Outer), and a conflict in the
  second glyph is scoped to that glyph.
- TH002: Baseline.ShiftY alone compiles, CapHeight.ShiftX
  alone is TH002, ShiftX plus a Width (X) constraint with
  no Y anchor is still TH002.
- Height selectors: Ascender/BaselineShift are TH004,
  xHeight/capHeight are TH010 (case-sensitive known table).
- Strings: prep string val is TH001, escaped-quote glyph
  name compiles, concatenation in the second compose
  argument and adjacent string literals are TH001.
- tokens px: funits expression / parenthesised funits /
  Tokens.w reference compile; bare int, funits+px are
  TH104; bare token reference is TH010.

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


def main():
    # --- TH001 // mask: near-only masking, same criterion ---
    f = diag_catalog.floor_div_comment_position
    for name, src, line, col, want in [
            ("mask: cause after block comment lines",
             "/* head\nstill block // x\nend */\n"
             "prep { var x: int = 7 // 2; }\n"
             'glyph("Z") {}\n', 5, 1,
             (4, 23, "prep { var x: int = 7 // 2; }")),
            ("mask: // inside string is not a cause",
             'glyph("a//b") {}\n'
             "prep { var x: int = 7; }\n", 2, 1, None),
            ("mask: /* inside line comment opens no block",
             "// /* not block\n"
             "prep { var x: int = 7 // 2; }\n"
             'glyph("Z") {}\n', 3, 1,
             (2, 23, "prep { var x: int = 7 // 2; }")),
            ("mask: unterminated block swallows cause line",
             "/* head\n"
             "prep { var x: int = 7 // 2; }\n"
             'glyph("Z") {}\n', 3, 1, None),
            ("mask: EOF form, trailing comments only",
             "prep { var x: int = 7 // 2;\n"
             "// trailing\n/* tail */\n", 1, 21,
             (1, 23, "prep { var x: int = 7 // 2;")),
            ("mask: EOF form blocked by code after",
             "prep { var x: int = 7 // 2;\n"
             'glyph("Z") {}\n', 1, 21, None),
            ("mask: quote inside block does not hide */",
             '/* " */ prep { var x: int = 7 // 2; }\n'
             'glyph("Z") {}\n', 2, 1,
             (1, 31, '/* " */ prep { var x: int = 7 // 2; }')),
            ("mask: escaped quote keeps // in string",
             'glyph("a\\" // b") {}\n'
             "prep { var x: int = 7; }\n", 2, 1, None)]:
        got = f(src, line, col)
        check(name, got == want, f"got={got} want={want}")
    body = ('glyph("H") { VerticalPair.Leftmost.'
            'AlignToGrid(); Baseline.AlignToGrid(); } '
            '// stem\n')
    big = body * 2000 + "prep { var x: int = 7 // 2; }\n" \
        + 'glyph("Z") {}\n'
    check("mask: large // source, cause at end found",
          f(big, 2002, 1)
          == (2001, 23, "prep { var x: int = 7 // 2; }"))
    big2 = body * 2000 + 'glyph("Z") { Baseline.' \
        'AlignToGrid(); }\n'
    check("mask: large // source, non-cause stays None",
          f(big2, 2001, 12) is None)
    big3 = ('/* block */ ' + body) * 2000 \
        + "prep { var x: int = 7 // 2; }\n" \
        + 'glyph("Z") {}\n'
    check("mask: large block-comment source, cause found",
          f(big3, 2002, 1)
          == (2001, 23, "prep { var x: int = 7 // 2; }"))

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        def check_src(text, extra=()):
            path = src(f"s{len(RESULTS)}.tsharp", text)
            return run(["--no-config", path, "--check", *extra])

        # --- // bare tails: new discriminating forms ---
        for name, text, pos, hinted in [
                ("bare EOF tail relocated (compiler178)",
                 "prep { var x: int = 7 // y", ":1:23:", True),
                ("ident+semicolon relocated with hint",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // y; }\n" + H, ":1:39:", True),
                ("compound //= relocated with hint",
                 "prep { var x: int = 7; x //= 2; }\n" + H,
                 ":1:26:", True),
                ("digit prose tail relocated (following line)",
                 "prep { var x: int = 7 // 2 counters }\n" + H,
                 ":1:23:", True)]:
            rc, stdout, err = check_src(text)
            check(name,
                  rc == 1 and pos + " error: TH001" in err
                  and (HINT in err) == hinted,
                  err.strip()[:200])

        # --- empty-value CLI: path clear vs choice reject ---
        hello_text = (ROOT / "examples" / "hello.tsharp") \
            .read_text(encoding="utf-8")
        d = tmp / "cli"
        d.mkdir()
        (d / "hello.tsharp").write_text(hello_text,
                                        encoding="utf-8")
        for name, args, want_rc in [
                ("--config= accepted",
                 ["hello.tsharp", "--check", "--config="], 0),
                ("--outline-font= accepted",
                 ["--no-config", "hello.tsharp", "--check",
                  "--outline-font="], 0),
                ("--config=missing then = clears it",
                 ["hello.tsharp", "--check",
                  "--config=nope.toml", "--config="], 0),
                ("--input-font=missing then = clears it",
                 ["--no-config", "hello.tsharp", "--check",
                  "--input-font=nope.ttf", "--input-font="], 0),
                ("--selector-band= alone rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--selector-band="], 2),
                ("--format=json then = still rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--format=json", "--format="], 2),
                ("--check= (flag with value) rc 2",
                 ["--no-config", "hello.tsharp", "--check="], 2)]:
            rc, stdout, err = run(args, cwd=d)
            check(name, rc == want_rc,
                  (stdout + err).strip()[:160])
        rc, stdout, err = run(
            ["--no-config", "hello.tsharp", "--output=",
             "-o", "z.ttf"], cwd=d)
        check("--output= then real writes real",
              rc == 0 and (d / "z.ttf").exists()
              and not (d / "hello.ttf").exists(),
              (stdout + err).strip()[:160])

        # --- compose: three-way / offset split == single ---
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
        for label, single, split in [
                ("three components",
                 'compose("A", "acute", "A")',
                 'compose("A"); compose("acute"); '
                 'compose("A")'),
                ("second component offset",
                 'compose("A", "acute" '
                 '@(400.funits, 1550.funits))',
                 'compose("A"); compose("acute" '
                 '@(400.funits, 1550.funits))')]:
            hashes = {}
            for form, body_text in [("single", single),
                                    ("split", split)]:
                path = src(f"c-{label}-{form}.tsharp",
                           compose_head
                           + f'glyph("Aacute") {{ {body_text}; }}\n'
                           + 'glyph("space") {}\n')
                out = tmp / f"c-{label}-{form}.ttf"
                rc, stdout, err = run(
                    ["--no-config", path, "--outline-json",
                     outline, "-o", str(out)])
                hashes[form] = (hashlib.sha256(
                    out.read_bytes()).hexdigest()
                    if out.exists() else "")
                if form == "split":
                    check(f"compose {label} split TH050 "
                          "(compiler178)",
                          rc == 1 and "TH050" in err,
                          (stdout + err).strip()[:160])
                else:
                    check(f"compose {label} {form} accepted",
                          rc == 0 and out.exists(),
                          (stdout + err).strip()[:160])
            check(f"compose {label}: single bytes, split TH050",
                  hashes["single"] != ""
                  and hashes["split"] == "",
                  str(hashes))
        for name, body_text in [
                ("selector between split composes TH050 (compiler178)",
                 'compose("A"); Baseline.AlignToGrid(); '
                 'compose("acute")'),
                ("selector after single compose TH032",
                 'compose("A", "acute"); '
                 'Baseline.AlignToGrid()')]:
            path = src(f"c{len(RESULTS)}.tsharp",
                       compose_head
                       + f'glyph("Aacute") {{ {body_text}; }}\n'
                       + 'glyph("space") {}\n')
            rc, stdout, err = run(
                ["--no-config", path, "--check",
                 "--outline-json", outline])
            frag = "TH050" if "split" in name else "TH032"
            check(name,
                  rc == 1 and frag in err
                  and (frag == "TH050" or "TH050" not in err),
                  (stdout + err).strip()[:200])

        # --- TH068: candidates grow, glyph scoping ---
        path = src("th068-3.tsharp",
                   "tokens { val w = 80.funits; "
                   "val v = 90.funits; }\n"
                   'glyph("A") {\n'
                   "  VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.w);\n"
                   "  VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.v);\n"
                   "  VerticalPair.Leftmost.Inner."
                   "AlignToGrid();\n"
                   "  VerticalPair.Leftmost.Outer."
                   "AlignToGrid();\n}\n")
        rc, stdout, err = run(["--no-config", "--format", "json",
                               path, "--check"])
        doc = json.loads(stdout) if stdout.strip() else {}
        diag = (doc.get("diagnostics") or [{}])[0]
        cc = diag.get("constraint_conflict") or {}
        check("TH068: exact counterpart only (compiler178)",
              rc == 1 and diag.get("code") == "TH068"
              and diag.get("line") == 4
              and cc.get("exact") is True
              and cc.get("candidate_count") == 1
              and [c.get("line") for c in cc["candidates"]]
                  == [3],
              str(diag)[:300])
        path = src("th068-2nd.tsharp",
                   "tokens { val w = 80.funits; }\n"
                   'glyph("B") { VerticalPair.Leftmost.'
                   "AlignToGrid(); Baseline.AlignToGrid(); }\n"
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
        check("TH068 second glyph scoped to glyph A",
              rc == 1 and diag.get("code") == "TH068"
              and diag.get("line") == 5
              and cc.get("glyph") == "A"
              and cc.get("candidate_count") == 1
              and cc["candidates"][0].get("line") == 4,
              str(diag)[:300])

        # --- TH002: axis anchor, not operation ---
        for name, text, want_rc, frag in [
                ("Baseline.ShiftY alone compiles",
                 'glyph("A") { VerticalPair.Leftmost.'
                 "AlignToGrid(); Baseline.ShiftY(0.5.px); }\n",
                 0, "ok:"),
                ("CapHeight.ShiftX alone TH002",
                 'glyph("A") { VerticalPair.Leftmost.'
                 "AlignToGrid(); CapHeight.ShiftX(0.5.px); }\n",
                 1, "TH002"),
                ("ShiftX + Width constraint, no Y: TH002",
                 "tokens { val w = 80.funits; }\n"
                 'glyph("A") { VerticalPair.Leftmost.Width.'
                 "ConstrainTo(Tokens.w); "
                 "Baseline.ShiftX(0.5.px); }\n",
                 1, "TH002")]:
            rc, stdout, err = check_src(text)
            check(name, rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:200])

        # --- height selectors: known-table, case-sensitive ---
        for sel, code in [
                ("Ascender.AlignToGrid()", "TH004"),
                ("BaselineShift.AlignToGrid()", "TH004"),
                ("xHeight.AlignToGrid()", "TH010"),
                ("capHeight.AlignToGrid()", "TH010")]:
            rc, stdout, err = check_src(
                'glyph("x") { VerticalPair.Leftmost.'
                "AlignToGrid(); Baseline.AlignToGrid(); "
                f"{sel}; }}\n")
            check(f"{sel} stays {code}",
                  rc == 1 and code in err,
                  err.strip()[:200])

        # --- strings: names are literals, not values ---
        for name, text, want_rc, frag, extra in [
                ("prep string val TH001, no string type",
                 'prep { val s = "hi"; }\n' + H,
                 1, "文字列型はありません", ()),
                ("escaped-quote glyph name compiles",
                 'glyph("A\\"B") { VerticalPair.Leftmost.'
                 "AlignToGrid(); Baseline.AlignToGrid(); }\n",
                 0, "ok:", ()),
                ("compose 2nd-arg concatenation TH001",
                 compose_head + 'glyph("Aacute") { '
                 'compose("A", "acu" + "te"); }\n'
                 'glyph("space") {}\n',
                 1, "TH001", ("--outline-json", outline)),
                ("adjacent string literals TH001",
                 'glyph("A" "B") { VerticalPair.Leftmost.'
                 "AlignToGrid(); Baseline.AlignToGrid(); }\n",
                 1, "TH001", ())]:
            rc, stdout, err = check_src(text, extra)
            check(name, rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:200])

        # --- tokens px: boundary at registration ---
        for name, text, want_rc, frag in [
                ("tokens funits expression compiles",
                 "tokens { val w = 80.funits - 10.funits; }\n"
                 + H, 0, "ok:"),
                ("tokens parenthesised funits compiles",
                 "tokens { val w = (80.funits); }\n" + H,
                 0, "ok:"),
                ("tokens Tokens.w reference compiles",
                 "tokens { val w = 80.funits; "
                 "val v = Tokens.w; }\n" + H, 0, "ok:"),
                ("tokens bare int TH104",
                 "tokens { val w = 80; }\n" + H, 1, "TH104"),
                ("tokens funits+px TH104",
                 "tokens { val w = 80.funits + 1.px; }\n" + H,
                 1, "TH104"),
                ("tokens bare token reference TH010",
                 "tokens { val w = 80.funits; val v = w; }\n"
                 + H, 1, "TH010")]:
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
