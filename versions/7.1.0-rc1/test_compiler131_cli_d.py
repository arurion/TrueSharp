#!/usr/bin/env python3
"""compiler131 system D: diagnostic / CLI usability (beta2
maintenance).

Real-use slips around the two CLI convenience inputs -- the
truesharp.toml config and the standalone outline input -- used
to produce messages that named the rule but not the fix: enum
near misses (keep_append, JSON, keep), quoted booleans/integers,
unicode = "H" / "U+0048", a key in the wrong table (profile
inside [modify], [Modify], input_font), a single
[modify.glyphs] table, outline-JSON field diffs the user had
to compute by eye, a bad vertex with no contour/point index,
float coordinates / onCurve = 1 from an exporter, the two
outline inputs swapped (--outline-json given a font and vice
versa), a UTF-8 BOM from a Windows editor, and extra/missing
outline glyphs invisible in the summary.  These tests pin the
improved messages, the unchanged exit-code contract (config
2, outline THxxx 1), and byte-identical output for normal,
BOM, and extra-item inputs.  Counts here are this suite only;
do not add to acceptance headline.  Not a GA/freeze/completion
declaration.
"""
from __future__ import annotations
import json, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
DEJAVU = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args):
    r = subprocess.run(CLI + args, capture_output=True, text=True,
                       cwd=ROOT)
    return r.returncode, r.stdout, r.stderr


