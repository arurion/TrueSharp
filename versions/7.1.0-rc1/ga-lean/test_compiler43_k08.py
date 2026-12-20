#!/usr/bin/env python3
"""K08 compiler43: share-nothing same-section pairs at
line distance 21..34 (main 320 / ambiguous 86), the next
proximity tier after the compiler42 distance 7..20 tier.

Slice selection (measured): the remaining share-nothing
same-section distance >= 21 remainder after compiler42
is main 907 / ambiguous 172.  Splitting it by line
distance gives distance 21..25: main 87 / ambiguous 29
(116 pairs), distance 21..30: main 220 / ambiguous 67
(287 pairs), distance 21..32: main 266 / ambiguous 78
(344 pairs), distance 21..34: main 320 / ambiguous 86
(406 pairs, the slice taken here), distance 21..40:
main 467 / ambiguous 114 (581 pairs).  Distance 21..34
is the same scale as the compiler42 distance 7..20
slice (397 pairs), so it takes the widest band that one
round at the established scale can adjudicate in full
for the same fixed generator/test/report overhead; the
distance >= 35 remainder is main 587 / ambiguous 86.
Membership (share no surface token, backtick token or
thEmit code; same section; line distance 21..34) uses
no df threshold, so the slice is df-independent given
clause extraction.  The Lean share-nothing predicate
expressibility established at compiler40
(specific/generic/rare partition backtick tokens;
surface/overflow/gatedLow masks jointly detect every
shared surface token of an opposite-modality pair) is
re-verified here over both whole pair universes (0
mismatches).  Enumerated as
shareNothingDist2134CandidatePairs /
ambShareNothingDist2134CandidatePairs (chunk target
25, as in compiler40/41/42).

Baseline: spec SHA-256
f2d9820531b6350e9b224ebbcc4991f46785321465e724a18ba0ad34bfea74a1
(the compiler42 integration end state), clauses 527,
ambiguous segments 70.  The spec text was not edited in
this track.  If a parallel spec edit lands, the
integrator must re-check pair-set movement mechanically
before merging (this test pins the pair sets; a
spec-hash-only generated-table diff is regenerated on
the integration side).

Adjudication (every distance 21..34 pair read; main
pairs grouped by mustNot clause, ambiguous pairs by
segment, members split into thematic-bucket
subclusters, every rationale naming all its members,
mechanically checked with zero omissions; C =
complementary/coordinated sides of one mechanism, D =
different action/object, following the
compiler22/40/41/42 calibration -- pair formation
against its exclusion criteria and diagnostic-boundary
pairs are C, threshold-freeze bans against pair
formation, candidate-edge definitions against
exactness/material bans, and the general invariance
duties (optimization equivalence, float pre-judgment
fallback, same extraction rule) against specific pair
exclusions are D; confirmed contradictions 0 in this
slice): main C 9 / D 311, ambiguous C 1 / D 85.  The
main C pairs are the bool-arithmetic ban against the
unit-operation table (61x57), exact comparisons
against the exact-judgment duty (145x112), the
undetermined-by-estimate ban against the same duty
(147x112), shadowing-permissibility invariance
against the scope-limit definition (182x172), the
must_clear loop rule against the asm exit-depth
definition (258x261) and the canonical GS
initialization bytes against the duty to emit the
initialization sequence (472/473x470/471).  The
ambiguous C pair is the critical-interval exact
midpoint representation against the float
pre-judgment fallback ban (19x134); the
direction-judgment definitions (amb 14/15), the
pair-formation definition (amb 16) and the
HorizontalBar.Middle definition (amb 17) against the
neighbouring exactness / freeze / undetermined bans
are D, as in compiler40/41/42.  No distance 21..34
duty requires the action its mustNot partner forbids,
and no ambiguous reading waives its partner clause.

Scope limits, stated plainly: this does NOT prove
absence of obligation contradiction.  Share-nothing
same-section pairs at line distance >= 35 (main 587 /
ambiguous 86), share-nothing different-section pairs
(main 46086 / ambiguous 12741), bare marker-less
duties, the marked ambiguous form as an independent
obligation against opposite clauses elsewhere, and
may/should pairings remain UNADJUDICATED.  No
GA/freeze/completion declaration.  rc64 frozen version
untouched.
"""
import collections
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import extract_semantic71 as ex  # noqa: E402

LEAN = os.path.join(
    HERE, "truesharp-7.1.0-rc1-semantic71-draft.lean")

fails, count = [], 0


def check(name, ok, detail=""):
    global count
    count += 1
    print(f"{'PASS' if ok else 'FAIL'} {name}"
          + (f" -- {detail}" if detail else ""))
    if not ok:
        fails.append(name)


spec_text = open(ex.SPEC, encoding="utf-8").read()
_ch, secs, clauses = ex.extract(spec_text)
analysis = ex.codeless_analysis(clauses)
amb, amb_marked, _amb_mention = ex.extract_ambiguous(
    spec_text)
amb_an = ex.ambiguous_analysis(clauses, amb, analysis)
# Annotates gated_low_surface_token_mask on every row,
# as in generate(); needed for the mask-equivalence
# check below.
gated_low = ex.gated_low_surface_analysis(
    clauses, amb, analysis)
outside = ex.outside_same_line_analysis(
    clauses, amb, analysis, amb_an)
near = ex.share_nothing_near_analysis(clauses, amb)
lean = open(LEAN, encoding="utf-8").read()
lean_head = lean[:30000]  # widened compiler50 (header grew)  # widened compiler47 (header grew)
mpairs = near["main_far2134"]
apairs = near["amb_far2134"]


def live(c):
    return not c["mention"] and not c["historical"]


# --- slice definition ------------------------------------------
main_channel = {(a, b) for rows in (
    analysis["pairs"], analysis["generic_pairs"],
    analysis["surface_pairs"], analysis["overflow_pairs"])
    for a, b, _t in rows}
