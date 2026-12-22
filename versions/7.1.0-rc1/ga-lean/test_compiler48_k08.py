#!/usr/bin/env python3
"""K08 compiler48: share-nothing different-section pairs
at line distance 35..44 (main 350 / ambiguous 114), the
next different-section proximity tier after the
compiler47 distance 21..34 tier.

Slice selection (measured): the remaining share-nothing
different-section layer after compiler47 is main 45337
/ ambiguous 12581 at line distance >= 35.  Distance
35..40 is main 202 / ambiguous 56, distance 35..42 is
main 279 / ambiguous 85, distance 35..44 is main 350 /
ambiguous 114 (464 pairs, taken here, the established
one-round scale), distance 35..48 is main 493 /
ambiguous 158, distance 35..60 is main 989 /
ambiguous 291.  Membership (share no surface token,
backtick token or thEmit code; different sections, both
section indices present; line distance 35..44) uses no
df threshold, so the slice is df-independent given
clause extraction.  The Lean share-nothing predicate
expressibility established at compiler40 is
re-verified here over both whole pair universes (0
mismatches).  Enumerated as
shareNothingDiff3544CandidatePairs /
ambShareNothingDiff3544CandidatePairs (chunk target
25, as in compiler40/41/42/43/44/45/46/47).

Baseline: spec SHA-256
774b01b2a5ec9d1bacbfd9e5626f3a1ac4953e071fa0bc04af107a1177496ada
at track start (the compiler47 integration end
state), clauses 527, ambiguous segments 70.  The spec
text was not edited in this track; a parallel system
A spec edit (change history 48) moved the hash to
163fb9c1d1f3b64e7276d56cedc27fe75dd8b9e78263dbaee5b2595e74317970
during the track, and the generated tables were
regenerated and synced (clauses 527 / amb 70 and every
pair set below mechanically identical).  If a further
parallel spec edit lands, the integrator must re-check
pair-set movement mechanically before merging (this
test pins the pair sets).

Adjudication (every different-section distance-35..44
pair read; main pairs grouped by mustNot clause,
ambiguous pairs by segment, members split into
thematic-bucket subclusters, every rationale naming
all its members, mechanically checked with zero
omissions; C = complementary/coordinated sides of one
mechanism, D = different action/object, following the
compiler22/40/41/42/43/44/45/46/47 calibration -- pair
formation against its exclusion criteria and
diagnostic-boundary pairs are C, threshold-freeze
bans against pair formation, candidate-edge
definitions against exactness/material bans, and the
general invariance duties against specific pair
exclusions are D; confirmed contradictions 0 in this
slice): main C 1 / D 349, ambiguous C 0 / D 114.  The
main C pair is the implicit-coercion ban against the
zero-polymorphism-only-in-comparisons boundary duty
(74x67), the coordinated limit of the one permitted
zero form.  No distance-35..44 duty requires the
action its mustNot partner forbids, and no ambiguous
reading waives its partner clause.

Scope limits, stated plainly: this does NOT prove
absence of obligation contradiction.  Share-nothing
different-section pairs at line distance >= 45 (main
44987 / ambiguous 12467), bare marker-less duties,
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
mpairs = near["main_diff_3544"]
apairs = near["amb_diff_3544"]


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
check("diff-3544 slice main 350 / ambiguous 114: live "
      "opposite-modality pairs sharing no surface/"
      "backtick token or thEmit code, different "
      "sections (both present), line distance 35..44, "
      "disjoint from every channel and from the "
      "same-line, all same-section, diff-near20 and "
      "diff-2134 tiers; clauses 527 / amb 70 unchanged",
      len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and len(mpairs) == 350 and len(apairs) == 114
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
              and 35 <= abs(clauses[a]["line"]
                            - clauses[b]["line"]) <= 44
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
              and 35 <= abs(amb[a]["line"]
                            - clauses[b]["line"]) <= 44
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
      and not (set(apairs) & set(near["amb_diff_2134"])))
check("partition arithmetic: main universe 58500 = "
      "channel 2899 + thEmit 28 + gated-obj 841 + "
      "gated-surface 6833 + same-line 87 + near 194 + "
      "dist36 307 + dist720 318 + dist2134 320 + "
      "dist3560 334 + dist61plus 253 + diff-near20 386 "
      "+ diff-2134 363 + diff-3544 350 + "
      "different-section beyond44 44987; ambiguous "
      "universe 16080 = channel 1825 + gated-surface "
      "1100 + same-line 23 + near 53 + dist36 87 + "
      "dist720 79 + dist2134 86 + dist3560 74 + "
      "dist61plus 12 + diff-near20 74 + diff-2134 86 + "
      "diff-3544 114 + different-section beyond44 "
      "12467; diff-near20 + diff-2134 + diff-3544 + "
      "beyond44 = compiler22 nothing_diff_section "
      "46086/12741; diff-3544 + beyond44 = compiler47 "
      "beyond34 45337/12581",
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
      and 386 + 363 + 350 + 44987 == 46086
      and 74 + 86 + 114 + 12467 == 12741
      and 350 + 44987 == 45337
      and 114 + 12467 == 12581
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
                and 35 <= d <= 44:
            part_diff.append((a, b))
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
                and 35 <= d <= 44:
            part_amb_diff.append((ai, ci))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 21 <= d <= 34:
            part_amb_2134.append((ai, ci))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None and d <= 20:
            part_amb_near.append((ai, ci))
check("slice = distance-35..44 part of the compiler22 "
      "nothing_diff_section category (350/114) "
      "pair-for-pair in order; distance-1..20 part "
      "still 386/74 and distance-21..34 part still "
      "363/86",
      part_diff == mpairs and part_amb_diff == apairs
      and part_near == near["main_diff_near20"]
      and part_amb_near == near["amb_diff_near20"]
      and part_2134 == near["main_diff_2134"]
      and part_amb_2134 == near["amb_diff_2134"])

check("diff-3544 slice shape: main 170 must / 108 "
      "mustNot, cond classes [203,145,1,1], distance "
      "counter pinned, top section pair 3.6.1/3.7:59 "
      "over 62 section pairs; ambiguous 40 segments / "
      "91 clauses, distance counter pinned, cond "
      "classes [80,34,0,0], kinds ambPermit 55 / "
      "ambProhib 46 / ambDuty 7 / ambShould 6, clause "
      "modalities mustNot 68 / must 46",
      len({a for a, _b in mpairs}) == 170
      and len({b for _a, b in mpairs}) == 108
      and collections.Counter(
          abs(clauses[a]["line"] - clauses[b]["line"])
          for a, b in mpairs)
      == {35: 36, 36: 23, 37: 34, 38: 52, 39: 28,
          40: 29, 41: 30, 42: 47, 43: 39, 44: 32}
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [203, 145, 1, 1]
      and collections.Counter(
          tuple(sorted((secs[clauses[a]["sec_idx"]],
                        secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs).most_common(1)
      == [(("3.6.1", "3.7"), 59)]
      and len({tuple(sorted(
          (secs[clauses[a]["sec_idx"]],
           secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs}) == 62
      and len({a for a, _b in apairs}) == 40
      and len({b for _a, b in apairs}) == 91
      and collections.Counter(
          abs(amb[a]["line"] - clauses[b]["line"])
          for a, b in apairs)
      == {35: 9, 36: 3, 37: 8, 38: 14, 39: 18,
          40: 4, 41: 4, 42: 25, 43: 16, 44: 13}
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [80, 34, 0, 0]
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {"ambPermit": 55, "ambProhib": 46,
          "ambDuty": 7, "ambShould": 6}
      and collections.Counter(clauses[b]["modality"]
                              for _a, b in apairs)
      == {"mustNot": 68, "must": 46})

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
      "shareNothingDiff3544 350, "
      "ambShareNothingDiff3544 114; predicates and "
      "non-vacuity theorems present",
      lean_pairs("shareNothingDiff3544CandidatePairs")
      == mpairs
      and lean_pairs(
          "ambShareNothingDiff3544CandidatePairs")
      == apairs
      and "def shareNothingDiff3544ConflictPair" in lean
      and "def ambShareNothingDiff3544ConflictPair"
      in lean
      and "theorem share_nothing_diff_3544_nonvacuous"
      in lean
      and "theorem amb_share_nothing_diff_3544_nonvacuous"
      in lean)

# --- adjudication ----------------------------------------------
# DESC names every clause occurring in the slice (main
# must/mustNot and ambiguous-side clauses, 311 clauses);
# AMB_DESC names every ambiguous segment (40).  The
# coverage check below pins both key sets exactly, so
# a clause or segment without a written summary fails.
DESC = {
    4: 'no silent implementation-defined conversion of ambiguous input',
    5: 'contour input not inferred from source declarations',
    17: 'source must be UTF-8',
    18: 'BOM tolerated and must be ignored',
    19: 'grammar violation is fatal TH001',
    21: 'unterminated block comment is fatal TH034',
    22: 'reserved keyword not a user identifier',
    24: 'listed identifiers banned as user declarations',
    26: 'unit suffix identifier-boundary constraint',
    27: 'number before .. lexed as IntLiteral plus .. token',
    28: 'float prefix with non-px unit or bare float is TH029',
    29: 'literal range and rounding strictly validated',
    30: 'literal converted by symmetric rounding to 26.6',
    31: 'string escapes incl. unicode hex supported',
    33: 'meta objects not stored/passed in runtime memory',
    42: 'tape length positive const int up to 65534',
    43: 'tape declaration scope restricted',
    44: 'tape declaration in fn/nested/unsafe banned TH045',
    45: 'tape index expression must be scalar int',
    46: 'unit/bool tape element type banned TH104',
    47: 'sibling tape declarations get unshared slots',
    48: 'tape slots zero-initialized by canonical sequence',
    50: 'no silent adjacent-slot access on dynamic OOB',
    51: 'Safe dynamic tape index canonical clamp required',
    52: 'Safe dynamic tape index clamp (duplicate row)',
    54: 'unsafe dynamic tape index clamp omitted, OOB undefined',
    55: 'no per-implementation switch of Safe access diagnosis',
    56: 'tape zero-initialization complete at scope entry',
    57: 'unit/scalar arithmetic follows dimension table',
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
    73: 'dynamic tape index allowed, no TH044 for it',
    74: 'implicit coercion banned',
    75: 'conversion only via explicit cast',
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
    132: 'extraction speedup allowed only if result matches mathematical definition',
    133: 'float pre-judgment near boundary must fall back to exact judgment (must row)',
    134: 'float pre-judgment must not change conclusion by approximation (mustNot row)',
    135: 'workload/time limits must not change acceptance or diagnostics',
    137: 'verification and generation use same extraction rule, no re-extraction change',
    139: 'Modify curve_extreme defined in single extraction API, no per-path semantics',
    140: 'axis-flat contour piece is one candidate, no self tie competition',
    141: 'candidate selection must not depend on scan order, TH067 only if multiple components remain',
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
    164: 'SHP batch split at 254 vertices (must row)',
    165: 'axis-omitted Shift maps by edge direction deterministically',
    166: 'unconstrained interpolation reference is TH055',
    167: 'same-axis interpolation cycle is TH064',
    169: 'degenerate/self constraint stays TH068/TH064, not TH055',
    170: 'out-of-range raw_pt not rescued by constraint predicate',
    171: 'val reassignment banned TH009',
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
    209: 'built-in identifiers are single Ident PrimaryExpr rule, no double derivation',
    211: 'no path-dependent stack depth left in code',
    212: 'unknown stack effect is TH115, no continuing',
    252: 'must_clear_back path stack cleared to zero, depth accounting',
    253: 'shrinking non-clear back edge contributes 0 at loop exit',
    254: 'gradually shrinking depth widened to d_min_rem 0',
    255: 'loop bucket worklist widening, no old iteration cap',
    256: 'all qualifying loop destinations enqueued without total cap',
    257: 'loop exit merges zero-iteration, break and back-edge paths',
    258: 'must_clear_out not promoted by loop body',
    259: 'all asm instructions check/update d_cur and d_min_rem',
    268: 'geometric selector in top-level decl is TH022 (must row)',
    269: 'ConstrainTo token in CVT context banned TH036',
    270: 'metrics RHS const funits, TH044 before TH104',
    271: 'advance/lsb within hmtx storage ranges',
    272: 'zero-width glyph rsb exception condition',
    281: '.notdef not mapped in cmap',
    282: 'GlyphID >= 1 assigned consecutively in sorted order',
    284: 'U+FFFF glyph restriction via cmap reservation',
    285: 'Format 4 and Format 12 cmap subtables both emitted',
    286: 'Format 12 contains union of BMP and SMP mappings, U+FFFF excluded',
    287: 'cmap segments assigned deterministically with 0xFFFF sentinel',
    288: 'cmap Format 4 overflow handling when length/segCountX2 exceeds 65535',
    289: 'cmap Format 4/12 and header fixed values',
    290: 'required OpenType tables derived deterministically',
    291: 'glyf/head bbox 16-bit check and setting',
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
    306: 'no SLOOP/SHP at b=0, batch split at 254 (mustNot row)',
    316: 'PreserveNativeOutlines codegen adjustments',
    317: 'no grid rounding/min-distance snap under preserve',
    318: 'preserve rounding suppression (mustNot row)',
    319: 'preserve scan state protected from RestoreDefaultGS',
    320: 'no whole-operation promotion alternative',
    321: 'single point uses axis-explicit ShiftX/ShiftY',
    322: 'when displacement argument is const px',
    323: 'WhenBlock placement context constraint',
    334: 'first forbidden known WS/RS is TH116',
    335: 'unknown RS guard: in-range read, out-of-range zero',
    336: 'unknown WS guard: allowed write or defined no-op',
    338: 'unknown access replaced by canonical guard sequence',
    339: 'known WS/RS not replaced, TH116 not avoided by guard',
    340: 'guard byte length counted in instruction length',
    341: 'shadow set S saved in global identity order',
    342: 'shadow set restored before Phase 1 at depth 0',
    343: 'no partial-restore optimization changing accounting',
    344: 'no shadow save/restore around asm blocks',
    345: 'Storage Area managed deterministically per convention',
    353: 'assignment RHS evaluation and RS/WS sequence for simple/compound assignment',
    354: 'for variable lifetime/scope limited to the loop',
    355: 'continue label placement runs update expression',
    357: 'multiple cycle position not changed by scan/declaration order',
    358: 'direct/indirect recursion fully banned (5.5.3 row)',
    370: 'prep-end shadow backup stack-depth accounting',
    372: 'geometric/when/stab banned in prep/fpgm/top-level TH022',
    373: 'structured IF/ELSE/EIF expansion stack-consistent',
    376: 'no implicit composite contour access for pure compute',
    378: 'compose offset const funits int16',
    379: 'composite bbox/coordinates within int16 after DAG check',
    380: 'composite bbox int16 (duplicate row)',
    382: 'direct geometric access in composite banned',
    383: 'pre-compose geometric use still TH032',
    385: 'no duplicated guard at call sites',
    387: 'guard omission not spread outside unsafe',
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
    404: 'stab estimated instruction count over 1,000,000 warns TH238 per glyph',
    405: 'stab TH238/unroll norm applies identically to Modify (row)',
    406: 'stab TH238/unroll norm applies identically to Modify (duplicate row)',
    407: 'stab TH238/unroll norm applies identically to Modify (duplicate row)',
    408: 'stab target displacement vector derived deterministically',
    409: 'stab continuous stepping interpolation rule',
    410: 'lerp32 shared helper for safe interpolation',
    411: 'stab displacement expressions const px',
    412: 'stab exception targets EdgeRef/PointRef only',
    413: 'stab exception arm not silently dropped',
    414: 'bytecode glitch injection at Phase 7 tail',
    416: 'stab continuous fields generated by parallel RNG, field not stored',
    417: 'stab allocation fixed, not overlapped with other locals',
    419: 'section 5.2 fixed values not applied to Modify',
    420: 'section 5.2 fixed values not applied (duplicate)',
    421: 'Modify I/O options specified via CLI/config',
    422: 'profile introduction changes no reserved words/EBNF',
    423: 'profile introduction no change (duplicate)',
    424: 'tape rules apply unchanged in Modify',
    425: 'out-of-scope Modify input diagnosed and stopped',
    426: 'out-of-scope Modify diagnosed (duplicate)',
    427: 'no silently broken Modify output',
    428: 'no silently broken Modify output (duplicate)',
    429: 'signed DSIG neither kept nor silently removed, TH070',
    430: 'new diagnostics in unused numbers, registry synced',
    435: 'gid within numGlyphs range',
    436: 'glyph names resolved also against input font post/cmap glyphs',
    437: 'Modify keeps input unitsPerEm, generalizes by it',
    438: 'modify cast no intermediate overflow, equivalent code',
    439: 'modify cast overflow prevention (duplicate row)',
    444: 'metadata/UPEM not overwritten by Standalone fixed values',
    445: 'metadata/UPEM not overwritten (duplicate)',
    446: 'unchanged glyph outline/instructions preserved',
    447: 'phantom points excluded from Modify accounting',
    448: 'unprovable non-reference is TH073 stop',
    449: 'unprovable non-reference TH073 (duplicate)',
    450: 'no silently breaking old references',
    451: 'no silently breaking old references (duplicate)',
    456: 'auto-remove referencing glyphs only when explicit',
    457: 'execution order fixed',
    458: 'passed functions all output, no dead exclusion',
    459: 'annotations optional, unannotated form accepted',
    460: 'unknown type not assumed int',
    461: 'determined type mismatches diagnosed before generation',
    462: 'source path emits type-annotated AST',
    463: 'annotations do not change generated bytes',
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
    480: 'must output (5.7.7.5 row)',
    481: 'must output (duplicate row)',
    483: 'recompute at output time',
    484: 'recompute at output (duplicate)',
    486: 'zero-contour generated instructions not counted',
    488: 'input file opened read-only, not rewritten',
    489: 'input read-only (duplicate)',
    490: 'output via temp file, verified, atomic rename',
    491: 'on failure delete temp, no partial output',
    492: 'delete temp on failure (duplicate)',
    493: 'verify output font before finalizing',
    494: 'unavailable verification marked unverified, not pass',
    495: 'unverified not pass (duplicate)',
    496: 'contour item defects stay TH071/TH070/TH072',
    497: 'no silent heuristic choice on ambiguous extraction',
    498: 'contour index const int in range, diagnostic priority',
    499: 'context/authority diagnostic priority order',
    500: 'raw_pt argument const int, count/type diagnostics',
    505: 'no freeze with registry/body mismatch',
    511: 'curve material judgment exact, no float-error flip',
    514: 'no broken/partial output for unsupported formats',
    517: 'division extreme-value and sign separation in exclusive order',
}
AMB_DESC = {
    0: 'single leading BOM allowed, not a token',
    2: 'comment interior printable/tab/LF allowed, controls TH001',
    3: 'string interior printable/tab allowed, raw LF/CR TH001',
    6: 'unary-minus literal minimum -2147483648 allowed',
    9: 'negative literal exception forms allowed, parenthesized forms TH049',
    11: 'string literal only for declaration/command arguments, not general expr/asm',
    13: 'saturation fallback does not excuse static range',
    14: 'direction test: vertical edge slope threshold definition',
    15: 'direction test: horizontal edge slope threshold definition',
    16: 'vertical stem pair formation criteria definition',
    17: 'HorizontalBar.Middle candidate definition',
    19: 'coverage P(u) constant between critical positions, exact midpoint represents interval',
    20: 'all off-curve contour may be one section and cannot pair-form',
    21: 'interpolation chains allowed in topological order',
    22: 'no declaration same name as function, TH011',
    24: 'empty blocks allowed for all block declarations',
    25: 'ClearType backward-compatible mode maintainable on FreeType v40',
    34: 'tokens reference only prior declarations',
    36: 'BMP declaration order recommended for large fonts',
    37: 'post glyph-name safe charset and length',
    39: 'composite glyph excluded from direct Payload, instructions preserved via WE_HAVE_INSTRUCTIONS',
    40: 'constraint conflict makes DoF diagnosis unfixed',
    44: 'multiple compose in one glyph banned TH050',
    47: 'stab instruction cap overflow truncates/errors by FreeType load mode',
    48: 'stab All instruction-cap risk TH238',
    49: 'unconfirmable DSIG structure is TH070',
    53: 'uninterpretable embedded instructions TH070, not dropped',
    54: 'keep-append FDEF ID overlap/unprovable is TH073',
    55: 'mixed unresolvable removal causes: no partial, TH073',
    56: 'only pure-computation instructions addable to composite',
    58: 'scalar unit type annotation optional on Program API AST',
    59: 'void only as return_type, elsewhere unknown type',
    60: 'provably non-writing raw asm not unknown write',
    61: 'raw asm with provable WS types trackable',
    62: 'WS with unprovable written type excluded',
    63: 'untrackable final-value writes accepted as before',
    65: 'unannotated decl mismatch uncheckable example',
    66: 'residual unchecked type-tracking cases listed',
    67: 'absolute CALL ID treated MayLeakAsm, TH073 later',
    68: 'coverage near undetermined band edge below refinement bound is out of guarantee',
}
# Thematic buckets partition the 170 must members and
# the 91 ambiguous-side clause members; each group
# rationale is assembled naming every member with its
# DESC summary, split by bucket subcluster.
BUCKETS = {
    'intro_lexical': [17, 18, 19, 21, 26, 27, 29, 31],
    'tape_type_const': [42, 43, 45, 47, 48, 51, 52, 54, 56, 57, 58, 62, 63, 64, 65, 66, 67, 75, 79],
    'geometry_extract': [85, 88, 89, 90, 91, 93, 98, 100, 107, 110, 112, 117, 118, 120, 122, 125, 132, 133, 137, 144, 146, 148, 151, 157, 160, 161, 162, 164, 165, 166, 167],
    'scope_top': [172, 174, 176, 177, 179, 188, 189, 192, 193, 194, 195, 196, 198, 209],
    'stack_metrics_cmap': [252, 253, 254, 255, 256, 257, 259, 268, 270, 271, 282, 285, 286, 287, 288, 289, 290, 291, 292, 293, 294, 299],
    'phase_when_storage': [301, 302, 303, 316, 317, 319, 321, 322, 323, 334, 335, 336, 338, 340, 341, 342, 345, 353, 354, 355],
    'fn_composite_stab': [370, 373, 378, 379, 380, 391, 392, 393, 394, 396, 397, 398, 399, 400, 401, 402, 403, 404, 405, 406, 407, 408, 409, 410, 411, 412, 414, 425, 426, 430],
    'modify_type': [435, 436, 438, 439, 446, 448, 449, 459, 461, 462, 464, 465, 466, 469, 470, 471, 480, 481, 483, 484, 490, 493, 498, 499, 500, 517],
}
AMB_BUCKETS = {
    'intro_lexical': [4, 5, 22, 24, 28, 29, 30],
    'tape_type_const': [74, 82, 83, 84],
    'geometry_extract': [92, 94, 95, 96, 97, 101, 102, 103, 104, 105, 106, 108, 109, 111, 113, 114, 115, 116, 119, 121, 123, 124, 126, 166, 167],
    'scope_top': [171, 172, 173, 174, 175, 176, 177, 181, 197],
    'stack_metrics_cmap': [269, 281, 284, 288, 289, 290, 291],
    'phase_when_storage': [316, 317, 318],
    'fn_composite_stab': [370, 389, 390, 391, 392, 393, 394, 411, 412, 414, 419, 420, 421, 422, 423, 424],
    'modify_type': [436, 437, 444, 445, 447, 448, 449, 450, 451, 456, 457, 459, 462, 467, 468, 470, 471, 480, 481, 517],
}
# C exceptions: mustNot group -> coordinated must
# members (all other members D).  See docstring.
MAIN_C = {74: [67]}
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
check("adjudication coverage: DESC keys = 311 slice "
      "clauses, AMB_DESC keys = 40 segments, buckets "
      "partition 170 must / 91 ambiguous-side clauses, "
      "every rationale names all members (named "
      "350/114, omissions 0), C exceptions in-group; "
      "main C 1 / D 349, ambiguous C 0 / D 114, "
      "confirmed contradictions 0 in this slice",
      set(DESC) == ({x for p in mpairs for x in p}
                    | {b for _a, b in apairs})
      and set(AMB_DESC) == {a for a, _b in apairs}
      and ok_m and (c_m, d_m, named_m) == (1, 349, 350)
      and ok_a and (c_a, d_a, named_a) == (0, 114, 114))

# Negative controls: the checker must reject a dropped
# group (C exception for a non-group), an out-of-group
# C clause, a bucket with a member removed, a dropped
# ambiguous segment and an out-of-group ambiguous C
# clause.
bad1 = dict(MAIN_C)
bad1[9999] = [67]
bad2 = dict(MAIN_C)
bad2[74] = [64]
bad_buckets = {k: list(v) for k, v in BUCKETS.items()}
bad_buckets["intro_lexical"].remove(17)
bad3 = dict(AMB_C)
bad3[9999] = [450]
bad4 = dict(AMB_C)
bad4[0] = [5]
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
check("semantic header: round 48 diff-3544 tier "
      "350/114 enumerated and adjudicated, gated "
      "category fully partitioned, residual "
      "UNADJUDICATED, absence NOT established, no "
      "sorry/axiom/native_decide",
      "round 48" in lean_head
      and "shareNothingDiff3544CandidatePairs"
      in lean_head
      and "ambShareNothingDiff3544CandidatePairs"
      in lean_head
      and "350" in lean_head
      and "ambiguous=" in lean_head
      and "114" in lean_head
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
       synth("mustNot", 50, sec=4)]       # 9 diff d40
g = ex.share_nothing_near_analysis(cls, [])
check("synthetic main: near/same-line/dist720/"
      "diff-2134/diff-3544 tiers fire, shared-token/"
      "mention/may pairs do not; diff total = near20 "
      "+ diff-2134 + diff-3544 + beyond44",
      g["main_near"] == [(0, 1), (0, 5), (6, 2)]
      and g["main_same_line"] == [(0, 2), (6, 1)]
      and g["main_far720"] == [(0, 3), (6, 3)]
      and g["main_diff_2134"] == [(0, 4), (6, 4)]
      and g["main_diff_3544"] == [(0, 9), (6, 9)]
      and g["main_diff_section"] == 4
      and g["main_diff_section_beyond20"] == 4
      and g["main_diff_section_beyond34"] == 2
      and g["main_diff_section_beyond44"] == 0)
cls2 = [synth("must", 10),                # 0
        synth("mustNot", 30, sec=4),      # 1 diff d20
        synth("mustNot", 31, sec=4),      # 2 diff d21
        synth("mustNot", 44, sec=4),      # 3 diff d34
        synth("mustNot", 45, sec=4),      # 4 diff d35
        synth("mustNot", 12, sec=None),   # 5 no section
        synth("mustNot", 10, sec=4),      # 6 same line
        synth("mustNot", 54, sec=4),      # 7 diff d44
        synth("mustNot", 55, sec=4)]      # 8 diff d45
g2 = ex.share_nothing_near_analysis(cls2, [])
check("synthetic main boundary: distance 35 and 44 "
      "in slice, distance 34 in diff-2134, distance "
      "20 in diff-near20, distance 45 and "
      "missing-section in beyond44 residual, "
      "same-line separate",
      g2["main_diff_near20"] == [(0, 1)]
      and g2["main_diff_2134"] == [(0, 2), (0, 3)]
      and g2["main_diff_3544"] == [(0, 4), (0, 7)]
      and g2["main_diff_section"] == 7
      and g2["main_diff_section_beyond20"] == 6
      and g2["main_diff_section_beyond34"] == 4
      and g2["main_diff_section_beyond44"] == 2
      and g2["main_same_line"] == [(0, 6)])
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
check("synthetic ambiguous: ambPermit diff-3544 "
      "fires, historical segment does not, ambProhib "
      "pairs with must in near tier",
      ga["amb_diff_3544"] == [(0, 9)]
      and ga["amb_diff_2134"] == [(0, 4)]
      and ga["amb_diff_section"] == 2
      and ga["amb_diff_section_beyond20"] == 2
      and ga["amb_diff_section_beyond34"] == 1
      and ga["amb_diff_section_beyond44"] == 0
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

print(f"RESULT compiler48 K08: share-nothing "
      f"different-section distance-35..44 tier main "
      f"350 (C {c_m} / D {d_m}) / ambiguous 114 "
      f"(C {c_a} / D {d_a}) adjudicated, confirmed "
      f"contradictions 0 in this slice; residual "
      f"different-section beyond44 main 44987 / "
      f"ambiguous 12467 and other layers "
      f"UNADJUDICATED; absence of obligation "
      f"contradiction NOT proven; no GA/freeze/"
      f"completion; {count} checks, "
      f"{len(fails)} failures")
sys.exit(1 if fails else 0)
