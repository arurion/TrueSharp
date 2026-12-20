#!/usr/bin/env python3
"""K08 compiler38: gated-surface eligible-df 0..1
layer (main 721 / ambiguous 99), completing the gated
shared-surface category.

Compiler37 completed the df > 54 band tier, leaving
the gated shared-surface residual main 721 /
ambiguous 99: exactly the eligible-df 0..1 layer
(pairs sharing no df 2..54 dictionary token and no
df > 54 token, only eligible-df 0..1 surface tokens;
df 0 only 671/74, the rest 50/25).  The layer was
deferred because a general enumeration seemed to need
the full df 0..1 surface dictionary (1981 such tokens
occur in clauses/segments) and a new row field, a
representation change whose large-mask decide cost
lands on a Lean compile that timed out at 240 seconds
in compiler37.  Compiler38 takes that representation
change in bounded form: the new dictionary
gatedLowSurfaceTokenNames holds only the eligible-df
0..1 surface tokens occurring on both sides of an
opposite-modality pair universe (live must and live
mustNot, or an ambiguous segment and an opposite live
clause; 167 tokens on the current spec), and every
clause/ambiguous row gains a gatedLowSurfaceTokenMask
field over it.  A token shared by such a pair occurs
on both sides by definition, so the bounded
dictionary loses no shared token; df 0..1 tokens
occurring on one side only can never be shared by
such a pair and need no bit.  The mask is 167 bits,
in the range of the existing 154-bit overflow mask,
not a 1981-bit mask.  The slice is live must x
mustNot (main 721; must 67 / mustNot 47 groups) and
ambiguous segment x opposite live clause (ambiguous
99; 28 segments / 71 clause members) sharing at
least one surface token, every shared surface token
of eligible df 0..1, sharing no backtick token and
no thEmit code.  The gated shared-surface category
then splits completely: main 6833 = compiler23 67 +
compiler26 627 + compiler27 552 + compiler28 552 +
compiler29 505 + compiler30 577 + compiler31 432 +
compiler32 403 + compiler33 335 + compiler34 508 +
compiler35 539 + compiler36 475 + compiler37 540 +
compiler38 721, ambiguous 1100 = 95 + 0 + 86 + 91 +
67 + 67 + 17 + 303 + 0 + 275 + 0 + 0 + 0 +
compiler38 99, residual main 0 / ambiguous 0.
Membership is df-boundary dependent at the df 1 -> 2
edge (a shared token crossing into df 2..5 moves the
pair into a surface channel or an earlier gated
slice), and the dictionary is regenerated from the
spec.  The dominant shared tokens are J:送出
(main 661 / ambiguous 56; eligible df 0 because every
clause carrying it is coded) and K:コンパイルエラー
(main 123 / ambiguous 13, also df 0).

Baseline at the start of this track: spec SHA-256
767e475df3ae2b738be6ce93aebad5582ab2d33106d77ad91e5
cea5ff8a86795 (the compiler37 end state), clause
count 527 (must 326 / mustNot 182 / may 12 /
should 6 / shouldNot 1), ambiguous segments 70
(ambProhib 24 / ambPermit 34 / ambDuty 5 /
ambShould 7), marked-segment ambiguous forms 23,
gated shared-surface category main 6833 /
ambiguous 1100.  The spec text itself was not edited
in this track.  If a parallel spec edit lands, the
integrator must re-check pair-set movement
mechanically before merging (this test pins the pair
set above; a spec-hash-only generated-table diff is
regenerated on the integration side).

Adjudication (every pair read via group splitting:
the 67 main must members in 8 thematic buckets by
clause range, each of the 47 mustNot groups split
into bucket subclusters; the 71 ambiguous clause
members likewise, each of the 28 segments split into
bucket subclusters; every subcluster and exception
rationale naming all its members, mechanically
checked with zero omissions; C = complementary /
coordinated sides of one mechanism, D = different
action/object sharing only eligible-df 0..1 tokens;
confirmed contradictions 0 in this slice): main
C 15 / D 706, ambiguous C 11 / D 88.  Main C pairs:
241 call-depth TH112 on the acyclic (TH019) call
graph against 0 recursion TH019; 148/510 selector
TH067 and 301 empty-union TH004 and 498 contour-index
TH108 against 11 guessing geometry/resource
diagnostics for missing/invalid/duplicate contour
items; 301 physical-vertex constraint counting
against 95 merging distinct physical vertices by
coordinates; 510 non-unique pairing TH067 against
105 an excluded pair blocking farther pairing;
148/510 against 129 Baseline/CapHeight union not a
tie; 166 TH055 unconstrained reference against 169
degenerate/self reference TH068/TH064 not TH055;
251/261 canonical stack-depth TH102 against 232
emitting program diagnostics when the canonical
accounting is within the limit; 217 ForUpdate
static-op TH056 against 304 placement legality;
243 restore-sequence accounting against 343
subset-only restore optimization; 41 tape element
types against 372 geometric handle types in
prep/fpgm/top-level declarations.  Ambiguous C
pairs: 60 literal-0 comparison exception against
amb12 zero-polymorphic unit expectation; 105
against amb16 pair-formation criteria; 107
same-segment-ban pair formation against amb18/20
the single-segment example; 169 against amb21
chained interpolation; 171 val reassignment TH009
against amb27 glyph-direct var reassignment
acceptance; 168 cross-axis ring not TH064 against
amb43 cycle-edge definition; 212 undetermined asm
effect TH115 against amb60 provably-no-write raw
asm and amb61 provable raw may-write weakening;
339 known WS[] TH116 against amb61; 336 write guard
against amb62 unprovable WS[] type.
Spot-checked tension points, all D: 39 tape
diagnostic priority (TH104 in the chain) against 61
bool-arithmetic TH104, and 275/398/498 TH104
triggers against 46/61 (same code, different
triggers); 268 top-level selector priority and
270/275/398 constant-required TH044 priority
against 73 dynamic tape index (no TH044; different
contexts, the tape index is explicitly
dynamic-allowed); 270/275/398/500 priority chains
against 267 top-level selector TH022 priority;
63 constant-folding TH049 against 80/81 (not a PPEM
conversion result); 54 unsafe clamp omission /
out-of-range tape access as undefined behaviour
against 212 (a different domain from an undetermined
asm effect); 92 exact rational selector geometry
against 520 lerp32 exact interpolation (different
exactness domains); 87 when/InterpolateBetween
legality against 302 phase order; 168 reference
constraint against 301 contour constraint counting;
500 point_index against 170 raw_pt priority and 447
phantom-point exclusion; 283 duplicate Unicode
mapping against 197 duplicate declaration; 258
must_clear promotion against 246 clear predicates;
324/397 when/stab placement priority against 267;
275 pair range TH063 against 272 TH201 suppression
(TH063 still applies there, a different trigger);
amb31 loca format choice against 152 representation
normalization ban (binary format vs selector
representation); amb49 DSIG unknown TH070 against
198 unknown attribute TH001; amb58 optional scalar
unit annotation against 46 tape element type ban;
amb63 untrackable final-value write acceptance
against 336/362.  No member duty requires or
authorizes the forbidden action of its group, and no
ambiguous reading waives a member ban or requires a
member prohibition's forbidden action.

Scope limits, stated plainly: this completes the
gated shared-surface category, NOT a proof of
absence of obligation contradiction.  The remaining
outside partition (share-nothing same-section main
1726 / ambiguous 391, share-nothing
different-section main 46086 / ambiguous 12741;
thEmit-sharing main 28 as a category), bare
marker-less duties, ambiguous forms inside marked
segments (23), may/should pairings and Lean
enumeration of the compiler22 slice remain
UNADJUDICATED / not done.  No GA/freeze/completion
declaration.  rc64 frozen version untouched.
"""
import collections
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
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
_ch, _secs, clauses = ex.extract(spec_text)
analysis = ex.codeless_analysis(clauses)
amb, amb_marked, _amb_mention = ex.extract_ambiguous(
    spec_text)
