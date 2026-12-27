#!/usr/bin/env python3
"""compiler137 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- TOML syntax slips in the config name the fix instead of a
  bare tomllib position: an unquoted string/path, Python
  True/False/None, a Windows path pasted into a double-quoted
  string, a duplicate key/table, JSON or // comments, a colon
  or semicolon, a trailing comma in an inline table, and a
  missing value/closing bracket/quote.  Unrecognized syntax
  keeps the plain message.  Config keys that name a thing the
  config cannot set (source), an ambiguous font input (font),
  or a table in key form (glyphs/components/modify_glyphs,
  modify.glyph/component) name where they belong.
- Outline JSON syntax slips beyond compiler136 name the fix:
  non-JSON number spellings (0x10, 02048, 2_048, +2048, .5,
  2048.), Python True/None/lowercase nan, a missing comma or
  colon, an unterminated string, a truncated file, and extra
  data after the top-level object.  Codes stay TH070.
- Performance, result unchanged: a single-key
  [[modify.glyphs]] entry skips the key-set/probe work, the
  AGL table is imported once instead of per declared glyph
  and glyph resolution is set-free on the agreeing path
  (ambiguity still lists every hit), plain glyf coordinates
  pass through without int() (scaled-composite truncation
  kept), onCurve converts by conditional on verified bools,
  and prepare_outline skips the identity dict copy when no
  extra JSON item is ignored.  Measured values are in
  reports/compiler137-d.md; this suite pins the behavior,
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

        # --- TOML syntax hints --------------------------------
        for label, text, needle in (
                ("unquoted string", "profile = standalone\n",
                 'strings need quotes: write "standalone"'),
                ("unquoted enum", "[modify]\nmode = keep-append\n",
                 'write "keep-append"'),
                ("python True", "check = True\n",
                 "write true, not True"),
                ("python False", "quiet = False\n",
                 "write false, not False"),
                ("None", "output = None\n",
                 "TOML has no null/None value"),
                ("null", "output = null\n",
                 "TOML has no null/None value"),
                ("windows path",
                 'output = "C:\\Users\\neko\\out.ttf"\n',
                 "if this is a Windows path, write it in "
                 "single quotes"),
                ("semicolon", "check = true;\n",
                 "comments start with #; remove the ';'"),
                ("colon", 'profile: "standalone"\n',
                 "TOML uses key = value, not key: value"),
                ("slash comment", "// note\ncheck = true\n",
                 "TOML comments start with #, not //"),
                ("json style", '{"profile": "standalone"}\n',
                 "this looks like JSON; the config is TOML"),
                ("duplicate key", "check = true\ncheck = false\n",
                 "defined twice; keep one definition"),
                ("duplicate table", "[modify]\n[modify]\n",
                 "defined twice; keep one definition"),
                ("unclosed header", "[modify\n",
                 "close the table header, e.g. [modify]"),
                ("unclosed quote", 'profile = "standalone\n',
                 "a quoted string is not closed"),
                ("unclosed literal", "profile = 'standalone\n",
                 "a quoted string is not closed"),
                ("inline trailing comma",
                 '[modify]\ncomponents = {fpgm = "keep",}\n',
                 "inline tables allow no trailing comma"),
                ("missing value", "format =\n",
                 "give the key a value after '='"),
                ("bare path", "output = ~/out.ttf\n",
                 'paths need quotes: write "~/out.ttf"'),
                ("double equals", "check == true\n",
                 "write a single '='")):
            err = cfg_error(text)
            check(f"config TOML hint {label}",
                  "invalid TOML:" in err and needle in err,
                  err[-160:])
        err = cfg_error("= true\n")
        check("config TOML unrecognized: no hint",
              "invalid TOML:" in err and ";" not in err,
              err[-160:])

        # --- config key placement -----------------------------
        for label, text, needle in (
                ("source top", 'source = "a.tsharp"\n',
                 "the source file is the CLI positional "
                 "argument, not a config key"),
                ("src top", 'src = "a.tsharp"\n',
                 "CLI positional argument"),
                ("font top", 'font = "x.ttf"\n',
                 "name the font input meant: 'modify.input'"),
                ("glyphs top", "glyphs = []\n",
                 "target glyphs go in [[modify.glyphs]]"),
                ("components top", "components = {}\n",
                 "under the [modify.components] table header"),
                ("modify_glyphs top", "modify_glyphs = []\n",
                 "[[modify.glyphs]]"),
                ("modify_components top",
                 "modify_components = {}\n",
                 "[modify.components]"),
                ("font in modify", '[modify]\nfont = "x.ttf"\n',
                 "the Modify input font is 'modify.input'"),
                ("glyph in modify", "[modify]\nglyph = []\n",
                 "[[modify.glyphs]] entries (plural"),
                ("component in modify",
                 "[modify]\ncomponent = {}\n",
                 "[modify.components] table header (plural)")):
            err = cfg_error(text)
            check(f"config placement {label}", needle in err,
                  err[-160:])
        err = cfg_error("bogus = 1\n")
        check("config unrelated key: plain message",
              "unknown key 'bogus'; allowed:" in err
              and "did you mean" not in err, err[-160:])

        # Single-key glyph entries: results and errors pinned.
        cfg.write_text("[[modify.glyphs]]\nunicode = 65\n"
                       "[[modify.glyphs]]\ngid = 3\n"
                       '[[modify.glyphs]]\nname = "A"\n',
                       encoding="utf-8")
        check("config single-key glyph entries unchanged",
              cli_config.load(cfg) == {
                  "top": {}, "modify": {"glyphs": [
                      {"unicode": 65}, {"gid": 3},
                      {"name": "A"}]}})
        for label, text, needle in (
                ("bad unicode",
                 "[[modify.glyphs]]\nunicode = 55296\n",
                 "'modify.glyphs[0].unicode' must be a valid "
                 "code point"),
                ("bool unicode",
                 "[[modify.glyphs]]\nunicode = true\n",
                 "must be a valid code point"),
                ("bad gid", "[[modify.glyphs]]\ngid = -2\n",
                 "'modify.glyphs[0].gid' must be a "
                 "non-negative integer"),
                ("empty name", '[[modify.glyphs]]\nname = ""\n',
                 "'modify.glyphs[0].name' must be a non-empty "
                 "string"),
                ("alias still suggested",
                 "[[modify.glyphs]]\ncodepoint = 65\n",
                 "(did you mean 'unicode'?)")):
            err = cfg_error(text)
            check(f"config single-key glyph {label}",
                  needle in err, err[-160:])

        # Same through the CLI: usage error, exit 2.
        cfg.write_text("profile = standalone\n", encoding="utf-8")
        rc, _out, err = run(["--config", str(cfg), hello,
                             "--check"])
        check("CLI unquoted config exit 2 with hint",
              rc == 2 and 'write "standalone"' in err,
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

        glyph = ('{"unitsPerEm":2048,"glyphs":{"A":'
                 '{"contours":[[{"x":%s,"y":0,'
                 '"onCurve":true}]]}}}')
        for label, text, needle in (
                ("hex coordinate", glyph % "0x10",
                 "no hexadecimal 0x prefix; write 16 in decimal"),
                ("binary upem", '{"unitsPerEm":0b10,"glyphs":{}}',
                 "no binary 0b prefix; write 2 in decimal"),
                ("leading plus", '{"unitsPerEm":+2048,"glyphs":{}}',
                 "no leading '+'; write 2048"),
                ("leading zero", '{"unitsPerEm":02048,"glyphs":{}}',
                 "no leading zero; write 2048"),
                ("negative leading zero",
                 '{"unitsPerEm":-02048,"glyphs":{}}',
                 "no leading zero; write -2048"),
                ("underscore", '{"unitsPerEm":2_048,"glyphs":{}}',
                 "no '_' separators; write 2048"),
                ("dot float", glyph % ".5",
                 "write 0.5, not .5"),
                ("trailing dot", '{"unitsPerEm":2048.,"glyphs":{}}',
                 "a decimal point needs digits after it"),
                ("python True",
                 '{"unitsPerEm":2048,"glyphs":{"A":'
                 '{"contours":[[{"x":0,"y":0,'
                 '"onCurve":True}]]}}}',
                 "write true, not True"),
                ("python None", '{"unitsPerEm":None,"glyphs":{}}',
                 "JSON spells it null, not None"),
                ("lowercase nan", glyph % "nan",
                 "nan is not valid JSON"),
                ("extra data",
                 '{"unitsPerEm":2048,"glyphs":{}} garbage',
                 "remove everything after the closing '}'"),
                ("second object",
                 '{"unitsPerEm":2048,"glyphs":{}}{"x":1}',
                 "a second object starts here"),
                ("missing comma",
                 '{"unitsPerEm":2048 "glyphs":{}}',
                 "a ',' is probably missing before this"),
                ("missing colon",
                 '{"unitsPerEm" 2048,"glyphs":{}}',
                 "a ':' belongs between the property name"),
                ("unterminated string",
                 '{"unitsPerEm":2048,"glyphs":{"A',
                 "the string starting here is not closed"),
                ("truncated", '{"unitsPerEm":2048,"glyphs":',
                 "it looks truncated")):
            code, msg = outline_error(text)
            check(f"outline syntax hint {label}",
                  code == "TH070" and needle in msg, msg[-160:])
        code, msg = outline_error(
            '{"unitsPerEm":"2048,"glyphs":{}}')
        check("outline syntax unrecognized: no hint",
              code == "TH070"
              and ";" not in msg.split("malformed:", 1)[1],
              msg[-160:])

        # Same through the CLI: TH070, exit 1.
        oj.write_text(glyph % "0x10", encoding="utf-8")
        rc, _out, err = run(
            ["--no-config",
             str(ROOT / "examples" / "standalone-H.tsharp"),
             "--outline-json", str(oj), "--check"])
        check("CLI hex coordinate exit 1 TH070 with hint",
              rc == 1 and "TH070" in err
              and "write 16 in decimal" in err,
              f"rc={rc} {err.strip()[:160]}")

        # prepare_outline: ignored/missing reporting unchanged
        # by the identity-copy skip.
        src = (ROOT / "examples" / "standalone-H.tsharp") \
            .read_text(encoding="utf-8")
        oj.write_text(
            '{"unitsPerEm":2048,"glyphs":{'
            '"H":{"contours":[[{"x":0,"y":0,"onCurve":true}]]},'
            '"space":{"contours":[]},'
            '"extra":{"contours":[]}}}', encoding="utf-8")
        contours, info = outline_input.prepare_outline(
            src, json_path=oj)
        check("prepare_outline ignored extra item",
              sorted(contours) == ["H", "space"]
              and info.get("ignored_glyphs") == ["extra"]
              and "missing_glyphs" not in info, str(info))
        oj.write_text('{"unitsPerEm":2048,"glyphs":{'
                      '"space":{"contours":[]}}}',
                      encoding="utf-8")
        contours, info = outline_input.prepare_outline(
            src, json_path=oj)
        check("prepare_outline missing glyph named",
              sorted(contours) == ["space"]
              and info.get("missing_glyphs") == ["H"],
              str(info))

        # Glyph resolution: agreeing path and ambiguity list.
        order = {"H", "Omega", "uni2126", "A", "uni0041",
                 "space"}
        cmap = {72: "H", 0x2126: "uni2126", 65: "uni0041",
                32: "space", 0x3A9: "Omega"}
        check("resolve exact/cmap agree",
              outline_input._resolve_in_font("H", order, cmap)
              == "H"
              and outline_input._resolve_in_font(
                  "space", order, cmap) == "space"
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
                DEJAVU, [("H", False), ("space", False)])
            check("outline-font borrow H/space",
                  got.get("space") == []
                  and len(got.get("H", [])) >= 1
                  and all(type(x) is int and type(y) is int
                          and on in (0, 1)
                          for c in got["H"] for x, y, on in c),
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
    print(f"test_compiler137_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
