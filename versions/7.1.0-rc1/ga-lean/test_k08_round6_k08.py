#!/usr/bin/env python3
"""K08 round 6: subject/condition classification + code-less
obligation contradiction candidates.

Checks the round-6 extension of extract_semantic71.py:
surface-lexicon subjectMask/primarySubject, condition-span
condMask/condNums, and code-less must/mustNot candidate pairs
sharing a specific object token (df 2..5).  Every candidate
pair must be covered by the human adjudication table below
(keyed by the mustNot clause index); a new pair FAILS this
test until adjudicated, it is never silently absorbed.
Pairs sharing only a generic token (df > 5) were an
unadjudicated residual in round 6, counted and pinned as a
snapshot; round 7 enumerates and adjudicates them
(test_k08_round7_k08.py).
This is candidate generation + adjudication, NOT a proof of
absence of contradiction.  No GA/freeze/completion claim.
Spec is edited by another workstream in parallel: after any
spec edit, regenerate both tables, re-adjudicate new
candidates, sync into the main Lean file, and update the
snapshots below with the reason.
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import extract_semantic71 as ex  # noqa: E402

LEAN = os.path.join(HERE, "truesharp-7.1.0-rc1-semantic71-draft.lean")
MAIN = os.path.join(HERE, "truesharp-7.1.0-rc1-lean4-all-draft.lean")

fails, count = [], 0


def check(name, ok, detail=""):
    global count
    count += 1
    print(f"{'PASS' if ok else 'FAIL'} {name}"
          + (f" -- {detail}" if detail else ""))
    if not ok:
        fails.append(name)


spec_text = open(ex.SPEC, encoding="utf-8").read()
_ch, _secs, clauses = ex.extract(spec_text)
analysis = ex.codeless_analysis(clauses)
lean = open(LEAN, encoding="utf-8").read()
main = open(MAIN, encoding="utf-8").read()

# --- classification snapshots (current spec; see docstring) ---
# Round 6 first run on spec c3a2a486...; parallel spec edit
# (7d157fcd...) changed only the generic-only residual
# 231 -> 225, candidate pairs unchanged.  Round 9 lexicon
# promotion (general てはならない/てはならず + continuative
# 禁止され、) added 27 mustNot clauses (492 -> 519), shifting
# clause indices; EXPECTED_PAIRS/ADJUDICATED below were
# remapped by clause identity (pair set unchanged, verified)
# and snapshots follow the new counts (reports/round9-k08.md).
# Compiler round 7 (reports/compiler7-k08.md): two may
# clauses (519 -> 521) added after clause 450; candidate
# pairs (all <= 446) unchanged, classification snapshots
# follow (subject +1, condition facet +1).  A parallel
# compiler-7 edit added the auto-remove opt-in paragraph
# at 453 (521 -> 524); candidate pairs still unchanged,
# eligible must +1 (the reporting duty), snapshots follow.
# Compiler8: strict_types paragraph adds two must clauses
# at 463/464 (524 -> 526); candidate pairs unchanged by
# identity (verified vs compiler7 spec), snapshots follow.
# Round23 integration (compiler25 DSIG TH070 + K05 WS
# may-write): one coded mustNot clause inserted at 429
# (526 -> 527; old 429..525 shift +1), EXPECTED_PAIRS /
# ADJUDICATED remapped by clause identity; candidate pair
# set unchanged (verified pair-for-pair vs the pre-edit
# spec), subject snapshot follows (new clause is
# subject-classified, multi-hit).
n_subj = sum(1 for c in clauses if c["subject_mask"])
n_multi = sum(1 for c in clauses
              if bin(c["subject_mask"]).count("1") > 1)
n_cond_facet = sum(1 for c in clauses if c["cond_mask"])
n_cond_nums = sum(1 for c in clauses if c["cond_nums"])
check("subject classified 445/527 (multi-hit 320, unclassified 82)",
      (n_subj, n_multi) == (445, 320),
      f"classified={n_subj} multi={n_multi}")
check("condition-facet classified 91, cond-span numerals 83",
      (n_cond_facet, n_cond_nums) == (91, 83),
      f"facet={n_cond_facet} nums={n_cond_nums}")
check("conditional but facet-unknown 75/166 (lexicon limit)",
      sum(1 for c in clauses
          if c["has_cond"] and not c["cond_mask"]) == 75)
check("code-less eligible 362 (must 225 / mustNot 137)",
      len(analysis["eligible"]) == 362
      and analysis["n_must"] == 225
      and analysis["n_mustnot"] == 137)
check("specific tokens 112, generic-only pairs 241 "
      "(round 7: enumerated + adjudicated; round 9: +16 vs "
      "the promoted L1915 clause, adjudicated there)",
      len(analysis["specific"]) == 112
      and analysis["generic_only"] == 241,
      f"specific={len(analysis['specific'])} "
      f"generic={analysis['generic_only']}")

# --- Lean rows carry the new fields verbatim -------------------
STR = r'"((?:[^"\\]|\\.)*)"'
row_re = re.compile(
    r"⟨(\d+), (?:none|\(some \d+\)), \d+, \.\w+, \d+, "
    r"(?:true|false), (?:true|false), (?:true|false), \d+, "
    r"\[[0-9, ]*\], \[[0-9, ]*\], " + STR +
    r", (\d+), (\d+), (\d+), \[([0-9, ]*)\], \[([0-9, ]*)\], "
    r"\[[0-9, ]*\], \[[0-9, ]*\], \d+, \d+, \d+, \d+⟩")  # +compiler38 mask field


def nums(s):
    return [int(x) for x in s.split(",") if x.strip()]


lean_new = [(int(m.group(3)), int(m.group(4)), int(m.group(5)),
             nums(m.group(6)), nums(m.group(7)))
            for m in row_re.finditer(lean.split("\ndef clausesS :")[0])]
want_new = [(c["subject_mask"], c["primary_subject"],
             c["cond_mask"], c["cond_nums"],
             c["specific_obj_token_ids"]) for c in clauses]
check("lean rows == subject/cond/token fields (ordered)",
      lean_new == want_new,
      f"lean={len(lean_new)} clauses={len(want_new)}")
check("specificTokenNames dictionary in lean",
      all(f'"{t}"' in lean.split("def specificTokenNames")[1]
          .split("\n\n")[0] for t in analysis["specific"]))
check("subject/cond lexicon names in lean",
      "subjectNames" in lean and "condFacetNames" in lean
      and all(f'"{n}"' in lean for n, _p in ex.SUBJECTS)
      and all(f'"{n}"' in lean for n, _p in ex.COND_FACETS))
check("no sorry/axiom/native_decide in semantic lean",
      not re.search(r"^\s*(sorry|axiom)\b|native_decide",
                    lean, re.M))

# --- candidate pairs + adjudication coverage -------------------
pairs = [(a, b) for a, b, _t in analysis["pairs"]]
EXPECTED_PAIRS = [
    (6, 7), (9, 10), (35, 34), (35, 382), (35, 447), (36, 170),
    (36, 382), (38, 318), (45, 40), (58, 318), (100, 382), (122, 126),
    (122, 159), (122, 318), (160, 159), (160, 382), (162, 159), (162, 318),
    (164, 163), (165, 34), (165, 159), (165, 382), (176, 40), (179, 40),
    (183, 40), (195, 284), (201, 159), (207, 163), (209, 34), (209, 170),
    (209, 382), (209, 447), (215, 159), (259, 163), (274, 187), (274, 226),
    (280, 284), (282, 284), (287, 284), (289, 284), (292, 284), (293, 187),
    (309, 163), (310, 163), (315, 163), (317, 126), (317, 159), (317, 318),
    (319, 318), (331, 330), (341, 318), (369, 163), (369, 318), (377, 187),
    (377, 382), (399, 417), (418, 220), (418, 444), (418, 445), (436, 187),
    (436, 226), (436, 284), (436, 382), (437, 444), (437, 445),
]
# Human adjudication (round 6, reports/round6-k08.md), keyed
# by mustNot clause: every candidate is same-segment
# complementary, condition/profile-scope disjoint, or a
# different action sharing only an object token.  None is a
# confirmed contradiction; absence is not proven.
ADJUDICATED = {
    7: 'same segment: UPEM=2048 duty vs no silent conversion',
    10: 'same segment: onCurve required vs omission is not true',
    34: 'intermediate selector structure is not a standalone value; duties are index form / parse uniqueness / axis inference, different action',
    40: 'tape is not a first-class value; duties are arr index type and return termination (return arr is the prohibited case, complementary)',
    126: 'alias declaration alone is not pair-wide tie judgement; duties are use-part judgement and PreserveNativeOutlines flag bits, complementary',
    159: 'do not omit .Outer.AlignToGrid integration because of another pair; duties are definitions, use-part judgement, placement and flag bits, different action',
    163: 'b=0: do not emit SLOOP/SHP; same-segment duty is b>=1 batch splitting (condition-disjoint), other duties are PUSHB encoding / asm accounting / Shift batching / prep INSTCTRL, different action',
    170: 'do not rescue out-of-range raw_pt by constraint predicate; duties are constant-int argument and parse uniqueness, complementary',
    187: 'do not omit name resolution in non-body positions; duties are kerning/metrics/compose handling and Modify name resolution, complementary',
    220: 'Standalone fixed values must not auto-apply to Modify; duty maintains section 5.2 as Standalone only, profile-scope complementary',
    226: 'preserved Modify GPOS/GSUB must not change except explicit kerning insertion; duties are Standalone kerning generation and Modify name resolution',
    284: 'do not store U+FFFF -> GID>=1 in cmap; duties are prep skipping, .notdef synthesis, GlyphID order, sentinel segment (GID 0, complementary), cmap fixed values, post format, Modify name resolution',
    318: 'minimum_distance bit must not remain (stem expansion); same-segment duty sets flag bits to zero, other duties mention MDAP/StemPair/Width/RestoreDefaultGS for different actions',
    330: 'do not inline-push displacement in promoted SHPIX batches; same-segment duty pre-stores it and batch-splits, complementary',
    382: 'direct geometry/when/stab prohibited inside composite glyphs; duties are simple-glyph selector definitions, parse, compose compilation and name resolution, scope-disjoint',
    417: 'stab allocation must not overlap locals/tape; duty is inject_bytecode_glitch constant-bool validation, different action',
    444: 'do not overwrite head.unitsPerEm/metadata with Standalone fixed values; duties maintain Standalone section 5.2 and preserve Modify UPEM, complementary',
    445: 'duplicate marker row of 444 (fullwidth-parenthesis bilingual merge limit); same adjudication as 444',
    447: 'Phantom Points excluded from Modify Contour/selector extraction; duties are Contour index form and parse uniqueness, scope-disjoint',
}
check("candidate pairs == adjudicated pair snapshot (65)",
      pairs == EXPECTED_PAIRS, f"pairs={len(pairs)}")
check("every candidate mustNot adjudicated, no extras",
      sorted({b for _a, b in pairs}) == sorted(ADJUDICATED),
      f"mustNots={sorted({b for _a, b in pairs})}")
lean_pairs = [(int(a), int(b)) for a, b in re.findall(
    r"\((\d+), (\d+)\)",
    lean.split("codelessCandidatePairs_eq")[1].split("]")[0])]
check("lean codelessCandidatePairs theorem lists same pairs",
      lean_pairs == pairs, f"lean={len(lean_pairs)}")
classes = [0, 0, 0, 0]
for a, b in pairs:
    classes[ex.cond_overlap_class(clauses[a], clauses[b])] += 1
check("condition-overlap classes [35, 21, 8, 1]",
      classes == [35, 21, 8, 1], str(classes))
check("subject-mask overlap 49/65, same-line 6/65",
      sum(1 for a, b in pairs
          if clauses[a]["subject_mask"]
          & clauses[b]["subject_mask"]) == 49
      and sum(1 for a, b in pairs
              if clauses[a]["line"] == clauses[b]["line"]) == 6)

# --- synthetic injection non-vacuity (python mirror) -----------
base = dict(modality="must", mention=False, historical=False,
            th_emit=[], th_mention=[], has_cond=False,
            cond_mask=0, obj_tokens={"Widget"})
prohib = dict(base, modality="mustNot", has_cond=True,
              cond_mask=1)
check("synthetic code-less pair eligible + class 1; "
      "coded clause ineligible",
      ex.codeless_eligible(base) and ex.codeless_eligible(prohib)
      and ex.cond_overlap_class(base, prohib) == 1
      and not ex.codeless_eligible(dict(base, th_mention=[1])))

# --- main header disclosure + generator/sync checks ------------
# Header window widened in round 7: the round-7 disclosure
# paragraph pushed the not-a-proof sentence past 6000 chars.
head = main[:56000]  # widened compiler57, compiler80 (header grew; widened compiler84, not-a-proof phrase at 46064; widened compiler86; widened compiler89, not-a-proof phrase at 48879); widened compiler93, not-a-proof phrase at 52761
check("main header: round6 code-less candidates + residual + "
      "not a proof",
      "code-less" in head and "UNADJUDICATED" in head
      and "NOT a proof of absence of contradiction" in head)
for script in ("extract_semantic71.py",
               "sync_generated_into_main.py"):
    o = subprocess.run([sys.executable, os.path.join(HERE, script),
                        "--check"], capture_output=True, text=True)
    check(f"{script} --check PASS", o.returncode == 0,
          (o.stdout.strip().splitlines() or [""])[-1][:160])

print(f"RESULT: {count - len(fails)}/{count} PASS, "
      f"{len(fails)} FAIL (FAIL = unadjudicated/stale, not "
      "absorbed; generic-only residual unadjudicated; no "
      "GA/freeze declaration)")
sys.exit(1 if fails else 0)
