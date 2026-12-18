#!/usr/bin/env python3
"""Embed the generated 7.1 Lean tables into the main Lean file.

Round 5 integration (reports/round5-lean-spec.md): the generated
tables `truesharp-7.1.0-rc1-normative71-draft.lean` (by
extract_normative71.py) and `truesharp-7.1.0-rc1-semantic71-draft.lean`
(by extract_semantic71.py) are embedded verbatim at the end of
`truesharp-7.1.0-rc1-lean4-all-draft.lean`, between GENERATED
markers.  The embedded regions must never be hand-edited.

Update procedure after any spec edit:
  1. python3 ga-lean/extract_normative71.py
  2. python3 ga-lean/extract_semantic71.py
     (re-adjudicate any new deontic-conflict candidate; the
     semantic layer is candidate generation + human adjudication,
     not a proof of absence of contradiction)
  3. python3 ga-lean/sync_generated_into_main.py
  4. recompile the main Lean file and update the declaration
     snapshot / hashes recorded in the tests and GA report.

Usage:
  sync_generated_into_main.py           replace embedded regions
  sync_generated_into_main.py --check   fail if embedded regions
                                        differ from generated files
"""
import hashlib
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = os.path.join(HERE, "truesharp-7.1.0-rc1-lean4-all-draft.lean")
TABLES = [
    ("normative71",
     os.path.join(HERE, "truesharp-7.1.0-rc1-normative71-draft.lean")),
    ("semantic71",
     os.path.join(HERE, "truesharp-7.1.0-rc1-semantic71-draft.lean")),
]


def begin(name):
    return f"/- ===== BEGIN GENERATED: {name} (do not hand-edit) ===== -/"


def end(name):
    return f"/- ===== END GENERATED: {name} ===== -/"


def region_pattern(name):
    return re.compile(
        re.escape(begin(name)) + r"\n(.*?)" + re.escape(end(name)),
        re.S)


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def main(argv):
    check = "--check" in argv
    text = read(MAIN)
    out = text
    stale = []
    for name, path in TABLES:
        generated = read(path)
        if not generated.endswith("\n"):
            generated += "\n"
        pat = region_pattern(name)
        matches = pat.findall(out)
        if len(matches) != 1:
            print(f"FAIL {name}: expected exactly 1 GENERATED region "
                  f"in main Lean file, found {len(matches)}")
            return 1
        if matches[0] != generated:
            stale.append(name)
        out = pat.sub(
            lambda _m, g=generated, n=name:
                begin(n) + "\n" + g + end(n),
            out, count=1)
        digest = hashlib.sha256(generated.encode("utf-8")).hexdigest()
        print(f"{name}: {len(generated.splitlines())} lines "
              f"sha256={digest} "
              f"{'STALE' if name in stale else 'in sync'}")
    if check:
        if stale:
            print(f"FAIL embedded regions stale: {stale}; run "
                  "extractors, then sync_generated_into_main.py")
            return 1
        print("PASS embedded GENERATED regions match generated files")
        return 0
    if out != text:
        with open(MAIN, "w", encoding="utf-8") as f:
            f.write(out)
        print(f"wrote {MAIN}: {len(out.splitlines())} lines "
              f"{len(out.encode('utf-8'))} bytes")
    else:
        print("main Lean file already in sync (no change)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
