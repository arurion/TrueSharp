#!/usr/bin/env python3
"""K08 compiler16: next band (df 17..18) overflow adjudication.

Continuation of compiler12/13/14/15 (reports/compiler12-k08.md,
reports/compiler13-k08.md, reports/compiler14-k08.md,
reports/compiler15-k08.md).  The round-11/12 signal subset
(band df 6..8 / multi / same line / same section) left an
UNADJUDICATED residual of main 1685 / ambiguous 922 pairs,
each sharing a single surface token of df >= 9 on different
lines and in different sections.  Compiler12 adjudicated
the df 9..10 slice at the test layer (main 136 / amb 57),
compiler13 df 11..12 (101/55), compiler14 df 13..14
(65/26) and compiler15 df 15..16 (76/22); this test
re-checks all four slices' counts on the current spec,
then adjudicates the next mechanical slice: residual pairs
whose single shared token has df 17 or 18, i.e. exactly the
pairs a further band extension to df <= 18 would enumerate.
Recalculated on the current spec (SHA-256
34b1017c8cc5ba7cece6e4362a018ef173cc20b79050e1269fcc1dcdb2
0fa72c, unchanged since compiler13/14 integration) this
slice is main 162 pairs in 32 mustNot groups and ambiguous
30 pairs in 12 amb groups, matching the compiler15-k08
forecast (162/30).  Confirmed contradictions in this slice: 0.

Scope limits, stated plainly:

- Test-layer adjudication only.  The generator
  (extract_semantic71.py, SURFACE_BAND_DF_MAX=8) and the
  generated Lean tables are NOT edited here; folding any
  band extension into the generator is integration work,
  deliberately not done cautiously-by-default: extension
  to df <= 18 would move main 540 / amb 190 test-layer
  pairs into the generated signal subset, whose pair-list
  `decide` proofs already needed maxHeartbeats 1600000 at
  the df <= 8 size, and would require regeneration,
  re-sync, pin updates in the round9..15 tests and
  GA-report hash follow-through.  The generated header
  therefore still counts the whole 1685/922 residual as
  UNADJUDICATED, including df 9..10 (136/57), df 11..12
  (101/55), df 13..14 (65/26), df 15..16 (76/22) and this
  df 17..18 slice (162/30): test-layer adjudicated total
  540/190, remaining unadjudicated residual main 1145 /
  amb 732 (single shared token df >= 19, different
  lines/sections).  The check below pins the header gap.
- The df boundary dependence is not removed, it moves:
  df-18 pairs (main 43 / amb 22) leave this slice if their
  token gains one more clause, and df-17 pairs (main 119 /
  amb 8) would enter the compiler15 df 15..16 slice if
  their token loses one.  Coverage is asserted on the
  recomputed slice, so a spec edit moving a pair across
  either boundary fails here and forces an explicit
  recorded re-adjudication, as in rounds 11/12 and
  compiler12/13/14/15.
- Candidate generation + adjudication of this slice is NOT
  a proof of absence of obligation contradiction.  The
  remaining 1145/732 residual pairs, pairs sharing no
  surface token, bare obligations, and the ambiguous forms
  inside marked segments remain outside this adjudication,
  unchanged.  No GA/freeze/completion declaration.

Adjudication partition format as in round 11 /
compiler12/13/14/15: main keyed by mustNot clause index
over must clause indices, ambiguous keyed by amb index over
main clause indices; (rationale, {"C": [...], "S": [...]})
with C = complementary, S = scope-disjoint, remaining
clauses D = different action (shared surface token only).
The rationale must cover the D rest.  Condition classes
are counted as classification only (main [85,74,3,0],
amb [15,14,1,0]); the class-2 pairs (main 250x318,
432/433x417; amb 30x417) were checked individually --
their lexical condition overlap is the generic token
itself (applicability / sameness wording), not a shared
condition on the same action -- and no class is used as
a ground.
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
mnext, anext = band(mres, 17, 18), band(ares, 17, 18)
mrest, arest = band(mres, 19, 10 ** 9), band(ares, 19, 10 ** 9)

# Round23 integration (compiler25 DSIG + K05 WS may-write):
# this band's pairs unchanged by identity (tables
# remapped); earlier/later amb slice counts and the
# former-residual total follow measured values
# (amb df9-10 61, df15-16 27, df19-25 10, case 566;
# total 932).
check("residual 1685/932 = df9-10 136/61 + df11-12 101/55 "
      "+ df13-14 65/26 + df15-16 76/27 (compiler12/13/14/15 "
      "slices still present) + df17-18 162/30 + remaining "
      "df>=19 1145/733",
      (len(mres), len(ares), len(mprev), len(aprev),
       len(mprev2), len(aprev2), len(mprev3), len(aprev3),
       len(mprev4), len(aprev4), len(mnext), len(anext),
       len(mrest), len(arest))
      == (1685, 932, 136, 61, 101, 55, 65, 26, 76, 27,
          162, 30, 1145, 733))
check("df17-18 band is exactly the df 17/18 residual "
      "pairs; rest is single token df>=19, different "
      "line/section",
      all(len(t) == 1 and sdf[t[0]] in (17, 18)
          and clauses[a]["line"] != clauses[b]["line"]
          and clauses[a]["sec_idx"] != clauses[b]["sec_idx"]
          for a, b, t in mnext)
      and all(len(t) == 1 and sdf[t[0]] in (17, 18)
              and amb[a]["line"] != clauses[b]["line"]
              and amb[a]["sec_idx"] != clauses[b]["sec_idx"]
              for a, b, t in anext)
      and all(len(t) == 1 and sdf[t[0]] >= 19
              for _a, _b, t in mrest + arest))
check("df17-18 band disjoint from signal subset and from "
      "df9-10, df11-12, df13-14 and df15-16 bands",
      not ({(a, b) for a, b, _t in mnext}
           & {(a, b) for a, b, _t
              in analysis["overflow_signal_pairs"]})
      and not ({(a, b) for a, b, _t in anext}
               & {(a, b) for a, b, _t
                  in amb_an["overflow_signal_pairs"]})
      and not ({(a, b) for a, b, _t in mnext}
               & {(a, b) for a, b, _t
                  in mprev + mprev2 + mprev3 + mprev4})
      and not ({(a, b) for a, b, _t in anext}
               & {(a, b) for a, b, _t
                  in aprev + aprev2 + aprev3 + aprev4}))
check("df split main 119/43, amb 8/22 (df17/df18 boundary "
      "dependence counts)",
      (sum(sdf[t[0]] == 17 for _a, _b, t in mnext),
       sum(sdf[t[0]] == 18 for _a, _b, t in mnext),
       sum(sdf[t[0]] == 17 for _a, _b, t in anext),
       sum(sdf[t[0]] == 18 for _a, _b, t in anext))
      == (119, 43, 8, 22))
check("df17-18 band tokens main/amb snapshot",
      collections.Counter(t[0] for _a, _b, t in mnext)
      == {"J:適用": 39, "J:同一": 36, "K:コード": 33,
          "J:頂点": 19, "J:一致": 17, "A:Profile": 11,
          "K:ビット": 3, "K:ブロック": 3, "A:OpenType": 1}
      and collections.Counter(t[0] for _a, _b, t in anext)
      == {"J:同一": 16, "K:ブロック": 5, "J:頂点": 4,
          "J:適用": 3, "K:ビット": 1, "K:コード": 1})
check("df17-18 band groups main 32 mustNot / amb 12, "
      "cond classes main [85,74,3,0] amb [15,14,1,0]",
      len({b for _a, b, _t in mnext}) == 32
      and len({a for a, _b, _t in anext}) == 12
      and [sum(ex.cond_overlap_class(clauses[a], clauses[b])
               == k for a, b, _t in mnext)
           for k in range(4)] == [85, 74, 3, 0]
      and [sum(ex.cond_overlap_class(amb[a], clauses[b])
               == k for a, b, _t in anext)
           for k in range(4)] == [15, 14, 1, 0])
check("amb kinds and clause modalities df17-18 band",
      collections.Counter(amb[a]["amb_name"]
                          for a, _b, _t in anext)
      == {"ambPermit": 25, "ambProhib": 3, "ambShould": 2}
      and collections.Counter(clauses[b]["modality"]
                              for _a, b, _t in anext)
      == {"mustNot": 27, "must": 3}
      and all(clauses[a]["modality"] == "must"
              and clauses[b]["modality"] == "mustNot"
              for a, b, _t in mnext))

# The generated Lean header still counts all five test-layer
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

# --- main df17-18 adjudication (162 pairs, 32 groups) ------
# Shared generic tokens (applicability/sameness/code/vertex/
# agreement/Profile/bit/block/OpenType); D rationales name
# every member clause.  Duplicate rows are noted as such.
MAIN_ADJ = {
    7: ("Standalone Profile UPEM must be 2048, no silent "
        "conversion/rounding; scope-disjoint are the Modify "
        "Profile duties (direct-Program-API guard replacement "
        "338, out-of-scope Modify input diagnosed and stopped "
        "425/426 duplicate rows) -- Modify scope, none converts "
        "a Standalone UPEM value",
        {"S": [338, 425, 426]}),
    10: ("onCurve omission must not be read as on-curve; "
         "stab vertex displacement-vector derivation (408) "
         "does not supply onCurve, different action", {}),
    50: ("out-of-range dynamic index must not silently access "
         "an adjacent slot in ordinary code; overflow-safe "
         "equivalent-code generation (76, 437/438 duplicate "
         "rows), Keep+Append allocation base (465), canonical "
         "Graphics-State initialization before True# code "
         "(469/470 duplicate rows) and diagnostic-code "
         "table/body agreement (503, a different sense of "
         "code) none permits adjacent-slot access, different "
         "actions", {}),
    82: ("non-0/1 values from unsafe/asm are out of guarantee "
         "and must not affect ordinary-code semantics; "
         "diagnostic-code agreement (503) is a different "
         "sense of code, different action", {}),
    84: ("non-0/1 must not be generated in ordinary code; "
         "PreserveNativeOutlines deterministic codegen "
         "adjustment (316), Graphics-State initialization "
         "(469/470 duplicate rows) and diagnostic-code "
         "agreement (503) none generates a non-0/1 ordinary "
         "value, different actions", {}),
    94: ("a candidate edge containing one vertex of a group "
         "contains the whole group; edge sorting must not tear "
         "same-coordinate vertices apart; contour/vertex "
         "input requirements (8/9), EdgeRef Shift batching "
         "(309/310 duplicate rows), MDAP[0] touch-state "
         "preservation (317), prep Graphics-State handling "
         "(369) and stab displacement derivation (408) define "
         "their own vertex handling and none tears a group, "
         "different actions", {}),
    95: ("non-consecutive / cross-contour same-coordinate "
         "vertices and duplicate contours are distinct "
         "physical vertices, not to be merged on coordinate "
         "agreement alone; the agreement duties (determinism "
         "3, remainder sign 65, assignment type match 189, "
         "merge-point stack-depth agreement 210, header fixed "
         "values 293, shadow-slot ordering 332, diagnostic-"
         "code agreement 503, mathematical-behaviour match "
         "515) agree other quantities, different actions", {}),
    99: ("even for slanted edges the constituent-vertex set "
         "must not change because original coordinates do not "
         "agree axis-wise; same agreement duties as 95 "
         "(3/65/189/210/293/332/503/515) plus GlyphID "
         "assignment order (282) none changes a constituent "
         "set, different actions", {}),
    106: ("candidate edges sharing a corner vertex is normal; "
          "only sharing between the two boundaries of a pair "
          "is banned; contour/vertex input (8/9), EdgeRef "
          "Shift (309/310 duplicate rows), MDAP[0] (317), "
          "prep Graphics State (369) and stab displacement "
          "(408) none bans corner sharing, different actions",
          {}),
    138: ("verification and generation paths must use the same "
          "extraction rule; generation must not re-extract "
          "from a selector name and change the verified "
          "constituent vertices; sameness duties (sibling-"
          "compute tape non-shared allocation 47, canonical "
          "generation bound 230, header fixed values 293, "
          "guard allowed-set identity 336, integrated call-"
          "graph frame offsets 347, Schrage step model 401, "
          "same-GID multiple designation 432/433 duplicate "
          "rows) are other sameness, different actions", {}),
    149: ("undetermined pairs that do not change the "
          "constituent set / do not affect selection must not "
          "be a diagnostic reason; same sameness duties as "
          "138 (47/230/293/336/347/401/432/433) plus atomic "
          "rename within the same directory (489) none makes "
          "such a pair a diagnostic reason, different actions",
          {}),
    159: ("Outer.AlignToGrid integration only against the "
          "same pair's ConstrainTo / StemPair.AlignToGrid, "
          "not omitted because another pair has ConstrainTo; "
          "canonical bound (230), guard set identity (336), "
          "same-GID designation (432/433 duplicate rows) and "
          "same-directory atomic rename (489) are other "
          "sameness, different actions", {}),
    163: ("zero non-representative points: no SLOOP/SHP "
          "output at all; stab displacement derivation (408) "
          "emits no SHP, different action", {}),
    211: ("path-dependent stack depth must not be left "
          "silently in generated code; PreserveNativeOutlines "
          "codegen adjustment (316) and diagnostic-code "
          "agreement (503) none leaves such a depth, "
          "different actions", {}),
    220: ("Standalone defaults (UPEM 2048, fixed name, OS/2) "
          "must not be auto-applied to a Modify input font; "
          "zero-polymorphism applying only to comparison "
          "evaluation (67) and the slanted-edge rule applying "
          "likewise (161) apply other rules, different "
          "actions", {}),
    222: ("physical-placement choice must not change "
          "acceptance, resource-limit diagnostics or generated-"
          "code semantics; PreserveNativeOutlines deterministic "
          "adjustment (316, attribute-driven, not a placement "
          "choice), Graphics-State initialization (469/470 "
          "duplicate rows) and diagnostic-code agreement "
          "(503) none makes semantics placement-dependent, "
          "different actions", {}),
    318: ("Phase 2 uses MDAP[0], not MDAP[1] grid rounding / "
          "minimum-distance snap; arithmetic-shift floor (66), "
          "zero-polymorphism scope (67), short-circuit "
          "four-stage transitions (250, class-2 lexical "
          "overlap checked: applicability wording only), "
          "OpenType race-freedom guarantee (348), frame-"
          "interval trunc/mod (400) and stab displacement "
          "(408) none reintroduces rounding/snap, different "
          "actions", {}),
    330: ("EdgeRef SHPIX 32-bit constant displacement must not "
          "be inline-pushed at each batch end; arithmetic-"
          "shift bit semantics (66) is a different bit rule, "
          "different action", {}),
    344: ("no shadow re-save / global restore around an asm "
          "block; structured IF/ELSE/EIF block expansion (373) "
          "is a different block, different action", {}),
    350: ("same-name global/function declaration and shadowing "
          "are banned, including in nested blocks; IF/ELSE/EIF "
          "block expansion (373) does not permit shadowing, "
          "different action", {}),
    382: ("composite glyphs: direct geometry selectors, when "
          "and stab are banned (no direct contour/vertices); "
          "off-curve candidate-edge rule (88), IF/ELSE/EIF "
          "expansion (373) and stab displacement derivation "
          "(408) define vertex handling elsewhere and none "
          "permits direct access in a composite glyph, "
          "different actions", {}),
    387: ("guard omission inside unsafe must not spread to "
          "ordinary code outside; equivalent-code generation "
          "(437/438 duplicate rows), Keep+Append allocation "
          "base (465) and diagnostic-code agreement (503) "
          "none spreads the omission, different actions", {}),
    416: ("Continuous fields are generated by parallel RNG per "
          "vertex; the whole displacement field must not be "
          "retained in Storage; off-curve candidate-edge rule "
          "(88) retains nothing, different action", {}),
    417: ("reserved slot count is fixed even if generated code "
          "uses fewer; must not overlap the same glyph's other "
          "user locals/scratch/tape; candidate-pair merging "
          "(117/118 duplicate rows, merging stem candidates, "
          "not slots), same extraction rule (137), same-GID "
          "designation (432/433 duplicate rows, class-2 "
          "lexical overlap checked: sameness wording only), "
          "same-directory rename (489) and diagnostic-code "
          "agreement (503) none overlaps reserved slots, "
          "different actions", {}),
    419: ("Modify Profile processing must not apply the 5.2 "
          "fixed values; scope-disjoint is the Standalone "
          "UPEM=2048 duty (6, Standalone scope only); rest "
          "apply other rules (zero-polymorphism boundary "
          "58/67, overflow-safe algorithm 76, slanted-edge "
          "rule 161, asm lexer relaxation 204, MayLeakAsm "
          "operand handling 247, short-circuit transitions "
          "250, composite-glyph inapplicability 303, INSTCTRL "
          "issuance 315, MDAP[0] 317, when first-match 325), "
          "none applies 5.2 fixed values to Modify, different "
          "actions",
          {"S": [6]}),
    420: ("duplicate row of 419 (same segment); same "
          "adjudication",
          {"S": [6]}),
    424: ("Modify tape follows the same rules (sibling-compute "
          "non-shared allocation, hierarchical zero-init not "
          "replaceable by a backward-jump loop, Safe clamp / "
          "unsafe-local clamp omission applied as-is); zero-"
          "polymorphism scope (67), candidate merging "
          "(117/118 duplicate rows), same extraction rule "
          "(137), slanted-edge rule (161), canonical bound "
          "(230), short-circuit transitions (250), guard set "
          "identity (336), same-GID designation (432/433 "
          "duplicate rows) and same-directory rename (489) "
          "none replaces zero-init with a loop or changes "
          "tape rules, different actions", {}),
    444: ("head.unitsPerEm and original metadata must not be "
          "overwritten with Standalone fixed values; Modify "
          "guard replacement (338) and out-of-scope Modify "
          "diagnosis (425/426 duplicate rows) none overwrites "
          "metadata, different actions", {}),
    445: ("duplicate row of 443 (same segment); same "
          "adjudication", {}),
    458: ("passed-in functions are all output targets "
          "regardless of reachability; source-path dead-"
          "function exclusion (5.2) does not apply; the "
          "applicability duties (58/67 zero-polymorphism, 76 "
          "overflow algorithm, 161 slanted edge, 204 asm "
          "lexer, 247 MayLeakAsm, 250 short-circuit, 303 "
          "composite inapplicability, 315 INSTCTRL, 317 "
          "MDAP[0], 325 when first-match) none is the dead-"
          "function exclusion, different actions", {}),
    467: ("existing code's reference targets must not be "
          "changed; overflow-safe equivalent code (76), "
          "PreserveNativeOutlines adjustment (316, generated "
          "code for the attributed glyph, not existing-code "
          "reference targets), equivalent-code generation "
          "(437/438 duplicate rows) and diagnostic-code "
          "agreement (503) none retargets existing code, "
          "different actions", {}),
    468: ("duplicate row of 466 (same segment); same "
          "adjudication", {}),
}

# --- amb df17-18 adjudication (30 pairs, 12 groups) ---------
# Compiler23 integration: the K05 spec edit adds amb
# segment 59 (raw-asm no-write proof, ambPermit); amb
# indices >= 59 are remapped +1 by segment identity
# (existing pairs move 0, mechanically verified) and
# count pins follow measured values.  Segment-59 pairs
# are adjudicated D in their channel suites
# (reports/compiler23-k08.md).
AMB_ADJ = {
    6: ("literal 2147483648 permitted only directly after a "
        "single unary minus (for -2^31); bool arithmetic / "
        "binary bit-operation ban TH104 (61) is a different "
        "bit rule and is not waived, different action", {}),
    11: ("strings are only for declaration/command arguments, "
         "not general expressions or asm blocks; IF/ELSE/EIF "
         "block expansion (373) does not permit strings in "
         "asm, different action", {}),
    22: ("var/val/tape/parameter must not be declared with a "
         "function name (TH011), including in inner blocks; "
         "IF/ELSE/EIF expansion (373) does not permit it, "
         "different action", {}),
    23: ("sibling compute blocks may redeclare a same-name "
         "tape, slots non-shared, zero-init per declaration; "
         "same-extraction rule (138), undetermined-pair "
         "diagnostic ban (149) and degenerate-constraint "
         "TH068/TH064 (169) are other sameness and none bans "
         "the redeclaration, different actions", {}),
    24: ("empty blocks are permitted (zero elements); "
         "zero-width metrics/rsb rule (272), topology/when "
         "placement legality (304, permission is element "
         "count only, an empty when inside compute is still "
         "misplaced) and asm save/restore ban (344) are not "
         "waived by empty-block permission, different "
         "actions", {}),
    25: ("ClearType v40 subpixel smoothing is maintained; "
         "candidate-edge group tearing ban (94) and corner-"
         "sharing clarification (106) are vertex-extraction "
         "rules, different actions", {}),
    27: ("GlyphMember includes AssignStmt/StabBlock/AsmBlock, "
         "so glyph-level reassignment and unsafe/stab forms "
         "are permitted; Modify 5.2-fixed-value ban (419/420 "
         "duplicate rows) and dead-function-exclusion "
         "inapplicability (457) are not waived by that "
         "permission, different actions", {}),
    30: ("subtable order within a Lookup may change only when "
         "coverages are disjoint; sameness duties (same "
         "extraction 138, undetermined-pair ban 149, same-"
         "pair AlignToGrid 159, degenerate constraint 169, "
         "duplicate-declaration ban 197, reserved-slot "
         "overlap ban 417 -- class-2 lexical overlap checked: "
         "sameness wording only -- and Modify tape sameness "
         "424) none permits reordering overlapping subtables, "
         "different actions", {}),
    31: ("loca short/long form may be chosen only when all "
         "offsets are representable and glyph-data semantics "
         "are identical; same-extraction rule (138) and "
         "degenerate-constraint rule (169) are other sameness, "
         "different actions", {}),
    41: ("mutually exclusive function chains may share/reuse "
         "the same FrameBase offset slots; candidate tie-break "
         "ban / identical-constituent merging (121), same-"
         "extraction rule (138), undetermined-pair ban (149) "
         "and degenerate-constraint rule (169) none bans "
         "sharing between chains that cannot be simultaneously "
         "active, different actions", {}),
    47: ("multi-vertex glyphs are recommended RandomSinglePoint "
         "etc. against the instruction cap; candidate-edge "
         "group tearing ban (94) and corner-sharing "
         "clarification (106) are not waived by the "
         "recommendation, different actions", {}),
    48: ("TH238 StabAllInstructionCapRisk is registered; "
         "complementary is diagnostic-code table/body "
         "agreement (503), which the registration must "
         "satisfy",
         {"C": [504]}),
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
check("main df17-18 band: every pair adjudicated exactly "
      "once (162 pairs, 32 groups)",
      main_ok and sum(main_cats.values()) == 162,
      f"cats={dict(main_cats)}")
check("amb df17-18 band: every pair adjudicated exactly "
      "once (30 pairs, 12 groups)",
      amb_ok and sum(amb_cats.values()) == 30,
      f"cats={dict(amb_cats)}")
check("adjudication categories snapshot main/amb",
      main_cats == {"S": 5, "D": 157}
      and amb_cats == {"C": 1, "D": 29},
      f"{dict(main_cats)} {dict(amb_cats)}")

# Negative controls: the coverage check itself must reject
# a dropped pair, a named clause outside its group, and the
# df15-16 band adjudicated against this band's table, so a
# stale or band-confused table cannot pass by accident.
drop_ok, drop_cats = adjudicate(
    [(a, b, t) for a, b, t in mnext if b != 468],
    MAIN_ADJ, lambda a, b: b)
drop_ok = drop_ok and sum(drop_cats.values()) == 162
bad_table = dict(AMB_ADJ)
bad_table[48] = (AMB_ADJ[48][0], {"C": [504, 999999]})
bad_ok, _ = adjudicate(anext, bad_table, lambda a, b: a)
prev_ok, _ = adjudicate(mprev4, MAIN_ADJ, lambda a, b: b)
check("negative controls: dropped pair, out-of-group "
      "named clause, and df15-16 band against df17-18 "
      "table are rejected",
      not drop_ok and not bad_ok and not prev_ok)

print(f"RESULT: {count - len(fails)}/{count} PASS, "
      f"{len(fails)} FAIL (FAIL = unadjudicated/stale, not "
      "absorbed; df17-18 band main 162/amb 30 adjudicated, "
      "confirmed contradictions 0 in this slice; "
      "compiler21 folded all adjudicated slices into "
      "the generator (enumerated subset = whole "
      "overflow, header residual 0/0); absence of "
      "contradiction unproven; no GA/freeze declaration)")
sys.exit(1 if fails else 0)
