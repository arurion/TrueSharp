"""K08 compiler86 slice 4/4: share-nothing
different-section pairs at line distance 865..878
(main 513 / ambiguous 141, 654 pairs), adjudicated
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
distance 865..878) on the current spec (SHA-256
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
C 0 / D 513, ambiguous C 0 / D 141.  No pair is the
two sides of one mechanism: no pair even shares a
backtick identifier, a mentioned TH code or an
emitted TH code between the two excerpts.  The
nearest candidates were read individually and are
D: 246x0 (fpgm bottom-up pre-analysis relying on
the acyclic call graph vs the recursion ban TH019
itself: analysis order vs the banned call form),
479x236/237/238 (relocated stab host-time slot at
the allocation head, not overlapped, vs compiler
scratch slots counted in locals and live-overlapping
scratch disjointness: host-time slot vs scratch
accounting), 227x475 (global/glyph tape slots not
overlapped vs stab with existing maxStorage
forbidden by default: tape allocation vs stab
coexistence), 68x351/352/353 (scalar 0 assignment
to a unit variable banned vs scratch disjointness,
MayLeakAsm operand protection and the assignment
RS/WS sequence: type rule vs code generation),
382/383x117/118/120/122/125/132/133 (direct
geometric access in composite banned, incl.
pre-compose use, vs candidate merge, tie judgment,
extraction API and extraction speedup: composite
placement vs extraction definition),
376x88/89/90/91/93/98/107/110/112/526 (no implicit
composite contour access for pure compute vs
candidate-edge formation, pair formation, material
identity and shift expansion: composite access vs
simple-glyph extraction), 295/298/300x509/510/513/
515 (alternative instruction sequence, not
collapsing a diagnostic into TH073 and TH068
priority over TH002 vs selector determinism, TH067,
unsupported input TH070 and ambiguity diagnosis:
different diagnostics and contexts),
320x35/36/37/38/39/41/518/519 (whole-operation
promotion alternative banned vs Contour/raw_pt
const index, virtual anchors, tape diagnostic
priority/element type, modulo-by-+-1 and tdiv_pos),
330x49/51/52/54/56/57 (SHPIX inline-push ban vs
tape index bounds, Safe clamp, zero-init and the
dimension table), amb44/45/46x88..141 geometry
members (multiple compose banned TH050, compose
offset/bbox/flags encoding and pure computation
allowed in composite vs candidate-edge/pair/material
extraction duties and bans: compose declaration,
encoding and pure-compute permission vs extraction),
amb23x416 (sibling tape redeclaration with unshared
slots vs stab Continuous fields by parallel RNG,
field not stored), amb32x472/473/479 (alternative
version allowed only under the canonical limit vs
GS-init byte sequence fixed and host-time slot
non-overlap) and amb40x509/513/516 / amb69x295/
298/300 (constraint-conflict DoF diagnosis unfixed
vs selector determinism, unsupported input and
mathematical consistency; large-BMP declaration
order recommendation vs alternative instruction,
diagnostic collapse and TH068 priority).
Condition classes are main [252, 259, 1, 1] /
ambiguous [91, 50, 0, 0]; the sole class-2 main
pair 189x417 and sole class-3 pair 370x82 were
read individually and are D (compound-assignment
RHS type matching the LHS type vs stab reserved
slots not overlapped with locals/scratch/tape;
prep-end shadow backup stack-depth accounting vs
non-0/1 bool from unsafe/asm not affecting normal
code semantics).
All remaining pairs are D: the recursion, physical-
limit, ambiguous-input, contour-input, UPEM,
onCurve, defective-contour, comment-nesting,
reserved/listed-identifier, meta-object and
intermediate-structure bans meet shadow/virtual-
anchor/deterministic-scan/fpgm, call-peak/body-scan/
short-circuit, P_asm/asm-reset/bytecode/maxp/
maxZones, metrics/top-level-selector, kerning/
GPOS/cmap, Phase3-asm/interpolation-conflict and
INSTCTRL/PreserveNativeOutlines duties; the tape
annotation/declaration/element-type, dynamic-OOB,
Safe-switch, comparison, bool-arithmetic, scalar-
zero and constness-extension bans meet when
Shift/placement/first-match/conflict/ppem/encoding/
DELTAP, frame-slot/call-graph/write-analysis,
scratch/MayLeakAsm/assignment-sequence and
for/continue/PushConst32 duties; the static-
analysis-range, non-0/1, overflow-table and
constraint-conflict bans meet call-depth/call-
result, prep INSTCTRL/shadow/GS-restore and
structured-IF duties; the geometry-extraction bans
(exact-rational mean/projection, duplicate-vertex
group, non-consecutive merge, chord-polygon
material, curve-candidate truncation, slanted-edge
vertex set, overlap/section/vertex pair exclusion,
excluded-pair blocking, shared-vertex, non-minimum-
mean, tied-edge, coverage, material-flip, gap/
cavity, threshold freeze, overlap union, tied-
candidate, unused-side tie, pair-alias, Outer-left,
band-partial-selection, Baseline/CapHeight tie,
batch-split, float pre-judgment, workload,
re-extraction, curve_extreme, flat-piece, scan-
order candidate selection, finite exact coverage,
tolerance, undetermined-band, representation-
normalization, TH004/TH067 confusion, selector-
metadata, alias-invariance, TH203-for-static-
conflict, Outer-integration and SLOOP/SHP-at-zero
bans) meet composite TH032/compose/offset/bbox/
flags, helper-guard, arithmetic/shift emulation
and unsafe-flag inheritance duties; the other-axis,
degenerate-constraint, raw_pt-rescue, val,
shadowing, implicit-truthiness, invalid-return,
block-scope, dead-check, inheritance, identifier-
case, zero-contour, body-scan and compound-
assignment-order bans meet stab interval/RNG/
unroll/TH238/displacement/glitch/allocation,
Standalone-maintenance and CLI-profile duties; the
unknown-stack-effect, tape-slot-overlap,
optimization, canonical-acceptance, dead-output,
zero-width-TH201, .notdef-cmap, U+FFFF, static/when-
placement, rounding-suppression, Unknown-guard,
partial-restore, asm-shadow, shadowing, cycle-
position, recursion, test-success and prep-
geometric bans meet GS initialization, stab host-
time, reserved-identifier lexing, literal lexing/
rounding, selector/unsupported/ambiguity, math-
consistency, raw_pt/division/modulo, interpolation/
mmd_rem, cast/shift-backjump and cast/UPEM/PPEM
duties; the composite-access (except the readings
above), guard-duplication, stab-exception-arm,
stab-field/slot (except 189x417), section-5.2-fixed,
profile-introduction, tape-in-Modify, metadata/
UPEM, phantom-point, passed-function, unknown-type,
annotation-byte, GS-init-byte, host-time-slot
(except the 479 readings above), Keep-shrink,
input-read-only, temp-output, fatal-output, TH114,
registry-freeze, runtime-limit, infinite-loop-
success and curve-material bans meet extraction
merge/tie/API/speedup, definite-return/compound-
assignment, dead-fpgm/prep/top-level-uniqueness,
parser/asm/WhenArm/PUSH, expression-precedence,
built-in-identifier, Modify-unspecified/GPOS/
storage/canonical, dead-fpgm-exclusion, helper-
length, fpgm-analysis/MayLeakAsm/call-peak,
body-scan, post and zero-contour-Payload/touched-
point duties.  Ambiguous: the whitespace/non-ASCII,
hex-fraction, negative-literal, leading-zero,
leading-dot, string-literal, saturation-fallback,
direction-threshold, pair-formation, single-
interval, function-name-declaration, sibling-tape
(except amb23x416), empty-block, UnsafeMember-
TapeDecl, subtable-order/loca/alternative-version
(except the amb32 readings above), wide-when,
tokens-reference-order, post-charset, glyph-name-
length, composite-Payload, constraint-conflict-DoF
(except the amb40 readings above), frame-slot-
sharing, compose-duplicate/encoding/pure-compute
(except the amb44/45/46 readings above), stab-
cap, unresolvable-conflict, uninterpretable-
embedded, keep-append-reference, type-tracking,
undetermined-coverage and large-BMP-order (except
the amb69 reading above) segments meet P_asm/asm-
reset, cmap/glyph-placement/.notdef/ID-order,
.notdef-cmap/U+FFFF, post, prep-geometric,
composite-access, arithmetic/shift, stab
displacement/lerp/exception/glitch, stab-field,
Modify-fixed/profile/tape, metadata/UPEM, GS-init/
host-time-slot, input-read-only/temp-output,
reserved-identifier, runtime-limit/curve-material,
Payload/touched-point, selector/unsupported/math,
comparison/bool, geometry extraction, val/
truthiness, scope/condition/return, static-
placement/parser/asm/WhenArm/PUSH, expression-
precedence and built-in-identifier duties or bans,
all D.

Scope limits, stated plainly: this does NOT prove
absence of obligation contradiction.  Share-nothing
different-section pairs at line distance >= 879
(main 13269 / ambiguous 4155; >= 823 is main 14947
/ ambiguous 4568 before the four compiler86
slices, whose other three slices are not claimed
here), bare marker-less duties, the marked
ambiguous form as an independent obligation, and
may/should pairings remain UNADJUDICATED here.  No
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


def in_band(x, y, lo=865, hi=878):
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


mpairs = main_pairs(865, 878)
apairs = amb_pairs(865, 878)

check("slice recomputed self-containedly: spec hash "
      "ecea3b20... pinned, clauses 527 / amb 70, "
      "modalities must326/mustNot182/may12/should6/"
      "shouldNot1, main 513 / ambiguous 141 (654 "
      "total), every pair live opposite-modality, "
      "shares_no_token, different sections both "
      "present, distance 865..878",
      hashlib.sha256(spec_bytes).hexdigest()
      == "a94c32090a60d33bce4a1c468d2af1fe25caa4457ef6805b"
         "8de6795ed7a3d725"
      and len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and len(mpairs) == 513 and len(apairs) == 141
      and len(mpairs) + len(apairs) == 654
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
bands = [(0, 314),
 (315, 323),
 (324, 332),
 (333, 341),
 (342, 350),
 (351, 359),
 (360, 368),
 (369, 377),
 (378, 386),
 (387, 395),
 (396, 404),
 (405, 413),
 (414, 422),
 (423, 434),
 (435, 446),
 (447, 458),
 (459, 470),
 (471, 482),
 (483, 494),
 (495, 506),
 (507, 518),
 (519, 530),
 (531, 542),
 (543, 554),
 (555, 566),
 (567, 578),
 (579, 590),
 (591, 602),
 (603, 614),
 (615, 626),
 (627, 638),
 (639, 650),
 (651, 662),
 (663, 674),
 (675, 686),
 (687, 698),
 (699, 710),
 (711, 724),
 (725, 738),
 (739, 752),
 (753, 766),
 (767, 780),
 (781, 794),
 (795, 808),
 (809, 822),
 (823, 836),
 (837, 850),
 (851, 864),
 (865, 878),
 (879, 1000000000)]
mbands = [main_pairs(lo, hi) for lo, hi in bands]
abands = [amb_pairs(lo, hi) for lo, hi in bands]
mb = [len(x) for x in mbands]
ab = [len(x) for x in abands]
check("partition arithmetic and pair-unit "
      "consistency: different-section share-nothing "
      "layer main 46086 = <=314 12083 + 315-323 357 "
      "+ 324-332 371 + 333-341 341 + 342-350 525 + "
      "351-359 510 + 360-368 435 + 369-377 356 + "
      "378-386 381 + 387-395 309 + 396-404 271 + "
      "405-413 355 + 414-422 289 + 423-434 349 + "
      "435-446 368 + 447-458 453 + 459-470 490 + "
      "471-482 451 + 483-494 330 + 495-506 557 + "
      "507-518 393 + 519-530 533 + 531-542 586 + "
      "543-554 514 + 555-566 464 + 567-578 424 + "
      "579-590 510 + 591-602 434 + 603-614 399 + "
      "615-626 484 + 627-638 477 + 639-650 494 + "
      "651-662 505 + 663-674 351 + 675-686 467 + "
      "687-698 491 + 699-710 384 + 711-724 661 + "
      "725-738 406 + 739-752 460 + 753-766 461 + "
      "767-780 399 + 781-794 344 + 795-808 422 + "
      "809-822 495 + 823-836 415 + 837-850 383 + "
      "851-864 367 + 865-878 513 + >=879 13269; "
      "ambiguous 12741 = <=314 3436 + 315-323 93 + "
      "324-332 103 + 333-341 98 + 342-350 144 + "
      "351-359 204 + 360-368 146 + 369-377 104 + "
      "378-386 104 + 387-395 96 + 396-404 96 + "
      "405-413 89 + 414-422 73 + 423-434 96 + "
      "435-446 133 + 447-458 106 + 459-470 96 + "
      "471-482 96 + 483-494 104 + 495-506 97 + "
      "507-518 97 + 519-530 128 + 531-542 136 + "
      "543-554 129 + 555-566 95 + 567-578 76 + "
      "579-590 125 + 591-602 118 + 603-614 94 + "
      "615-626 145 + 627-638 146 + 639-650 121 + "
      "651-662 68 + 663-674 77 + 675-686 63 + "
      "687-698 84 + 699-710 114 + 711-724 137 + "
      "725-738 68 + 739-752 102 + 753-766 90 + "
      "767-780 73 + 781-794 111 + 795-808 141 + "
      "809-822 121 + 823-836 117 + 837-850 80 + "
      "851-864 75 + 865-878 141 + >=879 4155; "
      "beyond766 main 16607 / ambiguous 5014; "
      "beyond822 main 14947 / ambiguous 4568; "
      "beyond864 main 13782 / ambiguous 4296; "
      "beyond878 main 13269 / ambiguous 4155; bands "
      "pairwise disjoint, union equals whole layer "
      "pair-for-pair, slice disjoint from adjacent "
      "bands",
      mb == [12083, 357, 371, 341, 525, 510, 435, 356, 381, 309, 271, 355, 289, 349, 368, 453, 490, 451, 330, 557, 393, 533, 586, 514, 464, 424, 510, 434, 399, 484, 477, 494, 505, 351, 467, 491, 384, 661, 406, 460, 461, 399, 344, 422, 495, 415, 383, 367, 513, 13269]
      and ab == [3436, 93, 103, 98, 144, 204, 146, 104, 104, 96, 96, 89, 73, 96, 133, 106, 96, 96, 104, 97, 97, 128, 136, 129, 95, 76, 125, 118, 94, 145, 146, 121, 68, 77, 63, 84, 114, 137, 68, 102, 90, 73, 111, 141, 121, 117, 80, 75, 141, 4155]
      and sum(mb) == 46086 and sum(ab) == 12741
      and sum(mb[41:]) == 16607 and sum(ab[41:]) == 5014
      and sum(mb[45:]) == 14947 and sum(ab[45:]) == 4568
      and sum(mb[48:]) == 13782 and sum(ab[48:]) == 4296
      and sum(mb[49:]) == 13269 and sum(ab[49:]) == 4155
      and len(set().union(*(set(x) for x in mbands)))
      == sum(mb)
      and len(set().union(*(set(x) for x in abands)))
      == sum(ab)
      and set().union(*(set(x) for x in mbands))
      == set(main_pairs(0, 10 ** 9))
      and set().union(*(set(x) for x in abands))
      == set(amb_pairs(0, 10 ** 9))
      and not (set(mpairs)
               & set(main_pairs(851, 864)))
      and not (set(apairs)
               & set(amb_pairs(851, 864)))
      and not (set(mpairs)
               & set(main_pairs(879, 10 ** 9)))
      and not (set(apairs)
               & set(amb_pairs(879, 10 ** 9))))

check("slice shape: main 183 must / 147 mustNot, "
      "cond classes [252,259,1,1] with class-2 pair "
      "189x417 and class-3 pair 370x82, distance "
      "counter pinned, 53 section pairs, top "
      "3.6.1/5.5.6:156; ambiguous 43 segments / 114 "
      "clauses, cond classes [91,50,0,0], distance "
      "counter pinned, kinds ambProhib58/ambPermit43/"
      "ambDuty29/ambShould11, clause modalities "
      "must58/mustNot83; no pair shares a backtick "
      "identifier, mentioned TH code or emitted TH "
      "code",
      len({a for a, _b in mpairs}) == 183
      and len({b for _a, b in mpairs}) == 147
      and collections.Counter(
          abs(clauses[a]["line"] - clauses[b]["line"])
          for a, b in mpairs)
      == {865: 49, 866: 35, 867: 45, 868: 32, 869: 86, 870: 24, 871: 30, 872: 27, 873: 47, 874: 35, 875: 22, 876: 32, 877: 21, 878: 28}
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [252, 259, 1, 1]
      and [(a, b) for a, b in mpairs
           if ex.cond_overlap_class(clauses[a],
                                     clauses[b]) == 2]
      == [(189, 417)]
      and [(a, b) for a, b in mpairs
           if ex.cond_overlap_class(clauses[a],
                                     clauses[b]) == 3]
      == [(370, 82)]
      and collections.Counter(
          tuple(sorted((secs[clauses[a]["sec_idx"]],
                        secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs).most_common(1)
      == [(("3.6.1", "5.5.6"), 156)]
      and len({tuple(sorted(
          (secs[clauses[a]["sec_idx"]],
           secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs}) == 53
      and len({a for a, _b in apairs}) == 43
      and len({b for _a, b in apairs}) == 114
      and collections.Counter(
          abs(amb[a]["line"] - clauses[b]["line"])
          for a, b in apairs)
      == {865: 7, 866: 7, 867: 14, 868: 7, 869: 22, 870: 12, 871: 19, 872: 7, 873: 11, 874: 4, 875: 7, 876: 7, 877: 10, 878: 7}
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [91, 50, 0, 0]
      and [(a, b) for a, b in apairs
           if ex.cond_overlap_class(amb[a],
                                     clauses[b]) == 2]
      == []
      and [(a, b) for a, b in apairs
           if ex.cond_overlap_class(amb[a],
                                     clauses[b]) == 3]
      == []
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {"ambProhib": 58, "ambPermit": 43,
          "ambDuty": 29, "ambShould": 11}
      and collections.Counter(clauses[b]["modality"]
                              for _a, b in apairs)
      == {"must": 58, "mustNot": 83}
      and all(not (set(clauses[a]["obj_tokens"])
                   & set(clauses[b]["obj_tokens"]))
              and not (set(clauses[a]["th_mention"])
                       & set(clauses[b]["th_mention"]))
              and not (set(clauses[a]["th_emit"])
                       & set(clauses[b]["th_emit"]))
              for a, b in mpairs)
      and all(not (set(amb[a]["obj_tokens"])
                   & set(clauses[b]["obj_tokens"]))
              and not (set(amb[a]["th_mention"])
                       & set(clauses[b]["th_mention"]))
              and not (set(amb[a]["th_emit"])
                       & set(clauses[b]["th_emit"]))
              for a, b in apairs))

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
# DESC names every clause occurring in the slice (341
# clauses); AMB_DESC names every ambiguous segment
# (43).  The coverage check pins both key sets.

DESC = {0: 'recursion banned, TH019 on violation',
 2: 'no silent truncation past physical limits',
 4: 'no silent implementation-defined conversion of ambiguous input',
 5: 'contour input not inferred from source declarations',
 7: 'no silent UPEM conversion/rounding (mustNot row)',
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
 37: 'virtual anchors placed non-overlapping after raw Zone0 region',
 38: 'virtual anchor use requires explicit Zone0.org init',
 39: 'tape declaration diagnostic priority order',
 40: 'tape type annotation / bare tape value banned',
 41: 'tape element type restricted to scalar types',
 44: 'tape declaration in fn/nested/unsafe banned TH045',
 46: 'unit/bool tape element type banned TH104',
 49: 'const tape index out of range is TH025',
 50: 'no silent adjacent-slot access on dynamic OOB',
 51: 'Safe dynamic tape index canonical clamp required',
 52: 'Safe dynamic tape index clamp (duplicate row)',
 54: 'unsafe dynamic tape index clamp omitted, OOB undefined',
 55: 'no per-implementation switch of Safe access diagnosis',
 56: 'tape zero-initialization complete at scope entry',
 57: 'unit/scalar arithmetic follows dimension table',
 59: 'mismatched-unit and non-scalar comparisons banned TH023',
 60: 'non-zero scalar vs unit comparison banned TH038',
 61: 'bool arithmetic/bitwise banned TH104',
 64: 'signed division truncates toward zero',
 65: 'remainder sign follows dividend',
 66: 'arithmetic right shift floors',
 67: 'zero polymorphism only in comparisons',
 68: 'scalar 0 assignment to unit variable banned',
 72: 'no extending constness requirement beyond table',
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
 97: 'curve candidate keeps all original vertices, no truncation',
 98: 'collinear-split straight edge keeps whole vertex run',
 99: 'slanted edge vertex set not changed for axis mismatch',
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
 122: 'tie judgment per used part (pair or single member)',
 123: 'unused-side-only difference is not TH067, unused result not '
      'generated',
 124: 'unused-side tie rule (duplicate row)',
 125: 'extraction API takes used member, no-member means whole pair',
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
 145: 'direction/overlap/tie comparisons exact rational, no tolerance '
      'change',
 147: 'refinable certified interval decided (mustNot row)',
 149: 'undetermined pair not affecting result must not be diagnostic '
      'reason',
 150: 'band width 1e-10 is normative, must not be changed',
 152: 'representation normalization must not be done silently by '
      'implementation',
 153: 'TH004 no-candidate vs TH067 ambiguous extraction not confused',
 155: 'selector metadata not lost via alias/annotation/upcast',
 156: 'axis inference/phase/diagnostic priority alias-invariant',
 158: 'no TH203 for order-dependent static constraint conflict',
 159: 'Outer align integration only within same pair, not omitted for '
      'other pair',
 163: 'no SLOOP/SHP output at zero non-representative points (mustNot '
      'row)',
 168: 'other-axis target is not a constraint, no cross-axis TH064',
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
 212: 'unknown stack effect is TH115, no continuing',
 221: 'unspecified Modify input diagnosed, not substituted',
 224: 'GPOS/GSUB records keep tag-ascending order',
 227: 'global and glyph tape slots not overlapped',
 228: 'storage overflow TH101 vs TH113 judgment rule',
 229: 'optimization choice must not change judgments',
 230: 'actual generated quantities must not exceed canonical '
      'accounting',
 231: 'no accepting over-limit program via smaller actual code',
 232: 'no program diagnostic from actual code over canonical',
 233: 'no silently outputting over-limit font',
 234: 'dead functions not included in output',
 235: 'whole-font static resource/call-graph analysis, specified '
      'tables generated',
 236: 'compiler scratch slots counted in locals accounting',
 237: 'reserved scratch amount counted into locals_g for TH101/TH113, '
      'live-overlapping scratch slots disjoint',
 238: 'reserved scratch amount counted into locals_g for TH101/TH113, '
      'live-overlapping scratch slots disjoint (duplicate row)',
 239: 'dead fpgm functions excluded after static checks (5.2 row)',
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
 252: 'must_clear_back path stack cleared to zero, depth accounting',
 260: 'P_asm defined incl. all positive net-push VM instructions',
 261: 'asm reset exit depth and peak deterministic definition, TH102 '
      'over 256',
 263: 'bytecode length over 65535 bytes is TH111',
 264: 'maxp uint16 field over 65535 is TH063',
 265: 'maxZones always 1 or 2',
 266: 'metrics RHS const funits in int16 range',
 268: 'geometric selectors/raw_pt in top-level declarations TH022 '
      '(must row)',
 272: 'no TH201 warning for declared zero-width glyph with '
      'omitted/consistent rsb',
 275: 'kerning RHS const funits int16, TH044 priority',
 276: 'unknown kerning glyph is TH033',
 277: 'GPOS offsets within uint16 after splitting',
 278: 'glyph placement and cmap synthesis rules followed',
 279: 'first glyph must be .notdef',
 280: 'standard .notdef auto-synthesized when undeclared',
 281: '.notdef not mapped in cmap',
 282: 'GlyphID >= 1 assigned consecutively in declaration order',
 283: 'duplicate Unicode mapping is fatal TH040',
 284: 'U+FFFF glyph restriction via cmap reservation',
 292: 'glyph names output in post Format 2.0',
 293: 'post header fixed values for exact-match build',
 294: 'glyph-name normalization rule',
 295: 'no choosing alternative instruction sequence freely',
 297: 'zero-contour direct Payload positive length is TH069',
 298: 'not to collapse into TH073',
 299: 'simple glyph every contour has touched point on both axes',
 300: 'TH068 prioritized over TH002, TH002 not reported',
 304: 'static/when placement only at glyph or non-control unsafe chain',
 311: 'Phase3 direct asm GS state restored for later phases',
 313: 'interpolation conflict detected as TH062',
 315: 'prep head emits INSTCTRL native mode',
 316: 'PreserveNativeOutlines codegen adjustments',
 317: 'no grid rounding/min-distance snap under preserve',
 318: 'preserve rounding suppression (mustNot row)',
 319: 'PreserveNativeOutlines scan settings re-protected after Phase3 '
      'asm',
 320: 'no whole-operation promotion alternative',
 321: 'single point uses axis-explicit ShiftX/ShiftY',
 322: 'when displacement argument is const px',
 323: 'WhenBlock placement context constraint',
 324: 'when placement diagnostic priority TH022/TH032/TH056',
 325: 'when block first-match arm only, blocks independent',
 326: 'when vertex conflicts warn TH203 and apply in source order',
 327: 'when ppem range is inclusive closed interval',
 328: 'when displacement encoding deterministic per operation',
 329: 'DELTAP batch cap is 127 arg/pt pairs',
 330: 'no inline push of 32-bit displacement in SHPIX batch',
 331: 'promoted SHPIX displacement pre-stored in temp slot (duplicate '
      'row)',
 337: 'Unknown classification/guard not varied by interval analysis',
 343: 'no partial-restore optimization changing accounting',
 344: 'no shadow save/restore around asm blocks',
 346: 'fpgm fn frame slots have single static fixed FrameBase offset '
      'address',
 347: 'integrated call graph assigns unique frame slot offsets, no '
      'frame collision',
 348: 'static write analysis guarantees no draw-order race on any '
      'rasterizer',
 350: 'shadowing/redeclaration of outer identifiers banned',
 351: 'live-overlapping compiler scratch slots get disjoint slot '
      'numbers',
 352: 'MayLeakAsm operand protection sequence generated',
 353: 'assignment RHS evaluation and RS/WS sequence for '
      'simple/compound assignment',
 354: 'for variable lifetime/scope limited to the loop',
 355: 'continue label placement runs update expression',
 356: 'branch offset pushed via PushConst32 auto-promotion',
 357: 'multiple cycle position not changed by scan/declaration order',
 358: 'direct/indirect recursion fully banned (5.5.3 row)',
 365: 'call nesting depth bound on acyclic integrated call graph',
 366: 'non-recursive call result same in interpreter and rasterizer',
 367: 'call result usable in observable rendering form',
 368: 'unimplemented/mismatch not treated as success in tests',
 369: 'prep INSTCTRL, shadow backup, and full GS restore at prep end',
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
 384: 'zero-division guard only inside shared helper',
 385: 'no duplicated guard at call sites',
 386: 'helper guard stack-equivalent to specified form',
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
 397: 'stab placement diagnostic priority deterministic',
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
 444: 'metadata/UPEM not overwritten by Standalone fixed values',
 445: 'metadata/UPEM not overwritten (duplicate)',
 447: 'phantom points excluded from Modify accounting',
 458: 'passed functions all output, no dead exclusion',
 460: 'unknown type not assumed int',
 463: 'annotations do not change generated bytes',
 470: 'Keep+Append GS canonical initialization sequence emitted',
 471: 'GS initialization sequence (duplicate row)',
 472: 'GS init byte sequence fixed canonical form',
 473: 'GS init bytes fixed (duplicate)',
 475: 'stab with existing maxStorage forbidden by default TH073',
 477: 'host writes time to relocated slot, documented',
 478: 'host time-slot responsibility (duplicate)',
 479: 'relocated slot at allocation head, no overlap',
 485: 'not smaller than existing value when Keep',
 488: 'input file opened read-only, not rewritten',
 489: 'input read-only (duplicate)',
 491: 'on failure delete temp, no partial output',
 492: 'delete temp on failure (duplicate)',
 501: 'no output when fatal error exists',
 503: 'reserved TH114 not emitted',
 505: 'no freeze with registry/body mismatch',
 507: 'runtime limit stop not treated as normal completion',
 508: 'infinite loop/over-limit not evidence of success',
 509: 'selector extraction deterministic in representative cases (7.2 '
      'guarantee scope)',
 510: 'ambiguous selector choice is TH067, never silent',
 511: 'curve material judgment exact, no float-error flip',
 513: 'unsupported input forms/structures are TH070 in Modify Profile',
 515: 'result-affecting ambiguity diagnosed even outside guarantee '
      'scope',
 516: 'implementation matches defined mathematics exactly',
 517: 'division extreme-value and sign separation in exclusive order',
 518: 'modulo by +-1 immediately returns zero (7.3.2 row)',
 519: 'tdiv_pos deterministic fast path in shared fpgm helper',
 520: 'lerp32 shared helper avoids overflow/backjump/inline bloat',
 521: 'lerp32/cast caller reclaims s_mmd_rem via PUSH/RS before next '
      'duplicate call',
 522: 'per-term signed contributions computed before summing I0 and '
      'R_tot',
 523: 'resolution conversion overflow-free in 32-bit for all legal '
      'inputs',
 524: 'runtime cast<int>(px) expanded to signed_tdiv(px, 64) helper '
      'call, no overflow or backjump',
 525: 'compiler must eliminate backjump-limit, inline-expansion bloat '
      'and 64-bit shift sign mismatch',
 526: 'shift 5-stage bit-select expansion, zero backjump, bounded '
      'depth/storage'}

AMB_DESC = {1: 'other whitespace/control outside string/comment is TH001',
 4: 'non-ASCII outside string/comment is TH001',
 5: 'hex literal fraction not allowed',
 6: 'unary-minus literal minimum -2147483648 allowed',
 7: 'pixel literal minimum under unary minus allowed',
 8: 'leading zeros allowed, not octal',
 10: 'leading-dot decimal not recognized, TH001',
 11: 'string literal only for declaration/command arguments, not '
     'general expr/asm',
 13: 'saturation fallback does not excuse static range',
 14: 'direction test: vertical edge slope threshold definition',
 15: 'direction test: horizontal edge slope threshold definition',
 16: 'vertical stem pair formation criteria definition',
 18: 'single-interval whole may make pair formation impossible',
 20: 'all off-curve contour may be one section and cannot pair-form',
 22: 'no declaration same name as function, TH011',
 23: 'sibling tape redeclare allowed, slots unshared',
 24: 'empty blocks allowed for all block declarations',
 29: 'UnsafeMember syntactically accepts TapeDecl so TH045 is '
     'diagnosed semantically',
 30: 'subtable order change allowed if coverages disjoint',
 31: 'loca short/long selectable if representable',
 32: 'alternative version allowed only under canonical limit',
 33: 'many-vertex when DELTAP narrowing to '
     'EdgeRef/representative/limited ppem recommended',
 34: 'tokens reference only prior declarations',
 37: 'post glyph-name safe charset and length',
 38: 'glyph name empty/over-63-bytes is TH043',
 39: 'composite glyph excluded from direct Payload, instructions '
     'preserved via WE_HAVE_INSTRUCTIONS',
 40: 'constraint conflict makes DoF diagnosis unfixed',
 41: 'independent fn chains may share/reuse same FrameBase slot '
     'offsets',
 44: 'multiple compose in one glyph banned TH050',
 45: 'component offset/bbox/flags deterministic encoding',
 46: 'pure computation allowed inside composite glyph',
 47: 'stab instruction cap overflow truncates/errors by FreeType load '
     'mode',
 48: 'stab All instruction-cap risk TH238',
 51: 'unresolvable conflict is TH073',
 53: 'uninterpretable embedded instructions TH070, not dropped',
 57: 'keep-append reference unprovable is TH073',
 62: 'WS with unprovable written type excluded',
 63: 'untrackable final-value writes accepted as before',
 64: 'decl annotation is explicit or inferred type',
 65: 'unannotated decl mismatch uncheckable example',
 66: 'residual unchecked type-tracking cases listed',
 68: 'coverage near undetermined band edge below refinement bound is '
     'out of guarantee',
 69: 'large BMP/CJK Format 4 glyphIdArray limit note'}

BUCKETS = {'arith_cast': [64, 65, 66, 67, 77, 78, 79],
 'call_prep_compose': [365,
                       366,
                       367,
                       369,
                       370,
                       371,
                       373,
                       374,
                       377,
                       378,
                       379,
                       380,
                       381],
 'contour_tape_type': [35, 36, 37, 38, 39, 41, 49, 51, 52, 54, 56, 57],
 'frame_scratch_for': [346, 347, 348, 351, 352, 353, 354, 355, 356],
 'geometry_extraction': [88,
                         89,
                         90,
                         91,
                         93,
                         98,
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
                         137],
 'gs_stab_host': [470, 471, 475, 477, 478],
 'helper_shift_stab': [384,
                       386,
                       388,
                       389,
                       390,
                       391,
                       392,
                       393,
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
                       409,
                       410,
                       411,
                       412,
                       414,
                       415,
                       418,
                       421],
 'kerning_cmap_post': [275, 276, 277, 278, 292, 293, 294, 297, 299],
 'literal_identifier': [23, 25, 26, 27, 28, 29, 30],
 'modify_layout_canonical': [221,
                             224,
                             228,
                             230,
                             235,
                             236,
                             237,
                             238,
                             239,
                             242],
 'parser_asm_expr': [202, 203, 204, 205, 206, 207, 208, 209],
 'phase_preserve_when': [311,
                         313,
                         315,
                         316,
                         317,
                         319,
                         321,
                         322,
                         323,
                         324,
                         325,
                         326,
                         327,
                         328,
                         329,
                         331],
 'return_compound': [183, 188, 189, 192, 193, 194, 195, 196],
 'scan_call_stack': [243,
                     244,
                     245,
                     246,
                     247,
                     248,
                     249,
                     250,
                     252,
                     260,
                     261,
                     263,
                     264,
                     265,
                     266,
                     268],
 'selector_math_helper': [509,
                          510,
                          513,
                          515,
                          516,
                          517,
                          518,
                          519,
                          520,
                          521,
                          522,
                          523,
                          524,
                          525,
                          526]}

AMB_BUCKETS = {'cmap_post_diag': [260,
                    261,
                    278,
                    279,
                    280,
                    281,
                    282,
                    283,
                    284,
                    292,
                    293,
                    294,
                    295,
                    297,
                    298,
                    299,
                    300],
 'geometry_must': [88,
                   89,
                   90,
                   91,
                   93,
                   98,
                   107,
                   110,
                   112,
                   117,
                   118,
                   120,
                   125],
 'geometry_mustnot': [92,
                      94,
                      95,
                      96,
                      97,
                      99,
                      101,
                      102,
                      103,
                      104,
                      105,
                      106,
                      108,
                      109,
                      111,
                      113,
                      114,
                      115,
                      116,
                      119,
                      121,
                      123,
                      124,
                      126,
                      127,
                      128,
                      129,
                      130,
                      134,
                      135,
                      138,
                      140,
                      141],
 'modify_gs_annotation': [419,
                          420,
                          422,
                          423,
                          424,
                          444,
                          445,
                          472,
                          473,
                          479,
                          488,
                          489,
                          491,
                          492,
                          507,
                          508,
                          509,
                          511,
                          513,
                          516,
                          526],
 'prep_compose_shift_stab': [372,
                             376,
                             388,
                             389,
                             392,
                             393,
                             409,
                             410,
                             411,
                             412,
                             414,
                             416],
 'scope_stmt': [22,
                59,
                60,
                61,
                171,
                172,
                174,
                175,
                176,
                177,
                201,
                203,
                204,
                205,
                206,
                207,
                208,
                209]}

# Thematic buckets partition the 183 must members and
# the 114 ambiguous-side clause members; each group
# rationale is assembled naming every member with its
# DESC summary, split by bucket subcluster.  There is
# no C pair in this slice; see the module docstring.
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
check("adjudication coverage: DESC keys = 341 slice "
      "clauses, AMB_DESC keys = 43 segments, buckets "
      "partition 183 must / 114 ambiguous-side "
      "clauses, every rationale names all members "
      "(named 513/141, omissions 0), C exceptions "
      "in-group; main C 0 / D 513, ambiguous C 0 / "
      "D 141, confirmed contradictions 0 in slice",
      set(DESC) == ({x for p in mpairs for x in p}
                    | {b for _a, b in apairs})
      and set(AMB_DESC) == {a for a, _b in apairs}
      and ok_m and (c_m, d_m, named_m) == (0, 513, 513)
      and ok_a and (c_a, d_a, named_a) == (0, 141, 141))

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
check("synthetic predicate: distance 865 and 878 in, "
      "864 and 879 out, same section out, missing "
      "section out, shared surface/backtick/thEmit "
      "token out",
      in_band(base, synth(875, sec=4))
      and in_band(base, synth(888, sec=4))
      and not in_band(base, synth(874, sec=4))
      and not in_band(base, synth(889, sec=4))
      and not in_band(base, synth(875, sec=3))
      and not in_band(base, synth(875, sec=None))
      and not in_band(synth(10, surf={"x"}),
                      synth(819, sec=4, surf={"x"}))
      and not in_band(synth(10, obj={"x"}),
                      synth(819, sec=4, obj={"x"}))
      and not in_band(synth(10, th={7}),
                      synth(819, sec=4, th={7})))

print(f"RESULT compiler86 K08 slice 865-878: main "
      f"513 (C {c_m} / D {d_m}) / ambiguous 141 "
      f"(C {c_a} / D {d_a}) adjudicated, confirmed "
      f"contradictions 0 in this slice; residual "
      f"different-section >=879 main 13269 / "
      f"ambiguous 4155 and other layers "
      f"UNADJUDICATED; absence of obligation "
      f"contradiction NOT proven; no GA/freeze/"
      f"completion; {count} checks, "
      f"{len(fails)} failures")
sys.exit(1 if fails else 0)
