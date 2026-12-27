#!/usr/bin/env python3
"""compiler136 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- A camelCase config key in the wrong table (selectorBand at
  top level, outlineJson under [modify], inputFont anywhere,
  selectorBand under [modify.components]) names its home
  table; before, only the exact/case/separator spellings got
  the placement message and edit distance found nothing
  across tables.  Unrelated camelCase keys keep the plain
  message.
- Outline JSON syntax slips name the fix: trailing comma
  before } or ], single-quoted strings, unquoted property
  names, // and /* */ comments, and the non-JSON constants
  NaN/Infinity (which Python's json otherwise accepts and
  then misreports as a float coordinate to round).  Codes
  stay TH070; an unrecognized syntax error keeps the plain
  message with no hint.
- Performance, result unchanged: a canonical-order in-range
  contour converts in one comprehension and a well-formed
  glyph item / [[modify.glyphs]] entry skips the detailed
  validation call; anything else falls through to the
  previous checks.  Error precedence is unchanged (a later
  schema error still wins over an earlier out-of-range
  coordinate; duplicate keys still detected), and borrowing
  outlines from a font converts coordinates by zip over the
  contour slice.  Measured values are in
  reports/compiler136-d.md; this suite pins the behavior,
  not timings.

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

        # --- camelCase config key placement -------------------
        for label, text, needle in (
                ("selectorBand top", "selectorBand = 20\n",
                 "unknown key 'selectorBand'; it belongs in the "
                 "[modify] table as 'modify.selector_band'"),
                ("stabHostTime top", 'stabHostTime = "forbid"\n',
                 "'modify.stab_host_time'"),
                ("allowChecksumMismatch top",
                 "allowChecksumMismatch = true\n",
                 "'modify.allow_checksum_mismatch'"),
                ("autoRemoveReferencingGlyphs top",
                 "autoRemoveReferencingGlyphs = true\n",
                 "'modify.auto_remove_referencing_glyphs'"),
                ("inputFont top", 'inputFont = "x.ttf"\n',
                 "the Modify input font belongs in the [modify] "
                 "table as 'modify.input'"),
                ("inputFont in modify",
                 '[modify]\ninputFont = "x.ttf"\n',
                 "the Modify input font is 'modify.input'"),
                ("outlineJson in modify",
                 '[modify]\noutlineJson = "x.json"\n',
                 "'outline_json' is a top-level key"),
                ("outlineFont in modify",
                 '[modify]\noutlineFont = "x.ttf"\n',
                 "'outline_font' is a top-level key"),
                ("selectorBand in components",
                 "[modify.components]\nselectorBand = 1\n",
                 "'selector_band' belongs in the [modify] table "
                 "as 'modify.selector_band'"),
                ("selectorBand right table",
                 "[modify]\nselectorBand = 20\n",
                 "(did you mean 'selector_band'?)")):
            err = cfg_error(text)
            check(f"config camelCase {label}", needle in err,
                  err[-160:])
        err = cfg_error("[modify]\nbogusKey = 1\n")
        check("config unrelated camelCase: no suggestion",
              "unknown key 'modify.bogusKey'; allowed:" in err
              and "did you mean" not in err
              and "belongs" not in err, err[-160:])
        # Normalization stays suggestion-only.
        check("normalized key spellings",
              [cli_config._normalized_key(k) for k in
               ("FPGM", "outlineJSON", "glyphInstr", "Input-Font",
                "selector_band")]
              == ["fpgm", "outline_json", "glyph_instr",
                  "input_font", "selector_band"])

        # Glyph-entry fast path: results and error text pinned.
        cfg.write_text('[[modify.glyphs]]\nname = "A"\n'
                       "unicode = 65\n"
                       "[[modify.glyphs]]\ngid = 3\n",
                       encoding="utf-8")
        check("config glyph entries unchanged",
              cli_config.load(cfg) == {
                  "top": {}, "modify": {"glyphs": [
                      {"name": "A", "unicode": 65},
                      {"gid": 3}]}})
        for label, text, needle in (
                ("alias still suggested",
                 "[[modify.glyphs]]\ncodepoint = 65\n",
                 "(did you mean 'unicode'?)"),
                ("empty name",
                 '[[modify.glyphs]]\nname = ""\n',
                 "'modify.glyphs[0].name' must be a non-empty "
                 "string"),
                ("bad unicode",
                 "[[modify.glyphs]]\nunicode = -1\n",
                 "'modify.glyphs[0].unicode' must be a valid "
                 "code point"),
                ("bad gid",
                 "[[modify.glyphs]]\ngid = -2\n",
                 "'modify.glyphs[0].gid' must be a "
                 "non-negative integer")):
            err = cfg_error(text)
            check(f"config glyph entry {label}", needle in err,
                  err[-160:])

        # Same through the CLI: usage error, exit 2.
        cfg.write_text("selectorBand = 20\n", encoding="utf-8")
        rc, _out, err = run(["--config", str(cfg), hello,
                             "--check"])
        check("CLI selectorBand config exit 2 with placement",
              rc == 2 and "'modify.selector_band'" in err,
              f"rc={rc} {err.strip()[-160:]}")

        # --- outline JSON syntax hints ------------------------
        oj = tmp / "outline.json"

        def outline_error(text):
            oj.write_text(text, encoding="utf-8")
            try:
                outline_input.load_outline_json(oj)
            except outline_input.OutlineError as e:
                return e.code, e.message
            return "", ""

        for label, text, needle in (
                ("trailing comma }",
                 '{"unitsPerEm":2048,"glyphs":{},}',
                 "remove the trailing comma before '}'"),
                ("trailing comma ]",
                 '{"unitsPerEm":2048,"glyphs":{"A":{"contours":'
                 '[[{"x":0,"y":0,"onCurve":true},]]}}}',
                 "remove the trailing comma before ']'"),
                ("single quotes",
                 "{'unitsPerEm':2048,'glyphs':{}}",
                 "JSON strings use double quotes"),
                ("unquoted key",
                 '{unitsPerEm:2048,"glyphs":{}}',
                 "property names must be double-quoted"),
                ("line comment",
                 '// note\n{"unitsPerEm":2048,"glyphs":{}}',
                 "JSON has no comments"),
                ("block comment",
                 '{"unitsPerEm":2048,/*c*/"glyphs":{}}',
                 "JSON has no comments"),
                ("trailing comment",
                 '{"unitsPerEm":2048,"glyphs":{}} // tail',
                 "JSON has no comments"),
                ("NaN coordinate",
                 '{"unitsPerEm":2048,"glyphs":{"A":{"contours":'
                 '[[{"x":NaN,"y":0,"onCurve":true}]]}}}',
                 "NaN is not valid JSON"),
                ("-Infinity upem",
                 '{"unitsPerEm":-Infinity,"glyphs":{}}',
                 "-Infinity is not valid JSON")):
            code, msg = outline_error(text)
            check(f"outline syntax hint {label}",
                  code == "TH070" and needle in msg, msg[-160:])
        # (compiler137 recognizes the missing-comma case this
        # used to pin as unrecognized; a string that swallows
        # the next property stays unrecognized.)
        code, msg = outline_error(
            '{"unitsPerEm":"2048,"glyphs":{}}')
        check("outline syntax unrecognized: no hint",
              code == "TH070" and "malformed:" in msg
              and ";" not in msg.split("malformed:", 1)[1],
              msg[-160:])

        # Same through the CLI: TH070, exit 1.
        oj.write_text('{"unitsPerEm":2048,"glyphs":{},}',
                      encoding="utf-8")
        rc, _out, err = run(
            ["--no-config",
             str(ROOT / "examples" / "standalone-H.tsharp"),
             "--outline-json", str(oj), "--check"])
        check("CLI trailing comma exit 1 TH070 with hint",
              rc == 1 and "TH070" in err
              and "trailing comma" in err,
              f"rc={rc} {err.strip()[:160]}")

        # --- contour fast path: behavior pinned ---------------
        def outline_ok(text):
            oj.write_text(text, encoding="utf-8")
            return outline_input.load_outline_json(oj)

        check("canonical contour result",
              outline_ok('{"unitsPerEm":2048,"glyphs":{"A":'
                         '{"contours":[[{"x":0,"y":1,'
                         '"onCurve":true},{"x":2,"y":3,'
                         '"onCurve":false}]]}}}')
              == {"A": [[(0, 1, 1), (2, 3, 0)]]})
        check("permuted-field contour result",
              outline_ok('{"unitsPerEm":2048,"glyphs":{"A":'
                         '{"contours":[[{"onCurve":true,"y":1,'
                         '"x":0}]]}}}')
              == {"A": [[(0, 1, 1)]]})
        check("blank glyph result",
              outline_ok('{"unitsPerEm":2048,"glyphs":{"A":'
                         '{"contours":[]}}}') == {"A": []})
        for label, text, needle in (
                ("array vertex still TH070",
                 '{"unitsPerEm":2048,"glyphs":{"A":{"contours":'
                 '[[[["x",0],["y",1],["onCurve",true]]]]}}}',
                 "not an array"),
                ("duplicate contours key still TH070",
                 '{"unitsPerEm":2048,"glyphs":{"A":'
                 '{"contours":[],"contours":[]}}}',
                 "duplicate key 'contours'"),
                ("duplicate vertex key still TH070",
                 '{"unitsPerEm":2048,"glyphs":{"A":{"contours":'
                 '[[{"x":1,"x":2,"y":0,"onCurve":true}]]}}}',
                 "duplicate key 'x'")):
            code, msg = outline_error(text)
            check(label, code == "TH070" and needle in msg,
                  msg[-160:])
        # A schema error later in the glyph still wins over an
        # earlier out-of-range coordinate (fast path drops the
        # range vertex, detailed loop re-derives precedence).
        code, msg = outline_error(
            '{"unitsPerEm":2048,"glyphs":{"A":{"contours":'
            '[[{"x":99999,"y":0,"onCurve":true},'
            '{"x":0,"y":0}]]}}}')
        check("schema error wins over range error",
              code == "TH070" and "point 1" in msg, msg[-160:])
        code, msg = outline_error(
            '{"unitsPerEm":2048,"glyphs":{"A":{"contours":'
            '[[{"x":99999,"y":0,"onCurve":true}]]}}}')
        check("range error alone is TH063",
              code == "TH063" and "outside int16" in msg
              and "point 0" in msg, msg[-160:])

        # Borrowing outlines from a font (zip conversion).
        if DEJAVU.is_file():
            got = outline_input.load_outline_font(
                DEJAVU, [("H", False), ("space", False)])
            check("outline-font borrow H/space",
                  got.get("space") == []
                  and len(got.get("H", [])) >= 1
                  and all(len(p) == 3 and p[2] in (0, 1)
                          for c in got["H"] for p in c),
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
    print(f"test_compiler136_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
