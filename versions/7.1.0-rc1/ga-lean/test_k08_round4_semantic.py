#!/usr/bin/env python3
"""K08 round 4: semantic clause layer + deontic candidate check.

Independent re-parse of the spec (separate code from
extract_semantic71.py) compared row-by-row against the
generated Lean table; excerpt verbatimness; candidate-set
recomputation; adjudication coverage (every candidate must
have a recorded human adjudication below -- a new candidate
FAILS this test until adjudicated, it is never silently
absorbed); synthetic-injection non-vacuity; old rc63 table
vacuity quantification.  Expectations are not rewritten to
fit: counts below are the current spec snapshot and a spec
edit that changes them fails here until re-adjudicated.
No GA/freeze/completion claim.
"""
import collections
import hashlib
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SPEC = os.path.join(ROOT, "spec", "truesharp-spec-7.1.0-rc1-draft.md")
LEAN = os.path.join(os.path.dirname(__file__),
                    "truesharp-7.1.0-rc1-semantic71-draft.lean")
MAIN = os.path.join(os.path.dirname(__file__),
                    "truesharp-7.1.0-rc1-lean4-all-draft.lean")

fails, count = [], 0


def check(name, ok, detail=""):
    global count
    count += 1
    print(f"{'PASS' if ok else 'FAIL'} {name}"
          + (f" -- {detail}" if detail else ""))
    if not ok:
        fails.append(name)


spec_text = open(SPEC, encoding="utf-8").read()
spec_lines = spec_text.splitlines()
sha = hashlib.sha256(spec_text.encode("utf-8")).hexdigest()
lean = open(LEAN, encoding="utf-8").read()

# --- independent re-parse -------------------------------------
HEAD = re.compile(r"^#{2,5} (\d+(?:\.\d+)*)\.?\s+")
LEX = [("mustNot", r"MUST NOT"), ("must", r"MUST(?! NOT)"),
       ("may", r"MAY(?![A-Z])"), ("shouldNot", r"SHOULD NOT"),
       ("should", r"SHOULD(?! NOT)"),
       # round 9: general form + continuative (see
       # reports/round9-k08.md); independent re-parse must
       # use the same stated lexicon as the generator.
       ("mustNot", r"てはならない|てはならず"),
       ("must", r"なければならない|なければならず"),
       ("may", r"してよい|してもよい"),
       ("mustNot", r"禁止(?:される|する|だ|である|され、)"),
       ("must", r"必須(?:である|とし|とする|だ)")]
EMIT = re.compile(r"を送出|とする|を報告|として止め|へ化け|に化け"
                  r"|として処理|で止める")
secs, sec_idx, cur, cur_sec, fence = [], {}, None, None, False
clauses = []
for i, line in enumerate(spec_lines, 1):
    if line.startswith("```"):
        fence = not fence
        continue
    if fence:
        continue
    m = HEAD.match(line)
    if m:
        if m.group(1) == "7.4":
            break
        cur_sec = m.group(1)
        if cur_sec not in sec_idx:
            sec_idx[cur_sec] = len(secs)
            secs.append(cur_sec)
        cur = sec_idx[cur_sec]
        continue
    # sentence segments on 。 / table |
    parts, start = [], 0
    for mm in re.finditer(r"。|\|", line):
        seg = line[start:mm.end()] if mm.group(0) == "。" \
            else line[start:mm.start()]
        if seg.strip():
            parts.append(seg)
        start = mm.end()
    if line[start:].strip():
        parts.append(line[start:])
    for seg in parts:
        hits = []
        for mod, pat in LEX:
            for hm in re.finditer(pat, seg):
                hits.append((hm.start(), hm.end(), mod, hm.group(0)))
        hits.sort()
        ded, end = [], -1
        for s, e, mod, t in hits:
            if s >= end:
                ded.append((s, e, mod, t))
                end = e
        merged, skip = [], set()
        for k, (s, e, mod, t) in enumerate(ded):
            if k in skip:
                continue
            kind = 0 if t.isascii() else 1
            if not t.isascii():
                for j in range(k + 1, len(ded)):
                    s2, _e2, mod2, t2 = ded[j]
                    if (mod2 == mod and t2.isascii()
                            and s2 - e <= 14 and "(" in seg[e:s2]):
                        kind, _ = 2, skip.add(j)
                        break
            merged.append((mod, kind))
        if not merged:
            continue
        emit, ment = set(), set()
        for tm in re.finditer(r"TH(\d{3})", seg):
            (emit if EMIT.search(seg[tm.end():tm.end() + 30])
             else ment).add(int(tm.group(1)))
        actor = 0
        for code, pat in [(1, r"コンパイラ(?:は|が|も)"),
                          (2, r"(?:適合)?実装(?:は|が|も)"),
                          (3, r"(?:字句解析器|パーサ)(?:は|が|も)"),
                          (4, r"ソース(?:コード)?(?:は|が|も)"),
                          (5, r"ユーザー(?:は|が|も)")]:
            if re.search(pat, seg):
                actor = code
                break
        for mod, kind in merged:
            clauses.append((cur, i, mod, kind, cur_sec == "1.2",
                            "rc64 では" in seg and "だった" in seg,
                            bool(re.search(
                                r"場合|とき|ならば|限り|においては",
                                seg)),
                            actor, sorted(emit),
                            sorted(ment - emit),
                            seg.strip()[:200]))

