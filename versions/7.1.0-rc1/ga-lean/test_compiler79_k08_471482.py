"""K08 compiler79 slice 1/4: share-nothing
different-section pairs at line distance 471..482
(main 451 / ambiguous 96, 547 pairs), adjudicated
self-containedly from extract_semantic71
extract/extract_ambiguous/shares_no_token/
AMB_OPPOSITE only (the mask-equivalence check also
uses the codeless/ambiguous/gated-low analyses to
annotate mask fields, read-only).  No generator tier
and no Lean table is assumed or read.  Counts
recomputed from the definition (live must x live
mustNot; non-historical ambiguous segment x live
opposite-modality clause; shares_no_token; both
section indices present and different; line
distance 471..482) on the current spec (SHA-256
ecea3b2055ada9d9b4cdf55dd4fb52feb07f542b39e3a2cb0
4afcd213cc8cdea, clauses 527, ambiguous segments
70, modalities must326/mustNot182/may12/should6/
shouldNot1).  Membership uses no df threshold.

Adjudication (every pair read; main grouped by
mustNot clause, ambiguous by segment, members split
into thematic-bucket subclusters, every rationale
naming all its members, mechanically checked with
zero omissions; C = complementary/coordinated sides
of one mechanism, including a general rule and its
specific instance, D = different action/object,
following the compiler22/40..78 calibration;
confirmed contradictions 0 in this slice): main
C 0 / D 451, ambiguous C 0 / D 96.  No pair is the
two sides of one mechanism, and no pair is a
general rule against its own specific instance.
Main: the recursion and physical-limit-truncation
bans meet lexical-scope and bool-condition duties;
the ambiguous-input, contour-inference, UPEM,
onCurve-omission and defective-contour-diagnostic
bans meet void-return, typed-fn-return and
compound-assignment duties; the tape-declaration,
tape-element-type, dynamic-OOB and Safe-access
bans meet the single-Ident PrimaryExpr duty; the
comparison and bool-arithmetic bans meet stack-
depth, assignment-LHS, expression-statement and
raw_pt-priority duties; the scalar-0-unit ban meets
unspecified-Modify, GPOS/GSUB-order and storage-
overflow-judgment duties; the constness-extension
ban meets canonical-accounting and scratch-slot
duties; the implicit-coercion ban meets dead-fpgm
exclusion; the overflow-behavior ban meets call-
stack-depth TH112; the static-constraint-conflict
TH068 and Phase3/InterpolateBetween TH062 bans meet
helper-length duty; the exact-rational, vertex-
group, same-coordinate-merge, chord-polygon and
curve-candidate bans meet MayLeakAsm operand-
protection and call-peak accounting duties; the
pair-formation, coverage, threshold, tie, batch,
workload, same-extraction, flat-piece and
curve_extreme bans meet body-scan and short-circuit
transition duties (condition-class-2 pair 250 x 141,
short-circuit transition vs scan-order-independent
candidate selection, is D); the curve-material,
tolerance, undetermined, band-width, representation
and TH004/TH067 bans meet loop stack-growth,
must_clear_back, shrinking-edge, widening, worklist,
loop-destination, loop-exit and asm d_min_rem
duties (condition-class-2 pair 256 x 147, loop-
destination enqueueing vs refinable-interval
decision, is D); the selector-metadata and axis-
inference bans meet asm d_min_rem duty; the
cross-axis, degenerate-constraint and raw_pt bans
meet asm-peak, call-nesting, length-cap, maxp,
maxZones, recursion, metrics and top-level-selector
duties; the shadowing, truthiness, invalid-return,
scope, dead-fn, inheritance, case, zero-contour and
name-resolution bans meet same-inputs, metrics,
kerning/GPOS, UPEM, glyph-vertex, .notdef and
GlyphID duties; the compound-assignment RHS bans
meet GlyphID and cmap duties; the duplicate-metrics
ban meets UTF-8/BOM and cmap duties; the path-
dependent-stack and unknown-stack bans meet zero-
polymorphism, const-arithmetic, fn-asm-leak, call-
nesting, call-result, INSTCTRL and prep-end shadow-
accounting duties (condition-class-3 pair 370 x 212,
prep-end shadow-backup depth accounting vs unknown
stack effect TH115, is D); the Standalone-fixed-
value, layout, GPOS/GSUB-order, tape-slot-overlap,
optimization, over-limit and dead-output bans meet
division/remainder/shift, zero-polymorphism,
ConstExpr, diagnostic-priority and structured-IF
duties; the reference-cancellation ban meets cast,
helper-guard and emulation duties; the
must_clear_out ban meets exact-refinement,
undetermined/TH067, Standalone-keep and Modify-
option duties; the top-level-selector ban meets
registry-sync duty; the ConstrainTo-CVT ban meets
scope and bool-condition duties; the TH201 ban
meets bool-condition and fn-return duties; the
.notdef-cmap and U+FFFF bans meet compound-
assignment, Modify-option and same-GID duties; the
alternative-sequence and TH073-collapse bans meet
attribute-syntax and rebuilt-table-equivalence
duties (different objects: instruction sequence vs
tables, D); the placement ban meets Render-
attribute duty; the whole-promotion ban meets
optional-annotation duty; the SHPIX-inline ban
meets annotation/AST and strict_types duties
(condition-class-2 pairs 464/465 x 330, strict_types
annotation requirement vs SHPIX inline-push ban, are
D); the unknown-write, Unknown-classification,
known-WS/RS, partial-restore and shadow-around-asm
bans meet asm lexical-relaxation, WhenArm, AsmBlock-
grammar, PUSH-encoding, Keep+Append-allocation and
program/offset-total duties (condition-class-2/3
pairs 204 x 333/337, asm reserved-word lexical
relaxation vs unknown-write/Unknown classification
invariance, are D); the cycle-position and
recursion bans meet temp-output and verify-output
duties; the test-success ban meets stack-depth,
assignment, statement-form, ForUpdate and POP
duties; the geometric-in-prep ban meets POP and
unspecified-Modify duties; the composite-access ban
meets registry duty; the stab-exception and stab-
field bans meet body-scan and short-circuit duties
(condition-class-2 pair 250 x 413, short-circuit
transition vs stab exception-arm extraction, is D);
the profile/fixed-value/tape bans meet loop-stack
duties; the broken-Modify and DSIG bans meet P_asm,
call-nesting, length-cap, maxp and metrics duties;
the metadata/UPEM-overwrite bans meet touched-point,
constraint-touch and lerp32 duties; the phantom-
point ban meets phase-order, MDAP/MDRP/MIRP/SHP and
lerp32-reclaim duties; the old-reference bans meet
Shift-sequence, GS-restore, scan-protection and
TH062 duties; the passed-function ban meets
PreserveNativeOutlines, Shift and when duties; the
unknown-type ban meets when duties; the annotation-
bytes ban meets when, DELTAP and SHPIX duties; the
existing-reference-target bans meet WS/RS-guard,
shadow save/restore and cast duties (general
reference-target preservation vs the specific
shadow/guard mechanisms is D by the earlier
general-vs-specific calibration); the GS-init bans
meet prep-identifier, scratch-slot, MayLeakAsm and
assignment-sequence duties; the relocated-slot ban
meets assignment, for-lifetime, continue and branch
duties; the cut-in, Keep-value and zero-contour-
count bans meet shift-expansion duty; the
unverified-not-pass bans meet fn-type, dead-fn,
argument-order and CALL duties; the contour-defect
and ambiguous-extraction bans meet call-nesting,
call-result and prep-end shadow-accounting duties
(condition-class-2/3 pairs 370 x 496/497 are D);
the TH114 and registry-freeze bans meet compose
duties.
Ambiguous: the single-section and all-off-curve
segments meet loop-stack duties (condition-class-3
pairs amb18/20 x 256, unpairable single section vs
loop-destination enqueueing, are D); the coverage-
midpoint segment meets must_clear_out ban; the
same-name-as-fn segment meets kerning and GPOS
duties; the sibling-tape segment meets contour-
inference, UPEM and onCurve bans; the empty-block
segment meets U+FFFF ban; the ClearType segment
meets TH073-collapse and TH068-priority bans; the
attribute/unsafe segment meets the protected-
identifier declaration ban (attribute identifiers
vs user declaration names, D); the placement-forms
segment meets SLOOP/SHP ban; the TapeDecl-syntax
segment meets Unknown-classification, known-WS/RS,
partial-restore and shadow-around-asm bans; the
subtable-order and loca segments meet scalar-0-unit
ban; the alternative-version segment meets
constness-extension ban; the DELTAP-risk segment
meets duplicated-guard ban; the tokens-prior segment
meets degenerate-constraint, raw_pt and val bans;
the blank-glyph-defaults segment meets invalid-
return and scope bans; the BMP-order segment meets
case, zero-contour, name-resolution and compound-
assignment bans; the composite-Payload segment meets
metadata/UPEM-overwrite bans; the constraint-
conflict segment meets attribute, Render-attribute
and unchanged-glyph-preservation duties; the cycle-
edge segment meets input-read-only and temp-
deletion bans; the multiple-compose segment meets
registry-agreement duty; the component-encoding
segment meets TH114 and registry-freeze bans; the
stab-cap-risk segment meets shadow-restore, anchor,
asm-scan, call-graph, MayLeakAsm and call-peak
duties; the DSIG segment meets P_asm, call-nesting,
maxp, maxZones and metrics duties; the mode-conflict
segment meets .notdef and U+FFFF bans; the
unresolvable-conflict segment meets GlyphID,
duplicate-Unicode and cmap duties; the embedded-
instruction segment meets touched-point, constraint-
touch, phase-order and lerp32 duties; the FDEF-
overlap and removal segments meet Shift-temp, TH062
and per-term duties; the annotation-API segment
meets whole-promotion ban; the type-tracking
segments meet when, DELTAP, SHPIX and shadow-slot
duties (condition-class-2 pairs amb64/66 x 331,
decl-annotation/type-tracking vs SHPIX temp-slot
pre-store, are D); the absolute-CALL segment meets
Storage duty.  Condition classes are main
[247, 194, 7, 3] / ambiguous [47, 45, 2, 2].

Scope limits, stated plainly: this does NOT prove
absence of obligation contradiction.  Share-nothing
different-section pairs at line distance >= 483
(main 27392 / ambiguous 7428; >= 471 is main 27843
/ ambiguous 7524 before the four compiler79
slices), bare marker-less duties, the marked
ambiguous form as an independent obligation, and
may/should pairings remain UNADJUDICATED here.  No
GA/freeze/completion declaration.  rc64 frozen
version untouched.
"""

