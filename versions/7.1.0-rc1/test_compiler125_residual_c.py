#!/usr/bin/env python3
"""compiler125 residual C (CLI/entry): config/path exceptions.

Config-file content and CLI paths could escape the exit-code
contract (2 usage/IO/config, 3 internal with traceback only
under --verbose) as an uncaught traceback with exit 1:

- a non-UTF-8, deeply nested, or huge-decimal-integer config
  made tomllib raise UnicodeDecodeError / RecursionError /
  ValueError out of cli_config.load(), which main() only
  guarded for ConfigError;
- a config path value with an embedded NUL, an unknown
  ~user, or a symlink loop raised out of expanduser() /
  resolve() during validation;
- a huge hex/octal/binary integer parses, but formatting
  its type error hit Python's int-string conversion limit
  in repr();
- a symlink loop in the CLI -o / --input-font path (or in
  the source path during config discovery) raised
  RuntimeError out of resolve() in main();
- a huge integer literal in the outline JSON made
  json.loads raise ValueError, reported as internal
  error exit 3 instead of the TH070 input diagnostic.

The fix maps exactly those user-input-driven failures to
the existing config/usage error (exit 2), shaped by the
format in effect as compiler122-124 established: a config
whose document does not parse still declares nothing (its
format lookalike shapes neither the load error nor the
parse error; CLI --format json still shapes the load
error), while a TOML-parseable config declaring
format = "json" shapes its semantic path/type error.
Ordinary messages, --check ignoring -o, same-path output
protection, and normal output bytes are unchanged.  The
generation-side post-name normalization form (glyph(" ")
stored as ' ', not uni0020) and guessing a format from a
config whose declaration is undetermined remain residual
FAIL; only glyph(" ") acceptance is pinned here.
Not a GA/freeze/completion declaration.
"""
from __future__ import annotations
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
HELLO_TEXT = (ROOT / "examples" / "hello.tsharp").read_text()
RESULTS = []
HUGE_HEX = "0x" + "f" * 5000


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, cwd=None):
    r = subprocess.run(CLI + args, capture_output=True, text=True,
                       cwd=cwd)
    return r.returncode, r.stdout, r.stderr


def json_doc(out):
    try:
        return json.loads(out)
    except Exception:
        return None


def check_json_error(name, args, needle, config, cwd=None):
    rc, out, err = run(args, cwd=cwd)
    doc = json_doc(out)
    check(name,
          rc == 2 and doc is not None and doc.get("ok") is False
          and doc.get("diagnostics") == []
          and doc.get("config") == config
          and needle in (doc.get("error") or "")
          and err == "" and "Traceback" not in out,
          f"rc={rc} out={out.strip()[:140]!r} err={err.strip()[:80]!r}")


def check_text_error(name, args, needle, cwd=None, usage=False):
    rc, out, err = run(args, cwd=cwd)
    check(name,
          rc == 2 and out == "" and needle in err
          and "Traceback" not in err
          and ("usage: truesharp" in err) == usage,
          f"rc={rc} out={out.strip()[:80]!r} "
          f"err_tail={err.strip().splitlines()[-1][:100] if err.strip() else ''!r}")


