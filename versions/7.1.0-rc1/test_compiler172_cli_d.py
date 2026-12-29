#!/usr/bin/env python3
"""compiler172 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- CLI argument slips beyond compiler171 name the fix or the
  concrete absence: the remaining currency-code words and
  cryptocurrency tickers
  --rsd --rwf --sar --sbd --scr --sdg --sle --sll --sos --srd --ssp --stn --syp --szl --thb --tjs --tmt --tnd --top --try --ttd --twd --tzs --uah --ugx --uyu --uzs --vnd --vuv --wst --xaf --xcd --xof --xpf --yer --zmw --zwg --zwl --btc --eth --xrp --ada --doge --dot --matic --ltc --bch --xlm --algo --vet --sol --trx --etc --xmr --comp --aave --atom --neo --xtz --cake --uni --link --avax --near --ftm --sand --mana --gala --ape --shib --cro --hbar --theta --kcs --okb --leo --qnt --icp --grt --snx
  (each measured bare before; --all is an argparse
  abbreviation and --amd/--bmd/--clp/--egp/--ern/--fil/
  --eos/--gmd/--hnl/--jmd/--jod/--lbp/--mad/--mdl/--mkd/
  --mop/--one/--php/--ron/--shp/--ves already drew a
  suggestion, so none of those is added).
  Enum slips: --profile kickstarting-font/introducing-font/
  premiering-font -> standalone, spruce-existing/
  groom-existing/tune-up-existing -> modify,
  extrapolated-mode/projected-mode/anticipated-mode ->
  auto, listen-font/hear-font/smell-font/taste-font name
  the distinction; --format pamphlet-report/leaflet-report/
  flyer-report -> text, sealed-json/shrink-wrapped-json/
  vacuum-sealed-json -> json, lunchbox-json/toolbox-json/
  briefcase-json name the absence of that framing;
  --mode append-and-lock/append-and-bolt/append-and-rivet
  -> keep-append, vacate-instructions/flush-instructions/
  sweep-instructions -> replace, solder-instructions/
  caulk-instructions/grout-instructions/cement-instructions
  name both modes; --stab-host-time foil-host-time/
  stymie-host-time/baffle-host-time -> forbid,
  hoist-host-time/winch-host-time/crane-host-time ->
  relocate, logbook-host-time/catalogue-host-time/
  index-host-time name the absence of a log-only mode.
  --selector-band further currency units
  (20marks/20kroner/20kronor/20leke/20denars/20kips/20laris/20tugriks/20ngultrums/20afghanis/20somonis/20drams/20bitcoins/20satoshis/20ethers/20gwei/20wei/20lamports/20dogecoins/20litecoins/20dinars/20dirhams/20shillings/20pounds/20rubles/20kopecks/20guilders/20pesetas/20liras/20florins/20ducats/20thalers/20escudos/20doubloons/20sequins/20piastres)
  and a decimal with such a unit
  (20.5marks/20.5bitcoins/20.5piastres) name their fix.
  Unrelated slips keep the stock message (--bogus,
  --format yaml, --mode preserve, --stab-host-time
  ignore/tolerate, --selector-band inf/twenty).
- Config TOML slips at the same level: the absent
  settings above at both levels (shared
  _absent_setting_hint), the enum slips above (gasp
  included for append-and-lock, vacate-instructions,
  and solder-instructions), and quoted
  selector_band units/spellings as on the CLI.
- Outline JSON slips: the currency/crypto fields at top
  level, item level, and beside x/y/onCurve at vertex
  level; kind words rsd rwf sar sbd scr sdg sle sll sos
  srd ssp stn (type field, array vertex, and the
  onCurve string value); and string coordinates with
  the units/spellings above.  Codes stay TH070.
- Performance, result unchanged: cli_config
  _unicode_hint is memoized for string values through
  a bounded cache; it is a pure function, the same
  quoted spelling repeats across glyph entries and
  loads, and its regexes are the expensive part.
  Equivalence with the pre-compiler172 algorithm was
  measured against a saved copy of the old module
  (612 cases, plus 72 new-unit cases against the
  uncached computation; mismatches 0) and is pinned
  below by expected spellings and by cached-vs-uncached
  agreement over generated values; measured values are
  in the compiler172 system-D report, this suite pins
  behavior, not timings.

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
    """--rsd --rwf --sar --sbd --scr --sdg --sle --sll --sos --srd --ssp --stn --syp --szl --thb --tjs --tmt --tnd --top --try --ttd --twd --tzs --uah --ugx --uyu --uzs --vnd --vuv --wst --xaf --xcd --xof --xpf --yer --zmw --zwg --zwl --btc --eth --xrp --ada --doge --dot --matic --ltc --bch --xlm --algo --vet --sol --trx --etc --xmr --comp --aave --atom --neo --xtz --cake --uni --link --avax --near --ftm --sand --mana --gala --ape --shib --cro --hbar --theta --kcs --okb --leo --qnt --icp --grt --snx""".split())
UNITS = tuple(
    """marks kroner kronor leke denars kips laris tugriks ngultrums afghanis somonis drams bitcoins satoshis ethers gwei wei lamports dogecoins litecoins dinars dirhams shillings pounds rubles kopecks guilders pesetas liras florins ducats thalers escudos doubloons sequins piastres""".split())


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
            (["--rsd"], 'no currency selection'),
            (["--zwl"], 'no currency selection'),
            (["--btc"], 'no currency selection'),
            (["--snx"], 'no currency selection'),
            (['--profile', 'kickstarting-font'], "did you mean 'standalone'?"),
            (['--profile', 'spruce-existing'], "did you mean 'modify'?"),
            (['--profile', 'extrapolated-mode'], "did you mean 'auto'?"),
            (['--profile', 'listen-font'], 'there is no listen-font profile'),
            (['--profile', 'taste-font'], 'there is no taste-font profile'),
            (['--format', 'pamphlet-report'], "did you mean 'text'?"),
            (['--format', 'sealed-json'], "did you mean 'json'?"),
            (['--format', 'vacuum-sealed-json'], "did you mean 'json'?"),
            (['--format', 'lunchbox-json'], 'there is no lunchbox-json format'),
            (['--format', 'briefcase-json'], 'there is no briefcase-json format'),
            (['--mode', 'append-and-lock'], "did you mean 'keep-append'?"),
            (['--mode', 'vacate-instructions'], "did you mean 'replace'?"),
            (['--mode', 'solder-instructions'], 'solder-instructions does not pick'),
            (['--mode', 'cement-instructions'], 'cement-instructions does not pick'),
            (['--stab-host-time', 'foil-host-time'], "did you mean 'forbid'?"),
            (['--stab-host-time', 'hoist-host-time'], "did you mean 'relocate'?"),
            (['--stab-host-time', 'logbook-host-time'], 'there is no log-only mode'),
        ]
        cli_cases += [(["--selector-band", f"20{u}"], f"not {u}")
                      for u in UNITS]
        cli_cases += [(["--selector-band", f"20.5{u}"],
                       "whole number of funits, without a unit")
                      for u in ("marks", "bitcoins", "piastres")]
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
                      for w in ("kickstarting-font", "introducing-font", "premiering-font"))
              and all(enum_hints.get(("--profile", w))
                      == "modify"
                      for w in ("spruce-existing", "groom-existing", "tune-up-existing"))
              and all(enum_hints.get(("--profile", w))
                      == "auto"
                      for w in ("extrapolated-mode", "projected-mode", "anticipated-mode"))
              and all(enum_hints.get(("--format", w))
                      == "text"
                      for w in ("pamphlet-report", "leaflet-report", "flyer-report"))
              and all(enum_hints.get(("--format", w))
                      == "json"
                      for w in ("sealed-json", "shrink-wrapped-json", "vacuum-sealed-json"))
              and all(enum_hints.get(("--mode", w))
                      == "keep-append"
                      for w in ("append-and-lock", "append-and-bolt", "append-and-rivet"))
              and all(enum_hints.get(("--mode", w))
                      == "replace"
                      for w in ("vacate-instructions", "flush-instructions", "sweep-instructions"))
              and all(enum_hints.get(("--stab-host-time", w))
                      == "forbid"
                      for w in ("foil-host-time", "stymie-host-time", "baffle-host-time"))
              and all(enum_hints.get(("--stab-host-time", w))
                      == "relocate"
                      for w in ("hoist-host-time", "winch-host-time", "crane-host-time"))
              and len(enum_hints) == 706)

        # Stock messages stay stock.
        for args, want in (
                (["--bogus"], "unrecognized arguments: --bogus"),
                (["--fil"],
                 "unrecognized arguments: --fil "
                 "(did you mean --profile?)"),
                (["--eos"],
                 "unrecognized arguments: --eos "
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
              len(cli_config._absent_setting_hints()) == 2534)
        for text, want in (
                ('profile = "kickstarting-font"\n',
                 "'standalone'"),
                ('profile = "spruce-existing"\n',
                 "'modify'"),
                ('profile = "extrapolated-mode"\n',
                 "did you mean 'auto'?"),
                ('profile = "listen-font"\n',
                 "there is no 'listen-font' profile"),
                ('format = "pamphlet-report"\n',
                 "did you mean 'text'?"),
                ('format = "sealed-json"\n',
                 "did you mean 'json'?"),
                ('format = "lunchbox-json"\n',
                 "no lunchbox-json format"),
                ('format = "briefcase-json"\n',
                 "no briefcase-json format"),
                ('[modify]\nmode = "append-and-lock"\n',
                 "did you mean 'keep-append'?"),
                ('[modify.components]\ngasp = "append-and-lock"\n',
                 "gasp supports only"),
                ('[modify]\nmode = "vacate-instructions"\n',
                 "did you mean 'replace'?"),
                ('[modify.components]\ngasp = "vacate-instructions"\n',
                 "gasp supports only"),
                ('[modify]\nmode = "solder-instructions"\n',
                 "'solder-instructions' does not pick"),
                ('[modify.components]\ngasp = "solder-instructions"\n',
                 "gasp supports only"),
                ('[modify]\nstab_host_time = "foil-host-time"\n',
                 "did you mean 'forbid'?"),
                ('[modify]\nstab_host_time = "hoist-host-time"\n',
                 "'relocate'"),
                ('[modify]\nstab_host_time = "logbook-host-time"\n',
                 "no log-only mode"),):
            check(f"config enum {text.strip()!r}",
                  want in cfg_error(text), cfg_error(text))
        for value, want in (
                [(f"20{u}", f"not {u}") for u in UNITS]
                + [(f"20.5{u}", "whole number, without a unit")
                   for u in ("marks", "bitcoins", "piastres")]):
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
        for word in ('rsd', 'rwf', 'sar', 'sbd', 'scr', 'sdg', 'sle', 'sll', 'sos', 'srd', 'ssp', 'stn'):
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
                   for u in ("marks", "bitcoins", "piastres")]):
            doc = copy.deepcopy(base)
            doc["glyphs"]["H"]["contours"][0][0]["x"] = value
            code, msg = outline_error(doc)
            if code != "TH070" or want not in msg:
                check(f"outline coord {value!r}", False, msg)
        check("outline string-coordinate hints", True)
        code, msg = outline_error({**base, "bogus": 1})
        check("outline bogus plain",
              code == "TH070" and "unexpected: 'bogus'" in msg)

        # --- _unicode_hint equivalence ---------------------
        # Expected spellings are the pre-compiler172
        # algorithm's output (measured against a saved
        # copy of the old module; see the report), apart
        # from the new-unit spellings.
        expected = [
            ('uni0041', '; write unicode = 65 (0x41) without quotes'),
            ('u0041', '; write unicode = 65 (0x41) without quotes'),
            ('&#65;', '; write unicode = 65 (0x41) without quotes'),
            ('&#x41;', '; write unicode = 65 (0x41) without quotes'),
            ('A', "; for the character 'A' write unicode = 65 (0x41)"),
            ('', '; give a code point, or remove the unicode key from this entry'),
            ('U+0041', '; write unicode = 65 (0x41) without quotes'),
            ('0x41', '; write unicode = 65 (0x41) without quotes'),
            ('U+D800', '; code points run 0..0x10FFFF, excluding surrogates 0xD800..0xDFFF'),
            ('U+110000', '; code points run 0..0x10FFFF, excluding surrogates 0xD800..0xDFFF'),
            ('glyphname', "; one code point per entry -- for the glyph name write name = 'glyphname' instead"),
            ('20', '; write 20 without quotes'),
            ('20px', '; write 20 without the unit or quotes'),
            ('20marks', '; give a plain integer count of funits, not marks'),
            ('20.5marks', '; it must be a whole number, without a unit or quotes'),
            (65, '; code points run 0..0x10FFFF, excluding surrogates 0xD800..0xDFFF'),
            (-5, '; code points run 0..0x10FFFF, excluding surrogates 0xD800..0xDFFF'),
            (True, '; true/false is not an integer'),
            (20.5, '; it must be a whole number'),
            (None, ''),
            ([1], '; it takes a single integer'),
        ]
        for value, want in expected:
            # Twice: the second call is the cached one
            # for strings.
            if cli_config._unicode_hint(value) != want or \
                    cli_config._unicode_hint(value) != want:
                check(f"unicode-hint {value!r}", False,
                      cli_config._unicode_hint(value))
        check("unicode-hint expected spellings", True)
        rng = random.Random(172)
        pool = ["uni0041", "u0041", "U0041", "uni41",
                "&#65;", "&#65", "&#x41;", "&#x41",
                "A", "あ", "", "  ", "U+0041", "u+41",
                "0x41", "0X41", "U+D800", "U+110000",
                "U+10FFFF", "uniD800", "uni110000",
                "&#55296;", "&#1114112;", "H",
                "glyphname", "a.b_c", "u+", "0x",
                "U+ZZ", "20", "-5", "+20", " 20 ",
                "20px", "20 funits", "0x14", "0b101",
                "0o17", "20%", "20em", "20vh",
                "20franc", "20kobos", "20chhertum",
                "1/2", "20-30", "1:2", "zero", "2e1",
                "20.0", "2_0", "1,000", "20.5",
                "20.5px", "20.5kobos", "20.", "20~30",
                "1 000", "(20)", "'20'", "bogus",
                "twenty", "20bogusunit", "-20px",
                "20.5em", "20francs", "20.5francs",
                "&#0;", "uni0000", "U+0000", "é",
                "_x", ".x", "9x"]
        mismatches = 0
        cases = 0
        for _ in range(600):
            value = rng.choice(pool)
            cases += 1
            if cli_config._unicode_hint(value) \
                    != cli_config._unicode_hint_uncached(value) \
                    or cli_config._unicode_hint(value) \
                    != cli_config._unicode_hint_uncached(value):
                mismatches += 1
        for value in (True, False, 20, -5, 0, 0x110000,
                      20.0, -5.0, 20.5, [1], {"a": 1},
                      None):
            cases += 1
            if cli_config._unicode_hint(value) \
                    != cli_config._unicode_hint_uncached(value):
                mismatches += 1
        check(f"unicode-hint equivalence {cases} cases",
              mismatches == 0 and cases == 612,
              f"mismatches={mismatches}")
        check("unicode-hint cache bounded",
              cli_config._unicode_hint_cached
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
    print(f"test_compiler172_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
