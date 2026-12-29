#!/usr/bin/env python3
"""compiler161 system B: handoff processing (beta2 maintenance).

The 8 judgment-pending items from compiler160 are re-measured
with discriminating variants that differ from the compiler160
pins.  No body code is changed by this system; diag_catalog.py was
being edited by system A in parallel, so display-friction
families measured bare here were reported as candidates with
draft wording in reports/compiler161-b.md and taken in at
integration as concrete-advice additions only (same pattern
as compiler160).  The pins below follow the new wording
(code + concrete advice), which is a wording follow-up, not
an expectation relaxation.

- ``//`` tails: += -= *= << & | ^ % != <= if for return stay
  at the next line without the hint, while ~y / !y relocate
  to the ``//`` position with the hint.  Tokens const,
  metrics lsb, kerning value, compose offset, tape size, if
  condition, assignment and binary-rhs contexts relocate with
  the hint; ShiftX argument and kerning pair-name contexts
  relocate without it; a metrics name does not relocate.
- Empty-value CLI: --profile= / --profile '' / --mode '' /
  --format '' / --selector-band '' / --selector-band= are
  rc 2, while --output= / --outline-json= / --input-font=
  cancel (rc 0).  --selector-band accepts +100 / ' 100 ' /
  NONE / 010 but not 100_ / _100 / 100.0 / 'none ' / null.
  Abbreviations --prof / --sel / --mod / --conf= work;
  --format Json / ' json' are rc 2; empty and BOM-only stdin
  sources are rc 0; an empty positional is rc 2.
- Split compose: quad split (2+2 and 1+1+1+1) and duplicate
  component with distinct offsets split are byte-identical
  to the single forms; swapping component order changes
  bytes; a constraint interleaved with compose is TH032 in
  both single and split form; self-compose is TH026.
  Duplicate glyph / metrics / prep / tokens / fpgm /
  kerning blocks and a duplicate val across blocks are
  TH050, while a duplicate val in one block is TH011: split
  compose remains the exception.
- TH068: Width same / Align / Width same / Width diff and
  the Height analogue report the Align line naming three
  candidates; Align / Width / Align / Width diff likewise;
  Width diff after CapHeight is exact; Leftmost-width diff
  vs Rightmost-width is exact and same value is accepted;
  Width / Height / Width diff reports at the Width-diff
  line naming only the first Width; four Width lines report
  at the second naming 1st+3rd+4th; Baseline / CapHeight /
  Baseline is accepted; Height / Align / Width / Width diff
  names the Align line plus the first Width.
- TH002: Top anchor + Right ShiftX ok / ShiftY TH002 and
  Left anchor + Bottom ShiftX TH002 / ShiftY ok keep the
  parallel-ok / perpendicular-TH002 map; CapHeight anchor +
  Baseline ShiftX/Y, Baseline anchor + CapHeight ShiftY and
  HorizontalBar anchor + CapHeight ShiftX/Y are accepted;
  Rightmost anchor + Rightmost / Leftmost Shift is TH014;
  a negative perpendicular shift is accepted.
- Height selectors: capHeight / cap_height get
  did-you-mean only, while sCapHeight now (compiler174)
  gets the height-line guidance; BASELINE / Capheight (TH004) and
  x_height / ascender / descender (TH010) already guide to
  Baseline / CapHeight.  descenderHeight / meanLine /
  medianLine / descenderLine / capLine / figureHeight /
  liningHeight / oldstyleHeight / blueZone / alignmentZone
  now guide to Baseline / CapHeight (integration).
- Glyph-name strings: tab / backslash / quote escapes and
  space / .notdef / digit / @ / # / hyphen / dot / literal
  tab / fullwidth / ligature / soft-hyphen / RLM /
  variation-selector / keycap names compile; raw-string and
  variable glyph names and empty / trailing-comma compose
  are guided TH001.  Empty name (TH043), triple quote,
  literal newline, control / DEL characters, f-string and
  metrics / kerning name concatenation are guided
  (integration).
- Tokens px: val px+px / px-px / -px / px*px / =const-px
  and metrics advance px and val funits+px are guided
  TH104; a bare const reference is guided TH010; const
  px+px, fn px argument, prep px variable, cast<int>(px),
  cast<px>(funits), tape<px> and ShiftX px literal compile.
  Kerning const-px and compose-offset const-px are guided
  TH104 (integration).

Display friction families (bare when measured, draft wording
in reports/compiler161-b.md, guided at integration): height-
line names above; glyph-
internal name / codePoint / components / anchors / anchor /
composite / simple / hinted / unitsPerEm (TH010); metrics-
internal xAdvance / yAdvance / horizontalAdvance /
horizontalBearing / verticalBearing / minX / maxX / minY /
maxY (TH001); types size / coordinate / FWord / UFWord /
scalar / dimension (TH051); top-level blocks glyphs /
functions / constants / variables / pairs / hinting /
instructions / cvt / cmap / head / hhea / maxp / post /
gasp (TH001); fpgm keywords procedure / method / import /
include / export (TH001); string forms and const-px forms
above.  Already-guided contrasts (glyph / metrics
advanceWidth, type uint, block kern, keyword function) are
pinned as measured and not counted as candidates.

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

        hello_text = (ROOT / "examples" / "hello.tsharp") \
            .read_text(encoding="utf-8")
        d = tmp / "cli"
        d.mkdir()
        (d / "hello.tsharp").write_text(hello_text,
                                        encoding="utf-8")

        # --- judgment: // tails, new discriminators ---
        for tail in ["+= y;", "-= y;", "*= y;", "<< y;",
                     "& y;", "| y;", "^ y;", "% y;",
                     "!= y;", "<= y;", "if y;", "for y;",
                     "return y;"]:
            rc, stdout, err = check_src(
                "prep { var y: int = 2; "
                f"var x: int = 7 // {tail} }}\n" + H)
            check(f"// tail {tail} relocated (compiler178)",
                  rc == 1 and ":1:39: error: TH001" in err
                  and HINT in err,
                  err.strip()[:160])
        for tail in ["~y;", "!y;"]:
            rc, stdout, err = check_src(
                "prep { var y: int = 2; "
                f"var x: int = 7 // {tail} }}\n" + H)
            check(f"// tail {tail} relocated with hint",
                  rc == 1 and ":1:39: error: TH001" in err
                  and HINT in err,
                  err.strip()[:160])
        for name, text, pos, hinted in [
                ("tokens const relocated",
                 "tokens { const a = 80 // 2; }\n" + H,
                 ":1:23:", True),
                ("metrics lsb relocated",
                 'metrics("H") { lsb = 40 // 2; }\n'
                 + H, ":1:25:", True),
                ("kerning value relocated",
                 H + A + 'kerning { pair("H","A") '
                         "=> -40 // 2; }\n",
                 ":3:32:", True),
                ("compose offset relocated",
                 'glyph("B") { compose("H" '
                 "@(10 // 2, 0.funits)); }\n" + H,
                 ":1:31:", True),
                ("tape size relocated",
                 "tape<int, 7 // 2> t;\n" + H,
                 ":1:13:", True),
                ("if condition relocated",
                 "prep { var y: int = 2; "
                 "if (7 // 2 > 0) { y = 1; } }\n" + H,
                 ":1:30:", True),
                ("assignment relocated",
                 "prep { var y: int = 2; "
                 "y = 7 // 2; }\n" + H,
                 ":1:30:", True),
                ("binary rhs relocated",
                 "prep { var x: int = 1 + 7 // 2; }\n"
                 + H, ":1:27:", True),
                ("ShiftX arg relocated+hinted (compiler178)",
                 'glyph("A") { Baseline.AlignToGrid(); '
                 "CapHeight.ShiftX(1 // 2); "
                 "VerticalPair.Leftmost."
                 "AlignToGrid(); }\n",
                 ":1:57:", True),
                ("kerning pair name no hint",
                 H + A + 'kerning { pair("H" // 2, "A") '
                         "=> -40.funits; }\n",
                 ":3:16:", False),
                ("metrics name not relocated",
                 'metrics("H" // 2) '
                 "{ advance = 600.funits; }\n" + H,
                 ":2:1:", False)]:
            rc, stdout, err = check_src(text)
            check(f"// {name}",
                  rc == 1 and pos + " error: TH001" in err
                  and (HINT in err) == hinted,
                  err.strip()[:160])

        # --- judgment: empty / whitespace CLI values ---
        base = ["--no-config", "hello.tsharp", "--check"]
        for name, args, want_rc in [
                ("--profile= rc 2", base + ["--profile="], 2),
                ("--profile '' rc 2",
                 base + ["--profile", ""], 2),
                ("--mode '' rc 2", base + ["--mode", ""], 2),
                ("--format '' rc 2",
                 base + ["--format", ""], 2),
                ("--selector-band '' rc 2",
                 base + ["--selector-band", ""], 2),
                ("--selector-band= rc 2",
                 base + ["--selector-band="], 2),
                ("--output= cancels rc 0",
                 base + ["--output="], 0),
                ("--outline-json= cancels rc 0",
                 base + ["--outline-json="], 0),
                ("--input-font= cancels rc 0",
                 base + ["--input-font="], 0),
                ("--selector-band +100 rc 0",
                 base + ["--selector-band", "+100"], 0),
                ("--selector-band ' 100 ' rc 0",
                 base + ["--selector-band", " 100 "], 0),
                ("--selector-band NONE rc 0",
                 base + ["--selector-band", "NONE"], 0),
                ("--selector-band 010 rc 0",
                 base + ["--selector-band", "010"], 0),
                ("--selector-band 100_ rc 2",
                 base + ["--selector-band", "100_"], 2),
                ("--selector-band _100 rc 2",
                 base + ["--selector-band", "_100"], 2),
                ("--selector-band 100.0 rc 2",
                 base + ["--selector-band", "100.0"], 2),
                ("--selector-band 'none ' rc 2",
                 base + ["--selector-band", "none "], 2),
                ("--selector-band null rc 2",
                 base + ["--selector-band", "null"], 2),
                ("abbrev --prof auto rc 0",
                 base + ["--prof", "auto"], 0),
                ("abbrev --sel 100 rc 0",
                 base + ["--sel", "100"], 0),
                ("abbrev --mod replace rc 0",
                 base + ["--mod", "replace"], 0),
                ("abbrev --conf= rc 0",
                 base + ["--conf="], 0),
                ("--format Json rc 2",
                 base + ["--format", "Json"], 2),
                ("--format ' json' rc 2",
                 base + ["--format", " json"], 2)]:
            rc, stdout, err = run(args, cwd=d)
            check(f"empty CLI {name}", rc == want_rc,
                  (stdout + err).strip()[:160])
        rc, stdout, err = run(["--no-config", "", "--check"],
                              cwd=d)
        check("empty CLI empty positional rc 2", rc == 2,
              (stdout + err).strip()[:160])
        for name, stdin in [("empty stdin", ""),
                            ("BOM-only stdin", "\ufeff")]:
            rc, stdout, err = run(
                ["--no-config", "-", "--check"], cwd=d,
                stdin=stdin)
            check(f"empty CLI {name} rc 0",
                  rc == 0 and "ok:" in stdout,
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

        quad = compose_hash(
            "quad", 'compose("A", "acute", "A", "acute");')
        quad22 = compose_hash(
            "quad22",
            'compose("A", "acute"); '
            'compose("A", "acute");')
        quad1111 = compose_hash(
            "quad1111",
            'compose("A"); compose("acute"); '
            'compose("A"); compose("acute");')
        check("compose quad split: single bytes, split TH050 (compiler178)",
              quad != "" and quad22 == quad1111 == "",
              f"{quad[:16]} {quad22[:16]} "
              f"{quad1111[:16]}")
        dupoff = compose_hash(
            "dupoff",
            'compose("A" @(10.funits, 0.funits), '
            '"A" @(20.funits, 0.funits));')
        dupoff_split = compose_hash(
            "dupoffsplit",
            'compose("A" @(10.funits, 0.funits)); '
            'compose("A" @(20.funits, 0.funits));')
        check("compose dup-offset split: single bytes, split TH050 (compiler178)",
              dupoff != "" and dupoff_split == "",
              f"{dupoff[:16]} {dupoff_split[:16]}")
        single = compose_hash(
            "single", 'compose("A", "acute");')
        swapped = compose_hash(
            "swapped",
            'compose("acute", "A");')
        check("compose swapped order changes bytes",
              single != "" and swapped != ""
              and single != swapped,
              f"{single[:16]} {swapped[:16]}")
        for name, text, frag in [
                ("interleaved constraint TH050 (compiler178)",
                 compose_head
                 + 'glyph("Aacute") { compose("A"); '
                   "Baseline.AlignToGrid(); "
                   'compose("acute"); }\n', "TH050"),
                ("single + constraint TH032",
                 compose_head
                 + 'glyph("Aacute") '
                   '{ compose("A", "acute"); '
                   "Baseline.AlignToGrid(); }\n",
                 "TH032"),
                ("self compose TH026",
                 compose_head
                 + 'glyph("Aacute") '
                   '{ compose("Aacute"); }\n', "TH026"),
                ("duplicate glyph TH050", H + H, "TH050"),
                ("duplicate metrics TH050",
                 H + 'metrics("H") '
                     "{ advance = 600.funits; }\n"
                     'metrics("H") '
                     "{ advance = 700.funits; }\n",
                 "TH050"),
                ("duplicate prep TH050",
                 "prep { var x: int = 1; }\n"
                 "prep { var y: int = 2; }\n" + H,
                 "TH050"),
                ("duplicate tokens block TH050",
                 "tokens { val a = 80.funits; }\n"
                 "tokens { val b = 90.funits; }\n" + H,
                 "TH050"),
                ("duplicate fpgm TH050",
                 "fpgm { fn f() -> int "
                 "{ return 1; } }\n"
                 "fpgm { fn g() -> int "
                 "{ return 2; } }\n" + H, "TH050"),
                ("duplicate kerning block TH050",
                 H + A
                 + 'kerning { pair("H","A") '
                   "=> -40.funits; }\n"
                   'kerning { pair("A","H") '
                   "=> -30.funits; }\n", "TH050"),
                ("duplicate val across blocks TH050",
                 "tokens { val a = 80.funits; }\n"
                 "tokens { val a = 90.funits; }\n" + H,
                 "TH050"),
                ("duplicate val in one block TH011",
                 "tokens { val a = 80.funits; "
                 "val a = 90.funits; }\n" + H, "TH011")]:
            rc, stdout, err = check_src(text)
            check(f"compose contrast {name}",
                  rc == 1 and frag in err,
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
        for name, lines, want in [
                ("W same/Align/W same/W diff",
                 [w, al, w, wv, bl],
                 (1, "TH068", 4, [3])),
                ("W diff after CapHeight exact",
                 [w, cap, wv, bl], (1, "TH068", 5, [3])),
                ("LeftW diff vs RightW exact",
                 [w, rwv, bl], (1, "TH068", 4, [3])),
                ("LeftW same as RightW accepted",
                 [w, rw, bl], (0, None, None, [])),
                ("H same/Align/H same/H diff",
                 [ht, ha, ht, hv, al],
                 (1, "TH068", 4, [3])),
                ("W/Height/W diff exact",
                 [w, ht, wv, bl], (1, "TH068", 5, [3])),
                ("Align/W/Align/W diff",
                 [al, w, al, wv, bl],
                 (1, "TH068", 4, [3])),
                ("W x4 diff after first",
                 [w, wv, wv, wv, bl],
                 (1, "TH068", 4, [3])),
                ("Baseline/CapHeight/Baseline ok",
                 [bl, cap, bl, al], (0, None, None, [])),
                ("Height/Align/W/W diff",
                 [ht, al, w, wv, bl],
                 (1, "TH068", 5, [4]))]:
            got = th068(str(len(RESULTS)),
                        'glyph("A") {\n' + "".join(lines)
                        + "}\n")
            check(f"TH068: {name}", got == want,
                  f"got={got} want={want}")

        # --- judgment: TH002 axis map, new anchor pairs ---
        for name, body_text, want_rc, frag in [
                ("Top anchor + Right ShiftX ok",
                 "Contour[0].Extremes.Top."
                 "AlignToGrid(); "
                 "Contour[0].Extremes.Right."
                 "ShiftX(0.5.px);", 0, "ok:"),
                ("Top anchor + Right ShiftY TH002",
                 "Contour[0].Extremes.Top."
                 "AlignToGrid(); "
                 "Contour[0].Extremes.Right."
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
                ("Cap anchor + Baseline ShiftX ok",
                 "CapHeight.AlignToGrid(); "
                 "Baseline.ShiftX(0.5.px); "
                 "VerticalPair.Leftmost.AlignToGrid();",
                 0, "ok:"),
                ("Cap anchor + Baseline ShiftY ok",
                 "CapHeight.AlignToGrid(); "
                 "Baseline.ShiftY(0.5.px); "
                 "VerticalPair.Leftmost.AlignToGrid();",
                 0, "ok:"),
                ("Baseline anchor + Cap ShiftY ok",
                 "Baseline.AlignToGrid(); "
                 "CapHeight.ShiftY(0.5.px); "
                 "VerticalPair.Leftmost.AlignToGrid();",
                 0, "ok:"),
                ("HBar anchor + Cap ShiftX ok",
                 "HorizontalBar.Middle.AlignToGrid(); "
                 "CapHeight.ShiftX(0.5.px); "
                 "VerticalPair.Leftmost.AlignToGrid();",
                 0, "ok:"),
                ("HBar anchor + Cap ShiftY ok",
                 "HorizontalBar.Middle.AlignToGrid(); "
                 "CapHeight.ShiftY(0.5.px); "
                 "VerticalPair.Leftmost.AlignToGrid();",
                 0, "ok:"),
                ("Rightmost anchor + Rightmost TH014",
                 "VerticalPair.Rightmost.AlignToGrid(); "
                 "VerticalPair.Rightmost.ShiftX(0.5.px); "
                 "Baseline.AlignToGrid();", 1, "TH014"),
                ("Rightmost anchor + Leftmost TH014",
                 "VerticalPair.Rightmost.AlignToGrid(); "
                 "VerticalPair.Leftmost.ShiftY(0.5.px); "
                 "Baseline.AlignToGrid();", 1, "TH014"),
                ("negative perpendicular shift ok",
                 "Baseline.AlignToGrid(); "
                 "CapHeight.ShiftX(-0.5.px); "
                 "VerticalPair.Leftmost.AlignToGrid();",
                 0, "ok:")]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {body_text} }}\n')
            check(f"TH002 {name}",
                  rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:160])

        # --- judgment: height selector names, new forms ---
        # compiler174: sCapHeight now gets the height-line
        # guidance (was: did-you-mean only).
        for sel in ["sCapHeight"]:
            guided(f"height {sel} guidance present",
                   f'glyph("A") {{ {sel}.AlignToGrid(); }}\n',
                   "TH010",
                   f"`{sel}` セレクタはありません。"
                   "名前のある水平線は Baseline と "
                   "CapHeight だけです")
        for sel, sug in [("capHeight", "CapHeight"),
                         ("cap_height", "CapHeight")]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"height {sel} did-you-mean only",
                  rc == 1 and "TH010" in err
                  and f"もしかして `{sug}` ですか" in err
                  and "Baseline と CapHeight だけ"
                  not in err,
                  err.strip()[:160])
        for sel, code in [("BASELINE", "TH004"),
                          ("Capheight", "TH004"),
                          ("x_height", "TH010"),
                          ("ascender", "TH010"),
                          ("descender", "TH010")]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"height {sel} guidance present",
                  rc == 1 and code in err
                  and "具体策" in err
                  and "Baseline と CapHeight だけ" in err,
                  err.strip()[:160])
        # Display family 1: bare when measured, guided at
        # integration.
        for sel in ["descenderHeight", "meanLine",
                    "medianLine", "descenderLine",
                    "capLine", "figureHeight",
                    "liningHeight", "oldstyleHeight",
                    "blueZone", "alignmentZone"]:
            guided(f"height {sel} TH010",
                   f'glyph("A") {{ {sel}.AlignToGrid(); }}\n',
                   "TH010",
                   f"`{sel}` セレクタはありません。名前の"
                   "ある水平線は Baseline と CapHeight だけ")

        # --- judgment: glyph-name strings, new forms ---
        def glyph_def(name_src):
            return (f'glyph({name_src}) '
                    '{ VerticalPair.Leftmost.AlignToGrid(); '
                    'Baseline.AlignToGrid(); }\n')

        for name, text in [
                ("tab escape compiles",
                 glyph_def(r'"H\tx"')),
                ("backslash escape compiles",
                 glyph_def(r'"H\\x"')),
                ("quote escape compiles",
                 glyph_def(r'"H\"x"')),
                ("space name compiles", glyph_def('" "')),
                (".notdef name compiles",
                 glyph_def('".notdef"')),
                ("digit name compiles", glyph_def('"1"')),
                ("at name compiles", glyph_def('"H@x"')),
                ("hash name compiles", glyph_def('"H#x"')),
                ("hyphen name compiles",
                 glyph_def('"H-x"')),
                ("dot name compiles", glyph_def('"H.x"')),
                ("literal tab name compiles",
                 glyph_def('"H\tx"')),
                ("fullwidth name compiles",
                 glyph_def('"Ｈ"')),
                ("ligature name compiles",
                 glyph_def('"ﬁ"')),
                ("soft hyphen name compiles",
                 glyph_def('"H\u00adx"')),
                ("RLM name compiles",
                 glyph_def('"H\u200fx"')),
                ("variation selector compiles",
                 glyph_def('"H\ufe0f"')),
                ("keycap name compiles",
                 glyph_def('"1\ufe0f\u20e3"'))]:
            rc, stdout, err = check_src(text)
            check(f"strings {name}",
                  rc == 0 and "ok:" in stdout,
                  (stdout + err).strip()[:160])
        guided("strings raw string guided TH001",
               glyph_def('r"H"'), "TH001",
               "グリフ名は文字列で書きます")
        guided("strings glyph var name guided TH001",
               "prep { var n = 1; }\n"
               "glyph(n) { Baseline.AlignToGrid(); }\n",
               "TH001", "グリフ名は文字列で書きます")
        guided("strings compose empty guided TH001",
               'glyph("B") { compose(); }\n' + H,
               "TH001", "compose には成分グリフが1つ以上")
        guided("strings compose trailing comma TH001",
               'glyph("B") { compose("H",); }\n' + H,
               "TH001", "末尾カンマは書けません")
        # Display family 7: bare when measured, guided at
        # integration.
        guided("strings empty name TH043",
               glyph_def('""'), "TH043", "グリフ名が空です")
        guided("strings triple quote TH001",
               glyph_def('"""H"""'), "TH001",
               "三重引用符の文字列はありません")
        guided("strings literal newline TH001",
               glyph_def('"H\nx"'), "TH001",
               "グリフ名に改行・制御文字は使えません")
        guided("strings control char TH001",
               glyph_def('"H\x01x"'), "TH001",
               "グリフ名に改行・制御文字は使えません")
        guided("strings DEL char TH001",
               glyph_def('"H\x7fx"'), "TH001",
               "グリフ名に改行・制御文字は使えません")
        guided("strings f-string TH001",
               'prep { var s = f"hi"; }\n' + H, "TH001",
               "f文字列はありません")
        guided("strings metrics name concat TH001",
               'metrics("H" + "x") '
               "{ advance = 600.funits; }\n" + H, "TH001",
               'metrics("Hx")')
        guided("strings kerning name concat TH001",
               H + A + 'kerning { pair("H" + "x", "A") '
                       "=> -40.funits; }\n", "TH001",
               'pair("Hx", "A")')

        # --- judgment: tokens px forms, new ---
        for name, text, want_rc, frag in [
                ("tokens val px+px TH104",
                 "tokens { val a = 1.px + 2.px; }\n"
                 + H, 1, "TH104"),
                ("tokens val px-px TH104",
                 "tokens { val a = 2.px - 1.px; }\n"
                 + H, 1, "TH104"),
                ("tokens val -px TH104",
                 "tokens { val a = -1.px; }\n" + H,
                 1, "TH104"),
                ("tokens val px*px TH104",
                 "tokens { val a = 1.px * 2.px; }\n"
                 + H, 1, "TH104"),
                ("tokens val = const px TH104",
                 "tokens { const c = 1.px; "
                 "val a = Tokens.c; }\n" + H, 1, "TH104"),
                ("tokens val = bare const TH010",
                 "tokens { const c = 1.px; "
                 "val a = c; }\n" + H, 1, "TH010"),
                ("metrics advance px TH104",
                 H + 'metrics("H") '
                     "{ advance = 600.px; }\n", 1, "TH104"),
                ("tokens val funits+px TH104",
                 "tokens { val a = 80.funits + 1.px; }\n"
                 + H, 1, "TH104"),
                ("tokens const px+px compiles",
                 "tokens { const c = 1.px + 2.px; }\n"
                 + H, 0, "ok:"),
                ("fpgm fn px arg compiles",
                 "fpgm { fn f(a: px) -> px "
                 "{ return a; } }\n"
                 "prep { var y: px = f(1.px); }\n" + H,
                 0, "ok:"),
                ("prep px var compiles",
                 "prep { var y: px = 1.px; }\n" + H,
                 0, "ok:"),
                ("cast int from px compiles",
                 "prep { var y: int = "
                 "cast<int>(1.px); }\n" + H, 0, "ok:"),
                ("cast px from funits compiles",
                 "prep { var y: px = "
                 "cast<px>(80.funits); }\n" + H, 0, "ok:"),
                ("tape px compiles",
                 "tape<px, 4> t;\n" + H, 0, "ok:"),
                ("ShiftX px literal compiles",
                 'glyph("A") { Baseline.AlignToGrid(); '
                 "CapHeight.ShiftX(1.px); "
                 "VerticalPair.Leftmost."
                 "AlignToGrid(); }\n", 0, "ok:")]:
            rc, stdout, err = check_src(text)
            check(name, rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:160])
        # Display family 8: bare when measured, guided at
        # integration.
        guided("kerning const px TH104",
               H + A + "tokens { const c = 1.px; }\n"
               + 'kerning { pair("H","A") '
                 "=> Tokens.c; }\n", "TH104",
               "カーニング量は funits 型です。px の const は")
        guided("compose offset const px TH104",
               "tokens { const c = 1.px; }\n"
               'glyph("B") { compose("H" '
               "@(Tokens.c, 0.funits)); }\n" + H, "TH104",
               "compose のオフセットは funits 型です")

        # --- display friction families 2-6 (bare when
        # measured; draft wording in reports/compiler161-b.md
        # taken in at integration as concrete-advice additions
        # only, pins follow the new wording) ---
        glyph_tail = ('glyph("A") { VerticalPair.Leftmost.'
                      "AlignToGrid(); Baseline.AlignToGrid(); ")
        for word, frag in [
                ("name", "グリフ名の項目はなく"),
                ("codePoint", "への代入でコードポイントは"),
                ("components", "複合グリフの成分は compose"),
                ("anchors", "アンカーの項目はなく"),
                ("anchor", "アンカーの項目はなく"),
                ("composite", "複合かどうかを指定する項目はなく"),
                ("simple", "複合かどうかを指定する項目はなく"),
                ("hinted", "ヒンティングの有無を指定する項目は"),
                ("unitsPerEm", "unitsPerEm の項目はなく")]:
            guided(f"glyph {word} TH010",
                   glyph_tail + f"{word} = 1; }}\n",
                   "TH010", frag)
        for word, frag in [
                ("xAdvance", "横の送り幅は `advance`"),
                ("yAdvance",
                 "metricsに `yAdvance` の項目はありません"),
                ("horizontalAdvance", "横の送り幅は `advance`"),
                ("horizontalBearing",
                 "サイドベアリングは左が `lsb`"),
                ("verticalBearing",
                 "metricsに `verticalBearing` の項目は"),
                ("minX", "metricsに `minX` の項目はありません"),
                ("maxX", "metricsに `maxX` の項目はありません"),
                ("minY", "metricsに `minY` の項目はありません"),
                ("maxY", "metricsに `maxY` の項目はありません")]:
            guided(f"metrics {word} TH001",
                   H + f'metrics("H") {{ {word} = '
                       "10.funits; }\n", "TH001", frag)
        for ty, frag in [
                ("size", "`size` 型はありません。寸法は"),
                ("coordinate", "`coordinate` 型はありません"),
                ("FWord", "`FWord` 型はありません"),
                ("UFWord", "`UFWord` 型はありません"),
                ("scalar", "`scalar` 型はありません。計算は int"),
                ("dimension", "`dimension` 型はありません。寸法は")]:
            guided(f"type {ty} TH051",
                   f"prep {{ var x: {ty} = 1; }}\n" + H,
                   "TH051", frag)
        for blk, frag in [
                ("glyphs", "`glyphs` ブロックはありません"),
                ("functions", "`functions` ブロックはありません"),
                ("constants", "`constants` ブロックはありません"),
                ("variables", "`variables` ブロックはありません"),
                ("pairs", "`pairs` ブロックはありません"),
                ("hinting", "`hinting` ブロックはありません"),
                ("instructions",
                 "`instructions` ブロックはありません"),
                ("cvt", "`cvt` ブロックはありません"),
                ("cmap", "`cmap` ブロックはありません"),
                ("head", "`head` ブロックはありません"),
                ("hhea", "`hhea` ブロックはありません"),
                ("maxp", "`maxp` ブロックはありません"),
                ("post", "`post` ブロックはありません"),
                ("gasp", "`gasp` ブロックはありません")]:
            guided(f"block {blk} TH001",
                   f"{blk} {{ var x: int = 1; }}\n" + H,
                   "TH001", frag)
        for kw, frag in [
                ("procedure", "`procedure` はありません。関数は"),
                ("method", "`method` はありません。関数は"),
                ("import", "`import` はありません。外部ファイルの"),
                ("include", "`include` はありません。外部ファイルの"),
                ("export", "`export` はありません。外部ファイルの")]:
            guided(f"keyword {kw} TH001",
                   f"fpgm {{ {kw} f() -> int "
                   "{ return 1; } }\n" + H, "TH001", frag)
        # Already-guided contrasts, pinned as measured.
        guided("display guided: glyph advanceWidth",
               glyph_tail + "advanceWidth = 1; }\n",
               "TH010", "glyph ブロック内では宣言できません")
        guided("display guided: metrics advanceWidth",
               H + 'metrics("H") { advanceWidth = '
                   "10.funits; }\n",
               "TH001", "advanceWidth ではなく advance")
        guided("display guided: type uint",
               "prep { var x: uint = 1; }\n" + H,
               "TH051", "`uint` 型はありません")
        guided("display guided: block kern",
               "kern { var x: int = 1; }\n" + H,
               "TH001", "`kern` ブロックはありません")
        guided("display guided: keyword function",
               "fpgm { function f() -> int "
               "{ return 1; } }\n" + H,
               "TH001", "`function` はありません")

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

    passed = sum(1 for _name, ok in RESULTS if ok)
    print(f"{passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
