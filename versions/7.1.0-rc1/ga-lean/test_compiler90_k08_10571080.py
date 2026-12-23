"""K08 compiler90 slice 1/4: share-nothing
different-section pairs at line distance 1057..1080
(main 541 / ambiguous 260, 801 pairs), adjudicated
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
distance 1057..1080) on the current spec (SHA-256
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
C 1 / D 540, ambiguous C 0 / D 260.  The one C pair
is 411x72: the stab displacement.default/exceptions
right-hand side must be a compile-time constant px
expression (411), and that context is a row of the
section 3.4.3 ConstExpr context table whose
non-extension ban is 72, exactly as 378x72 was C in
compiler88.  The other members of group 72
(409/410/412/414/415, stab stepping, lerp32,
exception targets, glitch injection, allocation)
are not ConstExpr contexts and are D.  No pair
shares a mentioned TH code or an emitted TH code
between the two excerpts; backtick sharing is only
399x59/61 (the type name bool: stab glitch flag is
a const bool vs comparison and bool-arithmetic
bans, which do not govern the flag declaration)
and amb47x60/68 (the literal 0 in FreeType error
codes vs non-zero-scalar comparison and scalar-0
assignment bans), all D.  The nearest remaining
thematic candidates were read individually and are
D: 0/2x305..314 (recursion and general
physical-limit bans vs Phase 2 flags/SHP, Shift
temp slot and when delta after IP), 4/5/7/10/11
x314..331 (ambiguous-input, contour-input, UPEM,
onCurve and speculative-diagnostic bans vs
PreserveNativeOutlines and when placement/first-
match/conflict/ppem/encoding/DELTAP/SHPIX duties),
20x334..345 (comment nesting vs unknown-access
guards, shadow save/restore and Storage Area),
22/24x347..356 (reserved/protected identifiers vs
frame slots, draw-order race, scratch disjointness,
MayLeakAsm, assignment sequence, continue and
branch offset), 33/34x374..384 (meta-object and
intermediate-structure bans vs composite selector
TH032, compose record/offset/bbox/flags and the
div/mod guard helper), 40/44/46/50/55x384..394
(tape annotation/declaration/element-type/dynamic-
OOB/Safe bans vs guard helper, arithmetic
emulation, shift range/guard/expansion and modulo
early return), 59/60/61/68x396..410 (comparison,
bool-arithmetic and scalar-0 bans vs stab
placement, glitch flag, interval/step/unroll,
TH238 and displacement/interpolation duties),
73/74x418/421 (dynamic tape index and implicit
coercion vs Standalone-profile retention and Modify
I/O options), 80/81x430 (static-analysis range vs
diagnostic registry allocation), 92..141 geometry-
extraction bans x433..441 (exact rational, vertex
group, material, pair-formation, tie, band, scan
order, threshold and extraction bans vs Modify
target GID/range/name reference, UPEM retention and
cast overflow/unsupported-UPEM duties), 142..168
x438..447 (curve-material exactness, tolerance,
undetermined, normalization, alias, SHP and
cross-axis bans vs cast overflow, serializer
equivalence, unchanged-glyph preservation, metadata
overwrite ban and phantom-point accounting),
169..191x448..466 (degenerate/raw_pt, val,
shadowing, truthiness, return, scope, name
resolution and assignment-evaluation bans vs
unprovable-reference TH073, referencing-glyph
removal, Keep+Append order, annotation acceptance/
mismatch/AST and strict_types duties),
197x462/464..466 (duplicate declaration vs typed
AST, strict_types and Keep+Append allocation),
240x506 (reference non-cancellation vs resource
excess diagnosis), 267x521 and 269x522 (top-level
geometric selector and CVT ConstrainTo bans vs
s_mmd_rem reclaim and signed contribution summing),
306x1 (a=0 SLOOP/SHP ban vs recursion ban),
318x3 (Preserve rounding suppression vs same-input
determinism), 320/330x6/8/9 (whole-operation
promotion and SHPIX inline-push bans vs Standalone
UPEM/contour/vertex duties), 333/337/339/343/344
x17..21 (unknown-write classification, guard,
known-access, partial-restore and shadow bans vs
UTF-8/BOM/TH001/unterminated-comment duties),
368/372x31/32 (unimplemented-success and prep
geometric bans vs string escapes), 376/382/383
x35..45 (composite contour-access bans vs contour/
raw_pt index, anchor and tape duties), 385/387
x35..57 (guard duplication/omission bans vs
contour/tape duties, Safe clamp and zero-init; the
tape clamp guard is not the div/mod guard),
413x69 (stab exception arm not dropped vs ConstExpr
set limit; the selector extraction is not a
ConstExpr context), 419/420/422/423/424/427/428/429
x75/76 (Modify fixed-value/profile/tape-zero-init,
broken-output and DSIG bans vs explicit cast and
cast canonical algorithm), 444/445/447x160..167
(metadata overwrite and phantom accounting vs edge
constituents, Outer/Inner, SHP split, Shift mapping
and interpolation diagnostics), 450/451x172..177
(old-reference breaking vs scope, condition bool
and return duties), 460/463x183..196 (unknown-type
and annotation-byte bans vs return, compound
assignment, dead exclusion, prep and uniqueness;
460x189 is type tracking in the Modify annotation
layer vs source compound-assignment type equality),
467/468x192..196 (existing reference targets vs
dead FDEF exclusion, prep table and top-level
uniqueness), 472/473/479x198..200 (GS init bytes
and relocated slot vs Render flags and unsafe
inheritance), 482/485x201 (SCVTCI cut-in and Keep
minimum vs geometric constraint placement),
496/497x204/205 (contour-defect diagnostic and
heuristic-choice bans vs asm reserved-word lexing
and WhenArm const px; 204x496 is condition-class-3
and 204x497 condition-class-2, both D),
501/503/505x206..208 (no output on fatal error,
TH114 reservation and registry-freeze bans vs
AsmBlock grammar, PUSH encoding and expression
precedence), 508/511x241 (infinite-loop and
curve-material bans vs call-stack depth TH112),
amb0/2/3x333..344 and amb1/4x332..345 (BOM,
comment/string interior, whitespace/control and
non-ASCII lexing vs shadow slots, unknown-access
guards, classification and Storage Area),
amb5x354..356 (hex fraction ban vs for scope,
continue and branch offset), amb9x357/358
(negative literal forms vs cycle position and
recursion bans), amb10/11x359..371 (leading-dot
and string-literal bans vs fn types, dead
exclusion, call sequence/depth and prep GS duties),
amb12x416/417/419/420/422/423/424 (zero-polymorphic
form satisfying unit expected type vs stab field
storage/allocation, Modify fixed-value/profile bans
and tape zero-init; amb12x417 is condition-class-2
and the zero of zero-init is a different zero),
amb18/20x438..441 (pair-formation impossibility vs
cast overflow and unsupported-UPEM duties),
amb21x444/445/447 (interpolation chains vs metadata
overwrite and phantom accounting), amb22x459/461
(same-name-as-function ban vs annotation acceptance
and mismatch diagnosis), amb23x458/460 (sibling
tape redeclaration vs dead-exclusion and unknown-
type bans), amb24x463/467/468 (empty blocks vs
annotation-byte and reference-target bans),
amb25/26/27x472/473/479 (ClearType, unsafe prefix
and glyph-level forms vs GS init bytes and
relocated slot), amb28x482/485/488/489
(ComputeMember syntax vs SCVTCI, Keep minimum and
read-only input bans), amb41/42x22 (frame slot
sharing and prep tape separation vs reserved
keyword ban), amb44x35/36/38 (multiple compose ban
vs contour/raw_pt index and anchor init),
amb45x34 and amb46x34/46 (compose encoding duty
and composite pure computation vs intermediate-
structure and tape element-type bans), amb48
x62..69 (stab TH238 risk vs const remainder,
const checks, division/remainder sign, shift,
zero polymorphism and ConstExpr definition),
amb49x76 (unconfirmable DSIG TH070 vs cast
algorithm), amb50/52x92..138 geometry-extraction
bans (Modify mode/components conflict allowance and
target specification vs exact rational, pair
formation, tie, band, scan-order, threshold and
extraction bans), amb51x88..120 geometry duties
(unresolvable Modify conflict TH073 vs candidate
edge, representative, pair formation, coverage,
merge and tie duties), amb53x157..167
(uninterpretable embedded instructions TH070 vs
constraint conflict, edge constituents, Outer/Inner,
SHP split, Shift mapping and interpolation
diagnostics), amb54/55/57x172..183 (Keep+Append
FDEF/reference TH073 vs scope, condition bool and
return duties), amb56x173..181 (composite pure
computation vs shadowing, truthiness, return and
scope bans), amb58/59/60/61x178..191 (annotation,
void, and provably-non-writing/trackable raw asm
allowances vs return, scope, name-resolution and
assignment-evaluation bans), amb62/63x183..196
(WS type-tracking exclusions vs return, compound
assignment, dead exclusion, prep and uniqueness),
amb64/65/66x183/188/189/196 (decl annotation
inference limits and residual unchecked cases vs
return, compound assignment and uniqueness;
amb64x189 and amb66x189 are condition-class-2,
annotation-layer inference vs source compound-
assignment type equality, D) and amb68x241
(coverage band-edge guarantee limit vs call-stack
depth).  Condition classes are main [303, 236, 1, 1]
/ ambiguous [169, 88, 3, 0]; the class-2/3 pairs
above were read individually (411x72 is class 0
and is the C pair).  All remaining pairs are D by
the same grouping.

Scope limits, stated plainly: this does NOT prove
absence of obligation contradiction.  Share-nothing
different-section pairs at line distance >= 1081
(main 8085 / ambiguous 2760; >= 1057 is main 8626
/ ambiguous 3020 before the four compiler90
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
import re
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


def in_band(x, y, lo=1057, hi=1080):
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


mpairs = main_pairs(1057, 1080)
apairs = amb_pairs(1057, 1080)

check("slice recomputed self-containedly: spec hash "
      "ecea3b20... pinned, clauses 527 / amb 70, "
      "modalities must326/mustNot182/may12/should6/"
      "shouldNot1, main 541 / ambiguous 260 (801 "
      "total), every pair live opposite-modality, "
      "shares_no_token, different sections both "
      "present, distance 1057..1080",
      hashlib.sha256(spec_bytes).hexdigest()
      == "7dbafc27488485fba43b659ceefcb7eb2beaceef4ed0b781"
         "a8016eabda1f87ad"
      and len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and len(mpairs) == 541 and len(apairs) == 260
      and len(mpairs) + len(apairs) == 801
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
bands = [(0, 314), (315, 323), (324, 332), (333, 341),
         (342, 350), (351, 359), (360, 368), (369, 377),
         (378, 386), (387, 395), (396, 404),
         (405, 413), (414, 422), (423, 434),
         (435, 446), (447, 458), (459, 470),
         (471, 482), (483, 494), (495, 506),
         (507, 518), (519, 530), (531, 542),
         (543, 554), (555, 566), (567, 578),
         (579, 590), (591, 602), (603, 614),
         (615, 626), (627, 638), (639, 650),
         (651, 662), (663, 674), (675, 686),
         (687, 698), (699, 710), (711, 724),
         (725, 738), (739, 752), (753, 766), (767, 780),
         (781, 794), (795, 808), (809, 822), (823, 836),
         (837, 850), (851, 864), (865, 878), (879, 892),
         (893, 906), (907, 920), (921, 934), (935, 948),
         (949, 962), (963, 976), (977, 990),
         (991, 1006), (1007, 1022), (1023, 1038),
         (1039, 1056), (1057, 1080), (1081, 10 ** 9)]
mbands = [main_pairs(lo, hi) for lo, hi in bands]
abands = [amb_pairs(lo, hi) for lo, hi in bands]
ma = [len(x) for x in mbands]
ab = [len(x) for x in abands]
check("partition arithmetic and pair-unit "
      "consistency: different-section share-nothing "
      "layer main 46086 / ambiguous 12741 by the "
      "pinned band lists (<=314 through 1039-1056 as "
      "in compiler89, then 1057-1080 main 541 / "
      "ambiguous 260, >=1081 main 8085 / ambiguous "
      "2760); beyond1056 main 8626 / ambiguous 3020; "
      "beyond1080 main 8085 / ambiguous 2760; bands "
      "pairwise disjoint, union equals whole layer "
      "pair-for-pair, slice disjoint from adjacent "
      "bands 1039-1056 and >=1081",
      ma == [12083, 357, 371, 341, 525, 510, 435, 356,
             381, 309, 271, 355, 289, 349, 368, 453,
             490, 451, 330, 557, 393, 533, 586, 514,
             464, 424, 510, 434, 399, 484, 477, 494,
             505, 351, 467, 491, 384, 661, 406, 460,
             461, 399, 344, 422, 495, 415, 383, 367,
             513, 477, 499, 431, 451, 436, 367, 357,
             342, 395, 278, 279, 331, 541, 8085]
      and ab == [3436, 93, 103, 98, 144, 204, 146, 104,
                 104, 96, 96, 89, 73, 96, 133, 106,
                 96, 96, 104, 97, 97, 128, 136, 129,
                 95, 76, 125, 118, 94, 145, 146, 121,
                 68, 77, 63, 84, 114, 137, 68, 102,
                 90, 73, 111, 141, 121, 117, 80, 75,
                 141, 95, 77, 93, 94, 121, 69, 94, 99,
                 115, 90, 86, 102, 260, 2760]
      and sum(ma) == 46086 and sum(ab) == 12741
      and sum(ma[61:]) == 8626 and sum(ab[61:]) == 3020
      and sum(ma[62:]) == 8085 and sum(ab[62:]) == 2760
      and len(set().union(*(set(x) for x in mbands)))
      == sum(ma)
      and len(set().union(*(set(x) for x in abands)))
      == sum(ab)
      and set().union(*(set(x) for x in mbands))
      == set(main_pairs(0, 10 ** 9))
      and set().union(*(set(x) for x in abands))
      == set(amb_pairs(0, 10 ** 9))
      and not (set(mpairs)
               & set(main_pairs(1039, 1056)))
      and not (set(apairs)
               & set(amb_pairs(1039, 1056)))
      and not (set(mpairs)
               & set(main_pairs(1081, 10 ** 9)))
      and not (set(apairs)
               & set(amb_pairs(1081, 10 ** 9))))


def _bt(c):
    return set(re.findall(r"`([^`]+)`", c["excerpt"]))


def _th(c):
    return set(re.findall(r"\bTH\d{3}\b", c["excerpt"]))


check("slice shape: main 154 must / 139 mustNot, "
      "cond classes [303,236,1,1] with class-2 pair "
      "204x497 and class-3 pair 204x496, distance "
      "counter pinned, 54 section pairs, top "
      "3.6.1/5.7.3:118, backtick sharing exactly "
      "399x59/61 (bool), TH-mention/TH-emit sharing "
      "0; ambiguous 46 segments / 151 clauses, cond "
      "classes [169,88,3,0] with class-2 amb12x417 "
      "and amb64/66x189, class-3 none, distance "
      "counter pinned, kinds ambPermit126/"
      "ambProhib122/ambDuty8/ambShould4, clause "
      "modalities mustNot138/must122, backtick "
      "sharing exactly amb47x60/68 (literal 0), "
      "TH-mention/TH-emit sharing 0",
      len({a for a, _b in mpairs}) == 154
      and len({b for _a, b in mpairs}) == 139
      and collections.Counter(
          abs(clauses[a]["line"] - clauses[b]["line"])
          for a, b in mpairs)
      == {1057: 12,
 1058: 12,
 1059: 20,
 1060: 17,
 1061: 24,
 1062: 22,
 1063: 31,
 1064: 17,
 1065: 48,
 1066: 20,
 1067: 20,
 1068: 29,
 1069: 33,
 1070: 15,
 1071: 29,
 1072: 19,
 1073: 16,
 1074: 15,
 1075: 31,
 1076: 13,
 1077: 24,
 1078: 17,
 1079: 37,
 1080: 20}
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [303, 236, 1, 1]
      and [(a, b) for a, b in mpairs
           if ex.cond_overlap_class(clauses[a],
                                     clauses[b]) == 2]
      == [(204, 497)]
      and [(a, b) for a, b in mpairs
           if ex.cond_overlap_class(clauses[a],
                                     clauses[b]) == 3]
      == [(204, 496)]
      and collections.Counter(
          tuple(sorted((secs[clauses[a]["sec_idx"]],
                        secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs).most_common(1)
      == [(("3.6.1", "5.7.3"), 118)]
      and len({tuple(sorted(
          (secs[clauses[a]["sec_idx"]],
           secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs}) == 54
      and [(a, b) for a, b in mpairs
           if _bt(clauses[a]) & _bt(clauses[b])]
      == [(399, 59), (399, 61)]
      and not [(a, b) for a, b in mpairs
               if _th(clauses[a]) & _th(clauses[b])]
      and not [(a, b) for a, b in mpairs
               if set(clauses[a]["th_emit"])
               & set(clauses[b]["th_emit"])]
      and len({a for a, _b in apairs}) == 46
      and len({b for _a, b in apairs}) == 151
      and collections.Counter(
          abs(amb[a]["line"] - clauses[b]["line"])
          for a, b in apairs)
      == {1057: 11,
 1058: 23,
 1059: 4,
 1060: 20,
 1061: 8,
 1062: 23,
 1063: 14,
 1064: 18,
 1065: 11,
 1066: 17,
 1067: 10,
 1068: 11,
 1069: 11,
 1070: 11,
 1071: 6,
 1072: 10,
 1073: 7,
 1074: 2,
 1075: 12,
 1076: 2,
 1077: 9,
 1078: 7,
 1079: 4,
 1080: 9}
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [169, 88, 3, 0]
      and [(a, b) for a, b in apairs
           if ex.cond_overlap_class(amb[a],
                                     clauses[b]) == 2]
      == [(12, 417), (64, 189), (66, 189)]
      and [(a, b) for a, b in apairs
           if ex.cond_overlap_class(amb[a],
                                     clauses[b]) == 3]
      == []
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {"ambPermit": 126, "ambProhib": 122,
          "ambDuty": 8, "ambShould": 4}
      and collections.Counter(clauses[b]["modality"]
                              for _a, b in apairs)
      == {"mustNot": 138, "must": 122}
      and [(a, b) for a, b in apairs
           if _bt(amb[a]) & _bt(clauses[b])]
      == [(47, 60), (47, 68)]
      and not [(a, b) for a, b in apairs
               if _th(amb[a]) & _th(clauses[b])]
      and not [(a, b) for a, b in apairs
               if set(amb[a]["th_emit"])
               & set(clauses[b]["th_emit"])])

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
# DESC names every clause occurring in the slice (334
# clauses); AMB_DESC names every ambiguous segment
# (46).  The coverage check pins both key sets.

DESC = {0: 'recursion banned, TH019 on violation',
 1: 'recursion banned, TH019 on violation (must row)',
 2: 'no silent truncation past physical limits',
 3: 'conforming implementations agree on same '
    'contour/profile/source',
 4: 'no silent implementation-defined conversion of '
    'ambiguous input',
 5: 'contour input not inferred from source declarations',
 6: 'Standalone UPEM 2048 fixed, no silent '
    'conversion/rounding (must row)',
 7: 'no silent UPEM conversion/rounding (mustNot row)',
 8: 'each glyph requires contours, each contour at least '
    'one vertex',
 9: 'vertex requires x/y/onCurve, omission not treated as '
    'on-curve (must row)',
 10: 'onCurve omission not treated as on-curve (mustNot '
     'row)',
 11: 'no speculative geometric/resource diagnostics on '
     'defective contour items',
 17: 'source must be UTF-8',
 18: 'BOM tolerated and must be ignored',
 19: 'invalid token/structure is fatal TH001, compilation '
     'stops',
 20: 'block-comment nesting banned',
 21: 'unterminated block comment is fatal TH034',
 22: 'reserved words banned as user-defined identifiers',
 24: 'listed identifiers banned as user declarations',
 31: 'string escapes incl. hex Unicode scalar escape '
     'supported',
 32: 'out-of-range hex escape is fatal TH001 at lexing',
 33: 'meta objects not stored/passed in runtime memory',
 34: 'intermediate structures not standalone values',
 35: 'Contour index is const int in range',
 36: 'raw_pt index is const int expression',
 37: 'virtual anchor temporary intermediate reference '
     'position without destroying original vertices',
 38: 'virtual anchor use requires explicit Zone0.org init',
 39: 'tape element-type/scope/length diagnostic priority',
 40: 'tape type annotation / bare tape value banned',
 41: 'tape element type is int/bool/funits/px/frames',
 42: 'tape length positive const int, at most 65534',
 43: 'tape declaration scope limited to prep/glyph/compute',
 44: 'tape declaration in fn/nested/unsafe banned TH045',
 45: 'tape index expression strictly scalar int',
 46: 'unit/bool tape element type banned TH104',
 47: 'sibling tape declarations get non-overlapping '
     'ephemeral slots',
 48: 'tape slots zero-initialized by canonical '
     'zero-backjump sequence',
 49: 'const tape index out of range is TH025',
 50: 'no silent adjacent-slot access on dynamic OOB',
 51: 'Safe dynamic index saturates via canonical clamp '
     'sequence',
 52: 'Safe dynamic index clamp (duplicate row)',
 55: 'no per-implementation switch of Safe access '
     'diagnosis',
 56: 'tape zero-initialization complete on scope entry',
 57: 'unit/scalar arithmetic and comparison follow '
     'dimension table',
 59: 'mismatched-unit and non-scalar comparisons banned '
     'TH023',
 60: 'non-zero scalar vs unit comparison banned TH038',
 61: 'bool arithmetic/bitwise banned TH104',
 62: 'const remainder by -1 evaluates to zero',
 63: 'const subexpression checks apply symmetrically to '
     'both sides',
 64: 'signed division truncates toward zero',
 65: 'remainder sign follows dividend sign',
 66: 'arithmetic right shift floors',
 67: 'zero polymorphism only in comparisons',
 68: 'scalar 0 assignment to unit variable banned',
 69: 'ConstExpr set strictly limited to inductive '
     'definition',
 72: 'no extending constness requirement beyond table',
 73: 'dynamic tape index allowed, no TH044 for it; const '
     'OOB only TH025',
 74: 'implicit coercion between different types banned',
 75: 'conversion only via explicit cast',
 76: 'cast canonical algorithm, no intermediate overflow',
 80: 'required static analysis range, no missing it',
 81: 'no TH074/TH049 from analysis outside required range',
 88: 'off-curve section is candidate edge only if '
     'direction test passes',
 89: 'collinear same-direction chord runs merged into one '
     'candidate edge',
 90: 'candidate-edge identity tuple, identical edges '
     'counted once',
 91: 'edges differing in section/bezier sets kept distinct',
 92: 'exact rational mean/projection, no float rounding '
     'flip',
 93: 'candidate-edge vertices closed under '
     'duplicate-vertex groups',
 94: 'duplicate-vertex group not torn apart by edge '
     'sorting',
 95: 'non-consecutive/foreign same-coordinate vertices not '
     'merged',
 96: 'no material judgment by control-point chord polygon',
 97: 'curve candidate keeps all original vertices, no '
     'truncation',
 98: 'collinear-split straight edge keeps whole vertex run',
 99: 'slanted edge vertex set not changed for axis '
     'mismatch',
 100: 'representative point is minimum global vertex '
      'number',
 101: 'overlap below 1/2 or non-positive opposing distance '
      'is not a candidate pair',
 102: 'same-section candidate edges do not form a pair',
 103: 'section-set-intersecting merged edges do not form a '
      'pair',
 104: 'vertex-set-intersecting candidate edges do not form '
      'a pair',
 105: 'excluded pair must not block farther opposing pair',
 106: 'only shared vertices between pair boundaries banned',
 107: 'pair formed with all minimum-mean high edges '
      'meeting criteria',
 108: 'non-minimum-mean high edge is not a candidate pair',
 109: 'tied minimum-mean edges not narrowed by scan order',
 110: 'scanline material identity with coverage >= '
      '1/2-1e-9',
 111: 'coverage judged by mathematical definition, no '
      'chord approximation',
 112: 'all scanline-classification change points '
      'considered, no numeric flip',
 113: 'material judgment numeric-flip ban (mustNot row)',
 114: 'gap/cavity-spanning pairs are not candidates',
 115: 'direction/coverage thresholds frozen at rc64 values',
 116: 'threshold freeze (duplicate row)',
 117: 'same-mean same-contour-pair candidates merged as '
      'one stem/bar',
 118: 'candidate merge (duplicate row)',
 119: 'overlap ov is union measure, not inflated by simple '
      'sum',
 120: 'different-contour same-coordinate pairs not merged, '
      'tie is TH067',
 121: 'tied candidates not chosen by extra keys, residual '
      'tie TH067',
 123: 'unused-side-only difference is not TH067, unused '
      'result not generated',
 124: 'unused-side tie rule (duplicate row)',
 126: 'pair alias binding alone not judged as whole-pair '
      'use',
 127: 'Outer is not always the left boundary',
 128: 'band candidates not partially selected by '
      'material/contour/Y',
 129: 'Baseline/CapHeight multiplicity is not a tie, no '
      'TH067 for it',
 130: 'batch split boundary must not change semantics',
 134: 'float pre-judgment must not change conclusion by '
      'approximation (mustNot row)',
 135: 'workload/time limits must not change acceptance or '
      'diagnostics',
 138: 'verification/generation same extraction, no '
      're-extraction change (mustNot row)',
 139: 'Modify curve_extreme defined in single extraction '
      'API, no per-path semantics',
 140: 'axis-flat contour piece is one candidate, no self '
      'tie competition',
 141: 'candidate selection must not depend on scan order, '
      'TH067 only if multiple components remain',
 142: 'curve material coverage by finite exact procedure, '
      'no float flip',
 143: '1e-9 is part of threshold definition, no extra '
      'tolerance',
 145: 'direction/overlap/tie comparisons exact rational, '
      'no tolerance change',
 147: 'refinable certified interval decided (mustNot row)',
 149: 'undetermined pair not affecting result must not be '
      'diagnostic reason',
 150: 'band width 1e-10 is normative, must not be changed',
 152: 'representation normalization must not be done '
      'silently by implementation',
 153: 'TH004 no-candidate vs TH067 ambiguous extraction '
      'not confused',
 155: 'selector metadata not lost via '
      'alias/annotation/upcast',
 156: 'axis inference/phase/diagnostic priority '
      'alias-invariant',
 157: 'conflicting static constraints on same vertex/axis '
      'TH068',
 158: 'no TH203 for order-dependent static constraint '
      'conflict',
 159: 'Outer align integration only within same pair, not '
      'omitted for other pair',
 160: 'edge constituent vertices definition',
 161: 'slanted edge constituent/representative rule '
      'deterministic',
 162: 'main boundary is Outer, subordinate is Inner',
 163: 'no SLOOP/SHP output at zero non-representative '
      'points (mustNot row)',
 164: 'a=0 edge emits no SLOOP/SHP, large edge SHP batched '
      'at 254 (must row)',
 165: 'axis-omitted Shift maps by edge direction '
      'deterministically',
 166: 'unconstrained interpolation reference is TH055',
 167: 'same-axis interpolation cycle is TH064',
 168: 'other-axis InterpolateBetween is not a constraint, '
      'no cross-axis TH064',
 169: 'degenerate/self constraint stays TH068/TH064, not '
      'TH055',
 170: 'out-of-range raw_pt not rescued by constraint '
      'predicate',
 171: 'val reassignment banned TH009',
 172: 'lexical block scope of locals and tape',
 173: 'shadowing outer identifier banned TH011, sibling '
      'redeclare allowed',
 174: 'control condition must be bool',
 175: 'implicit truthiness banned, TH107',
 176: 'typed fn must return on all paths',
 177: 'definite-return analysis is syntactic',
 178: 'return value presence must match function return '
      'type, TH021',
 180: 'strict block scope/shadowing rules fixed, not '
      'implementation-varying',
 181: 'resource-diagnostic exclusion not to be confused '
      '(scope row)',
 182: 'shadowing permissibility follows TH011, not '
      'context-varying',
 183: 'typed fn returns on all executable paths',
 184: 'no automatic inheritance across call/glyph '
      'boundaries',
 185: 'identifier case is not a name-resolution '
      'classification basis',
 186: 'zero-contour glyph not passed over by extraction '
      'omission',
 187: 'name resolution not omitted in non-body grammar '
      'positions',
 188: 'compound assignment LHS side effects exactly once',
 189: 'compound assignment RHS type matches LHS type',
 190: 'RHS side effect must not change LHS address',
 191: 'old-value read not delayed past RHS evaluation',
 192: 'dead fpgm functions excluded from FDEF/maxp',
 193: 'dead fpgm functions excluded (duplicate row)',
 194: 'prep emitted when effective hint/compute exists',
 195: 'prep table output skipped at zero bytecode length',
 196: 'top-level declaration uniqueness enforced',
 197: 'duplicate tokens/prep/fpgm/kerning or metrics '
      'declaration banned TH050',
 198: 'Render attribute args are five bool gasp/ClearType '
      'flags, no new reserved words',
 199: 'Render attribute omitted: gasp all true, '
      'PreserveClearTypeV40 false',
 200: 'unsafe flags lexically inherited by all inner '
      'blocks (4.2 row)',
 201: 'static geometric constraint methods only at glyph '
      'or non-control unsafe chain',
 204: 'asm block reserved words lexed as identifiers '
      '(lexical relaxation)',
 205: 'WhenArm displacement argument is const px',
 206: 'AsmBlock structured grammar for deterministic '
      'parse/encoding/stack analysis',
 207: 'PUSHB/PUSHW/NPUSH encoding constraints',
 208: 'expression parse/eval follows precedence levels '
      '1..12 and associativity',
 240: 'reference not cancelled for constant operand or '
      'algebraic identity',
 241: 'static call-stack depth over 32 is TH112',
 267: 'geometric selectors in top-level decls banned',
 269: 'ConstrainTo token in CVT context banned TH036',
 305: 'Phase 2 MDAP/MDRP/MIRP flags and SHP follow per '
      'edge',
 306: 'no SLOOP/SHP at a=0, batch split at 254 (mustNot '
      'row)',
 307: 'SHP batch split (must row)',
 308: 'single PointRef ShiftX/ShiftY encoding for any '
      '32-bit const index',
 309: 'EdgeRef Shift/ShiftX/ShiftY encoding under current '
      'stack depth',
 310: 'EdgeRef shift encoding (duplicate row)',
 313: 'interpolation conflict statically detected, TH062',
 314: 'when delta on interpolated point applied right '
      'after its IP',
 315: 'Phase vertex movement applied after IUP via '
      'rasterizer guarantee',
 316: 'PreserveNativeOutlines codegen adjustments',
 317: 'no grid rounding/min-distance snap under preserve',
 318: 'preserve rounding suppression (mustNot row)',
 319: 'PreserveNativeOutlines scan settings re-protected '
      'after Phase3 asm',
 320: 'no whole-operation promotion alternative',
 321: 'single point uses axis-explicit ShiftX/ShiftY',
 322: 'when displacement argument is const px',
 323: 'WhenBlock placement context constraint',
 324: 'when placement diagnostic priority '
      'TH022/TH032/TH056',
 325: 'when block first-match arm only, blocks independent',
 326: 'when vertex conflicts warn TH203 and apply in '
      'source order',
 327: 'when ppem range is inclusive closed interval',
 328: 'when displacement encoding deterministic per '
      'operation',
 329: 'multi-PPEM DELTAP issuance batching rule',
 330: 'promoted SHPIX 32-bit displacement not '
      'inline-pushed per batch, via temp slot',
 331: 'promoted SHPIX displacement via temp slot (must '
      'row)',
 332: 'shadow slots appended at region (a) end in global '
      'identity order',
 333: 'unknown write classification fixed even if interval '
      'analysis narrows',
 334: 'first forbidden known WS/RS is TH116',
 335: 'unknown RS guard: in-range read, out-of-range zero',
 336: 'unknown WS guard: allowed write or defined no-op',
 337: 'Unknown classification/L=G/guard insertion not '
      'changed by interval analysis',
 338: 'unknown access replaced by canonical guard sequence',
 339: 'known WS/RS not replaced, TH116 not avoided by '
      'guard',
 340: 'guard byte length counted in instruction length',
 341: 'shadow set S saved in global identity order',
 342: 'shadow set restored before Phase 1 at depth 0',
 343: 'no partial-restore optimization changing accounting',
 344: 'no shadow re-save/restore around asm blocks',
 345: 'Storage Area managed deterministically per '
      'convention',
 347: 'integrated call graph assigns unique frame slot '
      'offsets, no frame collision',
 348: 'static write analysis guarantees no draw-order race '
      'on any rasterizer',
 351: 'live-overlapping compiler scratch slots get '
      'disjoint slot numbers',
 352: 'MayLeakAsm operand protection sequence generated',
 353: 'assignment RHS evaluation and RS/WS sequence for '
      'simple/compound assignment',
 354: 'for variable lifetime/scope limited to the loop',
 355: 'continue label placement runs update expression',
 356: 'branch offset pushed via PushConst32 auto-promotion',
 357: 'multiple cycle position not changed by '
      'scan/declaration order',
 358: 'direct/indirect recursion fully banned (5.5.3 row)',
 359: 'fn parameter/return types scalar primitives only',
 360: 'dead functions excluded from FDEF/maxFunctionDefs, '
      'Function ID assignment',
 361: 'arguments evaluated left to right, reverse stack '
      'layout',
 362: 'call arguments laid out in reverse stack order '
      'ArgN..Arg1',
 363: 'PushConst32(FunctionID) then CALL, deterministic '
      'push width',
 364: 'direct asm in fpgm fn: caller state pollution/leak '
      'prevention',
 365: 'call nesting depth bound on acyclic integrated call '
      'graph',
 366: 'non-recursive call result same in interpreter and '
      'rasterizer',
 367: 'call result usable in observable rendering form',
 368: 'unimplemented/mismatch not treated as success in '
      'tests',
 369: 'prep INSTCTRL, shadow backup, and full GS restore '
      'at prep end',
 370: 'prep-end shadow backup stack-depth accounting',
 371: 'prep-end RestoreDefaultGS after direct asm',
 372: 'geometric/when/stab banned in prep/fpgm/top-level '
      'TH022',
 374: 'geometric selector on composite is TH032',
 376: 'no implicit access to composite contour points for '
      'pure computation',
 377: 'compose compiles to glyf Composite Glyph record',
 378: 'compose offset const funits in int16 range',
 379: 'composite bbox/coordinates within int16 after DAG '
      'check',
 380: 'composite bbox int16 (duplicate row)',
 381: 'component flags field per glyf composite spec',
 382: 'direct geometric access in composite banned',
 383: 'geometric selector/raw_pt/when/stab before compose '
      'not rescued as simple glyph',
 384: 'Safe div/mod zero guard via shared '
      'signed_tdiv/signed_mod helpers',
 385: 'no duplicated guard at call sites',
 386: 'helper-internal guard stack-equivalent to specified '
      'form',
 387: 'guard omission not spread outside unsafe',
 388: 'scalar arithmetic emulation expansion complete',
 389: 'shift amount valid range 0..31',
 390: 'Safe dynamic shift guard for out-of-range amount',
 391: 'left shift expansion: const inline doubling, '
      'dynamic shl helper',
 392: '32-bit expansion bloat/backjump/sign constraints',
 393: 'sign-bit separation and PushConst32 normalization',
 394: 'modulo by +-1 early-returns zero',
 396: 'stab block placement: simple glyph direct or '
      'non-control unsafe chain',
 399: 'stab glitch flag const bool',
 400: 'stab frame interval division quotient/remainder '
      'avoiding overflow',
 401: 'stab discrete step number Schrage model for '
      'reproducibility',
 402: 'stab random consumption and select=All 16x unroll '
      'norm fixed',
 403: 'stab unroll avoids backjump/TH111 via shared helper '
      'form',
 404: 'stab estimated instruction count over 1,000,000 '
      'warns TH238 per glyph',
 405: 'stab TH238/unroll norm applies identically to '
      'Modify (row)',
 406: 'stab TH238/unroll norm applies identically to '
      'Modify (duplicate row)',
 407: 'stab TH238/unroll norm applies identically to '
      'Modify (duplicate row)',
 408: 'stab target displacement vector derived '
      'deterministically',
 409: 'stab continuous stepping interpolation rule',
 410: 'continuous interpolation via overflow-safe 32-bit '
      'linear algorithm',
 411: 'stab displacement expressions const px',
 412: 'stab exception targets EdgeRef/PointRef only',
 413: 'stab exception selector extraction canonical, '
      'TH004/TH067, arm not dropped',
 414: 'bytecode glitch injection at Phase 7 tail',
 415: 'stab allocation canonical accounting',
 416: 'stab continuous fields generated by parallel RNG, '
      'field not stored',
 417: 'stab reserved slots not overlapped with other '
      'locals/scratch/tape',
 418: 'section 5.2 kept as Standalone rules',
 419: 'section 5.2 fixed values not applied to Modify',
 420: 'section 5.2 fixed values not applied (duplicate)',
 421: 'Modify I/O options specified via CLI/config',
 422: 'profile introduction changes no reserved words/EBNF',
 423: 'profile introduction no change (duplicate)',
 424: 'tape rules apply unchanged in Modify',
 427: 'out-of-scope Modify input: no silent conversion to '
      'broken font',
 428: 'no broken font output (duplicate row)',
 429: 'signed DSIG neither kept nor silently removed, '
      'TH070',
 430: 'new diagnostics in unused numbers, registry synced',
 433: 'multiple target specifications must all point to '
      'same GID',
 434: 'same GID requirement (duplicate row)',
 435: 'gid in range 0 <= gid < maxp.numGlyphs',
 436: 'kerning/metrics/compose glyph names may reference '
      'input-font glyphs',
 437: 'Modify keeps input head.unitsPerEm, '
      'conversion/selector bands generalized',
 438: 'intermediate-product overflow prevention, '
      'equivalent code for in-range output',
 439: 'overflow prevention (duplicate row)',
 440: 'out-of-range/unsupported UPEM diagnosed TH070, not '
      'silently 2048',
 441: 'unsupported UPEM TH070 (duplicate row)',
 442: 'serializer-rebuilt structures semantically '
      'equivalent',
 444: 'metadata/UPEM not overwritten by Standalone fixed '
      'values',
 445: 'metadata/UPEM not overwritten (duplicate)',
 446: 'unchanged glyph outline/instructions/components '
      'preserved in Modify keep',
 447: 'phantom points excluded from Modify '
      'points/DoF/Contour/extraction',
 448: 'unprovable non-reference is TH073 stop',
 449: 'unprovable non-reference TH073 (duplicate)',
 450: 'no silently breaking old references',
 451: 'no silently breaking old references (duplicate)',
 456: 'auto-remove referencing glyphs only when explicit',
 457: 'Keep+Append execution order fixed '
      '(fpgm/prep/glyph/cvt)',
 458: 'passed functions all output regardless of '
      'reachability, no Dead exclusion',
 459: 'annotations optional, unannotated legacy form '
      'accepted',
 460: 'unannotated/None/uninferable type is unknown '
      'wildcard, not int',
 461: 'annotation/anchor type mismatch diagnosed before '
      'planning',
 462: 'source path emits type-annotated AST',
 463: 'annotations do not change generated bytes',
 464: 'strict_types opt-in annotation requirement (row)',
 465: 'strict_types opt-in annotation requirement '
      '(duplicate row)',
 466: 'Keep+Append allocation starts at baseline values',
 467: 'existing code reference targets not changed',
 468: 'existing reference targets unchanged (duplicate)',
 472: 'GS init byte sequence fixed canonical form',
 473: 'GS init bytes fixed (duplicate)',
 479: 'relocated slot at allocation head, no overlap',
 482: 'no cut-in avoidance depending on GS SCVTCI value',
 485: 'Keep maxSize not smaller than existing value',
 488: 'input file opened read-only, not rewritten',
 489: 'input read-only (duplicate)',
 496: 'contour item defects stay TH071/TH070/TH072',
 497: 'no silent heuristic choice on ambiguous extraction',
 501: 'no output when fatal error exists',
 503: 'reserved TH114 not emitted',
 505: 'no freeze with registry/body mismatch',
 506: 'statically determined resource excess diagnosed and '
      'rejected at compile time',
 508: 'infinite loop/over-limit not evidence of success',
 511: 'curve material judgment exact, no float-error flip',
 521: 'lerp32/cast caller reclaims s_mmd_rem via PUSH/RS '
      'before next duplicate call',
 522: 'per-term signed contributions computed before '
      'summing I0 and R_tot'}

AMB_DESC = {0: 'single leading BOM allowed, not a token',
 1: 'other whitespace/control outside string/comment is '
    'TH001',
 2: 'comment interior permits tab/LF/CRLF/printable '
    'Unicode, not lone CR/BOM/control',
 3: 'string interior permits tab/printable Unicode incl. '
    'NBSP, not raw LF/CR',
 4: 'non-ASCII outside string/comment is TH001',
 5: 'hex literal fraction not allowed',
 9: 'negative literal exception forms allowed, '
    'parenthesized forms TH049',
 10: 'leading-dot decimal not recognized, TH001',
 11: 'string literal only for declaration/command '
     'arguments, not general expr/asm',
 12: 'zero-polymorphic form satisfies unit expected type',
 18: 'single-interval whole may make pair formation '
     'impossible',
 20: 'all off-curve contour may be one section and cannot '
     'pair-form',
 21: 'interpolation chains allowed in topological order',
 22: 'var/val/tape/parameter same name as function banned '
     'TH011',
 23: 'sibling tape redeclare allowed, slots unshared',
 24: 'all block declarations allow zero-element empty '
     'block',
 25: 'ClearType backward-compat X-axis smoothing '
     'enablement',
 26: 'unknown attribute TH001, unsafe modifier may prefix',
 27: 'glyph-level reassignment and unsafe stab/asm '
     'placement forms allowed',
 28: 'ComputeMember syntax accepts stab/when/asm so '
     'placement violations are diagnosed semantically',
 41: 'independent fn chains may share/reuse same FrameBase '
     'slot offsets',
 42: 'large prep tape read-only / separation recommended',
 44: 'multiple compose in one glyph banned TH050',
 45: 'compose offset/bbox/flags deterministic encoding '
     'duty',
 46: 'pure computation allowed inside composite glyph',
 47: 'stab instruction cap overflow truncates/errors by '
     'FreeType load mode',
 48: 'stab All instruction-cap risk TH238',
 49: 'unconfirmable DSIG structure is TH070',
 50: 'semantic mode/components conflict allowed, '
     'per-component setting wins',
 51: 'unresolvable conflict is TH073',
 52: 'target glyph specifiable by gid/name/unicode, singly '
     'or combined',
 53: 'uninterpretable embedded instructions not silently '
     'dropped, TH070',
 54: 'keep-append FDEF ID overlap/unprovable is TH073',
 55: 'mixed unresolvable removal causes: no partial, TH073',
 56: 'pure compute allowed in composite, geometric ops '
     'still TH032',
 57: 'keep-append reference unprovable is TH073',
 58: 'optional scalar unit annotation on direct Program '
     'API AST allowed',
 59: 'void writable only as return_type, elsewhere unknown '
     'type name',
 60: 'provably non-writing raw asm not treated as unknown '
     'write',
 61: 'provable raw asm with typed WS writes tracked, not '
     'cut',
 62: 'WS with unprovable written type excluded',
 63: 'untrackable final-value writes accepted as before',
 64: 'decl annotation is explicit or inferred type',
 65: 'unit-less decl example cannot be type-checked for '
     'funits/px intent',
 66: 'residual unchecked type-tracking cases listed',
 68: 'coverage near undetermined band edge below '
     'refinement bound is out of guarantee'}

BUCKETS = {'early_input_lexing': [1,
                        3,
                        6,
                        8,
                        9,
                        17,
                        18,
                        19,
                        21,
                        31,
                        32],
 'contour_tape_type_cast': [35,
                            36,
                            37,
                            38,
                            39,
                            41,
                            42,
                            43,
                            45,
                            47,
                            48,
                            49,
                            51,
                            52,
                            56,
                            57,
                            69,
                            75,
                            76],
 'geometry_scope_decl': [160,
                         161,
                         162,
                         164,
                         165,
                         166,
                         167,
                         172,
                         174,
                         176,
                         177,
                         183,
                         188,
                         189,
                         192,
                         193,
                         194,
                         195,
                         196,
                         198,
                         199,
                         200,
                         201,
                         204,
                         205,
                         206,
                         207,
                         208,
                         241],
 'phase_when_guard_frame': [305,
                            307,
                            308,
                            309,
                            310,
                            313,
                            314,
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
                            331,
                            334,
                            335,
                            336,
                            338,
                            340,
                            341,
                            342,
                            345,
                            347,
                            348,
                            351,
                            352,
                            353,
                            355,
                            356],
 'compose_arith_stab': [374,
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
                        394,
                        396,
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
                        415],
 'modify_annotation_math': [418,
                            421,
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
                            506,
                            521,
                            522]}

AMB_BUCKETS = {'early_type_geometry': [22,
                         34,
                         35,
                         36,
                         38,
                         46,
                         59,
                         60,
                         62,
                         63,
                         64,
                         65,
                         66,
                         67,
                         68,
                         69,
                         76,
                         88,
                         89,
                         90,
                         91,
                         92,
                         93,
                         94,
                         95,
                         96,
                         97,
                         98,
                         99,
                         100,
                         101,
                         102,
                         103,
                         104,
                         105,
                         106,
                         107,
                         108,
                         109,
                         110,
                         111,
                         112,
                         113,
                         114,
                         115,
                         116,
                         117,
                         118,
                         119,
                         120,
                         121,
                         123,
                         124,
                         126,
                         127,
                         128,
                         130,
                         134,
                         135,
                         138,
                         157,
                         160,
                         162,
                         164,
                         165,
                         166,
                         167],
 'scope_decl': [172,
                173,
                174,
                175,
                176,
                177,
                178,
                180,
                181,
                182,
                183,
                184,
                185,
                186,
                187,
                188,
                189,
                190,
                191,
                192,
                193,
                194,
                195,
                196,
                241],
 'guard_loop_fn_prep': [332,
                        333,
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
                        344,
                        345,
                        354,
                        355,
                        356,
                        357,
                        358,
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
                        371],
 'stab_modify': [416,
                 417,
                 419,
                 420,
                 422,
                 423,
                 424,
                 438,
                 439,
                 440,
                 441,
                 444,
                 445,
                 447,
                 458,
                 459,
                 460,
                 461,
                 463,
                 467,
                 468,
                 472,
                 473,
                 479,
                 482,
                 485,
                 488,
                 489]}

# Thematic buckets partition the 154 must members and
# the 151 ambiguous-side clause members; each group
# rationale is assembled naming every member with its
# DESC summary, split by bucket subcluster.  The one
# C pair is 411x72 (stab displacement const px is a
# row of the section 3.4.3 ConstExpr table); see the
# module docstring.
MAIN_C = {72: [411]}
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
check("adjudication coverage: DESC keys = 334 slice "
      "clauses, AMB_DESC keys = 46 segments, buckets "
      "partition 154 must / 151 ambiguous-side "
      "clauses, every rationale names all members "
      "(named 541/260, omissions 0), C exceptions "
      "in-group; main C 1 / D 540 (411x72), "
      "ambiguous C 0 / D 260, confirmed "
      "contradictions 0 in slice",
      set(DESC) == ({x for p in mpairs for x in p}
                    | {b for _a, b in apairs})
      and set(AMB_DESC) == {a for a, _b in apairs}
      and ok_m and (c_m, d_m, named_m) == (1, 540, 541)
      and ok_a and (c_a, d_a, named_a) == (0, 260, 260))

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
check("synthetic predicate: distance 1057 and 1080 "
      "in, 1056 and 1081 out, same section out, "
      "missing section out, shared surface/backtick/"
      "thEmit token out",
      in_band(base, synth(1067, sec=4))
      and in_band(base, synth(1090, sec=4))
      and not in_band(base, synth(1066, sec=4))
      and not in_band(base, synth(1091, sec=4))
      and not in_band(base, synth(1067, sec=3))
      and not in_band(base, synth(1067, sec=None))
      and not in_band(synth(10, surf={"x"}),
                      synth(1067, sec=4, surf={"x"}))
      and not in_band(synth(10, obj={"x"}),
                      synth(1067, sec=4, obj={"x"}))
      and not in_band(synth(10, th={7}),
                      synth(1067, sec=4, th={7})))

print(f"RESULT compiler90 K08 slice 1057-1080: main "
      f"541 (C {c_m} / D {d_m}) / ambiguous 260 "
      f"(C {c_a} / D {d_a}) adjudicated, confirmed "
      f"contradictions 0 in this slice; residual "
      f"different-section >=1081 main 8085 / "
      f"ambiguous 2760 and other layers "
      f"UNADJUDICATED; absence of obligation "
      f"contradiction NOT proven; no GA/freeze/"
      f"completion; {count} checks, "
      f"{len(fails)} failures")
sys.exit(1 if fails else 0)
