#!/usr/bin/env python3
"""K08 compiler66: share-nothing different-section pairs
at line distance 177..183 (main 417 / ambiguous 80), the
next different-section proximity tier after the
compiler65 distance 170..176 tier.

Slice selection (measured): the remaining share-nothing
different-section layer after compiler65 is main 39631
/ ambiguous 10837 at line distance >= 177.  Distance
177..182 is main 366 / ambiguous 77 (443 pairs, below
the roughly 450..500 one-round scale), distance
177..183 is main 417 / ambiguous 80 (497 pairs, taken
here), distance 177..184 is main 467 / ambiguous 92
(559 pairs, over the scale); the upper end was adjusted
to 183 on this measurement.  Membership (share no
surface token, backtick token or thEmit code; different
sections, both section indices present; line distance
177..183) uses no df threshold, so the slice is
df-independent given clause extraction.  The Lean
share-nothing predicate expressibility established at
compiler40 is re-verified here over both whole pair
universes (0 mismatches).  Enumerated as
shareNothingDiff177183CandidatePairs /
ambShareNothingDiff177183CandidatePairs (chunk target
25, as in compiler40..65).

Baseline: spec SHA-256
fceadec05fed0543a8a2fa08e0cbe42bc9c0aaf3557064a42af727fbe7572696
at track start (the compiler65 integration end state),
clauses 527, ambiguous segments 70.  The spec text was
not edited in this track.  During the track the
parallel system A spec edit landed and the spec hash
moved to
8d52b2227304d3413ffa4026afb5dcc1d29d66ad4a9042b79da30201a26c7bd9;
clause/segment counts, modality counts and this
slice's pair sets were re-verified identical after the
move, and the generated tables were regenerated and
re-synced in-track (the normative generated diff is
the spec-hash line only).  If a further parallel
system A spec edit lands, the integrator must re-check
pair-set movement mechanically before merging (this
test pins the pair sets; generated tables and sync
must be re-confirmed at integration; a spec-hash-line-
only generated diff is acceptable).

Adjudication (every different-section distance-177..183
pair read; main pairs grouped by mustNot clause,
ambiguous pairs by segment, members split into
thematic-bucket subclusters, every rationale naming
all its members, mechanically checked with zero
omissions; C = complementary/coordinated sides of one
mechanism, D = different action/object, following the
compiler22/40..65 calibration -- pair formation
against its exclusion criteria and diagnostic-boundary
pairs are C, threshold-freeze bans against pair
formation, candidate-edge definitions against
exactness/material bans, the general invariance
duties against specific pair exclusions, and the
deterministic stack-depth analysis duties against the
unknown-stack-effect TH115 ban are D; confirmed
contradictions 0 in this slice): main C 0 / D 417,
ambiguous C 1 / D 79.  No main pair in this slice is
two sides of one mechanism: the speculative-diagnostic
and reserved-identifier bans meet contour/raw_pt
const-index and division/remainder duties, the
intermediate-structure ban meets UPEM/contour/vertex
input duties, the tape-annotation, tape-scope and
tape-element-type bans meet candidate-edge, pair-
formation, material and tie duties, the adjacent-slot
and Safe-diagnosis-switch bans meet UTF-8/BOM, fatal-
syntax, exactness and extraction-consistency duties,
the comparison, zero-comparison and bool-arithmetic
bans meet reserved-identifier and edge-constituent/
assignment/SLOOP/shift duties, the scalar-zero
assignment ban meets the unit-literal lexing duty, the
constness-extension, dynamic-tape-index TH044 and
implicit-coercion bans meet literal-rounding, scope/
bool-condition/return duties, the InterpolateBetween
conflict ban meets the attribute-argument duty, the
geometry exactness/vertex/material/pair-formation/
threshold/tie/alias/band/batch/workload/representation/
selector-metadata/curve-extreme/flat-segment bans meet
tape diagnostic-priority/element-type/length/scope/
index/allocation/zero-initialization/clamp and
geometric-placement duties, the SLOOP ban meets the
zero-polymorphism boundary duty, the other-axis and
degenerate-constraint/raw_pt-rescue bans meet const-
remainder/subexpression/division, zero-polymorphism,
const-expression, asm-lexical/grammar/PUSH and when-
argument duties, the val-reassignment, truthiness,
shadowing, inheritance, name-classification,
zero-contour and name-resolution bans meet asm/PUSH,
diagnostic-priority and cast duties, the stack-depth
and TH115 bans meet gasp-default and unsafe-inheritance
duties, the Standalone-fixed-value, layout, GPOS/GSUB,
dead-function, reference-cancellation, must_clear_out,
top-level-selector, ConstrainTo-CVT, metrics-rsb,
.notdef-cmap and U+FFFF bans meet metrics-const,
selector, tape angle-bracket, cmap/table/bbox,
loop-stack, Modify-unspecified, GPOS-sort, guard/
shadow, canonical-accounting, resource-analysis,
assignment-sequence and for-scope/continue/branch-push
duties, the alternative-sequence, TH073-collapse and
TH068-priority bans meet helper-length, fn-type/dead-
function/argument-layout/CALL and asm-state duties,
the whole-operation-promotion ban meets loop-stack
and composite duties, the unknown-classification,
known-WS/RS, partial-restore and asm save/restore
bans meet maxZones, scalar-emulation, metrics,
selector, shift-range/guard/expansion duties (unknown
classification against scalar duties is D, as before),
the shadowing, cycle-position, recursion, test-success
and prep-geometric bans meet GPOS-offset, stab-time,
post-table, Standalone/CLI, constraint-counting/
Modify-unsupported and phase/MDRP/SLOOP duties, the
composite-access, guard-duplication/omission, stab-
exception, Modify fixed-value/reserved-word, broken-
output, DSIG, metadata-overwrite, Phantom, old-
reference, dead-exclusion, unknown-type, existing-code-
reference, SCVTCI cut-in, unverified-means, contour-
item, heuristic-candidate, fatal-no-output and
infinite-loop bans meet when/SHPIX/DELTAP, target-GID/
gid/glyph-name, execution-order, annotation, call-
depth/observation, strict-types, shadow-backup,
Keep+Append allocation, stab-time/unroll, stepping,
context-priority/raw_pt, Standalone, registry,
diagnostic-allocation, glyph-name/UPEM, serializer-
equivalence, unchanged-glyph, selector-determinism/
ambiguity-diagnosis and backjump-limit duties.  One
ambiguous pair is two sides of one mechanism: amb51
(unresolvable conflict is TH073) against clause 475
(stab use with existing maxStorage is forbidden by
default and diagnosed TH073) is the general
unresolvable-conflict diagnostic rule against its
specific stab-coexistence instance, hence C; amb51
against the host time-slot responsibility duties
477/478 is D.  No other ambiguous pair is two sides
of one mechanism (the BOM, whitespace, comment,
string and non-ASCII segments meet adjacent-slot/
Safe-diagnosis, tape clamp/zero-initialization and
unit-arithmetic duties, the literal-minimum and
leading-zero segments meet the constness-extension
ban, the direction-test, pair-formation and Middle
segments meet tape-annotation/scope/element-type
bans, the sibling-tape segment meets the implicit-
coercion ban, the ClearType and unsafe-modifier
segments meet stack-depth/TH115 bans, the
ComputeMember and UnsafeMember segments meet curve-
extreme/flat/tie and degenerate/raw_pt bans, the
subtable-order, loca-format, alternative-version and
tokens-prior segments meet top-level-selector,
ConstrainTo-CVT, layout/GPOS/tape-slot/optimization,
unknown-classification, known-WS/RS and partial-
restore bans, the glyph-name segment meets the
recursion ban, the constraint-conflict segment meets
helper-length, asm-state and call-depth duties, the
cycle-edge segment meets the Modify fixed-value ban,
the duplicate-compose and pure-computation segments
meet Shift/when-const and SHPIX inline-push bans, the
stab-cap segment meets for-scope/continue/branch-push
duties, the DSIG, semantic-conflict, target-
specification, uninterpretable-embedded, composite-
pure, scalar-annotation, void-type and unannotated-
decl segments meet shadow-backup/Keep+Append,
composite/relocation, guard-duplication, Schrage,
RNG-storage, Modify fixed-value/reserved-word,
registry-freeze and Modify-unsupported duties).  No
distance-177..183 duty requires the action its
mustNot partner forbids, and no ambiguous reading
waives its partner clause.

Scope limits, stated plainly: this does NOT prove
absence of obligation contradiction.  Share-nothing
different-section pairs at line distance >= 184 (main
39214 / ambiguous 10757), bare marker-less duties,
the marked ambiguous form as an independent
obligation against opposite clauses elsewhere, and
may/should pairings remain UNADJUDICATED.  No
GA/freeze/completion declaration.  rc64 frozen
version untouched.
"""
import collections
import hashlib
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import extract_normative71 as norm  # noqa: E402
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
mpairs = near["main_diff_177183"]
apairs = near["amb_diff_177183"]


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
check("diff-177183 slice main 417 / ambiguous 80: live "
      "opposite-modality pairs sharing no surface/"
      "backtick token or thEmit code, different "
      "sections (both present), line distance 177..183, "
      "disjoint from every channel and from the "
      "same-line, all same-section, diff-near20, "
      "diff-2134, diff-3544, diff-4554, diff-5563, "
      "diff-6471, diff-7279, diff-8086, diff-8795, "
      "diff-96104, diff-105112, diff-113121, "
      "diff-122130, diff-131139, diff-140151, "
      "diff-152161, diff-162169 and diff-170176 "
      "clauses 527 / "
      "amb 70 unchanged",
      len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and len(mpairs) == 417 and len(apairs) == 80
      and len(near["main_diff_170176"]) == 370
      and len(near["amb_diff_170176"]) == 102
      and len(near["main_diff_162169"]) == 326
      and len(near["amb_diff_162169"]) == 124
      and len(near["main_diff_152161"]) == 346
      and len(near["amb_diff_152161"]) == 118
      and len(near["main_diff_140151"]) == 376
      and len(near["amb_diff_140151"]) == 83
      and len(near["main_diff_131139"]) == 369
      and len(near["amb_diff_131139"]) == 113
      and len(near["main_diff_122130"]) == 357
      and len(near["amb_diff_122130"]) == 103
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
              and 177 <= abs(clauses[a]["line"]
                            - clauses[b]["line"]) <= 183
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
              and 177 <= abs(amb[a]["line"]
                            - clauses[b]["line"]) <= 183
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
      and not (set(apairs) & set(near["amb_diff_113121"]))
      and not (set(mpairs) & set(near["main_diff_122130"]))
      and not (set(apairs) & set(near["amb_diff_122130"]))
      and not (set(mpairs) & set(near["main_diff_131139"]))
      and not (set(apairs) & set(near["amb_diff_131139"]))
      and not (set(mpairs) & set(near["main_diff_140151"]))
      and not (set(apairs) & set(near["amb_diff_140151"]))
      and not (set(mpairs) & set(near["main_diff_152161"]))
      and not (set(apairs) & set(near["amb_diff_152161"]))
      and not (set(mpairs) & set(near["main_diff_162169"]))
      and not (set(apairs) & set(near["amb_diff_162169"]))
      and not (set(mpairs) & set(near["main_diff_170176"]))
      and not (set(apairs) & set(near["amb_diff_170176"])))
