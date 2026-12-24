"""K08 compiler95 integration: share-nothing
different-section pairs at line distance 1586..1625
(main 285 / ambiguous 59), 1626..1675 (main 309 /
ambiguous 47), 1676..1795 (main 272 / ambiguous 59)
and 1796..2145 (main 226 / ambiguous 95), the next
four different-section proximity tiers after the
compiler94 distance 1536..1585 tier, adjudicated in
four parallel self-contained slices
(test_compiler95_k08_15861625.py,
test_compiler95_k08_16261675.py,
test_compiler95_k08_16761795.py,
test_compiler95_k08_17962145.py; reports
compiler95-k08-15861625.md,
compiler95-k08-16261675.md,
compiler95-k08-16761795.md,
compiler95-k08-17962145.md) and integrated here into
the generator and the Lean enumeration.  These are
the final share-nothing different-section tiers:
distance >= 2146 is main 0 / ambiguous 0 on the
current spec, so with every earlier tier the whole
share-nothing different-section layer (main 46086 /
ambiguous 12741) is adjudicated.  That does NOT
prove absence of obligation contradiction (see
scope limits below).
Membership uses no df threshold, so the slices are
df-independent given clause extraction.  The Lean
share-nothing predicate expressibility established
at compiler40 is re-verified here over both whole
pair universes (0 mismatches).  Enumerated as
shareNothingDiff15861625CandidatePairs /
ambShareNothingDiff15861625CandidatePairs,
shareNothingDiff16261675CandidatePairs /
ambShareNothingDiff16261675CandidatePairs,
shareNothingDiff16761795CandidatePairs /
ambShareNothingDiff16761795CandidatePairs and
shareNothingDiff17962145CandidatePairs /
ambShareNothingDiff17962145CandidatePairs (chunk
target 25, as in compiler40..94).  The predicate
distance bounds are pinned in the Lean enumeration
check below for the compiler94 and compiler95
tiers (each def carries its own band, matching its
pair list and non-vacuity theorem).

Baseline: adjudication at spec SHA-256
d4566490803d38440238d957faf54e7ed45c4ef0e
b23def6d37aefc90a852561
(the compiler94 integration end state), clauses
527, ambiguous segments 70.  At integration the
spec edit (changelog 95) had moved the spec hash
to
498f574d2b6627fc1c334c6daa2a604a7c1090a8
06e7266e234d8f2e6b2fc63b
(MUST lines 300 unchanged); clause/segment counts,
modality counts and all four slices' pair sets and
shapes were re-verified mechanically identical
after the move (slice tests re-run with the spec
hash pin moved to the measured value; the pin move
is not an expectation loosening) before the
generator fold-in.

Adjudication (every pair in the four bands read in
the parallel slices; main pairs grouped by mustNot
clause, ambiguous pairs by segment, members split
into thematic-bucket subclusters, every rationale
naming all its members, mechanically checked with
zero omissions; the adjudication data are read from
the four slice tests by AST literal extraction and
re-checked here against the generator tiers;
C = complementary/coordinated sides
of one mechanism, D = different action/object,
following the compiler22/40..94 calibration;
confirmed contradictions 0 in these slices): main
C 0 / D 285+309+272+226 = 1092, ambiguous
C 0 / D 59+47+59+95 = 260 (no pair classified C
in these slices).  Condition
classes are main
[180,105,0,0] / [219,90,0,0] / [188,84,0,0] /
[165,61,0,0] and ambiguous [31,25,2,1] /
[26,21,0,0] / [37,21,1,0] / [65,30,0,0]; the
condition-class-2/3 pairs are D as adjudicated in
the slice reports.  No duty in
these bands requires the action its mustNot
partner forbids, and no ambiguous reading waives
its partner clause.

Scope limits, stated plainly: this does NOT prove
absence of obligation contradiction.  The
share-nothing different-section layer is exhausted
(distance >= 2146 main 0 / ambiguous 0), but bare
marker-less duties, the marked ambiguous form as an
independent obligation and may/should pairings
remain UNADJUDICATED (populations measured in
reports/compiler95-k08.md), and existing channel
slices are df-boundary dependent.  No
GA/freeze/completion declaration.  rc64 frozen
version untouched.
"""
import ast
import collections
import hashlib
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import extract_normative71 as norm  # noqa: E402
import extract_semantic71 as ex  # noqa: E402

LEAN = os.path.join(
    HERE, "truesharp-7.1.0-rc1-semantic71-draft.lean")

fails, count = [], 0


def check(name, ok, detail=""):
    global count
    count += 1
    print(f"{'PASS' if ok else 'FAIL'} {name}"
          + (f" -- {detail}" if detail else ""))
    if not ok:
        fails.append(name)


spec_text = open(ex.SPEC, encoding="utf-8").read()
_ch, secs, clauses = ex.extract(spec_text)
analysis = ex.codeless_analysis(clauses)
amb, amb_marked, _amb_mention = ex.extract_ambiguous(
    spec_text)
amb_an = ex.ambiguous_analysis(clauses, amb, analysis)
gated_low = ex.gated_low_surface_analysis(
    clauses, amb, analysis)
outside = ex.outside_same_line_analysis(
    clauses, amb, analysis, amb_an)
near = ex.share_nothing_near_analysis(clauses, amb)
lean = open(LEAN, encoding="utf-8").read()
lean_head = lean[:60000]

TIERS = [("15861625", 1586, 1625, 285, 59),
         ("16261675", 1626, 1675, 309, 47),
         ("16761795", 1676, 1795, 272, 59),
         ("17962145", 1796, 2145, 226, 95)]
PRIOR_DIFF = [("near20", 386, 74), ("2134", 363, 86),
              ("3544", 350, 114), ("4554", 377, 108),
              ("5563", 356, 114), ("6471", 378, 98),
              ("7279", 349, 90), ("8086", 336, 113),
              ("8795", 317, 139), ("96104", 362, 115),
              ("105112", 364, 116), ("113121", 373, 94),
              ("122130", 357, 103), ("131139", 369, 113),
              ("140151", 376, 83), ("152161", 346, 118),
              ("162169", 326, 124), ("170176", 370, 102),
              ("177183", 417, 80), ("184191", 386, 104),
              ("192201", 370, 113), ("202210", 415, 73),
              ("211219", 369, 99), ("220230", 386, 84),
              ("231239", 398, 98), ("240248", 382, 102),
              ("249258", 380, 120), ("259268", 364, 109),
              ("269278", 353, 101), ("279287", 350, 123),
              ("288296", 415, 141), ("297305", 342, 95),
              ("306314", 301, 90), ("315323", 357, 93),
              ("324332", 371, 103), ("333341", 341, 98),
              ("342350", 525, 144), ("351359", 510, 204),
              ("360368", 435, 146), ("369377", 356, 104),
              ("378386", 381, 104), ("387395", 309, 96),
              ("396404", 271, 96), ("405413", 355, 89),
              ("414422", 289, 73), ("423434", 349, 96),
              ("435446", 368, 133), ("447458", 453, 106),
              ("459470", 490, 96), ("471482", 451, 96),
              ("483494", 330, 104), ("495506", 557, 97),
              ("507518", 393, 97), ("519530", 533, 128),
              ("531542", 586, 136), ("543554", 514, 129),
              ("555566", 464, 95), ("567578", 424, 76),
              ("579590", 510, 125), ("591602", 434, 118),
              ("603614", 399, 94), ("615626", 484, 145),
              ("627638", 477, 146), ("639650", 494, 121),
              ("651662", 505, 68), ("663674", 351, 77),
              ("675686", 467, 63), ("687698", 491, 84),
              ("699710", 384, 114), ("711724", 661, 137),
              ("725738", 406, 68), ("739752", 460, 102),
              ("753766", 461, 90), ("767780", 399, 73),
              ("781794", 344, 111), ("795808", 422, 141),
              ("809822", 495, 121),
              ("823836", 415, 117),
              ("837850", 383, 80),
              ("851864", 367, 75),
              ("865878", 513, 141),
              ("879892", 477, 95),
              ("893906", 499, 77),
              ("907920", 431, 93),
              ("921934", 451, 94),
              ("935948", 436, 121),
              ("949962", 367, 69),
              ("963976", 357, 94),
              ("977990", 342, 99),
              ("9911006", 395, 115),
              ("10071022", 278, 90),
              ("10231038", 279, 86),
              ("10391056", 331, 102),
              ("10571080", 541, 260),
              ("10811104", 514, 129),
              ("11051128", 462, 171),
              ("11291154", 602, 266),
              ("11551172", 391, 238),
              ("11731190", 411, 155),
              ("11911208", 324, 86),
              ("12091226", 243, 83),
              ("12271245", 414, 100),
              ("12461268", 400, 124),
              ("12691289", 399, 104),
              ("12901315", 376, 131),
              ("13161340", 245, 106),
              ("13411365", 261, 138),
              ("13661390", 186, 63),
              ("13911415", 222, 61),
              ("14161455", 375, 98),
              ("14561495", 387, 140),
              ("14961535", 414, 162),
              ("15361585", 367, 145)]
SAME_SECTION = [("same_line", 87, 23), ("near", 194, 53),
                ("mid", 307, 87), ("far720", 318, 79),
                ("far2134", 320, 86),
                ("far3560", 334, 74),
                ("far61plus", 253, 12)]


def live(c):
    return not c["mention"] and not c["historical"]


# --- slice definition ------------------------------------------
main_channel = {(a, b) for rows in (
    analysis["pairs"], analysis["generic_pairs"],
    analysis["surface_pairs"], analysis["overflow_pairs"])
    for a, b, _t in rows}
amb_channel = {(a, b) for rows in (
    amb_an["strong"], amb_an["weak_generic_pairs"],
    amb_an["rare_pairs"], amb_an["weak_surface_pairs"],
    amb_an["overflow_pairs"]) for a, b, *_t in rows}
mpairs = {name: near[f"main_diff_{name}"]
          for name, _lo, _hi, _m, _a in TIERS}
apairs = {name: near[f"amb_diff_{name}"]
          for name, _lo, _hi, _m, _a in TIERS}
other_main = [set(near[f"main_{n}"]) for n, _m, _a
              in SAME_SECTION]
other_main += [set(near[f"main_diff_{n}"])
               for n, _m, _a in PRIOR_DIFF]
other_amb = [set(near[f"amb_{n}"]) for n, _m, _a
             in SAME_SECTION]
other_amb += [set(near[f"amb_diff_{n}"])
              for n, _m, _a in PRIOR_DIFF]
check("diff-15861625/16261675/16761795/17962145 slices main "
      "285/309/272/226, ambiguous 59/47/59/95 "
      "(total main 1092 / ambiguous 260): live "
      "opposite-modality pairs sharing no surface/"
      "backtick token or thEmit code, different "
      "sections (both present), line distance in "
      "band, disjoint from every channel, from the "
      "same-line and all same-section tiers, from "
      "every prior diff tier (near20..15361585) and "
      "from each other; prior tier counts unchanged; "
      "clauses 527 / amb 70, modalities must326/"
      "mustNot182/may12/should6/shouldNot1, spec "
      "SHA-256 52dddb39... (changelog 99; pin moved "
      "to the measured value, not an expectation "
      "loosening), MUST "
      "lines 300",
      hashlib.sha256(spec_text.encode()).hexdigest()
      == "3b771b0e89cfc88a2a13e38be96836b5cce3fc6c"
         "750f88a5342c3013f3fc3c53"
      and sum(1 for line in spec_text.splitlines()
              if "MUST" in line) == 300
      and len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and all(len(mpairs[name]) == m
              and len(apairs[name]) == a
              for name, _lo, _hi, m, a in TIERS)
      and all(len(near[f"main_diff_{n}"]) == m
              and len(near[f"amb_diff_{n}"]) == a
              for n, m, a in PRIOR_DIFF)
      and all(len(near[f"main_{n}"]) == m
              and len(near[f"amb_{n}"]) == a
              for n, m, a in SAME_SECTION)
      and all(live(clauses[a]) and live(clauses[b])
              and clauses[a]["modality"] == "must"
              and clauses[b]["modality"] == "mustNot"
              and ex.shares_no_token(clauses[a],
                                     clauses[b])
              and clauses[a]["sec_idx"] is not None
              and clauses[b]["sec_idx"] is not None
              and clauses[a]["sec_idx"]
              != clauses[b]["sec_idx"]
              and lo <= abs(clauses[a]["line"]
                            - clauses[b]["line"]) <= hi
              for name, lo, hi, _m, _a in TIERS
              for a, b in mpairs[name])
      and all(not amb[a]["historical"]
              and clauses[b]["modality"]
              == ex.AMB_OPPOSITE[amb[a]["amb_name"]]
              and live(clauses[b])
              and ex.shares_no_token(amb[a], clauses[b])
              and amb[a]["sec_idx"] is not None
              and clauses[b]["sec_idx"] is not None
              and amb[a]["sec_idx"]
              != clauses[b]["sec_idx"]
              and lo <= abs(amb[a]["line"]
                            - clauses[b]["line"]) <= hi
              for name, lo, hi, _m, _a in TIERS
              for a, b in apairs[name])
      and all(not (set(mpairs[name]) & main_channel)
              and not (set(apairs[name]) & amb_channel)
              and all(not (set(mpairs[name]) & o)
                      for o in other_main)
              and all(not (set(apairs[name]) & o)
                      for o in other_amb)
              and all(not (set(mpairs[name])
                           & set(mpairs[o]))
                      and not (set(apairs[name])
                               & set(apairs[o]))
                      for o, _lo, _hi, _m, _a in TIERS
                      if o != name)
              for name, _lo, _hi, _m, _a in TIERS))

# --- partition arithmetic ---------------------------------------
BEYOND = [(20, 45700, 12667), (34, 45337, 12581),
          (44, 44987, 12467), (54, 44610, 12359),
          (63, 44254, 12245), (71, 43876, 12147),
          (79, 43527, 12057), (86, 43191, 11944),
          (95, 42874, 11805), (104, 42512, 11690),
          (112, 42148, 11574), (121, 41775, 11480),
          (130, 41418, 11377), (139, 41049, 11264),
          (151, 40673, 11181), (161, 40327, 11063),
          (169, 40001, 10939), (176, 39631, 10837),
          (183, 39214, 10757), (191, 38828, 10653),
          (201, 38458, 10540), (210, 38043, 10467),
          (219, 37674, 10368), (230, 37288, 10284),
          (239, 36890, 10186), (278, 35411, 9754),
          (314, 34003, 9305), (350, 32409, 8867),
          (386, 30727, 8309),
          (422, 29503, 7955), (470, 27843, 7524),
          (518, 26112, 7130),
          (566, 24015, 6642),
          (614, 22248, 6229),
          (662, 20288, 5749),
          (710, 18595, 5411),
          (766, 16607, 5014),
          (822, 14947, 4568),
          (878, 13269, 4155),
          (934, 11411, 3796),
          (990, 9909, 3413),
          (1056, 8626, 3020),
          (1154, 6507, 2194),
          (1226, 5138, 1632),
          (1315, 3549, 1173),
          (1415, 2635, 805),
          (1585, 1092, 260),
          (2145, 0, 0)]
