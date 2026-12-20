#!/usr/bin/env python3
"""K08 compiler58: share-nothing different-section pairs
at line distance 122..130 (main 357 / ambiguous 103), the
next different-section proximity tier after the
compiler57 distance 113..121 tier.

Slice selection (measured): the remaining share-nothing
different-section layer after compiler57 is main 41775
/ ambiguous 11480 at line distance >= 122.  Distance
122..129 is main 339 / ambiguous 94 (433 pairs, below
the roughly 450..480 one-round scale), distance
122..130 is main 357 / ambiguous 103 (460 pairs, taken
here), distance 122..131 is main 394 / ambiguous 116
(510 pairs, over the scale); the upper end was adjusted
to 130 on this measurement.  Membership (share no
surface token, backtick token or thEmit code; different
sections, both section indices present; line distance
122..130) uses no df threshold, so the slice is
df-independent given clause extraction.  The Lean
share-nothing predicate expressibility established at
compiler40 is re-verified here over both whole pair
universes (0 mismatches).  Enumerated as
shareNothingDiff122130CandidatePairs /
ambShareNothingDiff122130CandidatePairs (chunk target
25, as in compiler40..57).

Baseline: spec SHA-256
beca7c5b923fd33b290ac50eb62c9c4c60308a41dee39beb6a5d3b0af320ce6d
at track start (the compiler57 integration end state),
clauses 527, ambiguous segments 70.  The spec text was
not edited in this track.  If a parallel system A spec
edit lands (changelog 58), the integrator must re-check
pair-set movement mechanically before merging (this
test pins the pair sets; generated tables and sync must
be re-confirmed at integration; a spec-hash-line-only
generated diff is acceptable).

Adjudication (every different-section distance-122..130
pair read; main pairs grouped by mustNot clause,
ambiguous pairs by segment, members split into
thematic-bucket subclusters, every rationale naming
all its members, mechanically checked with zero
omissions; C = complementary/coordinated sides of one
mechanism, D = different action/object, following the
compiler22/40..57 calibration -- pair formation
against its exclusion criteria and diagnostic-boundary
pairs are C, threshold-freeze bans against pair
formation, candidate-edge definitions against
exactness/material bans, the general invariance
duties against specific pair exclusions, and the
deterministic stack-depth analysis duties against the
unknown-stack-effect TH115 ban are D; confirmed
contradictions 0 in this slice): main C 0 / D 357,
ambiguous C 0 / D 103.  No pair in this slice is two
sides of one mechanism: the recursion/truncation bans
meet a literal-rounding duty, the UPEM/onCurve/contour
bans meet string-escape duties, the protected-
identifier ban meets tape type/length duties, the
meta-object/intermediate/tape bans meet cast and
reserved-identifier duties, the adjacent-slot and
Safe-switch bans meet literal and PPEM duties, the
zero-assignment, dynamic-index and implicit-coercion
bans meet geometry extraction/definition duties, the
static-PPEM-scope bans meet tape slot/zero/clamp and
void-return duties, the constraint-conflict bans meet
return and compound-assignment duties, the geometry
exactness/pair/threshold/tie bans meet arithmetic,
zero-polymorphism, ConstExpr, attribute, Render and
unsafe-inheritance duties, the SLOOP, degenerate/
raw_pt/val, shadowing and truthiness bans meet cast
and placement duties, the scope-freeze and selector
bans meet PPEM and selector-table duties, the
compound-assignment bans meet tape angle-bracket
duties, the duplicate-declaration, GPOS-order,
optimization and dead-function bans meet asm/PUSH
duties, the reference-cancellation, must_clear,
ConstrainTo-CVT, .notdef and U+FFFF bans meet
top-level, payload, touched-point, IP/INSTCTRL,
helper-length and shadow duties, the alternative-
sequence and TH073-collapse bans meet stack-loop
analysis, scratch, MayLeak and assignment duties
(212 unknown-effect TH115 meets 245/248 deterministic
stack scan / call-peak accounting, D by the earlier
calibration for deterministic stack-depth analysis),
the TH068-priority, placement, MIRP, promotion and
SHPIX bans meet loop-exit, for/continue, branch-offset,
metrics, function and .notdef duties, the unknown-
classification, known-WS-guard, partial-restore and
asm save/restore bans meet cmap/table, IF-expansion
and bbox duties (unknown classification against prep
shadow is D, as before), the shadowing, cycle,
recursion and test-success bans meet glyph-name,
stab, INSTCTRL/PreserveNativeOutlines and when duties
(recursion meets neither the call-depth bound nor the
recursion-free arithmetic emulation duty), the
geometric-in-prep, composite-contour/geometry, div-
guard and stab-selector bans meet when, frame-base/
race, MayLeak, registry-sync, assignment, IF-expansion
and Modify cast/UPEM duties, and the Modify fixed-
value/reserved-word/tape, silently-broken-output,
DSIG, metadata-overwrite, phantom-point, old-
reference, annotation-bytes, existing-reference,
GS-bytes, time-slot, Keep-smaller, contour-0-counting,
input-read-only, unverified, contour-diagnostic/
heuristic, fatal-output, runtime-result and broken/
partial-output bans meet serializer-equivalence,
compose, div-guard, reference-proof, CLI/stab/host-
time, output, registry/recompute, option-priority,
GID/contour-index, unchanged-glyph, auto-removal,
execution-order, annotation, type-check/AST, resource-
distinction, mod_mul_div and cast-rounding duties.
No ambiguous pair is two sides of one mechanism
either (the literal permissions/prohibitions meet
recursion, truncation, tape-clamp, contour-input and
arithmetic duties, the zero-polymorphism duty meets
meta-object and geometry metadata/alias/constraint
bans, the saturation, sibling-tape, ClearType,
unsafe-prefix, glyph-member, ComputeMember/
UnsafeMember syntax, post-name, composite-payload,
cycle-edge and glyph-spec permissions meet scope,
non-0/1, geometry-representation, degenerate/raw_pt/
val, canonical/dead, shadowing, must_clear, MIRP and
existing-reference bans, the blank-glyph should meets
the promotion ban, and the constraint-conflict,
multiple-compose, pure-compute, stab-All, DSIG,
unresolvable-conflict, uninterpretable-embedded,
fpgm-ID, mixed-removal, keep-append-reference,
annotation, void, raw-asm-proof, decl-annotation,
absolute-CALL and undetermined-band segments meet
loop/for, race, DSIG, call-result/GID, div-guard/
reference-proof, stab-time/KeepAppend, host-time/
output, registry/recompute, verify-output, unverified,
contour-diagnostic, option-priority/contour-index,
UPEM-keep and cast-rounding duties; in particular
amb51 meets stab/KeepAppend duties, not the option-
priority duty, amb57 meets the verify-output duty,
not a reference-proof duty, and amb67 meets the
UPEM-keep duty, not an unprovable-reference duty).
No distance-122..130 duty requires the action its
mustNot partner forbids, and no ambiguous reading
waives its partner clause.

Scope limits, stated plainly: this does NOT prove
absence of obligation contradiction.  Share-nothing
different-section pairs at line distance >= 131 (main
41418 / ambiguous 11377), bare marker-less duties,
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
lean_head = lean[:40000]
mpairs = near["main_diff_122130"]
apairs = near["amb_diff_122130"]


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
check("diff-122130 slice main 357 / ambiguous 103: live "
      "opposite-modality pairs sharing no surface/"
      "backtick token or thEmit code, different "
      "sections (both present), line distance 122..130, "
      "disjoint from every channel and from the "
      "same-line, all same-section, diff-near20, "
      "diff-2134, diff-3544, diff-4554, diff-5563, "
      "diff-6471, diff-7279, diff-8086, diff-8795, "
      "diff-96104, diff-105112 and diff-113121 "
      "clauses 527 / "
      "amb 70 unchanged",
      len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and len(mpairs) == 357 and len(apairs) == 103
      and len(near["main_diff_113121"]) == 373
      and len(near["amb_diff_113121"]) == 94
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
              and 122 <= abs(clauses[a]["line"]
                            - clauses[b]["line"]) <= 130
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
              and 122 <= abs(amb[a]["line"]
                            - clauses[b]["line"]) <= 130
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
      and not (set(apairs) & set(near["amb_diff_105112"]))
      and not (set(mpairs) & set(near["main_diff_113121"]))
      and not (set(apairs) & set(near["amb_diff_113121"])))
check("partition arithmetic: main universe 58500 = "
      "channel 2899 + thEmit 28 + gated-obj 841 + "
      "gated-surface 6833 + same-line 87 + near 194 + "
      "dist36 307 + dist720 318 + dist2134 320 + "
      "dist3560 334 + dist61plus 253 + diff-near20 386 "
      "+ diff-2134 363 + diff-3544 350 + diff-4554 377 "
      "+ diff-5563 356 + diff-6471 378 + diff-7279 349 "
      "+ diff-8086 336 + diff-8795 317 + diff-96104 362 "
      "+ diff-105112 364 + diff-113121 373 "
      "+ diff-122130 357 "
      "+ different-section beyond130 "
      "41418; ambiguous "
      "universe 16080 = channel 1825 + "
      "gated-surface 1100 + same-line 23 + near 53 + "
      "dist36 87 + dist720 79 + dist2134 86 + "
      "dist3560 74 + dist61plus 12 + diff-near20 74 + "
      "diff-2134 86 + diff-3544 114 + diff-4554 108 + "
      "diff-5563 114 + diff-6471 98 + diff-7279 90 + "
      "diff-8086 113 + diff-8795 139 + diff-96104 115 "
      "+ diff-105112 116 + diff-113121 94 "
      "+ diff-122130 103 "
      "+ different-section beyond130 11377; diff-near20 + "
      "diff-2134 + diff-3544 + diff-4554 + diff-5563 + "
      "diff-6471 + diff-7279 + diff-8086 + diff-8795 + "
      "diff-96104 + diff-105112 + diff-113121 + "
      "diff-122130 + beyond130 "
      "= compiler22 "
      "nothing_diff_section 46086/12741; diff-122130 + "
      "beyond130 = compiler57 beyond121 41775/11480",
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
      and near["main_diff_section_beyond130"] == 41418
      and near["amb_diff_section_beyond130"] == 11377
      and 386 + 363 + 350 + 377 + 356 + 378 + 349 + 336
      + 317 + 362 + 364 + 373 + 357 + 41418 == 46086
      and 74 + 86 + 114 + 108 + 114 + 98 + 90 + 113
      + 139 + 115 + 116 + 94 + 103 + 11377 == 12741
      and 357 + 41418 == 41775
      and 103 + 11377 == 11480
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
part_113121, part_amb_113121 = [], []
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
                and 122 <= d <= 130:
            part_diff.append((a, b))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 113 <= d <= 121:
            part_113121.append((a, b))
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
                and 122 <= d <= 130:
            part_amb_diff.append((ai, ci))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 113 <= d <= 121:
            part_amb_113121.append((ai, ci))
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
check("slice = distance-122..130 part of the compiler22 "
      "nothing_diff_section category (357/103) "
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
      "distance-105..112 part still 364/116 and "
      "distance-113..121 part still 373/94",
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
      and part_amb_105112 == near["amb_diff_105112"]
      and part_113121 == near["main_diff_113121"]
      and part_amb_113121 == near["amb_diff_113121"])

check("diff-122130 slice shape: main 141 must / 149 "
      "mustNot, cond classes [201, 156, 0, 0], distance "
      "counter pinned, top section pair "
      "3.4.1/3.6.1:68 over 70 section "
      "pairs; ambiguous 39 segments / 79 clauses, "
      "distance counter pinned, cond classes "
      "[64, 39, 0, 0], kinds ambProhib 51 / "
      "ambPermit 45 / ambDuty 6 / ambShould 1, clause "
      "modalities must 51 / mustNot 52",
      len({a for a, _b in mpairs}) == 141
      and len({b for _a, b in mpairs}) == 149
      and collections.Counter(
          abs(clauses[a]["line"] - clauses[b]["line"])
          for a, b in mpairs)
      == {122: 33, 123: 40, 124: 50, 125: 34, 126: 47,
          127: 40, 128: 32, 129: 63, 130: 18}
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [201, 156, 0, 0]
      and collections.Counter(
          tuple(sorted((secs[clauses[a]["sec_idx"]],
                        secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs).most_common(1)
      == [(("3.4.1", "3.6.1"), 68)]
      and len({tuple(sorted(
          (secs[clauses[a]["sec_idx"]],
           secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs}) == 70
      and len({a for a, _b in apairs}) == 39
      and len({b for _a, b in apairs}) == 79
      and collections.Counter(
          abs(amb[a]["line"] - clauses[b]["line"])
          for a, b in apairs)
      == {122: 13, 123: 14, 124: 15, 125: 11, 126: 12,
          127: 5, 128: 18, 129: 6, 130: 9}
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [64, 39, 0, 0]
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {'ambProhib': 51, 'ambPermit': 45,
          'ambDuty': 6, 'ambShould': 1}
      and collections.Counter(clauses[b]["modality"]
                              for _a, b in apairs)
      == {'must': 51, 'mustNot': 52})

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
      "shareNothingDiff122130 357, "
      "ambShareNothingDiff122130 103; predicates and "
      "non-vacuity theorems present",
      lean_pairs("shareNothingDiff122130CandidatePairs")
      == mpairs
      and lean_pairs(
          "ambShareNothingDiff122130CandidatePairs")
      == apairs
      and "def shareNothingDiff122130ConflictPair" in lean
      and "def ambShareNothingDiff122130ConflictPair"
      in lean
      and "theorem share_nothing_diff_122130_nonvacuous"
      in lean
      and "theorem amb_share_nothing_diff_122130_nonvacuous"
      in lean)

# --- adjudication ----------------------------------------------
# DESC names every clause occurring in the slice (main
# must/mustNot and ambiguous-side clauses, 308 clauses);
# AMB_DESC names every ambiguous segment (39).  The
# coverage check below pins both key sets exactly, so
# a clause or segment without a written summary fails.
DESC = {
    0: 'recursion banned, TH019 on violation',
    2: 'no silent truncation past physical limits',
    4: 'no silent implementation-defined conversion of ambiguous input',
    6: 'Standalone UPEM must be 2048, no silent conversion',
    7: 'no silent UPEM conversion/rounding (mustNot row)',
    8: 'each glyph requires contours of 1+ vertices',
    9: 'vertex requires x/y/onCurve, omission is not on-curve',
    10: 'onCurve omission not treated as on-curve (mustNot row)',
    11: 'no speculative geometric/resource diagnostics on defective contour items',
    23: 'protected identifiers lexed as Ident, matched as context keywords',
    24: 'listed identifiers banned as user declarations',
    25: 'unit literals are single lexical tokens',
    26: 'unit suffix identifier-boundary constraint',
    27: 'number before .. lexed as IntLiteral plus .. token',
    28: 'float prefix with non-px unit or bare float is TH029',
    30: 'literal converted by symmetric rounding to 26.6',
    31: 'string escapes incl. unicode hex supported',
    32: 'invalid unicode hex escape is fatal TH001',
    33: 'meta objects not stored/passed in runtime memory',
    34: 'intermediate structures not standalone values',
    40: 'tape type annotation / bare tape value banned',
    41: 'tape element type restricted to scalar types',
    42: 'tape length positive const int up to 65534',
    44: 'tape declaration in fn/nested/unsafe banned TH045',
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
    63: 'const subexpressions statically checked on both sides',
    64: 'signed division truncates toward zero',
    65: 'remainder sign follows dividend',
    66: 'arithmetic right shift floors',
    67: 'zero polymorphism only in comparisons',
    68: 'scalar 0 assignment to unit variable banned',
    69: 'ConstExpr set strictly limited to inductive definition',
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
    92: 'exact rational mean/projection, no float rounding flip',
    94: 'duplicate-vertex group not torn apart by edge sorting',
    95: 'non-consecutive/foreign same-coordinate vertices not merged',
    96: 'no material judgment by control-point chord polygon',
    97: 'curve candidate keeps all original vertices, no truncation',
    99: 'slanted edge vertex set not changed for axis mismatch',
    101: 'overlap below 1/2 or non-positive opposing distance is not a candidate pair',
    102: 'same-section candidate edges do not form a pair',
    103: 'section-set-intersecting merged edges do not form a pair',
    104: 'vertex-set-intersecting candidate edges do not form a pair',
    105: 'excluded pair must not block farther opposing pair',
    106: 'only shared vertices between pair boundaries banned',
    108: 'non-minimum-mean high edge is not a candidate pair',
    109: 'tied minimum-mean edges not narrowed by scan order',
    111: 'coverage judged by mathematical definition, no chord approximation',
    113: 'material judgment numeric-flip ban (mustNot row)',
    114: 'gap/cavity-spanning pairs are not candidates',
    115: 'direction/coverage thresholds frozen at rc64 values',
    116: 'threshold freeze (duplicate row)',
    119: 'overlap ov is union measure, not inflated by simple sum',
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
    145: 'direction/overlap/tie comparisons exact rational, no tolerance change',
    149: 'undetermined pair not affecting result must not be diagnostic reason',
    150: 'band width 1e-10 is normative, must not be changed',
    152: 'representation normalization must not be done silently by implementation',
    153: 'the two must not be confused (3.6.1 row)',
    155: 'selector metadata not lost via alias/annotation/upcast',
    156: 'axis inference/phase/diagnostic priority alias-invariant',
    158: 'no TH203 for order-dependent static constraint conflict',
    159: 'Outer align integration only within same pair, not omitted for other pair',
    160: 'edge constituent vertices definition',
    161: 'slanted edge constituent/representative rule deterministic',
    162: 'main boundary is Outer, subordinate is Inner',
    163: 'no SLOOP/SHP output at zero non-representative points (mustNot row)',
    164: 'SHP batch split at 254 vertices (must row)',
    165: 'axis-omitted Shift maps by edge direction deterministically',
    169: 'degenerate/self constraint stays TH068/TH064, not TH055',
    170: 'out-of-range raw_pt not rescued by constraint predicate',
    171: 'val reassignment banned TH009',
    173: 'shadowing outer identifier banned TH011, sibling redeclare allowed',
    175: 'implicit truthiness banned, TH107',
    179: 'void fn fallthrough is implicit return with ENDF',
    180: 'block scope/shadowing rule fixed across implementations',
    181: 'not to confuse with resource-diagnostic exemption',
    182: 'shadowing follows TH011 regardless of context',
    183: 'typed fn returns on all executable paths',
    184: 'no automatic inheritance across call/glyph boundary',
    185: 'identifier case is not a name-resolution basis',
    186: 'zero-contour glyph not passed by extraction omission',
    188: 'compound assignment LHS side effects exactly once',
    190: 'RHS side effect must not change LHS address',
    191: 'old-value read not delayed past RHS evaluation',
    197: 'duplicate block/glyph metrics declaration banned TH050',
    198: 'top-level attribute arguments via existing AttributeArg syntax, 45 reserved words kept',
    199: 'Render attribute omitted: gasp all true, PreserveClearTypeV40 false',
    200: 'unsafe flags lexically inherited by all inner blocks (4.2 row)',
    201: 'static geometric constraint methods only at glyph or non-control unsafe chain',
    202: 'tape length angle-bracket terminator priority rule',
    203: '>> token split at nested angle-bracket end',
    204: 'asm block reserved words lexed as identifiers (lexical relaxation)',
    205: 'WhenArm displacement argument is const px',
    206: 'AsmBlock structured grammar for deterministic parse/encoding/stack analysis',
    207: 'PUSHB/PUSHW/NPUSH encoding constraints',
    212: 'unknown stack effect is TH115, no continuing',
    225: 'GPOS/GSUB LookupList order not changed in principle',
    226: 'kept GPOS/GSUB unchanged incl. lookup order',
    229: 'optimization choice must not change judgments',
    231: 'no accepting over-limit program via smaller actual code',
    232: 'no program diagnostic from actual code over canonical',
    233: 'no silently outputting over-limit font',
    234: 'dead functions not included in output',
    240: 'reference not cancelled for constant operand or algebraic identity',
    242: 'actual helper length at most canonical S_h',
    245: 'deterministic scan so maxTwilight/maxStack/TH102/TH109 agree across compilers',
    248: 'call peak depth accounting incl. argument save/reload and prologue peaks',
    251: 'unbounded stack growth TH102 judgment on all iteration paths',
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
    273: 'partial metrics omission completion order',
    279: 'first glyph must be .notdef',
    281: '.notdef not mapped in cmap',
    284: 'U+FFFF glyph restriction via cmap reservation',
    285: 'Format 4 and Format 12 cmap subtables both emitted',
    286: 'Format 12 contains union of BMP and SMP mappings, U+FFFF excluded',
    287: 'cmap segments assigned deterministically with 0xFFFF sentinel',
    288: 'cmap Format 4 overflow handling when length/segCountX2 exceeds 65535',
    289: 'cmap Format 4/12 and header fixed values',
    290: 'required OpenType tables derived deterministically',
    291: 'glyf/head bbox 16-bit check and setting',
    294: 'glyph-name normalization rule',
    295: 'no choosing alternative instruction sequence freely',
    297: 'zero-contour direct Payload positive length is TH069',
    298: 'not to collapse into TH073',
    299: 'simple glyph every contour has touched point on both axes',
    300: 'TH068 prioritized over TH002, TH002 not reported',
    304: 'static/when placement only at glyph or non-control unsafe chain',
    314: 'when delta on interpolated point runs after its IP',
    315: 'prep head emits INSTCTRL native mode',
    316: 'PreserveNativeOutlines codegen adjustments',
    318: 'preserve rounding suppression (mustNot row)',
    320: 'no whole-operation promotion alternative',
    326: 'when vertex conflicts warn TH203 and apply in source order',
    327: 'when ppem range is inclusive closed interval',
    328: 'when displacement encoding deterministic per operation',
    330: 'no inline push of 32-bit displacement in SHPIX batch',
    332: 'shadow slots assigned in global identity order, counted',
    333: 'unknown write classification not varied by analysis',
    334: 'first forbidden known WS/RS is TH116',
    337: 'Unknown classification/guard not varied by interval analysis',
    339: 'known WS/RS not replaced, TH116 not avoided by guard',
    343: 'no partial-restore optimization changing accounting',
    344: 'no shadow save/restore around asm blocks',
    346: 'fpgm fn frame slots have single static fixed FrameBase offset address',
    348: 'static write analysis guarantees no draw-order race on any rasterizer',
    350: 'shadowing/redeclaration of outer identifiers banned',
    351: 'live-overlapping compiler scratch slots get disjoint slot numbers',
    352: 'MayLeakAsm operand protection sequence generated',
    353: 'assignment RHS evaluation and RS/WS sequence for simple/compound assignment',
    354: 'for variable lifetime/scope limited to the loop',
    355: 'continue label placement runs update expression',
    356: 'branch offset pushed via PushConst32 auto-promotion',
    357: 'multiple cycle position not changed by scan/declaration order',
    358: 'direct/indirect recursion fully banned (5.5.3 row)',
    359: 'fn parameter/return types scalar primitives only',
    360: 'dead functions excluded from FDEF/maxFunctionDefs, Function ID assignment',
    361: 'arguments evaluated left to right, reverse stack layout',
    362: 'call arguments laid out in reverse stack order ArgN..Arg1',
    363: 'PushConst32(FunctionID) then CALL, deterministic push width',
    364: 'fn asm state pollution/leak prevention',
    366: 'non-recursive call result same in interpreter and rasterizer',
    367: 'call result usable in observable rendering form',
    368: 'unimplemented/mismatch not treated as success in tests',
    372: 'geometric/when/stab banned in prep/fpgm/top-level TH022',
    373: 'structured IF/ELSE/EIF expansion stack-consistent',
    376: 'no implicit composite contour access for pure compute',
    378: 'compose offset const funits int16',
    379: 'composite bbox/coordinates within int16 after DAG check',
    380: 'composite bbox int16 (duplicate row)',
    381: 'component flags synthesized by bit rules',
    382: 'direct geometric access in composite banned',
    383: 'pre-compose geometric use still TH032',
    384: 'zero-division guard only inside shared helper',
    385: 'no duplicated guard at call sites',
    387: 'guard omission not spread outside unsafe',
    396: 'stab block placement only under simple glyph via non-control unsafe chain',
    397: 'stab placement diagnostic priority deterministic',
    398: 'stab interval positive const frames, TH044/TH104/TH052 priority',
    399: 'stab glitch flag const bool',
    400: 'stab frame interval division quotient/remainder avoiding overflow',
    401: 'stab discrete step number Schrage model for reproducibility',
    403: 'stab unroll avoids backjump/TH111 via shared helper form',
    408: 'stab target displacement vector derived deterministically',
    413: 'stab exception arm not silently dropped',
    419: 'section 5.2 fixed values not applied to Modify',
    420: 'section 5.2 fixed values not applied (duplicate)',
    421: 'Modify I/O options specified via CLI/config',
    422: 'profile introduction changes no reserved words/EBNF',
    423: 'profile introduction no change (duplicate)',
    424: 'tape rules apply unchanged in Modify',
    427: 'no silently broken Modify output',
    428: 'no silently broken Modify output (duplicate)',
    429: 'signed DSIG neither kept nor silently removed, TH070',
    430: 'new diagnostics in unused numbers, registry synced',
    432: 'Modify option priority order fixed',
    433: 'multiple target specs must name same GID',
    434: 'same GID requirement (duplicate)',
    435: 'gid within numGlyphs range',
    436: 'glyph names resolved also against input font post/cmap glyphs',
    437: 'Modify keeps input unitsPerEm, generalizes by it',
    438: 'modify cast no intermediate overflow, equivalent code',
    439: 'modify cast overflow prevention (duplicate row)',
    440: 'unsupported UPEM diagnosed TH070, not silently 2048',
    441: 'unsupported UPEM TH070 (duplicate row)',
    442: 'rebuilt tables semantically equivalent',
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
    459: 'annotations optional, unannotated form accepted',
    461: 'determined type mismatches diagnosed before generation',
    462: 'source path emits type-annotated AST',
    463: 'annotations do not change generated bytes',
    466: 'Keep+Append allocation starts at baseline values',
    467: 'existing code reference targets not changed',
    468: 'existing reference targets unchanged (duplicate)',
    469: 'program vs offset totals distinguished in judgment',
    472: 'GS init byte sequence fixed canonical form',
    473: 'GS init bytes fixed (duplicate)',
    475: 'stab with existing maxStorage forbidden by default TH073',
    477: 'host writes time to relocated slot, documented',
    478: 'host time-slot responsibility (duplicate)',
    479: 'relocated slot at allocation head, no overlap',
    480: 'must output (5.7.7.5 row)',
    481: 'must output (duplicate row)',
    483: 'recompute at output time',
    484: 'recompute at output (duplicate)',
    485: 'not smaller than existing value when Keep',
    486: 'zero-contour generated instructions not counted',
    488: 'input file opened read-only, not rewritten',
    489: 'input read-only (duplicate)',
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
    501: 'no output when fatal error exists',
    507: 'runtime limit stop not treated as normal completion',
    508: 'infinite loop/over-limit not evidence of success',
    511: 'curve material judgment exact, no float-error flip',
    514: 'no broken/partial output for unsupported formats',
    522: 'mod_mul_div signed term contributions computed per term',
    523: 'resolution conversion exact symmetric rounding, no intermediate overflow',
}
AMB_DESC = {
    5: 'hex literal fraction not allowed',
    7: 'pixel literal minimum under unary minus allowed',
    8: 'leading zeros allowed, not octal',
    9: 'negative literal exception forms allowed, parenthesized forms TH049',
    10: 'leading-dot decimal not recognized, TH001',
    11: 'string literal only for declaration/command arguments, not general expr/asm',
    12: 'zero-polymorphic form satisfies unit expected type',
    13: 'saturation fallback does not excuse static range',
    23: 'sibling tape redeclare allowed, slots unshared',
    25: 'ClearType backward-compatible mode maintainable on FreeType v40',
    26: 'unknown attribute TH001, unsafe modifier may prefix',
    27: 'glyph-level reassignment and unsafe stab/asm placement forms allowed',
    28: 'ComputeMember syntax accepts stab/when/asm so placement violations are diagnosed semantically',
    29: 'UnsafeMember syntactically accepts TapeDecl so TH045 is diagnosed semantically',
    35: 'blank glyph lsb/advance defaults by scalar',
    37: 'post glyph-name safe charset and length',
    39: 'composite glyph excluded from direct Payload, instructions preserved via WE_HAVE_INSTRUCTIONS',
    40: 'constraint conflict makes DoF diagnosis unfixed',
    43: 'cycle edge definition',
    44: 'multiple compose in one glyph banned TH050',
    46: 'pure computation allowed inside composite glyph',
    48: 'stab All instruction-cap risk TH238',
    49: 'unconfirmable DSIG structure is TH070',
    51: 'unresolvable conflict is TH073',
    52: 'target glyph specified by gid, name and/or unicode',
    53: 'uninterpretable embedded instructions TH070, not dropped',
    54: 'keep-append FDEF ID overlap/unprovable is TH073',
    55: 'mixed unresolvable removal causes: no partial, TH073',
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
    'intro_lexical': [23, 25, 26, 27, 28, 30, 31, 32],
    'tape_type_const': [41, 42, 47, 48, 51, 52, 56, 57, 63, 64, 65, 66, 67, 69, 75, 76, 77, 78, 79],
    'geometry_extract': [85, 122, 125, 132, 133, 137, 160, 161, 162, 164, 165],
    'scope_compound_top': [179, 183, 188, 198, 199, 200, 201],
    'asm_stack_tables': [202, 203, 204, 205, 206, 207, 242, 245, 248, 251, 252, 253, 254, 255, 256, 257, 259, 268, 270, 273, 279, 285, 286, 287, 288, 289, 290, 291, 294],
    'phase_when_storage_fn': [297, 299, 314, 315, 316, 326, 327, 328, 332, 334, 346, 348, 351, 352, 353, 354, 355, 356, 359, 360, 361, 362, 363, 373],
    'composite_stab_arith': [378, 379, 380, 381, 384, 396, 397, 398, 399, 400, 403, 408],
    'modify_type': [421, 430, 432, 433, 434, 435, 438, 439, 440, 441, 442, 446, 448, 449, 456, 457, 459, 461, 462, 469, 475, 477, 478, 480, 481, 483, 484, 499, 500, 522, 523],
}
AMB_BUCKETS = {
    'intro_lexical': [0, 2, 4, 6, 8, 9, 33],
    'tape_type_const': [51, 52, 54, 56, 57, 63, 64, 65, 66, 84],
    'geometry_extract': [87, 152, 153, 155, 156, 158, 159, 163, 169, 170],
    'scope_compound_top': [171, 180, 181],
    'asm_stack_tables': [232, 233, 234, 257, 258, 259],
    'phase_when_storage_fn': [318, 320, 348, 350, 354, 355, 364, 366, 367],
    'composite_stab_arith': [384, 400, 401],
    'modify_type': [429, 430, 432, 433, 434, 435, 436, 437, 448, 449, 466, 467, 468, 475, 477, 478, 480, 481, 483, 484, 488, 489, 491, 492, 493, 494, 495, 496, 497, 498, 523],
}
# Thematic buckets partition the 141 must members and
# the 79 ambiguous-side clause members; each group
# rationale is assembled naming every member with its
# DESC summary, split by bucket subcluster.
# C exceptions: none in this slice; no main pair
# is two sides of one mechanism (212 unknown-effect
# TH115 against 245/248 deterministic stack scan /
# call-peak accounting is D by the earlier
# calibration).  See docstring.
MAIN_C = {}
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
check("adjudication coverage: DESC keys = 308 slice "
      "clauses, AMB_DESC keys = 39 segments, buckets "
      "partition 141 must / 79 ambiguous-side clauses, "
      "every rationale names all members (named "
      "357/103, omissions 0), C exceptions in-group; "
      "main C 0 / D 357, ambiguous C 0 / D 103, "
      "confirmed contradictions 0 in this slice",
      set(DESC) == ({x for p in mpairs for x in p}
                    | {b for _a, b in apairs})
      and set(AMB_DESC) == {a for a, _b in apairs}
      and ok_m and (c_m, d_m, named_m) == (0, 357, 357)
      and ok_a and (c_a, d_a, named_a) == (0, 103, 103))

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
bad_buckets["intro_lexical"].remove(23)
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
check("semantic header: round 58 diff-122130 tier "
      "357/103 enumerated and adjudicated, gated "
      "category fully partitioned, residual "
      "UNADJUDICATED, absence NOT established, no "
      "sorry/axiom/native_decide",
      "round 58" in lean_head
      and "shareNothingDiff122130CandidatePairs"
      in lean_head
      and "ambShareNothingDiff122130CandidatePairs"
      in lean_head
      and "357" in lean_head
      and "ambiguous=" in lean_head
      and "103" in lean_head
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
       synth("mustNot", 127, sec=4),      # 18 diff d117
       synth("mustNot", 136, sec=4)]      # 19 diff d126
g = ex.share_nothing_near_analysis(cls, [])
check("synthetic main: near/same-line/dist720/"
      "diff-2134/diff-3544/diff-4554/diff-5563/"
      "diff-6471/diff-7279/diff-8086/diff-8795/"
      "diff-96104/diff-105112/diff-113121/diff-122130 "
      "tiers "
      "fire, shared-token/mention/may pairs do not; "
      "diff total = near20 + diff-2134 + diff-3544 + "
      "diff-4554 + diff-5563 + diff-6471 + diff-7279 "
      "+ diff-8086 + diff-8795 + diff-96104 + "
      "diff-105112 + diff-113121 + diff-122130 + "
      "beyond130",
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
      and g["main_diff_122130"] == [(0, 19), (6, 19)]
      and g["main_diff_section"] == 24
      and g["main_diff_section_beyond20"] == 24
      and g["main_diff_section_beyond34"] == 22
      and g["main_diff_section_beyond44"] == 20
      and g["main_diff_section_beyond54"] == 18
      and g["main_diff_section_beyond63"] == 16
      and g["main_diff_section_beyond71"] == 14
      and g["main_diff_section_beyond79"] == 12
      and g["main_diff_section_beyond86"] == 10
      and g["main_diff_section_beyond95"] == 8
      and g["main_diff_section_beyond104"] == 6
      and g["main_diff_section_beyond112"] == 4
      and g["main_diff_section_beyond121"] == 2
      and g["main_diff_section_beyond130"] == 0)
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
        synth("mustNot", 132, sec=4),     # 26 diff d122
        synth("mustNot", 140, sec=4),     # 27 diff d130
        synth("mustNot", 141, sec=4)]     # 28 diff d131
g2 = ex.share_nothing_near_analysis(cls2, [])
check("synthetic main boundary: distance 122 and 130 "
      "in slice, distance 121 in diff-113121, "
      "distance 112 in diff-105112, "
      "distance 104 in diff-96104, distance "
      "95 in diff-8795, distance "
      "86 in diff-8086, distance "
      "79 in diff-7279, distance "
      "71 in diff-6471, distance "
      "63 in diff-5563, distance "
      "54 in diff-4554, distance "
      "44 in diff-3544, distance 34 in diff-2134, "
      "distance 20 in diff-near20, distance 131 and "
      "missing-section in beyond130 residual, "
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
      and g2["main_diff_122130"] == [(0, 26), (0, 27)]
      and g2["main_diff_section"] == 27
      and g2["main_diff_section_beyond20"] == 26
      and g2["main_diff_section_beyond34"] == 24
      and g2["main_diff_section_beyond44"] == 22
      and g2["main_diff_section_beyond54"] == 20
      and g2["main_diff_section_beyond63"] == 18
      and g2["main_diff_section_beyond71"] == 16
      and g2["main_diff_section_beyond79"] == 14
      and g2["main_diff_section_beyond86"] == 12
      and g2["main_diff_section_beyond95"] == 10
      and g2["main_diff_section_beyond104"] == 8
      and g2["main_diff_section_beyond112"] == 6
      and g2["main_diff_section_beyond121"] == 4
      and g2["main_diff_section_beyond130"] == 2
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
check("synthetic ambiguous: ambPermit diff-122130 "
      "fires, historical segment does not, ambProhib "
      "pairs with must in near tier",
      ga["amb_diff_122130"] == [(0, 19)]
      and ga["amb_diff_113121"] == [(0, 18)]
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
      and ga["amb_diff_section"] == 12
      and ga["amb_diff_section_beyond20"] == 12
      and ga["amb_diff_section_beyond34"] == 11
      and ga["amb_diff_section_beyond44"] == 10
      and ga["amb_diff_section_beyond54"] == 9
      and ga["amb_diff_section_beyond63"] == 8
      and ga["amb_diff_section_beyond71"] == 7
      and ga["amb_diff_section_beyond79"] == 6
      and ga["amb_diff_section_beyond86"] == 5
      and ga["amb_diff_section_beyond95"] == 4
      and ga["amb_diff_section_beyond104"] == 3
      and ga["amb_diff_section_beyond112"] == 2
      and ga["amb_diff_section_beyond121"] == 1
      and ga["amb_diff_section_beyond130"] == 0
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

print(f"RESULT compiler58 K08: share-nothing "
      f"different-section distance-122..130 tier main "
      f"357 (C {c_m} / D {d_m}) / ambiguous 103 "
      f"(C {c_a} / D {d_a}) adjudicated, confirmed "
      f"contradictions 0 in this slice; residual "
      f"different-section beyond130 main 41418 / "
      f"ambiguous 11377 and other layers "
      f"UNADJUDICATED; absence of obligation "
      f"contradiction NOT proven; no GA/freeze/"
      f"completion; {count} checks, "
      f"{len(fails)} failures")
sys.exit(1 if fails else 0)
