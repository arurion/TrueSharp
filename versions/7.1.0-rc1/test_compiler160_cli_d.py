#!/usr/bin/env python3
"""compiler160 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- CLI argument slips beyond compiler159 name the fix or the
  concrete absence: further OpenType script tags (--aran/
  --cyrs/--dolo/--mro/--nko/--phlv/--qaac/--qaai/--rohg/
  --shui/--soyo/--tagl/--takr/--toto/--ugar/--vai/--zmth/
  --zsym; --mro drew a wrong did-you-mean --mode before),
  further feature tags (--hngl/--pkna/--smpl/--vrtr,
  --cv30..--cv45), CSS text-layout properties
  (--hyphenate-limit-zone/-lines/-last, --font-size-adjust),
  and Unicode-block coverage words (--samaritan/--mandaic/
  --syriac/--thaana/--tagalog/--cypriot-syllabary/
  --old-italic/--gothic/--deseret/--avestan/
  --inscriptional-pahlavi/-parthian/--javanese/--kaithi/
  --lepcha/--ol-chiki/--rejang/--saurashtra/--sundanese/
  --tai-tham/--tai-viet/--batak/--brahmi/--chakma/
  --meroitic-cursive/-hieroglyphs/--miao/--sharada/
  --sora-sompeng/--bamum/--bassa-vah/--caucasian-albanian/
  --duployan/--elbasan/--grantha/--pahaw-hmong/
  --pau-cin-hau/--psalter-pahlavi; --ol-chiki drew a wrong
  did-you-mean --no-check before).  Enum slips: --profile
  assemble-fresh-font/fabricate-font/originate-font
  -> standalone, refurbish-existing/overhaul-font/
  rework-existing -> modify, resolve-profile/
  determine-profile/infer-profile -> auto, verify/
  scrutinize/scrutinize-font/appraise/appraise-font/assess
  name the distinction; --format narrative-diagnostics/
  prose-diagnostics/written-diagnostics -> text,
  payload-json/record-json/document-json -> json,
  json-per-line/streamed-json/chunked-json name the
  absence of that framing; --mode add-fresh-instructions/
  insert-fresh/append-fresh-instructions -> keep-append,
  overwrite-all-instructions/substitute-everything/
  displace-instructions -> replace, unify-instructions/
  fuse-instructions/amalgamate-instructions/
  blend-instructions name both modes; --stab-host-time
  exclude-host-time/disallow-host-time/bar-host-time
  -> forbid, defer-host-time/postpone-host-time/
  reschedule-host-time -> relocate, observe-only/
  watch-only/monitor-coexistence name the absence of a
  log-only mode.  --selector-band further spelled-out
  data, rate, length, volume, mass, electrical, time, and
  frequency units (20zettabyte/20ebps/20exameter/
  20exaliter/20exagram/20exavolt/20femtoamp/20gigaohm/
  20exasecond/20exahertz) and a decimal with such a unit
  (20.5zettabyte/20.5ebps/20.5exahertz) name their fix.
  Unrelated slips keep the stock message (--bogus,
  --format yaml, --mode preserve, --stab-host-time
  ignore/tolerate, --selector-band inf/twenty).
- Config TOML slips at the same level: the absent
  settings above at both levels (shared
  _absent_setting_hint), the enum slips above (gasp
  included for add-fresh-instructions,
  overwrite-all-instructions, and
  unify-instructions/blend-instructions), and quoted
  selector_band units/spellings as on the CLI.
- Outline JSON slips: the script-tag/feature-tag/CSS
  (camelCase)/coverage (camelCase) fields at top level,
  item level, and beside x/y/onCurve at vertex level;
  kind words aran/zsym/cv30/hngl/vrtr/hyphenatelimitzone/
  fontsizeadjust/samaritan/cypriotsyllabary/olditalic/
  inscriptionalpahlavi/psalterpahlavi (type field, array
  vertex, and the onCurve string value); and string
  coordinates with the units/spellings above.  Codes stay
  TH070.
- Performance, result unchanged: _reference_counts counts
  the common empty/single-category list directly (its
  sorted dedup is itself) instead of building the dedup
  and walking it, and builds the pasteable union as one
  set updated in place instead of two sets and their
  union; category insertion order and every count are
  unchanged.  Equivalence with the pre-compiler160
  algorithm is pinned below (random references, duplicate
  categories, tuple/set categories, duplicate/descending
  gids, empty and 2,588-reference cases included, counts
  and category order compared whole); measured values are
  in the compiler160 system-D report, this suite pins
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
    "--aran", "--cyrs", "--dolo", "--mro", "--nko", "--phlv",
    "--qaac", "--qaai", "--rohg", "--shui", "--soyo", "--tagl",
    "--takr", "--toto", "--ugar", "--vai", "--zmth", "--zsym",
    "--hngl", "--pkna", "--smpl", "--vrtr", "--cv30", "--cv31",
    "--cv32", "--cv33", "--cv34", "--cv35", "--cv36", "--cv37",
    "--cv38", "--cv39", "--cv40", "--cv41", "--cv42", "--cv43",
    "--cv44", "--cv45", "--hyphenate-limit-zone",
    "--hyphenate-limit-lines", "--hyphenate-limit-last",
    "--font-size-adjust", "--samaritan", "--mandaic",
    "--syriac", "--thaana", "--tagalog", "--cypriot-syllabary",
    "--old-italic", "--gothic", "--deseret", "--avestan",
    "--inscriptional-pahlavi", "--inscriptional-parthian",
    "--javanese", "--kaithi", "--lepcha", "--ol-chiki",
    "--rejang", "--saurashtra", "--sundanese", "--tai-tham",
    "--tai-viet", "--batak", "--brahmi", "--chakma",
    "--meroitic-cursive", "--meroitic-hieroglyphs", "--miao",
    "--sharada", "--sora-sompeng", "--bamum", "--bassa-vah",
    "--caucasian-albanian", "--duployan", "--elbasan",
    "--grantha", "--pahaw-hmong", "--pau-cin-hau",
    "--psalter-pahlavi",)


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
            (["--aran"], "script tags are not selected"),
            (["--mro"], "script tags are not selected"),
            (["--zsym"], "script tags are not selected"),
            (["--hngl"], "feature tags are not enabled"),
            (["--cv45"], "feature tags are not enabled"),
            (["--vrtr"], "feature tags are not enabled"),
            (["--hyphenate-limit-zone"],
             "CSS text-layout properties"),
            (["--font-size-adjust"],
             "does not lay out text"),
            (["--samaritan"], "no coverage selection"),
            (["--ol-chiki"], "no coverage selection"),
            (["--psalter-pahlavi"], "no coverage selection"),
            (["--profile", "assemble-fresh-font"],
             "did you mean 'standalone'?"),
            (["--profile", "refurbish-existing"],
             "did you mean 'modify'?"),
            (["--profile", "resolve-profile"],
             "did you mean 'auto'?"),
            (["--profile", "verify"],
             "there is no verify profile"),
            (["--profile", "assess"],
             "there is no assess profile"),
            (["--format", "narrative-diagnostics"],
             "did you mean 'text'?"),
            (["--format", "payload-json"],
             "did you mean 'json'?"),
            (["--format", "document-json"],
             "did you mean 'json'?"),
            (["--format", "json-per-line"],
             "there is no json-per-line format"),
            (["--format", "chunked-json"],
             "there is no chunked-json format"),
            (["--mode", "add-fresh-instructions"],
             "did you mean 'keep-append'?"),
            (["--mode", "overwrite-all-instructions"],
             "did you mean 'replace'?"),
            (["--mode", "unify-instructions"],
             "unify-instructions does not pick a mode"),
            (["--mode", "blend-instructions"],
             "blend-instructions does not pick a mode"),
            (["--stab-host-time", "exclude-host-time"],
             "did you mean 'forbid'?"),
            (["--stab-host-time", "defer-host-time"],
             "did you mean 'relocate'?"),
            (["--stab-host-time", "observe-only"],
             "there is no log-only mode"),
            (["--selector-band", "20zettabyte"],
             "not zettabyte"),
            (["--selector-band", "20ebps"], "not ebps"),
            (["--selector-band", "20exameter"],
             "not exameter"),
            (["--selector-band", "20exaliter"],
             "not exaliter"),
            (["--selector-band", "20exagram"],
             "not exagram"),
            (["--selector-band", "20exavolt"],
             "not exavolt"),
            (["--selector-band", "20femtoamp"],
             "not femtoamp"),
            (["--selector-band", "20gigaohm"],
             "not gigaohm"),
            (["--selector-band", "20exasecond"],
             "not exasecond"),
            (["--selector-band", "20exahertz"],
             "not exahertz"),
            (["--selector-band", "20.5zettabyte"],
             "whole number of funits, without a unit"),
            (["--selector-band", "20.5ebps"],
             "whole number of funits, without a unit"),
            (["--selector-band", "20.5exahertz"],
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
              and len(hints) == 2165)
        enum_hints = truesharp._enum_value_hints()
        check("enum hints present",
              all(enum_hints.get(("--profile", w))
                  == "standalone"
                  for w in ("assemble-fresh-font",
                            "fabricate-font",
                            "originate-font"))
              and all(enum_hints.get(("--profile", w))
                      == "modify"
                      for w in ("refurbish-existing",
                                "overhaul-font",
                                "rework-existing"))
              and all(enum_hints.get(("--profile", w))
                      == "auto"
                      for w in ("resolve-profile",
                                "determine-profile",
                                "infer-profile"))
              and all(enum_hints.get(("--format", w))
                      == "text"
                      for w in ("narrative-diagnostics",
                                "prose-diagnostics",
                                "written-diagnostics"))
              and all(enum_hints.get(("--format", w))
                      == "json"
                      for w in ("payload-json",
                                "record-json",
                                "document-json"))
              and all(enum_hints.get(("--mode", w))
                      == "keep-append"
                      for w in ("add-fresh-instructions",
                                "insert-fresh",
                                "append-fresh-instructions"))
              and all(enum_hints.get(("--mode", w))
                      == "replace"
                      for w in ("overwrite-all-instructions",
                                "substitute-everything",
                                "displace-instructions"))
              and all(enum_hints.get(
                          ("--stab-host-time", w))
                      == "forbid"
                      for w in ("exclude-host-time",
                                "disallow-host-time",
                                "bar-host-time"))
              and all(enum_hints.get(
                          ("--stab-host-time", w))
                      == "relocate"
                      for w in ("defer-host-time",
                                "postpone-host-time",
                                "reschedule-host-time"))
              and len(enum_hints) == 544)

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
              len(cli_config._absent_setting_hints()) == 2054)
        for text, want in (
                ('profile = "assemble-fresh-font"\n',
                 "'standalone'"),
                ('profile = "refurbish-existing"\n',
                 "'modify'"),
                ('profile = "resolve-profile"\n',
                 "did you mean 'auto'?"),
                ('profile = "verify"\n',
                 "there is no 'verify' profile"),
                ('format = "narrative-diagnostics"\n',
                 "did you mean 'text'?"),
                ('format = "payload-json"\n',
                 "did you mean 'json'?"),
                ('format = "json-per-line"\n',
                 "no json-per-line format"),
                ('format = "chunked-json"\n',
                 "no chunked-json format"),
                ('[modify]\nmode = "add-fresh-instructions"\n',
                 "did you mean 'keep-append'?"),
                ('[modify.components]\n'
                 'gasp = "add-fresh-instructions"\n',
                 "gasp supports only"),
                ('[modify]\n'
                 'mode = "overwrite-all-instructions"\n',
                 "did you mean 'replace'?"),
                ('[modify.components]\n'
                 'gasp = "overwrite-all-instructions"\n',
                 "gasp supports only"),
                ('[modify]\nmode = "unify-instructions"\n',
                 "'unify-instructions' does not pick"),
                ('[modify.components]\n'
                 'gasp = "blend-instructions"\n',
                 "gasp supports only"),
                ('[modify]\n'
                 'stab_host_time = "exclude-host-time"\n',
                 "did you mean 'forbid'?"),
                ('[modify]\n'
                 'stab_host_time = "defer-host-time"\n',
                 "'relocate'"),
                ('[modify]\nstab_host_time = "observe-only"\n',
                 "no log-only mode")):
            check(f"config enum {text.strip()!r}",
                  want in cfg_error(text), cfg_error(text))
        for value, want in (
                ("20zettabyte", "not zettabyte"),
                ("20ebps", "not ebps"),
                ("20exameter", "not exameter"),
                ("20exaliter", "not exaliter"),
                ("20exagram", "not exagram"),
                ("20exavolt", "not exavolt"),
                ("20femtoamp", "not femtoamp"),
                ("20gigaohm", "not gigaohm"),
                ("20exasecond", "not exasecond"),
                ("20exahertz", "not exahertz"),
                ("20.5zettabyte",
                 "whole number, without a unit"),
                ("20.5ebps",
                 "whole number, without a unit"),
                ("20.5exahertz",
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
            "aran", "cyrs", "dolo", "mro", "nko", "phlv", "qaac",
            "qaai", "rohg", "shui", "soyo", "tagl", "takr", "toto",
            "ugar", "vai", "zmth", "zsym", "hngl", "pkna", "smpl",
            "vrtr", "cv30", "cv31", "cv32", "cv33", "cv34", "cv35",
            "cv36", "cv37", "cv38", "cv39", "cv40", "cv41", "cv42",
            "cv43", "cv44", "cv45", "hyphenateLimitZone",
            "hyphenateLimitLines", "hyphenateLimitLast",
            "fontSizeAdjust", "samaritan", "mandaic", "syriac",
            "thaana", "tagalog", "cypriotSyllabary", "oldItalic",
            "gothic", "deseret", "avestan", "inscriptionalPahlavi",
            "inscriptionalParthian", "javanese", "kaithi", "lepcha",
            "olChiki", "rejang", "saurashtra", "sundanese",
            "taiTham", "taiViet", "batak", "brahmi", "chakma",
            "meroiticCursive", "meroiticHieroglyphs", "miao",
            "sharada", "soraSompeng", "bamum", "bassaVah",
            "caucasianAlbanian", "duployan", "elbasan", "grantha",
            "pahawHmong", "pauCinHau", "psalterPahlavi",)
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
        for word in ("aran", "zsym", "cv30", "hngl", "vrtr",
                     "hyphenatelimitzone", "fontsizeadjust",
                     "samaritan", "cypriotsyllabary",
                     "olditalic", "inscriptionalpahlavi",
                     "psalterpahlavi"):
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
                ("20zettabyte", "not zettabyte"),
                ("20ebps", "not ebps"),
                ("20exameter", "not exameter"),
                ("20exaliter", "not exaliter"),
                ("20exagram", "not exagram"),
                ("20exavolt", "not exavolt"),
                ("20femtoamp", "not femtoamp"),
                ("20gigaohm", "not gigaohm"),
                ("20exasecond", "not exasecond"),
                ("20exahertz", "not exahertz"),
                ("20.5zettabyte",
                 "whole funits, without a unit"),
                ("20.5ebps",
                 "whole funits, without a unit"),
                ("20.5exahertz",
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
        # Reference: the pre-compiler160 algorithm (every
        # category sequence through the sorted-dedup cache,
        # pasteable count as two sets and their union).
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
            paste_count = len(
                set(target_gids or []) | set(removable)) \
                if removable else 0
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

        rng = random.Random(160)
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
    print(f"test_compiler160_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
