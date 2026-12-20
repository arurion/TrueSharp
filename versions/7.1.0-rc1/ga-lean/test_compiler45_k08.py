#!/usr/bin/env python3
"""K08 compiler45: share-nothing same-section pairs at
line distance >= 61 (main 253 / ambiguous 12), the
final proximity tier after the compiler44 distance
35..60 tier, exhausting the share-nothing
same-section category.

Slice selection (measured): the remaining share-nothing
same-section distance >= 61 remainder after compiler44
is main 253 / ambiguous 12 (265 pairs), smaller than
the compiler44 distance 35..60 slice (408 pairs), so
it is taken whole in one round at the established
scale rather than split further.  With this tier the
same-section category is exhausted: same-line 87/23 +
distance 1..2 194/53 + 3..6 307/87 + 7..20 318/79 +
21..34 320/86 + 35..60 334/74 + >= 61 253/12 =
1726/391, the compiler22 nothing_same_section
category.  Membership (share no surface token,
backtick token or thEmit code; same section; line
distance >= 61) uses no df threshold, so the slice is
df-independent given clause extraction.  The Lean
share-nothing predicate expressibility established at
compiler40 (specific/generic/rare partition backtick
tokens; surface/overflow/gatedLow masks jointly
detect every shared surface token of an
opposite-modality pair) is re-verified here over both
whole pair universes (0 mismatches).  Enumerated as
shareNothingDist61PlusCandidatePairs /
ambShareNothingDist61PlusCandidatePairs (chunk target
25, as in compiler40/41/42/43/44).

Baseline: spec SHA-256
8cc7d0061ca5c6c34da40f4f7291fc2db8ae67d941f5e49d7276269c025a2102
(the compiler44 integration end state), clauses 527,
ambiguous segments 70.  The spec text was not edited in
this track.  If a parallel spec edit lands, the
integrator must re-check pair-set movement mechanically
before merging (this test pins the pair sets; a
spec-hash-only generated-table diff is regenerated on
the integration side).

Adjudication (every distance >= 61 pair read; main
pairs grouped by mustNot clause, ambiguous pairs by
segment, members split into thematic-bucket
subclusters, every rationale naming all its members,
mechanically checked with zero omissions; C =
complementary/coordinated sides of one mechanism, D =
different action/object, following the
compiler22/40/41/42/43/44 calibration -- pair
formation against its exclusion criteria and
diagnostic-boundary pairs are C, threshold-freeze
bans against pair formation, candidate-edge
definitions against exactness/material bans, and the
general invariance duties (optimization equivalence,
float pre-judgment fallback, same extraction rule)
against specific pair exclusions are D; confirmed
contradictions 0 in this slice): main C 0 / D 253,
ambiguous C 0 / D 12.  The complementary counterparts
named in earlier slices are not members here: the
tape non-overlap counterparts (237/238/244 for 227),
the canonical-cap
counterparts named in earlier slices (228/230 for
231/232/233, 241/251/261/262/263 for 232) and the
must_clear coordinated stack duties (245/251/252/
253-256/259/261 for 258) are not members of this
slice, so those groups are D here.  The direction-
judgment definitions (amb 14/15), the pair-formation
definition (amb 16) and the HorizontalBar.Middle
definition (amb 17) against the degenerate-constraint
/raw_pt diagnostic bans, and the layout permissions /
DELTAP-narrowing recommendation (amb 30-33) against
the must_clear promotion ban, are D, as in
compiler40/41/42/43/44.  No distance >= 61 duty
requires the action its mustNot partner forbids, and
no ambiguous reading waives its partner clause.

Scope limits, stated plainly: this does NOT prove
absence of obligation contradiction.  Share-nothing
different-section pairs (main 46086 / ambiguous
12741), bare marker-less duties, the marked ambiguous
form as an independent obligation against opposite
clauses elsewhere, and may/should pairings remain
UNADJUDICATED.  No GA/freeze/completion declaration.
rc64 frozen version untouched.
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
gated_low = ex.gated_low_surface_analysis(
    clauses, amb, analysis)
outside = ex.outside_same_line_analysis(
    clauses, amb, analysis, amb_an)
near = ex.share_nothing_near_analysis(clauses, amb)
lean = open(LEAN, encoding="utf-8").read()
lean_head = lean[:40000]  # widened compiler57 (header grew)
mpairs = near["main_far61plus"]
apairs = near["amb_far61plus"]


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
check("dist61plus slice main 253 / ambiguous 12: live "
      "opposite-modality pairs sharing no surface/"
      "backtick token or thEmit code, same section, "
      "line distance >= 61, disjoint from every "
      "channel and from the same-line/near/dist36/"
      "dist720/dist2134/dist3560 tiers; clauses 527 / "
      "amb 70 unchanged",
      len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and len(mpairs) == 253 and len(apairs) == 12
      and len(near["main_far3560"]) == 334
      and len(near["amb_far3560"]) == 74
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
              and abs(clauses[a]["line"]
                      - clauses[b]["line"]) >= 61
              for a, b in mpairs)
      and all(not amb[a]["historical"]
              and clauses[b]["modality"]
              == ex.AMB_OPPOSITE[amb[a]["amb_name"]]
              and live(clauses[b])
              and ex.shares_no_token(amb[a], clauses[b])
              and amb[a]["sec_idx"] is not None
              and amb[a]["sec_idx"]
              == clauses[b]["sec_idx"]
              and abs(amb[a]["line"]
                      - clauses[b]["line"]) >= 61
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
      and not (set(apairs) & set(near["amb_far2134"]))
      and not (set(mpairs) & set(near["main_far3560"]))
      and not (set(apairs) & set(near["amb_far3560"])))
check("partition arithmetic: main universe 58500 = "
      "channel 2899 + thEmit 28 + gated-obj 841 + "
      "gated-surface 6833 + same-line 87 + near 194 + "
      "dist36 307 + dist720 318 + dist2134 320 + "
      "dist3560 334 + dist61plus 253 + "
      "different-section 46086; ambiguous universe "
      "16080 = channel 1825 + gated-surface 1100 + "
      "same-line 23 + near 53 + dist36 87 + dist720 "
      "79 + dist2134 86 + dist3560 74 + dist61plus 12 "
      "+ different-section 12741; dist3560 + "
      "dist61plus = compiler43 distance >= 35 "
      "remainder 587/86; near + dist36 + dist720 + "
      "dist2134 + dist3560 + dist61plus = compiler22 "
      "same-section 1726/391 (category exhausted)",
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
part_far3560, part_amb_far3560 = [], []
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
            part_far3560.append((a, b))
        elif cat == "nothing_same_section":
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
            part_amb_far3560.append((ai, ci))
        elif cat == "nothing_same_section":
            part_amb_far.append((ai, ci))
check("slice = distance->=61 part of the compiler22 "
      "nothing_same_section category (253/12), "
      "far3560 lists = its distance-35..60 part "
      "(334/74), far2134 lists = its distance-21..34 "
      "part (320/86), far720 lists = its "
      "distance-7..20 part (318/79), mid lists = its "
      "distance-3..6 part (307/87), near lists = its "
      "distance-1..2 part (194/53) and same-line "
      "lists = nothing_same_line category (87/23), "
      "pair-for-pair in order",
      part_far == mpairs and part_amb_far == apairs
      and part_far3560 == near["main_far3560"]
      and part_amb_far3560 == near["amb_far3560"]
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

check("dist61plus slice shape: main 45 must / 15 "
      "mustNot, cond classes [115,136,2,0], sections "
      "5.2:229, 3.6.1:24, distance counter pinned; "
      "ambiguous 8 segments / 3 clauses, distance "
      "61:2 / 62:2 / 65:4 / 102:1 / 142:1 / 148:2, "
      "cond classes [9,3,0,0], kinds ambDuty 6 / "
      "ambPermit 5 / ambShould 1, sections 3.6.1:8, "
      "5.2:4",
      len({a for a, _b in mpairs}) == 45
      and len({b for _a, b in mpairs}) == 15
      and collections.Counter(
          abs(clauses[a]["line"] - clauses[b]["line"])
          for a, b in mpairs)
      == {61: 4, 62: 6, 63: 2, 64: 2, 66: 11, 70: 2, 72: 2, 76: 3, 78: 1, 82: 1, 87: 1, 89: 4, 90: 1, 91: 2, 92: 1, 93: 1, 94: 1, 95: 3, 97: 1, 98: 2, 99: 4, 101: 4, 103: 3, 104: 5, 105: 6, 106: 2, 107: 5, 109: 4, 111: 5, 112: 2, 113: 3, 114: 1, 115: 1, 116: 3, 117: 5, 118: 1, 120: 1, 122: 3, 124: 2, 126: 3, 128: 2, 130: 1, 132: 3, 134: 3, 137: 2, 138: 3, 139: 6, 140: 7, 141: 6, 142: 7, 143: 3, 144: 6, 145: 6, 146: 7, 147: 8, 148: 7, 149: 2, 150: 3, 151: 2, 152: 4, 153: 1, 154: 1, 161: 1, 163: 4, 165: 6, 167: 8, 169: 6, 171: 5, 173: 10, 175: 4, 177: 1, 179: 4}
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [115, 136, 2, 0]
      and collections.Counter(
          secs[clauses[a]["sec_idx"]]
          for a, b in mpairs).most_common()
      == [("5.2", 229), ("3.6.1", 24)]
      and len({a for a, _b in apairs}) == 8
      and len({b for _a, b in apairs}) == 3
      and collections.Counter(
          abs(amb[a]["line"] - clauses[b]["line"])
          for a, b in apairs)
      == {61: 2, 62: 2, 65: 4, 102: 1, 142: 1, 148: 2}
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [9, 3, 0, 0]
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {"ambDuty": 6, "ambPermit": 5, "ambShould": 1}
      and collections.Counter(
          secs[amb[a]["sec_idx"]]
          for a, b in apairs).most_common()
      == [("3.6.1", 8), ("5.2", 4)])

# --- Lean mask predicate = shares_no_token ---------------------
def lean_share_nothing(x, y):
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
      "shareNothingDist61Plus 253, "
      "ambShareNothingDist61Plus 12; predicates and "
      "non-vacuity theorems present",
      lean_pairs("shareNothingDist61PlusCandidatePairs")
      == mpairs
      and lean_pairs(
          "ambShareNothingDist61PlusCandidatePairs")
      == apairs
      and "def shareNothingDist61PlusConflictPair" in lean
      and "def ambShareNothingDist61PlusConflictPair"
      in lean
      and "theorem share_nothing_dist61plus_nonvacuous"
      in lean
      and "theorem amb_share_nothing_dist61plus_nonvacuous"
      in lean)

# --- adjudication ----------------------------------------------

BUCKETS = {
    'selector_def': [88, 89, 90, 91, 93, 98, 100, 107,
                     110, 112, 117, 118, 120],
    'layout_profile': [221, 224, 228, 230, 235, 237,
                       238, 239],
    'call_helper_peak': [241, 242, 243, 244, 245, 246,
                         247, 248],
    'stack_scan': [249, 250, 251, 252, 253, 254, 255,
                   256, 257, 259, 260, 261],
    'limit_diag': [262, 263, 264, 265],
}
AMB_BUCKETS = {
    'constraint_diag': [169, 170],
    'stack_clear': [258],
}
ADJ = {
169: ('degenerate constraint and self-reference are TH068/TH064 even if unconstrained, not TH055; 88 candidate-edge section, 89 chord merge, 90 candidate identity, 91 keep-distinct identity, 93 duplicate-vertex closure, 98 collinear constituent, 100 representative point, 107 pair formation, 110 material identity, 112 scanline positions, 120 TH067 tie are earlier selector-definition stages', {}),
170: ('out-of-range raw_pt keeps existing authority/range diagnostics, no rescue by the constraint predicate; 88 candidate-edge section, 89 chord merge, 90 candidate identity, 91 keep-distinct identity, 93 duplicate-vertex closure, 98 collinear constituent, 100 representative point, 107 pair formation, 110 material identity, 112 scanline positions, 117 same-coordinate merge, 118 same-coordinate merge, 120 TH067 tie are earlier selector-definition stages', {}),
220: ('Standalone defaults must not auto-apply to a Modify input font; 241 call-depth cap, 242 helper length cap, 244 twilight non-overlap allocation, 245 asm-scan abstract state, 246 function clear/leak preanalysis, 248 call peak accounting, 249 deterministic body scan, 251 unbounded-growth TH102, 252 must_clear_back path, 253 shrinking back-edge widening, 254 depth-preserving widening, 256 bucket collection, 257 loop exit, 261 asm exit depth, 262 call-depth TH112, 263 bytecode-length limit, 264 maxp field limits, 265 maxZones output are different counts/actions', {}),
222: ('physical layout choice must not change acceptance, resource diagnostics or generated semantics; 241 call-depth cap, 242 helper length cap, 243 shadow-restore peak, 244 twilight non-overlap allocation, 245 asm-scan abstract state, 246 function clear/leak preanalysis, 247 MayLeak lowering, 248 call peak accounting, 249 deterministic body scan, 250 short-circuit transition, 251 unbounded-growth TH102, 252 must_clear_back path, 253 shrinking back-edge widening, 254 depth-preserving widening, 255 bucket worklist iteration, 256 bucket collection, 257 loop exit, 259 d_min update rule, 260 P_asm definition, 261 asm exit depth, 262 call-depth TH112, 263 bytecode-length limit, 264 maxp field limits, 265 maxZones output are different counts/actions', {}),
223: ('only enumerated layout choices allowed, no unenumerated order/format change without individual equivalence proof; 242 helper length cap, 243 shadow-restore peak, 245 asm-scan abstract state, 248 call peak accounting, 249 deterministic body scan, 250 short-circuit transition, 253 shrinking back-edge widening, 255 bucket worklist iteration, 256 bucket collection, 257 loop exit, 260 P_asm definition, 265 maxZones output are different counts/actions', {}),
225: ('GPOS/GSUB LookupList order must not change in principle; 241 call-depth cap, 242 helper length cap, 243 shadow-restore peak, 244 twilight non-overlap allocation, 245 asm-scan abstract state, 246 function clear/leak preanalysis, 248 call peak accounting, 249 deterministic body scan, 250 short-circuit transition, 251 unbounded-growth TH102, 252 must_clear_back path, 253 shrinking back-edge widening, 254 depth-preserving widening, 255 bucket worklist iteration, 256 bucket collection, 257 loop exit, 259 d_min update rule, 260 P_asm definition, 261 asm exit depth, 262 call-depth TH112, 263 bytecode-length limit, 264 maxp field limits, 265 maxZones output are different counts/actions', {}),
226: ('Modify-preserved GPOS/GSUB must not change including Lookup order except explicit kerning insertion; 241 call-depth cap, 242 helper length cap, 244 twilight non-overlap allocation, 245 asm-scan abstract state, 246 function clear/leak preanalysis, 248 call peak accounting, 249 deterministic body scan, 250 short-circuit transition, 251 unbounded-growth TH102, 252 must_clear_back path, 253 shrinking back-edge widening, 255 bucket worklist iteration, 256 bucket collection, 257 loop exit, 259 d_min update rule, 261 asm exit depth, 262 call-depth TH112, 263 bytecode-length limit, 264 maxp field limits, 265 maxZones output are different counts/actions', {}),
227: ('global tape and glyph tape slots must not overlap (237/238/244 non-overlap counterparts are not in this slice); 242 helper length cap, 245 asm-scan abstract state, 246 function clear/leak preanalysis, 248 call peak accounting, 249 deterministic body scan, 250 short-circuit transition, 251 unbounded-growth TH102, 252 must_clear_back path, 253 shrinking back-edge widening, 254 depth-preserving widening, 255 bucket worklist iteration, 256 bucket collection, 257 loop exit, 259 d_min update rule, 260 P_asm definition, 261 asm exit depth, 262 call-depth TH112, 265 maxZones output are different allocation/count duties', {}),
229: ('optimization/helper/spill/anchor choices must not change acceptance or resource judgments; 241 call-depth cap, 245 asm-scan abstract state, 247 MayLeak lowering, 249 deterministic body scan, 250 short-circuit transition, 253 shrinking back-edge widening, 254 depth-preserving widening, 255 bucket worklist iteration, 257 loop exit, 259 d_min update rule, 260 P_asm definition, 262 call-depth TH112, 264 maxp field limits, 265 maxZones output are different counts/actions', {}),
231: ('smaller actual generation must not accept a program over the canonical cap; 241 call-depth cap, 242 helper length cap, 244 twilight non-overlap allocation, 245 asm-scan abstract state, 247 MayLeak lowering, 248 call peak accounting, 249 deterministic body scan, 250 short-circuit transition, 252 must_clear_back path, 253 shrinking back-edge widening, 254 depth-preserving widening, 255 bucket worklist iteration, 256 bucket collection, 257 loop exit, 259 d_min update rule, 260 P_asm definition, 261 asm exit depth, 262 call-depth TH112, 264 maxp field limits, 265 maxZones output are different counts/actions', {}),
232: ('canonical-under program must not be diagnosed for actual generation over the canonical value; 242 helper length cap, 243 shadow-restore peak, 244 twilight non-overlap allocation, 245 asm-scan abstract state, 246 function clear/leak preanalysis, 247 MayLeak lowering, 248 call peak accounting, 249 deterministic body scan, 250 short-circuit transition, 252 must_clear_back path, 253 shrinking back-edge widening, 254 depth-preserving widening, 255 bucket worklist iteration, 256 bucket collection, 257 loop exit, 259 d_min update rule, 260 P_asm definition, 265 maxZones output are different counts/actions', {}),
233: ('implementation that can only generate over the cap must not silently output the font; 241 call-depth cap, 242 helper length cap, 243 shadow-restore peak, 244 twilight non-overlap allocation, 245 asm-scan abstract state, 247 MayLeak lowering, 248 call peak accounting, 249 deterministic body scan, 250 short-circuit transition, 251 unbounded-growth TH102, 252 must_clear_back path, 253 shrinking back-edge widening, 254 depth-preserving widening, 255 bucket worklist iteration, 256 bucket collection, 257 loop exit, 259 d_min update rule, 260 P_asm definition, 261 asm exit depth, 262 call-depth TH112, 263 bytecode-length limit, 264 maxp field limits are different counts/actions', {}),
234: ('Dead functions must not be included in output; 242 helper length cap, 245 asm-scan abstract state, 248 call peak accounting, 249 deterministic body scan, 250 short-circuit transition, 251 unbounded-growth TH102, 252 must_clear_back path, 253 shrinking back-edge widening, 254 depth-preserving widening, 255 bucket worklist iteration, 256 bucket collection, 257 loop exit, 259 d_min update rule, 260 P_asm definition, 261 asm exit depth, 262 call-depth TH112, 263 bytecode-length limit, 264 maxp field limits are different counts/actions', {}),
240: ('non-folded operation reference must not be cancelled for a constant operand or algebraic identity; 249 deterministic body scan, 250 short-circuit transition, 251 unbounded-growth TH102, 253 shrinking back-edge widening, 255 bucket worklist iteration, 256 bucket collection, 257 loop exit, 259 d_min update rule, 260 P_asm definition, 262 call-depth TH112, 263 bytecode-length limit, 264 maxp field limits, 265 maxZones output are different counts/actions', {}),
258: ('must_clear must not be promoted by a loop body; 221 Modify unspecified diagnosis, 224 GPOS/GSUB tag order, 228 Storage TH101/TH113 judgment, 230 canonical-cap generation, 235 resource analysis/table output, 237 scratch disjointness, 238 scratch disjointness, 239 Dead/maxFunctionDefs accounting, 241 call-depth cap are different profile/layout/accounting duties', {}),
}
AMB_ADJ = {
14: ('vertical direction-judgment definition (ambDuty); 169 degenerate-constraint TH068/TH064 boundary, 170 raw_pt diagnostic priority are different actions', {}),
15: ('horizontal direction-judgment definition (ambDuty); 169 degenerate-constraint TH068/TH064 boundary, 170 raw_pt diagnostic priority are different actions', {}),
16: ('pair-formation definition (ambPermit); 169 degenerate-constraint TH068/TH064 boundary, 170 raw_pt diagnostic priority are different actions', {}),
17: ('HorizontalBar.Middle selection definition (ambDuty); 169 degenerate-constraint TH068/TH064 boundary, 170 raw_pt diagnostic priority are different actions', {}),
30: ('same-Lookup subtable order may change only for disjoint Coverage (ambPermit); 258 must_clear promotion ban are different actions', {}),
31: ('loca short/long format may be chosen only when representable with identical semantics (ambPermit); 258 must_clear promotion ban are different actions', {}),
32: ('arbitrary helper version allowed only under the canonical cap, canonical values unchanged (ambPermit); 258 must_clear promotion ban are different actions', {}),
33: ('narrowing wide when (ppem) DELTAP expansion on many-vertex glyphs is recommended (ambShould); 258 must_clear promotion ban are different actions', {}),
}

union = sorted({a for a, _b in mpairs})
flat = [x for v in BUCKETS.values() for x in v]
amb_union = sorted({b for _a, b in apairs})
amb_flat = [x for v in AMB_BUCKETS.values() for x in v]
check("5 thematic buckets partition the 45 must "
      "members of the main dist61plus slice and 2 "
      "thematic buckets partition the 3 clause "
      "members of the ambiguous dist61plus slice",
      len(union) == 45 and sorted(flat) == union
      and len(flat) == len(set(flat))
      and len(amb_union) == 3
      and sorted(amb_flat) == amb_union
      and len(amb_flat) == len(set(amb_flat)))


def adjudicate(pair_rows, table, buckets, group_pos):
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
        # every summary itself names all its members
        for m in others:
            if not re.search(rf"\b{m}\b", summary):
                ok = False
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
check("main dist61plus adjudication covers slice "
      "exactly once via bucket subclusters (253 pairs, "
      "15 mustNot groups), every rationale naming all "
      "its members (named 253, omissions 0)",
      adj_ok and sum(cats.values()) == 253
      and named == 253,
      f"cats={dict(cats)} subclusters={n_sub}")
check("main dist61plus adjudication categories "
      "snapshot C 0 / D 253, confirmed contradictions "
      "0 in this slice",
      cats == {"D": 253}, f"{dict(cats)}")
amb_ok, amb_cats, amb_sub, _r, amb_named = adjudicate(
    apairs, AMB_ADJ, AMB_BUCKETS, 0)
check("ambiguous dist61plus adjudication covers "
      "slice exactly once via bucket subclusters (12 "
      "pairs, 8 segments), every rationale naming all "
      "its members (named 12, omissions 0)",
      amb_ok and sum(amb_cats.values()) == 12
      and amb_named == 12,
      f"cats={dict(amb_cats)} subclusters={amb_sub}")
check("ambiguous dist61plus adjudication categories "
      "snapshot C 0 / D 12, confirmed contradictions "
      "0 in this slice",
      amb_cats == {"D": 12}, f"{dict(amb_cats)}")

# --- header accounting -----------------------------------------
check("lean header: compiler45 dist61plus main=253 / "
      "ambiguous=12 enumerated in Lean, gated residual "
      "fully partitioned, outside UNADJUDICATED, "
      "absence NOT established, no "
      "sorry/axiom/native_decide",
      "round 45" in lean_head
      and "shareNothingDist61PlusCandidatePairs"
      in lean_head
      and "253" in lean_head and "12" in lean_head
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
check("synthetic dist61plus main: same-section "
      "distance >= 61 share-nothing is the slice; "
      "distance 1..2 is near, distance 3..6 is mid, "
      "distance 7..20 is far720, distance 21..34 is "
      "far2134, distance 35..60 is far3560, same "
      "line is the same-line tier, other section is "
      "diff, shared surface token / mention / may "
      "side is in no tier; beyond60 = dist61plus, "
      "beyond34 = far3560 + beyond60, beyond20 = "
      "far2134 + beyond34, farther = far720 + "
      "beyond20, far = mid + farther",
      g["main_far61plus"] == [(0, 12), (6, 12)]
      and g["main_far3560"] == [(0, 11)]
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
check("synthetic dist61plus amb: opposite-modality "
      "same-section distance >= 61 is the slice; "
      "historical segment is not, ambProhib pairs "
      "against must clauses only, other section is "
      "diff",
      g["amb_far61plus"] == [(0, 12)]
      and g["amb_far3560"] == [(0, 11)]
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
    [p for p in mpairs if p[1] != 258], ADJ, BUCKETS, 1)
drop_ok = drop_ok and sum(drop_cats.values()) == 253
bad_table = dict(ADJ)
bad_table[227] = (ADJ[227][0], {"C": [999999]})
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
amb_bad[33] = (AMB_ADJ[33][0] + " 999999",
               {"C": [999999]})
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
      "not absorbed; compiler45 share-nothing "
      "same-section line-distance >= 61 tier enumerated "
      "in Lean + adjudicated main 253 / amb 12, main "
      "C 0 / D 253, amb C 0 / D 12, confirmed "
      "contradictions 0 in that slice, same-section "
      "category exhausted; remaining outside partition "
      "counted in the header and UNADJUDICATED; "
      "absence of contradiction unproven; no "
      "GA/freeze declaration)")
sys.exit(1 if fails else 0)