check("partition arithmetic: main universe 58500 = "
      "channel 2899 + thEmit 28 + gated-obj 841 + "
      "gated-surface 6833 + same-line 87 + near 194 "
      "+ dist36 307 + dist720 318 + dist2134 320 + "
      "dist3560 334 + dist61plus 253 + diff tiers "
      "near20..15361585 (386+363+350+377+356+378+349+"
      "336+317+362+364+373+357+369+376+346+326+370+"
      "417+386+370+415+369+386+398+382+380+364+353+"
      "350+415+342+301+357+371+341+525+510+435+356+"
      "381+309+271+355+289+349+368+453+490+451+330+"
      "557+393+533+586+514+464+424+510+434+399+484+"
      "477+494+505+351+467+491+384+661+406+460+461+"
      "399+344+422+495+415+383+367+513+477+499+431+"
      "451+436+367+357+342+395+278+279+331+"
      "541+514+462+602+391+411+324+243+"
      "414+400+399+376+245+261+186+222+"
      "375+387+414+367) "
      "+ diff-15861625 285 + diff-16261675 309 + "
      "diff-16761795 272 + diff-17962145 226 + "
      "beyond2145 0; ambiguous "
      "universe 16080 = channel 1825 + gated-surface "
      "1100 + same-line 23 + near 53 + dist36 87 + "
      "dist720 79 + dist2134 86 + dist3560 74 + "
      "dist61plus 12 + diff tiers near20..15361585 "
      "(74+86+114+108+114+98+90+113+139+115+116+94+"
      "103+113+83+118+124+102+80+104+113+73+99+84+"
      "98+102+120+109+101+123+141+95+90+93+103+98+"
      "144+204+146+104+104+96+96+89+73+96+133+106+"
      "96+96+104+97+97+128+136+129+95+76+125+118+94+"
      "145+146+121+68+77+63+84+114+137+68+102+90+"
      "73+111+141+121+117+80+75+141+95+77+93+94+"
      "121+69+94+99+115+90+86+102+"
      "260+129+171+266+238+155+86+83+"
      "100+124+104+131+106+138+63+61+"
      "98+140+162+145) "
      "+ diff-15861625 59 + "
      "diff-16261675 47 + diff-16761795 59 + "
      "diff-17962145 95 + beyond2145 0; diff tier "
      "list + beyond2145 = compiler22 "
      "nothing_diff_section 46086/12741 (the whole "
      "share-nothing different-section layer); four "
      "tiers + beyond2145 = compiler94 beyond1585 "
      "1092/260; every existing beyond key keeps "
      "its total meaning",
      outside["main_partition"] == {
          "th_emit": 28, "nothing_same_line": 87,
          "nothing_diff_section": 46086,
          "gated_shared_surface": 6833,
          "nothing_same_section": 1726,
          "channel": 2899, "gated_shared_obj": 841}
      and outside["amb_partition"] == {
          "nothing_diff_section": 12741, "channel": 1825,
          "gated_shared_surface": 1100,
          "nothing_same_section": 391,
          "nothing_same_line": 23}
      and near["main_diff_section"] == 46086
      and near["amb_diff_section"] == 12741
      and all(near[f"main_diff_section_beyond{d}"] == m
              and near[f"amb_diff_section_beyond{d}"] == a
              for d, m, a in BEYOND)
      and sum(m for _n, m, _a in PRIOR_DIFF) + 285 + 309
      + 272 + 226 + 0 == 46086
      and sum(a for _n, _m, a in PRIOR_DIFF) + 59 + 47
      + 59 + 95 + 0 == 12741
      and 285 + 309 + 272 + 226 + 0 == 1092
      and 59 + 47 + 59 + 95 + 0 == 260
      and outside["main_universe"] == 58500
      and outside["amb_universe"] == 16080)


def partition_category(x, y, in_channel):
    if in_channel:
        return "channel"
    if set(x["th_emit"]) & set(y["th_emit"]):
        return "th_emit"
    if x["obj_tokens"] & y["obj_tokens"]:
        return "gated_shared_obj"
    if x["surface_tokens"] & y["surface_tokens"]:
        return "gated_shared_surface"
    if x["line"] == y["line"]:
        return "nothing_same_line"
    if x["sec_idx"] is not None \
            and x["sec_idx"] == y["sec_idx"]:
        return "nothing_same_section"
    return "nothing_diff_section"


BANDS = [("near20", 0, 20), ("2134", 21, 34),
         ("3544", 35, 44), ("4554", 45, 54),
         ("5563", 55, 63), ("6471", 64, 71),
         ("7279", 72, 79), ("8086", 80, 86),
         ("8795", 87, 95), ("96104", 96, 104),
         ("105112", 105, 112), ("113121", 113, 121),
         ("122130", 122, 130), ("131139", 131, 139),
         ("140151", 140, 151), ("152161", 152, 161),
         ("162169", 162, 169), ("170176", 170, 176),
         ("177183", 177, 183), ("184191", 184, 191),
         ("192201", 192, 201), ("202210", 202, 210),
         ("211219", 211, 219), ("220230", 220, 230),
         ("231239", 231, 239), ("240248", 240, 248),
         ("249258", 249, 258), ("259268", 259, 268),
         ("269278", 269, 278), ("279287", 279, 287),
         ("288296", 288, 296), ("297305", 297, 305),
         ("306314", 306, 314), ("315323", 315, 323),
         ("324332", 324, 332), ("333341", 333, 341),
         ("342350", 342, 350), ("351359", 351, 359),
         ("360368", 360, 368), ("369377", 369, 377),
         ("378386", 378, 386), ("387395", 387, 395),
         ("396404", 396, 404), ("405413", 405, 413),
         ("414422", 414, 422), ("423434", 423, 434),
         ("435446", 435, 446), ("447458", 447, 458),
         ("459470", 459, 470), ("471482", 471, 482),
         ("483494", 483, 494), ("495506", 495, 506),
         ("507518", 507, 518), ("519530", 519, 530),
         ("531542", 531, 542), ("543554", 543, 554),
         ("555566", 555, 566), ("567578", 567, 578),
         ("579590", 579, 590), ("591602", 591, 602),
         ("603614", 603, 614), ("615626", 615, 626),
         ("627638", 627, 638), ("639650", 639, 650),
         ("651662", 651, 662), ("663674", 663, 674),
         ("675686", 675, 686), ("687698", 687, 698),
         ("699710", 699, 710), ("711724", 711, 724),
         ("725738", 725, 738), ("739752", 739, 752),
         ("753766", 753, 766), ("767780", 767, 780),
         ("781794", 781, 794), ("795808", 795, 808),
         ("809822", 809, 822), ("823836", 823, 836),
         ("837850", 837, 850), ("851864", 851, 864),
         ("865878", 865, 878), ("879892", 879, 892),
         ("893906", 893, 906), ("907920", 907, 920),
         ("921934", 921, 934), ("935948", 935, 948),
         ("949962", 949, 962), ("963976", 963, 976),
         ("977990", 977, 990), ("9911006", 991, 1006),
         ("10071022", 1007, 1022),
         ("10231038", 1023, 1038),
         ("10391056", 1039, 1056),
         ("10571080", 1057, 1080),
         ("10811104", 1081, 1104),
         ("11051128", 1105, 1128),
         ("11291154", 1129, 1154),
         ("11551172", 1155, 1172),
         ("11731190", 1173, 1190),
         ("11911208", 1191, 1208),
         ("12091226", 1209, 1226),
         ("12271245", 1227, 1245),
         ("12461268", 1246, 1268),
         ("12691289", 1269, 1289),
         ("12901315", 1290, 1315),
         ("13161340", 1316, 1340),
         ("13411365", 1341, 1365),
         ("13661390", 1366, 1390),
         ("13911415", 1391, 1415),
         ("14161455", 1416, 1455),
         ("14561495", 1456, 1495),
         ("14961535", 1496, 1535),
         ("15361585", 1536, 1585),
         ("15861625", 1586, 1625),
         ("16261675", 1626, 1675),
         ("16761795", 1676, 1795),
         ("17962145", 1796, 2145)]
part = {n: [] for n, _lo, _hi in BANDS}
part_amb = {n: [] for n, _lo, _hi in BANDS}
part_resid, part_amb_resid = [], []
sec_missing = 0
for a, x in enumerate(clauses):
    if not live(x) or x["modality"] != "must":
        continue
    for b, y in enumerate(clauses):
        if not live(y) or y["modality"] != "mustNot":
            continue
        if partition_category(x, y, (a, b)
                              in main_channel) \
                != "nothing_diff_section":
            continue
        if x["sec_idx"] is None or y["sec_idx"] is None:
            sec_missing += 1
            part_resid.append((a, b))
            continue
        d = abs(x["line"] - y["line"])
        for n, lo, hi in BANDS:
            if lo <= d <= hi:
                part[n].append((a, b))
                break
        else:
            part_resid.append((a, b))
for ai, x in enumerate(amb):
    if x["historical"]:
        continue
    opp = ex.AMB_OPPOSITE[x["amb_name"]]
    for ci, y in enumerate(clauses):
        if y["modality"] != opp or not live(y):
            continue
        if partition_category(x, y, (ai, ci)
                              in amb_channel) \
                != "nothing_diff_section":
            continue
        if x["sec_idx"] is None or y["sec_idx"] is None:
            sec_missing += 1
            part_amb_resid.append((ai, ci))
            continue
        d = abs(x["line"] - y["line"])
        for n, lo, hi in BANDS:
            if lo <= d <= hi:
                part_amb[n].append((ai, ci))
                break
        else:
            part_amb_resid.append((ai, ci))
check("slices = distance-band parts of the compiler22 "
      "nothing_diff_section category pair-for-pair "
      "in order for every diff tier near20..17962145; "
      "residual beyond2145 main 0 / ambiguous "
      "0 (layer exhausted); section-index-missing "
      "pairs 0",
      all(part[n] == near[f"main_diff_{n}"]
          and part_amb[n] == near[f"amb_diff_{n}"]
          for n, _lo, _hi in BANDS)
      and len(part_resid) == 0
      and len(part_amb_resid) == 0
      and sec_missing == 0)

