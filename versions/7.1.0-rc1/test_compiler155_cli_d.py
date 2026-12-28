#!/usr/bin/env python3
"""compiler155 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- CLI argument slips beyond compiler154 name the fix or the
  concrete absence: OpenType script tags (--latn/--cyrl/
  --grek/--arab/--hebr/--hani/--hira/--hang/--deva/--beng/
  --taml/--telu/--knda/--mlym/--gujr/--guru/--armn/--geor/
  --cher (was --check)/--ethi/--laoo/--khmr/--mymr/--sinh/
  --orya (was --format)/--mong (was --config)/--tibt/
  --yiii/--bopo/--zyyy/--zinh), the remaining feature tags
  (--abvm/--blwm/--cswh/--curs/--dtls/--flac/--half/--isol/
  --medi/--fina/--med2/--fin2/--fin3/--rclt/--rlig/--rtla/
  --rtlm/--ssty/--stch/--titl/--trad/--rvrn), CSS
  text-layout properties (--text-indent/--text-overflow/
  --white-space/--text-decoration/--text-shadow/
  --text-justify/--text-orientation/--unicode-bidi/
  --initial-letter/--hanging-punctuation/
  --text-spacing-trim/--overflow), Unicode-block coverage
  words (--basic-latin/--latin-1/--latin-extended/
  --general-punctuation/--currency-symbols/
  --mathematical-operators/--arrows/--dingbats/
  --emoticons/--pictographs), and custom variation axes
  (--SOFT/--WONK/--CASL/--CRSV/--MONO).  Enum slips:
  --profile hinting-font -> modify, automatic-font/
  detect-font/guess-font -> auto, render/rasterize/subset/
  instantiate/compose-font name the distinction; --format
  stream and debug/trace/info/warn/error/fatal are not
  diagnostic formats; --mode overwrite-instructions ->
  replace, keep-all/append-existing -> keep-append,
  prepend names both modes; --stab-host-time prohibit/
  disallow/prevent/forbid-coexistence -> forbid,
  shift-host-time/move-host-time -> relocate, yield/defer
  name both modes.  --selector-band larger data sizes
  (20zb/20zib/20tbit), ratio/length/volume/temperature/
  electrical units (20ppb/20nm/20gal/20celsius/20volt/
  20hertz), and a decimal with such a unit (20.5zb/
  20.5ppb/20.5nm) name their fix.  Unrelated slips keep
  the stock message (--bogus, --format yaml, --mode
  preserve, --stab-host-time ignore/tolerate,
  --selector-band inf/twenty).
- Config TOML slips at the same level: the absent
  settings above at both levels (shared
  _absent_setting_hint; SOFT by its normalized key soft;
  cher was mis-suggested as 'check', orya as 'format'),
  the enum slips above (gasp included for prepend,
  overwrite-instructions, and append-existing; keep-all
  already suggested 'keep-append'/'keep' by edit
  distance and is unchanged), and quoted selector_band
  units/spellings as on the CLI.
- Outline JSON slips: the script-tag/feature-tag/CSS
  (camelCase)/coverage (camelCase)/axis (both cases)
  fields at top level, item level, and beside x/y/onCurve
  at vertex level; kind words latn/cher/abvm/rlig/soft/
  wonk/arrows/dingbats/emoticons/overflow/textindent/
  whitespace (type field, array vertex, and the onCurve
  string value); and string coordinates with the
  units/spellings above.  Codes stay TH070.
- Performance, result unchanged: outline prepare_outline
  collects the missing-glyph names in the composite-check
  scan it already makes (the list used to be re-derived
  by a second scan of the declared glyphs) and tests for
  extra outline items with a C subset test before the
  generator scan/sort that only re-derives [] when there
  are none.  Equivalence with the pre-compiler155
  algorithm is pinned below (random declared/outline
  combinations, the TH072 composite case included);
  measured values are in the compiler155 system-D
  report, this suite pins behavior, not timings.

Counts here are this suite only; not added to acceptance 31.
Not a GA/freeze/completion/performance-guarantee declaration.
"""
from __future__ import annotations
import copy
import hashlib
import json
import random
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
DEJAVU = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
RESULTS = []

