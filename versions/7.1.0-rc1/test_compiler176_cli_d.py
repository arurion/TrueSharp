#!/usr/bin/env python3
"""compiler176 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- CLI argument slips beyond compiler175 name the fix or the
  concrete absence: further cryptocurrency tickers
  --yneth --ynlsde --pufeth --ebtc --solvbtc --gearbox --gear --ageur --lista --venus --xvs --alpaca --bifi --aura --fpis --temple --ohm --klima --torn --railgun --rail --aztec --penumbra --namada --nam --aleo --zen --rvn --dgb --vtc --grs --nmc --ppc --xpm --ftc --rdd --sys --strax --ark --xrd --kda --erg --core --fuse --glmr --movr --astr --aca --kar --bnc --khala --ogn --clv --para --ztg --intr --kint --air --lfnt --phoenix --openbook --srm --step --cope --fida --shdw --honey --natix --wxm --slc --gst --media --prtcl --morpho --moonwell --well --seamless --seam --extra --alb
  (each measured bare before; --rose/--met/--mobile/--ooe/
  --forest/--orca/--mnde/--mew/--goat/--fil/--eos/--lpt
  already drew a suggestion, and --angle already drew the
  pen/geometry vertex hint, so none of those is added).
  Enum slips: --profile rooting-font/leafing-font/
  flowering-font -> standalone, recarve-existing/
  reengrave-existing/rechisel-existing -> modify,
  prophesied-mode/augured-mode/expected-mode -> auto,
  embrace-font/caress-font/stroke-font/pet-font name the
  distinction; --format herald-report/tribune-report/
  courier-report -> text, casked-json/kegged-json/
  barrelled-json -> json, tacklebox-json/shoebox-json/
  hatbox-json name the absence of that framing; --mode
  append-and-nail/append-and-clip/append-and-hook ->
  keep-append, mop-instructions/vacuum-instructions/
  launder-instructions -> replace, embroider-instructions/
  quilt-instructions/macrame-instructions/applique-
  instructions name both modes; --stab-host-time repel-
  host-time/repudiate-host-time/ostracize-host-time ->
  forbid, sleigh-host-time/pram-host-time/buggy-host-time
  -> relocate, safe-host-time/locker-host-time/drawer-
  host-time name the absence of a log-only mode.
  --selector-band further currency units
  (20bezant/20nomisma/20tetarteron/20trachy/20miliarense/20nummus/20semis/20triens/20sextans/20uncia/20antoninianus/20argenteus/20croeseid/20denier/20gros/20blanc/20liard/20maille/20obole/20ryal/20merk/20bodle/20plack/20bawbee/20turner/20fiorino/20ducato/20soldo/20denaro/20quattrino/20baiocco/20paolo/20giulio/20testone/20real/20doblon)
  and a decimal with such a unit
  (20.5bezant/20.5denier/20.5doblon) name their fix.
  Unrelated slips keep the stock message (--bogus,
  --rose/--orca suggestions, --format yaml, --mode
  preserve, --stab-host-time ignore/tolerate,
  --selector-band inf/twenty), and slips that already
  drew a suggestion or hint keep it (--profile
  germinating-font, --format satchel-json, --mode
  knit-instructions).
- Config TOML slips at the same level: the absent
  settings above at both levels (shared
  _absent_setting_hint), the enum slips above (gasp
  included for append-and-nail, mop-instructions,
  and embroider-instructions), and quoted
  selector_band units/spellings as on the CLI.
- Outline JSON slips: the ticker fields at top
  level, item level, and beside x/y/onCurve at vertex
  level; kind words yneth ynlsde pufeth ebtc solvbtc
  gearbox gear ageur lista venus xvs alpaca (type
  field, array vertex, and the onCurve string
  value); and string coordinates with the
  units/spellings above.  Codes stay TH070.
- Performance, result unchanged: truesharp
  _glyph_name_suggestions is memoized for bounded
  name lists (at most 256 short string names per
  side, 16384 characters in total) through a
  bounded cache holding immutable triples, with
  fresh dicts rebuilt per call so caller mutation
  cannot poison later calls; it is a pure function
  of the two lists, the same ignored/missing pair
  repeats across the JSON summary, the text note,
  and repeated loads, and the pair scan with its
  difflib ratios is the expensive part.  Any other
  input shape keeps the plain computation.
  Equivalence with the pre-compiler176 algorithm
  was measured against a saved copy of the old
  function's results (392 cases, plus 160
  new-name cases against the uncached computation;
  mismatches 0) and is pinned below by expected
  pairings and by cached-vs-uncached agreement
  over generated name lists; measured values are
  in the compiler176 system-D report, this suite
  pins behavior, not timings.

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

NEW_FLAGS = tuple(
    """--yneth --ynlsde --pufeth --ebtc --solvbtc --gearbox --gear --ageur --lista --venus --xvs --alpaca --bifi --aura --fpis --temple --ohm --klima --torn --railgun --rail --aztec --penumbra --namada --nam --aleo --zen --rvn --dgb --vtc --grs --nmc --ppc --xpm --ftc --rdd --sys --strax --ark --xrd --kda --erg --core --fuse --glmr --movr --astr --aca --kar --bnc --khala --ogn --clv --para --ztg --intr --kint --air --lfnt --phoenix --openbook --srm --step --cope --fida --shdw --honey --natix --wxm --slc --gst --media --prtcl --morpho --moonwell --well --seamless --seam --extra --alb""".split())
UNITS = tuple(
    """bezant nomisma tetarteron trachy miliarense nummus semis triens sextans uncia antoninianus argenteus croeseid denier gros blanc liard maille obole ryal merk bodle plack bawbee turner fiorino ducato soldo denaro quattrino baiocco paolo giulio testone real doblon""".split())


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
            (["--yneth"], 'no currency selection'),
            (["--alb"], 'no currency selection'),
            (["--gearbox"], 'no currency selection'),
            (["--morpho"], 'no currency selection'),
            (['--profile', 'rooting-font'], "did you mean 'standalone'?"),
            (['--profile', 'recarve-existing'], "did you mean 'modify'?"),
            (['--profile', 'prophesied-mode'], "did you mean 'auto'?"),
            (['--profile', 'embrace-font'], 'there is no embrace-font profile'),
            (['--profile', 'pet-font'], 'there is no pet-font profile'),
            (['--format', 'herald-report'], "did you mean 'text'?"),
            (['--format', 'casked-json'], "did you mean 'json'?"),
            (['--format', 'barrelled-json'], "did you mean 'json'?"),
            (['--format', 'tacklebox-json'], 'there is no tacklebox-json format'),
            (['--format', 'hatbox-json'], 'there is no hatbox-json format'),
            (['--mode', 'append-and-nail'], "did you mean 'keep-append'?"),
            (['--mode', 'mop-instructions'], "did you mean 'replace'?"),
            (['--mode', 'embroider-instructions'], 'embroider-instructions does not pick'),
            (['--mode', 'applique-instructions'], 'applique-instructions does not pick'),
            (['--stab-host-time', 'repel-host-time'], "did you mean 'forbid'?"),
            (['--stab-host-time', 'sleigh-host-time'], "did you mean 'relocate'?"),
            (['--stab-host-time', 'safe-host-time'], 'there is no log-only mode'),
        ]
        cli_cases += [(["--selector-band", f"20{u}"], f"not {u}")
                      for u in UNITS]
        cli_cases += [(["--selector-band", f"20.5{u}"],
                       "whole number of funits, without a unit")
                      for u in ("bezant", "denier", "doblon")]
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
              and len(hints) == 2645)
        enum_hints = truesharp._enum_value_hints()
        check("enum hints present",
              all(enum_hints.get(("--profile", w))
                      == "standalone"
                      for w in ("rooting-font", "leafing-font", "flowering-font"))
              and all(enum_hints.get(("--profile", w))
                      == "modify"
                      for w in ("recarve-existing", "reengrave-existing", "rechisel-existing"))
              and all(enum_hints.get(("--profile", w))
                      == "auto"
                      for w in ("prophesied-mode", "augured-mode", "expected-mode"))
              and all(enum_hints.get(("--format", w))
                      == "text"
                      for w in ("herald-report", "tribune-report", "courier-report"))
              and all(enum_hints.get(("--format", w))
                      == "json"
                      for w in ("casked-json", "kegged-json", "barrelled-json"))
              and all(enum_hints.get(("--mode", w))
                      == "keep-append"
                      for w in ("append-and-nail", "append-and-clip", "append-and-hook"))
              and all(enum_hints.get(("--mode", w))
                      == "replace"
                      for w in ("mop-instructions", "vacuum-instructions", "launder-instructions"))
              and all(enum_hints.get(("--stab-host-time", w))
                      == "forbid"
                      for w in ("repel-host-time", "repudiate-host-time", "ostracize-host-time"))
              and all(enum_hints.get(("--stab-host-time", w))
                      == "relocate"
                      for w in ("sleigh-host-time", "pram-host-time", "buggy-host-time"))
              and len(enum_hints) == 706)

        # Stock messages stay stock.
        for args, want in (
                (["--bogus"], "unrecognized arguments: --bogus"),
                (["--rose"],
                 "unrecognized arguments: --rose "
                 "(did you mean --verbose?)"),
                (["--orca"],
                 "unrecognized arguments: --orca "
                 "(did you mean --format?)"),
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
              len(cli_config._absent_setting_hints()) == 2534)
        for text, want in (
                ('profile = "rooting-font"\n',
                 "'standalone'"),
                ('profile = "recarve-existing"\n',
                 "'modify'"),
                ('profile = "prophesied-mode"\n',
                 "did you mean 'auto'?"),
                ('profile = "embrace-font"\n',
                 "there is no 'embrace-font' profile"),
                ('format = "herald-report"\n',
                 "did you mean 'text'?"),
                ('format = "casked-json"\n',
                 "did you mean 'json'?"),
                ('format = "tacklebox-json"\n',
                 "no tacklebox-json format"),
                ('format = "hatbox-json"\n',
                 "no hatbox-json format"),
                ('[modify]\nmode = "append-and-nail"\n',
                 "did you mean 'keep-append'?"),
                ('[modify.components]\ngasp = "append-and-nail"\n',
                 "gasp supports only"),
                ('[modify]\nmode = "mop-instructions"\n',
                 "did you mean 'replace'?"),
                ('[modify.components]\ngasp = "mop-instructions"\n',
                 "gasp supports only"),
                ('[modify]\nmode = "embroider-instructions"\n',
                 "'embroider-instructions' does not pick"),
                ('[modify.components]\ngasp = "embroider-instructions"\n',
                 "gasp supports only"),
                ('[modify]\nstab_host_time = "repel-host-time"\n',
                 "did you mean 'forbid'?"),
                ('[modify]\nstab_host_time = "sleigh-host-time"\n',
                 "'relocate'"),
                ('[modify]\nstab_host_time = "safe-host-time"\n',
                 "no log-only mode"),):
            check(f"config enum {text.strip()!r}",
                  want in cfg_error(text), cfg_error(text))
        for value, want in (
                [(f"20{u}", f"not {u}") for u in UNITS]
                + [(f"20.5{u}", "whole number, without a unit")
                   for u in ("bezant", "denier", "doblon")]):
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
            want = "layout/CSS/variation"
            if code != "TH070" or want not in msg:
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
        for word in ('yneth', 'ynlsde', 'pufeth', 'ebtc', 'solvbtc', 'gearbox', 'gear', 'ageur', 'lista', 'venus', 'xvs', 'alpaca'):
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
                   for u in ("bezant", "denier", "doblon")]):
            doc = copy.deepcopy(base)
            doc["glyphs"]["H"]["contours"][0][0]["x"] = value
            code, msg = outline_error(doc)
            if code != "TH070" or want not in msg:
                check(f"outline coord {value!r}", False, msg)
        check("outline string-coordinate hints", True)
        code, msg = outline_error({**base, "bogus": 1})
        check("outline bogus plain",
              code == "TH070" and "unexpected: 'bogus'" in msg)

        # --- _glyph_name_suggestions equivalence -----------
        # Expected outcomes are the pre-compiler176
        # algorithm's (measured against a saved copy of
        # the old function's results; see the report).
        def outcome(fn, ignored, missing):
            try:
                return (True, fn(list(ignored), list(missing)))
            except Exception as e:
                return (type(e).__name__, str(e))

        expected = [
            (([], []), (True, [])),
            ((["spcae"], ["space"]),
             (True, [{"ignored_glyph": "spcae",
                      "missing_glyph": "space",
                      "match": "similar-spelling"}])),
            ((["Space", "A-alt"], ["space", "Aalt"]),
             (True, [{"ignored_glyph": "Space",
                      "missing_glyph": "space",
                      "match": "case-or-separator-only"},
                     {"ignored_glyph": "A-alt",
                      "missing_glyph": "Aalt",
                      "match": "case-or-separator-only"}])),
            ((["spac", "pace"], ["space"]), (True, [])),
            ((["uni0041"], ["uni0042"]), (True, [])),
            ((["glyph1"], ["glyph2"]), (True, [])),
            ((["ynethx"], ["ynethy"]),
             (True, [{"ignored_glyph": "ynethx",
                      "missing_glyph": "ynethy",
                      "match": "similar-spelling"}])),
            ((["x" * 200], ["x" * 199 + "y"]),
             (True, [{"ignored_glyph": "x" * 200,
                      "missing_glyph": "x" * 199 + "y",
                      "match": "similar-spelling"}])),
        ]
        for (ignored, missing), want in expected:
            # Twice: the second call is the cached one
            # where the list shape is cacheable.
            if outcome(truesharp._glyph_name_suggestions,
                       ignored, missing) != want or \
                    outcome(truesharp._glyph_name_suggestions,
                            ignored, missing) != want:
                check(f"glyph-suggestions {ignored} {missing}",
                      False,
                      outcome(
                          truesharp._glyph_name_suggestions,
                          ignored, missing))
        check("glyph-suggestions expected pairings", True)
        # Caller mutation cannot poison the cache.
        first = truesharp._glyph_name_suggestions(
            ["spcae"], ["space"])
        first[0]["ignored_glyph"] = "MUTATED"
        first.append({"ignored_glyph": "extra"})
        check("glyph-suggestions mutation isolation",
              truesharp._glyph_name_suggestions(
                  ["spcae"], ["space"])
              == [{"ignored_glyph": "spcae",
                   "missing_glyph": "space",
                   "match": "similar-spelling"}])
        rng = random.Random(176)
        pool = ["space", "spcae", "Space", "A-alt", "Aalt",
                "uni0041", "uni0042", "glyph1", "glyph2",
                "alpha", "alpah", "beta", "betta", "gamma",
                "gama", "delta", "dleta", "epsilon", "zeta",
                "theta", "theat", "lambda", "lamda", "sigma",
                "sigmma", "omega", "omgea", "kappa", "kapa",
                "A", "B", "a", "b", "AB", "ab", "a-b", "a_b",
                "a.b", "a b", "", "x", "yy", "zzz", "f_i",
                "fi", "f_f_i", "ffi", "longglyphname",
                "longglyphnane", "uni0041.alt", "uni0041alt",
                "glyph0001x", "glyph0001y", "glyph0002x",
                "glyph0002y", "caf\xe9", "cafe", "na\xefve",
                "naive"]
        cases = [([rng.choice(pool)
                   for _ in range(rng.randrange(0, 9))],
                  [rng.choice(pool)
                   for _ in range(rng.randrange(0, 9))])
                 for _ in range(380)]
        cases += [
            ([], []),
            (["spcae"], ["space"]),
            (["Space", "A-alt"], ["space", "Aalt"]),
            (["spac", "pace"], ["space"]),
            (["uni0041"], ["uni0042"]),
            (["glyph1"], ["glyph2"]),
            (["a", "a", "spcae"], ["space", "space"]),
            ([f"g{i:03d}x" for i in range(40)],
             [f"g{i:03d}y" for i in range(40)]),
            ([f"Name{i}" for i in range(120)],
             [f"name{i}" for i in range(120)]),
            ([f"n{i}" for i in range(300)],
             [f"n{i}" for i in range(300)]),
            (["x" * 200], ["x" * 199 + "y"]),
            (["spcae"] * 3, ["space"] * 2),
        ]
        mismatches = 0
        for ignored, missing in cases:
            if outcome(truesharp._glyph_name_suggestions,
                       ignored, missing) \
                    != outcome(
                        truesharp
                        ._glyph_name_suggestions_uncached,
                        ignored, missing) \
                    or outcome(
                        truesharp._glyph_name_suggestions,
                        ignored, missing) \
                    != outcome(
                        truesharp
                        ._glyph_name_suggestions_uncached,
                        ignored, missing):
                mismatches += 1
        check(f"glyph-suggestions equivalence {len(cases)} cases",
              mismatches == 0 and len(cases) == 392,
              f"mismatches={mismatches}")
        mismatches = 0
        for field in fields:
            for ignored, missing in (
                    ([field + "x"], [field + "y"]),
                    ([field], [field])):
                if outcome(truesharp._glyph_name_suggestions,
                           ignored, missing) \
                        != outcome(
                            truesharp
                            ._glyph_name_suggestions_uncached,
                            ignored, missing):
                    mismatches += 1
        check("glyph-suggestions new-name 160 cases",
              mismatches == 0, f"mismatches={mismatches}")
        check("glyph-suggestions cache bounded",
              truesharp._glyph_name_suggestions_cached
              .cache_info().maxsize == 512)
        check("glyph-suggestions generator input",
              truesharp._glyph_name_suggestions(
                  iter(["spcae"]), iter(["space"]))
              == [{"ignored_glyph": "spcae",
                   "missing_glyph": "space",
                   "match": "similar-spelling"}])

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
    print(f"test_compiler176_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