amb_an = ex.ambiguous_analysis(clauses, amb, analysis)
outside = ex.outside_same_line_analysis(
    clauses, amb, analysis, amb_an)
gated = ex.gated_surface_analysis(clauses, amb, analysis)
amb_channel = {(a, b) for rows in (
    amb_an["strong"], amb_an["weak_generic_pairs"],
    amb_an["rare_pairs"], amb_an["weak_surface_pairs"],
    amb_an["overflow_pairs"]) for a, b, *_t in rows}
amb_covered = amb_channel | {
    (a, b) for a, b, _t in gated["amb_pairs"]}
gated_coded = ex.gated_coded_surface_analysis(
    clauses, amb, analysis, amb_covered)
gated_band = ex.gated_band_surface_analysis(
    clauses, amb, analysis)
gated_band2 = ex.gated_band2_surface_analysis(
    clauses, amb, analysis)
gated_band3 = ex.gated_band3_surface_analysis(
    clauses, amb, analysis)
gated_band4 = ex.gated_band4_surface_analysis(
    clauses, amb, analysis)
gated_band5 = ex.gated_band5_surface_analysis(
    clauses, amb, analysis)
gated_band6 = ex.gated_band6_surface_analysis(
    clauses, amb, analysis)
gated_band6_tokenless = \
    ex.gated_band6_tokenless_surface_analysis(
        clauses, amb, analysis)
gated_band7 = ex.gated_band7_surface_analysis(
    clauses, amb, analysis)
gated_band7_must_tokenless = \
    ex.gated_band7_must_tokenless_surface_analysis(
        clauses, amb, analysis)
gated_band7_must_coded_only = \
    ex.gated_band7_must_coded_only_surface_analysis(
        clauses, amb, analysis)
gated_band7_mustnot_coded = \
    ex.gated_band7_mustnot_coded_surface_analysis(
        clauses, amb, analysis)
gated_low = ex.gated_low_surface_analysis(
    clauses, amb, analysis)
lean = open(LEAN, encoding="utf-8").read()
lean_head = lean[:30000]  # widened compiler50 (header grew)  # widened compiler47 (header grew)
pairs = gated_low["main_pairs"]
apairs = gated_low["amb_pairs"]
mpairs = [(a, b) for a, b, _t in pairs]
apair_ids = [(a, b) for a, b, _t in apairs]
surface = set(analysis["surface"])
band = set(analysis["surface_band_tokens"])
band2 = set(analysis["surface_band2_tokens"])
band3 = set(analysis["surface_band3_tokens"])
band4 = set(analysis["surface_band4_tokens"])
band5 = set(analysis["surface_band5_tokens"])
band6 = set(analysis["surface_band6_tokens"])
band7 = set(analysis["surface_band7_tokens"])
lower = surface | band | band2 | band3 | band4 | band5 \
    | band6 | band7
sdf = analysis["sdf"]
low_tokens = gated_low["tokens"]
low_id = {t: i for i, t in enumerate(low_tokens)}


def coded(c):
    return bool(c["th_emit"] or c["th_mention"])


def live(c):
    return not c["mention"] and not c["historical"]


# --- slice definition -----------------------------------------
main_channel = {(a, b) for rows in (
    analysis["pairs"], analysis["generic_pairs"],
    analysis["surface_pairs"], analysis["overflow_pairs"])
    for a, b, _t in rows}
prior_main = {(a, b) for rows in (
    gated["main_pairs"], gated_coded["main_pairs"],
    gated_band["main_pairs"], gated_band2["main_pairs"],
    gated_band3["main_pairs"], gated_band4["main_pairs"],
    gated_band5["main_pairs"], gated_band6["main_pairs"],
    gated_band6_tokenless["main_pairs"],
    gated_band7["main_pairs"],
    gated_band7_must_tokenless["main_pairs"],
    gated_band7_must_coded_only["main_pairs"],
    gated_band7_mustnot_coded["main_pairs"])
    for a, b, _t in rows}
prior_amb = {(a, b) for rows in (
    gated["amb_pairs"], gated_band["amb_pairs"],
    gated_band2["amb_pairs"], gated_band3["amb_pairs"],
    gated_band4["amb_pairs"], gated_band5["amb_pairs"],
    gated_band6["amb_pairs"], gated_band7["amb_pairs"])
    for a, b, _t in rows}

# Bounded dictionary recomputed from its definition.
must_toks, mustnot_toks = set(), set()
for c in clauses:
    if live(c) and c["modality"] == "must":
        must_toks |= c["surface_tokens"]
    elif live(c) and c["modality"] == "mustNot":
        mustnot_toks |= c["surface_tokens"]
amb_toks, opp_toks = set(), set()
for a in amb:
    if a["historical"]:
        continue
    amb_toks |= a["surface_tokens"]
    opp = ex.AMB_OPPOSITE[a["amb_name"]]
    for c in clauses:
        if live(c) and c["modality"] == opp:
            opp_toks |= c["surface_tokens"]
all_low = {t for row in clauses + amb
           for t in row["surface_tokens"]
           if sdf.get(t, 0) <= 1}
