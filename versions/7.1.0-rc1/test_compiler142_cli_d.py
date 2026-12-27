#!/usr/bin/env python3
"""compiler142 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- Config TOML slips beyond compiler141 name the fix: an
  invented section header ([standalone] / [settings] at top
  level, [modify.settings] under [modify]) naming where the
  settings actually go, enum synonyms edit distance cannot
  reach (profile "generate"/"synthesis", format "machine",
  stab "move"), and a spaced unit ("20 funits").  Unrecognized
  slips keep the plain message (check = "on", unknown 'bogus').
- Outline JSON slips: an exporter per-point field beside
  x/y/onCurve naming its removal (a missing field keeps the
  plain field diff), and spaced-unit spellings for a
  coordinate and for unitsPerEm.  Codes stay TH070.
- CLI argument slips: further unknown-flag synonyms other
  tools use (--dest/--infile/--outfile/--checksum/--glyphs/
  --validate/--force and kin, no more --infile -> --profile
  mis-suggestion), -v/-V/-j naming their long forms or
  absence, a value-taking option left without its value
  naming the value shape, a negative --selector-band naming
  the way back, enum synonyms (--profile generate,
  --format machine, --stab-host-time move), a directory
  given where a file is required naming itself as one
  (source, config, input font, outline), and an empty
  outline glyph name rendered as '' in the ignored-items
  note instead of a blank.  Unrelated slips keep the stock
  message (--bogus, --format yaml, -x).
- Performance, result unchanged: _glyph_name_suggestions at
  CJK scale (ignored x missing > 10000) indexes missing
  names by normalized form and builds the rival reverse
  index once, instead of two quadratic scans; the
  suggestions are identical to the pre-change algorithm
  (reproduced below).  _floor_div_comment_position returns
  None without scanning when the source contains no "//"
  at all, and the extension reuses _line_col's cached split
  lines; cause/comment shapes give identical results.
  Measured values are in the compiler142 system-D report;
  this suite pins the behavior, not timings.

Counts here are this suite only; not added to acceptance 31.
Not a GA/freeze/completion/performance-guarantee declaration.
"""
from __future__ import annotations
import hashlib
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


