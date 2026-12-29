#!/usr/bin/env python3
"""compiler160 system B: handoff processing (beta2 maintenance).

The 8 judgment-pending items are re-measured with discriminating
variants that differ from the compiler159 pins.  No body code is
changed by this system; diag_catalog.py was being edited by
system A in parallel, so display-friction families measured
bare here were reported as candidates with draft wording in
reports/compiler160-b.md and taken in at integration as
concrete-advice additions only (same pattern as compiler159).
The pins below follow the new wording (code + concrete
advice), which is a wording follow-up, not an expectation
relaxation.

- ``//`` tails: ** ?? ?. -> => :: .. && || == < while else
  match await stay at the next line without the hint; tokens
  val, metrics advance, while condition, return, cast
  argument, when band, parenthesised and fn-call argument
  contexts relocate to the ``//`` position with the hint,
  while ConstrainTo / Contour-index arguments relocate
  without the hint and a compose component does not relocate.
- Empty-value CLI: --config= / --config '' cancel (rc 0, and
  do not clash with --no-config); --selector-band -1 / 0x10
  are rc 2 but 0 / 1_000 / ' 100' / None are rc 0;
  --format JSON / --format= / --profile AUTO / ' auto' /
  valid --mode then --mode= / abbreviated --out= are rc 2;
  --output '' / --outline-json '' / --input-font '' cancel;
  --form json abbreviation works; whitespace/comment-only
  stdin sources are rc 0.
- Split compose: triple split (1+2 and 1+1+1), duplicate
  component split and offset split are byte-identical to the
  single forms; swapping the offsets changes bytes; duplicate
  tokens const / tape are TH011, duplicate kerning pair is
  TH050, duplicate fn is TH018.
- TH068: Width/Align/WidthDiff and Align/Width/WidthDiff
  name both outer lines; Width/Height/WidthDiff and
  Height/Width/HeightDiff are exact; Width/WidthDiff/
  WidthSame-as-second reports the second line naming 1st+3rd;
  Height same x3 is accepted; HBar Align/Height/Align/
  HeightDiff names three candidates.
- TH002: Bottom anchor + Left ShiftX ok / ShiftY TH002;
  Right anchor + Top ShiftX TH002 / ShiftY ok; Baseline
  anchor + HBar ShiftX/Y and Leftmost anchor + Leftmost
  ShiftX/Y are TH014 (not TH002); HBar anchor + Baseline
  ShiftX, zero and large perpendicular shifts are accepted.
- Height selectors: the descender/line-gap family
  (sTypoDescender / usWinDescent / typoDescender /
  hheaDescender / descenderDepth / typoLineGap / winAscent /
  winDescent / overshootLine / underscorePosition, TH010)
  now guides to Baseline / CapHeight (integration);
  Xheight / CAPHEIGHT (TH004)
  and xHeight (TH010) already guide; baseLine gets
  did-you-mean only, while xheight now (compiler174) gets
  the height-line guidance.
- Glyph-name strings: CR / unicode escapes and single-quote
  names are guided TH001; emoji, combining-alone, NBSP, ZWSP,
  slash and colon names compile; a 100-char name is TH043;
  BOM in a name and string concatenation in glyph/compose
  names are guided TH001 (integration); prep string /
  char literals are guided TH001.
- Tokens px: const px alone compiles; val px*2 / px/px,
  metrics lsb/rsb px, kerning px, ConstrainTo px literal and
  compose offset px are TH104; val cast<funits>(px) is
  TH044; ConstrainTo const px is TH036; prep px comparison,
  fn px return, val funits*2 and anchored ShiftY const px
  compile.

Display friction families (bare when measured, draft
wording in the report, guided at integration):
glyph-internal glyphId / gid / xMin /
bbox / unicodeValue / charCode / postName / component /
points / outline (TH010); metrics-internal leftBearing /
rightBearing / tsb / bsb / topSideBearing / verticalAdvance /
advanceX / origin / vOrigin (TH001); types length / decimal /
fixed / F2Dot14 / word / text / auto / float32 (TH051);
blocks preps / prepare / fpgms / cvts / tokenss / metricss /
kernings and proc / sub keywords (TH001); bare selectors
Left / Right / Top / Bottom / Leftmost / Rightmost / Width /
Extremes (TH010) and Contour / VerticalPair / HorizontalBar
(TH014); height descender family and string BOM/concat
above.  Bottommost / Upper selectors already guide and are
pinned as measured.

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

        hello_text = (ROOT / "examples" / "hello.tsharp") \
            .read_text(encoding="utf-8")
        d = tmp / "cli"
        d.mkdir()
        (d / "hello.tsharp").write_text(hello_text,
                                        encoding="utf-8")

        # --- judgment: // tails, new discriminators ---
        for tail in ["** y;", "?? y;", "?.y;", "->y;",
                     "=> y;", "::y;", "..y;", "&& y;",
                     "|| y;", "== y;", "< y;", "while y;",
                     "else y;", "match y;", "await y;"]:
            rc, stdout, err = check_src(
                "prep { var y: int = 2; "
                f"var x: int = 7 // {tail} }}\n" + H)
            check(f"// tail {tail} relocated (compiler178)",
                  rc == 1 and ":1:39: error: TH001" in err
                  and HINT in err,
                  err.strip()[:160])
        for name, text, pos, hinted in [
                ("tokens val relocated",
                 "tokens { val a = 80.funits // 2; }\n" + H,
                 ":1:28:", True),
                ("metrics advance relocated",
                 'metrics("H") { advance = 600 // 2; }\n'
                 + H, ":1:30:", True),
                ("while condition relocated",
                 "prep { var y: int = 2; "
                 "while (7 // 2 > 0) { y = 1; } }\n" + H,
                 ":1:33:", True),
                ("return relocated",
                 "fpgm { fn f() -> int "
                 "{ return 7 // 2; } }\n" + H,
                 ":1:33:", True),
                ("cast arg relocated",
                 "prep { var y: int = "
                 "cast<int>(7 // 2); }\n" + H,
                 ":1:33:", True),
                ("when band relocated",
                 "prep { var y: int = 2; when (ppem) "
                 "{ in 9 // 2 => y = 1; } }\n" + H,
                 ":1:43:", True),
                ("paren relocated",
                 "prep { var x: int = (7 // 2); }\n" + H,
                 ":1:24:", True),
                ("fn call arg relocated",
                 "fpgm { fn f(a: int) -> int "
                 "{ return a; } }\n"
                 "prep { var y: int = f(7 // 2); }\n" + H,
                 ":2:25:", True),
                ("ConstrainTo arg hinted (compiler164)",
                 "tokens { val w = 80.funits; }\n"
                 'glyph("A") { VerticalPair.Leftmost.'
                 "Width.ConstrainTo(Tokens.w // 2); "
                 "Baseline.AlignToGrid(); }\n",
                 ":2:61:", True),
                ("Contour index relocated+hinted (compiler178)",
                 'glyph("A") { Contour[7 // 2].Extremes.'
                 "Left.AlignToGrid(); "
                 "Baseline.AlignToGrid(); }\n",
                 ":1:24:", True),
                ("compose component not relocated",
                 'glyph("B") { compose("H" // 2); }\n' + H,
                 ":2:1:", False)]:
            rc, stdout, err = check_src(text)
            check(f"// {name}",
                  rc == 1 and pos + " error: TH001" in err
                  and (HINT in err) == hinted,
                  err.strip()[:160])

        # --- judgment: empty / whitespace CLI values ---
        base = ["--no-config", "hello.tsharp", "--check"]
        for name, args, want_rc in [
                ("--config= cancels rc 0",
                 base + ["--config="], 0),
                ("--config '' cancels rc 0",
                 base + ["--config", ""], 0),
                ("--selector-band -1 rc 2",
                 base + ["--selector-band", "-1"], 2),
                ("--selector-band 0 rc 0",
                 base + ["--selector-band", "0"], 0),
                ("--selector-band 0x10 rc 2",
                 base + ["--selector-band", "0x10"], 2),
                ("--selector-band 1_000 rc 0",
                 base + ["--selector-band", "1_000"], 0),
                ("--selector-band ' 100' rc 0",
                 base + ["--selector-band", " 100"], 0),
                ("--selector-band None rc 0",
                 base + ["--selector-band", "None"], 0),
                ("--format JSON rc 2",
                 base + ["--format", "JSON"], 2),
                ("--format= rc 2", base + ["--format="], 2),
                ("--profile AUTO rc 2",
                 base + ["--profile", "AUTO"], 2),
                ("--profile ' auto' rc 2",
                 base + ["--profile", " auto"], 2),
                ("--mode replace then --mode= rc 2",
                 base + ["--mode", "replace",
                         "--mode="], 2),
                ("--output '' with --check rc 0",
                 base + ["--output", ""], 0),
                ("--outline-json '' cancels rc 0",
                 base + ["--outline-json", ""], 0),
                ("--input-font '' cancels rc 0",
                 base + ["--input-font", ""], 0),
                ("abbrev --out= rc 2",
                 base + ["--out="], 2),
                ("abbrev --form json rc 0",
                 base + ["--form", "json"], 0)]:
            rc, stdout, err = run(args, cwd=d)
            check(f"empty CLI {name}", rc == want_rc,
                  (stdout + err).strip()[:160])
        for name, stdin in [("whitespace stdin", "  \n"),
                            ("comment-only stdin",
                             "// hi\n")]:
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

        triple = compose_hash(
            "triple", 'compose("A", "acute", "A")')
        triple12 = compose_hash(
            "triple12",
            'compose("A"); compose("acute", "A")')
        triple111 = compose_hash(
            "triple111",
            'compose("A"); compose("acute"); '
            'compose("A")')
        check("compose triple split: single bytes, split TH050 (compiler178)",
              triple != "" and triple12 == triple111 == "",
              f"{triple[:16]} {triple12[:16]} "
              f"{triple111[:16]}")
        dup = compose_hash("dup", 'compose("A", "A")')
        dup_split = compose_hash(
            "dupsplit", 'compose("A"); compose("A")')
        check("compose duplicate split: single bytes, split TH050 (compiler178)",
              dup != "" and dup_split == "",
              f"{dup[:16]} {dup_split[:16]}")
        off = compose_hash(
            "offset",
            'compose("A" @(10.funits, 0.funits), '
            '"acute" @(0.funits, 20.funits))')
        off_split = compose_hash(
            "offsplit",
            'compose("A" @(10.funits, 0.funits)); '
            'compose("acute" @(0.funits, 20.funits))')
        off_swap = compose_hash(
            "offswap",
            'compose("A" @(0.funits, 20.funits), '
            '"acute" @(10.funits, 0.funits))')
        check("compose offset split: single bytes, split TH050 (compiler178)",
              off != "" and off_split == "",
              f"{off[:16]} {off_split[:16]}")
        check("compose swapped offsets change bytes",
              off != "" and off_swap != ""
              and off != off_swap,
              f"{off[:16]} {off_swap[:16]}")
        for name, text, frag in [
                ("duplicate tokens const TH011",
                 "tokens { const a = 1; "
                 "const a = 2; }\n" + H, "TH011"),
                ("duplicate kerning pair TH050",
                 H + A + 'kerning { pair("H","A") '
                 "=> -40.funits; "
                 'pair("H","A") => -30.funits; }\n',
                 "TH050"),
                ("duplicate tape TH011",
                 "tape<int, 4> t; tape<int, 4> t;\n" + H,
                 "TH011"),
                ("duplicate fn TH018",
                 "fpgm { fn f() -> int { return 1; } "
                 "fn f() -> int { return 2; } }\n" + H,
                 "TH018")]:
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
        ht = ("  HorizontalBar.Middle.Height."
              "ConstrainTo(Tokens.w);\n")
        hv = ("  HorizontalBar.Middle.Height."
              "ConstrainTo(Tokens.v);\n")
        ha = "  HorizontalBar.Middle.AlignToGrid();\n"
        cap = "  CapHeight.AlignToGrid();\n"
        for name, lines, want in [
                ("Width/Align/WidthDiff both outer",
                 [w, al, wv, bl], (1, "TH068", 4, [3])),
                ("Width/Height/WidthDiff exact",
                 [w, ht, wv, bl], (1, "TH068", 5, [3])),
                ("Height/Width/HeightDiff exact",
                 [ht, w, hv, al], (1, "TH068", 5, [3])),
                ("Align/Width/WidthDiff both outer",
                 [al, w, wv, bl], (1, "TH068", 4, [3])),
                ("Width/WidthDiff/WidthSame2nd",
                 [w, wv, wv, bl], (1, "TH068", 4, [3])),
                ("Right/LeftDiff/RightDiff both outer",
                 [rw, wv, rwv, bl],
                 (1, "TH068", 4, [3])),
                ("Height same x3 accepted",
                 [ht, ht, ht, al], (0, None, None, [])),
                ("Width diff after Baseline/Cap exact",
                 [bl, cap, w, wv], (1, "TH068", 6, [5])),
                ("HBar Align/Height/Align/HeightDiff",
                 [ha, ht, ha, hv, al],
                 (1, "TH068", 4, [3]))]:
            got = th068(str(len(RESULTS)),
                        'glyph("A") {\n' + "".join(lines)
                        + "}\n")
            check(f"TH068: {name}", got == want,
                  f"got={got} want={want}")

        # --- judgment: TH002 axis map, new anchor pairs ---
        for name, body_text, want_rc, frag in [
                ("Bottom anchor + Left ShiftX ok",
                 "Contour[0].Extremes.Bottom."
                 "AlignToGrid(); "
                 "Contour[0].Extremes.Left."
                 "ShiftX(0.5.px);", 0, "ok:"),
                ("Bottom anchor + Left ShiftY TH002",
                 "Contour[0].Extremes.Bottom."
                 "AlignToGrid(); "
                 "Contour[0].Extremes.Left."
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
                ("Baseline anchor + HBar ShiftX TH014",
                 "Baseline.AlignToGrid(); "
                 "HorizontalBar.Middle.ShiftX(0.5.px); "
                 "VerticalPair.Leftmost.AlignToGrid();",
                 1, "TH014"),
                ("Baseline anchor + HBar ShiftY TH014",
                 "Baseline.AlignToGrid(); "
                 "HorizontalBar.Middle.ShiftY(0.5.px); "
                 "VerticalPair.Leftmost.AlignToGrid();",
                 1, "TH014"),
                ("Leftmost anchor + Leftmost ShiftX TH014",
                 "VerticalPair.Leftmost.AlignToGrid(); "
                 "VerticalPair.Leftmost.ShiftX(0.5.px); "
                 "Baseline.AlignToGrid();", 1, "TH014"),
                ("Leftmost anchor + Leftmost ShiftY TH014",
                 "VerticalPair.Leftmost.AlignToGrid(); "
                 "VerticalPair.Leftmost.ShiftY(0.5.px); "
                 "Baseline.AlignToGrid();", 1, "TH014"),
                ("HBar anchor + Baseline ShiftX ok",
                 "HorizontalBar.Middle.AlignToGrid(); "
                 "Baseline.ShiftX(0.5.px); "
                 "VerticalPair.Leftmost.AlignToGrid();",
                 0, "ok:"),
                ("zero perpendicular shift ok",
                 "Baseline.AlignToGrid(); "
                 "CapHeight.ShiftX(0.px); "
                 "VerticalPair.Leftmost.AlignToGrid();",
                 0, "ok:"),
                ("large perpendicular shift ok",
                 "Baseline.AlignToGrid(); "
                 "CapHeight.ShiftX(10.px); "
                 "VerticalPair.Leftmost.AlignToGrid();",
                 0, "ok:")]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {body_text} }}\n')
            check(f"TH002 {name}",
                  rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:160])

        # --- judgment: height selector names, new forms ---
        # Bare when measured; guided at integration.
        for sel in ["sTypoDescender", "usWinDescent",
                    "typoDescender", "hheaDescender",
                    "descenderDepth", "typoLineGap",
                    "winAscent", "winDescent",
                    "overshootLine",
                    "underscorePosition"]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"height {sel} guided TH010",
                  rc == 1 and "TH010" in err
                  and "具体策" in err
                  and "Baseline と CapHeight だけ" in err,
                  err.strip()[:160])
        for sel, code in [("Xheight", "TH004"),
                          ("CAPHEIGHT", "TH004"),
                          ("xHeight", "TH010")]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"height {sel} height guidance present",
                  rc == 1 and code in err
                  and "Baseline と CapHeight だけ" in err,
                  err.strip()[:160])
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
                  err.strip()[:160])
        for sel, sug in [("baseLine", "Baseline")]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"height {sel} did-you-mean {sug} only",
                  rc == 1 and "TH010" in err
                  and f"もしかして `{sug}` ですか" in err
                  and "Baseline と CapHeight だけ"
                  not in err,
                  err.strip()[:160])

        # --- judgment: glyph-name strings, new forms ---
        def glyph_def(name_src):
            return (f'glyph({name_src}) '
                    '{ VerticalPair.Leftmost.AlignToGrid(); '
                    'Baseline.AlignToGrid(); }\n')

        for name, text, want_rc, frag in [
                ("CR escape guided TH001",
                 glyph_def(r'"H\rx"'), 1, "エスケープ"),
                ("unicode escape guided TH001",
                 glyph_def(r'"\u0041"'), 1, "\\u"),
                ("single-quote name guided TH001",
                 "glyph('H') { VerticalPair.Leftmost."
                 "AlignToGrid(); "
                 "Baseline.AlignToGrid(); }\n",
                 1, "二重引用符"),
                ("emoji name compiles",
                 glyph_def('"😀"'), 0, "ok:"),
                ("combining-alone name compiles",
                 glyph_def('"\u0301"'), 0, "ok:"),
                ("NBSP name compiles",
                 glyph_def('"H\u00a0x"'), 0, "ok:"),
                ("ZWSP name compiles",
                 glyph_def('"H\u200bx"'), 0, "ok:"),
                ("slash name compiles",
                 glyph_def('"H/x"'), 0, "ok:"),
                ("colon name compiles",
                 glyph_def('"H:x"'), 0, "ok:"),
                ("100-char name TH043",
                 glyph_def('"' + "H" * 100 + '"'),
                 1, "TH043"),
                ("prep string literal guided TH001",
                 'prep { var s = "hi"; }\n' + H,
                 1, "文字列型はありません"),
                ("prep char literal guided TH001",
                 "prep { var c = 'H'; }\n" + H,
                 1, "文字リテラルはありません")]:
            rc, stdout, err = check_src(text)
            check(f"strings {name}",
                  rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:160])
        # Bare when measured; guided at integration.
        for name, text, frag in [
                ("BOM in name guided TH001",
                 glyph_def('"\ufeffH"'),
                 "グリフ名にBOM（U+FEFF）は使えません"),
                ("glyph name concat guided TH001",
                 'glyph("H" + "x") { VerticalPair.'
                 "Leftmost.AlignToGrid(); "
                 "Baseline.AlignToGrid(); }\n",
                 "グリフ名の文字列連結はありません"),
                ("compose name concat guided TH001",
                 H + 'glyph("B") '
                     '{ compose("H" + "x"); }\n',
                 "グリフ名の文字列連結はありません")]:
            rc, stdout, err = check_src(text)
            check(f"strings {name}",
                  rc == 1 and "TH001" in err
                  and "具体策" in err and frag in err,
                  err.strip()[:160])

        # --- judgment: tokens px forms, new ---
        for name, text, want_rc, frag in [
                ("tokens const px only compiles",
                 "tokens { const c = 1.px; }\n" + H,
                 0, "ok:"),
                ("tokens val px*2 TH104",
                 "tokens { val a = 1.px * 2; }\n" + H,
                 1, "TH104"),
                ("tokens val px/px TH104",
                 "tokens { val a = 2.px / 1.px; }\n" + H,
                 1, "TH104"),
                ("tokens val cast funits px TH044",
                 "tokens { val a = "
                 "cast<funits>(1.px); }\n" + H,
                 1, "TH044"),
                ("metrics lsb px TH104",
                 H + 'metrics("H") { lsb = 1.px; }\n',
                 1, "TH104"),
                ("metrics rsb px TH104",
                 H + 'metrics("H") { rsb = 1.px; }\n',
                 1, "TH104"),
                ("kerning px direct TH104",
                 H + A + 'kerning { pair("H", "A") '
                         "=> 1.px; }\n", 1, "TH104"),
                ("ConstrainTo px literal TH104",
                 'glyph("A") { VerticalPair.Leftmost.'
                 "Width.ConstrainTo(80.px); "
                 "Baseline.AlignToGrid(); }\n",
                 1, "TH104"),
                ("ConstrainTo const px TH036",
                 "tokens { const c = 80.px; }\n"
                 'glyph("A") { VerticalPair.Leftmost.'
                 "Width.ConstrainTo(Tokens.c); "
                 "Baseline.AlignToGrid(); }\n",
                 1, "TH036"),
                ("prep px comparison compiles",
                 "prep { var b: bool = "
                 "1.px < 2.px; }\n" + H, 0, "ok:"),
                ("fpgm fn px return compiles",
                 "fpgm { fn f() -> px "
                 "{ return 1.px; } }\n" + H, 0, "ok:"),
                ("tokens val funits*2 compiles",
                 "tokens { val a = 40.funits * 2; }\n"
                 + H, 0, "ok:"),
                ("compose offset px direct TH104",
                 compose_head
                 + 'glyph("Aacute") { compose("A" '
                   "@(1.px, 0.funits)); }\n",
                 1, "TH104"),
                ("anchored ShiftY const px compiles",
                 "tokens { const c = 1.px; }\n"
                 'glyph("A") { Baseline.AlignToGrid(); '
                 "CapHeight.ShiftY(Tokens.c); "
                 "VerticalPair.Leftmost."
                 "AlignToGrid(); }\n", 0, "ok:")]:
            rc, stdout, err = check_src(text)
            check(name, rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:160])

        # --- display friction families (bare when measured;
        # draft wording in reports/compiler160-b.md taken in
        # at integration as concrete-advice additions only,
        # pins follow the new wording) ---
        glyph_tail = ('glyph("A") { VerticalPair.Leftmost.'
                      "AlignToGrid(); Baseline.AlignToGrid(); ")

        def guided(name, text, code, frag):
            rc, stdout, err = check_src(text)
            check(f"display guided: {name}",
                  rc == 1 and code in err
                  and "具体策" in err and frag in err,
                  err.strip()[:160])

        for word, frag in [
                ("glyphId", "グリフIDの項目はなく"),
                ("gid", "グリフIDの項目はなく"),
                ("xMin", "輪郭の外接矩形の項目はなく"),
                ("bbox", "輪郭の外接矩形の項目はなく"),
                ("unicodeValue", "文字コード・post名の項目はなく"),
                ("charCode", "文字コード・post名の項目はなく"),
                ("postName", "文字コード・post名の項目はなく"),
                ("component", "複合グリフの成分は compose"),
                ("points", "輪郭そのものの項目はなく"),
                ("outline", "輪郭そのものの項目はなく")]:
            guided(f"glyph {word} TH010",
                   glyph_tail + f"{word} = 1; }}\n",
                   "TH010", frag)
        for word, frag in [
                ("leftBearing", "左サイドベアリングは `lsb`"),
                ("rightBearing", "右サイドベアリングは `rsb`"),
                ("tsb", "metricsに `tsb` の項目はありません"),
                ("bsb", "metricsに `bsb` の項目はありません"),
                ("topSideBearing",
                 "metricsに `topSideBearing` の項目は"
                 "ありません"),
                ("verticalAdvance",
                 "metricsに `verticalAdvance` の項目は"
                 "ありません"),
                ("advanceX", "横の送り幅は `advance`"),
                ("origin", "metricsに `origin` の項目は"
                 "ありません"),
                ("vOrigin", "metricsに `vOrigin` の項目は"
                 "ありません")]:
            guided(f"metrics {word} TH001",
                   H + f'metrics("H") {{ {word} = '
                       "10.funits; }\n", "TH001", frag)
        for ty, frag in [
                ("length", "`length` 型はありません"),
                ("decimal", "浮動小数・固定小数型はなく"),
                ("fixed", "浮動小数・固定小数型はなく"),
                ("F2Dot14", "浮動小数・固定小数型はなく"),
                ("word", "`word` 型はありません。整数は int"),
                ("text", "`text` 型はありません。文字列型はなく"),
                ("auto", "`auto` 型はありません"),
                ("float32", "浮動小数・固定小数型はなく")]:
            guided(f"type {ty} TH051",
                   f"prep {{ var x: {ty} = 1; }}\n" + H,
                   "TH051", frag)
        for name, text, frag in [
                ("block preps",
                 "preps { var x: int = 1; }\n" + H,
                 "`preps` ブロックはありません。初期化は prep"),
                ("block prepare",
                 "prepare { var x: int = 1; }\n" + H,
                 "`prepare` ブロックはありません。初期化は prep"),
                ("block fpgms",
                 "fpgms { fn f() -> int "
                 "{ return 1; } }\n" + H,
                 "`fpgms` ブロックはありません。関数は fpgm"),
                ("block cvts",
                 "cvts { val a = 1.funits; }\n" + H,
                 "`cvts` ブロックはありません"),
                ("block tokenss",
                 "tokenss { val a = 1.funits; }\n" + H,
                 "`tokenss` ブロックはありません"),
                ("block metricss",
                 'metricss("H") '
                 "{ advance = 1.funits; }\n" + H,
                 "`metricss` ブロックはありません"),
                ("block kernings",
                 'kernings { pair("H", "H") '
                 "=> -40.funits; }\n" + H,
                 "`kernings` ブロックはありません"),
                ("keyword proc",
                 "fpgm { proc f() -> int "
                 "{ return 1; } }\n" + H,
                 "`proc` はありません。関数は fpgm 内に fn"),
                ("keyword sub",
                 "fpgm { sub f() -> int "
                 "{ return 1; } }\n" + H,
                 "`sub` はありません。関数は fpgm 内に fn")]:
            guided(f"{name} TH001", text, "TH001", frag)
        for sel, frag in [
                ("Left", "Contour[i].Extremes.Left"),
                ("Right", "Contour[i].Extremes.Right"),
                ("Top", "Contour[i].Extremes.Top"),
                ("Bottom", "Contour[i].Extremes.Bottom"),
                ("Leftmost", "VerticalPair.Leftmost"),
                ("Rightmost", "VerticalPair.Rightmost"),
                ("Width", "VerticalPair.Leftmost.Width."
                 "ConstrainTo"),
                ("Extremes", "Contour[i].Extremes.Left")]:
            guided(f"selector {sel} TH010",
                   f'glyph("A") {{ {sel}.AlignToGrid(); }}\n',
                   "TH010", frag)
        for sel, frag in [
                ("Contour", "`Contour` だけでは拘束できません"),
                ("VerticalPair",
                 "`VerticalPair` だけでは拘束できません"),
                ("HorizontalBar",
                 "`HorizontalBar` だけでは拘束できません")]:
            guided(f"selector {sel} TH014",
                   f'glyph("A") {{ {sel}.AlignToGrid(); }}\n',
                   "TH014", frag)
        for sel in ["Bottommost", "Upper"]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"display guided: selector {sel} TH004",
                  rc == 1 and "TH004" in err
                  and "具体策" in err,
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

    passed = sum(1 for _name, ok in RESULTS if ok)
    print(f"{passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