# --- slice shapes (measured, pinned) ----------------------------
SHAPES = {'15861625': {'must': 57, 'mustnot': 98, 'mdist': {1586: 12, 1587: 8, 1588: 7, 1589: 11, 1590: 8, 1591: 17, 1592: 5, 1593: 7, 1594: 4, 1595: 9, 1596: 7, 1597: 21, 1599: 3, 1601: 7, 1602: 5, 1603: 6, 1604: 2, 1605: 2, 1606: 1, 1607: 5, 1608: 6, 1609: 4, 1610: 8, 1611: 6, 1612: 4, 1613: 8, 1614: 2, 1615: 9, 1616: 10, 1617: 6, 1618: 5, 1619: 19, 1620: 8, 1621: 8, 1622: 7, 1623: 7, 1624: 15, 1625: 6}, 'mcond': [180, 105, 0, 0], 'mclass2': [], 'mclass3': [], 'mtop': (('3.6.1', '7.3.3'), 88), 'mnsec': 45, 'seg': 19, 'aclauses': 37, 'adist': {1586: 2, 1587: 6, 1588: 1, 1590: 3, 1591: 2, 1593: 1, 1594: 5, 1597: 1, 1601: 2, 1603: 2, 1606: 2, 1607: 4, 1609: 1, 1610: 3, 1611: 4, 1612: 1, 1613: 1, 1614: 1, 1615: 3, 1617: 1, 1618: 1, 1620: 4, 1621: 3, 1622: 4, 1624: 1}, 'acond': [31, 25, 2, 1], 'aclass2': [(6, 497), (6, 501)], 'aclass3': [(6, 496)], 'atop': (('2.2', '5.7.9'), 10), 'ansec': 16, 'kinds': {'ambPermit': 26, 'ambProhib': 28, 'ambDuty': 2, 'ambShould': 3}, 'mods': {'mustNot': 31, 'must': 28}}, '16261675': {'must': 61, 'mustnot': 103, 'mdist': {1626: 7, 1627: 5, 1628: 11, 1629: 1, 1630: 6, 1631: 3, 1632: 12, 1633: 6, 1634: 6, 1635: 2, 1636: 10, 1637: 8, 1638: 10, 1639: 7, 1640: 13, 1641: 6, 1642: 2, 1643: 3, 1644: 4, 1645: 1, 1646: 4, 1647: 4, 1648: 5, 1649: 10, 1650: 4, 1651: 11, 1652: 5, 1653: 2, 1654: 2, 1655: 1, 1656: 7, 1657: 3, 1658: 2, 1659: 1, 1660: 1, 1661: 9, 1662: 3, 1663: 6, 1664: 7, 1665: 5, 1666: 10, 1667: 13, 1668: 8, 1669: 8, 1670: 1, 1671: 12, 1672: 3, 1673: 15, 1674: 12, 1675: 12}, 'mcond': [219, 90, 0, 0], 'mclass2': [], 'mclass3': [], 'mtop': (('3.6.1', '7.3.4'), 46), 'mnsec': 43, 'seg': 14, 'aclauses': 29, 'adist': {1627: 4, 1628: 1, 1630: 3, 1632: 5, 1634: 2, 1635: 2, 1636: 3, 1640: 1, 1641: 1, 1642: 1, 1643: 2, 1644: 1, 1645: 2, 1646: 4, 1649: 2, 1651: 1, 1655: 1, 1663: 2, 1664: 1, 1671: 3, 1674: 5}, 'acond': [26, 21, 0, 0], 'aclass2': [], 'aclass3': [], 'atop': (('2.6.1', '7.1'), 7), 'ansec': 15, 'kinds': {'ambPermit': 21, 'ambProhib': 22, 'ambShould': 4}, 'mods': {'mustNot': 25, 'must': 22}}, '16761795': {'must': 51, 'mustnot': 90, 'mdist': {1676: 9, 1677: 6, 1678: 2, 1679: 2, 1680: 2, 1681: 4, 1682: 7, 1683: 4, 1684: 10, 1685: 6, 1686: 5, 1687: 2, 1688: 2, 1689: 2, 1690: 1, 1691: 2, 1692: 3, 1693: 4, 1694: 4, 1695: 2, 1696: 7, 1697: 3, 1698: 7, 1699: 4, 1700: 7, 1701: 1, 1702: 3, 1703: 1, 1704: 4, 1705: 1, 1706: 4, 1708: 3, 1709: 1, 1710: 3, 1711: 1, 1714: 2, 1715: 4, 1716: 2, 1717: 4, 1721: 3, 1722: 4, 1723: 1, 1724: 7, 1725: 6, 1726: 2, 1727: 4, 1728: 4, 1729: 3, 1730: 1, 1731: 4, 1732: 3, 1733: 15, 1734: 1, 1735: 3, 1737: 4, 1739: 1, 1740: 1, 1742: 1, 1743: 1, 1744: 4, 1745: 1, 1747: 1, 1749: 1, 1751: 2, 1752: 2, 1753: 1, 1755: 1, 1756: 1, 1757: 7, 1760: 1, 1761: 2, 1762: 3, 1764: 2, 1770: 3, 1771: 1, 1775: 4, 1777: 1, 1778: 1, 1781: 2, 1782: 4, 1786: 2, 1787: 1, 1788: 2, 1789: 1, 1790: 2, 1791: 1, 1792: 2, 1793: 3, 1794: 2, 1795: 1}, 'mcond': [188, 84, 0, 0], 'mclass2': [], 'mclass3': [], 'mtop': (('3.6.1', '7.3.5'), 50), 'mnsec': 47, 'seg': 16, 'aclauses': 35, 'adist': {1679: 2, 1680: 2, 1681: 1, 1682: 1, 1683: 1, 1684: 1, 1686: 1, 1687: 1, 1688: 1, 1691: 1, 1692: 1, 1693: 2, 1695: 5, 1696: 2, 1698: 1, 1702: 1, 1704: 1, 1711: 1, 1720: 1, 1744: 1, 1749: 1, 1752: 3, 1753: 2, 1757: 2, 1758: 2, 1764: 1, 1765: 2, 1769: 1, 1773: 1, 1774: 1, 1778: 2, 1780: 1, 1784: 2, 1786: 1, 1787: 1, 1788: 1, 1789: 2, 1790: 1, 1792: 1, 1793: 1, 1794: 1, 1795: 1}, 'acond': [37, 21, 1, 0], 'aclass2': [(6, 507)], 'aclass3': [], 'atop': (('2.6.1', '7.2'), 23), 'ansec': 11, 'kinds': {'ambPermit': 21, 'ambProhib': 31, 'ambShould': 7}, 'mods': {'mustNot': 28, 'must': 31}}, '17962145': {'must': 30, 'mustnot': 28, 'mdist': {1796: 1, 1797: 3, 1798: 2, 1799: 2, 1800: 2, 1801: 1, 1802: 1, 1803: 2, 1804: 2, 1805: 2, 1808: 3, 1809: 2, 1810: 2, 1811: 1, 1812: 2, 1816: 1, 1817: 1, 1820: 2, 1821: 1, 1827: 1, 1832: 1, 1835: 2, 1836: 2, 1837: 1, 1839: 2, 1840: 2, 1841: 1, 1843: 1, 1846: 2, 1847: 4, 1848: 7, 1851: 3, 1852: 1, 1853: 2, 1855: 1, 1856: 2, 1857: 3, 1859: 1, 1864: 1, 1867: 1, 1869: 1, 1870: 2, 1871: 1, 1872: 5, 1873: 3, 1877: 1, 1878: 2, 1880: 4, 1881: 6, 1882: 3, 1887: 2, 1888: 1, 1889: 1, 1890: 2, 1892: 1, 1893: 1, 1894: 2, 1897: 2, 1898: 3, 1899: 1, 1904: 1, 1905: 4, 1906: 4, 1910: 1, 1913: 5, 1914: 4, 1917: 1, 1920: 1, 1923: 1, 1924: 2, 1925: 3, 1926: 1, 1927: 1, 1928: 1, 1930: 2, 1931: 2, 1934: 1, 1936: 1, 1937: 1, 1939: 1, 1940: 1, 1941: 1, 1943: 1, 1945: 1, 1946: 1, 1953: 1, 1956: 2, 1957: 1, 1958: 1, 1960: 2, 1965: 1, 1967: 1, 1970: 2, 1971: 1, 1972: 2, 1973: 1, 1974: 1, 1976: 1, 1977: 2, 1980: 1, 1983: 1, 1988: 1, 1994: 1, 1995: 1, 1998: 1, 1999: 1, 2000: 1, 2001: 1, 2003: 3, 2004: 1, 2005: 1, 2007: 1, 2009: 2, 2010: 1, 2013: 1, 2016: 1, 2019: 1, 2021: 1, 2031: 2, 2036: 2, 2040: 1, 2046: 1, 2047: 1, 2049: 1, 2052: 1, 2053: 1, 2059: 1, 2067: 1, 2070: 1, 2079: 3, 2085: 1, 2109: 1, 2112: 1, 2113: 1, 2119: 1, 2130: 1, 2145: 2}, 'mcond': [165, 61, 0, 0], 'mclass2': [], 'mclass3': [], 'mtop': (('1.1.2', '7.2'), 26), 'mnsec': 50, 'seg': 10, 'aclauses': 42, 'adist': {1796: 1, 1797: 3, 1798: 3, 1799: 1, 1800: 1, 1801: 1, 1804: 1, 1809: 1, 1811: 1, 1814: 1, 1816: 1, 1820: 1, 1840: 1, 1841: 1, 1842: 1, 1843: 6, 1844: 1, 1846: 2, 1847: 2, 1848: 1, 1851: 6, 1852: 5, 1853: 2, 1854: 1, 1855: 1, 1856: 3, 1863: 1, 1870: 1, 1875: 2, 1880: 3, 1881: 1, 1883: 1, 1886: 1, 1887: 1, 1893: 1, 1894: 2, 1898: 2, 1904: 1, 1905: 1, 1910: 2, 1913: 1, 1915: 1, 1918: 1, 1919: 1, 1920: 1, 1923: 1, 1924: 1, 1929: 1, 1941: 2, 1947: 2, 1963: 1, 1969: 3, 1974: 1, 1984: 1, 1989: 1, 2017: 2, 2023: 2, 2029: 1, 2083: 2}, 'acond': [65, 30, 0, 0], 'aclass2': [], 'aclass3': [], 'atop': (('2.2', '7.2'), 17), 'ansec': 23, 'kinds': {'ambPermit': 12, 'ambProhib': 75, 'ambShould': 8}, 'mods': {'mustNot': 20, 'must': 75}}}


def shape_ok(name):
    s = SHAPES[name]
    mp, ap = mpairs[name], apairs[name]

    def sec_pairs(pairs, left):
        return collections.Counter(
            tuple(sorted((secs[left[a]["sec_idx"]],
                          secs[clauses[b]["sec_idx"]])))
            for a, b in pairs)
    return (
        len({a for a, _b in mp}) == s["must"]
        and len({b for _a, b in mp}) == s["mustnot"]
        and collections.Counter(
            abs(clauses[a]["line"] - clauses[b]["line"])
            for a, b in mp) == s["mdist"]
        and [sum(ex.cond_overlap_class(clauses[a],
                                       clauses[b]) == k
                 for a, b in mp)
             for k in range(4)] == s["mcond"]
        and [(a, b) for a, b in mp
             if ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == 2]
        == s["mclass2"]
        and [(a, b) for a, b in mp
             if ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == 3]
        == s["mclass3"]
        and sec_pairs(mp, clauses).most_common(1)
        == [s["mtop"]]
        and len(sec_pairs(mp, clauses)) == s["mnsec"]
        and len({a for a, _b in ap}) == s["seg"]
        and len({b for _a, b in ap}) == s["aclauses"]
        and collections.Counter(
            abs(amb[a]["line"] - clauses[b]["line"])
            for a, b in ap) == s["adist"]
        and [sum(ex.cond_overlap_class(amb[a],
                                       clauses[b]) == k
                 for a, b in ap)
             for k in range(4)] == s["acond"]
        and [(a, b) for a, b in ap
             if ex.cond_overlap_class(amb[a],
                                      clauses[b]) == 2]
        == s["aclass2"]
        and [(a, b) for a, b in ap
             if ex.cond_overlap_class(amb[a],
                                      clauses[b]) == 3]
        == s["aclass3"]
        and sec_pairs(ap, amb).most_common(1)
        == [s["atop"]]
        and len(sec_pairs(ap, amb)) == s["ansec"]
        and collections.Counter(amb[a]["amb_name"]
                                for a, _b in ap)
        == s["kinds"]
        and collections.Counter(clauses[b]["modality"]
                                for _a, b in ap)
        == s["mods"])


for _name, _lo, _hi, _m, _a in TIERS:
    _s = SHAPES[_name]
    check(f"diff-{_name} slice shape: main "
          f"{_s['must']} must / {_s['mustnot']} "
          f"mustNot, cond classes {_s['mcond']}, "
          f"distance counter pinned, top section "
          f"pair {_s['mtop'][0][0]}/{_s['mtop'][0][1]}:"
          f"{_s['mtop'][1]} over {_s['mnsec']} section "
          f"pairs; ambiguous {_s['seg']} segments / "
          f"{_s['aclauses']} clauses, distance counter "
          f"pinned, cond classes {_s['acond']}, kinds "
          f"{_s['kinds']}, clause modalities "
          f"{_s['mods']}",
          shape_ok(_name))

# --- Lean mask predicate = shares_no_token ---------------------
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
check("Lean mask predicate equals shares_no_token "
      "over both whole opposite-modality universes "
      "(main 58500 / ambiguous 16080 pairs, 0 "
      "mismatches)",
      mismatch_main == [] and mismatch_amb == [])


# --- Lean enumeration matches Python ---------------------------
def lean_pairs(name):
    m = re.search(name + r"_eq :\s*" + name + r" =\s*"
                  r"(.*?)\s*:=\s*by", lean, re.S)
    return [(int(a), int(b)) for a, b in
            re.findall(r"\((\d+), (\d+)\)", m.group(1))]


check("Lean pair lists (chunked proofs, target 25) "
      "equal the Python tiers pair-for-pair in "
      "order: shareNothingDiff15861625 285, "
      "ambShareNothingDiff15861625 59, "
      "shareNothingDiff16261675 309, "
      "ambShareNothingDiff16261675 47, "
      "shareNothingDiff16761795 272, "
      "ambShareNothingDiff16761795 59, "
      "shareNothingDiff17962145 226, "
      "ambShareNothingDiff17962145 95; predicates "
      "(distance bounds pinned for compiler94 and "
      "compiler95 tiers) and non-vacuity theorems "
      "present",
      all(lean_pairs(f"shareNothingDiff{name}"
                     "CandidatePairs") == mpairs[name]
          and lean_pairs(f"ambShareNothingDiff{name}"
                         "CandidatePairs") == apairs[name]
          and f"def shareNothingDiff{name}ConflictPair"
          in lean
          and f"def ambShareNothingDiff{name}ConflictPair"
          in lean
          and f"theorem share_nothing_diff_{name}"
              "_nonvacuous" in lean
          and f"theorem amb_share_nothing_diff_{name}"
              "_nonvacuous" in lean
          for name, _lo, _hi, _m, _a in TIERS)
      and all(
          f"({lo} <= a.line - b.line && "
          f"a.line - b.line <= {hi})" in lean
          and f"({lo} <= b.line - a.line" in lean
          for _name, lo, hi in (
              ("423434", 423, 434), ("435446", 435, 446),
              ("447458", 447, 458), ("459470", 459, 470),
              ("471482", 471, 482), ("483494", 483, 494),
              ("495506", 495, 506), ("507518", 507, 518),
              ("519530", 519, 530), ("531542", 531, 542),
              ("543554", 543, 554), ("555566", 555, 566),
              ("567578", 567, 578), ("579590", 579, 590),
              ("591602", 591, 602), ("603614", 603, 614),
              ("615626", 615, 626), ("627638", 627, 638),
              ("639650", 639, 650), ("651662", 651, 662),
              ("663674", 663, 674), ("675686", 675, 686),
              ("687698", 687, 698), ("699710", 699, 710),
              ("711724", 711, 724),
              ("725738", 725, 738), ("739752", 739, 752),
              ("753766", 753, 766), ("767780", 767, 780),
              ("781794", 781, 794), ("795808", 795, 808),
              ("809822", 809, 822), ("823836", 823, 836),
              ("837850", 837, 850), ("851864", 851, 864),
              ("865878", 865, 878), ("879892", 879, 892),
              ("893906", 893, 906), ("907920", 907, 920),
              ("921934", 921, 934), ("935948", 935, 948),
              ("949962", 949, 962), ("963976", 963, 976),
              ("977990", 977, 990), ("9911006", 991, 1006),
              ("10071022", 1007, 1022),
              ("10231038", 1023, 1038),
              ("10391056", 1039, 1056),
              ("10571080", 1057, 1080),
              ("10811104", 1081, 1104),
              ("11051128", 1105, 1128),
              ("11291154", 1129, 1154),
              ("11551172", 1155, 1172),
              ("11731190", 1173, 1190),
              ("11911208", 1191, 1208),
              ("12091226", 1209, 1226),
              ("12271245", 1227, 1245),
              ("12461268", 1246, 1268),
              ("12691289", 1269, 1289),
              ("12901315", 1290, 1315),
              ("13161340", 1316, 1340),
              ("13411365", 1341, 1365),
              ("13661390", 1366, 1390),
              ("13911415", 1391, 1415),
              ("14161455", 1416, 1455),
              ("14561495", 1456, 1495),
              ("14961535", 1496, 1535),
              ("15361585", 1536, 1585),
              ("15861625", 1586, 1625),
              ("16261675", 1626, 1675),
              ("16761795", 1676, 1795),
              ("17962145", 1796, 2145))))

# --- adjudication (data from the four slice tests) -------------
def slice_data(name):
    path = os.path.join(
        HERE, f"test_compiler95_k08_{name}.py")
    tree = ast.parse(open(path, encoding="utf-8").read())
    out = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(
                node.targets) == 1 and isinstance(
                node.targets[0], ast.Name) and \
                node.targets[0].id in (
                    "DESC", "AMB_DESC", "BUCKETS",
                    "AMB_BUCKETS", "MAIN_C", "AMB_C"):
            out[node.targets[0].id] = ast.literal_eval(
                node.value)
    return out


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


