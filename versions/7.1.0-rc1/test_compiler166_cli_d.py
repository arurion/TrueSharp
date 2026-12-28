#!/usr/bin/env python3
"""compiler166 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- CLI argument slips beyond compiler165 name the fix or the
  concrete absence: locale-code words
  --en-us --en-gb --ja-jp --ko-kr --zh-cn --zh-tw --ar-eg --ar-sa --ur-pk --fa-ir --hi-in --bn-in --ta-in --te-in --kn-in --ml-in --gu-in --pa-in --mr-in --my-mm --km-kh --th-th --vi-vn --id-id --ms-my --es-es --es-mx --it-it --pt-pt --pt-br --nl-nl --ru-ru --uk-ua --bg-bg --sr-rs --hr-hr --sl-si --cs-cz --sk-sk --hu-hu --tr-tr --am-et --so-so --ha-ng --yo-ng --ig-ng --sw-ke --zu-za --xh-za --af-za --eu-es --ca-es --gl-es --cy-gb --ga-ie --is-is --et-ee --lv-lv --lt-lt --fi-fi --sv-se --da-dk --nb-no --nn-no --fo-fo --mt-mt --sq-al --kk-kz --ky-kg --tg-tj --uz-uz --tk-tm --az-az --tt-ru --fil-ph --el-gr --pl-pl --ro-ro --de-de --fr-fr.
  Enum slips: --profile initial-font/newborn-font/
  seed-font -> standalone, overhaul-existing/
  retool-existing/renovate-existing -> modify,
  inferred-mode/deduced-mode/detected-mode -> auto,
  look-font/watch-font/observe-font/preview-font name the
  distinction; --format paragraph-report/document-report/
  story-report -> text, nested-json/field-json/
  schema-json -> json, sequence-json/frame-json/
  segment-json name the absence of that framing; --mode
  append-and-preserve/preserve-then-append/
  guard-and-append -> keep-append,
  swap-out-instructions/exchange-instructions/
  eject-instructions -> replace,
  link-instructions/connect-instructions/
  attach-instructions/bind-instructions name both
  modes; --stab-host-time deny-host-time/
  decline-host-time/shun-host-time -> forbid,
  convey-host-time/deliver-host-time/
  dispatch-host-time -> relocate, track-host-time/
  observe-host-time/watch-host-time name the absence
  of a log-only mode.
  --selector-band further coin, mass, and length units
  (20guilder/20peseta/20lira/20tetradrachm/20aureus/20sestertius/20quadrans/20dupondius/20follis/20hyperpyron/20asper/20akce/20piastre/20sequin/20doubloon/20escudo/20ruble/20kopek/20groschen/20kreuzer/20heller/20pfennig/20farthing/20guinea/20shilling/20sovereign/20mithqal/20dirham/20dinar/20qirat/20ratl/20farsakh/20klafter/20toise/20vara/20legua)
  and a decimal with such a unit
  (20.5guilder/20.5sovereign/20.5legua) name their fix.
  Unrelated slips keep the stock message (--bogus,
  --format yaml, --mode preserve, --stab-host-time
  ignore/tolerate, --selector-band inf/twenty).
- Config TOML slips at the same level: the absent
  settings above at both levels (shared
  _absent_setting_hint), the enum slips above (gasp
  included for append-and-preserve, swap-out-
  instructions, and link-instructions), and quoted
  selector_band units/spellings as on the CLI.
- Outline JSON slips: the locale-code fields at top
  level, item level, and beside x/y/onCurve at vertex
  level; kind words en-us ja-jp ko-kr zh-cn ar-eg hi-in bn-in ta-in th-th vi-vn id-id fr-fr
  (type field, array vertex, and the onCurve string
  value); and string coordinates with the
  units/spellings above.  Codes stay TH070.
- Performance, result unchanged: _glyph_name_suggestions
  facts() rides the items tuple, the counter, and the
  distinct-character count flat in the facts tuple,
  score() reads the shorter length and the total once
  instead of a min() call and a sum per bound, and the
  candidate scan indexes the missing facts by position
  and hoists the extra facts out of the inner loop;
  the counts, bounds, scores, thresholds, and
  suggestions are unchanged.
  Equivalence with the pre-compiler166 algorithm is
  pinned below (random ignored/missing lists with
  duplicates, empty and separator-only names, digits
  including non-ASCII digits, separators,
  casefold-expanding names, repeated characters, and
  non-ASCII names, plus boundary, tie, digit-only,
  and large-list cases); measured values are in the
  compiler166 system-D report, this suite pins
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
import re
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
DEJAVU = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
RESULTS = []

NEW_FLAGS = tuple(
    """--en-us --en-gb --ja-jp --ko-kr --zh-cn --zh-tw --ar-eg --ar-sa --ur-pk --fa-ir --hi-in --bn-in --ta-in --te-in --kn-in --ml-in --gu-in --pa-in --mr-in --my-mm --km-kh --th-th --vi-vn --id-id --ms-my --es-es --es-mx --it-it --pt-pt --pt-br --nl-nl --ru-ru --uk-ua --bg-bg --sr-rs --hr-hr --sl-si --cs-cz --sk-sk --hu-hu --tr-tr --am-et --so-so --ha-ng --yo-ng --ig-ng --sw-ke --zu-za --xh-za --af-za --eu-es --ca-es --gl-es --cy-gb --ga-ie --is-is --et-ee --lv-lv --lt-lt --fi-fi --sv-se --da-dk --nb-no --nn-no --fo-fo --mt-mt --sq-al --kk-kz --ky-kg --tg-tj --uz-uz --tk-tm --az-az --tt-ru --fil-ph --el-gr --pl-pl --ro-ro --de-de --fr-fr""".split())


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
            (["--en-us"], 'no locale selection'),
            (["--ja-jp"], 'no locale selection'),
            (["--zh-cn"], 'no locale selection'),
            (["--hi-in"], 'no locale selection'),
            (["--es-es"], 'no locale selection'),
            (["--ru-ru"], 'no locale selection'),
            (["--fr-fr"], 'no locale selection'),
            (['--profile', 'initial-font'], "did you mean 'standalone'?"),
            (['--profile', 'overhaul-existing'], "did you mean 'modify'?"),
            (['--profile', 'inferred-mode'], "did you mean 'auto'?"),
            (['--profile', 'look-font'], 'there is no look-font profile'),
            (['--profile', 'preview-font'], 'there is no preview-font profile'),
            (['--format', 'paragraph-report'], "did you mean 'text'?"),
            (['--format', 'nested-json'], "did you mean 'json'?"),
            (['--format', 'schema-json'], "did you mean 'json'?"),
            (['--format', 'sequence-json'], 'there is no sequence-json format'),
            (['--format', 'segment-json'], 'there is no segment-json format'),
            (['--mode', 'append-and-preserve'], "did you mean 'keep-append'?"),
            (['--mode', 'swap-out-instructions'], "did you mean 'replace'?"),
            (['--mode', 'link-instructions'], 'link-instructions does not pick'),
            (['--mode', 'bind-instructions'], 'bind-instructions does not pick'),
            (['--stab-host-time', 'deny-host-time'], "did you mean 'forbid'?"),
            (['--stab-host-time', 'convey-host-time'], "did you mean 'relocate'?"),
            (['--stab-host-time', 'track-host-time'], 'there is no log-only mode'),
            (["--selector-band", "20guilder"], "not guilder"),
            (["--selector-band", "20peseta"], "not peseta"),
            (["--selector-band", "20lira"], "not lira"),
            (["--selector-band", "20tetradrachm"], "not tetradrachm"),
            (["--selector-band", "20aureus"], "not aureus"),
            (["--selector-band", "20sestertius"], "not sestertius"),
            (["--selector-band", "20quadrans"], "not quadrans"),
            (["--selector-band", "20dupondius"], "not dupondius"),
            (["--selector-band", "20follis"], "not follis"),
            (["--selector-band", "20hyperpyron"], "not hyperpyron"),
            (["--selector-band", "20asper"], "not asper"),
            (["--selector-band", "20akce"], "not akce"),
            (["--selector-band", "20piastre"], "not piastre"),
            (["--selector-band", "20sequin"], "not sequin"),
            (["--selector-band", "20doubloon"], "not doubloon"),
            (["--selector-band", "20escudo"], "not escudo"),
            (["--selector-band", "20ruble"], "not ruble"),
            (["--selector-band", "20kopek"], "not kopek"),
            (["--selector-band", "20groschen"], "not groschen"),
            (["--selector-band", "20kreuzer"], "not kreuzer"),
            (["--selector-band", "20heller"], "not heller"),
            (["--selector-band", "20pfennig"], "not pfennig"),
            (["--selector-band", "20farthing"], "not farthing"),
            (["--selector-band", "20guinea"], "not guinea"),
            (["--selector-band", "20shilling"], "not shilling"),
            (["--selector-band", "20sovereign"], "not sovereign"),
            (["--selector-band", "20mithqal"], "not mithqal"),
            (["--selector-band", "20dirham"], "not dirham"),
            (["--selector-band", "20dinar"], "not dinar"),
            (["--selector-band", "20qirat"], "not qirat"),
            (["--selector-band", "20ratl"], "not ratl"),
            (["--selector-band", "20farsakh"], "not farsakh"),
            (["--selector-band", "20klafter"], "not klafter"),
            (["--selector-band", "20toise"], "not toise"),
            (["--selector-band", "20vara"], "not vara"),
            (["--selector-band", "20legua"], "not legua"),
            (["--selector-band", "20.5guilder"],
             "whole number of funits, without a unit"),
            (["--selector-band", "20.5sovereign"],
             "whole number of funits, without a unit"),
            (["--selector-band", "20.5legua"],
             "whole number of funits, without a unit"),
        ]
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
              and len(hints) == 1845)
        enum_hints = truesharp._enum_value_hints()
        check("enum hints present",
              all(enum_hints.get(("--profile", w))
                      == "standalone"
                      for w in ("initial-font", "newborn-font", "seed-font"))
              and all(enum_hints.get(("--profile", w))
                      == "modify"
                      for w in ("overhaul-existing", "retool-existing", "renovate-existing"))
              and all(enum_hints.get(("--profile", w))
                      == "auto"
                      for w in ("inferred-mode", "deduced-mode", "detected-mode"))
              and all(enum_hints.get(("--format", w))
                      == "text"
                      for w in ("paragraph-report", "document-report", "story-report"))
              and all(enum_hints.get(("--format", w))
                      == "json"
                      for w in ("nested-json", "field-json", "schema-json"))
              and all(enum_hints.get(("--mode", w))
                      == "keep-append"
                      for w in ("append-and-preserve", "preserve-then-append", "guard-and-append"))
              and all(enum_hints.get(("--mode", w))
                      == "replace"
                      for w in ("swap-out-instructions", "exchange-instructions", "eject-instructions"))
              and all(enum_hints.get(("--stab-host-time", w))
                      == "forbid"
                      for w in ("deny-host-time", "decline-host-time", "shun-host-time"))
              and all(enum_hints.get(("--stab-host-time", w))
                      == "relocate"
                      for w in ("convey-host-time", "deliver-host-time", "dispatch-host-time"))
              and len(enum_hints) == 436)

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
        for text, want in (
                ('profile = "initial-font"\n',
                 "'standalone'"),
                ('profile = "overhaul-existing"\n',
                 "'modify'"),
                ('profile = "inferred-mode"\n',
                 "did you mean 'auto'?"),
                ('profile = "look-font"\n',
                 "there is no 'look-font' profile"),
                ('format = "paragraph-report"\n',
                 "did you mean 'text'?"),
                ('format = "nested-json"\n',
                 "did you mean 'json'?"),
                ('format = "sequence-json"\n',
                 "no sequence-json format"),
                ('format = "segment-json"\n',
                 "no segment-json format"),
                ('[modify]\nmode = "append-and-preserve"\n',
                 "did you mean 'keep-append'?"),
                ('[modify.components]\ngasp = "append-and-preserve"\n',
                 "gasp supports only"),
                ('[modify]\nmode = "swap-out-instructions"\n',
                 "did you mean 'replace'?"),
                ('[modify.components]\ngasp = "swap-out-instructions"\n',
                 "gasp supports only"),
                ('[modify]\nmode = "link-instructions"\n',
                 "'link-instructions' does not pick"),
                ('[modify.components]\ngasp = "link-instructions"\n',
                 "gasp supports only"),
                ('[modify]\nstab_host_time = "deny-host-time"\n',
                 "did you mean 'forbid'?"),
                ('[modify]\nstab_host_time = "convey-host-time"\n',
                 "'relocate'"),
                ('[modify]\nstab_host_time = "track-host-time"\n',
                 "no log-only mode"),):
            check(f"config enum {text.strip()!r}",
                  want in cfg_error(text), cfg_error(text))
        for value, want in (
                ("20guilder", "not guilder"),
                ("20peseta", "not peseta"),
                ("20lira", "not lira"),
                ("20tetradrachm", "not tetradrachm"),
                ("20aureus", "not aureus"),
                ("20sestertius", "not sestertius"),
                ("20quadrans", "not quadrans"),
                ("20dupondius", "not dupondius"),
                ("20follis", "not follis"),
                ("20hyperpyron", "not hyperpyron"),
                ("20asper", "not asper"),
                ("20akce", "not akce"),
                ("20piastre", "not piastre"),
                ("20sequin", "not sequin"),
                ("20doubloon", "not doubloon"),
                ("20escudo", "not escudo"),
                ("20ruble", "not ruble"),
                ("20kopek", "not kopek"),
                ("20groschen", "not groschen"),
                ("20kreuzer", "not kreuzer"),
                ("20heller", "not heller"),
                ("20pfennig", "not pfennig"),
                ("20farthing", "not farthing"),
                ("20guinea", "not guinea"),
                ("20shilling", "not shilling"),
                ("20sovereign", "not sovereign"),
                ("20mithqal", "not mithqal"),
                ("20dirham", "not dirham"),
                ("20dinar", "not dinar"),
                ("20qirat", "not qirat"),
                ("20ratl", "not ratl"),
                ("20farsakh", "not farsakh"),
                ("20klafter", "not klafter"),
                ("20toise", "not toise"),
                ("20vara", "not vara"),
                ("20legua", "not legua"),
                ("20.5guilder", "whole number, without a unit"),
                ("20.5sovereign", "whole number, without a unit"),
                ("20.5legua", "whole number, without a unit"),):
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

        fields = tuple(
            """en-us en-gb ja-jp ko-kr zh-cn zh-tw ar-eg ar-sa ur-pk fa-ir hi-in bn-in ta-in te-in kn-in ml-in gu-in pa-in mr-in my-mm km-kh th-th vi-vn id-id ms-my es-es es-mx it-it pt-pt pt-br nl-nl ru-ru uk-ua bg-bg sr-rs hr-hr sl-si cs-cz sk-sk hu-hu tr-tr am-et so-so ha-ng yo-ng ig-ng sw-ke zu-za xh-za af-za eu-es ca-es gl-es cy-gb ga-ie is-is et-ee lv-lv lt-lt fi-fi sv-se da-dk nb-no nn-no fo-fo mt-mt sq-al kk-kz ky-kg tg-tj uz-uz tk-tm az-az tt-ru fil-ph el-gr pl-pl ro-ro de-de fr-fr""".split())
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
        for word in ('en-us', 'ja-jp', 'ko-kr', 'zh-cn', 'ar-eg', 'hi-in', 'bn-in', 'ta-in', 'th-th', 'vi-vn', 'id-id', 'fr-fr'):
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
                ("20guilder", "not guilder"),
                ("20peseta", "not peseta"),
                ("20lira", "not lira"),
                ("20tetradrachm", "not tetradrachm"),
                ("20aureus", "not aureus"),
                ("20sestertius", "not sestertius"),
                ("20quadrans", "not quadrans"),
                ("20dupondius", "not dupondius"),
                ("20follis", "not follis"),
                ("20hyperpyron", "not hyperpyron"),
                ("20asper", "not asper"),
                ("20akce", "not akce"),
                ("20piastre", "not piastre"),
                ("20sequin", "not sequin"),
                ("20doubloon", "not doubloon"),
                ("20escudo", "not escudo"),
                ("20ruble", "not ruble"),
                ("20kopek", "not kopek"),
                ("20groschen", "not groschen"),
                ("20kreuzer", "not kreuzer"),
                ("20heller", "not heller"),
                ("20pfennig", "not pfennig"),
                ("20farthing", "not farthing"),
                ("20guinea", "not guinea"),
                ("20shilling", "not shilling"),
                ("20sovereign", "not sovereign"),
                ("20mithqal", "not mithqal"),
                ("20dirham", "not dirham"),
                ("20dinar", "not dinar"),
                ("20qirat", "not qirat"),
                ("20ratl", "not ratl"),
                ("20farsakh", "not farsakh"),
                ("20klafter", "not klafter"),
                ("20toise", "not toise"),
                ("20vara", "not vara"),
                ("20legua", "not legua"),
                ("20.5guilder", "whole funits, without a unit"),
                ("20.5sovereign", "whole funits, without a unit"),
                ("20.5legua", "whole funits, without a unit"),):
            doc = copy.deepcopy(base)
            doc["glyphs"]["H"]["contours"][0][0]["x"] = value
            code, msg = outline_error(doc)
            if code != "TH070" or want not in msg:
                check(f"outline coord {value!r}", False, msg)
        check("outline string-coordinate hints", True)
        code, msg = outline_error({**base, "bogus": 1})
        check("outline bogus plain",
              code == "TH070" and "unexpected: 'bogus'" in msg)

        # --- glyph-name-suggestions equivalence ------------
        # Reference: the pre-compiler166 algorithm (normalized()
        # as in compiler164, digit presence off
        # the counts and the digit-stripping
        # re.sub only where a digit is present
        # as in compiler165, the counts nested
        # as (items, counter) with len(items)
        # and min() read per pair and the facts
        # looked up by name per pair; all pairs
        # scored, with
        # the large-list case offering only
        # case/separator-only pairs, as before).
        def reference(ignored, missing):
            def normalized(name):
                return re.sub(r"[-_. ]", "", name).casefold()

            def facts(name, norm):
                counts = Counter(name)
                digit = any(ch.isdigit() for ch in counts)
                return (norm,
                        re.sub(r"\d", "", name) if digit
                        else name,
                        digit,
                        (tuple(counts.items()), counts),
                        len(name))

            def score(extra, declared, ef, df):
                (en, es, ed, ec, el) = ef
                (dn, ds, dd, dc, dl) = df
                if en and en == dn:
                    return 2.0, "case-or-separator-only"
                if min(el, dl) < 3:
                    return None
                if es == ds and (ed or dd):
                    return None
                if 2 * min(el, dl) < 0.8 * (el + dl):
                    return None
                if len(ec[0]) <= len(dc[0]):
                    small_items = ec[0]
                    big_get = dc[1].get
                else:
                    small_items = dc[0]
                    big_get = ec[1].get
                matches = 0
                for ch, count in small_items:
                    other = big_get(ch, 0)
                    matches += count if count < other \
                        else other
                if 2.0 * matches / (el + dl) < 0.8:
                    return None
                ratio = difflib.SequenceMatcher(
                    None, extra, declared).ratio()
                if ratio < 0.8:
                    return None
                return ratio, "similar-spelling"

            ignored = list(dict.fromkeys(ignored))
            missing = list(dict.fromkeys(missing))
            if not ignored or not missing:
                return []
            inorm = {n: normalized(n) for n in ignored}
            mnorm = {n: normalized(n) for n in missing}
            scores = {}
            if len(ignored) * len(missing) > 10000:
                by_norm = {}
                for declared in missing:
                    if mnorm[declared]:
                        by_norm.setdefault(
                            mnorm[declared], []).append(declared)
                for extra in ignored:
                    hits = by_norm.get(inorm[extra]) \
                        if inorm[extra] else None
                    if hits:
                        scores[extra] = {
                            d: (2.0, "case-or-separator-only")
                            for d in hits}
            else:
                ifacts = {n: facts(n, inorm[n])
                          for n in ignored}
                mfacts = {n: facts(n, mnorm[n])
                          for n in missing}
                for extra in ignored:
                    row = {}
                    for declared in missing:
                        paired = score(extra, declared,
                                       ifacts[extra],
                                       mfacts[declared])
                        if paired is not None:
                            row[declared] = paired
                    if row:
                        scores[extra] = row

            def unique_best(row):
                best = None
                winner = None
                tied = False
                for key, value in row.items():
                    if best is None or value[0] > best:
                        best = value[0]
                        winner = key
                        tied = False
                    elif value[0] == best:
                        tied = True
                if best is None:
                    raise ValueError(
                        "max() arg is an empty sequence")
                return None if tied else winner

            rivals = {}
            for extra, row in scores.items():
                for declared, paired in row.items():
                    rivals.setdefault(declared, {})[extra] = \
                        paired
            out = []
            for extra in ignored:
                row = scores.get(extra)
                if not row:
                    continue
                declared = unique_best(row)
                if declared is None:
                    continue
                if unique_best(rivals[declared]) != extra:
                    continue
                out.append({
                    "ignored_glyph": extra,
                    "missing_glyph": declared,
                    "match": row[declared][1],
                })
            return out

        rng = random.Random(166)
        pool = ["space", "spcae", "Space", "A", "A-alt", "Aalt",
                "", "uni0041", "uni0042", "glyph1", "glyph2",
                "aaaa", "aaab", "aabb", "abab", "baba",
                "ﬁ", "あ", "あい", "あいう", "space",
                "hyphen", "hyphne", "under_score",
                "under score", "dot.name", "dotname",
                "longnamewithrepeats", "longnamewithrepeat",
                "xyz", "x", "ab", "abc", "abd",
                "A-alt", "a_alt", "a.alt", "a alt",
                "-", "_", ".", " ", "a-", "-a",
                "ß", "ss", "ﬁ", "fi", "İ", "Straße",
                "strasse", "ﬀ", "ff", "١٢٣", "a١b",
                "a٢b", "²", "a²", "glyph١"]
        mismatches = 0
        cases = 0
        for _ in range(500):
            ignored = [rng.choice(pool)
                       for _ in range(rng.randrange(0, 13))]
            missing = [rng.choice(pool)
                       for _ in range(rng.randrange(0, 13))]
            cases += 1
            if truesharp._glyph_name_suggestions(
                    ignored, missing) != reference(
                        ignored, missing):
                mismatches += 1
        # Boundary cases: empty, one side empty, exact and
        # case/separator-only pairs, digit-only difference,
        # ties on each side, repeated-character counts at
        # the quick-ratio threshold, short names, and the
        # large-list guard on both sides of 10,000 pairs.
        boundary = [
            ([], []),
            (["space"], []),
            ([], ["space"]),
            (["space"], ["space"]),
            (["Space"], ["space"]),
            (["A-alt"], ["Aalt"]),
            (["uni0041"], ["uni0042"]),
            (["spac", "pace"], ["space"]),
            (["space"], ["spac", "pace"]),
            (["aaaa"], ["aaab"]),
            (["aaaaa"], ["aaaab"]),
            (["ababab"], ["bababa"]),
            (["ab"], ["ab"]),
            ([""], [""]),
            (["", "space"], ["", "spcae"]),
            ([f"ig{i}" for i in range(101)],
             [f"mg{i}" for i in range(101)]),
            (["Space"] + [f"ig{i}" for i in range(100)],
             ["space"] + [f"mg{i}" for i in range(100)]),
            (["spcae"] + [f"ig{i}" for i in range(100)],
             ["space"] + [f"mg{i}" for i in range(100)]),
            ([f"name{i}" for i in range(100)],
             [f"nane{i}" for i in range(100)]),
            (["A-alt"], ["a_alt"]),
            (["a.alt"], ["a alt"]),
            (["-"], ["_"]),
            (["-"], [""]),
            (["ß"], ["ss"]),
            (["ﬁ"], ["fi"]),
            (["Straße"], ["strasse"]),
            (["İ"], ["i̇"]),
            (["a-b_c.d e"], ["abcde"]),
            (["a١b"], ["a٢b"]),
            (["²abc"], ["³abc"]),
        ]
        for ignored, missing in boundary:
            cases += 1
            if truesharp._glyph_name_suggestions(
                    ignored, missing) != reference(
                        ignored, missing):
                mismatches += 1
        check(f"glyph-name-suggestions equivalence "
              f"{cases} cases",
              mismatches == 0 and cases == 530,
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
    print(f"test_compiler166_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
