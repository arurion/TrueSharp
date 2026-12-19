#!/usr/bin/env python3
"""K08 compiler14: next band (df 13..14) overflow adjudication.

Continuation of compiler12/13 (reports/compiler12-k08.md,
reports/compiler13-k08.md, reports/compiler13.md).  The
round-11/12 signal subset (band df 6..8 / multi / same line /
same section) left an UNADJUDICATED residual of main 1685 /
ambiguous 922 pairs, each sharing a single surface token of
df >= 9 on different lines and in different sections.
Compiler12 adjudicated the df 9..10 slice at the test layer
(main 136 / amb 57) and compiler13 the df 11..12 slice
(main 101 / amb 54); this test re-checks both slices' counts
on the current spec, then adjudicates the next mechanical
slice: the residual pairs whose single shared token has
df 13 or 14, i.e. exactly the pairs a further band extension
to df <= 14 would enumerate.  Recalculated on the current
spec (SHA-256 34b1017c8cc5ba7cece6e4362a018ef173cc20b79050
e1269fcc1dcdb20fa72c, the compiler13 integration spec) this
slice is main 65 pairs in 17 mustNot groups and ambiguous
26 pairs in 3 amb groups, matching the compiler13-k08
forecast (65/26).  Confirmed contradictions in this slice: 0.

Scope limits, stated plainly:

- This is a test-layer adjudication only.  The generator
  (extract_semantic71.py, SURFACE_BAND_DF_MAX=8) and the
  generated Lean tables are NOT edited here; folding any
  band extension into the generator is integration work.
  The generated header therefore still counts the whole
  1685/922 residual as UNADJUDICATED, including the
  compiler12 df 9..10 slice (136/57), the compiler13
  df 11..12 slice (101/55) and this df 13..14 slice
  (65/26): test-layer adjudicated total 302/137, remaining
  unadjudicated residual main 1383 / amb 784 (single shared
  token df >= 15, different lines/sections).  The check
  below pins the header gap so it cannot drift silently.
- The df boundary dependence is not removed, it moves:
  df-14 pairs (main 27 / amb 17) leave this slice if their
  token gains one more clause, and df-13 pairs (main 38 /
  amb 9) would enter the compiler13 df 11..12 slice if
  their token loses one.  Coverage is asserted on the
  recomputed slice, so a spec edit moving a pair across
  either boundary fails here and forces an explicit
  recorded re-adjudication, as in rounds 11/12 and
  compiler12/13.
- Candidate generation + adjudication of this slice is NOT
  a proof of absence of obligation contradiction.  The
  remaining 1383/784 residual pairs, pairs sharing no
  surface token, bare obligations, and the ambiguous forms
  inside marked segments remain outside this adjudication,
  unchanged.  No GA/freeze/completion declaration.

Adjudication partition format as in round 11 / compiler12/13:
main keyed by mustNot clause index over must clause
indices, ambiguous keyed by amb index over main clause
indices; (rationale, {"C": [...], "S": [...]}) with C =
complementary, S = scope-disjoint, remaining clauses
D = different action (shared surface token only).  The
rationale must cover the D rest.  Condition classes are
counted as classification only; class 3 would not be a
proof of disjoint conditions and is not used as a ground
(this slice has one main class-2 pair, 330 x 390, sharing
only the numeral 32; adjudicated on the actions).
"""
import collections
import os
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
amb, _amb_marked, _amb_mention = ex.extract_ambiguous(
    spec_text)
amb_an = ex.ambiguous_analysis(clauses, amb, analysis)
sdf = analysis["sdf"]


def residual(pairs, subset):
    keep = {(a, b) for a, b, _t in subset}
    return [(a, b, t) for a, b, t in pairs
            if (a, b) not in keep]


# Compiler21 fold-in: this slice is now in the
# enumerated subset (adjband/adjword signal);
# "residual" below is the former residual
# (overflow minus the round-11/12 signal subset),
# so the adjudication tables are unchanged.
mres = residual(analysis["overflow_pairs"],
                analysis["overflow_signal_pairs"])
ares = residual(amb_an["overflow_pairs"],
                amb_an["overflow_signal_pairs"])


def band(pairs, lo, hi):
    """Residual pairs whose single shared token has
    df in [lo, hi] (the residual invariant already gives
    single token, df >= 9, different lines/sections)."""
    return [(a, b, t) for a, b, t in pairs
            if len(t) == 1 and lo <= sdf[t[0]] <= hi]


mprev, aprev = band(mres, 9, 10), band(ares, 9, 10)
mprev2, aprev2 = band(mres, 11, 12), band(ares, 11, 12)
mnext, anext = band(mres, 13, 14), band(ares, 13, 14)
mrest, arest = band(mres, 15, 10 ** 9), band(ares, 15, 10 ** 9)

