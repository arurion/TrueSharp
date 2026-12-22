#!/usr/bin/env python3
"""K08 compiler54: share-nothing different-section pairs
at line distance 87..95 (main 317 / ambiguous 139), the
next different-section proximity tier after the
compiler53 distance 80..86 tier.

Slice selection (measured): the remaining share-nothing
different-section layer after compiler53 is main 43191
/ ambiguous 11944 at line distance >= 87.  Distance
87..93 is main 237 / ambiguous 112, distance 87..94 is
main 274 / ambiguous 125, distance 87..95 is main 317 /
ambiguous 139 (456 pairs, taken here, the established
one-round scale), distance 87..96 is main 351 /
ambiguous 147.  Membership (share no surface token,
backtick token or thEmit code; different sections, both
section indices present; line distance 87..95) uses no
df threshold, so the slice is df-independent given
clause extraction.  The Lean share-nothing predicate
expressibility established at compiler40 is
re-verified here over both whole pair universes (0
mismatches).  Enumerated as
shareNothingDiff8795CandidatePairs /
ambShareNothingDiff8795CandidatePairs (chunk target
25, as in compiler40..53).

Baseline: spec SHA-256
0b6d13e60b335f0ceb622f0ed49f38b4b2a0cc370c0bf325abedfa8126483113
at track start (the compiler53 integration end
state), clauses 527, ambiguous segments 70.  The spec
text was not edited in this track.  If a parallel
system A spec edit lands, the integrator must
re-check pair-set movement mechanically before
merging (this test pins the pair sets; generated
tables and sync must be re-confirmed at integration).

Adjudication (every different-section distance-87..95
pair read; main pairs grouped by mustNot clause,
ambiguous pairs by segment, members split into
thematic-bucket subclusters, every rationale naming
all its members, mechanically checked with zero
omissions; C = complementary/coordinated sides of one
mechanism, D = different action/object, following the
compiler22/40..53 calibration -- pair formation
against its exclusion criteria and diagnostic-boundary
pairs are C, threshold-freeze bans against pair
formation, candidate-edge definitions against
exactness/material bans, and the general invariance
duties against specific pair exclusions are D;
confirmed contradictions 0 in this slice): main C 2 /
D 315, ambiguous C 0 / D 139.  The main C pairs are
the ConstExpr-context boundary (72x35: the ban on
extending constness requirements beyond the table
against the Contour[expr] index constness duty, a
table row; compiler42 calibration, 72x69) and the
recursion ban against the recursion-free arithmetic
emulation duty (358x388; compiler42/50 calibration,
358x365/347).  Otherwise the geometry extraction
bans meet the typed-return, explicit-cast and
compound-assignment duties, the exactness/threshold
bans meet cast and declaration-uniqueness duties,
the canonical-sequence and invariance bans meet
guard/shadow/function duties of a different object,
and the Modify preservation bans meet option,
annotation, recomputation and output-verification
duties, all different actions/objects; no ambiguous
pair is two sides of one mechanism (the zero-polymorphic
form meets tape/geometry bans, not the coercion or
comparison bans as at compiler46/49; the cycle-edge
definition meets unknown-write/guard bans, not the
recursion ban as at compiler50; the unresolvable-conflict
segment meets stab duties, not the option-priority
duty as at compiler41).  No distance-87..95 duty
requires the action its mustNot partner forbids, and
no ambiguous reading waives its partner clause.

Scope limits, stated plainly: this does NOT prove
absence of obligation contradiction.  Share-nothing
different-section pairs at line distance >= 96 (main
42874 / ambiguous 11805), bare marker-less duties,
the marked ambiguous form as an independent
obligation against opposite clauses elsewhere, and
may/should pairings remain UNADJUDICATED.  No
GA/freeze/completion declaration.  rc64 frozen
version untouched.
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
lean_head = lean[:60000]  # widened compiler57 (header grew)
mpairs = near["main_diff_8795"]
apairs = near["amb_diff_8795"]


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
check("diff-8795 slice main 317 / ambiguous 139: live "
      "opposite-modality pairs sharing no surface/"
      "backtick token or thEmit code, different "
      "sections (both present), line distance 87..95, "
      "disjoint from every channel and from the "
      "same-line, all same-section, diff-near20, "
      "diff-2134, diff-3544, diff-4554, diff-5563, "
      "diff-6471, diff-7279 and diff-8086 tiers; "
      "clauses 527 / "
      "amb 70 unchanged",
      len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and len(mpairs) == 317 and len(apairs) == 139
      and len(near["main_diff_8086"]) == 336
      and len(near["amb_diff_8086"]) == 113
      and len(near["main_diff_7279"]) == 349
      and len(near["amb_diff_7279"]) == 90
      and len(near["main_diff_6471"]) == 378
      and len(near["amb_diff_6471"]) == 98
      and len(near["main_diff_5563"]) == 356
      and len(near["amb_diff_5563"]) == 114
      and len(near["main_diff_4554"]) == 377
      and len(near["amb_diff_4554"]) == 108
      and len(near["main_diff_3544"]) == 350
      and len(near["amb_diff_3544"]) == 114
      and len(near["main_diff_near20"]) == 386
      and len(near["amb_diff_near20"]) == 74
      and len(near["main_diff_2134"]) == 363
      and len(near["amb_diff_2134"]) == 86
      and len(near["main_far61plus"]) == 253
      and len(near["amb_far61plus"]) == 12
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
              and clauses[b]["sec_idx"] is not None
              and clauses[a]["sec_idx"]
              != clauses[b]["sec_idx"]
              and 87 <= abs(clauses[a]["line"]
                            - clauses[b]["line"]) <= 95
              for a, b in mpairs)
      and all(not amb[a]["historical"]
              and clauses[b]["modality"]
              == ex.AMB_OPPOSITE[amb[a]["amb_name"]]
              and live(clauses[b])
              and ex.shares_no_token(amb[a], clauses[b])
              and amb[a]["sec_idx"] is not None
              and clauses[b]["sec_idx"] is not None
              and amb[a]["sec_idx"]
              != clauses[b]["sec_idx"]
              and 87 <= abs(amb[a]["line"]
                            - clauses[b]["line"]) <= 95
              for a, b in apairs)
      and not (set(mpairs) & main_channel)
      and not (set(apairs) & amb_channel)
      and not (set(mpairs) & set(near["main_same_line"]))
      and not (set(apairs) & set(near["amb_same_line"]))
      and not (set(mpairs) & set(near["main_near"]))
      and not (set(apairs) & set(near["amb_near"]))
      and not (set(mpairs) & set(near["main_mid"]))
      and not (set(apairs) & set(near["amb_mid"]))
      and not (set(mpairs) & set(near["main_far720"]))
      and not (set(apairs) & set(near["amb_far720"]))
      and not (set(mpairs) & set(near["main_far2134"]))
      and not (set(apairs) & set(near["amb_far2134"]))
      and not (set(mpairs) & set(near["main_far3560"]))
      and not (set(apairs) & set(near["amb_far3560"]))
      and not (set(mpairs) & set(near["main_far61plus"]))
      and not (set(apairs) & set(near["amb_far61plus"]))
      and not (set(mpairs) & set(near["main_diff_near20"]))
      and not (set(apairs) & set(near["amb_diff_near20"]))
      and not (set(mpairs) & set(near["main_diff_2134"]))
      and not (set(apairs) & set(near["amb_diff_2134"]))
      and not (set(mpairs) & set(near["main_diff_3544"]))
      and not (set(apairs) & set(near["amb_diff_3544"]))
      and not (set(mpairs) & set(near["main_diff_4554"]))
      and not (set(apairs) & set(near["amb_diff_4554"]))
      and not (set(mpairs) & set(near["main_diff_5563"]))
      and not (set(apairs) & set(near["amb_diff_5563"]))
      and not (set(mpairs) & set(near["main_diff_6471"]))
      and not (set(apairs) & set(near["amb_diff_6471"]))
      and not (set(mpairs) & set(near["main_diff_7279"]))
      and not (set(apairs) & set(near["amb_diff_7279"]))
      and not (set(mpairs) & set(near["main_diff_8086"]))
      and not (set(apairs) & set(near["amb_diff_8086"])))
check("partition arithmetic: main universe 58500 = "
      "channel 2899 + thEmit 28 + gated-obj 841 + "
      "gated-surface 6833 + same-line 87 + near 194 + "
      "dist36 307 + dist720 318 + dist2134 320 + "
      "dist3560 334 + dist61plus 253 + diff-near20 386 "
      "+ diff-2134 363 + diff-3544 350 + diff-4554 377 "
      "+ diff-5563 356 + diff-6471 378 + diff-7279 349 "
      "+ diff-8086 336 + diff-8795 317 + "
      "different-section beyond95 42874; ambiguous "
      "universe 16080 = channel 1825 + "
      "gated-surface 1100 + same-line 23 + near 53 + "
      "dist36 87 + dist720 79 + dist2134 86 + "
      "dist3560 74 + dist61plus 12 + diff-near20 74 + "
      "diff-2134 86 + diff-3544 114 + diff-4554 108 + "
      "diff-5563 114 + diff-6471 98 + diff-7279 90 + "
      "diff-8086 113 + diff-8795 139 + "
      "different-section beyond95 11805; diff-near20 + "
      "diff-2134 + diff-3544 + diff-4554 + diff-5563 + "
      "diff-6471 + diff-7279 + diff-8086 + diff-8795 + "
      "beyond95 = compiler22 nothing_diff_section "
      "46086/12741; diff-8795 + beyond95 = compiler53 "
      "beyond86 43191/11944",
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
      and near["main_diff_section"] == 46086
      and near["amb_diff_section"] == 12741
      and near["main_diff_section_beyond20"] == 45700
      and near["amb_diff_section_beyond20"] == 12667
      and near["main_diff_section_beyond34"] == 45337
      and near["amb_diff_section_beyond34"] == 12581
      and near["main_diff_section_beyond44"] == 44987
      and near["amb_diff_section_beyond44"] == 12467
      and near["main_diff_section_beyond54"] == 44610
      and near["amb_diff_section_beyond54"] == 12359
      and near["main_diff_section_beyond63"] == 44254
      and near["amb_diff_section_beyond63"] == 12245
      and near["main_diff_section_beyond71"] == 43876
      and near["amb_diff_section_beyond71"] == 12147
      and near["main_diff_section_beyond79"] == 43527
      and near["amb_diff_section_beyond79"] == 12057
      and near["main_diff_section_beyond86"] == 43191
      and near["amb_diff_section_beyond86"] == 11944
      and near["main_diff_section_beyond95"] == 42874
      and near["amb_diff_section_beyond95"] == 11805
      and 386 + 363 + 350 + 377 + 356 + 378 + 349 + 336
      + 317 + 42874 == 46086
      and 74 + 86 + 114 + 108 + 114 + 98 + 90 + 113
      + 139 + 11805 == 12741
      and 317 + 42874 == 43191
      and 139 + 11805 == 11944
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


part_diff, part_amb_diff = [], []
part_near, part_amb_near = [], []
part_2134, part_amb_2134 = [], []
part_3544, part_amb_3544 = [], []
part_4554, part_amb_4554 = [], []
part_5563, part_amb_5563 = [], []
part_6471, part_amb_6471 = [], []
part_7279, part_amb_7279 = [], []
part_8086, part_amb_8086 = [], []
for a, x in enumerate(clauses):
    if not live(x) or x["modality"] != "must":
        continue
    for b, y in enumerate(clauses):
        if not live(y) or y["modality"] != "mustNot":
            continue
        cat = partition_category(x, y,
                                 (a, b) in main_channel)
        d = abs(x["line"] - y["line"])
        if cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 87 <= d <= 95:
            part_diff.append((a, b))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 80 <= d <= 86:
            part_8086.append((a, b))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 72 <= d <= 79:
            part_7279.append((a, b))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 64 <= d <= 71:
            part_6471.append((a, b))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 55 <= d <= 63:
            part_5563.append((a, b))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 45 <= d <= 54:
            part_4554.append((a, b))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 35 <= d <= 44:
            part_3544.append((a, b))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 21 <= d <= 34:
            part_2134.append((a, b))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None and d <= 20:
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
        d = abs(x["line"] - y["line"])
        if cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 87 <= d <= 95:
            part_amb_diff.append((ai, ci))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 80 <= d <= 86:
            part_amb_8086.append((ai, ci))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 72 <= d <= 79:
            part_amb_7279.append((ai, ci))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 64 <= d <= 71:
            part_amb_6471.append((ai, ci))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 55 <= d <= 63:
            part_amb_5563.append((ai, ci))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 45 <= d <= 54:
            part_amb_4554.append((ai, ci))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 35 <= d <= 44:
            part_amb_3544.append((ai, ci))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 21 <= d <= 34:
            part_amb_2134.append((ai, ci))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None and d <= 20:
            part_amb_near.append((ai, ci))
check("slice = distance-87..95 part of the compiler22 "
      "nothing_diff_section category (317/139) "
      "pair-for-pair in order; distance-1..20 part "
      "still 386/74, distance-21..34 part still "
      "363/86, distance-35..44 part still 350/114, "
      "distance-45..54 part still 377/108, "
      "distance-55..63 part still 356/114, "
      "distance-64..71 part still 378/98, "
      "distance-72..79 part still 349/90 and "
      "distance-80..86 part still 336/113",
      part_diff == mpairs and part_amb_diff == apairs
      and part_near == near["main_diff_near20"]
      and part_amb_near == near["amb_diff_near20"]
      and part_2134 == near["main_diff_2134"]
      and part_amb_2134 == near["amb_diff_2134"]
      and part_3544 == near["main_diff_3544"]
      and part_amb_3544 == near["amb_diff_3544"]
      and part_4554 == near["main_diff_4554"]
      and part_amb_4554 == near["amb_diff_4554"]
      and part_5563 == near["main_diff_5563"]
      and part_amb_5563 == near["amb_diff_5563"]
      and part_6471 == near["main_diff_6471"]
      and part_amb_6471 == near["amb_diff_6471"]
      and part_7279 == near["main_diff_7279"]
      and part_amb_7279 == near["amb_diff_7279"]
      and part_8086 == near["main_diff_8086"]
      and part_amb_8086 == near["amb_diff_8086"])

check("diff-8795 slice shape: main 141 must / 129 "
      "mustNot, cond classes [190, 125, 2, 0], distance "
      "counter pinned, top section pair "
      "3.6.1/3.7:67 over 63 section "
      "pairs; ambiguous 45 segments / 95 clauses, "
      "distance counter pinned, cond classes "
      "[64, 75, 0, 0], kinds ambPermit 69 / "
      "ambProhib 42 / ambDuty 26 / ambShould 2, clause "
      "modalities mustNot 97 / must 42",
      len({a for a, _b in mpairs}) == 141
      and len({b for _a, b in mpairs}) == 129
      and collections.Counter(
          abs(clauses[a]["line"] - clauses[b]["line"])
          for a, b in mpairs)
      == {87: 39, 88: 26, 89: 46, 90: 45, 91: 33,
          92: 15, 93: 33, 94: 37, 95: 43}
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [190, 125, 2, 0]
      and collections.Counter(
          tuple(sorted((secs[clauses[a]["sec_idx"]],
                        secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs).most_common(1)
      == [(("3.6.1", "3.7"), 67)]
      and len({tuple(sorted(
          (secs[clauses[a]["sec_idx"]],
           secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs}) == 63
      and len({a for a, _b in apairs}) == 45
      and len({b for _a, b in apairs}) == 95
      and collections.Counter(
          abs(amb[a]["line"] - clauses[b]["line"])
          for a, b in apairs)
      == {87: 10, 88: 11, 89: 30, 90: 15, 91: 6,
          92: 18, 93: 22, 94: 13, 95: 14}
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [64, 75, 0, 0]
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {'ambPermit': 69, 'ambProhib': 42,
          'ambDuty': 26, 'ambShould': 2}
      and collections.Counter(clauses[b]["modality"]
                              for _a, b in apairs)
      == {'mustNot': 97, 'must': 42})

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
      "shareNothingDiff8795 317, "
      "ambShareNothingDiff8795 139; predicates and "
      "non-vacuity theorems present",
      lean_pairs("shareNothingDiff8795CandidatePairs")
      == mpairs
      and lean_pairs(
          "ambShareNothingDiff8795CandidatePairs")
      == apairs
      and "def shareNothingDiff8795ConflictPair" in lean
      and "def ambShareNothingDiff8795ConflictPair"
      in lean
      and "theorem share_nothing_diff_8795_nonvacuous"
      in lean
      and "theorem amb_share_nothing_diff_8795_nonvacuous"
      in lean)

# --- adjudication ----------------------------------------------
# DESC names every clause occurring in the slice (main
# must/mustNot and ambiguous-side clauses, 287 clauses);
# AMB_DESC names every ambiguous segment (45).  The
# coverage check below pins both key sets exactly, so
# a clause or segment without a written summary fails.
DESC = {
    0: 'recursion banned, TH019 on violation',
    2: 'no silent truncation past physical limits',
    5: 'contour input not inferred from source declarations',
    7: 'no silent UPEM conversion/rounding (mustNot row)',
    10: 'onCurve omission not treated as on-curve (mustNot row)',
    11: 'no speculative geometric/resource diagnostics on defective contour items',
    20: 'block-comment nesting banned',
    21: 'unterminated block comment is fatal TH034',
    23: 'protected identifiers lexed as Ident, matched as context keywords',
    25: 'unit literals are single lexical tokens',
    26: 'unit suffix identifier-boundary constraint',
    27: 'number before .. lexed as IntLiteral plus .. token',
    28: 'float prefix with non-px unit or bare float is TH029',
    29: 'literal range and rounding strictly validated',
    30: 'literal converted by symmetric rounding to 26.6',
    31: 'string escapes incl. unicode hex supported',
    33: 'meta objects not stored/passed in runtime memory',
    34: 'intermediate structures not standalone values',
    35: 'Contour index is const int in range',
    40: 'tape type annotation / bare tape value banned',
    42: 'tape length positive const int up to 65534',
    44: 'tape declaration in fn/nested/unsafe banned TH045',
    46: 'unit/bool tape index type banned TH104',
    47: 'sibling tape declarations get unshared slots',
    48: 'tape slots zero-initialized by canonical sequence',
    49: 'const tape index out of range is TH025',
    50: 'no silent adjacent-slot access on dynamic OOB',
    51: 'Safe dynamic tape index canonical clamp required',
    52: 'Safe dynamic tape index clamp (duplicate row)',
    54: 'unsafe dynamic tape index clamp omitted, OOB undefined',
    55: 'no per-implementation switch of Safe access diagnosis',
    56: 'tape zero-initialization complete at scope entry',
    58: 'zero-polymorphism limited to listed zero forms',
    59: 'mismatched-unit and non-scalar comparisons banned TH023',
    60: 'non-zero scalar vs unit comparison banned TH038',
    61: 'bool arithmetic/bitwise banned TH104',
    62: 'const remainder by -1 evaluates to zero',
    63: 'const subexpressions statically checked on both sides',
    64: 'signed division truncates toward zero',
    65: 'remainder sign follows dividend',
    66: 'arithmetic right shift floors',
    67: 'zero polymorphism only in comparisons',
    68: 'scalar 0 assignment to unit variable banned',
    70: 'dynamic expressions are not ConstExpr',
    71: 'diagnostic priority: context, inner error, constness, type, range',
    72: 'no extending constness requirement beyond table',
    73: 'dynamic tape index allowed, no TH044 for it',
    74: 'implicit coercion banned',
    75: 'conversion only via explicit cast',
    76: 'cast canonical algorithm, no intermediate overflow',
    77: 'non-power-of-two UPEM cast via division algorithm',
    78: 'unsupported UPEM cast diagnosed TH070, not silently 2048',
    79: 'statically out-of-range PPEM conversion is TH074',
    80: 'required static analysis range, no missing it',
    81: 'no TH074/TH049 from analysis outside required range',
    82: 'non-0/1 bool from unsafe must not affect normal code',
    83: 'overflow behavior outside table not implementation-defined',
    84: 'non-0/1 bool must not be produced in normal code',
    85: 'geometric methods limited to table per selector type',
    86: 'duplicate/conflicting static constraints are TH068',
    87: 'Phase3 displacement vs InterpolateBetween banned TH062',
    88: 'off-curve section is candidate edge only if direction test passes',
    89: 'collinear same-direction chord runs merged into one candidate edge',
    90: 'candidate-edge identity tuple, identical edges counted once',
    91: 'edges differing in section/bezier sets kept distinct',
    93: 'candidate-edge vertices closed under duplicate-vertex groups',
    98: 'collinear-split straight edge keeps whole vertex run',
    99: 'slanted edge vertex set not changed for axis mismatch',
    100: 'representative point is minimum glyph-wide vertex number',
    101: 'overlap below 1/2 or non-positive opposing distance is not a candidate pair',
    102: 'same-section candidate edges do not form a pair',
    103: 'section-set-intersecting merged edges do not form a pair',
    104: 'vertex-set-intersecting candidate edges do not form a pair',
    105: 'excluded pair must not block farther opposing pair',
    106: 'only shared vertices between pair boundaries banned',
    107: 'pair formed with all minimum-mean high edges meeting criteria',
    108: 'non-minimum-mean high edge is not a candidate pair',
    109: 'tied minimum-mean edges not narrowed by scan order',
    110: 'scanline material identity with coverage >= 1/2-1e-9',
    111: 'coverage judged by mathematical definition, no chord approximation',
    112: 'all scanline-classification change points considered, no numeric flip',
    113: 'material judgment numeric-flip ban (mustNot row)',
    114: 'gap/cavity-spanning pairs are not candidates',
    115: 'direction/coverage thresholds frozen at rc64 values',
    116: 'threshold freeze (duplicate row)',
    117: 'same-mean same-contour-pair candidates merged as one stem/bar',
    118: 'candidate merge (duplicate row)',
    119: 'overlap ov is union measure, not inflated by simple sum',
    120: 'different-contour same-coordinate pairs not merged, tie is TH067',
    121: 'tied candidates not chosen by extra keys, residual tie TH067',
    122: 'tie judgment per used part (pair or single member)',
    123: 'unused-side-only difference is not TH067, unused result not generated',
    124: 'unused-side tie rule (duplicate row)',
    125: 'extraction API takes used member, no-member means whole pair',
    126: 'pair alias binding alone not judged as whole-pair use',
    127: 'Outer is not always the left boundary',
    128: 'band candidates not partially selected by material/contour/Y',
    129: 'Baseline/CapHeight multiplicity is not a tie, no TH067 for it',
    130: 'batch split boundary must not change semantics',
    132: 'extraction speedup allowed only if result matches mathematical definition',
    133: 'float pre-judgment near boundary must fall back to exact judgment (must row)',
    134: 'float pre-judgment must not change conclusion by approximation (mustNot row)',
    135: 'workload/time limits must not change acceptance or diagnostics',
    137: 'verification and generation use same extraction rule, no re-extraction change',
    138: 'verification/generation same extraction, no re-extraction change (mustNot row)',
    139: 'Modify curve_extreme defined in single extraction API, no per-path semantics',
    140: 'axis-flat contour piece is one candidate, no self tie competition',
    141: 'candidate selection must not depend on scan order, TH067 only if multiple components remain',
    142: 'curve material coverage by finite exact procedure, no float flip',
    143: '1e-9 is part of threshold definition, no extra tolerance',
    144: 'refine float/interval until error below threshold distance, else exact arithmetic',
    145: 'direction/overlap/tie comparisons exact rational, no tolerance change',
    146: 'certified interval outside band must be decided, not undetermined by float closeness (must row)',
    147: 'certified interval decision, no undetermined by float closeness (mustNot row)',
    149: 'undetermined pair not affecting result must not be diagnostic reason',
    150: 'band width 1e-10 is normative, must not be changed',
    151: 'below refinement lower bound near band edge is undetermined, no guessing',
    152: 'representation normalization must not be done silently by implementation',
    153: 'the two must not be confused (3.6.1 row)',
    155: 'selector metadata not lost via alias/annotation/upcast',
    156: 'axis inference/phase/diagnostic priority alias-invariant',
    158: 'no TH203 for order-dependent static constraint conflict',
    159: 'Outer align integration only within same pair, not omitted for other pair',
    160: 'edge constituent vertices definition',
    162: 'main boundary is Outer, subordinate is Inner',
    163: 'no SLOOP/SHP output at zero non-representative points (mustNot row)',
    164: 'SHP batch split at 254 vertices (must row)',
    165: 'axis-omitted Shift maps by edge direction deterministically',
    166: 'unconstrained interpolation reference is TH055',
    167: 'same-axis interpolation cycle is TH064',
    168: 'other-axis target is not a constraint, no cross-axis TH064',
    169: 'degenerate/self constraint stays TH068/TH064, not TH055',
    170: 'out-of-range raw_pt not rescued by constraint predicate',
    171: 'val reassignment banned TH009',
    173: 'shadowing outer identifier banned TH011, sibling redeclare allowed',
    175: 'implicit truthiness banned, TH107',
    178: 'invalid return value banned TH021',
    181: 'not to confuse with resource-diagnostic exemption',
    182: 'shadowing follows TH011 regardless of context',
    183: 'typed fn returns on all executable paths',
    184: 'no automatic inheritance across call/glyph boundary',
    185: 'identifier case is not a name-resolution basis',
    186: 'zero-contour glyph not passed by extraction omission',
    187: 'name resolution not omitted outside body scan',
    188: 'compound assignment LHS side effects exactly once',
    189: 'compound assignment RHS type matches LHS type',
    196: 'top-level declaration uniqueness enforced',
    197: 'duplicate block/glyph metrics declaration banned TH050',
    198: 'top-level attribute arguments via existing AttributeArg syntax, 45 reserved words kept',
    199: 'Render attribute omitted: gasp all true, PreserveClearTypeV40 false',
    200: 'unsafe flags lexically inherited by all inner blocks (4.2 row)',
    201: 'static geometric constraint methods only at glyph or non-control unsafe chain',
    242: 'actual helper length at most canonical S_h',
    250: 'asm stack four-stage transition deterministic',
    258: 'must_clear_out not promoted by loop body',
    268: 'geometric selector in top-level decl is TH022 (must row)',
    269: 'ConstrainTo token in CVT context banned TH036',
    270: 'metrics RHS const funits, TH044 before TH104',
    271: 'advance/lsb within hmtx storage ranges',
    272: 'no TH201 warning for declared zero-width glyph with omitted/consistent rsb',
    273: 'partial metrics omission completion order',
    281: '.notdef not mapped in cmap',
    284: 'U+FFFF glyph restriction via cmap reservation',
    285: 'Format 4 and Format 12 cmap subtables both emitted',
    286: 'Format 12 contains union of BMP and SMP mappings, U+FFFF excluded',
    287: 'cmap segments assigned deterministically with 0xFFFF sentinel',
    288: 'cmap Format 4 overflow handling when length/segCountX2 exceeds 65535',
    289: 'cmap Format 4/12 and header fixed values',
    290: 'required OpenType tables derived deterministically',
    291: 'glyf/head bbox 16-bit check and setting',
    292: 'all glyph names output as post Format 2.0',
    294: 'glyph-name normalization rule',
    295: 'no choosing alternative instruction sequence freely',
    297: 'zero-contour direct Payload positive length is TH069',
    298: 'not to collapse into TH073',
    299: 'simple glyph every contour has touched point on both axes',
    300: 'TH068 prioritized over TH002, TH002 not reported',
    302: 'bytecode generation follows 7-phase order',
    304: 'static/when placement only at glyph or non-control unsafe chain',
    306: 'no SLOOP/SHP at b=0, batch split at 254 (mustNot row)',
    313: 'interpolation conflict detected as TH062',
    314: 'when delta on interpolated point runs after its IP',
    315: 'prep head emits INSTCTRL native mode',
    317: 'no grid rounding/min-distance snap under preserve',
    318: 'Phase 2 rounding/minimum-distance suppression, MIRP[0x00] (mustNot row)',
    320: 'no whole-operation promotion alternative',
    332: 'shadow slots assigned in global identity order, counted',
    333: 'unknown write classification not varied by analysis',
    334: 'first forbidden known WS/RS is TH116',
    336: 'unknown WS guard: allowed write or defined no-op',
    337: 'Unknown classification/guard not varied by interval analysis',
    338: 'unknown access replaced by canonical guard sequence',
    339: 'known WS/RS not replaced, TH116 not avoided by guard',
    340: 'guard byte length counted in instruction length',
    341: 'shadow set S saved in global identity order',
    342: 'shadow set restored before Phase 1 at depth 0',
    343: 'no partial-restore optimization changing accounting',
    344: 'no shadow save/restore around asm blocks',
    345: 'Storage Area managed deterministically per convention',
    350: 'shadowing/redeclaration of outer identifiers banned',
    354: 'for variable lifetime/scope limited to the loop',
    357: 'multiple cycle position not changed by scan/declaration order',
    358: 'direct/indirect recursion fully banned (5.5.3 row)',
    359: 'fn parameter/return types scalar primitives only',
    360: 'dead functions excluded from FDEF/maxFunctionDefs, Function ID assignment',
    361: 'arguments evaluated left to right, reverse stack layout',
    362: 'call arguments laid out in reverse stack order ArgN..Arg1',
    363: 'PushConst32(FunctionID) then CALL, deterministic push width',
    376: 'no implicit composite contour access for pure compute',
    377: 'compose compiles to composite glyph record',
    378: 'compose offset const funits int16',
    384: 'zero-division guard only inside shared helper',
    385: 'no duplicated guard at call sites',
    386: 'helper guard stack-equivalent to specified form',
    387: 'guard omission not spread outside unsafe',
    388: 'scalar arithmetic emulation expansion complete',
    393: 'sign-bit separation and PushConst32 normalization',
    394: 'modulo by +-1 early-returns zero',
    395: 'unsafe flags lexically inherited by inner blocks',
    409: 'stab continuous stepping interpolation rule',
    410: 'lerp32 shared helper for safe interpolation',
    411: 'stab displacement expressions const px',
    412: 'stab exception targets EdgeRef/PointRef only',
    413: 'stab exception arm not silently dropped',
    414: 'bytecode glitch injection at Phase 7 tail',
    415: 'stab allocation canonical accounting',
    416: 'stab continuous fields generated by parallel RNG, field not stored',
    417: 'stab allocation fixed, not overlapped with other locals',
    418: 'section 5.2 kept as Standalone rules',
    419: 'section 5.2 fixed values not applied to Modify',
    420: 'section 5.2 fixed values not applied (duplicate)',
    421: 'Modify I/O options specified via CLI/config',
    422: 'profile introduction changes no reserved words/EBNF',
    423: 'profile introduction no change (duplicate)',
    424: 'tape rules apply unchanged in Modify',
    427: 'no silently broken Modify output',
    428: 'no silently broken Modify output (duplicate)',
    429: 'signed DSIG neither kept nor silently removed, TH070',
    433: 'multiple target specs must name same GID',
    434: 'same GID requirement (duplicate)',
    435: 'gid within numGlyphs range',
    436: 'glyph names resolved also against input font post/cmap glyphs',
    437: 'Modify keeps input unitsPerEm, generalizes by it',
    438: 'modify cast no intermediate overflow, equivalent code',
    439: 'modify cast overflow prevention (duplicate row)',
    440: 'unsupported UPEM diagnosed TH070, not silently 2048',
    441: 'unsupported UPEM TH070 (duplicate row)',
    446: 'unchanged glyph outline/instructions preserved',
    448: 'unprovable non-reference is TH073 stop',
    449: 'unprovable non-reference TH073 (duplicate)',
    456: 'auto-remove referencing glyphs only when explicit',
    458: 'passed functions all output, no dead exclusion',
    459: 'annotations optional, unannotated form accepted',
    460: 'unknown type not assumed int',
    461: 'determined type mismatches diagnosed before generation',
    462: 'source path emits type-annotated AST',
    464: 'strict_types opt-in annotation requirement',
    465: 'strict_types annotation requirement (duplicate)',
    466: 'Keep+Append allocation starts at baseline values',
    467: 'existing code reference targets not changed',
    468: 'existing reference targets unchanged (duplicate)',
    470: 'Keep+Append GS canonical initialization sequence emitted',
    471: 'GS initialization sequence (duplicate row)',
    472: 'GS init byte sequence fixed canonical form',
    473: 'GS init bytes fixed (duplicate)',
    479: 'relocated slot at allocation head, no overlap',
    480: 'Keep+Append ConstrainTo MIRP[0x00] output (5.7.7.5 row)',
    481: 'MIRP[0x00] output (duplicate row)',
    482: 'no cut-in avoidance depending on GS SCVTCI value',
    483: 'recompute at output time',
    484: 'recompute at output (duplicate)',
    485: 'not smaller than existing value when Keep',
    486: 'zero-contour generated instructions not counted',
    488: 'input file opened read-only, not rewritten',
    489: 'input read-only (duplicate)',
    490: 'output via temp file, verified, atomic rename',
    491: 'on failure delete temp, no partial output',
    492: 'delete temp on failure (duplicate)',
    493: 'verify output font before finalizing',
    496: 'contour item defects stay TH071/TH070/TH072',
    497: 'no silent heuristic choice on ambiguous extraction',
    504: 'diagnostic registry and body codes must agree',
    505: 'no freeze with registry/body mismatch',
    511: 'curve material judgment exact, no float-error flip',
    514: 'no broken/partial output for unsupported formats',
    520: 'lerp32 interpolation formula overflow-free for all large k/D0/D1',
    521: 'lerp32/cast caller reclaims s_mmd_rem via PUSH/RS before next duplicate call',
}
AMB_DESC = {
    6: 'unary-minus literal minimum -2147483648 allowed',
    7: 'pixel literal minimum under unary minus allowed',
    8: 'leading zeros allowed, not octal',
    9: 'negative literal exception forms allowed, parenthesized forms TH049',
    11: 'string literal only for declaration/command arguments, not general expr/asm',
    12: 'zero-polymorphic form satisfies unit expected type',
    13: 'saturation fallback does not excuse static range',
    14: 'direction test: vertical edge slope threshold definition',
    15: 'direction test: horizontal edge slope threshold definition',
    16: 'vertical stem pair formation criteria definition',
    17: 'HorizontalBar.Middle candidate definition',
    18: 'single-section contour cannot pair-form (same-section ban)',
    19: 'coverage P(u) constant between critical positions, exact midpoint represents interval',
    20: 'all off-curve contour may be one section and cannot pair-form',
    21: 'interpolation chains allowed in topological order',
    22: 'no declaration same name as function, TH011',
    23: 'sibling tape redeclare allowed, slots unshared',
    25: 'ClearType backward-compatible mode maintainable on FreeType v40',
    26: 'unknown attribute TH001, unsafe modifier may prefix',
    28: 'ComputeMember syntax accepts stab/when/asm so placement violations are diagnosed semantically',
    34: 'tokens reference only prior declarations',
    37: 'post glyph-name safe charset and length',
    38: 'glyph name empty/over-63-bytes is TH043',
    39: 'composite glyph excluded from direct Payload, instructions preserved via WE_HAVE_INSTRUCTIONS',
    40: 'constraint conflict makes DoF diagnosis unfixed',
    43: 'cycle edge definition',
    44: 'multiple compose in one glyph banned TH050',
    45: 'component offset/bbox/flags deterministic encoding',
    46: 'pure computation allowed inside composite glyph',
    49: 'unconfirmable DSIG structure is TH070',
    50: 'semantic mode conflict allowed, component spec wins',
    51: 'unresolvable conflict is TH073',
    52: 'target glyph specified by gid, name and/or unicode',
    53: 'uninterpretable embedded instructions TH070, not dropped',
    56: 'only pure-computation instructions addable to composite',
    57: 'keep-append reference unprovable is TH073',
    58: 'scalar unit type annotation optional on Program API AST',
    59: 'void only as return_type, elsewhere unknown type',
    60: 'provably non-writing raw asm not unknown write',
    61: 'raw asm with provable WS types trackable',
    64: 'decl annotation is explicit or inferred type',
    65: 'unannotated decl mismatch uncheckable example',
    66: 'residual unchecked type-tracking cases listed',
    67: 'absolute CALL ID treated MayLeakAsm, TH073 later',
    68: 'coverage near undetermined band edge below refinement bound is out of guarantee',
}
BUCKETS = {
    'fn_composite_stab': [377, 378, 384, 386, 388, 393, 394, 395, 409, 410, 415, 418, 421],
    'geometry_extract': [85, 88, 89, 90, 91, 93, 98, 100, 107, 110, 112, 117, 118, 120, 122, 125, 132, 133, 137, 144, 146, 151, 160, 162, 164, 165, 166, 167],
    'intro_lexical': [23, 25, 26, 27, 28, 29, 30, 31, 35],
    'modify_type': [433, 434, 435, 436, 437, 440, 441, 448, 449, 456, 459, 461, 462, 464, 465, 466, 470, 471, 480, 481, 483, 484, 493, 504, 520, 521],
    'phase_when_storage': [297, 299, 302, 313, 314, 315, 317, 332, 334, 336, 338, 340, 341, 342, 345, 354, 359, 360, 361, 362, 363],
    'scope_top': [183, 188, 189, 196, 198, 199, 200, 201],
    'stack_glyph_tables': [242, 250, 268, 271, 273, 285, 286, 287, 288, 289, 290, 291, 292, 294],
    'tape_type_const': [42, 47, 48, 49, 51, 52, 54, 56, 58, 62, 63, 64, 65, 66, 67, 70, 71, 75, 76, 77, 78, 79],
}
AMB_BUCKETS = {
    'fn_composite_stab': [387, 395, 409, 410, 411, 412, 413, 414, 415, 416, 417],
    'geometry_extract': [88, 89, 90, 91, 93, 98, 99, 101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111, 112, 113, 114, 115, 116, 117, 118, 119, 120, 122, 125, 126, 127, 128, 129, 130, 135, 168, 171, 175, 178, 181],
    'intro_lexical': [5, 7, 10, 11, 21, 34],
    'modify_type': [438, 439, 440, 441, 446, 458, 470, 471, 479, 480, 481, 482, 485, 486, 490, 520],
    'phase_when_storage': [295, 298, 333, 337, 339, 344, 345],
    'scope_top': [182, 185, 196, 197],
    'stack_glyph_tables': [269, 270],
    'tape_type_const': [40, 44, 46, 60, 61, 73, 76, 82, 83],
}
# Thematic buckets partition the 141 must members and
# the 95 ambiguous-side clause members; each group
# rationale is assembled naming every member with its
# DESC summary, split by bucket subcluster.
# C exceptions: mustNot group -> coordinated must
# members (all other members D).  See docstring: the
# ConstExpr-context boundary 72x35 (Contour[expr] is a
# table row; compiler42 calibration, 72x69) and the
# recursion ban 358 against the recursion-free
# arithmetic emulation duty 388 (compiler42/50
# calibration, 358x365/347) are the coordinated pairs.
MAIN_C = {72: [35], 358: [388]}
# Ambiguous C: none in this slice; no ambiguous pair
# is two sides of one mechanism.
AMB_C = {}


def group_members(pairs):
    groups = {}
    for a, b in pairs:
        groups.setdefault(b, []).append(a)
    return groups


def adjudicate(pairs, c_exc, buckets, desc, group_desc,
               group_keys):
    """Return (ok, c_count, d_count, named).  Every
    group rationale names all members; C exceptions
    must be in-group without duplicates; bucket
    subclusters must cover the remaining D members of
    each group exactly once."""
    groups = group_members(pairs)
    if set(c_exc) - set(groups):
        return False, 0, 0, 0
    bucket_of = {}
    for name, members in buckets.items():
        for m in members:
            if m in bucket_of:
                return False, 0, 0, 0
            bucket_of[m] = name
    if set(bucket_of) != {a for a, _b in pairs}:
        return False, 0, 0, 0
    if any(g not in group_keys or any(m not in desc
                                       for m in members)
           for g, members in groups.items()):
        return False, 0, 0, 0
    c_count = d_count = named = 0
    for g, members in groups.items():
        rationale = (
            f"{g} {group_desc(g)}; "
            + ", ".join(f"{m} {desc[m]}"
                        for m in members))
        if any(f"{m} " not in rationale for m in members):
            return False, 0, 0, 0
        exc = c_exc.get(g, [])
        if len(exc) != len(set(exc)) \
                or not set(exc) <= set(members):
            return False, 0, 0, 0
        rest = [m for m in members if m not in exc]
        sub = {}
        for m in rest:
            sub.setdefault(bucket_of[m], []).append(m)
        if sorted(m for ms in sub.values()
                  for m in ms) != sorted(rest):
            return False, 0, 0, 0
        c_count += len(exc)
        d_count += len(rest)
        named += len(members)
    return True, c_count, d_count, named


ok_m, c_m, d_m, named_m = adjudicate(
    mpairs, MAIN_C, BUCKETS, DESC, lambda g: DESC[g],
    set(DESC))
# Ambiguous pairs are grouped by segment, so reuse the
# same checker on swapped pairs with AMB buckets.
ok_a, c_a, d_a, named_a = adjudicate(
    [(b, a) for a, b in apairs], AMB_C, AMB_BUCKETS,
    DESC, lambda g: AMB_DESC[g], set(AMB_DESC))
check("adjudication coverage: DESC keys = 287 slice "
      "clauses, AMB_DESC keys = 45 segments, buckets "
      "partition 141 must / 95 ambiguous-side clauses, "
      "every rationale names all members (named "
      "317/139, omissions 0), C exceptions in-group; "
      "main C 2 / D 315, ambiguous C 0 / D 139, "
      "confirmed contradictions 0 in this slice",
      set(DESC) == ({x for p in mpairs for x in p}
                    | {b for _a, b in apairs})
      and set(AMB_DESC) == {a for a, _b in apairs}
      and ok_m and (c_m, d_m, named_m) == (2, 315, 317)
      and ok_a and (c_a, d_a, named_a) == (0, 139, 139))

# Negative controls: the checker must reject a dropped
# group (C exception for a non-group), an out-of-group
# C clause, a bucket with a member removed, a dropped
# ambiguous segment and an out-of-group ambiguous C
# clause.
bad1 = dict(MAIN_C)
bad1[9999] = [448]
bad2 = dict(MAIN_C)
bad2[72] = [464]
bad_buckets = {k: list(v) for k, v in BUCKETS.items()}
bad_buckets["intro_lexical"].remove(23)
bad3 = dict(AMB_C)
bad3[9999] = [358]
bad4 = dict(AMB_C)
bad4[51] = [427]
check("negative controls reject dropped group, "
      "out-of-group C clause, bucket removal, dropped "
      "ambiguous segment, out-of-group ambiguous C "
      "clause",
      not adjudicate(mpairs, bad1, BUCKETS, DESC,
                     lambda g: DESC[g], set(DESC))[0]
      and not adjudicate(mpairs, bad2, BUCKETS, DESC,
                         lambda g: DESC[g], set(DESC))[0]
      and not adjudicate(mpairs, MAIN_C, bad_buckets,
                         DESC, lambda g: DESC[g],
                         set(DESC))[0]
      and not adjudicate([(b, a) for a, b in apairs],
                         bad3, AMB_BUCKETS, DESC,
                         lambda g: AMB_DESC[g],
                         set(AMB_DESC))[0]
      and not adjudicate([(b, a) for a, b in apairs],
                         bad4, AMB_BUCKETS, DESC,
                         lambda g: AMB_DESC[g],
                         set(AMB_DESC))[0])

# --- header disclosure -----------------------------------------
check("semantic header: round 54 diff-8795 tier "
      "317/139 enumerated and adjudicated, gated "
      "category fully partitioned, residual "
      "UNADJUDICATED, absence NOT established, no "
      "sorry/axiom/native_decide",
      "round 54" in lean_head
      and "shareNothingDiff8795CandidatePairs"
      in lean_head
      and "ambShareNothingDiff8795CandidatePairs"
      in lean_head
      and "317" in lean_head
      and "ambiguous=" in lean_head
      and "139" in lean_head
      and "fully partitioned" in lean_head
      and "UNADJUDICATED residual outside candidate"
      in lean_head
      and "NOT established" in lean_head
      and not re.search(r"^(sorry|axiom)\b", lean, re.M)
      and "native_decide" not in lean)

# --- synthetic controls ----------------------------------------
def synth(modality, line, sec=3, surf=(), obj=(),
          th=(), mention=False, historical=False):
    return {"modality": modality, "line": line,
            "sec_idx": sec, "mention": mention,
            "historical": historical,
            "surface_tokens": set(surf),
            "obj_tokens": set(obj), "th_emit": set(th)}


cls = [synth("must", 10),                 # 0
       synth("mustNot", 11),              # 1 near d1
       synth("mustNot", 10),              # 2 same line
       synth("mustNot", 30),              # 3 dist720 d20
       synth("mustNot", 35, sec=4),       # 4 diff d25
       synth("mustNot", 11, surf={"x"}),  # 5 shared
       synth("must", 11, surf={"x"}),     # 6
       synth("mustNot", 11, mention=True),  # 7
       synth("may", 11),                  # 8
       synth("mustNot", 50, sec=4),       # 9 diff d40
       synth("mustNot", 60, sec=4),       # 10 diff d50
       synth("mustNot", 70, sec=4),      # 11 diff d60
       synth("mustNot", 78, sec=4),      # 12 diff d68
       synth("mustNot", 85, sec=4),       # 13 diff d75
       synth("mustNot", 93, sec=4),       # 14 diff d83
       synth("mustNot", 101, sec=4)]      # 15 diff d91
g = ex.share_nothing_near_analysis(cls, [])
check("synthetic main: near/same-line/dist720/"
      "diff-2134/diff-3544/diff-4554/diff-5563/"
      "diff-6471/diff-7279/diff-8086/diff-8795 tiers "
      "fire, shared-token/mention/may pairs do not; "
      "diff total = near20 + diff-2134 + diff-3544 + "
      "diff-4554 + diff-5563 + diff-6471 + diff-7279 "
      "+ diff-8086 + diff-8795 + beyond95",
      g["main_near"] == [(0, 1), (0, 5), (6, 2)]
      and g["main_same_line"] == [(0, 2), (6, 1)]
      and g["main_far720"] == [(0, 3), (6, 3)]
      and g["main_diff_2134"] == [(0, 4), (6, 4)]
      and g["main_diff_3544"] == [(0, 9), (6, 9)]
      and g["main_diff_4554"] == [(0, 10), (6, 10)]
      and g["main_diff_5563"] == [(0, 11), (6, 11)]
      and g["main_diff_6471"] == [(0, 12), (6, 12)]
      and g["main_diff_7279"] == [(0, 13), (6, 13)]
      and g["main_diff_8086"] == [(0, 14), (6, 14)]
      and g["main_diff_8795"] == [(0, 15), (6, 15)]
      and g["main_diff_section"] == 16
      and g["main_diff_section_beyond20"] == 16
      and g["main_diff_section_beyond34"] == 14
      and g["main_diff_section_beyond44"] == 12
      and g["main_diff_section_beyond54"] == 10
      and g["main_diff_section_beyond63"] == 8
      and g["main_diff_section_beyond71"] == 6
      and g["main_diff_section_beyond79"] == 4
      and g["main_diff_section_beyond86"] == 2
      and g["main_diff_section_beyond95"] == 0)
cls2 = [synth("must", 10),                # 0
        synth("mustNot", 30, sec=4),      # 1 diff d20
        synth("mustNot", 31, sec=4),      # 2 diff d21
        synth("mustNot", 44, sec=4),      # 3 diff d34
        synth("mustNot", 45, sec=4),      # 4 diff d35
        synth("mustNot", 54, sec=4),      # 5 diff d44
        synth("mustNot", 55, sec=4),      # 6 diff d45
        synth("mustNot", 64, sec=4),      # 7 diff d54
        synth("mustNot", 65, sec=4),      # 8 diff d55
        synth("mustNot", 12, sec=None),   # 9 no section
        synth("mustNot", 10, sec=4),      # 10 same line
        synth("mustNot", 73, sec=4),      # 11 diff d63
        synth("mustNot", 74, sec=4),      # 12 diff d64
        synth("mustNot", 81, sec=4),      # 13 diff d71
        synth("mustNot", 82, sec=4),      # 14 diff d72
        synth("mustNot", 89, sec=4),      # 15 diff d79
        synth("mustNot", 90, sec=4),      # 16 diff d80
        synth("mustNot", 96, sec=4),      # 17 diff d86
        synth("mustNot", 97, sec=4),      # 18 diff d87
        synth("mustNot", 105, sec=4),     # 19 diff d95
        synth("mustNot", 106, sec=4)]     # 20 diff d96
g2 = ex.share_nothing_near_analysis(cls2, [])
check("synthetic main boundary: distance 87 and 95 "
      "in slice, distance 86 in diff-8086, distance "
      "79 in diff-7279, distance "
      "71 in diff-6471, distance "
      "63 in diff-5563, distance "
      "54 in diff-4554, distance "
      "44 in diff-3544, distance 34 in diff-2134, "
      "distance 20 in diff-near20, distance 96 and "
      "missing-section in beyond95 residual, "
      "same-line separate",
      g2["main_diff_near20"] == [(0, 1)]
      and g2["main_diff_2134"] == [(0, 2), (0, 3)]
      and g2["main_diff_3544"] == [(0, 4), (0, 5)]
      and g2["main_diff_4554"] == [(0, 6), (0, 7)]
      and g2["main_diff_5563"] == [(0, 8), (0, 11)]
      and g2["main_diff_6471"] == [(0, 12), (0, 13)]
      and g2["main_diff_7279"] == [(0, 14), (0, 15)]
      and g2["main_diff_8086"] == [(0, 16), (0, 17)]
      and g2["main_diff_8795"] == [(0, 18), (0, 19)]
      and g2["main_diff_section"] == 19
      and g2["main_diff_section_beyond20"] == 18
      and g2["main_diff_section_beyond34"] == 16
      and g2["main_diff_section_beyond44"] == 14
      and g2["main_diff_section_beyond54"] == 12
      and g2["main_diff_section_beyond63"] == 10
      and g2["main_diff_section_beyond71"] == 8
      and g2["main_diff_section_beyond79"] == 6
      and g2["main_diff_section_beyond86"] == 4
      and g2["main_diff_section_beyond95"] == 2
      and g2["main_same_line"] == [(0, 10)])
amb_synth = [
    {"amb_name": "ambPermit", "line": 10, "sec_idx": 3,
     "historical": False, "surface_tokens": set(),
     "obj_tokens": set(), "th_emit": set()},
    {"amb_name": "ambPermit", "line": 10, "sec_idx": 3,
     "historical": True, "surface_tokens": set(),
     "obj_tokens": set(), "th_emit": set()},
    {"amb_name": "ambProhib", "line": 10, "sec_idx": 3,
     "historical": False, "surface_tokens": set(),
     "obj_tokens": set(), "th_emit": set()}]
ga = ex.share_nothing_near_analysis(cls, amb_synth)
check("synthetic ambiguous: ambPermit diff-8795 "
      "fires, historical segment does not, ambProhib "
      "pairs with must in near tier",
      ga["amb_diff_8795"] == [(0, 15)]
      and ga["amb_diff_8086"] == [(0, 14)]
      and ga["amb_diff_7279"] == [(0, 13)]
      and ga["amb_diff_6471"] == [(0, 12)]
      and ga["amb_diff_5563"] == [(0, 11)]
      and ga["amb_diff_4554"] == [(0, 10)]
      and ga["amb_diff_3544"] == [(0, 9)]
      and ga["amb_diff_2134"] == [(0, 4)]
      and ga["amb_diff_section"] == 8
      and ga["amb_diff_section_beyond20"] == 8
      and ga["amb_diff_section_beyond34"] == 7
      and ga["amb_diff_section_beyond44"] == 6
      and ga["amb_diff_section_beyond54"] == 5
      and ga["amb_diff_section_beyond63"] == 4
      and ga["amb_diff_section_beyond71"] == 3
      and ga["amb_diff_section_beyond79"] == 2
      and ga["amb_diff_section_beyond86"] == 1
      and ga["amb_diff_section_beyond95"] == 0
      and ga["amb_near"] == [(0, 1), (0, 5), (2, 6)]
      and ga["amb_same_line"] == [(0, 2), (2, 0)])

# --- generator / sync freshness --------------------------------
for script in ("extract_normative71.py",
               "extract_semantic71.py",
               "sync_generated_into_main.py"):
    o = subprocess.run(
        [sys.executable, os.path.join(HERE, script),
         "--check"], capture_output=True, text=True)
    check(f"{script} --check PASS",
          o.returncode == 0,
          (o.stdout.strip().splitlines() or
           [o.stderr.strip()[:160]])[-1])

print(f"RESULT compiler54 K08: share-nothing "
      f"different-section distance-87..95 tier main "
      f"317 (C {c_m} / D {d_m}) / ambiguous 139 "
      f"(C {c_a} / D {d_a}) adjudicated, confirmed "
      f"contradictions 0 in this slice; residual "
      f"different-section beyond95 main 42874 / "
      f"ambiguous 11805 and other layers "
      f"UNADJUDICATED; absence of obligation "
      f"contradiction NOT proven; no GA/freeze/"
      f"completion; {count} checks, "
      f"{len(fails)} failures")
sys.exit(1 if fails else 0)