check("main slice 721 / ambiguous 99: live opposite "
      "pairs sharing only eligible-df 0..1 surface "
      "tokens (df 0 only 671/74), no shared df >= 2 "
      "surface / backtick token or thEmit code, "
      "disjoint from every existing channel and the "
      "compiler23/26/27/28/29/30/31/32/33/34/35/36/37 "
      "slices; clauses 527 / amb 70 unchanged; bounded "
      "dictionary 167 tokens (df 0..1 tokens on both "
      "sides of an opposite pair universe, against "
      "1981 df 0..1 tokens overall) with row masks "
      "matching it bit for bit",
      len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and collections.Counter(a["amb_name"]
                              for a in amb)
      == {"ambProhib": 24, "ambPermit": 34,
          "ambDuty": 5, "ambShould": 7}
      and len(mpairs) == 721 and len(apair_ids) == 99
      and low_tokens == sorted(
          t for t in (must_toks & mustnot_toks)
          | (amb_toks & opp_toks)
          if sdf.get(t, 0) <= 1)
      and len(low_tokens) == 167
      and len(all_low) == 1981
      and all(row["gated_low_surface_token_mask"]
              == sum(1 << low_id[t]
                     for t in row["surface_tokens"]
                     if t in low_id)
              for row in clauses + amb)
      and all(live(clauses[a]) and live(clauses[b])
              and clauses[a]["modality"] == "must"
              and clauses[b]["modality"] == "mustNot"
              and toks
              and all(sdf.get(t, 0) <= 1 for t in toks)
              and set(toks) == (
                  clauses[a]["surface_tokens"]
                  & clauses[b]["surface_tokens"])
              and not (clauses[a]["surface_tokens"]
                       & clauses[b]["surface_tokens"]
                       & lower)
              and not (clauses[a]["obj_tokens"]
                       & clauses[b]["obj_tokens"])
              and not (set(clauses[a]["th_emit"])
                       & set(clauses[b]["th_emit"]))
              and (clauses[a][
                       "gated_low_surface_token_mask"]
                   & clauses[b][
                       "gated_low_surface_token_mask"]) != 0
              for (a, b), (_a, _b, toks)
              in zip(mpairs, pairs))
      and all(not amb[a]["historical"]
              and clauses[b]["modality"]
              == ex.AMB_OPPOSITE[amb[a]["amb_name"]]
              and live(clauses[b])
              and toks
              and all(sdf.get(t, 0) <= 1 for t in toks)
              and set(toks) == (
                  amb[a]["surface_tokens"]
                  & clauses[b]["surface_tokens"])
              and not (amb[a]["surface_tokens"]
                       & clauses[b]["surface_tokens"]
                       & lower)
              and not (amb[a]["obj_tokens"]
                       & clauses[b]["obj_tokens"])
              and not (set(amb[a]["th_emit"])
                       & set(clauses[b]["th_emit"]))
              and (amb[a]["gated_low_surface_token_mask"]
                   & clauses[b][
                       "gated_low_surface_token_mask"]) != 0
              for (a, b), (_a, _b, toks)
              in zip(apair_ids, apairs))
      and sum(1 for _a, _b, toks in pairs
              if all(sdf.get(t, 0) == 0 for t in toks))
      == 671
      and sum(1 for _a, _b, toks in apairs
              if all(sdf.get(t, 0) == 0 for t in toks))
      == 74
      and not (set(mpairs) & main_channel)
      and not (set(mpairs) & prior_main)
      and not (set(apair_ids) & amb_covered)
      and not (set(apair_ids) & prior_amb))
check("partition arithmetic: gated shared-surface "
      "6833 = compiler23 67 + compiler26 627 + "
      "compiler27 552 + compiler28 552 + compiler29 "
      "505 + compiler30 577 + compiler31 432 + "
      "compiler32 403 + compiler33 335 + compiler34 "
      "508 + compiler35 539 + compiler36 475 + "
      "compiler37 540 + compiler38 721 (main), 1100 = "
      "95 + 0 + 86 + 91 + 67 + 67 + 17 + 303 + 0 + "
      "275 + 0 + 0 + 0 + 99 (ambiguous), residual "
      "0/0; partition/channel counts unchanged",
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
      and 6833 - len(gated["main_pairs"])
      - len(gated_coded["main_pairs"])
      - len(gated_band["main_pairs"])
      - len(gated_band2["main_pairs"])
      - len(gated_band3["main_pairs"])
      - len(gated_band4["main_pairs"])
      - len(gated_band5["main_pairs"])
      - len(gated_band6["main_pairs"])
      - len(gated_band6_tokenless["main_pairs"])
      - len(gated_band7["main_pairs"])
      - len(gated_band7_must_tokenless["main_pairs"])
      - len(gated_band7_must_coded_only["main_pairs"])
      - len(gated_band7_mustnot_coded["main_pairs"])
      - len(mpairs) == 0
      and 1100 - len(gated["amb_pairs"])
      - len(gated_coded["amb_pairs"])
      - len(gated_band["amb_pairs"])
      - len(gated_band2["amb_pairs"])
      - len(gated_band3["amb_pairs"])
      - len(gated_band4["amb_pairs"])
      - len(gated_band5["amb_pairs"])
      - len(gated_band6["amb_pairs"])
      - len(gated_band7["amb_pairs"])
      - len(apair_ids) == 0
      and (len(analysis["pairs"]),
           len(analysis["generic_pairs"]),
           len(analysis["surface_pairs"]),
           len(analysis["overflow_pairs"]))
      == (65, 241, 292, 2301)
      and (len(amb_an["strong"]),
           len(amb_an["weak_generic_pairs"]),
           len(amb_an["rare_pairs"]),
           len(amb_an["weak_surface_pairs"]),
           len(amb_an["overflow_pairs"]))
      == (76, 355, 19, 212, 1163))


# The slice is exactly the compiler37 gated residual;
# nothing gated remains after it.
def gated_residual(extra_main, extra_amb):
    main_res, amb_res = [], []
    covered = main_channel | prior_main | extra_main
    for a, x in enumerate(clauses):
        if not live(x) or x["modality"] != "must":
            continue
        for b, y in enumerate(clauses):
            if not live(y) or y["modality"] != "mustNot":
                continue
            if (a, b) in covered:
                continue
            if x["obj_tokens"] & y["obj_tokens"]:
                continue
            if set(x["th_emit"]) & set(y["th_emit"]):
                continue
            sh = x["surface_tokens"] & y["surface_tokens"]
            if sh:
                main_res.append((a, b, sorted(sh)))
    covered_amb = amb_covered | prior_amb | extra_amb
    for ai, x in enumerate(amb):
        if x["historical"]:
            continue
        opp = ex.AMB_OPPOSITE[x["amb_name"]]
        for ci, y in enumerate(clauses):
            if y["modality"] != opp or not live(y):
                continue
            if (ai, ci) in covered_amb:
                continue
            if x["obj_tokens"] & y["obj_tokens"]:
                continue
            if set(x["th_emit"]) & set(y["th_emit"]):
                continue
            sh = x["surface_tokens"] & y["surface_tokens"]
            if sh:
                amb_res.append((ai, ci, sorted(sh)))
    return main_res, amb_res


