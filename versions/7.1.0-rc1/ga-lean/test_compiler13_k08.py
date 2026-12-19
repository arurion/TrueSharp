#!/usr/bin/env python3
"""K08 compiler13: next band (df 11..12) overflow adjudication.

Continuation of compiler12 (reports/compiler12-k08.md,
reports/compiler12.md).  The round-11/12 signal subset
(band df 6..8 / multi / same line / same section) left an
UNADJUDICATED residual of main 1685 / ambiguous 922 pairs
(922 at the compiler12 integration; see the compiler13
integration note below),
each sharing a single surface token of df >= 9 on different
lines and in different sections.  Compiler12 adjudicated
the df 9..10 slice at the test layer (main 136 / amb 58);
this test first re-checks that slice's counts on the
current spec (and the compiler12 test still passes 12/12),
then adjudicates the next mechanical slice: the residual
pairs whose single shared token has df 11 or 12, i.e.
exactly the pairs a further band extension to df <= 12
would enumerate.  Recalculated on the compiler12 spec
(SHA-256 49708444347c22a82f0f732ec6e31ceb2c1713a9a702469
3f50b6086cc670bf4) and rechecked unchanged for this
slice at the compiler13 integration (spec SHA-256
34b1017c8cc5ba7cece6e4362a018ef173cc20b79050e1269fcc1dc
db20fa72c; the K05 5.7.6.4 projection-weakening edit
rewrites amb 62 only, no new pair in any channel, the
df-9 pair (62, 110) leaves the df9-10 slice 58 -> 57
and residual 922 -> 921, this df11-12 slice is identical
by identity -- reports/compiler13.md) this
slice is main 101 pairs in 24 mustNot groups and ambiguous
55 pairs in 12 amb groups.  The main count matches the
compiler12-k08 forecast (101); the ambiguous count is 55,
not the forecast 50, because that forecast predated the
compiler12 integration: the amb 62 segment expansion added
30 single-token df>=11 residual pairs, of which 4 (amb 62 x
clauses 117/118/437/438, shared token 範囲 df12) fall in
this slice.  Confirmed contradictions in this slice: 0.
Compiler17 integration: the 5.7.6.4 alternative-union
edit rewrites amb 62's limitation wording (the limit
phrase now contains the keep word, df11), adding one
pair (62, 91) to this slice (amb 54 -> 55, residual
921 -> 922; main pairs and all other bands unchanged
by identity).  Clause 91 keeps distinct candidate
edges separate; that neither permits an untracked type
mismatch nor exempts the amb 62 limitation list, so
the pair is adjudicated D in the amb 62 group below.
See reports/compiler17.md.

Scope limits, stated plainly:

- This is a test-layer adjudication only.  The generator
  (extract_semantic71.py, SURFACE_BAND_DF_MAX=8) and the
  generated Lean tables are NOT edited here; folding any
  band extension into the generator is integration work.
  The generated header therefore still counts the whole
  1685/922 residual as UNADJUDICATED, including the
  compiler12 df 9..10 slice (136/57) and this df 11..12
  slice (101/55): test-layer adjudicated total 237/112,
  remaining unadjudicated residual main 1448 / amb 810
  (single shared token df >= 13, different lines/sections).
  The check below pins the header gap so it cannot drift
  silently.
- The df boundary dependence is not removed, it moves:
  df-12 pairs (main 45 / amb 45) leave this slice if their
  token gains one more clause, and df-11 pairs (main 56 /
  amb 9) would enter the compiler12 df 9..10 slice if
  their token loses one.  Coverage is asserted on the
  recomputed slice, so a spec edit moving a pair across
  either boundary fails here and forces an explicit
  recorded re-adjudication, as in rounds 11/12 and
  compiler12.
- Candidate generation + adjudication of this slice is NOT
  a proof of absence of obligation contradiction.  The
  remaining 1448/810 residual pairs, pairs sharing no
  surface token, bare obligations, and the ambiguous forms
  inside marked segments remain outside this adjudication,
  unchanged.  No GA/freeze/completion declaration.

Adjudication partition format as in round 11 / compiler12:
main keyed by mustNot clause index over must clause
indices, ambiguous keyed by amb index over main clause
indices; (rationale, {"C": [...], "S": [...]}) with C =
complementary, S = scope-disjoint, remaining clauses
D = different action (shared surface token only).  The
rationale must cover the D rest.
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
mnext, anext = band(mres, 11, 12), band(ares, 11, 12)
mrest, arest = band(mres, 13, 10 ** 9), band(ares, 13, 10 ** 9)

# Round23 integration (compiler25 DSIG + K05 WS may-write):
# this band's pairs unchanged by identity (tables
# remapped); earlier/later amb slice counts and the
# former-residual total follow measured values
# (amb df9-10 61, df15-16 27, df19-25 10, case 566;
# total 932).
check("residual 1685/932 = df9-10 136/61 (compiler12 slice "
      "still present) + df11-12 101/55 + remaining df>=13 "
      "1448/816",
      (len(mres), len(ares), len(mprev), len(aprev),
       len(mnext), len(anext), len(mrest), len(arest))
      == (1685, 932, 136, 61, 101, 55, 1448, 816))
check("df11-12 band is exactly the df 11/12 residual pairs; "
      "rest is single token df>=13, different line/section",
      all(len(t) == 1 and sdf[t[0]] in (11, 12)
          and clauses[a]["line"] != clauses[b]["line"]
          and clauses[a]["sec_idx"] != clauses[b]["sec_idx"]
          for a, b, t in mnext)
      and all(len(t) == 1 and sdf[t[0]] in (11, 12)
              and amb[a]["line"] != clauses[b]["line"]
              and amb[a]["sec_idx"] != clauses[b]["sec_idx"]
              for a, b, t in anext)
      and all(len(t) == 1 and sdf[t[0]] >= 13
              for _a, _b, t in mrest + arest))
check("df11-12 band disjoint from signal subset and from "
      "df9-10 band",
      not ({(a, b) for a, b, _t in mnext}
           & {(a, b) for a, b, _t
              in analysis["overflow_signal_pairs"]})
      and not ({(a, b) for a, b, _t in anext}
               & {(a, b) for a, b, _t
                  in amb_an["overflow_signal_pairs"]})
      and not ({(a, b) for a, b, _t in mnext}
               & {(a, b) for a, b, _t in mprev})
      and not ({(a, b) for a, b, _t in anext}
               & {(a, b) for a, b, _t in aprev}))
check("df split main 56/45, amb 10/45 (df11/df12 boundary "
      "dependence counts)",
      (sum(sdf[t[0]] == 11 for _a, _b, t in mnext),
       sum(sdf[t[0]] == 12 for _a, _b, t in mnext),
       sum(sdf[t[0]] == 11 for _a, _b, t in anext),
       sum(sdf[t[0]] == 12 for _a, _b, t in anext))
      == (56, 45, 10, 45))
check("df11-12 band tokens main/amb snapshot",
      collections.Counter(t[0] for _a, _b, t in mnext)
      == {"J:診断": 27, "J:定義": 14, "J:範囲": 13,
          "J:対象": 10, "J:保証": 9, "K:オーバーフロー": 8,
          "A:Phase": 7, "J:命令": 5, "J:保持": 4,
          "J:禁止": 4}
      and collections.Counter(t[0] for _a, _b, t in anext)
      == {"J:範囲": 30, "J:診断": 14, "J:保証": 3,
          "A:Phase": 2, "J:対象": 2, "J:保持": 3,
          "J:命令": 1})
check("df11-12 band groups main 24 mustNot / amb 12, "
      "cond classes main [65,36,0,0] amb [30,25,0,0]",
      len({b for _a, b, _t in mnext}) == 24
      and len({a for a, _b, _t in anext}) == 12
      and [sum(ex.cond_overlap_class(clauses[a], clauses[b])
               == k for a, b, _t in mnext)
           for k in range(4)] == [65, 36, 0, 0]
      and [sum(ex.cond_overlap_class(amb[a], clauses[b])
               == k for a, b, _t in anext)
           for k in range(4)] == [30, 25, 0, 0])
check("amb kinds and clause modalities df11-12 band",
      collections.Counter(amb[a]["amb_name"]
                          for a, _b, _t in anext)
      == {"ambProhib": 47, "ambDuty": 4, "ambPermit": 4}
      and collections.Counter(clauses[b]["modality"]
                              for _a, b, _t in anext)
      == {"must": 47, "mustNot": 8}
      and all(clauses[a]["modality"] == "must"
              and clauses[b]["modality"] == "mustNot"
              for a, b, _t in mnext))

# The generated Lean header still counts both test-layer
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

# --- main df11-12 adjudication (101 pairs, 24 groups) -------
MAIN_ADJ = {
    5: ("contour input not inferred from source "
        "declarations; target-edge SHP batch, promoted "
        "SHPIX target, target rasterizer, exceptions "
        "target selector and target-glyph GS "
        "initialization duties share only the target "
        "word, different actions", {}),
    20: ("block comment nesting banned; MIRP "
         "minimum-distance expansion prohibition note is "
         "a different prohibition, different action", {}),
    22: ("reserved keywords must not be user-defined "
         "identifiers; zero-polymorphism boundary, edge "
         "constituent, main/sub edge, P_asm, shift-range, "
         "defined-selector and mathematical-definition "
         "duties share only the definition word, "
         "different actions", {}),
    24: ("built-in identifiers must not be declared as "
         "user variable/tape/function/parameter; "
         "shift-range and mathematical-definition duties "
         "different actions", {}),
    55: ("unprovable Safe access must not switch per "
         "implementation to diagnose-and-stop; diagnosis "
         "duties have fixed specified triggers (Modify "
         "unspecified, Modify unsupported, type mismatch, "
         "code-registry consistency, result-affecting "
         "ambiguity) and none grants an implementation "
         "choice for Safe access, different actions", {}),
    68: ("scalar integer 0 must not be assigned directly "
         "to a unit variable; MIRP flag prohibition note "
         "different action", {}),
    74: ("implicit coercion between types banned; MIRP "
         "flag prohibition note different action", {}),
    83: ("overflow behaviour off the table must not be "
         "implementation-dependent; the specified "
         "overflow-avoidance/saturation procedures "
         "(frame step, Schrage, intermediate-product "
         "equivalence under 3.5.1, overflow-free "
         "normalization, resolution-conversion saturation "
         "under 3.5.1) are the complementary defined "
         "side, stack-leak POP is a different overflow "
         "domain, different action",
         {"C": [400, 401, 438, 439, 521, 522, 523]}),
    135: ("work limits must not change acceptance or "
          "diagnosis; diagnosing result-affecting "
          "ambiguity even outside the guarantee is "
          "complementary, rest are fixed-trigger "
          "diagnosis duties (Modify unspecified/"
          "unsupported, type mismatch, registry "
          "consistency), different actions",
          {"C": [515]}),
    139: ("curve_extreme is a single extraction API, no "
          "per-path semantics; shift-range definition "
          "different action", {}),
    143: ("1e-9 threshold is part of the definition, no "
          "extra tolerance; zero-polymorphism, P_asm, "
          "shift-range and defined-selector definitions "
          "different actions", {}),
    149: ("non-affecting undetermined pairs are not a "
          "diagnostic reason; fixed-trigger diagnosis "
          "duties (Modify unspecified/unsupported, type "
          "mismatch, registry consistency) have no "
          "undetermined-pair trigger, different actions",
          {}),
    152: ("representation normalization must not be done "
          "arbitrarily, candidates/diagnosis may change "
          "with representation; fixed-trigger diagnosis "
          "duties share only the diagnosis word, "
          "different actions", {}),
    156: ("axis inference, Phase assignment and "
          "diagnostic priority invariant via alias; Phase "
          "duties (anchor placement, prep synthesis, "
          "boilerplate omission, Phase 2 MIRP, Phase 3 "
          "SCANCTRL reissue, Phase 1 restore, prep "
          "INSTCTRL) define phase contents and none "
          "grants alias dependence, different actions",
          {}),
    163: ("SHP/SLOOP not output when non-representative "
          "count is 0; determinism over target profile "
          "and target-rasterizer acceptance duties share "
          "only the target word, different actions", {}),
    187: ("name resolution must not be omitted in "
          "non-body positions including when range; "
          "candidate-merge projection range, constituent "
          "range and 32-bit signed range duties share "
          "only the range word, different actions", {}),
    226: ("kept GPOS/GSUB order must not change except "
          "explicit kerning insertion; keeping distinct "
          "candidate edges separate is a different keep "
          "object, different action", {}),
    231: ("smaller generation does not accept an "
          "over-canonical program, byte identity not "
          "guaranteed; guarantee duties (refinement "
          "error, exactly-once evaluation, asm parse "
          "uniqueness -- not byte identity, cmap/post "
          "conformance, race exclusion, Schrage "
          "reproducibility, portability, overflow-free "
          "normalization) share only the guarantee word, "
          "different actions", {}),
    318: ("MIRP/MDRP flags fixed to 0x00, "
          "minimum-distance expansion prohibited; "
          "keeping distinct candidate edges separate "
          "different action", {}),
    330: ("promoted SHPIX displacement must not be "
          "inline-pushed; same two target duties as 163, "
          "different actions", {}),
    333: ("unknown write treatment, S and diagnosis "
          "invariant even if other analysis narrows the "
          "range; range duties (candidate merge, FWORD "
          "range, branch-offset range, offset range, gid "
          "range, 32-bit range) and fixed-trigger "
          "diagnosis duties share only the range/"
          "diagnosis words, different actions", {}),
    358: ("recursion banned, it destroys the caller's "
          "own Storage slots; MIRP flag prohibition note "
          "different action", {}),
    416: ("Continuous displacement field must not be "
          "kept whole in Storage; keeping distinct "
          "candidate edges separate is a different keep "
          "object, different action", {}),
    486: ("zero-contour generated payload is not saved/"
          "counted, embedded existing instructions are; "
          "candidate-keep, void ENDF, stack-leak POP, "
          "asm stack-depth accounting, P_asm definition "
          "and shadow restore duties are different "
          "accounting/actions", {}),
}

# --- amb df11-12 adjudication (55 pairs, 12 groups) ---------
# Compiler23 integration: the K05 spec edit adds amb
# segment 59 (raw-asm no-write proof, ambPermit); amb
# indices >= 59 are remapped +1 by segment identity
# (existing pairs move 0, mechanically verified) and
# count pins follow measured values.  Segment-59 pairs
# are adjudicated D in their channel suites
# (reports/compiler23-k08.md).
AMB_ADJ = {
    17: ("HorizontalBar.Middle selection definition over "
         "the Y range; mandatory static-analysis scope "
         "limits and unknown-write range-narrowing ban "
         "share only the range word, different actions",
         {}),
    25: ("v40 ClearType mode maintainable, Phase 7/3/4 "
         "effects under it specified; alias Phase-"
         "assignment invariance and TH203 phase-order "
         "ban are different Phase actions", {}),
    40: ("TH068-over-TH002 priority rationale, DoF "
         "diagnosis not confirmable while constraint "
         "conflict exists; diagnosis duties have fixed "
         "specified triggers (tape declaration, UPEM, "
         "speedup-match, Modify unspecified/unsupported, "
         "stab placement, reference absence, stab "
         "coexistence, registry consistency, ambiguity) "
         "and none confirms a DoF diagnosis under "
         "conflict, different actions", {}),
    45: ("compose offset encoding, affine transforms "
         "outside current syntax; contour input not "
         "inferred shares only the target word, "
         "different action", {}),
    48: ("select=All completion cannot be guaranteed "
         "(TH238 rationale); refinement-error, race-"
         "exclusion and overflow-free-normalization "
         "guarantee duties are different guarantees, "
         "different actions", {}),
    52: ("target glyph specifiable by gid/name/unicode; "
         "contour input not inferred shares only the "
         "target word, different action", {}),
    53: ("uninterpretable embedding is TH070, not "
         "silently discarded; range duties (Unicode "
         "scalar, candidate merge, constituent, 32-bit "
         "signed, contour index) share only the range "
         "word, different actions", {}),
    54: ("fpgm keep-append ID overlap / unprovable ID "
         "is TH073; keeping distinct candidate edges "
         "separate is a different keep object, different "
         "action", {}),
    55: ("mixed unresolvable causes are TH073 without "
         "partial removal; same candidate-keep duty as "
         "53, different action", {}),
    56: ("composite geometric operation is TH032, only "
         "pure-computation instructions addable; MIRP "
         "instruction flag ban shares only the "
         "instruction word, different action", {}),
    66: ("direct-API type-check limitation list, "
         "non-claim of exhaustiveness (compiler12 "
         "segment expansion); candidate-merge projection "
         "range and 32-bit signed range duties share "
         "only the range word (the projection-weakened "
         "range here is a type-constraint projection, "
         "not the candidate projection), and the "
         "candidate-keep duty (91, added at the "
         "compiler17 integration when the 5.7.6.4 "
         "alternative-union limit wording introduced "
         "the keep word here, df11) shares only that "
         "word -- keeping distinct candidate edges "
         "separate neither permits an untracked type "
         "mismatch nor exempts this limitation list, "
         "different actions", {}),
    68: ("pathological coverage near the undetermined "
         "band edge is outside the guarantee; the "
         "extraction duty explicitly placed under the "
         "7.2 item-10 guarantee range is complementary, "
         "rest are range duties (Unicode scalar, tape "
         "index, candidate merge, tape-length delimiter, "
         "FWORD/int16, branch offset, gid, 32-bit "
         "signed, contour index) sharing only the range "
         "word, different actions", {"C": [161]}),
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
check("main df11-12 band: every pair adjudicated exactly "
      "once (101 pairs, 24 groups)",
      main_ok and sum(main_cats.values()) == 101,
      f"cats={dict(main_cats)}")
check("amb df11-12 band: every pair adjudicated exactly "
      "once (55 pairs, 12 groups)",
      amb_ok and sum(amb_cats.values()) == 55,
      f"cats={dict(amb_cats)}")
check("adjudication categories snapshot main/amb",
      main_cats == {"C": 8, "D": 93}
      and amb_cats == {"C": 1, "D": 54},
      f"{dict(main_cats)} {dict(amb_cats)}")

# Negative controls: the coverage check itself must reject
# a dropped pair, a named clause outside its group, and the
# df9-10 band adjudicated against this band's table, so a
# stale or band-confused table cannot pass by accident.
drop_ok, drop_cats = adjudicate(
    [(a, b, t) for a, b, t in mnext if b != 486],
    MAIN_ADJ, lambda a, b: b)
drop_ok = drop_ok and sum(drop_cats.values()) == 101
bad_table = dict(MAIN_ADJ)
bad_table[83] = (MAIN_ADJ[83][0], {"C": [438, 999999]})
bad_ok, _ = adjudicate(mnext, bad_table, lambda a, b: b)
prev_ok, _ = adjudicate(mprev, MAIN_ADJ, lambda a, b: b)
check("negative controls: dropped pair, out-of-group "
      "named clause, and df9-10 band against df11-12 "
      "table are rejected",
      not drop_ok and not bad_ok and not prev_ok)

print(f"RESULT: {count - len(fails)}/{count} PASS, "
      f"{len(fails)} FAIL (FAIL = unadjudicated/stale, not "
      "absorbed; df11-12 band main 101/amb 55 adjudicated, "
      "confirmed contradictions 0 in this slice; "
      "compiler21 folded all adjudicated slices into "
      "the generator (enumerated subset = whole "
      "overflow, header residual 0/0); absence of "
      "contradiction unproven; no GA/freeze declaration)")
sys.exit(1 if fails else 0)