amb_channel = {(a, b) for rows in (
    amb_an["strong"], amb_an["weak_generic_pairs"],
    amb_an["rare_pairs"], amb_an["weak_surface_pairs"],
    amb_an["overflow_pairs"]) for a, b, *_t in rows}
check("dist2134 slice main 320 / ambiguous 86: live "
      "opposite-modality pairs sharing no surface/"
      "backtick token or thEmit code, same section, "
      "line distance 21..34, disjoint from every "
      "channel and from the same-line/near/dist36/"
      "dist720 tiers; clauses 527 / amb 70 unchanged",
      len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and len(mpairs) == 320 and len(apairs) == 86
      and len(near["main_far720"]) == 318
      and len(near["amb_far720"]) == 79
      and len(near["main_mid"]) == 307
      and len(near["amb_mid"]) == 87
      and len(near["main_near"]) == 194
      and len(near["amb_near"]) == 53
      and len(near["main_same_line"]) == 87
      and len(near["amb_same_line"]) == 23
      and all(live(clauses[a]) and live(clauses[b])
              and clauses[a]["modality"] == "must"
              and clauses[b]["modality"] == "mustNot"
              and ex.shares_no_token(clauses[a],
                                     clauses[b])
              and clauses[a]["sec_idx"] is not None
              and clauses[a]["sec_idx"]
              == clauses[b]["sec_idx"]
              and 21 <= abs(clauses[a]["line"]
                            - clauses[b]["line"]) <= 34
              for a, b in mpairs)
      and all(not amb[a]["historical"]
              and clauses[b]["modality"]
              == ex.AMB_OPPOSITE[amb[a]["amb_name"]]
              and live(clauses[b])
              and ex.shares_no_token(amb[a], clauses[b])
              and amb[a]["sec_idx"] is not None
              and amb[a]["sec_idx"]
              == clauses[b]["sec_idx"]
              and 21 <= abs(amb[a]["line"]
                            - clauses[b]["line"]) <= 34
              for a, b in apairs)
      and not (set(mpairs) & main_channel)
      and not (set(apairs) & amb_channel)
      and not (set(mpairs) & set(near["main_mid"]))
      and not (set(apairs) & set(near["amb_mid"]))
      and not (set(mpairs) & set(near["main_near"]))
      and not (set(apairs) & set(near["amb_near"]))
      and not (set(mpairs) & set(near["main_far720"]))
      and not (set(apairs) & set(near["amb_far720"])))
check("partition arithmetic: main universe 58500 = "
      "channel 2899 + thEmit 28 + gated-obj 841 + "
      "gated-surface 6833 + same-line 87 + near 194 + "
      "dist36 307 + dist720 318 + dist2134 320 + "
      "beyond34 587 + different-section 46086; "
      "ambiguous universe 16080 = channel 1825 + "
      "gated-surface 1100 + same-line 23 + near 53 + "
      "dist36 87 + dist720 79 + dist2134 86 + "
      "beyond34 86 + different-section 12741; "
      "dist2134 + beyond34 = compiler42 distance >= 21 "
      "remainder 907/172; near + dist36 + dist720 + "
      "dist2134 + beyond34 = compiler22 same-section "
      "1726/391",
      outside["main_partition"] == {
          "th_emit": 28, "nothing_same_line": 87,
          "nothing_diff_section": 46086,
          "gated_shared_surface": 6833,
          "nothing_same_section": 1726,
          "channel": 2899, "gated_shared_obj": 841}
      and outside["amb_partition"] == {
          "nothing_diff_section": 12741, "channel": 1825,
          "gated_shared_surface": 1100,
          "nothing_same_section": 391,
          "nothing_same_line": 23}
      and near["main_same_section_far"] == 1532
      and near["amb_same_section_far"] == 338
      and near["main_same_section_farther"] == 1225
      and near["amb_same_section_farther"] == 251
      and near["main_same_section_beyond20"] == 907
      and near["amb_same_section_beyond20"] == 172
      and near["main_same_section_beyond34"] == 587
      and near["amb_same_section_beyond34"] == 86
      and near["main_diff_section"] == 46086
      and near["amb_diff_section"] == 12741
      and 320 + 587 == 907 and 86 + 86 == 172
      and 318 + 320 + 587 == 1225
      and 79 + 86 + 86 == 251
      and 194 + 307 + 318 + 320 + 587 == 1726
      and 53 + 87 + 79 + 86 + 86 == 391
      and outside["main_universe"] == 58500
      and outside["amb_universe"] == 16080)


# The slice is exactly the distance-7..20 part of the
# compiler22 nothing_same_section category, and the
# near/mid/same-line lists are exactly its
# distance-1..2 / 3..6 parts / nothing_same_line
# category, recomputed from the partition definition.
def partition_category(x, y, in_channel):
    if in_channel:
        return "channel"
    if set(x["th_emit"]) & set(y["th_emit"]):
        return "th_emit"
    if x["obj_tokens"] & y["obj_tokens"]:
        return "gated_shared_obj"
    if x["surface_tokens"] & y["surface_tokens"]:
        return "gated_shared_surface"
    if x["line"] == y["line"]:
        return "nothing_same_line"
    if x["sec_idx"] is not None \
            and x["sec_idx"] == y["sec_idx"]:
        return "nothing_same_section"
    return "nothing_diff_section"


part_far, part_amb_far = [], []
part_far720, part_amb_far720 = [], []
part_mid, part_amb_mid = [], []
part_near, part_amb_near = [], []
part_line, part_amb_line = [], []
for a, x in enumerate(clauses):
    if not live(x) or x["modality"] != "must":
        continue
    for b, y in enumerate(clauses):
        if not live(y) or y["modality"] != "mustNot":
            continue
        cat = partition_category(x, y,
                                 (a, b) in main_channel)
        d = abs(x["line"] - y["line"])
        if cat == "nothing_same_line":
            part_line.append((a, b))
        elif cat == "nothing_same_section" and d <= 2:
            part_near.append((a, b))
        elif cat == "nothing_same_section" and d <= 6:
            part_mid.append((a, b))
        elif cat == "nothing_same_section" and d <= 20:
            part_far720.append((a, b))
        elif cat == "nothing_same_section" and d <= 34:
            part_far.append((a, b))
