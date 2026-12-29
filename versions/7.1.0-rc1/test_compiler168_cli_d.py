#!/usr/bin/env python3
"""compiler168 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- CLI argument slips beyond compiler167 name the fix or the
  concrete absence: further country-code words
  --us --gb --ca --nz --mx --br --ar --cl --pe --bo --py --uy --gt --cu --do --pa --cr --sv --ni --hn --jm --ht --tt --bs --bz --gy --sr --at --be --bg --cy --cz --dk --ee --fi --gr --hu --lv --lt --lu --mt --nl --pl --ro --sk --si --ag --dm --gd --is --kn --mk --ad --mc --lc --sm --va --vc --gi --je --gg --im --ax --sj --gl --bb --vi --gu --mp --as --um --fk --vg --ky --tc --bm --ai --aw --cw --sx
  (each measured bare before; --au/--co/--ve are argparse
  abbreviations of real options (as are --se/--no/
  --ch/--al/--li/--fo/--pr) and --ec/--ie/--me already
  drew a suggestion, so none of those is added).
  Enum slips: --profile inaugural-font/opening-font/
  launching-font -> standalone, remodel-existing/
  refresh-existing/renew-existing -> modify,
  conjectured-mode/hypothesized-mode/surmised-mode ->
  auto, gaze-font/stare-font/peer-font/squint-font name
  the distinction; --format diary-report/logbook-report/
  journal-report -> text, bracketed-json/enclosed-json/
  delimited-json -> json, package-json/carton-json/
  trunk-json name the absence of that framing; --mode
  append-and-hold/hold-then-append/shield-and-append ->
  keep-append, banish-instructions/expel-instructions/
  override-instructions -> replace, couple-instructions/
  fasten-instructions/rivet-instructions/
  bolt-instructions name both modes; --stab-host-time
  hinder-host-time/impede-host-time/obstruct-host-time
  -> forbid, budge-host-time/drag-host-time/
  lift-host-time -> relocate, inspect-host-time/
  review-host-time/archive-host-time name the absence
  of a log-only mode.
  --selector-band further currency units
  (20dollar/20euro/20yen/20yuan/20won/20cent/20penny/20pence/20hryvnia/20rial/20riyal/20agora/20haler/20filler/20bani/20stotinka/20lipa/20para/20deni/20qindar/20tetri/20tyiyn/20somoni/20afghani/20ngultrum/20paisa/20poisha/20satang/20centavo/20centimo/20centime/20rappen/20ore/20eyrir/20aurar/20tugrik)
  and a decimal with such a unit
  (20.5dollar/20.5cent/20.5tugrik) name their fix.
  Unrelated slips keep the stock message (--bogus,
  --format yaml, --mode preserve, --stab-host-time
  ignore/tolerate, --selector-band inf/twenty).
- Config TOML slips at the same level: the absent
  settings above at both levels (shared
  _absent_setting_hint), the enum slips above (gasp
  included for append-and-hold, banish-instructions,
  and couple-instructions), and quoted
  selector_band units/spellings as on the CLI.
- Outline JSON slips: the country-code fields at top
  level, item level, and beside x/y/onCurve at vertex
  level; kind words us gb ca nz mx br ar cl pe bo py uy
  (type field, array vertex, and the onCurve string
  value); and string coordinates with the
  units/spellings above.  Codes stay TH070.
- Performance, result unchanged: outline_input
  _field_detail hoists its loop invariants (the sorted
  required list re-sorted per unexpected key, the alias
  table rebuilt per key, and the required-set identities
  the suppression rules test per key) and skips them
  when nothing is unexpected; every suggestion and
  suppression is the same comparison as before.
  Equivalence with the pre-compiler168 algorithm is
  pinned below (random got/required sets over alias,
  suppression, case/separator-variant, and ordinary
  field names, plus boundary cases); measured values
  are in the compiler168 system-D report, this suite
  pins behavior, not timings.

Counts here are this suite only; not added to acceptance 31.
Not a GA/freeze/completion/performance-guarantee declaration.
"""
from __future__ import annotations
import copy
import difflib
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