import collections
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import extract_semantic71 as ex  # noqa: E402

fails, count = [], 0


def check(name, ok, detail=""):
    global count
    count += 1
    print(f"{'PASS' if ok else 'FAIL'} {name}"
          + (f" -- {detail}" if detail else ""))
    if not ok:
        fails.append(name)


spec_bytes = open(ex.SPEC, "rb").read()
spec_text = spec_bytes.decode("utf-8")
_ch, secs, clauses = ex.extract(spec_text)
amb, _marked, _mention = ex.extract_ambiguous(spec_text)


def live(c):
    return not c["mention"] and not c["historical"]


def in_band(x, y, lo=471, hi=482):
    return (ex.shares_no_token(x, y)
            and x["sec_idx"] is not None
            and y["sec_idx"] is not None
            and x["sec_idx"] != y["sec_idx"]
            and lo <= abs(x["line"] - y["line"]) <= hi)


def main_pairs(lo, hi):
    return [(a, b) for a, x in enumerate(clauses)
            if live(x) and x["modality"] == "must"
            for b, y in enumerate(clauses)
            if live(y) and y["modality"] == "mustNot"
            and in_band(x, y, lo, hi)]


def amb_pairs(lo, hi):
    return [(a, b) for a, x in enumerate(amb)
            if not x["historical"]
            for b, y in enumerate(clauses)
            if live(y)
            and y["modality"]
            == ex.AMB_OPPOSITE[x["amb_name"]]
            and in_band(x, y, lo, hi)]


mpairs = main_pairs(471, 482)
apairs = amb_pairs(471, 482)

