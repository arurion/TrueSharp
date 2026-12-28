#!/usr/bin/env python3
"""compiler163 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- CLI argument slips beyond compiler162 name the fix or the
  concrete absence: further feature tags (--cv78..--cv99)
  and Unicode-block coverage words
  (--latin-extended-e/--cherokee-supplement/
  --meetei-mayek/--hangul-syllables/
  --hangul-jamo-extended-b/--high-surrogates/
  --high-private-use-surrogates/--low-surrogates/
  --private-use-area/--cjk-compatibility-ideographs/
  --alphabetic-presentation-forms/
  --arabic-presentation-forms-a/--variation-selectors/
  --combining-half-marks/--cjk-compatibility-forms/
  --arabic-presentation-forms-b/
  --halfwidth-and-fullwidth-forms/--specials/
  --coptic-epact-numbers/--old-permic/--osage/--vithkuqi/
  --latin-extended-f/--latin-extended-g/--sidetic/
  --arabic-extended-c/--old-sogdian/--sogdian/--elymaic/
  --mahajani/--sinhala-archaic-numbers/--khojki/--multani/
  --khudawadi/--tirhuta/--siddham/--mongolian-supplement/
  --takri/--myanmar-extended-c/--dogra/--warang-citi/
  --dives-akuru/--nandinagari/--zanabazar-square/--soyombo/
  --canadian-aboriginal-syllabics-extended-a/
  --masaram-gondi/--gunjala-gondi/--makasar/
  --kaktovik-numerals/--lisu-supplement/--tamil-supplement/
  --cuneiform-numbers-and-punctuation/
  --early-dynastic-cuneiform/--bamum-supplement/--tangsa/
  --medefaidrin/--ideographic-symbols-and-punctuation).
  Enum slips: --profile original-font/virgin-font/
  pristine-font -> standalone, enhance-existing/
  better-existing/strengthen-existing -> modify,
  choose-mode/pick-mode/resolve-mode -> auto, survey-font/
  vet-font/assess-font/gauge-font name the distinction;
  --format textual-report/readable-report/sentence-report
  -> text, structured-report/encoded-json/serialized-json
  -> json, buffered-json/windowed-json/segmented-json
  name the absence of that framing; --mode
  preserve-and-append/keep-and-add/append-to-keep ->
  keep-append, drop-and-replace/supplant-existing/
  purge-and-replace -> replace,
  homogenize-instructions/intermix-instructions/
  commingle-instructions/intermingle-instructions name
  both modes; --stab-host-time outlaw-host-time/
  refuse-host-time/criminalize-host-time -> forbid,
  transport-host-time/shuttle-host-time/ferry-host-time
  -> relocate, note-host-time/trace-host-time/
  audit-host-time name the absence of a log-only mode.
  --selector-band further length, volume, mass, and area
  units (20ell/20span/20hand/20digit/20palm/20pace/
  20verst/20arshin/20sazhen/20firkin/20kilderkin/
  20puncheon/20tierce/20minim/20drachm/20pennyweight/
  20pood/20zolotnik/20oka/20tola/20seer/20maund/
  20catty/20tael/20picul/20momme/20kwan/20donum/
  20feddan/20jerib/20stremma/20plethron/20tsubo/20cho/
  20tan/20bu) and a decimal with such a unit
  (20.5ell/20.5firkin/20.5bu) name their fix.  Unrelated
  slips keep the stock message (--bogus, --format yaml,
  --mode preserve, --stab-host-time ignore/tolerate,
  --selector-band inf/twenty).
- Config TOML slips at the same level: the absent
  settings above at both levels (shared
  _absent_setting_hint), the enum slips above (gasp
  included for preserve-and-append, drop-and-replace,
  and homogenize-instructions/intermingle-instructions),
  and quoted selector_band units/spellings as on the
  CLI.
- Outline JSON slips: the feature-tag/coverage
  (camelCase) fields at top level, item level, and
  beside x/y/onCurve at vertex level; kind words
  cv78/latinextendede/hangulsyllables/privateusearea/
  specials/osage/vithkuqi/siddham/takri/soyombo/makasar/
  tangsa/medefaidrin (type field, array vertex, and the
  onCurve string value); and string coordinates with
  the units/spellings above.  Codes stay TH070.
- Performance, result unchanged: _glyph_name_suggestions
  walks the smaller side's precomputed character-count
  items tuple with an explicit loop instead of building
  an items view and a sum() of min() calls per pair; the
  matches sum, scores, thresholds, and suggestions are
  unchanged.  Equivalence with the pre-compiler163
  algorithm is pinned below (random ignored/missing
  lists with duplicates, empty names, digits,
  separators, repeated characters, and non-ASCII names,
  plus boundary, tie, digit-only, and large-list
  cases); measured values are in the compiler163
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
    [f"--cv{i}" for i in range(78, 100)] + """--latin-extended-e
    --cherokee-supplement --meetei-mayek --hangul-syllables
    --hangul-jamo-extended-b --high-surrogates
    --high-private-use-surrogates --low-surrogates
    --private-use-area --cjk-compatibility-ideographs
    --alphabetic-presentation-forms
    --arabic-presentation-forms-a --variation-selectors
    --combining-half-marks --cjk-compatibility-forms
    --arabic-presentation-forms-b
    --halfwidth-and-fullwidth-forms --specials
    --coptic-epact-numbers --old-permic --osage --vithkuqi
    --latin-extended-f --latin-extended-g --sidetic
    --arabic-extended-c --old-sogdian --sogdian --elymaic
    --mahajani --sinhala-archaic-numbers --khojki --multani
    --khudawadi --tirhuta --siddham --mongolian-supplement
    --takri --myanmar-extended-c --dogra --warang-citi
    --dives-akuru --nandinagari --zanabazar-square --soyombo
    --canadian-aboriginal-syllabics-extended-a
    --masaram-gondi --gunjala-gondi --makasar
    --kaktovik-numerals --lisu-supplement --tamil-supplement
    --cuneiform-numbers-and-punctuation
    --early-dynastic-cuneiform --bamum-supplement --tangsa
    --medefaidrin --ideographic-symbols-and-punctuation""".split())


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
            (["--cv78"], "feature tags are not enabled"),
            (["--cv99"], "feature tags are not enabled"),
            (["--latin-extended-e"], "no coverage selection"),
            (["--hangul-syllables"], "no coverage selection"),
            (["--private-use-area"], "no coverage selection"),
            (["--specials"], "no coverage selection"),
            (["--ideographic-symbols-and-punctuation"],
             "no coverage selection"),
            (["--profile", "original-font"],
             "did you mean 'standalone'?"),
            (["--profile", "enhance-existing"],
             "did you mean 'modify'?"),
            (["--profile", "choose-mode"],
             "did you mean 'auto'?"),
            (["--profile", "survey-font"],
             "there is no survey-font profile"),
            (["--profile", "gauge-font"],
             "there is no gauge-font profile"),
            (["--format", "textual-report"],
             "did you mean 'text'?"),
            (["--format", "structured-report"],
             "did you mean 'json'?"),
            (["--format", "serialized-json"],
             "did you mean 'json'?"),
            (["--format", "buffered-json"],
             "there is no buffered-json format"),
            (["--format", "segmented-json"],
             "there is no segmented-json format"),
            (["--mode", "preserve-and-append"],
             "did you mean 'keep-append'?"),
            (["--mode", "drop-and-replace"],
             "did you mean 'replace'?"),
            (["--mode", "homogenize-instructions"],
             "homogenize-instructions does not pick"),
            (["--mode", "intermingle-instructions"],
             "intermingle-instructions does not pick"),
            (["--stab-host-time", "outlaw-host-time"],
             "did you mean 'forbid'?"),
            (["--stab-host-time", "transport-host-time"],
             "did you mean 'relocate'?"),
            (["--stab-host-time", "note-host-time"],
             "there is no log-only mode"),
            (["--selector-band", "20ell"], "not ell"),
            (["--selector-band", "20span"], "not span"),
            (["--selector-band", "20hand"], "not hand"),
            (["--selector-band", "20digit"], "not digit"),
            (["--selector-band", "20palm"], "not palm"),
            (["--selector-band", "20pace"], "not pace"),
            (["--selector-band", "20verst"], "not verst"),
            (["--selector-band", "20arshin"], "not arshin"),
            (["--selector-band", "20sazhen"], "not sazhen"),
            (["--selector-band", "20firkin"], "not firkin"),
            (["--selector-band", "20kilderkin"],
             "not kilderkin"),
            (["--selector-band", "20puncheon"],
             "not puncheon"),
            (["--selector-band", "20tierce"], "not tierce"),
            (["--selector-band", "20minim"], "not minim"),
            (["--selector-band", "20drachm"], "not drachm"),
            (["--selector-band", "20pennyweight"],
             "not pennyweight"),
            (["--selector-band", "20pood"], "not pood"),
            (["--selector-band", "20zolotnik"],
             "not zolotnik"),
            (["--selector-band", "20oka"], "not oka"),
            (["--selector-band", "20tola"], "not tola"),
            (["--selector-band", "20seer"], "not seer"),
            (["--selector-band", "20maund"], "not maund"),
            (["--selector-band", "20catty"], "not catty"),
            (["--selector-band", "20tael"], "not tael"),
            (["--selector-band", "20picul"], "not picul"),
            (["--selector-band", "20momme"], "not momme"),
            (["--selector-band", "20kwan"], "not kwan"),
            (["--selector-band", "20donum"], "not donum"),
            (["--selector-band", "20feddan"], "not feddan"),
            (["--selector-band", "20jerib"], "not jerib"),
            (["--selector-band", "20stremma"], "not stremma"),
            (["--selector-band", "20plethron"],
             "not plethron"),
            (["--selector-band", "20tsubo"], "not tsubo"),
            (["--selector-band", "20cho"], "not cho"),
            (["--selector-band", "20tan"], "not tan"),
            (["--selector-band", "20bu"], "not bu"),
            (["--selector-band", "20.5ell"],
             "whole number of funits, without a unit"),
            (["--selector-band", "20.5firkin"],
             "whole number of funits, without a unit"),
            (["--selector-band", "20.5bu"],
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
              and len(hints) == 2005)
        enum_hints = truesharp._enum_value_hints()
        check("enum hints present",
              all(enum_hints.get(("--profile", w))
                  == "standalone"
                  for w in ("original-font", "virgin-font",
                            "pristine-font"))
              and all(enum_hints.get(("--profile", w))
                      == "modify"
                      for w in ("enhance-existing",
                                "better-existing",
                                "strengthen-existing"))
              and all(enum_hints.get(("--profile", w))
                      == "auto"
                      for w in ("choose-mode", "pick-mode",
                                "resolve-mode"))
              and all(enum_hints.get(("--format", w))
                      == "text"
                      for w in ("textual-report",
                                "readable-report",
                                "sentence-report"))
              and all(enum_hints.get(("--format", w))
                      == "json"
                      for w in ("structured-report",
                                "encoded-json",
                                "serialized-json"))
              and all(enum_hints.get(("--mode", w))
                      == "keep-append"
                      for w in ("preserve-and-append",
                                "keep-and-add",
                                "append-to-keep"))
              and all(enum_hints.get(("--mode", w))
                      == "replace"
                      for w in ("drop-and-replace",
                                "supplant-existing",
                                "purge-and-replace"))
              and all(enum_hints.get(
                          ("--stab-host-time", w))
                      == "forbid"
                      for w in ("outlaw-host-time",
                                "refuse-host-time",
                                "criminalize-host-time"))
              and all(enum_hints.get(
                          ("--stab-host-time", w))
                      == "relocate"
                      for w in ("transport-host-time",
                                "shuttle-host-time",
                                "ferry-host-time"))
              and len(enum_hints) == 490)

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
              len(cli_config._absent_setting_hints()) == 1894)
        for text, want in (
                ('profile = "original-font"\n',
                 "'standalone'"),
                ('profile = "enhance-existing"\n',
                 "'modify'"),
                ('profile = "choose-mode"\n',
                 "did you mean 'auto'?"),
                ('profile = "survey-font"\n',
                 "there is no 'survey-font' profile"),
                ('format = "textual-report"\n',
                 "did you mean 'text'?"),
                ('format = "structured-report"\n',
                 "did you mean 'json'?"),
                ('format = "buffered-json"\n',
                 "no buffered-json format"),
                ('format = "segmented-json"\n',
                 "no segmented-json format"),
                ('[modify]\nmode = "preserve-and-append"\n',
                 "did you mean 'keep-append'?"),
                ('[modify.components]\n'
                 'gasp = "preserve-and-append"\n',
                 "gasp supports only"),
                ('[modify]\nmode = "drop-and-replace"\n',
                 "did you mean 'replace'?"),
                ('[modify.components]\n'
                 'gasp = "drop-and-replace"\n',
                 "gasp supports only"),
                ('[modify]\n'
                 'mode = "homogenize-instructions"\n',
                 "'homogenize-instructions' does not pick"),
                ('[modify.components]\n'
                 'gasp = "intermingle-instructions"\n',
                 "gasp supports only"),
                ('[modify]\n'
                 'stab_host_time = "outlaw-host-time"\n',
                 "did you mean 'forbid'?"),
                ('[modify]\n'
                 'stab_host_time = "transport-host-time"\n',
                 "'relocate'"),
                ('[modify]\n'
                 'stab_host_time = "note-host-time"\n',
                 "no log-only mode")):
            check(f"config enum {text.strip()!r}",
                  want in cfg_error(text), cfg_error(text))
        for value, want in (
                ("20ell", "not ell"),
                ("20span", "not span"),
                ("20hand", "not hand"),
                ("20digit", "not digit"),
                ("20palm", "not palm"),
                ("20pace", "not pace"),
                ("20verst", "not verst"),
                ("20arshin", "not arshin"),
                ("20sazhen", "not sazhen"),
                ("20firkin", "not firkin"),
                ("20kilderkin", "not kilderkin"),
                ("20puncheon", "not puncheon"),
                ("20tierce", "not tierce"),
                ("20minim", "not minim"),
                ("20drachm", "not drachm"),
                ("20pennyweight", "not pennyweight"),
                ("20pood", "not pood"),
                ("20zolotnik", "not zolotnik"),
                ("20oka", "not oka"),
                ("20tola", "not tola"),
                ("20seer", "not seer"),
                ("20maund", "not maund"),
                ("20catty", "not catty"),
                ("20tael", "not tael"),
                ("20picul", "not picul"),
                ("20momme", "not momme"),
                ("20kwan", "not kwan"),
                ("20donum", "not donum"),
                ("20feddan", "not feddan"),
                ("20jerib", "not jerib"),
                ("20stremma", "not stremma"),
                ("20plethron", "not plethron"),
                ("20tsubo", "not tsubo"),
                ("20cho", "not cho"),
                ("20tan", "not tan"),
                ("20bu", "not bu"),
                ("20.5ell", "whole number, without a unit"),
                ("20.5firkin",
                 "whole number, without a unit"),
                ("20.5bu", "whole number, without a unit")):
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
            [f"cv{i}" for i in range(78, 100)] + """latinExtendedE
            cherokeeSupplement meeteiMayek hangulSyllables
            hangulJamoExtendedB highSurrogates
            highPrivateUseSurrogates lowSurrogates
            privateUseArea cjkCompatibilityIdeographs
            alphabeticPresentationForms
            arabicPresentationFormsA variationSelectors
            combiningHalfMarks cjkCompatibilityForms
            arabicPresentationFormsB
            halfwidthAndFullwidthForms specials
            copticEpactNumbers oldPermic osage vithkuqi
            latinExtendedF latinExtendedG sidetic
            arabicExtendedC oldSogdian sogdian elymaic
            mahajani sinhalaArchaicNumbers khojki multani
            khudawadi tirhuta siddham mongolianSupplement
            takri myanmarExtendedC dogra warangCiti
            divesAkuru nandinagari zanabazarSquare soyombo
            canadianAboriginalSyllabicsExtendedA
            masaramGondi gunjalaGondi makasar
            kaktovikNumerals lisuSupplement tamilSupplement
            cuneiformNumbersAndPunctuation
            earlyDynasticCuneiform bamumSupplement tangsa
            medefaidrin
            ideographicSymbolsAndPunctuation""".split())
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
        for word in ("cv78", "latinextendede",
                     "hangulsyllables", "privateusearea",
                     "specials", "osage", "vithkuqi",
                     "siddham", "takri", "soyombo",
                     "makasar", "tangsa", "medefaidrin"):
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
                ("20ell", "not ell"),
                ("20span", "not span"),
                ("20hand", "not hand"),
                ("20digit", "not digit"),
                ("20palm", "not palm"),
                ("20pace", "not pace"),
                ("20verst", "not verst"),
                ("20arshin", "not arshin"),
                ("20sazhen", "not sazhen"),
                ("20firkin", "not firkin"),
                ("20kilderkin", "not kilderkin"),
                ("20puncheon", "not puncheon"),
                ("20tierce", "not tierce"),
                ("20minim", "not minim"),
                ("20drachm", "not drachm"),
                ("20pennyweight", "not pennyweight"),
                ("20pood", "not pood"),
                ("20zolotnik", "not zolotnik"),
                ("20oka", "not oka"),
                ("20tola", "not tola"),
                ("20seer", "not seer"),
                ("20maund", "not maund"),
                ("20catty", "not catty"),
                ("20tael", "not tael"),
                ("20picul", "not picul"),
                ("20momme", "not momme"),
                ("20kwan", "not kwan"),
                ("20donum", "not donum"),
                ("20feddan", "not feddan"),
                ("20jerib", "not jerib"),
                ("20stremma", "not stremma"),
                ("20plethron", "not plethron"),
                ("20tsubo", "not tsubo"),
                ("20cho", "not cho"),
                ("20tan", "not tan"),
                ("20bu", "not bu"),
                ("20.5ell", "whole funits, without a unit"),
                ("20.5firkin",
                 "whole funits, without a unit"),
                ("20.5bu", "whole funits, without a unit")):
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
        # Reference: the pre-compiler163 algorithm (the
        # matches count as a sum() of min() over the
        # smaller Counter's items; all pairs scored, with
        # the large-list case offering only
        # case/separator-only pairs, as before).
        def reference(ignored, missing):
            def normalized(name):
                return re.sub(r"[-_. ]", "", name).casefold()

            def facts(name, norm):
                return (norm, re.sub(r"\d", "", name),
                        any(ch.isdigit() for ch in name),
                        Counter(name), len(name))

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
                if len(ec) <= len(dc):
                    small, big = ec, dc
                else:
                    small, big = dc, ec
                matches = sum(min(count, big.get(ch, 0))
                              for ch, count in small.items())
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

        rng = random.Random(163)
        pool = ["space", "spcae", "Space", "A", "A-alt", "Aalt",
                "", "uni0041", "uni0042", "glyph1", "glyph2",
                "aaaa", "aaab", "aabb", "abab", "baba",
                "ﬁ", "あ", "あい", "あいう", "space",
                "hyphen", "hyphne", "under_score",
                "under score", "dot.name", "dotname",
                "longnamewithrepeats", "longnamewithrepeat",
                "xyz", "x", "ab", "abc", "abd"]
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
        ]
        for ignored, missing in boundary:
            cases += 1
            if truesharp._glyph_name_suggestions(
                    ignored, missing) != reference(
                        ignored, missing):
                mismatches += 1
        check(f"glyph-name-suggestions equivalence "
              f"{cases} cases",
              mismatches == 0 and cases == 519,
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
    print(f"test_compiler163_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
