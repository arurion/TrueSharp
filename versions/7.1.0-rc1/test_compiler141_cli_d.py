#!/usr/bin/env python3
"""compiler141 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- Config TOML slips beyond compiler140 name the fix: enum
  synonyms edit distance cannot reach (profile "hint",
  format "human", stab "allow"/"deny", mode "overwrite",
  gasp "append"), a [check] table naming the one-line form,
  color/strict/warnings keys naming their absence, and
  GIF/JPEG/WebP/gzip/7z/RAR/ELF/PE/HTML/true-tag-font files
  passed as --config naming their kind.  Unrecognized slips
  keep the plain message (check = "yes", unknown 'bogus').
- Outline JSON slips beyond compiler140: upem/points field
  aliases, an exporter array form for glyphs (items with a
  "name", or bare names) naming its keyed-object conversion
  with its own first name, a comma-decimal coordinate, and
  the same wrong-file kinds on both outline inputs.  Codes
  stay TH070.
- CLI argument slips: --json/--font/--color/--strict/
  --dry-run and kin name their fix or its absence (no more
  --font -> --format mis-suggestion), enum synonyms
  (--profile hint, --format human, --stab-host-time allow),
  --selector-band separators/binary, an unknown flag with
  no source naming both problems, and wrong files in the
  source / --input-font positions naming their kind and
  home option (TH001/TH070 and exit codes unchanged).
- Performance, result unchanged: _line_col caches the
  encoded bytes/split lines for the most recent source and
  counts newline bytes in C instead of re-encoding,
  re-splitting, and decoding the whole prefix per
  diagnostic; blank outline glyphs skip the general loop's
  bookkeeping; combined [[modify.glyphs]] entries
  (unicode+name and kin) convert whole-list, with
  heterogeneous/bad lists falling back to the per-entry
  loop and its exact diagnostics.  Measured values are in
  the compiler141 system-D report; this suite pins the
  behavior, not timings.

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
    import truesharp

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
                ("profile hint", 'profile = "hint"\n',
                 "hinting an existing font is 'modify'"),
                ("profile hinting", 'profile = "hinting"\n',
                 "synthesizing one is 'standalone'"),
                ("format human", 'format = "human"\n',
                 "did you mean 'text'?"),
                ("format plain", 'format = "plain"\n',
                 "did you mean 'text'?"),
                ("stab allow",
                 '[modify]\nstab_host_time = "allow"\n',
                 "allowing coexistence by relocating "
                 "is 'relocate'"),
                ("stab deny",
                 '[modify]\nstab_host_time = "deny"\n',
                 "did you mean 'forbid'?"),
                ("mode overwrite",
                 '[modify]\nmode = "overwrite"\n',
                 "did you mean 'replace'?"),
                ("gasp append",
                 '[modify.components]\ngasp = "append"\n',
                 "gasp supports only keep/replace"),
                ("check table", "[check]\nenabled = true\n",
                 "write check = true or check = false "
                 "on one line, not a table"),
                ("color key", 'color = "always"\n',
                 "there is no color setting"),
                ("no_color key", "no_color = true\n",
                 "there is no color setting"),
                ("strict key", "strict = true\n",
                 "there is no strict/warnings setting"),
                ("warnings key", "warnings = false\n",
                 "'quiet' suppresses only the success "
                 "summary")):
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

        # --- config wrong-file hints ----------------------
        for label, data, needle in (
                ("gif", b"GIF89a....", "a GIF image"),
                ("jpeg", b"\xff\xd8\xff\xe0....",
                 "a JPEG image"),
                ("webp", b"RIFF....WEBP", "a WebP image"),
                ("gzip", b"\x1f\x8b....", "a gzip archive"),
                ("7z", b"7z\xbc\xaf\x27\x1c....",
                 "a 7z archive"),
                ("rar", b"Rar!....", "a RAR archive"),
                ("elf", b"\x7fELF....", "an ELF executable"),
                ("pe", b"MZ....", "a Windows executable"),
                ("html", b"<!DOCTYPE html><html>",
                 "HTML/XML text"),
                ("true font", b"true\x00\x01xxxx",
                 "looks like a font binary")):
            err = cfg_error(data)
            check(f"config wrong-file hint {label}",
                  needle in err, err[-160:])
        # A bare key that merely starts with a magic word is
        # still TOML, not a binary.
        err = cfg_error("true = = 1\n")
        check("config true key not mislabeled font",
              "font binary" not in err, err[-160:])

        # Combined-entry whole-list conversion equals the
        # per-entry result, key order included; bad and
        # heterogeneous lists keep exact diagnostics.
        cfg.write_text(
            '[[modify.glyphs]]\nname = "A"\nunicode = 65\n'
            '[[modify.glyphs]]\nunicode = 66\nname = "B"\n',
            encoding="utf-8")
        got = cli_config.load(cfg)["modify"]["glyphs"]
        check("config glyphs unicode+name unchanged",
              got == [{"unicode": 65, "name": "A"},
                      {"unicode": 66, "name": "B"}]
              and [list(e) for e in got]
              == [["unicode", "name"]] * 2)
        cfg.write_text(
            "[[modify.glyphs]]\ngid = 3\nunicode = 65\n"
            "[[modify.glyphs]]\ngid = 4\nname = \"B\"\n",
            encoding="utf-8")
        check("config glyphs heterogeneous unchanged",
              cli_config.load(cfg)["modify"]["glyphs"] == [
                  {"unicode": 65, "gid": 3},
                  {"gid": 4, "name": "B"}])
        cfg.write_text(
            '[[modify.glyphs]]\nunicode = 65\nname = "A"\n'
            "[[modify.glyphs]]\nunicode = -1\n"
            'name = "B"\n', encoding="utf-8")
        err = cfg_error(cfg.read_text(encoding="utf-8"))
        check("config glyphs combined fallback diagnostic",
              "modify.glyphs[1].unicode" in err
              and "code points run" in err, err[-160:])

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
                ("upem alias", '{"upem":2048,"glyphs":{}}',
                 "unexpected: 'upem' (did you mean "
                 "'unitsPerEm'?)"),
                ("points alias",
                 doc('{"H":{"points":[]}}'),
                 "unexpected: 'points' (did you mean "
                 "'contours'?)"),
                ("glyphs item array",
                 '{"unitsPerEm":2048,"glyphs":'
                 '[{"name":"H","contours":[]}]}',
                 'move each item\'s "name" to its key, '
                 'e.g. {"H": {"contours": [...]}}'),
                ("glyphs name array",
                 '{"unitsPerEm":2048,"glyphs":["H"]}',
                 "not an array of names"),
                ("coord comma decimal",
                 doc('{"H":{"contours":[[{"x":"10,5",'
                     '"y":0,"onCurve":true}]]}}'),
                 "coordinates are whole funits"),
                ("gif file", b"GIF89a....", "is a GIF image"),
                ("jpeg file", b"\xff\xd8\xff\xe0..",
                 "is a JPEG image"),
                ("gzip file", b"\x1f\x8b....",
                 "is a gzip archive"),
                ("elf file", b"\x7fELF....",
                 "is an ELF executable")):
            code, msg = outline_error(data)
            check(f"outline hint {label}",
                  code == "TH070" and needle in msg,
                  msg[-160:])

        # Blank glyphs convert exactly as before.
        oj.write_text(doc(
            '{"A":{"contours":[]},"B":{"contours":'
            '[[{"x":0,"y":0,"onCurve":true}]]},'
            '"C":{"contours":[]}}'), encoding="utf-8")
        check("outline blank conversion unchanged",
              outline_input.load_outline_json(oj) == {
                  "A": [], "B": [[(0, 0, 1)]], "C": []})

        # Outline-font wrong-file kinds.
        of = tmp / "outline.bin"
        for label, data, needle in (
                ("gif", b"GIF89a....", "is a GIF image"),
                ("gzip", b"\x1f\x8b....", "is a gzip archive"),
                ("pe", b"MZ....", "is a Windows executable")):
            of.write_bytes(data)
            try:
                outline_input.load_outline_font(of, [])
                msg = ""
            except outline_input.OutlineError as e:
                msg = f"{e.code} {e.message}"
            check(f"outline-font hint {label}",
                  msg.startswith("TH070") and needle in msg,
                  msg[-160:])

        # --- _line_col equivalence -------------------------
        def reference(src, byte_pos):
            raw = src.encode("utf-8", errors="replace")
            byte_pos = max(0, min(byte_pos, len(raw)))
            prefix = raw[:byte_pos].decode(
                "utf-8", errors="replace")
            line = prefix.count("\n") + 1
            col = len(prefix) - (prefix.rfind("\n") + 1) + 1
            lines = src.splitlines()
            text = lines[line - 1] \
                if 0 < line <= len(lines) else ""
            return line, col, text

        ok = True
        for src in ("aé\nbé\n", "x\r\ny\r\n", "a\ud800b\nc",
                    "", "\n\n", "tab\té\n", "no newline",
                    "日本語\n次の行\n"):
            for pos in range(
                    -2, len(src.encode("utf-8", "replace")) + 3):
                if truesharp._line_col(src, pos) \
                        != reference(src, pos):
                    ok = False
        check("_line_col equivalence", ok)

        # --- CLI argument hints ---------------------------
        for label, args, needle in (
                ("--json", ["--json", hello],
                 "for JSON diagnostics write --format json"),
                ("--font", ["--font", "x.ttf", hello],
                 "name the font input meant: --input-font"),
                ("--color", ["--color=always", hello],
                 "there is no color option"),
                ("--no-color", ["--no-color", hello],
                 "no color option to turn off"),
                ("--strict", ["--strict", hello],
                 "there is no strict flag"),
                ("--dry-run", ["--dry-run", hello],
                 "the validate-only flag is --check"),
                ("--silent", ["--silent", hello],
                 "the closest flag is --quiet"),
                ("--profile hint",
                 ["--profile=hint", hello],
                 "did you mean 'modify'?"),
                ("--format human",
                 ["--format=human", hello],
                 "did you mean 'text'?"),
                ("--stab allow",
                 ["--stab-host-time=allow", hello],
                 "did you mean 'relocate'?"),
                ("--selector-band separators",
                 ["--selector-band=1,000", hello],
                 "write 1000 without separators"),
                ("--selector-band binary",
                 ["--selector-band=0b101", hello],
                 "write 5 in decimal")):
            rc, _out, err = run(args + ["--no-config"])
            check(f"CLI hint {label}",
                  rc == 2 and needle in err,
                  f"rc={rc} {err.strip()[-160:]}")
        rc, _out, err = run(["--bogus"])
        check("CLI unknown flag without source names both",
              rc == 2
              and "required: source (also unrecognized: "
                  "--bogus)" in err,
              f"rc={rc} {err.strip()[-160:]}")
        rc, _out, err = run(["-x"])
        check("CLI unknown short without source names both",
              rc == 2 and "also unrecognized: -x" in err,
              f"rc={rc} {err.strip()[-160:]}")
        rc, _out, err = run(["--bogus", hello, "--no-config"])
        check("CLI unknown flag plain kept",
              rc == 2
              and err.rstrip().endswith(
                  "unrecognized arguments: --bogus"),
              f"rc={rc} {err.strip()[-160:]}")

        # Wrong files in source / --input-font positions.
        rc, _out, err = run(
            [str(ROOT / "examples" / "outline-H.json"),
             "--no-config", "--check"])
        check("CLI outline JSON as source TH001 note",
              rc == 1 and "TH001" in err
              and "pass it to --outline-json" in err,
              f"rc={rc} {err.strip()[-160:]}")
        src_cfg = tmp / "cfg.tsharp"
        src_cfg.write_text('profile = "standalone"\n',
                           encoding="utf-8")
        rc, _out, err = run([str(src_cfg), "--no-config",
                             "--check"])
        check("CLI config TOML as source TH001 note",
              rc == 1 and "TH001" in err
              and "pass it to --config" in err,
              f"rc={rc} {err.strip()[-160:]}")
        if DEJAVU.is_file():
            rc, _out, err = run([str(DEJAVU), "--no-config",
                                 "--check"])
            check("CLI font as source exit 2 kind named",
                  rc == 2 and "looks like a font binary"
                  in err and "--input-font" in err,
                  f"rc={rc} {err.strip()[-160:]}")
            rc, _out, err = run(
                [str(ROOT / "examples" / "hint-H.tsharp"),
                 "--no-config", "--check", "--input-font",
                 str(ROOT / "examples" / "outline-H.json")])
            check("CLI JSON as --input-font TH070 note",
                  rc == 1 and "TH070" in err
                  and "looks like JSON text" in err,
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
        for label, args, digest in anchors:
            out_path = tmp / f"{label}.ttf"
            rc, _out, err = run(args + ["-o", str(out_path)])
            ok = rc == 0 and err == "" and out_path.is_file() \
                and hashlib.sha256(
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
    print(f"test_compiler141_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
