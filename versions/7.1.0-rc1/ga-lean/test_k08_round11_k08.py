#!/usr/bin/env python3
"""K08 round 11: surface-overflow classification + signal
subset adjudication.

Round 10 counted the surface-overflow pairs (main 2283,
ambiguous 1018: sharing only a df > 5 surface token) as an
UNADJUDICATED residual.  This test pins the round-11
extension of extract_semantic71.py
(reports/round11-k08.md):

- The whole overflow is mechanically classified (minimum
  shared-token df band, shared-token count, condition
  class, section/line, subject overlap, token-less side,
  dominant token).  Classification groups pairs; it prunes
  nothing and a class is not a verdict.
- The adjudicatable signal subset -- (band) a shared
  token of df 6..8, (multi) at least two shared overflow
  tokens, or (line) same spec line -- is enumerated in
  Lean (surfaceOverflowSubsetCandidatePairs 479 /
  ambSurfaceOverflowSubsetCandidatePairs 146) and every
  pair is adjudicated below (97 mustNot groups / 35 amb
  groups, confirmed contradictions 0).
- The remaining overflow pairs (main 1804 / ambiguous
  872; by construction a single shared token of df >= 9
  on different lines) stay an UNADJUDICATED residual,
  counted in the generated header, not enumerated.  The
  subset boundary is still df-dependent (band-only pairs
  leave it at df 8 -> 9 for the residual, df 6 -> 5 enters
  the df 2..5 surface channel); the synthetic checks below
  demonstrate both migrations, and adjudication coverage
  is asserted on the enumerated subset so a regeneration
  that drops an adjudicated pair fails and forces an
  explicit recorded removal.

Generated from the spec snapshot current during the work
(the spec moved under parallel round-11 edits; clause and
candidate counts were unchanged at regeneration); at
round-11 integration both tables must be regenerated from
the final spec, new candidates re-adjudicated, and the
embedded regions re-synced.  Candidate generation +
adjudication, NOT a proof of absence of contradiction.
No GA/freeze/completion claim.

Adjudication partition format: main keyed by mustNot
clause index over must clause indices, ambiguous keyed by
amb clause index over main clause indices;
(rationale, {"C": [...], "S": [...]}) with C =
complementary, S = scope-disjoint, remaining clauses
D = different action (shared surface token only).  The
rationale must cover the D rest.
"""
import collections
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import extract_semantic71 as ex  # noqa: E402

LEAN = os.path.join(HERE, "truesharp-7.1.0-rc1-semantic71-draft.lean")
MAIN = os.path.join(HERE, "truesharp-7.1.0-rc1-lean4-all-draft.lean")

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
amb, amb_in_marked, amb_in_mention = ex.extract_ambiguous(spec_text)
amb_an = ex.ambiguous_analysis(clauses, amb, analysis)
lean = open(LEAN, encoding="utf-8").read()
main = open(MAIN, encoding="utf-8").read()
sdf = analysis["sdf"]

mo = analysis["overflow_pairs"]
ao = amb_an["overflow_pairs"]
# Round 12 added a fourth (section) signal to the subset
# (616/202; reports/round12-k04k08.md, adjudicated in
# test_k08_round12_k08.py).  Compiler round 7 (reports/
# compiler7-k08.md): new amb 53 adds 40 overflow pairs,
# 7 of them in this band/multi/line subset (153), the
# other 33 single-token df>=9 different-line pairs join
# the residual below; main pairs unchanged by identity.
# Clause indices >= 451 remapped +2, amb >= 53 remapped
# +1 in the adjudication tables.  A parallel compiler-7
# edit added amb 54 (partial-removal ban: overflow +38,
# subset +3 multi pairs adjudicated below, residual +35)
# and the auto-remove duty 455 (main overflow +18 and
# amb overflow +3, all residual); keys/named remapped
# again (amb >= 54 +1, clause >= 453 +3).  Compiler10
# (reports/compiler10-k08.md): amb 59/62 added
# by the 5.7.6.4 edit; amb 59 has no overflow pair, amb 62
# adds 9 band pairs to this subset (156 -> 165), residual
# unchanged; amb indices >= 59 remapped by identity.
# Compiler12 integration: the 5.7.6.4 fixed-point/projection
# edit expands amb 62's limitation segment only (clauses 526,
# amb 66 unchanged; amb 62 gains a condition facet, moving
# cond-class snapshots).  Amb overflow 1114 -> 1148, all 34
# new pairs involving amb 62: 3 multi pairs (clauses 32/161/
# 497) join this subset (165 -> 168, adjudicated in group 62
# below, all D), the existing (62, 88) pair gains the case
# token, 1 df-9 pair joins the compiler12 next band
# (test_compiler12_k08.py), and 30 single-token df>=11 pairs
# join the UNADJUDICATED residual (891 -> 922 after the
# round-12 section signal); main pairs unchanged by identity
# (reports/compiler12.md).
# Compiler13 integration: the 5.7.6.4 projection-weakening
# edit rewrites amb 62's limitation wording only (clauses
# 526 / amb 66 unchanged; a parenthetical full stop is
# changed to a comma at integration so the segment is not
# truncated).  No new pair anywhere and main pairs are
# identical; amb 62 loses the at-least word, so amb
# overflow 1148 -> 1147 (df-9 pair (62, 110) leaves the
# residual, 922 -> 921 after round 12; (62, 497) stays in
# this subset, shared words 3 -> 2, min-df band 9-10 ->
# 11-15).  Pins below follow; see reports/compiler13.md.
# Compiler17 integration: the 5.7.6.4 alternative-union
# edit rewrites amb 62 only; its keep word adds one amb
# overflow pair (62, 91) (keep df11), amb overflow
# 1147 -> 1148, round-11 residual 979 -> 980, final
# residual 921 -> 922.  Adjudicated D in
# test_compiler13_k08.py; see reports/compiler17.md.
# This test pins the round-11 subset (479/168) and its
# adjudication below, so filter the section-only pairs
# out; they are not dropped from adjudication, they moved
# to the round-12 test.
msub = [(a, b, t) for a, b, t
        in analysis["overflow_subset_pairs"]
        if ex.overflow_signal(
            t, analysis["sdf"],
            clauses[a]["line"] == clauses[b]["line"])]
