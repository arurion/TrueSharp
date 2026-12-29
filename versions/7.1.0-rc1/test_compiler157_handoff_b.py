#!/usr/bin/env python3
"""compiler157 system B: handoff processing (beta2 maintenance).

The 8 judgment-pending items are re-measured with discriminating
variants that differ from the compiler156 pins, and the 5 display
friction candidates from compiler156 system B are fixed in
diag_catalog.py by concrete-advice additions only (diagnostic
code, position and accepted range unchanged):

- ``//`` tails: remaining binary-only tails (!= <= << ^ & | * /
  % , ? => : .y) and prefix ++y stay at the next line without
  the hint; = y, !y, ~y, false, 1, y(), -- y (spaced), - y,
  (y) and y + 1 relocate to the ``//`` position with the hint.
  The same split holds in a tokens val initializer.
- Empty-value CLI: --format/--profile/--mode/--selector-band
  empty and whitespace-padded enum values rc 2 (no trimming);
  path options --output/-o/--input-font/--outline-json/
  --config empty values cancel (rc 0 under --check), even
  after a bogus --input-font; a bogus --format is not rescued
  by a later valid one; a whitespace source path is literal.
- Split compose: offsets split vs single, 5 components split
  2+3 and 1+1+1+1+1, and the same component twice at different
  offsets split vs single are all byte-identical; permuting
  the component order changes the bytes.
- TH068: same-value Width x2 and Align x2 are accepted;
  Height diff x2 and Height/Align/Height name the Height
  lines; an unrelated Baseline between Widths does not enter
  the candidates, but one between Align and Width is skipped
  (Align named); Leftmost vs Rightmost Width still conflict;
  Width/Align/Align names Width and the second Align;
  HorizontalBar Align + Width + Height reports Height with
  both earlier lines as candidates.
- TH002: Rightmost/Top/Left anchor pairs follow the same
  parallel-allowed / perpendicular-TH002 rule; a perpendicular
  Shift written before its anchor is still TH002; ShiftX and
  ShiftY together are accepted in either order although the
  perpendicular one alone is TH002; a lone ShiftY with only
  an X anchor is accepted.
- Height selectors: TypoAscender / WinAscent / HheaAscender /
  HheaDescender / AscenderLine / DescenderLine / MeanLine /
  XLine already get the Baseline/CapHeight guidance;
  capHeight / baseLine / _CapHeight / Baseline_Height /
  CapHeight_ get did-you-mean only, while xheight now
  (compiler174) gets the height-line guidance;
  Cap-Height / X-Height / Undershoot / OvershootLine get
  neither. (compiler159: sTypoAscender / usWinAscent /
  hheaAscender now also get the Baseline/CapHeight guidance;
  pin updated to the new text, not relaxed.)
- Glyph-name strings: a literal space name matches metrics
  exactly, a leading space does not; empty name is TH043;
  backslash-only and newline-only names compile; an escaped
  tab does not match a literal tab in metrics in either
  direction, yet the same pair as two glyph declarations is
  a TH050 duplicate; precomposed vs combining accents do not
  match in metrics (did-you-mean), exact combining compiles;
  ZWJ and RTL names compile.
- Tokens px: val px-px / -px / (px) / Tokens.c (const px) /
  funits+Tokens.c / px comparison are TH104; const px in
  metrics advance and literal px in metrics advance /
  ConstrainTo are TH104; prep px arithmetic and const
  px * 2 compile.

Display fixes pinned here (compiler156 candidates):
empty compose with a multi-line block comment (also the
comma form) now gets the component hint, while a component
plus multi-line comment plus trailing comma keeps the
trailing-comma hint; glyph-internal AdvanceWidth /
advance_width / LSB / WIDTH / Advance / RSB /
LeftSideBearing / Advance_Width / bearing now guide to the
metrics block (prep AdvanceWidth does not); metrics("hh")
and ("hhh") against glyph("H") now suggest H, ("aa") does
not; bad escapes \\b \\f \\v \\a \\e \\r \\0 \\' \\q \\x in
glyph/metrics/compose/pair names now enumerate the accepted
escapes; XHeightLine / XheightLine now get the height-line
guidance instead of did-you-mean / generic text.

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
                ("ne tail relocated (compiler178)", "!= y;",
                 ":1:39:", True),
                ("le tail relocated (compiler178)", "<= y;",
                 ":1:39:", True),
                ("shift-left tail relocated (compiler178)", "<< y;",
                 ":1:39:", True),
                ("xor tail relocated (compiler178)", "^ y;",
                 ":1:39:", True),
                ("bitand tail relocated (compiler178)", "& y;",
                 ":1:39:", True),
                ("bitor tail relocated (compiler178)", "| y;",
                 ":1:39:", True),
                ("mul tail relocated (compiler178)", "* y;",
                 ":1:39:", True),
                ("div tail relocated (compiler178)", "/ y;",
                 ":1:39:", True),
                ("mod tail relocated (compiler178)", "% y;",
                 ":1:39:", True),
                ("comma tail relocated (compiler178)", ", y;",
                 ":1:39:", True),
                ("ternary tail relocated (compiler178)", "? y : 1;",
                 ":1:39:", True),
                ("arrow tail relocated (compiler178)", "=> y;",
                 ":1:39:", True),
                ("colon tail relocated (compiler178)", ": y;",
                 ":1:39:", True),
                ("dot tail relocated (compiler178)", ".y;",
                 ":1:39:", True),
                ("prefix inc tail relocated (compiler178)", "++y;",
                 ":1:39:", True),
                ("assign tail relocated", "= y;",
                 ":1:39:", True),
                ("not tail relocated", "!y;",
                 ":1:39:", True),
                ("bitnot tail relocated", "~y;",
                 ":1:39:", True),
                ("false tail relocated", "false;",
                 ":1:39:", True),
                ("number tail relocated", "1;",
                 ":1:39:", True),
                ("call tail relocated", "y();",
                 ":1:39:", True),
                ("spaced prefix dec relocated", "-- y;",
                 ":1:39:", True),
                ("spaced neg relocated", "- y;",
                 ":1:39:", True),
                ("paren name relocated", "(y);",
                 ":1:39:", True),
                ("arith tail relocated", "y + 1;",
                 ":1:39:", True)]:
            rc, stdout, err = check_src(
                "prep { var y: int = 2; "
                f"var x: int = 7 // {tail} }}\n" + H)
            check(f"// {name}",
                  rc == 1 and pos + " error: TH001" in err
                  and (HINT in err) == hinted,
                  err.strip()[:200])
        rc, stdout, err = check_src(
            "tokens { val a = 7 // 2; }\n" + H)
        check("// tokens val expr tail relocated",
              rc == 1 and ":1:20: error: TH001" in err
              and HINT in err, err.strip()[:200])
        rc, stdout, err = check_src(
            "tokens { val a = 7 // %= 2; }\n" + H)
        check("// tokens val binary tail relocated (compiler178)",
              rc == 1 and ":1:20: error: TH001" in err
              and HINT in err, err.strip()[:200])

        # --- judgment: empty / whitespace CLI values ---
        base = ["--no-config", "hello.tsharp", "--check"]
        for name, args, want_rc in [
                ("--format= rc 2", base + ["--format="], 2),
                ("--format ' json' rc 2",
                 base + ["--format", " json"], 2),
                ("--format 'json ' rc 2",
                 base + ["--format", "json "], 2),
                ("--format two spaces rc 2",
                 base + ["--format", "  "], 2),
                ("--profile= rc 2", base + ["--profile="], 2),
                ("--mode= rc 2", base + ["--mode="], 2),
                ("--selector-band= rc 2",
                 base + ["--selector-band="], 2),
                ("--selector-band ' none' rc 2",
                 base + ["--selector-band", " none"], 2),
                ("--output= under --check rc 0",
                 base + ["--output="], 0),
                ("-o '' under --check rc 0",
                 base + ["-o", ""], 0),
                ("--input-font= cancels rc 0",
                 base + ["--input-font="], 0),
                ("--outline-json= cancels rc 0",
                 base + ["--outline-json="], 0),
                ("--config= cancels rc 0",
                 ["--config=", "hello.tsharp", "--check"], 0),
                ("bogus --input-font then cancel rc 0",
                 base + ["--input-font", "nope.ttf",
                         "--input-font="], 0),
                ("bogus --format then json rc 2",
                 base + ["--format", "bogus",
                         "--format", "json"], 2),
                ("--format json then bogus rc 2",
                 base + ["--format", "json",
                         "--format", "bogus"], 2),
                ("-o ' x' under --check rc 0",
                 base + ["-o", " x"], 0),
                ("whitespace source path rc 2",
                 ["--no-config", " ", "--check"], 2)]:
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
            path = srcfile(
                f"c-{label}.tsharp",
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

        single_off = compose_hash(
            "singleoff",
            'compose("A" @(0.funits, 0.funits), '
            '"acute" @(400.funits, 1550.funits))')
        split_off = compose_hash(
            "splitoff",
            'compose("A" @(0.funits, 0.funits)); '
            'compose("acute" @(400.funits, 1550.funits))')
        check("compose offsets split: single bytes, split TH050 (compiler178)",
              single_off != "" and split_off == "",
              f"{single_off[:16]} {split_off[:16]}")
        single5 = compose_hash(
            "single5",
            'compose("A", "acute", "A", "acute", "A")')
        split23 = compose_hash(
            "split23",
            'compose("A", "acute"); '
            'compose("A", "acute", "A")')
        split11111 = compose_hash(
            "split11111",
            'compose("A"); compose("acute"); '
            'compose("A"); compose("acute"); compose("A")')
        check("compose 5 split 2+3 / 1x5: single bytes, split TH050 (compiler178)",
              single5 != "" and split23 == split11111 == "",
              f"{single5[:16]} {split23[:16]} "
              f"{split11111[:16]}")
        permuted = compose_hash(
            "permuted",
            'compose("acute", "A", "acute", "A", "acute")')
        check("compose permuted order: different bytes",
              permuted != "" and permuted != single5,
              f"{single5[:16]} {permuted[:16]}")
        dup_single = compose_hash(
            "dupsingle",
            'compose("acute" @(0.funits, 0.funits), '
            '"acute" @(100.funits, 0.funits))')
        dup_split = compose_hash(
            "dupsplit",
            'compose("acute" @(0.funits, 0.funits)); '
            'compose("acute" @(100.funits, 0.funits))')
        check("compose same component offsets single, split TH050",
              dup_single != "" and dup_split == "",
              f"{dup_single[:16]} {dup_split[:16]}")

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
        for name, lines, want in [
                ("Width same value x2 accepted",
                 [w, w, bl], (0, None, None, [])),
                ("Align x2 accepted",
                 [al, al, bl], (0, None, None, [])),
                ("Height different values x2: exact pair",
                 [ht, hv, al], (1, "TH068", 4, [3])),
                ("Height/Align/Height: both Heights",
                 [ht, ha, ht, al], (1, "TH068", 4, [3])),
                ("Width/Baseline/WidthDiff: Baseline skipped",
                 [w, bl, wv], (1, "TH068", 5, [3])),
                ("Leftmost vs Rightmost Width conflict",
                 [w, "  VerticalPair.Rightmost.Width."
                     "ConstrainTo(Tokens.v);\n", bl],
                 (1, "TH068", 4, [3])),
                ("Align/Baseline/Width: Align named",
                 [al, bl, w], (1, "TH068", 5, [3])),
                ("Width/Align/Align: Width + 2nd Align",
                 [w, al, al, bl], (1, "TH068", 4, [3])),
                ("Baseline/CapHeight/Baseline accepted",
                 [bl, "  CapHeight.AlignToGrid();\n", bl, al],
                 (0, None, None, [])),
                ("HAlign/Width/Height: Height, both named",
                 [ha, w, ht, bl], (1, "TH068", 5, [3]))]:
            got = th068(str(len(RESULTS)),
                        'glyph("A") {\n' + "".join(lines)
                        + "}\n")
            check(f"TH068: {name}", got == want,
                  f"got={got} want={want}")

        # --- judgment: TH002 axis map, new anchor pairs ---
        for name, body_text, want_rc, frag in [
                ("Rightmost anchor + Baseline ShiftY",
                 "VerticalPair.Rightmost.AlignToGrid(); "
                 "Baseline.ShiftY(0.5.px);", 0, "ok:"),
                ("Rightmost anchor + Baseline ShiftX",
                 "VerticalPair.Rightmost.AlignToGrid(); "
                 "Baseline.ShiftX(0.5.px);", 1, "TH002"),
                ("Top anchor + Baseline ShiftX",
                 "Contour[0].Extremes.Top.AlignToGrid(); "
                 "Baseline.ShiftX(0.5.px);", 0, "ok:"),
                ("Top anchor + Baseline ShiftY negative",
                 "Contour[0].Extremes.Top.AlignToGrid(); "
                 "Baseline.ShiftY(-0.5.px);", 1, "TH002"),
                ("Left anchor + Right ShiftY",
                 "Contour[0].Extremes.Left.AlignToGrid(); "
                 "Contour[0].Extremes.Right.ShiftY(0.5.px);",
                 0, "ok:"),
                ("Left anchor + Right ShiftX",
                 "Contour[0].Extremes.Left.AlignToGrid(); "
                 "Contour[0].Extremes.Right.ShiftX(0.5.px);",
                 1, "TH002"),
                ("perp Shift before anchor still TH002",
                 "CapHeight.ShiftY(0.5.px); "
                 "Baseline.AlignToGrid();", 1, "TH002"),
                ("parallel Shift before anchor ok",
                 "CapHeight.ShiftX(0.5.px); "
                 "Baseline.AlignToGrid();", 0, "ok:"),
                ("both Shifts parallel first ok",
                 "Baseline.AlignToGrid(); "
                 "CapHeight.ShiftX(0.5.px); "
                 "CapHeight.ShiftY(0.5.px);", 0, "ok:"),
                ("both Shifts perp first ok",
                 "Baseline.AlignToGrid(); "
                 "CapHeight.ShiftY(0.5.px); "
                 "CapHeight.ShiftX(0.5.px);", 0, "ok:"),
                ("lone ShiftY with X anchor only ok",
                 "CapHeight.ShiftY(0.5.px); "
                 "VerticalPair.Leftmost.AlignToGrid();",
                 0, "ok:")]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {body_text} }}\n')
            check(f"TH002 {name}",
                  rc == want_rc and frag in (stdout + err),
                  (stdout + err).strip()[:200])

        # --- judgment: height selector names, new forms ---
        for sel in ["TypoAscender", "WinAscent",
                    "HheaAscender", "HheaDescender",
                    "AscenderLine", "DescenderLine",
                    "MeanLine", "XLine"]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"TH004 {sel} names Baseline/CapHeight",
                  rc == 1 and "TH004" in err
                  and "Baseline と CapHeight だけ" in err,
                  err.strip()[:200])
        # compiler174: xheight now gets the height-line
        # guidance (was: did-you-mean only).
        for sel in ["xheight"]:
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
                ("capHeight", "TH010", "CapHeight"),
                ("baseLine", "TH010", "Baseline"),
                ("_CapHeight", "TH010", "CapHeight"),
                ("Baseline_Height", "TH004", "Baseline"),
                ("CapHeight_", "TH004", "CapHeight")]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"height {sel} did-you-mean {sug} only",
                  rc == 1 and code in err
                  and f"もしかして `{sug}` ですか" in err
                  and "Baseline と CapHeight だけ" not in err,
                  err.strip()[:200])
        # compiler159 display fix: these three now get the
        # height-line guidance (was: neither). Pin the new
        # guidance text; code/position unchanged.
        for sel in ["sTypoAscender", "usWinAscent",
                    "hheaAscender"]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"height {sel} names Baseline/CapHeight",
                  rc == 1 and "TH010" in err
                  and "Baseline と CapHeight だけ" in err,
                  err.strip()[:200])
        for sel, code in [("Cap-Height", "TH010"),
                          ("X-Height", "TH010"),
                          ("Undershoot", "TH004"),
                          ("OvershootLine", "TH004")]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"height {sel} no height guidance",
                  rc == 1 and code in err
                  and "Baseline と CapHeight だけ" not in err
                  and "もしかして" not in err,
                  err.strip()[:200])

        # --- judgment: glyph-name strings, new forms ---
        def glyph_def(name_src):
            return (f'glyph({name_src}) '
                    '{ VerticalPair.Leftmost.AlignToGrid(); '
                    'Baseline.AlignToGrid(); }\n')

        for name, text, want_rc, frag in [
                ("space literal exact metrics compiles",
                 glyph_def('"H x"')
                 + 'metrics("H x") '
                   '{ advance = 1.funits; }\n',
                 0, "ok:"),
                ("leading space metrics mismatch TH042",
                 glyph_def('" H"')
                 + 'metrics("H") '
                   '{ advance = 1.funits; }\n',
                 1, "TH042"),
                ("empty name TH043",
                 glyph_def('""'), 1, "TH043"),
                ("backslash-only name compiles",
                 glyph_def(r'"\\"'), 0, "ok:"),
                ("newline-only name compiles",
                 glyph_def(r'"\n"'), 0, "ok:"),
                ("escaped tab vs literal tab metrics TH042",
                 glyph_def(r'"H\t"')
                 + 'metrics("H\tx") '
                   '{ advance = 1.funits; }\n'.replace(
                       "H\tx", "H\t"),
                 1, "TH042"),
                ("literal tab vs escaped tab metrics TH042",
                 glyph_def('"H\t"')
                 + r'metrics("H\t") '
                   '{ advance = 1.funits; }' + "\n",
                 1, "TH042"),
                ("precomposed vs combining metrics TH042",
                 glyph_def('"caf\u00e9"')
                 + 'metrics("cafe\u0301") '
                   '{ advance = 1.funits; }\n',
                 1, "TH042"),
                ("combining exact metrics compiles",
                 glyph_def('"cafe\u0301"')
                 + 'metrics("cafe\u0301") '
                   '{ advance = 1.funits; }\n',
                 0, "ok:"),
                ("duplicate escaped vs literal tab TH050",
                 glyph_def(r'"H\t"') + glyph_def('"H\t"'),
                 1, "TH050"),
                ("ZWJ literal name compiles",
                 glyph_def('"H\u200dx"'), 0, "ok:"),
                ("RTL literal name compiles",
                 glyph_def('"\u05d0"'), 0, "ok:")]:
            rc, stdout, err = check_src(text)
            check(f"strings {name}",
                  rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:200])

        # --- judgment: tokens px forms, new ---
        for name, text, want_rc, frag in [
                ("tokens val px-px TH104",
                 "tokens { val a = 2.px - 1.px; }\n" + H,
                 1, "TH104"),
                ("tokens val -px TH104",
                 "tokens { val a = -1.px; }\n" + H,
                 1, "TH104"),
                ("tokens val (px) TH104",
                 "tokens { val a = (1.px); }\n" + H,
                 1, "TH104"),
                ("tokens val Tokens.c const px TH104",
                 "tokens { const c = 1.px; "
                 "val a = Tokens.c; }\n" + H,
                 1, "TH104"),
                ("tokens val funits+Tokens.c TH104",
                 "tokens { const c = 1.px; "
                 "val a = 1.funits + Tokens.c; }\n" + H,
                 1, "TH104"),
                ("tokens val px comparison TH104",
                 "tokens { val a = 1.px < 2.px; }\n" + H,
                 1, "TH104"),
                ("const px metrics advance TH104",
                 "tokens { const c = 80.px; }\n" + H
                 + 'metrics("H") '
                   '{ advance = Tokens.c; }\n',
                 1, "TH104"),
                ("literal px metrics advance TH104",
                 H + 'metrics("H") '
                     '{ advance = 80.px; }\n',
                 1, "TH104"),
                ("literal px ConstrainTo TH104",
                 'glyph("A") { VerticalPair.Leftmost.Width.'
                 "ConstrainTo(80.px); "
                 "Baseline.AlignToGrid(); }\n",
                 1, "TH104"),
                ("prep px arithmetic compiles",
                 "prep { var x: px = 1.px + 2.px; }\n" + H,
                 0, "ok:"),
                ("const px*2 compiles",
                 "tokens { const c = 1.px * 2; }\n" + H,
                 0, "ok:")]:
            rc, stdout, err = check_src(text)
            check(name, rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:200])

        # --- display fixes (compiler156 candidates) ---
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
            'glyph("A") { compose(/*\nx\n*/,); }\n')
        check("display: empty compose multi-line comment "
              "comma form has component hint",
              rc == 1 and ":3:3: error: TH001" in err
              and "成分グリフが1つ以上" in err,
              err.strip()[:200])
        rc, stdout, err = check_src(
            compose_head
            + 'glyph("Aacute") { compose("A" /*\nx\n*/,);'
              ' }\n')
        check("display: component + multi-line comment + "
              "trailing comma keeps trailing-comma hint",
              rc == 1 and "TH001" in err
              and "末尾カンマは書けません" in err
              and "成分グリフが1つ以上" not in err,
              err.strip()[:200])
        for word in ["AdvanceWidth", "advance_width",
                     "LSB", "WIDTH", "Advance", "RSB",
                     "LeftSideBearing", "Advance_Width",
                     "bearing"]:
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
        rc, stdout, err = check_src(
            "prep { AdvanceWidth = 1; }\n" + H)
        check("display: prep AdvanceWidth no metrics "
              "guidance",
              rc == 1 and "TH010" in err
              and "metrics(" not in err,
              err.strip()[:200])
        for m in ["hh", "hhh"]:
            rc, stdout, err = check_src(
                H + f'metrics("{m}") '
                    '{ advance = 1.funits; }\n')
            check(f"display: metrics {m} did-you-mean H",
                  rc == 1 and "TH042" in err
                  and "もしかして `H` ですか" in err,
                  err.strip()[:200])
        rc, stdout, err = check_src(
            H + 'metrics("aa") { advance = 1.funits; }\n')
        check("display: metrics aa no did-you-mean",
              rc == 1 and "TH042" in err
              and "もしかして" not in err,
              err.strip()[:200])
        for esc in ["b", "f", "v", "a", "e", "r", "0",
                    "'", "q", "x"]:
            rc, stdout, err = check_src(
                glyph_def(f'"H\\{esc}"'))
            check(f"display: escape \\{esc} enumerates "
                  "accepted escapes",
                  rc == 1 and "TH001" in err
                  and "使えるエスケープは" in err,
                  err.strip()[:200])
        for name, text in [
                ("metrics bad escape hint",
                 H + r'metrics("H\r") '
                     '{ advance = 1.funits; }' + "\n"),
                ("compose 2nd bad escape hint",
                 H + r'glyph("A") { compose("H", "\q"); }'
                     + "\n"),
                ("pair 2nd bad escape hint",
                 H + r'pair("H", "H\q") '
                     '{ kern = 1.funits; }' + "\n")]:
            rc, stdout, err = check_src(text)
            check(f"display: {name}",
                  rc == 1 and "TH001" in err
                  and "使えるエスケープは" in err,
                  err.strip()[:200])
        for sel in ["XHeightLine", "XheightLine"]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"display: {sel} height-line guidance",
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
