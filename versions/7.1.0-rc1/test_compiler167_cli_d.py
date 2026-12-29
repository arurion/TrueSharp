#!/usr/bin/env python3
"""compiler167 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- CLI argument slips beyond compiler166 name the fix or the
  concrete absence: country-code words
  --jp --kr --cn --tw --hk --sg --my --ua --th --vn --ph --mm --kh --la --mn --np --bt --bd --pk --lk --af --ir --iq --tr --eg --ng --ke --et --gh --ma --dz --tn --sd --ao --zm --zw --mz --cm --ug --tz --sn --ml --bf --ne --td --so --er --dj --mr --ga --cg --bw --na --ls --sz --il --sa --ae --qa --kw --om --bh --jo --lb --sy --ye --ps --uz --kz --kg --tj --tm --az --ge --am --by --md --rs --hr --ba.
  Enum slips: --profile debut-font/maiden-font/
  premiere-font -> standalone, restore-existing/
  rejuvenate-existing/modernize-existing -> modify,
  presumed-mode/supposed-mode/assumed-mode -> auto,
  behold-font/witness-font/regard-font/
  contemplate-font name the distinction; --format
  essay-report/memoir-report/chronicle-report -> text,
  braced-json/curly-json/quoted-json -> json,
  parcel-json/bundle-json/crate-json name the absence
  of that framing; --mode append-and-retain/
  retain-then-append/safeguard-and-append ->
  keep-append, supplant-instructions/
  oust-instructions/evict-instructions -> replace,
  weld-instructions/splice-instructions/
  graft-instructions/stitch-instructions name both
  modes; --stab-host-time preclude-host-time/
  thwart-host-time/forestall-host-time -> forbid,
  oust-host-time/dislodge-host-time/
  uproot-host-time -> relocate, monitor-host-time/
  tally-host-time/ledger-host-time name the absence
  of a log-only mode.
  --selector-band further currency units
  (20franc/20mark/20krone/20krona/20zloty/20forint/20lev/20leu/20kuna/20tolar/20litas/20lats/20kroon/20lek/20denar/20som/20tenge/20manat/20lari/20riel/20kip/20kyat/20taka/20rupee/20peso/20sol/20bolivar/20guarani/20quetzal/20lempira/20cordoba/20balboa/20dong/20baht/20ringgit/20rupiah)
  and a decimal with such a unit
  (20.5franc/20.5som/20.5rupiah) name their fix.
  Unrelated slips keep the stock message (--bogus,
  --format yaml, --mode preserve, --stab-host-time
  ignore/tolerate, --selector-band inf/twenty).
- Config TOML slips at the same level: the absent
  settings above at both levels (shared
  _absent_setting_hint), the enum slips above (gasp
  included for append-and-retain, supplant-
  instructions, and weld-instructions), and quoted
  selector_band units/spellings as on the CLI.
- Outline JSON slips: the country-code fields at top
  level, item level, and beside x/y/onCurve at vertex
  level; kind words jp kr cn tw hk sg my ua th vn ph mm
  (type field, array vertex, and the onCurve string
  value); and string coordinates with the
  units/spellings above.  Codes stay TH070.
- Performance, result unchanged: _glyph_name_suggestions
  pair scoring is inlined into the candidate scan and
  the extra side's facts are unpacked once per extra
  instead of a score() call and an unpack per pair;
  the bounds, counts, scores, thresholds, and
  suggestions are unchanged.
  Equivalence with the pre-compiler167 algorithm is
  pinned below (random ignored/missing lists with
  duplicates, empty and separator-only names, digits
  including non-ASCII digits, separators,
  casefold-expanding names, repeated characters, and
  non-ASCII names, plus boundary, tie, digit-only,
  and large-list cases); measured values are in the
  compiler167 system-D report, this suite pins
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
    """--jp --kr --cn --tw --hk --sg --my --ua --th --vn --ph --mm --kh --la --mn --np --bt --bd --pk --lk --af --ir --iq --tr --eg --ng --ke --et --gh --ma --dz --tn --sd --ao --zm --zw --mz --cm --ug --tz --sn --ml --bf --ne --td --so --er --dj --mr --ga --cg --bw --na --ls --sz --il --sa --ae --qa --kw --om --bh --jo --lb --sy --ye --ps --uz --kz --kg --tj --tm --az --ge --am --by --md --rs --hr --ba""".split())
UNITS = tuple(
    """franc mark krone krona zloty forint lev leu kuna tolar litas lats kroon lek denar som tenge manat lari riel kip kyat taka rupee peso sol bolivar guarani quetzal lempira cordoba balboa dong baht ringgit rupiah""".split())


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
            (["--jp"], 'no country/region selection'),
            (["--kr"], 'no country/region selection'),
            (["--cn"], 'no country/region selection'),
            (["--hk"], 'no country/region selection'),
            (["--eg"], 'no country/region selection'),
            (["--il"], 'no country/region selection'),
            (["--ba"], 'no country/region selection'),
            (['--profile', 'debut-font'], "did you mean 'standalone'?"),
            (['--profile', 'restore-existing'], "did you mean 'modify'?"),
            (['--profile', 'presumed-mode'], "did you mean 'auto'?"),
            (['--profile', 'behold-font'], 'there is no behold-font profile'),
            (['--profile', 'contemplate-font'], 'there is no contemplate-font profile'),
            (['--format', 'essay-report'], "did you mean 'text'?"),
            (['--format', 'braced-json'], "did you mean 'json'?"),
            (['--format', 'quoted-json'], "did you mean 'json'?"),
            (['--format', 'parcel-json'], 'there is no parcel-json format'),
            (['--format', 'crate-json'], 'there is no crate-json format'),
            (['--mode', 'append-and-retain'], "did you mean 'keep-append'?"),
            (['--mode', 'supplant-instructions'], "did you mean 'replace'?"),
            (['--mode', 'weld-instructions'], 'weld-instructions does not pick'),
            (['--mode', 'stitch-instructions'], 'stitch-instructions does not pick'),
            (['--stab-host-time', 'preclude-host-time'], "did you mean 'forbid'?"),
            (['--stab-host-time', 'oust-host-time'], "did you mean 'relocate'?"),
            (['--stab-host-time', 'monitor-host-time'], 'there is no log-only mode'),
        ]
        cli_cases += [(["--selector-band", f"20{u}"], f"not {u}")
                      for u in UNITS]
        cli_cases += [(["--selector-band", f"20.5{u}"],
                       "whole number of funits, without a unit")
                      for u in ("franc", "som", "rupiah")]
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
              and len(hints) == 2565)
        enum_hints = truesharp._enum_value_hints()
        check("enum hints present",
              all(enum_hints.get(("--profile", w))
                      == "standalone"
                      for w in ("debut-font", "maiden-font", "premiere-font"))
              and all(enum_hints.get(("--profile", w))
                      == "modify"
                      for w in ("restore-existing", "rejuvenate-existing", "modernize-existing"))
              and all(enum_hints.get(("--profile", w))
                      == "auto"
                      for w in ("presumed-mode", "supposed-mode", "assumed-mode"))
              and all(enum_hints.get(("--format", w))
                      == "text"
                      for w in ("essay-report", "memoir-report", "chronicle-report"))
              and all(enum_hints.get(("--format", w))
                      == "json"
                      for w in ("braced-json", "curly-json", "quoted-json"))
              and all(enum_hints.get(("--mode", w))
                      == "keep-append"
                      for w in ("append-and-retain", "retain-then-append", "safeguard-and-append"))
              and all(enum_hints.get(("--mode", w))
                      == "replace"
                      for w in ("supplant-instructions", "oust-instructions", "evict-instructions"))
              and all(enum_hints.get(("--stab-host-time", w))
                      == "forbid"
                      for w in ("preclude-host-time", "thwart-host-time", "forestall-host-time"))
              and all(enum_hints.get(("--stab-host-time", w))
                      == "relocate"
                      for w in ("oust-host-time", "dislodge-host-time", "uproot-host-time"))
              and len(enum_hints) == 679)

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
            key = flag[2:]
            for where, text in (
                    ("top", f"{key} = true\n"),
                    ("modify", f"[modify]\n{key} = true\n")):
                msg = cfg_error(text)
                if "did you mean" in msg or \
                        "allowed:" in msg or \
                        f"no {key} setting" not in msg:
                    check(f"config {where} {key}", False,
                          msg)
        check("config absent hints both levels",
              len(cli_config._absent_setting_hints()) == 2454)
        for text, want in (
                ('profile = "debut-font"\n',
                 "'standalone'"),
                ('profile = "restore-existing"\n',
                 "'modify'"),
                ('profile = "presumed-mode"\n',
                 "did you mean 'auto'?"),
                ('profile = "behold-font"\n',
                 "there is no 'behold-font' profile"),
                ('format = "essay-report"\n',
                 "did you mean 'text'?"),
                ('format = "braced-json"\n',
                 "did you mean 'json'?"),
                ('format = "parcel-json"\n',
                 "no parcel-json format"),
                ('format = "crate-json"\n',
                 "no crate-json format"),
                ('[modify]\nmode = "append-and-retain"\n',
                 "did you mean 'keep-append'?"),
                ('[modify.components]\ngasp = "append-and-retain"\n',
                 "gasp supports only"),
                ('[modify]\nmode = "supplant-instructions"\n',
                 "did you mean 'replace'?"),
                ('[modify.components]\ngasp = "supplant-instructions"\n',
                 "gasp supports only"),
                ('[modify]\nmode = "weld-instructions"\n',
                 "'weld-instructions' does not pick"),
                ('[modify.components]\ngasp = "weld-instructions"\n',
                 "gasp supports only"),
                ('[modify]\nstab_host_time = "preclude-host-time"\n',
                 "did you mean 'forbid'?"),
                ('[modify]\nstab_host_time = "oust-host-time"\n',
                 "'relocate'"),
                ('[modify]\nstab_host_time = "monitor-host-time"\n',
                 "no log-only mode"),):
            check(f"config enum {text.strip()!r}",
                  want in cfg_error(text), cfg_error(text))
        for value, want in (
                [(f"20{u}", f"not {u}") for u in UNITS]
                + [(f"20.5{u}", "whole number, without a unit")
                   for u in ("franc", "som", "rupiah")]):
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

        fields = tuple(f[2:] for f in NEW_FLAGS)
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
        for word in ('jp', 'kr', 'cn', 'tw', 'hk', 'sg', 'my', 'ua', 'th', 'vn', 'ph', 'mm'):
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
                [(f"20{u}", f"not {u}") for u in UNITS]
                + [(f"20.5{u}", "whole funits, without a unit")
                   for u in ("franc", "som", "rupiah")]):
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
        # Reference: the all-pairs score() algorithm
        # (normalized() as in compiler164, digit
        # presence off the counts and the
        # digit-stripping re.sub only where a
        # digit is present as in compiler165,
        # the counts nested as (items, counter)
        # with len(items) and min() read per
        # pair and the facts looked up by name
        # per pair; all pairs scored, with the
        # large-list case offering only
        # case/separator-only pairs, as before
        # compiler167 inlined the scoring).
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

        rng = random.Random(167)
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
    print(f"test_compiler167_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