# --- parse Lean rows ------------------------------------------
STR = r'"((?:[^"\\]|\\.)*)"'
# Round 6 appended subjectMask/primarySubject/condMask/
# condNums/specificObjTokens after the excerpt and round 7
# appended genericObjTokens/surfaceTokenMask/objTokenCount
# round 10 rareObjTokens before the mask and round 11
# surfaceOverflowTokenMask after it;
# this round-4 test still compares the original fields only
# (the new fields are checked by test_k08_round6_k08.py and
# test_k08_round7_k08.py).
row_re = re.compile(
    r"⟨(\d+), (none|\(some (\d+)\)), (\d+), \.(\w+), (\d+), "
    r"(true|false), (true|false), (true|false), (\d+), "
    r"\[([0-9, ]*)\], \[([0-9, ]*)\], " + STR +
    r", \d+, \d+, \d+, \[[0-9, ]*\], \[[0-9, ]*\], "
    r"\[[0-9, ]*\], \[[0-9, ]*\], \d+, \d+, \d+, \d+⟩")  # +compiler38 mask field


def unesc(s):
    return re.sub(r"\\(.)",
                  lambda m: {"n": "\n", "t": "\t"}.get(m.group(1),
                                                       m.group(1)),
                  s)


def nums(s):
    return [int(x) for x in s.split(",") if x.strip()]


lean_rows = []
# table rows only (exclude synthDuty/synthProhib witnesses)
for m in row_re.finditer(lean.split("\ndef clausesS :")[0]):
    lean_rows.append((
        None if m.group(2) == "none" else int(m.group(3)),
        int(m.group(4)), m.group(5), int(m.group(6)),
        m.group(7) == "true", m.group(8) == "true",
        m.group(9) == "true", int(m.group(10)),
        nums(m.group(11)), nums(m.group(12)), unesc(m.group(13))))

# 484 -> 489 -> 492: round5 5.7.6.4 type-annotation clauses
# (must+3/mustNot+2; reports/round5-spec-types.md) and round5
# TH069 reflection (must+1/mustNot+2, all bilingual;
# reports/round5-lean-spec.md). Candidate set unchanged in both,
# so no new adjudication was needed.  492 -> 519 in round 9:
# lexicon promotion of the general てはならない/てはならず
# and continuative 禁止され、 (mustNot+27, reports/
# round9-k08.md); candidate set grew by 6 codes, adjudicated
# below.  519 -> 521 in compiler round 7 (reports/
# compiler7-k08.md): two may clauses for the replace static
# proof (accept only if all conditions hold / unreachable
# references may still be TH073); candidate set unchanged.
# A parallel compiler-7 spec edit then added the
# auto-remove opt-in paragraph (521 -> 524: may+2/must+1,
# inserted at 453); candidate set still unchanged.
check("clause count snapshot 524", len(clauses) == 524,
      f"reparse={len(clauses)}")
check("lean rows == independent reparse (ordered, all fields)",
      lean_rows == clauses,
      f"lean={len(lean_rows)} reparse={len(clauses)}")
check("spec SHA embedded in lean header", sha in lean, sha)
mods = collections.Counter(c[2] for c in clauses)
check("modality counts must324/mustNot181/may12/should6/shouldNot1",
      mods == {"must": 324, "mustNot": 181, "may": 12,
               "should": 6, "shouldNot": 1}, str(dict(mods)))
kinds = collections.Counter(c[3] for c in clauses)
check("marker kinds en190/ja-only104/bilingual230",
      kinds == {0: 190, 1: 104, 2: 230}, str(dict(kinds)))
check("mention=5 historical=1",
      sum(c[4] for c in clauses) == 5
      and sum(c[5] for c in clauses) == 1)
# round8: 73 -> 72; the TH238 clause rewording (worst r_t
# re-measurement) dropped its explicit actor (clause 383).
# Snapshot follow-up only; candidate sets are unchanged.
check("explicit actor only 73/524 (implicit majority)",
      sum(1 for c in clauses if c[7]) == 73)
check("every excerpt verbatim substring of cited line",
      all(c[10] in spec_lines[c[1] - 1] for c in clauses))
check("no sorry/axiom/native_decide in semantic lean",
      not re.search(r"^\s*(sorry|axiom)\b|native_decide",
                    lean, re.M))

# --- candidate recomputation + adjudication coverage ----------
duty, prohib = set(), set()
for c in clauses:
    if c[4] or c[5]:
        continue
    if c[2] == "must":
        duty.update(c[8])
    elif c[2] == "mustNot":
        prohib.update(c[8])
