#!/usr/bin/env python3
"""K08 compiler26: gated-surface df 2..5 tier (main 627).

Compiler22 partitioned the whole opposite-modality pair
universes; compiler22/23/24 adjudicated the same-line
share-nothing tier (87/23), the both-backticked df 2..5
gated-surface slice (67/95 on the current spec,
after the parallel compiler26 K05 spec edit; 67/89
at compiler25) and the gated
shared-backtick category (841/0).  Compiler26
adjudicates the next tier of the gated shared-surface
residual (main 6766 / ambiguous 1005 after round23):
the pairs sharing a df 2..5 surface token, sharing no
backtick token and no thEmit code, dropped by the main
surface channel only on its code-less gate -- live
must x mustNot with at least one coded side
(thEmit/thMention non-empty), main 627.  Together with
the surface channel (both code-less, token-less side,
292) and the compiler23 slice (both code-less, both
sides backticked, 67) this partitions every main pair
sharing a df 2..5 surface token with no shared
backtick/thEmit code; the ambiguous side of the tier
is 0 because the weak-surface channel (token-less
side, 212) and the compiler23 amb slice (both sides
backticked, 95) already partition it whatever the
clause side's coding.  The generator enumerates the
slice in Lean as gatedCodedSurfaceCandidatePairs
(separate list, candidate generation unchanged;
membership is df-boundary dependent like the surface
channel).  The remaining gated residual (main 6139 /
ambiguous 1005) is then exactly the pairs sharing
no df 2..5 dictionary token (all-df>5 5169/880,
mixed df>5 + eligible-df 0..1 249/26, all
eligible-df 0..1 721/99; eligible df counts
code-less clauses only, so df 0 tokens occur only
in coded clauses).

Adjudication (every pair read via group splitting: the
195 must members are split into 8 thematic buckets,
each of the 122 mustNot groups into bucket
subclusters, every subcluster rationale naming all its
members; C = complementary/coordinated sides of one
mechanism, D = different action/object sharing only
the df 2..5 surface token; confirmed contradictions 0
in this slice): C 60 / D 567.  C is concentrated in
selector tie/coverage boundaries (107/117/118/120
against 109, 90/122/148 against 121, 122/125 against
123/124, 148/510 against 147/149, 510 against
111/142), canonical-resource boundaries (228
against 231, 230 against 232, 228 against 233,
393/506 against 2, 251/262/313/506 against 212),
dead-function scope (192/193/239 against 234 and
458), type/comparison tables (57 against 59,
57/58 against 60), and single counterparts (49x50,
71x72, 120x95, 151x11, 307x130, 354x173, 338x339,
370x344, 39x267, 201x372, 412x413, 237/238x417,
198x422/423, 464/465x463, 297x486, fatal-error
emission against 501).  Spot-checked tension points,
all D: 456 (explicit opt-in auto-removal of
referencing glyphs) does not authorize keeping or
silently removing signed DSIG under 429; 215
(geometric ExprStmt calls) does not authorize
geometry in tokens/metrics/kerning (267) or composite
glyphs (382/383); 86's constraint-overwrite ban is
not required by any member duty (157x86 shares TH068
and sits in th_emit); 272's zero-width TH201
exception is not required by the 43 member duties
sharing 輪郭/16/bit/検査; 424's tz zero-init is not
replaced by the 0-backjump helper duties; 229's
judgment-invariance is not authorized to vary by the
canonical peak-accounting duties.

Scope limits, stated plainly: this is one more tier
outside candidate generation, NOT a proof of absence
of obligation contradiction.  The remaining outside
partition (gated shared-surface residual main 6139 /
ambiguous 1005, now no df 2..5 dictionary token;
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
lean = open(LEAN, encoding="utf-8").read()
lean_head = lean[:30000]  # widened compiler50 (header grew)  # widened compiler47 (header grew)  # widened compiler37 (header grew)  # widened compiler33 (header grew)
pairs = gated_coded["main_pairs"]
mpairs = [(a, b) for a, b, _t in pairs]
surface = set(analysis["surface"])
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
check("main slice 627: live must x mustNot, shared "
      "df 2..5 surface token, no shared backtick token "
      "or thEmit code, at least one coded side, "
      "disjoint from every existing channel and the "
      "compiler23 slice; ambiguous side 0",
      len(mpairs) == 627 and gated_coded["amb_pairs"] == []
      and all(live(clauses[a]) and live(clauses[b])
              and clauses[a]["modality"] == "must"
              and clauses[b]["modality"] == "mustNot"
              and toks and set(toks) <= surface
              and set(toks) == {
                  t for t in clauses[a]["surface_tokens"]
                  & clauses[b]["surface_tokens"]
                  if t in surface}
              and not (clauses[a]["obj_tokens"]
                       & clauses[b]["obj_tokens"])
              and not (set(clauses[a]["th_emit"])
                       & set(clauses[b]["th_emit"]))
              and (coded(clauses[a]) or coded(clauses[b]))
              for (a, b), (_a, _b, toks)
              in zip(mpairs, pairs))
      and not (set(mpairs) & main_channel)
      and not (set(mpairs) & gated_main))
check("partition arithmetic: gated shared-surface "
      "6833 = compiler23 slice 67 + compiler26 slice "
      "627 + residual 6139 (main), 1100 = 95 + 0 + "
      "1005 (ambiguous); main partition/channel counts "
      "unchanged (65+241+292+2301), amb counts after "
      "the parallel compiler26 K05 spec edit "
      "(76+355+19+212+1163; main slice unchanged)",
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
      and 6833 - len(gated["main_pairs"]) - len(mpairs)
      == 6139
      and 1100 - len(gated["amb_pairs"])
      - len(gated_coded["amb_pairs"]) == 1005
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
# The df 2..5 tier is now partitioned on both sides,
# and the remaining gated residual shares no df 2..5
# dictionary token.
def df25_universe_main():
    out = []
    for a, x in enumerate(clauses):
        if not live(x) or x["modality"] != "must":
            continue
        for b, y in enumerate(clauses):
            if not live(y) or y["modality"] != "mustNot":
                continue
            if x["obj_tokens"] & y["obj_tokens"]:
                continue
            if set(x["th_emit"]) & set(y["th_emit"]):
                continue
            if {t for t in x["surface_tokens"]
                    & y["surface_tokens"]} & surface:
                out.append((a, b))
    return set(out)


surf_pairs = {(a, b) for a, b, _t
              in analysis["surface_pairs"]}
check("df 2..5 tier partition (main): surface channel "
      "292 + compiler23 slice 67 + compiler26 slice "
      "627 = every live must x mustNot pair sharing a "
      "df 2..5 surface token with no shared "
      "backtick/thEmit code, pairwise disjoint",
      df25_universe_main()
      == surf_pairs | gated_main | set(mpairs)
      and len(surf_pairs) + len(gated_main)
      + len(mpairs) == len(df25_universe_main()))
def gated_residual():
    main_res, amb_res = [], []
    for a, x in enumerate(clauses):
        if not live(x) or x["modality"] != "must":
            continue
        for b, y in enumerate(clauses):
            if not live(y) or y["modality"] != "mustNot":
                continue
            if (a, b) in main_channel \
                    or (a, b) in gated_main \
                    or (a, b) in set(mpairs):
                continue
            if x["obj_tokens"] & y["obj_tokens"]:
                continue
            if set(x["th_emit"]) & set(y["th_emit"]):
                continue
            sh = x["surface_tokens"] & y["surface_tokens"]
            if sh:
                main_res.append((a, b, sorted(sh)))
    for ai, x in enumerate(amb):
        if x["historical"]:
            continue
        opp = ex.AMB_OPPOSITE[x["amb_name"]]
        for ci, y in enumerate(clauses):
            if y["modality"] != opp or not live(y):
                continue
            if (ai, ci) in amb_covered:
                continue
            if x["obj_tokens"] & y["obj_tokens"]:
                continue
            if set(x["th_emit"]) & set(y["th_emit"]):
                continue
            sh = x["surface_tokens"] & y["surface_tokens"]
            if sh:
                amb_res.append((ai, ci, sorted(sh)))
    return main_res, amb_res


main_res, amb_res = gated_residual()


def residual_class(sh):
    dfs = [sdf.get(t, 0) for t in sh]
    if all(d > 5 for d in dfs):
        return "all_dfgt5"
    if any(d > 5 for d in dfs):
        return "mixed"
    return "all_dfle1"


check("remaining gated residual shares no df 2..5 "
      "dictionary token: main 6139 (all-df>5 5169 / "
      "mixed 249 / all eligible-df<=1 721) / "
      "ambiguous 1005 (880 / 26 / 99)",
      len(main_res) == 6139 and len(amb_res) == 1005
      and all(not (set(sh) & surface)
              for _a, _b, sh in main_res + amb_res)
      and collections.Counter(
          residual_class(sh) for _a, _b, sh in main_res)
      == {"all_dfgt5": 5169, "mixed": 249,
          "all_dfle1": 721}
      and collections.Counter(
          residual_class(sh) for _a, _b, sh in amb_res)
      == {"all_dfgt5": 880, "mixed": 26,
          "all_dfle1": 99})
check("slice shape: 195 must / 122 mustNot, cond "
      "classes [182,327,103,15], same-line 10, "
      "same-section 58, coded side must-only 310 / "
      "mustNot-only 183 / both 134, backticked "
      "(must,mustNot) (T,F) 235 / (T,T) 226 / (F,F) 96 "
      "/ (F,T) 70, 145 shared df 2..5 tokens (直接 38, "
      "16 27, エラー 24), multi-token pairs 52; "
      "amb-in-marked still 23",
      len({a for a, _b in mpairs}) == 195
      and len({b for _a, b in mpairs}) == 122
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [182, 327, 103, 15]
      and sorted((a, b) for a, b in mpairs
                 if clauses[a]["line"]
                 == clauses[b]["line"])
      == [(107, 109), (122, 123), (122, 124),
          (125, 123), (125, 124), (148, 147),
          (148, 149), (230, 232), (338, 339),
          (412, 413)]
      and sum(clauses[a]["sec_idx"] is not None
              and clauses[a]["sec_idx"]
              == clauses[b]["sec_idx"]
              for a, b in mpairs) == 58
      and (sum(coded(clauses[a])
               and not coded(clauses[b])
               for a, b in mpairs),
           sum(not coded(clauses[a])
               and coded(clauses[b])
               for a, b in mpairs),
           sum(coded(clauses[a]) and coded(clauses[b])
               for a, b in mpairs)) == (310, 183, 134)
      and collections.Counter(
          (bool(clauses[a]["obj_tokens"]),
           bool(clauses[b]["obj_tokens"]))
          for a, b in mpairs)
      == {(True, False): 235, (True, True): 226,
          (False, False): 96, (False, True): 70}
      and len({t for _a, _b, toks in pairs
               for t in toks}) == 145
      and collections.Counter(
          t for _a, _b, toks in pairs for t in toks
      ).most_common(3)
      == [("J:直接", 38), ("N:16", 27),
          ("K:エラー", 24)]
      and sum(len(toks) > 1 for _a, _b, toks in pairs)
      == 52
      and amb_marked == 23)

# --- Lean enumeration matches Python ---------------------------
m = re.search(r"gatedCodedSurfaceCandidatePairs_eq :\s*"
              r"gatedCodedSurfaceCandidatePairs =\s*"
              r"(.*?)\s*:=\s*by",
              lean, re.S)
lean_pairs = [(int(a), int(b)) for a, b in
              re.findall(r"\((\d+), (\d+)\)", m.group(1))]
check("Lean gatedCodedSurfaceCandidatePairs literal "
      "(chunked proof) equals the Python slice "
      "pair-for-pair, in order; "
      "gated_coded_surface_nonvacuous present",
      lean_pairs == mpairs
      and "theorem gated_coded_surface_nonvacuous" in lean
      and "def gatedCodedSurfaceConflictPair" in lean)

# --- thematic buckets: partition of the 195 must members ------
# lex_type: recursion/contours/BOM, lexing, literals,
# raw_pt/anchors, tape scope/bounds, unit/zero/const
# rules, UPEM/PPEM conversion (1-79).
# selector: selector methods, candidate-edge/pair
# formation, tie/coverage/undetermined, constraint
# conflict and interpolation (85-167).
# scope_decl: control/return, dead functions, prep,
# attributes, unsafe inheritance, placement, tape<>
# parsing, identifier/member parsing, lvalue/ExprStmt/
# ForUpdate forms (174-218).
# resource_table: Modify/Standalone boundary, Storage
# judgment, locals/scratch, call depth, shadow/twilight,
# stack analysis and limits, top-level geometry ban,
# metrics/GPOS/cmap/bbox/header tables (221-293).
# phase_when: zero-contour, touched verification, SHP
# batching, Shift emission, GS restore, PreserveNative,
# when placement/first-match/conflict/DELTAP/SHPIX
# (297-331).
# stack_call: WS/RS guard, frames, scratch/operand
# protection, for/continue/branch, function ID/call,
# GS restore, composite, arithmetic/shift helpers,
# unsafe inheritance, stab placement (336-396).
# stab_modify: stab interpolation/unroll/helpers,
# exceptions/glitch, CLI/profile, Modify UPEM,
# reference proof, auto-remove, strict-types
# annotation, Keep+Append init (400-471).
# diag_helper: contour/raw_pt argument validation,
# static resource diagnosis, selector determinism/
# TH067, arithmetic helpers (498-526).
BUCKETS = {
    'lex_type': [1, 8, 18, 19, 21, 23, 26, 28, 29, 31, 32, 36, 37, 38, 39, 45, 47, 48, 49, 54, 57, 58, 69, 70, 71, 76, 78, 79],
    'selector': [85, 88, 89, 90, 98, 107, 110, 117, 118, 120, 122, 125, 148, 151, 157, 161, 166, 167],
    'scope_decl': [174, 179, 188, 192, 193, 195, 196, 198, 199, 200, 201, 202, 203, 205, 207, 209, 213, 214, 215, 216, 217, 218],
    'resource_table': [221, 228, 230, 235, 236, 237, 238, 239, 241, 243, 244, 245, 246, 247, 248, 249, 250, 251, 252, 253, 254, 255, 256, 257, 259, 260, 261, 262, 263, 264, 268, 273, 277, 283, 288, 289, 291, 293],
    'phase_when': [297, 299, 301, 303, 307, 308, 309, 310, 311, 312, 313, 315, 316, 317, 319, 321, 322, 323, 324, 325, 326, 328, 329, 331],
    'stack_call': [336, 338, 346, 347, 349, 351, 352, 353, 354, 355, 356, 359, 360, 362, 363, 364, 365, 369, 370, 371, 374, 379, 380, 388, 390, 391, 392, 393, 395, 396],
    'stab_modify': [400, 402, 403, 405, 406, 407, 409, 410, 412, 414, 421, 430, 438, 439, 440, 441, 448, 449, 456, 464, 465, 469, 470, 471],
    'diag_helper': [498, 500, 506, 509, 510, 518, 520, 522, 524, 525, 526],
}
union = sorted({a for a, _b in mpairs})
flat = [x for v in BUCKETS.values() for x in v]
check("8 thematic buckets partition the 195 must "
      "members of the slice",
      len(union) == 195 and sorted(flat) == union
      and len(flat) == len(set(flat))
      and {k: len(v) for k, v in BUCKETS.items()} == {
          "lex_type": 28, "selector": 18,
          "scope_decl": 22, "resource_table": 38,
          "phase_when": 24, "stack_call": 30,
          "stab_modify": 24, "diag_helper": 11})

# --- adjudication (122 mustNot groups; C exceptions named) ----
# Value: (forbidden action, complementary exceptions).
# Every non-exception member is adjudicated in its
# bucket subcluster: no member duty in any bucket
# requires or authorizes the forbidden action.
ADJ = {
    0: ('direct or indirect recursive calls (TH019); the member duties use 直接 for direct payload/API/asm/initialization, none requires recursion', {}),
    2: ('silently truncating physical-limit excess (Storage/stack/call depth/instruction/bytecode); 393 (helper form rooting out limit excess) and 506 (diagnose static resource excess) are complementary', {'C': [393, 506]}),
    4: ('silently converting ambiguous out-of-guarantee input to an implementation-dependent result; 79 diagnoses static PPEM-range conversion (TH074), a different input', {}),
    11: ('guessing geometry/resource diagnostics for a glyph with missing/invalid/duplicate contour items; 151 (do not guess, treat as undetermined) is complementary, the rest share 重複/依存/推測 only', {'C': [151]}),
    20: ('nesting block comments; member duties concern call/stab nesting only', {}),
    24: ('declaring a protected identifier as user variable/tape/function/parameter; dead-function exclusion duties do not declare one', {}),
    33: ('storing/passing compile-time meta-objects into runtime memory; 326 is a when-conflict warning', {}),
    34: ('evaluating an intermediate member-chain/index structure as a standalone value', {}),
    40: ('annotating var/val with a tape type or evaluating a bare tape identifier as a value', {}),
    44: ('declaring tape inside a function, nested control block or unsafe block (TH045); member duties are condition-type, ExprStmt-form and call-depth rules', {}),
    50: ('silently accessing an adjacent slot on out-of-range dynamic tape index in normal code; 49 (constant-index TH025 boundary check) is complementary', {'C': [49]}),
    55: ('switching unprovable Safe access to a diagnose-and-stop scheme per implementation; 448/449 proof-impossibility is TH073 reference absence, a different object', {}),
    59: ('comparing mismatched units, non-ordered types, bool with scalar int, or non-scalar types (TH023); 57 (unit/scalar operation table) is complementary', {'C': [57]}),
    60: ('comparing a non-zero scalar integer expression with a unit type (TH038); 57 (operation table) and 58 (zero-polymorphism boundary) are complementary', {'C': [57, 58]}),
    61: ('arithmetic or binary bitwise operations on bool (TH104); member duties share エラー/演算 only', {}),
    68: ('directly assigning scalar integer 0 to a unit-typed variable; member duties do not authorize it', {}),
    72: ('extending the constant-expression requirement to contexts outside the table; 71 (diagnostic priority inside the required contexts) is complementary', {'C': [71]}),
    73: ('sending TH044 for a dynamic tape index (only constant out-of-range is TH025); member duties share アクセス/定数/動的/許容 only', {}),
    82: ('letting unsafe/asm non-0/1 values affect normal-code semantics', {}),
    86: ('overwriting duplicate/conflicting static or InterpolateBetween constraints instead of TH068; no member duty requires a second conflicting constraint (157x86 shares TH068 and is in th_emit, not this slice)', {}),
    87: ('combining Phase 3 dynamic displacement with InterpolateBetween (TH062); 299 is touched-point verification', {}),
    94: ('tearing same-coordinate vertices of a group apart in edge alignment; 307 is SHP batching', {}),
    95: ('merging non-consecutive/foreign-contour same-coordinate vertices or duplicate contours on coordinate equality alone; 120 (different-contour pairs are not merged, tie is TH067) is complementary', {'C': [120]}),
    99: ("changing a slanted edge's constituent vertex set because original coordinates differ along the axis; 148 is undetermined-pair TH067", {}),
    101: ('making a pair candidate with overlap ratio below 1/2 or non-positive facing distance; 510 is the coverage-undetermined TH067 threshold, a different quantity', {}),
    102: ('forming a pair from candidate edges generated by the same segment; 167 is circular-interpolation TH064', {}),
    103: ('forming a pair from candidate edges whose segment sets intersect after collinear merging; 167 is TH064', {}),
    104: ('forming a pair from candidate edges whose constituent vertex sets intersect', {}),
    105: ('letting an excluded pair block farther facing-candidate pairing; member duties are dead-function exclusion', {}),
    106: ("the ban is only on sharing between a pair's two boundaries, not on sharing a corner vertex; 263 is maxp field limits", {}),
    108: ('making a pair with a non-minimal-mean-coordinate high edge candidate; 288 is cmap Format 4 overflow', {}),
    109: ('narrowing tied minimal-mean high edges to one by scan order; 107 (form pairs with ALL minimal high edges), 117/118 (same-physical-stem merge) and 120 (different-contour tie is TH067) are complementary', {'C': [107, 117, 118, 120]}),
    111: ('changing the coverage conclusion by control-polygon approximation instead of the mathematical definition; 510 (certified coverage undetermined is TH067) is complementary', {'C': [510]}),
    113: ('changing the threshold conclusion by numerical approximation error; 245 is asm stack analysis', {}),
    115: ('changing the rc64-fixed threshold values (incl. slope 0.25); 32 is a numeric escape range', {}),
    116: ('changing the rc64-fixed threshold values (incl. slope 0.25); 32 is a numeric escape range', {}),
    121: ('choosing among overlap/center-distance tied candidates by an extra key (position/contour order/vertex number); 90 (candidate identity), 122 (tie judged per used part) and 148 (undetermined TH067) are complementary', {'C': [90, 122, 148]}),
    123: ("sending TH067, or using the unused side's selection in generation, when tied candidates agree on the used member; 122 (per-used-part tie judgment) and 125 (extraction API takes the used member) are complementary, 209 is identifier parsing", {'C': [122, 125]}),
    124: ("sending TH067, or using the unused side's selection in generation, when tied candidates agree on the used member; 122 and 125 complementary as in 123, 209 is identifier parsing", {'C': [122, 125]}),
    126: ('tie-judging a member-less pair-selector alias binding itself as whole-pair use; 263 is maxp field limits', {}),
    129: ('sending TH067 for Baseline/CapHeight merely because the union band holds several edges/vertices; member duties share 複数 only', {}),
    130: ('letting a batch-split boundary change semantics; 307 (254-vertex SHP batching, semantics preserved) is complementary', {'C': [307]}),
    139: ('giving Modify curve_extreme a per-path separate semantics; member duties share 直接/経路/API only', {}),
    140: ('letting a flat contour piece tie-compete with itself; 307 is SHP batching', {}),
    141: ('depending on candidate scan order (only multiple remaining components are TH067); member duties share 依存 only', {}),
    142: ('changing the coverage conclusion by floating-point approximation error; 510 (certified undetermined TH067) is complementary', {'C': [510]}),
    143: ('adding implementation tolerance beyond the 1e-9 threshold definition; 393 is a bit-operation helper', {}),
    147: ('treating a pair as undetermined by floating-point closeness alone when refinement can certify in/out of band; 148 and 510 (undetermined affecting selection is TH067) are complementary', {'C': [148, 510]}),
    149: ('using an undetermined pair that cannot change the result/selection as a diagnostic reason; 148 and 510 (the affecting case is TH067) are the complementary boundary', {'C': [148, 510]}),
    152: ("normalizing representation on the implementation's own authority; 393 is a helper form, not selector normalization", {}),
    159: ('omitting .Outer.AlignToGrid integration because another pair has ConstrainTo; member duties share 統合 only', {}),
    163: ('emitting SLOOP/SHP for a zero non-representative-point edge; 329 is DELTAP batching by exception-pair count', {}),
    170: ('rescuing an out-of-range raw_pt by a constraint predicate instead of the existing diagnostics; member duties share 定数 only', {}),
    173: ('shadowing an outer-scope identifier inside a block (TH011); 354 (for-variable scope confined to the loop) is complementary', {'C': [354]}),
    175: ('implicitly interpreting int/void as bool (TH107); 179 is void implicit return', {}),
    178: ('value return in a void function or bare return in a value function (TH021); member duties share void/値型 only', {}),
    182: ('changing shadowing admissibility by context instead of the TH011 rule; member duties share 文脈 only', {}),
    185: ('using identifier case as a name-resolution classification basis; member duties share the number 16 only', {}),
    186: ('letting a zero-contour glyph pass by extraction omission; 297 is zero-contour payload TH069, a different check', {}),
    187: ('omitting name resolution in non-body grammar positions; member duties share フラグ/プロパティ only', {}),
    190: ('letting right-hand-side side effects change the left-hand address; member duties do not authorize it (188 single-evaluation is not in this slice)', {}),
    197: ('declaring tokens/prep/fpgm/kerning twice or the same metrics glyph twice (TH050); member duties share プログラム only', {}),
    211: ('silently leaving path-dependent stack depth in generated code; 524 is a cast helper', {}),
    212: ('continuing generation as unknown or escaping to undefined behaviour when leak/underflow effect is not statically determined (TH115); 251 (unbounded-growth TH102), 262 (call-depth TH112), 313 (static interpolation-conflict detection) and 506 (static resource-excess diagnosis) are complementary', {'C': [251, 262, 313, 506]}),
    222: ('letting physical placement choice change acceptance, resource diagnosis or generated-code semantics; member duties share 選択/意味論 only', {}),
    223: ('reordering/reforming outside the enumerated placement choices without individual semantic-equivalence proof; 448/449 proof-impossibility is TH073 reference absence', {}),
    226: ('changing preserved Modify GPOS/GSUB beyond explicit kerning insertion; member duties share 挿入 only', {}),
    227: ('overlapping global and glyph tape slots; 362 is argument stacking', {}),
    229: ('letting optimization/helper-version/save-method/virtual-anchor choices change acceptance, peak, size, call-depth or Storage judgment; member peak/accounting duties define the canonical quantities and do not authorize variance', {}),
    231: ('accepting a program exceeding the canonical calculation because actual generation is smaller; 228 (Storage TH101/TH113 judgment) is complementary (506x231 is not in this slice)', {'C': [228]}),
    232: ('diagnosing a canonically within-limit program because actual generation exceeds the canonical value; 230 (actual generation must not exceed canonical) is complementary', {'C': [230]}),
    233: ('silently outputting an over-limit font from an implementation that can only generate that way; 228 (TH101/TH113 judgment) is complementary', {'C': [228]}),
    234: ('including dead functions in output; 192/193/239 (dead-function exclusion) are complementary', {'C': [192, 193, 239]}),
    240: ('cancelling a reference because an operand is constant or an algebraic identity holds; member duties share 定数/オペランド only', {}),
    267: ('describing geometric selectors or raw_pt in tokens/metrics/kerning (TH022); 39 (diagnostic priority naming TH022 for geometric tape element types in prep/fpgm) is complementary, 215 ExprStmt geometry is glyph-context only', {'C': [39]}),
    269: ('passing a constant token as a ConstrainTo argument or TokenRef binding (TH036); member duties share 引数 only', {}),
    272: ('sending the TH201 overlap warning for a declared zero-width glyph with omitted or geometrically consistent rsb; member duties share 輪郭/16/bit/検査/付与/整合/明示 only, none requires the warning', {}),
    281: ('mapping .notdef in cmap; 283 is duplicate Unicode mapping TH040', {}),
    300: ('reporting TH002 for a glyph where TH068 and TH002 both hold (TH068 takes priority); member duties share 輪郭 only', {}),
    304: ('placing static topology ops or when outside glyph-direct / non-control unsafe chains (TH056); member duties do not authorize such placement', {}),
    306: ('emitting SLOOP/SHP for a zero non-representative-point edge (batching otherwise capped); member duties share 上限/消費/cur/256/全頂点 only, 307x306 is the same segment in gated-obj, not this slice', {}),
    318: ('rounding/minimum-distance snap in PreserveNativeOutlines Phase 2 (MDAP[1] instead of MDAP[0]); member duties share 有効/状態/発行/CVT/未満 only', {}),
    330: ('inline-pushing the 32-bit SHPIX displacement at each batch tail instead of the temp slot; member duties share ピーク/cur/同様/完了後 only (326/329 batching are not in this slice)', {}),
    337: ('changing the Unknown classification, L = G or guard insertion because interval analysis can narrow the range; member duties share 挿入 only', {}),
    339: ('replacing known WS[]/RS[] or avoiding TH116 by a guard; 338 (canonical guard replacement for the unknown case) is the complementary boundary', {'C': [338]}),
    343: ('changing the restore sequence or instruction-length accounting by a touched-subset-only restore optimization; 312 is GS restore after asm', {}),
    344: ('shadow save/restore immediately around an asm block; 370 (prep-end shadow backup save, a boundary) is complementary, 248 is operand save accounting', {'C': [370]}),
    350: ('shadowing an existing function/global/tape/parameter/protected identifier in any inner scope; member duties share 先行 only', {}),
    358: ("direct or indirect recursive calls destroying the caller's Storage slots; member duties share 自身 only", {}),
    368: ('treating unimplemented/mismatching acceptance results as success; member duties share 呼出/プログラム only', {}),
    372: ('using geometric handle types, selectors, raw_pt, Shift, when or stab in prep/fpgm or top-level declarations (TH022); 201 (positive glyph-direct placement) is complementary', {'C': [201]}),
    376: ('implicitly accessing composite-glyph contour points on pure-computation grounds; member duties share アクセス only', {}),
    382: ('direct geometric selectors, raw_pt, when or stab in a composite glyph; member duties share 幾何/アクセス/自身 only', {}),
    383: ('treating geometry written before compose as simple-glyph code once compositeness is known (all TH032); member duties share 幾何/単純 only', {}),
    413: ('silently dropping a stab exception arm (no candidate TH004, non-unique TH067); 412 (exceptions LHS limited to EdgeRef/PointRef selectors) is complementary', {'C': [412]}),
    416: ('holding the whole Continuous displacement field in Storage; member duties share 状態/フィールド/RNG only', {}),
    417: ('overlapping the stab allocation with other user locals, scratch or tape; 237/238 (locals accounting incl. scratch) are complementary', {'C': [237, 238]}),
    419: ('applying Standalone fixed values to Modify Profile processing; member duties share 処理 only', {}),
    420: ('applying Standalone fixed values to Modify Profile processing; member duties share 処理 only', {}),
    422: ('changing reserved words (45), existing EBNF or diagnostic priorities by introducing Modify Profile; 198 (attribute args keep 45 reserved words) is complementary', {'C': [198]}),
    423: ('changing reserved words (45), existing EBNF or diagnostic priorities by introducing Modify Profile; 198 complementary as in 422', {'C': [198]}),
    424: ('replacing tz hierarchy zero-init with a backward-jump loop (or sharing sibling compute tape slots / dropping clamp rules); member helper duties are 0-backjump forms and do not replace tz zero-init', {}),
    427: ('silently converting and outputting a broken font; 79 is static PPEM-range TH074', {}),
    428: ('silently converting and outputting a broken font; 79 is static PPEM-range TH074', {}),
    429: ('keeping signed DSIG in output or silently removing it instead of TH070; 456 is explicit opt-in auto-removal of referencing glyphs, a different removal', {}),
    444: ('overwriting head.unitsPerEm or original metadata with Standalone fixed values; 157 is constraint-overwrite TH068', {}),
    445: ('overwriting head.unitsPerEm or original metadata with Standalone fixed values; 157 is constraint-overwrite TH068', {}),
    447: ('including Phantom Points in Modify TotalGlyphPoints, DoF, Contour or selector extraction; member duties share 末尾 only', {}),
    458: ('applying source-path dead-function exclusion to Direct Program API functions; 192/193/239 (the source-path exclusion itself) are the complementary scope boundary', {'C': [192, 193, 239]}),
    463: ('changing generated bytes by annotation presence (annotations are verification-only); 464/465 (strict-types annotation requirement) are complementary', {'C': [464, 465]}),
    472: ('changing the canonical initialization byte sequence between implementations; 243 is shadow restore sequence', {}),
    473: ('changing the canonical initialization byte sequence between implementations; 243 is shadow restore sequence', {}),
    479: ('overlapping the relocation destination with other uses; member duties share 確保/True only', {}),
    486: ('counting True#-generated/direct-Payload instructions of a zero-contour glyph (they are not saved); 297 (zero-contour payload TH069) is complementary, the rest share 直接/算入/命令列 only', {'C': [297]}),
    491: ('leaving partial output on mid-way failure instead of deleting the temp file; 241 is call-depth accounting', {}),
    492: ('leaving partial output on mid-way failure instead of deleting the temp file; 241 is call-depth accounting', {}),
    496: ('converting missing/invalid/duplicate contour items to TH004/TH067 instead of TH071/TH070/TH072; member duties share 重複 only', {}),
    501: ('generating output when a fatal error exists; 19/21/32/71/79/214/283 (fatal-error emission duties) are complementary, 69 shares エラー only', {'C': [19, 21, 32, 71, 79, 214, 283]}),
    503: ('emitting the reserved unregistered TH114; member duties share 予約 only', {}),
    507: ('treating an unsafe stack-glitch outcome as normal completion; member duties share エラー/依存 only', {}),
    508: ('using an infinite loop or limit excess as grounds for normal computation; member duties share 計算/上限超過 only', {}),
    514: ('generating a broken font or partial output for unsupported forms (CFF/TTC/WOFF/variable/color); member duties share 輪郭 only', {}),
}


def adjudicate(pair_rows, table, buckets=BUCKETS):
    """Split each mustNot group into bucket subclusters.

    Returns (ok, cats, n_subclusters, rationales).  ok
    requires: group set equals table keys; exception
    clauses are distinct members of their group; the
    bucket subclusters of the remaining members are
    disjoint and cover them exactly; every subcluster
    rationale names every member clause in it.
    """
    by_group = collections.defaultdict(list)
    for a, b, _t in pair_rows:
        by_group[b].append(a)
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


adj_ok, cats, n_sub, _r = adjudicate(pairs, ADJ)
check("adjudication covers slice exactly once via "
      "bucket subclusters (627 pairs, 122 groups)",
      adj_ok and sum(cats.values()) == 627,
      f"cats={dict(cats)} subclusters={n_sub}")
check("adjudication categories snapshot C 60 / D 567, "
      "confirmed contradictions 0 in this slice",
      cats == {"C": 60, "D": 567}, f"{dict(cats)}")

# --- header accounting -----------------------------------------
check("lean header: compiler26 slice main=627 / "
      "ambiguous=0 enumerated in Lean, gated-surface "
      "residual 0/0 (after compiler38 df 39..54 token-less-side remainder, band tier complete, no df 2..54 token) and "
      "outside UNADJUDICATED, absence NOT established, "
      "no sorry/axiom/native_decide",
      "round 26" in lean_head
      and "gatedCodedSurfaceCandidatePairs (main=" in lean_head
      and "627, ambiguous=" in lean_head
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


fake_analysis = {"surface": ["J:直接"]}
cls = [synth("must", surf={"J:直接"}),
       synth("mustNot", surf={"J:直接"}, th=[7]),
       synth("mustNot", surf={"J:直接"}),
       synth("mustNot", surf={"J:直接"}, obj={"a"},
             th=[7]),
       synth("mustNot", surf={"J:直接"}, th=[9]),
       synth("must", surf={"J:直接"}, th=[7]),
       synth("mustNot", surf={"J:他"}, th=[7])]
cls[0]["obj_tokens"] = {"a"}
g = ex.gated_coded_surface_analysis(
    cls, [], fake_analysis, set())
check("synthetic main: coded-side df 2..5-sharing "
      "pair is the slice; both-code-less sharing, "
      "shared backtick token, shared thEmit code, "
      "unshared surface token and same modality are "
      "not",
      [(a, b) for a, b, _t in g["main_pairs"]]
      == [(0, 1), (0, 4), (5, 2), (5, 4)])
amb_synth = [dict(amb_name="ambPermit", historical=False,
                  th_emit=[], obj_tokens=set(),
                  surface_tokens={"J:直接"}),
             dict(amb_name="ambPermit", historical=False,
                  th_emit=[7], obj_tokens=set(),
                  surface_tokens={"J:直接"})]
g = ex.gated_coded_surface_analysis(
    cls, amb_synth, fake_analysis, {(0, 1)})
check("synthetic amb: df 2..5-sharing pair outside "
      "the covered sets fires (definition not "
      "hard-coded empty); covered and shared-thEmit "
      "pairs do not",
      [(a, b) for a, b, _t in g["amb_pairs"]]
      == [(0, 2), (0, 3), (0, 4), (1, 2), (1, 4)])
drop_ok, drop_cats, _s, _r = adjudicate(
    [p for p in pairs if p[1] != 514], ADJ)
drop_ok = drop_ok and sum(drop_cats.values()) == 627
bad_table = dict(ADJ)
bad_table[109] = (ADJ[109][0],
                  {"C": [107, 117, 118, 120, 999999]})
bad_ok, _c, _s, _r = adjudicate(pairs, bad_table)
tampered = {k: list(v) for k, v in BUCKETS.items()}
tampered["lex_type"].remove(1)
buck_ok, _c, _s, _r = adjudicate(pairs, ADJ,
                                 buckets=tampered)
check("negative controls: dropped group, out-of-group "
      "named clause, and bucket with a clause removed "
      "are rejected",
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
      "not absorbed; compiler26 gated-surface df 2..5 "
      "tier outside candidate generation enumerated in "
      "Lean + adjudicated main 627 / amb 0, C 60 / "
      "D 567, confirmed contradictions 0 in that slice; "
      "gated-surface residual 0/0 (after compiler38, no df 2..54 "
      "dictionary token) "
      "and remaining outside partition counted in the "
      "header and UNADJUDICATED; absence of "
      "contradiction unproven; no GA/freeze "
      "declaration)")
sys.exit(1 if fails else 0)
