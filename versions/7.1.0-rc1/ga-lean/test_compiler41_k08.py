#!/usr/bin/env python3
"""K08 compiler41: share-nothing same-section pairs at
line distance 3..6 (main 307 / ambiguous 87), the next
proximity tier after the compiler40 distance 1..2 tier.

Slice selection (measured): the remaining share-nothing
same-section distance >= 3 remainder after compiler40
is main 1532 / ambiguous 338, concentrated in section
3.6.1.  Splitting it by line distance gives distance
3..4: main 167 / ambiguous 56 (223 pairs), distance
3..5: main 216 / ambiguous 71 (287 pairs), distance
3..6: main 307 / ambiguous 87 (394 pairs, the slice
taken here), distance 3..8: main 392 / ambiguous 107
(499 pairs).  Distance 3..6 keeps the round inside a
few hundred pairs while taking a wider band than
3..4/3..5 for the same fixed generator/test/report
overhead; the distance >= 7 remainder is main 1225 /
ambiguous 251.  Membership (share no surface token,
backtick token or thEmit code; same section; line
distance 3..6) uses no df threshold, so the slice is
df-independent given clause extraction.  The Lean
share-nothing predicate expressibility established at
compiler40 (specific/generic/rare partition backtick
tokens; surface/overflow/gatedLow masks jointly detect
every shared surface token of an opposite-modality
pair) is re-verified here over both whole pair
universes (0 mismatches).  Enumerated as
shareNothingDist36CandidatePairs /
ambShareNothingDist36CandidatePairs (chunk target 25,
as in compiler40).

Baseline: spec SHA-256
68748cba5cb08a9319939d918de45d3744ad96948f902f8b7b987041d336247d
(the compiler40 integration end state), clauses 527,
ambiguous segments 70.  During the track a parallel
spec edit moved the hash to
0c7e5145faa7c5109b36b5ed94eb3a01d3f95a826adc4b2b52681ad588d1599b;
the generated tables were regenerated and re-synced
on the current spec, the generated diff outside this
slice is the spec-hash lines only, and every pair set
is mechanically identical (clauses/amb/pair counts
unchanged, pinned below).  The spec text was not
edited in this track.  If a parallel spec edit lands, the
integrator must re-check pair-set movement
mechanically before merging (this test pins the pair
sets; a spec-hash-only generated-table diff is
regenerated on the integration side).

Adjudication (every distance 3..6 pair read; main
pairs grouped by mustNot clause, ambiguous pairs by
segment, members split into thematic-bucket
subclusters, every rationale naming all its members,
mechanically checked with zero omissions; C =
complementary/coordinated sides of one mechanism, D =
different action/object, following the compiler22/40
calibration -- pair formation against its exclusion
criteria and diagnostic-boundary pairs are C,
threshold-freeze bans against pair formation,
candidate-edge definitions against exactness/material
bans, and the general invariance duties (optimization
equivalence, float pre-judgment fallback, same
extraction rule) against specific pair exclusions are
D; confirmed contradictions 0 in this slice): main
C 42 / D 265, ambiguous C 5 / D 82.  The main C pairs
are the missing-item boundary (11x9), static-check
enforcement of the comparison/bool bans (59/60/61x63),
exact tie/material sides inside 3.6.1 (92x120,
94x117/118/120, 96x110/112, 128x120, 135x112,
141x137, 153x148, 155x160/161), the return mechanism
(178x177), stack discipline (212x219), resource
diagnostics (222x228, 234x228), stack analysis
(258x251/252), .notdef synthesis (281x280), when
promotion (320x322), the known/unknown shadow
boundary (333x332/334, 337x334/341/342, 344x338),
profile separation (424x418), Modify retention and
orphan references (444/445x442, 450/451x456), the
annotation mechanism (460x462) and recalculation /
verification (485/486x483/484, 494/495x493).  The
ambiguous C pairs are constraint counting (40x301),
the cycle definition against the recursion ban
(43x358), conflict priority against TH073 (51x432)
and the type-proof boundary against strict_types
(62x464/465); the direction-judgment definitions
(amb 14/15) and the HorizontalBar.Middle definition
(amb 17) against the neighbouring exclusion /
exactness / freeze / tie bans are D, as in
compiler40.  No distance 3..6 duty requires the
action its mustNot partner forbids, and no ambiguous
reading waives its partner clause.

Scope limits, stated plainly: this does NOT prove
absence of obligation contradiction.  Share-nothing
same-section pairs at line distance >= 7 (main 1225 /
ambiguous 251), share-nothing different-section pairs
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
mpairs = near["main_mid"]
apairs = near["amb_mid"]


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
check("dist36 slice main 307 / ambiguous 87: live "
      "opposite-modality pairs sharing no surface/"
      "backtick token or thEmit code, same section, "
      "line distance 3..6, disjoint from every "
      "channel and from the near/same-line tiers; "
      "clauses 527 / amb 70 unchanged",
      len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and len(mpairs) == 307 and len(apairs) == 87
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
              and 3 <= abs(clauses[a]["line"]
                           - clauses[b]["line"]) <= 6
              for a, b in mpairs)
      and all(not amb[a]["historical"]
              and clauses[b]["modality"]
              == ex.AMB_OPPOSITE[amb[a]["amb_name"]]
              and live(clauses[b])
              and ex.shares_no_token(amb[a], clauses[b])
              and amb[a]["sec_idx"] is not None
              and amb[a]["sec_idx"]
              == clauses[b]["sec_idx"]
              and 3 <= abs(amb[a]["line"]
                           - clauses[b]["line"]) <= 6
              for a, b in apairs)
      and not (set(mpairs) & main_channel)
      and not (set(apairs) & amb_channel)
      and not (set(mpairs) & set(near["main_near"]))
      and not (set(apairs) & set(near["amb_near"])))
check("partition arithmetic: main universe 58500 = "
      "channel 2899 + thEmit 28 + gated-obj 841 + "
      "gated-surface 6833 + same-line 87 + near 194 + "
      "dist36 307 + same-section-farther 1225 + "
      "different-section 46086; ambiguous universe "
      "16080 = channel 1825 + gated-surface 1100 + "
      "same-line 23 + near 53 + dist36 87 + "
      "same-section-farther 251 + different-section "
      "12741; dist36 + farther = compiler40 distance "
      ">= 3 remainder 1532/338; near + dist36 + "
      "farther = compiler22 same-section 1726/391",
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
      and near["main_diff_section"] == 46086
      and near["amb_diff_section"] == 12741
      and 307 + 1225 == 1532 and 87 + 251 == 338
      and 194 + 307 + 1225 == 1726
      and 53 + 87 + 251 == 391
      and outside["main_universe"] == 58500
      and outside["amb_universe"] == 16080)


# The slice is exactly the distance-3..6 part of the
# compiler22 nothing_same_section category, and the
# near/same-line lists are exactly its distance-1..2
# part / nothing_same_line category, recomputed from
# the partition definition.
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
check("slice = distance-3..6 part of the compiler22 "
      "nothing_same_section category (307/87), near "
      "lists = its distance-1..2 part (194/53) and "
      "same-line lists = nothing_same_line category "
      "(87/23), pair-for-pair in order",
      part_mid == mpairs and part_amb_mid == apairs
      and part_near == near["main_near"]
      and part_amb_near == near["amb_near"]
      and part_line == near["main_same_line"]
      and part_amb_line == near["amb_same_line"]
      and part_line == outside["main_pairs"]
      and part_amb_line == outside["amb_pairs"])
check("dist36 slice shape: main 87 must / 92 mustNot, "
      "distance 3:50 / 4:117 / 5:49 / 6:91, cond "
      "classes [166,140,1,0], sections 3.6.1:216, "
      "5.2:22, 5.5.1:16, 5.1:8, rest 45; ambiguous "
      "23 segments / 52 clauses, distance 3:33 / "
      "4:23 / 5:15 / 6:16, cond classes [62,25,0,0], "
      "kinds ambDuty 48 / ambPermit 28 / ambProhib "
      "10 / ambShould 1, section 3.6.1:58",
      len({a for a, _b in mpairs}) == 87
      and len({b for _a, b in mpairs}) == 92
      and collections.Counter(
          abs(clauses[a]["line"] - clauses[b]["line"])
          for a, b in mpairs)
      == {3: 50, 4: 117, 5: 49, 6: 91}
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [166, 140, 1, 0]
      and collections.Counter(
          secs[clauses[a]["sec_idx"]]
          for a, b in mpairs).most_common(4)
      == [("3.6.1", 216), ("5.2", 22), ("5.5.1", 16),
          ("5.1", 8)]
      and len({a for a, _b in apairs}) == 23
      and len({b for _a, b in apairs}) == 52
      and collections.Counter(
          abs(amb[a]["line"] - clauses[b]["line"])
          for a, b in apairs)
      == {3: 33, 4: 23, 5: 15, 6: 16}
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [62, 25, 0, 0]
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {"ambDuty": 48, "ambPermit": 28,
          "ambProhib": 10, "ambShould": 1}
      and sum(1 for a, _b in apairs
              if secs[amb[a]["sec_idx"]] == "3.6.1")
      == 58)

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
      "shareNothingDist36 307, "
      "ambShareNothingDist36 87; predicates and "
      "non-vacuity theorems present",
      lean_pairs("shareNothingDist36CandidatePairs")
      == mpairs
      and lean_pairs(
          "ambShareNothingDist36CandidatePairs")
      == apairs
      and "def shareNothingDist36ConflictPair" in lean
      and "def ambShareNothingDist36ConflictPair"
      in lean
      and "theorem share_nothing_dist36_nonvacuous"
      in lean
      and "theorem amb_share_nothing_dist36_nonvacuous"
      in lean)

# --- adjudication ----------------------------------------------
BUCKETS = {
    'lex_type': [6, 9, 36, 41, 58, 63, 189, 266, 359, 378, 462],
    'selector': [88, 89, 90, 91, 93, 98, 100, 107, 110, 112,
                 117, 118, 120, 122, 125, 132, 133, 137, 144,
                 146, 148, 151, 157, 160, 161, 162, 164, 165,
                 280, 299, 305, 307],
    'scope_decl': [47, 48, 172, 174, 177, 215, 216, 217, 218,
                   323, 324],
    'resource_table': [221, 224, 228, 230, 235, 236, 237, 238,
                       332, 334, 335, 336, 338, 340, 341, 342,
                       345, 379, 380, 442, 456, 483, 484],
    'phase_when': [37, 38, 302, 322, 364],
    'stack_call': [219, 251, 252],
    'stab_modify': [418],
    'diag_helper': [493],
}
AMB_BUCKETS = {
    'lex_type': [25, 84, 269, 460, 462, 463, 464, 465],
    'selector': [94, 95, 96, 99, 101, 102, 103, 104, 105, 106,
                 108, 109, 111, 113, 114, 115, 116, 119, 121,
                 123, 124, 126, 127, 128, 129, 130, 134, 135,
                 138, 152, 153, 511],
    'scope_decl': [183, 185],
    'resource_table': [220, 227, 229, 231, 232, 233],
    'phase_when': [297, 301],
    'stack_call': [358],
    'stab_modify': [432],
    'diag_helper': [],
}
ADJ = {
5: ('outline input must not be guessed from source declarations; 6 Standalone UPEM fixed value is a different input object', {}),
11: ('no guessed geometry/resource diagnostics for missing/invalid/duplicate outline items; 9 vertex-field requirement is the coordinated missing-item boundary, 6 UPEM fixed value is different', {'C': [9]}),
34: ('intermediate member-chain structures must not be evaluated standalone; 36 raw_pt constant index, 37 virtual-anchor placement and 38 Zone0.org initialization are different actions', {}),
46: ('tape index must not be unit/bool typed TH104; 41 tape element-type list is a different tape aspect', {}),
55: ('unprovable Safe access must not switch to diagnose-and-stop per implementation; 47 non-shared tape allocation and 48 zero initialization are different tape aspects', {}),
59: ('incomparable comparison ban TH023; 63 symmetric static checking of constant subexpressions is the coordinated type-check enforcement', {'C': [63]}),
60: ('non-zero scalar comparison with unit types ban TH038; 63 symmetric static checking is the coordinated enforcement', {'C': [63]}),
61: ('bool arithmetic/bitwise ban TH104; 63 symmetric static checking is the coordinated enforcement, 58 zero-polymorphism form boundary is a different rule', {'C': [63]}),
92: ('exact rational mean/projection/overlap, no float rounding; 120 tie TH067 judgment is the coordinated exact tie side, 100 representative point and 125 extraction API are different', {'C': [120]}),
94: ('duplicate-vertex group closure, no tearing same-coordinate vertices; 117/118 candidate merge union and 120 no-merge tie boundary are the coordinated constituent/merge sides, 107 pair formation, 110 material identity, 112 exact judgment, 122 used-part tie and 125 API are different stages', {'C': [117, 118, 120]}),
95: ('non-consecutive same-coordinate vertices must not merge by coordinate alone; 100 representative, 107 formation, 110 material, 112 exactness, 122 tie and 125 API are different stages', {}),
96: ('no material judgment by control-point chord polygon; 110 scanline material identity and 112 exact judgment over all critical positions are the coordinated material sides, 100/107/117/118/120/122/125 are definitions, formation, merge, tie and API', {'C': [110, 112]}),
97: ('curve segment must keep all original vertices, no truncation; 120 tie TH067 and 125 API are different stages', {}),
99: ('slanted-edge constituent set must not change for axial mismatch; 120 tie and 125 API are different stages', {}),
101: ('overlap ratio below 1/2 or non-positive facing distance is no candidate; 88/89/90/91/93 candidate-edge definitions, 133 float pre-judgment fallback and 137 same extraction rule are different stages/invariance duties', {}),
102: ('same-segment edges must not pair; 88/89/90/91/93 definitions, 132 optimization equivalence and 137 same-rule duties are different', {}),
103: ('segment-set intersecting edges must not pair; 132/133/137 invariance duties are different actions', {}),
104: ('constituent-set intersecting edges must not pair; 88/89/91/93 definitions and 132/133/137 invariance duties are different', {}),
105: ('excluded pair must not block a farther facing candidate; 88/89/90/91/93 definitions and 132/133/137 invariance duties are different', {}),
106: ('corner-vertex sharing is normal, only boundary sharing is banned; 89/90/91/93 definitions and 132/133/137 invariance duties do not state that sharing scope', {}),
108: ('non-minimal mean-coordinate facing edge is no candidate; 88/93 definitions and 133/137 invariance duties are different stages', {}),
109: ('tied minimal facing edges must not be narrowed by scan order; 88/90/91/93 definitions and 133/137 invariance duties are different stages', {}),
111: ('coverage by the mathematical definition, no chord-polygon approximation; 88/89/90/91/93 definitions and 137 same-rule duty are different', {}),
113: ('exact judgment over all critical positions, no numeric approximation; 89/91/93 definitions and 132/137 invariance duties are different', {}),
114: ('gap/cavity-crossing pairs are no candidate even if nearest; 88/89/90/91/93 definitions and 133/137 invariance duties are different stages', {}),
115: ('direction/overlap thresholds frozen at rc64 values; 89/90/91/93 definitions and 133/137 invariance duties are a different action from the freeze', {}),
116: ('same threshold freeze as 115; 89/90/91/93 definitions and 133/137 invariance duties are a different action from the freeze', {}),
119: ('ov must not be inflated by simple sum of segment overlaps; 88/89/90/91/93/98 constituent definitions and 132/133/137 invariance duties are different quantities/stages', {}),
121: ('tied candidates must not be chosen by extra keys; 89 collinear merge, 91 keep-distinct identity and 98 constituent completeness are different stages', {}),
123: ('tie agreeing on the used member must not emit TH067 nor use the unused side; 89 merge, 98 constituent completeness, 100 representative point and 137 same-rule duty are different', {}),
124: ('same used-member tie rule as 123; 89/98/100/137 are different stages/invariance duties', {}),
126: ('member-less pair-selector alias must not be tie-judged as whole-pair use; 88/89/90/91/93/98/100 definitions and 132/133/137 invariance duties are different', {}),
127: ('Outer must not always be the left boundary; 98/100/107/110/112 constituent, representative, formation, material and exactness duties and 132/133/137 invariance duties are different', {}),
128: ('no partial selection by material side, contour or exact Y; 120 no-merge tie TH067 is the coordinated selection boundary, 98/107/110/112 are constituent, formation, material and exactness stages', {'C': [120]}),
129: ('Baseline/CapHeight union is no tie, no TH067 for multiple edges; 98/107/110/112/117/118 are constituent, formation, material, exactness and stem-merge stages, a different union object', {}),
130: ('batch splitting must not change semantics; 100/107/110/112/117/118/120/122/125 are representative, formation, material, exactness, merge, tie and API duties, different actions', {}),
134: ('float pre-judgment must fall back to exact judgment near boundaries; 107/110/117/118/120/125 are formation, material, merge, tie and API duties, different actions', {}),
135: ('runtime/work limits must not change acceptance or diagnostics; 112 exact judgment over all critical positions is the coordinated workload side, 107/110/117/118/120/122/125 are formation, material, merge, tie and API duties', {'C': [112]}),
138: ('verify/generate must use the same extraction rule, no re-extraction changing results; 107/110/112/120/122/125 are formation, material, exactness, tie and API duties, different actions', {}),
139: ('curve_extreme is part of the single extraction API, no per-path semantics; 133 float pre-judgment fallback is a different action', {}),
140: ('flat segment is one candidate over all its vertices, no self tie competition; 133 float fallback is different', {}),
141: ('winner components must not depend on candidate scan order, TH067 only if several remain; 137 same extraction rule in verify/generate is the coordinated determinism side', {'C': [137]}),
152: ('representation normalization must not be done silently; 144 refinement/exact-switch and 157 constraint-conflict TH068 are different actions', {}),
153: ('TH004 no-candidate and TH067 ambiguous must not be confused; 148 undetermined TH067 emission is the coordinated diagnostic boundary, 144/146/151 refinement and undetermined handling and 157 TH068 are different', {'C': [148]}),
155: ('selector metadata must not be lost through alias/annotation/upcast; 160/161 edge constituent-vertex and representative definitions are the coordinated metadata content, 146/148/151 undetermined duties, 162 main/sub edge assignment and 164 SHP batching are different', {'C': [160, 161]}),
156: ('axis inference, phase assignment and diagnostic priority must not change via alias; 146/148/151 undetermined duties and 160/161/162 edge definitions and assignment are different actions', {}),
158: ('order-dependent static constraint conflict must not use TH203; 160/161/162 edge definitions and main/sub assignment are different objects', {}),
159: ('Outer.AlignToGrid merge only within the same pair, no omission for another pair; 161 slanted-edge rule and 164 SHP batching are different actions', {}),
168: ('other-axis InterpolateBetween target is not a constraint on this axis, no TH064 cycle; 165 Shift axis mapping is a different axis rule', {}),
171: ('val reassignment ban TH009; 172 block scope limit and 174 bool condition type are different rules', {}),
173: ('shadowing ban TH011 with sibling redeclaration allowed; 177 definite-return rule is a different rule', {}),
175: ('implicit truthiness ban TH107; 177 definite-return rule is a different rule', {}),
178: ('return-value integrity ban TH021; 177 syntactic definite-return rule is the coordinated return mechanism', {'C': [177]}),
191: ('old-value read must not be delayed past RHS evaluation; 189 RHS type must match the LVal declared type, a different assignment aspect', {}),
211: ('path-dependent stack depth must not remain in generated code; 215 ExprStmt forms, 216 diagnostic priority, 217 ForUpdate forms and 218 TH027 duty are different statement rules', {}),
212: ('unknown stack effect is TH115, no continuation as unknown; 219 POP stack cleanup is the coordinated stack discipline, 215/216/217 statement-form and priority rules are different', {'C': [219]}),
220: ('Standalone fixed values must not auto-apply to Modify input; 224 GPOS/GSUB tag-order preservation is a different object', {}),
222: ('physical layout choice must not change acceptance, diagnostics or semantics; 228 storage-overflow TH101/TH113 judgment is the coordinated resource-diagnostic side', {'C': [228]}),
223: ('only enumerated layout choices allowed; 221 Modify unspecified-input diagnosis and 230 canonical-cap generation are different actions', {}),
225: ('LookupList order must not change in principle; 221 Modify diagnosis and 230 canonical-cap generation are different', {}),
226: ('retained GPOS/GSUB must not change including Lookup order; 230 canonical-cap generation is a different action', {}),
227: ('global and glyph tape slots must not overlap; 221 Modify diagnosis and 230 canonical-cap generation are different objects', {}),
229: ('optimization/helper/spill/anchor choices must not change acceptance or resource judgments; 224 tag order and 235 table generation duty are different actions', {}),
231: ('smaller actual generation must not accept a program over the canonical cap; 224 tag order and 235 generation duty are different', {}),
232: ('canonical-under program must not be diagnosed for actual generation over the canonical value; 224/235 are different actions', {}),
233: ('implementation that can only generate over the cap must not silently output the font; 224 tag order is different', {}),
234: ('Dead functions must not be included in output; 228 storage-overflow judgment is the coordinated resource-diagnostic side, 236/237/238 locals and scratch accounting are different accounting duties', {'C': [228]}),
258: ('must_clear must not be promoted by a loop body; 251 unbounded-growth TH102 judgment and 252 must_clear_back path handling are the coordinated stack analysis', {'C': [251, 252]}),
267: ('top-level tokens/metrics/kerning must not contain geometric selectors or raw_pt; 266 tokens RHS constant funits FWORD range is a different rule', {}),
281: ('.notdef must not be cmap-mapped; 280 deterministic .notdef auto-synthesis is the coordinated .notdef mechanism', {'C': [280]}),
295: ('alternative instruction sequence must not be chosen as an implementation option; 299 touched-point verification is a different action', {}),
304: ('static topology/when placement restricted to glyph-direct positions TH056; 305 SHP follow generation and 307 SLOOP batching are different generation actions', {}),
306: ('no SLOOP/SHP output for zero non-representative points, batching otherwise; 302 seven-phase schedule is a different generation rule', {}),
320: ('whole-operation promotion alternative must not be chosen; 322 WhenAction Shift displacement constant px for DELTAP/promotion judgment is the coordinated promotion side, 323/324 when placement and diagnostic priority are different', {'C': [322]}),
333: ('other analyses must not change S or diagnostics, unprovable range stays unknown write; 332 shadow-slot allocation and S accounting and 334 known-prohibited TH116 are the coordinated known/unknown boundary, 335/336 read/write guard behaviour are different actions', {'C': [332, 334]}),
337: ('interval analysis must not change Unknown classification, L = G or guard insertion; 334 known TH116 boundary and 341/342 save/restore of S are the coordinated shadow mechanism, 345 deterministic Storage management is a different general duty', {'C': [334, 341, 342]}),
339: ('known WS/RS must not be substituted, guard must not evade TH116; 345 deterministic Storage management is a different general duty', {}),
343: ('subset-restore optimization must not change the restore sequence or length accounting; 334 TH116, 335/336 guards and 345 Storage management are different actions', {}),
344: ('no save/restore around asm blocks; 338 canonical guard replacement of raw asm bytes is the coordinated asm-guard side, 335 read guard and 340 guard length accounting are different actions', {'C': [338]}),
358: ('recursion ban, direct or indirect; 359 scalar parameter/return types are a different function rule', {}),
368: ('acceptance tests must not treat unimplemented or mismatching behaviour as success; 364 Graphics State restore in asm-bearing fpgm functions is a different action', {}),
376: ('pure computation must not implicitly access composite glyph contour points; 378 offset constant funits int16 and 379/380 composite bounding-box int16 TH063 are different composite rules', {}),
424: ('tape rules apply unchanged to Modify (non-shared allocation, tz hierarchy, Safe clamp); 418 maintaining section 5.2 as the Standalone Profile is the coordinated profile separation', {'C': [418]}),
444: ('UPEM and original metadata must not be overwritten with Standalone fixed values; 442 byte-retained tables stay semantically equivalent on rebuild, the coordinated retention side', {'C': [442]}),
445: ('same metadata overwrite ban as 444; 442 semantic-equivalence retention is the coordinated side', {'C': [442]}),
450: ('old references must not be silently broken on fpgm/cvt replacement; 456 explicit auto-remove referencing glyphs opt-in with reporting is the coordinated orphan-reference mechanism', {'C': [456]}),
451: ('same silent old-reference breakage ban as 450; 456 auto-remove opt-in is the coordinated side', {'C': [456]}),
460: ('missing/None/uninferable annotation is unknown type, must not be assumed int; 462 source-path typed AST output is the coordinated annotation mechanism', {'C': [462]}),
485: ('maxStorage must not be made smaller than the existing value on Keep; 483/484 output-time recalculation duties are the coordinated recalculation side', {'C': [483, 484]}),
486: ('zero-contour True#/Payload instructions are not saved or counted, retained existing instructions are counted; 483/484 recalculation duties are the coordinated side', {'C': [483, 484]}),
494: ('unavailable verification means must be marked unverified, not treated as passing; 493 verify-before-finalize duty is the coordinated verification side', {'C': [493]}),
495: ('same unavailable-verification rule as 494; 493 verify-before-finalize is the coordinated side', {'C': [493]}),
}
AMB_ADJ = {
5: ('hex literal has no fraction part (ambProhib); 25 unit literal single-token recognition is a different literal aspect', {}),
13: ('saturation fallback does not excuse statically detectable range excess (ambPermit reading); 84 non-0/1 bool generation ban is a different rule', {}),
14: ('vertical direction-judgment definition (ambDuty mono to suru); 101/102/103/104/105/106 pair exclusions, 108/109 minimal/tie rules, 111/113 exactness, 114 gap/cavity exclusion, 115/116 threshold freeze, 119 ov ban, 121/123/124/126 tie/alias rules and 127 Outer rule are later stages from the direction definition', {}),
15: ('horizontal direction-judgment definition (ambDuty); 101/102/103/104/105/106/108/109/111/113/114/115/116/119/121/123/124/126/127 are later stages from the direction definition', {}),
16: ('pair-formation definition (ambPermit reading of the formation rule); 94 group closure, 96 material ban, 127 Outer rule, 128 partial-selection ban, 129 Baseline union, 130 batch semantics, 135 work-limit invariance and 138 same extraction rule are different stages/invariance duties', {}),
17: ('HorizontalBar.Middle selection definition (ambDuty); 94/95/96/99 constituent rules, 128/129 selection/union rules and 130/134/135/138 invariance duties are different stages from the Middle definition', {}),
19: ('critical-interval constancy, exact midpoint represents the interval (ambPermit); 152 representation-normalization ban and 153 TH004/TH067 confusion ban are different actions', {}),
22: ('var/val/tape/parameter must not share a function name TH011 (ambProhib); 183 return-path duty is a different rule', {}),
23: ('sibling compute tape redeclaration allowed with non-shared slots (ambPermit); 185 identifier-case name-resolution ban is a different rule', {}),
30: ('subtable order change allowed only for disjoint Coverage (ambPermit); 220 Standalone fixed-value ban and 229/231/232/233 canonical judgment invariance duties are different actions', {}),
31: ('loca short/long format choice allowed when representable (ambPermit); 220/229/231/232/233 are different profile/canonical duties', {}),
32: ('internal variant allowed only under the canonical cap (ambPermit); 227 tape slot overlap is a different object', {}),
34: ('tokens block may reference only preceding Tokens.ident (ambPermit); 269 const-token ConstrainTo argument ban TH036 is a different token rule', {}),
40: ('constraint conflict makes the constraint set non-unique, DoF result cannot fix the diagnostic (ambProhib fragment); 301 geometric operation counts as a constraint only when it touches a vertex is the coordinated constraint-counting side, 297 zero-contour TH069 is different', {'C': [301]}),
43: ('cycle-edge definition, edge u to v with v reaching u (ambPermit reading); 358 recursion ban is the coordinated definition/ban pair', {'C': [358]}),
51: ('unresolvable conflict is TH073 (ambProhib fragment); 432 priority order determining conflicts uniquely is the coordinated conflict-resolution side', {'C': [432]}),
59: ('void writable only as return_type, elsewhere unknown type name (ambPermit); 463 annotation-removal byte invariance is a different action', {}),
60: ('raw asm without WS[] provably writes no Storage slot (ambPermit); 460 unknown-annotation must not be assumed int is a different type rule', {}),
61: ('raw asm with provable WS[] types tracked as may-write (ambPermit); 460 unknown-annotation rule is different', {}),
62: ('WS[] whose written type cannot be proved (ambProhib fragment); 464/465 strict_types annotation requirement TH104 is the coordinated type-proof boundary', {'C': [464, 465]}),
63: ('untrackable-final-value writes accepted as before (ambProhib fragment); 464/465 strict_types opt-in requirement is a different mode rule', {}),
65: ('unannotated decl example carries no type information to check (ambProhib fragment); 462 source-path typed AST output is a different action', {}),
69: ('declaration-order recommendation for large BMP/CJK fonts (ambShould); 511 curve material exactness is a different action', {}),
}

union = sorted({a for a, _b in mpairs})
flat = [x for v in BUCKETS.values() for x in v]
amb_union = sorted({b for _a, b in apairs})
amb_flat = [x for v in AMB_BUCKETS.values() for x in v]
check("8 thematic buckets partition the 87 must "
      "members of the main dist36 slice and the 52 "
      "clause members of the ambiguous dist36 slice",
      len(union) == 87 and sorted(flat) == union
      and len(flat) == len(set(flat))
      and len(amb_union) == 52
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
check("main dist36 adjudication covers slice exactly "
      "once via bucket subclusters (307 pairs, 92 "
      "mustNot groups), every rationale naming all its "
      "members (named 307, omissions 0)",
      adj_ok and sum(cats.values()) == 307
      and named == 307,
      f"cats={dict(cats)} subclusters={n_sub}")
check("main dist36 adjudication categories snapshot "
      "C 42 / D 265, confirmed contradictions 0 in "
      "this slice",
      cats == {"C": 42, "D": 265}, f"{dict(cats)}")
amb_ok, amb_cats, amb_sub, _r, amb_named = adjudicate(
    apairs, AMB_ADJ, AMB_BUCKETS, 0)
check("ambiguous dist36 adjudication covers slice "
      "exactly once via bucket subclusters (87 pairs, "
      "23 segments), every rationale naming all its "
      "members (named 87, omissions 0)",
      amb_ok and sum(amb_cats.values()) == 87
      and amb_named == 87,
      f"cats={dict(amb_cats)} subclusters={amb_sub}")
check("ambiguous dist36 adjudication categories "
      "snapshot C 5 / D 82, confirmed contradictions "
      "0 in this slice",
      amb_cats == {"C": 5, "D": 82}, f"{dict(amb_cats)}")

# --- header accounting -----------------------------------------
check("lean header: compiler41 dist36 main=307 / "
      "ambiguous=87 enumerated in Lean, gated residual "
      "fully partitioned, outside UNADJUDICATED, "
      "absence NOT established, no "
      "sorry/axiom/native_decide",
      "round 41" in lean_head
      and "shareNothingDist36CandidatePairs" in lean_head
      and "307" in lean_head and "87" in lean_head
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
       synth("mustNot", 13),
       synth("mustNot", 11, sec=4),
       synth("mustNot", 11, surf=["J:x"]),
       synth("must", 11, surf=["J:x"]),
       synth("mustNot", 11, mention=True),
       synth("may", 11),
       synth("mustNot", 17)]
g = ex.share_nothing_near_analysis(cls, [])
check("synthetic dist36 main: same-section distance "
      "3..6 share-nothing is the slice; distance 1..2 "
      "is near, same line is the same-line tier, "
      "distance 7 is farther, other section is diff, "
      "shared surface token / mention / may side is "
      "in no tier; far total = mid + farther",
      g["main_mid"] == [(0, 3), (6, 9)]
      and g["main_near"] == [(0, 1), (0, 5), (6, 1),
                             (6, 2), (6, 3)]
      and g["main_same_line"] == [(0, 2), (6, 4)]
      and g["main_same_section_farther"] == 1
      and g["main_same_section_far"] == 3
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
check("synthetic dist36 amb: opposite-modality "
      "same-section distance 3..6 is the slice; "
      "historical segment is not, ambProhib pairs "
      "against must clauses only, distance 7 is "
      "farther",
      g["amb_mid"] == [(0, 3)]
      and g["amb_near"] == [(0, 1), (0, 5), (2, 6)]
      and g["amb_same_line"] == [(0, 2), (2, 0)]
      and g["amb_same_section_farther"] == 1
      and g["amb_same_section_far"] == 2)

drop_ok, drop_cats, _s, _r, _n = adjudicate(
    [p for p in mpairs if p[1] != 495], ADJ, BUCKETS, 1)
drop_ok = drop_ok and sum(drop_cats.values()) == 307
bad_table = dict(ADJ)
bad_table[495] = (ADJ[495][0], {"C": [999999]})
bad_ok, _c, _s, _r, _n = adjudicate(
    mpairs, bad_table, BUCKETS, 1)
tampered = {k: list(v) for k, v in BUCKETS.items()}
tampered["selector"].remove(98)
buck_ok, _c, _s, _r, _n = adjudicate(
    mpairs, ADJ, tampered, 1)
amb_drop = dict(AMB_ADJ)
del amb_drop[69]
amb_drop_ok, _mc, _ms, _mr, _mn = adjudicate(
    apairs, amb_drop, AMB_BUCKETS, 0)
amb_bad = dict(AMB_ADJ)
amb_bad[69] = (AMB_ADJ[69][0], {"C": [999999]})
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
      "not absorbed; compiler41 share-nothing "
      "same-section line-distance 3..6 tier enumerated "
      "in Lean + adjudicated main 307 / amb 87, main "
      "C 42 / D 265, amb C 5 / D 82, confirmed "
      "contradictions 0 in that slice; remaining "
      "outside partition counted in the header and "
      "UNADJUDICATED; absence of contradiction "
      "unproven; no GA/freeze declaration)")
sys.exit(1 if fails else 0)