for ai, x in enumerate(amb):
    if x["historical"]:
        continue
    opp = ex.AMB_OPPOSITE[x["amb_name"]]
    for ci, y in enumerate(clauses):
        if y["modality"] != opp or not live(y):
            continue
        cat = partition_category(x, y,
                                 (ai, ci) in amb_channel)
        d = abs(x["line"] - y["line"])
        if cat == "nothing_same_line":
            part_amb_line.append((ai, ci))
        elif cat == "nothing_same_section" and d <= 2:
            part_amb_near.append((ai, ci))
        elif cat == "nothing_same_section" and d <= 6:
            part_amb_mid.append((ai, ci))
        elif cat == "nothing_same_section" and d <= 20:
            part_amb_far720.append((ai, ci))
        elif cat == "nothing_same_section" and d <= 34:
            part_amb_far.append((ai, ci))
check("slice = distance-21..34 part of the compiler22 "
      "nothing_same_section category (320/86), far720 "
      "lists = its distance-7..20 part (318/79), mid "
      "lists = its distance-3..6 part (307/87), near "
      "lists = its distance-1..2 part (194/53) and "
      "same-line lists = nothing_same_line category "
      "(87/23), pair-for-pair in order",
      part_far == mpairs and part_amb_far == apairs
      and part_far720 == near["main_far720"]
      and part_amb_far720 == near["amb_far720"]
      and part_mid == near["main_mid"]
      and part_amb_mid == near["amb_mid"]
      and part_near == near["main_near"]
      and part_amb_near == near["amb_near"]
      and part_line == near["main_same_line"]
      and part_amb_line == near["amb_same_line"]
      and part_line == outside["main_pairs"]
      and part_amb_line == outside["amb_pairs"])
check("dist2134 slice shape: main 70 must / 73 "
      "mustNot, distance 21:22 / 22:10 / 23:18 / "
      "24:12 / 25:25 / 26:20 / 27:31 / 28:19 / "
      "29:53 / 30:10 / 31:32 / 32:14 / 33:39 / "
      "34:15, cond classes [124,194,2,0], sections "
      "3.6.1:242, 5.5.1:22, 3.7:20, 5.3:13, rest 23; "
      "ambiguous 15 segments / 59 clauses, distance "
      "21:10 / 22:6 / 23:6 / 24:3 / 25:4 / 26:7 / "
      "27:15 / 28:4 / 29:5 / 30:7 / 31:3 / 32:8 / "
      "33:3 / 34:5, cond classes [58,27,1,0], kinds "
      "ambPermit 43 / ambDuty 22 / ambProhib 17 / "
      "ambShould 4, section 3.6.1:71",
      len({a for a, _b in mpairs}) == 70
      and len({b for _a, b in mpairs}) == 73
      and collections.Counter(
          abs(clauses[a]["line"] - clauses[b]["line"])
          for a, b in mpairs)
      == {21: 22, 22: 10, 23: 18, 24: 12, 25: 25,
          26: 20, 27: 31, 28: 19, 29: 53, 30: 10,
          31: 32, 32: 14, 33: 39, 34: 15}
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [124, 194, 2, 0]
      and collections.Counter(
          secs[clauses[a]["sec_idx"]]
          for a, b in mpairs).most_common(4)
      == [("3.6.1", 242), ("5.5.1", 22), ("3.7", 20),
          ("5.3", 13)]
      and len({a for a, _b in apairs}) == 15
      and len({b for _a, b in apairs}) == 59
      and collections.Counter(
          abs(amb[a]["line"] - clauses[b]["line"])
          for a, b in apairs)
      == {21: 10, 22: 6, 23: 6, 24: 3, 25: 4, 26: 7,
          27: 15, 28: 4, 29: 5, 30: 7, 31: 3, 32: 8,
          33: 3, 34: 5}
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [58, 27, 1, 0]
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {"ambPermit": 43, "ambDuty": 22,
          "ambProhib": 17, "ambShould": 4}
      and sum(1 for a, _b in apairs
              if secs[amb[a]["sec_idx"]] == "3.6.1")
      == 71)

# --- Lean mask predicate = shares_no_token ---------------------
def lean_share_nothing(x, y):
    """Simulate the Lean row fields: specific/generic/
    rare obj-token ids, surface/overflow/gatedLow
    masks, thEmit lists."""
    obj = bool(
        set(x["specific_obj_token_ids"])
        & set(y["specific_obj_token_ids"])
        or set(x["generic_obj_token_ids"])
        & set(y["generic_obj_token_ids"])
        or set(x["rare_obj_token_ids"])
        & set(y["rare_obj_token_ids"]))
    surf = bool(
        (x["surface_token_mask"] & y["surface_token_mask"])
        or (x["surface_overflow_token_mask"]
            & y["surface_overflow_token_mask"])
        or (x["gated_low_surface_token_mask"]
            & y["gated_low_surface_token_mask"]))
    th = bool(set(x["th_emit"]) & set(y["th_emit"]))
    return not obj and not surf and not th


mismatch_main = [
    (a, b)
    for a, x in enumerate(clauses)
    if live(x) and x["modality"] == "must"
    for b, y in enumerate(clauses)
    if live(y) and y["modality"] == "mustNot"
    and lean_share_nothing(x, y)
    != ex.shares_no_token(x, y)]
mismatch_amb = [
    (ai, ci)
    for ai, x in enumerate(amb) if not x["historical"]
    for ci, y in enumerate(clauses)
    if y["modality"] == ex.AMB_OPPOSITE[x["amb_name"]]
    and live(y)
    and lean_share_nothing(x, y)
    != ex.shares_no_token(x, y)]