asub = [(a, b, t) for a, b, t
        in amb_an["overflow_subset_pairs"]
        if ex.overflow_signal(
            t, analysis["sdf"],
            amb[a]["line"] == clauses[b]["line"])]


def signal(a, b, toks, left, right):
    return ex.overflow_signal(
        toks, sdf, left[a]["line"] == right[b]["line"])


def classify(pairs, left, right):
    cond = [0, 0, 0, 0]
    for a, b, _t in pairs:
        cond[ex.cond_overlap_class(left[a], right[b])] += 1
    return dict(
        n=len(pairs), cond=cond,
        distinct_left=len({a for a, _b, _t in pairs}),
        distinct_right=len({b for _a, b, _t in pairs}),
        same_section=sum(1 for a, b, _t in pairs
                         if left[a]["sec_idx"]
                         == right[b]["sec_idx"]),
        same_line=sum(1 for a, b, _t in pairs
                      if left[a]["line"] == right[b]["line"]),
        subject_overlap=sum(
            1 for a, b, _t in pairs
            if left[a]["subject_mask"] & right[b]["subject_mask"]),
        primary_same=sum(
            1 for a, b, _t in pairs
            if left[a]["primary_subject"]
            and left[a]["primary_subject"]
            == right[b]["primary_subject"]),
        shared_counts=dict(sorted(collections.Counter(
            len(t) for _a, _b, t in pairs).items())),
        tokenless=dict(collections.Counter(
            (not left[a]["obj_tokens"],
             not right[b]["obj_tokens"])
            for a, b, _t in pairs)))


def df_band(toks):
    m = min(sdf[t] for t in toks)
    return ("6-8" if m <= 8 else "9-10" if m <= 10
            else "11-15" if m <= 15 else "16-25" if m <= 25
            else "26-52" if m <= 52 else "54" if m == 54
            else "68")


# --- whole-overflow mechanical classification ------------------
# Round23 integration (compiler25 DSIG + K05 WS may-write):
# main overflow/subset unchanged by identity; amb overflow
# 1152 -> 1163 (13 new pairs, 2 moved to weak-surface),
# band/multi/line subset 169 -> 173 (amb 49 x 137/461/
# 493/506, shared 確定 df8, adjudicated D below), residual
# 983 -> 990.  Tables remapped by identity.
check("overflow main 2301 / amb 1163, subset 479 / 173, "
      "residual 1822 / 990",
      (len(mo), len(ao), len(msub), len(asub))
      == (2301, 1163, 479, 173)
      and len(mo) - len(msub) == 1822
      and len(ao) - len(asub) == 990)
check("main overflow classification snapshot",
      classify(mo, clauses, clauses) == dict(
          n=2301, cond=[990, 637, 657, 17], distinct_left=207,
          distinct_right=116, same_section=231, same_line=29,
          subject_overlap=1043, primary_same=393,
          shared_counts={1: 2056, 2: 230, 3: 11, 4: 4},
          tokenless={(True, True): 718, (True, False): 369,
                     (False, True): 1214}),
      str(classify(mo, clauses, clauses)))
check("amb overflow classification snapshot",
      classify(ao, amb, clauses) == dict(
          n=1163, cond=[327, 197, 450, 189], distinct_left=53,
          distinct_right=293, same_section=93, same_line=12,
          subject_overlap=528, primary_same=231,
          shared_counts={1: 1088, 2: 71, 3: 4},
          tokenless={(True, True): 227, (True, False): 344,
                     (False, True): 592}),
      str(classify(ao, amb, clauses)))
check("main subset classification snapshot",
      classify(msub, clauses, clauses) == dict(
          n=479, cond=[266, 162, 51, 0], distinct_left=145,
          distinct_right=97, same_section=94, same_line=29,
          subject_overlap=272, primary_same=110,
          shared_counts={1: 234, 2: 230, 3: 11, 4: 4},
          tokenless={(True, True): 176, (True, False): 103,
                     (False, True): 200}),
      str(classify(msub, clauses, clauses)))
check("amb subset classification snapshot",
      classify(asub, amb, clauses) == dict(
          n=173, cond=[75, 53, 34, 11], distinct_left=40,
          distinct_right=108, same_section=35, same_line=12,
          subject_overlap=85, primary_same=34,
          shared_counts={1: 98, 2: 71, 3: 4},
          tokenless={(True, True): 47, (True, False): 35,
                     (False, True): 91}),
      str(classify(asub, amb, clauses)))
check("df bands main/amb",
      collections.Counter(df_band(t) for _a, _b, t in mo)
      == {"6-8": 260, "9-10": 247, "11-15": 343,
          "16-25": 375, "26-52": 207, "54": 261, "68": 608}
      and collections.Counter(df_band(t) for _a, _b, t in ao)
      == {"6-8": 116, "9-10": 95, "11-15": 124,
          "16-25": 60, "54": 173, "68": 595})