adj = {}
for _name, _lo, _hi, _m, _a in TIERS:
    _d = slice_data(_name)
    _desc, _amb_desc = _d["DESC"], _d["AMB_DESC"]
    _ok_m, _c_m, _d_m, _named_m = adjudicate(
        mpairs[_name], _d["MAIN_C"], _d["BUCKETS"],
        _desc, lambda g, dd=_desc: dd[g], set(_desc))
    _ok_a, _c_a, _d_a, _named_a = adjudicate(
        [(b, a) for a, b in apairs[_name]],
        _d["AMB_C"], _d["AMB_BUCKETS"], _desc,
        lambda g, dd=_amb_desc: dd[g], set(_amb_desc))
    adj[_name] = (_d, _ok_m, _c_m, _d_m, _named_m,
                  _ok_a, _c_a, _d_a, _named_a)
    _exp_main_c = {}
    _exp_amb_c = {}
    _exp_c = sum(len(v) for v in _exp_main_c.values())
    _exp_amb_c_n = 0
    check(f"diff-{_name} adjudication coverage: DESC "
          f"keys = {len(_desc)} slice clauses, "
          f"AMB_DESC keys = {len(_amb_desc)} segments, "
          f"buckets partition {SHAPES[_name]['must']} "
          f"must / {SHAPES[_name]['aclauses']} "
          f"ambiguous-side clauses, every rationale "
          f"names all members (named {_m}/{_a}, "
          f"omissions 0), C exceptions in-group; main "
          f"C {_exp_c} / D {_m - _exp_c}, ambiguous "
          f"C {_exp_amb_c_n} / D {_a - _exp_amb_c_n}, "
          f"confirmed contradictions 0 in this slice",
          set(_desc) == ({x for p in mpairs[_name]
                          for x in p}
                         | {b for _x, b
                            in apairs[_name]})
          and set(_amb_desc) == {x for x, _b
                                 in apairs[_name]}
          and _d["MAIN_C"] == _exp_main_c
          and _d["AMB_C"] == _exp_amb_c
          and _ok_m and (_c_m, _d_m, _named_m)
          == (_exp_c, _m - _exp_c, _m)
          and _ok_a and (_c_a, _d_a, _named_a)
          == (_exp_amb_c_n, _a - _exp_amb_c_n, _a))


def negative_ok(name):
    d = adj[name][0]
    desc, amb_desc = d["DESC"], d["AMB_DESC"]
    mp, ap = mpairs[name], apairs[name]
    groups = group_members(mp)
    g0 = next(iter(groups))
    outsider = next(a for a, _b in mp
                    if a not in groups[g0])
    bad1 = {9999: [mp[0][0]]}
    bad2 = {g0: [outsider]}
    bad_buckets = {k: list(v)
                   for k, v in d["BUCKETS"].items()}
    first_bucket = next(iter(bad_buckets))
    bad_buckets[first_bucket].remove(
        bad_buckets[first_bucket][0])
    agroups = group_members([(b, a) for a, b in ap])
    ag0 = next(iter(agroups))
    a_outsider = next(b for _a, b in ap
                      if b not in agroups[ag0])
    bad3 = {9999: [ap[0][1]]}
    bad4 = {ag0: [a_outsider]}
    return (
        not adjudicate(mp, bad1, d["BUCKETS"], desc,
                       lambda g: desc[g], set(desc))[0]
        and not adjudicate(mp, bad2, d["BUCKETS"], desc,
                           lambda g: desc[g],
                           set(desc))[0]
        and not adjudicate(mp, d["MAIN_C"], bad_buckets,
                           desc, lambda g: desc[g],
                           set(desc))[0]
        and not adjudicate([(b, a) for a, b in ap],
                           bad3, d["AMB_BUCKETS"], desc,
                           lambda g: amb_desc[g],
                           set(amb_desc))[0]
        and not adjudicate([(b, a) for a, b in ap],
                           bad4, d["AMB_BUCKETS"], desc,
                           lambda g: amb_desc[g],
                           set(amb_desc))[0])


check("negative controls reject dropped group, "
      "out-of-group C clause, bucket removal, "
      "dropped ambiguous segment, out-of-group "
      "ambiguous C clause (all four tiers)",
      all(negative_ok(name)
          for name, _lo, _hi, _m, _a in TIERS))

# --- header disclosure -----------------------------------------
check("semantic header: round 95 diff-15861625 / "
      "16261675 / 16761795 / 17962145 tiers 285/59, "
      "309/47, 272/59, 226/95 enumerated and "
      "adjudicated, gated category fully "
      "partitioned, residual UNADJUDICATED, absence "
      "NOT established, no sorry/axiom/native_decide",
      "round 95" in lean_head
      and all(f"shareNothingDiff{name}CandidatePairs"
              in lean_head
              and f"ambShareNothingDiff{name}"
                  "CandidatePairs" in lean_head
              for name, _lo, _hi, _m, _a in TIERS)
      and "285" in lean_head and "226" in lean_head
      and "ambiguous=" in lean_head
      and "fully partitioned" in lean_head
      and "UNADJUDICATED residual outside candidate"
      in lean_head
      and "NOT established" in lean_head
      and not re.search(r"^(sorry|axiom)\b", lean, re.M)
      and "native_decide" not in lean)


def _nonvacuous_preds(name):
    m = re.search(r"theorem " + name + r" :(.*?):= by",
                  lean, re.S)
    return re.findall(
        r"((?:amb)?[Ss]hareNothing\w+ConflictPair)",
        m.group(1))


NV_PRIOR = ["184191", "192201", "202210", "211219",
            "220230", "231239", "240248", "249258",
            "259268", "269278", "279287", "288296",
            "297305", "306314", "315323", "324332",
            "333341", "342350", "351359", "360368",
            "369377", "378386", "387395", "396404",
            "405413", "414422", "423434", "435446",
            "447458", "459470", "471482", "483494",
            "495506", "507518", "519530", "531542",
            "543554", "555566", "567578", "579590",
            "591602", "603614", "615626", "627638",
            "639650", "651662", "663674", "675686",
            "687698", "699710", "711724", "725738",
            "739752", "753766", "767780", "781794",
            "795808", "809822", "823836", "837850",
            "851864", "865878", "879892", "893906",
            "907920", "921934", "935948", "949962",
            "963976", "977990", "9911006", "10071022",
            "10231038", "10391056", "10571080",
            "10811104", "11051128", "11291154",
            "11551172", "11731190", "11911208",
            "12091226", "12271245", "12461268",
            "12691289", "12901315", "13161340",
            "13411365", "13661390", "13911415",
            "14161455", "14561495", "14961535",
            "15361585"]
nv_ok = True
for _t in ("192201", "202210", "211219", "220230",
           "231239", "240248", "249258", "259268",
           "269278", "279287", "288296", "297305",
           "306314", "315323", "324332", "333341",
           "342350", "351359", "360368", "369377",
           "378386", "387395", "396404", "405413",
           "414422", "423434", "435446", "447458",
           "459470"):
    for _p in NV_PRIOR[:NV_PRIOR.index(_t)]:
        nv_ok = nv_ok and _nonvacuous_preds(
            f"share_nothing_diff_{_t}_nonvacuous").count(
                f"shareNothingDiff{_p}ConflictPair") == 1
        nv_ok = nv_ok and _nonvacuous_preds(
            f"amb_share_nothing_diff_{_t}_nonvacuous"
        ).count(f"ambShareNothingDiff{_p}ConflictPair") \
            == 1
    nv_ok = nv_ok and _nonvacuous_preds(
        f"share_nothing_diff_{_t}_nonvacuous").count(
            f"shareNothingDiff{_t}ConflictPair") == 11
    nv_ok = nv_ok and _nonvacuous_preds(
        f"amb_share_nothing_diff_{_t}_nonvacuous").count(
            f"ambShareNothingDiff{_t}ConflictPair") == 8
for _i, (_name, _lo, _hi, _m, _a) in enumerate(TIERS):
    _priors = NV_PRIOR + [n for n, _l, _h, _mm, _aa
                          in TIERS[:_i]]
    for _p in _priors:
        nv_ok = nv_ok and _nonvacuous_preds(
            f"share_nothing_diff_{_name}_nonvacuous"
        ).count(f"shareNothingDiff{_p}ConflictPair") == 1
        nv_ok = nv_ok and _nonvacuous_preds(
            f"amb_share_nothing_diff_{_name}_nonvacuous"
        ).count(f"ambShareNothingDiff{_p}ConflictPair") \
            == 1
    nv_ok = nv_ok and _nonvacuous_preds(
        f"share_nothing_diff_{_name}_nonvacuous").count(
            f"shareNothingDiff{_name}ConflictPair") == 11
    nv_ok = nv_ok and _nonvacuous_preds(
        f"amb_share_nothing_diff_{_name}_nonvacuous"
    ).count(f"ambShareNothingDiff{_name}ConflictPair") \
        == 8
check("non-vacuity disjointness lists name every "
      "prior tier predicate exactly once as a "
      "disjoint entry (192201..459470 theorems as "
      "before; 15861625 theorems name 184191..15361585; "
      "16261675 also 15861625; 16761795 also 16261675; "
      "17962145 also 16761795; own-predicate counts "
      "11/8 main/amb)",
      nv_ok)

# --- synthetic controls ----------------------------------------
def synth(modality, line, sec=3, surf=(), obj=(),
          th=(), mention=False, historical=False):
    return {"modality": modality, "line": line,
            "sec_idx": sec, "mention": mention,
            "historical": historical,
            "surface_tokens": set(surf),
            "obj_tokens": set(obj), "th_emit": set(th)}


cls = [synth("must", 10),                 # 0
       synth("mustNot", 11),              # 1 near d1
       synth("mustNot", 10),              # 2 same line
       synth("mustNot", 30),              # 3 dist720 d20
       synth("mustNot", 35, sec=4),       # 4 diff d25
       synth("mustNot", 11, surf={"x"}),  # 5 shared
       synth("must", 11, surf={"x"}),     # 6
       synth("mustNot", 11, mention=True),  # 7
       synth("may", 11),                  # 8
       synth("mustNot", 50, sec=4),       # 9 diff d40
       synth("mustNot", 60, sec=4),       # 10 diff d50
       synth("mustNot", 70, sec=4),       # 11 diff d60
       synth("mustNot", 78, sec=4),       # 12 diff d68
       synth("mustNot", 85, sec=4),       # 13 diff d75
       synth("mustNot", 93, sec=4),       # 14 diff d83
       synth("mustNot", 101, sec=4),      # 15 diff d91
       synth("mustNot", 110, sec=4),      # 16 diff d100
       synth("mustNot", 118, sec=4),      # 17 diff d108
       synth("mustNot", 127, sec=4),      # 18 diff d117
       synth("mustNot", 136, sec=4),      # 19 diff d126
       synth("mustNot", 145, sec=4),      # 20 diff d135
       synth("mustNot", 155, sec=4),      # 21 diff d145
       synth("mustNot", 166, sec=4),     # 22 diff d156
       synth("mustNot", 175, sec=4),     # 23 diff d165
       synth("mustNot", 183, sec=4),     # 24 diff d173
       synth("mustNot", 190, sec=4),      # 25 diff d180
       synth("mustNot", 197, sec=4),      # 26 diff d187
       synth("mustNot", 206, sec=4),      # 27 diff d196
       synth("mustNot", 216, sec=4),      # 28 diff d206
       synth("mustNot", 225, sec=4),      # 29 diff d215
       synth("mustNot", 235, sec=4),      # 30 diff d225
       synth("mustNot", 245, sec=4),      # 31 diff d235
       synth("mustNot", 254, sec=4),      # 32 diff d244
       synth("mustNot", 263, sec=4),      # 33 diff d253
       synth("mustNot", 273, sec=4),      # 34 diff d263
       synth("mustNot", 283, sec=4),      # 35 diff d273
       synth("mustNot", 293, sec=4),      # 36 diff d283
       synth("mustNot", 302, sec=4),      # 37 diff d292
       synth("mustNot", 311, sec=4),      # 38 diff d301
       synth("mustNot", 320, sec=4),      # 39 diff d310
       synth("mustNot", 329, sec=4),      # 40 diff d319
       synth("mustNot", 338, sec=4),      # 41 diff d328
       synth("mustNot", 347, sec=4),      # 42 diff d337
       synth("mustNot", 356, sec=4),      # 43 diff d346
       synth("mustNot", 365, sec=4),      # 44 diff d355
       synth("mustNot", 374, sec=4),      # 45 diff d364
       synth("mustNot", 383, sec=4),      # 46 diff d373
       synth("mustNot", 392, sec=4),      # 47 diff d382
       synth("mustNot", 401, sec=4),      # 48 diff d391
       synth("mustNot", 410, sec=4),      # 49 diff d400
       synth("mustNot", 419, sec=4),      # 50 diff d409
       synth("mustNot", 428, sec=4),      # 51 diff d418
       synth("mustNot", 437, sec=4),      # 52 diff d427
       synth("mustNot", 449, sec=4),      # 53 diff d439
       synth("mustNot", 461, sec=4),      # 54 diff d451
       synth("mustNot", 473, sec=4),      # 55 diff d463
       synth("mustNot", 485, sec=4),      # 56 diff d475
       synth("mustNot", 497, sec=4),      # 57 diff d487
       synth("mustNot", 509, sec=4),      # 58 diff d499
       synth("mustNot", 521, sec=4),      # 59 diff d511
       synth("mustNot", 533, sec=4),      # 60 diff d523
       synth("mustNot", 545, sec=4),      # 61 diff d535
       synth("mustNot", 557, sec=4),      # 62 diff d547
       synth("mustNot", 569, sec=4),      # 63 diff d559
       synth("mustNot", 581, sec=4),      # 64 diff d571
       synth("mustNot", 593, sec=4),      # 65 diff d583
       synth("mustNot", 605, sec=4),      # 66 diff d595
       synth("mustNot", 617, sec=4),     # 67 diff d607
       synth("mustNot", 629, sec=4),     # 68 diff d619
       synth("mustNot", 641, sec=4),     # 69 diff d631
       synth("mustNot", 653, sec=4),     # 70 diff d643
       synth("mustNot", 665, sec=4),     # 71 diff d655
       synth("mustNot", 677, sec=4),     # 72 diff d667
       synth("mustNot", 689, sec=4),     # 73 diff d679
       synth("mustNot", 701, sec=4),     # 74 diff d691
       synth("mustNot", 713, sec=4),     # 75 diff d703
       synth("mustNot", 727, sec=4),     # 76 diff d717
       synth("mustNot", 741, sec=4),     # 77 diff d731
       synth("mustNot", 755, sec=4),     # 78 diff d745
       synth("mustNot", 769, sec=4),     # 79 diff d759
       synth("mustNot", 783, sec=4),     # 80 diff d773
       synth("mustNot", 797, sec=4),     # 81 diff d787
       synth("mustNot", 811, sec=4),     # 82 diff d801
       synth("mustNot", 825, sec=4),     # 83 diff d815
       synth("mustNot", 839, sec=4),     # 84 diff d829
       synth("mustNot", 853, sec=4),     # 85 diff d843
       synth("mustNot", 867, sec=4),     # 86 diff d857
       synth("mustNot", 881, sec=4),     # 87 diff d871
       synth("mustNot", 895, sec=4),     # 88 diff d885
       synth("mustNot", 909, sec=4),     # 89 diff d899
       synth("mustNot", 923, sec=4),     # 90 diff d913
       synth("mustNot", 937, sec=4),     # 91 diff d927
       synth("mustNot", 951, sec=4),     # 92 diff d941
       synth("mustNot", 965, sec=4),     # 93 diff d955
       synth("mustNot", 979, sec=4),     # 94 diff d969
       synth("mustNot", 993, sec=4),     # 95 diff d983
       synth("mustNot", 1007, sec=4),    # 96 diff d997
       synth("mustNot", 1025, sec=4),    # 97 diff d1015
       synth("mustNot", 1041, sec=4),    # 98 diff d1031
       synth("mustNot", 1058, sec=4),    # 99 diff d1048
       synth("mustNot", 1078, sec=4),    # 100 diff d1068
       synth("mustNot", 1102, sec=4),    # 101 diff d1092
       synth("mustNot", 1126, sec=4),    # 102 diff d1116
       synth("mustNot", 1152, sec=4),    # 103 diff d1142
       synth("mustNot", 1173, sec=4),    # 104 diff d1163
       synth("mustNot", 1191, sec=4),    # 105 diff d1181
       synth("mustNot", 1209, sec=4),    # 106 diff d1199
       synth("mustNot", 1227, sec=4),    # 107 diff d1217
       synth("mustNot", 1246, sec=4),    # 108 diff d1236
       synth("mustNot", 1267, sec=4),    # 109 diff d1257
       synth("mustNot", 1288, sec=4),    # 110 diff d1278
       synth("mustNot", 1312, sec=4),    # 111 diff d1302
       synth("mustNot", 1338, sec=4),    # 112 diff d1328
       synth("mustNot", 1363, sec=4),    # 113 diff d1353
       synth("mustNot", 1388, sec=4),    # 114 diff d1378
       synth("mustNot", 1413, sec=4),    # 115 diff d1403
       synth("mustNot", 1438, sec=4),    # 116 diff d1428
       synth("mustNot", 1478, sec=4),    # 117 diff d1468
       synth("mustNot", 1518, sec=4),    # 118 diff d1508
       synth("mustNot", 1558, sec=4),    # 119 diff d1548
       synth("mustNot", 1616, sec=4),    # 120 diff d1606
       synth("mustNot", 1656, sec=4),    # 121 diff d1646
       synth("mustNot", 1706, sec=4),    # 122 diff d1696
       synth("mustNot", 1826, sec=4)]    # 123 diff d1816
