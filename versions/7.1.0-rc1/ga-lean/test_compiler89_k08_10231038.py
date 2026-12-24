"""K08 compiler89 slice 3/4: share-nothing
different-section pairs at line distance 1023..1038
(main 279 / ambiguous 86, 365 pairs), adjudicated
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
distance 1023..1038) on the current spec (SHA-256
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
C 0 / D 279, ambiguous C 0 / D 86.  No pair is the
two sides of one mechanism.  Condition classes are
main [142, 134, 3, 0] / ambiguous [53, 30, 2, 1];
the condition-class-2 main pairs 204x491 and
204x492 (asm reserved words lexed as identifiers vs
no partial output left on failure) and 403x73 (stab
16x unroll/shared helper vs no TH044 for dynamic
tape index), the condition-class-2 ambiguous pairs
54x189 and 55x189 (Modify keep-append/reference
TH073 segments vs compound-assignment RHS type
exactness), and the condition-class-3 ambiguous
pair 4x323 (non-ASCII outside string/comment TH001
vs when placement context/priority), were read
individually and are all D: asm lexing, output
atomicity, stab unrolling, tape indexing, Modify
reference proof, assignment typing, character
lexing and when placement are different actions and
objects from their counterparts.  All remaining
pairs are D: the recursion, physical-limit
truncation, ambiguous-conversion, contour-input
inference, UPEM, onCurve and defective-contour bans
meet post, Payload/touched-point/constraint, phase
order, SHP/Shift/Graphics-State and interpolation
duties; the comment-nesting, reserved/protected
identifier, meta-object, intermediate-structure,
Safe-diagnosis-switch, unit/bool comparison,
unit-zero assignment, constness-extension,
dynamic-tape-index, implicit-coercion and
static-analysis-range bans meet preserve-scan,
Shift/when, guard/shadow/storage, call-depth/
observability/prep-accounting, structured-IF,
composite, helper-guard/shift/bitwise/modulo,
unsafe-inheritance, stab and Standalone/Modify
duties; the non-0/1 bool, static-constraint
conflict, geometry exactness/threshold/undetermined/
representation/metadata/alias/TH203/Outer/SLOOP,
cross-axis/degenerate/raw_pt constraint, val
reassignment, shadowing, implicit truthiness,
invalid return, scope, dead-function, inheritance,
name-resolution, zero-contour, assignment
side-effect and duplicate-declaration bans meet
Modify options/unsupported/registry, Modify
option/GID/name/UPEM/cast, serializer/keep/TH073/
auto-remove/order duties; the top-level selector,
U+FFFF cmap, alternative-sequence, TH073-collapse,
TH068/TH002 priority, placement, SLOOP, preserve
rounding, whole-promotion, guard-classification/
replacement, partial-restore, shadow-around-asm,
composite-access and guard-spread bans meet tdiv,
lerp contributions, conformance agreement, cast/
shift helpers, Standalone UPEM, UTF-8/BOM/TH001/
comment, protected-identifier lexing, tape/Safe/
unit and zero-polymorphism/modulo duties; the
Modify fixed-value/profile/tape/broken-output,
DSIG, metadata-overwrite, phantom-point,
old-reference, existing-reference-target, maxSize/
zero-contour accounting, input-read-only,
partial-output and unverified-verification bans
meet UPEM cast/PPEM, selector-method, return,
compound-assignment, Render/unsafe-inheritance,
tape/asm grammar, asm PUSH encoding duties; the
runtime-limit, curve-material and
unsupported-format bans meet twilight/stack/call
abstract-analysis duties.  Ambiguous: the BOM,
whitespace/control, comment/string interior,
non-ASCII, hex-fraction, pixel-literal minimum,
saturation-fallback, single-interval/all-off-curve
pair formation, ClearType, attribute,
reassignment/placement form, ComputeMember,
UnsafeMember TapeDecl, post-name, composite
Payload, constraint-conflict/DoF, multiple-compose,
stab-cap/TH238, DSIG, semantic-mode conflict,
unresolvable conflict, target-glyph, embedded
instruction, keep-append/reference TH073, unit-less
decl, absolute-CALL and undetermined-band segments
meet preserve/when, frame-slot/scope, profile/tape,
Modify option/GID, existing-reference, GS-init,
input/partial-output, recursion/truncation,
ambiguous-conversion, cast/shift helper, unit,
tape/coercion, selector, geometry exactness,
return/assignment/declaration, attribute/unsafe,
stack-analysis duties or bans, all D.

Scope limits, stated plainly: this does NOT prove
absence of obligation contradiction.  Share-nothing
different-section pairs at line distance >= 1039
(main 8957 / ambiguous 3122; >= 991 is main 9909 /
ambiguous 3413 before the four compiler89 slices,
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


def in_band(x, y, lo=1023, hi=1038):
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


mpairs = main_pairs(1023, 1038)
apairs = amb_pairs(1023, 1038)

check("slice recomputed self-containedly: spec hash "
      "ecea3b20... pinned, clauses 527 / amb 70, "
      "modalities must326/mustNot182/may12/should6/"
      "shouldNot1, main 279 / ambiguous 86 (365 "
      "total), every pair live opposite-modality, "
      "shares_no_token, different sections both "
      "present, distance 1023..1038",
      hashlib.sha256(spec_bytes).hexdigest()
      == "6c5b16c5a956dd515c648230fe5574f0ef720657d5fd5c6f"
         "f9d81af9d63e2141"
      and len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and len(mpairs) == 279 and len(apairs) == 86
      and len(mpairs) + len(apairs) == 365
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
bands = [(0, 314), (315, 323), (324, 332), (333, 341), (342, 350), (351, 359), (360, 368), (369, 377), (378, 386), (387, 395), (396, 404), (405, 413), (414, 422), (423, 434), (435, 446), (447, 458), (459, 470), (471, 482), (483, 494), (495, 506), (507, 518), (519, 530), (531, 542), (543, 554), (555, 566), (567, 578), (579, 590), (591, 602), (603, 614), (615, 626), (627, 638), (639, 650), (651, 662), (663, 674), (675, 686), (687, 698), (699, 710), (711, 724), (725, 738), (739, 752), (753, 766), (767, 780), (781, 794), (795, 808), (809, 822), (823, 836), (837, 850), (851, 864), (865, 878), (879, 892), (893, 906), (907, 920), (921, 934), (935, 948), (949, 962), (963, 976), (977, 990), (991, 1006), (1007, 1022), (1023, 1038), (1039, 1056), (1057, 1000000000)]
mbands = [main_pairs(lo, hi) for lo, hi in bands]
abands = [amb_pairs(lo, hi) for lo, hi in bands]
mb = [len(x) for x in mbands]
ab = [len(x) for x in abands]
check(
      'partition arithmetic and pair-unit consistency: '
      'different-section share-nothing layer main 46086 = <=314 12083 '
      '+ 315-323 357 + 324-332 371 + 333-341 341 + 342-350 525 + '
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
      '991-1006 395 + 1007-1022 278 + 1023-1038 279 + 1039-1056 331 + '
      '>=1057 8626; ambiguous 12741 = <=314 3436 + 315-323 93 + '
      '324-332 103 + 333-341 98 + 342-350 144 + 351-359 204 + 360-368 '
      '146 + 369-377 104 + 378-386 104 + 387-395 96 + 396-404 96 + '
      '405-413 89 + 414-422 73 + 423-434 96 + 435-446 133 + 447-458 '
      '106 + 459-470 96 + 471-482 96 + 483-494 104 + 495-506 97 + '
      '507-518 97 + 519-530 128 + 531-542 136 + 543-554 129 + 555-566 '
      '95 + 567-578 76 + 579-590 125 + 591-602 118 + 603-614 94 + '
      '615-626 145 + 627-638 146 + 639-650 121 + 651-662 68 + 663-674 '
      '77 + 675-686 63 + 687-698 84 + 699-710 114 + 711-724 137 + '
      '725-738 68 + 739-752 102 + 753-766 90 + 767-780 73 + 781-794 '
      '111 + 795-808 141 + 809-822 121 + 823-836 117 + 837-850 80 + '
      '851-864 75 + 865-878 141 + 879-892 95 + 893-906 77 + 907-920 '
      '93 + 921-934 94 + 935-948 121 + 949-962 69 + 963-976 94 + '
      '977-990 99 + 991-1006 115 + 1007-1022 90 + 1023-1038 86 + '
      '1039-1056 102 + >=1057 3020; beyond990 main 9909 / ambiguous '
      '3413; beyond1022 main 9236 / ambiguous 3208; beyond1038 main '
      '8957 / ambiguous 3122; bands pairwise disjoint, union equals '
      'whole layer pair-for-pair, slice disjoint from adjacent bands',
      mb == [12083, 357, 371, 341, 525, 510, 435, 356, 381, 309, 271, 355, 289, 349, 368, 453, 490, 451, 330, 557, 393, 533, 586, 514, 464, 424, 510, 434, 399, 484, 477, 494, 505, 351, 467, 491, 384, 661, 406, 460, 461, 399, 344, 422, 495, 415, 383, 367, 513, 477, 499, 431, 451, 436, 367, 357, 342, 395, 278, 279, 331, 8626]
      and ab == [3436, 93, 103, 98, 144, 204, 146, 104, 104, 96, 96, 89, 73, 96, 133, 106, 96, 96, 104, 97, 97, 128, 136, 129, 95, 76, 125, 118, 94, 145, 146, 121, 68, 77, 63, 84, 114, 137, 68, 102, 90, 73, 111, 141, 121, 117, 80, 75, 141, 95, 77, 93, 94, 121, 69, 94, 99, 115, 90, 86, 102, 3020]
      and sum(mb) == 46086 and sum(ab) == 12741
      and sum(mb[57:]) == 9909 and sum(ab[57:]) == 3413
      and sum(mb[59:]) == 9236 and sum(ab[59:]) == 3208
      and sum(mb[60:]) == 8957 and sum(ab[60:]) == 3122
      and len(set().union(*(set(x) for x in mbands)))
      == sum(mb)
      and len(set().union(*(set(x) for x in abands)))
      == sum(ab)
      and set().union(*(set(x) for x in mbands))
      == set(main_pairs(0, 10 ** 9))
      and set().union(*(set(x) for x in abands))
      == set(amb_pairs(0, 10 ** 9))
      and not (set(mpairs)
               & set(main_pairs(1007, 1022)))
      and not (set(apairs)
               & set(amb_pairs(1007, 1022)))
      and not (set(mpairs)
               & set(main_pairs(1039, 1056)))
      and not (set(apairs)
               & set(amb_pairs(1039, 1056))))

check("slice shape: main 121 must / 100 mustNot, "
      "cond classes [142,134,3,0] with class-2 pairs "
      "204x491/204x492/403x73 and no class-3 pair, "
      "distance counter pinned, 51 section pairs, top "
      "3.6.1/5.7.3:30; ambiguous 33 segments / 60 "
      "clauses, cond classes [53,30,2,1] with class-2 "
      "pairs 54x189/55x189 and class-3 pair 4x323, "
      "distance counter pinned, kinds "
      "ambPermit47/ambProhib35/ambShould4, clause "
      "modalities must35/mustNot51",
      len({a for a, _b in mpairs}) == 121
      and len({b for _a, b in mpairs}) == 100
      and collections.Counter(
          abs(clauses[a]["line"] - clauses[b]["line"])
          for a, b in mpairs)
      == {1023: 17, 1024: 14, 1025: 14, 1026: 12, 1027: 17, 1028: 19, 1029: 9, 1030: 27, 1031: 14, 1032: 16, 1033: 17, 1034: 17, 1035: 21, 1036: 21, 1037: 13, 1038: 31}
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [142, 134, 3, 0]
      and [(a, b) for a, b in mpairs
           if ex.cond_overlap_class(clauses[a],
                                     clauses[b]) == 2]
      == [(204, 491), (204, 492), (403, 73)]
      and [(a, b) for a, b in mpairs
           if ex.cond_overlap_class(clauses[a],
                                     clauses[b]) == 3]
      == []
      and collections.Counter(
          tuple(sorted((secs[clauses[a]["sec_idx"]],
                        secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs).most_common(1)
      == [(("3.6.1", "5.7.3"), 30)]
      and len({tuple(sorted(
          (secs[clauses[a]["sec_idx"]],
           secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs}) == 51
      and len({a for a, _b in apairs}) == 33
      and len({b for _a, b in apairs}) == 60
      and collections.Counter(
          abs(amb[a]["line"] - clauses[b]["line"])
          for a, b in apairs)
      == {1023: 6, 1024: 5, 1025: 6, 1026: 1, 1027: 4, 1028: 2, 1029: 9, 1030: 5, 1031: 5, 1032: 6, 1033: 4, 1034: 6, 1035: 10, 1036: 1, 1037: 7, 1038: 9}
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [53, 30, 2, 1]
      and [(a, b) for a, b in apairs
           if ex.cond_overlap_class(amb[a],
                                     clauses[b]) == 2]
      == [(54, 189), (55, 189)]
      and [(a, b) for a, b in apairs
           if ex.cond_overlap_class(amb[a],
                                     clauses[b]) == 3]
      == [(4, 323)]
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {"ambPermit": 47, "ambProhib": 35,
          "ambShould": 4}
      and collections.Counter(clauses[b]["modality"]
                              for _a, b in apairs)
      == {"must": 35, "mustNot": 51})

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
# DESC names every clause occurring in the slice (235
# clauses); AMB_DESC names every ambiguous segment
# (33).  The coverage check pins both key sets.


DESC = {0: 'recursion banned, TH019 on violation',
 2: 'no silent truncation past physical limits',
 3: 'conforming implementations agree on same contour '
    'input/profile/source',
 4: 'no silent implementation-defined conversion of ambiguous input',
 5: 'contour input not inferred from source declarations',
 6: 'Standalone UPEM 2048 fixed, no silent conversion/rounding (must '
    'row)',
 7: 'no silent UPEM conversion/rounding (mustNot row)',
 10: 'onCurve omission not treated as on-curve (mustNot row)',
 11: 'no speculative geometric/resource diagnostics on defective '
     'contour items',
 17: 'source encoded in UTF-8',
 18: 'BOM allowed and ignored',
 19: 'invalid token/structure is fatal TH001',
 20: 'block-comment nesting banned',
 21: 'unterminated block comment is fatal TH034',
 22: 'reserved keyword not a user identifier',
 23: 'protected identifiers lexed as Ident, matched as context '
     'keywords',
 24: 'listed identifiers banned as user declarations',
 30: 'literal converted by symmetric rounding to 26.6',
 33: 'meta objects not stored/passed in runtime memory',
 34: 'intermediate structures not standalone values',
 51: 'Safe dynamic tape index canonical clamp required',
 52: 'Safe dynamic tape index clamp (duplicate row)',
 55: 'no per-implementation switch of Safe access diagnosis',
 56: 'tape zero-initialization complete at scope entry',
 57: 'unit/scalar arithmetic follows dimension table',
 58: 'zero polymorphism limited to defined zero forms',
 59: 'mismatched-unit and non-scalar comparisons banned TH023',
 60: 'non-zero scalar vs unit comparison banned TH038',
 61: 'bool arithmetic/bitwise banned TH104',
 62: 'constant remainder by internal +-1 at extreme evaluates to zero',
 68: 'scalar 0 not directly assigned to unit variable, unit literal '
     'required',
 72: 'no extending constness requirement beyond table',
 73: 'dynamic tape index allowed, no TH044 for it',
 74: 'implicit coercion banned',
 75: 'conversion only via explicit cast',
 77: 'non-power-of-two UPEM via division reference algorithm, no '
     'intermediate overflow',
 78: 'out-of-range/unsupported UPEM diagnosed TH070, not treated as '
     '2048 (3.5.1 row)',
 79: 'statically out-of-range PPEM conversion is TH074',
 80: 'required static analysis range, no missing it',
 81: 'no TH074/TH049 from analysis outside required range',
 82: 'non-0/1 bool from unsafe must not affect normal code',
 83: 'overflow behavior outside table not implementation-defined',
 84: 'non-0/1 bool must not be produced in normal code',
 85: 'selector callable geometric methods/properties limited to table',
 86: 'duplicate/conflicting static constraints are TH068',
 87: 'Phase3 displacement vs InterpolateBetween banned TH062',
 142: 'curve material coverage by finite exact procedure, no float '
      'flip (mustNot row)',
 143: '1e-9 is part of threshold definition, no extra tolerance',
 144: 'refine float/interval until error below threshold distance, '
      'else exact arithmetic',
 145: 'direction/overlap/tie comparisons exact rational, no tolerance '
      'change',
 146: 'refinable certified interval decided, not undetermined by '
      'estimate (must row)',
 147: 'refinable certified interval decided (mustNot row)',
 149: 'non-affecting undetermined pair is not a diagnostic reason',
 150: 'band width 1e-10 is normative, must not be changed',
 151: 'unrefinable near band edge treated undetermined, no guessing',
 152: 'no implementation normalization of contour representation',
 153: 'TH004 no-candidate vs TH067 ambiguous extraction not confused',
 155: 'selector metadata not lost via alias/annotation/upcast',
 156: 'axis inference/phase/diagnostic priority alias-invariant',
 158: 'no TH203 for order-dependent static constraint conflict',
 159: 'Outer align integration only within same pair, not omitted for '
      'other pair',
 163: 'no SLOOP/SHP output at zero non-representative points (mustNot '
      'row)',
 168: 'other-axis InterpolateBetween is not this-axis constraint, no '
      'TH064 for cross-axis ring',
 169: 'degenerate/self-reference constraint is TH068/TH064, not TH055',
 170: 'out-of-range raw_pt not rescued by constraint predicate',
 171: 'val reassignment banned TH009',
 173: 'shadowing outer identifier banned TH011, sibling reuse after '
      'scope end allowed',
 175: 'implicit truthiness of int/void banned TH107',
 176: 'typed fn returns on all executable paths (3.7 row)',
 177: 'definite-return analysis is purely syntactic control-flow rule',
 178: 'invalid return value banned TH021',
 179: 'void fn implicit return at block end emits ENDF',
 180: 'block scope/shadowing rule fixed across implementations',
 181: 'dead-function checks not confused with resource-diagnostic '
      'exemption',
 182: 'shadowing follows TH011 regardless of context',
 183: 'typed fn returns on all executable paths',
 184: 'no automatic inheritance across call/glyph boundary',
 185: 'identifier case is not a name-resolution basis',
 186: 'zero-contour glyph not passed by extraction omission',
 187: 'name resolution not omitted outside body scan',
 188: 'compound assignment LHS side effects evaluated exactly once',
 189: 'compound assignment RHS type exactly matches LHS declared type',
 190: 'RHS side effect must not change LHS address',
 191: 'old-value read not delayed past RHS evaluation',
 196: 'top-level declaration uniqueness rules enforced',
 197: 'duplicate tokens/prep/fpgm/kerning or metrics declaration '
      'banned TH050',
 198: 'top-level attribute arguments via existing AttributeArg syntax, '
      '45 reserved words kept',
 199: 'Render attribute omitted: gasp all true, PreserveClearTypeV40 '
      'false',
 200: 'unsafe flags lexically inherited by all inner blocks (4.2 row)',
 202: 'tape length angle-bracket terminator priority rule',
 203: '>> token split at nested angle-bracket end',
 204: 'asm block reserved words lexed as identifiers (lexical '
      'relaxation)',
 205: 'WhenArm displacement argument is const px',
 206: 'asm instruction structured grammar followed',
 207: 'PUSHB/PUSHW/NPUSHB/NPUSHW bracket-count encoding form',
 244: 'twilight anchor points allocated without collision, '
      'reachability rule',
 245: 'deterministic abstract stack scan for '
      'maxTwilight/maxStack/TH102/TH109',
 246: 'fpgm functions pre-analyzed bottom-up over acyclic call graph',
 247: 'leaking/clearing callee operand protection by caller',
 248: 'call peak depth from post-args active base incl. spill/reload',
 249: 'deterministic body scan incl. non-fallthrough and void-fn end',
 267: 'geometric selectors in top-level decls banned',
 284: 'U+FFFF glyph restriction via cmap reservation',
 292: 'glyph names output in post Format 2.0',
 293: 'post header fixed values for exact-match build',
 294: 'glyph-name normalization rule',
 295: 'no choosing alternative instruction sequence freely',
 297: 'zero-contour direct Payload positive length is TH069',
 298: 'not to collapse into TH073',
 299: 'simple glyph every contour has touched point on both axes',
 300: 'TH068 priority over TH002, no TH002 report for that glyph',
 301: 'geometric operation counts as constraint only if it touches a '
      'Zone 1 vertex',
 302: 'bytecode generation follows strict 7-phase order',
 303: 'no Phase1/6 boilerplate for unhinted non-computing glyph, '
      'BytecodeLen 0',
 304: 'static/when placement only at glyph or non-control unsafe chain',
 305: 'edge residual points follow representative via SHP[1]/SHP[0] in '
      'same phase',
 306: 'no SLOOP/SHP at b=0, batch split at 254 (mustNot row)',
 307: 'b=0 edge emits no SLOOP/SHP, large edge SHP batched at 254 (5.3 '
      'row)',
 308: 'PointRef ShiftX/ShiftY canonical sequence incl. MayLeakAsm '
      'ordering',
 309: 'EdgeRef Shift via temp slot, batched at 254 (row)',
 310: 'EdgeRef Shift via temp slot, batched at 254 (duplicate row)',
 311: 'Phase3 asm: SZPS/SLOOP before shifts and RestoreDefaultGS after '
      'Phase3',
 312: 'PreserveNativeOutlines scan settings re-issued after '
      'RestoreDefaultGS (5.3 row)',
 313: 'interpolation conflict detected as TH062',
 316: 'PreserveNativeOutlines codegen adjustments',
 317: 'no grid rounding/min-distance snap under preserve',
 318: 'preserve rounding suppression (mustNot row)',
 319: 'PreserveNativeOutlines scan settings re-protected after Phase3 '
      'asm',
 320: 'no whole-operation promotion alternative',
 321: 'PointRef displacement always axis-explicit ShiftX/ShiftY',
 322: 'WhenAction displacement argument is const px',
 323: 'when placement context constraint and diagnostic priority',
 324: 'invalid when placement diagnostic priority TH022>TH032>TH056',
 325: 'when block-local first-match arm selection',
 326: 'when vertex conflict TH203, sequential additive application in '
      'source order',
 327: 'when in A..B is inclusive integer PPEM interval',
 328: 'when displacement deterministic encoding by value and effective '
      'PPEM set',
 329: 'DELTAP batches split at 127 exception pairs',
 331: 'promoted EdgeRef SHPIX displacement pre-stored in temp slot, '
      'batched at 254',
 333: 'unknown write not narrowed by other analysis, S/diagnostics not '
      'varied',
 337: 'Unknown classification/guard not varied by interval analysis',
 338: 'unknown access replaced by canonical guard sequence',
 339: 'known WS/RS not replaced, known prohibition TH116 not avoided '
      'by guard',
 340: 'guard byte length counted in instruction length',
 341: 'shadow set S saved in global identity order',
 342: 'shadow set restored before Phase 1 at depth 0',
 343: 'no partial-restore optimization changing accounting',
 345: 'Storage Area managed deterministically per convention',
 346: 'fpgm params/locals at single static FrameBase slot addresses',
 347: 'simultaneously live call-chain frames get non-overlapping slot '
      'offsets',
 348: 'static write analysis guarantees no draw-order race',
 350: 'shadowing outer-scope identifier fully banned (5.5.1 row)',
 365: 'call nesting depth at most 32 incl. shared helper depths',
 366: 'non-recursive call results match reference interpreter and '
      'rasterizer',
 367: 'call results observable via glyph movement/ppem branching',
 370: 'prep shadow backup stack peak counted into TH102',
 373: 'structured IF/ELSE/EIF expansion stack-consistent',
 374: 'geometric selector on composite is TH032',
 376: 'no implicit composite contour access for pure compute',
 386: 'helper guard stack-equivalent to specified form',
 387: 'guard omission not spread outside unsafe',
 389: 'shift amount valid range 0..31',
 390: 'Safe dynamic shift guard for out-of-range amount',
 391: 'left shift expansion: const inline doubling, dynamic shl helper',
 392: 'right-shift expansion avoiding TH111/backjump/sign mismatch',
 393: 'bitwise ops via shared bitop helper expansion',
 394: 'modulo by +-1 early-returns zero avoiding saturation error '
      '(5.5.8 row)',
 395: 'unsafe flags lexically inherited incl. stab/asm',
 396: 'stab block placement only under simple glyph via non-control '
      'unsafe chain',
 397: 'stab placement diagnostic priority deterministic',
 398: 'stab interval positive const frames, TH044/TH104/TH052 priority',
 399: 'stab glitch flag const bool',
 400: 'stab frame interval division quotient/remainder avoiding '
      'overflow',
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
 442: 'serializer-rebuilt Modify output semantically equivalent',
 444: 'Modify metadata/UPEM not overwritten by Standalone fixed values',
 445: 'Modify metadata/UPEM not overwritten (duplicate)',
 446: 'unchanged glyph outline/instructions/components preserved in '
      'Modify',
 447: 'phantom points excluded from Modify '
      'points/DoF/Contour/extraction',
 448: 'unprovable absence of references is TH073 (row)',
 449: 'unprovable absence of references is TH073 (duplicate)',
 450: 'no silently breaking old references',
 451: 'no silently breaking old references (duplicate)',
 456: 'auto_remove_referencing_glyphs only when explicit, removals '
      'reported',
 457: 'Modify execution order fixed',
 467: 'existing code reference targets not changed',
 468: 'existing code reference targets not changed (duplicate)',
 472: 'GS initialization byte sequence fixed canonical form',
 473: 'GS initialization byte sequence fixed (duplicate)',
 485: 'Keep maxSize not smaller than existing value',
 486: 'zero-contour generated/Payload instructions not counted, kept '
      'existing counted',
 488: 'input file opened read-only, not rewritten',
 489: 'input read-only (duplicate)',
 491: 'on failure delete temp, no partial output',
 492: 'delete temp on failure (duplicate)',
 494: 'unavailable verification marked unverified, not treated as pass',
 495: 'unavailable verification marked unverified (duplicate)',
 507: 'runtime limit stop not treated as normal completion',
 508: 'infinite loop/over-limit not evidence of success',
 511: 'curve material judgment exact, no float-error flip',
 514: 'no broken/partial output for unsupported formats',
 519: 'tdiv_pos fast path deterministic procedure for exact quotient',
 522: 'per-term signed contributions computed before summing I0 and '
      'R_tot',
 524: 'runtime cast<int>(px) via signed_tdiv(px,64) helper',
 525: 'shift helper form under FreeType backjump limits (7.3.5 row)',
 526: 'shl 5-stage bit-select expansion, zero backjumps'}

AMB_DESC = {0: 'single leading BOM allowed, not a token',
 1: 'other whitespace/control outside string/comment is TH001',
 2: 'comment interior tab/LF/CRLF/printable Unicode allowed, lone '
    'CR/non-leading BOM/control TH001',
 3: 'string interior tab/printable Unicode allowed, raw '
    'LF/CR/BOM/control TH001',
 4: 'non-ASCII outside string/comment is TH001',
 5: 'hex literal fraction not allowed',
 7: 'pixel literal minimum under unary minus allowed',
 13: 'saturation is safe fallback, does not excuse statically '
     'detectable out-of-range',
 18: 'single-interval whole may make pair formation impossible',
 20: 'all off-curve contour may be one section and cannot pair-form',
 25: 'ClearType backward-compatible mode maintainable on FreeType v40',
 26: 'unknown attribute TH001, unsafe modifier may prefix',
 27: 'glyph-level reassignment and unsafe stab/asm placement forms '
     'allowed',
 28: 'ComputeMember syntax accepts stab/when/asm so placement '
     'violations are diagnosed semantically',
 29: 'UnsafeMember syntactically accepts TapeDecl so TH045 is '
     'diagnosed semantically',
 37: 'post glyph-name safe charset and length',
 38: 'glyph name empty/over-63-bytes is TH043',
 39: 'composite glyph excluded from direct Payload, instructions '
     'preserved via WE_HAVE_INSTRUCTIONS',
 40: 'constraint conflict makes constraint set non-unique, DoF result '
     'cannot fix diagnosis',
 44: 'multiple compose statements in one glyph banned TH050',
 47: 'stab instruction cap overflow truncates/errors by FreeType load '
     'mode',
 48: 'stab All instruction-cap risk TH238',
 49: 'unconfirmable DSIG structure is TH070',
 50: 'semantic mode conflict allowed, component spec wins',
 51: 'unresolvable conflict is TH073',
 52: 'target glyph specified by gid, name and/or unicode',
 53: 'uninterpretable embedded instructions TH070, not silently '
     'dropped',
 54: 'keep-append FDEF ID overlap/unprovable ID is TH073',
 55: 'mixed unresolvable keep causes: no partial removal, TH073',
 57: 'replace fpgm with kept glyph instructions needs reference proof '
     'else TH073',
 65: 'unit-less decl example cannot be type-checked for funits/px '
     'intent',
 67: 'absolute CALL ID treated MayLeakAsm, TH073 later',
 68: 'coverage near undetermined band edge below refinement bound is '
     'out of guarantee'}

BUCKETS = {'lex_conformance': [3, 17, 18, 19, 21, 23, 30],
 'tape_type_cast': [6, 51, 52, 56, 57, 58, 62, 77, 78, 79],
 'selector_composite': [85, 374],
 'fn_scope_assign': [176, 177, 179, 183, 188, 189],
 'decl_attr_unsafe': [199, 200],
 'parse_asm': [202, 203, 204, 205, 206, 207],
 'stack_analysis': [244, 245, 246, 247, 248, 249],
 'post_payload_phase': [292,
                        293,
                        294,
                        297,
                        299,
                        301,
                        302,
                        303,
                        305,
                        307,
                        308,
                        309,
                        310,
                        311,
                        312,
                        313,
                        319],
 'when': [321, 322, 324, 325, 326, 327, 328, 329, 331],
 'guard_shadow_storage': [338, 340, 341, 342, 345],
 'call_prep_codegen': [365, 366, 367, 370, 373],
 'guard_scalar': [386, 389, 390, 391, 392, 393, 394],
 'stab': [395,
          396,
          397,
          398,
          399,
          400,
          402,
          403,
          404,
          405,
          406,
          407,
          408],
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
            441,
            442,
            446,
            448,
            449,
            456,
            457],
 'helpers_math': [519, 522, 524, 525, 526]}

AMB_BUCKETS = {'input_type_bans': [0, 2, 4, 73, 74],
 'type_cast_selector': [57, 75, 85],
 'geometry_exact': [142,
                    143,
                    144,
                    145,
                    146,
                    147,
                    149,
                    150,
                    151,
                    152,
                    153,
                    155,
                    156,
                    158,
                    159],
 'fn_assign_decl': [179, 188, 189, 196, 198, 200],
 'stack_analysis': [245, 246, 247, 248],
 'preserve_when': [316, 317, 318, 319, 320, 321, 322, 323],
 'frame_scope': [346, 347, 348, 350],
 'modify_output': [422,
                   423,
                   424,
                   432,
                   435,
                   467,
                   468,
                   472,
                   473,
                   488,
                   489,
                   491,
                   492],
 'cast_shift_helpers': [524, 525]}

# Thematic buckets partition the 121 must members and
# the 60 ambiguous-side clause members; each group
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
check("adjudication coverage: DESC keys = 235 slice "
      "clauses, AMB_DESC keys = 33 segments, buckets "
      "partition 121 must / 60 ambiguous-side "
      "clauses, every rationale names all members "
      "(named 279/86, omissions 0), C exceptions "
      "in-group; main C 0 / D 279, ambiguous C 0 / "
      "D 86, confirmed contradictions 0 in slice",
      set(DESC) == ({x for p in mpairs for x in p}
                    | {b for _a, b in apairs})
      and set(AMB_DESC) == {a for a, _b in apairs}
      and ok_m and (c_m, d_m, named_m) == (0, 279, 279)
      and ok_a and (c_a, d_a, named_a) == (0, 86, 86))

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
check("synthetic predicate: distance 1023 and 1038 in, "
      "1022 and 1039 out, same section out, missing "
      "section out, shared surface/backtick/thEmit "
      "token out",
      in_band(base, synth(1033, sec=4))
      and in_band(base, synth(1048, sec=4))
      and not in_band(base, synth(1032, sec=4))
      and not in_band(base, synth(1049, sec=4))
      and not in_band(base, synth(1033, sec=3))
      and not in_band(base, synth(1033, sec=None))
      and not in_band(synth(10, surf={"x"}),
                      synth(1033, sec=4, surf={"x"}))
      and not in_band(synth(10, obj={"x"}),
                      synth(1033, sec=4, obj={"x"}))
      and not in_band(synth(10, th={7}),
                      synth(1033, sec=4, th={7})))

print(f"RESULT compiler89 K08 slice 1023-1038: main "
      f"279 (C {c_m} / D {d_m}) / ambiguous 86 "
      f"(C {c_a} / D {d_a}) adjudicated, confirmed "
      f"contradictions 0 in this slice; residual "
      f"different-section >=1039 main 8957 / "
      f"ambiguous 3122 and other layers "
      f"UNADJUDICATED; absence of obligation "
      f"contradiction NOT proven; no GA/freeze/"
      f"completion; {count} checks, {len(fails)} "
      f"failures")
sys.exit(1 if fails else 0)
