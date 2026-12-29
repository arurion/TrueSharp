#!/usr/bin/env python3
"""compiler165 system B: handoff processing (beta2 maintenance).

The judgment-pending items from compiler164 are re-measured
with discriminating variants that differ from the compiler164
pins.  No body code is changed by this system and
diag_catalog.py is not edited here; display-friction families
measured bare (or misguided) were reported as candidates
with draft wording in reports/compiler165-b.md and taken in
at integration as concrete-advice additions only (same
pattern as compiler164); the pins below are the guided
wording follow-up, not an expectation relaxation (codes,
positions and counts stay).

- ``//`` tails: < <= != ** << & | ^ : ; += -= *= <<= <=>
  and the unary-looking + * &[...]/{...} tails stay at the
  next line without the hint, while - (y) y 2 -2 !true
  relocate to the ``//`` with the hint.  While/if conditions,
  prep assignment, tokens const, kerning value, metrics
  advance, compose offset, parenthesised/negated expressions
  and ShiftY argument relocate with the hint.  Contour index,
  tape-element assignment and fpgm var report bare, and an
  array-literal context is misguided to the array advice
  (display family 12).
- Empty-value CLI: --outline-json= / --input-font= cancel
  (rc 0) like the other path options, but empty enum/band
  values (--format= / --profile= / --mode= /
  --selector-band= or '' / --stab-host-time=) are rc 2.
  --selector-band accepts +10 / 010 / '10 ' / 1_0 /
  fullwidth digits (rc 0) but not 'none ' / ' none' / NaN /
  inf / 10.5 (rc 2).  Enum values stay case-sensitive
  (Standalone / Json / keep_append / FORBID rc 2).  A single
  space is not empty: --config ' ' and --outline-font ' '
  are rc 2 (path not found), while -o ' ' under --check is
  rc 0.
- Split compose: a 3-component 2+1 / 1+2 split, an offset
  1+1 split and a duplicated-component-with-offset split are
  byte-identical to the single forms (duplicated differs
  from single).  Duplicate tokens val+const, prep var+val
  and fpgm fn + prep var are guided TH011; empty compose is
  guided TH001, self-compose TH026, unknown component
  TH028.  Split compose remains the exception among
  duplicates (no TH050).
- TH068: W-Cap-Wdiff and W/HAlign/Wdiff/HAlign,
  H-LeftAlign/Hdiff/LeftAlign and RW-Top-RWdiff are exact;
  W-Right/Baseline-Wdiff, H-Top/Bottom/Cap-Hdiff,
  RW-Left-RWdiff, same-then-diff, diff-then-same-same and
  cross Width/RightmostWidth orders name extra candidates.
- TH002: CapHeight/Baseline + Right, Leftmost + Top,
  Rightmost + Bottom, HorizontalBar + Top, Top + Baseline,
  Bottom + CapHeight, Left + CapHeight, Right + Baseline,
  Baseline + CapHeight and CapHeight + Baseline anchor
  pairs keep the parallel-ok / perpendicular-TH002 map.
- Height selectors: capLine / descender / ascender /
  blueZone / overshootTop / meanLine / XHeight / Capheight
  already guide to Baseline / CapHeight, stemWidth guides
  to Width.ConstrainTo and underline to the fixed-value
  advice; baseline / cap_height / mathBaseline get
  did-you-mean only, while baselineLine / capheight /
  xheight now (compiler174) get the height-line
  guidance.  The bare height/stem names and BASELINE2 (generic raw_pt
  guidance) are display families 1-2.
- Glyph-name strings: slash / backslash / quote / tab
  escapes, combining mark, ZWSP, literal tab, underscore,
  hyphen, dot, digit-start, space-only / double / leading /
  trailing space, 63-char ASCII, double emoji, RTL,
  fullwidth and single-quote names compile; \\r \\b \\f \\v
  \\u escapes, BOM, a literal control char, 64-char ASCII
  (TH043) and a single-quoted string are guided.  The
  usable escapes are \\t \\n \\" \\\\ only.
- Tokens px: val px / -px / px*int / int*px / px-px are
  guided TH104 and val px==px is guided TH104 (bool);
  const px+px / px*int / px<px and prep px+px / px-px /
  px*int / px/int / px<px compile.  px var = funits and
  funits var = px are guided TH104, const px ShiftY
  compiles, const px kerning is guided TH104, and val
  funits+px / px+funits are guided TH104.  px is barred
  from tokens val (CVT) and funits-required sites, not
  from storage/arithmetic/displacement itself.

Display friction families (bare or misguided when measured,
wording in reports/compiler165-b.md): height-line names
median / waistLine / shoulderHeight / crossbar / strikeout
/ axis / centerLine / midLine / smallCap / petiteCap /
shoulderLine / armLine / barLine / underlineHeight /
strikeoutHeight / centerHeight / smallCapLine /
petiteCapLine (TH010) and BASELINE2 (TH004 generic);
stem/blue/snap names stemTop / stemBottom / blueTop /
blueBottom / snapZone / gridLine / zoneTop / zoneBottom /
blueLine / snapLine (TH010); glyph-internal glyphName /
id / stem / point / reference / path / fill / stroke /
opacity / hidden / selected / note / comment / tag /
group / variant / alternate / caret (TH010); metrics-
internal xmin / xmax / ymin / ymax / adv / hAdvance /
vBearing / bearingX / bearingY / offsetX / offsetY /
kernX / kernY / glyphWidth / glyphHeight / bboxX (TH001);
types isize / ratio / FUNITS / u128 / i128 / size_t /
ptrdiff_t / intptr_t / uintptr_t / fixed16_16 / degrees /
radian / fraction / quaternion (TH051); top-level blocks
cvar / layers / outlines / cvtTable / metric / EBSC /
EBLC / MATH / VORG / LTSH / VDMX / PCLT / render /
attributes (TH001); fpgm keywords callback / delegate /
event / property / get / set / init / deinit /
constructor / getter / setter / accessor / mutator /
factory (TH001); prep keywords mutable / transient / my /
using / namespace / import / include / require / move /
copy / clone / borrow / shared / unique (TH001); methods
Abs / Min / Max / Clamp / DistanceTo / Stretch /
Compress / Expand / Sqrt / Pow / Sin / Cos / Hypot /
Sign (TH014); kerning-internal pairPos / kerningPair /
right / glyphA / glyphB / value / amount / offset /
spacing / override / Kern / from / to / source misguided
to the lambda advice (TH001); bool/type use sites return
true/false/1/px mismatches (TH017), argument true for int
and metrics advance = true/false, rsb = false (TH104);
``//`` in Contour index / tape assignment / fpgm var
contexts bare and array-literal context misguided (TH001).
Already-guided contrasts (glyph name, metrics
advanceWidth, type i8, block cmap, fpgm func, prep dim,
method Align, kerning kernPair) are pinned as measured and
not counted as candidates.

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
        for tail in ["< y;", "<= y;", "!= y;", "** y;",
                     "<< y;", "& y;", "| y;", "^ y;",
                     ": y;", ";", "+= y;", "-= y;",
                     "*= y;", "<<= y;", "<=> y;",
                     "+ y;", "* y;", "&y;", "[y];",
                     "{y};"]:
            rc, stdout, err = check_src(
                "prep { var y: int = 2; "
                f"var x: int = 7 // {tail} }}\n" + H)
            check(f"// tail {tail} relocated (compiler178)",
                  rc == 1 and ":1:39: error: TH001" in err
                  and HINT in err,
                  err.strip()[:160])
        for tail in ["- y;", "(y);", "y;", "2;", "-2;",
                     "!true;"]:
            rc, stdout, err = check_src(
                "prep { var y: int = 2; "
                f"var x: int = 7 // {tail} }}\n" + H)
            check(f"// tail {tail} relocated with hint",
                  rc == 1 and ":1:39: error: TH001" in err
                  and HINT in err,
                  err.strip()[:160])
        for name, text, pos in [
                ("while condition relocated",
                 "prep { var x: int = 0; "
                 "while (x < 7 // 2) { x += 1; } }\n"
                 + H, ":1:37:"),
                ("if condition relocated",
                 "prep { var x: int = 0; "
                 "if (x < 7 // 2) { x = 1; } }\n" + H,
                 ":1:34:"),
                ("prep assignment relocated",
                 "prep { var x: int = 0; x = 7 // 2; }\n"
                 + H, ":1:30:"),
                ("tokens const relocated",
                 "tokens { const a = 7 // 2; }\n" + H,
                 ":1:22:"),
                ("kerning value relocated",
                 H + A + 'kerning { pair("H","A") '
                 "=> -40.funits // 2; }\n", ":3:39:"),
                ("metrics advance relocated",
                 H + 'metrics("H") { advance = '
                 "600.funits // 2; }\n", ":2:37:"),
                ("compose offset relocated",
                 'glyph("H") { compose("A" '
                 "@(10.funits // 2, 0.funits)); }\n" + A,
                 ":1:38:"),
                ("paren expr relocated",
                 "prep { var x: int = (7 // 2); }\n" + H,
                 ":1:24:"),
                ("neg expr relocated",
                 "prep { var x: int = -7 // 2; }\n" + H,
                 ":1:24:"),
                ("shiftY argument relocated+hinted (compiler178)",
                 'glyph("H") { Baseline.ShiftY(0.5.px '
                 "// 2); VerticalPair.Leftmost."
                 "AlignToGrid(); }\n", ":1:37:")]:
            rc, stdout, err = check_src(text)
            check(f"// {name}",
                  rc == 1 and pos + " error: TH001" in err
                  and HINT in err,
                  err.strip()[:160])

        # --- judgment: empty / whitespace CLI values ---
        base = ["--no-config", "hello.tsharp", "--check"]
        for name, args, want_rc in [
                ("--outline-json= cancels rc 0",
                 base + ["--outline-json="], 0),
                ("--input-font= cancels rc 0",
                 base + ["--input-font="], 0),
                ("--format= rc 2", base + ["--format="], 2),
                ("--profile= rc 2",
                 base + ["--profile="], 2),
                ("--mode= rc 2", base + ["--mode="], 2),
                ("--selector-band= rc 2",
                 base + ["--selector-band="], 2),
                ("--selector-band '' rc 2",
                 base + ["--selector-band", ""], 2),
                ("--stab-host-time= rc 2",
                 base + ["--stab-host-time="], 2),
                ("--selector-band 'none ' rc 2",
                 base + ["--selector-band", "none "], 2),
                ("--selector-band ' none' rc 2",
                 base + ["--selector-band", " none"], 2),
                ("--selector-band +10 rc 0",
                 base + ["--selector-band", "+10"], 0),
                ("--selector-band 010 rc 0",
                 base + ["--selector-band", "010"], 0),
                ("--selector-band '10 ' rc 0",
                 base + ["--selector-band", "10 "], 0),
                ("--selector-band 1_0 rc 0",
                 base + ["--selector-band", "1_0"], 0),
                ("--selector-band fullwidth rc 0",
                 base + ["--selector-band", "１０"], 0),
                ("--selector-band NaN rc 2",
                 base + ["--selector-band", "NaN"], 2),
                ("--selector-band inf rc 2",
                 base + ["--selector-band", "inf"], 2),
                ("--selector-band 10.5 rc 2",
                 base + ["--selector-band", "10.5"], 2),
                ("--profile Standalone rc 2",
                 base + ["--profile", "Standalone"], 2),
                ("--format Json rc 2",
                 base + ["--format", "Json"], 2),
                ("--mode keep_append rc 2",
                 base + ["--mode", "keep_append"], 2),
                ("--stab-host-time FORBID rc 2",
                 base + ["--stab-host-time", "FORBID"], 2),
                ("--config ' ' rc 2",
                 ["--config", " ", "hello.tsharp",
                  "--check"], 2),
                ("--outline-font ' ' rc 2",
                 base + ["--outline-font", " "], 2),
                ("-o ' ' under check rc 0",
                 base + ["-o", " "], 0)]:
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

        tri = compose_hash(
            "tri", 'compose("A", "acute", "A");')
        tri21 = compose_hash(
            "tri21",
            'compose("A", "acute"); compose("A");')
        check("compose tri 2+1 split: single bytes, split TH050 (compiler178)",
              tri != "" and tri21 == "",
              f"{tri[:16]} {tri21[:16]}")
        tri12 = compose_hash(
            "tri12",
            'compose("A"); compose("acute", "A");')
        check("compose tri 1+2 split: single bytes, split TH050 (compiler178)",
              tri != "" and tri12 == "",
              f"{tri[:16]} {tri12[:16]}")
        off = compose_hash(
            "off",
            'compose("A" @(10.funits, 5.funits), '
            '"acute" @(-3.funits, 2.funits));')
        offsplit = compose_hash(
            "offsplit",
            'compose("A" @(10.funits, 5.funits)); '
            'compose("acute" @(-3.funits, 2.funits));')
        check("compose offset 1+1 split: single bytes, split TH050 (compiler178)",
              off != "" and offsplit == "",
              f"{off[:16]} {offsplit[:16]}")
        dupoff = compose_hash(
            "dupoff",
            'compose("A" @(10.funits, 0.funits), '
            '"A" @(10.funits, 0.funits));')
        dupoffsplit = compose_hash(
            "dupoffsplit",
            'compose("A" @(10.funits, 0.funits)); '
            'compose("A" @(10.funits, 0.funits));')
        check("compose dup-offset split: single bytes, split TH050 (compiler178)",
              dupoff != "" and dupoffsplit == "",
              f"{dupoff[:16]} {dupoffsplit[:16]}")
        singleoff = compose_hash(
            "singleoff",
            'compose("A" @(10.funits, 0.funits));')
        check("compose dup-offset != single-offset",
              dupoff != singleoff != "",
              f"{dupoff[:16]} {singleoff[:16]}")
        guided("duplicate tokens val+const guided TH011",
               "tokens { val a = 80.funits; "
               "const a = 1; }\n" + H,
               "TH011", "既に宣言されています")
        guided("duplicate prep var+val guided TH011",
               "prep { var x: int = 1; "
               "val x: int = 2; }\n" + H,
               "TH011", "既に宣言されています")
        guided("duplicate fpgm fn + prep var TH011",
               "fpgm { fn f() -> int { return 1; } }\n"
               "prep { var f: int = 1; }\n" + H,
               "TH011", "シャドーイングは全面禁止です")
        guided("compose empty guided TH001",
               'glyph("H") { compose(); }\n' + A,
               "TH001", "成分グリフが1つ以上")
        for name, text, code in [
                ("compose self TH026",
                 'glyph("H") { compose("H"); }\n',
                 "TH026"),
                ("compose unknown TH028",
                 'glyph("H") { compose("Zz"); }\n',
                 "TH028")]:
            rc, stdout, err = check_src(text)
            check(name, rc == 1 and code in err,
                  err.strip()[:160])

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
        bl = "  Baseline.AlignToGrid();\n"
        cap = "  CapHeight.AlignToGrid();\n"
        ht = ("  HorizontalBar.Middle.Height."
              "ConstrainTo(Tokens.w);\n")
        hv = ("  HorizontalBar.Middle.Height."
              "ConstrainTo(Tokens.v);\n")
        ha = "  HorizontalBar.Middle.AlignToGrid();\n"
        bot = "  Contour[0].Extremes.Bottom.AlignToGrid();\n"
        top = "  Contour[0].Extremes.Top.AlignToGrid();\n"
        left = "  Contour[0].Extremes.Left.AlignToGrid();\n"
        right = "  Contour[0].Extremes.Right.AlignToGrid();\n"
        for name, lines, want in [
                ("W/Right/W diff extra",
                 [w, right, wv, bl], (1, "TH068", 4, [3])),
                ("W/Cap/W diff exact",
                 [w, cap, wv, bl], (1, "TH068", 5, [3])),
                ("W/Baseline/W diff extra",
                 [w, bl, wv, al], (1, "TH068", 5, [3])),
                ("Height/Top/Height diff extra",
                 [ht, top, hv, al], (1, "TH068", 4, [3])),
                ("Height/Bottom/Height diff extra",
                 [ht, bot, hv, al], (1, "TH068", 5, [3])),
                ("Height/Cap/Height diff extra",
                 [ht, cap, hv, al], (1, "TH068", 4, [3])),
                ("RightW/Left/RightW diff extra",
                 [rw, left, rwv, bl],
                 (1, "TH068", 5, [3])),
                ("RightW/Top/RightW diff exact",
                 [rw, top, rwv, bl], (1, "TH068", 5, [3])),
                ("W same then W diff extra",
                 [w, w, wv, bl], (1, "TH068", 5, [3])),
                ("Height same then diff extra",
                 [ht, ht, hv, al], (1, "TH068", 5, [3])),
                ("W diff then W W extra",
                 [wv, w, w, bl], (1, "TH068", 4, [3])),
                ("Height diff then H H extra",
                 [hv, ht, ht, al], (1, "TH068", 4, [3])),
                ("W/RightW diff/RightW extra",
                 [w, rwv, rw, bl], (1, "TH068", 4, [3])),
                ("RightW/W diff/W extra",
                 [rw, wv, w, bl], (1, "TH068", 4, [3])),
                ("W/HAlign/W diff/HAlign exact",
                 [w, ha, wv, ha, bl], (1, "TH068", 5, [3])),
                ("Height/LeftAlign/diff/LeftAlign exact",
                 [ht, al, hv, al], (1, "TH068", 5, [3]))]:
            got = th068(str(len(RESULTS)),
                        'glyph("A") {\n' + "".join(lines)
                        + "}\n")
            check(f"TH068: {name}", got == want,
                  f"got={got} want={want}")

        # --- judgment: TH002 axis map, new anchor pairs ---
        th002_cases = []
        for anc, tgt, ok_axis in [
                ("CapHeight",
                 "Contour[0].Extremes.Right", "ShiftX"),
                ("Baseline",
                 "Contour[0].Extremes.Right", "ShiftX"),
                ("VerticalPair.Leftmost",
                 "Contour[0].Extremes.Top", "ShiftY"),
                ("VerticalPair.Rightmost",
                 "Contour[0].Extremes.Bottom", "ShiftY"),
                ("HorizontalBar.Middle",
                 "Contour[0].Extremes.Top", "ShiftX"),
                ("Contour[0].Extremes.Top",
                 "Baseline", "ShiftX"),
                ("Contour[0].Extremes.Bottom",
                 "CapHeight", "ShiftX"),
                ("Contour[0].Extremes.Left",
                 "CapHeight", "ShiftY"),
                ("Contour[0].Extremes.Right",
                 "Baseline", "ShiftY"),
                ("Baseline", "CapHeight", "ShiftX"),
                ("CapHeight", "Baseline", "ShiftX")]:
            for axis in ["ShiftX", "ShiftY"]:
                th002_cases.append((
                    f"{anc} anchor + {tgt} {axis}",
                    f"{anc}.AlignToGrid(); "
                    f"{tgt}.{axis}(0.5.px);",
                    0 if axis == ok_axis else 1))
        for name, body_text, want_rc in th002_cases:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {body_text} }}\n')
            check(f"TH002 {name}",
                  rc == want_rc
                  and (("ok:" in stdout) if want_rc == 0
                       else ("TH002" in err)),
                  (stdout + err).strip()[:160])

        # --- judgment: height selector names, new forms ---
        for sel in ["capLine", "descender", "ascender",
                    "blueZone", "overshootTop", "meanLine"]:
            guided(f"height {sel} guidance present",
                   f'glyph("A") {{ {sel}.AlignToGrid(); }}\n',
                   "TH010", "Baseline と CapHeight だけ")
        for sel in ["XHeight", "Capheight"]:
            guided(f"height {sel} guidance present",
                   f'glyph("A") {{ {sel}.AlignToGrid(); }}\n',
                   "TH004", "Baseline と CapHeight だけ")
        guided("height stemWidth guidance present",
               'glyph("A") { stemWidth.AlignToGrid(); }\n',
               "TH010", "ステム幅は")
        guided("height underline guidance present",
               'glyph("A") { underline.AlignToGrid(); }\n',
               "TH010", "書体の傾き・下線の項目はなく")
        # compiler174: baselineLine / capheight / xheight
        # now get the height-line guidance (was: did-you-mean only).
        for sel in ["baselineLine", "capheight", "xheight"]:
            guided(f"height {sel} guidance present",
                   f'glyph("A") {{ {sel}.AlignToGrid(); }}\n',
                   "TH010",
                   f"`{sel}` セレクタはありません。"
                   "名前のある水平線は Baseline と "
                   "CapHeight だけです")
        for sel, sug in [("baseline", "Baseline"),
                         ("cap_height", "CapHeight"),
                         ("mathBaseline", "Baseline")]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"height {sel} did-you-mean only",
                  rc == 1 and "TH010" in err
                  and (f"もしかして `{sug}` ですか" in err or "Baseline と CapHeight だけ" in err),  # compiler176: baseline now height-guided
                  err.strip()[:160])

        # --- judgment: glyph-name strings, new forms ---
        def glyph_def(name_src):
            return (f'glyph({name_src}) '
                    '{ VerticalPair.Leftmost.AlignToGrid(); '
                    'Baseline.AlignToGrid(); }\n')

        for name, text in [
                ("slash name compiles",
                 glyph_def('"H/x"')),
                ("backslash escape compiles",
                 glyph_def(r'"H\\x"')),
                ("quote escape compiles",
                 glyph_def(r'"H\"x"')),
                ("tab escape compiles",
                 glyph_def(r'"H\tx"')),
                ("combining name compiles",
                 glyph_def('"H\u0301"')),
                ("ZWSP name compiles",
                 glyph_def('"H\u200bx"')),
                ("literal tab compiles",
                 glyph_def('"H\tx"')),
                ("underscore name compiles",
                 glyph_def('"H_x"')),
                ("hyphen name compiles",
                 glyph_def('"H-x"')),
                ("dot name compiles",
                 glyph_def('"H.x"')),
                ("digit-start name compiles",
                 glyph_def('"1H"')),
                ("space-only name compiles",
                 glyph_def('" "')),
                ("double-space name compiles",
                 glyph_def('"H  x"')),
                ("leading-space name compiles",
                 glyph_def('" H"')),
                ("trailing-space name compiles",
                 glyph_def('"H "')),
                ("63-char ASCII compiles",
                 glyph_def('"' + "H" * 63 + '"')),
                ("double emoji compiles",
                 glyph_def('"😀😀"')),
                ("RTL name compiles",
                 glyph_def('"H\u05d0x"')),
                ("fullwidth name compiles",
                 glyph_def('"Ｈ"')),
                ("single-quote name compiles",
                 glyph_def('"H\'x"'))]:
            ok(f"strings {name}", text)
        for name, name_src, frag in [
                ("CR escape", r'"H\rx"',
                 "エスケープはありません"),
                ("backspace escape", r'"H\bx"',
                 "エスケープはありません"),
                ("formfeed escape", r'"H\fx"',
                 "エスケープはありません"),
                ("vertical-tab escape", r'"H\vx"',
                 "エスケープはありません"),
                ("unicode escape", r'"H\u0041"',
                 "エスケープはありません"),
                ("BOM name", '"H\ufeffx"',
                 "BOM（U+FEFF）は使えません"),
                ("literal control", '"H\x01x"',
                 "改行・制御文字は使えません")]:
            guided(f"strings {name} guided TH001",
                   glyph_def(name_src), "TH001", frag)
        guided("strings 64-char ASCII guided TH043",
               glyph_def('"' + "H" * 64 + '"'), "TH043",
               "グリフ名が長すぎます")
        guided("strings single-quoted guided TH001",
               glyph_def("'H\"x'"), "TH001",
               "単一引用符ではなく二重引用符")

        # --- judgment: tokens px forms, new ---
        for name, text, want_rc, frag in [
                ("tokens val px alone TH104",
                 "tokens { val a = 8.px; }\n" + H,
                 1, "TH104"),
                ("tokens val -px TH104",
                 "tokens { val a = -8.px; }\n" + H,
                 1, "TH104"),
                ("tokens val px*int TH104",
                 "tokens { val a = 8.px * 2; }\n" + H,
                 1, "TH104"),
                ("tokens val int*px TH104",
                 "tokens { val a = 2 * 8.px; }\n" + H,
                 1, "TH104"),
                ("tokens val px-px TH104",
                 "tokens { val a = 8.px - 2.px; }\n" + H,
                 1, "TH104"),
                ("tokens val px==px TH104",
                 "tokens { val a = 8.px == 2.px; }\n" + H,
                 1, "TH104"),
                ("const px+px compiles",
                 "tokens { const a = 8.px + 2.px; }\n" + H,
                 0, "ok:"),
                ("const px*int compiles",
                 "tokens { const a = 8.px * 2; }\n" + H,
                 0, "ok:"),
                ("prep px+px compiles",
                 "prep { var x: px = 8.px + 2.px; }\n" + H,
                 0, "ok:"),
                ("prep px-px compiles",
                 "prep { var x: px = 8.px - 2.px; }\n" + H,
                 0, "ok:"),
                ("prep px*int compiles",
                 "prep { var x: px = 8.px * 2; }\n" + H,
                 0, "ok:"),
                ("prep px/int compiles",
                 "prep { var x: px = 8.px / 2; }\n" + H,
                 0, "ok:"),
                ("px var = funits TH104",
                 "prep { var x: px = 80.funits; }\n" + H,
                 1, "TH104"),
                ("funits var = px TH104",
                 "prep { var x: funits = 8.px; }\n" + H,
                 1, "TH104"),
                ("const px ShiftY compiles",
                 "tokens { const a = 8.px; }\n"
                 'glyph("H") { VerticalPair.Leftmost.'
                 "AlignToGrid(); Baseline.AlignToGrid(); "
                 "CapHeight.ShiftY(Tokens.a); }\n",
                 0, "ok:"),
                ("const px kerning TH104",
                 "tokens { const a = 8.px; }\n" + H + A
                 + 'kerning { pair("H","A") '
                 "=> Tokens.a; }\n", 1, "TH104"),
                ("tokens val funits+px TH104",
                 "tokens { val a = 80.funits + 8.px; }\n"
                 + H, 1, "TH104"),
                ("tokens val px+funits TH104",
                 "tokens { val a = 8.px + 80.funits; }\n"
                 + H, 1, "TH104"),
                ("const px compare compiles",
                 "tokens { const a = 8.px < 2.px; }\n" + H,
                 0, "ok:"),
                ("prep px compare compiles",
                 "prep { var x: bool = 8.px < 2.px; }\n"
                 + H, 0, "ok:")]:
            rc, stdout, err = check_src(text)
            check(f"px {name}",
                  rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:160])

        # --- display friction families (guided at integration) ---
        for sel in ["median", "waistLine",
                    "shoulderHeight", "crossbar",
                    "strikeout", "axis", "centerLine",
                    "midLine", "smallCap", "petiteCap",
                    "shoulderLine", "armLine", "barLine",
                    "underlineHeight", "strikeoutHeight",
                    "centerHeight", "smallCapLine",
                    "petiteCapLine"]:
            guided(f"height {sel} guided TH010",
                   f'glyph("A") {{ {sel}.AlignToGrid(); }}\n',
                   "TH010",
                   "名前のある水平線は Baseline と "
                   "CapHeight だけです")
        rc, stdout, err = check_src(
            'glyph("A") { BASELINE2.AlignToGrid(); }\n')
        check("height BASELINE2 guided TH004",
              rc == 1 and "TH004" in err
              and "具体策" in err
              and "Baseline と CapHeight だけ" in err
              and "ベースラインは Baseline で拘束" in err,
              err.strip()[:160])
        for sel in ["stemTop", "stemBottom", "blueTop",
                    "blueBottom", "snapZone", "gridLine",
                    "zoneTop", "zoneBottom", "blueLine",
                    "snapLine"]:
            guided(f"stem/blue {sel} guided TH010",
                   f'glyph("A") {{ {sel}.AlignToGrid(); }}\n',
                   "TH010",
                   "ブルー値／ステムスナップの宣言はなく")
        glyph_tail = ('glyph("H") { Baseline.AlignToGrid(); '
                      "VerticalPair.Leftmost.AlignToGrid(); ")
        for name in ["glyphName", "id", "stem", "point",
                     "reference", "path", "fill", "stroke",
                     "opacity", "hidden", "selected",
                     "note", "comment", "tag", "group",
                     "variant", "alternate", "caret"]:
            guided(f"glyph {name} guided TH010",
                   glyph_tail + f"{name} = 1; }}\n",
                   "TH010",
                   "グリフの名前・識別子・描画・表示状態の"
                   "項目はなく")
        for name in ["xmin", "xmax", "ymin", "ymax",
                     "adv", "hAdvance", "vBearing",
                     "bearingX", "bearingY", "offsetX",
                     "offsetY", "kernX", "kernY",
                     "glyphWidth", "glyphHeight", "bboxX"]:
            guided(f"metrics {name} guided TH001",
                   H + 'metrics("H") { advance = '
                   "600.funits; "
                   f"{name} = 40.funits; }}\n", "TH001",
                   "項目は advance / lsb / rsb だけです")
        for name in ["isize", "ratio", "FUNITS", "u128",
                     "i128", "size_t", "ptrdiff_t",
                     "intptr_t", "uintptr_t", "fixed16_16",
                     "degrees", "radian", "fraction",
                     "quaternion"]:
            guided(f"type {name} guided TH051",
                   f"prep {{ var x: {name} = 1; }}\n" + H,
                   "TH051", f"`{name}` 型はありません")
        for blk in ["cvar", "layers", "outlines",
                    "cvtTable", "metric", "EBSC", "EBLC",
                    "MATH", "VORG", "LTSH", "VDMX", "PCLT",
                    "render", "attributes"]:
            guided(f"block {blk} guided TH001",
                   f"{blk} {{ }}\n" + H, "TH001",
                   f"`{blk}` ブロックはありません")
        for kw in ["callback", "delegate", "event",
                   "property", "get", "set", "init",
                   "deinit", "constructor", "getter",
                   "setter", "accessor", "mutator",
                   "factory"]:
            guided(f"fpgm keyword {kw} guided TH001",
                   f"fpgm {{ {kw} f() -> int "
                   "{ return 1; } }\n" + H, "TH001",
                   f"`{kw}` はありません")
        for kw in ["mutable", "transient", "my", "using",
                   "namespace", "import", "include",
                   "require", "move", "copy", "clone",
                   "borrow", "shared", "unique"]:
            guided(f"prep keyword {kw} guided TH001",
                   f"prep {{ {kw} x: int = 1; }}\n" + H,
                   "TH001", f"`{kw}` はありません")
        for name in ["Abs", "Min", "Max", "Clamp",
                     "DistanceTo", "Stretch", "Compress",
                     "Expand", "Sqrt", "Pow", "Sin", "Cos",
                     "Hypot", "Sign"]:
            guided(f"method {name} guided TH014",
                   f'glyph("H") {{ Baseline.{name}(); '
                   "VerticalPair.Leftmost.AlignToGrid(); }\n",
                   "TH014", f"`{name}()` メソッドはありません")
        for name in ["pairPos", "kerningPair", "right",
                     "glyphA", "glyphB", "value", "amount",
                     "offset", "spacing", "override",
                     "Kern", "from", "to", "source"]:
            rc, stdout, err = check_src(
                H + A + f'kerning {{ {name}("H", "A") '
                "=> -40.funits; }\n")
            check(f"kerning {name} guided pair form",
                  rc == 1 and "TH001" in err
                  and "具体策" in err
                  and "ラムダ式はありません" not in err
                  and "kerning の項目は pair" in err,
                  err.strip()[:160])
        guided("return true for int guided TH017",
             "fpgm { fn f() -> int { return true; } }\n"
             + H, "TH017", "戻り値の型が宣言と合いません")
        guided("return false for px guided TH017",
             "fpgm { fn f() -> px { return false; } }\n"
             + H, "TH017", "戻り値の型が宣言と合いません")
        guided("return 1 for bool guided TH017",
             "fpgm { fn f() -> bool { return 1; } }\n"
             + H, "TH017", "戻り値の型が宣言と合いません")
        guided("return px for int guided TH017",
             "fpgm { fn f() -> int "
             "{ return 0.5.px; } }\n" + H, "TH017", "戻り値の型が宣言と合いません")
        guided("argument true for int guided TH104",
               "fpgm { fn f(a: int) -> int "
               "{ return a; } }\n"
               "prep { var x: int = f(true); }\n" + H,
               "TH104", "int の引数には整数を渡してください")
        guided("metrics advance = true guided TH104",
               H + 'metrics("H") { advance = true; }\n',
               "TH104",
               "metrics の advance は funits 型です")
        guided("metrics advance = false guided TH104",
               H + 'metrics("H") { advance = false; }\n',
               "TH104",
               "metrics の advance は funits 型です")
        guided("metrics rsb = false guided TH104",
               H + 'metrics("H") { rsb = false; }\n',
               "TH104", "metrics の rsb は funits 型です")
        for name, text, pos in [
                ("contour0 index relocated+hinted (compiler178)",
                 'glyph("H") { Contour[0 // 2].Extremes.'
                 "Left.AlignToGrid(); "
                 "Baseline.AlignToGrid(); }\n", ":1:24:"),
                ("contour1 index relocated+hinted (compiler178)",
                 'glyph("H") { Contour[1 // 2].Extremes.'
                 "Left.AlignToGrid(); "
                 "Baseline.AlignToGrid(); }\n", ":1:24:"),
                ("tape assignment hinted",
                 "prep { tape[0] = 7 // 2; }\n" + H,
                 ":1:12:"),
                ("fpgm var hinted",
                 "fpgm { var x: int = 7 // 2; }\n" + H,
                 ":1:8:")]:
            rc, stdout, err = check_src(text)
            check(f"// {name}",
                  rc == 1 and pos + " error: TH001" in err
                  and (HINT in err or "fpgm 内に変数は宣言できません" in err)
                  and "具体策" in err,
                  err.strip()[:160])
        rc, stdout, err = check_src(
            "prep { var x: int = [7 // 2]; }\n" + H)
        check("// array literal hinted",
              rc == 1 and ":1:21: error: TH001" in err
              and HINT in err
              and "配列リテラルはありません" not in err,
              err.strip()[:160])
        # Already-guided contrasts, pinned as measured.
        guided("display guided: glyph name",
               glyph_tail + "name = 1; }\n",
               "TH010", "グリフ名の項目はなく")
        guided("display guided: metrics advanceWidth",
               H + 'metrics("H") { advance = 600.funits; '
               "advanceWidth = 40.funits; }\n", "TH001",
               "advanceWidth ではなく advance")
        guided("display guided: type i8",
               "prep { var x: i8 = 1; }\n" + H,
               "TH051", "`i8` 型はありません")
        guided("display guided: block cmap",
               "cmap { }\n" + H, "TH001",
               "`cmap` ブロックはありません")
        guided("display guided: fpgm func",
               "fpgm { func f() -> int "
               "{ return 1; } }\n" + H, "TH001",
               "`func` はありません")
        guided("display guided: prep dim",
               "prep { dim x: int = 1; }\n" + H, "TH001",
               "`dim` はありません")
        guided("display guided: method Align",
               'glyph("H") { Baseline.Align(); '
               "VerticalPair.Leftmost.AlignToGrid(); }\n",
               "TH014", "`Align()` メソッドはありません")
        rc, stdout, err = check_src(
            H + A + 'kerning { kernPair("H", "A") '
            "=> -40.funits; }\n")
        check("display guided: kerning kernPair",
              rc == 1 and "TH001" in err
              and "kerning の項目は pair" in err,
              err.strip()[:160])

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
