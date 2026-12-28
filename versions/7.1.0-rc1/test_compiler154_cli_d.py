#!/usr/bin/env python3
"""compiler154 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- CLI argument slips beyond compiler153 name the fix or the
  concrete absence: the remaining OpenType feature tags
  (--aalt/--abvf/--abvs/--afrc/--akhn/--blwf/--blws/--case/
  --chws/--cjct/--cpct/--cpsp/--dist/--drcs/--expt/--haln/
  --halt/--hist/--hojo/--jalt/--jp04/--jp78/--jp83/--jp90/
  --ljmo/--nalt/--nlck/--nukt/--pref/--pres/--pstf/--pwid/
  --qwid/--rand/--rphf/--tjmo/--twid/--unic/--valt/--vatu/
  --vchw/--vhal/--vjmo/--vkrn/--vpal), parametric variation
  axes (--XTRA/--XOPQ/--YOPQ/--YTLC/--YTUC/--YTAS/--YTDE/
  --YTFI), language codes (--en/--ja/--zh/--ko/--de (was
  --mode)/--fr/--es/--it (was --quiet)/--pt/--ru), coverage
  words (--hiragana/--katakana/--kanji/--cjk/--digits/
  --letters/--punctuation), and CSS text-layout properties
  (--direction/--writing-mode/--hyphens/--tab-size/
  --text-align/--vertical-align/--overflow-wrap/--word-break/
  --line-break/--ruby-position).  Enum slips: --profile
  authoring/designing/drawing -> standalone,
  update-existing/upgrade-existing/retouch/revise -> modify,
  compose/typeset/layout/shape name the distinction;
  --format log/report/table/tree/graph and color/colour/
  ansi/unicode/utf8/ascii are not diagnostic formats;
  --mode substitute -> replace, swap/exchange/inject/embed/
  splice/graft/layer/stack name both modes; --stab-host-time
  displace/evict/bump/nudge/move-time/shift-time/
  allow-host-time/coexist-ok -> relocate.  --selector-band
  larger data sizes (20pb/20pib/20kbit), angle and
  typographic units (20gon/20arcmin/20agate/20en), and a
  decimal with a container/root/data/angle/time unit
  (20.5cqb/20.5rcap/20.5kib/20.5deg) name their fix.
  Unrelated slips keep the stock message (--bogus,
  --format yaml, --mode preserve, --stab-host-time
  ignore/tolerate, --selector-band inf/twenty).
- Config TOML slips at the same level: the absent
  settings above at both levels (shared
  _absent_setting_hint; XTRA by its normalized key xtra),
  the enum slips above (gasp included for substitute and
  the swap/inject words; authoring/layout were
  mis-suggested as 'auto', splice as 'replace'), and quoted
  selector_band units/spellings as on the CLI.
- Outline JSON slips: the feature-tag/axis (both cases)/
  language/coverage/CSS (camelCase) fields at top level,
  item level, and beside x/y/onCurve at vertex level; kind
  words aalt/halt/jp78/xtra/ytuc/hiragana/kanji/cjk/digits/
  punctuation/direction/hyphens (type field, array vertex,
  and the onCurve string value); and string coordinates
  with the units/spellings above.  Codes stay TH070.
- Performance, result unchanged: outline _fast_contour
  binds the first vertex once (the permuted-order dispatch
  re-indexed contour[0] three more times) and tests the
  first vertex's field order by membership in the five
  permuted orders instead of sorting it.  A non-permuted
  string order returns None exactly as the sorted test
  did; a non-string key keeps the sorted test itself, so
  even its TypeError is unchanged.  Equivalence with the
  pre-compiler154 algorithm is pinned below; measured
  values are in the compiler154 system-D report, this
  suite pins behavior, not timings.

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
    "--aalt", "--abvf", "--abvs", "--afrc", "--akhn",
    "--blwf", "--blws", "--case", "--chws", "--cjct",
    "--cpct", "--cpsp", "--dist", "--drcs", "--expt",
    "--haln", "--halt", "--hist", "--hojo", "--jalt",
    "--jp04", "--jp78", "--jp83", "--jp90", "--ljmo",
    "--nalt", "--nlck", "--nukt", "--pref", "--pres",
    "--pstf", "--pwid", "--qwid", "--rand", "--rphf",
    "--tjmo", "--twid", "--unic", "--valt", "--vatu",
    "--vchw", "--vhal", "--vjmo", "--vkrn", "--vpal",
    "--XTRA", "--XOPQ", "--YOPQ", "--YTLC", "--YTUC",
    "--YTAS", "--YTDE", "--YTFI",
    "--en", "--ja", "--zh", "--ko", "--de", "--fr",
    "--es", "--it", "--pt", "--ru",
    "--hiragana", "--katakana", "--kanji", "--cjk",
    "--digits", "--letters", "--punctuation",
    "--direction", "--writing-mode", "--hyphens",
    "--tab-size", "--text-align", "--vertical-align",
    "--overflow-wrap", "--word-break", "--line-break",
    "--ruby-position")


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
            (["--aalt"], "feature tags are not enabled",
             None),
            (["--jp78"], "feature tags are not enabled",
             None),
            (["--halt"], "feature tags are not enabled",
             None),
            (["--XTRA"], "variation axes are not selected",
             None),
            (["--YTUC"], "variation axes are not selected",
             None),
            (["--en"], "no language selection", None),
            (["--de"], "no language selection",
             "did you mean --mode?"),
            (["--it"], "no language selection",
             "did you mean --quiet?"),
            (["--hiragana"], "no script selection", None),
            (["--cjk"], "no script selection", None),
            (["--digits"], "no coverage selection", None),
            (["--direction"], "CSS text-layout properties",
             None),
            (["--writing-mode"], "does not lay out text",
             None),
            (["--profile", "authoring"],
             "did you mean 'standalone'?", None),
            (["--profile", "drawing"],
             "did you mean 'standalone'?", None),
            (["--profile", "retouch"],
             "did you mean 'modify'?", None),
            (["--profile", "update-existing"],
             "did you mean 'modify'?", None),
            (["--profile", "compose"],
             "there is no compose profile", None),
            (["--profile", "layout"],
             "there is no layout profile", None),
            (["--format", "log"],
             "log is not a diagnostic format", None),
            (["--format", "table"],
             "table is not a diagnostic format", None),
            (["--format", "color"],
             "color is not a format", None),
            (["--format", "utf8"],
             "utf8 is not a format", None),
            (["--mode", "substitute"],
             "did you mean 'replace'?", None),
            (["--mode", "swap"],
             "swap does not pick a mode", None),
            (["--mode", "splice"],
             "splice does not pick a mode", None),
            (["--stab-host-time", "displace"],
             "did you mean 'relocate'?", None),
            (["--stab-host-time", "coexist-ok"],
             "did you mean 'relocate'?", None),
            (["--selector-band", "20pb"], "not pb", None),
            (["--selector-band", "20pib"], "not pib", None),
            (["--selector-band", "20kbit"], "not kbit",
             None),
            (["--selector-band", "20gon"], "not gon", None),
            (["--selector-band", "20arcmin"],
             "not arcmin", None),
            (["--selector-band", "20agate"], "not agate",
             None),
            (["--selector-band", "20en"], "not en", None),
            (["--selector-band", "20.5cqb"],
             "whole number of funits, without a unit",
             None),
            (["--selector-band", "20.5rcap"],
             "whole number of funits, without a unit",
             None),
            (["--selector-band", "20.5deg"],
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
              and len(NEW_FLAGS) == 80)
        enum_hints = truesharp._enum_value_hints()
        check("enum hints present",
              all(enum_hints.get(("--profile", w))
                  == "standalone"
                  for w in ("authoring", "designing",
                            "drawing"))
              and all(enum_hints.get(("--profile", w))
                      == "modify"
                      for w in ("update-existing",
                                "upgrade-existing",
                                "retouch", "revise"))
              and enum_hints.get(("--mode", "substitute"))
              == "replace"
              and all(enum_hints.get(
                          ("--stab-host-time", w))
                      == "relocate"
                      for w in ("displace", "evict",
                                "bump", "nudge",
                                "move-time", "shift-time",
                                "allow-host-time",
                                "coexist-ok")))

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
        check("config absent hints both levels", True)
        # The XTRA axis tag in its own case.
        check("config XTRA case",
              "no xtra setting" in cfg_error("XTRA = true\n"))
        for text, want in (
                ('profile = "authoring"\n', "'standalone'"),
                ('profile = "drawing"\n', "'standalone'"),
                ('profile = "retouch"\n', "'modify'"),
                ('profile = "compose"\n',
                 "there is no 'compose' profile"),
                ('profile = "layout"\n',
                 "there is no 'layout' profile"),
                ('format = "log"\n',
                 "not a diagnostic format"),
                ('format = "color"\n', "not a format"),
                ('[modify]\nmode = "substitute"\n',
                 "did you mean 'replace'?"),
                ('[modify.components]\n'
                 'gasp = "substitute"\n',
                 "gasp supports only"),
                ('[modify]\nmode = "splice"\n',
                 "'splice' does not pick"),
                ('[modify.components]\ngasp = "swap"\n',
                 "gasp supports only"),
                ('[modify]\nstab_host_time = "displace"\n',
                 "'relocate'")):
            check(f"config enum {text.strip()!r}",
                  want in cfg_error(text), cfg_error(text))
        # The mis-suggestions the new branches replace.
        check("config authoring not auto",
              "did you mean 'auto'" not in
              cfg_error('profile = "authoring"\n'))
        check("config splice not replace",
              "did you mean 'replace'?" not in
              cfg_error('[modify]\nmode = "splice"\n'))
        for value, want in (
                ("20pb", "not pb"),
                ("20pib", "not pib"),
                ("20kbit", "not kbit"),
                ("20gon", "not gon"),
                ("20arcmin", "not arcmin"),
                ("20agate", "not agate"),
                ("20en", "not en"),
                ("20.5cqb", "whole number, without a unit"),
                ("20.5rcap",
                 "whole number, without a unit"),
                ("20.5deg", "whole number, without a unit")):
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
            "aalt", "abvf", "abvs", "afrc", "akhn",
            "blwf", "blws", "case", "chws", "cjct",
            "cpct", "cpsp", "dist", "drcs", "expt",
            "haln", "halt", "hist", "hojo", "jalt",
            "jp04", "jp78", "jp83", "jp90", "ljmo",
            "nalt", "nlck", "nukt", "pref", "pres",
            "pstf", "pwid", "qwid", "rand", "rphf",
            "tjmo", "twid", "unic", "valt", "vatu",
            "vchw", "vhal", "vjmo", "vkrn", "vpal",
            "XTRA", "XOPQ", "YOPQ", "YTLC", "YTUC",
            "YTAS", "YTDE", "YTFI",
            "xtra", "xopq", "yopq", "ytlc", "ytuc",
            "ytas", "ytde", "ytfi",
            "en", "ja", "zh", "ko", "de", "fr", "es",
            "it", "pt", "ru",
            "hiragana", "katakana", "kanji", "cjk",
            "digits", "letters", "punctuation",
            "direction", "writingMode", "hyphens",
            "tabSize", "textAlign", "verticalAlign",
            "overflowWrap", "wordBreak", "lineBreak",
            "rubyPosition")
        assert len(fields) == 88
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
            # direction already had its own item-level
            # hint (direction/origin/phantom fields).
            if code != "TH070" or \
                    ("layout/CSS/variation" not in msg
                     and "direction/origin/phantom"
                     not in msg):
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
        for word in ("aalt", "halt", "jp78", "xtra",
                     "ytuc", "hiragana", "kanji", "cjk",
                     "digits", "punctuation", "direction",
                     "hyphens"):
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
                ("20pb", "not pb"),
                ("20pib", "not pib"),
                ("20kbit", "not kbit"),
                ("20gon", "not gon"),
                ("20arcmin", "not arcmin"),
                ("20agate", "not agate"),
                ("20en", "not en"),
                ("20.5cqb", "whole funits, without a unit"),
                ("20.5rcap",
                 "whole funits, without a unit"),
                ("20.5deg", "whole funits, without a unit")):
            doc = copy.deepcopy(base)
            doc["glyphs"]["H"]["contours"][0][0]["x"] = value
            code, msg = outline_error(doc)
            if code != "TH070" or want not in msg:
                check(f"outline coord {value!r}", False, msg)
        check("outline string-coordinate hints", True)
        code, msg = outline_error({**base, "bogus": 1})
        check("outline bogus plain",
              code == "TH070" and "unexpected: 'bogus'" in msg)

        # --- _fast_contour equivalence ---------------------
        # Reference: the pre-compiler154 algorithm (the
        # skip-canonical test re-indexing contour[0], the
        # canonical scan, then the permuted-order dispatch
        # by sorted order).  Outcomes include the
        # exception type, for malformed first entries and
        # non-string keys.
        def reference(contour):
            obj = outline_input._Obj
            try:
                skip = contour[0][0][0] != "x" \
                    or contour[0][1][0] == "onCurve"
            except (TypeError, KeyError, IndexError):
                skip = False
            if not skip:
                try:
                    fast = [(x, y, 1 if on else 0)
                            for p in contour
                            if type(p) is obj
                            for (kx, x), (ky, y), (ko, on)
                            in (p,)
                            if kx == "x" and ky == "y"
                            and ko == "onCurve"
                            and type(x) is int
                            and type(y) is int
                            and type(on) is bool
                            and -32768 <= x <= 32767
                            and -32768 <= y <= 32767]
                except (TypeError, ValueError):
                    fast = None
                if fast is not None \
                        and len(fast) == len(contour):
                    return fast
            if not contour or type(contour[0]) is not obj \
                    or len(contour[0]) != 3:
                return None
            order = tuple(k for k, _v in contour[0])
            if sorted(order) != ["onCurve", "x", "y"] \
                    or order == ("x", "y", "onCurve"):
                return None
            try:
                cols = [dict(p) for p in contour]
                fast = [(d["x"], d["y"],
                         1 if d["onCurve"] else 0)
                        for p, d in zip(contour, cols)
                        if type(p) is obj
                        and tuple(k for k, _v in p) == order
                        and type(d["x"]) is int
                        and type(d["y"]) is int
                        and type(d["onCurve"]) is bool
                        and -32768 <= d["x"] <= 32767
                        and -32768 <= d["y"] <= 32767]
            except (TypeError, ValueError, KeyError):
                return None
            return fast if len(fast) == len(contour) else None

        def outcome(fn, contour):
            try:
                return ("ok", fn(contour))
            except Exception as e:  # noqa: BLE001
                return ("raise", type(e).__name__)

        rng = random.Random(154)
        orders = [("x", "y", "onCurve"), ("y", "x", "onCurve"),
                  ("x", "onCurve", "y"), ("y", "onCurve", "x"),
                  ("onCurve", "x", "y"), ("onCurve", "y", "x"),
                  ("x", "y", "z"), ("x", "x", "onCurve"),
                  ("x", "onCurve", "z")]
        malformed = [
            None, [0, 0, True], "vertex", 3, {"x": 0},
            [["x", 0], ["onCurve", True], ["y", 0]],
            [["y", 0], ["x", 0], ["onCurve", True]],
            "xoy", "xyz", "",
        ]
        mismatches = 0
        for _ in range(1200):
            contour = []
            for _i in range(rng.randrange(0, 6)):
                order = rng.choice(orders)
                vals = {"x": rng.choice(
                            [0, 100, -32768, 32767, 32768,
                             True, 1.5, "3"]),
                        "y": rng.choice([0, -100, 32767,
                                         -32769, False]),
                        "onCurve": rng.choice([True, False,
                                               1, "true"]),
                        "z": 0}
                roll = rng.random()
                if roll < 0.10:
                    contour.append(rng.choice(malformed))
                elif roll < 0.20:
                    # Malformed entries in the first
                    # vertex's slots, wrong field counts,
                    # and non-string keys (the sorted
                    # test compiler154 replaced raised
                    # on those; membership must not
                    # swallow that).
                    contour.append(outline_input._Obj(
                        rng.choice([
                            [("x", 0), 7, ("y", 0)],
                            [("x", 0), "onCurve", ("y", 0)],
                            [("x", 0), ["onCurve", True],
                             ("y", 0)],
                            [("x", 0), ("onCurve",),
                             ("y", 0)],
                            [("x", 0),
                             ("onCurve", True, 9),
                             ("y", 0)],
                            [("x", 0), {"onCurve": True},
                             ("y", 0)],
                            [("x", 0), ("onCurve", True)],
                            [("y", 0), ("x", 0)],
                            [("x", 0), ("y", 0),
                             ("onCurve", True), ("z", 1)],
                            [("onCurve", True), ("x", 0),
                             ("y", 0), ("z", 1)],
                            [(1, 0), ("y", 0),
                             ("onCurve", True)],
                            [(None, 0), ("y", 0),
                             ("onCurve", True)],
                            [(["x"], 0), ("y", 0),
                             ("onCurve", True)],
                            [(("x",), 0), ("y", 0),
                             ("onCurve", True)],
                            [7, ("y", 0), ("onCurve", True)],
                        ])))
                else:
                    contour.append(outline_input._Obj(
                        [(k, vals[k]) for k in order]))
            if outcome(outline_input._fast_contour, contour) \
                    != outcome(reference, contour):
                mismatches += 1
        # Whole-contour shapes the random walk does not
        # build: empty, a dict, a string.
        for contour in ([], {}, {"x": 1}, "", "xyz",
                        (outline_input._Obj(
                            [("y", 0), ("x", 0),
                             ("onCurve", True)]),)):
            if outcome(outline_input._fast_contour, contour) \
                    != outcome(reference, contour):
                mismatches += 1
        check("fast-contour equivalence 1200 cases",
              mismatches == 0, f"mismatches={mismatches}")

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
    print(f"test_compiler154_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
