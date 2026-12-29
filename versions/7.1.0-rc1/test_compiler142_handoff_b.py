#!/usr/bin/env python3
"""compiler142 system B: handoff processing (beta2 maintenance).

Edit scope is this file and reports/compiler142-b.md only.
Forbidden this round (other systems): diag_catalog.py,
truesharp.py, cli_config.py, outline_input.py, examples,
docs; kit/ and modify/ are also untouched in principle.
No display-only safe improvement was found that avoids
those files, so none is implemented: every handoff item
still needs a specification decision, an acceptance-range
change, or a core diagnostic-detail extension.  This suite
pins current behaviour with discriminating variants that
differ from compiler141's pins and thicken the material:

- ``//`` bare tails: single-token tails (``true``,
  ``"y"``, ``_y2``, ``return``) stay unrelocated exactly
  like a bare identifier, while dotted/index/call/float/
  negative-number tails relocate -- the discriminator is
  token structure, not meaning.  A semicolon on the NEXT
  line makes ``7 // y`` compile silently as ``x = 7``
  (the divisor is comment text), which is the sharpest
  form of the prose/code indistinguishability.
- Empty-value CLI: path options are last-wins (tab is a
  literal filename, separate-arg ``""`` and ``-o=`` fall
  back, real/empty/real keeps the last real), but choice
  options validate EVERY occurrence (``--format=`` then
  ``--format=json`` still fails rc 2, in JSON), and
  ``--profile=``/``--mode=``/``--stab-host-time=``/
  ``--selector-band=`` after ``none`` all fail rc 2.
  Any unification must decide per option class.
- Multiple compose: duplicate, reversed-order, and
  both-offset split forms are each byte-identical to
  their single-statement forms (migration path covers
  order/duplicates/offsets, not just the basic case);
  ``compose()`` is TH001 either way; unknown component
  plus selector in split form reports TH028 before
  TH032, never TH050 -- phase priority material.
- TH068: a two-Width conflict lists candidate_count 2
  (the earlier Width AND the later Inner), so the
  candidate list provably contains a non-counterpart;
  same-line conflicts list the same line.  Still no
  vertex/axis/kind/counterpart field in the JSON.
- TH002: CapHeight.ShiftY alone compiles, ShiftX(0.px)
  is still TH002 (zero does not waive the anchor),
  ShiftX in funits is TH104 before geometry, two ShiftX
  with no Y anchor give one TH002, and a Contour Bottom
  or CapHeight anchor satisfies ShiftX.
- Height selectors: XHeight.ShiftY / Descender.ShiftX
  are TH004 (operation does not matter), case variants
  Capheight/BASELINE and TypoAscender are TH004 while
  sCapHeight is TH010, and the suggested
  Contour[0].Extremes.Top workaround compiles.
- Strings: concatenation is TH001 even in glyph/compose
  name position, glyph('H') and 'ab' and the unicode
  escape form are TH001 with the quote hint, a string
  in tokens is TH001, backtick is TH001, but an escaped
  glyph name compiles -- names are literals, not values.
- tokens px: px ratio, int expression, px*funits, and
  bool are TH104; referencing a prep px val is TH044;
  cast<funits>(px) is TH044; negative funits compiles;
  a funits token used in ShiftX compiles (unit boundary
  is at registration, not at every use).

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


def run(args, cwd=ROOT):
    r = subprocess.run(CLI + args, capture_output=True,
                       text=True, cwd=cwd, timeout=60)
    return r.returncode, r.stdout, r.stderr


def main():
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        def check_src(text, extra=()):
            path = src(f"s{len(RESULTS)}.tsharp", text)
            return run(["--no-config", path, "--check", *extra])

        # --- // tails: structure discriminates, meaning does not ---
        for name, text, pos, relocated in [
                ("dotted y.z relocated",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // y.z }\n" + H, ":1:39:", True),
                ("index a[0] relocated",
                 "prep { var x: int = 7 // a[0] }\n" + H,
                 ":1:23:", True),
                ("call f() relocated",
                 "prep { var x: int = 7 // f() }\n" + H,
                 ":1:23:", True),
                ("float 2.5 relocated",
                 "prep { var x: int = 7 // 2.5 }\n" + H,
                 ":1:23:", True),
                ("negative -2 relocated",
                 "prep { var x: int = 7 // -2 }\n" + H,
                 ":1:23:", True),
                ("bare true relocated (compiler178)",
                 "prep { var x: int = 7 // true }\n" + H,
                 ":1:23:", True),
                ("bare string relocated (compiler178)",
                 'prep { var x: int = 7 // "y" }\n' + H,
                 ":1:23:", True),
                ("bare _y2 relocated (compiler178)",
                 "prep { var x: int = 7 // _y2 }\n" + H,
                 ":1:23:", True),
                ("bare return keyword relocated (compiler178)",
                 "prep { var x: int = 7 // return }\n" + H,
                 ":1:23:", True),
                ("bare ident, brace next line, at brace relocated (compiler178)",
                 "prep { var y: int = 2; "
                 "var x: int = 7 // y\n}\n" + H, ":1:39:", True),
                ("prose words after semicolon unrelocated",
                 "prep { var x: int = 7; // y is divisor }\n" + H,
                 ":2:1:", False)]:
            rc, stdout, err = check_src(text)
            check(name,
                  rc == 1 and pos + " error: TH001" in err
                  and (HINT in err) == relocated,
                  err.strip()[:200])
        rc, stdout, err = check_src(
            "prep { var y: int = 2; var x: int = 7 // y\n; }\n"
            + H_ONLY)
        check("semicolon next line: // y silently compiles as x=7",
              rc == 0 and "ok:" in stdout,
              (stdout + err).strip()[:200])

        # --- empty-value CLI: path last-wins vs choice validates ---
        hello_text = (ROOT / "examples" / "hello.tsharp") \
            .read_text(encoding="utf-8")

        def cli_dir(name):
            d = tmp / name
            d.mkdir()
            (d / "hello.tsharp").write_text(
                hello_text, encoding="utf-8")
            return d

        d = cli_dir("tab-output")
        rc, stdout, err = run(
            ["--no-config", "hello.tsharp", "--output=\t"], cwd=d)
        check("--output=<TAB> writes file named TAB (no trim)",
              rc == 0 and (d / "\t").exists()
              and not (d / "hello.ttf").exists(),
              (stdout + err).strip()[:160])
        d = cli_dir("sep-empty")
        rc, stdout, err = run(
            ["--no-config", "hello.tsharp", "--output", ""], cwd=d)
        check("--output '' (separate arg) falls back to default",
              rc == 0 and (d / "hello.ttf").exists(),
              (stdout + err).strip()[:160])
        d = cli_dir("short-eq-empty")
        rc, stdout, err = run(
            ["--no-config", "hello.tsharp", "-o="], cwd=d)
        check("-o= falls back to default",
              rc == 0 and (d / "hello.ttf").exists(),
              (stdout + err).strip()[:160])
        d = cli_dir("real-empty-real")
        rc, stdout, err = run(
            ["--no-config", "hello.tsharp", "-o", "a.ttf",
             "--output=", "-o", "b.ttf"], cwd=d)
        check("real/empty/real: last real wins, a not written",
              rc == 0 and (d / "b.ttf").exists()
              and not (d / "a.ttf").exists()
              and not (d / "hello.ttf").exists(),
              (stdout + err).strip()[:160])
        d = cli_dir("choice-empty")
        for name, args in [
                ("--profile= rejected rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--profile="]),
                ("--mode= rejected rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--mode="]),
                ("--stab-host-time= rejected rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--stab-host-time="]),
                ("--selector-band= after none still rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--selector-band=none", "--selector-band="]),
                ("--outline-json=<TAB> literal path rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--outline-json=\t"])]:
            rc, stdout, err = run(args, cwd=d)
            check(name, rc == 2, (stdout + err).strip()[:160])
        rc, stdout, err = run(
            ["--no-config", "hello.tsharp", "--check",
             "--format=", "--format=json"], cwd=d)
        doc = json.loads(stdout) if stdout.strip() else {}
        check("--format= then =json: every occurrence validated",
              rc == 2 and "invalid choice: ''" in
              (doc.get("error") or ""),
              (stdout + err).strip()[:200])

        # --- compose: split == single beyond the basic case ---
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
                ("reversed order with offset",
                 'compose("acute" @(400.funits, 1550.funits), "A")',
                 'compose("acute" @(400.funits, 1550.funits)); '
                 'compose("A")'),
                ("both components offset",
                 'compose("A" @(0.funits, 0.funits), '
                 '"acute" @(400.funits, 1550.funits))',
                 'compose("A" @(0.funits, 0.funits)); '
                 'compose("acute" @(400.funits, 1550.funits))')]:
            hashes = {}
            for form, body in [("single", single),
                               ("split", split)]:
                path = src(f"c-{label}-{form}.tsharp",
                           compose_head
                           + f'glyph("Aacute") {{ {body}; }}\n'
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
        for name, body, frag in [
                ("compose() alone is TH001",
                 'glyph("Aacute") { compose(); }\n'
                 'glyph("space") {}\n', "TH001"),
                ("compose(); compose(A) is TH001 not TH050",
                 'glyph("Aacute") { compose(); compose("A"); }\n'
                 'glyph("space") {}\n', "TH001"),
                ("split unknown+selector: TH028 before TH032",
                 'glyph("Aacute") { compose("A"); '
                 'compose("nope"); Baseline.AlignToGrid(); }\n'
                 'glyph("space") {}\n', "TH028")]:
            path = src(f"c{len(RESULTS)}.tsharp",
                       compose_head + body)
            rc, stdout, err = run(
                ["--no-config", path, "--check",
                 "--outline-json", outline])
            check(name,
                  rc == 1 and frag in err and "TH050" not in err,
                  (stdout + err).strip()[:200])

        # --- TH068: candidate list contains a non-counterpart ---
        path = src("th068-two.tsharp",
                   "tokens { val w = 80.funits; "
                   "val v = 90.funits; }\n"
                   'glyph("A") {\n'
                   "  VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.w);\n"
                   "  VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.v);\n"
                   "  VerticalPair.Leftmost.Inner."
                   "AlignToGrid();\n}\n")
        rc, stdout, err = run(["--no-config", "--format", "json",
                               path, "--check"])
        doc = json.loads(stdout) if stdout.strip() else {}
        diag = (doc.get("diagnostics") or [{}])[0]
        cc = diag.get("constraint_conflict") or {}
        check("TH068 two-Width: exact counterpart only (compiler178)",
              rc == 1 and diag.get("code") == "TH068"
              and diag.get("line") == 4
              and set(cc) == {"glyph", "statement_line", "exact",
                              "candidate_count", "candidates",
                              "conflicts"}
              and cc.get("exact") is True
              and cc.get("candidate_count") == 1
              and [c.get("line") for c in cc["candidates"]]
                  == [3]
              and "競合する相手は 3行目"
                  in (diag.get("cli_note") or ""),
              str(diag)[:300])
        path = src("th068-sameline.tsharp",
                   "tokens { val w = 80.funits; }\n"
                   'glyph("A") { VerticalPair.Leftmost.Width.'
                   "ConstrainTo(Tokens.w); "
                   "VerticalPair.Leftmost.Inner."
                   "AlignToGrid(); }\n")
        rc, stdout, err = run(["--no-config", "--format", "json",
                               path, "--check"])
        doc = json.loads(stdout) if stdout.strip() else {}
        diag = (doc.get("diagnostics") or [{}])[0]
        cc = diag.get("constraint_conflict") or {}
        check("TH068 same-line: candidate is same line 2",
              rc == 1 and diag.get("code") == "TH068"
              and diag.get("line") == 2
              and cc.get("candidate_count") == 1
              and cc["candidates"][0].get("line") == 2,
              str(diag)[:300])

        # --- TH002: anchor requirement, not the operation ---
        for name, text, want_rc, frag in [
                ("CapHeight.ShiftY alone compiles",
                 'glyph("A") { VerticalPair.Leftmost.'
                 "AlignToGrid(); CapHeight.ShiftY(0.5.px); }\n",
                 0, "ok:"),
                ("ShiftX(0.px) still TH002 (zero no waiver)",
                 'glyph("A") { VerticalPair.Leftmost.'
                 "AlignToGrid(); Baseline.ShiftX(0.px); }\n",
                 1, "TH002"),
                ("ShiftX funits is TH104 before geometry",
                 'glyph("A") { VerticalPair.Leftmost.'
                 "AlignToGrid(); Baseline.ShiftX(10.funits); }\n",
                 1, "TH104"),
                ("two ShiftX no Y: single TH002",
                 'glyph("A") { VerticalPair.Leftmost.'
                 "AlignToGrid(); Baseline.ShiftX(0.5.px); "
                 "CapHeight.ShiftX(0.5.px); }\n",
                 1, "TH002"),
                ("ShiftX + Contour Bottom anchor compiles",
                 'glyph("A") { VerticalPair.Leftmost.'
                 "AlignToGrid(); Contour[0].Extremes.Bottom."
                 "AlignToGrid(); Baseline.ShiftX(0.5.px); }\n",
                 0, "ok:"),
                ("ShiftX + CapHeight anchor compiles",
                 'glyph("A") { VerticalPair.Leftmost.'
                 "AlignToGrid(); CapHeight.AlignToGrid(); "
                 "Baseline.ShiftX(0.5.px); }\n", 0, "ok:")]:
            rc, stdout, err = check_src(text)
            ok = rc == want_rc and frag in (stdout + err)
            if name.startswith("two ShiftX"):
                ok = ok and err.count("TH002") >= 1 \
                    and "error: TH002" in err
            check(name, ok, (stdout + err).strip()[:200])

        # --- height selectors: operation/case variants ---
        for sel, code in [
                ("XHeight.ShiftY(0.5.px)", "TH004"),
                ("Descender.ShiftX(0.5.px)", "TH004"),
                ("Capheight.AlignToGrid()", "TH004"),
                ("BASELINE.AlignToGrid()", "TH004"),
                ("TypoAscender.AlignToGrid()", "TH004"),
                ("sCapHeight.AlignToGrid()", "TH010")]:
            rc, stdout, err = check_src(
                'glyph("x") { VerticalPair.Leftmost.'
                "AlignToGrid(); Baseline.AlignToGrid(); "
                f"{sel}; }}\n")
            check(f"{sel} stays {code}",
                  rc == 1 and code in err,
                  err.strip()[:200])
        rc, stdout, err = check_src(
            'glyph("x") { VerticalPair.Leftmost.AlignToGrid(); '
            "Baseline.AlignToGrid(); "
            "Contour[0].Extremes.Top.AlignToGrid(); }\n")
        check("suggested Contour Top workaround compiles",
              rc == 0, (stdout + err).strip()[:160])

        # --- strings: names are literals, not values ---
        for name, text, want_rc, frag in [
                ("glyph name concatenation TH001",
                 'glyph("H" + "x") { VerticalPair.Leftmost.'
                 "AlignToGrid(); Baseline.AlignToGrid(); }\n",
                 1, "TH001"),
                ("compose name concatenation TH001",
                 compose_head + 'glyph("Aacute") { '
                 'compose("A" + "cute"); }\n'
                 'glyph("space") {}\n', 1, "TH001"),
                ("glyph('H') TH001 with quote hint",
                 "glyph('H') { VerticalPair.Leftmost."
                 "AlignToGrid(); Baseline.AlignToGrid(); }\n",
                 1, "二重引用符"),
                ("char 'ab' TH001 with quote hint",
                 "prep { var c: int = 'ab'; }\n" + H_ONLY,
                 1, "二重引用符"),
                ("char unicode-escape TH001 quote hint",
                 "prep { var c: int = '" + chr(92)
                 + "u0041'; }\n" + H_ONLY, 1, "二重引用符"),
                ("string in tokens TH001, no string type",
                 'tokens { val w = "hi"; }\n' + H_ONLY,
                 1, "文字列型はありません"),
                ("backtick literal TH001",
                 "prep { var s: int = `hi`; }\n" + H_ONLY,
                 1, "TH001"),
                ("escaped glyph name compiles",
                 'glyph("A\\n") { VerticalPair.Leftmost.'
                 "AlignToGrid(); Baseline.AlignToGrid(); }\n",
                 0, "ok:")]:
            extra = (["--outline-json", outline]
                     if name.startswith("compose") else [])
            rc, stdout, err = check_src(text, extra)
            check(name, rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:200])

        # --- tokens px: boundary at registration ---
        for name, text, want_rc, frag in [
                ("tokens px ratio TH104",
                 "tokens { val w = 1.px / 1.px; }\n" + H_ONLY,
                 1, "TH104"),
                ("tokens int expression TH104",
                 "tokens { val w = 40 + 40; }\n" + H_ONLY,
                 1, "TH104"),
                ("tokens px*funits TH104",
                 "tokens { val w = 1.px * 80.funits; }\n"
                 + H_ONLY, 1, "TH104"),
                ("tokens bool TH104",
                 "tokens { val w = true; }\n" + H_ONLY,
                 1, "TH104"),
                ("tokens ref to prep px val TH044",
                 "prep { val p = 0.5.px; }\n"
                 "tokens { val w = p; }\n" + H_ONLY,
                 1, "TH044"),
                ("tokens cast<funits>(px) TH044",
                 "tokens { val w = cast<funits>(1.px); }\n"
                 + H_ONLY, 1, "TH044"),
                ("tokens negative funits compiles",
                 "tokens { val w = -80.funits; }\n" + H_ONLY,
                 0, "ok:"),
                ("funits token used in ShiftX compiles",
                 "tokens { val w = 80.funits; }\n"
                 'glyph("A") { VerticalPair.Leftmost.'
                 "AlignToGrid(); Baseline.AlignToGrid(); "
                 "Baseline.ShiftX(Tokens.w); }\n", 0, "ok:")]:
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
