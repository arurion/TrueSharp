#!/usr/bin/env python3
"""compiler144 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- CLI argument slips beyond compiler143 name the fix:
  --out-file (was mis-suggested as --profile), --toml, the
  --no-... forms of value options and of --list-references
  (were mis-suggested as the positive option), single-dash
  long options (-format/-config/-check/-quiet/...; -quiet
  surfaced as -uiet), colon values (--format:json), the
  ambiguous abbreviations --o/--c/--a naming which candidate
  is which, enum synonyms (profile edit/patch/auto-detect,
  mode append-only, stab-host-time error/fail/reject),
  --format ndjson/jsonl naming that json is one object (not
  NDJSON), --selector-band off/null, and short -c/-p/-m/-f.
  -output parses as -o with the value 'utput': the extra-
  positional error names it, and a successful run warns
  (text and JSON output_warning, exit 0, bytes unchanged);
  an explicit -o utput and --check stay silent.  Unrelated
  slips keep the stock message (--bogus, --format yaml).
- Config TOML slips: out_file/output_path/out_path (top and
  [modify]; out_file was mis-suggested as profile),
  band_width/bandwidth, auto_remove/
  remove_referencing_glyphs, the same enum synonyms as the
  CLI (including components append-only and gasp), and
  selector_band "off"/"null".
- Outline JSON slips: a kind point-kind field beside type,
  smooth in place of onCurve (named as not saying on/off,
  never guessed), onCurve written as "on-curve"/"off-curve"
  kin, and array vertices [x, y, 0/1] / [x, y].  Codes stay
  TH070.
- Performance, result unchanged: _line_col keeps the last
  (pos, line, line_start) for the cached source and counts
  only the newlines since it for a forward position
  (diagnostics arrive in increasing order), instead of
  rescanning the whole prefix per diagnostic.  A backward
  position takes the original full count.  Equivalence with
  the original algorithm is pinned over random-order
  position sequences; measured values are in the
  compiler144 system-D report, this suite pins behavior,
  not timings.

Counts here are this suite only; not added to acceptance 31.
Not a GA/freeze/completion/performance-guarantee declaration.
"""
from __future__ import annotations
import hashlib
import json
import random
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
            (["--out-file", "x.ttf"], "the output option is "
             "-o/--output", "--profile"),
            (["--toml", "x.toml"], "--config PATH", None),
            (["--no-list-references"],
             "drop --list-references", "did you mean"),
            (["--no-output"], "there is no --no-output",
             "did you mean"),
            (["--no-format"], "--format text or", None),
            (["--no-selector-band"], "--selector-band none",
             None),
            (["--format:json"], "write --format json or "
             "--format=json", None),
            (["--output:out.ttf"], "write --output out.ttf",
             None),
            (["-format", "json"], "write --format, not -format",
             None),
            (["-config", "x.toml"], "write --config", None),
            (["-check"], "write --check", None),
            (["-quiet"], "write --quiet, not -quiet", None),
            (["-verbose"], "write --verbose", None),
            (["-version"], "write --version", None),
            (["--o", "x.ttf"], "the output option is "
             "-o/--output", None),
            (["--c", "x"], "--config takes the config file "
             "path, --check validates", None),
            (["--a"], "--allow-checksum-mismatch tolerates",
             None),
            (["--profile", "edit"], "did you mean 'modify'?",
             None),
            (["--profile", "patch"], "did you mean 'modify'?",
             None),
            (["--profile", "auto-detect"],
             "did you mean 'auto'?", None),
            (["--format", "ndjson"], "there is no NDJSON "
             "format", "did you mean 'json'"),
            (["--format", "jsonl"], "one JSON object", None),
            (["--mode", "append-only"],
             "did you mean 'keep-append'?", None),
            (["--stab-host-time", "error"],
             "did you mean 'forbid'?", None),
            (["--stab-host-time", "reject"],
             "did you mean 'forbid'?", None),
            (["--selector-band", "off"], "give 'none' for the "
             "default band, or 0", None),
            (["--selector-band", "null"],
             "give 'none' for the default band", None),
            (["-c", "x.toml"], "the config option is "
             "--config PATH", None),
            (["-p", "auto"], "the profile option is "
             "--profile", None),
            (["-m", "replace"], "the mode option is --mode",
             None),
            (["-f", "json"], "there is no -f", None),
            (["-output", "out.ttf"], "note: -output is -o "
             "with the value 'utput'", None),
        ]
        for args, want, unwanted in cli_cases:
            rc, _out, err = run(["--no-config", hello] + args)
            last = err.strip().splitlines()[-1] if err.strip() \
                else ""
            check(f"cli {' '.join(args)}",
                  rc == 2 and want in last
                  and (unwanted is None or unwanted not in last),
                  err.strip().splitlines()[-1] if err.strip()
                  else "")
        for args, suffix in (
                (["--bogus"],
                 "unrecognized arguments: --bogus"),
                (["--format", "yaml"],
                 "invalid choice: 'yaml' (choose from "
                 "'text', 'json')"),
                (["--selector-band", "inf"],
                 "got 'inf'")):
            rc, _out, err = run(["--no-config", hello] + args)
            check(f"cli plain {' '.join(args)}",
                  rc == 2 and err.strip().splitlines()[-1]
                  .endswith(suffix),
                  err.strip().splitlines()[-1] if err.strip()
                  else "")

        # -output success warning (text / JSON / silent kin)
        src = tmp / "hello.tsharp"
        src.write_bytes(Path(hello).read_bytes())
        rc, out, err = run(["--no-config", "hello.tsharp",
                            "-output"], cwd=tmp)
        utput = tmp / "utput"
        check("-output warns, exit 0, bytes written",
              rc == 0 and "came from '-output'" in err
              and utput.is_file()
              and hashlib.sha256(utput.read_bytes()).hexdigest()
              == "9d2643200f39f2b7356ff70b84173395e4befa2e69b"
                 "ff87dfb8edf9a2f4a2004",
              err.strip()[-200:])
        rc, out, err = run(["--no-config", "hello.tsharp",
                            "-output", "--format", "json"],
                           cwd=tmp)
        summary = json.loads(out)
        check("-output JSON output_warning",
              rc == 0 and "came from '-output'" in
              summary.get("output_warning", "")
              and summary["output_warning"] in
              summary.get("warnings", []))
        rc, out, err = run(["--no-config", "hello.tsharp",
                            "-o", "utput"], cwd=tmp)
        check("-o utput silent", rc == 0 and err == "",
              err.strip()[-200:])
        rc, out, err = run(["--no-config", "hello.tsharp",
                            "-output", "--check"], cwd=tmp)
        check("-output --check silent",
              rc == 0 and "utput" not in err, err.strip()[-200:])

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
            ('out_file = "x.ttf"\n', "the output path key is "
             "'output'", "did you mean 'profile'"),
            ('output_path = "x.ttf"\n', "'output'", None),
            ('[modify]\nout_file = "x.ttf"\n',
             "the Modify output path is 'modify.output'", None),
            ('band_width = 20\n', "'modify.selector_band'",
             None),
            ('[modify]\nbandwidth = 20\n',
             "'modify.selector_band'", None),
            ('auto_remove = true\n',
             "auto_remove_referencing_glyphs", None),
            ('[modify]\nremove_referencing_glyphs = true\n',
             "auto_remove_referencing_glyphs", None),
            ('profile = "edit"\n', "editing an existing font "
             "is 'modify'", None),
            ('profile = "auto-detect"\n', "did you mean "
             "'auto'?", None),
            ('format = "ndjson"\n', "there is no NDJSON "
             "format", "did you mean 'json'"),
            ('[modify]\nmode = "append-only"\n',
             "did you mean 'keep-append'?", None),
            ('[modify]\nstab_host_time = "error"\n',
             "did you mean 'forbid'?", None),
            ('[modify.components]\nfpgm = "append-only"\n',
             "did you mean 'keep-append'?", None),
            ('[modify.components]\ngasp = "append-only"\n',
             "gasp supports only keep/replace", None),
            ('[modify]\nselector_band = "off"\n',
             "remove this key to use the default band, or "
             "use 0", None),
            ('[modify]\nselector_band = "null"\n',
             "'none' is CLI-only", None),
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
            (glyph({"x": 0, "y": 0, "kind": "line"}),
             'a \'line\' point is "onCurve": true'),
            (glyph({"x": 0, "y": 0, "kind": "offcurve"}),
             '"onCurve": false'),
            (glyph({"x": 0, "y": 0, "smooth": True}),
             "'smooth' does not say whether"),
            (glyph({"x": 0, "y": 0, "onCurve": "off-curve"}),
             "write false without quotes"),
            (glyph({"x": 0, "y": 0, "onCurve": "on-curve"}),
             "write true without quotes"),
            (glyph([10, 20, 1]),
             'write {"x": 10, "y": 20, "onCurve": true}'),
            (glyph([10, 20, 0]), '"onCurve": false}'),
            (glyph([10, 20]), "onCurve must not be omitted"),
        ]
        for obj, want in outline_cases:
            code, msg = outline_error(obj)
            check(f"outline {want[:40]}",
                  code == "TH070" and want in msg, msg[-160:])
        code, msg = outline_error(
            glyph({"x": 0, "y": 0, "kind": "wobbly"}))
        check("outline unknown kind plain",
              code == "TH070" and "onCurve\":" not in msg
              .split("missing:")[-1], msg[-160:])

        # --- _line_col equivalence -------------------------
        def reference(src_text, byte_pos):
            raw = src_text.encode("utf-8", errors="replace")
            lines = src_text.splitlines()
            byte_pos = max(0, min(byte_pos, len(raw)))
            line = raw.count(b"\n", 0, byte_pos) + 1
            start = raw.rfind(b"\n", 0, byte_pos) + 1
            col = len(raw[start:byte_pos].decode(
                "utf-8", errors="replace")) + 1
            text = lines[line - 1] \
                if 0 < line <= len(lines) else ""
            return line, col, text

        sources = ["", "x", "a\nb\nc", "a\r\nb\r\nc\r\n",
                   "日本語\nコメント\nx = 1;\n", "\n" * 100,
                   "tab\tsep\n" * 50,
                   "".join(f"line {i} あいうえお\n"
                           for i in range(500)),
                   "a\rb\rc\r", "x\n" * 3000, "𝄞 music\n𝄞\n"]
        total = mismatches = 0
        for si, src_text in enumerate(sources):
            n = len(src_text.encode("utf-8", errors="replace"))
            for trial in range(30):
                rng = random.Random(si * 1000 + trial)
                positions = [rng.randrange(-5, n + 6)
                             for _ in range(50)]
                if trial % 3 == 0:
                    positions.sort()
                elif trial % 3 == 1:
                    positions.sort(reverse=True)
                truesharp._LINE_COL_CACHE = None
                for pos in positions:
                    total += 1
                    if truesharp._line_col(src_text, pos) != \
                            reference(src_text, pos):
                        mismatches += 1
        check(f"_line_col equivalence {total} cases",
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
    print(f"test_compiler144_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
