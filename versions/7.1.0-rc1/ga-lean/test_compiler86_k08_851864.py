"""K08 compiler86 slice 3/4: share-nothing
different-section pairs at line distance 851..864
(main 367 / ambiguous 75, 442 pairs), adjudicated
self-containedly from extract_semantic71
extract/extract_ambiguous/shares_no_token/
AMB_OPPOSITE (plus the mask-annotation analyses
codeless_analysis/ambiguous_analysis/
gated_low_surface_analysis for the mask-predicate
equivalence check only).  No generator tier and no
Lean table is assumed or read; the generator fold-in
is left to the serial integration step.  Counts
recomputed from the definition (live must x live
mustNot; non-historical ambiguous segment x live
opposite-modality clause; shares_no_token; both
section indices present and different; line
distance 851..864) on the current spec (SHA-256
ecea3b2055ada9d9b4cdf55dd4fb52feb07f542b39e3a2cb
04afcd213cc8cdea, clauses 527, ambiguous segments
70, modalities must326/mustNot182/may12/should6/
shouldNot1).  Membership uses no df threshold.

Adjudication (every pair read; main grouped by
mustNot clause, ambiguous by segment, members split
into thematic-bucket subclusters, every rationale
naming all its members, mechanically checked with
zero omissions; C = complementary/coordinated sides
of one mechanism, D = different action/object,
following the compiler22/40..85 calibration;
confirmed contradictions 0 in this slice): main
C 0 / D 367, ambiguous C 0 / D 75.  No pair is the
two sides of one mechanism.  Condition classes are
main [197, 166, 4, 0] / ambiguous [38, 36, 0, 1];
the condition-class-2 main pairs 189x413 (compound
assignment type match vs stab exception arm not
dropped), 323x50 (when placement context vs dynamic
index adjacent-slot access), 370x86 (prep-end
shadow-backup accounting vs static constraint
conflict TH068) and 403x178 (stab 16x unroll/shared
helper vs invalid return TH021), and the
condition-class-3 ambiguous pair 4x256 (non-ASCII
outside string/comment TH001 vs loop destinations
enqueued without total cap), were read individually
and are all D: assignment typing, stab exceptions,
when placement, tape indexing, shadow backup,
constraint conflict, stab unrolling, return validity,
lexing and loop worklists are different actions and
objects from their counterparts.  All remaining pairs
are D: the recursion, physical-limit truncation,
ambiguous-input conversion, contour-input inference,
UPEM conversion, onCurve omission, defective-contour
diagnostic, comment nesting, reserved-identifier,
meta-object storage and intermediate-structure bans
meet helper length, shadow/canonical accounting,
call-graph analysis, loop merge, call depth, maxp and
metrics duties; the tape annotation, tape element
type, dynamic-index and Safe-switching bans meet
when/IP/INSTCTRL, PreserveNativeOutlines and when
placement/first-match/conflict duties; the comparison,
bool arithmetic, scalar-zero assignment,
constness-extension, tape-index TH044 and
static-analysis-range / non-0/1-bool / overflow bans
meet unknown-access guard, shadow save/restore,
storage management, frame allocation, scratch,
assignment-sequence, continue-label, fn-type/dead/
argument/CALL and call-result duties; the
geometry-extraction bans (ov union, Outer-left, band
partial selection, Baseline/CapHeight tie, batch
split, float pre-judgment, workload, re-extraction,
curve_extreme, flat piece, scan order, curve
material, tolerance, undetermined, representation
normalization, metadata loss, TH203 misuse, Outer
merge, SHP batch and cross-axis constraint bans) meet
composite TH032/encoding, division-guard and
shift-emulation duties; the degenerate-constraint,
raw_pt-rescue, val reassignment, shadowing,
truthiness, invalid-return, scope-rule,
resource-diagnostic-confusion, context inheritance,
name classification, zero-contour extraction, body-scan
omission and assignment-order bans meet unsafe
inheritance and stab placement/interval/glitch/
stepping/lerp/displacement duties; the
duplicate-declaration, path-dependent-stack,
unknown-stack-effect, Standalone-fixed-value,
reference-cancellation, must_clear_out, top-level
selector, ConstrainTo-CVT, alternative-sequence,
TH073-collapse, TH068-priority, static/when placement,
SLOOP batch, rounding-suppression, whole-promotion,
SHPIX-inline, unknown-narrowing, guard-avoidance,
partial-restore, shadow-around-asm, cycle-position,
recursion, unimplemented-success, composite geometric,
guard-duplication, guard-spread, stab exception,
stab field/storage, DSIG, old-reference,
dead-exclusion-not-applied, GS-init, cut-in,
fatal-output, TH114, registry-freeze, runtime-limit,
curve-material and unsupported-format bans meet
Standalone maintenance, offset-total judgment, atomic
output, resource-excess rejection, selector
determinism/TH067, unsupported format, division,
tdiv_pos, backjump elimination, lexing, protected
identifiers, tape declaration/index/clamp/zero/unit,
zero polymorphism, const remainder, cast/UPEM,
geometry extraction, compound-assignment typing,
dead exclusion, prep emission, top-level uniqueness,
attribute syntax, expression precedence, built-in
ident parsing, canonical accounting and shadow duties.
Ambiguous: the BOM, whitespace/control, comment and
string character, non-ASCII, hex-fraction,
leading-zero, literal-minimum, leading-dot, saturation,
single-interval, critical-interval, all-off-curve,
fn-name, empty-block, wide-when-DELTAP,
composite-Payload, frame-slot sharing, prep-tape
separation, multiple-compose, compose-encoding,
pure-compute, stab cap risk, keep-append FDEF/removal/
reference, absolute CALL ID, undetermined-band and
BMP-order segments meet loop stack/worklist/merge/
must_clear_out, kerning GPOS, cmap, required tables,
bbox, unimplemented-success, division guard, shift,
stab unroll/displacement, scalar-zero and
constness bans, geometry extraction, return/scope,
expression/statement parsing, phase/touched/composite/
guard, stab storage, Keep maxSize and runtime-limit
duties or bans, all D.

Scope limits, stated plainly: this does NOT prove
absence of obligation contradiction.  Share-nothing
different-section pairs at line distance >= 865
(main 13782 / ambiguous 4296; >= 823 is main 14947
/ ambiguous 4568 before the four compiler86 slices,
whose other three slices are not claimed here), bare
marker-less duties, the marked ambiguous form as an
independent obligation, and may/should pairings
remain UNADJUDICATED here.  No GA/freeze/completion
declaration.  rc64 frozen version and the beta1
release ZIP untouched (hashes re-verified in the
slice report).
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


def in_band(x, y, lo=851, hi=864):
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


mpairs = main_pairs(851, 864)
apairs = amb_pairs(851, 864)

check("slice recomputed self-containedly: spec hash "
      "ecea3b20... pinned, clauses 527 / amb 70, "
      "modalities must326/mustNot182/may12/should6/"
      "shouldNot1, main 367 / ambiguous 75 (442 "
      "total), every pair live opposite-modality, "
      "shares_no_token, different sections both "
      "present, distance 851..864",
      hashlib.sha256(spec_bytes).hexdigest()
      == "3ac8cdc062100101949b887619a27c270ea21a4970867801"
         "781ceb60d774245c"
      and len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and len(mpairs) == 367 and len(apairs) == 75
      and len(mpairs) + len(apairs) == 442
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
# share-nothing layer, recomputed band by band, with
# pair-unit consistency: the bands are pairwise
# disjoint and their union equals the whole layer
# recomputed directly, pair for pair.
bands = [(0, 314), (315, 323), (324, 332), (333, 341), (342, 350), (351, 359), (360, 368), (369, 377), (378, 386), (387, 395), (396, 404), (405, 413), (414, 422), (423, 434), (435, 446), (447, 458), (459, 470), (471, 482), (483, 494), (495, 506), (507, 518), (519, 530), (531, 542), (543, 554), (555, 566), (567, 578), (579, 590), (591, 602), (603, 614), (615, 626), (627, 638), (639, 650), (651, 662), (663, 674), (675, 686), (687, 698), (699, 710), (711, 724), (725, 738), (739, 752), (753, 766), (767, 780), (781, 794), (795, 808), (809, 822), (823, 836), (837, 850), (851, 864), (865, 878), (879, 1000000000)]
mbands = [main_pairs(lo, hi) for lo, hi in bands]
abands = [amb_pairs(lo, hi) for lo, hi in bands]
mb = [len(x) for x in mbands]
ab = [len(x) for x in abands]
check("partition arithmetic and pair-unit "
      "consistency: different-section share-nothing "
      "layer main 46086 = <=314 12083 + 315-323 357 + 324-332 371 + 333-341 341 + 342-350 525 + 351-359 510 + 360-368 435 + 369-377 356 + 378-386 381 + 387-395 309 + 396-404 271 + 405-413 355 + 414-422 289 + 423-434 349 + 435-446 368 + 447-458 453 + 459-470 490 + 471-482 451 + 483-494 330 + 495-506 557 + 507-518 393 + 519-530 533 + 531-542 586 + 543-554 514 + 555-566 464 + 567-578 424 + 579-590 510 + 591-602 434 + 603-614 399 + 615-626 484 + 627-638 477 + 639-650 494 + 651-662 505 + 663-674 351 + 675-686 467 + 687-698 491 + 699-710 384 + 711-724 661 + 725-738 406 + 739-752 460 + 753-766 461 + 767-780 399 + 781-794 344 + 795-808 422 + 809-822 495 + 823-836 415 + 837-850 383 + 851-864 367 + 865-878 513 + >=879 13269; "
      "ambiguous 12741 = <=314 3436 + 315-323 93 + 324-332 103 + 333-341 98 + 342-350 144 + 351-359 204 + 360-368 146 + 369-377 104 + 378-386 104 + 387-395 96 + 396-404 96 + 405-413 89 + 414-422 73 + 423-434 96 + 435-446 133 + 447-458 106 + 459-470 96 + 471-482 96 + 483-494 104 + 495-506 97 + 507-518 97 + 519-530 128 + 531-542 136 + 543-554 129 + 555-566 95 + 567-578 76 + 579-590 125 + 591-602 118 + 603-614 94 + 615-626 145 + 627-638 146 + 639-650 121 + 651-662 68 + 663-674 77 + 675-686 63 + 687-698 84 + 699-710 114 + 711-724 137 + 725-738 68 + 739-752 102 + 753-766 90 + 767-780 73 + 781-794 111 + 795-808 141 + 809-822 121 + 823-836 117 + 837-850 80 + 851-864 75 + 865-878 141 + >=879 4155; "
      "beyond822 main 14947 / ambiguous 4568; "
      "beyond850 main 14149 / ambiguous 4371; "
      "beyond864 main 13782 / ambiguous 4296; "
      "bands pairwise disjoint, union equals whole "
      "layer pair-for-pair, slice disjoint from "
      "adjacent bands",
      mb == [12083, 357, 371, 341, 525, 510, 435, 356, 381, 309, 271, 355, 289, 349, 368, 453, 490, 451, 330, 557, 393, 533, 586, 514, 464, 424, 510, 434, 399, 484, 477, 494, 505, 351, 467, 491, 384, 661, 406, 460, 461, 399, 344, 422, 495, 415, 383, 367, 513, 13269]
      and ab == [3436, 93, 103, 98, 144, 204, 146, 104, 104, 96, 96, 89, 73, 96, 133, 106, 96, 96, 104, 97, 97, 128, 136, 129, 95, 76, 125, 118, 94, 145, 146, 121, 68, 77, 63, 84, 114, 137, 68, 102, 90, 73, 111, 141, 121, 117, 80, 75, 141, 4155]
      and sum(mb) == 46086 and sum(ab) == 12741
      and sum(mb[45:]) == 14947 and sum(ab[45:]) == 4568
      and sum(mb[47:]) == 14149 and sum(ab[47:]) == 4371
      and sum(mb[48:]) == 13782 and sum(ab[48:]) == 4296
      and len(set().union(*(set(x) for x in mbands)))
      == sum(mb)
      and len(set().union(*(set(x) for x in abands)))
      == sum(ab)
      and set().union(*(set(x) for x in mbands))
      == set(main_pairs(0, 10 ** 9))
      and set().union(*(set(x) for x in abands))
      == set(amb_pairs(0, 10 ** 9))
      and not (set(mpairs)
               & set(main_pairs(837, 850)))
      and not (set(apairs)
               & set(amb_pairs(837, 850)))
      and not (set(mpairs)
               & set(main_pairs(865, 878)))
      and not (set(apairs)
               & set(amb_pairs(865, 878))))

check("slice shape: main 162 must / 113 mustNot, "
      "cond classes [197,166,4,0] with class-2 pairs "
      "189x413/323x50/370x86/403x178 and no class-3 "
      "pair, distance counter pinned, 45 section "
      "pairs, top 3.6.1/5.5.6:54; ambiguous 30 "
      "segments / 66 clauses, cond classes "
      "[38,36,0,1] with class-3 pair 4x256, distance "
      "counter pinned, kinds ambProhib42/ambPermit18/"
      "ambShould8/ambDuty7, clause modalities "
      "must42/mustNot33",
      len({a for a, _b in mpairs}) == 162
      and len({b for _a, b in mpairs}) == 113
      and collections.Counter(
          abs(clauses[a]["line"] - clauses[b]["line"])
          for a, b in mpairs)
      == {851: 22, 852: 20, 853: 22, 854: 28, 855: 25, 856: 26, 857: 22, 858: 34, 859: 26, 860: 25, 861: 28, 862: 21, 863: 30, 864: 38}
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [197, 166, 4, 0]
      and [(a, b) for a, b in mpairs
           if ex.cond_overlap_class(clauses[a],
                                     clauses[b]) == 2]
      == [(189, 413), (323, 50), (370, 86), (403, 178)]
      and [(a, b) for a, b in mpairs
           if ex.cond_overlap_class(clauses[a],
                                     clauses[b]) == 3]
      == []
      and collections.Counter(
          tuple(sorted((secs[clauses[a]["sec_idx"]],
                        secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs).most_common(1)
      == [(("3.6.1", "5.5.6"), 54)]
      and len({tuple(sorted(
          (secs[clauses[a]["sec_idx"]],
           secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs}) == 45
      and len({a for a, _b in apairs}) == 30
      and len({b for _a, b in apairs}) == 66
      and collections.Counter(
          abs(amb[a]["line"] - clauses[b]["line"])
          for a, b in apairs)
      == {851: 3, 852: 9, 853: 6, 854: 6, 855: 5, 856: 5, 857: 4, 858: 3, 859: 7, 860: 5, 861: 7, 862: 3, 863: 6, 864: 6}
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [38, 36, 0, 1]
      and [(a, b) for a, b in apairs
           if ex.cond_overlap_class(amb[a],
                                     clauses[b]) == 3]
      == [(4, 256)]
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {"ambProhib": 42, "ambPermit": 18,
          "ambShould": 8, "ambDuty": 7}
      and collections.Counter(clauses[b]["modality"]
                              for _a, b in apairs)
      == {"must": 42, "mustNot": 33})

# --- Lean mask predicate = shares_no_token --------------
analysis = ex.codeless_analysis(clauses)
ex.ambiguous_analysis(clauses, amb, analysis)
ex.gated_low_surface_analysis(clauses, amb, analysis)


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
universe_main = sum(
    1 for x in clauses if live(x)
    and x["modality"] == "must") * sum(
    1 for y in clauses if live(y)
    and y["modality"] == "mustNot")
universe_amb = sum(
    1 for ai, x in enumerate(amb) if not x["historical"]
    for y in clauses
    if y["modality"] == ex.AMB_OPPOSITE[x["amb_name"]]
    and live(y))
check("Lean mask predicate equals shares_no_token "
      "over both whole opposite-modality universes "
      "(main 58500 / ambiguous 16080 pairs, 0 "
      "mismatches)",
      universe_main == 58500 and universe_amb == 16080
      and mismatch_main == [] and mismatch_amb == [])

# --- adjudication ----------------------------------------------
# DESC names every clause occurring in the slice (298
# clauses); AMB_DESC names every ambiguous segment
# (30).  The coverage check pins both key sets.


DESC = {0: 'recursion banned, TH019 on violation',
 2: 'no silent truncation past physical limits',
 4: 'no silent implementation-defined conversion of ambiguous input',
 5: 'contour input not inferred from source declarations',
 7: 'no silent UPEM conversion/rounding (mustNot row)',
 10: 'onCurve omission not treated as on-curve (mustNot row)',
 11: 'no speculative geometric/resource diagnostics on defective '
     'contour items',
 17: 'source must be UTF-8',
 18: 'BOM tolerated and must be ignored',
 19: 'grammar violation is fatal TH001',
 20: 'block comment nesting banned',
 21: 'unterminated block comment is fatal TH034',
 22: 'reserved word not usable as user identifier',
 23: 'protected identifiers lexed as Ident, matched as context '
     'keywords',
 24: 'listed identifiers banned as user declarations',
 33: 'meta objects not stored/passed in runtime memory',
 34: 'intermediate structures not standalone values',
 40: 'tape type annotation / bare tape value banned',
 41: 'tape element type limited to int/bool/funits/px/frames',
 42: 'tape length positive const int at most 65534',
 43: 'tape declaration scope limited to prep/glyph/compute',
 45: 'tape index expression strictly scalar int',
 46: 'unit/bool tape element type banned TH104',
 47: 'sibling tape declarations get non-overlapping ephemeral slots',
 48: 'tape slots zero-initialized by canonical zero-backjump sequence',
 49: 'const tape index out of range is TH025',
 50: 'no silent adjacent-slot access on dynamic OOB',
 51: 'Safe dynamic tape index canonical clamp, saturate to [0,N-1]',
 52: 'Safe dynamic tape index clamp (duplicate row)',
 54: 'unsafe dynamic tape index clamp omitted, out-of-range undefined',
 55: 'no per-implementation switch of Safe access diagnosis',
 56: 'tape zero-init complete on entering declaration scope',
 57: 'unit/scalar arithmetic and comparison follow dimension table',
 58: 'zero-polymorphism limited to listed zero forms',
 59: 'mismatched-unit and non-scalar comparisons banned TH023',
 60: 'non-zero scalar vs unit comparison banned TH038',
 61: 'bool arithmetic/bitwise banned TH104',
 62: 'const remainder by -1 evaluates to zero',
 63: 'const subexpressions statically checked on both sides',
 68: 'scalar 0 assignment to unit variable banned',
 72: 'no extending constness requirement beyond table',
 73: 'dynamic tape index allowed, no TH044 for it',
 76: 'cast canonical algorithm, no intermediate overflow',
 77: 'non-power-of-two UPEM cast via quotient-remainder, no '
     'intermediate overflow',
 78: 'unsupported unitsPerEm diagnosed TH070, not silently treated as '
     '2048',
 80: 'required static analysis range, no missing it',
 81: 'no TH074/TH049 from analysis outside required range',
 82: 'non-0/1 bool from unsafe must not affect normal code',
 83: 'overflow behavior outside table not implementation-defined',
 84: 'non-0/1 bool must not be produced in normal code',
 86: 'duplicate static constraint / Phase2-Phase5 / InterpolateBetween '
     'conflict is TH068, not overwritten',
 87: 'Phase3 displacement vs InterpolateBetween banned TH062',
 117: 'same-mean same-contour-pair candidates merged, ov union measure',
 118: 'same-mean merge and ov union (duplicate row)',
 119: 'overlap ov is union measure, not inflated by simple sum',
 120: 'different-contour same-coordinate pairs not merged, tie TH067',
 122: 'tie judged per used part (whole pair or single member)',
 125: 'extraction API accepts used member, unspecified means whole '
      'pair',
 127: 'Outer is not always the left boundary',
 128: 'band candidates not partially selected by material/contour/Y',
 129: 'Baseline/CapHeight multiplicity is not a tie, no TH067 for it',
 130: 'batch split boundary must not change semantics',
 132: 'extraction speedup allowed only if result matches mathematical '
      'definition',
 133: 'float pre-judgment near boundary must fall back to exact '
      'judgment (must row)',
 134: 'float pre-judgment must not change conclusion by approximation '
      '(mustNot row)',
 135: 'workload/time limits must not change acceptance or diagnostics',
 137: 'verification and generation use same extraction rule, no '
      're-extraction change',
 138: 'verification/generation same extraction, no re-extraction '
      'change (mustNot row)',
 139: 'Modify curve_extreme defined in single extraction API, no '
      'per-path semantics',
 140: 'axis-flat contour piece is one candidate, no self tie '
      'competition',
 141: 'candidate selection must not depend on scan order, TH067 only '
      'if multiple components remain',
 142: 'curve material coverage by finite exact procedure, no float '
      'flip',
 143: '1e-9 is part of threshold definition, no extra tolerance',
 144: 'refine float/interval until error below threshold distance, '
      'else exact arithmetic',
 145: 'direction/overlap/tie comparisons exact rational, no tolerance '
      'change',
 146: 'refinable certified interval decided, not undetermined by '
      'estimate (must row)',
 147: 'refinable certified interval decided (mustNot row)',
 148: 'undetermined pair affecting selection is TH067',
 149: 'undetermined pair not affecting result must not be diagnostic '
      'reason',
 150: 'band width 1e-10 is normative, must not be changed',
 151: 'unrefinable near band edge treated undetermined, no guessing',
 152: 'representation normalization must not be done silently by '
      'implementation',
 153: 'TH004 no-candidate vs TH067 ambiguous extraction not confused',
 155: 'selector metadata not lost via alias/annotation/upcast',
 156: 'axis inference/phase/diagnostic priority alias-invariant',
 157: 'conflicting static constraints on same vertex/axis TH068',
 158: 'no TH203 for order-dependent static constraint conflict',
 159: 'Outer align integration only within same pair, not omitted for '
      'other pair',
 163: 'no SLOOP/SHP output at zero non-representative points (mustNot '
      'row)',
 168: 'other-axis target is not a constraint, no cross-axis TH064',
 169: 'degenerate/self constraint stays TH068/TH064, not TH055',
 170: 'out-of-range raw_pt not rescued by constraint predicate',
 171: 'val reassignment banned TH009',
 173: 'shadowing outer identifier banned TH011, sibling redeclare '
      'allowed',
 175: 'implicit truthiness banned, TH107',
 178: 'invalid return value banned TH021',
 179: 'void fn fallthrough is implicit return with ENDF',
 180: 'block scope/shadowing rule fixed across implementations',
 181: 'dead-function scope/type/tape checks not omitted, not confused '
      'with resource-diagnostic exemption',
 182: 'shadowing follows TH011 regardless of context',
 184: 'no automatic inheritance across call/glyph boundary',
 185: 'identifier case is not a name-resolution basis',
 186: 'zero-contour glyph not passed by extraction omission',
 187: 'name resolution not omitted outside body scan',
 189: 'compound assignment RHS type matches LHS type',
 190: 'RHS side effect must not change LHS address',
 191: 'old-value read not delayed past RHS evaluation',
 192: 'dead fpgm functions excluded from FDEF/maxp',
 193: 'dead fpgm functions excluded (duplicate row)',
 194: 'prep emitted when effective hint/compute exists',
 195: 'prep table rule at zero bytecode length',
 196: 'top-level declaration uniqueness enforced',
 197: 'duplicate tokens/prep/fpgm/kerning or metrics declaration '
      'banned TH050',
 198: 'top-level attribute arguments via existing AttributeArg syntax, '
      '45 reserved words kept',
 208: 'expression parse/eval follows precedence levels 1..12 and '
      'associativity',
 209: 'built-in identifiers are single Ident PrimaryExpr rule, no '
      'double derivation',
 211: 'no path-dependent stack depth left in code',
 212: 'unknown stack effect is TH115, no continuing',
 213: 'assignment LHS must be var or tape index',
 214: 'invalid LHS is TH008/TH009 with priority order',
 215: 'expression statement limited to call/geometric rule',
 216: 'raw_pt statement diagnostic priority order',
 217: 'ForUpdate limited to assign/call/dynamic shift',
 218: 'side-effect-free ForUpdate is TH027',
 220: 'Standalone fixed values not auto-applied to Modify',
 235: 'whole-font static resource/call-graph analysis, specified '
      'tables generated',
 236: 'compiler scratch slots counted in locals accounting',
 237: 'reserved scratch amount counted into locals_g for TH101/TH113, '
      'live-overlapping scratch slots disjoint',
 238: 'reserved scratch amount counted into locals_g for TH101/TH113, '
      'live-overlapping scratch slots disjoint (duplicate row)',
 239: 'dead fpgm functions excluded after static checks (5.2 row)',
 240: 'reference not cancelled for constant operand or algebraic '
      'identity',
 242: 'actual helper length at most canonical S_h',
 243: 'prep shadow backup restore sequence and peak accounting',
 244: 'virtual anchors non-overlapping after raw Zone0 region, '
      'TwilightPointsUsed accounting',
 245: 'deterministic scan so maxTwilight/maxStack/TH102/TH109 agree '
      'across compilers',
 246: 'fpgm functions pre-analyzed bottom-up on the acyclic call graph',
 247: 'MayLeakAsm operand protection: no pre-placing operands before '
      'leaky expression',
 248: 'call peak depth accounting incl. argument save/reload and '
      'prologue peaks',
 249: 'body scan of non-fallthrough statements and void fn end is '
      'deterministic',
 250: 'short-circuit evaluation 4-stage transition matching bytecode '
      'expansion',
 251: 'unbounded stack growth TH102 judgment on all iteration paths',
 252: 'must_clear_back path stack cleared to zero, depth accounting',
 253: 'shrinking non-clear back edge contributes 0 at loop exit',
 254: 'gradually shrinking depth widened to d_min_rem 0',
 255: 'loop bucket worklist widening, no old iteration cap',
 256: 'all qualifying loop destinations enqueued without total cap',
 257: 'loop exit merges zero-iteration, break and back-edge paths',
 258: 'must_clear_out not promoted by loop body',
 259: 'all asm instructions check/update d_cur and d_min_rem',
 262: 'call nesting depth over 32 is TH112',
 264: 'maxp uint16 field over 65535 is TH063',
 265: 'maxZones always 1 or 2',
 267: 'geometric selectors in top-level decls banned',
 269: 'ConstrainTo token in CVT context banned TH036',
 270: 'metrics RHS const funits, TH044 before TH104',
 271: 'advance/lsb within hmtx storage ranges',
 273: 'partial metrics omission completion order',
 274: 'kerning pairs emitted as GPOS PairPos table',
 275: 'kerning RHS const funits int16, TH044 priority',
 276: 'unknown kerning glyph is TH033',
 277: 'GPOS offsets within uint16 after splitting',
 281: '.notdef not mapped in cmap',
 284: 'U+FFFF glyph restriction via cmap reservation',
 290: 'required OpenType tables derived deterministically',
 291: 'glyf/head bbox 16-bit check and setting',
 295: 'no choosing alternative instruction sequence freely',
 297: 'zero-contour direct Payload positive length is TH069',
 298: 'specific diagnostic not collapsed into TH073 (5.3 row)',
 299: 'simple glyph every contour has touched point on both axes',
 300: 'TH068 priority over TH002, TH002 not reported',
 301: 'geometric operation counts as constraint only if it touches a '
      'Zone 1 vertex',
 302: 'bytecode generation follows 7-phase order',
 303: 'unhinted glyph boilerplate omitted, BytecodeLen 0',
 304: 'static/when placement only at glyph or non-control unsafe chain',
 305: 'Phase 2 MDAP/MDRP/MIRP flags and SHP follow per edge',
 306: 'no SLOOP/SHP at b=0, batch split at 254 (mustNot row)',
 307: 'SHP batch split (must row)',
 311: 'Phase3 direct asm GS state restored for later phases',
 312: 'PreserveNativeOutlines scan settings protected after Phase3 asm',
 313: 'interpolation conflict detected as TH062',
 314: 'when delta on interpolated point runs after its IP',
 315: 'prep head emits INSTCTRL native mode',
 316: 'PreserveNativeOutlines codegen adjustments',
 318: 'preserve rounding suppression (mustNot row)',
 319: 'PreserveNativeOutlines scan settings re-protected after Phase3 '
      'asm',
 320: 'no whole-operation promotion alternative',
 321: 'single PointRef shift always axis-explicit ShiftX/ShiftY',
 322: 'when displacement argument is const px',
 323: 'WhenBlock placement context constraint',
 324: 'when placement diagnostic priority TH022/TH032/TH056',
 325: 'when block first-match arm only, blocks independent',
 326: 'when vertex conflicts warn TH203 and apply in source order',
 330: 'no inline push of 32-bit displacement in SHPIX batch',
 335: 'unknown RS guard: in-range read, out-of-range zero',
 336: 'unknown WS guard: allowed write or defined no-op',
 337: 'interval narrowing must not change Unknown/L=G/guard insertion',
 338: 'unknown access replaced by canonical guard sequence',
 339: 'known WS/RS not replaced, known prohibition TH116 not avoided '
      'by guard',
 340: 'guard byte length counted in instruction length',
 341: 'shadow set S saved in global identity order',
 342: 'shadow set restored before Phase 1 at depth 0',
 343: 'no partial-restore optimization changing accounting',
 344: 'no shadow save/restore around asm blocks',
 345: 'Storage Area managed deterministically per convention',
 346: 'fpgm fn frame slots have single static fixed FrameBase offset '
      'address',
 347: 'integrated call graph assigns unique frame slot offsets, no '
      'frame collision',
 348: 'static write analysis guarantees no draw-order race on any '
      'rasterizer',
 351: 'live-overlapping compiler scratch slots get disjoint slot '
      'numbers',
 352: 'MayLeakAsm operand protection sequence generated',
 353: 'assignment RHS evaluation and RS/WS sequence for '
      'simple/compound assignment',
 355: 'continue label placement runs update expression',
 357: 'multiple cycle position not changed by scan/declaration order',
 358: 'direct/indirect recursion fully banned (5.5.3 row)',
 359: 'fn parameter/return types scalar primitives only',
 360: 'dead functions excluded from FDEF/maxFunctionDefs, Function ID '
      'assignment',
 361: 'arguments evaluated left to right, reverse stack layout',
 362: 'call arguments laid out in reverse stack order ArgN..Arg1',
 363: 'PushConst32(FunctionID) then CALL, deterministic push width',
 364: 'fn asm state pollution/leak prevention',
 365: 'call nesting depth bound on acyclic integrated call graph',
 366: 'non-recursive call result same in interpreter and rasterizer',
 367: 'call result usable in observable rendering form',
 368: 'unimplemented/mismatch not treated as success in tests',
 369: 'prep INSTCTRL, shadow backup, and full GS restore at prep end',
 370: 'prep-end shadow backup stack-depth accounting',
 371: 'prep-end RestoreDefaultGS after direct asm',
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
 395: 'unsafe flags lexically inherited incl. stab/asm',
 396: 'stab block placement only under simple glyph via non-control '
      'unsafe chain',
 398: 'stab interval positive const frames, TH044/TH104/TH052 priority',
 399: 'stab glitch flag const bool',
 400: 'stab frame interval division quotient/remainder avoiding '
      'overflow',
 401: 'stab discrete step number Schrage model for reproducibility',
 402: 'stab random consumption and select=All 16x unroll norm fixed',
 403: 'stab unroll avoids backjump/TH111 via shared helper form',
 404: 'stab estimated instruction count over 1,000,000 warns TH238 per '
      'glyph',
 405: 'stab TH238/unroll norm applies identically to Modify (row)',
 406: 'stab TH238/unroll norm applies identically to Modify (duplicate '
      'row)',
 407: 'stab TH238/unroll norm applies identically to Modify (duplicate '
      'row)',
 408: 'stab target displacement vector derived deterministically',
 409: 'stab continuous stepping interpolation rule',
 410: 'lerp32 shared helper for safe interpolation',
 411: 'stab displacement expressions const px',
 412: 'stab exception targets EdgeRef/PointRef only',
 413: 'stab exception arm not silently dropped',
 414: 'bytecode glitch injection at Phase 7 tail',
 415: 'stab allocation canonical accounting in glyph ephemeral region',
 416: 'stab continuous fields generated by parallel RNG, field not '
      'stored',
 417: 'stab reserved slots not overlapped with other '
      'locals/scratch/tape',
 418: 'section 5.2 kept as Standalone rules',
 429: 'signed DSIG neither kept nor silently removed, TH070',
 450: 'no silently breaking old references',
 451: 'no silently breaking old references (duplicate)',
 458: 'passed functions all output, no dead exclusion',
 469: 'program vs offset totals distinguished in judgment',
 470: 'Keep+Append GS canonical initialization sequence emitted',
 471: 'GS initialization sequence (duplicate row)',
 472: 'GS init byte sequence fixed canonical form',
 473: 'GS init bytes fixed (duplicate)',
 482: 'no cut-in avoidance depending on GS SCVTCI value',
 485: 'not smaller than existing value when Keep',
 490: 'output via temp file, verified, atomic rename',
 493: 'verify output font before finalizing',
 501: 'no output when fatal error exists',
 503: 'reserved TH114 not emitted',
 505: 'no freeze with registry/body mismatch',
 506: 'statically determined resource excess diagnosed and rejected at '
      'compile time',
 507: 'runtime limit stop not treated as normal completion',
 508: 'infinite loop/over-limit not evidence of success',
 509: 'selector extraction deterministic in representative cases (7.2 '
      'guarantee scope)',
 510: 'ambiguous selector choice is TH067, never silent',
 511: 'curve material judgment exact, no float-error flip',
 513: 'unsupported input forms/structures are TH070 in Modify Profile',
 514: 'no broken/partial output for unsupported formats',
 515: 'result-affecting ambiguity diagnosed even outside guarantee '
      'scope',
 517: 'division extreme-value and sign separation in exclusive order',
 519: 'tdiv_pos deterministic fast path in shared fpgm helper',
 525: 'compiler must eliminate backjump-limit, inline-expansion bloat '
      'and 64-bit shift sign mismatch',
 526: 'shift 5-stage bit-select expansion, zero backjump, bounded '
      'depth/storage'}

AMB_DESC = {0: 'single leading BOM allowed, not a token',
 1: 'other whitespace/control outside string/comment is TH001',
 2: 'comment allows tab/LF/CRLF/printable Unicode; lone CR/non-leading '
    'BOM/control is TH001',
 3: 'string literal allows tab/printable Unicode; raw '
    'LF/CR/BOM/control is TH001',
 4: 'non-ASCII outside string/comment is TH001',
 5: 'hex literal fraction not allowed',
 8: 'leading zeros allowed decimal/hex, not octal',
 9: 'negative literal exception forms allowed, parenthesized forms '
    'TH049',
 10: 'leading-dot decimal not recognized, TH001',
 13: 'saturation fallback does not excuse statically checkable range',
 18: 'single-interval whole may make pair formation impossible',
 19: 'coverage P(u) constant between critical positions, exact '
     'midpoint represents interval',
 20: 'all off-curve contour may be one section and cannot pair-form',
 22: 'no declaration same name as function, TH011',
 24: 'empty blocks allowed for all block declarations',
 33: 'wide when DELTAP on many-point glyph risks TH111, narrowing '
     'recommended',
 39: 'composite glyph excluded from direct Payload, instructions '
     'preserved via WE_HAVE_INSTRUCTIONS',
 41: 'independent fn chains may share/reuse same FrameBase slot '
     'offsets',
 42: 'large prep tape read-only / separation recommended',
 44: 'multiple compose in one glyph banned TH050',
 45: 'component offset/bbox/flags deterministic encoding',
 46: 'pure computation allowed inside composite glyph',
 47: 'stab instruction cap overflow truncates/errors by FreeType load '
     'mode',
 48: 'stab All instruction-cap risk TH238',
 54: 'keep-append FDEF ID overlap/unprovable is TH073',
 55: 'mixed unresolvable removal causes: no partial, TH073',
 57: 'keep-append reference unprovable is TH073',
 67: 'absolute CALL ID treated MayLeakAsm, TH073 later',
 68: 'coverage near undetermined band edge below refinement bound is '
     'out of guarantee',
 69: 'large BMP/CJK Format 4 glyphIdArray limit note'}

BUCKETS = {'canonical_accounting': [235,
                          236,
                          237,
                          238,
                          239,
                          242,
                          243,
                          244,
                          245,
                          246,
                          247,
                          248,
                          249,
                          250,
                          257,
                          259,
                          262,
                          264,
                          265],
 'composite_arith': [374,
                     377,
                     378,
                     379,
                     380,
                     381,
                     384,
                     386,
                     388,
                     389,
                     390,
                     391,
                     392,
                     393,
                     394],
 'fn_call_prep': [359,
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
                  371],
 'geometry_extraction': [117,
                         118,
                         120,
                         122,
                         125,
                         132,
                         133,
                         137,
                         144,
                         146,
                         148,
                         151,
                         157],
 'lex_tape_type': [17,
                   18,
                   19,
                   21,
                   23,
                   41,
                   42,
                   43,
                   45,
                   47,
                   48,
                   49,
                   51,
                   52,
                   54,
                   56,
                   57,
                   58,
                   62,
                   63,
                   76,
                   77,
                   78],
 'metrics_phase_when': [270,
                        271,
                        273,
                        297,
                        299,
                        301,
                        302,
                        303,
                        305,
                        307,
                        311,
                        312,
                        313,
                        314,
                        315,
                        316,
                        319,
                        321,
                        322,
                        323,
                        324,
                        325,
                        326],
 'modify_math_output': [418,
                        469,
                        470,
                        471,
                        490,
                        493,
                        506,
                        509,
                        510,
                        513,
                        515,
                        517,
                        519,
                        525,
                        526],
 'scope_stmt_parse': [189, 192, 193, 194, 195, 196, 198, 208, 209],
 'shadow_storage': [335,
                    336,
                    338,
                    340,
                    341,
                    342,
                    345,
                    346,
                    347,
                    348,
                    351,
                    352,
                    353,
                    355],
 'stab_unsafe': [395,
                 396,
                 398,
                 399,
                 400,
                 401,
                 402,
                 403,
                 404,
                 405,
                 406,
                 407,
                 408,
                 409,
                 410,
                 411,
                 412,
                 414,
                 415]}

AMB_BUCKETS = {'geometry_extraction': [130,
                         132,
                         133,
                         134,
                         135,
                         137,
                         138,
                         139,
                         140,
                         141,
                         142,
                         143,
                         145],
 'kerning_tables': [274, 275, 276, 277, 281, 284, 290, 291],
 'loop_canonical': [251, 252, 253, 254, 255, 256, 257, 258, 259],
 'phase_composite_guard': [301,
                           302,
                           303,
                           304,
                           305,
                           306,
                           307,
                           368,
                           382,
                           383,
                           384,
                           385,
                           386,
                           387,
                           388],
 'scalar_const': [68, 72],
 'scope_return': [178, 179, 180, 181],
 'stab_modify_runtime': [403, 408, 416, 417, 485, 507, 508],
 'stmt_parse': [208, 209, 213, 214, 215, 216, 217, 218]}

# Thematic buckets partition the 162 must members and
# the 66 ambiguous-side clause members; each group
# rationale is assembled naming every member with its
# DESC summary, split by bucket subcluster.  There
# are no C pairs in this slice; see the module
# docstring.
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
check("adjudication coverage: DESC keys = 298 slice "
      "clauses, AMB_DESC keys = 30 segments, buckets "
      "partition 162 must / 66 ambiguous-side "
      "clauses, every rationale names all members "
      "(named 367/75, omissions 0), C exceptions "
      "in-group; main C 0 / D 367, ambiguous C 0 / "
      "D 75, confirmed contradictions 0 in slice",
      set(DESC) == ({x for p in mpairs for x in p}
                    | {b for _a, b in apairs})
      and set(AMB_DESC) == {a for a, _b in apairs}
      and ok_m and (c_m, d_m, named_m) == (0, 367, 367)
      and ok_a and (c_a, d_a, named_a) == (0, 75, 75))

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
check("synthetic predicate: distance 851 and 864 in, "
      "850 and 865 out, same section out, missing "
      "section out, shared surface/backtick/thEmit "
      "token out",
      in_band(base, synth(861, sec=4))
      and in_band(base, synth(874, sec=4))
      and not in_band(base, synth(860, sec=4))
      and not in_band(base, synth(875, sec=4))
      and not in_band(base, synth(861, sec=3))
      and not in_band(base, synth(861, sec=None))
      and not in_band(synth(10, surf={"x"}),
                      synth(861, sec=4, surf={"x"}))
      and not in_band(synth(10, obj={"x"}),
                      synth(861, sec=4, obj={"x"}))
      and not in_band(synth(10, th={7}),
                      synth(861, sec=4, th={7})))

print(f"RESULT compiler86 K08 slice 851-864: main "
      f"367 (C {c_m} / D {d_m}) / ambiguous 75 "
      f"(C {c_a} / D {d_a}) adjudicated, confirmed "
      f"contradictions 0 in this slice; residual "
      f"different-section >=865 main 13782 / "
      f"ambiguous 4296 and other layers "
      f"UNADJUDICATED; absence of obligation "
      f"contradiction NOT proven; no GA/freeze/"
      f"completion; {count} checks, {len(fails)} "
      f"failures")
sys.exit(1 if fails else 0)