check("partition arithmetic: main universe 58500 = "
      "channel 2899 + thEmit 28 + gated-obj 841 + "
      "gated-surface 6833 + same-line 87 + near 194 + "
      "dist36 307 + dist720 318 + dist2134 320 + "
      "dist3560 334 + dist61plus 253 + diff-near20 386 "
      "+ diff-2134 363 + diff-3544 350 + diff-4554 377 "
      "+ diff-5563 356 + diff-6471 378 + diff-7279 349 "
      "+ diff-8086 336 + diff-8795 317 + diff-96104 362 "
      "+ diff-105112 364 + diff-113121 373 "
      "+ diff-122130 357 + diff-131139 369 "
      "+ diff-140151 376 + diff-152161 346 "
      "+ diff-162169 326 + diff-170176 370 "
      "+ diff-177183 417 "
      "+ different-section beyond183 "
      "39214; ambiguous "
      "universe 16080 = channel 1825 + "
      "gated-surface 1100 + same-line 23 + near 53 + "
      "dist36 87 + dist720 79 + dist2134 86 + "
      "dist3560 74 + dist61plus 12 + diff-near20 74 + "
      "diff-2134 86 + diff-3544 114 + diff-4554 108 + "
      "diff-5563 114 + diff-6471 98 + diff-7279 90 + "
      "diff-8086 113 + diff-8795 139 + diff-96104 115 "
      "+ diff-105112 116 + diff-113121 94 "
      "+ diff-122130 103 + diff-131139 113 "
      "+ diff-140151 83 + diff-152161 118 "
      "+ diff-162169 124 + diff-170176 102 "
      "+ diff-177183 80 "
      "+ different-section beyond183 10757; diff-near20 + "
      "diff-2134 + diff-3544 + diff-4554 + diff-5563 + "
      "diff-6471 + diff-7279 + diff-8086 + diff-8795 + "
      "diff-96104 + diff-105112 + diff-113121 + "
      "diff-122130 + diff-131139 + diff-140151 + "
      "diff-152161 + diff-162169 + diff-170176 + "
      "diff-177183 + beyond183 = compiler22 "
      "nothing_diff_section 46086/12741; diff-177183 + "
      "beyond183 = compiler65 beyond176 39631/10837",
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
      and near["main_diff_section_beyond139"] == 41049
      and near["amb_diff_section_beyond139"] == 11264
      and near["main_diff_section_beyond151"] == 40673
      and near["amb_diff_section_beyond151"] == 11181
      and near["main_diff_section_beyond161"] == 40327
      and near["amb_diff_section_beyond161"] == 11063
      and near["main_diff_section_beyond169"] == 40001
      and near["amb_diff_section_beyond169"] == 10939
      and near["main_diff_section_beyond176"] == 39631
      and near["amb_diff_section_beyond176"] == 10837
      and near["main_diff_section_beyond183"] == 39214
      and near["amb_diff_section_beyond183"] == 10757
      and 386 + 363 + 350 + 377 + 356 + 378 + 349 + 336
      + 317 + 362 + 364 + 373 + 357 + 369 + 376 + 346
      + 326 + 370 + 417 + 39214 == 46086
      and 74 + 86 + 114 + 108 + 114 + 98 + 90 + 113
      + 139 + 115 + 116 + 94 + 103 + 113 + 83 + 118
      + 124 + 102 + 80 + 10757 == 12741
      and 370 + 39631 == 40001
      and 102 + 10837 == 10939
      and 417 + 39214 == 39631
      and 80 + 10757 == 10837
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
part_122130, part_amb_122130 = [], []
part_131139, part_amb_131139 = [], []
part_140151, part_amb_140151 = [], []
part_152161, part_amb_152161 = [], []
part_162169, part_amb_162169 = [], []
part_170176, part_amb_170176 = [], []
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
                and 177 <= d <= 183:
            part_diff.append((a, b))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 170 <= d <= 176:
            part_170176.append((a, b))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 162 <= d <= 169:
            part_162169.append((a, b))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 152 <= d <= 161:
            part_152161.append((a, b))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 140 <= d <= 151:
            part_140151.append((a, b))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 131 <= d <= 139:
            part_131139.append((a, b))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 122 <= d <= 130:
            part_122130.append((a, b))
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
                and 177 <= d <= 183:
            part_amb_diff.append((ai, ci))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 170 <= d <= 176:
            part_amb_170176.append((ai, ci))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 162 <= d <= 169:
            part_amb_162169.append((ai, ci))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 152 <= d <= 161:
            part_amb_152161.append((ai, ci))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 140 <= d <= 151:
            part_amb_140151.append((ai, ci))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 131 <= d <= 139:
            part_amb_131139.append((ai, ci))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 122 <= d <= 130:
            part_amb_122130.append((ai, ci))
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
check("slice = distance-177..183 part of the compiler22 "
      "nothing_diff_section category (417/80) "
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
      "distance-105..112 part still 364/116, "
      "distance-113..121 part still 373/94 and "
      "distance-122..130 part still 357/103 and "
      "distance-131..139 part still 369/113 and "
      "distance-140..151 part still 376/83, "
      "distance-152..161 part still 346/118, "
      "distance-162..169 part still 326/124 and "
      "distance-170..176 part still 370/102",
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
      and part_amb_113121 == near["amb_diff_113121"]
      and part_122130 == near["main_diff_122130"]
      and part_amb_122130 == near["amb_diff_122130"]
      and part_131139 == near["main_diff_131139"]
      and part_amb_131139 == near["amb_diff_131139"]
      and part_140151 == near["main_diff_140151"]
      and part_amb_140151 == near["amb_diff_140151"]
      and part_152161 == near["main_diff_152161"]
      and part_amb_152161 == near["amb_diff_152161"]
      and part_162169 == near["main_diff_162169"]
      and part_amb_162169 == near["amb_diff_162169"]
      and part_170176 == near["main_diff_170176"]
      and part_amb_170176 == near["amb_diff_170176"])

check("diff-177183 slice shape: main 160 must / 118 "
      "mustNot, cond classes [281, 136, 0, 0], distance "
      "counter pinned, top section pair "
      "3.3/3.6.1:205 over 61 section "
      "pairs; ambiguous 37 segments / 56 clauses, "
      "distance counter pinned, cond classes "
      "[53, 27, 0, 0], kinds ambPermit 45 / "
      "ambProhib 28 / ambDuty 7, clause "
      "modalities mustNot 52 / must 28",
      len({a for a, _b in mpairs}) == 160
      and len({b for _a, b in mpairs}) == 118
      and collections.Counter(
          abs(clauses[a]["line"] - clauses[b]["line"])
          for a, b in mpairs)
      == {177: 49, 178: 59, 179: 62, 180: 65, 181: 59,
          182: 72, 183: 51}
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [281, 136, 0, 0]
      and collections.Counter(
          tuple(sorted((secs[clauses[a]["sec_idx"]],
                        secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs).most_common(1)
      == [(("3.3", "3.6.1"), 205)]
      and len({tuple(sorted(
          (secs[clauses[a]["sec_idx"]],
           secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs}) == 61
      and len({a for a, _b in apairs}) == 37
      and len({b for _a, b in apairs}) == 56
      and collections.Counter(
          abs(amb[a]["line"] - clauses[b]["line"])
          for a, b in apairs)
      == {177: 24, 178: 9, 179: 12, 180: 13, 181: 10,
          182: 9, 183: 3}
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [53, 27, 0, 0]
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {'ambPermit': 45, 'ambProhib': 28,
          'ambDuty': 7}
      and collections.Counter(clauses[b]["modality"]
                              for _a, b in apairs)
      == {'mustNot': 52, 'must': 28})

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
      "shareNothingDiff177183 417, "
      "ambShareNothingDiff177183 80; predicates and "
      "non-vacuity theorems present",
      lean_pairs("shareNothingDiff177183CandidatePairs")
      == mpairs
      and lean_pairs(
          "ambShareNothingDiff177183CandidatePairs")
      == apairs
      and "def shareNothingDiff177183ConflictPair" in lean
      and "def ambShareNothingDiff177183ConflictPair"
      in lean
      and "theorem share_nothing_diff_177183_nonvacuous"
      in lean
      and "theorem amb_share_nothing_diff_177183_nonvacuous"
      in lean)

# --- adjudication ----------------------------------------------
# DESC names every clause occurring in the slice (main
# must/mustNot and ambiguous-side clauses, 288 clauses);
# AMB_DESC names every ambiguous segment (37).  The
# coverage check below pins both key sets exactly, so
# a clause or segment without a written summary fails.
DESC = {
    6: 'Standalone UPEM must be 2048, no silent conversion',
    8: 'each glyph requires contours of 1+ vertices',
    9: 'vertex requires x/y/onCurve, omission is not on-curve',
    11: 'no speculative geometric/resource diagnostics on defective contour items',
    17: 'source must be UTF-8',
    18: 'BOM tolerated and must be ignored',
    19: 'grammar violation is fatal TH001',
    23: 'protected identifiers lexed as Ident, matched as context keywords',
    24: 'listed identifiers banned as user declarations',
    25: 'unit literals are single lexical tokens',
    30: 'literal converted by symmetric rounding to 26.6',
    34: 'intermediate structures not standalone values',
    35: 'Contour index is const int in range',
    36: 'raw_pt index is const int expression',
    39: 'tape declaration diagnostic priority order',
    40: 'tape type annotation / bare tape value banned',
    41: 'tape element type restricted to scalar types',
    42: 'tape length positive const int up to 65534',
    43: 'tape declared only global/glyph/compute-direct',
    44: 'tape declaration in fn/nested/unsafe banned TH045',
    45: 'tape index expression must be scalar int',
    46: 'unit/bool tape element type banned TH104',
    47: 'sibling tape declarations get unshared slots',
    48: 'tape slots zero-initialized by canonical sequence',
    49: 'const tape index out of range is TH025',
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
    67: 'zero polymorphism only in comparisons',
    68: 'scalar 0 assignment to unit variable banned',
    69: 'ConstExpr set strictly limited to inductive definition',
    71: 'diagnostic priority: context, inner error, constness, type, range',
    72: 'no extending constness requirement beyond table',
    73: 'dynamic tape index allowed, no TH044 for it',
    74: 'implicit coercion banned',
    75: 'conversion only via explicit cast',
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
    123: 'unused-side-only difference is not TH067, unused result not generated',
    124: 'unused-side tie rule (duplicate row)',
    125: 'extraction API takes used member, no-member means whole pair',
    126: 'pair alias binding alone not judged as whole-pair use',
    127: 'Outer is not always the left boundary',
    128: 'band candidates not partially selected by material/contour/Y',
    129: 'Baseline/CapHeight multiplicity is not a tie, no TH067 for it',
    130: 'batch split boundary must not change semantics',
    133: 'float pre-judgment near boundary must fall back to exact judgment (must row)',
    134: 'float pre-judgment must not change conclusion by approximation (mustNot row)',
    135: 'workload/time limits must not change acceptance or diagnostics',
    137: 'verification and generation use same extraction rule, no re-extraction change',
    138: 'verification/generation same extraction, no re-extraction change (mustNot row)',
    139: 'Modify curve_extreme defined in single extraction API, no per-path semantics',
    140: 'axis-flat contour piece is one candidate, no self tie competition',
    141: 'candidate selection must not depend on scan order, TH067 only if multiple components remain',
    160: 'edge constituent vertices definition',
    161: 'slanted edge constituent/representative rule deterministic',
    162: 'main boundary is Outer, subordinate is Inner',
    163: 'no SLOOP/SHP output at zero non-representative points (mustNot row)',
    164: 'SHP batch split at 254 vertices (must row)',
    165: 'axis-omitted Shift maps by edge direction deterministically',
    168: 'other-axis target is not a constraint, no cross-axis TH064',
    169: 'degenerate/self constraint stays TH068/TH064, not TH055',
    170: 'out-of-range raw_pt not rescued by constraint predicate',
    171: 'val reassignment banned TH009',
    172: 'lexical block scope of locals and tape',
    174: 'control condition must be bool',
    175: 'implicit truthiness banned, TH107',
    176: 'typed fn must return on all paths',
    177: 'definite-return analysis is syntactic',
    182: 'shadowing follows TH011 regardless of context',
    183: 'typed fn returns on all executable paths',
    184: 'no automatic inheritance across call/glyph boundary',
    185: 'identifier case is not a name-resolution basis',
    186: 'zero-contour glyph not passed by extraction omission',
    187: 'name resolution not omitted outside body scan',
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
    211: 'no path-dependent stack depth left in code',
    212: 'unknown stack effect is TH115, no continuing',
    220: 'Standalone fixed values not auto-applied to Modify',
    221: 'unspecified Modify input diagnosed, not substituted',
    222: 'layout choice must not change acceptance/semantics',
    223: 'only listed layout choices allowed',
    224: 'GPOS/GSUB records keep tag-ascending order',
    225: 'GPOS/GSUB LookupList order not changed in principle',
    226: 'kept GPOS/GSUB unchanged incl. lookup order',
    227: 'global and glyph tape slots not overlapped',
    229: 'optimization choice must not change judgments',
    230: 'actual generated quantities must not exceed canonical accounting',
    234: 'dead functions not included in output',
    235: 'compiler generates the section 5.2 binary tables from static resource and call-graph analysis',
    240: 'reference not cancelled for constant operand or algebraic identity',
    242: 'actual helper length at most canonical S_h',
    251: 'unbounded stack growth TH102 judgment on all iteration paths',
    252: 'must_clear_back path stack cleared to zero, depth accounting',
    253: 'shrinking non-clear back edge contributes 0 at loop exit',
    254: 'gradually shrinking depth widened to d_min_rem 0',
    255: 'loop bucket worklist widening, no old iteration cap',
    256: 'all qualifying loop destinations enqueued without total cap',
    257: 'loop exit merges zero-iteration, break and back-edge paths',
    258: 'must_clear_out not promoted by loop body',
    265: 'maxZones always 1 or 2',
    266: 'metrics RHS const funits in int16 range',
    267: 'geometric selectors in top-level decls banned',
    268: 'geometric selector in top-level decl is TH022 (must row)',
    269: 'ConstrainTo token in CVT context banned TH036',
    270: 'metrics RHS const funits, TH044 before TH104',
    272: 'no TH201 warning for declared zero-width glyph with omitted/consistent rsb',
    277: 'GPOS offsets within uint16 after splitting',
    281: '.notdef not mapped in cmap',
    284: 'U+FFFF glyph restriction via cmap reservation',
    289: 'cmap Format 4/12 and header fixed values',
    290: 'required OpenType tables derived deterministically',
    291: 'glyf/head bbox 16-bit check and setting',
    292: 'glyph names output in post Format 2.0',
    293: 'post header fixed values for exact-match build',
    294: 'glyph-name normalization rule',
    295: 'no choosing alternative instruction sequence freely',
    298: 'not to collapse into TH073',
    300: 'TH068 prioritized over TH002, TH002 not reported',
    301: 'geometric operation counts as constraint only if it touches a Zone 1 vertex',
    302: 'bytecode generation follows 7-phase order',
    305: 'Phase 2 MDAP/MDRP/MIRP flags and SHP follow per edge',
    307: 'SHP batch split (must row)',
    320: 'no whole-operation promotion alternative',
    321: 'single point uses axis-explicit ShiftX/ShiftY',
    322: 'when displacement argument is const px',
    323: 'WhenBlock placement context constraint',
    324: 'when placement diagnostic priority TH022/TH032/TH056',
    328: 'when displacement encoding deterministic per operation',
    329: 'DELTAP batch cap is 127 arg/pt pairs',
    330: 'no inline push of 32-bit displacement in SHPIX batch',
    331: 'promoted SHPIX displacement pre-stored in temp slot (duplicate row)',
    332: 'shadow slots assigned in global identity order, counted',
    333: 'unknown write classification not varied by analysis',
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
    350: 'shadowing/redeclaration of outer identifiers banned',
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
    365: 'call nesting depth bound on acyclic integrated call graph',
    366: 'non-recursive call result same in interpreter and rasterizer',
    367: 'call result usable in observable rendering form',
    368: 'unimplemented/mismatch not treated as success in tests',
    370: 'prep-end shadow backup stack-depth accounting',
    372: 'geometric/when/stab banned in prep/fpgm/top-level TH022',
    374: 'geometric selector on composite is TH032',
    376: 'no implicit composite contour access for pure compute',
    382: 'direct geometric access in composite banned',
    383: 'pre-compose geometric use still TH032',
    385: 'no duplicated guard at call sites',
    387: 'guard omission not spread outside unsafe',
    388: 'scalar arithmetic emulation expansion complete',
    389: 'shift amount valid range 0..31',
    390: 'dynamic shift guard synthesized in Safe mode',
    391: 'left shift expansion const inline / dynamic helper',
    392: '32-bit expansion bloat/backjump/sign constraints',
    400: 'stab frame interval division quotient/remainder avoiding overflow',
    401: 'stab discrete step number Schrage model for reproducibility',
    402: 'stab random consumption and select=All 16x unroll norm fixed',
    403: 'stab unroll avoids backjump/TH111 via shared helper form',
    409: 'stab continuous stepping interpolation rule',
    413: 'stab exception arm not silently dropped',
    416: 'stab continuous fields generated by parallel RNG, field not stored',
    418: 'section 5.2 kept as Standalone rules',
    419: 'section 5.2 fixed values not applied to Modify',
    420: 'section 5.2 fixed values not applied (duplicate)',
    421: 'Modify I/O options specified via CLI/config',
    422: 'profile introduction changes no reserved words/EBNF',
    423: 'profile introduction no change (duplicate)',
    425: 'out-of-scope Modify input diagnosed and stopped',
    426: 'out-of-scope Modify diagnosed (duplicate)',
    427: 'no silently broken Modify output',
    428: 'no silently broken Modify output (duplicate)',
    429: 'signed DSIG neither kept nor silently removed, TH070',
    430: 'new diagnostics in unused numbers, registry synced',
    433: 'multiple target specs must name same GID',
    434: 'same GID requirement (duplicate)',
    435: 'gid within numGlyphs range',
    436: 'glyph names resolved also against input font post/cmap glyphs',
    437: 'Modify keeps input unitsPerEm, generalizes by it',
    442: 'rebuilt tables semantically equivalent',
    444: 'metadata/UPEM not overwritten by Standalone fixed values',
    445: 'metadata/UPEM not overwritten (duplicate)',
    446: 'unchanged glyph outline/instructions preserved',
    447: 'phantom points excluded from Modify accounting',
    450: 'no silently breaking old references',
    451: 'no silently breaking old references (duplicate)',
    457: 'execution order fixed',
    458: 'passed functions all output, no dead exclusion',
    459: 'annotations optional, unannotated form accepted',
    460: 'unknown type not assumed int',
    464: 'strict_types opt-in annotation requirement',
    465: 'strict_types annotation requirement (duplicate)',
    466: 'Keep+Append allocation starts at baseline values',
    467: 'existing code reference targets not changed',
    468: 'existing reference targets unchanged (duplicate)',
    475: 'stab with existing maxStorage forbidden by default TH073',
    477: 'host writes time to relocated slot, documented',
    478: 'host time-slot responsibility (duplicate)',
    479: 'relocated slot at allocation head, no overlap',
    482: 'no cut-in avoidance depending on GS SCVTCI value',
    494: 'unavailable verification marked unverified, not pass',
    495: 'unverified not pass (duplicate)',
    496: 'contour item defects stay TH071/TH070/TH072',
    497: 'no silent heuristic choice on ambiguous extraction',
    499: 'context/authority diagnostic priority order',
    500: 'raw_pt argument const int, count/type diagnostics',
    501: 'no output when fatal error exists',
    504: 'diagnostic registry and body codes must agree',
    505: 'no freeze with registry/body mismatch',
    508: 'infinite loop/over-limit not evidence of success',
    509: 'selector extraction deterministic in representative cases (7.2 guarantee scope)',
    515: 'result-affecting ambiguity diagnosed even outside guarantee scope',
    525: 'compiler must eliminate backjump-limit, inline-expansion bloat and 64-bit shift sign mismatch',
}
AMB_DESC = {
    0: 'single leading BOM allowed, not a token',
    1: 'other whitespace/control outside string/comment is TH001',
    2: 'comment interior printable/tab/LF allowed, controls TH001',
    3: 'string interior printable/tab allowed, raw LF/CR TH001',
    4: 'non-ASCII outside string/comment is TH001',
    6: 'unary-minus literal minimum -2147483648 allowed',
    7: 'pixel literal minimum under unary minus allowed',
    8: 'leading zeros allowed, not octal',
    14: 'direction test: vertical edge slope threshold definition',
    15: 'direction test: horizontal edge slope threshold definition',
    16: 'vertical stem pair formation criteria definition',
    17: 'HorizontalBar.Middle candidate definition',
    23: 'sibling tape redeclare allowed, slots unshared',
    25: 'ClearType backward-compatible mode maintainable on FreeType v40',
    26: 'unknown attribute TH001, unsafe modifier may prefix',
    28: 'ComputeMember syntax accepts stab/when/asm so placement violations are diagnosed semantically',
    29: 'UnsafeMember syntactically accepts TapeDecl so TH045 is diagnosed semantically',
    30: 'subtable order change allowed if coverages disjoint',
    31: 'loca short/long selectable if representable',
    32: 'alternative version allowed only under canonical limit',
    34: 'tokens reference only prior declarations',
    37: 'post glyph-name safe charset and length',
    40: 'constraint conflict makes DoF diagnosis unfixed',
    43: 'cycle edge definition',
    44: 'multiple compose in one glyph banned TH050',
    46: 'pure computation allowed inside composite glyph',
    48: 'stab All instruction-cap risk TH238',
    49: 'unconfirmable DSIG structure is TH070',
    50: 'semantic mode conflict allowed, component spec wins',
    51: 'unresolvable conflict is TH073',
    52: 'target glyph specified by gid, name and/or unicode',
    53: 'uninterpretable embedded instructions TH070, not dropped',
    56: 'only pure-computation instructions addable to composite',
    58: 'scalar unit type annotation optional on Program API AST',
    59: 'void only as return_type, elsewhere unknown type',
    65: 'unannotated decl mismatch uncheckable example',
    66: 'residual unchecked type-tracking cases listed',
}
BUCKETS = {
    'input_lexical': [6, 8, 9, 17, 18, 19, 23, 25, 30, 35, 36],
    'tape_type': [39, 41, 42, 43, 45, 47, 48, 49, 51, 52, 54, 56],
    'arith_type': [57, 58, 62, 63, 64, 65, 67, 69, 71, 75],
    'selector': [88, 89, 90, 91, 93, 98, 100, 107, 110, 112, 117, 118, 120, 122, 125, 133, 137],
    'edge_geom': [160, 161, 162, 164, 165],
    'scope_fn': [172, 174, 176, 177, 183],
    'attr_asm': [198, 199, 200, 201, 202, 203, 204, 205, 206, 207],
    'stack_loop': [251, 252, 253, 254, 255, 256, 257],
    'modify_table': [221, 224, 230, 235, 242, 265, 266, 268, 270, 277, 289, 290, 291, 292, 293, 294],
    'phase_when': [301, 302, 305, 307, 321, 322, 323, 324, 328, 329, 331],
    'guard_shadow': [332, 335, 336, 338, 340, 341, 342, 345, 353, 370],
    'fn_call': [354, 355, 356, 359, 360, 361, 362, 363, 364, 365, 366, 367],
    'composite_scalar': [374, 388, 389, 390, 391, 392],
    'stab': [400, 401, 402, 403, 409],
    'modify_api': [418, 421, 425, 426, 430, 433, 434, 435, 436, 437, 442, 446, 457, 459, 464, 465, 466],
    'diag_registry': [499, 500, 504, 509, 515, 525],
}
AMB_BUCKETS = {
    'tape': [40, 44, 46, 50, 51, 52, 54, 55, 56, 57],
    'const_type': [72, 74],
    'geometry': [139, 140, 141, 169, 170],
    'stack': [211, 212],
    'layout_resource': [223, 225, 226, 227, 229, 242, 267, 269],
    'when_shpix': [321, 322, 330],
    'guard_shadow': [337, 339, 343, 370],
    'fn_loop': [354, 355, 356, 358, 364, 365],
    'composite_guard': [383, 385],
    'stab': [401, 416],
    'modify': [419, 420, 422, 423, 425, 426, 466, 475, 477, 478, 479],
    'registry': [505],
}
# Thematic buckets partition the 160 must members and
# the 56 ambiguous-side clause members; each group
# rationale is assembled naming every member with its
# DESC summary, split by bucket subcluster.
# C exceptions: none among main pairs; no main pair
# is two sides of one mechanism (no condition-class
# 2/3 pair occurs in this slice).  See docstring.
MAIN_C = {}
# Ambiguous C: amb51 (unresolvable conflict is TH073)
# against clause 475 (stab with existing maxStorage
# forbidden by default, TH073) is the general rule
# against its specific instance; amb51 against
# 477/478 (host time-slot responsibility) is D.
AMB_C = {51: [475]}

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
check("adjudication coverage: DESC keys = 288 slice "
      "clauses, AMB_DESC keys = 37 segments, buckets "
      "partition 160 must / 56 ambiguous-side clauses, "
      "every rationale names all members (named "
      "417/80, omissions 0), C exceptions in-group; "
      "main C 0 / D 417, ambiguous C 1 / D 79, "
      "confirmed contradictions 0 in this slice",
      set(DESC) == ({x for p in mpairs for x in p}
                    | {b for _a, b in apairs})
      and set(AMB_DESC) == {a for a, _b in apairs}
      and ok_m and (c_m, d_m, named_m) == (0, 417, 417)
      and ok_a and (c_a, d_a, named_a) == (1, 79, 80))

# Negative controls: the checker must reject a dropped
# group (C exception for a non-group), an out-of-group
# C clause, a bucket with a member removed, a dropped
# ambiguous segment and an out-of-group ambiguous C
# clause.
bad1 = dict(MAIN_C)
bad1[9999] = [201]
bad2 = dict(MAIN_C)
bad2[11] = [17]  # 11 group is [35, 36]
bad_buckets = {k: list(v) for k, v in BUCKETS.items()}
bad_buckets['input_lexical'].remove(6)
bad3 = dict(AMB_C)
bad3[9999] = [92]
bad4 = dict(AMB_C)
bad4[51] = [92]  # amb51 group is [475, 477, 478]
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
check("semantic header: round 66 "
      "diff-177183 tier "
      "417/80 enumerated and adjudicated, gated "
      "category fully partitioned, residual "
      "UNADJUDICATED, absence NOT established, no "
      "sorry/axiom/native_decide",
      "round 66" in lean_head
      and "shareNothingDiff177183CandidatePairs"
      in lean_head
      and "ambShareNothingDiff177183CandidatePairs"
      in lean_head
      and "417" in lean_head
      and "ambiguous=" in lean_head
      and "80" in lean_head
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
       synth("mustNot", 136, sec=4),      # 19 diff d126
       synth("mustNot", 145, sec=4),      # 20 diff d135
       synth("mustNot", 155, sec=4),      # 21 diff d145
       synth("mustNot", 166, sec=4),     # 22 diff d156
       synth("mustNot", 175, sec=4),     # 23 diff d165
       synth("mustNot", 183, sec=4),     # 24 diff d173
       synth("mustNot", 190, sec=4)]     # 25 diff d180
g = ex.share_nothing_near_analysis(cls, [])
check("synthetic main: near/same-line/dist720/"
      "diff-2134/diff-3544/diff-4554/diff-5563/"
      "diff-6471/diff-7279/diff-8086/diff-8795/"
      "diff-96104/diff-105112/diff-113121/diff-122130/"
      "diff-131139/diff-140151/diff-152161/"
      "diff-162169/diff-170176/diff-177183 tiers "
      "fire, shared-token/mention/may pairs do not; "
      "diff total = near20 + diff-2134 + diff-3544 + "
      "diff-4554 + diff-5563 + diff-6471 + diff-7279 "
      "+ diff-8086 + diff-8795 + diff-96104 + "
      "diff-105112 + diff-113121 + diff-122130 + "
      "diff-131139 + diff-140151 + diff-152161 + "
      "diff-162169 + diff-170176 + diff-177183 + beyond183",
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
      and g["main_diff_131139"] == [(0, 20), (6, 20)]
      and g["main_diff_140151"] == [(0, 21), (6, 21)]
      and g["main_diff_152161"] == [(0, 22), (6, 22)]
      and g["main_diff_162169"] == [(0, 23), (6, 23)]
      and g["main_diff_170176"] == [(0, 24), (6, 24)]
      and g["main_diff_177183"] == [(0, 25), (6, 25)]
      and g["main_diff_section"] == 36
      and g["main_diff_section_beyond20"] == 36
      and g["main_diff_section_beyond34"] == 34
      and g["main_diff_section_beyond44"] == 32
      and g["main_diff_section_beyond54"] == 30
      and g["main_diff_section_beyond63"] == 28
      and g["main_diff_section_beyond71"] == 26
      and g["main_diff_section_beyond79"] == 24
      and g["main_diff_section_beyond86"] == 22
      and g["main_diff_section_beyond95"] == 20
      and g["main_diff_section_beyond104"] == 18
      and g["main_diff_section_beyond112"] == 16
      and g["main_diff_section_beyond121"] == 14
      and g["main_diff_section_beyond130"] == 12
      and g["main_diff_section_beyond139"] == 10
      and g["main_diff_section_beyond151"] == 8
      and g["main_diff_section_beyond161"] == 6
      and g["main_diff_section_beyond169"] == 4
      and g["main_diff_section_beyond176"] == 2
      and g["main_diff_section_beyond183"] == 0)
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
        synth("mustNot", 141, sec=4),     # 28 diff d131
        synth("mustNot", 149, sec=4),     # 29 diff d139
        synth("mustNot", 150, sec=4),     # 30 diff d140
        synth("mustNot", 161, sec=4),     # 31 diff d151
        synth("mustNot", 162, sec=4),     # 32 diff d152
        synth("mustNot", 171, sec=4),     # 33 diff d161
        synth("mustNot", 172, sec=4),     # 34 diff d162
        synth("mustNot", 179, sec=4),     # 35 diff d169
        synth("mustNot", 180, sec=4),     # 36 diff d170
        synth("mustNot", 186, sec=4),     # 37 diff d176
        synth("mustNot", 187, sec=4),     # 38 diff d177
        synth("mustNot", 193, sec=4),     # 39 diff d183
        synth("mustNot", 194, sec=4)]     # 40 diff d184
g2 = ex.share_nothing_near_analysis(cls2, [])
check("synthetic main boundary: distance 177 and 183 "
      "in slice, distance 176 in diff-170176, "
      "distance 169 in diff-162169, "
      "distance 161 in diff-152161, "
      "distance 151 in diff-140151, "
      "distance 139 in diff-131139, "
      "distance 130 in diff-122130, "
      "distance 121 in diff-113121, "
      "distance 112 in diff-105112, "
      "distance 104 in diff-96104, distance "
      "95 in diff-8795, distance "
      "86 in diff-8086, distance "
      "79 in diff-7279, distance "
      "71 in diff-6471, distance "
      "63 in diff-5563, distance "
      "54 in diff-4554, distance "
      "44 in diff-3544, distance 34 in diff-2134, "
      "distance 20 in diff-near20, distance 184 and "
      "missing-section in beyond183 residual, "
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
      and g2["main_diff_131139"] == [(0, 28), (0, 29)]
      and g2["main_diff_140151"] == [(0, 30), (0, 31)]
      and g2["main_diff_152161"] == [(0, 32), (0, 33)]
      and g2["main_diff_162169"] == [(0, 34), (0, 35)]
      and g2["main_diff_170176"] == [(0, 36), (0, 37)]
      and g2["main_diff_177183"] == [(0, 38), (0, 39)]
      and g2["main_diff_section"] == 39
      and g2["main_diff_section_beyond20"] == 38
      and g2["main_diff_section_beyond34"] == 36
      and g2["main_diff_section_beyond44"] == 34
      and g2["main_diff_section_beyond54"] == 32
      and g2["main_diff_section_beyond63"] == 30
      and g2["main_diff_section_beyond71"] == 28
      and g2["main_diff_section_beyond79"] == 26
      and g2["main_diff_section_beyond86"] == 24
      and g2["main_diff_section_beyond95"] == 22
      and g2["main_diff_section_beyond104"] == 20
      and g2["main_diff_section_beyond112"] == 18
      and g2["main_diff_section_beyond121"] == 16
      and g2["main_diff_section_beyond130"] == 14
      and g2["main_diff_section_beyond139"] == 12
      and g2["main_diff_section_beyond151"] == 10
      and g2["main_diff_section_beyond161"] == 8
      and g2["main_diff_section_beyond169"] == 6
      and g2["main_diff_section_beyond176"] == 4
      and g2["main_diff_section_beyond183"] == 2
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
check("synthetic ambiguous: ambPermit diff-177183 "
      "fires, historical segment does not, ambProhib "
      "pairs with must in near tier",
      ga["amb_diff_177183"] == [(0, 25)]
      and ga["amb_diff_170176"] == [(0, 24)]
      and ga["amb_diff_162169"] == [(0, 23)]
      and ga["amb_diff_152161"] == [(0, 22)]
      and ga["amb_diff_140151"] == [(0, 21)]
      and ga["amb_diff_131139"] == [(0, 20)]
      and ga["amb_diff_122130"] == [(0, 19)]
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
      and ga["amb_diff_section"] == 18
      and ga["amb_diff_section_beyond20"] == 18
      and ga["amb_diff_section_beyond34"] == 17
      and ga["amb_diff_section_beyond44"] == 16
      and ga["amb_diff_section_beyond54"] == 15
      and ga["amb_diff_section_beyond63"] == 14
      and ga["amb_diff_section_beyond71"] == 13
      and ga["amb_diff_section_beyond79"] == 12
      and ga["amb_diff_section_beyond86"] == 11
      and ga["amb_diff_section_beyond95"] == 10
      and ga["amb_diff_section_beyond104"] == 9
      and ga["amb_diff_section_beyond112"] == 8
      and ga["amb_diff_section_beyond121"] == 7
      and ga["amb_diff_section_beyond130"] == 6
      and ga["amb_diff_section_beyond139"] == 5
      and ga["amb_diff_section_beyond151"] == 4
      and ga["amb_diff_section_beyond161"] == 3
      and ga["amb_diff_section_beyond169"] == 2
      and ga["amb_diff_section_beyond176"] == 1
      and ga["amb_diff_section_beyond183"] == 0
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

print(f"RESULT compiler66 K08: share-nothing "
      f"different-section distance-177..183 tier main "
      f"417 (C {c_m} / D {d_m}) / ambiguous 80 "
      f"(C {c_a} / D {d_a}) adjudicated, confirmed "
      f"contradictions 0 in this slice; residual "
      f"different-section beyond183 main 39214 / "
      f"ambiguous 10757 and other layers "
      f"UNADJUDICATED; absence of obligation "
      f"contradiction NOT proven; no GA/freeze/"
      f"completion; {count} checks, "
      f"{len(fails)} failures")
sys.exit(1 if fails else 0)
