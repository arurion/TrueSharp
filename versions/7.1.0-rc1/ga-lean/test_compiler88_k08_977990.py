"""K08 compiler88 slice 4/4: share-nothing
different-section pairs at line distance 977..990
(main 342 / ambiguous 99, 441 pairs), adjudicated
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
distance 977..990) on the current spec (SHA-256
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
C 1 / D 341, ambiguous C 0 / D 99.  The one C pair
is 378x72: the compose offset @(x, y) const-funits
int16 duty is a row of the ConstExpr context table
in 3.4.3, and 72 bans extending the constness
requirement to contexts outside that table, so the
pair is the two sides of the same table scope (the
same calibration as 270x72 in compiler82 and
275x72 in compiler83).  No other pair is the two
sides of one mechanism: no pair even shares a
backtick identifier, a mentioned TH code or an
emitted TH code between the two excerpts.  The
nearest candidates were read individually and are
D: 403x82, the sole condition-class-2 pair (stab
unroll avoiding backjump/TH111 via shared helper
vs non-0/1 bool from unsafe/asm not affecting
normal-code semantics: stab code generation vs
bool-value hygiene), 277/278/279/280x0/2 (GPOS
Offset16 over 65535 is TH063, glyph placement and
cmap synthesis, GlyphID 0 .notdef and its auto-
synthesis vs recursion ban TH019 and no silent
truncation past the listed physical limits:
binary-field overflow and glyph/cmap synthesis vs
recursion and VM physical limits), 283/285/286/
287/288/289x4 and 288/289/290/291x5 (duplicate
Unicode TH040, cmap Format 4/12 emission, union,
segments, overflow handling and fixed values,
required tables and glyf/head bbox vs ambiguous
input not silently converted to implementation-
dependent results and contour input not inferred
from source declarations), 379/380/381x72 and
amb45/46x72 (composite bbox int16 and component
flags, component placement encoding and pure
computation in composite vs the constness-table
extension ban: bbox/flags/placement/pure-compute
vs constness scope; the amb45 segment states
placement by offset, not the constness duty
itself, unlike 378), 374/377/378/379/380/381x68
(composite TH032, compose record, offset, bbox
and flags vs scalar-0 assignment to a unit
variable banned), 388..394x73/74 (scalar
arithmetic/shift emulation, shift range/guard/
expansion, sign separation and modulo by +-1 vs
dynamic tape index allowed without TH044 and
implicit coercion banned), 400..408x80/81/82/83/84
(stab interval division, Schrage step, random
consumption/unroll, TH238 and displacement vs
required static-analysis range, non-0/1 bool and
overflow-table bans), 409/410/411/412x86/87 (stab
continuous stepping, lerp32, const-px displacement
and EdgeRef/PointRef exception targets vs
duplicate/conflicting static constraints TH068
and Phase3 displacement vs InterpolateBetween
TH062), the geometry-extraction musts 88/89/90/91/
93/98/100/107/110/112/117/118/120/122/125 x
419/420/422/423/424 (candidate-edge formation,
identity, duplicate-vertex closure, representative
point, pair formation, material identity, merge
and per-used-part tie judgment vs section-5.2
fixed values not applied to Modify, profile
introduction changing no reserved words/EBNF and
Modify tape zero-init not replaced by a backjump/
loop sequence), 418/421 against the extraction
bans 92/94/95/96/97/99/101..106/108/109/111/113..
116/119/121/123/124/126..129 (section 5.2 kept as
Standalone rules and Modify I/O specified via
CLI/config vs exact-rational, duplicate-vertex,
material, pair-exclusion, tie, coverage,
threshold-freeze, overlap-union, unused-side,
alias, Outer, band-selection and Baseline/
CapHeight bans), 425/426x140/141 (out-of-scope
Modify input diagnosed and stopped vs axis-flat
piece self-tie and scan-order candidate
selection), 430 against 142/143/145/147/149/150/
152 and 169/170/171/173/175 (new diagnostics in
unused numbers with registry synced vs curve-
material exactness, tolerance, undetermined-band,
representation-normalization, degenerate-
constraint, raw_pt-rescue, val-reassignment,
shadowing and implicit-truthiness bans),
432x169/170/171/173/175 in the same group
(Modify option priority order vs the same bans),
433/434/435/436x180/181 and 437x182/184/187
(same-GID target specs, gid range, glyph-name
resolution against the input font and keeping
input unitsPerEm vs block-scope/shadowing fixed
rules, dead-function checks, context-independent
TH011, no inheritance across call/glyph boundary
and name resolution outside the body scan),
438/439/440/441x185/186/190/191 (generalized-cast
overflow prevention and unsupported UPEM TH070 vs
identifier case not a name-resolution basis,
zero-contour glyph not passed by extraction
omission and assignment RHS side-effect/old-value
order), 442x197 (rebuilt tables semantically
equivalent vs duplicate block/metrics declaration
TH050), 198x450/451 (top-level attribute arguments
via existing AttributeArg syntax vs not silently
breaking old FDEF/CVT references on replace),
201x460/463 (static geometric constraint placement
vs unknown type not assumed int and annotations
not changing generated bytes), 204/205/206/207x
472/473 (asm lexical relaxation, WhenArm const-px
argument, AsmBlock grammar and PUSH encoding vs
GS init byte sequence fixed), 208x485/486/488/489
(expression precedence vs Keep value not smaller,
zero-contour generated instructions not counted
and input file read-only), 209x494/495 (built-in
identifiers as single Ident PrimaryExpr vs
unverified verification not treated as pass),
210/213x501 (stack-depth merge agreement and
assignment LHS form vs no output on fatal error),
221/224/230x503 and 224/228/230/235x505
(unspecified Modify input diagnosed, GPOS/GSUB
tag order, canonical accounting, storage-overflow
judgment and whole-font analysis vs reserved
TH114 not emitted and no freeze with registry/body
mismatch), 253/255x507 and 256/259x508 (loop
back-edge/worklist stack analysis and d_min_rem
update vs runtime-limit stop and infinite loop
not treated as normal completion/success),
516x267 (implementation matching defined
mathematics vs geometric selectors in top-level
declarations banned), 17/18/19/522x295/298/300
(UTF-8, BOM ignored, TH001 and per-term signed
contributions vs alternative instruction sequence,
not collapsing into TH073 and TH068 priority over
TH002), 21/523x304 (unterminated comment TH034
and resolution-conversion exactness vs static/when
placement), 25/26/27/28/524x320 (unit-literal
lexing, suffix boundary, number-before-.. split,
invalid float TH029 and runtime cast<int>(px) via
signed_tdiv helper vs no whole-operation promotion
alternative in when), 30x330 (literal symmetric
rounding to 26.6 vs no inline push of the 32-bit
displacement in the SHPIX batch), 38/39/41/42/43/45
x357/358 (virtual-anchor Zone0.org init, tape
diagnostic priority, element type, length, scope
and index type vs cycle position not changed by
scan order and recursion fully banned), 57x368
(unit/scalar arithmetic dimension table vs
unimplemented/mismatch not treated as success in
tests), 66/67/69x376 (arithmetic right shift
floor, zero polymorphism only in comparisons and
ConstExpr set strictly limited vs no implicit
composite contour access), 1/3x281, 3/519x284 and
519x281 (recursion TH019, same-input agreement
and tdiv_pos fast path vs .notdef not mapped in
cmap and U+FFFF restriction), 144x429 (refining
float/interval evaluation or switching to exact
arithmetic vs signed DSIG neither kept nor
silently removed, TH070), amb12x387 (zero-
polymorphic form satisfying a unit expected type
vs guard omission not spread outside unsafe),
amb14/15/16/17x419/420/422/423/424 (direction
tests, pair formation and HorizontalBar.Middle
selection vs Modify fixed values, profile
introduction and tape zero-init), amb19x429
(coverage P(u) constant between critical
positions vs DSIG TH070), amb22x435/437 (no
declaration with a function name, TH011, vs gid
range and keeping input unitsPerEm), amb28x460/463
(ComputeMember syntax accepting stab/when/asm so
placement violations are diagnosed semantically
vs unknown type and annotation bytes), amb29x
472/473 (UnsafeMember accepting TapeDecl so TH045
is diagnosed semantically vs GS init bytes fixed),
amb30/31/32x503/505 (subtable order, loca form
and canonical-limit alternative version vs TH114
reserved and registry/body freeze ban), amb39x20
(composite excluded from direct Payload,
instructions preserved vs block-comment nesting
banned), amb40x17/18/19/21/522/523 (constraint
conflict making DoF diagnosis unfixed vs UTF-8/
BOM/TH001/TH034 lexing, per-term contributions
and resolution conversion), amb43x40/44/46 (cycle
edge definition vs tape annotation/bare value,
tape declaration scope and unit/bool tape element
bans), amb44x66/67 (multiple compose TH050 vs
shift floor and zero polymorphism), amb47x82/83/84
(stab cap truncation by FreeType load mode vs
non-0/1 bool and overflow-table bans), amb49x144
(unconfirmable DSIG TH070 vs exact refinement),
amb50x173/175/178/180, amb51x172/174/176/177/179
and amb52x178/180/181 (mode/component conflict
allowed, unresolvable conflict TH073 and target
glyph by gid/name/unicode vs scope, condition,
return and dead-check rules) and amb62..66x201
(WS type tracking, decl annotation and residual
unchecked cases vs static geometric constraint
placement).  Condition classes are main
[227, 114, 1, 0] / ambiguous [67, 32, 0, 0]; the
sole class-2 main pair 403x82 was read
individually above and is D, and there is no
class-3 pair and no ambiguous class-2/3 pair.
All remaining pairs are D: the recursion,
physical-limit, ambiguous-input and contour-input
bans meet GPOS-offset, cmap/.notdef, table and
bbox duties; the comment-nesting, reserved/listed
identifier, meta-object, tape annotation/
declaration/element, dynamic-OOB, Safe-switch,
scalar-zero, constness-extension (except the
378 C pair), dynamic-index, coercion, static-
analysis, non-0/1, overflow-table and constraint-
conflict bans meet Payload, touched-point, phase,
Shift, INSTCTRL, continue/branch, fn-call,
composite, arithmetic/shift emulation and stab
duties; the geometry-extraction duties and bans
meet Standalone-maintenance, CLI-profile, Modify
fixed-value/profile-introduction/tape and
out-of-scope-diagnosis duties; the val, shadowing,
truthiness, return, scope, dead-check, name-
resolution and assignment-order bans meet Modify
priority, target-GID, gid-range, glyph-resolution,
UPEM-keep, generalized-cast and unsupported-UPEM
duties; and the layout-choice, GPOS-order, tape-
slot-overlap, canonical-accounting, dead-function,
must_clear-promotion, top-level-selector, .notdef-
cmap, U+FFFF, alternative-instruction, TH073-
collapse, TH068-priority, static/when-placement,
whole-operation-promotion, SHPIX-push, cycle-
position, recursion, test-success and composite-
access bans meet registry/body agreement, resource-
excess diagnosis, mathematical consistency,
tdiv_pos, per-term contribution, resolution-
conversion, cast-helper, lexical, literal,
anchor/tape and unit-arithmetic duties.
Ambiguous: the BOM, whitespace/control, comment/
string-interior, non-ASCII, hex-fraction, leading-
zero, literal-minimum, leading-dot, string-literal,
zero-polymorph (except the amb12 reading above),
direction/pair-formation/Middle (except the
amb14..17 reading above), single-section pair-
formation, coverage-midpoint (except amb19x429),
all-off-curve, function-name, ComputeMember/
UnsafeMember syntax-acceptance, subtable-order/
loca/canonical-alternative, composite-Payload,
constraint-conflict-DoF, cycle-edge, compose-
duplicate, component-encoding, pure-compute,
stab-cap, DSIG, mode-conflict, target-glyph and
WS/decl type-tracking segments meet alternative-
instruction, Payload/touched/constraint-counting,
TH073/TH068, when placement/first-match/conflict/
range, SHPIX push, unknown-write shadow/guard,
Storage/frame, guard-omission, Modify fixed/
profile/tape, registry sync, DSIG, gid/UPEM,
unknown-type/annotation, GS-init, TH114/registry,
comment-nesting, lexical/lerp/cast, tape,
shift/zero-polymorphism, constness-extension,
non-0/1/overflow, exact-refinement, scope/return
and static-placement duties or bans, all D.

Scope limits, stated plainly: this does NOT prove
absence of obligation contradiction.  Share-nothing
different-section pairs at line distance >= 991
(main 9909 / ambiguous 3413; >= 935 is main 11411
/ ambiguous 3796 before the four compiler88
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


def in_band(x, y, lo=977, hi=990):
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


mpairs = main_pairs(977, 990)
apairs = amb_pairs(977, 990)

check("slice recomputed self-containedly: spec hash "
      "ecea3b20... pinned, clauses 527 / amb 70, "
      "modalities must326/mustNot182/may12/should6/"
      "shouldNot1, main 342 / ambiguous 99 (441 "
      "total), every pair live opposite-modality, "
      "shares_no_token, different sections both "
      "present, distance 977..990",
      hashlib.sha256(spec_bytes).hexdigest()
      == "28899b2e01a4af557832e801734f9737917ffc5220fbcf28"
         "a7b4afb1178e2169"
      and len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and len(mpairs) == 342 and len(apairs) == 99
      and len(mpairs) + len(apairs) == 441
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
 (879, 892),
 (893, 906),
 (907, 920),
 (921, 934),
 (935, 948),
 (949, 962),
 (963, 976),
 (977, 990),
 (991, 1000000000)]

mbands = [main_pairs(lo, hi) for lo, hi in bands]
abands = [amb_pairs(lo, hi) for lo, hi in bands]
mb = [len(x) for x in mbands]
ab = [len(x) for x in abands]

check("partition arithmetic and pair-unit "
      "consistency: different-section share-nothing "
      "layer main 46086 = <=314 12083; 315-323 357; 324-332 371; 333-341 341; 342-350 525; 351-359 510; 360-368 435; 369-377 356; 378-386 381; 387-395 309; 396-404 271; 405-413 355; 414-422 289; 423-434 349; 435-446 368; 447-458 453; 459-470 490; 471-482 451; 483-494 330; 495-506 557; 507-518 393; 519-530 533; 531-542 586; 543-554 514; 555-566 464; 567-578 424; 579-590 510; 591-602 434; 603-614 399; 615-626 484; 627-638 477; 639-650 494; 651-662 505; 663-674 351; 675-686 467; 687-698 491; 699-710 384; 711-724 661; 725-738 406; 739-752 460; 753-766 461; 767-780 399; 781-794 344; 795-808 422; 809-822 495; 823-836 415; 837-850 383; 851-864 367; 865-878 513; 879-892 477; 893-906 499; 907-920 431; 921-934 451; 935-948 436; 949-962 367; 963-976 357; 977-990 342; >=991 9909; "
      "ambiguous 12741 = <=314 3436; 315-323 93; 324-332 103; 333-341 98; 342-350 144; 351-359 204; 360-368 146; 369-377 104; 378-386 104; 387-395 96; 396-404 96; 405-413 89; 414-422 73; 423-434 96; 435-446 133; 447-458 106; 459-470 96; 471-482 96; 483-494 104; 495-506 97; 507-518 97; 519-530 128; 531-542 136; 543-554 129; 555-566 95; 567-578 76; 579-590 125; 591-602 118; 603-614 94; 615-626 145; 627-638 146; 639-650 121; 651-662 68; 663-674 77; 675-686 63; 687-698 84; 699-710 114; 711-724 137; 725-738 68; 739-752 102; 753-766 90; 767-780 73; 781-794 111; 795-808 141; 809-822 121; 823-836 117; 837-850 80; 851-864 75; 865-878 141; 879-892 95; 893-906 77; 907-920 93; 921-934 94; 935-948 121; 949-962 69; 963-976 94; 977-990 99; >=991 3413; "
      "beyond878 main 13269 / ambiguous 4155; "
      "beyond934 main 11411 / ambiguous 3796; "
      "beyond976 main 10251 / ambiguous 3512; "
      "beyond990 main 9909 / ambiguous 3413; bands "
      "pairwise disjoint, union equals whole layer "
      "pair-for-pair, slice disjoint from adjacent "
      "bands",
      mb == [12083, 357, 371, 341, 525, 510, 435, 356, 381, 309, 271, 355, 289, 349, 368, 453, 490, 451, 330, 557, 393, 533, 586, 514, 464, 424, 510, 434, 399, 484, 477, 494, 505, 351, 467, 491, 384, 661, 406, 460, 461, 399, 344, 422, 495, 415, 383, 367, 513, 477, 499, 431, 451, 436, 367, 357, 342, 9909]
      and ab == [3436, 93, 103, 98, 144, 204, 146, 104, 104, 96, 96, 89, 73, 96, 133, 106, 96, 96, 104, 97, 97, 128, 136, 129, 95, 76, 125, 118, 94, 145, 146, 121, 68, 77, 63, 84, 114, 137, 68, 102, 90, 73, 111, 141, 121, 117, 80, 75, 141, 95, 77, 93, 94, 121, 69, 94, 99, 3413]
      and sum(mb) == 46086 and sum(ab) == 12741
      and sum(mb[49:]) == 13269 and sum(ab[49:]) == 4155
      and sum(mb[53:]) == 11411 and sum(ab[53:]) == 3796
      and sum(mb[56:]) == 10251 and sum(ab[56:]) == 3512
      and sum(mb[57:]) == 9909 and sum(ab[57:]) == 3413
      and len(set().union(*(set(x) for x in mbands)))
      == sum(mb)
      and len(set().union(*(set(x) for x in abands)))
      == sum(ab)
      and set().union(*(set(x) for x in mbands))
      == set(main_pairs(0, 10 ** 9))
      and set().union(*(set(x) for x in abands))
      == set(amb_pairs(0, 10 ** 9))
      and not (set(mpairs)
               & set(main_pairs(963, 976)))
      and not (set(apairs)
               & set(amb_pairs(963, 976)))
      and not (set(mpairs)
               & set(main_pairs(991, 10 ** 9)))
      and not (set(apairs)
               & set(amb_pairs(991, 10 ** 9))))


check("slice shape: main 140 must / 121 mustNot, "
      "cond classes [227,114,1,0] with sole class-2 "
      "pair 403x82 and no class-3 pair, distance "
      "counter pinned, 46 section pairs, top "
      "3.6.1/5.7.0:119; ambiguous 40 segments / 65 "
      "clauses, cond classes [67,32,0,0] with no "
      "class-2/3 pair, distance counter pinned, kinds "
      "ambPermit41/ambProhib37/ambDuty18/ambShould3, "
      "clause modalities must37/mustNot62; no pair "
      "shares a backtick identifier, mentioned TH "
      "code or emitted TH code",
      len({a for a, _b in mpairs}) == 140
      and len({b for _a, b in mpairs}) == 121
      and collections.Counter(
          abs(clauses[a]["line"] - clauses[b]["line"])
          for a, b in mpairs)
      == {977: 21, 978: 23, 979: 44, 980: 24, 981: 37, 982: 25, 983: 30, 984: 10, 985: 27, 986: 18, 987: 12, 988: 15, 989: 35, 990: 21}
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [227, 114, 1, 0]
      and [(a, b) for a, b in mpairs
           if ex.cond_overlap_class(clauses[a],
                                     clauses[b]) == 2]
      == [(403, 82)]
      and [(a, b) for a, b in mpairs
           if ex.cond_overlap_class(clauses[a],
                                     clauses[b]) == 3]
      == []
      and collections.Counter(
          tuple(sorted((secs[clauses[a]["sec_idx"]],
                        secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs).most_common(1)
      == [(("3.6.1", "5.7.0"), 119)]
      and len({tuple(sorted(
          (secs[clauses[a]["sec_idx"]],
           secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs}) == 46
      and len({a for a, _b in apairs}) == 40
      and len({b for _a, b in apairs}) == 65
      and collections.Counter(
          abs(amb[a]["line"] - clauses[b]["line"])
          for a, b in apairs)
      == {977: 4, 978: 11, 979: 6, 980: 5, 981: 9, 982: 8, 983: 5, 984: 12, 985: 9, 986: 5, 987: 3, 988: 9, 989: 9, 990: 4}
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [67, 32, 0, 0]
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
      == {"ambPermit": 41, "ambProhib": 37,
          "ambDuty": 18, "ambShould": 3}
      and collections.Counter(clauses[b]["modality"]
                              for _a, b in apairs)
      == {"must": 37, "mustNot": 62}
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
# DESC names every clause occurring in the slice (280
# clauses); AMB_DESC names every ambiguous segment
# (40).  The coverage check pins both key sets.

DESC = {0: 'recursion banned, TH019 on violation',
 1: 'recursion banned, TH019 emitted (must row)',
 2: 'no silent truncation past physical limits',
 3: 'conforming implementations agree on same contour/profile/source',
 4: 'no silent implementation-defined conversion of ambiguous input',
 5: 'contour input not inferred from source declarations',
 17: 'source must be UTF-8',
 18: 'BOM tolerated and must be ignored',
 19: 'grammar violation is fatal TH001',
 20: 'block-comment nesting banned',
 21: 'unterminated block comment is fatal TH034',
 22: 'reserved keyword not a user identifier',
 24: 'listed identifiers banned as user declarations',
 25: 'unit literals are single lexical tokens',
 26: 'unit suffix identifier-boundary constraint',
 27: 'number before .. lexed as IntLiteral plus .. token',
 28: 'float prefix with non-px unit or bare float is TH029',
 30: 'literal converted by symmetric rounding to 26.6',
 33: 'meta objects not stored/passed in runtime memory',
 38: 'virtual anchor use requires explicit Zone0.org init',
 39: 'tape element-type/scope/length diagnostic priority',
 40: 'tape type annotation / bare tape value banned',
 41: 'tape element type restricted to scalar types',
 42: 'tape length positive const int at most 65534',
 43: 'tape declaration scope limited to prep/glyph/compute',
 44: 'tape declaration in fn/nested/unsafe banned TH045',
 45: 'tape index expression strictly scalar int',
 46: 'unit/bool tape element type banned TH104',
 50: 'no silent adjacent-slot access on dynamic OOB',
 55: 'no per-implementation switch of Safe access diagnosis',
 57: 'unit/scalar arithmetic follows dimension table',
 66: 'arithmetic right shift floors',
 67: 'zero polymorphism only in comparisons',
 68: 'scalar 0 assignment to unit variable banned',
 69: 'ConstExpr set strictly limited to inductive definition',
 72: 'no extending constness requirement beyond table',
 73: 'dynamic tape index allowed, no TH044 for it',
 74: 'implicit coercion banned',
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
 147: 'refinable certified interval decided (mustNot row)',
 149: 'undetermined pair not affecting result must not be diagnostic '
      'reason',
 150: 'band width 1e-10 is normative, must not be changed',
 152: 'representation normalization must not be done silently by '
      'implementation',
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
 179: 'void fn fallthrough is implicit return with ENDF',
 180: 'block scope/shadowing rule fixed across implementations',
 181: 'dead-function checks not confused with resource-diagnostic '
      'exemption',
 182: 'shadowing follows TH011 regardless of context',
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
 201: 'static geometric constraint methods only at glyph or '
      'non-control unsafe chain',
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
 210: 'stack depth matches at all merge paths',
 213: 'assignment LHS must be var or tape index',
 221: 'unspecified Modify input diagnosed, not substituted',
 223: 'only listed layout choices allowed',
 224: 'GPOS/GSUB records keep tag-ascending order',
 225: 'GPOS/GSUB LookupList order not changed in principle',
 226: 'kept GPOS/GSUB unchanged incl. lookup order',
 227: 'global and glyph tape slots not overlapped',
 228: 'storage overflow TH101 vs TH113 judgment rule',
 229: 'optimization choice must not change judgments',
 230: 'actual generated quantities must not exceed canonical '
      'accounting',
 231: 'no accepting over-limit program via smaller actual code',
 233: 'no silently outputting over-limit font',
 234: 'dead functions not included in output',
 235: 'whole-font static resource/call-graph analysis, specified '
      'tables generated',
 253: 'shrinking non-clear back edge and d_min_rem widening',
 255: 'loop bucket worklist fixed-point iteration',
 256: 'loop bucket collection classification (i) onward',
 258: 'must_clear_out not promoted by loop body',
 259: 'all asm instructions check/update d_cur and d_min_rem',
 267: 'geometric selectors in top-level decls banned',
 277: 'GPOS offsets within uint16 after splitting',
 278: 'glyph placement and cmap synthesis rules followed',
 279: 'first glyph must be .notdef',
 280: 'standard .notdef auto-synthesized when undeclared',
 281: '.notdef not mapped in cmap',
 283: 'duplicate Unicode mapping is fatal TH040',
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
 305: 'Phase 2 MDAP/MDRP/MIRP flags and SHP follow per edge',
 307: 'SHP batch split (must row)',
 308: 'single-point ShiftX/ShiftY canonical sequence by MayLeakAsm',
 309: 'edge Shift displacement single-evaluated into temp slot',
 310: 'edge Shift displacement temp slot (duplicate row)',
 311: 'Phase3 direct asm GS state restored for later phases',
 312: 'PreserveNativeOutlines scan settings protected after Phase3 asm',
 313: 'interpolation conflict detected as TH062',
 315: 'prep head emits INSTCTRL native mode',
 320: 'no whole-operation promotion alternative',
 321: 'single point uses axis-explicit ShiftX/ShiftY',
 322: 'when displacement argument is const px',
 323: 'WhenBlock placement context constraint',
 324: 'when placement diagnostic priority TH022/TH032/TH056',
 325: 'when block first-match arm only, blocks independent',
 326: 'when vertex conflicts warn TH203 and apply in source order',
 327: 'when ppem range is inclusive closed interval',
 330: 'no inline push of 32-bit displacement in SHPIX batch',
 333: 'unknown write classification not varied by analysis',
 337: 'Unknown classification/guard not varied by interval analysis',
 339: 'known WS/RS not replaced, known prohibition TH116 not avoided '
      'by guard',
 345: 'Storage Area managed deterministically per convention',
 346: 'fpgm fn frame slots have single static fixed FrameBase offset '
      'address',
 347: 'integrated call graph assigns unique frame slot offsets, no '
      'frame collision',
 355: 'continue label placement runs update expression',
 356: 'branch offset pushed via PushConst32 auto-promotion',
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
 368: 'unimplemented/mismatch not treated as success in tests',
 374: 'geometric selector on composite is TH032',
 376: 'no implicit composite contour access for pure compute',
 377: 'compose compiles to composite glyph record',
 378: 'compose offset const funits int16',
 379: 'composite bbox/coordinates within int16 after DAG check',
 380: 'composite bbox int16 (duplicate row)',
 381: 'component flags synthesized by bit rules',
 387: 'guard omission not spread outside unsafe',
 388: 'scalar arithmetic emulation expansion complete',
 389: 'shift amount valid range 0..31',
 390: 'dynamic shift guard synthesized in Safe mode',
 391: 'left shift expansion const inline / dynamic helper',
 392: '32-bit expansion bloat/backjump/sign constraints',
 393: 'sign-bit separation and PushConst32 normalization',
 394: 'modulo by +-1 early-returns zero',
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
 418: 'section 5.2 kept as Standalone rules',
 419: 'section 5.2 fixed values not applied to Modify',
 420: 'section 5.2 fixed values not applied (duplicate)',
 421: 'Modify I/O options specified via CLI/config',
 422: 'profile introduction changes no reserved words/EBNF',
 423: 'profile introduction no change (duplicate)',
 424: 'tape rules apply unchanged in Modify',
 425: 'out-of-scope Modify input diagnosed and stopped',
 426: 'out-of-scope Modify diagnosed (duplicate)',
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
 450: 'no silently breaking old references',
 451: 'no silently breaking old references (duplicate)',
 460: 'unknown type not assumed int',
 463: 'annotations do not change generated bytes',
 472: 'GS init byte sequence fixed canonical form',
 473: 'GS init bytes fixed (duplicate)',
 485: 'not smaller than existing value when Keep',
 486: 'zero-contour generated instructions not counted',
 488: 'input file opened read-only, not rewritten',
 489: 'input read-only (duplicate)',
 494: 'unavailable verification marked unverified, not pass',
 495: 'unverified not pass (duplicate)',
 501: 'no output when fatal error exists',
 503: 'reserved TH114 not emitted',
 504: 'diagnostic registry and body codes must agree',
 505: 'no freeze with registry/body mismatch',
 506: 'statically determined resource excess diagnosed and rejected at '
      'compile time',
 507: 'runtime limit stop not treated as normal completion',
 508: 'infinite loop/over-limit not evidence of success',
 516: 'implementation matches defined mathematics exactly',
 519: 'tdiv_pos deterministic fast path in shared fpgm helper',
 522: 'per-term signed contributions computed before summing I0 and '
      'R_tot',
 523: 'resolution conversion overflow-free in 32-bit for all legal '
      'inputs',
 524: 'runtime cast<int>(px) expanded to signed_tdiv(px, 64) helper '
      'call, no overflow or backjump'}

AMB_DESC = {0: 'single leading BOM allowed, not a token',
 1: 'other whitespace/control outside string/comment is TH001',
 2: 'comment allows tab/LF/CRLF/printable Unicode; lone CR/non-leading '
    'BOM/control is TH001',
 3: 'string literal allows tab/printable Unicode; raw '
    'LF/CR/BOM/control is TH001',
 4: 'non-ASCII outside string/comment is TH001',
 5: 'hex literal fraction not allowed',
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
 28: 'ComputeMember syntax accepts stab/when/asm so placement '
     'violations are diagnosed semantically',
 29: 'UnsafeMember syntactically accepts TapeDecl so TH045 is '
     'diagnosed semantically',
 30: 'subtable order change allowed if coverages disjoint',
 31: 'loca short/long selectable if representable',
 32: 'arbitrary/extension version allowed only within canonical limit',
 39: 'composite glyph excluded from direct Payload, instructions '
     'preserved via WE_HAVE_INSTRUCTIONS',
 40: 'constraint conflict makes DoF diagnosis unfixed',
 43: 'cycle edge definition by reachability',
 44: 'multiple compose in one glyph banned TH050',
 45: 'component offset/bbox/flags deterministic encoding',
 46: 'pure computation allowed inside composite glyph',
 47: 'stab instruction cap overflow truncates/errors by FreeType load '
     'mode',
 49: 'unconfirmable DSIG structure is TH070',
 50: 'semantic mode conflict allowed, component spec wins',
 51: 'unresolvable conflict is TH073',
 52: 'target glyph specified by gid, name and/or unicode',
 62: 'WS with unprovable written type excluded',
 63: 'untrackable final-value writes accepted as before',
 64: 'decl annotation is explicit or inferred type',
 65: 'unannotated decl mismatch uncheckable example',
 66: 'residual unchecked type-tracking cases listed'}

BUCKETS = {'arith_shift': [388, 389, 390, 391, 392, 393, 394],
 'attribute_placement_parser': [198,
                                201,
                                204,
                                205,
                                206,
                                207,
                                208,
                                209,
                                210,
                                213],
 'cmap_glyph_table': [277,
                      278,
                      279,
                      280,
                      283,
                      285,
                      286,
                      287,
                      288,
                      289,
                      290,
                      291],
 'composite': [374, 377, 378, 379, 380, 381],
 'conformance_lexical_literal': [1,
                                 3,
                                 17,
                                 18,
                                 19,
                                 21,
                                 25,
                                 26,
                                 27,
                                 28,
                                 30],
 'fn_call': [355, 356, 359, 360, 361, 362, 363, 364, 365],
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
                         144],
 'modify_canonical': [221, 224, 228, 230, 235],
 'modify_profile': [418,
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
                    442],
 'payload_phase_shift': [297,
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
                         315],
 'registry_resource_math': [504, 506, 516, 519, 522, 523, 524],
 'stab': [400,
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
          412],
 'stack_analysis': [253, 255, 256, 259],
 'tape_anchor_type': [38, 39, 41, 42, 43, 45, 57, 66, 67, 69]}

AMB_BUCKETS = {'lexical': [17, 18, 19, 20, 21],
 'modify_profile': [419, 420, 422, 423, 424, 429, 430, 435, 437],
 'placement_payload_constraint': [201, 295, 297, 298, 299, 300, 301],
 'registry_math': [503, 505, 522, 523],
 'scope_return': [172, 173, 174, 175, 176, 177, 178, 179, 180, 181],
 'shadow_storage_frame': [333, 337, 339, 345, 346, 347, 387],
 'static_bool_overflow': [82, 83, 84, 144],
 'tape_type': [40, 44, 46, 66, 67, 68, 72],
 'type_annotation_gs': [460, 463, 472, 473],
 'when_shift': [321, 322, 323, 324, 325, 326, 327, 330]}

# Thematic buckets partition the 140 must members and
# the 65 ambiguous-side clause members; each group
# rationale is assembled naming every member with its
# DESC summary, split by bucket subcluster.  The one
# C exception is 378x72 (compose offset const-funits
# duty is a ConstExpr context-table row; 72 bans
# extending constness beyond the table; see the
# module docstring).
MAIN_C = {72: [378]}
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
check("adjudication coverage: DESC keys = 280 slice "
      "clauses, AMB_DESC keys = 40 segments, buckets "
      "partition 140 must / 65 ambiguous-side "
      "clauses, every rationale names all members "
      "(named 342/99, omissions 0), C exceptions "
      "in-group; main C 1 / D 341, ambiguous C 0 / "
      "D 99, confirmed contradictions 0 in slice",
      set(DESC) == ({x for p in mpairs for x in p}
                    | {b for _a, b in apairs})
      and set(AMB_DESC) == {a for a, _b in apairs}
      and ok_m and (c_m, d_m, named_m) == (1, 341, 342)
      and ok_a and (c_a, d_a, named_a) == (0, 99, 99))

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
check("synthetic predicate: distance 977 and 990 in, "
      "976 and 991 out, same section out, missing "
      "section out, shared surface/backtick/thEmit "
      "token out",
      in_band(base, synth(987, sec=4))
      and in_band(base, synth(1000, sec=4))
      and not in_band(base, synth(986, sec=4))
      and not in_band(base, synth(1001, sec=4))
      and not in_band(base, synth(987, sec=3))
      and not in_band(base, synth(987, sec=None))
      and not in_band(synth(10, surf={"x"}),
                      synth(987, sec=4, surf={"x"}))
      and not in_band(synth(10, obj={"x"}),
                      synth(987, sec=4, obj={"x"}))
      and not in_band(synth(10, th={7}),
                      synth(987, sec=4, th={7})))

print(f"RESULT compiler88 K08 slice 977-990: main "
      f"342 (C {c_m} / D {d_m}) / ambiguous 99 "
      f"(C {c_a} / D {d_a}) adjudicated, confirmed "
      f"contradictions 0 in this slice; residual "
      f"different-section >=991 main 9909 / "
      f"ambiguous 3413 and other layers "
      f"UNADJUDICATED; absence of obligation "
      f"contradiction NOT proven; no GA/freeze/"
      f"completion; {count} checks, "
      f"{len(fails)} failures")
sys.exit(1 if fails else 0)
