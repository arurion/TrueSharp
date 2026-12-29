#!/usr/bin/env python3
"""compiler172 system B: handoff processing (beta2 maintenance).

Judgment-pending items from compiler171 re-measured with
discriminating variants differing from compiler171 pins.
No body code changed by this system; diag_catalog.py gained
hint additions only for the display-friction families below
(all 176 cases bare (156) or misguided/incomplete (20)
before, guided after, with diagnostic code / position /
exit code diff 0 measured before/after; hello generated
bytes SHA-256 unchanged).

- ``//`` tails: ** << >> === !== => -> .. ... :: ?. ??
  ++y +y {y;} y?y:y; 'a'; tails stay at next line without
  hint, while !y ~y -y (y) y[0] f(y) true false 0x10
  0o10 1_000 relocate to ``//``.  return/fn 2nd argument/
  tokens val/compose y-offset/metrics lsb/tape length/
  for condition/for step/if/when condition contexts hint.
- Empty CLI: --format=/--profile=/--mode=/
  --selector-band=/--stab-host-time= are rc 2 while
  --output=/--input=/--config=/--outline-json= cancel
  rc 0; padded --format values rc 2 but padded/+1/01/0/
  huge --selector-band values rc 0; --outp ''/--inpu ''
  abbreviations cancel rc 0, --forma '' rc 2;
  --check=/--quiet=/--no-config= rc 2; repeated options
  rc 0 (last wins); empty/whitespace/block-comment/line-
  comment stdin rc 0 with warning, unterminated block
  comment rc 1 TH034.
- Split compose: 5-component 1+1+1+1+1/2+3/3+2/1+4
  splits and offset-carrying 1+1 splits (both orders)
  are byte-identical to the single form.  Duplicate
  tokens/prep/fpgm/glyph/metrics blocks and kerning
  pairs are TH050; duplicate same/different ShiftY
  compiles; different-value duplicate ConstrainTo is
  TH068.  Split compose stays the exception.
- TH068: W/Cap, W/Bl exact; W/Right, RW/Cap, RW/Bot,
  Ht/Bl, Ht/Top, three-value W, W/W, Ht/Ht/Ht/Ht,
  RW/RW name extra candidates.
- TH002: Inner/Outer/Extremes.Left anchors with
  Extremes.Left/Right targets map ShiftY-ok/ShiftX-
  TH002, HorizontalBar.Middle maps the reverse (wrong-
  axis Shift is TH002, not TH014).
- Height selectors: xHeight2/baseline2/capheight2/
  sCapHeight2/capHeightLine2/baseLine2/ascLine2
  did-you-mean only; ascender2/descender2 now
  (compiler174) get the height-line guidance, while
  capHt2/typoAscender2/winAscent2/hheaAscent2/
  os2Ascent/meanLine2/descLine2 stay bare TH010;
  CAPHT2/XHT2/BASEHT2/
  CapHt2/XHt2/AscHt2/DescHt2/BaseHt2/MeanHt2 generic
  TH004 without height guidance (acceptance unchanged;
  the un-suffixed Ht forms are hinted below).
- Strings: space/tab/quote/backslash/slash/colon/at/
  hash/plus/equals/underscore/digit-start/dot-start/
  single-char/ZWJ/ZWNJ/NBSP/ideographic-space names and
  the \\n \\t \\" \\\\ escapes compile; empty name,
  e-acute x31 and CJK x21 guided TH043; \\r \\' \\a \\e
  \\s escapes guided TH001.
- Tokens px: const px-px, px*int, int*px, px%px,
  px==px, tape<px> element, ShiftY px const, fn return
  px literal and prep cast<funits>(px const) compile;
  px<funits TH023; val px+px/px-px, metrics advance/
  lsb px const, kerning/compose px const and metrics
  rsb px literal guided TH104; constrain px const
  TH036.  (metrics rsb px const was bare TH104 and is
  hinted below, acceptance unchanged.)

Display families (hint additions only, 11 families /
176 cases, 156 bare + 20 misguided/incomplete before):
height ascTop/ascLine names (TH010) and BASEHT/CapHt
names (TH004); duration/index and capitalised type
names (TH051); StayOn/PerchAt and Bevel/Chamfer
methods (TH014); objects/singletons top-level blocks,
fpgm singleton/service and prep lazy/owned keywords
(TH001); glyph orientation/shaping and plural
ligatures/marks items (TH010); metrics xOrigin/vorg
items (TH001); metrics rsb px const and frames const
in metrics/kerning/compose (TH104).  Plain-variable
guards and valid const forms pinned as measured, not
counted.  Normal-input bytes pinned to known SHA-256.
Counts are this suite only.  Not a GA/freeze/completion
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
HEIGHT010_NAMES = ['ascTop', 'descBottom', 'typoLine',
 'winLine', 'hheaLine', 'os2Line', 'sCapLine',
 'desc_height', 'capht', 'xht', 'meanht', 'ascht',
 'descht', 'digitLine', 'smallLine', 'textLine',
 'ascLine', 'capheight_line',
 'baseline_line', 'asc_height']
HEIGHT004_NAMES = ['BASEHT', 'CAPHT', 'XHT', 'CapHt',
 'XHt', 'AscHt', 'DescHt', 'BaseHt', 'MeanHt']
TYPE_NAMES = ['duration', 'index', 'Int32', 'Float64',
 'String', 'Boolean', 'Integer', 'Number', 'Real',
 'Decimal', 'Char', 'Byte', 'Short', 'Long', 'UInt',
 'Float', 'Double', 'Int64', 'Int16', 'Float32']
METHFIX_NAMES = ['StayOn', 'PerchAt', 'NestOn',
 'RoostOn', 'SquatOn', 'KneelOn', 'LingerOn',
 'DwellOn', 'AbideOn', 'ResideOn', 'SettleOn',
 'AnchorOn', 'MoorAt', 'BerthAt', 'LodgeAt', 'CampAt',
 'SitOn', 'CrouchOn']
METHDEF_NAMES = ['Bevel', 'Chamfer', 'Fillet', 'Emboss',
 'Deboss', 'Engrave', 'Etch', 'Carve', 'Sculpt',
 'Mold', 'Cast', 'Stamp', 'Press', 'Drill', 'Bore',
 'Lathe', 'Punch', 'Mill']
BLOCK_NAMES = ['objects', 'singletons', 'repositories',
 'providers', 'factories', 'builders', 'observers',
 'visitors', 'adapters', 'wrappers', 'proxies',
 'middlewares', 'routers', 'dispatchers', 'schedulers',
 'executors', 'runners', 'workers', 'tasks', 'jobs',
 'queues', 'heaps', 'trees', 'graphs']
FPGMKW_NAMES = ['singleton', 'service', 'repository',
 'adapter', 'wrapper', 'proxy', 'router']
PREPKW_NAMES = ['lazy', 'owned', 'borrowed', 'unowned',
 'open', 'closed']
GLYPHITEM_NAMES = ['orientation', 'flipped',
 'justification', 'hyphenation', 'grapheme', 'cluster',
 'shaping', 'harfbuzz', 'opentype', 'truetype',
 'hinting', 'bytecode', 'instruction', 'delta',
 'vertical', 'horizontal', 'upem', 'ligatures',
 'marks', 'carets', 'scripts', 'languages',
 'directions', 'orientations', 'rotations', 'scales',
 'translations', 'transforms', 'colors', 'stems',
 'bars', 'serifs', 'terminals', 'apertures',
 'counters', 'bowls', 'arches', 'shoulders']
METRICS_NAMES = ['xOrigin', 'yOrigin', 'verticalOrigin',
 'vadvance', 'vorg', 'advanceZ', 'centreZ', 'centerZ',
 'deltaZ', 'offsetZ']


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
        for tail in ["** y;", "<< y;", ">> y;", "=== y;",
                     "!== y;", "=> y;", "-> y;", ".. y;",
                     "... y;", ":: y;", "?. y;", "?? y;",
                     "++y;", "+y;", "{ y; }", "y?y:y;",
                     "'a';"]:
            rc, stdout, err = check_src(
                "prep { var y: int = 2; "
                f"var x: int = 7 // {tail} }}\n" + H)
            check(f"// tail {tail} relocated (compiler178)",
                  rc == 1 and ":1:39: error: TH001" in err
                  and "床除算" in err,
                  err.strip()[:160])
        for tail in ["!y;", "~y;", "-y;", "(y);", "y[0];",
                     "f(y);", "true;", "false;", "0x10;",
                     "0o10;", "1_000;"]:
            rc, stdout, err = check_src(
                "prep { var y: int = 2; "
                f"var x: int = 7 // {tail} }}\n" + H)
            check(f"// tail {tail} relocated with hint",
                  rc == 1 and ":1:39: error: TH001" in err
                  and "床除算" in err, err.strip()[:160])
        for name, text, pos in [
                ("return hinted",
                 "fpgm { fn f() -> int "
                 "{ return 7 // 2; } }\n" + H, ":1:33:"),
                ("fn 2nd arg hinted",
                 "fpgm { fn f(a: int, b: int) -> int "
                 "{ return a; } }\n"
                 "prep { var x: int = f(1, 7 // 2); }\n"
                 + H, ":2:28:"),
                ("tokens val hinted",
                 "tokens { val w = 80.funits // 2; }\n"
                 + H, ":1:28:"),
                ("compose y hinted",
                 'glyph("H") { compose("A" '
                 "@(0.funits, 10.funits // 2)); }\n" + A,
                 ":1:48:"),
                ("metrics lsb hinted",
                 H + 'metrics("H") { lsb = '
                 "40.funits // 2; }\n", ":2:32:"),
                ("tape length hinted",
                 "prep { tape<int, 7 // 2> t; }\n" + H,
                 ":1:20:"),
                ("for cond hinted",
                 "prep { for (var i: int = 0; "
                 "i // 2 < 3; i += 1) { } }\n" + H,
                 ":1:31:"),
                ("for step hinted",
                 "prep { for (var i: int = 0; i < 3; "
                 "i += 7 // 2) { } }\n" + H, ":1:43:"),
                ("if body hinted",
                 "prep { var x: int = 7; "
                 "if (x > 1) { x = 7 // 2; } }\n" + H,
                 ":1:43:"),
                ("when cond relocated+hinted (compiler178)",
                 'glyph("H") { VerticalPair.Leftmost.'
                 "AlignToGrid(); Baseline.AlignToGrid(); "
                 "when (ppem // 2 > 9) { "
                 "Baseline.ShiftY(0.5.px); } }\n",
                 ":1:86:")]:
            rc, stdout, err = check_src(text)
            check(f"// {name}",
                  rc == 1 and pos + " error: TH001" in err
                  and "床除算" in err, err.strip()[:160])

        # --- judgment: empty / whitespace CLI values ---
        base = ["--no-config", "hello.tsharp", "--check"]
        for name, args, want_rc in [
                ("--format= rc 2", base + ["--format="], 2),
                ("--profile= rc 2", base + ["--profile="], 2),
                ("--mode= rc 2", base + ["--mode="], 2),
                ("--selector-band= rc 2",
                 base + ["--selector-band="], 2),
                ("--stab-host-time= rc 2",
                 base + ["--stab-host-time="], 2),
                ("--output= rc 0", base + ["--output="], 0),
                ("--input= rc 0", base + ["--input="], 0),
                ("--config= rc 0", base + ["--config="], 0),
                ("--outline-json= rc 0",
                 base + ["--outline-json="], 0),
                ("--format ' json' rc 2",
                 base + ["--format", " json"], 2),
                ("--format 'json ' rc 2",
                 base + ["--format", "json "], 2),
                ("--selector-band ' 1' rc 0",
                 base + ["--selector-band", " 1"], 0),
                ("--selector-band '1 ' rc 0",
                 base + ["--selector-band", "1 "], 0),
                ("--selector-band +1 rc 0",
                 base + ["--selector-band", "+1"], 0),
                ("--selector-band 01 rc 0",
                 base + ["--selector-band", "01"], 0),
                ("--selector-band 0 rc 0",
                 base + ["--selector-band", "0"], 0),
                ("--selector-band huge rc 0",
                 base + ["--selector-band",
                         "999999999999999999999"], 0),
                ("--stab-host-time 0 rc 2",
                 base + ["--stab-host-time", "0"], 2),
                ("--unknown= rc 2", base + ["--unknown="], 2),
                ("-o '' rc 0", base + ["-o", ""], 0),
                ("--outp '' abbrev rc 0",
                 base + ["--outp", ""], 0),
                ("--inpu '' abbrev rc 0",
                 base + ["--inpu", ""], 0),
                ("--forma '' abbrev rc 2",
                 base + ["--forma", ""], 2),
                ("--check= rc 2", base + ["--check="], 2),
                ("--quiet= rc 2", base + ["--quiet="], 2),
                ("--no-config= rc 2",
                 base + ["--no-config="], 2),
                ("--format json then text rc 0",
                 base + ["--format", "json",
                         "--format", "text"], 0),
                ("--format text then json rc 0",
                 base + ["--format", "text",
                         "--format", "json"], 0),
                ("--selector-band 1 then none rc 0",
                 base + ["--selector-band", "1",
                         "--selector-band", "none"], 0),
                ("--output twice rc 0",
                 base + ["--output", "a.ttf",
                         "--output", "b.ttf"], 0)]:
            rc, stdout, err = run(args, cwd=d)
            check(f"empty CLI {name}", rc == want_rc,
                  (stdout + err).strip()[:160])
        for name, stdin, want_rc, frag in [
                ("empty", "", 0, "no glyph"),
                ("tab-space", " \t ", 0, "no glyph"),
                ("block comment", "/* hi */", 0, "no glyph"),
                ("line comment", "//hi", 0, "no glyph"),
                ("unterminated comment", "/* hi", 1,
                 "TH034")]:
            rc, stdout, err = run(
                ["--no-config", "-", "--check"], cwd=d,
                stdin=stdin)
            check(f"empty CLI stdin {name}",
                  rc == want_rc and frag in (stdout + err),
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

        five = compose_hash(
            "five",
            'compose("A", "acute", "A", "acute", "A");')
        check("compose five hash pinned",
              five.startswith("d0430db2d6c93481"), five[:16])
        for label, body_text in [
                ("five11111",
                 'compose("A"); compose("acute"); '
                 'compose("A"); compose("acute"); '
                 'compose("A");'),
                ("five23",
                 'compose("A", "acute"); '
                 'compose("A", "acute", "A");'),
                ("five32",
                 'compose("A", "acute", "A"); '
                 'compose("acute", "A");'),
                ("five14",
                 'compose("A"); '
                 'compose("acute", "A", "acute", "A");')]:
            digest = compose_hash(label, body_text)
            check(f"compose {label} split: single bytes, split TH050 (compiler178)",
                  five != "" and digest == "",
                  f"{five[:16]} {digest[:16]}")
        offset = compose_hash(
            "offset",
            'compose("A" @(10.funits, 20.funits), '
            '"acute" @(30.funits, 40.funits));')
        check("compose offset hash pinned",
              offset.startswith("63c253de9ac4ae10"),
              offset[:16])
        digest = compose_hash(
            "offset-split",
            'compose("A" @(10.funits, 20.funits)); '
            'compose("acute" @(30.funits, 40.funits));')
        check("compose offset split: single bytes, split TH050 (compiler178)",
              offset != "" and digest == "",
              f"{offset[:16]} {digest[:16]}")
        offset_rev = compose_hash(
            "offset-rev",
            'compose("acute" @(30.funits, 40.funits), '
            '"A" @(10.funits, 20.funits));')
        digest = compose_hash(
            "offset-split-rev",
            'compose("acute" @(30.funits, 40.funits)); '
            'compose("A" @(10.funits, 20.funits));')
        check("compose offset split rev: single bytes, split TH050 (compiler178)",
              offset_rev != "" and digest == ""
              and offset_rev != offset,
              f"{offset_rev[:16]} {digest[:16]}")
        for name, text, code, frag in [
                ("duplicate tokens block TH050",
                 "tokens { val a = 80.funits; }\n"
                 "tokens { val b = 90.funits; }\n" + H,
                 "TH050", "ブロックの宣言が重複"),
                ("duplicate prep block TH050",
                 "prep { var x: int = 1; }\n"
                 "prep { var y: int = 2; }\n" + H,
                 "TH050", "ブロックの宣言が重複"),
                ("duplicate fpgm block TH050",
                 "fpgm { fn f() -> int { return 1; } }\n"
                 "fpgm { fn g() -> int { return 2; } }\n"
                 + H, "TH050", "ブロックの宣言が重複"),
                ("duplicate glyph TH050", H + H,
                 "TH050", "宣言が重複"),
                ("duplicate metrics block TH050",
                 H + 'metrics("H") { advance = '
                 "600.funits; }\n"
                 'metrics("H") { lsb = 40.funits; }\n',
                 "TH050", "ブロックの宣言が重複"),
                ("duplicate kerning pair TH050",
                 H + A + 'kerning { pair("H","A") => '
                 '-40.funits; pair("H","A") => '
                 "-40.funits; }\n",
                 "TH050", "宣言が重複"),
                ("duplicate constrain diff TH068",
                 "tokens { val w = 80.funits; "
                 "val v = 90.funits; }\n"
                 'glyph("H") { VerticalPair.Leftmost.'
                 "Width.ConstrainTo(Tokens.w); "
                 "VerticalPair.Leftmost.Width."
                 "ConstrainTo(Tokens.v); "
                 "Baseline.AlignToGrid(); }\n",
                 "TH068", "異なる静的拘束")]:
            guided(name, text, code, frag)
        ok("duplicate shift same compiles",
           'glyph("H") { Baseline.ShiftY(0.5.px); '
           "Baseline.ShiftY(0.5.px); "
           "VerticalPair.Leftmost.AlignToGrid(); }\n")
        ok("duplicate shift diff compiles",
           'glyph("H") { Baseline.ShiftY(0.5.px); '
           "Baseline.ShiftY(1.px); "
           "VerticalPair.Leftmost.AlignToGrid(); }\n")

        # --- judgment: TH068 exactness / contamination ---
        def th068(label, body_text):
            path = srcfile(
                f"th068-{label}.tsharp",
                "tokens { val w = 80.funits; "
                "val v = 90.funits; "
                "val u = 100.funits; }\n" + body_text)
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
        wu = ("  VerticalPair.Leftmost.Width."
              "ConstrainTo(Tokens.u);\n")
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
        right = "  Contour[0].Extremes.Right.AlignToGrid();\n"
        for name, lines, want in [
                ("W/Cap/W diff exact",
                 [w, cap, wv, bl], (1, "TH068", 5, [3])),
                ("W/Bl/W diff exact",
                 [w, bl, wv], (1, "TH068", 5, [3])),
                ("W/Right/W diff extra",
                 [w, right, wv, bl],
                 (1, "TH068", 4, [3])),
                ("RightW/Cap/RightW diff extra",
                 [rw, cap, rwv, al],
                 (1, "TH068", 5, [3])),
                ("RightW/Bot/RightW diff extra",
                 [rw, bot, rwv, al],
                 (1, "TH068", 5, [3])),
                ("Height/Bl/Height diff extra",
                 [ht, bl, hv, al],
                 (1, "TH068", 5, [3])),
                ("Height/Top/Height diff extra",
                 [ht, top, hv, al],
                 (1, "TH068", 4, [3])),
                ("W/W diff/W third extra",
                 [w, wv, wu, bl], (1, "TH068", 4, [3])),
                ("W/W third/W diff extra",
                 [w, wu, wv, bl], (1, "TH068", 4, [3])),
                ("W/W/W diff extra",
                 [w, w, wv, bl], (1, "TH068", 5, [3])),
                ("W diff/W/W extra",
                 [wv, w, w, bl], (1, "TH068", 4, [3])),
                ("Height x4 alternating extra",
                 [ht, hv, ht, hv, al],
                 (1, "TH068", 4, [3])),
                ("RightW/RightW diff/RightW extra",
                 [rw, rwv, rw, bl],
                 (1, "TH068", 4, [3]))]:
            got = th068(str(len(RESULTS)),
                        'glyph("A") {\n' + "".join(lines)
                        + "}\n")
            check(f"TH068: {name}", got == want,
                  f"got={got} want={want}")

        # --- judgment: TH002 axis map, new anchor pairs ---
        for anc, ok_axis in [
                ("VerticalPair.Leftmost.Inner", "ShiftY"),
                ("VerticalPair.Rightmost.Inner", "ShiftY"),
                ("VerticalPair.Leftmost.Outer", "ShiftY"),
                ("VerticalPair.Rightmost.Outer", "ShiftY"),
                ("Contour[0].Extremes.Left", "ShiftY"),
                ("HorizontalBar.Middle", "ShiftX")]:
            for tgt in ["Contour[0].Extremes.Left",
                        "Contour[0].Extremes.Right"]:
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
        for sel in ["xHeight2", "baseline2", "capheight2",
                    "sCapHeight2", "capHeightLine2",
                    "baseLine2", "ascLine2"]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"height {sel} did-you-mean only",
                  rc == 1 and "TH010" in err
                  and "もしかして" in err
                  and "名前のある水平線は" not in err,
                  err.strip()[:160])
        # compiler174: ascender2 / descender2 now get the
        # height-line guidance (was: bare TH010).
        for sel in ["ascender2", "descender2"]:
            guided(f"height {sel} guidance present",
                   f'glyph("A") {{ {sel}.AlignToGrid(); }}\n',
                   "TH010",
                   f"`{sel}` セレクタはありません。"
                   "名前のある水平線は Baseline と "
                   "CapHeight だけです。その高さは "
                   "Contour[i].Extremes.Top")
        for sel in ["capHt2", "typoAscender2", "winAscent2",
                    "hheaAscent2", "os2Ascent",
                    "descLine2"]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"height {sel} bare TH010",
                  rc == 1 and "TH010" in err
                  and "具体策" not in err,
                  err.strip()[:160])
        # compiler175: meanLine2 now gets the height-line
        # guidance (was: bare TH010).
        guided("height meanLine2 guidance present",
               'glyph("A") { meanLine2.AlignToGrid(); }\n',
               "TH010", HEIGHT)
        for sel in ["CAPHT2", "XHT2", "BASEHT2", "CapHt2",
                    "XHt2", "AscHt2", "DescHt2", "BaseHt2",
                    "MeanHt2"]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"height {sel} generic TH004",
                  rc == 1 and "TH004" in err
                  and "名前のある水平線は" not in err,
                  err.strip()[:160])

        # --- judgment: glyph-name strings, new forms ---
        def glyph_def(name_src):
            return (f'glyph({name_src}) '
                    '{ VerticalPair.Leftmost.AlignToGrid(); '
                    'Baseline.AlignToGrid(); }\n')

        for name, text in [
                ("space compiles", glyph_def('"a b"')),
                ("tab escape compiles",
                 glyph_def(r'"a\tb"')),
                ("quote escape compiles",
                 glyph_def(r'"a\"b"')),
                ("backslash escape compiles",
                 glyph_def(r'"a\\b"')),
                ("slash compiles", glyph_def('"a/b"')),
                ("colon compiles", glyph_def('"a:b"')),
                ("at compiles", glyph_def('"a@b"')),
                ("hash compiles", glyph_def('"a#b"')),
                ("plus compiles", glyph_def('"a+b"')),
                ("equals compiles", glyph_def('"a=b"')),
                ("underscore compiles", glyph_def('"_a"')),
                ("digit start compiles", glyph_def('"1a"')),
                ("dot start compiles", glyph_def('".a"')),
                ("single compiles", glyph_def('"a"')),
                ("ZWJ compiles",
                 glyph_def('"a\u200db"')),
                ("ZWNJ compiles",
                 glyph_def('"a\u200cb"')),
                ("NBSP compiles",
                 glyph_def('"a\u00a0b"')),
                ("ideographic space compiles",
                 glyph_def('"a\u3000b"')),
                ("newline escape compiles",
                 glyph_def(r'"a\nb"'))]:
            ok(f"strings {name}", text)
        guided("strings empty guided TH043",
               glyph_def('""'), "TH043", "グリフ名が空です")
        guided("strings e-acute31 guided TH043",
               glyph_def('"' + "\u00e9" * 31 + '"'),
               "TH043", "グリフ名が長すぎます")
        guided("strings CJK21 guided TH043",
               glyph_def('"' + "\u6f22" * 21 + '"'),
               "TH043", "グリフ名が長すぎます")
        for esc in [r"\r", r"\'", r"\a", r"\e", r"\s"]:
            guided(f"strings {esc} escape guided TH001",
                   glyph_def(f'"a{esc}b"'), "TH001",
                   "エスケープはありません")

        # --- judgment: tokens px forms, new ---
        for name, text, want_rc, frag in [
                ("const px-px compiles",
                 "tokens { const a = 8.px - 2.px; }\n"
                 + H, 0, "ok:"),
                ("const px*int compiles",
                 "tokens { const a = 8.px * 2; }\n" + H,
                 0, "ok:"),
                ("const int*px compiles",
                 "tokens { const a = 2 * 8.px; }\n" + H,
                 0, "ok:"),
                ("const px%px compiles",
                 "tokens { const a = 8.px % 2.px; }\n"
                 + H, 0, "ok:"),
                ("const px==px compiles",
                 "tokens { const a = 8.px == 2.px; }\n"
                 + H, 0, "ok:"),
                ("tape px element compiles",
                 "prep { tape<px, 4> t; "
                 "t[0] = 8.px; }\n" + H, 0, "ok:"),
                ("shiftY px const compiles",
                 "tokens { const a = 8.px; }\n"
                 'glyph("H") { Baseline.ShiftY'
                 "(Tokens.a); VerticalPair.Leftmost."
                 "AlignToGrid(); }\n", 0, "ok:"),
                ("fn return px literal compiles",
                 "fpgm { fn f() -> px "
                 "{ return 8.px; } }\n" + H, 0, "ok:"),
                ("prep cast funits px const compiles",
                 "tokens { const a = 8.px; }\n"
                 "prep { var x: funits = "
                 "cast<funits>(Tokens.a); }\n" + H,
                 0, "ok:"),
                ("const px<funits TH023",
                 "tokens { const a = "
                 "8.px < 2.funits; }\n" + H, 1, "TH023"),
                ("val px+px TH104",
                 "tokens { val a = 8.px + 2.px; }\n" + H,
                 1, "TH104"),
                ("val px-px TH104",
                 "tokens { val a = 8.px - 2.px; }\n" + H,
                 1, "TH104"),
                ("metrics advance px const TH104",
                 "tokens { const a = 8.px; }\n" + H
                 + 'metrics("H") { advance = '
                 "Tokens.a; }\n", 1, "TH104"),
                ("metrics lsb px const TH104",
                 "tokens { const a = 8.px; }\n" + H
                 + 'metrics("H") { lsb = Tokens.a; }\n',
                 1, "TH104"),
                ("metrics rsb px literal TH104",
                 H + 'metrics("H") { rsb = 8.px; }\n',
                 1, "TH104"),
                ("kerning px const TH104",
                 "tokens { const a = 8.px; }\n" + H + A
                 + 'kerning { pair("H","A") => '
                 "Tokens.a; }\n", 1, "TH104"),
                ("compose px const TH104",
                 "tokens { const a = 8.px; }\n"
                 'glyph("H") { compose("A" '
                 "@(Tokens.a, 0.funits)); }\n" + A,
                 1, "TH104"),
                ("constrain px const TH036",
                 "tokens { const a = 8.px; }\n"
                 'glyph("H") { VerticalPair.Leftmost.'
                 "Width.ConstrainTo(Tokens.a); "
                 "Baseline.AlignToGrid(); }\n",
                 1, "TH036")]:
            rc, stdout, err = check_src(text)
            check(f"px {name}",
                  rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:160])

        # --- display friction families (hint additions) ---

        # Family 1: height ascTop/ascLine names, TH010.
        for sel in HEIGHT010_NAMES:
            guided(f"height {sel} guided TH010",
                   f'glyph("A") {{ {sel}.AlignToGrid(); }}\n',
                   "TH010", HEIGHT)
        # Family 2: height BASEHT/CapHt names, TH004.
        for sel in HEIGHT004_NAMES:
            guided(f"height {sel} guided TH004",
                   f'glyph("A") {{ {sel}.AlignToGrid(); }}\n',
                   "TH004", HEIGHT)
        # Family 3: duration/index/capitalised types.
        for name in TYPE_NAMES:
            guided(f"type {name} guided TH051",
                   f"prep {{ var x: {name} = 1; }}\n" + H,
                   "TH051", f"`{name}` 型はありません。値は int")
        # Family 4: StayOn/PerchAt methods, TH014.
        for name in METHFIX_NAMES:
            guided(f"method {name} guided TH014",
                   f'glyph("H") {{ Baseline.{name}(); '
                   "VerticalPair.Leftmost.AlignToGrid(); }\n",
                   "TH014",
                   f"`{name}()` メソッドはありません")
        # Family 5: Bevel/Chamfer methods, TH014.
        for name in METHDEF_NAMES:
            guided(f"method {name} guided TH014",
                   f'glyph("H") {{ Baseline.{name}(); '
                   "VerticalPair.Leftmost.AlignToGrid(); }\n",
                   "TH014",
                   f"`{name}()` メソッドはありません")
        # Family 6: objects/singletons blocks, TH001.
        for blk in BLOCK_NAMES:
            guided(f"block {blk} guided TH001",
                   f"{blk} {{ }}\n" + H, "TH001",
                   f"`{blk}` ブロックはありません")
        # Family 7: fpgm singleton/service keywords.
        for kw in FPGMKW_NAMES:
            guided(f"fpgm keyword {kw} guided TH001",
                   f"fpgm {{ {kw} f() -> int "
                   "{ return 1; } }\n" + H, "TH001",
                   f"`{kw}` はありません")
        # Family 8: prep lazy/owned keywords, TH001.
        for kw in PREPKW_NAMES:
            guided(f"prep keyword {kw} guided TH001",
                   f"prep {{ {kw} x: int = 1; }}\n" + H,
                   "TH001", f"`{kw}` はありません")
        glyph_tail = ('glyph("H") { Baseline.AlignToGrid(); '
                      "VerticalPair.Leftmost.AlignToGrid(); ")
        # Family 9: glyph orientation/plural items, TH010.
        for name in GLYPHITEM_NAMES:
            guided(f"glyph {name} guided TH010",
                   glyph_tail + f"{name} = 1; }}\n",
                   "TH010", "Unicode特性・レイアウト・数値の")
        # Family 10: metrics xOrigin/vorg items, TH001.
        for name in METRICS_NAMES:
            guided(f"metrics {name} guided TH001",
                   H + 'metrics("H") { advance = '
                   "600.funits; "
                   f"{name} = 40.funits; }}\n", "TH001",
                   "項目は advance / lsb / rsb だけです")
        # Family 11: px/frames const use sites, TH104.
        for name, text, frag in [
                ("metrics rsb px const",
                 "tokens { const a = 8.px; }\n" + H
                 + 'metrics("H") { rsb = Tokens.a; }\n',
                 "metrics の rsb は funits 型です。px の"),
                ("metrics rsb frames const",
                 "tokens { const a = 7.frames; }\n" + H
                 + 'metrics("H") { rsb = Tokens.a; }\n',
                 "metrics の rsb は funits 型です。frames の"),
                ("metrics advance frames const",
                 "tokens { const a = 7.frames; }\n" + H
                 + 'metrics("H") { advance = '
                 "Tokens.a; }\n",
                 "metrics の advance は funits 型です。"
                 "frames の"),
                ("metrics lsb frames const",
                 "tokens { const a = 7.frames; }\n" + H
                 + 'metrics("H") { lsb = Tokens.a; }\n',
                 "metrics の lsb は funits 型です。"
                 "frames の"),
                ("kerning frames const",
                 "tokens { const a = 7.frames; }\n"
                 + H + A + 'kerning { pair("H","A") => '
                 "Tokens.a; }\n",
                 "カーニング量は funits 型です。frames の"),
                ("compose frames const",
                 "tokens { const a = 7.frames; }\n"
                 'glyph("H") { compose("A" '
                 "@(Tokens.a, 0.funits)); }\n" + A,
                 "compose のオフセットは funits 型です。"
                 "frames の")]:
            guided(f"constform {name} guided TH104",
                   text, "TH104", frag)
        # Misfire guards: plain variables / valid forms.
        for name in ["lazy", "owned", "borrowed",
                     "unowned", "open", "closed",
                     "singleton", "service", "repository",
                     "adapter", "wrapper", "proxy",
                     "router", "objects", "tasks", "jobs",
                     "queues", "trees", "graphs", "ascTop",
                     "stemLine", "capht", "delta",
                     "vertical", "horizontal", "upem",
                     "orientation", "shaping", "hinting"]:
            ok(f"guard var {name} compiles",
               f"prep {{ var {name}: int = 1; }}\n" + H)
        ok("guard metrics rsb val funits compiles",
           "tokens { val a = 40.funits; }\n" + H
           + 'metrics("H") { rsb = Tokens.a; }\n')
        ok("guard kerning val funits compiles",
           "tokens { val a = 40.funits; }\n" + H + A
           + 'kerning { pair("H","A") => Tokens.a; }\n')
        ok("guard compose val funits compiles",
           "tokens { val a = 10.funits; }\n"
           'glyph("H") { compose("A" '
           "@(Tokens.a, 0.funits)); }\n" + A)
        ok("guard shift px const compiles",
           "tokens { const a = 8.px; }\n"
           'glyph("H") { Baseline.ShiftY(Tokens.a); '
           "VerticalPair.Leftmost.AlignToGrid(); }\n")
        ok("guard frames const prep compiles",
           "tokens { const a = 7.frames; }\n"
           "prep { var x: frames = Tokens.a; }\n" + H)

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
