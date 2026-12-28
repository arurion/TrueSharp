#!/usr/bin/env python3
"""compiler164 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- CLI argument slips beyond compiler163 name the fix or the
  concrete absence: further OpenType script tags
  (--gara/--gukh/--krai/--onao/--sunw/--todr/--tutg/--sidt)
  and Unicode-block coverage words
  --bhaiksuki --marchen --khmer-symbols --ethiopic-extended-a
  --meetei-mayek-extensions --cjk-unified-ideographs-extension-b
  --cjk-unified-ideographs-extension-c --cjk-unified-ideographs-extension-d
  --cjk-unified-ideographs-extension-e --cjk-unified-ideographs-extension-f
  --cjk-unified-ideographs-extension-g --cjk-unified-ideographs-extension-h
  --cjk-unified-ideographs-extension-i
  --cjk-compatibility-ideographs-supplement --tags
  --variation-selectors-supplement --supplementary-private-use-area-a
  --supplementary-private-use-area-b --symbols-for-legacy-computing
  --symbols-for-legacy-computing-supplement --ornamental-dingbats
  --nag-mundari --kirat-rai --gurung-khema --ol-onal --sunuwar --todhri
  --garay --tulu-tigalari --egyptian-hieroglyphs-format-controls
  --kana-supplement --kana-extended-a --kana-extended-b
  --small-kana-extension --cyrillic-extended-c
  --arabic-mathematical-alphabetic-symbols --wancho --mende-kikakui --adlam
  --chorasmian --signwriting --latin-extended-h --cyrillic-extended-d
  --arabic-extended-d --devanagari-extended-b --myanmar-extended-d
  --cjk-unified-ideographs-extension-j --tangut-supplement
  --nushu-supplement --miscellaneous-symbols-supplement
  --geometric-shapes-supplement --supplemental-arrows-d
  --miscellaneous-mathematical-symbols-c
  --combining-diacritical-marks-extended-b
  --canadian-aboriginal-syllabics-extended-b --runic-supplement
  --ogham-supplement --tifinagh-supplement --coptic-supplement
  --glagolitic-supplement --cuneiform-supplement
  --egyptian-hieroglyphs-supplement --linear-a-supplement
  --braille-patterns-supplement --musical-symbols-supplement
  --chess-supplement --hiragana-extended --katakana-extended
  --bopomofo-extended-b --yi-syllables-supplement --vai-extended
  --cham-extended.
  Enum slips: --profile untouched-font/raw-font/
  unmodified-font -> standalone, revise-existing/
  retouch-existing/amend-existing -> modify,
  elect-mode/select-mode/decide-mode -> auto,
  probe-font/scan-font/study-font/peruse-font name the
  distinction; --format plain-report/human-report/
  human-readable-report -> text, computer-readable-json/
  encoded-report/machine-readable-report -> json,
  paged-json/entry-json/ndjson-json name the absence of
  that framing; --mode add-and-keep/append-keeping/
  hold-and-append -> keep-append, erase-and-replace/
  remove-and-replace/delete-and-replace -> replace,
  harmonize-instructions/synthesize-instructions/
  interweave-instructions/entwine-instructions name
  both modes; --stab-host-time proscribe-host-time/
  interdict-host-time/embargo-host-time -> forbid,
  deport-host-time/exile-host-time/banish-host-time
  -> relocate, flag-host-time/mark-host-time/
  annotate-host-time name the absence of a log-only mode.
  --selector-band further length, volume, mass, area,
  and time units (20parasang/20schoenus/20stadion/20orgyia/20daktylos/20amphora/20metretes/20choinix/20cotyla/20cyathus/20sextarius/20congius/20modius/20artaba/20ephah/20seah/20omer/20kor/20lethek/20talent/20shekel/20gerah/20bekah/20pim/20obol/20stater/20aroura/20iugerum/20actus/20clima/20indiction/20olympiad/20saeculum/20aeon/20yuga/20kalpa)
  and a decimal with such a unit
  (20.5parasang/20.5amphora/20.5kalpa) name their fix.
  Unrelated slips keep the stock message (--bogus,
  --format yaml, --mode preserve, --stab-host-time
  ignore/tolerate, --selector-band inf/twenty).
- Config TOML slips at the same level: the absent
  settings above at both levels (shared
  _absent_setting_hint), the enum slips above (gasp
  included for add-and-keep, erase-and-replace,
  and harmonize-instructions), and quoted selector_band
  units/spellings as on the CLI.
- Outline JSON slips: the script-tag/coverage
  (camelCase) fields at top level, item level, and
  beside x/y/onCurve at vertex level; kind words
  gara/gukh/krai/onao/sunw/todr/tutg/sidt/bhaiksuki/
  marchen/khmersymbols/wancho/adlam (type field, array
  vertex, and the onCurve string value); and string
  coordinates with the units/spellings above.  Codes
  stay TH070.
- Performance, result unchanged: _glyph_name_suggestions
  normalized() deletes the [-_. ] separators with a
  str.translate table, and separator-free names skip
  even that, instead of a re.sub per name; the
  normalized form (casefold included), scores,
  thresholds, and suggestions are unchanged.
  Equivalence with the pre-compiler164 algorithm is
  pinned below (random ignored/missing lists with
  duplicates, empty and separator-only names, digits,
  separators, casefold-expanding names, repeated
  characters, and non-ASCII names, plus boundary,
  tie, digit-only, and large-list cases); measured
  values are in the compiler164 system-D report, this
  suite pins behavior, not timings.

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
    """--gara --gukh --krai --onao --sunw --todr --tutg --sidt --bhaiksuki --marchen --khmer-symbols --ethiopic-extended-a --meetei-mayek-extensions --cjk-unified-ideographs-extension-b --cjk-unified-ideographs-extension-c --cjk-unified-ideographs-extension-d --cjk-unified-ideographs-extension-e --cjk-unified-ideographs-extension-f --cjk-unified-ideographs-extension-g --cjk-unified-ideographs-extension-h --cjk-unified-ideographs-extension-i --cjk-compatibility-ideographs-supplement --tags --variation-selectors-supplement --supplementary-private-use-area-a --supplementary-private-use-area-b --symbols-for-legacy-computing --symbols-for-legacy-computing-supplement --ornamental-dingbats --nag-mundari --kirat-rai --gurung-khema --ol-onal --sunuwar --todhri --garay --tulu-tigalari --egyptian-hieroglyphs-format-controls --kana-supplement --kana-extended-a --kana-extended-b --small-kana-extension --cyrillic-extended-c --arabic-mathematical-alphabetic-symbols --wancho --mende-kikakui --adlam --chorasmian --signwriting --latin-extended-h --cyrillic-extended-d --arabic-extended-d --devanagari-extended-b --myanmar-extended-d --cjk-unified-ideographs-extension-j --tangut-supplement --nushu-supplement --miscellaneous-symbols-supplement --geometric-shapes-supplement --supplemental-arrows-d --miscellaneous-mathematical-symbols-c --combining-diacritical-marks-extended-b --canadian-aboriginal-syllabics-extended-b --runic-supplement --ogham-supplement --tifinagh-supplement --coptic-supplement --glagolitic-supplement --cuneiform-supplement --egyptian-hieroglyphs-supplement --linear-a-supplement --braille-patterns-supplement --musical-symbols-supplement --chess-supplement --hiragana-extended --katakana-extended --bopomofo-extended-b --yi-syllables-supplement --vai-extended --cham-extended""".split())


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
            (["--gara"], 'script tags are not selected'),
            (["--sidt"], 'script tags are not selected'),
            (["--bhaiksuki"], 'no coverage selection'),
            (["--cjk-unified-ideographs-extension-b"], 'no coverage selection'),
            (["--tags"], 'no coverage selection'),
            (["--wancho"], 'no coverage selection'),
            (["--cham-extended"], 'no coverage selection'),
            (['--profile', 'untouched-font'], "did you mean 'standalone'?"),
            (['--profile', 'revise-existing'], "did you mean 'modify'?"),
            (['--profile', 'elect-mode'], "did you mean 'auto'?"),
            (['--profile', 'probe-font'], 'there is no probe-font profile'),
            (['--profile', 'peruse-font'], 'there is no peruse-font profile'),
            (['--format', 'plain-report'], "did you mean 'text'?"),
            (['--format', 'computer-readable-json'], "did you mean 'json'?"),
            (['--format', 'machine-readable-report'], "did you mean 'json'?"),
            (['--format', 'paged-json'], 'there is no paged-json format'),
            (['--format', 'ndjson-json'], 'there is no ndjson-json format'),
            (['--mode', 'add-and-keep'], "did you mean 'keep-append'?"),
            (['--mode', 'erase-and-replace'], "did you mean 'replace'?"),
            (['--mode', 'harmonize-instructions'], 'harmonize-instructions does not pick'),
            (['--mode', 'entwine-instructions'], 'entwine-instructions does not pick'),
            (['--stab-host-time', 'proscribe-host-time'], "did you mean 'forbid'?"),
            (['--stab-host-time', 'deport-host-time'], "did you mean 'relocate'?"),
            (['--stab-host-time', 'flag-host-time'], 'there is no log-only mode'),
            (["--selector-band", "20parasang"], "not parasang"),
            (["--selector-band", "20schoenus"], "not schoenus"),
            (["--selector-band", "20stadion"], "not stadion"),
            (["--selector-band", "20orgyia"], "not orgyia"),
            (["--selector-band", "20daktylos"], "not daktylos"),
            (["--selector-band", "20amphora"], "not amphora"),
            (["--selector-band", "20metretes"], "not metretes"),
            (["--selector-band", "20choinix"], "not choinix"),
            (["--selector-band", "20cotyla"], "not cotyla"),
            (["--selector-band", "20cyathus"], "not cyathus"),
            (["--selector-band", "20sextarius"], "not sextarius"),
            (["--selector-band", "20congius"], "not congius"),
            (["--selector-band", "20modius"], "not modius"),
            (["--selector-band", "20artaba"], "not artaba"),
            (["--selector-band", "20ephah"], "not ephah"),
            (["--selector-band", "20seah"], "not seah"),
            (["--selector-band", "20omer"], "not omer"),
            (["--selector-band", "20kor"], "not kor"),
            (["--selector-band", "20lethek"], "not lethek"),
            (["--selector-band", "20talent"], "not talent"),
            (["--selector-band", "20shekel"], "not shekel"),
            (["--selector-band", "20gerah"], "not gerah"),
            (["--selector-band", "20bekah"], "not bekah"),
            (["--selector-band", "20pim"], "not pim"),
            (["--selector-band", "20obol"], "not obol"),
            (["--selector-band", "20stater"], "not stater"),
            (["--selector-band", "20aroura"], "not aroura"),
            (["--selector-band", "20iugerum"], "not iugerum"),
            (["--selector-band", "20actus"], "not actus"),
            (["--selector-band", "20clima"], "not clima"),
            (["--selector-band", "20indiction"], "not indiction"),
            (["--selector-band", "20olympiad"], "not olympiad"),
            (["--selector-band", "20saeculum"], "not saeculum"),
            (["--selector-band", "20aeon"], "not aeon"),
            (["--selector-band", "20yuga"], "not yuga"),
            (["--selector-band", "20kalpa"], "not kalpa"),
            (["--selector-band", "20.5parasang"],
             "whole number of funits, without a unit"),
            (["--selector-band", "20.5amphora"],
             "whole number of funits, without a unit"),
            (["--selector-band", "20.5kalpa"],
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
                      for w in ("untouched-font", "raw-font", "unmodified-font"))
              and all(enum_hints.get(("--profile", w))
                      == "modify"
                      for w in ("revise-existing", "retouch-existing", "amend-existing"))
              and all(enum_hints.get(("--profile", w))
                      == "auto"
                      for w in ("elect-mode", "select-mode", "decide-mode"))
              and all(enum_hints.get(("--format", w))
                      == "text"
                      for w in ("plain-report", "human-report", "human-readable-report"))
              and all(enum_hints.get(("--format", w))
                      == "json"
                      for w in ("computer-readable-json", "encoded-report", "machine-readable-report"))
              and all(enum_hints.get(("--mode", w))
                      == "keep-append"
                      for w in ("add-and-keep", "append-keeping", "hold-and-append"))
              and all(enum_hints.get(("--mode", w))
                      == "replace"
                      for w in ("erase-and-replace", "remove-and-replace", "delete-and-replace"))
              and all(enum_hints.get(("--stab-host-time", w))
                      == "forbid"
                      for w in ("proscribe-host-time", "interdict-host-time", "embargo-host-time"))
              and all(enum_hints.get(("--stab-host-time", w))
                      == "relocate"
                      for w in ("deport-host-time", "exile-host-time", "banish-host-time"))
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
                ('profile = "untouched-font"\n',
                 "'standalone'"),
                ('profile = "revise-existing"\n',
                 "'modify'"),
                ('profile = "elect-mode"\n',
                 "did you mean 'auto'?"),
                ('profile = "probe-font"\n',
                 "there is no 'probe-font' profile"),
                ('format = "plain-report"\n',
                 "did you mean 'text'?"),
                ('format = "computer-readable-json"\n',
                 "did you mean 'json'?"),
                ('format = "paged-json"\n',
                 "no paged-json format"),
                ('format = "ndjson-json"\n',
                 "no ndjson-json format"),
                ('[modify]\nmode = "add-and-keep"\n',
                 "did you mean 'keep-append'?"),
                ('[modify.components]\ngasp = "add-and-keep"\n',
                 "gasp supports only"),
                ('[modify]\nmode = "erase-and-replace"\n',
                 "did you mean 'replace'?"),
                ('[modify.components]\ngasp = "erase-and-replace"\n',
                 "gasp supports only"),
                ('[modify]\nmode = "harmonize-instructions"\n',
                 "'harmonize-instructions' does not pick"),
                ('[modify.components]\ngasp = "harmonize-instructions"\n',
                 "gasp supports only"),
                ('[modify]\nstab_host_time = "proscribe-host-time"\n',
                 "did you mean 'forbid'?"),
                ('[modify]\nstab_host_time = "deport-host-time"\n',
                 "'relocate'"),
                ('[modify]\nstab_host_time = "flag-host-time"\n',
                 "no log-only mode"),):
            check(f"config enum {text.strip()!r}",
                  want in cfg_error(text), cfg_error(text))
        for value, want in (
                ("20parasang", "not parasang"),
                ("20schoenus", "not schoenus"),
                ("20stadion", "not stadion"),
                ("20orgyia", "not orgyia"),
                ("20daktylos", "not daktylos"),
                ("20amphora", "not amphora"),
                ("20metretes", "not metretes"),
                ("20choinix", "not choinix"),
                ("20cotyla", "not cotyla"),
                ("20cyathus", "not cyathus"),
                ("20sextarius", "not sextarius"),
                ("20congius", "not congius"),
                ("20modius", "not modius"),
                ("20artaba", "not artaba"),
                ("20ephah", "not ephah"),
                ("20seah", "not seah"),
                ("20omer", "not omer"),
                ("20kor", "not kor"),
                ("20lethek", "not lethek"),
                ("20talent", "not talent"),
                ("20shekel", "not shekel"),
                ("20gerah", "not gerah"),
                ("20bekah", "not bekah"),
                ("20pim", "not pim"),
                ("20obol", "not obol"),
                ("20stater", "not stater"),
                ("20aroura", "not aroura"),
                ("20iugerum", "not iugerum"),
                ("20actus", "not actus"),
                ("20clima", "not clima"),
                ("20indiction", "not indiction"),
                ("20olympiad", "not olympiad"),
                ("20saeculum", "not saeculum"),
                ("20aeon", "not aeon"),
                ("20yuga", "not yuga"),
                ("20kalpa", "not kalpa"),
                ("20.5parasang", "whole number, without a unit"),
                ("20.5amphora", "whole number, without a unit"),
                ("20.5kalpa", "whole number, without a unit"),):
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
            """gara gukh krai onao sunw todr tutg sidt bhaiksuki marchen khmerSymbols ethiopicExtendedA meeteiMayekExtensions cjkUnifiedIdeographsExtensionB cjkUnifiedIdeographsExtensionC cjkUnifiedIdeographsExtensionD cjkUnifiedIdeographsExtensionE cjkUnifiedIdeographsExtensionF cjkUnifiedIdeographsExtensionG cjkUnifiedIdeographsExtensionH cjkUnifiedIdeographsExtensionI cjkCompatibilityIdeographsSupplement tags variationSelectorsSupplement supplementaryPrivateUseAreaA supplementaryPrivateUseAreaB symbolsForLegacyComputing symbolsForLegacyComputingSupplement ornamentalDingbats nagMundari kiratRai gurungKhema olOnal sunuwar todhri garay tuluTigalari egyptianHieroglyphsFormatControls kanaSupplement kanaExtendedA kanaExtendedB smallKanaExtension cyrillicExtendedC arabicMathematicalAlphabeticSymbols wancho mendeKikakui adlam chorasmian signwriting latinExtendedH cyrillicExtendedD arabicExtendedD devanagariExtendedB myanmarExtendedD cjkUnifiedIdeographsExtensionJ tangutSupplement nushuSupplement miscellaneousSymbolsSupplement geometricShapesSupplement supplementalArrowsD miscellaneousMathematicalSymbolsC combiningDiacriticalMarksExtendedB canadianAboriginalSyllabicsExtendedB runicSupplement oghamSupplement tifinaghSupplement copticSupplement glagoliticSupplement cuneiformSupplement egyptianHieroglyphsSupplement linearASupplement braillePatternsSupplement musicalSymbolsSupplement chessSupplement hiraganaExtended katakanaExtended bopomofoExtendedB yiSyllablesSupplement vaiExtended chamExtended""".split())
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
            # 'tags' at item level already drew the
            # glyph-metadata hint before compiler164;
            # that concrete wording stays.
            if code != "TH070" or \
                    ("layout/CSS/variation" not in msg
                     and not (field == "tags" and
                              "glyph metadata is not "
                              "part of" in msg)):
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
        for word in ("gara", "gukh", "krai", "onao", "sunw",
                     "todr", "tutg", "sidt", "bhaiksuki",
                     "marchen", "khmersymbols", "wancho",
                     "adlam"):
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
                ("20parasang", "not parasang"),
                ("20schoenus", "not schoenus"),
                ("20stadion", "not stadion"),
                ("20orgyia", "not orgyia"),
                ("20daktylos", "not daktylos"),
                ("20amphora", "not amphora"),
                ("20metretes", "not metretes"),
                ("20choinix", "not choinix"),
                ("20cotyla", "not cotyla"),
                ("20cyathus", "not cyathus"),
                ("20sextarius", "not sextarius"),
                ("20congius", "not congius"),
                ("20modius", "not modius"),
                ("20artaba", "not artaba"),
                ("20ephah", "not ephah"),
                ("20seah", "not seah"),
                ("20omer", "not omer"),
                ("20kor", "not kor"),
                ("20lethek", "not lethek"),
                ("20talent", "not talent"),
                ("20shekel", "not shekel"),
                ("20gerah", "not gerah"),
                ("20bekah", "not bekah"),
                ("20pim", "not pim"),
                ("20obol", "not obol"),
                ("20stater", "not stater"),
                ("20aroura", "not aroura"),
                ("20iugerum", "not iugerum"),
                ("20actus", "not actus"),
                ("20clima", "not clima"),
                ("20indiction", "not indiction"),
                ("20olympiad", "not olympiad"),
                ("20saeculum", "not saeculum"),
                ("20aeon", "not aeon"),
                ("20yuga", "not yuga"),
                ("20kalpa", "not kalpa"),
                ("20.5parasang", "whole funits, without a unit"),
                ("20.5amphora", "whole funits, without a unit"),
                ("20.5kalpa", "whole funits, without a unit"),):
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
        # Reference: the pre-compiler164 algorithm (normalized()
        # as a re.sub of [-_. ] plus casefold, the
        # matches count as a sum() of min() over
        # the smaller Counter's items; all pairs
        # scored, with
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

        rng = random.Random(164)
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
                "strasse", "ﬀ", "ff"]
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
        ]
        for ignored, missing in boundary:
            cases += 1
            if truesharp._glyph_name_suggestions(
                    ignored, missing) != reference(
                        ignored, missing):
                mismatches += 1
        check(f"glyph-name-suggestions equivalence "
              f"{cases} cases",
              mismatches == 0 and cases == 528,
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
    print(f"test_compiler164_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
