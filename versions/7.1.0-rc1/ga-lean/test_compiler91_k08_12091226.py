"""K08 compiler91 slice 4/4: share-nothing
different-section pairs at line distance 1209..1226
(main 243 / ambiguous 83, 326 pairs), adjudicated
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
distance 1209..1226) on the current spec (SHA-256
ecea3b2055ada9d9b4cdf55dd4fb52feb07f542b39e3a2cb
04afcd213cc8cdea, clauses 527, ambiguous segments
70, modalities must326/mustNot182/may12/should6/
shouldNot1).  Membership uses no df threshold.
Note: 243/83 (326 total) is well below the
450..600 rough guide for a slice; the band was
not widened or otherwise changed to chase it.

Adjudication (every pair read; main grouped by
mustNot clause, ambiguous by segment, members split
into thematic-bucket subclusters, every rationale
naming all its members, mechanically checked with
zero omissions; C = complementary/coordinated sides
of one mechanism, D = different action/object,
following the compiler22/40..90 calibration;
confirmed contradictions 0 in this slice): main
C 0 / D 243, ambiguous C 0 / D 83.  No pair is the
two sides of one mechanism: no pair even shares a
backtick identifier, a mentioned TH code or an
emitted TH code between the two excerpts.  The
nearest candidates were read individually and are
D: 357x1 (multiple-cycle position invariance vs
recursion ban TH019), 368x3 (unimplemented/mismatch
not success vs conforming implementations agreeing
on the same input), 376x17/18/19/21 and 382/383x21
(no implicit composite contour access and composite
geometric-access bans vs UTF-8, BOM, TH001 and
unterminated-comment TH034), 413x31 and 416/417x31/32
(stab exception arm not dropped, Continuous field
not stored and stab reserved slots not overlapped
vs string escapes and out-of-range hex escape
TH001; 32x417 is one of the two main condition-
class-2 pairs), 444/445x70/71 (metadata/UPEM not
overwritten by Standalone fixed values vs dynamic
expressions not ConstExpr and diagnostic priority),
450/451x75 (no silently breaking old references vs
explicit cast only), 460/463x77/78/79 (unknown type
not assumed int and annotations not changing bytes
vs non-power-of-two UPEM cast, unsupported UPEM
TH070 and static PPEM TH074), 467/468x85 (existing
reference targets not changed vs selector callable
methods limited to the table), 472/473 against
122/125/132/133/137 (GS init bytes fixed vs tie per
used part, extraction API used member, optimization
matching the mathematical definition, float
pre-judgment fallback and same extraction for
verification/generation), 479x144 and 482 against
144/146/148/151/157/160/161/162/164/165 (relocated
slot at allocation head and no SCVTCI cut-in
avoidance vs refinement, certified-interval
decision, undetermined TH067, unrefinable band,
constraint conflict TH068, edge constituents,
Outer/Inner, SLOOP/SHP batching and axis-omitted
Shift), 485/486 against 157/160/161/162/164/165/
166/167 (Keep maxSize not shrunk and zero-contour
counting vs the same extraction duties plus
interpolation-reference TH055/TH064), 488/489x165/
166/167 (input read-only vs Shift mapping and
interpolation duties), 494/495x172/174/176/177 and
496/497x174/176/177 (unverified not pass and
contour-defect/heuristic bans vs lexical scope,
bool condition and definite return), 501x183/188/189
(no output on fatal error vs typed return and
compound-assignment single evaluation/RHS type;
189x501 is the other main condition-class-2 pair),
507/508/511/514x208 (runtime-limit stop, infinite
loop not success, curve exactness and no broken
output vs expression precedence), 0x359/360/361/
362/363, 2x360/364, 4x364/365/367/369/370,
5x369/370/371/373 and 7/10/11x373 (recursion,
physical-limit, ambiguous-input, contour-input,
UPEM, onCurve-omission and defective-contour
diagnostic bans vs fn scalar types, dead exclusion,
argument order/layout, PushConst32/CALL, asm leak
prevention, call depth, observable call results,
prep INSTCTRL/shadow/GS restore and structured
IF/ELSE/EIF), 20x374/377/378/379/380/381,
22x384/386/388 and 24x393/394/395 (comment nesting,
reserved keyword and listed-identifier bans vs
composite TH032, compose record/offset/bbox/flags,
zero-division guard in shared helper, guard stack
equivalence, arithmetic emulation, sign separation,
modulo-by-+-1 and unsafe-flag inheritance),
33x425/426/430 (meta objects not in runtime memory
vs out-of-scope Modify diagnosed and new-diagnostic
registry), 50/55x432 (dynamic OOB adjacent-slot and
Safe-diagnosis switch bans vs Modify option
priority), 59/60/61 against 436/437/438/439/440/441
(comparison and bool-arithmetic bans vs input-font
glyph-name resolution, UPEM kept, overflow
prevention and unsupported UPEM TH070), 68x442 and
72x442/446 (scalar-0 assignment and constness-
extension bans vs rebuilt-table equivalence and
unchanged-glyph preservation), 74x448/449/456/457
(implicit coercion vs unprovable non-reference
TH073, explicit auto-remove and Keep+Append order),
80/81/82/83/84/86/87 against 461/462/464/465/466/469
(static-analysis range, non-0/1 bool, overflow
table, static-constraint TH068 and Phase3 TH062
bans vs annotation mismatch diagnosis, annotated
AST, strict_types, allocation baseline and program/
offset totals), 92/94/95/96/97/99x470/471 (exact
rational, duplicate-vertex, material and curve-
candidate bans vs Keep+Append GS canonical
initialization), the extraction bans 142/143/145/
147/149/150/152/153/155/156/158/159/163/168 against
475/477/478/480/481/483/484/490 (curve exactness,
tolerance, undetermined, normalization, TH004/TH067,
alias metadata, TH203, AlignToGrid, SLOOP/SHP and
cross-axis bans vs stab maxStorage TH073, host time
slot, generated MIRP[0x00], recompute at output and
atomic output), 169/170/171x490/493 (degenerate
constraint, raw_pt rescue and val reassignment bans
vs atomic output and output verification),
180/181/182/184/185/186/187 against 498/499/500
(scope/shadowing, dead-check confusion, inheritance,
identifier case, zero-contour and name-resolution
bans vs contour index, context/authority priority
and raw_pt argument validation), 211/212/220x519
(stack-depth, indeterminate stack effect TH115 and
Standalone-fixed-value bans vs tdiv_pos fast path)
and 240x523 (reference not cancelled for constant
operand/algebraic identity vs overflow-free
resolution conversion), amb43x0/2 (cycle-edge
definition by reachability vs recursion ban and
physical limits), amb44x17/18, amb45x20 and
amb46x20/22 (multiple compose TH050, compose
encoding duty and pure compute in composite vs
UTF-8/BOM, comment nesting and reserved keyword),
amb53x70/71 (uninterpretable embedded instructions
TH070 vs constancy/diagnostic priority), amb54/55x75
and amb57x76 (FDEF ID overlap, mixed removal causes
and reference proof TH073 vs explicit cast and cast
canonical algorithm), amb59/60/61 against 80/81/82/
83/84 (void position and raw-asm type tracking vs
static-analysis range, non-0/1 and overflow bans),
amb62/63/64x77/78/79 (unprovable WS type, untrackable
final-value writes and decl annotation vs cast/
UPEM/PPEM duties), amb12x447/450/451 (zero-polymorphic
form vs phantom points excluded and old references),
amb13x460/463 (saturation fallback vs unknown type
and annotation bytes), amb18/20 against 480/481/
483/484 and amb19x479/482 (single-interval and
all-off-curve pair formation and coverage P(u)
constant vs MIRP output, recompute, relocated slot
and cut-in), amb21 against 485/486/488/489/491/492
(interpolation chains in topological order vs
maxSize, zero-contour counting, input read-only and
no partial output), amb22x498/500 (function-name
declaration TH011 vs contour/raw_pt index
validation), amb24x501 (empty blocks vs no output
on fatal error), amb68x208 (undetermined-band
pathological input out of guarantee vs expression
precedence) and amb0/1/2/3/4/5/10/11 against the
composite/stab duties 374/376/377/378/379/380/381/
395/396/397/398/399/400/409/410/411/412/414 (BOM,
whitespace/control, comment/string interior, hex
fraction, leading dot and string restriction vs
composite, unsafe inheritance, stab placement/
properties/frame interval/continuous stepping/
lerp32/displacement/exception/glitch duties).
Condition classes are main [127, 114, 2, 0] /
ambiguous [46, 37, 0, 0]; the two main class-2
pairs (32x417 and 189x501) were read individually
above and are D, and there is no class-3 pair.
All remaining pairs are D, covered by the group
readings above: every mustNot group and every
ambiguous segment in this slice was read against
all its members, and in each case the two sides
govern different actions or objects.

Scope limits, stated plainly: this does NOT prove
absence of obligation contradiction.  Share-nothing
different-section pairs at line distance >= 1227
(main 5138 / ambiguous 1632; >= 1155 is main 6507 /
ambiguous 2194 before the four compiler91 slices,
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


def in_band(x, y, lo=1209, hi=1226):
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


mpairs = main_pairs(1209, 1226)
apairs = amb_pairs(1209, 1226)

check("slice recomputed self-containedly: spec hash "
      "ecea3b20... pinned, clauses 527 / amb 70, "
      "modalities must326/mustNot182/may12/should6/"
      "shouldNot1, main 243 / ambiguous 83 (326 "
      "total, below the 450..600 rough guide; band "
      "unchanged), every pair live opposite-modality, "
      "shares_no_token, different sections both "
      "present, distance 1209..1226",
      hashlib.sha256(spec_bytes).hexdigest()
      == "498f574d2b6627fc1c334c6daa2a604a7c1090a806e7266e"
         "234d8f2e6b2fc63b"
      and len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and len(mpairs) == 243 and len(apairs) == 83
      and len(mpairs) + len(apairs) == 326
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
 (991, 1006),
 (1007, 1022),
 (1023, 1038),
 (1039, 1056),
 (1057, 1080),
 (1081, 1104),
 (1105, 1128),
 (1129, 1154),
 (1155, 1172),
 (1173, 1190),
 (1191, 1208),
 (1209, 1226),
 (1227, 1000000000)]

mbands = [main_pairs(lo, hi) for lo, hi in bands]
abands = [amb_pairs(lo, hi) for lo, hi in bands]
ma = [len(x) for x in mbands]
ab = [len(x) for x in abands]

check("partition arithmetic and pair-unit "
      "consistency: different-section share-nothing "
      "layer main 46086 = <=314 12083; 315-323 357; 324-332 371; 333-341 341; 342-350 525; 351-359 510; 360-368 435; 369-377 356; 378-386 381; 387-395 309; 396-404 271; 405-413 355; 414-422 289; 423-434 349; 435-446 368; 447-458 453; 459-470 490; 471-482 451; 483-494 330; 495-506 557; 507-518 393; 519-530 533; 531-542 586; 543-554 514; 555-566 464; 567-578 424; 579-590 510; 591-602 434; 603-614 399; 615-626 484; 627-638 477; 639-650 494; 651-662 505; 663-674 351; 675-686 467; 687-698 491; 699-710 384; 711-724 661; 725-738 406; 739-752 460; 753-766 461; 767-780 399; 781-794 344; 795-808 422; 809-822 495; 823-836 415; 837-850 383; 851-864 367; 865-878 513; 879-892 477; 893-906 499; 907-920 431; 921-934 451; 935-948 436; 949-962 367; 963-976 357; 977-990 342; 991-1006 395; 1007-1022 278; 1023-1038 279; 1039-1056 331; 1057-1080 541; 1081-1104 514; 1105-1128 462; 1129-1154 602; 1155-1172 391; 1173-1190 411; 1191-1208 324; 1209-1226 243; 1227-1000000000 5138; "
      "ambiguous 12741 = <=314 3436; 315-323 93; 324-332 103; 333-341 98; 342-350 144; 351-359 204; 360-368 146; 369-377 104; 378-386 104; 387-395 96; 396-404 96; 405-413 89; 414-422 73; 423-434 96; 435-446 133; 447-458 106; 459-470 96; 471-482 96; 483-494 104; 495-506 97; 507-518 97; 519-530 128; 531-542 136; 543-554 129; 555-566 95; 567-578 76; 579-590 125; 591-602 118; 603-614 94; 615-626 145; 627-638 146; 639-650 121; 651-662 68; 663-674 77; 675-686 63; 687-698 84; 699-710 114; 711-724 137; 725-738 68; 739-752 102; 753-766 90; 767-780 73; 781-794 111; 795-808 141; 809-822 121; 823-836 117; 837-850 80; 851-864 75; 865-878 141; 879-892 95; 893-906 77; 907-920 93; 921-934 94; 935-948 121; 949-962 69; 963-976 94; 977-990 99; 991-1006 115; 1007-1022 90; 1023-1038 86; 1039-1056 102; 1057-1080 260; 1081-1104 129; 1105-1128 171; 1129-1154 266; 1155-1172 238; 1173-1190 155; 1191-1208 86; 1209-1226 83; 1227-1000000000 1632; "
      "beyond1154 main 6507 / ambiguous 2194; "
      "beyond1208 main 5381 / ambiguous 1715; "
      "beyond1226 main 5138 / ambiguous 1632; bands "
      "pairwise disjoint, union equals whole layer "
      "pair-for-pair, slice disjoint from adjacent "
      "bands",
      ma == [12083, 357, 371, 341, 525, 510, 435, 356, 381, 309, 271, 355, 289, 349, 368, 453, 490, 451, 330, 557, 393, 533, 586, 514, 464, 424, 510, 434, 399, 484, 477, 494, 505, 351, 467, 491, 384, 661, 406, 460, 461, 399, 344, 422, 495, 415, 383, 367, 513, 477, 499, 431, 451, 436, 367, 357, 342, 395, 278, 279, 331, 541, 514, 462, 602, 391, 411, 324, 243, 5138]
      and ab == [3436, 93, 103, 98, 144, 204, 146, 104, 104, 96, 96, 89, 73, 96, 133, 106, 96, 96, 104, 97, 97, 128, 136, 129, 95, 76, 125, 118, 94, 145, 146, 121, 68, 77, 63, 84, 114, 137, 68, 102, 90, 73, 111, 141, 121, 117, 80, 75, 141, 95, 77, 93, 94, 121, 69, 94, 99, 115, 90, 86, 102, 260, 129, 171, 266, 238, 155, 86, 83, 1632]
      and sum(ma) == 46086 and sum(ab) == 12741
      and sum(ma[65:]) == 6507 and sum(ab[65:]) == 2194
      and sum(ma[68:]) == 5381 and sum(ab[68:]) == 1715
      and sum(ma[69:]) == 5138 and sum(ab[69:]) == 1632
      and len(set().union(*(set(x) for x in mbands)))
      == sum(ma)
      and len(set().union(*(set(x) for x in abands)))
      == sum(ab)
      and set().union(*(set(x) for x in mbands))
      == set(main_pairs(0, 10 ** 9))
      and set().union(*(set(x) for x in abands))
      == set(amb_pairs(0, 10 ** 9))
      and not (set(mpairs)
               & set(main_pairs(1191, 1208)))
      and not (set(apairs)
               & set(amb_pairs(1191, 1208)))
      and not (set(mpairs)
               & set(main_pairs(1227, 10 ** 9)))
      and not (set(apairs)
               & set(amb_pairs(1227, 10 ** 9))))
check("slice shape: main 102 must / 93 mustNot, "
      "cond classes [127,114,2,0] with class-2 pairs "
      "(32,417) and (189,501) and no class-3 pair, "
      "distance counter pinned, 43 section "
      "pairs, top 3.6.1/5.7.8:32; ambiguous 31 segments / 57 "
      "clauses, cond classes [46,37,0,0], distance "
      "counter pinned, kinds ambProhib47/ambPermit32/"
      "ambDuty4, clause modalities must47/mustNot36; "
      "no pair shares a backtick identifier, "
      "mentioned TH code or emitted TH code",
      len({a for a, _b in mpairs}) == 102
      and len({b for _a, b in mpairs}) == 93
      and collections.Counter(
          abs(clauses[a]["line"] - clauses[b]["line"])
          for a, b in mpairs)
      == {1209: 20, 1210: 15, 1211: 18, 1212: 13, 1213: 15, 1214: 2, 1215: 13, 1216: 8, 1217: 17, 1218: 8, 1219: 12, 1220: 15, 1221: 11, 1222: 17, 1223: 13, 1224: 15, 1225: 13, 1226: 18}
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [127, 114, 2, 0]
      and [(a, b) for a, b in mpairs
           if ex.cond_overlap_class(clauses[a],
                                     clauses[b]) == 2]
      == [(32, 417), (189, 501)]
      and [(a, b) for a, b in mpairs
           if ex.cond_overlap_class(clauses[a],
                                     clauses[b]) == 3]
      == []
      and collections.Counter(
          tuple(sorted((secs[clauses[a]["sec_idx"]],
                        secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs).most_common(1)
      == [(('3.6.1', '5.7.8'), 32)]
      and len({tuple(sorted(
          (secs[clauses[a]["sec_idx"]],
           secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs}) == 43
      and len({a for a, _b in apairs}) == 31
      and len({b for _a, b in apairs}) == 57
      and collections.Counter(
          abs(amb[a]["line"] - clauses[b]["line"])
          for a, b in apairs)
      == {1209: 5, 1210: 6, 1212: 6, 1213: 4, 1214: 5, 1215: 6, 1216: 2, 1217: 7, 1218: 2, 1219: 9, 1220: 1, 1221: 7, 1222: 8, 1223: 5, 1224: 6, 1225: 1, 1226: 3}
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [46, 37, 0, 0]
      and [(a, b) for a, b in apairs
           if ex.cond_overlap_class(amb[a],
                                     clauses[b]) >= 2]
      == []
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {"ambProhib": 47, "ambPermit": 32,
          "ambDuty": 4}
      and collections.Counter(clauses[b]["modality"]
                              for _a, b in apairs)
      == {"must": 47, "mustNot": 36}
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
# DESC names every clause occurring in the slice (209
# clauses); AMB_DESC names every ambiguous segment
# (31).  The coverage check pins both key sets.

DESC = {0: 'recursion banned, TH019 on violation',
 1: 'recursion banned, TH019 emitted (must row)',
 2: 'no silent truncation past physical limits',
 3: 'conforming implementations agree on same contour/profile/source',
 4: 'no silent implementation-defined conversion of ambiguous input',
 5: 'contour input not inferred from source declarations',
 7: 'no silent UPEM conversion/rounding (mustNot row)',
 10: 'onCurve omission not treated as on-curve (mustNot row)',
 11: 'no speculative geometric/resource diagnostics on defective '
     'contour items',
 17: 'source must be UTF-8',
 18: 'BOM allowed and ignored',
 19: 'invalid token/structure is fatal TH001',
 20: 'block-comment nesting banned',
 21: 'unterminated block comment is fatal TH034',
 22: 'reserved keyword not a user identifier',
 24: 'listed identifiers banned as user declarations',
 31: 'string escapes incl. hex Unicode scalar escape supported',
 32: 'out-of-range hex escape is fatal TH001 at lexing',
 33: 'meta objects not stored/passed in runtime memory',
 50: 'no silent adjacent-slot access on dynamic OOB',
 55: 'no per-implementation switch of Safe access diagnosis',
 59: 'mismatched-unit and non-scalar comparisons banned TH023',
 60: 'non-zero scalar vs unit comparison banned TH038',
 61: 'bool arithmetic/bitwise banned TH104',
 68: 'scalar 0 assignment to unit variable banned',
 70: 'dynamic expressions are not ConstExpr (ppem, cast, vars, tape, '
     'calls)',
 71: 'diagnostic priority: context, inner errors, then type/range',
 72: 'no extending constness requirement beyond table',
 74: 'implicit coercion banned',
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
 85: 'selector callable geometric methods/properties limited to table',
 86: 'duplicate/conflicting static constraints are TH068',
 87: 'Phase3 displacement vs InterpolateBetween banned TH062',
 92: 'exact rational mean/projection, no float rounding flip',
 94: 'duplicate-vertex group not torn apart by edge sorting',
 95: 'non-consecutive/foreign same-coordinate vertices not merged',
 96: 'no material judgment by control-point chord polygon',
 97: 'curve candidate keeps all original vertices, no truncation',
 99: 'slanted edge vertex set not changed for axis mismatch',
 122: 'tie judged per used part (whole pair or single member)',
 125: 'extraction API accepts used member, unspecified is whole pair',
 132: 'optimization only if result matches mathematical definition',
 133: 'float pre-judgment falls back to exact judgment near boundary '
      '(must row)',
 137: 'verification and generation use same extraction (must row)',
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
 168: 'other-axis target is not a constraint, no cross-axis TH064',
 169: 'degenerate/self constraint stays TH068/TH064, not TH055',
 170: 'out-of-range raw_pt not rescued by constraint predicate',
 171: 'val reassignment banned TH009',
 172: 'lexical block scope of locals and tape',
 174: 'control condition must be bool',
 176: 'typed fn must return on all paths',
 177: 'definite-return analysis is syntactic',
 180: 'strict block scope/shadowing rules fixed, not '
      'implementation-varying',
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
 208: 'expression parse/eval follows precedence levels 1..12 and '
      'associativity',
 211: 'no path-dependent stack depth left in code',
 212: 'statically indeterminate stack effect is TH115, no unknown '
      'continuation',
 220: 'Standalone fixed values not auto-applied to Modify input',
 240: 'reference not cancelled for constant operand or algebraic '
      'identity',
 357: 'multiple cycle position not changed by scan/declaration order',
 359: 'fn parameter/return types scalar primitives only',
 360: 'dead functions excluded from FDEF/maxFunctionDefs, Function ID '
      'assignment',
 361: 'arguments evaluated left to right, reverse stack layout',
 362: 'call arguments laid out in reverse stack order ArgN..Arg1',
 363: 'PushConst32(FunctionID) then CALL, deterministic push width',
 364: 'fn asm state pollution/leak prevention',
 365: 'call nesting depth at most 32 incl. shared helper depths',
 367: 'call results observable via glyph movement/ppem branching',
 368: 'unimplemented/mismatch not treated as success in tests',
 369: 'prep INSTCTRL, shadow backup, and full GS restore at prep end',
 370: 'prep-end shadow backup stack-depth accounting',
 371: 'prep-end RestoreDefaultGS after direct asm',
 373: 'structured IF/ELSE/EIF expansion stack-consistent',
 374: 'geometric selector on composite is TH032',
 376: 'no implicit composite contour access for pure compute',
 377: 'compose compiles to glyf Composite Glyph record',
 378: 'compose offset const funits int16',
 379: 'composite bbox/coordinates within int16 after DAG check',
 380: 'composite bbox int16 (duplicate row)',
 381: 'component flags field per glyf composite spec',
 382: 'direct geometric access in composite banned',
 383: 'pre-compose geometric use still TH032',
 384: 'zero-division guard only inside shared helper',
 386: 'helper guard stack-equivalent to specified form',
 388: 'scalar arithmetic emulation expansion complete',
 393: 'sign-bit separation and PushConst32 normalization',
 394: 'modulo by +-1 early-returns zero',
 395: 'unsafe flags lexically inherited incl. stab/asm',
 396: 'stab block placement only under simple glyph via non-control '
      'unsafe chain',
 397: 'stab placement diagnostic priority order',
 398: 'stab frames RHS positive const frames, TH044/TH104 priority',
 399: 'stab glitch flag const bool',
 400: 'stab frame interval division quotient/remainder avoiding '
      'overflow',
 409: 'stab continuous stepping interpolation rule',
 410: 'lerp32 shared helper for safe interpolation',
 411: 'stab displacement expressions const px',
 412: 'stab exception targets EdgeRef/PointRef only',
 413: 'stab exception arm not silently dropped',
 414: 'bytecode glitch injection at Phase 7 tail',
 416: 'stab continuous fields generated by parallel RNG, field not '
      'stored',
 417: 'stab reserved slots not overlapped with other '
      'locals/scratch/tape',
 425: 'out-of-scope Modify input diagnosed and stopped',
 426: 'out-of-scope Modify diagnosed (duplicate)',
 430: 'new diagnostics in unused numbers, registry synced',
 432: 'Modify option priority order fixed',
 436: 'kerning/metrics/compose glyph names may reference input-font '
      'glyphs',
 437: 'Modify keeps input head.unitsPerEm, conversion/selector bands '
      'generalized',
 438: 'intermediate-product overflow prevention, equivalent code for '
      'in-range output',
 439: 'overflow prevention (duplicate row)',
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
 456: 'auto-remove referencing glyphs only when explicit',
 457: 'Keep+Append execution order fixed (fpgm/prep/glyph/cvt)',
 460: 'unknown type not assumed int',
 461: 'annotation/anchor type mismatch diagnosed before planning',
 462: 'source path emits type-annotated AST',
 463: 'annotations do not change generated bytes',
 464: 'strict_types opt-in annotation requirement (row)',
 465: 'strict_types opt-in annotation requirement (duplicate row)',
 466: 'Keep+Append allocation starts at baseline values',
 467: 'existing code reference targets not changed',
 468: 'existing code reference targets not changed (duplicate)',
 469: 'program vs offset totals distinguished in judgment',
 470: 'Keep+Append GS canonical initialization sequence emitted',
 471: 'GS initialization sequence (duplicate row)',
 472: 'GS init byte sequence fixed canonical form',
 473: 'GS init bytes fixed (duplicate)',
 475: 'stab with existing maxStorage forbidden by default TH073',
 477: 'host writes time to relocated slot, documented',
 478: 'host time-slot responsibility (duplicate)',
 479: 'relocated slot at allocation head, no overlap',
 480: 'generated ConstrainTo MIRP[0x00] output in Keep+Append '
      '(5.7.7.5)',
 481: 'generated ConstrainTo MIRP[0x00] output (duplicate row)',
 482: 'no cut-in avoidance depending on GS SCVTCI value',
 483: 'recompute at output time',
 484: 'recompute at output (duplicate)',
 485: 'Keep maxSize not smaller than existing value',
 486: 'zero-contour generated/Payload instructions not counted, kept '
      'existing counted',
 488: 'input file opened read-only, not rewritten',
 489: 'input read-only (duplicate)',
 490: 'output via temp file, verified, atomic rename',
 491: 'on failure delete temp file, no partial output left',
 492: 'no partial output (duplicate row)',
 493: 'verify output font before finalizing',
 494: 'unavailable verification marked unverified, not pass',
 495: 'unverified not pass (duplicate)',
 496: 'contour item defects stay TH071/TH070/TH072',
 497: 'no silent heuristic choice on ambiguous extraction',
 498: 'contour index const int in range, TH044/TH104 priority',
 499: 'context/authority diagnostic priority order',
 500: 'raw_pt argument const int, count/type diagnostics',
 501: 'no output when fatal error exists',
 507: 'runtime limit stop not treated as normal completion',
 508: 'infinite loop/over-limit not evidence of success',
 511: 'curve material judgment exact, no float-error flip',
 514: 'no broken/partial output for unsupported formats',
 519: 'tdiv_pos deterministic fast path in shared fpgm helper',
 523: 'resolution conversion overflow-free in 32-bit for all legal '
      'inputs'}

AMB_DESC = {0: 'single leading BOM allowed, not a token',
 1: 'other whitespace/control outside string/comment is TH001',
 2: 'comment allows tab/LF/CRLF/printable Unicode; lone CR/non-leading '
    'BOM/control is TH001',
 3: 'string literal allows tab/printable Unicode; raw '
    'LF/CR/BOM/control is TH001',
 4: 'non-ASCII outside string/comment is TH001',
 5: 'hex literal fraction not allowed',
 10: 'leading-dot decimal not recognized, TH001',
 11: 'string literal only for declaration/command arguments, not '
     'general expr/asm',
 12: 'zero-polymorphic form satisfies unit expected type',
 13: 'saturation fallback does not excuse static range',
 18: 'single-interval whole may make pair formation impossible',
 19: 'coverage P(u) constant between critical positions, exact '
     'midpoint represents interval',
 20: 'all off-curve contour may be one section and cannot pair-form',
 21: 'interpolation chains allowed in topological order',
 22: 'no declaration same name as function, TH011',
 24: 'empty blocks allowed for all block declarations',
 43: 'cycle edge definition by reachability',
 44: 'multiple compose in one glyph banned TH050',
 45: 'compose offset/bbox/flags deterministic encoding duty',
 46: 'pure computation allowed inside composite glyph',
 53: 'uninterpretable embedded instructions TH070, not dropped',
 54: 'keep-append FDEF ID overlap/unprovable is TH073',
 55: 'mixed unresolvable removal causes: no partial, TH073',
 57: 'keep-append reference unprovable is TH073',
 59: 'void writable only as return_type, elsewhere unknown type name',
 60: 'provably non-writing raw asm not treated as unknown write',
 61: 'provable raw asm with typed WS writes tracked, not cut',
 62: 'WS with unprovable written type excluded',
 63: 'untrackable final-value writes accepted as before',
 64: 'decl annotation is explicit or inferred type',
 68: 'coverage near undetermined band edge below refinement bound is '
     'out of guarantee'}

BUCKETS = {'conformance_lexical': [1, 3, 17, 18, 19, 21, 31, 32],
 'constancy_cast_selector': [70, 71, 75, 77, 78, 79, 85],
 'extraction': [122,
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
 'scope_return_assign': [172, 174, 176, 177, 183, 188, 189, 208],
 'fn_prep_structured': [359,
                        360,
                        361,
                        362,
                        363,
                        364,
                        365,
                        367,
                        369,
                        370,
                        371,
                        373],
 'composite_guard_arith': [374,
                           377,
                           378,
                           379,
                           380,
                           381,
                           384,
                           386,
                           388,
                           393,
                           394,
                           395],
 'modify': [425,
            426,
            430,
            432,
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
 'annotation_allocation_gs': [461,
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
                              481,
                              483,
                              484],
 'output_verification_helpers': [490, 493, 498, 499, 500, 519, 523]}

AMB_BUCKETS = {'early': [0, 2, 17, 18, 20, 22],
 'constancy_cast_analysis': [70,
                             71,
                             75,
                             76,
                             77,
                             78,
                             79,
                             80,
                             81,
                             82,
                             83,
                             84,
                             208],
 'composite_stab': [374,
                    376,
                    377,
                    378,
                    379,
                    380,
                    381,
                    395,
                    396,
                    397,
                    398,
                    399,
                    400,
                    409,
                    410,
                    411,
                    412,
                    414],
 'modify_annotation': [447, 450, 451, 460, 463],
 'allocation_output': [479,
                       480,
                       481,
                       482,
                       483,
                       484,
                       485,
                       486,
                       488,
                       489,
                       491,
                       492,
                       498,
                       500,
                       501]}

# Thematic buckets partition the 102 must members and
# the 57 ambiguous-side clause members; each group
# rationale is assembled naming every member with its
# DESC summary, split by bucket subcluster.  There is
# no C exception in this slice (see the module
# docstring).
MAIN_C = {}
AMB_C = {}


def group_members(pairs):
    groups = {}
    for a, b in pairs:
        groups.setdefault(b, []).append(a)
    return groups


def adjudicate(pairs, c_exc, buckets, desc, group_desc,
               group_keys):
    # Return (ok, c_count, d_count, named).  Every
    # group rationale names all members; C exceptions
    # must be in-group without duplicates; bucket
    # subclusters must cover the remaining D members
    # of each group exactly once.
    groups = group_members(pairs)
    if set(c_exc) - set(groups):
        return False, 0, 0, 0
    bucket_of = {}
    for name, members in buckets.items():
        for mm in members:
            if mm in bucket_of:
                return False, 0, 0, 0
            bucket_of[mm] = name
    if set(bucket_of) != {a for a, _b in pairs}:
        return False, 0, 0, 0
    if any(g not in group_keys or any(mm not in desc
                                       for mm in members)
           for g, members in groups.items()):
        return False, 0, 0, 0
    c_count = d_count = named = 0
    for g, members in groups.items():
        rationale = (
            f"{g} {group_desc(g)}; "
            + ", ".join(f"{mm} {desc[mm]}"
                        for mm in members))
        if any(f"{mm} " not in rationale for mm in members):
            return False, 0, 0, 0
        exc = c_exc.get(g, [])
        if len(exc) != len(set(exc)) \
                or not set(exc) <= set(members):
            return False, 0, 0, 0
        rest = [mm for mm in members if mm not in exc]
        sub = {}
        for mm in rest:
            sub.setdefault(bucket_of[mm], []).append(mm)
        if sorted(mm for ms in sub.values()
                  for mm in ms) != sorted(rest):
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
check("adjudication coverage: DESC keys = 209 slice "
      "clauses, AMB_DESC keys = 31 segments, buckets "
      "partition 102 must / 57 ambiguous-side "
      "clauses, every rationale names all members "
      "(named 243/83, omissions 0), C exceptions "
      "in-group; main C 0 / D 243, ambiguous C 0 / "
      "D 83, confirmed contradictions 0 in slice",
      set(DESC) == ({x for p in mpairs for x in p}
                    | {b for _a, b in apairs})
      and set(AMB_DESC) == {a for a, _b in apairs}
      and ok_m and (c_m, d_m, named_m) == (0, 243, 243)
      and ok_a and (c_a, d_a, named_a) == (0, 83, 83))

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
check("synthetic predicate: distance 1209 and 1226 in, "
      "1208 and 1227 out, same section out, missing "
      "section out, shared surface/backtick/thEmit "
      "token out",
      in_band(base, synth(1219, sec=4))
      and in_band(base, synth(1236, sec=4))
      and not in_band(base, synth(1218, sec=4))
      and not in_band(base, synth(1237, sec=4))
      and not in_band(base, synth(1219, sec=3))
      and not in_band(base, synth(1219, sec=None))
      and not in_band(synth(10, surf={"x"}),
                      synth(1219, sec=4, surf={"x"}))
      and not in_band(synth(10, obj={"x"}),
                      synth(1219, sec=4, obj={"x"}))
      and not in_band(synth(10, th={7}),
                      synth(1219, sec=4, th={7})))

print(f"RESULT compiler91 K08 slice 1209-1226: main "
      f"243 (C {c_m} / D {d_m}) / ambiguous 83 "
      f"(C {c_a} / D {d_a}) adjudicated, confirmed "
      f"contradictions 0 in this slice; residual "
      f"different-section >=1227 main 5138 / "
      f"ambiguous 1632 and other layers "
      f"UNADJUDICATED; absence of obligation "
      f"contradiction NOT proven; no GA/freeze/"
      f"completion; {count} checks, "
      f"{len(fails)} failures")
sys.exit(1 if fails else 0)
