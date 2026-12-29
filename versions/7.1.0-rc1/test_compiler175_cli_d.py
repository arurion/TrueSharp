#!/usr/bin/env python3
"""compiler175 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- CLI argument slips beyond compiler174 name the fix or the
  concrete absence: further cryptocurrency tickers
  --slerf --myro --samo --wen --sloth --michi --bome --billy --mini --aixbt --vvaifu --alch --cookie --eliza --sekoia --nos --geod --dimo --peaq --degen --lisk --puffer --rseth --swell --sweth --karak --babylon --bbn --lombard --lbtc --solv --orderly --bluefin --perp --gns --kwenta --synthetix --rabbitx --ssv --diva --obol --swise --mpl --centrifuge --goldfinch --gfi --truefi --tru --polytrade --hifi --propy --landshare --clearpool --cpool --pixels --pixel --bigtime --xpla --wemix --myria --uos --ghst --pyr --sidus --atlas --polis --aurory --aury --genopets --gene --walken --wlkn --sweat --looks --x2y2 --sudoswap --sudo --bend --nftfi --paraspace
  (each measured bare before; --zora/--kelp/--rio/--ron/
  --moxie/--mog/--rats/--fractal/--nodle/--joe/--qi/
  --everrise already drew a suggestion, and --gala/--sand/
  --mana/--bitmap/--threshold/--atom/--dot/--avax/--cake
  already drew a hint, so none of those is added).
  Enum slips: --profile hatching-font/budding-font/
  blossoming-font -> standalone, recast-existing/remake-
  existing/rebuild-existing -> modify, predicted-mode/
  forecast-mode/foretold-mode -> auto, cuddle-font/snuggle-
  font/nuzzle-font/smooch-font name the distinction;
  --format broadsheet-report/tabloid-report/notebook-report
  -> text, tubbed-json/potted-json/vatted-json -> json,
  daypack-json/portmanteau-json/carryall-json name the
  absence of that framing; --mode append-and-glue/append-
  and-paste/append-and-screw -> keep-append, rinse-
  instructions/sponge-instructions/hose-instructions ->
  replace, plait-instructions/crochet-instructions/darn-
  instructions/hem-instructions name both modes; --stab-
  host-time boycott-host-time/spurn-host-time/snub-host-
  time -> forbid, dolly-host-time/trolley-host-time/wagon-
  host-time -> relocate, vault-host-time/cabinet-host-time/
  strongbox-host-time name the absence of a log-only mode.
  --selector-band further currency units
  (20tremissis/20sceat/20daric/20siglos/20cistophorus/20victoriatus/20quinarius/20semissis/20siliqua/20miliaresion/20histamenon/20aspron/20basilicon/20stavraton/20tornese/20gigliato/20carlino/20augustalis/20genovino/20zecchino/20scudo/20doppia/20pistole/20napoleon/20marengo/20vreneli/20krugerrand/20britannia/20libertad/20onza/20condor/20talents/20shekels/20staters/20drachmas/20gerahs)
  and a decimal with such a unit
  (20.5tremissis/20.5daric/20.5gerahs) name their fix.
  Unrelated slips keep the stock message (--bogus,
  --zora/--kelp suggestions, --format yaml, --mode
  preserve, --stab-host-time ignore/tolerate,
  --selector-band inf/twenty).
- Config TOML slips at the same level: the absent
  settings above at both levels (shared
  _absent_setting_hint), the enum slips above (gasp
  included for append-and-glue, rinse-instructions,
  and plait-instructions), and quoted
  selector_band units/spellings as on the CLI.
- Outline JSON slips: the ticker fields at top
  level, item level, and beside x/y/onCurve at vertex
  level; kind words slerf myro samo wen sloth michi
  bome billy mini aixbt vvaifu alch (type field,
  array vertex, and the onCurve string value); and
  string coordinates with the units/spellings above.
  Codes stay TH070.
- Performance, result unchanged: outline_input
  _vertex_detail is memoized for a vertex holding
  exactly x/y/onCurve with plain scalar values
  through a bounded cache, keyed by each value's
  type as well as the value (1, True, and 1.0 draw
  different messages; a float is keyed by its repr
  so -0.0 and 0.0 stay apart); it is a pure
  function, the same mistyped vertex repeats across
  glyphs, contours, and loads, and the unit-
  alternation regex and kind-word scan are the
  expensive parts.  Any other vertex shape keeps
  the plain computation.  Equivalence with the
  pre-compiler175 algorithm was measured against a
  saved copy of the old function (618 cases, plus
  160 new-field/kind cases against the uncached
  computation; mismatches 0) and is pinned below by
  expected spellings and by cached-vs-uncached
  agreement over generated vertices; measured
  values are in the compiler175 system-D report,
  this suite pins behavior, not timings.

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
    """--slerf --myro --samo --wen --sloth --michi --bome --billy --mini --aixbt --vvaifu --alch --cookie --eliza --sekoia --nos --geod --dimo --peaq --degen --lisk --puffer --rseth --swell --sweth --karak --babylon --bbn --lombard --lbtc --solv --orderly --bluefin --perp --gns --kwenta --synthetix --rabbitx --ssv --diva --obol --swise --mpl --centrifuge --goldfinch --gfi --truefi --tru --polytrade --hifi --propy --landshare --clearpool --cpool --pixels --pixel --bigtime --xpla --wemix --myria --uos --ghst --pyr --sidus --atlas --polis --aurory --aury --genopets --gene --walken --wlkn --sweat --looks --x2y2 --sudoswap --sudo --bend --nftfi --paraspace""".split())
UNITS = tuple(
    """tremissis sceat daric siglos cistophorus victoriatus quinarius semissis siliqua miliaresion histamenon aspron basilicon stavraton tornese gigliato carlino augustalis genovino zecchino scudo doppia pistole napoleon marengo vreneli krugerrand britannia libertad onza condor talents shekels staters drachmas gerahs""".split())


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
            (["--slerf"], 'no currency selection'),
            (["--paraspace"], 'no currency selection'),
            (["--cookie"], 'no currency selection'),
            (["--centrifuge"], 'no currency selection'),
            (['--profile', 'hatching-font'], "did you mean 'standalone'?"),
            (['--profile', 'recast-existing'], "did you mean 'modify'?"),
            (['--profile', 'predicted-mode'], "did you mean 'auto'?"),
            (['--profile', 'cuddle-font'], 'there is no cuddle-font profile'),
            (['--profile', 'smooch-font'], 'there is no smooch-font profile'),
            (['--format', 'broadsheet-report'], "did you mean 'text'?"),
            (['--format', 'tubbed-json'], "did you mean 'json'?"),
            (['--format', 'vatted-json'], "did you mean 'json'?"),
            (['--format', 'daypack-json'], 'there is no daypack-json format'),
            (['--format', 'carryall-json'], 'there is no carryall-json format'),
            (['--mode', 'append-and-glue'], "did you mean 'keep-append'?"),
            (['--mode', 'rinse-instructions'], "did you mean 'replace'?"),
            (['--mode', 'plait-instructions'], 'plait-instructions does not pick'),
            (['--mode', 'hem-instructions'], 'hem-instructions does not pick'),
            (['--stab-host-time', 'boycott-host-time'], "did you mean 'forbid'?"),
            (['--stab-host-time', 'dolly-host-time'], "did you mean 'relocate'?"),
            (['--stab-host-time', 'vault-host-time'], 'there is no log-only mode'),
        ]
        cli_cases += [(["--selector-band", f"20{u}"], f"not {u}")
                      for u in UNITS]
        cli_cases += [(["--selector-band", f"20.5{u}"],
                       "whole number of funits, without a unit")
                      for u in ("tremissis", "daric", "gerahs")]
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
                      for w in ("hatching-font", "budding-font", "blossoming-font"))
              and all(enum_hints.get(("--profile", w))
                      == "modify"
                      for w in ("recast-existing", "remake-existing", "rebuild-existing"))
              and all(enum_hints.get(("--profile", w))
                      == "auto"
                      for w in ("predicted-mode", "forecast-mode", "foretold-mode"))
              and all(enum_hints.get(("--format", w))
                      == "text"
                      for w in ("broadsheet-report", "tabloid-report", "notebook-report"))
              and all(enum_hints.get(("--format", w))
                      == "json"
                      for w in ("tubbed-json", "potted-json", "vatted-json"))
              and all(enum_hints.get(("--mode", w))
                      == "keep-append"
                      for w in ("append-and-glue", "append-and-paste", "append-and-screw"))
              and all(enum_hints.get(("--mode", w))
                      == "replace"
                      for w in ("rinse-instructions", "sponge-instructions", "hose-instructions"))
              and all(enum_hints.get(("--stab-host-time", w))
                      == "forbid"
                      for w in ("boycott-host-time", "spurn-host-time", "snub-host-time"))
              and all(enum_hints.get(("--stab-host-time", w))
                      == "relocate"
                      for w in ("dolly-host-time", "trolley-host-time", "wagon-host-time"))
              and len(enum_hints) == 679)

        # Stock messages stay stock.
        for args, want in (
                (["--bogus"], "unrecognized arguments: --bogus"),
                (["--zora"],
                 "unrecognized arguments: --zora "
                 "(did you mean --format?)"),
                (["--kelp"],
                 "unrecognized arguments: --kelp "
                 "(did you mean --help?)"),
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
                ('profile = "hatching-font"\n',
                 "'standalone'"),
                ('profile = "recast-existing"\n',
                 "'modify'"),
                ('profile = "predicted-mode"\n',
                 "did you mean 'auto'?"),
                ('profile = "cuddle-font"\n',
                 "there is no 'cuddle-font' profile"),
                ('format = "broadsheet-report"\n',
                 "did you mean 'text'?"),
                ('format = "tubbed-json"\n',
                 "did you mean 'json'?"),
                ('format = "daypack-json"\n',
                 "no daypack-json format"),
                ('format = "carryall-json"\n',
                 "no carryall-json format"),
                ('[modify]\nmode = "append-and-glue"\n',
                 "did you mean 'keep-append'?"),
                ('[modify.components]\ngasp = "append-and-glue"\n',
                 "gasp supports only"),
                ('[modify]\nmode = "rinse-instructions"\n',
                 "did you mean 'replace'?"),
                ('[modify.components]\ngasp = "rinse-instructions"\n',
                 "gasp supports only"),
                ('[modify]\nmode = "plait-instructions"\n',
                 "'plait-instructions' does not pick"),
                ('[modify.components]\ngasp = "plait-instructions"\n',
                 "gasp supports only"),
                ('[modify]\nstab_host_time = "boycott-host-time"\n',
                 "did you mean 'forbid'?"),
                ('[modify]\nstab_host_time = "dolly-host-time"\n',
                 "'relocate'"),
                ('[modify]\nstab_host_time = "vault-host-time"\n',
                 "no log-only mode"),):
            check(f"config enum {text.strip()!r}",
                  want in cfg_error(text), cfg_error(text))
        for value, want in (
                [(f"20{u}", f"not {u}") for u in UNITS]
                + [(f"20.5{u}", "whole number, without a unit")
                   for u in ("tremissis", "daric", "gerahs")]):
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
        for word in ('slerf', 'myro', 'samo', 'wen', 'sloth', 'michi', 'bome', 'billy', 'mini', 'aixbt', 'vvaifu', 'alch'):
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
                   for u in ("tremissis", "daric", "gerahs")]):
            doc = copy.deepcopy(base)
            doc["glyphs"]["H"]["contours"][0][0]["x"] = value
            code, msg = outline_error(doc)
            if code != "TH070" or want not in msg:
                check(f"outline coord {value!r}", False, msg)
        check("outline string-coordinate hints", True)
        code, msg = outline_error({**base, "bogus": 1})
        check("outline bogus plain",
              code == "TH070" and "unexpected: 'bogus'" in msg)

        # --- _vertex_detail equivalence --------------------
        # Expected outcomes are the pre-compiler175
        # algorithm's (measured against a saved copy of
        # the old function; see the report).
        def outcome(fn, p):
            try:
                return (True, fn(dict(p)))
            except Exception as e:
                return (type(e).__name__, str(e))

        expected = [
            ({"x": 0, "y": 0, "onCurve": True},
             (True, None)),
            ({"x": "20tremissis", "y": 0, "onCurve": True},
             (True, "x must be an integer, got str "
                    "'20tremissis'; coordinates are whole "
                    "funits, not tremissis")),
            ({"x": 0, "y": 0, "onCurve": "slerf"},
             (True, "onCurve must be a boolean, got str "
                    "'slerf'; 'slerf' does not say whether "
                    "the point is on the curve -- write "
                    "true or false")),
            ({"x": True, "y": 0, "onCurve": True},
             (True, "x must be an integer, got bool True; "
                    "true/false is not a coordinate")),
            ({"x": 1.0, "y": 0, "onCurve": True},
             (True, "x must be an integer, got float 1.0; "
                    "write 1 without a decimal point")),
            ({"x": -0.0, "y": 0, "onCurve": True},
             (True, "x must be an integer, got float -0.0; "
                    "write 0 without a decimal point")),
            ({"x": 0, "y": 0, "onCurve": 1},
             (True, "onCurve must be a boolean, got int 1; "
                    "write true")),
            ({"x": 0, "y": 0, "onCurve": True, "bogus": 1},
             (True, "fields are ['bogus', 'onCurve', 'x', "
                    "'y']; unexpected: 'bogus'; a vertex "
                    "holds only x, y, and onCurve -- remove "
                    "the extra field(s)")),
            ({"x": 0, "y": 0},
             (True, "fields are ['x', 'y']; "
                    "missing: onCurve")),
        ]
        for p, want in expected:
            # Twice: the second call is the cached one
            # where the vertex shape is cacheable.
            if outcome(outline_input._vertex_detail, p) != want or \
                    outcome(outline_input._vertex_detail,
                            p) != want:
                check(f"vertex-detail {p}", False,
                      outcome(outline_input._vertex_detail, p))
        check("vertex-detail expected spellings", True)
        rng = random.Random(175)
        vals = [0, 1, -1, 100, 32767, -32768, True, False,
                None, 0.0, -0.0, 1.0, 0.5, -2.5,
                float("inf"), float("-inf"), float("nan"),
                "20obols", "20.5obols", "100", "true",
                "false", "yes", "popcat", "corner", "bogus",
                "", "zero", "0x10", "+5", ".5", "20px",
                "1_000", " 42 ", 2 ** 70, -(2 ** 70),
                "x" * 200, [0, 0], {"a": 1}, (1, 2)]
        cases = [{"x": rng.choice(vals),
                  "y": rng.choice(vals),
                  "onCurve": rng.choice(vals)}
                 for _ in range(600)]

        class MyStr(str):
            pass

        class MyInt(int):
            pass

        cases += [
            {"x": 1, "y": 0, "onCurve": 1},
            {"x": True, "y": 0, "onCurve": True},
            {"x": 1.0, "y": 0, "onCurve": True},
            {"x": -0.0, "y": 0, "onCurve": True},
            {"x": 0.0, "y": 0, "onCurve": True},
            {"x": float("nan"), "y": 0, "onCurve": True},
            {"x": 0, "y": 0, "onCurve": 0},
            {"x": 0, "y": 0, "onCurve": 0.0},
            {"x": 0, "y": 0, "onCurve": -0.0},
            {"x": 2 ** 70, "y": 0, "onCurve": True},
            {"x": "y" * 500, "y": 0, "onCurve": True},
            {"x": [0], "y": 0, "onCurve": True},
            {"x": 0, "y": 0},
            {"x": 0, "y": 0, "onCurve": True, "bogus": 1},
            {"x": 0, "y": 0, "onCurve": True, "popcat": 1},
            {"x": MyStr("20obols"), "y": 0, "onCurve": True},
            {"x": MyInt(5), "y": 0, "onCurve": True},
            {"x": 0, "y": 0, "onCurve": MyStr("popcat")},
        ]
        mismatches = 0
        for p in cases:
            if outcome(outline_input._vertex_detail, p) \
                    != outcome(
                        outline_input._vertex_detail_uncached,
                        p) \
                    or outcome(outline_input._vertex_detail,
                               p) \
                    != outcome(
                        outline_input._vertex_detail_uncached,
                        p):
                mismatches += 1
        check(f"vertex-detail equivalence {len(cases)} cases",
              mismatches == 0 and len(cases) == 618,
              f"mismatches={mismatches}")
        mismatches = 0
        for field in fields:
            for p in ({"x": 0, "y": 0, "onCurve": True,
                       field: True},
                      {"x": 0, "y": 0, "onCurve": field}):
                if outcome(outline_input._vertex_detail, p) \
                        != outcome(
                            outline_input
                            ._vertex_detail_uncached, p):
                    mismatches += 1
        check("vertex-detail new-field/kind 160 cases",
              mismatches == 0, f"mismatches={mismatches}")
        check("vertex-detail cache bounded",
              outline_input._vertex_detail_cached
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
    print(f"test_compiler175_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
