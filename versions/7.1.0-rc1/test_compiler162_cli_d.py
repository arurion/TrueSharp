#!/usr/bin/env python3
"""compiler162 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- CLI argument slips beyond compiler161 name the fix or the
  concrete absence: further OpenType script tags (--latf/
  --latg), further feature tags (--cv62..--cv77), and
  Unicode-block coverage words (--latin-1-supplement/
  --latin-extended-a/--latin-extended-b/--ipa-extensions/
  --spacing-modifier-letters/
  --combining-diacritical-marks/--greek-and-coptic/
  --cyrillic-supplement/--arabic-supplement/
  --syriac-supplement/--arabic-extended-a/--hangul-jamo/
  --ethiopic-supplement/
  --canadian-aboriginal-syllabics/--new-tai-lue/
  --combining-diacritical-marks-extended/
  --cyrillic-extended-b/--georgian-extended/
  --sundanese-supplement/--vedic-extensions/
  --phonetic-extensions/
  --phonetic-extensions-supplement/
  --combining-diacritical-marks-supplement/
  --latin-extended-additional/--greek-extended/
  --superscripts-and-subscripts/
  --combining-diacritical-marks-for-symbols/
  --optical-character-recognition/
  --miscellaneous-mathematical-symbols-a/
  --supplemental-arrows-a/--supplemental-arrows-b/
  --miscellaneous-mathematical-symbols-b/
  --supplemental-mathematical-operators/
  --miscellaneous-symbols-and-arrows/--latin-extended-c/
  --georgian-supplement/--ethiopic-extended/
  --cyrillic-extended-a/--supplemental-punctuation/
  --cjk-radicals-supplement/--kangxi-radicals/
  --ideographic-description-characters/
  --cjk-symbols-and-punctuation/
  --hangul-compatibility-jamo/--bopomofo-extended/
  --cjk-strokes/--katakana-phonetic-extensions/
  --enclosed-cjk-letters-and-months/--cjk-compatibility/
  --cjk-unified-ideographs-extension-a/
  --yijing-hexagram-symbols/--cjk-unified-ideographs/
  --yi-syllables/--yi-radicals/--modifier-tone-letters/
  --latin-extended-d/--common-indic-number-forms/
  --devanagari-extended/--kayah-li/
  --hangul-jamo-extended-a/--myanmar-extended-b/
  --myanmar-extended-a).  Enum slips:
  --profile synthesize-new-font/draft-font/prototype-font
  -> standalone, polish-existing/refine-existing/
  improve-existing -> modify, determine-mode/infer-mode/
  guess-mode -> auto, analyse-font/test-font/score-font/
  rank-font name the distinction; --format
  textual-diagnostics/prose-report/narrative-report
  -> text, machine-readable-json/structured-output/
  json-report -> json, incremental-json/framed-json/
  enveloped-json name the absence of that framing;
  --mode retain-and-append/add-to-existing/
  insert-into-existing -> keep-append,
  discard-and-replace/substitute-existing/swap-existing
  -> replace, merge-all-instructions/
  combine-all-instructions/unite-instructions/
  coalesce-instructions name both modes;
  --stab-host-time ban-host-time/block-host-time/
  stop-host-time -> forbid, offset-host-time/
  reposition-host-time/sidestep-host-time -> relocate,
  warn-host-time/report-host-time/record-host-time name
  the absence of a log-only mode.
  --selector-band further length, volume, energy,
  viscosity, magnetic, radiation, luminance, power,
  mass, area, and time units (20fathom/20chain/
  20barrel/20tablespoon/20erg/20dyne/20poise/20gauss/
  20curie/20roentgen/20stilb/20horsepower/20therm/
  20carat/20slug/20barn/20lustrum/20shake) and a decimal
  with such a unit (20.5fathom/20.5erg/20.5shake) name
  their fix.  Unrelated slips keep the stock message
  (--bogus, --format yaml, --mode preserve,
  --stab-host-time ignore/tolerate, --selector-band
  inf/twenty).
- Config TOML slips at the same level: the absent
  settings above at both levels (shared
  _absent_setting_hint), the enum slips above (gasp
  included for retain-and-append, discard-and-replace,
  and merge-all-instructions/coalesce-instructions),
  and quoted selector_band units/spellings as on the
  CLI.
- Outline JSON slips: the script-tag/feature-tag/
  coverage (camelCase) fields at top level, item level,
  and beside x/y/onCurve at vertex level; kind words
  latf/latg/cv62/latin1supplement/ipaextensions/
  greekandcoptic/hanguljamo/cjkstrokes/yisyllables/
  kayahli/myanmarextendeda/devanagariextended (type
  field, array vertex, and the onCurve string value);
  and string coordinates with the units/spellings
  above.  Codes stay TH070.
- Performance, result unchanged: _outline_note_lines
  builds only the ten suggestion pairs it shows instead
  of formatting every suggestion pair and slicing ten
  off; the shown pairs, the remainder count, and every
  note line are unchanged.
  Equivalence with the pre-compiler162 algorithm is
  pinned below (random ignored/missing/suggestion lists,
  empty and duplicate names included, and boundary and
  2,588-suggestion cases, note lines compared whole);
  measured values are in the compiler162 system-D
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

NEW_FLAGS = (
    "--latf", "--latg", "--cv62", "--cv63", "--cv64",
    "--cv65", "--cv66", "--cv67", "--cv68", "--cv69",
    "--cv70", "--cv71", "--cv72", "--cv73", "--cv74",
    "--cv75", "--cv76", "--cv77", "--latin-1-supplement",
    "--latin-extended-a", "--latin-extended-b",
    "--ipa-extensions", "--spacing-modifier-letters",
    "--combining-diacritical-marks", "--greek-and-coptic",
    "--cyrillic-supplement", "--arabic-supplement",
    "--syriac-supplement", "--arabic-extended-a",
    "--hangul-jamo", "--ethiopic-supplement",
    "--canadian-aboriginal-syllabics", "--new-tai-lue",
    "--combining-diacritical-marks-extended",
    "--cyrillic-extended-b", "--georgian-extended",
    "--sundanese-supplement", "--vedic-extensions",
    "--phonetic-extensions",
    "--phonetic-extensions-supplement",
    "--combining-diacritical-marks-supplement",
    "--latin-extended-additional", "--greek-extended",
    "--superscripts-and-subscripts",
    "--combining-diacritical-marks-for-symbols",
    "--optical-character-recognition",
    "--miscellaneous-mathematical-symbols-a",
    "--supplemental-arrows-a", "--supplemental-arrows-b",
    "--miscellaneous-mathematical-symbols-b",
    "--supplemental-mathematical-operators",
    "--miscellaneous-symbols-and-arrows",
    "--latin-extended-c", "--georgian-supplement",
    "--ethiopic-extended", "--cyrillic-extended-a",
    "--supplemental-punctuation",
    "--cjk-radicals-supplement", "--kangxi-radicals",
    "--ideographic-description-characters",
    "--cjk-symbols-and-punctuation",
    "--hangul-compatibility-jamo", "--bopomofo-extended",
    "--cjk-strokes", "--katakana-phonetic-extensions",
    "--enclosed-cjk-letters-and-months",
    "--cjk-compatibility",
    "--cjk-unified-ideographs-extension-a",
    "--yijing-hexagram-symbols",
    "--cjk-unified-ideographs", "--yi-syllables",
    "--yi-radicals", "--modifier-tone-letters",
    "--latin-extended-d", "--common-indic-number-forms",
    "--devanagari-extended", "--kayah-li",
    "--hangul-jamo-extended-a", "--myanmar-extended-b",
    "--myanmar-extended-a",)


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
            (["--latf"], "script tags are not selected"),
            (["--latg"], "script tags are not selected"),
            (["--cv77"], "feature tags are not enabled"),
            (["--latin-1-supplement"],
             "no coverage selection"),
            (["--hangul-jamo"], "no coverage selection"),
            (["--myanmar-extended-a"],
             "no coverage selection"),
            (["--profile", "synthesize-new-font"],
             "did you mean 'standalone'?"),
            (["--profile", "polish-existing"],
             "did you mean 'modify'?"),
            (["--profile", "determine-mode"],
             "did you mean 'auto'?"),
            (["--profile", "analyse-font"],
             "there is no analyse-font profile"),
            (["--profile", "rank-font"],
             "there is no rank-font profile"),
            (["--format", "textual-diagnostics"],
             "did you mean 'text'?"),
            (["--format", "machine-readable-json"],
             "did you mean 'json'?"),
            (["--format", "json-report"],
             "did you mean 'json'?"),
            (["--format", "incremental-json"],
             "there is no incremental-json format"),
            (["--format", "enveloped-json"],
             "there is no enveloped-json format"),
            (["--mode", "retain-and-append"],
             "did you mean 'keep-append'?"),
            (["--mode", "discard-and-replace"],
             "did you mean 'replace'?"),
            (["--mode", "merge-all-instructions"],
             "merge-all-instructions does not pick"),
            (["--mode", "coalesce-instructions"],
             "coalesce-instructions does not pick"),
            (["--stab-host-time", "ban-host-time"],
             "did you mean 'forbid'?"),
            (["--stab-host-time", "offset-host-time"],
             "did you mean 'relocate'?"),
            (["--stab-host-time", "warn-host-time"],
             "there is no log-only mode"),
            (["--selector-band", "20fathom"],
             "not fathom"),
            (["--selector-band", "20chain"], "not chain"),
            (["--selector-band", "20barrel"],
             "not barrel"),
            (["--selector-band", "20tablespoon"],
             "not tablespoon"),
            (["--selector-band", "20erg"], "not erg"),
            (["--selector-band", "20dyne"], "not dyne"),
            (["--selector-band", "20poise"], "not poise"),
            (["--selector-band", "20gauss"], "not gauss"),
            (["--selector-band", "20curie"], "not curie"),
            (["--selector-band", "20roentgen"],
             "not roentgen"),
            (["--selector-band", "20stilb"], "not stilb"),
            (["--selector-band", "20horsepower"],
             "not horsepower"),
            (["--selector-band", "20therm"], "not therm"),
            (["--selector-band", "20carat"], "not carat"),
            (["--selector-band", "20slug"], "not slug"),
            (["--selector-band", "20barn"], "not barn"),
            (["--selector-band", "20lustrum"],
             "not lustrum"),
            (["--selector-band", "20shake"], "not shake"),
            (["--selector-band", "20.5fathom"],
             "whole number of funits, without a unit"),
            (["--selector-band", "20.5erg"],
             "whole number of funits, without a unit"),
            (["--selector-band", "20.5shake"],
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
              and len(hints) == 2325)
        enum_hints = truesharp._enum_value_hints()
        check("enum hints present",
              all(enum_hints.get(("--profile", w))
                  == "standalone"
                  for w in ("synthesize-new-font",
                            "draft-font",
                            "prototype-font"))
              and all(enum_hints.get(("--profile", w))
                      == "modify"
                      for w in ("polish-existing",
                                "refine-existing",
                                "improve-existing"))
              and all(enum_hints.get(("--profile", w))
                      == "auto"
                      for w in ("determine-mode",
                                "infer-mode",
                                "guess-mode"))
              and all(enum_hints.get(("--format", w))
                      == "text"
                      for w in ("textual-diagnostics",
                                "prose-report",
                                "narrative-report"))
              and all(enum_hints.get(("--format", w))
                      == "json"
                      for w in ("machine-readable-json",
                                "structured-output",
                                "json-report"))
              and all(enum_hints.get(("--mode", w))
                      == "keep-append"
                      for w in ("retain-and-append",
                                "add-to-existing",
                                "insert-into-existing"))
              and all(enum_hints.get(("--mode", w))
                      == "replace"
                      for w in ("discard-and-replace",
                                "substitute-existing",
                                "swap-existing"))
              and all(enum_hints.get(
                          ("--stab-host-time", w))
                      == "forbid"
                      for w in ("ban-host-time",
                                "block-host-time",
                                "stop-host-time"))
              and all(enum_hints.get(
                          ("--stab-host-time", w))
                      == "relocate"
                      for w in ("offset-host-time",
                                "reposition-host-time",
                                "sidestep-host-time"))
              and len(enum_hints) == 598)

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
              len(cli_config._absent_setting_hints()) == 2214)
        for text, want in (
                ('profile = "synthesize-new-font"\n',
                 "'standalone'"),
                ('profile = "polish-existing"\n',
                 "'modify'"),
                ('profile = "determine-mode"\n',
                 "did you mean 'auto'?"),
                ('profile = "analyse-font"\n',
                 "there is no 'analyse-font' profile"),
                ('format = "textual-diagnostics"\n',
                 "did you mean 'text'?"),
                ('format = "machine-readable-json"\n',
                 "did you mean 'json'?"),
                ('format = "incremental-json"\n',
                 "no incremental-json format"),
                ('format = "enveloped-json"\n',
                 "no enveloped-json format"),
                ('[modify]\nmode = "retain-and-append"\n',
                 "did you mean 'keep-append'?"),
                ('[modify.components]\n'
                 'gasp = "retain-and-append"\n',
                 "gasp supports only"),
                ('[modify]\n'
                 'mode = "discard-and-replace"\n',
                 "did you mean 'replace'?"),
                ('[modify.components]\n'
                 'gasp = "discard-and-replace"\n',
                 "gasp supports only"),
                ('[modify]\n'
                 'mode = "merge-all-instructions"\n',
                 "'merge-all-instructions' does not pick"),
                ('[modify.components]\n'
                 'gasp = "coalesce-instructions"\n',
                 "gasp supports only"),
                ('[modify]\n'
                 'stab_host_time = "ban-host-time"\n',
                 "did you mean 'forbid'?"),
                ('[modify]\n'
                 'stab_host_time = "offset-host-time"\n',
                 "'relocate'"),
                ('[modify]\n'
                 'stab_host_time = "warn-host-time"\n',
                 "no log-only mode")):
            check(f"config enum {text.strip()!r}",
                  want in cfg_error(text), cfg_error(text))
        for value, want in (
                ("20fathom", "not fathom"),
                ("20chain", "not chain"),
                ("20barrel", "not barrel"),
                ("20tablespoon", "not tablespoon"),
                ("20erg", "not erg"),
                ("20dyne", "not dyne"),
                ("20poise", "not poise"),
                ("20gauss", "not gauss"),
                ("20curie", "not curie"),
                ("20roentgen", "not roentgen"),
                ("20stilb", "not stilb"),
                ("20horsepower", "not horsepower"),
                ("20therm", "not therm"),
                ("20carat", "not carat"),
                ("20slug", "not slug"),
                ("20barn", "not barn"),
                ("20lustrum", "not lustrum"),
                ("20shake", "not shake"),
                ("20.5fathom",
                 "whole number, without a unit"),
                ("20.5erg",
                 "whole number, without a unit"),
                ("20.5shake",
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
            "latf", "latg", "cv62", "cv63", "cv64", "cv65",
            "cv66", "cv67", "cv68", "cv69", "cv70", "cv71",
            "cv72", "cv73", "cv74", "cv75", "cv76", "cv77",
            "latin1Supplement", "latinExtendedA",
            "latinExtendedB", "ipaExtensions",
            "spacingModifierLetters",
            "combiningDiacriticalMarks", "greekAndCoptic",
            "cyrillicSupplement", "arabicSupplement",
            "syriacSupplement", "arabicExtendedA",
            "hangulJamo", "ethiopicSupplement",
            "canadianAboriginalSyllabics", "newTaiLue",
            "combiningDiacriticalMarksExtended",
            "cyrillicExtendedB", "georgianExtended",
            "sundaneseSupplement", "vedicExtensions",
            "phoneticExtensions",
            "phoneticExtensionsSupplement",
            "combiningDiacriticalMarksSupplement",
            "latinExtendedAdditional", "greekExtended",
            "superscriptsAndSubscripts",
            "combiningDiacriticalMarksForSymbols",
            "opticalCharacterRecognition",
            "miscellaneousMathematicalSymbolsA",
            "supplementalArrowsA", "supplementalArrowsB",
            "miscellaneousMathematicalSymbolsB",
            "supplementalMathematicalOperators",
            "miscellaneousSymbolsAndArrows",
            "latinExtendedC", "georgianSupplement",
            "ethiopicExtended", "cyrillicExtendedA",
            "supplementalPunctuation",
            "cjkRadicalsSupplement", "kangxiRadicals",
            "ideographicDescriptionCharacters",
            "cjkSymbolsAndPunctuation",
            "hangulCompatibilityJamo", "bopomofoExtended",
            "cjkStrokes", "katakanaPhoneticExtensions",
            "enclosedCjkLettersAndMonths",
            "cjkCompatibility",
            "cjkUnifiedIdeographsExtensionA",
            "yijingHexagramSymbols",
            "cjkUnifiedIdeographs", "yiSyllables",
            "yiRadicals", "modifierToneLetters",
            "latinExtendedD", "commonIndicNumberForms",
            "devanagariExtended", "kayahLi",
            "hangulJamoExtendedA", "myanmarExtendedB",
            "myanmarExtendedA",)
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
        for word in ("latf", "latg", "cv62",
                     "latin1supplement", "ipaextensions",
                     "greekandcoptic", "hanguljamo",
                     "cjkstrokes", "yisyllables", "kayahli",
                     "myanmarextendeda",
                     "devanagariextended"):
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
                ("20fathom", "not fathom"),
                ("20chain", "not chain"),
                ("20barrel", "not barrel"),
                ("20tablespoon", "not tablespoon"),
                ("20erg", "not erg"),
                ("20dyne", "not dyne"),
                ("20poise", "not poise"),
                ("20gauss", "not gauss"),
                ("20curie", "not curie"),
                ("20roentgen", "not roentgen"),
                ("20stilb", "not stilb"),
                ("20horsepower", "not horsepower"),
                ("20therm", "not therm"),
                ("20carat", "not carat"),
                ("20slug", "not slug"),
                ("20barn", "not barn"),
                ("20lustrum", "not lustrum"),
                ("20shake", "not shake"),
                ("20.5fathom",
                 "whole funits, without a unit"),
                ("20.5erg",
                 "whole funits, without a unit"),
                ("20.5shake",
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

        # --- outline-note-lines equivalence ----------------
        # Reference: the pre-compiler162 algorithm (every
        # suggestion pair formatted, then the first ten
        # shown and the remainder counted from the full
        # pair list).
        def reference(summary):
            outline = summary.get("outline") or {}
            lines = []
            ignored = outline.get("ignored_glyphs") or []
            if ignored:
                lines.append(
                    "note: ignored outline item(s) for "
                    "undeclared glyph(s): "
                    f"{truesharp._name_list(ignored, 'ignored_glyphs')} "
                    "(spec 1.1.2(4); check for a mistyped "
                    "glyph name)")
            missing = outline.get("missing_glyphs") or []
            if missing:
                lines.append(
                    "note: declared glyph(s) with no "
                    "outline item: "
                    f"{truesharp._name_list(missing, 'missing_glyphs')} "
                    "(add an item for each, or "
                    "\"contours\": [] for a blank glyph)")
            suggestions = outline.get(
                "glyph_name_suggestions") or \
                truesharp._glyph_name_suggestions(
                    ignored, missing)
            if suggestions:
                pairs = [
                    f"'{item['ignored_glyph']}' -> "
                    f"'{item['missing_glyph']}'"
                    for item in suggestions]
                shown = ", ".join(pairs[:10])
                if len(pairs) > 10:
                    shown += (
                        f", and {len(pairs) - 10} more "
                        "(full list: JSON summary outline."
                        "glyph_name_suggestions)")
                lines.append(
                    f"note: possible rename(s): {shown} "
                    "(the ignored item may be the missing "
                    "declared glyph under a mistyped name; "
                    "suggestion only, nothing was renamed)")
            return lines

        rng = random.Random(162)
        pool = ["space", "spcae", "A", "A-alt", "", "uni0041",
                "glyph,1", "quote'x", "あ", "ﬁ", "space"]
        mismatches = 0
        cases = 0
        for _ in range(500):
            ignored = [rng.choice(pool)
                       for _ in range(rng.randrange(0, 13))]
            missing = [rng.choice(pool)
                       for _ in range(rng.randrange(0, 13))]
            suggestions = [{
                "ignored_glyph": rng.choice(pool),
                "missing_glyph": rng.choice(pool),
                "match": rng.choice(
                    ["case-or-separator-only",
                     "similar-spelling"]),
            } for _ in range(rng.choice(
                [0, 1, 2, 9, 10, 11, 12, 30]))]
            summary = {"outline": {
                "ignored_glyphs": ignored,
                "missing_glyphs": missing,
                "glyph_name_suggestions": suggestions}}
            cases += 1
            if truesharp._outline_note_lines(summary) \
                    != reference(summary):
                mismatches += 1
        # Boundary and large cases: no outline at all,
        # ignored/missing only, exactly ten and eleven
        # suggestions, empty-name suggestions, and 2,588
        # suggestions with and without ignored/missing
        # lists of the same size.
        def sugg(n):
            return [{"ignored_glyph": f"spcae{i}",
                     "missing_glyph": f"space{i}",
                     "match": "similar-spelling"}
                    for i in range(n)]

        for summary in (
                {},
                {"outline": {}},
                {"outline": {"ignored_glyphs": ["spcae"],
                             "missing_glyphs": ["space"]}},
                {"outline": {
                    "glyph_name_suggestions": sugg(10)}},
                {"outline": {
                    "glyph_name_suggestions": sugg(11)}},
                {"outline": {"glyph_name_suggestions": [
                    {"ignored_glyph": "",
                     "missing_glyph": "",
                     "match": "similar-spelling"}] * 11}},
                {"outline": {
                    "glyph_name_suggestions": sugg(2588)}},
                {"outline": {
                    "ignored_glyphs":
                        [f"ig{i}" for i in range(2588)],
                    "missing_glyphs":
                        [f"mg{i}" for i in range(2588)],
                    "glyph_name_suggestions": sugg(2588)}}):
            cases += 1
            if truesharp._outline_note_lines(summary) \
                    != reference(summary):
                mismatches += 1
        check(f"outline-note-lines equivalence {cases} cases",
              mismatches == 0 and cases == 508,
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
    print(f"test_compiler162_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