check("Lean mask predicate equals shares_no_token "
      "over both whole opposite-modality universes "
      "(main 58500 / ambiguous 16080 pairs, 0 "
      "mismatches)",
      mismatch_main == [] and mismatch_amb == [])


# --- Lean enumeration matches Python ---------------------------
def lean_pairs(name):
    m = re.search(name + r"_eq :\s*" + name + r" =\s*"
                  r"(.*?)\s*:=\s*by", lean, re.S)
    return [(int(a), int(b)) for a, b in
            re.findall(r"\((\d+), (\d+)\)", m.group(1))]


check("Lean pair lists (chunked proofs, target 25) "
      "equal the Python tiers pair-for-pair in order: "
      "shareNothingDist2134 320, "
      "ambShareNothingDist2134 86; predicates and "
      "non-vacuity theorems present",
      lean_pairs("shareNothingDist2134CandidatePairs")
      == mpairs
      and lean_pairs(
          "ambShareNothingDist2134CandidatePairs")
      == apairs
      and "def shareNothingDist2134ConflictPair" in lean
      and "def ambShareNothingDist2134ConflictPair"
      in lean
      and "theorem share_nothing_dist2134_nonvacuous"
      in lean
      and "theorem amb_share_nothing_dist2134_nonvacuous"
      in lean)

# --- adjudication ----------------------------------------------

