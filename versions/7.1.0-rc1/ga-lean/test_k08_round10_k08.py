#!/usr/bin/env python3
"""K08 round 10: weak ambiguous channels enumerated and
adjudicated; df-boundary countermeasure.

Round 9 left ambiguous pairs sharing only a generic token
(218) or only a surface token (169) as a counted
UNADJUDICATED residual, and recorded that surface pairs
leave candidate generation when their shared token crosses
the df 2..5 bound (6 pairs in round 9).  This test pins the
round-10 extension of extract_semantic71.py
(reports/round10-k08.md):

- Weak channels enumerated in Lean
  (ambWeakGenericCandidatePairs 218,
  ambWeakSurfaceCandidatePairs 169), mechanically
  classified (amb group, shared token, condition class,
  section, subject overlap) and every pair adjudicated
  below.  Classification groups pairs; it prunes nothing
  and a class is not a verdict.
- Rare-token channel (ambRareCandidatePairs 11):
  rareTokenNames holds every remaining backtick object
  token (code-less df 0..1), so specific/generic/rare
  partition ALL backtick object tokens.  A pair sharing a
  backtick token or a thEmit code stays in the union of
  the strong/weak-generic/rare channels (463 pairs)
  whatever the df does; df changes only move it between
  channels, and adjudication coverage is asserted on the
  union, so channel migration cannot drop a pair.
- Surface side has no such partition: surface-overflow
  pairs sharing only a df > 5 surface token (main 2283,
  ambiguous 1018) are counted in the generated header as
  an UNADJUDICATED residual, boundary-dependent pairs are
  classified per channel, and a surface pair can still
  leave candidate generation at the df bound.  The union
  assertions below fail if a regeneration drops an
  adjudicated pair from every channel, forcing an
  explicit recorded removal instead of silent loss.

Generated from the round-9 integration spec snapshot
(cc3ac06c...); at round-10 integration both tables must be
regenerated from the final spec, new candidates
re-adjudicated, and the embedded regions re-synced.
Candidate generation + adjudication, NOT a proof of
absence of contradiction.  No GA/freeze/completion claim.

Adjudication partition format, keyed by amb clause index:
(rationale, {"C": [...], "S": [...]}) over main clause
indices, C = complementary, S = scope-disjoint, remaining
main clauses D = different action (shared token only).
The rationale must cover the D rest.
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

wg = amb_an["weak_generic_pairs"]
ws = amb_an["weak_surface_pairs"]
rare = amb_an["rare_pairs"]
strong = amb_an["strong"]


def classify(pairs):
    cond = [0, 0, 0, 0]
    for a, c, _t in pairs:
        cond[ex.cond_overlap_class(amb[a], clauses[c])] += 1
    return dict(
        n=len(pairs), cond=cond,
        same_section=sum(1 for a, c, _t in pairs
                         if amb[a]["sec_idx"]
                         == clauses[c]["sec_idx"]),
        same_line=sum(1 for a, c, _t in pairs
                      if amb[a]["line"] == clauses[c]["line"]),
        subject_overlap=sum(
            1 for a, c, _t in pairs
            if amb[a]["subject_mask"]
            & clauses[c]["subject_mask"]),
        amb_groups=len({a for a, _c, _t in pairs}),
        distinct_main=len({c for _a, c, _t in pairs}),
        kinds=dict(collections.Counter(
            amb[a]["amb_name"] for a, _c, _t in pairs)))


# --- channel snapshots + mechanical classification -------------
# Compiler round 7 (reports/compiler7-k08.md): new amb 53
# (keep-append retained-FDEF-ID TH073 fragment) adds
# weak-generic 45 / weak-surface 2 pairs, adjudicated in
# the new groups below; amb indices >= 53 remapped +1,
# clause indices >= 451 remapped +2, rare unchanged.  A
# parallel compiler-7 edit added amb 54 (partial-removal
# ban, weak-generic +54) and the auto-remove reporting
# duty 455 (rare +1 vs amb 56, complementary); keys/named
# remapped again (amb >= 54 +1, clause >= 453 +3).
# Compiler8: strict_types must clauses 463/464 add
# weak-generic +2 (amb 22, different action), rare +4
# (amb 59 scope-disjoint, amb 60 complementary), amb
# overflow residual +6; clause indices >= 463 remapped +2,
# pair identity otherwise verified vs compiler7 spec.
# Compiler10 (reports/compiler10-k08.md): 5.7.6.4 edit adds
# amb 59 (untrackable final-value write accepted as
# before) and amb 62 (limitation list), both ambProhib;
# clauses stay 526 and no old pair leaves any channel
# (dictionaries are clause-derived, clause segments and
# old amb segments unchanged; rare dictionary only gains
# prep_call/tz_ from amb 62).  New pairs: weak-generic
# amb62 +36, weak-surface amb59 +16 / amb62 +9, rare
# amb62 +2, all adjudicated below; amb indices >= 59
# remapped by identity (59->60, 60->61, 61->63, 62->64,
# 63->65).
# Compiler12 integration: the 5.7.6.4 fixed-point/projection
# edit expands amb 62's limitation segment only (clauses 526,
# amb 66 unchanged; amb 62 gains a condition facet).  Weak/
# rare/strong pair sets are identical by identity, so no new
# adjudication here; only the cond-class snapshots move.
# Amb surface overflow grows 1114 -> 1148 (all amb 62 pairs;
# adjudicated in the round-11 / compiler12 tests or joining
# the UNADJUDICATED residual, see reports/compiler12.md).
# Compiler13 integration: the 5.7.6.4 projection-weakening
# edit rewrites amb 62's limitation wording only (clauses
# 526 / amb 66 unchanged; integration also changes the
# parenthetical full stop to a comma so the segment is not
# truncated at extraction).  No new pair in any channel;
# amb 62 loses the at-least word, so amb overflow drops
# 1148 -> 1147 (the df-9 pair amb 62 x clause 110 leaves;
# (62, 497) stays in the subset on its remaining shared
# words).  See reports/compiler13.md.
# Compiler17 integration: the 5.7.6.4 alternative-union
# edit rewrites amb 62's limitation wording only (clauses
# 526 / amb 66 unchanged); the keep word in the new limit
# phrase adds one amb overflow pair (62, 91), shared token
# keep df11, so amb overflow 1147 -> 1148 and the residual
# 921 -> 922.  The pair is adjudicated D (different
# action) in test_compiler13_k08.py; no other pair moves.
# See reports/compiler17.md.
# Round23 integration (compiler25 DSIG + K05 WS may-write):
# clause 429 inserted, amb 49/61/62 inserted, old amb 63
# edited into 66 (may-write exception added to the
# limitation list); tables remapped by identity.  Existing
# weak-generic/rare pairs move 0; weak-surface gains 18
# pairs (49x510; 61x55/60/115/116/145/223/231/429;
# 62x49/54/356/391/448/449/524; 66x448/449, the last two
# moved from amb overflow when the edited segment gained
# the df-3 surface word 証明), all adjudicated D below.
# Rare dictionary gains DSIG/RCVT (df0).
# Compiler26 parallel K05 spec edit (amb 61/62 wording,
# clauses 527 / amb 70 unchanged): amb 62 gains backtick
# tokens GETINFO/GFV/GPV, so its weak-surface pairs
# 62x49/54/356/391/524 move to the compiler23 gated amb
# slice (both sides backticked; adjudicated D there,
# same verdicts) and rare gains 62x260 (shared
# GFV/GPV, adjudicated D below).  Weak-surface
# 217 -> 212, rare 18 -> 19; no pair is dropped.
check("weak-generic 355 (18 amb groups, 102 main), "
      "weak-surface 212 (47 groups, 142 main), rare 19",
      len(wg) == 355 and len(ws) == 212 and len(rare) == 19
      and classify(wg)["amb_groups"] == 18
      and classify(wg)["distinct_main"] == 102
      and classify(ws)["amb_groups"] == 47
      and classify(ws)["distinct_main"] == 142)
check("weak-generic classification snapshot",
      classify(wg) == dict(
          n=355, cond=[118, 135, 83, 19], same_section=5,
          same_line=0, subject_overlap=351, amb_groups=18,
          distinct_main=102,
          kinds={"ambProhib": 228, "ambDuty": 3,
                 "ambPermit": 101, "ambShould": 23}),
      str(classify(wg)))
check("weak-surface classification snapshot",
      classify(ws) == dict(
          n=212, cond=[105, 94, 8, 5], same_section=29,
          same_line=6, subject_overlap=100, amb_groups=47,
          distinct_main=142,
          kinds={"ambPermit": 78, "ambProhib": 120,
                 "ambDuty": 2, "ambShould": 12}),
      str(classify(ws)))
check("rare classification snapshot",
      classify(rare) == dict(
          n=19, cond=[11, 3, 5, 0], same_section=8,
          same_line=0, subject_overlap=18, amb_groups=10,
          distinct_main=15,
          kinds={"ambPermit": 7, "ambShould": 2,
                 "ambProhib": 10}),
      str(classify(rare)))

# --- df partition: specific/generic/rare cover every token -----
all_tokens = set()
for c in clauses:
    all_tokens |= c["obj_tokens"]
for a in amb:
    all_tokens |= a["obj_tokens"]
spec_set = set(analysis["specific"])
gen_set = set(analysis["generic"])
rare_set = set(analysis["rare"])
check("specific/generic/rare partition all 474 backtick "
      "object tokens (112/16/346, disjoint)",
      len(all_tokens) == 474
      and (len(spec_set), len(gen_set), len(rare_set))
      == (112, 16, 346)
      and not (spec_set & gen_set)
      and not (spec_set & rare_set)
      and not (gen_set & rare_set)
      and spec_set | gen_set | rare_set == all_tokens)
check("rare tokens are exactly eligible-df 0..1 "
      "(df0 156 / df1 190)",
      collections.Counter(analysis["df"].get(t, 0)
                          for t in rare_set)
      == {0: 156, 1: 190})
check("every clause/amb token carries exactly one "
      "dictionary id",
      all(len(c["specific_obj_token_ids"])
          + len(c["generic_obj_token_ids"])
          + len(c["rare_obj_token_ids"])
          == len(c["obj_tokens"]) for c in clauses)
      and all(len(a["specific_obj_token_ids"])
              + len(a["generic_obj_token_ids"])
              + len(a["rare_obj_token_ids"])
              == len(a["obj_tokens"]) for a in amb))

# --- union coverage: migration cannot drop a pair --------------
chan = {
    "strong": {(a, c) for a, c, _s, _t in strong},
    "wg": {(a, c) for a, c, _t in wg},
    "rare": {(a, c) for a, c, _t in rare},
    "ws": {(a, c) for a, c, _t in ws},
}
union = set().union(*chan.values())
check("amb channels disjoint, union 76+355+19+212=662",
      sum(len(v) for v in chan.values()) == len(union) == 662)
# Independent recomputation of the backtick/thEmit union:
# every opposite-modality pair sharing a backtick token or a
# thEmit code must be in strong/wg/rare (df-independent).
backtick_union = set()
for ai, a in enumerate(amb):
    if a["historical"]:
        continue
    opp = ex.AMB_OPPOSITE[a["amb_name"]]
    for ci, c in enumerate(clauses):
        if c["modality"] != opp or c["mention"] \
                or c["historical"]:
            continue
        if (a["obj_tokens"] & c["obj_tokens"]) \
                or (set(a["th_emit"]) & set(c["th_emit"])):
            backtick_union.add((ai, ci))
check("strong+weak-generic+rare == all backtick/thEmit-"
      "sharing amb pairs (df-independent union)",
      chan["strong"] | chan["wg"] | chan["rare"]
      == backtick_union,
      f"union={len(backtick_union)}")
check("weak-surface pairs share no backtick token/thEmit "
      "and have a token-less side",
      all(not (amb[a]["obj_tokens"]
               & clauses[c]["obj_tokens"])
          and not (set(amb[a]["th_emit"])
                   & set(clauses[c]["th_emit"]))
          and (not amb[a]["obj_tokens"]
               or not clauses[c]["obj_tokens"])
          for a, c in chan["ws"]))

# --- overflow + boundary counts --------------------------------
check("surface overflow counted (main 2301 / amb 1163), "
      "not enumerated",
      analysis["surface_overflow"] == 2301
      and amb_an["surface_overflow"] == 1163)
check("boundary-dependent pairs main 22/0/102, "
      "amb 15/10/52",
      analysis["boundary"] == {"specific": 22, "generic": 0,
                                "surface": 102}
      and amb_an["boundary"] == {"strong": 15,
                                  "weak_generic": 10,
                                  "weak_surface": 52},
      f"{analysis['boundary']} {amb_an['boundary']}")

# --- Lean pair lists verbatim ----------------------------------
for name, pairs in (
        ("ambWeakGenericCandidatePairs_eq", wg),
        ("ambWeakSurfaceCandidatePairs_eq", ws),
        ("ambRareCandidatePairs_eq", rare)):
    lean_pairs = [(int(a), int(b)) for a, b in re.findall(
        r"\((\d+), (\d+)\)",
        lean.split(name)[1].split("]")[0])]
    check(f"lean {name} lists same pairs",
          lean_pairs == [(a, b) for a, b, _t in pairs],
          f"lean={len(lean_pairs)}")
check("rareTokenNames + weak predicates in lean, no sorry",
      "rareTokenNames" in lean
      and "ambWeakGenericConflictPair" in lean
      and "ambWeakSurfaceConflictPair" in lean
      and "ambRareConflictPair" in lean
      and "amb_weak_nonvacuous" in lean
      and not re.search(r"^\s*(sorry|axiom)\b|native_decide",
                        lean, re.M))
check("lean header: round10 weak/rare/overflow/boundary "
      "disclosure, UNADJUDICATED overflow residual",
      "Round 10" in lean[:60000]  # widened compiler57, compiler77, compiler80 (header grew)
      and "ambWeakGenericCandidatePairs" in lean[:60000]  # widened compiler57, compiler77, compiler80 (header grew)
      and "ambRareCandidatePairs" in lean[:60000]  # widened compiler57, compiler77, compiler80 (header grew)
      and "surface" in lean[:60000]  # widened compiler57, compiler77, compiler80 (header grew)
      and "UNADJUDICATED" in lean[:60000]  # widened compiler57, compiler77, compiler80 (header grew)
      and "NOT established" in lean[:60000])  # widened compiler57, compiler77, compiler80 (header grew)

# --- weak-generic adjudication (355 pairs, 18 groups) ----------
# Compiler23 integration: the K05 spec edit adds amb
# segment 59 (raw-asm no-write proof, ambPermit); amb
# indices >= 59 are remapped +1 by segment identity
# (existing pairs move 0, mechanically verified) and
# count pins follow measured values.  Segment-59 pairs
# are adjudicated D in their channel suites
# (reports/compiler23-k08.md).
WG_ADJ = {
    11: ("strings are declaration-argument only, not usable "
         "in general expressions/asm; duties share only asm "
         "(anchor placement, prep synthesis, asm lexical "
         "relaxation, peak accounting, Shift/DELTAP "
         "batching, GS restore, flag inheritance), "
         "different actions", {}),
    12: ("zero-polymorphic form satisfies unit expectation "
         "(when displacement 0 example); when prohibitions "
         "(InterpolateBetween conflict, static-op placement, "
         "prep/fpgm geometry) are different actions", {}),
    22: ("no declaration may share a function name "
         "(TH011); tape duties (diagnostic priority, scope, "
         "index type, allocation, zero-init, bounds, "
         "ConstExpr, visibility, compound-assign, parser, "
         "lvalue, locals, leak protection, uninitialized "
         "global, stab accounting) are different actions; "
         "compiler8 strict_types tape-annotation duty "
         "(463/464) is a different action", {}),
    23: ("sibling compute blocks may redeclare same-name "
         "tape with non-shared slots and separate zero-init; "
         "sibling redeclaration authorization and non-shared "
         "allocation duties are complementary, tape "
         "declaration in fn/control/unsafe is scope-"
         "disjoint, rest (protected names, meta-objects, "
         "tape as value, comparison, dynamic index, name "
         "resolution, slot overlap, static-op placement, "
         "shadowing, geometry ban, stab overlap) different "
         "actions", {"C": [173, 424], "S": [44]}),
    25: ("v40 subpixel smoothing can be maintained (ability/"
         "note, incl. stab/ShiftY ignored on v40); "
         "prohibitions share only unsafe/when/stab/SHPIX "
         "(tape scope, non-0/1 semantics, interpolation, "
         "shadowing, name resolution, static-op placement, "
         "SHPIX inline push, composite geometry, guard "
         "spread, Modify tape), different actions", {}),
    26: ("unsafe modifier may prefix an attribute; unsafe "
         "prohibitions (tape scope, non-0/1 semantics, "
         "shadowing, name resolution, static-op placement, "
         "guard spread, Modify tape) are different actions",
         {}),
    27: ("GlyphMember accepts AssignStmt/StabBlock/AsmBlock "
         "and control constructs syntactically; geometry "
         "bans in prep/fpgm/top-level and composite glyphs "
         "are scope-disjoint, rest (tape scope, non-0/1, "
         "interpolation, shadowing, name resolution, guard "
         "spread, Modify tape) different actions",
         {"S": [372, 382, 383]}),
    28: ("ComputeMember syntactically accepts placement/"
         "permission violations so they are diagnosed "
         "semantically; placement prohibitions are the "
         "complementary semantic side, rest (protected "
         "names, meta-objects, tape as value, comparison, "
         "dynamic index, non-0/1, interpolation, shadowing, "
         "name resolution, duplicate declaration, slot "
         "overlap, asm shadow, stab overlap, runtime-error "
         "handling) different actions",
         {"C": [44, 304, 372, 382, 383]}),
    29: ("UnsafeMember syntactically accepts TapeDecl so "
         "invalid tape declarations are diagnosed TH045; "
         "the tape-scope prohibition is complementary, rest "
         "share only tape, different actions",
         {"C": [44]}),
    33: ("practical note recommending EdgeRef/representative "
         "points/limited PPEM bands for many-vertex when; "
         "when/EdgeRef prohibitions (interpolation, name "
         "resolution, static-op placement, SHPIX inline "
         "push, geometry bans) are different actions", {}),
    41: ("independent function chains that cannot be "
         "simultaneously active may share frame slots; prep "
         "prohibitions (tape scope, shadowing, duplicate "
         "declaration, static-op placement, geometry ban, "
         "runtime-error handling) are different actions",
         {}),
    42: ("large prep tape separation recommended (note); "
         "global/glyph tape non-overlap is complementary, "
         "rest share only tape/prep, different actions",
         {"C": [227]}),
    46: ("pure-computation declarations/compute/fpgm calls "
         "are legal in composite glyphs; tape declaration "
         "in fn/control/unsafe and static geometry placement "
         "are scope-disjoint, rest share only "
         "tape/compute/fpgm, different actions",
         {"S": [44, 304]}),
    54: ("compiler7: keep-append retained prep/glyph FDEF "
         "proven ID overlapping the new function range, or "
         "unprovable ID while new functions exist, is "
         "TH073; duties share only fpgm/prep (tape scope/"
         "zero-init, prep table/GS init, diagnostic "
         "priority, locals/frame/call-depth/stack-peak "
         "accounting, Shadow/GS restore, helper lowering, "
         "context priority, Modify GS initialization), "
         "different actions", {}),
    55: ("compiler7: causes not removable by glyph "
         "removal (retained prep/fpgm etc.) mixed in means "
         "no partial removal, TH073; duties share only "
         "fpgm/prep (tape scope/zero-init, prep table/GS "
         "init, Dead exclusion, diagnostic priority, "
         "locals/frame/call-depth/stack-peak accounting, "
         "Shadow/GS restore, helper lowering, context "
         "priority, Modify GS initialization), different "
         "actions", {}),
    57: ("Modify fpgm=replace example is TH073 unless "
         "reference proof exists; fpgm duties (anchor "
         "placement, tape priority, Dead exclusion, "
         "diagnostic priority, locals, frame/call-depth/"
         "peak accounting, GS restore, helper duties, "
         "context priority) share only fpgm, different "
         "actions", {}),
    66: ("compiler10: direct-API type-check limitation "
         "list (uninferred decl route, raw/tz_* disjunctive "
         "signatures, untrackable/unknown-overwritten/"
         "transitive conditional global writes, endpoint/"
         "possibility caps, prep-external global equality, "
         "uninferred signatures, raw asm units, prep_call "
         "unanchored inferred types) is incomplete/out of "
         "scope, completeness not claimed; duties share "
         "only prep (tape scope/zero-init, Dead exclusion, "
         "prep table synthesis/skip, diagnostic priority, "
         "call depth, shadow restore/peak accounting, "
         "anchor placement, stack worklist, bytecode "
         "length, GS/INSTCTRL, frame allocation, "
         "uninitialized-global, function ID, argument "
         "order, helper depth, shadow save, GS restore, "
         "shift lowering, stab placement, Modify GS "
         "initialization, context priority, jump limit), "
         "different actions", {}),
    67: ("existing CALL/LOOPCALL stack effect is unknown "
         "MayLeakAsm, stopped at TH073; generated-expression "
         "MayLeakAsm protection lowering is scope-disjoint, "
         "rest (depth agreement, locals, Shift batching) "
         "different actions", {"S": [247, 352, 361, 362]}),
}

# --- weak-surface adjudication (196 pairs, 43 groups) ----------
WS_ADJ = {
    0: ("single leading BOM permitted; prohibitions share "
        "only the word 許容 (dynamic index, composite "
        "geometry), different actions", {}),
    1: ("non-listed whitespace outside strings/comments is "
        "TH001; no-space-in-literal duty is complementary "
        "lexical rule, rest share only 空白/単独/以外/"
        "Unicode/垂直 (suffix boundary, escapes, geometry, "
        "cmap, bbox, header, when placement), different "
        "actions", {"C": [25]}),
    3: ("string literal contents permitted except raw "
        "LF/CR/BOM/control (TH001); literal prohibitions "
        "(zero comparison, bare-0 assignment) are different "
        "actions", {}),
    4: ("non-ASCII outside strings/comments is TH001; cmap/"
        "name-resolution duties share only 文字, different "
        "actions", {}),
    5: ("hex literal has no fraction part; duties share "
        "only 許容/リテラル/数値/16 (BOM, suffix boundary, "
        "literal range, escapes, zero-polymorphism, "
        "ConstExpr, peak/bbox/DELTAP/CALL/stab accounting), "
        "different actions", {}),
    6: ("signed-minimum literal form permitted after unary "
        "minus; literal prohibitions are different actions",
        {}),
    7: ("pixel literal bounds permitted as stated; "
        "prohibitions share only 単独/許容, different "
        "actions", {}),
    8: ("leading zeros permitted, not octal; prohibitions "
        "share only 許容/16/先行, different actions", {}),
    9: ("signed-minimum forms permitted, others TH049; "
        "prohibitions share only 許容, different actions",
        {}),
    10: ("leading-dot decimal not recognized, TH001 at the "
         "dot; TH001 emit duties are complementary, rest "
         "share only エラー/構文/位置/先行, different "
         "actions", {"C": [19, 32]}),
    13: ("saturation is no excuse to permit statically "
         "checkable out-of-range; prohibitions share only "
         "許容/フォールバック, different actions", {}),
    16: ("vertical stem pair formation definition; same-"
         "section/overlapping candidate-edge pair bans and "
         "corner-sharing clarification are complementary "
         "exclusions, rest (duplicate constraint, coordinate "
         "merge, stem snap) different actions",
         {"C": [102, 103, 104, 106]}),
    17: ("HorizontalBar.Middle selection definition; "
         "exactness/truncation prohibitions share only "
         "射影重/両端, different actions", {}),
    19: ("midpoint exact evaluation can represent an open "
         "interval (mathematical statement); exact-"
         "comparison prohibitions are complementary, rest "
         "share only 輪郭, different actions",
         {"C": [92, 113, 145]}),
    20: ("all-off-curve contour may be unable to form a "
         "pair (example of same-section ban); duties share "
         "only 輪郭/curve/off, different actions", {}),
    21: ("same-axis chain interpolation permitted; "
         "dependency prohibitions (contour diagnostics, "
         "scan order, stack depth) are different actions",
         {}),
    22: ("same-name-as-function declaration is TH011; "
         "duties share only フェーズ, different actions",
         {}),
    23: ("sibling tape redeclaration with separate zero-"
         "init; placement-choice prohibition shares only "
         "個別, different action", {}),
    24: ("empty blocks permitted; prohibitions share only "
         "許容, different actions", {}),
    25: ("v40 smoothing can be maintained (note); axis-"
         "direction prohibitions are different actions", {}),
    27: ("GlyphMember syntactic acceptance; program-"
         "acceptance prohibition is scope-disjoint (syntax "
         "vs over-limit acceptance)", {"S": [231]}),
    28: ("ComputeMember syntactic acceptance for semantic "
         "diagnosis; program-acceptance prohibition is "
         "scope-disjoint", {"S": [231]}),
    29: ("UnsafeMember syntactic TapeDecl acceptance for "
         "TH045 diagnosis; program-acceptance prohibition "
         "is scope-disjoint", {"S": [231]}),
    31: ("loca format selectable when semantics identical; "
         "placement choice must not change semantics is "
         "complementary, rest share only 意味論/選択, "
         "different actions", {"C": [222]}),
    32: ("arbitrary helper version permitted only under "
         "the canonical cap; corner-sharing prohibition "
         "shares only 自体, different action", {}),
    35: ("blank-glyph advance defaults/recommendation; "
         "prohibitions share only スカラー/輪郭, different "
         "actions", {}),
    36: ("BMP ascending declaration recommended for large "
         "fonts; cap prohibitions share only 上限, "
         "different actions", {}),
    39: ("composite glyph instructions can be saved via "
         "WE_HAVE_INSTRUCTIONS; zero-contour payload non-"
         "saving is scope-disjoint, rest share only "
         "直接/経路, different actions", {"S": [486]}),
    42: ("large prep tape read-only handling recommended; "
         "input-file read-only prohibitions share only 専用, "
         "different object/action", {}),
    44: ("multiple compose statements prohibited TH050; "
         "duties share only 記述/複数, different actions",
         {}),
    46: ("pure computation legal in composite glyphs; "
         "bare-0 assignment prohibition shares only "
         "変数宣言, different action", {}),
    47: ("stab operating recommendation note; error "
         "prohibitions share only エラー, different "
         "actions", {}),
    53: ("uninterpretable embedded instructions are TH070; "
         "zero-contour TH069 duty shares only 命令列, "
         "different diagnostic/action", {}),
    54: ("compiler7: keep-append retained-FDEF-ID overlap "
         "/ unprovable ID is TH073; the same-section "
         "isolated-reference duty (unprovable absence of "
         "reference is TH073, duplicate marker rows) is "
         "complementary, sharing 証明", {"C": [448, 449]}),
    56: ("only legal pure-computation instructions may be "
         "added to composite glyphs; prohibitions share "
         "only 追加, different actions", {}),
    58: ("scalar unit annotations may be attached; "
         "annotation prohibitions (wildcard not int, bytes "
         "unchanged) are complementary, rest share only "
         "直接/スカラー/API/アンカー, different actions",
         {"C": [460, 463]}),
    59: ("void writable only in return_type; prohibitions "
         "share only 以外/位置, different actions", {}),
    49: ("round23: DSIG whose signature count cannot be "
         "determined to be 0 is TH070 (inability reading, "
         "diagnostic duty); TH067 selector-ambiguity duty "
         "510 shares only 未満, different action", {}),
    60: ("compiler23: WS[]-free raw asm proven to write no "
         "Storage slot, tracking not cut; Safe-access "
         "proof-switch ban (55, shared 証明), placement "
         "equivalence-proof exception ban (223, shared "
         "証明) and acceptance call-program separation "
         "(368, shared 呼出) are different actions", {}),
    61: ("round23: WS[] raw whose stack effect and "
         "write-value type origin are provable is tracked "
         "as a typed may-write alternative (slot identity "
         "not assumed); Safe-access proof-switch ban 55 "
         "and placement equivalence-proof exception ban "
         "223 share only 証明 (tape clamp / placement "
         "order, different mechanisms), scalar/unit "
         "comparison ban 60 shares only 比較 (bool-typed "
         "write values presuppose a legal comparison; "
         "TH038 is not authorized away), 0.25 threshold/"
         "tie bans 115/116/145 share only the numeral 25 "
         "(compiler25), over-limit acceptance ban 231 "
         "shares only 同一性 (byte identity vs slot "
         "identity), DSIG ban 429 shares only the "
         "numeral 25; all different actions", {}),
    62: ("round23: WS[] whose write-value type cannot "
         "be proved (constant / RS[] origin; fragment "
         "segment, inability reading) stays outside "
         "may-write tracking; unprovable-reference "
         "TH073 duties 448/449 share only 証明 "
         "(reference absence, different object and "
         "consequence); compiler26: pairs 49/54/356/"
         "391/524 moved to the gated amb slice when "
         "the segment gained backtick tokens, same D "
         "verdicts there; different actions", {}),
    63: ("compiler10: a global write whose final value "
         "cannot be tracked on some path is outside the "
         "disjunctive-signature propagation and accepted "
         "as before (inability/limitation statement, not "
         "a prohibition); the optional-annotation "
         "acceptance duty (459) is complementary, the "
         "source-route annotated-AST duty (462) is "
         "scope-disjoint (source route vs direct API), "
         "rest share only 受理/経路 (ConstExpr/PUSHB/"
         "storage-limit/when-placement/inject-glitch "
         "acceptance, stack-analysis paths, direct-Payload "
         "TH069, TH238 source/direct emission), different "
         "actions", {"C": [459], "S": [462]}),
    64: ("decl annotation falls back to inferred type, "
         "none if uninferred; optional-annotation duty is "
         "complementary, mismatch-diagnosis duty different "
         "action", {"C": [459]}),
    66: ("compiler10: direct-API type-check limitation "
         "list (see weak-generic group 66; round23 edit "
         "adds the provable-WS[] may-write exception), "
         "completeness not claimed; the inspection-scope "
         "duty (461: diagnose determined mismatches "
         "before planning/generation) and the optional-"
         "annotation acceptance duty (459) are "
         "complementary (they bound what is diagnosed/"
         "accepted vs what stays unchecked), the source-"
         "route annotated-AST duty (462) is scope-"
         "disjoint, rest share only 上書/経路/本体 "
         "(constraint-conflict TH068, direct-Payload "
         "TH069, for-loop lifetime, TH238 emission); "
         "round23 pairs 448/449 (unprovable reference "
         "absence is TH073, shared 証明; moved here from "
         "amb overflow) are a different action/object "
         "(reference absence vs type-tracking limits)",
         {"C": [459, 461], "S": [462]}),
    67: ("existing CALL unknown MayLeakAsm stopped at "
         "TH073; duties share only フェーズ, different "
         "actions", {}),
    68: ("near-band-edge coverage cannot be certified, "
         "treated undetermined/out of guarantee; certify-"
         "when-possible, TH067 and finite-refinement duties "
         "are complementary, rest share only 被覆率/保証"
         "対象外, different actions",
         {"C": [146, 148, 151]}),
    69: ("BMP ascending declaration recommended; cap "
         "prohibitions share only 上限超過, different "
         "actions", {}),
}

# --- rare adjudication (19 pairs, 10 groups; compiler26 +1) ------
RARE_ADJ = {
    34: ("tokens block may reference earlier Tokens.ident "
         "only; geometry bans in top-level declarations are "
         "scope-disjoint, rest share only tokens (name "
         "resolution, duplicate declaration), different "
         "actions", {"S": [267, 372]}),
    35: ("blank-glyph advance defaults/recommendation; "
         "Standalone-only unitsPerEm prohibition is scope-"
         "disjoint (Modify input)", {"S": [220]}),
    47: ("stab operating recommendation note; Continuous "
         "RNG/storage prohibition shares only Continuous, "
         "different action", {}),
    57: ("compiler7: mixed fpgm=replace + glyph_instr="
         "keep-append with remaining instructions is "
         "TH073 unless reference proof exists; the "
         "explicit auto-remove opt-in duty (455, shared "
         "glyph_instr: auto-add referencing glyphs as "
         "empty targets, remove, and report) is the "
         "complementary explicit exception path",
         {"C": [456]}),
    59: ("void writable only in return_type; prohibitions "
         "share only void (protected identifier, implicit "
         "boolean, return consistency), different actions",
         {}),
    64: ("compiler8: source-route decl annotation may be "
         "absent when inference fails; the strict_types "
         "annotation duty (464/465) is direct-Program-API "
         "opt-in only and the source typed AST satisfies "
         "it, scope-disjoint", {"S": [464, 465]}),
    65: ("compiler8: default-mode unannotated unit "
         "mismatch example passes unchecked; the "
         "strict_types opt-in duty (464/465) is the "
         "complementary explicit path that closes it",
         {"C": [464, 465]}),
    66: ("compiler10: direct-API type-check limitation "
         "list (see weak-generic group 66), shared decl/"
         "raw; the strict_types opt-in duty (464/465: all "
         "decl/lit/tape/param/return/cast2 annotations "
         "mandatory, raw/raw_rs TH104) is the complementary "
         "explicit path that closes the annotation/raw "
         "part in opt-in mode; the default-mode limitation "
         "itself is not withdrawn",
         {"C": [464, 465]}),
    62: ("compiler26: WS[] whose write-value type "
         "cannot be proved (GETINFO/GPV/GFV origin; "
         "fragment segment, inability reading) stays "
         "outside may-write tracking; clause 260 "
         "(P_asm stack-effect accounting) shares only "
         "the backtick tokens GFV/GPV, different "
         "action", {}),
    67: ("existing CALL unknown MayLeakAsm stopped at "
         "TH073; generated CALL emission duty is scope-"
         "disjoint, rest shares only CALL, different "
         "action", {"S": [363]}),
}


def adjudicate(name, pairs, table, total):
    by_amb = collections.defaultdict(list)
    for ai, ci, _t in pairs:
        by_amb[ai].append(ci)
    ok = sorted(by_amb) == sorted(table)
    cats = collections.Counter()
    for ai, mains in by_amb.items():
        if ai not in table:
            continue
        _why, exc = table[ai]
        named = [x for v in exc.values() for x in v]
        if len(named) != len(set(named)) \
                or not set(named) <= set(mains):
            ok = False
        for cat, lst in exc.items():
            cats[cat] += len(lst)
        cats["D"] += len(mains) - len(named)
    check(f"{name}: every pair adjudicated exactly once "
          f"({total} pairs, {len(table)} amb groups)",
          ok and sum(cats.values()) == total,
          f"cats={dict(cats)}")
    return cats


wg_cats = adjudicate("weak-generic", wg, WG_ADJ, 355)
ws_cats = adjudicate("weak-surface", ws, WS_ADJ, 212)
rare_cats = adjudicate("rare", rare, RARE_ADJ, 19)
check("adjudication categories snapshot wg/ws/rare",
      wg_cats == {"C": 9, "S": 10, "D": 336}
      and ws_cats == {"C": 22, "S": 6, "D": 184}
      and rare_cats == {"C": 5, "S": 6, "D": 8},
      f"{dict(wg_cats)} {dict(ws_cats)} {dict(rare_cats)}")

# --- synthetic df-migration: union preserved, surface counted --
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


def amb_union(clauses_s, amb_s):
    an = ex.codeless_analysis(clauses_s)
    aa = ex.ambiguous_analysis(clauses_s, amb_s, an)
    chans = {
        "strong": {(a, c) for a, c, _s, _t in aa["strong"]},
        "wg": {(a, c) for a, c, _t in aa["weak_generic_pairs"]},
        "rare": {(a, c) for a, c, _t in aa["rare_pairs"]},
        "ws": {(a, c) for a, c, _t in aa["weak_surface_pairs"]},
    }
    return an, aa, chans


# Backtick token df 5 (specific/strong) -> df 6 (generic/
# weak-generic) -> df 1 (rare): pair (0,0) never leaves union.
for pad, want in ((4, "strong"), (5, "wg"), (0, "rare")):
    cls_s = [synth_clause("mustNot", {"tok"}, set())] + [
        synth_clause("must", {"tok"}, set())
        for _ in range(pad)]
    _an, _aa, chans = amb_union(
        cls_s, [synth_amb("ambPermit", {"tok"}, set())])
    check(f"synthetic df migration pad={pad}: pair in "
          f"{want}, union preserved",
          (0, 0) in chans[want]
          and sum((0, 0) in v for v in chans.values()) == 1)
# Surface token df 5 (weak-surface) -> df 6 (overflow):
# pair leaves enumeration but is counted, not silent.
for pad, want_ws, want_over in ((4, 1, 0), (5, 0, 1)):
    cls_s = [synth_clause("mustNot", set(), {"J:表面"})] + [
        synth_clause("must", set(), {"J:表面"})
        for _ in range(pad)]
    _an, aa, chans = amb_union(
        cls_s, [synth_amb("ambPermit", set(), {"J:表面"})])
    check(f"synthetic surface df pad={pad}: ws={want_ws} "
          f"overflow counted={want_over}",
          len(chans["ws"]) == want_ws
          and aa["surface_overflow"] == want_over)

# --- main header disclosure + generator/sync checks ------------
head = main[:56000]  # widened compiler57, compiler77, compiler80 (header grew; widened compiler84, not-a-proof phrase at 46064; widened compiler86; widened compiler89, not-a-proof phrase at 48879); widened compiler93, not-a-proof phrase at 52761
check("main header: round10 weak/rare/union/overflow + "
      "regenerate at integration, not a proof",
      "Round 10 (K08)" in head
      and "ambWeakGenericCandidatePairs" in head
      and "ambRareCandidatePairs" in head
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
      "absorbed; surface-overflow + no-shared-token residual "
      "unadjudicated; absence of contradiction unproven; "
      "no GA/freeze declaration)")
sys.exit(1 if fails else 0)
