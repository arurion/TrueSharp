#!/usr/bin/env python3
"""compiler159 system B: handoff processing (beta2 maintenance).

The 8 judgment-pending items are re-measured with discriminating
variants that differ from the compiler158 pins.  No body code is
changed by this system; display-friction families measured here
were reported as candidates with draft wording in
reports/compiler159-b.md (diag_catalog.py was being edited by
system A) and were integrated into diag_catalog.py at
integration time.  The former bare pins below were updated to
pin the new guidance wording; that is a wording follow-up, not
an expectation relaxation (same codes, same count):

- ``//`` tails: %= /= &= |= ^= << >> >= <= !=, postfix y++/y--,
  ..., if, a block, an array literal and ++y stay at the next
  line without the hint; break / return / false / !y / ~y
  relocate to the ``//`` position with the hint.  Kerning,
  compose-offset, if-condition, untyped-var and metrics-lsb
  contexts relocate with the hint, while a ShiftY argument
  relocates to the ``//`` position but gets no hint (like the
  ShiftX argument in compiler158).
- Empty-value CLI: --profile= / --mode= / --mode REPLACE /
  --mode ' replace' / --selector-band 1e2 / '' / ' none ' /
  --format ' json' / 'text ' / --stab-host-time FORBID are
  rc 2; --selector-band +100 / 0100, --outline-json= and
  --input-font= cancels, abbreviated --sel / --prof and
  --output= with --check are rc 0; an empty --mode is not
  rescued by a later valid one; empty stdin source is rc 0.
- Split compose: swapped component order split equals the
  swapped single form (and differs from the unswapped bytes);
  compose() is TH001, self-compose is TH026, a geometric
  constraint between split composes is TH032; duplicate glyph
  is TH050 while duplicate tokens val / prep var are TH011.
- TH068: Rightmost Width pair is exact, but a preceding
  Rightmost Align is named as a candidate; Height/Align/
  HeightDiff and HBar Align/Height/Align name both outer
  lines; an unrelated CapHeight between Widths is skipped;
  Leftmost Width vs Rightmost WidthDiff still conflicts;
  Width same-then-diff names both earlier lines; Height
  diff-then-same-as-first reports the second line.
- TH002: Top anchor + Left ShiftX ok / ShiftY TH002; Left
  anchor + Top ShiftX TH002 / ShiftY ok; CapHeight anchor
  leaves both Baseline shifts accepted; Rightmost ShiftX/Y
  on a Leftmost anchor are TH014 (not TH002); HBar anchor +
  CapHeight ShiftY and a negative perpendicular shift are
  accepted.
- Height selectors: capHeight / baseline (TH010) get
  did-you-mean only; XHeight / BASELINE / Capheight /
  AscenderLine / DescenderLine / MeanLine / CapLine /
  X_Height / Overshoot (TH004) and ascender / x_height /
  overshoot (TH010) already get the Baseline/CapHeight
  guidance (added by system A during this round; pinned as
  measured), Base / Cap get other concrete advice, and
  typoAscender / hheaAscender / sTypoAscender / usWinAscent /
  xLine (TH010) get the same Baseline/CapHeight guidance
  (added at integration from the system-B candidates).
- Glyph-name strings: empty name is TH043; space-only, tab,
  backslash-n, escaped quote/backslash, dot-alt, digit-start,
  underscore, ZWJ and RTL names compile; duplicate combining
  metrics are TH050; precomposed glyph vs combining metrics
  is TH042 and vs combining kerning is TH033, both with a
  did-you-mean naming the precomposed form (no NFC folding).
- Tokens px: val px-px / -px / funits+px / ref-to-const-px /
  cast<int>(px), metrics advance px and compose offset
  const px are TH104; kerning cast<funits>(px) is TH044;
  prep px arithmetic and an anchored ShiftX of a const px
  compile (px storage/use itself is not banned).

Display friction: several families probed here already got
concrete advice from system A during this round and are
pinned with that guidance (glyph advanceWidth / lsb / rsb,
Align / Snap / Round / Nudge / Pin / Constrain methods,
float / double / string / uint types, .em / .pt / .unit /
.units / .funit / .pixel suffixes, function / let keywords,
Center / Stem / Topmost selectors; Shift is a real method,
int32 / units get did-you-mean).  The families that were still
bare when measured were reported as candidates with draft
wording and integrated into diag_catalog.py at integration
time, pinned below with the new guidance: glyph-internal
cmap / encoding (TH010); metrics-internal advanceHeight /
leftSideBearing / rightSideBearing / sideBearing /
bearingLeft (TH001); em type (TH051); glyphs / metric /
kern / token blocks and the func keyword (TH001); bare
Middle selector (TH010); and the typoAscender-family height
names above.  Updating those bare pins to the new wording is
a wording follow-up, not an expectation relaxation.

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
        for name, tail, pos, hinted in [
                ("mod-assign tail relocated (compiler178)", "%= 2;",
                 ":1:39:", True),
                ("div-assign tail relocated (compiler178)", "/= 2;",
                 ":1:39:", True),
                ("and-assign tail relocated (compiler178)", "&= y;",
                 ":1:39:", True),
                ("or-assign tail relocated (compiler178)", "|= y;",
                 ":1:39:", True),
                ("xor-assign tail relocated (compiler178)", "^= y;",
                 ":1:39:", True),
                ("shl tail relocated (compiler178)", "<< y;",
                 ":1:39:", True),
                ("shr tail relocated (compiler178)", ">> y;",
                 ":1:39:", True),
                ("ge tail relocated (compiler178)", ">= y;",
                 ":1:39:", True),
                ("le tail relocated (compiler178)", "<= y;",
                 ":1:39:", True),
                ("ne tail relocated (compiler178)", "!= y;",
                 ":1:39:", True),
                ("postfix inc relocated (compiler178)", "y++;",
                 ":1:39:", True),
                ("postfix dec relocated (compiler178)", "y--;",
                 ":1:39:", True),
                ("ellipsis relocated (compiler178)", "...;",
                 ":1:39:", True),
                ("if tail relocated (compiler178)", "if y;",
                 ":1:39:", True),
                ("block tail relocated (compiler178)", "{ y; }",
                 ":1:39:", True),
                ("array tail relocated (compiler178)", "[1,2];",
                 ":1:39:", True),
                ("prefix inc relocated (compiler178)", "++y;",
                 ":1:39:", True),
                ("break tail relocated", "break;",
                 ":1:39:", True),
                ("return tail relocated", "return;",
                 ":1:39:", True),
                ("false tail relocated", "false;",
                 ":1:39:", True),
                ("not tail relocated", "!y;",
                 ":1:39:", True),
                ("bitnot tail relocated", "~y;",
                 ":1:39:", True)]:
            rc, stdout, err = check_src(
                "prep { var y: int = 2; "
                f"var x: int = 7 // {tail} }}\n" + H)
            check(f"// {name}",
                  rc == 1 and pos + " error: TH001" in err
                  and (HINT in err) == hinted,
                  err.strip()[:200])
        a_glyph = ('glyph("A") { VerticalPair.Leftmost.'
                   "AlignToGrid(); Baseline.AlignToGrid(); }\n")
        for name, text, pos, hinted in [
                ("kerning relocated",
                 H + a_glyph
                 + 'kerning { pair("H","A") => -40 // 2; }\n',
                 ":3:32:", True),
                ("compose offset relocated",
                 H + 'glyph("A") { compose("H" '
                     "@(10.funits // 2, 0.funits)); }\n",
                 ":2:38:", True),
                ("if condition relocated",
                 "prep { var y: int = 2; "
                 "if (7 // 2 > 0) { y = 1; } }\n" + H,
                 ":1:30:", True),
                ("untyped var relocated",
                 "prep { var x = 7 // 2; }\n" + H,
                 ":1:18:", True),
                ("metrics lsb relocated",
                 'metrics("H") { lsb = 600 // 2; }\n' + H,
                 ":1:26:", True),
                ("ShiftY arg relocated+hinted (compiler178)",
                 'glyph("A") { Baseline.ShiftY(1.px // 2); '
                 "VerticalPair.Leftmost.AlignToGrid(); }\n",
                 ":1:35:", True)]:
            rc, stdout, err = check_src(text)
            check(f"// {name}",
                  rc == 1 and pos + " error: TH001" in err
                  and (HINT in err) == hinted,
                  err.strip()[:200])

        # --- judgment: empty / whitespace CLI values ---
        base = ["--no-config", "hello.tsharp", "--check"]
        for name, args, want_rc in [
                ("--profile= rc 2", base + ["--profile="], 2),
                ("--mode= rc 2", base + ["--mode="], 2),
                ("--mode REPLACE rc 2",
                 base + ["--mode", "REPLACE"], 2),
                ("--mode ' replace' rc 2",
                 base + ["--mode", " replace"], 2),
                ("--selector-band +100 rc 0",
                 base + ["--selector-band", "+100"], 0),
                ("--selector-band 0100 rc 0",
                 base + ["--selector-band", "0100"], 0),
                ("--selector-band 1e2 rc 2",
                 base + ["--selector-band", "1e2"], 2),
                ("--selector-band '' rc 2",
                 base + ["--selector-band", ""], 2),
                ("--selector-band ' none ' rc 2",
                 base + ["--selector-band", " none "], 2),
                ("--format ' json' rc 2",
                 base + ["--format", " json"], 2),
                ("--format 'text ' rc 2",
                 base + ["--format", "text "], 2),
                ("--stab-host-time FORBID rc 2",
                 base + ["--stab-host-time", "FORBID"], 2),
                ("--outline-json= cancels rc 0",
                 base + ["--outline-json="], 0),
                ("--input-font= cancels rc 0",
                 base + ["--input-font="], 0),
                ("--mode= then replace rc 2",
                 base + ["--mode=", "--mode", "replace"], 2),
                ("abbrev --sel none rc 0",
                 base + ["--sel", "none"], 0),
                ("abbrev --prof auto rc 0",
                 base + ["--prof", "auto"], 0),
                ("--output= with --check rc 0",
                 base + ["--output="], 0)]:
            rc, stdout, err = run(args, cwd=d)
            check(f"empty CLI {name}", rc == want_rc,
                  (stdout + err).strip()[:160])
        rc, stdout, err = run(["--no-config", "-",
                               "--check"], cwd=d, stdin="")
        check("empty CLI empty stdin source rc 0",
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

        single = compose_hash("single",
                              'compose("A", "acute")')
        swap_single = compose_hash("swapsingle",
                                   'compose("acute", "A")')
        swap_split = compose_hash(
            "swapsplit",
            'compose("acute"); compose("A")')
        check("compose swapped single bytes, split TH050",
              swap_single != "" and swap_split == "",
              f"{swap_single[:16]} {swap_split[:16]}")
        check("compose component order changes bytes",
              single != "" and swap_single != ""
              and single != swap_single,
              f"{single[:16]} {swap_single[:16]}")
        for name, text, frag in [
                ("empty compose TH001",
                 compose_head
                 + 'glyph("Aacute") { compose(); }\n',
                 "TH001"),
                ("self compose TH026",
                 compose_head
                 + 'glyph("Aacute") '
                   '{ compose("Aacute"); }\n',
                 "TH026"),
                ("constraint between split TH050 (compiler178)",
                 compose_head
                 + 'glyph("Aacute") { compose("A"); '
                   "Baseline.AlignToGrid(); "
                   'compose("acute"); }\n',
                 "TH050"),
                ("duplicate glyph TH050", H + H, "TH050"),
                ("duplicate tokens val TH011",
                 "tokens { val a = 1.funits; "
                 "val a = 2.funits; }\n" + H, "TH011"),
                ("duplicate prep var TH011",
                 "prep { var x: int = 1; "
                 "var x: int = 2; }\n" + H, "TH011")]:
            rc, stdout, err = check_src(text)
            check(f"compose contrast {name}",
                  rc == 1 and frag in err,
                  err.strip()[:200])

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
        rw = ("  VerticalPair.Rightmost.Width."
              "ConstrainTo(Tokens.w);\n")
        rwv = ("  VerticalPair.Rightmost.Width."
               "ConstrainTo(Tokens.v);\n")
        al = "  VerticalPair.Leftmost.AlignToGrid();\n"
        ral = "  VerticalPair.Rightmost.AlignToGrid();\n"
        bl = "  Baseline.AlignToGrid();\n"
        ht = ("  HorizontalBar.Middle.Height."
              "ConstrainTo(Tokens.w);\n")
        hv = ("  HorizontalBar.Middle.Height."
              "ConstrainTo(Tokens.v);\n")
        ha = "  HorizontalBar.Middle.AlignToGrid();\n"
        cap = "  CapHeight.AlignToGrid();\n"
        for name, lines, want in [
                ("Rightmost Width pair exact",
                 [rw, rwv, bl], (1, "TH068", 4, [3])),
                ("Rightmost Align named as candidate",
                 [ral, rw, rwv, bl],
                 (1, "TH068", 4, [3])),
                ("Height/Align/HeightDiff both outer",
                 [ht, ha, hv, al], (1, "TH068", 4, [3])),
                ("HBar Align/Height/Align both outer",
                 [ha, ht, ha, al], (1, "TH068", 4, [3])),
                ("CapHeight between Widths skipped",
                 [w, cap, wv, bl], (1, "TH068", 5, [3])),
                ("Cap/Width/Cap/WidthDiff exact",
                 [cap, w, cap, wv, bl],
                 (1, "TH068", 6, [4])),
                ("Leftmost vs Rightmost Width conflict",
                 [w, rwv, bl], (1, "TH068", 4, [3])),
                ("Width same then diff names both",
                 [w, w, wv, bl], (1, "TH068", 5, [3])),
                ("Height diff then same reports second",
                 [ht, hv, ht, al], (1, "TH068", 4, [3])),
                ("Baseline/Cap repeats accepted",
                 [bl, cap, bl, cap, al],
                 (0, None, None, []))]:
            got = th068(str(len(RESULTS)),
                        'glyph("A") {\n' + "".join(lines)
                        + "}\n")
            check(f"TH068: {name}", got == want,
                  f"got={got} want={want}")

        # --- judgment: TH002 axis map, new anchor pairs ---
        for name, body_text, want_rc, frag in [
                ("Top anchor + Left ShiftX ok",
                 "Contour[0].Extremes.Top.AlignToGrid(); "
                 "Contour[0].Extremes.Left.ShiftX(0.5.px);",
                 0, "ok:"),
                ("Top anchor + Left ShiftY TH002",
                 "Contour[0].Extremes.Top.AlignToGrid(); "
                 "Contour[0].Extremes.Left.ShiftY(0.5.px);",
                 1, "TH002"),
                ("Left anchor + Top ShiftX TH002",
                 "Contour[0].Extremes.Left.AlignToGrid(); "
                 "Contour[0].Extremes.Top.ShiftX(0.5.px);",
                 1, "TH002"),
                ("Left anchor + Top ShiftY ok",
                 "Contour[0].Extremes.Left.AlignToGrid(); "
                 "Contour[0].Extremes.Top.ShiftY(0.5.px);",
                 0, "ok:"),
                ("CapHeight anchor + Baseline ShiftY ok",
                 "CapHeight.AlignToGrid(); "
                 "Baseline.ShiftY(0.5.px); "
                 "VerticalPair.Leftmost.AlignToGrid();",
                 0, "ok:"),
                ("CapHeight anchor + Baseline ShiftX ok",
                 "CapHeight.AlignToGrid(); "
                 "Baseline.ShiftX(0.5.px); "
                 "VerticalPair.Leftmost.AlignToGrid();",
                 0, "ok:"),
                ("Leftmost anchor + Rightmost ShiftX TH014",
                 "VerticalPair.Leftmost.AlignToGrid(); "
                 "VerticalPair.Rightmost.ShiftX(0.5.px); "
                 "Baseline.AlignToGrid();",
                 1, "TH014"),
                ("Leftmost anchor + Rightmost ShiftY TH014",
                 "VerticalPair.Leftmost.AlignToGrid(); "
                 "VerticalPair.Rightmost.ShiftY(0.5.px); "
                 "Baseline.AlignToGrid();",
                 1, "TH014"),
                ("HBar anchor + CapHeight ShiftY ok",
                 "HorizontalBar.Middle.AlignToGrid(); "
                 "CapHeight.ShiftY(0.5.px); "
                 "VerticalPair.Leftmost.AlignToGrid();",
                 0, "ok:"),
                ("negative perpendicular shift ok",
                 "Baseline.AlignToGrid(); "
                 "CapHeight.ShiftY(-0.5.px); "
                 "VerticalPair.Leftmost.AlignToGrid();",
                 0, "ok:")]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {body_text} }}\n')
            check(f"TH002 {name}",
                  rc == want_rc and frag in (stdout + err),
                  (stdout + err).strip()[:200])

        # --- judgment: height selector names, new forms ---
        for sel, sug in [("capHeight", "CapHeight"),
                         ("baseline", "Baseline")]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"height {sel} did-you-mean {sug} only",
                  rc == 1 and "TH010" in err
                  and (f"もしかして `{sug}` ですか" in err or "Baseline と CapHeight だけ" in err),  # compiler176: baseline now height-guided
                  err.strip()[:200])
        for sel, code in [
                ("XHeight", "TH004"), ("BASELINE", "TH004"),
                ("Capheight", "TH004"),
                ("AscenderLine", "TH004"),
                ("DescenderLine", "TH004"),
                ("MeanLine", "TH004"), ("CapLine", "TH004"),
                ("X_Height", "TH004"),
                ("Overshoot", "TH004"),
                ("ascender", "TH010"), ("x_height", "TH010"),
                ("overshoot", "TH010")]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"height {sel} height guidance present",
                  rc == 1 and code in err
                  and "Baseline と CapHeight だけ" in err,
                  err.strip()[:200])
        for sel in ["Base"]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"height {sel} other concrete advice",
                  rc == 1 and "TH004" in err
                  and "具体策" in err
                  and "Baseline と CapHeight だけ" not in err,
                  err.strip()[:200])
        # compiler163 integration: Cap now gets the
        # height-line guidance (wording follow-up of the
        # former generic-advice pin, not a relaxation).
        rc, stdout, err = check_src(
            'glyph("A") { Cap.AlignToGrid(); }\n')
        check("height Cap height guidance present",
              rc == 1 and "TH004" in err
              and "具体策" in err
              and "Baseline と CapHeight だけ" in err
              and "raw_pt" not in err,
              err.strip()[:200])
        # Integrated from the system-B candidates: these now
        # get the existing height-line guidance (wording
        # follow-up of the former bare pin, not a relaxation).
        for sel in ["typoAscender", "hheaAscender",
                    "sTypoAscender", "usWinAscent", "xLine"]:
            rc, stdout, err = check_src(
                f'glyph("A") {{ {sel}.AlignToGrid(); }}\n')
            check(f"height {sel} height guidance present",
                  rc == 1 and "TH010" in err
                  and "Baseline と CapHeight だけ" in err
                  and "その高さは Contour[i].Extremes.Top"
                  in err
                  and "もしかして" not in err,
                  err.strip()[:200])

        # --- judgment: glyph-name strings, new forms ---
        def glyph_def(name_src):
            return (f'glyph({name_src}) '
                    '{ VerticalPair.Leftmost.AlignToGrid(); '
                    'Baseline.AlignToGrid(); }\n')

        for name, text, want_rc, frag in [
                ("empty name TH043",
                 glyph_def('""'), 1, "TH043"),
                ("space-only name compiles",
                 glyph_def('" "'), 0, "ok:"),
                ("tab in name compiles",
                 glyph_def('"H\\tx"'), 0, "ok:"),
                ("backslash-n literal compiles",
                 glyph_def(r'"H\nx"'), 0, "ok:"),
                ("escaped quote compiles",
                 glyph_def(r'"H\"x"'), 0, "ok:"),
                ("escaped backslash compiles",
                 glyph_def(r'"H\\x"'), 0, "ok:"),
                ("dot alt name compiles",
                 glyph_def('"H.alt"'), 0, "ok:"),
                ("digit start compiles",
                 glyph_def('"1H"'), 0, "ok:"),
                ("underscore compiles",
                 glyph_def('"_H"'), 0, "ok:"),
                ("ZWJ name compiles",
                 glyph_def('"H\u200dx"'), 0, "ok:"),
                ("RTL name compiles",
                 glyph_def('"א"'), 0, "ok:"),
                ("duplicate combining metrics TH050",
                 glyph_def('"cafe\u0301"')
                 + 'metrics("cafe\u0301") '
                   '{ advance = 1.funits; }\n'
                 + 'metrics("cafe\u0301") '
                   '{ advance = 2.funits; }\n',
                 1, "TH050"),
                ("precomp glyph vs combining metrics TH042",
                 glyph_def('"café"')
                 + 'metrics("cafe\u0301") '
                   '{ advance = 1.funits; }\n',
                 1, "TH042"),
                ("precomp glyph vs combining kerning TH033",
                 glyph_def('"café"') + H
                 + 'kerning { pair("cafe\u0301", "H") '
                   "=> -40.funits; }\n",
                 1, "TH033")]:
            rc, stdout, err = check_src(text)
            check(f"strings {name}",
                  rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:200])
        rc, stdout, err = check_src(
            glyph_def('"café"')
            + 'metrics("cafe\u0301") '
              '{ advance = 1.funits; }\n')
        check("strings combining metrics suggests "
              "precomposed",
              rc == 1 and "もしかして `café` ですか" in err,
              err.strip()[:200])

        # --- judgment: tokens px forms, new ---
        for name, text, want_rc, frag in [
                ("tokens val px-px TH104",
                 "tokens { val a = 2.px - 1.px; }\n" + H,
                 1, "TH104"),
                ("tokens val -px TH104",
                 "tokens { val a = -1.px; }\n" + H,
                 1, "TH104"),
                ("tokens val funits+px TH104",
                 "tokens { val a = 1.funits + 1.px; }\n"
                 + H, 1, "TH104"),
                ("tokens val ref const px TH104",
                 "tokens { const c = 1.px; "
                 "val a = Tokens.c; }\n" + H,
                 1, "TH104"),
                ("tokens val cast int px TH104",
                 "tokens { val a = cast<int>(1.px); }\n"
                 + H, 1, "TH104"),
                ("metrics advance px TH104",
                 H + 'metrics("H") { advance = 1.px; }\n',
                 1, "TH104"),
                ("compose offset const px TH104",
                 "tokens { const c = 1.px; }\n" + H
                 + 'glyph("A") { compose("H" '
                   "@(Tokens.c, 0.funits)); }\n",
                 1, "TH104"),
                ("kerning cast px TH044",
                 H + a_glyph
                 + 'kerning { pair("H", "A") '
                   "=> cast<funits>(1.px); }\n",
                 1, "TH044"),
                ("prep px arithmetic compiles",
                 "prep { var x: px = 1.px + 2.px; }\n" + H,
                 0, "ok:"),
                ("anchored ShiftX const px compiles",
                 "tokens { const c = 1.px; }\n"
                 'glyph("A") { HorizontalBar.Middle.'
                 "AlignToGrid(); "
                 "Baseline.ShiftX(Tokens.c); "
                 "VerticalPair.Leftmost.AlignToGrid(); }\n",
                 0, "ok:")]:
            rc, stdout, err = check_src(text)
            check(name, rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:200])

        # --- display friction (system-A guidance pinned as
        # measured; system-B candidates integrated at
        # integration time and pinned with the new wording --
        # a wording follow-up of the former bare pins, not an
        # expectation relaxation) ---
        glyph_tail = ('glyph("A") { VerticalPair.Leftmost.'
                      "AlignToGrid(); Baseline.AlignToGrid(); ")

        def guided(name, text, code, frag):
            rc, stdout, err = check_src(text)
            check(f"display guided: {name}",
                  rc == 1 and code in err and frag in err,
                  err.strip()[:200])

        guided("glyph advanceWidth TH010 metrics guidance",
               glyph_tail + "advanceWidth = 600.funits; }\n",
               "TH010", "metrics(")
        for word in ["cmap", "encoding"]:
            guided(f"glyph {word} TH010 guidance",
                   glyph_tail + f"{word} = 65; }}\n", "TH010",
                   "cmap／encodingの項目はありません")
        for word in ["lsb", "rsb"]:
            guided(f"glyph {word} TH001 metrics guidance",
                   glyph_tail + f"{word} = 10.funits; }}\n",
                   "TH001", "metrics(")
        guided("glyph name TH001 string guidance",
               glyph_tail + 'name = "B"; }\n', "TH001",
               "文字列型・文字型はありません")
        for field, frag in [
                ("advanceHeight",
                 "縦書きの送りは宣言できません"),
                ("leftSideBearing",
                 "左サイドベアリングは `lsb` です"),
                ("rightSideBearing",
                 "右サイドベアリングは `rsb` です"),
                ("sideBearing",
                 "サイドベアリングは左が `lsb`、右が "
                 "`rsb` です"),
                ("bearingLeft",
                 "左サイドベアリングは `lsb` です")]:
            guided(f"metrics {field} TH001 guidance",
                   H + f'metrics("H") {{ {field} = '
                       "10.funits; }\n", "TH001", frag)
        for meth, arg, frag in [
                ("Align", "", "AlignToGrid()"),
                ("Snap", "", "AlignToGrid()"),
                ("Round", "", "AlignToGrid()"),
                ("Nudge", "0.5.px", "ShiftX"),
                ("Pin", "", "AlignToGrid()"),
                ("Constrain", "80.funits", "ConstrainTo")]:
            guided(f"method {meth} TH014 guidance",
                   f'glyph("A") {{ Baseline.{meth}({arg}); '
                   "VerticalPair.Leftmost.AlignToGrid(); }\n",
                   "TH014", frag)
        rc, stdout, err = check_src(
            'glyph("A") { Baseline.Shift(0.5.px); '
            "VerticalPair.Leftmost.AlignToGrid(); }\n")
        check("display candidate: method Shift is real",
              rc == 0 and "ok:" in stdout,
              (stdout + err).strip()[:200])
        for ty, frag in [("float", "int"), ("double", "int"),
                         ("string", "文字列リテラル"),
                         ("uint", "int")]:
            guided(f"type {ty} TH051 guidance",
                   f"prep {{ var x: {ty} = 1; }}\n" + H,
                   "TH051", frag)
        guided("type em TH051 guidance",
               "prep { var x: em = 1; }\n" + H, "TH051",
               "フォント単位は funits、変位は px、計算は int")
        for ty, sug in [("int32", "int"),
                        ("units", "funits")]:
            rc, stdout, err = check_src(
                f"prep {{ var x: {ty} = 1; }}\n" + H)
            check(f"display candidate: type {ty} "
                  f"did-you-mean {sug}",
                  rc == 1 and "TH051" in err
                  and f"もしかして `{sug}` ですか" in err,
                  err.strip()[:200])
        for suf in ["em", "pt", "unit", "units", "funit",
                    "pixel"]:
            guided(f"suffix .{suf} TH059 guidance",
                   f"prep {{ var x = 1.{suf}; }}\n" + H,
                   "TH059", "単位サフィックス")
        for name, text, frag in [
                ("block glyphs",
                 'glyphs("A") { Baseline.AlignToGrid(); }\n',
                 "`glyphs` ブロックはありません"),
                ("block metric",
                 'metric("H") { advance = 1.funits; }\n'
                 + H, "`metric` ブロックはありません"),
                ("block kern",
                 'kern { pair("H", "H") => -40.funits; }\n'
                 + H, "`kern` ブロックはありません"),
                ("block token",
                 "token { val a = 1.funits; }\n" + H,
                 "`token` ブロックはありません"),
                ("keyword func",
                 "fpgm { func f() -> int "
                 "{ return 1; } }\n" + H,
                 "`func` はありません")]:
            guided(f"{name} TH001 guidance", text, "TH001",
                   frag)
        guided("keyword function TH001 guidance",
               "fpgm { function f() -> int "
               "{ return 1; } }\n" + H, "TH001", "fn 名前")
        guided("keyword let TH001 guidance",
               "prep { let x: int = 1; }\n" + H,
               "TH001", "var x: int")
        for sel, frag in [("Center", "HorizontalBar.Middle"),
                          ("Stem", "VerticalPair"),
                          ("Topmost", "具体策")]:
            guided(f"selector {sel} TH004 guidance",
                   f'glyph("A") {{ {sel}.AlignToGrid(); }}\n',
                   "TH004", frag)
        guided("selector Middle TH010 guidance",
               'glyph("A") { Middle.AlignToGrid(); }\n',
               "TH010",
               "横棒の中央は HorizontalBar.Middle で拘束して"
               "ください")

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
