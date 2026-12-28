#!/usr/bin/env python3
"""compiler161 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- CLI argument slips beyond compiler160 name the fix or the
  concrete absence: further OpenType script tags (--bng2/
  --diac/--gujr2/--han2/--lao2/--mcre/--mly2/--mro2/--nko2/
  --shrd/--vai2), further feature tags (--cv46..--cv61),
  CSS/SVG text properties (--font-variant-math/--text-anchor/
  --dominant-baseline/--alignment-baseline/--baseline-shift/
  --glyph-orientation-horizontal/-vertical), and Unicode-block
  coverage words (--linear-b-syllabary/--linear-b-ideograms/
  --aegean-numbers/--ancient-greek-numbers/--ancient-symbols/
  --phaistos-disc/--lycian/--lydian/--carian/
  --old-south-arabian/--old-north-arabian/--manichaean/
  --old-turkic/--old-hungarian/--hanifi-rohingya/
  --rumi-numeral-symbols/--yezidi/--arabic-extended-b/
  --devanagari-extended-a/--znamenny-musical-notation/
  --cypro-minoan/--old-uyghur/--tangut/--tangut-components/
  --khitan-small-script/--nushu/--shorthand-format-controls/
  --znamenny/--musical-symbols/
  --ancient-greek-musical-notation/
  --byzantine-musical-symbols/--counting-rod-numerals/
  --mathematical-alphanumeric-symbols/--mahjong-tiles/
  --domino-tiles/--playing-cards/
  --enclosed-alphanumeric-supplement/
  --enclosed-ideographic-supplement/
  --miscellaneous-symbols-and-pictographs/
  --transport-and-map-symbols/--alchemical-symbols/
  --geometric-shapes-extended/--supplemental-arrows-c/
  --supplemental-symbols-and-pictographs/--chess-symbols/
  --symbols-and-pictographs-extended-a).  Enum slips:
  --profile construct-font/fashion-font/devise-font
  -> standalone, touch-up-existing/fix-existing/
  revamp-existing -> modify, deduce-profile/guess-profile/
  sniff-profile -> auto, evaluate-font/rate-font/grade-font/
  judge-font name the distinction; --format
  summary-diagnostics/report-diagnostics/display-diagnostics
  -> text, summary-json/result-json/output-json -> json,
  line-delimited-json/batched-json/paginated-json name the
  absence of that framing; --mode append-new-instructions/
  insert-new-instructions/add-extra-instructions
  -> keep-append, replace-all-instructions/
  swap-all-instructions/clear-and-replace -> replace,
  meld-instructions/join-instructions/knit-instructions/
  weave-instructions name both modes; --stab-host-time
  prevent-host-time/prohibit-host-time/veto-host-time
  -> forbid, transfer-host-time/carry-host-time/
  haul-host-time -> relocate, log-host-time/alert-only/
  notify-only name the absence of a log-only mode.
  --selector-band further data, rate, mass, power, time,
  frequency, volume, energy, pressure, amount, electrical,
  and speed units (20nibble/20baud/20ybps/20gigagram/
  20picowatt/20kilosecond/20femtohertz/20femtoliter/
  20gallon/20calorie/20kilopascal/20mole/20microfarad/
  20henry/20ampere/20decibel/20kph/20knot) and a decimal
  with such a unit (20.5nibble/20.5knot/20.5ampere) name
  their fix.  Unrelated slips keep the stock message
  (--bogus, --format yaml, --mode preserve,
  --stab-host-time ignore/tolerate, --selector-band
  inf/twenty).
- Config TOML slips at the same level: the absent
  settings above at both levels (shared
  _absent_setting_hint), the enum slips above (gasp
  included for append-new-instructions,
  replace-all-instructions, and
  meld-instructions/weave-instructions), and quoted
  selector_band units/spellings as on the CLI.
- Outline JSON slips: the script-tag/feature-tag/CSS
  (camelCase)/coverage (camelCase) fields at top level,
  item level, and beside x/y/onCurve at vertex level;
  kind words bng2/vai2/cv46/fontvariantmath/textanchor/
  linearbsyllabary/musicalsymbols/chesssymbols/tangut/
  nushu/lycian/znamenny (type field, array vertex, and
  the onCurve string value); and string coordinates with
  the units/spellings above.  Codes stay TH070.
- Performance, result unchanged: _reference_counts
  collects the glyph count in the category scan itself
  instead of a glyph-count generator sum after it (the
  removable gids stay a list comprehension, which
  measured faster than collecting them in the scan);
  every count and the category insertion order are
  unchanged.
  Equivalence with the pre-compiler161 algorithm is
  pinned below (random references, duplicate categories,
  tuple/set categories, duplicate/descending gids, empty
  and 2,588-reference cases included, counts and
  category order compared whole); measured values are
  in the compiler161 system-D report, this suite pins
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

NEW_FLAGS = (
    "--bng2", "--diac", "--gujr2", "--han2", "--lao2",
    "--mcre", "--mly2", "--mro2", "--nko2", "--shrd",
    "--vai2", "--cv46", "--cv47", "--cv48", "--cv49",
    "--cv50", "--cv51", "--cv52", "--cv53", "--cv54",
    "--cv55", "--cv56", "--cv57", "--cv58", "--cv59",
    "--cv60", "--cv61", "--font-variant-math",
    "--text-anchor", "--dominant-baseline",
    "--alignment-baseline", "--baseline-shift",
    "--glyph-orientation-horizontal",
    "--glyph-orientation-vertical",
    "--linear-b-syllabary", "--linear-b-ideograms",
    "--aegean-numbers", "--ancient-greek-numbers",
    "--ancient-symbols", "--phaistos-disc", "--lycian",
    "--lydian", "--carian", "--old-south-arabian",
    "--old-north-arabian", "--manichaean", "--old-turkic",
    "--old-hungarian", "--hanifi-rohingya",
    "--rumi-numeral-symbols", "--yezidi",
    "--arabic-extended-b", "--devanagari-extended-a",
    "--znamenny-musical-notation", "--cypro-minoan",
    "--old-uyghur", "--tangut", "--tangut-components",
    "--khitan-small-script", "--nushu",
    "--shorthand-format-controls", "--znamenny",
    "--musical-symbols",
    "--ancient-greek-musical-notation",
    "--byzantine-musical-symbols",
    "--counting-rod-numerals",
    "--mathematical-alphanumeric-symbols",
    "--mahjong-tiles", "--domino-tiles", "--playing-cards",
    "--enclosed-alphanumeric-supplement",
    "--enclosed-ideographic-supplement",
    "--miscellaneous-symbols-and-pictographs",
    "--transport-and-map-symbols", "--alchemical-symbols",
    "--geometric-shapes-extended", "--supplemental-arrows-c",
    "--supplemental-symbols-and-pictographs",
    "--chess-symbols",
    "--symbols-and-pictographs-extended-a",)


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
            (["--bng2"], "script tags are not selected"),
            (["--vai2"], "script tags are not selected"),
            (["--cv61"], "feature tags are not enabled"),
            (["--font-variant-math"],
             "CSS text-layout properties"),
            (["--text-anchor"], "does not lay out text"),
            (["--linear-b-syllabary"],
             "no coverage selection"),
            (["--musical-symbols"], "no coverage selection"),
            (["--symbols-and-pictographs-extended-a"],
             "no coverage selection"),
            (["--profile", "construct-font"],
             "did you mean 'standalone'?"),
            (["--profile", "touch-up-existing"],
             "did you mean 'modify'?"),
            (["--profile", "deduce-profile"],
             "did you mean 'auto'?"),
            (["--profile", "evaluate-font"],
             "there is no evaluate-font profile"),
            (["--profile", "judge-font"],
             "there is no judge-font profile"),
            (["--format", "summary-diagnostics"],
             "did you mean 'text'?"),
            (["--format", "summary-json"],
             "did you mean 'json'?"),
            (["--format", "output-json"],
             "did you mean 'json'?"),
            (["--format", "line-delimited-json"],
             "there is no line-delimited-json format"),
            (["--format", "paginated-json"],
             "there is no paginated-json format"),
            (["--mode", "append-new-instructions"],
             "did you mean 'keep-append'?"),
            (["--mode", "replace-all-instructions"],
             "did you mean 'replace'?"),
            (["--mode", "meld-instructions"],
             "meld-instructions does not pick a mode"),
            (["--mode", "weave-instructions"],
             "weave-instructions does not pick a mode"),
            (["--stab-host-time", "prevent-host-time"],
             "did you mean 'forbid'?"),
            (["--stab-host-time", "transfer-host-time"],
             "did you mean 'relocate'?"),
            (["--stab-host-time", "log-host-time"],
             "there is no log-only mode"),
            (["--selector-band", "20nibble"], "not nibble"),
            (["--selector-band", "20baud"], "not baud"),
            (["--selector-band", "20ybps"], "not ybps"),
            (["--selector-band", "20gigagram"],
             "not gigagram"),
            (["--selector-band", "20picowatt"],
             "not picowatt"),
            (["--selector-band", "20kilosecond"],
             "not kilosecond"),
            (["--selector-band", "20femtohertz"],
             "not femtohertz"),
            (["--selector-band", "20femtoliter"],
             "not femtoliter"),
            (["--selector-band", "20gallon"], "not gallon"),
            (["--selector-band", "20calorie"],
             "not calorie"),
            (["--selector-band", "20kilopascal"],
             "not kilopascal"),
            (["--selector-band", "20mole"], "not mole"),
            (["--selector-band", "20microfarad"],
             "not microfarad"),
            (["--selector-band", "20henry"], "not henry"),
            (["--selector-band", "20ampere"], "not ampere"),
            (["--selector-band", "20decibel"],
             "not decibel"),
            (["--selector-band", "20kph"], "not kph"),
            (["--selector-band", "20knot"], "not knot"),
            (["--selector-band", "20.5nibble"],
             "whole number of funits, without a unit"),
            (["--selector-band", "20.5knot"],
             "whole number of funits, without a unit"),
            (["--selector-band", "20.5ampere"],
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
              and len(hints) == 1685)
        enum_hints = truesharp._enum_value_hints()
        check("enum hints present",
              all(enum_hints.get(("--profile", w))
                  == "standalone"
                  for w in ("construct-font",
                            "fashion-font",
                            "devise-font"))
              and all(enum_hints.get(("--profile", w))
                      == "modify"
                      for w in ("touch-up-existing",
                                "fix-existing",
                                "revamp-existing"))
              and all(enum_hints.get(("--profile", w))
                      == "auto"
                      for w in ("deduce-profile",
                                "guess-profile",
                                "sniff-profile"))
              and all(enum_hints.get(("--format", w))
                      == "text"
                      for w in ("summary-diagnostics",
                                "report-diagnostics",
                                "display-diagnostics"))
              and all(enum_hints.get(("--format", w))
                      == "json"
                      for w in ("summary-json",
                                "result-json",
                                "output-json"))
              and all(enum_hints.get(("--mode", w))
                      == "keep-append"
                      for w in ("append-new-instructions",
                                "insert-new-instructions",
                                "add-extra-instructions"))
              and all(enum_hints.get(("--mode", w))
                      == "replace"
                      for w in ("replace-all-instructions",
                                "swap-all-instructions",
                                "clear-and-replace"))
              and all(enum_hints.get(
                          ("--stab-host-time", w))
                      == "forbid"
                      for w in ("prevent-host-time",
                                "prohibit-host-time",
                                "veto-host-time"))
              and all(enum_hints.get(
                          ("--stab-host-time", w))
                      == "relocate"
                      for w in ("transfer-host-time",
                                "carry-host-time",
                                "haul-host-time"))
              and len(enum_hints) == 382)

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
              len(cli_config._absent_setting_hints()) == 1574)
        for text, want in (
                ('profile = "construct-font"\n',
                 "'standalone'"),
                ('profile = "touch-up-existing"\n',
                 "'modify'"),
                ('profile = "deduce-profile"\n',
                 "did you mean 'auto'?"),
                ('profile = "evaluate-font"\n',
                 "there is no 'evaluate-font' profile"),
                ('format = "summary-diagnostics"\n',
                 "did you mean 'text'?"),
                ('format = "summary-json"\n',
                 "did you mean 'json'?"),
                ('format = "line-delimited-json"\n',
                 "no line-delimited-json format"),
                ('format = "paginated-json"\n',
                 "no paginated-json format"),
                ('[modify]\nmode = "append-new-instructions"\n',
                 "did you mean 'keep-append'?"),
                ('[modify.components]\n'
                 'gasp = "append-new-instructions"\n',
                 "gasp supports only"),
                ('[modify]\n'
                 'mode = "replace-all-instructions"\n',
                 "did you mean 'replace'?"),
                ('[modify.components]\n'
                 'gasp = "replace-all-instructions"\n',
                 "gasp supports only"),
                ('[modify]\nmode = "meld-instructions"\n',
                 "'meld-instructions' does not pick"),
                ('[modify.components]\n'
                 'gasp = "weave-instructions"\n',
                 "gasp supports only"),
                ('[modify]\n'
                 'stab_host_time = "prevent-host-time"\n',
                 "did you mean 'forbid'?"),
                ('[modify]\n'
                 'stab_host_time = "transfer-host-time"\n',
                 "'relocate'"),
                ('[modify]\nstab_host_time = "log-host-time"\n',
                 "no log-only mode")):
            check(f"config enum {text.strip()!r}",
                  want in cfg_error(text), cfg_error(text))
        for value, want in (
                ("20nibble", "not nibble"),
                ("20baud", "not baud"),
                ("20ybps", "not ybps"),
                ("20gigagram", "not gigagram"),
                ("20picowatt", "not picowatt"),
                ("20kilosecond", "not kilosecond"),
                ("20femtohertz", "not femtohertz"),
                ("20femtoliter", "not femtoliter"),
                ("20gallon", "not gallon"),
                ("20calorie", "not calorie"),
                ("20kilopascal", "not kilopascal"),
                ("20mole", "not mole"),
                ("20microfarad", "not microfarad"),
                ("20henry", "not henry"),
                ("20ampere", "not ampere"),
                ("20decibel", "not decibel"),
                ("20kph", "not kph"),
                ("20knot", "not knot"),
                ("20.5nibble",
                 "whole number, without a unit"),
                ("20.5knot",
                 "whole number, without a unit"),
                ("20.5ampere",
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
            "bng2", "diac", "gujr2", "han2", "lao2", "mcre",
            "mly2", "mro2", "nko2", "shrd", "vai2", "cv46",
            "cv47", "cv48", "cv49", "cv50", "cv51", "cv52",
            "cv53", "cv54", "cv55", "cv56", "cv57", "cv58",
            "cv59", "cv60", "cv61", "fontVariantMath",
            "textAnchor", "dominantBaseline",
            "alignmentBaseline", "baselineShift",
            "glyphOrientationHorizontal",
            "glyphOrientationVertical", "linearBSyllabary",
            "linearBIdeograms", "aegeanNumbers",
            "ancientGreekNumbers", "ancientSymbols",
            "phaistosDisc", "lycian", "lydian", "carian",
            "oldSouthArabian", "oldNorthArabian",
            "manichaean", "oldTurkic", "oldHungarian",
            "hanifiRohingya", "rumiNumeralSymbols", "yezidi",
            "arabicExtendedB", "devanagariExtendedA",
            "znamennyMusicalNotation", "cyproMinoan",
            "oldUyghur", "tangut", "tangutComponents",
            "khitanSmallScript", "nushu",
            "shorthandFormatControls", "znamenny",
            "musicalSymbols", "ancientGreekMusicalNotation",
            "byzantineMusicalSymbols", "countingRodNumerals",
            "mathematicalAlphanumericSymbols", "mahjongTiles",
            "dominoTiles", "playingCards",
            "enclosedAlphanumericSupplement",
            "enclosedIdeographicSupplement",
            "miscellaneousSymbolsAndPictographs",
            "transportAndMapSymbols", "alchemicalSymbols",
            "geometricShapesExtended", "supplementalArrowsC",
            "supplementalSymbolsAndPictographs",
            "chessSymbols", "symbolsAndPictographsExtendedA",)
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
        for word in ("bng2", "vai2", "cv46",
                     "fontvariantmath", "textanchor",
                     "linearbsyllabary", "musicalsymbols",
                     "chesssymbols", "tangut", "nushu",
                     "lycian", "znamenny"):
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
                ("20nibble", "not nibble"),
                ("20baud", "not baud"),
                ("20ybps", "not ybps"),
                ("20gigagram", "not gigagram"),
                ("20picowatt", "not picowatt"),
                ("20kilosecond", "not kilosecond"),
                ("20femtohertz", "not femtohertz"),
                ("20femtoliter", "not femtoliter"),
                ("20gallon", "not gallon"),
                ("20calorie", "not calorie"),
                ("20kilopascal", "not kilopascal"),
                ("20mole", "not mole"),
                ("20microfarad", "not microfarad"),
                ("20henry", "not henry"),
                ("20ampere", "not ampere"),
                ("20decibel", "not decibel"),
                ("20kph", "not kph"),
                ("20knot", "not knot"),
                ("20.5nibble",
                 "whole funits, without a unit"),
                ("20.5knot",
                 "whole funits, without a unit"),
                ("20.5ampere",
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

        # --- reference-counts equivalence -------------------
        # Reference: the pre-compiler161 algorithm (a
        # removable-gid list comprehension before the
        # category scan, a glyph-count generator sum
        # after it, empty/single-category lists counted
        # directly, multi-category through the
        # sorted-dedup cache, pasteable count as one set
        # updated in place).
        def reference(references, target_gids):
            removable = [r["gid"] for r in references
                         if r.get("removable")]
            categories = {}
            dedup_cache = {}
            for r in references:
                cats = r.get("categories") or []
                if type(cats) in (list, tuple):
                    if len(cats) == 1:
                        cat = cats[0]
                        try:
                            categories[cat] += 1
                        except KeyError:
                            categories[cat] = 1
                        continue
                    if not cats:
                        continue
                    if dedup_cache is not None:
                        key = tuple(cats)
                        dedup = dedup_cache.get(key)
                        if dedup is None:
                            dedup = sorted(set(cats))
                            if len(dedup_cache) < 128:
                                dedup_cache[key] = dedup
                            else:
                                dedup_cache = None
                        cats = dedup
                    else:
                        cats = sorted(set(cats))
                else:
                    cats = sorted(set(cats))
                for cat in cats:
                    try:
                        categories[cat] += 1
                    except KeyError:
                        categories[cat] = 1
            if removable:
                union = set(removable)
                union.update(target_gids or [])
                paste_count = len(union)
            else:
                paste_count = 0
            return {
                "glyph_reference_count": sum(
                    1 for r in references
                    if r.get("kind") == "glyph"),
                "removable_reference_count": len(removable),
                "not_removable_reference_count":
                    len(references) - len(removable),
                "categories": categories,
                "pasteable_glyph_count": paste_count,
            }

        rng = random.Random(161)
        mismatches = 0
        cases = 0
        for _ in range(500):
            references = []
            for i in range(rng.randrange(0, 60)):
                references.append({
                    "label": f"glyph {i}",
                    "categories": rng.choice(
                        [[], ["fpgm"], ["cvt", "fpgm"],
                         ["fpgm", "cvt", "fpgm"],
                         ("storage", "cvt"),
                         {"fpgm", "cvt"}, None,
                         ["x", "x", "x"]]),
                    "kind": rng.choice(
                        ["glyph", "prep", "fpgm"]),
                    "removable": rng.random() < 0.5,
                    # Duplicate and descending gids.
                    "gid": rng.randrange(30),
                    "reasons": [],
                })
            targets = rng.choice(
                [None, [], [1, 2, 2, 7],
                 list(range(50, 0, -1)),
                 list(range(20)), list(range(21))])
            cases += 1
            got = truesharp._reference_counts(
                references, targets)
            want = reference(references, targets)
            if got != want or list(
                    got["categories"].items()) != list(
                        want["categories"].items()):
                mismatches += 1
        # Boundary and large cases: empty, one removable,
        # nothing removable with a large target list,
        # duplicate gids collapsing the pasteable list,
        # and 2,588 references in the single-category,
        # multi-category, and no-category shapes.
        for references, targets in (
                ([], None),
                ([{"label": "glyph 0", "categories": [],
                   "kind": "glyph", "removable": True,
                   "gid": 0, "reasons": []}], None),
                ([{"label": f"glyph {i}",
                   "categories": ["prep"], "kind": "prep",
                   "removable": False, "gid": i,
                   "reasons": []} for i in range(2588)],
                 list(range(2588))),
                ([{"label": f"glyph {i}",
                   "categories": [], "kind": "glyph",
                   "removable": True, "gid": i % 10,
                   "reasons": []} for i in range(2588)],
                 [1, 2]),
                ([{"label": f"glyph {i}",
                   "categories": ["fpgm"], "kind": "glyph",
                   "removable": i % 2 == 0,
                   "gid": 2588 - i,
                   "reasons": []}
                  for i in range(2588)], [1, 2]),
                ([{"label": f"glyph {i}",
                   "categories": ["cvt", "fpgm"],
                   "kind": "glyph", "removable": True,
                   "gid": i, "reasons": []}
                  for i in range(2588)], [1, 2])):
            cases += 1
            got = truesharp._reference_counts(
                references, targets)
            want = reference(references, targets)
            if got != want or list(
                    got["categories"].items()) != list(
                        want["categories"].items()):
                mismatches += 1
        check(f"reference-counts equivalence {cases} cases",
              mismatches == 0 and cases == 506,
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
    print(f"test_compiler161_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