check("dominant generic surface words: only-case / "
      "only-glyph / subset-of-both main 608/261/869, "
      "amb 595/163/768; residual 607/260/867, 595/163/758",
      (sum(t == ["J:場合"] for _a, _b, t in mo),
       sum(t == ["K:グリフ"] for _a, _b, t in mo),
       sum(set(t) <= {"J:場合", "K:グリフ"}
           for _a, _b, t in mo),
       sum(t == ["J:場合"] for _a, _b, t in ao),
       sum(t == ["K:グリフ"] for _a, _b, t in ao),
       sum(set(t) <= {"J:場合", "K:グリフ"}
           for _a, _b, t in ao))
      == (608, 261, 869, 595, 163, 768))
check("signal combos main/amb",
      collections.Counter(signal(a, b, t, clauses, clauses)
                          for a, b, t in msub)
      == {("band",): 213, ("multi",): 199,
          ("band", "multi"): 38, ("line",): 17,
          ("band", "multi", "line"): 5, ("band", "line"): 4,
          ("multi", "line"): 3}
      and collections.Counter(signal(a, b, t, amb, clauses)
                              for a, b, t in asub)
      == {("band",): 88, ("multi",): 47,
          ("band", "multi"): 26, ("line",): 10,
          ("band", "multi", "line"): 2})
check("amb kinds overflow/subset",
      collections.Counter(amb[a]["amb_name"]
                          for a, _b, _t in ao)
      == {"ambProhib": 680, "ambPermit": 327,
          "ambShould": 90, "ambDuty": 66}
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b, _t in asub)
      == {"ambProhib": 92, "ambPermit": 61,
          "ambDuty": 14, "ambShould": 6})

# --- subset/residual partition, independently recomputed -------
def residual(pairs, subset):
    keep = {(a, b) for a, b, _t in subset}
    return [(a, b, t) for a, b, t in pairs
            if (a, b) not in keep]


mres, ares = residual(mo, msub), residual(ao, asub)
check("subset is exactly the signal pairs; residual is "
      "single token df>=9, different lines",
      all(signal(a, b, t, clauses, clauses)
          for a, b, t in msub)
      and all(signal(a, b, t, amb, clauses)
              for a, b, t in asub)
      and all(len(t) == 1 and sdf[t[0]] >= 9
              and clauses[a]["line"] != clauses[b]["line"]
              for a, b, t in mres)
      and all(len(t) == 1 and sdf[t[0]] >= 9
              and amb[a]["line"] != clauses[b]["line"]
              for a, b, t in ares)
      and (len(mres), len(ares)) == (1822, 990))
check("subset disjoint from earlier channels",
      not ({(a, b) for a, b, _t in msub}
           & {(a, b) for a, b, _t in analysis["pairs"]})
      and not ({(a, b) for a, b, _t in msub}
               & {(a, b) for a, b, _t
                  in analysis["generic_pairs"]})
      and not ({(a, b) for a, b, _t in msub}
               & {(a, b) for a, b, _t
                  in analysis["surface_pairs"]})
      and not ({(a, b) for a, b, _t in asub}
               & {(a, b) for a, b, _s, _t in amb_an["strong"]})
      and not ({(a, b) for a, b, _t in asub}
               & {(a, b) for a, b, _t
                  in amb_an["weak_generic_pairs"]})
      and not ({(a, b) for a, b, _t in asub}
               & {(a, b) for a, b, _t
                  in amb_an["weak_surface_pairs"]})
      and not ({(a, b) for a, b, _t in asub}
               & {(a, b) for a, b, _t in amb_an["rare_pairs"]}))
check("overflow dictionary 154 tokens, band tier 82 "
      "(df6/7/8 = 40/23/19)",
      len(analysis["surface_overflow_tokens"]) == 154
      and len(analysis["surface_band_tokens"]) == 82
      and collections.Counter(
          sdf[t] for t in analysis["surface_band_tokens"])
      == {6: 40, 7: 23, 8: 19})
check("band-only boundary dependence main 88 at df6 / "
      "77 at df8, amb 41 / 38",
      (sum(signal(a, b, t, clauses, clauses) == ("band",)
           and min(sdf[x] for x in t) == 6
           for a, b, t in msub),
       sum(signal(a, b, t, clauses, clauses) == ("band",)
           and min(sdf[x] for x in t) == 8
           for a, b, t in msub),
       sum(signal(a, b, t, amb, clauses) == ("band",)
           and min(sdf[x] for x in t) == 6
           for a, b, t in asub),
       sum(signal(a, b, t, amb, clauses) == ("band",)
           and min(sdf[x] for x in t) == 8
           for a, b, t in asub)) == (88, 77, 41, 38))

# --- Lean pair lists verbatim + header disclosure --------------
for name, pairs in (
        ("surfaceOverflowSubsetCandidatePairs_eq",
         analysis["overflow_subset_pairs"]),
        ("ambSurfaceOverflowSubsetCandidatePairs_eq",
         amb_an["overflow_subset_pairs"])):
    lean_pairs = [(int(a), int(b)) for a, b in re.findall(
        r"\((\d+), (\d+)\)",
        lean.split(name)[1].split(":= by")[0])]
    check(f"lean {name} lists same pairs",
          lean_pairs == [(a, b) for a, b, _t in pairs],
          f"lean={len(lean_pairs)}")
check("overflow dictionary/band mask/predicates in lean, "
      "no sorry",
      "surfaceOverflowTokenNames" in lean
      and "surfaceBandMask" in lean
      and "surfaceOverflowSubsetConflictPair" in lean
      and "ambSurfaceOverflowSubsetConflictPair" in lean
      and "surface_overflow_subset_nonvacuous" in lean
      and not re.search(r"^\s*(sorry|axiom)\b|native_decide",
                        lean, re.M))