# Round23 integration (compiler25 DSIG + K05 WS may-write):
# this band's pairs unchanged by identity (tables
# remapped); earlier/later amb slice counts and the
# former-residual total follow measured values
# (amb df9-10 61, df15-16 27, df19-25 10, case 566;
# total 932).
check("residual 1685/932 = df9-10 136/61 + df11-12 101/55 "
      "(compiler12/13 slices still present) + df13-14 65/26 "
      "+ remaining df>=15 1383/790",
      (len(mres), len(ares), len(mprev), len(aprev),
       len(mprev2), len(aprev2), len(mnext), len(anext),
       len(mrest), len(arest))
      == (1685, 932, 136, 61, 101, 55, 65, 26, 1383, 790))
check("df13-14 band is exactly the df 13/14 residual pairs; "
      "rest is single token df>=15, different line/section",
      all(len(t) == 1 and sdf[t[0]] in (13, 14)
          and clauses[a]["line"] != clauses[b]["line"]
          and clauses[a]["sec_idx"] != clauses[b]["sec_idx"]
          for a, b, t in mnext)
      and all(len(t) == 1 and sdf[t[0]] in (13, 14)
              and amb[a]["line"] != clauses[b]["line"]
              and amb[a]["sec_idx"] != clauses[b]["sec_idx"]
              for a, b, t in anext)
      and all(len(t) == 1 and sdf[t[0]] >= 15
              for _a, _b, t in mrest + arest))
check("df13-14 band disjoint from signal subset and from "
      "df9-10 and df11-12 bands",
      not ({(a, b) for a, b, _t in mnext}
           & {(a, b) for a, b, _t
              in analysis["overflow_signal_pairs"]})
      and not ({(a, b) for a, b, _t in anext}
               & {(a, b) for a, b, _t
                  in amb_an["overflow_signal_pairs"]})
      and not ({(a, b) for a, b, _t in mnext}
               & {(a, b) for a, b, _t in mprev + mprev2})
      and not ({(a, b) for a, b, _t in anext}
               & {(a, b) for a, b, _t in aprev + aprev2}))
check("df split main 38/27, amb 9/17 (df13/df14 boundary "
      "dependence counts)",
      (sum(sdf[t[0]] == 13 for _a, _b, t in mnext),
       sum(sdf[t[0]] == 14 for _a, _b, t in mnext),
       sum(sdf[t[0]] == 13 for _a, _b, t in anext),
       sum(sdf[t[0]] == 14 for _a, _b, t in anext))
      == (38, 27, 9, 17))
check("df13-14 band tokens main/amb snapshot",
      collections.Counter(t[0] for _a, _b, t in mnext)
      == {"J:実装": 24, "J:関数": 16, "N:64": 14,
          "J:厳格": 10, "N:32": 1}
      and collections.Counter(t[0] for _a, _b, t in anext)
      == {"J:存在": 15, "J:実装": 9, "J:関数": 2})
check("df13-14 band groups main 17 mustNot / amb 3, "
      "cond classes main [26,38,1,0] amb [9,17,0,0]",
      len({b for _a, b, _t in mnext}) == 17
      and len({a for a, _b, _t in anext}) == 3
      and [sum(ex.cond_overlap_class(clauses[a], clauses[b])
               == k for a, b, _t in mnext)
           for k in range(4)] == [26, 38, 1, 0]
      and [sum(ex.cond_overlap_class(amb[a], clauses[b])
               == k for a, b, _t in anext)
           for k in range(4)] == [9, 17, 0, 0])
check("amb kinds and clause modalities df13-14 band",
      collections.Counter(amb[a]["amb_name"]
                          for a, _b, _t in anext)
      == {"ambProhib": 24, "ambPermit": 2}
      and collections.Counter(clauses[b]["modality"]
                              for _a, b, _t in anext)
      == {"must": 24, "mustNot": 2}
      and all(clauses[a]["modality"] == "must"
              and clauses[b]["modality"] == "mustNot"
              for a, b, _t in mnext))

# The generated Lean header still counts all three test-layer
# slices inside its residual; pin the known gap (integration
# folds any band extension into the generator, this test
# does not).
lean_head = open(LEAN, encoding="utf-8").read()[:9000]
check("lean header counts 1685/932 adjudicated "
      "extension, residual 0/0 (compiler21 fold-in)",
      "adjudicated extension 1685" in lean_head
      and "+ extension 932" in lean_head
      and "UNADJUDICATED residual" in lean_head
      and "compiler round 21 folds" in lean_head)

