#!/usr/bin/env python3
"""compiler146 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- CLI argument slips beyond compiler145 name the fix:
  --optimize/--subset/--upem/--family/--name (settings this
  CLI does not have, bare text before), --output-font (was
  mis-suggested as --input-font), --no-write (was
  mis-suggested as --no-quiet), --text/--emit/--in-place,
  mode values as flags (--keep/--append/--replace), -l,
  the ambiguous --outline (which input takes JSON, which a
  font), --profile new-font/from-scratch/existing/
  existing-font, --format pretty-json, --format pretty
  (ambiguous, both forms named), and --selector-band with
  a pt unit (named as the config side already did) or an
  em unit (unit named, number not suggested).  Unrelated
  slips keep the stock message (--bogus, --format yaml).
- Config TOML slips: the absent settings force/overwrite/
  watch/jobs/optimize/subset/config_file/upem/
  units_per_em/family/name/in_place/references at both
  levels (bare allowed-list text before), no_write,
  keep/append/replace, standalone/text as boolean keys
  (the [standalone] table header keeps its compiler142
  message), profile new-font/existing, format
  pretty/pretty-json, and a quoted em selector_band.
- Outline JSON slips: dx/dy deltas and cx/cy control
  points in place of x/y (edit distance suggested the
  rename to x/y, silently moving the point; the
  suggestion is suppressed and the conversion named),
  left/top box edges, an array vertex [x, y, 2],
  onCurve "enabled"/"disabled", coordinate strings
  "10em" (unit named, number not suggested) and
  "10 units", item name/unicode/anchors/kerning fields,
  and a {"segments": [...]} / {"path": [...]} contour
  wrapper.  Codes stay TH070.
- Performance, result unchanged: _caret_line takes a C
  fast path for a tab-free ASCII prefix (every character
  is one cell; the per-character unicodedata walk is
  kept for tabs/combining/wide characters), and
  _similar_path_hint prefilters directory entries by the
  length window a 0.8 ratio requires before difflib.
  Equivalence with the original algorithms is pinned
  below; measured values are in the compiler146
  system-D report, this suite pins behavior, not
  timings.  (A single-pass _reference_counts was tried
  and reverted: it measured no faster.)

Counts here are this suite only; not added to acceptance 31.
Not a GA/freeze/completion/performance-guarantee declaration.
"""
from __future__ import annotations
import difflib
import hashlib
import json
import random
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
DEJAVU = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, cwd=None):
    r = subprocess.run(CLI + args, capture_output=True, text=True,
                       cwd=cwd or ROOT)
    return r.returncode, r.stdout, r.stderr


def reference_caret(text, col):
    """The pre-compiler146 _caret_line, verbatim."""
    width = 2
    for ch in text[:max(col - 1, 0)]:
        if ch == "\t":
            width += 8 - (width % 8)
        elif unicodedata.combining(ch):
            pass
        elif unicodedata.east_asian_width(ch) in ("W", "F"):
            width += 2
        else:
            width += 1
    return " " * width + "^"