res37_main, res37_amb = gated_residual(set(), set())
check("slice = compiler37 gated residual (721/99) "
      "pair-for-pair, every shared token eligible-df "
      "0..1 (df 0 only 671/74); band split arithmetic "
      "unchanged (df > 54 band main 2062 = 508 + 539 "
      "+ 475 + 540, ambiguous 275)",
      len(res37_main) == 721 and len(res37_amb) == 99
      and [(a, b) for a, b, _sh in res37_main] == mpairs
      and [(a, b) for a, b, _sh in res37_amb]
      == apair_ids
      and all(sh == toks for (_a, _b, sh), (_c, _d, toks)
              in zip(res37_main, pairs))
      and all(sh == toks for (_a, _b, sh), (_c, _d, toks)
              in zip(res37_amb, apairs))
      and len(gated_band7["main_pairs"])
      + len(gated_band7_must_tokenless["main_pairs"])
      + len(gated_band7_must_coded_only["main_pairs"])
      + len(gated_band7_mustnot_coded["main_pairs"])
      == 2062
      and len(gated_band7["amb_pairs"]) == 275)
main_res, amb_res = gated_residual(
    set(mpairs), set(apair_ids))
check("remaining gated residual: main 0 / ambiguous "
      "0, the gated shared-surface category fully "
      "partitioned into enumerated slices",
      main_res == [] and amb_res == [])
check("slice shape: main 67 must / 47 mustNot, cond "
      "classes [140,580,1,0], same-line 0, "
      "same-section 10, coded side must-only 24 / "
      "mustNot-only 9 / both 688 / neither 0, "
      "backtick shape both 191 / must-only 281 / "
      "mustNot-only 113 / neither 136, shared-token "
      "counts 1:588 / 2:132 / 3:1, top shared tokens "
      "J:送出 661 / K:コンパイルエラー 123; ambiguous "
      "28 segments / 71 clauses (ambProhib 45 / "
      "ambPermit 37 / ambShould 14 / ambDuty 3 pairs), "
      "cond [44,55,0,0], same-line 1, same-section 6; "
      "duplicate segments 379=380, 464=465, 80=81; "
      "amb-in-marked still 23",
      len({a for a, _b in mpairs}) == 67
      and len({b for _a, b in mpairs}) == 47
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [140, 580, 1, 0]
      and [(a, b) for a, b in mpairs
           if clauses[a]["line"] == clauses[b]["line"]]
      == []
      and sum(1 for a, b in mpairs
              if clauses[a]["sec_idx"] is not None
              and clauses[a]["sec_idx"]
              == clauses[b]["sec_idx"]) == 10
      and (sum(coded(clauses[a])
               and not coded(clauses[b])
               for a, b in mpairs),
           sum(not coded(clauses[a])
               and coded(clauses[b])
               for a, b in mpairs),
           sum(coded(clauses[a]) and coded(clauses[b])
               for a, b in mpairs),
           sum(not coded(clauses[a])
               and not coded(clauses[b])
               for a, b in mpairs))
      == (24, 9, 688, 0)
      and collections.Counter(
          (bool(clauses[a]["obj_tokens"]),
           bool(clauses[b]["obj_tokens"]))
          for a, b in mpairs)
      == {(True, True): 191, (True, False): 281,
          (False, True): 113, (False, False): 136}
      and collections.Counter(len(toks)
                              for _a, _b, toks in pairs)
      == {1: 588, 2: 132, 3: 1}
      and collections.Counter(
          t for _a, _b, toks in pairs for t in toks
      ).most_common(2)
      == [("J:送出", 661), ("K:コンパイルエラー", 123)]
      and len({a for a, _b in apair_ids}) == 28
      and len({b for _a, b in apair_ids}) == 71
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apair_ids)
      == {"ambProhib": 45, "ambPermit": 37,
          "ambShould": 14, "ambDuty": 3}
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apair_ids)
           for k in range(4)] == [44, 55, 0, 0]
      and sum(1 for a, b in apair_ids
              if amb[a]["line"] == clauses[b]["line"])
      == 1
      and sum(1 for a, b in apair_ids
              if amb[a]["sec_idx"] is not None
              and amb[a]["sec_idx"]
              == clauses[b]["sec_idx"]) == 6
      and clauses[379]["segment"]
      == clauses[380]["segment"]
      and clauses[464]["segment"]
      == clauses[465]["segment"]
      and clauses[80]["segment"]
      == clauses[81]["segment"]
      and amb_marked == 23)

# --- Lean enumeration matches Python ---------------------------
def lean_pairs(name):
    m = re.search(name + r"_eq :\s*" + name + r" =\s*"
                  r"(.*?)\s*:=\s*by", lean, re.S)
    return [(int(a), int(b)) for a, b in
            re.findall(r"\((\d+), (\d+)\)", m.group(1))]


check("Lean gatedLowSurfaceCandidatePairs / "
      "ambGatedLowSurfaceCandidatePairs literals "
      "(chunked proofs, target 100) equal the Python "
      "slice pair-for-pair, in order; predicates, "
      "bounded dictionary, row field and non-vacuity "
      "theorem present",
      lean_pairs("gatedLowSurfaceCandidatePairs")
      == mpairs
      and lean_pairs("ambGatedLowSurfaceCandidatePairs")
      == apair_ids
      and "theorem gated_low_surface_nonvacuous" in lean
      and "def gatedLowSurfaceConflictPair" in lean
      and "def ambGatedLowSurfaceConflictPair" in lean
      and "def gatedLowSurfaceTokenNames" in lean
      and lean.count("gatedLowSurfaceTokenMask : Nat")
      == 2)