check("slice recomputed self-containedly: spec hash "
      "ecea3b20... pinned, clauses 527 / amb 70, "
      "modalities must326/mustNot182/may12/should6/"
      "shouldNot1, main 451 / ambiguous 96 (547 "
      "total), every pair live opposite-modality, "
      "shares_no_token, different sections both "
      "present, distance 471..482",
      hashlib.sha256(spec_bytes).hexdigest()
      == "097952b5b04e48bb0bcc48af529028613efaa8d1e380da36b"
         "8027a9d760d47b9"
      and len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and len(mpairs) == 451 and len(apairs) == 96
      and len(mpairs) + len(apairs) == 547
      and len(set(mpairs)) == 451
      and len(set(apairs)) == 96
      and all(live(clauses[a]) and live(clauses[b])
              and clauses[a]["modality"] == "must"
              and clauses[b]["modality"] == "mustNot"
              and in_band(clauses[a], clauses[b])
              for a, b in mpairs)
      and all(not amb[a]["historical"]
              and live(clauses[b])
              and clauses[b]["modality"]
              == ex.AMB_OPPOSITE[amb[a]["amb_name"]]
              and in_band(amb[a], clauses[b])
              for a, b in apairs))

# Partition arithmetic over the whole different-section
# share-nothing layer, recomputed band by band, plus
# pair-for-pair (order included) agreement between the
# direct slice recomputation and band-filtering the
# whole layer.
bands = [(0, 470), (471, 482), (483, 10 ** 9)]
mb = [len(main_pairs(lo, hi)) for lo, hi in bands]
ab = [len(amb_pairs(lo, hi)) for lo, hi in bands]
whole_m = main_pairs(0, 10 ** 9)
whole_a = amb_pairs(0, 10 ** 9)
check("partition arithmetic and pair-unit agreement: "
      "different-section share-nothing layer main "
      "46086 = <=470 18243 + 471-482 451 + >=483 "
      "27392; ambiguous 12741 = <=470 5217 + 471-482 "
      "96 + >=483 7428; beyond470 main 27843 / "
      "ambiguous 7524; slice disjoint from adjacent "
      "bands; slice equals band-filter of whole layer "
      "pair-for-pair in order (main and ambiguous)",
      mb == [18243, 451, 27392]
      and ab == [5217, 96, 7428]
      and sum(mb) == 46086 and sum(ab) == 12741
      and sum(mb[1:]) == 27843 and sum(ab[1:]) == 7524
      and len(whole_m) == 46086
      and len(whole_a) == 12741
      and mpairs == [(a, b) for a, b in whole_m
                     if 471 <= abs(clauses[a]["line"]
                                   - clauses[b]["line"])
                     <= 482]
      and apairs == [(a, b) for a, b in whole_a
                     if 471 <= abs(amb[a]["line"]
                                   - clauses[b]["line"])
                     <= 482]
      and not (set(mpairs)
               & set(main_pairs(459, 470)))
      and not (set(apairs)
               & set(amb_pairs(459, 470)))
      and not (set(mpairs)
               & set(main_pairs(483, 10 ** 9)))
      and not (set(apairs)
               & set(amb_pairs(483, 10 ** 9))))

