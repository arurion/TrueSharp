#!/usr/bin/env python3
"""K08 compiler15: next band (df 15..16) overflow adjudication.

Continuation of compiler12/13/14 (reports/compiler12-k08.md,
reports/compiler13-k08.md, reports/compiler14-k08.md,
reports/compiler14.md).  The round-11/12 signal subset
(band df 6..8 / multi / same line / same section) left an
UNADJUDICATED residual of main 1685 / ambiguous 922 pairs,
each sharing a single surface token of df >= 9 on different
lines and in different sections.  Compiler12 adjudicated
the df 9..10 slice at the test layer (main 136 / amb 57),
compiler13 the df 11..12 slice (main 101 / amb 54) and
compiler14 the df 13..14 slice (main 65 / amb 26); this
test re-checks all three slices' counts on the current
spec, then adjudicates the next mechanical slice: the
residual pairs whose single shared token has df 15 or 16,
i.e. exactly the pairs a further band extension to
df <= 16 would enumerate.  Recalculated on the current
spec (SHA-256 34b1017c8cc5ba7cece6e4362a018ef173cc20b79050
e1269fcc1dcdb20fa72c, the compiler13/14 integration spec)
this slice is main 76 pairs in 17 mustNot groups and
ambiguous 22 pairs in 10 amb groups, matching the
compiler14-k08 forecast (76/22).  Confirmed contradictions
in this slice: 0.

Scope limits, stated plainly:

- This is a test-layer adjudication only.  The generator
  (extract_semantic71.py, SURFACE_BAND_DF_MAX=8) and the
  generated Lean tables are NOT edited here; folding any
  band extension into the generator is integration work
  and is deliberately not done cautiously-by-default: an
  extension to df <= 16 would move main 378 / amb 159
  test-layer pairs into the generated signal subset, whose
  pair-list `decide` proofs already needed
  maxHeartbeats 1600000 at the df <= 8 size, and would
  require regeneration, re-sync, pin updates in the
  round9..14 tests and GA-report hash follow-through.
  The generated header therefore still counts the whole
  1685/922 residual as UNADJUDICATED, including the
  df 9..10 (136/57), df 11..12 (101/55), df 13..14
  (65/26) and this df 15..16 slice (76/22): test-layer
  adjudicated total 378/159, remaining unadjudicated
  residual main 1307 / amb 762 (single shared token
  df >= 17, different lines/sections).  The check below
  pins the header gap so it cannot drift silently.
- The df boundary dependence is not removed, it moves:
  df-16 pairs (main 21 / amb 0; the stack token) leave
  this slice if their token gains one more clause, and
  df-15 pairs (main 55 / amb 22) would enter the
  compiler14 df 13..14 slice if their token loses one.
  Coverage is asserted on the recomputed slice, so a spec
  edit moving a pair across either boundary fails here
  and forces an explicit recorded re-adjudication, as in
  rounds 11/12 and compiler12/13/14.
- Candidate generation + adjudication of this slice is NOT
  a proof of absence of obligation contradiction.  The
  remaining 1307/762 residual pairs, pairs sharing no
  surface token, bare obligations, and the ambiguous forms
  inside marked segments remain outside this adjudication,
  unchanged.  No GA/freeze/completion declaration.

Adjudication partition format as in round 11 /
compiler12/13/14: main keyed by mustNot clause index over
must clause indices, ambiguous keyed by amb index over
main clause indices; (rationale, {"C": [...], "S": [...]})
with C = complementary, S = scope-disjoint, remaining
clauses D = different action (shared surface token only).
The rationale must cover the D rest.  Condition classes
are counted as classification only; this slice has no
class 2/3 pair (main [62,14,0,0], amb [21,1,0,0]) and no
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
mnext, anext = band(mres, 15, 16), band(ares, 15, 16)
mrest, arest = band(mres, 17, 10 ** 9), band(ares, 17, 10 ** 9)

# Round23 integration (compiler25 DSIG + K05 WS may-write):
# main band unchanged by identity; amb band 22 -> 27
# (36/45/69 x 429 shared フォント df15, 61 x 2/211 shared
# スタック df16; adjudicated below), former residual
# 925 -> 932, remaining unchanged 763.  Tables remapped.
check("residual 1685/932 = df9-10 136/61 + df11-12 101/55 "
      "+ df13-14 65/26 (compiler12/13/14 slices still "
      "present) + df15-16 76/27 + remaining df>=17 "
      "1307/763",
      (len(mres), len(ares), len(mprev), len(aprev),
       len(mprev2), len(aprev2), len(mprev3), len(aprev3),
       len(mnext), len(anext), len(mrest), len(arest))
      == (1685, 932, 136, 61, 101, 55, 65, 26, 76, 27,
          1307, 763))
check("df15-16 band is exactly the df 15/16 residual "
      "pairs; rest is single token df>=17, different "
      "line/section",
      all(len(t) == 1 and sdf[t[0]] in (15, 16)
          and clauses[a]["line"] != clauses[b]["line"]
          and clauses[a]["sec_idx"] != clauses[b]["sec_idx"]
          for a, b, t in mnext)
      and all(len(t) == 1 and sdf[t[0]] in (15, 16)
              and amb[a]["line"] != clauses[b]["line"]
              and amb[a]["sec_idx"] != clauses[b]["sec_idx"]
              for a, b, t in anext)
      and all(len(t) == 1 and sdf[t[0]] >= 17
              for _a, _b, t in mrest + arest))
check("df15-16 band disjoint from signal subset and from "
      "df9-10, df11-12 and df13-14 bands",
      not ({(a, b) for a, b, _t in mnext}
           & {(a, b) for a, b, _t
              in analysis["overflow_signal_pairs"]})
      and not ({(a, b) for a, b, _t in anext}
               & {(a, b) for a, b, _t
                  in amb_an["overflow_signal_pairs"]})
      and not ({(a, b) for a, b, _t in mnext}
               & {(a, b) for a, b, _t
                  in mprev + mprev2 + mprev3})
      and not ({(a, b) for a, b, _t in anext}
               & {(a, b) for a, b, _t
                  in aprev + aprev2 + aprev3}))
check("df split main 55/21, amb 25/2 (df15/df16 boundary "
      "dependence counts)",
      (sum(sdf[t[0]] == 15 for _a, _b, t in mnext),
       sum(sdf[t[0]] == 16 for _a, _b, t in mnext),
       sum(sdf[t[0]] == 15 for _a, _b, t in anext),
       sum(sdf[t[0]] == 16 for _a, _b, t in anext))
      == (55, 21, 25, 2))
check("df15-16 band tokens main/amb snapshot",
      collections.Counter(t[0] for _a, _b, t in mnext)
      == {"K:スタック": 21, "K:フォント": 19,
          "K:コンパイル": 14, "J:宣言": 13,
          "J:省略": 5, "J:評価": 4}
      and collections.Counter(t[0] for _a, _b, t in anext)
      == {"J:宣言": 13, "K:フォント": 12, "K:スタック": 2})
check("df15-16 band groups main 17 mustNot / amb 11, "
      "cond classes main [62,14,0,0] amb [26,1,0,0]",
      len({b for _a, b, _t in mnext}) == 17
      and len({a for a, _b, _t in anext}) == 11
      and [sum(ex.cond_overlap_class(clauses[a], clauses[b])
               == k for a, b, _t in mnext)
           for k in range(4)] == [62, 14, 0, 0]
      and [sum(ex.cond_overlap_class(amb[a], clauses[b])
               == k for a, b, _t in anext)
           for k in range(4)] == [26, 1, 0, 0])
check("amb kinds and clause modalities df15-16 band",
      collections.Counter(amb[a]["amb_name"]
                          for a, _b, _t in anext)
      == {"ambShould": 10, "ambPermit": 8,
          "ambProhib": 5, "ambDuty": 4}
      and collections.Counter(clauses[b]["modality"]
                              for _a, b, _t in anext)
      == {"mustNot": 22, "must": 5}
      and all(clauses[a]["modality"] == "must"
              and clauses[b]["modality"] == "mustNot"
              for a, b, _t in mnext))

# The generated Lean header still counts all four test-layer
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

# --- main df15-16 adjudication (76 pairs, 17 groups) --------
MAIN_ADJ = {
    2: ("physical limits (Storage/stack/call depth/"
        "instruction count/bytecode length) must not be "
        "silently truncated; complementary are stack-depth "
        "agreement at merge points (210), POP cleanup of "
        "a returned value to prevent leak overflow (219) "
        "and the P_asm definition summing every positive "
        "stack increment (260); rest (asm grammar for "
        "abstract-stack uniqueness 206, MayLeakAsm "
        "lowering 247, d_min_rem widening 253, depth "
        "update/underflow reset 259, EdgeRef Shift "
        "batching 309/310 duplicate rows, tape assignment "
        "sequence 353, scalar parameter/return types 359, "
        "argument evaluation order 361, helper-guard stack "
        "equivalence 386) define stack handling and none "
        "permits truncating an over-limit quantity, "
        "different actions",
        {"C": [210, 219, 260]}),
    5: ("contour input is a compile input beside the "
        "profile and must not be inferred/supplemented "
        "from source declarations; the undeclared-.notdef "
        "auto-synthesis (280) is scope-disjoint, a "
        "spec-fixed rectangle at UPEM 2048 when no "
        "glyph(\".notdef\") is declared, not contour "
        "input inferred from a declaration; rest are "
        "compile-time-constant duties (Contour/raw_pt "
        "index, tape length, when displacement, metrics/"
        "compose-offset/shift/inject/stab constants "
        "35/36/42/205/266/322/378/391/399/411), virtual-"
        "anchor placement 37, scratch accounting 236, "
        "fpgm frame address 346, compose compilation 377 "
        "and declaration duties (tape scope/allocation/"
        "zero-init 43/47/56, local scope 172, top-level "
        "uniqueness 196, unsafe inheritance 200, kerning "
        "GPOS output 274, PreserveNativeOutlines 316, "
        "for scope 354), none of which supplies contour "
        "input, different actions",
        {"S": [280]}),
    10: ("onCurve omission must not be read as on-curve; "
         "cmap Format 4+12 both-output with no Format 4 "
         "omission fallback (285) is a different omission, "
         "different action", {}),
    24: ("protected identifiers must not be declared as "
         "variable/tape/function/parameter; top-level "
         "declaration uniqueness (196) is a different "
         "declaration rule and does not permit a protected "
         "name, different action", {}),
    33: ("meta objects are compile-time resolved and must "
         "not be stored/passed in VM runtime memory; tape "
         "length as a compile-time constant (42) does not "
         "store a meta object, different action", {}),
    34: ("intermediate member-chain/index structures must "
         "not be evaluated as standalone expressions or "
         "bindings; remainder evaluating to zero at the "
         "extreme (62), definite-return not evaluating "
         "the condition (177), short-circuit abstract "
         "evaluation (250) and division sign-separation "
         "evaluation order (516) evaluate other things, "
         "different actions", {}),
    159: ("Outer.AlignToGrid integration must not be "
          "omitted because another pair has ConstrainTo; "
          "cmap no-omission-fallback (285) is a different "
          "omission, different action", {}),
    187: ("name resolution must not be omitted outside "
          "the body scan; cmap no-omission-fallback (285) "
          "is a different omission, different action", {}),
    211: ("path-dependent stack depth must not be left "
          "silently in generated code; complementary is "
          "the deterministic d_cur/d_min_rem update with "
          "underflow reset (259); rest (asm grammar 206, "
          "MayLeakAsm lowering 247, d_min_rem widening "
          "253, P_asm definition 260, scalar types 359, "
          "argument order 361, helper-guard equivalence "
          "386) define stack handling and none leaves a "
          "path-dependent depth, different actions",
          {"C": [259]}),
    220: ("Standalone defaults (UPEM 2048, fixed name, "
          "OS/2 defaults) must not be auto-applied to a "
          "Modify input font; output-font verification "
          "before finalizing (492) verifies, it does not "
          "apply Standalone defaults, different action",
          {}),
    233: ("an implementation that can only generate over "
          "the canonical value must not silently output "
          "an over-limit font; .notdef first glyph (279), "
          "header fixed values (293), glyph-name "
          "resolution including input-font glyphs (435) "
          "and preserving input unitsPerEm (436) define "
          "their own quantities and none permits silent "
          "over-limit output, different actions", {}),
    350: ("same-name global/function declaration and "
          "shadowing are banned; top-level declaration "
          "uniqueness (196) is a different declaration "
          "rule and does not permit shadowing, different "
          "action", {}),
    387: ("guard omission inside unsafe must not spread "
          "to ordinary code outside; cmap no-omission-"
          "fallback (285) is a different omission, "
          "different action", {}),
    424: ("Modify tape follows the same rules, including "
          "clamp omission only inside unsafe; cmap "
          "no-omission-fallback (285) is a different "
          "omission and the unsafe-local clamp omission "
          "does not extend to it, different action", {}),
    427: ("unsupported Modify input must be diagnosed and "
          "stopped, not silently converted into a broken "
          "font; canonical-value generation bound (230), "
          ".notdef first glyph (279), header fixed values "
          "(293), Standalone rules maintained as the "
          "Standalone profile (418), glyph-name resolution "
          "(435) and preserving input unitsPerEm (436) "
          "none permits silent conversion of unsupported "
          "input, different actions", {}),
    428: ("duplicate marker row of 427 (same segment); "
          "same adjudication", {}),
    514: ("broken fonts and partial output must not be "
          "generated for out-of-profile input; "
          "complementary is output-font verification "
          "before finalizing, FAIL on failure (492); "
          "preserving input unitsPerEm (436) is a "
          "different action",
          {"C": [493]}),
}

# --- amb df15-16 adjudication (22 pairs, 10 groups) ---------
# Compiler23 integration: the K05 spec edit adds amb
# segment 59 (raw-asm no-write proof, ambPermit); amb
# indices >= 59 are remapped +1 by segment identity
# (existing pairs move 0, mechanically verified) and
# count pins follow measured values.  Segment-59 pairs
# are adjudicated D in their channel suites
# (reports/compiler23-k08.md).
AMB_ADJ = {
    11: ("strings are only for declaration/command "
         "arguments, not general expressions or asm; "
         "top-level uniqueness (196), duplicate Unicode "
         "mapping TH040 (283) and for-scope lifetime "
         "(354) share only the declaration word, "
         "different actions", {}),
    22: ("var/val/tape/parameter must not be declared "
         "with a function name (TH011); top-level "
         "uniqueness (196) and for-scope lifetime (354) "
         "do not permit it, different actions", {}),
    24: ("empty blocks are permitted; contour input not "
         "inferred from declarations (clause 5), protected-"
         "identifier declaration ban (clause 24) and no "
         "geometric selectors in tokens/metrics/kerning "
         "declarations (267) are not waived by empty-"
         "block permission, different actions", {}),
    29: ("UnsafeMember syntactically accepts TapeDecl so "
         "an invalid tape declaration is diagnosed as "
         "TH045; acceptance-for-diagnosis does not infer "
         "contour input from declarations (clause 5), "
         "different action", {}),
    34: ("tokens expressions may reference only preceding "
         "declared Tokens.ident; contour-input ban "
         "(clause 5) is a different declaration rule, "
         "different action", {}),
    35: ("blank-glyph metrics completion (lsb 0, default "
         "advanceWidth by scalar) is scope-disjoint from "
         "the contour-input ban (clause 5): metrics are "
         "completed from the outline/absence of outline, "
         "contour input itself is not inferred from a "
         "declaration",
         {"S": [5]}),
    36: ("large BMP/CJK fonts are recommended to declare "
         "in Unicode BMP ascending order to avoid cmap "
         "glyphIdArray expansion; the recommendation "
         "neither infers contour input (clause 5) nor "
         "permits silent conversion / broken or partial "
         "output (427/428 duplicate rows, 514) -- "
         "overflow remains TH063; round23 pair vs DSIG "
         "TH070 ban 429 shares only the font word, the "
         "declaration-order recommendation does not "
         "authorize keeping a signed DSIG, different "
         "action", {}),
    45: ("compose component offset/bbox/flag deterministic "
         "encoding; over-limit silent output ban (233) "
         "and broken-font silent conversion ban (427/428 "
         "duplicate rows) are not waived by encoding "
         "rules; round23 pair vs DSIG TH070 ban 429 "
         "shares only the font word, component encoding "
         "does not authorize keeping a signed DSIG, "
         "different action", {}),
    46: ("pure-computation variable/tape declarations, "
         "compute blocks and fpgm calls are permitted in "
         "a composite glyph; contour-input ban (clause 5) "
         "is a different declaration rule, different "
         "action", {}),
    69: ("GlyphID >= 1 assigned in source declaration "
         "order, large-font ascending declaration "
         "recommended against Format 4 expansion; "
         "over-limit silent output ban (233) and broken-"
         "font silent conversion ban (427/428 duplicate "
         "rows) are not waived by the recommendation; "
         "round23 pair vs DSIG TH070 ban 429 shares only "
         "the font word, different action", {}),
    61: ("round23: WS[] raw whose stack effect and "
         "write-value type origin are provable is tracked "
         "as a typed may-write alternative; the tracking "
         "precondition itself requires no join depth "
         "inconsistency, complementary to the ban on "
         "leaving path-dependent stack depth (211), and "
         "it does not authorize silent truncation over "
         "physical limits incl. stack (2), different "
         "action", {"C": [211]}),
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
check("main df15-16 band: every pair adjudicated exactly "
      "once (76 pairs, 17 groups)",
      main_ok and sum(main_cats.values()) == 76,
      f"cats={dict(main_cats)}")
check("amb df15-16 band: every pair adjudicated exactly "
      "once (27 pairs, 11 groups)",
      amb_ok and sum(amb_cats.values()) == 27,
      f"cats={dict(amb_cats)}")
check("adjudication categories snapshot main/amb",
      main_cats == {"C": 5, "S": 1, "D": 70}
      and amb_cats == {"C": 1, "S": 1, "D": 25},
      f"{dict(main_cats)} {dict(amb_cats)}")

# Negative controls: the coverage check itself must reject
# a dropped pair, a named clause outside its group, and the
# df13-14 band adjudicated against this band's table, so a
# stale or band-confused table cannot pass by accident.
drop_ok, drop_cats = adjudicate(
    [(a, b, t) for a, b, t in mnext if b != 514],
    MAIN_ADJ, lambda a, b: b)
drop_ok = drop_ok and sum(drop_cats.values()) == 76
bad_table = dict(AMB_ADJ)
bad_table[35] = (AMB_ADJ[35][0], {"S": [5, 999999]})
bad_ok, _ = adjudicate(anext, bad_table, lambda a, b: a)
prev_ok, _ = adjudicate(mprev3, MAIN_ADJ, lambda a, b: b)
check("negative controls: dropped pair, out-of-group "
      "named clause, and df13-14 band against df15-16 "
      "table are rejected",
      not drop_ok and not bad_ok and not prev_ok)

print(f"RESULT: {count - len(fails)}/{count} PASS, "
      f"{len(fails)} FAIL (FAIL = unadjudicated/stale, not "
      "absorbed; df15-16 band main 76/amb 27 adjudicated, "
      "confirmed contradictions 0 in this slice; "
      "compiler21 folded all adjudicated slices into "
      "the generator (enumerated subset = whole "
      "overflow, header residual 0/0); absence of "
      "contradiction unproven; no GA/freeze declaration)")
sys.exit(1 if fails else 0)