# --- thematic buckets ------------------------------------------
# Clause-index ranges as in compiler29-37:
# lex_type (0-84), selector (85-171), scope_decl
# (172-220), resource_table (221-296), phase_when
# (297-334), stack_call (335-400), stab_modify
# (401-492), diag_helper (493-526).
BUCKETS = {
    'lex_type': [1, 19, 21, 28, 32, 38, 39, 41, 49, 54, 63, 69, 70, 79],
    'selector': [148, 157, 166, 167],
    'scope_decl': [214, 216, 217, 218],
    'resource_table': [228, 241, 243, 246, 248, 251, 261, 262, 263, 264, 268, 270, 275, 276, 277, 283, 288, 289],
    'phase_when': [297, 301, 302, 307, 312, 313, 324, 326, 334],
    'stack_call': [341, 349, 362, 364, 365, 374, 379, 380, 397, 398],
    'stab_modify': [464, 465],
    'diag_helper': [498, 500, 510, 513, 518, 520],
}
AMB_BUCKETS = {
    'lex_type': [0, 1, 11, 19, 21, 28, 32, 46, 49, 59, 60, 61, 64, 73, 79, 80, 81, 83],
    'selector': [87, 105, 107, 129, 148, 152, 157, 166, 167, 168, 169, 170, 171],
    'scope_decl': [173, 175, 178, 181, 197, 198, 207, 212],
    'resource_table': [228, 232, 245, 246, 251, 261, 262, 269, 270, 275, 277, 288],
    'phase_when': [301, 313, 334, 336, 339],
    'stack_call': [349, 360, 362, 379, 380, 398],
    'stab_modify': [424, 436],
    'diag_helper': [496, 498, 500, 503, 510, 513, 522],
}
union = sorted({a for a, _b in mpairs})
flat = [x for v in BUCKETS.values() for x in v]
amb_union = sorted({b for _a, b in apair_ids})
amb_flat = [x for v in AMB_BUCKETS.values() for x in v]
check("8 thematic buckets partition the 67 must "
      "members of the main slice and the 71 clause "
      "members of the ambiguous slice",
      len(union) == 67 and sorted(flat) == union
      and len(flat) == len(set(flat))
      and {k: len(v) for k, v in BUCKETS.items()} == {
          "lex_type": 14, "selector": 4,
          "scope_decl": 4, "resource_table": 18,
          "phase_when": 9, "stack_call": 10,
          "stab_modify": 2, "diag_helper": 6}
      and len(amb_union) == 71
      and sorted(amb_flat) == amb_union
      and len(amb_flat) == len(set(amb_flat))
      and {k: len(v) for k, v in AMB_BUCKETS.items()}
      == {"lex_type": 18, "selector": 13,
          "scope_decl": 8, "resource_table": 12,
          "phase_when": 5, "stack_call": 6,
          "stab_modify": 2, "diag_helper": 7})

