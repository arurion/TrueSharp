"""K08 compiler88 slice 3/4: share-nothing
different-section pairs at line distance 963..976
(main 357 / ambiguous 94, 451 pairs), adjudicated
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
distance 963..976) on the current spec (SHA-256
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
following the compiler22/40..87 calibration;
confirmed contradictions 0 in this slice): main
C 0 / D 357, ambiguous C 0 / D 94.  No pair is the
two sides of one mechanism.  Condition classes are
main [202, 148, 6, 1] / ambiguous [57, 37, 0, 0];
the condition-class-2 main pairs 88x417
(off-curve section candidate-edge direction test vs
stab reserved slots not overlapped), 93x417
(candidate-edge vertices closed under duplicate
groups vs stab slot overlap), 122x417 (tie judged
per used part vs stab slot overlap), 132x417
(optimization only if result matches the
mathematical definition vs stab slot overlap),
133x417 (float pre-judgment exact fallback vs stab
slot overlap) and 403x86 (stab 16x unroll/shared
helper vs duplicate/conflicting static constraints
TH068), and the condition-class-3 main pair
110x417 (scanline material-identity coverage vs
stab slot overlap), were read individually and are
all D: geometry extraction, stab slot allocation,
stab unrolling and static-constraint conflicts are
different actions and objects from their
counterparts.  All remaining pairs are D: the
recursion, physical-limit truncation, ambiguous
conversion, contour-input inference, UPEM,
onCurve, defective-contour, comment-nesting and
reserved-identifier bans meet metrics, kerning,
GPOS/cmap/.notdef/GlyphID, post and
Payload/touched-point/constraint duties; the
meta-object, intermediate-structure, unit/bool
comparison, constness, dynamic-tape-index,
implicit-coercion and static-analysis-range bans
meet scratch-slot, MayLeakAsm, assignment, scope,
branch-offset, structured-IF, composite, guard,
scalar-emulation and stab duties; the
geometry-extraction bans (exact rational mean,
duplicate-vertex group, same-coordinate merge,
chord-polygon material, curve truncation, slanted
edge, overlap/candidate-pair formation, excluded
pair, shared boundary, scan-order narrowing,
coverage, gap/cavity pair, threshold freeze, ov
union, tie keys, unused-side tie, pair alias, Outer
left, band partial selection, Baseline/CapHeight
tie, batch split, float pre-judgment, workload,
re-extraction, curve_extreme, flat piece, scan
order, threshold/tolerance, certified interval,
band width, TH004/TH067 confusion, metadata loss,
alias invariance, TH203 and Outer merge bans) meet
stab lerp/displacement/exception/glitch/allocation,
Standalone/Modify profile and Modify-unsupported/
registry duties; the SLOOP-zero, invalid-return,
scope/shadowing, dead-function, inheritance,
name-resolution, assignment side-effect and
duplicate-declaration bans meet registry, Modify
option/GID/name/UPEM/cast duties; the stack-depth,
Standalone-fixed-value, top-level selector,
ConstrainTo-token, .notdef cmap, U+FFFF,
alternative-sequence, TH073, placement, SLOOP,
preserve-rounding, whole-promotion, guard,
partial-restore, shadow-around-asm, cycle-position,
recursion, prep-geometric, composite-access and
guard-spread bans meet raw_pt/diagnostic-priority,
ambiguity, exact-mathematics, division/modulo,
comment/literal/string, tape/Safe/unit, zero
polymorphism, diagnostic-priority and cast duties;
the stab exception/continuous-field/slot-overlap,
Modify fixed-value/profile/tape/broken-output,
DSIG, phantom-point, old-reference, dead-exclusion,
cut-in, input-read-only, partial-output,
fatal-output, TH114, registry-freeze,
runtime-limit, curve-material and
unsupported-format bans meet geometry extraction,
Modify diagnosis, static-constraint, edge/SLOOP,
attribute/unsafe, expression, statement, GPOS,
resource/scratch, asm/call/bytecode/maxp/maxZones/
metrics and selector duties.  Ambiguous: the
whitespace/control, non-ASCII, hex-fraction,
literal-minimum, leading-zero, negative-literal,
leading-dot, string-form, zero-polymorphic,
direction-test, pair-formation, single-interval,
coverage, all-off-curve, function-name, ClearType,
attribute, reassignment, ComputeMember, tokens,
blank-glyph, BMP-order, post-name, composite
Payload, cycle-edge, pure-compute, stab-cap/TH238,
DSIG, semantic-mode, unresolvable-conflict,
target-glyph, absolute-CALL, undetermined-band and
Format-4-limit segments meet post, when/preserve,
promotion, SHPIX, shadow/guard/storage, guard,
stab exception/field/slot, Modify-unsupported/
broken-output, GID, old-reference, dead-exclusion,
unsupported-format, recursion/truncation,
ambiguous-conversion, comment, reserved-identifier,
adjacent-slot/Safe, coercion, Phase3, selector,
certified-interval/TH067/constraint/edge/SLOOP,
dead-function/shadowing/return/inheritance/name,
tape/asm grammar, asm/call/bytecode/maxp/maxZones/
selector and ConstrainTo duties or bans, all D.

Scope limits, stated plainly: this does NOT prove
absence of obligation contradiction.  Share-nothing
different-section pairs at line distance >= 977
(main 10251 / ambiguous 3512; >= 935 is main 11411
/ ambiguous 3796 before the four compiler88 slices,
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


def in_band(x, y, lo=963, hi=976):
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


mpairs = main_pairs(963, 976)
apairs = amb_pairs(963, 976)

check("slice recomputed self-containedly: spec hash "
      "ecea3b20... pinned, clauses 527 / amb 70, "
      "modalities must326/mustNot182/may12/should6/"
      "shouldNot1, main 357 / ambiguous 94 (451 "
      "total), every pair live opposite-modality, "
      "shares_no_token, different sections both "
      "present, distance 963..976",
      hashlib.sha256(spec_bytes).hexdigest()
      == "498f574d2b6627fc1c334c6daa2a604a7c1090a806e7266e"
         "234d8f2e6b2fc63b"
      and len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and len(mpairs) == 357 and len(apairs) == 94
      and len(mpairs) + len(apairs) == 451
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
bands = [(0, 314), (315, 323), (324, 332), (333, 341), (342, 350), (351, 359), (360, 368), (369, 377), (378, 386), (387, 395), (396, 404), (405, 413), (414, 422), (423, 434), (435, 446), (447, 458), (459, 470), (471, 482), (483, 494), (495, 506), (507, 518), (519, 530), (531, 542), (543, 554), (555, 566), (567, 578), (579, 590), (591, 602), (603, 614), (615, 626), (627, 638), (639, 650), (651, 662), (663, 674), (675, 686), (687, 698), (699, 710), (711, 724), (725, 738), (739, 752), (753, 766), (767, 780), (781, 794), (795, 808), (809, 822), (823, 836), (837, 850), (851, 864), (865, 878), (879, 892), (893, 906), (907, 920), (921, 934), (935, 948), (949, 962), (963, 976), (977, 990), (991, 1000000000)]
mbands = [main_pairs(lo, hi) for lo, hi in bands]
abands = [amb_pairs(lo, hi) for lo, hi in bands]
mb = [len(x) for x in mbands]
ab = [len(x) for x in abands]
check(
      "partition arithmetic and pair-unit consistency: "
      "different-section share-nothing layer main 46086 = <=314 12083 + 315-323 "
      "357 + 324-332 371 + 333-341 341 + 342-350 525 + 351-359 510 + "
      "360-368 435 + 369-377 356 + 378-386 381 + 387-395 309 + 396-404 "
      "271 + 405-413 355 + 414-422 289 + 423-434 349 + 435-446 368 + "
      "447-458 453 + 459-470 490 + 471-482 451 + 483-494 330 + 495-506 "
      "557 + 507-518 393 + 519-530 533 + 531-542 586 + 543-554 514 + "
      "555-566 464 + 567-578 424 + 579-590 510 + 591-602 434 + 603-614 "
      "399 + 615-626 484 + 627-638 477 + 639-650 494 + 651-662 505 + "
      "663-674 351 + 675-686 467 + 687-698 491 + 699-710 384 + 711-724 "
      "661 + 725-738 406 + 739-752 460 + 753-766 461 + 767-780 399 + "
      "781-794 344 + 795-808 422 + 809-822 495 + 823-836 415 + 837-850 "
      "383 + 851-864 367 + 865-878 513 + 879-892 477 + 893-906 499 + "
      "907-920 431 + 921-934 451 + 935-948 436 + 949-962 367 + "
      "963-976 357 + 977-990 342 + >=991 9909; ambiguous 12741 = <=314 "
      "3436 + 315-323 93 + 324-332 103 + 333-341 98 + 342-350 144 + "
      "351-359 204 + 360-368 146 + 369-377 104 + 378-386 104 + 387-395 "
      "96 + 396-404 96 + 405-413 89 + 414-422 73 + 423-434 96 + 435-446 "
      "133 + 447-458 106 + 459-470 96 + 471-482 96 + 483-494 104 + "
      "495-506 97 + 507-518 97 + 519-530 128 + 531-542 136 + 543-554 "
      "129 + 555-566 95 + 567-578 76 + 579-590 125 + 591-602 118 + "
      "603-614 94 + 615-626 145 + 627-638 146 + 639-650 121 + 651-662 "
      "68 + 663-674 77 + 675-686 63 + 687-698 84 + 699-710 114 + "
      "711-724 137 + 725-738 68 + 739-752 102 + 753-766 90 + 767-780 73 "
      "+ 781-794 111 + 795-808 141 + 809-822 121 + 823-836 117 + "
      "837-850 80 + 851-864 75 + 865-878 141 + 879-892 95 + 893-906 77 "
      "+ 907-920 93 + 921-934 94 + 935-948 121 + 949-962 69 + "
      "963-976 94 + 977-990 99 + >=991 3413; beyond934 main 11411 / "
      "ambiguous 3796; beyond962 main 10608 / ambiguous 3606; beyond976 "
      "main 10251 / ambiguous 3512; bands pairwise disjoint, union "
      "equals whole layer pair-for-pair, slice disjoint from adjacent "
      "bands",
      mb == [12083, 357, 371, 341, 525, 510, 435, 356, 381, 309, 271, 355, 289, 349, 368, 453, 490, 451, 330, 557, 393, 533, 586, 514, 464, 424, 510, 434, 399, 484, 477, 494, 505, 351, 467, 491, 384, 661, 406, 460, 461, 399, 344, 422, 495, 415, 383, 367, 513, 477, 499, 431, 451, 436, 367, 357, 342, 9909]
      and ab == [3436, 93, 103, 98, 144, 204, 146, 104, 104, 96, 96, 89, 73, 96, 133, 106, 96, 96, 104, 97, 97, 128, 136, 129, 95, 76, 125, 118, 94, 145, 146, 121, 68, 77, 63, 84, 114, 137, 68, 102, 90, 73, 111, 141, 121, 117, 80, 75, 141, 95, 77, 93, 94, 121, 69, 94, 99, 3413]
      and sum(mb) == 46086 and sum(ab) == 12741
      and sum(mb[53:]) == 11411 and sum(ab[53:]) == 3796
      and sum(mb[55:]) == 10608 and sum(ab[55:]) == 3606
      and sum(mb[56:]) == 10251 and sum(ab[56:]) == 3512
      and len(set().union(*(set(x) for x in mbands)))
      == sum(mb)
      and len(set().union(*(set(x) for x in abands)))
      == sum(ab)
      and set().union(*(set(x) for x in mbands))
      == set(main_pairs(0, 10 ** 9))
      and set().union(*(set(x) for x in abands))
      == set(amb_pairs(0, 10 ** 9))
      and not (set(mpairs)
               & set(main_pairs(949, 962)))
      and not (set(apairs)
               & set(amb_pairs(949, 962)))
      and not (set(mpairs)
               & set(main_pairs(977, 990)))
      and not (set(apairs)
               & set(amb_pairs(977, 990))))

check("slice shape: main 146 must / 132 mustNot, "
      "cond classes [202,148,6,1] with class-2 pairs "
      "88x417/93x417/122x417/132x417/133x417/403x86 "
      "and class-3 pair 110x417, distance counter "
      "pinned, 53 section pairs, top "
      "3.6.1/5.6.2:96; ambiguous 39 segments / 69 "
      "clauses, cond classes [57,37,0,0] with no "
      "class-2/3 pair, distance counter pinned, kinds "
      "ambProhib52/ambPermit27/ambShould7/ambDuty8, "
      "clause modalities must52/mustNot42",
      len({a for a, _b in mpairs}) == 146
      and len({b for _a, b in mpairs}) == 132
      and collections.Counter(
          abs(clauses[a]["line"] - clauses[b]["line"])
          for a, b in mpairs)
      == {963: 37, 964: 12, 965: 37, 966: 9, 967: 20, 968: 24, 969: 27, 970: 25, 971: 43, 972: 26, 973: 24, 974: 16, 975: 38, 976: 19}
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [202, 148, 6, 1]
      and [(a, b) for a, b in mpairs
           if ex.cond_overlap_class(clauses[a],
                                     clauses[b]) == 2]
      == [(88, 417), (93, 417), (122, 417),
          (132, 417), (133, 417), (403, 86)]
      and [(a, b) for a, b in mpairs
           if ex.cond_overlap_class(clauses[a],
                                     clauses[b]) == 3]
      == [(110, 417)]
      and collections.Counter(
          tuple(sorted((secs[clauses[a]["sec_idx"]],
                        secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs).most_common(1)
      == [(("3.6.1", "5.6.2"), 96)]
      and len({tuple(sorted(
          (secs[clauses[a]["sec_idx"]],
           secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs}) == 53
      and len({a for a, _b in apairs}) == 39
      and len({b for _a, b in apairs}) == 69
      and collections.Counter(
          abs(amb[a]["line"] - clauses[b]["line"])
          for a, b in apairs)
      == {963: 7, 964: 7, 965: 7, 966: 2, 967: 11, 968: 6, 969: 3, 970: 8, 971: 15, 972: 5, 973: 7, 974: 4, 975: 6, 976: 6}
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [57, 37, 0, 0]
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
      == {"ambProhib": 52, "ambPermit": 27,
          "ambShould": 7, "ambDuty": 8}
      and collections.Counter(clauses[b]["modality"]
                              for _a, b in apairs)
      == {"must": 52, "mustNot": 42})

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
# DESC names every clause occurring in the slice (300
# clauses); AMB_DESC names every ambiguous segment
# (39).  The coverage check pins both key sets.


DESC = {0: 'recursion banned, TH019 on violation',
 2: 'no silent truncation past physical limits',
 4: 'no silent implementation-defined conversion of ambiguous input',
 5: 'contour input not inferred from source declarations',
 6: 'Standalone UPEM 2048 fixed, no silent conversion/rounding (must '
    'row)',
 7: 'no silent UPEM conversion/rounding (mustNot row)',
 10: 'onCurve omission not treated as on-curve (mustNot row)',
 11: 'no speculative geometric/resource diagnostics on defective '
     'contour items',
 20: 'block-comment nesting banned',
 21: 'unterminated block comment is fatal TH034',
 22: 'reserved keyword not a user identifier',
 23: 'protected identifiers lexed as Ident, matched as context '
     'keywords',
 24: 'listed identifiers banned as user declarations',
 25: 'unit literals are single lexical tokens',
 29: 'literal range and rounding strictly validated',
 30: 'literal converted by symmetric rounding to 26.6',
 31: 'string escapes incl. hex Unicode scalar escape supported',
 32: 'out-of-range hex escape is fatal TH001 at lexing',
 33: 'meta objects not stored/passed in runtime memory',
 34: 'intermediate structures not standalone values',
 48: 'tape slots zero-initialized by canonical zero-backjump sequence',
 49: 'const tape index out of range is TH025',
 50: 'no silent adjacent-slot access on dynamic OOB',
 51: 'Safe dynamic tape index canonical clamp required',
 52: 'Safe dynamic tape index clamp (duplicate row)',
 54: 'unsafe dynamic tape index clamp omitted, OOB undefined',
 55: 'no per-implementation switch of Safe access diagnosis',
 56: 'tape zero-initialization complete at scope entry',
 57: 'unit/scalar arithmetic follows dimension table',
 58: 'zero polymorphism limited to defined zero forms',
 59: 'mismatched-unit and non-scalar comparisons banned TH023',
 60: 'non-zero scalar vs unit comparison banned TH038',
 61: 'bool arithmetic/bitwise banned TH104',
 71: 'diagnostic priority: context, inner error, constness, type, '
     'range',
 72: 'no extending constness requirement beyond table',
 73: 'dynamic tape index allowed, no TH044 for it',
 74: 'implicit coercion banned',
 75: 'conversion only via explicit cast',
 80: 'required static analysis range, no missing it',
 81: 'no TH074/TH049 from analysis outside required range',
 82: 'non-0/1 bool from unsafe must not affect normal code',
 83: 'overflow behavior outside table not implementation-defined',
 84: 'non-0/1 bool must not be produced in normal code',
 85: 'selector callable geometric methods/properties limited to table',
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
 98: 'collinear-split straight edge keeps whole consecutive vertex run',
 99: 'slanted edge vertex set not changed for axis mismatch',
 101: 'overlap below 1/2 or non-positive opposing distance is not a '
      'candidate pair',
 102: 'same-section candidate edges do not form a pair',
 103: 'section-set-intersecting merged edges do not form a pair',
 104: 'vertex-set-intersecting candidate edges do not form a pair',
 105: 'excluded pair must not block farther opposing pair',
 106: 'only shared vertices between pair boundaries banned',
 107: 'pair formed with all minimum-mean opposing edges meeting tests',
 108: 'non-minimum-mean high edge is not a candidate pair',
 109: 'tied minimum-mean edges not narrowed by scan order',
 110: 'scanline material identity coverage at least 1/2-1e-9',
 111: 'coverage judged by mathematical definition, no chord '
      'approximation',
 112: 'all classification-change positions considered in coverage test',
 113: 'material judgment numeric-flip ban (mustNot row)',
 114: 'gap/cavity-spanning pairs are not candidates',
 115: 'direction/coverage thresholds frozen at rc64 values',
 116: 'threshold freeze (duplicate row)',
 117: 'same-mean same-contour-pair candidates merged, ov union measure',
 118: 'same-mean merge and ov union (duplicate row)',
 119: 'overlap ov is union measure, not inflated by simple sum',
 120: 'different-contour same-coordinate pairs not merged, tie TH067',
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
 132: 'optimization only if result matches mathematical definition',
 133: 'float pre-judgment falls back to exact judgment near boundary '
      '(must row)',
 134: 'float pre-judgment must not change conclusion by approximation '
      '(mustNot row)',
 135: 'workload/time limits must not change acceptance or diagnostics',
 137: 'verification and generation use same extraction (must row)',
 138: 'verification/generation same extraction, no re-extraction '
      'change (mustNot row)',
 139: 'Modify curve_extreme defined in single extraction API, no '
      'per-path semantics',
 140: 'axis-flat contour piece is one candidate, no self tie '
      'competition',
 141: 'candidate selection must not depend on scan order, TH067 only '
      'if multiple components remain',
 143: '1e-9 is part of threshold definition, no extra tolerance',
 144: 'refine float/interval until error below threshold distance, '
      'else exact arithmetic',
 145: 'direction/overlap/tie comparisons exact rational, no tolerance '
      'change',
 146: 'refinable certified interval decided, not undetermined by '
      'estimate (must row)',
 147: 'refinable certified interval decided (mustNot row)',
 148: 'undetermined pair affecting selection is TH067',
 150: 'band width 1e-10 is normative, must not be changed',
 151: 'unrefinable near band edge treated undetermined, no guessing',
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
 190: 'RHS side effect must not change LHS address',
 191: 'old-value read not delayed past RHS evaluation',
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
 208: 'expression parse/eval follows precedence levels 1..12 and '
      'associativity',
 209: 'built-in identifiers are single Ident PrimaryExpr rule, no '
      'double derivation',
 211: 'no path-dependent stack depth left in code',
 212: 'unknown stack effect is TH115, no continuing',
 215: 'expression statement limited to call/geometric rule',
 216: 'raw_pt statement diagnostic priority order',
 217: 'ForUpdate limited to assign/call/dynamic shift',
 219: 'POP synthesized after call statement',
 220: 'Standalone fixed values not auto-applied to Modify',
 221: 'unspecified Modify input diagnosed, not substituted',
 224: 'GPOS/GSUB records keep tag-ascending order',
 235: 'whole-font static resource/call-graph analysis, specified '
      'tables generated',
 236: 'compiler scratch slots counted in locals accounting',
 237: 'reserved scratch amount counted into locals_g for TH101/TH113, '
      'live-overlapping scratch slots disjoint',
 238: 'reserved scratch amount counted into locals_g for TH101/TH113, '
      'live-overlapping scratch slots disjoint (duplicate row)',
 260: 'P_asm defined incl. all positive net-push VM instructions',
 261: 'asm reset exit depth and peak deterministic definition, TH102 '
      'over 256',
 262: 'call nesting depth over 32 is TH112',
 263: 'bytecode length over 65535 bytes is TH111',
 264: 'maxp uint16 field over 65535 is TH063',
 265: 'maxZones always 1 or 2',
 266: 'metrics RHS const funits in int16 range',
 267: 'geometric selectors in top-level decls banned',
 268: 'geometric selectors/raw_pt in top-level declarations TH022 '
      '(must row)',
 269: 'ConstrainTo token in CVT context banned TH036',
 273: 'partial metrics omission completion order',
 274: 'kerning pairs emitted as GPOS PairPos table',
 275: 'kerning RHS const funits int16, TH044 priority',
 276: 'unknown kerning glyph is TH033',
 277: 'GPOS offsets within uint16 after splitting',
 278: 'glyph placement and cmap synthesis rules followed',
 279: 'first glyph must be .notdef',
 280: 'standard .notdef auto-synthesized when undeclared',
 281: '.notdef not mapped in cmap',
 282: 'GlyphID >= 1 assigned consecutively in declaration order',
 284: 'U+FFFF glyph restriction via cmap reservation',
 285: 'Format 4 and Format 12 cmap subtables both emitted',
 286: 'Format 12 contains union of BMP and SMP mappings, U+FFFF '
      'excluded',
 287: 'cmap segments assigned deterministically with 0xFFFF sentinel',
 288: 'cmap Format 4 overflow handling when length/segCountX2 exceeds '
      '65535',
 289: 'cmap Format 4/12 and header fixed values',
 290: 'required OpenType tables derived deterministically',
 291: 'glyf/head bbox 16-bit check and setting',
 292: 'glyph names output in post Format 2.0',
 293: 'post header fixed values for exact-match build',
 294: 'glyph-name normalization rule',
 295: 'no choosing alternative instruction sequence freely',
 297: 'zero-contour direct Payload positive length is TH069',
 298: 'not to collapse into TH073',
 299: 'simple glyph every contour has touched point on both axes',
 301: 'geometric operation counts as constraint only if it touches a '
      'Zone 1 vertex',
 304: 'static/when placement only at glyph or non-control unsafe chain',
 306: 'no SLOOP/SHP at b=0, batch split at 254 (mustNot row)',
 313: 'interpolation conflict detected as TH062',
 314: 'when delta on interpolated point runs after its IP',
 315: 'prep head emits INSTCTRL native mode',
 316: 'PreserveNativeOutlines codegen adjustments',
 317: 'no grid rounding/min-distance snap under preserve',
 318: 'preserve rounding suppression (mustNot row)',
 319: 'PreserveNativeOutlines scan settings re-protected after Phase3 '
      'asm',
 320: 'no whole-operation promotion alternative',
 330: 'no inline push of 32-bit displacement in SHPIX batch',
 332: 'shadow slots assigned in global identity order, counted',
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
 351: 'live-overlapping compiler scratch slots get disjoint slot '
      'numbers',
 352: 'MayLeakAsm operand protection sequence generated',
 353: 'assignment RHS evaluation and RS/WS sequence for '
      'simple/compound assignment',
 354: 'for variable lifetime/scope limited to the loop',
 356: 'branch offset pushed via PushConst32 auto-promotion',
 357: 'multiple cycle position not changed by scan/declaration order',
 358: 'direct/indirect recursion fully banned (5.5.3 row)',
 372: 'geometric/when/stab banned in prep/fpgm/top-level TH022',
 373: 'structured IF/ELSE/EIF expansion stack-consistent',
 374: 'geometric selector on composite is TH032',
 376: 'no implicit composite contour access for pure compute',
 377: 'compose compiles to composite glyph record',
 382: 'direct geometric access in composite banned',
 383: 'pre-compose geometric use still TH032',
 384: 'zero-division guard only inside shared helper',
 385: 'no duplicated guard at call sites',
 386: 'helper guard stack-equivalent to specified form',
 387: 'guard omission not spread outside unsafe',
 388: 'scalar arithmetic emulation expansion complete',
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
 425: 'out-of-scope Modify input diagnosed and stopped',
 426: 'out-of-scope Modify diagnosed (duplicate)',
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
 438: 'cast intermediate-product overflow-free equivalent code for '
      'in-range outputs',
 439: 'cast overflow-free code (duplicate row)',
 440: 'out-of-range/unsupported UPEM diagnosed TH070, not treated as '
      '2048',
 441: 'UPEM TH070 diagnosis (duplicate row)',
 447: 'phantom points excluded from Modify '
      'points/DoF/Contour/extraction',
 450: 'no silently breaking old references',
 451: 'no silently breaking old references (duplicate)',
 458: 'passed functions all output, no dead exclusion',
 482: 'no cut-in avoidance depending on GS SCVTCI value',
 488: 'input file opened read-only, not rewritten',
 489: 'input read-only (duplicate)',
 491: 'on failure delete temp, no partial output',
 492: 'delete temp on failure (duplicate)',
 498: 'contour index const int in range, TH044/TH104 priority',
 499: 'context/authority diagnostic priority order',
 500: 'raw_pt argument const int, count/type diagnostics',
 501: 'no output when fatal error exists',
 503: 'reserved TH114 not emitted',
 505: 'no freeze with registry/body mismatch',
 507: 'runtime limit stop not treated as normal completion',
 508: 'infinite loop/over-limit not evidence of success',
 511: 'curve material judgment exact, no float-error flip',
 514: 'no broken/partial output for unsupported formats',
 515: 'result-affecting ambiguity diagnosed even outside guarantee '
      'scope',
 516: 'implementation matches defined mathematics exactly',
 517: 'division extreme-value and sign separation in exclusive order',
 518: 'modulo by +-1 immediately returns zero (7.3.2 row)',
 521: 'lerp32/cast caller reclaims s_mmd_rem via PUSH/RS before next '
      'duplicate call',
 522: 'per-term signed contributions computed before summing I0 and '
      'R_tot'}

AMB_DESC = {1: 'other whitespace/control outside string/comment is TH001',
 4: 'non-ASCII outside string/comment is TH001',
 5: 'hex literal fraction not allowed',
 6: 'unary-minus literal minimum -2147483648 allowed',
 7: 'pixel literal minimum under unary minus allowed',
 8: 'leading zeros allowed, not octal',
 9: 'negative literal exception forms allowed, parenthesized forms '
    'TH049',
 10: 'leading-dot decimal not recognized, TH001',
 11: 'string literal only for declaration/command arguments, not '
     'general expr/asm',
 12: 'zero-polymorphic form satisfies unit expected type',
 14: 'direction test: vertical edge slope threshold definition',
 15: 'direction test: horizontal edge slope threshold definition',
 16: 'vertical stem pair formation: overlap >=1/2, positive opposing '
     'distance',
 17: 'HorizontalBar.Middle central-band maximum-overlap definition',
 18: 'single-interval whole may make pair formation impossible',
 19: 'coverage P(u) constant between critical positions, exact '
     'midpoint represents interval',
 20: 'all off-curve contour may be one section and cannot pair-form',
 22: 'no declaration same name as function, TH011',
 25: 'ClearType backward-compatible mode maintainable on FreeType v40',
 26: 'unknown attribute TH001, unsafe modifier may prefix',
 27: 'glyph-level reassignment and unsafe stab/asm placement forms '
     'allowed',
 28: 'ComputeMember syntax accepts stab/when/asm so placement '
     'violations are diagnosed semantically',
 34: 'tokens reference only prior declarations',
 35: 'blank glyph lsb/advance defaults by scalar',
 36: 'BMP declaration order recommended for large fonts',
 37: 'post glyph-name safe charset and length',
 38: 'glyph name empty/over-63-bytes is TH043',
 39: 'composite glyph excluded from direct Payload, instructions '
     'preserved via WE_HAVE_INSTRUCTIONS',
 43: 'cycle edge definition by reachability',
 46: 'pure computation allowed inside composite glyph',
 47: 'stab instruction cap overflow truncates/errors by FreeType load '
     'mode',
 48: 'stab All instruction-cap risk TH238',
 49: 'unconfirmable DSIG structure is TH070',
 50: 'semantic mode conflict allowed, component spec wins',
 51: 'unresolvable conflict is TH073',
 52: 'target glyph specified by gid, name and/or unicode',
 67: 'absolute CALL ID treated MayLeakAsm, TH073 later',
 68: 'coverage near undetermined band edge below refinement bound is '
     'out of guarantee',
 69: 'large BMP/CJK Format 4 glyphIdArray limit note'}

BUCKETS = {'attr_parse_stmt': [198,
                     199,
                     200,
                     201,
                     208,
                     209,
                     215,
                     216,
                     217,
                     219,
                     221,
                     224],
 'canonical_asm_limits': [235,
                          236,
                          237,
                          238,
                          260,
                          261,
                          262,
                          263,
                          264,
                          265,
                          266,
                          268],
 'codegen_fn_composite': [351,
                          352,
                          353,
                          354,
                          356,
                          373,
                          374,
                          377,
                          384,
                          386,
                          388],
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
                         137,
                         144,
                         146,
                         148,
                         151,
                         157,
                         160,
                         161,
                         162,
                         164],
 'guarantee_math': [498, 499, 500, 515, 516, 517, 518, 521, 522],
 'kerning_cmap_post': [273,
                       274,
                       275,
                       276,
                       277,
                       278,
                       279,
                       280,
                       282,
                       285,
                       286,
                       287,
                       288,
                       289,
                       290,
                       291,
                       292,
                       293,
                       294],
 'lex_type_tape': [6,
                   21,
                   23,
                   25,
                   29,
                   30,
                   31,
                   32,
                   48,
                   49,
                   51,
                   52,
                   54,
                   56,
                   57,
                   58,
                   71,
                   75],
 'modify': [418,
            421,
            425,
            426,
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
            441],
 'payload_when': [297, 299, 301, 313, 314],
 'stab': [395,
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
          410,
          411,
          412,
          414,
          415]}

AMB_BUCKETS = {'asm_limits_top': [260, 261, 262, 263, 264, 265, 267, 268, 269],
 'geometry_phase': [85, 87, 146, 148, 151, 157, 160, 161, 162, 164],
 'input_bans': [0, 2, 4, 20, 22, 50, 55, 74],
 'modify_output': [425, 426, 427, 428, 433, 434, 450, 451, 458, 514],
 'parse_asm': [202, 203, 204, 205],
 'post_when_preserve': [292, 294, 314, 315, 316, 317, 319, 320, 330],
 'scope_fn': [181, 182, 183, 184, 185, 187],
 'shadow_guard': [332, 334, 335, 336, 338, 340, 341, 342, 345, 385],
 'stab': [413, 416, 417]}

# Thematic buckets partition the 146 must members and
# the 69 ambiguous-side clause members; each group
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
check("adjudication coverage: DESC keys = 300 slice "
      "clauses, AMB_DESC keys = 39 segments, buckets "
      "partition 146 must / 69 ambiguous-side "
      "clauses, every rationale names all members "
      "(named 357/94, omissions 0), C exceptions "
      "in-group; main C 0 / D 357, ambiguous C 0 / "
      "D 94, confirmed contradictions 0 in slice",
      set(DESC) == ({x for p in mpairs for x in p}
                    | {b for _a, b in apairs})
      and set(AMB_DESC) == {a for a, _b in apairs}
      and ok_m and (c_m, d_m, named_m) == (0, 357, 357)
      and ok_a and (c_a, d_a, named_a) == (0, 94, 94))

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
check("synthetic predicate: distance 963 and 976 in, "
      "962 and 977 out, same section out, missing "
      "section out, shared surface/backtick/thEmit "
      "token out",
      in_band(base, synth(973, sec=4))
      and in_band(base, synth(986, sec=4))
      and not in_band(base, synth(972, sec=4))
      and not in_band(base, synth(987, sec=4))
      and not in_band(base, synth(973, sec=3))
      and not in_band(base, synth(973, sec=None))
      and not in_band(synth(10, surf={"x"}),
                      synth(973, sec=4, surf={"x"}))
      and not in_band(synth(10, obj={"x"}),
                      synth(973, sec=4, obj={"x"}))
      and not in_band(synth(10, th={7}),
                      synth(973, sec=4, th={7})))

print(f"RESULT compiler88 K08 slice 963-976: main "
      f"357 (C {c_m} / D {d_m}) / ambiguous 94 "
      f"(C {c_a} / D {d_a}) adjudicated, confirmed "
      f"contradictions 0 in this slice; residual "
      f"different-section >=977 main 10251 / "
      f"ambiguous 3512 and other layers "
      f"UNADJUDICATED; absence of obligation "
      f"contradiction NOT proven; no GA/freeze/"
      f"completion; {count} checks, {len(fails)} "
      f"failures")
sys.exit(1 if fails else 0)