def main():
    sys.path.insert(0, str(ROOT))
    import cli_config
    import outline_input

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def config_error(text):
            p = tmp / "c.toml"
            p.write_text(text, encoding="utf-8")
            try:
                cli_config.load(p)
            except cli_config.ConfigError as e:
                return str(e)
            return ""

        # --- config: enum near misses name the intended value ---
        for label, text, needle in (
                ("underscore", '[modify]\nmode = "keep_append"\n',
                 "did you mean 'keep-append'?"),
                ("case", 'format = "JSON"\n',
                 "did you mean 'json'?"),
                ("prefix", '[modify]\nmode = "keep"\n',
                 "did you mean 'keep-append'?"),
                ("typo", 'profile = "modfy"\n',
                 "did you mean 'modify'?"),
                ("spaces", 'format = " json "\n',
                 "did you mean 'json'?"),
                ("gasp keep-append",
                 '[modify.components]\ngasp = "keep-append"\n',
                 "gasp supports only keep/replace")):
            err = config_error(text)
            check(f"config enum {label}", needle in err, err)
        err = config_error('format = "yaml"\n')
        check("config enum unrelated: no suggestion",
              "must be one of text|json" in err
              and "did you mean" not in err, err)
        err = config_error("profile = 123\n")
        check("config enum wrong type lists choices",
              "'profile' must be one of auto|standalone|modify"
              in err, err)

        # --- config: quoted/wrong-typed scalars name the fix ---
        for label, text, needle in (
                ("bool quoted", 'check = "true"\n',
                 "write true without quotes"),
                ("bool yes unchanged", 'check = "yes"\n',
                 "must be a boolean (true/false), got str 'yes'"),
                ("bool int", "check = 1\n", "write true"),
                ("int quoted", '[modify]\nselector_band = "20"\n',
                 "write 20 without quotes"),
                ("int float", "[modify]\nselector_band = 20.0\n",
                 "write 20 without a decimal point"),
                ("unicode char", '[[modify.glyphs]]\nunicode = "H"\n',
                 "write unicode = 72 (0x48)"),
                ("unicode U+", '[[modify.glyphs]]\n'
                 'unicode = "U+0048"\n',
                 "write unicode = 72 (0x48) without quotes"),
                ("unicode surrogate",
                 "[[modify.glyphs]]\nunicode = 0xD800\n",
                 "excluding surrogates 0xD800..0xDFFF"),
                ("gid quoted", '[[modify.glyphs]]\ngid = "42"\n',
                 "write 42 without quotes")):
            err = config_error(text)
            check(f"config scalar {label}", needle in err, err)

        # --- config: keys in the wrong table, both directions ---
        for label, text, needle in (
                ("profile in modify",
                 '[modify]\nprofile = "modify"\n',
                 "'profile' is a top-level key"),
                ("outline-json in modify",
                 '[modify]\noutline-json = "x.json"\n',
                 "'outline_json' is a top-level key"),
                ("capital Modify", '[Modify]\nmode = "replace"\n',
                 "table name is lowercase [modify]"),
                ("input_font top", 'input_font = "x.ttf"\n',
                 "as 'modify.input'"),
                ("stab-host-time top", 'stab-host-time = "forbid"\n',
                 "as 'modify.stab_host_time'"),
                ("mode in components",
                 '[modify.components]\nmode = "replace"\n',
                 "as 'modify.mode'"),
                ("codepoint alias",
                 "[[modify.glyphs]]\ncodepoint = 72\n",
                 "did you mean 'unicode'?"),
                ("glyphs single table",
                 '[modify.glyphs]\nname = "H"\n',
                 "use double brackets [[modify.glyphs]]"),
                ("output table", '[output]\npath = "x.ttf"\n',
                 "plain string, not a table")):
            err = config_error(text)
            check(f"config placement {label}", needle in err, err)

        # --- config: BOM tolerated, double BOM still an error ---
        p = tmp / "bom.toml"
        p.write_bytes(b'\xef\xbb\xbfformat = "json"\n')
        check("config BOM loads + declared_format",
              cli_config.load(p)["top"] == {"format": "json"}
              and cli_config.declared_format(p) == "json")
        p.write_bytes(b'\xef\xbb\xbf\xef\xbb\xbfformat = "json"\n')
        try:
            cli_config.load(p)
            double_bom = ""
        except cli_config.ConfigError as e:
            double_bom = str(e)
        check("config double BOM still ConfigError",
              "invalid TOML" in double_bom, double_bom)

        # --- outline JSON: field/type errors name the fix ---
        def outline_error(doc):
            q = tmp / "o.json"
            if isinstance(doc, bytes):
                q.write_bytes(doc)
            else:
                q.write_text(json.dumps(doc), encoding="utf-8")
            try:
                outline_input.load_outline_json(q)
            except outline_input.OutlineError as e:
                return e.code, e.message
            return "", ""

        def glyph_doc(item):
            return {"unitsPerEm": 2048, "glyphs": {"H": item}}

        vertex = {"x": 0, "y": 0, "onCurve": True}
        for label, doc, needle in (
                ("missing unitsPerEm", {"glyphs": {}},
                 "missing: unitsPerEm"),
                ("units_per_em typo",
                 {"units_per_em": 2048, "glyphs": {}},
                 "unexpected: 'units_per_em' "
                 "(did you mean 'unitsPerEm'?)"),
                ("unitsPerEm quoted",
                 {"unitsPerEm": "2048", "glyphs": {}},
                 "write 2048 without quotes"),
                ("item points", glyph_doc({"points": []}),
                 "missing: contours; unexpected: 'points'"),
                ("item advance",
                 glyph_doc({"contours": [], "advance": 1000}),
                 "unexpected: 'advance'"),
                ("contour not list",
                 glyph_doc({"contours": [{"points": []}]}),
                 "contour 0 must be a list of vertices, "
                 "got object"),
                ("vertex array",
                 glyph_doc({"contours": [[[0, 0, True]]]}),
                 "contour 0 point 0 vertex must be a JSON "
                 "object, got list"),
                ("vertex float coord",
                 glyph_doc({"contours": [[
                     {**vertex, "x": 10.5}]]}),
                 "at contour 0 point 0: x must be an integer "
                 "(funits), got float 10.5"),
                ("vertex onCurve int",
                 glyph_doc({"contours": [[
                     {**vertex, "onCurve": 1}]]}),
                 "onCurve must be a boolean, got int 1; "
                 "write true"),
                ("vertex on_curve",
                 glyph_doc({"contours": [[
                     {"x": 0, "y": 0, "on_curve": True}]]}),
                 "missing: onCurve; unexpected: 'on_curve' "
                 "(did you mean 'onCurve'?)"),
                ("coord overflow index",
                 glyph_doc({"contours": [[
                     vertex, {**vertex, "x": 40000}]]}),
                 "outside int16 (spec 1.1.2(1)) "
                 "at contour 0 point 1"),
                ("empty file", b"",
                 "outline JSON is malformed: file is empty")):
            code, msg = outline_error(doc)
            check(f"outline {label}",
                  code in ("TH070", "TH063") and needle in msg,
                  f"{code} {msg}")
        code, msg = outline_error(
            b'\xef\xbb\xbf{"unitsPerEm": 2048, "glyphs": {}}')
        check("outline JSON BOM loads", code == "", msg)

        # --- swapped outline inputs name the other flag ---
        if DEJAVU.is_file():
            code, msg = outline_error(DEJAVU.read_bytes()[:64])
            check("font given to --outline-json",
                  code == "TH070" and "--outline-font" in msg, msg)
        q = tmp / "o.ttf"
        q.write_text('{"unitsPerEm": 2048, "glyphs": {}}',
                     encoding="utf-8")
        try:
            outline_input.load_outline_font(q, [])
            swapped = ""
        except outline_input.OutlineError as e:
            swapped = e.message
        check("JSON given to --outline-font",
              "--outline-json" in swapped, swapped)
        q.write_bytes(b"")
        try:
            outline_input.load_outline_font(q, [])
            empty = ""
        except outline_input.OutlineError as e:
            empty = e.message
        check("empty outline font", "is empty" in empty, empty)

        # --- summary info: ignored/missing only when non-empty ---
        src = tmp / "h.tsharp"
        src.write_text('glyph("H") {}\nglyph("space") {}\n',
                       encoding="utf-8")
        oj = tmp / "h.json"
        oj.write_text(json.dumps({"unitsPerEm": 2048, "glyphs": {
            "H": {"contours": []},
            "spcae": {"contours": []}}}), encoding="utf-8")
        _contours, info = outline_input.prepare_outline(
            src.read_text(encoding="utf-8"), json_path=str(oj))
        check("summary ignored+missing glyphs",
              info.get("ignored_glyphs") == ["spcae"]
              and info.get("missing_glyphs") == ["space"],
              str(info))

        # --- CLI end to end: exit codes + byte invariance ---
        hello = ROOT / "examples" / "hello.tsharp"
        bad_cfg = tmp / "bad.toml"
        bad_cfg.write_text('[modify]\nmode = "keep_append"\n',
                           encoding="utf-8")
        rc, out, err = run(["--config", str(bad_cfg), str(hello),
                            "-o", str(tmp / "x.ttf")])
        check("CLI config error exit 2 + suggestion",
              rc == 2 and "did you mean 'keep-append'?" in err
              and not (tmp / "x.ttf").exists(), err.strip())
        # BOM config declaring json shapes its own error report
        bad_cfg.write_bytes(
            b'\xef\xbb\xbfformat = "json"\nunknown_key = 1\n')
        rc, out, err = run(["--config", str(bad_cfg), str(hello),
                            "-o", str(tmp / "x.ttf")])
        try:
            doc = json.loads(out)
        except Exception:
            doc = {}
        check("CLI BOM config json error shaping",
              rc == 2 and "unknown key 'unknown_key'"
              in doc.get("error", ""), out.strip()[:200])

        standalone = ROOT / "examples" / "standalone-H.tsharp"
        outline = ROOT / "examples" / "outline-H.json"
        plain = tmp / "plain.ttf"
        rc, out, err = run(["--no-config", str(standalone),
                            "--outline-json", str(outline),
                            "-o", str(plain), "--format", "json"])
        doc = json.loads(out) if rc == 0 else {}
        check("CLI normal outline summary unchanged shape",
              rc == 0 and doc.get("outline", {}).get("glyphs") == 2
              and "ignored_glyphs" not in doc.get("outline", {})
              and "missing_glyphs" not in doc.get("outline", {}),
              out.strip()[:200])
        bom_oj = tmp / "bom.json"
        bom_oj.write_bytes(b"\xef\xbb\xbf" + outline.read_bytes())
        bom_out = tmp / "bom.ttf"
        rc, out, err = run(["--no-config", str(standalone),
                            "--outline-json", str(bom_oj),
                            "-o", str(bom_out)])
        check("CLI BOM outline JSON bytes identical",
              rc == 0 and bom_out.read_bytes() == plain.read_bytes(),
              (out + err).strip()[:200])
        # extra item: ignored, named in summary, bytes identical
        extra = json.loads(outline.read_text(encoding="utf-8"))
        extra["glyphs"]["spcae"] = {"contours": []}
        extra_oj = tmp / "extra.json"
        extra_oj.write_text(json.dumps(extra), encoding="utf-8")
        extra_out = tmp / "extra.ttf"
        rc, out, err = run(["--no-config", str(standalone),
                            "--outline-json", str(extra_oj),
                            "-o", str(extra_out),
                            "--format", "json"])
        doc = json.loads(out) if rc == 0 else {}
        check("CLI extra item ignored+named, bytes identical",
              rc == 0
              and doc.get("outline", {}).get("ignored_glyphs")
              == ["spcae"]
              and extra_out.read_bytes() == plain.read_bytes(),
              out.strip()[:200])
        # missing declared glyph: TH071 exit 1, named in summary
        missing = json.loads(outline.read_text(encoding="utf-8"))
        del missing["glyphs"]["space"]
        missing_oj = tmp / "missing.json"
        missing_oj.write_text(json.dumps(missing), encoding="utf-8")
        rc, out, err = run(["--no-config", str(standalone),
                            "--outline-json", str(missing_oj),
                            "-o", str(tmp / "missing.ttf"),
                            "--format", "json"])
        doc = json.loads(out) if out.strip() else {}
        check("CLI missing glyph TH071 exit 1 + summary names it",
              rc == 1
              and doc.get("outline", {}).get("missing_glyphs")
              == ["space"]
              and any(d.get("code") == "TH071"
                      for d in doc.get("diagnostics", []))
              and not (tmp / "missing.ttf").exists(),
              out.strip()[:300])

    passed = sum(1 for _, ok in RESULTS if ok)
    print(f"test_compiler131_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
