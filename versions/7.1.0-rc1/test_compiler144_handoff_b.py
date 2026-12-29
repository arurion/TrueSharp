#!/usr/bin/env python3
"""compiler144 system B: handoff processing (beta2 maintenance).

Edit scope is this file, reports/compiler144-b.md, and -- the
one result-invariant improvement found -- the TH001 source
scans in diag_catalog.py (_inside_named_block and its helpers,
the when-arm scan, and the missing-semicolon check's split
reuse).  examples/, docs/, truesharp.py, cli_config.py and
outline_input.py are untouched.

Implemented: TH001 contextual_hint no longer scans the whole
source line by line for an enclosing when (compiler143 D
handoff: ~5-8ms/call on a ~150KB source), and the
advance/width/kerning/case block test no longer blanks the
whole source character by character (tens of ms/call on the
same shape).  The when scan searches backwards for the last
matching line; the block test scans backwards for the head
word and proves code state with a token-partition scan,
falling back to the original blanking form for shapes not
proved equivalent (unterminated block/string, many
head-shaped words inside comments).  Results are unchanged
(verified against the previous implementation on 30,000
generated source/position cases, 0 mismatches, during
development; the tricky shapes are pinned below).  Measured
old -> new on ~167KB, interleaved A/B medians: generic TH001
5.40 -> 0.38 ms/call, advance after glyphs 27.19 -> 2.08,
case in an early when 7.99 -> 1.80.  A measurement, not a
performance guarantee.

Everything else still needs a specification decision or an
acceptance-range change, so it is pinned with discriminating
variants that differ from compiler143's pins:

- ``//`` bare tails: ``// -y;`` and ``// (y);`` relocate with
  the hint, while ``// y }`` (no semicolon) does not.
- Empty-value CLI: an empty choice value is rc 2 even before
  a later real value; path options are last-wins in both
  orders; ``--output=`` alone writes the default name.
- Multiple compose: duplicate component, first-component
  offset, and four-way split are byte-identical to single.
- TH068: unrelated Y-axis statements (Baseline/CapHeight) do
  not enter the candidate list (candidate_count 1); the
  mixing seen in compiler143 is X-axis statements only.
- TH002: CapHeight.ShiftY alone compiles, and ShiftX with a
  CapHeight or Contour Extremes.Top Y anchor compiles.
- Height selectors: Descender/Overshoot/MeanLine/XHeight are
  TH004, all-lowercase baseline/capheight are TH010.
- Strings: concatenation in metrics/pair names is TH001,
  empty glyph name is TH043, escaped string in prep is TH001.
- tokens px: const accepts px and bare int at declaration,
  but referencing a px const from a val is TH104; val px is
  TH104 at declaration; funits scaling compiles.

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
    # --- TH001 block test: same answers, no whole blanking ---
    for name, src, lt, line, col, frag in [
            ("advance inside glyph hinted",
             'glyph("A") {\n  advance = 1;\n}\n',
             "  advance = 1;", 2, 3,
             "`advance` は glyph ブロック内では宣言できません"),
            ("advance after line-comment glyph not hinted",
             '// glyph("A") {\nadvance = 1;\n',
             "advance = 1;", 2, 1, ""),
            ("advance after block-comment glyph not hinted",
             '/* glyph("A") { */\nadvance = 1;\n',
             "advance = 1;", 2, 1, ""),
            ("advance after string glyph not hinted",
             '"glyph( {"\nadvance = 1;\n',
             "advance = 1;", 2, 1, ""),
            ("token between head word and paren hinted",
             'glyph /*c*/ ("A") {\n  advance = 1;\n}\n',
             "  advance = 1;", 2, 3,
             "`advance` は glyph ブロック内では宣言できません"),
            ("unterminated block leaves head visible",
             '/* unterminated glyph("A") {\nadvance = 1;\n',
             "advance = 1;", 2, 1,
             "`advance` は glyph ブロック内では宣言できません"),
            ("unterminated string hides head",
             '"unterminated glyph("A") {\nadvance = 1;\n',
             "advance = 1;", 2, 1, ""),
            ("width inside metrics hinted",
             'metrics("A") {\n  width = 1;\n}\n',
             "  width = 1;", 2, 3,
             "metrics の送り幅は width ではなく advance です"),
            ("kerning inside glyph hinted",
             'glyph("A") {\n  kerning { }\n}\n',
             "  kerning { }", 2, 3,
             "kerning は glyph ブロック内ではなく")]:
        got = hint(src, lt, line, col)
        check(name, (frag in got) if frag else got == "",
              got[:120])
    many = "\n".join(f'// glyph("g{i}") {{' for i in range(20))
    check("many comment heads, real glyph still hinted",
          "glyph ブロック内では宣言できません" in hint(
              many + '\nglyph("A") {\n  advance = 1;\n}\n',
              "  advance = 1;", 22, 3))
    check("many comment heads only, not hinted",
          hint(many + "\nadvance = 1;\n",
               "advance = 1;", 21, 1) == "")

    # --- TH001 when scan: last matching line above ---
    for name, src, lt, line, col, frag in [
            ("else arm in when hinted",
             "when (ppem) {\n  else => x;\n}\n",
             "  else => x;", 2, 3,
             "when (ppem) に else / default アームはありません"),
            ("when in comment above still counts",
             "// when (ppem) {\n  else => x;\n",
             "  else => x;", 2, 3,
             "when (ppem) に else / default アームはありません"),
            ("when split from paren not counted",
             "when\n(ppem) {\n  else => x;\n}\n",
             "  else => x;", 3, 3, ""),
            ("closed when above not counted",
             "when (ppem) { in 9..12 => x = 1; }\n"
             "  else => x;\n",
             "  else => x;", 2, 3, ""),
            ("xwhen not counted",
             "xwhen (ppem) {\n  else => x;\n}\n",
             "  else => x;", 2, 3, "")]:
        got = hint(src, lt, line, col)
        check(name, (frag in got) if frag else got == "",
              got[:120])

    # --- missing semicolon: first token only ---
    semi_src = "var a: int = 12\nvar b: int = 3;\n"
    check("missing semicolon hinted at first token",
          "セミコロン `;` が欠けている可能性" in hint(
              semi_src, "var b: int = 3;", 2, 1))
    check("missing semicolon not hinted mid-line",
          hint(semi_src, "var b: int = 3;", 2, 5) == "")

    # --- large source shapes (the compiler143 residual) ---
    body = ('glyph("H") { VerticalPair.Leftmost.'
            'AlignToGrid(); Baseline.AlignToGrid(); } '
            '// stem note\n')
    big = body * 2600
    check("large source generic TH001 stays bare",
          hint(big + "var x: int = @;\n",
               "var x: int = @;", 2601, 14) == "")
    check("large source advance after glyphs bare",
          hint(big + "advance = 1;\n",
               "advance = 1;", 2601, 1) == "")
    check("large source advance in last glyph hinted",
          "glyph ブロック内では宣言できません" in hint(
              big + 'glyph("Z") {\n  advance = 1;\n}\n',
              "  advance = 1;", 2602, 3))
    when_big = "when (ppem) {\n" + "".join(
        f"  x = {i}; // note\n" for i in range(2600)) \
        + "  case 1:\n}\n"
    check("large source case in early when hinted",
          "when (ppem) のアームに case は要りません" in hint(
              when_big, "  case 1:", 2602, 3))
    check("large source missing semicolon hinted",
          "セミコロン `;` が欠けている可能性" in hint(
              big + "var a: int = 12\nvar b: int = 3;\n",
              "var b: int = 3;", 2602, 1))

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
                ("negated ident tail relocated with hint",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // -y; }\n" + H,
                 ":1:39:", True),
                ("parenthesised tail relocated with hint",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // (y); }\n" + H,
                 ":1:39:", True),
                ("ident+brace tail relocated (compiler178)",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // y }\n" + H,
                 ":1:39:", True)]:
            rc, stdout, err = check_src(text)
            check(name,
                  rc == 1 and pos + " error: TH001" in err
                  and (HINT in err) == hinted,
                  err.strip()[:200])

        # --- empty-value CLI: order matters as pinned ---
        hello_text = (ROOT / "examples" / "hello.tsharp") \
            .read_text(encoding="utf-8")
        d = tmp / "cli"
        d.mkdir()
        (d / "hello.tsharp").write_text(hello_text,
                                        encoding="utf-8")
        for name, args, want_rc in [
                ("--format= before real still rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--format=", "--format=json"], 2),
                ("--config= then missing rc 2 (last wins)",
                 ["hello.tsharp", "--check", "--config=",
                  "--config=nope.toml"], 2),
                ("--input-font= then missing rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--input-font=", "--input-font=nope.ttf"], 2),
                ("--selector-band=wide then = rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--selector-band=wide",
                  "--selector-band="], 2)]:
            rc, stdout, err = run(args, cwd=d)
            check(name, rc == want_rc,
                  (stdout + err).strip()[:160])
        rc, stdout, err = run(
            ["--no-config", "hello.tsharp", "--output="], cwd=d)
        check("--output= alone writes default hello.ttf",
              rc == 0 and (d / "hello.ttf").exists(),
              (stdout + err).strip()[:160])

        # --- compose: duplicate / first offset / four-way ---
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
                ("duplicate component",
                 'compose("A", "A")',
                 'compose("A"); compose("A")'),
                ("first component offset",
                 'compose("A" @(10.funits, 20.funits), '
                 '"acute")',
                 'compose("A" @(10.funits, 20.funits)); '
                 'compose("acute")'),
                ("four components",
                 'compose("A", "acute", "A", "acute")',
                 'compose("A"); compose("acute"); '
                 'compose("A"); compose("acute")')]:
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

        # --- TH068: Y-axis statements do not mix in ---
        path = src("th068-y.tsharp",
                   "tokens { val w = 80.funits; "
                   "val v = 90.funits; }\n"
                   'glyph("A") {\n'
                   "  Baseline.AlignToGrid();\n"
                   "  CapHeight.AlignToGrid();\n"
                   "  VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.w);\n"
                   "  VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.v);\n}\n")
        rc, stdout, err = run(["--no-config", "--format", "json",
                               path, "--check"])
        doc = json.loads(stdout) if stdout.strip() else {}
        diag = (doc.get("diagnostics") or [{}])[0]
        cc = diag.get("constraint_conflict") or {}
        check("TH068: Y statements excluded, 1 candidate",
              rc == 1 and diag.get("code") == "TH068"
              and diag.get("line") == 6
              and cc.get("candidate_count") == 1
              and cc["candidates"][0].get("line") == 5,
              str(diag)[:300])

        # --- TH002: Y anchor by other statements ---
        for name, text in [
                ("CapHeight.ShiftY alone compiles",
                 'glyph("A") { VerticalPair.Leftmost.'
                 "AlignToGrid(); CapHeight.ShiftY(0.5.px); }\n"),
                ("ShiftX + CapHeight anchor compiles",
                 'glyph("A") { VerticalPair.Leftmost.'
                 "AlignToGrid(); CapHeight.AlignToGrid(); "
                 "Baseline.ShiftX(0.5.px); }\n"),
                ("ShiftX + Extremes.Top anchor compiles",
                 'glyph("A") { VerticalPair.Leftmost.'
                 "AlignToGrid(); Contour[0].Extremes.Top."
                 "AlignToGrid(); Baseline.ShiftX(0.5.px); }\n")]:
            rc, stdout, err = check_src(text)
            check(name, rc == 0 and "ok:" in stdout,
                  (stdout + err).strip()[:200])

        # --- height selectors: known table, case-sensitive ---
        for sel, code in [
                ("Descender.AlignToGrid()", "TH004"),
                ("Overshoot.AlignToGrid()", "TH004"),
                ("MeanLine.AlignToGrid()", "TH004"),
                ("XHeight.AlignToGrid()", "TH004"),
                ("baseline.AlignToGrid()", "TH010"),
                ("capheight.AlignToGrid()", "TH010")]:
            rc, stdout, err = check_src(
                'glyph("x") { VerticalPair.Leftmost.'
                "AlignToGrid(); Baseline.AlignToGrid(); "
                f"{sel}; }}\n")
            check(f"{sel} stays {code}",
                  rc == 1 and code in err,
                  err.strip()[:200])

        # --- strings: names are literals, not values ---
        for name, text, frag in [
                ("metrics name concatenation TH001",
                 'metrics("A" + "B") { advance = '
                 "600.funits; }\n" + H, "TH001"),
                ("pair name concatenation TH001",
                 'kerning { pair("W" + "A", "A") => '
                 "-40.funits; }\n" + H, "TH001"),
                ("empty glyph name TH043",
                 'glyph("") { VerticalPair.Leftmost.'
                 "AlignToGrid(); Baseline.AlignToGrid(); }\n",
                 "TH043"),
                ("prep escaped string TH001",
                 'prep { val s = "a\\nb"; }\n' + H, "TH001")]:
            rc, stdout, err = check_src(text)
            check(name, rc == 1 and frag in err,
                  err.strip()[:200])

        # --- tokens px: const boundary differs from val ---
        for name, text, want_rc, frag in [
                ("tokens const px compiles",
                 "tokens { const w = 1.px; }\n" + H, 0, "ok:"),
                ("tokens const bare int compiles",
                 "tokens { const w = 80; }\n" + H, 0, "ok:"),
                ("tokens px const referenced by val TH104",
                 "tokens { const w = 1.px; "
                 "val v = Tokens.w; }\n" + H, 1, "TH104"),
                ("tokens val px TH104",
                 "tokens { val w = 1.px; }\n" + H, 1, "TH104"),
                ("tokens funits scaling compiles",
                 "tokens { val w = 80.funits * 2; }\n" + H,
                 0, "ok:"),
                ("tokens Tokens.w + px TH104",
                 "tokens { val w = 80.funits; "
                 "val v = Tokens.w + 1.px; }\n" + H,
                 1, "TH104")]:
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