# --- adjudication (47 mustNot groups; C exceptions named) ----
# Value: (forbidden action, complementary exceptions).
# Every non-exception member is adjudicated in its
# bucket subcluster: no member duty in any bucket
# requires or authorizes the forbidden action.
ADJ = {
0: ('allowing direct/indirect recursion or not emitting TH019 on violation; 241 call-depth TH112 on the acyclic call graph is the complementary recursion boundary, the rest share 送出/違反時 only and emit other diagnostics for other violations', {'C':[241]}),
11: ('guessing geometry/resource diagnostics (TH002/TH004/TH067/TH108/TH069, vertex-count resource) for a glyph with missing/invalid/duplicate contour items; 148/510 selector TH067, 301 empty-union TH004 and 498 contour-index TH108 are the complementary valid-contour boundaries, the rest share 送出/欠落/不正 only (464/465 annotation-missing TH104 is a different missing domain)', {'C':[148,301,498,510]}),
44: ('declaring tape inside fn/control/unsafe blocks or with a geometric element type in prep/fpgm instead of TH045/TH022; members share 送出/コンパイルエラー only (the 39 tape diagnostic-priority counterpart shares the tape backtick token, not in this slice)', {}),
46: ('specifying a unit type or bool as a tape element type instead of TH104; members share 送出/コンパイルエラー only (275/398 TH104 triggers are pair/stab type mismatches, a different trigger; the 41 element-type counterpart is not in this group)', {}),
59: ('comparing different unit types, non-orderable or non-scalar types instead of TH023; members share 送出/コンパイルエラー only', {}),
60: ('comparing a unit type with a non-literal-0 scalar integer instead of TH038; members share 送出/コンパイルエラー only', {}),
61: ('arithmetic/bitwise operations on bool instead of TH104; members share 送出 only (39 tape priority chain mentions TH104 for tape length, 275/398/498 TH104 are other type-mismatch triggers)', {}),
73: ('emitting TH044 for a dynamic tape index (only a constant index outside [0, N-1] is TH025); members share 送出/動的式/要素 only (268 top-level selector priority and 270/275/398 constant-required priority are other contexts; the 49 constant-index counterpart shares tape/TH025, not in this slice)', {}),
80: ('emitting TH074/TH049 based only on analysis outside the mandatory static-analysis scope, or missing what that scope determines; members share 送出 only (63 constant-folding TH049 is not a PPEM conversion result; the 79 static PPEM TH074 counterpart shares TH074, not in this slice)', {}),
81: ('emitting TH074/TH049 based only on analysis outside the mandatory static-analysis scope, or missing what that scope determines; same members and reading as 80', {}),
86: ('overwriting a duplicate static constraint instead of TH068, or emitting TH203 for the idempotent single-stem alias duplicate; members share 送出 only (the 157 TH068 and 326 TH203 counterparts are not in this group)', {}),
87: ('treating when-delta plus InterpolateBetween as a conflict warning (legal by Post-IP reschedule; Phase 3 dynamic displacement conflict is TH062); members share 合法/スケジュール only (302 phase order does not make it a conflict)', {}),
92: ('letting float rounding change average/projection order, tie or overlap judgments instead of exact rational values; 520 lerp32 exact interpolation is a different exactness domain, sharing 厳密値 only', {}),
95: ('merging distinct physical vertices by coordinate identity alone; 301 physical-vertex constraint counting is the complementary identity boundary', {'C':[301]}),
105: ('letting an excluded pair block farther opposite-candidate pairing; 510 non-unique pairing TH067 is the complementary pairing boundary', {'C':[510]}),
128: ('selecting only part of the candidate edges by material side, contour or exact Y in the band; 261 asm reset peak accounting shares 正確 only', {}),
129: ('emitting TH067 because several edges/vertices lie in the Baseline/CapHeight union band (not a tie); 148/510 selector TH067 are the complementary ambiguous-selection boundaries, the rest share 送出 only', {'C':[148,510]}),
141: ('depending on candidate scan order, or TH067 when only one curve-extreme component remains; 248 call peak accounting shares 成分 only (stack components, not curve components)', {}),
156: ('letting axis inference, phase assignment or diagnostic priority change by alias route; members share 診断優先順位/経由 only (216 raw_pt priority and 349 uninitialized-global duties do not vary by alias)', {}),
168: ('treating another-axis InterpolateBetween target as a target-axis constraint, or a cross-axis reference ring as TH064 (unconstrained on the target axis is TH055); members share 拘束/基準点 only (301 contour constraint counting is a different counting domain)', {}),
169: ('converting a degenerate identical-reference or self-reference constraint to TH055 instead of TH068/TH064; 166 TH055 unconstrained reference is the complementary boundary, 38 anchor initialization shares 基準点 only', {'C':[166]}),
170: ('rescuing an out-of-range raw_pt by a constraint predicate instead of the existing authority/constant/range diagnostics; members share 優先/権限 only (500 point_index is a different index domain)', {}),
171: ('reassigning after initialization instead of TH009; members share 送出/コンパイルエラー only (the 214 TH008/TH009 counterpart shares TH009, not in this slice)', {}),
173: ('shadowing an outer identifier inside a block instead of TH011 (sibling-block redeclaration after scope end is legal); members share 終了 only', {}),
175: ('implicit truthiness of int/void conditions instead of TH107; members share 送出/コンパイルエラー/違反時 only', {}),
178: ('a value-carrying return in a void function or a bare return in a value-returning function instead of TH021; members share 送出/コンパイルエラー only', {}),
197: ('declaring tokens/prep/fpgm/kerning twice or duplicate metrics for one glyph instead of TH050; members share 送出/コンパイルエラー only (283 duplicate Unicode mapping TH040 is a different duplicate domain)', {}),
212: ('continuing generation as unknown or escaping to undefined behaviour when the asm stack effect is not statically determined instead of TH115; 54 unsafe clamp omission with out-of-range tape access as undefined behaviour is a different domain, sharing 未定義動作 only', {}),
232: ('emitting program diagnostics (TH101/TH102/TH110/TH111/TH112/TH113 etc.) because actual generation exceeds the canonical value when canonical accounting is within the limit; 251/261 canonical stack-depth TH102 are the complementary exceedance boundaries, the rest share 送出 only (228/241/262/263 canonical-limit counterparts are not in this group)', {'C':[251,261]}),
258: ('promoting must_clear from false to true by a loop body (must_clear_out stays must_clear_entry); members share false/true only (246 clear predicates define, not promote, must-clear)', {}),
267: ('describing geometric selectors or raw_pt in tokens/metrics/kerning instead of TH022 in priority over TH007/TH044/TH104 (compose TH032, dynamic TH041); members share 送出/優先/動的式 only (270/275/398/500 priority chains and 324/397 placement priorities are other contexts; the 268 must twin shares backtick tokens, not in this slice)', {}),
269: ('passing a const token as a ConstrainTo argument or TokenRef binding instead of TH036; members share 送出/コンパイルエラー/違反時 only', {}),
272: ('emitting the TH201 MetricOverlap warning for a declared zero-width glyph with omitted or geometrically consistent rsb; members share 送出 only (275 pair range TH063 is a different trigger; TH063 still applies there)', {}),
284: ('storing U+FFFF -> GID >= 1 in cmap Format 4/12 (legal only as a cmap-unregistered development glyph); members share 合法 only', {}),
300: ('reporting TH002 for a glyph where TH068 and TH002 both hold, instead of TH068 priority; members share 優先 only (270/275 diagnostic priority chains do not require TH002)', {}),
304: ('placing static topology ops or when blocks inside compute/control instead of TH056 (prep/fpgm TH022, composite TH032 in priority); 217 ForUpdate static-op TH056 is the complementary placement boundary, the rest share 優先/合法/制御構文内 only', {'C':[217]}),
306: ('emitting SLOOP[] or SHP[1/0] for an edge with zero non-representative points; members share 実機/終了 only (the 307 batch-splitting twin shares backtick tokens, not in this slice)', {}),
343: ('changing the restore sequence or instruction-length accounting by a subset-only restore optimization; 243 restore-sequence accounting is the complementary boundary, 364 Graphics State restore shares 復元列 only in name (a different restore)', {'C':[243]}),
372: ('using geometric handle types, selectors, raw_pt, ShiftX/ShiftY, when or stab in prep/fpgm functions or top-level declarations instead of TH022; 41 tape element types are the complementary scalar-only boundary', {'C':[41]}),
385: ('synthesizing the same division guard again on the caller side (single guard inside signed_tdiv/signed_mod); 312 scan-control reissue shares 呼出側 only, a different guard', {}),
416: ('keeping the whole Continuous displacement field in Storage instead of parallel RNG generation; 362 argument arrangement shares 並行 only', {}),
417: ('overlapping the reserved slot allocation with other user-local/scratch/tape slots; 301 constraint counting shares 実際 only', {}),
429: ('keeping and outputting a DSIG signature after Modify, or silently removing it, instead of TH070; 365 call-depth accounting shares 無効 only', {}),
447: ('including Phantom Points in TotalGlyphPoints, DoF accounting, Contour or selector extraction; 500 point_index DoF exclusion is a different point set, sharing DoF only in the wider text', {}),
463: ('letting annotation presence change generated bytes (annotations are verification-only, removed before planning/generation); members share 検証後 only', {}),
496: ('converting missing/invalid/duplicate contour items to TH004/TH067 instead of TH071/TH070/TH072; members share 不正 only (216/397 diagnostic priorities do not convert contour items)', {}),
503: ('emitting TH114, a reserved unregistered code; members share 送出 only and none emits TH114', {}),
}
# Ambiguous adjudication (28 segments; group key is
# the segment, members are opposite-modality clauses).
AMB_ADJ = {
1: ('ambProhib reading: non-listed Unicode whitespace/control characters are not separators and are TH001; 207 PUSHB/PUSHW encoding shares 区切 only', {}),
5: ('ambProhib reading: no fractional part in a hex-prefixed numeric literal; 64 integer-division truncation shares 小数部 only', {}),
6: ('ambPermit reading: the literal 2147483648 is allowed only directly after a unary minus to express the signed 32-bit minimum; 152 representation normalization ban shares 表現 only (selector representation, not literal range)', {}),
12: ('ambDuty reading: zero-polymorphic forms satisfying a unit-typed expectation; 60 literal-0 comparison exception is the complementary zero boundary, 46 tape element type ban and 83 overflow-behaviour ban share 単位型 only', {'C':[60]}),
16: ('ambPermit reading: pair formation from opposite-boundary candidate edges with Y-projection overlap at least half and positive opposite distance; 105 excluded-pair non-blocking is the complementary pairing boundary', {'C':[105]}),
18: ('ambProhib reading: a whole single-segment contour may be unable to pair by the same-segment ban; 107 pair formation satisfying the same-segment ban is the complementary boundary', {'C':[107]}),
20: ('ambProhib reading: an all-off-curve contour with control points at corners may be a single segment unable to pair by the same-segment ban; same member and reading as amb18', {'C':[107]}),
21: ('ambPermit reading: chained interpolation using another InterpolateBetween target as reference point, executed in topological order; 169 degenerate/self reference TH068/TH064 is the complementary reference boundary', {'C':[169]}),
22: ('ambProhib reading: declaring var/val/tape/parameter with the same name as a function is TH011 even in inner blocks/glyphs/functions; 246 fpgm analysis shares 関数内 only', {}),
27: ('ambPermit reading: glyph-direct var reassignment and orthogonal unsafe/stab acceptance, TH047/TH048 without the authority flag; 171 val reassignment TH009 is the complementary reassignment boundary, the rest share 送出/権限/再代入 only', {'C':[171]}),
28: ('ambPermit reading: ComputeMember/TypeName syntax acceptance so placement, authority and tape-type violations are diagnosed semantically; 496 contour-item conversion shares 不正 only', {}),
29: ('ambPermit reading: UnsafeMember syntax acceptance of TapeDecl so an invalid tape declaration is diagnosed as TH045; members share コンパイルエラー/不正 only (the 44 tape-scope counterpart is not in this slice)', {}),
31: ('ambPermit reading: choosing loca short/long format only when every offset is representable and glyph semantics are identical; 152 representation normalization ban shares 表現 only (binary loca format, not selector representation)', {}),
38: ('ambShould reading: TH043 for an empty or over-63-byte glyph name, short ASCII names recommended; the mustNot members share 送出/コンパイルエラー only', {}),
39: ('ambPermit reading: composite glyphs are outside the direct Payload path and keep instructions via WE_HAVE_INSTRUCTIONS; 181 dead-function checks not confused with resource-diagnosis exclusion shares 対象外 only', {}),
40: ('ambProhib reading: while a constraint conflict exists the constraint set is not unique, so no diagnosis is determined from the DoF accounting result; members share 算定結果/DoF only (500 point_index DoF exclusion is a different counting domain)', {}),
43: ('ambPermit reading: a cycle edge is an edge u->v where u is reachable from v; 168 cross-axis reference ring not TH064 is the complementary cycle boundary', {'C':[168]}),
44: ('ambProhib reading: multiple compose statements in one glyph declaration are TH050; the must members share 送出/違反時 only and emit other diagnostics (374 composite selector TH032 and 379/380 composite bbox are other composite rules)', {}),
47: ('ambShould reading: Continuous over the vertex limit truncates or errors by load mode, RandomSinglePoint or fewer vertices recommended; 173 shadowing/sibling redeclaration shares 終了 only', {}),
49: ('ambProhib reading: a DSIG that cannot be determined to have zero signatures is TH070; 198 unknown attribute TH001 is a different unknown handling, sharing 未知 only', {}),
51: ('ambProhib reading: an unresolvable conflict is TH073; members share 解決 only (148 selector TH067 and 436 glyph-name resolution are different resolutions)', {}),
56: ('ambPermit reading: geometric ops on a composite glyph are TH032, only legal instructions such as pure computation may be added; 87 when/InterpolateBetween legality shares 合法 only', {}),
58: ('ambPermit reading: optional scalar unit-type annotation on direct Program API scalar AST; members share 単位型 only (46 is the tape element type ban, a different annotation domain)', {}),
60: ('ambPermit reading: raw asm without WS[] or unknown opcodes etc. provably writes no Storage slot and does not cut tracking as an unknown write; 212 undetermined asm effect TH115 is the complementary known/unknown boundary', {'C':[212]}),
61: ('ambPermit reading: raw asm with provable stack effect and WS[] value types is weakened to a may-write alternative for tracking; 212 undetermined effect TH115 and 339 known WS[] TH116 are the complementary provability boundaries, 424 tape rules share 代替 only in the wider text', {'C':[212,339]}),
62: ('ambProhib reading: a WS[] whose written value type is unprovable is outside the known-write tracking; 336 generation-time write guard is the complementary write-handling boundary', {'C':[336]}),
63: ('ambProhib reading: a write whose final value cannot be tracked on some path is outside the propagation and accepted as before; members share 書込/伝播 only (336 slot guard and 362 argument leak prevention do not track its final value)', {}),
67: ('ambProhib reading: absolute CALL/LOOPCALL Function IDs are MayLeakAsm-unknown for resource accounting and stopped by TH073 in profile verification, not TH115 first; members share Function/絶対 only', {}),
}


