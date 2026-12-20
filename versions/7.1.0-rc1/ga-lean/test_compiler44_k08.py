#!/usr/bin/env python3
"""K08 compiler44: share-nothing same-section pairs at
line distance 35..60 (main 334 / ambiguous 74), the next
proximity tier after the compiler43 distance 21..34 tier.

Slice selection (measured): the remaining share-nothing
same-section distance >= 35 remainder after compiler43
is main 587 / ambiguous 86.  Splitting it by line
distance gives distance 35..40: main 147 / ambiguous 28
(175 pairs), distance 35..45: main 252 / ambiguous 39
(291 pairs), distance 35..48: main 296 / ambiguous 63
(359 pairs), distance 35..52: main 319 / ambiguous 72
(391 pairs), distance 35..60: main 334 / ambiguous 74
(408 pairs, the slice taken here).  Distance 35..60
is the same scale as the compiler43 distance 21..34
slice (406 pairs), so it takes the widest band that one
round at the established scale can adjudicate in full
for the same fixed generator/test/report overhead; the
distance >= 61 remainder is main 253 / ambiguous 12.
Membership (share no surface token, backtick token or
thEmit code; same section; line distance 35..60) uses
no df threshold, so the slice is df-independent given
clause extraction.  The Lean share-nothing predicate
expressibility established at compiler40
(specific/generic/rare partition backtick tokens;
surface/overflow/gatedLow masks jointly detect every
shared surface token of an opposite-modality pair) is
re-verified here over both whole pair universes (0
mismatches).  Enumerated as
shareNothingDist3560CandidatePairs /
ambShareNothingDist3560CandidatePairs (chunk target
25, as in compiler40/41/42/43).

Baseline: spec SHA-256
67eedac275a5569de0af747a94368b14947941fe807106c483452cd512f42dba
(the compiler43 integration end state), clauses 527,
ambiguous segments 70.  The spec text was not edited in
this track.  If a parallel spec edit lands, the
integrator must re-check pair-set movement mechanically
before merging (this test pins the pair sets; a
spec-hash-only generated-table diff is regenerated on
the integration side).

Adjudication (every distance 35..60 pair read; main
pairs grouped by mustNot clause, ambiguous pairs by
segment, members split into thematic-bucket
subclusters, every rationale naming all its members,
mechanically checked with zero omissions; C =
complementary/coordinated sides of one mechanism, D =
different action/object, following the
compiler22/40/41/42/43 calibration -- pair formation
against its exclusion criteria and diagnostic-boundary
pairs are C, threshold-freeze bans against pair
formation, candidate-edge definitions against
exactness/material bans, and the general invariance
duties (optimization equivalence, float pre-judgment
fallback, same extraction rule) against specific pair
exclusions are D; confirmed contradictions 0 in this
slice): main C 1 / D 333, ambiguous C 1 / D 73.  The
main C pair is the must_clear loop-promotion ban
against the deterministic asm-scan abstract-state duty
(258x245).  The ambiguous C pair is the
leading-dot decimal syntax-error fragment against the
invalid-float-literal diagnostic duty (amb 10x28), a
literal-form diagnostic boundary; the
direction-judgment definitions (amb 14/15), the
pair-formation definition (amb 16), the
HorizontalBar.Middle definition (amb 17) and the
interpolation-chain permission (amb 21) against the
neighbouring exactness / freeze / undetermined /
pair-exclusion bans are D, as in compiler40/41/42/43.
No distance 35..60 duty requires the action its
mustNot partner forbids, and no ambiguous reading
waives its partner clause.

Scope limits, stated plainly: this does NOT prove
absence of obligation contradiction.  Share-nothing
same-section pairs at line distance >= 61 (main 253 /
ambiguous 12), share-nothing different-section pairs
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
mpairs = near["main_far3560"]
apairs = near["amb_far3560"]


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
check("dist3560 slice main 334 / ambiguous 74: live "
      "opposite-modality pairs sharing no surface/"
      "backtick token or thEmit code, same section, "
      "line distance 35..60, disjoint from every "
      "channel and from the same-line/near/dist36/"
      "dist720/dist2134 tiers; clauses 527 / amb 70 "
      "unchanged",
      len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and len(mpairs) == 334 and len(apairs) == 74
      and len(near["main_far2134"]) == 320
      and len(near["amb_far2134"]) == 86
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
              and 35 <= abs(clauses[a]["line"]
                            - clauses[b]["line"]) <= 60
              for a, b in mpairs)
      and all(not amb[a]["historical"]
              and clauses[b]["modality"]
              == ex.AMB_OPPOSITE[amb[a]["amb_name"]]
              and live(clauses[b])
              and ex.shares_no_token(amb[a], clauses[b])
              and amb[a]["sec_idx"] is not None
              and amb[a]["sec_idx"]
              == clauses[b]["sec_idx"]
              and 35 <= abs(amb[a]["line"]
                            - clauses[b]["line"]) <= 60
              for a, b in apairs)
      and not (set(mpairs) & main_channel)
      and not (set(apairs) & amb_channel)
      and not (set(mpairs) & set(near["main_mid"]))
      and not (set(apairs) & set(near["amb_mid"]))
      and not (set(mpairs) & set(near["main_near"]))
      and not (set(apairs) & set(near["amb_near"]))
      and not (set(mpairs) & set(near["main_far720"]))
      and not (set(apairs) & set(near["amb_far720"]))
      and not (set(mpairs) & set(near["main_far2134"]))
      and not (set(apairs) & set(near["amb_far2134"])))
check("partition arithmetic: main universe 58500 = "
      "channel 2899 + thEmit 28 + gated-obj 841 + "
      "gated-surface 6833 + same-line 87 + near 194 + "
      "dist36 307 + dist720 318 + dist2134 320 + "
      "dist3560 334 + beyond60 253 + "
      "different-section 46086; ambiguous universe "
      "16080 = channel 1825 + gated-surface 1100 + "
      "same-line 23 + near 53 + dist36 87 + dist720 "
      "79 + dist2134 86 + dist3560 74 + beyond60 12 + "
      "different-section 12741; dist3560 + beyond60 = "
      "compiler43 distance >= 35 remainder 587/86; "
      "near + dist36 + dist720 + dist2134 + dist3560 "
      "+ beyond60 = compiler22 same-section 1726/391",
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
      and near["main_same_section_beyond60"] == 253
      and near["amb_same_section_beyond60"] == 12
      and near["main_diff_section"] == 46086
      and near["amb_diff_section"] == 12741
      and 334 + 253 == 587 and 74 + 12 == 86
      and 320 + 334 + 253 == 907
      and 86 + 74 + 12 == 172
      and 194 + 307 + 318 + 320 + 334 + 253 == 1726
      and 53 + 87 + 79 + 86 + 74 + 12 == 391
      and outside["main_universe"] == 58500
      and outside["amb_universe"] == 16080)


# The slice is exactly the distance-35..60 part of the
# compiler22 nothing_same_section category, and the
# near/mid/far720/far2134/same-line lists are exactly
# its distance-1..2 / 3..6 / 7..20 / 21..34 parts /
# nothing_same_line category, recomputed from the
# partition definition.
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
part_far2134, part_amb_far2134 = [], []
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
            part_far2134.append((a, b))
        elif cat == "nothing_same_section" and d <= 60:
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
            part_amb_far2134.append((ai, ci))
        elif cat == "nothing_same_section" and d <= 60:
            part_amb_far.append((ai, ci))
check("slice = distance-35..60 part of the compiler22 "
      "nothing_same_section category (334/74), far2134 "
      "lists = its distance-21..34 part (320/86), "
      "far720 lists = its distance-7..20 part "
      "(318/79), mid lists = its distance-3..6 part "
      "(307/87), near lists = its distance-1..2 part "
      "(194/53) and same-line lists = "
      "nothing_same_line category (87/23), "
      "pair-for-pair in order",
      part_far == mpairs and part_amb_far == apairs
      and part_far2134 == near["main_far2134"]
      and part_amb_far2134 == near["amb_far2134"]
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
check("dist3560 slice shape: main 53 must / 61 "
      "mustNot, distance 35:27 / 36:15 / 37:32 / "
      "38:17 / 39:25 / 40:31 / 41:46 / 42:15 / "
      "43:10 / 44:22 / 45:12 / 46:8 / 47:17 / "
      "48:19 / 49:4 / 50:4 / 51:6 / 52:9 / 53:2 / "
      "54:1 / 55:1 / 56:6 / 60:5, cond classes "
      "[116,211,7,0], sections 3.6.1:290, 5.2:22, "
      "5.5.1:9, 5.6.2:9, 5.3:4; ambiguous 12 "
      "segments / 57 clauses, distance 35:6 / 36:4 / "
      "37:3 / 38:5 / 39:3 / 40:7 / 41:1 / 42:3 / "
      "43:1 / 44:5 / 45:1 / 46:6 / 47:3 / 48:15 / "
      "50:3 / 51:2 / 52:4 / 56:2, cond classes "
      "[58,16,0,0], kinds ambPermit 41 / ambDuty 17 / "
      "ambShould 9 / ambProhib 7, sections 3.6.1:57, "
      "5.2:12, 2.6.1:5",
      len({a for a, _b in mpairs}) == 53
      and len({b for _a, b in mpairs}) == 61
      and collections.Counter(
          abs(clauses[a]["line"] - clauses[b]["line"])
          for a, b in mpairs)
      == {35: 27, 36: 15, 37: 32, 38: 17, 39: 25,
          40: 31, 41: 46, 42: 15, 43: 10, 44: 22,
          45: 12, 46: 8, 47: 17, 48: 19, 49: 4,
          50: 4, 51: 6, 52: 9, 53: 2, 54: 1, 55: 1,
          56: 6, 60: 5}
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [116, 211, 7, 0]
      and collections.Counter(
          secs[clauses[a]["sec_idx"]]
          for a, b in mpairs).most_common()
      == [("3.6.1", 290), ("5.2", 22), ("5.5.1", 9),
          ("5.6.2", 9), ("5.3", 4)]
      and len({a for a, _b in apairs}) == 12
      and len({b for _a, b in apairs}) == 57
      and collections.Counter(
          abs(amb[a]["line"] - clauses[b]["line"])
          for a, b in apairs)
      == {35: 6, 36: 4, 37: 3, 38: 5, 39: 3, 40: 7,
          41: 1, 42: 3, 43: 1, 44: 5, 45: 1, 46: 6,
          47: 3, 48: 15, 50: 3, 51: 2, 52: 4, 56: 2}
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [58, 16, 0, 0]
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {"ambPermit": 41, "ambDuty": 17,
          "ambShould": 9, "ambProhib": 7}
      and collections.Counter(
          secs[amb[a]["sec_idx"]]
          for a, b in apairs).most_common()
      == [("3.6.1", 57), ("5.2", 12), ("2.6.1", 5)])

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
      "shareNothingDist3560 334, "
      "ambShareNothingDist3560 74; predicates and "
      "non-vacuity theorems present",
      lean_pairs("shareNothingDist3560CandidatePairs")
      == mpairs
      and lean_pairs(
          "ambShareNothingDist3560CandidatePairs")
      == apairs
      and "def shareNothingDist3560ConflictPair" in lean
      and "def ambShareNothingDist3560ConflictPair"
      in lean
      and "theorem share_nothing_dist3560_nonvacuous"
      in lean
      and "theorem amb_share_nothing_dist3560_nonvacuous"
      in lean)

# --- adjudication ----------------------------------------------

BUCKETS = {
    'selector_def': [88, 89, 90, 91, 93, 98, 100, 107,
                     110, 112, 117, 118, 120, 122, 125],
    'invariance': [132, 133, 137],
    'refinement': [144],
    'constraint_edge': [157, 160, 161, 162, 164, 165,
                        166, 167],
    'resource_layout': [221, 224, 228, 230, 235, 237,
                        238, 239, 242, 243, 244, 245,
                        246, 247, 248],
    'phase_ip': [314, 315],
    'stack_storage': [332, 334, 352, 353],
    'stab': [396, 397, 398, 399, 400],
}
AMB_BUCKETS = {
    'lex_numeric': [25, 26, 27, 28, 29],
    'selector_def': [90, 91, 94, 95, 96, 97, 99, 101,
                     102, 103, 104, 105, 106, 108, 109,
                     111, 113, 114, 115, 116, 119, 121,
                     123, 124, 126, 127, 128, 129, 130],
    'invariance_exact': [134, 135, 139, 140],
    'diag_alias_constraint': [153, 155, 156, 158, 159,
                              163, 168, 169, 170],
    'resource_layout': [220, 222, 223, 225, 226, 229,
                        232, 233, 234, 240],
}
ADJ = {
92: ('exact rational mean/projection/overlap, no float rounding changing order, tie or overlap; 157/160/161/162/164/165/166/167 constraint-conflict, constituent-vertex, main/sub assignment, SHP batching, Shift axis mapping and interpolation-reference duties are later stages', {}),
94: ('duplicate-vertex group closure, no tearing same-coordinate vertices; 157/160/161/162/165/166/167 constraint and edge duties are different stages', {}),
95: ('non-consecutive same-coordinate vertices must not merge by coordinate alone; 157/162/164/165/166/167 constraint and edge duties are different stages', {}),
96: ('no material judgment by control-point chord polygon; 157/160/161/162/164/165/166/167 constraint and edge duties are different actions', {}),
97: ('curve segment candidate must include all original vertices, no truncation to chord ends; 160 constituent-vertex definition, 162 main/sub assignment and 165 Shift axis mapping are different stages', {}),
99: ('slanted-edge constituent set must not change for axial mismatch; 157/162/164/165/166/167 constraint and edge duties are different stages', {}),
101: ('overlap below 1/2 or non-positive opposing distance is not a candidate; 157/160/161/162/164/165/166/167 constraint and edge duties are different stages from the pair-formation threshold', {}),
102: ('same-segment candidate edges must not form a pair; 157/160/161/162/164/165/166 constraint and edge duties are different stages', {}),
103: ('intersecting segment sets must not form a pair; 157/160/161/162/164/165/166 constraint and edge duties are different stages', {}),
104: ('intersecting constituent-vertex sets must not form a pair; 157/160/161/162/164/165/166 constraint and edge duties are different stages', {}),
105: ('an excluded pair must not block a farther opposing candidate; 157/160/161/162/164/165/166/167 constraint and edge duties are different stages', {}),
106: ('only sharing between the two boundaries of a pair is banned, corner sharing is normal; 157/161/162/165/166/167 constraint and edge duties are different stages', {}),
108: ('a non-minimal-mean high edge is not a candidate even with material identity; 157/160/161/162/164/165/166/167 constraint and edge duties are different stages', {}),
109: ('tied minimal-mean high edges must not be narrowed by scan order; 157/160/161/162/164/165/166/167 constraint and edge duties are different stages from the tie rule', {}),
111: ('coverage judgment by the mathematical definition, no chord-polygon approximation changing the conclusion; 157/160/161/162/164/165/166/167 constraint and edge duties are different stages', {}),
113: ('all scanline-classification change positions must be considered, no numeric approximation changing the threshold conclusion; 157/160/161/162/164/165/166/167 constraint and edge duties are later stages', {}),
114: ('gap, counter-hole and fill/hole-crossing pairs are not candidates; 157/160/161/162/164/165/166/167 constraint and edge duties are different stages', {}),
115: ('the 0.25 direction threshold and companion values are frozen rc64 values; 157/162/164/165/166/167 constraint and edge duties are different actions from the threshold freeze', {}),
116: ('the 0.25 direction threshold and companion values are frozen rc64 values; 157/162/164/165/166/167 constraint and edge duties are different actions from the threshold freeze', {}),
119: ('ov must not be inflated by a simple sum of segment overlaps; 157/160/161/162/164/165/166/167 constraint and edge duties are different stages', {}),
121: ('tied candidates must not be chosen by extra keys such as contour order or vertex number; 162 main/sub assignment and 165 Shift axis mapping are different stages', {}),
123: ('no TH067 and no generation use of the unused side when tied candidates agree on the used member; 160 constituent-vertex definition, 162 main/sub assignment and 165 Shift axis mapping are different stages', {}),
124: ('no TH067 and no generation use of the unused side when tied candidates agree on the used member; 160 constituent-vertex definition, 162 main/sub assignment and 165 Shift axis mapping are different stages', {}),
126: ('a memberless pair-selector alias binding is not itself a whole-pair use for tie judgment; 157/160/161/162/164/165/166/167 constraint and edge duties are different stages', {}),
127: ('Outer must not always be the left boundary (162 main-boundary Outer is not a left assignment); 160/162/164/165/166/167 constituent, assignment, batching, Shift and interpolation duties are different actions', {}),
128: ('partial selection by material side, contour or exact band Y is banned; 160/161/162/164/165/166/167 edge and constraint duties are different stages', {}),
129: ('Baseline/CapHeight union is no tie, no TH067 for multiple edges; 161 slanted-edge constituent rule and 162 main/sub assignment are different stages', {}),
130: ('batch splitting must not change semantics; 160/161/162/165/166/167 edge and constraint duties are different actions', {}),
134: ('float pre-judgment must fall back to exact judgment near boundaries; 162 main/sub assignment and 165 Shift axis mapping are different stages', {}),
135: ('runtime/work limits must not change acceptance or diagnostics; 162/164/165/166/167 assignment, batching, Shift and interpolation duties are different actions', {}),
138: ('verify/generate must use the same extraction rule, no re-extraction changing results; 162/164/165/166/167 assignment, batching, Shift and interpolation duties are different stages', {}),
139: ('curve_extreme is part of the single extraction API, no per-path semantics; 165 Shift axis mapping, 166 unconstrained-reference TH055 and 167 cycle TH064 are different actions', {}),
140: ('flat segment is one candidate over all its vertices, no self tie competition; 165 Shift axis mapping, 166 TH055 and 167 TH064 are different stages', {}),
141: ('winner components must not depend on candidate scan order, TH067 only if several remain; 165 Shift axis mapping is a different stage', {}),
152: ('representation normalization must not be done silently; 88 candidate-edge generation and 90 candidate identity are different stages', {}),
153: ('TH004 no-candidate and TH067 ambiguous must not be confused; 88/89/90/91/93/98 candidate-edge, merge, identity and constituent definitions are different stages', {}),
155: ('selector metadata must not be lost through alias/annotation/upcast; 88/89/90/91/93/98/100/107/110/112 definitions, representative, formation, material identity and exactness are different actions', {}),
156: ('axis inference, phase assignment and diagnostic priority must not change via alias; 88/89/90/91/93/98/100/107/110/112 definitions, representative, formation, material identity and exactness are different actions', {}),
158: ('order-dependent static constraint conflict must not use TH203; 88/89/90/91/93/98/100/107/110/112/117/118/120/122/125 selector definitions, formation, material, exactness, merge, tie, used-part judgment and API are different stages', {}),
159: ('Outer.AlignToGrid merge only within the same pair, no omission for another pair; 88/90/91/93/98/100/107/110/112/125 selector definitions, representative, formation, material, exactness and API are different actions', {}),
163: ('no SLOOP/SHP output for a representative-only edge; 89/90/91/98/107/112/117/118/120/125/137 merge, identity, formation, exactness, tie, API and same-extraction duties are different actions', {}),
168: ('other-axis InterpolateBetween target is not a constraint on this axis, no TH064 cycle across axes; 88/89/90/91/93/98/100/107/110/112/117/118/120/122/125 selector definitions and 132/133/137 invariance duties are different stages', {}),
169: ('degenerate constraint and self-reference are TH068/TH064 even if unconstrained, not TH055; 122 used-part judgment, 125 API, 132 optimization equivalence, 133 float fallback and 144 refinement are different actions', {}),
170: ('out-of-range raw_pt keeps existing authority/range diagnostics, no rescue by the constraint predicate; 122 used-part judgment, 125 API, 132/133/137 invariance duties and 144 refinement are different diagnostics', {}),
220: ('Standalone defaults must not auto-apply to a Modify input font; 239 Dead-function exclusion and maxFunctionDefs accounting is a different resource count', {}),
222: ('physical layout choice must not change acceptance, resource diagnostics or generated semantics; 239 Dead-function exclusion accounting is a different action', {}),
225: ('GPOS/GSUB LookupList order must not change in principle; 239 Dead-function exclusion accounting is a different action', {}),
226: ('Modify-preserved GPOS/GSUB must not change including Lookup order except explicit kerning insertion; 239 Dead-function exclusion accounting is a different action', {}),
240: ('a non-folded operation reference must not be cancelled for a constant operand or algebraic identity; 221 Modify-unspecified diagnosis, 224 GPOS/GSUB record sorting, 228 Storage diagnostic order, 230 actual-within-canonical generation, 235 resource analysis output, 237/238 scratch disjointness, 242 helper length cap, 243 peak accounting, 245 asm-scan state, 246 function clear/leak analysis and 248 call peak accounting are different counts', {}),
258: ('must_clear must not be promoted by a loop body; 245 the deterministic asm-scan abstract-state duty is the coordinated stack-analysis side, 242 helper length cap, 243 peak accounting, 244 twilight allocation, 247 MayLeak lowering and 248 call peak accounting are different counts', {'C': [245]}),
295: ('alternative StemPair instruction sequence must not be chosen as an implementation option; 314 IP/when-delta ordering and 315 INSTCTRL issuance are different actions', {}),
298: ('blank-glyph Payload side effect is TH069 and must not be collapsed into TH073; 314 IP/when-delta ordering and 315 INSTCTRL issuance are different actions', {}),
333: ('other analyses must not change S or diagnostics, unprovable range stays an unknown write; 352 MayLeak operand protection and 353 assignment protection sequence are different actions', {}),
337: ('interval analysis must not change Unknown classification, L = G or guard insertion; 352 MayLeak operand protection and 353 assignment protection sequence are different actions', {}),
339: ('known WS/RS must not be substituted, guard must not evade TH116; 353 assignment protection sequence is a different action', {}),
343: ('subset-restore optimization must not change the restore sequence or length accounting; 353 assignment protection sequence is a different action', {}),
344: ('no save/restore around asm blocks; 353 assignment protection sequence is a different action', {}),
350: ('shadowing redeclaration is comprehensively banned; 332 shadow-slot allocation for S and 334 first TH116 storage-write violation are different actions', {}),
413: ('stab exception selector extraction is TH004/TH067 and the exception arm must not be silently dropped; 396 stab placement, 397 placement diagnostic priority and 399 inject_bytecode_glitch bool validation are different actions', {}),
416: ('Continuous fields are generated by parallel RNG, the displacement field must not be held in Storage; 396 stab placement, 397 placement priority, 398 interval diagnostics and 399 inject bool validation are different actions', {}),
417: ('stab allocation is fixed and must not overlap other locals, scratch or tape; 398 interval diagnostics and 400 step-number calculation are different actions', {}),
}
AMB_ADJ = {
10: ('leading-dot decimal is not accepted, syntax error TH001 at the dot (ambProhib); 28 the invalid-float-literal TH029 diagnostic duty is the coordinated literal-form diagnostic boundary, 25 single-token literal, 26 suffix boundary and 27 range-operator tokenization, 29 literal range/rounding validation are different literal aspects', {'C': [28]}),
14: ('vertical direction-judgment definition (ambDuty); 153 TH004/TH067 confusion ban, 155/156 alias metadata/invariance bans, 158 TH203 ban, 159 Outer.Align merge ban, 163 SLOOP/SHP ban and 168 cross-axis cycle ban are later stages from the direction definition', {}),
15: ('horizontal direction-judgment definition (ambDuty); 153/155/156/158/159/163/168 diagnostic, alias, merge, batching and cycle bans are later stages from the direction definition', {}),
16: ('pair-formation definition (ambPermit reading of the formation rule); 155/156 alias bans, 158 TH203 ban, 159 merge ban and 168 cross-axis cycle ban are different stages', {}),
17: ('HorizontalBar.Middle selection definition (ambDuty); 158 TH203 ban, 159 merge ban and 168 cross-axis cycle ban are different stages from the Middle definition', {}),
19: ('critical-interval constancy, exact midpoint represents the interval (ambPermit); 169 degenerate-constraint diagnostic boundary and 170 raw_pt diagnostic priority are different actions', {}),
20: ('representation dependence, all-off-curve contour example (ambProhib fragment); 90 candidate identity and 91 keep-distinct identity are different stages', {}),
21: ('interpolation chain allowed in topological order (ambPermit); 94/95/96/97/99/101/102/103/104/105/106/108/109/111/113/114/115/116/119/121/123/124/126/127/128/129/130 pair-exclusion, definition, freeze, tie and selection bans, 134 float fallback, 135 work-limit invariance, 139 curve_extreme and 140 flat-segment bans are different actions', {}),
30: ('same-Lookup subtable order may change only for disjoint Coverage (ambPermit); 240 helper-reference cancellation ban is a different action', {}),
31: ('loca short/long format may be chosen only when representable with identical semantics (ambPermit); 240 helper-reference cancellation ban is a different action', {}),
32: ('arbitrary helper version allowed only under the canonical cap, canonical values unchanged (ambPermit); 240 helper-reference cancellation ban is a different action', {}),
33: ('narrowing wide when (ppem) DELTAP expansion on many-vertex glyphs is recommended (ambShould); 220 Standalone-default ban, 222 layout invariance, 223 unlisted layout-change ban, 225/226 Lookup-order bans, 229 optimization invariance, 232/233 canonical-cap diagnostic bans and 234 Dead-function output ban are different actions', {}),
}

union = sorted({a for a, _b in mpairs})
flat = [x for v in BUCKETS.values() for x in v]
amb_union = sorted({b for _a, b in apairs})
amb_flat = [x for v in AMB_BUCKETS.values() for x in v]
check("8 thematic buckets partition the 53 must "
      "members of the main dist3560 slice and 5 "
      "thematic buckets partition the 57 clause "
      "members of the ambiguous dist3560 slice",
      len(union) == 53 and sorted(flat) == union
      and len(flat) == len(set(flat))
      and len(amb_union) == 57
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
check("main dist3560 adjudication covers slice "
      "exactly once via bucket subclusters (334 pairs, "
      "61 mustNot groups), every rationale naming all "
      "its members (named 334, omissions 0)",
      adj_ok and sum(cats.values()) == 334
      and named == 334,
      f"cats={dict(cats)} subclusters={n_sub}")
check("main dist3560 adjudication categories snapshot "
      "C 1 / D 333, confirmed contradictions 0 in "
      "this slice",
      cats == {"C": 1, "D": 333}, f"{dict(cats)}")
amb_ok, amb_cats, amb_sub, _r, amb_named = adjudicate(
    apairs, AMB_ADJ, AMB_BUCKETS, 0)
check("ambiguous dist3560 adjudication covers slice "
      "exactly once via bucket subclusters (74 pairs, "
      "12 segments), every rationale naming all its "
      "members (named 74, omissions 0)",
      amb_ok and sum(amb_cats.values()) == 74
      and amb_named == 74,
      f"cats={dict(amb_cats)} subclusters={amb_sub}")
check("ambiguous dist3560 adjudication categories "
      "snapshot C 1 / D 73, confirmed contradictions "
      "0 in this slice",
      amb_cats == {"C": 1, "D": 73}, f"{dict(amb_cats)}")

# --- header accounting -----------------------------------------
check("lean header: compiler44 dist3560 main=334 / "
      "ambiguous=74 enumerated in Lean, gated residual "
      "fully partitioned, outside UNADJUDICATED, "
      "absence NOT established, no "
      "sorry/axiom/native_decide",
      "round 44" in lean_head
      and "shareNothingDist3560CandidatePairs" in lean_head
      and "334" in lean_head and "74" in lean_head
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
       synth("mustNot", 45),
       synth("mustNot", 72)]
g = ex.share_nothing_near_analysis(cls, [])
check("synthetic dist3560 main: same-section distance "
      "35..60 share-nothing is the slice; distance 1..2 "
      "is near, distance 3..6 is mid, distance 7..20 "
      "is far720, distance 21..34 is far2134, same "
      "line is the same-line tier, distance 61+ is "
      "beyond60, other section is diff, shared surface "
      "token / mention / may side is in no tier; "
      "beyond34 = dist3560 + beyond60, beyond20 = "
      "far2134 + beyond34, farther = far720 + "
      "beyond20, far = mid + farther",
      g["main_far3560"] == [(0, 11)]
      and g["main_far2134"] == [(0, 10), (6, 11)]
      and g["main_far720"] == [(0, 9), (6, 9), (6, 10)]
      and g["main_mid"] == [(0, 3), (6, 3)]
      and g["main_near"] == [(0, 1), (0, 5), (6, 1),
                             (6, 2)]
      and g["main_same_line"] == [(0, 2), (6, 4)]
      and g["main_same_section_beyond60"] == 2
      and g["main_same_section_beyond34"] == 3
      and g["main_same_section_beyond20"] == 5
      and g["main_same_section_farther"] == 8
      and g["main_same_section_far"] == 10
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
check("synthetic dist3560 amb: opposite-modality "
      "same-section distance 35..60 is the slice; "
      "historical segment is not, ambProhib pairs "
      "against must clauses only, distance 61+ is "
      "beyond60, other section is diff",
      g["amb_far3560"] == [(0, 11)]
      and g["amb_far2134"] == [(0, 10)]
      and g["amb_far720"] == [(0, 9)]
      and g["amb_mid"] == [(0, 3)]
      and g["amb_near"] == [(0, 1), (0, 5), (2, 6)]
      and g["amb_same_line"] == [(0, 2), (2, 0)]
      and g["amb_same_section_beyond60"] == 1
      and g["amb_same_section_beyond34"] == 2
      and g["amb_same_section_beyond20"] == 3
      and g["amb_same_section_farther"] == 4
      and g["amb_same_section_far"] == 5
      and g["amb_diff_section"] == 1)

drop_ok, drop_cats, _s, _r, _n = adjudicate(
    [p for p in mpairs if p[1] != 417], ADJ, BUCKETS, 1)
drop_ok = drop_ok and sum(drop_cats.values()) == 334
bad_table = dict(ADJ)
bad_table[417] = (ADJ[417][0], {"C": [999999]})
bad_ok, _c, _s, _r, _n = adjudicate(
    mpairs, bad_table, BUCKETS, 1)
tampered = {k: list(v) for k, v in BUCKETS.items()}
tampered["selector_def"].remove(88)
buck_ok, _c, _s, _r, _n = adjudicate(
    mpairs, ADJ, tampered, 1)
amb_drop = dict(AMB_ADJ)
del amb_drop[33]
amb_drop_ok, _mc, _ms, _mr, _mn = adjudicate(
    apairs, amb_drop, AMB_BUCKETS, 0)
amb_bad = dict(AMB_ADJ)
amb_bad[33] = (AMB_ADJ[33][0], {"C": [999999]})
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
      "not absorbed; compiler44 share-nothing "
      "same-section line-distance 35..60 tier enumerated "
      "in Lean + adjudicated main 334 / amb 74, main "
      "C 1 / D 333, amb C 1 / D 73, confirmed "
      "contradictions 0 in that slice; remaining "
      "outside partition counted in the header and "
      "UNADJUDICATED; absence of contradiction "
      "unproven; no GA/freeze declaration)")
sys.exit(1 if fails else 0)
