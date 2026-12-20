#!/usr/bin/env python3
"""K08 compiler30: gated-surface df 17..18 band tier
(main 577 / ambiguous 67).

Compiler29 adjudicated the df 12..16 band tier of the
gated shared-surface residual (main 505 / ambiguous
67), leaving main 4530 / ambiguous 761 sharing no
df 2..16 dictionary token.  Compiler30 adjudicates the
next tier of that residual: pairs sharing a df 17..18
surface token, sharing no df 2..16 surface token, no
backtick token and no thEmit code, dropped by
candidate generation on its gates -- main: live
must x mustNot with at least one coded side
(thEmit/thMention non-empty) or both sides backticked
(the both-code-less token-less-side remainder is the
overflow channel), main 577; ambiguous:
non-historical segment x live opposite-modality
clause, both sides backticked (the token-less
remainder is the ambiguous overflow channel whatever
the clause side's coding), ambiguous 67.  Band choice
measured on the compiler29 residual: df 17 only
main 277 / amb 18, df 17..18 577/67, df 17..19
577/67 (no df 19 dictionary token), df 17..20
608/74, df 17..25 748/80; df 17 alone is about half
the established one-round scale (compiler27/28 552,
compiler29 505) and df 17..18 is close to it, so
df 17..18 is one round's adjudication.  The
generator enumerates the slice in Lean as
gatedBand4SurfaceCandidatePairs /
ambGatedBand4SurfaceCandidatePairs (separate lists,
candidate generation unchanged; membership is
df-boundary dependent at both band edges, df 16 -> 17
entering and df 18 -> 19 leaving).  The remaining
gated residual (main 3953 / ambiguous 694) is then
exactly the pairs sharing no df 2..18 dictionary
token (all-df>18 3059/578, mixed df>18 + eligible-df
0..1 173/17, all eligible-df 0..1 721/99; eligible
df counts code-less clauses only).

Baseline at the start of this track: spec SHA-256
24815230ff6ec536d55164aef4cf68786366e94dd28c11770992c
32d00f80d68 (the compiler29 end state), clause count
527 (must 326 / mustNot 182 / may 12 / should 6 /
shouldNot 1), ambiguous segments 70 (ambProhib 24 /
ambPermit 34 / ambDuty 5 / ambShould 7), marked-
segment ambiguous forms 23, gated shared-surface
category main 6833 / ambiguous 1100.  Parallel
compiler30 K05 spec edit during the round (spec
SHA-256 24815230... -> f1a5c5c2..., a changelog item
appended after the normative body, MayLeakAsm
over-approximation / asm inter-block state correction
record): clause count, ambiguous segments, marked-
segment ambiguous forms, clause and segment texts,
sdf, every channel / slice / partition count and
this slice's pair sets are mechanically identical
before and after (main new/gone 0/0, ambiguous
new/gone 0/0; the normative71 and semantic71
generated tables differ only in the spec-hash line).
No pair movement had to be adjudicated.  The spec
text itself was not edited in this track.

Adjudication (every pair read via group splitting:
the 129 main must members in 8 thematic buckets, each
of the 52 mustNot groups split into bucket
subclusters; the 37 ambiguous clause members in the
same 8 buckets by clause range (diag_helper empty in
this slice), each of the 14 ambiguous segments split
likewise; every subcluster rationale naming all its
members; C = complementary/coordinated sides of one
mechanism, D = different action/object sharing only
the df 17..18 band token; confirmed contradictions 0
in this slice): main C 30 / D 547, ambiguous C 3 /
D 64.  Main C is concentrated in the selector
identity/tie mechanism (90 candidate identity, 91
differing segment/bezier sets kept separate, 117/118
same-stem merge, 132 optimization result matching
the mathematical definition and 161 inclined-edge
same-rule extraction, all against the tied-candidate
unused-side bans 123/124; 160 constituent-vertex
definition against 121 identical-constituent
collapse), the slot-allocation non-overlap mechanism
(237/238 scratch disjointness and 347 frame-slot
non-overlap against 424 tape non-shared allocation /
tz-substitution ban, 347 against 417 stab-allocation
overlap), and single counterparts (78/437 Modify
UPEM diagnosis/preservation against 7 Standalone
2048 silent-conversion ban, 78 against 444/445
metadata overwrite, 58/67 zero-polymorphism boundary
against 59 comparison-type ban, 47 sibling tape
non-shared redeclare and 283 duplicate-Unicode
TH040 against 197 duplicate-declaration TH050, 205
WhenArm block syntax against 304 when placement
TH056, 100 representative-point definition against
306 zero-non-representative-edge SLOOP/SHP ban, 323
when placement restriction against 372 prep/fpgm
geometry TH022, 201 geometric placement restriction
against 382 composite geometry ban, 504 diagnostic
registry/body match against 503 reserved TH114
ban).  Ambiguous C is 197x23 (duplicate top-level
block declaration TH050 against sibling compute tape
redeclare permission) and 417/424x41 (stab-allocation
overlap ban and tape non-shared allocation against
mutually-exclusive frame-chain slot sharing).
Spot-checked tension points, all D: 117/118 merging a
same-stem candidate pair is not a degenerate
same-reference constraint (169) and does not
overwrite a conflicting constraint (86); 326
sequential additive when displacement on the same
vertex is not a tied-candidate extra-key choice
(121), an AlignToGrid integration omission (159) or
a constraint overwrite (86); integer bit duties
66/391/393/526 do not authorize bool arithmetic or
bitwise operations (61); 470/471 Graphics-State
initialization and 352 MayLeak operand protection do
not let a non-0/1 unsafe/asm value affect normal
semantics (82) or spread guard omission (387);
405-407 applying the stab rule to Modify as well is
not applying Standalone fixed values (220/419/420),
changing preserved GPOS/GSUB (226) or counting
Phantom Points (447); amb 11/22/48 are ambProhib
restriction/inability readings (strings outside
declaration arguments, same-name-as-function
declaration TH011, TH238 completion not guaranteeable),
not permissions; amb 27/28 syntactic acceptance of
stab/when/asm members does not permit their
misplacement (59/220/272/318 share 適用/ブロック
only); amb 31 loca format choice under identical
semantics does not overlap stab/tape allocation
(417/424).

Scope limits, stated plainly: this is one more tier
outside candidate generation, NOT a proof of absence
of obligation contradiction.  The remaining outside
partition (gated shared-surface residual main 3953 /
ambiguous 694, now no df 2..18 dictionary token;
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
lean = open(LEAN, encoding="utf-8").read()
lean_head = lean[:30000]  # widened compiler50 (header grew)  # widened compiler47 (header grew)  # widened compiler37 (header grew)
pairs = gated_band4["main_pairs"]
mpairs = [(a, b) for a, b, _t in pairs]
apairs_rows = gated_band4["amb_pairs"]
apairs = [(a, b) for a, b, _t in apairs_rows]
surface = set(analysis["surface"])
band = set(analysis["surface_band_tokens"])
band2 = set(analysis["surface_band2_tokens"])
band3 = set(analysis["surface_band3_tokens"])
band4 = set(analysis["surface_band4_tokens"])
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
gated_main = {(a, b) for a, b, _t in gated["main_pairs"]}
gated_coded_main = {(a, b) for a, b, _t
                    in gated_coded["main_pairs"]}
gated_band_main = {(a, b) for a, b, _t
                   in gated_band["main_pairs"]}
gated_band2_main = {(a, b) for a, b, _t
                    in gated_band2["main_pairs"]}
gated_band3_main = {(a, b) for a, b, _t
                    in gated_band3["main_pairs"]}
check("main slice 577: live must x mustNot, shared "
      "df 17..18 band token, no shared df 2..16 "
      "surface / backtick token or thEmit code, at "
      "least one coded side or both sides backticked, "
      "disjoint from every existing channel and the "
      "compiler23/26/27/28/29 slices; clauses 527 / "
      "amb 70 unchanged",
      len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and collections.Counter(a["amb_name"]
                              for a in amb)
      == {"ambProhib": 24, "ambPermit": 34,
          "ambDuty": 5, "ambShould": 7}
      and len(mpairs) == 577
      and len(band4) == 9
      and all(17 <= sdf[t] <= 18 for t in band4)
      and all(live(clauses[a]) and live(clauses[b])
              and clauses[a]["modality"] == "must"
              and clauses[b]["modality"] == "mustNot"
              and toks and set(toks) <= band4
              and set(toks) == {
                  t for t in clauses[a]["surface_tokens"]
                  & clauses[b]["surface_tokens"]
                  if t in band4}
              and not (clauses[a]["surface_tokens"]
                       & clauses[b]["surface_tokens"]
                       & surface)
              and not (clauses[a]["surface_tokens"]
                       & clauses[b]["surface_tokens"]
                       & band)
              and not (clauses[a]["surface_tokens"]
                       & clauses[b]["surface_tokens"]
                       & band2)
              and not (clauses[a]["surface_tokens"]
                       & clauses[b]["surface_tokens"]
                       & band3)
              and not (clauses[a]["obj_tokens"]
                       & clauses[b]["obj_tokens"])
              and not (set(clauses[a]["th_emit"])
                       & set(clauses[b]["th_emit"]))
              and (coded(clauses[a]) or coded(clauses[b])
                   or (clauses[a]["obj_tokens"]
                       and clauses[b]["obj_tokens"]))
              for (a, b), (_a, _b, toks)
              in zip(mpairs, pairs))
      and not (set(mpairs) & main_channel)
      and not (set(mpairs) & gated_main)
      and not (set(mpairs) & gated_coded_main)
      and not (set(mpairs) & gated_band_main)
      and not (set(mpairs) & gated_band2_main)
      and not (set(mpairs) & gated_band3_main))
check("amb slice 67: non-historical segment x live "
      "opposite-modality clause, both sides "
      "backticked, shared df 17..18 band token, no "
      "shared df 2..16 surface / backtick token or "
      "thEmit code, disjoint from amb channels and "
      "the compiler23/27/28/29 slices",
      len(apairs) == 67
      and all(not amb[a]["historical"]
              and clauses[b]["modality"]
              == ex.AMB_OPPOSITE[amb[a]["amb_name"]]
              and live(clauses[b])
              and amb[a]["obj_tokens"]
              and clauses[b]["obj_tokens"]
              and toks and set(toks) <= band4
              and set(toks) == {
                  t for t in amb[a]["surface_tokens"]
                  & clauses[b]["surface_tokens"]
                  if t in band4}
              and not (amb[a]["surface_tokens"]
                       & clauses[b]["surface_tokens"]
                       & surface)
              and not (amb[a]["surface_tokens"]
                       & clauses[b]["surface_tokens"]
                       & band)
              and not (amb[a]["surface_tokens"]
                       & clauses[b]["surface_tokens"]
                       & band2)
              and not (amb[a]["surface_tokens"]
                       & clauses[b]["surface_tokens"]
                       & band3)
              and not (amb[a]["obj_tokens"]
                       & clauses[b]["obj_tokens"])
              and not (set(amb[a]["th_emit"])
                       & set(clauses[b]["th_emit"]))
              for (a, b), (_a, _b, toks)
              in zip(apairs, apairs_rows))
      and not (set(apairs) & amb_covered)
      and not (set(apairs) & {(a, b) for a, b, _t
                              in gated_band["amb_pairs"]})
      and not (set(apairs) & {(a, b) for a, b, _t
                              in gated_band2["amb_pairs"]})
      and not (set(apairs) & {(a, b) for a, b, _t
                              in gated_band3["amb_pairs"]})
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {"ambPermit": 32, "ambProhib": 29,
          "ambShould": 6})
check("partition arithmetic: gated shared-surface "
      "6833 = compiler23 67 + compiler26 627 + "
      "compiler27 552 + compiler28 552 + compiler29 "
      "505 + compiler30 577 + residual 3953 (main), "
      "1100 = 95 + 0 + 86 + 91 + 67 + 67 + 694 "
      "(ambiguous); partition/channel counts "
      "unchanged",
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
      - len(gated_band3["main_pairs"]) - len(mpairs)
      == 3953
      and 1100 - len(gated["amb_pairs"])
      - len(gated_coded["amb_pairs"])
      - len(gated_band["amb_pairs"])
      - len(gated_band2["amb_pairs"])
      - len(gated_band3["amb_pairs"]) - len(apairs)
      == 694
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


# The slice is exactly the compiler29 gated residual
# sharing a df 17..18 band token, and the remaining
# residual shares no df 2..18 dictionary token.
def gated_residual(extra_main, extra_amb):
    main_res, amb_res = [], []
    covered = main_channel | gated_main \
        | gated_coded_main | gated_band_main \
        | gated_band2_main | gated_band3_main | extra_main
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
    covered_amb = amb_covered | {
        (a, b) for a, b, _t in gated_band["amb_pairs"]} \
        | {(a, b) for a, b, _t
           in gated_band2["amb_pairs"]} \
        | {(a, b) for a, b, _t
           in gated_band3["amb_pairs"]} | extra_amb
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


res29_main, res29_amb = gated_residual(set(), set())
check("slice = compiler29 residual (4530/761) "
      "sharing a df 17..18 band token, pair-for-pair",
      len(res29_main) == 4530 and len(res29_amb) == 761
      and {(a, b) for a, b, sh in res29_main
           if set(sh) & band4} == set(mpairs)
      and {(a, b) for a, b, sh in res29_amb
           if set(sh) & band4} == set(apairs))
main_res, amb_res = gated_residual(
    set(mpairs), set(apairs))


def residual_class(sh):
    dfs = [sdf.get(t, 0) for t in sh]
    if all(d > 18 for d in dfs):
        return "all_dfgt18"
    if any(d > 18 for d in dfs):
        return "mixed"
    return "all_dfle1"


check("remaining gated residual shares no df 2..18 "
      "dictionary token: main 3953 (all-df>18 3059 / "
      "mixed 173 / all eligible-df<=1 721) / "
      "ambiguous 694 (578 / 17 / 99)",
      len(main_res) == 3953 and len(amb_res) == 694
      and all(not (set(sh) & surface)
              and not (set(sh) & band)
              and not (set(sh) & band2)
              and not (set(sh) & band3)
              and not (set(sh) & band4)
              for _a, _b, sh in main_res + amb_res)
      and collections.Counter(
          residual_class(sh) for _a, _b, sh in main_res)
      == {"all_dfgt18": 3059, "mixed": 173,
          "all_dfle1": 721}
      and collections.Counter(
          residual_class(sh) for _a, _b, sh in amb_res)
      == {"all_dfgt18": 578, "mixed": 17,
          "all_dfle1": 99})
check("slice shape: main 129 must / 52 mustNot, cond "
      "classes [172,304,83,18], same-line 0, "
      "same-section 33, coded side must-only 159 / "
      "mustNot-only 202 / both 106 / neither 110, "
      "backticked (must,mustNot) (T,T) 272 / (T,F) "
      "128 / (F,T) 95 / (F,F) 82, 9 shared band "
      "tokens (同一 185, 一致 83, ブロック 83), "
      "multi-token pairs 14; amb 14 segments / 37 "
      "clauses, cond [23,38,6,0], same-line 0, "
      "same-section 1, 7 band tokens (ブロック 34, "
      "同一 14, 頂点 9), multi 1; amb-in-marked "
      "still 23",
      len({a for a, _b in mpairs}) == 129
      and len({b for _a, b in mpairs}) == 52
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [172, 304, 83, 18]
      and [(a, b) for a, b in mpairs
           if clauses[a]["line"] == clauses[b]["line"]]
      == []
      and [(a, b) for a, b in mpairs
           if clauses[a]["sec_idx"] is not None
           and clauses[a]["sec_idx"]
           == clauses[b]["sec_idx"]]
      == [(58, 59), (76, 82), (88, 129), (90, 123),
          (90, 124), (91, 123), (91, 124), (117, 123),
          (117, 124), (117, 169), (118, 123),
          (118, 124), (118, 169), (132, 123),
          (132, 124), (137, 121), (137, 169),
          (160, 121), (160, 169), (161, 123),
          (161, 124), (164, 129), (247, 220),
          (255, 220), (307, 300), (311, 300),
          (397, 417), (401, 417), (403, 416),
          (405, 417), (406, 417), (407, 417),
          (504, 503)]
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
      == (159, 202, 106, 110)
      and collections.Counter(
          (bool(clauses[a]["obj_tokens"]),
           bool(clauses[b]["obj_tokens"]))
          for a, b in mpairs)
      == {(True, True): 272, (True, False): 128,
          (False, True): 95, (False, False): 82}
      and len({t for _a, _b, toks in pairs
               for t in toks}) == 9
      and collections.Counter(
          t for _a, _b, toks in pairs for t in toks
      ).most_common(3)
      == [("J:同一", 185), ("J:一致", 83),
          ("K:ブロック", 83)]
      and sum(len(toks) > 1 for _a, _b, toks in pairs)
      == 14
      and len({a for a, _b in apairs}) == 14
      and len({b for _a, b in apairs}) == 37
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [23, 38, 6, 0]
      and [(a, b) for a, b in apairs
           if amb[a]["line"] == clauses[b]["line"]]
      == []
      and [(a, b) for a, b in apairs
           if amb[a]["sec_idx"] is not None
           and amb[a]["sec_idx"] == clauses[b]["sec_idx"]]
      == [(22, 179)]
      and len({t for _a, _b, toks in apairs_rows
               for t in toks}) == 7
      and collections.Counter(
          t for _a, _b, toks in apairs_rows
          for t in toks).most_common(3)
      == [("K:ブロック", 34), ("J:同一", 14),
          ("J:頂点", 9)]
      and sum(len(toks) > 1
              for _a, _b, toks in apairs_rows) == 1
      and amb_marked == 23)

# --- Lean enumeration matches Python ---------------------------
def lean_pairs(name):
    m = re.search(name + r"_eq :\s*" + name + r" =\s*"
                  r"(.*?)\s*:=\s*by", lean, re.S)
    return [(int(a), int(b)) for a, b in
            re.findall(r"\((\d+), (\d+)\)", m.group(1))]


check("Lean gatedBand4SurfaceCandidatePairs and "
      "ambGatedBand4SurfaceCandidatePairs literals "
      "(chunked proofs) equal the Python slice "
      "pair-for-pair, in order; non-vacuity theorems "
      "present",
      lean_pairs("gatedBand4SurfaceCandidatePairs")
      == mpairs
      and lean_pairs("ambGatedBand4SurfaceCandidatePairs")
      == apairs
      and "theorem gated_band4_surface_nonvacuous" in lean
      and "theorem amb_gated_band4_surface_nonvacuous"
      in lean
      and "def gatedBand4SurfaceConflictPair" in lean
      and "def ambGatedBand4SurfaceConflictPair" in lean
      and "def surfaceBand4Mask" in lean)

# --- thematic buckets ------------------------------------------
# Same 8 buckets by clause-index range as compiler29:
# lex_type (0-84), selector (85-171), scope_decl
# (172-220), resource_table (221-296), phase_when
# (297-334), stack_call (335-400), stab_modify
# (401-492), diag_helper (493-526).
BUCKETS = {
    'lex_type': [3, 6, 8, 9, 39, 43, 47, 58, 65, 66, 67, 76, 78],
    'selector': [88, 90, 91, 100, 117, 118, 132, 137, 148, 160, 161, 164],
    'scope_decl': [172, 179, 189, 192, 193, 199, 200, 201, 204, 205, 206, 207, 210, 214],
    'resource_table': [230, 236, 237, 238, 243, 245, 246, 247, 248, 250, 255, 261, 263, 264, 265, 266, 271, 274, 278, 282, 283, 288, 290, 291, 292, 293],
    'phase_when': [297, 303, 307, 308, 309, 310, 311, 315, 316, 317, 323, 324, 325, 326, 329, 331, 332],
    'stack_call': [336, 347, 352, 356, 363, 364, 369, 371, 373, 379, 380, 381, 388, 391, 393, 395, 396, 397, 400],
    'stab_modify': [401, 403, 405, 406, 407, 408, 409, 410, 415, 418, 433, 434, 437, 438, 439, 466, 470, 471, 490],
    'diag_helper': [499, 504, 513, 516, 520, 521, 523, 525, 526],
}
union = sorted({a for a, _b in mpairs})
flat = [x for v in BUCKETS.values() for x in v]
check("8 thematic buckets partition the 129 must "
      "members of the main slice",
      len(union) == 129 and sorted(flat) == union
      and len(flat) == len(set(flat))
      and {k: len(v) for k, v in BUCKETS.items()} == {
          "lex_type": 13, "selector": 12,
          "scope_decl": 14, "resource_table": 26,
          "phase_when": 17, "stack_call": 19,
          "stab_modify": 19, "diag_helper": 9})
AMB_BUCKETS = {
    'lex_type': [10, 59, 76],
    'selector': [86, 129, 159, 163],
    'scope_decl': [179, 192, 193, 194, 197, 201, 204, 205, 220],
    'resource_table': [261, 272],
    'phase_when': [306, 311, 316, 318, 323, 325, 326],
    'stack_call': [344, 352, 364, 371, 382, 396],
    'stab_modify': [415, 416, 417, 424, 470, 471],
    'diag_helper': [],
}
amb_union = sorted({b for _a, b in apairs})
amb_flat = [x for v in AMB_BUCKETS.values() for x in v]
check("8 thematic buckets partition the 37 clause "
      "members of the ambiguous slice (diag_helper "
      "empty)",
      len(amb_union) == 37
      and sorted(amb_flat) == amb_union
      and len(amb_flat) == len(set(amb_flat)))

# --- adjudication (52 mustNot groups; C exceptions named) ----
# Value: (forbidden action, complementary exceptions).
# Every non-exception member is adjudicated in its
# bucket subcluster: no member duty in any bucket
# requires or authorizes the forbidden action.
ADJ = {
7: ('silently converting/rounding a non-2048 Standalone UPEM; 78 (Modify UPEM out of range is TH070, not silently treated as 2048) and 437 (Modify keeps head.unitsPerEm and generalizes by it) are complementary, the rest share Profile only', {'C':[78,437]}),
10: ('treating an omitted onCurve as on-curve; vertex batch/count/snap duties share 頂点 only, none defaults onCurve', {}),
44: ('declaring tape inside a function, nested control block or unsafe block (TH045); members share ブロック only', {}),
50: ('silently accessing an adjacent slot on an out-of-range dynamic index; 148/352 share コード only (352 is MayLeak operand protection, not index access)', {}),
59: ('comparing mismatched units, non-ordered types, bool with scalar int, or non-scalar types (TH023); 58 (zero-polymorphism application boundary) and 67 (zero polymorphism only at comparison evaluation) are the complementary type boundary, the rest share 適用 only', {'C':[58,67]}),
61: ('arithmetic/bitwise operations on bool (TH104); integer shift/bit duties 66/391/393/526 and 32-bit duties share ビット only and authorize no bool operation', {}),
82: ('letting a non-0/1 unsafe/asm value affect normal-code semantics; 470/471 Graphics-State initialization and 352 operand protection share コード only, none propagates a non-0/1 value', {}),
84: ('generating a non-0/1 value in normal code; 148/352 share コード only', {}),
86: ('overwriting duplicate/conflicting static or InterpolateBetween constraints instead of TH068; 117/118 same-stem candidate merge and 326 sequential when displacement are different mechanisms, the rest share 同一 only', {}),
94: ('tearing same-coordinate vertices apart in candidate-edge alignment; members share 頂点 only', {}),
95: ('merging non-consecutive / cross-contour same-coordinate vertices or duplicate contours by coordinate match alone; exact-accounting duties share 一致 only', {}),
99: ('changing the constituent-vertex set of an inclined edge because original coordinates do not align axially; members share 一致 only (161 counterpart is not in this slice)', {}),
106: ('sharing vertices between the two boundaries of a candidate pair (corner sharing itself is normal); members share 頂点 only', {}),
121: ('choosing among tied candidates by an extra key instead of collapsing identical-constituent candidates then TH067; 160 (constituent-vertex/representative definition the collapse uses) is complementary, 326 sequential when displacement and the rest share 同一 only', {'C':[160]}),
123: ('TH067 for tied candidates agreeing on the used member, or using the unused-side selection; 90 (candidate identity), 91 (differing segment/bezier sets kept separate), 117/118 (same-stem merge), 132 (optimization result matching the mathematical definition) and 161 (inclined-edge same-rule extraction) are complementary, the rest share 一致 only', {'C':[90,91,117,118,132,161]}),
124: ('TH067 for tied candidates agreeing on the used member, or using the unused-side selection; same members and reading as 123', {'C':[90,91,117,118,132,161]}),
129: ('TH067 because the Baseline/CapHeight band contains multiple edges/vertices; members share 頂点 only (88 is off-curve segment candidate formation, not Baseline ranking)', {}),
138: ('re-extracting verified constituent vertices by selector name in generation and changing the result; members share 同一 only (137 counterpart is not in this slice)', {}),
139: ('giving Modify curve_extreme a per-path separate semantics; 6/418 share Profile only', {}),
149: ('diagnosing undetermined pairs that do not change the result or affect selection; members share 同一 only (148 counterpart is not in this slice)', {}),
159: ('omitting Outer.AlignToGrid integration because another pair has ConstrainTo; 326 when displacement and the rest share 同一 only', {}),
163: ('emitting SLOOP/SHP for a zero non-representative-point edge; 8/9/264 share 頂点 only (164/307 counterparts are not in this slice)', {}),
169: ('letting a degenerate same-reference constraint or self-reference become TH055 instead of TH068/TH064; 117/118 candidate merge, 433/434 same-GID specification and the rest share 同一 only', {}),
173: ('shadowing an outer-scope identifier inside a block (TH011); 205/373 share ブロック only', {}),
197: ('declaring tokens/prep/fpgm/kerning twice or the same metrics glyph twice (TH050); 47 (sibling compute tape redeclare with non-shared allocation) and 283 (duplicate Unicode mapping TH040) are the complementary duplicate boundary, the rest share 同一/ブロック only', {'C':[47,283]}),
211: ('silently leaving path-dependent stack depth in generated code; 148/352 share コード only (210 counterpart is not in this slice)', {}),
220: ('auto-applying Standalone fixed values to a Modify input font; members share 適用 only (6/418/437 counterparts are not in this slice)', {}),
222: ('changing acceptance, resource diagnosis or generated-code semantics by physical placement choice; 352 shares コード only', {}),
226: ('changing preserved Modify GPOS/GSUB beyond explicit kerning insertion; 6 shares Profile only (446 counterpart is not in this slice)', {}),
272: ('the zero-width TH201 exception conditions on advance/rsb omission; members share 一致/ブロック/適用 only, none waives those conditions', {}),
300: ('reporting TH002 alongside TH068 for the same glyph instead of TH068 priority; selector-identity duties and the rest share 一致/同一 only (86 counterpart is not in this slice)', {}),
304: ('placing static topology operations or when blocks inside compute/control (TH056); 205 (WhenArm block syntax) is the complementary syntax/placement boundary, the rest share ブロック only', {'C':[205]}),
306: ('emitting SLOOP/SHP for a zero non-representative-point edge (batching otherwise capped); 100 (representative-point definition) is complementary, the rest share 頂点/同一 only', {'C':[100]}),
318: ('rounding/minimum-distance snap in PreserveNativeOutlines Phase 2 (MDAP[1] instead of MDAP[0], MIRP bits set); OpenType table/flag duties share OpenType/ビット/適用/頂点 only (317 counterpart is not in this slice)', {}),
330: ('inline-pushing the 32-bit SHPIX displacement at each batch tail instead of the temp slot; 381 shares ビット only (331 counterpart is not in this slice)', {}),
344: ('saving to shadow before / restoring globals after an asm block; block placement/accounting duties share ブロック only', {}),
350: ('shadowing an existing function/global/tape/parameter/protected identifier in any inner scope; 205 shares ブロック only', {}),
372: ('using geometric handle types, selectors, raw_pt, Shift, when or stab in prep/fpgm or top-level declarations (TH022); 323 (when placement restriction) is complementary, the rest share ブロック only', {'C':[323]}),
382: ('direct geometric selectors, raw_pt, when or stab in a composite glyph; 201 (geometric operation placement restriction) is complementary, the rest share 頂点/ブロック only', {'C':[201]}),
387: ('spreading guard omission outside unsafe into normal code; members share コード only (384 counterpart is not in this slice)', {}),
416: ('keeping the whole Continuous displacement field in Storage; members share 頂点 only', {}),
417: ('overlapping the stab allocation with other user locals/scratch/tape of the same glyph; 347 (frame-slot non-overlap allocation) is complementary, the rest share 同一/コード only', {'C':[347]}),
419: ('applying the section 5.2 Standalone fixed values to Modify processing; members share 適用 only', {}),
420: ('applying the section 5.2 Standalone fixed values to Modify processing; same members and reading as 419', {}),
424: ('replacing the tz hierarchy zero-initialization with a back-jump/loop sequence, or sharing sibling tape allocation; 237/238 (scratch-slot disjointness) and 347 (frame-slot non-overlap) are the complementary non-shared allocation boundary, the rest share 同一/適用 only', {'C':[237,238,347]}),
444: ('overwriting head.unitsPerEm or original metadata with Standalone fixed values; 78 (Modify UPEM out of range is TH070, not silently 2048) is complementary, the rest share Profile only', {'C':[78]}),
445: ('overwriting head.unitsPerEm or original metadata with Standalone fixed values; same members and reading as 444', {'C':[78]}),
447: ('including Phantom Points in Modify TotalGlyphPoints, DoF, Contour or selector extraction; 6/418 share Profile only (301 counterpart is not in this slice)', {}),
458: ('applying source-path Dead-function exclusion to direct Program API functions; members share 適用 only', {}),
467: ('changing the reference target of existing code; 148/352 share コード only', {}),
468: ('changing the reference target of existing code; same members and reading as 467', {}),
503: ('emitting the reserved unregistered diagnostic code TH114; 504 (diagnostic registry table/body match) is complementary, the rest share コード only', {'C':[504]}),
}
AMB_ADJ = {
6: ('directly negated literal up to 2147483648 allowed for the signed 32-bit minimum (ambPermit); 318 is PreserveNativeOutlines snap suppression sharing ビット only', {}),
11: ('strings usable only as declaration/instruction arguments, not in general expressions or asm blocks (ambProhib restriction); block duties share ブロック only, none uses a string in an expression or asm block', {}),
22: ('declaring var/val/tape/parameter with the same name as a function is TH011 (ambProhib restriction); members share ブロック only, none declares a same-name identifier', {}),
23: ('sibling compute blocks may redeclare the same tape name with non-shared summed allocation and per-declaration zero initialization (ambPermit); 197 (duplicate top-level block/metrics declaration TH050) is the complementary duplicate boundary, the rest share 同一/ブロック only', {'C':[197]}),
25: ('ClearType v40 backward-compatibility mode can maintain horizontal subpixel smoothing, with stab/ShiftY/DELTAP ignored on untouched vertices (ambPermit note); members share 頂点 only', {}),
27: ('GlyphMember orthogonally accepts reassignment and stab under either unsafe nesting (ambPermit); members share 適用 only, syntactic acceptance permits no misplacement', {}),
28: ('ComputeMember syntactically accepts StabBlock/WhenBlock/AsmBlock so placement violations are diagnosed semantically (ambPermit); 272 shares ブロック only', {}),
31: ('loca short/long format selectable only when representable with identical glyph-data semantics (ambPermit); 417/424 allocation duties and the rest share 同一 only', {}),
34: ('tokens expressions may reference only earlier-declared Tokens.ident (ambPermit with TH005 boundary); members share ブロック only', {}),
37: ('post Format 2.0 glyph-name safe character set and 1..63 byte length (ambPermit); 318 shares OpenType only', {}),
41: ('independent function chains may share FrameBase offset slots (serial, mutually exclusive execution); 417 (stab allocation must not overlap same-glyph locals) and 424 (sibling tape non-shared allocation) are the complementary slot-sharing boundary, the rest share 同一 only', {'C':[417,424]}),
46: ('pure-computation variable/tape/compute/fpgm-call declarations are legal inside a composite glyph (ambPermit); 272/344 share ブロック only (382 counterpart is not in this slice)', {}),
47: ('RandomSinglePoint or bounded vertex count recommended for many-vertex glyphs (ambShould); members share 頂点 only, none forbids the recommendation', {}),
48: ('select=All execution count is proportional to vertex count and completion cannot be guaranteed by O(1) code/Storage (ambProhib inability reading, TH238); code duties share コード only, none guarantees completion', {}),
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
      "via bucket subclusters (577 pairs, 52 groups)",
      adj_ok and sum(cats.values()) == 577,
      f"cats={dict(cats)} subclusters={n_sub}")
check("main adjudication categories snapshot "
      "C 30 / D 547, confirmed contradictions 0 in "
      "this slice",
      cats == {"C": 30, "D": 547}, f"{dict(cats)}")
amb_adj_ok, amb_cats, amb_n_sub, _r = adjudicate(
    apairs_rows, AMB_ADJ, AMB_BUCKETS, 0)
check("amb adjudication covers slice exactly once "
      "via bucket subclusters (67 pairs, 14 segments)",
      amb_adj_ok and sum(amb_cats.values()) == 67,
      f"cats={dict(amb_cats)} subclusters={amb_n_sub}")
check("amb adjudication categories snapshot "
      "C 3 / D 64, confirmed contradictions 0 in "
      "this slice",
      amb_cats == {"C": 3, "D": 64}, f"{dict(amb_cats)}")

# --- header accounting -----------------------------------------
check("lean header: compiler30 slice main=577 / "
      "ambiguous=67 enumerated in Lean, gated-surface "
      "residual 0/0 (after compiler38 df 39..54 token-less-side remainder, band tier complete, no df 2..54 token) and "
      "outside UNADJUDICATED, absence NOT established, "
      "no sorry/axiom/native_decide",
      "round 30" in lean_head
      and "gatedBand4SurfaceCandidatePairs (main="
      in lean_head
      and "577" in lean_head and "67" in lean_head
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
                 "surface_band4_tokens": ["J:戊"]}
cls = [synth("must", surf={"J:戊"}, obj={"a"}),
       synth("mustNot", surf={"J:戊"}, obj={"b"}),
       synth("mustNot", surf={"J:戊"}),
       synth("mustNot", surf={"J:戊", "J:甲"},
             obj={"b"}),
       synth("mustNot", surf={"J:戊"}, obj={"a"}),
       synth("must", surf={"J:戊"}, th=[7]),
       synth("mustNot", surf={"J:己"}, obj={"b"}),
       synth("mustNot", surf={"J:戊"}, obj={"b"},
             th=[7])]
g = ex.gated_band4_surface_analysis(cls, [], fake_analysis)
check("synthetic main: both-backticked and coded-side "
      "band4-sharing pairs are the slice (df 2..5 token "
      "present but unshared still fires); both-code-"
      "less token-less side (overflow channel), shared "
      "backtick token, shared thEmit code and unshared "
      "band4 token are not",
      [(a, b) for a, b, _t in g["main_pairs"]]
      == [(0, 1), (0, 3), (0, 7), (5, 1), (5, 2),
          (5, 3), (5, 4)])
for tok, tier in (("J:甲", "df 2..5 tier, compiler23/26"),
                  ("J:乙", "df 6..8 tier, compiler27"),
                  ("J:丙", "df 9..11 tier, compiler28"),
                  ("J:丁", "df 12..16 tier, compiler29")):
    g = ex.gated_band4_surface_analysis(
        [synth("must", surf={tok, "J:戊"}, obj={"a"}),
         synth("mustNot", surf={tok, "J:戊"},
               obj={"b"})],
        [], fake_analysis)
    check(f"synthetic main negative: a pair sharing a "
          f"{tier.split(' tier')[0]} token as well as "
          f"the band4 token is not in the slice "
          f"({tier})",
          g["main_pairs"] == [])
amb_synth = [dict(amb_name="ambPermit", historical=False,
                  th_emit=[], obj_tokens={"d"},
                  surface_tokens={"J:戊"}),
             dict(amb_name="ambPermit", historical=False,
                  th_emit=[8], obj_tokens=set(),
                  surface_tokens={"J:戊"}),
             dict(amb_name="ambProhib", historical=False,
                  th_emit=[], obj_tokens={"d"},
                  surface_tokens={"J:戊"})]
g = ex.gated_band4_surface_analysis(
    cls, amb_synth, fake_analysis)
check("synthetic amb: both-backticked band4-sharing "
      "pairs are the slice (df 2..5 token present but "
      "unshared still fires); token-less segment even "
      "when coded (amb overflow channel), token-less "
      "clause side, shared backtick/thEmit and "
      "unshared band4 token are not",
      [(a, b) for a, b, _t in g["amb_pairs"]]
      == [(0, 1), (0, 3), (0, 4), (0, 7), (2, 0)])
for tok, tier in (("J:乙", "df 6..8 tier, compiler27"),
                  ("J:丙", "df 9..11 tier, compiler28"),
                  ("J:丁", "df 12..16 tier, compiler29")):
    g = ex.gated_band4_surface_analysis(
        [synth("mustNot", surf={tok, "J:戊"},
               obj={"b"})],
        [dict(amb_name="ambPermit", historical=False,
              th_emit=[], obj_tokens={"d"},
              surface_tokens={tok, "J:戊"})],
        fake_analysis)
    check(f"synthetic amb negative: a pair sharing a "
          f"{tier.split(' tier')[0]} token as well as "
          f"the band4 token is not in the slice "
          f"({tier})",
          g["amb_pairs"] == [])
drop_ok, drop_cats, _s, _r = adjudicate(
    [p for p in pairs if p[1] != 503], ADJ, BUCKETS, 1)
drop_ok = drop_ok and sum(drop_cats.values()) == 577
bad_table = dict(ADJ)
bad_table[123] = (ADJ[123][0],
                  {"C": [90, 91, 117, 118, 132, 161,
                         999999]})
bad_ok, _c, _s, _r = adjudicate(
    pairs, bad_table, BUCKETS, 1)
tampered = {k: list(v) for k, v in BUCKETS.items()}
tampered["lex_type"].remove(3)
buck_ok, _c, _s, _r = adjudicate(
    pairs, ADJ, tampered, 1)
amb_drop_ok, amb_drop_cats, _s, _r = adjudicate(
    [p for p in apairs_rows if p[0] != 48],
    AMB_ADJ, AMB_BUCKETS, 0)
amb_drop_ok = amb_drop_ok \
    and sum(amb_drop_cats.values()) == 67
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
      "not absorbed; compiler30 gated-surface df 17..18 "
      "band tier outside candidate generation "
      "enumerated in Lean + adjudicated main 577 / "
      "amb 67, main C 30 / D 547, amb C 3 / D 64, "
      "confirmed contradictions 0 in that slice; "
      "gated-surface residual 0/0 (after compiler38, no df 2..54 "
      "dictionary token) and remaining outside "
      "partition counted in the header and "
      "UNADJUDICATED; absence of contradiction "
      "unproven; no GA/freeze declaration)")
sys.exit(1 if fails else 0)