check("lean header: round11 subset + UNADJUDICATED "
      "residual + df-dependent boundary",
      "Round 11" in lean[:60000]  # widened compiler57, compiler77, compiler80 (header grew)
      and "surfaceOverflowSubsetCandidatePairs" in lean[:60000]  # widened compiler57, compiler77, compiler80 (header grew)
      and "ambSurfaceOverflowSubsetCandidatePairs" in lean[:60000]  # widened compiler57, compiler77, compiler80 (header grew)
      and "UNADJUDICATED residual" in lean[:60000]  # widened compiler57, compiler77, compiler80 (header grew)
      and "NOT established" in lean[:60000])  # widened compiler57, compiler77, compiler80 (header grew)

# --- main subset adjudication (479 pairs, 97 mustNot groups) ---
MAIN_ADJ = {
    2: ("no silent truncation over physical limits; duties "
        "are zero-init, prep skip, bytecode expansion/phase/"
        "label/INSTCTRL, different actions", {}),
    5: ("contour input not inferred from source; CLI/config "
        "specification and glyph-name resolution from the "
        "input font are complementary, when-order and typed-"
        "AST duties different actions", {"C": [421, 436]}),
    7: ("Standalone UPEM 2048, no silent conversion; "
        "diagnose unspecified Modify input instead of "
        "substituting Standalone rules is complementary",
        {"C": [221]}),
    10: ("onCurve omission is not true; Safe clamp duties "
         "share only the word for required, different action",
         {}),
    22: ("reserved words are not user identifiers; "
         "context-keyword lexing, asm relaxation and "
         "single-rule parse are complementary, use/user "
         "duties different actions", {"C": [23, 204, 209]}),
    24: ("protected identifiers must not be declared; "
         "extraction, runtime-guard and for-scope duties "
         "share only surface words, different actions", {}),
    50: ("dynamic index must not silently access the "
         "adjacent slot; generated runtime-guard read/write "
         "is scope-disjoint, allocation/leak/PreserveNative/"
         "scratch/shift/host-time duties different actions",
         {"S": [335, 336]}),
    55: ("no per-implementation switch to diagnostic-stop "
         "for unprovable Safe access; mandatory canonical "
         "clamp is complementary, extraction-speedup and "
         "Safe guard duties different actions",
         {"C": [51, 52]}),
    68: ("bare scalar 0 must not be assigned to a unit "
         "variable; integer duties (remainder, GlyphID, "
         "bbox, function ID) different actions", {}),
    72: ("constancy requirement must not extend beyond the "
         "table; duties share only the word for this "
         "section, different actions", {}),
    82: ("non-0/1 from unsafe/asm must not affect normal "
         "semantics; equivalent-code and allocation-start "
         "duties different actions", {}),
    84: ("non-0/1 must not be generated in normal code; "
         "overflow-free equivalent-code and allocation "
         "duties different actions", {}),
    92: ("exact rational values, no float rounding of "
         "order/tie/material; candidate merge/identity/keep "
         "definitions are complementary, stack-order and "
         "phase-order duties different actions",
         {"C": [89, 90, 91]}),
    94: ("duplicate-vertex groups must not be torn apart; "
         "candidate-edge, identity, keep-distinct, closure "
         "and representative-point definitions are "
         "complementary", {"C": [88, 90, 91, 93, 100]}),
    95: ("non-consecutive same-coordinate vertices must "
         "not merge on coordinates alone; identity and "
         "keep-distinct definitions are complementary, "
         "angle-bracket/GlyphID/cmap/function duties "
         "different actions", {"C": [90, 91]}),
    97: ("curve segments must not be truncated to chord "
         "ends; candidate/material/merge definitions are "
         "complementary, suffix-boundary and INSTCTRL "
         "duties different actions",
         {"C": [89, 110, 117, 118]}),
    99: ("slanted edges keep their constituent set; "
         "keep-distinct, collinear closure, merge and "
         "result-matching duties are complementary",
         {"C": [91, 98, 117, 118, 132]}),
    102: ("same-section candidate edges must not pair; "
          "exact-fallback duties are complementary, clamp-"
          "omission boundary and peak duties different "
          "actions", {"C": [133, 144]}),
    106: ("corner sharing is normal, only pair-boundary "
          "sharing is banned; duties share only the word "
          "for shared (edge definition, MDAP, helpers, stab "
          "accounting), different actions", {}),
    111: ("coverage must not be decided by control-polygon "
          "approximation; considering every critical "
          "position exactly is complementary",
          {"C": [112]}),
    113: ("every critical position considered, no "
          "approximation changing the conclusion; exact-"
          "fallback duties are complementary, pair-formation "
          "and surface-word duties different actions",
          {"C": [133, 144]}),
    115: ("rc64 fixed direction threshold must not change; "
          "edge definition and Modify-unsupported duties "
          "share only rc64/64, different actions", {}),
    116: ("duplicate marker row of 115; same adjudication",
          {}),
    126: ("alias binding alone is not pair-wide tie "
          "judgement; unit/whole/use duties different "
          "actions", {}),
    127: ("Outer is not always the left boundary; rule "
          "duties (literal, extraction, return, Modify "
          "diagnosis) different actions", {}),
    128: ("no partial candidate selection by material/"
          "contour/Y; duties share only the word for part, "
          "different actions", {}),
    130: ("batch-split boundaries must not change "
          "semantics; SHP/Shift/SHPIX batching duties are "
          "the complementary batching side",
          {"C": [164, 309, 310, 331]}),
    134: ("float pre-judgement falls back to exact "
          "judgement; exact-consideration, result-matching "
          "and refinement duties are complementary, clamp "
          "boundary and peak duties different actions",
          {"C": [112, 132, 144]}),
    135: ("work limits must not change acceptance or "
          "diagnosis; speedup only when results match the "
          "definition is complementary", {"C": [132]}),
    138: ("same extraction rule, no re-extraction by "
          "selector name; merge/result-matching/edge-"
          "definition/determinism duties are complementary, "
          "確定/検証/セレクタ surface duties different "
          "actions", {"C": [117, 118, 132, 160, 509]}),
    139: ("curve_extreme is part of the single extraction "
          "API; result-matching, same-rule and extraction-"
          "rule duties are complementary, rest different "
          "actions", {"C": [132, 137, 161]}),
    140: ("flat segments are one candidate, no self tie; "
          "merge and result-matching duties are "
          "complementary", {"C": [117, 118, 132]}),
    142: ("finite exact material procedure, no float "
          "error changing the conclusion; exact/fallback/"
          "same-rule/refinement duties are complementary, "
          "rest different actions",
          {"C": [112, 133, 137, 144]}),
    143: ("1e-9 is part of the threshold, no added "
          "tolerance; material-coverage duty is the "
          "complementary threshold side, rest share only "
          "10/part/definition words, different actions",
          {"C": [110]}),
    145: ("exact tie/boundary comparison, no tolerance; "
          "exact-fallback duty is complementary, integer/"
          "boundary duties different actions",
          {"C": [133]}),
    147: ("certifiable band side must be decided, not "
          "undetermined by closeness; duties share only "
          "case/outside words, different actions", {}),
    149: ("non-affecting undetermined pairs are not a "
          "diagnostic reason; merge, result-matching and "
          "same-rule duties are complementary",
          {"C": [117, 118, 132, 137]}),
    150: ("band width 1e-10 is normative; finite-"
          "refinement undetermined handling is "
          "complementary, rest share only 10, different "
          "actions", {"C": [151]}),
    152: ("no implementation representation "
          "normalization; merge and result-matching duties "
          "operate on the given representation, "
          "complementary", {"C": [117, 118, 132]}),
    163: ("b=0 emits no SLOOP/SHP; tape-length, candidate "
          "and representative duties different actions", {}),
    170: ("out-of-range raw_pt is not rescued by a "
          "constraint predicate; generated runtime guards "
          "are scope-disjoint, shift guard different action",
          {"S": [335, 336]}),
    180: ("block-scope/shadowing rules fixed; strict/rc64 "
          "duties (literal, edge, type, parse, phase, "
          "Modify-unsupported, resolution) different "
          "actions", {}),
    184: ("no automatic inheritance across function/glyph "
          "boundaries; clamp non-inheritance is "
          "complementary, boundary-word duties different "
          "actions", {"C": [54]}),
    185: ("identifier case is not a classification basis; "
          "identifier/確定/rc64 duties different actions",
          {}),
    187: ("name resolution must not be omitted outside "
          "the body scan; offset-accounting duty shares "
          "only the offset word, different action", {}),
    211: ("path-dependent stack depth must not remain; "
          "depth agreement at merges is complementary, "
          "stack/generation duties different actions",
          {"C": [210]}),
    220: ("Standalone fixed values must not auto-apply "
          "to Modify; diagnosing unspecified Modify input "
          "is complementary, rest Modify duties different "
          "actions", {"C": [221]}),
    222: ("placement choice must not change acceptance/"
          "diagnosis/semantics; equivalent-code and "
          "allocation duties different actions", {}),
    225: ("GPOS/GSUB LookupList order must not change; "
          "order duties (candidate identity, leak lowering, "
          "phase order) different actions", {}),
    226: ("preserved GPOS/GSUB must not change; order/"
          "指定/Modify duties different actions", {}),
    229: ("optional choices must not change judgements; "
          "helper-length cap and canonical storage "
          "judgement are complementary, helper-placement "
          "duties different actions", {"C": [242, 469]}),
    231: ("smaller generation does not accept an "
          "over-limit program; INSTCTRL duty shares only "
          "guarantee/byte words, different action", {}),
    233: ("over-limit fonts must not be silently output; "
          "generating within canonical values is "
          "complementary, output/generation duties "
          "different actions", {"C": [230]}),
    234: ("Dead functions must not be output; void-"
          "function implicit ENDF duty different action",
          {}),
    240: ("references must not be cancelled by algebraic "
          "identity; reference/one-side duties different "
          "actions", {}),
    284: ("U+FFFF cmap reservation; touched-point "
          "verification duty shares only both/glyph words, "
          "different action", {}),
    318: ("MDAP[0] without rounding snap; case/vertex/"
          "application/output duties different actions", {}),
    330: ("promoted SHPIX displacement must not be "
          "inline-pushed; split/output/management/number "
          "duties different actions", {}),
    333: ("unknown-write classification fixed in rc64; "
          "case/implementation/range/rc64 duties different "
          "actions", {}),
    337: ("Unknown classification and guard insertion "
          "fixed; the generated write guard is "
          "complementary", {"C": [336]}),
    343: ("subset-restore optimization must not change "
          "the restore sequence or length accounting; "
          "glyph duties different actions", {}),
    350: ("shadowing redeclaration banned; band and "
          "touched-point duties different actions", {}),
    358: ("recursion banned; Storage/destruction duties "
          "(anchor, tape allocation, zero-init, leak "
          "lowering, frame, assignment, stab) different "
          "actions", {}),
    368: ("unimplemented/mismatched acceptance results "
          "are not success; same-line result and glyph-"
          "observable duties are complementary",
          {"C": [366, 367]}),
    376: ("pure computation does not grant implicit "
          "composite contour access; composite duties are "
          "prep/table/bbox/phase/INSTCTRL/record/flags/"
          "preserve, none grants contour access, different "
          "actions", {}),
    382: ("direct geometry/when/stab banned in composite "
          "glyphs; simple-glyph touched verification is "
          "scope-disjoint, selector duties different "
          "actions", {"S": [299]}),
    385: ("zero-division guard must not be duplicated at "
          "call sites; single shared-helper guard is "
          "complementary, synthesis duties different "
          "actions", {"C": [384]}),
    387: ("guard omission must not spread outside unsafe; "
          "band-certification duty shares only the outside "
          "word, different action", {}),
    416: ("Continuous displacement field must not be kept "
          "whole in Storage; generation-cap and stab-step "
          "duties different actions", {}),
    417: ("stab allocation must not overlap locals/"
          "scratch/tape; generation duties different "
          "actions", {}),
    419: ("Modify processing must not apply 5.2 fixed "
          "values; maintaining 5.2 as Standalone is scope-"
          "disjoint, diagnose-unspecified and preserve-UPEM "
          "are complementary, rest Modify duties different "
          "actions", {"S": [418], "C": [221, 437]}),
    420: ("duplicate marker row of 419; same adjudication",
          {"S": [418], "C": [221, 437]}),
    422: ("Modify introduction must not change reserved "
          "words/EBNF/priority; CLI/config specification "
          "duty different action", {}),
    423: ("duplicate marker row of 422; same adjudication",
          {}),
    424: ("tape rules apply unchanged in Modify, no loop "
          "substitute for zero-init; Safe clamp duties are "
          "complementary, for-scope and clamp-word duties "
          "different actions", {"C": [51, 52]}),
    427: ("unsupported input must not silently become a "
          "broken font; verify-before-finalize is "
          "complementary, output duties different actions",
          {"C": [493]}),
    428: ("duplicate marker row of 427; same adjudication",
          {"C": [493]}),
    444: ("metadata must not be overwritten with "
          "Standalone fixed values; diagnose-unspecified "
          "Modify input is complementary", {"C": [221]}),
    445: ("duplicate marker row of 443; same adjudication",
          {"C": [221]}),
    447: ("Phantom Points excluded from Modify extraction; "
          "selector/Modify duties different actions", {}),
    458: ("direct-API functions are all output, Dead "
          "exclusion does not apply; source/function duties "
          "different actions", {}),
    463: ("annotations must not change generated bytes; "
          "phase-skip duty shares only generation/byte "
          "words, different action", {}),
    467: ("existing code references must not change; GS "
          "initialization before entry does not change "
          "references, complementary", {"C": [470, 471]}),
    468: ("duplicate marker row of 461; same adjudication",
          {"C": [470, 471]}),
    479: ("relocation target allocated at the head, no "
          "overlap; head-word duties different actions", {}),
    486: ("zero-contour generated payload is not saved/"
          "counted, embedded existing instructions are; "
          "preserving unchanged glyphs is complementary, "
          "keep/instruction duties different actions",
          {"C": [446]}),
    488: ("input file is read-only; temp-file output with "
          "atomic rename is complementary, CLI duty "
          "different action", {"C": [490]}),
    489: ("duplicate marker row of 482; same adjudication",
          {"C": [490]}),
    491: ("on failure delete the temp file, leave no "
          "partial output; temp-file-plus-rename is "
          "complementary, leak/CLI duties different "
          "actions", {"C": [490]}),
    492: ("duplicate marker row of 485; same adjudication",
          {"C": [490]}),
    497: ("ambiguous extraction must not silently pick by "
          "heuristic; speedup only on result match is "
          "complementary", {"C": [132]}),
    501: ("fatal errors generate no output; output duties "
          "different actions", {}),
    505: ("registry/text mismatch must not be frozen; "
          "edge-definition and Modify-unsupported duties "
          "share only rc64/64, different actions", {}),
    507: ("runtime truncation is not normal completion; "
          "result/race/result duties different actions", {}),
    508: ("infinite loops and over-limit are not success; "
          "loop duties (worklist, merge, for-scope, helper) "
          "different actions", {}),
    511: ("curve material judgement is exact; considering "
          "every critical position exactly is "
          "complementary", {"C": [112]}),
    514: ("unsupported features must not generate broken/"
          "partial fonts; maintaining 5.2 as Standalone is "
          "scope-disjoint, font/glyph generation duties "
          "different actions", {"S": [418]}),
}

