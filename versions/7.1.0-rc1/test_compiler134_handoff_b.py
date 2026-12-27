#!/usr/bin/env python3
"""compiler134 system B: handoff processing (beta2 maintenance).

The compiler133 handoffs this pins (no diagnostic code,
semantics, exit-code, or generated-byte change anywhere):

- Modify-only CLI options (--mode / --selector-band /
  --stab-host-time / --allow-checksum-mismatch /
  --auto-remove-referencing-glyphs, including --no-... and
  --selector-band none) given on the CLI warn as inert when
  the effective profile is Standalone, explicit or auto.
  Config-sourced [modify] values keep the compiler133 rule
  (explicit standalone warns, auto shared config silent)
  and are not re-warned as CLI options.
- --auto-remove-referencing-glyphs given on the CLI warns
  when it cannot remove anything in that Modify run (glyph
  instructions not replace, or --list-references).
- A positionless TH004 with several band-empty candidates
  lists each candidate's measured band, labelled as
  candidates (text capped at ten, JSON
  selector_band.candidates carries all), instead of the
  compiler133 silence.  One candidate keeps the established
  single-measurement shape; band-nonempty stays silent.
- TH002's two confusing shapes keep their current
  classification (reclassification is a specification
  decision, not made here): Baseline.ShiftX alone is TH002
  and compiles with a Y anchor, HorizontalBar.Middle.ShiftX
  is TH014, standalone space compute is TH002 while the
  same source in Modify is TH069.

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

        # --- Modify-only CLI flags under Standalone warn ---
        for label, extra, named in (
                ("mode", ["--mode", "replace"], "--mode"),
                ("mode-default", ["--mode", "keep-append"],
                 "--mode"),
                ("selector-band", ["--selector-band", "5"],
                 "--selector-band"),
                ("selector-band-none", ["--selector-band", "none"],
                 "--selector-band"),
                ("stab", ["--stab-host-time", "relocate"],
                 "--stab-host-time"),
                ("checksum", ["--allow-checksum-mismatch"],
                 "--allow-checksum-mismatch"),
                ("no-checksum", ["--no-allow-checksum-mismatch"],
                 "--no-allow-checksum-mismatch"),
                ("auto-remove",
                 ["--auto-remove-referencing-glyphs"],
                 "--auto-remove-referencing-glyphs"),
                ("no-auto-remove",
                 ["--no-auto-remove-referencing-glyphs"],
                 "--no-auto-remove-referencing-glyphs")):
            rc, stdout, err = run(
                ["--no-config", hello, "--check"] + extra)
            check(f"standalone CLI {label} warns inert, exit 0",
                  rc == 0 and "warning: CLI option(s) " in err
                  and named in err
                  and "have no effect under the standalone "
                  "profile" in err,
                  err.strip()[:200])
        rc, stdout, err = run(
            ["--no-config", "--profile", "standalone", hello,
             "--check", "--mode", "replace",
             "--selector-band", "5"])
        check("explicit standalone names both CLI options once",
              rc == 0 and err.count("warning:") == 1
              and "--mode, --selector-band" in err
              and "fixed at 20 funits" in err,
              err.strip()[:240])
        rc, stdout, err = run(
            ["--no-config", "--format", "json", hello, "--check",
             "--mode", "replace"])
        doc = json.loads(stdout) if stdout.strip() else {}
        check("standalone CLI flag JSON warnings, no diagnostic",
              rc == 0 and doc.get("diagnostics") == []
              and len(doc.get("warnings") or []) == 1
              and "--mode" in doc["warnings"][0]
              and doc.get("bytes") == 968,
              str(doc.get("warnings"))[:200])
        rc, stdout, err = run(
            ["--no-config", "-q", hello, "--check",
             "--mode", "replace"])
        check("inert CLI flag warning survives --quiet",
              rc == 0 and stdout == "" and "warning:" in err,
              err.strip()[:160])
        rc, stdout, err = run(["--no-config", hello, "--check"])
        check("normal standalone gains no warning",
              rc == 0 and err == "" and "warning" not in stdout,
              (stdout + err).strip()[:160])
        # Bytes unchanged by the warning.
        out = tmp / "hello-mode.ttf"
        rc, stdout, err = run(
            ["--no-config", hello, "-o", str(out),
             "--mode", "replace"])
        check("hello bytes pinned despite inert flag warning",
              rc == 0 and "warning:" in err
              and hashlib.sha256(
                  out.read_bytes()).hexdigest().startswith(
                      "9d2643200f39f2b7"),
              err.strip()[:160])
        # Config-sourced values are not CLI options: the
        # compiler133 auto-shared-config silence is kept, and
        # an explicit standalone config warning is not doubled
        # into a CLI warning.
        cfg = tmp / "shared.toml"
        cfg.write_text("[modify]\nmode = \"replace\"\n"
                       "selector_band = 5\n", encoding="utf-8")
        rc, stdout, err = run(
            ["--config", str(cfg), hello, "--check"])
        check("auto standalone config [modify] stays silent",
              rc == 0 and err == "", (stdout + err).strip()[:200])
        rc, stdout, err = run(
            ["--config", str(cfg), hello, "--check",
             "--stab-host-time", "relocate"])
        check("CLI flag warns beside silent shared config",
              rc == 0 and err.count("warning:") == 1
              and "--stab-host-time" in err
              and "config setting" not in err,
              err.strip()[:240])
        rc, stdout, err = run(
            ["--config", str(cfg), "--profile", "standalone",
             hello, "--check", "--stab-host-time", "relocate"])
        check("explicit standalone config + CLI warn separately",
              rc == 0 and err.count("warning:") == 2
              and "config setting(s) modify.mode" in err
              and "CLI option(s) --stab-host-time" in err,
              err.strip()[:300])

        if DEJAVU.is_file():
            # The same flags are effective in Modify: no warning.
            rc, stdout, err = run(
                ["--no-config", hint_h, "--input-font",
                 str(DEJAVU), "--check", "--mode", "keep-append",
                 "--selector-band", "5",
                 "--stab-host-time", "forbid",
                 "--allow-checksum-mismatch"])
            check("Modify CLI flags gain no inert warning",
                  rc == 0 and err == "",
                  (stdout + err).strip()[:200])
            # auto-remove that cannot remove anything warns.
            rc, stdout, err = run(
                ["--no-config", hint_h, "--input-font",
                 str(DEJAVU), "--check",
                 "--auto-remove-referencing-glyphs"])
            check("auto-remove under keep-append warns inert",
                  rc == 0 and "warning: CLI option "
                  "--auto-remove-referencing-glyphs has no "
                  "effect" in err
                  and "keep-append, not replace" in err,
                  err.strip()[:240])
            rc, stdout, err = run(
                ["--no-config", "--format", "json", hint_h,
                 "--input-font", str(DEJAVU), "--check",
                 "--auto-remove-referencing-glyphs"])
            doc = json.loads(stdout) if stdout.strip() else {}
            check("auto-remove inert JSON warnings",
                  rc == 0
                  and any("has no effect" in w
                          for w in doc.get("warnings") or []),
                  str(doc.get("warnings"))[:200])
            rc, stdout, err = run(
                ["--no-config", hint_h, "--input-font",
                 str(DEJAVU), "--mode", "replace",
                 "--auto-remove-referencing-glyphs",
                 "--list-references"])
            check("auto-remove with --list-references warns",
                  rc == 1 and "has no effect" in err
                  and "--list-references only lists" in err,
                  err.strip()[:240])
            rc, stdout, err = run(
                ["--no-config", hint_h, "--input-font",
                 str(DEJAVU), "--check", "--mode", "replace",
                 "--auto-remove-referencing-glyphs"])
            check("effective auto-remove gains no inert warning",
                  rc == 0 and "warning:" not in err
                  and "auto-removed" in stdout,
                  (stdout + err).strip()[:240])
            # Component override glyph_instr=keep defeats it
            # even under --mode replace.
            cfg2 = tmp / "keep.toml"
            cfg2.write_text(
                f'[modify]\ninput = "{DEJAVU}"\n'
                '[modify.components]\nglyph_instr = "keep"\n',
                encoding="utf-8")
            rc, stdout, err = run(
                ["--config", str(cfg2), hint_h, "--check",
                 "--mode", "replace",
                 "--auto-remove-referencing-glyphs"])
            check("auto-remove under glyph_instr=keep warns",
                  rc in (0, 1) and "has no effect" in err
                  and "glyph instructions are keep" in err,
                  err.strip()[:240])
            # Config-sourced auto_remove is not a CLI option.
            cfg3 = tmp / "cfg-auto.toml"
            cfg3.write_text(
                f'[modify]\ninput = "{DEJAVU}"\n'
                'auto_remove_referencing_glyphs = true\n',
                encoding="utf-8")
            rc, stdout, err = run(
                ["--config", str(cfg3), hint_h, "--check"])
            check("config auto_remove under keep-append silent",
                  rc == 0 and err == "",
                  (stdout + err).strip()[:200])

        # --- positionless TH004: candidate list (unit) ---
        sys.path.insert(0, str(ROOT))
        import truesharp
        if DEJAVU.is_file():
            one = ('glyph("x") { Baseline.AlignToGrid(); '
                   'CapHeight.AlignToGrid(); }')
            band = truesharp._band_diagnostic_fallback(
                one, "セレクタ未定義: CapHeight", "modify", None,
                str(DEJAVU), None)
            check("single candidate keeps established shape",
                  band is not None
                  and band[1]["selector"] == "CapHeight"
                  and band[1]["glyph"] == "x"
                  and "ambiguous" not in band[1]
                  and "候補" not in band[0].split("。")[0],
                  str(band)[:200])
            two = one + (' glyph("y") { Baseline.AlignToGrid(); '
                         'CapHeight.AlignToGrid(); }')
            amb = truesharp._band_diagnostic_fallback(
                two, "セレクタ未定義: CapHeight", "modify",
                None, str(DEJAVU), None)
            check("two candidates listed with measurements",
                  amb is not None
                  and amb[1]["ambiguous"] is True
                  and amb[1]["candidate_count"] == 2
                  and [c["glyph"] for c in amb[1]["candidates"]]
                  == ["x", "y"]
                  and all(c["band"] == [1473, 1513]
                          for c in amb[1]["candidates"])
                  and "帯域外候補2件" in amb[0]
                  and "断定ではありません" in amb[0]
                  and amb[0].count("\n    - glyph") == 2,
                  str(amb)[:300])
            unnamed = truesharp._band_diagnostic_fallback(
                two, "セレクタ未定義", "modify", None,
                str(DEJAVU), None)
            check("unnamed selector lists Baseline candidate too",
                  unnamed is not None
                  and unnamed[1]["candidate_count"] == 3
                  and {(c["selector"], c["glyph"])
                       for c in unnamed[1]["candidates"]}
                  == {("CapHeight", "x"), ("Baseline", "y"),
                      ("CapHeight", "y")},
                  str(unnamed[1])[:300] if unnamed else "None")
            # JSON entry carries the candidate form as-is.
            catalog = truesharp._catalog()
            entry = truesharp._diag_entry(
                catalog, "TH004", "error", band_note=amb[1])
            check("JSON selector_band candidate form",
                  entry["selector_band"]["ambiguous"] is True
                  and len(entry["selector_band"]["candidates"])
                  == 2)
            # Text cap: many x-height glyphs, CapHeight out of
            # band for each; JSON keeps every candidate.
            many = "".join(
                f'glyph("{g}") {{ CapHeight.AlignToGrid(); }}'
                for g in "acemnorsuvwxz")
            capped = truesharp._band_diagnostic_fallback(
                many, "セレクタ未定義: CapHeight", "modify",
                None, str(DEJAVU), None)
            check("candidate text capped at ten, JSON complete",
                  capped is not None
                  and capped[1]["candidate_count"] == 13
                  and len(capped[1]["candidates"]) == 13
                  and capped[0].count("\n    - glyph") == 10
                  and "他3件" in capped[0],
                  str(capped[1]["candidate_count"])
                  if capped else "None")
            # Band-nonempty / non-band TH004 stays silent.
            inband = 'glyph("H") { CapHeight.AlignToGrid(); }'
            check("band-nonempty TH004 gains no band note",
                  truesharp._band_diagnostic_fallback(
                      inband, "セレクタ未定義: CapHeight",
                      "modify", None, str(DEJAVU), None) is None)
            vp = ('glyph("x") { VerticalPair.Leftmost.'
                  'AlignToGrid(); Baseline.AlignToGrid(); }')
            check("VerticalPair TH004 gains no band note",
                  truesharp._band_diagnostic_fallback(
                      vp, "セレクタ未定義: VerticalPair",
                      "modify", None, str(DEJAVU), None) is None)

        # --- TH002 classification unchanged (decision pending) ---
        shiftx = src("shiftx.tsharp",
                     'glyph("H") { Baseline.ShiftX(0.5.px); }\n')
        rc, stdout, err = run(["--no-config", shiftx, "--check"])
        check("Baseline.ShiftX alone stays TH002 with note",
              rc == 1 and "TH002" in err and "注記:" in err,
              err.strip()[-200:])
        anchored = src(
            "shiftx-anchored.tsharp",
            'glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
            'Baseline.AlignToGrid(); '
            'Baseline.ShiftX(0.5.px); }\n')
        rc, stdout, err = run(
            ["--no-config", anchored, "--check"])
        check("Baseline.ShiftX with Y anchor still compiles",
              rc == 0 and err == "", (stdout + err).strip()[:160])
        bar = src("bar-shiftx.tsharp",
                  'glyph("H") { HorizontalBar.Middle.'
                  'ShiftX(0.5.px); }\n')
        rc, stdout, err = run(["--no-config", bar, "--check"])
        check("HorizontalBar.Middle.ShiftX stays TH014",
              rc == 1 and "TH014" in err, err.strip()[-200:])
        space = src("space.tsharp",
                    'glyph("space") { compute '
                    '{ var x: int = 1; } }\n')
        rc, stdout, err = run(["--no-config", space, "--check"])
        check("standalone space compute stays TH002",
              rc == 1 and "TH002" in err
              and "プレースホルダ" in err,
              err.strip()[-200:])
        if DEJAVU.is_file():
            rc, stdout, err = run(
                ["--no-config", space, "--input-font",
                 str(DEJAVU), "--check"])
            check("Modify space compute stays TH069",
                  rc == 1 and "TH069" in err,
                  err.strip()[-200:])
        ignored = src(
            "space-ignored.tsharp",
            'unsafe(IgnoreDof) glyph("space") { compute '
            '{ var x: int = 1; } }\n')
        rc, stdout, err = run(
            ["--no-config", ignored, "--check"])
        check("unsafe(IgnoreDof) space compute compiles",
              rc == 0, (stdout + err).strip()[:200])

        # --- normal-input bytes pinned ---
        for label, args, sha in (
                ("hello", ["--no-config", hello],
                 "9d2643200f39f2b7"),
                ("standalone-H",
                 ["--no-config",
                  str(ROOT / "examples" / "standalone-H.tsharp"),
                  "--outline-json",
                  str(ROOT / "examples" / "outline-H.json")],
                 "ef754e1d799e2955"),
                ("round-O",
                 ["--no-config",
                  str(ROOT / "examples" / "round-O.tsharp"),
                  "--outline-json",
                  str(ROOT / "examples" / "outline-O.json")],
                 "8ea12a48e08f7e1c")):
            out = tmp / f"{label}.ttf"
            rc, stdout, err = run(args + ["-o", str(out)])
            check(f"normal {label} bytes pinned, no warning",
                  rc == 0 and err == ""
                  and hashlib.sha256(
                      out.read_bytes()).hexdigest().startswith(
                          sha),
                  err.strip()[:160])
        if DEJAVU.is_file():
            out = tmp / "hint-H.ttf"
            rc, stdout, err = run(
                ["--no-config", hint_h, "--input-font",
                 str(DEJAVU), "-o", str(out)])
            check("normal Modify hint-H bytes pinned",
                  rc == 0 and err == ""
                  and hashlib.sha256(
                      out.read_bytes()).hexdigest().startswith(
                          "a44655de8212ebc8"),
                  err.strip()[:160])

        # --- docs sync ---
        faq = (ROOT / "docs" / "faq.md").read_text(
            encoding="utf-8")
        cli_ref = (ROOT / "docs" / "cli-reference.md").read_text(
            encoding="utf-8")
        check("docs faq inert CLI flags / TH004 candidates",
              "--auto-remove-referencing-glyphs" in faq
              and "selector_band.candidates" in faq
              and "ambiguous" in faq)
        check("docs cli-reference inert flags / candidates",
              "効いていない設定・オプション" in cli_ref
              and "candidate_count" in cli_ref
              and "候補ごとの実測を一覧" in cli_ref)

    passed = sum(1 for _, ok in RESULTS if ok)
    print(f"test_compiler134_handoff_b: "
          f"{passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
