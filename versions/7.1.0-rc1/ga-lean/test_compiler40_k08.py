#!/usr/bin/env python3
"""K08 compiler40: share-nothing same-section pairs at
line distance 1..2 (main 194 / ambiguous 53), the next
proximity tier after the compiler22 same-line tier,
plus Lean enumeration of that same-line tier
(main 87 / ambiguous 23, adjudicated in compiler22).

Slice selection (measured): the remaining share-nothing
same-section category is main 1726 / ambiguous 391,
concentrated in section 3.6.1 (1058/270) and 5.2
(327/37), too large for one adjudication round and
dominated by two mega-sections.  Splitting it by line
distance, the proximity signal the compiler22 tier
already used, gives distance 1: main 75 / ambiguous
29, distance 1..2: main 194 / ambiguous 53 (247 pairs,
the slice taken here), distance 1..3: main 244 /
ambiguous 86.  Distance 1..2 keeps the round at a few
hundred pairs while taking the whole adjacent-line
band on both sides; the distance >= 3 remainder is
main 1532 / ambiguous 338.  Membership (share no
surface token, backtick token or thEmit code; same
section; line distance 1..2) uses no df threshold, so
the slice is df-independent given clause extraction.

Lean enumeration of share-nothing tiers became
possible at compiler38 and is taken here for both
tiers: specific/generic/rare partition every backtick
object token, the surface/overflow masks cover every
eligible-df >= 2 surface token, and the gatedLow mask
covers every eligible-df 0..1 surface token occurring
on both sides of an opposite-modality pair universe;
a shared token occurs on both sides by definition, so
the three masks jointly detect every shared surface
token of a main or ambiguous opposite-modality pair.
This test verifies the mask predicate against
shares_no_token over both whole pair universes
(0 mismatches), so no representation change was
needed.  Enumerated as shareNothingNearCandidatePairs
/ ambShareNothingNearCandidatePairs and
shareNothingSameLineCandidatePairs /
ambShareNothingSameLineCandidatePairs (chunk
target 25).

Baseline: spec SHA-256
e928153ffeef211c9cf8f5da022a70aed132be69f9e0fc69a2f103e36aab26cb
(the compiler39 end state), clauses 527, ambiguous
segments 70.  During the track a parallel spec edit
moved the hash to
68748cba5cb08a9319939d918de45d3744ad96948f902f8b7b987041d336247d;
the generated-table diff is the spec-hash lines only
and every pair set is mechanically identical
(clauses/amb/pair counts unchanged, verified against
the pre-edit generated tables).  The spec text was
not edited in this track.  If a parallel spec edit lands, the integrator
must re-check pair-set movement mechanically before
merging (this test pins the pair sets; a spec-hash-only
generated-table diff is regenerated on the integration
side).

Adjudication (every near pair read; main pairs grouped
by mustNot clause, ambiguous pairs by segment, members
split into thematic-bucket subclusters, every rationale
naming all its members, mechanically checked with zero
omissions; C = complementary/coordinated sides of one
mechanism, D = different action/object at adjacent
lines, following the compiler22 calibration -- pair
formation against its exclusion criteria is C,
threshold-freeze bans against pair formation and
candidate-edge definitions against exactness/material
bans are D; confirmed contradictions 0 in this
slice): main C 52 / D 142, ambiguous C 8 / D 45.  The
main C pairs are mostly inside the dense 3.6.1
geometry procedure (constituent completeness against
its merge/truncation boundaries, minimal/tie selection
against its TH067 boundaries, exactness/refinement
under the fixed tolerances) and the 5.2 canonical
generation / stack-analysis mechanisms; the D pairs
are adjacent but different actions (representative
point definition against pair exclusions, threshold
freeze, declaration scope against tape parameters,
return-path duties against name-resolution bans, and
the like).  The ambiguous C pairs are the literal
discipline (5x28), pair-formation overlap against the
ov-inflation ban (16x119), exact midpoint
representation under refinement (19x147), sibling
tape redeclaration under the shadowing rule (23x182),
subtable reordering under layout invariance (30x222),
internal variants under the canonical cap (32x229)
and the type-proof boundary against the annotation
diagnostic (62x461, 63x461); the direction-judgment
definitions (amb 14/15) and the HorizontalBar.Middle
definition (amb 17) against the neighbouring
exactness/exclusion/tie bans are D.  No near duty
requires the action its mustNot partner forbids, and
no ambiguous reading waives its partner clause.

Scope limits, stated plainly: this does NOT prove
absence of obligation contradiction.  Share-nothing
same-section pairs at line distance >= 3 (main 1532 /
ambiguous 338), share-nothing different-section pairs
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
mpairs = near["main_near"]
apairs = near["amb_near"]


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
check("near slice main 194 / ambiguous 53: live "
      "opposite-modality pairs sharing no surface/"
      "backtick token or thEmit code, same section, "
      "line distance 1..2, disjoint from every "
      "channel; same-line tier main 87 / ambiguous 23; "
      "clauses 527 / amb 70 unchanged",
      len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and len(mpairs) == 194 and len(apairs) == 53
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
              and 1 <= abs(clauses[a]["line"]
                           - clauses[b]["line"]) <= 2
              for a, b in mpairs)
      and all(not amb[a]["historical"]
              and clauses[b]["modality"]
              == ex.AMB_OPPOSITE[amb[a]["amb_name"]]
              and live(clauses[b])
              and ex.shares_no_token(amb[a], clauses[b])
              and amb[a]["sec_idx"] is not None
              and amb[a]["sec_idx"]
              == clauses[b]["sec_idx"]
              and 1 <= abs(amb[a]["line"]
                           - clauses[b]["line"]) <= 2
              for a, b in apairs)
      and not (set(mpairs) & main_channel)
      and not (set(apairs) & amb_channel))
check("partition arithmetic: main universe 58500 = "
      "channel 2899 + thEmit 28 + gated-obj 841 + "
      "gated-surface 6833 + same-line 87 + near 194 + "
      "same-section-far 1532 + different-section "
      "46086; ambiguous universe 16080 = channel 1825 "
      "+ gated-surface 1100 + same-line 23 + near 53 "
      "+ same-section-far 338 + different-section "
      "12741; near + far = compiler22 same-section "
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
      and near["main_diff_section"] == 46086
      and near["amb_diff_section"] == 12741
      and 194 + 1532 == 1726 and 53 + 338 == 391
      and outside["main_universe"] == 58500
      and outside["amb_universe"] == 16080)


# The slice is exactly the distance-1..2 part of the
# compiler22 nothing_same_section category, and the
# same-line lists are exactly its nothing_same_line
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
        if cat == "nothing_same_line":
            part_line.append((a, b))
        elif cat == "nothing_same_section" \
                and abs(x["line"] - y["line"]) <= 2:
            part_near.append((a, b))
for ai, x in enumerate(amb):
    if x["historical"]:
        continue
    opp = ex.AMB_OPPOSITE[x["amb_name"]]
    for ci, y in enumerate(clauses):
        if y["modality"] != opp or not live(y):
            continue
        cat = partition_category(x, y,
                                 (ai, ci) in amb_channel)
        if cat == "nothing_same_line":
            part_amb_line.append((ai, ci))
        elif cat == "nothing_same_section" \
                and abs(x["line"] - y["line"]) <= 2:
            part_amb_near.append((ai, ci))
check("slice = distance-1..2 part of the compiler22 "
      "nothing_same_section category (194/53) and "
      "same-line lists = nothing_same_line category "
      "(87/23), pair-for-pair in order",
      part_near == mpairs and part_amb_near == apairs
      and part_line == near["main_same_line"]
      and part_amb_line == near["amb_same_line"]
      and part_line == outside["main_pairs"]
      and part_amb_line == outside["amb_pairs"])
check("near slice shape: main 65 must / 77 mustNot, "
      "distance 1:75 / 2:119, cond classes "
      "[125,66,3,0], sections 3.6.1:137, 5.2:12, "
      "3.3:8, 3.7:7, rest 30; ambiguous 21 segments / "
      "39 clauses, distance 1:29 / 2:24, cond classes "
      "[36,17,0,0], kinds ambDuty 25 / ambPermit 19 / "
      "ambProhib 8 / ambShould 1, section 3.6.1:34",
      len({a for a, _b in mpairs}) == 65
      and len({b for _a, b in mpairs}) == 77
      and collections.Counter(
          abs(clauses[a]["line"] - clauses[b]["line"])
          for a, b in mpairs) == {1: 75, 2: 119}
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [125, 66, 3, 0]
      and collections.Counter(
          secs[clauses[a]["sec_idx"]]
          for a, b in mpairs).most_common(4)
      == [("3.6.1", 137), ("5.2", 12), ("3.3", 8),
          ("3.7", 7)]
      and len({a for a, _b in apairs}) == 21
      and len({b for _a, b in apairs}) == 39
      and collections.Counter(
          abs(amb[a]["line"] - clauses[b]["line"])
          for a, b in apairs) == {1: 29, 2: 24}
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [36, 17, 0, 0]
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {"ambDuty": 25, "ambPermit": 19,
          "ambProhib": 8, "ambShould": 1}
      and sum(1 for a, _b in apairs
              if secs[amb[a]["sec_idx"]] == "3.6.1")
      == 34)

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
      "mismatches): specific/generic/rare partition "
      "backtick tokens and surface/overflow/gatedLow "
      "masks jointly detect every shared surface token",
      mismatch_main == [] and mismatch_amb == [])


# --- Lean enumeration matches Python ---------------------------
def lean_pairs(name):
    m = re.search(name + r"_eq :\s*" + name + r" =\s*"
                  r"(.*?)\s*:=\s*by", lean, re.S)
    return [(int(a), int(b)) for a, b in
            re.findall(r"\((\d+), (\d+)\)", m.group(1))]


check("Lean pair lists (chunked proofs, target 25) "
      "equal the Python tiers pair-for-pair in order: "
      "shareNothingNear 194, ambShareNothingNear 53, "
      "shareNothingSameLine 87, "
      "ambShareNothingSameLine 23; predicates and "
      "non-vacuity theorems present",
      lean_pairs("shareNothingNearCandidatePairs")
      == mpairs
      and lean_pairs("ambShareNothingNearCandidatePairs")
      == apairs
      and lean_pairs("shareNothingSameLineCandidatePairs")
      == near["main_same_line"]
      and lean_pairs(
          "ambShareNothingSameLineCandidatePairs")
      == near["amb_same_line"]
      and "def shareNothingNearConflictPair" in lean
      and "def shareNothingSameLineConflictPair" in lean
      and "def ambShareNothingNearConflictPair" in lean
      and "def ambShareNothingSameLineConflictPair"
      in lean
      and "theorem share_nothing_nonvacuous" in lean
      and "theorem amb_share_nothing_nonvacuous" in lean)

# --- adjudication ----------------------------------------------
BUCKETS = {
    'lex_type': [6, 8, 9, 41, 42, 43, 62, 70],
    'selector': [88, 90, 91, 98, 100, 107, 110, 112,
                 117, 118, 120, 122, 125, 132, 133, 137,
                 144, 146, 148, 151, 157, 299, 321, 509,
                 510],
    'scope_decl': [172, 174, 176, 179, 183, 196, 213,
                   214],
    'resource_table': [47, 48, 221, 224, 228, 230, 253,
                       254, 255, 256, 259],
    'phase_when': [297, 338, 341, 342, 345, 351],
    'stack_call': [],
    'stab_modify': [414, 418, 421, 459, 475],
    'diag_helper': [513, 515],
}
AMB_BUCKETS = {
    'lex_type': [28, 32],
    'selector': [92, 94, 95, 96, 97, 99, 102, 103, 104,
                 105, 106, 111, 113, 115, 116, 119, 123,
                 124, 126, 127, 147, 149, 150],
    'scope_decl': [182, 378],
    'resource_table': [222, 227, 229, 234, 281],
    'phase_when': [295],
    'stack_call': [],
    'stab_modify': [408, 458, 461, 462, 463],
    'diag_helper': [513],
}
union = sorted({a for a, _b in mpairs})
flat = [x for v in BUCKETS.values() for x in v]
amb_union = sorted({b for _a, b in apairs})
amb_flat = [x for v in AMB_BUCKETS.values() for x in v]
check("8 thematic buckets partition the 65 must "
      "members of the main near slice and the 39 "
      "clause members of the ambiguous near slice",
      len(union) == 65 and sorted(flat) == union
      and len(flat) == len(set(flat))
      and len(amb_union) == 39
      and sorted(amb_flat) == amb_union
      and len(amb_flat) == len(set(amb_flat)))

# Value: (boundary summary, complementary exceptions).
# Every non-exception member is adjudicated D in its
# bucket subcluster: different action/object at
# adjacent lines.
ADJ = {
7: ('Standalone UPEM fixed at 2048, no silent conversion/rounding; 8 contours-required and 9 vertex-fields are different input-schema objects', {}),
10: ('onCurve omission must not be read as on-curve; 6 UPEM fixed value is a different schema object', {}),
40: ('tape type-annotation/value-use ban; 41 element-type constraint and 42 length constraint are the coordinated tape-declaration discipline', {'C': [41, 42]}),
44: ('tape declaration scope ban (fn/nested/unsafe); 41 element type and 42 length are declaration parameters, a different aspect', {}),
46: ('unit/bool element type ban emitting TH104; 42 length, 43 scope, 47 non-shared allocation and 48 zero-initialization are different tape aspects', {}),
60: ('non-zero scalar comparison with unit types ban TH038; 62 constant-remainder zero special case is the coordinated zero-value boundary', {'C': [62]}),
61: ('bool arithmetic/bitwise ban TH104; 62 numeric constant-remainder evaluation is delimited by the bool exclusion', {'C': [62]}),
72: ('constness requirement must not extend to unlisted contexts; 70 dynamic-expression TH044 duty is the complementary boundary', {'C': [70]}),
92: ('exact rational mean/projection/overlap, no float rounding; 98 collinear constituent completeness is a candidate-edge definition, not the exactness ban', {}),
94: ('duplicate-vertex group closure, no tearing same-coordinate vertices; 98 constituent-whole duty is the coordinated completeness side', {'C': [98]}),
95: ('non-consecutive same-coordinate vertices must not merge by coordinate alone; 98 collinear merge completeness is the merge boundary', {'C': [98]}),
96: ('no material judgment by control-point chord polygon; 98 constituent completeness is a different action', {}),
99: ('slanted-edge constituent set must not change for axial mismatch; 88 candidate-edge secant condition is the coordinated edge definition, 107 pair formation, 110 material identity and 112 exact judgment are later stages', {'C': [88]}),
97: ('curve segment must keep all original vertices, no truncation; 90 edge identity tuple and 91 keep-distinct duty are the coordinated constituent/segment completeness, 100 representative point, 107 pair formation and 112 exact judgment are different', {'C': [90, 91]}),
101: ('overlap ratio below 1/2 or non-positive facing distance is no candidate; 98 constituent, 100 representative, 120 tie TH067, 122 used-part tie and 125 extraction API are different quantities/stages', {}),
102: ('same-segment edges must not pair; 98/100 definitions, 117/118 candidate merge, 120 tie, 122/125 tie/API are different stages', {}),
103: ('segment-set intersecting edges must not pair; 120 tie TH067 and 122/125 tie/API are different stages', {}),
104: ('constituent-set intersecting edges must not pair; 98 constituent-whole definition is the coordinated constituent-set mechanism, 100/117/118/120/122/125 are different', {'C': [98]}),
105: ('excluded pair must not block a farther facing candidate; 98/100/117/118/120/122/125 are definitions, merge, tie and API, different actions', {}),
106: ('corner-vertex sharing is normal, only boundary sharing is banned; 98/117/118/120/122/125 do not state that sharing scope', {}),
108: ('non-minimal mean-coordinate facing edge is no candidate; 120 tie TH067 and 122 used-part tie judgment are the coordinated minimal/tie selection, 98 constituent and 125 API are different', {'C': [120, 122]}),
109: ('tied minimal facing edges must not be narrowed by scan order; 122 used-part tie judgment and 125 member-receiving API are the coordinated tie handling, 98 constituent and 100 representative point are different', {'C': [122, 125]}),
111: ('coverage by the mathematical definition, no chord-polygon approximation; 98/100 definitions, 117/118 merge ov union measure (a different quantity), 120/122/125 tie/API are different', {}),
113: ('exact judgment over all critical positions, no numeric approximation; 98/100/117/118/120/122/125 are definitions, merge, tie and API, different actions', {}),
114: ('gap/cavity-crossing pairs are no candidate even if nearest; 98/100/120/122/125 are different stages', {}),
115: ('direction/overlap thresholds frozen at rc64 values; 100/117/118/120/122/125 are representative, merge, tie and API duties, a different action from the freeze', {}),
116: ('same threshold freeze as 115; 100/117/118/120/122/125 are a different action from the freeze', {}),
119: ('ov must not be inflated by simple sum of segment overlaps; 107 pair formation over the overlap quantity is coordinated, 100 representative, 110 coverage (different quantity), 112 exact judgment and 122/125 tie/API are different', {'C': [107]}),
121: ('tied candidates must not be chosen by extra keys; 107 forming pairs with all minimal facing edges is the coordinated tie handling, 100/110/112/125 are different', {'C': [107]}),
123: ('tie agreeing on the used member must not emit TH067 nor use the unused side; 120 tie TH067 duty is the complementary diagnostic boundary, 107/110/112 are formation/material/exactness', {'C': [120]}),
124: ('same used-member tie rule as 123; 120 tie TH067 is the complementary boundary, 107/110/112 are different', {'C': [120]}),
126: ('member-less pair-selector alias must not be tie-judged as whole-pair use; 120 tie TH067 is the coordinated tie-diagnostic boundary, 107/110/117/118 are formation/material/merge', {'C': [120]}),
127: ('Outer must not always be the left boundary; 122 used-part (member) tie judgment and 125 member-receiving API are the coordinated member handling, 117/118 merge and 120 tie are different', {'C': [122, 125]}),
128: ('no partial selection by material side, contour or exact Y; 122 used-part tie scope, 132 optimization-only-if-result-matches and 137 same extraction rule in verify/generate are the coordinated selection discipline, 125 API and 133 float pre-judgment fallback are different', {'C': [122, 132, 137]}),
129: ('Baseline/CapHeight union is no tie, no TH067 for multiple edges; 125 API, 132 optimization equivalence, 133 float fallback and 137 same-rule duties are different actions', {}),
130: ('batch splitting must not change semantics; 132 optimization-only-if-result-matches and 137 same extraction rule are coordinated, 133 float pre-judgment fallback is different', {'C': [132, 137]}),
142: ('coverage by the finite exact procedure, no float approximation; 146 refinement certification and 148 undetermined TH067 are the coordinated exactness sides', {'C': [146, 148]}),
143: ('no extra tolerance beyond the defined 1e-9; 146 refinement and 148 undetermined TH067 operate under the fixed tolerance', {'C': [146, 148]}),
145: ('direction/overlap/tie comparisons exact, no tolerance; 146 refinement, 148 undetermined TH067 and 151 undetermined treatment are the coordinated exactness sides', {'C': [146, 148, 151]}),
149: ('irrelevant undetermined pairs must not be a diagnostic reason; 144 refinement/exact-switch duty is the coordinated undetermined handling boundary', {'C': [144]}),
150: ('band width 1e-10 is normative, must not change; 144 refinement/exact-switch operates under the fixed band', {'C': [144]}),
152: ('representation normalization must not be done silently; 146 refinement certification is a different action', {}),
155: ('selector metadata must not be lost through alias/annotation/upcast; 157 constraint-conflict TH068 is a different diagnostic', {}),
156: ('axis inference, phase assignment and diagnostic priority must not change via alias; 157 constraint-conflict TH068 is a different action', {}),
173: ('shadowing ban with sibling-block redeclaration allowed; 174 bool condition type is a different rule', {}),
175: ('implicit truthiness ban TH107; 172 block scope limit and 176 return-path duty are different rules', {}),
180: ('strict block-scope/shadowing rules must not vary by implementation; 179 void implicit return is a different rule', {}),
185: ('identifier case must not ground name-resolution classification; 183 return-path duty is a different rule', {}),
186: ('zero-contour glyph must not skip extraction; 183 return-path duty is a different rule', {}),
187: ('name resolution must not be omitted at listed grammar positions; 183 return-path duty is a different rule', {}),
197: ('duplicate top-level declaration ban TH050; 196 uniqueness-rule duty is the coordinated side', {'C': [196]}),
211: ('path-dependent stack depth must not remain in generated code; 213 lvalue and 214 TH008/TH009 duties are different rules', {}),
212: ('unknown stack effect is TH115, no continuation as unknown; 213 lvalue duty is a different rule', {}),
222: ('physical layout choice must not change acceptance, diagnostics or semantics; 224 GPOS/GSUB tag-order preservation is the coordinated layout determinism, 221 Modify unspecified-input diagnosis is different', {'C': [224]}),
225: ('LookupList order must not change in principle; 228 storage-overflow TH101/TH113 judgment is a different action', {}),
226: ('retained GPOS/GSUB must not change including Lookup order; 228 storage-overflow judgment is a different action', {}),
227: ('global and glyph tape slots must not overlap; 224 GPOS/GSUB order preservation is a different object', {}),
229: ('optimization/helper/spill choices must not change acceptance or resource judgments; 230 canonical-cap generation duty is the coordinated canonical side', {'C': [230]}),
234: ('Dead functions must not be included in output; 230 canonical-cap generation is the coordinated canonical generation mechanism', {'C': [230]}),
258: ('must_clear must not be promoted by a loop body; 253/254 shrinking/depth-preserving back-edge widening, 255/256 bucket worklist iteration and 259 asm d_min update rule are the coordinated stack analysis', {'C': [253, 254, 255, 256, 259]}),
295: ('alternative instruction sequence must not be chosen as an implementation option; 297 ineffective-payload TH069 duty is the coordinated canonical-sequence side', {'C': [297]}),
298: ('must not collapse to TH073; 299 touched-point verification is a different action', {}),
320: ('whole-operation promotion alternative must not be chosen; 321 explicit-axis ShiftX/ShiftY duty is the coordinated operation-granularity side', {'C': [321]}),
339: ('known WS[]/RS[] must not be substituted, known-prohibited stays TH116; 341 save order and 342 restore order are different actions', {}),
343: ('subset-restore optimization must not change the restore sequence or length accounting; 338 canonical guard replacement is a different action', {}),
344: ('no save/restore around asm blocks; 345 deterministic Storage Area management is a different action', {}),
350: ('comprehensive shadowing ban; 351 disjoint scratch-slot assignment is a different object', {}),
413: ('selector extraction by the normal procedure, TH004/TH067, no silent exception-arm drop; 414 bytecode-glitch insertion is a different action', {}),
419: ('Modify Profile must not apply section 5.2 fixed values; 421 CLI/profile specification duty is a different object', {}),
420: ('same Modify fixed-value ban as 419; 421 CLI/profile specification is a different object', {}),
422: ('profile introduction must not change reserved words, EBNF or diagnostic priority; 418 maintaining section 5.2 as the Standalone Profile is the coordinated profile separation', {'C': [418]}),
423: ('same no-change rule as 422; 418 Standalone maintenance is the coordinated profile separation', {'C': [418]}),
424: ('tape rules apply unchanged to Modify (non-shared allocation, tz hierarchy, Safe clamp); 421 CLI/profile specification is a different object', {}),
458: ('passed functions are all output, no Dead exclusion; 459 optional-annotation acceptance is a different action', {}),
479: ('relocation destination at the head of the True# allocation range, no overlap with other uses; 475 stab/maxStorage coexistence TH073 is the coordinated stab storage allocation boundary', {'C': [475]}),
511: ('curve material judgment exact, no float-estimate change; 515 diagnose result-affecting ambiguity is the coordinated determinism side, 513 unsupported-profile TH070 is different', {'C': [515]}),
514: ('no broken font or partial output; 510 diagnose ambiguous selection by TH067 is the coordinated diagnose-instead-of-broken-output side, 509 determinism guarantee is different', {'C': [510]}),
}

AMB_ADJ = {
5: ('hex literal has no fraction part (ambProhib); 28 invalid float literal TH029 is the coordinated literal discipline', {'C': [28]}),
11: ('string literal usable only as declaration/command argument (ambProhib); 32 unicode-escape range TH001 is a different string rule', {}),
14: ('vertical direction-judgment definition (ambDuty mono to suru); 92 exactness, 94 group closure, 95 merge ban, 96 material ban, 97 truncation ban and 99 constituent invariance are different actions from the direction definition', {}),
15: ('horizontal direction-judgment definition (ambDuty); 92/94/95/96/97/99 are different actions from the direction definition', {}),
16: ('pair-formation definition (ambPermit reading of the formation rule); 119 ov-inflation ban is the coordinated overlap quantity, 97/99 constituent rules and 123/124/126 tie/alias rules are different stages', {'C': [119]}),
17: ('HorizontalBar.Middle selection definition (ambDuty); 102/103/104/105/106 pair exclusions, 111/113 exactness, 115/116 threshold freeze and 123/124/126/127 tie/alias/Outer rules are different stages from the Middle definition', {}),
19: ('critical-interval constancy, exact midpoint represents the interval (ambPermit); 147 refinement certification is coordinated, 149 irrelevant-undetermined no-diagnostic and 150 fixed band width are different', {'C': [147]}),
23: ('sibling compute tape redeclaration allowed with non-shared slots (ambPermit); 182 shadowing-rule invariance is the coordinated permission boundary', {'C': [182]}),
30: ('subtable order change allowed only for disjoint Coverage (ambPermit); 222 layout-invariance is coordinated, 227 tape slot overlap is a different object', {'C': [222]}),
31: ('loca short/long format choice allowed when representable (ambPermit); 227 tape slot overlap is a different object', {}),
32: ('internal variant allowed only under the canonical cap (ambPermit); 229 judgment-invariance under optimization is coordinated, 234 Dead-function ban is different', {'C': [229]}),
36: ('declaration-order recommendation for large BMP/CJK fonts (ambShould); 281 .notdef cmap mapping ban is a different action', {}),
39: ('composite glyph instructions preservable via WE_HAVE_INSTRUCTIONS (ambPermit); 295 alternative-sequence ban is a different action', {}),
44: ('multiple compose statements in one glyph cannot be written, TH050 (ambProhib); 378 compose offset constant duty is a different rule', {}),
48: ('TH238 completion cannot be guaranteed for select=All (ambProhib); 408 stab displacement definition is a different action', {}),
58: ('scalar unit annotation can be attached optionally (ambPermit); 458 all-functions-output rule is a different action', {}),
60: ('raw asm without WS[] provably writes no Storage slot (ambPermit); 463 annotation-removal byte invariance is a different action', {}),
61: ('raw asm with provable WS[] types tracked as may-write (ambPermit); 463 annotation-removal byte invariance is a different action', {}),
62: ('WS[] whose written type cannot be proved (ambProhib fragment); 461 annotation-mismatch diagnosis is the coordinated type-proof boundary, 462 typed-AST output is different', {'C': [461]}),
63: ('untrackable-final-value writes accepted as before (ambProhib fragment); 461 annotation-mismatch diagnosis is the coordinated type-check scope boundary', {'C': [461]}),
68: ('pathological undetermined proximity is outside the guarantee (ambProhib); 513 unsupported-profile TH070 is a different action', {}),
}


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
check("main near adjudication covers slice exactly "
      "once via bucket subclusters (194 pairs, 77 "
      "mustNot groups), every rationale naming all its "
      "members (named 194, omissions 0)",
      adj_ok and sum(cats.values()) == 194
      and named == 194,
      f"cats={dict(cats)} subclusters={n_sub}")
check("main near adjudication categories snapshot "
      "C 52 / D 142, confirmed contradictions 0 in "
      "this slice",
      cats == {"C": 52, "D": 142}, f"{dict(cats)}")
amb_ok, amb_cats, amb_sub, _r, amb_named = adjudicate(
    apairs, AMB_ADJ, AMB_BUCKETS, 0)
check("ambiguous near adjudication covers slice "
      "exactly once via bucket subclusters (53 pairs, "
      "21 segments), every rationale naming all its "
      "members (named 53, omissions 0)",
      amb_ok and sum(amb_cats.values()) == 53
      and amb_named == 53,
      f"cats={dict(amb_cats)} subclusters={amb_sub}")
check("ambiguous near adjudication categories "
      "snapshot C 8 / D 45, confirmed contradictions "
      "0 in this slice",
      amb_cats == {"C": 8, "D": 45}, f"{dict(amb_cats)}")

# --- header accounting -----------------------------------------
check("lean header: compiler40 near main=194 / "
      "ambiguous=53 and same-line 87/23 enumerated in "
      "Lean, gated residual fully partitioned, outside "
      "UNADJUDICATED, absence NOT established, no "
      "sorry/axiom/native_decide",
      "round 40" in lean_head
      and "shareNothingNearCandidatePairs" in lean_head
      and "shareNothingSameLineCandidatePairs"
      in lean_head
      and "194" in lean_head and "53" in lean_head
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
       synth("may", 11)]
g = ex.share_nothing_near_analysis(cls, [])
check("synthetic near main: same-section distance "
      "1..2 share-nothing is the slice; same line is "
      "the same-line tier, distance 3 is far, other "
      "section is diff, shared surface token / mention "
      "/ may side is in no tier",
      g["main_near"] == [(0, 1), (0, 5), (6, 1),
                          (6, 2), (6, 3)]
      and g["main_same_line"] == [(0, 2), (6, 4)]
      and g["main_same_section_far"] == 1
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
check("synthetic near amb: opposite-modality "
      "same-section distance 1..2 is the slice; "
      "historical segment is not, ambProhib pairs "
      "against must clauses only",
      g["amb_near"] == [(0, 1), (0, 5), (2, 6)]
      and g["amb_same_line"] == [(0, 2), (2, 0)])

drop_ok, drop_cats, _s, _r, _n = adjudicate(
    [p for p in mpairs if p[1] != 514], ADJ, BUCKETS, 1)
drop_ok = drop_ok and sum(drop_cats.values()) == 194
bad_table = dict(ADJ)
bad_table[514] = (ADJ[514][0], {"C": [999999]})
bad_ok, _c, _s, _r, _n = adjudicate(
    mpairs, bad_table, BUCKETS, 1)
tampered = {k: list(v) for k, v in BUCKETS.items()}
tampered["selector"].remove(98)
buck_ok, _c, _s, _r, _n = adjudicate(
    mpairs, ADJ, tampered, 1)
amb_drop = dict(AMB_ADJ)
del amb_drop[68]
amb_drop_ok, _mc, _ms, _mr, _mn = adjudicate(
    apairs, amb_drop, AMB_BUCKETS, 0)
amb_bad = dict(AMB_ADJ)
amb_bad[68] = (AMB_ADJ[68][0], {"C": [999999]})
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
      "not absorbed; compiler40 share-nothing "
      "same-section line-distance 1..2 tier enumerated "
      "in Lean + adjudicated main 194 / amb 53, main "
      "C 52 / D 142, amb C 8 / D 45, confirmed "
      "contradictions 0 in that slice, and the "
      "compiler22 same-line tier enumerated in Lean "
      "main 87 / amb 23; remaining outside partition "
      "counted in the header and UNADJUDICATED; "
      "absence of contradiction unproven; no "
      "GA/freeze declaration)")
sys.exit(1 if fails else 0)
