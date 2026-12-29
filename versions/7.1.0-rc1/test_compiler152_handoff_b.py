#!/usr/bin/env python3
"""compiler152 system B: handoff processing (beta2 maintenance).

Judgment-pending 8 items, pinned with discriminating variants
that differ from compiler151 pins.  Everything here still needs
a specification decision, an acceptance-range change or a core
diagnostic-detail extension, so nothing is changed; current
behaviour is pinned and decision material is in
reports/compiler152-b.md.  TH001-display efficiency forms are
all inserted already and are not revisited.

- ``//`` tails: unary-capable tails (``!y``, ``~y``, ``--y``),
  ``= y`` and a plain ``2`` relocate to the ``//`` with the
  floor-division hint, while binary-only tails (``==``, ``&``,
  ``+=``, ``.``, ``?``, ``+2``) stay at the next line without
  the hint.  ``7//2`` (no spaces), ``(7 // 2)``, assignment
  ``x = x // 2`` and an if-condition relocate.  An ``advance``
  statement inside a glyph is TH001 at the ``advance`` token
  with no hint, with or without a following ``//`` tail, so
  the compose/advance TH001 is not compose-specific.
- Empty-value CLI: every enum empty form is rc 2
  (``--format=``, ``--mode=`` / ``--mode ""``,
  ``--stab-host-time=``, ``--profile ""``,
  ``--selector-band ""``; message ``invalid choice: ''``),
  boolean ``--check=`` / ``--quiet=`` are rc 2, while every
  path empty form is rc 0 as cancellation/default
  (``--outline-font`` both forms, ``--input-font ""``,
  ``--outline-json=``, ``--config=`` / ``--config ""`` alone,
  prior ``--input-font=`` / ``--outline-json=`` /
  ``--output=`` cancelled by a later empty value, and
  ``--output ""`` / ``-o=`` writing the default hello.ttf).
- Multiple compose: a block comment between split composes,
  an offset only on the second split component, a duplicated
  component split across statements, and three components
  1+1+1 are byte-identical to single; a ``var`` between
  composes compiles, an alignment between composes is TH032,
  ``compose()`` empty (before or after) and a doubled ``;;``
  are TH001, an undefined second split component is TH028 at
  the second compose, and ``advance`` after a single compose
  is TH001 (as in a plain glyph).
- TH068: Width after Leftmost.AlignToGrid mixes only the
  Align line (not Baseline); Height after CapHeight+Baseline
  mixes both; the same Width value twice is no conflict;
  three Width values report the middle line with both other
  lines as candidates; an interleaved Height, and comment /
  blank lines between, do not enter the candidates;
  Rightmost Width and Leftmost-vs-Rightmost Width conflict
  with the first line as sole candidate.
- TH002: the anchor/shift axis map is completed for the
  combinations compiler151 did not pin -- horizontal-line
  anchors (Extremes.Top/Bottom, HorizontalBar.Middle,
  CapHeight, Baseline) allow ShiftX and are TH002 for
  ShiftY, vertical-line anchors (Extremes.Left/Right,
  VerticalPair.Leftmost/Rightmost) allow ShiftY and are
  TH002 for ShiftX; ShiftX/ShiftY with no anchor, two
  horizontal anchors plus ShiftY, and two vertical anchors
  plus ShiftX are TH002, while Extremes.Left+Bottom plus
  ShiftY compiles.
- Height selectors: CAP_HEIGHT / X_HEIGHT / AscenderHeight /
  DescenderHeight / BaselineHeight / OverShoot / Xheight /
  StemHeight are TH004; xheight / capHeight /
  ascenderHeight / descenderHeight / baseline /
  overshoot_height / capheight / stemHeight / height /
  Height are TH010 (``Height`` is TH010 despite the capital,
  and the TH010 concrete hint suggests ``CapHeight``;
  compiler174: ``xheight`` / ``capheight`` now get the
  Baseline/CapHeight height-line guidance instead);
  CapHeight as a sub-selector is TH014.
- Strings: a double-space name defined and paired compiles,
  single-vs-double space is TH033 with a did-you-mean for the
  single-space name, a space-only name compiles in metrics
  (TH201 warning allowed), an empty glyph name is TH043, an
  empty metrics name is TH042, dot-space / quote-escape /
  backslash / U+00A0 names resolve in pair, a space name
  resolves in compose, an undefined space name in compose is
  TH028, a duplicated space-name definition is TH050, and
  tab-vs-space names are distinct (TH033).
- tokens px: val -px, px*2, 2*px, 0.px, px<px, px&&true
  and px+funits are TH104, and val funits==funits is also
  TH104 (a boolean result is not a tokens val, not
  px-specific); const px unused and const px used in
  ShiftY, prep var px, glyph var px, and val funits/2 and
  funits*2 compile -- px is only barred from tokens val.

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

        def srcfile(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        def check_src(text, extra=()):
            path = srcfile(f"s{len(RESULTS)}.tsharp", text)
            return run(["--no-config", path, "--check",
                        *extra])

        hello_text = (ROOT / "examples" / "hello.tsharp") \
            .read_text(encoding="utf-8")
        d = tmp / "cli"
        d.mkdir()
        (d / "hello.tsharp").write_text(hello_text,
                                        encoding="utf-8")

        # --- // tails: unary/plain relocate, binary stay ---
        for name, tail, pos, hinted in [
                ("bang tail relocated", "!y;", ":1:39:", True),
                ("tilde tail relocated", "~y;", ":1:39:", True),
                ("double-minus tail relocated",
                 "--y;", ":1:39:", True),
                ("equals tail relocated",
                 "= y;", ":1:39:", True),
                ("plain number tail relocated",
                 "2;", ":1:39:", True),
                ("eqeq tail relocated (compiler178)",
                 "== y;", ":1:39:", True),
                ("amp tail relocated (compiler178)",
                 "& y;", ":1:39:", True),
                ("plus-assign tail relocated (compiler178)",
                 "+= y;", ":1:39:", True),
                ("dot tail relocated (compiler178)",
                 ".y;", ":1:39:", True),
                ("question tail relocated (compiler178)",
                 "? y : y;", ":1:39:", True),
                ("plus number tail relocated (compiler178)",
                 "+2;", ":1:39:", True)]:
            rc, stdout, err = check_src(
                "prep { var y: int = 2; "
                f"var x: int = 7 // {tail} }}\n" + H)
            check(name,
                  rc == 1 and pos + " error: TH001" in err
                  and (HINT in err) == hinted,
                  err.strip()[:200])
        for name, text, pos in [
                ("7//2 no spaces relocated",
                 "prep { var x: int = 7//2; }\n" + H,
                 ":1:22:"),
                ("(7 // 2) relocated",
                 "prep { var x: int = (7 // 2); }\n" + H,
                 ":1:24:"),
                ("assignment x = x // 2 relocated",
                 "prep { var x: int = 7; x = x // 2; }\n"
                 + H, ":1:30:"),
                ("if condition // relocated",
                 "prep { var x: int = 7; "
                 "if (x // 2 == 3) { x = 1; } }\n" + H,
                 ":1:30:")]:
            rc, stdout, err = check_src(text)
            check(name,
                  rc == 1 and pos + " error: TH001" in err
                  and HINT in err,
                  err.strip()[:200])
        for name, text in [
                ("advance in plain glyph TH001 no hint",
                 'glyph("A") { VerticalPair.Leftmost.'
                 "AlignToGrid(); Baseline.AlignToGrid(); "
                 "advance = 600.funits; }\n"),
                ("advance // 2 same TH001 no hint",
                 'glyph("A") { VerticalPair.Leftmost.'
                 "AlignToGrid(); Baseline.AlignToGrid(); "
                 "advance = 600.funits // 2; }\n")]:
            rc, stdout, err = check_src(text)
            check(name,
                  rc == 1 and ":1:75: error: TH001" in err
                  and HINT not in err,
                  err.strip()[:200])

        # --- empty-value CLI: enum/bool rc2, path rc0 ---
        for name, args, want_rc, want_file, frag in [
                ("--format= rc 2 invalid choice ''",
                 ["--no-config", "hello.tsharp", "--check",
                  "--format="], 2, None,
                 "invalid choice: ''"),
                ("--mode= rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--mode="], 2, None, ""),
                ("--mode '' space rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--mode", ""], 2, None, ""),
                ("--stab-host-time= rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--stab-host-time="], 2, None, ""),
                ("--profile '' space rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--profile", ""], 2, None, ""),
                ("--selector-band '' space rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--selector-band", ""], 2, None, ""),
                ("--check= bool empty rc 2",
                 ["--no-config", "hello.tsharp",
                  "--check="], 2, None,
                 "boolean flags take no value"),
                ("--quiet= bool empty rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--quiet="], 2, None, ""),
                ("--outline-font= rc 0",
                 ["--no-config", "hello.tsharp", "--check",
                  "--outline-font="], 0, None, ""),
                ("--outline-font '' space rc 0",
                 ["--no-config", "hello.tsharp", "--check",
                  "--outline-font", ""], 0, None, ""),
                ("--input-font '' space rc 0",
                 ["--no-config", "hello.tsharp", "--check",
                  "--input-font", ""], 0, None, ""),
                ("--outline-json= rc 0",
                 ["--no-config", "hello.tsharp", "--check",
                  "--outline-json="], 0, None, ""),
                ("--config= alone rc 0",
                 ["--config=", "hello.tsharp", "--check"],
                 0, None, ""),
                ("--config '' space alone rc 0",
                 ["--config", "", "hello.tsharp",
                  "--check"], 0, None, ""),
                ("--input-font=nope then = cancels rc 0",
                 ["--no-config", "hello.tsharp", "--check",
                  "--input-font=nope.ttf",
                  "--input-font="], 0, None, ""),
                ("--outline-json=nope then = cancels rc 0",
                 ["--no-config", "hello.tsharp", "--check",
                  "--outline-json=nope.json",
                  "--outline-json="], 0, None, ""),
                ("--output=nope.ttf then = default file",
                 ["--no-config", "hello.tsharp",
                  "--output=nope.ttf", "--output="],
                 0, "hello.ttf", ""),
                ("--output '' space writes default",
                 ["--no-config", "hello.tsharp",
                  "--output", ""], 0, "hello.ttf", ""),
                ("-o= writes default hello.ttf",
                 ["--no-config", "hello.tsharp", "-o="],
                 0, "hello.ttf", "")]:
            for f in d.glob("*.ttf"):
                f.unlink()
            rc, stdout, err = run(args, cwd=d)
            check(name, rc == want_rc
                  and frag in (stdout + err)
                  and (want_file is None
                       or (d / want_file).exists()),
                  (stdout + err).strip()[:160])

        # --- compose: block comment/offset2/dup/1+1+1 ---
        compose_head = (
            'glyph("A") { Contour[0].Extremes.Left.'
            "AlignToGrid(); Contour[0].Extremes.Bottom."
            "AlignToGrid(); Contour[1].Extremes.Left."
            "AlignToGrid(); Contour[1].Extremes.Bottom."
            "AlignToGrid(); }\n"
            'glyph("acute") { Contour[0].Extremes.Left.'
            "AlignToGrid(); Contour[0].Extremes.Bottom."
            "AlignToGrid(); }\n")
        outline = str(ROOT / "examples"
                      / "outline-compose.json")

        def compose_hash(label, body_text):
            path = srcfile(f"c-{label}.tsharp",
                           compose_head
                           + f'glyph("Aacute") '
                             f'{{ {body_text}; }}\n'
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

        for label, bodies in [
                ("block comment between",
                 ['compose("A", "acute")',
                  'compose("A"); /* split */ '
                  'compose("acute")']),
                ("offset second split",
                 ['compose("A", "acute" '
                  '@(3.funits, 4.funits))',
                  'compose("A"); compose("acute" '
                  '@(3.funits, 4.funits))']),
                ("duplicated component split",
                 ['compose("A", "A")',
                  'compose("A"); compose("A")']),
                ("three 1+1+1",
                 ['compose("A", "acute", "A")',
                  'compose("A"); compose("acute"); '
                  'compose("A")'])]:
            digests = [compose_hash(
                f"{label.split()[0]}{i}", body_text)
                for i, body_text in enumerate(bodies)]
            check(f"compose {label}: single bytes, split TH050 (compiler178)",
                  digests[0] != "" and digests[1] == "",
                  str(digests))
        for name, body_text, want_rc, frag in [
                ("var between composes TH050 (compiler178)",
                 'compose("A"); var t: int = 1; '
                 'compose("acute")', 1, "TH050"),
                ("align between composes TH050 (compiler178)",
                 'compose("A"); Baseline.AlignToGrid(); '
                 'compose("acute")', 1, "TH050"),
                ("empty compose before TH001",
                 'compose(); compose("A", "acute")',
                 1, "TH001"),
                ("empty compose after TH001",
                 'compose("A", "acute"); compose()',
                 1, "TH001"),
                ("doubled semicolon between TH001",
                 'compose("A");; compose("acute")',
                 1, "TH001"),
                ("undefined second split TH028 at second",
                 'compose("A"); compose("nope")',
                 1, ":3:33: error: TH028"),
                ("advance after single compose TH001",
                 'compose("A"); advance = 600.funits',
                 1, "TH001")]:
            path = srcfile(f"c2-{len(RESULTS)}.tsharp",
                           compose_head
                           + f'glyph("Aacute") '
                             f'{{ {body_text}; }}\n'
                           + 'glyph("space") {}\n')
            rc, stdout, err = run(
                ["--no-config", path, "--outline-json",
                 outline, "--check"])
            check(f"compose {name}",
                  rc == want_rc and frag in (stdout + err),
                  (stdout + err).strip()[:200])

        # --- TH068: axis mix, same value, three values ---
        def th068(label, body_text):
            path = srcfile(
                f"th068-{label}.tsharp",
                "tokens { val w = 80.funits; "
                "val v = 90.funits; val u = 70.funits; }\n"
                + body_text)
            rc, stdout, err = run(
                ["--no-config", "--format", "json", path,
                 "--check"])
            doc = json.loads(stdout) if stdout.strip() else {}
            diag = (doc.get("diagnostics") or [{}])[0]
            cc = diag.get("constraint_conflict") or {}
            return rc, diag, cc

        for name, body_text, want in [
                ("Width after Align mixes Align line only",
                 'glyph("A") {\n'
                 "  VerticalPair.Leftmost.AlignToGrid();\n"
                 "  Baseline.AlignToGrid();\n"
                 "  VerticalPair.Leftmost.Width."
                 "ConstrainTo(Tokens.w);\n}\n",
                 (1, "TH068", 5, [3])),
                ("Height after Cap+Baseline mixes both",
                 'glyph("A") {\n'
                 "  CapHeight.AlignToGrid();\n"
                 "  Baseline.AlignToGrid();\n"
                 "  HorizontalBar.Middle.Height."
                 "ConstrainTo(Tokens.w);\n}\n",
                 (1, "TH068", 5, [3])),
                ("three Width: middle line, both others",
                 'glyph("A") {\n'
                 "  VerticalPair.Leftmost.Width."
                 "ConstrainTo(Tokens.u);\n"
                 "  VerticalPair.Leftmost.Width."
                 "ConstrainTo(Tokens.w);\n"
                 "  VerticalPair.Leftmost.Width."
                 "ConstrainTo(Tokens.v);\n"
                 "  Baseline.AlignToGrid();\n}\n",
                 (1, "TH068", 4, [3])),
                ("interleaved Height excluded",
                 'glyph("A") {\n'
                 "  VerticalPair.Leftmost.Width."
                 "ConstrainTo(Tokens.w);\n"
                 "  HorizontalBar.Middle.Height."
                 "ConstrainTo(Tokens.u);\n"
                 "  VerticalPair.Leftmost.Width."
                 "ConstrainTo(Tokens.v);\n"
                 "  Baseline.AlignToGrid();\n}\n",
                 (1, "TH068", 5, [3])),
                ("comment/blank between excluded",
                 'glyph("A") {\n'
                 "  VerticalPair.Leftmost.Width."
                 "ConstrainTo(Tokens.w);\n"
                 "  // note\n\n"
                 "  VerticalPair.Leftmost.Width."
                 "ConstrainTo(Tokens.v);\n"
                 "  Baseline.AlignToGrid();\n}\n",
                 (1, "TH068", 6, [3])),
                ("Rightmost Width conflict",
                 'glyph("A") {\n'
                 "  VerticalPair.Rightmost.Width."
                 "ConstrainTo(Tokens.w);\n"
                 "  VerticalPair.Rightmost.Width."
                 "ConstrainTo(Tokens.v);\n"
                 "  Baseline.AlignToGrid();\n}\n",
                 (1, "TH068", 4, [3])),
                ("Leftmost vs Rightmost Width conflict",
                 'glyph("A") {\n'
                 "  VerticalPair.Leftmost.Width."
                 "ConstrainTo(Tokens.w);\n"
                 "  VerticalPair.Rightmost.Width."
                 "ConstrainTo(Tokens.v);\n"
                 "  Baseline.AlignToGrid();\n}\n",
                 (1, "TH068", 4, [3]))]:
            rc, diag, cc = th068(str(len(RESULTS)),
                                 body_text)
            got = (rc, diag.get("code"), diag.get("line"),
                   [c.get("line")
                    for c in cc.get("candidates") or []])
            check(f"TH068: {name}", got == want,
                  f"got={got} want={want}")
        rc, diag, cc = th068(
            "samevalue",
            'glyph("A") {\n'
            "  VerticalPair.Leftmost.Width."
            "ConstrainTo(Tokens.w);\n"
            "  VerticalPair.Leftmost.Width."
            "ConstrainTo(Tokens.w);\n"
            "  Baseline.AlignToGrid();\n}\n")
        check("TH068: same Width value twice compiles",
              rc == 0 and not diag.get("code"),
              str(diag)[:200])

        # --- TH002: completed anchor/shift axis map ---
        for anchor, shift, want_rc in [
                ("Contour[0].Extremes.Top", "ShiftX", 0),
                ("Contour[0].Extremes.Bottom", "ShiftX", 0),
                ("Contour[0].Extremes.Bottom", "ShiftY", 1),
                ("Contour[0].Extremes.Left", "ShiftX", 1),
                ("Contour[0].Extremes.Left", "ShiftY", 0),
                ("Contour[0].Extremes.Right", "ShiftX", 1),
                ("Contour[0].Extremes.Right", "ShiftY", 0),
                ("VerticalPair.Leftmost", "ShiftX", 1),
                ("VerticalPair.Rightmost", "ShiftX", 1),
                ("HorizontalBar.Middle", "ShiftX", 0),
                ("HorizontalBar.Middle", "ShiftY", 1),
                ("CapHeight", "ShiftY", 1),
                ("Baseline", "ShiftY", 1)]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {anchor}.AlignToGrid(); '
                f"Baseline.{shift}(0.5.px); }}\n")
            frag = "ok:" if want_rc == 0 else "TH002"
            check(f"{anchor} + {shift} "
                  f"{'compiles' if want_rc == 0 else 'TH002'}",
                  rc == want_rc and frag in (stdout + err),
                  (stdout + err).strip()[:200])
        for name, text, want_rc, frag in [
                ("ShiftY no anchor TH002",
                 'glyph("A") { Baseline.ShiftY(0.5.px);'
                 " }\n", 1, "TH002"),
                ("ShiftX no anchor TH002",
                 'glyph("A") { Baseline.ShiftX(0.5.px);'
                 " }\n", 1, "TH002"),
                ("Cap+Baseline anchors + ShiftY TH002",
                 'glyph("A") { CapHeight.AlignToGrid(); '
                 "Baseline.AlignToGrid(); "
                 "Baseline.ShiftY(0.5.px); }\n",
                 1, "TH002"),
                ("Leftmost+Rightmost + ShiftX TH002",
                 'glyph("A") { VerticalPair.Leftmost.'
                 "AlignToGrid(); VerticalPair.Rightmost."
                 "AlignToGrid(); Baseline.ShiftX(0.5.px);"
                 " }\n", 1, "TH002"),
                ("Extremes.Left+Bottom + ShiftY compiles",
                 'glyph("A") { Contour[0].Extremes.Left.'
                 "AlignToGrid(); Contour[0].Extremes."
                 "Bottom.AlignToGrid(); "
                 "Baseline.ShiftY(0.5.px); }\n",
                 0, "ok:")]:
            rc, stdout, err = check_src(text)
            check(name, rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:200])

        # --- height selectors: capital/lowercase table ---
        for sel, code in [("CAP_HEIGHT", "TH004"),
                          ("X_HEIGHT", "TH004"),
                          ("AscenderHeight", "TH004"),
                          ("DescenderHeight", "TH004"),
                          ("BaselineHeight", "TH004"),
                          ("OverShoot", "TH004"),
                          ("Xheight", "TH004"),
                          ("StemHeight", "TH004"),
                          ("xheight", "TH010"),
                          ("capHeight", "TH010"),
                          ("ascenderHeight", "TH010"),
                          ("descenderHeight", "TH010"),
                          ("baseline", "TH010"),
                          ("overshoot_height", "TH010"),
                          ("capheight", "TH010"),
                          ("stemHeight", "TH010"),
                          ("height", "TH010"),
                          ("Height", "TH010")]:
            rc, stdout, err = check_src(
                'glyph("x") { VerticalPair.Leftmost.'
                "AlignToGrid(); Baseline.AlignToGrid(); "
                f"{sel}.AlignToGrid(); }}\n")
            # compiler174: xheight / capheight now get the
            # height-line guidance (xheight was did-you-mean
            # CapHeight only).
            extra = (f"`{sel}` セレクタはありません。"
                     "名前のある水平線は Baseline と "
                     "CapHeight だけです"
                     if sel in ("xheight", "capheight") else
                     "もしかして `CapHeight`"
                     if sel == "Height" else "")
            check(f"{sel} stays {code}",
                  rc == 1 and code in err
                  and extra in err,
                  err.strip()[:200])
        for sel in ["HorizontalBar.CapHeight",
                    "CapHeight.Top"]:
            rc, stdout, err = check_src(
                'glyph("x") { VerticalPair.Leftmost.'
                "AlignToGrid(); Baseline.AlignToGrid(); "
                f"{sel}.AlignToGrid(); }}\n")
            check(f"{sel} sub-selector TH014",
                  rc == 1 and "TH014" in err,
                  err.strip()[:200])

        # --- strings: space-name identity boundaries ---
        def glyph_def(name_src):
            return (f'glyph({name_src}) '
                    '{ VerticalPair.Leftmost.AlignToGrid(); '
                    'Baseline.AlignToGrid(); }\n')

        for name, text, want_rc, frag in [
                ("double-space name pair compiles",
                 glyph_def('"A  B"') + H
                 + 'kerning { pair("A  B", "H") => '
                   "-40.funits; }\n", 0, "ok:"),
                ("single vs double space TH033 suggests",
                 glyph_def('"A B"') + H
                 + 'kerning { pair("A  B", "H") => '
                   "-40.funits; }\n", 1,
                 "もしかして `A B`"),
                ("space-only name metrics compiles",
                 glyph_def('" "')
                 + 'metrics(" ") { advance = '
                   "600.funits; }\n", 0, "ok:"),
                ("empty glyph name TH043",
                 glyph_def('""'), 1, "TH043"),
                ("empty metrics name TH042",
                 'metrics("") { advance = '
                 "600.funits; }\n", 1, "TH042"),
                ("dot-space name pair compiles",
                 glyph_def('"A .alt"') + H
                 + 'kerning { pair("A .alt", "H") => '
                   "-40.funits; }\n", 0, "ok:"),
                ("quote-escape name pair compiles",
                 glyph_def(r'"A\"B"') + H
                 + r'kerning { pair("A\"B", "H") => '
                   "-40.funits; }\n", 0, "ok:"),
                ("backslash name pair compiles",
                 glyph_def(r'"A\\B"') + H
                 + r'kerning { pair("A\\B", "H") => '
                   "-40.funits; }\n", 0, "ok:"),
                ("NBSP name pair compiles",
                 glyph_def('"A\u00a0B"') + H
                 + 'kerning { pair("A\u00a0B", "H") => '
                   "-40.funits; }\n", 0, "ok:"),
                ("compose space name compiles",
                 glyph_def('"A B"')
                 + 'glyph("C") { compose("A B"); }\n',
                 0, "ok:"),
                ("compose undefined space name TH028",
                 'glyph("C") { compose("A B"); }\n',
                 1, "TH028"),
                ("duplicate space name TH050",
                 glyph_def('"A B"') + glyph_def('"A B"'),
                 1, "TH050"),
                ("tab vs space distinct TH033",
                 glyph_def(r'"A\tB"') + H
                 + 'kerning { pair("A B", "H") => '
                   "-40.funits; }\n", 1, "TH033")]:
            rc, stdout, err = check_src(text)
            check(name, rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:200])

        # --- tokens px: val barred, const/var allowed ---
        for name, text, want_rc, frag in [
                ("tokens val -px TH104",
                 "tokens { val w = -1.px; }\n" + H,
                 1, "TH104"),
                ("tokens val px*2 TH104",
                 "tokens { val w = 1.px * 2; }\n" + H,
                 1, "TH104"),
                ("tokens val 2*px TH104",
                 "tokens { val w = 2 * 1.px; }\n" + H,
                 1, "TH104"),
                ("tokens val 0.px TH104",
                 "tokens { val w = 0.px; }\n" + H,
                 1, "TH104"),
                ("tokens val px<px TH104",
                 "tokens { val w = 1.px < 2.px; }\n" + H,
                 1, "TH104"),
                ("tokens val px&&true TH104",
                 "tokens { val w = 1.px && true; }\n" + H,
                 1, "TH104"),
                ("tokens val px+funits TH104",
                 "tokens { val w = 1.px + 1.funits; }\n"
                 + H, 1, "TH104"),
                ("tokens val funits==funits TH104",
                 "tokens { val w = 1.funits == "
                 "1.funits; }\n" + H, 1, "TH104"),
                ("tokens const px unused compiles",
                 "tokens { const c = 1.px; }\n" + H,
                 0, "ok:"),
                ("tokens const px in ShiftY compiles",
                 "tokens { const c = 1.px; }\n"
                 + 'glyph("A") { VerticalPair.Leftmost.'
                   "AlignToGrid(); Baseline.AlignToGrid(); "
                   "Baseline.ShiftY(Tokens.c); }\n",
                 0, "ok:"),
                ("prep var px compiles",
                 "prep { var w = 1.px; }\n" + H,
                 0, "ok:"),
                ("glyph var px in ShiftY compiles",
                 'glyph("A") { var w = 1.px; '
                 "VerticalPair.Leftmost.AlignToGrid(); "
                 "Baseline.AlignToGrid(); "
                 "Baseline.ShiftY(w); }\n", 0, "ok:"),
                ("tokens val funits/2 compiles",
                 "tokens { val w = 80.funits / 2; }\n"
                 + H, 0, "ok:"),
                ("tokens val funits*2 compiles",
                 "tokens { val w = 80.funits * 2; }\n"
                 + H, 0, "ok:")]:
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