# --- amb subset adjudication (168 pairs, 38 amb groups) --------
# Compiler23 integration: the K05 spec edit adds amb
# segment 59 (raw-asm no-write proof, ambPermit); amb
# indices >= 59 are remapped +1 by segment identity
# (existing pairs move 0, mechanically verified) and
# count pins follow measured values.  Segment-59 pairs
# are adjudicated D in their channel suites
# (reports/compiler23-k08.md).
AMB_ADJ = {
    0: ("single leading BOM permitted; relocation-head and "
        "file duties different actions", {}),
    4: ("non-ASCII outside strings/comments is TH001; "
        "identifier duties different actions", {}),
    7: ("pixel literal bounds permitted as stated; "
        "immediately-before duties (SHPIX pre-store, asm "
        "shadow) different actions", {}),
    8: ("leading zeros permitted, not octal; threshold "
        "duties share only the number 10, different "
        "actions", {}),
    11: ("strings are declaration-argument only, not "
         "usable in general expressions/asm; use duties "
         "different actions", {}),
    12: ("zero-polymorphic form satisfies unit expectation; "
         "確定/rc64 duties different actions", {}),
    13: ("saturation is no excuse to permit statically "
         "checkable out-of-range; adjacent-slot, analysis-"
         "range and raw_pt prohibitions are complementary",
         {"C": [50, 80, 81, 170]}),
    16: ("vertical stem pair formation definition; "
         "same-line pair exclusions are complementary, "
         "projection/boundary duties different actions",
         {"C": [101, 108, 109, 114]}),
    17: ("HorizontalBar.Middle selection definition; tie "
         "handling by TH067 is complementary",
         {"C": [121]}),
    18: ("single-section contour may be unable to form a "
         "pair (inability example); section/whole duties "
         "different actions", {}),
    19: ("midpoint exact evaluation can represent an open "
         "interval (mathematical statement); continuity/"
         "order duties different actions", {}),
    20: ("all-off-curve contour may be unable to form a "
         "pair (example); section/whole duties different "
         "actions", {}),
    21: ("same-axis chain interpolation permitted; order/"
         "verification duties different actions", {}),
    22: ("same-name-as-function declaration is TH011; "
         "duplicate-Unicode duty shares only declaration/"
         "glyph words, different action", {}),
    23: ("sibling tape redeclaration with non-shared "
         "slots; slot/ sharing/identity/glyph prohibitions "
         "different actions (non-sharing is the stated "
         "condition, not a conflict)", {}),
    24: ("empty blocks permitted; tape-declaration, "
         "shadowing and geometry-placement bans are scope-"
         "disjoint", {"S": [44, 173, 350, 372]}),
    25: ("v40 smoothing can be maintained (note); tie "
         "prohibition different action", {}),
    27: ("GlyphMember syntactic acceptance; tie "
         "prohibition different action", {}),
    28: ("ComputeMember syntactic acceptance for semantic "
         "diagnosis; composite contour-access ban "
         "different action", {}),
    30: ("subtable order changeable only when coverages "
         "are disjoint; enumerated-choices-only is "
         "complementary, LookupList order is scope-"
         "disjoint (different level), rest different "
         "actions", {"C": [223], "S": [225, 226]}),
    31: ("loca format selectable when semantics "
         "identical; enumerated-choices-only is "
         "complementary, tie/TH-priority duties different "
         "actions", {"C": [223]}),
    34: ("tokens block may reference earlier Tokens.ident "
         "only; reference-cancellation ban is a different "
         "reference action", {}),
    38: ("glyph-name length over 63 bytes is TH043; tie/"
         "TH-priority duties different actions", {}),
    39: ("composite glyph instructions can be saved via "
         "WE_HAVE_INSTRUCTIONS; contour-access ban "
         "different action", {}),
    40: ("constraint conflict makes diagnosis "
         "unfixable from DoF (inability rationale); "
         "ambiguous-extraction TH067 is complementary, "
         "確定/一意 duties different actions",
         {"C": [510]}),
    41: ("non-simultaneously-active function chains may "
         "share frame slots; candidate-edge sharing and "
         "TH-priority duties different actions", {}),
    45: ("composite offset/bbox/flag encoding definition; "
         "tape-type and broken-font prohibitions different "
         "actions", {}),
    46: ("pure computation legal in composite glyphs; "
         "implicit contour-access ban is complementary",
         {"C": [376]}),
    47: ("stab operating recommendation note; reference-"
         "cancellation ban different action", {}),
    48: ("select=All completion cannot be guaranteed "
         "(TH238 rationale); emitting TH238 on estimated "
         "excess is complementary, generation duties "
         "different actions", {"C": [405, 406, 407]}),
    49: ("round23: DSIG whose signature count cannot be "
         "determined to be 0 is TH070 (inability reading, "
         "diagnostic duty); determined-vertex re-"
         "extraction ban 137, determined-type mismatch "
         "diagnosis 461, output-font validation before "
         "finalizing 493 and statically-determined "
         "resource-excess diagnosis 506 share only 確定, "
         "different actions/objects", {}),
    52: ("target glyph specifiable by gid/name/unicode, "
         "singly or combined; tape-type specification ban "
         "different action", {}),
    54: ("compiler7: keep-append retained prep/glyph FDEF "
         "proven ID overlapping the new function range, or "
         "unprovable ID while new functions exist, is "
         "TH073; duties share only 確定/場合+グリフ "
         "(extraction determinism, kerning/duplicate-"
         "unicode diagnostics, zero-contour payload "
         "TH069, type-check scope, output verification, "
         "static resource diagnosis), different actions",
         {}),
    55: ("compiler7: causes not removable by glyph "
         "removal mixed in means no partial removal, "
         "TH073; duties share only 場合+グリフ "
         "(kerning/duplicate-unicode diagnostics, "
         "zero-contour payload TH069), different actions",
         {}),
    56: ("only legal pure-computation instructions may be "
         "added to composite glyphs; geometry/access bans "
         "are complementary, placement and zero-contour "
         "bans scope-disjoint",
         {"C": [376, 382, 383], "S": [304, 486]}),
    57: ("Modify fpgm=replace example is TH073 unless "
         "reference proof exists; case/glyph diagnostic "
         "duties different actions", {}),
    60: ("compiler23: WS[]-free raw asm proven to write no "
         "Storage slot; the recursion ban (358, own "
         "Storage slots destroyed, shared Storage/スロット) "
         "is a different action and is not waived", {}),
    66: ("compiler10/12: direct-API type-check limitation "
         "list (see round-10 weak-generic group 63); the "
         "non-claim of exhaustiveness repeals no specific "
         "duty, and duties share only surface words "
         "(単位/上記/確定/場合/範囲/以上: unit arithmetic "
         "table, bit-unit shift, geometry candidate "
         "formation, runtime slot guard, extraction "
         "determinism, output verification, static "
         "resource diagnosis, compiler12 additions "
         "Unicode-escape range TH001, slanted-edge "
         "constituent range, contour-index constant/type/"
         "range TH044/TH104/TH108), different actions", {}),
    67: ("existing CALL unknown MayLeakAsm stopped at "
         "TH073; verification/helper/Standalone/offset "
         "duties different actions", {}),
    69: ("BMP ascending declaration recommended for large "
         "fonts; source duties different actions", {}),
}


