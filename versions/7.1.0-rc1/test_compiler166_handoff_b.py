#!/usr/bin/env python3
"""compiler166 system B: handoff processing (beta2 maintenance).

Judgment-pending items from compiler165 re-measured with
discriminating variants differing from compiler165 pins.
No body code changed; diag_catalog.py not edited here.
Display-friction families measured bare/misguided in
reports/compiler166-b.md were fixed at integration by
hint additions only (misguidance by wording replacement);
the pins below are the new guided wording
(codes/positions/counts unchanged; not an expectation
relaxation).

- ``//`` tails: >= == > % >> && || ? . -> => , / /= )
  } else ++ -- stay at next line without hint, while
  ~y (y+1) f(y) true 0.5.px 80.funits Tokens.w relocate
  to ``//`` with hint.  Tokens val, metrics lsb/rsb,
  ShiftX, fn arg/return, tape/storage/cvt index, compose
  2nd offset, ConstrainTo arg, prep +=, array 2nd element,
  kerning/metrics/glyph bare contexts hint; string content
  compiles; top-level and tokens-bare hinted at
  integration (family 12).
- Empty CLI: --outline-font= / --config= / --output= /
  -o '' cancel (rc 0); selector-band None/NONE/' 10'/
  fullwidth+space rc 0 but -10/0x10/1e3/'+ 10'/1__0/_10/
  10_ rc 2; enums AUTO/JSON/Replace/Relocate/' text' rc 2;
  space outline-json/input-font rc 2, space output rc 0.
- Split compose: 4-component 3+1/1+3/2+2 splits and a
  triple-duplicate split are byte-identical to single
  forms.  Duplicate metrics/glyph/tokens/prep/fpgm/
  kerning blocks and kerning pair are guided TH050;
  compose+constraint TH032, empty+real compose guided
  TH001, self as 2nd compose TH026.  Split compose stays
  the duplicate exception (no TH050).
- TH068: W-Top/Bottom-Wdiff, H-Left/Right-Hdiff,
  RW-Cap-RWdiff, W-H-Wdiff, H-W-Hdiff exact; W-Left-Wdiff,
  H-Baseline-Hdiff, RW-Right/Baseline-RWdiff, W-Wdiff-W,
  H-Hdiff-H, Wdiff-Wdiff-W, W-RW-Wdiff, RW-W-RWdiff name
  extra candidates.
- TH002: HorizontalBar+Baseline/CapHeight, Left+Right,
  Top+Bottom, Leftmost+Baseline, Rightmost+CapHeight keep
  parallel-ok/perpendicular-TH002; Contour[1] is TH108
  and VerticalPair.Rightmost Shift is TH014 instead.
- Height selectors: capTop/xLine/descenderLine/
  figureHeight/liningHeight/overshoot(Bottom) guide to
  Baseline/CapHeight, CAPHEIGHT/XHEIGHT guide (TH004),
  meanHeight/baseLine/BaseLine/stemHeight/blueHeight/
  stemLine/barHeight/armHeight/halfHeight/fullHeight
  did-you-mean only, while ascenderLine now (compiler174)
  gets the height-line guidance; families 1-2 guided at
  integration.
- Strings: \\n escape, ZWJ emoji, variation selector,
  NBSP, ideographic space and ASCII symbols compile;
  literal newline, \\0 \\x \\101 escapes guided TH001;
  empty name and 31/32/63 multibyte (e-acute) names are
  TH043 (post-normalised length, not character count).
- Tokens px: val px/int and px<px guided TH104; const
  px-px, px/int, px==px and prep px%int compile; prep
  px+int/int+px/px*px/px/px, metrics advance px, kerning
  px, compose offset px guided TH104; const px ConstrainTo
  TH036, fn return px-for-funits TH017, fn arg px-for-
  funits TH104, tape px TH001, storage px TH010.

Display families (guided at integration): height-line
and stem/blue/snap names (TH010); glyph items (TH010);
metrics items (TH001); types (TH051); blocks (TH001);
fpgm/prep keywords (TH001); methods (TH014); kerning
names guided to the pair form instead of lambda advice
(TH001); bool/type argument and assignment sites
(TH104); ``//`` top-level/tokens-bare contexts (TH001).
Already-guided contrasts pinned as measured, not counted.
Normal-input bytes pinned to known SHA-256.  Counts are
this suite only.  Not a GA/freeze/completion declaration.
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
            check(name, rc == 1 and code in err
                  and "具体策" in err and frag in err,
                  err.strip()[:160])

        def bare(name, text, code):
            rc, stdout, err = check_src(text)
            check(name, rc == 1 and code in err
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
        for tail in [">= y;", "== y;", "> y;", "% y;",
                     ">> y;", "&& y;", "|| y;", "? y;",
                     ".y;", "-> y;", "=> y;", ", y;",
                     "/ y;", "/= y;", ") ;", "}",
                     "else { }", "++ ;", "-- ;"]:
            rc, stdout, err = check_src(
                "prep { var y: int = 2; "
                f"var x: int = 7 // {tail} }}\n" + H)
            check(f"// tail {tail} relocated (compiler178)",
                  rc == 1 and ":1:39: error: TH001" in err
                  and HINT in err, err.strip()[:160])
        for tail in ["~y;", "(y+1);", "f(y);", "true;",
                     "0.5.px;", "80.funits;", "Tokens.w;"]:
            rc, stdout, err = check_src(
                "prep { var y: int = 2; "
                f"var x: int = 7 // {tail} }}\n" + H)
            check(f"// tail {tail} relocated with hint",
                  rc == 1 and ":1:39: error: TH001" in err
                  and HINT in err, err.strip()[:160])
        for name, text, pos in [
                ("tokens val hinted",
                 "tokens { val a = 80.funits // 2; }\n" + H,
                 ":1:28:"),
                ("metrics lsb hinted",
                 H + 'metrics("H") { lsb = '
                 "40.funits // 2; }\n", ":2:32:"),
                ("metrics rsb hinted",
                 H + 'metrics("H") { rsb = '
                 "40.funits // 2; }\n", ":2:32:"),
                ("shiftX relocated+hinted (compiler178)",
                 'glyph("H") { VerticalPair.Leftmost.'
                 "ShiftX(0.5.px // 2); "
                 "Baseline.AlignToGrid(); }\n", ":1:50:"),
                ("fn arg hinted",
                 "fpgm { fn f(a: int) -> int "
                 "{ return a; } }\n"
                 "prep { var x: int = f(7 // 2); }\n" + H,
                 ":2:25:"),
                ("fn return hinted",
                 "fpgm { fn f() -> int "
                 "{ return 7 // 2; } }\n" + H, ":1:33:"),
                ("tape index hinted",
                 "prep { var x: int = tape[0 // 1]; }\n" + H,
                 ":1:21:"),
                ("storage index hinted",
                 "prep { var x: int = storage[0 // 1]; }\n"
                 + H, ":1:31:"),
                ("cvt index hinted",
                 "prep { var x: int = cvt[0 // 1]; }\n" + H,
                 ":1:27:"),
                ("compose 2nd offset hinted",
                 'glyph("H") { compose("A" '
                 "@(0.funits, 10.funits // 2)); }\n" + A,
                 ":1:48:"),
                ("constrain arg hinted",
                 "tokens { val w = 80.funits; }\n"
                 'glyph("H") { VerticalPair.Leftmost.Width.'
                 "ConstrainTo(Tokens.w // 2); "
                 "Baseline.AlignToGrid(); }\n", ":2:61:"),
                ("prep += hinted",
                 "prep { var x: int = 0; x += 7 // 2; }\n"
                 + H, ":1:31:"),
                ("array 2nd element hinted",
                 "prep { var x: int = [1, 7 // 2]; }\n" + H,
                 ":1:21:"),
                ("kerning bare hinted",
                 H + A + "kerning { 7 // 2; }\n", ":3:13:"),
                ("metrics bare hinted",
                 H + 'metrics("H") { 7 // 2; }\n', ":2:18:"),
                ("glyph bare hinted",
                 'glyph("H") { Baseline.AlignToGrid(); '
                 "VerticalPair.Leftmost.AlignToGrid(); "
                 "7 // 2; }\n", ":1:77:")]:
            rc, stdout, err = check_src(text)
            check(f"// {name}",
                  rc == 1 and pos + " error: TH001" in err
                  and HINT in err, err.strip()[:160])
        ok("// inside string compiles",
           'glyph("H // x") { VerticalPair.Leftmost.'
           "AlignToGrid(); Baseline.AlignToGrid(); }\n")

        # --- judgment: empty / whitespace CLI values ---
        base = ["--no-config", "hello.tsharp", "--check"]
        for name, args, want_rc in [
                ("--outline-font= cancels rc 0",
                 base + ["--outline-font="], 0),
                ("--config= cancels rc 0",
                 base + ["--config="], 0),
                ("--output= cancels rc 0",
                 base + ["--output="], 0),
                ("-o '' cancels rc 0", base + ["-o", ""], 0),
                ("--config '' cancels rc 0",
                 ["--config", "", "hello.tsharp",
                  "--check"], 0),
                ("--selector-band None rc 0",
                 base + ["--selector-band", "None"], 0),
                ("--selector-band NONE rc 0",
                 base + ["--selector-band", "NONE"], 0),
                ("--selector-band ' 10' rc 0",
                 base + ["--selector-band", " 10"], 0),
                ("--selector-band fullwidth+space rc 0",
                 base + ["--selector-band", "１０ "], 0),
                ("--selector-band -10 rc 2",
                 base + ["--selector-band", "-10"], 2),
                ("--selector-band 0x10 rc 2",
                 base + ["--selector-band", "0x10"], 2),
                ("--selector-band 1e3 rc 2",
                 base + ["--selector-band", "1e3"], 2),
                ("--selector-band '+ 10' rc 2",
                 base + ["--selector-band", "+ 10"], 2),
                ("--selector-band 1__0 rc 2",
                 base + ["--selector-band", "1__0"], 2),
                ("--selector-band _10 rc 2",
                 base + ["--selector-band", "_10"], 2),
                ("--selector-band 10_ rc 2",
                 base + ["--selector-band", "10_"], 2),
                ("--profile AUTO rc 2",
                 base + ["--profile", "AUTO"], 2),
                ("--format JSON rc 2",
                 base + ["--format", "JSON"], 2),
                ("--mode Replace rc 2",
                 base + ["--mode", "Replace"], 2),
                ("--stab-host-time Relocate rc 2",
                 base + ["--stab-host-time", "Relocate"], 2),
                ("--format ' text' rc 2",
                 base + ["--format", " text"], 2),
                ("--profile ' standalone' rc 2",
                 base + ["--profile", " standalone"], 2),
                ("--outline-json ' ' rc 2",
                 base + ["--outline-json", " "], 2),
                ("--input-font ' ' rc 2",
                 base + ["--input-font", " "], 2),
                ("--output ' ' under check rc 0",
                 base + ["--output", " "], 0)]:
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

        quad = compose_hash(
            "quad", 'compose("A", "acute", "A", "acute");')
        for label, body_text in [
                ("quad31",
                 'compose("A", "acute", "A"); '
                 'compose("acute");'),
                ("quad13",
                 'compose("A"); '
                 'compose("acute", "A", "acute");'),
                ("quad22",
                 'compose("A", "acute"); '
                 'compose("A", "acute");'),
                ("quad1111",
                 'compose("A"); compose("acute"); '
                 'compose("A"); compose("acute");')]:
            digest = compose_hash(label, body_text)
            check(f"compose {label} split: single bytes, split TH050 (compiler178)",
                  quad != "" and digest == "",
                  f"{quad[:16]} {digest[:16]}")
        triple = compose_hash(
            "triple",
            'compose("A" @(10.funits, 0.funits), '
            '"A" @(10.funits, 0.funits), '
            '"A" @(10.funits, 0.funits));')
        triplesplit = compose_hash(
            "triplesplit",
            'compose("A" @(10.funits, 0.funits)); '
            'compose("A" @(10.funits, 0.funits), '
            '"A" @(10.funits, 0.funits));')
        check("compose triple-dup split: single bytes, split TH050 (compiler178)",
              triple != "" and triplesplit == "",
              f"{triple[:16]} {triplesplit[:16]}")
        for name, text, frag in [
                ("duplicate metrics guided TH050",
                 H + 'metrics("H") { advance = '
                 "600.funits; }\n"
                 'metrics("H") { advance = 700.funits; }\n',
                 "`metrics` ブロックの宣言が重複"),
                ("duplicate kerning pair guided TH050",
                 H + A + 'kerning { pair("H","A") '
                 "=> -40.funits; "
                 'pair("H","A") => -30.funits; }\n',
                 "kerning の pair の宣言が重複"),
                ("duplicate glyph guided TH050", H + H,
                 "グリフ `H` の宣言が重複"),
                ("duplicate tokens block guided TH050",
                 "tokens { val a = 80.funits; }\n"
                 "tokens { val b = 90.funits; }\n" + H,
                 "`tokens` ブロックの宣言が重複"),
                ("duplicate prep block guided TH050",
                 "prep { var x: int = 1; }\n"
                 "prep { var y: int = 2; }\n" + H,
                 "`prep` ブロックの宣言が重複"),
                ("duplicate fpgm block guided TH050",
                 "fpgm { fn f() -> int { return 1; } }\n"
                 "fpgm { fn g() -> int { return 2; } }\n" + H,
                 "`fpgm` ブロックの宣言が重複"),
                ("duplicate kerning block guided TH050",
                 H + A + 'kerning { pair("H","A") '
                 "=> -40.funits; }\n"
                 'kerning { pair("A","H") '
                 "=> -30.funits; }\n",
                 "`kerning` ブロックの宣言が重複")]:
            guided(name, text, "TH050", frag)
        guided("compose+constraint guided TH032",
               'glyph("H") { compose("A"); '
               "Baseline.AlignToGrid(); "
               "VerticalPair.Leftmost.AlignToGrid(); }\n" + A,
               "TH032", "コンポーネント側の単純グリフ")
        guided("compose empty+real guided TH001",
               'glyph("H") { compose(); compose("A"); }\n'
               + A, "TH001", "成分グリフが1つ以上")
        rc, stdout, err = check_src(
            'glyph("H") { compose("A"); compose("H"); }\n'
            + A)
        check("compose self as 2nd TH050 before TH026",
              rc == 1 and ":1:28: error: TH050" in err
              and "同一グリフ内の compose 文は1つだけです" in err,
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
        bot = "  Contour[0].Extremes.Bottom.AlignToGrid();\n"
        top = "  Contour[0].Extremes.Top.AlignToGrid();\n"
        left = "  Contour[0].Extremes.Left.AlignToGrid();\n"
        right = "  Contour[0].Extremes.Right.AlignToGrid();\n"
        for name, lines, want in [
                ("W/Left/W diff extra",
                 [w, left, wv, bl], (1, "TH068", 5, [3])),
                ("W/Top/W diff exact",
                 [w, top, wv, bl], (1, "TH068", 5, [3])),
                ("W/Bottom/W diff exact",
                 [w, bot, wv, bl], (1, "TH068", 5, [3])),
                ("Height/Left/Height diff exact",
                 [ht, left, hv, al], (1, "TH068", 5, [3])),
                ("Height/Right/Height diff exact",
                 [ht, right, hv, al], (1, "TH068", 5, [3])),
                ("Height/Baseline/Height diff extra",
                 [ht, bl, hv, al], (1, "TH068", 5, [3])),
                ("RightW/Right/RightW diff extra",
                 [rw, right, rwv, bl],
                 (1, "TH068", 4, [3])),
                ("RightW/Cap/RightW diff exact",
                 [rw, cap, rwv, bl], (1, "TH068", 5, [3])),
                ("RightW/Baseline/RightW diff extra",
                 [rw, bl, rwv, al], (1, "TH068", 5, [3])),
                ("W/W diff/W extra",
                 [w, wv, w, bl], (1, "TH068", 4, [3])),
                ("Height/Height diff/Height extra",
                 [ht, hv, ht, al], (1, "TH068", 4, [3])),
                ("W diff/W diff/W extra",
                 [wv, wv, w, bl], (1, "TH068", 5, [3])),
                ("W/RightW/W diff extra",
                 [w, rw, wv, bl], (1, "TH068", 5, [3])),
                ("RightW/W/RightW diff extra",
                 [rw, w, rwv, bl], (1, "TH068", 5, [3])),
                ("W/Height/W diff exact",
                 [w, ht, wv, bl], (1, "TH068", 5, [3])),
                ("Height/W/Height diff exact",
                 [ht, w, hv, al], (1, "TH068", 5, [3]))]:
            got = th068(str(len(RESULTS)),
                        'glyph("A") {\n' + "".join(lines)
                        + "}\n")
            check(f"TH068: {name}", got == want,
                  f"got={got} want={want}")

        # --- judgment: TH002 axis map, new anchor pairs ---
        for anc, tgt, ok_axis in [
                ("HorizontalBar.Middle", "Baseline",
                 "ShiftX"),
                ("HorizontalBar.Middle", "CapHeight",
                 "ShiftX"),
                ("Contour[0].Extremes.Left",
                 "Contour[0].Extremes.Right", "ShiftY"),
                ("Contour[0].Extremes.Top",
                 "Contour[0].Extremes.Bottom", "ShiftX"),
                ("VerticalPair.Leftmost", "Baseline",
                 "ShiftY"),
                ("VerticalPair.Rightmost", "CapHeight",
                 "ShiftY")]:
            for axis in ["ShiftX", "ShiftY"]:
                want_rc = 0 if axis == ok_axis else 1
                rc, stdout, err = check_src(
                    f'glyph("A") {{ {anc}.AlignToGrid(); '
                    f"{tgt}.{axis}(0.5.px); }}\n")
                check(f"TH002 {anc} + {tgt} {axis}",
                      rc == want_rc
                      and (("ok:" in stdout)
                           if want_rc == 0
                           else ("TH002" in err)),
                      (stdout + err).strip()[:160])
        for name, text, code in [
                ("Contour[1] anchor TH108 not TH002",
                 'glyph("A") { CapHeight.AlignToGrid(); '
                 "Contour[1].Extremes.Left."
                 "ShiftX(0.5.px); }\n", "TH108"),
                ("Rightmost ShiftX TH014 not TH002",
                 'glyph("A") { VerticalPair.Leftmost.'
                 "AlignToGrid(); VerticalPair.Rightmost."
                 "ShiftX(0.5.px); }\n", "TH014"),
                ("Rightmost ShiftY TH014 not TH002",
                 'glyph("A") { VerticalPair.Leftmost.'
                 "AlignToGrid(); VerticalPair.Rightmost."
                 "ShiftY(0.5.px); }\n", "TH014")]:
            rc, stdout, err = check_src(text)
            check(f"TH002 discriminator {name}",
                  rc == 1 and code in err
                  and "TH002" not in err,
                  err.strip()[:160])

        # --- judgment: height selector names, new forms ---
        for sel in ["capTop", "xLine", "descenderLine",
                    "figureHeight", "liningHeight",
                    "overshoot", "overshootBottom",
                    "alignmentZone"]:
            guided(f"height {sel} guidance present",
                   f'glyph("A") {{ {sel}.AlignToGrid(); }}\n',
                   "TH010", "Baseline と CapHeight だけ")
        for sel in ["CAPHEIGHT", "XHEIGHT"]:
            guided(f"height {sel} guidance present",
                   f'glyph("A") {{ {sel}.AlignToGrid(); }}\n',
                   "TH004", "Baseline と CapHeight だけ")
        # compiler174: ascenderLine now gets the height-line
        # guidance (was: did-you-mean only).
        for sel in ["ascenderLine"]:
            guided(f"height {sel} guidance present",
                   f'glyph("A") {{ {sel}.AlignToGrid(); }}\n',
                   "TH010",
                   f"`{sel}` セレクタはありません。"
                   "名前のある水平線は Baseline と "
                   "CapHeight だけです")
        for sel, sug in [("meanHeight", "CapHeight"),
                         ("baseLine", "Baseline"),
                         ("stemHeight", "CapHeight"),
                         ("blueHeight", "CapHeight"),
                         ("barHeight", "CapHeight"),
                         ("armHeight", "CapHeight"),
                         ("halfHeight", "CapHeight"),
                         ("fullHeight", "CapHeight")]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"height {sel} did-you-mean only",
                  rc == 1 and "TH010" in err
                  and f"もしかして `{sug}` ですか" in err
                  and "Baseline と CapHeight だけ"
                  not in err, err.strip()[:160])
        # compiler175: stemLine / BaseLine now get the
        # height-line guidance (was: did-you-mean only).
        guided("height stemLine guidance present",
               'glyph("A") { stemLine.AlignToGrid(); }\n',
               "TH010",
               "`stemLine` セレクタはありません。"
               "名前のある水平線は Baseline と "
               "CapHeight だけです")
        rc, stdout, err = check_src(
            'glyph("A") { BaseLine.AlignToGrid(); }\n')
        check("height BaseLine guidance TH004",
              rc == 1 and "TH004" in err
              and "`BaseLine` セレクタはありません" in err
              and "Baseline と CapHeight だけ" in err,
              err.strip()[:160])

        # --- judgment: glyph-name strings, new forms ---
        def glyph_def(name_src):
            return (f'glyph({name_src}) '
                    '{ VerticalPair.Leftmost.AlignToGrid(); '
                    'Baseline.AlignToGrid(); }\n')

        for name, text in [
                ("newline escape compiles",
                 glyph_def(r'"H\nx"')),
                ("ZWJ emoji compiles",
                 glyph_def('"👨\u200d👩"')),
                ("variation selector compiles",
                 glyph_def('"H\ufe0f"')),
                ("NBSP compiles", glyph_def('"H\u00a0x"')),
                ("ideographic space compiles",
                 glyph_def('"H\u3000x"'))] + [
                (f"symbol {sym} compiles",
                 glyph_def(f'"H{sym}x"'))
                for sym in "@+:;()[]{}<>=?!#%&*~`^|$"]:
            ok(f"strings {name}", text)
        for name, name_src, frag in [
                ("literal newline", '"H\nx"',
                 "改行・制御文字は使えません"),
                ("nul escape", r'"H\0x"',
                 "エスケープはありません"),
                ("hex escape", r'"H\x41"',
                 "エスケープはありません"),
                ("octal escape", r'"H\101"',
                 "エスケープはありません")]:
            guided(f"strings {name} guided TH001",
                   glyph_def(name_src), "TH001", frag)
        for name, name_src in [
                ("empty name", '""'),
                ("31 multibyte", '"' + "é" * 31 + '"'),
                ("32 multibyte", '"' + "é" * 32 + '"'),
                ("63 multibyte", '"' + "é" * 63 + '"')]:
            guided(f"strings {name} guided TH043",
                   glyph_def(name_src), "TH043",
                   "グリフ名が長すぎます"
                   if name != "empty name"
                   else "バイト長が 0")

        # --- judgment: tokens px forms, new ---
        for name, text, want_rc, frag in [
                ("tokens val px/int TH104",
                 "tokens { val a = 8.px / 2; }\n" + H,
                 1, "TH104"),
                ("tokens val px<px TH104",
                 "tokens { val a = 8.px < 2.px; }\n" + H,
                 1, "TH104"),
                ("const px-px compiles",
                 "tokens { const a = 8.px - 2.px; }\n" + H,
                 0, "ok:"),
                ("const px/int compiles",
                 "tokens { const a = 8.px / 2; }\n" + H,
                 0, "ok:"),
                ("const px==px compiles",
                 "tokens { const a = 8.px == 2.px; }\n" + H,
                 0, "ok:"),
                ("prep px%int compiles",
                 "prep { var x: px = 8.px % 2; }\n" + H,
                 0, "ok:"),
                ("prep px+int TH104",
                 "prep { var x: px = 8.px + 2; }\n" + H,
                 1, "TH104"),
                ("prep int+px TH104",
                 "prep { var x: px = 2 + 8.px; }\n" + H,
                 1, "TH104"),
                ("prep px*px TH104",
                 "prep { var x: px = 8.px * 2.px; }\n" + H,
                 1, "TH104"),
                ("prep px/px TH104",
                 "prep { var x: px = 8.px / 2.px; }\n" + H,
                 1, "TH104"),
                ("metrics advance px TH104",
                 H + 'metrics("H") { advance = 8.px; }\n',
                 1, "TH104"),
                ("kerning px literal TH104",
                 H + A + 'kerning { pair("H","A") '
                 "=> 8.px; }\n", 1, "TH104"),
                ("compose offset px TH104",
                 'glyph("H") { compose("A" '
                 "@(8.px, 0.funits)); }\n" + A,
                 1, "TH104"),
                ("const px ConstrainTo TH036",
                 "tokens { const a = 8.px; }\n"
                 'glyph("H") { VerticalPair.Leftmost.Width.'
                 "ConstrainTo(Tokens.a); "
                 "Baseline.AlignToGrid(); }\n",
                 1, "TH036"),
                ("fn return px for funits TH017",
                 "fpgm { fn f() -> funits "
                 "{ return 8.px; } }\n" + H, 1, "TH017"),
                ("fn arg px for funits TH104",
                 "fpgm { fn f(a: funits) -> funits "
                 "{ return a; } }\n"
                 "prep { var x: funits = f(8.px); }\n" + H,
                 1, "TH104"),
                ("tape px TH001",
                 "prep { tape[0] = 8.px; }\n" + H,
                 1, "TH001"),
                ("storage px TH010",
                 "prep { storage[0] = 8.px; }\n" + H,
                 1, "TH010")]:
            rc, stdout, err = check_src(text)
            check(f"px {name}",
                  rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:160])

        # --- display friction families (guided at
        # integration) ---
        # Family 1: height-line names, guided TH010.
        for sel in ["cap_height_line", "shoulder", "waist",
                    "crossBar", "middleLine", "touchLine",
                    "capLineTop", "figureLine",
                    "liningFigure", "oldStyleLine",
                    "superiorLine", "inferiorLine",
                    "numeratorLine", "denominatorLine",
                    "ideographicBaseline",
                    "mathematicalBaseline"]:
            guided(f"height {sel} guided TH010",
                   f'glyph("A") {{ {sel}.AlignToGrid(); }}\n',
                   "TH010",
                   "名前のある水平線は Baseline と "
                   "CapHeight だけです")
        # Family 2: stem/blue/snap names, guided TH010.
        for sel in ["blueZoneTop", "stemZone", "snapTop",
                    "snapBottom", "gridZone", "zoneLine",
                    "snapValue", "hintZone", "stemTopLine",
                    "stemBottomLine", "blueTopLine",
                    "blueBottomLine", "snapZoneTop",
                    "snapZoneBottom", "gridZoneTop",
                    "blueZoneHeight"]:
            guided(f"stem/blue {sel} guided TH010",
                   f'glyph("A") {{ {sel}.AlignToGrid(); }}\n',
                   "TH010",
                   "ブルー値／ステムスナップの宣言はなく")
        # Family 3: glyph-internal items, guided TH010.
        glyph_tail = ('glyph("H") { Baseline.AlignToGrid(); '
                      "VerticalPair.Leftmost.AlignToGrid(); ")
        for name in ["sortOrder", "className", "sortIndex",
                     "glyphClass", "glyphCategory",
                     "glyphGroup", "glyphTag", "glyphNote",
                     "glyphColor", "glyphLayer",
                     "displayName", "unicodeName",
                     "productionName", "friendlyName",
                     "altName", "alias"]:
            guided(f"glyph {name} guided TH010",
                   glyph_tail + f"{name} = 1; }}\n",
                   "TH010",
                   "グリフの順序・分類・名前・表示の"
                   "項目はなく")
        # Family 4: metrics-internal items, guided TH001.
        for name in ["topBearing", "bottomBearing", "xMax",
                     "yMax", "centerX", "centerY",
                     "hOrigin", "bearings", "leftAdvance",
                     "rightAdvance", "topAdvance",
                     "bottomAdvance", "advanceVector",
                     "kerningValue", "kernAmount",
                     "sidebearings"]:
            guided(f"metrics {name} guided TH001",
                   H + 'metrics("H") { advance = '
                   "600.funits; "
                   f"{name} = 40.funits; }}\n", "TH001",
                   "項目は advance / lsb / rsb だけです")
        # Family 5: type names, guided TH051.
        for name in ["signed", "rect", "signedInt",
                     "unsignedInt", "ubyte", "offset",
                     "table", "record", "tuple", "map",
                     "set", "dict", "hash", "reference"]:
            guided(f"type {name} guided TH051",
                   f"prep {{ var x: {name} = 1; }}\n" + H,
                   "TH051", f"`{name}` 型はありません")
        # Family 6: top-level blocks, guided TH001.
        for blk in ["prepTable", "fpgmTable",
                    "metricsTable", "kerningTable",
                    "tokensTable", "stab", "programs",
                    "bytecode", "assembly", "code",
                    "program", "routines", "values",
                    "dimensions"]:
            guided(f"block {blk} guided TH001",
                   f"{blk} {{ }}\n" + H, "TH001",
                   f"`{blk}` ブロックはありません")
        # Family 7: fpgm keywords, guided TH001.
        for kw in ["handler", "listener", "observer",
                   "subscriber", "publisher", "emitter",
                   "receiver", "sender", "worker", "task",
                   "thread", "coroutine", "iterator",
                   "comparator"]:
            guided(f"fpgm keyword {kw} guided TH001",
                   f"fpgm {{ {kw} f() -> int "
                   "{ return 1; } }\n" + H, "TH001",
                   f"`{kw}` はありません")
        # Family 8: prep keywords, guided TH001.
        for kw in ["params", "arguments", "parameters",
                   "args", "kwargs", "options", "settings",
                   "data", "result", "output", "input",
                   "temp", "temporary", "cache"]:
            guided(f"prep keyword {kw} guided TH001",
                   f"prep {{ {kw} x: int = 1; }}\n" + H,
                   "TH001", f"`{kw}` はありません")
        # Family 9: methods, guided TH014.
        for name in ["Lerp", "Normalize", "Flip", "Skew",
                     "Justify", "Bind", "Position", "Place",
                     "Grow", "Shrink", "Blend", "Mix",
                     "Tween", "Ease", "Smooth", "Blur"]:
            guided(f"method {name} guided TH014",
                   f'glyph("H") {{ Baseline.{name}(); '
                   "VerticalPair.Leftmost.AlignToGrid(); }\n",
                   "TH014",
                   f"`{name}()` メソッドはありません")
        # Family 10: kerning names guided to pair form.
        for name in ["pairKerning", "delta", "xAdvance",
                     "xPlacement", "yPlacement", "pos",
                     "positioning", "distance", "gap",
                     "tracking", "advance", "bearing",
                     "pairAmount", "pairOffset",
                     "pairSpacing", "kernOffset"]:
            rc, stdout, err = check_src(
                H + A + f'kerning {{ {name}("H", "A") '
                "=> -40.funits; }\n")
            check(f"kerning {name} guided pair form",
                  rc == 1 and "TH001" in err
                  and "具体策" in err
                  and "ラムダ式はありません" not in err
                  and "kerning の項目は pair" in err,
                  err.strip()[:160])
        # Family 11: bool/type argument/assignment,
        # guided TH104.
        for name, text in [
                ("argument false for px",
                 "fpgm { fn f(a: px) -> px "
                 "{ return a; } }\n"
                 "prep { var x: px = f(false); }\n" + H),
                ("argument true for funits",
                 "fpgm { fn f(a: funits) -> funits "
                 "{ return a; } }\n"
                 "prep { var x: funits = f(true); }\n" + H),
                ("argument 1 for bool",
                 "fpgm { fn f(a: bool) -> bool "
                 "{ return a; } }\n"
                 "prep { var x: bool = f(1); }\n" + H),
                ("assign bool to int",
                 "prep { var x: int = 1; x = true; }\n"
                 + H),
                ("assign int to bool",
                 "prep { var x: bool = true; x = 1; }\n"
                 + H)]:
            guided(f"{name} guided TH104", text, "TH104",
                   "引数の型が合いません"
                   if name.startswith("argument")
                   else "代入の型が合いません")
        # Family 12: // top-level / tokens-bare, hinted.
        for name, text, pos in [
                ("top level hinted", "7 // 2;\n" + H, ":1:1:"),
                ("tokens bare hinted",
                 "tokens { 7 // 2; }\n" + H, ":1:10:")]:
            rc, stdout, err = check_src(text)
            check(f"// {name}",
                  rc == 1 and pos + " error: TH001" in err
                  and HINT in err
                  and "具体策" in err,
                  err.strip()[:160])
        # Already-guided contrasts, pinned as measured.
        guided("display guided: height capTop",
               'glyph("A") { capTop.AlignToGrid(); }\n',
               "TH010", "Baseline と CapHeight だけ")
        guided("display guided: glyph unicode",
               glyph_tail + "unicode = 1; }\n", "TH010",
               "コードポイントは指定できません")
        guided("display guided: metrics leftBearing",
               H + 'metrics("H") { advance = 600.funits; '
               "leftBearing = 40.funits; }\n", "TH001",
               "左サイドベアリングは `lsb`")
        guided("display guided: type u64",
               "prep { var x: u64 = 1; }\n" + H, "TH051",
               "`u64` 型はありません")
        guided("display guided: block head",
               "head { }\n" + H, "TH001",
               "`head` ブロックはありません")
        guided("display guided: fpgm def",
               "fpgm { def f() -> int "
               "{ return 1; } }\n" + H, "TH001",
               "`def` はありません")
        guided("display guided: prep let",
               "prep { let x: int = 1; }\n" + H, "TH001",
               "`let` はありません")
        guided("display guided: method Round",
               'glyph("H") { Baseline.Round(); '
               "VerticalPair.Leftmost.AlignToGrid(); }\n",
               "TH014", "`Round()` メソッドはありません")
        rc, stdout, err = check_src(
            H + A + 'kerning { kern("H", "A") '
            "=> -40.funits; }\n")
        check("display guided: kerning kern",
              rc == 1 and "TH001" in err
              and "kerning の項目は pair" in err,
              err.strip()[:160])
        guided("display guided: return funits for int",
               "fpgm { fn f() -> int "
               "{ return 80.funits; } }\n" + H, "TH017",
               "戻り値の型が宣言と合いません")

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
