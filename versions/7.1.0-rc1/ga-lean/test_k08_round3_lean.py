#!/usr/bin/env python3
"""K08 round 3: NormativeLaw71 re-extraction correspondence checks.

Independently re-parses the 7.1 spec (normative body = lines
before the 7.4 changelog heading) and the generated Lean tables
in truesharp-7.1.0-rc1-normative71-draft.lean, and compares
section / cross-reference / MUST-occurrence rows exactly, in
order.  Also checks the embedded spec SHA-256, that every clause
excerpt is a verbatim substring of its cited spec line, that the
generator's --check passes, and quantifies the old rc63-based
NormativeLaw drift that this supersedes as an inventory.

Scope honesty: mechanical inventory correspondence only.  Semantic
deontic classification/conflict checking, threshold mentions,
precedence edges, term DAG and representative-point
formalization are NOT re-extracted and remain FAIL/unproven.
Lean compilation is checked separately (lean binary); this test
does not invoke it.  No GA/freeze/completion claim.
"""
import hashlib
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SPEC = os.path.join(ROOT, "spec", "truesharp-spec-7.1.0-rc1-draft.md")
LEAN71 = os.path.join(os.path.dirname(__file__),
                      "truesharp-7.1.0-rc1-normative71-draft.lean")
LEAN_MAIN = os.path.join(os.path.dirname(__file__),
                         "truesharp-7.1.0-rc1-lean4-all-draft.lean")
GENERATOR = os.path.join(os.path.dirname(__file__),
                         "extract_normative71.py")

fails = []
count = 0


def check(name, ok, detail=""):
    global count
    count += 1
    print(f"{'PASS' if ok else 'FAIL'} {name}"
          + (f" -- {detail}" if detail else ""))
    if not ok:
        fails.append(name)


spec_text = open(SPEC, encoding="utf-8").read()
spec_lines = spec_text.splitlines()
lean71 = open(LEAN71, encoding="utf-8").read()
lean_main = open(LEAN_MAIN, encoding="utf-8").read()

# --- independent spec parse ---
heading_re = re.compile(r"^#{2,5} (\d+(?:\.\d+)*)\.?\s+(.*)$")
changelog_line = None
in_fence = False
for i, line in enumerate(spec_lines, 1):
    if line.startswith("```"):
        in_fence = not in_fence
    elif not in_fence:
        m = heading_re.match(line)
        if m and m.group(1) == "7.4":
            changelog_line = i
            break
check("7.4 changelog heading found", changelog_line is not None,
      f"line={changelog_line}")

sections, crossrefs, clauses, precedence = [], [], [], []
sec_index = {}
cur = None
in_fence = False
for i, line in enumerate(spec_lines[:changelog_line - 1], 1):
    if line.startswith("```"):
        in_fence = not in_fence
        continue
    if in_fence:
        continue
    m = heading_re.match(line)
    if m:
        sec_index[m.group(1)] = len(sections)
        sections.append((m.group(1), i, m.group(2).strip()))
        cur = sec_index[m.group(1)]
        continue
    for rm in re.finditer(r"(?<![\d.])(\d+(?:\.\d+)+)\s*節", line):
        crossrefs.append((cur, rm.group(1), i))
    for mm in re.finditer(r"MUST NOT|MUST|MAY(?![A-Z])", line):
        mod = {"MUST": "must", "MUST NOT": "mustNot",
               "MAY": "may"}[mm.group(0)]
        lo, hi = max(0, mm.start() - 30), min(len(line), mm.end() + 30)
        clauses.append((cur, i, mod, line[lo:hi]))
    toks = re.findall(r"TH\d{3}|＞", line)
    for a, b, c in zip(toks, toks[1:], toks[2:]):
        if b == "＞":
            precedence.append((cur, i, int(a[2:]), int(c[2:])))
crossrefs = [(f, sec_index[t], i) for f, t, i in crossrefs]
print(f"spec body: sections={len(sections)} "
      f"crossrefs={len(crossrefs)} clauses={len(clauses)} "
      f"precedence={len(precedence)}")


def unescape(s):
    out, i = [], 0
    while i < len(s):
        if s[i] == "\\" and i + 1 < len(s):
            nxt = s[i + 1]
            if nxt == "t":
                out.append("\t")
                i += 2
            elif nxt == "x":
                out.append(chr(int(s[i + 2:i + 4], 16)))
                i += 4
            else:
                out.append(nxt)
                i += 2
        else:
            out.append(s[i])
            i += 1
    return "".join(out)


STR = r'"((?:[^"\\]|\\.)*)"'
lean_secs = [(unescape(s), int(line), unescape(t)) for _, s, line, t
             in re.findall(rf"⟨(\d+), {STR}, (\d+), {STR}⟩", lean71)]
lean_refs = [(None if f == "none" else int(f[6:-1]), int(t), int(line))
             for f, t, line in re.findall(
                 r"⟨(none|\(some \d+\)), (\d+), (\d+)⟩", lean71)]
lean_clauses = [(None if s == "none" else int(s[6:-1]), int(line), mod,
                 unescape(ex))
                for _, s, line, mod, ex in re.findall(
                    rf"⟨(\d+), (none|\(some \d+\)), (\d+), "
                    rf"\.(must|mustNot|may), {STR}⟩", lean71)]