def adjudicate(name, pairs, table, total, key):
    by_group = collections.defaultdict(list)
    for a, b, _t in pairs:
        by_group[key(a, b)].append(b if key(a, b) == a else a)
    ok = sorted(by_group) == sorted(table)
    cats = collections.Counter()
    for g, others in by_group.items():
        if g not in table:
            continue
        _why, exc = table[g]
        named = [x for v in exc.values() for x in v]
        if len(named) != len(set(named)) \
                or not set(named) <= set(others):
            ok = False
        for cat, lst in exc.items():
            cats[cat] += len(lst)
        cats["D"] += len(others) - len(named)
    check(f"{name}: every pair adjudicated exactly once "
          f"({total} pairs, {len(table)} groups)",
          ok and sum(cats.values()) == total,
          f"cats={dict(cats)}")
    return cats


main_cats = adjudicate("main overflow subset", msub,
                       MAIN_ADJ, 479, lambda a, b: b)
amb_cats = adjudicate("amb overflow subset", asub,
                      AMB_ADJ, 173, lambda a, b: a)
check("adjudication categories snapshot main/amb",
      main_cats == {"C": 96, "S": 8, "D": 375}
      and amb_cats == {"C": 19, "S": 8, "D": 146},
      f"{dict(main_cats)} {dict(amb_cats)}")

