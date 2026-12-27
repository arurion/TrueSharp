#!/usr/bin/env python3
"""compiler139 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- Config TOML slips beyond compiler138 name the fix:
  a non-string or empty enum, an empty path, a TOML
  date/time as a path, numeric/string boolean spellings
  (1.0, "1", 2), quoted integer spellings ("20px",
  "0x14", "20.0", "2_0") and negative selector_band/gid
  (a negative spelling is never suggested back), code
  points written uni0041 / &#x41; / as a glyph name,
  non-table [[modify.glyphs]] entries ([65], ["A"], [{}]),
  and the outfile/outline/silent/dry_run keys edit
  distance mis-suggested or missed.  Syntax slips: a
  spaced or bare key, a table header sharing its line
  with a setting, check = tru / truee, a bare enum typo
  (profile = standalon), an unclosed string/array, an
  empty table header, and a leading-zero integer.
  Unrecognized slips keep the plain message (= true,
  check = "yes").
- Outline JSON slips beyond compiler138: a scalar/null
  at any level names the expected shape, contours keyed
  by index, a null contour/vertex, unitsPerEm as
  "2,048"/true, string coordinates with a unit/hex
  prefix, onCurve as "1"/1.0, a duplicate key, an
  invalid string escape, a ZIP/XML/TrueSharp-source file
  passed as outline JSON, and a bare "true" file no
  longer misreported as a font binary.  The outline
  font side names ZIP/XML/text files instead of a bare
  sfnt version.  Codes stay TH070/TH072.
- Performance, result unchanged: a single-contour glyph
  converts without the general loop's bookkeeping
  (anything else falls back to it and its exact
  diagnostics/precedence), outline-font conversion
  filters to int coordinates (a scaled composite's
  floats redo the unfiltered conversion, truncation
  unchanged), and the outline-font sniff reads 512
  bytes instead of the whole font.  Measured values are
  in the compiler139 system-D report; this suite pins
  the behavior, not timings.

Counts here are this suite only; not added to acceptance 31.
Not a GA/freeze/completion/performance-guarantee declaration.
"""
from __future__ import annotations
import hashlib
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

        # --- config semantic hints ----------------------------
        for label, text, needle in (
                ("enum int", "profile = 1\n",
                 'values are quoted strings, e.g. profile = "auto"'),
                ("enum bool", "format = true\n",
                 'e.g. format = "text"'),
                ("enum empty", 'profile = ""\n',
                 "remove the key to use its default"),
                ("empty path", 'output = ""\n',
                 "remove the key to use its default, "
                 "or give a path"),
                ("date path", "output = 2026-01-01\n",
                 "a TOML date/time is not a string"),
                ("bool float", "check = 1.0\n", "write true"),
                ("bool string one", 'check = "1"\n',
                 "write true without quotes"),
                ("bool int two", "check = 2\n",
                 "no numeric truthiness"),
                ("band unit",
                 '[modify]\nselector_band = "20px"\n',
                 "write 20 without the unit or quotes"),
                ("band hex",
                 '[modify]\nselector_band = "0x14"\n',
                 "write 20 in decimal, without quotes"),
                ("band decimal string",
                 '[modify]\nselector_band = "20.0"\n',
                 "write 20 without a decimal point or quotes"),
                ("band separators",
                 '[modify]\nselector_band = "2_0"\n',
                 "write 20 without separators or quotes"),
                ("band negative",
                 "[modify]\nselector_band = -5\n",
                 "use 0 or more"),
                ("band negative string",
                 '[modify]\nselector_band = "-5"\n',
                 "it must not be negative"),
                ("unicode uni name",
                 '[[modify.glyphs]]\nunicode = "uni0041"\n',
                 "write unicode = 65 (0x41) without quotes"),
                ("unicode entity",
                 '[[modify.glyphs]]\nunicode = "&#x41;"\n',
                 "write unicode = 65 (0x41) without quotes"),
                ("unicode glyph name",
                 '[[modify.glyphs]]\nunicode = "AB"\n',
                 "for the glyph name write name = 'AB'"),
                ("gid negative",
                 "[[modify.glyphs]]\ngid = -1\n",
                 "glyph ids run from 0"),
                ("glyphs int entries",
                 "[modify]\nglyphs = [65]\n",
                 "write [[modify.glyphs]] then unicode = 65"),
                ("glyphs name entries",
                 '[modify]\nglyphs = ["A"]\n',
                 'write [[modify.glyphs]] then name = "A"'),
                ("glyphs empty entry",
                 "[modify]\nglyphs = [{}]\n",
                 "give unicode, name, and/or gid, "
                 "or remove this entry"),
                ("outfile key", 'outfile = "x.ttf"\n',
                 "the output path key is 'output'"),
                ("outline key", 'outline = "x.json"\n',
                 "'outline_json' (canonical JSON) or "
                 "'outline_font'"),
                ("silent key", "silent = true\n",
                 "the closest setting is 'quiet'"),
                ("dry_run key", "dry_run = true\n",
                 "the closest setting is 'check'"),
                ("modify outfile key",
                 '[modify]\noutfile = "x.ttf"\n',
                 "the Modify output path is 'modify.output'")):
            err = cfg_error(text)
            check(f"config semantic hint {label}",
                  needle in err, err[-160:])
        err = cfg_error('check = "yes"\n')
        check("config bool yes: plain message kept",
              err.endswith("must be a boolean (true/false), "
                           "got str 'yes'"), err[-160:])

        # --- TOML syntax hints --------------------------------
        for label, text, needle in (
                ("spaced key", "selector band = 20\n",
                 "keys have no spaces: write selector_band"),
                ("missing equals", 'profile "standalone"\n',
                 "an '=' belongs between the key and its value"),
                ("bare key", "profile\n",
                 "write key = value, or remove the line"),
                ("header shares line",
                 '[modify] input = "x.ttf"\n',
                 "a table header stands alone on its line"),
                ("bool typo", "check = tru\n",
                 "write true, not tru"),
                ("bool trailing letter", "check = truee\n",
                 "write true, not truee"),
                ("bare enum typo", "profile = standalon\n",
                 'strings need quotes: write "standalone"'),
                ("bare enum value", "format = json\n",
                 'strings need quotes: write "json"'),
                ("unclosed string", 'output = "out.ttf\n',
                 "a quoted string is not closed"),
                ("unclosed array value", "glyphs = [\n",
                 "the array is not closed"),
                ("array missing comma", "x = [1 2]\n",
                 "separate array elements with commas"),
                ("empty header", "[]\n",
                 "a table header names its table"),
                ("leading zero",
                 "[modify]\nselector_band = 020\n",
                 "TOML integers have no leading zero; "
                 "write 20")):
            err = cfg_error(text)
            check(f"config TOML hint {label}",
                  "invalid TOML:" in err and needle in err,
                  err[-160:])
        err = cfg_error("= true\n")
        check("config TOML unrecognized: no hint",
              "invalid TOML:" in err and ";" not in err,
              err[-160:])
        err = cfg_error("profile = yes\n")
        check("config yaml word on string key: quoting advice",
              'strings need quotes: write "yes"' in err,
              err[-160:])

        # --- outline JSON hints -------------------------------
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
                ("top scalar", '"hello"',
                 'expected {"unitsPerEm": 2048, "glyphs": {...}}'),
                ("top true not a font", "true",
                 "must be a JSON object, got bool"),
                ("glyphs null", doc("null"),
                 "use {} for no glyph items"),
                ("item null", doc('{"H":null}'),
                 'a blank glyph is {"contours": []}'),
                ("contours by index",
                 doc('{"H":{"contours":{"0":[]}}}'),
                 "not an object keyed by contour index"),
                ("contours null", doc('{"H":{"contours":null}}'),
                 "use [] for a blank glyph"),
                ("contour null", doc('{"H":{"contours":[null]}}'),
                 "remove the null contour"),
                ("vertex null",
                 doc('{"H":{"contours":[[null]]}}'),
                 "remove the null vertex"),
                ("upem separators",
                 '{"unitsPerEm":"2,048","glyphs":{}}',
                 "write 2048 without quotes, separators, "
                 "or a unit"),
                ("upem bool", '{"unitsPerEm":true,"glyphs":{}}',
                 "write the integer 2048"),
                ("coord unit",
                 doc('{"H":{"contours":[[{"x":"10px","y":0,'
                     '"onCurve":true}]]}}'),
                 "write 10 without the unit or quotes"),
                ("coord hex",
                 doc('{"H":{"contours":[[{"x":"0x10","y":0,'
                     '"onCurve":true}]]}}'),
                 "write 16 in decimal, without quotes"),
                ("onCurve string one",
                 doc('{"H":{"contours":[[{"x":0,"y":0,'
                     '"onCurve":"1"}]]}}'),
                 "write true without quotes"),
                ("onCurve float",
                 doc('{"H":{"contours":[[{"x":0,"y":0,'
                     '"onCurve":1.0}]]}}'),
                 "got float 1.0; write true"),
                ("duplicate key",
                 '{"unitsPerEm":2048,"unitsPerEm":2048,'
                 '"glyphs":{}}',
                 "duplicate key 'unitsPerEm'; keep one "
                 "definition"),
                ("invalid escape",
                 r'{"unitsPerEm":2048,"glyphs":{},"x":"\q"}',
                 "JSON string escapes are"),
                ("zip file", b"PK\x03\x04xxxx",
                 "is a ZIP archive"),
                ("xml file", b"<svg></svg>",
                 "looks like XML/SVG text"),
                ("source file", b"glyph H {}\n",
                 "this looks like a TrueSharp source")):
            code, msg = outline_error(data)
            check(f"outline hint {label}",
                  code == "TH070" and needle in msg, msg[-160:])

        # Outline-font sniff: text/ZIP/XML named, binary plain.
        of = tmp / "outline.bin"
        for label, data, needle in (
                ("toml", b'profile = "x"\n', "looks like text"),
                ("source", b"glyph H {}\n", "looks like text"),
                ("zip", b"PK\x03\x04xxxx", "is a ZIP archive"),
                ("xml", b"<?xml?>", "looks like XML/SVG text"),
                ("binary", b"\x01\x02\x03\x04",
                 "is not a TrueType font")):
            of.write_bytes(data)
            try:
                outline_input.load_outline_font(of, [])
                msg = ""
            except outline_input.OutlineError as e:
                msg = f"{e.code} {e.message}"
            check(f"outline-font hint {label}",
                  msg.startswith("TH070") and needle in msg,
                  msg[-160:])

        # Single-contour fast path: results and fallback.
        oj.write_text(doc(
            '{"A":{"contours":[[{"x":0,"y":0,"onCurve":true},'
            '{"x":10,"y":0,"onCurve":false}]]},'
            '"B":{"contours":[]},'
            '"C":{"contours":[[{"y":1,"x":2,"onCurve":true}]]},'
            '"D":{"contours":[[{"x":0,"y":0,"onCurve":true}],'
            '[{"x":1,"y":1,"onCurve":false}]]}}'),
            encoding="utf-8")
        check("single-contour glyphs unchanged",
              outline_input.load_outline_json(oj) == {
                  "A": [[(0, 0, 1), (10, 0, 0)]],
                  "B": [],
                  "C": [[(2, 1, 1)]],
                  "D": [[(0, 0, 1)], [(1, 1, 0)]]})
        for label, data, code, needle in (
                ("out of range single",
                 doc('{"A":{"contours":[[{"x":40000,"y":0,'
                     '"onCurve":true}]]}}'),
                 "TH063", "outside int16"),
                ("empty contour single",
                 doc('{"A":{"contours":[[]]}}'),
                 "TH070", "empty contour is a schema violation"),
                ("bad vertex single",
                 doc('{"A":{"contours":[[{"x":0,"y":0}]]}}'),
                 "TH070", "missing: onCurve"),
                ("schema beats range single",
                 doc('{"A":{"contours":[[{"x":40000,"y":0,'
                     '"onCurve":true},{"x":0,"y":0}]]}}'),
                 "TH070", "missing: onCurve")):
            got_code, msg = outline_error(data)
            check(f"single-contour fallback {label}",
                  got_code == code and needle in msg, msg[-160:])

        if DEJAVU.is_file():
            declared = [("space", False)] + \
                [(chr(c), False) for c in range(33, 127)]
            got = outline_input.load_outline_font(DEJAVU,
                                                  declared)
            check("outline-font borrow ASCII unchanged shape",
                  got.get("space") == []
                  and len(got) >= 90
                  and all(type(x) is int and type(y) is int
                          and on in (0, 1)
                          for contours in got.values()
                          for contour in contours
                          for x, y, on in contour),
                  f"glyphs={len(got)}")

        # --- exit codes through the CLI -----------------------
        cfg.write_text("profile = 1\n", encoding="utf-8")
        rc, _out, err = run([hello, "--config", str(cfg)])
        check("CLI config hint exit 2",
              rc == 2 and "values are quoted strings" in err,
              f"rc={rc} {err.strip()[-160:]}")
        oj.write_text("true", encoding="utf-8")
        rc, _out, err = run(
            [hello, "--no-config", "--outline-json", str(oj)])
        check("CLI outline hint exit 1 TH070",
              rc == 1 and "TH070" in err
              and "must be a JSON object" in err,
              f"rc={rc} {err.strip()[-160:]}")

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
            anchors.append(
                ("standalone outline-font",
                 ["--no-config",
                  str(ROOT / "examples" / "standalone-H.tsharp"),
                  "--outline-font", str(DEJAVU)],
                 None))
        for label, args, digest in anchors:
            out_path = tmp / f"{label}.ttf"
            rc, _out, err = run(args + ["-o", str(out_path)])
            ok = rc == 0 and err == "" and out_path.is_file()
            if digest is not None:
                ok = ok and hashlib.sha256(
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
    print(f"test_compiler139_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
