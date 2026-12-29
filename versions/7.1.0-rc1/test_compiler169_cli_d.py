#!/usr/bin/env python3
"""compiler169 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- CLI argument slips beyond compiler168 name the fix or the
  concrete absence: the remaining country-code words
  --aq --bi --bj --bl --bn --bq --bv --cd --cf --ci --cv --cx --eh --fj --fm --gf --gm --gn --gp --gq --gs --gw --hm --id --io --ki --km --kp --lr --ly --mf --mg --mh --mq --ms --mu --mv --mw --nc --nf --nr --nu --pf --pg --pm --pn --pw --re --rw --sb --sc --sh --sl --ss --tf --tg --tk --tl --to --tv --vu --wf --ws --yt --za --uk --eu --su --tp --yu --cs --dd --fx --an --zr --bu --hv --rh --nt --pc
  (each measured bare before; --al/--au/--ch/--co/--fo/
  --in/--li/--mo/--no/--pr/--se/--st/--ve are argparse
  abbreviations or ambiguous prefixes of real options and
  --cc/--ck/--ec/--ie/--me already drew a suggestion, so
  none of those is added).
  Enum slips: --profile founding-font/originating-font/
  nascent-font -> standalone, refashion-existing/
  reshape-existing/reconfigure-existing -> modify,
  reckoned-mode/deemed-mode/judged-mode -> auto,
  glimpse-font/blink-font/wink-font/gawk-font name the
  distinction; --format bulletin-report/gazette-report/
  newsletter-report -> text, sheathed-json/cased-json/
  boxed-json -> json, satchel-json/valise-json/
  hamper-json name the absence of that framing; --mode
  append-and-carry/carry-then-append/escort-and-append
  -> keep-append, unseat-instructions/
  dethrone-instructions/depose-instructions -> replace,
  clasp-instructions/latch-instructions/
  hook-instructions/pin-instructions name both modes;
  --stab-host-time quash-host-time/stifle-host-time/
  muzzle-host-time -> forbid, cart-host-time/
  tote-host-time/lug-host-time -> relocate,
  survey-host-time/census-host-time/inventory-host-time
  name the absence of a log-only mode.
  --selector-band further currency units
  (20grosz/20pesewa/20tambala/20ngwee/20thebe/20lisente/20butut/20khoums/20millime/20kurus/20qapik/20luma/20tiyn/20tiyin/20diram/20pul/20pya/20att/20hao/20xu/20fen/20jiao/20jeon/20mongo/20kopiyka/20chetrum/20centesimo/20ban/20halala/20fils/20baisa/20kobo/20senti/20santim/20penni/20santims)
  and a decimal with such a unit
  (20.5grosz/20.5fen/20.5santims) name their fix.
  Unrelated slips keep the stock message (--bogus,
  --format yaml, --mode preserve, --stab-host-time
  ignore/tolerate, --selector-band inf/twenty).
- Config TOML slips at the same level: the absent
  settings above at both levels (shared
  _absent_setting_hint), the enum slips above (gasp
  included for append-and-carry, unseat-instructions,
  and clasp-instructions), and quoted
  selector_band units/spellings as on the CLI.
- Outline JSON slips: the country-code fields at top
  level, item level, and beside x/y/onCurve at vertex
  level; kind words aq bi bj bl bn bq bv cd cf ci cv cx
  (type field, array vertex, and the onCurve string
  value); and string coordinates with the
  units/spellings above.  Codes stay TH070.
- Performance, result unchanged: cli_config
  _normalized_key is memoized with a bounded cache; it
  is a pure function, and _unknown re-normalized every
  allowed name on each unknown-key error.  Equivalence
  with the pre-compiler169 algorithm is pinned below
  (random camelCase/caps/separator/digit/space keys,
  plus boundary cases, and _unknown messages built from
  the reference normalization); measured values are in
  the compiler169 system-D report, this suite pins
  behavior, not timings.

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
    """--aq --bi --bj --bl --bn --bq --bv --cd --cf --ci --cv --cx --eh --fj --fm --gf --gm --gn --gp --gq --gs --gw --hm --id --io --ki --km --kp --lr --ly --mf --mg --mh --mq --ms --mu --mv --mw --nc --nf --nr --nu --pf --pg --pm --pn --pw --re --rw --sb --sc --sh --sl --ss --tf --tg --tk --tl --to --tv --vu --wf --ws --yt --za --uk --eu --su --tp --yu --cs --dd --fx --an --zr --bu --hv --rh --nt --pc""".split())
UNITS = tuple(
    """grosz pesewa tambala ngwee thebe lisente butut khoums millime kurus qapik luma tiyn tiyin diram pul pya att hao xu fen jiao jeon mongo kopiyka chetrum centesimo ban halala fils baisa kobo senti santim penni santims""".split())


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
            (["--aq"], 'no country/region selection'),
            (["--bi"], 'no country/region selection'),
            (["--id"], 'no country/region selection'),
            (["--za"], 'no country/region selection'),
            (["--uk"], 'no country/region selection'),
            (["--eu"], 'no country/region selection'),
            (["--pc"], 'no country/region selection'),
            (['--profile', 'founding-font'], "did you mean 'standalone'?"),
            (['--profile', 'refashion-existing'], "did you mean 'modify'?"),
            (['--profile', 'reckoned-mode'], "did you mean 'auto'?"),
            (['--profile', 'glimpse-font'], 'there is no glimpse-font profile'),
            (['--profile', 'gawk-font'], 'there is no gawk-font profile'),
            (['--format', 'bulletin-report'], "did you mean 'text'?"),
            (['--format', 'sheathed-json'], "did you mean 'json'?"),
            (['--format', 'boxed-json'], "did you mean 'json'?"),
            (['--format', 'satchel-json'], 'there is no satchel-json format'),
            (['--format', 'hamper-json'], 'there is no hamper-json format'),
            (['--mode', 'append-and-carry'], "did you mean 'keep-append'?"),
            (['--mode', 'unseat-instructions'], "did you mean 'replace'?"),
            (['--mode', 'clasp-instructions'], 'clasp-instructions does not pick'),
            (['--mode', 'pin-instructions'], 'pin-instructions does not pick'),
            (['--stab-host-time', 'quash-host-time'], "did you mean 'forbid'?"),
            (['--stab-host-time', 'cart-host-time'], "did you mean 'relocate'?"),
            (['--stab-host-time', 'survey-host-time'], 'there is no log-only mode'),
        ]
        cli_cases += [(["--selector-band", f"20{u}"], f"not {u}")
                      for u in UNITS]
        cli_cases += [(["--selector-band", f"20.5{u}"],
                       "whole number of funits, without a unit")
                      for u in ("grosz", "fen", "santims")]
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
                      for w in ("founding-font", "originating-font", "nascent-font"))
              and all(enum_hints.get(("--profile", w))
                      == "modify"
                      for w in ("refashion-existing", "reshape-existing", "reconfigure-existing"))
              and all(enum_hints.get(("--profile", w))
                      == "auto"
                      for w in ("reckoned-mode", "deemed-mode", "judged-mode"))
              and all(enum_hints.get(("--format", w))
                      == "text"
                      for w in ("bulletin-report", "gazette-report", "newsletter-report"))
              and all(enum_hints.get(("--format", w))
                      == "json"
                      for w in ("sheathed-json", "cased-json", "boxed-json"))
              and all(enum_hints.get(("--mode", w))
                      == "keep-append"
                      for w in ("append-and-carry", "carry-then-append", "escort-and-append"))
              and all(enum_hints.get(("--mode", w))
                      == "replace"
                      for w in ("unseat-instructions", "dethrone-instructions", "depose-instructions"))
              and all(enum_hints.get(("--stab-host-time", w))
                      == "forbid"
                      for w in ("quash-host-time", "stifle-host-time", "muzzle-host-time"))
              and all(enum_hints.get(("--stab-host-time", w))
                      == "relocate"
                      for w in ("cart-host-time", "tote-host-time", "lug-host-time"))
              and len(enum_hints) == 625)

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
              len(cli_config._absent_setting_hints()) == 2294)
        for text, want in (
                ('profile = "founding-font"\n',
                 "'standalone'"),
                ('profile = "refashion-existing"\n',
                 "'modify'"),
                ('profile = "reckoned-mode"\n',
                 "did you mean 'auto'?"),
                ('profile = "glimpse-font"\n',
                 "there is no 'glimpse-font' profile"),
                ('format = "bulletin-report"\n',
                 "did you mean 'text'?"),
                ('format = "sheathed-json"\n',
                 "did you mean 'json'?"),
                ('format = "satchel-json"\n',
                 "no satchel-json format"),
                ('format = "hamper-json"\n',
                 "no hamper-json format"),
                ('[modify]\nmode = "append-and-carry"\n',
                 "did you mean 'keep-append'?"),
                ('[modify.components]\ngasp = "append-and-carry"\n',
                 "gasp supports only"),
                ('[modify]\nmode = "unseat-instructions"\n',
                 "did you mean 'replace'?"),
                ('[modify.components]\ngasp = "unseat-instructions"\n',
                 "gasp supports only"),
                ('[modify]\nmode = "clasp-instructions"\n',
                 "'clasp-instructions' does not pick"),
                ('[modify.components]\ngasp = "clasp-instructions"\n',
                 "gasp supports only"),
                ('[modify]\nstab_host_time = "quash-host-time"\n',
                 "did you mean 'forbid'?"),
                ('[modify]\nstab_host_time = "cart-host-time"\n',
                 "'relocate'"),
                ('[modify]\nstab_host_time = "survey-host-time"\n',
                 "no log-only mode"),):
            check(f"config enum {text.strip()!r}",
                  want in cfg_error(text), cfg_error(text))
        for value, want in (
                [(f"20{u}", f"not {u}") for u in UNITS]
                + [(f"20.5{u}", "whole number, without a unit")
                   for u in ("grosz", "fen", "santims")]):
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
            # 'id' already drew the glyph-metadata hint
            # at item level before compiler169.
            want = "glyph metadata" if field == "id" \
                else "layout/CSS/variation"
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
        for word in ('aq', 'bi', 'bj', 'bl', 'bn', 'bq', 'bv', 'cd', 'cf', 'ci', 'cv', 'cx'):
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
                   for u in ("grosz", "fen", "santims")]):
            doc = copy.deepcopy(base)
            doc["glyphs"]["H"]["contours"][0][0]["x"] = value
            code, msg = outline_error(doc)
            if code != "TH070" or want not in msg:
                check(f"outline coord {value!r}", False, msg)
        check("outline string-coordinate hints", True)
        code, msg = outline_error({**base, "bogus": 1})
        check("outline bogus plain",
              code == "TH070" and "unexpected: 'bogus'" in msg)

        # --- _normalized_key equivalence -------------------
        # Reference: the pre-compiler169 algorithm (the
        # same computation, uncached).
        def reference(key):
            text = key.strip()
            out = []
            for i, ch in enumerate(text):
                if ch.isupper() and i and (
                        text[i - 1].islower()
                        or text[i - 1].isdigit()
                        or (text[i - 1].isupper()
                            and i + 1 < len(text)
                            and text[i + 1].islower())):
                    out.append("_")
                out.append(ch)
            return "".join(out).lower() \
                .replace("-", "_").replace(" ", "_")

        rng = random.Random(169)
        alphabet = "abcXYZ019-_ FPGMoutlineJSONselectorBand"
        mismatches = 0
        cases = 0
        for _ in range(600):
            key = "".join(rng.choice(alphabet)
                          for _ in range(rng.randrange(0, 24)))
            cases += 1
            # Twice: the second call is the cached one.
            if cli_config._normalized_key(key) != reference(key) \
                    or cli_config._normalized_key(key) \
                    != reference(key):
                mismatches += 1
        boundary = ["", " ", "FPGM", "outlineJSON",
                    "selectorBand", "selector-band",
                    "selector band", "ABCd", "a1B", "1A",
                    "inputFont", "stab_host_time", "A",
                    "zZ", "  profile  "]
        for key in boundary:
            cases += 1
            if cli_config._normalized_key(key) != reference(key):
                mismatches += 1
        check(f"normalized-key equivalence {cases} cases",
              mismatches == 0 and cases == 615,
              f"mismatches={mismatches}")

        # _unknown messages from the cached normalization
        # match the reference-normalization messages.
        def reference_unknown(key, allowed, aliases=None):
            alias = (aliases or {}).get(key)
            if not alias:
                norm_key = reference(key)
                exact = [name for name in allowed
                         if reference(name) == norm_key]
                alias = exact[0] if len(exact) == 1 else None
            close = [alias] if alias else \
                difflib.get_close_matches(
                    key, sorted(allowed), n=1)
            hint = f" (did you mean '{close[0]}'?)" \
                if close else ""
            return (f"unknown key '{key}'{hint}; "
                    f"allowed: {', '.join(sorted(allowed))}")

        allowed_pool = [
            {"profile", "format", "check", "quiet",
             "verbose", "output"},
            {"input", "output", "mode", "stab_host_time",
             "selector_band", "components", "glyphs"},
            {"unicode", "name", "gid"},
            {"fpgm", "prep", "cvt", "glyph_instr", "gasp"},
        ]
        key_pool = ["bogus", "FORMAT", "selectorBand",
                    "selector-band", "FPGM", "outlineJSON",
                    "codepoint", "profil", "glyphName",
                    "stabHostTime", "x", "gasp2", "modee"]
        mismatches = 0
        cases = 0
        for _ in range(200):
            key = rng.choice(key_pool)
            allowed = rng.choice(allowed_pool)
            aliases = {"codepoint": "unicode"} \
                if rng.random() < 0.5 else None
            cases += 1
            try:
                cli_config._unknown(
                    tmp / "probe.toml", "", {key},
                    set(allowed), aliases)
                got = ""
            except cli_config.ConfigError as e:
                got = str(e).split(": ", 1)[-1]
            if got != reference_unknown(key, allowed,
                                        aliases):
                mismatches += 1
        check(f"unknown-key message equivalence {cases} cases",
              mismatches == 0 and cases == 200,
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
    print(f"test_compiler169_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
