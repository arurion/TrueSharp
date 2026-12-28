#!/usr/bin/env python3
"""compiler156 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- CLI argument slips beyond compiler155 name the fix or the
  concrete absence: further OpenType script tags (--adlm/
  --aghb/--ahom/--armi/--avst/--bali/--bamu/--bass/--batk/
  --bhks/--brah/--brai/--bugi/--buhd/--cakm/--cans/--cari/
  --cham/--chrs/--copt/--cpmn/--cprt/--diak/--dogr/--dsrt/
  --dupl/--egyp/--elba/--elym/--glag/--gong (was --config)/
  --gonm/--goth/--gran/--hano/--hatr), further feature tags
  (--c2pc/--falt (was --format)/--hkna/--lfbd/--ltra/--ltrm/
  --mset/--opbd/--ornm (was --format)/--pcap/--rkrf/--rtbd/
  --ruby/--swsh/--tnam/--vkna), CSS text-layout properties
  (--line-clamp/--text-wrap/--text-wrap-mode/
  --text-wrap-style/--text-size-adjust/--text-autospace/
  --text-box/--text-box-trim/--text-box-edge/--text-emphasis/
  --ruby-align/--text-spacing/--text-underline-offset),
  Unicode-block coverage words (--letterlike-symbols/
  --number-forms/--miscellaneous-symbols/
  --miscellaneous-technical/--control-pictures/
  --enclosed-alphanumerics/--box-drawing/--block-elements/
  --geometric-shapes/--braille-patterns), and custom
  variation axes (--FILL/--ROND/--BNCE/--INFM/--SPAC).
  Enum slips: --profile author-font/design-font/draw-font/
  build-new-font/make-new-font -> standalone, update-font/
  upgrade-font/retouch-font/revise-font/hint-existing-font
  -> modify, infer-font/smart-font -> auto, proof/preview/
  validate/check-font name the distinction; --format
  human-text/diagnostic-text -> text, machine-json/
  diagnostic-json -> json, stream-json/preview/proof name
  the distinction; --mode append-to-font -> keep-append,
  substitute-instructions/overwrite-mode -> replace,
  lock/freeze name both modes; --stab-host-time
  ban-coexistence/block-coexistence/prohibit-coexistence
  -> forbid, displace-host-time/evict-host-time ->
  relocate, alert/notify/warn-only name the absence of a
  warn-only mode.  --selector-band spelled-out and further
  data/ratio/length/area/volume/temperature/electrical/
  mass/time/angle units (20ebit/20permille/20fermi/
  20fahrenheit/20ohm/20tonne/20radian/20degree/
  20kilogram/20microsecond/20arcminute/20steradian) and a
  decimal with such a unit (20.5ebit/20.5fermi/20.5ohm)
  name their fix.  Unrelated slips keep the stock message
  (--bogus, --format yaml, --mode preserve,
  --stab-host-time ignore/tolerate, --selector-band
  inf/twenty).
- Config TOML slips at the same level: the absent
  settings above at both levels (shared
  _absent_setting_hint; FILL by its normalized key fill;
  falt/ornm were mis-suggested as 'format'), the enum
  slips above (gasp included for append-to-font,
  substitute-instructions, overwrite-mode, and
  lock/freeze), and quoted selector_band units/spellings
  as on the CLI.
- Outline JSON slips: the script-tag/feature-tag/CSS
  (camelCase)/coverage (camelCase)/axis (both cases)
  fields at top level, item level, and beside x/y/onCurve
  at vertex level (item-level fill keeps its older
  presentation-fields hint); kind words adlm/gong/falt/
  rkrf/ruby/rond/bnce/boxdrawing/braillepatterns/
  lineclamp/textwrap/textspacing (type field, array
  vertex, and the onCurve string value); and string
  coordinates with the units/spellings above.  Codes stay
  TH070.
- Performance, result unchanged: _reference_counts caches
  each multi-category sequence's sorted dedup (the same
  sequence repeats across thousands of orphan-reference
  chunks; the cache is capped at 128 sequences and then
  dropped, so all-distinct sequences return to the
  uncached derivation).  Equivalence with the
  pre-compiler156 algorithm is pinned below (random
  references, odd categories types included, category
  insertion order included); measured values are in the
  compiler156 system-D report, this suite pins behavior,
  not timings.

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
    "--adlm", "--aghb", "--ahom", "--armi", "--avst",
    "--bali", "--bamu", "--bass", "--batk", "--bhks",
    "--brah", "--brai", "--bugi", "--buhd", "--cakm",
    "--cans", "--cari", "--cham", "--chrs", "--copt",
    "--cpmn", "--cprt", "--diak", "--dogr", "--dsrt",
    "--dupl", "--egyp", "--elba", "--elym", "--glag",
    "--gong", "--gonm", "--goth", "--gran", "--hano",
    "--hatr",
    "--c2pc", "--falt", "--hkna", "--lfbd", "--ltra",
    "--ltrm", "--mset", "--opbd", "--ornm", "--pcap",
    "--rkrf", "--rtbd", "--ruby", "--swsh", "--tnam",
    "--vkna",
    "--line-clamp", "--text-wrap", "--text-wrap-mode",
    "--text-wrap-style", "--text-size-adjust",
    "--text-autospace", "--text-box", "--text-box-trim",
    "--text-box-edge", "--text-emphasis", "--ruby-align",
    "--text-spacing", "--text-underline-offset",
    "--letterlike-symbols", "--number-forms",
    "--miscellaneous-symbols",
    "--miscellaneous-technical", "--control-pictures",
    "--enclosed-alphanumerics", "--box-drawing",
    "--block-elements", "--geometric-shapes",
    "--braille-patterns",
    "--FILL", "--ROND", "--BNCE", "--INFM", "--SPAC")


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
            (["--adlm"], "script tags are not selected",
             None),
            (["--gong"], "script tags are not selected",
             "did you mean --config?"),
            (["--falt"], "feature tags are not enabled",
             "did you mean --format?"),
            (["--ornm"], "feature tags are not enabled",
             "did you mean --format?"),
            (["--rkrf"], "feature tags are not enabled",
             None),
            (["--line-clamp"], "CSS text-layout properties",
             None),
            (["--text-wrap"], "does not lay out text",
             None),
            (["--box-drawing"], "no coverage selection",
             None),
            (["--braille-patterns"],
             "no coverage selection", None),
            (["--FILL"], "variation axes are not selected",
             None),
            (["--profile", "author-font"],
             "did you mean 'standalone'?", None),
            (["--profile", "hint-existing-font"],
             "did you mean 'modify'?", None),
            (["--profile", "infer-font"],
             "did you mean 'auto'?", None),
            (["--profile", "proof"],
             "there is no proof profile", None),
            (["--profile", "check-font"],
             "there is no check-font profile", None),
            (["--format", "human-text"],
             "did you mean 'text'?", None),
            (["--format", "machine-json"],
             "did you mean 'json'?", None),
            (["--format", "stream-json"],
             "there is no stream-json format", None),
            (["--format", "preview"],
             "preview is not a diagnostic format", None),
            (["--mode", "append-to-font"],
             "did you mean 'keep-append'?", None),
            (["--mode", "substitute-instructions"],
             "did you mean 'replace'?", None),
            (["--mode", "lock"],
             "lock does not pick a mode", None),
            (["--stab-host-time", "ban-coexistence"],
             "did you mean 'forbid'?", None),
            (["--stab-host-time", "displace-host-time"],
             "did you mean 'relocate'?", None),
            (["--stab-host-time", "warn-only"],
             "there is no warn-only mode", None),
            (["--selector-band", "20ebit"], "not ebit",
             None),
            (["--selector-band", "20permille"],
             "not permille", None),
            (["--selector-band", "20fermi"], "not fermi",
             None),
            (["--selector-band", "20fahrenheit"],
             "not fahrenheit", None),
            (["--selector-band", "20ohm"], "not ohm", None),
            (["--selector-band", "20tonne"], "not tonne",
             None),
            (["--selector-band", "20radian"], "not radian",
             None),
            (["--selector-band", "20degree"], "not degree",
             None),
            (["--selector-band", "20kilogram"],
             "not kilogram", None),
            (["--selector-band", "20microsecond"],
             "not microsecond", None),
            (["--selector-band", "20arcminute"],
             "not arcminute", None),
            (["--selector-band", "20steradian"],
             "not steradian", None),
            (["--selector-band", "20.5ebit"],
             "whole number of funits, without a unit",
             None),
            (["--selector-band", "20.5fermi"],
             "whole number of funits, without a unit",
             None),
            (["--selector-band", "20.5ohm"],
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
              and len(hints) == 1205)
        enum_hints = truesharp._enum_value_hints()
        check("enum hints present",
              all(enum_hints.get(("--profile", w))
                  == "standalone"
                  for w in ("author-font", "design-font",
                            "draw-font", "build-new-font",
                            "make-new-font"))
              and all(enum_hints.get(("--profile", w))
                      == "modify"
                      for w in ("update-font",
                                "upgrade-font",
                                "retouch-font",
                                "revise-font",
                                "hint-existing-font"))
              and all(enum_hints.get(("--profile", w))
                      == "auto"
                      for w in ("infer-font",
                                "smart-font"))
              and enum_hints.get(
                  ("--mode", "append-to-font"))
              == "keep-append"
              and all(enum_hints.get(("--mode", w))
                      == "replace"
                      for w in ("substitute-instructions",
                                "overwrite-mode"))
              and all(enum_hints.get(
                          ("--stab-host-time", w))
                      == "forbid"
                      for w in ("ban-coexistence",
                                "block-coexistence",
                                "prohibit-coexistence"))
              and all(enum_hints.get(
                          ("--stab-host-time", w))
                      == "relocate"
                      for w in ("displace-host-time",
                                "evict-host-time")))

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
              len(cli_config._absent_setting_hints()) == 1094)
        # The FILL axis tag in its own case.
        check("config FILL case",
              "no fill setting" in cfg_error("FILL = true\n"))
        for text, want in (
                ('profile = "author-font"\n',
                 "'standalone'"),
                ('profile = "hint-existing-font"\n',
                 "'modify'"),
                ('profile = "infer-font"\n',
                 "did you mean 'auto'?"),
                ('profile = "proof"\n',
                 "there is no 'proof' profile"),
                ('format = "human-text"\n',
                 "did you mean 'text'?"),
                ('format = "machine-json"\n',
                 "did you mean 'json'?"),
                ('format = "stream-json"\n',
                 "no stream-json format"),
                ('format = "preview"\n',
                 "not a diagnostic format"),
                ('[modify]\nmode = "append-to-font"\n',
                 "did you mean 'keep-append'?"),
                ('[modify.components]\n'
                 'gasp = "append-to-font"\n',
                 "gasp supports only"),
                ('[modify]\n'
                 'mode = "substitute-instructions"\n',
                 "did you mean 'replace'?"),
                ('[modify.components]\n'
                 'gasp = "substitute-instructions"\n',
                 "gasp supports only"),
                ('[modify]\nmode = "lock"\n',
                 "'lock' does not pick"),
                ('[modify.components]\ngasp = "lock"\n',
                 "gasp supports only"),
                ('[modify]\n'
                 'stab_host_time = "ban-coexistence"\n',
                 "did you mean 'forbid'?"),
                ('[modify]\n'
                 'stab_host_time = "displace-host-time"\n',
                 "'relocate'"),
                ('[modify]\nstab_host_time = "warn-only"\n',
                 "no warn-only mode")):
            check(f"config enum {text.strip()!r}",
                  want in cfg_error(text), cfg_error(text))
        # The mis-suggestions the new branches replace.
        check("config falt not format",
              "did you mean 'format'" not in
              cfg_error("falt = true\n"))
        check("config ornm not format",
              "did you mean 'format'" not in
              cfg_error("ornm = true\n"))
        for value, want in (
                ("20ebit", "not ebit"),
                ("20permille", "not permille"),
                ("20fermi", "not fermi"),
                ("20fahrenheit", "not fahrenheit"),
                ("20ohm", "not ohm"),
                ("20tonne", "not tonne"),
                ("20radian", "not radian"),
                ("20degree", "not degree"),
                ("20kilogram", "not kilogram"),
                ("20microsecond", "not microsecond"),
                ("20arcminute", "not arcminute"),
                ("20steradian", "not steradian"),
                ("20.5ebit",
                 "whole number, without a unit"),
                ("20.5fermi",
                 "whole number, without a unit"),
                ("20.5ohm",
                 "whole number, without a unit")):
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
            "adlm", "aghb", "ahom", "armi", "avst", "bali",
            "bamu", "bass", "batk", "bhks", "brah", "brai",
            "bugi", "buhd", "cakm", "cans", "cari", "cham",
            "chrs", "copt", "cpmn", "cprt", "diak", "dogr",
            "dsrt", "dupl", "egyp", "elba", "elym", "glag",
            "gong", "gonm", "goth", "gran", "hano", "hatr",
            "c2pc", "falt", "hkna", "lfbd", "ltra", "ltrm",
            "mset", "opbd", "ornm", "pcap", "rkrf", "rtbd",
            "ruby", "swsh", "tnam", "vkna",
            "lineClamp", "textWrap", "textWrapMode",
            "textWrapStyle", "textSizeAdjust",
            "textAutospace", "textBox", "textBoxTrim",
            "textBoxEdge", "textEmphasis", "rubyAlign",
            "textSpacing", "textUnderlineOffset",
            "letterlikeSymbols", "numberForms",
            "miscellaneousSymbols",
            "miscellaneousTechnical", "controlPictures",
            "enclosedAlphanumerics", "boxDrawing",
            "blockElements", "geometricShapes",
            "braillePatterns",
            "FILL", "ROND", "BNCE", "INFM", "SPAC",
            "fill", "rond", "bnce", "infm", "spac")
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
            # Item-level fill keeps its older
            # presentation-fields hint.
            want = ("presentation fields"
                    if field == "fill"
                    else "layout/CSS/variation")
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
        for word in ("adlm", "gong", "falt", "rkrf",
                     "ruby", "rond", "bnce", "boxdrawing",
                     "braillepatterns", "lineclamp",
                     "textwrap", "textspacing"):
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
                ("20ebit", "not ebit"),
                ("20permille", "not permille"),
                ("20fermi", "not fermi"),
                ("20fahrenheit", "not fahrenheit"),
                ("20ohm", "not ohm"),
                ("20tonne", "not tonne"),
                ("20radian", "not radian"),
                ("20degree", "not degree"),
                ("20kilogram", "not kilogram"),
                ("20microsecond", "not microsecond"),
                ("20arcminute", "not arcminute"),
                ("20steradian", "not steradian"),
                ("20.5ebit",
                 "whole funits, without a unit"),
                ("20.5fermi",
                 "whole funits, without a unit"),
                ("20.5ohm",
                 "whole funits, without a unit")):
            doc = copy.deepcopy(base)
            doc["glyphs"]["H"]["contours"][0][0]["x"] = value
            code, msg = outline_error(doc)
            if code != "TH070" or want not in msg:
                check(f"outline coord {value!r}", False, msg)
        check("outline string-coordinate hints", True)
        code, msg = outline_error({**base, "bogus": 1})
        check("outline bogus plain",
              code == "TH070" and "unexpected: 'bogus'" in msg)

        # --- _reference_counts equivalence ------------------
        # Reference: the pre-compiler156 algorithm (the
        # sorted dedup re-derived per chunk), including
        # category insertion order.
        def reference(references, target_gids):
            removable = [r["gid"] for r in references
                         if r.get("removable")]
            categories = {}
            for r in references:
                cats = r.get("categories") or []
                if type(cats) not in (list, tuple) \
                        or len(cats) > 1:
                    cats = sorted(set(cats))
                for cat in cats:
                    categories[cat] = \
                        categories.get(cat, 0) + 1
            paste = sorted(
                set(target_gids or []) | set(removable)) \
                if removable else []
            return {
                "glyph_reference_count": sum(
                    1 for r in references
                    if r.get("kind") == "glyph"),
                "removable_reference_count": len(removable),
                "not_removable_reference_count":
                    len(references) - len(removable),
                "categories": categories,
                "pasteable_glyph_count": len(paste),
            }

        rng = random.Random(156)
        pool = ["cvt", "fdef", "fpgm", "storage",
                "unprovable"]
        mismatches = 0
        cases = 0
        for _ in range(500):
            references = []
            for _i in range(rng.randrange(0, 40)):
                cats = [rng.choice(pool)
                        for _j in range(rng.randrange(0, 5))]
                form = rng.randrange(8)
                if form == 1:
                    cats = tuple(cats)
                elif form == 2:
                    cats = set(cats)
                elif form == 3:
                    cats = "".join(c[0] for c in cats)
                elif form == 4:
                    cats = None
                elif form == 5:
                    cats = {c: 1 for c in cats}
                entry = {
                    "kind": rng.choice(
                        ["glyph", "prep", "fpgm"]),
                    "removable": rng.random() < 0.5,
                    "gid": rng.randrange(20),
                }
                if form != 6:
                    entry["categories"] = cats
                references.append(entry)
            targets = rng.choice([None, [], [1, 2, 2, 7]])
            cases += 1
            shipped = truesharp._reference_counts(
                references, targets)
            expected = reference(references, targets)
            if shipped != expected or \
                    list(shipped["categories"]) != \
                    list(expected["categories"]):
                mismatches += 1
        # Past the 128-sequence cache cap: all-distinct
        # sequences, then a repeat of an early one.
        references = [
            {"kind": "glyph", "removable": i % 2 == 0,
             "gid": i,
             "categories": [f"c{i}", f"d{i}", f"e{i}"]}
            for i in range(300)]
        references.append(
            {"kind": "glyph", "removable": True, "gid": 1,
             "categories": ["c0", "d0", "e0"]})
        cases += 1
        shipped = truesharp._reference_counts(
            references, [1, 2])
        expected = reference(references, [1, 2])
        if shipped != expected or \
                list(shipped["categories"]) != \
                list(expected["categories"]):
            mismatches += 1
        check(f"reference-counts equivalence {cases} cases",
              mismatches == 0 and cases == 501,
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
    print(f"test_compiler156_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