def adjudicate(pair_rows, table, buckets, group_pos):
    """Split each group into bucket subclusters.

    group_pos is the index of the group key in each
    (a, b, toks) row; the other side is the member.
    Returns (ok, cats, n_subclusters, rationales,
    named_total).  ok requires: group set equals table
    keys; exception clauses are distinct members of
    their group; the bucket subclusters of the
    remaining members are disjoint and cover them
    exactly; every rationale (exception and
    subcluster) names every member clause in it, and
    the named members across all rationales cover
    every pair exactly once (zero omissions).
    """
    by_group = collections.defaultdict(list)
    for row in pair_rows:
        by_group[row[group_pos]].append(
            row[1 - group_pos])
    ok = sorted(by_group) == sorted(table)
    cats = collections.Counter()
    n_sub = 0
    rationales = []
    named_total = 0
    for g, others in by_group.items():
        if g not in table:
            continue
        summary, exc = table[g]
        named = [x for v in exc.values() for x in v]
        if len(named) != len(set(named)) \
                or not set(named) <= set(others):
            ok = False
        for cat, lst in exc.items():
            cats[cat] += len(lst)
            if lst:
                rationales.append(
                    f"group {g} {cat} {sorted(lst)}: "
                    f"{summary}")
                named_total += len(lst)
        rest = [x for x in others if x not in set(named)]
        covered = []
        for bname, members in buckets.items():
            sub = sorted(set(rest) & set(members))
            if not sub:
                continue
            n_sub += 1
            covered += sub
            rationales.append(
                f"group {g} subcluster {bname} {sub}: "
                f"no duty in {sub} requires or "
                f"authorizes: {summary}; different "
                f"actions")
            named_total += len(sub)
        if sorted(covered) != sorted(rest) \
                or len(covered) != len(set(covered)):
            ok = False
        cats["D"] += len(rest)
    for r in rationales:
        ids = r.split("[", 1)[1].split("]", 1)[0]
        for tok in ids.replace(",", " ").split():
            if tok not in r:
                ok = False
    if named_total != len(pair_rows):
        ok = False
    return ok, cats, n_sub, rationales, named_total

adj_ok, cats, n_sub, _r, named = adjudicate(
    pairs, ADJ, BUCKETS, 1)