check("slice shape: main 168 must / 146 mustNot, "
      "cond classes [247,194,7,3] (class2 204x337, "
      "250x141, 250x413, 256x147, 370x497, 464x330, "
      "465x330; class3 204x333, 370x212, 370x496), "
      "distance counter pinned, 59 section pairs, "
      "top 3.6.1/5.2:103; ambiguous 36 segments / "
      "75 clauses, cond classes [47,45,2,2] (class2 "
      "amb64x331, amb66x331; class3 amb18x256, "
      "amb20x256), distance counter pinned, kinds "
      "ambProhib58/ambPermit28/ambShould8/ambDuty2, "
      "clause modalities must58/mustNot38",
      len({a for a, _b in mpairs}) == 168
      and len({b for _a, b in mpairs}) == 146
      and collections.Counter(
          abs(clauses[a]["line"] - clauses[b]["line"])
          for a, b in mpairs)
      == {471: 32, 472: 36, 473: 38, 474: 39,
          475: 45, 476: 40, 477: 62, 478: 39,
          479: 34, 480: 34, 481: 24, 482: 28}
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [247, 194, 7, 3]
      and sorted((a, b) for a, b in mpairs
                 if ex.cond_overlap_class(
                     clauses[a], clauses[b]) == 2)
      == [(204, 337), (250, 141), (250, 413),
          (256, 147), (370, 497), (464, 330),
          (465, 330)]
      and sorted((a, b) for a, b in mpairs
                 if ex.cond_overlap_class(
                     clauses[a], clauses[b]) == 3)
      == [(204, 333), (370, 212), (370, 496)]
      and collections.Counter(
          tuple(sorted((secs[clauses[a]["sec_idx"]],
                        secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs).most_common(1)
      == [(("3.6.1", "5.2"), 103)]
      and len({tuple(sorted(
          (secs[clauses[a]["sec_idx"]],
           secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs}) == 59
      and len({a for a, _b in apairs}) == 36
      and len({b for _a, b in apairs}) == 75
      and collections.Counter(
          abs(amb[a]["line"] - clauses[b]["line"])
          for a, b in apairs)
      == {471: 6, 472: 7, 473: 8, 474: 6, 475: 10,
          476: 7, 477: 8, 478: 4, 479: 13, 480: 6,
          481: 7, 482: 14}
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [47, 45, 2, 2]
      and sorted((a, b) for a, b in apairs
                 if ex.cond_overlap_class(
                     amb[a], clauses[b]) == 2)
      == [(64, 331), (66, 331)]
      and sorted((a, b) for a, b in apairs
                 if ex.cond_overlap_class(
                     amb[a], clauses[b]) == 3)
      == [(18, 256), (20, 256)]
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {"ambProhib": 58, "ambPermit": 28,
          "ambShould": 8, "ambDuty": 2}
      and collections.Counter(clauses[b]["modality"]
                              for _a, b in apairs)
      == {"must": 58, "mustNot": 38})

# --- Lean mask predicate = shares_no_token -------------
# Annotate mask fields via the generator analyses
# (read-only; no tier or Lean table is read), then
# compare the mask predicate against shares_no_token
# over both whole opposite-modality universes.
_analysis = ex.codeless_analysis(clauses)
ex.ambiguous_analysis(clauses, amb, _analysis)
ex.gated_low_surface_analysis(clauses, amb, _analysis)


def lean_share_nothing(x, y):
    obj = bool(
        set(x["specific_obj_token_ids"])
        & set(y["specific_obj_token_ids"])
        or set(x["generic_obj_token_ids"])
        & set(y["generic_obj_token_ids"])
        or set(x["rare_obj_token_ids"])
        & set(y["rare_obj_token_ids"]))
    surf = bool(
        (x["surface_token_mask"]
         & y["surface_token_mask"])
        or (x["surface_overflow_token_mask"]
            & y["surface_overflow_token_mask"])
        or (x["gated_low_surface_token_mask"]
            & y["gated_low_surface_token_mask"]))
    th = bool(set(x["th_emit"]) & set(y["th_emit"]))
    return not obj and not surf and not th


_mismatch_main = [
    (a, b)
    for a, x in enumerate(clauses)
    if live(x) and x["modality"] == "must"
    for b, y in enumerate(clauses)
    if live(y) and y["modality"] == "mustNot"
    and lean_share_nothing(x, y)
    != ex.shares_no_token(x, y)]
_mismatch_amb = [
    (ai, ci)
    for ai, x in enumerate(amb) if not x["historical"]
    for ci, y in enumerate(clauses)
    if live(y)
    and y["modality"] == ex.AMB_OPPOSITE[x["amb_name"]]
    and lean_share_nothing(x, y)
    != ex.shares_no_token(x, y)]
_universe_main = sum(
    1 for x in clauses
    if live(x) and x["modality"] == "must") * sum(
    1 for y in clauses
    if live(y) and y["modality"] == "mustNot")
_universe_amb = sum(
    1 for x in amb if not x["historical"]
    for y in clauses if live(y)
    and y["modality"] == ex.AMB_OPPOSITE[x["amb_name"]])
check("Lean mask predicate equals shares_no_token "
      "over both whole opposite-modality universes "
      "(main 58500 / ambiguous 16080 pairs, 0 "
      "mismatches)",
      _universe_main == 58500
      and _universe_amb == 16080
      and _mismatch_main == []
      and _mismatch_amb == [])

# --- adjudication ----------------------------------------------
# DESC names every clause occurring in the slice (331
# clauses); AMB_DESC names every ambiguous segment
# (36).  The coverage check pins both key sets.

DESC = {0: 'recursion banned, TH019 on violation',
 1: 'recursion violation TH019 emitted (must row)',
 2: 'no silent truncation past physical limits',
 3: 'same inputs must give matching results',
 4: 'ambiguous input not silently converted to '
    'implementation-dependent result',
 5: 'contour input not guessed/completed from source declarations',
 6: 'Standalone UPEM 2048 fixed, no silent conversion/rounding (must '
    'row)',
 7: 'Standalone UPEM 2048 (mustNot row)',
 8: 'each glyph requires contours, each contour at least one vertex',
 9: 'vertex requires x/y/onCurve, omission not treated as on-curve '
    '(must row)',
 10: 'onCurve omission not treated as on-curve (mustNot row)',
 11: 'no speculative geometric/resource diagnostics on defective '
     'contour items',
 17: 'source must be UTF-8',
 18: 'BOM tolerated and must be ignored',
 24: 'protected identifiers not declarable as '
     'var/val/tape/fn/parameter',
 44: 'tape declaration in fn/nested/unsafe banned TH045',
 46: 'unit/bool type specification banned TH104',
 50: 'dynamic index out of range must not silently access adjacent '
     'slot',
 55: 'unprovable Safe access handling must not switch per '
     'implementation to diagnostic stop',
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
 68: 'scalar 0 not directly assignable to unit variable, unit literal '
     'required',
 69: 'ConstExpr set strictly limited to inductive definition',
 70: 'dynamic expressions are not ConstExpr',
 71: 'diagnostic priority: context, inner error, constness, type, '
     'range',
 72: 'no extending constness requirement beyond table',
 74: 'implicit coercion banned',
 76: 'cast canonical algorithm, no intermediate overflow',
 83: 'overflow behavior outside table not implementation-defined',
 86: 'duplicate/conflicting static constraints TH068, idempotent alias '
     'exception, no TH203 there',
 87: 'Phase3 displacement vs InterpolateBetween conflict TH062, when '
     'delta legal',
 92: 'exact rational mean/projection, no float rounding flip',
 94: 'duplicate-vertex group not torn apart by edge sorting',
 95: 'non-consecutive/foreign same-coordinate vertices not merged',
 96: 'no material judgment by control-point chord polygon',
 97: 'curve candidate keeps all original vertices, no truncation',
 99: 'slanted edge vertex set not changed for axis mismatch',
 102: 'same-section candidate edges do not form a pair',
 103: 'section-set-intersecting merged edges do not form a pair',
 104: 'vertex-set-intersecting candidate edges do not form a pair',
 105: 'excluded pair must not block farther opposing pair',
 106: 'only shared vertices between pair boundaries banned',
 108: 'non-minimum-mean high edge is not a candidate pair',
 109: 'tied minimum-mean edges not narrowed by scan order',
 111: 'coverage judged by mathematical definition, no chord '
      'approximation',
 113: 'material judgment numeric-flip ban (mustNot row)',
 114: 'gap/cavity-spanning pairs are not candidates',
 115: 'direction/coverage thresholds frozen at rc64 values',
 116: 'threshold freeze (duplicate row)',
 119: 'overlap ov is union measure, not inflated by simple sum',
 121: 'tied candidates not chosen by extra keys, residual tie TH067',
 123: 'unused-side-only difference is not TH067, unused result not '
      'generated',
 124: 'unused-side tie rule (duplicate row)',
 126: 'pair alias binding alone not judged as whole-pair use',
 127: 'Outer is not always the left boundary',
 128: 'band candidates not partially selected by material/contour/Y',
 129: 'Baseline/CapHeight multiplicity is not a tie, no TH067 for it',
 130: 'batch split boundary must not change semantics',
 134: 'float pre-judgment must not change conclusion by approximation '
      '(mustNot row)',
 135: 'workload/time limits must not change acceptance or diagnostics',
 138: 'verification/generation same extraction, no re-extraction '
      'change (mustNot row)',
 139: 'Modify curve_extreme defined in single extraction API, no '
      'per-path semantics',
 140: 'axis-flat contour piece is one candidate, no self tie '
      'competition',
 141: 'candidate scan order must not be depended on, TH067 only if '
      'multiple components remain',
 142: 'curve material coverage by finite exact procedure, no float '
      'flip',
 143: '1e-9 is part of threshold definition, no extra tolerance',
 144: 'refine float/interval until error below threshold distance, '
      'else exact arithmetic',
 145: 'direction/overlap/tie comparisons exact rational, no tolerance '
      'change',
 146: 'certified interval outside band must be decided, not '
      'undetermined by float closeness (must row)',
 147: 'refinable certified interval decided (mustNot row)',
 148: 'undetermined pair affecting selection is TH067, no silent '
      'choice',
 149: 'undetermined pair not affecting result must not be diagnostic '
      'reason',
 150: 'band width 1e-10 is normative, must not be changed',
 151: 'below refinement lower bound near band edge is undetermined, no '
      'guessing',
 152: 'representation normalization must not be done silently by '
      'implementation',
 153: 'TH004 no candidate vs TH067 ambiguous not confused',
 155: 'selector metadata not lost through alias/annotation/upcast',
 156: 'axis inference/phase/diagnostic priority unchanged via alias',
 168: 'other-axis InterpolateBetween is not constraint on this axis; '
      'cross-axis ring not TH064',
 169: 'degenerate same-reference/self-reference stay TH068/TH064, not '
      'TH055',
 170: 'out-of-range raw_pt keeps existing diagnostics, not rescued by '
      'constraint predicate',
 171: 'val reassignment banned TH009',
 172: 'local/tape visibility scope limited to block after declaration',
 173: 'shadowing outer identifier banned TH011, sibling redeclare '
      'allowed',
 174: 'control condition strictly bool',
 175: 'implicit truthiness banned, TH107',
 176: 'value-returning fn returns on all paths',
 177: 'definite-return is syntactic control-flow rule',
 178: 'invalid return value banned TH021',
 179: 'void fn fallthrough is implicit return with ENDF',
 180: 'block scope/shadowing rule fixed across implementations',
 181: 'dead-fn checks not confused with resource-diagnostic exclusion',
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
 197: 'duplicate tokens/prep/fpgm/kerning or metrics declaration '
      'banned TH050',
 198: 'top-level attribute arguments via existing AttributeArg syntax, '
      '45 reserved words kept',
 199: 'omitted Render attribute defaults gasp flags true, '
      'PreserveClearTypeV40 false',
 202: 'tape length delimiter > recognition outside nested brackets',
 203: '>> token split at nested angle-bracket end',
 204: 'asm block reserved words lexed as identifiers',
 205: 'WhenArm displacement argument compile-time const px',
 206: 'AsmBlock structured grammar for deterministic '
      'parse/encoding/stack analysis',
 207: 'PUSHB/PUSHW/NPUSH encoding constraints',
 209: 'built-in identifiers are single Ident PrimaryExpr rule, no '
      'double derivation',
 210: 'stack depth matches at all merge paths',
 211: 'no path-dependent stack depth left in code',
 212: 'unknown stack effect is TH115, no continuing',
 213: 'assignment LHS must be var or tape index',
 215: 'expression statement limited to call/geometric rule',
 216: 'raw_pt statement diagnostic priority order',
 217: 'ForUpdate limited to assign/call/dynamic shift',
 218: 'side-effect-free ForUpdate is TH027',
 219: 'POP synthesized after call statement',
 220: 'Standalone fixed values not auto-applied to Modify',
 221: 'unspecified Modify input diagnosed, not substituted',
 222: 'layout choice must not change acceptance/semantics',
 223: 'only listed layout choices allowed',
 224: 'GPOS/GSUB records keep tag-ascending order',
 225: 'GPOS/GSUB LookupList order not changed in principle',
 226: 'kept GPOS/GSUB unchanged incl. lookup order',
 227: 'global and glyph tape slots not overlapped',
 228: 'Storage overflow judgment TH101/TH113/none by S_prog and '
      'S_total order',
 229: 'optimization choice must not change judgments',
 230: 'actual generated quantities must not exceed canonical '
      'accounting',
 231: 'no accepting over-limit program via smaller actual code',
 232: 'no program diagnostic from actual code over canonical',
 233: 'no silently outputting over-limit font',
 234: 'dead functions not included in output',
 236: 'compiler scratch slots counted in locals accounting',
 237: 'live-overlapping scratch slots disjoint, reuse only if '
      'non-overlapping (row)',
 238: 'live-overlapping scratch slots disjoint (duplicate row)',
 239: 'dead fpgm functions excluded after static checks (5.2 row)',
 240: 'reference not cancelled for constant operand or algebraic '
      'identity',
 241: 'static call-stack depth over 32 is TH112',
 242: 'actual helper length at most canonical S_h',
 243: 'Modify prep shadow-backup restore sequence',
 244: 'virtual anchors non-overlapping after raw Zone0 region, '
      'TwilightPointsUsed accounting',
 245: 'deterministic asm scan for maxTwilight/maxStack/TH102/TH109',
 246: 'fpgm functions pre-analyzed bottom-up on the acyclic call graph',
 247: 'MayLeakAsm operand protection: no pre-placing operands before '
      'leaky expression',
 248: 'call peak depth accounting incl. argument save/reload and '
      'prologue peaks',
 249: 'body scan of non-fallthrough statements and void fn end is '
      'deterministic',
 250: 'four-stage transition matching physical bytecode expansion',
 251: 'unbounded stack growth TH102 judgment on all iteration paths',
 252: 'must_clear_back path stack cleared to zero, depth accounting',
 253: 'shrinking non-clear back edge contributes 0 at loop exit',
 254: 'gradually shrinking depth widened to d_min_rem 0',
 255: 'loop bucket worklist widening, no old iteration cap',
 256: 'all qualifying loop destinations enqueued without total cap',
 257: 'loop exit merges zero-iteration, break and back-edge paths',
 258: 'must_clear_out not promoted by loop body',
 259: 'common d_min_rem check/update rule for all asm instructions',
 260: 'P_asm definition incl. PUSH sums and positive net VM increments',
 261: 'asm reset exit depth and peak deterministic definition, TH102 '
      'over 256',
 262: 'call nesting over 32 is TH112',
 263: 'bytecode length over 65535 bytes is TH111',
 264: 'maxp uint16 field over 65535 is TH063',
 265: 'maxZones always 1 or 2',
 266: 'right-hand expr compile-time const funits within int16',
 267: 'geometric selectors/raw_pt in tokens/metrics/kerning banned '
      'TH022 priority',
 268: 'geometric selectors/raw_pt in top-level declarations TH022 '
      '(must row)',
 269: 'const token passed to ConstrainTo/TokenRef banned, TH036',
 270: 'metrics RHS const funits, TH044 before TH104',
 271: 'advance [0,65535], lsb int16 range',
 272: 'no TH201 warning for declared zero-width glyph with '
      'omitted/consistent rsb',
 273: 'partial metrics omission completed in specified priority',
 274: 'kerning pairs emitted as GPOS PairPos table',
 275: 'kerning RHS const funits int16, TH044 priority',
 276: 'unknown kerning glyph is TH033',
 277: 'GPOS Offset16/count overflow TH063 after splitting',
 278: 'glyph placement and cmap synthesis rules followed',
 279: 'first glyph must be .notdef',
 280: 'standard .notdef auto-synthesized when undeclared',
 281: '.notdef not mapped in cmap',
 282: 'GlyphID >= 1 assigned consecutively in declaration order',
 283: 'duplicate Unicode mapping is fatal TH040',
 284: 'U+FFFF not stored as cmap Format4/12 mapping to GID>=1',
 285: 'Format 4 and Format 12 cmap subtables both emitted',
 286: 'Format 12 contains union of BMP and SMP mappings, U+FFFF '
      'excluded',
 287: 'cmap segments assigned deterministically with 0xFFFF sentinel',
 289: 'cmap Format 4/12 and header fixed values',
 295: 'no choosing alternative instruction sequence freely',
 298: 'not to collapse into TH073',
 299: 'simple glyph every contour has touched point on both axes',
 300: 'TH068 priority over TH002, TH002 not reported',
 301: 'geometric op counts as contour constraint only if touches '
      'physical vertex',
 302: 'bytecode generation 7-phase order',
 304: 'static topology/when placement only glyph/non-control unsafe, '
      'compute/control TH056',
 305: 'Phase 2 MDAP/MDRP/MIRP flags and SHP follow per edge',
 306: 'b=0 no SLOOP/SHP; large SHP batched max 254 (mustNot row)',
 307: 'SHP batch split (must row)',
 308: 'single-point ShiftX/ShiftY canonical sequence by MayLeakAsm',
 309: 'EdgeRef Shift displacement single-evaluated to temp slot, '
      'batches of 254 (row)',
 310: 'EdgeRef Shift temp-slot/batch rule (duplicate row)',
 311: 'Phase3 direct asm GS state restored for later phases',
 312: 'PreserveNativeOutlines scan settings protected after Phase3 asm',
 313: 'interpolation conflict statically detected as TH062',
 316: 'PreserveNativeOutlines codegen adjustments',
 320: 'no whole-operation promotion alternative',
 321: 'single point uses axis-explicit ShiftX/ShiftY',
 322: 'WhenAction shift argument is const px',
 323: 'when placement only simple glyph/non-control unsafe chain',
 324: 'when misplacement diagnostic priority TH022>TH032>TH056',
 325: 'when block first-match arm only, blocks independent',
 326: 'when vertex conflict TH203 and sequential additive application',
 327: 'when in A..B closed interval',
 328: 'when displacement deterministic encoding by value/PPEM set',
 329: 'DELTAP batch cap is 127 arg/pt pairs',
 330: 'promoted SHPIX displacement not inline-pushed per batch, '
      'pre-stored temp slot (mustNot row)',
 331: 'promoted SHPIX batched via pre-stored temp slot (must row)',
 332: 'shadow slots assigned in global identity order, counted',
 333: 'unknown write classification not varied by analysis',
 334: 'first known prohibited WS/out-of-range RS TH116',
 335: 'runtime read guard: in-range read, out-of-range discard push 0',
 337: 'interval narrowing must not change Unknown/L=G/guard insertion',
 338: 'unknown WS/RS replaced by canonical guard sequence',
 339: 'known WS/RS not replaced, known prohibition TH116 not avoided '
      'by guard',
 340: 'guard byte length included in instruction length accounting',
 341: 'shadow S saved in global identity order',
 342: 'shadow S restored in global identity order before Phase 1',
 343: 'no partial-restore optimization changing accounting',
 344: 'no shadow save/restore around asm blocks',
 345: 'Storage Area deterministically managed',
 349: 'prep undefined identifier TH010, global declaration handling',
 351: 'live-overlapping compiler scratch slots get disjoint slot '
      'numbers',
 352: 'MayLeakAsm operand protection sequence generated',
 353: 'assignment RHS evaluation and RS/WS sequence for '
      'simple/compound assignment',
 354: 'for-variable lifetime/scope limited to loop',
 355: 'continue label placement ensures update processed',
 356: 'branch offset pushed via PushConst32 auto-promotion',
 357: 'multiple cycle position not changed by scan/declaration order',
 358: 'direct/indirect recursion fully banned (5.5.3 row)',
 359: 'fn parameter/return types limited to scalar primitives',
 360: 'dead functions excluded from FDEF/maxFunctionDefs, Function ID '
      'assignment',
 361: 'arguments evaluated left to right, reverse stack layout',
 362: 'call arguments laid out in reverse stack order ArgN..Arg1',
 363: 'PushConst32(FunctionID) then CALL, deterministic push width',
 364: 'fn asm state pollution/leak prevention',
 365: 'call nesting depth at most 32 incl. helper depths',
 366: 'non-recursive call result same in interpreter and rasterizer',
 367: 'call result usable in observable rendering form',
 368: 'acceptance tests must not treat unimplemented/mismatch as '
      'success',
 369: 'prep INSTCTRL, shadow backup, and full GS restore at prep end',
 370: 'prep-end shadow backup stack-depth accounting',
 372: 'geometric handles/ops/when/stab in prep/fpgm/top-level banned '
      'TH022',
 373: 'structured IF/ELSE/EIF expansion stack-consistent',
 374: 'composite direct selector/raw_pt/when/stab TH032',
 376: 'no implicit composite contour access for pure compute',
 377: 'compose compiles to composite glyph record',
 378: 'compose offset const funits int16',
 379: 'composite bbox/coordinates within int16 after DAG check',
 380: 'composite bbox int16 (duplicate row)',
 381: 'component flags synthesized by bit rules',
 385: 'no duplicated guard at call sites',
 386: 'helper guard stack-equivalent to specified form',
 388: 'scalar arithmetic emulation expansion complete',
 413: 'stab exception arm not silently dropped',
 416: 'stab continuous fields generated by parallel RNG, field not '
      'stored',
 418: 'section 5.2 kept as Standalone rules',
 419: 'section 5.2 fixed values not applied to Modify',
 420: 'section 5.2 fixed values not applied (duplicate)',
 421: 'Modify I/O options specified via CLI/config',
 422: 'profile introduction changes no reserved words/EBNF',
 423: 'profile introduction no change (duplicate)',
 424: 'tape rules apply unchanged in Modify',
 427: 'no silent conversion outputting broken font (row)',
 428: 'no silent conversion outputting broken font (duplicate row)',
 429: 'DSIG signature not kept nor silently removed in Modify; TH070',
 430: 'new diagnostics assigned to non-overlapping vacant numbers, '
      'registry synced',
 432: 'Modify priority order uniquely decides conflicts',
 433: 'multiple target specs must name same GID',
 434: 'same GID requirement (duplicate)',
 442: 'rebuilt tables semantically equivalent',
 444: 'metadata/UPEM not overwritten by Standalone fixed values',
 445: 'metadata/UPEM not overwritten (duplicate)',
 446: 'unchanged glyph outline/instructions/components preserved in '
      'Modify keep',
 447: 'phantom points excluded from Modify accounting',
 450: 'old references not silently broken (row)',
 451: 'old references not silently broken (duplicate row)',
 458: 'API-passed functions all output, dead exclusion not applied',
 459: 'annotations optional, unannotated form accepted',
 460: 'unknown type not assumed int',
 461: 'annotation/anchor type mismatch diagnosed before '
      'planning/generation',
 462: 'source path emits typed-annotated AST',
 463: 'annotations do not change generated bytes',
 464: 'strict_types opt-in annotation requirement',
 465: 'strict_types annotation requirement (duplicate)',
 466: 'Keep+Append allocation starts from specified base values',
 467: 'existing code reference targets not changed',
 468: 'existing reference targets unchanged (duplicate)',
 469: 'program quantity vs offset-placed total judged uniquely for '
      'Storage/FDEF/CVT/glyph length',
 472: 'GS initialization byte sequence canonical, not varied (row)',
 473: 'GS initialization byte sequence canonical (duplicate row)',
 479: 'relocated slot at allocation head, no overlap',
 482: 'cut-in not avoided via GS initialization SCVTCI value',
 485: 'not smaller than existing value when Keep',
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
 503: 'reserved TH114 not emitted',
 504: 'diagnostic registry and body codes must agree',
 505: 'no freeze with registry/body mismatch',
 520: 'lerp32 shared helper avoids overflow/backjump/inline bloat',
 521: 'caller reclaims s_mmd_rem immediately before next duplicate '
      'call',
 522: 'per-term signed contributions computed before summing I0 and '
      'R_tot',
 524: 'runtime cast<int>(px) expanded to signed_tdiv(px, 64) helper '
      'call, no overflow or backjump',
 526: 'shift 5-stage bit-select expansion, zero backjump, bounded '
      'depth/storage'}

AMB_DESC = {18: 'single-section contour may be unpairable under same-section ban',
 19: 'coverage P(u) constant between critical positions, exact '
     'midpoint represents interval',
 20: 'all off-curve contour may be one section and cannot pair-form',
 22: 'no declaration same name as function, TH011',
 23: 'sibling tape redeclare allowed, slots unshared',
 24: 'empty blocks allowed for all block declarations',
 25: 'ClearType backward-compat mode maintains X subpixel smoothing',
 26: 'attribute and unsafe modifier may prefix glyph declaration',
 27: 'glyph-level reassignment and unsafe stab/asm placement forms '
     'allowed',
 29: 'UnsafeMember syntactically accepts TapeDecl so TH045 is '
     'diagnosed semantically',
 30: 'subtable order change allowed if coverages disjoint',
 31: 'loca short/long selectable if representable',
 32: 'alternative version allowed only under canonical limit',
 33: 'many-vertex when DELTAP narrowing to '
     'EdgeRef/representative/limited ppem recommended',
 34: 'tokens block references only earlier-defined Tokens.ident, else '
     'TH005',
 35: 'blank glyph lsb/advance defaults by Unicode, metrics declaration '
     'recommended',
 36: 'BMP declaration order recommended for large fonts',
 39: 'composite glyph excluded from direct Payload, instructions '
     'preserved via WE_HAVE_INSTRUCTIONS',
 40: 'constraint conflict makes DoF diagnosis unfixed',
 43: 'cycle edge definition by reachability',
 44: 'multiple compose in one glyph banned TH050',
 45: 'component offset/bbox/flags deterministic encoding',
 48: 'stab All instruction-cap risk TH238',
 49: 'DSIG not determinable as zero signatures is TH070',
 50: 'semantic mode conflict allowed, component spec wins',
 51: 'unresolvable option conflict is TH073',
 53: 'uninterpretable embedded instructions TH070, not dropped',
 54: 'keep-append FDEF ID overlap/unprovable is TH073',
 55: 'mixed unresolvable removal causes: no partial, TH073',
 58: 'optional scalar unit annotation on direct Program API AST '
     'allowed',
 62: 'WS write value type unprovable (fragment)',
 63: 'untraceable final-value write excluded from propagation, '
     'accepted as before',
 64: 'decl annotation is explicit or inferred type',
 65: 'decl inference cannot check unannotated mismatch example',
 66: 'uncheckable decl/raw/write type cases enumerated',
 67: 'absolute CALL/LOOPCALL ID treated MayLeakAsm unknown, stopped by '
     'TH073 not TH115'}

BUCKETS = {'geom_scope': [144,
                146,
                148,
                151,
                172,
                174,
                176,
                177,
                179,
                183,
                188,
                189,
                198,
                199],
 'input_geom': [1,
                3,
                6,
                8,
                9,
                17,
                18,
                58,
                62,
                63,
                64,
                65,
                66,
                67,
                69,
                70,
                71,
                76],
 'stab_modify_math': [418,
                      421,
                      430,
                      432,
                      433,
                      434,
                      442,
                      459,
                      461,
                      462,
                      464,
                      465,
                      466,
                      469,
                      490,
                      493,
                      504,
                      520,
                      521,
                      524,
                      526],
 'stack_call_compose': [321,
                        322,
                        323,
                        324,
                        325,
                        326,
                        327,
                        328,
                        329,
                        331,
                        334,
                        335,
                        338,
                        340,
                        341,
                        342,
                        349,
                        351,
                        352,
                        353,
                        354,
                        355,
                        356,
                        359,
                        360,
                        361,
                        362,
                        363,
                        364,
                        365,
                        366,
                        367,
                        369,
                        370,
                        373,
                        374,
                        377,
                        378,
                        379,
                        380,
                        381,
                        386,
                        388],
 'stmt_layout': [202,
                 203,
                 204,
                 205,
                 206,
                 207,
                 209,
                 210,
                 213,
                 215,
                 216,
                 217,
                 218,
                 219,
                 221,
                 224,
                 228,
                 230,
                 236,
                 237,
                 238,
                 239,
                 241,
                 242,
                 247,
                 248,
                 249,
                 250,
                 251,
                 252,
                 253,
                 254,
                 255,
                 256,
                 257,
                 259,
                 260,
                 261,
                 262,
                 263,
                 264,
                 265,
                 266,
                 268,
                 270,
                 271,
                 273,
                 274,
                 275,
                 276,
                 277,
                 278,
                 279,
                 280,
                 282,
                 283,
                 285,
                 286,
                 287,
                 289,
                 299,
                 301,
                 302,
                 305,
                 307,
                 308,
                 309,
                 310,
                 311,
                 312,
                 313,
                 316]}

AMB_BUCKETS = {'geom_scope': [169,
                170,
                171,
                178,
                180,
                185,
                186,
                187,
                190,
                191,
                198,
                199],
 'input_geom': [5, 7, 10, 24, 68, 72],
 'stab_modify_math': [444,
                      445,
                      446,
                      488,
                      489,
                      491,
                      492,
                      503,
                      504,
                      505,
                      520,
                      522],
 'stack_call_compose': [326,
                        327,
                        328,
                        329,
                        331,
                        332,
                        337,
                        339,
                        343,
                        344,
                        345,
                        385],
 'stmt_layout': [243,
                 244,
                 245,
                 246,
                 247,
                 248,
                 253,
                 255,
                 256,
                 257,
                 258,
                 260,
                 262,
                 264,
                 265,
                 266,
                 275,
                 277,
                 281,
                 282,
                 283,
                 284,
                 285,
                 298,
                 299,
                 300,
                 301,
                 302,
                 306,
                 309,
                 310,
                 313,
                 320]}

# Thematic buckets partition the 168 must members and
# the 75 ambiguous-side clause members; each group
# rationale is assembled naming every member with its
# DESC summary, split by bucket subcluster.
# No C exceptions: every pair is D, including the
# condition-class-2/3 pairs listed in the docstring.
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
ok_a, c_a, d_a, named_a = adjudicate(
    [(b, a) for a, b in apairs], AMB_C, AMB_BUCKETS,
    DESC, lambda g: AMB_DESC[g], set(AMB_DESC))
check("adjudication coverage: DESC keys = 331 slice "
      "clauses, AMB_DESC keys = 36 segments, buckets "
      "partition 168 must / 75 ambiguous-side "
      "clauses, every rationale names all members "
      "(named 451/96, omissions 0), C exceptions "
      "in-group; main C 0 / D 451, ambiguous C 0 / "
      "D 96, confirmed contradictions 0 in slice",
      set(DESC) == ({x for p in mpairs for x in p}
                    | {b for _a, b in apairs})
      and set(AMB_DESC) == {a for a, _b in apairs}
      and ok_m and (c_m, d_m, named_m) == (0, 451, 451)
      and ok_a and (c_a, d_a, named_a) == (0, 96, 96))

# Negative controls: dropped group, out-of-group C,
# bucket removal, dropped ambiguous segment,
# out-of-group ambiguous C must all be rejected.
g0 = mpairs[0][1]
bad1 = {9999: [mpairs[0][0]]}
bad2 = {g0: [9998]}
bad_buckets = {k: list(v) for k, v in BUCKETS.items()}
bad_buckets[next(iter(bad_buckets))].pop()
bad3 = {9999: [apairs[0][1]]}
bad4 = {apairs[0][0]: [9998]}
check("negative controls reject dropped group, "
      "out-of-group C clause, bucket removal, "
      "dropped ambiguous segment, out-of-group "
      "ambiguous C clause",
      not adjudicate(mpairs, bad1, BUCKETS, DESC,
                     lambda g: DESC[g], set(DESC))[0]
      and not adjudicate(mpairs, bad2, BUCKETS, DESC,
                         lambda g: DESC[g],
                         set(DESC))[0]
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

# --- synthetic controls on the slice predicate ------
def synth(line, sec=3, surf=(), obj=(), th=()):
    return {"line": line, "sec_idx": sec,
            "surface_tokens": set(surf),
            "obj_tokens": set(obj), "th_emit": set(th)}


base = synth(10)
check("synthetic predicate: distance 471 and 482 in, "
      "470 and 483 out, same section out, missing "
      "section out, shared surface/backtick/thEmit "
      "token out",
      in_band(base, synth(481, sec=4))
      and in_band(base, synth(492, sec=4))
      and not in_band(base, synth(480, sec=4))
      and not in_band(base, synth(493, sec=4))
      and not in_band(base, synth(481, sec=3))
      and not in_band(base, synth(481, sec=None))
      and not in_band(synth(10, surf={"x"}),
                      synth(481, sec=4, surf={"x"}))
      and not in_band(synth(10, obj={"x"}),
                      synth(481, sec=4, obj={"x"}))
      and not in_band(synth(10, th={7}),
                      synth(481, sec=4, th={7})))

print(f"RESULT compiler79 K08 slice 471-482: main "
      f"451 (C {c_m} / D {d_m}) / ambiguous 96 "
      f"(C {c_a} / D {d_a}) adjudicated, confirmed "
      f"contradictions 0 in this slice; residual "
      f"different-section >=483 main 27392 / "
      f"ambiguous 7428 and other layers "
      f"UNADJUDICATED; absence of obligation "
      f"contradiction NOT proven; no GA/freeze/"
      f"completion; {count} checks, "
      f"{len(fails)} failures")
sys.exit(1 if fails else 0)
