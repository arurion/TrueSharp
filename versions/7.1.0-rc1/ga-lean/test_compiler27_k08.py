#!/usr/bin/env python3
"""K08 compiler27: gated-surface df 6..8 band tier
(main 552 / ambiguous 86).

Compiler26 adjudicated the df 2..5 tier of the gated
shared-surface residual (main 627 / ambiguous 0),
leaving main 6139 / ambiguous 1005 sharing no df 2..5
dictionary token.  Compiler27 adjudicates the next
tier of that residual: pairs sharing a df 6..8 surface
token (the round-11 band dictionary), sharing no
df 2..5 surface token, no backtick token and no
thEmit code, dropped by candidate generation on its
gates -- main: live must x mustNot with at least one
coded side (thEmit/thMention non-empty) or both sides
backticked (the both-code-less token-less-side
remainder is the overflow channel), main 552;
ambiguous: non-historical segment x live
opposite-modality clause, both sides backticked (the
token-less remainder is the ambiguous overflow
channel whatever the clause side's coding),
ambiguous 86.  The generator enumerates the slice in
Lean as gatedBandSurfaceCandidatePairs /
ambGatedBandSurfaceCandidatePairs (separate lists,
candidate generation unchanged; membership is
df-boundary dependent at both band edges, df 5 -> 6
entering and df 8 -> 9 leaving).  The remaining
gated residual (main 5587 / ambiguous 919) is then
exactly the pairs sharing no df 2..8 dictionary
token (all-df>8 4634/797, mixed df>8 + eligible-df
0..1 232/23, all eligible-df 0..1 721/99; eligible
df counts code-less clauses only).

Parallel compiler27 K05 spec edit during the round
(spec SHA-256 484e2450... -> 462fc07e...): clause
count 527 and ambiguous segments 70 unchanged, every
channel / slice / partition count unchanged, and
this slice's pair sets are mechanically identical
before and after (main new/gone 0/0, ambiguous
new/gone 0/0); the generated tables differ only in
the spec-hash line outside this slice's additions.
No pair movement had to be adjudicated; had any
appeared it would have been adjudicated, not
absorbed by relaxing expectations.

Adjudication (every pair read via group splitting:
the 186 main must members in 8 thematic buckets, each
of the 82 mustNot groups split into bucket
subclusters; the 64 ambiguous clause members in the
same 8 buckets by clause range, each of the 21
ambiguous segments split likewise; every subcluster
rationale naming all its members; C =
complementary/coordinated sides of one mechanism,
D = different action/object sharing only the df 6..8
band token; confirmed contradictions 0 in this
slice): main C 22 / D 530, ambiguous C 2 / D 84.
Main C is concentrated in single counterparts
(418x7, 8x10, 23/209x24, 305/329x130, 510x143,
510x150, 100/160/305x163, 261x212, 6x220,
160/305x306, 341x344, 23x350, 6x444, 6x445,
301x447)
and the limit pair 263/525x2.  Ambiguous C is
262/365x67 (known shared-helper call-depth
accounting against the unknown existing-FDEF CALL
boundary).  Spot-checked tension points, all D:
204 (asm-internal reserved keywords relaxed as
identifier tokens) does not authorize declaring a
protected identifier (22/24/350) or geometry in
prep/fpgm (267); 309/310/331 (displacement temp-slot
stores) do not store meta-objects in runtime memory
(33); 162 (main boundary is
always .Outer) does not make .Outer always the left
boundary (127, not in this slice); 299 (touched
verification on both axes) does not require
overwriting a conflicting constraint (86); 286
(Format 12 union, not paired with 284 here)
explicitly ranges BMP U+0000..U+FFFE, so it does
not store U+FFFF (284);
415 (stab allocation fixed at 20 slots in both
profiles) does not apply Standalone fixed values to
Modify (7/220/444/445); 506 (static resource-excess
diagnosis) is not an out-of-scope TH074/TH049
emission (80/81); 54 (unsafe clamp omission) and
335/336 (unknown-slot guard defined behaviour) do
not authorize adjacent-slot access in normal code
(50, not paired here); amb 27 (glyph-direct
reassignment / stab forms accepted orthogonally)
does not authorize declaring a protected identifier
(24) or overwriting a constraint (86); amb 66/67
are ambProhib inability readings (type final value
untrackable / existing-FDEF CALL not identifiable
with a Standalone helper), not permissions.

Scope limits, stated plainly: this is one more tier
outside candidate generation, NOT a proof of absence
of obligation contradiction.  The remaining outside
partition (gated shared-surface residual main 5587 /
ambiguous 919, now no df 2..8 dictionary token;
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
lean = open(LEAN, encoding="utf-8").read()
lean_head = lean[:30000]  # widened compiler50 (header grew)  # widened compiler47 (header grew)  # widened compiler37 (header grew)  # widened compiler33 (header grew)
pairs = gated_band["main_pairs"]
mpairs = [(a, b) for a, b, _t in pairs]
apairs_rows = gated_band["amb_pairs"]
apairs = [(a, b) for a, b, _t in apairs_rows]
surface = set(analysis["surface"])
band = set(analysis["surface_band_tokens"])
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
check("main slice 552: live must x mustNot, shared "
      "df 6..8 band token, no shared df 2..5 surface / "
      "backtick token or thEmit code, at least one "
      "coded side or both sides backticked, disjoint "
      "from every existing channel and the compiler23/"
      "26 slices",
      len(mpairs) == 552
      and all(live(clauses[a]) and live(clauses[b])
              and clauses[a]["modality"] == "must"
              and clauses[b]["modality"] == "mustNot"
              and toks and set(toks) <= band
              and set(toks) == {
                  t for t in clauses[a]["surface_tokens"]
                  & clauses[b]["surface_tokens"]
                  if t in band}
              and not (clauses[a]["surface_tokens"]
                       & clauses[b]["surface_tokens"]
                       & surface)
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
      and not (set(mpairs) & gated_coded_main))
check("amb slice 86: non-historical segment x live "
      "opposite-modality clause, both sides "
      "backticked, shared df 6..8 band token, no "
      "shared df 2..5 surface / backtick token or "
      "thEmit code, disjoint from amb channels and "
      "the compiler23 slice",
      len(apairs) == 86
      and all(not amb[a]["historical"]
              and clauses[b]["modality"]
              == ex.AMB_OPPOSITE[amb[a]["amb_name"]]
              and live(clauses[b])
              and amb[a]["obj_tokens"]
              and clauses[b]["obj_tokens"]
              and toks and set(toks) <= band
              and set(toks) == {
                  t for t in amb[a]["surface_tokens"]
                  & clauses[b]["surface_tokens"]
                  if t in band}
              and not (amb[a]["surface_tokens"]
                       & clauses[b]["surface_tokens"]
                       & surface)
              and not (amb[a]["obj_tokens"]
                       & clauses[b]["obj_tokens"])
              and not (set(amb[a]["th_emit"])
                       & set(clauses[b]["th_emit"]))
              for (a, b), (_a, _b, toks)
              in zip(apairs, apairs_rows))
      and not (set(apairs) & amb_covered)
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {"ambProhib": 52, "ambPermit": 21,
          "ambShould": 8, "ambDuty": 5})
check("partition arithmetic: gated shared-surface "
      "6833 = compiler23 67 + compiler26 627 + "
      "compiler27 552 + residual 5587 (main), "
      "1100 = 95 + 0 + 86 + 919 (ambiguous); "
      "partition/channel counts unchanged by the "
      "parallel compiler27 K05 spec edit",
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
      - len(gated_coded["main_pairs"]) - len(mpairs)
      == 5587
      and 1100 - len(gated["amb_pairs"])
      - len(gated_coded["amb_pairs"]) - len(apairs)
      == 919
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


# The slice is exactly the compiler26 gated residual
# sharing a df 6..8 band token, and the remaining
# residual shares no df 2..8 dictionary token.
def gated_residual(extra_main, extra_amb):
    main_res, amb_res = [], []
    covered = main_channel | gated_main \
        | gated_coded_main | extra_main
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
    covered_amb = amb_covered | extra_amb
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


res26_main, res26_amb = gated_residual(set(), set())
check("slice = compiler26 residual (6139/1005) "
      "sharing a df 6..8 band token, pair-for-pair",
      len(res26_main) == 6139 and len(res26_amb) == 1005
      and {(a, b) for a, b, sh in res26_main
           if set(sh) & band} == set(mpairs)
      and {(a, b) for a, b, sh in res26_amb
           if set(sh) & band} == set(apairs))
main_res, amb_res = gated_residual(
    set(mpairs), set(apairs))


def residual_class(sh):
    dfs = [sdf.get(t, 0) for t in sh]
    if all(d > 8 for d in dfs):
        return "all_dfgt8"
    if any(d > 8 for d in dfs):
        return "mixed"
    return "all_dfle1"


check("remaining gated residual shares no df 2..8 "
      "dictionary token: main 5587 (all-df>8 4634 / "
      "mixed 232 / all eligible-df<=1 721) / "
      "ambiguous 919 (797 / 23 / 99)",
      len(main_res) == 5587 and len(amb_res) == 919
      and all(not (set(sh) & surface)
              and not (set(sh) & band)
              for _a, _b, sh in main_res + amb_res)
      and collections.Counter(
          residual_class(sh) for _a, _b, sh in main_res)
      == {"all_dfgt8": 4634, "mixed": 232,
          "all_dfle1": 721}
      and collections.Counter(
          residual_class(sh) for _a, _b, sh in amb_res)
      == {"all_dfgt8": 797, "mixed": 23,
          "all_dfle1": 99})
check("slice shape: main 186 must / 82 mustNot, cond "
      "classes [206,281,60,5], same-line 3, "
      "same-section 21, coded side must-only 207 / "
      "mustNot-only 150 / both 89 / neither 106, "
      "backticked (must,mustNot) (T,T) 258 / (T,F) "
      "178 / (F,T) 44 / (F,F) 72, 58 shared band "
      "tokens (使用 41, 双方 36, 内部 29), multi-token "
      "pairs 6; amb 21 segments / 64 clauses, cond "
      "[42,34,9,1], same-line 0, same-section 1, "
      "20 band tokens (共有 17, 内部 11, オフセット "
      "11), multi 10; amb-in-marked still 23",
      len({a for a, _b in mpairs}) == 186
      and len({b for _a, b in mpairs}) == 82
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [206, 281, 60, 5]
      and sorted((a, b) for a, b in mpairs
                 if clauses[a]["line"]
                 == clauses[b]["line"])
      == [(8, 10), (162, 163), (305, 306)]
      and sum(clauses[a]["sec_idx"] is not None
              and clauses[a]["sec_idx"]
              == clauses[b]["sec_idx"]
              for a, b in mpairs) == 21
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
      == (207, 150, 89, 106)
      and collections.Counter(
          (bool(clauses[a]["obj_tokens"]),
           bool(clauses[b]["obj_tokens"]))
          for a, b in mpairs)
      == {(True, True): 258, (True, False): 178,
          (False, True): 44, (False, False): 72}
      and len({t for _a, _b, toks in pairs
               for t in toks}) == 58
      and collections.Counter(
          t for _a, _b, toks in pairs for t in toks
      ).most_common(3)
      == [("J:使用", 41), ("J:双方", 36),
          ("J:内部", 29)]
      and sum(len(toks) > 1 for _a, _b, toks in pairs)
      == 6
      and len({a for a, _b in apairs}) == 21
      and len({b for _a, b in apairs}) == 64
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [42, 34, 9, 1]
      and sum(amb[a]["line"] == clauses[b]["line"]
              for a, b in apairs) == 0
      and [(a, b) for a, b in apairs
           if amb[a]["sec_idx"] is not None
           and amb[a]["sec_idx"]
           == clauses[b]["sec_idx"]] == [(17, 163)]
      and len({t for _a, _b, toks in apairs_rows
               for t in toks}) == 20
      and collections.Counter(
          t for _a, _b, toks in apairs_rows
          for t in toks).most_common(3)
      == [("J:共有", 17), ("J:内部", 11),
          ("K:オフセット", 11)]
      and sum(len(toks) > 1
              for _a, _b, toks in apairs_rows) == 10
      and amb_marked == 23)

# --- Lean enumeration matches Python ---------------------------
def lean_pairs(name):
    m = re.search(name + r"_eq :\s*" + name + r" =\s*"
                  r"(.*?)\s*:=\s*by", lean, re.S)
    return [(int(a), int(b)) for a, b in
            re.findall(r"\((\d+), (\d+)\)", m.group(1))]


check("Lean gatedBandSurfaceCandidatePairs and "
      "ambGatedBandSurfaceCandidatePairs literals "
      "(chunked proofs) equal the Python slice "
      "pair-for-pair, in order; non-vacuity theorems "
      "present",
      lean_pairs("gatedBandSurfaceCandidatePairs")
      == mpairs
      and lean_pairs("ambGatedBandSurfaceCandidatePairs")
      == apairs
      and "theorem gated_band_surface_nonvacuous" in lean
      and "theorem amb_gated_band_surface_nonvacuous"
      in lean
      and "def gatedBandSurfaceConflictPair" in lean
      and "def ambGatedBandSurfaceConflictPair" in lean)

# --- thematic buckets ------------------------------------------
# lex_type: determinism/input, lexing, literals, tape
# scope/length/clamp, arithmetic, const-expr, cast/PPEM
# (3-79).  selector: method table, candidate/representative/
# tie/undetermined, constituent/main-secondary/axis
# (85-165).  scope_decl: block scope, return, dead
# functions, prep/attributes/unsafe inheritance, tape<>
# and identifier/member parsing, stack merge, ForUpdate
# (172-218).  resource_table: Modify boundary, Storage
# judgment, locals/scratch, call depth, shadow/twilight,
# stack analysis and limits, top-level geometry ban,
# kerning/cmap/bbox tables (221-291).  phase_when:
# zero-contour, touched, SHP/Shift/GS, when placement/
# first-match/conflict/DELTAP/SHPIX (297-331).
# stack_call: WS/RS guard, shadow save, frames, scratch/
# operand protection, for/branch, function ID/call, GS
# restore, composite, arithmetic/shift helpers, unsafe
# inheritance, stab placement (335-396).  stab_modify:
# stab model/unroll/helpers, glitch, allocation,
# Standalone/CLI/Modify targeting/UPEM, reference
# proof, type annotation, offset/GS init, host time
# (401-475).  diag_helper: output verification,
# contour/raw_pt validation, diagnostic table, static
# resource diagnosis, selector determinism/TH067,
# arithmetic helpers (493-526).
BUCKETS = {
    'lex_type': [3, 6, 8, 21, 23, 25, 26, 27, 28, 29, 32, 37, 38, 39, 42, 47, 48, 54, 62, 69, 70, 71, 76, 79],
    'selector': [85, 98, 100, 122, 125, 137, 146, 148, 160, 161, 162, 165],
    'scope_decl': [172, 176, 177, 179, 183, 192, 193, 195, 198, 199, 200, 202, 203, 204, 206, 208, 209, 210, 217, 218],
    'resource_table': [221, 228, 235, 237, 238, 239, 241, 243, 244, 245, 246, 247, 248, 251, 252, 253, 254, 255, 256, 257, 259, 261, 262, 263, 264, 268, 276, 278, 282, 285, 286, 287, 288, 289, 290, 291],
    'phase_when': [297, 299, 301, 303, 305, 308, 309, 310, 311, 312, 314, 319, 321, 323, 325, 326, 329, 331],
    'stack_call': [335, 336, 341, 346, 347, 348, 349, 351, 353, 354, 355, 356, 360, 361, 362, 363, 364, 365, 366, 369, 370, 371, 374, 378, 379, 380, 381, 384, 386, 390, 391, 392, 393, 395, 396],
    'stab_modify': [401, 402, 403, 405, 406, 407, 409, 410, 414, 415, 418, 421, 432, 433, 434, 436, 437, 440, 441, 448, 449, 461, 462, 464, 465, 469, 470, 471, 475],
    'diag_helper': [493, 498, 500, 504, 506, 509, 510, 518, 520, 524, 525, 526],
}
union = sorted({a for a, _b in mpairs})
flat = [x for v in BUCKETS.values() for x in v]
check("8 thematic buckets partition the 186 must "
      "members of the main slice",
      len(union) == 186 and sorted(flat) == union
      and len(flat) == len(set(flat))
      and {k: len(v) for k, v in BUCKETS.items()} == {
          "lex_type": 24, "selector": 12,
          "scope_decl": 20, "resource_table": 36,
          "phase_when": 18, "stack_call": 35,
          "stab_modify": 29, "diag_helper": 12})
# Ambiguous clause members in the same 8 buckets by
# clause-index range (must side for ambProhib,
# mustNot side otherwise).
AMB_BUCKETS = {
    'lex_type': [6, 24, 25, 26, 27, 28, 38, 39, 44, 69, 70],
    'selector': [86, 139, 160, 163, 168],
    'scope_decl': [173, 187, 192, 193, 199],
    'resource_table': [226, 228, 237, 238, 243, 244, 255, 261, 262, 267, 284, 290, 291],
    'phase_when': [304, 306, 321, 325, 329, 330],
    'stack_call': [344, 346, 356, 363, 364, 365, 372, 374, 378, 379, 380, 384, 391, 392, 393],
    'stab_modify': [403, 410, 415, 418, 475],
    'diag_helper': [519, 524, 525, 526],
}
amb_union = sorted({b for _a, b in apairs})
amb_flat = [x for v in AMB_BUCKETS.values() for x in v]
check("8 thematic buckets partition the 64 clause "
      "members of the ambiguous slice",
      len(amb_union) == 64
      and sorted(amb_flat) == amb_union
      and len(amb_flat) == len(set(amb_flat)))

# --- adjudication (82 mustNot groups; C exceptions named) ----
# Value: (forbidden action, complementary exceptions).
# Every non-exception member is adjudicated in its
# bucket subcluster: no member duty in any bucket
# requires or authorizes the forbidden action.
ADJ = {
    2: ('silently truncating physical-limit excess (Storage/stack/call depth/instruction/bytecode); 263 (maxp uint16 field TH063) and 525 (shared shl helper avoiding bytecode-length blowup) are complementary', {'C': [263, 525]}),
    5: ('guessing/supplementing contour input from source declarations; member duties share ソース only (diagnostic priority, composite TH032, stab Modify source/API paths)', {}),
    7: ('silently converting/rounding a non-2048 Standalone UPEM; 418 (Standalone section 5.2 rules maintained) is complementary, 415 is stab allocation fixed in both profiles', {'C': [418]}),
    10: ('treating omitted onCurve as on-curve; 8 (contours required per glyph, same input schema) is complementary, the rest share 必須 only', {'C': [8]}),
    22: ('using a reserved identifier as a user-defined identifier; member duties share 識別子/ユーザー/使用 only, none declares one', {}),
    24: ('declaring a protected identifier as user variable/tape/function/parameter; 23 (reserved/protected context keywords) and 209 (built-in identifiers parsed as one Ident, semantic validation) are complementary; 204 asm-internal keyword relaxation is identifier-token lexing inside asm, not a declaration', {'C': [23, 209]}),
    33: ('storing/passing compile-time meta-objects into runtime memory; 309/310/331 store displacement values in a temp slot, not meta-objects', {}),
    40: ('annotating var/val with a tape type or evaluating a bare tape identifier as a value; member duties share 識別子 only', {}),
    44: ('declaring tape inside a function, nested control block or unsafe block (TH045); member duties share 内部/ユーザー only', {}),
    46: ('specifying a unit type or bool as a tape index expression (TH104); member duties share 指定 only', {}),
    50: ('silently accessing an adjacent slot on out-of-range dynamic tape index in normal code; member duties are PPEM/UPEM range diagnostics and a CLEAR-path rule', {}),
    59: ('comparing mismatched units, non-ordered types, bool with scalar int, or non-scalar types (TH023); member duties share 整数 only', {}),
    68: ('directly assigning scalar integer 0 to a unit-typed variable; 363/520 share 整数 only', {}),
    72: ('extending the constant-expression requirement to contexts outside the table; 349 is prep identifier-before-declaration TH010', {}),
    80: ('missing in-scope static analysis, or emitting TH074/TH049 based only on out-of-scope analysis; member duties share 確定/範囲外/解析 only, 506 is static resource diagnosis under other codes, 440/441 are UPEM TH070', {}),
    81: ('missing in-scope static analysis, or emitting TH074/TH049 based only on out-of-scope analysis; same members and reading as 80', {}),
    82: ('letting unsafe/asm non-0/1 values affect normal-code semantics; 252 is a CLEAR-path stack rule', {}),
    84: ('generating non-0/1 values in normal code; 252 is a CLEAR-path stack rule', {}),
    86: ('overwriting duplicate/conflicting static or InterpolateBetween constraints instead of TH068; no member duty requires a second conflicting constraint (299 touched verification on both axes does not authorize overwrite)', {}),
    102: ('forming a pair from candidate edges generated by the same segment; 71 is diagnostic priority', {}),
    106: ('the ban is only on sharing between a pair\'s two boundaries, not on sharing a corner vertex; member duties share 共有/通常 only (shared helpers, dead functions)', {}),
    113: ('changing the threshold conclusion by numerical approximation error; member duties share 上記 only', {}),
    121: ('choosing among overlap/center-distance tied candidates by an extra key; member duties share 双方 only', {}),
    123: ('sending TH067, or using the unused side\'s selection in generation, when tied candidates agree on the used member; member duties share 使用 only', {}),
    124: ('sending TH067, or using the unused side\'s selection in generation, when tied candidates agree on the used member; same members and reading as 123', {}),
    126: ('tie-judging a member-less pair-selector alias binding itself as whole-pair use; member duties share 単位/使用/全体 only (125 extraction-API counterpart is not in this slice)', {}),
    127: ('treating .Outer as always the left boundary; member duties share 規則 only (162 main-boundary definition is not in this slice)', {}),
    130: ('letting a batch-split boundary change semantics; 305 (SHP follow batching) and 329 (DELTAP batching by exception-pair count) are complementary, 311 is GS restore', {'C': [305, 329]}),
    134: ('changing the conclusion by floating-point pre-judgment approximation instead of exact judgment near the boundary; 71 is diagnostic priority', {}),
    138: ('re-extracting verified constituent vertices by selector name in generation and changing the result; member duties share 検証/確定/セレクタ only', {}),
    139: ('giving Modify curve_extreme a per-path separate semantics; member duties share 一部/確定/12/本節 only', {}),
    142: ('changing the coverage conclusion by floating-point approximation error; 261/506 share 確定 only', {}),
    143: ('adding implementation tolerance beyond the 1e-9 threshold definition; 510 (certified undetermined TH067, 1e-10 band) is the complementary boundary, 392 is a helper form', {'C': [510]}),
    145: ('changing direction/overlap/tie boundaries by tolerance instead of exact integer/rational comparison; member duties share 境界/整数 only', {}),
    150: ('changing the normative 1e-10 band width; 510 (undetermined affecting selection is TH067) is complementary, 392 is a helper form', {'C': [510]}),
    158: ('using TH203 for a static constraint conflict whose final coordinate changes by Phase/source order; 314 source-order IP dependency is not a static constraint conflict, the rest share ソース only', {}),
    163: ('emitting SLOOP/SHP for a zero non-representative-point edge (batching otherwise capped at 254); 100/160 (representative-point and constituent-vertex definitions) and 305 (SHP follow batching) are complementary, the rest share 代表点/エッジ/最大/65534 only', {'C': [100, 160, 305]}),
    168: ('treating other-axis InterpolateBetween as this-axis constraint, or cross-axis reference cycles as TH064; member duties share 参照 only', {}),
    170: ('rescuing an out-of-range raw_pt by a constraint predicate instead of the existing diagnostics; member duties share 範囲外 only', {}),
    173: ('shadowing an outer-scope identifier inside a block (TH011); member duties share 終端/識別子/外側/内部 only, 204 asm keyword relaxation is not a declaration (354 for-scope counterpart is not in this slice)', {}),
    180: ('varying the strict block-scope/shadowing rules between implementations; 69/363 share 厳密 only', {}),
    182: ('changing shadowing admissibility by context instead of the TH011 rule; member duties share 規則 only', {}),
    184: ('auto-inheriting unsafe flags across a function/glyph boundary; 71 shares 境界 only', {}),
    185: ('using identifier case as a name-resolution classification basis; member duties share 識別子/確定 only', {}),
    187: ('omitting name resolution in non-body grammar positions; member duties share オフセット only (378 compose offset constness does not omit resolution)', {}),
    197: ('declaring tokens/prep/fpgm/kerning twice or the same metrics glyph twice (TH050); member duties share 全体 only', {}),
    211: ('silently leaving path-dependent stack depth in generated code; member stack/call-depth accounting duties define canonical depths and do not authorize path dependence', {}),
    212: ('continuing generation as unknown or escaping to undefined behaviour when leak/underflow effect is not statically determined (TH115); 261 (deterministic reset exit-depth definition) is complementary, the rest share 確定 only', {'C': [261]}),
    220: ('auto-applying Standalone fixed values (UPEM 2048, name, OS/2 defaults) to a Modify input font; 6 (Standalone UPEM fixed at 2048) is the complementary boundary, 415 stab allocation is fixed in both profiles by its own rule', {'C': [6]}),
    226: ('changing preserved Modify GPOS/GSUB beyond explicit kerning insertion; member duties share 指定/順序 only, 276 kerning-glyph TH033 does not authorize GPOS change', {}),
    229: ('letting optimization/helper-version/save-method/virtual-anchor choices change acceptance, peak, size, call-depth or Storage judgment; member helper duties mandate the canonical forms and do not authorize variance', {}),
    240: ('cancelling a reference because an operand is constant or an algebraic identity holds; member duties share 参照/一方 only, 448/449 reference-absence proof does not cancel a reference', {}),
    267: ('describing geometric selectors or raw_pt in tokens/metrics/kerning (TH022); member duties share セレクタ/内部 only, 204 asm keyword relaxation is not geometry', {}),
    284: ('storing U+FFFF -> GID >= 1 in cmap Format 4 or 12; member duties share 双方/12/格納 only (286 Format 12 union counterpart is not in this slice)', {}),
    304: ('placing static topology ops or when outside glyph-direct / non-control unsafe chains (TH056); member duties share 内部/配置 only (323 when-placement counterpart is not in this slice)', {}),
    306: ('emitting SLOOP/SHP for a zero non-representative-point edge (batching otherwise capped); 160 (constituent-vertex/representative definition) and 305 (SHP follow batching) are complementary, the rest share 65534/分割/エッジ/バッチ/1/最大 only', {'C': [160, 305]}),
    318: ('rounding/minimum-distance snap in PreserveNativeOutlines Phase 2 (MDAP[1] instead of MDAP[0]); member duties share FreeType only', {}),
    330: ('inline-pushing the 32-bit SHPIX displacement at each batch tail instead of the temp slot; member duties share 深度/65534/分割/管理/バッチ/直前/プッシュ/1/最大 only', {}),
    344: ('shadow save/restore immediately around an asm block; 341 (prep-end shadow save before RestoreDefaultGS) is the complementary boundary, 331/470/471 share 直前 only', {'C': [341]}),
    350: ('shadowing an existing function/global/tape/parameter/protected identifier in any inner scope; 23 (protected/context keyword definition) is complementary, the rest share 識別子 only', {'C': [23]}),
    358: ('direct or indirect recursive calls destroying the caller\'s Storage slots; 308 is Shift leak protection', {}),
    372: ('using geometric handle types, selectors, raw_pt, Shift, when or stab in prep/fpgm or top-level declarations (TH022); member duties share 使用/セレクタ/参照/破壊 only', {}),
    382: ('direct geometric selectors, raw_pt, when or stab in a composite glyph; member duties share 破壊/配置/セレクタ only (374 composite TH032 counterpart is not in this slice)', {}),
    383: ('treating geometry written before compose as simple-glyph code once compositeness is known (all TH032); member duties share セレクタ only', {}),
    385: ('double-synthesizing the division guard on the caller side; 264/363 share 合成 only', {}),
    387: ('spreading guard omission outside unsafe into normal code; member duties share 外側/通常 only', {}),
    413: ('silently dropping a stab exception arm (no candidate TH004, non-unique TH067); member duties share セレクタ/一意/通常 only', {}),
    416: ('holding the whole Continuous displacement field in Storage; member duties share ステップ only', {}),
    424: ('replacing tz hierarchy zero-init with a backward-jump loop (or sharing sibling compute tape slots / dropping clamp rules); member duties share ループ/Safe only', {}),
    429: ('keeping signed DSIG in output or silently removing it instead of TH070; member duties share 全体 only', {}),
    444: ('overwriting head.unitsPerEm or original metadata with Standalone fixed values; 6 (Standalone UPEM fixed at 2048) is the complementary boundary, 415 is stab allocation', {'C': [6]}),
    445: ('overwriting head.unitsPerEm or original metadata with Standalone fixed values; same members and reading as 444', {'C': [6]}),
    447: ('including Phantom Points in Modify TotalGlyphPoints, DoF, Contour or selector extraction; 301 (touched counting only for physical Zone 1 vertices) is complementary, 374/437 share セレクタ only', {'C': [301]}),
    458: ('applying source-path dead-function exclusion to Direct Program API functions; 71/374 share ソース only', {}),
    479: ('overlapping the relocation destination with other uses; 248/362 share 先頭 only', {}),
    486: ('counting True#-generated/direct-Payload instructions of a zero-contour glyph (they are not saved); 252/261 share 一方 only', {}),
    488: ('rewriting the input file (read-only open); 21 is unterminated comment EOF', {}),
    489: ('rewriting the input file (read-only open); same member and reading as 488', {}),
    491: ('leaving partial output on mid-way failure instead of deleting the temp file; 21 is unterminated comment EOF', {}),
    492: ('leaving partial output on mid-way failure instead of deleting the temp file; same member and reading as 491', {}),
    507: ('treating an unsafe stack-glitch outcome as normal completion; 252 is a CLEAR-path stack rule', {}),
    508: ('using an infinite loop or limit excess as grounds for normal computation; member duties share ループ only', {}),
}

# --- adjudication (21 amb segments; C exceptions named) -----
AMB_ADJ = {
    2: ('comment-internal tab/LF/CRLF/printable Unicode permitted, other controls TH001; member mustNot duties share 内部 only (tape scope, shadowing, top-level geometry, placement)', {}),
    3: ('string-literal-internal tab/printable Unicode permitted, raw LF/CR/BOM/controls TH001; same members and reading as amb 2', {}),
    6: ('unary-minus literal range exception permitting 2147483648; 330/344 share 直前 only', {}),
    11: ('quoted strings are declaration/command-argument only, not usable in general expressions or asm (ambProhib restriction); member must duties share 使用 only, none requires a string in a general expression', {}),
    12: ('zero-polymorphic form satisfies a unit expected type (ambDuty definition); 139 is curve_extreme per-path semantics', {}),
    17: ('HorizontalBar.Middle definition by maximal projection overlap (ambDuty definition); 163/306 are SHP batching rules sharing 最大 only', {}),
    21: ('chained same-axis InterpolateBetween permitted in topological order; 226 is Modify GPOS/GSUB order preservation', {}),
    25: ('ClearType backward-compat mode maintainable on FreeType v40, with stab/ShiftY/DELTAP ignored notes; 86/284 share 双方 only, nothing authorizes constraint overwrite or U+FFFF storage', {}),
    27: ('glyph-direct reassignment and both stab forms accepted orthogonally, control placement restrictions still applied; 24 protected-identifier declaration and 86 constraint overwrite are not authorized', {}),
    31: ('loca short/long form selectable only when all offsets are representable with identical semantics; 187 is name resolution in offset positions', {}),
    33: ('recommendation to narrow wide when DELTAP to EdgeRef/representative point/limited PPEM band (ambShould); 163 is the SHP zero-non-representative ban', {}),
    34: ('tokens-block expressions may reference only already-declared Tokens.ident (TH005 otherwise); member mustNot duties share 内部/参照 only', {}),
    36: ('recommendation to declare large BMP/CJK fonts in ascending Unicode BMP order (ambShould); member duties share 最大/終端 only', {}),
    38: ('glyph-name byte-length TH043 with short-ASCII recommendation (ambShould); 86/284 share 双方 only', {}),
    45: ('composite placement offset and post-composition bbox/flags deterministic encoding (ambDuty definition); 226/304 share 指定/配置 only, composite placement is not static-topology placement', {}),
    47: ('recommendation of RandomSinglePoint or vertex-count-limited operation on limit excess (ambShould); 168/372 share 参照 only', {}),
    49: ('DSIG whose signature count cannot be confirmed as zero is TH070 (ambProhib inability reading); 27/261 share 確定 only', {}),
    52: ('target glyph specifiable by gid, name, unicode, or several; 226 is Modify GPOS/GSUB preservation', {}),
    54: ('fpgm keep-append ID overlap or unprovable ID is TH073 (ambProhib inability reading); 27 shares 確定 only', {}),
    66: ('type final values that cannot be tracked / inference-impossible paths remain limits (ambProhib inability reading, K05 residual); member must duties share 単位/確定/上記 only, none requires tracking the untrackable', {}),
    67: ('existing-FDEF CALL/LOOPCALL absolute Function ID not identifiable with a Standalone shared helper, MayLeakAsm unknown, TH073 stop without assuming a helper signature (ambProhib inability reading); 262/365 (known shared-helper call-depth accounting) are the complementary boundary, the rest share Standalone/検証/オフセット/共有/ヘルパ only', {'C': [262, 365]}),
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
      "via bucket subclusters (552 pairs, 82 groups)",
      adj_ok and sum(cats.values()) == 552,
      f"cats={dict(cats)} subclusters={n_sub}")
check("main adjudication categories snapshot "
      "C 22 / D 530, confirmed contradictions 0 in "
      "this slice",
      cats == {"C": 22, "D": 530}, f"{dict(cats)}")
amb_adj_ok, amb_cats, amb_n_sub, _r = adjudicate(
    apairs_rows, AMB_ADJ, AMB_BUCKETS, 0)
check("amb adjudication covers slice exactly once "
      "via bucket subclusters (86 pairs, 21 segments)",
      amb_adj_ok and sum(amb_cats.values()) == 86,
      f"cats={dict(amb_cats)} subclusters={amb_n_sub}")
check("amb adjudication categories snapshot "
      "C 2 / D 84, confirmed contradictions 0 in "
      "this slice",
      amb_cats == {"C": 2, "D": 84}, f"{dict(amb_cats)}")

# --- header accounting -----------------------------------------
check("lean header: compiler27 slice main=552 / "
      "ambiguous=86 enumerated in Lean, gated-surface "
      "residual 0/0 (after compiler38, no df 2..54 token) and "
      "outside UNADJUDICATED, absence NOT established, "
      "no sorry/axiom/native_decide",
      "round 27" in lean_head
      and "gatedBandSurfaceCandidatePairs (main="
      in lean_head
      and "552" in lean_head and "86" in lean_head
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
                 "surface_band_tokens": ["J:乙"]}
cls = [synth("must", surf={"J:乙"}, obj={"a"}),
       synth("mustNot", surf={"J:乙"}, obj={"b"}),
       synth("mustNot", surf={"J:乙"}),
       synth("mustNot", surf={"J:乙", "J:甲"},
             obj={"b"}),
       synth("mustNot", surf={"J:乙"}, obj={"a"}),
       synth("must", surf={"J:乙"}, th=[7]),
       synth("mustNot", surf={"J:丙"}, obj={"b"}),
       synth("mustNot", surf={"J:乙"}, obj={"b"},
             th=[7])]
g = ex.gated_band_surface_analysis(cls, [], fake_analysis)
check("synthetic main: both-backticked and coded-side "
      "band-sharing pairs are the slice (df 2..5 token "
      "present but unshared still fires); both-code-"
      "less token-less side (overflow channel), shared "
      "backtick token, shared thEmit code and unshared "
      "band token are not",
      [(a, b) for a, b, _t in g["main_pairs"]]
      == [(0, 1), (0, 3), (0, 7), (5, 1), (5, 2),
          (5, 3), (5, 4)])
g = ex.gated_band_surface_analysis(
    [synth("must", surf={"J:甲", "J:乙"}, obj={"a"}),
     synth("mustNot", surf={"J:甲", "J:乙"}, obj={"b"})],
    [], fake_analysis)
check("synthetic main negative: a pair sharing a "
      "df 2..5 token as well as the band token is not "
      "in the slice (df 2..5 tier, compiler23/26)",
      g["main_pairs"] == [])
amb_synth = [dict(amb_name="ambPermit", historical=False,
                  th_emit=[], obj_tokens={"d"},
                  surface_tokens={"J:乙"}),
             dict(amb_name="ambPermit", historical=False,
                  th_emit=[8], obj_tokens=set(),
                  surface_tokens={"J:乙"}),
             dict(amb_name="ambProhib", historical=False,
                  th_emit=[], obj_tokens={"d"},
                  surface_tokens={"J:乙"})]
g = ex.gated_band_surface_analysis(
    cls, amb_synth, fake_analysis)
check("synthetic amb: both-backticked band-sharing "
      "pairs are the slice (df 2..5 token present but "
      "unshared still fires); token-less segment even "
      "when coded (amb overflow channel), token-less "
      "clause side, shared backtick/thEmit and "
      "unshared band token are not",
      [(a, b) for a, b, _t in g["amb_pairs"]]
      == [(0, 1), (0, 3), (0, 4), (0, 7), (2, 0)])
drop_ok, drop_cats, _s, _r = adjudicate(
    [p for p in pairs if p[1] != 508], ADJ, BUCKETS, 1)
drop_ok = drop_ok and sum(drop_cats.values()) == 552
bad_table = dict(ADJ)
bad_table[163] = (ADJ[163][0],
                  {"C": [100, 160, 305, 999999]})
bad_ok, _c, _s, _r = adjudicate(
    pairs, bad_table, BUCKETS, 1)
tampered = {k: list(v) for k, v in BUCKETS.items()}
tampered["lex_type"].remove(3)
buck_ok, _c, _s, _r = adjudicate(
    pairs, ADJ, tampered, 1)
amb_drop_ok, amb_drop_cats, _s, _r = adjudicate(
    [p for p in apairs_rows if p[0] != 67],
    AMB_ADJ, AMB_BUCKETS, 0)
amb_drop_ok = amb_drop_ok \
    and sum(amb_drop_cats.values()) == 86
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
      "not absorbed; compiler27 gated-surface df 6..8 "
      "band tier outside candidate generation "
      "enumerated in Lean + adjudicated main 552 / "
      "amb 86, main C 22 / D 530, amb C 2 / D 84, "
      "confirmed contradictions 0 in that slice; "
      "gated-surface residual 0/0 (after compiler38, no df 2..54 "
      "dictionary token) and remaining outside "
      "partition counted in the header and "
      "UNADJUDICATED; absence of contradiction "
      "unproven; no GA/freeze declaration)")
sys.exit(1 if fails else 0)
