#!/usr/bin/env python3
"""compiler140 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- Config TOML slips beyond compiler139 name the fix: a
  dotted-key/table or array enum, a numeric path, "none" /
  profile "default", enabled/disabled booleans, fractional
  or comma-separated integer spellings, a list/table/date
  integer, short/uppercase uni forms and an entity missing
  its ';', a float code point under name, scalar
  modify.glyphs, [[modify]] brackets, a scalar
  modify.components, and the destination/infile/font_path/
  outline_file/debug/json/band/checksum/stab key synonyms
  (plus CLI-only flags written into the config and other
  sfnt tables under [modify.components]) that edit distance
  missed or mis-suggested.  Syntax slips: a second value on
  one line.  A UTF-16/PNG/PDF/ZIP/font file passed as
  --config names its kind instead of drawing a decode or
  key = value hint from its bytes.  Unrecognized slips keep
  the plain message (check = "yes", unknown key 'bogus').
- Outline JSON slips beyond compiler139: unitsPerEm as
  "2048.0"/a list, a non-2048 unitsPerEm naming the
  re-export/Modify ways out, exporter metadata and metrics
  fields, a scalar contours, fractional/separated/empty
  string coordinates, an empty or array onCurve, a
  [x, y, onCurve] array vertex naming its object form with
  its own values, undefined, an empty file naming the
  expected shape, and a UTF-16/PNG/PDF file passed as
  outline JSON.  The outline-font side names PNG/PDF/
  UTF-16 files instead of a bare sfnt version or "text".
  Codes stay TH070/TH072.
- Performance, result unchanged: single-key name/gid/mixed
  [[modify.glyphs]] lists convert whole-list like unicode
  lists (combined/bad entries fall back to the per-entry
  loop and its exact diagnostics), the glyphs object
  converts via dict(pairs) with a duplicate re-walk only
  on a length mismatch, the outline-JSON XML/empty checks
  no longer copy the whole file, and a simple outline-font
  glyph reads its coordinates directly instead of through
  getCoordinates (composites keep that path, truncation
  unchanged).  Measured values are in the compiler140
  system-D report; this suite pins the behavior, not
  timings.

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
            if isinstance(text, str):
                text = text.encode()
            cfg.write_bytes(text)
            try:
                cli_config.load(cfg)
            except cli_config.ConfigError as e:
                return str(e)
            return ""

        # --- config semantic hints ------------------------
        for label, text, needle in (
                ("dotted enum", "profile.standalone = true\n",
                 "not a table or dotted key"),
                ("array enum", 'profile = ["standalone"]\n',
                 "it takes one value, not an array"),
                ("numeric path", "output = 123\n",
                 'it takes a quoted string, e.g. '
                 'output = "out.ttf"'),
                ("bool path", "[modify]\ninput = true\n",
                 'input = "input.ttf"'),
                ("enum none", 'format = "none"\n',
                 "remove the key to use its default"),
                ("profile default", 'profile = "default"\n',
                 "did you mean 'auto' (the default)?"),
                ("bool enabled", 'check = "enabled"\n',
                 "write true without quotes"),
                ("bool disabled", 'quiet = "disabled"\n',
                 "write false without quotes"),
                ("band fractional string",
                 '[modify]\nselector_band = "20.5"\n',
                 "it must be a whole number, without quotes"),
                ("band comma separators",
                 '[modify]\nselector_band = "1,000"\n',
                 "write 1000 without separators or quotes"),
                ("band list", "[modify]\nselector_band = []\n",
                 "it takes a single integer"),
                ("band date",
                 "[modify]\nselector_band = 2026-01-01\n",
                 "a TOML date/time is not an integer"),
                ("unicode short uni",
                 '[[modify.glyphs]]\nunicode = "uni41"\n',
                 "write unicode = 65 (0x41) without quotes"),
                ("unicode uppercase U",
                 '[[modify.glyphs]]\nunicode = "U0041"\n',
                 "write unicode = 65 (0x41) without quotes"),
                ("unicode entity no semicolon",
                 '[[modify.glyphs]]\nunicode = "&#65"\n',
                 "write unicode = 65 (0x41) without quotes"),
                ("name float code point",
                 "[[modify.glyphs]]\nname = 65.0\n",
                 "for code point 65 write unicode = 65"),
                ("glyphs scalar name",
                 '[modify]\nglyphs = "A"\n',
                 'write [[modify.glyphs]] then name = "A"'),
                ("glyphs scalar unicode",
                 "[modify]\nglyphs = 65\n",
                 "write [[modify.glyphs]] then unicode = 65"),
                ("modify array of tables",
                 '[[modify]]\ninput = "x.ttf"\n',
                 "use single brackets [modify]"),
                ("components scalar",
                 '[modify]\ncomponents = "keep"\n',
                 'fpgm = "keep-append"'),
                ("destination key", 'destination = "x.ttf"\n',
                 "the output path key is 'output'"),
                ("infile key", 'infile = "x.ttf"\n',
                 "the Modify input font belongs in the "
                 "[modify] table as 'modify.input'"),
                ("font_path key", 'font_path = "x.ttf"\n',
                 "name the font input meant"),
                ("outline_file key", 'outline_file = "x.json"\n',
                 "name the outline input meant"),
                ("debug key", "debug = true\n",
                 "the closest setting is 'verbose'"),
                ("json key", "json = true\n",
                 'for JSON diagnostics write format = "json"'),
                ("cli-only key", "list_references = true\n",
                 "--list-references is a CLI flag, not a "
                 "config key"),
                ("modify band key", "[modify]\nband = 20\n",
                 "the selector band key is "
                 "'modify.selector_band'"),
                ("modify checksum key",
                 "[modify]\nchecksum = true\n",
                 "'modify.allow_checksum_mismatch'"),
                ("modify stab key",
                 '[modify]\nstab = "forbid"\n',
                 "the stab setting is "
                 "'modify.stab_host_time'"),
                ("components glyf key",
                 '[modify.components]\nglyf = "keep"\n',
                 "only fpgm, prep, cvt, glyph_instr, and "
                 "gasp have component modes"),
                ("glyph cp alias",
                 "[[modify.glyphs]]\ncp = 65\n",
                 "(did you mean 'unicode'?)"),
                ("glyph index alias",
                 "[[modify.glyphs]]\nindex = 3\n",
                 "(did you mean 'gid'?)")):
            err = cfg_error(text)
            check(f"config semantic hint {label}",
                  needle in err, err[-160:])
        err = cfg_error('check = "yes"\n')
        check("config bool yes: plain message kept",
              err.endswith("must be a boolean (true/false), "
                           "got str 'yes'"), err[-160:])
        err = cfg_error("bogus = 1\n")
        check("config unknown bogus: plain message kept",
              "unknown key 'bogus'; allowed:" in err,
              err[-160:])

        # --- TOML syntax + wrong-file hints ----------------
        for label, text, needle in (
                ("second bool value", "check = true false\n",
                 "one value per line; remove the second "
                 "value"),
                ("second string value",
                 'output = "a" "b"\n',
                 "one value per line; remove the second "
                 "value")):
            err = cfg_error(text)
            check(f"config TOML hint {label}",
                  "invalid TOML:" in err and needle in err,
                  err[-160:])
        for label, data, needle in (
                ("utf16", 'profile = "standalone"\n'
                 .encode("utf-16"),
                 "re-save the config as UTF-8"),
                ("png", b"\x89PNG\r\n\x1a\nxxxx",
                 "this file is a PNG image"),
                ("pdf", b"%PDF-1.7\nxxxx",
                 "this file is a PDF"),
                ("zip", b"PK\x03\x04xxxx",
                 "this file is a ZIP archive"),
                ("font", b"OTTOxxxx",
                 "looks like a font binary")):
            err = cfg_error(data)
            check(f"config wrong-file hint {label}",
                  needle in err, err[-160:])

        # Whole-list glyph conversion: name/gid/mixed equal
        # the per-entry result; bad entries keep diagnostics.
        cfg.write_text(
            '[[modify.glyphs]]\nname = "A"\n'
            "[[modify.glyphs]]\ngid = 3\n"
            "[[modify.glyphs]]\nunicode = 66\n"
            '[[modify.glyphs]]\nname = "uni0043"\n',
            encoding="utf-8")
        check("config glyphs mixed whole-list unchanged",
              cli_config.load(cfg)["modify"]["glyphs"] == [
                  {"name": "A"}, {"gid": 3},
                  {"unicode": 66}, {"name": "uni0043"}])
        cfg.write_text(
            '[[modify.glyphs]]\nname = "A"\n'
            "[[modify.glyphs]]\ngid = -1\n", encoding="utf-8")
        err = cfg_error(cfg.read_text(encoding="utf-8"))
        check("config glyphs mixed fallback diagnostic",
              "glyph ids run from 0" in err, err[-160:])
        cfg.write_text(
            '[[modify.glyphs]]\nname = "A"\nunicode = 65\n',
            encoding="utf-8")
        check("config glyphs combined entry unchanged",
              cli_config.load(cfg)["modify"]["glyphs"] == [
                  {"unicode": 65, "name": "A"}])

        # --- outline JSON hints ---------------------------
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
                ("upem decimal string",
                 '{"unitsPerEm":"2048.0","glyphs":{}}',
                 "write 2048 without a decimal point or "
                 "quotes"),
                ("upem list",
                 '{"unitsPerEm":[],"glyphs":{}}',
                 "write the integer 2048"),
                ("upem 1000 ways out",
                 '{"unitsPerEm":1000,"glyphs":{}}',
                 "re-export the outlines at unitsPerEm "
                 "2048"),
                ("top metadata field",
                 '{"unitsPerEm":2048,"glyphs":{},'
                 '"version":1}',
                 # compiler149: metadata fields get the
                 # specific exporter-metadata wording.
                 "exporter metadata is not part of "
                 "outline JSON -- remove the field(s)"),
                ("item metrics field",
                 doc('{"H":{"contours":[],'
                     '"advanceWidth":500}}'),
                 "metrics are not part of outline JSON"),
                ("contours scalar",
                 doc('{"H":{"contours":"x"}}'),
                 "contours is a list of contours"),
                ("coord fractional string",
                 doc('{"H":{"contours":[[{"x":"10.5",'
                     '"y":0,"onCurve":true}]]}}'),
                 "coordinates are whole funits"),
                ("coord separators",
                 doc('{"H":{"contours":[[{"x":"1_0",'
                     '"y":0,"onCurve":true}]]}}'),
                 "write 10 without separators or quotes"),
                ("coord empty",
                 doc('{"H":{"contours":[[{"x":"",'
                     '"y":0,"onCurve":true}]]}}'),
                 "give an integer coordinate"),
                ("coord array",
                 doc('{"H":{"contours":[[{"x":[],'
                     '"y":0,"onCurve":true}]]}}'),
                 "give a single integer coordinate"),
                ("onCurve empty",
                 doc('{"H":{"contours":[[{"x":0,"y":0,'
                     '"onCurve":""}]]}}'),
                 "write true or false"),
                ("onCurve array",
                 doc('{"H":{"contours":[[{"x":0,"y":0,'
                     '"onCurve":[]}]]}}'),
                 "write a single true or false"),
                ("vertex array values",
                 doc('{"H":{"contours":[[[0,10,true]]]}}'),
                 'write {"x": 0, "y": 10, '
                 '"onCurve": true} instead of an array'),
                ("undefined",
                 '{"unitsPerEm":undefined,"glyphs":{}}',
                 "JSON has no undefined"),
                ("empty file", "",
                 "file is empty; expected"),
                ("utf16 file",
                 '{"unitsPerEm":2048,"glyphs":{}}'
                 .encode("utf-16"),
                 "looks like UTF-16/32 text"),
                ("png file", b"\x89PNG\r\n\x1a\nxxxx",
                 "is a PNG image"),
                ("pdf file", b"%PDF-1.7\nxxxx",
                 "is a PDF")):
            code, msg = outline_error(data)
            check(f"outline hint {label}",
                  code == "TH070" and needle in msg,
                  msg[-160:])

        # dict(pairs) glyphs conversion: duplicates still
        # named, first duplicate in pair order.
        code, msg = outline_error(
            '{"unitsPerEm":2048,"glyphs":'
            '{"H":{"contours":[]},"A":{"contours":[]},'
            '"H":{"contours":[]}}}')
        check("outline duplicate glyph key TH072",
              code == "TH072"
              and "duplicate key 'H'" in msg, msg[-160:])
        # Canonical, permuted, blank, and multi-contour
        # glyphs convert exactly as before.
        oj.write_text(doc(
            '{"A":{"contours":[[{"x":0,"y":0,'
            '"onCurve":true},{"x":10,"y":0,'
            '"onCurve":false}]]},'
            '"B":{"contours":[]},'
            '"C":{"contours":[[{"y":1,"x":2,'
            '"onCurve":true}]]},'
            '"D":{"contours":[[{"x":0,"y":0,'
            '"onCurve":true}],[{"x":1,"y":1,'
            '"onCurve":false}]]}}'), encoding="utf-8")
        check("outline conversion unchanged",
              outline_input.load_outline_json(oj) == {
                  "A": [[(0, 0, 1), (10, 0, 0)]],
                  "B": [],
                  "C": [[(2, 1, 1)]],
                  "D": [[(0, 0, 1)], [(1, 1, 0)]]})
        for label, data, code, needle in (
                ("out of range",
                 doc('{"A":{"contours":[[{"x":40000,'
                     '"y":0,"onCurve":true}]]}}'),
                 "TH063", "outside int16"),
                ("empty contour",
                 doc('{"A":{"contours":[[]]}}'),
                 "TH070", "empty contour is a schema "
                 "violation"),
                ("schema beats range",
                 doc('{"A":{"contours":[[{"x":40000,'
                     '"y":0,"onCurve":true},'
                     '{"x":0,"y":0}]]}}'),
                 "TH070", "missing: onCurve")):
            got_code, msg = outline_error(data)
            check(f"outline fallback {label}",
                  got_code == code and needle in msg,
                  msg[-160:])

        # Outline-font wrong-file hints + borrow shape.
        of = tmp / "outline.bin"
        for label, data, needle in (
                ("png", b"\x89PNG\r\n\x1a\nxxxx",
                 "is a PNG image"),
                ("pdf", b"%PDF-1.7\n", "is a PDF"),
                ("utf16", '{"a":1}'.encode("utf-16"),
                 "looks like UTF-16/32 text"),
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
        if DEJAVU.is_file():
            got = outline_input.load_outline_font(
                DEJAVU, [("A", False), ("space", False),
                         ("uni00C0", False)])
            check("outline-font simple/composite unchanged",
                  [len(c) for c in got["A"]] == [3, 8]
                  and got["A"][0][:2] == [(700, 1294, 1),
                                          (426, 551, 1)]
                  and got["space"] == []
                  and [len(c) for c in got["uni00C0"]]
                  == [3, 8, 4],
                  f"A={[len(c) for c in got['A']]}")

        # --- exit codes through the CLI -------------------
        cfg.write_text("destination = \"x.ttf\"\n",
                       encoding="utf-8")
        rc, _out, err = run([hello, "--config", str(cfg)])
        check("CLI config hint exit 2",
              rc == 2 and "the output path key is" in err,
              f"rc={rc} {err.strip()[-160:]}")
        cfg.write_bytes(b"PK\x03\x04xxxx")
        rc, _out, err = run([hello, "--config", str(cfg)])
        check("CLI config ZIP exit 2",
              rc == 2 and "ZIP archive" in err,
              f"rc={rc} {err.strip()[-160:]}")
        oj.write_bytes(b"\x89PNG\r\n\x1a\nxxxx")
        rc, _out, err = run(
            [hello, "--no-config", "--outline-json", str(oj)])
        check("CLI outline hint exit 1 TH070",
              rc == 1 and "TH070" in err
              and "PNG image" in err,
              f"rc={rc} {err.strip()[-160:]}")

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
    print(f"test_compiler140_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
