#!/usr/bin/env python3
"""compiler170 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- CLI argument slips beyond compiler169 name the fix or the
  concrete absence: the remaining language-code words and
  the major currency-code words
  --aa --ab --ak --av --ay --da --dv --eo --fa --ff --fy --gv --ha --hi --ho --hy --hz --ia --ig --ii --ik --iu --jv --ka --kj --kk --kl --ks --ku --kv --lg --ln --lo --mi --nb --nd --nn --nv --ny --oc --oj --or --os --pi --rm --rn --sq --sw --ta --te --ti --ts --ty --ur --vo --wa --wo --xh --yi --yo --zu --usd --eur --jpy --gbp --aud --cad --chf --cny --hkd --nzd --sek --krw --sgd --nok --mxn --inr --rub --brl --zar
  (each measured bare before; --ch/--co/--fo/--he/--li/
  --no/--qu/--se/--st/--ve are argparse abbreviations or
  ambiguous prefixes of real options and --ce/--el/--ie
  already drew a suggestion, so none of those is added).
  Enum slips: --profile establishing-font/
  instituting-font/commencing-font -> standalone,
  retrofit-existing/recondition-existing/
  repurpose-existing -> modify, guessed-mode/
  estimating-mode/approximating-mode -> auto,
  peep-font/ogle-font/gape-font/leer-font name the
  distinction; --format annals-report/digest-report/
  ledger-report -> text, wrapped-json/packaged-json/
  sleeved-json -> json, pouch-json/duffel-json/
  rucksack-json name the absence of that framing;
  --mode append-and-grip/grip-then-append/
  append-and-clutch -> keep-append, exile-instructions/
  deport-instructions/remove-instructions -> replace,
  buckle-instructions/staple-instructions/
  screw-instructions/nail-instructions name both modes;
  --stab-host-time crush-host-time/squash-host-time/
  smother-host-time -> forbid, wheel-host-time/
  roll-host-time/trundle-host-time -> relocate,
  recount-host-time/examine-host-time/
  peruse-host-time name the absence of a log-only mode.
  --selector-band further currency units
  (20chhertum/20iraimbilanja/20avo/20avos/20qirsh/20millieme/20chon/20kopeyka/20grosze/20agorot/20qindarka/20dena/20lepta/20lepton/20fening/20stotinki/20centavos/20centimos/20centimes/20paisas/20satangs/20fillers/20lipe/20pare/20tetrebi/20qapiks/20lumas/20dirams/20pyas/20fens/20jeons/20kopiykas/20chetrums/20centesimos/20halalas/20kobos)
  and a decimal with such a unit
  (20.5chhertum/20.5fens/20.5kobos) name their fix.
  Unrelated slips keep the stock message (--bogus,
  --format yaml, --mode preserve, --stab-host-time
  ignore/tolerate, --selector-band inf/twenty).
- Config TOML slips at the same level: the absent
  settings above at both levels (shared
  _absent_setting_hint), the enum slips above (gasp
  included for append-and-grip, exile-instructions,
  and buckle-instructions), and quoted
  selector_band units/spellings as on the CLI.
- Outline JSON slips: the language/currency-code fields
  at top level, item level, and beside x/y/onCurve at
  vertex level; kind words aa ab ak av ay da dv eo fa
  ff fy gv (type field, array vertex, and the onCurve
  string value); and string coordinates with the
  units/spellings above.  Codes stay TH070.
- Performance, result unchanged: cli_config
  _choice_hint is memoized through a bounded cache; it
  is a pure function, the choice tuples repeat across
  tables and loads, and its edit-distance fallback is
  the expensive part.  Equivalence with the
  pre-compiler170 algorithm is pinned below (random
  near-miss/case/separator/prefix values across the
  choice tuples, plus non-string and list-choices
  cases); measured values are in the compiler170
  system-D report, this suite pins behavior, not
  timings.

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
    """--aa --ab --ak --av --ay --da --dv --eo --fa --ff --fy --gv --ha --hi --ho --hy --hz --ia --ig --ii --ik --iu --jv --ka --kj --kk --kl --ks --ku --kv --lg --ln --lo --mi --nb --nd --nn --nv --ny --oc --oj --or --os --pi --rm --rn --sq --sw --ta --te --ti --ts --ty --ur --vo --wa --wo --xh --yi --yo --zu --usd --eur --jpy --gbp --aud --cad --chf --cny --hkd --nzd --sek --krw --sgd --nok --mxn --inr --rub --brl --zar""".split())
UNITS = tuple(
    """chhertum iraimbilanja avo avos qirsh millieme chon kopeyka grosze agorot qindarka dena lepta lepton fening stotinki centavos centimos centimes paisas satangs fillers lipe pare tetrebi qapiks lumas dirams pyas fens jeons kopiykas chetrums centesimos halalas kobos""".split())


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
            (["--aa"], 'no language selection'),
            (["--hi"], 'no language selection'),
            (["--or"], 'no language selection'),
            (["--zu"], 'no language selection'),
            (["--usd"], 'no currency selection'),
            (["--jpy"], 'no currency selection'),
            (["--zar"], 'no currency selection'),
            (['--profile', 'establishing-font'], "did you mean 'standalone'?"),
            (['--profile', 'retrofit-existing'], "did you mean 'modify'?"),
            (['--profile', 'guessed-mode'], "did you mean 'auto'?"),
            (['--profile', 'peep-font'], 'there is no peep-font profile'),
            (['--profile', 'leer-font'], 'there is no leer-font profile'),
            (['--format', 'annals-report'], "did you mean 'text'?"),
            (['--format', 'wrapped-json'], "did you mean 'json'?"),
            (['--format', 'sleeved-json'], "did you mean 'json'?"),
            (['--format', 'pouch-json'], 'there is no pouch-json format'),
            (['--format', 'rucksack-json'], 'there is no rucksack-json format'),
            (['--mode', 'append-and-grip'], "did you mean 'keep-append'?"),
            (['--mode', 'exile-instructions'], "did you mean 'replace'?"),
            (['--mode', 'buckle-instructions'], 'buckle-instructions does not pick'),
            (['--mode', 'nail-instructions'], 'nail-instructions does not pick'),
            (['--stab-host-time', 'crush-host-time'], "did you mean 'forbid'?"),
            (['--stab-host-time', 'wheel-host-time'], "did you mean 'relocate'?"),
            (['--stab-host-time', 'recount-host-time'], 'there is no log-only mode'),
        ]
        cli_cases += [(["--selector-band", f"20{u}"], f"not {u}")
                      for u in UNITS]
        cli_cases += [(["--selector-band", f"20.5{u}"],
                       "whole number of funits, without a unit")
                      for u in ("chhertum", "fens", "kobos")]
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
              and len(hints) == 2565)
        enum_hints = truesharp._enum_value_hints()
        check("enum hints present",
              all(enum_hints.get(("--profile", w))
                      == "standalone"
                      for w in ("establishing-font", "instituting-font", "commencing-font"))
              and all(enum_hints.get(("--profile", w))
                      == "modify"
                      for w in ("retrofit-existing", "recondition-existing", "repurpose-existing"))
              and all(enum_hints.get(("--profile", w))
                      == "auto"
                      for w in ("guessed-mode", "estimating-mode", "approximating-mode"))
              and all(enum_hints.get(("--format", w))
                      == "text"
                      for w in ("annals-report", "digest-report", "ledger-report"))
              and all(enum_hints.get(("--format", w))
                      == "json"
                      for w in ("wrapped-json", "packaged-json", "sleeved-json"))
              and all(enum_hints.get(("--mode", w))
                      == "keep-append"
                      for w in ("append-and-grip", "grip-then-append", "append-and-clutch"))
              and all(enum_hints.get(("--mode", w))
                      == "replace"
                      for w in ("exile-instructions", "deport-instructions", "remove-instructions"))
              and all(enum_hints.get(("--stab-host-time", w))
                      == "forbid"
                      for w in ("crush-host-time", "squash-host-time", "smother-host-time"))
              and all(enum_hints.get(("--stab-host-time", w))
                      == "relocate"
                      for w in ("wheel-host-time", "roll-host-time", "trundle-host-time"))
              and len(enum_hints) == 679)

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
              len(cli_config._absent_setting_hints()) == 2454)
        for text, want in (
                ('profile = "establishing-font"\n',
                 "'standalone'"),
                ('profile = "retrofit-existing"\n',
                 "'modify'"),
                ('profile = "guessed-mode"\n',
                 "did you mean 'auto'?"),
                ('profile = "peep-font"\n',
                 "there is no 'peep-font' profile"),
                ('format = "annals-report"\n',
                 "did you mean 'text'?"),
                ('format = "wrapped-json"\n',
                 "did you mean 'json'?"),
                ('format = "pouch-json"\n',
                 "no pouch-json format"),
                ('format = "rucksack-json"\n',
                 "no rucksack-json format"),
                ('[modify]\nmode = "append-and-grip"\n',
                 "did you mean 'keep-append'?"),
                ('[modify.components]\ngasp = "append-and-grip"\n',
                 "gasp supports only"),
                ('[modify]\nmode = "exile-instructions"\n',
                 "did you mean 'replace'?"),
                ('[modify.components]\ngasp = "exile-instructions"\n',
                 "gasp supports only"),
                ('[modify]\nmode = "buckle-instructions"\n',
                 "'buckle-instructions' does not pick"),
                ('[modify.components]\ngasp = "buckle-instructions"\n',
                 "gasp supports only"),
                ('[modify]\nstab_host_time = "crush-host-time"\n',
                 "did you mean 'forbid'?"),
                ('[modify]\nstab_host_time = "wheel-host-time"\n',
                 "'relocate'"),
                ('[modify]\nstab_host_time = "recount-host-time"\n',
                 "no log-only mode"),):
            check(f"config enum {text.strip()!r}",
                  want in cfg_error(text), cfg_error(text))
        for value, want in (
                [(f"20{u}", f"not {u}") for u in UNITS]
                + [(f"20.5{u}", "whole number, without a unit")
                   for u in ("chhertum", "fens", "kobos")]):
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
        for word in ('aa', 'ab', 'ak', 'av', 'ay', 'da', 'dv', 'eo', 'fa', 'ff', 'fy', 'gv'):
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
                   for u in ("chhertum", "fens", "kobos")]):
            doc = copy.deepcopy(base)
            doc["glyphs"]["H"]["contours"][0][0]["x"] = value
            code, msg = outline_error(doc)
            if code != "TH070" or want not in msg:
                check(f"outline coord {value!r}", False, msg)
        check("outline string-coordinate hints", True)
        code, msg = outline_error({**base, "bogus": 1})
        check("outline bogus plain",
              code == "TH070" and "unexpected: 'bogus'" in msg)

        # --- _choice_hint equivalence --------------------
        # Reference: the pre-compiler170 algorithm (the
        # same computation, uncached).
        def reference(value, choices):
            if not isinstance(value, str):
                return ""
            norm = value.strip().lower().replace("_", "-")
            if not norm:
                return ""
            for choice in choices:
                if norm == choice.lower().replace("_", "-"):
                    return f"; did you mean '{choice}'?"
            if len(norm) >= 3:
                prefix = [c for c in choices
                          if c.startswith(norm)]
                if len(prefix) == 1:
                    return f"; did you mean '{prefix[0]}'?"
            close = difflib.get_close_matches(
                value, list(choices), n=1)
            return f"; did you mean '{close[0]}'?" \
                if close else ""

        rng = random.Random(170)
        pools = [("auto", "standalone", "modify"),
                 ("text", "json"),
                 ("keep-append", "replace"),
                 ("forbid", "relocate"),
                 ("keep", "replace")]
        values = ["bogus", "JSON", "keep_append", "keep",
                  "standalon", "modfy", "auto", " text ",
                  "", "x", "relocat", "forbdi",
                  "keep-append", "replacee", "jsonn",
                  "txt", "a", "au", "sta",
                  "KEEP-APPEND", "keep append",
                  "relocate ", "forbid_", "none",
                  "yaml", "preserve", "ignore"]
        mismatches = 0
        cases = 0
        for _ in range(600):
            value = rng.choice(values)
            choices = rng.choice(pools)
            cases += 1
            # Twice: the second call is the cached one.
            if cli_config._choice_hint(value, choices) \
                    != reference(value, choices) \
                    or cli_config._choice_hint(
                        value, choices) \
                    != reference(value, choices):
                mismatches += 1
        for value in (None, 1, True, 1.5, ["json"],
                      {"a": 1}):
            cases += 1
            if cli_config._choice_hint(value, pools[0]) \
                    != reference(value, pools[0]):
                mismatches += 1
        for value in values:
            cases += 1
            if cli_config._choice_hint(
                    value, list(pools[1])) \
                    != reference(value, list(pools[1])):
                mismatches += 1
        check(f"choice-hint equivalence {cases} cases",
              mismatches == 0 and cases == 633,
              f"mismatches={mismatches}")
        check("choice-hint cache bounded",
              cli_config._choice_hint_cached
              .cache_info().maxsize == 512)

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
    print(f"test_compiler170_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
