#!/usr/bin/env python3
"""compiler135 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- A case/separator-only config key (FORMAT, FPGM, NAME,
  Input-Font) and a misplaced case variant (Mode at top level,
  Profile under [modify]) name the intended key/table; edit
  distance alone suggested nothing for the short all-caps
  spellings.  Unrelated keys keep the plain message.
- Outline JSON field variants (X for x, ON_CURVE for onCurve)
  name the intended field, and a dropped list level
  (contours: [vertex, ...], contours: vertex, a bare contour
  list as the glyph item, a top-level array) says how to wrap
  it.  Codes stay TH070; unrelated fields get no suggestion.
- Performance, result unchanged: well-formed outline vertices
  take a fast path (no per-vertex dict/set/detail call) and
  the count/int16-range validation is fused into the vertex
  loop instead of re-walking every point.  Error precedence
  is unchanged: a schema error later in the glyph still wins
  over an earlier out-of-range coordinate, and the count
  overflow still wins over the range error.  Measured values
  are in reports/compiler135-d.md; this suite pins the
  behavior, not timings.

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

        # --- config key case/separator suggestions --------------
        for label, text, needle in (
                ("FORMAT", 'FORMAT = "json"\n',
                 "unknown key 'FORMAT' (did you mean 'format'?)"),
                ("FPGM", '[modify.components]\nFPGM = "keep"\n',
                 "(did you mean 'fpgm'?)"),
                ("NAME", '[[modify.glyphs]]\nNAME = "A"\n',
                 "(did you mean 'name'?)"),
                ("Mode misplaced", 'Mode = "replace"\n',
                 "it belongs in the [modify] table as "
                 "'modify.mode'"),
                ("Profile misplaced",
                 '[modify]\nProfile = "modify"\n',
                 "'profile' is a top-level key"),
                ("INPUT_FONT", 'INPUT_FONT = "x.ttf"\n',
                 "the Modify input font belongs in the "
                 "[modify] table as 'modify.input'"),
                ("Input-Font in modify",
                 '[modify]\nInput-Font = "x.ttf"\n',
                 "the Modify input font is 'modify.input'"),
                ("Mode in components",
                 '[modify.components]\nMode = "keep"\n',
                 "'mode' belongs in the [modify] table as "
                 "'modify.mode'")):
            err = cfg_error(text)
            check(f"config suggestion {label}", needle in err,
                  err[-160:])
        err = cfg_error("bogus = 1\n")
        check("config unrelated key: no suggestion",
              "unknown key 'bogus'; allowed:" in err
              and "did you mean" not in err, err[-160:])
        cfg.write_text('profile = "standalone"\ncheck = true\n',
                       encoding="utf-8")
        check("config normal load unchanged",
              cli_config.load(cfg) == {
                  "top": {"profile": "standalone", "check": True},
                  "modify": {}})

        # Same through the CLI: usage error, exit 2.
        cfg.write_text('FORMAT = "json"\n', encoding="utf-8")
        rc, _out, err = run(["--config", str(cfg), hello,
                             "--check"])
        check("CLI FORMAT config exit 2 with suggestion",
              rc == 2 and "(did you mean 'format'?)" in err,
              f"rc={rc} {err.strip()[-160:]}")

        # --- outline JSON hints ---------------------------------
        oj = tmp / "o.json"

        def outline_error(text):
            oj.write_text(text, encoding="utf-8")
            try:
                outline_input.load_outline_json(oj)
            except outline_input.OutlineError as e:
                return e.code, e.message
            return "", ""

        for label, text, needle in (
                ("top-level array", "[]",
                 'expected {"unitsPerEm": 2048, "glyphs": {...}}'),
                ("item is contour list",
                 '{"unitsPerEm":2048,"glyphs":{"H":'
                 '[[{"x":0,"y":0,"onCurve":true}]]}}',
                 'wrap the contour list: {"contours": [[...]]}'),
                ("contours is one vertex",
                 '{"unitsPerEm":2048,"glyphs":{"H":{"contours":'
                 '{"x":0,"y":0,"onCurve":true}}}}',
                 "a single vertex still needs both list levels"),
                ("contours is vertex list",
                 '{"unitsPerEm":2048,"glyphs":{"H":{"contours":'
                 '[{"x":0,"y":0,"onCurve":true},'
                 '{"x":1,"y":1,"onCurve":false}]}}}',
                 "wrap the vertices of one contour in [...]"),
                ("X for x",
                 '{"unitsPerEm":2048,"glyphs":{"H":{"contours":'
                 '[[{"X":0,"y":0,"onCurve":true}]]}}}',
                 "unexpected: 'X' (did you mean 'x'?)"),
                ("ON_CURVE for onCurve",
                 '{"unitsPerEm":2048,"glyphs":{"H":{"contours":'
                 '[[{"x":0,"y":0,"ON_CURVE":true}]]}}}',
                 "unexpected: 'ON_CURVE' "
                 "(did you mean 'onCurve'?)")):
            code, msg = outline_error(text)
            check(f"outline hint {label}",
                  code == "TH070" and needle in msg,
                  f"{code} {msg[-160:]}")
        code, msg = outline_error(
            '{"unitsPerEm":2048,"glyphs":{"H":{"contours":'
            '[[{"x":0,"y":0,"onCurve":true,"zz":1}]]}}}')
        check("outline unrelated field: no suggestion",
              code == "TH070" and "unexpected: 'zz'" in msg
              and "did you mean" not in msg, msg[-160:])

        # Same through the CLI: diagnostic, exit 1.
        oj.write_text(
            '{"unitsPerEm":2048,"glyphs":{"H":{"contours":'
            '[{"x":0,"y":0,"onCurve":true}]},"space":'
            '{"contours":[]}}}', encoding="utf-8")
        rc, _out, err = run(
            ["--no-config",
             str(ROOT / "examples" / "standalone-H.tsharp"),
             "--outline-json", str(oj), "--check"])
        check("CLI dropped contour level TH070 exit 1",
              rc == 1 and "TH070" in err
              and "wrap the vertices of one contour" in err,
              f"rc={rc} {err.strip()[-200:]}")

        # --- vertex fast path: result + precedence --------------
        oj.write_text(
            '{"unitsPerEm":2048,"glyphs":{"H":{"contours":'
            '[[{"y":5,"onCurve":false,"x":3},'
            '{"onCurve":true,"x":-32768,"y":32767}]]},'
            '"space":{"contours":[]}}}', encoding="utf-8")
        check("fast path field order + int16 edges",
              outline_input.load_outline_json(oj) == {
                  "H": [[(3, 5, 0), (-32768, 32767, 1)]],
                  "space": []})

        calls = {"detail": 0, "counts": 0}
        real_detail = outline_input._vertex_detail
        real_counts = outline_input._check_counts

        def counting_detail(p):
            calls["detail"] += 1
            return real_detail(p)

        def counting_counts(name, contours):
            calls["counts"] += 1
            return real_counts(name, contours)

        outline_input._vertex_detail = counting_detail
        outline_input._check_counts = counting_counts
        try:
            glyphs = {f"g{i}": {"contours": [[
                {"x": j, "y": j, "onCurve": True}
                for j in range(20)]]} for i in range(50)}
            oj.write_text(json.dumps(
                {"unitsPerEm": 2048, "glyphs": glyphs}),
                encoding="utf-8")
            loaded = outline_input.load_outline_json(oj)
            check("fast path skips detail/count re-walk",
                  len(loaded) == 50 and calls == {"detail": 0,
                                                  "counts": 0},
                  str(calls))
            code, _msg = outline_error(
                '{"unitsPerEm":2048,"glyphs":{"H":{"contours":'
                '[[{"x":0.5,"y":0,"onCurve":true}]]}}}')
            check("malformed vertex still detailed",
                  code == "TH070" and calls["detail"] == 1,
                  str(calls))
        finally:
            outline_input._vertex_detail = real_detail
            outline_input._check_counts = real_counts

        # Schema error later in the glyph beats an earlier
        # out-of-range coordinate (pre-change precedence).
        code, msg = outline_error(
            '{"unitsPerEm":2048,"glyphs":{"H":{"contours":'
            '[[{"x":99999,"y":0,"onCurve":true},'
            '{"x":0.5,"y":0,"onCurve":true}]]}}}')
        check("schema error wins over earlier range error",
              code == "TH070" and "point 1" in msg, msg[-160:])
        code, msg = outline_error(
            '{"unitsPerEm":2048,"glyphs":{"H":{"contours":'
            '[[{"x":99999,"y":0,"onCurve":true}]]}}}')
        check("range error alone is TH063",
              code == "TH063" and "outside int16" in msg
              and "point 0" in msg, msg[-160:])
        # Count overflow wins over the range error, same text.
        big = {"unitsPerEm": 2048, "glyphs": {"H": {"contours": [
            [{"x": 99999, "y": 0, "onCurve": True}]
            + [{"x": 0, "y": 0, "onCurve": True}] * 65535]}}}
        oj.write_text(json.dumps(big), encoding="utf-8")
        try:
            outline_input.load_outline_json(oj)
            code, msg = "", ""
        except outline_input.OutlineError as e:
            code, msg = e.code, e.message
        check("count overflow wins over range error",
              code == "TH063" and "65536 points" in msg,
              msg[-160:])
        # Duplicate vertex key still detected on the fast path.
        code, msg = outline_error(
            '{"unitsPerEm":2048,"glyphs":{"H":{"contours":'
            '[[{"x":1,"x":2,"y":0,"onCurve":true}]]}}}')
        check("duplicate vertex key still TH070",
              code == "TH070" and "duplicate key 'x'" in msg,
              msg[-160:])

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
    print(f"test_compiler135_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
