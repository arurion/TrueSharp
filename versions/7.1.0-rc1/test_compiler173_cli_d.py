#!/usr/bin/env python3
"""compiler173 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- CLI argument slips beyond compiler172 name the fix or the
  concrete absence: further cryptocurrency tickers
  --bnb --usdt --usdc --dai --busd --wbtc --steth --ton --sui --apt --arb --op --inj --sei --tia --jup --pyth --wld --pepe --floki --bonk --wif --rndr --fet --agix --ocean --gmx --dydx --ldo --rpl --crv --cvx --bal --sushi --yfi --zrx --bat --enj --chz --hot --zil --icx --ont --qtum --waves --dash --zec --dcr --ksm --mina --flow --egld --klay --kaia --hnt --stx --imx --axs --gmt --blur --lrc --omg --knc --ren --uma --storj --audio --tfuel --iota --miota --nano --xno --ban --iost --harmony --celo --kava --scrt --secret --osmo
  (each measured bare before; --slp/--lpt/--rose/--eosio/
  --zora/--mog/--mew/--goat/--moodeng already drew a
  suggestion, so none of those is added).
  Enum slips: --profile birthing-font/spawning-font/
  minting-font -> standalone, refit-existing/revive-
  existing/reanimate-existing -> modify, derived-mode/
  divined-mode/intuited-mode -> auto, touch-font/grip-
  font/sniff-font/lick-font name the distinction;
  --format booklet-report/brochure-report/circular-report
  -> text, cartoned-json/bagged-json/sacked-json -> json,
  backpack-json/knapsack-json/haversack-json name the
  absence of that framing; --mode append-and-seal/append-
  and-weld/append-and-clamp -> keep-append, purge-
  instructions/raze-instructions/demolish-instructions ->
  replace, clamp-instructions/seal-instructions/braze-
  instructions/wax-instructions name both modes;
  --stab-host-time rebuff-host-time/repulse-host-time/
  ward-host-time -> forbid, barge-host-time/raft-host-
  time/sled-host-time -> relocate, annals-host-time/
  memoir-host-time/scrapbook-host-time name the absence
  of a log-only mode.
  --selector-band further currency units
  (20groats/20farthings/20halfpennies/20sovereigns/20guineas/20crowns/20nobles/20testons/20kreuzers/20hellers/20pfennigs/20batzen/20millibits/20microbits/20finneys/20lovelaces/20stroops/20plancks/20solanas/20cardanos/20ripples/20algos/20drops/20motes/20shannons/20szabos/20gweis/20satoshi/20bitcoin/20ether/20litecoin/20dogecoin/20kopeck/20angels/20ducatoons/20moidores)
  and a decimal with such a unit
  (20.5groats/20.5bitcoin/20.5angels) name their fix.
  Unrelated slips keep the stock message (--bogus,
  --slp/--rose suggestions, --format yaml, --mode
  preserve, --stab-host-time ignore/tolerate,
  --selector-band inf/twenty).
- Config TOML slips at the same level: the absent
  settings above at both levels (shared
  _absent_setting_hint), the enum slips above (gasp
  included for append-and-seal, purge-instructions,
  and clamp-instructions), and quoted
  selector_band units/spellings as on the CLI.
- Outline JSON slips: the ticker fields at top
  level, item level, and beside x/y/onCurve at vertex
  level; kind words bnb usdt usdc dai busd wbtc steth
  ton sui apt arb op (type field, array vertex, and
  the onCurve string value); and string coordinates
  with the units/spellings above.  Codes stay TH070.
- Performance, result unchanged: truesharp
  _selector_band is memoized for string values through
  a bounded cache (value and error message alike, a
  fresh ArgumentTypeError each time); it is a pure
  function, the same band spelling repeats across
  parses, and its unit-alternation regexes are the
  expensive part.  Equivalence with the pre-compiler173
  algorithm was measured against a saved copy of the
  old function (605 cases, plus 72 new-unit cases
  against the uncached computation; mismatches 0) and
  is pinned below by expected spellings and by
  cached-vs-uncached agreement over generated values;
  measured values are in the compiler173 system-D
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

NEW_FLAGS = tuple(
    """--bnb --usdt --usdc --dai --busd --wbtc --steth --ton --sui --apt --arb --op --inj --sei --tia --jup --pyth --wld --pepe --floki --bonk --wif --rndr --fet --agix --ocean --gmx --dydx --ldo --rpl --crv --cvx --bal --sushi --yfi --zrx --bat --enj --chz --hot --zil --icx --ont --qtum --waves --dash --zec --dcr --ksm --mina --flow --egld --klay --kaia --hnt --stx --imx --axs --gmt --blur --lrc --omg --knc --ren --uma --storj --audio --tfuel --iota --miota --nano --xno --ban --iost --harmony --celo --kava --scrt --secret --osmo""".split())
UNITS = tuple(
    """groats farthings halfpennies sovereigns guineas crowns nobles testons kreuzers hellers pfennigs batzen millibits microbits finneys lovelaces stroops plancks solanas cardanos ripples algos drops motes shannons szabos gweis satoshi bitcoin ether litecoin dogecoin kopeck angels ducatoons moidores""".split())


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
            (["--bnb"], 'no currency selection'),
            (["--osmo"], 'no currency selection'),
            (["--pepe"], 'no currency selection'),
            (["--harmony"], 'no currency selection'),
            (['--profile', 'birthing-font'], "did you mean 'standalone'?"),
            (['--profile', 'refit-existing'], "did you mean 'modify'?"),
            (['--profile', 'derived-mode'], "did you mean 'auto'?"),
            (['--profile', 'touch-font'], 'there is no touch-font profile'),
            (['--profile', 'lick-font'], 'there is no lick-font profile'),
            (['--format', 'booklet-report'], "did you mean 'text'?"),
            (['--format', 'cartoned-json'], "did you mean 'json'?"),
            (['--format', 'sacked-json'], "did you mean 'json'?"),
            (['--format', 'backpack-json'], 'there is no backpack-json format'),
            (['--format', 'haversack-json'], 'there is no haversack-json format'),
            (['--mode', 'append-and-seal'], "did you mean 'keep-append'?"),
            (['--mode', 'purge-instructions'], "did you mean 'replace'?"),
            (['--mode', 'clamp-instructions'], 'clamp-instructions does not pick'),
            (['--mode', 'wax-instructions'], 'wax-instructions does not pick'),
            (['--stab-host-time', 'rebuff-host-time'], "did you mean 'forbid'?"),
            (['--stab-host-time', 'barge-host-time'], "did you mean 'relocate'?"),
            (['--stab-host-time', 'annals-host-time'], 'there is no log-only mode'),
        ]
        cli_cases += [(["--selector-band", f"20{u}"], f"not {u}")
                      for u in UNITS]
        cli_cases += [(["--selector-band", f"20.5{u}"],
                       "whole number of funits, without a unit")
                      for u in ("groats", "bitcoin", "angels")]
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
              and len(hints) == 2405)
        enum_hints = truesharp._enum_value_hints()
        check("enum hints present",
              all(enum_hints.get(("--profile", w))
                      == "standalone"
                      for w in ("birthing-font", "spawning-font", "minting-font"))
              and all(enum_hints.get(("--profile", w))
                      == "modify"
                      for w in ("refit-existing", "revive-existing", "reanimate-existing"))
              and all(enum_hints.get(("--profile", w))
                      == "auto"
                      for w in ("derived-mode", "divined-mode", "intuited-mode"))
              and all(enum_hints.get(("--format", w))
                      == "text"
                      for w in ("booklet-report", "brochure-report", "circular-report"))
              and all(enum_hints.get(("--format", w))
                      == "json"
                      for w in ("cartoned-json", "bagged-json", "sacked-json"))
              and all(enum_hints.get(("--mode", w))
                      == "keep-append"
                      for w in ("append-and-seal", "append-and-weld", "append-and-clamp"))
              and all(enum_hints.get(("--mode", w))
                      == "replace"
                      for w in ("purge-instructions", "raze-instructions", "demolish-instructions"))
              and all(enum_hints.get(("--stab-host-time", w))
                      == "forbid"
                      for w in ("rebuff-host-time", "repulse-host-time", "ward-host-time"))
              and all(enum_hints.get(("--stab-host-time", w))
                      == "relocate"
                      for w in ("barge-host-time", "raft-host-time", "sled-host-time"))
              and len(enum_hints) == 625)

        # Stock messages stay stock.
        for args, want in (
                (["--bogus"], "unrecognized arguments: --bogus"),
                (["--slp"],
                 "unrecognized arguments: --slp "
                 "(did you mean --help?)"),
                (["--rose"],
                 "unrecognized arguments: --rose "
                 "(did you mean --verbose?)"),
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
              len(cli_config._absent_setting_hints()) == 2294)
        for text, want in (
                ('profile = "birthing-font"\n',
                 "'standalone'"),
                ('profile = "refit-existing"\n',
                 "'modify'"),
                ('profile = "derived-mode"\n',
                 "did you mean 'auto'?"),
                ('profile = "touch-font"\n',
                 "there is no 'touch-font' profile"),
                ('format = "booklet-report"\n',
                 "did you mean 'text'?"),
                ('format = "cartoned-json"\n',
                 "did you mean 'json'?"),
                ('format = "backpack-json"\n',
                 "no backpack-json format"),
                ('format = "haversack-json"\n',
                 "no haversack-json format"),
                ('[modify]\nmode = "append-and-seal"\n',
                 "did you mean 'keep-append'?"),
                ('[modify.components]\ngasp = "append-and-seal"\n',
                 "gasp supports only"),
                ('[modify]\nmode = "purge-instructions"\n',
                 "did you mean 'replace'?"),
                ('[modify.components]\ngasp = "purge-instructions"\n',
                 "gasp supports only"),
                ('[modify]\nmode = "clamp-instructions"\n',
                 "'clamp-instructions' does not pick"),
                ('[modify.components]\ngasp = "clamp-instructions"\n',
                 "gasp supports only"),
                ('[modify]\nstab_host_time = "rebuff-host-time"\n',
                 "did you mean 'forbid'?"),
                ('[modify]\nstab_host_time = "barge-host-time"\n',
                 "'relocate'"),
                ('[modify]\nstab_host_time = "annals-host-time"\n',
                 "no log-only mode"),):
            check(f"config enum {text.strip()!r}",
                  want in cfg_error(text), cfg_error(text))
        for value, want in (
                [(f"20{u}", f"not {u}") for u in UNITS]
                + [(f"20.5{u}", "whole number, without a unit")
                   for u in ("groats", "bitcoin", "angels")]):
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
        for word in ('bnb', 'usdt', 'usdc', 'dai', 'busd', 'wbtc', 'steth', 'ton', 'sui', 'apt', 'arb', 'op'):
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
                   for u in ("groats", "bitcoin", "angels")]):
            doc = copy.deepcopy(base)
            doc["glyphs"]["H"]["contours"][0][0]["x"] = value
            code, msg = outline_error(doc)
            if code != "TH070" or want not in msg:
                check(f"outline coord {value!r}", False, msg)
        check("outline string-coordinate hints", True)
        code, msg = outline_error({**base, "bogus": 1})
        check("outline bogus plain",
              code == "TH070" and "unexpected: 'bogus'" in msg)

        # --- _selector_band equivalence --------------------
        # Expected outcomes are the pre-compiler173
        # algorithm's (measured against a saved copy of
        # the old function; see the report), apart from
        # the new-unit spellings.
        def outcome(fn, value):
            try:
                return (True, fn(value))
            except Exception as e:
                return (type(e).__name__, str(e))

        expected = [
            ('20', (True, 20)),
            ('0', (True, 0)),
            ('-5', (True, -5)),
            ('none', (True, False)),
            ('None', (True, False)),
            (' off ',
             ('ArgumentTypeError',
              "selector-band must be an integer or 'none', "
              "got ' off '; give 'none' for the default "
              "band, or 0 for a zero-width band")),
            ('20.0',
             ('ArgumentTypeError',
              "selector-band must be an integer or 'none', "
              "got '20.0'; write 20 without a decimal point")),
            ('20px',
             ('ArgumentTypeError',
              "selector-band must be an integer or 'none', "
              "got '20px'; write 20 without the unit")),
            ('20em',
             ('ArgumentTypeError',
              "selector-band must be an integer or 'none', "
              "got '20em'; it is a count of funits, not em "
              "-- give an integer or 'none'")),
            ('20groats',
             ('ArgumentTypeError',
              "selector-band must be an integer or 'none', "
              "got '20groats'; it is a count of funits, not "
              "groats -- give an integer or 'none'")),
            ('20.5groats',
             ('ArgumentTypeError',
              "selector-band must be an integer or 'none', "
              "got '20.5groats'; it must be a whole number "
              "of funits, without a unit")),
            ('inf',
             ('ArgumentTypeError',
              "selector-band must be an integer or 'none', "
              "got 'inf'")),
            ('twenty',
             ('ArgumentTypeError',
              "selector-band must be an integer or 'none', "
              "got 'twenty'")),
            ('',
             ('ArgumentTypeError',
              "selector-band must be an integer or 'none', "
              "got ''; give an integer or 'none'")),
        ]
        for value, want in expected:
            # Twice: the second call is the cached one.
            if outcome(truesharp._selector_band, value) != want or \
                    outcome(truesharp._selector_band, value) != want:
                check(f"selector-band {value!r}", False,
                      outcome(truesharp._selector_band, value))
        check("selector-band expected spellings", True)
        rng = random.Random(173)
        pool = ["20", "0", "-5", "+20", " 20 ", "none",
                "None", "NONE", " none ", "off", "null",
                "nil", "default", "auto", "zero", "true",
                "false", "yes", "no", "on", "", "  ",
                "20.0", "20.5", "-20.5", "0x14", "0b101",
                "0o17", "0x", "0b2", "0o8", "1,000",
                "1 000", "20px", "20 pt", "20funits",
                "20funit", "20units", "20fu",
                "20font-units", "20design-unit", "20em",
                "20rem", "20vh", "20mm", "20deg", "20s",
                "20ms", "20hz", "20dpi", "20fr", "20khz",
                "20kg", "20x", "20cqi", "20pixels",
                "20seconds", "20bytes", "20kb", "20ppem",
                "20upem", "20units-per-em", "20franc",
                "20francs", "20kobos", "20marks",
                "20bitcoins", "20piastres", "20.5px",
                "20.5em", "20.5marks", "20.5francs", "2e1",
                "2.5e1", "1e20", "20%", "20/30", "20-30",
                "20:30", "20~30", "20.", "20‰", "20°",
                "(20)", "[20]", "'20'", '"20"', "1,00",
                "inf", "-inf", "nan", "twenty", "bogus",
                "20bogusunit", "-20px", "+20em", "20.5.5",
                "--20", "2_0"]
        mismatches = 0
        cases = 0
        for _ in range(600):
            value = rng.choice(pool)
            cases += 1
            if outcome(truesharp._selector_band, value) \
                    != outcome(
                        truesharp._selector_band_uncached,
                        value) \
                    or outcome(truesharp._selector_band,
                               value) \
                    != outcome(
                        truesharp._selector_band_uncached,
                        value):
                mismatches += 1
        for value in (20, None, 20.5, True, [1]):
            cases += 1
            if outcome(truesharp._selector_band, value) \
                    != outcome(
                        truesharp._selector_band_uncached,
                        value):
                mismatches += 1
        check(f"selector-band equivalence {cases} cases",
              mismatches == 0 and cases == 605,
              f"mismatches={mismatches}")
        check("selector-band cache bounded",
              truesharp._selector_band_cached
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
    print(f"test_compiler173_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
