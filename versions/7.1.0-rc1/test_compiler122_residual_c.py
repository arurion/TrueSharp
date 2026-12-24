#!/usr/bin/env python3
"""compiler122 residual C (CLI/entry): --format json usage errors.

Post-parse usage errors already emitted the JSON summary with an
"error" field (exit 2), but argparse-level usage errors (unknown
flag, bad choice/type, missing value/source, extra positional)
printed usage text to stderr even when --format json was given,
so a machine consumer got no JSON for exactly the exit-2 class
(gemini-verification-2026-12-24.md pending item C4).  The fix
honors an explicit CLI --format json at parse time; text mode
and --help/--version stay as they were.  compiler123 then
extended this to a config-file format = "json" (the residual
recorded here), so the one config-file expectation below was
followed to JSON in integration -- that is the correction
target itself, not an expectation relaxation.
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
HELLO = str(ROOT / "examples" / "hello.tsharp")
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


def check_json_usage(name, args, needle):
    rc, out, err = run(args)
    doc = json_doc(out)
    check(name,
          rc == 2 and doc is not None and doc.get("ok") is False
          and doc.get("diagnostics") == []
          and doc.get("config") is None
          and needle in (doc.get("error") or "")
          and err == "",
          f"rc={rc} out={out.strip()[:120]!r} err={err.strip()[:80]!r}")


def check_text_usage(name, args, needle):
    rc, out, err = run(args)
    check(name,
          rc == 2 and out == "" and "usage: truesharp" in err
          and needle in err,
          f"rc={rc} out={out.strip()[:80]!r} err_tail="
          f"{err.strip().splitlines()[-1][:100] if err.strip() else ''!r}")


def main():
    # --- argparse-level usage errors under --format json -> JSON ---
    check_json_usage("json unknown flag",
                     ["--format", "json", "--bogus", HELLO],
                     "unrecognized arguments: --bogus")
    check_json_usage("json unknown flag before --format",
                     ["--bogus", "--format", "json", HELLO],
                     "unrecognized arguments: --bogus")
    check_json_usage("json --format=json form",
                     ["--format=json", "--bogus", HELLO],
                     "unrecognized arguments: --bogus")
    check_json_usage("json abbreviated --form",
                     ["--form", "json", "--bogus", HELLO],
                     "unrecognized arguments: --bogus")
    check_json_usage("json bad type value",
                     [HELLO, "--format", "json",
                      "--selector-band", "abc"],
                     "--selector-band")
    check_json_usage("json bad choice",
                     [HELLO, "--format", "json", "--profile", "bogus"],
                     "invalid choice: 'bogus'")
    check_json_usage("json missing source",
                     ["--format", "json"],
                     "required: source")
    check_json_usage("json extra positional",
                     ["--format", "json", "a.tsharp", "b.tsharp"],
                     "unrecognized arguments: b.tsharp")
    check_json_usage("json missing option value",
                     ["--format", "json", "--output"],
                     "expected one argument")
    check_json_usage("json unknown short flag",
                     ["--format", "json", "-x", HELLO],
                     "unrecognized arguments: -x")
    check_json_usage("json boolean flag with explicit value",
                     ["--format", "json", "--check=maybe", HELLO],
                     "ignored explicit argument 'maybe'")
    check_json_usage("json last --format wins (text then json)",
                     ["--format", "text", "--format", "json",
                      "--bogus", HELLO],
                     "unrecognized arguments: --bogus")

    # --- text mode and non-json requests keep stock usage output ---
    check_text_usage("text unknown flag unchanged",
                     ["--bogus", HELLO],
                     "unrecognized arguments: --bogus")
    check_text_usage("json then text: last --format wins",
                     ["--format", "json", "--format", "text",
                      "--bogus", HELLO],
                     "unrecognized arguments: --bogus")
    check_text_usage("invalid --format value stays text",
                     ["--format", "yaml", HELLO],
                     "invalid choice: 'yaml'")
    check_text_usage("json then invalid --format stays text",
                     ["--format", "json", "--format", "yaml", HELLO],
                     "invalid choice: 'yaml'")
    check_text_usage("--format without value stays text",
                     ["--format"],
                     "expected one argument")
    check_text_usage("--format followed by flag stays text",
                     ["--format", "--bogus", HELLO],
                     "expected one argument")
    check_text_usage("--format after -- is positional, stays text",
                     ["--", "--format", "json"],
                     "unrecognized arguments: json")

    # --- --help / --version are not errors: stay text, exit 0 ---
    rc, out, err = run(["--format", "json", "--help"])
    check("json + --help stays text exit0",
          rc == 0 and out.startswith("usage: truesharp") and err == "")
    rc, out, err = run(["--format", "json", "--version"])
    check("json + --version stays text exit0",
          rc == 0 and out.startswith("TrueSharp ") and err == "")

    # --- config-file format shapes parse errors (compiler123) ---
    # Expectation followed in compiler123 integration: this was
    # the recorded residual itself, not an expectation relaxation.
    with tempfile.TemporaryDirectory() as td:
        cfg = Path(td) / "truesharp.toml"
        cfg.write_text('format = "json"\n')
        rc, out, err = run([HELLO, "--config", str(cfg), "--bogus"])
        doc = json_doc(out) or {}
        check("config format=json + unknown flag is json (compiler123)",
              rc == 2 and doc.get("ok") is False
              and doc.get("diagnostics") == []
              and doc.get("config") == str(cfg.resolve())
              and "unrecognized arguments: --bogus" in (doc.get("error") or "")
              and err == "",
              f"rc={rc} out={out.strip()[:160]!r} err={err.strip()[:80]!r}")

        # --- normal input: bytes and summaries unchanged ---
        out1, out2 = Path(td) / "a.ttf", Path(td) / "b.ttf"
        rc1, so1, _ = run([HELLO, "--no-config", "-o", str(out1)])
        rc2, so2, _ = run([HELLO, "--no-config", "--format", "json",
                           "-o", str(out2)])
        doc = json_doc(so2) or {}
        check("normal standalone ok text+json, byte-identical output",
              rc1 == 0 and rc2 == 0 and doc.get("ok") is True
              and out1.read_bytes() == out2.read_bytes()
              and hashlib.sha256(out1.read_bytes()).hexdigest()
              == "9d2643200f39f2b7356ff70b84173395e4befa2e69bff87"
                 "dfb8edf9a2f4a2004",
              so1.strip()[:100])
        rc, out, err = run([HELLO, "--no-config", "--format", "json",
                            "--check"])
        doc = json_doc(out) or {}
        check("normal json --check ok",
              rc == 0 and doc.get("ok") is True and err == "")

    # post-parse usage error shape is the reference the parse-level
    # JSON mirrors (same keys, plus profile/source once known)
    rc, out, err = run([HELLO, "--format", "json",
                        "--selector-band", "-1"])
    doc = json_doc(out) or {}
    check("post-parse json usage error unchanged",
          rc == 2 and doc.get("ok") is False
          and "non-negative" in (doc.get("error") or "") and err == "")

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