NEW_FLAGS = tuple(
    """--us --gb --ca --nz --mx --br --ar --cl --pe --bo --py --uy --gt --cu --do --pa --cr --sv --ni --hn --jm --ht --tt --bs --bz --gy --sr --at --be --bg --cy --cz --dk --ee --fi --gr --hu --lv --lt --lu --mt --nl --pl --ro --sk --si --ag --dm --gd --is --kn --mk --ad --mc --lc --sm --va --vc --gi --je --gg --im --ax --sj --gl --bb --vi --gu --mp --as --um --fk --vg --ky --tc --bm --ai --aw --cw --sx""".split())
UNITS = tuple(
    """dollar euro yen yuan won cent penny pence hryvnia rial riyal agora haler filler bani stotinka lipa para deni qindar tetri tyiyn somoni afghani ngultrum paisa poisha satang centavo centimo centime rappen ore eyrir aurar tugrik""".split())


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
            (["--us"], 'no country/region selection'),
            (["--gb"], 'no country/region selection'),
            (["--ca"], 'no country/region selection'),
            (["--mx"], 'no country/region selection'),
            (["--at"], 'no country/region selection'),
            (["--gd"], 'no country/region selection'),
            (["--sx"], 'no country/region selection'),
            (['--profile', 'inaugural-font'], "did you mean 'standalone'?"),
            (['--profile', 'remodel-existing'], "did you mean 'modify'?"),
            (['--profile', 'conjectured-mode'], "did you mean 'auto'?"),
            (['--profile', 'gaze-font'], 'there is no gaze-font profile'),
            (['--profile', 'squint-font'], 'there is no squint-font profile'),
            (['--format', 'diary-report'], "did you mean 'text'?"),
            (['--format', 'bracketed-json'], "did you mean 'json'?"),
            (['--format', 'delimited-json'], "did you mean 'json'?"),
            (['--format', 'package-json'], 'there is no package-json format'),
            (['--format', 'trunk-json'], 'there is no trunk-json format'),
            (['--mode', 'append-and-hold'], "did you mean 'keep-append'?"),
            (['--mode', 'banish-instructions'], "did you mean 'replace'?"),
            (['--mode', 'couple-instructions'], 'couple-instructions does not pick'),
            (['--mode', 'bolt-instructions'], 'bolt-instructions does not pick'),
            (['--stab-host-time', 'hinder-host-time'], "did you mean 'forbid'?"),
            (['--stab-host-time', 'budge-host-time'], "did you mean 'relocate'?"),
            (['--stab-host-time', 'inspect-host-time'], 'there is no log-only mode'),
        ]
        cli_cases += [(["--selector-band", f"20{u}"], f"not {u}")
                      for u in UNITS]
        cli_cases += [(["--selector-band", f"20.5{u}"],
                       "whole number of funits, without a unit")
                      for u in ("dollar", "cent", "tugrik")]
        for args, want in cli_cases:
            rc, _out, err = run(["--no-config"] + args
                                + [hello])
            check(f"cli {' '.join(args)}",
                  rc == 2 and want in err,
                  err.strip()[-160:])

        hints = truesharp._unknown_flag_hints()
        check("flag hints all present",
              all(f in hints for f in NEW_FLAGS)
              and len(NEW_FLAGS) == 80
              and len(hints) == 2325)
        enum_hints = truesharp._enum_value_hints()
        check("enum hints present",
              all(enum_hints.get(("--profile", w))
                      == "standalone"
                      for w in ("inaugural-font", "opening-font", "launching-font"))
              and all(enum_hints.get(("--profile", w))
                      == "modify"
                      for w in ("remodel-existing", "refresh-existing", "renew-existing"))
              and all(enum_hints.get(("--profile", w))
                      == "auto"
                      for w in ("conjectured-mode", "hypothesized-mode", "surmised-mode"))
              and all(enum_hints.get(("--format", w))
                      == "text"
                      for w in ("diary-report", "logbook-report", "journal-report"))
              and all(enum_hints.get(("--format", w))
                      == "json"
                      for w in ("bracketed-json", "enclosed-json", "delimited-json"))
              and all(enum_hints.get(("--mode", w))
                      == "keep-append"
                      for w in ("append-and-hold", "hold-then-append", "shield-and-append"))
              and all(enum_hints.get(("--mode", w))
                      == "replace"
                      for w in ("banish-instructions", "expel-instructions", "override-instructions"))
              and all(enum_hints.get(("--stab-host-time", w))
                      == "forbid"
                      for w in ("hinder-host-time", "impede-host-time", "obstruct-host-time"))
              and all(enum_hints.get(("--stab-host-time", w))
                      == "relocate"
                      for w in ("budge-host-time", "drag-host-time", "lift-host-time"))
              and len(enum_hints) == 598)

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
            key = flag[2:]
            for where, text in (
                    ("top", f"{key} = true\n"),
                    ("modify", f"[modify]\n{key} = true\n")):
                msg = cfg_error(text)
                if "did you mean" in msg or \
                        "allowed:" in msg or \
                        f"no {key} setting" not in msg:
                    check(f"config {where} {key}", False,
                          msg)
        check("config absent hints both levels",
              len(cli_config._absent_setting_hints()) == 2214)
        for text, want in (
                ('profile = "inaugural-font"\n',
                 "'standalone'"),
                ('profile = "remodel-existing"\n',
                 "'modify'"),
                ('profile = "conjectured-mode"\n',
                 "did you mean 'auto'?"),
                ('profile = "gaze-font"\n',
                 "there is no 'gaze-font' profile"),
                ('format = "diary-report"\n',
                 "did you mean 'text'?"),
                ('format = "bracketed-json"\n',
                 "did you mean 'json'?"),
                ('format = "package-json"\n',
                 "no package-json format"),
                ('format = "trunk-json"\n',
                 "no trunk-json format"),
                ('[modify]\nmode = "append-and-hold"\n',
                 "did you mean 'keep-append'?"),
                ('[modify.components]\ngasp = "append-and-hold"\n',
                 "gasp supports only"),
                ('[modify]\nmode = "banish-instructions"\n',
                 "did you mean 'replace'?"),
                ('[modify.components]\ngasp = "banish-instructions"\n',
                 "gasp supports only"),
                ('[modify]\nmode = "couple-instructions"\n',
                 "'couple-instructions' does not pick"),
                ('[modify.components]\ngasp = "couple-instructions"\n',
                 "gasp supports only"),
                ('[modify]\nstab_host_time = "hinder-host-time"\n',
                 "did you mean 'forbid'?"),
                ('[modify]\nstab_host_time = "budge-host-time"\n',
                 "'relocate'"),
                ('[modify]\nstab_host_time = "inspect-host-time"\n',
                 "no log-only mode"),):
            check(f"config enum {text.strip()!r}",
                  want in cfg_error(text), cfg_error(text))
        for value, want in (
                [(f"20{u}", f"not {u}") for u in UNITS]
                + [(f"20.5{u}", "whole number, without a unit")
                   for u in ("dollar", "cent", "tugrik")]):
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

        fields = tuple(f[2:] for f in NEW_FLAGS)
        assert len(fields) == 80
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
        for word in ('us', 'gb', 'ca', 'nz', 'mx', 'br', 'ar', 'cl', 'pe', 'bo', 'py', 'uy'):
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
                [(f"20{u}", f"not {u}") for u in UNITS]
                + [(f"20.5{u}", "whole funits, without a unit")
                   for u in ("dollar", "cent", "tugrik")]):
            doc = copy.deepcopy(base)
            doc["glyphs"]["H"]["contours"][0][0]["x"] = value
            code, msg = outline_error(doc)
            if code != "TH070" or want not in msg:
                check(f"outline coord {value!r}", False, msg)
        check("outline string-coordinate hints", True)
        code, msg = outline_error({**base, "bogus": 1})
        check("outline bogus plain",
              code == "TH070" and "unexpected: 'bogus'" in msg)

        # --- _field_detail equivalence ---------------------
        # Reference: the pre-compiler168 algorithm (the
        # required norms built unconditionally, the alias
        # table rebuilt and sorted(required) re-sorted per
        # unexpected key, and each suppression rule testing
        # its required-set identity per key).
        def reference(got, required):
            parts = []
            missing = sorted(required - got)
            if missing:
                parts.append(f"missing: {', '.join(missing)}")
            required_norms = [(name, name.lower().replace("_", "")
                               .replace("-", ""))
                              for name in required]
            for key in sorted(got - required):
                norm = key.lower().replace("_", "").replace("-", "")
                exact = [name for name, name_norm in required_norms
                         if name_norm == norm]
                alias = {"upem": "unitsPerEm", "points": "contours",
                         "outline": "contours", "outlines": "contours",
                         "paths": "contours",
                         "on": "onCurve"}.get(
                             key.lower().replace("_", ""))
                if alias in required:
                    exact = [alias]
                close = exact[:1] if len(exact) == 1 else \
                    difflib.get_close_matches(key, sorted(required), n=1)
                if norm == "offcurve" and "onCurve" in required:
                    close = []
                if key in ("dx", "dy", "cx", "cy") and \
                        required == {"x", "y", "onCurve"}:
                    close = []
                if key in ("px", "py", "x1", "y1", "x2", "y2") and \
                        required == {"x", "y", "onCurve"}:
                    close = []
                if key == "curve" and \
                        required == {"x", "y", "onCurve"}:
                    close = []
                if key == "glyphOrder" and \
                        required == {"unitsPerEm", "glyphs"}:
                    close = []
                if key == "glyphNames" and \
                        required == {"unitsPerEm", "glyphs"}:
                    close = []
                close = [name for name in close if name not in got]
                hint = f" (did you mean {close[0]!r}?)" if close else ""
                parts.append(f"unexpected: {key!r}{hint}")
            return "; " + "; ".join(parts) if parts else ""

        rng = random.Random(168)
        pool = ["x", "y", "onCurve", "X", "Y", "ONCURVE",
                "on_curve", "on-curve", "offCurve", "off_curve",
                "dx", "dy", "cx", "cy", "px", "py", "x1", "y1",
                "x2", "y2", "curve", "unitsPerEm", "glyphs",
                "units_per_em", "upem", "points", "paths",
                "outline", "outlines", "on", "contours",
                "contour", "colour", "color", "glyphOrder",
                "glyphNames", "units", "bogus", "field1", "a", ""]
        reqs = [{"x", "y", "onCurve"}, {"unitsPerEm", "glyphs"},
                {"contours"}, {"x", "y"}, {"onCurve", "contours"},
                set(), {"a", "b"}]
        mismatches = 0
        cases = 0
        for _ in range(600):
            got = set(rng.sample(pool, rng.randrange(0, 12)))
            req = rng.choice(reqs)
            cases += 1
            if outline_input._field_detail(set(got), set(req)) != \
                    reference(set(got), set(req)):
                mismatches += 1
        boundary = [
            (set(), set()),
            ({"x", "y", "onCurve"}, {"x", "y", "onCurve"}),
            ({"x", "y", "onCurve", "dx"}, {"x", "y", "onCurve"}),
            ({"unitsPerEm", "glyphs", "glyphOrder"},
             {"unitsPerEm", "glyphs"}),
        ]
        for got, req in boundary:
            cases += 1
            if outline_input._field_detail(got, req) != \
                    reference(got, req):
                mismatches += 1
        check(f"field-detail equivalence {cases} cases",
              mismatches == 0 and cases == 604,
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
    print(f"test_compiler168_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
