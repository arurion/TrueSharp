#!/usr/bin/env python3
"""compiler158 system B: handoff processing (beta2 maintenance).

The 8 judgment-pending items are re-measured with discriminating
variants that differ from the compiler157 pins, and 5 newly
measured display-friction families are fixed in diag_catalog.py
by concrete-advice additions only (diagnostic code, position and
accepted range unchanged):

- ``//`` tails: && || ** += -= *= == <, spaced ++, +y, string /
  char literals, y?1:2, a lone ; and else stay at the next line
  without the hint; --y, -y, spaced ! / ~, true, y[0], y.x,
  0x10, 1.5, null and (y+1) relocate to the ``//`` position
  with the hint.  Metrics advance, an assignment statement, a
  tokens const and an fpgm return relocate with the hint, a
  metrics binary tail does not, and a ShiftX argument relocates
  to the ``//`` position but gets no hint.
- Empty-value CLI: --stab-host-time empty / space-padded rc 2;
  --outline-font= cancels (rc 0); --format JSON / Json and
  --profile ' modify' rc 2 (no case folding / trimming), while
  --selector-band NONE / None / 0 and space-padded numbers are
  rc 0 and -1 / 100.5 rc 2; an empty --format is not rescued
  by a later valid one; abbreviated --form / --forma work;
  path cancel-then-set and set-then-cancel follow last-wins;
  --config '' cancels; an empty source is rc 2; --output ''
  without --check writes the default name.
- Split compose: negative offsets, the same component three
  times, a metrics block after, and a comment between split
  composes are all byte-identical to the single form, while
  duplicate metrics and duplicate kerning pairs are TH050.
- TH068: same-value Height x2 and HorizontalBar Align x2 are
  accepted; an unrelated Height between Widths is skipped but
  an unrelated Width between Heights is named; Align/Width/
  Align and Width/Align/WidthDiff name the Align; a Rightmost
  Width is named alongside the Leftmost pair; CapHeight /
  Baseline repeats are accepted; HorizontalBar Align vs Height
  conflict in both orders; three Widths report the second.
- TH002: a HorizontalBar anchor leaves both Baseline shifts
  accepted; Bottom anchor + Left ShiftX ok / ShiftY TH002;
  Right anchor + Top ShiftX TH002 / ShiftY ok; a zero
  perpendicular shift, both shifts on different selectors and
  unsafe(IgnoreDof) are accepted.
- Height selectors: xHeight (TH010) already gets the
  Baseline/CapHeight guidance (sCapHeight too since
  compiler174); sXHeight / cap_height / base_line (TH010)
  and BaselineLine / BaseLine /
  CapHeightPx / MidHeight / HalfHeight / DigitHeight (TH004)
  get did-you-mean only; OS2TypoAscender / WinAscender /
  WinDescender / HheaAscent / HheaDescent / Ascent / Descent /
  BASE_LINE / CAPHEIGHTLINE / TypoLine / WinLine / HheaLine /
  AscenderPx / Mean / FigureHeight / LowercaseHeight /
  UppercaseHeight (TH004) get neither.
- Glyph-name strings: an emoji name compiles; NBSP vs space,
  a trailing space and case h vs H are TH042 with did-you-mean
  (case also notes case sensitivity); 63 ASCII compiles, 64
  ASCII and 31/32 two-byte chars are TH043; a NUL literal is
  TH001; a \\u escape and single quotes are TH001 with their
  hints; exact combining duplicates are TH050 while
  precomposed + combining duplicates compile; fullwidth and
  ligature names do not match metrics (TH042, no suggestion).
- Tokens px: val px*2 / 2*px / px/2 / px+funits, metrics lsb
  px, compose offset px, ShiftX funits, prep funits=px /
  px=funits and kerning px / const px are TH104; cast<funits>
  of px in a tokens val is TH044; val funits*2 and kerning
  funits compile.

Display fixes pinned here (newly measured, all bare before):
glyph-internal advance_height / verticalAdvance / SideBearing /
LSBearing guide to the metrics block and unicode / codepoint
explain the name-derived mapping (prep advance_height does
not); metrics-internal advanceWidth / advance_width / left /
bearing / lsbearing / kern / height name the real fields;
bare Translate / Move / Offset / Set / GridAlign methods guide
to ShiftX/ShiftY / AlignToGrid; pixel / pixels / F26Dot6 /
number types name px / int; .pxs / .PX / .Funits / .FUnits /
.fun / .fu / .grid suffixes name .funits and .px.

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

        # --- judgment: // tails, new discriminators ---
        for name, tail, pos, hinted in [
                ("and tail relocated (compiler178)", "&& y;",
                 ":1:39:", True),
                ("or tail relocated (compiler178)", "|| y;",
                 ":1:39:", True),
                ("power tail relocated (compiler178)", "** y;",
                 ":1:39:", True),
                ("plus-assign tail relocated (compiler178)", "+= y;",
                 ":1:39:", True),
                ("minus-assign tail relocated (compiler178)", "-= y;",
                 ":1:39:", True),
                ("mul-assign tail relocated (compiler178)", "*= y;",
                 ":1:39:", True),
                ("eq tail relocated (compiler178)", "== y;",
                 ":1:39:", True),
                ("lt tail relocated (compiler178)", "< y;",
                 ":1:39:", True),
                ("spaced prefix inc relocated (compiler178)", "++ y;",
                 ":1:39:", True),
                ("unary plus tail relocated (compiler178)", "+y;",
                 ":1:39:", True),
                ("string tail relocated (compiler178)", '"s";',
                 ":1:39:", True),
                ("char tail relocated (compiler178)", "'c';",
                 ":1:39:", True),
                ("ternary expr tail relocated (compiler178)", "y?1:2;",
                 ":1:39:", True),
                ("lone semicolon relocated (compiler178)", ";",
                 ":1:39:", True),
                ("else tail relocated (compiler178)", "else y;",
                 ":1:39:", True),
                ("prefix dec tail relocated", "--y;",
                 ":1:39:", True),
                ("unary minus tail relocated", "-y;",
                 ":1:39:", True),
                ("spaced relocated (compiler178)", "! y;",
                 ":1:39:", True),
                ("spaced bitrelocated (compiler178)", "~ y;",
                 ":1:39:", True),
                ("true tail relocated", "true;",
                 ":1:39:", True),
                ("index tail relocated", "y[0];",
                 ":1:39:", True),
                ("member tail relocated", "y.x;",
                 ":1:39:", True),
                ("hex tail relocated", "0x10;",
                 ":1:39:", True),
                ("float tail relocated", "1.5;",
                 ":1:39:", True),
                ("null tail relocated", "null;",
                 ":1:39:", True),
                ("paren arith relocated", "(y+1);",
                 ":1:39:", True)]:
            rc, stdout, err = check_src(
                "prep { var y: int = 2; "
                f"var x: int = 7 // {tail} }}\n" + H)
            check(f"// {name}",
                  rc == 1 and pos + " error: TH001" in err
                  and (HINT in err) == hinted,
                  err.strip()[:200])
        for name, text, pos, hinted in [
                ("metrics advance relocated",
                 'metrics("H") { advance = 600 // 2; }\n'
                 + H, ":1:30:", True),
                ("metrics binary tail relocated (compiler178)",
                 'metrics("H") { advance = 600 // %= 2; }\n'
                 + H, ":1:30:", True),
                ("ShiftX arg relocated+hinted (compiler178)",
                 'glyph("A") { Baseline.ShiftX(1.px // 2); '
                 "VerticalPair.Leftmost.AlignToGrid(); }\n",
                 ":1:35:", True),
                ("assignment stmt relocated",
                 "prep { var y: int = 2; var x: int = 0; "
                 "x = 7 // 2; }\n" + H, ":1:46:", True),
                ("tokens const relocated",
                 "tokens { const a = 7 // 2; }\n" + H,
                 ":1:22:", True),
                ("fpgm return relocated",
                 "fpgm { fn f() -> int { return 7 // 2; } "
                 "}\n" + H, ":1:33:", True)]:
            rc, stdout, err = check_src(text)
            check(f"// {name}",
                  rc == 1 and pos + " error: TH001" in err
                  and (HINT in err) == hinted,
                  err.strip()[:200])

        # --- judgment: empty / whitespace CLI values ---
        base = ["--no-config", "hello.tsharp", "--check"]
        for name, args, want_rc in [
                ("--stab-host-time= rc 2",
                 base + ["--stab-host-time="], 2),
                ("--stab-host-time ' forbid' rc 2",
                 base + ["--stab-host-time", " forbid"], 2),
                ("--outline-font= cancels rc 0",
                 base + ["--outline-font="], 0),
                ("--format JSON rc 2",
                 base + ["--format", "JSON"], 2),
                ("--format Json rc 2",
                 base + ["--format", "Json"], 2),
                ("--profile ' modify' rc 2",
                 base + ["--profile", " modify"], 2),
                ("--selector-band NONE rc 0",
                 base + ["--selector-band", "NONE"], 0),
                ("--selector-band None rc 0",
                 base + ["--selector-band", "None"], 0),
                ("--selector-band 0 rc 0",
                 base + ["--selector-band", "0"], 0),
                ("--selector-band -1 rc 2",
                 base + ["--selector-band", "-1"], 2),
                ("--selector-band ' 100' rc 0",
                 base + ["--selector-band", " 100"], 0),
                ("--selector-band '100 ' rc 0",
                 base + ["--selector-band", "100 "], 0),
                ("--selector-band 100.5 rc 2",
                 base + ["--selector-band", "100.5"], 2),
                ("--format=json then --format= rc 2",
                 base + ["--format=json", "--format="], 2),
                ("--format= then --format=json rc 2",
                 base + ["--format=", "--format=json"], 2),
                ("abbrev --form json rc 0",
                 base + ["--form", "json"], 0),
                ("abbrev --forma=json rc 0",
                 base + ["--forma=json"], 0),
                ("output cancel then set rc 0",
                 base + ["--output=", "-o", "x.ttf"], 0),
                ("input-font cancel then bogus rc 2",
                 base + ["--input-font=",
                         "--input-font", "nope.ttf"], 2),
                ("--config '' cancels rc 0",
                 ["--config", "", "hello.tsharp",
                  "--check"], 0),
                ("empty source rc 2",
                 ["--no-config", "", "--check"], 2),
                ("tab source rc 2",
                 ["--no-config", "\t", "--check"], 2)]:
            rc, stdout, err = run(args, cwd=d)
            check(f"empty CLI {name}", rc == want_rc,
                  (stdout + err).strip()[:160])
        rc, stdout, err = run(
            ["--no-config", "hello.tsharp", "--output", ""],
            cwd=d)
        check("empty CLI --output '' writes default name",
              rc == 0 and (d / "hello.ttf").exists(),
              (stdout + err).strip()[:160])

        # --- judgment: split compose identity / contrast ---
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

        def compose_hash(label, body_text, extra=""):
            path = srcfile(
                f"c-{label}.tsharp",
                compose_head
                + f'glyph("Aacute") {{ {body_text}; }}\n'
                + 'glyph("space") {}\n' + extra)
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

        single_neg = compose_hash(
            "singleneg",
            'compose("A" @(-10.funits, -20.funits), '
            '"acute" @(400.funits, 1550.funits))')
        split_neg = compose_hash(
            "splitneg",
            'compose("A" @(-10.funits, -20.funits)); '
            'compose("acute" @(400.funits, 1550.funits))')
        check("compose negative offsets split: single bytes, split TH050 (compiler178)",
              single_neg != "" and split_neg == "",
              f"{single_neg[:16]} {split_neg[:16]}")
        triple = compose_hash(
            "triple", 'compose("acute", "acute", "acute")')
        triple_split = compose_hash(
            "triplesplit",
            'compose("acute"); compose("acute"); '
            'compose("acute")')
        check("compose same component x3 split: single bytes, split TH050 (compiler178)",
              triple != "" and triple_split == "",
              f"{triple[:16]} {triple_split[:16]}")
        metrics_extra = ('metrics("Aacute") '
                         "{ advance = 700.funits; }\n")
        single_m = compose_hash(
            "singlemetrics", 'compose("A", "acute")',
            metrics_extra)
        split_m = compose_hash(
            "splitmetrics",
            'compose("A"); compose("acute")',
            metrics_extra)
        check("compose split with metrics after: single bytes, split TH050 (compiler178)",
              single_m != "" and split_m == "",
              f"{single_m[:16]} {split_m[:16]}")
        comment_split = compose_hash(
            "commentsplit",
            'compose("A"); /* x */ compose("acute")')
        single_plain = compose_hash(
            "singleplain", 'compose("A", "acute")')
        check("compose comment between split: single bytes, split TH050 (compiler178)",
              single_plain != "" and comment_split == "",
              f"{comment_split[:16]} {single_plain[:16]}")
        for name, text in [
                ("duplicate metrics TH050",
                 H + 'metrics("H") { advance = 1.funits; }\n'
                 'metrics("H") { advance = 2.funits; }\n'),
                ("duplicate kerning pair TH050",
                 H + 'glyph("A") { VerticalPair.Leftmost.'
                 "AlignToGrid(); Baseline.AlignToGrid(); }\n"
                 'kerning { pair("H", "A") => -40.funits; '
                 'pair("H", "A") => -30.funits; }\n')]:
            rc, stdout, err = check_src(text)
            check(f"compose contrast {name}",
                  rc == 1 and "TH050" in err,
                  err.strip()[:200])

        # --- judgment: TH068 exactness / contamination ---
        def th068(label, body_text):
            path = srcfile(
                f"th068-{label}.tsharp",
                "tokens { val w = 80.funits; "
                "val v = 90.funits; }\n" + body_text)
            rc, stdout, err = run(
                ["--no-config", "--format", "json", path,
                 "--check"])
            doc = json.loads(stdout) if stdout.strip() else {}
            diags = doc.get("diagnostics") or []
            diag = diags[0] if diags else {}
            cc = diag.get("constraint_conflict") or {}
            return (rc, diag.get("code"), diag.get("line"),
                    [c.get("line")
                     for c in cc.get("candidates") or []])

        w = ("  VerticalPair.Leftmost.Width."
             "ConstrainTo(Tokens.w);\n")
        wv = ("  VerticalPair.Leftmost.Width."
              "ConstrainTo(Tokens.v);\n")
        al = "  VerticalPair.Leftmost.AlignToGrid();\n"
        bl = "  Baseline.AlignToGrid();\n"
        ht = ("  HorizontalBar.Middle.Height."
              "ConstrainTo(Tokens.w);\n")
        hv = ("  HorizontalBar.Middle.Height."
              "ConstrainTo(Tokens.v);\n")
        ha = "  HorizontalBar.Middle.AlignToGrid();\n"
        cap = "  CapHeight.AlignToGrid();\n"
        rw = ("  VerticalPair.Rightmost.Width."
              "ConstrainTo(Tokens.w);\n")
        for name, lines, want in [
                ("Height same value x2 accepted",
                 [ht, ht, al], (0, None, None, [])),
                ("HAlign x2 accepted",
                 [ha, ha, al], (0, None, None, [])),
                ("Width/Height/WidthDiff: Height skipped",
                 [w, ht, wv, bl], (1, "TH068", 5, [3])),
                ("Height/Width/HeightDiff: Width named",
                 [ht, w, hv, bl], (1, "TH068", 5, [3])),
                ("Align/Width/Align: Width + 2nd Align",
                 [al, w, al, bl], (1, "TH068", 4, [3])),
                ("Rightmost+Leftmost then WidthDiff",
                 [rw, w, wv, bl], (1, "TH068", 5, [3])),
                ("Cap/Baseline/Cap accepted",
                 [cap, bl, cap, al], (0, None, None, [])),
                ("Baseline/Cap x2 accepted",
                 [bl, cap, bl, cap, al],
                 (0, None, None, [])),
                ("HAlign/HeightDiff: exact pair",
                 [ha, hv, al], (1, "TH068", 4, [3])),
                ("Height/HAlign: exact pair",
                 [ht, ha, al], (1, "TH068", 4, [3])),
                ("Width/Align/WidthDiff: Align named",
                 [w, al, wv, bl], (1, "TH068", 4, [3])),
                ("three Widths report second",
                 [w, wv, w, bl], (1, "TH068", 4, [3]))]:
            got = th068(str(len(RESULTS)),
                        'glyph("A") {\n' + "".join(lines)
                        + "}\n")
            check(f"TH068: {name}", got == want,
                  f"got={got} want={want}")

        # --- judgment: TH002 axis map, new anchor pairs ---
        for name, body_text, want_rc, frag in [
                ("HBar anchor + Baseline ShiftY ok",
                 "HorizontalBar.Middle.AlignToGrid(); "
                 "Baseline.ShiftY(0.5.px); "
                 "VerticalPair.Leftmost.AlignToGrid();",
                 0, "ok:"),
                ("HBar anchor + Baseline ShiftX ok",
                 "HorizontalBar.Middle.AlignToGrid(); "
                 "Baseline.ShiftX(0.5.px); "
                 "VerticalPair.Leftmost.AlignToGrid();",
                 0, "ok:"),
                ("Bottom anchor + Left ShiftX ok",
                 "Contour[0].Extremes.Bottom.AlignToGrid(); "
                 "Contour[0].Extremes.Left.ShiftX(0.5.px);",
                 0, "ok:"),
                ("Bottom anchor + Left ShiftY TH002",
                 "Contour[0].Extremes.Bottom.AlignToGrid(); "
                 "Contour[0].Extremes.Left.ShiftY(0.5.px);",
                 1, "TH002"),
                ("Right anchor + Top ShiftX TH002",
                 "Contour[0].Extremes.Right.AlignToGrid(); "
                 "Contour[0].Extremes.Top.ShiftX(0.5.px);",
                 1, "TH002"),
                ("Right anchor + Top ShiftY ok",
                 "Contour[0].Extremes.Right.AlignToGrid(); "
                 "Contour[0].Extremes.Top.ShiftY(0.5.px);",
                 0, "ok:"),
                ("zero perpendicular shift ok",
                 "Baseline.AlignToGrid(); "
                 "CapHeight.ShiftY(0.px); "
                 "VerticalPair.Leftmost.AlignToGrid();",
                 0, "ok:"),
                ("both shifts different selectors ok",
                 "Baseline.AlignToGrid(); "
                 "CapHeight.ShiftY(0.5.px); "
                 "Baseline.ShiftX(0.5.px); "
                 "VerticalPair.Leftmost.AlignToGrid();",
                 0, "ok:"),
                ("unsafe IgnoreDof perpendicular ok",
                 "unsafe(IgnoreDof) { "
                 "Baseline.AlignToGrid(); "
                 "CapHeight.ShiftY(0.5.px); "
                 "VerticalPair.Leftmost.AlignToGrid(); }",
                 0, "ok:")]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {body_text} }}\n')
            check(f"TH002 {name}",
                  rc == want_rc and frag in (stdout + err),
                  (stdout + err).strip()[:200])

        # --- judgment: height selector names, new forms ---
        rc, stdout, err = check_src(
            'glyph("A") { xHeight.AlignToGrid(); }\n')
        check("height xHeight TH010 names Baseline/CapHeight",
              rc == 1 and "TH010" in err
              and "Baseline と CapHeight だけ" in err,
              err.strip()[:200])
        # compiler174: sCapHeight now gets the height-line
        # guidance (was: did-you-mean only).
        for sel in ["sCapHeight"]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"height {sel} guidance present",
                  rc == 1 and "TH010" in err
                  and f"`{sel}` セレクタはありません" in err
                  and "名前のある水平線は Baseline と "
                      "CapHeight だけです" in err
                  and "Contour[i].Extremes.Top" in err,
                  err.strip()[:200])
        for sel, code, sug in [
                ("cap_height", "TH010", "CapHeight"),
                ("base_line", "TH010", "Baseline"),
                ("BaselineLine", "TH004", "Baseline"),
                ("CapHeightPx", "TH004", "CapHeight"),
                ("MidHeight", "TH004", "CapHeight"),
                ("HalfHeight", "TH004", "CapHeight"),
                ("DigitHeight", "TH004", "CapHeight")]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"height {sel} did-you-mean {sug} only",
                  rc == 1 and code in err
                  and f"もしかして `{sug}` ですか" in err
                  and "Baseline と CapHeight だけ" not in err,
                  err.strip()[:200])
        # compiler175: sXHeight / BaseLine now get the
        # height-line guidance (was: did-you-mean only).
        for sel, code in [("sXHeight", "TH010"),
                          ("BaseLine", "TH004")]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"height {sel} guidance present",
                  rc == 1 and code in err
                  and f"`{sel}` セレクタはありません" in err
                  and "Baseline と CapHeight だけ" in err,
                  err.strip()[:200])
        for sel in ["OS2TypoAscender", "WinAscender",
                    "WinDescender", "HheaAscent",
                    "HheaDescent", "Ascent", "Descent",
                    "CAPHEIGHTLINE", "TypoLine",
                    "WinLine", "HheaLine", "AscenderPx",
                    "Mean", "FigureHeight", "LowercaseHeight",
                    "UppercaseHeight"]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"height {sel} no height guidance",
                  rc == 1 and "TH004" in err
                  and "Baseline と CapHeight だけ" not in err
                  and "もしかして" not in err,
                  err.strip()[:200])
        # compiler171: BASE_LINE now gets the height guidance
        # (display-friction fix, acceptance unchanged).
        rc, stdout, err = check_src(
            'glyph("A") { BASE_LINE.AlignToGrid(); }\n')
        check("height BASE_LINE height guidance (compiler171)",
              rc == 1 and "TH004" in err
              and "Baseline と CapHeight だけ" in err,
              err.strip()[:200])

        # --- judgment: glyph-name strings, new forms ---
        def glyph_def(name_src):
            return (f'glyph({name_src}) '
                    '{ VerticalPair.Leftmost.AlignToGrid(); '
                    'Baseline.AlignToGrid(); }\n')

        for name, text, want_rc, frag in [
                ("emoji name compiles",
                 glyph_def('"\U0001F600"'), 0, "ok:"),
                ("NBSP vs space metrics TH042 suggestion",
                 glyph_def('"H\u00a0x"')
                 + 'metrics("H x") '
                   '{ advance = 1.funits; }\n',
                 1, "もしかして"),
                ("trailing space metrics TH042 suggestion",
                 glyph_def('"H"')
                 + 'metrics("H ") '
                   '{ advance = 1.funits; }\n',
                 1, "もしかして `H` ですか"),
                ("case h vs H metrics TH042 case note",
                 glyph_def('"H"')
                 + 'metrics("h") '
                   '{ advance = 1.funits; }\n',
                 1, "大文字・小文字は区別されます"),
                ("63 ASCII name compiles",
                 glyph_def('"' + "A" * 63 + '"'), 0, "ok:"),
                ("64 ASCII name TH043",
                 glyph_def('"' + "A" * 64 + '"'), 1, "TH043"),
                ("31 two-byte chars TH043",
                 glyph_def('"' + "é" * 31 + '"'), 1, "TH043"),
                ("32 two-byte chars TH043",
                 glyph_def('"' + "é" * 32 + '"'), 1, "TH043"),
                ("NUL literal name TH001",
                 glyph_def('"H\x00x"'), 1, "TH001"),
                ("unicode escape TH001 with hint",
                 glyph_def(r'"H\u0041"'),
                 1, "\\uXXXX 形式のエスケープはありません"),
                ("single-quote name TH001 with hint",
                 glyph_def("'H'"), 1, "二重引用符"),
                ("duplicate exact combining TH050",
                 glyph_def('"cafe\u0301"')
                 + glyph_def('"cafe\u0301"'), 1, "TH050"),
                ("precomposed + combining duplicate ok",
                 glyph_def('"café"')
                 + glyph_def('"cafe\u0301"'), 0, "ok:"),
                ("fullwidth metrics TH042",
                 glyph_def('"H"')
                 + 'metrics("Ｈ") '
                   '{ advance = 1.funits; }\n',
                 1, "TH042"),
                ("ligature vs fi metrics TH042",
                 glyph_def('"ﬁ"')
                 + 'metrics("fi") '
                   '{ advance = 1.funits; }\n',
                 1, "TH042")]:
            rc, stdout, err = check_src(text)
            check(f"strings {name}",
                  rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:200])

        # --- judgment: tokens px forms, new ---
        a_glyph = ('glyph("A") { VerticalPair.Leftmost.'
                   "AlignToGrid(); Baseline.AlignToGrid(); }\n")
        for name, text, want_rc, frag in [
                ("tokens val px*2 TH104",
                 "tokens { val a = 1.px * 2; }\n" + H,
                 1, "TH104"),
                ("tokens val 2*px TH104",
                 "tokens { val a = 2 * 1.px; }\n" + H,
                 1, "TH104"),
                ("tokens val px/2 TH104",
                 "tokens { val a = 2.px / 2; }\n" + H,
                 1, "TH104"),
                ("tokens val px+funits TH104",
                 "tokens { val a = 1.px + 1.funits; }\n" + H,
                 1, "TH104"),
                ("tokens val cast px TH044",
                 "tokens { val a = cast<funits>(1.px); }\n"
                 + H, 1, "TH044"),
                ("metrics lsb px TH104",
                 H + 'metrics("H") { lsb = 1.px; }\n',
                 1, "TH104"),
                ("compose offset px TH104",
                 H + 'glyph("A") { compose("H" '
                     "@(1.px, 0.funits)); }\n",
                 1, "TH104"),
                ("ShiftX funits TH104",
                 'glyph("A") { VerticalPair.Leftmost.'
                 "AlignToGrid(); "
                 "Baseline.ShiftX(10.funits); }\n",
                 1, "TH104"),
                ("prep funits = px TH104",
                 "prep { var x: funits = 1.px; }\n" + H,
                 1, "TH104"),
                ("prep px = funits TH104",
                 "prep { var x: px = 1.funits; }\n" + H,
                 1, "TH104"),
                ("kerning px TH104",
                 H + a_glyph
                 + 'kerning { pair("H", "A") => -1.px; }\n',
                 1, "TH104"),
                ("kerning const px TH104",
                 "tokens { const c = 1.px; }\n" + H + a_glyph
                 + 'kerning { pair("H", "A") '
                   "=> Tokens.c; }\n",
                 1, "TH104"),
                ("tokens val funits*2 compiles",
                 "tokens { val a = 1.funits * 2; }\n" + H,
                 0, "ok:"),
                ("kerning funits compiles",
                 H + a_glyph
                 + 'kerning { pair("H", "A") '
                   "=> -40.funits; }\n",
                 0, "ok:")]:
            rc, stdout, err = check_src(text)
            check(name, rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:200])

        # --- display fixes (newly measured families) ---
        for word in ["advance_height", "verticalAdvance",
                     "SideBearing", "LSBearing"]:
            rc, stdout, err = check_src(
                'glyph("A") { VerticalPair.Leftmost.'
                "AlignToGrid(); Baseline.AlignToGrid(); "
                f"{word} = 600.funits; }}\n")
            check(f"display: glyph {word} TH010 metrics "
                  "guidance",
                  rc == 1 and "TH010" in err
                  and "metrics(" in err
                  and "advance = 600.funits" in err,
                  err.strip()[:200])
        for word in ["unicode", "codepoint"]:
            rc, stdout, err = check_src(
                'glyph("A") { VerticalPair.Leftmost.'
                "AlignToGrid(); Baseline.AlignToGrid(); "
                f"{word} = 65; }}\n")
            check(f"display: glyph {word} TH010 name "
                  "mapping guidance",
                  rc == 1 and "TH010" in err
                  and "post 名" in err,
                  err.strip()[:200])
        rc, stdout, err = check_src(
            "prep { advance_height = 1; }\n" + H)
        check("display: prep advance_height no metrics "
              "guidance",
              rc == 1 and "TH010" in err
              and "metrics(" not in err,
              err.strip()[:200])
        for field, frag in [
                ("advanceWidth", "advance です"),
                ("advance_width", "advance です"),
                ("left", "lsb / rsb"),
                ("bearing", "lsb / rsb"),
                ("lsbearing", "lsb / rsb"),
                ("kern", "kerning ブロック"),
                ("height", "height の項目はありません")]:
            rc, stdout, err = check_src(
                H + f'metrics("H") {{ {field} = '
                    "600.funits; }\n")
            check(f"display: metrics {field} TH001 field "
                  "guidance",
                  rc == 1 and "TH001" in err and frag in err,
                  err.strip()[:200])
        for meth, frag in [
                ("Translate", "ShiftX(...)"),
                ("Move", "ShiftX(...)"),
                ("Offset", "ShiftX(...)"),
                ("Set", "AlignToGrid()"),
                ("GridAlign", "AlignToGrid()")]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ Baseline.{meth}(0.5.px); '
                "VerticalPair.Leftmost.AlignToGrid(); }\n")
            check(f"display: method {meth} TH014 guidance",
                  rc == 1 and "TH014" in err and frag in err,
                  err.strip()[:200])
        for ty, frag in [("pixel", "px 型です"),
                         ("pixels", "px 型です"),
                         ("F26Dot6", "px 型です"),
                         ("number", "計算は int")]:
            rc, stdout, err = check_src(
                f"prep {{ var x: {ty} = 1; }}\n" + H)
            check(f"display: type {ty} TH051 guidance",
                  rc == 1 and "TH051" in err and frag in err,
                  err.strip()[:200])
        for suf in ["pxs", "PX", "Funits", "FUnits", "fun",
                    "fu", "grid"]:
            rc, stdout, err = check_src(
                f"prep {{ var x = 1.{suf}; }}\n" + H)
            check(f"display: suffix .{suf} TH059 guidance",
                  rc == 1 and "TH059" in err
                  and "単位サフィックス" in err
                  and ".funits" in err and ".px" in err,
                  err.strip()[:200])
        rc, stdout, err = check_src(
            "prep { var a: px = 1.px; "
            "var b: funits = 1.funits; }\n" + H)
        check("display: real px/funits types compile",
              rc == 0 and "ok:" in stdout,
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