cand = sorted(duty & prohib)
# Human adjudication (round 4, reports/round4-k08.md): every
# candidate is condition-disjoint / anti-substitution /
# action-scope false candidate; none confirmed contradiction.
ADJUDICATED = {
    # round 9 additions (lexicon promotion; reports/
    # round9-k08.md): each is same-segment / complementary /
    # scope-disjoint, none a confirmed contradiction.
    9: "complementary: val reassignment prohibited, emit "
       "TH009 on the same violation (3.7/3.8)",
    19: "same segment: recursion prohibited and TH019 emit "
        "duty share the segment (1.1, (MUST) parenthetical)",
    32: "complementary: composite-geometry TH032 emit duty "
        "vs top-level selector prohibition segment that also "
        "names the compose-internal TH032 case",
    41: "same segment: top-level selector prohibition "
        "segment carries both the prohibition row and the "
        "(MUST) row emitting TH041 for compose offsets",
    64: "complementary: circular interpolation emits TH064; "
        "degenerate/self-reference must be TH064/TH068, not "
        "substituted by TH055",
    104: "complementary: type-mismatch prohibitions "
         "(tape element type, bool arithmetic) vs metrics/"
         "point_index TH104 emit duties, same code by design",
    4: "scope: emit on undefined selector vs do-not-substitute "
       "for missing contour (1.1.2/5.7) / do-not-drop arm",
    25: "action-scope: TH025 duty shares segment with TH044 "
        "prohibition (dynamic index)",
    67: "priority/scope: emit only if ambiguity survives "
        "merging; do-not-emit for union candidate / missing "
        "contour / dropped arm",
    68: "action-scope: prohibition is overwriting, TH068 "
        "emission is the duty in the same segment",
    74: "scope: emit inside mandatory-analysis range, "
        "do-not-emit outside it (same line, disjoint)",
    111: "scope: emit on overflow vs do-not-emit when within "
         "canonical bound",
    112: "scope: emit on depth>32 vs do-not-emit within bound",
    113: "scope: emit on Modify offset overflow vs "
         "do-not-emit within bound",
    116: "anti-avoidance: emit for known-prohibited WS/RS vs "
         "do-not-avoid via guard",
    203: "scope: emit for order-determined warning cases vs "
         "do-not-use for order-dependent conflict",
}
check("candidate set == adjudicated set (new candidate fails)",
      cand == sorted(ADJUDICATED), f"candidates={cand}")
check("lean candidateThs theorem lists same set",
      all(str(x) in lean.split("candidateThs_eq")[1].split("]")[0]
          for x in cand))

# --- synthetic injection non-vacuity (python mirror) ----------
def conflict(a, b):
    return (not a[4] and not b[4] and not a[5] and not b[5]
            and {a[2], b[2]} == {"must", "mustNot"}
            and bool(set(a[8]) & set(b[8])))


synth_d = (None, 0, "must", 0, False, False, False, 0, [999],
           [], "")
synth_p = (None, 0, "mustNot", 0, False, False, False, 0, [999],
           [], "")
check("synthetic must/mustNot pair flagged; same-modality not",
      conflict(synth_d, synth_p) and not conflict(synth_d, synth_d))

# --- old rc63 table vacuity -----------------------------------
main = open(MAIN, encoding="utf-8").read()
old = re.findall(r"⟨(\d+), \.(\w+), (\d+), \.(\w+), \.(\w+), "
                 r"(\d+), \"((?:[^\"\\]|\\.)*)\"⟩", main)
keys = collections.Counter((r[4], r[5]) for r in old)
check("old table 204 rows, duplicate (subject,condKey) groups 0",
      len(old) == 204 and sum(1 for v in keys.values() if v > 1) == 0,
      f"rows={len(old)}")
check("old condKey == line in 177/204 (uniqueness by line no.)",
      sum(1 for r in old if r[5] == r[2]) == 177)
# Body = lines before the 7.4 changelog heading (same definition
# as the extractor; was hardcoded 2151 before round5 spec edits
# shifted the changelog line).
_changelog = next(i for i, l in enumerate(spec_lines)
                  if re.match(r"^#{2,5} 7\.4\.?\s", l))
body = "\n".join(spec_lines[:_changelog])
check("old quotes substring of current body 170/204",
      sum(1 for r in old if unesc(r[6]) in body) == 170)

# --- generator --check -----------------------------------------
o = subprocess.run([sys.executable,
                    os.path.join(os.path.dirname(__file__),
                                 "extract_semantic71.py"),
                    "--check"], capture_output=True, text=True)
check("generator --check PASS", o.returncode == 0,
      o.stdout.strip()[:160])

print(f"RESULT: {count - len(fails)}/{count} PASS, "
      f"{len(fails)} FAIL (FAIL = unadjudicated/stale, not "
      "absorbed; no GA/freeze declaration)")
sys.exit(1 if fails else 0)