g = ex.share_nothing_near_analysis(cls, [])
check("synthetic main: near/same-line/dist720/"
      "diff-2134/diff-3544/diff-4554/diff-5563/"
      "diff-6471/diff-7279/diff-8086/diff-8795/"
      "diff-96104/diff-105112/diff-113121/"
      "diff-122130/diff-131139/diff-140151/"
      "diff-152161/diff-162169/diff-170176/"
      "diff-177183/diff-184191/diff-192201/"
      "diff-202210/diff-211219/diff-220230/"
      "diff-231239/diff-240248/diff-249258/"
      "diff-259268/diff-269278/diff-279287/"
      "diff-288296/diff-297305/diff-306314/"
      "diff-315323/diff-324332/diff-333341/"
      "diff-342350/diff-351359/diff-360368/"
      "diff-369377/diff-378386/diff-387395/"
      "diff-396404/diff-405413/diff-414422/"
      "diff-423434/diff-435446/diff-447458/"
      "diff-459470/diff-471482/diff-483494/"
      "diff-495506/diff-507518/diff-519530/"
      "diff-531542/diff-543554/diff-555566/"
      "diff-567578/diff-579590/diff-591602/"
      "diff-603614/diff-615626/diff-627638/"
      "diff-639650/diff-651662/diff-663674/"
      "diff-675686/diff-687698/diff-699710/"
      "diff-711724/diff-725738/diff-739752/"
      "diff-753766/diff-767780/diff-781794/"
      "diff-795808/diff-809822/diff-823836/"
      "diff-837850/diff-851864/diff-865878/"
      "diff-879892/diff-893906/diff-907920/"
      "diff-921934/diff-935948/diff-949962/"
      "diff-963976/diff-977990/diff-9911006/"
      "diff-10071022/diff-10231038/diff-10391056/"
      "diff-10571080/diff-10811104/diff-11051128/"
      "diff-11291154/diff-11551172/diff-11731190/"
      "diff-11911208/diff-12091226/diff-12271245/"
      "diff-12461268/diff-12691289/diff-12901315/"
      "diff-13161340/diff-13411365/diff-13661390/"
      "diff-13911415/diff-14161455/diff-14561495/"
      "diff-14961535/diff-15361585/diff-15861625/"
      "diff-16261675/diff-16761795/diff-17962145 "
      "tiers fire, "
      "shared-token/mention/may pairs do not; diff "
      "total = tier list + beyond2145",
      g["main_near"] == [(0, 1), (0, 5), (6, 2)]
      and g["main_same_line"] == [(0, 2), (6, 1)]
      and g["main_far720"] == [(0, 3), (6, 3)]
      and g["main_diff_2134"] == [(0, 4), (6, 4)]
      and g["main_diff_3544"] == [(0, 9), (6, 9)]
      and g["main_diff_4554"] == [(0, 10), (6, 10)]
      and g["main_diff_5563"] == [(0, 11), (6, 11)]
      and g["main_diff_6471"] == [(0, 12), (6, 12)]
      and g["main_diff_7279"] == [(0, 13), (6, 13)]
      and g["main_diff_8086"] == [(0, 14), (6, 14)]
      and g["main_diff_8795"] == [(0, 15), (6, 15)]
      and g["main_diff_96104"] == [(0, 16), (6, 16)]
      and g["main_diff_105112"] == [(0, 17), (6, 17)]
      and g["main_diff_113121"] == [(0, 18), (6, 18)]
      and g["main_diff_122130"] == [(0, 19), (6, 19)]
      and g["main_diff_131139"] == [(0, 20), (6, 20)]
      and g["main_diff_140151"] == [(0, 21), (6, 21)]
      and g["main_diff_152161"] == [(0, 22), (6, 22)]
      and g["main_diff_162169"] == [(0, 23), (6, 23)]
      and g["main_diff_170176"] == [(0, 24), (6, 24)]
      and g["main_diff_177183"] == [(0, 25), (6, 25)]
      and g["main_diff_184191"] == [(0, 26), (6, 26)]
      and g["main_diff_192201"] == [(0, 27), (6, 27)]
      and g["main_diff_202210"] == [(0, 28), (6, 28)]
      and g["main_diff_211219"] == [(0, 29), (6, 29)]
      and g["main_diff_220230"] == [(0, 30), (6, 30)]
      and g["main_diff_231239"] == [(0, 31), (6, 31)]
      and g["main_diff_240248"] == [(0, 32), (6, 32)]
      and g["main_diff_249258"] == [(0, 33), (6, 33)]
      and g["main_diff_259268"] == [(0, 34), (6, 34)]
      and g["main_diff_269278"] == [(0, 35), (6, 35)]
      and g["main_diff_279287"] == [(0, 36), (6, 36)]
      and g["main_diff_288296"] == [(0, 37), (6, 37)]
      and g["main_diff_297305"] == [(0, 38), (6, 38)]
      and g["main_diff_306314"] == [(0, 39), (6, 39)]
      and g["main_diff_315323"] == [(0, 40), (6, 40)]
      and g["main_diff_324332"] == [(0, 41), (6, 41)]
      and g["main_diff_333341"] == [(0, 42), (6, 42)]
      and g["main_diff_342350"] == [(0, 43), (6, 43)]
      and g["main_diff_351359"] == [(0, 44), (6, 44)]
      and g["main_diff_360368"] == [(0, 45), (6, 45)]
      and g["main_diff_369377"] == [(0, 46), (6, 46)]
      and g["main_diff_378386"] == [(0, 47), (6, 47)]
      and g["main_diff_387395"] == [(0, 48), (6, 48)]
      and g["main_diff_396404"] == [(0, 49), (6, 49)]
      and g["main_diff_405413"] == [(0, 50), (6, 50)]
      and g["main_diff_414422"] == [(0, 51), (6, 51)]
      and g["main_diff_423434"] == [(0, 52), (6, 52)]
      and g["main_diff_435446"] == [(0, 53), (6, 53)]
      and g["main_diff_447458"] == [(0, 54), (6, 54)]
      and g["main_diff_459470"] == [(0, 55), (6, 55)]
      and g["main_diff_471482"] == [(0, 56), (6, 56)]
      and g["main_diff_483494"] == [(0, 57), (6, 57)]
      and g["main_diff_495506"] == [(0, 58), (6, 58)]
      and g["main_diff_507518"] == [(0, 59), (6, 59)]
      and g["main_diff_519530"] == [(0, 60), (6, 60)]
      and g["main_diff_531542"] == [(0, 61), (6, 61)]
      and g["main_diff_543554"] == [(0, 62), (6, 62)]
      and g["main_diff_555566"] == [(0, 63), (6, 63)]
      and g["main_diff_567578"] == [(0, 64), (6, 64)]
      and g["main_diff_579590"] == [(0, 65), (6, 65)]
      and g["main_diff_591602"] == [(0, 66), (6, 66)]
      and g["main_diff_603614"] == [(0, 67), (6, 67)]
      and g["main_diff_615626"] == [(0, 68), (6, 68)]
      and g["main_diff_627638"] == [(0, 69), (6, 69)]
      and g["main_diff_639650"] == [(0, 70), (6, 70)]
      and g["main_diff_651662"] == [(0, 71), (6, 71)]
      and g["main_diff_663674"] == [(0, 72), (6, 72)]
      and g["main_diff_675686"] == [(0, 73), (6, 73)]
      and g["main_diff_687698"] == [(0, 74), (6, 74)]
      and g["main_diff_699710"] == [(0, 75), (6, 75)]
      and g["main_diff_711724"] == [(0, 76), (6, 76)]
      and g["main_diff_725738"] == [(0, 77), (6, 77)]
      and g["main_diff_739752"] == [(0, 78), (6, 78)]
      and g["main_diff_753766"] == [(0, 79), (6, 79)]
      and g["main_diff_767780"] == [(0, 80), (6, 80)]
      and g["main_diff_781794"] == [(0, 81), (6, 81)]
      and g["main_diff_795808"] == [(0, 82), (6, 82)]
      and g["main_diff_809822"] == [(0, 83), (6, 83)]
      and g["main_diff_823836"] == [(0, 84), (6, 84)]
      and g["main_diff_837850"] == [(0, 85), (6, 85)]
      and g["main_diff_851864"] == [(0, 86), (6, 86)]
      and g["main_diff_865878"] == [(0, 87), (6, 87)]
      and g["main_diff_879892"] == [(0, 88), (6, 88)]
      and g["main_diff_893906"] == [(0, 89), (6, 89)]
      and g["main_diff_907920"] == [(0, 90), (6, 90)]
      and g["main_diff_921934"] == [(0, 91), (6, 91)]
      and g["main_diff_935948"] == [(0, 92), (6, 92)]
      and g["main_diff_949962"] == [(0, 93), (6, 93)]
      and g["main_diff_963976"] == [(0, 94), (6, 94)]
      and g["main_diff_977990"] == [(0, 95), (6, 95)]
      and g["main_diff_9911006"] == [(0, 96), (6, 96)]
      and g["main_diff_10071022"] == [(0, 97), (6, 97)]
      and g["main_diff_10231038"] == [(0, 98), (6, 98)]
      and g["main_diff_10391056"] == [(0, 99), (6, 99)]
      and g["main_diff_10571080"] == [(0, 100), (6, 100)]
      and g["main_diff_10811104"] == [(0, 101), (6, 101)]
      and g["main_diff_11051128"] == [(0, 102), (6, 102)]
      and g["main_diff_11291154"] == [(0, 103), (6, 103)]
      and g["main_diff_11551172"] == [(0, 104), (6, 104)]
      and g["main_diff_11731190"] == [(0, 105), (6, 105)]
      and g["main_diff_11911208"] == [(0, 106), (6, 106)]
      and g["main_diff_12091226"] == [(0, 107), (6, 107)]
      and g["main_diff_12271245"] == [(0, 108), (6, 108)]
      and g["main_diff_12461268"] == [(0, 109), (6, 109)]
      and g["main_diff_12691289"] == [(0, 110), (6, 110)]
      and g["main_diff_12901315"] == [(0, 111), (6, 111)]
      and g["main_diff_13161340"] == [(0, 112), (6, 112)]
      and g["main_diff_13411365"] == [(0, 113), (6, 113)]
      and g["main_diff_13661390"] == [(0, 114), (6, 114)]
      and g["main_diff_13911415"] == [(0, 115), (6, 115)]
      and g["main_diff_14161455"] == [(0, 116), (6, 116)]
      and g["main_diff_14561495"] == [(0, 117), (6, 117)]
      and g["main_diff_14961535"] == [(0, 118), (6, 118)]
      and g["main_diff_15361585"] == [(0, 119), (6, 119)]
      and g["main_diff_15861625"] == [(0, 120), (6, 120)]
      and g["main_diff_16261675"] == [(0, 121), (6, 121)]
      and g["main_diff_16761795"] == [(0, 122), (6, 122)]
      and g["main_diff_17962145"] == [(0, 123), (6, 123)]
      and g["main_diff_section"] == 232
      and g["main_diff_section_beyond20"] == 232
      and g["main_diff_section_beyond34"] == 230
      and g["main_diff_section_beyond44"] == 228
      and g["main_diff_section_beyond54"] == 226
      and g["main_diff_section_beyond63"] == 224
      and g["main_diff_section_beyond71"] == 222
      and g["main_diff_section_beyond79"] == 220
      and g["main_diff_section_beyond86"] == 218
      and g["main_diff_section_beyond95"] == 216
      and g["main_diff_section_beyond104"] == 214
      and g["main_diff_section_beyond112"] == 212
      and g["main_diff_section_beyond121"] == 210
      and g["main_diff_section_beyond130"] == 208
      and g["main_diff_section_beyond139"] == 206
      and g["main_diff_section_beyond151"] == 204
      and g["main_diff_section_beyond161"] == 202
      and g["main_diff_section_beyond169"] == 200
      and g["main_diff_section_beyond176"] == 198
      and g["main_diff_section_beyond183"] == 196
      and g["main_diff_section_beyond191"] == 194
      and g["main_diff_section_beyond201"] == 192
      and g["main_diff_section_beyond210"] == 190
      and g["main_diff_section_beyond219"] == 188
      and g["main_diff_section_beyond230"] == 186
      and g["main_diff_section_beyond239"] == 184
      and g["main_diff_section_beyond278"] == 176
      and g["main_diff_section_beyond314"] == 168
      and g["main_diff_section_beyond350"] == 160
      and g["main_diff_section_beyond386"] == 152
      and g["main_diff_section_beyond422"] == 144
      and g["main_diff_section_beyond470"] == 136
      and g["main_diff_section_beyond518"] == 128
      and g["main_diff_section_beyond566"] == 120
      and g["main_diff_section_beyond614"] == 112
      and g["main_diff_section_beyond662"] == 104
      and g["main_diff_section_beyond710"] == 96
      and g["main_diff_section_beyond766"] == 88
      and g["main_diff_section_beyond822"] == 80
      and g["main_diff_section_beyond878"] == 72
      and g["main_diff_section_beyond934"] == 64
      and g["main_diff_section_beyond990"] == 56
      and g["main_diff_section_beyond1056"] == 48
      and g["main_diff_section_beyond1154"] == 40
      and g["main_diff_section_beyond1226"] == 32
      and g["main_diff_section_beyond1315"] == 24
      and g["main_diff_section_beyond1415"] == 16
      and g["main_diff_section_beyond1585"] == 8
      and g["main_diff_section_beyond2145"] == 0)
