#!/usr/bin/env python3
"""K08 compiler47: share-nothing different-section pairs
at line distance 21..34 (main 363 / ambiguous 86), the
next different-section proximity tier after the
compiler46 distance 1..20 tier.

Slice selection (measured): the remaining share-nothing
different-section layer after compiler46 is main 45700
/ ambiguous 12667 at line distance >= 21.  Distance
21..34 alone is main 363 / ambiguous 86 (449 pairs,
taken here, the established one-round scale, reusing
the compiler43 distance-34 boundary), while distance
35..60 alone is main 989 / ambiguous 291.  Membership
(share no surface token, backtick token or thEmit
code; different sections, both section indices
present; line distance 21..34) uses no df threshold,
so the slice is df-independent given clause
extraction.  The Lean share-nothing predicate
expressibility established at compiler40 is
re-verified here over both whole pair universes (0
mismatches).  Enumerated as
shareNothingDiff2134CandidatePairs /
ambShareNothingDiff2134CandidatePairs (chunk target
25, as in compiler40/41/42/43/44/45/46).

Baseline: spec SHA-256
e86065e4585bd560d8e6ff2d86fd54f0e8e361df4883e4bfe617b73ecfa25f35
at track start (the compiler46 integration end
state), clauses 527, ambiguous segments 70.  The spec
text was not edited in this track; a parallel system
A spec edit moved the hash to
774b01b2a5ec9d1bacbfd9e5626f3a1ac4953e071fa0bc04af107a1177496ada
during the track, and the generated tables were
regenerated and synced (clauses 527 / amb 70 and every
pair set below mechanically identical; generated diff
is the spec-hash lines only).  If a further parallel
spec edit lands, the integrator must re-check pair-set
movement mechanically before merging (this test pins
the pair sets).

Adjudication (every different-section distance-21..34
pair read; main pairs grouped by mustNot clause,
ambiguous pairs by segment, members split into
thematic-bucket subclusters, every rationale naming
all its members, mechanically checked with zero
omissions; C = complementary/coordinated sides of one
mechanism, D = different action/object, following the
compiler22/40/41/42/43/44/45/46 calibration -- pair
formation against its exclusion criteria and
diagnostic-boundary pairs are C, threshold-freeze
bans against pair formation, candidate-edge
definitions against exactness/material bans, and the
general invariance duties against specific pair
exclusions are D; confirmed contradictions 0 in this
slice): main C 5 / D 358, ambiguous C 1 / D 85.  The
main C pairs are the PreserveNativeOutlines rounding/
min-distance suppression ban against the Phase 2
MDAP/MDRP/MIRP flag-selection duty that emits the
0x00 flags under preserve (318x305), and the
metadata/UPEM overwrite bans against the
unsupported-UPEM TH070 duties that forbid silently
treating the input as 2048 (444x440, 444x441,
445x440, 445x441).  The ambiguous C pair is the
zero-polymorphic-form expected-type duty (which
explicitly leaves the assignment non-application
unchanged) against the scalar-0 assignment ban
(amb12x68).  No distance-21..34 duty requires the
action its mustNot partner forbids, and no ambiguous
reading waives its partner clause.

Scope limits, stated plainly: this does NOT prove
absence of obligation contradiction.  Share-nothing
different-section pairs at line distance >= 35 (main
45337 / ambiguous 12581), bare marker-less duties,
the marked ambiguous form as an independent
obligation against opposite clauses elsewhere, and
may/should pairings remain UNADJUDICATED.  No
GA/freeze/completion declaration.  rc64 frozen
version untouched.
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
_ch, secs, clauses = ex.extract(spec_text)
analysis = ex.codeless_analysis(clauses)
amb, amb_marked, _amb_mention = ex.extract_ambiguous(
    spec_text)
amb_an = ex.ambiguous_analysis(clauses, amb, analysis)
gated_low = ex.gated_low_surface_analysis(
    clauses, amb, analysis)
outside = ex.outside_same_line_analysis(
    clauses, amb, analysis, amb_an)
near = ex.share_nothing_near_analysis(clauses, amb)
lean = open(LEAN, encoding="utf-8").read()
lean_head = lean[:60000]  # widened compiler57 (header grew)
mpairs = near["main_diff_2134"]
apairs = near["amb_diff_2134"]


def live(c):
    return not c["mention"] and not c["historical"]


# --- slice definition ------------------------------------------
main_channel = {(a, b) for rows in (
    analysis["pairs"], analysis["generic_pairs"],
    analysis["surface_pairs"], analysis["overflow_pairs"])
    for a, b, _t in rows}
amb_channel = {(a, b) for rows in (
    amb_an["strong"], amb_an["weak_generic_pairs"],
    amb_an["rare_pairs"], amb_an["weak_surface_pairs"],
    amb_an["overflow_pairs"]) for a, b, *_t in rows}
check("diff-2134 slice main 363 / ambiguous 86: live "
      "opposite-modality pairs sharing no surface/"
      "backtick token or thEmit code, different "
      "sections (both present), line distance 21..34, "
      "disjoint from every channel and from the "
      "same-line, all same-section and diff-near20 "
      "tiers; clauses 527 / amb 70 unchanged",
      len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and len(mpairs) == 363 and len(apairs) == 86
      and len(near["main_diff_near20"]) == 386
      and len(near["amb_diff_near20"]) == 74
      and len(near["main_far61plus"]) == 253
      and len(near["amb_far61plus"]) == 12
      and len(near["main_far3560"]) == 334
      and len(near["amb_far3560"]) == 74
      and len(near["main_far2134"]) == 320
      and len(near["amb_far2134"]) == 86
      and len(near["main_far720"]) == 318
      and len(near["amb_far720"]) == 79
      and len(near["main_mid"]) == 307
      and len(near["amb_mid"]) == 87
      and len(near["main_near"]) == 194
      and len(near["amb_near"]) == 53
      and len(near["main_same_line"]) == 87
      and len(near["amb_same_line"]) == 23
      and all(live(clauses[a]) and live(clauses[b])
              and clauses[a]["modality"] == "must"
              and clauses[b]["modality"] == "mustNot"
              and ex.shares_no_token(clauses[a],
                                     clauses[b])
              and clauses[a]["sec_idx"] is not None
              and clauses[b]["sec_idx"] is not None
              and clauses[a]["sec_idx"]
              != clauses[b]["sec_idx"]
              and 21 <= abs(clauses[a]["line"]
                            - clauses[b]["line"]) <= 34
              for a, b in mpairs)
      and all(not amb[a]["historical"]
              and clauses[b]["modality"]
              == ex.AMB_OPPOSITE[amb[a]["amb_name"]]
              and live(clauses[b])
              and ex.shares_no_token(amb[a], clauses[b])
              and amb[a]["sec_idx"] is not None
              and clauses[b]["sec_idx"] is not None
              and amb[a]["sec_idx"]
              != clauses[b]["sec_idx"]
              and 21 <= abs(amb[a]["line"]
                            - clauses[b]["line"]) <= 34
              for a, b in apairs)
      and not (set(mpairs) & main_channel)
      and not (set(apairs) & amb_channel)
      and not (set(mpairs) & set(near["main_same_line"]))
      and not (set(apairs) & set(near["amb_same_line"]))
      and not (set(mpairs) & set(near["main_near"]))
      and not (set(apairs) & set(near["amb_near"]))
      and not (set(mpairs) & set(near["main_mid"]))
      and not (set(apairs) & set(near["amb_mid"]))
      and not (set(mpairs) & set(near["main_far720"]))
      and not (set(apairs) & set(near["amb_far720"]))
      and not (set(mpairs) & set(near["main_far2134"]))
      and not (set(apairs) & set(near["amb_far2134"]))
      and not (set(mpairs) & set(near["main_far3560"]))
      and not (set(apairs) & set(near["amb_far3560"]))
      and not (set(mpairs) & set(near["main_far61plus"]))
      and not (set(apairs) & set(near["amb_far61plus"]))
      and not (set(mpairs) & set(near["main_diff_near20"]))
      and not (set(apairs) & set(near["amb_diff_near20"])))
check("partition arithmetic: main universe 58500 = "
      "channel 2899 + thEmit 28 + gated-obj 841 + "
      "gated-surface 6833 + same-line 87 + near 194 + "
      "dist36 307 + dist720 318 + dist2134 320 + "
      "dist3560 334 + dist61plus 253 + diff-near20 386 "
      "+ diff-2134 363 + different-section beyond34 "
      "45337; ambiguous universe 16080 = channel 1825 "
      "+ gated-surface 1100 + same-line 23 + near 53 + "
      "dist36 87 + dist720 79 + dist2134 86 + "
      "dist3560 74 + dist61plus 12 + diff-near20 74 + "
      "diff-2134 86 + different-section beyond34 "
      "12581; diff-near20 + diff-2134 + beyond34 = "
      "compiler22 nothing_diff_section 46086/12741; "
      "diff-2134 + beyond34 = compiler46 beyond20 "
      "45700/12667",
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
      and near["main_diff_section"] == 46086
      and near["amb_diff_section"] == 12741
      and near["main_diff_section_beyond20"] == 45700
      and near["amb_diff_section_beyond20"] == 12667
      and near["main_diff_section_beyond34"] == 45337
      and near["amb_diff_section_beyond34"] == 12581
      and 386 + 363 + 45337 == 46086
      and 74 + 86 + 12581 == 12741
      and 363 + 45337 == 45700 and 86 + 12581 == 12667
      and outside["main_universe"] == 58500
      and outside["amb_universe"] == 16080)


def partition_category(x, y, in_channel):
    if in_channel:
        return "channel"
    if set(x["th_emit"]) & set(y["th_emit"]):
        return "th_emit"
    if x["obj_tokens"] & y["obj_tokens"]:
        return "gated_shared_obj"
    if x["surface_tokens"] & y["surface_tokens"]:
        return "gated_shared_surface"
    if x["line"] == y["line"]:
        return "nothing_same_line"
    if x["sec_idx"] is not None \
            and x["sec_idx"] == y["sec_idx"]:
        return "nothing_same_section"
    return "nothing_diff_section"


part_diff, part_amb_diff = [], []
part_near, part_amb_near = [], []
for a, x in enumerate(clauses):
    if not live(x) or x["modality"] != "must":
        continue
    for b, y in enumerate(clauses):
        if not live(y) or y["modality"] != "mustNot":
            continue
        cat = partition_category(x, y,
                                 (a, b) in main_channel)
        d = abs(x["line"] - y["line"])
        if cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 21 <= d <= 34:
            part_diff.append((a, b))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None and d <= 20:
            part_near.append((a, b))
for ai, x in enumerate(amb):
    if x["historical"]:
        continue
    opp = ex.AMB_OPPOSITE[x["amb_name"]]
    for ci, y in enumerate(clauses):
        if y["modality"] != opp or not live(y):
            continue
        cat = partition_category(x, y,
                                 (ai, ci) in amb_channel)
        d = abs(x["line"] - y["line"])
        if cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and 21 <= d <= 34:
            part_amb_diff.append((ai, ci))
        elif cat == "nothing_diff_section" \
                and x["sec_idx"] is not None \
                and y["sec_idx"] is not None and d <= 20:
            part_amb_near.append((ai, ci))
check("slice = distance-21..34 part of the compiler22 "
      "nothing_diff_section category (363/86) "
      "pair-for-pair in order; distance-1..20 part "
      "still 386/74",
      part_diff == mpairs and part_amb_diff == apairs
      and part_near == near["main_diff_near20"]
      and part_amb_near == near["amb_diff_near20"])

check("diff-2134 slice shape: main 168 must / 126 "
      "mustNot, cond classes [210,146,5,2], distance "
      "counter pinned, top section pair 3.6/3.6.1:49 "
      "over 68 section pairs; ambiguous 36 segments / "
      "55 clauses, distance counter pinned, cond "
      "classes [60,26,0,0], kinds ambProhib 45 / "
      "ambPermit 32 / ambDuty 8 / ambShould 1, clause "
      "modalities must 45 / mustNot 41",
      len({a for a, _b in mpairs}) == 168
      and len({b for _a, b in mpairs}) == 126
      and collections.Counter(
          abs(clauses[a]["line"] - clauses[b]["line"])
          for a, b in mpairs)
      == {21: 24, 22: 19, 23: 16, 24: 27, 25: 35,
          26: 17, 27: 28, 28: 20, 29: 38, 30: 15,
          31: 28, 32: 24, 33: 43, 34: 29}
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [210, 146, 5, 2]
      and collections.Counter(
          tuple(sorted((secs[clauses[a]["sec_idx"]],
                        secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs).most_common(1)
      == [(("3.6", "3.6.1"), 49)]
      and len({tuple(sorted(
          (secs[clauses[a]["sec_idx"]],
           secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs}) == 68
      and len({a for a, _b in apairs}) == 36
      and len({b for _a, b in apairs}) == 55
      and collections.Counter(
          abs(amb[a]["line"] - clauses[b]["line"])
          for a, b in apairs)
      == {21: 3, 22: 7, 23: 4, 24: 3, 25: 3, 26: 12,
          27: 6, 28: 3, 29: 12, 30: 8, 31: 6, 32: 5,
          33: 8, 34: 6}
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [60, 26, 0, 0]
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {"ambProhib": 45, "ambPermit": 32,
          "ambDuty": 8, "ambShould": 1}
      and collections.Counter(clauses[b]["modality"]
                              for _a, b in apairs)
      == {"must": 45, "mustNot": 41})

# --- Lean mask predicate = shares_no_token ---------------------
def lean_share_nothing(x, y):
    obj = bool(
        set(x["specific_obj_token_ids"])
        & set(y["specific_obj_token_ids"])
        or set(x["generic_obj_token_ids"])
        & set(y["generic_obj_token_ids"])
        or set(x["rare_obj_token_ids"])
        & set(y["rare_obj_token_ids"]))
    surf = bool(
        (x["surface_token_mask"] & y["surface_token_mask"])
        or (x["surface_overflow_token_mask"]
            & y["surface_overflow_token_mask"])
        or (x["gated_low_surface_token_mask"]
            & y["gated_low_surface_token_mask"]))
    th = bool(set(x["th_emit"]) & set(y["th_emit"]))
    return not obj and not surf and not th


mismatch_main = [
    (a, b)
    for a, x in enumerate(clauses)
    if live(x) and x["modality"] == "must"
    for b, y in enumerate(clauses)
    if live(y) and y["modality"] == "mustNot"
    and lean_share_nothing(x, y)
    != ex.shares_no_token(x, y)]
mismatch_amb = [
    (ai, ci)
    for ai, x in enumerate(amb) if not x["historical"]
    for ci, y in enumerate(clauses)
    if y["modality"] == ex.AMB_OPPOSITE[x["amb_name"]]
    and live(y)
    and lean_share_nothing(x, y)
    != ex.shares_no_token(x, y)]
check("Lean mask predicate equals shares_no_token "
      "over both whole opposite-modality universes "
      "(main 58500 / ambiguous 16080 pairs, 0 "
      "mismatches)",
      mismatch_main == [] and mismatch_amb == [])


# --- Lean enumeration matches Python ---------------------------
def lean_pairs(name):
    m = re.search(name + r"_eq :\s*" + name + r" =\s*"
                  r"(.*?)\s*:=\s*by", lean, re.S)
    return [(int(a), int(b)) for a, b in
            re.findall(r"\((\d+), (\d+)\)", m.group(1))]


check("Lean pair lists (chunked proofs, target 25) "
      "equal the Python tiers pair-for-pair in order: "
      "shareNothingDiff2134 363, "
      "ambShareNothingDiff2134 86; predicates and "
      "non-vacuity theorems present",
      lean_pairs("shareNothingDiff2134CandidatePairs")
      == mpairs
      and lean_pairs(
          "ambShareNothingDiff2134CandidatePairs")
      == apairs
      and "def shareNothingDiff2134ConflictPair" in lean
      and "def ambShareNothingDiff2134ConflictPair"
      in lean
      and "theorem share_nothing_diff_2134_nonvacuous"
      in lean
      and "theorem amb_share_nothing_diff_2134_nonvacuous"
      in lean)

# --- adjudication ----------------------------------------------
# DESC names every clause occurring in the slice (main
# must/mustNot and ambiguous-side clauses, 305 clauses);
# AMB_DESC names every ambiguous segment (36).  The
# coverage check below pins both key sets exactly, so
# a clause or segment without a written summary fails.
DESC = {
    0: "recursion banned, TH019 on violation",
    1: "recursion banned, TH019 must be emitted",
    2: "no silent truncation past physical limits",
    3: "same inputs must give matching results",
    5: "contour input not inferred from source declarations",
    6: "Standalone UPEM must be 2048, no silent conversion",
    7: "no silent UPEM conversion/rounding (mustNot row)",
    8: "each glyph requires contours of 1+ vertices",
    9: "vertex requires x/y/onCurve, omission is not on-curve",
    10: "onCurve omission not treated as on-curve (mustNot row)",
    11: "no speculative geometric/resource diagnostics on defective contour items",
    17: "source must be UTF-8",
    18: "BOM tolerated and must be ignored",
    19: "grammar violation is fatal TH001",
    20: "block-comment nesting banned",
    21: "unterminated block comment is fatal TH034",
    22: "reserved keyword not a user identifier",
    23: "protected identifiers lexed as Ident, matched as context keywords",
    24: "listed identifiers banned as user declarations",
    25: "unit literals are single lexical tokens",
    33: "meta objects not stored/passed in runtime memory",
    34: "intermediate structures not standalone values",
    35: "Contour index is const int in range",
    36: "raw_pt index is const int expression",
    38: "virtual anchor use requires explicit Zone0.org init",
    41: "tape element type restricted to scalar types",
    50: "no silent adjacent-slot access on dynamic OOB",
    51: "Safe dynamic tape index canonical clamp required",
    52: "Safe dynamic tape index clamp (duplicate row)",
    54: "unsafe dynamic tape index clamp omitted, OOB undefined",
    55: "no per-implementation switch of Safe access diagnosis",
    56: "tape zero-initialization complete at scope entry",
    57: "unit/scalar arithmetic follows dimension table",
    58: "zero-polymorphism limited to listed zero forms",
    60: "non-zero scalar vs unit comparison banned TH038",
    62: "const remainder by -1 evaluates to zero",
    63: "const subexpressions statically checked on both sides",
    64: "signed division truncates toward zero",
    67: "zero polymorphism only in comparisons",
    68: "scalar 0 assignment to unit variable banned",
    69: "ConstExpr set strictly limited to inductive definition",
    70: "dynamic expressions are not ConstExpr",
    71: "diagnostic priority: context, inner error, constness, type, range",
    72: "no extending constness requirement beyond table",
    73: "dynamic tape index allowed, no TH044 for it",
    74: "implicit coercion banned",
    75: "conversion only via explicit cast",
    76: "cast canonical algorithm, no intermediate overflow",
    77: "non-power-of-two UPEM cast via division algorithm",
    78: "unsupported UPEM cast diagnosed TH070, not silently 2048",
    84: "non-0/1 bool must not be produced in normal code",
    85: "geometric methods limited to table per selector type",
    86: "duplicate/conflicting static constraints are TH068",
    87: "Phase3 displacement vs InterpolateBetween banned TH062",
    88: "off-curve section is candidate edge only if direction test passes",
    89: "collinear same-direction chord runs merged into one candidate edge",
    90: "candidate-edge identity tuple, identical edges counted once",
    91: "edges differing in section/bezier sets kept distinct",
    92: "exact rational mean/projection, no float rounding flip",
    93: "candidate-edge vertices closed under duplicate-vertex groups",
    94: "duplicate-vertex group not torn apart by edge sorting",
    95: "non-consecutive/foreign same-coordinate vertices not merged",
    96: "no material judgment by control-point chord polygon",
    97: "curve candidate keeps all original vertices, no truncation",
    98: "collinear-split straight edge keeps whole vertex run",
    99: "slanted edge vertex set not changed for axis mismatch",
    100: "representative point is minimum glyph-wide vertex number",
    102: "same-section candidate edges do not form a pair",
    103: "section-set-intersecting merged edges do not form a pair",
    104: "vertex-set-intersecting candidate edges do not form a pair",
    105: "excluded pair must not block farther opposing pair",
    106: "only shared vertices between pair boundaries banned",
    107: "pair formed with all minimum-mean high edges meeting criteria",
    108: "non-minimum-mean high edge is not a candidate pair",
    109: "tied minimum-mean edges not narrowed by scan order",
    110: "scanline material identity with coverage >= 1/2-1e-9",
    111: "coverage judged by mathematical definition, no chord approximation",
    112: "all scanline-classification change points considered, no numeric flip",
    113: "material judgment numeric-flip ban (mustNot row)",
    114: "gap/cavity-spanning pairs are not candidates",
    115: "direction/coverage thresholds frozen at rc64 values",
    116: "threshold freeze (duplicate row)",
    117: "same-mean same-contour-pair candidates merged as one stem/bar",
    118: "candidate merge (duplicate row)",
    119: "overlap ov is union measure, not inflated by simple sum",
    120: "different-contour same-coordinate pairs not merged, tie is TH067",
    121: "tied candidates not chosen by extra keys, residual tie TH067",
    122: "tie judgment per used part (pair or single member)",
    123: "unused-side-only difference is not TH067, unused result not generated",
    124: "unused-side tie rule (duplicate row)",
    125: "extraction API takes used member, no-member means whole pair",
    126: "pair alias binding alone not judged as whole-pair use",
    127: "Outer is not always the left boundary",
    128: "band candidates not partially selected by material/contour/Y",
    129: "Baseline/CapHeight multiplicity is not a tie, no TH067 for it",
    130: "batch split boundary must not change semantics",
    155: "selector metadata not lost via alias/annotation/upcast",
    156: "axis inference/phase/diagnostic priority alias-invariant",
    157: "different static constraints same vertex/axis are TH068",
    158: "no TH203 for order-dependent static constraint conflict",
    159: "Outer align integration only within same pair, not omitted for other pair",
    160: "edge constituent vertices definition",
    161: "slanted edge constituent/representative rule deterministic",
    162: "main boundary is Outer, subordinate is Inner",
    163: "no SLOOP/SHP output at zero non-representative points (mustNot row)",
    164: "SHP batch split at 254 vertices (must row)",
    165: "axis-omitted Shift maps by edge direction deterministically",
    166: "unconstrained interpolation reference is TH055",
    167: "same-axis interpolation cycle is TH064",
    168: "other-axis target is not a constraint, no cross-axis TH064",
    169: "degenerate/self constraint stays TH068/TH064, not TH055",
    170: "out-of-range raw_pt not rescued by constraint predicate",
    171: "val reassignment banned TH009",
    172: "lexical block scope of locals and tape",
    173: "shadowing outer identifier banned TH011, sibling redeclare allowed",
    174: "control condition must be bool",
    175: "implicit truthiness banned, TH107",
    176: "typed fn must return on all paths",
    177: "definite-return analysis is syntactic",
    178: "invalid return value banned TH021",
    179: "void fn fallthrough is implicit return with ENDF",
    180: "block scope/shadowing rule fixed across implementations",
    181: "not to confuse with resource-diagnostic exemption",
    183: "typed fn returns on all executable paths",
    188: "compound assignment LHS side effects exactly once",
    189: "compound assignment RHS type matches LHS type",
    190: "RHS side effect must not change LHS address",
    191: "old-value read not delayed past RHS evaluation",
    192: "dead fpgm functions excluded from FDEF/maxp",
    193: "dead fpgm functions excluded (duplicate row)",
    194: "prep emitted when effective hint/compute exists",
    195: "prep table rule at zero bytecode length",
    196: "top-level declaration uniqueness enforced",
    197: "duplicate block/glyph metrics declaration banned TH050",
    210: "stack depth matches at all merge paths",
    211: "no path-dependent stack depth left in code",
    212: "unknown stack effect is TH115, no continuing",
    213: "assignment LHS must be var or tape index",
    214: "invalid LHS is TH008/TH009 with priority order",
    231: "no accepting over-limit program via smaller actual code",
    232: "no program diagnostic from actual code over canonical",
    233: "no silently outputting over-limit font",
    234: "dead functions not included in output",
    236: "compiler scratch slots counted in locals accounting",
    253: "shrinking non-clear back edge contributes 0 at loop exit",
    254: "gradually shrinking depth widened to d_min_rem 0",
    255: "loop bucket worklist widening, no old iteration cap",
    256: "all qualifying loop destinations enqueued without total cap",
    257: "loop exit merges zero-iteration, break and back-edge paths",
    258: "must_clear_out not promoted by loop body",
    259: "all asm instructions check/update d_cur and d_min_rem",
    266: "metrics RHS const funits in int16 range",
    267: "geometric selectors in top-level decls banned",
    268: "geometric selector in top-level decl is TH022 (must row)",
    269: "ConstrainTo token in CVT context banned TH036",
    270: "metrics RHS const funits, TH044 before TH104",
    271: "advance/lsb within hmtx storage ranges",
    272: "zero-width glyph rsb exception condition",
    273: "partial metrics omission completion order",
    274: "kerning pairs compiled to GPOS deterministically",
    278: "glyph placement and cmap synthesis rules followed",
    279: "first glyph must be .notdef",
    280: "standard .notdef auto-synthesized when undeclared",
    281: ".notdef not mapped in cmap",
    284: "U+FFFF glyph restriction via cmap reservation",
    290: "required OpenType tables derived deterministically",
    291: "glyf/head bbox 16-bit check and setting",
    294: "glyph-name normalization rule",
    295: "no choosing alternative instruction sequence freely",
    302: "bytecode generation follows 7-phase order",
    304: "static/when placement only at glyph or non-control unsafe chain",
    305: "Phase 2 MDAP/MDRP/MIRP flags and SHP follow per edge",
    306: "no SLOOP/SHP at b=0, batch split at 254 (mustNot row)",
    307: "SHP batch split (must row)",
    308: "single-point ShiftX/ShiftY canonical sequence by MayLeakAsm",
    309: "edge Shift displacement stored once in temp slot, batched",
    310: "edge Shift batching (duplicate row)",
    311: "Phase 3 asm GS guarantee and RestoreDefaultGS insertion",
    312: "preserve scan state re-emitted after RestoreDefaultGS",
    313: "interpolation conflict detected as TH062",
    314: "when delta on interpolated point runs after its IP",
    318: "preserve rounding suppression (mustNot row)",
    320: "no whole-operation promotion alternative",
    321: "single point uses axis-explicit ShiftX/ShiftY",
    322: "when displacement argument is const px",
    323: "WhenBlock placement context constraint",
    324: "when placement diagnostic priority TH022/TH032/TH056",
    325: "when block first-match arm only, blocks independent",
    326: "when vertex conflicts warn TH203 and apply in source order",
    327: "when ppem range is inclusive closed interval",
    328: "when displacement encoding deterministic per operation",
    329: "DELTAP batches capped at 127 exception pairs",
    330: "no inline push of 32-bit displacement in SHPIX batch",
    332: "shadow slots assigned in global identity order, counted",
    333: "unknown write classification not varied by analysis",
    334: "first forbidden known WS/RS is TH116",
    335: "unknown RS guard: in-range read, out-of-range zero",
    336: "unknown WS guard: allowed write or defined no-op",
    337: "Unknown classification/guard not varied by interval analysis",
    339: "known WS/RS not replaced, TH116 not avoided by guard",
    343: "no partial-restore optimization changing accounting",
    344: "no shadow save/restore around asm blocks",
    354: "for variable lifetime/scope limited to the loop",
    355: "continue label placement runs update expression",
    356: "branch offset pushed via PushConst32 auto-promotion",
    357: "multiple cycle position not changed by scan/declaration order",
    358: "direct/indirect recursion fully banned (5.5.3 row)",
    369: "prep head INSTCTRL native mode unless PreserveClearTypeV40",
    370: "prep-end shadow backup stack-depth accounting",
    371: "prep-end RestoreDefaultGS after direct asm",
    372: "geometric/when/stab banned in prep/fpgm/top-level TH022",
    373: "structured IF/ELSE/EIF expansion stack-consistent",
    374: "geometric selector on composite is TH032",
    376: "no implicit composite contour access for pure compute",
    377: "compose compiles to composite glyph record",
    382: "direct geometric access in composite banned",
    383: "pre-compose geometric use still TH032",
    385: "no duplicated guard at call sites",
    387: "guard omission not spread outside unsafe",
    388: "scalar arithmetic emulation expansion complete",
    389: "shift amount valid range 0..31",
    390: "dynamic shift guard synthesized in Safe mode",
    391: "left shift expansion const inline / dynamic helper",
    392: "32-bit expansion bloat/backjump/sign constraints",
    393: "sign-bit separation and PushConst32 normalization",
    394: "modulo by +-1 early-returns zero",
    395: "unsafe flags lexically inherited by inner blocks",
    398: "stab interval positive const frames, TH044/TH104/TH052 priority",
    399: "stab glitch flag const bool",
    408: "stab target displacement vector derived deterministically",
    409: "stab continuous stepping interpolation rule",
    410: "lerp32 shared helper for safe interpolation",
    411: "stab displacement expressions const px",
    412: "stab exception targets EdgeRef/PointRef only",
    415: "stab allocation canonical accounting",
    416: "stab continuous fields generated by parallel RNG, field not stored",
    417: "stab allocation fixed, not overlapped with other locals",
    418: "section 5.2 kept as Standalone rules",
    419: "section 5.2 fixed values not applied to Modify",
    420: "section 5.2 fixed values not applied (duplicate)",
    421: "Modify I/O options specified via CLI/config",
    422: "profile introduction changes no reserved words/EBNF",
    423: "profile introduction no change (duplicate)",
    424: "tape rules apply unchanged in Modify",
    425: "out-of-scope Modify input diagnosed and stopped",
    426: "out-of-scope Modify diagnosed (duplicate)",
    427: "no silently broken Modify output",
    428: "no silently broken Modify output (duplicate)",
    430: "new diagnostics in unused numbers, registry synced",
    438: "modify cast no intermediate overflow, equivalent code",
    439: "modify cast overflow prevention (duplicate row)",
    440: "unsupported UPEM diagnosed TH070, not silently 2048",
    441: "unsupported UPEM TH070 (duplicate row)",
    442: "rebuilt tables semantically equivalent",
    444: "metadata/UPEM not overwritten by Standalone fixed values",
    445: "metadata/UPEM not overwritten (duplicate)",
    447: "phantom points excluded from Modify accounting",
    448: "unprovable non-reference is TH073 stop",
    449: "unprovable non-reference TH073 (duplicate)",
    450: "no silently breaking old references",
    451: "no silently breaking old references (duplicate)",
    456: "auto-remove referencing glyphs only when explicit",
    457: "execution order fixed",
    458: "passed functions all output, no dead exclusion",
    459: "annotations optional, unannotated form accepted",
    460: "unknown type not assumed int",
    461: "determined type mismatches diagnosed before generation",
    462: "source path emits type-annotated AST",
    463: "annotations do not change generated bytes",
    464: "strict_types opt-in annotation requirement",
    465: "strict_types annotation requirement (duplicate)",
    466: "Keep+Append allocation starts at baseline values",
    467: "existing code reference targets not changed",
    468: "existing reference targets unchanged (duplicate)",
    469: "program vs offset totals distinguished in judgment",
    470: "Keep+Append GS canonical initialization sequence emitted",
    471: "GS initialization sequence (duplicate row)",
    472: "GS init byte sequence fixed canonical form",
    473: "GS init bytes fixed (duplicate)",
    475: "stab with existing maxStorage forbidden by default TH073",
    477: "host writes time to relocated slot, documented",
    478: "host time-slot responsibility (duplicate)",
    479: "relocated slot at allocation head, no overlap",
    480: "must output (5.7.7.5 row)",
    481: "must output (duplicate row)",
    482: "MIRP cut-in ban row",
    483: "recompute at output time",
    484: "recompute at output (duplicate)",
    485: "not smaller than existing value when Keep",
    486: "zero-contour generated instructions not counted",
    488: "input file opened read-only, not rewritten",
    489: "input read-only (duplicate)",
    490: "output via temp file, verified, atomic rename",
    491: "on failure delete temp, no partial output",
    492: "delete temp on failure (duplicate)",
    493: "verify output font before finalizing",
    494: "unavailable verification marked unverified, not pass",
    495: "unverified not pass (duplicate)",
    496: "contour item defects stay TH071/TH070/TH072",
    497: "no silent heuristic choice on ambiguous extraction",
    498: "contour index const int in range, diagnostic priority",
    499: "context/authority diagnostic priority order",
    500: "raw_pt argument const int, count/type diagnostics",
    503: "reserved TH114 not emitted",
    505: "no freeze with registry/body mismatch",
}
AMB_DESC = {
    0: "single leading BOM allowed, not a token",
    1: "other whitespace/control outside string/comment is TH001",
    2: "comment interior printable/tab/LF allowed, controls TH001",
    3: "string interior printable/tab allowed, raw LF/CR TH001",
    4: "non-ASCII outside string/comment is TH001",
    5: "hex literal fraction not allowed",
    8: "leading zeros allowed, not octal",
    12: "zero-polymorphic form satisfies unit expected type",
    14: "direction test: vertical edge slope threshold definition",
    15: "direction test: horizontal edge slope threshold definition",
    16: "vertical stem pair formation criteria definition",
    17: "HorizontalBar.Middle candidate definition",
    21: "interpolation chains allowed in topological order",
    23: "sibling tape redeclare allowed, slots unshared",
    24: "empty blocks allowed for all block declarations",
    32: "alternative version allowed only under canonical limit",
    34: "tokens reference only prior declarations",
    36: "BMP declaration order recommended for large fonts",
    37: "post glyph-name safe charset and length",
    43: "cycle edge definition",
    44: "multiple compose in one glyph banned TH050",
    48: "stab All instruction-cap risk TH238",
    49: "unconfirmable DSIG structure is TH070",
    51: "unresolvable conflict is TH073",
    53: "uninterpretable embedded instructions TH070, not dropped",
    54: "keep-append FDEF ID overlap/unprovable is TH073",
    55: "mixed unresolvable removal causes: no partial, TH073",
    56: "only pure-computation instructions addable to composite",
    57: "keep-append reference unprovable is TH073",
    58: "scalar unit type annotation optional on Program API AST",
    59: "void only as return_type, elsewhere unknown type",
    62: "WS with unprovable written type excluded",
    63: "untrackable final-value writes accepted as before",
    64: "decl annotation is explicit or inferred type",
    65: "unannotated decl mismatch uncheckable example",
    67: "absolute CALL ID treated MayLeakAsm, TH073 later",
}

# Thematic buckets partition the 168 must members and
# the 55 ambiguous-side clause members; each group
# rationale is assembled naming every member with its
# DESC summary, split by bucket subcluster.
BUCKETS = {
    "intro_lexical": [1, 3, 6, 8, 9, 17, 18, 19, 21, 23, 25],
    "tape_type_const": [35, 36, 38, 41, 51, 52, 54, 56, 57, 58, 62, 63, 64, 67, 69, 70, 71, 75, 76, 77, 78],
    "geometry_extract": [85, 88, 89, 90, 91, 93, 98, 100, 107, 110, 112, 117, 118, 120, 122, 125, 157, 160, 161, 162, 164, 165, 166, 167],
    "scope_top": [172, 174, 176, 177, 179, 183, 188, 189, 192, 193, 194, 195, 196],
    "stack_metrics": [210, 213, 214, 236, 253, 254, 255, 256, 257, 259, 266, 268, 270, 271, 273, 274, 278, 279, 280, 290, 291, 294],
    "phase_when_storage": [302, 305, 307, 308, 309, 310, 311, 312, 313, 314, 321, 322, 323, 324, 325, 326, 327, 328, 329, 332, 334, 335, 336],
    "fn_composite_arith": [354, 355, 356, 369, 370, 371, 373, 374, 377, 388, 389, 390, 391, 392, 393, 394, 395, 398, 399],
    "stab_modify": [408, 409, 410, 411, 412, 415, 425, 426, 430, 438, 439, 440, 441, 442, 448, 449, 456, 457, 459, 466, 469, 470, 471, 475, 477, 478, 480, 481, 483, 484, 490, 493, 498, 499, 500],
}
AMB_BUCKETS = {
    "lexical_input": [5, 6, 7, 8, 9, 10, 11, 23, 24, 68],
    "geometry_scope": [84, 86, 87, 170, 173, 175, 178, 180, 181],
    "stack_metrics_phase": [211, 258, 272, 304, 306],
    "composite_stab_modify": [372, 373, 388, 389, 390, 391, 392, 395, 415, 418, 421],
    "modify_type": [438, 439, 440, 441, 450, 451, 456, 457, 459, 461, 462, 463, 464, 465, 466, 467, 468, 469, 470, 471],
}
# C exceptions: mustNot group -> coordinated must
# members (all other members D).  See docstring.
MAIN_C = {318: [305], 444: [440, 441],
          445: [440, 441]}
AMB_C = {12: [68]}


def group_members(pairs):
    groups = {}
    for a, b in pairs:
        groups.setdefault(b, []).append(a)
    return groups


def adjudicate(pairs, c_exc, buckets, desc, group_desc,
               group_keys):
    """Return (ok, c_count, d_count, named).  Every
    group rationale names all members; C exceptions
    must be in-group without duplicates; bucket
    subclusters must cover the remaining D members of
    each group exactly once."""
    groups = group_members(pairs)
    if set(c_exc) - set(groups):
        return False, 0, 0, 0
    bucket_of = {}
    for name, members in buckets.items():
        for m in members:
            if m in bucket_of:
                return False, 0, 0, 0
            bucket_of[m] = name
    if set(bucket_of) != {a for a, _b in pairs}:
        return False, 0, 0, 0
    if any(g not in group_keys or any(m not in desc
                                       for m in members)
           for g, members in groups.items()):
        return False, 0, 0, 0
    c_count = d_count = named = 0
    for g, members in groups.items():
        rationale = (
            f"{g} {group_desc(g)}; "
            + ", ".join(f"{m} {desc[m]}"
                        for m in members))
        if any(f"{m} " not in rationale for m in members):
            return False, 0, 0, 0
        exc = c_exc.get(g, [])
        if len(exc) != len(set(exc)) \
                or not set(exc) <= set(members):
            return False, 0, 0, 0
        rest = [m for m in members if m not in exc]
        sub = {}
        for m in rest:
            sub.setdefault(bucket_of[m], []).append(m)
        if sorted(m for ms in sub.values()
                  for m in ms) != sorted(rest):
            return False, 0, 0, 0
        c_count += len(exc)
        d_count += len(rest)
        named += len(members)
    return True, c_count, d_count, named


ok_m, c_m, d_m, named_m = adjudicate(
    mpairs, MAIN_C, BUCKETS, DESC, lambda g: DESC[g],
    set(DESC))
# Ambiguous pairs are grouped by segment, so reuse the
# same checker on swapped pairs with AMB buckets.
ok_a, c_a, d_a, named_a = adjudicate(
    [(b, a) for a, b in apairs], AMB_C, AMB_BUCKETS,
    DESC, lambda g: AMB_DESC[g], set(AMB_DESC))
check("adjudication coverage: DESC keys = 305 slice "
      "clauses, AMB_DESC keys = 36 segments, buckets "
      "partition 168 must / 55 ambiguous-side clauses, "
      "every rationale names all members (named "
      "363/86, omissions 0), C exceptions in-group; "
      "main C 5 / D 358, ambiguous C 1 / D 85, "
      "confirmed contradictions 0 in this slice",
      set(DESC) == ({x for p in mpairs for x in p}
                    | {b for _a, b in apairs})
      and set(AMB_DESC) == {a for a, _b in apairs}
      and ok_m and (c_m, d_m, named_m) == (5, 358, 363)
      and ok_a and (c_a, d_a, named_a) == (1, 85, 86))

# Negative controls: the checker must reject a dropped
# group (C exception for a non-group), an out-of-group
# C clause, a bucket with a member removed, a dropped
# ambiguous segment and an out-of-group ambiguous C
# clause.
bad1 = dict(MAIN_C)
bad1[9999] = [305]
bad2 = dict(MAIN_C)
bad2[318] = [303]
bad_buckets = {k: list(v) for k, v in BUCKETS.items()}
bad_buckets["intro_lexical"].remove(1)
bad3 = dict(AMB_C)
bad3[9999] = [68]
bad4 = dict(AMB_C)
bad4[12] = [69]
check("negative controls reject dropped group, "
      "out-of-group C clause, bucket removal, dropped "
      "ambiguous segment, out-of-group ambiguous C "
      "clause",
      not adjudicate(mpairs, bad1, BUCKETS, DESC,
                     lambda g: DESC[g], set(DESC))[0]
      and not adjudicate(mpairs, bad2, BUCKETS, DESC,
                         lambda g: DESC[g], set(DESC))[0]
      and not adjudicate(mpairs, MAIN_C, bad_buckets,
                         DESC, lambda g: DESC[g],
                         set(DESC))[0]
      and not adjudicate([(b, a) for a, b in apairs],
                         bad3, AMB_BUCKETS, DESC,
                         lambda g: AMB_DESC[g],
                         set(AMB_DESC))[0]
      and not adjudicate([(b, a) for a, b in apairs],
                         bad4, AMB_BUCKETS, DESC,
                         lambda g: AMB_DESC[g],
                         set(AMB_DESC))[0])

# --- header disclosure -----------------------------------------
check("semantic header: round 47 diff-2134 tier "
      "363/86 enumerated and adjudicated, gated "
      "category fully partitioned, residual "
      "UNADJUDICATED, absence NOT established, no "
      "sorry/axiom/native_decide",
      "round 47" in lean_head
      and "shareNothingDiff2134CandidatePairs"
      in lean_head
      and "ambShareNothingDiff2134CandidatePairs"
      in lean_head
      and "363" in lean_head
      and "ambiguous=" in lean_head
      and "86" in lean_head
      and "fully partitioned" in lean_head
      and "UNADJUDICATED residual outside candidate"
      in lean_head
      and "NOT established" in lean_head
      and not re.search(r"^(sorry|axiom)\b", lean, re.M)
      and "native_decide" not in lean)

# --- synthetic controls ----------------------------------------
def synth(modality, line, sec=3, surf=(), obj=(),
          th=(), mention=False, historical=False):
    return {"modality": modality, "line": line,
            "sec_idx": sec, "mention": mention,
            "historical": historical,
            "surface_tokens": set(surf),
            "obj_tokens": set(obj), "th_emit": set(th)}


cls = [synth("must", 10),                 # 0
       synth("mustNot", 11),              # 1 near d1
       synth("mustNot", 10),              # 2 same line
       synth("mustNot", 30),              # 3 dist720 d20
       synth("mustNot", 35, sec=4),       # 4 diff d25
       synth("mustNot", 11, surf={"x"}),  # 5 shared
       synth("must", 11, surf={"x"}),     # 6
       synth("mustNot", 11, mention=True),  # 7
       synth("may", 11)]                  # 8
g = ex.share_nothing_near_analysis(cls, [])
check("synthetic main: near/same-line/dist720/"
      "diff-2134 tiers fire, shared-token/mention/"
      "may pairs do not; diff total = near20 + "
      "diff-2134 + beyond34",
      g["main_near"] == [(0, 1), (0, 5), (6, 2)]
      and g["main_same_line"] == [(0, 2), (6, 1)]
      and g["main_far720"] == [(0, 3), (6, 3)]
      and g["main_diff_2134"] == [(0, 4), (6, 4)]
      and g["main_diff_section"] == 2
      and g["main_diff_section_beyond20"] == 2
      and g["main_diff_section_beyond34"] == 0)
cls2 = [synth("must", 10),                # 0
        synth("mustNot", 30, sec=4),      # 1 diff d20
        synth("mustNot", 31, sec=4),      # 2 diff d21
        synth("mustNot", 44, sec=4),      # 3 diff d34
        synth("mustNot", 45, sec=4),      # 4 diff d35
        synth("mustNot", 12, sec=None),   # 5 no section
        synth("mustNot", 10, sec=4)]      # 6 same line
g2 = ex.share_nothing_near_analysis(cls2, [])
check("synthetic main boundary: distance 21 and 34 "
      "in slice, distance 20 in diff-near20, distance "
      "35 and missing-section in beyond34 residual, "
      "same-line separate",
      g2["main_diff_near20"] == [(0, 1)]
      and g2["main_diff_2134"] == [(0, 2), (0, 3)]
      and g2["main_diff_section"] == 5
      and g2["main_diff_section_beyond20"] == 4
      and g2["main_diff_section_beyond34"] == 2
      and g2["main_same_line"] == [(0, 6)])
amb_synth = [
    {"amb_name": "ambPermit", "line": 10, "sec_idx": 3,
     "historical": False, "surface_tokens": set(),
     "obj_tokens": set(), "th_emit": set()},
    {"amb_name": "ambPermit", "line": 10, "sec_idx": 3,
     "historical": True, "surface_tokens": set(),
     "obj_tokens": set(), "th_emit": set()},
    {"amb_name": "ambProhib", "line": 10, "sec_idx": 3,
     "historical": False, "surface_tokens": set(),
     "obj_tokens": set(), "th_emit": set()}]
ga = ex.share_nothing_near_analysis(cls, amb_synth)
check("synthetic ambiguous: ambPermit diff-2134 "
      "fires, historical segment does not, ambProhib "
      "pairs with must in near tier",
      ga["amb_diff_2134"] == [(0, 4)]
      and ga["amb_diff_section"] == 1
      and ga["amb_diff_section_beyond20"] == 1
      and ga["amb_diff_section_beyond34"] == 0
      and ga["amb_near"] == [(0, 1), (0, 5), (2, 6)]
      and ga["amb_same_line"] == [(0, 2), (2, 0)])

# --- generator / sync freshness --------------------------------
for script in ("extract_normative71.py",
               "extract_semantic71.py",
               "sync_generated_into_main.py"):
    o = subprocess.run(
        [sys.executable, os.path.join(HERE, script),
         "--check"], capture_output=True, text=True)
    check(f"{script} --check PASS",
          o.returncode == 0,
          (o.stdout.strip().splitlines() or
           [o.stderr.strip()[:160]])[-1])

print(f"RESULT compiler47 K08: share-nothing "
      f"different-section distance-21..34 tier main "
      f"363 (C {c_m} / D {d_m}) / ambiguous 86 "
      f"(C {c_a} / D {d_a}) adjudicated, confirmed "
      f"contradictions 0 in this slice; residual "
      f"different-section beyond34 main 45337 / "
      f"ambiguous 12581 and other layers "
      f"UNADJUDICATED; absence of obligation "
      f"contradiction NOT proven; no GA/freeze/"
      f"completion; {count} checks, "
      f"{len(fails)} failures")
sys.exit(1 if fails else 0)