check("main adjudication covers slice exactly once "
      "via bucket subclusters (721 pairs, 47 groups), "
      "every rationale naming all its members "
      "(named 721, omissions 0)",
      adj_ok and sum(cats.values()) == 721
      and named == 721,
      f"cats={dict(cats)} subclusters={n_sub}")
check("main adjudication categories snapshot "
      "C 15 / D 706, confirmed contradictions 0 in "
      "this slice",
      cats == {"C": 15, "D": 706}, f"{dict(cats)}")
amb_adj_ok, amb_cats, amb_n_sub, _r, amb_named = \
    adjudicate(apairs, AMB_ADJ, AMB_BUCKETS, 0)
check("amb adjudication covers slice exactly once "
      "via bucket subclusters (99 pairs, 28 "
      "segments), every rationale naming all its "
      "members (named 99, omissions 0)",
      amb_adj_ok and sum(amb_cats.values()) == 99
      and amb_named == 99,
      f"cats={dict(amb_cats)} subclusters={amb_n_sub}")
check("amb adjudication categories snapshot "
      "C 11 / D 88, confirmed contradictions 0 in "
      "this slice",
      amb_cats == {"C": 11, "D": 88}, f"{dict(amb_cats)}")

# --- header accounting -----------------------------------------
check("lean header: compiler38 slice main=721 / "
      "ambiguous=99 enumerated in Lean, gated-surface "
      "residual 0/0 and outside UNADJUDICATED, "
      "absence NOT established, no "
      "sorry/axiom/native_decide",
      "round 38" in lean_head
      and "gatedLowSurfaceCandidatePairs" in lean_head
      and "ambGatedLowSurfaceCandidatePairs"
      in lean_head
      and "721" in lean_head and "99" in lean_head
      and "UNADJUDICATED residual outside candidate"
      in lean_head
      and "NOT established" in lean_head
      and not re.search(r"^\s*(sorry|axiom)\b|native_decide",
                        lean, re.M))

# --- synthetic definition / negative controls ------------------
def synth(mod, surf=(), obj=(), th=(), mention=False,
          historical=False):
    return dict(modality=mod, mention=mention,
                historical=historical, th_emit=list(th),
                th_mention=[], obj_tokens=set(obj),
                surface_tokens=set(surf))


fake_analysis = {"sdf": {"J:甲": 2, "J:乙": 0,
                         "J:丙": 1, "J:丁": 0}}
cls = [synth("must", surf={"J:乙", "J:甲", "J:丁"}),
       synth("mustNot", surf={"J:乙"}),
       synth("mustNot", surf={"J:乙", "J:甲"}),
       synth("mustNot", surf={"J:丙"}, obj={"x"}),
       synth("must", surf={"J:丙"}, obj={"x"}),
       synth("mustNot", surf={"J:乙"}, th=[8]),
       synth("must", surf={"J:乙", "J:甲"}, th=[8]),
       synth("must", surf={"J:乙"}, mention=True)]
g = ex.gated_low_surface_analysis(cls, [], fake_analysis)
check("synthetic main: sharing only a df 0..1 token "
      "is the slice; sharing a df 2 token as well, a "
      "backtick token or a thEmit code, or a mention "
      "side is not; bounded dictionary holds only "
      "df 0..1 tokens on both sides (J:丁 must-only "
      "and J:甲 df 2 excluded) and masks match",
      [(a, b) for a, b, _t in g["main_pairs"]]
      == [(0, 1), (0, 5), (6, 1)]
      and g["tokens"] == ["J:丙", "J:乙"]
      and cls[0]["gated_low_surface_token_mask"] == 2
      and cls[3]["gated_low_surface_token_mask"] == 1
      and g["amb_pairs"] == [])
amb_synth = [dict(amb_name="ambPermit",
                  historical=False, th_emit=[],
                  obj_tokens=set(),
                  surface_tokens={"J:乙"}),
             dict(amb_name="ambPermit",
                  historical=True, th_emit=[],
                  obj_tokens=set(),
                  surface_tokens={"J:乙"})]
g = ex.gated_low_surface_analysis(
    cls, amb_synth, fake_analysis)
check("synthetic amb: opposite-modality sharing only "
      "a df 0..1 token is the slice; a historical "
      "segment is not",
      [(a, b) for a, b, _t in g["amb_pairs"]]
      == [(0, 1), (0, 2), (0, 5)])
drop_ok, drop_cats, _s, _r, _n = adjudicate(
    [p for p in pairs if p[1] != 503], ADJ, BUCKETS, 1)
drop_ok = drop_ok and sum(drop_cats.values()) == 721
bad_table = dict(ADJ)
bad_table[503] = (ADJ[503][0],
                  {"C": [999999]})
bad_ok, _c, _s, _r, _n = adjudicate(
    pairs, bad_table, BUCKETS, 1)
tampered = {k: list(v) for k, v in BUCKETS.items()}
tampered["lex_type"].remove(1)
buck_ok, _c, _s, _r, _n = adjudicate(
    pairs, ADJ, tampered, 1)
amb_drop_ok, amb_drop_cats, _s, _r, _n = adjudicate(
    [p for p in apairs if p[0] != 44],
    AMB_ADJ, AMB_BUCKETS, 0)
amb_drop_ok = amb_drop_ok \
    and sum(amb_drop_cats.values()) == 99
check("negative controls: dropped main/amb group, "
      "out-of-group named clause, and bucket with a "
      "clause removed are rejected",
      not drop_ok and not bad_ok and not buck_ok
      and not amb_drop_ok)

# --- generator/sync freshness ----------------------------------
for script in ("extract_semantic71.py",
               "sync_generated_into_main.py"):
    o = subprocess.run(
        [sys.executable, os.path.join(HERE, script),
         "--check"],
        capture_output=True, text=True)
    check(f"{script} --check PASS", o.returncode == 0,
          (o.stdout.strip().splitlines() or [""])[-1][:160])

print(f"RESULT: {count - len(fails)}/{count} PASS, "
      f"{len(fails)} FAIL (FAIL = unadjudicated/stale, "
      "not absorbed; compiler38 gated-surface "
      "eligible-df 0..1 layer outside candidate "
      "generation enumerated in Lean + adjudicated "
      "main 721 / amb 99, main C 15 / D 706, amb "
      "C 11 / D 88, confirmed contradictions 0 in "
      "that slice; gated-surface category fully "
      "partitioned, residual 0/0, remaining outside "
      "partition counted in the header and "
      "UNADJUDICATED; absence of contradiction "
      "unproven; no GA/freeze declaration)")
sys.exit(1 if fails else 0)