def old_suggestions(ignored, missing):
    """Pre-compiler142 _glyph_name_suggestions, verbatim logic,
    as the equivalence oracle for the indexed version."""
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
        import difflib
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
    ignored_norm = {name: normalized(name) for name in ignored}
    missing_norm = {name: normalized(name) for name in missing}
    large = len(ignored) * len(missing) > 10000
    scores = {}
    for extra in ignored:
        row = {}
        for declared in missing:
            if large and ignored_norm[extra] != \
                    missing_norm[declared]:
                continue
            paired = score(extra, declared,
                           ignored_norm[extra],
                           missing_norm[declared])
            if paired is not None:
                row[declared] = paired
        if row:
            scores[extra] = row

    def unique_best(row):
        best = max(value[0] for value in row.values())
        winners = [key for key, value in row.items()
                   if value[0] == best]
        return winners[0] if len(winners) == 1 else None

    suggestions = []
    for extra in ignored:
        row = scores.get(extra)
        if not row:
            continue
        declared = unique_best(row)
        if declared is None:
            continue
        rivals = {other: scores[other][declared]
                  for other in scores
                  if declared in scores[other]}
        if unique_best(rivals) != extra:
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
        cfg = tmp / "truesharp.toml"

        def cfg_error(text):
            if isinstance(text, str):
                text = text.encode()
            cfg.write_bytes(text)
            try:
                cli_config.load(cfg)
            except cli_config.ConfigError as e:
                return str(e)
            return ""

        # --- config table-header and enum hints ----------
        for label, text, needle in (
                ("standalone header",
                 '[standalone]\noutput = "x.ttf"\n',
                 "top-level settings are written without a "
                 "table header"),
                ("settings header",
                 "[settings]\ncheck = true\n",
                 "the only tables are [modify]"),
                ("truesharp header",
                 "[truesharp]\ncheck = true\n",
                 "before any [modify] header"),
                ("modify.settings header",
                 '[modify.settings]\nmode = "replace"\n',
                 "Modify settings go directly under "
                 "[modify]"),
                ("modify.standalone header",
                 '[modify.standalone]\noutput = "x.ttf"\n',
                 "the only tables under it are "
                 "[modify.components]"),
                ("profile generate", 'profile = "generate"\n',
                 "synthesizing a font is 'standalone'"),
                ("profile synthesis",
                 'profile = "synthesis"\n',
                 "hinting an existing one is 'modify'"),
                ("format machine", 'format = "machine"\n',
                 "machine-readable diagnostics are 'json'"),
                ("stab move",
                 '[modify]\nstab_host_time = "move"\n',
                 "moving the stab host time aside is "
                 "'relocate'"),
                ("selector_band spaced unit",
                 '[modify]\nselector_band = "20 funits"\n',
                 "write 20 without the unit or quotes"),
                ("selector_band spaced px",
                 '[modify]\nselector_band = "20 px"\n',
                 "write 20 without the unit or quotes")):
            err = cfg_error(text)
            check(f"config hint {label}", needle in err,
                  err[-160:])
        err = cfg_error('check = "on"\n')
        check("config bool on: plain message kept",
              err.endswith("must be a boolean (true/false), "
                           "got str 'on'"), err[-160:])
        err = cfg_error("bogus = 1\n")
        check("config unknown bogus: plain message kept",
              "unknown key 'bogus'; allowed:" in err,
              err[-160:])
        # A scalar unknown key is not a table header and
        # keeps the allowed-list message.
        err = cfg_error("standalone = true\n")
        check("config scalar standalone: no header hint",
              "table header" not in err, err[-160:])

        # --- outline JSON hints ---------------------------
        oj = tmp / "outline.json"

        def outline_error(data):
            if isinstance(data, str):
                data = data.encode()
            oj.write_bytes(data)
            try:
                outline_input.load_outline_json(oj)
            except outline_input.OutlineError as e:
                return e.code, e.message
            return "", ""

        def doc(glyphs):
            return ('{"unitsPerEm":2048,"glyphs":%s}' % glyphs)

        for label, data, needle in (
                ("vertex extra type",
                 doc('{"H":{"contours":[[{"x":0,"y":0,'
                     '"onCurve":true,"type":"line"}]]}}'),
                 "a vertex holds only x, y, and onCurve -- "
                 "remove the extra field(s)"),
                ("vertex extra smooth",
                 doc('{"H":{"contours":[[{"x":0,"y":0,'
                     '"onCurve":true,"smooth":true}]]}}'),
                 "unexpected: 'smooth'"),
                ("coordinate spaced unit",
                 doc('{"H":{"contours":[[{"x":"10 funits",'
                     '"y":0,"onCurve":true}]]}}'),
                 "write 10 without the unit or quotes"),
                ("unitsPerEm spaced unit",
                 '{"unitsPerEm":"2048 funits","glyphs":{}}',
                 "write 2048 without quotes, separators, "
                 "or a unit")):
            code, msg = outline_error(data)
            check(f"outline hint {label}",
                  code == "TH070" and needle in msg,
                  msg[-160:])
        # A missing vertex field keeps the plain field diff
        # (no removal advice for a field that is absent).
        code, msg = outline_error(
            doc('{"H":{"contours":[[{"x":0,"y":0,'
                '"type":"line"}]]}}'))
        check("outline vertex missing: no removal hint",
              code == "TH070" and "missing: onCurve" in msg
              and "remove the extra" not in msg, msg[-160:])

        # --- CLI unknown-flag synonyms --------------------
        for label, args, needle in (
                ("--dest", ["--dest", "x"],
                 "the output option is -o/--output"),
                ("--destination", ["--destination", "x"],
                 "the output option is -o/--output"),
                ("--target", ["--target", "x"],
                 "[[modify.glyphs]] config entries"),
                ("--outfile", ["--outfile", "x"],
                 "the output option is -o/--output"),
                ("--infile", ["--infile", "x"],
                 "the source file is the positional "
                 "argument"),
                ("--input-file", ["--input-file", "x"],
                 "--input-font (Modify)"),
                ("--src", ["--src", "x"],
                 "the source file is the positional "
                 "argument"),
                ("--file", ["--file", "x"],
                 "not an option"),
                ("--band", ["--band", "20"],
                 "--selector-band FUNITS"),
                ("--checksum", ["--checksum"],
                 "--allow-checksum-mismatch"),
                ("--glyphs", ["--glyphs", "H"],
                 "[[modify.glyphs]] entries in the config"),
                ("--components", ["--components", "fpgm"],
                 "[modify.components] entries in the "
                 "config"),
                ("--validate", ["--validate"],
                 "the validate-only flag is --check"),
                ("--lint", ["--lint"],
                 "the validate-only flag is --check"),
                ("--force", ["--force"],
                 "the output file is always replaced"),
                ("--overwrite", ["--overwrite"],
                 "there is no overwrite flag"),
                ("--backup", ["--backup"],
                 "there is no backup flag"),
                ("--jobs", ["--jobs", "4"],
                 "there is no jobs option"),
                ("--watch", ["--watch"],
                 "there is no watch mode"),
                ("-v", ["-v"], "the verbose flag is --verbose"),
                ("-V", ["-V"], "the version flag is --version"),
                ("-j", ["-j", "4"],
                 "there is no jobs option")):
            rc, _out, err = run(
                ["--no-config", hello] + args + ["--check"])
            check(f"CLI synonym {label}",
                  rc == 2 and needle in err
                  and "did you mean --profile" not in err,
                  err.strip()[-160:])
        rc, _out, err = run(["--no-config", hello, "--bogus",
                             "--check"])
        check("CLI --bogus: plain message kept",
              rc == 2
              and err.strip().endswith(
                  "unrecognized arguments: --bogus"),
              err.strip()[-160:])
        rc, _out, err = run(["--no-config", hello, "-x",
                             "--check"])
        check("CLI -x: plain message kept",
              rc == 2
              and err.strip().endswith(
                  "unrecognized arguments: -x"),
              err.strip()[-160:])
        rc, _out, err = run(["--no-config", hello, "-Q",
                             "--check"])
        check("CLI -Q: case flip kept",
              rc == 2 and "did you mean -q?" in err,
              err.strip()[-160:])

        # --- CLI missing value / enum / band --------------
        for label, args, needle in (
                ("--output", ["--output"],
                 "expected one argument (give the output "
                 "path, e.g. -o out.ttf)"),
                ("-o", ["-o"], "give the output path"),
                ("--config", ["--config"],
                 "give the config path"),
                ("--profile", ["--profile"],
                 "give auto, standalone, or modify"),
                ("--input-font", ["--input-font"],
                 "give the existing TrueType font"),
                ("--outline-json", ["--outline-json"],
                 "canonical outline JSON path"),
                ("--outline-font", ["--outline-font"],
                 "UPEM-2048 TrueType font"),
                ("--mode", ["--mode"],
                 "give keep-append or replace"),
                ("--selector-band", ["--selector-band"],
                 "non-negative integer of funits"),
                ("--stab-host-time", ["--stab-host-time"],
                 "give forbid or relocate"),
                ("--format", ["--format"],
                 "give text or json")):
            rc, _out, err = run(["--no-config", hello] + args)
            check(f"CLI missing value {label}",
                  rc == 2 and needle in err,
                  err.strip()[-160:])
        for label, args, needle in (
                ("profile generate",
                 ["--profile", "generate"],
                 "did you mean 'standalone'?"),
                ("format machine", ["--format", "machine"],
                 "did you mean 'json'?"),
                ("stab move", ["--stab-host-time", "move"],
                 "did you mean 'relocate'?"),
                ("band negative", ["--selector-band", "-5"],
                 "give 0 or more, or 'none' for the "
                 "default band"),
                ("band spaced unit",
                 ["--selector-band", "20 funits"],
                 "write 20 without the unit")):
            rc, _out, err = run(
                ["--no-config", hello] + args + ["--check"])
            check(f"CLI value hint {label}",
                  rc == 2 and needle in err,
                  err.strip()[-160:])
        rc, _out, err = run(["--no-config", hello, "--format",
                             "yaml", "--check"])
        check("CLI format yaml: plain message kept",
              rc == 2 and "did you mean" not in err,
              err.strip()[-160:])

        # --- directory where a file is required -----------
        for label, args, needle in (
                ("source dir",
                 ["--no-config", str(tmp), "--check"],
                 "the source is a directory"),
                ("config dir",
                 ["--config", str(tmp), hello, "--check"],
                 "config file is not a file: "
                 f"{tmp} (it is a directory"),
                ("input font dir",
                 ["--no-config", hello, "--input-font",
                  str(tmp), "--check"],
                 "input font is not a file"),
                ("outline dir",
                 ["--no-config", hello, "--outline-json",
                  str(tmp), "--check"],
                 "outline input is not a file")):
            rc, _out, err = run(args)
            check(f"CLI {label}",
                  rc == 2 and needle in err
                  and "directory" in err,
                  err.strip()[-160:])

        # --- empty outline glyph name in the note ---------
        oj.write_text('{"unitsPerEm":2048,"glyphs":'
                      '{"":{"contours":[]}}}',
                      encoding="utf-8")
        rc, _out, err = run(["--no-config", hello,
                             "--outline-json", str(oj),
                             "--check"])
        check("CLI empty glyph name note",
              rc == 1
              and "undeclared glyph(s): ''" in err,
              err.strip()[-200:])

        # --- performance-path equivalence -----------------
        cases = [
            ([f"uni{0x4E00+i:04X}" for i in range(400)],
             [f"uni{0x4E00+i:04x}" for i in range(400)]
             + [f"uni{0x6000+i:04X}" for i in range(50)]),
            ([f"Glyph{i}" for i in range(300)]
             + ["spcae", "-", "A-alt", "Space"],
             [f"glyph{i}" for i in range(300)]
             + ["space", "_", "Aalt", "SPACE"]),
            (["spcae", "pace"], ["space"]),
            (["uni0041"], ["uni0042"]),
            ([], ["space"]),
            (["space"], []),
        ]
        for i, (ignored, missing) in enumerate(cases):
            got = truesharp._glyph_name_suggestions(
                ignored, missing)
            want = old_suggestions(ignored, missing)
            check(f"suggestions equivalence {i}",
                  got == want, f"{len(got)} vs {len(want)}")

        src = 'glyph("H") {\n  y = 7 // 2;\n}\n'
        found = truesharp._floor_div_comment_position(
            src, "TH001", src.encode().index(b"}", 20))
        check("floordiv cause still relocates",
              found is not None and found[0][0] == 2,
              repr(found))
        src = 'glyph("H") {\n  y = ;\n}\n'
        check("floordiv no-comment source is None",
              truesharp._floor_div_comment_position(
                  src, "TH001", 20) is None)
        src = ('glyph("H") { // a note\n  y = ;\n}\n')
        check("floordiv prose comment is None",
              truesharp._floor_div_comment_position(
                  src, "TH001", 30) is None)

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
        for label, text, digest in (
                ("empty", "",
                 "424574b733d9d902fe6e1ee1fb0163e4809724e6a09805"
                 "abd4f5a2eddf54907"),
                ("prep-only", "prep { var x: int = 1; }\n",
                 "1ea1affd")):
            s = tmp / f"{label}.tsharp"
            s.write_text(text, encoding="utf-8")
            out_path = tmp / f"{label}.ttf"
            rc, _out, _err = run(["--no-config", str(s),
                                  "-o", str(out_path)])
            check(f"bytes pinned {label}",
                  rc == 0 and out_path.is_file()
                  and hashlib.sha256(
                      out_path.read_bytes()).hexdigest()
                  .startswith(digest))

    passed = sum(1 for _, ok in RESULTS if ok)
    print(f"test_compiler142_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