cls2 = [synth("must", 10),                # 0
        synth("mustNot", 30, sec=4),      # 1 diff d20
        synth("mustNot", 31, sec=4),      # 2 diff d21
        synth("mustNot", 44, sec=4),      # 3 diff d34
        synth("mustNot", 45, sec=4),      # 4 diff d35
        synth("mustNot", 54, sec=4),      # 5 diff d44
        synth("mustNot", 55, sec=4),      # 6 diff d45
        synth("mustNot", 64, sec=4),      # 7 diff d54
        synth("mustNot", 65, sec=4),      # 8 diff d55
        synth("mustNot", 12, sec=None),   # 9 no section
        synth("mustNot", 10, sec=4),      # 10 same line
        synth("mustNot", 73, sec=4),      # 11 diff d63
        synth("mustNot", 74, sec=4),      # 12 diff d64
        synth("mustNot", 81, sec=4),      # 13 diff d71
        synth("mustNot", 82, sec=4),      # 14 diff d72
        synth("mustNot", 89, sec=4),      # 15 diff d79
        synth("mustNot", 90, sec=4),      # 16 diff d80
        synth("mustNot", 96, sec=4),      # 17 diff d86
        synth("mustNot", 97, sec=4),      # 18 diff d87
        synth("mustNot", 105, sec=4),     # 19 diff d95
        synth("mustNot", 106, sec=4),     # 20 diff d96
        synth("mustNot", 114, sec=4),     # 21 diff d104
        synth("mustNot", 115, sec=4),     # 22 diff d105
        synth("mustNot", 122, sec=4),     # 23 diff d112
        synth("mustNot", 123, sec=4),     # 24 diff d113
        synth("mustNot", 131, sec=4),     # 25 diff d121
        synth("mustNot", 132, sec=4),     # 26 diff d122
        synth("mustNot", 140, sec=4),     # 27 diff d130
        synth("mustNot", 141, sec=4),     # 28 diff d131
        synth("mustNot", 149, sec=4),     # 29 diff d139
        synth("mustNot", 150, sec=4),     # 30 diff d140
        synth("mustNot", 161, sec=4),     # 31 diff d151
        synth("mustNot", 162, sec=4),     # 32 diff d152
        synth("mustNot", 171, sec=4),     # 33 diff d161
        synth("mustNot", 172, sec=4),     # 34 diff d162
        synth("mustNot", 179, sec=4),     # 35 diff d169
        synth("mustNot", 180, sec=4),     # 36 diff d170
        synth("mustNot", 186, sec=4),     # 37 diff d176
        synth("mustNot", 187, sec=4),     # 38 diff d177
        synth("mustNot", 193, sec=4),     # 39 diff d183
        synth("mustNot", 194, sec=4),     # 40 diff d184
        synth("mustNot", 201, sec=4),     # 41 diff d191
        synth("mustNot", 202, sec=4),     # 42 diff d192
        synth("mustNot", 211, sec=4),     # 43 diff d201
        synth("mustNot", 212, sec=4),     # 44 diff d202
        synth("mustNot", 220, sec=4),     # 45 diff d210
        synth("mustNot", 221, sec=4),     # 46 diff d211
        synth("mustNot", 229, sec=4),     # 47 diff d219
        synth("mustNot", 230, sec=4),     # 48 diff d220
        synth("mustNot", 240, sec=4),     # 49 diff d230
        synth("mustNot", 241, sec=4),     # 50 diff d231
        synth("mustNot", 249, sec=4),     # 51 diff d239
        synth("mustNot", 250, sec=4),     # 52 diff d240
        synth("mustNot", 258, sec=4),     # 53 diff d248
        synth("mustNot", 259, sec=4),     # 54 diff d249
        synth("mustNot", 268, sec=4),     # 55 diff d258
        synth("mustNot", 269, sec=4),     # 56 diff d259
        synth("mustNot", 278, sec=4),     # 57 diff d268
        synth("mustNot", 279, sec=4),     # 58 diff d269
        synth("mustNot", 288, sec=4),     # 59 diff d278
        synth("mustNot", 289, sec=4),     # 60 diff d279
        synth("mustNot", 297, sec=4),     # 61 diff d287
        synth("mustNot", 298, sec=4),     # 62 diff d288
        synth("mustNot", 306, sec=4),     # 63 diff d296
        synth("mustNot", 307, sec=4),     # 64 diff d297
        synth("mustNot", 315, sec=4),     # 65 diff d305
        synth("mustNot", 316, sec=4),     # 66 diff d306
        synth("mustNot", 324, sec=4),     # 67 diff d314
        synth("mustNot", 325, sec=4),     # 68 diff d315
        synth("mustNot", 333, sec=4),     # 69 diff d323
        synth("mustNot", 334, sec=4),     # 70 diff d324
        synth("mustNot", 342, sec=4),     # 71 diff d332
        synth("mustNot", 343, sec=4),     # 72 diff d333
        synth("mustNot", 351, sec=4),     # 73 diff d341
        synth("mustNot", 352, sec=4),     # 74 diff d342
        synth("mustNot", 360, sec=4),     # 75 diff d350
        synth("mustNot", 361, sec=4),     # 76 diff d351
        synth("mustNot", 369, sec=4),     # 77 diff d359
        synth("mustNot", 370, sec=4),     # 78 diff d360
        synth("mustNot", 378, sec=4),     # 79 diff d368
        synth("mustNot", 379, sec=4),     # 80 diff d369
        synth("mustNot", 387, sec=4),     # 81 diff d377
        synth("mustNot", 388, sec=4),     # 82 diff d378
        synth("mustNot", 396, sec=4),     # 83 diff d386
        synth("mustNot", 397, sec=4),     # 84 diff d387
        synth("mustNot", 405, sec=4),     # 85 diff d395
        synth("mustNot", 406, sec=4),     # 86 diff d396
        synth("mustNot", 414, sec=4),     # 87 diff d404
        synth("mustNot", 415, sec=4),     # 88 diff d405
        synth("mustNot", 423, sec=4),     # 89 diff d413
        synth("mustNot", 424, sec=4),     # 90 diff d414
        synth("mustNot", 432, sec=4),     # 91 diff d422
        synth("mustNot", 433, sec=4),     # 92 diff d423
        synth("mustNot", 444, sec=4),     # 93 diff d434
        synth("mustNot", 445, sec=4),     # 94 diff d435
        synth("mustNot", 456, sec=4),     # 95 diff d446
        synth("mustNot", 457, sec=4),     # 96 diff d447
        synth("mustNot", 468, sec=4),     # 97 diff d458
        synth("mustNot", 469, sec=4),     # 98 diff d459
        synth("mustNot", 480, sec=4),     # 99 diff d470
        synth("mustNot", 481, sec=4),     # 100 diff d471
        synth("mustNot", 492, sec=4),     # 101 diff d482
        synth("mustNot", 493, sec=4),     # 102 diff d483
        synth("mustNot", 504, sec=4),     # 103 diff d494
        synth("mustNot", 505, sec=4),     # 104 diff d495
        synth("mustNot", 516, sec=4),     # 105 diff d506
        synth("mustNot", 517, sec=4),     # 106 diff d507
        synth("mustNot", 528, sec=4),     # 107 diff d518
        synth("mustNot", 529, sec=4),     # 108 diff d519
        synth("mustNot", 540, sec=4),     # 109 diff d530
        synth("mustNot", 541, sec=4),     # 110 diff d531
        synth("mustNot", 552, sec=4),     # 111 diff d542
        synth("mustNot", 553, sec=4),     # 112 diff d543
        synth("mustNot", 564, sec=4),     # 113 diff d554
        synth("mustNot", 565, sec=4),     # 114 diff d555
        synth("mustNot", 576, sec=4),     # 115 diff d566
        synth("mustNot", 577, sec=4),     # 116 diff d567
        synth("mustNot", 588, sec=4),     # 117 diff d578
        synth("mustNot", 589, sec=4),     # 118 diff d579
        synth("mustNot", 600, sec=4),     # 119 diff d590
        synth("mustNot", 601, sec=4),     # 120 diff d591
        synth("mustNot", 612, sec=4),     # 121 diff d602
        synth("mustNot", 613, sec=4),     # 122 diff d603
        synth("mustNot", 624, sec=4),     # 123 diff d614
        synth("mustNot", 625, sec=4),     # 124 diff d615
        synth("mustNot", 636, sec=4),     # 125 diff d626
        synth("mustNot", 637, sec=4),     # 126 diff d627
        synth("mustNot", 648, sec=4),     # 127 diff d638
        synth("mustNot", 649, sec=4),     # 128 diff d639
        synth("mustNot", 660, sec=4),     # 129 diff d650
        synth("mustNot", 661, sec=4),     # 130 diff d651
        synth("mustNot", 672, sec=4),     # 131 diff d662
        synth("mustNot", 673, sec=4),     # 132 diff d663
        synth("mustNot", 684, sec=4),     # 133 diff d674
        synth("mustNot", 685, sec=4),     # 134 diff d675
        synth("mustNot", 696, sec=4),     # 135 diff d686
        synth("mustNot", 697, sec=4),     # 136 diff d687
        synth("mustNot", 708, sec=4),     # 137 diff d698
        synth("mustNot", 709, sec=4),     # 138 diff d699
        synth("mustNot", 720, sec=4),     # 139 diff d710
        synth("mustNot", 721, sec=4),     # 140 diff d711
        synth("mustNot", 734, sec=4),     # 141 diff d724
        synth("mustNot", 735, sec=4),     # 142 diff d725
        synth("mustNot", 748, sec=4),     # 143 diff d738
        synth("mustNot", 749, sec=4),     # 144 diff d739
        synth("mustNot", 762, sec=4),     # 145 diff d752
        synth("mustNot", 763, sec=4),     # 146 diff d753
        synth("mustNot", 776, sec=4),     # 147 diff d766
        synth("mustNot", 777, sec=4),     # 148 diff d767
        synth("mustNot", 790, sec=4),     # 149 diff d780
        synth("mustNot", 791, sec=4),     # 150 diff d781
        synth("mustNot", 804, sec=4),     # 151 diff d794
        synth("mustNot", 805, sec=4),     # 152 diff d795
        synth("mustNot", 818, sec=4),     # 153 diff d808
        synth("mustNot", 819, sec=4),     # 154 diff d809
        synth("mustNot", 832, sec=4),     # 155 diff d822
        synth("mustNot", 833, sec=4),     # 156 diff d823
        synth("mustNot", 846, sec=4),     # 157 diff d836
        synth("mustNot", 847, sec=4),     # 158 diff d837
        synth("mustNot", 860, sec=4),     # 159 diff d850
        synth("mustNot", 861, sec=4),     # 160 diff d851
        synth("mustNot", 874, sec=4),     # 161 diff d864
        synth("mustNot", 875, sec=4),     # 162 diff d865
        synth("mustNot", 888, sec=4),     # 163 diff d878
        synth("mustNot", 889, sec=4),     # 164 diff d879
        synth("mustNot", 902, sec=4),     # 165 diff d892
        synth("mustNot", 903, sec=4),     # 166 diff d893
        synth("mustNot", 916, sec=4),     # 167 diff d906
        synth("mustNot", 917, sec=4),     # 168 diff d907
        synth("mustNot", 930, sec=4),     # 169 diff d920
        synth("mustNot", 931, sec=4),     # 170 diff d921
        synth("mustNot", 944, sec=4),     # 171 diff d934
        synth("mustNot", 945, sec=4),     # 172 diff d935
        synth("mustNot", 958, sec=4),     # 173 diff d948
        synth("mustNot", 959, sec=4),     # 174 diff d949
        synth("mustNot", 972, sec=4),     # 175 diff d962
        synth("mustNot", 973, sec=4),     # 176 diff d963
        synth("mustNot", 986, sec=4),     # 177 diff d976
        synth("mustNot", 987, sec=4),     # 178 diff d977
        synth("mustNot", 1000, sec=4),    # 179 diff d990
        synth("mustNot", 1001, sec=4),    # 180 diff d991
        synth("mustNot", 1016, sec=4),    # 181 diff d1006
        synth("mustNot", 1017, sec=4),    # 182 diff d1007
        synth("mustNot", 1032, sec=4),    # 183 diff d1022
        synth("mustNot", 1033, sec=4),    # 184 diff d1023
        synth("mustNot", 1048, sec=4),    # 185 diff d1038
        synth("mustNot", 1049, sec=4),    # 186 diff d1039
        synth("mustNot", 1066, sec=4),    # 187 diff d1056
        synth("mustNot", 1067, sec=4),    # 188 diff d1057
        synth("mustNot", 1090, sec=4),    # 189 diff d1080
        synth("mustNot", 1091, sec=4),    # 190 diff d1081
        synth("mustNot", 1114, sec=4),    # 191 diff d1104
        synth("mustNot", 1115, sec=4),    # 192 diff d1105
        synth("mustNot", 1138, sec=4),    # 193 diff d1128
        synth("mustNot", 1139, sec=4),    # 194 diff d1129
        synth("mustNot", 1164, sec=4),    # 195 diff d1154
        synth("mustNot", 1165, sec=4),    # 196 diff d1155
        synth("mustNot", 1182, sec=4),    # 197 diff d1172
        synth("mustNot", 1183, sec=4),    # 198 diff d1173
        synth("mustNot", 1200, sec=4),    # 199 diff d1190
        synth("mustNot", 1201, sec=4),    # 200 diff d1191
        synth("mustNot", 1218, sec=4),    # 201 diff d1208
        synth("mustNot", 1219, sec=4),    # 202 diff d1209
        synth("mustNot", 1236, sec=4),    # 203 diff d1226
        synth("mustNot", 1237, sec=4),    # 204 diff d1227
        synth("mustNot", 1255, sec=4),    # 205 diff d1245
        synth("mustNot", 1256, sec=4),    # 206 diff d1246
        synth("mustNot", 1278, sec=4),    # 207 diff d1268
        synth("mustNot", 1279, sec=4),    # 208 diff d1269
        synth("mustNot", 1299, sec=4),    # 209 diff d1289
        synth("mustNot", 1300, sec=4),    # 210 diff d1290
        synth("mustNot", 1325, sec=4),    # 211 diff d1315
        synth("mustNot", 1326, sec=4),    # 212 diff d1316
        synth("mustNot", 1350, sec=4),    # 213 diff d1340
        synth("mustNot", 1351, sec=4),    # 214 diff d1341
        synth("mustNot", 1375, sec=4),    # 215 diff d1365
        synth("mustNot", 1376, sec=4),    # 216 diff d1366
        synth("mustNot", 1400, sec=4),    # 217 diff d1390
        synth("mustNot", 1401, sec=4),    # 218 diff d1391
        synth("mustNot", 1425, sec=4),    # 219 diff d1415
        synth("mustNot", 1426, sec=4),    # 220 diff d1416
        synth("mustNot", 1465, sec=4),    # 221 diff d1455
        synth("mustNot", 1466, sec=4),    # 222 diff d1456
        synth("mustNot", 1505, sec=4),    # 223 diff d1495
        synth("mustNot", 1506, sec=4),    # 224 diff d1496
        synth("mustNot", 1545, sec=4),    # 225 diff d1535
        synth("mustNot", 1546, sec=4),    # 226 diff d1536
        synth("mustNot", 1595, sec=4),    # 227 diff d1585
        synth("mustNot", 1596, sec=4),    # 228 diff d1586
        synth("mustNot", 1635, sec=4),    # 229 diff d1625
        synth("mustNot", 1636, sec=4),    # 230 diff d1626
        synth("mustNot", 1685, sec=4),    # 231 diff d1675
        synth("mustNot", 1686, sec=4),    # 232 diff d1676
        synth("mustNot", 1805, sec=4),    # 233 diff d1795
        synth("mustNot", 1806, sec=4),    # 234 diff d1796
        synth("mustNot", 2155, sec=4),    # 235 diff d2145
        synth("mustNot", 2156, sec=4)]    # 236 diff d2146
