#!/usr/bin/env python3
"""K08 compiler12: next-band (df 9..10) overflow adjudication.

The signal subset adjudicated in rounds 11/12 (band df 6..8 /
multi / same line / same section) left an UNADJUDICATED
residual of main 1685 / ambiguous 891 pairs, each sharing a
single surface token of df >= 9 on different lines and in
different sections (reports/compiler11.md).  This test takes
the next mechanical slice of that residual -- the pairs whose
single shared token has df 9 or 10, i.e. exactly the pairs a
band extension SURFACE_BAND_DF_MAX 8 -> 10 would enumerate --
and adjudicates every one of them below (main 136 pairs in
37 mustNot groups, ambiguous 57 pairs in 12 amb groups,
confirmed contradictions 0 in this slice).

Compiler12 integration (reports/compiler12.md): the K05
5.7.6.4 fixed-point/projection spec edit expands amb 62's
limitation segment only (clauses 526 / amb 66 unchanged;
amb 62 gains a condition facet).  Amb overflow grows by 34
pairs, all involving amb 62: 3 multi pairs join the
round-11 subset (adjudicated there), 1 df-9 pair
(amb 62 x clause 110, shared token 以上) joins this next
band (57 -> 58 pairs, 13 amb groups, adjudicated below as
D), and 30 single-token df>=11 pairs join the remaining
residual (834 -> 864).  The residual is now main 1685 /
ambiguous 922; main pairs are unchanged by identity.  The
pins below follow the integrated spec; the band extension
is still test-layer only (generator SURFACE_BAND_DF_MAX
stays 8), so the regenerated Lean header counts 1685/922.

Compiler13 integration (reports/compiler13.md): the K05
5.7.6.4 projection-weakening edit rewrites amb 62's
limitation wording (a parenthetical full stop is changed
to a comma at integration so the segment is not truncated
at extraction).  Mechanical pair diff against the
compiler12-integrated spec: no new pair in any channel,
main pairs identical; amb 62 loses the at-least word, so
the df-9 pair (amb 62 x clause 110) leaves this band
(58 -> 57 pairs, 13 -> 12 amb groups; its group-62 entry
below is removed, the pair no longer exists) and
(62, 497) stays in the signal subset on its remaining
shared words.  Residual is now main 1685 / ambiguous 922
and the regenerated header counts 1685/922.  Confirmed
contradictions in the moved pairs: 0 (none new).

Scope limits, stated plainly:

- This is a test-layer adjudication only.  The generator
  (extract_semantic71.py) is NOT edited here, so the
  generated header still counts these 136/57 pairs inside
  its 1685/922 UNADJUDICATED residual.  Folding the band extension into
  the generator (regeneration, re-sync, pin updates in the
  round 9-12 tests and the GA report) is integration work;
  until then the header count and this test disagree by
  exactly this slice, and the check below pins that gap so
  it cannot drift silently.
- The remaining residual after this slice is main 1549 /
  ambiguous 865 pairs (single shared token df >= 11,
  different lines/sections), still unadjudicated.
- The df boundary dependence is not removed, it moves:
  df-10 pairs (main 57 / amb 24) leave this slice if their
  token gains one more clause, and df-9 pairs (main 79 /
  amb 33) would enter the round-11 signal subset if their
  token loses one.  Adjudication coverage is asserted on
  the recomputed slice, so a spec edit that moves a pair
  across either boundary fails here and forces an explicit
  recorded re-adjudication, as in rounds 11/12.
- Candidate generation + adjudication of this slice is NOT
  a proof of absence of obligation contradiction.  Pairs
  sharing no surface token, bare obligations, and the
  ambiguous forms inside marked segments remain outside
  candidate generation, unchanged.

Adjudication partition format as in round 11: main keyed by
mustNot clause index over must clause indices, ambiguous
keyed by amb index over main clause indices;
(rationale, {"C": [...], "S": [...]}) with C =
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

NEXT_BAND_MAX = 10


def next_band(pairs):
    """Residual pairs a band extension to df <= 10 would
    enumerate: single shared token of df 9..10 (the residual
    invariant already gives single token, df >= 9, different
    lines and sections)."""
    return [(a, b, t) for a, b, t in pairs
            if len(t) == 1 and sdf[t[0]] <= NEXT_BAND_MAX]


mnext, anext = next_band(mres), next_band(ares)
mrest = [(a, b, t) for a, b, t in mres
         if (a, b) not in {(x, y) for x, y, _t in mnext}]
arest = [(a, b, t) for a, b, t in ares
         if (a, b) not in {(x, y) for x, y, _t in anext}]

# Round23 integration (compiler25 DSIG + K05 WS may-write):
# main band unchanged by identity; amb band 59 -> 61
# (amb 49 x 338/340, shared バイト df10, adjudicated D
# below), former residual 925 -> 932, remaining 866 ->
# 871.  Tables remapped by identity.
check("residual 1685/932, next band df9-10 136/61, "
      "remaining 1549/871",
      (len(mres), len(ares), len(mnext), len(anext),
       len(mrest), len(arest))
      == (1685, 932, 136, 61, 1549, 871))
check("next band is exactly the df 9/10 residual pairs; "
      "rest is single token df>=11, different line/section",
      all(len(t) == 1 and sdf[t[0]] in (9, 10)
          and clauses[a]["line"] != clauses[b]["line"]
          and clauses[a]["sec_idx"] != clauses[b]["sec_idx"]
          for a, b, t in mnext)
      and all(len(t) == 1 and sdf[t[0]] in (9, 10)
              and amb[a]["line"] != clauses[b]["line"]
              and amb[a]["sec_idx"] != clauses[b]["sec_idx"]
              for a, b, t in anext)
      and all(len(t) == 1 and sdf[t[0]] >= 11
              for _a, _b, t in mrest + arest))
check("next band disjoint from round11/12 signal subset",
      not ({(a, b) for a, b, _t in mnext}
           & {(a, b) for a, b, _t
              in analysis["overflow_signal_pairs"]})
      and not ({(a, b) for a, b, _t in anext}
               & {(a, b) for a, b, _t
                  in amb_an["overflow_signal_pairs"]}))
check("df split main 79/57, amb 33/28 (df9/df10 boundary "
      "dependence counts)",
      (sum(sdf[t[0]] == 9 for _a, _b, t in mnext),
       sum(sdf[t[0]] == 10 for _a, _b, t in mnext),
       sum(sdf[t[0]] == 9 for _a, _b, t in anext),
       sum(sdf[t[0]] == 10 for _a, _b, t in anext))
      == (79, 57, 33, 28))
check("next-band tokens main/amb snapshot",
      collections.Counter(t[0] for _a, _b, t in mnext)
      == {"K:バイト": 21, "K:プロファイル": 14,
          "A:Storage": 14, "J:固定": 14, "J:結果": 13,
          "J:判定": 12, "J:入力": 12, "K:ガード": 9,
          "J:一時": 8, "J:既存": 8, "J:当該": 6,
          "J:候補": 2, "A:TrueType": 2, "J:以上": 1}
      and collections.Counter(t[0] for _a, _b, t in anext)
      == {"K:バイト": 19, "J:変更": 14, "J:理由": 12,
          "J:候補": 4, "K:プロファイル": 4,
          "A:Storage": 5, "J:以上": 2, "J:既存": 1})
check("next-band groups main 37 mustNot / amb 14, "
      "cond classes main [89,44,3,0] amb [35,26,0,0]",
      len({b for _a, b, _t in mnext}) == 37
      and len({a for a, _b, _t in anext}) == 14
      and [sum(ex.cond_overlap_class(clauses[a], clauses[b])
               == k for a, b, _t in mnext)
           for k in range(4)] == [89, 44, 3, 0]
      and [sum(ex.cond_overlap_class(amb[a], clauses[b])
               == k for a, b, _t in anext)
           for k in range(4)] == [35, 26, 0, 0])
check("amb kinds next band",
      collections.Counter(amb[a]["amb_name"]
                          for a, _b, _t in anext)
      == {"ambPermit": 36, "ambShould": 11,
          "ambProhib": 12, "ambDuty": 2})

# The generated Lean header still counts this slice inside
# its residual; pin the known gap (integration folds the
# band extension into the generator, this test does not).
lean_head = open(LEAN, encoding="utf-8").read()[:9000]
check("lean header counts 1685/932 adjudicated "
      "extension, residual 0/0 (compiler21 fold-in)",
      "adjudicated extension 1685" in lean_head
      and "+ extension 932" in lean_head
      and "UNADJUDICATED residual" in lean_head
      and "compiler round 21 folds" in lean_head)

# --- main next-band adjudication (136 pairs, 37 groups) --------
MAIN_ADJ = {
    2: ("no silent truncation over physical limits; "
        "canonical Storage/FDEF/CVT accounting is the "
        "complementary judgement side, tape scope/"
        "allocation, Storage management and frame-address "
        "duties different actions", {"C": [469]}),
    4: ("ambiguous input must not silently become an "
        "implementation-dependent result; diagnose-"
        "unspecified Modify input, speedup only on result "
        "match and same-extraction-rule are complementary, "
        "remainder-sign, acceptance-observation, glyph-name "
        "resolution and UPEM-preservation duties different "
        "actions", {"C": [132, 137, 221]}),
    5: ("contour input not inferred from source "
        "declarations; diagnose-unspecified Modify input "
        "is complementary, canonical generation, UPEM "
        "preservation and host-time profile duties "
        "different actions", {"C": [221]}),
    33: ("meta objects must not be stored in TrueType VM "
         "runtime memory; Storage Area management duty "
         "shares only the TrueType word, different action",
         {}),
    92: ("exact rational geometry values, no float "
         "rounding changing order/tie judgement; canonical "
         "resource accounting and exact integer "
         "normalization are different judgement domains, "
         "different actions", {}),
    111: ("coverage must not be decided by control-"
          "polygon approximation; same two duties as 92, "
          "different actions", {}),
    113: ("every critical position considered, no "
          "approximation changing the threshold "
          "conclusion; same two duties as 92, different "
          "actions", {}),
    126: ("alias binding alone is not pair-wide tie "
          "judgement; exact integer normalization shares "
          "only the judgement word, different action", {}),
    138: ("same extraction rule, no re-extraction "
          "changing the result; remainder-sign and "
          "acceptance-observation duties share only the "
          "result word, different actions", {}),
    142: ("finite exact material procedure, no float "
          "error changing the conclusion; same two duties "
          "as 92, different actions", {}),
    149: ("non-affecting undetermined pairs are not a "
          "diagnostic reason; remainder-sign and "
          "acceptance-observation duties different actions",
          {}),
    220: ("Standalone fixed values must not auto-apply "
          "to Modify; fixed scanline X/Y and fixed "
          "execution order share only the fixed word, "
          "different actions", {}),
    229: ("optional choices must not change acceptance/"
          "peak/size/depth/Storage judgements; tape scope, "
          "zero-init, geometry judgement, Storage "
          "management, frame address and integer "
          "normalization duties define their own quantities "
          "and do not grant choice-dependence, different "
          "actions", {}),
    231: ("smaller generation does not accept an "
          "over-canonical program; counting the actual "
          "guard byte length in instruction length is the "
          "complementary accounting side, prep zero-skip, "
          "zero-bytecode, SCANCTRL reissue and canonical "
          "guard replacement duties different actions",
          {"C": [340]}),
    330: ("promoted SHPIX displacement must not be "
          "inline-pushed; coverage threshold duty shares "
          "only the at-least word, different action", {}),
    337: ("Unknown classification and guard insertion "
          "fixed despite interval analysis; helper-internal "
          "guard stack equivalence is a different guard, "
          "different action", {}),
    343: ("subset-restore optimization must not change "
          "the restore sequence or length accounting; "
          "duties share only the said-item word (unit "
          "suffix boundary, edge definition, block scope, "
          "tape parse, angle-bracket split, for scope), "
          "different actions", {}),
    358: ("recursion banned, it destroys the caller's own "
          "Storage slots; tape scope, Storage management "
          "and canonical accounting duties different "
          "actions", {}),
    368: ("unimplemented/mismatched acceptance results "
          "are not success; speedup only on result match "
          "is complementary, remainder-sign and same-"
          "extraction duties different actions",
          {"C": [132]}),
    385: ("zero-division guard must not be duplicated at "
          "call sites; runtime slot read/write guards, "
          "canonical guard replacement and guard-length "
          "accounting are different guards/actions", {}),
    387: ("guard omission must not spread outside "
          "unsafe; same four duties as 385, different "
          "actions", {}),
    416: ("Continuous displacement field must not be "
          "kept whole in Storage; determinism, Storage "
          "management, canonical accounting and host-time "
          "profile duties different actions", {}),
    422: ("Modify introduction must not change reserved "
          "words/EBNF/diagnostic priority; determinism, "
          "canonical generation, runtime write guard, GS "
          "initialization and host-time profile duties "
          "different actions", {}),
    423: ("duplicate marker row of 422; same "
          "adjudication", {}),
    447: ("Phantom Points excluded from Modify "
          "extraction; Storage management duty shares only "
          "the TrueType word, different action", {}),
    463: ("annotations must not change generated bytes; "
          "SCANCTRL reissue, canonical guard replacement, "
          "guard-length accounting and INSTCTRL/shadow "
          "duties different actions", {}),
    467: ("existing code references must not change; the "
          "runtime write guard discarding writes to "
          "existing slots is the complementary protection "
          "side", {"C": [336]}),
    468: ("duplicate marker row of 466; same "
          "adjudication", {"C": [336]}),
    472: ("GS initialization byte sequence fixed to one "
          "canonical form; maintaining 5.2 fixed values "
          "is Standalone scope, scope-disjoint, rest "
          "(coverage, prep zero-skip, asm stack accounting, "
          "zero-bytecode, SCANCTRL reissue, guard "
          "replacement/length, INSTCTRL, stab accounting, "
          "execution order) share only fixed/byte words, "
          "different actions", {"S": [418]}),
    473: ("duplicate marker row of 471; same "
          "adjudication", {"S": [418]}),
    486: ("zero-contour generated payload is not saved/"
          "counted, embedded existing instructions are; "
          "diagnose-unspecified Modify input shares only "
          "the input word, different action", {}),
    488: ("input file is read-only; diagnose-"
          "unspecified, glyph-name resolution in the "
          "input font and UPEM preservation duties read "
          "the input and do not write it, different "
          "actions", {}),
    489: ("duplicate marker row of 487; same "
          "adjudication", {}),
    491: ("on failure delete the temp file, leave no "
          "partial output; temporary-slot duties "
          "(compound assignment, Shift, promoted SHPIX) "
          "share only the temporary word, different "
          "actions", {}),
    492: ("duplicate marker row of 490; same "
          "adjudication", {}),
    497: ("ambiguous extraction must not silently pick "
          "by heuristic; the candidate-merge definition "
          "is the complementary definition side",
          {"C": [117, 118]}),
    507: ("runtime truncation is not normal completion; "
          "remainder-sign and same-extraction duties share "
          "only the result word, different actions", {}),
}

# --- amb next-band adjudication (59 pairs, 13 groups) ----------
# Compiler23 integration: the K05 spec edit adds amb
# segment 59 (raw-asm no-write proof, ambPermit); amb
# indices >= 59 are remapped +1 by segment identity
# (existing pairs move 0, mechanically verified) and
# count pins follow measured values.  Segment-59 pairs
# are adjudicated D in their channel suites
# (reports/compiler23-k08.md).
AMB_ADJ = {
    13: ("saturation is no excuse to permit statically "
         "checkable out-of-range; ambiguous-input and "
         "over-canonical acceptance bans are complementary, "
         "rest share only the reason word (constituent "
         "set, TH067, work limits, undetermined pairs, "
         "AlignToGrid omission, zero-contour extraction, "
         "converse canonical diagnostic, reference "
         "cancellation, composite access, TH032), "
         "different actions", {"C": [4, 231]}),
    16: ("vertical stem pair formation definition; "
         "selector candidate determination (TH004/TH067) "
         "and no-heuristic-pick are complementary, SLOOP "
         "and promoted SHPIX duties share only the "
         "at-least word, different actions",
         {"C": [413, 497]}),
    17: ("HorizontalBar.Middle selection definition; "
         "selector candidate determination and no-"
         "heuristic-pick are complementary",
         {"C": [413, 497]}),
    30: ("subtable order changeable only when coverages "
         "are disjoint; threshold, band-width, Modify-"
         "introduction and existing-reference change bans "
         "are different change actions", {}),
    32: ("optional version allowed only within the "
         "canonical limit and does not change the "
         "canonical value; same change bans as 30, "
         "different actions", {}),
    33: ("DELTAP byte-consumption recommendation note; "
         "annotation-byte and GS-initialization-byte bans "
         "different actions", {}),
    37: ("post Format 2.0 name charset and 1-63 byte "
         "length permitted; canonical-acceptance, "
         "annotation-byte and GS-initialization-byte bans "
         "different actions", {}),
    38: ("glyph-name byte length over 63 is TH043; same "
         "four bans as 37, different actions", {}),
    48: ("select=All completion cannot be guaranteed "
         "(TH238 rationale); canonical resource accounting "
         "and static resource-excess diagnosis are "
         "complementary, Storage management duty different "
         "action", {"C": [469, 506]}),
    49: ("round23: DSIG whose signature count cannot be "
         "determined to be 0 (<8 bytes / unknown version) "
         "is TH070 (inability reading, diagnostic duty); "
         "canonical guard replacement 338 and guard byte-"
         "length accounting 340 share only the byte word, "
         "different actions", {}),
    53: ("uninterpretable embedding is TH070, not "
         "silently discarded; canonical guard replacement "
         "and guard-length accounting share only the byte "
         "word, different actions", {}),
    60: ("compiler23: WS[]-free raw asm proven to write no "
         "Storage slot; physical-limit no-truncation (2) "
         "and optional-choice judgement invariance (229) "
         "share only the Storage word, different "
         "actions", {}),
    67: ("existing CALL unknown MayLeakAsm stopped at "
         "TH073; determinism, canonical generation, "
         "runtime write guard and host-time profile duties "
         "different actions", {}),
    69: ("BMP ascending declaration recommended against "
         "the Format 4 byte limit; same four bans as 37, "
         "different actions", {}),
    # compiler13 integration: group 62 removed -- amb 62
    # no longer contains the at-least word, so its only
    # df9-10 pair (62 x clause 110) no longer exists.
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
check("main next band: every pair adjudicated exactly "
      "once (136 pairs, 37 groups)",
      main_ok and sum(main_cats.values()) == 136,
      f"cats={dict(main_cats)}")
check("amb next band: every pair adjudicated exactly "
      "once (61 pairs, 14 groups)",
      amb_ok and sum(amb_cats.values()) == 61,
      f"cats={dict(amb_cats)}")
check("adjudication categories snapshot main/amb",
      main_cats == {"C": 11, "S": 2, "D": 123}
      and amb_cats == {"C": 8, "D": 53},
      f"{dict(main_cats)} {dict(amb_cats)}")

# Negative controls: the coverage check itself must reject
# a dropped pair and a named clause outside its group, so a
# stale table cannot pass by accident.
drop_ok, drop_cats = adjudicate(
    [(a, b, t) for a, b, t in mnext if b != 507],
    MAIN_ADJ, lambda a, b: b)
drop_ok = drop_ok and sum(drop_cats.values()) == 136
bad_table = dict(MAIN_ADJ)
bad_table[2] = (MAIN_ADJ[2][0], {"C": [468, 999999]})
bad_ok, _ = adjudicate(mnext, bad_table, lambda a, b: b)
check("negative controls: dropped pair and out-of-group "
      "named clause are rejected",
      not drop_ok and not bad_ok)

print(f"RESULT: {count - len(fails)}/{count} PASS, "
      f"{len(fails)} FAIL (FAIL = unadjudicated/stale, not "
      "absorbed; df9-10 band main 136/amb 61 adjudicated, "
      "confirmed contradictions 0 in this slice; "
      "compiler21 folded all adjudicated slices into "
      "the generator (enumerated subset = whole "
      "overflow, header residual 0/0); absence of "
      "contradiction unproven; no GA/freeze declaration)")
sys.exit(1 if fails else 0)