lean_prec = [(None if s == "none" else int(s[6:-1]), int(line),
              int(hi), int(lo))
             for s, line, hi, lo in re.findall(
                 r"⟨(none|\(some \d+\)), (\d+), (\d+), (\d+)⟩",
                 lean71)]
print(f"lean71: sections={len(lean_secs)} crossrefs={len(lean_refs)} "
      f"clauses={len(lean_clauses)} precedence={len(lean_prec)}")

check("sections71 == spec headings (115, in order, line+title)",
      lean_secs == sections and len(sections) == 115,
      f"lean={len(lean_secs)} spec={len(sections)}")
# 460 -> 463: round5 TH069 spec reflection added 5.7.7.3 / 5.3 /
# 5.2 section references (reports/round5-lean-spec.md).
# 463 -> 466: round7 spec edits (K05 5.7.6.4 / K06 5.6.2 etc.)
# added 3 dotted cross-references; table == spec exactly, the
# count snapshot follows the regenerated table at round7
# integration (reports/round7.md). Not a relaxation.
check("crossRefs71 == spec dotted crossrefs (466, in order)",
      lean_refs == crossrefs and len(crossrefs) == 466,
      f"lean={len(lean_refs)} spec={len(crossrefs)}")
# 401 -> 403 -> 405 -> 410 -> 413: round3 spec edits (K04/K06),
# round5 5.7.6.4 type-annotation clauses (must+3/mustNot+2,
# crossrefs +6), and round5 TH069 reflection (must+1/mustNot+2,
# crossrefs +3) added MUST/MUST NOT occurrences; table == spec
# exactly (reports/round5-spec-types.md, round5-lean-spec.md).
check("clauses71 == spec MUST occurrences (413, in order)",
      lean_clauses == clauses and len(clauses) == 413,
      f"lean={len(lean_clauses)} spec={len(clauses)}")
from collections import Counter
check("modality counts must=285 mustNot=127 may=1",
      Counter(c[2] for c in clauses)
      == Counter({"must": 285, "mustNot": 127, "may": 1}),
      str(Counter(c[2] for c in clauses)))
check("precedence71 == spec adjacent TH>TH pairs (56, in order)",
      lean_prec == precedence and len(precedence) == 56,
      f"lean={len(lean_prec)} spec={len(precedence)} "
      f"distinct={len({(h, l) for _, _, h, l in precedence})}")
check("precedence new pairs vs old table: TH014>TH069, "
      "TH032>TH007, TH101>TH113 present",
      {(14, 69), (32, 7), (101, 113)}
      <= {(h, l) for _, _, h, l in precedence})
check("every clause excerpt verbatim substring of cited spec line",
      all(ex in spec_lines[line - 1]
          for _, line, _, ex in lean_clauses))
check("every crossref target resolves inside body",
      all(0 <= t < len(sections) and line < changelog_line
          for _, t, line in lean_refs))
check("preamble rows present (fromIdx/secIdx = none)",
      sum(1 for f, _, _ in lean_refs if f is None) > 0,
      f"preamble crossrefs="
      f"{sum(1 for f, _, _ in lean_refs if f is None)}")

sha = hashlib.sha256(spec_text.encode("utf-8")).hexdigest()
check("lean71 header embeds current spec SHA-256", sha in lean71, sha)
check("lean71 no anchored sorry/axiom",
      not re.search(r"^(sorry|axiom)\b", lean71, re.M))
check("lean71 header states FAIL scope (not full re-extraction)",
      "NOT established here (FAIL / unproven, unchanged)" in lean71
      and "No GA/freeze/completion" in lean71)

o = subprocess.run([sys.executable, GENERATOR, "--check"],
                   capture_output=True, text=True)
check("generator --check passes (table not stale)",
      o.returncode == 0, o.stdout.strip()[:160])

# --- old NormativeLaw drift quantification ---
m = re.search(r"private def secChunk0.*?def allSections",
              lean_main, re.S)
old_secs = re.findall(r'⟨\.s[\w]+, "([\d.]+)", (\d+),', m.group(0)) \
    if m else []
new_map = {s: line for s, line, _ in sections}
same_line = sum(1 for s, line in old_secs
                if new_map.get(s) == int(line))
new_only = [s for s in new_map if s not in {a for a, _ in old_secs}]
print(f"old NormativeLaw: sections={len(old_secs)} "
      f"same-line={same_line} new-only={len(new_only)} {new_only}")
check("old table drift: 82 sections, 0 line numbers still match, "
      "33 body sections missing (1.1.1/1.1.2/5.7 subtree)",
      len(old_secs) == 82 and same_line == 0 and len(new_only) == 33
      and "5.7.7.3" in new_only)
check("main lean discloses round5 integration + historical old table",
      "still NOT a full re-extraction" in lean_main
      and "retained as a historical" in lean_main
      and "BEGIN GENERATED: normative71" in lean_main)

print(f"RESULT: {count - len(fails)}/{count} checks PASS, "
      f"{len(fails)} FAIL (inventory correspondence only; "
      "subject/threshold/term tables remain "
      "FAIL; no GA/freeze declaration)")
sys.exit(1 if fails else 0)