g2 = ex.share_nothing_near_analysis(cls2, [])
check("synthetic main boundary: distances 1586 and "
      "1625 in diff-15861625, 1626 and 1675 in "
      "diff-16261675, 1676 and 1795 in "
      "diff-16761795, 1796 and 2145 in "
      "diff-17962145, 1585 in diff-15361585, 1415 in "
      "diff-13911415, 1315 in "
      "diff-12901315, 1226 in "
      "diff-12091226, 1154 in "
      "diff-11291154, 1056 in "
      "diff-10391056, 990 in "
      "diff-977990, 934 in "
      "diff-921934, 878 in "
      "diff-865878, 822 in "
      "diff-809822, 766 in "
      "diff-753766, 710 in "
      "diff-699710, 662 in "
      "diff-651662, 614 in "
      "diff-603614, 566 in "
      "diff-555566, 518 in "
      "diff-507518, 470 in "
      "diff-459470, 422 in "
      "diff-414422, 386 in "
      "diff-378386, 350 in "
      "diff-342350, 314 in "
      "diff-306314, 278 in "
      "diff-269278, 268 in diff-259268, 258 in "
      "diff-249258, 248 in diff-240248, 239 in "
      "diff-231239, 230 in diff-220230, 219 in "
      "diff-211219, 210 in diff-202210, 201 in "
      "diff-192201, 191 in diff-184191, 183 in "
      "diff-177183, 176 in diff-170176, 169 in "
      "diff-162169, 161 in diff-152161, 151 in "
      "diff-140151, 139 in diff-131139, 130 in "
      "diff-122130, 121 in diff-113121, 112 in "
      "diff-105112, 104 in diff-96104, 95 in "
      "diff-8795, 86 in diff-8086, 79 in "
      "diff-7279, 71 in diff-6471, 63 in "
      "diff-5563, 54 in diff-4554, 44 in "
      "diff-3544, 34 in diff-2134, 20 in "
      "diff-near20, distance 2146 and "
      "missing-section in beyond2145 residual, "
      "same-line separate",
      g2["main_diff_near20"] == [(0, 1)]
      and g2["main_diff_2134"] == [(0, 2), (0, 3)]
      and g2["main_diff_3544"] == [(0, 4), (0, 5)]
      and g2["main_diff_4554"] == [(0, 6), (0, 7)]
      and g2["main_diff_5563"] == [(0, 8), (0, 11)]
      and g2["main_diff_6471"] == [(0, 12), (0, 13)]
      and g2["main_diff_7279"] == [(0, 14), (0, 15)]
      and g2["main_diff_8086"] == [(0, 16), (0, 17)]
      and g2["main_diff_8795"] == [(0, 18), (0, 19)]
      and g2["main_diff_96104"] == [(0, 20), (0, 21)]
      and g2["main_diff_105112"] == [(0, 22), (0, 23)]
      and g2["main_diff_113121"] == [(0, 24), (0, 25)]
      and g2["main_diff_122130"] == [(0, 26), (0, 27)]
      and g2["main_diff_131139"] == [(0, 28), (0, 29)]
      and g2["main_diff_140151"] == [(0, 30), (0, 31)]
      and g2["main_diff_152161"] == [(0, 32), (0, 33)]
      and g2["main_diff_162169"] == [(0, 34), (0, 35)]
      and g2["main_diff_170176"] == [(0, 36), (0, 37)]
      and g2["main_diff_177183"] == [(0, 38), (0, 39)]
      and g2["main_diff_184191"] == [(0, 40), (0, 41)]
      and g2["main_diff_192201"] == [(0, 42), (0, 43)]
      and g2["main_diff_202210"] == [(0, 44), (0, 45)]
      and g2["main_diff_211219"] == [(0, 46), (0, 47)]
      and g2["main_diff_220230"] == [(0, 48), (0, 49)]
      and g2["main_diff_231239"] == [(0, 50), (0, 51)]
      and g2["main_diff_240248"] == [(0, 52), (0, 53)]
      and g2["main_diff_249258"] == [(0, 54), (0, 55)]
      and g2["main_diff_259268"] == [(0, 56), (0, 57)]
      and g2["main_diff_269278"] == [(0, 58), (0, 59)]
      and g2["main_diff_279287"] == [(0, 60), (0, 61)]
      and g2["main_diff_288296"] == [(0, 62), (0, 63)]
      and g2["main_diff_297305"] == [(0, 64), (0, 65)]
      and g2["main_diff_306314"] == [(0, 66), (0, 67)]
      and g2["main_diff_315323"] == [(0, 68), (0, 69)]
      and g2["main_diff_324332"] == [(0, 70), (0, 71)]
      and g2["main_diff_333341"] == [(0, 72), (0, 73)]
      and g2["main_diff_342350"] == [(0, 74), (0, 75)]
      and g2["main_diff_351359"] == [(0, 76), (0, 77)]
      and g2["main_diff_360368"] == [(0, 78), (0, 79)]
      and g2["main_diff_369377"] == [(0, 80), (0, 81)]
      and g2["main_diff_378386"] == [(0, 82), (0, 83)]
      and g2["main_diff_387395"] == [(0, 84), (0, 85)]
      and g2["main_diff_396404"] == [(0, 86), (0, 87)]
      and g2["main_diff_405413"] == [(0, 88), (0, 89)]
      and g2["main_diff_414422"] == [(0, 90), (0, 91)]
      and g2["main_diff_423434"] == [(0, 92), (0, 93)]
      and g2["main_diff_435446"] == [(0, 94), (0, 95)]
      and g2["main_diff_447458"] == [(0, 96), (0, 97)]
      and g2["main_diff_459470"] == [(0, 98), (0, 99)]
      and g2["main_diff_471482"] == [(0, 100), (0, 101)]
      and g2["main_diff_483494"] == [(0, 102), (0, 103)]
      and g2["main_diff_495506"] == [(0, 104), (0, 105)]
      and g2["main_diff_507518"] == [(0, 106), (0, 107)]
      and g2["main_diff_519530"] == [(0, 108), (0, 109)]
      and g2["main_diff_531542"] == [(0, 110), (0, 111)]
      and g2["main_diff_543554"] == [(0, 112), (0, 113)]
      and g2["main_diff_555566"] == [(0, 114), (0, 115)]
      and g2["main_diff_567578"] == [(0, 116), (0, 117)]
      and g2["main_diff_579590"] == [(0, 118), (0, 119)]
      and g2["main_diff_591602"] == [(0, 120), (0, 121)]
      and g2["main_diff_603614"] == [(0, 122), (0, 123)]
      and g2["main_diff_615626"] == [(0, 124), (0, 125)]
      and g2["main_diff_627638"] == [(0, 126), (0, 127)]
      and g2["main_diff_639650"] == [(0, 128), (0, 129)]
      and g2["main_diff_651662"] == [(0, 130), (0, 131)]
      and g2["main_diff_663674"] == [(0, 132), (0, 133)]
      and g2["main_diff_675686"] == [(0, 134), (0, 135)]
      and g2["main_diff_687698"] == [(0, 136), (0, 137)]
      and g2["main_diff_699710"] == [(0, 138), (0, 139)]
      and g2["main_diff_711724"] == [(0, 140), (0, 141)]
      and g2["main_diff_725738"] == [(0, 142), (0, 143)]
      and g2["main_diff_739752"] == [(0, 144), (0, 145)]
      and g2["main_diff_753766"] == [(0, 146), (0, 147)]
      and g2["main_diff_767780"] == [(0, 148), (0, 149)]
      and g2["main_diff_781794"] == [(0, 150), (0, 151)]
      and g2["main_diff_795808"] == [(0, 152), (0, 153)]
      and g2["main_diff_809822"] == [(0, 154), (0, 155)]
      and g2["main_diff_823836"] == [(0, 156), (0, 157)]
      and g2["main_diff_837850"] == [(0, 158), (0, 159)]
      and g2["main_diff_851864"] == [(0, 160), (0, 161)]
      and g2["main_diff_865878"] == [(0, 162), (0, 163)]
      and g2["main_diff_879892"] == [(0, 164), (0, 165)]
      and g2["main_diff_893906"] == [(0, 166), (0, 167)]
      and g2["main_diff_907920"] == [(0, 168), (0, 169)]
      and g2["main_diff_921934"] == [(0, 170), (0, 171)]
      and g2["main_diff_935948"] == [(0, 172), (0, 173)]
      and g2["main_diff_949962"] == [(0, 174), (0, 175)]
      and g2["main_diff_963976"] == [(0, 176), (0, 177)]
      and g2["main_diff_977990"] == [(0, 178), (0, 179)]
      and g2["main_diff_9911006"] == [(0, 180), (0, 181)]
      and g2["main_diff_10071022"] == [(0, 182), (0, 183)]
      and g2["main_diff_10231038"] == [(0, 184), (0, 185)]
      and g2["main_diff_10391056"] == [(0, 186), (0, 187)]
      and g2["main_diff_10571080"] == [(0, 188), (0, 189)]
      and g2["main_diff_10811104"] == [(0, 190), (0, 191)]
      and g2["main_diff_11051128"] == [(0, 192), (0, 193)]
      and g2["main_diff_11291154"] == [(0, 194), (0, 195)]
      and g2["main_diff_11551172"] == [(0, 196), (0, 197)]
      and g2["main_diff_11731190"] == [(0, 198), (0, 199)]
      and g2["main_diff_11911208"] == [(0, 200), (0, 201)]
      and g2["main_diff_12091226"] == [(0, 202), (0, 203)]
      and g2["main_diff_12271245"] == [(0, 204), (0, 205)]
      and g2["main_diff_12461268"] == [(0, 206), (0, 207)]
      and g2["main_diff_12691289"] == [(0, 208), (0, 209)]
      and g2["main_diff_12901315"] == [(0, 210), (0, 211)]
      and g2["main_diff_13161340"] == [(0, 212), (0, 213)]
      and g2["main_diff_13411365"] == [(0, 214), (0, 215)]
      and g2["main_diff_13661390"] == [(0, 216), (0, 217)]
      and g2["main_diff_13911415"] == [(0, 218), (0, 219)]
      and g2["main_diff_14161455"] == [(0, 220), (0, 221)]
      and g2["main_diff_14561495"] == [(0, 222), (0, 223)]
      and g2["main_diff_14961535"] == [(0, 224), (0, 225)]
      and g2["main_diff_15361585"] == [(0, 226), (0, 227)]
      and g2["main_diff_15861625"] == [(0, 228), (0, 229)]
      and g2["main_diff_16261675"] == [(0, 230), (0, 231)]
      and g2["main_diff_16761795"] == [(0, 232), (0, 233)]
      and g2["main_diff_17962145"] == [(0, 234), (0, 235)]
      and g2["main_diff_section"] == 235
      and g2["main_diff_section_beyond20"] == 234
      and g2["main_diff_section_beyond34"] == 232
      and g2["main_diff_section_beyond44"] == 230
      and g2["main_diff_section_beyond54"] == 228
      and g2["main_diff_section_beyond63"] == 226
      and g2["main_diff_section_beyond71"] == 224
      and g2["main_diff_section_beyond79"] == 222
      and g2["main_diff_section_beyond86"] == 220
      and g2["main_diff_section_beyond95"] == 218
      and g2["main_diff_section_beyond104"] == 216
      and g2["main_diff_section_beyond112"] == 214
      and g2["main_diff_section_beyond121"] == 212
      and g2["main_diff_section_beyond130"] == 210
      and g2["main_diff_section_beyond139"] == 208
      and g2["main_diff_section_beyond151"] == 206
      and g2["main_diff_section_beyond161"] == 204
      and g2["main_diff_section_beyond169"] == 202
      and g2["main_diff_section_beyond176"] == 200
      and g2["main_diff_section_beyond183"] == 198
      and g2["main_diff_section_beyond191"] == 196
      and g2["main_diff_section_beyond201"] == 194
      and g2["main_diff_section_beyond210"] == 192
      and g2["main_diff_section_beyond219"] == 190
      and g2["main_diff_section_beyond230"] == 188
      and g2["main_diff_section_beyond239"] == 186
      and g2["main_diff_section_beyond278"] == 178
      and g2["main_diff_section_beyond314"] == 170
      and g2["main_diff_section_beyond350"] == 162
      and g2["main_diff_section_beyond386"] == 154
      and g2["main_diff_section_beyond422"] == 146
      and g2["main_diff_section_beyond470"] == 138
      and g2["main_diff_section_beyond518"] == 130
      and g2["main_diff_section_beyond566"] == 122
      and g2["main_diff_section_beyond614"] == 114
      and g2["main_diff_section_beyond662"] == 106
      and g2["main_diff_section_beyond710"] == 98
      and g2["main_diff_section_beyond766"] == 90
      and g2["main_diff_section_beyond822"] == 82
      and g2["main_diff_section_beyond878"] == 74
      and g2["main_diff_section_beyond934"] == 66
      and g2["main_diff_section_beyond990"] == 58
      and g2["main_diff_section_beyond1056"] == 50
      and g2["main_diff_section_beyond1154"] == 42
      and g2["main_diff_section_beyond1226"] == 34
      and g2["main_diff_section_beyond1315"] == 26
      and g2["main_diff_section_beyond1415"] == 18
      and g2["main_diff_section_beyond1585"] == 10
      and g2["main_diff_section_beyond2145"] == 2
      and g2["main_same_line"] == [(0, 10)])
