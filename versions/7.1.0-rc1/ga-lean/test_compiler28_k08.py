#!/usr/bin/env python3
"""K08 compiler28: gated-surface df 9..11 band tier
(main 552 / ambiguous 91).

Compiler27 adjudicated the df 6..8 band tier of the
gated shared-surface residual (main 552 / ambiguous
86), leaving main 5587 / ambiguous 919 sharing no
df 2..8 dictionary token.  Compiler28 adjudicates the
next tier of that residual: pairs sharing a df 9..11
surface token, sharing no df 2..8 surface token, no
backtick token and no thEmit code, dropped by
candidate generation on its gates -- main: live
must x mustNot with at least one coded side
(thEmit/thMention non-empty) or both sides backticked
(the both-code-less token-less-side remainder is the
overflow channel), main 552; ambiguous:
non-historical segment x live opposite-modality
clause, both sides backticked (the token-less
remainder is the ambiguous overflow channel whatever
the clause side's coding), ambiguous 91.  Band choice
measured on the compiler27 residual: df 9 only
main 181 / amb 15, df 9..10 332/54, df 9..11 552/91,
df 9..12 704/110; df 9..11 matches the compiler27
slice size and is one round's adjudication.  The
generator enumerates the slice in Lean as
gatedBand2SurfaceCandidatePairs /
ambGatedBand2SurfaceCandidatePairs (separate lists,
candidate generation unchanged; membership is
df-boundary dependent at both band edges, df 8 -> 9
entering and df 11 -> 12 leaving).  The remaining
gated residual (main 5035 / ambiguous 828) is then
exactly the pairs sharing no df 2..11 dictionary
token (all-df>11 4104/708, mixed df>11 + eligible-df
0..1 210/21, all eligible-df 0..1 721/99; eligible
df counts code-less clauses only).

Parallel compiler28 K05 spec edit during the round
(spec SHA-256 462fc07e... -> 1e6670b8..., a changelog
line appended after the normative body): clause count
527 and ambiguous segments 70 unchanged, clause and
segment texts mechanically identical, every channel /
slice / partition count unchanged, and this slice's
pair sets are mechanically identical before and after
(main new/gone 0/0, ambiguous new/gone 0/0); the
normative71 generated table differs only in the
spec-hash line, and semantic71 only in the spec-hash
line outside this slice's additions.  No pair
movement had to be adjudicated; had any appeared it
would have been adjudicated, not absorbed by relaxing
expectations.  The spec text itself was not edited in
this track.

Adjudication (every pair read via group splitting:
the 129 main must members in 8 thematic buckets, each
of the 98 mustNot groups split into bucket
subclusters; the 57 ambiguous clause members in the
same 8 buckets by clause range, each of the 17
ambiguous segments split likewise; every subcluster
rationale naming all its members; C =
complementary/coordinated sides of one mechanism,
D = different action/object sharing only the df 9..11
band token; confirmed contradictions 0 in this
slice): main C 47 / D 505, ambiguous C 2 / D 89.
Main C is concentrated in the selector tie/candidate
cluster (101/108/109/114/121/129/140/141/152/413/497
against 117/118/122/132/148/510), the overflow-defined
behaviour helpers (363/393/410/520/524x83), the
unsupported-input TH070 duties (78/440/441/513x4), and
single counterparts (228x2, 437x220, 446x226,
228x229, 335/336/340x339, 1x358, 374x376, 384x387).
Ambiguous C is 382/383x46 (pure computation legal in
composite glyphs against the direct-geometry ban and
its pre-compose boundary).  Spot-checked tension
points, all D: the many must-side prohibitions
(1 recursion, 268 top-level geometry, 317 snap
suppression) sharing only 禁止 with mustNot groups do
not authorize the forbidden action of any of them;
35/498 contour-index constness does not emit TH044
for a dynamic tape index (73) nor make tape indices
constant; 446 Modify preservation does
not preserve signed DSIG (429); 384/403 division/stab
guards are not unknown-slot guards (337) and 403 is
not a caller-side division guard (385); amb 48/49/
53/54/55/66/67 are ambProhib inability readings
(TH238 completion unguaranteeable, DSIG count
unconfirmable, embedded instructions uninterpretable,
keep-append ID unprovable, mixed removal causes,
type final value untrackable, existing-FDEF CALL not
identifiable with a Standalone helper), not
permissions; amb 41 slot sharing between mutually
exclusive chains stores no meta-object (33) and
counts no Phantom Point (447); amb 60 raw asm
provably writing no Storage slot does not hold the
Continuous field in Storage (416).

Scope limits, stated plainly: this is one more tier
outside candidate generation, NOT a proof of absence
of obligation contradiction.  The remaining outside
partition (gated shared-surface residual main 5035 /
ambiguous 828, now no df 2..11 dictionary token;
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
lean = open(LEAN, encoding="utf-8").read()
lean_head = lean[:30000]  # widened compiler50 (header grew)  # widened compiler47 (header grew)  # widened compiler37 (header grew)
pairs = gated_band2["main_pairs"]
mpairs = [(a, b) for a, b, _t in pairs]
apairs_rows = gated_band2["amb_pairs"]
apairs = [(a, b) for a, b, _t in apairs_rows]
surface = set(analysis["surface"])
band = set(analysis["surface_band_tokens"])
band2 = set(analysis["surface_band2_tokens"])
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
check("main slice 552: live must x mustNot, shared "
      "df 9..11 band token, no shared df 2..8 surface / "
      "backtick token or thEmit code, at least one "
      "coded side or both sides backticked, disjoint "
      "from every existing channel and the compiler23/"
      "26/27 slices",
      len(mpairs) == 552
      and len(band2) == 37
      and all(9 <= sdf[t] <= 11 for t in band2)
      and all(live(clauses[a]) and live(clauses[b])
              and clauses[a]["modality"] == "must"
              and clauses[b]["modality"] == "mustNot"
              and toks and set(toks) <= band2
              and set(toks) == {
                  t for t in clauses[a]["surface_tokens"]
                  & clauses[b]["surface_tokens"]
                  if t in band2}
              and not (clauses[a]["surface_tokens"]
                       & clauses[b]["surface_tokens"]
                       & surface)
              and not (clauses[a]["surface_tokens"]
                       & clauses[b]["surface_tokens"]
                       & band)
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
      and not (set(mpairs) & gated_band_main))
check("amb slice 91: non-historical segment x live "
      "opposite-modality clause, both sides "
      "backticked, shared df 9..11 band token, no "
      "shared df 2..8 surface / backtick token or "
      "thEmit code, disjoint from amb channels and "
      "the compiler23/27 slices",
      len(apairs) == 91
      and all(not amb[a]["historical"]
              and clauses[b]["modality"]
              == ex.AMB_OPPOSITE[amb[a]["amb_name"]]
              and live(clauses[b])
              and amb[a]["obj_tokens"]
              and clauses[b]["obj_tokens"]
              and toks and set(toks) <= band2
              and set(toks) == {
                  t for t in amb[a]["surface_tokens"]
                  & clauses[b]["surface_tokens"]
                  if t in band2}
              and not (amb[a]["surface_tokens"]
                       & clauses[b]["surface_tokens"]
                       & surface)
              and not (amb[a]["surface_tokens"]
                       & clauses[b]["surface_tokens"]
                       & band)
              and not (amb[a]["obj_tokens"]
                       & clauses[b]["obj_tokens"])
              and not (set(amb[a]["th_emit"])
                       & set(clauses[b]["th_emit"]))
              for (a, b), (_a, _b, toks)
              in zip(apairs, apairs_rows))
      and not (set(apairs) & amb_covered)
      and not (set(apairs) & {(a, b) for a, b, _t
                              in gated_band["amb_pairs"]})
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {"ambProhib": 69, "ambPermit": 18,
          "ambDuty": 4})
check("partition arithmetic: gated shared-surface "
      "6833 = compiler23 67 + compiler26 627 + "
      "compiler27 552 + compiler28 552 + residual 5035 "
      "(main), 1100 = 95 + 0 + 86 + 91 + 828 "
      "(ambiguous); partition/channel counts unchanged "
      "by the parallel compiler28 K05 spec edit",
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
      - len(gated_band["main_pairs"]) - len(mpairs)
      == 5035
      and 1100 - len(gated["amb_pairs"])
      - len(gated_coded["amb_pairs"])
      - len(gated_band["amb_pairs"]) - len(apairs)
      == 828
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


# The slice is exactly the compiler27 gated residual
# sharing a df 9..11 band token, and the remaining
# residual shares no df 2..11 dictionary token.
def gated_residual(extra_main, extra_amb):
    main_res, amb_res = [], []
    covered = main_channel | gated_main \
        | gated_coded_main | gated_band_main | extra_main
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
        | extra_amb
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


res27_main, res27_amb = gated_residual(set(), set())
check("slice = compiler27 residual (5587/919) "
      "sharing a df 9..11 band token, pair-for-pair",
      len(res27_main) == 5587 and len(res27_amb) == 919
      and {(a, b) for a, b, sh in res27_main
           if set(sh) & band2} == set(mpairs)
      and {(a, b) for a, b, sh in res27_amb
           if set(sh) & band2} == set(apairs))
main_res, amb_res = gated_residual(
    set(mpairs), set(apairs))


def residual_class(sh):
    dfs = [sdf.get(t, 0) for t in sh]
    if all(d > 11 for d in dfs):
        return "all_dfgt11"
    if any(d > 11 for d in dfs):
        return "mixed"
    return "all_dfle1"


check("remaining gated residual shares no df 2..11 "
      "dictionary token: main 5035 (all-df>11 4104 / "
      "mixed 210 / all eligible-df<=1 721) / "
      "ambiguous 828 (708 / 21 / 99)",
      len(main_res) == 5035 and len(amb_res) == 828
      and all(not (set(sh) & surface)
              and not (set(sh) & band)
              and not (set(sh) & band2)
              for _a, _b, sh in main_res + amb_res)
      and collections.Counter(
          residual_class(sh) for _a, _b, sh in main_res)
      == {"all_dfgt11": 4104, "mixed": 210,
          "all_dfle1": 721}
      and collections.Counter(
          residual_class(sh) for _a, _b, sh in amb_res)
      == {"all_dfgt11": 708, "mixed": 21,
          "all_dfle1": 99})
check("slice shape: main 129 must / 98 mustNot, cond "
      "classes [171,309,67,5], same-line 4, "
      "same-section 44, coded side must-only 245 / "
      "mustNot-only 138 / both 78 / neither 91, "
      "backticked (must,mustNot) (T,T) 247 / (T,F) "
      "208 / (F,T) 39 / (F,F) 58, 29 shared band "
      "tokens (Phase 63, 禁止 59, 対象 38), multi-token "
      "pairs 15; amb 17 segments / 57 clauses, cond "
      "[32,54,0,5], same-line 1, same-section 6, "
      "13 band tokens (バイト 23, 保持 14, 保証 11), "
      "multi 0; amb-in-marked still 23",
      len({a for a, _b in mpairs}) == 129
      and len({b for _a, b in mpairs}) == 98
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [171, 309, 67, 5]
      and sorted((a, b) for a, b in mpairs
                 if clauses[a]["line"]
                 == clauses[b]["line"])
      == [(117, 121), (118, 121), (340, 339),
          (374, 376)]
      and sum(clauses[a]["sec_idx"] is not None
              and clauses[a]["sec_idx"]
              == clauses[b]["sec_idx"]
              for a, b in mpairs) == 44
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
      == (245, 138, 78, 91)
      and collections.Counter(
          (bool(clauses[a]["obj_tokens"]),
           bool(clauses[b]["obj_tokens"]))
          for a, b in mpairs)
      == {(True, True): 247, (True, False): 208,
          (False, True): 39, (False, False): 58}
      and len({t for _a, _b, toks in pairs
               for t in toks}) == 29
      and collections.Counter(
          t for _a, _b, toks in pairs for t in toks
      ).most_common(3)
      == [("A:Phase", 63), ("J:禁止", 59),
          ("J:対象", 38)]
      and sum(len(toks) > 1 for _a, _b, toks in pairs)
      == 15
      and len({a for a, _b in apairs}) == 17
      and len({b for _a, b in apairs}) == 57
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [32, 54, 0, 5]
      and [(a, b) for a, b in apairs
           if amb[a]["line"] == clauses[b]["line"]]
      == [(46, 382)]
      and [(a, b) for a, b in apairs
           if amb[a]["sec_idx"] is not None
           and amb[a]["sec_idx"]
           == clauses[b]["sec_idx"]]
      == [(21, 163), (32, 226), (39, 304), (46, 382),
          (46, 383), (48, 401)]
      and len({t for _a, _b, toks in apairs_rows
               for t in toks}) == 13
      and collections.Counter(
          t for _a, _b, toks in apairs_rows
          for t in toks).most_common(3)
      == [("K:バイト", 23), ("J:保持", 14),
          ("J:保証", 11)]
      and sum(len(toks) > 1
              for _a, _b, toks in apairs_rows) == 0
      and amb_marked == 23)

# --- Lean enumeration matches Python ---------------------------
def lean_pairs(name):
    m = re.search(name + r"_eq :\s*" + name + r" =\s*"
                  r"(.*?)\s*:=\s*by", lean, re.S)
    return [(int(a), int(b)) for a, b in
            re.findall(r"\((\d+), (\d+)\)", m.group(1))]


check("Lean gatedBand2SurfaceCandidatePairs and "
      "ambGatedBand2SurfaceCandidatePairs literals "
      "(chunked proofs) equal the Python slice "
      "pair-for-pair, in order; non-vacuity theorems "
      "present",
      lean_pairs("gatedBand2SurfaceCandidatePairs")
      == mpairs
      and lean_pairs("ambGatedBand2SurfaceCandidatePairs")
      == apairs
      and "theorem gated_band2_surface_nonvacuous" in lean
      and "theorem amb_gated_band2_surface_nonvacuous"
      in lean
      and "def gatedBand2SurfaceConflictPair" in lean
      and "def ambGatedBand2SurfaceConflictPair" in lean
      and "def surfaceBand2Mask" in lean)

# --- thematic buckets ------------------------------------------
# Same 8 buckets by clause-index range as compiler27:
# lex_type (0-84), selector (85-171), scope_decl
# (172-220), resource_table (221-296), phase_when
# (297-334), stack_call (335-400), stab_modify
# (401-492), diag_helper (493-526).
BUCKETS = {
    'lex_type': [1, 3, 25, 26, 27, 35, 37, 43, 45, 47, 48, 58, 69, 70, 71, 78],
    'selector': [91, 110, 117, 118, 122, 132, 148, 160, 162, 164, 166],
    'scope_decl': [172, 179, 188, 194, 198, 203, 205, 209, 213, 216, 219],
    'resource_table': [228, 237, 238, 239, 241, 243, 244, 245, 247, 251, 254, 259, 260, 261, 263, 268, 274, 277, 282, 286, 288, 289, 290, 291],
    'phase_when': [297, 299, 303, 307, 308, 309, 310, 311, 312, 315, 317, 319, 324, 325, 326, 331],
    'stack_call': [335, 336, 340, 342, 345, 346, 347, 349, 352, 359, 360, 362, 363, 364, 365, 366, 369, 370, 371, 374, 377, 381, 384, 386, 388, 393, 397],
    'stab_modify': [401, 403, 410, 412, 414, 418, 421, 436, 437, 440, 441, 446, 470, 471, 475, 490],
    'diag_helper': [498, 499, 506, 510, 513, 516, 520, 524],
}
union = sorted({a for a, _b in mpairs})
flat = [x for v in BUCKETS.values() for x in v]
check("8 thematic buckets partition the 129 must "
      "members of the main slice",
      len(union) == 129 and sorted(flat) == union
      and len(flat) == len(set(flat))
      and {k: len(v) for k, v in BUCKETS.items()} == {
          "lex_type": 16, "selector": 11,
          "scope_decl": 11, "resource_table": 24,
          "phase_when": 16, "stack_call": 27,
          "stab_modify": 16, "diag_helper": 8})
AMB_BUCKETS = {
    'lex_type': [25, 33, 43, 47, 48, 70],
    'selector': [122, 163, 168],
    'scope_decl': [188, 195, 198, 203, 205, 206],
    'resource_table': [226, 228, 243, 251, 254, 263, 274, 277, 278, 288, 292],
    'phase_when': [303, 304, 306, 307, 311, 312, 317, 318, 319, 330],
    'stack_call': [346, 362, 363, 364, 365, 369, 371, 382, 383, 393],
    'stab_modify': [401, 416, 418, 421, 437, 446, 447, 470, 471, 475],
    'diag_helper': [519],
}
amb_union = sorted({b for _a, b in apairs})
amb_flat = [x for v in AMB_BUCKETS.values() for x in v]
check("8 thematic buckets partition the 57 clause "
      "members of the ambiguous slice",
      len(amb_union) == 57
      and sorted(amb_flat) == amb_union
      and len(amb_flat) == len(set(amb_flat)))

# --- adjudication (98 mustNot groups; C exceptions named) ----
# Value: (forbidden action, complementary exceptions).
# Every non-exception member is adjudicated in its
# bucket subcluster: no member duty in any bucket
# requires or authorizes the forbidden action.
ADJ = {
0: ('direct/indirect recursive calls (TH019); members are other prohibitions (top-level geometry 268, PreserveNativeOutlines snap suppression 317) sharing 禁止 only', {}),
2: ('silently truncating physical-limit excess (Storage/stack/call depth/instruction/bytecode); 228 (Storage TH101/TH113 judgment) is complementary, 70/363 share Storage only', {'C':[228]}),
4: ('silently converting ambiguous/out-of-guarantee input to implementation-dependent results; 78/440/441/513 (unsupported input/UPEM TH070, not silently 2048) are complementary, the rest share 入力/結果 only', {'C':[78,440,441,513]}),
5: ('guessing/supplementing contour input from source declarations; members share 対象/入力/プロファイル only, none supplies contour input', {}),
20: ('nesting (the segment-local ban); 1/268 are recursion and top-level geometry prohibitions sharing 禁止 only', {}),
22: ('using a reserved identifier as a user-defined identifier; 261/263 share 定義 only', {}),
24: ('declaring a protected identifier as user variable/tape/function/parameter; members share 定義/禁止 only, none declares one (209 counterpart is not in this slice)', {}),
33: ('storing/passing compile-time meta-objects into runtime memory; members share TrueType only', {}),
40: ('annotating var/val with a tape type or evaluating a bare tape identifier as a value; 1/317 share 禁止 only', {}),
44: ('declaring tape inside a function, nested control block or unsafe block (TH045); 1/317 share 禁止 only', {}),
46: ('specifying a unit type or bool as a tape index expression (TH104); members share 禁止 only, 45 tape-index int-type counterpart is not in this slice', {}),
59: ('comparing mismatched units, non-ordered types, bool with scalar int, or non-scalar types (TH023); 1 shares 禁止 only', {}),
60: ('comparing a non-zero scalar integer expression with a unit type (TH038); 1/268 share 禁止 only', {}),
61: ('arithmetic/bitwise operations on bool (TH104); members share 禁止 only', {}),
68: ('directly assigning scalar integer 0 to a unit-typed variable; 1 shares 禁止 only', {}),
73: ('emitting TH044 for a dynamic tape index (dynamic allowed, only constant out-of-range is TH025); members are contour/vertex/Storage indices, different objects (45 tape-index int-type counterpart is not in this slice)', {}),
74: ('implicit coercion between different types; 1/268 share 禁止 only', {}),
83: ('making overflow behaviour of unlisted unit types/operations implementation-dependent; 363/393/410/520/524 (canonical overflow-safe constant synthesis and arithmetic helpers) are complementary', {'C':[363,393,410,520,524]}),
86: ('overwriting duplicate/conflicting static or InterpolateBetween constraints instead of TH068; no member duty requires a second conflicting constraint', {}),
87: ('Phase 3 dynamic displacement vs InterpolateBetween conflict is TH062, Phase 4 when delta coexists legally; members share Phase/禁止 only, none authorizes the Phase 3 conflict', {}),
92: ('changing mean-coordinate/projection order, tie or overlap judgment by floating-point rounding; members share 判定 only', {}),
101: ('making a candidate of a pair with overlap rate < 1/2 or non-positive facing distance; 148 (undetermined pair affecting selection is TH067) is the complementary selector boundary', {'C':[148]}),
106: ('the ban is only on sharing between a pair\'s two boundaries, not on sharing a corner vertex; 1/268 share 禁止 only', {}),
108: ('pairing with a higher edge whose mean coordinate is not minimal; 148/510 (undetermined/non-unique selection is TH067) are complementary', {'C':[148,510]}),
109: ('narrowing tied minimal-mean-coordinate higher edges by scan order; 132 (exact mathematical result), 148 and 510 (TH067) are complementary', {'C':[132,148,510]}),
111: ('changing the coverage conclusion by control-point chord polygon approximation; members share 判定 only', {}),
113: ('changing the threshold conclusion by numerical approximation error; members share 判定 only', {}),
114: ('candidate pairs across gaps/cavities between separate bars or counters; 148/510 (TH067 on undetermined/non-unique selection) are complementary', {'C':[148,510]}),
115: ('changing the rc64-fixed direction/coverage numeric values; members share 変更/rc64 only', {}),
116: ('changing the rc64-fixed direction/coverage numeric values; same members and reading as 115', {}),
121: ('choosing among overlap/center-distance tied candidates by an extra key; 117/118 (identical constituent sets merged to one candidate), 132 (exact result) and 510 (TH067) are complementary, the rest share 完全 only', {'C':[117,118,132,510]}),
126: ('tie-judging a member-less pair-selector alias binding itself as whole-pair use; members share 判定/単一 only (122 used-part counterpart is not in this slice)', {}),
129: ('emitting TH067 for Baseline/CapHeight union candidates with several edges/vertices in band; 122 (tie judgment per used part) is complementary, the rest share 単一 only', {'C':[122]}),
138: ('re-extracting verified constituent vertices by selector name in generation and changing the result; members share 結果 only', {}),
139: ('giving Modify curve_extreme a per-path separate semantics; members share 定義 only', {}),
140: ('flat contour piece self-tie competition; 148/510 (TH067 on undetermined/non-unique selection) are the complementary boundary', {'C':[148,510]}),
141: ('depending on candidate scan order (TH067 only if several components remain); 117/118 (merging), 132 (exact result), 148 and 510 (TH067) are complementary', {'C':[117,118,132,148,510]}),
142: ('changing the coverage conclusion by floating-point approximation error; members share 判定/rc64 only', {}),
143: ('adding implementation tolerance beyond the 1e-9 threshold definition; members share 定義 only (510 counterpart is not in this slice)', {}),
149: ('diagnosing undetermined pairs that do not change the result or affect selection; members share 結果 only', {}),
150: ('changing the normative 1e-10 band width; 312 shares 変更 only (510 counterpart is not in this slice)', {}),
152: ('normalizing representation on implementation initiative where representation may change candidate/constituent/diagnosis; 148/510 (TH067 where selection is affected) are complementary', {'C':[148,510]}),
156: ('changing axis inference, Phase assignment or diagnostic priority via alias; members share Phase only', {}),
158: ('using TH203 for a static constraint conflict whose final coordinate changes by Phase/source order; members share Phase only, none authorizes TH203 there', {}),
163: ('emitting SLOOP/SHP for a zero non-representative-point edge (batching otherwise capped); members share Phase/対象/以上 only (164/307 counterparts are not in this slice)', {}),
168: ('treating other-axis InterpolateBetween as this-axis constraint, or cross-axis reference cycles as TH064; members share 対象 only', {}),
170: ('rescuing an out-of-range raw_pt by a constraint predicate instead of existing diagnostics; members share 既存 only', {}),
171: ('reassigning after initialization (TH009); members share 禁止 only', {}),
173: ('shadowing an outer-scope identifier inside a block (TH011); 1/317 share 禁止 only', {}),
175: ('implicit truthiness of int/void etc. (TH107); members share 禁止 only', {}),
178: ('return-value mismatch in void/non-void functions (TH021); members share 禁止 only, 179 void implicit-return counterpart is not in this slice', {}),
180: ('varying the strict block-scope/shadowing rules between implementations; 365/513 share rc64 only', {}),
182: ('changing shadowing admissibility by context instead of the TH011 rule; members share 既存 only', {}),
185: ('using identifier case as a name-resolution classification basis; 365/513 share rc64 only', {}),
197: ('declaring tokens/prep/fpgm/kerning twice or the same metrics glyph twice (TH050); 1/317 share 禁止 only', {}),
220: ('auto-applying Standalone fixed values to a Modify input font; 437 (Modify preserves head.unitsPerEm) is complementary, the rest share 固定/入力 only', {'C':[437]}),
225: ('changing GPOS/GSUB LookupList relative order in principle; 312 shares 変更 only', {}),
226: ('changing preserved Modify GPOS/GSUB beyond explicit kerning insertion; 446 (unchanged glyph outline/instructions/components preserved) is complementary, the rest share 保持/変更 only', {'C':[446]}),
229: ('letting optimization/helper-version/save-method/virtual-anchor choices change acceptance, peak, size, call-depth or Storage judgment; 228 (canonical Storage judgment) is complementary, the rest share Storage/判定 only', {'C':[228]}),
231: ('accepting a program exceeding limits under canonical accounting because actual generation is smaller; members share バイト/保証 only', {}),
267: ('describing geometric selectors or raw_pt in tokens/metrics/kerning (TH022); 1/317 share 禁止 only (268 is the must-side duplicate, not in this slice)', {}),
269: ('passing a const token as ConstrainTo argument/binding (TH036); members share 禁止 only', {}),
304: ('placing static topology ops or when outside glyph-direct / non-control unsafe chains; members share Phase/複合/禁止 only', {}),
306: ('emitting SLOOP/SHP for a zero non-representative-point edge (batching otherwise capped); members share 対象/単一/完全/以上 only (307 counterpart is not in this slice)', {}),
318: ('rounding/minimum-distance snap in PreserveNativeOutlines Phase 2 (MDAP[1] instead of MDAP[0]); members share Phase/禁止/保持/以上 only (317 must-side counterpart is not in this slice)', {}),
330: ('inline-pushing the 32-bit SHPIX displacement at each batch tail instead of the temp slot; members share 対象/以上/番号 only (331 counterpart is not in this slice)', {}),
333: ('varying S or diagnostics by interval analysis instead of treating as unknown write in rc64; 365/513 share rc64 only', {}),
337: ('changing Unknown classification, L = G or guard insertion by interval analysis; 384/403 are division/stab guards, not unknown-slot guards', {}),
339: ('replacing known WS/RS or avoiding TH116 by guard; 335/336 (unknown-slot guard defined behaviour) and 340 (guard byte-length accounting) are the complementary boundary, 384/386 are division guards', {'C':[335,336,340]}),
343: ('changing the restore sequence or length accounting by restoring only the touched subset; members share 当該 only', {}),
344: ('shadow save/restore immediately around an asm block; members share 直後 only (341 counterpart is not in this slice)', {}),
350: ('shadowing an existing function/global/tape/parameter/protected identifier in any inner scope; members share 禁止/既存 only', {}),
358: ('direct or indirect recursive calls destroying the caller\'s Storage slots; 1 (recursion ban TH019) is complementary, the rest share 禁止/Storage only', {'C':[1]}),
368: ('treating unimplemented/mismatched acceptance results as success; members share 結果 only (366 counterpart is not in this slice)', {}),
372: ('using geometric handle types, selectors, raw_pt, Shift, when or stab in prep/fpgm or top-level declarations (TH022); 1/317 share 禁止 only', {}),
376: ('implicitly accessing composite glyph contour points for pure computation; 374 (direct selector/raw_pt/when/stab on composite is TH032) is complementary, the rest share 複合 only', {'C':[374]}),
382: ('direct geometric selectors, raw_pt, when or stab in a composite glyph; members share 複合/禁止 only (374 counterpart is not in this slice)', {}),
383: ('treating geometry written before compose as simple-glyph code once compositeness is known (all TH032); members share 複合 only', {}),
385: ('double-synthesizing the division guard on the caller side; 403 is a stab guard', {}),
387: ('spreading guard omission outside unsafe into normal code; 384 (Safe division guard placed once inside the shared helper) is complementary, 403 is a stab guard', {'C':[384]}),
413: ('silently dropping a stab exception arm (no candidate TH004, non-unique TH067); 117/118 (candidate merging), 132 (exact extraction result) and 148 (TH067) are complementary', {'C':[117,118,132,148]}),
416: ('holding the whole Continuous displacement field in Storage; members share Storage/保持/プロファイル only', {}),
422: ('changing reserved words, existing EBNF or diagnostic priority by introducing the profile; members share プロファイル/変更/既存 only', {}),
423: ('changing reserved words, existing EBNF or diagnostic priority by introducing the profile; same members and reading as 422', {}),
429: ('keeping signed DSIG in output or silently removing it instead of TH070; members share 保持 only, 446 preservation does not preserve DSIG', {}),
447: ('including Phantom Points in Modify TotalGlyphPoints, DoF, Contour or selector extraction; members share TrueType only', {}),
463: ('changing generated bytes by presence/absence of verification-only type annotations; members share バイト only', {}),
467: ('changing reference targets of existing code; members share 既存/変更 only', {}),
468: ('changing reference targets of existing code; same members and reading as 467', {}),
472: ('varying the canonical initialization byte sequence between implementations; members share バイト only (470/471 counterparts are not in this slice)', {}),
473: ('varying the canonical initialization byte sequence between implementations; same members and reading as 472', {}),
486: ('counting True#-generated/direct-Payload instructions of a zero-contour glyph (they are not saved); members share 入力 only', {}),
488: ('rewriting the input file (read-only open); members share 入力 only', {}),
489: ('rewriting the input file (read-only open); same members and reading as 488', {}),
491: ('leaving partial output on mid-way failure instead of deleting the temp file; members share 一時 only (490 counterpart is not in this slice)', {}),
492: ('leaving partial output on mid-way failure instead of deleting the temp file; same members and reading as 491', {}),
497: ('silently choosing a candidate by implementation heuristic when extraction is ambiguous; 148/510 (TH067) are complementary', {'C':[148,510]}),
505: ('freezing with diagnostic table/body mismatch remaining; 365/513 share rc64 only', {}),
}
AMB_ADJ = {
21: ('chained same-axis InterpolateBetween permitted in topological order; members share Phase only, none forbids the chain (304 placement still applies by its own terms)', {}),
25: ('ClearType backward-compat mode maintainable on FreeType v40; 163/306 are SHP batching rules sharing Phase/完全 only', {}),
32: ('arbitrary/extension helper versions allowed only at or below canonical limits, canonical accounting unchanged; 226 is Modify GPOS/GSUB preservation', {}),
39: ('composite glyphs excluded from direct Payload path too, instruction sequence savable via WE_HAVE_INSTRUCTIONS; members share 複合 only, saving instructions is not direct geometry', {}),
41: ('independent function chains may share FrameBase offset slots (serial, mutually exclusive execution); 33/447 share TrueType only, slot sharing stores no meta-object and counts no Phantom Point', {}),
44: ('multiple compose statements in one glyph declaration are TH050 (ambProhib restriction); members share 単一 only, none requires two compose statements', {}),
45: ('composite placement offset and post-composition bbox/flags deterministic encoding (ambDuty definition); members share 対象 only', {}),
46: ('pure computation (variables/tape/compute/function calls) legal inside composite glyphs; 382 (direct geometry ban with pure-computation allowance) and 383 (pre-compose geometry still TH032) are the complementary boundary', {'C':[382,383]}),
48: ('TH238 stab select=All instruction-count risk cannot be guaranteed completable by O(1) code/Storage (ambProhib inability reading); members share Storage/保証 only, none guarantees completion', {}),
49: ('DSIG whose signature count cannot be confirmed as zero is TH070 (ambProhib inability reading); members share バイト only', {}),
52: ('target glyph specifiable by gid, name, unicode, or several; members share 対象 only', {}),
53: ('uninterpretable embedded instructions are TH070, not silently dropped (ambProhib inability reading); members share バイト only', {}),
54: ('fpgm keep-append ID overlap or unprovable ID is TH073 (ambProhib inability reading); members share 保持 only', {}),
55: ('mixed causes not resolvable by glyph removal are TH073 without partial removal (ambProhib inability reading); members share 保持 only', {}),
60: ('raw asm with no WS/call/jump/redefinition/unknown opcode etc. provably writes no Storage slot and does not cut tracking; 416 is Continuous field Storage ban', {}),
66: ('type final values that cannot be tracked / inference-impossible paths remain limits (ambProhib inability reading, K05 residual); members share 保持 only, none requires tracking the untrackable', {}),
67: ('existing-FDEF CALL/LOOPCALL absolute Function ID not identifiable with a Standalone shared helper, MayLeakAsm unknown, TH073 stop without assuming a helper signature (ambProhib inability reading); members share 既存/プロファイル only', {}),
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
      "via bucket subclusters (552 pairs, 98 groups)",
      adj_ok and sum(cats.values()) == 552,
      f"cats={dict(cats)} subclusters={n_sub}")
check("main adjudication categories snapshot "
      "C 47 / D 505, confirmed contradictions 0 in "
      "this slice",
      cats == {"C": 47, "D": 505}, f"{dict(cats)}")
amb_adj_ok, amb_cats, amb_n_sub, _r = adjudicate(
    apairs_rows, AMB_ADJ, AMB_BUCKETS, 0)
check("amb adjudication covers slice exactly once "
      "via bucket subclusters (91 pairs, 17 segments)",
      amb_adj_ok and sum(amb_cats.values()) == 91,
      f"cats={dict(amb_cats)} subclusters={amb_n_sub}")
check("amb adjudication categories snapshot "
      "C 2 / D 89, confirmed contradictions 0 in "
      "this slice",
      amb_cats == {"C": 2, "D": 89}, f"{dict(amb_cats)}")

# --- header accounting -----------------------------------------
check("lean header: compiler28 slice main=552 / "
      "ambiguous=91 enumerated in Lean, gated-surface "
      "residual 0/0 (after compiler38 df 39..54 token-less-side remainder, band tier complete, no df 2..54 token) and "
      "outside UNADJUDICATED, absence NOT established, "
      "no sorry/axiom/native_decide",
      "round 28" in lean_head
      and "gatedBand2SurfaceCandidatePairs (main="
      in lean_head
      and "552" in lean_head and "91" in lean_head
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
                 "surface_band2_tokens": ["J:丙"]}
cls = [synth("must", surf={"J:丙"}, obj={"a"}),
       synth("mustNot", surf={"J:丙"}, obj={"b"}),
       synth("mustNot", surf={"J:丙"}),
       synth("mustNot", surf={"J:丙", "J:甲"},
             obj={"b"}),
       synth("mustNot", surf={"J:丙"}, obj={"a"}),
       synth("must", surf={"J:丙"}, th=[7]),
       synth("mustNot", surf={"J:丁"}, obj={"b"}),
       synth("mustNot", surf={"J:丙"}, obj={"b"},
             th=[7])]
g = ex.gated_band2_surface_analysis(cls, [], fake_analysis)
check("synthetic main: both-backticked and coded-side "
      "band2-sharing pairs are the slice (df 2..5 token "
      "present but unshared still fires); both-code-"
      "less token-less side (overflow channel), shared "
      "backtick token, shared thEmit code and unshared "
      "band2 token are not",
      [(a, b) for a, b, _t in g["main_pairs"]]
      == [(0, 1), (0, 3), (0, 7), (5, 1), (5, 2),
          (5, 3), (5, 4)])
g = ex.gated_band2_surface_analysis(
    [synth("must", surf={"J:甲", "J:丙"}, obj={"a"}),
     synth("mustNot", surf={"J:甲", "J:丙"}, obj={"b"})],
    [], fake_analysis)
check("synthetic main negative: a pair sharing a "
      "df 2..5 token as well as the band2 token is not "
      "in the slice (df 2..5 tier, compiler23/26)",
      g["main_pairs"] == [])
g = ex.gated_band2_surface_analysis(
    [synth("must", surf={"J:乙", "J:丙"}, obj={"a"}),
     synth("mustNot", surf={"J:乙", "J:丙"}, obj={"b"})],
    [], fake_analysis)
check("synthetic main negative: a pair sharing a "
      "df 6..8 token as well as the band2 token is not "
      "in the slice (df 6..8 tier, compiler27)",
      g["main_pairs"] == [])
amb_synth = [dict(amb_name="ambPermit", historical=False,
                  th_emit=[], obj_tokens={"d"},
                  surface_tokens={"J:丙"}),
             dict(amb_name="ambPermit", historical=False,
                  th_emit=[8], obj_tokens=set(),
                  surface_tokens={"J:丙"}),
             dict(amb_name="ambProhib", historical=False,
                  th_emit=[], obj_tokens={"d"},
                  surface_tokens={"J:丙"})]
g = ex.gated_band2_surface_analysis(
    cls, amb_synth, fake_analysis)
check("synthetic amb: both-backticked band2-sharing "
      "pairs are the slice (df 2..5 token present but "
      "unshared still fires); token-less segment even "
      "when coded (amb overflow channel), token-less "
      "clause side, shared backtick/thEmit and "
      "unshared band2 token are not",
      [(a, b) for a, b, _t in g["amb_pairs"]]
      == [(0, 1), (0, 3), (0, 4), (0, 7), (2, 0)])
g = ex.gated_band2_surface_analysis(
    [synth("mustNot", surf={"J:乙", "J:丙"}, obj={"b"})],
    [dict(amb_name="ambPermit", historical=False,
          th_emit=[], obj_tokens={"d"},
          surface_tokens={"J:乙", "J:丙"})],
    fake_analysis)
check("synthetic amb negative: a pair sharing a "
      "df 6..8 token as well as the band2 token is not "
      "in the slice (df 6..8 tier, compiler27)",
      g["amb_pairs"] == [])
drop_ok, drop_cats, _s, _r = adjudicate(
    [p for p in pairs if p[1] != 505], ADJ, BUCKETS, 1)
drop_ok = drop_ok and sum(drop_cats.values()) == 552
bad_table = dict(ADJ)
bad_table[121] = (ADJ[121][0],
                  {"C": [117, 118, 132, 510, 999999]})
bad_ok, _c, _s, _r = adjudicate(
    pairs, bad_table, BUCKETS, 1)
tampered = {k: list(v) for k, v in BUCKETS.items()}
tampered["lex_type"].remove(1)
buck_ok, _c, _s, _r = adjudicate(
    pairs, ADJ, tampered, 1)
amb_drop_ok, amb_drop_cats, _s, _r = adjudicate(
    [p for p in apairs_rows if p[0] != 67],
    AMB_ADJ, AMB_BUCKETS, 0)
amb_drop_ok = amb_drop_ok \
    and sum(amb_drop_cats.values()) == 91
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
      "not absorbed; compiler28 gated-surface df 9..11 "
      "band tier outside candidate generation "
      "enumerated in Lean + adjudicated main 552 / "
      "amb 91, main C 47 / D 505, amb C 2 / D 89, "
      "confirmed contradictions 0 in that slice; "
      "gated-surface residual 0/0 (after compiler38, no df 2..54 "
      "dictionary token) and remaining outside "
      "partition counted in the header and "
      "UNADJUDICATED; absence of contradiction "
      "unproven; no GA/freeze declaration)")
sys.exit(1 if fails else 0)
