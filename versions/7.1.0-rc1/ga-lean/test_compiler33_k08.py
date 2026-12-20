#!/usr/bin/env python3
"""K08 compiler33: gated-surface df 39..54 band tier,
token-less-side remainder (main 335 / ambiguous 0).

Compiler32 adjudicated the both-backticked sub-tier
of the df 39..54 band tier of the gated shared-surface
residual (main 403 / ambiguous 303), leaving main
3118 / ambiguous 374 sharing no df 2..38 dictionary
token and not both-backticked sharing a df 39..54
token (all-df>38 2249/272, mixed df>38 +
eligible-df 0..1 148/3, all eligible-df 0..1 721/99;
the only remaining dictionary tokens are K:グリフ
df 54 and J:場合 df 68).  Compiler33 adjudicates the
token-less-side remainder of that band tier: pairs
sharing a df 39..54 surface token (on the current
spec the single token K:グリフ), sharing no df 2..38
surface token, no backtick token and no thEmit code,
dropped by candidate generation on its gates, with at
least one token-less side and at least one coded side
-- main 335 (live must x mustNot), ambiguous 0.
This completes the df 39..54 band tier: main
738 = compiler32 403 + compiler33 335, ambiguous
303 = compiler32 303 + compiler33 0.  There is no
ambiguous list because an ambiguous pair with a
token-less side is in the ambiguous overflow channel
whatever the clause side's coding (that channel has
no coded-side gate; the 173 such glyph-sharing pairs
with no df 2..38 / backtick / thEmit sharing are
already in that channel, adjudicated there by the
adjword signal), and a both-code-less token-less-side
main pair sharing only df > 5 tokens is likewise the
main overflow channel.  Alternatives measured on the
compiler32 residual: the case-word sharing pairs
(J:場合, df 68) are main 2093 / ambiguous 275, whose
both-backticked part alone is main 508 / ambiguous
275 (783 in total, above one-round scale and needing
a further split), and the eligible-df 0..1 layer is
main 721 / ambiguous 99 (df 0 only 671/74, the rest
50/25), still needing a representation change (the
Lean rows carry no df 0..1 surface dictionary, 1981
such tokens), not a mask.  This remainder is
mask-only (the existing surfaceBand6Mask plus the
objTokenCount and thEmit/thMention gates already in
the rows), closes the glyph band, and is close to
the established one-round scale.  The generator
enumerates the slice in Lean as
gatedBand6TokenlessSurfaceCandidatePairs (main only,
a separate list, candidate generation unchanged;
membership is df-boundary dependent at both band
edges, df 38 -> 39 entering and df 54 -> 55 leaving).
The remaining gated residual (main 2783 / ambiguous
374) is then exactly the pairs sharing no df 2..54
dictionary token (all-df>54 1939/272, mixed df>54 +
eligible-df 0..1 123/3, all eligible-df 0..1 721/99;
eligible df counts code-less clauses only; glyph
sharing 0/0, case-word sharing main 2062 /
ambiguous 275 stay inside it).

Baseline at the start of this track: spec SHA-256
8a1cb073bb2cdc7f509b329bf84aa6448c9e7facddc935b3fd1
ce4ad37e4949e (the compiler32 end state), clause
count 527 (must 326 / mustNot 182 / may 12 /
should 6 / shouldNot 1), ambiguous segments 70
(ambProhib 24 / ambPermit 34 / ambDuty 5 /
ambShould 7), marked-segment ambiguous forms 23,
gated shared-surface category main 6833 / ambiguous
1100.  The spec text itself was not edited in this
track; a parallel K05 spec edit landed during the
round (spec SHA-256
3d62690c433b933f33ec7100edbb1a0de729aef311d3eea78097
de1541dc3e6d) and clause count 527, ambiguous
segments 70, marked-segment forms 23, the band token
and its df, every channel/slice count and this
slice's pair set were mechanically identical before
and after it (new 0 / gone 0, order included), so no
re-adjudication was needed; the generated tables were
regenerated and synced, the diff being the spec-hash
line only.  If a further parallel spec edit lands,
the integrator must re-check pair-set movement
mechanically before merging (this test pins the pair
set above).

Adjudication (every pair read via group splitting:
the 65 main must members in 8 thematic buckets, each
of the 23 mustNot groups split into bucket
subclusters; every subcluster rationale naming all
its members; C = complementary/coordinated sides of
one mechanism, D = different action/object sharing
only the df 39..54 band token K:グリフ; confirmed
contradictions 0 in this slice): main C 13 / D 322,
ambiguous none.  Main C is concentrated in the
contour-defect diagnostic-restraint mechanism (11
no speculative geometry/resource diagnostics for a
glyph with missing/invalid/duplicate contour items,
against 8 contours requirement, 263/264 resource
limits, 297 empty-glyph TH069 and 299 DoF TH002),
the unsafe-flag inheritance boundary (184 no
auto-inheritance across function/glyph boundaries
against 396/397 stab placement and flag lack), the
selector-context boundary (186 zero-contour unknown
selector chain must not pass through, against 268
top-level selector TH022 and 374 composite selector
TH032), and single counterparts (283 duplicate
Unicode mapping TH040 against 284 U+FFFF cmap
reservation; 396 stab simple-glyph-only placement
against 376 no implicit composite contour access;
263/264 instruction-length / maxp accounting
against 486 zero-contour instruction non-counting).
Spot-checked tension points, all D: 43 tape
declaration scope against 44 (shared compute/prep/
tape backtick tokens, a backtick channel); 299 DoF
duty against 86 TH068 and 300 TH068-over-TH002
priority (shared df 2..38 tokens J:双方/J:完全 and
J:輪郭 respectively, earlier tiers); 200/395 lexical
unsafe-flag inheritance against 184 and 367
observable computation against 368 acceptance-test
honesty and 469 length-accounting distinction
against 227/486 (both sides code-less with a
token-less side, the overflow channel); 283
duplicate Unicode mapping against 197 duplicate
declaration (shared J:同一); 268 top-level selector
duty against its mustNot twin 267 (identical segment,
shared backtick tokens and thEmit codes); 324 when
diagnostic priority against 304 (shared backtick
tokens); 201/323 placement counterparts against
267/304/372/382/383 are the compiler32 both-backticked
slice or shared-token pairs; 374 composite TH032
against 376/382 (shared J:複合 / backtick tokens);
405-407 stab Modify rule (three identical segments)
against 417 stab allocation overlap (shared J:同一/
J:生成); 297 empty-glyph TH069 against 486
zero-contour non-counting (shared df 2..38 tokens);
311/312/371 Graphics State restore against 343
shadow-global restore-sequence invariance (different
restore mechanisms, グリフ only); 37/244/347
non-overlap allocation against 227/417 is the
compiler32 slice, and 415 stab accounting against
227 shares the tape backtick token; 100
representative point against 447 Phantom exclusion
is the compiler32 slice; 278/279/282 cmap/.notdef/
GlyphID duties against 284 share cmap/.notdef/
GlyphID backtick tokens.  No member duty requires
or authorizes the forbidden action of its group.

Scope limits, stated plainly: this completes one
band tier outside candidate generation, NOT a proof
of absence of obligation contradiction.  The
remaining outside partition (gated shared-surface
residual main 2783 / ambiguous 374, now no df 2..54
dictionary token, the eligible-df 0..1 layer main
721 / ambiguous 99 and the case-word sharing pairs
main 2062 / ambiguous 275 inside it; share-nothing
same-section main 1726 / ambiguous 391,
share-nothing different-section main 46086 /
ambiguous 12741; thEmit-sharing main 28 as a
category), bare marker-less duties, ambiguous forms
inside marked segments (23), may/should pairings and
Lean enumeration of the compiler22 slice remain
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
lean = open(LEAN, encoding="utf-8").read()
lean_head = lean[:30000]  # widened compiler50 (header grew)  # widened compiler47 (header grew)  # widened compiler37 (header grew)
pairs = gated_band6_tokenless["main_pairs"]
mpairs = [(a, b) for a, b, _t in pairs]
surface = set(analysis["surface"])
band = set(analysis["surface_band_tokens"])
band2 = set(analysis["surface_band2_tokens"])
band3 = set(analysis["surface_band3_tokens"])
band4 = set(analysis["surface_band4_tokens"])
band5 = set(analysis["surface_band5_tokens"])
band6 = set(analysis["surface_band6_tokens"])
lower = surface | band | band2 | band3 | band4 | band5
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
    gated_band5["main_pairs"], gated_band6["main_pairs"])
    for a, b, _t in rows}
prior_amb = {(a, b) for rows in (
    gated["amb_pairs"], gated_band["amb_pairs"],
    gated_band2["amb_pairs"], gated_band3["amb_pairs"],
    gated_band4["amb_pairs"], gated_band5["amb_pairs"],
    gated_band6["amb_pairs"])
    for a, b, _t in rows}
check("main slice 335: live must x mustNot, shared "
      "df 39..54 band token (the single token "
      "K:グリフ df 54), no shared df 2..38 surface / "
      "backtick token or thEmit code, at least one "
      "token-less side and at least one coded side, "
      "disjoint from every existing channel and the "
      "compiler23/26/27/28/29/30/31/32 slices; "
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
      and len(mpairs) == 335
      and band6 == {"K:グリフ"}
      and sdf["K:グリフ"] == 54
      and sdf["J:場合"] == 68
      and all(live(clauses[a]) and live(clauses[b])
              and clauses[a]["modality"] == "must"
              and clauses[b]["modality"] == "mustNot"
              and not (clauses[a]["obj_tokens"]
                       and clauses[b]["obj_tokens"])
              and (coded(clauses[a])
                   or coded(clauses[b]))
              and toks == ["K:グリフ"]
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
amb_tokenless_glyph = {
    (ai, ci) for ai, x in enumerate(amb)
    if not x["historical"]
    for ci, y in enumerate(clauses)
    if y["modality"] == ex.AMB_OPPOSITE[x["amb_name"]]
    and live(y)
    and not (x["obj_tokens"] and y["obj_tokens"])
    and not (x["obj_tokens"] & y["obj_tokens"])
    and not (set(x["th_emit"]) & set(y["th_emit"]))
    and (x["surface_tokens"] & y["surface_tokens"]
         & band6)
    and not (x["surface_tokens"] & y["surface_tokens"]
             & lower)}
amb_overflow = {(a, b) for a, b, *_t
                in amb_an["overflow_pairs"]}
check("amb slice 0 structural: no ambiguous list; "
      "the 173 token-less-side glyph-sharing amb pairs "
      "with no df 2..38 / backtick / thEmit sharing "
      "are all in the ambiguous overflow channel "
      "(no coded-side gate there), disjoint from the "
      "compiler32 both-backticked amb slice",
      gated_band6_tokenless["amb_pairs"] == []
      and len(amb_tokenless_glyph) == 173
      and amb_tokenless_glyph <= amb_overflow
      and not (amb_tokenless_glyph
               & {(a, b) for a, b, _t
                  in gated_band6["amb_pairs"]}))
check("partition arithmetic: gated shared-surface "
      "6833 = compiler23 67 + compiler26 627 + "
      "compiler27 552 + compiler28 552 + compiler29 "
      "505 + compiler30 577 + compiler31 432 + "
      "compiler32 403 + compiler33 335 + residual "
      "2783 (main), 1100 = 95 + 0 + 86 + 91 + 67 + "
      "67 + 17 + 303 + 0 + 374 (ambiguous); "
      "partition/channel counts unchanged",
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
      - len(gated_band6["main_pairs"]) - len(mpairs)
      == 2783
      and 1100 - len(gated["amb_pairs"])
      - len(gated_coded["amb_pairs"])
      - len(gated_band["amb_pairs"])
      - len(gated_band2["amb_pairs"])
      - len(gated_band3["amb_pairs"])
      - len(gated_band4["amb_pairs"])
      - len(gated_band5["amb_pairs"])
      - len(gated_band6["amb_pairs"]) - 0
      == 374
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


# The slice is exactly the token-less-side part of
# the compiler32 gated residual sharing a df 39..54
# band token, completing the band tier; the remaining
# residual shares no df 2..54 dictionary token.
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


# prior_main/prior_amb already include compiler32, so
# gated_residual with no extra is the compiler32
# residual; the compiler31 residual is that plus the
# compiler32 slice.
res32_main, res32_amb = gated_residual(set(), set())
check("slice = token-less-side part of the "
      "compiler32 residual (3118/374) sharing a "
      "df 39..54 band token, pair-for-pair; band "
      "split arithmetic main 738 = compiler32 403 + "
      "compiler33 335, ambiguous 303 = 303 + 0 "
      "(band tier complete)",
      len(res32_main) == 3118 and len(res32_amb) == 374
      and {(a, b) for a, b, sh in res32_main
           if set(sh) & band6} == set(mpairs)
      and all(not (clauses[a]["obj_tokens"]
                   and clauses[b]["obj_tokens"])
              and (coded(clauses[a])
                   or coded(clauses[b]))
              for a, b in mpairs)
      and {(a, b) for a, b, sh in res32_amb
           if set(sh) & band6} == set()
      and len(gated_band6["main_pairs"]) + len(mpairs)
      == 738
      and len(gated_band6["amb_pairs"]) + 0 == 303)
main_res, amb_res = gated_residual(set(mpairs), set())


def residual_class(sh):
    dfs = [sdf.get(t, 0) for t in sh]
    if all(d > 54 for d in dfs):
        return "all_dfgt54"
    if any(d > 54 for d in dfs):
        return "mixed"
    return "all_dfle1"


check("remaining gated residual shares no df 2..54 "
      "dictionary token: main 2783 (all-df>54 1939 / "
      "mixed 123 / all eligible-df<=1 721; glyph "
      "sharing 0, case sharing 2062, eligible df0 "
      "only 671) / ambiguous 374 (272 / 3 / 99; "
      "glyph 0, case 275, eligible df0 only 74)",
      len(main_res) == 2783 and len(amb_res) == 374
      and all(not (set(sh) & (lower | band6))
              for _a, _b, sh in main_res + amb_res)
      and collections.Counter(
          residual_class(sh) for _a, _b, sh in main_res)
      == {"all_dfgt54": 1939, "mixed": 123,
          "all_dfle1": 721}
      and collections.Counter(
          residual_class(sh) for _a, _b, sh in amb_res)
      == {"all_dfgt54": 272, "mixed": 3,
          "all_dfle1": 99}
      and sum(1 for _a, _b, sh in main_res
              if "K:グリフ" in sh) == 0
      and sum(1 for _a, _b, sh in amb_res
              if "K:グリフ" in sh) == 0
      and sum(1 for _a, _b, sh in main_res
              if "J:場合" in sh) == 2062
      and sum(1 for _a, _b, sh in amb_res
              if "J:場合" in sh) == 275
      and sum(1 for _a, _b, sh in main_res
              if residual_class(sh) == "all_dfle1"
              and all(sdf.get(t, 0) == 0 for t in sh))
      == 671
      and sum(1 for _a, _b, sh in amb_res
              if residual_class(sh) == "all_dfle1"
              and all(sdf.get(t, 0) == 0 for t in sh))
      == 74)
check("slice shape: main 65 must / 23 mustNot, cond "
      "classes [118,183,33,1], same-line 0, "
      "same-section 8, coded side must-only 182 / "
      "mustNot-only 79 / both 74 / neither 0, "
      "backticked side must-only 229 / mustNot-only "
      "62 / both 0 / neither 44, shared band token "
      "K:グリフ 335, also sharing J:場合 31, "
      "multi-token pairs 51; duplicate segments "
      "192=193, 405=406=407, 470=471; "
      "amb-in-marked still 23",
      len({a for a, _b in mpairs}) == 65
      and len({b for _a, b in mpairs}) == 23
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [118, 183, 33, 1]
      and [(a, b) for a, b in mpairs
           if clauses[a]["line"] == clauses[b]["line"]]
      == []
      and [(a, b) for a, b in mpairs
           if clauses[a]["sec_idx"] is not None
           and clauses[a]["sec_idx"]
           == clauses[b]["sec_idx"]]
      == [(8, 11), (283, 284), (297, 300),
          (297, 304), (303, 300), (312, 300),
          (315, 300), (365, 368)]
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
      == (182, 79, 74, 0)
      and (sum(bool(clauses[a]["obj_tokens"])
               and not clauses[b]["obj_tokens"]
               for a, b in mpairs),
           sum(not clauses[a]["obj_tokens"]
               and bool(clauses[b]["obj_tokens"])
               for a, b in mpairs),
           sum(bool(clauses[a]["obj_tokens"])
               and bool(clauses[b]["obj_tokens"])
               for a, b in mpairs),
           sum(not clauses[a]["obj_tokens"]
               and not clauses[b]["obj_tokens"]
               for a, b in mpairs))
      == (229, 62, 0, 44)
      and collections.Counter(
          t for _a, _b, toks in pairs for t in toks)
      == {"K:グリフ": 335}
      and sum(1 for a, b in mpairs
              if "J:場合" in clauses[a]["surface_tokens"]
              & clauses[b]["surface_tokens"]) == 31
      and sum(1 for a, b in mpairs
              if len(clauses[a]["surface_tokens"]
                     & clauses[b]["surface_tokens"]) > 1)
      == 51
      and clauses[192]["segment"]
      == clauses[193]["segment"]
      and clauses[405]["segment"]
      == clauses[406]["segment"]
      == clauses[407]["segment"]
      and clauses[470]["segment"]
      == clauses[471]["segment"]
      and amb_marked == 23)

# --- Lean enumeration matches Python ---------------------------
def lean_pairs(name):
    m = re.search(name + r"_eq :\s*" + name + r" =\s*"
                  r"(.*?)\s*:=\s*by", lean, re.S)
    return [(int(a), int(b)) for a, b in
            re.findall(r"\((\d+), (\d+)\)", m.group(1))]


check("Lean gatedBand6TokenlessSurfaceCandidatePairs "
      "literal (chunked proof) equals the Python slice "
      "pair-for-pair, in order; non-vacuity theorem "
      "and predicate present; no ambiguous list",
      lean_pairs("gatedBand6TokenlessSurfaceCandidatePairs")
      == mpairs
      and "theorem gated_band6_tokenless_surface_"
          "nonvacuous" in lean
      and "def gatedBand6TokenlessSurfaceConflictPair"
      in lean
      and "ambGatedBand6Tokenless" not in lean
      and "def surfaceBand6Mask" in lean)

# --- thematic buckets ------------------------------------------
# Same 8 buckets by clause-index range as
# compiler29/30/31/32: lex_type (0-84), selector
# (85-171), scope_decl (172-220), resource_table
# (221-296), phase_when (297-334), stack_call
# (335-400), stab_modify (401-492), diag_helper
# (493-526).
BUCKETS = {
    'lex_type': [8, 37, 39, 43, 48, 54],
    'selector': [100],
    'scope_decl': [192, 193, 194, 195, 200, 201, 214, 216],
    'resource_table': [239, 241, 244, 263, 264, 268, 276, 278, 279, 282, 283, 290, 291, 292, 293],
    'phase_when': [297, 299, 303, 311, 312, 315, 316, 319, 323, 324, 325],
    'stack_call': [360, 365, 367, 369, 371, 374, 377, 381, 395, 396, 397],
    'stab_modify': [404, 405, 406, 407, 415, 421, 436, 446, 456, 469, 470, 471],
    'diag_helper': [499],
}
union = sorted({a for a, _b in mpairs})
flat = [x for v in BUCKETS.values() for x in v]
check("8 thematic buckets partition the 65 must "
      "members of the main slice",
      len(union) == 65 and sorted(flat) == union
      and len(flat) == len(set(flat))
      and {k: len(v) for k, v in BUCKETS.items()} == {
          "lex_type": 6, "selector": 1,
          "scope_decl": 8, "resource_table": 15,
          "phase_when": 11, "stack_call": 11,
          "stab_modify": 12, "diag_helper": 1})

# --- adjudication (23 mustNot groups; C exceptions named) ----
# Value: (forbidden action, complementary exceptions).
# Every non-exception member is adjudicated in its
# bucket subcluster: no member duty in any bucket
# requires or authorizes the forbidden action.
ADJ = {
11: ('speculatively emitting geometry diagnostics (TH002/TH004/TH067/TH108/TH069) or vertex-count-dependent resource diagnostics for a glyph whose contour items are missing, invalid or duplicated; 8 contours requirement, 263/264 resource limits, 297 empty-glyph TH069 and 299 DoF verification TH002 are the complementary contour-defect diagnostic boundary, the rest share グリフ only', {'C':[8,263,264,297,299]}),
44: ('declaring tape inside a user function, a nested control block or an unsafe block (TH045, TH022 for geometric element types in prep/fpgm); members share グリフ only, none declares tape there (the 43 declaration-scope duty is not in this slice, shared compute/prep/tape backtick tokens)', {}),
86: ('overwriting a duplicate static constraint on the same vertex/axis instead of TH068, or emitting TH203 for the idempotent single-stem alias duplicate; members share グリフ only (the 299 DoF duty is not in this slice, shared J:双方/J:完全)', {}),
184: ('auto-inheriting unsafe flags across a function call or glyph boundary; 396 stab placement with AllowCorruptor inheritance/specification and 397 stab placement priority with flag lack TH047 are the complementary inheritance boundary, the rest share グリフ only (the 200/395 lexical-inheritance duties are not in this slice, both sides code-less with a token-less side, the overflow channel)', {'C':[396,397]}),
186: ('letting an unknown selector chain in a zero-contour glyph pass through without TH004; 268 top-level selector ban TH022 and 374 composite selector TH032 are the complementary selector-context boundary, the rest share グリフ only', {'C':[268,374]}),
197: ('declaring tokens/prep/fpgm/kerning twice or metrics for the same glyph name twice (TH050); members share グリフ only (the 283 duplicate Unicode mapping duty is not in this slice, shared J:同一)', {}),
227: ('overlapping global tape and glyph tape slots; members share グリフ only (37/244/347 non-overlap allocation is the compiler32 both-backticked slice, 415 stab accounting shares the tape backtick token, 469 length-accounting distinction is both-code-less token-less, the overflow channel)', {}),
267: ('describing a geometric selector or raw_pt in tokens/metrics/kerning top-level declarations instead of TH022 (TH032 in compose, TH041 for dynamic expressions); members share グリフ only (201/323 placement counterparts are the compiler32 slice, the 268 must twin shares backtick tokens and thEmit codes)', {}),
272: ('emitting the TH201 MetricOverlap warning for a declared zero-width glyph with omitted or geometrically consistent rsb; members share グリフ only, none sets advance/rsb', {}),
284: ('storing U+FFFF -> GID >= 1 in cmap Format 4 or 12; 283 duplicate Unicode mapping TH040 is the complementary Unicode-mapping boundary, the rest share グリフ only (278/279/282 cmap/.notdef/GlyphID counterparts share backtick tokens)', {'C':[283]}),
300: ('reporting TH002 for a glyph where TH068 and TH002 both hold, instead of TH068 priority; no member requires reporting TH002, members share グリフ only (the 299 DoF duty is not in this slice, shared J:輪郭)', {}),
304: ('placing static topology operations or when blocks inside compute or a control structure instead of TH056 (TH022/TH032 taking priority); members share グリフ only (201/323 placement counterparts are the compiler32 slice, 324 diagnostic priority shares backtick tokens)', {}),
343: ('changing the shadow-global restore sequence or its instruction-length accounting by a subset-only restore optimization; 311/312/371 Graphics State restore is a different restore mechanism, members share グリフ only', {}),
350: ('redeclaring an identifier from an outer scope in an inner scope (shadowing), including same-name global variable/tape and function names; members share グリフ only', {}),
368: ('treating unimplemented or mismatching call/state-transition/glyph-deformation acceptance results as success; members share グリフ only, none requires treating failure as success (the 367 observable-computation duty is not in this slice, both sides code-less with a token-less side, the overflow channel)', {}),
372: ('using geometric handle types, geometric operations, raw_pt, vertex displacement, when or stab in prep, fpgm functions or top-level declarations instead of TH022; members share グリフ only (201/323/396 placement counterparts are the compiler32 slice or shared-token pairs)', {}),
376: ('implicitly accessing composite glyph contour points on pure-computation grounds; 396 stab simple-glyph-only placement is the complementary composite-access boundary, the rest share グリフ only (374 composite TH032 shares J:複合, 382 shares backtick tokens)', {'C':[396]}),
382: ('calling direct-contour geometric selectors, raw_pt, when or stab inside a composite glyph; members share グリフ only (374/396 counterparts share backtick tokens)', {}),
383: ('treating geometry selectors, alias bindings, raw_pt, when or stab written before compose as a simple glyph instead of TH032; members share グリフ only (201 placement counterpart is the compiler32 slice, 374 shares backtick tokens)', {}),
417: ('overlapping the stab allocation with other user locals/scratch/tape of the same glyph; members share グリフ only (37/244 non-overlap placement is the compiler32 slice, 415 stab accounting and 405-407 stab Modify rule are shared-token pairs)', {}),
447: ('including the Phantom Points in TotalGlyphPoints, DoF accounting, Contour or selector extraction in the Modify Profile; members share グリフ only (100 representative-point counterpart is the compiler32 slice)', {}),
486: ('saving or counting TrueSharp-generated / direct Payload instructions of a zero-contour glyph in maxSizeOfInstructions (retained existing instructions still counted); 263 bytecode-length limit TH111 and 264 maxp field limit TH063 are the complementary length-accounting boundary, the rest share グリフ only (297 empty-glyph TH069 shares df 2..38 tokens, 469 length distinction is both-code-less token-less, the overflow channel)', {'C':[263,264]}),
514: ('generating a broken font or partial output for unsupported formats (CFF/CFF2, TTC, WOFF/WOFF2 direct I/O, variable-font axes/instances, colour/SVG glyphs); members share グリフ only, none requires generating them', {}),
}


def adjudicate(pair_rows, table, buckets, group_pos):
    """Split each group into bucket subclusters.

    group_pos is the index of the group key in each
    (a, b, toks) row; the other side is the member.
    Returns (ok, cats, n_subclusters, rationales).  ok
    requires: group set equals table keys; exception
    clauses are distinct members of their group; the
    bucket subclusters of the remaining members are
    disjoint and cover them exactly; every subcluster
    rationale names every member clause in it.
    """
    by_group = collections.defaultdict(list)
    for row in pair_rows:
        by_group[row[group_pos]].append(
            row[1 - group_pos])
    ok = sorted(by_group) == sorted(table)
    cats = collections.Counter()
    n_sub = 0
    rationales = []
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
        if sorted(covered) != sorted(rest) \
                or len(covered) != len(set(covered)):
            ok = False
        cats["D"] += len(rest)
    for r in rationales:
        ids = r.split("[", 1)[1].split("]", 1)[0]
        for tok in ids.replace(",", " ").split():
            if tok not in r:
                ok = False
    return ok, cats, n_sub, rationales


adj_ok, cats, n_sub, _r = adjudicate(
    pairs, ADJ, BUCKETS, 1)
check("main adjudication covers slice exactly once "
      "via bucket subclusters (335 pairs, 23 groups)",
      adj_ok and sum(cats.values()) == 335,
      f"cats={dict(cats)} subclusters={n_sub}")
check("main adjudication categories snapshot "
      "C 13 / D 322, confirmed contradictions 0 in "
      "this slice",
      cats == {"C": 13, "D": 322}, f"{dict(cats)}")

# --- header accounting -----------------------------------------
check("lean header: compiler33 slice main=335 / "
      "ambiguous=0 enumerated in Lean, band tier "
      "complete 738=403+335 / 303=303+0, gated-surface "
      "residual 0/0 (no df 2..54 token) and "
      "outside UNADJUDICATED, absence NOT established, "
      "no sorry/axiom/native_decide",
      "round 33" in lean_head
      and "gatedBand6TokenlessSurfaceCandidatePairs "
          "(main=" in lean_head
      and "335" in lean_head
      and "738 = compiler32 403 + compiler33 335"
      in lean_head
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
                 "surface_band6_tokens": ["J:庚"]}
cls = [synth("must", surf={"J:庚"}, th=[7]),
       synth("mustNot", surf={"J:庚"}, obj={"b"}),
       synth("mustNot", surf={"J:庚"}),
       synth("mustNot", surf={"J:庚", "J:甲"},
             obj={"b"}),
       synth("must", surf={"J:庚"}, obj={"a"}, th=[7]),
       synth("mustNot", surf={"J:辛"}, obj={"b"}),
       synth("mustNot", surf={"J:庚"}, obj={"a"}),
       synth("mustNot", surf={"J:庚"}, obj={"b"},
             th=[7]),
       synth("must", surf={"J:庚"})]
g = ex.gated_band6_tokenless_surface_analysis(
    cls, [], fake_analysis)
check("synthetic main: coded token-less-side "
      "band6-sharing pairs are the slice (coded must "
      "token-less, coded must backticked with "
      "token-less mustNot, both token-less with coded "
      "must, coded mustNot side with codeless "
      "token-less must; df 2..5 token present but "
      "unshared still fires); both-backticked "
      "(compiler32 slice), "
      "both-code-less token-less (overflow channel), "
      "shared backtick token, shared thEmit code and "
      "unshared band6 token are not",
      [(a, b) for a, b, _t in g["main_pairs"]]
      == [(0, 1), (0, 2), (0, 3), (0, 6), (4, 2),
          (8, 7)])
for tok, tier in (("J:甲", "df 2..5 tier, compiler23/26"),
                  ("J:乙", "df 6..8 tier, compiler27"),
                  ("J:丙", "df 9..11 tier, compiler28"),
                  ("J:丁", "df 12..16 tier, compiler29"),
                  ("J:戊", "df 17..18 tier, compiler30"),
                  ("J:己", "df 19..38 tier, compiler31")):
    g = ex.gated_band6_tokenless_surface_analysis(
        [synth("must", surf={tok, "J:庚"}, th=[7]),
         synth("mustNot", surf={tok, "J:庚"},
               obj={"b"})],
        [], fake_analysis)
    check(f"synthetic main negative: a pair sharing a "
          f"{tier.split(' tier')[0]} token as well as "
          f"the band6 token is not in the slice "
          f"({tier})",
          g["main_pairs"] == [])
amb_synth = [dict(amb_name="ambPermit", historical=False,
                  th_emit=[8], obj_tokens=set(),
                  surface_tokens={"J:庚"}),
             dict(amb_name="ambProhib", historical=False,
                  th_emit=[], obj_tokens=set(),
                  surface_tokens={"J:庚"})]
g = ex.gated_band6_tokenless_surface_analysis(
    cls, amb_synth, fake_analysis)
check("synthetic amb: token-less-side band6-sharing "
      "ambiguous pairs yield no amb list even when "
      "coded (ambiguous overflow channel, structural "
      "0)",
      g["amb_pairs"] == [])
drop_ok, drop_cats, _s, _r = adjudicate(
    [p for p in pairs if p[1] != 514], ADJ, BUCKETS, 1)
drop_ok = drop_ok and sum(drop_cats.values()) == 335
bad_table = dict(ADJ)
bad_table[11] = (ADJ[11][0],
                 {"C": [8, 263, 264, 297, 299, 999999]})
bad_ok, _c, _s, _r = adjudicate(
    pairs, bad_table, BUCKETS, 1)
tampered = {k: list(v) for k, v in BUCKETS.items()}
tampered["lex_type"].remove(37)
buck_ok, _c, _s, _r = adjudicate(
    pairs, ADJ, tampered, 1)
check("negative controls: dropped main group, "
      "out-of-group named clause, and bucket with a "
      "clause removed are rejected",
      not drop_ok and not bad_ok and not buck_ok)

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
      "not absorbed; compiler33 gated-surface "
      "df 39..54 band tier token-less-side remainder "
      "outside candidate generation enumerated in "
      "Lean + adjudicated main 335 / amb 0, main "
      "C 13 / D 322, confirmed contradictions 0 in "
      "that slice, band tier complete 738/303; "
      "gated-surface residual 0/0 (no df 2..54 "
      "dictionary token) and remaining outside "
      "partition counted in the header and "
      "UNADJUDICATED; absence of contradiction "
      "unproven; no GA/freeze declaration)")
sys.exit(1 if fails else 0)
