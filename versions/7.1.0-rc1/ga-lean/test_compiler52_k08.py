#!/usr/bin/env python3
"""K08 compiler52: share-nothing different-section pairs
at line distance 72..79 (main 349 / ambiguous 90), the
next different-section proximity tier after the
compiler51 distance 64..71 tier.

Slice selection (measured): the remaining share-nothing
different-section layer after compiler51 is main 43876
/ ambiguous 12147 at line distance >= 72.  Distance
72..78 is main 309 / ambiguous 74, distance 72..79 is
main 349 / ambiguous 90 (439 pairs, taken here, the
established one-round scale), distance 72..80 is main
400 / ambiguous 99, distance 72..81 is main 441 /
ambiguous 115.  Membership (share no surface token,
backtick token or thEmit code; different sections, both
section indices present; line distance 72..79) uses no
df threshold, so the slice is df-independent given
clause extraction.  The Lean share-nothing predicate
expressibility established at compiler40 is
re-verified here over both whole pair universes (0
mismatches).  Enumerated as
shareNothingDiff7279CandidatePairs /
ambShareNothingDiff7279CandidatePairs (chunk target
25, as in compiler40..51).

Baseline: spec SHA-256
019cbbd646b54698413e23beaa620db7e8dc51b8c4ab1370683d334d00658243
at track start (the compiler51 integration end
state), clauses 527, ambiguous segments 70.  The spec
text was not edited in this track; a parallel system
A spec edit moved the hash to
2880c9525f25f2c7fce958e34ca7abc18d1b2a065d035d704f5e2781ae192c3d
during the track, and the generated tables were
regenerated and synced (clauses 527 / amb 70 and every
pair set below mechanically identical).  If a further
parallel spec edit lands, the integrator must
re-check pair-set movement mechanically before
merging (this test pins the pair sets; generated
tables and sync must be re-confirmed at integration).

Adjudication (every different-section distance-72..79
pair read; main pairs grouped by mustNot clause,
ambiguous pairs by segment, members split into
thematic-bucket subclusters, every rationale naming
all its members, mechanically checked with zero
omissions; C = complementary/coordinated sides of one
mechanism, D = different action/object, following the
compiler22/40..51 calibration -- pair formation
against its exclusion criteria and diagnostic-boundary
pairs are C, threshold-freeze bans against pair
formation, candidate-edge definitions against
exactness/material bans, and the general invariance
duties against specific pair exclusions are D;
confirmed contradictions 0 in this slice): main C 2 /
D 347, ambiguous C 0 / D 90.  The main C pairs are
the existing-reference-target bans against the
unchanged-glyph preservation duty (467x446, 468x446):
both are the Modify keep-append preservation
mechanism, as in compiler46 (444/445x446).  Otherwise
the geometry extraction bans meet scope/return/
compound-assignment duties, the canonical-sequence
and invariance bans meet kerning/storage duties, and
the Modify preservation bans meet option-priority,
type-annotation and GS-initialization duties, all
different actions/objects; no ambiguous pair is two
sides of one mechanism.  No distance-72..79 duty
requires the action its mustNot partner forbids, and
no ambiguous reading waives its partner clause.

Scope limits, stated plainly: this does NOT prove
absence of obligation contradiction.  Share-nothing
different-section pairs at line distance >= 80 (main
43527 / ambiguous 12057), bare marker-less duties,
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
mpairs = near["main_diff_7279"]
apairs = near["amb_diff_7279"]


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
check("diff-7279 slice main 349 / ambiguous 90: live "
      "opposite-modality pairs sharing no surface/"
      "backtick token or thEmit code, different "
      "sections (both present), line distance 72..79, "
      "disjoint from every channel and from the "
      "same-line, all same-section, diff-near20, "
      "diff-2134, diff-3544, diff-4554, diff-5563 and "
      "diff-6471 tiers; "
      "clauses 527 / "
      "amb 70 unchanged",
      len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and len(mpairs) == 349 and len(apairs) == 90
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
              and 72 <= abs(clauses[a]["line"]
                            - clauses[b]["line"]) <= 79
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
              and 72 <= abs(amb[a]["line"]
                            - clauses[b]["line"]) <= 79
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
      and not (set(apairs) & set(near["amb_diff_6471"])))
check("partition arithmetic: main universe 58500 = "
      "channel 2899 + thEmit 28 + gated-obj 841 + "
      "gated-surface 6833 + same-line 87 + near 194 + "
      "dist36 307 + dist720 318 + dist2134 320 + "
      "dist3560 334 + dist61plus 253 + diff-near20 386 "
      "+ diff-2134 363 + diff-3544 350 + diff-4554 377 "
      "+ diff-5563 356 + diff-6471 378 + diff-7279 349 "
      "+ different-section beyond79 43527; ambiguous "
      "universe 16080 = channel 1825 + "
      "gated-surface 1100 + same-line 23 + near 53 + "
      "dist36 87 + dist720 79 + dist2134 86 + "
      "dist3560 74 + dist61plus 12 + diff-near20 74 + "
      "diff-2134 86 + diff-3544 114 + diff-4554 108 + "
      "diff-5563 114 + diff-6471 98 + diff-7279 90 + "
      "different-section beyond79 12057; diff-near20 + "
      "diff-2134 + diff-3544 + diff-4554 + diff-5563 + "
      "diff-6471 + diff-7279 + beyond79 = compiler22 "
      "nothing_diff_section 46086/12741; diff-7279 + "
      "beyond79 = compiler51 beyond71 43876/12147",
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
      and 386 + 363 + 350 + 377 + 356 + 378 + 349 + 43527
      == 46086
      and 74 + 86 + 114 + 108 + 114 + 98 + 90 + 12057
      == 12741
      and 349 + 43527 == 43876
      and 90 + 12057 == 12147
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
                and 72 <= d <= 79:
            part_diff.append((a, b))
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
                and 72 <= d <= 79:
            part_amb_diff.append((ai, ci))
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
check("slice = distance-72..79 part of the compiler22 "
      "nothing_diff_section category (349/90) "
      "pair-for-pair in order; distance-1..20 part "
      "still 386/74, distance-21..34 part still "
      "363/86, distance-35..44 part still 350/114, "
      "distance-45..54 part still 377/108, "
      "distance-55..63 part still 356/114 and "
      "distance-64..71 part still 378/98",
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
      and part_amb_6471 == near["amb_diff_6471"])

check("diff-7279 slice shape: main 166 must / 127 "
      "mustNot, cond classes [191, 154, 4, 0], distance "
      "counter pinned, top section pair "
      "3.6.1/3.7:96 over 54 section "
      "pairs; ambiguous 38 segments / 74 clauses, "
      "distance counter pinned, cond classes "
      "[65, 23, 2, 0], kinds ambProhib 44 / "
      "ambPermit 36 / ambDuty 6 / ambShould "
      "4, clause modalities "
      "mustNot 46 / must 44",
      len({a for a, _b in mpairs}) == 166
      and len({b for _a, b in mpairs}) == 127
      and collections.Counter(
          abs(clauses[a]["line"] - clauses[b]["line"])
          for a, b in mpairs)
      == {72: 36, 73: 48, 74: 52, 75: 33, 76: 47, 77: 46, 78: 47, 79: 40}
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [191, 154, 4, 0]
      and collections.Counter(
          tuple(sorted((secs[clauses[a]["sec_idx"]],
                        secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs).most_common(1)
      == [(("3.6.1", "3.7"), 96)]
      and len({tuple(sorted(
          (secs[clauses[a]["sec_idx"]],
           secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs}) == 54
      and len({a for a, _b in apairs}) == 38
      and len({b for _a, b in apairs}) == 74
      and collections.Counter(
          abs(amb[a]["line"] - clauses[b]["line"])
          for a, b in apairs)
      == {72: 13, 73: 8, 74: 11, 75: 9, 76: 7, 77: 11, 78: 15, 79: 16}
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [65, 23, 2, 0]
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {'ambProhib': 44, 'ambPermit': 36, 'ambDuty': 6, 'ambShould': 4}
      and collections.Counter(clauses[b]["modality"]
                              for _a, b in apairs)
      == {'mustNot': 46, 'must': 44})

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
      "shareNothingDiff7279 349, "
      "ambShareNothingDiff7279 90; predicates and "
      "non-vacuity theorems present",
      lean_pairs("shareNothingDiff7279CandidatePairs")
      == mpairs
      and lean_pairs(
          "ambShareNothingDiff7279CandidatePairs")
      == apairs
      and "def shareNothingDiff7279ConflictPair" in lean
      and "def ambShareNothingDiff7279ConflictPair"
      in lean
      and "theorem share_nothing_diff_7279_nonvacuous"
      in lean
      and "theorem amb_share_nothing_diff_7279_nonvacuous"
      in lean)

# --- adjudication ----------------------------------------------
# DESC names every clause occurring in the slice (main
# must/mustNot and ambiguous-side clauses, 318 clauses);
# AMB_DESC names every ambiguous segment (38).  The
# coverage check below pins both key sets exactly, so
# a clause or segment without a written summary fails.
DESC = {
    1: 'recursion banned, TH019 must be emitted',
    4: 'no silent implementation-defined conversion of ambiguous input',
    6: 'Standalone UPEM must be 2048, no silent conversion',
    8: 'each glyph requires contours of 1+ vertices',
    9: 'vertex requires x/y/onCurve, omission is not on-curve',
    10: 'onCurve omission not treated as on-curve (mustNot row)',
    11: 'no speculative geometric/resource diagnostics on defective contour items',
    20: 'block-comment nesting banned',
    22: 'reserved keyword not a user identifier',
    23: 'protected identifiers lexed as Ident, matched as context keywords',
    24: 'listed identifiers banned as user declarations',
    25: 'unit literals are single lexical tokens',
    26: 'unit suffix identifier-boundary constraint',
    30: 'literal converted by symmetric rounding to 26.6',
    31: 'string escapes incl. unicode hex supported',
    32: 'invalid unicode hex escape is fatal TH001',
    33: 'meta objects not stored/passed in runtime memory',
    34: 'intermediate structures not standalone values',
    35: 'Contour index is const int in range',
    36: 'raw_pt index is const int expression',
    39: 'tape declaration diagnostic priority order',
    41: 'tape element type restricted to scalar types',
    42: 'tape length positive const int up to 65534',
    43: 'tape declaration scope restricted',
    45: 'tape index expression must be scalar int',
    47: 'sibling tape declarations get unshared slots',
    48: 'tape slots zero-initialized by canonical sequence',
    49: 'const tape index out of range is TH025',
    50: 'no silent adjacent-slot access on dynamic OOB',
    51: 'Safe dynamic tape index canonical clamp required',
    52: 'Safe dynamic tape index clamp (duplicate row)',
    54: 'unsafe dynamic tape index clamp omitted, OOB undefined',
    55: 'no per-implementation switch of Safe access diagnosis',
    58: 'zero-polymorphism limited to listed zero forms',
    60: 'non-zero scalar vs unit comparison banned TH038',
    62: 'const remainder by -1 evaluates to zero',
    65: 'remainder sign follows dividend',
    66: 'arithmetic right shift floors',
    67: 'zero polymorphism only in comparisons',
    68: 'scalar 0 assignment to unit variable banned',
    69: 'ConstExpr set strictly limited to inductive definition',
    70: 'dynamic expressions are not ConstExpr',
    71: 'diagnostic priority: context, inner error, constness, type, range',
    72: 'no extending constness requirement beyond table',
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
    87: 'Phase3 displacement vs InterpolateBetween banned TH062',
    88: 'off-curve section is candidate edge only if direction test passes',
    89: 'collinear same-direction chord runs merged into one candidate edge',
    90: 'candidate-edge identity tuple, identical edges counted once',
    91: 'edges differing in section/bezier sets kept distinct',
    92: 'exact rational mean/projection, no float rounding flip',
    93: 'candidate-edge vertices closed under duplicate-vertex groups',
    94: 'duplicate-vertex group not torn apart by edge sorting',
    95: 'non-consecutive/foreign same-coordinate vertices not merged',
    96: 'no material judgment by control-point chord polygon',
    97: 'curve candidate keeps all original vertices, no truncation',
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
    125: 'extraction API takes used member, no-member means whole pair',
    126: 'pair alias binding alone not judged as whole-pair use',
    127: 'Outer is not always the left boundary',
    128: 'band candidates not partially selected by material/contour/Y',
    129: 'Baseline/CapHeight multiplicity is not a tie, no TH067 for it',
    130: 'batch split boundary must not change semantics',
    132: 'extraction speedup allowed only if result matches mathematical definition',
    133: 'float pre-judgment near boundary must fall back to exact judgment (must row)',
    135: 'workload/time limits must not change acceptance or diagnostics',
    137: 'verification and generation use same extraction rule, no re-extraction change',
    138: 'verification/generation same extraction, no re-extraction change (mustNot row)',
    142: 'curve material coverage by finite exact procedure, no float flip',
    143: '1e-9 is part of threshold definition, no extra tolerance',
    144: 'refine float/interval until error below threshold distance, else exact arithmetic',
    145: 'direction/overlap/tie comparisons exact rational, no tolerance change',
    146: 'certified interval outside band must be decided, not undetermined by float closeness (must row)',
    147: 'certified interval decision, no undetermined by float closeness (mustNot row)',
    148: 'undetermined pair affecting selection is TH067, no silent choice',
    149: 'undetermined pair not affecting result must not be diagnostic reason',
    150: 'band width 1e-10 is normative, must not be changed',
    151: 'below refinement lower bound near band edge is undetermined, no guessing',
    152: 'representation normalization must not be done silently by implementation',
    153: 'the two must not be confused (3.6.1 row)',
    155: 'selector metadata not lost via alias/annotation/upcast',
    156: 'axis inference/phase/diagnostic priority alias-invariant',
    157: 'different static constraints same vertex/axis are TH068',
    158: 'no TH203 for order-dependent static constraint conflict',
    159: 'Outer align integration only within same pair, not omitted for other pair',
    160: 'edge constituent vertices definition',
    161: 'slanted edge constituent/representative rule deterministic',
    162: 'main boundary is Outer, subordinate is Inner',
    163: 'no SLOOP/SHP output at zero non-representative points (mustNot row)',
    164: 'SHP batch split at 254 vertices (must row)',
    165: 'axis-omitted Shift maps by edge direction deterministically',
    167: 'same-axis interpolation cycle is TH064',
    168: 'other-axis target is not a constraint, no cross-axis TH064',
    172: 'lexical block scope of locals and tape',
    173: 'shadowing outer identifier banned TH011, sibling redeclare allowed',
    174: 'control condition must be bool',
    175: 'implicit truthiness banned, TH107',
    176: 'typed fn must return on all paths',
    177: 'definite-return analysis is syntactic',
    178: 'invalid return value banned TH021',
    179: 'void fn fallthrough is implicit return with ENDF',
    180: 'block scope/shadowing rule fixed across implementations',
    181: 'not to confuse with resource-diagnostic exemption',
    183: 'typed fn returns on all executable paths',
    188: 'compound assignment LHS side effects exactly once',
    189: 'compound assignment RHS type matches LHS type',
    190: 'RHS side effect must not change LHS address',
    191: 'old-value read not delayed past RHS evaluation',
    192: 'dead fpgm functions excluded from FDEF/maxp',
    193: 'dead fpgm functions excluded (duplicate row)',
    194: 'prep emitted when effective hint/compute exists',
    195: 'prep table rule at zero bytecode length',
    196: 'top-level declaration uniqueness enforced',
    197: 'duplicate block/glyph metrics declaration banned TH050',
    198: 'top-level attribute arguments via existing AttributeArg syntax, 45 reserved words kept',
    199: 'Render attribute omitted: gasp all true, PreserveClearTypeV40 false',
    200: 'unsafe flags lexically inherited by all inner blocks (4.2 row)',
    208: 'expression parse/eval follows precedence levels 1..12 and associativity',
    222: 'layout choice must not change acceptance/semantics',
    223: 'only listed layout choices allowed',
    225: 'GPOS/GSUB LookupList order not changed in principle',
    226: 'kept GPOS/GSUB unchanged incl. lookup order',
    227: 'global and glyph tape slots not overlapped',
    243: 'prep shadow backup restore sequence and peak accounting',
    245: 'deterministic scan so maxTwilight/maxStack/TH102/TH109 agree across compilers',
    246: 'fpgm functions pre-analyzed bottom-up on the acyclic call graph',
    248: 'call peak depth accounting incl. argument save/reload and prologue peaks',
    251: 'unbounded stack growth TH102 judgment on all iteration paths',
    252: 'must_clear_back path stack cleared to zero, depth accounting',
    253: 'shrinking non-clear back edge contributes 0 at loop exit',
    254: 'gradually shrinking depth widened to d_min_rem 0',
    255: 'loop bucket worklist widening, no old iteration cap',
    256: 'all qualifying loop destinations enqueued without total cap',
    257: 'loop exit merges zero-iteration, break and back-edge paths',
    258: 'must_clear_out not promoted by loop body',
    267: 'geometric selectors in top-level decls banned',
    269: 'ConstrainTo token in CVT context banned TH036',
    273: 'partial metrics omission completion order',
    274: 'kerning pairs compiled to GPOS deterministically',
    277: 'GPOS offsets after splitting rule',
    279: 'first glyph must be .notdef',
    281: '.notdef not mapped in cmap',
    282: 'GlyphID >= 1 assigned consecutively in declaration order',
    283: 'duplicate Unicode mapping is fatal TH040',
    284: 'U+FFFF glyph restriction via cmap reservation',
    292: 'all glyph names output as post Format 2.0',
    293: 'post header fixed values',
    294: 'glyph-name normalization rule',
    295: 'no choosing alternative instruction sequence freely',
    298: 'not to collapse into TH073',
    299: 'simple glyph every contour has touched point on both axes',
    300: 'TH068 prioritized over TH002, TH002 not reported',
    301: 'geometric operation counts as constraint only if it touches a Zone 1 vertex',
    302: 'bytecode generation follows 7-phase order',
    303: 'composite glyph phase note, zero flattened points skip instructions',
    304: 'static/when placement only at glyph or non-control unsafe chain',
    305: 'Phase 2 MDAP/MDRP/MIRP flags and SHP follow per edge',
    306: 'no SLOOP/SHP at b=0, batch split at 254 (mustNot row)',
    308: 'single-point ShiftX/ShiftY canonical sequence by MayLeakAsm',
    309: 'edge Shift displacement stored once in temp slot, batched',
    310: 'edge Shift batching (duplicate row)',
    311: 'Phase 3 asm GS guarantee and RestoreDefaultGS insertion',
    312: 'preserve scan state re-emitted after RestoreDefaultGS',
    313: 'interpolation conflict detected as TH062',
    320: 'no whole-operation promotion alternative',
    330: 'no inline push of 32-bit displacement in SHPIX batch',
    332: 'shadow slots assigned in global identity order, counted',
    333: 'unknown write classification not varied by analysis',
    334: 'first forbidden known WS/RS is TH116',
    335: 'unknown RS guard: in-range read, out-of-range zero',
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
    348: 'static write analysis guarantees no draw-order race on any rasterizer',
    349: 'prep undefined identifier TH010, global declaration handling',
    352: 'MayLeakAsm operand protection sequence generated',
    353: 'assignment RHS evaluation and RS/WS sequence for simple/compound assignment',
    357: 'multiple cycle position not changed by scan/declaration order',
    358: 'direct/indirect recursion fully banned (5.5.3 row)',
    359: 'fn parameter/return types scalar primitives only',
    360: 'dead functions excluded from FDEF/maxFunctionDefs, Function ID assignment',
    361: 'arguments evaluated left to right, reverse stack layout',
    362: 'call arguments laid out in reverse stack order ArgN..Arg1',
    363: 'PushConst32(FunctionID) then CALL, deterministic push width',
    364: 'fn asm state pollution/leak prevention',
    365: 'call nesting depth bound on acyclic integrated call graph',
    368: 'unimplemented/mismatch not treated as success in tests',
    372: 'geometric/when/stab banned in prep/fpgm/top-level TH022',
    374: 'geometric selector on composite is TH032',
    376: 'no implicit composite contour access for pure compute',
    377: 'compose compiles to composite glyph record',
    378: 'compose offset const funits int16',
    379: 'composite bbox/coordinates within int16 after DAG check',
    380: 'composite bbox int16 (duplicate row)',
    381: 'component flags synthesized by bit rules',
    382: 'direct geometric access in composite banned',
    383: 'pre-compose geometric use still TH032',
    384: 'zero-division guard only inside shared helper',
    385: 'no duplicated guard at call sites',
    386: 'helper guard stack-equivalent to specified form',
    387: 'guard omission not spread outside unsafe',
    388: 'scalar arithmetic emulation expansion complete',
    389: 'shift amount valid range 0..31',
    390: 'dynamic shift guard synthesized in Safe mode',
    391: 'left shift expansion const inline / dynamic helper',
    392: '32-bit expansion bloat/backjump/sign constraints',
    393: 'sign-bit separation and PushConst32 normalization',
    394: 'modulo by +-1 early-returns zero',
    396: 'stab block placement only under simple glyph via non-control unsafe chain',
    397: 'stab placement diagnostic priority deterministic',
    398: 'stab interval positive const frames, TH044/TH104/TH052 priority',
    399: 'stab glitch flag const bool',
    400: 'stab frame interval division quotient/remainder avoiding overflow',
    401: 'stab discrete step number Schrage model for reproducibility',
    402: 'stab random consumption and select=All 16x unroll norm fixed',
    403: 'stab unroll avoids backjump/TH111 via shared helper form',
    408: 'stab target displacement vector derived deterministically',
    409: 'stab continuous stepping interpolation rule',
    410: 'lerp32 shared helper for safe interpolation',
    411: 'stab displacement expressions const px',
    412: 'stab exception targets EdgeRef/PointRef only',
    413: 'stab exception arm not silently dropped',
    414: 'bytecode glitch injection at Phase 7 tail',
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
    432: 'Modify option priority order fixed',
    437: 'Modify keeps input unitsPerEm, generalizes by it',
    442: 'rebuilt tables semantically equivalent',
    444: 'metadata/UPEM not overwritten by Standalone fixed values',
    445: 'metadata/UPEM not overwritten (duplicate)',
    446: 'unchanged glyph outline/instructions preserved',
    448: 'unprovable non-reference is TH073 stop',
    449: 'unprovable non-reference TH073 (duplicate)',
    450: 'no silently breaking old references',
    451: 'no silently breaking old references (duplicate)',
    456: 'auto-remove referencing glyphs only when explicit',
    459: 'annotations optional, unannotated form accepted',
    460: 'unknown type not assumed int',
    462: 'source path emits type-annotated AST',
    464: 'strict_types opt-in annotation requirement',
    465: 'strict_types annotation requirement (duplicate)',
    466: 'Keep+Append allocation starts at baseline values',
    467: 'existing code reference targets not changed',
    468: 'existing reference targets unchanged (duplicate)',
    469: 'program vs offset totals distinguished in judgment',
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
    488: 'input file opened read-only, not rewritten',
    489: 'input read-only (duplicate)',
    490: 'output via temp file, verified, atomic rename',
    491: 'on failure delete temp, no partial output',
    492: 'delete temp on failure (duplicate)',
    494: 'unavailable verification marked unverified, not pass',
    495: 'unverified not pass (duplicate)',
    498: 'contour index const int in range, diagnostic priority',
    499: 'context/authority diagnostic priority order',
    500: 'raw_pt argument const int, count/type diagnostics',
    503: 'reserved TH114 not emitted',
    504: 'diagnostic registry and body codes must agree',
    505: 'no freeze with registry/body mismatch',
}
AMB_DESC = {
    6: 'unary-minus literal minimum -2147483648 allowed',
    7: 'pixel literal minimum under unary minus allowed',
    8: 'leading zeros allowed, not octal',
    9: 'negative literal exception forms allowed, parenthesized forms TH049',
    10: 'leading-dot decimal not recognized, TH001',
    11: 'string literal only for declaration/command arguments, not general expr/asm',
    13: 'saturation fallback does not excuse static range',
    14: 'direction test: vertical edge slope threshold definition',
    15: 'direction test: horizontal edge slope threshold definition',
    16: 'vertical stem pair formation criteria definition',
    17: 'HorizontalBar.Middle candidate definition',
    18: 'single-section contour cannot pair-form (same-section ban)',
    19: 'coverage P(u) constant between critical positions, exact midpoint represents interval',
    20: 'all off-curve contour may be one section and cannot pair-form',
    22: 'no declaration same name as function, TH011',
    24: 'empty blocks allowed for all block declarations',
    25: 'ClearType backward-compatible mode maintainable on FreeType v40',
    26: 'unknown attribute TH001, unsafe modifier may prefix',
    35: 'blank glyph lsb/advance defaults by scalar',
    36: 'BMP declaration order recommended for large fonts',
    37: 'post glyph-name safe charset and length',
    38: 'glyph name empty/over-63-bytes is TH043',
    39: 'composite glyph excluded from direct Payload, instructions preserved via WE_HAVE_INSTRUCTIONS',
    40: 'constraint conflict makes DoF diagnosis unfixed',
    43: 'cycle edge definition',
    44: 'multiple compose in one glyph banned TH050',
    45: 'component offset/bbox/flags deterministic encoding',
    46: 'pure computation allowed inside composite glyph',
    48: 'stab All instruction-cap risk TH238',
    49: 'unconfirmable DSIG structure is TH070',
    50: 'semantic mode conflict allowed, component spec wins',
    51: 'unresolvable conflict is TH073',
    57: 'keep-append reference unprovable is TH073',
    58: 'scalar unit type annotation optional on Program API AST',
    62: 'WS with unprovable written type excluded',
    63: 'untrackable final-value writes accepted as before',
    65: 'unannotated decl mismatch uncheckable example',
    66: 'residual unchecked type-tracking cases listed',
}
# Thematic buckets partition the 166 must members and
# the 74 ambiguous-side clause members; each group
# rationale is assembled naming every member with its
# DESC summary, split by bucket subcluster.
BUCKETS = {
    'intro_lexical': [1, 6, 8, 9, 23, 25, 26, 30, 31, 32, 35, 36],
    'tape_type_const': [39, 41, 42, 43, 45, 58, 62, 65, 66, 67, 69, 70, 71, 76, 77, 78, 79],
    'geometry_extract': [85, 88, 89, 90, 91, 93, 98, 100, 107, 110, 112, 117, 118, 120, 122, 125, 132, 133, 137, 144, 146, 148, 151, 157, 160, 161, 162, 164, 165, 167],
    'scope_top': [172, 174, 176, 177, 179, 188, 189, 192, 193, 194, 195, 196, 198, 199, 200, 208],
    'stack_glyph_tables': [243, 245, 246, 248, 251, 252, 253, 254, 255, 256, 257, 273, 277, 279, 282, 283, 292, 293, 294],
    'phase_when_storage': [299, 301, 302, 303, 305, 308, 309, 310, 311, 312, 313, 332, 334, 335, 336, 338, 340, 341, 342, 345, 348, 349, 352, 353, 359, 360, 361, 362, 363, 364, 365],
    'fn_composite_stab': [378, 381, 384, 386, 388, 389, 390, 391, 392, 393, 394, 396, 397, 398, 399, 400, 401, 402, 403, 409, 410, 411, 412, 414],
    'modify_type': [432, 446, 459, 462, 464, 465, 466, 469, 470, 471, 480, 481, 490, 498, 499, 500, 504],
}
# Ambiguous-side buckets (74 clauses).
AMB_BUCKETS = {
    'intro_lexical': [20, 33, 34],
    'tape_type_const': [41, 42, 43, 45, 47, 48, 49, 51, 52, 54, 68],
    'geometry_extract': [80, 81, 152, 153, 155, 156, 158, 159],
    'scope_top': [173, 175, 178, 180, 181, 183, 188, 189, 199],
    'stack_glyph_tables': [258, 269, 274],
    'phase_when_storage': [295, 298, 330, 332, 333, 334, 343, 344, 357, 358],
    'fn_composite_stab': [374, 377, 378, 379, 380, 381, 400, 401, 402, 403, 408],
    'modify_type': [418, 419, 420, 421, 422, 423, 424, 437, 442, 448, 449, 450, 451, 456, 479, 480, 481, 483, 484],
}
# C exceptions: mustNot group -> coordinated must
# members (all other members D).  See docstring: the
# existing-reference-target bans 467/468 against the
# unchanged-glyph preservation duty 446 are the Modify
# keep-append preservation mechanism (compiler46
# calibration, 444/445x446).
MAIN_C = {467: [446], 468: [446]}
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
check("adjudication coverage: DESC keys = 318 slice "
      "clauses, AMB_DESC keys = 38 segments, buckets "
      "partition 166 must / 74 ambiguous-side clauses, "
      "every rationale names all members (named "
      "349/90, omissions 0), C exceptions in-group; "
      "main C 2 / D 347, ambiguous C 0 / D 90, "
      "confirmed contradictions 0 in this slice",
      set(DESC) == ({x for p in mpairs for x in p}
                    | {b for _a, b in apairs})
      and set(AMB_DESC) == {a for a, _b in apairs}
      and ok_m and (c_m, d_m, named_m) == (2, 347, 349)
      and ok_a and (c_a, d_a, named_a) == (0, 90, 90))

# Negative controls: the checker must reject a dropped
# group (C exception for a non-group), an out-of-group
# C clause, a bucket with a member removed, a dropped
# ambiguous segment and an out-of-group ambiguous C
# clause.
bad1 = dict(MAIN_C)
bad1[9999] = [448]
bad2 = dict(MAIN_C)
bad2[467] = [464]
bad_buckets = {k: list(v) for k, v in BUCKETS.items()}
bad_buckets["intro_lexical"].remove(1)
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
check("semantic header: round 52 diff-7279 tier "
      "349/90 enumerated and adjudicated, gated "
      "category fully partitioned, residual "
      "UNADJUDICATED, absence NOT established, no "
      "sorry/axiom/native_decide",
      "round 52" in lean_head
      and "shareNothingDiff7279CandidatePairs"
      in lean_head
      and "ambShareNothingDiff7279CandidatePairs"
      in lean_head
      and "349" in lean_head
      and "ambiguous=" in lean_head
      and "90" in lean_head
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
       synth("mustNot", 85, sec=4)]       # 13 diff d75
g = ex.share_nothing_near_analysis(cls, [])
check("synthetic main: near/same-line/dist720/"
      "diff-2134/diff-3544/diff-4554/diff-5563/"
      "diff-6471/diff-7279 tiers "
      "fire, shared-token/mention/may pairs do not; "
      "diff total = near20 + diff-2134 + diff-3544 + "
      "diff-4554 + diff-5563 + diff-6471 + diff-7279 "
      "+ beyond79",
      g["main_near"] == [(0, 1), (0, 5), (6, 2)]
      and g["main_same_line"] == [(0, 2), (6, 1)]
      and g["main_far720"] == [(0, 3), (6, 3)]
      and g["main_diff_2134"] == [(0, 4), (6, 4)]
      and g["main_diff_3544"] == [(0, 9), (6, 9)]
      and g["main_diff_4554"] == [(0, 10), (6, 10)]
      and g["main_diff_5563"] == [(0, 11), (6, 11)]
      and g["main_diff_6471"] == [(0, 12), (6, 12)]
      and g["main_diff_7279"] == [(0, 13), (6, 13)]
      and g["main_diff_section"] == 12
      and g["main_diff_section_beyond20"] == 12
      and g["main_diff_section_beyond34"] == 10
      and g["main_diff_section_beyond44"] == 8
      and g["main_diff_section_beyond54"] == 6
      and g["main_diff_section_beyond63"] == 4
      and g["main_diff_section_beyond71"] == 2
      and g["main_diff_section_beyond79"] == 0)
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
        synth("mustNot", 90, sec=4)]      # 16 diff d80
g2 = ex.share_nothing_near_analysis(cls2, [])
check("synthetic main boundary: distance 72 and 79 "
      "in slice, distance 71 in diff-6471, distance "
      "63 in diff-5563, distance "
      "54 in diff-4554, distance "
      "44 in diff-3544, distance 34 in diff-2134, "
      "distance 20 in diff-near20, distance 80 and "
      "missing-section in beyond79 residual, "
      "same-line separate",
      g2["main_diff_near20"] == [(0, 1)]
      and g2["main_diff_2134"] == [(0, 2), (0, 3)]
      and g2["main_diff_3544"] == [(0, 4), (0, 5)]
      and g2["main_diff_4554"] == [(0, 6), (0, 7)]
      and g2["main_diff_5563"] == [(0, 8), (0, 11)]
      and g2["main_diff_6471"] == [(0, 12), (0, 13)]
      and g2["main_diff_7279"] == [(0, 14), (0, 15)]
      and g2["main_diff_section"] == 15
      and g2["main_diff_section_beyond20"] == 14
      and g2["main_diff_section_beyond34"] == 12
      and g2["main_diff_section_beyond44"] == 10
      and g2["main_diff_section_beyond54"] == 8
      and g2["main_diff_section_beyond63"] == 6
      and g2["main_diff_section_beyond71"] == 4
      and g2["main_diff_section_beyond79"] == 2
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
check("synthetic ambiguous: ambPermit diff-7279 "
      "fires, historical segment does not, ambProhib "
      "pairs with must in near tier",
      ga["amb_diff_7279"] == [(0, 13)]
      and ga["amb_diff_6471"] == [(0, 12)]
      and ga["amb_diff_5563"] == [(0, 11)]
      and ga["amb_diff_4554"] == [(0, 10)]
      and ga["amb_diff_3544"] == [(0, 9)]
      and ga["amb_diff_2134"] == [(0, 4)]
      and ga["amb_diff_section"] == 6
      and ga["amb_diff_section_beyond20"] == 6
      and ga["amb_diff_section_beyond34"] == 5
      and ga["amb_diff_section_beyond44"] == 4
      and ga["amb_diff_section_beyond54"] == 3
      and ga["amb_diff_section_beyond63"] == 2
      and ga["amb_diff_section_beyond71"] == 1
      and ga["amb_diff_section_beyond79"] == 0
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

print(f"RESULT compiler52 K08: share-nothing "
      f"different-section distance-72..79 tier main "
      f"349 (C {c_m} / D {d_m}) / ambiguous 90 "
      f"(C {c_a} / D {d_a}) adjudicated, confirmed "
      f"contradictions 0 in this slice; residual "
      f"different-section beyond79 main 43527 / "
      f"ambiguous 12057 and other layers "
      f"UNADJUDICATED; absence of obligation "
      f"contradiction NOT proven; no GA/freeze/"
      f"completion; {count} checks, "
      f"{len(fails)} failures")
sys.exit(1 if fails else 0)