BUCKETS = {
    'unit': [57],
    'selector_def': [88, 89, 90, 91, 93, 98, 100, 107,
                     110, 112, 117, 118, 120, 122, 125],
    'invariance': [132, 133, 137],
    'refinement': [144, 146, 148, 151],
    'constraint_edge': [157, 160, 161, 162, 164, 167],
    'scope_decl': [172, 174, 176, 177, 183],
    'resource': [239, 249, 260, 261, 262, 263, 264,
                 265],
    'phase_shift': [308, 309, 310, 311, 312, 313],
    'stack_storage': [335, 338, 340, 341, 342, 345,
                      346, 347, 348, 349, 351, 352],
    'call_obs': [366, 367],
    'stab': [400, 401, 402, 403, 404],
    'modify_gs': [470, 471],
    'diag_registry': [504],
}
AMB_BUCKETS = {
    'lex_numeric': [30],
    'selector_def': [90, 91, 94, 96, 97, 98, 99, 100,
                     101, 102, 103, 104, 105, 106, 108,
                     109, 111, 112, 114, 115, 116, 119,
                     120, 121, 123, 124, 126, 127, 128,
                     129, 130],
    'invariance_exact': [134, 135, 137, 138, 142, 143,
                         145, 147, 149, 150, 152, 153,
                         155, 156],
    'edge_shift': [165, 168],
    'scope_decl': [171, 175],
    'phase': [313],
    'stack': [333, 337, 339, 344],
    'call_accept': [368],
    'stab': [396, 397, 398],
}
ADJ = {
61: ('bool arithmetic and binary bit operations are banned TH104; 57 the unit-operation table whose boundary the ban delimits is the coordinated side', {'C': [57]}),
92: ('exact rational mean/projection/overlap, no float rounding changing order, tie or overlap; 146 certified-interval decision, 148 undetermined TH067 and 151 finite refinement floor are later undetermined-handling stages', {}),
94: ('duplicate-vertex group closure, no tearing same-coordinate vertices; 144 refinement to exact switching, 146 certified decision, 148 TH067 and 151 refinement floor are different stages', {}),
95: ('non-consecutive same-coordinate vertices must not merge by coordinate alone; 144/146/148/151 refinement and undetermined duties are different stages', {}),
96: ('no material judgment by control-point chord polygon; 144/146/148/151 refinement and undetermined duties are different actions', {}),
99: ('slanted-edge constituent set must not change for axial mismatch; 144 refinement, 146 certified decision and 151 refinement floor are different stages', {}),
101: ('overlap below 1/2 or non-positive opposing distance is not a candidate; 144/146/151 refinement and undetermined duties are different stages from the pair-formation threshold', {}),
102: ('same-segment candidate edges must not form a pair; 146 certified decision and 151 refinement floor are different stages', {}),
103: ('intersecting segment sets must not form a pair; 144/146/148/151 refinement and undetermined duties are different stages', {}),
104: ('intersecting constituent-vertex sets must not form a pair; 144/146/151 refinement and undetermined duties are different stages', {}),
105: ('an excluded pair must not block a farther opposing candidate; 144/146/148/151 refinement and undetermined duties are different stages', {}),
106: ('only sharing between the two boundaries of a pair is banned, corner sharing is normal; 144/146/148/151 refinement and undetermined duties are different stages', {}),
108: ('a non-minimal-mean high edge is not a candidate even with material identity; 144/146/151 refinement and undetermined duties are different stages', {}),
109: ('tied minimal-mean high edges must not be narrowed by scan order; 144 refinement and 146 certified decision are different stages from the tie rule', {}),
111: ('coverage judgment by the mathematical definition, no chord-polygon approximation changing the conclusion; 144/146/148/151 refinement and undetermined duties are different stages', {}),
113: ('all scanline-classification change positions must be considered, no numeric approximation changing the threshold conclusion; 146 certified decision, 148 TH067 and 151 refinement floor are later undetermined-handling stages', {}),
114: ('gap, counter-hole and fill/hole-crossing pairs are not candidates; 144/146/151 refinement and undetermined duties are different stages', {}),
115: ('the 0.25 direction threshold and companion values are frozen rc64 values; 144/146/148 refinement and undetermined duties are different actions from the threshold freeze', {}),
116: ('the 0.25 direction threshold and companion values are frozen rc64 values; 144/146/148 refinement and undetermined duties are different actions from the threshold freeze', {}),
119: ('ov must not be inflated by a simple sum of segment overlaps; 144/146/148/151 refinement and undetermined duties are different stages', {}),
126: ('a memberless pair-selector alias binding is not itself a whole-pair use for tie judgment; 144/146/148/151 refinement and undetermined duties are different stages', {}),
127: ('Outer must not always be the left boundary; 144/146/148/151 refinement and undetermined duties and 157 constraint-conflict TH068 are different actions', {}),
128: ('partial selection by material side, contour or exact band Y is banned; 144/146/148/151 refinement and undetermined duties and 157 TH068 are different actions', {}),
129: ('Baseline/CapHeight union is no tie, no TH067 for multiple edges; 144/146/151 refinement and undetermined duties are different stages', {}),
130: ('batch splitting must not change semantics; 144/146/148/151 refinement and undetermined duties and 157 TH068 are different actions', {}),
134: ('float pre-judgment must fall back to exact judgment near boundaries; 160 edge constituent-vertex definition is a different stage', {}),
135: ('runtime/work limits must not change acceptance or diagnostics; 144/146/148/151 refinement and undetermined duties, 157 TH068, 160 edge definition and 161 slanted-edge rule are different actions', {}),
138: ('verify/generate must use the same extraction rule, no re-extraction changing results; 144/146/148/151 refinement and undetermined duties and 157 TH068 are different stages', {}),
139: ('curve_extreme is part of the single extraction API, no per-path semantics; 157 TH068 and 164 SHP batching are different actions', {}),
140: ('flat segment is one candidate over all its vertices, no self tie competition; 157 TH068, 162 main/sub assignment and 164 SHP batching are different stages', {}),
141: ('winner components must not depend on candidate scan order, TH067 only if several remain; 160 edge definition and 162 assignment are different stages', {}),
142: ('material coverage by the finite exact procedure, no float error changing the conclusion; 88/89/90/91/93/98/100 candidate-edge definitions and representative, 107 pair formation, 117/118 merge, 120 tie, 125 extraction API, 132 optimization equivalence and 167 cycle TH064 are different stages', {}),
143: ('the 10^-9 threshold term is definitional, no added tolerance; 88/89/90/91/93/98/100 definitions and representative, 107 formation, 112 exact judgment, 117/118 merge, 120 tie, 122 used-part judgment, 125 API, 133 float fallback, 137 same extraction rule and 167 cycle TH064 are different stages', {}),
145: ('direction 0.25, overlap 1/2 and tie judgments are exact comparisons, no tolerance changing boundaries; 112 the exact-judgment duty considering all classification-change positions is the coordinated exactness side, 93/98/100 definitions and representative, 110 material identity, 120 tie, 125 API, 132 optimization equivalence, 137 same extraction rule and 167 cycle TH064 are different stages', {'C': [112]}),
147: ('float estimate closeness alone must not make a pair undetermined; 112 the exact-judgment duty is the coordinated exactness side, 89/90/91/98 definitions, 100 representative, 107 formation, 110 material identity, 117/118 merge, 120 tie, 125 API and 137 same extraction rule are different stages', {'C': [112]}),
149: ('undetermined pairs not affecting selection must not be a diagnostic reason; 88/89/91/93/98 definitions, 100 representative, 107 formation, 110 material identity, 112 exactness, 120 tie, 125 API and 133 float fallback are different stages', {}),
150: ('undetermined band width 10^-10 is normative and must not be changed; 88/89/90/91/93/98/100 definitions and representative, 107 formation, 112 exactness, 117/118 merge, 120 tie, 122 used-part judgment, 125 API, 133 float fallback and 137 same extraction rule are different stages', {}),
152: ('representation normalization must not be done silently; 107 formation, 110 material identity, 112 exactness, 120 tie, 122 used-part judgment, 125 API, 132 optimization equivalence, 133 float fallback and 137 same extraction rule are different actions', {}),
153: ('TH004 no-candidate and TH067 ambiguous must not be confused; 100 representative, 107 formation, 110 material identity, 112 exactness, 117/118 merge, 120 tie, 122 used-part judgment, 125 API, 132/133/137 invariance duties are different stages', {}),
155: ('selector metadata must not be lost through alias/annotation/upcast; 117/118 merge, 120 tie, 122 used-part judgment, 125 API and 132/133/137 invariance duties are different actions', {}),
156: ('axis inference, phase assignment and diagnostic priority must not change via alias; 117/118 merge, 120 tie, 122 used-part judgment, 125 API and 132/133/137 invariance duties are different actions', {}),
158: ('order-dependent static constraint conflict must not use TH203; 132 optimization equivalence, 133 float fallback and 137 same extraction rule are general invariance duties', {}),
159: ('Outer.AlignToGrid merge only within the same pair, no omission for another pair; 132 optimization equivalence and 133 float fallback are general invariance duties', {}),
168: ('other-axis InterpolateBetween target is not a constraint on this axis, no TH064 cycle across axes; 144 refinement/exact switching is a different stage', {}),
169: ('degenerate constraint and self-reference are TH068/TH064 even if unconstrained, not TH055; 146 certified decision, 148 TH067, 151 refinement floor, 161 slanted-edge rule, 162 assignment and 164 SHP batching are different actions', {}),
170: ('out-of-range raw_pt keeps existing authority/range diagnostics, no rescue by the constraint predicate; 146/148/151 undetermined duties, 157 TH068, 160/161 edge definitions, 162 assignment and 164 batching are different diagnostics', {}),
171: ('val reassignment ban TH009; 183 definite-return duty is a different rule', {}),
175: ('implicit truthiness of int/void is banned TH107; 183 definite-return duty is a different rule', {}),
182: ('shadowing permissibility follows TH011 and must not vary by context; 172 the block-scope limit definition inside the strict scope rules is the coordinated definition side, 174 condition bool type and 176 definite return are different rules', {'C': [172]}),
184: ('unsafe flag must not auto-inherit across function and glyph boundaries; 172 scope limit, 174 condition type and 176/177 return duties are different rules', {}),
185: ('identifier case must not be a name-resolution classification basis; 172 scope limit, 174 condition type and 176/177 return duties are different rules', {}),
186: ('zero-contour glyph must not pass through by extraction omission; 172 scope limit, 174 condition type and 176/177 return duties are different rules', {}),
187: ('name resolution must not be omitted in grammar positions outside the body scan; 174 condition type and 176/177 return duties are different rules', {}),
229: ('optimization/helper/spill/anchor choices must not change acceptance or resource judgments; 239 Dead-function exclusion and maxFunctionDefs accounting is a different resource count', {}),
231: ('smaller actual generation must not accept a program over the canonical cap; 239 Dead-function exclusion accounting is a different action', {}),
232: ('canonical-under program must not be diagnosed for actual generation over the canonical value; 239 Dead-function exclusion accounting is a different stage', {}),
258: ('must_clear must not be promoted by a loop body; 261 the asm exit-depth definition carrying must_clear propagation is the coordinated stack-analysis side, 249 deterministic body scan, 260 P_asm definition, 262 call-depth TH112, 263 bytecode TH111, 264 maxp TH063 and 265 maxZones are different counts', {'C': [261]}),
295: ('alternative StemPair instruction sequence must not be chosen as an implementation option; 308/309/310 Shift generation, 311/312 Graphics State guarantees and 313 interpolation-conflict TH062 are different actions', {}),
298: ('blank-glyph Payload side effect is TH069 and must not be collapsed into TH073; 308/309/310 Shift generation, 311/312 Graphics State guarantees and 313 TH062 are different actions', {}),
300: ('TH068 takes priority over TH002 and TH002 must not be reported for that glyph; 313 interpolation-conflict TH062 is a different diagnostic', {}),
333: ('other analyses must not change S or diagnostics, unprovable range stays an unknown write; 346 static frame address, 347 frame-collision prevention and 348 race-condition guarantee are different actions', {}),
337: ('interval analysis must not change Unknown classification, L = G or guard insertion; 346 static frame address, 347 frame-collision prevention and 348 race guarantee are different actions', {}),
339: ('known WS/RS must not be substituted, guard must not evade TH116; 346/347/348 frame and race duties, 349 uninitialized-global TH060, 351 scratch disjointness and 352 MayLeak operand protection are different actions', {}),
343: ('subset-restore optimization must not change the restore sequence or length accounting; 348 race guarantee, 351 scratch disjointness and 352 operand protection are different actions', {}),
344: ('no save/restore around asm blocks; 349 uninitialized-global reference TH060 is a different action', {}),
350: ('shadowing redeclaration is comprehensively banned; 335 guard defined behaviour, 338 canonical guard replacement, 340 guard length accounting, 341/342 shadow save/restore of S and 345 deterministic Storage management are different actions', {}),
357: ('multiple-cycle TH019 report position must not vary by scan or declaration order; 366/367 observable call-result duties are different actions', {}),
413: ('stab exception selector extraction is TH004/TH067 and the exception arm must not be silently dropped; 400 step-number calculation, 401 Schrage RNG model and 402 select=All unroll norm are different actions', {}),
416: ('Continuous fields are generated by parallel RNG, the displacement field must not be held in Storage; 404 TH238 instruction-count warning is a different action', {}),
417: ('stab allocation is fixed and must not overlap other locals, scratch or tape; 403 unroll and shared-helper generation is a different action', {}),
472: ('GS initialization byte sequence is one canonical form, must not vary between implementations; 470/471 the duty to emit the canonical initialization sequence on Keep+Append entry are the coordinated sides', {'C': [470, 471]}),
473: ('GS initialization byte sequence is one canonical form, must not vary between implementations; 470/471 the duty to emit the canonical initialization sequence on Keep+Append entry are the coordinated sides', {'C': [470, 471]}),
501: ('no output may be generated when a fatal error exists; 504 diagnostic-code registry consistency is a different action', {}),
}
AMB_ADJ = {
10: ('leading-dot decimal is not accepted, syntax error TH001 at the dot (ambProhib); 30 numeric rounding conversion to 26.6 fixed point is a different literal aspect', {}),
14: ('vertical direction-judgment definition (ambDuty); 142 finite exact procedure, 143 threshold definition, 145 exact comparisons, 147 undetermined-by-estimate ban, 149 non-affecting undetermined, 150 band width and 152 normalization ban are later stages from the direction definition', {}),
15: ('horizontal direction-judgment definition (ambDuty); 142/143/145/147/149/150/152 are later stages from the direction definition', {}),
16: ('pair-formation definition (ambPermit reading of the formation rule); 142 finite exact procedure, 143 threshold definition, 147 undetermined-by-estimate ban, 150 band width and 153 TH004/TH067 confusion ban are different stages', {}),
17: ('HorizontalBar.Middle selection definition (ambDuty); 142/143/145/147/150 exactness, threshold, undetermined and band duties and 153/155/156 diagnostic and alias invariance bans are different stages from the Middle definition', {}),
18: ('all-off-curve contour is one segment and may not pair under the same-segment ban (ambProhib fragment); 90 candidate identity, 91 keep-distinct identity, 98 collinear merge, 100 representative, 112 exact judgment, 120 tie and 165 Shift axis mapping are different stages', {}),
19: ('critical-interval constancy, exact midpoint represents the interval (ambPermit); 134 float pre-judgment fallback to exact judgment is the coordinated exactness side, 94/96/97/99/101/102/103/104/105/106/108/109/111/114/115/116/119/121/123/124/126/127/128/129/130 pair-exclusion, definition, freeze and tie bans, 135 work-limit invariance, 138 same extraction rule and 168 cross-axis cycle ban are different actions', {'C': [134]}),
20: ('representation dependence, all-off-curve contour example (ambProhib fragment); 98 collinear merge, 100 representative, 112 exact judgment, 120 tie and 137 same extraction rule are different stages', {}),
21: ('interpolation chain allowed in topological order (ambPermit); 142 finite exact procedure, 143 threshold definition and 145 exact comparisons are different actions', {}),
23: ('sibling compute tape redeclaration allowed with non-shared slots (ambPermit); 171 val reassignment TH009 and 175 implicit-truthiness TH107 are different rules', {}),
40: ('constraint conflict makes the constraint set non-unique, DoF result cannot fix the diagnostic (ambProhib fragment); 313 interpolation-conflict TH062 is a different diagnostic', {}),
41: ('independent function chains may share FrameBase offset slots (ambPermit); 333 unknown-write invariance, 337 interval-analysis invariance and 339 known WS/RS TH116 guard ban are different actions', {}),
42: ('large prep tape read-only handling or separation from glyph ephemeral tape is recommended (ambShould); 333/337/339 unknown-write and guard bans and 344 asm save/restore ban are different actions', {}),
43: ('cycle-edge definition by mutual reachability (ambPermit); 368 acceptance tests must not treat unimplemented or mismatching behaviour as success is a different action', {}),
48: ('TH238 stab All instruction-count cap risk, completion cannot be guaranteed (ambProhib fragment); 396 stab placement, 397 placement diagnostic priority and 398 interval constant/type diagnostics are different actions', {}),
}