NEW_FLAGS = (
    "--latn", "--cyrl", "--grek", "--arab", "--hebr",
    "--hani", "--hira", "--hang", "--deva", "--beng",
    "--taml", "--telu", "--knda", "--mlym", "--gujr",
    "--guru", "--armn", "--geor", "--cher", "--ethi",
    "--laoo", "--khmr", "--mymr", "--sinh", "--orya",
    "--mong", "--tibt", "--yiii", "--bopo", "--zyyy",
    "--zinh",
    "--abvm", "--blwm", "--cswh", "--curs", "--dtls",
    "--flac", "--half", "--isol", "--medi", "--fina",
    "--med2", "--fin2", "--fin3", "--rclt", "--rlig",
    "--rtla", "--rtlm", "--ssty", "--stch", "--titl",
    "--trad", "--rvrn",
    "--text-indent", "--text-overflow", "--white-space",
    "--text-decoration", "--text-shadow", "--text-justify",
    "--text-orientation", "--unicode-bidi",
    "--initial-letter", "--hanging-punctuation",
    "--text-spacing-trim", "--overflow",
    "--basic-latin", "--latin-1", "--latin-extended",
    "--general-punctuation", "--currency-symbols",
    "--mathematical-operators", "--arrows", "--dingbats",
    "--emoticons", "--pictographs",
    "--SOFT", "--WONK", "--CASL", "--CRSV", "--MONO")


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, cwd=None):
    r = subprocess.run(CLI + args, capture_output=True,
                       text=True, cwd=cwd or ROOT)
    return r.returncode, r.stdout, r.stderr


