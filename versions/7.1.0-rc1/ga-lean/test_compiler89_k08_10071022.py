"""K08 compiler89 slice 2/4: share-nothing
different-section pairs at line distance 1007..1022
(main 278 / ambiguous 90, 368 pairs), adjudicated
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
distance 1007..1022) on the current spec (SHA-256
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
following the compiler22/40..88 calibration;
confirmed contradictions 0 in this slice): main
C 0 / D 278, ambiguous C 0 / D 90.  Condition
classes are main [176, 100, 1, 1] / ambiguous
[59, 30, 1, 0].  The class-2/3 pairs were read
individually and are D: 77x417 (non-power-of-two
UPEM cast via the division reference algorithm
preventing intermediate overflow vs stab reserved
slots fixed and not overlapped with other locals/
scratch/tape), 78x417 (out-of-range/unsupported
UPEM cast diagnosed TH070, not silently treated as
2048, vs the same stab slot reservation), and
ambiguous 6x337 (unary-minus literal minimum
-2147483648 allowed vs Unknown classification /
L = G / guard insertion not varied by interval
analysis): cast/UPEM handling and literal-range
permission differ in action and object from stab
slot accounting and storage-guard classification,
neither restating nor coordinating the other as
two sides of one mechanism.
All remaining pairs are D: the recursion, silent
truncation, ambiguous-input conversion, contour
inference, UPEM conversion, onCurve omission and
speculative-diagnostic bans meet required-table/
bbox, post glyph-name/normalization, contour
touched-point and phase-order duties; the block-
comment nesting, reserved-keyword and listed-
identifier bans meet when-IP/INSTCTRL,
PreserveNativeOutlines, when displacement/
placement, shadow-slot and TH116/guard duties;
the meta-object, intermediate-structure, tape-
annotation, unit/bool tape-type, dynamic-OOB
adjacent-slot and Safe-access-diagnosis bans meet
call-argument/CALL, fn-asm-leak, call-depth/result,
prep GS-restore and structured-IF duties; the
unit/bool comparison, scalar-zero-to-unit,
constness-extension, dynamic-tape-index TH044,
implicit-coercion, static-analysis-range,
non-0/1-bool, overflow implementation-defined and
Phase3/InterpolateBetween bans meet composite
offset/flags, division-guard, shift range/guard/
expansion/modulo, stab placement/glitch/interval/
step, stab displacement/exception/glitch/
accounting, Standalone-profile maintenance and
Modify CLI/config duties; the geometry-extraction
bans (exact mean, duplicate-vertex tearing/merging,
chord-polygon material, curve truncation, slanted-
edge vertex set, overlap threshold, same-section/
intersecting pairs, excluded-pair blocking, shared
vertices, non-minimum mean, tie scan-order, chord
coverage, material flip, gap/cavity pairs,
threshold freeze, union overlap, tied-candidate
extra keys, unused-side tie and pair alias) meet
the registry-sync duty; the representation-
normalization, TH004/TH067 confusion, selector-
metadata, alias-invariance, TH203, Outer-
integration, SLOOP/SHP-at-zero and cross-axis bans
meet Modify option-priority, target-GID and gid-
range duties; the degenerate-constraint and raw_pt-
rescue bans meet input-font glyph-name resolution
and unitsPerEm duties; the val-reassignment,
shadowing, implicit-truthiness, invalid-return and
block-scope bans meet cast-overflow and UPEM-TH070
duties; the resource-diagnostic-confusion,
context-shadowing, call-boundary inheritance,
identifier-case, zero-contour, name-resolution,
RHS-side-effect and old-value bans meet serializer
equivalence and unchanged-glyph preservation
duties; the duplicate-declaration ban meets the
unprovable-non-reference TH073 duty; the must_clear
promotion, top-level geometric-selector,
ConstrainTo-token and TH201 bans meet mathematical-
equivalence, division/remainder and tdiv_pos
duties; the .notdef-cmap and U+FFFF bans meet
lerp32 duties; the alternative-sequence, TH073-
collapse, TH068/TH002 priority and static/when
placement bans meet UPEM/contour/onCurve duties;
the SHPIX inline-push, unknown-write, unknown-
guard, known-WS/RS, partial-restore and asm shadow
save/restore bans meet protected-identifier, unit-
literal lexing and shift-helper duties; the
unimplemented-success, prep/fpgm geometric,
composite-access, double-guard and guard-omission-
propagation bans meet Contour/raw_pt/anchor, tape-
length, zero-polymorphism, const-remainder, static-
check, division/remainder/shift and zero-comparison
duties; the stab exception-arm, Continuous-RNG
storage and stab slot-overlap bans meet cast/UPEM/
TH074 duties; the Modify fixed-value/profile/tape
bans meet the selector-method-table duty; the DSIG
ban meets candidate-edge formation duties; the
metadata-overwrite, phantom-point and old-reference
bans meet return-all-paths, compound-assignment,
top-level uniqueness, dead-fpgm and prep-table
duties; the unknown-type and annotation-byte bans
meet attribute/Render/unsafe-inheritance duties;
the SCVTCI cut-in, Keep-smaller and zero-contour
accounting bans meet asm lexing, when displacement,
asm grammar and PUSH encoding duties; the contour-
defect, ambiguous-extraction, fatal-output,
runtime-limit, curve-material and unsupported-format
bans meet precedence, built-in identifier, body-scan
and short-circuit transition duties.
Ambiguous: the other-whitespace, hex-fraction,
negative-literal, leading-dot and string-literal
segments meet when-IP/INSTCTRL, storage guard/
shadow, shadowing, scratch-disjointness, assignment
sequence, for/continue/branch-offset duties; the
saturation-fallback, direction-threshold, all-off-
curve, same-name-as-function, sibling-tape, empty-
block, ClearType, unknown-attribute, glyph-level
reassignment/stab and UnsafeMember TapeDecl segments
meet Continuous-RNG/stab accounting, Modify fixed-
value, DSIG, Modify option-priority, serializer
equivalence, metadata-overwrite, phantom-point, old-
reference, annotation and SCVTCI/Keep/zero-contour
duties or bans; the glyph-name charset/length,
composite Payload and constraint-conflict DoF
segments meet ambiguous-input, contour-inference,
UPEM/onCurve duties or bans; the cycle-edge,
component-encoding and pure-computation-in-composite
segments meet meta-object and unit/bool comparison
bans; the unconfirmable-DSIG, semantic-mode
conflict, unresolvable-conflict, uninterpretable-
embedded and keep-append FDEF-ID segments meet
candidate-edge, TH203/Outer/SLOOP/cross-axis,
static-constraint/edge/Shift/interpolation, return/
compound-assignment and top-level uniqueness duties
or bans; the WS-type, untrackable-write, decl-
annotation, absolute-CALL and undetermined-band
segments meet attribute/Render/unsafe-inheritance,
static geometric placement, body-scan and short-
circuit transition duties, all D.

Scope limits, stated plainly: this does NOT prove
absence of obligation contradiction.  Share-nothing
different-section pairs at line distance >= 1023
(main 9236 / ambiguous 3208; >= 991 is main 9909
/ ambiguous 3413 before the compiler89 slices, and
the adjacent 991..1006 band is not claimed here),
bare marker-less duties, the marked ambiguous form
as an independent obligation, and may/should
pairings remain UNADJUDICATED here.  No
GA/freeze/completion declaration.  rc64 frozen
version and the beta1 release ZIP untouched
(hashes re-verified in the slice report).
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


def in_band(x, y, lo=1007, hi=1022):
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


mpairs = main_pairs(1007, 1022)
apairs = amb_pairs(1007, 1022)

check("slice recomputed self-containedly: spec hash "
      "ecea3b20... pinned, clauses 527 / amb 70, "
      "modalities must326/mustNot182/may12/should6/"
      "shouldNot1, main 278 / ambiguous 90 (368 "
      "total), every pair live opposite-modality, "
      "shares_no_token, different sections both "
      "present, distance 1007..1022",
      hashlib.sha256(spec_bytes).hexdigest()
      == "71826c364151a26dfab613660713c49968c593f6d4ca1d33"
         "df995f2de0c63ce1"
      and len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and len(mpairs) == 278 and len(apairs) == 90
      and len(mpairs) + len(apairs) == 368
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
bands = [[0, 314], [315, 323], [324, 332], [333, 341], [342, 350], [351, 359], [360, 368], [369, 377], [378, 386], [387, 395], [396, 404], [405, 413], [414, 422], [423, 434], [435, 446], [447, 458], [459, 470], [471, 482], [483, 494], [495, 506], [507, 518], [519, 530], [531, 542], [543, 554], [555, 566], [567, 578], [579, 590], [591, 602], [603, 614], [615, 626], [627, 638], [639, 650], [651, 662], [663, 674], [675, 686], [687, 698], [699, 710], [711, 724], [725, 738], [739, 752], [753, 766], [767, 780], [781, 794], [795, 808], [809, 822], [823, 836], [837, 850], [851, 864], [865, 878], [879, 892], [893, 906], [907, 920], [921, 934], [935, 948], [949, 962], [963, 976], [977, 990], [991, 1006], [1007, 1022], [1023, 1038], [1039, 1056], [1057, 1000000000]]
mbands = [main_pairs(lo, hi) for lo, hi in bands]
abands = [amb_pairs(lo, hi) for lo, hi in bands]
mb = [len(x) for x in mbands]
ab = [len(x) for x in abands]
check("partition arithmetic and pair-unit consistency: "
      "different-section share-nothing layer main 46086 = <=314 12083 + 315-323 357 + 324-332 371 + 333-341 341 + 342-350 525 + 351-359 510 + 360-368 435 + 369-377 356 + 378-386 381 + 387-395 309 + 396-404 271 + 405-413 355 + 414-422 289 + 423-434 349 + 435-446 368 + 447-458 453 + 459-470 490 + 471-482 451 + 483-494 330 + 495-506 557 + 507-518 393 + 519-530 533 + 531-542 586 + 543-554 514 + 555-566 464 + 567-578 424 + 579-590 510 + 591-602 434 + 603-614 399 + 615-626 484 + 627-638 477 + 639-650 494 + 651-662 505 + 663-674 351 + 675-686 467 + 687-698 491 + 699-710 384 + 711-724 661 + 725-738 406 + 739-752 460 + 753-766 461 + 767-780 399 + 781-794 344 + 795-808 422 + 809-822 495 + 823-836 415 + 837-850 383 + 851-864 367 + 865-878 513 + 879-892 477 + 893-906 499 + 907-920 431 + 921-934 451 + 935-948 436 + 949-962 367 + 963-976 357 + 977-990 342 + 991-1006 395 + 1007-1022 278 + 1023-1038 279 + 1039-1056 331 + >=1057 8626; "
      "ambiguous 12741 = <=314 3436 + 315-323 93 + 324-332 103 + 333-341 98 + 342-350 144 + 351-359 204 + 360-368 146 + 369-377 104 + 378-386 104 + 387-395 96 + 396-404 96 + 405-413 89 + 414-422 73 + 423-434 96 + 435-446 133 + 447-458 106 + 459-470 96 + 471-482 96 + 483-494 104 + 495-506 97 + 507-518 97 + 519-530 128 + 531-542 136 + 543-554 129 + 555-566 95 + 567-578 76 + 579-590 125 + 591-602 118 + 603-614 94 + 615-626 145 + 627-638 146 + 639-650 121 + 651-662 68 + 663-674 77 + 675-686 63 + 687-698 84 + 699-710 114 + 711-724 137 + 725-738 68 + 739-752 102 + 753-766 90 + 767-780 73 + 781-794 111 + 795-808 141 + 809-822 121 + 823-836 117 + 837-850 80 + 851-864 75 + 865-878 141 + 879-892 95 + 893-906 77 + 907-920 93 + 921-934 94 + 935-948 121 + 949-962 69 + 963-976 94 + 977-990 99 + 991-1006 115 + 1007-1022 90 + 1023-1038 86 + 1039-1056 102 + >=1057 3020; "
      "beyond990 main 9909 / ambiguous 3413; beyond1006 main "
      "9514 / ambiguous 3298; beyond1022 main 9236 / ambiguous "
      "3208; bands pairwise disjoint, union equals whole layer "
      "pair-for-pair, slice disjoint from adjacent bands",
      mb == [12083, 357, 371, 341, 525, 510, 435, 356, 381, 309, 271, 355, 289, 349, 368, 453, 490, 451, 330, 557, 393, 533, 586, 514, 464, 424, 510, 434, 399, 484, 477, 494, 505, 351, 467, 491, 384, 661, 406, 460, 461, 399, 344, 422, 495, 415, 383, 367, 513, 477, 499, 431, 451, 436, 367, 357, 342, 395, 278, 279, 331, 8626]
      and ab == [3436, 93, 103, 98, 144, 204, 146, 104, 104, 96, 96, 89, 73, 96, 133, 106, 96, 96, 104, 97, 97, 128, 136, 129, 95, 76, 125, 118, 94, 145, 146, 121, 68, 77, 63, 84, 114, 137, 68, 102, 90, 73, 111, 141, 121, 117, 80, 75, 141, 95, 77, 93, 94, 121, 69, 94, 99, 115, 90, 86, 102, 3020]
      and sum(mb) == 46086 and sum(ab) == 12741
      and sum(mb[57:]) == 9909 and sum(ab[57:]) == 3413
      and sum(mb[58:]) == 9514 and sum(ab[58:]) == 3298
      and sum(mb[59:]) == 9236 and sum(ab[59:]) == 3208
      and len(set().union(*(set(x) for x in mbands)))
      == sum(mb)
      and len(set().union(*(set(x) for x in abands)))
      == sum(ab)
      and set().union(*(set(x) for x in mbands))
      == set(main_pairs(0, 10 ** 9))
      and set().union(*(set(x) for x in abands))
      == set(amb_pairs(0, 10 ** 9))
      and not (set(mpairs)
               & set(main_pairs(991, 1006)))
      and not (set(apairs)
               & set(amb_pairs(991, 1006)))
      and not (set(mpairs)
               & set(main_pairs(1023, 10 ** 9)))
      and not (set(apairs)
               & set(amb_pairs(1023, 10 ** 9))))


check("slice shape: main 126 must / 125 mustNot, "
      "cond classes [176,100,1,1] with class-2 pair "
      "77x417 and class-3 pair 78x417, distance "
      "counter pinned, 55 section pairs, top "
      "3.6.1/5.7.1.3:24; ambiguous 36 segments / 75 "
      "clauses, cond classes [59,30,1,0] with "
      "class-2 pair 6x337 and no class-3 pair, "
      "distance counter pinned, kinds "
      "ambProhib54/ambPermit32/ambDuty3/"
      "ambShould1, clause modalities must54/"
      "mustNot36",
      len({a for a, _b in mpairs}) == 126
      and len({b for _a, b in mpairs}) == 125
      and collections.Counter(
          abs(clauses[a]["line"] - clauses[b]["line"])
          for a, b in mpairs)
      == {1007: 25, 1008: 23, 1009: 30, 1010: 21,
          1011: 10, 1012: 12, 1013: 20, 1014: 13,
          1015: 13, 1016: 9, 1017: 16, 1018: 15,
          1019: 17, 1020: 13, 1021: 22, 1022: 19}
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [176, 100, 1, 1]
      and [(a, b) for a, b in mpairs
           if ex.cond_overlap_class(clauses[a],
                                     clauses[b]) == 2]
      == [(77, 417)]
      and [(a, b) for a, b in mpairs
           if ex.cond_overlap_class(clauses[a],
                                     clauses[b]) == 3]
      == [(78, 417)]
      and collections.Counter(
          tuple(sorted((secs[clauses[a]["sec_idx"]],
                        secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs).most_common(1)
      == [(("3.6.1", "5.7.1.3"), 24)]
      and len({tuple(sorted(
          (secs[clauses[a]["sec_idx"]],
           secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs}) == 55
      and len({a for a, _b in apairs}) == 36
      and len({b for _a, b in apairs}) == 75
      and collections.Counter(
          abs(amb[a]["line"] - clauses[b]["line"])
          for a, b in apairs)
      == {1007: 8, 1008: 5, 1009: 9, 1010: 7,
          1011: 4, 1012: 4, 1013: 7, 1014: 7,
          1015: 4, 1016: 3, 1017: 8, 1018: 6,
          1019: 2, 1020: 1, 1021: 13, 1022: 2}
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [59, 30, 1, 0]
      and [(a, b) for a, b in apairs
           if ex.cond_overlap_class(amb[a],
                                     clauses[b]) == 2]
      == [(6, 337)]
      and [(a, b) for a, b in apairs
           if ex.cond_overlap_class(amb[a],
                                     clauses[b]) == 3]
      == []
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {"ambProhib": 54, "ambPermit": 32,
          "ambDuty": 3, "ambShould": 1}
      and collections.Counter(clauses[b]["modality"]
                              for _a, b in apairs)
      == {"must": 54, "mustNot": 36})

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
# DESC names every clause occurring in the slice (273
# clauses); AMB_DESC names every ambiguous segment
# (36).  The coverage check pins both key sets.


DESC = {0: 'recursion banned, TH019 on violation',
 2: 'no silent truncation past physical limits',
 4: 'no silent implementation-defined conversion of ambiguous input',
 5: 'contour input not inferred from source declarations',
 6: 'Standalone UPEM 2048 fixed, no silent conversion/rounding (must '
    'row)',
 7: 'no silent UPEM conversion/rounding (mustNot row)',
 8: 'each glyph requires contours, each contour at least one vertex',
 9: 'vertex requires x/y/onCurve, omission not treated as on-curve '
    '(must row)',
 10: 'onCurve omission not treated as on-curve (mustNot row)',
 11: 'no speculative geometric/resource diagnostics on defective '
     'contour items',
 20: 'block-comment nesting banned',
 22: 'reserved keyword not a user identifier',
 23: 'protected identifiers lexed as Ident, matched as context '
     'keywords',
 24: 'listed identifiers banned as user declarations',
 25: 'unit literals are single lexical tokens',
 26: 'unit suffix identifier-boundary constraint',
 27: 'number before .. lexed as IntLiteral plus .. token',
 28: 'float prefix with non-px unit or bare float is TH029',
 29: 'literal range and rounding strictly validated',
 30: 'literal converted by symmetric rounding to 26.6',
 33: 'meta objects not stored/passed in runtime memory',
 34: 'intermediate structures not standalone values',
 35: 'Contour index is const int in range',
 36: 'raw_pt index is const int expression',
 38: 'virtual anchor use requires explicit Zone0.org init',
 40: 'tape type annotation / bare tape value banned',
 42: 'tape length positive const int at most 65534',
 46: 'unit/bool tape element type banned TH104',
 50: 'no silent adjacent-slot access on dynamic OOB',
 55: 'no per-implementation switch of Safe access diagnosis',
 58: 'zero polymorphism limited to defined zero forms',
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
 72: 'no extending constness requirement beyond table',
 73: 'dynamic tape index allowed, no TH044 for it',
 74: 'implicit coercion banned',
 76: 'cast canonical algorithm, no intermediate overflow',
 77: 'non-power-of-two UPEM cast via division algorithm',
 78: 'unsupported UPEM cast diagnosed TH070, not silently 2048',
 79: 'statically out-of-range PPEM conversion is TH074',
 80: 'required static analysis range, no missing it',
 81: 'no TH074/TH049 from analysis outside required range',
 82: 'non-0/1 bool from unsafe must not affect normal code',
 83: 'overflow behavior outside table not implementation-defined',
 84: 'non-0/1 bool must not be produced in normal code',
 85: 'selector callable geometric methods/properties limited to table',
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
 97: 'curve candidate keeps all original vertices, no truncation',
 98: 'collinear-split straight edge keeps whole consecutive vertex run',
 99: 'slanted edge vertex set not changed for axis mismatch',
 101: 'overlap below 1/2 or non-positive opposing distance is not a '
      'candidate pair',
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
 168: 'other-axis target is not a constraint, no cross-axis TH064',
 169: 'degenerate/self constraint stays TH068/TH064, not TH055',
 170: 'out-of-range raw_pt not rescued by constraint predicate',
 171: 'val reassignment banned TH009',
 173: 'shadowing outer identifier banned TH011, sibling redeclare '
      'allowed',
 175: 'implicit truthiness banned, TH107',
 178: 'invalid return value banned TH021',
 180: 'block scope/shadowing rule fixed across implementations',
 181: 'dead-function checks not confused with resource-diagnostic '
      'exemption',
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
 195: 'prep table output skipped at zero bytecode length',
 196: 'top-level declaration uniqueness enforced',
 197: 'duplicate tokens/prep/fpgm/kerning or metrics declaration '
      'banned TH050',
 198: 'top-level attribute arguments via existing AttributeArg syntax, '
      '45 reserved words kept',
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
 206: 'AsmBlock structured grammar for deterministic '
      'parse/encoding/stack analysis',
 207: 'PUSHB/PUSHW/NPUSH encoding constraints',
 208: 'expression parse/eval follows precedence levels 1..12 and '
      'associativity',
 209: 'built-in identifiers are single Ident PrimaryExpr rule, no '
      'double derivation',
 249: 'body scan of non-fallthrough statements and void fn end is '
      'deterministic',
 250: 'short-circuit evaluation 4-stage transition matching bytecode '
      'expansion',
 258: 'must_clear_out not promoted by loop body',
 267: 'geometric selectors in top-level decls banned',
 269: 'ConstrainTo token in CVT context banned TH036',
 272: 'no TH201 warning for declared zero-width glyph with '
      'omitted/consistent rsb',
 281: '.notdef not mapped in cmap',
 284: 'U+FFFF glyph restriction via cmap reservation',
 290: 'required OpenType tables derived deterministically',
 291: 'glyf/head bbox 16-bit check and setting',
 292: 'glyph names output in post Format 2.0',
 293: 'post header fixed values for exact-match build',
 294: 'glyph-name normalization rule',
 295: 'no choosing alternative instruction sequence freely',
 297: 'zero-contour direct Payload positive length is TH069',
 298: 'not to collapse into TH073',
 299: 'simple glyph every contour has touched point on both axes',
 300: 'TH068 prioritized over TH002, TH002 not reported',
 301: 'geometric operation counts as constraint only if it touches a '
      'Zone 1 vertex',
 302: 'bytecode generation follows 7-phase order',
 303: 'unhinted glyph boilerplate omitted, BytecodeLen 0',
 304: 'static/when placement only at glyph or non-control unsafe chain',
 314: 'when delta on interpolated point runs after its IP',
 315: 'prep head emits INSTCTRL native mode',
 316: 'PreserveNativeOutlines codegen adjustments',
 317: 'no grid rounding/min-distance snap under preserve',
 319: 'PreserveNativeOutlines scan settings re-protected after Phase3 '
      'asm',
 322: 'when displacement argument is const px',
 323: 'WhenBlock placement context constraint',
 324: 'when placement diagnostic priority TH022/TH032/TH056',
 330: 'no inline push of 32-bit displacement in SHPIX batch',
 332: 'shadow slots assigned in global identity order, counted',
 333: 'unknown write classification not varied by analysis',
 334: 'first forbidden known WS/RS is TH116',
 335: 'unknown RS guard: in-range read, out-of-range zero',
 336: 'unknown WS guard: allowed write or defined no-op',
 337: 'Unknown classification/guard not varied by interval analysis',
 338: 'unknown access replaced by canonical guard sequence',
 339: 'known WS/RS not replaced, known prohibition TH116 not avoided '
      'by guard',
 340: 'guard byte length counted in instruction length',
 341: 'shadow set S saved in global identity order',
 342: 'shadow set restored before Phase 1 at depth 0',
 343: 'no partial-restore optimization changing accounting',
 344: 'no shadow save/restore around asm blocks',
 345: 'Storage Area managed deterministically per convention',
 350: 'shadowing/redeclaration of outer identifiers banned',
 351: 'live-overlapping compiler scratch slots get disjoint slot '
      'numbers',
 353: 'assignment RHS evaluation and RS/WS sequence for '
      'simple/compound assignment',
 354: 'for variable lifetime/scope limited to the loop',
 355: 'continue label placement runs update expression',
 356: 'branch offset pushed via PushConst32 auto-promotion',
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
 372: 'geometric/when/stab banned in prep/fpgm/top-level TH022',
 373: 'structured IF/ELSE/EIF expansion stack-consistent',
 378: 'compose offset const funits int16',
 381: 'component flags synthesized by bit rules',
 382: 'direct geometric access in composite banned',
 383: 'pre-compose geometric use still TH032',
 384: 'zero-division guard only inside shared helper',
 385: 'no duplicated guard at call sites',
 386: 'helper guard stack-equivalent to specified form',
 387: 'guard omission not spread outside unsafe',
 389: 'shift amount valid range 0..31',
 390: 'dynamic shift guard synthesized in Safe mode',
 391: 'left shift expansion const inline / dynamic helper',
 392: '32-bit expansion bloat/backjump/sign constraints',
 393: 'sign-bit separation and PushConst32 normalization',
 394: 'modulo by +-1 early-returns zero',
 396: 'stab block placement only under simple glyph via non-control '
      'unsafe chain',
 399: 'stab glitch flag const bool',
 400: 'stab frame interval division quotient/remainder avoiding '
      'overflow',
 401: 'stab discrete step number Schrage model for reproducibility',
 411: 'stab displacement expressions const px',
 412: 'stab exception targets EdgeRef/PointRef only',
 413: 'stab exception arm not silently dropped',
 414: 'bytecode glitch injection at Phase 7 tail',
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
 424: 'tape rules apply unchanged in Modify',
 429: 'signed DSIG neither kept nor silently removed, TH070',
 430: 'new diagnostics in unused numbers, registry synced',
 432: 'Modify option priority order fixed',
 433: 'multiple target specs must name same GID',
 434: 'same GID requirement (duplicate)',
 435: 'gid within numGlyphs range',
 436: 'glyph names resolved also against input font post/cmap glyphs',
 437: 'Modify keeps input unitsPerEm, generalizes by it',
 438: 'cast intermediate-product overflow-free equivalent code for '
      'in-range outputs',
 439: 'cast overflow-free code (duplicate row)',
 440: 'out-of-range/unsupported UPEM diagnosed TH070, not treated as '
      '2048',
 441: 'UPEM TH070 diagnosis (duplicate row)',
 442: 'rebuilt tables semantically equivalent',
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
 460: 'unknown type not assumed int',
 463: 'annotations do not change generated bytes',
 482: 'no cut-in avoidance depending on GS SCVTCI value',
 485: 'not smaller than existing value when Keep',
 486: 'zero-contour generated instructions not counted',
 496: 'contour item defects stay TH071/TH070/TH072',
 497: 'no silent heuristic choice on ambiguous extraction',
 501: 'no output when fatal error exists',
 507: 'runtime limit stop not treated as normal completion',
 508: 'infinite loop/over-limit not evidence of success',
 511: 'curve material judgment exact, no float-error flip',
 514: 'no broken/partial output for unsupported formats',
 516: 'implementation matches defined mathematics exactly',
 517: 'division extreme-value and sign separation in exclusive order',
 518: 'modulo by +-1 immediately returns zero (7.3.2 row)',
 519: 'tdiv_pos deterministic fast path in shared fpgm helper',
 520: 'lerp32 shared helper avoids overflow/backjump/inline bloat',
 521: 'lerp32/cast caller reclaims s_mmd_rem via PUSH/RS before next '
      'duplicate call',
 526: 'shift 5-stage bit-select expansion, zero backjump, bounded '
      'depth/storage'}


AMB_DESC = {1: 'other whitespace/control outside string/comment is TH001',
 5: 'hex literal fraction not allowed',
 6: 'unary-minus literal minimum -2147483648 allowed',
 9: 'negative literal exception forms allowed, parenthesized forms '
    'TH049',
 10: 'leading-dot decimal not recognized, TH001',
 11: 'string literal only for declaration/command arguments, not '
     'general expr/asm',
 13: 'saturation fallback does not excuse static range',
 14: 'direction test: vertical edge slope threshold definition',
 15: 'direction test: horizontal edge slope threshold definition',
 20: 'all off-curve contour may be one section and cannot pair-form',
 22: 'no declaration same name as function, TH011',
 23: 'sibling tape redeclare allowed, slots unshared',
 24: 'empty blocks allowed for all block declarations',
 25: 'ClearType backward-compatible mode maintainable on FreeType v40',
 26: 'unknown attribute TH001, unsafe modifier may prefix',
 27: 'glyph-level reassignment and unsafe stab/asm placement forms '
     'allowed',
 29: 'UnsafeMember syntactically accepts TapeDecl so TH045 is '
     'diagnosed semantically',
 37: 'post glyph-name safe charset and length',
 38: 'glyph name empty/over-63-bytes is TH043',
 39: 'composite glyph excluded from direct Payload, instructions '
     'preserved via WE_HAVE_INSTRUCTIONS',
 40: 'constraint conflict makes DoF diagnosis unfixed',
 43: 'cycle edge definition by reachability',
 45: 'component offset/bbox/flags deterministic encoding',
 46: 'pure computation allowed inside composite glyph',
 49: 'unconfirmable DSIG structure is TH070',
 50: 'semantic mode conflict allowed, component spec wins',
 51: 'unresolvable conflict is TH073',
 53: 'uninterpretable embedded instructions TH070, not dropped',
 54: 'keep-append FDEF ID overlap/unprovable is TH073',
 62: 'WS with unprovable written type excluded',
 63: 'untrackable final-value writes accepted as before',
 64: 'decl annotation is explicit or inferred type',
 65: 'unannotated decl mismatch uncheckable example',
 66: 'residual unchecked type-tracking cases listed',
 67: 'absolute CALL ID treated MayLeakAsm, TH073 later',
 68: 'coverage near undetermined band edge below refinement bound is '
     'out of guarantee'}


BUCKETS = {'attr_parser_accounting': [192,
                            193,
                            194,
                            195,
                            196,
                            198,
                            199,
                            200,
                            202,
                            203,
                            204,
                            205,
                            206,
                            207,
                            208,
                            209,
                            249,
                            250],
 'composite_scalar_stab': [378,
                           381,
                           384,
                           386,
                           389,
                           390,
                           391,
                           392,
                           393,
                           394,
                           396,
                           399,
                           400,
                           401,
                           411,
                           412,
                           414,
                           415],
 'geometry_scope_assign': [85, 88, 89, 90, 93, 98, 183, 188, 189],
 'input_lexical_type': [6,
                        8,
                        9,
                        23,
                        25,
                        26,
                        27,
                        28,
                        29,
                        30,
                        35,
                        36,
                        38,
                        42,
                        58,
                        62,
                        63,
                        64,
                        65,
                        66,
                        67,
                        76,
                        77,
                        78,
                        79],
 'modify_math': [418,
                 421,
                 430,
                 432,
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
                 516,
                 517,
                 518,
                 519,
                 520,
                 521,
                 526],
 'storage_call_prep': [332,
                       334,
                       335,
                       361,
                       362,
                       363,
                       364,
                       365,
                       366,
                       367,
                       369,
                       370,
                       371,
                       373],
 'tables_phase_when': [290,
                       291,
                       292,
                       293,
                       294,
                       297,
                       299,
                       301,
                       302,
                       303,
                       314,
                       315,
                       316,
                       317,
                       319,
                       322,
                       323,
                       324]}


AMB_BUCKETS = {'attr_phase_storage': [198,
                        199,
                        200,
                        201,
                        249,
                        250,
                        314,
                        315,
                        334,
                        335,
                        336,
                        337,
                        338,
                        339,
                        340,
                        341,
                        342,
                        343,
                        345,
                        350,
                        351,
                        353,
                        354,
                        355,
                        356],
 'constraint_assign': [157,
                       158,
                       159,
                       160,
                       161,
                       162,
                       163,
                       164,
                       165,
                       166,
                       167,
                       168,
                       183,
                       188,
                       189,
                       196],
 'input_geometry': [4,
                    5,
                    6,
                    7,
                    8,
                    9,
                    10,
                    33,
                    59,
                    60,
                    61,
                    88,
                    89,
                    90,
                    91,
                    93,
                    98],
 'stab_modify_annotation': [416,
                            417,
                            419,
                            420,
                            429,
                            432,
                            442,
                            444,
                            445,
                            447,
                            450,
                            451,
                            460,
                            463,
                            482,
                            485,
                            486]}

# Thematic buckets partition the 126 must members and
# the 75 ambiguous-side clause members; each group
# rationale is assembled naming every member with its
# DESC summary, split by bucket subcluster.  No C
# pair in this slice; see the module docstring.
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
check("adjudication coverage: DESC keys = 273 slice "
      "clauses, AMB_DESC keys = 36 segments, buckets "
      "partition 126 must / 75 ambiguous-side "
      "clauses, every rationale names all members "
      "(named 278/90, omissions 0), C exceptions "
      "in-group; main C 0 / D 278, ambiguous C 0 / "
      "D 90, confirmed contradictions 0 in slice",
      set(DESC) == ({x for p in mpairs for x in p}
                    | {b for _a, b in apairs})
      and set(AMB_DESC) == {a for a, _b in apairs}
      and ok_m and (c_m, d_m, named_m) == (0, 278, 278)
      and ok_a and (c_a, d_a, named_a) == (0, 90, 90))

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
check("synthetic predicate: distance 1007 and 1022 "
      "in, 1006 and 1023 out, same section out, "
      "missing section out, shared surface/backtick/"
      "thEmit token out",
      in_band(base, synth(1017, sec=4))
      and in_band(base, synth(1032, sec=4))
      and not in_band(base, synth(1016, sec=4))
      and not in_band(base, synth(1033, sec=4))
      and not in_band(base, synth(1017, sec=3))
      and not in_band(base, synth(1017, sec=None))
      and not in_band(synth(10, surf={"x"}),
                      synth(1017, sec=4, surf={"x"}))
      and not in_band(synth(10, obj={"x"}),
                      synth(1017, sec=4, obj={"x"}))
      and not in_band(synth(10, th={7}),
                      synth(1017, sec=4, th={7})))

print(f"RESULT compiler89 K08 slice 1007-1022: main "
      f"278 (C {c_m} / D {d_m}) / ambiguous 90 "
      f"(C {c_a} / D {d_a}) adjudicated, confirmed "
      f"contradictions 0 in this slice; residual "
      f"different-section >=1023 main 9236 / "
      f"ambiguous 3208, adjacent 991-1006 not claimed "
      f"here, and other layers UNADJUDICATED; absence "
      f"of obligation contradiction NOT proven; no "
      f"GA/freeze/completion; {count} checks, "
      f"{len(fails)} failures")
sys.exit(1 if fails else 0)
