#!/usr/bin/env python3
"""compiler145 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- CLI argument slips beyond compiler144 name the fix:
  profile names as flags (--standalone/--modify, the latter
  was mis-suggested as --mode), --modify-mode, --hint,
  --output-format/--input-format (the latter was
  mis-suggested as --input-font), --validate-only/--verify
  (was mis-suggested as --version), --usage/--examples/
  --man, --font-file (was mis-suggested as --profile),
  --band-width, --glyph, --encoding/--locale/--lang/
  --timeout (settings this CLI does not have), --mode
  merge, --selector-band with a spaced 'none', a percentage,
  or a 'units' suffix, and short -i/-n/-?.  Unrelated slips
  keep the stock message (--bogus, --format yaml,
  --selector-band twenty).
- Config TOML slips: band/selector, targets/target_glyphs,
  validate_only, log_level, font_input (top level was
  mis-suggested as 'output'), remove_glyphs (was
  mis-suggested as 'glyphs'), mode/components merge,
  one-letter boolean strings, and quoted binary/octal/
  percentage selector_band values.
- Outline JSON slips: a pos/point/coords [x, y] pair in
  place of x/y fields, a {"points": [...]} contour wrapper,
  a components item, array vertices [x, y, "true"] and
  [x, y, null], binary/octal/percentage coordinate strings,
  and onCurve "t"/"f"/"y"/"n".  Codes stay TH070.
- Performance, result unchanged: _glyph_name_suggestions
  precomputes each name's digit-stripped form, digit
  presence, length, and character counts once, and derives
  difflib's quick_ratio bound from the counts exactly
  (matches = sum of per-character minima), so pairs failing
  the bound never construct a SequenceMatcher and no pair
  re-runs the digit-strip regex.  Equivalence with the
  original algorithm is pinned over randomized name pools
  (ties, digits, separators, case, duplicates); measured
  values are in the compiler145 system-D report, this suite
  pins behavior, not timings.

Counts here are this suite only; not added to acceptance 31.
Not a GA/freeze/completion/performance-guarantee declaration.
"""
from __future__ import annotations
import difflib
import hashlib
import json
import random
import re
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


def run(args, cwd=None):
    r = subprocess.run(CLI + args, capture_output=True, text=True,
                       cwd=cwd or ROOT)
    return r.returncode, r.stdout, r.stderr


