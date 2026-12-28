#!/usr/bin/env python3
"""compiler158 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- CLI argument slips beyond compiler157 name the fix or the
  concrete absence: further OpenType script tags (--geok/
  --newa/--olch/--orkh/--osge/--osma (was --format)/--palm/
  --pauc/--perm/--phag/--phlp (was --help)/--phnx/--plrd/
  --prti/--rjng/--runr/--samr/--sarb/--saur/--sgnw/--shaw/
  --sind/--sora (was --format)/--sund/--sylo/--syrc/--tagb/
  --tale/--talu/--tang/--tavt/--tfng/--thaa/--tirh/--tnsa/
  --ugaa), further feature tags (--ss11..--ss18,
  --cv08..--cv15), CSS text-layout properties
  (--text-underline, --text-emphasis-skip/-skip-ink,
  --overflow-anchor/-block/-inline, --hyphenate-character,
  --white-space-collapse, --text-combine-upright,
  --ruby-merge, --font-variant-alternates), Unicode-block
  coverage words (--mongolian/--sinhala/--oriya/
  --cjk-unified/--combining-diacritical/--superscripts/
  --subscripts/--small-form-variants/
  --arabic-presentation/--runic), and custom variation
  axes (--EDPT/--EHLT/--XROT/--YROT/--ZROT/--BLED/--SCAN).
  Enum slips: --profile craft-new-font/produce-new-font/
  create-fresh-font -> standalone, fix-existing-font/
  tweak-existing/adjust-existing/repair-font/mend-font
  -> modify, pick-font/select-font/choose-profile/
  auto-select/auto-pick -> auto, examine/examine-font/
  analyze/analyze-font/report/verify-font name the
  distinction; --format readable-diagnostics/
  human-diagnostics/text-diagnostics -> text,
  json-diagnostics/single-object -> json, minified-json/
  array-json/json-list name the absence of that framing;
  --mode add-instructions/insert-instructions/append-all
  -> keep-append, swap-instructions/discard-existing
  -> replace, combine-instructions/consolidate/guard/
  protect name both modes; --stab-host-time
  bar-coexistence/veto-coexistence/prevent-coexistence
  -> forbid, bump-host-time/nudge-host-time/
  yield-host-time -> relocate, note-only/record-only/
  flag-only name the absence of a log-only mode.
  --selector-band further binary/spelled-out data,
  length, volume, mass, electrical, time, and frequency
  units (20zebibit/20kilobit/20femtometer/20microliter/
  20nanogram/20nanovolt/20milliwatt/20millisecond/
  20gigahertz) and a decimal with such a unit
  (20.5zebibit/20.5kilobit/20.5gigahertz) name their fix.
  Unrelated slips keep the stock message (--bogus,
  --format yaml, --mode preserve, --stab-host-time
  ignore/tolerate, --selector-band inf/twenty).
- Config TOML slips at the same level: the absent
  settings above at both levels (shared
  _absent_setting_hint; EDPT by its normalized key edpt),
  the enum slips above (gasp included for
  add-instructions, swap-instructions, and
  combine-instructions/guard), and quoted selector_band
  units/spellings as on the CLI.
- Outline JSON slips: the script-tag/feature-tag/CSS
  (camelCase)/coverage (camelCase)/axis (both cases)
  fields at top level, item level, and beside x/y/onCurve
  at vertex level; kind words geok/ugaa/ss11/cv08/edpt/
  xrot/cjkunified/smallformvariants/textunderline/
  overflowanchor/mongolian/runic (type field, array
  vertex, and the onCurve string value); and string
  coordinates with the units/spellings above.  Codes
  stay TH070.
- Performance, result unchanged: _references_hint counts
  the pasteable union before sorting it, and does not
  build it when nothing is removable; only a snippet of
  at most 20 entries is ever shown, so the sorted list
  was paid for a size check alone on a real font's
  thousands of removable gids.  Equivalence with the
  pre-compiler158 algorithm is pinned below (random
  references, duplicate/descending gids, the 20/21
  boundary, and a 2,588-reference case included);
  measured values are in the compiler158 system-D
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
    "--geok", "--newa", "--olch", "--orkh", "--osge",
    "--osma", "--palm", "--pauc", "--perm", "--phag",
    "--phlp", "--phnx", "--plrd", "--prti", "--rjng",
    "--runr", "--samr", "--sarb", "--saur", "--sgnw",
    "--shaw", "--sind", "--sora", "--sund", "--sylo",
    "--syrc", "--tagb", "--tale", "--talu", "--tang",
    "--tavt", "--tfng", "--thaa", "--tirh", "--tnsa",
    "--ugaa",
    "--ss11", "--ss12", "--ss13", "--ss14", "--ss15",
    "--ss16", "--ss17", "--ss18", "--cv08", "--cv09",
    "--cv10", "--cv11", "--cv12", "--cv13", "--cv14",
    "--cv15",
    "--text-underline", "--text-emphasis-skip",
    "--text-emphasis-skip-ink", "--overflow-anchor",
    "--overflow-block", "--overflow-inline",
    "--hyphenate-character", "--white-space-collapse",
    "--text-combine-upright", "--ruby-merge",
    "--font-variant-alternates",
    "--mongolian", "--sinhala", "--oriya",
    "--cjk-unified", "--combining-diacritical",
    "--superscripts", "--subscripts",
    "--small-form-variants", "--arabic-presentation",
    "--runic",
    "--EDPT", "--EHLT", "--XROT", "--YROT", "--ZROT",
    "--BLED", "--SCAN")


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
            (["--geok"], "script tags are not selected",
             None),
            (["--osma"], "script tags are not selected",
             "did you mean --format?"),
            (["--phlp"], "script tags are not selected",
             "did you mean --help?"),
            (["--sora"], "script tags are not selected",
             "did you mean --format?"),
            (["--ss11"], "feature tags are not enabled",
             None),
            (["--cv15"], "feature tags are not enabled",
             None),
            (["--text-underline"],
             "CSS text-layout properties", None),
            (["--overflow-anchor"],
             "does not lay out text", None),
            (["--mongolian"], "no coverage selection",
             None),
            (["--runic"], "no coverage selection", None),
            (["--EDPT"], "variation axes are not selected",
             None),
            (["--profile", "craft-new-font"],
             "did you mean 'standalone'?", None),
            (["--profile", "fix-existing-font"],
             "did you mean 'modify'?", None),
            (["--profile", "pick-font"],
             "did you mean 'auto'?", None),
            (["--profile", "examine"],
             "there is no examine profile", None),
            (["--profile", "verify-font"],
             "there is no verify-font profile", None),
            (["--format", "readable-diagnostics"],
             "did you mean 'text'?", None),
            (["--format", "json-diagnostics"],
             "did you mean 'json'?", None),
            (["--format", "single-object"],
             "did you mean 'json'?", None),
            (["--format", "minified-json"],
             "there is no minified-json format", None),
            (["--format", "json-list"],
             "there is no json-list format", None),
            (["--mode", "add-instructions"],
             "did you mean 'keep-append'?", None),
            (["--mode", "swap-instructions"],
             "did you mean 'replace'?", None),
            (["--mode", "combine-instructions"],
             "combine-instructions does not pick a mode",
             None),
            (["--mode", "guard"],
             "guard does not pick a mode", None),
            (["--stab-host-time", "bar-coexistence"],
             "did you mean 'forbid'?", None),
            (["--stab-host-time", "bump-host-time"],
             "did you mean 'relocate'?", None),
            (["--stab-host-time", "note-only"],
             "there is no log-only mode", None),
            (["--selector-band", "20zebibit"],
             "not zebibit", None),
            (["--selector-band", "20kilobit"],
             "not kilobit", None),
            (["--selector-band", "20femtometer"],
             "not femtometer", None),
            (["--selector-band", "20microliter"],
             "not microliter", None),
            (["--selector-band", "20nanogram"],
             "not nanogram", None),
            (["--selector-band", "20nanovolt"],
             "not nanovolt", None),
            (["--selector-band", "20milliwatt"],
             "not milliwatt", None),
            (["--selector-band", "20millisecond"],
             "not millisecond", None),
            (["--selector-band", "20gigahertz"],
             "not gigahertz", None),
            (["--selector-band", "20.5zebibit"],
             "whole number of funits, without a unit",
             None),
            (["--selector-band", "20.5kilobit"],
             "whole number of funits, without a unit",
             None),
            (["--selector-band", "20.5gigahertz"],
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
              and len(hints) == 1765)
        enum_hints = truesharp._enum_value_hints()
        check("enum hints present",
              all(enum_hints.get(("--profile", w))
                  == "standalone"
                  for w in ("craft-new-font",
                            "produce-new-font",
                            "create-fresh-font"))
              and all(enum_hints.get(("--profile", w))
                      == "modify"
                      for w in ("fix-existing-font",
                                "tweak-existing",
                                "adjust-existing",
                                "repair-font",
                                "mend-font"))
              and all(enum_hints.get(("--profile", w))
                      == "auto"
                      for w in ("pick-font",
                                "select-font",
                                "choose-profile",
                                "auto-select",
                                "auto-pick"))
              and all(enum_hints.get(("--format", w))
                      == "text"
                      for w in ("readable-diagnostics",
                                "human-diagnostics",
                                "text-diagnostics"))
              and all(enum_hints.get(("--format", w))
                      == "json"
                      for w in ("json-diagnostics",
                                "single-object"))
              and all(enum_hints.get(("--mode", w))
                      == "keep-append"
                      for w in ("add-instructions",
                                "insert-instructions",
                                "append-all"))
              and all(enum_hints.get(("--mode", w))
                      == "replace"
                      for w in ("swap-instructions",
                                "discard-existing"))
              and all(enum_hints.get(
                          ("--stab-host-time", w))
                      == "forbid"
                      for w in ("bar-coexistence",
                                "veto-coexistence",
                                "prevent-coexistence"))
              and all(enum_hints.get(
                          ("--stab-host-time", w))
                      == "relocate"
                      for w in ("bump-host-time",
                                "nudge-host-time",
                                "yield-host-time"))
              and len(enum_hints) == 409)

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
              len(cli_config._absent_setting_hints()) == 1654)
        # The EDPT axis tag in its own case.
        check("config EDPT case",
              "no edpt setting" in cfg_error("EDPT = true\n"))
        for text, want in (
                ('profile = "craft-new-font"\n',
                 "'standalone'"),
                ('profile = "fix-existing-font"\n',
                 "'modify'"),
                ('profile = "pick-font"\n',
                 "did you mean 'auto'?"),
                ('profile = "examine"\n',
                 "there is no 'examine' profile"),
                ('format = "readable-diagnostics"\n',
                 "did you mean 'text'?"),
                ('format = "json-diagnostics"\n',
                 "did you mean 'json'?"),
                ('format = "minified-json"\n',
                 "no minified-json format"),
                ('format = "json-list"\n',
                 "no json-list format"),
                ('[modify]\nmode = "add-instructions"\n',
                 "did you mean 'keep-append'?"),
                ('[modify.components]\n'
                 'gasp = "add-instructions"\n',
                 "gasp supports only"),
                ('[modify]\nmode = "swap-instructions"\n',
                 "did you mean 'replace'?"),
                ('[modify.components]\n'
                 'gasp = "swap-instructions"\n',
                 "gasp supports only"),
                ('[modify]\n'
                 'mode = "combine-instructions"\n',
                 "'combine-instructions' does not pick"),
                ('[modify.components]\ngasp = "guard"\n',
                 "gasp supports only"),
                ('[modify]\n'
                 'stab_host_time = "bar-coexistence"\n',
                 "did you mean 'forbid'?"),
                ('[modify]\n'
                 'stab_host_time = "bump-host-time"\n',
                 "'relocate'"),
                ('[modify]\nstab_host_time = "note-only"\n',
                 "no log-only mode")):
            check(f"config enum {text.strip()!r}",
                  want in cfg_error(text), cfg_error(text))
        for value, want in (
                ("20zebibit", "not zebibit"),
                ("20kilobit", "not kilobit"),
                ("20femtometer", "not femtometer"),
                ("20microliter", "not microliter"),
                ("20nanogram", "not nanogram"),
                ("20nanovolt", "not nanovolt"),
                ("20milliwatt", "not milliwatt"),
                ("20millisecond", "not millisecond"),
                ("20gigahertz", "not gigahertz"),
                ("20.5zebibit",
                 "whole number, without a unit"),
                ("20.5kilobit",
                 "whole number, without a unit"),
                ("20.5gigahertz",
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
            "geok", "newa", "olch", "orkh", "osge",
            "osma", "palm", "pauc", "perm", "phag",
            "phlp", "phnx", "plrd", "prti", "rjng",
            "runr", "samr", "sarb", "saur", "sgnw",
            "shaw", "sind", "sora", "sund", "sylo",
            "syrc", "tagb", "tale", "talu", "tang",
            "tavt", "tfng", "thaa", "tirh", "tnsa",
            "ugaa",
            "ss11", "ss12", "ss13", "ss14", "ss15",
            "ss16", "ss17", "ss18", "cv08", "cv09",
            "cv10", "cv11", "cv12", "cv13", "cv14",
            "cv15",
            "textUnderline", "textEmphasisSkip",
            "textEmphasisSkipInk", "overflowAnchor",
            "overflowBlock", "overflowInline",
            "hyphenateCharacter", "whiteSpaceCollapse",
            "textCombineUpright", "rubyMerge",
            "fontVariantAlternates",
            "mongolian", "sinhala", "oriya",
            "cjkUnified", "combiningDiacritical",
            "superscripts", "subscripts",
            "smallFormVariants", "arabicPresentation",
            "runic",
            "EDPT", "EHLT", "XROT", "YROT", "ZROT",
            "BLED", "SCAN",
            "edpt", "ehlt", "xrot", "yrot", "zrot",
            "bled", "scan")
        assert len(fields) == 87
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
        for word in ("geok", "ugaa", "ss11", "cv08",
                     "edpt", "xrot", "cjkunified",
                     "smallformvariants", "textunderline",
                     "overflowanchor", "mongolian",
                     "runic"):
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
                ("20zebibit", "not zebibit"),
                ("20kilobit", "not kilobit"),
                ("20femtometer", "not femtometer"),
                ("20microliter", "not microliter"),
                ("20nanogram", "not nanogram"),
                ("20nanovolt", "not nanovolt"),
                ("20milliwatt", "not milliwatt"),
                ("20millisecond", "not millisecond"),
                ("20gigahertz", "not gigahertz"),
                ("20.5zebibit",
                 "whole funits, without a unit"),
                ("20.5kilobit",
                 "whole funits, without a unit"),
                ("20.5gigahertz",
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

        # --- _references_hint equivalence -------------------
        # Reference: the pre-compiler158 algorithm (the
        # pasteable union sorted before only its size was
        # checked against the snippet limit, and built
        # even when nothing was removable).
        def reference(references, target_gids):
            glyph_count = 0
            removable = []
            unfixable_count = 0
            unfixable_kinds = set()
            for r in references:
                if r.get("kind") == "glyph":
                    glyph_count += 1
                if r.get("removable"):
                    removable.append(r["gid"])
                else:
                    unfixable_count += 1
                    unfixable_kinds.add(r["kind"])
            head = (f"参照保持コード全{len(references)}件"
                    f"（参照グリフ{glyph_count}件）")
            if unfixable_count:
                kinds = "/".join(sorted(unfixable_kinds))
                head += (f"。うち{unfixable_count}件（{kinds}）はグリフ除去では"
                         "解消できません（保持 prep/fpgm のモード変更か"
                         "keep-append が必要）")
            snippet_gids = sorted(
                set(target_gids or []) | set(removable))
            if removable and len(snippet_gids) <= 20:
                return (head + "。次の対象リスト（宣言グリフ＋参照グリフ）を"
                        "設定へ貼ると参照グリフの命令除去を明示できます:\n"
                        + truesharp._glyphs_snippet(snippet_gids)
                        + "\nまたは --auto-remove-referencing-glyphs で"
                          "自動除去を明示オプトインできます"
                          "（glyph_instr=replace 時のみ）。")
            return (head + "。--list-references で全件と "
                    "[[modify.glyphs]] へ貼れる対象リスト"
                    "（宣言グリフ＋参照グリフ）を出力できます。"
                    "自動除去を明示するなら "
                    "--auto-remove-referencing-glyphs"
                    "（glyph_instr=replace 時のみ、保持 prep/fpgm の参照は"
                    "解消しません）。")

        rng = random.Random(158)
        mismatches = 0
        cases = 0
        for _ in range(500):
            references = []
            for _i in range(rng.randrange(0, 60)):
                references.append({
                    "kind": rng.choice(
                        ["glyph", "prep", "fpgm"]),
                    "removable": rng.random() < 0.5,
                    # Duplicate and descending gids, and
                    # unions straddling the 20 limit.
                    "gid": rng.randrange(30),
                })
            targets = rng.choice(
                [None, [], [1, 2, 2, 7],
                 list(range(50, 0, -1)),
                 list(range(20)), list(range(21))])
            cases += 1
            if truesharp._references_hint(
                    references, targets) != \
                    reference(references, targets):
                mismatches += 1
        # Boundary and large cases: union exactly 20
        # (snippet shown), 21 (not shown), nothing
        # removable with a large target list, and a
        # 2,588-reference removable list whose sorted
        # union the old form paid for a size check.
        for references, targets in (
                ([{"kind": "glyph", "removable": True,
                   "gid": 20 - i} for i in range(20)],
                 [1]),
                ([{"kind": "glyph", "removable": True,
                   "gid": 21 - i} for i in range(21)],
                 [1]),
                ([{"kind": "prep", "removable": False,
                   "gid": i} for i in range(2588)],
                 list(range(2588))),
                ([{"kind": "glyph",
                   "removable": i % 2 == 0,
                   "gid": 2588 - i}
                  for i in range(2588)], [1, 2])):
            cases += 1
            if truesharp._references_hint(
                    references, targets) != \
                    reference(references, targets):
                mismatches += 1
        check(f"references-hint equivalence {cases} cases",
              mismatches == 0 and cases == 504,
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
    print(f"test_compiler158_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