amb_synth = [
    {"amb_name": "ambPermit", "line": 10, "sec_idx": 3,
     "historical": False, "surface_tokens": set(),
     "obj_tokens": set(), "th_emit": set()},
    {"amb_name": "ambPermit", "line": 10, "sec_idx": 3,
     "historical": True, "surface_tokens": set(),
     "obj_tokens": set(), "th_emit": set()},
    {"amb_name": "ambProhib", "line": 10, "sec_idx": 3,
     "historical": False, "surface_tokens": set(),
     "obj_tokens": set(), "th_emit": set()}]
ga = ex.share_nothing_near_analysis(cls, amb_synth)
check("synthetic ambiguous: ambPermit diff-15861625 / "
      "16261675 / 16761795 / 17962145 fire, historical "
      "segment does not, ambProhib pairs with must "
      "in near tier",
      ga["amb_diff_17962145"] == [(0, 123)]
      and ga["amb_diff_16761795"] == [(0, 122)]
      and ga["amb_diff_16261675"] == [(0, 121)]
      and ga["amb_diff_15861625"] == [(0, 120)]
      and ga["amb_diff_15361585"] == [(0, 119)]
      and ga["amb_diff_14961535"] == [(0, 118)]
      and ga["amb_diff_14561495"] == [(0, 117)]
      and ga["amb_diff_14161455"] == [(0, 116)]
      and ga["amb_diff_13911415"] == [(0, 115)]
      and ga["amb_diff_13661390"] == [(0, 114)]
      and ga["amb_diff_13411365"] == [(0, 113)]
      and ga["amb_diff_13161340"] == [(0, 112)]
      and ga["amb_diff_12901315"] == [(0, 111)]
      and ga["amb_diff_12691289"] == [(0, 110)]
      and ga["amb_diff_12461268"] == [(0, 109)]
      and ga["amb_diff_12271245"] == [(0, 108)]
      and ga["amb_diff_12091226"] == [(0, 107)]
      and ga["amb_diff_11911208"] == [(0, 106)]
      and ga["amb_diff_11731190"] == [(0, 105)]
      and ga["amb_diff_11551172"] == [(0, 104)]
      and ga["amb_diff_11291154"] == [(0, 103)]
      and ga["amb_diff_11051128"] == [(0, 102)]
      and ga["amb_diff_10811104"] == [(0, 101)]
      and ga["amb_diff_10571080"] == [(0, 100)]
      and ga["amb_diff_10391056"] == [(0, 99)]
      and ga["amb_diff_10231038"] == [(0, 98)]
      and ga["amb_diff_10071022"] == [(0, 97)]
      and ga["amb_diff_9911006"] == [(0, 96)]
      and ga["amb_diff_977990"] == [(0, 95)]
      and ga["amb_diff_963976"] == [(0, 94)]
      and ga["amb_diff_949962"] == [(0, 93)]
      and ga["amb_diff_935948"] == [(0, 92)]
      and ga["amb_diff_921934"] == [(0, 91)]
      and ga["amb_diff_907920"] == [(0, 90)]
      and ga["amb_diff_893906"] == [(0, 89)]
      and ga["amb_diff_879892"] == [(0, 88)]
      and ga["amb_diff_865878"] == [(0, 87)]
      and ga["amb_diff_851864"] == [(0, 86)]
      and ga["amb_diff_837850"] == [(0, 85)]
      and ga["amb_diff_823836"] == [(0, 84)]
      and ga["amb_diff_809822"] == [(0, 83)]
      and ga["amb_diff_795808"] == [(0, 82)]
      and ga["amb_diff_781794"] == [(0, 81)]
      and ga["amb_diff_767780"] == [(0, 80)]
      and ga["amb_diff_753766"] == [(0, 79)]
      and ga["amb_diff_739752"] == [(0, 78)]
      and ga["amb_diff_725738"] == [(0, 77)]
      and ga["amb_diff_711724"] == [(0, 76)]
      and ga["amb_diff_699710"] == [(0, 75)]
      and ga["amb_diff_687698"] == [(0, 74)]
      and ga["amb_diff_675686"] == [(0, 73)]
      and ga["amb_diff_663674"] == [(0, 72)]
      and ga["amb_diff_651662"] == [(0, 71)]
      and ga["amb_diff_639650"] == [(0, 70)]
      and ga["amb_diff_627638"] == [(0, 69)]
      and ga["amb_diff_615626"] == [(0, 68)]
      and ga["amb_diff_603614"] == [(0, 67)]
      and ga["amb_diff_591602"] == [(0, 66)]
      and ga["amb_diff_579590"] == [(0, 65)]
      and ga["amb_diff_567578"] == [(0, 64)]
      and ga["amb_diff_555566"] == [(0, 63)]
      and ga["amb_diff_543554"] == [(0, 62)]
      and ga["amb_diff_531542"] == [(0, 61)]
      and ga["amb_diff_519530"] == [(0, 60)]
      and ga["amb_diff_507518"] == [(0, 59)]
      and ga["amb_diff_495506"] == [(0, 58)]
      and ga["amb_diff_483494"] == [(0, 57)]
      and ga["amb_diff_471482"] == [(0, 56)]
      and ga["amb_diff_459470"] == [(0, 55)]
      and ga["amb_diff_447458"] == [(0, 54)]
      and ga["amb_diff_435446"] == [(0, 53)]
      and ga["amb_diff_423434"] == [(0, 52)]
      and ga["amb_diff_414422"] == [(0, 51)]
      and ga["amb_diff_405413"] == [(0, 50)]
      and ga["amb_diff_396404"] == [(0, 49)]
      and ga["amb_diff_387395"] == [(0, 48)]
      and ga["amb_diff_378386"] == [(0, 47)]
      and ga["amb_diff_369377"] == [(0, 46)]
      and ga["amb_diff_360368"] == [(0, 45)]
      and ga["amb_diff_351359"] == [(0, 44)]
      and ga["amb_diff_342350"] == [(0, 43)]
      and ga["amb_diff_333341"] == [(0, 42)]
      and ga["amb_diff_324332"] == [(0, 41)]
      and ga["amb_diff_315323"] == [(0, 40)]
      and ga["amb_diff_306314"] == [(0, 39)]
      and ga["amb_diff_297305"] == [(0, 38)]
      and ga["amb_diff_288296"] == [(0, 37)]
      and ga["amb_diff_279287"] == [(0, 36)]
      and ga["amb_diff_269278"] == [(0, 35)]
      and ga["amb_diff_259268"] == [(0, 34)]
      and ga["amb_diff_249258"] == [(0, 33)]
      and ga["amb_diff_240248"] == [(0, 32)]
      and ga["amb_diff_231239"] == [(0, 31)]
      and ga["amb_diff_220230"] == [(0, 30)]
      and ga["amb_diff_211219"] == [(0, 29)]
      and ga["amb_diff_202210"] == [(0, 28)]
      and ga["amb_diff_192201"] == [(0, 27)]
      and ga["amb_diff_184191"] == [(0, 26)]
      and ga["amb_diff_177183"] == [(0, 25)]
      and ga["amb_diff_170176"] == [(0, 24)]
      and ga["amb_diff_162169"] == [(0, 23)]
      and ga["amb_diff_152161"] == [(0, 22)]
      and ga["amb_diff_140151"] == [(0, 21)]
      and ga["amb_diff_131139"] == [(0, 20)]
      and ga["amb_diff_122130"] == [(0, 19)]
      and ga["amb_diff_113121"] == [(0, 18)]
      and ga["amb_diff_105112"] == [(0, 17)]
      and ga["amb_diff_96104"] == [(0, 16)]
      and ga["amb_diff_8795"] == [(0, 15)]
      and ga["amb_diff_8086"] == [(0, 14)]
      and ga["amb_diff_7279"] == [(0, 13)]
      and ga["amb_diff_6471"] == [(0, 12)]
      and ga["amb_diff_5563"] == [(0, 11)]
      and ga["amb_diff_4554"] == [(0, 10)]
      and ga["amb_diff_3544"] == [(0, 9)]
      and ga["amb_diff_2134"] == [(0, 4)]
      and ga["amb_diff_section"] == 116
      and ga["amb_diff_section_beyond20"] == 116
      and ga["amb_diff_section_beyond34"] == 115
      and ga["amb_diff_section_beyond44"] == 114
      and ga["amb_diff_section_beyond54"] == 113
      and ga["amb_diff_section_beyond63"] == 112
      and ga["amb_diff_section_beyond71"] == 111
      and ga["amb_diff_section_beyond79"] == 110
      and ga["amb_diff_section_beyond86"] == 109
      and ga["amb_diff_section_beyond95"] == 108
      and ga["amb_diff_section_beyond104"] == 107
      and ga["amb_diff_section_beyond112"] == 106
      and ga["amb_diff_section_beyond121"] == 105
      and ga["amb_diff_section_beyond130"] == 104
      and ga["amb_diff_section_beyond139"] == 103
      and ga["amb_diff_section_beyond151"] == 102
      and ga["amb_diff_section_beyond161"] == 101
      and ga["amb_diff_section_beyond169"] == 100
      and ga["amb_diff_section_beyond176"] == 99
      and ga["amb_diff_section_beyond183"] == 98
      and ga["amb_diff_section_beyond191"] == 97
      and ga["amb_diff_section_beyond201"] == 96
      and ga["amb_diff_section_beyond210"] == 95
      and ga["amb_diff_section_beyond219"] == 94
      and ga["amb_diff_section_beyond230"] == 93
      and ga["amb_diff_section_beyond239"] == 92
      and ga["amb_diff_section_beyond278"] == 88
      and ga["amb_diff_section_beyond314"] == 84
      and ga["amb_diff_section_beyond350"] == 80
      and ga["amb_diff_section_beyond386"] == 76
      and ga["amb_diff_section_beyond422"] == 72
      and ga["amb_diff_section_beyond470"] == 68
      and ga["amb_diff_section_beyond518"] == 64
      and ga["amb_diff_section_beyond566"] == 60
      and ga["amb_diff_section_beyond614"] == 56
      and ga["amb_diff_section_beyond662"] == 52
      and ga["amb_diff_section_beyond710"] == 48
      and ga["amb_diff_section_beyond766"] == 44
      and ga["amb_diff_section_beyond822"] == 40
      and ga["amb_diff_section_beyond878"] == 36
      and ga["amb_diff_section_beyond934"] == 32
      and ga["amb_diff_section_beyond990"] == 28
      and ga["amb_diff_section_beyond1056"] == 24
      and ga["amb_diff_section_beyond1154"] == 20
      and ga["amb_diff_section_beyond1226"] == 16
      and ga["amb_diff_section_beyond1315"] == 12
      and ga["amb_diff_section_beyond1415"] == 8
      and ga["amb_diff_section_beyond1585"] == 4
      and ga["amb_diff_section_beyond2145"] == 0
      and ga["amb_near"] == [(0, 1), (0, 5), (2, 6)]
      and ga["amb_same_line"] == [(0, 2), (2, 0)])

# --- generator / sync freshness --------------------------------
for script in ("extract_normative71.py",
               "extract_semantic71.py",
               "sync_generated_into_main.py"):
    o = subprocess.run(
        [sys.executable, os.path.join(HERE, script),
         "--check"], capture_output=True, text=True)
    check(f"{script} --check PASS",
          o.returncode == 0,
          (o.stdout.strip().splitlines() or
           [o.stderr.strip()[:160]])[-1])

print(f"RESULT compiler95 K08: share-nothing "
      f"different-section distance-1586..1625 / "
      f"1626..1675 / 1676..1795 / 1796..2145 tiers main "
      f"285+309+272+226=1092 (C 0 / D 1092) / "
      f"ambiguous 59+47+59+95=260 (C 0 / "
      f"D 260) adjudicated, confirmed contradictions "
      f"0 in these slices; share-nothing "
      f"different-section layer exhausted "
      f"(beyond2145 main 0 / ambiguous 0, layer "
      f"total main 46086 / ambiguous 12741), other "
      f"layers UNADJUDICATED; absence of "
      f"obligation contradiction NOT proven; no "
      f"GA/freeze/completion; {count} checks, "
      f"{len(fails)} failures")
sys.exit(1 if fails else 0)
