#!/usr/bin/env python3
"""compiler162 system B: handoff processing (beta2 maintenance).

The judgment-pending items from compiler161 are re-measured
with discriminating variants that differ from the compiler161
pins.  No body code is changed by this system and
diag_catalog.py is not edited here; display-friction families
measured bare (or misguided) below are pinned as the current
wording and reported as candidates with draft wording in
reports/compiler162-b.md, to be taken in at integration as
concrete-advice additions only (same pattern as compiler161).
At integration, update the bare/misguided pins to the new
wording pins (code + concrete advice); that is a wording
follow-up, not an expectation relaxation.

- ``//`` tails: /= &= |= ^= %= && || == < > >= else while
  var ++y +y [y] y++ ? => -> stay at the next line without
  the hint, while --y / -y / (y) relocate to the ``//``
  position with the hint.  Return, for-condition, fn-argument,
  cast, parenthesised, tokens-val, metrics-rsb, ShiftY-arg
  and Width-arg contexts relocate with the hint; glyph-name
  and compose-name contexts are bare TH001 (display family).
- Empty-value CLI: path options accept the space form with
  an empty value too (--output '' / --outline-json '' /
  --input-font '' / --outline-font '' and --outline-font= /
  --config '' / --config= all cancel, rc 0), while
  --stab-host-time '' is rc 2.  --selector-band 0 is rc 0,
  -1 / 1e3 / 0x10 / ' ' are rc 2; --profile AUTO,
  --mode keep and --format JSON are rc 2.
- Split compose: triple 2+1 split, duplicate-same-component
  split, zero-offset and y-offset split are byte-identical
  to the single forms.  Duplicate kerning pair and duplicate
  metrics item are TH050, duplicate fn TH018, duplicate prep
  var / tokens const / tape TH011, unknown component in the
  second split statement TH028, self-compose in the second
  split statement TH026: split compose remains the exception
  among duplicate declarations.
- TH068: Width/Height interleaved with the other axis,
  Baseline/CapHeight before the pair and a repeated Align
  before the pair are exact; a repeated Align between the
  Width lines (either order) reports the Align line naming
  three candidates; Height-Align-Height-diff and
  Align-Height-Height-diff report the Align line; Width
  diff diff and Width/Rightmost-same/Width-diff name an
  extra candidate.
- TH002: Bottom/Right, Right/Top, Baseline/Left,
  Leftmost/Baseline, CapHeight/Left and HorizontalBar/Left
  anchor pairs keep the parallel-ok / perpendicular-TH002
  map; Top anchor + Baseline ShiftY is accepted; Left
  anchor + Leftmost ShiftX is TH014.
- Height selectors: ascenderHeight / xHeightLine /
  baselineHeight / capHeightLine / meanHeight /
  medianHeight get did-you-mean only, while ascenderLine
  now (compiler174) gets the height-line guidance;
  overshoot / xLine already guide to Baseline / CapHeight.
  capTop / blueValues / familyBlues / otherBlues /
  stemSnapH / stemSnapV / hStem / vStem are bare TH010
  (display family).
- Glyph-name strings: \\n escape and emoji / ZWJ / NBSP /
  ${...} names compile; \\0 \\a \\b \\f \\v \\x \\U \\'
  escapes are guided TH001 naming the allowed escapes;
  single-quoted glyph name and single-quoted compose name
  are guided TH001.  Empty compose / metrics / kerning
  names are guided but worded as not-found (display family).
- Tokens px: val px/px, px%px and parenthesised px are
  guided TH104; direct px kerning and compose offset are
  guided TH104; const px ShiftY compiles.  Const px in
  metrics advance / lsb, prep px = funits and bool = 1 are
  bare TH104, val cast<funits>(px) is bare TH044 and const
  px Width.ConstrainTo is bare TH036 (display family).

Display friction families (bare or misguided when measured,
draft wording in reports/compiler162-b.md): height/blue/stem
names above; glyph-internal boundingBox / onCurve /
offCurve / phantom / sideBearing / ligature / mark /
origin / yMin / xMax / yMax / stemWidth / counter / serif
(TH010); metrics-internal bottomSideBearing / xOffset /
yOffset (TH001); types F2DOT14 / Fixed / Tag / dword /
percent / f32 (TH051); top-level blocks font / table /
tables / name / OS2 / loca / glyf / GPOS / GSUB / layout /
features / feature / script / language / axes / variation /
masters / instances / anchors / components / metadata /
info / settings / options / globals (TH001); fpgm keywords
lambda / await / subroutine / macro / inline / extern /
global (TH001); prep keywords declare / dim / set / assign
(TH001); method MoveToGrid (TH014); kerning-internal
kern / pair2 / left misguided to lambda advice (TH001);
duplicate kerning pair / metrics item (TH050) and
self-compose split (TH026) bare; px/bool forms above;
``//`` in glyph/compose names (TH001) bare; empty-name
not-found wording above.  Already-guided contrasts (glyph
bbox, metrics topSideBearing, type float, block module,
keyword def, method SnapToGrid, prep let) are pinned as
measured and not counted as candidates.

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
        for tail in ["/= y;", "&= y;", "|= y;", "^= y;",
                     "%= y;", "&& y;", "|| y;", "== y;",
                     "< y;", "> y;", ">= y;", "else y;",
                     "while y;", "var z: int = 1;",
                     "++y;", "+y;", "[y];", "y++;",
                     "? y;", "=> y;", "-> y;"]:
            rc, stdout, err = check_src(
                "prep { var y: int = 2; "
                f"var x: int = 7 // {tail} }}\n" + H)
            check(f"// tail {tail} relocated (compiler178)",
                  rc == 1 and ":1:39: error: TH001" in err
                  and HINT in err,
                  err.strip()[:160])
        for tail in ["--y;", "-y;", "(y);"]:
            rc, stdout, err = check_src(
                "prep { var y: int = 2; "
                f"var x: int = 7 // {tail} }}\n" + H)
            check(f"// tail {tail} relocated with hint",
                  rc == 1 and ":1:39: error: TH001" in err
                  and HINT in err,
                  err.strip()[:160])
        for name, text, pos in [
                ("return relocated",
                 "fpgm { fn f() -> int "
                 "{ return 7 // 2; } }\n" + H, ":1:33:"),
                ("for condition relocated",
                 "prep { for (var i: int = 0; "
                 "i < 7 // 2; i = i + 1) { } }\n" + H,
                 ":1:35:"),
                ("fn argument relocated",
                 "fpgm { fn f(a: int) -> int "
                 "{ return a; } }\n"
                 "prep { var x: int = f(7 // 2); }\n" + H,
                 ":2:25:"),
                ("cast relocated",
                 "prep { var x: int = "
                 "cast<int>(7 // 2); }\n" + H, ":1:33:"),
                ("parenthesised relocated",
                 "prep { var x: int = (7 // 2); }\n" + H,
                 ":1:24:"),
                ("tokens val relocated",
                 "tokens { val w = 80.funits // 2; }\n"
                 + H, ":1:28:"),
                ("metrics rsb relocated",
                 'metrics("H") { advance = 600.funits; '
                 "rsb = 40.funits // 2; }\n" + H, ":1:54:"),
                ("ShiftY arg relocated",
                 'glyph("H") { Contour[0].Extremes.Top.'
                 "ShiftY(Baseline, 10.funits // 2); }\n",
                 ":1:65:"),
                ("Width arg relocated",
                 'glyph("H") { VerticalPair.Leftmost.'
                 "Width(80.funits // 2); }\n", ":1:52:")]:
            rc, stdout, err = check_src(text)
            check(f"// {name}",
                  rc == 1 and pos + " error: TH001" in err
                  and HINT in err,
                  err.strip()[:160])
        # Display family 11 (integrated): // in name contexts.
        guided("// glyph name guided TH001",
               'glyph("H" // "A") '
               "{ Baseline.AlignToGrid(); }\n", "TH001",
               "名前は1つの文字列リテラル")
        guided("// compose name guided TH001",
               'glyph("H") { compose("A" // "B"); }\n' + A,
               "TH001", "名前は1つの文字列リテラル")

        # --- judgment: empty / whitespace CLI values ---
        base = ["--no-config", "hello.tsharp", "--check"]
        for name, args, want_rc in [
                ("--output '' cancels rc 0",
                 base + ["--output", ""], 0),
                ("--outline-json '' cancels rc 0",
                 base + ["--outline-json", ""], 0),
                ("--input-font '' cancels rc 0",
                 base + ["--input-font", ""], 0),
                ("--outline-font '' cancels rc 0",
                 base + ["--outline-font", ""], 0),
                ("--outline-font= cancels rc 0",
                 base + ["--outline-font="], 0),
                ("--config '' cancels rc 0",
                 ["--config", "", "hello.tsharp",
                  "--check"], 0),
                ("--config= cancels rc 0",
                 ["--config=", "hello.tsharp", "--check"],
                 0),
                ("--stab-host-time '' rc 2",
                 base + ["--stab-host-time", ""], 2),
                ("--selector-band 0 rc 0",
                 base + ["--selector-band", "0"], 0),
                ("--selector-band -1 rc 2",
                 base + ["--selector-band", "-1"], 2),
                ("--selector-band 1e3 rc 2",
                 base + ["--selector-band", "1e3"], 2),
                ("--selector-band 0x10 rc 2",
                 base + ["--selector-band", "0x10"], 2),
                ("--selector-band ' ' rc 2",
                 base + ["--selector-band", " "], 2),
                ("--profile AUTO rc 2",
                 base + ["--profile", "AUTO"], 2),
                ("--mode keep rc 2",
                 base + ["--mode", "keep"], 2),
                ("--format JSON rc 2",
                 base + ["--format", "JSON"], 2)]:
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
        triple21 = compose_hash(
            "triple21",
            'compose("A", "acute"); compose("A");')
        check("compose triple 2+1 split: single bytes, split TH050 (compiler178)",
              triple != "" and triple21 == "",
              f"{triple[:16]} {triple21[:16]}")
        dup_same = compose_hash(
            "dupsame", 'compose("A", "A");')
        dup_same_split = compose_hash(
            "dupsamesplit",
            'compose("A"); compose("A");')
        check("compose dup-same split: single bytes, split TH050 (compiler178)",
              dup_same != "" and dup_same_split == "",
              f"{dup_same[:16]} {dup_same_split[:16]}")
        plain = compose_hash("plain", 'compose("A");')
        zero_off = compose_hash(
            "zerooff",
            'compose("A" @(0.funits, 0.funits));')
        check("compose zero offset: same bytes as plain",
              plain == zero_off != "",
              f"{plain[:16]} {zero_off[:16]}")
        yoff = compose_hash(
            "yoff",
            'compose("A" @(0.funits, 10.funits), '
            '"acute" @(0.funits, 20.funits));')
        yoff_split = compose_hash(
            "yoffsplit",
            'compose("A" @(0.funits, 10.funits)); '
            'compose("acute" @(0.funits, 20.funits));')
        check("compose y-offset split: single bytes, split TH050 (compiler178)",
              yoff != "" and yoff_split == "",
              f"{yoff[:16]} {yoff_split[:16]}")
        for name, text, frag in [
                ("duplicate fn TH018",
                 "fpgm { fn f() -> int { return 1; } "
                 "fn f() -> int { return 2; } }\n" + H,
                 "TH018"),
                ("duplicate prep var TH011",
                 "prep { var x: int = 1; "
                 "var x: int = 2; }\n" + H, "TH011"),
                ("duplicate tokens const TH011",
                 "tokens { const c = 1.px; "
                 "const c = 2.px; }\n" + H, "TH011"),
                ("duplicate tape TH011",
                 "tape<int, 4> t;\ntape<int, 4> t;\n" + H,
                 "TH011"),
                ("unknown in second split TH028",
                 compose_head
                 + 'glyph("Aacute") { compose("A"); '
                   'compose("ZZZ"); }\n', "TH028")]:
            rc, stdout, err = check_src(text)
            check(f"compose contrast {name}",
                  rc == 1 and frag in err,
                  err.strip()[:160])
        # Display family: self compose is bare; duplicate
        # pair / item guide since compiler164.
        guided("duplicate kerning pair guided TH050",
               H + A + 'kerning { pair("H","A") '
               "=> -40.funits; "
               'pair("H","A") => -30.funits; }\n', "TH050",
               "kerning の pair の宣言が重複しています")
        guided("duplicate metrics item guided TH050",
               H + 'metrics("H") { advance = 600.funits; '
               "advance = 700.funits; }\n", "TH050",
               "metrics の `advance` 項目の宣言が重複して"
               "います")
        guided("self compose in second split TH050 before TH026",
               compose_head
               + 'glyph("Aacute") { compose("A"); '
                 'compose("Aacute"); }\n', "TH050",
               "同一グリフ内の compose 文は1つだけです")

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
                ("W/Height/W diff exact",
                 [w, ht, wv, bl], (1, "TH068", 5, [3])),
                ("Height/W/Height diff exact",
                 [ht, w, hv, al], (1, "TH068", 5, [3])),
                ("Align/W/Align/W diff contaminated",
                 [al, w, al, wv, bl],
                 (1, "TH068", 4, [3])),
                ("W/Align/Align/W diff contaminated",
                 [w, al, al, wv, bl],
                 (1, "TH068", 4, [3])),
                ("Baseline/Cap/W/W diff exact",
                 [bl, cap, w, wv], (1, "TH068", 6, [5])),
                ("W/Baseline/W diff exact",
                 [w, bl, wv], (1, "TH068", 5, [3])),
                ("RightW diff first exact",
                 [rwv, w, bl], (1, "TH068", 4, [3])),
                ("Height/Height diff/Height",
                 [ht, hv, ht, al],
                 (1, "TH068", 4, [3])),
                ("W/W diff/W diff",
                 [w, wv, wv, bl],
                 (1, "TH068", 4, [3])),
                ("Cap/W/Cap/W diff exact",
                 [cap, w, cap, wv, bl],
                 (1, "TH068", 6, [4])),
                ("W/RightW same/W diff extra candidate",
                 [w, rw, wv, bl],
                 (1, "TH068", 5, [3])),
                ("HAlign/Height/Height diff",
                 [ha, ht, hv, al],
                 (1, "TH068", 4, [3])),
                ("Height/HAlign/Height diff",
                 [ht, ha, hv, al],
                 (1, "TH068", 4, [3])),
                ("Baseline/W/Baseline/W diff exact",
                 [bl, w, bl, wv], (1, "TH068", 6, [4]))]:
            got = th068(str(len(RESULTS)),
                        'glyph("A") {\n' + "".join(lines)
                        + "}\n")
            check(f"TH068: {name}", got == want,
                  f"got={got} want={want}")

        # --- judgment: TH002 axis map, new anchor pairs ---
        for name, body_text, want_rc, frag in [
                ("Bottom anchor + Right ShiftX ok",
                 "Contour[0].Extremes.Bottom."
                 "AlignToGrid(); "
                 "Contour[0].Extremes.Right."
                 "ShiftX(0.5.px);", 0, "ok:"),
                ("Bottom anchor + Right ShiftY TH002",
                 "Contour[0].Extremes.Bottom."
                 "AlignToGrid(); "
                 "Contour[0].Extremes.Right."
                 "ShiftY(0.5.px);", 1, "TH002"),
                ("Right anchor + Top ShiftX TH002",
                 "Contour[0].Extremes.Right."
                 "AlignToGrid(); "
                 "Contour[0].Extremes.Top."
                 "ShiftX(0.5.px);", 1, "TH002"),
                ("Right anchor + Top ShiftY ok",
                 "Contour[0].Extremes.Right."
                 "AlignToGrid(); "
                 "Contour[0].Extremes.Top."
                 "ShiftY(0.5.px);", 0, "ok:"),
                ("Baseline anchor + Left ShiftX ok",
                 "Baseline.AlignToGrid(); "
                 "Contour[0].Extremes.Left."
                 "ShiftX(0.5.px);", 0, "ok:"),
                ("Baseline anchor + Left ShiftY TH002",
                 "Baseline.AlignToGrid(); "
                 "Contour[0].Extremes.Left."
                 "ShiftY(0.5.px);", 1, "TH002"),
                ("Leftmost anchor + Baseline ShiftX TH002",
                 "VerticalPair.Leftmost.AlignToGrid(); "
                 "Baseline.ShiftX(0.5.px);", 1, "TH002"),
                ("Leftmost anchor + Baseline ShiftY ok",
                 "VerticalPair.Leftmost.AlignToGrid(); "
                 "Baseline.ShiftY(0.5.px);", 0, "ok:"),
                ("Cap anchor + Left ShiftX ok",
                 "CapHeight.AlignToGrid(); "
                 "Contour[0].Extremes.Left."
                 "ShiftX(0.5.px);", 0, "ok:"),
                ("Cap anchor + Left ShiftY TH002",
                 "CapHeight.AlignToGrid(); "
                 "Contour[0].Extremes.Left."
                 "ShiftY(0.5.px);", 1, "TH002"),
                ("HBar anchor + Left ShiftX ok",
                 "HorizontalBar.Middle.AlignToGrid(); "
                 "Contour[0].Extremes.Left."
                 "ShiftX(0.5.px);", 0, "ok:"),
                ("HBar anchor + Left ShiftY TH002",
                 "HorizontalBar.Middle.AlignToGrid(); "
                 "Contour[0].Extremes.Left."
                 "ShiftY(0.5.px);", 1, "TH002"),
                ("Top anchor + Baseline ShiftY ok",
                 "Contour[0].Extremes.Top.AlignToGrid(); "
                 "Baseline.ShiftY(0.5.px); "
                 "VerticalPair.Leftmost.AlignToGrid();",
                 0, "ok:"),
                ("Left anchor + Leftmost ShiftX TH014",
                 "Contour[0].Extremes.Left.AlignToGrid(); "
                 "VerticalPair.Leftmost.ShiftX(0.5.px); "
                 "Baseline.AlignToGrid();", 1, "TH014")]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {body_text} }}\n')
            check(f"TH002 {name}",
                  rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:160])

        # --- judgment: height selector names, new forms ---
        # compiler174: ascenderLine now gets the height-line
        # guidance (was: did-you-mean only).
        for sel in ["ascenderLine"]:
            guided(f"height {sel} guidance present",
                   f'glyph("A") {{ {sel}.AlignToGrid(); }}\n',
                   "TH010",
                   f"`{sel}` セレクタはありません。"
                   "名前のある水平線は Baseline と "
                   "CapHeight だけです")
        for sel, sug in [("ascenderHeight", "CapHeight"),
                         ("xHeightLine", "CapHeight"),
                         ("baselineHeight", "Baseline"),
                         ("capHeightLine", "CapHeight"),
                         ("meanHeight", "CapHeight"),
                         ("medianHeight", "CapHeight")]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"height {sel} did-you-mean only",
                  rc == 1 and "TH010" in err
                  and f"もしかして `{sug}` ですか" in err
                  and "Baseline と CapHeight だけ"
                  not in err,
                  err.strip()[:160])
        for sel in ["overshoot", "xLine"]:
            guided(f"height {sel} guidance present",
                   f'glyph("A") {{ {sel}.AlignToGrid(); }}\n',
                   "TH010",
                   "Baseline と CapHeight だけ")
        # Display family 1 (integrated): height/blue/stem.
        guided("height capTop guided TH010",
               'glyph("A") { capTop.AlignToGrid(); }\n',
               "TH010", "Baseline と CapHeight だけ")
        for sel in ["blueValues", "familyBlues",
                    "otherBlues", "stemSnapH", "stemSnapV",
                    "hStem", "vStem"]:
            guided(f"height {sel} guided TH010",
                   f'glyph("A") {{ {sel}.AlignToGrid(); }}\n',
                   "TH010", "ブルー値／ステムスナップの宣言は"
                   "ありません")

        # --- judgment: glyph-name strings, new forms ---
        def glyph_def(name_src):
            return (f'glyph({name_src}) '
                    '{ VerticalPair.Leftmost.AlignToGrid(); '
                    'Baseline.AlignToGrid(); }\n')

        for name, text in [
                ("newline escape compiles",
                 glyph_def(r'"H\nx"')),
                ("trailing backslash name compiles",
                 glyph_def(r'"H\\"')),
                ("emoji name compiles",
                 glyph_def('"😀"')),
                ("ZWJ name compiles",
                 glyph_def('"A\u200dB"')),
                ("NBSP name compiles",
                 glyph_def('"A\u00a0B"')),
                ("interp-looking name compiles",
                 glyph_def('"H${x}"'))]:
            ok(f"strings {name}", text)
        for esc in [r"\0", r"\a", r"\b", r"\f", r"\v",
                    r"\x", r"\U", r"\'"]:
            guided(f"strings escape {esc} guided TH001",
                   glyph_def(f'"H{esc}x"'), "TH001",
                   "使えるエスケープは")
        guided("strings single-quoted glyph TH001",
               glyph_def("'H'"), "TH001",
               "単一引用符ではなく二重引用符")
        guided("strings single-quoted compose TH001",
               compose_head
               + 'glyph("Aacute") { compose(\'A\'); }\n',
               "TH001", "文字リテラルはありません")
        # Display family 12 (integrated): empty names.
        guided("strings empty compose guided TH028",
               compose_head
               + 'glyph("Aacute") { compose(""); }\n',
               "TH028", "グリフ名が空です")
        guided("strings empty metrics guided TH042",
               'metrics("") { advance = 600.funits; }\n'
               + H, "TH042", "グリフ名が空です")
        guided("strings empty kerning guided TH033",
               'kerning { pair("", "A") '
               "=> -40.funits; }\n" + H + A, "TH033",
               "グリフ名が空です")

        # --- judgment: tokens px forms, new ---
        for name, text, want_rc, frag in [
                ("tokens val px/px TH104",
                 "tokens { val a = 8.px / 2.px; }\n" + H,
                 1, "TH104"),
                ("tokens val px%px TH104",
                 "tokens { val a = 8.px % 3.px; }\n" + H,
                 1, "TH104"),
                ("tokens val paren px TH104",
                 "tokens { val a = (8.px); }\n" + H,
                 1, "TH104"),
                ("direct px kerning TH104",
                 'kerning { pair("H", "A") => -4.px; }\n'
                 + H + A, 1, "TH104"),
                ("direct px compose offset TH104",
                 compose_head
                 + 'glyph("Aacute") { compose("A" '
                   "@(10.px, 0.px)); }\n", 1, "TH104"),
                ("const px ShiftY compiles",
                 "tokens { const c = 8.px; }\n"
                 'glyph("H") { Baseline.AlignToGrid(); '
                 "CapHeight.ShiftY(Tokens.c); "
                 "VerticalPair.Leftmost.AlignToGrid(); }\n",
                 0, "ok:")]:
            rc, stdout, err = check_src(text)
            check(f"px {name}",
                  rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:160])
        # Display family: bare px / bool forms.
        guided("px const px metrics advance guided TH104",
             "tokens { const c = 8.px; }\n"
             'metrics("H") { advance = Tokens.c; }\n' + H,
             "TH104", "px の const は渡せない")
        guided("px const px metrics lsb guided TH104",
             "tokens { const c = 8.px; }\n"
             'metrics("H") { advance = 600.funits; '
             "lsb = Tokens.c; }\n" + H, "TH104",
             "px の const は渡せない")
        guided("px prep px = funits guided TH104",
               "prep { var x: px = 80.funits; }\n" + H,
               "TH104", "px 型の変数に funits は代入"
               "できません")
        guided("px val cast funits from px guided TH044",
               "tokens { val a = cast<funits>(8.px); }\n"
               + H, "TH044", "px からの cast は置けない")
        guided("px const px Width ConstrainTo guided TH036",
             "tokens { const c = 8.px; }\n"
             'glyph("H") { VerticalPair.Leftmost.Width.'
             "ConstrainTo(Tokens.c); "
             "Baseline.AlignToGrid(); }\n", "TH036",
             "px の const は渡せない")
        guided("bool var = 1 guided TH104",
               "prep { var x: bool = 1; }\n" + H, "TH104",
               "bool 型には true / false だけ")
        ok("bool var = true compiles",
           "prep { var x: bool = true; }\n" + H)

        # --- display friction families (bare pins) ---
        glyph_tail = ('glyph("H") { Baseline.AlignToGrid(); '
                      "VerticalPair.Leftmost.AlignToGrid(); ")
        for name, frag in [
                ("boundingBox", "輪郭の外接矩形の項目はなく"),
                ("onCurve", "輪郭の点は輪郭JSON"),
                ("offCurve", "輪郭の点は輪郭JSON"),
                ("phantom", "ファントムポイントの項目はなく"),
                ("sideBearing", "glyph ブロック内では宣言"
                 "できません"),
                ("ligature", "合字・マーク配置の宣言はなく"),
                ("mark", "合字・マーク配置の宣言はなく"),
                ("origin", "原点の項目はなく"),
                ("yMin", "輪郭の外接矩形の項目はなく"),
                ("xMax", "輪郭の外接矩形の項目はなく"),
                ("yMax", "輪郭の外接矩形の項目はなく"),
                ("stemWidth", "ステム幅は VerticalPair"),
                ("counter", "その部位は Contour"),
                ("serif", "その部位は Contour")]:
            guided(f"glyph {name} guided TH010",
                   glyph_tail + f"{name} = 1; }}\n", "TH010",
                   frag)
        for name in ["bottomSideBearing", "xOffset",
                     "yOffset"]:
            guided(f"metrics {name} guided TH001",
                   H + 'metrics("H") { advance = 600.funits; '
                   f"{name} = 40.funits; }}\n", "TH001",
                   f"metricsに `{name}` の項目はありません")
        for name in ["F2DOT14", "Fixed", "Tag", "dword",
                     "percent", "f32"]:
            guided(f"type {name} guided TH051",
                   f"prep {{ var x: {name} = 1; }}\n" + H,
                   "TH051", f"`{name}` 型はありません")
        for blk in ["font", "table", "tables", "name",
                    "OS2", "loca", "glyf", "GPOS", "GSUB",
                    "layout", "features", "feature",
                    "script", "language", "axes",
                    "variation", "masters", "instances",
                    "anchors", "components", "metadata",
                    "info", "settings", "options",
                    "globals"]:
            guided(f"block {blk} guided TH001",
                   f"{blk} {{ }}\n" + H, "TH001",
                   f"`{blk}` ブロックはありません")
        for kw in ["lambda", "await", "subroutine",
                   "macro", "inline", "extern", "global"]:
            guided(f"fpgm keyword {kw} guided TH001",
                   f"fpgm {{ {kw} f() -> int "
                   "{ return 1; } }\n" + H, "TH001",
                   "`async` / `await` はありません"
                   if kw == "await"
                   else f"`{kw}` はありません")
        for kw in ["declare", "dim", "set", "assign"]:
            guided(f"prep keyword {kw} guided TH001",
                   f"prep {{ {kw} x: int = 1; }}\n" + H,
                   "TH001", f"`{kw}` はありません")
        guided("method MoveToGrid guided TH014",
               'glyph("H") { Baseline.MoveToGrid(); '
               "VerticalPair.Leftmost.AlignToGrid(); }\n",
               "TH014", "`MoveToGrid()` メソッドは"
               "ありません")
        # Display family 9 (integrated): kerning-internal
        # names get kerning-specific advice, not lambda.
        for name in ["kern", "pair2", "left"]:
            guided(f"kerning {name} guided TH001",
                   H + A + f'kerning {{ {name}("H", "A") '
                   "=> -40.funits; }\n", "TH001",
                   "kerning の項目は pair")
        # Already-guided contrasts, pinned as measured.
        guided("display guided: glyph bbox",
               glyph_tail + "bbox = 1; }\n", "TH010",
               "輪郭の外接矩形の項目はなく")
        guided("display guided: metrics topSideBearing",
               H + 'metrics("H") { advance = 600.funits; '
               "topSideBearing = 40.funits; }\n", "TH001",
               "metricsに `topSideBearing` の項目は"
               "ありません")
        guided("display guided: type float",
               "prep { var x: float = 1; }\n" + H,
               "TH051", "`float` 型はありません")
        guided("display guided: block module",
               "module { }\n" + H, "TH001",
               "`module` はありません")
        guided("display guided: keyword def",
               "fpgm { def f() -> int "
               "{ return 1; } }\n" + H, "TH001",
               "`def` はありません")
        guided("display guided: method SnapToGrid",
               'glyph("H") { Baseline.SnapToGrid(); '
               "VerticalPair.Leftmost.AlignToGrid(); }\n",
               "TH014", "`SnapToGrid()` メソッドは"
               "ありません")
        guided("display guided: prep let",
               "prep { let x: int = 1; }\n" + H, "TH001",
               "`let` はありません")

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