def main():
    sys.path.insert(0, str(ROOT))
    import cli_config
    import outline_input
    import truesharp

    hello = str(ROOT / "examples" / "hello.tsharp")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        # --- CLI hints (subprocess, representative) --------
        cli_cases = [
            (["--latn"], "script tags are not selected",
             None),
            (["--cher"], "script tags are not selected",
             "did you mean --check?"),
            (["--orya"], "script tags are not selected",
             "did you mean --format?"),
            (["--mong"], "script tags are not selected",
             "did you mean --config?"),
            (["--abvm"], "feature tags are not enabled",
             None),
            (["--rlig"], "feature tags are not enabled",
             None),
            (["--text-indent"], "CSS text-layout properties",
             None),
            (["--overflow"], "does not lay out text",
             None),
            (["--basic-latin"], "no coverage selection",
             None),
            (["--arrows"], "no coverage selection", None),
            (["--SOFT"], "variation axes are not selected",
             None),
            (["--profile", "hinting-font"],
             "did you mean 'modify'?", None),
            (["--profile", "guess-font"],
             "did you mean 'auto'?", None),
            (["--profile", "render"],
             "there is no render profile", None),
            (["--profile", "subset"],
             "there is no subset profile", None),
            (["--format", "stream"],
             "stream is not a diagnostic format", None),
            (["--format", "debug"],
             "debug is not a format", None),
            (["--format", "fatal"],
             "fatal is not a format", None),
            (["--mode", "overwrite-instructions"],
             "did you mean 'replace'?", None),
            (["--mode", "keep-all"],
             "did you mean 'keep-append'?", None),
            (["--mode", "append-existing"],
             "did you mean 'keep-append'?", None),
            (["--mode", "prepend"],
             "prepend does not pick a mode", None),
            (["--stab-host-time", "prohibit"],
             "did you mean 'forbid'?", None),
            (["--stab-host-time", "forbid-coexistence"],
             "did you mean 'forbid'?", None),
            (["--stab-host-time", "shift-host-time"],
             "did you mean 'relocate'?", None),
            (["--stab-host-time", "yield"],
             "yield does not pick a stab host-time mode",
             None),
            (["--selector-band", "20zb"], "not zb", None),
            (["--selector-band", "20zib"], "not zib", None),
            (["--selector-band", "20tbit"], "not tbit",
             None),
            (["--selector-band", "20ppb"], "not ppb", None),
            (["--selector-band", "20nm"], "not nm", None),
            (["--selector-band", "20gal"], "not gal", None),
            (["--selector-band", "20celsius"],
             "not celsius", None),
            (["--selector-band", "20volt"], "not volt",
             None),
            (["--selector-band", "20hertz"], "not hertz",
             None),
            (["--selector-band", "20.5zb"],
             "whole number of funits, without a unit",
             None),
            (["--selector-band", "20.5ppb"],
             "whole number of funits, without a unit",
             None),
            (["--selector-band", "20.5nm"],
             "whole number of funits, without a unit",
             None),
        ]
        for args, want, unwanted in cli_cases:
            rc, _out, err = run(["--no-config"] + args
                                + [hello])
            ok = rc == 2 and want in err and \
                (unwanted is None or unwanted not in err)
            check(f"cli {' '.join(args)}", ok,
                  err.strip()[-160:])

        hints = truesharp._unknown_flag_hints()
        check("flag hints all present",
              all(f in hints for f in NEW_FLAGS)
              and len(NEW_FLAGS) == 80
              and len(hints) == 1845)
        enum_hints = truesharp._enum_value_hints()
        check("enum hints present",
              enum_hints.get(("--profile", "hinting-font"))
              == "modify"
              and all(enum_hints.get(("--profile", w))
                      == "auto"
                      for w in ("automatic-font",
                                "detect-font",
                                "guess-font"))
              and enum_hints.get(
                  ("--mode", "overwrite-instructions"))
              == "replace"
              and all(enum_hints.get(("--mode", w))
                      == "keep-append"
                      for w in ("keep-all",
                                "append-existing"))
              and all(enum_hints.get(
                          ("--stab-host-time", w))
                      == "forbid"
                      for w in ("prohibit", "disallow",
                                "prevent",
                                "forbid-coexistence"))
              and all(enum_hints.get(
                          ("--stab-host-time", w))
                      == "relocate"
                      for w in ("shift-host-time",
                                "move-host-time")))

        # Stock messages stay stock.
        for args, want in (
                (["--bogus"], "unrecognized arguments: --bogus"),
                (["--format", "yaml"],
                 "invalid choice: 'yaml' (choose from "
                 "'text', 'json')"),
                (["--mode", "preserve"],
                 "invalid choice: 'preserve' (choose from "
                 "'keep-append', 'replace')"),
                (["--stab-host-time", "ignore"],
                 "invalid choice: 'ignore' (choose from "
                 "'forbid', 'relocate')"),
                (["--stab-host-time", "tolerate"],
                 "invalid choice: 'tolerate' (choose from "
                 "'forbid', 'relocate')"),
                (["--selector-band", "inf"], "got 'inf'"),
                (["--selector-band", "twenty"],
                 "'none', got 'twenty'")):
            rc, _out, err = run(["--no-config"] + args
                                + [hello])
            tail = err.strip().splitlines()[-1]
            check(f"stock {' '.join(args)}",
                  rc == 2 and tail.endswith(want), tail)

        # --- config hints ----------------------------------
        def cfg_error(text):
            p = tmp / "probe.toml"
            p.write_text(text, encoding="utf-8")
            try:
                cli_config.load(p)
            except cli_config.ConfigError as e:
                return str(e)
            return ""

        for flag in NEW_FLAGS:
            key = flag[2:].lower().replace("-", "_")
            for where, text in (
                    ("top", f"{key} = true\n"),
                    ("modify", f"[modify]\n{key} = true\n")):
                msg = cfg_error(text)
                if "did you mean" in msg or \
                        "allowed:" in msg or \
                        f"no {key.replace('_', '-')} setting" \
                        not in msg:
                    check(f"config {where} {key}", False,
                          msg)
        check("config absent hints both levels",
              len(cli_config._absent_setting_hints()) == 1734)
        # The SOFT axis tag in its own case.
        check("config SOFT case",
              "no soft setting" in cfg_error("SOFT = true\n"))
        for text, want in (
                ('profile = "hinting-font"\n', "'modify'"),
                ('profile = "guess-font"\n',
                 "did you mean 'auto'?"),
                ('profile = "render"\n',
                 "there is no 'render' profile"),
                ('profile = "subset"\n',
                 "there is no 'subset' profile"),
                ('format = "stream"\n',
                 "not a diagnostic format"),
                ('format = "debug"\n', "not a format"),
                ('[modify]\nmode = "prepend"\n',
                 "'prepend' does not pick"),
                ('[modify.components]\ngasp = "prepend"\n',
                 "gasp supports only"),
                ('[modify]\n'
                 'mode = "overwrite-instructions"\n',
                 "did you mean 'replace'?"),
                ('[modify.components]\n'
                 'gasp = "overwrite-instructions"\n',
                 "gasp supports only"),
                ('[modify]\nmode = "append-existing"\n',
                 "did you mean 'keep-append'?"),
                ('[modify.components]\n'
                 'gasp = "append-existing"\n',
                 "gasp supports only"),
                ('[modify]\nmode = "keep-all"\n',
                 "did you mean 'keep-append'?"),
                ('[modify]\nstab_host_time = "prohibit"\n',
                 "did you mean 'forbid'?"),
                ('[modify]\n'
                 'stab_host_time = "shift-host-time"\n',
                 "'relocate'"),
                ('[modify]\nstab_host_time = "yield"\n',
                 "'yield' does not pick")):
            check(f"config enum {text.strip()!r}",
                  want in cfg_error(text), cfg_error(text))
        # The mis-suggestions the new branches replace.
        check("config cher not check",
              "did you mean 'check'" not in
              cfg_error("cher = true\n"))
        check("config orya not format",
              "did you mean 'format'" not in
              cfg_error("orya = true\n"))
        for value, want in (
                ("20zb", "not zb"),
                ("20zib", "not zib"),
                ("20tbit", "not tbit"),
                ("20ppb", "not ppb"),
                ("20nm", "not nm"),
                ("20gal", "not gal"),
                ("20celsius", "not celsius"),
                ("20volt", "not volt"),
                ("20hertz", "not hertz"),
                ("20.5zb", "whole number, without a unit"),
                ("20.5ppb",
                 "whole number, without a unit"),
                ("20.5nm", "whole number, without a unit")):
            msg = cfg_error(
                f'[modify]\nselector_band = "{value}"\n')
            check(f"config selector_band {value!r}",
                  want in msg, msg)
        check("config bogus plain",
              "unknown key 'bogus'; allowed:" in
              cfg_error("bogus = 1\n"))

        # --- outline hints ---------------------------------
        base = {"unitsPerEm": 2048, "glyphs": {"H": {
            "contours": [[{"x": 0, "y": 0, "onCurve": True},
                          {"x": 100, "y": 0, "onCurve": True},
                          {"x": 100, "y": 100,
                           "onCurve": True}]]}}}

        def outline_error(doc):
            p = tmp / "probe.json"
            p.write_text(json.dumps(doc), encoding="utf-8")
            try:
                outline_input.load_outline_json(p)
            except outline_input.OutlineError as e:
                return e.code, str(e)
            return None, ""

        fields = (
            "latn", "cyrl", "grek", "arab", "hebr", "hani",
            "hira", "hang", "deva", "beng", "taml", "telu",
            "knda", "mlym", "gujr", "guru", "armn", "geor",
            "cher", "ethi", "laoo", "khmr", "mymr", "sinh",
            "orya", "mong", "tibt", "yiii", "bopo", "zyyy",
            "zinh",
            "abvm", "blwm", "cswh", "curs", "dtls", "flac",
            "half", "isol", "medi", "fina", "med2", "fin2",
            "fin3", "rclt", "rlig", "rtla", "rtlm", "ssty",
            "stch", "titl", "trad", "rvrn",
            "textIndent", "textOverflow", "whiteSpace",
            "textDecoration", "textShadow", "textJustify",
            "textOrientation", "unicodeBidi",
            "initialLetter", "hangingPunctuation",
            "textSpacingTrim", "overflow",
            "basicLatin", "latin1", "latinExtended",
            "generalPunctuation", "currencySymbols",
            "mathematicalOperators", "arrows", "dingbats",
            "emoticons", "pictographs",
            "SOFT", "WONK", "CASL", "CRSV", "MONO",
            "soft", "wonk", "casl", "crsv", "mono")
        assert len(fields) == 85
        for field in fields:
            doc = copy.deepcopy(base)
            doc[field] = True
            code, msg = outline_error(doc)
            if code != "TH070" or \
                    "layout/CSS/variation/script" not in msg:
                check(f"outline top {field}", False, msg)
        check("outline top hints", True)
        for field in fields:
            doc = copy.deepcopy(base)
            doc["glyphs"]["H"][field] = True
            code, msg = outline_error(doc)
            if code != "TH070" or \
                    "layout/CSS/variation" not in msg:
                check(f"outline item {field}", False, msg)
        check("outline item hints", True)
        for field in fields:
            doc = copy.deepcopy(base)
            doc["glyphs"]["H"]["contours"][0][0][field] = True
            code, msg = outline_error(doc)
            if code != "TH070" or \
                    f"{field!r} is not part of" not in msg:
                check(f"outline vertex {field}", False, msg)
        check("outline vertex hints", True)
        for word in ("latn", "cher", "abvm", "rlig",
                     "soft", "wonk", "arrows", "dingbats",
                     "emoticons", "overflow", "textindent",
                     "whitespace"):
            doc = copy.deepcopy(base)
            vertex = doc["glyphs"]["H"]["contours"][0][0]
            del vertex["onCurve"]
            vertex["type"] = word
            code, msg = outline_error(doc)
            if code != "TH070" or \
                    "does not say whether" not in msg:
                check(f"outline kind {word}", False, msg)
            doc = copy.deepcopy(base)
            doc["glyphs"]["H"]["contours"][0][0] = [0, 0, word]
            code, msg = outline_error(doc)
            if code != "TH070" or \
                    "does not say whether" not in msg:
                check(f"outline array kind {word}", False,
                      msg)
            doc = copy.deepcopy(base)
            doc["glyphs"]["H"]["contours"][0][0][
                "onCurve"] = word
            code, msg = outline_error(doc)
            if code != "TH070" or \
                    "does not say whether" not in msg:
                check(f"outline onCurve kind {word}", False,
                      msg)
        check("outline kind-word hints", True)
        for value, want in (
                ("20zb", "not zb"),
                ("20zib", "not zib"),
                ("20tbit", "not tbit"),
                ("20ppb", "not ppb"),
                ("20nm", "not nm"),
                ("20gal", "not gal"),
                ("20celsius", "not celsius"),
                ("20volt", "not volt"),
                ("20hertz", "not hertz"),
                ("20.5zb", "whole funits, without a unit"),
                ("20.5ppb",
                 "whole funits, without a unit"),
                ("20.5nm", "whole funits, without a unit")):
            doc = copy.deepcopy(base)
            doc["glyphs"]["H"]["contours"][0][0]["x"] = value
            code, msg = outline_error(doc)
            if code != "TH070" or want not in msg:
                check(f"outline coord {value!r}", False, msg)
        check("outline string-coordinate hints", True)
        code, msg = outline_error({**base, "bogus": 1})
        check("outline bogus plain",
              code == "TH070" and "unexpected: 'bogus'" in msg)

        # --- prepare_outline equivalence -------------------
        # Reference: the pre-compiler155 algorithm (the
        # composite scan, the generator-scan ignored list,
        # the identity-copy skip, then a second declared
        # scan for the missing list), applied to the same
        # declared/contours the shipped prepare_outline
        # derives from the source and JSON file.
        def reference(declared, contours):
            declared_names = {n for n, _c in declared}
            for name, composite in declared:
                if composite and contours.get(name):
                    raise outline_input.OutlineError(
                        "TH072",
                        f"composite glyph {name!r} given a "
                        "non-empty outline item (spec "
                        "1.1.2(4)); remove the item (or make "
                        'it "contours": []), or drop the '
                        "compose from the declaration")
            ignored = sorted(n for n in contours
                             if n not in declared_names)
            if ignored:
                contours = {n: c for n, c in
                            contours.items()
                            if n in declared_names}
            missing = sorted(
                {n for n, composite in declared
                 if not composite and n not in contours})
            return contours, ignored, missing

        def outcome(fn):
            try:
                return ("ok", fn())
            except outline_input.OutlineError as e:
                return ("raise", e.code, str(e))

        rng = random.Random(155)
        pool = [f"g{i}" for i in range(10)]
        mismatches = 0
        cases = 0
        for _ in range(300):
            declared_names = rng.sample(
                pool, rng.randrange(0, len(pool) + 1))
            src = "".join(f'glyph("{n}") {{}}\n'
                          for n in declared_names)
            glyphs = {}
            for n in pool + ["extra1", "extra2", ".notdef"]:
                if rng.random() < 0.5:
                    glyphs[n] = {"contours": (
                        [[{"x": 0, "y": 0,
                           "onCurve": True}]]
                        if rng.random() < 0.5 else [])}
            p = tmp / "equiv.json"
            p.write_text(json.dumps(
                {"unitsPerEm": 2048, "glyphs": glyphs}),
                encoding="utf-8")
            declared = outline_input.declared_glyphs(src)
            contours = outline_input.load_outline_json(p)

            def shipped():
                out, info = outline_input.prepare_outline(
                    src, json_path=p)
                return (out, info.get("ignored_glyphs", []),
                        info.get("missing_glyphs", []))

            def ref():
                return reference(declared, dict(contours))

            cases += 1
            if outcome(shipped) != outcome(ref):
                mismatches += 1
        # The composite (TH072) case, with and without an
        # outline item for the composite glyph, and with
        # a missing simple glyph beside it.
        src = (ROOT / "examples" / "compose-acute.tsharp") \
            .read_text(encoding="utf-8")
        for glyphs in (
                {"A": {"contours": []},
                 "acute": {"contours": []},
                 "space": {"contours": []}},
                {"A": {"contours": []},
                 "space": {"contours": []},
                 "extra": {"contours": []}},
                {"A": {"contours": []},
                 "acute": {"contours": []},
                 "space": {"contours": []},
                 "Aacute": {"contours": [
                     [{"x": 0, "y": 0,
                       "onCurve": True}]]}},
                {"Aacute": {"contours": []}}):
            p = tmp / "equiv.json"
            p.write_text(json.dumps(
                {"unitsPerEm": 2048, "glyphs": glyphs}),
                encoding="utf-8")
            declared = outline_input.declared_glyphs(src)
            contours = outline_input.load_outline_json(p)

            def shipped():
                out, info = outline_input.prepare_outline(
                    src, json_path=p)
                return (out, info.get("ignored_glyphs", []),
                        info.get("missing_glyphs", []))

            def ref():
                return reference(declared, dict(contours))

            cases += 1
            if outcome(shipped) != outcome(ref):
                mismatches += 1
        check(f"prepare-outline equivalence {cases} cases",
              mismatches == 0 and cases == 304,
              f"mismatches={mismatches}")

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

    passed = sum(1 for _, ok in RESULTS if ok)
    print(f"test_compiler155_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
