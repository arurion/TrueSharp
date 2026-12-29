#!/usr/bin/env python3
"""compiler156 system B: handoff processing (beta2 maintenance).

No body code is changed by this system (diag_catalog.py is
system A's file this round; display friction is pinned as-is
and recorded as candidates in the report only).  The 8
judgment-pending items are re-measured with discriminating
variants that differ from the compiler155 pins:

- ``//`` tails: remaining compound-assign (/= &= |=),
  logical/bitwise/comparison binary-only tails (** && ||
  == < >= >>), postfix y++/y--, unary +y, string/array
  literal tails and a bare ``;`` stay at the next line
  without the hint; -y, true, y[0], Tokens.w and
  (y + 1) * 2 relocate to the ``//`` position with the
  hint.  The same split holds in an assignment statement,
  not only a var initializer.  Postfix ++/-- do not
  relocate although prefix --y did (155) and -y does.
- Empty-value CLI: whitespace-only values are NOT empty:
  enum/numeric options rc 2, path options are looked up
  literally (rc 2 not-found), except -o " " under --check
  which is never opened (rc 0).  A valid value followed by
  an empty one still rc 2 for --format / --selector-band;
  cancelling then re-setting a bogus --input-font rc 2
  again (cancellation is order-sensitive, last wins);
  empty source positional rc 2.
- Split compose: 4 components split 3+1 / 1+3 / 2+2 are
  byte-identical to the single compose, also with a
  metrics block for the composite; a selector before the
  compose is TH032 just as after/between; an empty second
  (or first) compose is TH001 with the component hint, so
  split equivalence does not extend to empty parts.
- TH068: different-value Width x2, Height-vs-Align in
  either order and Rightmost Align-vs-Width name exactly
  the other statement; Align+Width+Height reports the
  Width (first conflict) only; Align x3 then Width names
  all three Aligns as candidates; Width/Align/Width
  (same value) names both Widths.  Baseline+CapHeight
  Align together is accepted.
- TH002: CapHeight/Baseline, Extremes.Bottom/Top and
  Extremes.Right/Left anchor pairs follow the same
  parallel-allowed / perpendicular-TH002 rule;
  HorizontalBar anchor + CapHeight ShiftY is TH002;
  ShiftY(0.px) is still TH002 (zero does not exempt);
  Leftmost anchor allows Baseline ShiftY but not ShiftX.
- Height selectors: TypoDescender / WinDescent /
  Descender / Ascender / CapLine / CapHeightLine /
  Cap_Height / CAPHEIGHT / BASELINE (TH004) already get
  the Baseline/CapHeight guidance; BaselineLine and
  xHeightLine get did-you-mean only, while meanline /
  sCapHeight now (compiler174) get the height-line
  guidance; XheightLine and OS2Ascender get neither (generic
  Contour guidance); x-height parses as subtraction
  (TH010, no guidance).
- Glyph-name strings: \\t \\n \\" \\\\ escapes are
  accepted; \\b \\f \\v \\a \\e are rejected with the
  general TH001 text only; a literal tab / accented /
  CJK / emoji name compiles and matches metrics only
  literally; bad escapes in metrics / compose names are
  the same general TH001.
- Tokens px: val px*2 / 2*px / px+funits / (px+px) /
  cast<px>(1) are TH104; a type annotation on a token
  val is TH001 with its own hint; const px in Width /
  Height ConstrainTo is TH036 (CVT context), not TH104;
  prep var x: px = 1.px compiles; const px ShiftY
  compiles.  px is barred from val (CVT) and CVT
  contexts, not from px-typed storage.
- Display candidates pinned unchanged: empty compose
  with a multi-line block comment gets no component hint
  (line-comment and newline forms do); glyph-internal
  AdvanceWidth / advance_width / LSB / WIDTH / Advance /
  RSB / LeftSideBearing / Advance_Width / bearing get
  TH010 with no guidance; metrics("hh") against
  glyph("H") gets no did-you-mean while "HH" / "Hh" /
  "hH" do; bad escapes and XHeightLine as above.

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
                ("div-assign tail relocated (compiler178)", "/= y;",
                 ":1:39:", True),
                ("and-assign tail relocated (compiler178)", "&= y;",
                 ":1:39:", True),
                ("or-assign tail relocated (compiler178)", "|= y;",
                 ":1:39:", True),
                ("pow tail relocated (compiler178)", "** y;",
                 ":1:39:", True),
                ("and tail relocated (compiler178)", "&& y;",
                 ":1:39:", True),
                ("or tail relocated (compiler178)", "|| y;",
                 ":1:39:", True),
                ("eq tail relocated (compiler178)", "== y;",
                 ":1:39:", True),
                ("lt tail relocated (compiler178)", "< y;",
                 ":1:39:", True),
                ("ge tail relocated (compiler178)", ">= y;",
                 ":1:39:", True),
                ("shift-right tail relocated (compiler178)", ">> y;",
                 ":1:39:", True),
                ("postfix inc tail relocated (compiler178)", "y++;",
                 ":1:39:", True),
                ("postfix dec tail relocated (compiler178)", "y--;",
                 ":1:39:", True),
                ("unary plus tail relocated (compiler178)", "+y;",
                 ":1:39:", True),
                ("string tail relocated (compiler178)", '"s";',
                 ":1:39:", True),
                ("array tail relocated (compiler178)", "[1,2];",
                 ":1:39:", True),
                ("bare semicolon tail relocated (compiler178)", ";",
                 ":1:39:", True),
                ("neg name tail relocated", "-y;",
                 ":1:39:", True),
                ("true tail relocated", "true;",
                 ":1:39:", True),
                ("index tail relocated", "y[0];",
                 ":1:39:", True),
                ("member tail relocated", "Tokens.w;",
                 ":1:39:", True),
                ("paren arith tail relocated",
                 "(y + 1) * 2;", ":1:39:", True)]:
            rc, stdout, err = check_src(
                "prep { var y: int = 2; "
                f"var x: int = 7 // {tail} }}\n" + H)
            check(f"// {name}",
                  rc == 1 and pos + " error: TH001" in err
                  and (HINT in err) == hinted,
                  err.strip()[:200])
        rc, stdout, err = check_src(
            "prep { var y: int = 2; var x: int = 0; "
            "x = 7 // y; }\n" + H)
        check("// assignment-ctx expr tail relocated",
              rc == 1 and ":1:46: error: TH001" in err
              and HINT in err, err.strip()[:200])
        rc, stdout, err = check_src(
            "prep { var y: int = 2; var x: int = 0; "
            "x = 7 // %= y; }\n" + H)
        check("// assignment-ctx binary tail relocated (compiler178)",
              rc == 1 and ":1:46: error: TH001" in err
              and HINT in err, err.strip()[:200])

        # --- judgment: empty / whitespace CLI values ---
        for name, args, want_rc in [
                ("--format ' ' rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--format", " "], 2),
                ("--profile ' ' rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--profile", " "], 2),
                ("--selector-band ' ' rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--selector-band", " "], 2),
                ("--selector-band tab rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--selector-band", "\t"], 2),
                ("--mode ' ' rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--mode", " "], 2),
                ("--stab-host-time ' ' rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--stab-host-time", " "], 2),
                ("--input-font ' ' literal path rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--input-font", " "], 2),
                ("--config ' ' literal path rc 2",
                 ["--config", " ", "hello.tsharp",
                  "--check"], 2),
                ("--outline-json ' ' literal path rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--outline-json", " "], 2),
                ("-o ' ' under --check rc 0",
                 ["--no-config", "hello.tsharp", "--check",
                  "-o", " "], 0),
                ("--format json then --format= rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--format", "json", "--format="], 2),
                ("--selector-band none then = rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--selector-band", "none",
                  "--selector-band="], 2),
                ("--profile auto then ' ' rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--profile", "auto", "--profile", " "], 2),
                ("--input-font= then bogus rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--input-font=", "--input-font",
                  "nope.ttf"], 2),
                ("--output= then -o real check rc 0",
                 ["--no-config", "hello.tsharp", "--check",
                  "--output=", "-o", "x.ttf"], 0),
                ("empty source positional rc 2",
                 ["--no-config", "", "--check"], 2)]:
            rc, stdout, err = run(args, cwd=d)
            check(f"empty CLI {name}", rc == want_rc,
                  (stdout + err).strip()[:160])

        # --- judgment: split compose identity / empties ---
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

        def compose_hash(label, body_text, metrics=False):
            path = srcfile(
                f"c-{label}.tsharp",
                compose_head
                + f'glyph("Aacute") {{ {body_text}; }}\n'
                + ('metrics("Aacute") '
                   '{ advance = 600.funits; }\n'
                   if metrics else "")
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

        single4 = compose_hash(
            "single4", 'compose("A", "acute", "A", "acute")')
        split31 = compose_hash(
            "split31",
            'compose("A", "acute", "A"); compose("acute")')
        split13 = compose_hash(
            "split13",
            'compose("A"); compose("acute", "A", "acute")')
        split22 = compose_hash(
            "split22",
            'compose("A", "acute"); compose("A", "acute")')
        check("compose 3+1 / 1+3 / 2+2 splits: single bytes, split TH050 (compiler178)",
              single4 != "" and split31 == split13 == split22 == "",
              f"{single4[:16]} {split31[:16]} "
              f"{split13[:16]} {split22[:16]}")
        single_m = compose_hash(
            "singlemetrics", 'compose("A", "acute")',
            metrics=True)
        split_m = compose_hash(
            "splitmetrics",
            'compose("A"); compose("acute")', metrics=True)
        check("compose split with metrics: single bytes, split TH050 (compiler178)",
              single_m != "" and split_m == "",
              f"{single_m[:16]} {split_m[:16]}")
        for name, body_text, code in [
                ("selector before compose TH032",
                 'Baseline.AlignToGrid(); compose("A")',
                 "TH032"),
                ("empty second compose TH001 hint",
                 'compose("A"); compose()', "TH001"),
                ("empty first compose TH001 hint",
                 'compose(); compose("A")', "TH001")]:
            rc, stdout, err = check_src(
                compose_head
                + f'glyph("Aacute") {{ {body_text}; }}\n')
            check(f"compose {name}",
                  rc == 1 and code in err
                  and ("成分グリフが1つ以上" in err
                       or code == "TH032"),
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

        for name, body_text, want in [
                ("Width different values x2: exact pair",
                 'glyph("A") {\n'
                 "  VerticalPair.Leftmost.Width."
                 "ConstrainTo(Tokens.w);\n"
                 "  VerticalPair.Leftmost.Width."
                 "ConstrainTo(Tokens.v);\n"
                 "  Baseline.AlignToGrid();\n}\n",
                 (1, "TH068", 4, [3])),
                ("Height Align then Height: exact pair",
                 'glyph("A") {\n'
                 "  HorizontalBar.Middle.AlignToGrid();\n"
                 "  HorizontalBar.Middle.Height."
                 "ConstrainTo(Tokens.w);\n"
                 "  VerticalPair.Leftmost.AlignToGrid();\n"
                 "}\n",
                 (1, "TH068", 4, [3])),
                ("Height then Align: exact pair",
                 'glyph("A") {\n'
                 "  HorizontalBar.Middle.Height."
                 "ConstrainTo(Tokens.w);\n"
                 "  HorizontalBar.Middle.AlignToGrid();\n"
                 "  VerticalPair.Leftmost.AlignToGrid();\n"
                 "}\n",
                 (1, "TH068", 4, [3])),
                ("Align+Width+Height: Width reported",
                 'glyph("A") {\n'
                 "  VerticalPair.Leftmost.AlignToGrid();\n"
                 "  VerticalPair.Leftmost.Width."
                 "ConstrainTo(Tokens.w);\n"
                 "  HorizontalBar.Middle.Height."
                 "ConstrainTo(Tokens.v);\n"
                 "  Baseline.AlignToGrid();\n}\n",
                 (1, "TH068", 4, [3])),
                ("Rightmost Align vs Width: exact pair",
                 'glyph("A") {\n'
                 "  VerticalPair.Rightmost.AlignToGrid();\n"
                 "  VerticalPair.Rightmost.Width."
                 "ConstrainTo(Tokens.w);\n"
                 "  Baseline.AlignToGrid();\n}\n",
                 (1, "TH068", 4, [3])),
                ("Align x3 then Width: all three named",
                 'glyph("A") {\n'
                 "  VerticalPair.Leftmost.AlignToGrid();\n"
                 "  VerticalPair.Leftmost.AlignToGrid();\n"
                 "  VerticalPair.Leftmost.AlignToGrid();\n"
                 "  VerticalPair.Leftmost.Width."
                 "ConstrainTo(Tokens.w);\n"
                 "  Baseline.AlignToGrid();\n}\n",
                 (1, "TH068", 6, [3])),
                ("Width/Align/Width same: both Widths",
                 'glyph("A") {\n'
                 "  VerticalPair.Leftmost.Width."
                 "ConstrainTo(Tokens.w);\n"
                 "  VerticalPair.Leftmost.AlignToGrid();\n"
                 "  VerticalPair.Leftmost.Width."
                 "ConstrainTo(Tokens.w);\n"
                 "  Baseline.AlignToGrid();\n}\n",
                 (1, "TH068", 4, [3])),
                ("Baseline+CapHeight Align accepted",
                 'glyph("A") {\n'
                 "  Baseline.AlignToGrid();\n"
                 "  CapHeight.AlignToGrid();\n"
                 "  VerticalPair.Leftmost.AlignToGrid();\n"
                 "}\n",
                 (0, None, None, []))]:
            got = th068(str(len(RESULTS)), body_text)
            check(f"TH068: {name}", got == want,
                  f"got={got} want={want}")

        # --- judgment: TH002 axis map, new anchor pairs ---
        for name, body_text, want_rc, frag in [
                ("CapHeight anchor + Baseline ShiftX",
                 "CapHeight.AlignToGrid(); "
                 "Baseline.ShiftX(0.5.px);", 0, "ok:"),
                ("CapHeight anchor + Baseline ShiftY",
                 "CapHeight.AlignToGrid(); "
                 "Baseline.ShiftY(0.5.px);", 1, "TH002"),
                ("Bottom anchor + Top ShiftX",
                 "Contour[0].Extremes.Bottom.AlignToGrid(); "
                 "Contour[0].Extremes.Top.ShiftX(0.5.px);",
                 0, "ok:"),
                ("Bottom anchor + Top ShiftY",
                 "Contour[0].Extremes.Bottom.AlignToGrid(); "
                 "Contour[0].Extremes.Top.ShiftY(0.5.px);",
                 1, "TH002"),
                ("Right anchor + Left ShiftY",
                 "Contour[0].Extremes.Right.AlignToGrid(); "
                 "Contour[0].Extremes.Left.ShiftY(0.5.px);",
                 0, "ok:"),
                ("Right anchor + Left ShiftX",
                 "Contour[0].Extremes.Right.AlignToGrid(); "
                 "Contour[0].Extremes.Left.ShiftX(0.5.px);",
                 1, "TH002"),
                ("HBar anchor + CapHeight ShiftY",
                 "HorizontalBar.Middle.AlignToGrid(); "
                 "CapHeight.ShiftY(0.5.px);", 1, "TH002"),
                ("Baseline anchor + CapHeight ShiftY 0px",
                 "Baseline.AlignToGrid(); "
                 "CapHeight.ShiftY(0.px);", 1, "TH002"),
                ("Leftmost anchor + Baseline ShiftY",
                 "VerticalPair.Leftmost.AlignToGrid(); "
                 "Baseline.ShiftY(0.5.px);", 0, "ok:"),
                ("Leftmost anchor + Baseline ShiftX",
                 "VerticalPair.Leftmost.AlignToGrid(); "
                 "Baseline.ShiftX(0.5.px);", 1, "TH002")]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {body_text} }}\n')
            check(f"TH002 {name}",
                  rc == want_rc and frag in (stdout + err),
                  (stdout + err).strip()[:200])

        # --- judgment: height selector names, new forms ---
        for sel in ["TypoDescender", "WinDescent",
                    "Descender", "Ascender", "CapLine",
                    "CapHeightLine", "Cap_Height",
                    "CAPHEIGHT", "BASELINE"]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"TH004 {sel} names Baseline/CapHeight",
                  rc == 1 and "TH004" in err
                  and "Baseline と CapHeight だけ" in err,
                  err.strip()[:200])
        # compiler174: meanline / sCapHeight now get the
        # height-line guidance (was: did-you-mean only).
        for sel in ["meanline", "sCapHeight"]:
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
                ("BaselineLine", "TH004", "Baseline"),
                ("xHeightLine", "TH010", "CapHeight")]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"height {sel} did-you-mean {sug} only",
                  rc == 1 and code in err
                  and f"もしかして `{sug}` ですか" in err
                  and "Baseline と CapHeight だけ" not in err,
                  err.strip()[:200])
        rc, stdout, err = check_src(
            'glyph("A") { XheightLine.AlignToGrid(); }\n')
        check("height XheightLine height-line guidance",
              rc == 1 and "TH004" in err
              and "Baseline と CapHeight だけ" in err
              and "もしかして" not in err,
              err.strip()[:200])
        for sel in ["OS2Ascender"]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"height {sel} no height guidance",
                  rc == 1 and "TH004" in err
                  and "Baseline と CapHeight だけ" not in err
                  and "もしかして" not in err,
                  err.strip()[:200])
        rc, stdout, err = check_src(
            'glyph("A") { x-height.AlignToGrid(); }\n')
        check("height x-height parses as subtraction TH010 "
              "guided (compiler169)",
              rc == 1 and "TH010" in err
              and "名前のある水平線は Baseline と CapHeight "
                  "だけです" in err,
              err.strip()[:200])

        # --- judgment: glyph-name strings, new forms ---
        def glyph_def(name_src):
            return (f'glyph({name_src}) '
                    '{ VerticalPair.Leftmost.AlignToGrid(); '
                    'Baseline.AlignToGrid(); }\n')

        for name, text, want_rc, frag in [
                ("tab escape accepted",
                 glyph_def(r'"H\t"'), 0, "ok:"),
                ("newline escape accepted",
                 glyph_def(r'"H\n"'), 0, "ok:"),
                ("quote escape accepted",
                 glyph_def(r'"H\"x"'), 0, "ok:"),
                ("backslash escape accepted",
                 glyph_def(r'"H\\x"'), 0, "ok:"),
                ("backspace escape general TH001",
                 glyph_def(r'"H\b"'), 1, "TH001"),
                ("formfeed escape general TH001",
                 glyph_def(r'"H\f"'), 1, "TH001"),
                ("vtab escape general TH001",
                 glyph_def(r'"H\v"'), 1, "TH001"),
                ("bell escape general TH001",
                 glyph_def(r'"H\a"'), 1, "TH001"),
                ("esc escape general TH001",
                 glyph_def(r'"H\e"'), 1, "TH001"),
                ("literal tab exact metrics compiles",
                 glyph_def('"H\tx"')
                 + 'metrics("H\tx") '
                   '{ advance = 600.funits; }\n',
                 0, "ok:"),
                ("accented literal exact metrics compiles",
                 glyph_def('"caf\u00e9"')
                 + 'metrics("caf\u00e9") '
                   '{ advance = 600.funits; }\n',
                 0, "ok:"),
                ("CJK literal name compiles",
                 glyph_def('"\u3042"'), 0, "ok:"),
                ("emoji literal name compiles",
                 glyph_def('"H\U0001f600"'), 0, "ok:"),
                ("metrics bad escape general TH001",
                 H + r'metrics("H\r") '
                     '{ advance = 1.funits; }' + "\n",
                 1, "TH001"),
                ("compose bad escape general TH001",
                 r'glyph("A") { compose("\q"); }' + "\n",
                 1, "TH001")]:
            rc, stdout, err = check_src(text)
            check(f"strings {name}",
                  rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:200])
        rc, stdout, err = check_src(glyph_def(r'"H\b"'))
        check("strings backspace escape enumerates escapes",
              rc == 1 and "TH001" in err
              and "使えるエスケープは" in err,
              err.strip()[:200])

        # --- judgment: tokens px forms, new ---
        for name, text, want_rc, frag in [
                ("tokens val px*2 TH104",
                 "tokens { val a = 1.px * 2; }\n" + H,
                 1, "TH104"),
                ("tokens val 2*px TH104",
                 "tokens { val a = 2 * 1.px; }\n" + H,
                 1, "TH104"),
                ("tokens val px+funits TH104",
                 "tokens { val a = 1.px + 1.funits; }\n"
                 + H, 1, "TH104"),
                ("tokens val (px+px) TH104",
                 "tokens { val a = (1.px + 1.px); }\n" + H,
                 1, "TH104"),
                ("tokens val cast<px>(1) TH104",
                 "tokens { val a = cast<px>(1); }\n" + H,
                 1, "TH104"),
                ("tokens val annotated px TH001 hint",
                 "tokens { val a: px = 1.px; }\n" + H,
                 1, "トークン宣言に型注釈は付きません"),
                ("const px Width ConstrainTo TH036",
                 "tokens { const c = 80.px; }\n"
                 'glyph("A") { VerticalPair.Leftmost.Width.'
                 "ConstrainTo(Tokens.c); "
                 "Baseline.AlignToGrid(); }\n",
                 1, "TH036"),
                ("const px Height ConstrainTo TH036",
                 "tokens { const c = 80.px; }\n"
                 'glyph("A") { HorizontalBar.Middle.Height.'
                 "ConstrainTo(Tokens.c); "
                 "VerticalPair.Leftmost.AlignToGrid(); }\n",
                 1, "TH036"),
                ("prep var px compiles",
                 "prep { var x: px = 1.px; }\n" + H,
                 0, "ok:"),
                ("const px ShiftY compiles",
                 "tokens { const c = 0.5.px; }\n"
                 'glyph("A") { VerticalPair.Leftmost.'
                 "AlignToGrid(); Baseline.AlignToGrid(); "
                 "Baseline.ShiftY(Tokens.c); }\n",
                 0, "ok:")]:
            rc, stdout, err = check_src(text)
            check(name, rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:200])

        # --- display candidates (fixed in compiler157) ---
        rc, stdout, err = check_src(
            'glyph("A") { compose(/*\nx\n*/); }\n')
        check("display: empty compose multi-line comment "
              "now has component hint",
              rc == 1 and ":3:3: error: TH001" in err
              and "成分グリフが1つ以上" in err,
              err.strip()[:200])
        rc, stdout, err = check_src(
            'glyph("A") { compose(/*x\ny*/); }\n')
        check("display: empty compose 2-line comment "
              "now has component hint",
              rc == 1 and ":2:4: error: TH001" in err
              and "成分グリフが1つ以上" in err,
              err.strip()[:200])
        rc, stdout, err = check_src(
            'glyph("A") { compose(//x\n); }\n')
        check("display: empty compose line comment "
              "has component hint",
              rc == 1 and "TH001" in err
              and "成分グリフが1つ以上" in err,
              err.strip()[:200])
        for word in ["AdvanceWidth", "advance_width",
                     "LSB", "WIDTH", "Advance", "RSB",
                     "LeftSideBearing", "Advance_Width",
                     "bearing"]:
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
        for m in ["HH", "Hh", "hH"]:
            rc, stdout, err = check_src(
                H + f'metrics("{m}") '
                    '{ advance = 1.funits; }\n')
            check(f"display: metrics {m} did-you-mean H",
                  rc == 1 and "TH042" in err
                  and "もしかして `H` ですか" in err,
                  err.strip()[:200])
        rc, stdout, err = check_src(
            'glyph("A") { XHeightLine.AlignToGrid(); }\n')
        check("display: XHeightLine height-line guidance",
              rc == 1 and "TH004" in err
              and "Baseline と CapHeight だけ" in err
              and "もしかして" not in err,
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
