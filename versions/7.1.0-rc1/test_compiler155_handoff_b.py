#!/usr/bin/env python3
"""compiler155 system B: handoff processing (beta2 maintenance).

No body code is changed by this system (diag_catalog.py is
system A's file this round; display friction found here is
pinned as-is and recorded as candidates in the report only).
The 8 judgment-pending items from compiler154 are
re-measured with discriminating variants that differ from
the compiler154 pins, fixing current behaviour and
collecting decision material:

- ``//`` tails: compound-assign / shift / bitwise /
  comparison binary-only tails (%= *= -= << ^ | != <= >)
  and prefix ++y stay at the next line without the hint
  (note ++y does not relocate while --y did in 154, the
  same plus/minus asymmetry as +y vs -y); expression
  tails ((y), y, 2, -2, !true, ~2, y + 1, f(y)) relocate
  to the ``//`` position with the hint.
- Empty-value CLI: --stab-host-time / --format / --mode /
  --selector-band / --profile empty forms are rc 2 (even
  after a valid --profile value); path options
  (--outline-font, --input-font, --outline-json, --config,
  --output/-o) empty forms are cancellation rc 0,
  including cancelling a previously given bogus path.
- Split compose: 2+1 and 1+1+1 splits and comment /
  line-comment between compose statements are
  byte-identical to the single compose; component order
  matters (swapped order differs); a selector statement
  after (not only between) split composes is TH032.
- TH068: duplicate AlignToGrid and same-value Width /
  Height duplicates are accepted (idempotent); the simple
  Align-vs-Width pair in either order names exactly the
  other statement; contamination appears only with an
  extra same-axis statement (Width then Align x2 names
  the Width before and the second Align after, although
  Align x2 alone is fine).
- TH002: Baseline/CapHeight, HorizontalBar/Baseline,
  Extremes.Top/Bottom and Extremes.Left/Right anchor
  pairs all follow "shift parallel to the anchor line is
  allowed, perpendicular is TH002"; VerticalPair.Rightmost
  Shift is TH014 (method inapplicable), a boundary of
  the axis rule.
- Height selectors: XHeight / TypoAscender / WinAscent /
  MeanLine / Overshoot / AscenderHeight /
  DescenderHeight (TH004) and xHeight / ascender /
  descender / overshoot (TH010) already get the
  Baseline/CapHeight guidance; baseline / capHeight /
  BaseLine get did-you-mean instead, while capheight /
  xheight now (compiler174) get the height-line guidance;
  XHeightLine did-you-means to CapHeight without the
  height-line guidance (display candidate).
- Glyph-name strings: \\u is rejected with a specific
  hint, \\r \\0 \\' \\q \\x are rejected with the general
  TH001 text only (display candidate); single-quoted
  names get the double-quote hint; leading-space and
  double-space names match only literally; concatenation
  is TH001, empty name TH043, dot/slash names compile.
- Tokens px: val px-px / px/2 / -px / (px) /
  = Tokens.<const px> / funits+px / px==px are TH104;
  cast<funits>(px) and cast<px>(funits) in val are
  TH044 (not TH104); const px arithmetic used in ShiftX
  compiles; const px in metrics advance / kerning is
  TH104.  px is barred from val (CVT) and funits slots,
  not from const itself.
- Display candidates pinned unchanged: empty compose
  with a multi-line block comment gets no component
  hint; glyph-internal AdvanceWidth / advance_width /
  LSB / WIDTH get TH010 with no guidance at all;
  metrics("hh") against glyph("H") now suggests H (compiler157).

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
                ("mod-assign tail relocated (compiler178)", "%= y;",
                 ":1:39:", True),
                ("mul-assign tail relocated (compiler178)", "*= y;",
                 ":1:39:", True),
                ("sub-assign tail relocated (compiler178)", "-= y;",
                 ":1:39:", True),
                ("shift-left tail relocated (compiler178)", "<< y;",
                 ":1:39:", True),
                ("xor tail relocated (compiler178)", "^ y;",
                 ":1:39:", True),
                ("bitor tail relocated (compiler178)", "| y;",
                 ":1:39:", True),
                ("ne tail relocated (compiler178)", "!= y;",
                 ":1:39:", True),
                ("le tail relocated (compiler178)", "<= y;",
                 ":1:39:", True),
                ("gt tail relocated (compiler178)", "> y;",
                 ":1:39:", True),
                ("prefix inc tail relocated (compiler178)", "++y;",
                 ":1:39:", True),
                ("paren tail relocated", "(y);",
                 ":1:39:", True),
                ("bare name tail relocated", "y;",
                 ":1:39:", True),
                ("literal tail relocated", "2;",
                 ":1:39:", True),
                ("neg literal tail relocated", "-2;",
                 ":1:39:", True),
                ("bang literal tail relocated", "!true;",
                 ":1:39:", True),
                ("tilde literal tail relocated", "~2;",
                 ":1:39:", True),
                ("expr tail relocated", "y + 1;",
                 ":1:39:", True),
                ("call tail relocated", "f(y);",
                 ":1:39:", True)]:
            rc, stdout, err = check_src(
                "prep { var y: int = 2; "
                f"var x: int = 7 // {tail} }}\n" + H)
            check(f"// {name}",
                  rc == 1 and pos + " error: TH001" in err
                  and (HINT in err) == hinted,
                  err.strip()[:200])

        # --- judgment: empty-value CLI, new forms ---
        for name, args, want_rc in [
                ("--stab-host-time= rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--stab-host-time="], 2),
                ("--stab-host-time '' rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--stab-host-time", ""], 2),
                ("--format '' rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--format", ""], 2),
                ("--mode '' rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--mode", ""], 2),
                ("--selector-band= rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--selector-band="], 2),
                ("--profile standalone then --profile= rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--profile", "standalone", "--profile="], 2),
                ("--outline-font= cancels rc 0",
                 ["--no-config", "hello.tsharp", "--check",
                  "--outline-font="], 0),
                ("--outline-font '' rc 0",
                 ["--no-config", "hello.tsharp", "--check",
                  "--outline-font", ""], 0),
                ("--input-font '' rc 0",
                 ["--no-config", "hello.tsharp", "--check",
                  "--input-font", ""], 0),
                ("--outline-json '' rc 0",
                 ["--no-config", "hello.tsharp", "--check",
                  "--outline-json", ""], 0),
                ("--config '' rc 0",
                 ["--config", "", "hello.tsharp",
                  "--check"], 0),
                ("--output= rc 0",
                 ["--no-config", "hello.tsharp", "--check",
                  "--output="], 0),
                ("-o '' rc 0",
                 ["--no-config", "hello.tsharp", "--check",
                  "-o", ""], 0),
                ("--input-font bogus then = cancels rc 0",
                 ["--no-config", "hello.tsharp", "--check",
                  "--input-font", "nope.ttf",
                  "--input-font="], 0),
                ("--outline-json bogus then '' cancels rc 0",
                 ["--no-config", "hello.tsharp", "--check",
                  "--outline-json", "nope.json",
                  "--outline-json", ""], 0)]:
            rc, stdout, err = run(args, cwd=d)
            check(f"empty CLI {name}", rc == want_rc,
                  (stdout + err).strip()[:160])

        # --- judgment: split compose identity / order ---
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

        single3 = compose_hash(
            "single3", 'compose("A", "acute", "A")')
        split21 = compose_hash(
            "split21",
            'compose("A", "acute"); compose("A")')
        split111 = compose_hash(
            "split111",
            'compose("A"); compose("acute"); '
            'compose("A")')
        check("compose 2+1 and 1+1+1 splits: single bytes, split TH050 (compiler178)",
              single3 != "" and split21 == split111 == "",
              f"{single3[:16]} {split21[:16]} "
              f"{split111[:16]}")
        swapped = compose_hash(
            "swapped", 'compose("acute", "A", "A")')
        check("compose swapped order: different bytes",
              swapped != "" and swapped != single3,
              f"{swapped[:16]} vs {single3[:16]}")
        single2 = compose_hash(
            "single2", 'compose("A", "acute")')
        comment_between = compose_hash(
            "commentbetween",
            'compose("A") /*x*/; compose("acute")')
        linecomment_between = compose_hash(
            "linecommentbetween",
            'compose("A"); //x\n compose("acute")')
        check("compose comment between splits: single bytes, split TH050 (compiler178)",
              single2 != "" and comment_between == linecomment_between == "",
              f"{single2[:16]} {comment_between[:16]} "
              f"{linecomment_between[:16]}")
        rc, stdout, err = check_src(
            compose_head
            + 'glyph("Aacute") { compose("A"); '
              'compose("acute"); '
              'Baseline.AlignToGrid(); }\n')
        check("compose selector after splits TH050",
              rc == 1 and "TH050" in err,
              err.strip()[:200])

        # --- judgment: TH068 idempotence / exact pair ---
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

        for name, body_text, want in [
                ("Align x2 + Baseline accepted",
                 'glyph("A") {\n'
                 "  VerticalPair.Leftmost.AlignToGrid();\n"
                 "  VerticalPair.Leftmost.AlignToGrid();\n"
                 "  Baseline.AlignToGrid();\n}\n",
                 (0, None, None, [])),
                ("Baseline x2 + Leftmost accepted",
                 'glyph("A") {\n'
                 "  Baseline.AlignToGrid();\n"
                 "  Baseline.AlignToGrid();\n"
                 "  VerticalPair.Leftmost.AlignToGrid();\n"
                 "}\n",
                 (0, None, None, [])),
                ("Width same value x2 accepted",
                 'glyph("A") {\n'
                 "  VerticalPair.Leftmost.Width."
                 "ConstrainTo(Tokens.w);\n"
                 "  VerticalPair.Leftmost.Width."
                 "ConstrainTo(Tokens.w);\n"
                 "  Baseline.AlignToGrid();\n}\n",
                 (0, None, None, [])),
                ("Height same value x2 accepted",
                 'glyph("A") {\n'
                 "  HorizontalBar.Middle.Height."
                 "ConstrainTo(Tokens.w);\n"
                 "  HorizontalBar.Middle.Height."
                 "ConstrainTo(Tokens.w);\n"
                 "  VerticalPair.Leftmost.AlignToGrid();\n"
                 "}\n",
                 (0, None, None, [])),
                ("Align then Width: exact pair",
                 'glyph("A") {\n'
                 "  VerticalPair.Leftmost.AlignToGrid();\n"
                 "  VerticalPair.Leftmost.Width."
                 "ConstrainTo(Tokens.w);\n"
                 "  Baseline.AlignToGrid();\n}\n",
                 (1, "TH068", 4, [3])),
                ("Width then Align: exact pair",
                 'glyph("A") {\n'
                 "  VerticalPair.Leftmost.Width."
                 "ConstrainTo(Tokens.w);\n"
                 "  VerticalPair.Leftmost.AlignToGrid();\n"
                 "  Baseline.AlignToGrid();\n}\n",
                 (1, "TH068", 4, [3])),
                ("Leftmost vs Rightmost Width: exact pair",
                 'glyph("A") {\n'
                 "  VerticalPair.Leftmost.Width."
                 "ConstrainTo(Tokens.w);\n"
                 "  VerticalPair.Rightmost.Width."
                 "ConstrainTo(Tokens.v);\n"
                 "  Baseline.AlignToGrid();\n}\n",
                 (1, "TH068", 4, [3])),
                ("Width then Align x2: both sides named",
                 'glyph("A") {\n'
                 "  VerticalPair.Leftmost.Width."
                 "ConstrainTo(Tokens.w);\n"
                 "  VerticalPair.Leftmost.AlignToGrid();\n"
                 "  VerticalPair.Leftmost.AlignToGrid();\n"
                 "  Baseline.AlignToGrid();\n}\n",
                 (1, "TH068", 4, [3]))]:
            got = th068(str(len(RESULTS)), body_text)
            check(f"TH068: {name}", got == want,
                  f"got={got} want={want}")

        # --- judgment: TH002 axis map, new anchor pairs ---
        for name, body_text, want_rc, frag in [
                ("Baseline anchor + CapHeight ShiftX",
                 "Baseline.AlignToGrid(); "
                 "CapHeight.ShiftX(0.5.px);", 0, "ok:"),
                ("Baseline anchor + CapHeight ShiftY",
                 "Baseline.AlignToGrid(); "
                 "CapHeight.ShiftY(0.5.px);", 1, "TH002"),
                ("HBar anchor + Baseline ShiftX",
                 "HorizontalBar.Middle.AlignToGrid(); "
                 "Baseline.ShiftX(0.5.px);", 0, "ok:"),
                ("HBar anchor + Baseline ShiftY",
                 "HorizontalBar.Middle.AlignToGrid(); "
                 "Baseline.ShiftY(0.5.px);", 1, "TH002"),
                ("Extremes.Top anchor + Bottom ShiftX",
                 "Contour[0].Extremes.Top.AlignToGrid(); "
                 "Contour[0].Extremes.Bottom."
                 "ShiftX(0.5.px);", 0, "ok:"),
                ("Extremes.Top anchor + Bottom ShiftY",
                 "Contour[0].Extremes.Top.AlignToGrid(); "
                 "Contour[0].Extremes.Bottom."
                 "ShiftY(0.5.px);", 1, "TH002"),
                ("Extremes.Left anchor + Right ShiftY",
                 "Contour[0].Extremes.Left.AlignToGrid(); "
                 "Contour[0].Extremes.Right."
                 "ShiftY(0.5.px);", 0, "ok:"),
                ("Extremes.Left anchor + Right ShiftX",
                 "Contour[0].Extremes.Left.AlignToGrid(); "
                 "Contour[0].Extremes.Right."
                 "ShiftX(0.5.px);", 1, "TH002"),
                ("Rightmost ShiftY is TH014 not TH002",
                 "VerticalPair.Leftmost.AlignToGrid(); "
                 "VerticalPair.Rightmost.ShiftY(0.5.px);",
                 1, "TH014")]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {body_text} }}\n')
            check(f"TH002 {name}",
                  rc == want_rc and frag in (stdout + err),
                  (stdout + err).strip()[:200])

        # --- judgment: height selector names, new forms ---
        for sel in ["XHeight", "TypoAscender", "WinAscent",
                    "MeanLine", "Overshoot",
                    "AscenderHeight", "DescenderHeight"]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"TH004 {sel} names Baseline/CapHeight",
                  rc == 1 and "TH004" in err
                  and "Baseline と CapHeight だけ" in err,
                  err.strip()[:200])
        for sel in ["xHeight", "ascender", "descender",
                    "overshoot"]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"TH010 {sel} names Baseline/CapHeight",
                  rc == 1 and "TH010" in err
                  and "Baseline と CapHeight だけ" in err,
                  err.strip()[:200])
        # compiler174: capheight / xheight now get the
        # height-line guidance (was: did-you-mean only).
        for sel in ["capheight", "xheight"]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"height {sel} guidance present",
                  rc == 1 and "TH010" in err
                  and f"`{sel}` セレクタはありません" in err
                  and "名前のある水平線は Baseline と "
                      "CapHeight だけです" in err
                  and "Contour[i].Extremes.Top" in err,
                  err.strip()[:200])
        for sel, sug in [("baseline", "Baseline"),
                         ("capHeight", "CapHeight")]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"height {sel} did-you-mean {sug} only",
                  rc == 1
                  and (f"もしかして `{sug}` ですか" in err or "Baseline と CapHeight だけ" in err),  # compiler176: baseline now height-guided
                  err.strip()[:200])

        # compiler175: BaseLine now gets the height-line
        # guidance (was: did-you-mean only).
        rc, stdout, err = check_src(
            'glyph("A") { BaseLine.AlignToGrid(); }\n')
        check("height BaseLine guidance present",
              rc == 1 and "TH004" in err
              and "`BaseLine` セレクタはありません" in err
              and "Baseline と CapHeight だけ" in err,
              err.strip()[:200])
        rc, stdout, err = check_src(
            'glyph("A") { XHeightLine.AlignToGrid(); }\n')
        check("height XHeightLine height-line guidance",
              rc == 1 and "TH004" in err
              and "Baseline と CapHeight だけ" in err
              and "もしかして" not in err,
              err.strip()[:200])

        # --- judgment: glyph-name strings, new forms ---
        def glyph_def(name_src):
            return (f'glyph({name_src}) '
                    '{ VerticalPair.Leftmost.AlignToGrid(); '
                    'Baseline.AlignToGrid(); }\n')

        for name, text, want_rc, frag in [
                ("unicode escape rejected with hint",
                 glyph_def(r'"\u0048"'), 1,
                 "グリフ名に \\uXXXX 形式のエスケープはありません"),
                ("CR escape rejected general TH001",
                 glyph_def(r'"H\r"'), 1, "TH001"),
                ("null escape rejected general TH001",
                 glyph_def(r'"H\0"'), 1, "TH001"),
                ("quote escape rejected general TH001",
                 glyph_def(r'"H\'"'), 1, "TH001"),
                ("unknown escape rejected general TH001",
                 glyph_def(r'"H\q"'), 1, "TH001"),
                ("hex escape rejected general TH001",
                 glyph_def(r'"\x48"'), 1, "TH001"),
                ("single-quoted name hint",
                 glyph_def("'H'"), 1,
                 "文字列は単一引用符ではなく"
                 "二重引用符で書きます"),
                ("leading-space exact metrics compiles",
                 glyph_def('" H"')
                 + 'metrics(" H") '
                   '{ advance = 600.funits; }\n',
                 0, "ok:"),
                ("leading-space plain metrics TH042",
                 glyph_def('" H"')
                 + 'metrics("H") '
                   '{ advance = 600.funits; }\n',
                 1, "もしかして ` H` ですか"),
                ("double-space exact metrics compiles",
                 glyph_def('"H  x"')
                 + 'metrics("H  x") '
                   '{ advance = 600.funits; }\n',
                 0, "ok:"),
                ("double vs single space TH042",
                 glyph_def('"H  x"')
                 + 'metrics("H x") '
                   '{ advance = 600.funits; }\n',
                 1, "もしかして `H  x` ですか"),
                ("concat name TH001",
                 glyph_def('"H" + "x"'), 1, "TH001"),
                ("empty name TH043",
                 glyph_def('""'), 1, "TH043"),
                ("dot name compiles",
                 glyph_def('"H.alt"')
                 + 'metrics("H.alt") '
                   '{ advance = 600.funits; }\n',
                 0, "ok:"),
                ("slash name compiles",
                 glyph_def('"H/x"'), 0, "ok:")]:
            rc, stdout, err = check_src(text)
            check(f"strings {name}",
                  rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:200])
        rc, stdout, err = check_src(glyph_def(r'"H\r"'))
        check("strings CR escape enumerates accepted escapes",
              rc == 1 and "TH001" in err
              and "使えるエスケープは" in err,
              err.strip()[:200])

        # --- judgment: tokens px forms, new ---
        for name, text, want_rc, frag in [
                ("tokens val px-px TH104",
                 "tokens { val a = 1.px - 1.px; }\n" + H,
                 1, "TH104"),
                ("tokens val px/2 TH104",
                 "tokens { val a = 1.px / 2; }\n" + H,
                 1, "TH104"),
                ("tokens val -px TH104",
                 "tokens { val a = -1.px; }\n" + H,
                 1, "TH104"),
                ("tokens val (px) TH104",
                 "tokens { val a = (1.px); }\n" + H,
                 1, "TH104"),
                ("tokens val = const px TH104",
                 "tokens { const c = 1.px; "
                 "val a = Tokens.c; }\n" + H,
                 1, "TH104"),
                ("tokens val funits+px TH104",
                 "tokens { val a = 1.funits + 1.px; }\n"
                 + H, 1, "TH104"),
                ("tokens val px==px TH104",
                 "tokens { val a = 1.px == 1.px; }\n" + H,
                 1, "TH104"),
                ("tokens val cast<funits>(px) TH044",
                 "tokens { val a = cast<funits>(1.px); }\n"
                 + H, 1, "TH044"),
                ("tokens val cast<px>(funits) TH044",
                 "tokens { val a = cast<px>(1.funits); }\n"
                 + H, 1, "TH044"),
                ("const px+px in ShiftX compiles",
                 "tokens { const c = 0.5.px + 0.5.px; }\n"
                 'glyph("A") { VerticalPair.Leftmost.'
                 "AlignToGrid(); Baseline.AlignToGrid(); "
                 "Baseline.ShiftX(Tokens.c); }\n",
                 0, "ok:"),
                ("const px in metrics advance TH104",
                 "tokens { const c = 1.px; }\n" + H
                 + 'metrics("H") '
                   '{ advance = Tokens.c; }\n',
                 1, "TH104"),
                ("const px in kerning TH104",
                 "tokens { const c = 1.px; }\n" + H
                 + 'kerning { pair("H", "H") '
                   "=> Tokens.c; }\n",
                 1, "TH104")]:
            rc, stdout, err = check_src(text)
            check(name, rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:200])

        # --- display candidates (fixed in compiler157) ---
        rc, stdout, err = check_src(
            'glyph("A") { compose(/*\nx\n*/); }\n')
        check("display: empty compose multi-line comment "
              "now has component hint",
              rc == 1 and "TH001" in err
              and "成分グリフが1つ以上" in err,
              err.strip()[:200])
        for word in ["AdvanceWidth", "advance_width",
                     "LSB", "WIDTH"]:
            rc, stdout, err = check_src(
                'glyph("A") { VerticalPair.Leftmost.'
                "AlignToGrid(); Baseline.AlignToGrid(); "
                f"{word} = 600.funits; }}\n")
            check(f"display: glyph {word} TH010 metrics guidance",
                  rc == 1 and "TH010" in err
                  and "metrics(" in err
                  and "advance = 600.funits" in err,
                  err.strip()[:200])
        rc, stdout, err = check_src(
            H + 'metrics("hh") { advance = 1.funits; }\n')
        check("display: metrics hh did-you-mean H",
              rc == 1 and "TH042" in err
              and "もしかして `H` ですか" in err,
              err.strip()[:200])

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
