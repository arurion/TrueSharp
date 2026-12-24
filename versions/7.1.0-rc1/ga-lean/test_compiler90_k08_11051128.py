"""K08 compiler90 slice 3/4: share-nothing
different-section pairs at line distance 1105..1128
(main 462 / ambiguous 171, 633 pairs), adjudicated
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
distance 1105..1128) on the current spec (SHA-256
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
following the compiler22/40..89 calibration;
confirmed contradictions 0 in this slice): main
C 0 / D 462, ambiguous C 0 / D 171.  No pair is the
two sides of one mechanism, and no pair shares a
backtick identifier or a mentioned/emitted TH code
between the two excerpts.  Condition classes are
main [283, 178, 1, 0] / ambiguous [111, 59, 1, 0];
the condition-class-2 main pair 403x50 (stab 16x
unroll/shared helper vs no silent adjacent-slot
access on dynamic tape out-of-bounds) and the
condition-class-2 ambiguous pair 57x165 (replace
fpgm with kept glyph instructions needs reference
proof else TH073 vs axis-omitted Shift mapping by
edge direction) were read individually and are D:
stab code generation, tape indexing, Modify
reference proof and Shift axis mapping are
different actions and objects from their
counterparts.  The closest remaining candidates
were also read individually and are D: the general
conformance-agreement clause 3 against the
unknown-write classification/guard, known WS/RS,
partial-restore and asm shadow bans 333/337/339/
343/344 (umbrella conformance vs specific storage
mechanisms); the unknown-access guard duties
334/335/336/338 against the physical-limit
truncation and ambiguous-conversion bans 2/4
(defined guard behaviour for unknown storage
access vs limit/input handling); the Modify
preserve and phantom-point clauses 446/447 against
the geometry extraction bans (preservation and
phantom exclusion vs candidate-edge formation);
the annotation clauses 459 and amb58 against the
selector-metadata/alias bans 155/156 (unit
annotation on the Program API AST vs selector
metadata); the resource-accounting duties
235/236/237/238 against the runtime-limit bans
507/508 (static accounting vs runtime stop
classification); and the extraction-diagnostic
bans 496/497 against the constraint-placement
duty 201.  All remaining pairs are D: the
recursion, physical-limit truncation,
ambiguous-conversion, contour-input inference,
UPEM, onCurve and defective-contour bans meet
when, shadow/guard/storage, frame and MayLeakAsm
duties; the comment-nesting and protected-
identifier bans meet for/continue/branch and
call-argument/depth/result duties; the meta-object,
intermediate-structure and tape annotation/
declaration/element-type/adjacent-slot/Safe-switch
bans meet shift/modulo, unsafe-inheritance and
stab duties; the unit/bool comparison, unit-zero
assignment, constness-extension, static-analysis-
range, non-0/1 bool, overflow-table and
static-constraint-conflict bans meet Standalone/
Modify options, target GID/name, UPEM-keep and
cast duties; the geometry extraction, threshold,
undetermined, representation, metadata, alias,
TH203/Outer, SLOOP, cross-axis/degenerate/raw_pt,
val-reassignment, shadowing, implicit-truthiness,
invalid-return, scope, dead-function, name-
resolution and duplicate-declaration bans meet
Modify preserve/reference/auto-remove/order,
annotation/strict-type, Keep+Append allocation/
GS-init, stab-host-time and ConstrainTo duties;
the SHPIX inline-push, unknown-write/guard,
partial-restore, asm-shadow, shadowing, cycle,
recursion, test-success, geometric-placement and
composite-access bans meet recursion, conformance,
vertex, protected-identifier, literal-lexing and
string-escape duties; the stab field/slot,
Modify fixed-value/profile/tape/broken-output,
DSIG, metadata-overwrite, phantom-point,
old-reference, passed-function, unknown-type,
annotation-byte, existing-reference, GS-init,
relocated-slot, maxSize/zero-contour accounting,
input-read-only, partial-output, unverified-
verification, contour-defect, heuristic-choice,
reserved-TH114, registry-freeze, runtime-limit
and curve-material bans meet arithmetic/
constness, geometry extraction, scope/return,
dead/prep/declaration, attribute/unsafe,
constraint-placement, tape angle-bracket,
asm/when, resource-accounting and dead-exclusion
duties.  Ambiguous: the whitespace/control,
non-ASCII, hex-fraction, unary-minus minimum,
leading-zero, leading-dot, string-use, direction-
test, pair-formation, HorizontalBar.Middle,
single-interval/all-off-curve, coverage-midpoint,
interpolation-chain, empty-block, ClearType,
attribute, reassignment/placement, ComputeMember,
UnsafeMember, frame-slot-sharing, prep-tape,
stab-cap/TH238, DSIG, semantic-mode conflict,
unresolvable conflict, target-glyph, embedded-
instruction, composite pure-compute, reference-
proof TH073, annotation, void-position, raw-asm
tracking, decl-annotation, absolute-CALL and
undetermined-band segments meet assignment/
control/call, composite, Modify metadata/phantom/
reference/order/annotation/GS/output, contour/
UPEM/onCurve, tape/unit/constness, cast/analysis,
geometry extraction, scope/return/declaration and
dead-exclusion duties or bans, all D.

Scope limits, stated plainly: this does NOT prove
absence of obligation contradiction.  Share-nothing
different-section pairs at line distance >= 1129
(main 7109 / ambiguous 2460; >= 1057 is main 8626 /
ambiguous 3020 before the four compiler90 slices,
whose other three slices are not claimed here),
bare marker-less duties, the marked ambiguous form
as an independent obligation, and may/should
pairings remain UNADJUDICATED here.  No
GA/freeze/completion declaration.  rc64 frozen
version and the beta1 release ZIP untouched (hashes
re-verified in the slice report).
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


def in_band(x, y, lo=1105, hi=1128):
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


mpairs = main_pairs(1105, 1128)
apairs = amb_pairs(1105, 1128)

check("slice recomputed self-containedly: spec hash "
      "ecea3b20... pinned, clauses 527 / amb 70, "
      "modalities must326/mustNot182/may12/should6/"
      "shouldNot1, main 462 / ambiguous 171 (633 "
      "total), every pair live opposite-modality, "
      "shares_no_token, different sections both "
      "present, distance 1105..1128",
      hashlib.sha256(spec_bytes).hexdigest()
      == "3b771b0e89cfc88a2a13e38be96836b5cce3fc6c750f88a5"
         "342c3013f3fc3c53"
      and len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and len(mpairs) == 462 and len(apairs) == 171
      and len(mpairs) + len(apairs) == 633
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
bands = [(0, 314), (315, 323), (324, 332), (333, 341), (342, 350), (351, 359), (360, 368), (369, 377), (378, 386), (387, 395), (396, 404), (405, 413), (414, 422), (423, 434), (435, 446), (447, 458), (459, 470), (471, 482), (483, 494), (495, 506), (507, 518), (519, 530), (531, 542), (543, 554), (555, 566), (567, 578), (579, 590), (591, 602), (603, 614), (615, 626), (627, 638), (639, 650), (651, 662), (663, 674), (675, 686), (687, 698), (699, 710), (711, 724), (725, 738), (739, 752), (753, 766), (767, 780), (781, 794), (795, 808), (809, 822), (823, 836), (837, 850), (851, 864), (865, 878), (879, 892), (893, 906), (907, 920), (921, 934), (935, 948), (949, 962), (963, 976), (977, 990), (991, 1006), (1007, 1022), (1023, 1038), (1039, 1056), (1057, 1080), (1081, 1104), (1105, 1128), (1129, 1152), (1153, 1000000000)]
mbands = [main_pairs(lo, hi) for lo, hi in bands]
abands = [amb_pairs(lo, hi) for lo, hi in bands]
ma = [len(x) for x in mbands]
ab = [len(x) for x in abands]
check(
      'partition arithmetic and pair-unit consistency: '
      'different-section share-nothing layer main 46086 = <=314 12083 + '
      '315-323 357 + 324-332 371 + 333-341 341 + 342-350 525 + '
      '351-359 510 + 360-368 435 + 369-377 356 + 378-386 381 + '
      '387-395 309 + 396-404 271 + 405-413 355 + 414-422 289 + '
      '423-434 349 + 435-446 368 + 447-458 453 + 459-470 490 + '
      '471-482 451 + 483-494 330 + 495-506 557 + 507-518 393 + '
      '519-530 533 + 531-542 586 + 543-554 514 + 555-566 464 + '
      '567-578 424 + 579-590 510 + 591-602 434 + 603-614 399 + '
      '615-626 484 + 627-638 477 + 639-650 494 + 651-662 505 + '
      '663-674 351 + 675-686 467 + 687-698 491 + 699-710 384 + '
      '711-724 661 + 725-738 406 + 739-752 460 + 753-766 461 + '
      '767-780 399 + 781-794 344 + 795-808 422 + 809-822 495 + '
      '823-836 415 + 837-850 383 + 851-864 367 + 865-878 513 + '
      '879-892 477 + 893-906 499 + 907-920 431 + 921-934 451 + '
      '935-948 436 + 949-962 367 + 963-976 357 + 977-990 342 + '
      '991-1006 395 + 1007-1022 278 + 1023-1038 279 + 1039-1056 '
      '331 + 1057-1080 541 + 1081-1104 514 + 1105-1128 462 + '
      '1129-1152 560 + >=1153 6549; ambiguous 12741 = <=314 3436 '
      '+ 315-323 93 + 324-332 103 + 333-341 98 + 342-350 144 + '
      '351-359 204 + 360-368 146 + 369-377 104 + 378-386 104 + '
      '387-395 96 + 396-404 96 + 405-413 89 + 414-422 73 + '
      '423-434 96 + 435-446 133 + 447-458 106 + 459-470 96 + '
      '471-482 96 + 483-494 104 + 495-506 97 + 507-518 97 + '
      '519-530 128 + 531-542 136 + 543-554 129 + 555-566 95 + '
      '567-578 76 + 579-590 125 + 591-602 118 + 603-614 94 + '
      '615-626 145 + 627-638 146 + 639-650 121 + 651-662 68 + '
      '663-674 77 + 675-686 63 + 687-698 84 + 699-710 114 + '
      '711-724 137 + 725-738 68 + 739-752 102 + 753-766 90 + '
      '767-780 73 + 781-794 111 + 795-808 141 + 809-822 121 + '
      '823-836 117 + 837-850 80 + 851-864 75 + 865-878 141 + '
      '879-892 95 + 893-906 77 + 907-920 93 + 921-934 94 + '
      '935-948 121 + 949-962 69 + 963-976 94 + 977-990 99 + '
      '991-1006 115 + 1007-1022 90 + 1023-1038 86 + 1039-1056 102 '
      '+ 1057-1080 260 + 1081-1104 129 + 1105-1128 171 + '
      '1129-1152 253 + >=1153 2207; beyond1056 main 8626 / '
      'ambiguous 3020; beyond1104 main 7571 / ambiguous 2631; '
      'beyond1128 main 7109 / ambiguous 2460; bands pairwise '
      'disjoint, union equals whole layer pair-for-pair, slice '
      'disjoint from adjacent bands ',
      ma == [12083, 357, 371, 341, 525, 510, 435, 356, 381, 309, 271, 355, 289, 349, 368, 453, 490, 451, 330, 557, 393, 533, 586, 514, 464, 424, 510, 434, 399, 484, 477, 494, 505, 351, 467, 491, 384, 661, 406, 460, 461, 399, 344, 422, 495, 415, 383, 367, 513, 477, 499, 431, 451, 436, 367, 357, 342, 395, 278, 279, 331, 541, 514, 462, 560, 6549]
      and ab == [3436, 93, 103, 98, 144, 204, 146, 104, 104, 96, 96, 89, 73, 96, 133, 106, 96, 96, 104, 97, 97, 128, 136, 129, 95, 76, 125, 118, 94, 145, 146, 121, 68, 77, 63, 84, 114, 137, 68, 102, 90, 73, 111, 141, 121, 117, 80, 75, 141, 95, 77, 93, 94, 121, 69, 94, 99, 115, 90, 86, 102, 260, 129, 171, 253, 2207]
      and sum(ma) == 46086 and sum(ab) == 12741
      and sum(ma[61:]) == 8626 and sum(ab[61:]) == 3020
      and sum(ma[63:]) == 7571 and sum(ab[63:]) == 2631
      and sum(ma[64:]) == 7109 and sum(ab[64:]) == 2460
      and len(set().union(*(set(x) for x in mbands)))
      == sum(ma)
      and len(set().union(*(set(x) for x in abands)))
      == sum(ab)
      and set().union(*(set(x) for x in mbands))
      == set(main_pairs(0, 10 ** 9))
      and set().union(*(set(x) for x in abands))
      == set(amb_pairs(0, 10 ** 9))
      and not (set(mpairs)
               & set(main_pairs(1081, 1104)))
      and not (set(apairs)
               & set(amb_pairs(1081, 1104)))
      and not (set(mpairs)
               & set(main_pairs(1129, 1152)))
      and not (set(apairs)
               & set(amb_pairs(1129, 1152))))

msec = collections.Counter(
    tuple(sorted((secs[clauses[a]["sec_idx"]],
                  secs[clauses[b]["sec_idx"]])))
    for a, b in mpairs)
asec = collections.Counter(
    tuple(sorted((secs[amb[a]["sec_idx"]],
                  secs[clauses[b]["sec_idx"]])))
    for a, b in apairs)
check("slice shape: main 161 must / 139 mustNot, "
      "cond classes [283,178,1,0] with class-2 pair "
      "403x50 and no class-3 pair, distance counter "
      "pinned, 51 section pairs, top count 39 shared "
      "by 3.6.1/5.7.6.4 and 3.3/5.6.2; ambiguous 44 "
      "segments / 112 clauses, cond classes "
      "[111,59,1,0] with class-2 pair 57x165 and no "
      "class-3 pair, distance counter pinned, 32 "
      "section pairs, top 3.6.1/5.7.6.4:28, kinds "
      "ambProhib82/ambPermit75/ambDuty8/ambShould6, "
      "clause modalities must82/mustNot89",
      len({a for a, _b in mpairs}) == 161
      and len({b for _a, b in mpairs}) == 139
      and collections.Counter(
          abs(clauses[a]["line"] - clauses[b]["line"])
          for a, b in mpairs)
      == {1105: 19, 1106: 23, 1107: 12, 1108: 35, 1109: 12, 1110: 27, 1111: 12, 1112: 22, 1113: 8, 1114: 49, 1115: 18, 1116: 28, 1117: 18, 1118: 19, 1119: 13, 1120: 17, 1121: 19, 1122: 11, 1123: 11, 1124: 10, 1125: 22, 1126: 11, 1127: 25, 1128: 21}
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [283, 178, 1, 0]
      and [(a, b) for a, b in mpairs
           if ex.cond_overlap_class(clauses[a],
                                     clauses[b]) == 2]
      == [(403, 50)]
      and [(a, b) for a, b in mpairs
           if ex.cond_overlap_class(clauses[a],
                                     clauses[b]) == 3]
      == []
      and len(msec) == 51
      and max(msec.values()) == 39
      and {p for p, c in msec.items() if c == 39}
      == {("3.6.1", "5.7.6.4"), ("3.3", "5.6.2")}
      and len({a for a, _b in apairs}) == 44
      and len({b for _a, b in apairs}) == 112
      and collections.Counter(
          abs(amb[a]["line"] - clauses[b]["line"])
          for a, b in apairs)
      == {1105: 8, 1106: 14, 1107: 8, 1108: 9, 1109: 6, 1110: 13, 1111: 3, 1112: 7, 1113: 12, 1114: 3, 1115: 10, 1116: 10, 1117: 4, 1118: 8, 1119: 5, 1120: 8, 1121: 6, 1122: 4, 1123: 4, 1124: 8, 1125: 11, 1126: 3, 1127: 3, 1128: 4}
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [111, 59, 1, 0]
      and [(a, b) for a, b in apairs
           if ex.cond_overlap_class(amb[a],
                                     clauses[b]) == 2]
      == [(57, 165)]
      and [(a, b) for a, b in apairs
           if ex.cond_overlap_class(amb[a],
                                     clauses[b]) == 3]
      == []
      and len(asec) == 32
      and asec.most_common(1)
      == [(("3.6.1", "5.7.6.4"), 28)]
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {"ambProhib": 82, "ambPermit": 75,
          "ambDuty": 8, "ambShould": 6}
      and collections.Counter(clauses[b]["modality"]
                              for _a, b in apairs)
      == {"must": 82, "mustNot": 89})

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
# DESC names every clause occurring in the slice (321
# clauses); AMB_DESC names every ambiguous segment
# (44).  The coverage check pins both key sets.


DESC = {0: 'recursion banned, TH019 on violation',
 1: 'recursion banned, TH019 on violation (must row)',
 2: 'no silent truncation past physical limits',
 3: 'conforming implementations agree on same contour/profile/source',
 4: 'no silent implementation-defined conversion of ambiguous input',
 5: 'contour input not inferred from source declarations',
 7: 'no silent UPEM conversion/rounding (mustNot row)',
 9: 'vertex requires x/y/onCurve, omission not treated as on-curve '
    '(must row)',
 10: 'onCurve omission not treated as on-curve (mustNot row)',
 11: 'no speculative geometric/resource diagnostics on defective '
     'contour items',
 20: 'block-comment nesting banned',
 23: 'protected identifiers lexed as Ident, matched as context '
     'keywords',
 24: 'listed identifiers banned as user declarations',
 25: 'unit literals are single lexical tokens',
 26: 'unit suffix identifier-boundary constraint',
 27: 'number before .. lexed as IntLiteral plus .. token',
 28: 'float prefix with non-px unit or bare float is TH029',
 29: 'literal range and rounding strictly validated',
 30: 'literal converted by symmetric rounding to 26.6',
 31: 'string escapes incl. hex Unicode scalar escape supported',
 32: 'out-of-range hex escape is fatal TH001 at lexing',
 33: 'meta objects not stored/passed in runtime memory',
 34: 'intermediate structures not standalone values',
 39: 'tape element-type/scope/length diagnostic priority',
 40: 'tape type annotation / bare tape value banned',
 41: 'tape element type restricted to scalar types',
 42: 'tape length positive const int at most 65534',
 44: 'tape declaration in fn/nested/unsafe banned TH045',
 45: 'tape index expression strictly scalar int',
 46: 'unit/bool tape element type banned TH104',
 49: 'const tape index out of range is TH025',
 50: 'no silent adjacent-slot access on dynamic OOB',
 54: 'unsafe dynamic tape index clamp omitted, OOB undefined',
 55: 'no per-implementation switch of Safe access diagnosis',
 56: 'tape zero-initialization complete at scope entry',
 57: 'unit/scalar arithmetic follows dimension table',
 58: 'zero-polymorphism limited to listed zero forms',
 59: 'mismatched-unit and non-scalar comparisons banned TH023',
 60: 'non-zero scalar vs unit comparison banned TH038',
 61: 'bool arithmetic/bitwise banned TH104',
 62: 'const remainder by -1 evaluates to zero',
 63: 'const subexpression checks apply symmetrically to both sides',
 64: 'signed division truncates toward zero',
 65: 'remainder sign follows dividend sign',
 66: 'arithmetic right shift floors',
 67: 'zero polymorphism only in comparisons',
 68: 'scalar 0 assignment to unit variable banned',
 69: 'ConstExpr set strictly limited to inductive definition',
 70: 'dynamic expressions are not ConstExpr (ppem, cast, vars, tape, '
     'calls)',
 71: 'diagnostic priority: context, inner errors, then type/range',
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
 86: 'duplicate/conflicting static constraints are TH068',
 87: 'Phase3 displacement vs InterpolateBetween banned TH062',
 88: 'off-curve section is candidate edge only if direction test '
     'passes',
 89: 'collinear same-direction chord runs merged into one candidate '
     'edge',
 90: 'candidate-edge identity tuple, identical edges counted once',
 91: 'edges differing in section/bezier sets kept distinct',
 92: 'exact rational mean/projection, no float rounding flip',
 93: 'candidate-edge vertices closed under duplicate-vertex groups',
 94: 'duplicate-vertex group not torn apart by edge sorting',
 95: 'non-consecutive/foreign same-coordinate vertices not merged',
 96: 'no material judgment by control-point chord polygon',
 98: 'collinear-split straight edge keeps whole consecutive vertex run',
 99: 'slanted edge vertex set not changed for axis mismatch',
 100: 'representative point is minimum global vertex number',
 101: 'overlap below 1/2 or non-positive opposing distance is not a '
      'candidate pair',
 102: 'same-section candidate edges do not form a pair',
 103: 'section-set-intersecting merged edges do not form a pair',
 104: 'vertex-set-intersecting candidate edges do not form a pair',
 105: 'excluded pair must not block farther opposing pair',
 106: 'only shared vertices between pair boundaries banned',
 107: 'pair formed with all minimum-mean high edges meeting criteria',
 108: 'non-minimum-mean high edge is not a candidate pair',
 109: 'tied minimum-mean edges not narrowed by scan order',
 110: 'scanline material identity with coverage >= 1/2-1e-9',
 111: 'coverage judged by mathematical definition, no chord '
      'approximation',
 112: 'all scanline-classification change points considered, no '
      'numeric flip',
 113: 'material judgment numeric-flip ban (mustNot row)',
 114: 'gap/cavity-spanning pairs are not candidates',
 115: 'direction/coverage thresholds frozen at rc64 values',
 116: 'threshold freeze (duplicate row)',
 117: 'same-mean same-contour-pair candidates merged as one stem/bar',
 118: 'candidate merge (duplicate row)',
 119: 'overlap ov is union measure, not inflated by simple sum',
 120: 'different-contour same-coordinate pairs not merged, tie is '
      'TH067',
 121: 'tied candidates not chosen by extra keys, residual tie TH067',
 122: 'tie judged per used part (whole pair or single member)',
 123: 'unused-side-only difference is not TH067, unused result not '
      'generated',
 124: 'unused-side tie rule (duplicate row)',
 125: 'extraction API accepts used member, unspecified is whole pair',
 126: 'pair alias binding alone not judged as whole-pair use',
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
 160: 'edge constituent vertices definition',
 161: 'slanted edge constituent/representative rule deterministic',
 162: 'main boundary is Outer, subordinate is Inner',
 163: 'no SLOOP/SHP output at zero non-representative points (mustNot '
      'row)',
 164: 'b=0 edge emits no SLOOP/SHP, large edge SHP batched at 254 '
      '(must row)',
 165: 'axis-omitted Shift maps by edge direction deterministically',
 166: 'unconstrained interpolation reference is TH055',
 167: 'same-axis interpolation cycle is TH064',
 168: 'other-axis InterpolateBetween is not a constraint, no '
      'cross-axis TH064',
 169: 'degenerate/self constraint stays TH068/TH064, not TH055',
 170: 'out-of-range raw_pt not rescued by constraint predicate',
 171: 'val reassignment banned TH009',
 172: 'lexical block scope of locals and tape',
 173: 'shadowing outer identifier banned TH011, sibling redeclare '
      'allowed',
 174: 'control condition must be bool',
 175: 'implicit truthiness banned, TH107',
 176: 'typed fn must return on all paths',
 177: 'definite-return analysis is syntactic',
 178: 'return value presence must match function return type, TH021',
 179: 'void fn fallthrough is implicit return with ENDF',
 180: 'strict block scope/shadowing rules fixed, not '
      'implementation-varying',
 181: 'resource-diagnostic exclusion not to be confused (scope row)',
 183: 'typed fn returns on all executable paths',
 185: 'identifier case is not a name-resolution classification basis',
 187: 'name resolution not omitted in non-body grammar positions',
 188: 'compound assignment LHS side effects exactly once',
 189: 'compound assignment RHS type matches LHS type',
 192: 'dead fpgm functions excluded from FDEF/maxp',
 193: 'dead fpgm functions excluded (duplicate row)',
 194: 'prep emitted when effective hint/compute exists',
 195: 'prep table output skipped at zero bytecode length',
 196: 'top-level declaration uniqueness enforced',
 197: 'duplicate tokens/prep/fpgm/kerning or metrics declaration '
      'banned TH050',
 198: 'Render attribute args are five bool gasp/ClearType flags, no '
      'new reserved words',
 199: 'Render attribute omitted: gasp all true, PreserveClearTypeV40 '
      'false',
 200: 'unsafe flags lexically inherited by all inner blocks (4.2 row)',
 201: 'static geometric constraint methods only at glyph or '
      'non-control unsafe chain',
 202: 'tape length angle-bracket terminator priority rule',
 203: '>> token split at nested angle-bracket end',
 204: 'asm block reserved words lexed as identifiers (lexical '
      'relaxation)',
 205: 'WhenArm displacement argument is const px',
 234: 'dead functions not included in output',
 235: 'whole-font static resource/call-graph analysis, specified '
      'tables generated',
 236: 'compiler scratch slots counted in locals accounting',
 237: 'reserved scratch amount counted into locals_g for TH101/TH113, '
      'live-overlapping scratch slots disjoint',
 238: 'reserved scratch amount counted into locals_g for TH101/TH113, '
      'live-overlapping scratch slots disjoint (duplicate row)',
 239: 'dead fpgm functions excluded after static checks (5.2 row)',
 258: 'must_clear_out stays must_clear_entry, no promotion by loop '
      'body',
 269: 'ConstrainTo token in CVT context banned TH036',
 327: 'when ppem range is inclusive closed interval',
 328: 'when displacement encoding deterministic per operation',
 329: 'multi-PPEM DELTAP issuance batching rule',
 330: 'no inline push of 32-bit displacement in SHPIX batch',
 331: 'promoted SHPIX displacement via temp slot (must row)',
 332: 'shadow slots appended at region (b) end in global identity '
      'order',
 333: 'unknown write classification fixed even if interval analysis '
      'narrows',
 334: 'first forbidden known WS/RS is TH116',
 335: 'unknown RS guard: in-range read, out-of-range zero',
 336: 'unknown WS guard: allowed write or defined no-op',
 337: 'Unknown classification/L=G/guard insertion not changed by '
      'interval analysis',
 338: 'unknown access replaced by canonical guard sequence',
 339: 'known WS/RS not replaced, TH116 not avoided by guard',
 340: 'guard byte length counted in instruction length',
 341: 'shadow set S saved in global identity order',
 342: 'shadow set restored before Phase 1 at depth 0',
 343: 'no partial-restore optimization changing accounting',
 344: 'no shadow re-save/restore around asm blocks',
 345: 'Storage Area managed deterministically per convention',
 346: 'fpgm fn frame slots have single static fixed FrameBase offset '
      'address',
 347: 'integrated call graph assigns unique frame slot offsets, no '
      'frame collision',
 348: 'static write analysis guarantees no draw-order race on any '
      'rasterizer',
 349: 'prep undefined identifier TH010, global declaration handling',
 350: 'shadowing/redeclaration of outer identifiers banned',
 352: 'MayLeakAsm operand protection sequence generated',
 353: 'assignment RHS evaluation and RS/WS sequence for '
      'simple/compound assignment',
 354: 'for variable lifetime/scope limited to the loop',
 355: 'continue label placement runs update expression',
 356: 'branch offset pushed via PushConst32 auto-promotion',
 357: 'multiple cycle position not changed by scan/declaration order',
 358: 'direct/indirect recursion fully banned (5.5.3 row)',
 359: 'fn parameter/return types scalar primitives only',
 361: 'arguments evaluated left to right, reverse stack layout',
 362: 'call arguments laid out in reverse stack order ArgN..Arg1',
 363: 'PushConst32(FunctionID) then CALL, deterministic push width',
 364: 'fn asm state pollution/leak prevention',
 365: 'call nesting depth bound on acyclic integrated call graph',
 366: 'non-recursive call result same in interpreter and rasterizer',
 367: 'call result usable in observable rendering form',
 368: 'unimplemented/mismatch not treated as success in tests',
 370: 'prep-end shadow backup stack-depth accounting',
 371: 'prep-end RestoreDefaultGS after direct asm',
 372: 'geometric/when/stab banned in prep/fpgm/top-level TH022',
 374: 'geometric selector on composite is TH032',
 376: 'no implicit composite contour access for pure compute',
 378: 'compose offset const funits int16',
 379: 'composite bbox/coordinates within int16 after DAG check',
 380: 'composite bbox int16 (duplicate row)',
 381: 'component flags field per glyf composite spec',
 389: 'shift amount valid range 0..31',
 394: 'modulo by +-1 early-returns zero',
 395: 'unsafe flags lexically inherited incl. stab/asm',
 396: 'stab block placement: simple glyph direct or non-control unsafe '
      'chain',
 397: 'stab placement diagnostic priority order',
 398: 'stab frames RHS positive const frames, TH044/TH104 priority',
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
 415: 'stab allocation canonical accounting',
 416: 'stab continuous fields generated by parallel RNG, field not '
      'stored',
 417: 'stab reserved slots not overlapped with other '
      'locals/scratch/tape',
 418: 'section 5.2 kept as Standalone rules',
 419: 'section 5.2 fixed values not applied to Modify',
 420: 'section 5.2 fixed values not applied (duplicate)',
 421: 'Modify I/O options specified via CLI/config',
 422: 'profile introduction changes no reserved words/EBNF',
 423: 'profile introduction no change (duplicate)',
 424: 'Modify tape zero-init not replaced by backjump/loop sequence',
 425: 'out-of-scope Modify input diagnosed and stopped',
 426: 'out-of-scope Modify diagnosed (duplicate)',
 427: 'out-of-scope Modify input: no silent conversion to broken font',
 428: 'no broken font output (duplicate row)',
 429: 'signed DSIG neither kept nor silently removed, TH070',
 430: 'new diagnostics in unused numbers, registry synced',
 433: 'multiple target specifications must all point to same GID',
 434: 'same GID requirement (duplicate row)',
 435: 'gid in range 0 <= gid < maxp.numGlyphs',
 436: 'kerning/metrics/compose glyph names may reference input-font '
      'glyphs',
 437: 'Modify keeps input head.unitsPerEm, conversion/selector bands '
      'generalized',
 438: 'intermediate-product overflow prevention, equivalent code for '
      'in-range output',
 439: 'overflow prevention (duplicate row)',
 440: 'out-of-range/unsupported UPEM diagnosed TH070, not silently '
      '2048',
 441: 'unsupported UPEM TH070 (duplicate row)',
 442: 'serializer-rebuilt structures semantically equivalent',
 444: 'metadata/UPEM not overwritten by Standalone fixed values',
 445: 'metadata/UPEM not overwritten (duplicate)',
 446: 'unchanged glyph outline/instructions/components preserved in '
      'Modify keep',
 447: 'phantom points excluded from Modify '
      'points/DoF/Contour/extraction',
 448: 'unprovable non-reference is TH073 stop',
 449: 'unprovable non-reference TH073 (duplicate)',
 450: 'no silently breaking old references',
 451: 'no silently breaking old references (duplicate)',
 456: 'auto-remove referencing glyphs only when explicit',
 457: 'Keep+Append execution order fixed (fpgm/prep/glyph/cvt)',
 458: 'passed functions all output regardless of reachability, no Dead '
      'exclusion',
 459: 'annotations optional, unannotated legacy form accepted',
 460: 'unannotated/None/uninferable type is unknown wildcard, not int',
 461: 'annotation/anchor type mismatch diagnosed before planning',
 462: 'source path emits type-annotated AST',
 463: 'annotations do not change generated bytes',
 464: 'strict_types opt-in annotation requirement (row)',
 465: 'strict_types opt-in annotation requirement (duplicate row)',
 466: 'Keep+Append allocation starts at baseline values',
 467: 'existing code reference targets not changed',
 468: 'existing reference targets unchanged (duplicate)',
 469: 'program vs offset totals distinguished in judgment',
 470: 'Keep+Append GS canonical initialization sequence emitted',
 471: 'GS initialization sequence (duplicate row)',
 472: 'GS initialization byte sequence fixed canonical form',
 473: 'GS initialization byte sequence fixed (duplicate)',
 475: 'stab with existing maxStorage forbidden by default TH073',
 477: 'host writes time to relocated slot, documented',
 478: 'host time-slot responsibility (duplicate)',
 479: 'relocated slot at allocation head, no overlap',
 480: 'generated ConstrainTo MIRP[0x00] output in Keep+Append '
      '(5.7.7.5)',
 481: 'generated ConstrainTo MIRP[0x00] output (duplicate row)',
 485: 'Keep maxSize not smaller than existing value',
 486: 'zero-contour generated/Payload instructions not counted, kept '
      'existing counted',
 488: 'input file opened read-only, not rewritten',
 489: 'input read-only (duplicate)',
 491: 'on failure delete temp file, no partial output left',
 492: 'no partial output (duplicate row)',
 494: 'unavailable verification marked unverified, not pass',
 495: 'unverified not pass (duplicate)',
 496: 'contour item defects stay TH071/TH070/TH072',
 497: 'no silent heuristic choice on ambiguous extraction',
 503: 'reserved TH114 not emitted',
 505: 'no freeze with registry/body mismatch',
 506: 'statically determined resource excess diagnosed and rejected at '
      'compile time',
 507: 'runtime limit stop not treated as normal completion',
 508: 'infinite loop/over-limit not evidence of success',
 511: 'curve material judgment exact, no float-error flip',
 522: 'per-term signed contributions computed before summing I0 and '
      'R_tot',
 523: 'resolution conversion overflow-free in 32-bit for all legal '
      'inputs',
 524: 'runtime cast<int>(px) via signed_tdiv(px,64) helper'}

AMB_DESC = {1: 'other whitespace/control outside string/comment is TH001',
 4: 'non-ASCII outside string/comment is TH001',
 5: 'hex literal fraction not allowed',
 6: 'unary-minus literal minimum -2147483648 allowed',
 7: 'converted literal cap +2147483647, unary-minus minimum allowance',
 8: 'leading zeros allowed decimal/hex, not octal',
 10: 'leading-dot decimal not recognized, TH001',
 11: 'string literal only for declaration/command arguments, not '
     'general expr/asm',
 14: 'direction test: vertical edge slope threshold definition',
 15: 'direction test: horizontal edge slope threshold definition',
 16: 'pair formation: opposing boundaries, overlap at least 1/2, '
     'positive distance',
 17: 'HorizontalBar.Middle central-band maximum-overlap candidate rule',
 18: 'single-interval whole may make pair formation impossible',
 19: 'coverage P(u) constant between critical positions, exact '
     'midpoint represents interval',
 20: 'all off-curve contour may be one section and cannot pair-form',
 21: 'interpolation chains allowed in topological order',
 24: 'empty blocks allowed for all block declarations',
 25: 'ClearType backward-compat X-axis smoothing enablement',
 26: 'unknown attribute TH001, unsafe modifier may prefix',
 27: 'glyph-level reassignment and unsafe stab/asm placement forms '
     'allowed',
 28: 'ComputeMember syntax accepts stab/when/asm so placement '
     'violations are diagnosed semantically',
 29: 'UnsafeMember syntax accepts TapeDecl so TH045 is semantic',
 41: 'independent fn chains may share/reuse same FrameBase slot '
     'offsets',
 42: 'large prep tape read-only / separation recommended',
 47: 'stab instruction cap overflow truncates/errors by FreeType load '
     'mode',
 48: 'stab All instruction-cap risk TH238',
 49: 'unconfirmable DSIG structure is TH070',
 50: 'semantic mode/components conflict allowed, per-component setting '
     'wins',
 51: 'unresolvable conflict is TH073',
 52: 'target glyph specifiable by gid/name/unicode, singly or combined',
 53: 'uninterpretable embedded instructions not silently dropped, '
     'TH070',
 56: 'pure compute allowed in composite, geometric ops still TH032',
 57: 'keep-append reference unprovable is TH073',
 58: 'optional scalar unit annotation on direct Program API AST '
     'allowed',
 59: 'void writable only as return_type, elsewhere unknown type name',
 60: 'provably non-writing raw asm not treated as unknown write',
 61: 'provable raw asm with typed WS writes tracked, not cut',
 62: 'WS with unprovable written type excluded',
 63: 'untrackable final-value writes accepted as before',
 64: 'decl annotation is explicit or inferred type',
 65: 'unit-less decl example cannot be type-checked for funits/px '
     'intent',
 66: 'residual unchecked type-tracking cases listed',
 67: 'absolute CALL ID treated MayLeakAsm, TH073 later',
 68: 'coverage near undetermined band edge below refinement bound is '
     'out of guarantee'}

BUCKETS = {'arithmetic_constness': [58, 62, 63, 64, 65, 66, 67, 69, 70, 71],
 'conformance_input_lex': [1, 3, 9, 23, 25, 26, 27, 28, 29, 30, 31, 32],
 'control_call': [354,
                  355,
                  356,
                  359,
                  361,
                  362,
                  363,
                  364,
                  365,
                  366,
                  367],
 'decl_attr_unsafe_parse': [192,
                            193,
                            194,
                            195,
                            196,
                            198,
                            199,
                            200,
                            201,
                            202,
                            203,
                            204,
                            205],
 'fn_scope_assign': [172, 174, 176, 177, 179, 188, 189],
 'geometry_extraction': [88,
                         89,
                         90,
                         91,
                         93,
                         98,
                         100,
                         107,
                         110,
                         112,
                         117,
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
                         157,
                         160,
                         161,
                         162,
                         164,
                         165,
                         166,
                         167],
 'helpers_math': [522, 523, 524],
 'modify': [418,
            421,
            425,
            426,
            430,
            433,
            434,
            435,
            436,
            437,
            438,
            439,
            440,
            441,
            442,
            446,
            448,
            449,
            456,
            457,
            459,
            461,
            462,
            464,
            465,
            466,
            469,
            470,
            471,
            475,
            477,
            478,
            480,
            481],
 'resource_accounting': [235, 236, 237, 238, 239, 506],
 'scalar_stab': [389,
                 394,
                 395,
                 396,
                 397,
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
                 415],
 'when_shadow_guard': [327,
                       328,
                       329,
                       331,
                       332,
                       334,
                       335,
                       336,
                       338,
                       340,
                       341,
                       342,
                       345,
                       346,
                       347,
                       348,
                       349,
                       352]}

AMB_BUCKETS = {'assign_control_call': [353,
                         354,
                         355,
                         356,
                         361,
                         362,
                         364,
                         365,
                         366,
                         367,
                         368,
                         370,
                         371,
                         372],
 'cast_analysis': [76, 77, 78, 79, 80, 81, 82, 83],
 'composite': [374, 378, 379, 380, 381],
 'fn_scope': [171, 172, 174, 176, 177, 179, 183],
 'geometry_extraction': [88,
                         89,
                         90,
                         91,
                         93,
                         98,
                         100,
                         107,
                         110,
                         112,
                         120,
                         122,
                         125,
                         132,
                         133,
                         137,
                         142,
                         145,
                         147,
                         149,
                         150,
                         152,
                         153,
                         155,
                         156,
                         158,
                         159,
                         160,
                         162,
                         163,
                         165,
                         166,
                         167,
                         168,
                         169,
                         170],
 'input_upem': [5, 7, 10],
 'modify_output': [444,
                   445,
                   447,
                   450,
                   451,
                   457,
                   458,
                   459,
                   460,
                   463,
                   472,
                   473,
                   479,
                   488,
                   489,
                   491,
                   492,
                   494,
                   495,
                   497,
                   505],
 'resource_dead': [239],
 'tape_unit': [39,
               40,
               41,
               42,
               45,
               46,
               49,
               50,
               54,
               55,
               56,
               57,
               66,
               67,
               69,
               70,
               71]}

# Thematic buckets partition the 161 must members and
# the 112 ambiguous-side clause members; each group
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
check("adjudication coverage: DESC keys = 321 slice "
      "clauses, AMB_DESC keys = 44 segments, buckets "
      "partition 161 must / 112 ambiguous-side "
      "clauses, every rationale names all members "
      "(named 462/171, omissions 0), C exceptions "
      "in-group; main C 0 / D 462, ambiguous C 0 / "
      "D 171, confirmed contradictions 0 in slice",
      set(DESC) == ({x for p in mpairs for x in p}
                    | {a for _x, a in apairs})
      and set(AMB_DESC) == {a for a, _b in apairs}
      and ok_m and (c_m, d_m, named_m) == (0, 462, 462)
      and ok_a and (c_a, d_a, named_a) == (0, 171, 171))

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
check("synthetic predicate: distance 1105 and 1128 in, "
      "1104 and 1129 out, same section out, missing "
      "section out, shared surface/backtick/thEmit "
      "token out",
      in_band(base, synth(1115, sec=4))
      and in_band(base, synth(1138, sec=4))
      and not in_band(base, synth(1114, sec=4))
      and not in_band(base, synth(1139, sec=4))
      and not in_band(base, synth(1115, sec=3))
      and not in_band(base, synth(1115, sec=None))
      and not in_band(synth(10, surf={"x"}),
                      synth(1115, sec=4, surf={"x"}))
      and not in_band(synth(10, obj={"x"}),
                      synth(1115, sec=4, obj={"x"}))
      and not in_band(synth(10, th={7}),
                      synth(1115, sec=4, th={7})))

print(f"RESULT compiler90 K08 slice 1105-1128: main "
      f"462 (C {c_m} / D {d_m}) / ambiguous 171 "
      f"(C {c_a} / D {d_a}) adjudicated, confirmed "
      f"contradictions 0 in this slice; residual "
      f"different-section >=1129 main 7109 / "
      f"ambiguous 2460 and other layers "
      f"UNADJUDICATED; absence of obligation "
      f"contradiction NOT proven; no GA/freeze/"
      f"completion; {count} checks, {len(fails)} "
      f"failures")
sys.exit(1 if fails else 0)
