#!/usr/bin/env python3
"""compiler164 system B: handoff processing (beta2 maintenance).

The judgment-pending items from compiler163 are re-measured
with discriminating variants that differ from the compiler163
pins.  No body code is changed by this system and
diag_catalog.py is not edited here; display-friction families
measured bare (or misguided) were reported as candidates
with draft wording in reports/compiler164-b.md and taken in
at integration as concrete-advice additions only (same
pattern as compiler163); the pins below are the guided
wording follow-up, not an expectation relaxation (codes,
positions and counts stay).

- ``//`` tails: >= == => -> ... ? ++ /= %= && || , ) ] }
  stay at the next line without the hint, while the unary-like
  tails ! ~ -- relocate with the hint.  Fpgm return, tokens
  val, prep var init, metrics lsb, else branch, for condition
  and call-argument contexts relocate with the hint.  Shift
  argument, ConstrainTo argument, tape index and attribute
  contexts report at the ``//`` with no hint (display family).
- Empty-value CLI: --outline-font / --config / -o / --output /
  --outline-json / --input-font all accept an empty value in
  both forms (rc 0; --output= even generates to the default
  name), while --stab-host-time '' is rc 2.
  --selector-band NONE / None / 0 / 999999 / tab-prefixed are
  rc 0, -1 / 1e2 / 0x10 / 10px are rc 2; enum values stay
  case- and whitespace-sensitive (AUTO / JSON / REPLACE /
  ' standalone' / 'json ' are rc 2).
- Split compose: quad 2+2 and 1+1+1+1 splits and a duplicated
  component split 1+1 are byte-identical to the single forms
  (and differ from a single component).  Interleaving a
  selector statement between compose statements is guided
  TH032.  Duplicate tokens val / prep var / fpgm fn are guided
  TH011 / TH011 / TH018, but duplicate metrics item and
  duplicate kerning pair are bare TH050 (display family).
  Split compose remains the exception among duplicates.
- TH068: W-Top-Wdiff, H-Left/Right/LeftmostAlign-Hdiff,
  diff-then-same pairs and W-Cap-Wdiff-Cap are exact;
  W-Bottom/Left-Wdiff, same-then-diff with an aligner between,
  RW-Baseline-RWdiff, W-RWsame-RWdiff and
  H-Baseline-Hdiff-Baseline name extra candidates.
- TH002: Bottom/Right, Top/Right, Left/Top, Right/Top,
  Bottom/Left, Top/Left, HorizontalBar/Bottom, Cap/Left,
  Baseline/Left, Leftmost/Bottom, Rightmost/Top, Left/Baseline,
  Right/CapHeight and HorizontalBar/Baseline anchor pairs keep
  the parallel-ok / perpendicular-TH002 map.
- Height selectors: xLine / capTop / descenderLine /
  typoAscender / typoDescender / winAscent / winDescent /
  hheaAscender / hheaDescender / overshoot / figureHeight /
  liningHeight / xHeight / XHEIGHT / Ascender / Descender /
  sTypoDescender / usWinDescent already guide to Baseline /
  CapHeight; stemHeight / horizontalStem / xHeightLine /
  capHeightLine / baselineHeight / smallCapHeight /
  axisHeight / subHeight / supHeight / capHeight2 get
  did-you-mean only, while ascenderLine now (compiler174)
  gets the height-line guidance.  overshootBottom /
  blueValue / mainStem / snapWidth / gridSnap / mathAxis /
  underlinePosition / strikeoutPosition / capHt / xHt /
  baseHt are bare TH010 and BASE / CAP get the generic
  raw_pt guidance instead of the height guidance (display
  family).
- Glyph-name strings: colon / semicolon / braces / brackets /
  parens / comma / equals / plus / percent / tilde / backtick /
  pipe / amp / star / question / bang / dollar / caret /
  emoji / CJK / NBSP / ZWJ names and the \\n escape compile;
  \\0 \\a \\x \\' escapes and a literal DEL are guided.  A
  21-char CJK name (63 UTF-8 bytes) is already guided TH043:
  the limit applies after post normalization, so long
  non-ASCII names fail earlier than the UTF-8 count suggests.
- Tokens px: const px itself compiles and can be stored into
  a px var / used as a ShiftX amount, but const px into
  metrics advance or a compose offset is guided TH104.
  val px+px / px/int / px%int / px<px are guided TH104;
  val cast<funits>(px) is guided TH044 and
  cast<px>(funits) is TH044.  prep funits+px / px+funits and
  const funits+px are guided TH104.  A compose offset mixing
  one funits and one bare int compiles either way round,
  unlike the all-bare form guided in compiler163.

Display friction families (bare or misguided when measured,
fixed at integration; wording in reports/compiler164-b.md):
height names
above; glyph-internal bounds / order / category / script /
language / export / visible / locked / color / layer /
master / instance / style / family / version / copyright /
license / units / upm / grid / scale / rotation / transform /
matrix / offset / center / left / right / top / bottom
(TH010) and ppem (TH008); metrics-internal vAdvance /
ligature / anchor / advanceY / bboxWidth / bboxHeight / em /
units / scale / advance2 / lsbX / rsbX / right (TH001);
types u64 / never / unknown / num / angle / pt / rem / Px /
INT (TH051); top-level blocks os2 / GDEF / hdmx / DSIG /
EBDT / CBDT / CPAL / HVAR / VVAR / BASE / JSTF / marks /
ligatures / alternates / styles / sources / exports /
config / copyright / license / version / family / style /
weight / width / units / grid / characters / codepoints /
encoding / compose / kerning2 / metrics2 / tokens2 / glyph2
(TH001); fpgm keywords yield / routine / native / template /
generic / sealed / internal / friend / operator (TH001);
prep keywords define / extern / own / out / inout / integer
(TH001); methods Scale / Rotate / Dist / Distance / Delta /
Push / Pull / Midpoint (TH014) and Width / Height (TH027);
kerning-internal kerning / pairValue / kernValue / leftClass /
rightClass / firstGlyph / secondGlyph / glyph1 / glyph2 /
adjust / adjustment / exceptions / overrides / rule / entry /
record / PairPos / KernPair / KERN / Pair2 misguided to the
lambda advice (TH001); bool use sites px = true /
funits = true / metrics lsb = true / kerning value true /
compose offset (true, false) (TH104); duplicate metrics item
/ kerning pair (TH050); ``//`` in Shift / ConstrainTo /
tape-index / attribute contexts (TH001, hint added at
integration).
Already-guided contrasts (height xLine, glyph width, metrics
width, type i32, block head, fpgm public, prep let, method
Snap, duplicate tokens val, empty glyph name is compiler163)
are pinned as measured and not counted as candidates.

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
        for tail in [">= y;", "== y;", "=> y;", "-> y;",
                     "... y;", "? y;", "++ y;", "/= y;",
                     "%= y;", "&& y;", "|| y;", ", y;",
                     ") ;", "] ;", "} ;"]:
            rc, stdout, err = check_src(
                "prep { var y: int = 2; "
                f"var x: int = 7 // {tail} }}\n" + H)
            check(f"// tail {tail} relocated (compiler178)",
                  rc == 1 and ":1:39: error: TH001" in err
                  and HINT in err,
                  err.strip()[:160])
        for tail in ["! y;", "~ y;", "-- y;"]:
            rc, stdout, err = check_src(
                "prep { var y: int = 2; "
                f"var x: int = 7 // {tail} }}\n" + H)
            check(f"// tail {tail} relocated with hint",
                  rc == 1 and ":1:39: error: TH001" in err
                  and HINT in err,
                  err.strip()[:160])
        for name, text, pos in [
                ("fpgm return relocated",
                 "fpgm { fn f() -> int "
                 "{ return 7 // 2; } }\n" + H, ":1:33:"),
                ("tokens val relocated",
                 "tokens { val a = 80.funits // 2; }\n"
                 + H, ":1:28:"),
                ("prep var init relocated",
                 "prep { var x: int = 7 // 2; }\n" + H,
                 ":1:23:"),
                ("metrics lsb relocated",
                 H + 'metrics("H") { lsb = '
                 "40.funits // 2; }\n", ":2:32:"),
                ("else branch relocated",
                 "prep { var x: int = 0; if (true) "
                 "{ x = 1; } else { x = 7 // 2; } }\n"
                 + H, ":1:58:"),
                ("for condition relocated",
                 "prep { for (var i: int = 0; "
                 "i < 7 // 2; i += 1) { } }\n" + H,
                 ":1:35:"),
                ("call argument relocated",
                 "fpgm { fn f(a: int) -> int "
                 "{ return a; } }\n"
                 "prep { var x: int = f(7 // 2); }\n" + H,
                 ":2:25:")]:
            rc, stdout, err = check_src(text)
            check(f"// {name}",
                  rc == 1 and pos + " error: TH001" in err
                  and HINT in err,
                  err.strip()[:160])
        # Display family integrated: // in Shift /
        # ConstrainTo / tape-index / attribute contexts now
        # carries the hint at the same position.
        for name, text, pos in [
                ("shift argument relocated+hinted (compiler178)",
                 'glyph("H") { Baseline.ShiftX(0.5.px '
                 "// 2); VerticalPair.Leftmost."
                 "AlignToGrid(); }\n", ":1:37:"),
                ("constrain argument hinted",
                 "tokens { val w = 80.funits; }\n"
                 'glyph("H") { VerticalPair.Leftmost.'
                 "Width.ConstrainTo(Tokens.w // 2); "
                 "Baseline.AlignToGrid(); }\n", ":2:61:"),
                ("tape index hinted",
                 "prep { var x: int = tape[7 // 2]; }\n"
                 + H, ":1:21:"),
                ("attribute hinted",
                 "[Render(7 // 2)]\n" + H, ":1:9:")]:
            rc, stdout, err = check_src(text)
            check(f"// {name} (integrated)",
                  rc == 1 and pos + " error: TH001" in err
                  and HINT in err
                  and "具体策" in err,
                  err.strip()[:160])

        # --- judgment: empty / whitespace CLI values ---
        base = ["--no-config", "hello.tsharp", "--check"]
        for name, args, want_rc in [
                ("--outline-font= cancels rc 0",
                 base + ["--outline-font="], 0),
                ("--outline-font '' cancels rc 0",
                 base + ["--outline-font", ""], 0),
                ("--config= rc 0",
                 ["--config=", "hello.tsharp", "--check"],
                 0),
                ("--config '' rc 0",
                 ["--config", "", "hello.tsharp",
                  "--check"], 0),
                ("-o '' cancels rc 0",
                 base + ["-o", ""], 0),
                ("--output '' cancels rc 0",
                 base + ["--output", ""], 0),
                ("--outline-json '' cancels rc 0",
                 base + ["--outline-json", ""], 0),
                ("--input-font '' cancels rc 0",
                 base + ["--input-font", ""], 0),
                ("--stab-host-time '' rc 2",
                 base + ["--stab-host-time", ""], 2),
                ("--selector-band NONE rc 0",
                 base + ["--selector-band", "NONE"], 0),
                ("--selector-band None rc 0",
                 base + ["--selector-band", "None"], 0),
                ("--selector-band 0 rc 0",
                 base + ["--selector-band", "0"], 0),
                ("--selector-band 999999 rc 0",
                 base + ["--selector-band", "999999"], 0),
                ("--selector-band tab10 rc 0",
                 base + ["--selector-band", "\t10"], 0),
                ("--selector-band -1 rc 2",
                 base + ["--selector-band", "-1"], 2),
                ("--selector-band 1e2 rc 2",
                 base + ["--selector-band", "1e2"], 2),
                ("--selector-band 0x10 rc 2",
                 base + ["--selector-band", "0x10"], 2),
                ("--selector-band 10px rc 2",
                 base + ["--selector-band", "10px"], 2),
                ("--profile AUTO rc 2",
                 base + ["--profile", "AUTO"], 2),
                ("--profile ' standalone' rc 2",
                 base + ["--profile", " standalone"], 2),
                ("--format JSON rc 2",
                 base + ["--format", "JSON"], 2),
                ("--format 'json ' rc 2",
                 base + ["--format", "json "], 2),
                ("--mode REPLACE rc 2",
                 base + ["--mode", "REPLACE"], 2)]:
            rc, stdout, err = run(args, cwd=d)
            check(f"empty CLI {name}", rc == want_rc,
                  (stdout + err).strip()[:160])
        rc, stdout, err = run(
            ["--no-config", "hello.tsharp", "--output="],
            cwd=d)
        check("empty CLI --output= generates default rc 0",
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
        check("compose quad 2+2 split: single bytes, split TH050 (compiler178)",
              quad != "" and quad22 == "",
              f"{quad[:16]} {quad22[:16]}")
        quad1111 = compose_hash(
            "quad1111",
            'compose("A"); compose("acute"); '
            'compose("A"); compose("acute");')
        check("compose quad 1+1+1+1 split: single bytes, split TH050 (compiler178)",
              quad != "" and quad1111 == "",
              f"{quad[:16]} {quad1111[:16]}")
        dup2 = compose_hash("dup2", 'compose("A", "A");')
        dup11 = compose_hash(
            "dup11", 'compose("A"); compose("A");')
        check("compose duplicated component 1+1: single bytes, split TH050 (compiler178)",
              dup2 != "" and dup11 == "",
              f"{dup2[:16]} {dup11[:16]}")
        single = compose_hash("single", 'compose("A");')
        check("compose duplicated component != single",
              dup2 != single != "",
              f"{dup2[:16]} {single[:16]}")
        guided("compose interleaved selector TH050 (compiler178)",
               'glyph("Aacute") { compose("A"); '
               "Baseline.AlignToGrid(); "
               'compose("acute"); }\n' + A
               + 'glyph("acute") { Baseline.AlignToGrid(); '
               "VerticalPair.Leftmost.AlignToGrid(); }\n",
               "TH050", "同一グリフ内の compose 文は1つだけです")
        guided("duplicate tokens val guided TH011",
               "tokens { val a = 80.funits; "
               "val a = 90.funits; }\n" + H,
               "TH011", "既に宣言されています")
        guided("duplicate prep var guided TH011",
               "prep { var x: int = 1; var x: int = 2; }\n"
               + H, "TH011", "既に宣言されています")
        guided("duplicate fpgm fn guided TH018",
               "fpgm { fn f() -> int { return 1; } "
               "fn f() -> int { return 2; } }\n" + H,
               "TH018", "オーバーロードはありません")
        # Display family integrated: duplicate item / pair
        # now guide to merging into one.
        guided("duplicate metrics item guided TH050",
               H + 'metrics("H") { advance = 600.funits; '
               "advance = 610.funits; }\n", "TH050",
               "metrics の `advance` 項目の宣言が重複して"
               "います。1つに統合")
        guided("duplicate kerning pair guided TH050",
               H + A + 'kerning { pair("H","A") '
               "=> -40.funits; "
               'pair("H","A") => -30.funits; }\n', "TH050",
               "kerning の pair の宣言が重複しています。"
               "1つに統合")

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
                ("W/Bottom/W diff extra",
                 [w, bot, wv, al], (1, "TH068", 5, [3])),
                ("W/Top/W diff exact",
                 [w, top, wv, bl], (1, "TH068", 5, [3])),
                ("W/Left/W diff extra",
                 [w, left, wv, bl], (1, "TH068", 5, [3])),
                ("Height/Left/Height diff exact",
                 [ht, left, hv, al], (1, "TH068", 5, [3])),
                ("Height/Right/Height diff exact",
                 [ht, right, hv, al], (1, "TH068", 5, [3])),
                ("Height/LeftAlign/Height diff exact",
                 [ht, al, hv], (1, "TH068", 5, [3])),
                ("W/HAlign/W same/W diff extra",
                 [w, ha, w, wv, bl],
                 (1, "TH068", 6, [3])),
                ("Height/Cap/Height same/diff",
                 [ht, cap, ht, hv, al],
                 (1, "TH068", 4, [3])),
                ("RightW/Baseline/RightW diff extra",
                 [rw, bl, rwv, al],
                 (1, "TH068", 5, [3])),
                ("W/RightW same/RightW diff extra",
                 [w, rw, rw, rwv, bl],
                 (1, "TH068", 6, [3])),
                ("Height diff then Height exact",
                 [hv, ht, al], (1, "TH068", 4, [3])),
                ("W diff then W exact",
                 [wv, w, cap, bl], (1, "TH068", 4, [3])),
                ("W/Cap/W diff/Cap exact",
                 [w, cap, wv, cap, bl],
                 (1, "TH068", 5, [3])),
                ("Height/Baseline/diff/Baseline extra",
                 [ht, bl, hv, bl, al],
                 (1, "TH068", 5, [3]))]:
            got = th068(str(len(RESULTS)),
                        'glyph("A") {\n' + "".join(lines)
                        + "}\n")
            check(f"TH068: {name}", got == want,
                  f"got={got} want={want}")

        # --- judgment: TH002 axis map, new anchor pairs ---
        th002_cases = []
        for anc, tgt, ok_axis in [
                ("Bottom", "Right", "ShiftX"),
                ("Top", "Right", "ShiftX"),
                ("Left", "Top", "ShiftY"),
                ("Right", "Top", "ShiftY"),
                ("Bottom", "Left", "ShiftX"),
                ("Top", "Left", "ShiftX")]:
            for axis in ["ShiftX", "ShiftY"]:
                th002_cases.append((
                    f"{anc} anchor + {tgt} {axis}",
                    f"Contour[0].Extremes.{anc}."
                    f"AlignToGrid(); Contour[0].Extremes."
                    f"{tgt}.{axis}(0.5.px);",
                    0 if axis == ok_axis else 1))
        for anc, tgt, ok_axis in [
                ("HorizontalBar.Middle",
                 "Contour[0].Extremes.Bottom", "ShiftX"),
                ("CapHeight",
                 "Contour[0].Extremes.Left", "ShiftX"),
                ("Baseline",
                 "Contour[0].Extremes.Left", "ShiftX"),
                ("VerticalPair.Leftmost",
                 "Contour[0].Extremes.Bottom", "ShiftY"),
                ("VerticalPair.Rightmost",
                 "Contour[0].Extremes.Top", "ShiftY"),
                ("Contour[0].Extremes.Left",
                 "Baseline", "ShiftY"),
                ("Contour[0].Extremes.Right",
                 "CapHeight", "ShiftY"),
                ("HorizontalBar.Middle",
                 "Baseline", "ShiftX")]:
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
        for sel in ["xLine", "capTop", "descenderLine",
                    "typoAscender", "typoDescender",
                    "winAscent", "winDescent",
                    "hheaAscender", "hheaDescender",
                    "overshoot", "figureHeight",
                    "liningHeight", "xHeight", "XHEIGHT",
                    "Ascender", "Descender",
                    "sTypoDescender", "usWinDescent"]:
            guided(f"height {sel} guidance present",
                   f'glyph("A") {{ {sel}.AlignToGrid(); }}\n',
                   "TH010" if sel not in
                   ("XHEIGHT", "Ascender", "Descender")
                   else "TH004",
                   "Baseline と CapHeight だけ")
        # compiler174: ascenderLine now gets the height-line
        # guidance (was: did-you-mean only).
        for sel in ["ascenderLine"]:
            guided(f"height {sel} guidance present",
                   f'glyph("A") {{ {sel}.AlignToGrid(); }}\n',
                   "TH010",
                   f"`{sel}` セレクタはありません。"
                   "名前のある水平線は Baseline と "
                   "CapHeight だけです")
        for sel, sug in [("stemHeight", "CapHeight"),
                         ("horizontalStem", "HorizontalBar"),
                         ("xHeightLine", "CapHeight"),
                         ("capHeightLine", "CapHeight"),
                         ("baselineHeight", "Baseline"),
                         ("smallCapHeight", "CapHeight"),
                         ("axisHeight", "CapHeight"),
                         ("subHeight", "CapHeight"),
                         ("supHeight", "CapHeight"),
                         ("capHeight2", "CapHeight")]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"height {sel} did-you-mean only",
                  rc == 1 and "TH010" in err
                  and f"もしかして `{sug}` ですか" in err
                  and "Baseline と CapHeight だけ"
                  not in err,
                  err.strip()[:160])
        # Display family integrated: height / stem names.
        for sel in ["overshootBottom", "mathAxis",
                    "underlinePosition",
                    "strikeoutPosition", "capHt", "xHt",
                    "baseHt"]:
            guided(f"height {sel} guided TH010",
                   f'glyph("A") {{ {sel}.AlignToGrid(); }}\n',
                   "TH010", "Baseline と CapHeight だけ")
        for sel in ["blueValue", "mainStem", "snapWidth",
                    "gridSnap"]:
            guided(f"stem {sel} guided TH010",
                   f'glyph("A") {{ {sel}.AlignToGrid(); }}\n',
                   "TH010",
                   "ブルー値／ステムスナップの宣言は"
                   "ありません")
        # Display family integrated: BASE / CAP now get the
        # height guidance, not the generic raw_pt guidance.
        for sel in ["BASE", "CAP"]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"height {sel} guided TH004",
                  rc == 1 and "TH004" in err
                  and "raw_pt" not in err
                  and "Baseline と CapHeight だけ" in err,
                  err.strip()[:160])

        # --- judgment: glyph-name strings, new forms ---
        def glyph_def(name_src):
            return (f'glyph({name_src}) '
                    '{ VerticalPair.Leftmost.AlignToGrid(); '
                    'Baseline.AlignToGrid(); }\n')

        for name, text in [
                ("colon name compiles",
                 glyph_def('"H:x"')),
                ("semicolon name compiles",
                 glyph_def('"H;x"')),
                ("braces name compiles",
                 glyph_def('"H{x}"')),
                ("brackets name compiles",
                 glyph_def('"H[x]"')),
                ("parens name compiles",
                 glyph_def('"H(x)"')),
                ("comma name compiles",
                 glyph_def('"H,x"')),
                ("equals name compiles",
                 glyph_def('"H=x"')),
                ("plus name compiles",
                 glyph_def('"H+x"')),
                ("percent name compiles",
                 glyph_def('"H%x"')),
                ("tilde name compiles",
                 glyph_def('"H~x"')),
                ("backtick name compiles",
                 glyph_def('"H`x"')),
                ("pipe name compiles",
                 glyph_def('"H|x"')),
                ("amp name compiles",
                 glyph_def('"H&x"')),
                ("star name compiles",
                 glyph_def('"H*x"')),
                ("question name compiles",
                 glyph_def('"H?x"')),
                ("bang name compiles",
                 glyph_def('"H!x"')),
                ("dollar name compiles",
                 glyph_def('"H$x"')),
                ("caret name compiles",
                 glyph_def('"H^x"')),
                ("emoji name compiles",
                 glyph_def('"😀"')),
                ("CJK name compiles",
                 glyph_def('"漢字"')),
                ("NBSP name compiles",
                 glyph_def('"H\u00a0x"')),
                ("ZWJ name compiles",
                 glyph_def('"H\u200dx"')),
                ("newline escape compiles",
                 glyph_def(r'"H\nx"'))]:
            ok(f"strings {name}", text)
        for name, name_src, frag in [
                ("NUL escape", r'"H\0x"',
                 "エスケープはありません"),
                ("bell escape", r'"H\ax"',
                 "エスケープはありません"),
                ("hex escape", r'"H\x41"',
                 "エスケープはありません"),
                ("single-quote escape",
                 '"H\\' + "'" + 'x"',
                 "エスケープはありません"),
                ("literal DEL", '"H\x7fx"',
                 "改行・制御文字は使えません")]:
            guided(f"strings {name} guided TH001",
                   glyph_def(name_src), "TH001", frag)
        guided("strings 21-char CJK guided TH043",
               glyph_def('"' + "漢" * 21 + '"'), "TH043",
               "グリフ名が長すぎます")
        guided("strings 20-char CJK + HH guided TH043",
               glyph_def('"' + "漢" * 20 + 'HH"'), "TH043",
               "グリフ名が長すぎます")

        # --- judgment: tokens px forms, new ---
        for name, text, want_rc, frag in [
                ("const px compiles",
                 "tokens { const a = 8.px; }\n" + H,
                 0, "ok:"),
                ("const px into px var compiles",
                 "tokens { const a = 8.px; }\n"
                 "prep { var x: px = Tokens.a; }\n" + H,
                 0, "ok:"),
                ("const px ShiftX compiles",
                 "tokens { const a = 8.px; }\n"
                 'glyph("H") { VerticalPair.Leftmost.'
                 "AlignToGrid(); CapHeight.AlignToGrid(); "
                 "Baseline.ShiftX(Tokens.a); }\n",
                 0, "ok:"),
                ("const px metrics TH104",
                 "tokens { const a = 8.px; }\n" + H
                 + 'metrics("H") { advance = Tokens.a; }\n',
                 1, "TH104"),
                ("const px compose offset TH104",
                 "tokens { const a = 8.px; }\n"
                 'glyph("H") { compose("A" '
                 "@(Tokens.a, Tokens.a)); }\n" + A,
                 1, "TH104"),
                ("tokens val px+px TH104",
                 "tokens { val a = 8.px + 2.px; }\n" + H,
                 1, "TH104"),
                ("tokens val px/int TH104",
                 "tokens { val a = 8.px / 2; }\n" + H,
                 1, "TH104"),
                ("tokens val px%int TH104",
                 "tokens { val a = 8.px % 2; }\n" + H,
                 1, "TH104"),
                ("tokens val px<px TH104",
                 "tokens { val a = 8.px < 2.px; }\n" + H,
                 1, "TH104"),
                ("tokens val cast funits from px TH044",
                 "tokens { val a = cast<funits>(8.px); }\n"
                 + H, 1, "TH044"),
                ("tokens val cast px from funits TH044",
                 "tokens { val a = cast<px>(80.funits); }"
                 "\n" + H, 1, "TH044"),
                ("prep funits+px TH104",
                 "prep { var x: funits = "
                 "80.funits + 8.px; }\n" + H, 1, "TH104"),
                ("prep px+funits TH104",
                 "prep { var x: px = "
                 "8.px + 80.funits; }\n" + H, 1, "TH104"),
                ("const funits+px TH104",
                 "tokens { const a = "
                 "80.funits + 8.px; }\n" + H, 1, "TH104"),
                ("compose offset funits+bare compiles",
                 'glyph("H") { compose("A" '
                 "@(10.funits, 0)); }\n" + A, 0, "ok:"),
                ("compose offset bare+funits compiles",
                 'glyph("H") { compose("A" '
                 "@(0, 10.funits)); }\n" + A, 0, "ok:")]:
            rc, stdout, err = check_src(text)
            check(f"px {name}",
                  rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:160])

        # --- display friction families (integrated) ---
        glyph_tail = ('glyph("H") { Baseline.AlignToGrid(); '
                      "VerticalPair.Leftmost.AlignToGrid(); ")
        for names, frag in [
                (["bounds", "order", "category", "script",
                  "language", "export", "visible", "locked",
                  "color", "layer", "master", "instance",
                  "style", "family", "version", "copyright",
                  "license"],
                 "グリフのメタ情報・分類・色・レイヤーの"
                 "項目はなく"),
                (["units", "upm", "grid"],
                 "フォント全体の寸法の項目はなく"),
                (["scale", "rotation", "transform",
                  "matrix", "offset", "center"],
                 "グリフ全体の変換の項目はなく"),
                (["left", "right", "top", "bottom"],
                 "輪郭の辺は Contour[i].Extremes.")]:
            for name in names:
                guided(f"glyph {name} guided TH010",
                       glyph_tail + f"{name} = 1; }}\n",
                       "TH010", frag)
        guided("glyph ppem guided TH008",
               glyph_tail + "ppem = 1; }\n", "TH008",
               "`ppem` へは代入できません。ppemの項目は"
               "なく")
        for names, frag in [
                (["vAdvance", "advanceY"],
                 "縦書きの送り幅の宣言はありません"),
                (["ligature", "anchor"],
                 "合字・アンカーの宣言はありません"),
                (["bboxWidth", "bboxHeight"],
                 "Contour[i].Extremes.* で拘束します"),
                (["em", "units", "scale"],
                 "フォント全体の寸法の項目はありません"),
                (["advance2", "lsbX", "rsbX"],
                 "送り幅は `advance`"),
                (["right"],
                 "右サイドベアリングは `rsb` です")]:
            for name in names:
                guided(f"metrics {name} guided TH001",
                       H + 'metrics("H") { advance = '
                       "600.funits; "
                       f"{name} = 40.funits; }}\n",
                       "TH001", frag)
        for names, frag in [
                (["u64"], "符号付き32ビットの int だけです"),
                (["never", "unknown"],
                 "int / bool / px / funits のいずれか"),
                (["num"], "計算は int、変位は px"),
                (["angle", "pt", "rem"],
                 "角度・ポイント・相対単位の型はなく"),
                (["Px"], "小文字の px です"),
                (["INT"], "小文字の int です")]:
            for name in names:
                guided(f"type {name} guided TH051",
                       f"prep {{ var x: {name} = 1; }}\n" + H,
                       "TH051", frag)
        for blks, frag in [
                (["os2", "GDEF", "hdmx", "DSIG", "EBDT",
                  "CBDT", "CPAL"],
                 "フォントのテーブルを直接宣言する形はなく"),
                (["HVAR", "VVAR"],
                 "可変フォントの軸・バリエーション宣言は"
                 "なく"),
                (["BASE", "JSTF", "marks", "ligatures",
                  "alternates"], "レイアウト宣言はなく"),
                (["styles", "sources", "exports", "config",
                  "copyright", "license", "version",
                  "family", "style", "weight", "width",
                  "units", "grid"],
                 "フォント情報・設定の宣言はなく"),
                (["characters", "codepoints", "encoding"],
                 "符号位置の表は生成時に作られます"),
                (["compose"], "glyph 内で書いてください"),
                (["kerning2", "metrics2", "tokens2"],
                 "ブロック1つへ統合してください"),
                (["glyph2"], "1つずつ書いてください")]:
            for blk in blks:
                guided(f"block {blk} guided TH001",
                       f"{blk} {{ }}\n" + H, "TH001", frag)
        for kws, frag in [
                (["yield", "routine"],
                 "関数は fpgm 内に fn 名前"),
                (["native", "template", "generic"],
                 "外部関数・テンプレート・総称の形はなく"),
                (["sealed", "internal", "friend",
                  "operator"], "修飾子を外して fn 名前")]:
            for kw in kws:
                guided(f"fpgm keyword {kw} guided TH001",
                       f"fpgm {{ {kw} f() -> int "
                       "{ return 1; } }\n" + H,
                       "TH001", frag)
        for kws, frag in [
                (["define", "extern", "own"],
                 "可変なら `var x: int = ...;`"),
                (["out", "inout"], "参照引数はありません"),
                (["integer"], "整数の型は int です")]:
            for kw in kws:
                guided(f"prep keyword {kw} guided TH001",
                       f"prep {{ {kw} x: int = 1; }}\n" + H,
                       "TH001", frag)
        for names, frag in [
                (["Scale", "Rotate"],
                 "グリフ全体の変換はなく"),
                (["Dist", "Distance"],
                 "寸法の固定は .Width.ConstrainTo"),
                (["Delta", "Push", "Pull"],
                 "向きは量の符号で表してください"),
                (["Midpoint"], "拘束で決まります")]:
            for name in names:
                guided(f"method {name} guided TH014",
                       f'glyph("H") {{ Baseline.{name}(); '
                       "VerticalPair.Leftmost."
                       "AlignToGrid(); }\n",
                       "TH014", frag)
        for name in ["Width", "Height"]:
            guided(f"method {name} guided TH027",
                   f'glyph("H") {{ Baseline.{name}(); '
                   "VerticalPair.Leftmost.AlignToGrid(); }\n",
                   "TH027",
                   f"`{name}()` はメソッドではありません。"
                   f"寸法の固定は .{name}.ConstrainTo")
        # Integrated: kerning-internal names get the pair
        # form, not the lambda advice.
        for name in ["kerning", "pairValue", "kernValue",
                     "leftClass", "rightClass",
                     "firstGlyph", "secondGlyph", "glyph1",
                     "glyph2", "adjust", "adjustment",
                     "exceptions", "overrides", "rule",
                     "entry", "record", "PairPos",
                     "KernPair", "KERN", "Pair2"]:
            rc, stdout, err = check_src(
                H + A + f'kerning {{ {name}("H", "A") '
                "=> -40.funits; }\n")
            check(f"kerning {name} guided pair form",
                  rc == 1 and "TH001" in err
                  and "ラムダ式はありません" not in err
                  and "kerning の項目は pair" in err,
                  err.strip()[:160])
        guided("px var = true guided TH104",
               "prep { var x: px = true; }\n" + H, "TH104",
               "px 型に bool は代入できません")
        guided("funits var = true guided TH104",
               "prep { var x: funits = true; }\n" + H,
               "TH104", "funits 型に bool は代入できません")
        guided("metrics lsb = true guided TH104",
               H + 'metrics("H") { lsb = true; }\n',
               "TH104", "metrics の lsb は funits 型です")
        guided("kerning value true guided TH104",
               H + A + 'kerning { pair("H","A") '
               "=> true; }\n", "TH104",
               "kerning の値は funits 型です")
        guided("compose offset bool guided TH104",
               'glyph("H") { compose("A" '
               "@(true, false)); }\n" + A, "TH104",
               "compose のオフセットは funits 型です")
        # Already-guided contrasts, pinned as measured.
        guided("display guided: height xLine",
               'glyph("A") { xLine.AlignToGrid(); }\n',
               "TH010", "Baseline と CapHeight だけ")
        guided("display guided: glyph width",
               glyph_tail + "width = 1; }\n",
               "TH010", "`width`")
        guided("display guided: metrics width",
               H + 'metrics("H") { advance = 600.funits; '
               "width = 40.funits; }\n", "TH001",
               "width ではなく advance")
        guided("display guided: type i32",
               "prep { var x: i32 = 1; }\n" + H,
               "TH051", "`i32` 型はありません")
        guided("display guided: block head",
               "head { }\n" + H, "TH001",
               "`head` ブロックはありません")
        guided("display guided: fpgm public",
               "fpgm { public f() -> int "
               "{ return 1; } }\n" + H, "TH001",
               "アクセス修飾子")
        guided("display guided: prep let",
               "prep { let x: int = 1; }\n" + H, "TH001",
               "`let` はありません")
        guided("display guided: method Snap",
               'glyph("H") { Baseline.Snap(); '
               "VerticalPair.Leftmost.AlignToGrid(); }\n",
               "TH014", "`Snap()`")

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
