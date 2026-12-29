#!/usr/bin/env python3
"""compiler135 system B: handoff processing (beta2 maintenance).

The compiler134 handoffs this pins (no diagnostic code,
semantics, exit-code, or generated-byte change anywhere):

- Remaining inert CLI-given combinations warn instead of
  silently doing nothing: --quiet under the JSON format,
  --check with --list-references, and --mode when
  [modify.components] overrides every component mode
  --mode would default.  Config-sourced quiet/check/mode
  in the same combinations stay silent (shared config),
  as do the deliberate cases (-o under --check, negation
  forms, conditional --verbose).
- TH068 candidate counterparts: compiler178 F2 superseded
  the presentation-layer candidate enumeration pinned here
  originally; the checks below now pin the exact true
  counterpart from the core checker records (text and JSON
  constraint_conflict with exact/conflicts), in both
  Standalone and Modify.  Degenerate interpolation names
  no counterpart.
- Multiple compose statements: compiler178 F2 implemented
  the specification's TH050 (spec 5.5.6 / 7.1); the split
  forms below now pin TH050, with TH028 (unknown component,
  same name-resolution phase) still winning by position.
  The single-statement byte pin is unchanged.
- TH002 reclassification, height selectors, and string /
  character literals remain specification decisions, not
  made here; current classification is pinned.

Normal-input bytes are pinned to the pre-change SHA-256.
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
DEJAVU = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args):
    r = subprocess.run(CLI + args, capture_output=True, text=True,
                       cwd=ROOT)
    return r.returncode, r.stdout, r.stderr


def main():
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        hello = str(ROOT / "examples" / "hello.tsharp")
        hint_h = str(ROOT / "examples" / "hint-H.tsharp")

        # --- --quiet under JSON warns; text quiet is silent ---
        rc, stdout, err = run(
            ["--no-config", hello, "--check",
             "--format", "json", "-q"])
        doc = json.loads(stdout) if stdout.strip() else {}
        check("CLI --quiet with JSON warns inert, exit 0",
              rc == 0 and doc.get("ok") is True
              and len(doc.get("warnings") or []) == 1
              and "--quiet has no effect with --format json"
              in doc["warnings"][0]
              and doc.get("bytes") == 968 and err == "",
              str(doc.get("warnings"))[:200])
        rc, stdout, err = run(
            ["--no-config", hello, "--check", "-q"])
        check("CLI --quiet with text stays silent",
              rc == 0 and stdout == "" and err == "",
              (stdout + err).strip()[:160])
        rc, stdout, err = run(
            ["--no-config", hello, "--check",
             "--format", "json", "--no-quiet"])
        doc = json.loads(stdout) if stdout.strip() else {}
        check("--no-quiet with JSON gains no warning",
              rc == 0 and "warnings" not in doc,
              str(doc.get("warnings"))[:160])
        cfg = tmp / "quiet.toml"
        cfg.write_text("quiet = true\n", encoding="utf-8")
        rc, stdout, err = run(
            ["--config", str(cfg), hello, "--check",
             "--format", "json"])
        doc = json.loads(stdout) if stdout.strip() else {}
        check("config quiet with CLI JSON stays silent",
              rc == 0 and "warnings" not in doc,
              str(doc.get("warnings"))[:160])
        cfg = tmp / "json.toml"
        cfg.write_text('format = "json"\n', encoding="utf-8")
        rc, stdout, err = run(
            ["--config", str(cfg), hello, "--check", "-q"])
        doc = json.loads(stdout) if stdout.strip() else {}
        check("CLI --quiet with config JSON warns",
              rc == 0
              and any("--quiet has no effect" in w
                      for w in doc.get("warnings") or []),
              str(doc.get("warnings"))[:200])
        # Both inert warnings coexist, profile one first.
        rc, stdout, err = run(
            ["--no-config", hello, "--check", "--format", "json",
             "-q", "--mode", "replace"])
        doc = json.loads(stdout) if stdout.strip() else {}
        warnings = doc.get("warnings") or []
        check("standalone --mode and --quiet warnings coexist",
              rc == 0 and len(warnings) == 2
              and "--mode" in warnings[0]
              and "--quiet" in warnings[1],
              str(warnings)[:240])

        # --- deliberate silence stays silent ---
        out = tmp / "ignored.ttf"
        rc, stdout, err = run(
            ["--no-config", hello, "--check", "-o", str(out)])
        check("-o under --check stays silent, writes nothing",
              rc == 0 and err == "" and not out.exists(),
              (stdout + err).strip()[:160])
        rc, stdout, err = run(
            ["--no-config", hello, "--check", "--verbose"])
        check("--verbose on success stays silent",
              rc == 0 and err == "",
              (stdout + err).strip()[:160])

        # --- TH068 candidate counterparts (Standalone) ---
        th068 = src("th068.tsharp",
                    "tokens { val w = 80.funits; }\n"
                    'glyph("A") {\n'
                    "  VerticalPair.Leftmost.Width."
                    "ConstrainTo(Tokens.w);\n"
                    "  VerticalPair.Leftmost.Inner."
                    "AlignToGrid();\n"
                    "  Baseline.AlignToGrid();\n"
                    "}\n")
        rc, stdout, err = run(["--no-config", th068, "--check"])
        check("TH068 text names exact Width counterpart, not Baseline",
              rc == 1 and "TH068" in err
              and "競合する相手は 3行目" in err
              and "Width.ConstrainTo(Tokens.w);" in err
              and "Baseline.AlignToGrid" not in
              err.split("注記:")[-1]
              and "競合し得る候補" not in err,
              err.strip()[-300:])
        alias = src("th068alias.tsharp",
                    "tokens { val w = 80.funits; }\n"
                    'glyph("A") {\n'
                    "  val stem = VerticalPair.Leftmost;\n"
                    "  stem.Width.ConstrainTo(Tokens.w);\n"
                    "  stem.Inner.AlignToGrid();\n"
                    "  Baseline.AlignToGrid();\n"
                    "}\n")
        rc, stdout, err = run(
            ["--no-config", "--format", "json", alias, "--check"])
        doc = json.loads(stdout) if stdout.strip() else {}
        diag = (doc.get("diagnostics") or [{}])[0]
        conflict = diag.get("constraint_conflict") or {}
        check("TH068 alias JSON constraint_conflict candidates",
              rc == 1 and diag.get("code") == "TH068"
              and conflict.get("glyph") == "A"
              and conflict.get("statement_line") == 5
              and conflict.get("candidate_count") == 1
              and conflict["candidates"][0]["line"] == 4
              and "stem.Width.ConstrainTo" in
              conflict["candidates"][0]["statement"]
              and conflict.get("exact") is True
              and conflict.get("conflicts") == [
                  {"vertex": 1, "axis": "X", "kind": "static",
                   "candidate_line": 4}]
              and "競合する相手は 4行目" in diag.get("cli_note", ""),
              str(conflict)[:240])
        interp = src("th068interp.tsharp",
                     'unsafe(RawPoints) glyph("A") {\n'
                     "  raw_pt(0).AlignToGrid();\n"
                     "  raw_pt(1).AlignToGrid();\n"
                     "  raw_pt(2).AlignToGrid();\n"
                     "  raw_pt(0).InterpolateBetween"
                     "(raw_pt(1), raw_pt(2));\n"
                     "}\n")
        rc, stdout, err = run(["--no-config", interp, "--check"])
        check("TH068 interp names exact raw_pt counterpart only",
              rc == 1 and "TH068" in err
              and "競合する相手は 2行目 `raw_pt(0).AlignToGrid();`" in err
              and "4行目 `raw_pt(2).AlignToGrid();`" not in err,
              err.strip()[-300:])
        only = src("th068only.tsharp",
                   'unsafe(RawPoints) glyph("A") {\n'
                   "  raw_pt(0).InterpolateBetween"
                   "(raw_pt(0), raw_pt(0));\n"
                   "}\n")
        rc, stdout, err = run(["--no-config", only, "--check"])
        check("TH068 degenerate says no counterpart",
              rc == 1 and "TH068" in err
              and "退化した補間拘束" in err
              and "競合相手の文はありません" in err,
              err.strip()[-240:])
        many_lines = ['unsafe(RawPoints) glyph("A") {']
        many_lines += [f"  raw_pt({i}).AlignToGrid();"
                       for i in range(12)]
        many_lines.append(
            "  raw_pt(0).InterpolateBetween"
            "(raw_pt(1), raw_pt(2));")
        many_lines.append("}")
        many = src("th068many.tsharp",
                   "\n".join(many_lines) + "\n")
        rc, stdout, err = run(["--no-config", many, "--check"])
        check("TH068 text names only exact counterpart among twelve",
              rc == 1 and "競合する相手は 2行目" in err
              and "他2件" not in err,
              err.strip()[-240:])
        rc, stdout, err = run(
            ["--no-config", "--format", "json", many, "--check"])
        doc = json.loads(stdout) if stdout.strip() else {}
        conflict = ((doc.get("diagnostics") or [{}])[0]
                    .get("constraint_conflict") or {})
        check("TH068 JSON exact candidate only, not all twelve",
              rc == 1 and conflict.get("exact") is True
              and conflict.get("candidate_count") == 1
              and [c["line"] for c in conflict.get("candidates") or []] == [2],
              str(conflict.get("candidate_count")))
        rc, stdout, err = run(
            ["--no-config", "--format", "json", hello, "--check"])
        doc = json.loads(stdout) if stdout.strip() else {}
        check("normal run gains no constraint_conflict",
              rc == 0 and doc.get("diagnostics") == []
              and "warnings" not in doc,
              stdout.strip()[:160])

        # --- multiple compose: TH050 (compiler178 F2) ---
        compose_head = (
            'glyph("A") { Contour[0].Extremes.Left.'
            "AlignToGrid(); Contour[0].Extremes.Bottom."
            "AlignToGrid(); Contour[1].Extremes.Left."
            "AlignToGrid(); Contour[1].Extremes.Bottom."
            "AlignToGrid(); }\n"
            'glyph("acute") { Contour[0].Extremes.Left.'
            "AlignToGrid(); Contour[0].Extremes.Bottom."
            "AlignToGrid(); }\n")
        outline = str(ROOT / "examples" / "outline-compose.json")
        single = src("compose-single.tsharp", compose_head +
                     'glyph("Aacute") { compose('
                     '"A" @(0.funits, 0.funits), '
                     '"acute" @(400.funits, 1550.funits)); }\n'
                     'glyph("space") {}\n')
        split = src("compose-split.tsharp", compose_head +
                    'glyph("Aacute") { compose("A"); '
                    'compose("acute" @(400.funits, '
                    "1550.funits)); }\n"
                    'glyph("space") {}\n')
        out = tmp / "compose-single.ttf"
        rc, stdout, err = run(
            ["--no-config", single, "--outline-json", outline,
             "-o", str(out)])
        single_hash = (hashlib.sha256(out.read_bytes()).hexdigest()
                       if out.exists() else "")
        check("compose single statement accepted, exit 0",
              rc == 0 and err == "",
              (stdout + err).strip()[:200])
        rc, stdout, err = run(
            ["--no-config", split, "--outline-json", outline,
             "-o", str(tmp / "compose-split.ttf")])
        check("compose split statements are TH050 (compiler178)",
              rc == 1 and "TH050" in err,
              (stdout + err).strip()[:200])
        check("single compose bytes pinned",
              single_hash.startswith("f42ba1e79a56674b"),
              single_hash)
        prec = src("compose-prec.tsharp",
                   'glyph("A") { VerticalPair.Leftmost.'
                   "AlignToGrid(); HorizontalBar.Middle."
                   "AlignToGrid(); }\n"
                   'glyph("acute") { VerticalPair.Leftmost.'
                   "AlignToGrid(); HorizontalBar.Middle."
                   "AlignToGrid(); }\n"
                   'glyph("Aacute") { compose("A"); '
                   'compose("acute"); '
                   "Baseline.AlignToGrid(); }\n")
        rc, stdout, err = run(["--no-config", prec, "--check"])
        check("split compose + selector is TH050 before TH032",
              rc == 1 and "TH050" in err and "TH032" not in err,
              err.strip()[:200])
        prec2 = src("compose-prec2.tsharp",
                    'glyph("A") { VerticalPair.Leftmost.'
                    "AlignToGrid(); HorizontalBar.Middle."
                    "AlignToGrid(); }\n"
                    'glyph("Aacute") { compose("A"); '
                    'compose("nope"); }\n')
        rc, stdout, err = run(["--no-config", prec2, "--check"])
        check("split compose + undeclared is TH028 today",
              rc == 1 and "TH028" in err and "TH050" not in err,
              err.strip()[:200])

        # --- specification decisions not made: current pins ---
        shiftx = src("shiftx.tsharp",
                     'glyph("A") {\n'
                     "  VerticalPair.Leftmost.AlignToGrid();\n"
                     "  Baseline.ShiftX(0.5.px);\n"
                     "}\n")
        rc, stdout, err = run(["--no-config", shiftx, "--check"])
        check("Baseline.ShiftX alone stays TH002",
              rc == 1 and "TH002" in err, err.strip()[:200])
        xheight = src("xheight.tsharp",
                      'glyph("x") {\n'
                      "  VerticalPair.Leftmost.AlignToGrid();\n"
                      "  XHeight.AlignToGrid();\n"
                      "}\n")
        rc, stdout, err = run(["--no-config", xheight, "--check"])
        check("XHeight selector stays TH004 (not added)",
              rc == 1 and "TH004" in err, err.strip()[:200])
        char = src("char.tsharp",
                   'glyph("A") {\n'
                   "  VerticalPair.Leftmost.AlignToGrid();\n"
                   "  HorizontalBar.Middle.AlignToGrid();\n"
                   "  compute { val c = '+'; }\n"
                   "}\n")
        rc, stdout, err = run(["--no-config", char, "--check"])
        check("character literal stays TH001 with code hint",
              rc == 1 and "TH001" in err and "43" in err,
              err.strip()[:240])

        # --- normal-input bytes pinned ---
        for label, args, prefix in (
                ("hello", ["--no-config", hello],
                 "9d2643200f39f2b7"),
                ("standalone-H",
                 ["--no-config",
                  str(ROOT / "examples" / "standalone-H.tsharp"),
                  "--outline-json",
                  str(ROOT / "examples" / "outline-H.json")],
                 "ef754e1d799e2955")):
            out = tmp / f"{label}.ttf"
            rc, stdout, err = run(args + ["-o", str(out)])
            check(f"{label} bytes pinned, no warning",
                  rc == 0 and err == "" and out.exists()
                  and hashlib.sha256(
                      out.read_bytes()).hexdigest()
                  .startswith(prefix),
                  (stdout + err).strip()[:200])

        if DEJAVU.is_file():
            dejavu = str(DEJAVU)
            # --check with --list-references warns.
            rc, stdout, err = run(
                ["--no-config", hint_h, "--input-font", dejavu,
                 "--check", "--list-references"])
            check("CLI --check with --list-references warns",
                  rc == 0
                  and "--check has no additional effect" in err
                  and "orphan references: 0" in stdout,
                  (stdout + err).strip()[:240])
            cfg = tmp / "check.toml"
            cfg.write_text("check = true\n", encoding="utf-8")
            rc, stdout, err = run(
                ["--config", str(cfg), hint_h,
                 "--input-font", dejavu, "--list-references"])
            check("config check with --list-references silent",
                  rc == 0 and err == "",
                  (stdout + err).strip()[:200])
            # --mode defeated by all-component overrides.
            cfg = tmp / "allcomp.toml"
            cfg.write_text(
                "[modify.components]\n"
                'fpgm = "keep"\nprep = "keep"\n'
                'cvt = "keep"\nglyph_instr = "keep-append"\n',
                encoding="utf-8")
            out_mode = tmp / "mode.ttf"
            rc, stdout, err = run(
                ["--config", str(cfg), hint_h,
                 "--input-font", dejavu, "-o", str(out_mode),
                 "--mode", "replace"])
            check("CLI --mode under all components warns",
                  rc == 0
                  and "--mode replace has no effect" in err
                  and "glyph_instr=keep-append" in err,
                  (stdout + err).strip()[:300])
            out_plain = tmp / "plain.ttf"
            rc, stdout, err = run(
                ["--config", str(cfg), hint_h,
                 "--input-font", dejavu, "-o", str(out_plain)])
            check("all-components bytes unchanged by --mode",
                  rc == 0 and err == ""
                  and out_mode.read_bytes()
                  == out_plain.read_bytes(),
                  (stdout + err).strip()[:200])
            cfg = tmp / "partial.toml"
            cfg.write_text(
                '[modify.components]\nprep = "keep"\n',
                encoding="utf-8")
            rc, stdout, err = run(
                ["--config", str(cfg), hint_h,
                 "--input-font", dejavu, "--check",
                 "--mode", "keep-append"])
            check("CLI --mode under partial components silent",
                  rc == 0 and err == "",
                  (stdout + err).strip()[:200])
            cfg = tmp / "modecfg.toml"
            cfg.write_text(
                '[modify]\nmode = "replace"\n'
                "[modify.components]\n"
                'fpgm = "keep"\nprep = "keep"\n'
                'cvt = "keep"\nglyph_instr = "keep-append"\n',
                encoding="utf-8")
            rc, stdout, err = run(
                ["--config", str(cfg), hint_h,
                 "--input-font", dejavu, "--check"])
            check("config mode under all components silent",
                  rc == 0 and err == "",
                  (stdout + err).strip()[:200])
            # Negation form stays silent in Modify.
            rc, stdout, err = run(
                ["--no-config", hint_h, "--input-font", dejavu,
                 "--check",
                 "--no-auto-remove-referencing-glyphs"])
            check("--no-auto-remove under keep-append silent",
                  rc == 0 and err == "",
                  (stdout + err).strip()[:200])
            # TH068 candidate naming in Modify too.
            th068mod = src(
                "th068mod.tsharp",
                "tokens { val w = 80.funits; }\n"
                'glyph("H") {\n'
                "  VerticalPair.Leftmost.Width."
                "ConstrainTo(Tokens.w);\n"
                "  VerticalPair.Leftmost.Inner."
                "AlignToGrid();\n"
                "  Baseline.AlignToGrid();\n"
                "}\n")
            rc, stdout, err = run(
                ["--no-config", th068mod,
                 "--input-font", dejavu, "--check"])
            check("Modify TH068 names exact Width counterpart",
                  rc == 1 and "TH068" in err
                  and "競合する相手は 3行目" in err
                  and "Width.ConstrainTo(Tokens.w);" in err,
                  err.strip()[-300:])
            # Split compose is TH050 in Modify too (compiler178).
            split_mod = src(
                "compose-split-mod.tsharp",
                'glyph("Aacute") { '
                'compose("A" @(0.funits, 0.funits)); '
                'compose("Acute" @(1212.funits, '
                "373.funits)); }\n")
            rc, stdout, err = run(
                ["--no-config", split_mod,
                 "--input-font", dejavu, "--check"])
            check("Modify split compose is TH050 (compiler178)",
                  rc == 1 and "TH050" in err,
                  (stdout + err).strip()[:240])
            # Modify normal bytes pinned.
            out = tmp / "hint-h.ttf"
            rc, stdout, err = run(
                ["--no-config", hint_h, "--input-font", dejavu,
                 "-o", str(out)])
            check("hint-H Modify bytes pinned, no warning",
                  rc == 0 and err == "" and out.exists()
                  and hashlib.sha256(
                      out.read_bytes()).hexdigest()
                  .startswith("a44655de8212ebc8"),
                  (stdout + err).strip()[:200])

    passed = sum(1 for _name, ok in RESULTS if ok)
    print(f"{passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