# --- main df13-14 adjudication (65 pairs, 17 groups) --------
MAIN_ADJ = {
    55: ("unprovable Safe access must not switch per "
         "implementation to diagnose-and-stop; virtual-"
         "anchor Zone0 initialization, non-power-of-two "
         "UPEM reference algorithm, finite refinement "
         "lower bound with undetermined handling (a "
         "coverage-band certification rule, no Safe-access "
         "choice granted) and 7.3 arithmetic-math "
         "conformance share only the implementation word, "
         "different actions", {}),
    68: ("scalar integer 0 must not be assigned directly "
         "to a unit variable, strict unit literal required; "
         "strict scope, bool condition type, exactly-once "
         "compound assignment, expression precedence, "
         "OpenType/cmap conformance, when-interval, for "
         "scope, argument evaluation order and exceptions "
         "target duties share only the strict word, "
         "different actions", {}),
    115: ("direction slope threshold and companion values "
          "are rc64 fixed, implementation must not change "
          "them; Zone0 initialization and UPEM reference "
          "algorithm duties, minimum_distance 64 subpx "
          "note and 64-bit FT_Long shift note (different "
          "64s), and 7.3 arithmetic conformance are "
          "different actions", {}),
    116: ("duplicate marker row of 115; same "
          "adjudication", {}),
    142: ("finite exact material procedure, float error "
          "must not change the conclusion; minimum_"
          "distance 64 subpx and 64-bit FT_Long shift "
          "notes share only the numeral 64, different "
          "actions", {}),
    143: ("1e-9 threshold is part of the definition, no "
          "extra implementation tolerance; Zone0 "
          "initialization and UPEM reference algorithm "
          "duties share only the implementation word, "
          "different actions", {}),
    150: ("band width 1e-10 is normative, implementation "
          "must not change it; Zone0 initialization, UPEM "
          "reference algorithm and 7.3 arithmetic "
          "conformance duties different actions (the "
          "finite refinement lower bound itself is clause "
          "151, not a pair in this slice)", {}),
    152: ("representation normalization must not be done "
          "arbitrarily by the implementation; same three "
          "implementation duties as 150, different "
          "actions", {}),
    180: ("strict block-scope/shadowing rules must not "
          "vary between implementations; minimum_distance "
          "64 and 64-bit FT_Long notes share only the "
          "numeral 64 (from rc64), different actions", {}),
    185: ("identifier case must not ground name-"
          "resolution classification; same two 64 notes "
          "as 180, different actions", {}),
    233: ("an implementation that can only generate over "
          "the canonical value is non-conforming and must "
          "not silently output an over-limit font; Zone0 "
          "initialization, UPEM reference algorithm, "
          "extraction speedup only on result match, "
          "coverage refinement lower bound with "
          "undetermined handling, and 7.3 arithmetic "
          "conformance define their own quantities and "
          "none permits silent over-limit output, "
          "different actions", {}),
    234: ("Dead functions must not be included in the "
          "output (source path, 5.2); reachable-function "
          "asm scan-control protection, return-on-all-"
          "paths (x2), static frame address, call-graph "
          "frame allocation and scalar parameter/return "
          "type duties define function handling and none "
          "requires emitting a Dead function, different "
          "actions", {}),
    318: ("MIRP/MDRP flags fixed to 0x00, minimum-"
          "distance expansion prohibited; unsupported "
          "Modify input diagnose-and-stop rows (duplicate "
          "pair) share only the numeral 64, different "
          "action", {}),
    330: ("promoted SHPIX 32-bit displacement must not "
          "be inline-pushed; dynamic shift guard for "
          "N>=32 (cond class 2, shared numeral 32 only) "
          "is a different guard/action", {}),
    333: ("unknown write treatment, S and diagnosis "
          "invariant even if other analysis narrows the "
          "range; Zone0 initialization duty shares only "
          "the implementation word, different action", {}),
    458: ("passed functions are all output targets, "
          "source-path Dead exclusion does not apply "
          "(direct Program API, 5.7.6.4; scope explicitly "
          "disjoint from 234 in the text, the two are "
          "both mustNot so not a main pair here); virtual-"
          "anchor placement, return-on-all-paths (x2), "
          "void implicit return, TwilightPoints "
          "allocation, scan-control protection, frame "
          "address/allocation and scalar type duties "
          "define function handling and none grants Dead "
          "exclusion for passed functions, different "
          "actions", {}),
    505: ("registry/body mismatch must not be left at "
          "freeze; minimum_distance 64 and 64-bit "
          "FT_Long notes share only the numeral 64 (from "
          "rc64), different actions", {}),
}