# --- synthetic df migration: subset boundary is df-dependent ---
def synth_clause(mod, obj, surf):
    return dict(modality=mod, mention=False, historical=False,
                th_emit=[], th_mention=[], obj_tokens=set(obj),
                surface_tokens=set(surf), segment="",
                subject_mask=0, primary_subject=0,
                cond_mask=0, cond_nums=[], has_cond=False,
                sec_idx=0, line=1, actor=0, excerpt="")


def synth_amb(kind, obj, surf):
    return dict(amb_name=kind, historical=False, th_emit=[],
                th_mention=[], obj_tokens=set(obj),
                surface_tokens=set(surf), segment="",
                subject_mask=0, primary_subject=0,
                cond_mask=0, cond_nums=[], has_cond=False,
                sec_idx=0, line=1, actor=0, excerpt="")


# Surface token df = 1 (mustNot) + pads.  df 5: weak-surface;
# df 8: overflow signal subset (band); df 9: subset by the
# compiler21 adjband signal (df 9..38 adjudicated band);
# df 39: overflow residual (counted, not in subset; the
# token is neither adjudicated word).  Lines differ so the
# line signal cannot fire.
for pad, want in ((4, "weak-surface"), (7, "subset"),
                  (8, "subset"), (38, "residual")):
    cls_s = [synth_clause("mustNot", set(), {"J:帯"})] + [
        synth_clause("must", set(), {"J:帯"})
        for _ in range(pad)]
    cls_s[0]["line"] = 2
    # Round 12: different sections too, so the section
    # signal cannot fire; compiler21 moved the residual
    # boundary to df 38 -> 39 (adjband), demonstrated by
    # the df 39 case.
    cls_s[0]["sec_idx"] = 1
    an_s = ex.codeless_analysis(cls_s)
    aa_s = ex.ambiguous_analysis(
        cls_s, [synth_amb("ambPermit", set(), {"J:帯"})], an_s)
    got = ("weak-surface"
           if (0, 0) in {(a, b) for a, b, _t
                         in aa_s["weak_surface_pairs"]}
           else "subset"
           if (0, 0) in {(a, b) for a, b, _t
                         in aa_s["overflow_subset_pairs"]}
           else "residual"
           if aa_s["surface_overflow"] == 1 else "none")
    check(f"synthetic surface df pad={pad} (df={pad + 1}): "
          f"pair in {want}",
          got == want, f"got={got}")

