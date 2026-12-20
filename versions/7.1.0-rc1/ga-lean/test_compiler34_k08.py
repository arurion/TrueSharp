#!/usr/bin/env python3
"""K08 compiler34: gated-surface df > 54 band tier,
both-backticked sub-tier (main 508 / ambiguous 275).

Compiler33 completed the df 39..54 band tier, leaving
the gated shared-surface residual main 2783 /
ambiguous 374 sharing no df 2..54 dictionary token
(all-df>54 1939/272, mixed df>54 + eligible-df 0..1
123/3, all eligible-df 0..1 721/99; the only
dictionary token above 54 is J:場合, df 68).
Compiler34 adjudicates the both-backticked sub-tier
of the df > 54 band tier of that residual: pairs
sharing a df > 54 surface token (on the current spec
the single token J:場合), sharing no df 2..54 surface
token, no backtick token and no thEmit code, dropped
by candidate generation on its gates, with BOTH sides
backticked -- main 508 (live must x mustNot),
ambiguous 275 (non-historical segment x live
opposite-modality clause).  Alternatives measured on
the compiler33 residual: the whole case-word sharing
set is main 2062 / ambiguous 275, whose
token-less-side remainder is main 1554 / ambiguous 0
(every such main pair coded on at least one side; the
ambiguous token-less remainder is the ambiguous
overflow channel), and the eligible-df 0..1 layer is
main 721 / ambiguous 99 (df 0 only 671/74, the rest
50/25; 53 distinct shared tokens, but a general
enumeration needs the full df 0..1 surface dictionary
-- 1981 such tokens occur in clauses/segments -- and
a new row field, a representation change whose
large-mask decide cost lands on a Lean compile that
already OOM-killed at compiler33).  This sub-tier is
mask-only (the new surfaceBand7Mask inside the
existing overflow mask plus the objTokenCount gate
already in the rows), follows the compiler32
token-less-gate split, and its adjudication load is
10 main mustNot groups / 10 ambiguous segments
despite 783 pairs, close to the established one-round
scale.  The generator enumerates the slice in Lean as
gatedBand7SurfaceCandidatePairs /
ambGatedBand7SurfaceCandidatePairs (separate lists,
candidate generation unchanged; membership is
df-boundary dependent at the lower band edge only,
df 54 -> 55 entering, the band having no upper edge).
The remaining gated residual (main 2275 / ambiguous
99) is then exactly the pairs sharing no df 2..54
dictionary token and not both-backticked sharing a
df > 54 token: the token-less-side case-word
remainder main 1554 / ambiguous 0 plus the
eligible-df 0..1 layer main 721 / ambiguous 99.

Baseline at the start of this track: spec SHA-256
3d62690c433b933f33ec7100edbb1a0de729aef311d3eea78097
de1541dc3e6d (the compiler33 end state), clause count
527 (must 326 / mustNot 182 / may 12 / should 6 /
shouldNot 1), ambiguous segments 70 (ambProhib 24 /
ambPermit 34 / ambDuty 5 / ambShould 7), marked-
segment ambiguous forms 23, gated shared-surface
category main 6833 / ambiguous 1100.  The spec text
itself was not edited in this track; a parallel K05
spec edit landed during the round (spec SHA-256
f2790951e8f6cbf52009e929ba96adf350a32434fd690baeaf9
61ef981f07233) and clause count 527, ambiguous
segments 70, marked-segment forms 23, the band token
and its df, every channel/slice count and this
slice's pair sets were mechanically identical before
and after it (new 0 / gone 0, order included), so no
re-adjudication was needed; the generated tables
were regenerated and synced, the diff being the
spec-hash line only.  If a further parallel spec
edit lands, the integrator must re-check pair-set
movement mechanically before merging (this test pins
the pair sets above).

Adjudication (every pair read via group splitting:
the 80 main must members in 8 thematic buckets, each
of the 10 mustNot groups split into bucket
subclusters; the 89 ambiguous clause members in the
same 8 buckets by clause range, each of the 10
ambiguous segments split likewise; every subcluster
and exception rationale naming all its members,
mechanically checked with zero omissions; C =
complementary/coordinated sides of one mechanism,
D = different action/object sharing only the
df > 54 band token J:場合; confirmed contradictions
0 in this slice): main C 3 / D 505, ambiguous
C 3 / D 272.  Main C: 247 MayLeakAsm lowering
preventing stack-order destruction against 82
unsafe/asm non-0/1 values must not affect normal
semantics; 316 PreserveNativeOutlines adjustments
against 318 MDRP/MIRP round/minimum-distance bits
zero; 475 stab/maxStorage TH073 stop against 507 a
prep/glyf error result is not normal completion.
Ambiguous C: 475 TH073 stop against amb 54/55/57
keep-append/replace TH073 inability readings.
Spot-checked tension points, all D: the same-
mechanism counterparts 70/71 (tape access dynamic
expression / TH044 priority) against 73, 364 (fpgm
asm Graphics State leak) against 82, 122/326 (tie
judgment / TH203 when warning) against 86, 164/307
(SHP batch splitting) against 163/306, 179 (void
implicit return) against 178 and 293 (isFixedPitch
zero-advance) against 272 are not in this slice
(shared backtick tokens tape/asm/.Inner/.Outer/
SLOOP/return/metrics, shared thEmit TH203, or shared
df 2..54 tokens -- earlier channels/tiers); amb
counterparts 456 against amb 57 and 464/465
strict-types annotation against amb 64/66 are
likewise not in this slice (shared backtick tokens
glyph_instr/decl).  39 tape
declaration TH044 priority, 398 stab interval TH044
and 500 point_index TH044 are constant-required
contexts other than the tape index (73); 214 unsafe
RawPoints priority and 259/261 asm depth tracking do
not authorize unsafe/asm values affecting normal
semantics (82); 166 reference-point constraint and
301 contour constraint counting do not duplicate a
static constraint (86); 317 the MDRP/MIRP must twin
of 318 is not in this slice (shared df 2..54 tokens,
an earlier tier); 337 Unknown classification is
unchanged by interval narrowing and no member
reclassifies it; amb 12 zero-polymorphic form, amb
23 sibling tape redeclaration, amb 31 loca format
choice, amb 32 schrage leaf version and amb 38
glyph-name length TH043 do not waive the mustNot
bans they pair with; amb 54/55/57 TH073 readings do
not require the duties they pair with, and 456
auto-remove referencing glyphs is not a partial
removal.  No member duty requires or authorizes the
forbidden action of its group, and no ambiguous
reading requires or authorizes the opposite-modality
clause's forbidden action.

Scope limits, stated plainly: this is one more tier
outside candidate generation, NOT a proof of absence
of obligation contradiction.  The remaining outside
partition (gated shared-surface residual main 2275 /
ambiguous 99: token-less-side case-word remainder
main 1554 / ambiguous 0 and eligible-df 0..1 layer
main 721 / ambiguous 99; share-nothing same-section
main 1726 / ambiguous 391, share-nothing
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
lean = open(LEAN, encoding="utf-8").read()
lean_head = lean[:30000]  # widened compiler50 (header grew)  # widened compiler47 (header grew)  # widened compiler42 (header grew)
pairs = gated_band7["main_pairs"]
mpairs = [(a, b) for a, b, _t in pairs]
apairs = gated_band7["amb_pairs"]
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
    | band6
sdf = analysis["sdf"]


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
    gated_band6_tokenless["main_pairs"])
    for a, b, _t in rows}
prior_amb = {(a, b) for rows in (
    gated["amb_pairs"], gated_band["amb_pairs"],
    gated_band2["amb_pairs"], gated_band3["amb_pairs"],
    gated_band4["amb_pairs"], gated_band5["amb_pairs"],
    gated_band6["amb_pairs"])
    for a, b, _t in rows}
check("main slice 508: live must x mustNot, shared "
      "df > 54 band token (the single token J:場合 "
      "df 68), no shared df 2..54 surface / backtick "
      "token or thEmit code, both sides backticked, "
      "disjoint from every existing channel and the "
      "compiler23/26/27/28/29/30/31/32/33 slices; "
      "clauses 527 / amb 70 unchanged",
      len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and collections.Counter(a["amb_name"]
                              for a in amb)
      == {"ambProhib": 24, "ambPermit": 34,
          "ambDuty": 5, "ambShould": 7}
      and len(mpairs) == 508
      and band7 == {"J:場合"}
      and sdf["J:場合"] == 68
      and sdf["K:グリフ"] == 54
      and all(live(clauses[a]) and live(clauses[b])
              and clauses[a]["modality"] == "must"
              and clauses[b]["modality"] == "mustNot"
              and clauses[a]["obj_tokens"]
              and clauses[b]["obj_tokens"]
              and toks == ["J:場合"]
              and not (clauses[a]["surface_tokens"]
                       & clauses[b]["surface_tokens"]
                       & lower)
              and not (clauses[a]["obj_tokens"]
                       & clauses[b]["obj_tokens"])
              and not (set(clauses[a]["th_emit"])
                       & set(clauses[b]["th_emit"]))
              for (a, b), (_a, _b, toks)
              in zip(mpairs, pairs))
      and not (set(mpairs) & main_channel)
      and not (set(mpairs) & prior_main))
check("amb slice 275: non-historical segment x live "
      "opposite-modality clause, shared df > 54 band "
      "token J:場合, no shared df 2..54 surface / "
      "backtick token or thEmit code, both sides "
      "backticked, disjoint from the ambiguous "
      "channels and prior gated slices",
      len(apair_ids) == 275
      and all(not amb[a]["historical"]
              and live(clauses[b])
              and clauses[b]["modality"]
              == ex.AMB_OPPOSITE[amb[a]["amb_name"]]
              and amb[a]["obj_tokens"]
              and clauses[b]["obj_tokens"]
              and toks == ["J:場合"]
              and not (amb[a]["surface_tokens"]
                       & clauses[b]["surface_tokens"]
                       & lower)
              and not (amb[a]["obj_tokens"]
                       & clauses[b]["obj_tokens"])
              and not (set(amb[a]["th_emit"])
                       & set(clauses[b]["th_emit"]))
              for (a, b), (_a, _b, toks)
              in zip(apair_ids, apairs))
      and not (set(apair_ids) & amb_channel)
      and not (set(apair_ids) & prior_amb))
check("partition arithmetic: gated shared-surface "
      "6833 = compiler23 67 + compiler26 627 + "
      "compiler27 552 + compiler28 552 + compiler29 "
      "505 + compiler30 577 + compiler31 432 + "
      "compiler32 403 + compiler33 335 + compiler34 "
      "508 + residual 2275 (main), 1100 = 95 + 0 + "
      "86 + 91 + 67 + 67 + 17 + 303 + 0 + 275 + 99 "
      "(ambiguous); partition/channel counts unchanged",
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
      - len(mpairs) == 2275
      and 1100 - len(gated["amb_pairs"])
      - len(gated_coded["amb_pairs"])
      - len(gated_band["amb_pairs"])
      - len(gated_band2["amb_pairs"])
      - len(gated_band3["amb_pairs"])
      - len(gated_band4["amb_pairs"])
      - len(gated_band5["amb_pairs"])
      - len(gated_band6["amb_pairs"])
      - len(apair_ids) == 99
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


# The slice is exactly the both-backticked part of
# the compiler33 gated residual sharing a df > 54
# band token; the remaining residual is the
# token-less-side case remainder plus the
# eligible-df 0..1 layer.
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


res33_main, res33_amb = gated_residual(set(), set())
check("slice = both-backticked part of the "
      "compiler33 residual (2783/374) sharing a "
      "df > 54 band token, pair-for-pair; band split "
      "arithmetic main 2062 = compiler34 508 + "
      "token-less-side remainder 1554, ambiguous "
      "275 = 275 + 0",
      len(res33_main) == 2783 and len(res33_amb) == 374
      and {(a, b) for a, b, sh in res33_main
           if set(sh) & band7
           and clauses[a]["obj_tokens"]
           and clauses[b]["obj_tokens"]} == set(mpairs)
      and {(a, b) for a, b, sh in res33_amb
           if set(sh) & band7
           and amb[a]["obj_tokens"]
           and clauses[b]["obj_tokens"]}
      == set(apair_ids)
      and sum(1 for a, b, sh in res33_main
              if set(sh) & band7) == 2062
      and sum(1 for a, b, sh in res33_main
              if set(sh) & band7
              and not (clauses[a]["obj_tokens"]
                       and clauses[b]["obj_tokens"]))
      == 1554
      and sum(1 for a, b, sh in res33_amb
              if set(sh) & band7) == 275)
main_res, amb_res = gated_residual(
    set(mpairs), set(apair_ids))


def residual_class(sh):
    dfs = [sdf.get(t, 0) for t in sh]
    if all(d > 54 for d in dfs):
        return "all_dfgt54"
    if any(d > 54 for d in dfs):
        return "mixed"
    return "all_dfle1"


check("remaining gated residual: main 2275 "
      "(token-less-side case remainder 1554, all coded "
      "on at least one side / eligible-df<=1 721, "
      "eligible df0 only 671) / ambiguous 99 (case "
      "sharing 0, eligible df0 only 74); no pair "
      "shares a df 2..54 dictionary token, and no "
      "both-backticked pair shares a df > 54 token",
      len(main_res) == 2275 and len(amb_res) == 99
      and all(not (set(sh) & lower)
              for _a, _b, sh in main_res + amb_res)
      and collections.Counter(
          residual_class(sh) for _a, _b, sh in main_res)
      == {"all_dfgt54": 1506, "mixed": 48,
          "all_dfle1": 721}
      and collections.Counter(
          residual_class(sh) for _a, _b, sh in amb_res)
      == {"all_dfle1": 99}
      and sum(1 for _a, _b, sh in main_res
              if "J:場合" in sh) == 1554
      and sum(1 for _a, _b, sh in amb_res
              if "J:場合" in sh) == 0
      and all(not (clauses[a]["obj_tokens"]
                   and clauses[b]["obj_tokens"])
              and (coded(clauses[a])
                   or coded(clauses[b]))
              for a, b, sh in main_res
              if "J:場合" in sh)
      and sum(1 for _a, _b, sh in main_res
              if residual_class(sh) == "all_dfle1"
              and all(sdf.get(t, 0) == 0 for t in sh))
      == 671
      and sum(1 for _a, _b, sh in amb_res
              if residual_class(sh) == "all_dfle1"
              and all(sdf.get(t, 0) == 0 for t in sh))
      == 74)
check("slice shape: main 80 must / 10 mustNot, cond "
      "classes [0,0,425,83], same-line 0, same-section "
      "7, coded side must-only 168 / mustNot-only 77 / "
      "both 142 / neither 121, shared band token "
      "J:場合 508, also sharing K:グリフ 0, "
      "multi-token pairs 75; amb 10 segments / 89 "
      "clauses, ambProhib 236 / ambPermit 22 / "
      "ambDuty 9 / ambShould 8, clause coded 153, "
      "multi-token 3; duplicate segments 192=193, "
      "237=238, 379=380, 464=465; amb-in-marked "
      "still 23",
      len({a for a, _b in mpairs}) == 80
      and len({b for _a, b in mpairs}) == 10
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [0, 0, 425, 83]
      and [(a, b) for a, b in mpairs
           if clauses[a]["line"] == clauses[b]["line"]]
      == []
      and [(a, b) for a, b in mpairs
           if clauses[a]["sec_idx"] is not None
           and clauses[a]["sec_idx"]
           == clauses[b]["sec_idx"]]
      == [(78, 82), (122, 163), (301, 306),
          (314, 306), (316, 318), (349, 337),
          (351, 337)]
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
      == (168, 77, 142, 121)
      and collections.Counter(
          t for _a, _b, toks in pairs for t in toks)
      == {"J:場合": 508}
      and sum(1 for a, b in mpairs
              if "K:グリフ" in clauses[a]["surface_tokens"]
              & clauses[b]["surface_tokens"]) == 0
      and sum(1 for a, b in mpairs
              if len(clauses[a]["surface_tokens"]
                     & clauses[b]["surface_tokens"]) > 1)
      == 75
      and len({a for a, _b in apair_ids}) == 10
      and len({b for _a, b in apair_ids}) == 89
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apair_ids)
      == {"ambProhib": 236, "ambPermit": 22,
          "ambDuty": 9, "ambShould": 8}
      and sum(coded(clauses[b]) for _a, b in apair_ids)
      == 153
      and sum(1 for a, b in apair_ids
              if len(amb[a]["surface_tokens"]
                     & clauses[b]["surface_tokens"]) > 1)
      == 3
      and clauses[192]["segment"]
      == clauses[193]["segment"]
      and clauses[237]["segment"]
      == clauses[238]["segment"]
      and clauses[379]["segment"]
      == clauses[380]["segment"]
      and clauses[464]["segment"]
      == clauses[465]["segment"]
      and amb_marked == 23)

# --- Lean enumeration matches Python ---------------------------
def lean_pairs(name):
    m = re.search(name + r"_eq :\s*" + name + r" =\s*"
                  r"(.*?)\s*:=\s*by", lean, re.S)
    return [(int(a), int(b)) for a, b in
            re.findall(r"\((\d+), (\d+)\)", m.group(1))]


check("Lean gatedBand7SurfaceCandidatePairs / "
      "ambGatedBand7SurfaceCandidatePairs literals "
      "(chunked proofs, target 100) equal the Python "
      "slice pair-for-pair, in order; non-vacuity "
      "theorems and predicates present",
      lean_pairs("gatedBand7SurfaceCandidatePairs")
      == mpairs
      and lean_pairs("ambGatedBand7SurfaceCandidatePairs")
      == apair_ids
      and "theorem gated_band7_surface_nonvacuous" in lean
      and "theorem amb_gated_band7_surface_nonvacuous"
      in lean
      and "def gatedBand7SurfaceConflictPair" in lean
      and "def ambGatedBand7SurfaceConflictPair" in lean
      and "def surfaceBand7Mask" in lean)

# --- thematic buckets ------------------------------------------
# Same 8 buckets by clause-index range as
# compiler29/30/31/32/33: lex_type (0-84), selector
# (85-171), scope_decl (172-220), resource_table
# (221-296), phase_when (297-334), stack_call
# (335-400), stab_modify (401-492), diag_helper
# (493-526).
BUCKETS = {
    'lex_type': [26, 27, 28, 37, 39, 47, 70, 71, 78],
    'selector': [122, 164, 166],
    'scope_decl': [179, 192, 193, 194, 195, 198, 199, 202, 203, 214, 218],
    'resource_table': [228, 237, 238, 239, 241, 244, 246, 247, 251, 252, 254, 259, 261, 262, 263, 264, 274, 277, 280, 286, 288, 291, 293],
    'phase_when': [301, 303, 307, 311, 312, 314, 315, 316, 317, 319, 324, 325, 326, 329],
    'stack_call': [349, 351, 360, 362, 364, 369, 371, 374, 379, 380, 391, 398],
    'stab_modify': [404, 409, 410, 456, 464, 465, 475],
    'diag_helper': [500],
}
AMB_BUCKETS = {
    'lex_type': [26, 27, 28, 37, 39, 47, 70, 71, 73, 78, 82],
    'selector': [86, 122, 163, 164, 166],
    'scope_decl': [178, 179, 192, 193, 194, 195, 198, 199, 202, 203, 214, 218],
    'resource_table': [228, 237, 238, 239, 241, 244, 246, 247, 251, 252, 254, 259, 261, 262, 263, 264, 272, 274, 277, 280, 286, 288, 291, 293],
    'phase_when': [301, 303, 306, 307, 311, 312, 314, 315, 316, 317, 318, 319, 324, 325, 326, 329],
    'stack_call': [337, 351, 360, 362, 364, 369, 371, 374, 379, 380, 391, 398],
    'stab_modify': [404, 409, 410, 456, 464, 465, 475],
    'diag_helper': [500, 507],
}
union = sorted({a for a, _b in mpairs})
flat = [x for v in BUCKETS.values() for x in v]
amb_union = sorted({b for _a, b in apair_ids})
amb_flat = [x for v in AMB_BUCKETS.values() for x in v]
check("8 thematic buckets partition the 80 must "
      "members of the main slice and the 89 clause "
      "members of the ambiguous slice",
      len(union) == 80 and sorted(flat) == union
      and len(flat) == len(set(flat))
      and {k: len(v) for k, v in BUCKETS.items()} == {
          "lex_type": 9, "selector": 3,
          "scope_decl": 11, "resource_table": 23,
          "phase_when": 14, "stack_call": 12,
          "stab_modify": 7, "diag_helper": 1}
      and len(amb_union) == 89
      and sorted(amb_flat) == amb_union
      and len(amb_flat) == len(set(amb_flat))
      and {k: len(v) for k, v in AMB_BUCKETS.items()}
      == {"lex_type": 11, "selector": 5,
          "scope_decl": 12, "resource_table": 24,
          "phase_when": 16, "stack_call": 12,
          "stab_modify": 7, "diag_helper": 2})

# --- adjudication (10 mustNot groups; C exceptions named) ---
# Value: (forbidden action, complementary exceptions).
# Every non-exception member is adjudicated in its
# bucket subcluster: no member duty in any bucket
# requires or authorizes the forbidden action.
ADJ = {
73: ('emitting TH044 for a dynamic tape element-access index (only a constant index outside [0, N-1] is TH025); members share 場合 only (70/71 tape-access dynamic-expression and TH044-priority counterparts are not in this slice, shared tape backtick token; 39 tape-length TH044, 398 stab-interval TH044 and 500 point_index TH044 are other constant-required contexts, not the tape index)', {}),
82: ('letting a non-0/1 value generated by unsafe/asm affect normal-code semantics (later behaviour is outside the guarantee); 247 MayLeakAsm lowering preventing stack-order destruction is the complementary asm-containment boundary, the rest share 場合 only (364 fpgm asm Graphics State leak counterpart is not in this slice, shared asm backtick token; 214 unsafe RawPoints priority and 259/261 asm depth tracking do not authorize such an effect)', {'C':[247]}),
86: ('overwriting a duplicate static constraint on the same vertex/axis instead of TH068, or emitting TH203 for the idempotent single-stem alias duplicate; members share 場合 only (122 tie-judgment and 326 TH203-when counterparts are not in this slice, shared .Inner/.Outer backtick tokens and thEmit TH203; 166 reference-point constraint and 301 contour constraint counting do not duplicate a static constraint)', {}),
163: ('emitting SLOOP[] or SHP[1/0] for an edge with zero non-representative points; members share 場合 only (164/307 SHP batch-splitting counterparts are not in this slice, shared SLOOP/SHP backtick tokens)', {}),
178: ('a value-carrying return in a void function or a bare return in a value-returning function instead of TH021; members share 場合 only (179 void implicit-return counterpart is not in this slice, shared return backtick token)', {}),
272: ('emitting the TH201 MetricOverlap warning for a declared zero-width glyph with omitted or geometrically consistent rsb; members share 場合 only, none sets advance/rsb (293 isFixedPitch zero-advance counterpart is not in this slice, shared metrics backtick token)', {}),
306: ('emitting SLOOP[] or SHP[1/0] for an edge with zero non-representative points; members share 場合 only (307/164 SHP batch-splitting counterparts are not in this slice, shared SLOOP/SHP backtick tokens)', {}),
318: ('leaving the round-distance or minimum-distance bit set in MDRP/MIRP under PreserveNativeOutlines (or an MDAP[1] rounding touch instead of MDAP[0]); 316 PreserveNativeOutlines code-generation adjustments are the complementary boundary, the rest share 場合 only (the 317 must twin is not in this slice, shared df 2..54 tokens)', {'C':[316]}),
337: ('changing the Unknown classification, L = G, or guard insertion because interval analysis narrows the runtime range; members share 場合 only, none reclassifies Unknown', {}),
507: ('treating a prep/glyf error result (error return or mid-hinting abort, depending on rasterizer load mode) as normal completion; 475 stab with existing maxStorage TH073 diagnosis-and-stop is the complementary error-handling boundary, the rest share 場合 only', {'C':[475]}),
}
# Ambiguous adjudication (10 segments; group key is
# the segment, members are opposite-modality clauses).
AMB_ADJ = {
12: ('ambDuty reading: zero-polymorphic forms satisfying a unit-typed expectation; the mustNot members share 場合 only, the zero form waives none of their bans', {}),
23: ('ambPermit reading: redeclaring the same tape name in sibling compute blocks (slots not shared, lengths summed, zero-initialized individually); the mustNot members share 場合 only (the 47 non-shared allocation duty is not in this slice, ambPermit pairs against mustNot)', {}),
31: ('ambPermit reading: choosing loca short/long format only when every offset is representable and glyph semantics are identical; the mustNot members share 場合 only', {}),
32: ('ambPermit reading: an alternative/extended internal version (e.g. schrage leaf) allowed only at or below the canonical limit without changing the canonical value; the mustNot members share 場合 only, including 337 Unknown classification unchanged', {}),
38: ('ambShould reading: TH043 for an empty or over-63-byte glyph name, short ASCII names recommended; the mustNot members share 場合 only', {}),
54: ('ambProhib reading: fpgm keep-append with retained prep/glyph FDEF ids overlapping the new function range, or unprovable ids with new functions, is TH073; 475 stab/maxStorage TH073 stop is the complementary TH073 boundary, the rest share 場合 only', {'C':[475]}),
55: ('ambProhib reading: causes not removable by glyph removal mixed into prep/fpgm retention mean no partial removal, TH073; 475 stab/maxStorage TH073 stop is the complementary TH073 boundary, the rest share 場合 only', {'C':[475]}),
57: ('ambProhib reading: fpgm = replace with glyph_instr = keep-append and existing instructions on non-target glyphs is TH073 unless reference is provable; 475 stab/maxStorage TH073 stop is the complementary removal boundary, the rest share 場合 only (456 auto-remove counterpart is not in this slice, shared glyph_instr backtick token)', {'C':[475]}),
64: ('ambProhib reading: a decl annotation is the explicit type, else the initializer inferred type, else no annotation when inference fails; members share 場合 only (464/465 strict-types annotation counterparts are not in this slice, shared decl backtick token)', {}),
66: ('ambProhib reading: the listed inference/type-checking incompleteness cases (unannotated decl mismatch, raw/tz_* delayed projection, untrackable final values, and the rest) are out of scope and type-checking completeness is not claimed; members share 場合 only (464/465 strict-types annotation counterparts are not in this slice, shared decl backtick token)', {}),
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
      "via bucket subclusters (508 pairs, 10 groups), "
      "every rationale naming all its members "
      "(named 508, omissions 0)",
      adj_ok and sum(cats.values()) == 508
      and named == 508,
      f"cats={dict(cats)} subclusters={n_sub}")
check("main adjudication categories snapshot "
      "C 3 / D 505, confirmed contradictions 0 in "
      "this slice",
      cats == {"C": 3, "D": 505}, f"{dict(cats)}")
amb_adj_ok, amb_cats, amb_n_sub, _r, amb_named = \
    adjudicate(apairs, AMB_ADJ, AMB_BUCKETS, 0)
check("amb adjudication covers slice exactly once "
      "via bucket subclusters (275 pairs, 10 "
      "segments), every rationale naming all its "
      "members (named 275, omissions 0)",
      amb_adj_ok and sum(amb_cats.values()) == 275
      and amb_named == 275,
      f"cats={dict(amb_cats)} subclusters={amb_n_sub}")
check("amb adjudication categories snapshot "
      "C 3 / D 272, confirmed contradictions 0 in "
      "this slice",
      amb_cats == {"C": 3, "D": 272}, f"{dict(amb_cats)}")

# --- header accounting -----------------------------------------
check("lean header: compiler34 slice main=508 / "
      "ambiguous=275 enumerated in Lean, gated-surface "
      "residual 0/0 and outside UNADJUDICATED, "
      "absence NOT established, no "
      "sorry/axiom/native_decide",
      "round 34" in lean_head
      and "gatedBand7SurfaceCandidatePairs (main="
      in lean_head
      and "508" in lean_head and "275" in lean_head
      and "fully partitioned" in lean_head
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


fake_analysis = {"surface": ["J:甲"],
                 "surface_band_tokens": ["J:乙"],
                 "surface_band2_tokens": ["J:丙"],
                 "surface_band3_tokens": ["J:丁"],
                 "surface_band4_tokens": ["J:戊"],
                 "surface_band5_tokens": ["J:己"],
                 "surface_band6_tokens": ["J:庚"],
                 "surface_band7_tokens": ["J:辛"]}
cls = [synth("must", surf={"J:辛"}, obj={"a"}),
       synth("mustNot", surf={"J:辛"}, obj={"b"}),
       synth("mustNot", surf={"J:辛"}),
       synth("mustNot", surf={"J:辛", "J:甲"},
             obj={"b"}),
       synth("must", surf={"J:辛"}, th=[7]),
       synth("mustNot", surf={"J:壬"}, obj={"b"}),
       synth("mustNot", surf={"J:辛"}, obj={"a"}),
       synth("mustNot", surf={"J:辛"}, obj={"b"},
             th=[7]),
       synth("must", surf={"J:辛"}, obj={"c"}, th=[7])]
g = ex.gated_band7_surface_analysis(cls, [], fake_analysis)
check("synthetic main: both-backticked band7-sharing "
      "pairs are the slice (coded or not; df 2..5 "
      "token present but unshared still fires); "
      "token-less side (overflow channel / residual "
      "remainder), shared backtick token, shared "
      "thEmit code and unshared band7 token are not",
      [(a, b) for a, b, _t in g["main_pairs"]]
      == [(0, 1), (0, 3), (0, 7), (8, 1), (8, 3),
          (8, 6)])
for tok, tier in (("J:甲", "df 2..5 tier, compiler23/26"),
                  ("J:乙", "df 6..8 tier, compiler27"),
                  ("J:丙", "df 9..11 tier, compiler28"),
                  ("J:丁", "df 12..16 tier, compiler29"),
                  ("J:戊", "df 17..18 tier, compiler30"),
                  ("J:己", "df 19..38 tier, compiler31"),
                  ("J:庚", "df 39..54 tier, compiler32/33")):
    g = ex.gated_band7_surface_analysis(
        [synth("must", surf={tok, "J:辛"}, obj={"a"}),
         synth("mustNot", surf={tok, "J:辛"},
               obj={"b"})],
        [], fake_analysis)
    check(f"synthetic main negative: a pair sharing a "
          f"{tier.split(' tier')[0]} token as well as "
          f"the band7 token is not in the slice "
          f"({tier})",
          g["main_pairs"] == [])
amb_synth = [dict(amb_name="ambPermit", historical=False,
                  th_emit=[], obj_tokens={"x"},
                  surface_tokens={"J:辛"}),
             dict(amb_name="ambProhib", historical=False,
                  th_emit=[], obj_tokens=set(),
                  surface_tokens={"J:辛"})]
g = ex.gated_band7_surface_analysis(
    cls, amb_synth, fake_analysis)
check("synthetic amb: both-backticked band7-sharing "
      "ambiguous pair is the slice; token-less "
      "segment (ambiguous overflow channel) is not",
      [(a, b) for a, b, _t in g["amb_pairs"]]
      == [(0, 1), (0, 3), (0, 6), (0, 7)])
drop_ok, drop_cats, _s, _r, _n = adjudicate(
    [p for p in pairs if p[1] != 507], ADJ, BUCKETS, 1)
drop_ok = drop_ok and sum(drop_cats.values()) == 508
bad_table = dict(ADJ)
bad_table[82] = (ADJ[82][0],
                 {"C": [247, 999999]})
bad_ok, _c, _s, _r, _n = adjudicate(
    pairs, bad_table, BUCKETS, 1)
tampered = {k: list(v) for k, v in BUCKETS.items()}
tampered["lex_type"].remove(26)
buck_ok, _c, _s, _r, _n = adjudicate(
    pairs, ADJ, tampered, 1)
amb_drop_ok, amb_drop_cats, _s, _r, _n = adjudicate(
    [p for p in apairs if p[0] != 66],
    AMB_ADJ, AMB_BUCKETS, 0)
amb_drop_ok = amb_drop_ok \
    and sum(amb_drop_cats.values()) == 275
check("negative controls: dropped main group, "
      "out-of-group named clause, bucket with a "
      "clause removed, and dropped amb segment are "
      "rejected",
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
      "not absorbed; compiler34 gated-surface "
      "df > 54 band tier both-backticked sub-tier "
      "outside candidate generation enumerated in "
      "Lean + adjudicated main 508 / amb 275, main "
      "C 3 / D 505, amb C 3 / D 272, confirmed "
      "contradictions 0 in that slice; "
      "gated-surface residual 0/0 "
      "(token-less-side case remainder 1554/0 + "
      "eligible-df 0..1 layer adjudicated in compiler38) and remaining "
      "outside partition counted in the header and "
      "UNADJUDICATED; absence of contradiction "
      "unproven; no GA/freeze declaration)")
sys.exit(1 if fails else 0)
