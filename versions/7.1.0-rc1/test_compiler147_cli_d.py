#!/usr/bin/env python3
"""compiler147 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- CLI argument slips beyond compiler146 name the fix:
  font-format spellings (--font-format was mis-suggested as
  --format, --output-type as --output; --flavor/--ttf/--otf/
  --woff/--woff2/--variable drew the bare text -- the output
  is always TrueType bytes), --font-input (was --output),
  --units (was --quiet), log/report/diagnostics/errors
  spellings (--log-file was --profile, --errors was
  --verbose), autohint/hinting/drop-hints/keep-hints, --gasp
  (a [modify.components] mode), --ppem/--size/--scale,
  --rename/--copyright/--author, --source-file, --stdout
  (-o - is a file named -), --refs/--orphans,
  --ignore-checksum (was --no-check) and checksum-fix
  spellings.  Enum mis-suggestions are suppressed:
  --profile standard/custom (was standalone/auto),
  --format text-json/json-text (was text), --format
  compact/minified, and --stab-host-time replace (was
  relocate; replace is a --mode value).  --format
  pretty-text/structured name text/json.  --selector-band
  with a rem/mm/... unit names the unit (number not
  suggested) and 1e3 names 1000.  Unrelated slips keep the
  stock message (--bogus, --format yaml).
- Config TOML slips at the same level: the absent
  font-format/log/autohint/metadata/encoding/locale/timeout
  settings at both levels (shared _absent_setting_hint;
  font_format was mis-suggested as 'format', units as
  'quiet', log_file as 'profile', errors as 'verbose'),
  gasp under [modify.components], validate/verify -> check,
  emit -> output, output_format/input_format (was
  'output'/'format'), source_file, the enum suppressions
  above, and quoted "20rem"/"1e3" integers.
- Outline JSON slips: px/py and x1/y1/x2/y2 in place of (or
  beside) x/y (edit distance suggested the rename to x/y,
  silently reinterpreting the values; suppressed and named),
  segmentType/pointType/segment/curveType point-kind fields,
  cubic/quadratic/anchor/control kind words (named as not
  picking true/false, in the type field and as the onCurve
  value), coordinate strings "10rem"/"10mm"/"1e3", array
  vertices [x, y, "enabled"] / [x, y, "off-curve"] and the
  four-element [x, y, z, onCurve] form, item
  glyphName/codepoint fields and name/unicode/components
  items without contours, a {"nodes": [...]} contour
  wrapper and {"points": [...], "closed": true}, and a
  glyphs array item keyed by glyphName.  Codes stay TH070.
- Performance, result unchanged: _glyph_name_suggestions
  buckets the non-large pair scan by name length (a
  similar-spelling pair needs lengths within [2/3, 3/2];
  case/separator-only candidates come from the
  normalized-name index, so rows are the all-pairs scan's),
  and _glyphs_snippet builds one double-line string per gid
  in a comprehension.  Equivalence with the original
  algorithms is pinned below; measured values are in the
  compiler147 system-D report, this suite pins behavior,
  not timings.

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
    """The pre-compiler147 all-pairs scan, restated."""
    def normalized(name):
        return re.sub(r"[-_. ]", "", name).casefold()

    def score(extra, declared):
        if normalized(extra) and \
                normalized(extra) == normalized(declared):
            return 2.0, "case-or-separator-only"
        if min(len(extra), len(declared)) < 3:
            return None
        if re.sub(r"\d", "", extra) == \
                re.sub(r"\d", "", declared) and \
                (any(c.isdigit() for c in extra)
                 or any(c.isdigit() for c in declared)):
            return None
        ratio = difflib.SequenceMatcher(
            None, extra, declared).ratio()
        if ratio < 0.8:
            return None
        return ratio, "similar-spelling"

    ignored = list(dict.fromkeys(ignored))
    missing = list(dict.fromkeys(missing))
    if not ignored or not missing:
        return []
    large = len(ignored) * len(missing) > 10000
    scores = {}
    for extra in ignored:
        row = {}
        for declared in missing:
            if large:
                paired = (2.0, "case-or-separator-only") \
                    if normalized(extra) and \
                    normalized(extra) == normalized(declared) \
                    else None
            else:
                paired = score(extra, declared)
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
    out = []
    for extra in ignored:
        row = scores.get(extra)
        if not row:
            continue
        declared = unique_best(row)
        if declared is None:
            continue
        if unique_best(rivals[declared]) != extra:
            continue
        out.append({"ignored_glyph": extra,
                    "missing_glyph": declared,
                    "match": row[declared][1]})
    return out


def reference_snippet(gids):
    lines = []
    for gid in sorted(set(gids)):
        lines.append("[[modify.glyphs]]")
        lines.append(f"gid = {gid}")
    return "\n".join(lines)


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
            (["--font-format", "woff2"],
             "there is no font-format option",
             "did you mean --format"),
            (["--output-type", "woff2"],
             "the output is always TrueType bytes",
             "did you mean --output"),
            (["--flavor", "woff2"],
             "there is no flavor option", None),
            (["--woff2"], "there is no --woff2 flag", None),
            (["--otf"], "there is no --otf flag", None),
            (["--variable"], "static TrueType font", None),
            (["--font-input", "x.ttf"],
             "name the font input meant",
             "did you mean --output"),
            (["--units", "2048"],
             "there is no --units option",
             "did you mean --quiet"),
            (["--log-file", "x.log"],
             "there is no log-file option",
             "did you mean --profile"),
            (["--errors"],
             "diagnostics follow --format",
             "did you mean --verbose"),
            (["--log-level", "debug"],
             "there is no log-level option", None),
            (["--autohint"], "there is no autohint flag",
             None),
            (["--drop-hints"], "--mode replace replaces",
             None),
            (["--keep-hints"], "--mode keep-append keeps",
             None),
            (["--gasp"], "[modify.components] gasp", None),
            (["--ppem", "12"], "fixed at 2048", None),
            (["--scale", "2"], "never rescaled", None),
            (["--rename", "X"], "there is no rename option",
             None),
            (["--copyright", "X"],
             "there is no copyright option", None),
            (["--source-file", "x.tsharp"],
             "positional argument, not an option", None),
            (["--stdout"], "file literally named -", None),
            (["--refs"], "--list-references", None),
            (["--orphans"], "--list-references", None),
            (["--ignore-checksum"],
             "the checksum option is "
             "--allow-checksum-mismatch",
             "did you mean --no-check"),
            (["--fix-checksums"],
             "there is no checksum-fix flag", None),
            (["--profile", "standard"],
             "there is no standard profile",
             "did you mean 'standalone'"),
            (["--profile", "custom"],
             "there is no custom profile",
             "did you mean 'auto'"),
            (["--format", "text-json"],
             "give one format",
             "did you mean 'text'"),
            (["--format", "compact"],
             "there is no compact format", None),
            (["--format", "pretty-text"],
             "did you mean 'text'?", None),
            (["--format", "structured"],
             "did you mean 'json'?", None),
            (["--stab-host-time", "replace"],
             "replace is a --mode value",
             "did you mean 'relocate'"),
            (["--selector-band", "20rem"],
             "not rem -- give an integer", None),
            (["--selector-band", "20mm"],
             "not mm -- give an integer", None),
            (["--selector-band", "1e3"],
             "write 1000 without an exponent", None),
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
                (["--mode", "preserve"],
                 "invalid choice: 'preserve' (choose from "
                 "'keep-append', 'replace')")):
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
            ('font_format = "woff2"\n',
             "there is no font-format setting",
             "did you mean 'format'"),
            ('woff2 = true\n',
             "there is no woff2 setting", None),
            ('variable = true\n',
             "static TrueType font", None),
            ('units = 2048\n',
             "there is no units setting",
             "did you mean 'quiet'"),
            ('log_file = "x.log"\n',
             "there is no log-file setting",
             "did you mean 'profile'"),
            ('errors = true\n',
             "there is no errors setting",
             "did you mean 'verbose'"),
            ('autohint = true\n',
             "there is no autohint setting", None),
            ('gasp = "keep"\n',
             "[modify.components]", None),
            ('[modify]\ngasp = "keep"\n',
             "[modify.components]", None),
            ('ppem = 12\n', "fixed at 2048", None),
            ('rename = "X"\n',
             "there is no rename setting", None),
            ('encoding = "utf-8"\n',
             "there is no encoding setting", None),
            ('locale = "ja"\n',
             "diagnostics are not localized", None),
            ('timeout = 10\n',
             "there is no timeout setting", None),
            ('[modify]\nencoding = "utf-8"\n',
             "there is no encoding setting", None),
            ('validate = true\n',
             "validate-only setting is 'check'", None),
            ('[modify]\nverify = true\n',
             "'check' at top level", None),
            ('emit = "x.ttf"\n',
             "output path key is 'output'", None),
            ('[modify]\nemit = "x.ttf"\n',
             "'modify.output'", None),
            ('output_format = "json"\n',
             "diagnostic format key is 'format'",
             "did you mean 'output'"),
            ('[modify]\noutput_format = "json"\n',
             "'format' at top level", None),
            ('input_format = "ttf"\n',
             "there is no input-format setting",
             "did you mean 'format'"),
            ('source_file = "x.tsharp"\n',
             "not a config key", None),
            ('profile = "standard"\n',
             "there is no 'standard' profile",
             "did you mean 'standalone'"),
            ('profile = "custom"\n',
             "there is no 'custom' profile",
             "did you mean 'auto'"),
            ('format = "text-json"\n',
             "give one format",
             "did you mean 'text'"),
            ('format = "compact"\n',
             "there is no compact format", None),
            ('format = "pretty-text"\n',
             "did you mean 'text'", None),
            ('format = "structured"\n',
             "structured diagnostics are 'json'", None),
            ('[modify]\nstab_host_time = "replace"\n',
             "'replace' is a mode value",
             "did you mean 'relocate'"),
            ('[modify]\nselector_band = "20rem"\n',
             "funits, not rem", None),
            ('[modify]\nselector_band = "1e3"\n',
             "write 1000 without an exponent", None),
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
            (glyph({"px": 10, "py": 20, "onCurve": True}),
             "coordinates are x/y in funits, not px/py"),
            (glyph({"x1": 10, "y1": 20, "onCurve": True}),
             "x1/y1/x2/y2 are not fields"),
            (glyph({"x": 0, "y": 0, "x2": 10, "y2": 20,
                    "onCurve": True}),
             "cubic segments must be converted"),
            (glyph({"x": 0, "y": 0,
                    "segmentType": "line"}),
             "a 'line' point is \"onCurve\": true"),
            (glyph({"x": 0, "y": 0, "pointType": "off"}),
             "a 'off' point is \"onCurve\": false"),
            (glyph({"x": 0, "y": 0, "curveType": "cubic"}),
             "'cubic' does not say whether"),
            (glyph({"x": 0, "y": 0, "type": "anchor"}),
             "'anchor' does not say whether"),
            (glyph({"x": 0, "y": 0,
                    "onCurve": "quadratic"}),
             "'quadratic' does not say whether"),
            (glyph({"x": "10rem", "y": 0, "onCurve": True}),
             "coordinates are whole funits, not rem"),
            (glyph({"x": "10mm", "y": 0, "onCurve": True}),
             "coordinates are whole funits, not mm"),
            (glyph({"x": "1e3", "y": 0, "onCurve": True}),
             "write 1000 without an exponent"),
            (glyph([10, 20, "enabled"]),
             '"onCurve": true'),
            (glyph([10, 20, "off-curve"]),
             '"onCurve": false'),
            (glyph([10, 20, 30, True]),
             "outlines are 2D"),
            (item({"glyphName": "H"}),
             "the glyph name is the item's key"),
            (item({"codepoint": 72}),
             "neither is codepoint"),
            ({"unitsPerEm": 2048, "glyphs": {"H": {
                "unicode": 72}}},
             "unicode/anchors/kerning are not part of "
             "outline JSON"),
            ({"unitsPerEm": 2048, "glyphs": {"H": {
                "name": "H"}}},
             "the glyph name is the item's key"),
            (item({"components": []}),
             "compose in the source"),
            ({"unitsPerEm": 2048, "glyphs": {"H": {
                "contours": [{"nodes": [
                    {"x": 0, "y": 0, "onCurve": True}]}]}}},
             "drop the 'nodes' wrapper"),
            ({"unitsPerEm": 2048, "glyphs": {"H": {
                "contours": [{"points": [
                    {"x": 0, "y": 0, "onCurve": True}],
                    "closed": True}]}}},
             "drop the wrapper and its closed flag"),
            ({"unitsPerEm": 2048, "glyphs": [
                {"glyphName": "H", "contours": []}]},
             'move each item\'s "name" to its key, '
             'e.g. {"H":'),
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

        # --- suggestions equivalence -----------------------
        rng = random.Random(147000)
        pool = ["space", "spcae", "Space", "A", "a",
                "uni0041", "uni0042", "glyph1", "glyph2",
                "A-alt", "Aalt", "a-b-c-d-e", "abcde", "",
                "x", "long-glyph-name-here",
                "longglyphnamehere", "f_i", "fi"]
        total = mismatches = 0
        for _ in range(300):
            ii = rng.sample(pool, rng.randrange(0, 8))
            mm = rng.sample(pool, rng.randrange(0, 8))
            total += 1
            if truesharp._glyph_name_suggestions(ii, mm) != \
                    reference_suggestions(ii, mm):
                mismatches += 1
        for _ in range(200):
            def names(n):
                return ["g" + "".join(
                    rng.choice("abcdefghij")
                    for _ in range(rng.randrange(1, 25)))
                    for _ in range(n)]
            ii, mm = names(rng.randrange(0, 30)), \
                names(rng.randrange(0, 30))
            total += 1
            if truesharp._glyph_name_suggestions(ii, mm) != \
                    reference_suggestions(ii, mm):
                mismatches += 1
        # Large path (case/separator only) and a separator
        # pair whose lengths fall outside the bucket window.
        for ii, mm in (
                ([f"g{i}" for i in range(200)],
                 [f"G{i}" for i in range(200)]),
                (["a-b-c-d-e"], ["abcde"]),
                (["a-b-c-d-e", "space"], ["abcde", "spcae"])):
            total += 1
            if truesharp._glyph_name_suggestions(ii, mm) != \
                    reference_suggestions(ii, mm):
                mismatches += 1
        check(f"suggestions equivalence {total} cases",
              mismatches == 0, f"mismatches={mismatches}")

        # --- snippet equivalence ---------------------------
        total = mismatches = 0
        for _ in range(200):
            gg = [rng.randrange(0, 5000)
                  for _ in range(rng.randrange(0, 50))]
            total += 1
            if truesharp._glyphs_snippet(gg) != \
                    reference_snippet(gg):
                mismatches += 1
        check(f"snippet equivalence {total} cases",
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
    print(f"test_compiler147_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
