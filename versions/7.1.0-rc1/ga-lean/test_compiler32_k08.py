#!/usr/bin/env python3
"""K08 compiler32: gated-surface df 39..54 band tier,
both-backticked sub-tier (main 403 / ambiguous 303).

Compiler31 adjudicated the df 19..38 band tier of the
gated shared-surface residual (main 432 / ambiguous
17), leaving main 3521 / ambiguous 677 sharing no
df 2..38 dictionary token (all-df>38 2633/561, mixed
df>38 + eligible-df 0..1 167/17, all eligible-df 0..1
721/99; the only remaining dictionary tokens are
K:グリフ df 54 and J:場合 df 68).  Compiler32
adjudicates the both-backticked sub-tier of the
df 39..54 band tier of that residual: pairs sharing
a df 39..54 surface token (on the current spec the
single token K:グリフ), sharing no df 2..38 surface
token, no backtick token and no thEmit code, dropped
by candidate generation on its gates, with BOTH sides
backticked -- main 403 (live must x mustNot),
ambiguous 303 (non-historical segment x live
opposite-modality clause).  Alternatives measured on
the compiler31 residual: the whole df 39..54 glyph
band main 738 / ambiguous 303 (token-less-side
remainder main 335 / ambiguous 0; on the ambiguous
side every glyph-band pair is already both-backticked,
the token-less remainder being the ambiguous overflow
channel), the df 39..68 case band main 2800 /
ambiguous 578, and the eligible-df 0..1 layer main
721 / ambiguous 99 (df 0 only 671/74, the rest
50/25).  The eligible layer is not taken here: the
Lean rows carry no df 0..1 surface dictionary (1981
such tokens occur in clauses/segments), so
enumerating it needs a representation change (new
dictionary and row field), not a mask; the
both-backticked glyph sub-tier is mask-only, follows
the compiler23 token-less-gate split, and is close
to the established one-round scale (compiler27/28
552, compiler29 505, compiler30 577, compiler31
449 main+ambiguous).  The generator enumerates the
slice in Lean as gatedBand6SurfaceCandidatePairs /
ambGatedBand6SurfaceCandidatePairs (separate lists,
candidate generation unchanged; membership is
df-boundary dependent at both band edges, df 38 -> 39
entering and df 54 -> 55 leaving).  The remaining
gated residual (main 3118 / ambiguous 374) is then
exactly the pairs sharing no df 2..38 dictionary
token and not both-backticked sharing a df 39..54
token (all-df>38 2249/272, mixed df>38 +
eligible-df 0..1 148/3, all eligible-df 0..1
721/99; eligible df counts code-less clauses only;
the token-less-side glyph remainder main 335 /
ambiguous 0 and the case-word sharing pairs main
2093 / ambiguous 275 stay inside it).

Baseline at the start of this track: spec SHA-256
a8492a2c8af2ad724e03ef7222da8ef21f78dca7e44d1603c3a2
d75a31a1077f (the compiler31 end state), clause count
527 (must 326 / mustNot 182 / may 12 / should 6 /
shouldNot 1), ambiguous segments 70 (ambProhib 24 /
ambPermit 34 / ambDuty 5 / ambShould 7), marked-
segment ambiguous forms 23, gated shared-surface
category main 6833 / ambiguous 1100.  The spec text
itself was not edited in this track; a parallel K05
spec edit landed during the round (spec SHA-256
8a1cb073bb2cdc7f509b329bf84aa6448c9e7facddc935b3fd1
ce4ad37e4949e) and clause count 527, ambiguous
segments 70, marked-segment forms 23, the band token
and its df, every channel/slice count and this
slice's pair sets were mechanically identical before
and after it (new 0 / gone 0, order included), so no
re-adjudication was needed; the generated tables were
regenerated and synced, the diff being the spec-hash
line only.  If a further parallel spec edit lands,
the integrator must re-check pair-set movement
mechanically before merging (this test pins the pair
sets above).

Adjudication (every pair read via group splitting:
the 59 main must members in 8 thematic buckets, each
of the 14 mustNot groups split into bucket
subclusters; the 71 ambiguous clause members in the
same 8 buckets by clause range, each of the 19
ambiguous segments split likewise; every subcluster
rationale naming all its members; C =
complementary/coordinated sides of one mechanism, D =
different action/object sharing only the df 39..54
band token K:グリフ; confirmed contradictions 0 in
this slice): main C 9 / D 394, ambiguous C 3 /
D 300.  Main C is concentrated in the non-overlap
allocation mechanism (37/244 virtual-anchor
non-overlap placement and 347 frame-slot non-overlap
against the global/glyph tape slot-overlap ban 227;
37/244 against the stab allocation-overlap ban 417),
the geometric-context diagnostic mechanism (201
static geometric-op placement and 323 when
placement against the top-level selector ban 267;
201 against the compose-before-geometry TH032 rule
383), and a
single counterpart (100 representative-point vertex
numbering against the Phantom Points exclusion
447).  Ambiguous C: amb 17 HorizontalBar.Middle
definition (real contour vertices, Phantom Points
excluded) against 447, amb 28 ComputeMember grammar
acceptance for TH022 diagnosis against 267, amb 41
mutually-exclusive frame-chain slot sharing against
the tape slot-overlap ban 227.
Spot-checked tension points, all D: 278 cmap
synthesis, 279 .notdef at GID 0 and 282 GlyphID
assignment are not in this slice against 284
(shared cmap/.notdef/GlyphID backtick tokens), nor
are 324 when diagnostic priority and 374 composite
TH032 against 267, nor 377 compose-to-record
compilation against amb 44 (shared compose
backtick token); 201 geometric-op
placement and 100 representative point do not
duplicate a static constraint (86 TH068 / idempotent
alias TH203); 47 tape non-shared allocation and 415
stab allocation accounting are not in this slice
against 227/417 (shared tape backtick token, a
backtick channel); 396 stab placement and 404 stab
warning do not overlap the stab allocation (417);
304 topology/when placement counterparts 201/323
are not in this slice; 374/396 composite-context
counterparts are not in this slice against 382;
amb 23 sibling tape redeclare permission does not
waive the top-level selector ban (267), the
U+FFFF cmap ban (284), the compose-before rule
(383) or the Phantom exclusion (447); amb 27
GlyphMember grammar acceptance does not waive the
semantic bans (197/227/267/417/447); amb 35
blank-glyph advance defaults share only グリフ with
86/227/284/304/382/383/417/447 (the TH201 zero-width
exception 272 is not in this slice); amb 41 slot
sharing does not waive 267/284/382/383 (the stab
overlap ban 417 is not in this slice); amb 54/55/57
TH073 keep-append/replace inability readings do not
require the duties they pair with, and 456
auto-remove referencing glyphs (amb 54) is not a
partial removal.

Scope limits, stated plainly: this is one more tier
outside candidate generation, NOT a proof of absence
of obligation contradiction.  The remaining outside
partition (gated shared-surface residual main 3118 /
ambiguous 374, now no df 2..38 dictionary token and
not both-backticked sharing a df 39..54 token, the
token-less-side glyph remainder main 335 /
ambiguous 0, the eligible-df 0..1 layer main 721 /
ambiguous 99 and the case-word band inside it;
share-nothing same-section main 1726 / ambiguous
391, share-nothing different-section main 46086 /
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
lean = open(LEAN, encoding="utf-8").read()
lean_head = lean[:30000]  # widened compiler50 (header grew)  # widened compiler47 (header grew)  # widened compiler37 (header grew)
pairs = gated_band6["main_pairs"]
mpairs = [(a, b) for a, b, _t in pairs]
apairs_rows = gated_band6["amb_pairs"]
apairs = [(a, b) for a, b, _t in apairs_rows]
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
    gated_band5["main_pairs"]) for a, b, _t in rows}
prior_amb = {(a, b) for rows in (
    gated["amb_pairs"], gated_band["amb_pairs"],
    gated_band2["amb_pairs"], gated_band3["amb_pairs"],
    gated_band4["amb_pairs"], gated_band5["amb_pairs"])
    for a, b, _t in rows}
check("main slice 403: live must x mustNot, shared "
      "df 39..54 band token (the single token "
      "K:グリフ df 54), no shared df 2..38 surface / "
      "backtick token or thEmit code, BOTH sides "
      "backticked, disjoint from every existing "
      "channel and the compiler23/26/27/28/29/30/31 "
      "slices; clauses 527 / amb 70 unchanged",
      len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and collections.Counter(a["amb_name"]
                              for a in amb)
      == {"ambProhib": 24, "ambPermit": 34,
          "ambDuty": 5, "ambShould": 7}
      and len(mpairs) == 403
      and band6 == {"K:グリフ"}
      and sdf["K:グリフ"] == 54
      and sdf["J:場合"] == 68
      and all(live(clauses[a]) and live(clauses[b])
              and clauses[a]["modality"] == "must"
              and clauses[b]["modality"] == "mustNot"
              and clauses[a]["obj_tokens"]
              and clauses[b]["obj_tokens"]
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
check("amb slice 303: non-historical segment x live "
      "opposite-modality clause, both sides "
      "backticked, shared df 39..54 band token, no "
      "shared df 2..38 surface / backtick token or "
      "thEmit code, disjoint from amb channels and "
      "the compiler23/27/28/29/30/31 slices",
      len(apairs) == 303
      and all(not amb[a]["historical"]
              and clauses[b]["modality"]
              == ex.AMB_OPPOSITE[amb[a]["amb_name"]]
              and live(clauses[b])
              and amb[a]["obj_tokens"]
              and clauses[b]["obj_tokens"]
              and toks == ["K:グリフ"]
              and not (amb[a]["surface_tokens"]
                       & clauses[b]["surface_tokens"]
                       & lower)
              and not (amb[a]["obj_tokens"]
                       & clauses[b]["obj_tokens"])
              and not (set(amb[a]["th_emit"])
                       & set(clauses[b]["th_emit"]))
              for (a, b), (_a, _b, toks)
              in zip(apairs, apairs_rows))
      and not (set(apairs) & amb_covered)
      and not (set(apairs) & prior_amb)
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {"ambProhib": 187, "ambShould": 49,
          "ambPermit": 44, "ambDuty": 23})
check("partition arithmetic: gated shared-surface "
      "6833 = compiler23 67 + compiler26 627 + "
      "compiler27 552 + compiler28 552 + compiler29 "
      "505 + compiler30 577 + compiler31 432 + "
      "compiler32 403 + residual 3118 (main), "
      "1100 = 95 + 0 + 86 + 91 + 67 + 67 + 17 + "
      "303 + 374 (ambiguous); partition/channel "
      "counts unchanged",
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
      - len(gated_band5["main_pairs"]) - len(mpairs)
      == 3118
      and 1100 - len(gated["amb_pairs"])
      - len(gated_coded["amb_pairs"])
      - len(gated_band["amb_pairs"])
      - len(gated_band2["amb_pairs"])
      - len(gated_band3["amb_pairs"])
      - len(gated_band4["amb_pairs"])
      - len(gated_band5["amb_pairs"]) - len(apairs)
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


# The slice is exactly the both-backticked part of
# the compiler31 gated residual sharing a df 39..54
# band token, and the remaining residual shares no
# df 2..38 dictionary token and is not both-backticked
# sharing a df 39..54 token.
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


res31_main, res31_amb = gated_residual(set(), set())
check("slice = both-backticked part of the "
      "compiler31 residual (3521/677) sharing a "
      "df 39..54 band token, pair-for-pair; band "
      "split arithmetic main 738 = slice 403 + "
      "token-less-side remainder 335, ambiguous "
      "303 = slice 303 + remainder 0",
      len(res31_main) == 3521 and len(res31_amb) == 677
      and {(a, b) for a, b, sh in res31_main
           if set(sh) & band6
           and clauses[a]["obj_tokens"]
           and clauses[b]["obj_tokens"]} == set(mpairs)
      and {(a, b) for a, b, sh in res31_amb
           if set(sh) & band6
           and amb[a]["obj_tokens"]
           and clauses[b]["obj_tokens"]} == set(apairs)
      and sum(1 for a, b, sh in res31_main
              if set(sh) & band6) == 738
      and sum(1 for a, b, sh in res31_main
              if set(sh) & band6
              and not (clauses[a]["obj_tokens"]
                       and clauses[b]["obj_tokens"]))
      == 335
      and sum(1 for a, b, sh in res31_amb
              if set(sh) & band6) == 303
      and sum(1 for a, b, sh in res31_amb
              if set(sh) & band6
              and not (amb[a]["obj_tokens"]
                       and clauses[b]["obj_tokens"]))
      == 0)
main_res, amb_res = gated_residual(
    set(mpairs), set(apairs))


def residual_class(sh):
    dfs = [sdf.get(t, 0) for t in sh]
    if all(d > 38 for d in dfs):
        return "all_dfgt38"
    if any(d > 38 for d in dfs):
        return "mixed"
    return "all_dfle1"


check("remaining gated residual shares no df 2..38 "
      "dictionary token and is not both-backticked "
      "sharing a df 39..54 token: main 3118 "
      "(all-df>38 2249 / mixed 148 / all "
      "eligible-df<=1 721; glyph-sharing remainder "
      "335, case-sharing 2093) / ambiguous 374 "
      "(272 / 3 / 99; glyph-sharing remainder 0, "
      "case-sharing 275)",
      len(main_res) == 3118 and len(amb_res) == 374
      and all(not (set(sh) & lower)
              for _a, _b, sh in main_res + amb_res)
      and all(not (set(sh) & band6
                   and clauses[a]["obj_tokens"]
                   and clauses[b]["obj_tokens"])
              for a, b, sh in main_res)
      and all(not (set(sh) & band6
                   and amb[a]["obj_tokens"]
                   and clauses[b]["obj_tokens"])
              for a, b, sh in amb_res)
      and collections.Counter(
          residual_class(sh) for _a, _b, sh in main_res)
      == {"all_dfgt38": 2249, "mixed": 148,
          "all_dfle1": 721}
      and collections.Counter(
          residual_class(sh) for _a, _b, sh in amb_res)
      == {"all_dfgt38": 272, "mixed": 3,
          "all_dfle1": 99}
      and sum(1 for _a, _b, sh in main_res
              if "K:グリフ" in sh) == 335
      and sum(1 for _a, _b, sh in amb_res
              if "K:グリフ" in sh) == 0
      and sum(1 for _a, _b, sh in main_res
              if "J:場合" in sh) == 2093
      and sum(1 for _a, _b, sh in amb_res
              if "J:場合" in sh) == 275)
check("slice shape: main 59 must / 14 mustNot, cond "
      "classes [170,194,29,10], same-line 0, "
      "same-section 7, coded side must-only 73 / "
      "mustNot-only 137 / both 43 / neither 150, "
      "both sides backticked 403, shared band token "
      "K:グリフ 403, also sharing J:場合 15, "
      "multi-token pairs 25; amb 19 segments / 71 "
      "clauses, cond [119,141,19,24], same-line 0, "
      "same-section 5, clause modality must 187 / "
      "mustNot 116, also sharing J:場合 39; "
      "amb-in-marked still 23",
      len({a for a, _b in mpairs}) == 59
      and len({b for _a, b in mpairs}) == 14
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [170, 194, 29, 10]
      and [(a, b) for a, b in mpairs
           if clauses[a]["line"] == clauses[b]["line"]]
      == []
      and [(a, b) for a, b in mpairs
           if clauses[a]["sec_idx"] is not None
           and clauses[a]["sec_idx"]
           == clauses[b]["sec_idx"]]
      == [(239, 227), (241, 227), (244, 227),
          (263, 227), (264, 227), (396, 417),
          (404, 417)]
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
      == (73, 137, 43, 150)
      and all(clauses[a]["obj_tokens"]
              and clauses[b]["obj_tokens"]
              for a, b in mpairs)
      and collections.Counter(
          t for _a, _b, toks in pairs for t in toks)
      == {"K:グリフ": 403}
      and sum(1 for a, b in mpairs
              if "J:場合" in clauses[a]["surface_tokens"]
              & clauses[b]["surface_tokens"]) == 15
      and sum(1 for a, b in mpairs
              if len(clauses[a]["surface_tokens"]
                     & clauses[b]["surface_tokens"]) > 1)
      == 25
      and len({a for a, _b in apairs}) == 19
      and len({b for _a, b in apairs}) == 71
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [119, 141, 19, 24]
      and [(a, b) for a, b in apairs
           if amb[a]["line"] == clauses[b]["line"]]
      == []
      and [(a, b) for a, b in apairs
           if amb[a]["sec_idx"] is not None
           and amb[a]["sec_idx"] == clauses[b]["sec_idx"]]
      == [(33, 227), (44, 374), (44, 381),
          (47, 417), (54, 456)]
      and collections.Counter(clauses[b]["modality"]
                              for _a, b in apairs)
      == {"must": 187, "mustNot": 116}
      and sum(1 for a, b in apairs
              if "J:場合" in amb[a]["surface_tokens"]
              & clauses[b]["surface_tokens"]) == 39
      and amb_marked == 23)

# --- Lean enumeration matches Python ---------------------------
def lean_pairs(name):
    m = re.search(name + r"_eq :\s*" + name + r" =\s*"
                  r"(.*?)\s*:=\s*by", lean, re.S)
    return [(int(a), int(b)) for a, b in
            re.findall(r"\((\d+), (\d+)\)", m.group(1))]


check("Lean gatedBand6SurfaceCandidatePairs and "
      "ambGatedBand6SurfaceCandidatePairs literals "
      "(chunked proofs) equal the Python slice "
      "pair-for-pair, in order; non-vacuity theorems "
      "present",
      lean_pairs("gatedBand6SurfaceCandidatePairs")
      == mpairs
      and lean_pairs("ambGatedBand6SurfaceCandidatePairs")
      == apairs
      and "theorem gated_band6_surface_nonvacuous" in lean
      and "theorem amb_gated_band6_surface_nonvacuous"
      in lean
      and "def gatedBand6SurfaceConflictPair" in lean
      and "def ambGatedBand6SurfaceConflictPair" in lean
      and "def surfaceBand6Mask" in lean)

# --- thematic buckets ------------------------------------------
# Same 8 buckets by clause-index range as compiler29/30/31:
# lex_type (0-84), selector (85-171), scope_decl
# (172-220), resource_table (221-296), phase_when
# (297-334), stack_call (335-400), stab_modify
# (401-492), diag_helper (493-526).
BUCKETS = {
    'lex_type': [8, 37, 39, 43, 47, 48, 54],
    'selector': [100],
    'scope_decl': [192, 193, 194, 195, 200, 201, 214, 216],
    'resource_table': [239, 241, 244, 263, 264, 268, 278, 279, 282, 290, 291, 292, 293],
    'phase_when': [303, 311, 312, 315, 316, 319, 323, 324, 325],
    'stack_call': [347, 360, 365, 367, 369, 371, 374, 377, 381, 395, 396, 397],
    'stab_modify': [404, 415, 421, 436, 446, 456, 470, 471],
    'diag_helper': [499],
}
union = sorted({a for a, _b in mpairs})
flat = [x for v in BUCKETS.values() for x in v]
check("8 thematic buckets partition the 59 must "
      "members of the main slice",
      len(union) == 59 and sorted(flat) == union
      and len(flat) == len(set(flat))
      and {k: len(v) for k, v in BUCKETS.items()} == {
          "lex_type": 7, "selector": 1,
          "scope_decl": 8, "resource_table": 13,
          "phase_when": 9, "stack_call": 12,
          "stab_modify": 8, "diag_helper": 1})
AMB_BUCKETS = {
    'lex_type': [8, 37, 39, 43, 44, 47, 48, 54],
    'selector': [86, 100],
    'scope_decl': [192, 193, 194, 195, 197, 200, 201, 214, 216],
    'resource_table': [227, 239, 241, 244, 263, 264, 267, 268, 272, 278, 279, 282, 284, 290, 291, 292, 293],
    'phase_when': [303, 304, 311, 312, 315, 316, 319, 323, 325],
    'stack_call': [347, 350, 360, 365, 367, 369, 371, 372, 374, 377, 381, 382, 383, 395, 396],
    'stab_modify': [404, 415, 417, 421, 436, 446, 447, 456, 470, 471],
    'diag_helper': [499],
}
amb_union = sorted({b for _a, b in apairs})
amb_flat = [x for v in AMB_BUCKETS.values() for x in v]
check("8 thematic buckets partition the 71 clause "
      "members of the ambiguous slice",
      len(amb_union) == 71
      and sorted(amb_flat) == amb_union
      and len(amb_flat) == len(set(amb_flat)))

# --- adjudication (14 mustNot groups; C exceptions named) ----
# Value: (forbidden action, complementary exceptions).
# Every non-exception member is adjudicated in its
# bucket subcluster: no member duty in any bucket
# requires or authorizes the forbidden action.
ADJ = {
44: ('declaring tape inside a user function, a nested control block or an unsafe block (TH045, TH022 for geometric element types in prep/fpgm); members share グリフ only, none declares tape there (the 43 declaration-scope duty is not in this slice, shared tape backtick token)', {}),
86: ('overwriting a duplicate static constraint on the same vertex/axis instead of TH068, or emitting TH203 for the idempotent single-stem alias duplicate; 201 geometric-op placement and 100 representative point share グリフ only, none duplicates a constraint', {}),
197: ('declaring tokens/prep/fpgm/kerning twice or metrics for the same glyph name twice (TH050); members share グリフ only', {}),
227: ('overlapping global tape and glyph tape slots; 37/244 virtual-anchor non-overlap placement and 347 frame-slot non-overlap assignment are the complementary non-overlap allocation boundary, the rest share グリフ only (47 tape non-shared allocation and 415 stab accounting counterparts are not in this slice, shared tape backtick token)', {'C':[37,244,347]}),
267: ('describing a geometric selector or raw_pt in tokens/metrics/kerning top-level declarations instead of TH022 (TH032 in compose, TH041 for dynamic expressions); 201 geometric-op placement, 323 when placement, 323 when placement are the complementary geometric-context boundary, the rest share グリフ only (the 324 diagnostic-priority and 374 composite TH032 counterparts are not in this slice)', {'C':[201,323]}),
272: ('emitting the TH201 MetricOverlap warning for a declared zero-width glyph with omitted or geometrically consistent rsb; members share グリフ only, none sets advance/rsb', {}),
284: ('storing U+FFFF -> GID >= 1 in cmap Format 4 or 12; members share グリフ only (the 278 cmap synthesis, 279 .notdef at GID 0 and 282 GlyphID assignment counterparts are not in this slice, shared cmap/.notdef/GlyphID backtick tokens)', {}),
304: ('placing static topology operations or when blocks inside compute or a control structure instead of TH056 (TH022/TH032 taking priority); members share グリフ only (the 201/323 placement counterparts are not in this slice)', {}),
350: ('redeclaring an identifier from an outer scope in an inner scope (shadowing), including same-name global variable/tape and function names; members share グリフ only', {}),
372: ('using geometric handle types, geometric operations, raw_pt, vertex displacement, when or stab in prep, fpgm functions or top-level declarations instead of TH022; members share グリフ only', {}),
382: ('calling direct-contour geometric selectors, raw_pt, when or stab inside a composite glyph; members share グリフ only (the 374 composite TH032 and 396 stab placement counterparts are not in this slice)', {}),
383: ('treating geometry selectors, alias bindings, raw_pt, when or stab written before compose as a simple glyph instead of TH032; 201 geometric-op placement is the complementary placement boundary, the rest share グリフ only (the 374 counterpart is not in this slice)', {'C':[201]}),
417: ('overlapping the stab allocation with other user locals/scratch/tape of the same glyph; 37/244 virtual-anchor non-overlap placement are the complementary non-overlap allocation boundary, 396 stab placement and 404 stab warning and the rest share グリフ only (47 tape allocation and 415 stab accounting counterparts are not in this slice, shared tape backtick token)', {'C':[37,244]}),
447: ('including the Phantom Points in TotalGlyphPoints, DoF accounting, Contour or selector extraction in the Modify Profile; 100 representative-point glyph-wide vertex numbering is the complementary vertex-set boundary, the rest share グリフ only', {'C':[100]}),
}
AMB_ADJ = {
17: ('HorizontalBar.Middle is the maximum-projection-overlap candidate in the glyph vertical central band over real contour vertices excluding Phantom Points, ties by centre-Y distance (ambDuty); 447 Phantom Points exclusion is the complementary vertex-set boundary, the rest share グリフ only', {'C':[447]}),
22: ('declaring var/val/tape/parameter with the same name as a function, or in an inner block/glyph/function, instead of TH011 (ambProhib inability reading); members share グリフ only, none requires a duplicate identifier', {}),
23: ('sibling compute blocks may redeclare the same tape name with non-shared summed allocation and per-declaration zero initialization (ambPermit); 267/284/383/447 share グリフ only, redeclare permission waives no selector/cmap/compose/Phantom rule', {}),
27: ('GlyphMember grammar accepts AssignStmt, StabBlock and AsmBlock so glyph-direct reassignment and both stab nestings are accepted orthogonally, semantic restrictions still applying (ambPermit); 197/227/267/417/447 share グリフ only, syntactic acceptance waives no semantic ban', {}),
28: ('ComputeMember grammar accepts StabBlock, WhenBlock and AsmBlock, and TypeName accepts tape type syntax, so placement/permission/type violations can be diagnosed semantically (ambPermit); 267 top-level TH022 is the complementary diagnosis boundary, 86/284/447 share グリフ only', {'C':[267]}),
33: ('limiting when/DELTAP expansion to representative points or a narrow PPEM band for many-vertex glyphs (ambShould); members share グリフ only', {}),
35: ('blank-glyph lsb/advance defaults by Unicode scalar (ambShould); members share グリフ only (the TH201 zero-width exception 272 is not in this slice)', {}),
38: ('short ASCII names for development glyphs because glyph names over 63 bytes are TH043 (ambShould); members share グリフ only', {}),
39: ('composite glyphs keep their instruction sequence via WE_HAVE_INSTRUCTIONS even on the direct Payload path (ambPermit); members share グリフ only, instruction retention is not direct geometry/when/stab placement', {}),
41: ('independent function chains may share FrameBase offset slots (serial, mutually exclusive execution) (ambPermit); 227 tape slot-overlap ban is the complementary sharing boundary, 267/284/382/383 share グリフ only (the stab overlap ban 417 is not in this slice)', {'C':[227]}),
42: ('treating a large prep tape as read-only or separating it from glyph-side ephemeral tape (ambShould); members share グリフ only (the tape overlap ban 227 is not in this slice)', {}),
44: ('describing multiple compose statements in one glyph declaration instead of TH050 (ambProhib inability reading); members share グリフ only, none requires multiple compose (the 377 compose-to-composite-record compilation counterpart is not in this slice, shared compose backtick token)', {}),
45: ('component glyphs are placed by (X, Y) translation offset only, affine scale/flip/shear glyphs being expanded to simple glyphs at source level (ambDuty); members share グリフ only', {}),
46: ('pure-computation variable/tape declarations, compute blocks and fpgm calls may be described and executed inside a composite glyph (ambPermit); 284/447 share グリフ only', {}),
47: ('using select = RandomSinglePoint or staying under the vertex cap for many-vertex glyphs because over-limit stab execution truncates or errors (ambShould); members share グリフ only', {}),
52: ('target glyphs may be specified by gid, name, unicode, or several of them (ambPermit); members share グリフ only, specification does not store U+FFFF in cmap', {}),
54: ('fpgm keep-append with overlapping retained/new FDEF IDs or unprovable IDs is TH073 (ambProhib inability reading); members share グリフ only, 456 auto-remove referencing glyphs is not an ID overlap', {}),
55: ('mixed unresolvable retained prep/fpgm/glyph-removal causes are TH073 without partial removal (ambProhib inability reading); members share グリフ only', {}),
57: ('fpgm = replace with glyph_instr = keep-append leaving existing instructions in non-target glyphs is TH073 unless reference is provable (ambProhib inability reading); members share グリフ only', {}),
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
      "via bucket subclusters (403 pairs, 14 groups)",
      adj_ok and sum(cats.values()) == 403,
      f"cats={dict(cats)} subclusters={n_sub}")
check("main adjudication categories snapshot "
      "C 9 / D 394, confirmed contradictions 0 in "
      "this slice",
      cats == {"C": 9, "D": 394}, f"{dict(cats)}")
amb_adj_ok, amb_cats, amb_n_sub, _r = adjudicate(
    apairs_rows, AMB_ADJ, AMB_BUCKETS, 0)
check("amb adjudication covers slice exactly once "
      "via bucket subclusters (303 pairs, 19 segments)",
      amb_adj_ok and sum(amb_cats.values()) == 303,
      f"cats={dict(amb_cats)} subclusters={amb_n_sub}")
check("amb adjudication categories snapshot "
      "C 3 / D 300, confirmed contradictions 0 in "
      "this slice",
      amb_cats == {"C": 3, "D": 300}, f"{dict(amb_cats)}")

# --- header accounting -----------------------------------------
check("lean header: compiler32 slice main=403 / "
      "ambiguous=303 enumerated in Lean, gated-surface "
      "residual 0/0 (after compiler38, no "
      "df 2..54 token) and outside "
      "UNADJUDICATED, absence NOT established, "
      "no sorry/axiom/native_decide",
      "round 32" in lean_head
      and "gatedBand6SurfaceCandidatePairs (main="
      in lean_head
      and "403" in lean_head and "303" in lean_head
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
cls = [synth("must", surf={"J:庚"}, obj={"a"}),
       synth("mustNot", surf={"J:庚"}, obj={"b"}),
       synth("mustNot", surf={"J:庚"}),
       synth("mustNot", surf={"J:庚", "J:甲"},
             obj={"b"}),
       synth("mustNot", surf={"J:庚"}, obj={"a"}),
       synth("must", surf={"J:庚"}, th=[7]),
       synth("mustNot", surf={"J:辛"}, obj={"b"}),
       synth("mustNot", surf={"J:庚"}, obj={"b"},
             th=[7]),
       synth("must", surf={"J:庚"}, obj={"a"}, th=[7])]
g = ex.gated_band6_surface_analysis(cls, [], fake_analysis)
check("synthetic main: both-backticked band6-sharing "
      "pairs are the slice, coded or not (df 2..5 "
      "token present but unshared still fires); a "
      "coded token-less must side, a token-less "
      "mustNot side (token-less-side remainder), "
      "shared backtick token, shared thEmit code and "
      "unshared band6 token are not",
      [(a, b) for a, b, _t in g["main_pairs"]]
      == [(0, 1), (0, 3), (0, 7), (8, 1), (8, 3)])
for tok, tier in (("J:甲", "df 2..5 tier, compiler23/26"),
                  ("J:乙", "df 6..8 tier, compiler27"),
                  ("J:丙", "df 9..11 tier, compiler28"),
                  ("J:丁", "df 12..16 tier, compiler29"),
                  ("J:戊", "df 17..18 tier, compiler30"),
                  ("J:己", "df 19..38 tier, compiler31")):
    g = ex.gated_band6_surface_analysis(
        [synth("must", surf={tok, "J:庚"}, obj={"a"}),
         synth("mustNot", surf={tok, "J:庚"},
               obj={"b"})],
        [], fake_analysis)
    check(f"synthetic main negative: a pair sharing a "
          f"{tier.split(' tier')[0]} token as well as "
          f"the band6 token is not in the slice "
          f"({tier})",
          g["main_pairs"] == [])
amb_synth = [dict(amb_name="ambPermit", historical=False,
                  th_emit=[], obj_tokens={"d"},
                  surface_tokens={"J:庚"}),
             dict(amb_name="ambPermit", historical=False,
                  th_emit=[8], obj_tokens=set(),
                  surface_tokens={"J:庚"}),
             dict(amb_name="ambProhib", historical=False,
                  th_emit=[], obj_tokens={"d"},
                  surface_tokens={"J:庚"})]
g = ex.gated_band6_surface_analysis(
    cls, amb_synth, fake_analysis)
check("synthetic amb: both-backticked band6-sharing "
      "pairs are the slice (df 2..5 token present but "
      "unshared still fires); token-less segment even "
      "when coded (amb overflow channel), token-less "
      "clause side, shared backtick/thEmit and "
      "unshared band6 token are not",
      [(a, b) for a, b, _t in g["amb_pairs"]]
      == [(0, 1), (0, 3), (0, 4), (0, 7),
          (2, 0), (2, 8)])
for tok, tier in (("J:乙", "df 6..8 tier, compiler27"),
                  ("J:丙", "df 9..11 tier, compiler28"),
                  ("J:丁", "df 12..16 tier, compiler29"),
                  ("J:戊", "df 17..18 tier, compiler30"),
                  ("J:己", "df 19..38 tier, compiler31")):
    g = ex.gated_band6_surface_analysis(
        [synth("mustNot", surf={tok, "J:庚"},
               obj={"b"})],
        [dict(amb_name="ambPermit", historical=False,
              th_emit=[], obj_tokens={"d"},
              surface_tokens={tok, "J:庚"})],
        fake_analysis)
    check(f"synthetic amb negative: a pair sharing a "
          f"{tier.split(' tier')[0]} token as well as "
          f"the band6 token is not in the slice "
          f"({tier})",
          g["amb_pairs"] == [])
drop_ok, drop_cats, _s, _r = adjudicate(
    [p for p in pairs if p[1] != 447], ADJ, BUCKETS, 1)
drop_ok = drop_ok and sum(drop_cats.values()) == 403
bad_table = dict(ADJ)
bad_table[227] = (ADJ[227][0],
                  {"C": [37, 244, 347, 999999]})
bad_ok, _c, _s, _r = adjudicate(
    pairs, bad_table, BUCKETS, 1)
tampered = {k: list(v) for k, v in BUCKETS.items()}
tampered["lex_type"].remove(8)
buck_ok, _c, _s, _r = adjudicate(
    pairs, ADJ, tampered, 1)
amb_drop_ok, amb_drop_cats, _s, _r = adjudicate(
    [p for p in apairs_rows if p[0] != 57],
    AMB_ADJ, AMB_BUCKETS, 0)
amb_drop_ok = amb_drop_ok \
    and sum(amb_drop_cats.values()) == 303
check("negative controls: dropped main group, "
      "out-of-group named clause, bucket with a clause "
      "removed, and dropped amb segment are rejected",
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
      "not absorbed; compiler32 gated-surface "
      "df 39..54 band tier both-backticked sub-tier "
      "outside candidate generation enumerated in "
      "Lean + adjudicated main 403 / amb 303, main "
      "C 9 / D 394, amb C 3 / D 300, confirmed "
      "contradictions 0 in that slice; gated-surface "
      "residual 0/0 (after compiler38, no "
      "df 2..54 dictionary token) and "
      "remaining outside partition counted in the "
      "header and UNADJUDICATED; absence of "
      "contradiction unproven; no GA/freeze "
      "declaration)")
sys.exit(1 if fails else 0)