# --- main header disclosure + generator/sync checks ------------
head = main[:56000]  # widened compiler57, compiler77, compiler80 (header grew; widened compiler84, not-a-proof phrase at 46064; widened compiler86; widened compiler89, not-a-proof phrase at 48879); widened compiler93, not-a-proof phrase at 52761
check("main header: round11 subset/residual + regenerate "
      "at integration, not a proof",
      "Round 11 (K08)" in head
      and "surfaceOverflowSubsetCandidatePairs" in head
      and "ambSurfaceOverflowSubsetCandidatePairs" in head
      and "UNADJUDICATED residual" in head
      and "must be regenerated" in head
      and "NOT a proof of absence of contradiction" in head)
for script in ("extract_semantic71.py",
               "sync_generated_into_main.py"):
    o = subprocess.run([sys.executable, os.path.join(HERE, script),
                        "--check"], capture_output=True, text=True)
    check(f"{script} --check PASS", o.returncode == 0,
          (o.stdout.strip().splitlines() or [""])[-1][:160])

print(f"RESULT: {count - len(fails)}/{count} PASS, "
      f"{len(fails)} FAIL (FAIL = unadjudicated/stale, not "
      "absorbed; round11 subset 479/173 adjudicated, "
      "same-section 137/58 in round12, former residual "
      "1685/932 adjudicated in compiler12-20 and folded "
      "into the generator in compiler21 (header residual "
      "0/0); absence of contradiction unproven; "
      "no GA/freeze declaration)")
sys.exit(1 if fails else 0)
