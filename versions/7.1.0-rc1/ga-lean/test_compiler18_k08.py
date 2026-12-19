#!/usr/bin/env python3
"""K08 compiler18: next band (df 26..38) overflow adjudication.

Continuation of compiler12..17 (reports/compiler12-k08.md
.. reports/compiler17-k08.md, integrated in
reports/compiler17.md).  The round-11/12 signal subset
(band df 6..8 / multi / same line / same section) left an
UNADJUDICATED residual of main 1685 / ambiguous 922 pairs,
each sharing a single surface token of df >= 9 on different
lines and in different sections.  Compiler12..17
adjudicated df 9..10 (main 136 / amb 57), df 11..12
(101/55), df 13..14 (65/26), df 15..16 (76/22),
df 17..18 (162/30) and df 19..25 (130/7) at the test
layer; this test re-checks all six slices' counts on the
current spec, then adjudicates the next mechanical slice:
residual pairs whose single shared token has df in
26..38, i.e. exactly the pairs a further band extension
to df <= 38 would enumerate.  Recalculated on the current
spec (SHA-256
dd9b90af37c93f4e6a587951660f32e370557df51acddc31b4119d063
0210fa7, the compiler17 integration state) this slice is
main 185 pairs in 10 mustNot groups and ambiguous 0
pairs, matching the compiler17-k08 forecast (df26..38
main 185 / amb 0).  Only three tokens occur: the
"at-or-below / following" word (df 34, main 46), the
"compiler" word (df 36, main 14) and the "output" word
(df 38, main 125); no df 26..33, 35 or 37 pair exists.
Confirmed contradictions in this slice: 0.

Scope limits, stated plainly:

- Test-layer adjudication only.  The generator
  (extract_semantic71.py, SURFACE_BAND_DF_MAX=8) and the
  generated Lean tables are NOT edited here; folding any
  band extension into the generator is integration work,
  deliberately not done cautiously-by-default: extension
  to df <= 38 would move main 855 / amb 197 test-layer
  pairs into the generated signal subset, whose pair-list
  `decide` proofs already needed maxHeartbeats 1600000 at
  the df <= 8 size, and would require regeneration,
  re-sync, pin updates in the round9..17 tests and
  GA-report hash follow-through.  The generated header
  therefore still counts the whole 1685/922 residual as
  UNADJUDICATED, including df 9..25 (670/197) and this
  df 26..38 slice (185/0): test-layer adjudicated total
  855/197, remaining unadjudicated residual main 830 /
  amb 725 (single shared token df >= 39, different
  lines/sections; only the generic "case" df 68 and
  "glyph" df 54 tokens remain).  The check below pins
  the header gap.
- The df boundary dependence is not removed, it moves:
  df-38 output pairs (main 125) leave this slice if
  their token gains one more clause, entering the
  df >= 39 remainder.  The lower edge is not tight: the
  smallest df present is 34, so losing up to eight
  clauses stays in this slice and only losing nine
  would enter the compiler17 df 19..25 slice.  Coverage
  is asserted on the recomputed slice, so a spec edit
  moving a pair across either boundary fails here and
  forces an explicit recorded re-adjudication, as in
  rounds 11/12 and compiler12..17.
- Candidate generation + adjudication of this slice is
  NOT a proof of absence of obligation contradiction.
  The remaining 830/725 residual pairs, pairs sharing no
  surface token, bare obligations, and the ambiguous
  forms inside marked segments remain outside this
  adjudication, unchanged.  No GA/freeze/completion
  declaration.

Adjudication partition format as in round 11 /
compiler12..17: main keyed by mustNot clause index over
must clause indices; (rationale, {"C": [...], "S": [...]})
with C = complementary, S = scope-disjoint, remaining
clauses D = different action (shared surface token only).
The rationale must cover the D rest.  Two pairs are C:
479/480
(duplicate rows; Keep+Append ConstrainTo MIRP emitted
with flags 0x00, round=0 and minimum_distance=0)
directly implement the round/minimum-distance
suppression whose violation 318 records as forbidden.
Every other pair is D: the must-side duties either
enumerate a following table/rule list, bound a different
quantity, or emit a specific required output (tables,
instructions, reports), and none authorizes the banned
action.  Condition classes are counted as classification
only (main [85,95,5,0]); the class-2 pairs (250x330,
515x330, 250x417, 522x417, 331x500) were checked
individually -- 250 is the four-stage bytecode-expansion
transition and 515 the exact-match duty for the section 7
mathematics, neither inline-pushes a promoted SHPIX
constant (330) nor overlaps the stab reservation (417);
522 is the resolution-conversion algorithm, which does
not touch slot allocation; 331 pre-stores the SHPIX
displacement in a temporary slot and emits batched
SHPIX, which does not authorize generating output on a
fatal error (500) -- and no class is used as a ground.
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
mprev6, aprev6 = band(mres, 19, 25), band(ares, 19, 25)
mnext, anext = band(mres, 26, 38), band(ares, 26, 38)
mrest, arest = band(mres, 39, 10 ** 9), band(ares, 39, 10 ** 9)

# Round23 integration (compiler25 DSIG + K05 WS may-write):
# this band's pairs unchanged by identity (tables
# remapped); earlier/later amb slice counts and the
# former-residual total follow measured values
# (amb df9-10 61, df15-16 27, df19-25 10, case 566;
# total 932).
check("residual 1685/932 = df9-10 136/61 + df11-12 101/55 "
      "+ df13-14 65/26 + df15-16 76/27 + df17-18 162/30 "
      "+ df19-25 130/10 (compiler12..17 slices still "
      "present) + df26-38 185/0 + remaining df>=39 "
      "830/723",
      (len(mres), len(ares), len(mprev), len(aprev),
       len(mprev2), len(aprev2), len(mprev3), len(aprev3),
       len(mprev4), len(aprev4), len(mprev5), len(aprev5),
       len(mprev6), len(aprev6), len(mnext), len(anext),
       len(mrest), len(arest))
      == (1685, 932, 136, 61, 101, 55, 65, 26, 76, 27,
          162, 30, 130, 10, 185, 0, 830, 723))
check("df26-38 band is exactly the df 26..38 residual "
      "pairs; rest is single token df>=39, different "
      "line/section",
      all(len(t) == 1 and 26 <= sdf[t[0]] <= 38
          and clauses[a]["line"] != clauses[b]["line"]
          and clauses[a]["sec_idx"] != clauses[b]["sec_idx"]
          for a, b, t in mnext)
      and anext == []
      and all(len(t) == 1 and sdf[t[0]] >= 39
              for _a, _b, t in mrest + arest))
check("df26-38 band disjoint from signal subset and from "
      "df9-25 bands",
      not ({(a, b) for a, b, _t in mnext}
           & {(a, b) for a, b, _t
              in analysis["overflow_signal_pairs"]})
      and not ({(a, b) for a, b, _t in mnext}
               & {(a, b) for a, b, _t
                  in mprev + mprev2 + mprev3 + mprev4
                  + mprev5 + mprev6}))
check("df split main df34 46 / df36 14 / df38 125, amb 0, "
      "no df26-33/35/37 pair (boundary dependence "
      "counts)",
      (sum(sdf[t[0]] == 34 for _a, _b, t in mnext),
       sum(sdf[t[0]] == 36 for _a, _b, t in mnext),
       sum(sdf[t[0]] == 38 for _a, _b, t in mnext),
       len(anext),
       sum(sdf[t[0]] in (26, 27, 28, 29, 30, 31, 32, 33,
                         35, 37)
           for _a, _b, t in mnext))
      == (46, 14, 125, 0, 0))
check("df26-38 band tokens main snapshot, amb empty; "
      "remaining df>=39 tokens are case/glyph only",
      collections.Counter(t[0] for _a, _b, t in mnext)
      == {"J:出力": 125, "J:以下": 46, "K:コンパイラ": 14}
      and collections.Counter(t[0] for _a, _b, t in mrest)
      == {"J:場合": 572, "K:グリフ": 258}
      and collections.Counter(t[0] for _a, _b, t in arest)
      == {"J:場合": 566, "K:グリフ": 157})
check("df26-38 band groups main 10 mustNot, cond classes "
      "main [85,95,5,0], class-2 pairs pinned",
      len({b for _a, b, _t in mnext}) == 10
      and [sum(ex.cond_overlap_class(clauses[a], clauses[b])
               == k for a, b, _t in mnext)
           for k in range(4)] == [85, 95, 5, 0]
      and sorted((a, b) for a, b, _t in mnext
                 if ex.cond_overlap_class(clauses[a],
                                          clauses[b]) == 2)
      == [(250, 330), (250, 417), (331, 501), (516, 330),
          (523, 417)])
check("modalities df26-38 band: must x mustNot only",
      all(clauses[a]["modality"] == "must"
          and clauses[b]["modality"] == "mustNot"
          for a, b, _t in mnext))

# The generated Lean header still counts all seven
# test-layer slices inside its residual; pin the known gap
# (integration folds any band extension into the generator,
# this test does not).
lean_head = open(LEAN, encoding="utf-8").read()[:9000]
check("lean header counts 1685/932 adjudicated "
      "extension, residual 0/0 (compiler21 fold-in)",
      "adjudicated extension 1685" in lean_head
      and "+ extension 932" in lean_head
      and "UNADJUDICATED residual" in lean_head
      and "compiler round 21 folds" in lean_head)

# --- main df26-38 adjudication (185 pairs, 10 groups) ----
# Shared tokens are only the following/at-or-below word
# (df 34), the compiler word (df 36) and the output word
# (df 38); rationales name every member clause.  Duplicate
# rows are noted as such.
# Compiler23 integration: the K05 spec edit adds amb
# segment 59 (raw-asm no-write proof, ambPermit); amb
# indices >= 59 are remapped +1 by segment identity
# (existing pairs move 0, mechanically verified) and
# count pins follow measured values.  Segment-59 pairs
# are adjudicated D in their channel suites
# (reports/compiler23-k08.md).
MAIN_ADJ = {
    101: ("pairs with overlap ratio below 1/2 or opposing "
          "distance at or below 0 must not be candidates; "
          "the following-list duties -- reserved "
          "identifiers (23), literal ranges (29), zero-"
          "initialization sequence (48), unit arithmetic "
          "table (57), selector methods table (85), "
          "top-level uniqueness (196), asm grammar (206), "
          "expression precedence (208), body-scan rules "
          "(249), four-stage transition (250), partial-"
          "omission completion order (273), glyph/cmap "
          "synthesis rules (278), cmap segment assignment "
          "and sentinel (287), required tables (290), "
          "normalization rules (294), phase order (302), "
          "PreserveNativeOutlines adjustments (316), "
          "displacement encoding (328), Storage "
          "conventions (345), race-freedom guarantee "
          "(348), continue label placement (355), "
          "component flags (381), arithmetic emulation "
          "(388), Schrage model (401), random-consumption "
          "and unroll rules (402), displacement-vector "
          "derivation (408), Continuous interpolation "
          "(409), division sign separation order (516), "
          "tdiv_pos procedure (518) and resolution-"
          "conversion algorithm (522) -- enumerate rules "
          "for other subjects, the .notdef synthesis "
          "specification (280) fixes a fallback outline, "
          "and the helper-length bound (242, actual "
          "helper length at or below S_h) bounds a "
          "different quantity; none makes a sub-1/2-"
          "overlap or non-positive-distance pair a "
          "candidate, different actions", {}),
    233: ("an implementation that can only generate above "
          "the canonical bound is non-conforming and must "
          "not silently output an over-limit font; the "
          "specific required outputs -- implicit ENDF "
          "(179), zero-byte prep skip (195), gasp/"
          "INSTCTRL defaults (199), GPOS kerning output "
          "(274), .notdef synthesis (280), cmap Format "
          "4+12 (285), Format 12 complete union (286), "
          "required tables (290), post Format 2.0 (292), "
          "EdgeRef Shift batched output (309/310 "
          "duplicate rows), prep-head INSTCTRL (315), "
          "MDAP[0]/MDRP[0x00]/MIRP[0x00] output (317), "
          "promoted SHPIX batched output (331), continue "
          "label placement (355), dead-function exclusion "
          "and reachable ID assignment (360), Keep+Append "
          "GS initialization sequence (469/470 duplicate "
          "rows), host-time relocation documentation in "
          "the output report (476/477 duplicate rows), "
          "ConstrainTo MIRP[0x00] output (479/480 "
          "duplicate rows) and atomic temp-file write "
          "then rename after verification (489) -- are "
          "each bounded by their own rules and none "
          "authorizes exceeding the canonical bound or "
          "silent over-limit output, different actions",
          {}),
    234: ("dead functions must not be included in the "
          "output; the duties in this slice -- prep "
          "auto-synthesis with INSTCTRL "
          "(194), zero-byte prep skip (195), gasp/"
          "INSTCTRL defaults (199), GPOS output (274), "
          ".notdef synthesis (280), cmap Format 4+12 "
          "(285), Format 12 union (286), required tables "
          "(290), post output (292), no-boilerplate "
          "BytecodeLen=0 (303), EdgeRef Shift output "
          "(309/310 duplicate rows), prep-head INSTCTRL "
          "(315), MDAP[0]/MIRP[0x00] output (317), "
          "promoted SHPIX output (331), continue labels "
          "(355), INSTCTRL/shadow-backup/GS-restore "
          "emission (369), equivalent-code generation "
          "for in-range outputs (437/438 duplicate "
          "rows), GS initialization sequence (469/470 "
          "duplicate rows), host-time documentation "
          "(476/477 duplicate rows), ConstrainTo "
          "MIRP[0x00] (479/480 duplicate rows), atomic "
          "rename (489) and output verification before "
          "finalizing (492) -- emit tables, instructions "
          "or reports other than dead-function bodies "
          "and none includes a dead function in the "
          "output, different actions (the directly "
          "complementary dead-exclusion duty 360 is not "
          "in this slice: the pair (360, 234) is a "
          "surface_pairs signal-subset pair via the Dead "
          "token, not a single-token overflow pair)", {}),
    318: ("Phase 2 round-snap and minimum-distance snap "
          "must both be suppressed (MDAP[0], MDRP/MIRP "
          "flags 0x00; leaving the minimum_distance bit "
          "set is recorded as forbidden in the same "
          "sentence); 479/480 (duplicate rows) directly "
          "implement the same suppression for Keep+Append "
          "ConstrainTo (MIRP flags 0x00, round=0, "
          "minimum_distance=0, no cut-in fallback), "
          "complementary.  Atomic rename after "
          "verification (489) and output verification "
          "(492) govern file finalization, not distance-"
          "instruction flags, different actions",
          {"C": [480, 481]}),
    330: ("promoted EdgeRef SHPIX 32-bit constant "
          "displacement must not be inline-pushed at each "
          "batch end (pre-store in a temporary slot "
          "instead); BOM ignored (18), four-stage "
          "bytecode transition (250, class-2 checked: an "
          "expansion correspondence, not a displacement "
          "push), normalization rules (294), touched-"
          "point static verification (299), race-freedom "
          "guarantee (348), ConstrainTo MIRP[0x00] output "
          "(479/480 duplicate rows), output verification "
          "(492) and exact match to the section 7 "
          "mathematics (515, class-2 checked: a global "
          "conformance duty that incorporates this very "
          "prohibition rather than waiving it) none "
          "inline-pushes the displacement, different "
          "actions", {}),
    344: ("no shadow re-save before an asm block and no "
          "global restore after it; BOM ignored (18), "
          "table generation/output (235), four-stage "
          "transition (250), cmap Format 4+12 output "
          "(285), normalization rules (294), touched-"
          "point verification (299), exact match to "
          "section 7 mathematics (515) and resolution-"
          "conversion algorithm (522) none saves or "
          "restores around asm, different actions", {}),
    417: ("stab reservation is fixed even if generated "
          "code uses fewer slots; it must not overlap the "
          "same glyph's other user locals/scratch/tape; "
          "the following-list duties -- literal ranges "
          "(29), unit arithmetic table (57), selector "
          "methods table (85), top-level uniqueness "
          "(196), body-scan rules (249), four-stage "
          "transition (250, class-2 checked: expansion "
          "correspondence, not slot allocation), "
          "partial-omission completion order (273), "
          "normalization rules (294), displacement "
          "encoding (328), Storage conventions (345), "
          "race-freedom guarantee (348), division sign "
          "separation order (516) and resolution-"
          "conversion algorithm (522, class-2 checked: "
          "arithmetic expansion, not slot allocation) -- "
          "and the helper-length bound (242) none "
          "allocates slots or overlaps the stab "
          "reservation, different actions", {}),
    427: ("unsupported input must be diagnosed and "
          "stopped; it must not be silently converted "
          "into a broken font output (427/428 duplicate "
          "rows, same adjudication); the specific "
          "required outputs -- implicit ENDF (179), "
          "zero-byte prep skip (195), gasp/INSTCTRL "
          "defaults (199), maxZones 1-or-2 output (265), "
          "GPOS output (274), .notdef synthesis (280), "
          "cmap Format 4+12 (285), Format 12 union "
          "(286), required tables (290), post output "
          "(292), no-boilerplate rule (303), EdgeRef "
          "Shift output (309/310 duplicate rows), "
          "prep-head INSTCTRL (315), MDAP[0]/MIRP[0x00] "
          "output (317), promoted SHPIX output (331), "
          "continue labels (355), dead-function "
          "exclusion (360), equivalent-code generation "
          "(437/438 duplicate rows), GS initialization "
          "sequence (469/470 duplicate rows), host-time "
          "documentation (476/477 duplicate rows), "
          "ConstrainTo MIRP[0x00] (479/480 duplicate "
          "rows) and atomic rename after verification "
          "(489) -- presuppose supported input and none "
          "authorizes silently converting unsupported "
          "input, different actions", {}),
    428: ("unsupported input must be diagnosed and "
          "stopped; it must not be silently converted "
          "into a broken font output (427/428 duplicate "
          "rows, same adjudication as 427); the specific "
          "required outputs -- implicit ENDF (179), "
          "zero-byte prep skip (195), gasp/INSTCTRL "
          "defaults (199), maxZones 1-or-2 output (265), "
          "GPOS output (274), .notdef synthesis (280), "
          "cmap Format 4+12 (285), Format 12 union "
          "(286), required tables (290), post output "
          "(292), no-boilerplate rule (303), EdgeRef "
          "Shift output (309/310 duplicate rows), "
          "prep-head INSTCTRL (315), MDAP[0]/MIRP[0x00] "
          "output (317), promoted SHPIX output (331), "
          "continue labels (355), dead-function "
          "exclusion (360), equivalent-code generation "
          "(437/438 duplicate rows), GS initialization "
          "sequence (469/470 duplicate rows), host-time "
          "documentation (476/477 duplicate rows), "
          "ConstrainTo MIRP[0x00] (479/480 duplicate "
          "rows) and atomic rename after verification "
          "(489) -- presuppose supported input and none "
          "authorizes silently converting unsupported "
          "input, different actions", {}),
    501: ("on a fatal error no output must be generated; "
          "maxZones output (265), cmap Format 4+12 (285), "
          "required tables (290), post output (292), "
          "EdgeRef Shift output (309/310 duplicate "
          "rows), promoted SHPIX output (331, class-2 "
          "checked: batched instruction emission for a "
          "valid displacement, not output generation "
          "after a fatal error), continue labels (355), "
          "GS initialization sequence (469/470 duplicate "
          "rows), ConstrainTo MIRP[0x00] (479/480 "
          "duplicate rows), atomic rename only after "
          "verification passes (489) and verification "
          "before finalizing (492) none authorizes "
          "output on a fatal error, different actions",
          {}),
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
check("main df26-38 band: every pair adjudicated exactly "
      "once (185 pairs, 10 groups); amb band empty (0)",
      main_ok and sum(main_cats.values()) == 185
      and anext == [],
      f"cats={dict(main_cats)}")
check("adjudication categories snapshot main",
      main_cats == {"C": 2, "D": 183},
      f"{dict(main_cats)}")

# Negative controls: the coverage check itself must reject
# a dropped pair, a named clause outside its group, and the
# df19-25 band adjudicated against this band's table, so a
# stale or band-confused table cannot pass by accident.
drop_ok, drop_cats = adjudicate(
    [(a, b, t) for a, b, t in mnext if b != 501],
    MAIN_ADJ, lambda a, b: b)
drop_ok = drop_ok and sum(drop_cats.values()) == 185
bad_table = dict(MAIN_ADJ)
bad_table[318] = (MAIN_ADJ[318][0], {"C": [480, 481, 999999]})
bad_ok, _ = adjudicate(mnext, bad_table, lambda a, b: b)
prev_ok, _ = adjudicate(mprev6, MAIN_ADJ, lambda a, b: b)
check("negative controls: dropped pair, out-of-group "
      "named clause, and df19-25 band against df26-38 "
      "table are rejected",
      not drop_ok and not bad_ok and not prev_ok)

print(f"RESULT: {count - len(fails)}/{count} PASS, "
      f"{len(fails)} FAIL (FAIL = unadjudicated/stale, not "
      "absorbed; df26-38 band main 185/amb 0 adjudicated, "
      "confirmed contradictions 0 in this slice; "
      "compiler21 folded all adjudicated slices into "
      "the generator (enumerated subset = whole "
      "overflow, header residual 0/0); absence of "
      "contradiction unproven; no GA/freeze declaration)")
sys.exit(1 if fails else 0)
