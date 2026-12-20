#!/usr/bin/env python3
"""K08 compiler42: share-nothing same-section pairs at
line distance 7..20 (main 318 / ambiguous 79), the next
proximity tier after the compiler41 distance 3..6 tier.

Slice selection (measured): the remaining share-nothing
same-section distance >= 7 remainder after compiler41
is main 1225 / ambiguous 251.  Splitting it by line
distance gives distance 7..10: main 171 / ambiguous 32
(203 pairs), distance 7..12: main 210 / ambiguous 42
(252 pairs), distance 7..14: main 255 / ambiguous 50
(305 pairs), distance 7..16: main 269 / ambiguous 56
(325 pairs), distance 7..20: main 318 / ambiguous 79
(397 pairs, the slice taken here).  Distance 7..20 is
the same scale as the compiler41 distance 3..6 slice
(394 pairs), so it takes the widest band that one
round at the established scale can adjudicate in full
for the same fixed generator/test/report overhead; the
distance >= 21 remainder is main 907 / ambiguous 172.
Membership (share no surface token, backtick token or
thEmit code; same section; line distance 7..20) uses
no df threshold, so the slice is df-independent given
clause extraction.  The Lean share-nothing predicate
expressibility established at compiler40
(specific/generic/rare partition backtick tokens;
surface/overflow/gatedLow masks jointly detect every
shared surface token of an opposite-modality pair) is
re-verified here over both whole pair universes (0
mismatches).  Enumerated as
shareNothingDist720CandidatePairs /
ambShareNothingDist720CandidatePairs (chunk target
25, as in compiler40/41).

Baseline: spec SHA-256
0c7e5145faa7c5109b36b5ed94eb3a01d3f95a826adc4b2b52681ad588d1599b
(the compiler41 integration end state), clauses 527,
ambiguous segments 70.  During the track a parallel
spec edit moved the hash to
f2d9820531b6350e9b224ebbcc4991f46785321465e724a18ba0ad34bfea74a1;
the generated tables were regenerated and re-synced
on the current spec, the generated diff outside this
slice is the spec-hash lines only, and every pair set
is mechanically identical (clauses/amb/pair counts
unchanged, pinned below).  The spec text was not
edited in this
track.  If a parallel spec edit lands, the integrator
must re-check pair-set movement mechanically before
merging (this test pins the pair sets; a spec-hash-only
generated-table diff is regenerated on the
integration side).

Adjudication (every distance 7..20 pair read; main
pairs grouped by mustNot clause, ambiguous pairs by
segment, members split into thematic-bucket
subclusters, every rationale naming all its members,
mechanically checked with zero omissions; C =
complementary/coordinated sides of one mechanism, D =
different action/object, following the
compiler22/40/41 calibration -- pair formation
against its exclusion criteria and diagnostic-boundary
pairs are C, threshold-freeze bans against pair
formation, candidate-edge definitions against
exactness/material bans, and the general invariance
duties (optimization equivalence, float pre-judgment
fallback, same extraction rule) against specific pair
exclusions are D; confirmed contradictions 0 in this
slice): main C 20 / D 298, ambiguous C 5 / D 74.  The
main C pairs are the outline-input schema boundary
(5x8/9), the ConstExpr context boundary (72x69),
exactness against float pre-judgment fallback
(92x133), the scope definition inside the strict
scope rules (180x172), Dead-function check
enforcement (181x172/174/176/177/183), compound
assignment evaluation order (191x188), the cmap
sentinel boundary (281x287), the canonical StemPair
sequence (295x305), when promotion encoding/storage
(320x328/331), the unknown-write guard (333x338),
shadow-slot allocation (337x332), call depth relying
on the recursion ban (358x365) and the MIRP cut-in
output (482x480/481).  The ambiguous C pairs are
sibling tape redeclaration inside the strict scope
rules (23x180), the canonical-cap variant allowance
against layout invariance (32x222), the DSIG
unsupported-input boundary (49x425/426) and the
determined-type diagnostic boundary (65x461); the
direction-judgment definitions (amb 14/15) and the
HorizontalBar.Middle definition (amb 17) against the
neighbouring exclusion / exactness / freeze / tie
bans are D, as in compiler40/41.  No distance 7..20
duty requires the action its mustNot partner forbids,
and no ambiguous reading waives its partner clause.

Scope limits, stated plainly: this does NOT prove
absence of obligation contradiction.  Share-nothing
same-section pairs at line distance >= 21 (main 907 /
ambiguous 172), share-nothing different-section pairs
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
mpairs = near["main_far720"]
apairs = near["amb_far720"]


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
check("dist720 slice main 318 / ambiguous 79: live "
      "opposite-modality pairs sharing no surface/"
      "backtick token or thEmit code, same section, "
      "line distance 7..20, disjoint from every "
      "channel and from the same-line/near/dist36 "
      "tiers; clauses 527 / amb 70 unchanged",
      len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and len(mpairs) == 318 and len(apairs) == 79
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
              and 7 <= abs(clauses[a]["line"]
                           - clauses[b]["line"]) <= 20
              for a, b in mpairs)
      and all(not amb[a]["historical"]
              and clauses[b]["modality"]
              == ex.AMB_OPPOSITE[amb[a]["amb_name"]]
              and live(clauses[b])
              and ex.shares_no_token(amb[a], clauses[b])
              and amb[a]["sec_idx"] is not None
              and amb[a]["sec_idx"]
              == clauses[b]["sec_idx"]
              and 7 <= abs(amb[a]["line"]
                           - clauses[b]["line"]) <= 20
              for a, b in apairs)
      and not (set(mpairs) & main_channel)
      and not (set(apairs) & amb_channel)
      and not (set(mpairs) & set(near["main_mid"]))
      and not (set(apairs) & set(near["amb_mid"]))
      and not (set(mpairs) & set(near["main_near"]))
      and not (set(apairs) & set(near["amb_near"])))
check("partition arithmetic: main universe 58500 = "
      "channel 2899 + thEmit 28 + gated-obj 841 + "
      "gated-surface 6833 + same-line 87 + near 194 + "
      "dist36 307 + dist720 318 + beyond20 907 + "
      "different-section 46086; ambiguous universe "
      "16080 = channel 1825 + gated-surface 1100 + "
      "same-line 23 + near 53 + dist36 87 + dist720 "
      "79 + beyond20 172 + different-section 12741; "
      "dist720 + beyond20 = compiler41 distance >= 7 "
      "remainder 1225/251; near + dist36 + dist720 + "
      "beyond20 = compiler22 same-section 1726/391",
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
      and near["main_diff_section"] == 46086
      and near["amb_diff_section"] == 12741
      and 318 + 907 == 1225 and 79 + 172 == 251
      and 307 + 318 + 907 == 1532
      and 87 + 79 + 172 == 338
      and 194 + 307 + 318 + 907 == 1726
      and 53 + 87 + 79 + 172 == 391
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
            part_amb_far.append((ai, ci))
check("slice = distance-7..20 part of the compiler22 "
      "nothing_same_section category (318/79), mid "
      "lists = its distance-3..6 part (307/87), near "
      "lists = its distance-1..2 part (194/53) and "
      "same-line lists = nothing_same_line category "
      "(87/23), pair-for-pair in order",
      part_far == mpairs and part_amb_far == apairs
      and part_mid == near["main_mid"]
      and part_amb_mid == near["amb_mid"]
      and part_near == near["main_near"]
      and part_amb_near == near["amb_near"]
      and part_line == near["main_same_line"]
      and part_amb_line == near["amb_same_line"]
      and part_line == outside["main_pairs"]
      and part_amb_line == outside["amb_pairs"])
check("dist720 slice shape: main 120 must / 94 "
      "mustNot, distance 7:37 / 8:48 / 9:38 / 10:48 / "
      "11:21 / 12:18 / 13:20 / 14:25 / 15:5 / 16:9 / "
      "17:8 / 18:13 / 19:12 / 20:16, cond classes "
      "[128,182,8,0], sections 3.6.1:149, 5.2:32, "
      "3.7:21, 3.3:17, rest 99; ambiguous 29 segments "
      "/ 57 clauses, distance 7:8 / 8:12 / 9:8 / "
      "10:4 / 11:1 / 12:9 / 13:4 / 14:4 / 15:2 / "
      "16:4 / 17:3 / 18:7 / 19:8 / 20:5, cond "
      "classes [52,26,1,0], kinds ambProhib 28 / "
      "ambPermit 28 / ambDuty 20 / ambShould 3, "
      "section 3.6.1:42",
      len({a for a, _b in mpairs}) == 120
      and len({b for _a, b in mpairs}) == 94
      and collections.Counter(
          abs(clauses[a]["line"] - clauses[b]["line"])
          for a, b in mpairs)
      == {7: 37, 8: 48, 9: 38, 10: 48, 11: 21,
          12: 18, 13: 20, 14: 25, 15: 5, 16: 9,
          17: 8, 18: 13, 19: 12, 20: 16}
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [128, 182, 8, 0]
      and collections.Counter(
          secs[clauses[a]["sec_idx"]]
          for a, b in mpairs).most_common(4)
      == [("3.6.1", 149), ("5.2", 32), ("3.7", 21),
          ("3.3", 17)]
      and len({a for a, _b in apairs}) == 29
      and len({b for _a, b in apairs}) == 57
      and collections.Counter(
          abs(amb[a]["line"] - clauses[b]["line"])
          for a, b in apairs)
      == {7: 8, 8: 12, 9: 8, 10: 4, 11: 1, 12: 9,
          13: 4, 14: 4, 15: 2, 16: 4, 17: 3, 18: 7,
          19: 8, 20: 5}
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [52, 26, 1, 0]
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {"ambProhib": 28, "ambPermit": 28,
          "ambDuty": 20, "ambShould": 3}
      and sum(1 for a, _b in apairs
              if secs[amb[a]["sec_idx"]] == "3.6.1")
      == 42)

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
      "shareNothingDist720 318, "
      "ambShareNothingDist720 79; predicates and "
      "non-vacuity theorems present",
      lean_pairs("shareNothingDist720CandidatePairs")
      == mpairs
      and lean_pairs(
          "ambShareNothingDist720CandidatePairs")
      == apairs
      and "def shareNothingDist720ConflictPair" in lean
      and "def ambShareNothingDist720ConflictPair"
      in lean
      and "theorem share_nothing_dist720_nonvacuous"
      in lean
      and "theorem amb_share_nothing_dist720_nonvacuous"
      in lean)

# --- adjudication ----------------------------------------------
BUCKETS = {
    'input_schema': [3, 8, 9],
    'tape_const': [41, 42, 43, 45, 51, 52, 54, 56, 69],
    'numeric': [76, 77, 78, 79],
    'selector': [88, 89, 90, 91, 93, 98, 100, 107, 110,
                 112, 120, 122, 125, 132, 133, 137, 144,
                 146, 148, 151, 157, 160, 161, 162, 164,
                 165, 166, 167],
    'scope_decl': [172, 174, 176, 177, 179, 183, 188],
    'resource_table': [221, 224, 228, 235, 236, 237, 238,
                       239, 241, 250, 266, 285, 287],
    'phase_when': [301, 302, 303, 305, 307, 308, 309, 310,
                   321, 322, 323, 324, 325, 326, 327, 328,
                   329, 331],
    'stack_call': [332, 334, 338, 340, 341, 342, 345, 346,
                   348, 353, 359, 360, 361, 363, 364, 365,
                   366, 367],
    'stab_modify': [378, 379, 380, 403, 405, 406, 407,
                    408, 410, 411, 412, 415, 461, 480,
                    481],
    'diag_helper': [506, 509, 510, 513, 515],
}
AMB_BUCKETS = {
    'lex_type': [30, 72, 174, 176, 177, 458, 459, 461],
    'selector': [128, 129, 130, 134, 135, 137, 138, 139,
                 140, 141, 147, 149, 150, 152, 153, 155,
                 156, 158, 159, 160, 162, 163, 165, 170],
    'scope_decl': [180, 181],
    'resource_table': [220, 222, 234, 240, 425, 426],
    'phase_when': [302, 303, 305, 306, 307, 308, 309, 310],
    'stack_call': [344],
    'stab_modify': [399, 400, 410, 411, 412, 413],
    'diag_helper': [506, 507],
}
ADJ = {
4: ('ambiguous input must not silently become an implementation-dependent result because it is outside the guarantee; 3 the general conformance-agreement duty (acceptance, first fatal diagnostic, generated semantics, resource judgment) is a different general invariance duty', {}),
5: ('outline input must not be guessed from source declarations; 8 contours-required and 9 vertex-field-required (onCurve omission not assumed) are the coordinated schema/missing-item boundary', {'C': [8, 9]}),
40: ('tape type annotation and tape identifier as a standalone value are banned; 51/52 Safe clamp generation and 54 unsafe clamp omission are different tape aspects', {}),
44: ('tape declaration in fn, nested control blocks and unsafe blocks is banned TH045; 51/52 Safe clamp generation is a different tape aspect', {}),
46: ('tape index unit/bool type ban TH104; 51/52 Safe clamp generation, 54 unsafe clamp omission and 56 zero initialization are different tape aspects', {}),
50: ('dynamic index out of range must not silently access a neighbouring slot; 41 element type, 42 length, 43 declaration scope and 45 index type are different tape aspects', {}),
55: ('unprovable Safe access must not switch to diagnose-and-stop per implementation; 41 element type, 42 length, 43 declaration scope and 45 index type are different tape aspects', {}),
72: ('constancy requirement must not be extended to unlisted contexts; 69 the strict ConstExpr definition enumerating the constant-requiring contexts is the coordinated definition/boundary side', {'C': [69]}),
80: ('mandatory static analysis must neither miss what its scope determines nor diagnose TH074/TH049 from analysis outside that scope; 76 overflow-free equivalent code generation is a different generation duty', {}),
81: ('same static-analysis scope rule as 80; 76 overflow-free equivalent code generation is a different generation duty', {}),
82: ('non-0/1 values from unsafe/asm must not affect normal-code semantics; 79 statically out-of-range PPEM conversion TH074 is a different diagnostic', {}),
83: ('overflow behaviour of unlisted unit operations must not be implementation-dependent; 78 unsupported UPEM TH070 diagnosis and 79 TH074 are different objects', {}),
84: ('non-0/1 must not be generated in normal code; 77 non-power-of-two UPEM algorithm, 78 unsupported UPEM TH070 and 79 TH074 are different rules', {}),
92: ('exact rational mean/projection/overlap, no float rounding changing order, tie or overlap; 133 float pre-judgment fallback to exact judgment near boundaries is the coordinated exactness side, 137 same extraction rule is a general invariance duty', {'C': [133]}),
94: ('duplicate-vertex group closure, no tearing same-coordinate vertices; 132 optimization equivalence, 133 float fallback and 137 same extraction rule are general invariance duties', {}),
95: ('non-consecutive same-coordinate vertices must not merge by coordinate alone; 133 float fallback and 137 same extraction rule are general invariance duties', {}),
96: ('no material judgment by control-point chord polygon; 132/133/137 invariance duties are different actions', {}),
97: ('curve segment must keep all original vertices, no truncation; 137 same extraction rule is a general invariance duty', {}),
99: ('slanted-edge constituent set must not change for axial mismatch; 133 float fallback is a general invariance duty', {}),
127: ('Outer must not always be the left boundary; 88/89/90/91/93 candidate-edge definitions are different stages', {}),
129: ('Baseline/CapHeight union is no tie, no TH067 for multiple edges; 89 collinear merge, 90 candidate identity, 91 keep-distinct identity and 93 group closure are definitions, a different union object', {}),
130: ('batch splitting must not change semantics; 88/89/90/91/93/98 candidate-edge definitions are different stages', {}),
134: ('float pre-judgment must fall back to exact judgment near boundaries; 89/90/91/98 definitions and 100 representative point are different stages', {}),
135: ('runtime/work limits must not change acceptance or diagnostics; 88/89/90/91/93/98 definitions and 100 representative point are different stages', {}),
138: ('verify/generate must use the same extraction rule, no re-extraction changing results; 88 candidate-edge definition and 90 candidate identity are different stages', {}),
139: ('curve_extreme is part of the single extraction API, no per-path semantics; 88/89/90/91/93/98/100 definitions and representative, 107 pair formation, 110 material identity, 112 exact judgment, 120 tie, 144 refinement and 146/148/151 undetermined handling are different stages', {}),
140: ('flat segment is one candidate over all its vertices, no self tie competition; 88/90 definitions, 107 formation, 110 material, 112 exactness, 120 tie, 122 used-part tie judgment, 125 API and 144/146/151 refinement/undetermined duties are different stages', {}),
141: ('winner components must not depend on candidate scan order, TH067 only if several remain; 89/90/91/98 definitions, 100 representative, 107 formation, 110 material, 112 exactness and 125 API are different stages', {}),
142: ('material coverage by the finite exact procedure, no float error changing the conclusion; 157 constraint-conflict TH068, 161 slanted-edge rule, 162 main/sub edge assignment, 164 SHP batching, 165 Shift axis mapping and 166 InterpolateBetween constraint check are different actions', {}),
143: ('the 10^-9 threshold term is definitional, no added tolerance; 157 TH068, 164 SHP batching, 165 Shift axis mapping and 166 constraint check are different actions', {}),
145: ('direction 0.25, overlap 1/2 and tie judgments are exact comparisons, no tolerance changing boundaries; 157 TH068, 160/161 edge constituent definitions, 162 assignment, 164 batching, 165 Shift mapping and 166 constraint check are different stages', {}),
147: ('float estimate closeness alone must not make a pair undetermined; 160 edge constituent definition, 162 assignment and 165 Shift mapping are different stages', {}),
149: ('undetermined pairs not affecting selection must not be a diagnostic reason; 157 TH068, 162 assignment, 164 batching, 165 Shift mapping, 166 constraint check and 167 cycle TH064 are different actions', {}),
150: ('undetermined band width 10^-10 is normative and must not be changed; 157/160/162/164/165/166/167 are constraint, definition, assignment, batching, Shift, constraint-check and cycle duties, different actions', {}),
152: ('representation normalization must not be done silently; 162 assignment, 164 batching, 165 Shift mapping, 166 constraint check and 167 cycle TH064 are different actions', {}),
153: ('TH004 no-candidate and TH067 ambiguous must not be confused; 160/161 definitions, 162 assignment, 164 batching, 165 Shift mapping, 166 constraint check and 167 cycle TH064 are different stages', {}),
155: ('selector metadata must not be lost through alias/annotation/upcast; 144 refinement/exact-switch, 165 Shift mapping, 166 constraint check and 167 cycle TH064 are different actions', {}),
156: ('axis inference, phase assignment and diagnostic priority must not change via alias; 144 refinement, 165 Shift axis mapping rule and 167 cycle TH064 are different actions from the alias invariance', {}),
158: ('order-dependent static constraint conflict must not use TH203; 144 refinement, 146/148/151 undetermined duties, 165 Shift mapping and 167 cycle TH064 are different actions', {}),
159: ('Outer.AlignToGrid merge only within the same pair, no omission for another pair; 144/146/148/151 refinement and undetermined duties and 167 cycle TH064 are different actions', {}),
168: ('other-axis InterpolateBetween target is not a constraint on this axis, no TH064 cycle across axes; 146/148/151 undetermined duties, 157 TH068, 160/161 edge definitions and 162 assignment are different stages', {}),
169: ('degenerate constraint and self-reference are TH068/TH064 even if unconstrained, not TH055; 165 Shift axis mapping is a different rule', {}),
170: ('out-of-range raw_pt keeps existing authority/range diagnostics, no rescue by the constraint predicate; 165 Shift mapping and 167 cycle TH064 are different diagnostics', {}),
171: ('val reassignment ban TH009; 176 definite return, 177 syntactic return rule and 179 void implicit return are different rules', {}),
178: ('return-value integrity ban TH021; 172 block scope limit and 174 bool condition type are different rules', {}),
180: ('strict block-scope/shadowing rules must not vary between implementations; 172 the scope-limit definition inside those rules is the coordinated definition side, 174 condition type and 176/177/183 return duties are different rules', {'C': [172]}),
181: ('Dead-function scope/shadowing/type/tape checks must not be omitted or confused with resource-diagnostic exclusion; 172 scope limit, 174 condition type and 176/177/183 return checks are the coordinated checked rules, 179 void implicit ENDF generation is a different action', {'C': [172, 174, 176, 177, 183]}),
182: ('shadowing permissibility follows TH011 and must not vary by context; 179 void implicit return is a different rule', {}),
184: ('unsafe flag must not auto-inherit across function and glyph boundaries; 179 void implicit return is a different rule', {}),
185: ('identifier case must not be a name-resolution classification basis; 179 void implicit return is a different rule', {}),
186: ('zero-contour glyph must not pass through by extraction omission; 179 void implicit return is a different rule', {}),
187: ('name resolution must not be omitted in grammar positions outside the body scan; 179 void implicit return is a different rule', {}),
191: ('old-value read must not be delayed past RHS evaluation; 188 LVal side effects evaluated exactly once is the coordinated compound-assignment evaluation order', {'C': [188]}),
220: ('Standalone fixed values must not auto-apply to Modify input; 228 storage-overflow judgment and 236/237/238 locals scratch accounting are different objects', {}),
222: ('physical layout choice must not change acceptance, diagnostics or semantics; 236 locals scratch accounting definition is a different stage from the layout invariance', {}),
223: ('only enumerated layout choices allowed; 235 table generation duty and 236 locals accounting are different actions', {}),
225: ('LookupList order must not change in principle; 235 generation duty and 236/237/238 locals accounting are different actions', {}),
226: ('retained GPOS/GSUB must not change including Lookup order; 235/236/237/238 generation and accounting duties are different actions', {}),
227: ('global and glyph tape slots must not overlap; 235 table generation duty is a different object', {}),
229: ('optimization/helper/spill/anchor choices must not change acceptance or resource judgments; 221 Modify unspecified-input diagnosis and 236 locals accounting are different actions', {}),
231: ('smaller actual generation must not accept a program over the canonical cap; 221 Modify diagnosis and 236/237/238 accounting duties are different actions', {}),
232: ('canonical-under program must not be diagnosed for actual generation over the canonical value; 236/237/238 accounting definitions are different stages', {}),
233: ('implementation that can only generate over the cap must not silently output the font; 221 Modify diagnosis and 236 locals accounting are different actions', {}),
234: ('Dead functions must not be included in output; 221 Modify diagnosis and 224 GPOS/GSUB tag-order preservation are different actions', {}),
240: ('non-folded operation references must not be cancelled for a constant operand or algebraic identity; 239 Dead-function exclusion and maxFunctionDefs and 241 call-depth TH112 are different resource counts', {}),
258: ('must_clear must not be promoted by a loop body; 250 short-circuit abstract-stack transition definition is a different construct of the stack analysis', {}),
269: ('const token must not be passed as a ConstrainTo argument TH036; 266 tokens RHS constant funits FWORD range is a different token rule', {}),
281: ('.notdef must not be cmap-mapped; 287 the terminating sentinel segment to GID 0 is the coordinated cmap boundary, 285 Format 4/12 output duty is a different action', {'C': [287]}),
295: ('alternative StemPair instruction sequence must not be chosen as an implementation option; 305 MDAP/MDRP plus SHP follow generation is the coordinated canonical sequence, 301 DoF counting, 302 phase schedule, 303 boilerplate omission and 307 SLOOP batching are different actions', {'C': [305]}),
298: ('blank-glyph Payload side effect is TH069 and must not be collapsed into TH073; 301 DoF counting, 302 phase schedule, 303 boilerplate omission, 305 SHP follow and 307 SLOOP batching are different actions', {}),
300: ('TH068 takes priority over TH002 and TH002 must not be reported for that glyph; 302 phase schedule, 305 SHP follow and 308/309/310 Shift generation are different actions', {}),
304: ('static topology/when placement restricted to glyph-direct positions TH056; 309/310 EdgeRef Shift generation is a different generation action', {}),
320: ('whole-operation promotion alternative must not be chosen; 328 per-displacement deterministic encoding and 331 EdgeRef promoted SHPIX slot storage are the coordinated split-promotion sides, 325 first-match, 326 multi-block conflict, 327 closed interval and 329 DELTAP batching are different rules', {'C': [328, 331]}),
330: ('EdgeRef promoted SHPIX displacement must not be inline-pushed per batch, store it in a temporary slot; 321 explicit axis, 322 constant px displacement, 323 when placement, 324 diagnostic priority and 325 first-match are different rules', {}),
333: ('other analyses must not change S or diagnostics, unprovable range stays an unknown write; 338 canonical guard replacement of raw asm bytes is the coordinated unknown-write side, 340 guard length accounting, 341/342 save/restore of S and 345 deterministic Storage management are different actions', {'C': [338]}),
337: ('interval analysis must not change Unknown classification, L = G or guard insertion; 332 shadow-slot allocation and S accounting is the coordinated shadow mechanism', {'C': [332]}),
339: ('known WS/RS must not be substituted, guard must not evade TH116; 332 shadow-slot allocation is a different stage', {}),
343: ('subset-restore optimization must not change the restore sequence or length accounting; 332 shadow allocation and 346 static function frame address are different actions', {}),
344: ('no save/restore around asm blocks; 334 known-prohibited TH116 and 346 static frame address are different actions', {}),
350: ('shadowing redeclaration is comprehensively banned; 348 race-condition exclusion guarantee and 353 assignment evaluation sequence are different actions', {}),
357: ('multiple-cycle TH019 report position must not vary by scan or declaration order; 359 scalar parameter/return types, 361 argument evaluation order, 363 PushConst32 CALL generation and 365 call-depth bound are different function rules', {}),
358: ('recursion ban, direct or indirect; 365 call-depth bound over the acyclic graph guaranteed by the ban is the coordinated side, 360 Dead exclusion and ID assignment, 361 argument order, 364 Graphics State restore and 366/367 observable call results are different rules', {'C': [365]}),
368: ('acceptance tests must not treat unimplemented or mismatching behaviour as success; 359 scalar types, 361 argument order and 363 PushConst32 generation are different actions', {}),
382: ('direct geometry, when and stab are banned in composite glyphs; 378 offset constant funits int16 and 379/380 composite bounding-box int16 TH063 are different composite rules', {}),
383: ('geometry written before compose is still TH032, not treated as a simple glyph; 378/379/380 offset and bounding-box rules are different composite rules', {}),
413: ('stab exception selector extraction is TH004/TH067 and the exception arm must not be silently dropped; 403/405/406/407 unroll and shared-helper generation, 408 displacement derivation and 415 stab 20-slot accounting are different actions', {}),
416: ('Continuous fields are generated by parallel RNG, the displacement field must not be held in Storage; 410 lerp32 helper call, 411 displacement constant px and 412 exception target selector limit are different actions', {}),
417: ('stab allocation is fixed and must not overlap other locals, scratch or tape; 410/411/412 lerp32, displacement constant and target limit are different actions', {}),
458: ('direct Program API functions are all output, Dead-function exclusion does not apply; 461 determined-type mismatch diagnosis before planning is a different action', {}),
482: ('MIRP cut-in avoidance must not depend on the Graphics State SCVTCI value; 480/481 MIRP[0x00] output duties are the coordinated cut-in mechanism', {'C': [480, 481]}),
507: ('runtime limit results must not be treated as normal completion; 509 selector determinism and 515 diagnosing ambiguity even outside the guarantee are different actions', {}),
508: ('infinite loops and limit excess must not be evidence of normal computation; 509 selector determinism, 510 TH067 ambiguity, 513 unsupported-input TH070 and 515 ambiguity diagnosis are different actions', {}),
511: ('curve material judgment is exact by certified interval, float estimate error must not change the conclusion; 506 static resource excess diagnosis is a different action', {}),
514: ('no broken font or partial output for unsupported inputs; 506 static resource excess diagnosis is a different action', {}),
}
AMB_ADJ = {
5: ('hex literal has no fraction part (ambProhib); 30 numeric rounding conversion to 26.6 fixed point is a different literal aspect', {}),
12: ('zero-polymorphic form satisfies a unit expected type (ambDuty); 72 constancy requirement must not extend to unlisted contexts is a different context rule', {}),
14: ('vertical direction-judgment definition (ambDuty); 128 partial-selection ban, 129 Baseline union, 130 batch semantics, 134 float fallback, 135 work-limit invariance, 138 same extraction rule, 139 curve_extreme API, 140 flat candidate and 141 scan-order rules are later stages from the direction definition', {}),
15: ('horizontal direction-judgment definition (ambDuty); 128/129/130/134/135/138/139/140/141 are later stages from the direction definition', {}),
16: ('pair-formation definition (ambPermit reading of the formation rule); 139 curve_extreme single-API rule is a different stage', {}),
17: ('HorizontalBar.Middle selection definition (ambDuty); 139 curve_extreme single-API rule is a different stage from the Middle definition', {}),
18: ('all-off-curve contour is one segment and may not pair under the same-segment ban (ambProhib fragment); 137 same extraction rule, 160 edge constituent definition and 162 main/sub assignment are different stages', {}),
19: ('critical-interval constancy, exact midpoint represents the interval (ambPermit); 139 curve_extreme API, 140 flat candidate, 141 scan order, 155 metadata retention, 156 alias invariance, 158 TH203 ban, 159 Outer merge scope and 163 SLOOP zero-output ban are different actions', {}),
20: ('representation dependence, all-off-curve contour example (ambProhib fragment); 160 edge definition, 162 assignment and 165 Shift axis mapping are different stages', {}),
21: ('interpolation chain allowed in topological order (ambPermit); 147 undetermined-by-estimate ban, 149 non-affecting undetermined, 150 band width, 152 normalization ban, 153 TH004/TH067, 155 metadata, 159 Outer merge and 170 raw_pt diagnostics are different actions', {}),
22: ('var/val/tape/parameter must not share a function name TH011 (ambProhib); 174 condition bool type and 176/177 return duties are different rules', {}),
23: ('sibling compute tape redeclaration allowed with non-shared slots (ambPermit); 180 the strict scope/shadowing rules containing the sibling-redeclaration rule are the coordinated side, 181 Dead-function check enforcement is a different action', {'C': [180]}),
30: ('subtable order change allowed only for disjoint Coverage (ambPermit); 234 Dead-function output ban is a different action', {}),
31: ('loca short/long format choice allowed when representable (ambPermit); 234 Dead-function output ban is a different action', {}),
32: ('internal variant allowed only under the canonical cap without changing the canonical value (ambPermit); 222 physical-layout invariance of acceptance, diagnostics and semantics is the coordinated invariance side, 220 Standalone fixed values on Modify input is a different object', {'C': [222]}),
33: ('narrowing when (ppem) for many-vertex glyphs is recommended (ambShould); 240 helper reference must not be cancelled for constant operands is a different action', {}),
39: ('composite glyph is exempt on the direct Payload path and preserves instructions via WE_HAVE_INSTRUCTIONS (ambPermit); 306 SLOOP/SHP zero-output and batching rule is a different generation action', {}),
40: ('constraint conflict makes the constraint set non-unique, DoF result cannot fix the diagnostic (ambProhib fragment); 302 phase schedule, 303 boilerplate omission, 305 SHP follow, 307 SLOOP batching and 308/309/310 Shift generation are different actions', {}),
41: ('independent function chains may share FrameBase offset slots (ambPermit); 344 no save/restore around asm blocks is a different action', {}),
47: ('RandomSinglePoint or a vertex-count limit is recommended for stab select = All (ambShould); 413 exception selector TH004/TH067 without dropping the arm is a different action', {}),
48: ('TH238 stab All instruction-count cap risk, completion cannot be guaranteed (ambProhib fragment); 399 inject_bytecode_glitch constant bool, 400 step-number calculation, 410 lerp32 helper, 411 displacement constant px and 412 exception target limit are different actions', {}),
49: ('DSIG whose signature count cannot be determined is TH070 (ambProhib fragment); 425/426 unsupported Modify input must be diagnosed and stopped are the coordinated unsupported-input boundary', {'C': [425, 426]}),
59: ('void writable only as return_type, elsewhere unknown type name (ambPermit); 458 direct API all-functions output rule is a different action', {}),
60: ('raw asm without WS[] provably writes no Storage slot (ambPermit); 458 direct API output rule is a different action', {}),
61: ('raw asm with provable WS[] types tracked as may-write (ambPermit); 458 direct API output rule is a different action', {}),
62: ('WS[] whose written type cannot be proved (ambProhib fragment); 459 annotation is optional and the unannotated form must be accepted is a different mode rule', {}),
65: ('unannotated decl example carries no type information to check (ambProhib fragment); 461 determined-type mismatch must be diagnosed before planning is the coordinated diagnostic boundary, 459 optional annotation acceptance is a different action', {'C': [461]}),
68: ('undetermined coverage near the band edge is outside the guarantee (ambProhib fragment); 506 static resource excess diagnosis is a different action', {}),
69: ('ascending BMP declaration order recommended for large fonts (ambShould); 507 runtime limit results must not be treated as normal completion is a different action', {}),
}

union = sorted({a for a, _b in mpairs})
flat = [x for v in BUCKETS.values() for x in v]
amb_union = sorted({b for _a, b in apairs})
amb_flat = [x for v in AMB_BUCKETS.values() for x in v]
check("10 thematic buckets partition the 120 must "
      "members of the main dist720 slice and 8 "
      "thematic buckets partition the 57 clause "
      "members of the ambiguous dist720 slice",
      len(union) == 120 and sorted(flat) == union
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
check("main dist720 adjudication covers slice "
      "exactly once via bucket subclusters (318 pairs, "
      "94 mustNot groups), every rationale naming all "
      "its members (named 318, omissions 0)",
      adj_ok and sum(cats.values()) == 318
      and named == 318,
      f"cats={dict(cats)} subclusters={n_sub}")
check("main dist720 adjudication categories snapshot "
      "C 20 / D 298, confirmed contradictions 0 in "
      "this slice",
      cats == {"C": 20, "D": 298}, f"{dict(cats)}")
amb_ok, amb_cats, amb_sub, _r, amb_named = adjudicate(
    apairs, AMB_ADJ, AMB_BUCKETS, 0)
check("ambiguous dist720 adjudication covers slice "
      "exactly once via bucket subclusters (79 pairs, "
      "29 segments), every rationale naming all its "
      "members (named 79, omissions 0)",
      amb_ok and sum(amb_cats.values()) == 79
      and amb_named == 79,
      f"cats={dict(amb_cats)} subclusters={amb_sub}")
check("ambiguous dist720 adjudication categories "
      "snapshot C 5 / D 74, confirmed contradictions "
      "0 in this slice",
      amb_cats == {"C": 5, "D": 74}, f"{dict(amb_cats)}")

# --- header accounting -----------------------------------------
check("lean header: compiler42 dist720 main=318 / "
      "ambiguous=79 enumerated in Lean, gated residual "
      "fully partitioned, outside UNADJUDICATED, "
      "absence NOT established, no "
      "sorry/axiom/native_decide",
      "round 42" in lean_head
      and "shareNothingDist720CandidatePairs" in lean_head
      and "318" in lean_head and "79" in lean_head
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
       synth("mustNot", 31)]
g = ex.share_nothing_near_analysis(cls, [])
check("synthetic dist720 main: same-section distance "
      "7..20 share-nothing is the slice; distance 1..2 "
      "is near, distance 3..6 is mid, same line is the "
      "same-line tier, distance 21 is beyond20, other "
      "section is diff, shared surface token / mention "
      "/ may side is in no tier; farther = dist720 + "
      "beyond20, far = mid + farther",
      g["main_far720"] == [(0, 9), (6, 9), (6, 10)]
      and g["main_mid"] == [(0, 3), (6, 3)]
      and g["main_near"] == [(0, 1), (0, 5), (6, 1),
                             (6, 2)]
      and g["main_same_line"] == [(0, 2), (6, 4)]
      and g["main_same_section_beyond20"] == 1
      and g["main_same_section_farther"] == 4
      and g["main_same_section_far"] == 6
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
check("synthetic dist720 amb: opposite-modality "
      "same-section distance 7..20 is the slice; "
      "historical segment is not, ambProhib pairs "
      "against must clauses only, distance 21 is "
      "beyond20, other section is diff",
      g["amb_far720"] == [(0, 9)]
      and g["amb_mid"] == [(0, 3)]
      and g["amb_near"] == [(0, 1), (0, 5), (2, 6)]
      and g["amb_same_line"] == [(0, 2), (2, 0)]
      and g["amb_same_section_beyond20"] == 1
      and g["amb_same_section_farther"] == 2
      and g["amb_same_section_far"] == 3
      and g["amb_diff_section"] == 1)

drop_ok, drop_cats, _s, _r, _n = adjudicate(
    [p for p in mpairs if p[1] != 514], ADJ, BUCKETS, 1)
drop_ok = drop_ok and sum(drop_cats.values()) == 318
bad_table = dict(ADJ)
bad_table[514] = (ADJ[514][0], {"C": [999999]})
bad_ok, _c, _s, _r, _n = adjudicate(
    mpairs, bad_table, BUCKETS, 1)
tampered = {k: list(v) for k, v in BUCKETS.items()}
tampered["selector"].remove(88)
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
      "not absorbed; compiler42 share-nothing "
      "same-section line-distance 7..20 tier enumerated "
      "in Lean + adjudicated main 318 / amb 79, main "
      "C 20 / D 298, amb C 5 / D 74, confirmed "
      "contradictions 0 in that slice; remaining "
      "outside partition counted in the header and "
      "UNADJUDICATED; absence of contradiction "
      "unproven; no GA/freeze declaration)")
sys.exit(1 if fails else 0)