def main():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        work = td / "work"
        work.mkdir()
        src = work / "a.tsharp"
        src.write_text(HELLO_TEXT)
        cfg = td / "bad.toml"
        cfg_resolved = str(cfg.resolve())
        os.symlink("loop", td / "loop")

        # --- document does not parse: declaration undetermined,
        # load error is text exit 2 (was traceback exit 1),
        # CLI --format json shapes it, parse error stays text.
        unparseable = [
            ("non-UTF-8", b'format = "json"\n\xff\xfe\n',
             "config file is not valid UTF-8"),
            ("deep array nesting",
             'format = "json"\nx = ' + "[" * 500 + "]" * 500 + "\n",
             "invalid TOML: nesting too deep"),
            ("deep inline table",
             "output = " + "{a = " * 400 + "1" + "}" * 400 + "\n",
             "invalid TOML: nesting too deep"),
            ("huge decimal integer", "x = " + "9" * 5000 + "\n",
             "invalid TOML: Exceeds the limit"),
        ]
        for label, data, needle in unparseable:
            if isinstance(data, bytes):
                cfg.write_bytes(data)
            else:
                cfg.write_text(data)
            check_text_error(f"unparseable config load text: {label}",
                             [str(src), "--config", str(cfg)],
                             needle, cwd=work)
            check_json_error(f"unparseable config CLI json: {label}",
                             [str(src), "--config", str(cfg),
                              "--format", "json"],
                             needle, cfg_resolved, cwd=work)
            check_text_error(f"unparseable config parse text: {label}",
                             [str(src), "--config", str(cfg),
                              "--bogus"],
                             "unrecognized arguments: --bogus",
                             cwd=work, usage=True)

        # discovered unparseable config: same load error, and
        # --help still does not consult it.
        proj = td / "proj"
        proj.mkdir()
        psrc = proj / "a.tsharp"
        psrc.write_text(HELLO_TEXT)
        (proj / "truesharp.toml").write_bytes(b"\xff\xfe\n")
        check_text_error("discovered non-UTF-8 config load text",
                         [str(psrc)], "config file is not valid UTF-8",
                         cwd=proj)
        rc, out, err = run(["--help"], cwd=proj)
        check("discovered non-UTF-8 config + --help stays text exit0",
              rc == 0 and out.startswith("usage: truesharp")
              and err == "")

        # --- TOML-parseable, format = "json" declared: semantic
        # path/type failures shape as JSON (compiler124), and
        # no longer crash while being reported.
        declared_json = [
            ("embedded NUL output path",
             'format = "json"\noutput = "a\\u0000b.ttf"\n',
             "'output' is not a usable path: embedded null byte"),
            ("unknown ~user output path",
             'format = "json"\noutput = "~nosuchuser12345/x.ttf"\n',
             "'output' is not a usable path"),
            ("symlink-loop relative output path",
             'format = "json"\noutput = "loop/x.ttf"\n',
             "'output' is not a usable path: Symlink loop"),
            ("huge hex wrong-type output",
             f'format = "json"\noutput = {HUGE_HEX}\n',
             "'output' must be a non-empty string, "
             "got int <int with 20000 bits>"),
        ]
        # loop/ must sit beside the config for the relative case
        for label, text, needle in declared_json:
            cfg.write_text(text)
            check_json_error(f"declared json load JSON: {label}",
                             [str(src), "--config", str(cfg)],
                             needle, cfg_resolved, cwd=work)
            check_json_error(f"declared json parse JSON: {label}",
                             [str(src), "--config", str(cfg),
                              "--bogus"],
                             "unrecognized arguments: --bogus",
                             cfg_resolved, cwd=work)

        # --- same failures without a json declaration: text.
        semantic_text = [
            ("embedded NUL absolute modify.input",
             '[modify]\ninput = "/tmp/a\\u0000b.ttf"\n',
             "'modify.input' is not a usable path"),
            ("symlink-loop absolute output",
             f'output = "{td}/loop/x.ttf"\n',
             "'output' is not a usable path: Symlink loop"),
            ("symlink-loop absolute modify.input",
             f'[modify]\ninput = "{td}/loop/base.ttf"\n',
             "'modify.input' is not a usable path: Symlink loop"),
            ("unknown ~user outline_font",
             'outline_font = "~nosuchuser12345/x.ttf"\n',
             "'outline_font' is not a usable path"),
            ("huge hex quiet",
             f"quiet = {HUGE_HEX}\n",
             "'quiet' must be a boolean (true/false), "
             "got int <int with 20000 bits>"),
            ("huge hex unicode",
             f"[[modify.glyphs]]\nunicode = {HUGE_HEX}\n",
             "must be a valid code point, "
             "got <int with 20000 bits>"),
            ("huge hex in list value",
             f"output = [{HUGE_HEX}]\n",
             "got list <list value>"),
            ("huge hex modify section",
             f"modify = {HUGE_HEX}\n",
             "'modify' must be a table ([modify]), "
             "got int <int with 20000 bits>"),
            ("huge binary output",
             "output = 0b" + "1" * 20000 + "\n",
             "got int <int with 20000 bits>"),
        ]
        for label, text, needle in semantic_text:
            cfg.write_text(text)
            check_text_error(f"semantic config load text: {label}",
                             [str(src), "--config", str(cfg)],
                             needle, cwd=work)

        # huge-but-valid config integers keep their acceptance
        # where they were accepted (standalone: inert).
        for label, text in [
                ("huge hex selector_band",
                 f"[modify]\nselector_band = {HUGE_HEX}\n"),
                ("huge hex gid",
                 f"[[modify.glyphs]]\ngid = {HUGE_HEX}\n")]:
            cfg.write_text(text)
            rc, out, err = run([str(src), "--config", str(cfg),
                                "--check"], cwd=work)
            check(f"standalone acceptance kept: {label}",
                  rc == 0 and "check only" in out and err == "",
                  f"rc={rc} err={err.strip()[:80]!r}")

        # --- CLI paths that do not resolve: usage error exit 2.
        check_text_error("CLI output symlink loop",
                         [str(src), "--no-config", "-o",
                          str(td / "loop" / "x.ttf")],
                         "cannot resolve path: Symlink loop", cwd=work)
        check_json_error("CLI output symlink loop json",
                         [str(src), "--no-config", "-o",
                          str(td / "loop" / "x.ttf"),
                          "--format", "json"],
                         "cannot resolve path: Symlink loop",
                         None, cwd=work)
        check_text_error("CLI input-font symlink loop",
                         [str(src), "--no-config", "--input-font",
                          str(td / "loop" / "base.ttf"),
                          "-o", str(td / "o.ttf")],
                         "cannot resolve path: Symlink loop", cwd=work)
        # --check keeps ignoring -o, loop or not.
        rc, out, err = run([str(src), "--no-config", "-o",
                            str(td / "loop" / "x.ttf"), "--check"],
                           cwd=work)
        check("output symlink loop ignored under --check",
              rc == 0 and "check only" in out and err == "")
        # source symlink loop: discovery and --no-config now
        # report the same read error.
        for label, extra in [("discovery", []),
                             ("no-config", ["--no-config"])]:
            check_text_error(f"source symlink loop ({label})",
                             [str(td / "loop" / "a.tsharp"),
                              "--check"] + extra,
                             "cannot read source:", cwd=work)
        # deleted cwd: discovery from the source side still
        # works instead of crashing on Path.cwd().
        gone = td / "gone"
        gone.mkdir()
        script = (f"cd {gone} && rmdir {gone} && exec "
                  f"{sys.executable} {ROOT / 'truesharp.py'} "
                  f"{src} --check")
        r = subprocess.run(["bash", "-c", script],
                           capture_output=True, text=True)
        check("deleted cwd discovery still runs",
              r.returncode == 0 and "check only" in r.stdout
              and "Traceback" not in r.stderr,
              f"rc={r.returncode} err={r.stderr.strip()[:80]!r}")

        # --- outline JSON content: same input-error class ---
        oj = work / "o.json"
        for label, data in [
                ("huge integer unitsPerEm",
                 '{"unitsPerEm": ' + "9" * 5000 + ', "glyphs": {}}'),
                ("huge integer coordinate",
                 '{"unitsPerEm": 2048, "glyphs": {"A": '
                 '{"contours": [[{"x": ' + "9" * 5000 +
                 ', "y": 0, "onCurve": true}]]}}}'),
                ("deep nesting", "[" * 5000 + "]" * 5000)]:
            oj.write_text(data)
            rc, out, err = run([str(src), "--no-config",
                                "--outline-json", str(oj),
                                "--format", "json", "--check"],
                               cwd=work)
            doc = json_doc(out) or {}
            codes = [d.get("code")
                     for d in doc.get("diagnostics", [])]
            check(f"outline JSON TH070 not internal: {label}",
                  rc == 1 and codes == ["TH070"] and err == "",
                  f"rc={rc} codes={codes} err={err.strip()[:80]!r}")

        # --- unchanged protections and ordinary messages ---
        check_text_error("output = source still refused",
                         [str(src), "--no-config", "-o", str(src)],
                         "output must differ from the source file",
                         cwd=work)
        cfg.write_text("unknown_key = 1\n")
        rc, out, err = run([str(src), "--config", str(cfg)], cwd=work)
        check("ordinary unknown-key message unchanged",
              rc == 2 and out == "" and err ==
              f"truesharp: error: config {cfg}: unknown key "
              "'unknown_key'; allowed: check, format, outline_font, "
              "outline_json, output, profile, quiet, verbose\n",
              f"rc={rc} err={err.strip()[:120]!r}")
        cfg.write_text('quiet = "yes"\n')
        rc, out, err = run([str(src), "--config", str(cfg)], cwd=work)
        check("ordinary wrong-type message unchanged",
              rc == 2 and out == "" and err ==
              f"truesharp: error: config {cfg}: 'quiet' must be a "
              "boolean (true/false), got str 'yes'\n",
              f"rc={rc} err={err.strip()[:120]!r}")

        # --- normal input: summary and bytes unchanged ---
        (proj / "truesharp.toml").write_text('format = "json"\n')
        pcfg_resolved = str((proj / "truesharp.toml").resolve())
        rc, out, err = run([str(psrc), "--check"], cwd=work)
        doc = json_doc(out) or {}
        check("normal valid config-json --check ok",
              rc == 0 and doc.get("ok") is True
              and doc.get("config") == pcfg_resolved and err == "")
        out1 = td / "a.ttf"
        rc, out, err = run([str(src), "--no-config", "-o", str(out1)],
                           cwd=work)
        check("normal standalone byte-identical",
              rc == 0 and err == ""
              and hashlib.sha256(out1.read_bytes()).hexdigest()
              == "9d2643200f39f2b7356ff70b84173395e4befa2e69bff87"
                 "dfb8edf9a2f4a2004")

        # glyph(" ") acceptance is spec-correct; its generated
        # post name form is the residual, not asserted here.
        sp = work / "sp.tsharp"
        sp.write_text('glyph(" ") {\n'
                      "  VerticalPair.Leftmost.AlignToGrid();\n"
                      "  HorizontalBar.Middle.AlignToGrid();\n}\n")
        rc, out, err = run([str(sp), "--no-config", "--format",
                            "json", "--check"], cwd=work)
        doc = json_doc(out) or {}
        check('glyph(" ") still accepted (post form residual)',
              rc == 0 and doc.get("ok") is True
              and doc.get("glyphs") == [" "],
              f"rc={rc} glyphs={doc.get('glyphs')}")

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
