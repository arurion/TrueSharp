"""K08 compiler70: share-nothing different-section pairs
at line distance 211..219 (main 369 / ambiguous 99), the
next different-section proximity tier after the
compiler69 distance 202..210 tier.

Slice selection (measured): the remaining share-nothing
different-section layer after compiler69 is main 38043
/ ambiguous 10467 at line distance >= 211.  Distance
211..218 is main 340 / ambiguous 92 (432 pairs),
distance 211..219 is main 369 / ambiguous 99 (468
pairs, taken here), distance 211..220 is main 407 /
ambiguous 105 (512 pairs, over the roughly 400..500
scale); the upper end was adjusted to 219 on this
measurement.  Membership (share no surface token,
backtick token or thEmit code; different sections,
both section indices present; line distance 211..219)
uses no df threshold, so the slice is df-independent
given clause extraction.  The Lean share-nothing
predicate expressibility established at compiler40 is
re-verified here over both whole pair universes (0
mismatches).  Enumerated as
shareNothingDiff211219CandidatePairs /
ambShareNothingDiff211219CandidatePairs (chunk target
25, as in compiler40..69).

Baseline: spec SHA-256
1a1ebf053f8ee55714f213afa19010996620eb7564ade4176407ccfb056add14
at track start (the compiler69 integration end state),
clauses 527, ambiguous segments 70.  The spec text was
not edited in this track.  During the track the
parallel system A spec edit (changelog 70) landed and
the spec hash moved to
6e5db26d051402ccd503151128f826e9b1256acb8e65e113f06403b741725349;
clause/segment counts, modality counts and this
slice's pair sets were re-verified identical after the
move, and the generated tables were regenerated and
re-synced in-track (the generated diff is the
spec-hash lines only).  If a further parallel system A
spec edit lands, the integrator must re-check pair-set
movement mechanically before merging (this test pins
the pair sets; generated tables and sync must be
re-confirmed at integration; a spec-hash-line-only
generated diff is acceptable).

Adjudication (every different-section distance-211..219
pair read; main pairs grouped by mustNot clause,
ambiguous pairs by segment, members split into
thematic-bucket subclusters, every rationale naming
all its members, mechanically checked with zero
omissions; C = complementary/coordinated sides of one
mechanism, D = different action/object, following the
compiler22/40..69 calibration -- pair formation
against its exclusion criteria and diagnostic-boundary
pairs are C, threshold-freeze bans against pair
formation, candidate-edge definitions against
exactness/material bans, the general invariance
duties against specific pair exclusions, and the
deterministic stack-depth analysis duties against the
unknown-stack-effect TH115 ban are D; confirmed
contradictions 0 in this slice): main C 0 / D 369,
ambiguous C 0 / D 99.  No pair in this slice is two
sides of one mechanism.  Main: the recursion and
silent-truncation bans meet Contour/raw_pt const-index
duties, the ambiguous-input and contour-input bans
meet tape and dimension duties, the block-comment and
reserved-identifier bans meet remainder/division/shift,
zero-polymorphism and ConstExpr duties, the
meta-object and tape-annotation bans meet pair-
formation, candidate-merge, extraction and float-
refinement duties, the intermediate-structure ban
meets the recursion duty, the dynamic-OOB and
Safe-diagnosis-switch bans meet edge-constituent,
Outer/Inner, SHP-split and Shift duties (the
condition-class-2 pair 165x50 is D), the comparison
and bool-arithmetic bans meet UTF-8/BOM and return
duties, the zero-assignment, constness-extension,
dynamic-tape-index and implicit-coercion bans meet
return, compound-assignment and literal-lexing
duties, the static-analysis-scope and non-0/1 bool
bans meet attribute/gasp, unsafe-inheritance and
string-escape duties, the geometry material,
threshold, exactness, certified-interval, band,
representation, selector-metadata, alias-invariance,
TH203, Outer-integration, SLOOP/SHP, cross-axis and
degenerate-constraint bans meet virtual-anchor, tape,
asm/WhenArm and expression-precedence duties, the
val, shadowing, truthiness, return, scope,
inheritance, name-resolution and zero-contour bans
meet zero-polymorphism, remainder/division/shift,
ConstExpr/diagnostic-priority, built-in-identifier
and expression-precedence duties, the assignment
side-effect bans meet ConstExpr and diagnostic-
priority duties, the stack-depth and TH115 bans meet
metrics duties, the Standalone-fixed-value, layout,
GPOS/GSUB, tape-overlap, optimization, over-limit,
dead-function, reference-cancellation, must_clear_out,
top-level-selector, ConstrainTo-CVT, TH201-warning,
.notdef-cmap and U+FFFF bans meet kerning/GPOS,
glyph-placement/cmap, attribute, scratch-accounting,
guard/shadow and assignment duties, the SLOOP/SHP,
whole-operation-promotion and SHPIX bans meet
compose, body-scan/call-peak and unsafe-inheritance
duties, the unknown-write, known-WS/RS,
partial-restore, shadow-restore and shadowing bans
meet loop-worklist, asm-accounting, stab, call-depth,
maxZones and metrics duties (the condition-class-2
pair 256x337 is D), the cycle-position, recursion,
composite-access and guard-duplication/omission bans
meet GlyphID/cmap, diagnostic-registry, Phase-2/SHP,
when/preserve and Modify-table duties, the
stab-exception, stab-field and stab-allocation bans
meet write-analysis, assignment and AST-annotation
duties, the Modify fixed-value/profile/tape,
metadata-overwrite, phantom-point, old-reference,
passed-function, unknown-type, annotation,
reference-target, GS-init, input-read-only and
unverified bans meet for/continue, branch-offset,
shift/expansion/modulo, stab, diagnostic-registry,
Modify option-priority, target-GID/UPEM, resource
and selector-determinism guarantee-scope duties (the
general unverified-marking ban against the specific
selector duties is D, as before), and the TH114,
registry-freeze and runtime-limit bans meet TH073,
tdiv_pos and output-verification duties.  Ambiguous:
the BOM, whitespace/control, comment/string-interior
and hex-fraction segments meet comparison,
bool-arithmetic, zero-polymorphism, remainder and
explicit-cast clauses, the zero-polymorphism segment
meets the banned-identifier clause, the pair-formation
and coverage segments meet meta-object, Contour/
raw_pt, virtual-anchor, tape, asm/WhenArm and
tape-annotation clauses (the condition-class-3 pair
amb18x204 is D), the same-name and sibling-tape
segments meet division/remainder/shift and
zero-assignment clauses, the unknown-attribute/unsafe
segment meets static-analysis-scope bans, the
UnsafeMember segment meets geometry material/
threshold/exactness/certified-interval/band bans,
the alternative-version, metrics-default,
declaration-order, glyph-name, composite-Payload,
prep-tape and cycle-edge segments meet .notdef-cmap,
stack-depth/TH115, optimization/over-limit/dead-
function/cycle-position, reference-cancellation,
stab-exception and U+FFFF clauses, the multiple-
compose segment meets Phase-2/SHP, Shift and Modify
cast duties, the stab-cap segments meet passed-
function and annotation clauses, the semantic-
conflict, target-specification, embedded-instruction,
keep-append TH073, raw-asm tracking and type-
annotation segments meet input-read-only/failure-
output, unverified-marking, shift/expansion,
stab glitch/random/stepping/lerp/displacement/
exception/glitch-injection clauses, and the BMP
declaration-order segment meets contour-defect and
heuristic-choice bans.  Condition classes are main
[225, 142, 2, 0] / ambiguous [55, 43, 0, 1]; the two
condition-class-2 main pairs (165x50 axis-omitted
Shift against dynamic-OOB adjacent-slot ban, 256x337
loop destinations against unknown-classification ban)
and the condition-class-3 ambiguous pair (amb18x204
single-section pair-formation ban against asm lexical
relaxation) are D as above.  No distance-211..219
duty requires the action its mustNot partner forbids,
and no ambiguous reading waives its partner clause.

Scope limits, stated plainly: this does NOT prove
absence of obligation contradiction.  Share-nothing
different-section pairs at line distance >= 220 (main
37674 / ambiguous 10368), bare marker-less duties,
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
lean_head = lean[:60000]
mpairs = near["main_diff_211219"]
apairs = near["amb_diff_211219"]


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
check("diff-211219 slice main 369 / ambiguous 99: live "
      "opposite-modality pairs sharing no surface/"
      "backtick token or thEmit code, different "
      "sections (both present), line distance 211..219, "
      "disjoint from every channel and from the "
      "same-line, all same-section, diff-near20, "
      "diff-2134, diff-3544, diff-4554, diff-5563, "
      "diff-6471, diff-7279, diff-8086, diff-8795, "
      "diff-96104, diff-105112, diff-113121, "
      "diff-122130, diff-131139, diff-140151, "
      "diff-152161, diff-162169, diff-170176, "
      "diff-177183, diff-184191, diff-192201 and "
      "diff-202210 tiers, "
      "clauses 527 / amb 70 unchanged",
      len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and len(mpairs) == 369 and len(apairs) == 99
      and len(near["main_diff_202210"]) == 415
      and len(near["amb_diff_202210"]) == 73
      and len(near["main_diff_192201"]) == 370
      and len(near["amb_diff_192201"]) == 113
      and len(near["main_diff_184191"]) == 386
      and len(near["amb_diff_184191"]) == 104
      and len(near["main_diff_177183"]) == 417
      and len(near["amb_diff_177183"]) == 80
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
              and 211 <= abs(clauses[a]["line"]
                            - clauses[b]["line"]) <= 219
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
              and 211 <= abs(amb[a]["line"]
                            - clauses[b]["line"]) <= 219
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
      and not (set(apairs) & set(near["amb_diff_170176"]))
      and not (set(mpairs) & set(near["main_diff_177183"]))
      and not (set(apairs) & set(near["amb_diff_177183"]))
      and not (set(mpairs) & set(near["main_diff_184191"]))
      and not (set(apairs) & set(near["amb_diff_184191"]))
      and not (set(mpairs) & set(near["main_diff_192201"]))
      and not (set(apairs) & set(near["amb_diff_192201"]))
      and not (set(mpairs) & set(near["main_diff_202210"]))
      and not (set(apairs) & set(near["amb_diff_202210"])))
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
      "+ diff-177183 417 + diff-184191 386 "
      "+ diff-192201 370 + diff-202210 415 "
      "+ diff-211219 369 + different-section "
      "beyond219 37674; ambiguous "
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
      "+ diff-177183 80 + diff-184191 104 "
      "+ diff-192201 113 + diff-202210 73 "
      "+ diff-211219 99 + different-section "
      "beyond219 10368; diff-near20 + "
      "diff-2134 + diff-3544 + diff-4554 + diff-5563 + "
      "diff-6471 + diff-7279 + diff-8086 + diff-8795 + "
      "diff-96104 + diff-105112 + diff-113121 + "
      "diff-122130 + diff-131139 + diff-140151 + "
      "diff-152161 + diff-162169 + diff-170176 + "
      "diff-177183 + diff-184191 + diff-192201 + "
      "diff-202210 + diff-211219 + beyond219 = "
      "compiler22 nothing_diff_section 46086/12741; "
      "diff-211219 + beyond219 = compiler69 beyond210 "
      "38043/10467",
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
      and near["main_diff_section_beyond191"] == 38828
      and near["amb_diff_section_beyond191"] == 10653
      and near["main_diff_section_beyond201"] == 38458
      and near["amb_diff_section_beyond201"] == 10540
      and near["main_diff_section_beyond210"] == 38043
      and near["amb_diff_section_beyond210"] == 10467
      and near["main_diff_section_beyond219"] == 37674
      and near["amb_diff_section_beyond219"] == 10368
      and 386 + 363 + 350 + 377 + 356 + 378 + 349 + 336
      + 317 + 362 + 364 + 373 + 357 + 369 + 376 + 346
      + 326 + 370 + 417 + 386 + 370 + 415 + 369 + 37674 == 46086
      and 74 + 86 + 114 + 108 + 114 + 98 + 90 + 113
      + 139 + 115 + 116 + 94 + 103 + 113 + 83 + 118
      + 124 + 102 + 80 + 104 + 113 + 73 + 99 + 10368 == 12741
      and 370 + 39631 == 40001
      and 102 + 10837 == 10939
      and 417 + 39214 == 39631
      and 80 + 10757 == 10837
      and 386 + 38828 == 39214
      and 104 + 10653 == 10757
      and 370 + 38458 == 38828
      and 113 + 10540 == 10653
      and 415 + 38043 == 38458
      and 73 + 10467 == 10540
      and 369 + 37674 == 38043
      and 99 + 10368 == 10467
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
part_202210, part_amb_202210 = [], []
part_192201, part_amb_192201 = [], []
part_184191, part_amb_184191 = [], []
part_177183, part_amb_177183 = [], []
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
                and 211 <= d <= 219:
            part_diff.append((a, b))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 202 <= d <= 210:
            part_202210.append((a, b))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 192 <= d <= 201:
            part_192201.append((a, b))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 184 <= d <= 191:
            part_184191.append((a, b))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 177 <= d <= 183:
            part_177183.append((a, b))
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
                and 211 <= d <= 219:
            part_amb_diff.append((ai, ci))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 202 <= d <= 210:
            part_amb_202210.append((ai, ci))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 192 <= d <= 201:
            part_amb_192201.append((ai, ci))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 184 <= d <= 191:
            part_amb_184191.append((ai, ci))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 177 <= d <= 183:
            part_amb_177183.append((ai, ci))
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
check("slice = distance-211..219 part of the compiler22 "
      "nothing_diff_section category (369/99) "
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
      "distance-162..169 part still 326/124, "
      "distance-170..176 part still 370/102, "
      "distance-177..183 part still 417/80, "
      "distance-184..191 part still 386/104 and "
      "distance-192..201 part still 370/113 and "
      "distance-202..210 part still 415/73",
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
      and part_amb_170176 == near["amb_diff_170176"]
      and part_177183 == near["main_diff_177183"]
      and part_amb_177183 == near["amb_diff_177183"]
      and part_184191 == near["main_diff_184191"]
      and part_amb_184191 == near["amb_diff_184191"]
      and part_192201 == near["main_diff_192201"]
      and part_amb_192201 == near["amb_diff_192201"]
      and part_202210 == near["main_diff_202210"]
      and part_amb_202210 == near["amb_diff_202210"])

check("diff-211219 slice shape: main 167 must / 112 "
      "mustNot, cond classes [225, 142, 2, 0], distance "
      "counter pinned, top section pair "
      "3.3/3.6.1:61 over 61 section "
      "pairs; ambiguous 41 segments / 72 clauses, "
      "distance counter pinned, cond classes "
      "[55, 43, 0, 1], kinds ambPermit 31 / "
      "ambProhib 55 / ambShould 11 / ambDuty 2, clause "
      "modalities mustNot 44 / must 55",
      len({a for a, _b in mpairs}) == 167
      and len({b for _a, b in mpairs}) == 112
      and collections.Counter(
          abs(clauses[a]["line"] - clauses[b]["line"])
          for a, b in mpairs)
      == {211: 43, 212: 51, 213: 44, 214: 39, 215: 40, 216: 36, 217: 47, 218: 40, 219: 29}
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [225, 142, 2, 0]
      and collections.Counter(
          tuple(sorted((secs[clauses[a]["sec_idx"]],
                        secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs).most_common(1)
      == [(("3.3", "3.6.1"), 61)]
      and len({tuple(sorted(
          (secs[clauses[a]["sec_idx"]],
           secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs}) == 61
      and len({a for a, _b in apairs}) == 41
      and len({b for _a, b in apairs}) == 72
      and collections.Counter(
          abs(amb[a]["line"] - clauses[b]["line"])
          for a, b in apairs)
      == {211: 20, 212: 9, 213: 18, 214: 13, 215: 9, 216: 6, 217: 11, 218: 6, 219: 7}
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [55, 43, 0, 1]
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {'ambPermit': 31, 'ambProhib': 55,
          'ambShould': 11, 'ambDuty': 2}
      and collections.Counter(clauses[b]["modality"]
                              for _a, b in apairs)
      == {'mustNot': 44, 'must': 55})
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
      "shareNothingDiff211219 369, "
      "ambShareNothingDiff211219 99; predicates and "
      "non-vacuity theorems present",
      lean_pairs("shareNothingDiff211219CandidatePairs")
      == mpairs
      and lean_pairs(
          "ambShareNothingDiff211219CandidatePairs")
      == apairs
      and "def shareNothingDiff211219ConflictPair" in lean
      and "def ambShareNothingDiff211219ConflictPair"
      in lean
      and "theorem share_nothing_diff_211219_nonvacuous"
      in lean
      and "theorem amb_share_nothing_diff_211219_nonvacuous"
      in lean)

# --- adjudication ----------------------------------------------
# DESC names every clause occurring in the slice (main
# must/mustNot and ambiguous-side clauses, 291 clauses);
# AMB_DESC names every ambiguous segment (41).  The
# coverage check below pins both key sets exactly, so
# a clause or segment without a written summary fails.
DESC = {
    0: 'recursion banned, TH019 on violation',
    1: 'recursion banned, TH019 (must row)',
    2: 'no silent truncation past physical limits',
    4: 'no silent implementation-defined conversion of ambiguous input',
    5: 'contour input not inferred from source declarations',
    17: 'source must be UTF-8',
    18: 'BOM tolerated and must be ignored',
    20: 'block-comment nesting banned',
    22: 'reserved keyword not a user identifier',
    24: 'listed identifiers banned as user declarations',
    25: 'unit literals are single lexical tokens',
    26: 'unit suffix identifier-boundary constraint',
    27: 'number before .. lexed as IntLiteral plus .. token',
    28: 'float prefix with non-px unit or bare float is TH029',
    31: 'string escapes incl. unicode hex supported',
    32: 'invalid unicode hex escape is fatal TH001',
    33: 'meta objects not stored/passed in runtime memory',
    34: 'intermediate structures not standalone values',
    35: 'Contour index is const int in range',
    36: 'raw_pt index is const int expression',
    37: 'virtual anchors placed non-overlapping after raw Zone0 region',
    38: 'virtual anchor use requires explicit Zone0.org init',
    39: 'tape declaration diagnostic priority order',
    40: 'tape type annotation / bare tape value banned',
    41: 'tape element type restricted to scalar types',
    42: 'tape length positive const int up to 65534',
    43: 'tape declared only global/glyph/compute-direct',
    45: 'tape index expression must be scalar int',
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
    66: 'arithmetic right shift floors',
    67: 'zero polymorphism only in comparisons',
    68: 'scalar 0 assignment to unit variable banned',
    69: 'ConstExpr set strictly limited to inductive definition',
    70: 'dynamic expressions are not ConstExpr',
    71: 'diagnostic priority: context, inner error, constness, type, range',
    72: 'no extending constness requirement beyond table',
    73: 'dynamic tape index allowed, no TH044 for it',
    74: 'implicit coercion banned',
    75: 'conversion only via explicit cast',
    80: 'required static analysis range, no missing it',
    81: 'no TH074/TH049 from analysis outside required range',
    84: 'non-0/1 bool must not be produced in normal code',
    98: 'collinear-split straight edge keeps whole vertex run',
    100: 'representative point is minimum glyph-wide vertex number',
    107: 'pair formed with all minimum-mean high edges meeting criteria',
    110: 'scanline material identity with coverage >= 1/2-1e-9',
    112: 'all scanline-classification change points considered, no numeric flip',
    117: 'same-mean same-contour-pair candidates merged as one stem/bar',
    118: 'candidate merge (duplicate row)',
    120: 'different-contour same-coordinate pairs not merged, tie is TH067',
    122: 'tie judgment per used part (pair or single member)',
    125: 'extraction API takes used member, no-member means whole pair',
    132: 'extraction speedup allowed only if result matches mathematical definition',
    133: 'float pre-judgment near boundary must fall back to exact judgment (must row)',
    137: 'verification and generation use same extraction rule, no re-extraction change',
    142: 'curve material coverage by finite exact procedure, no float flip',
    143: '1e-9 is part of threshold definition, no extra tolerance',
    144: 'refine float/interval until error below threshold distance, else exact arithmetic',
    145: 'direction/overlap/tie comparisons exact rational, no tolerance change',
    146: 'refinable certified interval decided, not undetermined by estimate (must row)',
    147: 'refinable certified interval decided (mustNot row)',
    148: 'undetermined pair affecting selection is TH067',
    149: 'undetermined pair not affecting result must not be diagnostic reason',
    150: 'band width 1e-10 is normative, must not be changed',
    151: 'unrefinable near band edge treated undetermined, no guessing',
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
    168: 'other-axis target is not a constraint, no cross-axis TH064',
    169: 'degenerate/self constraint stays TH068/TH064, not TH055',
    170: 'out-of-range raw_pt not rescued by constraint predicate',
    171: 'val reassignment banned TH009',
    173: 'shadowing outer identifier banned TH011, sibling redeclare allowed',
    175: 'implicit truthiness banned, TH107',
    177: 'definite-return analysis is syntactic',
    178: 'invalid return value banned TH021',
    179: 'void fn fallthrough is implicit return with ENDF',
    180: 'block scope/shadowing rule fixed across implementations',
    181: 'not to confuse with resource-diagnostic exemption',
    182: 'shadowing follows TH011 regardless of context',
    183: 'typed fn returns on all executable paths',
    184: 'no automatic inheritance across call/glyph boundary',
    185: 'identifier case is not a name-resolution basis',
    186: 'zero-contour glyph not passed by extraction omission',
    187: 'name resolution not omitted outside body scan',
    189: 'compound assignment RHS type matches LHS type',
    190: 'RHS side effect must not change LHS address',
    191: 'old-value read not delayed past RHS evaluation',
    198: 'top-level attribute arguments via existing AttributeArg syntax, 45 reserved words kept',
    199: 'Render attribute omitted: gasp all true, PreserveClearTypeV40 false',
    200: 'unsafe flags lexically inherited by all inner blocks (4.2 row)',
    204: 'asm block reserved words lexed as identifiers (lexical relaxation)',
    205: 'WhenArm displacement argument is const px',
    206: 'AsmBlock structured grammar for deterministic parse/encoding/stack analysis',
    207: 'PUSHB/PUSHW/NPUSH encoding constraints',
    208: 'expression parse/eval follows precedence levels 1..12 and associativity',
    209: 'built-in identifiers are single Ident PrimaryExpr rule, no double derivation',
    211: 'no path-dependent stack depth left in code',
    212: 'unknown stack effect is TH115, no continuing',
    220: 'Standalone fixed values not auto-applied to Modify',
    222: 'layout choice must not change acceptance/semantics',
    223: 'only listed layout choices allowed',
    225: 'GPOS/GSUB LookupList order not changed in principle',
    226: 'kept GPOS/GSUB unchanged incl. lookup order',
    227: 'global and glyph tape slots not overlapped',
    228: 'storage overflow TH101 vs TH113 judgment rule',
    229: 'optimization choice must not change judgments',
    230: 'actual generated quantities must not exceed canonical accounting',
    231: 'no accepting over-limit program via smaller actual code',
    232: 'no program diagnostic from actual code over canonical',
    233: 'no silently outputting over-limit font',
    234: 'dead functions not included in output',
    235: 'compiler generates the section 5.2 binary tables from static resource and call-graph analysis',
    236: 'compiler scratch slots counted in locals accounting',
    237: 'reserved scratch amount counted into locals_g for TH101/TH113, live-overlapping scratch slots disjoint',
    238: 'reserved scratch amount counted into locals_g for TH101/TH113, live-overlapping scratch slots disjoint (duplicate row)',
    240: 'reference not cancelled for constant operand or algebraic identity',
    245: 'deterministic scan so maxTwilight/maxStack/TH102/TH109 agree across compilers',
    246: 'fpgm functions pre-analyzed bottom-up on the acyclic call graph',
    247: 'MayLeakAsm operand protection: no pre-placing operands before leaky expression',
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
    262: 'call nesting over 32 is TH112',
    265: 'maxZones always 1 or 2',
    266: 'metrics RHS const funits in int16 range',
    267: 'geometric selectors in top-level decls banned',
    269: 'ConstrainTo token in CVT context banned TH036',
    272: 'no TH201 warning for declared zero-width glyph with omitted/consistent rsb',
    273: 'partial metrics omission completion order',
    274: 'kerning pairs emitted as GPOS PairPos table',
    275: 'kerning RHS const funits int16, TH044 priority',
    277: 'GPOS offsets within uint16 after splitting',
    278: 'glyph placement and cmap synthesis rules followed',
    279: 'first glyph must be .notdef',
    280: 'standard .notdef auto-synthesized when undeclared',
    281: '.notdef not mapped in cmap',
    282: 'GlyphID >= 1 assigned consecutively in declaration order',
    283: 'duplicate Unicode mapping is fatal TH040',
    284: 'U+FFFF glyph restriction via cmap reservation',
    285: 'Format 4 and Format 12 cmap subtables both emitted',
    286: 'Format 12 contains union of BMP and SMP mappings, U+FFFF excluded',
    287: 'cmap segments assigned deterministically with 0xFFFF sentinel',
    297: 'zero-contour direct Payload positive length is TH069',
    305: 'Phase 2 MDAP/MDRP/MIRP flags and SHP follow per edge',
    306: 'no SLOOP/SHP at b=0, batch split at 254 (mustNot row)',
    307: 'SHP batch split (must row)',
    308: 'single-point ShiftX/ShiftY canonical sequence by MayLeakAsm',
    309: 'edge Shift displacement single-evaluated into temp slot',
    310: 'edge Shift displacement temp slot (duplicate row)',
    314: 'when delta on interpolated point runs after its IP',
    315: 'prep head emits INSTCTRL native mode',
    317: 'no grid rounding/min-distance snap under preserve',
    320: 'no whole-operation promotion alternative',
    330: 'no inline push of 32-bit displacement in SHPIX batch',
    333: 'unknown write classification not varied by analysis',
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
    350: 'shadowing/redeclaration of outer identifiers banned',
    351: 'live-overlapping compiler scratch slots get disjoint slot numbers',
    352: 'MayLeakAsm operand protection sequence generated',
    353: 'assignment RHS evaluation and RS/WS sequence for simple/compound assignment',
    354: 'for variable lifetime/scope limited to the loop',
    355: 'continue label placement runs update expression',
    356: 'branch offset pushed via PushConst32 auto-promotion',
    357: 'multiple cycle position not changed by scan/declaration order',
    358: 'direct/indirect recursion fully banned (5.5.3 row)',
    376: 'no implicit composite contour access for pure compute',
    377: 'compose compiles to composite glyph record',
    385: 'no duplicated guard at call sites',
    387: 'guard omission not spread outside unsafe',
    388: 'scalar arithmetic emulation expansion complete',
    389: 'shift amount valid range 0..31',
    390: 'dynamic shift guard synthesized in Safe mode',
    391: 'left shift expansion const inline / dynamic helper',
    392: '32-bit expansion bloat/backjump/sign constraints',
    393: 'sign-bit separation and PushConst32 normalization',
    394: 'modulo by +-1 early-returns zero',
    395: 'unsafe flags lexically inherited incl. stab/asm',
    396: 'stab block placement only under simple glyph via non-control unsafe chain',
    397: 'stab placement diagnostic priority deterministic',
    398: 'stab interval positive const frames, TH044/TH104/TH052 priority',
    399: 'stab glitch flag const bool',
    400: 'stab frame interval division quotient/remainder avoiding overflow',
    401: 'stab discrete step number Schrage model for reproducibility',
    402: 'stab random consumption and select=All 16x unroll norm fixed',
    403: 'stab unroll avoids backjump/TH111 via shared helper form',
    404: 'stab estimated instruction count over 1,000,000 warns TH238 per glyph',
    408: 'stab target displacement vector derived deterministically',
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
    422: 'profile introduction changes no reserved words/EBNF',
    423: 'profile introduction no change (duplicate)',
    424: 'tape rules apply unchanged in Modify',
    430: 'new diagnostics in unused numbers, registry synced',
    432: 'Modify option priority order fixed',
    433: 'multiple target specs must name same GID',
    434: 'same GID requirement (duplicate)',
    435: 'gid within numGlyphs range',
    436: 'glyph names resolved also against input font post/cmap glyphs',
    438: 'modify cast no intermediate overflow, equivalent code',
    439: 'modify cast overflow prevention (duplicate row)',
    442: 'rebuilt tables semantically equivalent',
    444: 'metadata/UPEM not overwritten by Standalone fixed values',
    445: 'metadata/UPEM not overwritten (duplicate)',
    447: 'phantom points excluded from Modify accounting',
    448: 'unprovable non-reference is TH073 stop',
    449: 'unprovable non-reference TH073 (duplicate)',
    450: 'no silently breaking old references',
    451: 'no silently breaking old references (duplicate)',
    458: 'passed functions all output, no dead exclusion',
    459: 'annotations optional, unannotated form accepted',
    460: 'unknown type not assumed int',
    462: 'source path emits type-annotated AST',
    463: 'annotations do not change generated bytes',
    467: 'existing code reference targets not changed',
    468: 'existing reference targets unchanged (duplicate)',
    469: 'program vs offset totals distinguished in judgment',
    472: 'GS init byte sequence fixed canonical form',
    473: 'GS init bytes fixed (duplicate)',
    488: 'input file opened read-only, not rewritten',
    489: 'input read-only (duplicate)',
    490: 'output written to temp file, atomically renamed after verification',
    491: 'on failure delete temp, no partial output',
    492: 'delete temp on failure (duplicate)',
    493: 'verify output font before finalizing',
    494: 'unavailable verification marked unverified, not pass',
    495: 'unverified not pass (duplicate)',
    496: 'contour item defects stay TH071/TH070/TH072',
    497: 'no silent heuristic choice on ambiguous extraction',
    503: 'reserved TH114 not emitted',
    504: 'diagnostic registry and body codes must agree',
    505: 'no freeze with registry/body mismatch',
    506: 'statically determined resource excess diagnosed and rejected at compile time',
    507: 'runtime limit stop not treated as normal completion',
    508: 'infinite loop/over-limit not evidence of success',
    509: 'selector extraction deterministic in representative cases (7.2 guarantee scope)',
    510: 'ambiguous selector choice is TH067, never silent',
    519: 'tdiv_pos deterministic fast path in shared fpgm helper',
}
AMB_DESC = {
    0: 'single leading BOM allowed, not a token',
    1: 'other whitespace/control outside string/comment is TH001',
    2: 'comment interior printable/tab/LF allowed, controls TH001',
    3: 'string interior printable/tab allowed, raw LF/CR TH001',
    4: 'non-ASCII outside string/comment is TH001',
    5: 'hex literal fraction not allowed',
    12: 'zero-polymorphic form satisfies unit expected type',
    16: 'vertical stem pair formation criteria definition',
    17: 'HorizontalBar.Middle candidate definition',
    18: 'single-section contour cannot pair-form (same-section ban)',
    19: 'coverage P(u) constant between critical positions, exact midpoint represents interval',
    20: 'all off-curve contour may be one section and cannot pair-form',
    22: 'no declaration same name as function, TH011',
    23: 'sibling tape redeclare allowed, slots unshared',
    26: 'unknown attribute TH001, unsafe modifier may prefix',
    29: 'UnsafeMember syntactically accepts TapeDecl so TH045 is diagnosed semantically',
    32: 'alternative version allowed only under canonical limit',
    35: 'blank glyph lsb/advance defaults by scalar',
    36: 'BMP declaration order recommended for large fonts',
    38: 'glyph name empty/over-63-bytes is TH043',
    39: 'composite glyph excluded from direct Payload, instructions preserved via WE_HAVE_INSTRUCTIONS',
    42: 'large prep tape read-only / separation recommended',
    43: 'cycle edge definition',
    44: 'multiple compose in one glyph banned TH050',
    47: 'stab instruction cap overflow truncates/errors by FreeType load mode',
    48: 'stab All instruction-cap risk TH238',
    50: 'semantic mode conflict allowed, component spec wins',
    51: 'unresolvable conflict is TH073',
    52: 'target glyph specified by gid, name and/or unicode',
    53: 'uninterpretable embedded instructions TH070, not dropped',
    54: 'keep-append FDEF ID overlap/unprovable is TH073',
    55: 'mixed unresolvable removal causes: no partial, TH073',
    57: 'keep-append reference unprovable is TH073',
    60: 'provably non-writing raw asm not unknown write',
    61: 'raw asm with provable WS types trackable',
    62: 'WS with unprovable written type excluded',
    63: 'untrackable final-value writes accepted as before',
    64: 'decl annotation is explicit or inferred type',
    65: 'unannotated decl mismatch uncheckable example',
    66: 'residual unchecked type-tracking cases listed',
    69: 'BMP declaration order recommended for large fonts to avoid Format 4 glyphIdArray overflow TH063',
}
BUCKETS = {
    'input_lex': [1, 17, 18, 25, 26, 27, 28, 31, 32],
    'contour_tape': [35, 36, 37, 38, 39, 41, 42, 43, 45, 47, 48, 49, 51, 52, 54, 56],
    'arith_type': [57, 58, 62, 63, 64, 65, 66, 67, 69, 70, 71],
    'selector_geom': [98, 100, 107, 110, 112, 117, 118, 120, 122, 125, 132, 133, 137, 144, 146, 148, 151, 160, 161, 162, 164, 165],
    'fn_static_asm': [177, 179, 183, 189, 198, 199, 200, 204, 205, 206, 207, 208, 209],
    'standalone_table': [228, 230, 235, 236, 237, 238, 245, 246, 247, 248, 251, 252, 253, 254, 255, 256, 257, 259, 262, 265, 266, 273, 274, 275, 277, 278, 279, 280, 282, 283, 285, 286, 287, 297],
    'when_guard': [305, 307, 308, 314, 315, 317, 336, 338, 340, 341, 342, 345, 348, 351, 352, 353, 354, 355, 356, 377],
    'arith_expansion': [388, 389, 390, 391, 392, 393, 394],
    'stab': [395, 396, 397, 398, 399, 400, 401, 402, 403, 404, 408, 409, 410, 411, 412, 414, 415],
    'modify_diag': [418, 430, 432, 433, 434, 435, 436, 442, 448, 449, 462, 469, 493, 504, 506, 509, 510, 519],
}
AMB_BUCKETS = {
    'meta_tape_geom': [33, 35, 36, 38, 40, 41, 42, 43, 45, 142, 143, 145, 147, 149, 150],
    'type_static': [24, 58, 59, 60, 61, 62, 63, 64, 65, 66, 68, 75, 80, 81],
    'asm_layout': [204, 205, 206, 207, 211, 212, 229, 232, 234, 240, 281, 284, 305, 308, 309, 310, 357],
    'stab_modify': [389, 390, 392, 393, 399, 402, 409, 410, 411, 412, 413, 414, 438, 439, 458, 459, 488, 489, 490, 491, 492, 493, 494, 495, 496, 497],
}
# Thematic buckets partition the 167 must members and
# the 72 ambiguous-side clause members; each group
# rationale is assembled naming every member with its
# DESC summary, split by bucket subcluster.
# C exceptions: none among main or ambiguous pairs;
# no pair is two sides of one mechanism (the two
# condition-class-2 main pairs 165x50 and 256x337 and
# the condition-class-3 ambiguous pair amb18x204 are
# D; see docstring).
MAIN_C = {}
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
check("adjudication coverage: DESC keys = 291 slice "
      "clauses, AMB_DESC keys = 41 segments, buckets "
      "partition 167 must / 72 ambiguous-side clauses, "
      "every rationale names all members (named "
      "369/99, omissions 0), C exceptions in-group; "
      "main C 0 / D 369, ambiguous C 0 / D 99, "
      "confirmed contradictions 0 in this slice",
      set(DESC) == ({x for p in mpairs for x in p}
                    | {b for _a, b in apairs})
      and set(AMB_DESC) == {a for a, _b in apairs}
      and ok_m and (c_m, d_m, named_m) == (0, 369, 369)
      and ok_a and (c_a, d_a, named_a) == (0, 99, 99))

# Negative controls: the checker must reject a dropped
# group (C exception for a non-group), an out-of-group
# C clause, a bucket with a member removed, a dropped
# ambiguous segment and an out-of-group ambiguous C
# clause.
bad1 = dict(MAIN_C)
bad1[9999] = [35]
bad2 = dict(MAIN_C)
bad2[34] = [17]  # 34 group is [1]
bad_buckets = {k: list(v) for k, v in BUCKETS.items()}
bad_buckets['input_lex'].remove(1)
bad3 = dict(AMB_C)
bad3[9999] = [59]
bad4 = dict(AMB_C)
bad4[0] = [58]  # amb0 group is [59, 60, 61], no 58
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
check("semantic header: round 70 "
      "diff-211219 tier "
      "369/99 enumerated and adjudicated, gated "
      "category fully partitioned, residual "
      "UNADJUDICATED, absence NOT established, no "
      "sorry/axiom/native_decide",
      "round 70" in lean_head
      and "shareNothingDiff211219CandidatePairs"
      in lean_head
      and "ambShareNothingDiff211219CandidatePairs"
      in lean_head
      and "369" in lean_head
      and "ambiguous=" in lean_head
      and "99" in lean_head
      and "fully partitioned" in lean_head
      and "UNADJUDICATED residual outside candidate"
      in lean_head
      and "NOT established" in lean_head
      and not re.search(r"^(sorry|axiom)\b", lean, re.M)
      and "native_decide" not in lean)


def _nonvacuous_preds(name):
    m = re.search(r"theorem " + name + r" :(.*?):= by",
                  lean, re.S)
    return re.findall(
        r"((?:amb)?[Ss]hareNothing\w+ConflictPair)",
        m.group(1))


check("non-vacuity disjointness lists name every prior "
      "tier predicate exactly once as a disjoint entry "
      "(192201 theorems name 184191; 202210 theorems "
      "name 184191 and 192201; 211219 theorems name "
      "184191, 192201 and 202210; own-predicate counts "
      "11/8 main/amb)",
      _nonvacuous_preds(
          "share_nothing_diff_192201_nonvacuous").count(
              "shareNothingDiff184191ConflictPair") == 1
      and _nonvacuous_preds(
          "amb_share_nothing_diff_192201_nonvacuous").count(
              "ambShareNothingDiff184191ConflictPair") == 1
      and _nonvacuous_preds(
          "share_nothing_diff_202210_nonvacuous").count(
              "shareNothingDiff184191ConflictPair") == 1
      and _nonvacuous_preds(
          "share_nothing_diff_202210_nonvacuous").count(
              "shareNothingDiff192201ConflictPair") == 1
      and _nonvacuous_preds(
          "amb_share_nothing_diff_202210_nonvacuous").count(
              "ambShareNothingDiff184191ConflictPair") == 1
      and _nonvacuous_preds(
          "amb_share_nothing_diff_202210_nonvacuous").count(
              "ambShareNothingDiff192201ConflictPair") == 1
      and _nonvacuous_preds(
          "share_nothing_diff_202210_nonvacuous").count(
              "shareNothingDiff202210ConflictPair") == 11
      and _nonvacuous_preds(
          "amb_share_nothing_diff_202210_nonvacuous").count(
              "ambShareNothingDiff202210ConflictPair") == 8
      and _nonvacuous_preds(
          "share_nothing_diff_211219_nonvacuous").count(
              "shareNothingDiff184191ConflictPair") == 1
      and _nonvacuous_preds(
          "share_nothing_diff_211219_nonvacuous").count(
              "shareNothingDiff192201ConflictPair") == 1
      and _nonvacuous_preds(
          "share_nothing_diff_211219_nonvacuous").count(
              "shareNothingDiff202210ConflictPair") == 1
      and _nonvacuous_preds(
          "amb_share_nothing_diff_211219_nonvacuous").count(
              "ambShareNothingDiff184191ConflictPair") == 1
      and _nonvacuous_preds(
          "amb_share_nothing_diff_211219_nonvacuous").count(
              "ambShareNothingDiff192201ConflictPair") == 1
      and _nonvacuous_preds(
          "amb_share_nothing_diff_211219_nonvacuous").count(
              "ambShareNothingDiff202210ConflictPair") == 1
      and _nonvacuous_preds(
          "share_nothing_diff_211219_nonvacuous").count(
              "shareNothingDiff211219ConflictPair") == 11
      and _nonvacuous_preds(
          "amb_share_nothing_diff_211219_nonvacuous").count(
              "ambShareNothingDiff211219ConflictPair") == 8)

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
       synth("mustNot", 190, sec=4),      # 25 diff d180
       synth("mustNot", 197, sec=4),      # 26 diff d187
       synth("mustNot", 206, sec=4),      # 27 diff d196
       synth("mustNot", 216, sec=4),      # 28 diff d206
       synth("mustNot", 225, sec=4)]      # 29 diff d215
g = ex.share_nothing_near_analysis(cls, [])
check("synthetic main: near/same-line/dist720/"
      "diff-2134/diff-3544/diff-4554/diff-5563/"
      "diff-6471/diff-7279/diff-8086/diff-8795/"
      "diff-96104/diff-105112/diff-113121/diff-122130/"
      "diff-131139/diff-140151/diff-152161/"
      "diff-162169/diff-170176/diff-177183/diff-184191/"
      "diff-192201/diff-202210/diff-211219 tiers "
      "fire, shared-token/mention/may pairs do not; "
      "diff total = near20 + diff-2134 + diff-3544 + "
      "diff-4554 + diff-5563 + diff-6471 + diff-7279 "
      "+ diff-8086 + diff-8795 + diff-96104 + "
      "diff-105112 + diff-113121 + diff-122130 + "
      "diff-131139 + diff-140151 + diff-152161 + "
      "diff-162169 + diff-170176 + diff-177183 + "
      "diff-184191 + diff-192201 + diff-202210 + "
      "diff-211219 + beyond219",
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
      and g["main_diff_184191"] == [(0, 26), (6, 26)]
      and g["main_diff_192201"] == [(0, 27), (6, 27)]
      and g["main_diff_202210"] == [(0, 28), (6, 28)]
      and g["main_diff_211219"] == [(0, 29), (6, 29)]
      and g["main_diff_section"] == 44
      and g["main_diff_section_beyond20"] == 44
      and g["main_diff_section_beyond34"] == 42
      and g["main_diff_section_beyond44"] == 40
      and g["main_diff_section_beyond54"] == 38
      and g["main_diff_section_beyond63"] == 36
      and g["main_diff_section_beyond71"] == 34
      and g["main_diff_section_beyond79"] == 32
      and g["main_diff_section_beyond86"] == 30
      and g["main_diff_section_beyond95"] == 28
      and g["main_diff_section_beyond104"] == 26
      and g["main_diff_section_beyond112"] == 24
      and g["main_diff_section_beyond121"] == 22
      and g["main_diff_section_beyond130"] == 20
      and g["main_diff_section_beyond139"] == 18
      and g["main_diff_section_beyond151"] == 16
      and g["main_diff_section_beyond161"] == 14
      and g["main_diff_section_beyond169"] == 12
      and g["main_diff_section_beyond176"] == 10
      and g["main_diff_section_beyond183"] == 8
      and g["main_diff_section_beyond191"] == 6
      and g["main_diff_section_beyond201"] == 4
      and g["main_diff_section_beyond210"] == 2
      and g["main_diff_section_beyond219"] == 0)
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
        synth("mustNot", 194, sec=4),     # 40 diff d184
        synth("mustNot", 201, sec=4),     # 41 diff d191
        synth("mustNot", 202, sec=4),     # 42 diff d192
        synth("mustNot", 211, sec=4),     # 43 diff d201
        synth("mustNot", 212, sec=4),     # 44 diff d202
        synth("mustNot", 220, sec=4),     # 45 diff d210
        synth("mustNot", 221, sec=4),     # 46 diff d211
        synth("mustNot", 229, sec=4),     # 47 diff d219
        synth("mustNot", 230, sec=4)]     # 48 diff d220
g2 = ex.share_nothing_near_analysis(cls2, [])
check("synthetic main boundary: distance 211 and 219 "
      "in slice, distance 210 in diff-202210, "
      "distance 201 in diff-192201, "
      "distance 191 in diff-184191, "
      "distance 183 in diff-177183, "
      "distance 176 in diff-170176, "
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
      "distance 20 in diff-near20, distance 220 and "
      "missing-section in beyond219 residual, "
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
      and g2["main_diff_184191"] == [(0, 40), (0, 41)]
      and g2["main_diff_192201"] == [(0, 42), (0, 43)]
      and g2["main_diff_202210"] == [(0, 44), (0, 45)]
      and g2["main_diff_211219"] == [(0, 46), (0, 47)]
      and g2["main_diff_section"] == 47
      and g2["main_diff_section_beyond20"] == 46
      and g2["main_diff_section_beyond34"] == 44
      and g2["main_diff_section_beyond44"] == 42
      and g2["main_diff_section_beyond54"] == 40
      and g2["main_diff_section_beyond63"] == 38
      and g2["main_diff_section_beyond71"] == 36
      and g2["main_diff_section_beyond79"] == 34
      and g2["main_diff_section_beyond86"] == 32
      and g2["main_diff_section_beyond95"] == 30
      and g2["main_diff_section_beyond104"] == 28
      and g2["main_diff_section_beyond112"] == 26
      and g2["main_diff_section_beyond121"] == 24
      and g2["main_diff_section_beyond130"] == 22
      and g2["main_diff_section_beyond139"] == 20
      and g2["main_diff_section_beyond151"] == 18
      and g2["main_diff_section_beyond161"] == 16
      and g2["main_diff_section_beyond169"] == 14
      and g2["main_diff_section_beyond176"] == 12
      and g2["main_diff_section_beyond183"] == 10
      and g2["main_diff_section_beyond191"] == 8
      and g2["main_diff_section_beyond201"] == 6
      and g2["main_diff_section_beyond210"] == 4
      and g2["main_diff_section_beyond219"] == 2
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
check("synthetic ambiguous: ambPermit diff-211219 "
      "fires, historical segment does not, ambProhib "
      "pairs with must in near tier",
      ga["amb_diff_211219"] == [(0, 29)]
      and ga["amb_diff_202210"] == [(0, 28)]
      and ga["amb_diff_192201"] == [(0, 27)]
      and ga["amb_diff_184191"] == [(0, 26)]
      and ga["amb_diff_177183"] == [(0, 25)]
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
      and ga["amb_diff_section"] == 22
      and ga["amb_diff_section_beyond20"] == 22
      and ga["amb_diff_section_beyond34"] == 21
      and ga["amb_diff_section_beyond44"] == 20
      and ga["amb_diff_section_beyond54"] == 19
      and ga["amb_diff_section_beyond63"] == 18
      and ga["amb_diff_section_beyond71"] == 17
      and ga["amb_diff_section_beyond79"] == 16
      and ga["amb_diff_section_beyond86"] == 15
      and ga["amb_diff_section_beyond95"] == 14
      and ga["amb_diff_section_beyond104"] == 13
      and ga["amb_diff_section_beyond112"] == 12
      and ga["amb_diff_section_beyond121"] == 11
      and ga["amb_diff_section_beyond130"] == 10
      and ga["amb_diff_section_beyond139"] == 9
      and ga["amb_diff_section_beyond151"] == 8
      and ga["amb_diff_section_beyond161"] == 7
      and ga["amb_diff_section_beyond169"] == 6
      and ga["amb_diff_section_beyond176"] == 5
      and ga["amb_diff_section_beyond183"] == 4
      and ga["amb_diff_section_beyond191"] == 3
      and ga["amb_diff_section_beyond201"] == 2
      and ga["amb_diff_section_beyond210"] == 1
      and ga["amb_diff_section_beyond219"] == 0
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

print(f"RESULT compiler70 K08: share-nothing "
      f"different-section distance-211..219 tier main "
      f"369 (C {c_m} / D {d_m}) / ambiguous 99 "
      f"(C {c_a} / D {d_a}) adjudicated, confirmed "
      f"contradictions 0 in this slice; residual "
      f"different-section beyond219 main 37674 / "
      f"ambiguous 10368 and other layers "
      f"UNADJUDICATED; absence of obligation "
      f"contradiction NOT proven; no GA/freeze/"
      f"completion; {count} checks, "
      f"{len(fails)} failures")
sys.exit(1 if fails else 0)
