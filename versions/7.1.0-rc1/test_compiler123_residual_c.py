#!/usr/bin/env python3
"""compiler123 residual C (CLI/entry): config-file format=json.

compiler122 made argparse-level usage errors honor a CLI
--format json, but a valid config file's format = "json" (the
only format source) still got usage text on stderr for the
same exit-2 class, while post-parse usage errors under the
same config already emitted the JSON summary.  The fix shapes
parse errors by the format in effect (CLI > config > text),
with one boundary: only a config that loads and validates in
full may shape the error, so an invalid config's own format
stays inert exactly as it does for config-load errors.
(compiler124 moved that boundary: a uniquely declared
format = "json" now shapes errors even when other keys fail
validation; the unknown-key case below follows that fix,
while TOML-syntax and format-enum cases stay text.)

Also pins the glyph(" ") determination: acceptance is correct
(spec 5.2.5 binds a single-character glyph name to its code
point, U+0020 here; 5.2.7 lists space among the characters
converted for post names), so no rejection is added.  The
generated post name itself (' ' instead of uni0020) is the
generation-side normalization residual recorded since
compiler114/115 and is deliberately not asserted here.
Not a GA/freeze/completion declaration.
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
HELLO_TEXT = (ROOT / "examples" / "hello.tsharp").read_text()
RESULTS = []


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


def check_json_usage(name, args, needle, config, cwd=None):
    rc, out, err = run(args, cwd=cwd)
    doc = json_doc(out)
    check(name,
          rc == 2 and doc is not None and doc.get("ok") is False
          and doc.get("diagnostics") == []
          and doc.get("config") == config
          and needle in (doc.get("error") or "")
          and err == "",
          f"rc={rc} out={out.strip()[:120]!r} err={err.strip()[:80]!r}")


def check_text_usage(name, args, needle, cwd=None):
    rc, out, err = run(args, cwd=cwd)
    check(name,
          rc == 2 and out == "" and "usage: truesharp" in err
          and needle in err,
          f"rc={rc} out={out.strip()[:80]!r} err_tail="
          f"{err.strip().splitlines()[-1][:100] if err.strip() else ''!r}")


def main():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        jsondir = td / "jsondir"
        jsondir.mkdir()
        jcfg = jsondir / "truesharp.toml"
        jcfg.write_text('format = "json"\n')
        jsrc = jsondir / "a.tsharp"
        jsrc.write_text(HELLO_TEXT)
        jcfg_resolved = str(jcfg.resolve())

        textdir = td / "textdir"
        textdir.mkdir()
        tcfg = textdir / "truesharp.toml"
        tcfg.write_text('format = "text"\n')
        tsrc = textdir / "a.tsharp"
        tsrc.write_text(HELLO_TEXT)

        nocfg = td / "nocfg"
        nocfg.mkdir()
        nsrc = nocfg / "a.tsharp"
        nsrc.write_text(HELLO_TEXT)

        sub = jsondir / "sub"
        sub.mkdir()
        ssrc = sub / "a.tsharp"
        ssrc.write_text(HELLO_TEXT)

        # --- config format=json shapes argparse errors as JSON ---
        check_json_usage("explicit --config json + unknown flag",
                         [str(nsrc), "--config", str(jcfg), "--bogus"],
                         "unrecognized arguments: --bogus",
                         jcfg_resolved, cwd=nocfg)
        check_json_usage("discovered cwd config + unknown flag",
                         [str(nsrc), "--bogus"],
                         "unrecognized arguments: --bogus",
                         jcfg_resolved, cwd=jsondir)
        check_json_usage("discovered source-dir config + unknown flag",
                         [str(jsrc), "--bogus"],
                         "unrecognized arguments: --bogus",
                         jcfg_resolved, cwd=nocfg)
        check_json_usage("source parent upward discovery",
                         [str(ssrc), "--bogus"],
                         "unrecognized arguments: --bogus",
                         jcfg_resolved, cwd=nocfg)
        check_json_usage("cwd upward discovery + missing source",
                         [], "required: source",
                         jcfg_resolved, cwd=sub)
        check_json_usage("unknown flag before source (discovery)",
                         ["--bogus", str(jsrc)],
                         "unrecognized arguments: --bogus",
                         jcfg_resolved, cwd=nocfg)
        check_json_usage("config json + extra positional",
                         [str(jsrc), "extra.tsharp"],
                         "unrecognized arguments: extra.tsharp",
                         jcfg_resolved, cwd=nocfg)
        check_json_usage("config json + bad choice",
                         [str(jsrc), "--profile", "bogus"],
                         "invalid choice: 'bogus'",
                         jcfg_resolved, cwd=nocfg)
        check_json_usage("config json + bad type value",
                         [str(jsrc), "--selector-band", "abc"],
                         "--selector-band",
                         jcfg_resolved, cwd=nocfg)
        check_json_usage("config json + missing option value",
                         [str(jsrc), "--output"],
                         "expected one argument",
                         jcfg_resolved, cwd=nocfg)
        check_json_usage("config json + unknown short flag",
                         [str(jsrc), "-x"],
                         "unrecognized arguments: -x",
                         jcfg_resolved, cwd=nocfg)
        check_json_usage("config json + boolean explicit value",
                         [str(jsrc), "--check=maybe"],
                         "ignored explicit argument 'maybe'",
                         jcfg_resolved, cwd=nocfg)
        check_json_usage("abbreviated --con selects json config",
                         [str(nsrc), "--con", str(jcfg), "--bogus"],
                         "unrecognized arguments: --bogus",
                         jcfg_resolved, cwd=nocfg)
        check_json_usage("last --config wins (text then json)",
                         [str(nsrc), "--config", str(tcfg),
                          "--config", str(jcfg), "--bogus"],
                         "unrecognized arguments: --bogus",
                         jcfg_resolved, cwd=nocfg)
        check_json_usage("-qo value consumed, source discovery",
                         ["-qo", str(nocfg / "out.ttf"),
                          str(jsrc), "--bogus"],
                         "unrecognized arguments: --bogus",
                         jcfg_resolved, cwd=nocfg)
        check_json_usage("stdin source, cwd config json",
                         ["-", "--bogus"],
                         "unrecognized arguments: --bogus",
                         jcfg_resolved, cwd=jsondir)
        check_json_usage("--format after -- is positional, config json",
                         ["--", "--format", "json"],
                         "unrecognized arguments: json",
                         jcfg_resolved, cwd=jsondir)
        check_json_usage("ambiguous --c under cwd config json",
                         ["--c", str(jcfg), str(jsrc)],
                         "ambiguous option: --c",
                         jcfg_resolved, cwd=jsondir)

        # post-parse usage error under the same config is the
        # reference shape the parse-level JSON mirrors
        check_json_usage("post-parse config-json usage error unchanged",
                         [str(jsrc), "--selector-band", "-1"],
                         "non-negative", jcfg_resolved, cwd=nocfg)

        # --- CLI / explicit selection beats the config ---
        check_text_usage("CLI --format text beats config json",
                         [str(jsrc), "--format", "text", "--bogus"],
                         "unrecognized arguments: --bogus", cwd=nocfg)
        check_text_usage("CLI invalid --format beats config json",
                         [str(jsrc), "--format", "yaml"],
                         "invalid choice: 'yaml'", cwd=nocfg)
        check_text_usage("CLI --format missing value beats config json",
                         [str(jsrc), "--format"],
                         "expected one argument", cwd=nocfg)
        check_text_usage("--no-config disables discovered json",
                         [str(jsrc), "--no-config", "--bogus"],
                         "unrecognized arguments: --bogus", cwd=jsondir)
        check_text_usage("abbreviated --no-co disables discovered json",
                         [str(jsrc), "--no-co", "--bogus"],
                         "unrecognized arguments: --bogus", cwd=jsondir)
        check_text_usage("--config json + --no-config stays text",
                         [str(nsrc), "--config", str(jcfg),
                          "--no-config", "--bogus"],
                         "unrecognized arguments: --bogus", cwd=nocfg)
        check_text_usage("explicit text config beats discovered json",
                         [str(jsrc), "--config", str(tcfg), "--bogus"],
                         "unrecognized arguments: --bogus", cwd=jsondir)
        check_text_usage("nonexistent explicit config, no fallback",
                         [str(jsrc), "--config", str(td / "nope.toml"),
                          "--bogus"],
                         "unrecognized arguments: --bogus", cwd=jsondir)
        check_text_usage("--config= empty stays text",
                         [str(jsrc), "--config=", "--bogus"],
                         "unrecognized arguments: --bogus", cwd=jsondir)
        check_text_usage("last --config wins (json then text)",
                         [str(nsrc), "--config", str(jcfg),
                          "--config", str(tcfg), "--bogus"],
                         "unrecognized arguments: --bogus", cwd=nocfg)
        check_text_usage("option value in jsondir is not the source",
                         ["-o", str(jsondir / "out.ttf"),
                          str(nsrc), "--bogus"],
                         "unrecognized arguments: --bogus", cwd=nocfg)
        check_text_usage("discovered text config stays text",
                         [str(tsrc), "--bogus"],
                         "unrecognized arguments: --bogus", cwd=nocfg)
        check_text_usage("no config anywhere stays text",
                         [str(nsrc), "--bogus"],
                         "unrecognized arguments: --bogus", cwd=nocfg)

        # --- compiler124: declared format in a semantically
        # invalid config shapes errors; undeclared stays text ---
        bad = td / "bad.toml"
        bad.write_text('format = "json"\nunknown_key = 1\n')
        check_json_usage("invalid config (unknown key) declared json",
                         [str(nsrc), "--config", str(bad), "--bogus"],
                         "unrecognized arguments: --bogus",
                         str(bad.resolve()), cwd=nocfg)
        bad.write_text('format = "json"\n[modify\n')
        check_text_usage("invalid config (TOML syntax) stays text",
                         [str(nsrc), "--config", str(bad), "--bogus"],
                         "unrecognized arguments: --bogus", cwd=nocfg)
        bad.write_text('format = "yaml"\n')
        check_text_usage("invalid config (format enum) stays text",
                         [str(nsrc), "--config", str(bad), "--bogus"],
                         "unrecognized arguments: --bogus", cwd=nocfg)
        # ...but a CLI --format json still shapes it (compiler122),
        # without reading the config (config: null)
        bad.write_text('format = "json"\nunknown_key = 1\n')
        check_json_usage("CLI json + invalid config: JSON, config null",
                         [str(nsrc), "--config", str(bad),
                          "--format", "json", "--bogus"],
                         "unrecognized arguments: --bogus",
                         None, cwd=nocfg)

        # --- --help / --version are not errors: stay text ---
        rc, out, err = run(["--help"], cwd=jsondir)
        check("config json + --help stays text exit0",
              rc == 0 and out.startswith("usage: truesharp") and err == "")
        rc, out, err = run(["--version"], cwd=jsondir)
        check("config json + --version stays text exit0",
              rc == 0 and out.startswith("TrueSharp ") and err == "")

        # --- normal input: summaries and bytes unchanged ---
        rc, out, err = run([str(jsrc), "--check"], cwd=nocfg)
        doc = json_doc(out) or {}
        check("normal config-json --check ok",
              rc == 0 and doc.get("ok") is True
              and doc.get("config") == jcfg_resolved and err == "")
        out1, out2 = td / "a.ttf", td / "b.ttf"
        rc1, _, _ = run([str(nsrc), "--no-config", "-o", str(out1)],
                        cwd=nocfg)
        rc2, so2, _ = run([str(jsrc), "-o", str(out2)], cwd=nocfg)
        doc = json_doc(so2) or {}
        check("normal standalone byte-identical, config json summary",
              rc1 == 0 and rc2 == 0 and doc.get("ok") is True
              and doc.get("config") == jcfg_resolved
              and out1.read_bytes() == out2.read_bytes()
              and hashlib.sha256(out1.read_bytes()).hexdigest()
              == "9d2643200f39f2b7356ff70b84173395e4befa2e69bff87"
                 "dfb8edf9a2f4a2004")

        # --- glyph(" ") acceptance is spec-correct (see docstring) ---
        body = (" {\n  VerticalPair.Leftmost.AlignToGrid();\n"
                "  HorizontalBar.Middle.AlignToGrid();\n}\n")
        sp = nocfg / "sp.tsharp"
        sp.write_text('glyph(" ")' + body)
        sp_out = nocfg / "sp.ttf"
        rc, out, err = run([str(sp), "--no-config", "--format", "json",
                            "-o", str(sp_out)], cwd=nocfg)
        doc = json_doc(out) or {}
        cmap = {}
        if rc == 0:
            from fontTools.ttLib import TTFont
            font = TTFont(str(sp_out))
            for table in font["cmap"].tables:
                cmap.update(table.cmap)
        check('glyph(" ") accepted, bound to U+0020',
              rc == 0 and doc.get("ok") is True
              and doc.get("glyphs") == [" "]
              and cmap.get(0x20) is not None,
              f"rc={rc} glyphs={doc.get('glyphs')} cmap={cmap}")
        sp.write_text('glyph(" ")' + body + 'glyph("space")' + body)
        rc, out, err = run([str(sp), "--no-config", "--format", "json",
                            "--check"], cwd=nocfg)
        doc = json_doc(out) or {}
        codes = [d.get("code") for d in doc.get("diagnostics", [])]
        check('glyph(" ") + glyph("space") is TH040 (same code point)',
              rc == 1 and codes == ["TH040"], f"rc={rc} codes={codes}")
        sp.write_text('glyph(" ")' + body + 'glyph("uni0020")' + body)
        rc, out, err = run([str(sp), "--no-config", "--format", "json",
                            "--check"], cwd=nocfg)
        doc = json_doc(out) or {}
        codes = [d.get("code") for d in doc.get("diagnostics", [])]
        check('glyph(" ") + glyph("uni0020") is TH050 (post-name clash)',
              rc == 1 and codes == ["TH050"], f"rc={rc} codes={codes}")

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