union = sorted({a for a, _b in mpairs})
flat = [x for v in BUCKETS.values() for x in v]
amb_union = sorted({b for _a, b in apairs})
amb_flat = [x for v in AMB_BUCKETS.values() for x in v]
check("13 thematic buckets partition the 70 must "
      "members of the main dist2134 slice and 9 "
      "thematic buckets partition the 59 clause "
      "members of the ambiguous dist2134 slice",
      len(union) == 70 and sorted(flat) == union
      and len(flat) == len(set(flat))
      and len(amb_union) == 59
      and sorted(amb_flat) == amb_union
      and len(amb_flat) == len(set(amb_flat)))

# Value: (boundary summary, complementary exceptions).
# Every non-exception member is adjudicated D in its
# bucket subcluster: different action/object.  Every
# summary names all its members.
def adjudicate(pair_rows, table, buckets, group_pos):
    """Split each group into bucket subclusters.

    group_pos is the index of the group key in each
    pair row; the other side is the member.  Returns
    (ok, cats, n_subclusters, rationales, named_total).
    ok requires: group set equals table keys; exception
    clauses are distinct members of their group; the
    bucket subclusters of the remaining members are
    disjoint and cover them exactly; every rationale
    names every member clause in it, and the named
    members across all rationales cover every pair
    exactly once (zero omissions).
    """
    by_group = collections.defaultdict(list)
    for row in pair_rows:
        by_group[row[group_pos]].append(
            row[1 - group_pos])
    ok = sorted(by_group) == sorted(table)
    cats = collections.Counter()
    n_sub = 0
    rationales = []
    named_total = 0
    for g, others in by_group.items():
        if g not in table:
            continue
        summary, exc = table[g]
        named = [x for v in exc.values() for x in v]
        if len(named) != len(set(named)) \
                or not set(named) <= set(others):
            ok = False
        for cat, lst in exc.items():
            cats[cat] += len(lst)
            if lst:
                rationales.append(
                    f"group {g} {cat} {sorted(lst)}: "
                    f"{summary}")
                named_total += len(lst)
        rest = [x for x in others if x not in set(named)]
        covered = []
        for bname, members in buckets.items():
            sub = sorted(set(rest) & set(members))
            if not sub:
                continue
            n_sub += 1
            covered += sub
            rationales.append(
                f"group {g} subcluster {bname} {sub}: "
                f"no duty in {sub} requires or "
                f"authorizes: {summary}; different "
                f"actions")
            named_total += len(sub)
        if sorted(covered) != sorted(rest) \
                or len(covered) != len(set(covered)):
            ok = False
        cats["D"] += len(rest)
    for r in rationales:
        ids = r.split("[", 1)[1].split("]", 1)[0]
        for tok in ids.replace(",", " ").split():
            if tok not in r:
                ok = False
    if named_total != len(pair_rows):
        ok = False
    return ok, cats, n_sub, rationales, named_total


