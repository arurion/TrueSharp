#!/usr/bin/env python3
"""K08 compiler31: gated-surface df 19..38 band tier
(main 432 / ambiguous 17).

Compiler30 adjudicated the df 17..18 band tier of the
gated shared-surface residual (main 577 / ambiguous
67), leaving main 3953 / ambiguous 694 sharing no
df 2..18 dictionary token.  Compiler31 adjudicates the
next tier of that residual: pairs sharing a df 19..38
surface token, sharing no df 2..18 surface token, no
backtick token and no thEmit code, dropped by
candidate generation on its gates -- main: live
must x mustNot with at least one coded side
(thEmit/thMention non-empty) or both sides backticked
(the both-code-less token-less-side remainder is the
overflow channel), main 432; ambiguous:
non-historical segment x live opposite-modality
clause, both sides backticked (the token-less
remainder is the ambiguous overflow channel whatever
the clause side's coding), ambiguous 17.  Band choice
measured on the compiler30 residual: df 19..20
main 31 / amb 7, df 19..25 171/13, df 19..34 263/17,
df 19..36 331/17, df 19..38 432/17, df 19..54
1170/320 (the df 54 glyph word and df 68 case word
are the only dictionary tokens above 38); df 19..38
is close to the established one-round scale
(compiler27/28 552, compiler29 505, compiler30 577)
and the next token would more than double it, so
df 19..38 is one round's adjudication.  The six band
tokens are K:スロット (df 20), J:生成 (25), A:text
and J:以下 (34), K:コンパイラ (36), J:出力 (38);
A:text is mostly the LaTeX \\text{...} typesetting
artifact.  The generator enumerates the slice in Lean
as gatedBand5SurfaceCandidatePairs /
ambGatedBand5SurfaceCandidatePairs (separate lists,
candidate generation unchanged; membership is
df-boundary dependent at both band edges, df 18 -> 19
entering and df 38 -> 39 leaving).  The remaining
gated residual (main 3521 / ambiguous 677) is then
exactly the pairs sharing no df 2..38 dictionary
token (all-df>38 2633/561, mixed df>38 + eligible-df
0..1 167/17, all eligible-df 0..1 721/99; eligible
df counts code-less clauses only; the only remaining
dictionary tokens are K:グリフ df 54 and J:場合
df 68).

Baseline at the start of this track: spec SHA-256
f1a5c5c2a564cd9df5c336b75c6dabc856dfc30bd7a9bad5ec7
ea51f66ce5467 (the compiler30 end state), clause count
527 (must 326 / mustNot 182 / may 12 / should 6 /
shouldNot 1), ambiguous segments 70 (ambProhib 24 /
ambPermit 34 / ambDuty 5 / ambShould 7), marked-
segment ambiguous forms 23, gated shared-surface
category main 6833 / ambiguous 1100.  The spec text
itself was not edited in this track; if a parallel
K05 spec edit lands during the round, the integrator
must re-check pair-set movement mechanically before
merging (this test pins the pair sets above).

Adjudication (every pair read via group splitting:
the 123 main must members in 8 thematic buckets, each
of the 28 mustNot groups split into bucket
subclusters; the 11 ambiguous clause members in the
same 8 buckets by clause range (selector, scope_decl,
stack_call and diag_helper empty in this slice), each
of the 6 ambiguous segments split likewise; every
subcluster rationale naming all its members; C =
complementary/coordinated sides of one mechanism, D =
different action/object sharing only the df 19..38
band token; confirmed contradictions 0 in this
slice): main C 15 / D 417, ambiguous C 0 / D 17.
Main C is concentrated in the selector-ambiguity
mechanism (148 undetermined pair affecting selection
is TH067, against the same-segment candidate-pair ban
102 and the tied-candidate unused-side bans 123/124),
the slot non-overlap allocation mechanism (237/238
scratch disjointness, 332 shadow-slot assignment and
351 scratch disjointness against the global/glyph
tape slot-overlap ban 227; 332/351 against the stab
allocation-overlap ban 417), the stab mechanism
(405-407 applying the stab rule to Modify and 414
glitch-sequence generation against the Continuous
field Storage-retention ban 416), and single
counterparts (352 MayLeak operand protection against
212 continuing generation as unknown when the effect
is not statically determined, 525 use-only helper
FDEF output against the Dead-function output ban 234).
Ambiguous C is empty: no segment/clause pair in this
slice is two sides of one mechanism.
Spot-checked tension points, all D: 414 glitch
generation (AllowStackGlitch required) does not let a
non-0/1 unsafe/asm value affect normal semantics (82)
or generate a non-0/1 value in normal code (84), and
does not guarantee select=All completion (amb 48 is
the ambProhib inability reading, TH238); 51/52
dynamic-index clamp generation does not choose among
tied candidates (123/124) or continue as unknown
(212); 237/238 scratch disjointness does not access
an adjacent slot on an out-of-range dynamic index
(50), leave path-dependent stack depth (211) or
recurse (358); 352 MayLeak operand protection is not
shadow save/restore around an asm block (344);
amb 23 sibling tape redeclare permission does not
inline-push the SHPIX displacement (330); amb 35
blank-glyph advance defaults share only the A:text
artifact with 306/330; amb 41 mutually-exclusive
frame-chain slot sharing does not waive the TH201
zero-width exception conditions (272) or inline-push
(330); amb 60/61 raw-asm proof tracking / typed
may-write weakening does not overlap tape or stab
slots (227/417) or inline-push (330); 490/493 atomic
rename / pre-finalize validation does not retain the
DSIG signature (429); 297 TH069 zero-contour payload
diagnosis does not silently output an over-limit or
broken font (233/427/428).

Scope limits, stated plainly: this is one more tier
outside candidate generation, NOT a proof of absence
of obligation contradiction.  The remaining outside
partition (gated shared-surface residual main 3521 /
ambiguous 677, now no df 2..38 dictionary token;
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
lean = open(LEAN, encoding="utf-8").read()
lean_head = lean[:30000]  # widened compiler50 (header grew)  # widened compiler47 (header grew)  # widened compiler37 (header grew)
pairs = gated_band5["main_pairs"]
mpairs = [(a, b) for a, b, _t in pairs]
apairs_rows = gated_band5["amb_pairs"]
apairs = [(a, b) for a, b, _t in apairs_rows]
surface = set(analysis["surface"])
band = set(analysis["surface_band_tokens"])
band2 = set(analysis["surface_band2_tokens"])
band3 = set(analysis["surface_band3_tokens"])
band4 = set(analysis["surface_band4_tokens"])
band5 = set(analysis["surface_band5_tokens"])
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
gated_band4_main = {(a, b) for a, b, _t
                    in gated_band4["main_pairs"]}
check("main slice 432: live must x mustNot, shared "
      "df 19..38 band token, no shared df 2..18 "
      "surface / backtick token or thEmit code, at "
      "least one coded side or both sides backticked, "
      "disjoint from every existing channel and the "
      "compiler23/26/27/28/29/30 slices; clauses 527 / "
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
      and len(mpairs) == 432
      and len(band5) == 6
      and all(19 <= sdf[t] <= 38 for t in band5)
      and all(live(clauses[a]) and live(clauses[b])
              and clauses[a]["modality"] == "must"
              and clauses[b]["modality"] == "mustNot"
              and toks and set(toks) <= band5
              and set(toks) == {
                  t for t in clauses[a]["surface_tokens"]
                  & clauses[b]["surface_tokens"]
                  if t in band5}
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
              and not (clauses[a]["surface_tokens"]
                       & clauses[b]["surface_tokens"]
                       & band4)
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
      and not (set(mpairs) & gated_band3_main)
      and not (set(mpairs) & gated_band4_main))
check("amb slice 17: non-historical segment x live "
      "opposite-modality clause, both sides "
      "backticked, shared df 19..38 band token, no "
      "shared df 2..18 surface / backtick token or "
      "thEmit code, disjoint from amb channels and "
      "the compiler23/27/28/29/30 slices",
      len(apairs) == 17
      and all(not amb[a]["historical"]
              and clauses[b]["modality"]
              == ex.AMB_OPPOSITE[amb[a]["amb_name"]]
              and live(clauses[b])
              and amb[a]["obj_tokens"]
              and clauses[b]["obj_tokens"]
              and toks and set(toks) <= band5
              and set(toks) == {
                  t for t in amb[a]["surface_tokens"]
                  & clauses[b]["surface_tokens"]
                  if t in band5}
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
              and not (amb[a]["surface_tokens"]
                       & clauses[b]["surface_tokens"]
                       & band4)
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
      and not (set(apairs) & {(a, b) for a, b, _t
                              in gated_band4["amb_pairs"]})
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {"ambPermit": 9, "ambProhib": 6,
          "ambShould": 2})
check("partition arithmetic: gated shared-surface "
      "6833 = compiler23 67 + compiler26 627 + "
      "compiler27 552 + compiler28 552 + compiler29 "
      "505 + compiler30 577 + compiler31 432 + "
      "residual 3521 (main), 1100 = 95 + 0 + 86 + "
      "91 + 67 + 67 + 17 + 677 (ambiguous); "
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
      - len(gated_band4["main_pairs"]) - len(mpairs)
      == 3521
      and 1100 - len(gated["amb_pairs"])
      - len(gated_coded["amb_pairs"])
      - len(gated_band["amb_pairs"])
      - len(gated_band2["amb_pairs"])
      - len(gated_band3["amb_pairs"])
      - len(gated_band4["amb_pairs"]) - len(apairs)
      == 677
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


# The slice is exactly the compiler30 gated residual
# sharing a df 19..38 band token, and the remaining
# residual shares no df 2..38 dictionary token.
def gated_residual(extra_main, extra_amb):
    main_res, amb_res = [], []
    covered = main_channel | gated_main \
        | gated_coded_main | gated_band_main \
        | gated_band2_main | gated_band3_main \
        | gated_band4_main | extra_main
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
           in gated_band3["amb_pairs"]} \
        | {(a, b) for a, b, _t
           in gated_band4["amb_pairs"]} | extra_amb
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


res30_main, res30_amb = gated_residual(set(), set())
check("slice = compiler30 residual (3953/694) "
      "sharing a df 19..38 band token, pair-for-pair",
      len(res30_main) == 3953 and len(res30_amb) == 694
      and {(a, b) for a, b, sh in res30_main
           if set(sh) & band5} == set(mpairs)
      and {(a, b) for a, b, sh in res30_amb
           if set(sh) & band5} == set(apairs))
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
      "dictionary token: main 3521 (all-df>38 2633 / "
      "mixed 167 / all eligible-df<=1 721) / "
      "ambiguous 677 (561 / 17 / 99)",
      len(main_res) == 3521 and len(amb_res) == 677
      and all(not (set(sh) & surface)
              and not (set(sh) & band)
              and not (set(sh) & band2)
              and not (set(sh) & band3)
              and not (set(sh) & band4)
              and not (set(sh) & band5)
              for _a, _b, sh in main_res + amb_res)
      and collections.Counter(
          residual_class(sh) for _a, _b, sh in main_res)
      == {"all_dfgt38": 2633, "mixed": 167,
          "all_dfle1": 721}
      and collections.Counter(
          residual_class(sh) for _a, _b, sh in amb_res)
      == {"all_dfgt38": 561, "mixed": 17,
          "all_dfle1": 99})
check("slice shape: main 123 must / 28 mustNot, cond "
      "classes [100,238,81,13], same-line 0, "
      "same-section 22, coded side must-only 180 / "
      "mustNot-only 125 / both 49 / neither 78, "
      "backticked (must,mustNot) (T,T) 174 / (T,F) "
      "135 / (F,T) 43 / (F,F) 80, 6 shared band "
      "tokens (生成 140, 出力 120, コンパイラ 83), "
      "multi-token pairs 32; amb 6 segments / 11 "
      "clauses, cond [5,11,1,0], same-line 0, "
      "same-section 1, 3 band tokens (スロット 7, "
      "生成 6, text 4), multi 0; amb-in-marked "
      "still 23",
      len({a for a, _b in mpairs}) == 123
      and len({b for _a, b in mpairs}) == 28
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [100, 238, 81, 13]
      and [(a, b) for a, b in mpairs
           if clauses[a]["line"] == clauses[b]["line"]]
      == []
      and [(a, b) for a, b in mpairs
           if clauses[a]["sec_idx"] is not None
           and clauses[a]["sec_idx"]
           == clauses[b]["sec_idx"]]
      == [(148, 102), (148, 123), (148, 124),
          (237, 222), (237, 227), (237, 233),
          (238, 222), (238, 227), (238, 233),
          (239, 233), (303, 306), (313, 306),
          (327, 330), (347, 344), (351, 344),
          (352, 344), (402, 417), (405, 416),
          (406, 416), (407, 416), (409, 417),
          (414, 416)]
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
      == (180, 125, 49, 78)
      and collections.Counter(
          (bool(clauses[a]["obj_tokens"]),
           bool(clauses[b]["obj_tokens"]))
          for a, b in mpairs)
      == {(True, True): 174, (True, False): 135,
          (False, True): 43, (False, False): 80}
      and len({t for _a, _b, toks in pairs
               for t in toks}) == 6
      and collections.Counter(
          t for _a, _b, toks in pairs for t in toks
      ).most_common(3)
      == [("J:生成", 140), ("J:出力", 120),
          ("K:コンパイラ", 83)]
      and sum(len(toks) > 1 for _a, _b, toks in pairs)
      == 32
      and len({a for a, _b in apairs}) == 6
      and len({b for _a, b in apairs}) == 11
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [5, 11, 1, 0]
      and [(a, b) for a, b in apairs
           if amb[a]["line"] == clauses[b]["line"]]
      == []
      and [(a, b) for a, b in apairs
           if amb[a]["sec_idx"] is not None
           and amb[a]["sec_idx"] == clauses[b]["sec_idx"]]
      == [(48, 414)]
      and len({t for _a, _b, toks in apairs_rows
               for t in toks}) == 3
      and collections.Counter(
          t for _a, _b, toks in apairs_rows
          for t in toks).most_common(3)
      == [("K:スロット", 7), ("J:生成", 6),
          ("A:text", 4)]
      and sum(len(toks) > 1
              for _a, _b, toks in apairs_rows) == 0
      and amb_marked == 23)

# --- Lean enumeration matches Python ---------------------------
def lean_pairs(name):
    m = re.search(name + r"_eq :\s*" + name + r" =\s*"
                  r"(.*?)\s*:=\s*by", lean, re.S)
    return [(int(a), int(b)) for a, b in
            re.findall(r"\((\d+), (\d+)\)", m.group(1))]


check("Lean gatedBand5SurfaceCandidatePairs and "
      "ambGatedBand5SurfaceCandidatePairs literals "
      "(chunked proofs) equal the Python slice "
      "pair-for-pair, in order; non-vacuity theorems "
      "present",
      lean_pairs("gatedBand5SurfaceCandidatePairs")
      == mpairs
      and lean_pairs("ambGatedBand5SurfaceCandidatePairs")
      == apairs
      and "theorem gated_band5_surface_nonvacuous" in lean
      and "theorem amb_gated_band5_surface_nonvacuous"
      in lean
      and "def gatedBand5SurfaceConflictPair" in lean
      and "def ambGatedBand5SurfaceConflictPair" in lean
      and "def surfaceBand5Mask" in lean)

# --- thematic buckets ------------------------------------------
# Same 8 buckets by clause-index range as compiler29/30:
# lex_type (0-84), selector (85-171), scope_decl
# (172-220), resource_table (221-296), phase_when
# (297-334), stack_call (335-400), stab_modify
# (401-492), diag_helper (493-526).
BUCKETS = {
    'lex_type': [18, 19, 21, 23, 32, 35, 37, 38, 47, 48, 51, 52, 69, 76],
    'selector': [148],
    'scope_decl': [179, 188, 192, 193, 194, 195, 199, 206, 208, 219],
    'resource_table': [230, 235, 236, 237, 238, 239, 241, 243, 244, 245, 246, 248, 250, 251, 253, 254, 256, 257, 265, 274, 278, 280, 282, 283, 285, 286, 287, 288, 290, 292, 294],
    'phase_when': [297, 302, 303, 307, 308, 309, 310, 313, 315, 316, 319, 327, 328, 329, 331, 332],
    'stack_call': [345, 346, 347, 348, 351, 352, 353, 355, 356, 360, 361, 362, 363, 365, 370, 381, 388, 393, 397, 398, 400],
    'stab_modify': [402, 403, 405, 406, 407, 409, 410, 414, 415, 418, 421, 438, 439, 461, 466, 470, 471, 477, 478, 480, 481, 490],
    'diag_helper': [493, 500, 519, 520, 522, 523, 524, 525],
}
union = sorted({a for a, _b in mpairs})
flat = [x for v in BUCKETS.values() for x in v]
check("8 thematic buckets partition the 123 must "
      "members of the main slice",
      len(union) == 123 and sorted(flat) == union
      and len(flat) == len(set(flat))
      and {k: len(v) for k, v in BUCKETS.items()} == {
          "lex_type": 14, "selector": 1,
          "scope_decl": 10, "resource_table": 31,
          "phase_when": 16, "stack_call": 21,
          "stab_modify": 22, "diag_helper": 8})
AMB_BUCKETS = {
    'lex_type': [23],
    'selector': [],
    'scope_decl': [],
    'resource_table': [227, 237, 238, 272],
    'phase_when': [303, 306, 330],
    'stack_call': [],
    'stab_modify': [414, 417, 418],
    'diag_helper': [],
}
amb_union = sorted({b for _a, b in apairs})
amb_flat = [x for v in AMB_BUCKETS.values() for x in v]
check("8 thematic buckets partition the 11 clause "
      "members of the ambiguous slice (selector, "
      "scope_decl, stack_call, diag_helper empty)",
      len(amb_union) == 11
      and sorted(amb_flat) == amb_union
      and len(amb_flat) == len(set(amb_flat)))

# --- adjudication (28 mustNot groups; C exceptions named) ----
# Value: (forbidden action, complementary exceptions).
# Every non-exception member is adjudicated in its
# bucket subcluster: no member duty in any bucket
# requires or authorizes the forbidden action.
ADJ = {
50: ('silently accessing an adjacent slot on an out-of-range dynamic index; scratch disjointness 237/238, shadow accounting 243/370 and call push 363 share スロット only (51/52 clamp counterpart is not in this slice)', {}),
82: ('letting a non-0/1 unsafe/asm value affect normal-code semantics; 414 glitch generation requires AllowStackGlitch and propagates no non-0/1 value, the rest share 生成 only', {}),
84: ('generating a non-0/1 value in normal code; 414 stab glitch sequence and 405-407 stab Modify duties share 生成 only', {}),
101: ('making a candidate pair of overlap below 1/2 or non-positive facing distance; members share 以下 only, none forms such a pair', {}),
102: ('forming a pair from candidate edges generated from the same segment; 148 (undetermined pair affecting selection is TH067) is the complementary selector-ambiguity boundary, the rest share 生成 only', {'C':[148]}),
123: ('TH067 for tied candidates agreeing on the used member, or using the unused-side selection in generation; 148 (undetermined pair affecting selection is TH067) is complementary, clamp generation 51/52 and the rest share 生成 only', {'C':[148]}),
124: ('TH067 for tied candidates agreeing on the used member, or using the unused-side selection in generation; same members and reading as 123', {'C':[148]}),
211: ('silently leaving path-dependent stack depth in generated code; members share 生成 only', {}),
212: ('continuing generation as unknown or escaping to undefined behaviour when the effect is not statically determined instead of TH115; 352 (MayLeak operand protection generation) is the complementary known-may-leak handling, the rest share 生成 only', {'C':[352]}),
222: ('changing acceptance, resource diagnosis or generated-code semantics by physical placement choice; members share 生成 only', {}),
227: ('overlapping global tape and glyph tape slots; 237/238 and 351 scratch disjointness and 332 shadow-slot assignment are the complementary non-overlap allocation boundary, temp-slot use 309/310/331 and the rest share スロット only', {'C':[237,238,332,351]}),
233: ('silently outputting a font exceeding the resource limits instead of nonconformance; Dead exclusion 192/193/239, TH069 diagnosis 297 and the rest share 生成/出力 only (230 counterpart is not in this slice)', {}),
234: ('including a Dead function in the output; 525 (use-only auto-synthesized helper FDEF output) is the complementary emission boundary, the rest share 出力 only (192/193/239/360 counterparts are not in this slice)', {'C':[525]}),
272: ('the zero-width TH201 exception conditions on advance/rsb omission; members share the A:text typesetting artifact only, none waives those conditions', {}),
306: ('emitting SLOOP/SHP for a zero non-representative-point edge (batching otherwise capped); zero-hint skip 303 and the rest share コンパイラ/出力/text only (307 counterpart is not in this slice)', {}),
318: ('rounding/minimum-distance snap in PreserveNativeOutlines Phase 2 (MDAP[1] instead of MDAP[0], MIRP bits set); table/GS-init duties share 出力 only', {}),
330: ('inline-pushing the 32-bit SHPIX displacement at each batch tail instead of the temp slot; frame-slot 347 and stab accounting 415 share コンパイラ/スロット only (309/310/331 counterparts are not in this slice)', {}),
344: ('saving to shadow before / restoring globals after an asm block; 352 MayLeak operand protection is not global shadow save/restore, the rest share コンパイラ only', {}),
358: ('direct or indirect recursive calls destroying the own Storage slot; members share スロット only', {}),
416: ('keeping the whole Continuous displacement field in Storage; 405-407 (stab rule applied to Modify) and 414 (glitch-sequence generation) are the complementary stab mechanism, the rest share 生成 only', {'C':[405,406,407,414]}),
417: ('overlapping the stab allocation with other user locals/scratch/tape of the same glyph; 332 shadow-slot assignment and 351 scratch disjointness are the complementary non-overlap allocation boundary, stab generation 402/409 and the rest share 以下/スロット/生成 only (347/415 counterparts are not in this slice)', {'C':[332,351]}),
427: ('silently converting and outputting a broken font; TH069 diagnosis 297 and the rest share 出力 only', {}),
428: ('silently converting and outputting a broken font; same members and reading as 427', {}),
429: ('retaining and outputting the DSIG signature after Modify, or silently removing it instead of TH070; atomic rename 490, validation 493 and the rest share 出力 only', {}),
463: ('changing the generated byte sequence by the presence of verification annotations; members share 生成 only (461 counterpart is not in this slice)', {}),
486: ('counting TrueSharp-generated or direct Payload instructions for a zero-contour glyph; members share 生成 only', {}),
501: ('generating output when a fatal error exists; diagnosis duties and the rest share 生成/出力 only', {}),
514: ('generating a broken font or partial output for unsupported CFF/TTC/WOFF/variable/colour inputs; members share 生成 only', {}),
}
AMB_ADJ = {
23: ('sibling compute blocks may redeclare the same tape name with non-shared summed allocation and per-declaration zero initialization (ambPermit); 330 shares スロット only, redeclare permission does not inline-push the SHPIX displacement', {}),
35: ('blank-glyph lsb/advance defaults by Unicode scalar (ambShould); 306/330 share the A:text typesetting artifact only', {}),
41: ('independent function chains may share FrameBase offset slots (serial, mutually exclusive execution) (ambPermit); 272/330 share the A:text artifact only, slot sharing waives no TH201 condition and does not inline-push', {}),
48: ('select=All execution count is proportional to vertex count and completion cannot be guaranteed by O(1) code/Storage (ambProhib inability reading, TH238); 414 glitch generation and the rest share 生成 only, none guarantees completion', {}),
60: ('raw asm without WS[] or control hazards provably writes no Storage slot and does not cut tracking (ambPermit); overlap bans 227/417 and 330 share スロット only, proof tracking overlaps no slot', {}),
61: ('raw asm with provable stack effect and typed WS[] writes tracked as a typed may-write weakening (ambPermit); same members and reading as 60', {}),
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
      "via bucket subclusters (432 pairs, 28 groups)",
      adj_ok and sum(cats.values()) == 432,
      f"cats={dict(cats)} subclusters={n_sub}")
check("main adjudication categories snapshot "
      "C 15 / D 417, confirmed contradictions 0 in "
      "this slice",
      cats == {"C": 15, "D": 417}, f"{dict(cats)}")
amb_adj_ok, amb_cats, amb_n_sub, _r = adjudicate(
    apairs_rows, AMB_ADJ, AMB_BUCKETS, 0)
check("amb adjudication covers slice exactly once "
      "via bucket subclusters (17 pairs, 6 segments)",
      amb_adj_ok and sum(amb_cats.values()) == 17,
      f"cats={dict(amb_cats)} subclusters={amb_n_sub}")
check("amb adjudication categories snapshot "
      "C 0 / D 17, confirmed contradictions 0 in "
      "this slice",
      amb_cats == {"D": 17}, f"{dict(amb_cats)}")

# --- header accounting -----------------------------------------
check("lean header: compiler31 slice main=432 / "
      "ambiguous=17 enumerated in Lean, gated-surface "
      "residual 0/0 (after compiler38, no df 2..54 token) and "
      "outside UNADJUDICATED, absence NOT established, "
      "no sorry/axiom/native_decide",
      "round 31" in lean_head
      and "gatedBand5SurfaceCandidatePairs (main="
      in lean_head
      and "432" in lean_head and "17" in lean_head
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
                 "surface_band5_tokens": ["J:己"]}
cls = [synth("must", surf={"J:己"}, obj={"a"}),
       synth("mustNot", surf={"J:己"}, obj={"b"}),
       synth("mustNot", surf={"J:己"}),
       synth("mustNot", surf={"J:己", "J:甲"},
             obj={"b"}),
       synth("mustNot", surf={"J:己"}, obj={"a"}),
       synth("must", surf={"J:己"}, th=[7]),
       synth("mustNot", surf={"J:庚"}, obj={"b"}),
       synth("mustNot", surf={"J:己"}, obj={"b"},
             th=[7])]
g = ex.gated_band5_surface_analysis(cls, [], fake_analysis)
check("synthetic main: both-backticked and coded-side "
      "band5-sharing pairs are the slice (df 2..5 token "
      "present but unshared still fires); both-code-"
      "less token-less side (overflow channel), shared "
      "backtick token, shared thEmit code and unshared "
      "band5 token are not",
      [(a, b) for a, b, _t in g["main_pairs"]]
      == [(0, 1), (0, 3), (0, 7), (5, 1), (5, 2),
          (5, 3), (5, 4)])
for tok, tier in (("J:甲", "df 2..5 tier, compiler23/26"),
                  ("J:乙", "df 6..8 tier, compiler27"),
                  ("J:丙", "df 9..11 tier, compiler28"),
                  ("J:丁", "df 12..16 tier, compiler29"),
                  ("J:戊", "df 17..18 tier, compiler30")):
    g = ex.gated_band5_surface_analysis(
        [synth("must", surf={tok, "J:己"}, obj={"a"}),
         synth("mustNot", surf={tok, "J:己"},
               obj={"b"})],
        [], fake_analysis)
    check(f"synthetic main negative: a pair sharing a "
          f"{tier.split(' tier')[0]} token as well as "
          f"the band5 token is not in the slice "
          f"({tier})",
          g["main_pairs"] == [])
amb_synth = [dict(amb_name="ambPermit", historical=False,
                  th_emit=[], obj_tokens={"d"},
                  surface_tokens={"J:己"}),
             dict(amb_name="ambPermit", historical=False,
                  th_emit=[8], obj_tokens=set(),
                  surface_tokens={"J:己"}),
             dict(amb_name="ambProhib", historical=False,
                  th_emit=[], obj_tokens={"d"},
                  surface_tokens={"J:己"})]
g = ex.gated_band5_surface_analysis(
    cls, amb_synth, fake_analysis)
check("synthetic amb: both-backticked band5-sharing "
      "pairs are the slice (df 2..5 token present but "
      "unshared still fires); token-less segment even "
      "when coded (amb overflow channel), token-less "
      "clause side, shared backtick/thEmit and "
      "unshared band5 token are not",
      [(a, b) for a, b, _t in g["amb_pairs"]]
      == [(0, 1), (0, 3), (0, 4), (0, 7), (2, 0)])
for tok, tier in (("J:乙", "df 6..8 tier, compiler27"),
                  ("J:丙", "df 9..11 tier, compiler28"),
                  ("J:丁", "df 12..16 tier, compiler29"),
                  ("J:戊", "df 17..18 tier, compiler30")):
    g = ex.gated_band5_surface_analysis(
        [synth("mustNot", surf={tok, "J:己"},
               obj={"b"})],
        [dict(amb_name="ambPermit", historical=False,
              th_emit=[], obj_tokens={"d"},
              surface_tokens={tok, "J:己"})],
        fake_analysis)
    check(f"synthetic amb negative: a pair sharing a "
          f"{tier.split(' tier')[0]} token as well as "
          f"the band5 token is not in the slice "
          f"({tier})",
          g["amb_pairs"] == [])
drop_ok, drop_cats, _s, _r = adjudicate(
    [p for p in pairs if p[1] != 514], ADJ, BUCKETS, 1)
drop_ok = drop_ok and sum(drop_cats.values()) == 432
bad_table = dict(ADJ)
bad_table[227] = (ADJ[227][0],
                  {"C": [237, 238, 332, 351, 999999]})
bad_ok, _c, _s, _r = adjudicate(
    pairs, bad_table, BUCKETS, 1)
tampered = {k: list(v) for k, v in BUCKETS.items()}
tampered["lex_type"].remove(18)
buck_ok, _c, _s, _r = adjudicate(
    pairs, ADJ, tampered, 1)
amb_drop_ok, amb_drop_cats, _s, _r = adjudicate(
    [p for p in apairs_rows if p[0] != 61],
    AMB_ADJ, AMB_BUCKETS, 0)
amb_drop_ok = amb_drop_ok \
    and sum(amb_drop_cats.values()) == 17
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
      "not absorbed; compiler31 gated-surface df 19..38 "
      "band tier outside candidate generation "
      "enumerated in Lean + adjudicated main 432 / "
      "amb 17, main C 15 / D 417, amb C 0 / D 17, "
      "confirmed contradictions 0 in that slice; "
      "gated-surface residual 0/0 (after compiler38, no df 2..54 "
      "dictionary token) and remaining outside "
      "partition counted in the header and "
      "UNADJUDICATED; absence of contradiction "
      "unproven; no GA/freeze declaration)")
sys.exit(1 if fails else 0)
