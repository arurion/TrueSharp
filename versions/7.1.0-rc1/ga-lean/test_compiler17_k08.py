#!/usr/bin/env python3
"""K08 compiler17: next band (df 19..25) overflow adjudication.

Continuation of compiler12/13/14/15/16
(reports/compiler12-k08.md, reports/compiler13-k08.md,
reports/compiler14-k08.md, reports/compiler15-k08.md,
reports/compiler16-k08.md).  The round-11/12 signal subset
(band df 6..8 / multi / same line / same section) left an
UNADJUDICATED residual of main 1685 / ambiguous 922 pairs,
each sharing a single surface token of df >= 9 on different
lines and in different sections.  Compiler12 adjudicated
the df 9..10 slice at the test layer (main 136 / amb 57),
compiler13 df 11..12 (101/55), compiler14 df 13..14
(65/26), compiler15 df 15..16 (76/22) and compiler16
df 17..18 (162/30); this test re-checks all five slices'
counts on the current spec, then adjudicates the next
mechanical slice: residual pairs whose single shared token
has df in 19..25, i.e. exactly the pairs a further band
extension to df <= 25 would enumerate.  Recalculated on
the current spec (SHA-256
34b1017c8cc5ba7cece6e4362a018ef173cc20b79050e1269fcc1dcdb2
0fa72c, unchanged since compiler13/14 integration) this
slice is main 130 pairs in 16 mustNot groups and ambiguous
7 pairs in 2 amb groups, matching the compiler16-k08
forecast (df19..20 27/1 plus df21..25 103/6).  In fact
only two tokens occur: slot (df 20, main 27 / amb 1) and
generation (df 25, main 103 / amb 6); no df 19 or 21..24
pair exists.  Confirmed contradictions in this slice: 0.

Scope limits, stated plainly:

- Test-layer adjudication only.  The generator
  (extract_semantic71.py, SURFACE_BAND_DF_MAX=8) and the
  generated Lean tables are NOT edited here; folding any
  band extension into the generator is integration work,
  deliberately not done cautiously-by-default: extension
  to df <= 25 would move main 670 / amb 196 test-layer
  pairs into the generated signal subset, whose pair-list
  `decide` proofs already needed maxHeartbeats 1600000 at
  the df <= 8 size, and would require regeneration,
  re-sync, pin updates in the round9..16 tests and
  GA-report hash follow-through.  The generated header
  therefore still counts the whole 1685/922 residual as
  UNADJUDICATED, including df 9..10 (136/57), df 11..12
  (101/55), df 13..14 (65/26), df 15..16 (76/22),
  df 17..18 (162/30) and this df 19..25 slice (130/7):
  test-layer adjudicated total 670/197, remaining
  unadjudicated residual main 1015 / amb 725 (single
  shared token df >= 26, different lines/sections).  The
  check below pins the header gap.
- The df boundary dependence is not removed, it moves:
  df-25 generation pairs (main 103 / amb 6) leave this
  slice if their token gains one more clause.  The lower
  edge is not tight: the smallest df present is 20 (slot,
  main 27 / amb 1), so losing one clause (df 19, currently
  empty) stays in this slice and only losing two would
  enter the compiler16 df 17..18 slice.  Coverage is
  asserted on the recomputed slice, so a spec edit moving
  a pair across either boundary fails here and forces an
  explicit recorded re-adjudication, as in rounds 11/12
  and compiler12/13/14/15/16.
- Candidate generation + adjudication of this slice is NOT
  a proof of absence of obligation contradiction.  The
  remaining 1015/725 residual pairs, pairs sharing no
  surface token, bare obligations, and the ambiguous forms
  inside marked segments remain outside this adjudication,
  unchanged.  No GA/freeze/completion declaration.

Adjudication partition format as in round 11 /
compiler12/13/14/15/16: main keyed by mustNot clause index
over must clause indices, ambiguous keyed by amb index over
main clause indices; (rationale, {"C": [...], "S": [...]})
with C = complementary, S = scope-disjoint, remaining
clauses D = different action (shared surface token only).
The rationale must cover the D rest.  Every pair in this
slice is D: no complementary or scope-disjoint pair was
found, because each must-side duty either generates a
different thing (identifier tokens, clamp sequence,
equivalent code, tables, bytecode phases) or allocates /
guards a different slot than the mustNot clause governs,
and none authorizes the banned action.  Condition classes
are counted as classification only (main [89,38,3,0],
amb [6,1,0,0]); the class-2 pairs (main 331x50,
476/477x417) were checked individually -- 331 pre-stores
a displacement in a compiler temporary slot and does not
permit adjacent-slot access on an out-of-range dynamic
index, and 476/477 (duplicate rows) document the host
writing time to the dedicated relocated host-time slot,
which the spec elsewhere requires not to be overlapped
with other uses, and do not permit overlapping the stab
reservation with other locals/scratch/tape -- and no
class is used as a ground.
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
mprev3, aprev3 = band(mres, 13, 14), band(ares, 13, 14)
mprev4, aprev4 = band(mres, 15, 16), band(ares, 15, 16)
mprev5, aprev5 = band(mres, 17, 18), band(ares, 17, 18)
mnext, anext = band(mres, 19, 25), band(ares, 19, 25)
mrest, arest = band(mres, 26, 10 ** 9), band(ares, 26, 10 ** 9)

# Round23 integration (compiler25 DSIG + K05 WS may-write):
# main band unchanged by identity; amb band 8 -> 10
# (61 x 50/358, shared スロット df20, adjudicated D
# below), former residual 925 -> 932, remaining 725 ->
# 723.  Tables remapped by identity.
check("residual 1685/932 = df9-10 136/61 + df11-12 101/55 "
      "+ df13-14 65/26 + df15-16 76/27 + df17-18 162/30 "
      "(compiler12/13/14/15/16 slices still present) "
      "+ df19-25 130/10 + remaining df>=26 1015/723",
      (len(mres), len(ares), len(mprev), len(aprev),
       len(mprev2), len(aprev2), len(mprev3), len(aprev3),
       len(mprev4), len(aprev4), len(mprev5), len(aprev5),
       len(mnext), len(anext), len(mrest), len(arest))
      == (1685, 932, 136, 61, 101, 55, 65, 26, 76, 27,
          162, 30, 130, 10, 1015, 723))
check("df19-25 band is exactly the df 19..25 residual "
      "pairs; rest is single token df>=26, different "
      "line/section",
      all(len(t) == 1 and 19 <= sdf[t[0]] <= 25
          and clauses[a]["line"] != clauses[b]["line"]
          and clauses[a]["sec_idx"] != clauses[b]["sec_idx"]
          for a, b, t in mnext)
      and all(len(t) == 1 and 19 <= sdf[t[0]] <= 25
              and amb[a]["line"] != clauses[b]["line"]
              and amb[a]["sec_idx"] != clauses[b]["sec_idx"]
              for a, b, t in anext)
      and all(len(t) == 1 and sdf[t[0]] >= 26
              for _a, _b, t in mrest + arest))
check("df19-25 band disjoint from signal subset and from "
      "df9-10, df11-12, df13-14, df15-16 and df17-18 bands",
      not ({(a, b) for a, b, _t in mnext}
           & {(a, b) for a, b, _t
              in analysis["overflow_signal_pairs"]})
      and not ({(a, b) for a, b, _t in anext}
               & {(a, b) for a, b, _t
                  in amb_an["overflow_signal_pairs"]})
      and not ({(a, b) for a, b, _t in mnext}
               & {(a, b) for a, b, _t
                  in mprev + mprev2 + mprev3 + mprev4
                  + mprev5})
      and not ({(a, b) for a, b, _t in anext}
               & {(a, b) for a, b, _t
                  in aprev + aprev2 + aprev3 + aprev4
                  + aprev5}))
check("df split main df20 27 / df25 103, amb df20 4 / "
      "df25 6, no df19 or df21-24 pair (boundary "
      "dependence counts)",
      (sum(sdf[t[0]] == 20 for _a, _b, t in mnext),
       sum(sdf[t[0]] == 25 for _a, _b, t in mnext),
       sum(sdf[t[0]] == 20 for _a, _b, t in anext),
       sum(sdf[t[0]] == 25 for _a, _b, t in anext),
       sum(sdf[t[0]] in (19, 21, 22, 23, 24)
           for _a, _b, t in mnext + anext))
      == (27, 103, 4, 6, 0))
check("df19-25 band tokens main/amb snapshot",
      collections.Counter(t[0] for _a, _b, t in mnext)
      == {"J:生成": 103, "K:スロット": 27}
      and collections.Counter(t[0] for _a, _b, t in anext)
      == {"J:生成": 6, "K:スロット": 4})
check("df19-25 band groups main 16 mustNot / amb 4, "
      "cond classes main [89,38,3,0] amb [7,3,0,0]",
      len({b for _a, b, _t in mnext}) == 16
      and len({a for a, _b, _t in anext}) == 4
      and [sum(ex.cond_overlap_class(clauses[a], clauses[b])
               == k for a, b, _t in mnext)
           for k in range(4)] == [89, 38, 3, 0]
      and [sum(ex.cond_overlap_class(amb[a], clauses[b])
               == k for a, b, _t in anext)
           for k in range(4)] == [7, 3, 0, 0])
check("amb kinds and clause modalities df19-25 band",
      collections.Counter(amb[a]["amb_name"]
                          for a, _b, _t in anext)
      == {"ambPermit": 4, "ambProhib": 6}
      and collections.Counter(clauses[b]["modality"]
                              for _a, b, _t in anext)
      == {"mustNot": 4, "must": 6}
      and all(clauses[a]["modality"] == "must"
              and clauses[b]["modality"] == "mustNot"
              for a, b, _t in mnext))

# The generated Lean header still counts all six test-layer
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

# --- main df19-25 adjudication (130 pairs, 16 groups) -----
# Shared tokens are only generation (df 25) and slot
# (df 20); D rationales name every member clause.
# Duplicate rows are noted as such.
MAIN_ADJ = {
    50: ("out-of-range dynamic index must not silently "
         "access an adjacent slot in ordinary code; scratch "
         "slots counted in locals (236), EdgeRef Shift "
         "temporary-slot single evaluation/store (309/310 "
         "duplicate rows), promoted SHPIX temporary-slot "
         "pre-store (331, class-2 checked: a compiler "
         "temporary, not an indexed access), shadow-slot "
         "assignment/counting (332), function-frame static "
         "slot address (346) and the fixed 20-slot stab "
         "reservation (415) allocate or count their own "
         "slots and none permits adjacent-slot access, "
         "different actions", {}),
    82: ("non-0/1 values generated by unsafe/asm are out of "
         "guarantee and must not affect ordinary-code "
         "semantics; Safe clamp-sequence generation (51/52 "
         "duplicate rows, saturating the index), canonical "
         "generation bound (230), OpenType table generation "
         "(235), bytecode-generation phase order (302) and "
         "type-mismatch diagnosis before planning/generation "
         "(460) none generates a non-0/1 value or lets one "
         "affect ordinary semantics, different actions", {}),
    84: ("non-0/1 must not be generated in ordinary code; "
         "identifier tokens generated as Ident (23, lexical "
         "generation, not a value), clamp-sequence "
         "generation (51/52 duplicate rows), canonical "
         "bound (230), table generation (235), phase order "
         "(302), no-boilerplate BytecodeLen=0 for unhinted "
         "non-computing glyphs (303), Standalone 5.2 rules "
         "maintained (418) and pre-generation type diagnosis "
         "(460) none generates a non-0/1 ordinary value, "
         "different actions", {}),
    102: ("candidate edges generated from the same segment "
          "must not form a pair (one continuous boundary "
          "folded back, not opposing boundaries); identifier "
          "generation (23), clamp generation (51/52 "
          "duplicate rows), overflow-safe equivalent-code "
          "generation (76), canonical bound (230), table "
          "generation (235), phase order (302), no-"
          "boilerplate rule (303), Standalone rules (418), "
          "equivalent-code generation (437/438 duplicate "
          "rows), pre-generation type diagnosis (460) and "
          "Keep+Append allocation base (465) none pairs "
          "same-segment candidate edges, different actions",
          {}),
    211: ("path-dependent stack depth must not be left "
          "silently in generated code; identifier generation "
          "(23), clamp generation (51/52 duplicate rows), "
          "canonical bound (230), table generation (235), "
          "phase order (302), no-boilerplate rule (303), "
          "Standalone rules (418) and pre-generation type "
          "diagnosis (460) none leaves such a depth, "
          "different actions", {}),
    222: ("physical-placement choice must not change "
          "acceptance, resource-limit diagnostics or "
          "generated-code semantics; identifier generation "
          "(23), clamp generation (51/52 duplicate rows), "
          "phase order (302), no-boilerplate rule (303), "
          "Standalone rules (418) and pre-generation type "
          "diagnosis (460) none makes semantics placement-"
          "dependent, different actions", {}),
    227: ("global tape and glyph tape slots must not "
          "overlap; unknown-RS generation guard (335, read "
          "in range else 0), unknown-WS generation guard "
          "(336, write only to permitted set else no-op) "
          "guard accesses rather than allocate, and host "
          "time written to the dedicated relocated slot "
          "(476/477 duplicate rows) is a different slot "
          "that must itself not be overlapped with other "
          "uses; none overlaps global and glyph tape, "
          "different actions", {}),
    233: ("an implementation that can only generate above "
          "the canonical bound is non-conforming and must "
          "not silently output an over-limit font; "
          "identifier generation (23), clamp generation "
          "(51/52 duplicate rows), equivalent-code "
          "generation (76), phase order (302), pre-"
          "generation type diagnosis (460) and Keep+Append "
          "allocation base (465) none authorizes exceeding "
          "the bound or silent over-limit output, different "
          "actions", {}),
    330: ("promoted EdgeRef SHPIX 32-bit constant "
          "displacement must not be inline-pushed at each "
          "batch end (pre-store in a temporary slot "
          "instead); unknown-RS guard (335) and unknown-WS "
          "guard (336) guard runtime slot accesses and "
          "neither inline-pushes a displacement, different "
          "actions", {}),
    358: ("direct or indirect recursion is banned because "
          "it destroys its own Storage slots; scratch slots "
          "counted (236), EdgeRef Shift temporary slot "
          "(309/310 duplicate rows), SHPIX temporary slot "
          "(331), shadow-slot assignment (332), unknown-RS "
          "guard (335), unknown-WS guard (336), disjoint "
          "slot numbers for simultaneously live scratch "
          "(351, scratch non-interference, not a recursion "
          "permission), fixed 20-slot stab reservation "
          "(415) and relocated host-time slot documentation "
          "(476/477 duplicate rows) none permits recursion, "
          "different actions", {}),
    416: ("Continuous fields are generated by parallel RNG "
          "per vertex; the whole displacement field must "
          "not be retained in Storage; clamp generation "
          "(51/52 duplicate rows), table generation (235), "
          "phase order (302), equivalent-code generation "
          "(437/438 duplicate rows), pre-generation type "
          "diagnosis (460) and Keep+Append allocation base "
          "(465) none retains a displacement field, "
          "different actions", {}),
    417: ("stab reservation is fixed even if generated "
          "code uses fewer slots; it must not overlap the "
          "same glyph's other user locals/scratch/tape; "
          "clamp generation (51/52 duplicate rows), table "
          "generation (235), unknown-RS guard (335), "
          "pre-generation type diagnosis (460) and host "
          "time in the dedicated relocated slot (476/477 "
          "duplicate rows, class-2 checked: relocation "
          "documentation for a slot that must not be "
          "overlapped with other uses, not permission to "
          "overlap the stab reservation) none overlaps the "
          "reservation, different actions", {}),
    463: ("annotations are verification-only; planning/"
          "generation on the annotation-stripped copy must "
          "not change generated bytes by annotation "
          "presence; identifier generation (23), clamp "
          "generation (51/52 duplicate rows), equivalent-"
          "code generation (76), canonical bound (230), "
          "table generation (235), phase order (302), "
          "Standalone rules (418), equivalent-code "
          "generation (437/438 duplicate rows) and "
          "Keep+Append allocation base (465) none makes "
          "bytes annotation-dependent, different actions",
          {}),
    486: ("zero-contour glyphs: True# generation / direct "
          "Payload instructions are not saved and must not "
          "be counted (embedded existing instructions are "
          "counted); identifier generation (23), clamp "
          "generation (51/52 duplicate rows), equivalent-"
          "code generation (76), canonical bound (230), "
          "table generation (235), phase order (302), "
          "Standalone rules (418), equivalent-code "
          "generation (437/438 duplicate rows) and pre-"
          "generation type diagnosis (460) none saves or "
          "counts True# generation for a zero-contour "
          "glyph, different actions", {}),
    501: ("on a fatal error no output must be generated; "
          "identifier generation (23), clamp generation "
          "(51/52 duplicate rows), equivalent-code "
          "generation (76), canonical bound (230), phase "
          "order (302), Standalone rules (418), type-"
          "mismatch diagnosis before planning/generation "
          "(460, diagnosis timing only, not output "
          "permission) and Keep+Append allocation base "
          "(465) none authorizes output on a fatal error, "
          "different actions", {}),
    514: ("a broken font or partial output must not be "
          "generated (CFF/CFF2 outlines, TTC, WOFF/WOFF2 "
          "direct I/O, variable-font and colour/SVG glyph "
          "full support listed); identifier generation "
          "(23), clamp generation (51/52 duplicate rows), "
          "equivalent-code generation (76), phase order "
          "(302), equivalent-code generation (437/438 "
          "duplicate rows), pre-generation type diagnosis "
          "(460) and Keep+Append allocation base (465) "
          "none generates such output, different actions",
          {}),
}

# --- amb df19-25 adjudication (8 pairs, 3 groups) ----------
# Compiler23 integration: the K05 spec edit adds amb
# segment 59 (raw-asm no-write proof, ambPermit); amb
# indices >= 59 are remapped +1 by segment identity
# (existing pairs move 0, mechanically verified) and
# count pins follow measured values.  Segment-59 pairs
# are adjudicated D in their channel suites
# (reports/compiler23-k08.md).
AMB_ADJ = {
    23: ("sibling compute blocks may redeclare a same-name "
         "tape, slots non-shared with summed length and "
         "per-declaration zero-init; the recursion ban "
         "(358, own Storage slots destroyed) is not waived "
         "by that permission and the permission does not "
         "authorize recursion, different action", {}),
    48: ("TH238 StabAllInstructionCapRisk registration: "
         "select=All execution instruction count is "
         "proportional to vertex count P and O(1) generated "
         "code/Storage cannot guarantee completion; clamp "
         "generation (51/52 duplicate rows), canonical "
         "generation bound (230, a bound on generated "
         "quantities, not a completion guarantee for "
         "select=All execution), table generation (235), "
         "phase order (302) and pre-generation type "
         "diagnosis (461) none waives the cap risk or "
         "guarantees completion, different actions", {}),
    60: ("compiler23: WS[]-free raw asm proven to write no "
         "Storage slot; the dynamic-index adjacent-slot "
         "access ban (50, shared スロット) is a different "
         "action", {}),
    61: ("round23: WS[] raw whose stack effect and "
         "write-value type origin are provable is tracked "
         "as a typed may-write alternative (any slot, "
         "identity not assumed); the abstraction is a "
         "type-checker over-approximation, not codegen "
         "access, so it neither authorizes adjacent-slot "
         "access on out-of-range dynamic index (50) nor "
         "recursion destroying own Storage slots (358), "
         "different actions", {}),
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
check("main df19-25 band: every pair adjudicated exactly "
      "once (130 pairs, 16 groups)",
      main_ok and sum(main_cats.values()) == 130,
      f"cats={dict(main_cats)}")
check("amb df19-25 band: every pair adjudicated exactly "
      "once (10 pairs, 4 groups)",
      amb_ok and sum(amb_cats.values()) == 10,
      f"cats={dict(amb_cats)}")
check("adjudication categories snapshot main/amb",
      main_cats == {"D": 130}
      and amb_cats == {"D": 10},
      f"{dict(main_cats)} {dict(amb_cats)}")

# Negative controls: the coverage check itself must reject
# a dropped pair, a named clause outside its group, and the
# df17-18 band adjudicated against this band's table, so a
# stale or band-confused table cannot pass by accident.
drop_ok, drop_cats = adjudicate(
    [(a, b, t) for a, b, t in mnext if b != 514],
    MAIN_ADJ, lambda a, b: b)
drop_ok = drop_ok and sum(drop_cats.values()) == 130
bad_table = dict(AMB_ADJ)
bad_table[48] = (AMB_ADJ[48][0], {"C": [999999]})
bad_ok, _ = adjudicate(anext, bad_table, lambda a, b: a)
prev_ok, _ = adjudicate(mprev5, MAIN_ADJ, lambda a, b: b)
check("negative controls: dropped pair, out-of-group "
      "named clause, and df17-18 band against df19-25 "
      "table are rejected",
      not drop_ok and not bad_ok and not prev_ok)

print(f"RESULT: {count - len(fails)}/{count} PASS, "
      f"{len(fails)} FAIL (FAIL = unadjudicated/stale, not "
      "absorbed; df19-25 band main 130/amb 10 adjudicated, "
      "confirmed contradictions 0 in this slice; "
      "compiler21 folded all adjudicated slices into "
      "the generator (enumerated subset = whole "
      "overflow, header residual 0/0); absence of "
      "contradiction unproven; no GA/freeze declaration)")
sys.exit(1 if fails else 0)
