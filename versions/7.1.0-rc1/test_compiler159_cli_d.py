#!/usr/bin/env python3
"""compiler159 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- CLI argument slips beyond compiler158 name the fix or the
  concrete absence: further OpenType script tags (--vith/
  --wara/--wcho/--xpeo/--xsux/--zanb/--zzzz/--olck/--tglg/
  --vaii/--byzm/--dev2/--mym2/--syre/--syrj/--syrn/--kawi/
  --nagm), further feature tags (--ss19/--ss20,
  --cv16..--cv29, --cfar/--psts/--rjmo), CSS text-layout
  properties (--text-kashida-space, --font-variant-emoji,
  --font-width, --text-decoration-skip/-skip-ink,
  --text-justify-trim, --font-synthesis-weight/-style/
  -small-caps/-position, --hyphenate-limit-chars), and
  Unicode-block coverage words (--canadian-syllabics/
  --ogham/--hanunoo/--buhid/--tagbanwa/--khmer/--limbu/
  --tai-le/--linear-b/--ugaritic/--shavian/--osmanya/
  --cypriot/--braille/--buginese/--coptic/--glagolitic/
  --tifinagh/--syloti-nagari/--old-persian/--kharoshthi/
  --balinese/--cuneiform/--phoenician/--phags-pa/
  --linear-a/--egyptian-hieroglyphs/
  --anatolian-hieroglyphs/--imperial-aramaic/--palmyrene/
  --nabataean/--hatran).  Enum slips: --profile
  make-fresh-font/build-fresh-font/compose-fresh-font
  -> standalone, mend-existing/repair-existing/
  restore-font -> modify, select-profile/pick-profile/
  decide-profile/detect-profile -> auto, review/
  review-font/diagnose/diagnose-font/validate-font/
  check-only name the distinction; --format
  plain-diagnostics/console-diagnostics/
  terminal-diagnostics -> text, structured-diagnostics/
  object-json -> json, newline-json/json-stream/
  streaming-json name the absence of that framing;
  --mode add-new-instructions/insert-all/
  append-everything -> keep-append,
  overwrite-everything/substitute-all -> replace
  (replace-all already drew the correct did-you-mean
  and is not added), merge-all/
  consolidate-instructions/shield/safeguard name both
  modes; --stab-host-time exclude-coexistence/
  disallow-coexistence/reject-host-time -> forbid,
  push-host-time/slide-host-time/pull-host-time
  -> relocate, trace-only/report-only/log-coexistence
  name the absence of a log-only mode.
  --selector-band further binary-data, rate, length,
  volume, mass, electrical, time, and frequency units
  (20zebibyte/20tbps/20zeptometer/20hectoliter/
  20hectogram/20gigavolt/20picoamp/20kiloohm/
  20attosecond/20terahertz) and a decimal with such a
  unit (20.5zebibyte/20.5tbps/20.5terahertz) name
  their fix.  Unrelated slips keep the stock message
  (--bogus, --format yaml, --mode preserve,
  --stab-host-time ignore/tolerate, --selector-band
  inf/twenty).
- Config TOML slips at the same level: the absent
  settings above at both levels (shared
  _absent_setting_hint), the enum slips above (gasp
  included for add-new-instructions,
  overwrite-everything, and merge-all/shield), and
  quoted selector_band units/spellings as on the CLI.
- Outline JSON slips: the script-tag/feature-tag/CSS
  (camelCase)/coverage (camelCase) fields at top
  level, item level, and beside x/y/onCurve at vertex
  level; kind words vith/nagm/ss19/cv16/cfar/rjmo/
  textkashidaspace/fontvariantemoji/
  canadiansyllabics/linearb/ogham/braille (type
  field, array vertex, and the onCurve string value);
  and string coordinates with the units/spellings
  above.  Codes stay TH070.
- Performance, result unchanged:
  _print_reference_listing appends the pasteable
  snippet as one body entry instead of splitlines()-ing
  its thousands of lines only for the final join to
  reassemble them; the total-listing count still
  counts every snippet line.  Equivalence with the
  pre-compiler159 algorithm is pinned below (random
  references, duplicate/descending gids, empty and
  2,588-reference cases included, printed text
  compared whole); measured values are in the
  compiler159 system-D report, this suite pins
  behavior, not timings.

Counts here are this suite only; not added to acceptance 31.
Not a GA/freeze/completion/performance-guarantee declaration.
"""
from __future__ import annotations
import contextlib
import copy
import hashlib
import io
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
    "--vith", "--wara", "--wcho", "--xpeo", "--xsux", "--zanb", "--zzzz",
    "--olck", "--tglg", "--vaii", "--byzm", "--dev2", "--mym2", "--syre",
    "--syrj", "--syrn", "--kawi", "--nagm", "--ss19", "--ss20", "--cv16",
    "--cv17", "--cv18", "--cv19", "--cv20", "--cv21", "--cv22", "--cv23",
    "--cv24", "--cv25", "--cv26", "--cv27", "--cv28", "--cv29", "--cfar",
    "--psts", "--rjmo", "--text-kashida-space", "--font-variant-emoji",
    "--font-width", "--text-decoration-skip", "--text-decoration-skip-ink",
    "--text-justify-trim", "--font-synthesis-weight",
    "--font-synthesis-style", "--font-synthesis-small-caps",
    "--font-synthesis-position", "--hyphenate-limit-chars",
    "--canadian-syllabics", "--ogham", "--hanunoo", "--buhid",
    "--tagbanwa", "--khmer", "--limbu", "--tai-le", "--linear-b",
    "--ugaritic", "--shavian", "--osmanya", "--cypriot", "--braille",
    "--buginese", "--coptic", "--glagolitic", "--tifinagh",
    "--syloti-nagari", "--old-persian", "--kharoshthi", "--balinese",
    "--cuneiform", "--phoenician", "--phags-pa", "--linear-a",
    "--egyptian-hieroglyphs", "--anatolian-hieroglyphs",
    "--imperial-aramaic", "--palmyrene", "--nabataean", "--hatran",)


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
            (["--vith"], "script tags are not selected"),
            (["--nagm"], "script tags are not selected"),
            (["--ss19"], "feature tags are not enabled"),
            (["--cv29"], "feature tags are not enabled"),
            (["--cfar"], "feature tags are not enabled"),
            (["--text-kashida-space"],
             "CSS text-layout properties"),
            (["--hyphenate-limit-chars"],
             "does not lay out text"),
            (["--canadian-syllabics"],
             "no coverage selection"),
            (["--hatran"], "no coverage selection"),
            (["--profile", "make-fresh-font"],
             "did you mean 'standalone'?"),
            (["--profile", "mend-existing"],
             "did you mean 'modify'?"),
            (["--profile", "select-profile"],
             "did you mean 'auto'?"),
            (["--profile", "review"],
             "there is no review profile"),
            (["--profile", "check-only"],
             "there is no check-only profile"),
            (["--format", "plain-diagnostics"],
             "did you mean 'text'?"),
            (["--format", "structured-diagnostics"],
             "did you mean 'json'?"),
            (["--format", "object-json"],
             "did you mean 'json'?"),
            (["--format", "newline-json"],
             "there is no newline-json format"),
            (["--format", "streaming-json"],
             "there is no streaming-json format"),
            (["--mode", "add-new-instructions"],
             "did you mean 'keep-append'?"),
            (["--mode", "overwrite-everything"],
             "did you mean 'replace'?"),
            (["--mode", "merge-all"],
             "merge-all does not pick a mode"),
            (["--mode", "shield"],
             "shield does not pick a mode"),
            (["--stab-host-time", "exclude-coexistence"],
             "did you mean 'forbid'?"),
            (["--stab-host-time", "push-host-time"],
             "did you mean 'relocate'?"),
            (["--stab-host-time", "trace-only"],
             "there is no log-only mode"),
            (["--selector-band", "20zebibyte"],
             "not zebibyte"),
            (["--selector-band", "20tbps"], "not tbps"),
            (["--selector-band", "20zeptometer"],
             "not zeptometer"),
            (["--selector-band", "20hectoliter"],
             "not hectoliter"),
            (["--selector-band", "20hectogram"],
             "not hectogram"),
            (["--selector-band", "20gigavolt"],
             "not gigavolt"),
            (["--selector-band", "20picoamp"],
             "not picoamp"),
            (["--selector-band", "20kiloohm"],
             "not kiloohm"),
            (["--selector-band", "20attosecond"],
             "not attosecond"),
            (["--selector-band", "20terahertz"],
             "not terahertz"),
            (["--selector-band", "20.5zebibyte"],
             "whole number of funits, without a unit"),
            (["--selector-band", "20.5tbps"],
             "whole number of funits, without a unit"),
            (["--selector-band", "20.5terahertz"],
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
              and len(hints) == 1365)
        enum_hints = truesharp._enum_value_hints()
        check("enum hints present",
              all(enum_hints.get(("--profile", w))
                  == "standalone"
                  for w in ("make-fresh-font",
                            "build-fresh-font",
                            "compose-fresh-font"))
              and all(enum_hints.get(("--profile", w))
                      == "modify"
                      for w in ("mend-existing",
                                "repair-existing",
                                "restore-font"))
              and all(enum_hints.get(("--profile", w))
                      == "auto"
                      for w in ("select-profile",
                                "pick-profile",
                                "decide-profile",
                                "detect-profile"))
              and all(enum_hints.get(("--format", w))
                      == "text"
                      for w in ("plain-diagnostics",
                                "console-diagnostics",
                                "terminal-diagnostics"))
              and all(enum_hints.get(("--format", w))
                      == "json"
                      for w in ("structured-diagnostics",
                                "object-json"))
              and all(enum_hints.get(("--mode", w))
                      == "keep-append"
                      for w in ("add-new-instructions",
                                "insert-all",
                                "append-everything"))
              and all(enum_hints.get(("--mode", w))
                      == "replace"
                      for w in ("overwrite-everything",
                                "substitute-all"))
              and all(enum_hints.get(
                          ("--stab-host-time", w))
                      == "forbid"
                      for w in ("exclude-coexistence",
                                "disallow-coexistence",
                                "reject-host-time"))
              and all(enum_hints.get(
                          ("--stab-host-time", w))
                      == "relocate"
                      for w in ("push-host-time",
                                "slide-host-time",
                                "pull-host-time"))
              and ("--mode", "replace-all")
                  not in enum_hints
              and len(enum_hints) == 274)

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
              len(cli_config._absent_setting_hints()) == 1254)
        for text, want in (
                ('profile = "make-fresh-font"\n',
                 "'standalone'"),
                ('profile = "mend-existing"\n',
                 "'modify'"),
                ('profile = "select-profile"\n',
                 "did you mean 'auto'?"),
                ('profile = "review"\n',
                 "there is no 'review' profile"),
                ('format = "plain-diagnostics"\n',
                 "did you mean 'text'?"),
                ('format = "structured-diagnostics"\n',
                 "did you mean 'json'?"),
                ('format = "newline-json"\n',
                 "no newline-json format"),
                ('format = "streaming-json"\n',
                 "no streaming-json format"),
                ('[modify]\nmode = "add-new-instructions"\n',
                 "did you mean 'keep-append'?"),
                ('[modify.components]\n'
                 'gasp = "add-new-instructions"\n',
                 "gasp supports only"),
                ('[modify]\n'
                 'mode = "overwrite-everything"\n',
                 "did you mean 'replace'?"),
                ('[modify.components]\n'
                 'gasp = "overwrite-everything"\n',
                 "gasp supports only"),
                ('[modify]\nmode = "merge-all"\n',
                 "'merge-all' does not pick"),
                ('[modify.components]\ngasp = "shield"\n',
                 "gasp supports only"),
                ('[modify]\n'
                 'stab_host_time = "exclude-coexistence"\n',
                 "did you mean 'forbid'?"),
                ('[modify]\n'
                 'stab_host_time = "push-host-time"\n',
                 "'relocate'"),
                ('[modify]\nstab_host_time = "trace-only"\n',
                 "no log-only mode")):
            check(f"config enum {text.strip()!r}",
                  want in cfg_error(text), cfg_error(text))
        for value, want in (
                ("20zebibyte", "not zebibyte"),
                ("20tbps", "not tbps"),
                ("20zeptometer", "not zeptometer"),
                ("20hectoliter", "not hectoliter"),
                ("20hectogram", "not hectogram"),
                ("20gigavolt", "not gigavolt"),
                ("20picoamp", "not picoamp"),
                ("20kiloohm", "not kiloohm"),
                ("20attosecond", "not attosecond"),
                ("20terahertz", "not terahertz"),
                ("20.5zebibyte",
                 "whole number, without a unit"),
                ("20.5tbps",
                 "whole number, without a unit"),
                ("20.5terahertz",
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
            "vith", "wara", "wcho", "xpeo", "xsux", "zanb", "zzzz", "olck",
            "tglg", "vaii", "byzm", "dev2", "mym2", "syre", "syrj", "syrn",
            "kawi", "nagm", "ss19", "ss20", "cv16", "cv17", "cv18", "cv19",
            "cv20", "cv21", "cv22", "cv23", "cv24", "cv25", "cv26", "cv27",
            "cv28", "cv29", "cfar", "psts", "rjmo", "textKashidaSpace",
            "fontVariantEmoji", "fontWidth", "textDecorationSkip",
            "textDecorationSkipInk", "textJustifyTrim",
            "fontSynthesisWeight", "fontSynthesisStyle",
            "fontSynthesisSmallCaps", "fontSynthesisPosition",
            "hyphenateLimitChars", "canadianSyllabics", "ogham", "hanunoo",
            "buhid", "tagbanwa", "khmer", "limbu", "taiLe", "linearB",
            "ugaritic", "shavian", "osmanya", "cypriot", "braille",
            "buginese", "coptic", "glagolitic", "tifinagh", "sylotiNagari",
            "oldPersian", "kharoshthi", "balinese", "cuneiform",
            "phoenician", "phagsPa", "linearA", "egyptianHieroglyphs",
            "anatolianHieroglyphs", "imperialAramaic", "palmyrene",
            "nabataean", "hatran",)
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
        for word in ("vith", "nagm", "ss19", "cv16",
                     "cfar", "rjmo", "textkashidaspace",
                     "fontvariantemoji",
                     "canadiansyllabics", "linearb",
                     "ogham", "braille"):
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
                ("20zebibyte", "not zebibyte"),
                ("20tbps", "not tbps"),
                ("20zeptometer", "not zeptometer"),
                ("20hectoliter", "not hectoliter"),
                ("20hectogram", "not hectogram"),
                ("20gigavolt", "not gigavolt"),
                ("20picoamp", "not picoamp"),
                ("20kiloohm", "not kiloohm"),
                ("20attosecond", "not attosecond"),
                ("20terahertz", "not terahertz"),
                ("20.5zebibyte",
                 "whole funits, without a unit"),
                ("20.5tbps",
                 "whole funits, without a unit"),
                ("20.5terahertz",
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

        # --- reference-listing equivalence ------------------
        # Reference: the pre-compiler159 algorithm (the
        # pasteable snippet split into lines and extended
        # into the body, so the total-listing count was
        # len(body) with every snippet line an entry).
        def reference(references, target_gids):
            counts = truesharp._reference_counts(
                references, target_gids)
            lines = [
                f"orphan references: {len(references)} "
                "retained chunk(s) would reference replaced "
                "fpgm/cvt/Storage or collide with new FDEFs"]
            body = []
            removable = []
            for r in references:
                cats = ",".join(r.get("categories") or [])
                if r.get("removable"):
                    removable.append(r["gid"])
                    removable_word = "removable"
                else:
                    removable_word = "not-removable"
                body.append(
                    f"- {r['label']} [{cats}] "
                    f"({removable_word})")
                for reason in r.get("reasons") or []:
                    body.append(f"    {reason}")
            if removable:
                body.append(
                    "# paste into truesharp.toml (declared "
                    "targets + referencing glyphs; listed "
                    "glyphs without a source declaration "
                    "become explicit instruction removal "
                    "under replace):")
                body.extend(truesharp._glyphs_snippet(
                    list(target_gids or [])
                    + removable).splitlines())
            if counts["not_removable_reference_count"]:
                body.append(
                    "# note: not-removable chunks (retained "
                    "prep/fpgm or keep/keep-append glyphs) "
                    "are not fixed by the list above; change "
                    "their component mode or use "
                    "keep-append.")
            retained = (len(references)
                        - counts["glyph_reference_count"])
            cats = ", ".join(
                f"{cat}={n}" for cat, n in
                sorted(counts["categories"].items())) or "none"
            lines.append(
                f"summary: "
                f"{counts['glyph_reference_count']} "
                f"referencing-glyph chunk(s), {retained} "
                f"retained prep/fpgm chunk(s); removable "
                f"{counts['removable_reference_count']}, "
                f"not-removable "
                f"{counts['not_removable_reference_count']}; "
                f"categories (chunks): {cats}; pasteable "
                f"target-list entries: "
                f"{counts['pasteable_glyph_count']}; total "
                f"listing: {len(lines) + 1 + len(body)} "
                "line(s) including this summary")
            print("\n".join(lines + body))

        def capture(fn, references, targets):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                fn(references, targets)
            return buf.getvalue()

        rng = random.Random(159)
        mismatches = 0
        cases = 0
        for _ in range(500):
            references = []
            for i in range(rng.randrange(0, 60)):
                references.append({
                    "label": f"glyph {i}",
                    "categories": rng.choice(
                        [[], ["fpgm"], ["cvt", "fpgm"],
                         ["storage"]]),
                    "kind": rng.choice(
                        ["glyph", "prep", "fpgm"]),
                    "removable": rng.random() < 0.5,
                    # Duplicate and descending gids.
                    "gid": rng.randrange(30),
                    "reasons": rng.choice(
                        [[], [f"reason {i}"],
                         [f"reason {i}", "second"]]),
                })
            targets = rng.choice(
                [None, [], [1, 2, 2, 7],
                 list(range(50, 0, -1)),
                 list(range(20)), list(range(21))])
            cases += 1
            if capture(truesharp._print_reference_listing,
                       references, targets) != \
                    capture(reference, references, targets):
                mismatches += 1
        # Boundary and large cases: empty, one removable
        # (one-entry snippet), nothing removable with a
        # large target list, duplicate gids collapsing
        # the snippet, and a 2,588-reference removable
        # list whose snippet the old form split into
        # thousands of body entries.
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
                   "reasons": [f"reason {i}"]}
                  for i in range(2588)], [1, 2])):
            cases += 1
            if capture(truesharp._print_reference_listing,
                       references, targets) != \
                    capture(reference, references, targets):
                mismatches += 1
        check(f"reference-listing equivalence {cases} cases",
              mismatches == 0 and cases == 505,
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
    print(f"test_compiler159_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