def main():
    sys.path.insert(0, str(ROOT))
    import cli_config
    import outline_input
    import truesharp

    hello = str(ROOT / "examples" / "hello.tsharp")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        # --- CLI hints -------------------------------------
        cli_cases = [
            (["--optimize"], "there is no --optimize option",
             None),
            (["--subset"], "there is no --subset option",
             None),
            (["--output-font", "x.ttf"],
             "the output option is -o/--output",
             "--input-font"),
            (["--text"], "write --format text", None),
            (["--no-write"],
             "the validate-only flag is --check",
             "--no-quiet"),
            (["--emit", "x"],
             "the output option is -o/--output", None),
            (["--in-place"], "there is no in-place flag",
             None),
            (["--keep"], "the mode option is --mode "
             "keep-append", None),
            (["--append"], "the mode option is --mode "
             "keep-append", None),
            (["--replace"], "the mode option is --mode "
             "replace", None),
            (["--upem", "2048"], "Standalone unitsPerEm is "
             "fixed at 2048", None),
            (["--units-per-em", "2048"],
             "Standalone unitsPerEm is fixed at 2048",
             None),
            (["--family", "X"], "there is no family option",
             None),
            (["--name", "X"], "there is no name option",
             None),
            (["-l"], "--list-references lists", None),
            (["--outline", "x.json"],
             "--outline-json takes canonical outline JSON",
             None),
            (["--profile", "new-font"],
             "did you mean 'standalone'?", None),
            (["--profile", "from-scratch"],
             "did you mean 'standalone'?", None),
            (["--profile", "existing"],
             "did you mean 'modify'?", None),
            (["--profile", "existing-font"],
             "did you mean 'modify'?", None),
            (["--format", "pretty"],
             "there is no pretty format", None),
            (["--format", "pretty-json"],
             "did you mean 'json'?", None),
            (["--selector-band", "20pt"],
             "write 20 without the unit", None),
            (["--selector-band", "20em"],
             "not em -- give an integer or 'none'", None),
        ]
        for args, want, unwanted in cli_cases:
            rc, _out, err = run(["--no-config", hello] + args)
            last = err.strip().splitlines()[-1] if err.strip() \
                else ""
            check(f"cli {' '.join(args)}",
                  rc == 2 and want in last
                  and (unwanted is None or unwanted not in last),
                  last)
        for args, suffix in (
                (["--bogus"],
                 "unrecognized arguments: --bogus"),
                (["--format", "yaml"],
                 "invalid choice: 'yaml' (choose from "
                 "'text', 'json')")):
            rc, _out, err = run(["--no-config", hello] + args)
            check(f"cli plain {' '.join(args)}",
                  rc == 2 and err.strip().splitlines()[-1]
                  .endswith(suffix),
                  err.strip().splitlines()[-1] if err.strip()
                  else "")

        # --- config hints ----------------------------------
        cfg = tmp / "truesharp.toml"

        def cfg_error(text):
            cfg.write_text(text, encoding="utf-8")
            try:
                cli_config.load(cfg)
            except cli_config.ConfigError as e:
                return str(e)
            return ""

        cfg_cases = [
            ('force = true\n',
             "there is no force setting", None),
            ('overwrite = true\n',
             "there is no overwrite setting", None),
            ('watch = true\n',
             "there is no watch setting", None),
            ('jobs = 4\n', "there is no jobs setting", None),
            ('optimize = true\n',
             "there is no optimize setting", None),
            ('subset = true\n',
             "there is no subset setting", None),
            ('config_file = "x.toml"\n',
             "chosen with --config PATH", None),
            ('upem = 2048\n', "fixed at 2048", None),
            ('units_per_em = 2048\n', "fixed at 2048", None),
            ('family = "X"\n',
             "there is no family setting", None),
            ('name = "X"\n',
             "there is no name setting", None),
            ('in_place = true\n',
             "there is no in-place setting", None),
            ('references = true\n',
             "--list-references is a CLI flag", None),
            ('no_write = true\n',
             "the validate-only setting is 'check'", None),
            ('keep = true\n', 'mode = "keep-append"', None),
            ('append = true\n', 'mode = "keep-append"',
             None),
            ('replace = true\n', 'mode = "replace"', None),
            ('standalone = true\n',
             'profile = "standalone"', None),
            ('text = true\n', 'format = "text"', None),
            ('[standalone]\noutput = "x"\n',
             "top-level settings are written without a "
             "table header", None),
            ('[modify]\nforce = true\n',
             "unknown key 'modify.force'; there is no "
             "force setting", None),
            ('[modify]\nsubset = true\n',
             "there is no subset setting", None),
            ('[modify]\nupem = 2048\n', "fixed at 2048",
             None),
            ('[modify]\nkeep = true\n',
             'the mode key is mode = "keep-append"', None),
            ('[modify]\nno_write = true\n',
             "'check' at top level", None),
            ('profile = "new-font"\n',
             "synthesizing a new font is 'standalone'",
             None),
            ('profile = "from-scratch"\n',
             "synthesizing a new font is 'standalone'",
             None),
            ('profile = "existing"\n',
             "hinting an existing font is 'modify'", None),
            ('profile = "existing-font"\n',
             "hinting an existing font is 'modify'", None),
            ('format = "pretty"\n',
             "there is no pretty format", None),
            ('format = "pretty-json"\n',
             "did you mean 'json'", None),
            ('[modify]\nselector_band = "20em"\n',
             "not em", None),
        ]
        for text, want, unwanted in cfg_cases:
            msg = cfg_error(text)
            check(f"config {text.strip()!r}",
                  want in msg
                  and (unwanted is None or unwanted not in msg),
                  msg[-160:])
        check("config bogus plain",
              "unknown key 'bogus'; allowed:" in
              cfg_error("bogus = 1\n"))

        # --- outline hints ---------------------------------
        outline = tmp / "o.json"

        def outline_error(obj):
            outline.write_text(json.dumps(obj),
                               encoding="utf-8")
            try:
                outline_input.load_outline_json(outline)
            except outline_input.OutlineError as e:
                return e.code, str(e)
            return None, ""

        def glyph(vertex):
            return {"unitsPerEm": 2048, "glyphs": {"H": {
                "contours": [[vertex]]}}}

        def item(extra):
            return {"unitsPerEm": 2048, "glyphs": {"H": {
                "contours": [], **extra}}}

        outline_cases = [
            (glyph({"dx": 1, "dy": 2, "onCurve": True}),
             "x/y are absolute coordinates, not dx/dy "
             "deltas"),
            (glyph({"cx": 1, "cy": 2, "onCurve": True}),
             "cx/cy name a control point"),
            (glyph({"left": 0, "top": 0, "onCurve": True}),
             "not left/top box edges"),
            (glyph([10, 20, 2]),
             "the third element 2 is not true/false"),
            (glyph([10, 20, -1]),
             "the third element -1 is not true/false"),
            (glyph({"x": 0, "y": 0, "onCurve": "enabled"}),
             "write true without quotes"),
            (glyph({"x": 0, "y": 0,
                    "onCurve": "disabled"}),
             "write false without quotes"),
            (glyph({"x": "10em", "y": 0, "onCurve": True}),
             "coordinates are whole funits, not em"),
            (glyph({"x": "10 units", "y": 0,
                    "onCurve": True}),
             "write 10 without the unit or quotes"),
            (item({"name": "H"}),
             "the glyph name is the item's key"),
            (item({"unicode": 72}),
             "unicode/anchors/kerning are not part of "
             "outline JSON"),
            (item({"anchors": []}),
             "unicode/anchors/kerning are not part of "
             "outline JSON"),
            ({"unitsPerEm": 2048, "glyphs": {"H": {
                "contours": [{"segments": [
                    {"x": 0, "y": 0, "onCurve": True}]}]}}},
             "drop the 'segments' wrapper"),
            ({"unitsPerEm": 2048, "glyphs": {"H": {
                "contours": [{"path": [
                    {"x": 0, "y": 0, "onCurve": True}]}]}}},
             "drop the 'path' wrapper"),
        ]
        for obj, want in outline_cases:
            code, msg = outline_error(obj)
            check(f"outline {want[:40]}",
                  code == "TH070" and want in msg
                  and "did you mean 'x'" not in msg
                  and "did you mean 'y'" not in msg,
                  msg[-160:])
        code, msg = outline_error(
            glyph({"x": 0, "y": 0, "onCurve": "wobbly"}))
        check("outline unknown onCurve plain",
              code == "TH070" and "without quotes" not in msg,
              msg[-160:])

        # --- _caret_line equivalence -----------------------
        texts = ["", "x", "glyph(\"A\") {", "x" * 5000,
                 "\tindented", "a\tb\tc", "あいうえお",
                 "éclair", "ＡＢＣ", "aあb\tćd",
                 "\x00\x01\x7f", "  spaces  "]
        total = mismatches = 0
        for text in texts:
            for col in range(-2, len(text) + 4):
                total += 1
                if truesharp._caret_line(text, col) != \
                        reference_caret(text, col):
                    mismatches += 1
        rng = random.Random(146000)
        alphabet = "ab \tあＡ́xyz{}();"
        for _ in range(2000):
            text = "".join(rng.choice(alphabet)
                           for _ in range(rng.randrange(0, 40)))
            col = rng.randrange(-2, 45)
            total += 1
            if truesharp._caret_line(text, col) != \
                    reference_caret(text, col):
                mismatches += 1
        check(f"caret equivalence {total} cases",
              mismatches == 0, f"mismatches={mismatches}")

        # --- _similar_path_hint equivalence ----------------
        entries = ["hello.tsharp", "DejaVuSans.ttf",
                   "a.ttf", "ab.ttf", "longer-name-here.tsharp"]
        rng = random.Random(146001)
        while len(entries) < 400:
            entries.append(
                "".join(rng.choice("abcdefghij-_")
                        for _ in range(rng.randrange(1, 30)))
                + rng.choice([".ttf", ".tsharp", ".json", ""]))
        entries = list(dict.fromkeys(entries))
        for name in entries:
            (tmp / name).touch()
        total = mismatches = 0
        probes = ["hello.tshrp", "DejaVuSans.tff", "a.tff",
                  "zzzz.tsharp", "x", "ab", "hello.tsharp",
                  "longer-name-here.tshrp"]
        probes += ["".join(rng.choice("abcdefghij-_")
                           for _ in range(rng.randrange(1, 30)))
                   + ".ttf" for _ in range(60)]
        for probe in probes:
            total += 1
            got = truesharp._similar_path_hint(
                str(tmp / probe))
            if probe in entries:
                want = ""
            else:
                close = difflib.get_close_matches(
                    probe, entries, n=1, cutoff=0.8)
                want = (f" (did you mean "
                        f"{str(tmp / close[0])!r}?)"
                        if close else "")
            if got != want:
                mismatches += 1
        check(f"similar-path equivalence {total} cases",
              mismatches == 0, f"mismatches={mismatches}")

        # --- normal-input bytes pinned ----------------------
        anchors = [
            ("hello", ["--no-config", hello],
             "9d2643200f39f2b7356ff70b84173395e4befa2e69bff87dfb8"
             "edf9a2f4a2004"),
            ("standalone-H",
             ["--no-config",
              str(ROOT / "examples" / "standalone-H.tsharp"),
              "--outline-json",
              str(ROOT / "examples" / "outline-H.json")],
             "ef754e1d799e29557ad5e9a65be64b9f579431557cda9c96bf"
             "381f0759f08e0c"),
        ]
        if DEJAVU.is_file():
            anchors.append(
                ("modify hint-H",
                 ["--no-config",
                  str(ROOT / "examples" / "hint-H.tsharp"),
                  "--input-font", str(DEJAVU)],
                 "a44655de8212ebc828373a292d1b7892f679649248b79b"
                 "774a2f53856833b55c"))
        for label, args, digest in anchors:
            out_path = tmp / f"{label}.ttf"
            rc, _out, err = run(args + ["-o", str(out_path)])
            ok = rc == 0 and err == "" and out_path.is_file() \
                and hashlib.sha256(
                    out_path.read_bytes()).hexdigest() == digest
            check(f"bytes pinned {label}", ok,
                  err.strip()[-200:])
        s = tmp / "empty.tsharp"
        s.write_text("", encoding="utf-8")
        out_path = tmp / "empty.ttf"
        rc, _out, _err = run(["--no-config", str(s),
                              "-o", str(out_path)])
        check("bytes pinned empty",
              rc == 0 and out_path.is_file()
              and hashlib.sha256(out_path.read_bytes())
              .hexdigest()
              == "424574b733d9d902fe6e1ee1fb0163e4809724e6"
                 "a09805abd4f5a2eddf54907f")

    passed = sum(1 for _, ok in RESULTS if ok)
    print(f"test_compiler146_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
