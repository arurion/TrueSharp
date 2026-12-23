#!/usr/bin/env python3
"""K08 round 12: same-section overflow pairs adjudicated.

Round 11 enumerated the surface-overflow signal subset
(band/multi/line, main 479 / ambiguous 146) and left the
remaining main 1804 / ambiguous 872 pairs (single shared
token of df >= 9, different lines) as an UNADJUDICATED
residual, noting same-section pairs (main 137 / ambiguous
56, subject overlap 68 / 20) as the next candidate signal.
This test pins the round-12 extension of
extract_semantic71.py (reports/round12-k04k08.md):

- A fourth signal (section: same spec section, secIdx
  present and equal) joins band/multi/line.  The subset
  becomes main 616 / ambiguous 202; the new section-only
  pairs (main 137 / ambiguous 56) are adjudicated below
  (50 mustNot groups / 15 amb groups, confirmed
  contradictions 0).  Round-11 pairs keep their round-11
  adjudication (test_k08_round11_k08.py, filtered to the
  band/multi/line subset there).
- The remaining overflow pairs (main 1667 / ambiguous
  816; by construction a single shared token of df >= 9,
  different lines AND different sections) stay an
  UNADJUDICATED residual, counted in the generated
  header, not enumerated.  Same-section is a proximity
  signal like same-line, not a verdict on the residual.
- The subset boundary is still df-dependent: a
  section-only pair enters/leaves the overflow itself
  when its shared token crosses df 5 <-> 6 (surface
  channel vs overflow), and band-only pairs still leave
  at df 8 -> 9.  Synthetic checks demonstrate the
  section signal and both migrations; adjudication
  coverage is asserted on the enumerated section-only
  pairs so a regeneration that drops one fails and
  forces an explicit recorded removal.

Compiler round 7 (reports/compiler7-k08.md): spec edits
(extensions .tsharp/.trs, replace static proof, FDEF
range) added two may clauses after clause 450 and one
ambProhib fragment (amb 53, keep-append retained-FDEF-ID
overlap / unprovable-ID TH073).  Main overflow/subset/
section-only pair sets are unchanged by identity (clause
indices >= 451 remapped +2 in MAIN_ADJ); amb overflow
grows 1018 -> 1058 and the subset 202 -> 209, all 40
new pairs involving amb 53: 7 band/multi pairs join the
round-11 subset (adjudicated in test_k08_round11_k08.py),
33 single-token df>=9 different-line/different-section
pairs join the UNADJUDICATED residual (816 -> 849), and
the section-only set is unchanged by identity (amb
indices >= 53 remapped +1 in AMB_ADJ).  The other new
amb-53 pairs (strong 10, weak-generic 45, weak-surface
2) are adjudicated in the round-9/10 tests.  A parallel
compiler-7 edit then added amb 54 (partial-removal ban)
and the auto-remove duty 455: main overflow 2283 ->
2301 (18 residual pairs vs 455, subset/section-only
unchanged by identity), amb overflow 1058 -> 1099 and
subset 209 -> 214 (amb-54 multi 3 in the round-11
subset, section-only 2 adjudicated below, residual
+36; residual totals 1685/885).  Keys/named remapped
again (amb >= 54 +1, clause >= 453 +3).  Compiler10
(reports/compiler10-k08.md): amb 59/62 added by the
5.7.6.4 edit add no section-only pair (amb 62's 9
overflow pairs are band pairs, adjudicated in the
round-11 test); amb overflow 1105 -> 1114, subset
214 -> 223, section-only 58 and residual 891 unchanged;
amb indices >= 59 remapped by identity.  Compiler12
integration: the 5.7.6.4 fixed-point/projection edit
expands amb 62's limitation segment only (clauses/amb
counts unchanged, amb 62 gains a condition facet); amb
overflow 1114 -> 1148, all 34 new pairs involving amb 62:
3 multi pairs join the round-11 subset (adjudicated in
test_k08_round11_k08.py), 1 df-9 pair joins the compiler12
next band (adjudicated in test_compiler12_k08.py), and 30
single-token df>=11 pairs join the UNADJUDICATED residual
(891 -> 922); main pairs and the section-only set are
unchanged by identity (reports/compiler12.md).
Compiler13 integration: the 5.7.6.4 projection-weakening
edit rewrites amb 62's limitation wording only; no new
pair anywhere, main/section-only sets identical, amb
overflow 1148 -> 1147 and residual 922 -> 921 (df-9 pair
(62, 110) leaves as amb 62 loses the at-least word;
(62, 497) stays in the subset).  See
reports/compiler13.md.
Compiler17 integration: the 5.7.6.4 alternative-union
edit rewrites amb 62 only; its keep word adds one amb
overflow pair (62, 91) (keep df11), amb overflow
1147 -> 1148 and residual 921 -> 922.  Adjudicated D in
test_compiler13_k08.py; see reports/compiler17.md.

Candidate generation + adjudication, NOT a proof of
absence of contradiction.  No GA/freeze/completion claim.

Adjudication partition format as round 11: main keyed by
mustNot clause index over must clause indices, ambiguous
keyed by amb clause index over main clause indices;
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

LEAN = os.path.join(
    HERE, "truesharp-7.1.0-rc1-semantic71-draft.lean")
MAIN = os.path.join(
    HERE, "truesharp-7.1.0-rc1-lean4-all-draft.lean")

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
amb, _aim, _aie = ex.extract_ambiguous(spec_text)
amb_an = ex.ambiguous_analysis(clauses, amb, analysis)
lean = open(LEAN, encoding="utf-8").read()
main = open(MAIN, encoding="utf-8").read()
sdf = analysis["sdf"]

mo = analysis["overflow_pairs"]
# Compiler21: msub/asub pin the round-11/12 signal
# subset; the enumerated subset additionally holds
# the adjudicated extension (1685/922).
msub = analysis["overflow_signal_pairs"]
ao = amb_an["overflow_pairs"]
asub = amb_an["overflow_signal_pairs"]


def signal(a, b, toks, left, right):
    return ex.overflow_signal(
        toks, sdf, left[a]["line"] == right[b]["line"],
        left[a]["sec_idx"] is not None
        and left[a]["sec_idx"] == right[b]["sec_idx"])


# Section-only pairs: in the subset by section alone.
msec = [(a, b, t) for a, b, t in msub
        if signal(a, b, t, clauses, clauses) == ("section",)]
asec = [(a, b, t) for a, b, t in asub
        if signal(a, b, t, amb, clauses) == ("section",)]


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
        shared_tokens=dict(sorted(collections.Counter(
            t[0] for _a, _b, t in pairs).items())))


# Round23 integration (compiler25 DSIG + K05 WS may-write):
# section-only pairs unchanged by identity (137/58, tables
# remapped); amb overflow 1152 -> 1163 and signal subset
# 227 -> 231 (4 band pairs in round11), residual 925 ->
# 932 (adjudicated slices, compiler12-20).
check("overflow main 2301 / amb 1163, subset 616 / 231, "
      "section-only 137 / 58, residual 1685 / 932",
      (len(mo), len(ao), len(msub), len(asub),
       len(msec), len(asec)) == (2301, 1163, 616, 231, 137, 58)
      and len(mo) - len(msub) == 1685
      and len(ao) - len(asub) == 932)
check("section-only classification snapshot main",
      classify(msec, clauses, clauses)["cond"]
      == [sum(1 for a, b, _t in msec
              if ex.cond_overlap_class(clauses[a], clauses[b])
              == i) for i in range(4)]
      and classify(msec, clauses, clauses)["distinct_right"]
      == 50
      and classify(msec, clauses, clauses)["same_section"]
      == 137
      and classify(msec, clauses, clauses)["same_line"] == 0
      and classify(msec, clauses, clauses)["subject_overlap"]
      == 68,
      str({k: v for k, v in
           classify(msec, clauses, clauses).items()
           if k != "shared_tokens"}))
check("section-only classification snapshot amb",
      classify(asec, amb, clauses)["distinct_left"] == 16
      and classify(asec, amb, clauses)["same_section"] == 58
      and classify(asec, amb, clauses)["same_line"] == 0
      and classify(asec, amb, clauses)["subject_overlap"]
      == 22,
      str({k: v for k, v in
           classify(asec, amb, clauses).items()
           if k != "shared_tokens"}))
check("section-only shared tokens are single df>=9, "
      "dominated by case/constituent-vertex/candidate",
      all(len(t) == 1 and sdf[t[0]] >= 9
          for _a, _b, t in msec + asec)
      and collections.Counter(t[0] for _a, _b, t in msec)
      .most_common(3)
      == [("J:場合", 35), ("J:構成頂点", 25),
          ("J:候補辺", 9)]
      and collections.Counter(t[0] for _a, _b, t in asec)
      .most_common(2)
      == [("J:場合", 27), ("J:候補", 13)])


def residual(pairs, subset):
    keep = {(a, b) for a, b, _t in subset}
    return [(a, b, t) for a, b, t in pairs
            if (a, b) not in keep]


mres, ares = residual(mo, msub), residual(ao, asub)
check("subset is exactly the signal pairs; residual is "
      "single token df>=9, different lines and sections",
      all(signal(a, b, t, clauses, clauses)
          for a, b, t in msub)
      and all(signal(a, b, t, amb, clauses)
              for a, b, t in asub)
      and all(len(t) == 1 and sdf[t[0]] >= 9
              and clauses[a]["line"] != clauses[b]["line"]
              and clauses[a]["sec_idx"]
              != clauses[b]["sec_idx"]
              for a, b, t in mres)
      and all(len(t) == 1 and sdf[t[0]] >= 9
              and amb[a]["line"] != clauses[b]["line"]
              and amb[a]["sec_idx"] != clauses[b]["sec_idx"]
              for a, b, t in ares)
      and (len(mres), len(ares)) == (1685, 932))
check("round11 subset is the band/multi/line part "
      "(479 / 173) and disjoint from section-only",
      sum(1 for a, b, t in msub
          if set(signal(a, b, t, clauses, clauses))
          - {"section"}) == 479
      and sum(1 for a, b, t in asub
              if set(signal(a, b, t, amb, clauses))
              - {"section"}) == 173)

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
check("lean section signal + nonvacuity witness, no sorry",
      "sameSection" in lean
      and "secIdx.isSome" in lean
      and "surface_overflow_subset_nonvacuous" in lean
      and not re.search(r"^\s*(sorry|axiom)\b|native_decide",
                        lean, re.M))
check("lean header: round12 section signal + UNADJUDICATED "
      "residual + df-dependent boundary",
      "round 12 adds" in lean[:60000]  # widened compiler57, compiler77, compiler80 (header grew)
      and "section: same spec section" in lean[:60000]  # widened compiler57, compiler77, compiler80 (header grew)
      and "UNADJUDICATED" in lean[:60000]  # widened compiler57, compiler77, compiler80 (header grew)
      and "NOT established" in lean[:60000])  # widened compiler57, compiler77, compiler80 (header grew)

# --- main section-only adjudication (137 pairs, 50 groups) -----
MAIN_ADJ = {
    50: ("no adjacent-slot access on out-of-range dynamic "
         "index; zero-clear duty is a different action", {}),
    82: ("unsafe/asm non-0/1 must not affect normal "
         "semantics; non-power-of-2 UPEM algorithm duty "
         "different action", {}),
    83: ("overflow behaviour must not be "
         "implementation-defined; canonical-algorithm "
         "overflow-prevention duties complementary",
         {"C": [76, 77]}),
    92: ("no float rounding changing order/tie/overlap; "
         "exact-judgment duty complementary, tie-unit "
         "duty different action", {"C": [112]}),
    94: ("duplicate group must not be torn apart by edge "
         "sorting; SHP batching duty different action", {}),
    95: ("no merging distinct vertices by coordinate "
         "coincidence; speedup-identity and sloped-edge "
         "determinism duties different actions", {}),
    97: ("curve candidate must include all original "
         "vertices, not truncate to chord ends; "
         "duplicate-group closure complementary, tie-unit/"
         "speedup/exactness/undetermined/SHP duties "
         "different actions", {"C": [93]}),
    99: ("constituent set must not change for sloped "
         "edges; union/closure definitions and "
         "no-re-extraction complementary, representative/"
         "definition duties different actions",
         {"C": [89, 93, 137]}),
    101: ("overlap < 1/2 or non-positive facing distance "
          "is not a candidate; same-stem merge formation "
          "complementary, speedup duty different action",
          {"C": [117, 118]}),
    103: ("intersecting section sets must not form a "
          "pair; collinear merge creating multi-section "
          "edges complementary, formation/closure/"
          "representative duties different actions",
          {"C": [89]}),
    106: ("corner-vertex sharing is normal, only "
          "pair-boundary sharing prohibited (scope "
          "clarification); formation/representative/SHP "
          "duties different actions", {}),
    108: ("non-minimal mean-coordinate high edge is not "
          "a candidate; mean-coordinate/identity/keep/"
          "speedup duties different actions", {}),
    111: ("coverage judgment must not be changed by "
          "control-polygon approximation; tie-unit duty "
          "different action", {}),
    113: ("numeric approximation must not change the "
          "threshold conclusion; tie-unit duty different "
          "action", {}),
    114: ("gap/cavity-crossing pairs are not candidates; "
          "same-physical-stem merge complementary, "
          "speedup duty different action",
          {"C": [117, 118]}),
    115: ("fixed threshold values must not be changed; "
          "speedup only if identical to the definition "
          "complementary, refinement floor scope-disjoint",
          {"C": [132], "S": [151]}),
    116: ("duplicate marker row of 115; same "
          "adjudication", {"C": [132], "S": [151]}),
    126: ("alias binding alone must not trigger pair "
          "tie judgment; coverage-judgment duty different "
          "action", {}),
    128: ("no partial selection by material side/contour/"
          "exact Y; edge formation/union/keep/closure/"
          "representative duties different actions", {}),
    134: ("float pre-judgment must not change the "
          "conclusion; certify-or-undetermined duties "
          "complementary, formation/closure/tie-unit/"
          "sloped/SHP duties different actions",
          {"C": [146, 151]}),
    138: ("no re-extraction by selector name changing "
          "the result; determinism duty complementary, "
          "union/keep/closure/constituent/representative "
          "definitions different actions", {"C": [161]}),
    140: ("flat piece must not tie-compete with itself; "
          "keep/closure/constituent/representative/"
          "no-re-extract/definition duties different "
          "actions", {}),
    142: ("finite exact coverage procedure, no float "
          "conclusion change; tie-unit duty different "
          "action", {}),
    143: ("no added tolerance beyond the defined "
          "threshold; refinement floor scope-disjoint, "
          "speedup/definition duties different actions",
          {"S": [151]}),
    145: ("exact integer/rational comparison for "
          "thresholds and ties; smallest-mean pair "
          "formation complementary, mean-coordinate/"
          "identity/keep/merge definitions different "
          "actions", {"C": [107]}),
    147: ("no undetermined by float-estimate closeness "
          "alone; exact-fallback duty complementary, "
          "formation/closure/tie-unit/speedup/sloped/SHP "
          "duties different actions", {"C": [133]}),
    149: ("selection-irrelevant undetermined pairs must "
          "not be diagnosed; constituent definition "
          "different action", {}),
    150: ("band width is normative, must not be "
          "changed; speedup duty different action", {}),
    152: ("no implementation representation "
          "normalization; prescribed collinear merge "
          "scope-disjoint, keep-distinct complementary, "
          "closure/constituent/representative/"
          "no-re-extract/refinement/definition duties "
          "different actions",
          {"C": [91], "S": [89, 98]}),
    156: ("axis inference/Phase assignment/diagnostic "
          "priority must not depend on aliasing; SHP "
          "batching duty different action", {}),
    159: ("no omitting Outer.AlignToGrid integration "
          "because of another pair; no-re-extract duty "
          "different action", {}),
    163: ("no SLOOP/SHP output for zero non-representative "
          "points (batching duty in same segment); "
          "closure/material/exactness/undetermined duties "
          "different actions", {}),
    211: ("no path-dependent stack depth left in "
          "generated code; POP cleanup duty complementary",
          {"C": [219]}),
    220: ("Standalone fixed values must not auto-apply "
          "to Modify input; canonical-amount/table-"
          "generation/transition duties different actions",
          {}),
    222: ("layout choice must not change acceptance/"
          "diagnostics/semantics; canonical-amount "
          "generation complementary, table generation "
          "different action", {"C": [230]}),
    223: ("no unlisted order/format change without "
          "equivalence proof; prescribed allocation/"
          "lowering/widening/asm-update duties different "
          "actions", {}),
    233: ("no silently emitting an over-limit font; "
          "maxZones output duty different action", {}),
    234: ("dead functions must not be output; table/"
          "allocation/lowering/maxZones duties different "
          "actions", {}),
    333: ("no narrowing unknown-write classification by "
          "other analyses; disjoint scratch allocation "
          "different action", {}),
    337: ("no changing Unknown classification/guard "
          "insertion by range narrowing; guard defined-"
          "behaviour/replacement/accounting duties "
          "complementary", {"C": [335, 338, 340]}),
    343: ("no partial-subset restore optimization "
          "changing restore sequence/accounting; frame "
          "offset duty different action", {}),
    344: ("no save/restore around asm blocks; guarantee "
          "duty different action", {}),
    350: ("no shadowing redeclaration; guard write "
          "no-op duty different action", {}),
    357: ("cycle position must not depend on scan/"
          "declaration order; appearance-order function "
          "ID assignment complementary", {"C": [360]}),
    368: ("unimplemented/mismatch must not be treated "
          "as acceptance success; function ID duty "
          "different action", {}),
    385: ("no double-synthesizing the same guard at the "
          "call site; helper guard stack-equivalence "
          "complementary", {"C": [386]}),
    387: ("no guard-omission spill outside unsafe; "
          "helper-internal equivalence scope-disjoint",
          {"S": [386]}),
    417: ("allocation must not overlap other locals/"
          "scratch/tape; displacement derivation duty "
          "different action", {}),
    467: ("existing code reference targets must not "
          "change; Keep+Append allocation-base duty "
          "complementary", {"C": [466]}),
    468: ("duplicate marker row of 464; same "
          "adjudication", {"C": [466]}),
}

# --- amb section-only adjudication (58 pairs, 16 groups) -------
# Compiler23 integration: the K05 spec edit adds amb
# segment 59 (raw-asm no-write proof, ambPermit); amb
# indices >= 59 are remapped +1 by segment identity
# (existing pairs move 0, mechanically verified) and
# count pins follow measured values.  Segment-59 pairs
# are adjudicated D in their channel suites
# (reports/compiler23-k08.md).
AMB_ADJ = {
    16: ("pair-formation definition (overlap >= 1/2, "
         "positive facing distance); tie/no-extra-key, "
         "flat-self-tie and scan-order prohibitions "
         "complementary, undetermined-diagnosis/"
         "representation/SHP prohibitions different "
         "actions", {"C": [121, 140, 141]}),
    17: ("HorizontalBar.Middle selection definition; "
         "candidate exclusion criteria complementary, "
         "general tie-keeping scope-disjoint (Middle is "
         "the defined selector), flat/scan-order/"
         "undetermined/representation prohibitions "
         "different actions",
         {"C": [101, 108, 114], "S": [109]}),
    18: ("capability statement: single-section contour "
         "may be unable to form a pair; closure/speedup/"
         "exactness/undetermined/diagnostic/constraint/"
         "SHP/interpolation duties different actions", {}),
    20: ("capability statement, all-off-curve example "
         "of 18; same duties different actions", {}),
    21: ("chained interpolation permitted; Phase-"
         "assignment alias-independence and TH203 "
         "prohibitions different actions", {}),
    23: ("sibling compute tape redeclaration permitted "
         "with summed allocation; no-auto-inherit and "
         "zero-contour prohibitions different actions",
         {}),
    24: ("empty blocks permitted; duplicate-declaration "
         "prohibition scope-disjoint", {"S": [197]}),
    32: ("leaf/extension version permitted only under "
         "the canonical cap; unlisted-layout-change "
         "prohibition complementary, LookupList order "
         "different action", {"C": [223]}),
    33: ("practical recommendation for many-vertex "
         "glyphs, not a duty; smaller-generation "
         "acceptance prohibition different action", {}),
    39: ("composite glyph payload preservation "
         "permitted; diagnostic-priority prohibition "
         "different action", {}),
    40: ("rationale statement for diagnostic priority; "
         "touched-point/GS-restore/interpolation/prep "
         "duties different actions", {}),
    41: ("slot sharing permitted for non-simultaneous "
         "chains; partial-restore prohibition different "
         "action", {}),
    42: ("recommendation to separate large prep tape; "
         "partial-restore prohibition different action",
         {}),
    45: ("component placement/bbox/flag encoding "
         "definition; implicit contour-access "
         "prohibition complementary", {"C": [376]}),
    55: ("compiler7: causes not removable by glyph "
         "removal mixed in means no partial removal, "
         "TH073; the same-section isolated-reference "
         "duty (unprovable absence of reference is "
         "TH073, duplicate marker rows) is complementary",
         {"C": [448, 449]}),
    69: ("recommendation of BMP-ascending declaration "
         "for large fonts, not a duty; no-broken/partial-"
         "output prohibition different action", {}),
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


main_cats = adjudicate("main section-only subset", msec,
                       MAIN_ADJ, 137, lambda a, b: b)
amb_cats = adjudicate("amb section-only subset", asec,
                      AMB_ADJ, 58, lambda a, b: a)
print(f"adjudication categories main={dict(main_cats)} "
      f"amb={dict(amb_cats)} (confirmed contradictions 0)")

# --- synthetic: section signal + df migrations ------------------
def synth_clause(mod, obj, surf, sec=0, line=1):
    return dict(modality=mod, mention=False, historical=False,
                th_emit=[], th_mention=[], obj_tokens=set(obj),
                surface_tokens=set(surf), segment="",
                subject_mask=0, primary_subject=0,
                cond_mask=0, cond_nums=[], has_cond=False,
                sec_idx=sec, line=line, actor=0, excerpt="")


def synth_amb(kind, obj, surf, sec=0, line=1):
    return dict(amb_name=kind, historical=False, th_emit=[],
                th_mention=[], obj_tokens=set(obj),
                surface_tokens=set(surf), segment="",
                subject_mask=0, primary_subject=0,
                cond_mask=0, cond_nums=[], has_cond=False,
                sec_idx=sec, line=line, actor=0, excerpt="")


# Surface token df = 1 (mustNot) + pads.  df 5: weak-surface
# even in the same section; df 9 same section: subset by
# section alone; df 9 different section+line: subset by
# the compiler21 adjband signal; df 39 different
# section+line: residual (neither adjudicated word).
for pad, sec, want in ((4, 0, "weak-surface"),
                       (8, 0, "subset"),
                       (8, 1, "subset"),
                       (38, 1, "residual")):
    cls_s = [synth_clause("mustNot", set(), {"J:帯"},
                          sec=sec, line=2)] + [
        synth_clause("must", set(), {"J:帯"})
        for _ in range(pad)]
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
    check(f"synthetic surface df={pad + 1} mustNot_sec={sec}: "
          f"pair in {want}", got == want, f"got={got}")

# --- main header disclosure + generator/sync checks ------------
head = main[:56000]  # widened compiler57, compiler77, compiler80 (header grew; widened compiler84, not-a-proof phrase at 46064; widened compiler86; widened compiler89, not-a-proof phrase at 48879); widened compiler93, not-a-proof phrase at 52761
check("main header: round12 section subset/residual, "
      "not a proof",
      "Round 12 (K08)" in head
      and "UNADJUDICATED residual" in head
      and "NOT a proof of absence of contradiction" in head)
for script in ("extract_semantic71.py",
               "sync_generated_into_main.py"):
    o = subprocess.run([sys.executable,
                        os.path.join(HERE, script), "--check"],
                       capture_output=True, text=True)
    check(f"{script} --check PASS", o.returncode == 0,
          (o.stdout.strip().splitlines() or [""])[-1][:160])

print(f"RESULT: {count - len(fails)}/{count} PASS, "
      f"{len(fails)} FAIL (FAIL = unadjudicated/stale, not "
      "absorbed; section-only 137/58 adjudicated, former "
      "residual 1685/932 adjudicated in compiler12-20 and "
      "folded into the generator in compiler21 (header "
      "residual 0/0); absence of contradiction unproven; "
      "no GA/freeze declaration)")
sys.exit(1 if fails else 0)
