#!/usr/bin/env python3
"""compiler124 residual C (CLI/entry): invalid config's format.

compiler123 shaped argparse errors by a config file's
format = "json" only when the whole file validated, and the
config-load error itself was shaped by a CLI --format only.
So a TOML-parseable config declaring format = "json" beside
one semantically invalid key (unknown key, wrong type/enum
elsewhere, bad [modify] entry) demoted both exit-2 reports
to usage/error text, even though the declared format is
unambiguous and a valid file with the same declaration
shapes both.  The fix trusts exactly that declaration --
top-level, exactly "json", in a document that parses as
TOML -- for shaping only; no other config value is applied
before the whole file validates.  A declaration in doubt
(TOML syntax error incl. duplicate key, nested format,
non-string/out-of-enum/whitespace-padded value, comment or
string lookalike) shapes nothing and stays text, as do CLI
--format precedence, --no-config, and --help/--version.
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


def check_json_error(name, args, needle, config, cwd=None):
    rc, out, err = run(args, cwd=cwd)
    doc = json_doc(out)
    check(name,
          rc == 2 and doc is not None and doc.get("ok") is False
          and doc.get("diagnostics") == []
          and doc.get("config") == config
          and needle in (doc.get("error") or "")
          and err == "",
          f"rc={rc} out={out.strip()[:140]!r} err={err.strip()[:80]!r}")


def check_text_error(name, args, needle, cwd=None, usage=False):
    rc, out, err = run(args, cwd=cwd)
    check(name,
          rc == 2 and out == "" and needle in err
          and ("usage: truesharp" in err) == usage,
          f"rc={rc} out={out.strip()[:80]!r} "
          f"err_tail={err.strip().splitlines()[-1][:100] if err.strip() else ''!r}")


# Semantically invalid, TOML-parseable, format = "json" declared.
INVALID_JSON = [
    ("unknown top key", 'format = "json"\nunknown_key = 1\n',
     "unknown key 'unknown_key'"),
    ("wrong type elsewhere", 'format = "json"\nquiet = "yes"\n',
     "'quiet' must be a boolean"),
    ("bad enum elsewhere", 'format = "json"\nprofile = "bogus"\n',
     "'profile' must be one of"),
    ("bad modify enum",
     'format = "json"\n[modify]\nmode = "append"\n',
     "'modify.mode' must be one of"),
    ("bad glyphs entry",
     'format = "json"\n[[modify.glyphs]]\nunicode = "A"\n',
     "modify.glyphs[0].unicode"),
    ("modify not a table", 'format = "json"\nmodify = 1\n',
     "'modify' must be a table"),
]

# Declaration itself in doubt: must stay text on both routes.
DOUBTFUL = [
    ("TOML syntax", 'format = "json"\n[modify\n', "invalid TOML"),
    ("duplicate format",
     'format = "json"\nformat = "json"\n', "invalid TOML"),
    ("nested format only", '[modify]\nformat = "json"\n',
     "unknown key 'modify.format'"),
    ("format out of enum",
     'format = "yaml"\nunknown_key = 1\n', "unknown key"),
    ("format non-string", 'format = 1\nunknown_key = 1\n',
     "unknown key"),
    ("format whitespace-padded",
     'format = " json "\nunknown_key = 1\n', "unknown key"),
    ("format text declared",
     'format = "text"\nunknown_key = 1\n', "unknown key"),
    ("comment lookalike", '# format = "json"\nunknown_key = 1\n',
     "unknown key"),
    ("string lookalike",
     'output = "format = \\"json\\""\nunknown_key = 1\n',
     "unknown key"),
]


def main():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        work = td / "work"
        work.mkdir()
        src = work / "a.tsharp"
        src.write_text(HELLO_TEXT)
        cfg = td / "bad.toml"
        cfg_resolved = str(cfg.resolve())

        # --- declared json shapes the config-load error ---
        for label, text, needle in INVALID_JSON:
            cfg.write_text(text)
            check_json_error(f"load error JSON: {label}",
                             [str(src), "--config", str(cfg)],
                             needle, cfg_resolved, cwd=work)
        # --- and the argparse error under the same file ---
        for label, text, _ in INVALID_JSON:
            cfg.write_text(text)
            check_json_error(f"parse error JSON: {label}",
                             [str(src), "--config", str(cfg),
                              "--bogus"],
                             "unrecognized arguments: --bogus",
                             cfg_resolved, cwd=work)

        # discovered (cwd) invalid config, both routes
        proj = td / "proj"
        proj.mkdir()
        psrc = proj / "a.tsharp"
        psrc.write_text(HELLO_TEXT)
        pcfg = proj / "truesharp.toml"
        pcfg.write_text('format = "json"\nunknown_key = 1\n')
        pcfg_resolved = str(pcfg.resolve())
        check_json_error("discovered invalid json: load error",
                         [str(psrc)], "unknown key 'unknown_key'",
                         pcfg_resolved, cwd=proj)
        check_json_error("discovered invalid json: parse error",
                         [str(psrc), "--bogus"],
                         "unrecognized arguments: --bogus",
                         pcfg_resolved, cwd=work)
        check_json_error("discovered invalid json: missing source",
                         [], "required: source",
                         pcfg_resolved, cwd=proj)
        check_json_error("abbreviated --con selects invalid json",
                         [str(src), "--con", str(cfg), "--bogus"],
                         "unrecognized arguments: --bogus",
                         cfg_resolved, cwd=work)

        # shaping only: no other value of the invalid file is
        # applied (output/check in it create nothing, exit 2)
        cfg.write_text('format = "json"\ncheck = true\n'
                       'output = "never.ttf"\nunknown_key = 1\n')
        rc, out, err = run([str(src), "--config", str(cfg)],
                           cwd=work)
        doc = json_doc(out) or {}
        check("invalid config values not applied",
              rc == 2 and doc.get("ok") is False
              and not (td / "never.ttf").exists()
              and not (work / "never.ttf").exists()
              and not (work / "a.ttf").exists(),
              f"rc={rc} out={out.strip()[:100]!r}")

        # --- doubtful declarations stay text on both routes ---
        for label, text, needle in DOUBTFUL:
            cfg.write_text(text)
            check_text_error(f"load error text: {label}",
                             [str(src), "--config", str(cfg)],
                             needle, cwd=work)
            check_text_error(f"parse error text: {label}",
                             [str(src), "--config", str(cfg),
                              "--bogus"],
                             "unrecognized arguments: --bogus",
                             cwd=work, usage=True)

        # --- precedence: CLI and --no-config still win ---
        cfg.write_text('format = "json"\nunknown_key = 1\n')
        check_text_error("CLI --format text beats declared json (load)",
                         [str(src), "--config", str(cfg),
                          "--format", "text"],
                         "unknown key 'unknown_key'", cwd=work)
        check_text_error("CLI --format text beats declared json (parse)",
                         [str(src), "--config", str(cfg),
                          "--format", "text", "--bogus"],
                         "unrecognized arguments: --bogus",
                         cwd=work, usage=True)
        check_text_error("CLI invalid --format beats declared json",
                         [str(src), "--config", str(cfg),
                          "--format", "yaml"],
                         "invalid choice: 'yaml'",
                         cwd=work, usage=True)
        check_text_error("--no-config ignores discovered invalid json",
                         [str(psrc), "--no-config", "--bogus"],
                         "unrecognized arguments: --bogus",
                         cwd=proj, usage=True)
        # CLI json shapes even a doubtful config's load error,
        # and the summary now names the config it is about;
        # at parse stage the CLI alone shapes it (config null,
        # compiler122/123 shape kept).
        cfg.write_text('format = "json"\n[modify\n')
        check_json_error("CLI json + syntax-error config: load JSON",
                         [str(src), "--config", str(cfg),
                          "--format", "json"],
                         "invalid TOML", cfg_resolved, cwd=work)
        check_json_error("CLI json + invalid config: parse JSON null",
                         [str(src), "--config", str(cfg),
                          "--format", "json", "--bogus"],
                         "unrecognized arguments: --bogus",
                         None, cwd=work)

        # --help / --version are not errors: text, exit 0, and
        # the invalid discovered config is not consulted.
        rc, out, err = run(["--help"], cwd=proj)
        check("invalid json config + --help stays text exit0",
              rc == 0 and out.startswith("usage: truesharp")
              and err == "")
        rc, out, err = run(["--version"], cwd=proj)
        check("invalid json config + --version stays text exit0",
              rc == 0 and out.startswith("TrueSharp ") and err == "")

        # --- normal input: summary and bytes unchanged ---
        pcfg.write_text('format = "json"\n')
        rc, out, err = run([str(psrc), "--check"], cwd=work)
        doc = json_doc(out) or {}
        check("normal valid config-json --check ok",
              rc == 0 and doc.get("ok") is True
              and doc.get("config") == pcfg_resolved and err == "")
        out1, out2 = td / "a.ttf", td / "b.ttf"
        rc1, _, _ = run([str(src), "--no-config", "-o", str(out1)],
                        cwd=work)
        rc2, so2, _ = run([str(psrc), "-o", str(out2)], cwd=work)
        doc = json_doc(so2) or {}
        check("normal standalone byte-identical, config json summary",
              rc1 == 0 and rc2 == 0 and doc.get("ok") is True
              and doc.get("config") == pcfg_resolved
              and out1.read_bytes() == out2.read_bytes()
              and hashlib.sha256(out1.read_bytes()).hexdigest()
              == "9d2643200f39f2b7356ff70b84173395e4befa2e69bff87"
                 "dfb8edf9a2f4a2004")

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
