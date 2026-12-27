#!/usr/bin/env python3
"""compiler134 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- A mistyped enum value (--profile standalon, --mode
  keep_append, --format JSON) and a case-flipped short option
  (-Q, -O) name the intended spelling; unrelated values
  (bogus, yaml, -x) keep the stock usage message.
- A mistyped file name (source / input font / outline /
  config) suggests the close name in the same directory; a
  directory given where a file is required is reported as
  "is not a file", not "not found".
- The output path may not overwrite the config file that
  shaped the run (it is an input, like the source / input
  font / outline input); --check still ignores -o.
- Performance, result unchanged: the diagnostic catalog
  (spec scan) loads lazily on first describe(), the band
  fallback derives each (declaration, selector) band once
  however often it is used, and text diagnostics share one
  _line_col and skip the JSON-only summary entry.  Measured
  values are in reports/compiler134-d.md; this suite pins
  the behavior, not timings.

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
    import diag_catalog
    import truesharp

    hello = str(ROOT / "examples" / "hello.tsharp")

    # --- mistyped enum values / short options -------------------
    for label, args, needle in (
            ("profile typo",
             ["--no-config", hello, "--profile", "standalon"],
             "(did you mean 'standalone'?)"),
            ("mode underscore",
             ["--no-config", hello, "--mode", "keep_append"],
             "(did you mean 'keep-append'?)"),
            ("format case",
             ["--no-config", hello, "--format", "JSON"],
             "(did you mean 'json'?)"),
            ("stab prefix",
             ["--no-config", hello, "--stab-host-time", "relocat"],
             "(did you mean 'relocate'?)"),
            ("short -Q", ["--no-config", "-Q", hello],
             "(did you mean -q?)"),
            ("short -O", ["--no-config", "-O", "out.ttf", hello],
             "(did you mean -o?)")):
        rc, _out, err = run(args)
        check(f"usage suggestion {label}",
              rc == 2 and needle in err, err.strip()[-200:])
    for label, args in (
            ("profile bogus",
             ["--no-config", hello, "--profile", "bogus"]),
            ("format yaml",
             ["--no-config", hello, "--format", "yaml"]),
            ("short -x", ["--no-config", "-x", hello])):
        rc, _out, err = run(args)
        check(f"usage no suggestion {label}",
              rc == 2 and "did you mean" not in err,
              err.strip()[-200:])
    rc, out, _err = run(["--no-config", hello, "--format", "json",
                         "--profile", "modfy"])
    doc = json.loads(out) if out.strip() else {}
    check("usage suggestion in JSON error",
          rc == 2 and "(did you mean 'modify'?)" in
          (doc.get("error") or ""), out.strip()[-200:])

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        src = tmp / "hello.tsharp"
        src.write_text(Path(hello).read_text(encoding="utf-8"),
                       encoding="utf-8")
        (tmp / "DejaVuSans.ttf").write_bytes(b"not a font")
        (tmp / "outline-H.json").write_text("{}", encoding="utf-8")
        (tmp / "truesharp.toml").write_text('format = "text"\n',
                                            encoding="utf-8")

        # --- mistyped file names --------------------------------
        rc, _out, err = run(["--no-config",
                             str(tmp / "hello.tshrp"), "--check"])
        check("source typo suggests sibling",
              rc == 2 and "did you mean" in err
              and "hello.tsharp" in err, err.strip()[-200:])
        rc, _out, err = run(["--no-config", str(src),
                             "--input-font",
                             str(tmp / "DejaVuSans.tff"),
                             "--check"])
        check("input font typo suggests sibling",
              rc == 2 and "input font not found" in err
              and "DejaVuSans.ttf" in err, err.strip()[-200:])
        rc, _out, err = run(["--no-config", str(src),
                             "--outline-json",
                             str(tmp / "outline-H.jso"),
                             "--check"])
        check("outline typo suggests sibling",
              rc == 2 and "outline input not found" in err
              and "outline-H.json" in err, err.strip()[-200:])
        rc, _out, err = run(["--config", str(tmp / "truesharp.tom"),
                             str(src), "--check"])
        check("config typo suggests sibling",
              rc == 2 and "config file not found" in err
              and "truesharp.toml" in err, err.strip()[-200:])
        rc, _out, err = run(["--no-config",
                             str(tmp / "unrelated-name.tsharp"),
                             "--check"])
        check("unrelated missing source: no suggestion",
              rc == 2 and "did you mean" not in err,
              err.strip()[-200:])

        # --- directory where a file is required -----------------
        for label, args, needle in (
                ("config dir",
                 ["--config", str(tmp), str(src), "--check"],
                 "config file is not a file"),
                ("input font dir",
                 ["--no-config", str(src), "--input-font",
                  str(tmp), "--check"],
                 "input font is not a file"),
                ("outline dir",
                 ["--no-config", str(src), "--outline-json",
                  str(tmp), "--check"],
                 "outline input is not a file")):
            rc, _out, err = run(args)
            check(label, rc == 2 and needle in err,
                  err.strip()[-200:])

        # --- output must not overwrite the config file ----------
        cfg = tmp / "truesharp.toml"
        before = cfg.read_bytes()
        rc, _out, err = run([str(src), "-o", str(cfg)], cwd=tmp)
        check("output over discovered config rejected",
              rc == 2 and "output must differ from the config "
              "file" in err and cfg.read_bytes() == before,
              err.strip()[-200:])
        rc, out, _err = run(["--config", str(cfg), "--format",
                             "json", str(src), "-o", str(cfg)])
        doc = json.loads(out) if out.strip() else {}
        check("output over explicit config rejected (JSON)",
              rc == 2 and "config file" in (doc.get("error") or "")
              and cfg.read_bytes() == before, out.strip()[-200:])
        rc, _out, err = run([str(src), "--check", "-o", str(cfg)],
                            cwd=tmp)
        check("--check still ignores -o over config",
              rc == 0 and cfg.read_bytes() == before,
              err.strip()[-200:])

        # --- normal-input bytes pinned --------------------------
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
            check(f"bytes pinned {label}",
                  rc == 0 and err == "" and out_path.is_file()
                  and hashlib.sha256(
                      out_path.read_bytes()).hexdigest() == digest,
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

    # --- lazy catalog -------------------------------------------
    lazy = truesharp._catalog()
    check("catalog not loaded before first describe",
          lazy._catalog is None)
    described = lazy.describe("TH002")
    eager = diag_catalog.Catalog(
        ROOT / "spec" / "truesharp-spec-7.1.0-rc1-draft.md")
    check("lazy catalog describe equals eager",
          lazy._catalog is not None
          and described == eager.describe("TH002")
          and bool(described["message"]),
          str(described)[:160])

    # --- band fallback derives each candidate once --------------
    if DEJAVU.is_file():
        calls = []
        original = truesharp._band_diagnostic

        def counting(*args, **kwargs):
            calls.append(args)
            return original(*args, **kwargs)

        truesharp._band_diagnostic = counting
        try:
            repeated = ('glyph("x") { ' + " ".join(
                "CapHeight.AlignToGrid();" for _ in range(20))
                + " }")
            band = truesharp._band_diagnostic_fallback(
                repeated, "セレクタ未定義: CapHeight", "modify",
                None, str(DEJAVU), None)
            check("band fallback: 20 uses derive once",
                  len(calls) == 1 and band is not None
                  and band[1]["selector"] == "CapHeight"
                  and band[1]["glyph"] == "x",
                  f"calls={len(calls)} band={str(band)[:160]}")
            calls.clear()
            two = repeated + (' glyph("y") { ' + " ".join(
                "CapHeight.AlignToGrid();" for _ in range(5))
                + " }")
            band = truesharp._band_diagnostic_fallback(
                two, "セレクタ未定義: CapHeight", "modify",
                None, str(DEJAVU), None)
            check("band fallback: repeated candidates still listed",
                  len(calls) == 2 and band is not None
                  and band[1].get("ambiguous") is True
                  and band[1].get("candidate_count") == 2,
                  f"calls={len(calls)} band={str(band)[:200]}")
        finally:
            truesharp._band_diagnostic = original

    # --- text diagnostic rendering unchanged by position reuse --
    src = "// 日本語コメント\t注釈\nglyph(\"H\") { Baseline.ShiftX(1); }\n"
    pos = src.encode("utf-8").index(b"Baseline")

    class Diag:
        code = "TH002"
        phase = "geometry"
        is_warning = False

    diag = Diag()
    diag.pos = pos
    catalog = truesharp._catalog()
    plain = truesharp._format_diag("x.tsharp", src, diag, catalog)
    reused = truesharp._format_diag(
        "x.tsharp", src, diag, catalog,
        position=truesharp._line_col(src, pos))
    check("format_diag position reuse is byte-identical",
          plain == reused and "TH002" in plain)

    # --- docs sync ----------------------------------------------
    cli_ref = (ROOT / "docs" / "cli-reference.md").read_text(
        encoding="utf-8")
    check("docs cli-reference suggestion/config-overwrite",
          "did you mean" in cli_ref
          and "設定ファイル" in cli_ref
          and "上書きしません" in cli_ref)

    passed = sum(1 for _, ok in RESULTS if ok)
    print(f"test_compiler134_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
