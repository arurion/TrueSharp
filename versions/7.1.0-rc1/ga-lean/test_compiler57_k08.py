#!/usr/bin/env python3
"""K08 compiler57: share-nothing different-section pairs
at line distance 113..121 (main 373 / ambiguous 94), the
next different-section proximity tier after the
compiler56 distance 105..112 tier.

Slice selection (measured): the remaining share-nothing
different-section layer after compiler56 is main 42148
/ ambiguous 11574 at line distance >= 113.  Distance
113..120 is main 338 / ambiguous 86 (424 pairs, below
the roughly 440..490 one-round scale), distance
113..121 is main 373 / ambiguous 94 (467 pairs, taken
here), distance 113..122 is main 406 / ambiguous 107
(513 pairs, over the scale); the upper end was adjusted
to 121 on this measurement.  Membership (share no
surface token, backtick token or thEmit code; different
sections, both section indices present; line distance
113..121) uses no df threshold, so the slice is
df-independent given clause extraction.  The Lean
share-nothing predicate expressibility established at
compiler40 is re-verified here over both whole pair
universes (0 mismatches).  Enumerated as
shareNothingDiff113121CandidatePairs /
ambShareNothingDiff113121CandidatePairs (chunk target
25, as in compiler40..56).

Baseline: spec SHA-256
9e30b054eeaeb68c0e00347438a1d92f2821848bc4dd1dbd3b8d6712a2e72247
at track start (the compiler56 integration end state),
clauses 527, ambiguous segments 70.  The spec text was
not edited in this track.  If a parallel system A spec
edit lands (changelog 57), the integrator must re-check
pair-set movement mechanically before merging (this
test pins the pair sets; generated tables and sync must
be re-confirmed at integration; a spec-hash-line-only
generated diff is acceptable).

Adjudication (every different-section distance-113..121
pair read; main pairs grouped by mustNot clause,
ambiguous pairs by segment, members split into
thematic-bucket subclusters, every rationale naming
all its members, mechanically checked with zero
omissions; C = complementary/coordinated sides of one
mechanism, D = different action/object, following the
compiler22/40..56 calibration -- pair formation
against its exclusion criteria and diagnostic-boundary
pairs are C, threshold-freeze bans against pair
formation, candidate-edge definitions against
exactness/material bans, and the general invariance
duties against specific pair exclusions are D;
confirmed contradictions 0 in this slice): main C 1 /
D 372, ambiguous C 0 / D 94.  The main C pair is the
unknown-stack-effect diagnostic boundary (212x243: an
effect that is not statically determined is TH115 and
generation must not continue as unknown, against the
canonical peak-accounting duty that sums the shadow
restore, tape zero-init, stab, GS restore, call-chain
and loop-growth components; compiler55 calibration,
212x206 AsmBlock grammar).  Otherwise the recursion
and truncation bans meet unit-literal duties, the
protected-identifier ban meets raw_pt/anchor duties,
the tape bans meet literal and cast duties, the
zero-assignment ban meets geometry-extraction duties,
the geometry exactness/pair/threshold bans meet
shift, zero-polymorphism, ConstExpr and
dead-fpgm/prep/top-level duties, the constness and
implicit-coercion bans meet extraction and
undetermined/conflict duties, the static-analysis-scope
and non-0/1 bans meet unit-arithmetic, scope and
return duties, the duplicate-declaration ban meets
geometry and tape angle-bracket duties, the
layout/GPOS/tape-slot/dead-function bans meet
asm/when/PUSH duties, the .notdef/U+FFFF bans meet
stack-accounting and when duties, the
alternative-sequence/TH073-collapse/TH068-priority
bans meet shadow, scratch and assignment duties, the
placement and SLOOP/MIRP/promotion/SHPIX bans meet
metrics, kerning and call-result duties, the
unknown-classification/guard and partial-restore bans
meet cmap, outline, IF-expansion and shadow-backup
duties (unknown classification against prep shadow is
D, as at compiler56), the shadowing/cycle/recursion
bans meet compose, shift, unsafe-inheritance and
stab-placement duties (recursion meets neither the
call-depth bound nor the recursion-free arithmetic
emulation duty), the geometric/when/stab-in-prep and
composite bans meet shadow, stab-internal, for-loop
and Modify out-of-scope duties, the guard bans meet
registry-sync duties, the stab storage bans meet UPEM
duties, the Modify fixed-value/reserved-word/tape bans
meet composite and compose duties, the
silently-broken-output and DSIG bans meet div-guard,
arithmetic-emulation and unchanged-glyph preservation
duties (general invariance against a specific
preservation duty is D), and the phantom-point,
dead-exclusion, unknown-type, reference-change,
GS-bytes, cut-in, keep-value, partial-output and
material/broken-font bans meet stab, atomic-output,
option-priority, glyph-name/UPEM, registry,
reference-proof, execution-order, annotation and
arithmetic-term duties; no ambiguous pair is two sides
of one mechanism (the literal permissions meet
recursion, truncation, tape-OOB and contour-input
bans, the direction/pair-formation definitions meet
zero-assignment and duplicate-declaration bans, the
empty-block permission meets geometry exactness bans,
the unresolvable-conflict segment meets stab and
annotation duties, not the option-priority duty; the
keep-append reference segment meets atomic-output
duties, not a reference-proof duty; the absolute-CALL
MayLeakAsm segment meets cast/UPEM duties, not an
unprovable-reference duty as at compiler45).  No
distance-113..121 duty requires the action its mustNot
partner forbids, and no ambiguous reading waives its
partner clause.

Scope limits, stated plainly: this does NOT prove
absence of obligation contradiction.  Share-nothing
different-section pairs at line distance >= 122 (main
41775 / ambiguous 11480), bare marker-less duties,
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
lean_head = lean[:60000]
mpairs = near["main_diff_113121"]
apairs = near["amb_diff_113121"]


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
check("diff-113121 slice main 373 / ambiguous 94: live "
      "opposite-modality pairs sharing no surface/"
      "backtick token or thEmit code, different "
      "sections (both present), line distance 113..121, "
      "disjoint from every channel and from the "
      "same-line, all same-section, diff-near20, "
      "diff-2134, diff-3544, diff-4554, diff-5563, "
      "diff-6471, diff-7279, diff-8086, diff-8795, "
      "diff-96104 and diff-105112 clauses 527 / "
      "amb 70 unchanged",
      len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and len(mpairs) == 373 and len(apairs) == 94
      and len(near["main_diff_105112"]) == 364
      and len(near["amb_diff_105112"]) == 116
      and len(near["main_diff_96104"]) == 362
      and len(near["amb_diff_96104"]) == 115
      and len(near["main_diff_8795"]) == 317
      and len(near["amb_diff_8795"]) == 139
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
              and 113 <= abs(clauses[a]["line"]
                            - clauses[b]["line"]) <= 121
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
              and 113 <= abs(amb[a]["line"]
                            - clauses[b]["line"]) <= 121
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
      and not (set(apairs) & set(near["amb_diff_8086"]))
      and not (set(mpairs) & set(near["main_diff_8795"]))
      and not (set(apairs) & set(near["amb_diff_8795"]))
      and not (set(mpairs) & set(near["main_diff_96104"]))
      and not (set(apairs) & set(near["amb_diff_96104"]))
      and not (set(mpairs) & set(near["main_diff_105112"]))
      and not (set(apairs) & set(near["amb_diff_105112"])))
check("partition arithmetic: main universe 58500 = "
      "channel 2899 + thEmit 28 + gated-obj 841 + "
      "gated-surface 6833 + same-line 87 + near 194 + "
      "dist36 307 + dist720 318 + dist2134 320 + "
      "dist3560 334 + dist61plus 253 + diff-near20 386 "
      "+ diff-2134 363 + diff-3544 350 + diff-4554 377 "
      "+ diff-5563 356 + diff-6471 378 + diff-7279 349 "
      "+ diff-8086 336 + diff-8795 317 + diff-96104 362 "
      "+ diff-105112 364 + diff-113121 373 "
      "+ different-section beyond121 "
      "41775; ambiguous "
      "universe 16080 = channel 1825 + "
      "gated-surface 1100 + same-line 23 + near 53 + "
      "dist36 87 + dist720 79 + dist2134 86 + "
      "dist3560 74 + dist61plus 12 + diff-near20 74 + "
      "diff-2134 86 + diff-3544 114 + diff-4554 108 + "
      "diff-5563 114 + diff-6471 98 + diff-7279 90 + "
      "diff-8086 113 + diff-8795 139 + diff-96104 115 "
      "+ diff-105112 116 + diff-113121 94 "
      "+ different-section beyond121 11480; diff-near20 + "
      "diff-2134 + diff-3544 + diff-4554 + diff-5563 + "
      "diff-6471 + diff-7279 + diff-8086 + diff-8795 + "
      "diff-96104 + diff-105112 + diff-113121 + beyond121 "
      "= compiler22 "
      "nothing_diff_section 46086/12741; diff-113121 + "
      "beyond121 = compiler56 beyond112 42148/11574",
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
      and near["main_diff_section_beyond104"] == 42512
      and near["amb_diff_section_beyond104"] == 11690
      and near["main_diff_section_beyond112"] == 42148
      and near["amb_diff_section_beyond112"] == 11574
      and near["main_diff_section_beyond121"] == 41775
      and near["amb_diff_section_beyond121"] == 11480
      and 386 + 363 + 350 + 377 + 356 + 378 + 349 + 336
      + 317 + 362 + 364 + 373 + 41775 == 46086
      and 74 + 86 + 114 + 108 + 114 + 98 + 90 + 113
      + 139 + 115 + 116 + 94 + 11480 == 12741
      and 373 + 41775 == 42148
      and 94 + 11480 == 11574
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
part_8795, part_amb_8795 = [], []
part_96104, part_amb_96104 = [], []
part_105112, part_amb_105112 = [], []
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
                and 113 <= d <= 121:
            part_diff.append((a, b))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 105 <= d <= 112:
            part_105112.append((a, b))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 96 <= d <= 104:
            part_96104.append((a, b))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 87 <= d <= 95:
            part_8795.append((a, b))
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
                and 113 <= d <= 121:
            part_amb_diff.append((ai, ci))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 105 <= d <= 112:
            part_amb_105112.append((ai, ci))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 96 <= d <= 104:
            part_amb_96104.append((ai, ci))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 87 <= d <= 95:
            part_amb_8795.append((ai, ci))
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
check("slice = distance-113..121 part of the compiler22 "
      "nothing_diff_section category (373/94) "
      "pair-for-pair in order; distance-1..20 part "
      "still 386/74, distance-21..34 part still "
      "363/86, distance-35..44 part still 350/114, "
      "distance-45..54 part still 377/108, "
      "distance-55..63 part still 356/114, "
      "distance-64..71 part still 378/98, "
      "distance-72..79 part still 349/90, "
      "distance-80..86 part still 336/113, "
      "distance-87..95 part still 317/139, "
      "distance-96..104 part still 362/115 and "
      "distance-105..112 part still 364/116",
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
      and part_amb_8086 == near["amb_diff_8086"]
      and part_8795 == near["main_diff_8795"]
      and part_amb_8795 == near["amb_diff_8795"]
      and part_96104 == near["main_diff_96104"]
      and part_amb_96104 == near["amb_diff_96104"]
      and part_105112 == near["main_diff_105112"]
      and part_amb_105112 == near["amb_diff_105112"])

check("diff-113121 slice shape: main 142 must / 131 "
      "mustNot, cond classes [214, 157, 1, 1], distance "
      "counter pinned, top section pair "
      "3.6.1/4.1:50 over 63 section "
      "pairs; ambiguous 42 segments / 82 clauses, "
      "distance counter pinned, cond classes "
      "[62, 31, 1, 0], kinds ambProhib 47 / "
      "ambPermit 33 / ambDuty 11 / ambShould 3, clause "
      "modalities must 47 / mustNot 47",
      len({a for a, _b in mpairs}) == 142
      and len({b for _a, b in mpairs}) == 131
      and collections.Counter(
          abs(clauses[a]["line"] - clauses[b]["line"])
          for a, b in mpairs)
      == {113: 42, 114: 41, 115: 39, 116: 64, 117: 33,
          118: 30, 119: 37, 120: 52, 121: 35}
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [214, 157, 1, 1]
      and collections.Counter(
          tuple(sorted((secs[clauses[a]["sec_idx"]],
                        secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs).most_common(1)
      == [(("3.6.1", "4.1"), 50)]
      and len({tuple(sorted(
          (secs[clauses[a]["sec_idx"]],
           secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs}) == 63
      and len({a for a, _b in apairs}) == 42
      and len({b for _a, b in apairs}) == 82
      and collections.Counter(
          abs(amb[a]["line"] - clauses[b]["line"])
          for a, b in apairs)
      == {113: 7, 114: 10, 115: 11, 116: 19, 117: 10,
          118: 11, 119: 9, 120: 9, 121: 8}
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [62, 31, 1, 0]
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {'ambProhib': 47, 'ambPermit': 33,
          'ambDuty': 11, 'ambShould': 3}
      and collections.Counter(clauses[b]["modality"]
                              for _a, b in apairs)
      == {'must': 47, 'mustNot': 47})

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
      "shareNothingDiff113121 373, "
      "ambShareNothingDiff113121 94; predicates and "
      "non-vacuity theorems present",
      lean_pairs("shareNothingDiff113121CandidatePairs")
      == mpairs
      and lean_pairs(
          "ambShareNothingDiff113121CandidatePairs")
      == apairs
      and "def shareNothingDiff113121ConflictPair" in lean
      and "def ambShareNothingDiff113121ConflictPair"
      in lean
      and "theorem share_nothing_diff_113121_nonvacuous"
      in lean
      and "theorem amb_share_nothing_diff_113121_nonvacuous"
      in lean)

# --- adjudication ----------------------------------------------
# DESC names every clause occurring in the slice (main
# must/mustNot and ambiguous-side clauses, 307 clauses);
# AMB_DESC names every ambiguous segment (42).  The
# coverage check below pins both key sets exactly, so
# a clause or segment without a written summary fails.
DESC = {
    0: 'recursion banned, TH019 on violation',
    1: 'recursion banned, TH019 (must row)',
    2: 'no silent truncation past physical limits',
    5: 'contour input not inferred from source declarations',
    24: 'listed identifiers banned as user declarations',
    25: 'unit literals are single lexical tokens',
    26: 'unit suffix recognized only without identifier char directly after',
    27: 'number before .. lexed as IntLiteral plus .. token',
    28: 'invalid float literal form is TH029',
    29: 'literal range and rounding strictly validated',
    30: 'literal converted by symmetric rounding to 26.6',
    31: 'string escapes incl. hex unicode scalar supported',
    34: 'intermediate structures not standalone values',
    36: 'raw_pt index is const int expression',
    37: 'virtual anchors placed non-overlapping after raw Zone0 region',
    38: 'virtual anchor use requires explicit Zone0.org init',
    40: 'tape type annotation / bare tape value banned',
    41: 'tape element type is int/bool/funits/px/frames',
    42: 'tape length positive const int up to 65534',
    43: 'tape declared only global/glyph/compute-direct',
    44: 'tape declaration in fn/nested/unsafe banned TH045',
    45: 'tape index strictly scalar int',
    46: 'unit/bool tape index type banned TH104',
    47: 'sibling tape declarations get disjoint ephemeral slots',
    48: 'tape slots zero-cleared by canonical sequence',
    49: 'const tape index OOB is TH025',
    50: 'no silent adjacent-slot access on dynamic OOB',
    55: 'no per-implementation switch of Safe access diagnosis',
    57: 'unit/scalar arithmetic follows dimension table',
    58: 'zero-polymorphism limited to listed zero forms',
    61: 'bool arithmetic/bitwise banned TH104',
    62: 'const remainder by -1 evaluates to zero',
    63: 'const subexpression checks symmetric on both sides',
    66: 'arithmetic right shift floors',
    67: 'zero polymorphism only in comparisons',
    68: 'scalar zero not assigned to unit variable',
    69: 'ConstExpr set strictly limited by inductive definition',
    70: 'dynamic expressions are not ConstExpr',
    71: 'diagnostic priority: context, inner error, constness, type, range',
    72: 'no extending constness requirement beyond table',
    73: 'dynamic tape index allowed, no TH044 for it',
    74: 'implicit coercion banned',
    75: 'conversion only via explicit cast',
    76: 'cast canonical algorithm, no intermediate overflow',
    77: 'non-power-of-two UPEM cast via division reference algorithm',
    78: 'unsupported UPEM diagnosed TH070, not silently 2048',
    79: 'statically out-of-range PPEM conversion is TH074',
    80: 'static PPEM analysis scope fixed, no leak either way',
    81: 'static PPEM analysis scope fixed (duplicate row)',
    82: 'non-0/1 bool from unsafe must not affect normal code',
    83: 'overflow behavior outside table not implementation-defined',
    84: 'non-0/1 bool must not be produced in normal code',
    85: 'geometric methods limited to table per selector type',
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
    123: 'unused-side-only difference is not TH067, unused result not generated',
    124: 'unused-side tie rule (duplicate row)',
    126: 'pair alias binding alone not judged as whole-pair use',
    127: 'Outer is not always the left boundary',
    128: 'band candidates not partially selected by material/contour/Y',
    129: 'Baseline/CapHeight multiplicity is not a tie, no TH067 for it',
    130: 'batch split boundary must not change semantics',
    133: 'float pre-judgment near boundary must fall back to exact judgment (must row)',
    135: 'workload/time limits must not change acceptance or diagnostics',
    137: 'verification/generation same extraction (must row)',
    138: 'verification/generation same extraction, no re-extraction change (mustNot row)',
    139: 'Modify curve_extreme defined in single extraction API, no per-path semantics',
    140: 'axis-flat contour piece is one candidate, no self tie competition',
    143: '1e-9 is part of threshold definition, no extra tolerance',
    145: 'direction/overlap/tie comparisons exact rational, no tolerance change',
    146: 'refinable certified interval decided, not undetermined by estimate (must row)',
    147: 'refinable certified interval decided (mustNot row)',
    148: 'undetermined pair affecting selection is TH067',
    149: 'undetermined pair not affecting result is not diagnosed',
    150: 'undetermined band width 1e-10 is normative',
    151: 'unrefinable near band edge treated undetermined, no guessing',
    152: 'representation not normalized by implementation',
    153: 'two notions not conflated (mustNot row)',
    155: 'selector metadata survives alias/annotation/upcast',
    156: 'axis inference/phase/diagnostic priority alias-independent',
    157: 'conflicting static constraints on same vertex/axis TH068',
    158: 'static constraint conflict not TH203 by phase/source order',
    159: 'Outer.AlignToGrid merge only same-pair, not omitted for other pair',
    168: 'other-axis target is not a constraint, no cross-axis TH064',
    169: 'degenerate/self constraint stays TH068/TH064, not TH055',
    170: 'OOB raw_pt not rescued by constraint predicate',
    171: 'val reassignment banned TH009',
    172: 'lexical block scope of locals and tape',
    173: 'shadowing outer identifier banned TH011, sibling redeclare allowed',
    174: 'control condition must be bool',
    175: 'implicit truthiness banned, TH107',
    176: 'typed fn must return on all paths',
    177: 'definite-return analysis is syntactic',
    178: 'invalid return value banned TH021',
    179: 'void fn fallthrough is implicit return with ENDF',
    181: 'resource-diagnostic exclusion not conflated',
    192: 'dead fpgm functions excluded from FDEF/maxp',
    193: 'dead fpgm functions excluded (duplicate row)',
    194: 'prep emitted when effective hint/compute exists',
    195: 'prep table rule at zero bytecode length',
    196: 'top-level declaration uniqueness enforced',
    197: 'duplicate block/glyph metrics declaration banned TH050',
    198: 'top-level attribute arguments via existing AttributeArg syntax, 45 reserved words kept',
    199: 'omitted Render attribute defaults gasp all true, ClearType flag false',
    200: 'UnsafeFlags lexically inherited by inner blocks',
    201: 'static geometric constraint methods only at glyph or non-control unsafe chain',
    202: 'tape length angle-bracket terminator priority rule',
    203: '>> token split at nested angle-bracket end',
    204: 'asm block relaxes reserved words to identifiers',
    205: 'WhenArm displacement argument is const px',
    206: 'AsmBlock structured grammar for deterministic parse/encoding/stack analysis',
    207: 'PUSHB/PUSHW/NPUSH encoding constraints',
    211: 'no path-dependent stack depth left in code',
    212: 'unknown stack effect is TH115, no continuing',
    220: 'Standalone fixed values not auto-applied to Modify',
    222: 'layout choice must not change acceptance/semantics',
    223: 'only listed layout choices allowed',
    225: 'GPOS/GSUB LookupList order not changed in principle',
    226: 'kept GPOS/GSUB unchanged incl. lookup order',
    227: 'global and glyph tape slots do not overlap',
    229: 'optimization/helper/spill/anchor choices do not change judgments',
    232: 'no resource diagnostic for canonically within-limit program',
    233: 'nonconforming generation not silently output over limit',
    234: 'dead functions not included in output',
    240: 'reference not cancelled for constant operand or algebraic identity',
    243: 'canonical peak accounting incl. shadow restore/tape zero/stab/GS/call/loop',
    244: 'virtual anchors allocated after raw Zone0 region, non-colliding',
    245: 'deterministic abstract stack scan state for asm/call graph',
    246: 'fpgm functions pre-analyzed bottom-up on the acyclic call graph',
    248: 'call peak depth accounting incl. argument save/reload and prologue peaks',
    258: 'must_clear_out stays entry value, loop does not promote',
    260: 'asm stack peak accounting definition',
    265: 'maxZones always 1 or 2',
    266: 'metrics RHS const funits in int16 range',
    267: 'geometric selectors in top-level decls banned',
    269: 'ConstrainTo token in CVT context banned TH036',
    273: 'partially omitted metrics completed in stated priority',
    274: 'kerning pairs emitted as GPOS PairPos table',
    275: 'kerning RHS const funits int16, TH044 priority',
    276: 'unknown kerning glyph name is TH033',
    277: 'GPOS offsets within uint16 after splitting',
    281: '.notdef not mapped in cmap',
    284: 'U+FFFF glyph restriction via cmap reservation',
    287: 'cmap segments assigned deterministically with 0xFFFF sentinel',
    289: 'cmap Format 4/12 and header fixed values',
    290: 'all glyph outlines/metrics scanned, required tables derived',
    291: 'glyf/head bounding boxes 16-bit checked and set',
    292: 'glyph names output in post Format 2.0',
    293: 'post header fixed values for exact-match build',
    294: 'glyph name normalization deterministic rules',
    295: 'no choosing alternative instruction sequence freely',
    298: 'not to collapse into TH073',
    300: 'TH068 prioritized over TH002, TH002 not reported',
    304: 'static/when placement only at glyph or non-control unsafe chain',
    306: 'no SLOOP/SHP at b=0, batch split at 254 (mustNot row)',
    309: 'edge Shift displacement single-evaluated into temp slot',
    310: 'edge Shift displacement temp slot (duplicate row)',
    311: 'Phase3 direct asm GS state restored for later phases',
    312: 'PreserveNativeOutlines scan settings protected after Phase3 asm',
    318: 'Phase 2 rounding/minimum-distance suppression, MIRP[0x00] (mustNot row)',
    319: 'PreserveNativeOutlines protected from RestoreDefaultGS overwrite',
    320: 'no whole-operation promotion alternative',
    321: 'single point uses axis-explicit ShiftX/ShiftY',
    322: 'when displacement argument is const px',
    327: 'when ppem range is inclusive closed interval',
    328: 'when displacement encoded deterministically by value/ppem set',
    329: 'DELTAP batch cap is 127 arg/pt pairs',
    330: 'no inline push of 32-bit displacement in SHPIX batch',
    331: 'promoted SHPIX displacement pre-stored in temp slot (duplicate row)',
    332: 'shadow slots assigned in global identity order, counted',
    333: 'unknown write classification not varied by analysis',
    337: 'Unknown classification/guard not varied by interval analysis',
    339: 'known WS/RS not replaced, TH116 not avoided by guard',
    343: 'no partial-restore optimization changing accounting',
    348: 'static write analysis guarantees no draw-order race on any rasterizer',
    349: 'prep undefined identifier TH010, global declaration handling',
    350: 'shadowing/redeclaration of outer identifiers banned',
    351: 'live-overlapping compiler scratch slots get disjoint slot numbers',
    352: 'MayLeakAsm operand protection sequence generated',
    353: 'assignment RHS evaluation and RS/WS sequence for simple/compound assignment',
    354: 'for-init variable scope limited to the for loop',
    355: 'continue runs update via label placement',
    356: 'branch offset pushed by PushConst32 width rules',
    357: 'multiple cycle position not changed by scan/declaration order',
    358: 'direct/indirect recursion fully banned (5.5.3 row)',
    367: 'call result usable in observable rendering form',
    368: 'unimplemented/mismatch not treated as success in tests',
    370: 'prep-end shadow backup stack-depth accounting',
    371: 'prep-end RestoreDefaultGS after direct asm',
    372: 'geometric/when/stab banned in prep/fpgm/top-level TH022',
    373: 'structured IF/ELSE/EIF expansion stack-consistent',
    374: 'geometric selector on composite is TH032',
    376: 'no implicit composite contour access for pure compute',
    377: 'compose compiles to composite glyph record',
    378: 'compose offset const funits int16',
    379: 'composite bbox/coordinates within int16 after DAG check',
    380: 'composite bbox int16 (duplicate row)',
    381: 'component flags synthesized by bit rules',
    382: 'direct geometry/when/stab banned in composite glyph TH032',
    383: 'geometry before compose still TH032, not simple glyph',
    384: 'div/mod zero guard only inside shared helper',
    385: 'caller does not duplicate div/mod zero guard',
    386: 'helper guard stack-equivalent to stated form',
    387: 'guard omission not spread outside unsafe',
    388: 'scalar arithmetic emulation expansion complete',
    395: 'unsafe flags lexically inherited incl. stab/asm',
    396: 'stab only simple-glyph direct or non-control unsafe chain',
    397: 'stab placement diagnostic priority TH022/TH032/...',
    401: 'stab Schrage model on discrete step, no overflow/div0',
    402: 'stab RNG consumption and select-All 16x unroll fixed',
    403: 'stab select-All loop 16x unrolled to avoid TH111',
    404: 'stab estimated instructions over 1e6 warns TH238',
    405: 'stab unroll/helper form and TH238 also in Modify',
    406: 'stab Modify form (duplicate row)',
    407: 'stab Modify form (duplicate row)',
    408: 'stab target displacement vector deterministically derived',
    416: 'stab continuous fields generated by parallel RNG, field not stored',
    417: 'stab slot allocation fixed, not overlapped with locals/scratch/tape',
    418: 'section 5.2 kept as Standalone Profile rules',
    419: 'section 5.2 fixed values not applied to Modify',
    420: 'section 5.2 fixed values not applied (duplicate)',
    422: 'profile introduction changes no reserved words/EBNF',
    423: 'profile introduction no change (duplicate)',
    424: 'tape rules apply unchanged in Modify',
    425: 'out-of-scope Modify input diagnosed and stopped',
    426: 'out-of-scope Modify diagnosed (duplicate)',
    427: 'no silently broken Modify output',
    428: 'no silently broken Modify output (duplicate)',
    429: 'signed DSIG neither kept nor silently removed, TH070',
    430: 'new diagnostics in unused numbers, registry synced',
    432: 'Modify option priority order fixed',
    433: 'multiple target specs must name same GID',
    434: 'same GID requirement (duplicate)',
    436: 'glyph names resolved also against input font post/cmap glyphs',
    437: 'Modify keeps input unitsPerEm, generalizes conversion/bands',
    438: 'modify cast no intermediate overflow, equivalent code',
    439: 'modify cast overflow prevention (duplicate row)',
    440: 'unsupported UPEM diagnosed TH070, not silently 2048',
    441: 'unsupported UPEM TH070 (duplicate row)',
    446: 'unchanged glyph outline/instructions preserved',
    447: 'phantom points excluded from Modify accounting',
    448: 'unprovable absence of reference is TH073',
    449: 'unprovable absence of reference TH073 (duplicate)',
    456: 'auto-remove referencing glyphs only when explicitly enabled',
    457: 'execution order fixed',
    458: 'API functions all output, dead exclusion not applied',
    459: 'annotations optional, unannotated form accepted',
    460: 'unknown type not assumed int',
    462: 'source path emits type-annotated AST',
    463: 'annotations do not change generated bytes',
    464: 'strict_types opt-in annotation requirement',
    465: 'strict_types annotation requirement (duplicate)',
    467: 'existing code reference target not changed',
    468: 'existing code reference target unchanged (duplicate)',
    472: 'GS initialization bytes fixed canonical form',
    473: 'GS initialization bytes canonical (duplicate)',
    475: 'stab with existing maxStorage forbidden by default TH073',
    477: 'host writes time to relocated slot, documented',
    478: 'host time-slot responsibility (duplicate)',
    482: 'no cut-in avoidance depending on GS SCVTCI value',
    483: 'recompute at output time',
    484: 'recompute at output (duplicate)',
    485: 'not smaller than existing value when Keep',
    486: 'contour-0 generated/payload instructions not counted, kept existing counted',
    490: 'output written to temp file, atomically renamed after verification',
    491: 'failed output temp deleted, no partial output',
    492: 'no partial output (duplicate row)',
    493: 'verify output font before finalizing',
    494: 'unavailable verification marked unverified, not pass',
    495: 'unverified not pass (duplicate)',
    498: 'contour index non-negative const int, TH044/TH104 priority',
    504: 'diagnostic registry and body codes must agree',
    511: 'curve material judgment exact certified interval, no float flip',
    514: 'no broken font/partial output for unsupported formats',
    522: 'mod_mul_div signed term contributions computed per term',
}
AMB_DESC = {
    5: 'hex literal fraction not allowed',
    6: 'unary-minus literal minimum -2147483648 allowed',
    7: 'pixel literal minimum under unary minus allowed',
    9: 'negative literal exception forms allowed, parenthesized forms TH049',
    10: 'leading-dot decimal not allowed, TH001',
    11: 'string literal only for declaration/command arguments, not general expr/asm',
    12: 'zero-polymorphic form satisfies unit expected type',
    13: 'saturation fallback does not excuse static range',
    14: 'direction test: vertical edge slope threshold definition',
    15: 'direction test: horizontal edge slope threshold definition',
    16: 'vertical stem pair formation criteria definition',
    17: 'HorizontalBar.Middle candidate definition',
    19: 'coverage P(u) constant between critical positions, exact midpoint represents interval',
    20: 'all-off-curve contour may be one section, no pair',
    22: 'no declaration same name as function, TH011',
    24: 'empty blocks allowed for all block declarations',
    26: 'unsafe modifier prefixable, unknown attribute TH001',
    27: 'glyph-direct reassignment/stab syntactically included',
    28: 'ComputeMember syntax accepts stab/when/asm so placement violations are diagnosed semantically',
    29: 'UnsafeMember syntactically accepts TapeDecl so TH045 is diagnosed semantically',
    37: 'post glyph name safe charset and 1..63 byte length',
    38: 'glyph name over 63 bytes is TH043',
    40: 'constraint conflict makes DoF diagnosis unfixed',
    42: 'large prep tape read-only / separation recommended',
    43: 'cycle edge defined by reachability back',
    44: 'multiple compose in one glyph banned TH050',
    45: 'component offset/bbox/flags deterministic encoding',
    46: 'pure-computation decl/tape/compute/call allowed in composite',
    48: 'stab All instruction-cap risk TH238',
    49: 'unconfirmable DSIG structure is TH070',
    50: 'semantic mode conflict allowed, component spec wins',
    51: 'unresolvable conflict is TH073',
    53: 'uninterpretable embedded instructions TH070, not dropped',
    55: 'mixed unresolvable removal causes: no partial, TH073',
    57: 'keep-append reference unprovable is TH073',
    58: 'scalar unit type annotation optional on Program API AST',
    59: 'void only in return_type, elsewhere unknown type',
    62: 'WS with unprovable written type excluded',
    63: 'untrackable final-value writes accepted as before',
    65: 'unannotated decl mismatch uncheckable example',
    67: 'absolute CALL ID treated MayLeakAsm, TH073 later',
    68: 'undetermined band-edge pathological input outside guarantee',
}
BUCKETS = {
    'intro_lexical': [25, 26, 27, 28, 29, 30, 31],
    'tape_type_const': [36, 37, 38, 57, 66, 67, 69, 70, 71, 75, 76, 77, 78, 79],
    'geometry_extract': [85, 88, 89, 90, 91, 93, 98, 100, 107, 110, 112, 117, 118, 120, 133, 137, 146, 148, 151, 157],
    'scope_compound_top': [172, 174, 176, 177, 179, 192, 193, 194, 195, 196, 198, 199, 200, 201],
    'asm_stack_tables': [202, 203, 204, 205, 206, 207, 243, 244, 245, 246, 248, 260, 265, 266, 273, 274, 275, 276, 277, 287, 289, 290, 291, 292, 293, 294],
    'phase_when_storage_fn': [309, 310, 311, 312, 319, 321, 322, 327, 328, 329, 331, 332, 348, 349, 351, 352, 353, 354, 355, 356, 367, 370, 373],
    'composite_stab_arith': [374, 377, 378, 379, 380, 381, 384, 386, 388, 395, 396, 397, 401, 402, 408, 522],
    'modify_type': [418, 425, 426, 430, 432, 436, 437, 440, 441, 446, 448, 449, 456, 457, 459, 475, 477, 478, 490, 493, 498, 504],
}
AMB_BUCKETS = {
    'intro_lexical': [0, 1, 2, 5],
    'tape_type_const': [41, 42, 43, 45, 47, 48, 49, 50, 55, 58, 62, 63, 68, 73, 75],
    'geometry_extract': [85, 92, 94, 95, 96, 97, 99, 143, 145, 149, 150, 152, 168],
    'scope_compound_top': [175, 178, 197],
    'asm_stack_tables': [222, 223, 225, 226, 229, 258],
    'phase_when_storage_fn': [295, 298, 320, 351, 352, 353, 370, 371],
    'composite_stab_arith': [386, 388, 402, 403, 404, 405, 406, 407, 408, 522],
    'modify_type': [424, 425, 426, 427, 428, 432, 433, 434, 438, 439, 440, 441, 462, 463, 464, 465, 483, 484, 490, 491, 492, 494, 495],
}
# Thematic buckets partition the 142 must members and
# the 82 ambiguous-side clause members; each group
# rationale is assembled naming every member with its
# DESC summary, split by bucket subcluster.
# C exceptions: mustNot group -> coordinated must
# members (all other members D).  See docstring: the
# unknown-stack-effect diagnostic boundary 212x243 (an
# effect not statically determined is TH115 and
# generation must not continue as unknown, against the
# canonical peak-accounting duty; compiler55
# calibration, 212x206) is the coordinated pair.
MAIN_C = {212: [243]}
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
check("adjudication coverage: DESC keys = 307 slice "
      "clauses, AMB_DESC keys = 42 segments, buckets "
      "partition 142 must / 82 ambiguous-side clauses, "
      "every rationale names all members (named "
      "373/94, omissions 0), C exceptions in-group; "
      "main C 1 / D 372, ambiguous C 0 / D 94, "
      "confirmed contradictions 0 in this slice",
      set(DESC) == ({x for p in mpairs for x in p}
                    | {b for _a, b in apairs})
      and set(AMB_DESC) == {a for a, _b in apairs}
      and ok_m and (c_m, d_m, named_m) == (1, 372, 373)
      and ok_a and (c_a, d_a, named_a) == (0, 94, 94))

# Negative controls: the checker must reject a dropped
# group (C exception for a non-group), an out-of-group
# C clause, a bucket with a member removed, a dropped
# ambiguous segment and an out-of-group ambiguous C
# clause.
bad1 = dict(MAIN_C)
bad1[9999] = [448]
bad2 = dict(MAIN_C)
bad2[212] = [370]
bad_buckets = {k: list(v) for k, v in BUCKETS.items()}
bad_buckets["intro_lexical"].remove(25)
bad3 = dict(AMB_C)
bad3[9999] = [409]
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
check("semantic header: round 57 diff-113121 tier "
      "373/94 enumerated and adjudicated, gated "
      "category fully partitioned, residual "
      "UNADJUDICATED, absence NOT established, no "
      "sorry/axiom/native_decide",
      "round 57" in lean_head
      and "shareNothingDiff113121CandidatePairs"
      in lean_head
      and "ambShareNothingDiff113121CandidatePairs"
      in lean_head
      and "373" in lean_head
      and "ambiguous=" in lean_head
      and "94" in lean_head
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
       synth("mustNot", 101, sec=4),      # 15 diff d91
       synth("mustNot", 110, sec=4),      # 16 diff d100
       synth("mustNot", 118, sec=4),      # 17 diff d108
       synth("mustNot", 127, sec=4)]      # 18 diff d117
g = ex.share_nothing_near_analysis(cls, [])
check("synthetic main: near/same-line/dist720/"
      "diff-2134/diff-3544/diff-4554/diff-5563/"
      "diff-6471/diff-7279/diff-8086/diff-8795/"
      "diff-96104/diff-105112/diff-113121 tiers "
      "fire, shared-token/mention/may pairs do not; "
      "diff total = near20 + diff-2134 + diff-3544 + "
      "diff-4554 + diff-5563 + diff-6471 + diff-7279 "
      "+ diff-8086 + diff-8795 + diff-96104 + "
      "diff-105112 + diff-113121 + beyond121",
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
      and g["main_diff_96104"] == [(0, 16), (6, 16)]
      and g["main_diff_105112"] == [(0, 17), (6, 17)]
      and g["main_diff_113121"] == [(0, 18), (6, 18)]
      and g["main_diff_section"] == 22
      and g["main_diff_section_beyond20"] == 22
      and g["main_diff_section_beyond34"] == 20
      and g["main_diff_section_beyond44"] == 18
      and g["main_diff_section_beyond54"] == 16
      and g["main_diff_section_beyond63"] == 14
      and g["main_diff_section_beyond71"] == 12
      and g["main_diff_section_beyond79"] == 10
      and g["main_diff_section_beyond86"] == 8
      and g["main_diff_section_beyond95"] == 6
      and g["main_diff_section_beyond104"] == 4
      and g["main_diff_section_beyond112"] == 2
      and g["main_diff_section_beyond121"] == 0)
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
        synth("mustNot", 106, sec=4),     # 20 diff d96
        synth("mustNot", 114, sec=4),     # 21 diff d104
        synth("mustNot", 115, sec=4),     # 22 diff d105
        synth("mustNot", 122, sec=4),     # 23 diff d112
        synth("mustNot", 123, sec=4),     # 24 diff d113
        synth("mustNot", 131, sec=4),     # 25 diff d121
        synth("mustNot", 132, sec=4)]     # 26 diff d122
g2 = ex.share_nothing_near_analysis(cls2, [])
check("synthetic main boundary: distance 113 and 121 "
      "in slice, distance 112 in diff-105112, "
      "distance 104 in diff-96104, distance "
      "95 in diff-8795, distance "
      "86 in diff-8086, distance "
      "79 in diff-7279, distance "
      "71 in diff-6471, distance "
      "63 in diff-5563, distance "
      "54 in diff-4554, distance "
      "44 in diff-3544, distance 34 in diff-2134, "
      "distance 20 in diff-near20, distance 122 and "
      "missing-section in beyond121 residual, "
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
      and g2["main_diff_96104"] == [(0, 20), (0, 21)]
      and g2["main_diff_105112"] == [(0, 22), (0, 23)]
      and g2["main_diff_113121"] == [(0, 24), (0, 25)]
      and g2["main_diff_section"] == 25
      and g2["main_diff_section_beyond20"] == 24
      and g2["main_diff_section_beyond34"] == 22
      and g2["main_diff_section_beyond44"] == 20
      and g2["main_diff_section_beyond54"] == 18
      and g2["main_diff_section_beyond63"] == 16
      and g2["main_diff_section_beyond71"] == 14
      and g2["main_diff_section_beyond79"] == 12
      and g2["main_diff_section_beyond86"] == 10
      and g2["main_diff_section_beyond95"] == 8
      and g2["main_diff_section_beyond104"] == 6
      and g2["main_diff_section_beyond112"] == 4
      and g2["main_diff_section_beyond121"] == 2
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
check("synthetic ambiguous: ambPermit diff-113121 "
      "fires, historical segment does not, ambProhib "
      "pairs with must in near tier",
      ga["amb_diff_113121"] == [(0, 18)]
      and ga["amb_diff_105112"] == [(0, 17)]
      and ga["amb_diff_96104"] == [(0, 16)]
      and ga["amb_diff_8795"] == [(0, 15)]
      and ga["amb_diff_8086"] == [(0, 14)]
      and ga["amb_diff_7279"] == [(0, 13)]
      and ga["amb_diff_6471"] == [(0, 12)]
      and ga["amb_diff_5563"] == [(0, 11)]
      and ga["amb_diff_4554"] == [(0, 10)]
      and ga["amb_diff_3544"] == [(0, 9)]
      and ga["amb_diff_2134"] == [(0, 4)]
      and ga["amb_diff_section"] == 11
      and ga["amb_diff_section_beyond20"] == 11
      and ga["amb_diff_section_beyond34"] == 10
      and ga["amb_diff_section_beyond44"] == 9
      and ga["amb_diff_section_beyond54"] == 8
      and ga["amb_diff_section_beyond63"] == 7
      and ga["amb_diff_section_beyond71"] == 6
      and ga["amb_diff_section_beyond79"] == 5
      and ga["amb_diff_section_beyond86"] == 4
      and ga["amb_diff_section_beyond95"] == 3
      and ga["amb_diff_section_beyond104"] == 2
      and ga["amb_diff_section_beyond112"] == 1
      and ga["amb_diff_section_beyond121"] == 0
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

print(f"RESULT compiler57 K08: share-nothing "
      f"different-section distance-113..121 tier main "
      f"373 (C {c_m} / D {d_m}) / ambiguous 94 "
      f"(C {c_a} / D {d_a}) adjudicated, confirmed "
      f"contradictions 0 in this slice; residual "
      f"different-section beyond121 main 41775 / "
      f"ambiguous 11480 and other layers "
      f"UNADJUDICATED; absence of obligation "
      f"contradiction NOT proven; no GA/freeze/"
      f"completion; {count} checks, "
      f"{len(fails)} failures")
sys.exit(1 if fails else 0)
