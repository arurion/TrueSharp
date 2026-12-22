#!/usr/bin/env python3
"""K08 compiler62: share-nothing different-section pairs
at line distance 140..151 (main 376 / ambiguous 83), the
next different-section proximity tier after the
compiler59 distance 131..139 tier.

Slice selection (measured): the remaining share-nothing
different-section layer after compiler59 is main 41049
/ ambiguous 11264 at line distance >= 140.  Distance
140..150 is main 353 / ambiguous 74 (427 pairs, below
the roughly 450..480 one-round scale), distance
140..151 is main 376 / ambiguous 83 (459 pairs, taken
here), distance 140..152 is main 418 / ambiguous 89
(507 pairs, over the scale); the upper end was adjusted
to 151 on this measurement.  Membership (share no
surface token, backtick token or thEmit code; different
sections, both section indices present; line distance
140..151) uses no df threshold, so the slice is
df-independent given clause extraction.  The Lean
share-nothing predicate expressibility established at
compiler40 is re-verified here over both whole pair
universes (0 mismatches).  Enumerated as
shareNothingDiff140151CandidatePairs /
ambShareNothingDiff140151CandidatePairs (chunk target
25, as in compiler40..59).

Baseline: spec SHA-256
e46e9c4c262ff031b89cb99b7561f55c5b5bbd0e0f7e4686247c257a3f9b16cb
at track start (the compiler61 beta1 integration end
state), clauses 527, ambiguous segments 70.  The spec
text was not edited in this track.  During the track
the parallel system A changelog 62 landed and the spec
hash moved to
34e07d1acfae383a366a41830d326dc057ed5330239879bf0d3bca3781c8e03a;
clause/segment counts and this slice's pair sets were
re-verified identical after the move, and the generated
tables were regenerated and re-synced in-track (the
generated diff is the spec-hash lines only).  If a
further parallel system A spec edit lands, the
integrator must re-check
pair-set movement mechanically before merging (this
test pins the pair sets; generated tables and sync must
be re-confirmed at integration; a spec-hash-line-only
generated diff is acceptable).

Adjudication (every different-section distance-140..151
pair read; main pairs grouped by mustNot clause,
ambiguous pairs by segment, members split into
thematic-bucket subclusters, every rationale naming
all its members, mechanically checked with zero
omissions; C = complementary/coordinated sides of one
mechanism, D = different action/object, following the
compiler22/40..59 calibration -- pair formation
against its exclusion criteria and diagnostic-boundary
pairs are C, threshold-freeze bans against pair
formation, candidate-edge definitions against
exactness/material bans, the general invariance
duties against specific pair exclusions, and the
deterministic stack-depth analysis duties against the
unknown-stack-effect TH115 ban are D; confirmed
contradictions 0 in this slice): main C 0 / D 376,
ambiguous C 0 / D 83.  No pair in this slice is two
sides of one mechanism: the ambiguous-conversion,
comment-nesting, reserved-keyword, meta-object,
intermediate-structure, tape-element, dynamic-index
and Safe-switch bans meet string-escape, Contour and
raw_pt const-index, virtual-anchor, tape diagnostic
and element-type, UTF-8/BOM, unterminated-comment,
cast/PPEM, protected-identifier and geometric-method
table duties, the comparison, scalar-zero-assignment
and constness-extension bans meet literal-rounding,
tie/extraction, refinement/undetermined, escape,
constraint-conflict, edge-definition and SHP-batch
duties, the static-analysis-range, non-0/1-bool and
overflow bans meet Contour/raw_pt/anchor, fn-return,
compound-assignment, tape type/length/scope/index/
slot/zero-initialization, dead-fn, prep and top-level
uniqueness duties, the constraint-conflict and Phase3
bans meet tape clamp/zero-initialization/dimension,
dead-fn, prep and top-level duties, the geometry
overlap/tie/band/threshold/exactness/alias/metadata
bans meet zero-polymorphism, const-remainder and
const-subexpression, shift, ConstExpr, dynamic-
expression and diagnostic-priority and attribute-
argument duties, the SLOOP, degenerate-constraint,
raw_pt-rescue, val, scope, shadowing, inheritance,
identifier-case, zero-contour and name-resolution
bans meet cast/UPEM/PPEM, tape angle-bracket, asm
reserved-word, when/asm/PUSH and geometric-method
duties, the path-dependent-stack, unknown-effect
TH115, reference-cancellation, must_clear_out,
selector, ConstrainTo-CVT and .notdef-cmap bans meet
asm stack-transition, metrics/kerning, Phase2/Shift/
GS/PreserveNativeOutlines/interpolation, Shift/when,
dead-fn and call-depth/shadow/storage duties (250
against 212 is D by the earlier calibration for
deterministic stack-depth analysis), the alternative-
sequence, TH073-collapse, TH068-priority, placement,
SLOOP, preserve-rounding, promotion and SHPIX bans
meet body-scan/asm-stack, loop-widening, call-result,
shadow-accounting, metrics/selector and INSTCTRL/
RestoreDefaultGS duties, the unknown-classification,
known-WS-guard, partial-restore, asm save/restore,
shadowing, cycle-position, recursion, test-success
and prep-placement bans meet glyph/cmap/compose/
GPOS/.notdef/bbox/flag, shift-guard, Phase2/Shift/
interpolation/stab-unroll, GS/PreserveNativeOutlines,
preserve-rounding/lerp32/stab/glitch and when-const
duties (unknown classification against glyph duties
is D, as before; recursion meets neither the stab
unroll form nor the GS-restore duties), the composite-
access, guard-duplication/omission, stab-exception
and stab-field bans meet WS-guard/shadow/storage/
registry, frame-slot/race/prep-identifier and call-
depth/result duties, and the Modify fixed-value/
reserved-word/tape, silently-broken-output, DSIG,
metadata-overwrite, phantom-point, old-reference,
API-output, unknown-type, annotation, GS-byte,
relocated-slot, SCVTCI, Keep, unverified, fatal-
output, reserved-TH114, registry-mismatch, runtime-
limit and infinite-loop bans meet IF-expansion,
reference-proof, execution-order, composite-selector,
lerp32/stab/glitch/recompute, atomic-output, output-
verification, registry/contour-index, diagnostic-
priority/raw_pt, Modify cast/UPEM, rebuilt-table,
unchanged-glyph, TH073/auto-remove, type-annotated-
AST, totals/resource-excess and registry-agreement
duties.  No ambiguous pair is two sides of one
mechanism either (the BOM, literal, leading-dot,
zero-polymorphism, saturation, empty-block,
ClearType, ComputeMember, UnsafeMember, tokens,
blank-glyph and BMP-order segments meet meta-object,
comparison, recursion/truncation, determinism/
ConstExpr, degenerate/raw_pt, tape-annotation/
compound-assignment, non-0/1-bool/constraint/Phase3,
extraction/candidate-selection, SLOOP/other-axis,
shadowing/inheritance/case/zero-contour, promotion,
reference-cancellation and partial-restore/asm-shadow
duties, and the pair-formation, all-off-curve,
coverage, declaration-name, sibling-tape, constraint-
conflict, FrameBase-sharing, prep-tape, cycle-edge,
multiple-compose, component-encoding, stab-cap,
DSIG, unresolvable-conflict, uninterpretable-
embedded, mixed-removal, pure-computation, keep-
append, raw-asm, WS-type and absolute-CALL segments
meet arithmetic/zero-polymorphism/unsafe-inheritance,
scalar-zero, cast/UPEM, static-analysis-range, asm-
stack, guard-duplication/omission, SLOOP, WS-guard/
shadow/storage/registry, asm-shadow, cycle/recursion,
UPEM, composite-selector, unsafe-inheritance/GS-init,
stab-allocation/recompute, output-verification,
silently-broken/DSIG/contour-defect/heuristic,
registry, fatal-output, diagnostic-priority/raw_pt
and option-priority/registry duties; in particular
amb51 meets unsafe-inheritance/GS-init duties, not an
option-priority duty, and amb67 meets option-
priority/registry duties, not an unprovable-reference
duty).  No distance-140..151 duty requires the action
its mustNot partner forbids, and no ambiguous reading
waives its partner clause.

Scope limits, stated plainly: this does NOT prove
absence of obligation contradiction.  Share-nothing
different-section pairs at line distance >= 152 (main
40673 / ambiguous 11181), bare marker-less duties,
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
mpairs = near["main_diff_140151"]
apairs = near["amb_diff_140151"]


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
check("diff-140151 slice main 376 / ambiguous 83: live "
      "opposite-modality pairs sharing no surface/"
      "backtick token or thEmit code, different "
      "sections (both present), line distance 140..151, "
      "disjoint from every channel and from the "
      "same-line, all same-section, diff-near20, "
      "diff-2134, diff-3544, diff-4554, diff-5563, "
      "diff-6471, diff-7279, diff-8086, diff-8795, "
      "diff-96104, diff-105112, diff-113121, "
      "diff-122130 and diff-131139 clauses 527 / "
      "amb 70 unchanged",
      len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and len(mpairs) == 376 and len(apairs) == 83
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
              and 140 <= abs(clauses[a]["line"]
                            - clauses[b]["line"]) <= 151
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
              and 140 <= abs(amb[a]["line"]
                            - clauses[b]["line"]) <= 151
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
      and not (set(apairs) & set(near["amb_diff_131139"])))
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
      "+ diff-140151 376 "
      "+ different-section beyond151 "
      "40673; ambiguous "
      "universe 16080 = channel 1825 + "
      "gated-surface 1100 + same-line 23 + near 53 + "
      "dist36 87 + dist720 79 + dist2134 86 + "
      "dist3560 74 + dist61plus 12 + diff-near20 74 + "
      "diff-2134 86 + diff-3544 114 + diff-4554 108 + "
      "diff-5563 114 + diff-6471 98 + diff-7279 90 + "
      "diff-8086 113 + diff-8795 139 + diff-96104 115 "
      "+ diff-105112 116 + diff-113121 94 "
      "+ diff-122130 103 + diff-131139 113 "
      "+ diff-140151 83 "
      "+ different-section beyond151 11181; diff-near20 + "
      "diff-2134 + diff-3544 + diff-4554 + diff-5563 + "
      "diff-6471 + diff-7279 + diff-8086 + diff-8795 + "
      "diff-96104 + diff-105112 + diff-113121 + "
      "diff-122130 + diff-131139 + diff-140151 + "
      "beyond151 = compiler22 "
      "nothing_diff_section 46086/12741; diff-140151 + "
      "beyond151 = compiler59 beyond139 41049/11264",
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
      and 386 + 363 + 350 + 377 + 356 + 378 + 349 + 336
      + 317 + 362 + 364 + 373 + 357 + 369 + 376 + 40673
      == 46086
      and 74 + 86 + 114 + 108 + 114 + 98 + 90 + 113
      + 139 + 115 + 116 + 94 + 103 + 113 + 83 + 11181
      == 12741
      and 376 + 40673 == 41049
      and 83 + 11181 == 11264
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
                and 140 <= d <= 151:
            part_diff.append((a, b))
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
                and 140 <= d <= 151:
            part_amb_diff.append((ai, ci))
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
check("slice = distance-140..151 part of the compiler22 "
      "nothing_diff_section category (376/83) "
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
      "distance-131..139 part still 369/113",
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
      and part_amb_131139 == near["amb_diff_131139"])

check("diff-140151 slice shape: main 160 must / 118 "
      "mustNot, cond classes [197, 173, 5, 1], distance "
      "counter pinned, top section pair "
      "3.4/3.6.1:35 over 65 section "
      "pairs; ambiguous 38 segments / 73 clauses, "
      "distance counter pinned, cond classes "
      "[51, 32, 0, 0], kinds ambPermit 37 / "
      "ambProhib 37 / ambDuty 3 / ambShould 6, clause "
      "modalities mustNot 46 / must 37",
      len({a for a, _b in mpairs}) == 160
      and len({b for _a, b in mpairs}) == 118
      and collections.Counter(
          abs(clauses[a]["line"] - clauses[b]["line"])
          for a, b in mpairs)
      == {140: 22, 141: 31, 142: 38, 143: 28, 144: 42,
          145: 31, 146: 34, 147: 26, 148: 26, 149: 49,
          150: 26, 151: 23}
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [197, 173, 5, 1]
      and collections.Counter(
          tuple(sorted((secs[clauses[a]["sec_idx"]],
                        secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs).most_common(1)
      == [(("3.4", "3.6.1"), 35)]
      and len({tuple(sorted(
          (secs[clauses[a]["sec_idx"]],
           secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs}) == 65
      and len({a for a, _b in apairs}) == 38
      and len({b for _a, b in apairs}) == 73
      and collections.Counter(
          abs(amb[a]["line"] - clauses[b]["line"])
          for a, b in apairs)
      == {140: 7, 141: 7, 142: 11, 143: 9, 144: 1,
          145: 8, 146: 2, 147: 2, 148: 8, 149: 12,
          150: 7, 151: 9}
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [51, 32, 0, 0]
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {'ambPermit': 37, 'ambProhib': 37,
          'ambDuty': 3, 'ambShould': 6}
      and collections.Counter(clauses[b]["modality"]
                              for _a, b in apairs)
      == {'mustNot': 46, 'must': 37})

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
      "shareNothingDiff140151 376, "
      "ambShareNothingDiff140151 83; predicates and "
      "non-vacuity theorems present",
      lean_pairs("shareNothingDiff140151CandidatePairs")
      == mpairs
      and lean_pairs(
          "ambShareNothingDiff140151CandidatePairs")
      == apairs
      and "def shareNothingDiff140151ConflictPair" in lean
      and "def ambShareNothingDiff140151ConflictPair"
      in lean
      and "theorem share_nothing_diff_140151_nonvacuous"
      in lean
      and "theorem amb_share_nothing_diff_140151_nonvacuous"
      in lean)

# --- adjudication ----------------------------------------------
# DESC names every clause occurring in the slice (main
# must/mustNot and ambiguous-side clauses, 295 clauses);
# AMB_DESC names every ambiguous segment (38).  The
# coverage check below pins both key sets exactly, so
# a clause or segment without a written summary fails.
DESC = {
    0: 'recursion banned, TH019 on violation',
    2: 'no silent truncation past physical limits',
    3: 'same inputs must give matching results',
    4: 'no silent implementation-defined conversion of ambiguous input',
    17: 'source must be UTF-8',
    18: 'BOM tolerated and must be ignored',
    20: 'block-comment nesting banned',
    21: 'unterminated block comment is fatal TH034',
    22: 'reserved keyword not a user identifier',
    23: 'protected identifiers lexed as Ident, matched as context keywords',
    30: 'literal converted by symmetric rounding to 26.6',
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
    45: 'tape index strictly scalar int',
    46: 'unit/bool tape element type banned TH104',
    47: 'sibling tape declarations get unshared slots',
    48: 'tape slots zero-initialized by canonical sequence',
    49: 'const tape index OOB is TH025',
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
    157: 'conflicting static constraints on same vertex/axis TH068',
    158: 'no TH203 for order-dependent static constraint conflict',
    159: 'Outer align integration only within same pair, not omitted for other pair',
    160: 'edge constituent vertices definition',
    162: 'main boundary is Outer, subordinate is Inner',
    163: 'no SLOOP/SHP output at zero non-representative points (mustNot row)',
    164: 'SHP batch split at 254 vertices (must row)',
    168: 'other-axis target is not a constraint, no cross-axis TH064',
    169: 'degenerate/self constraint stays TH068/TH064, not TH055',
    170: 'out-of-range raw_pt not rescued by constraint predicate',
    171: 'val reassignment banned TH009',
    180: 'block scope/shadowing rule fixed across implementations',
    181: 'not to confuse with resource-diagnostic exemption',
    182: 'shadowing follows TH011 regardless of context',
    183: 'typed fn returns on all executable paths',
    184: 'no automatic inheritance across call/glyph boundary',
    185: 'identifier case is not a name-resolution basis',
    186: 'zero-contour glyph not passed by extraction omission',
    187: 'name resolution not omitted outside body scan',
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
    239: 'dead fpgm functions excluded after static checks (5.2 row)',
    240: 'reference not cancelled for constant operand or algebraic identity',
    241: 'static call-stack depth over 32 is TH112',
    249: 'body scan of non-fallthrough statements and void fn end is deterministic',
    250: 'asm stack four-stage transition deterministic',
    253: 'shrinking non-clear back edge contributes 0 at loop exit',
    254: 'gradually shrinking depth widened to d_min_rem 0',
    255: 'loop bucket worklist widening, no old iteration cap',
    258: 'must_clear_out not promoted by loop body',
    266: 'metrics RHS const funits in int16 range',
    267: 'geometric selectors in top-level decls banned',
    268: 'geometric selector in top-level decl is TH022 (must row)',
    269: 'ConstrainTo token in CVT context banned TH036',
    270: 'metrics RHS const funits, TH044 before TH104',
    271: 'advance/lsb within hmtx storage ranges',
    273: 'partial metrics omission completion order',
    274: 'kerning pairs emitted as GPOS PairPos table',
    275: 'kerning RHS const funits int16, TH044 priority',
    276: 'unknown kerning glyph name is TH033',
    277: 'GPOS offsets within uint16 after splitting',
    278: 'glyph placement and cmap synthesis rules followed',
    279: 'first glyph must be .notdef',
    280: 'standard .notdef auto-synthesized when undeclared',
    281: '.notdef not mapped in cmap',
    295: 'no choosing alternative instruction sequence freely',
    298: 'not to collapse into TH073',
    300: 'TH068 prioritized over TH002, TH002 not reported',
    304: 'static/when placement only at glyph or non-control unsafe chain',
    305: 'Phase 2 MDAP/MDRP/MIRP flags and SHP follow per edge',
    306: 'no SLOOP/SHP at b=0, batch split at 254 (mustNot row)',
    307: 'SHP batch split (must row)',
    308: 'single-point ShiftX/ShiftY canonical sequence by MayLeakAsm',
    309: 'edge Shift displacement single-evaluated into temp slot',
    310: 'edge Shift displacement temp slot (duplicate row)',
    311: 'Phase3 direct asm GS state restored for later phases',
    312: 'PreserveNativeOutlines scan settings protected after Phase3 asm',
    313: 'interpolation conflict detected as TH062',
    317: 'no grid rounding/min-distance snap under preserve',
    318: 'preserve rounding suppression (mustNot row)',
    320: 'no whole-operation promotion alternative',
    321: 'single point uses axis-explicit ShiftX/ShiftY',
    322: 'when displacement argument is const px',
    323: 'WhenBlock placement context constraint',
    325: 'when block first-match arm only, blocks independent',
    327: 'when ppem range is inclusive closed interval',
    330: 'no inline push of 32-bit displacement in SHPIX batch',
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
    346: 'fpgm fn frame slots have single static fixed FrameBase offset address',
    347: 'integrated call graph assigns unique frame slot offsets, no frame collision',
    348: 'static write analysis guarantees no draw-order race on any rasterizer',
    349: 'prep undefined identifier TH010, global declaration handling',
    350: 'shadowing/redeclaration of outer identifiers banned',
    357: 'multiple cycle position not changed by scan/declaration order',
    358: 'direct/indirect recursion fully banned (5.5.3 row)',
    363: 'PushConst32(FunctionID) then CALL, deterministic push width',
    365: 'call nesting depth bound on acyclic integrated call graph',
    366: 'non-recursive call result same in interpreter and rasterizer',
    367: 'call result usable in observable rendering form',
    368: 'unimplemented/mismatch not treated as success in tests',
    369: 'prep head INSTCTRL native mode unless PreserveClearTypeV40',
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
    382: 'direct geometric access in composite banned',
    383: 'pre-compose geometric use still TH032',
    385: 'no duplicated guard at call sites',
    387: 'guard omission not spread outside unsafe',
    389: 'shift amount valid range 0..31',
    390: 'dynamic shift guard synthesized in Safe mode',
    395: 'unsafe flags lexically inherited incl. stab/asm',
    402: 'stab RNG consumption and select-All 16x unroll fixed',
    403: 'stab unroll avoids backjump/TH111 via shared helper form',
    404: 'stab estimated instructions over 1e6 warns TH238',
    405: 'stab unroll/helper form and TH238 also in Modify',
    406: 'stab Modify form (duplicate row)',
    407: 'stab Modify form (duplicate row)',
    408: 'stab target displacement vector derived deterministically',
    410: 'lerp32 shared helper for safe interpolation',
    411: 'stab displacement expressions const px',
    412: 'stab exception targets EdgeRef/PointRef only',
    413: 'stab exception arm not silently dropped',
    414: 'bytecode glitch injection at Phase 7 tail',
    415: 'stab allocation canonical accounting',
    416: 'stab continuous fields generated by parallel RNG, field not stored',
    419: 'section 5.2 fixed values not applied to Modify',
    420: 'section 5.2 fixed values not applied (duplicate)',
    422: 'profile introduction changes no reserved words/EBNF',
    423: 'profile introduction no change (duplicate)',
    424: 'tape rules apply unchanged in Modify',
    427: 'no silently broken Modify output',
    428: 'no silently broken Modify output (duplicate)',
    429: 'signed DSIG neither kept nor silently removed, TH070',
    430: 'new diagnostics in unused numbers, registry synced',
    432: 'Modify option priority order fixed',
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
    458: 'API functions all output, dead exclusion not applied',
    460: 'unknown type not assumed int',
    462: 'source path emits type-annotated AST',
    463: 'annotations do not change generated bytes',
    469: 'program vs offset totals distinguished in judgment',
    470: 'Keep+Append GS canonical initialization sequence emitted',
    471: 'GS initialization sequence (duplicate row)',
    472: 'GS init byte sequence fixed canonical form',
    473: 'GS init bytes fixed (duplicate)',
    479: 'relocated slot at allocation head, no overlap',
    482: 'no cut-in avoidance depending on GS SCVTCI value',
    483: 'recompute at output time',
    484: 'recompute at output (duplicate)',
    485: 'not smaller than existing value when Keep',
    490: 'output written to temp file, atomically renamed after verification',
    493: 'verify output font before finalizing',
    494: 'unavailable verification marked unverified, not pass',
    495: 'unverified not pass (duplicate)',
    496: 'contour item defects stay TH071/TH070/TH072',
    497: 'no silent heuristic choice on ambiguous extraction',
    498: 'contour index const int in range, diagnostic priority',
    499: 'context/authority diagnostic priority order',
    500: 'raw_pt argument const int, count/type diagnostics',
    501: 'no output when fatal error exists',
    503: 'reserved TH114 not emitted',
    504: 'diagnostic registry and body codes must agree',
    505: 'no freeze with registry/body mismatch',
    506: 'statically determined resource excess diagnosed and rejected at compile time',
    507: 'runtime limit stop not treated as normal completion',
    508: 'infinite loop/over-limit not evidence of success',
}
AMB_DESC = {
    0: 'single leading BOM allowed, not a token',
    7: 'pixel literal minimum under unary minus allowed',
    8: 'leading zeros allowed, not octal',
    9: 'negative literal exception forms allowed, parenthesized forms TH049',
    10: 'leading-dot decimal not recognized, TH001',
    12: 'zero-polymorphic form satisfies unit expected type',
    13: 'saturation fallback does not excuse static range',
    18: 'single-section contour cannot pair-form (same-section ban)',
    19: 'coverage P(u) constant between critical positions, exact midpoint represents interval',
    20: 'all-off-curve contour may be one section, no pair',
    22: 'no declaration same name as function, TH011',
    23: 'sibling tape redeclare allowed, slots unshared',
    24: 'empty blocks allowed for all block declarations',
    25: 'ClearType backward-compatible mode maintainable on FreeType v40',
    28: 'ComputeMember syntax accepts stab/when/asm so placement violations are diagnosed semantically',
    29: 'UnsafeMember syntactically accepts TapeDecl so TH045 is diagnosed semantically',
    34: 'tokens reference only prior declarations',
    35: 'blank glyph lsb/advance defaults by scalar',
    36: 'BMP declaration order recommended for large fonts',
    40: 'constraint conflict makes DoF diagnosis unfixed',
    41: 'independent fn chains may share/reuse same FrameBase slot offsets',
    42: 'large prep tape read-only / separation recommended',
    43: 'cycle edge definition',
    44: 'multiple compose in one glyph banned TH050',
    45: 'component offset/bbox/flags deterministic encoding',
    47: 'stab instruction cap overflow truncates/errors by FreeType load mode',
    48: 'stab All instruction-cap risk TH238',
    49: 'unconfirmable DSIG structure is TH070',
    51: 'unresolvable conflict is TH073',
    53: 'uninterpretable embedded instructions TH070, not dropped',
    55: 'mixed unresolvable removal causes: no partial, TH073',
    56: 'only pure-computation instructions addable to composite',
    57: 'keep-append reference unprovable is TH073',
    60: 'provably non-writing raw asm not unknown write',
    61: 'raw asm with provable WS types trackable',
    62: 'WS with unprovable written type excluded',
    63: 'untrackable final-value writes accepted as before',
    67: 'absolute CALL ID treated MayLeakAsm, TH073 later',
}
BUCKETS = {
    'intro_lexical': [17, 18, 21, 23, 30, 31, 32, 35, 36, 37],
    'tape_type_const': [38, 39, 41, 42, 43, 45, 47, 48, 49, 51, 52, 54, 56, 57, 58, 62, 63, 66, 67, 69, 70, 71, 75, 76, 77, 78, 79],
    'geometry_extract': [85, 122, 125, 132, 133, 137, 144, 146, 148, 151, 157, 160, 162, 164],
    'scope_compound_top': [183, 188, 189, 192, 193, 194, 195, 196, 198, 201, 202, 203, 204, 205, 206, 207],
    'asm_stack_tables': [239, 241, 249, 250, 253, 254, 255, 266, 268, 270, 271, 273, 274, 275, 276, 277, 278, 279, 280],
    'phase_when_storage_fn': [305, 307, 308, 309, 310, 311, 312, 313, 317, 321, 322, 323, 325, 327, 335, 336, 338, 340, 341, 342, 345, 346, 347, 348, 349, 363, 365, 366, 367, 369, 370, 371, 373],
    'composite_stab_arith': [374, 377, 378, 379, 380, 381, 389, 390, 402, 403, 404, 405, 406, 407, 408, 410, 411, 412, 414],
    'modify_type': [430, 438, 439, 440, 441, 442, 446, 448, 449, 456, 457, 462, 469, 483, 484, 490, 493, 498, 499, 500, 504, 506],
}
AMB_BUCKETS = {
    'intro_lexical': [0, 2, 3, 33, 40],
    'tape_type_const': [59, 60, 61, 64, 65, 66, 67, 68, 69, 70, 76, 77, 78, 80, 81, 84, 86, 87],
    'geometry_extract': [139, 141, 163, 168, 169, 170],
    'scope_compound_top': [182, 184, 185, 186, 190, 191, 200],
    'asm_stack_tables': [240, 250, 306, 320],
    'phase_when_storage_fn': [336, 338, 340, 341, 342, 343, 344, 345, 357, 358],
    'composite_stab_arith': [374, 385, 387, 395, 415],
    'modify_type': [427, 428, 429, 430, 432, 440, 441, 470, 471, 483, 484, 493, 496, 497, 499, 500, 501, 504],
}
# Thematic buckets partition the 160 must members and
# the 73 ambiguous-side clause members; each group
# rationale is assembled naming every member with its
# DESC summary, split by bucket subcluster.
# C exceptions: none in this slice; no main pair
# is two sides of one mechanism (212 unknown-effect
# TH115 against 250 deterministic asm stack transition
# is D by the earlier calibration for deterministic
# stack-depth analysis).  See docstring.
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
check("adjudication coverage: DESC keys = 295 slice "
      "clauses, AMB_DESC keys = 38 segments, buckets "
      "partition 160 must / 73 ambiguous-side clauses, "
      "every rationale names all members (named "
      "376/83, omissions 0), C exceptions in-group; "
      "main C 0 / D 376, ambiguous C 0 / D 83, "
      "confirmed contradictions 0 in this slice",
      set(DESC) == ({x for p in mpairs for x in p}
                    | {b for _a, b in apairs})
      and set(AMB_DESC) == {a for a, _b in apairs}
      and ok_m and (c_m, d_m, named_m) == (0, 376, 376)
      and ok_a and (c_a, d_a, named_a) == (0, 83, 83))

# Negative controls: the checker must reject a dropped
# group (C exception for a non-group), an out-of-group
# C clause, a bucket with a member removed, a dropped
# ambiguous segment and an out-of-group ambiguous C
# clause.
bad1 = dict(MAIN_C)
bad1[9999] = [448]
bad2 = dict(MAIN_C)
bad2[212] = [370]  # 212 group is [250]
bad_buckets = {k: list(v) for k, v in BUCKETS.items()}
bad_buckets["intro_lexical"].remove(17)
bad3 = dict(AMB_C)
bad3[9999] = [336]
bad4 = dict(AMB_C)
bad4[51] = [427]  # amb51 group has no 427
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
check("semantic header: round 62 "
      "diff-140151 tier "
      "376/83 enumerated and adjudicated, gated "
      "category fully partitioned, residual "
      "UNADJUDICATED, absence NOT established, no "
      "sorry/axiom/native_decide",
      "round 62" in lean_head
      and "shareNothingDiff140151CandidatePairs"
      in lean_head
      and "ambShareNothingDiff140151CandidatePairs"
      in lean_head
      and "376" in lean_head
      and "ambiguous=" in lean_head
      and "83" in lean_head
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
       synth("mustNot", 155, sec=4)]      # 21 diff d145
g = ex.share_nothing_near_analysis(cls, [])
check("synthetic main: near/same-line/dist720/"
      "diff-2134/diff-3544/diff-4554/diff-5563/"
      "diff-6471/diff-7279/diff-8086/diff-8795/"
      "diff-96104/diff-105112/diff-113121/diff-122130/"
      "diff-131139/diff-140151 tiers "
      "fire, shared-token/mention/may pairs do not; "
      "diff total = near20 + diff-2134 + diff-3544 + "
      "diff-4554 + diff-5563 + diff-6471 + diff-7279 "
      "+ diff-8086 + diff-8795 + diff-96104 + "
      "diff-105112 + diff-113121 + diff-122130 + "
      "diff-131139 + diff-140151 + beyond151",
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
      and g["main_diff_section"] == 28
      and g["main_diff_section_beyond20"] == 28
      and g["main_diff_section_beyond34"] == 26
      and g["main_diff_section_beyond44"] == 24
      and g["main_diff_section_beyond54"] == 22
      and g["main_diff_section_beyond63"] == 20
      and g["main_diff_section_beyond71"] == 18
      and g["main_diff_section_beyond79"] == 16
      and g["main_diff_section_beyond86"] == 14
      and g["main_diff_section_beyond95"] == 12
      and g["main_diff_section_beyond104"] == 10
      and g["main_diff_section_beyond112"] == 8
      and g["main_diff_section_beyond121"] == 6
      and g["main_diff_section_beyond130"] == 4
      and g["main_diff_section_beyond139"] == 2
      and g["main_diff_section_beyond151"] == 0)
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
        synth("mustNot", 162, sec=4)]     # 32 diff d152
g2 = ex.share_nothing_near_analysis(cls2, [])
check("synthetic main boundary: distance 140 and 151 "
      "in slice, distance 139 in diff-131139, "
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
      "distance 20 in diff-near20, distance 152 and "
      "missing-section in beyond151 residual, "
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
      and g2["main_diff_section"] == 31
      and g2["main_diff_section_beyond20"] == 30
      and g2["main_diff_section_beyond34"] == 28
      and g2["main_diff_section_beyond44"] == 26
      and g2["main_diff_section_beyond54"] == 24
      and g2["main_diff_section_beyond63"] == 22
      and g2["main_diff_section_beyond71"] == 20
      and g2["main_diff_section_beyond79"] == 18
      and g2["main_diff_section_beyond86"] == 16
      and g2["main_diff_section_beyond95"] == 14
      and g2["main_diff_section_beyond104"] == 12
      and g2["main_diff_section_beyond112"] == 10
      and g2["main_diff_section_beyond121"] == 8
      and g2["main_diff_section_beyond130"] == 6
      and g2["main_diff_section_beyond139"] == 4
      and g2["main_diff_section_beyond151"] == 2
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
check("synthetic ambiguous: ambPermit diff-140151 "
      "fires, historical segment does not, ambProhib "
      "pairs with must in near tier",
      ga["amb_diff_140151"] == [(0, 21)]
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
      and ga["amb_diff_section"] == 14
      and ga["amb_diff_section_beyond20"] == 14
      and ga["amb_diff_section_beyond34"] == 13
      and ga["amb_diff_section_beyond44"] == 12
      and ga["amb_diff_section_beyond54"] == 11
      and ga["amb_diff_section_beyond63"] == 10
      and ga["amb_diff_section_beyond71"] == 9
      and ga["amb_diff_section_beyond79"] == 8
      and ga["amb_diff_section_beyond86"] == 7
      and ga["amb_diff_section_beyond95"] == 6
      and ga["amb_diff_section_beyond104"] == 5
      and ga["amb_diff_section_beyond112"] == 4
      and ga["amb_diff_section_beyond121"] == 3
      and ga["amb_diff_section_beyond130"] == 2
      and ga["amb_diff_section_beyond139"] == 1
      and ga["amb_diff_section_beyond151"] == 0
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

print(f"RESULT compiler62 K08: share-nothing "
      f"different-section distance-140..151 tier main "
      f"376 (C {c_m} / D {d_m}) / ambiguous 83 "
      f"(C {c_a} / D {d_a}) adjudicated, confirmed "
      f"contradictions 0 in this slice; residual "
      f"different-section beyond151 main 40673 / "
      f"ambiguous 11181 and other layers "
      f"UNADJUDICATED; absence of obligation "
      f"contradiction NOT proven; no GA/freeze/"
      f"completion; {count} checks, "
      f"{len(fails)} failures")
sys.exit(1 if fails else 0)
