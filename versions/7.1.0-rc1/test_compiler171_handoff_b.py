#!/usr/bin/env python3
"""compiler171 system B: handoff processing (beta2 maintenance).

Judgment-pending items from compiler170 re-measured with
discriminating variants differing from compiler170 pins.
No body code changed by this system; diag_catalog.py gained
hint additions only for the display-friction families below
(all 221 cases bare (203) or misguided/incomplete (18)
before, guided after, with diagnostic code / position /
exit code diff 0 measured before/after; hello generated
bytes SHA-256 unchanged).

- ``//`` tails: | & ^ % / * < <= == != && || += -= *= /=
  %= &= |= ^= , : ? ; y++ y-- [1] "s" and/or/not/is/in
  tails stay at next line without hint, while =y --y y.y
  0b10 1e3 1.5 1.5.px 80.funits 7.frames null none
  relocate to ``//``.  kerning/metrics advance/compose
  x-offset/fn 1st argument/tokens const/if/while/for
  init/tape index/shift/constrain contexts hint; the
  when-band form does not.
- Empty CLI: --format/--profile/--mode/--selector-band/
  --stab-host-time '' and missing values are rc 2 (only
  path options cancel); selector-band none/None/NONE is
  rc 0 but -1/1.5/0x10/1e3 rc 2; --format=json rc 0,
  JSON/TEXT rc 2; --out '' abbreviation is rc 2 while
  --inp '' cancels rc 0; repeated --check/--quiet rc 0;
  whitespace/comment-only stdin is rc 0 with warning.
- Split compose: 4-component 1+1+1+1/2+2/1+3/3+1 splits
  are byte-identical to the single form.  Duplicate
  val/const/var names are TH011, duplicate fn TH018,
  duplicate metrics item TH050; duplicate AlignToGrid
  and same-value duplicate ConstrainTo compile;
  compose with AlignToGrid between is TH032.  Split
  compose stays the exception.
- TH068: W/Bot, W/Top/Bot, W/Cap/Bot exact; RW/Bl,
  Ht/Cap, W/Ar, Ht/Bot, W/Left, RW/Cap/Bl, Ht/Al/Cap,
  RW/RW/RW, Ht/Ht-diff/Ht name extra candidates.
- TH002: Rightmost+Baseline, Leftmost+CapHeight,
  Right+CapHeight, Left+Baseline, Top+Baseline,
  Bottom+CapHeight, HorizontalBar+CapHeight,
  Rightmost+Top, Leftmost+Bottom, HorizontalBar+Left
  map the same way (wrong-axis Shift is TH002, not
  TH014; the note names the axis reason).
- Height selectors: x_height/winAscent/ascender/
  descender/usWinAscent/sTypoAscender/sTypoDescender/
  winDescent guided TH010; meanline now (compiler174)
  gets the height-line guidance, while cap_height/
  base_line/sCapheight/cap_line/baselineHeight/
  capheightLine/ascender_line stay did-you-mean only;
  Cap_Height guided TH004; sxheight/
  typoAscenderHeight/hheaAscent/xheight_line/
  os2Ascender/hheaDescent were bare TH010 and
  BASE_LINE/CAP_LINE/Meanline/MEANLINE lacked height
  guidance TH004 (both hinted below, acceptance
  unchanged).
- Strings: ~!$%^&*(),;<>?[]{}|` names, variation
  selector, private use, tag, RTL, ZWSP and 63-byte
  ASCII compile; \\0 \\x \\u \\U escapes, raw
  newline/control/DEL/BOM guided TH001; 64-byte ASCII,
  emoji21, emoji10 and combining x20 guided TH043.
- Tokens px: px const in ShiftX / fn argument / fn
  return, const px/px and prep px<px compile; metrics
  advance/lsb, tape<funits> element, px*px, px+int,
  int+px, val -px, kerning/compose/constrain px and
  val px/2 guided TH104; px==funits TH023; val
  cast<funits>(Tokens.<px const>) was bare TH044
  (hinted below, acceptance unchanged).

Display families (hint additions only, 12 families /
221 cases, 203 bare + 18 misguided/incomplete before):
height *Line/*Ht/top/bottom names (TH010) and
BASE_LINE/CAP_LINE/Meanline/MEANLINE (TH004); *Type
type names (TH051); list/map/struct top-level blocks,
fpgm runner/executor and prep delegate/event keywords
(TH001); MatchTo/FollowTo and Squash/Enlarge methods
(TH014); glyph bidi/joining/caseMapping items (TH010);
metrics widthX/centreX/deltaX items (TH001); frames
argument/return/tape/assignment/arithmetic/cast type
mismatches (TH104/TH017); tokens val cast from a px
const (TH044).  Already-guided contrasts and
plain-variable guards pinned as measured, not counted.
Normal-input bytes pinned to known SHA-256.  Counts
are this suite only.  Not a GA/freeze/completion
declaration.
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
HEIGHT = ("名前のある水平線は Baseline と CapHeight だけです")
HEIGHT_NAMES = ['capTopLine',
 'topLine',
 'bottomLine',
 'upperLine',
 'lowerLine',
 'descLine',
 'capHtLine',
 'xHtLine',
 'meanHt',
 'ascHt',
 'descHt',
 'figureHt',
 'smallHt',
 'textHt',
 'bodyHt',
 'emHt',
 'enHt',
 'digitHt',
 'barHt',
 'vertexLine',
 'shoulderTop',
 'waistTop',
 'crossbarTop',
 'crossbarLine',
 'strikeLine',
 'underlineLine',
 'overlineLine',
 'hangingTop',
 'sittingTop',
 'opticalTop',
 'opticalBottom',
 'visualTop',
 'visualBottom',
 'centerTop',
 'centreTop',
 'centerBottom',
 'centreBottom',
 'midTop',
 'midBottom',
 'quarterLine',
 'thirdLine',
 'goldenLine',
 'capLineBottom',
 'xLineBottom',
 'meanLineBottom',
 'baseLineBottom',
 'sxheight',
 'typoAscenderHeight',
 'hheaAscent',
 'xheight_line',
 'os2Ascender',
 'hheaDescent']
HEIGHT004_NAMES = ['BASE_LINE', 'CAP_LINE', 'Meanline', 'MEANLINE']
TYPE_NAMES = ['barType',
 'pairType',
 'tokenType',
 'pixelType',
 'sizeType',
 'scaleType',
 'offsetType',
 'positionType',
 'coordinateType',
 'directionType',
 'modeType',
 'styleType',
 'weightType',
 'widthType',
 'heightType',
 'nameType',
 'charType',
 'indexType',
 'countType',
 'ratioType',
 'angleType',
 'shapeType']
BLOCK_NAMES = ['lists',
 'maps',
 'dicts',
 'arrays',
 'vectors',
 'tuples',
 'structs',
 'enums',
 'unions',
 'interfaces',
 'traits',
 'methods',
 'properties',
 'fields',
 'annotations',
 'decorators',
 'macros',
 'templates',
 'generics',
 'extensions',
 'plugins',
 'themes',
 'assets',
 'resources',
 'shapes']
FPGMKW_NAMES = ['runner',
 'executor',
 'dispatcher',
 'scheduler',
 'controller',
 'manager',
 'provider',
 'consumer',
 'producer',
 'transformer',
 'converter',
 'validator',
 'checker',
 'analyzer',
 'optimizer',
 'compiler',
 'interpreter',
 'evaluator',
 'calculator',
 'resolver',
 'loader',
 'parser',
 'lexer']
PREPKW_NAMES = ['delegate',
 'event',
 'signal',
 'slot',
 'property',
 'accessor',
 'getter',
 'setter',
 'init',
 'deinit',
 'constructor',
 'destructor']
METHFIX_NAMES = ['MatchTo',
 'FollowTo',
 'TrackTo',
 'SlideTo',
 'NudgeTo',
 'PushTo',
 'PullTo',
 'DragTo',
 'DropAt',
 'LieOn',
 'PerchOn',
 'BalanceOn',
 'CenterOn',
 'CentreOn']
METHDEF_NAMES = ['Squash',
 'Enlarge',
 'Reduce',
 'Magnify',
 'Stroke',
 'Fill',
 'Clip',
 'Mask']
GLYPHITEM_NAMES = ['bidi',
 'joining',
 'substitute',
 'mkmk',
 'cursive',
 'attachment',
 'componentClass',
 'compatibility',
 'canonical',
 'equivalence',
 'composition',
 'exclusion',
 'fullComposition',
 'caseMapping',
 'titleMapping',
 'upperMapping',
 'lowerMapping',
 'specialCasing',
 'numeric',
 'digit',
 'decimal',
 'fraction',
 'radix',
 'caseFolding',
 'kern']
METRICS_NAMES = ['widthX',
 'heightY',
 'centreX',
 'centreY',
 'deltaX',
 'deltaY']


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
        for tail in ["| y;", "& y;", "^ y;", "% y;",
                     "/ y;", "* y;", "< y;", "<= y;",
                     "== y;", "!= y;", "&& y;", "|| y;",
                     "+= y;", "-= y;", "*= y;", "/= y;",
                     "%= y;", "&= y;", "|= y;", "^= y;",
                     ", y;", ": y;", "? y;", ";", "y++;",
                     "y--;", "[1];", '"s";',
                     "y or true;", "y and true;",
                     "not y;", "y is y;", "y in y;"]:
            rc, stdout, err = check_src(
                "prep { var y: int = 2; "
                f"var x: int = 7 // {tail} }}\n" + H)
            check(f"// tail {tail} relocated (compiler178)",
                  rc == 1 and ":1:39: error: TH001" in err
                  and "床除算" in err,
                  err.strip()[:160])
        for tail in ["= y;", "--y;", "y.y;", "0b10;",
                     "1e3;", "1.5;", "1.5.px;",
                     "80.funits;", "7.frames;", "null;",
                     "none;"]:
            rc, stdout, err = check_src(
                "prep { var y: int = 2; "
                f"var x: int = 7 // {tail} }}\n" + H)
            check(f"// tail {tail} relocated with hint",
                  rc == 1 and ":1:39: error: TH001" in err
                  and "床除算" in err, err.strip()[:160])
        for name, text, pos in [
                ("kerning hinted",
                 "tokens { val w = 80.funits; }\n" + H + A
                 + 'kerning { pair("H","A") => '
                 "-40.funits // 2; }\n", ":4:39:"),
                ("metrics advance hinted",
                 H + 'metrics("H") { advance = '
                 "600.funits // 2; }\n", ":2:37:"),
                ("compose x hinted",
                 'glyph("H") { compose("A" '
                 "@(10.funits // 2, 0.funits)); }\n" + A,
                 ":1:38:"),
                ("fn 1st arg hinted",
                 "fpgm { fn f(a: int) -> int "
                 "{ return a; } }\n"
                 "prep { var x: int = f(7 // 2); }\n"
                 + H, ":2:25:"),
                ("tokens const hinted",
                 "tokens { const a = 80 // 2; }\n" + H,
                 ":1:23:"),
                ("if cond hinted",
                 "prep { var x: int = 7; "
                 "if (x // 2 > 1) { x = 1; } }\n" + H,
                 ":1:30:"),
                ("while cond hinted",
                 "prep { var x: int = 7; "
                 "while (x // 2 > 1) { x = 1; } }\n" + H,
                 ":1:33:"),
                ("for init hinted",
                 "prep { for (var i: int = 7 // 2; "
                 "i < 3; i += 1) { } }\n" + H, ":1:28:"),
                ("tape index hinted",
                 "prep { tape<int, 4> t; "
                 "t[7 // 2] = 1; }\n" + H, ":1:28:"),
                ("shift arg relocated+hinted (compiler178)",
                 'glyph("H") { Baseline.ShiftY'
                 "(1.px // 2); VerticalPair.Leftmost."
                 "AlignToGrid(); }\n", ":1:35:"),
                ("constrain arg hinted",
                 "tokens { val w = 80.funits; }\n"
                 'glyph("H") { VerticalPair.Leftmost.'
                 "Width.ConstrainTo(Tokens.w // 2); "
                 "Baseline.AlignToGrid(); }\n",
                 ":2:61:")]:
            rc, stdout, err = check_src(text)
            check(f"// {name}",
                  rc == 1 and pos + " error: TH001" in err
                  and "床除算" in err, err.strip()[:160])
        rc, stdout, err = check_src(
            'glyph("H") { VerticalPair.Leftmost.'
            "AlignToGrid(); Baseline.AlignToGrid(); "
            "when (ppem) { in 9 // 2..12 => "
            "Baseline.ShiftY(0.5.px); } }\n")
        check("// when band hinted (compiler176)",
              rc == 1 and ":1:92: error: TH001" in err
              and "when の帯は in 9..12" in err, err.strip()[:160])

        # --- judgment: empty / whitespace CLI values ---
        base = ["--no-config", "hello.tsharp", "--check"]
        for name, args, want_rc in [
                ("--format '' rc 2", base + ["--format", ""], 2),
                ("--profile '' rc 2",
                 base + ["--profile", ""], 2),
                ("--mode '' rc 2", base + ["--mode", ""], 2),
                ("--selector-band '' rc 2",
                 base + ["--selector-band", ""], 2),
                ("--stab-host-time '' rc 2",
                 base + ["--stab-host-time", ""], 2),
                ("--output missing rc 2",
                 ["--no-config", "hello.tsharp",
                  "--output"], 2),
                ("-o missing rc 2",
                 ["--no-config", "hello.tsharp", "-o"], 2),
                ("--config missing rc 2",
                 ["hello.tsharp", "--check",
                  "--config"], 2),
                ("--selector-band none rc 0",
                 base + ["--selector-band", "none"], 0),
                ("--selector-band None rc 0",
                 base + ["--selector-band", "None"], 0),
                ("--selector-band NONE rc 0",
                 base + ["--selector-band", "NONE"], 0),
                ("--selector-band -1 rc 2",
                 base + ["--selector-band", "-1"], 2),
                ("--selector-band 1.5 rc 2",
                 base + ["--selector-band", "1.5"], 2),
                ("--selector-band 0x10 rc 2",
                 base + ["--selector-band", "0x10"], 2),
                ("--selector-band 1e3 rc 2",
                 base + ["--selector-band", "1e3"], 2),
                ("--format=json rc 0",
                 base + ["--format=json"], 0),
                ("--format=JSON rc 2",
                 base + ["--format=JSON"], 2),
                ("--out '' abbrev rc 2",
                 base + ["--out", ""], 2),
                ("--inp '' abbrev rc 0",
                 base + ["--inp", ""], 0),
                ("-o x --output= rc 0",
                 base + ["-o", "x.ttf", "--output="], 0),
                ("--output= -o y rc 0",
                 base + ["--output=", "-o", "y.ttf"], 0),
                ("--check repeated rc 0",
                 base + ["--check"], 0),
                ("--quiet repeated rc 0",
                 base + ["--quiet", "--quiet"], 0),
                ("--format text rc 0",
                 base + ["--format", "text"], 0),
                ("--format TEXT rc 2",
                 base + ["--format", "TEXT"], 2)]:
            rc, stdout, err = run(args, cwd=d)
            check(f"empty CLI {name}", rc == want_rc,
                  (stdout + err).strip()[:160])
        for name, stdin in [("space", " "),
                            ("comment", "// hi\n"),
                            ("newlines", "\n\n")]:
            rc, stdout, err = run(
                ["--no-config", "-", "--check"], cwd=d,
                stdin=stdin)
            check(f"empty CLI stdin {name} rc 0 warning",
                  rc == 0 and "no glyph" in err,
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

        four = compose_hash(
            "four",
            'compose("A", "acute", "A", "acute");')
        check("compose four hash pinned",
              four.startswith("afb2de42975569cb"), four[:16])
        for label, body_text in [
                ("four1111",
                 'compose("A"); compose("acute"); '
                 'compose("A"); compose("acute");'),
                ("four22",
                 'compose("A", "acute"); '
                 'compose("A", "acute");'),
                ("four13",
                 'compose("A"); '
                 'compose("acute", "A", "acute");'),
                ("four31",
                 'compose("A", "acute", "A"); '
                 'compose("acute");')]:
            digest = compose_hash(label, body_text)
            check(f"compose {label} split: single bytes, split TH050 (compiler178)",
                  four != "" and digest == "",
                  f"{four[:16]} {digest[:16]}")
        for name, text, code, frag in [
                ("duplicate val name TH011",
                 "tokens { val a = 80.funits; "
                 "val a = 90.funits; }\n" + H,
                 "TH011", "既に宣言されています"),
                ("duplicate const name TH011",
                 "tokens { const a = 80; "
                 "const a = 90; }\n" + H,
                 "TH011", "シャドーイングは全面禁止"),
                ("duplicate fn TH018",
                 "fpgm { fn f() -> int { return 1; } "
                 "fn f() -> int { return 2; } }\n" + H,
                 "TH018", "オーバーロードはありません"),
                ("duplicate var TH011",
                 "prep { var x: int = 1; "
                 "var x: int = 2; }\n" + H,
                 "TH011", "既に宣言されています"),
                ("duplicate metrics item TH050",
                 H + 'metrics("H") { advance = '
                 "600.funits; advance = 610.funits; }\n",
                 "TH050", "項目の宣言が重複"),
                ("compose align between TH050 (compiler178)",
                 'glyph("H") { compose("A"); '
                 "Baseline.AlignToGrid(); "
                 'compose("A"); VerticalPair.Leftmost.'
                 "AlignToGrid(); }\n" + A,
                 "TH050", "同一グリフ内の compose 文は1つだけです")]:
            guided(name, text, code, frag)
        ok("duplicate align compiles",
           'glyph("H") { Baseline.AlignToGrid(); '
           "Baseline.AlignToGrid(); "
           "VerticalPair.Leftmost.AlignToGrid(); }\n")
        ok("duplicate constrain same compiles",
           "tokens { val w = 80.funits; }\n"
           'glyph("H") { VerticalPair.Leftmost.Width.'
           "ConstrainTo(Tokens.w); "
           "VerticalPair.Leftmost.Width."
           "ConstrainTo(Tokens.w); "
           "Baseline.AlignToGrid(); }\n")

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
        ar = "  VerticalPair.Rightmost.AlignToGrid();\n"
        bl = "  Baseline.AlignToGrid();\n"
        cap = "  CapHeight.AlignToGrid();\n"
        ht = ("  HorizontalBar.Middle.Height."
              "ConstrainTo(Tokens.w);\n")
        hv = ("  HorizontalBar.Middle.Height."
              "ConstrainTo(Tokens.v);\n")
        bot = "  Contour[0].Extremes.Bottom.AlignToGrid();\n"
        top = "  Contour[0].Extremes.Top.AlignToGrid();\n"
        left = "  Contour[0].Extremes.Left.AlignToGrid();\n"
        for name, lines, want in [
                ("W/Bot/W diff exact",
                 [w, bot, wv, bl], (1, "TH068", 5, [3])),
                ("W/Top/Bot/W diff exact",
                 [w, top, bot, wv, bl],
                 (1, "TH068", 6, [3])),
                ("W/Cap/Bot/W diff exact",
                 [w, cap, bot, wv, bl],
                 (1, "TH068", 6, [3])),
                ("RightW/Bl/RightW diff extra",
                 [rw, bl, rwv, al], (1, "TH068", 5, [3])),
                ("Height/Cap/Height diff extra",
                 [ht, cap, hv, al], (1, "TH068", 4, [3])),
                ("W/Ar/W diff extra",
                 [w, ar, wv, bl], (1, "TH068", 4, [3])),
                ("Height/Bot/Height diff extra",
                 [ht, bot, hv, al], (1, "TH068", 5, [3])),
                ("W/Left/W diff extra",
                 [w, left, wv, bl],
                 (1, "TH068", 5, [3])),
                ("RightW/Cap/Bl/RightW diff extra",
                 [rw, cap, bl, rwv, al],
                 (1, "TH068", 6, [3])),
                ("Height/Al/Cap/Height diff extra",
                 [ht, al, cap, hv],
                 (1, "TH068", 5, [3])),
                ("RightW x3 diff extra",
                 [rw, rw, rw, rwv, bl],
                 (1, "TH068", 6, [3])),
                ("Height/Height diff/Height extra",
                 [ht, hv, ht, al],
                 (1, "TH068", 4, [3]))]:
            got = th068(str(len(RESULTS)),
                        'glyph("A") {\n' + "".join(lines)
                        + "}\n")
            check(f"TH068: {name}", got == want,
                  f"got={got} want={want}")

        # --- judgment: TH002 axis map, new anchor pairs ---
        for anc, tgt, ok_axis in [
                ("VerticalPair.Rightmost", "Baseline",
                 "ShiftY"),
                ("VerticalPair.Leftmost", "CapHeight",
                 "ShiftY"),
                ("Contour[0].Extremes.Right", "CapHeight",
                 "ShiftY"),
                ("Contour[0].Extremes.Left", "Baseline",
                 "ShiftY"),
                ("Contour[0].Extremes.Top", "Baseline",
                 "ShiftX"),
                ("Contour[0].Extremes.Bottom", "CapHeight",
                 "ShiftX"),
                ("HorizontalBar.Middle", "CapHeight",
                 "ShiftX"),
                ("VerticalPair.Rightmost",
                 "Contour[0].Extremes.Top", "ShiftY"),
                ("VerticalPair.Leftmost",
                 "Contour[0].Extremes.Bottom", "ShiftY"),
                ("HorizontalBar.Middle",
                 "Contour[0].Extremes.Left", "ShiftX")]:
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

        # --- judgment: height selector names, new forms ---
        for sel in ["x_height", "winAscent", "ascender",
                    "descender", "usWinAscent",
                    "sTypoAscender", "sTypoDescender",
                    "winDescent"]:
            guided(f"height {sel} guided TH010",
                   f'glyph("A") {{ {sel}.AlignToGrid(); }}\n',
                   "TH010", HEIGHT)
        guided("height Cap_Height guided TH004",
               'glyph("A") { Cap_Height.AlignToGrid(); }\n',
               "TH004", HEIGHT)
        # compiler174: meanline now gets the height-line
        # guidance (was: did-you-mean only).
        guided("height meanline guidance present",
               'glyph("A") { meanline.AlignToGrid(); }\n',
               "TH010",
               "`meanline` セレクタはありません。"
               "名前のある水平線は Baseline と "
               "CapHeight だけです。その高さは "
               "Contour[i].Extremes.Top")
        for sel in ["cap_height", "base_line",
                    "sCapheight", "cap_line",
                    "baselineHeight",
                    "ascender_line"]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"height {sel} did-you-mean only",
                  rc == 1 and "TH010" in err
                  and "もしかして" in err
                  and "名前のある水平線は" not in err,
                  err.strip()[:160])

        # compiler175: capheightLine now gets the
        # height-line guidance (was: did-you-mean only).
        guided("height capheightLine guidance present",
               'glyph("A") { capheightLine.AlignToGrid(); }\n',
               "TH010", HEIGHT)

        # --- judgment: glyph-name strings, new forms ---
        def glyph_def(name_src):
            return (f'glyph({name_src}) '
                    '{ VerticalPair.Leftmost.AlignToGrid(); '
                    'Baseline.AlignToGrid(); }\n')

        for name, text in [
                ("tilde compiles", glyph_def('"a~b"')),
                ("bang compiles", glyph_def('"a!b"')),
                ("dollar compiles", glyph_def('"a$b"')),
                ("percent compiles", glyph_def('"a%b"')),
                ("caret compiles", glyph_def('"a^b"')),
                ("amp compiles", glyph_def('"a&b"')),
                ("star compiles", glyph_def('"a*b"')),
                ("paren compiles", glyph_def('"a(b)"')),
                ("comma compiles", glyph_def('"a,b"')),
                ("semi compiles", glyph_def('"a;b"')),
                ("angle compiles", glyph_def('"a<b>"')),
                ("quest compiles", glyph_def('"a?b"')),
                ("bracket compiles", glyph_def('"a[b]"')),
                ("brace compiles", glyph_def('"a{b}"')),
                ("pipe compiles", glyph_def('"a|b"')),
                ("backtick compiles", glyph_def('"a`b"')),
                ("VS compiles", glyph_def('"a️b"')),
                ("PUA compiles", glyph_def('""')),
                ("tag compiles", glyph_def('"a󠁢b"')),
                ("RTL compiles", glyph_def('"אב"')),
                ("ZWSP compiles", glyph_def('"a​b"')),
                ("ascii63 compiles",
                 glyph_def('"' + "a" * 63 + '"'))]:
            ok(f"strings {name}", text)
        for esc in [r"\0", r"\x41", r"\u0041",
                    r"\U00000041"]:
            guided(f"strings {esc} escape guided TH001",
                   glyph_def(f'"a{esc}b"'), "TH001",
                   "エスケープは")
        for name, text, frag in [
                ("raw newline", glyph_def('"a\nb"'),
                 "改行・制御文字は使えません"),
                ("control", glyph_def('"a\x01b"'),
                 "改行・制御文字は使えません"),
                ("DEL", glyph_def('"a\x7fb"'),
                 "改行・制御文字は使えません"),
                ("BOM", glyph_def('"﻿a"'),
                 "BOM（U+FEFF）は使えません")]:
            guided(f"strings {name} guided TH001", text,
                   "TH001", frag)
        for name, text in [
                ("ascii64", glyph_def('"' + "a" * 64 + '"')),
                ("emoji21", glyph_def('"' + "😀" * 21 + '"')),
                ("emoji10", glyph_def('"' + "😀" * 10 + '"')),
                ("combining20",
                 glyph_def('"' + "é" * 20 + '"'))]:
            guided(f"strings {name} guided TH043", text,
                   "TH043", "グリフ名が長すぎます")

        # --- judgment: tokens px forms, new ---
        for name, text, want_rc, frag in [
                ("shiftX px const compiles",
                 "tokens { const a = 8.px; }\n"
                 'glyph("H") { VerticalPair.Leftmost.'
                 "Inner.ShiftX(Tokens.a); "
                 "Baseline.AlignToGrid(); }\n",
                 0, "ok:"),
                ("fn arg px const compiles",
                 "tokens { const a = 8.px; }\n"
                 "fpgm { fn f(x: px) -> px "
                 "{ return x; } }\n"
                 "prep { var y: px = f(Tokens.a); }\n"
                 + H, 0, "ok:"),
                ("fn ret px const compiles",
                 "tokens { const a = 8.px; }\n"
                 "fpgm { fn f() -> px "
                 "{ return Tokens.a; } }\n" + H,
                 0, "ok:"),
                ("const px/px compiles",
                 "tokens { const a = 8.px / 2.px; }\n"
                 + H, 0, "ok:"),
                ("prep px<px compiles",
                 "prep { var x: bool = 8.px < 2.px; }\n"
                 + H, 0, "ok:"),
                ("metrics advance px const TH104",
                 "tokens { const a = 8.px; }\n" + H
                 + 'metrics("H") { advance = '
                 "Tokens.a; }\n", 1, "TH104"),
                ("metrics lsb px lit TH104",
                 H + 'metrics("H") { lsb = 8.px; }\n',
                 1, "TH104"),
                ("tape funits px TH104",
                 "prep { tape<funits, 4> t; "
                 "t[0] = 8.px; }\n" + H, 1, "TH104"),
                ("const px*px TH104",
                 "tokens { const a = 8.px * 2.px; }\n"
                 + H, 1, "TH104"),
                ("const px+int TH104",
                 "tokens { const a = 8.px + 2; }\n" + H,
                 1, "TH104"),
                ("const int+px TH104",
                 "tokens { const a = 2 + 8.px; }\n" + H,
                 1, "TH104"),
                ("val -px TH104",
                 "tokens { val a = -8.px; }\n" + H,
                 1, "TH104"),
                ("const px==funits TH023",
                 "tokens { const a = "
                 "8.px == 2.funits; }\n" + H,
                 1, "TH023"),
                ("kerning px lit TH104",
                 H + A + 'kerning { pair("H","A") '
                 "=> 8.px; }\n", 1, "TH104"),
                ("compose y px lit TH104",
                 'glyph("H") { compose("A" '
                 "@(0.funits, 8.px)); }\n" + A,
                 1, "TH104"),
                ("constrain px lit TH104",
                 'glyph("H") { VerticalPair.Leftmost.'
                 "Width.ConstrainTo(8.px); "
                 "Baseline.AlignToGrid(); }\n",
                 1, "TH104"),
                ("val px/2 TH104",
                 "tokens { val a = 8.px / 2; }\n" + H,
                 1, "TH104"),
                ("const cast funits px TH044",
                 "tokens { const a = "
                 "cast<funits>(8.px); }\n" + H,
                 1, "TH044"),
                ("when px const TH001",
                 "tokens { const a = 8.px; }\n"
                 'glyph("H") { VerticalPair.Leftmost.'
                 "AlignToGrid(); Baseline.AlignToGrid(); "
                 "when (ppem > 9) { Baseline.ShiftY"
                 "(Tokens.a); } }\n", 1, "TH001")]:
            rc, stdout, err = check_src(text)
            check(f"px {name}",
                  rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:160])

        # --- display friction families (hint additions) ---

        # Family 1: height line/Ht names, TH010.
        for sel in HEIGHT_NAMES:
            guided(f"height {sel} guided TH010",
                   f'glyph("A") {{ {sel}.AlignToGrid(); }}\n',
                   "TH010", HEIGHT)
        # Family 2: height CAPS/Meanline names, TH004.
        for sel in HEIGHT004_NAMES:
            guided(f"height {sel} guided TH004",
                   f'glyph("A") {{ {sel}.AlignToGrid(); }}\n',
                   "TH004", HEIGHT)
        # Family 3: *Type types, guided TH051.
        for name in TYPE_NAMES:
            guided(f"type {name} guided TH051",
                   f"prep {{ var x: {name} = 1; }}\n" + H,
                   "TH051", f"`{name}` 型はありません。値は int")
        # Family 4: list/map/struct blocks, TH001.
        for blk in BLOCK_NAMES:
            guided(f"block {blk} guided TH001",
                   f"{blk} {{ }}\n" + H, "TH001",
                   f"`{blk}` ブロックはありません")
        # Family 5: fpgm runner/executor keywords, TH001.
        for kw in FPGMKW_NAMES:
            guided(f"fpgm keyword {kw} guided TH001",
                   f"fpgm {{ {kw} f() -> int "
                   "{ return 1; } }\n" + H, "TH001",
                   f"`{kw}` はありません")
        # Family 6: prep delegate/event keywords, TH001.
        for kw in PREPKW_NAMES:
            guided(f"prep keyword {kw} guided TH001",
                   f"prep {{ {kw} x: int = 1; }}\n" + H,
                   "TH001", f"`{kw}` はありません")
        # Family 7: MatchTo/FollowTo methods, TH014.
        for name in METHFIX_NAMES:
            guided(f"method {name} guided TH014",
                   f'glyph("H") {{ Baseline.{name}(); '
                   "VerticalPair.Leftmost.AlignToGrid(); }\n",
                   "TH014",
                   f"`{name}()` メソッドはありません")
        # Family 8: Squash/Enlarge methods, TH014.
        for name in METHDEF_NAMES:
            guided(f"method {name} guided TH014",
                   f'glyph("H") {{ Baseline.{name}(); '
                   "VerticalPair.Leftmost.AlignToGrid(); }\n",
                   "TH014",
                   f"`{name}()` メソッドはありません")
        glyph_tail = ('glyph("H") { Baseline.AlignToGrid(); '
                      "VerticalPair.Leftmost.AlignToGrid(); ")
        # Family 9: glyph bidi/joining items, TH010.
        for name in GLYPHITEM_NAMES:
            guided(f"glyph {name} guided TH010",
                   glyph_tail + f"{name} = 1; }}\n",
                   "TH010", "Unicode特性・レイアウト・数値の")
        # Family 10: metrics widthX/centreX items, TH001.
        for name in METRICS_NAMES:
            guided(f"metrics {name} guided TH001",
                   H + 'metrics("H") { advance = '
                   "600.funits; "
                   f"{name} = 40.funits; }}\n", "TH001",
                   "項目は advance / lsb / rsb だけです")
        # Family 11: frames type mismatches, TH104/TH017.
        for name, text, code in [
                ("fn arg frames int",
                 "fpgm { fn f(a: frames) -> int "
                 "{ return 1; } }\n"
                 "prep { var x: int = f(7); }\n" + H,
                 "TH104"),
                ("fn arg frames funits",
                 "fpgm { fn f(a: frames) -> int "
                 "{ return 1; } }\n"
                 "prep { var x: int = f(80.funits); }\n"
                 + H, "TH104"),
                ("fn arg frames bool",
                 "fpgm { fn f(a: frames) -> int "
                 "{ return 1; } }\n"
                 "prep { var x: int = f(true); }\n" + H,
                 "TH104"),
                ("fn arg frames px",
                 "fpgm { fn f(a: frames) -> int "
                 "{ return 1; } }\n"
                 "prep { var x: int = f(8.px); }\n" + H,
                 "TH104"),
                ("fn arg int frames",
                 "fpgm { fn f(a: int) -> int "
                 "{ return a; } }\n"
                 "prep { var x: int = f(7.frames); }\n"
                 + H, "TH104"),
                ("fn arg px frames",
                 "fpgm { fn f(a: px) -> int "
                 "{ return 1; } }\n"
                 "prep { var x: int = f(7.frames); }\n"
                 + H, "TH104"),
                ("fn arg funits frames",
                 "fpgm { fn f(a: funits) -> int "
                 "{ return 1; } }\n"
                 "prep { var x: int = f(7.frames); }\n"
                 + H, "TH104"),
                ("fn arg bool frames",
                 "fpgm { fn f(a: bool) -> int "
                 "{ return 1; } }\n"
                 "prep { var x: int = f(7.frames); }\n"
                 + H, "TH104"),
                ("fn ret int frames",
                 "fpgm { fn f() -> int "
                 "{ return 7.frames; } }\n" + H, "TH017"),
                ("fn ret px frames",
                 "fpgm { fn f() -> px "
                 "{ return 7.frames; } }\n" + H, "TH017"),
                ("fn ret funits frames",
                 "fpgm { fn f() -> funits "
                 "{ return 7.frames; } }\n" + H, "TH017"),
                ("fn ret bool frames",
                 "fpgm { fn f() -> bool "
                 "{ return 7.frames; } }\n" + H, "TH017"),
                ("fn ret frames px",
                 "fpgm { fn f() -> frames "
                 "{ return 8.px; } }\n" + H, "TH017"),
                ("fn ret frames int",
                 "fpgm { fn f() -> frames "
                 "{ return 7; } }\n" + H, "TH017"),
                ("fn ret frames funits",
                 "fpgm { fn f() -> frames "
                 "{ return 80.funits; } }\n" + H, "TH017"),
                ("fn ret frames bool",
                 "fpgm { fn f() -> frames "
                 "{ return true; } }\n" + H, "TH017"),
                ("tape frames int",
                 "prep { tape<frames, 4> t; "
                 "t[0] = 7; }\n" + H, "TH104"),
                ("tape frames px",
                 "prep { tape<frames, 4> t; "
                 "t[0] = 8.px; }\n" + H, "TH104"),
                ("tape int frames",
                 "prep { tape<int, 4> t; "
                 "t[0] = 7.frames; }\n" + H, "TH104"),
                ("frames assign int",
                 "prep { var x: frames = 7.frames; "
                 "x = 7; }\n" + H, "TH104"),
                ("frames assign px",
                 "prep { var x: frames = 7.frames; "
                 "x = 8.px; }\n" + H, "TH104"),
                ("int assign frames",
                 "prep { var x: int = 1; "
                 "x = 7.frames; }\n" + H, "TH104"),
                ("px assign frames",
                 "prep { var x: px = 8.px; "
                 "x = 7.frames; }\n" + H, "TH104"),
                ("frames compound px",
                 "prep { var x: frames = 7.frames; "
                 "x += 8.px; }\n" + H, "TH104"),
                ("frames plus int",
                 "prep { var x: frames = "
                 "7.frames + 1; }\n" + H, "TH104"),
                ("frames plus px",
                 "prep { var x: frames = "
                 "7.frames + 8.px; }\n" + H, "TH104"),
                ("px plus frames",
                 "prep { var x: px = "
                 "8.px + 7.frames; }\n" + H, "TH104"),
                ("cast px frames",
                 "prep { var x: px = "
                 "cast<px>(7.frames); }\n" + H, "TH104"),
                ("cast frames px",
                 "prep { var x: frames = "
                 "cast<frames>(8.px); }\n" + H, "TH104")]:
            guided(f"frames {name} {code}", text, code,
                   "frames")
        # Family 12: tokens val cast from px const, TH044.
        guided("cast val funits px const guided TH044",
               "tokens { const a = 8.px; "
               "val b = cast<funits>(Tokens.a); }\n" + H,
               "TH044", "px の const からの cast は")
        # Already-guided contrasts, pinned as measured.
        guided("display guided: px to int assign",
               "prep { var x: int = 1; x = 8.px; }\n" + H,
               "TH104", "px リテラルが混ざっています")
        guided("display guided: val cast funits px",
               "tokens { val a = cast<funits>(8.px); }\n"
               + H, "TH044", "px からの cast は置けない")
        guided("display guided: return true int fn",
               "fpgm { fn f() -> int "
               "{ return true; } }\n" + H,
               "TH017", "戻り値の型が宣言と合いません")
        guided("display guided: frames==px",
               "prep { var x: bool = "
               "7.frames == 8.px; }\n" + H,
               "TH023", "frames は frames 同士")
        guided("display guided: decl frames px",
               "prep { var x: frames = 8.px; }\n" + H,
               "TH104", "宣言の型が合いません。frames は")
        guided("display guided: decl int frames",
               "prep { var x: int = 7.frames; }\n" + H,
               "TH104", "宣言の型が合いません。frames は")
        # Misfire guards: plain variables / valid forms.
        for name in ["delegate", "event", "signal",
                     "property", "init", "constructor",
                     "lists", "maps", "shapes", "runner",
                     "parser", "capTopLine", "topLine",
                     "sxheight", "kern", "caseFolding",
                     "bidi"]:
            ok(f"guard var {name} compiles",
               f"prep {{ var {name}: int = 1; }}\n" + H)
        ok("guard frames comparison compiles",
           "prep { var x: bool = "
           "7.frames == 7.frames; }\n" + H)
        ok("guard cast int frames compiles",
           "prep { var x: int = "
           "cast<int>(7.frames); }\n" + H)
        ok("guard cast frames int compiles",
           "prep { var x: frames = "
           "cast<frames>(7); }\n" + H)
        ok("guard fn arg frames compiles",
           "fpgm { fn f(a: frames) -> frames "
           "{ return a; } }\n"
           "prep { var x: frames = f(7.frames); }\n" + H)
        ok("guard return frames compiles",
           "fpgm { fn f() -> frames "
           "{ return 7.frames; } }\n" + H)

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