def reference_suggestions(ignored, missing):
    """The pre-compiler145 algorithm, verbatim in behavior."""
    def normalized(name):
        return re.sub(r"[-_. ]", "", name).casefold()

    def score(extra, declared, extra_norm, declared_norm):
        if extra_norm and extra_norm == declared_norm:
            return 2.0, "case-or-separator-only"
        if min(len(extra), len(declared)) < 3:
            return None
        if re.sub(r"\d", "", extra) == \
                re.sub(r"\d", "", declared) and \
                any(ch.isdigit() for ch in extra + declared):
            return None
        if 2 * min(len(extra), len(declared)) < \
                0.8 * (len(extra) + len(declared)):
            return None
        matcher = difflib.SequenceMatcher(None, extra, declared)
        if matcher.real_quick_ratio() < 0.8 or \
                matcher.quick_ratio() < 0.8:
            return None
        ratio = matcher.ratio()
        if ratio < 0.8:
            return None
        return ratio, "similar-spelling"

    ignored = list(dict.fromkeys(ignored))
    missing = list(dict.fromkeys(missing))
    if not ignored or not missing:
        return []
    ignored_norm = {n: normalized(n) for n in ignored}
    missing_norm = {n: normalized(n) for n in missing}
    large = len(ignored) * len(missing) > 10000
    scores = {}
    if large:
        by_norm = {}
        for declared in missing:
            norm = missing_norm[declared]
            if norm:
                by_norm.setdefault(norm, []).append(declared)
        for extra in ignored:
            norm = ignored_norm[extra]
            hits = by_norm.get(norm) if norm else None
            if hits:
                scores[extra] = {
                    d: (2.0, "case-or-separator-only")
                    for d in hits}
    else:
        for extra in ignored:
            row = {}
            for declared in missing:
                paired = score(extra, declared,
                               ignored_norm[extra],
                               missing_norm[declared])
                if paired is not None:
                    row[declared] = paired
            if row:
                scores[extra] = row

    def unique_best(row):
        best = max(v[0] for v in row.values())
        winners = [k for k, v in row.items() if v[0] == best]
        return winners[0] if len(winners) == 1 else None

    rivals = {}
    for extra, row in scores.items():
        for declared, paired in row.items():
            rivals.setdefault(declared, {})[extra] = paired
    suggestions = []
    for extra in ignored:
        row = scores.get(extra)
        if not row:
            continue
        declared = unique_best(row)
        if declared is None:
            continue
        if unique_best(rivals[declared]) != extra:
            continue
        suggestions.append({
            "ignored_glyph": extra,
            "missing_glyph": declared,
            "match": row[declared][1],
        })
    return suggestions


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
            (["--standalone"], "the profile option is "
             "--profile standalone", None),
            (["--modify"], "--profile modify", "--mode?"),
            (["--modify-mode", "replace"],
             "the mode option is --mode", None),
            (["--hint"], "--profile modify with "
             "--input-font", None),
            (["--output-format", "json"],
             "the diagnostic format option is --format",
             None),
            (["--input-format", "json"],
             "there is no --input-format",
             "did you mean --input-font"),
            (["--validate-only"],
             "the validate-only flag is --check", None),
            (["--verify"], "the validate-only flag is "
             "--check", "--version"),
            (["--usage"], "the help flag is --help", None),
            (["--examples"], "--help lists example", None),
            (["--man"], "no man page flag", None),
            (["--font-file", "x.ttf"],
             "name the font input meant", "--profile"),
            (["--band-width", "20"],
             "the selector band option is --selector-band",
             None),
            (["--glyph", "A"], "[[modify.glyphs]]", None),
            (["--encoding", "utf-8"],
             "there is no encoding option", None),
            (["--locale", "ja"], "no locale option", None),
            (["--lang", "ja"], "no language option", None),
            (["--timeout", "5"], "no timeout option", None),
            (["--mode", "merge"],
             "did you mean 'keep-append'?", None),
            (["--selector-band", " none"],
             "write none without spaces", None),
            (["--selector-band", "20%"],
             "not a percentage", None),
            (["--selector-band", "20units"],
             "write 20 without the unit", None),
            (["-i", "x.ttf"],
             "the input font option is --input-font", None),
            (["-n"], "the validate-only flag is --check",
             None),
            (["-?"], "the help flag is -h/--help", None),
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
                 "'text', 'json')"),
                (["--selector-band", "twenty"],
                 "got 'twenty'")):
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
            ('band = 20\n', "'modify.selector_band'", None),
            ('selector = 20\n', "'modify.selector_band'",
             None),
            ('targets = []\n', "[[modify.glyphs]]", None),
            ('target_glyphs = []\n', "[[modify.glyphs]]",
             None),
            ('validate_only = true\n',
             "the validate-only setting is 'check'", None),
            ('log_level = "info"\n',
             "no log-level setting", None),
            ('font_input = "x.ttf"\n',
             "name the font input meant",
             "did you mean 'output'"),
            ('[modify]\nfont_input = "x.ttf"\n',
             "the Modify input font is 'modify.input'",
             None),
            ('[modify]\nremove_glyphs = true\n',
             "auto_remove_referencing_glyphs",
             "did you mean 'glyphs'"),
            ('[modify]\ntargets = []\n',
             "[[modify.glyphs]]", None),
            ('[modify]\nvalidate_only = true\n',
             "'check' at top level", None),
            ('[modify]\nmode = "merge"\n',
             "did you mean 'keep-append'", None),
            ('[modify.components]\nfpgm = "merge"\n',
             "did you mean 'keep-append'", None),
            ('check = "y"\n', "write true without quotes",
             None),
            ('quiet = "n"\n', "write false without quotes",
             None),
            ('verbose = "t"\n', "write true without quotes",
             None),
            ('[modify]\nselector_band = "0b10100"\n',
             "write 20 in decimal", None),
            ('[modify]\nselector_band = "0o24"\n',
             "write 20 in decimal", None),
            ('[modify]\nselector_band = "20%"\n',
             "not a percentage", None),
            ('[modify]\nselector_band = "20units"\n',
             "write 20 without the unit", None),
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

        outline_cases = [
            (glyph({"pos": [10, 20], "onCurve": True}),
             'write {"x": 10, "y": 20, "onCurve": true}'),
            (glyph({"point": [10, 20]}),
             '"onCurve": true/false}'),
            (glyph({"coords": [10, 20], "onCurve": False}),
             '"onCurve": false} instead of \'coords\''),
            ({"unitsPerEm": 2048, "glyphs": {"H": {
                "contours": [{"points": [
                    {"x": 0, "y": 0, "onCurve": True}]}]}}},
             "drop the 'points' wrapper"),
            ({"unitsPerEm": 2048, "glyphs": {"H": {
                "components": []}}},
             "defined by compose in the source"),
            (glyph([10, 20, "true"]),
             'write {"x": 10, "y": 20, "onCurve": true}'),
            (glyph([10, 20, None]),
             "onCurve must not be omitted or null"),
            (glyph({"x": "0b101", "y": 0, "onCurve": True}),
             "write 5 in decimal"),
            (glyph({"x": "0o17", "y": 0, "onCurve": True}),
             "write 15 in decimal"),
            (glyph({"x": "20%", "y": 0, "onCurve": True}),
             "not percentages"),
            (glyph({"x": 0, "y": 0, "onCurve": "t"}),
             "write true without quotes"),
            (glyph({"x": 0, "y": 0, "onCurve": "f"}),
             "write false without quotes"),
            (glyph({"x": 0, "y": 0, "onCurve": "y"}),
             "write true without quotes"),
            (glyph({"x": 0, "y": 0, "onCurve": "n"}),
             "write false without quotes"),
        ]
        for obj, want in outline_cases:
            code, msg = outline_error(obj)
            check(f"outline {want[:40]}",
                  code == "TH070" and want in msg, msg[-160:])
        code, msg = outline_error(
            glyph({"x": 0, "y": 0, "onCurve": "wobbly"}))
        check("outline unknown onCurve plain",
              code == "TH070" and "without quotes" not in msg,
              msg[-160:])

        # --- _glyph_name_suggestions equivalence -----------
        pool = ["space", "Space", "spcae", "pace", "A", "a",
                "A-alt", "Aalt", "uni0041", "uni0042",
                "glyph1", "glyph2", "glyph10", "", "H", "h",
                "hyphen", "hypen", "endash", "en-dash",
                "f_i", "fi", "longs", "long-s", "x", "xy",
                "xyz", "xYz", "abc", "abd", "abcd", "abce",
                "0123", "0124", "a1b", "a2b"]
        total = mismatches = 0
        for trial in range(300):
            rng = random.Random(145000 + trial)
            ignored = [rng.choice(pool)
                       for _ in range(rng.randrange(0, 14))]
            missing = [rng.choice(pool)
                       for _ in range(rng.randrange(0, 14))]
            total += 1
            if truesharp._glyph_name_suggestions(
                    ignored, missing) != \
                    reference_suggestions(ignored, missing):
                mismatches += 1
        for n in (30, 90, 150):
            ignored = [f"glyphname{i:03d}x" for i in range(n)] \
                + [f"uni{i:04X}" for i in range(n)]
            missing = [f"glyphname{i:03d}y" for i in range(n)] \
                + [f"uni{i + 1:04X}" for i in range(n)]
            total += 1
            if truesharp._glyph_name_suggestions(
                    ignored, missing) != \
                    reference_suggestions(ignored, missing):
                mismatches += 1
        check(f"suggestions equivalence {total} cases",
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
    print(f"test_compiler145_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
