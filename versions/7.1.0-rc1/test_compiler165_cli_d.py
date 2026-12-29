#!/usr/bin/env python3
"""compiler165 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- CLI argument slips beyond compiler164 name the fix or the
  concrete absence: language-code words
  --jpn --kor --zho --ara --urd --fas --hin --ben --tam --kan --mal --guj --pan --ori --asm --mar --mya --khm --tha --vie --ind --msa --spa --ita --por --nld --rus --ukr --bul --srp --hrv --slv --ces --slk --hun --tur --yid --amh --tir --som --hau --yor --ibo --swa --zul --xho --afr --eus --cat --glg --cym --gle --isl --est --lav --lit --fin --swe --dan --nor --fao --mlt --sqi --kaz --kir --tgk --uzb --tuk --aze --tat --bak --ava --lez --dar --inh --kbd --ady --abk --oss --tgl.
  Enum slips: --profile blank-font/scratch-font/
  empty-font -> standalone, alter-existing/
  transform-existing/adapt-existing -> modify,
  automatic-mode/default-mode/chosen-mode -> auto,
  peek-font/glance-font/browse-font/view-font name the
  distinction; --format plain-text-report/written-report/
  verbal-report -> text, parseable-json/coded-json/
  serialized-report -> json, chunk-json/batch-json/
  packet-json name the absence of that framing; --mode
  append-preserving/append-without-removing/
  add-without-deleting -> keep-append,
  overwrite-and-replace/overwrite-existing-instructions/
  substitute-new-instructions -> replace,
  reconcile-instructions/integrate-instructions/
  intertwine-instructions/braid-instructions name both
  modes; --stab-host-time enjoin-host-time/
  restrain-host-time/suppress-host-time -> forbid,
  rehome-host-time/resettle-host-time/
  transplant-host-time -> relocate, catalog-host-time/
  register-host-time/document-host-time name the absence
  of a log-only mode.
  --selector-band further length, volume, mass, area,
  and coin units (20shaku/20ken/20jo/20ri/20rin/20go/20sho/20to/20koku/20monme/20cun/20chi/20zhang/20jin/20liang/20mu/20qing/20angula/20hasta/20yojana/20kos/20gaz/20bigha/20katha/20wa/20sen/20yot/20rai/20ngan/20mina/20drachma/20denarius/20solidus/20ducat/20florin/20thaler)
  and a decimal with such a unit
  (20.5shaku/20.5koku/20.5thaler) name their fix.
  Unrelated slips keep the stock message (--bogus,
  --format yaml, --mode preserve, --stab-host-time
  ignore/tolerate, --selector-band inf/twenty).
- Config TOML slips at the same level: the absent
  settings above at both levels (shared
  _absent_setting_hint), the enum slips above (gasp
  included for append-preserving, overwrite-and-replace,
  and reconcile-instructions), and quoted selector_band
  units/spellings as on the CLI.
- Outline JSON slips: the language-code fields at top
  level, item level, and beside x/y/onCurve at vertex
  level; kind words jpn kor zho ara hin ben tam kan mal tha vie ind
  (type field, array vertex, and the onCurve string
  value); and string coordinates with the
  units/spellings above.  Codes stay TH070.
- Performance, result unchanged: _glyph_name_suggestions
  facts() reads digit presence off the character
  counts' distinct characters and skips the digit-
  stripping re.sub for digit-free names (the name is
  its own stripped form); the stripped form, digit
  flag, scores, thresholds, and suggestions are
  unchanged, non-ASCII digits included.
  Equivalence with the pre-compiler165 algorithm is
  pinned below (random ignored/missing lists with
  duplicates, empty and separator-only names, digits
  including non-ASCII digits, separators,
  casefold-expanding names, repeated characters, and
  non-ASCII names, plus boundary, tie, digit-only,
  and large-list cases); measured values are in the
  compiler165 system-D report, this suite pins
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
    """--jpn --kor --zho --ara --urd --fas --hin --ben --tam --kan --mal --guj --pan --ori --asm --mar --mya --khm --tha --vie --ind --msa --spa --ita --por --nld --rus --ukr --bul --srp --hrv --slv --ces --slk --hun --tur --yid --amh --tir --som --hau --yor --ibo --swa --zul --xho --afr --eus --cat --glg --cym --gle --isl --est --lav --lit --fin --swe --dan --nor --fao --mlt --sqi --kaz --kir --tgk --uzb --tuk --aze --tat --bak --ava --lez --dar --inh --kbd --ady --abk --oss --tgl""".split())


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
            (["--jpn"], 'no language selection'),
            (["--kor"], 'no language selection'),
            (["--ara"], 'no language selection'),
            (["--hin"], 'no language selection'),
            (["--spa"], 'no language selection'),
            (["--rus"], 'no language selection'),
            (["--tgl"], 'no language selection'),
            (['--profile', 'blank-font'], "did you mean 'standalone'?"),
            (['--profile', 'alter-existing'], "did you mean 'modify'?"),
            (['--profile', 'automatic-mode'], "did you mean 'auto'?"),
            (['--profile', 'peek-font'], 'there is no peek-font profile'),
            (['--profile', 'view-font'], 'there is no view-font profile'),
            (['--format', 'plain-text-report'], "did you mean 'text'?"),
            (['--format', 'parseable-json'], "did you mean 'json'?"),
            (['--format', 'serialized-report'], "did you mean 'json'?"),
            (['--format', 'chunk-json'], 'there is no chunk-json format'),
            (['--format', 'packet-json'], 'there is no packet-json format'),
            (['--mode', 'append-preserving'], "did you mean 'keep-append'?"),
            (['--mode', 'overwrite-and-replace'], "did you mean 'replace'?"),
            (['--mode', 'reconcile-instructions'], 'reconcile-instructions does not pick'),
            (['--mode', 'braid-instructions'], 'braid-instructions does not pick'),
            (['--stab-host-time', 'enjoin-host-time'], "did you mean 'forbid'?"),
            (['--stab-host-time', 'rehome-host-time'], "did you mean 'relocate'?"),
            (['--stab-host-time', 'catalog-host-time'], 'there is no log-only mode'),
            (["--selector-band", "20shaku"], "not shaku"),
            (["--selector-band", "20ken"], "not ken"),
            (["--selector-band", "20jo"], "not jo"),
            (["--selector-band", "20ri"], "not ri"),
            (["--selector-band", "20rin"], "not rin"),
            (["--selector-band", "20go"], "not go"),
            (["--selector-band", "20sho"], "not sho"),
            (["--selector-band", "20to"], "not to"),
            (["--selector-band", "20koku"], "not koku"),
            (["--selector-band", "20monme"], "not monme"),
            (["--selector-band", "20cun"], "not cun"),
            (["--selector-band", "20chi"], "not chi"),
            (["--selector-band", "20zhang"], "not zhang"),
            (["--selector-band", "20jin"], "not jin"),
            (["--selector-band", "20liang"], "not liang"),
            (["--selector-band", "20mu"], "not mu"),
            (["--selector-band", "20qing"], "not qing"),
            (["--selector-band", "20angula"], "not angula"),
            (["--selector-band", "20hasta"], "not hasta"),
            (["--selector-band", "20yojana"], "not yojana"),
            (["--selector-band", "20kos"], "not kos"),
            (["--selector-band", "20gaz"], "not gaz"),
            (["--selector-band", "20bigha"], "not bigha"),
            (["--selector-band", "20katha"], "not katha"),
            (["--selector-band", "20wa"], "not wa"),
            (["--selector-band", "20sen"], "not sen"),
            (["--selector-band", "20yot"], "not yot"),
            (["--selector-band", "20rai"], "not rai"),
            (["--selector-band", "20ngan"], "not ngan"),
            (["--selector-band", "20mina"], "not mina"),
            (["--selector-band", "20drachma"], "not drachma"),
            (["--selector-band", "20denarius"], "not denarius"),
            (["--selector-band", "20solidus"], "not solidus"),
            (["--selector-band", "20ducat"], "not ducat"),
            (["--selector-band", "20florin"], "not florin"),
            (["--selector-band", "20thaler"], "not thaler"),
            (["--selector-band", "20.5shaku"],
             "whole number of funits, without a unit"),
            (["--selector-band", "20.5koku"],
             "whole number of funits, without a unit"),
            (["--selector-band", "20.5thaler"],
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
              and len(hints) == 2485)
        enum_hints = truesharp._enum_value_hints()
        check("enum hints present",
              all(enum_hints.get(("--profile", w))
                      == "standalone"
                      for w in ("blank-font", "scratch-font", "empty-font"))
              and all(enum_hints.get(("--profile", w))
                      == "modify"
                      for w in ("alter-existing", "transform-existing", "adapt-existing"))
              and all(enum_hints.get(("--profile", w))
                      == "auto"
                      for w in ("automatic-mode", "default-mode", "chosen-mode"))
              and all(enum_hints.get(("--format", w))
                      == "text"
                      for w in ("plain-text-report", "written-report", "verbal-report"))
              and all(enum_hints.get(("--format", w))
                      == "json"
                      for w in ("parseable-json", "coded-json", "serialized-report"))
              and all(enum_hints.get(("--mode", w))
                      == "keep-append"
                      for w in ("append-preserving", "append-without-removing", "add-without-deleting"))
              and all(enum_hints.get(("--mode", w))
                      == "replace"
                      for w in ("overwrite-and-replace", "overwrite-existing-instructions", "substitute-new-instructions"))
              and all(enum_hints.get(("--stab-host-time", w))
                      == "forbid"
                      for w in ("enjoin-host-time", "restrain-host-time", "suppress-host-time"))
              and all(enum_hints.get(("--stab-host-time", w))
                      == "relocate"
                      for w in ("rehome-host-time", "resettle-host-time", "transplant-host-time"))
              and len(enum_hints) == 652)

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
              len(cli_config._absent_setting_hints()) == 2374)
        for text, want in (
                ('profile = "blank-font"\n',
                 "'standalone'"),
                ('profile = "alter-existing"\n',
                 "'modify'"),
                ('profile = "automatic-mode"\n',
                 "did you mean 'auto'?"),
                ('profile = "peek-font"\n',
                 "there is no 'peek-font' profile"),
                ('format = "plain-text-report"\n',
                 "did you mean 'text'?"),
                ('format = "parseable-json"\n',
                 "did you mean 'json'?"),
                ('format = "chunk-json"\n',
                 "no chunk-json format"),
                ('format = "packet-json"\n',
                 "no packet-json format"),
                ('[modify]\nmode = "append-preserving"\n',
                 "did you mean 'keep-append'?"),
                ('[modify.components]\ngasp = "append-preserving"\n',
                 "gasp supports only"),
                ('[modify]\nmode = "overwrite-and-replace"\n',
                 "did you mean 'replace'?"),
                ('[modify.components]\ngasp = "overwrite-and-replace"\n',
                 "gasp supports only"),
                ('[modify]\nmode = "reconcile-instructions"\n',
                 "'reconcile-instructions' does not pick"),
                ('[modify.components]\ngasp = "reconcile-instructions"\n',
                 "gasp supports only"),
                ('[modify]\nstab_host_time = "enjoin-host-time"\n',
                 "did you mean 'forbid'?"),
                ('[modify]\nstab_host_time = "rehome-host-time"\n',
                 "'relocate'"),
                ('[modify]\nstab_host_time = "catalog-host-time"\n',
                 "no log-only mode"),):
            check(f"config enum {text.strip()!r}",
                  want in cfg_error(text), cfg_error(text))
        for value, want in (
                ("20shaku", "not shaku"),
                ("20ken", "not ken"),
                ("20jo", "not jo"),
                ("20ri", "not ri"),
                ("20rin", "not rin"),
                ("20go", "not go"),
                ("20sho", "not sho"),
                ("20to", "not to"),
                ("20koku", "not koku"),
                ("20monme", "not monme"),
                ("20cun", "not cun"),
                ("20chi", "not chi"),
                ("20zhang", "not zhang"),
                ("20jin", "not jin"),
                ("20liang", "not liang"),
                ("20mu", "not mu"),
                ("20qing", "not qing"),
                ("20angula", "not angula"),
                ("20hasta", "not hasta"),
                ("20yojana", "not yojana"),
                ("20kos", "not kos"),
                ("20gaz", "not gaz"),
                ("20bigha", "not bigha"),
                ("20katha", "not katha"),
                ("20wa", "not wa"),
                ("20sen", "not sen"),
                ("20yot", "not yot"),
                ("20rai", "not rai"),
                ("20ngan", "not ngan"),
                ("20mina", "not mina"),
                ("20drachma", "not drachma"),
                ("20denarius", "not denarius"),
                ("20solidus", "not solidus"),
                ("20ducat", "not ducat"),
                ("20florin", "not florin"),
                ("20thaler", "not thaler"),
                ("20.5shaku", "whole number, without a unit"),
                ("20.5koku", "whole number, without a unit"),
                ("20.5thaler", "whole number, without a unit"),):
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
            """jpn kor zho ara urd fas hin ben tam kan mal guj pan ori asm mar mya khm tha vie ind msa spa ita por nld rus ukr bul srp hrv slv ces slk hun tur yid amh tir som hau yor ibo swa zul xho afr eus cat glg cym gle isl est lav lit fin swe dan nor fao mlt sqi kaz kir tgk uzb tuk aze tat bak ava lez dar inh kbd ady abk oss tgl""".split())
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
        for word in ('jpn', 'kor', 'zho', 'ara', 'hin', 'ben', 'tam', 'kan', 'mal', 'tha', 'vie', 'ind'):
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
                ("20shaku", "not shaku"),
                ("20ken", "not ken"),
                ("20jo", "not jo"),
                ("20ri", "not ri"),
                ("20rin", "not rin"),
                ("20go", "not go"),
                ("20sho", "not sho"),
                ("20to", "not to"),
                ("20koku", "not koku"),
                ("20monme", "not monme"),
                ("20cun", "not cun"),
                ("20chi", "not chi"),
                ("20zhang", "not zhang"),
                ("20jin", "not jin"),
                ("20liang", "not liang"),
                ("20mu", "not mu"),
                ("20qing", "not qing"),
                ("20angula", "not angula"),
                ("20hasta", "not hasta"),
                ("20yojana", "not yojana"),
                ("20kos", "not kos"),
                ("20gaz", "not gaz"),
                ("20bigha", "not bigha"),
                ("20katha", "not katha"),
                ("20wa", "not wa"),
                ("20sen", "not sen"),
                ("20yot", "not yot"),
                ("20rai", "not rai"),
                ("20ngan", "not ngan"),
                ("20mina", "not mina"),
                ("20drachma", "not drachma"),
                ("20denarius", "not denarius"),
                ("20solidus", "not solidus"),
                ("20ducat", "not ducat"),
                ("20florin", "not florin"),
                ("20thaler", "not thaler"),
                ("20.5shaku", "whole funits, without a unit"),
                ("20.5koku", "whole funits, without a unit"),
                ("20.5thaler", "whole funits, without a unit"),):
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
        # Reference: the pre-compiler165 algorithm (normalized()
        # as in compiler164, the digit-stripped
        # form as a re.sub of \d on every name
        # and digit presence over the whole name, the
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

        rng = random.Random(165)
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
    print(f"test_compiler165_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