adj_ok, cats, n_sub, _r, named = adjudicate(
    mpairs, ADJ, BUCKETS, 1)
check("main dist2134 adjudication covers slice "
      "exactly once via bucket subclusters (320 pairs, "
      "73 mustNot groups), every rationale naming all "
      "its members (named 320, omissions 0)",
      adj_ok and sum(cats.values()) == 320
      and named == 320,
      f"cats={dict(cats)} subclusters={n_sub}")
check("main dist2134 adjudication categories snapshot "
      "C 9 / D 311, confirmed contradictions 0 in "
      "this slice",
      cats == {"C": 9, "D": 311}, f"{dict(cats)}")
amb_ok, amb_cats, amb_sub, _r, amb_named = adjudicate(
    apairs, AMB_ADJ, AMB_BUCKETS, 0)
check("ambiguous dist2134 adjudication covers slice "
      "exactly once via bucket subclusters (86 pairs, "
      "15 segments), every rationale naming all its "
      "members (named 86, omissions 0)",
      amb_ok and sum(amb_cats.values()) == 86
      and amb_named == 86,
      f"cats={dict(amb_cats)} subclusters={amb_sub}")
check("ambiguous dist2134 adjudication categories "
      "snapshot C 1 / D 85, confirmed contradictions "
      "0 in this slice",
      amb_cats == {"C": 1, "D": 85}, f"{dict(amb_cats)}")

# --- header accounting -----------------------------------------
check("lean header: compiler43 dist2134 main=320 / "
      "ambiguous=86 enumerated in Lean, gated residual "
      "fully partitioned, outside UNADJUDICATED, "
      "absence NOT established, no "
      "sorry/axiom/native_decide",
      "round 43" in lean_head
      and "shareNothingDist2134CandidatePairs" in lean_head
      and "320" in lean_head and "86" in lean_head
      and "fully partitioned" in lean_head
      and "UNADJUDICATED residual outside candidate"
      in lean_head
      and "NOT established" in lean_head
      and not re.search(r"^\s*(sorry|axiom)\b|native_decide",
                        lean, re.M))

