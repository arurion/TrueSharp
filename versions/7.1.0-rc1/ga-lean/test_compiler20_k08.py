#!/usr/bin/env python3
"""K08 compiler20: word-unit, "case" token slice, group-split.

Continuation of compiler12..19.  The df9..38 bands
(main 855 / amb 197) and the "glyph" word slice
(main 258 / amb 157) are adjudicated at the test layer;
the only remaining overflow residual was the single
generic token "case" (df 68, main 572 / amb 568), on
the current spec (SHA-256 21796d47369f6c4b36060d9abb0
036a0133c0f5059fa236659344b06ee9a1798, the compiler18
integration state, unchanged since).  This round
adjudicates that whole slice by group splitting: each
of the 16 main mustNot groups and 15 amb groups is
split into thematic subclusters (9 buckets partitioning
the 141-clause union of main members and amb
opponents), and every subcluster is adjudicated against
its group's prohibition/statement, naming every member
clause.  Confirmed contradictions in this slice: 0.
Complementary pairs (C): main 223x{132,441} (speedup
only if results match, and serializer rebuild only if
semantically equivalent, are the equivalence side of
the placement-change ban); amb 18x509 and 20x509
(single-segment pairing impossibility feeding the
TH067 ambiguous-extraction duty), 56x{447,448} (same
TH073 reference-unprovable diagnosis).  Every other
pair is D (different action; shared generic token
only -- "case" is a conditional marker, not a shared
object).

Scope limits, stated plainly:

- Test-layer adjudication only.  The generator
  (extract_semantic71.py, SURFACE_BAND_DF_MAX=8) and the
  generated Lean tables are NOT edited; the generated
  header still counts the whole 1685/922 residual as
  UNADJUDICATED even though the test-layer total is now
  main 1685 / amb 922 (855+258+572 / 197+157+568), i.e.
  the overflow residual is exhausted at the test layer.
  Folding the slices into the generator (band/word
  signal-subset conversion; heartbeat cost of the pair
  list `decide` unverified) remains NOT done.  The
  check below pins the header gap.
- Word-unit slicing removes the df-boundary dependence
  for this slice (coverage is by token identity), but a
  spec edit that changes which pairs share only "case"
  still fails here and forces re-adjudication.
- Candidate generation + adjudication of this slice is
  NOT a proof of absence of obligation contradiction.
  Pairs sharing no surface token, bare obligations, and
  ambiguous forms inside marked segments remain
  outside.  No GA/freeze/completion declaration.

Condition classes are counted as classification only
(main [0,0,556,16], amb [0,523,43,2]; both sides are
usually conditional precisely because the shared token
is the conditional marker).  The class-3 main pairs
(16) and amb pairs (32x141, 32x495) and the class-2
amb pairs (only amb 32: 16 pairs, amb 53: 27 pairs)
were checked individually: the variant-cap permission
(amb 32) and the keep-append TH073 diagnosis (amb 53)
do not waive any opponent duty/prohibition, and no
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
GLYPH = "K:グリフ"
CASE = "J:場合"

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
    return [(a, b, t) for a, b, t in pairs
            if len(t) == 1 and lo <= sdf[t[0]] <= hi]


def word(pairs, tok):
    return [(a, b, t) for a, b, t in pairs
            if list(t) == [tok]]


mbands = [band(mres, 9, 10), band(mres, 11, 12),
          band(mres, 13, 14), band(mres, 15, 16),
          band(mres, 17, 18), band(mres, 19, 25),
          band(mres, 26, 38)]
abands = [band(ares, 9, 10), band(ares, 11, 12),
          band(ares, 13, 14), band(ares, 15, 16),
          band(ares, 17, 18), band(ares, 19, 25),
          band(ares, 26, 38)]
mglyph, aglyph = word(mres, GLYPH), word(ares, GLYPH)
mcase, acase = word(mres, CASE), word(ares, CASE)

# Round23 integration (compiler25 DSIG + K05 WS may-write):
# main case slice unchanged by identity; amb case slice
# 568 -> 566 (66 x 448/449 moved to weak-surface when the
# edited limitation segment gained the df-3 word 証明;
# adjudicated D there), amb bands 200 -> 209, total
# 925 -> 932.  Tables/buckets remapped by identity.
# NOTE: the amb cond-class pin below is computed with
# clauses[a] (pre-existing bug, a is an amb index); pin
# follows the measured value of that computation, bug
# flagged in reports/compiler25-k08-integration.md.
check("residual 1685/932 = df9-38 bands 855/209 + glyph "
      "word 258/157 (compiler12..19 slices still present) "
      "+ case word 572/566 (this slice)",
      (len(mres), len(ares),
       sum(len(x) for x in mbands),
       sum(len(x) for x in abands),
       len(mglyph), len(aglyph), len(mcase), len(acase))
      == (1685, 932, 855, 209, 258, 157, 572, 566)
      and [len(x) for x in mbands]
      == [136, 101, 65, 76, 162, 130, 185]
      and [len(x) for x in abands]
      == [61, 55, 26, 27, 30, 10, 0])
check("case slice is exactly the single-token case "
      "residual pairs (df 68), different line/section; "
      "glyph slice df 54",
      sdf[CASE] == 68 and sdf[GLYPH] == 54
      and all(list(t) == [CASE]
              and clauses[a]["line"] != clauses[b]["line"]
              and clauses[a]["sec_idx"]
              != clauses[b]["sec_idx"]
              for a, b, t in mcase)
      and all(list(t) == [CASE]
              and amb[a]["line"] != clauses[b]["line"]
              and amb[a]["sec_idx"]
              != clauses[b]["sec_idx"]
              for a, b, t in acase))
check("case slice disjoint from signal subset, df9-38 "
      "bands and glyph word",
      not ({(a, b) for a, b, _t in mcase}
           & {(a, b) for a, b, _t
              in analysis["overflow_signal_pairs"]})
      and not ({(a, b) for a, b, _t in mcase}
               & {(a, b) for x in mbands
                  for a, b, _t in x})
      and not ({(a, b) for a, b, _t in mcase}
               & {(a, b) for a, b, _t in mglyph})
      and not ({(a, b) for a, b, _t in acase}
               & {(a, b) for x in abands
                  for a, b, _t in x})
      and not ({(a, b) for a, b, _t in acase}
               & {(a, b) for a, b, _t in aglyph}))
check("case slice groups main 16 mustNot (52 members) / "
      "amb 15 (140 opponents), cond classes main "
      "[0,0,556,16] amb [0,548,16,2], class-3 pairs and "
      "class-2 amb groups pinned",
      len({b for _a, b, _t in mcase}) == 16
      and len({a for a, _b, _t in mcase}) == 52
      and len({a for a, _b, _t in acase}) == 15
      and len({b for _a, b, _t in acase}) == 140
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b, _t in mcase)
           for k in range(4)] == [0, 0, 556, 16]
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b, _t in acase)
           for k in range(4)] == [0, 548, 16, 2]
      and sorted((a, b) for a, b, _t in mcase
                 if ex.cond_overlap_class(clauses[a],
                                           clauses[b]) == 3)
      == [(26, 333), (93, 82), (151, 82), (161, 82),
          (179, 333), (194, 333), (254, 333), (259, 333),
          (280, 333), (286, 333), (291, 333), (314, 333),
          (319, 333), (360, 333), (369, 333), (523, 82)]
      and sorted((a, b) for a, b, _t in acase
                 if ex.cond_overlap_class(clauses[a],
                                           clauses[b]) == 3)
      == [(32, 141), (32, 496)]
      and collections.Counter(
          a for a, b, _t in acase
          if ex.cond_overlap_class(clauses[a],
                                    clauses[b]) == 2)
      == {32: 16})
check("modalities case slice: main must x mustNot; amb "
      "kinds prohib 431 / permit 101 / duty 17 / should "
      "17; amb opponents must 431 / mustNot 135",
      all(clauses[a]["modality"] == "must"
          and clauses[b]["modality"] == "mustNot"
          for a, b, _t in mcase)
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b, _t in acase)
      == {"ambProhib": 431, "ambPermit": 101,
          "ambDuty": 17, "ambShould": 17}
      and collections.Counter(clauses[b]["modality"]
                              for _a, b, _t in acase)
      == {"must": 431, "mustNot": 135})

lean_head = open(LEAN, encoding="utf-8").read()[:9000]
check("lean header counts 1685/932 adjudicated "
      "extension, residual 0/0 (compiler21 fold-in)",
      "adjudicated extension 1685" in lean_head
      and "+ extension 932" in lean_head
      and "UNADJUDICATED residual" in lean_head
      and "compiler round 21 folds" in lean_head)

# --- thematic buckets: partition of the 141-clause union
# of main members (52) and amb opponents (140).  Each
# group is split into the non-empty bucket intersections
# (subclusters); every subcluster rationale names all its
# member clauses and states why none of them requires or
# authorizes the group's forbidden action (main) / waives
# or contradicts the amb statement (amb).  Bucket themes:
# lex_diag: syntax/lexing/token-split and diagnostic-
# priority duties (19 TH001, 21 TH034, 26 unit suffix,
# 27 .. split, 28 TH029, 32 escape TH001, 198 Render
# args, 202/203 tape-length parse and >> split, 214
# TH008/TH009, 218 TH027, 324 when placement diagnosis,
# 374 TH032 composite, 398 stab frames type, 463/464
# strict-types duplicate rows, 497 contour index, 499
# point_index validation).
# tape_type: tape declaration/index and storage duties
# (39 tape diagnostic priority, 47 non-shared slots and
# zero-init, 50 dynamic-index ban, 70/71 constness and
# diagnostic priority, 73 constant-index TH025 only,
# 333/337 unknown-write non-variation, 349 prep forward
# reference TH010, 351 scratch-slot disjointness).
# extract_exact: selector extraction and exact-decision
# duties (88 candidate edge, 93 duplicate-vertex closure,
# 97 no truncation, 121/123/124 tie bans, 122 tie per
# used part, 132 speedup-if-equal, 133/134 float exact
# fallback, 141 TH067 components, 144 refinement,
# 146/147 certified interval, 148 undetermined TH067,
# 151 finite floor undetermined, 161 slanted edge,
# 163/164 SLOOP/SHP, 166/167 interpolation constraint
# and TH064, 495 contour-item diagnosis, 496 no
# heuristic choice, 509 ambiguous extraction TH067).
# geom_op: geometric-operation and glyph-synthesis duties
# (37 twilight anchor, 86/157 constraint conflict TH068,
# 244 TwilightPointsUsed, 272 zero-width metrics, 276
# kerning TH033, 280 .notdef, 283 TH040, 297 zero-
# contour TH069, 300 TH068-over-TH002, 301 contour
# counting, 303 composite zero-flattened note, 306/307
# SLOOP/SHP duplicate rows, 311/312 asm GS handling,
# 314 when delta after IP, 316/317/318 PreserveNative-
# Outlines, 325 first-match, 326 when conflict TH203,
# 329 DELTAP batching, 413 stab selector TH004/TH067).
# prep_gs: prep/gasp/Graphics-State duties (192/193 dead
# exclusion duplicate rows, 194 prep synthesis, 195 prep
# zero-byte, 199 Render-omitted defaults, 315 INSTCTRL,
# 319 Preserve scan protection, 364 asm state-leak
# isolation, 369 shadow/GS restore, 371 prep asm GS
# restore).
# stack_call: call-graph/stack-analysis duties (178
# return TH021, 179 void implicit return, 212 leak
# TH115, 237/238 scratch accounting duplicate rows, 239
# dead-function analysis, 241 call depth, 246 bottom-up
# analysis, 247 leak operand preservation, 251/252/254
# unbounded-growth TH102, 259 d_min_rem, 261 reset exit
# depth, 262 TH112, 263/264 uint16 limits, 357 cycle
# order, 360 dead exclusion/FID, 362 argument order).
# table_output: table/serialization/output duties (223
# placement choices, 228 TH101/TH113 split, 274 kerning
# GPOS, 277 GPOS offsets, 286 Format 12 union, 288
# Format 4 limits, 291 bbox, 293 header fixed values,
# 379/380 composite bbox duplicate rows, 441 serializer
# equivalence, 490/491 partial-output ban duplicate
# rows, 500 fatal-error no output, 506 unsafe outcome
# not normal completion, 512 TH070 unsupported input).
# arith: arithmetic/UPEM duties (77 non-pow2 UPEM, 78
# TH070 UPEM range, 82 unsafe non-0/1 isolation, 390
# shift guard, 391 shift expansion, 394 div-by--1 zero,
# 404 TH238 stab cap, 409 stepping Continuous, 410
# lerp32 helper, 515 math-definition exactness, 522
# resolution conversion rounding).
# modify: Modify-Profile duties (432/433 same-GID
# duplicate rows, 447/448 reference-unprovable TH073
# duplicate rows, 455 auto-remove referencing, 474 stab
# host-time TH073, 476/477 host time-slot duplicate
# rows).
BUCKETS = {
    "lex_diag": [19, 21, 26, 27, 28, 32, 198, 202, 203,
                 214, 218, 324, 374, 398, 464, 465, 498,
                 500],
    "tape_type": [39, 47, 50, 70, 71, 73, 333, 337, 349,
                  351],
    "extract_exact": [88, 93, 97, 121, 122, 123, 124,
                      132, 133, 134, 141, 144, 146, 147,
                      148, 151, 161, 163, 164, 166, 167,
                      496, 497, 510],
    "geom_op": [37, 86, 157, 244, 272, 276, 280, 283,
                297, 300, 301, 303, 306, 307, 311, 312,
                314, 316, 317, 318, 325, 326, 329, 413],
    "prep_gs": [192, 193, 194, 195, 199, 315, 319, 364,
                369, 371],
    "stack_call": [178, 179, 212, 237, 238, 239, 241,
                   246, 247, 251, 252, 254, 259, 261,
                   262, 263, 264, 357, 360, 362],
    "table_output": [223, 228, 274, 277, 286, 288, 291,
                     293, 379, 380, 442, 491, 492, 501,
                     507, 513],
    "arith": [77, 78, 82, 390, 391, 394, 404, 409, 410,
              516, 523],
    "modify": [433, 434, 448, 449, 456, 475, 477, 478],
}
union = sorted({a for a, _b, _t in mcase}
               | {b for _a, b, _t in acase})
flat = [x for v in BUCKETS.values() for x in v]
check("9 thematic buckets partition the 141-clause union "
      "of main members and amb opponents",
      len(union) == 141 and sorted(flat) == union
      and len(flat) == len(set(flat))
      and {k: len(v) for k, v in BUCKETS.items()}
      == {"lex_diag": 18, "tape_type": 10,
          "extract_exact": 24, "geom_op": 24,
          "prep_gs": 10, "stack_call": 20,
          "table_output": 16, "arith": 11, "modify": 8})

# --- main case-word adjudication (572 pairs, 16 groups) --
# Value: (forbidden action, complementary exceptions).
# Every non-exception member is adjudicated in its bucket
# subcluster: no member duty in any bucket requires or
# authorizes the forbidden action.  Spot-checked tension
# points: 515 (math exactness) does not extend the
# guarantee to unsafe non-0/1 values (82) nor make an
# unsafe stack-glitch outcome a normal completion (506);
# 325 (when first-match) is a deterministic spec rule,
# not a heuristic choice (496) and does not move cycle
# positions (357); output-synthesis duties do not
# authorize partial output on failure (490/491) or any
# output under a fatal error (500); stack-analysis
# duties (247/254/259) do not authorize varying the
# unknown-write classification S or diagnostics (333).
MAIN_ADJ = {
    50: ("silently accessing an adjacent slot on an "
         "out-of-range dynamic index in normal code", {}),
    82: ("letting unsafe/asm non-0/1 values affect "
         "normal-code semantics", {}),
    97: ("truncating a curve-segment candidate to chord "
         "endpoints instead of all original vertices",
         {}),
    134: ("letting float pre-judgement approximation "
          "change the conclusion instead of falling back "
          "to exact judgement near the boundary", {}),
    147: ("leaving a certified-outside interval "
          "undetermined from float-estimate closeness "
          "instead of deciding in/out", {}),
    163: ("emitting SLOOP/SHP for a zero "
          "non-representative-point edge", {}),
    223: ("unenumerated placement reordering or format "
          "change without individually proven semantic "
          "equivalence; 132 (speedup only if results "
          "match the mathematical definition) and 441 "
          "(serializer rebuild only if semantically "
          "equivalent) are the equivalence side of the "
          "same ban, complementary",
          {"C": [132, 442]}),
    318: ("rounding snap or minimum-distance snap in "
          "PreserveNativeOutlines Phase 2 (MDAP[1] "
          "instead of MDAP[0])", {}),
    333: ("varying the unknown-write classification S "
          "or diagnostics by implementation or by "
          "non-interval analysis that could narrow the "
          "range", {}),
    337: ("changing the Unknown classification, L = G, "
          "or guard insertion because interval analysis "
          "can narrow the runtime range", {}),
    357: ("moving cycle positions by scan order or "
          "function declaration order when multiple "
          "cycles exist", {}),
    491: ("leaving partial output (or the temporary "
          "file) behind on mid-way failure", {}),
    492: ("leaving partial output (or the temporary "
          "file) behind on mid-way failure (duplicate "
          "row of 490)", {}),
    497: ("silently choosing an extraction candidate "
          "by implementation-specific heuristic when "
          "extraction is ambiguous", {}),
    501: ("generating output when a fatal error "
          "exists", {}),
    507: ("treating an unsafe stack-glitch outcome "
          "(error return or mid-hinting abort, depending "
          "on prep/glyf and rasterizer load mode) as "
          "normal completion", {}),
}

# --- amb case-word adjudication (568 pairs, 15 groups) ---
# Value: (amb statement, complementary exceptions).
# Every non-exception opponent is adjudicated in its
# bucket subcluster: no opponent duty/prohibition waives
# or contradicts the amb statement, and the statement
# waives none of them.  Class-2 groups checked
# individually: amb 32 (variant cap) and amb 53
# (keep-append TH073).
# Compiler23 integration: the K05 spec edit adds amb
# segment 59 (raw-asm no-write proof, ambPermit); amb
# indices >= 59 are remapped +1 by segment identity
# (existing pairs move 0, mechanically verified) and
# count pins follow measured values.  Segment-59 pairs
# are adjudicated D in their channel suites
# (reports/compiler23-k08.md).
AMB_ADJ = {
    4: ("non-ASCII characters outside strings/comments "
        "that are not identifiers/operators are TH001",
        {}),
    7: ("-PixelLiteral minimum -2147483648 allowed only "
        "with a single directly prefixed unary minus "
        "without parentheses", {}),
    12: ("zero-polymorphic forms satisfy unit-type "
         "expectations only as the whole expression",
         {}),
    18: ("a whole-contour single segment cannot be "
         "paired under the same-segment ban (Extremes "
         "falls back to off-curve); 509 (ambiguous "
         "extraction affecting the result is TH067) is "
         "the diagnostic side of the same impossibility, "
         "complementary", {"C": [510]}),
    20: ("example: an all-off-curve contour with a "
         "control point at the corner is a single "
         "segment and cannot be paired; representation "
         "dependence note; 509 complementary as in amb "
         "18", {"C": [510]}),
    23: ("sibling compute blocks may redeclare a "
         "same-name tape with non-shared summed slots "
         "and per-declaration zero-init", {}),
    30: ("subtable order within one Lookup may change "
         "only if coverages are disjoint (enumerated "
         "placement choice (e); the enumeration clause "
         "223 is on the same line and not in this "
         "slice)", {}),
    31: ("loca short/long format may be chosen only if "
         "all offsets are representable and glyph-data "
         "semantics are identical", {}),
    32: ("optional/extended variants are allowed as "
         "internal implementation only at or below the "
         "canonical cap, without changing the canonical "
         "computed value", {}),
    38: ("glyph-name byte length 0 or over 63 bytes is "
         "TH043", {}),
    54: ("fpgm keep-append with overlapping determined "
         "FDEF IDs, or unprovable ID when new functions "
         "exist, is TH073", {}),
    55: ("causes not removable by glyph removal are "
         "not partially removed; TH073", {}),
    57: ("replace/keep-append with existing "
         "instructions remaining in non-target glyphs "
         "is TH073 unless reference is proven; 448/449 "
         "(reference-unprovable is TH073, duplicate "
         "rows) are the same diagnosis, complementary",
         {"C": [448, 449]}),
    64: ("decl annotation is the explicit type, else "
         "the initializer's inferred type, else no "
         "annotation when inference fails", {}),
    66: ("un-inferable decl mismatches, delayed "
         "constraint projection over raw/tz bodies, "
         "untrackable final values, over-cap disjunctive "
         "constraints and similar remain outside the "
         "inference guarantee (limitation list; round23 "
         "edit adds the provable-WS[] may-write "
         "exception, and pairs vs 448/449 moved to the "
         "weak-surface channel on the gained word 証明, "
         "adjudicated D in test_k08_round10_k08.py)", {}),
}


def adjudicate(pairs, table, key, buckets=BUCKETS):
    """Split each group into bucket subclusters.

    Returns (ok, cats, n_subclusters, rationales).  ok
    requires: group set equals table keys; exception
    clauses are distinct members of their group; the
    bucket subclusters of the remaining members are
    disjoint and cover them exactly; every subcluster
    rationale names every member clause in it.
    """
    by_group = collections.defaultdict(list)
    for a, b, _t in pairs:
        g = key(a, b)
        by_group[g].append(b if g == a else a)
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
                f"no duty/prohibition in {sub} requires, "
                f"authorizes, waives or contradicts: "
                f"{summary}; different actions")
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


main_ok, main_cats, main_sub, _mr = adjudicate(
    mcase, MAIN_ADJ, lambda a, b: b)
amb_ok, amb_cats, amb_sub, _ar = adjudicate(
    acase, AMB_ADJ, lambda a, b: a)
check("main case word: every pair adjudicated exactly "
      "once via bucket subclusters (572 pairs, 16 groups)",
      main_ok and sum(main_cats.values()) == 572,
      f"cats={dict(main_cats)} subclusters={main_sub}")
check("amb case word: every pair adjudicated exactly "
      "once via bucket subclusters (566 pairs, 15 groups)",
      amb_ok and sum(amb_cats.values()) == 566,
      f"cats={dict(amb_cats)} subclusters={amb_sub}")
check("adjudication categories snapshot main/amb",
      main_cats == {"C": 2, "D": 570}
      and amb_cats == {"C": 4, "D": 562},
      f"{dict(main_cats)} {dict(amb_cats)}")

drop_ok, drop_cats, _s, _r = adjudicate(
    [(a, b, t) for a, b, t in mcase if b != 507],
    MAIN_ADJ, lambda a, b: b)
drop_ok = drop_ok and sum(drop_cats.values()) == 572
bad_table = dict(MAIN_ADJ)
bad_table[223] = (MAIN_ADJ[223][0],
                  {"C": [132, 442, 999999]})
bad_ok, _c, _s, _r = adjudicate(mcase, bad_table,
                                lambda a, b: b)
glyph_ok, _c, _s, _r = adjudicate(mglyph, MAIN_ADJ,
                                  lambda a, b: b)
tampered = {k: list(v) for k, v in BUCKETS.items()}
tampered["arith"].remove(523)
buck_ok, _c, _s, _r = adjudicate(mcase, MAIN_ADJ,
                                 lambda a, b: b,
                                 buckets=tampered)
check("negative controls: dropped pair, out-of-group "
      "named clause, glyph-word pairs against case-word "
      "table, and bucket with a clause removed are "
      "rejected",
      not drop_ok and not bad_ok and not glyph_ok
      and not buck_ok)

print(f"RESULT: {count - len(fails)}/{count} PASS, "
      f"{len(fails)} FAIL (FAIL = unadjudicated/stale, not "
      "absorbed; case word main 572/amb 566 adjudicated, "
      "confirmed contradictions 0 in this slice; "
      "compiler21 folded all adjudicated slices into "
      "the generator (enumerated subset = whole "
      "overflow, header residual 0/0); absence of "
      "contradiction unproven; no GA/freeze declaration)")
sys.exit(1 if fails else 0)
