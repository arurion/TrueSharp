#!/usr/bin/env python3
"""compiler133 system D: handoff processing / CLI usability
(beta2 maintenance).

The compiler132 handoffs this pins (no diagnostic code,
semantics, exit-code, or generated-byte change anywhere):

- Empty / comment-only / prep-only sources succeed with a
  CLI warning (stderr text, JSON summary["warnings"]) that
  no glyph(...) is declared; a Modify run targeted purely
  by [[modify.glyphs]] config entries stays silent.
- Baseline.ShiftX / CapHeight.ShiftX TH002 gains a note
  (text 注記 line, JSON diagnostics[].cli_note) explaining
  ShiftX is an X displacement, not a Y anchor -- hence
  TH002, not the axis-mismatch TH014.  With a Y anchor the
  same ShiftX still compiles (the reason it is not TH014).
- Standalone glyph("space") { compute { ... } } TH002
  gains a note explaining the placeholder contour makes it
  TH002, not the empty-glyph TH069 the same source gets in
  Modify / with an explicit "contours": [] outline item.
- A positionless Modify TH004 naming Baseline/CapHeight
  gains the measured selector_band note when exactly one
  band-empty candidate exists (unit-level: the
  generation-stage shape is not reachable from a plain CLI
  source on demand).  The ambiguous case originally stayed
  silent; compiler134 lists the candidates instead, and
  the checks below follow that.
- .woff/.woff2/.ttc/.otc output names warn like .otf
  (bytes and exit 0 unchanged, --check silent).
- [modify] config settings under an explicit standalone
  profile warn as inert; under auto they stay silent
  (shared-config acceptance pinned by compiler125/126).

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

        # --- no glyph declaration: warn, exit 0, bytes same ---
        for label, text, sha in (
                ("empty", "", "424574b733d9d902"),
                ("comment-only", "// nothing here\n",
                 "424574b733d9d902"),
                ("prep-only", "prep { var x: int = 1; }\n",
                 "1ea1affd8dc2a8da")):
            p = src(f"{label}.tsharp", text)
            out = tmp / f"{label}.ttf"
            rc, stdout, err = run(["--no-config", p, "-o", str(out)])
            check(f"no-glyph {label} warns, exit 0, bytes pinned",
                  rc == 0 and "warning: source declares no "
                  "glyph(...)" in err
                  and hashlib.sha256(
                      out.read_bytes()).hexdigest().startswith(sha),
                  err.strip()[:200])
            rc, stdout, err = run(["--no-config", "--format", "json",
                                   p, "--check"])
            doc = json.loads(stdout) if stdout.strip() else {}
            check(f"no-glyph {label} JSON warnings, no diagnostic",
                  rc == 0 and doc.get("diagnostics") == []
                  and any("no glyph(...)" in w
                          for w in doc.get("warnings") or []),
                  str(doc.get("warnings"))[:200])
        rc, stdout, err = run(["--no-config", "-q",
                               src("empty-q.tsharp", ""), "--check"])
        check("no-glyph warning survives --quiet",
              rc == 0 and stdout == "" and "warning:" in err,
              err.strip()[:160])
        rc, stdout, err = run(["--no-config", hello, "--check"])
        check("normal source gains no warning",
              rc == 0 and err == "" and "warning" not in stdout,
              (stdout + err).strip()[:160])
        if DEJAVU.is_file():
            rc, stdout, err = run(
                ["--no-config", src("empty-mod.tsharp", ""),
                 "--input-font", str(DEJAVU), "--check"])
            check("no-glyph Modify warns too",
                  rc == 0 and "warning: source declares no "
                  "glyph(...)" in err, err.strip()[:200])
            # Targets purely from [[modify.glyphs]]: intentional.
            cfg = tmp / "targets.toml"
            cfg.write_text(
                f'[modify]\ninput = "{DEJAVU}"\n'
                '[[modify.glyphs]]\nname = "H"\n',
                encoding="utf-8")
            rc, stdout, err = run(
                ["--config", str(cfg),
                 src("empty-targets.tsharp", ""), "--check"])
            check("config-target-only Modify stays silent",
                  rc == 0 and "warning:" not in err,
                  (stdout + err).strip()[:200])

        # --- Baseline/CapHeight ShiftX: TH002 + axis note ---
        for selector in ("Baseline", "CapHeight"):
            p = src(f"shiftx-{selector}.tsharp",
                    f'glyph("H") {{ {selector}.ShiftX(0.5.px); }}\n')
            rc, stdout, err = run(["--no-config", p, "--check"])
            check(f"{selector}.ShiftX TH002 with axis note",
                  rc == 1 and "TH002" in err and "TH014" in err
                  and f"注記: {selector} は水平辺（Y軸）" in err
                  and "Y軸アンカーにはなりません" in err,
                  err.strip()[-300:])
            rc, stdout, err = run(["--no-config", "--format", "json",
                                   p, "--check"])
            doc = json.loads(stdout) if stdout.strip() else {}
            diag = (doc.get("diagnostics") or [{}])[0]
            check(f"{selector}.ShiftX JSON cli_note, code TH002",
                  rc == 1 and diag.get("code") == "TH002"
                  and "ShiftX" in diag.get("cli_note", ""),
                  str(diag)[:240])
        alias = src("shiftx-alias.tsharp",
                    'glyph("H") { VerticalPair.Leftmost.'
                    'AlignToGrid(); val b = Baseline; '
                    'b.ShiftX(0.5.px); }\n')
        rc, stdout, err = run(["--no-config", alias, "--check"])
        check("alias b.ShiftX TH002 with axis note",
              rc == 1 and "注記: Baseline は水平辺" in err,
              err.strip()[-240:])
        anchored = src("shiftx-anchored.tsharp",
                       'glyph("H") { VerticalPair.Leftmost.'
                       'AlignToGrid(); Baseline.AlignToGrid(); '
                       'Baseline.ShiftX(0.5.px); }\n')
        rc, stdout, err = run(["--no-config", anchored, "--check"])
        check("Baseline.ShiftX with Y anchor still compiles",
              rc == 0 and err == "", (stdout + err).strip()[:200])
        if DEJAVU.is_file():
            p = src("shiftx-mod.tsharp",
                    'glyph("H") { VerticalPair.Leftmost.'
                    'AlignToGrid(); Baseline.ShiftX(0.5.px); }\n')
            rc, stdout, err = run(
                ["--no-config", p, "--input-font", str(DEJAVU),
                 "--check"])
            check("Modify Baseline.ShiftX TH002 with axis note",
                  rc == 1 and "TH002" in err
                  and "注記: Baseline は水平辺" in err,
                  err.strip()[-240:])

        # --- space compute: TH002 placeholder note vs TH069 ---
        space = src("space-compute.tsharp",
                    'glyph("space") { compute { var x: int = 1; } }\n')
        rc, stdout, err = run(["--no-config", space, "--check"])
        check("standalone space compute TH002 placeholder note",
              rc == 1 and "TH002" in err
              and "プレースホルダ輪郭" in err and "TH069" in err
              and '"contours": []' in err,
              err.strip()[-320:])
        rc, stdout, err = run(["--no-config", "--format", "json",
                               space, "--check"])
        doc = json.loads(stdout) if stdout.strip() else {}
        diag = (doc.get("diagnostics") or [{}])[0]
        check("standalone space compute JSON cli_note",
              rc == 1 and diag.get("code") == "TH002"
              and "プレースホルダ" in diag.get("cli_note", ""),
              str(diag)[:240])
        outline = tmp / "space.json"
        outline.write_text(json.dumps(
            {"unitsPerEm": 2048,
             "glyphs": {"space": {"contours": []}}}),
            encoding="utf-8")
        rc, stdout, err = run(["--no-config", space,
                               "--outline-json", str(outline),
                               "--check"])
        check("space compute with empty outline is TH069",
              rc == 1 and "TH069" in err and "注記:" not in err,
              err.strip()[:240])
        if DEJAVU.is_file():
            rc, stdout, err = run(
                ["--no-config", space, "--input-font", str(DEJAVU),
                 "--check"])
            check("Modify space compute is TH069, no note",
                  rc == 1 and "TH069" in err and "注記:" not in err,
                  err.strip()[:240])
        empty_glyph = src("space-empty.tsharp",
                          'glyph("space") {}\n')
        rc, stdout, err = run(["--no-config", empty_glyph,
                               "--check"])
        check("standalone empty space TH002 placeholder note",
              rc == 1 and "TH002" in err
              and "プレースホルダ輪郭" in err,
              err.strip()[-240:])
        # A TH002 with real geometric ops gains no note.
        partial = src("partial.tsharp",
                      'glyph("H") { Baseline.AlignToGrid(); }\n')
        rc, stdout, err = run(["--no-config", partial, "--check"])
        check("ordinary TH002 gains no cli note",
              rc == 1 and "TH002" in err and "注記:" not in err,
              err.strip()[-240:])

        # --- positionless TH004 band fallback (unit) ---
        sys.path.insert(0, str(ROOT))
        import truesharp
        if DEJAVU.is_file():
            one = ('glyph("x") { Baseline.AlignToGrid(); '
                   'CapHeight.AlignToGrid(); }')
            band = truesharp._band_diagnostic_fallback(
                one, "セレクタ未定義: CapHeight", "modify", None,
                str(DEJAVU), None)
            check("positionless TH004 gains measured band",
                  band is not None
                  and band[1]["selector"] == "CapHeight"
                  and band[1]["glyph"] == "x"
                  and "CapHeight 帯域は y=1493±20" in band[0],
                  str(band)[:240])
            two = one + (' glyph("y") { Baseline.AlignToGrid(); '
                         'CapHeight.AlignToGrid(); }')
            # compiler134 supersedes the silence pinned here
            # originally: several candidates are now listed as
            # labelled candidates with their measurements.
            amb = truesharp._band_diagnostic_fallback(
                two, "セレクタ未定義: CapHeight", "modify",
                None, str(DEJAVU), None)
            check("ambiguous positionless TH004 lists candidates",
                  amb is not None
                  and amb[1].get("ambiguous") is True
                  and amb[1].get("candidate_count") == 2
                  and [c["glyph"] for c in amb[1]["candidates"]]
                  == ["x", "y"]
                  and "断定ではありません" in amb[0])
            unnamed = truesharp._band_diagnostic_fallback(
                two, "セレクタ未定義", "modify", None,
                str(DEJAVU), None)
            check("unnamed-selector TH004 lists all candidates",
                  unnamed is not None
                  and unnamed[1].get("candidate_count") == 3)
            vp = ('glyph("x") { VerticalPair.Leftmost.'
                  'AlignToGrid(); Baseline.AlignToGrid(); }')
            check("VerticalPair TH004 gains no band note",
                  truesharp._band_diagnostic_fallback(
                      vp, "セレクタ未定義: VerticalPair", "modify",
                      None, str(DEJAVU), None) is None)

        # --- container-extension output warnings ---
        ttf_out = tmp / "hello.ttf"
        rc, stdout, err = run(["--no-config", hello,
                               "-o", str(ttf_out)])
        check("hello bytes pinned, no warning",
              rc == 0 and err == ""
              and hashlib.sha256(
                  ttf_out.read_bytes()).hexdigest().startswith(
                      "9d2643200f39f2b7"),
              err.strip()[:160])
        for ext, implied in (("woff", "WOFF container"),
                             ("woff2", "WOFF2 container"),
                             ("ttc", "TrueType Collection"),
                             ("otc", "OpenType Collection"),
                             ("OTF", "CFF-flavoured OpenType")):
            out = tmp / f"hello.{ext}"
            rc, stdout, err = run(["--no-config", hello,
                                   "-o", str(out)])
            check(f".{ext} output warns, exit 0, bytes identical",
                  rc == 0 and "warning:" in err and implied in err
                  and out.read_bytes() == ttf_out.read_bytes(),
                  err.strip()[:200])
        rc, stdout, err = run(["--no-config", "--format", "json",
                               hello, "-o", str(tmp / "h.woff2")])
        doc = json.loads(stdout) if stdout.strip() else {}
        check("woff2 JSON output_warning + warnings, no code",
              rc == 0 and "WOFF2" in doc.get("output_warning", "")
              and doc.get("warnings") == [doc["output_warning"]]
              and doc.get("diagnostics") == [],
              str(doc.get("warnings"))[:200])
        rc, stdout, err = run(["--no-config", "--check", hello,
                               "-o", str(tmp / "nope.woff2")])
        check("woff2 --check writes nothing, stays silent",
              rc == 0 and err == ""
              and not (tmp / "nope.woff2").exists(),
              (stdout + err).strip()[:160])

        # --- inert [modify] config under explicit standalone ---
        cfg = tmp / "inert.toml"
        cfg.write_text(
            '[modify]\ninput = "in.ttf"\nmode = "replace"\n'
            'selector_band = 5\n', encoding="utf-8")
        rc, stdout, err = run(["--config", str(cfg),
                               "--profile", "standalone",
                               hello, "--check"])
        check("explicit standalone + [modify] warns inert keys",
              rc == 0 and "warning: config setting(s) "
              "modify.input, modify.mode, modify.selector_band "
              "have no effect" in err, err.strip()[:240])
        rc, stdout, err = run(["--config", str(cfg),
                               "--profile", "standalone",
                               "--format", "json", hello, "--check"])
        doc = json.loads(stdout) if stdout.strip() else {}
        check("inert config JSON warnings, profile standalone",
              rc == 0 and doc.get("profile") == "standalone"
              and any("have no effect" in w
                      for w in doc.get("warnings") or []),
              str(doc.get("warnings"))[:200])
        cfg2 = tmp / "inert2.toml"
        cfg2.write_text(
            'profile = "standalone"\n[modify]\n'
            'input = "in.ttf"\n', encoding="utf-8")
        rc, stdout, err = run(["--config", str(cfg2), hello,
                               "--check"])
        check("config profile=standalone + [modify] warns",
              rc == 0 and "modify.input have no effect" in err,
              err.strip()[:200])
        # Auto profile: shared-config silence is pinned
        # (compiler125/126); [modify] without input must not warn.
        cfg3 = tmp / "shared.toml"
        cfg3.write_text('[modify]\nselector_band = 5\n'
                        '[[modify.glyphs]]\ngid = 36\n',
                        encoding="utf-8")
        rc, stdout, err = run(["--config", str(cfg3), hello,
                               "--check"])
        check("auto standalone + [modify] stays silent",
              rc == 0 and err == "", (stdout + err).strip()[:200])
        rc, stdout, err = run(["--config", str(cfg),
                               "--profile", "standalone", "-q",
                               hello, "--check"])
        check("inert warning survives --quiet",
              rc == 0 and stdout == "" and "warning:" in err,
              err.strip()[:160])

        # --- docs sync ---
        faq = (ROOT / "docs" / "faq.md").read_text(encoding="utf-8")
        cli_ref = (ROOT / "docs" / "cli-reference.md").read_text(
            encoding="utf-8")
        check("docs faq warnings/shiftx/space-compute/ext",
              "warnings" in faq and "ShiftX" in faq
              and "TH069" in faq and ".woff2" in faq
              and "cli_note" in faq)
        check("docs cli-reference warnings/cli_note/ext",
              "warnings" in cli_ref and "cli_note" in cli_ref
              and ".woff2" in cli_ref and ".ttc" in cli_ref)

    passed = sum(1 for _, ok in RESULTS if ok)
    print(f"test_compiler133_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
