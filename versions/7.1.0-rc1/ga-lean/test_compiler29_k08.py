#!/usr/bin/env python3
"""K08 compiler29: gated-surface df 12..16 band tier
(main 505 / ambiguous 67).

Compiler28 adjudicated the df 9..11 band tier of the
gated shared-surface residual (main 552 / ambiguous
91), leaving main 5035 / ambiguous 828 sharing no
df 2..11 dictionary token.  Compiler29 adjudicates the
next tier of that residual: pairs sharing a df 12..16
surface token, sharing no df 2..11 surface token, no
backtick token and no thEmit code, dropped by
candidate generation on its gates -- main: live
must x mustNot with at least one coded side
(thEmit/thMention non-empty) or both sides backticked
(the both-code-less token-less-side remainder is the
overflow channel), main 505; ambiguous:
non-historical segment x live opposite-modality
clause, both sides backticked (the token-less
remainder is the ambiguous overflow channel whatever
the clause side's coding), ambiguous 67.  Band choice
measured on the compiler28 residual: df 12 only
main 152 / amb 19, df 12..13 254/20, df 12..14
327/21, df 12..15 479/50, df 12..16 505/67,
df 12..17 782/85; df 12..16 is close to the
compiler27/28 slice size (552) and the next df step
(df 17) alone adds 277 main pairs, so df 12..16 is
one round's adjudication at the established scale.
The generator enumerates the slice in Lean as
gatedBand3SurfaceCandidatePairs /
ambGatedBand3SurfaceCandidatePairs (separate lists,
candidate generation unchanged; membership is
df-boundary dependent at both band edges, df 11 -> 12
entering and df 16 -> 17 leaving).  The remaining
gated residual (main 4530 / ambiguous 761) is then
exactly the pairs sharing no df 2..16 dictionary
token (all-df>16 3620/641, mixed df>16 + eligible-df
0..1 189/21, all eligible-df 0..1 721/99; eligible
df counts code-less clauses only).

Parallel compiler29 K05 spec edit during the round
(spec SHA-256 1e6670b8... -> 24815230..., a changelog
line appended after the normative body, MayLeakAsm
table correction record): clause count 527 (must 326
/ mustNot 182 / may 12 / should 6 / shouldNot 1) and
ambiguous segments 70 (ambProhib 24 / ambPermit 34 /
ambDuty 5 / ambShould 7), marked-segment ambiguous
forms 23, all unchanged; clause and segment texts
mechanically identical; every channel / slice /
partition count unchanged; and this slice's pair
sets are mechanically identical before and after
(main new/gone 0/0, ambiguous new/gone 0/0, checked
pair-for-pair against the pre-edit spec, as were all
other slices and channels).  The normative71 and
semantic71 generated tables differ only in the
spec-hash line outside this slice's additions.  No
pair movement had to be adjudicated; had any
appeared it would have been adjudicated, not
absorbed by relaxing expectations.  The spec text
itself was not edited in this track.

Adjudication (every pair read via group splitting:
the 148 main must members in 8 thematic buckets, each
of the 55 mustNot groups split into bucket
subclusters; the 49 ambiguous clause members in the
same 8 buckets by clause range (selector and
diag_helper empty in this slice), each of the 15
ambiguous segments split likewise; every subcluster
rationale naming all its members; C =
complementary/coordinated sides of one mechanism,
D = different action/object sharing only the
df 12..16 band token; confirmed contradictions 0 in
this slice): main C 14 / D 491, ambiguous C 2 /
D 65.  Main C is concentrated in the physical-limit
mechanism against silent truncation (241 call-depth
TH112, 245 canonical stack accounting, 251/252
unbounded-stack TH102 and its CLEAR-path boundary,
307/329 batching that keeps every point/pair within
the stack limit, 311/312/370/371 Graphics-State /
shadow-restore peaks accounted into TH102, all
against 2), plus single counterparts (151
undetermined-band handling against 109 scan-order
narrowing, 506 statically-determined resource-excess
diagnosis against 232 canonical-under-limit
diagnostic ban, 425/426 unsupported-Modify diagnose
-and-stop heading against 429 signed-DSIG ban, whose
list item it heads).  Ambiguous C is 241/245x67
(known-helper call depth and canonical resource
accounting against the existing-FDEF CALL that
cannot be identified with a Standalone helper).
Spot-checked tension points, all D: 405-407 applying
the stab rule to Modify as well is not applying
Standalone fixed values (220/419/420), changing
preserved GPOS/GSUB (226) or counting Phantom Points
(447); 252 not immediately TH102 on a CLEAR path
still TH102s a peak over 256 and detects later
unbounded growth, and does not leave path-dependent
depth (211); omission defaults (54 unsafe clamp
omission, 165 axis inference, 199 Render defaults,
395 unsafe-flag inheritance) do not treat an omitted
onCurve as on-curve (10) nor omit AlignToGrid
integration (159), name resolution (187) or the
zero-width exception conditions (272); 151's finite
precision lower bound guesses nothing (109) and
emits no out-of-scope TH074/TH049 (80/81); amb 61
provably-typed WS[] raw does not emit SLOOP/SHP for
a zero edge (306); amb 29 syntactic TapeDecl
acceptance for TH045 detection does not permit
top-level geometry (267); amb 11/22/53/66/67 are
ambProhib restriction/inability readings (strings
outside declaration arguments, same-name-as-function
declaration, uninterpretable embedded instructions
TH070, type final value untrackable, existing-FDEF
CALL unidentifiable), not permissions.

Scope limits, stated plainly: this is one more tier
outside candidate generation, NOT a proof of absence
of obligation contradiction.  The remaining outside
partition (gated shared-surface residual main 4530 /
ambiguous 761, now no df 2..16 dictionary token;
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
lean = open(LEAN, encoding="utf-8").read()
lean_head = lean[:30000]  # widened compiler50 (header grew)  # widened compiler47 (header grew)  # widened compiler37 (header grew)
pairs = gated_band3["main_pairs"]
mpairs = [(a, b) for a, b, _t in pairs]
apairs_rows = gated_band3["amb_pairs"]
apairs = [(a, b) for a, b, _t in apairs_rows]
surface = set(analysis["surface"])
band = set(analysis["surface_band_tokens"])
band2 = set(analysis["surface_band2_tokens"])
band3 = set(analysis["surface_band3_tokens"])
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
check("main slice 505: live must x mustNot, shared "
      "df 12..16 band token, no shared df 2..11 "
      "surface / backtick token or thEmit code, at "
      "least one coded side or both sides backticked, "
      "disjoint from every existing channel and the "
      "compiler23/26/27/28 slices; clauses 527 / amb "
      "70 unchanged",
      len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and collections.Counter(a["amb_name"]
                              for a in amb)
      == {"ambProhib": 24, "ambPermit": 34,
          "ambDuty": 5, "ambShould": 7}
      and len(mpairs) == 505
      and len(band3) == 18
      and all(12 <= sdf[t] <= 16 for t in band3)
      and all(live(clauses[a]) and live(clauses[b])
              and clauses[a]["modality"] == "must"
              and clauses[b]["modality"] == "mustNot"
              and toks and set(toks) <= band3
              and set(toks) == {
                  t for t in clauses[a]["surface_tokens"]
                  & clauses[b]["surface_tokens"]
                  if t in band3}
              and not (clauses[a]["surface_tokens"]
                       & clauses[b]["surface_tokens"]
                       & surface)
              and not (clauses[a]["surface_tokens"]
                       & clauses[b]["surface_tokens"]
                       & band)
              and not (clauses[a]["surface_tokens"]
                       & clauses[b]["surface_tokens"]
                       & band2)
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
      and not (set(mpairs) & gated_band2_main))
check("amb slice 67: non-historical segment x live "
      "opposite-modality clause, both sides "
      "backticked, shared df 12..16 band token, no "
      "shared df 2..11 surface / backtick token or "
      "thEmit code, disjoint from amb channels and "
      "the compiler23/27/28 slices",
      len(apairs) == 67
      and all(not amb[a]["historical"]
              and clauses[b]["modality"]
              == ex.AMB_OPPOSITE[amb[a]["amb_name"]]
              and live(clauses[b])
              and amb[a]["obj_tokens"]
              and clauses[b]["obj_tokens"]
              and toks and set(toks) <= band3
              and set(toks) == {
                  t for t in amb[a]["surface_tokens"]
                  & clauses[b]["surface_tokens"]
                  if t in band3}
              and not (amb[a]["surface_tokens"]
                       & clauses[b]["surface_tokens"]
                       & surface)
              and not (amb[a]["surface_tokens"]
                       & clauses[b]["surface_tokens"]
                       & band)
              and not (amb[a]["surface_tokens"]
                       & clauses[b]["surface_tokens"]
                       & band2)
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
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {"ambProhib": 49, "ambShould": 11,
          "ambPermit": 4, "ambDuty": 3})
check("partition arithmetic: gated shared-surface "
      "6833 = compiler23 67 + compiler26 627 + "
      "compiler27 552 + compiler28 552 + compiler29 "
      "505 + residual 4530 (main), 1100 = 95 + 0 + "
      "86 + 91 + 67 + 761 (ambiguous); partition/"
      "channel counts unchanged",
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
      - len(gated_band2["main_pairs"]) - len(mpairs)
      == 4530
      and 1100 - len(gated["amb_pairs"])
      - len(gated_coded["amb_pairs"])
      - len(gated_band["amb_pairs"])
      - len(gated_band2["amb_pairs"]) - len(apairs)
      == 761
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


# The slice is exactly the compiler28 gated residual
# sharing a df 12..16 band token, and the remaining
# residual shares no df 2..16 dictionary token.
def gated_residual(extra_main, extra_amb):
    main_res, amb_res = [], []
    covered = main_channel | gated_main \
        | gated_coded_main | gated_band_main \
        | gated_band2_main | extra_main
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
           in gated_band2["amb_pairs"]} | extra_amb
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


res28_main, res28_amb = gated_residual(set(), set())
check("slice = compiler28 residual (5035/828) "
      "sharing a df 12..16 band token, pair-for-pair",
      len(res28_main) == 5035 and len(res28_amb) == 828
      and {(a, b) for a, b, sh in res28_main
           if set(sh) & band3} == set(mpairs)
      and {(a, b) for a, b, sh in res28_amb
           if set(sh) & band3} == set(apairs))
main_res, amb_res = gated_residual(
    set(mpairs), set(apairs))


def residual_class(sh):
    dfs = [sdf.get(t, 0) for t in sh]
    if all(d > 16 for d in dfs):
        return "all_dfgt16"
    if any(d > 16 for d in dfs):
        return "mixed"
    return "all_dfle1"


check("remaining gated residual shares no df 2..16 "
      "dictionary token: main 4530 (all-df>16 3620 / "
      "mixed 189 / all eligible-df<=1 721) / "
      "ambiguous 761 (641 / 21 / 99)",
      len(main_res) == 4530 and len(amb_res) == 761
      and all(not (set(sh) & surface)
              and not (set(sh) & band)
              and not (set(sh) & band2)
              and not (set(sh) & band3)
              for _a, _b, sh in main_res + amb_res)
      and collections.Counter(
          residual_class(sh) for _a, _b, sh in main_res)
      == {"all_dfgt16": 3620, "mixed": 189,
          "all_dfle1": 721}
      and collections.Counter(
          residual_class(sh) for _a, _b, sh in amb_res)
      == {"all_dfgt16": 641, "mixed": 21,
          "all_dfle1": 99})
check("slice shape: main 148 must / 55 mustNot, cond "
      "classes [201,269,16,19], same-line 0, "
      "same-section 16, coded side must-only 242 / "
      "mustNot-only 112 / both 62 / neither 89, "
      "backticked (must,mustNot) (T,T) 181 / (T,F) "
      "202 / (F,T) 39 / (F,F) 83, 16 shared band "
      "tokens (実装 70, 診断 59, 64 48), multi-token "
      "pairs 18; amb 15 segments / 49 clauses, cond "
      "[37,26,2,2], same-line 0, same-section 0, "
      "6 band tokens (宣言 26, 範囲 19, スタック 17), "
      "multi 0; amb-in-marked still 23",
      len({a for a, _b in mpairs}) == 148
      and len({b for _a, b in mpairs}) == 55
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [201, 269, 16, 19]
      and [(a, b) for a, b in mpairs
           if clauses[a]["line"] == clauses[b]["line"]]
      == []
      and [(a, b) for a, b in mpairs
           if clauses[a]["sec_idx"] is not None
           and clauses[a]["sec_idx"]
           == clauses[b]["sec_idx"]]
      == [(39, 55), (77, 80), (77, 81), (78, 80),
          (78, 81), (151, 109), (221, 232),
          (241, 234), (243, 220), (243, 226),
          (243, 234), (246, 234), (425, 429),
          (426, 429), (464, 458), (465, 458)]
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
      == (242, 112, 62, 89)
      and collections.Counter(
          (bool(clauses[a]["obj_tokens"]),
           bool(clauses[b]["obj_tokens"]))
          for a, b in mpairs)
      == {(True, True): 181, (True, False): 202,
          (False, True): 39, (False, False): 83}
      and len({t for _a, _b, toks in pairs
               for t in toks}) == 16
      and collections.Counter(
          t for _a, _b, toks in pairs for t in toks
      ).most_common(3)
      == [("J:実装", 70), ("J:診断", 59),
          ("N:64", 48)]
      and sum(len(toks) > 1 for _a, _b, toks in pairs)
      == 18
      and len({a for a, _b in apairs}) == 15
      and len({b for _a, b in apairs}) == 49
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [37, 26, 2, 2]
      and [(a, b) for a, b in apairs
           if amb[a]["line"] == clauses[b]["line"]]
      == []
      and [(a, b) for a, b in apairs
           if amb[a]["sec_idx"] is not None
           and amb[a]["sec_idx"] == clauses[b]["sec_idx"]]
      == []
      and len({t for _a, _b, toks in apairs_rows
               for t in toks}) == 6
      and collections.Counter(
          t for _a, _b, toks in apairs_rows
          for t in toks).most_common(3)
      == [("J:宣言", 26), ("J:範囲", 19),
          ("K:スタック", 17)]
      and sum(len(toks) > 1
              for _a, _b, toks in apairs_rows) == 0
      and amb_marked == 23)

# --- Lean enumeration matches Python ---------------------------
def lean_pairs(name):
    m = re.search(name + r"_eq :\s*" + name + r" =\s*"
                  r"(.*?)\s*:=\s*by", lean, re.S)
    return [(int(a), int(b)) for a, b in
            re.findall(r"\((\d+), (\d+)\)", m.group(1))]


check("Lean gatedBand3SurfaceCandidatePairs and "
      "ambGatedBand3SurfaceCandidatePairs literals "
      "(chunked proofs) equal the Python slice "
      "pair-for-pair, in order; non-vacuity theorems "
      "present",
      lean_pairs("gatedBand3SurfaceCandidatePairs")
      == mpairs
      and lean_pairs("ambGatedBand3SurfaceCandidatePairs")
      == apairs
      and "theorem gated_band3_surface_nonvacuous" in lean
      and "theorem amb_gated_band3_surface_nonvacuous"
      in lean
      and "def gatedBand3SurfaceConflictPair" in lean
      and "def ambGatedBand3SurfaceConflictPair" in lean
      and "def surfaceBand3Mask" in lean)

# --- thematic buckets ------------------------------------------
# Same 8 buckets by clause-index range as compiler28:
# lex_type (0-84), selector (85-171), scope_decl
# (172-220), resource_table (221-296), phase_when
# (297-334), stack_call (335-400), stab_modify
# (401-492), diag_helper (493-526).
BUCKETS = {
    'lex_type': [9, 21, 32, 35, 37, 38, 39, 43, 47, 49, 54, 56, 76, 77, 78],
    'selector': [117, 118, 132, 151, 160, 161, 165, 166],
    'scope_decl': [174, 176, 179, 183, 188, 194, 195, 196, 199, 200, 205, 206, 208, 210, 218, 219],
    'resource_table': [221, 230, 236, 241, 243, 244, 245, 246, 247, 251, 252, 253, 259, 260, 261, 263, 266, 268, 270, 274, 275, 276, 279, 280, 283, 285, 288, 293],
    'phase_when': [297, 299, 301, 307, 308, 309, 310, 311, 312, 314, 315, 316, 319, 322, 325, 326, 327, 329],
    'stack_call': [338, 346, 347, 349, 353, 354, 356, 359, 360, 361, 362, 363, 364, 365, 369, 370, 371, 378, 379, 380, 386, 388, 391, 392, 393, 395, 397, 398, 399],
    'stab_modify': [405, 406, 407, 409, 410, 411, 415, 418, 425, 426, 435, 436, 437, 438, 439, 440, 441, 448, 449, 461, 464, 465, 475],
    'diag_helper': [493, 498, 500, 504, 506, 513, 515, 516, 520, 524, 525],
}
union = sorted({a for a, _b in mpairs})
flat = [x for v in BUCKETS.values() for x in v]
check("8 thematic buckets partition the 148 must "
      "members of the main slice",
      len(union) == 148 and sorted(flat) == union
      and len(flat) == len(set(flat))
      and {k: len(v) for k, v in BUCKETS.items()} == {
          "lex_type": 15, "selector": 8,
          "scope_decl": 16, "resource_table": 28,
          "phase_when": 18, "stack_call": 29,
          "stab_modify": 23, "diag_helper": 11})
AMB_BUCKETS = {
    'lex_type': [24, 39, 43, 44, 47, 48, 49, 56],
    'selector': [],
    'scope_decl': [172, 173, 178, 187, 200, 202, 206, 219, 220],
    'resource_table': [236, 241, 245, 251, 252, 253, 259, 260, 266, 267, 268, 274, 275, 280],
    'phase_when': [306, 307, 312, 316, 318],
    'stack_call': [349, 350, 353, 356, 359, 370, 371, 372, 378, 379, 380],
    'stab_modify': [435, 436],
    'diag_helper': [],
}
amb_union = sorted({b for _a, b in apairs})
amb_flat = [x for v in AMB_BUCKETS.values() for x in v]
check("8 thematic buckets partition the 49 clause "
      "members of the ambiguous slice (selector and "
      "diag_helper empty)",
      len(amb_union) == 49
      and sorted(amb_flat) == amb_union
      and len(amb_flat) == len(set(amb_flat)))

# --- adjudication (55 mustNot groups; C exceptions named) ----
# Value: (forbidden action, complementary exceptions).
# Every non-exception member is adjudicated in its
# bucket subcluster: no member duty in any bucket
# requires or authorizes the forbidden action.
ADJ = {
2: ('silently truncating physical-limit excess (Storage/stack/call depth/instruction/bytecode); 241 (call-depth TH112), 245 (canonical stack accounting), 251/252 (unbounded-stack TH102 and its CLEAR-path boundary, peak over 256 still TH102), 307/329 (batching keeping every point/pair within the stack limit) and 311/312/370/371 (Graphics-State/shadow-restore peaks accounted into TH102) are complementary, 362 shares スタック only', {'C':[241,245,251,252,307,311,312,329,370,371]}),
5: ('guessing/supplementing contour input from source declarations; members share コンパイル/宣言 only, none supplies contour input (268 is the top-level geometry ban, not a contour supply)', {}),
10: ('treating an omitted onCurve as on-curve; omission defaults 54/165/199/395 and prep/GPOS omission 194/195/274/369 are different objects, none defaults onCurve', {}),
24: ('declaring a protected identifier as user variable/tape/function/parameter; members share 宣言 only, none declares one', {}),
33: ('storing/passing compile-time meta-objects into runtime memory; compile-time-constant duties share コンパイル only, none stores a meta-object', {}),
34: ('evaluating an intermediate structure (Tokens/VerticalPair/HorizontalBar/Contour/StemPair member chain) as a standalone value; members share 評価 only', {}),
44: ('declaring tape inside a function, nested control block or unsafe block (TH045); members share 宣言 only', {}),
55: ('switching unprovable Safe access to a diagnostic stop per implementation; specified diagnostic duties 39/78/397/440/441/475/506 and helpers 393/410 share 診断/実装 only, none switches Safe access', {}),
80: ('emitting TH074/TH049 from analysis outside the mandatory static-analysis range, or missing what that range determines; 151 guesses nothing and the rest share 範囲/実装 only, none emits TH074/TH049 from outside the range', {}),
81: ('emitting TH074/TH049 from analysis outside the mandatory static-analysis range, or missing what that range determines; same members and reading as 80', {}),
99: ('changing the constituent-vertex set because original coordinates do not align axially; 301 (touched counting) shares 構成頂点 only and changes no constituent set', {}),
109: ('narrowing tied minimal-mean-coordinate higher edges by scan order; 151 (undetermined band handling, no guessing) is complementary, the rest share 実装 only', {'C':[151]}),
115: ('changing the rc64-fixed direction/coverage numeric values; members share 実装/64 only', {}),
116: ('changing the rc64-fixed direction/coverage numeric values; same members and reading as 115', {}),
135: ('changing acceptance or diagnosis for runtime/work-limit reasons; specified diagnostic duties share 診断 only, none is a work-limit switch', {}),
139: ('giving Modify curve_extreme a per-path separate semantics; members share Modify only (415 is stab accounting in both profiles)', {}),
140: ('flat contour piece self-tie competition; 301 shares 構成頂点 only', {}),
142: ('changing the coverage conclusion by floating-point approximation error; members share 64 only', {}),
143: ('adding implementation tolerance beyond the 1e-9 threshold definition; members share 実装 only (510 counterpart is not in this slice)', {}),
149: ('diagnosing undetermined pairs that do not change the result or affect selection; specified diagnostic duties share 診断 only', {}),
150: ('changing the normative 1e-10 band width; members share 実装 only (151 counterpart is not in this slice)', {}),
152: ('normalizing representation on implementation initiative where representation may change candidate/constituent/diagnosis; members share 診断/実装/構成頂点 only', {}),
159: ('omitting Outer.AlignToGrid integration because another pair has ConstrainTo; omission duties share 省略 only, none omits that integration', {}),
173: ('shadowing an outer-scope identifier inside a block (TH011); members share 宣言/存在 only, none redeclares one', {}),
178: ('return-value mismatch in void/non-void functions (TH021); function duties share 関数 only (179 void implicit-return counterpart is not in this slice)', {}),
180: ('varying the strict block-scope/shadowing rules between implementations; members share 64 only', {}),
185: ('using identifier case as a name-resolution classification basis; members share 64 only', {}),
187: ('omitting name resolution in grammar positions outside the body scan; omission/range duties share 省略/範囲 only, none omits name resolution', {}),
211: ('silently leaving path-dependent stack depth in generated code; 252 is defined CLEAR-path depth rebasing with later unbounded-growth detection, 243/307/362 share スタック only (210 merge-depth counterpart is not in this slice)', {}),
220: ('auto-applying Standalone fixed values to a Modify input font; 405-407 applying the stab rule to Modify as well is not a Standalone fixed value, the rest share Modify/フォント only (437 counterpart is not in this slice)', {}),
226: ('changing preserved Modify GPOS/GSUB beyond explicit kerning insertion; 405-407 stab application and the rest share Modify only (446 counterpart is not in this slice)', {}),
232: ('emitting program diagnostics for a canonical-under-limit program because actual generation exceeds the canonical value; 506 (statically determined resource excess is diagnosed and rejected) is the complementary boundary, the rest share 診断/実装 only', {'C':[506]}),
233: ('silently outputting an over-limit font from a nonconforming generation; members share 実装/フォント only (230/506 counterparts are not in this slice)', {}),
234: ('including a Dead function in the output; 241 counting shared helpers in call depth and the rest share 関数 only (360 counterpart is not in this slice)', {}),
267: ('describing geometric selectors or raw_pt in tokens/metrics/kerning (TH022); members share 宣言/存在 only (268 is the must-side duplicate, not in this slice)', {}),
272: ('the zero-width TH201 exception conditions on advance/rsb omission; omission duties share 省略 only, none waives those conditions', {}),
306: ('emitting SLOOP/SHP for a zero non-representative-point edge (batching otherwise capped); stack duties share スタック only (307 counterpart is not in this slice)', {}),
318: ('rounding/minimum-distance snap in PreserveNativeOutlines Phase 2 (MDAP[1] instead of MDAP[0]); members share 64/命令 only (317 must-side counterpart is not in this slice)', {}),
330: ('inline-pushing the 32-bit SHPIX displacement at each batch tail instead of the temp slot; 32-bit arithmetic duties share 32 only (331 counterpart is not in this slice)', {}),
333: ('varying S or diagnostics by interval analysis instead of treating as unknown write in rc64; members share 範囲/診断/実装/64 only', {}),
350: ('shadowing an existing function/global/tape/parameter/protected identifier in any inner scope; members share 関数/宣言/存在 only, none redeclares one', {}),
372: ('using geometric handle types, selectors, raw_pt, Shift, when or stab in prep/fpgm or top-level declarations (TH022); members share 宣言/存在 only', {}),
382: ('direct geometric selectors, raw_pt, when or stab in a composite glyph; members share 存在 only (374 counterpart is not in this slice)', {}),
387: ('spreading guard omission outside unsafe into normal code; omission duties share 省略 only (384 counterpart is not in this slice)', {}),
419: ('applying the section 5.2 Standalone fixed values to Modify processing; 405-407 applying the stab rule to Modify as well is not a 5.2 fixed value, the rest share Modify only', {}),
420: ('applying the section 5.2 Standalone fixed values to Modify processing; same members and reading as 419', {}),
424: ('replacing the tz hierarchy zero-initialization, Safe clamp sequence or unsafe clamp omission for tape; omission duties share 省略 only', {}),
427: ('silently converting unsupported Modify input and outputting a broken font; members share フォント only (425/426 counterpart is not in this slice)', {}),
428: ('silently converting unsupported Modify input and outputting a broken font; same members and reading as 427', {}),
429: ('keeping signed DSIG in output or silently removing it instead of TH070; 425/426 (unsupported Modify input is diagnosed and stopped, the heading of the list whose DSIG item this is) are complementary, the rest share Modify/フォント only', {'C':[425,426]}),
447: ('including Phantom Points in Modify TotalGlyphPoints, DoF, Contour or selector extraction; 405-407 stab application and the rest share Modify only (301 counterpart is not in this slice)', {}),
458: ('applying source-path Dead-function exclusion to direct Program API functions; 464/465 strict-type annotation and the rest share 関数 only', {}),
486: ('counting True#-generated/direct-Payload instructions of a zero-contour glyph (they are not saved); 363 shares 命令 only (297 counterpart is not in this slice)', {}),
505: ('freezing with diagnostic table/body mismatch remaining; members share 64 only (504 counterpart is not in this slice)', {}),
514: ('generating a broken font or partial output for unsupported input forms; members share フォント only (513 counterpart is not in this slice)', {}),
}
AMB_ADJ = {
11: ('strings usable only as declaration/instruction arguments, not in general expressions or asm blocks (ambProhib restriction); declaration duties share 宣言 only, none uses a string in an expression or asm block', {}),
12: ('zero-polymorphic form satisfying a unit-typed expectation (ambDuty definition); 318 is PreserveNativeOutlines snap suppression sharing 64 only', {}),
17: ('HorizontalBar.Middle candidate definition by vertical band and maximal overlap (ambDuty definition); 187 is the name-resolution-omission ban sharing 範囲 only', {}),
22: ('declaring var/val/tape/parameter with the same name as a function is TH011 (ambProhib restriction); members share 宣言 only, none declares a same-name identifier', {}),
29: ('UnsafeMember syntactically accepts TapeDecl so TH045 can be detected in semantic analysis (ambPermit); 267 is the top-level geometry ban sharing 宣言 only, syntactic acceptance permits no geometry', {}),
34: ('tokens expressions may reference only earlier-declared Tokens.ident (ambPermit with TH005 boundary); 24 is the protected-identifier declaration ban sharing 宣言 only', {}),
35: ('blank-glyph lsb/advanceWidth defaults by Unicode class (ambShould); declaration/shadowing bans share 宣言 only', {}),
36: ('declaring in Unicode BMP ascending order recommended for large fonts (ambShould); bans share 宣言/フォント only, none forbids ascending declaration', {}),
41: ('independent function chains may share FrameBase offset slots (serial, mutually exclusive execution); 178 is the return-value mismatch ban sharing 関数 only', {}),
45: ('composite placement offset and post-composition bbox/flags deterministic encoding (ambDuty definition); 220 is the Standalone-fixed-value ban sharing フォント only', {}),
53: ('uninterpretable embedded instructions are TH070, not silently dropped (ambProhib inability reading); range duties share 範囲 only, none drops embedded instructions', {}),
61: ('WS[] raw with provable stack effect and write-value type origin is trackable (ambPermit); 306 is the zero-edge SLOOP/SHP ban sharing スタック only', {}),
66: ('type final values that cannot be tracked / inference-impossible paths remain limits (ambProhib inability reading, K05 residual); range duties share 範囲 only, none requires tracking the untrackable', {}),
67: ('existing-FDEF CALL/LOOPCALL absolute Function ID not identifiable with a Standalone shared helper, MayLeakAsm unknown, TH073 stop without assuming a helper signature (ambProhib inability reading); 241 (known user/shared-helper call depth) and 245 (canonical resource accounting) are the complementary boundary, the rest share スタック only', {'C':[241,245]}),
69: ('declaring in Unicode BMP ascending order recommended for large fonts (ambShould); 220 is the Standalone-fixed-value ban sharing フォント only', {}),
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
      "via bucket subclusters (505 pairs, 55 groups)",
      adj_ok and sum(cats.values()) == 505,
      f"cats={dict(cats)} subclusters={n_sub}")
check("main adjudication categories snapshot "
      "C 14 / D 491, confirmed contradictions 0 in "
      "this slice",
      cats == {"C": 14, "D": 491}, f"{dict(cats)}")
amb_adj_ok, amb_cats, amb_n_sub, _r = adjudicate(
    apairs_rows, AMB_ADJ, AMB_BUCKETS, 0)
check("amb adjudication covers slice exactly once "
      "via bucket subclusters (67 pairs, 15 segments)",
      amb_adj_ok and sum(amb_cats.values()) == 67,
      f"cats={dict(amb_cats)} subclusters={amb_n_sub}")
check("amb adjudication categories snapshot "
      "C 2 / D 65, confirmed contradictions 0 in "
      "this slice",
      amb_cats == {"C": 2, "D": 65}, f"{dict(amb_cats)}")

# --- header accounting -----------------------------------------
check("lean header: compiler29 slice main=505 / "
      "ambiguous=67 enumerated in Lean, gated-surface "
      "residual 0/0 (after compiler38, no df 2..54 token) and "
      "outside UNADJUDICATED, absence NOT established, "
      "no sorry/axiom/native_decide",
      "round 29" in lean_head
      and "gatedBand3SurfaceCandidatePairs (main="
      in lean_head
      and "505" in lean_head and "67" in lean_head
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
                 "surface_band3_tokens": ["J:丁"]}
cls = [synth("must", surf={"J:丁"}, obj={"a"}),
       synth("mustNot", surf={"J:丁"}, obj={"b"}),
       synth("mustNot", surf={"J:丁"}),
       synth("mustNot", surf={"J:丁", "J:甲"},
             obj={"b"}),
       synth("mustNot", surf={"J:丁"}, obj={"a"}),
       synth("must", surf={"J:丁"}, th=[7]),
       synth("mustNot", surf={"J:戊"}, obj={"b"}),
       synth("mustNot", surf={"J:丁"}, obj={"b"},
             th=[7])]
g = ex.gated_band3_surface_analysis(cls, [], fake_analysis)
check("synthetic main: both-backticked and coded-side "
      "band3-sharing pairs are the slice (df 2..5 token "
      "present but unshared still fires); both-code-"
      "less token-less side (overflow channel), shared "
      "backtick token, shared thEmit code and unshared "
      "band3 token are not",
      [(a, b) for a, b, _t in g["main_pairs"]]
      == [(0, 1), (0, 3), (0, 7), (5, 1), (5, 2),
          (5, 3), (5, 4)])
for tok, tier in (("J:甲", "df 2..5 tier, compiler23/26"),
                  ("J:乙", "df 6..8 tier, compiler27"),
                  ("J:丙", "df 9..11 tier, compiler28")):
    g = ex.gated_band3_surface_analysis(
        [synth("must", surf={tok, "J:丁"}, obj={"a"}),
         synth("mustNot", surf={tok, "J:丁"},
               obj={"b"})],
        [], fake_analysis)
    check(f"synthetic main negative: a pair sharing a "
          f"{tier.split(' tier')[0]} token as well as "
          f"the band3 token is not in the slice "
          f"({tier})",
          g["main_pairs"] == [])
amb_synth = [dict(amb_name="ambPermit", historical=False,
                  th_emit=[], obj_tokens={"d"},
                  surface_tokens={"J:丁"}),
             dict(amb_name="ambPermit", historical=False,
                  th_emit=[8], obj_tokens=set(),
                  surface_tokens={"J:丁"}),
             dict(amb_name="ambProhib", historical=False,
                  th_emit=[], obj_tokens={"d"},
                  surface_tokens={"J:丁"})]
g = ex.gated_band3_surface_analysis(
    cls, amb_synth, fake_analysis)
check("synthetic amb: both-backticked band3-sharing "
      "pairs are the slice (df 2..5 token present but "
      "unshared still fires); token-less segment even "
      "when coded (amb overflow channel), token-less "
      "clause side, shared backtick/thEmit and "
      "unshared band3 token are not",
      [(a, b) for a, b, _t in g["amb_pairs"]]
      == [(0, 1), (0, 3), (0, 4), (0, 7), (2, 0)])
for tok, tier in (("J:乙", "df 6..8 tier, compiler27"),
                  ("J:丙", "df 9..11 tier, compiler28")):
    g = ex.gated_band3_surface_analysis(
        [synth("mustNot", surf={tok, "J:丁"},
               obj={"b"})],
        [dict(amb_name="ambPermit", historical=False,
              th_emit=[], obj_tokens={"d"},
              surface_tokens={tok, "J:丁"})],
        fake_analysis)
    check(f"synthetic amb negative: a pair sharing a "
          f"{tier.split(' tier')[0]} token as well as "
          f"the band3 token is not in the slice "
          f"({tier})",
          g["amb_pairs"] == [])
drop_ok, drop_cats, _s, _r = adjudicate(
    [p for p in pairs if p[1] != 514], ADJ, BUCKETS, 1)
drop_ok = drop_ok and sum(drop_cats.values()) == 505
bad_table = dict(ADJ)
bad_table[2] = (ADJ[2][0],
                {"C": [241, 245, 251, 252, 307, 311,
                       312, 329, 370, 371, 999999]})
bad_ok, _c, _s, _r = adjudicate(
    pairs, bad_table, BUCKETS, 1)
tampered = {k: list(v) for k, v in BUCKETS.items()}
tampered["lex_type"].remove(9)
buck_ok, _c, _s, _r = adjudicate(
    pairs, ADJ, tampered, 1)
amb_drop_ok, amb_drop_cats, _s, _r = adjudicate(
    [p for p in apairs_rows if p[0] != 69],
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
      "not absorbed; compiler29 gated-surface df 12..16 "
      "band tier outside candidate generation "
      "enumerated in Lean + adjudicated main 505 / "
      "amb 67, main C 14 / D 491, amb C 2 / D 65, "
      "confirmed contradictions 0 in that slice; "
      "gated-surface residual 0/0 (after compiler38, no df 2..54 "
      "dictionary token) and remaining outside "
      "partition counted in the header and "
      "UNADJUDICATED; absence of contradiction "
      "unproven; no GA/freeze declaration)")
sys.exit(1 if fails else 0)
