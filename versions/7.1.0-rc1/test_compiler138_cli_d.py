#!/usr/bin/env python3
"""compiler138 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- Config TOML slips beyond compiler137 name the fix: junk
  after a complete statement (trailing comma, second
  assignment, // comment, extra ']'), an unclosed
  [[modify.glyphs]] header, all-caps / YAML-style booleans
  (the latter only on boolean keys), and a bare path in
  full (out.ttf, ./out.ttf, C:\\out.ttf) instead of its
  first word.  Semantic slips: selector_band = "none"
  (CLI-only spelling), a code point under glyph name, and
  modify given a non-table.
- Outline JSON slips beyond compiler137: TRUE/yes/no/on/off
  bare literals (but not truex), ';' and '=' delimiters, a
  TOML file passed as outline JSON, and vertex values that
  are bool/null under a coordinate or null/yes/int under
  onCurve.  Codes stay TH070.
- CLI argument slips: --selector-band spellings (1.5,
  20.0, 0x10, 20px, empty), boolean flags given a value
  (--check=true, --check false, --quiet=yes,
  --no-config=false), a second source file, and an option
  after '--'.  Unrelated usage errors keep the stock
  message.  Exit codes stay 2 (0 for normal runs).
- Performance, result unchanged: a whole
  [[modify.glyphs]] list of single-key unicode entries
  converts in one comprehension (anything else falls back
  to the per-entry loop and its exact diagnostics),
  outline-font range validation is fused into the
  coordinate conversion (a short contour or count overflow
  redoes the unfiltered conversion and _check_counts
  raises in its exact order), and glyph resolution fetches
  the AGL table once per borrow and only runs the
  uniXXXX/uXXXXX pattern for names starting with 'u'.
  Measured values are in reports/compiler138-d.md; this
  suite pins the behavior, not timings.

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

        # --- TOML syntax hints --------------------------------
        for label, text, needle in (
                ("trailing junk", 'profile = "standalone" extra\n',
                 "nothing may follow the value on this line"),
                ("trailing comma", 'profile = "standalone",\n',
                 "remove the trailing comma"),
                ("second assignment",
                 '[modify.components]\n'
                 'fpgm = "keep", gasp = "keep"\n',
                 "remove the trailing comma"),
                ("slash comment after value",
                 'profile = "standalone" // note\n',
                 "TOML comments start with #, not //"),
                ("extra bracket", "[modify]]\n",
                 "one ']' too many"),
                ("unclosed array header", "[[modify.glyphs]\n",
                 "close the array-of-tables header with ']]'"),
                ("all-caps boolean", "check = TRUE\n",
                 "write true, not TRUE"),
                ("yaml yes on boolean key", "check = yes\n",
                 "write true, not yes"),
                ("yaml off on boolean key", "quiet = off\n",
                 "write false, not off"),
                ("bare path", "output = out.ttf\n",
                 'paths need quotes: write "out.ttf"'),
                ("bare relative path", "output = ./out.ttf\n",
                 'write "./out.ttf"'),
                ("bare parent path", "output = ../out.ttf\n",
                 'write "../out.ttf"'),
                ("bare windows path", "output = C:\\out.ttf\n",
                 "write 'C:\\out.ttf' in single quotes")):
            err = cfg_error(text)
            check(f"config TOML hint {label}",
                  "invalid TOML:" in err and needle in err,
                  err[-160:])
        # YAML word on a string key keeps the quoting advice.
        err = cfg_error("profile = yes\n")
        check("config yaml word on string key: quoting advice",
              'strings need quotes: write "yes"' in err,
              err[-160:])
        err = cfg_error("= true\n")
        check("config TOML unrecognized: no hint",
              "invalid TOML:" in err and ";" not in err,
              err[-160:])

        # --- config semantic hints ----------------------------
        for label, text, needle in (
                ("selector_band none",
                 '[modify]\nselector_band = "none"\n',
                 "'none' is CLI-only"),
                ("glyph name code point",
                 "[[modify.glyphs]]\nname = 65\n",
                 "for code point 65 write unicode = 65"),
                ("modify not a table", 'modify = "x"\n',
                 "write the settings under a [modify] header")):
            err = cfg_error(text)
            check(f"config semantic hint {label}",
                  needle in err, err[-160:])

        # Whole-list glyph fast path: results and fallback.
        cfg.write_text(
            "".join(f"[[modify.glyphs]]\nunicode = {i}\n"
                    for i in range(100)), encoding="utf-8")
        check("config unicode glyph list unchanged",
              cli_config.load(cfg)["modify"]["glyphs"]
              == [{"unicode": i} for i in range(100)])
        cfg.write_text(
            "[[modify.glyphs]]\nunicode = 65\n"
            '[[modify.glyphs]]\nname = "B"\n'
            "[[modify.glyphs]]\ngid = 3\n", encoding="utf-8")
        check("config mixed glyph list fallback unchanged",
              cli_config.load(cfg)["modify"]["glyphs"]
              == [{"unicode": 65}, {"name": "B"}, {"gid": 3}])
        for label, text, needle in (
                ("bad unicode after good",
                 "[[modify.glyphs]]\nunicode = 65\n"
                 "[[modify.glyphs]]\nunicode = 55296\n",
                 "'modify.glyphs[1].unicode' must be a valid "
                 "code point"),
                ("alias after good",
                 "[[modify.glyphs]]\nunicode = 65\n"
                 "[[modify.glyphs]]\ncodepoint = 66\n",
                 "(did you mean 'unicode'?)"),
                ("combined entry",
                 "[[modify.glyphs]]\nunicode = 65\ngid = 3\n",
                 None)):
            if needle is None:
                cfg.write_text(text, encoding="utf-8")
                check(f"config glyph list {label}",
                      cli_config.load(cfg)["modify"]["glyphs"]
                      == [{"unicode": 65, "gid": 3}])
            else:
                err = cfg_error(text)
                check(f"config glyph list {label}",
                      needle in err, err[-160:])

        # --- outline JSON hints -------------------------------
        oj = tmp / "outline.json"

        def outline_error(text):
            oj.write_text(text, encoding="utf-8")
            try:
                outline_input.load_outline_json(oj)
            except outline_input.OutlineError as e:
                return e.code, e.message
            return "", ""

        def vertex(x="0", on="true"):
            return ('{"unitsPerEm":2048,"glyphs":{"A":'
                    '{"contours":[[{"x":%s,"y":0,'
                    '"onCurve":%s}]]}}}' % (x, on))

        for label, text, needle in (
                ("all-caps boolean", vertex(on="TRUE"),
                 "write true, not TRUE"),
                ("yaml yes", vertex(on="yes"),
                 "write true, not yes"),
                ("yaml off", vertex(on="off"),
                 "write false, not off"),
                ("semicolon delimiter",
                 '{"unitsPerEm":2048;"glyphs":{}}',
                 "JSON separates items with ',', not ';'"),
                ("equals delimiter",
                 '{"unitsPerEm"=2048,"glyphs":{}}',
                 "JSON uses ':'"),
                ("toml passed as json",
                 'profile = "standalone"\n',
                 "this looks like TOML key = value"),
                ("bool coordinate", vertex(x="true"),
                 "true/false is not a coordinate"),
                ("null coordinate", vertex(x="null"),
                 "got null; give an integer coordinate"),
                ("yes onCurve", vertex(on='"yes"'),
                 "write true without quotes"),
                ("null onCurve", vertex(on="null"),
                 "got null; write true or false"),
                ("int onCurve", vertex(on="2"),
                 "got int 2; write true or false")):
            code, msg = outline_error(text)
            check(f"outline hint {label}",
                  code == "TH070" and needle in msg, msg[-160:])
        code, msg = outline_error(vertex(on="truex"))
        check("outline truex: no boolean hint",
              code == "TH070" and "lowercase" not in msg
              and "true/false" not in msg, msg[-160:])

        # --- CLI argument hints -------------------------------
        for label, args, needle in (
                ("selector-band fraction",
                 ["--selector-band", "1.5"],
                 "it must be a whole number of funits"),
                ("selector-band decimal point",
                 ["--selector-band", "20.0"],
                 "write 20 without a decimal point"),
                ("selector-band hex",
                 ["--selector-band", "0x10"],
                 "write 16 in decimal"),
                ("selector-band unit",
                 ["--selector-band", "20px"],
                 "write 20 without the unit"),
                ("selector-band empty",
                 ["--selector-band", ""],
                 "give an integer or 'none'"),
                ("check=true", ["--check=true"],
                 "boolean flags take no value; write --check"),
                ("check=false", ["--check=false"],
                 "write --no-check instead"),
                ("no-check=false", ["--no-check=false"],
                 "write --check instead"),
                ("quiet=yes", ["--quiet=yes"],
                 "write --quiet instead"),
                ("check false", ["--check", "false"],
                 "boolean flags take no value"),
                ("no-config=false", ["--no-config=false"],
                 "drop it entirely to leave it off"),
                ("second source", ["extra.tsharp"],
                 "exactly one source file is taken"),
                ("option after --", ["--", "--check"],
                 "options must come before '--'")):
            rc, _out, err = run([hello, "--no-config"] + args
                                if "--" not in args else
                                [hello] + args)
            check(f"CLI hint {label}",
                  rc == 2 and needle in err,
                  f"rc={rc} {err.strip()[-160:]}")
        rc, _out, err = run([hello, "--no-config", "--unknown"])
        check("CLI unrelated option: plain message",
              rc == 2 and "unrecognized arguments: --unknown"
              in err and "exactly one" not in err
              and "boolean" not in err, err.strip()[-160:])
        rc, out, _err = run([hello, "--no-config",
                             "--format", "json", "--check=true"])
        try:
            doc = json.loads(out)
        except ValueError:
            doc = {}
        check("CLI json error carries boolean hint",
              rc == 2 and "write --check instead"
              in (doc.get("error") or ""), out[-200:])

        # Glyph resolution: agreeing path and ambiguity list.
        order = {"H", "Omega", "uni2126", "A", "uni0041",
                 "space"}
        cmap = {72: "H", 0x2126: "uni2126", 65: "uni0041",
                32: "space", 0x3A9: "Omega"}
        check("resolve exact/cmap agree",
              outline_input._resolve_in_font("H", order, cmap)
              == "H"
              and outline_input._resolve_in_font(
                  "uni0041", order, cmap) == "uni0041"
              and outline_input._resolve_in_font(
                  "missing", order, cmap) is None)
        try:
            outline_input._resolve_in_font("Omega", order, cmap)
            amb = ""
        except outline_input.OutlineError as e:
            amb = f"{e.code} {e.message}"
        check("resolve ambiguity lists both hits",
              amb.startswith("TH072")
              and "['Omega', 'uni2126']" in amb, amb[-160:])

        if DEJAVU.is_file():
            got = outline_input.load_outline_font(
                DEJAVU, [("H", False), ("space", False),
                         ("A", False), ("g", False)])
            check("outline-font borrow H/space/A/g",
                  got.get("space") == []
                  and len(got.get("H", [])) >= 1
                  and all(type(x) is int and type(y) is int
                          and on in (0, 1)
                          for name in ("H", "A", "g")
                          for c in got[name] for x, y, on in c),
                  f"glyphs={sorted(got)}")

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

    passed = sum(1 for _, ok in RESULTS if ok)
    print(f"test_compiler138_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