# --- synthetic definition / negative controls ------------------
def synth(mod, line, sec=3, surf=(), obj=(), th=(),
          mention=False, historical=False):
    return dict(modality=mod, line=line, sec_idx=sec,
                surface_tokens=set(surf),
                obj_tokens=set(obj), th_emit=list(th),
                mention=mention, historical=historical)


cls = [synth("must", 10),
       synth("mustNot", 12),
       synth("mustNot", 10),
       synth("mustNot", 14),
       synth("mustNot", 11, sec=4),
       synth("mustNot", 11, surf=["J:x"]),
       synth("must", 11, surf=["J:x"]),
       synth("mustNot", 11, mention=True),
       synth("may", 11),
       synth("mustNot", 18),
       synth("mustNot", 31),
       synth("mustNot", 45)]
g = ex.share_nothing_near_analysis(cls, [])
check("synthetic dist2134 main: same-section distance "
      "21..34 share-nothing is the slice; distance 1..2 "
      "is near, distance 3..6 is mid, distance 7..20 "
      "is far720, same line is the same-line tier, "
      "distance 35 is beyond34, other section is diff, "
      "shared surface token / mention / may side is "
      "in no tier; beyond20 = dist2134 + beyond34, "
      "farther = far720 + beyond20, far = mid + "
      "farther",
      g["main_far2134"] == [(0, 10), (6, 11)]
      and g["main_far720"] == [(0, 9), (6, 9), (6, 10)]
      and g["main_mid"] == [(0, 3), (6, 3)]
      and g["main_near"] == [(0, 1), (0, 5), (6, 1),
                             (6, 2)]
      and g["main_same_line"] == [(0, 2), (6, 4)]
      and g["main_same_section_beyond34"] == 1
      and g["main_same_section_beyond20"] == 3
      and g["main_same_section_farther"] == 6
      and g["main_same_section_far"] == 8
      and g["main_diff_section"] == 1)
amb_synth = [dict(amb_name="ambPermit", historical=False,
                  line=10, sec_idx=3,
                  surface_tokens=set(), obj_tokens=set(),
                  th_emit=[]),
             dict(amb_name="ambPermit", historical=True,
                  line=10, sec_idx=3,
                  surface_tokens=set(), obj_tokens=set(),
                  th_emit=[]),
             dict(amb_name="ambProhib", historical=False,
                  line=10, sec_idx=3,
                  surface_tokens=set(), obj_tokens=set(),
                  th_emit=[])]
g = ex.share_nothing_near_analysis(cls, amb_synth)
check("synthetic dist2134 amb: opposite-modality "
      "same-section distance 21..34 is the slice; "
      "historical segment is not, ambProhib pairs "
      "against must clauses only, distance 35 is "
      "beyond34, other section is diff",
      g["amb_far2134"] == [(0, 10)]
      and g["amb_far720"] == [(0, 9)]
      and g["amb_mid"] == [(0, 3)]
      and g["amb_near"] == [(0, 1), (0, 5), (2, 6)]
      and g["amb_same_line"] == [(0, 2), (2, 0)]
      and g["amb_same_section_beyond34"] == 1
      and g["amb_same_section_beyond20"] == 2
      and g["amb_same_section_farther"] == 3
      and g["amb_same_section_far"] == 4
      and g["amb_diff_section"] == 1)

drop_ok, drop_cats, _s, _r, _n = adjudicate(
    [p for p in mpairs if p[1] != 501], ADJ, BUCKETS, 1)
drop_ok = drop_ok and sum(drop_cats.values()) == 320
bad_table = dict(ADJ)
bad_table[501] = (ADJ[501][0], {"C": [999999]})
bad_ok, _c, _s, _r, _n = adjudicate(
    mpairs, bad_table, BUCKETS, 1)
tampered = {k: list(v) for k, v in BUCKETS.items()}
tampered["selector_def"].remove(88)
buck_ok, _c, _s, _r, _n = adjudicate(
    mpairs, ADJ, tampered, 1)
amb_drop = dict(AMB_ADJ)
del amb_drop[48]
amb_drop_ok, _mc, _ms, _mr, _mn = adjudicate(
    apairs, amb_drop, AMB_BUCKETS, 0)
amb_bad = dict(AMB_ADJ)
amb_bad[48] = (AMB_ADJ[48][0], {"C": [999999]})
amb_bad_ok, _mc, _ms, _mr, _mn = adjudicate(
    apairs, amb_bad, AMB_BUCKETS, 0)
check("negative controls: dropped main group, "
      "out-of-group named clause, bucket with a clause "
      "removed, dropped ambiguous segment and "
      "out-of-group ambiguous clause are rejected",
      not drop_ok and not bad_ok and not buck_ok
      and not amb_drop_ok and not amb_bad_ok)

# --- generator/sync freshness ----------------------------------
for script in ("extract_normative71.py",
               "extract_semantic71.py",
               "sync_generated_into_main.py"):
    o = subprocess.run(
        [sys.executable, os.path.join(HERE, script),
         "--check"],
        capture_output=True, text=True)
    check(f"{script} --check PASS", o.returncode == 0,
          (o.stdout.strip().splitlines() or [""])[-1][:160])

print(f"RESULT: {count - len(fails)}/{count} PASS, "
      f"{len(fails)} FAIL (FAIL = unadjudicated/stale, "
      "not absorbed; compiler43 share-nothing "
      "same-section line-distance 21..34 tier enumerated "
      "in Lean + adjudicated main 320 / amb 86, main "
      "C 9 / D 311, amb C 1 / D 85, confirmed "
      "contradictions 0 in that slice; remaining "
      "outside partition counted in the header and "
      "UNADJUDICATED; absence of contradiction "
      "unproven; no GA/freeze declaration)")
sys.exit(1 if fails else 0)