# --- amb df13-14 adjudication (26 pairs, 3 groups) ----------
# Compiler23 integration: the K05 spec edit adds amb
# segment 59 (raw-asm no-write proof, ambPermit); amb
# indices >= 59 are remapped +1 by segment identity
# (existing pairs move 0, mechanically verified) and
# count pins follow measured values.  Segment-59 pairs
# are adjudicated D in their channel suites
# (reports/compiler23-k08.md).
AMB_ADJ = {
    40: ("TH068-over-TH002 priority rationale, DoF "
         "diagnosis not confirmable while constraint "
         "conflict exists; existence duties (virtual "
         "anchor, diagnostic priority when no internal "
         "error exists, anchor constraint inspection, "
         "prep emission conditions x2, DAG bottom-up "
         "analysis, CLEAR-path stack, top-level selector "
         "ban, kerning glyph existence, reachable-asm "
         "scan-control, when first-match, TH203 "
         "over-constrained warning -- a displacement-"
         "conflict warning, not a DoF diagnosis "
         "confirmation --, ClearType/shadow emission, "
         "VM arithmetic emulation, Modify glyph "
         "resolution) share only the existence word and "
         "none confirms a DoF diagnosis under conflict, "
         "different actions", {}),
    41: ("independent function chains that cannot be "
         "simultaneously active may share FrameBase "
         "slots (serial prep/glyph execution rationale); "
         "Dead-function output ban (source path) and "
         "passed-functions-all-output ban on Dead "
         "exclusion (direct API) govern output inclusion, "
         "slot sharing neither emits a Dead function nor "
         "excludes a passed one, different actions", {}),
    68: ("pathological coverage near the undetermined "
         "band edge is outside the guarantee; extraction "
         "speedup only on result match is scope-disjoint "
         "by this explicit guarantee carve-out for "
         "band-edge pathological inputs (undetermined "
         "handling itself is fixed by clause 151, not a "
         "pair here), rest (Zone0 initialization, UPEM "
         "reference algorithm, unsupported-UPEM diagnose-"
         "and-stop x3 rows, bitop/lerp32 helper duties, "
         "7.3 arithmetic conformance) share only the "
         "implementation word, different actions",
         {"S": [132]}),
}


def adjudicate(pairs, table, key):
    """Return (ok, category counter).  ok iff the table
    groups are exactly the pair groups and every named
    C/S clause is in its group exactly once."""
    by_group = collections.defaultdict(list)
    for a, b, _t in pairs:
        g = key(a, b)
        by_group[g].append(b if g == a else a)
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
    return ok, cats


main_ok, main_cats = adjudicate(mnext, MAIN_ADJ,
                                lambda a, b: b)
amb_ok, amb_cats = adjudicate(anext, AMB_ADJ,
                              lambda a, b: a)
check("main df13-14 band: every pair adjudicated exactly "
      "once (65 pairs, 17 groups)",
      main_ok and sum(main_cats.values()) == 65,
      f"cats={dict(main_cats)}")
check("amb df13-14 band: every pair adjudicated exactly "
      "once (26 pairs, 3 groups)",
      amb_ok and sum(amb_cats.values()) == 26,
      f"cats={dict(amb_cats)}")
check("adjudication categories snapshot main/amb",
      main_cats == {"D": 65}
      and amb_cats == {"S": 1, "D": 25},
      f"{dict(main_cats)} {dict(amb_cats)}")

# Negative controls: the coverage check itself must reject
# a dropped pair, a named clause outside its group, and the
# df11-12 band adjudicated against this band's table, so a
# stale or band-confused table cannot pass by accident.
drop_ok, drop_cats = adjudicate(
    [(a, b, t) for a, b, t in mnext if b != 505],
    MAIN_ADJ, lambda a, b: b)
drop_ok = drop_ok and sum(drop_cats.values()) == 65
bad_table = dict(AMB_ADJ)
# round23 remap: old amb 65 -> 68
bad_table[68] = (AMB_ADJ[68][0], {"S": [132, 999999]})
bad_ok, _ = adjudicate(anext, bad_table, lambda a, b: a)
prev_ok, _ = adjudicate(mprev2, MAIN_ADJ, lambda a, b: b)
check("negative controls: dropped pair, out-of-group "
      "named clause, and df11-12 band against df13-14 "
      "table are rejected",
      not drop_ok and not bad_ok and not prev_ok)

print(f"RESULT: {count - len(fails)}/{count} PASS, "
      f"{len(fails)} FAIL (FAIL = unadjudicated/stale, not "
      "absorbed; df13-14 band main 65/amb 26 adjudicated, "
      "confirmed contradictions 0 in this slice; "
      "compiler21 folded all adjudicated slices into "
      "the generator (enumerated subset = whole "
      "overflow, header residual 0/0); absence of "
      "contradiction unproven; no GA/freeze declaration)")
sys.exit(1 if fails else 0)
