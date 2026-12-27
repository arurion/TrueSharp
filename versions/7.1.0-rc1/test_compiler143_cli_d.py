#!/usr/bin/env python3
"""compiler143 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- Config TOML slips beyond compiler142 name the fix: an
  output-directory key (output_dir/outdir, top level and
  [modify]), stdin/traceback/settings keys, profile "new",
  format "plain-text", and selector_band "default"/"auto"
  naming the remove-the-key way back.  The [settings]
  table header keeps the compiler142 header hint, and
  unrelated slips keep the plain message (bogus,
  format "yaml").
- Outline JSON slips: offCurve in place of onCurve names
  the flipped boolean instead of suggesting the rename
  that would flip every point, a type string ("line" /
  "offcurve" / kin) names its onCurve value, and "on"
  suggests onCurve.  An unknown type kind keeps the
  plain field diff; codes stay TH070.
- CLI argument slips: --output-dir/--outdir (no more
  did-you-mean --output), --stdin, --traceback,
  --settings, the ambiguous abbreviation --out naming
  which candidate is the output, --selector-band
  default/auto naming 'none', --profile new, and
  --format plain-text.  -o - warns that it writes a
  file literally named "-" (text and JSON
  output_warning, exit 0, bytes unchanged); ./- and
  --check stay silent.  Unrelated slips keep the stock
  message (--bogus).
- Performance, result unchanged: _floor_div_comment_position
  returns a foregone None without the extension's
  whole-prefix scan when the report is mid-line with no
  // after the column, when every // sits after the
  error line, or when the nearest preceding code line
  (identified from raw text, block-comment-free up to
  it) carries only a prose comment; and
  _floor_div_expr_tail rejects prose tails by cheap
  necessary conditions before tokenizing.  Cause shapes
  (diag and extension), block-comment and string shapes
  give identical results.  Measured values are in the
  compiler143 system-D report; this suite pins the
  behavior, not timings.

Counts here are this suite only; not added to acceptance 31.
Not a GA/freeze/completion/performance-guarantee declaration.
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
        cfg = tmp / "truesharp.toml"

        def cfg_error(text):
            cfg.write_text(text, encoding="utf-8")
            try:
                cli_config.load(cfg)
            except cli_config.ConfigError as e:
                return str(e)
            return ""

        # --- config hints ---------------------------------
        for label, text, needle in (
                ("output_dir", 'output_dir = "out"\n',
                 "there is no output-directory setting"),
                ("outdir", 'outdir = "out"\n',
                 "'output' gives the full output path"),
                ("modify output_dir",
                 '[modify]\noutput_dir = "out"\n',
                 "'modify.output' gives the full output "
                 "path"),
                ("stdin", "stdin = true\n",
                 "'-' reads stdin"),
                ("traceback", "traceback = true\n",
                 "the closest setting is 'verbose'"),
                ("settings scalar", 'settings = "x.toml"\n',
                 "chosen with --config PATH"),
                ("profile new", 'profile = "new"\n',
                 "synthesizing a font is 'standalone'"),
                ("format plain-text",
                 'format = "plain-text"\n',
                 "did you mean 'text'?"),
                ("selector_band default",
                 '[modify]\nselector_band = "default"\n',
                 "remove this key to use the default band"),
                ("selector_band auto",
                 '[modify]\nselector_band = "auto"\n',
                 "there is no 'default'/'auto' value")):
            err = cfg_error(text)
            check(f"config hint {label}", needle in err,
                  err[-160:])
        # The [settings] header keeps the compiler142
        # table-header hint, not the scalar settings hint.
        err = cfg_error("[settings]\ncheck = true\n")
        check("config [settings] header: 142 hint kept",
              "top-level settings are written without a "
              "table header" in err, err[-160:])
        err = cfg_error("bogus = 1\n")
        check("config unknown bogus: plain message kept",
              "unknown key 'bogus'; allowed:" in err,
              err[-160:])
        err = cfg_error('format = "yaml"\n')
        check("config format yaml: plain message kept",
              err.endswith("must be one of text|json, "
                           "got 'yaml'"), err[-160:])

        # --- outline JSON hints ---------------------------
        oj = tmp / "outline.json"

        def outline_error(data):
            oj.write_text(data, encoding="utf-8")
            try:
                outline_input.load_outline_json(oj)
            except outline_input.OutlineError as e:
                return e.code, e.message
            return "", ""

        def doc(vertex):
            return ('{"unitsPerEm":2048,"glyphs":{"H":'
                    '{"contours":[[%s]]}}}' % vertex)

        for label, data, needle in (
                ("offCurve true",
                 doc('{"x":0,"y":0,"offCurve":true}'),
                 'write "onCurve": false instead of '
                 "'offCurve' (the boolean flips)"),
                ("offCurve false",
                 doc('{"x":0,"y":0,"offCurve":false}'),
                 'write "onCurve": true instead of '
                 "'offCurve'"),
                ("type line",
                 doc('{"x":0,"y":0,"type":"line"}'),
                 "a 'line' point is \"onCurve\": true"),
                ("type offcurve",
                 doc('{"x":0,"y":0,"type":"offcurve"}'),
                 "a 'offcurve' point is "
                 "\"onCurve\": false"),
                ("type qcurve",
                 doc('{"x":0,"y":0,"type":"qcurve"}'),
                 "\"onCurve\": true -- write that "
                 "instead of 'type'"),
                ("on alias",
                 doc('{"x":0,"y":0,"on":true}'),
                 "unexpected: 'on' (did you mean "
                 "'onCurve'?)")):
            code, msg = outline_error(data)
            check(f"outline hint {label}",
                  code == "TH070" and needle in msg,
                  msg[-180:])
        # offCurve must not draw the flipping rename.
        code, msg = outline_error(
            doc('{"x":0,"y":0,"offCurve":true}'))
        check("outline offCurve: no rename suggestion",
              "did you mean 'onCurve'" not in msg,
              msg[-180:])
        # An unknown type kind keeps the plain field diff.
        code, msg = outline_error(
            doc('{"x":0,"y":0,"type":"smooth"}'))
        check("outline type smooth: plain diff kept",
              code == "TH070" and "missing: onCurve" in msg
              and "instead of 'type'" not in msg,
              msg[-180:])
        # type beside onCurve keeps the compiler142
        # removal hint.
        code, msg = outline_error(
            doc('{"x":0,"y":0,"onCurve":true,'
                '"type":"line"}'))
        check("outline extra type: removal hint kept",
              code == "TH070"
              and "remove the extra field(s)" in msg,
              msg[-180:])

        # --- CLI argument hints ---------------------------
        for label, args, needle in (
                ("--output-dir", ["--output-dir", "out"],
                 "there is no output-dir option"),
                ("--outdir", ["--outdir", "out"],
                 "-o/--output gives the full output path"),
                ("--stdin", ["--stdin"],
                 "giving - as the source file"),
                ("--traceback", ["--traceback"],
                 "the traceback flag is --verbose"),
                ("--settings", ["--settings", "x.toml"],
                 "the config option is --config PATH"),
                ("--out ambiguous", ["--out", "x.ttf"],
                 "the output option is -o/--output"),
                ("band default",
                 ["--selector-band", "default"],
                 "give 'none' for the default band"),
                ("band auto", ["--selector-band", "auto"],
                 "give 'none' for the default band"),
                ("profile new", ["--profile", "new"],
                 "did you mean 'standalone'?"),
                ("format plain-text",
                 ["--format", "plain-text"],
                 "did you mean 'text'?")):
            rc, _out, err = run(
                ["--no-config", hello] + args + ["--check"])
            check(f"CLI hint {label}",
                  rc == 2 and needle in err
                  and "did you mean --output?" not in err,
                  err.strip()[-180:])
        rc, _out, err = run(["--no-config", hello, "--bogus",
                             "--check"])
        check("CLI --bogus: plain message kept",
              rc == 2
              and err.strip().endswith(
                  "unrecognized arguments: --bogus"),
              err.strip()[-160:])

        # --- -o - writes a literal "-" file, with warning -
        dash_dir = tmp / "dash"
        dash_dir.mkdir()
        (dash_dir / "hello.tsharp").write_bytes(
            Path(hello).read_bytes())
        rc, out, err = run(
            ["--no-config", "hello.tsharp", "-o", "-"],
            cwd=dash_dir)
        dash = dash_dir / "-"
        check("CLI -o -: warning + literal file",
              rc == 0 and dash.is_file()
              and "file literally named '-'" in err
              and hashlib.sha256(dash.read_bytes())
              .hexdigest()
              == "9d2643200f39f2b7356ff70b84173395e4befa2e"
                 "69bff87dfb8edf9a2f4a2004",
              err.strip()[-200:])
        rc, out, err = run(
            ["--no-config", "hello.tsharp", "-o", "-",
             "--format", "json"], cwd=dash_dir)
        doc_json = json.loads(out) if rc == 0 else {}
        check("CLI -o - JSON output_warning",
              rc == 0
              and "not stdout" in
              doc_json.get("output_warning", "")
              and doc_json.get("warnings")
              == [doc_json.get("output_warning")],
              out[-200:])
        rc, out, err = run(
            ["--no-config", "hello.tsharp", "-o", "./-"],
            cwd=dash_dir)
        check("CLI -o ./-: no warning",
              rc == 0 and "warning" not in err,
              err.strip()[-200:])
        dash.unlink()
        rc, out, err = run(
            ["--no-config", "hello.tsharp", "-o", "-",
             "--check"], cwd=dash_dir)
        check("CLI -o - --check: silent, no file",
              rc == 0 and "warning" not in err
              and not dash.exists(), err.strip()[-200:])

        # --- floor-division fast paths: same results ------
        def floor(src, needle, start=0):
            pos = src.encode().index(needle, start)
            return truesharp._floor_div_comment_position(
                src, "TH001", pos)

        prose = ('glyph("A") { x = 0; } // head note\n'
                 'glyph("B") { x = 1; } // note about B\n'
                 '  y = ;\n}\n')
        check("floordiv prose prev is None",
              floor(prose, b"y = ;") is None)
        mid = prose.replace("y = ;", "y = @;")
        check("floordiv mid-line is None",
              floor(mid, b"@") is None)
        cause = ('glyph("H") {\n  y = 7 // 2;\n}\n')
        found = floor(cause, b"}", 20)
        check("floordiv diag cause still relocates",
              found is not None and found[0][0] == 2,
              repr(found))
        ext = ('glyph("H") {\n  y = 7 // z + 1; }\n}\n')
        found = truesharp._floor_div_comment_position(
            ext, "TH001", ext.encode().rindex(b"}"))
        check("floordiv extension cause still relocates",
              found is not None and found[0][0] == 2,
              repr(found))
        block = ('/* head */\n'
                 'glyph("B") { x = 1; } // note about B\n'
                 '  y = ;\n}\n')
        check("floordiv block-before prose is None",
              floor(block, b"y = ;") is None)
        in_string = ('glyph("H") {\n  s = "a // 2";\n'
                     '  y = ;\n}\n')
        check("floordiv // in string is None",
              floor(in_string, b"y = ;") is None)
        unterminated = ('glyph("H") {\n'
                        '  s = "open // z + 1; }\n'
                        '  y = ;\n}\n')
        check("floordiv unterminated string is None",
              floor(unterminated, b"y = ;") is None)
        early = ('glyph("H") {\n  y = ;\n}\n'
                 'glyph("B") { x = 1; } // note\n')
        check("floordiv comments-after is None",
              floor(early, b"y = ;") is None)
        for tail, want in (
                (" y + 1; }", True), (" 2; }", True),
                (" y; }", True), (" f(y); }", True),
                (" a . b; }", True), ("= 2 }", True),
                (" y > 1) {", True),
                (" note about glyphs here", False),
                (" 2.5 funits; }", False),
                (" y }", False), (" 'x'; }", False),
                (" TODO fix this", False)):
            check(f"expr_tail {tail!r}",
                  truesharp._floor_div_expr_tail(tail)
                  is want)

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
    print(f"test_compiler143_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
