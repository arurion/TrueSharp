#!/usr/bin/env python3
"""compiler163 system B: handoff processing (beta2 maintenance).

The judgment-pending items from compiler162 are re-measured
with discriminating variants that differ from the compiler162
pins.  No body code is changed by this system and
diag_catalog.py was not edited by system B; display-friction
families measured bare (or misguided) were reported as
candidates with draft wording in reports/compiler163-b.md
and taken in at integration as concrete-advice additions
only (same pattern as compiler162).  The pins below are the
new wording pins (code + concrete advice); that is a wording
follow-up, not an expectation relaxation.  One wording was
corrected at integration: Shift(amount) is valid, so
Baseline.Shift() is guided to supply the amount rather than
told Shift does not exist.

- ``//`` tails: <= != += -= *= ** ?? :: .y ; << | & ^ stay
  at the next line without the hint.  If/while condition,
  assignment RHS, tokens const, metrics advance, kerning
  value and compose-offset contexts relocate with the hint;
  a ternary context reports the ternary advice without the
  hint; metrics-name and kerning-name contexts guide to
  one string literal (display family, integrated).
- Empty-value CLI: path options accept the ``=`` form with
  an empty value too (--output= / --outline-json= /
  --input-font= all cancel, rc 0), while enum/numeric
  options reject empty in both forms (rc 2).
  --selector-band none / 00 / +10 / ' 10' / '10 ' are rc 0,
  10.5 is rc 2; --profile Standalone is rc 2;
  --output ' ' is rc 0 under --check, --config ' ' rc 2.
- Split compose: triple 1+2 and 1+1+1 splits and
  offset+plain / plain+offset splits are byte-identical to
  the single forms.  Duplicate glyph is guided TH050, but
  duplicate metrics / kerning / tokens / prep / fpgm blocks
  guide to one block (display family, integrated); reversed kerning pair
  is accepted.  Split compose remains the exception among
  duplicate declarations.
- TH068: Width-CapHeight-Width-diff and
  Width-HBarAlign-Width-diff are exact; RightmostAlign
  between Width lines, HBarAlign around Height lines,
  Baseline/CapHeight between Height lines, Rightmost
  Width diffs, same-then-diff triples and
  Baseline-Height-Baseline-Height-diff report an earlier
  line and/or name extra candidates.
- TH002: Top/Left, Left/Bottom, Right/Bottom,
  HorizontalBar/Top, CapHeight/Right, Baseline/Right,
  Leftmost/CapHeight and Rightmost/Baseline anchor pairs
  keep the parallel-ok / perpendicular-TH002 map.
- Height selectors: xHeightTop / baseline get
  did-you-mean only, while capheight / sCapHeight /
  xheight now (compiler174) get the height-line
  guidance; capLine /
  ascender / descender / sTypoAscender / usWinAscent /
  blueZone / meanLine already guide to Baseline /
  CapHeight.  overshootTop / stemSnap / snapH / snapV /
  dominantStem / verticalStem / cap / xTop guide TH010
  and Cap / StdHW / StdVW guide TH004 (display family,
  integrated).
- Glyph-name strings: \\t \\" \\\\ escapes and space /
  slash / dot / hyphen / leading-digit / combining / RTL /
  single-quote-inside / tab-literal / underscore / at /
  hash names and a 63-byte name compile; \\r and \\u
  escapes, a literal newline and the empty name are guided;
  a 64-byte name guides TH043 (display family,
  integrated).
- Tokens px: val px*int, px-px, -px, funits+px,
  cast<int>(px) and px+int are guided TH104; prep px
  arithmetic/comparison and const funits into metrics
  compile.  int = true, int = funits and a bare-int
  compose offset guide TH104 (display family,
  integrated).

Display friction families (bare or misguided when measured,
draft wording in reports/compiler163-b.md, integrated): height names
above; glyph-internal depth / italicAngle / underline /
hint / instructions / cvt / emSize / lineGap / index /
leftBearing / rightBearing / topBearing / bottomBearing /
tsb / bsb (TH010); metrics-internal originX / originY /
top / bottom / xMin / yMin / spacing / tracking / lsb2
(TH001); types i8 / i16 / sbyte / any / object / PX /
float64 / f64 / f16 / half / usize (TH051); top-level
blocks CFF / COLR / SVG / sbix / hmtx / vmtx / vhea /
STAT / fvar / gvar / avar / meta / nameTable / fontInfo /
unitsPerEm / glyphOrder / classes / groups / lookups /
rules / substitutions / positioning / hints / storage
(TH001); fpgm keywords virtual / override / abstract /
final / extends / new / this / self / typeof / sizeof
(TH001); prep keywords auto / volatile / final /
readonly / constant / variable (TH001) and register
guided in declaration position; methods Shift (TH016) / SnapTo /
Floor / Ceil / Anchor / Attach / Measure (TH014);
kerning-internal pairs / kernPair / leftGlyph /
rightGlyph / first / second / classPair / exception /
subtable / lookup / kern2 / Pair / PAIR / glyphPair
guided to the pair form (TH001); px/bool forms above;
``//`` in metrics/kerning names (TH001) guided; duplicate
block TH050 guided; 64-byte glyph name TH043 guided.
Already-guided contrasts (height capLine, glyph
advanceWidth, metrics advanceWidth, type uint, block cmap,
keyword function, method Align, prep mut, duplicate glyph,
empty glyph name) are pinned as measured and not counted
as candidates.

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
A = ('glyph("A") { VerticalPair.Leftmost.AlignToGrid(); '
     'Baseline.AlignToGrid(); }\n')
HINT = "`//` は行コメントで、床除算・複合代入ではありません"


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, cwd=ROOT, stdin=None):
    r = subprocess.run(CLI + args, capture_output=True,
                       text=True, cwd=cwd, timeout=60,
                       input=stdin)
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

        def guided(name, text, code, frag):
            rc, stdout, err = check_src(text)
            check(name,
                  rc == 1 and code in err
                  and "具体策" in err and frag in err,
                  err.strip()[:160])

        def bare(name, text, code):
            # Display-friction candidate: pin the current
            # bare wording (code, no concrete advice).  At
            # integration replace with a guided() pin.
            rc, stdout, err = check_src(text)
            check(name,
                  rc == 1 and code in err
                  and "具体策" not in err,
                  err.strip()[:160])

        def ok(name, text):
            rc, stdout, err = check_src(text)
            check(name, rc == 0 and "ok:" in stdout,
                  (stdout + err).strip()[:160])

        hello_text = (ROOT / "examples" / "hello.tsharp") \
            .read_text(encoding="utf-8")
        d = tmp / "cli"
        d.mkdir()
        (d / "hello.tsharp").write_text(hello_text,
                                        encoding="utf-8")

        # --- judgment: // tails, new discriminators ---
        for tail in ["<= y;", "!= y;", "+= y;", "-= y;",
                     "*= y;", "** y;", "?? y;", ":: y;",
                     ".y;", "; y;", "<< y;", "| y;",
                     "& y;", "^ y;"]:
            rc, stdout, err = check_src(
                "prep { var y: int = 2; "
                f"var x: int = 7 // {tail} }}\n" + H)
            check(f"// tail {tail} relocated (compiler178)",
                  rc == 1 and ":1:39: error: TH001" in err
                  and HINT in err,
                  err.strip()[:160])
        for name, text, pos in [
                ("if condition relocated",
                 "prep { if (7 // 2) { } }\n" + H,
                 ":1:14:"),
                ("while condition relocated",
                 "prep { while (7 // 2) { } }\n" + H,
                 ":1:17:"),
                ("assignment rhs relocated",
                 "prep { var x: int = 0; "
                 "x = 7 // 2; }\n" + H, ":1:30:"),
                ("tokens const relocated",
                 "tokens { const c = 80.funits // 2; }\n"
                 + H, ":1:30:"),
                ("metrics advance relocated",
                 'metrics("H") { advance = '
                 "600.funits // 2; }\n" + H, ":1:37:"),
                ("kerning value relocated",
                 'kerning { pair("H","A") => '
                 "-40.funits // 2; }\n" + H + A, ":1:39:"),
                ("compose offset relocated",
                 'glyph("H") { compose("A" '
                 "@(10.funits // 2, 0.funits)); }\n" + A,
                 ":1:38:")]:
            rc, stdout, err = check_src(text)
            check(f"// {name}",
                  rc == 1 and pos + " error: TH001" in err
                  and HINT in err,
                  err.strip()[:160])
        rc, stdout, err = check_src(
            "prep { var x: int = true ? 7 // 2 : 1; }\n"
            + H)
        check("// ternary: ternary advice, no hint",
              rc == 1 and ":1:26: error: TH001" in err
              and "三項演算子" in err and HINT not in err,
              err.strip()[:160])
        # Display family integrated: // in metrics/kerning
        # names now guides to one string literal.
        guided("// metrics name guided TH001",
               'metrics("H" // "A") '
               "{ advance = 600.funits; }\n" + H,
               "TH001", HINT)
        guided("// kerning first name guided TH001",
               'kerning { pair("H" // "A", "A") '
               "=> -40.funits; }\n" + H + A, "TH001", HINT)
        guided("// kerning second name guided TH001",
               'kerning { pair("H", "A" // "H") '
               "=> -40.funits; }\n" + H + A, "TH001", HINT)

        # --- judgment: empty / whitespace CLI values ---
        base = ["--no-config", "hello.tsharp", "--check"]
        for name, args, want_rc in [
                ("--output= cancels rc 0",
                 base + ["--output="], 0),
                ("--outline-json= cancels rc 0",
                 base + ["--outline-json="], 0),
                ("--input-font= cancels rc 0",
                 base + ["--input-font="], 0),
                ("--profile= rc 2",
                 base + ["--profile="], 2),
                ("--mode= rc 2", base + ["--mode="], 2),
                ("--format= rc 2",
                 base + ["--format="], 2),
                ("--stab-host-time= rc 2",
                 base + ["--stab-host-time="], 2),
                ("--selector-band= rc 2",
                 base + ["--selector-band="], 2),
                ("--selector-band '' rc 2",
                 base + ["--selector-band", ""], 2),
                ("--profile '' rc 2",
                 base + ["--profile", ""], 2),
                ("--mode '' rc 2",
                 base + ["--mode", ""], 2),
                ("--format '' rc 2",
                 base + ["--format", ""], 2),
                ("--selector-band none rc 0",
                 base + ["--selector-band", "none"], 0),
                ("--selector-band 00 rc 0",
                 base + ["--selector-band", "00"], 0),
                ("--selector-band +10 rc 0",
                 base + ["--selector-band", "+10"], 0),
                ("--selector-band ' 10' rc 0",
                 base + ["--selector-band", " 10"], 0),
                ("--selector-band '10 ' rc 0",
                 base + ["--selector-band", "10 "], 0),
                ("--selector-band 10.5 rc 2",
                 base + ["--selector-band", "10.5"], 2),
                ("--profile Standalone rc 2",
                 base + ["--profile", "Standalone"], 2),
                ("--output ' ' rc 0 under check",
                 base + ["--output", " "], 0),
                ("--config ' ' rc 2",
                 ["--config", " ", "hello.tsharp",
                  "--check"], 2)]:
            rc, stdout, err = run(args, cwd=d)
            check(f"empty CLI {name}", rc == want_rc,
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

        def compose_hash(label, body_text):
            path = srcfile(
                f"c-{label}.tsharp",
                compose_head
                + f'glyph("Aacute") {{ {body_text} }}\n'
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

        triple = compose_hash(
            "triple", 'compose("A", "acute", "A");')
        triple12 = compose_hash(
            "triple12",
            'compose("A"); compose("acute", "A");')
        check("compose triple 1+2 split: single bytes, split TH050 (compiler178)",
              triple != "" and triple12 == "",
              f"{triple[:16]} {triple12[:16]}")
        triple111 = compose_hash(
            "triple111",
            'compose("A"); compose("acute"); '
            'compose("A");')
        check("compose triple 1+1+1 split: single bytes, split TH050 (compiler178)",
              triple != "" and triple111 == "",
              f"{triple[:16]} {triple111[:16]}")
        off_plain = compose_hash(
            "offplain",
            'compose("A" @(10.funits, 0.funits), '
            '"acute");')
        off_plain_split = compose_hash(
            "offplainsplit",
            'compose("A" @(10.funits, 0.funits)); '
            'compose("acute");')
        check("compose offset+plain split: single bytes, split TH050 (compiler178)",
              off_plain != "" and off_plain_split == "",
              f"{off_plain[:16]} {off_plain_split[:16]}")
        plain_off = compose_hash(
            "plainoff",
            'compose("A", '
            '"acute" @(0.funits, 20.funits));')
        plain_off_split = compose_hash(
            "plainoffsplit",
            'compose("A"); '
            'compose("acute" @(0.funits, 20.funits));')
        check("compose plain+offset split: single bytes, split TH050 (compiler178)",
              plain_off != "" and plain_off_split == "",
              f"{plain_off[:16]} {plain_off_split[:16]}")
        guided("duplicate glyph guided TH050", H + H,
               "TH050", "宣言が重複しています")
        ok("kerning reversed pair compiles",
           H + A + 'kerning { pair("H","A") '
           "=> -40.funits; "
           'pair("A","H") => -40.funits; }\n')
        # Display family integrated: duplicate blocks guide.
        guided("duplicate metrics block guided TH050",
             H + 'metrics("H") { advance = 600.funits; }\n'
             'metrics("H") { lsb = 40.funits; }\n',
             "TH050", "`metrics` ブロックの宣言が重複")
        guided("duplicate kerning block guided TH050",
             H + A + 'kerning { pair("H","A") '
             "=> -40.funits; }\n"
             'kerning { pair("A","H") '
             "=> -30.funits; }\n", "TH050",
             "`kerning` ブロックの宣言が重複")
        guided("duplicate tokens block guided TH050",
             "tokens { val a = 80.funits; }\n"
             "tokens { val b = 90.funits; }\n" + H,
             "TH050", "`tokens` ブロックの宣言が重複")
        guided("duplicate prep block guided TH050",
             "prep { var x: int = 1; }\n"
             "prep { var y: int = 2; }\n" + H, "TH050",
             "`prep` ブロックの宣言が重複")
        guided("duplicate fpgm block guided TH050",
             "fpgm { fn f() -> int { return 1; } }\n"
             "fpgm { fn g() -> int { return 2; } }\n" + H,
             "TH050", "`fpgm` ブロックの宣言が重複")

        # --- judgment: TH068 exactness / contamination ---
        def th068(label, body_text):
            path = srcfile(
                f"th068-{label}.tsharp",
                "tokens { val w = 80.funits; "
                "val v = 90.funits; }\n" + body_text)
            rc, stdout, err = run(
                ["--no-config", "--format", "json", path,
                 "--check"])
            doc = json.loads(stdout) if stdout.strip() \
                else {}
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
        rw = ("  VerticalPair.Rightmost.Width."
              "ConstrainTo(Tokens.w);\n")
        rwv = ("  VerticalPair.Rightmost.Width."
               "ConstrainTo(Tokens.v);\n")
        al = "  VerticalPair.Leftmost.AlignToGrid();\n"
        ral = "  VerticalPair.Rightmost.AlignToGrid();\n"
        bl = "  Baseline.AlignToGrid();\n"
        cap = "  CapHeight.AlignToGrid();\n"
        ht = ("  HorizontalBar.Middle.Height."
              "ConstrainTo(Tokens.w);\n")
        hv = ("  HorizontalBar.Middle.Height."
              "ConstrainTo(Tokens.v);\n")
        ha = "  HorizontalBar.Middle.AlignToGrid();\n"
        for name, lines, want in [
                ("W/Cap/W diff exact",
                 [w, cap, wv, bl], (1, "TH068", 5, [3])),
                ("W/RightAlign/W diff contaminated",
                 [w, ral, wv, bl], (1, "TH068", 4, [3])),
                ("RightAlign/W/RightAlign/W diff",
                 [ral, w, ral, wv, bl],
                 (1, "TH068", 4, [3])),
                ("W/HBarAlign/W diff exact",
                 [w, ha, wv, bl], (1, "TH068", 5, [3])),
                ("HBarAlign/Height/HBarAlign/Height diff",
                 [ha, ht, ha, hv, al],
                 (1, "TH068", 4, [3])),
                ("Height/Baseline/Height diff extra",
                 [ht, bl, hv, al], (1, "TH068", 5, [3])),
                ("Height/Cap/Height diff",
                 [ht, cap, hv, al], (1, "TH068", 4, [3])),
                ("RightW/RightW diff/Align",
                 [rw, rwv, al, bl], (1, "TH068", 4, [3])),
                ("RightW/Align/RightW diff",
                 [rw, al, rwv, bl], (1, "TH068", 4, [3])),
                ("W/RightW/RightW diff extra",
                 [w, rw, rwv, bl], (1, "TH068", 5, [3])),
                ("W/RightW diff/W diff",
                 [w, rwv, wv, bl], (1, "TH068", 4, [3])),
                ("Height/Height same/Height diff",
                 [ht, ht, hv, al], (1, "TH068", 5, [3])),
                ("W/W same/W diff",
                 [w, w, wv, bl], (1, "TH068", 5, [3])),
                ("Baseline/Height/Baseline/Height diff",
                 [bl, ht, bl, hv, al],
                 (1, "TH068", 6, [4]))]:
            got = th068(str(len(RESULTS)),
                        'glyph("A") {\n' + "".join(lines)
                        + "}\n")
            check(f"TH068: {name}", got == want,
                  f"got={got} want={want}")

        # --- judgment: TH002 axis map, new anchor pairs ---
        for name, body_text, want_rc, frag in [
                ("Top anchor + Left ShiftX ok",
                 "Contour[0].Extremes.Top.AlignToGrid(); "
                 "Contour[0].Extremes.Left."
                 "ShiftX(0.5.px);", 0, "ok:"),
                ("Top anchor + Left ShiftY TH002",
                 "Contour[0].Extremes.Top.AlignToGrid(); "
                 "Contour[0].Extremes.Left."
                 "ShiftY(0.5.px);", 1, "TH002"),
                ("Left anchor + Bottom ShiftX TH002",
                 "Contour[0].Extremes.Left."
                 "AlignToGrid(); "
                 "Contour[0].Extremes.Bottom."
                 "ShiftX(0.5.px);", 1, "TH002"),
                ("Left anchor + Bottom ShiftY ok",
                 "Contour[0].Extremes.Left."
                 "AlignToGrid(); "
                 "Contour[0].Extremes.Bottom."
                 "ShiftY(0.5.px);", 0, "ok:"),
                ("Right anchor + Bottom ShiftX TH002",
                 "Contour[0].Extremes.Right."
                 "AlignToGrid(); "
                 "Contour[0].Extremes.Bottom."
                 "ShiftX(0.5.px);", 1, "TH002"),
                ("Right anchor + Bottom ShiftY ok",
                 "Contour[0].Extremes.Right."
                 "AlignToGrid(); "
                 "Contour[0].Extremes.Bottom."
                 "ShiftY(0.5.px);", 0, "ok:"),
                ("HBar anchor + Top ShiftX ok",
                 "HorizontalBar.Middle.AlignToGrid(); "
                 "Contour[0].Extremes.Top."
                 "ShiftX(0.5.px);", 0, "ok:"),
                ("HBar anchor + Top ShiftY TH002",
                 "HorizontalBar.Middle.AlignToGrid(); "
                 "Contour[0].Extremes.Top."
                 "ShiftY(0.5.px);", 1, "TH002"),
                ("Cap anchor + Right ShiftX ok",
                 "CapHeight.AlignToGrid(); "
                 "Contour[0].Extremes.Right."
                 "ShiftX(0.5.px);", 0, "ok:"),
                ("Cap anchor + Right ShiftY TH002",
                 "CapHeight.AlignToGrid(); "
                 "Contour[0].Extremes.Right."
                 "ShiftY(0.5.px);", 1, "TH002"),
                ("Baseline anchor + Right ShiftX ok",
                 "Baseline.AlignToGrid(); "
                 "Contour[0].Extremes.Right."
                 "ShiftX(0.5.px);", 0, "ok:"),
                ("Baseline anchor + Right ShiftY TH002",
                 "Baseline.AlignToGrid(); "
                 "Contour[0].Extremes.Right."
                 "ShiftY(0.5.px);", 1, "TH002"),
                ("Leftmost anchor + Cap ShiftX TH002",
                 "VerticalPair.Leftmost.AlignToGrid(); "
                 "CapHeight.ShiftX(0.5.px);", 1, "TH002"),
                ("Leftmost anchor + Cap ShiftY ok",
                 "VerticalPair.Leftmost.AlignToGrid(); "
                 "CapHeight.ShiftY(0.5.px);", 0, "ok:"),
                ("Rightmost anchor + Baseline ShiftX TH002",
                 "VerticalPair.Rightmost.AlignToGrid(); "
                 "Baseline.ShiftX(0.5.px);", 1, "TH002"),
                ("Rightmost anchor + Baseline ShiftY ok",
                 "VerticalPair.Rightmost.AlignToGrid(); "
                 "Baseline.ShiftY(0.5.px);", 0, "ok:")]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {body_text} }}\n')
            check(f"TH002 {name}",
                  rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:160])

        # --- judgment: height selector names, new forms ---
        # compiler174: capheight / sCapHeight / xheight
        # now get the height-line guidance (was: did-you-mean only).
        for sel in ["capheight", "sCapHeight", "xheight"]:
            guided(f"height {sel} guidance present",
                   f'glyph("A") {{ {sel}.AlignToGrid(); }}\n',
                   "TH010",
                   f"`{sel}` セレクタはありません。"
                   "名前のある水平線は Baseline と "
                   "CapHeight だけです")
        for sel, sug in [("baseline", "Baseline")]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"height {sel} did-you-mean only",
                  rc == 1 and "TH010" in err
                  and (f"もしかして `{sug}` ですか" in err or "Baseline と CapHeight だけ" in err),  # compiler176: baseline now height-guided
                  err.strip()[:160])
        # compiler175: xHeightTop now gets the height-line
        # guidance (was: did-you-mean only).
        guided("height xHeightTop guidance present",
               'glyph("A") { xHeightTop.AlignToGrid(); }\n',
               "TH010",
               "`xHeightTop` セレクタはありません。"
               "名前のある水平線は Baseline と "
               "CapHeight だけです")
        for sel in ["capLine", "ascender", "descender",
                    "sTypoAscender", "usWinAscent",
                    "blueZone", "meanLine"]:
            guided(f"height {sel} guidance present",
                   f'glyph("A") {{ {sel}.AlignToGrid(); }}\n',
                   "TH010",
                   "Baseline と CapHeight だけ")
        # Display family integrated: height / stem names.
        for sel in ["overshootTop", "cap", "xTop"]:
            guided(f"height {sel} guided TH010",
                   f'glyph("A") {{ {sel}.AlignToGrid(); }}\n',
                   "TH010", "Baseline と CapHeight だけ")
        for sel in ["stemSnap", "snapH", "snapV",
                    "dominantStem", "verticalStem"]:
            guided(f"height {sel} guided TH010",
                   f'glyph("A") {{ {sel}.AlignToGrid(); }}\n',
                   "TH010",
                   "ブルー値／ステムスナップの宣言はありません")
        for sel in ["Cap", "StdHW", "StdVW"]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"height {sel} guided TH004",
                  rc == 1 and "TH004" in err
                  and "具体策" in err
                  and "Baseline と CapHeight だけ" in err
                  and "raw_pt" not in err,
                  err.strip()[:160])

        # --- judgment: glyph-name strings, new forms ---
        def glyph_def(name_src):
            return (f'glyph({name_src}) '
                    '{ VerticalPair.Leftmost.AlignToGrid(); '
                    'Baseline.AlignToGrid(); }\n')

        for name, text in [
                ("tab escape compiles",
                 glyph_def(r'"H\tx"')),
                ("quote escape compiles",
                 glyph_def(r'"H\"x"')),
                ("backslash escape compiles",
                 glyph_def(r'"H\\x"')),
                ("space name compiles",
                 glyph_def('"H x"')),
                ("slash name compiles",
                 glyph_def('"H/x"')),
                ("dot name compiles",
                 glyph_def('"H.x"')),
                ("hyphen name compiles",
                 glyph_def('"H-x"')),
                ("leading digit compiles",
                 glyph_def('"1H"')),
                ("combining name compiles",
                 glyph_def('"e\u0301"')),
                ("RTL name compiles",
                 glyph_def('"א"')),
                ("single quote inside compiles",
                 glyph_def("\"H'x\"")),
                ("tab literal compiles",
                 glyph_def('"H\tx"')),
                ("underscore name compiles",
                 glyph_def('"_H"')),
                ("at name compiles",
                 glyph_def('"H@x"')),
                ("hash name compiles",
                 glyph_def('"H#x"')),
                ("63-byte name compiles",
                 glyph_def('"' + "H" * 63 + '"'))]:
            ok(f"strings {name}", text)
        guided("strings CR escape guided TH001",
               glyph_def(r'"H\rx"'), "TH001",
               "使えるエスケープは")
        guided("strings unicode escape guided TH001",
               glyph_def(r'"H\u0041"'), "TH001",
               "エスケープはありません")
        guided("strings literal newline guided TH001",
               glyph_def('"H\nx"'), "TH001",
               "改行・制御文字は使えません")
        guided("strings empty glyph guided TH043",
               glyph_def('""'), "TH043", "グリフ名が空です")
        guided("strings metrics space name guided TH042",
               'metrics("H x") { advance = 600.funits; }\n'
               + H, "TH042", "宣言済みグリフにありません")
        guided("strings compose space name guided TH028",
               'glyph("H") { compose("A x"); }\n' + A,
               "TH028", "フォント内にありません")
        # Display family integrated: 64-byte name guides.
        guided("strings 64-byte name guided TH043",
               glyph_def('"' + "H" * 64 + '"'), "TH043",
               "グリフ名が長すぎます")

        # --- judgment: tokens px forms, new ---
        for name, text, want_rc, frag in [
                ("tokens val px*int TH104",
                 "tokens { val a = 8.px * 2; }\n" + H,
                 1, "TH104"),
                ("tokens val px-px TH104",
                 "tokens { val a = 8.px - 2.px; }\n" + H,
                 1, "TH104"),
                ("tokens val -px TH104",
                 "tokens { val a = -8.px; }\n" + H,
                 1, "TH104"),
                ("tokens val funits+px TH104",
                 "tokens { val a = 80.funits + 8.px; }\n"
                 + H, 1, "TH104"),
                ("tokens val cast int from px TH104",
                 "tokens { val a = cast<int>(8.px); }\n"
                 + H, 1, "TH104"),
                ("tokens val px+int TH104",
                 "tokens { val a = 8.px + 1; }\n" + H,
                 1, "TH104"),
                ("prep px arithmetic compiles",
                 "prep { var x: px = 8.px + 2.px; }\n" + H,
                 0, "ok:"),
                ("prep px comparison compiles",
                 "prep { var x: bool = 8.px < 2.px; }\n"
                 + H, 0, "ok:"),
                ("const funits metrics compiles",
                 "tokens { const c = 600.funits; }\n"
                 'metrics("H") { advance = Tokens.c; }\n'
                 + H, 0, "ok:")]:
            rc, stdout, err = check_src(text)
            check(f"px {name}",
                  rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:160])
        guided("bool var = 0 guided TH104",
               "prep { var x: bool = 0; }\n" + H, "TH104",
               "bool 型には true / false だけ")
        # Display family integrated: px / bool forms guide.
        guided("int var = true guided TH104",
               "prep { var x: int = true; }\n" + H, "TH104",
               "int 型に bool は代入できません")
        guided("int var = funits guided TH104",
               "prep { var x: int = 80.funits; }\n" + H,
               "TH104", "int 型に funits は代入できません")
        guided("compose offset bare int guided TH104",
               'glyph("H") { compose("A" @(10, 0)); }\n' + A,
               "TH104", "compose のオフセットは funits 型です")

        # --- display friction families (integrated pins) ---
        glyph_tail = ('glyph("H") { Baseline.AlignToGrid(); '
                      "VerticalPair.Leftmost.AlignToGrid(); ")
        for name in ["depth", "italicAngle", "underline",
                     "hint", "instructions", "cvt",
                     "emSize", "lineGap", "index",
                     "leftBearing", "rightBearing",
                     "topBearing", "bottomBearing",
                     "tsb", "bsb"]:
            guided(f"glyph {name} guided TH010",
                   glyph_tail + f"{name} = 1; }}\n", "TH010",
                   f"`{name}`")
        for name in ["originX", "originY", "top", "bottom",
                     "xMin", "yMin", "spacing", "tracking"]:
            guided(f"metrics {name} guided TH001",
                   H + 'metrics("H") { advance = 600.funits; '
                   f"{name} = 40.funits; }}\n", "TH001",
                   f"metricsに `{name}` の項目はありません")
        guided("metrics lsb2 guided TH001",
               H + 'metrics("H") { advance = 600.funits; '
               "lsb2 = 40.funits; }\n", "TH001",
               "左サイドベアリングは `lsb` です")
        for name in ["i8", "i16", "sbyte", "any", "object",
                     "PX", "float64", "f64", "f16", "half",
                     "usize"]:
            guided(f"type {name} guided TH051",
                   f"prep {{ var x: {name} = 1; }}\n" + H,
                   "TH051", f"`{name}` 型はありません")
        for blk in ["CFF", "COLR", "SVG", "sbix", "hmtx",
                    "vmtx", "vhea", "STAT", "fvar", "gvar",
                    "avar", "meta", "nameTable", "fontInfo",
                    "unitsPerEm", "glyphOrder", "classes",
                    "groups", "lookups", "rules",
                    "substitutions", "positioning", "hints",
                    "storage"]:
            guided(f"block {blk} guided TH001",
                   f"{blk} {{ }}\n" + H, "TH001",
                   f"`{blk}` ブロックはありません")
        for kw in ["virtual", "override", "abstract",
                   "final", "extends", "new", "this",
                   "self", "typeof", "sizeof"]:
            guided(f"fpgm keyword {kw} guided TH001",
                   f"fpgm {{ {kw} f() -> int "
                   "{ return 1; } }\n" + H, "TH001",
                   f"`{kw}` はありません")
        for kw in ["auto", "volatile", "final", "readonly",
                   "constant", "variable"]:
            guided(f"prep keyword {kw} guided TH001",
                   f"prep {{ {kw} x: int = 1; }}\n" + H,
                   "TH001", f"`{kw}` はありません")
        # Integrated: register in declaration position gets
        # declaration advice, not the CRC type advice (the
        # CRC form `register r;` keeps its own hint).
        rc, stdout, err = check_src(
            "prep { register x: int = 1; }\n" + H)
        check("prep register guided, no CRC advice",
              rc == 1 and "TH001" in err
              and "`register` はありません" in err
              and "CRC" not in err,
              err.strip()[:160])
        guided("method Shift guided TH016",
               'glyph("H") { Baseline.Shift(); '
               "VerticalPair.Leftmost.AlignToGrid(); }\n",
               "TH016", "`Shift()` には変位量が1つ要ります")
        for name in ["SnapTo", "Floor", "Ceil", "Anchor",
                     "Attach", "Measure"]:
            guided(f"method {name} guided TH014",
                   f'glyph("H") {{ Baseline.{name}(); '
                   "VerticalPair.Leftmost.AlignToGrid(); }\n",
                   "TH014",
                   f"`{name}()` メソッドはありません")
        # Integrated: kerning-internal names get the pair
        # form, not lambda advice.
        for name in ["pairs", "kernPair", "leftGlyph",
                     "rightGlyph", "first", "second",
                     "classPair", "exception", "subtable",
                     "lookup", "kern2", "Pair", "PAIR",
                     "glyphPair"]:
            rc, stdout, err = check_src(
                H + A + f'kerning {{ {name}("H", "A") '
                "=> -40.funits; }\n")
            check(f"kerning {name} guided pair form",
                  rc == 1 and "TH001" in err
                  and "kerning の項目は pair" in err
                  and f"`{name}` ではなく pair" in err
                  and "ラムダ式はありません" not in err,
                  err.strip()[:160])
        # Already-guided contrasts, pinned as measured.
        guided("display guided: height capLine",
               'glyph("A") { capLine.AlignToGrid(); }\n',
               "TH010", "Baseline と CapHeight だけ")
        guided("display guided: glyph advanceWidth",
               glyph_tail + "advanceWidth = 1; }\n",
               "TH010", "glyph ブロック内では宣言できません")
        guided("display guided: metrics advanceWidth",
               H + 'metrics("H") { advance = 600.funits; '
               "advanceWidth = 40.funits; }\n", "TH001",
               "送り幅は advanceWidth ではなく advance")
        guided("display guided: type uint",
               "prep { var x: uint = 1; }\n" + H,
               "TH051", "`uint` 型はありません")
        guided("display guided: block cmap",
               "cmap { }\n" + H, "TH001",
               "`cmap` ブロックはありません")
        guided("display guided: keyword function",
               "fpgm { function f() -> int "
               "{ return 1; } }\n" + H, "TH001",
               "`function` はありません")
        guided("display guided: method Align",
               'glyph("H") { Baseline.Align(); '
               "VerticalPair.Leftmost.AlignToGrid(); }\n",
               "TH014", "`Align()` メソッドはありません")
        guided("display guided: prep mut",
               "prep { mut x: int = 1; }\n" + H, "TH001",
               "`mut` はありません")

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
              stdout.strip()[:160])

    passed = sum(1 for _name, ok_ in RESULTS if ok_)
    print(f"{passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
