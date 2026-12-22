"""K08 compiler73 integration: share-nothing
different-section pairs at line distance 240..248
(main 382 / ambiguous 102), 249..258 (main 380 /
ambiguous 120), 259..268 (main 364 / ambiguous 109)
and 269..278 (main 353 / ambiguous 101), the next
four different-section proximity tiers after the
compiler72 distance 231..239 tier, adjudicated in
four parallel self-contained slices
(test_compiler73_k08_240248.py,
test_compiler73_k08_249258.py,
test_compiler73_k08_259268.py,
test_compiler73_k08_269278.py; reports
compiler73-k08-240248.md, compiler73-k08-249258.md,
compiler73-k08-259268.md,
compiler73-k08-269278.md) and integrated here into
the generator and the Lean enumeration.

Note on counts: the assignment splits for the
259..268 and 269..278 slices (361/112 and 347/107)
were not reproduced; the definition (live must x
live mustNot / non-historical ambiguous segment x
live opposite-modality clause, sharing no surface
token, backtick token or thEmit code, different
sections with both section indices present, line
distance in band) gives 364/109 and 353/101, with
the same band totals.  The adjudications cover the
full definition bands, so no pair is left
unadjudicated inside the bands and none is counted
twice.  Membership uses no df threshold, so the
slices are df-independent given clause extraction.
The Lean share-nothing predicate expressibility
established at compiler40 is re-verified here over
both whole pair universes (0 mismatches).
Enumerated as shareNothingDiff240248CandidatePairs /
ambShareNothingDiff240248CandidatePairs,
shareNothingDiff249258CandidatePairs /
ambShareNothingDiff249258CandidatePairs,
shareNothingDiff259268CandidatePairs /
ambShareNothingDiff259268CandidatePairs and
shareNothingDiff269278CandidatePairs /
ambShareNothingDiff269278CandidatePairs (chunk
target 25, as in compiler40..72).

Baseline: adjudication at spec SHA-256
216fa59772386477442ef7c547d3d510fb73fdda39535282d7fcd91c1e2d9c6f
(the compiler72 integration end state), clauses
527, ambiguous segments 70.  At integration the
parallel system A spec edit (changelog 73) had
moved the spec hash to 7d661aa7..., and the
compiler74 changelog 74 edit then moved it to
330b51fa6a9cc4123b6257482e70006b8470a4e098e61aa796b46c1f0e20e2f1
(MUST lines 300 unchanged; pin follows the
measured value); clause/segment counts,
modality counts and all four slices' pair sets and
shapes were re-verified mechanically identical
after the move before the generator fold-in.  If a
further parallel spec edit lands, the integrator
must re-check pair-set movement mechanically before
merging (this test pins the pair sets; generated
tables and sync must be re-confirmed at
integration; a spec-hash-line-only generated diff
is acceptable).

Adjudication (every pair in the four bands read in
the parallel slices; main pairs grouped by mustNot
clause, ambiguous pairs by segment, members split
into thematic-bucket subclusters, every rationale
naming all its members, mechanically checked with
zero omissions; the adjudication data are read from
the four slice tests by AST literal extraction and
re-checked here against the generator tiers;
C = complementary/coordinated sides of one
mechanism, D = different action/object, following
the compiler22/40..72 calibration; confirmed
contradictions 0 in these slices): main
C 0 / D 382+380+364+353 = 1479, ambiguous
C 0 / D 102+120+109+101 = 432.  No pair in these
slices is two sides of one mechanism.  Condition
classes are main [230,150,2,0] / [216,163,1,0] /
[245,116,2,1] / [217,133,2,1] and ambiguous
[72,30,0,0] / [70,49,0,1] / [54,54,1,0] /
[58,43,0,0]; the condition-class-2/3 pairs are D
as adjudicated in the slice reports.  No duty in
these bands requires the action its mustNot
partner forbids, and no ambiguous reading waives
its partner clause.

Scope limits, stated plainly: this does NOT prove
absence of obligation contradiction.  Share-nothing
different-section pairs at line distance >= 279
(main 35411 / ambiguous 9754), bare marker-less
duties, the marked ambiguous form as an independent
obligation against opposite clauses elsewhere, and
may/should pairings remain UNADJUDICATED.  No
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

TIERS = [("240248", 240, 248, 382, 102),
         ("249258", 249, 258, 380, 120),
         ("259268", 259, 268, 364, 109),
         ("269278", 269, 278, 353, 101)]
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
              ("231239", 398, 98)]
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
check("diff-240248/249258/259268/269278 slices main "
      "382/380/364/353, ambiguous 102/120/109/101 "
      "(total main 1479 / ambiguous 432): live "
      "opposite-modality pairs sharing no surface/"
      "backtick token or thEmit code, different "
      "sections (both present), line distance in "
      "band, disjoint from every channel, from the "
      "same-line and all same-section tiers, from "
      "every prior diff tier (near20..231239) and "
      "from each other; prior tier counts unchanged; "
      "clauses 527 / amb 70, modalities must326/"
      "mustNot182/may12/should6/shouldNot1, spec "
      "SHA-256 330b51fa... (changelog 80), MUST "
      "lines 300",
      hashlib.sha256(spec_text.encode()).hexdigest()
      == "330b51fa6a9cc4123b6257482e70006b8470a4e098e6"
         "1aa796b46c1f0e20e2f1"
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
          (239, 36890, 10186), (278, 35411, 9754)]
check("partition arithmetic: main universe 58500 = "
      "channel 2899 + thEmit 28 + gated-obj 841 + "
      "gated-surface 6833 + same-line 87 + near 194 "
      "+ dist36 307 + dist720 318 + dist2134 320 + "
      "dist3560 334 + dist61plus 253 + diff tiers "
      "near20..231239 (386+363+350+377+356+378+349+"
      "336+317+362+364+373+357+369+376+346+326+370+"
      "417+386+370+415+369+386+398) + diff-240248 "
      "382 + diff-249258 380 + diff-259268 364 + "
      "diff-269278 353 + beyond278 35411; ambiguous "
      "universe 16080 = channel 1825 + gated-surface "
      "1100 + same-line 23 + near 53 + dist36 87 + "
      "dist720 79 + dist2134 86 + dist3560 74 + "
      "dist61plus 12 + diff tiers near20..231239 "
      "(74+86+114+108+114+98+90+113+139+115+116+94+"
      "103+113+83+118+124+102+80+104+113+73+99+84+"
      "98) + diff-240248 102 + diff-249258 120 + "
      "diff-259268 109 + diff-269278 101 + beyond278 "
      "9754; diff tier list + beyond278 = compiler22 "
      "nothing_diff_section 46086/12741; four tiers "
      "+ beyond278 = compiler72 beyond239 "
      "36890/10186; every existing beyond key keeps "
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
      and sum(m for _n, m, _a in PRIOR_DIFF) + 382 + 380
      + 364 + 353 + 35411 == 46086
      and sum(a for _n, _m, a in PRIOR_DIFF) + 102 + 120
      + 109 + 101 + 9754 == 12741
      and 382 + 380 + 364 + 353 + 35411 == 36890
      and 102 + 120 + 109 + 101 + 9754 == 10186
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
         ("269278", 269, 278)]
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
      "in order for every diff tier near20..269278; "
      "residual beyond278 main 35411 / ambiguous "
      "9754; section-index-missing pairs 0",
      all(part[n] == near[f"main_diff_{n}"]
          and part_amb[n] == near[f"amb_diff_{n}"]
          for n, _lo, _hi in BANDS)
      and len(part_resid) == 35411
      and len(part_amb_resid) == 9754
      and sec_missing == 0)

# --- slice shapes (measured, pinned) ----------------------------
SHAPES = {
    "240248": dict(
        must=165, mustnot=134,
        mdist={240: 43, 241: 49, 242: 53, 243: 43,
               244: 33, 245: 48, 246: 42, 247: 43,
               248: 28},
        mcond=[230, 150, 2, 0],
        mclass2=[(204, 97), (404, 330)], mclass3=[],
        mtop=(("3.6.1", "4.4"), 59), mnsec=65,
        seg=43, aclauses=91,
        adist={240: 24, 241: 2, 242: 14, 243: 7,
               244: 13, 245: 12, 246: 5, 247: 17,
               248: 8},
        acond=[72, 30, 0, 0], aclass2=[], aclass3=[],
        atop=(("3.6.1", "4.4"), 19), ansec=32,
        kinds={"ambPermit": 50, "ambProhib": 40,
               "ambShould": 8, "ambDuty": 4},
        mods={"mustNot": 62, "must": 40}),
    "249258": dict(
        must=166, mustnot=145,
        mdist={249: 44, 250: 42, 251: 58, 252: 44,
               253: 30, 254: 36, 255: 23, 256: 39,
               257: 30, 258: 34},
        mcond=[216, 163, 1, 0],
        mclass2=[(189, 223)], mclass3=[],
        mtop=(("2.6.2", "3.6.1"), 45), mnsec=66,
        seg=41, aclauses=85,
        adist={249: 12, 250: 17, 251: 10, 252: 17,
               253: 6, 254: 11, 255: 7, 256: 11,
               257: 14, 258: 15},
        acond=[70, 49, 0, 1], aclass2=[],
        aclass3=[(6, 82)],
        atop=(("5.6.2", "5.7.6.4"), 18), ansec=33,
        kinds={"ambProhib": 77, "ambPermit": 38,
               "ambShould": 4, "ambDuty": 1},
        mods={"must": 77, "mustNot": 43}),
    "259268": dict(
        must=169, mustnot=116,
        mdist={259: 31, 260: 43, 261: 26, 262: 38,
               263: 36, 264: 54, 265: 33, 266: 33,
               267: 23, 268: 47},
        mcond=[245, 116, 2, 1],
        mclass2=[(204, 86), (331, 413)],
        mclass3=[(475, 417)],
        mtop=(("5.5.1", "5.7.0"), 37), mnsec=64,
        seg=43, aclauses=82,
        adist={259: 7, 260: 10, 261: 6, 262: 14,
               263: 7, 264: 17, 265: 6, 266: 18,
               267: 7, 268: 17},
        acond=[54, 54, 1, 0], aclass2=[(6, 86)],
        aclass3=[],
        atop=(("3.7", "5.2"), 20), ansec=32,
        kinds={"ambPermit": 57, "ambProhib": 44,
               "ambShould": 6, "ambDuty": 2},
        mods={"mustNot": 65, "must": 44}),
    "269278": dict(
        must=159, mustnot=117,
        mdist={269: 28, 270: 43, 271: 19, 272: 44,
               273: 32, 274: 43, 275: 24, 276: 46,
               277: 32, 278: 42},
        mcond=[217, 133, 2, 1],
        mclass2=[(189, 50), (329, 417)],
        mclass3=[(323, 413)],
        mtop=(("3.7", "5.2"), 31), mnsec=70,
        seg=31, aclauses=76,
        adist={269: 9, 270: 10, 271: 7, 272: 21,
               273: 13, 274: 11, 275: 8, 276: 8,
               277: 6, 278: 8},
        acond=[58, 43, 0, 0], aclass2=[], aclass3=[],
        atop=(("2.6.1", "3.6.1"), 27), ansec=23,
        kinds={"ambPermit": 58, "ambProhib": 37,
               "ambShould": 6},
        mods={"mustNot": 64, "must": 37}),
}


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
      "order: shareNothingDiff240248 382, "
      "ambShareNothingDiff240248 102, "
      "shareNothingDiff249258 380, "
      "ambShareNothingDiff249258 120, "
      "shareNothingDiff259268 364, "
      "ambShareNothingDiff259268 109, "
      "shareNothingDiff269278 353, "
      "ambShareNothingDiff269278 101; predicates "
      "and non-vacuity theorems present",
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
          for name, _lo, _hi, _m, _a in TIERS))

# --- adjudication (data from the four slice tests) -------------
def slice_data(name):
    path = os.path.join(
        HERE, f"test_compiler73_k08_{name}.py")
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
    check(f"diff-{_name} adjudication coverage: DESC "
          f"keys = {len(_desc)} slice clauses, "
          f"AMB_DESC keys = {len(_amb_desc)} segments, "
          f"buckets partition {SHAPES[_name]['must']} "
          f"must / {SHAPES[_name]['aclauses']} "
          f"ambiguous-side clauses, every rationale "
          f"names all members (named {_m}/{_a}, "
          f"omissions 0), C exceptions in-group; main "
          f"C 0 / D {_m}, ambiguous C 0 / D {_a}, "
          f"confirmed contradictions 0 in this slice",
          set(_desc) == ({x for p in mpairs[_name]
                          for x in p}
                         | {b for _x, b
                            in apairs[_name]})
          and set(_amb_desc) == {x for x, _b
                                 in apairs[_name]}
          and _d["MAIN_C"] == {} and _d["AMB_C"] == {}
          and _ok_m and (_c_m, _d_m, _named_m)
          == (0, _m, _m)
          and _ok_a and (_c_a, _d_a, _named_a)
          == (0, _a, _a))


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
check("semantic header: round 73 diff-240248 / "
      "249258 / 259268 / 269278 tiers 382/102, "
      "380/120, 364/109, 353/101 enumerated and "
      "adjudicated, gated category fully "
      "partitioned, residual UNADJUDICATED, absence "
      "NOT established, no sorry/axiom/native_decide",
      "round 73" in lean_head
      and all(f"shareNothingDiff{name}CandidatePairs"
              in lean_head
              and f"ambShareNothingDiff{name}"
                  "CandidatePairs" in lean_head
              for name, _lo, _hi, _m, _a in TIERS)
      and "382" in lean_head and "353" in lean_head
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
            "220230", "231239"]
nv_ok = True
for _t in ("192201", "202210", "211219", "220230",
           "231239"):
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
      "disjoint entry (192201..231239 theorems as "
      "before; 240248 theorems name 184191..231239; "
      "249258 also 240248; 259268 also 249258; "
      "269278 also 259268; own-predicate counts "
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
       synth("mustNot", 283, sec=4)]      # 35 diff d273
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
      "diff-259268/diff-269278 tiers fire, "
      "shared-token/mention/may pairs do not; diff "
      "total = tier list + beyond278",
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
      and g["main_diff_section"] == 56
      and g["main_diff_section_beyond20"] == 56
      and g["main_diff_section_beyond34"] == 54
      and g["main_diff_section_beyond44"] == 52
      and g["main_diff_section_beyond54"] == 50
      and g["main_diff_section_beyond63"] == 48
      and g["main_diff_section_beyond71"] == 46
      and g["main_diff_section_beyond79"] == 44
      and g["main_diff_section_beyond86"] == 42
      and g["main_diff_section_beyond95"] == 40
      and g["main_diff_section_beyond104"] == 38
      and g["main_diff_section_beyond112"] == 36
      and g["main_diff_section_beyond121"] == 34
      and g["main_diff_section_beyond130"] == 32
      and g["main_diff_section_beyond139"] == 30
      and g["main_diff_section_beyond151"] == 28
      and g["main_diff_section_beyond161"] == 26
      and g["main_diff_section_beyond169"] == 24
      and g["main_diff_section_beyond176"] == 22
      and g["main_diff_section_beyond183"] == 20
      and g["main_diff_section_beyond191"] == 18
      and g["main_diff_section_beyond201"] == 16
      and g["main_diff_section_beyond210"] == 14
      and g["main_diff_section_beyond219"] == 12
      and g["main_diff_section_beyond230"] == 10
      and g["main_diff_section_beyond239"] == 8
      and g["main_diff_section_beyond278"] == 0)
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
        synth("mustNot", 289, sec=4)]     # 60 diff d279
g2 = ex.share_nothing_near_analysis(cls2, [])
check("synthetic main boundary: distances 240 and "
      "248 in diff-240248, 249 and 258 in "
      "diff-249258, 259 and 268 in diff-259268, "
      "269 and 278 in diff-269278, 239 in "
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
      "diff-near20, distance 279 and "
      "missing-section in beyond278 residual, "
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
      and g2["main_diff_section"] == 59
      and g2["main_diff_section_beyond20"] == 58
      and g2["main_diff_section_beyond34"] == 56
      and g2["main_diff_section_beyond44"] == 54
      and g2["main_diff_section_beyond54"] == 52
      and g2["main_diff_section_beyond63"] == 50
      and g2["main_diff_section_beyond71"] == 48
      and g2["main_diff_section_beyond79"] == 46
      and g2["main_diff_section_beyond86"] == 44
      and g2["main_diff_section_beyond95"] == 42
      and g2["main_diff_section_beyond104"] == 40
      and g2["main_diff_section_beyond112"] == 38
      and g2["main_diff_section_beyond121"] == 36
      and g2["main_diff_section_beyond130"] == 34
      and g2["main_diff_section_beyond139"] == 32
      and g2["main_diff_section_beyond151"] == 30
      and g2["main_diff_section_beyond161"] == 28
      and g2["main_diff_section_beyond169"] == 26
      and g2["main_diff_section_beyond176"] == 24
      and g2["main_diff_section_beyond183"] == 22
      and g2["main_diff_section_beyond191"] == 20
      and g2["main_diff_section_beyond201"] == 18
      and g2["main_diff_section_beyond210"] == 16
      and g2["main_diff_section_beyond219"] == 14
      and g2["main_diff_section_beyond230"] == 12
      and g2["main_diff_section_beyond239"] == 10
      and g2["main_diff_section_beyond278"] == 2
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
check("synthetic ambiguous: ambPermit diff-240248 / "
      "249258 / 259268 / 269278 fire, historical "
      "segment does not, ambProhib pairs with must "
      "in near tier",
      ga["amb_diff_269278"] == [(0, 35)]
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
      and ga["amb_diff_section"] == 28
      and ga["amb_diff_section_beyond20"] == 28
      and ga["amb_diff_section_beyond34"] == 27
      and ga["amb_diff_section_beyond44"] == 26
      and ga["amb_diff_section_beyond54"] == 25
      and ga["amb_diff_section_beyond63"] == 24
      and ga["amb_diff_section_beyond71"] == 23
      and ga["amb_diff_section_beyond79"] == 22
      and ga["amb_diff_section_beyond86"] == 21
      and ga["amb_diff_section_beyond95"] == 20
      and ga["amb_diff_section_beyond104"] == 19
      and ga["amb_diff_section_beyond112"] == 18
      and ga["amb_diff_section_beyond121"] == 17
      and ga["amb_diff_section_beyond130"] == 16
      and ga["amb_diff_section_beyond139"] == 15
      and ga["amb_diff_section_beyond151"] == 14
      and ga["amb_diff_section_beyond161"] == 13
      and ga["amb_diff_section_beyond169"] == 12
      and ga["amb_diff_section_beyond176"] == 11
      and ga["amb_diff_section_beyond183"] == 10
      and ga["amb_diff_section_beyond191"] == 9
      and ga["amb_diff_section_beyond201"] == 8
      and ga["amb_diff_section_beyond210"] == 7
      and ga["amb_diff_section_beyond219"] == 6
      and ga["amb_diff_section_beyond230"] == 5
      and ga["amb_diff_section_beyond239"] == 4
      and ga["amb_diff_section_beyond278"] == 0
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

print(f"RESULT compiler73 K08: share-nothing "
      f"different-section distance-240..248 / "
      f"249..258 / 259..268 / 269..278 tiers main "
      f"382+380+364+353=1479 (C 0 / D 1479) / "
      f"ambiguous 102+120+109+101=432 (C 0 / "
      f"D 432) adjudicated, confirmed contradictions "
      f"0 in these slices; residual different-section "
      f"beyond278 main 35411 / ambiguous 9754 and "
      f"other layers UNADJUDICATED; absence of "
      f"obligation contradiction NOT proven; no "
      f"GA/freeze/completion; {count} checks, "
      f"{len(fails)} failures")
sys.exit(1 if fails else 0)
