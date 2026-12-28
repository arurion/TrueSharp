#!/usr/bin/env python3
"""compiler157 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- CLI argument slips beyond compiler156 name the fix or the
  concrete absence: further OpenType script tags (--hluw/
  --hmng/--hmnp/--hrkt/--hung/--java/--kali/--khar/--khoj/
  --kits/--kthi/--lana/--lepc/--limb/--lina/--linb/--lisu/
  --lyci/--lydi/--mahj/--maka/--mand/--mani/--marc/--mend/
  --merc/--mero/--modi (was --mode)/--mroo/--mtei/--mult/
  --narb/--nbat/--nkoo/--nshu/--ogam), further feature tags
  (--mgrk/--ss02..--ss10/--cv02..--cv07), CSS text-layout
  properties (--text-decoration-line/-color/-style/
  -thickness, --text-underline-position,
  --text-emphasis-position/-color/-style, --ruby-overhang,
  --overflow-x/-y, --word-wrap, --text-align-last),
  Unicode-block coverage words (--lao/--tibetan/--myanmar/
  --bopomofo/--kanbun/--enclosed-cjk/--cjk-symbols/
  --halfwidth-forms/--fullwidth-forms/--vertical-forms),
  and custom variation axes (--HEXP/--SERE/--SERF/--SRIF/
  --VROT).  Enum slips: --profile produce-font/fresh-font/
  craft-font/compose-new-font -> standalone, fix-font/
  tweak-font/adjust-font -> modify, choose-font/decide-font/
  auto-font -> auto, inspect/audit/inspect-font/audit-font/
  report-font name the distinction; --format readable-text/
  console-text -> text, single-json/indented-json -> json,
  compact-json/json-array name the absence of that framing;
  --mode append-instructions -> keep-append,
  supersede-instructions -> replace, merge-instructions/
  pin/seal name both modes; --stab-host-time
  reject-coexistence/refuse-coexistence -> forbid,
  move-host-time-aside/shift-host-time-aside -> relocate,
  caution/log-only name the absence of a log-only mode.
  --selector-band binary-data and spelled-out data/rate/
  length/volume/mass/electrical/time/angle/frequency units
  (20kibibit/20kilobyte/20kbps/20nanometer/20milliliter/
  20milligram/20millivolt/20kilowatt/20picosecond/
  20milliradian/20kilohertz) and a decimal with such a unit
  (20.5kibibit/20.5kilobyte/20.5kilowatt) name their fix.
  Unrelated slips keep the stock message (--bogus,
  --format yaml, --mode preserve, --stab-host-time
  ignore/tolerate, --selector-band inf/twenty).
- Config TOML slips at the same level: the absent
  settings above at both levels (shared
  _absent_setting_hint; HEXP by its normalized key hexp;
  modi in [modify] was mis-suggested as 'mode'), the enum
  slips above (gasp included for append-instructions,
  supersede-instructions, and merge-instructions/pin/seal),
  and quoted selector_band units/spellings as on the CLI.
- Outline JSON slips: the script-tag/feature-tag/CSS
  (camelCase)/coverage (camelCase)/axis (both cases)
  fields at top level, item level, and beside x/y/onCurve
  at vertex level; kind words hluw/ogam/mgrk/ss02/hexp/
  sere/enclosedcjk/halfwidthforms/textdecorationline/
  overflowx/tibetan/kanbun (type field, array vertex, and
  the onCurve string value); and string coordinates with
  the units/spellings above.  Codes stay TH070.
- Performance, result unchanged: _reference_counts no
  longer sorts the pasteable target list whose size alone
  is reported (the set union and its size are unchanged;
  gids/targets are ints from the producer/config).
  Equivalence with the pre-compiler157 algorithm is pinned
  below (random references, odd categories types included,
  category insertion order included); measured values are
  in the compiler157 system-D report, this suite pins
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
    "--hluw", "--hmng", "--hmnp", "--hrkt", "--hung",
    "--java", "--kali", "--khar", "--khoj", "--kits",
    "--kthi", "--lana", "--lepc", "--limb", "--lina",
    "--linb", "--lisu", "--lyci", "--lydi", "--mahj",
    "--maka", "--mand", "--mani", "--marc", "--mend",
    "--merc", "--mero", "--modi", "--mroo", "--mtei", "--mult",
    "--narb", "--nbat", "--nkoo", "--nshu", "--ogam",
    "--mgrk", "--ss02", "--ss03", "--ss04", "--ss05",
    "--ss06", "--ss07", "--ss08", "--ss09", "--ss10",
    "--cv02", "--cv03", "--cv04", "--cv05", "--cv06",
    "--cv07",
    "--text-decoration-line", "--text-decoration-color",
    "--text-decoration-style",
    "--text-decoration-thickness",
    "--text-underline-position",
    "--text-emphasis-position", "--text-emphasis-color",
    "--text-emphasis-style", "--ruby-overhang",
    "--overflow-x", "--overflow-y", "--word-wrap",
    "--text-align-last",
    "--lao", "--tibetan", "--myanmar", "--bopomofo",
    "--kanbun", "--enclosed-cjk", "--cjk-symbols",
    "--halfwidth-forms", "--fullwidth-forms",
    "--vertical-forms",
    "--HEXP", "--SERE", "--SERF", "--SRIF", "--VROT")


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
            (["--hluw"], "script tags are not selected",
             None),
            (["--modi"], "script tags are not selected",
             "did you mean --mode?"),
            (["--mgrk"], "feature tags are not enabled",
             None),
            (["--ss02"], "feature tags are not enabled",
             None),
            (["--cv07"], "feature tags are not enabled",
             None),
            (["--text-decoration-line"],
             "CSS text-layout properties", None),
            (["--overflow-x"], "does not lay out text",
             None),
            (["--lao"], "no coverage selection", None),
            (["--halfwidth-forms"],
             "no coverage selection", None),
            (["--HEXP"], "variation axes are not selected",
             None),
            (["--profile", "produce-font"],
             "did you mean 'standalone'?", None),
            (["--profile", "fix-font"],
             "did you mean 'modify'?", None),
            (["--profile", "choose-font"],
             "did you mean 'auto'?", None),
            (["--profile", "inspect-font"],
             "there is no inspect-font profile", None),
            (["--profile", "audit"],
             "there is no audit profile", None),
            (["--format", "readable-text"],
             "did you mean 'text'?", None),
            (["--format", "single-json"],
             "did you mean 'json'?", None),
            (["--format", "compact-json"],
             "there is no compact-json format", None),
            (["--format", "json-array"],
             "there is no json-array format", None),
            (["--mode", "append-instructions"],
             "did you mean 'keep-append'?", None),
            (["--mode", "supersede-instructions"],
             "did you mean 'replace'?", None),
            (["--mode", "merge-instructions"],
             "merge-instructions does not pick a mode",
             None),
            (["--mode", "pin"],
             "pin does not pick a mode", None),
            (["--stab-host-time", "reject-coexistence"],
             "did you mean 'forbid'?", None),
            (["--stab-host-time", "move-host-time-aside"],
             "did you mean 'relocate'?", None),
            (["--stab-host-time", "log-only"],
             "there is no log-only mode", None),
            (["--selector-band", "20kibibit"],
             "not kibibit", None),
            (["--selector-band", "20kilobyte"],
             "not kilobyte", None),
            (["--selector-band", "20kbps"], "not kbps",
             None),
            (["--selector-band", "20nanometer"],
             "not nanometer", None),
            (["--selector-band", "20milliliter"],
             "not milliliter", None),
            (["--selector-band", "20milligram"],
             "not milligram", None),
            (["--selector-band", "20millivolt"],
             "not millivolt", None),
            (["--selector-band", "20kilowatt"],
             "not kilowatt", None),
            (["--selector-band", "20picosecond"],
             "not picosecond", None),
            (["--selector-band", "20milliradian"],
             "not milliradian", None),
            (["--selector-band", "20kilohertz"],
             "not kilohertz", None),
            (["--selector-band", "20.5kibibit"],
             "whole number of funits, without a unit",
             None),
            (["--selector-band", "20.5kilobyte"],
             "whole number of funits, without a unit",
             None),
            (["--selector-band", "20.5kilowatt"],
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
                  for w in ("produce-font", "fresh-font",
                            "craft-font",
                            "compose-new-font"))
              and all(enum_hints.get(("--profile", w))
                      == "modify"
                      for w in ("fix-font", "tweak-font",
                                "adjust-font"))
              and all(enum_hints.get(("--profile", w))
                      == "auto"
                      for w in ("choose-font",
                                "decide-font",
                                "auto-font"))
              and all(enum_hints.get(("--format", w))
                      == "text"
                      for w in ("readable-text",
                                "console-text"))
              and all(enum_hints.get(("--format", w))
                      == "json"
                      for w in ("single-json",
                                "indented-json"))
              and enum_hints.get(
                  ("--mode", "append-instructions"))
              == "keep-append"
              and enum_hints.get(
                  ("--mode", "supersede-instructions"))
              == "replace"
              and all(enum_hints.get(
                          ("--stab-host-time", w))
                      == "forbid"
                      for w in ("reject-coexistence",
                                "refuse-coexistence"))
              and all(enum_hints.get(
                          ("--stab-host-time", w))
                      == "relocate"
                      for w in ("move-host-time-aside",
                                "shift-host-time-aside")))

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
        # The HEXP axis tag in its own case.
        check("config HEXP case",
              "no hexp setting" in cfg_error("HEXP = true\n"))
        for text, want in (
                ('profile = "produce-font"\n',
                 "'standalone'"),
                ('profile = "fix-font"\n',
                 "'modify'"),
                ('profile = "choose-font"\n',
                 "did you mean 'auto'?"),
                ('profile = "inspect-font"\n',
                 "there is no 'inspect-font' profile"),
                ('format = "readable-text"\n',
                 "did you mean 'text'?"),
                ('format = "single-json"\n',
                 "did you mean 'json'?"),
                ('format = "compact-json"\n',
                 "no compact-json format"),
                ('format = "json-array"\n',
                 "no json-array format"),
                ('[modify]\nmode = "append-instructions"\n',
                 "did you mean 'keep-append'?"),
                ('[modify.components]\n'
                 'gasp = "append-instructions"\n',
                 "gasp supports only"),
                ('[modify]\n'
                 'mode = "supersede-instructions"\n',
                 "did you mean 'replace'?"),
                ('[modify.components]\n'
                 'gasp = "supersede-instructions"\n',
                 "gasp supports only"),
                ('[modify]\nmode = "merge-instructions"\n',
                 "'merge-instructions' does not pick"),
                ('[modify.components]\ngasp = "pin"\n',
                 "gasp supports only"),
                ('[modify]\n'
                 'stab_host_time = "reject-coexistence"\n',
                 "did you mean 'forbid'?"),
                ('[modify]\n'
                 'stab_host_time = "move-host-time-aside"\n',
                 "'relocate'"),
                ('[modify]\nstab_host_time = "log-only"\n',
                 "no log-only mode")):
            check(f"config enum {text.strip()!r}",
                  want in cfg_error(text), cfg_error(text))
        # The mis-suggestion the new branch replaces.
        check("config modi not mode",
              "did you mean 'mode'" not in
              cfg_error("[modify]\nmodi = true\n"))
        for value, want in (
                ("20kibibit", "not kibibit"),
                ("20kilobyte", "not kilobyte"),
                ("20kbps", "not kbps"),
                ("20nanometer", "not nanometer"),
                ("20milliliter", "not milliliter"),
                ("20milligram", "not milligram"),
                ("20millivolt", "not millivolt"),
                ("20kilowatt", "not kilowatt"),
                ("20picosecond", "not picosecond"),
                ("20milliradian", "not milliradian"),
                ("20kilohertz", "not kilohertz"),
                ("20.5kibibit",
                 "whole number, without a unit"),
                ("20.5kilobyte",
                 "whole number, without a unit"),
                ("20.5kilowatt",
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
            "hluw", "hmng", "hmnp", "hrkt", "hung", "java",
            "kali", "khar", "khoj", "kits", "kthi", "lana",
            "lepc", "limb", "lina", "linb", "lisu", "lyci",
            "lydi", "mahj", "maka", "mand", "mani", "marc",
            "mend", "merc", "mero", "modi", "mroo", "mtei", "mult",
            "narb", "nbat", "nkoo", "nshu", "ogam",
            "mgrk", "ss02", "ss03", "ss04", "ss05", "ss06",
            "ss07", "ss08", "ss09", "ss10", "cv02", "cv03",
            "cv04", "cv05", "cv06", "cv07",
            "textDecorationLine", "textDecorationColor",
            "textDecorationStyle",
            "textDecorationThickness",
            "textUnderlinePosition",
            "textEmphasisPosition", "textEmphasisColor",
            "textEmphasisStyle", "rubyOverhang",
            "overflowX", "overflowY", "wordWrap",
            "textAlignLast",
            "lao", "tibetan", "myanmar", "bopomofo",
            "kanbun", "enclosedCjk", "cjkSymbols",
            "halfwidthForms", "fullwidthForms",
            "verticalForms",
            "HEXP", "SERE", "SERF", "SRIF", "VROT",
            "hexp", "sere", "serf", "srif", "vrot")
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
        for word in ("hluw", "ogam", "mgrk", "ss02",
                     "hexp", "sere", "enclosedcjk",
                     "halfwidthforms",
                     "textdecorationline", "overflowx",
                     "tibetan", "kanbun"):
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
                ("20kibibit", "not kibibit"),
                ("20kilobyte", "not kilobyte"),
                ("20kbps", "not kbps"),
                ("20nanometer", "not nanometer"),
                ("20milliliter", "not milliliter"),
                ("20milligram", "not milligram"),
                ("20millivolt", "not millivolt"),
                ("20kilowatt", "not kilowatt"),
                ("20picosecond", "not picosecond"),
                ("20milliradian", "not milliradian"),
                ("20kilohertz", "not kilohertz"),
                ("20.5kibibit",
                 "whole funits, without a unit"),
                ("20.5kilobyte",
                 "whole funits, without a unit"),
                ("20.5kilowatt",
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
        # Reference: the pre-compiler157 algorithm (the
        # pasteable list sorted before only its size was
        # taken), including category insertion order.
        def reference(references, target_gids):
            removable = [r["gid"] for r in references
                         if r.get("removable")]
            categories = {}
            dedup_cache = {}
            for r in references:
                cats = r.get("categories") or []
                if type(cats) in (list, tuple):
                    if len(cats) > 1:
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

        rng = random.Random(157)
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
            targets = rng.choice(
                [None, [], [1, 2, 2, 7],
                 list(range(50, 0, -1))])
            cases += 1
            shipped = truesharp._reference_counts(
                references, targets)
            expected = reference(references, targets)
            if shipped != expected or \
                    list(shipped["categories"]) != \
                    list(expected["categories"]):
                mismatches += 1
        # Large distinct-gid removable list: the sort the
        # old form paid for a count alone.
        references = [
            {"kind": "glyph", "removable": i % 2 == 0,
             "gid": 2588 - i,
             "categories": ["fpgm", "cvt"]}
            for i in range(2588)]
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
    print(f"test_compiler157_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
