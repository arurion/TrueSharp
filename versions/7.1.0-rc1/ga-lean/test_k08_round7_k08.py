#!/usr/bin/env python3
"""K08 round 7: generic-token pair adjudication + token-less
surface-token candidates.

Round 6 left pairs sharing only a generic backtick token
(df > 5) as a counted but unadjudicated residual (225).
This test pins the round-7 extension of
extract_semantic71.py: generic pairs are enumerated
(genericCandidatePairs), mechanically classified (mustNot
group, shared token, condition-overlap class, section,
subject overlap) and every pair is covered by the human
adjudication partition below; token-less code-less clauses
(objTokenCount = 0, 189) additionally get a surface-token
candidate channel (259 pairs) with its own partition.
Classification groups pairs for adjudication; it prunes
nothing and a class is not a verdict.  A new pair FAILS
this test until adjudicated, never silently absorbed.
Pairs sharing no specific/generic/surface token, pairs
whose both sides carry unshared backtick tokens,
marker-less duties and ambiguous forms remain outside
candidate generation.  This is candidate generation +
adjudication, NOT a proof of absence of contradiction.
No GA/freeze/completion claim.  At round7 integration the
tables were regenerated from the final spec
(548217011460faaf6a5805f4f9e077167e85f16aa8e671b7ff648d21f3b46a67),
the candidate pair sets re-confirmed identical to the
adjudicated sets below (no new pairs), and the embedded
regions re-synced (reports/round7.md).  After any later
spec edit, regenerate both tables, re-adjudicate new
candidates, sync into the main Lean file, and update the
snapshots with the reason (generator --check FAILs while
the tables are stale, by design).

Adjudication partition format, keyed by mustNot clause:
(rationale, {"C": [...], "S": [...]}) where C =
complementary (same action domain, duty and prohibition
reinforce), S = scope-disjoint (condition/profile/glyph
kind/exception makes the scopes disjoint), and every
remaining must in the group is D = different action
(shared token only; simultaneous compliance is
straightforward).  The rationale must cover the D rest.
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
lean = open(LEAN, encoding="utf-8").read()
main = open(MAIN, encoding="utf-8").read()

# --- mechanical classification snapshots -----------------------
# Round 9 lexicon promotion added 27 mustNot clauses
# (492 -> 519), shifting indices; GENERIC_ADJ/SURFACE_ADJ
# were remapped by clause identity, gained pairs (generic
# +16 vs new clause 499; surface +38) adjudicated in the
# new groups below, and 6 surface pairs that left the
# channel when their shared token crossed the df bound
# (groups 483/484 orphaned, one named exception in 481)
# removed with the reason recorded (reports/round9-k08.md).
# Compiler round 7 (reports/compiler7-k08.md): two may
# clauses inserted after clause 450 (519 -> 521); generic/
# surface pair sets unchanged by identity, GENERIC_ADJ/
# SURFACE_ADJ keys and named exceptions >= 451 remapped
# +2, categories unchanged.  A parallel compiler-7 edit
# added the auto-remove opt-in paragraph at 453
# (521 -> 524, keys/named >= 453 remapped +3): generic
# pairs unchanged, surface pairs +1 (455 auto-remove
# reporting duty vs 462 annotation-removal byte-identity
# ban, shared 除去, different action, adjudicated in
# group 462 below).
# Round23 integration (compiler25 DSIG + K05 WS may-write):
# coded mustNot clause inserted at 429 (526 -> 527);
# GENERIC_ADJ/SURFACE_ADJ keys and named exceptions >= 429
# remapped +1 by clause identity; generic/surface pair
# sets and categories unchanged (verified pair-for-pair).
gen = ex.pair_classification(clauses, analysis["generic_pairs"])
surf = ex.pair_classification(clauses, analysis["surface_pairs"])
check("generic tokens 16, generic pairs 241 "
      "(must 62 / mustNot 16 groups)",
      len(analysis["generic"]) == 16 and gen["n"] == 241
      and gen["distinct_must"] == 62
      and gen["distinct_mustnot"] == 16, str(gen))
check("generic classification: cond classes [111,107,22,1], "
      "same-section 18, same-line 1, subject overlap 226, "
      "primary same 97",
      gen["cond_classes"] == [111, 107, 22, 1]
      and gen["same_section"] == 18 and gen["same_line"] == 1
      and gen["subject_overlap"] == 226
      and gen["primary_same"] == 97)
check("generic shared-token counts (tape 103 is the bulk)",
      gen["shared_token_counts"] == {
          "tape": 103, "unsafe": 30, "fpgm": 24, "asm": 20,
          "stab": 16, "prep": 26, "compute": 12, "when": 12,
          ".notdef": 10, "cmap": 7, "SHPIX": 6, "glyf": 6,
          "PUSH": 6, "EdgeRef": 5}, str(gen["shared_token_counts"]))
n_tl_must = sum(1 for i in analysis["tokenless"]
                if clauses[i]["modality"] == "must")
check("token-less code-less clauses 200 (must 97 / mustNot 103)",
      len(analysis["tokenless"]) == 200 and n_tl_must == 97)
kind_counts = collections.Counter(t.split(":", 1)[0]
                                  for t in analysis["surface"])
check("surface tokens 578 (A/N/K/J kinds), surface pairs 292 "
      "(must 126 / mustNot 98 groups)",
      len(analysis["surface"]) == 578 and surf["n"] == 292
      and surf["distinct_must"] == 126
      and surf["distinct_mustnot"] == 98,
      f"kinds={dict(kind_counts)} surf={surf}")
check("surface classification: cond classes [160,122,9,1], "
      "same-section 96, same-line 29, subject overlap 144, "
      "primary same 67",
      surf["cond_classes"] == [160, 122, 9, 1]
      and surf["same_section"] == 96 and surf["same_line"] == 29
      and surf["subject_overlap"] == 144
      and surf["primary_same"] == 67)
spec_pairs = {(a, b) for a, b, _t in analysis["pairs"]}
gen_pairs = {(a, b) for a, b, _t in analysis["generic_pairs"]}
surf_pairs = {(a, b) for a, b, _t in analysis["surface_pairs"]}
check("three channels disjoint, union 65+241+292=598",
      not (spec_pairs & gen_pairs) and not (spec_pairs & surf_pairs)
      and not (gen_pairs & surf_pairs)
      and len(spec_pairs | gen_pairs | surf_pairs) == 598)
check("surface pairs all have a token-less side and no shared "
      "backtick token",
      all(not clauses[a]["obj_tokens"]
          or not clauses[b]["obj_tokens"]
          for a, b in surf_pairs)
      and all(not (clauses[a]["obj_tokens"]
                   & clauses[b]["obj_tokens"])
              for a, b in surf_pairs))

# --- Lean rows carry the new fields verbatim -------------------
STR = r'"((?:[^"\\]|\\.)*)"'
row_re = re.compile(
    r"⟨(\d+), (?:none|\(some \d+\)), \d+, \.\w+, \d+, "
    r"(?:true|false), (?:true|false), (?:true|false), \d+, "
    r"\[[0-9, ]*\], \[[0-9, ]*\], " + STR +
    r", \d+, \d+, \d+, \[[0-9, ]*\], \[[0-9, ]*\], "
    r"\[([0-9, ]*)\], \[[0-9, ]*\], (\d+), \d+, (\d+), \d+⟩")  # +compiler38 mask field


def nums(s):
    return [int(x) for x in s.split(",") if x.strip()]


lean_new = [(nums(m.group(3)), int(m.group(4)), int(m.group(5)))
            for m in row_re.finditer(lean.split("\ndef clausesS :")[0])]
want_new = [(c["generic_obj_token_ids"], c["surface_token_mask"],
             len(c["obj_tokens"])) for c in clauses]
check("lean rows == generic ids / surface mask / objTokenCount",
      lean_new == want_new,
      f"lean={len(lean_new)} clauses={len(want_new)}")
check("generic/surface dictionaries in lean",
      all(f'"{t}"' in lean.split("def genericTokenNames")[1]
          .split("\n\n")[0] for t in analysis["generic"])
      and all(f'"{t}"' in lean.split("def surfaceTokenNames")[1]
              .split("\n\n")[0] for t in analysis["surface"]))
for name, pairs in (("genericCandidatePairs_eq",
                     analysis["generic_pairs"]),
                    ("surfaceCandidatePairs_eq",
                     analysis["surface_pairs"])):
    lean_pairs = [(int(a), int(b)) for a, b in re.findall(
        r"\((\d+), (\d+)\)", lean.split(name)[1].split("]")[0])]
    check(f"lean {name} lists same pairs",
          lean_pairs == [(a, b) for a, b, _t in pairs],
          f"lean={len(lean_pairs)}")
check("no sorry/axiom/native_decide in semantic lean",
      not re.search(r"^\s*(sorry|axiom)\b|native_decide",
                    lean, re.M))

# --- generic-pair adjudication (round 7, reports/round7-k08.md)
# Human adjudication of all 225 generic-only pairs, grouped by
# mustNot clause (15 groups).  None is a confirmed
# contradiction; absence is not proven.
GENERIC_ADJ = {
    24: ('protected identifiers must not be declared; tape declaration-scope duty is a complementary restriction, other tape duties (index type, allocation, zero-init, visibility, compound-assign, parser, lvalue, locals, stab accounting) are different actions',
         {'C': [43]}),
    33: ('meta-objects must not be stored/passed via var/tape/fpgm arguments; duties are tape declaration/index/allocation/zero-init/visibility/parser/lvalue/locals/stab and fpgm frame/helper/anchor/loop duties, none requires storing a meta-object',
         {}),
    40: ('tape is not a first-class value; declaration-scope, compound-assign index side-effect and lvalue index-form duties are the complementary permitted forms, rest (allocation, zero-init, visibility, parser, locals, stab) different actions',
         {'C': [43, 188, 213]}),
    82: ('unsafe/asm non-0/1 values must not affect normal semantics; unsafe flag inheritance and placement duties are inside-unsafe scope, rest (anchor, INSTCTRL, asm lexical/depth, shift batching, zero-contour, visibility) different actions',
         {'S': [200, 201, 323, 395]}),
    187: ('name resolution must not be omitted in non-body positions; visibility-scope duty is complementary, rest (tape/unsafe/when/stab/GlyphID/INSTCTRL/scratch duties) different actions',
         {'C': [172]}),
    227: ('global and glyph tape slots must not overlap; declaration scope, sibling non-shared allocation, locals accounting and stab-before-tape allocation are complementary, rest different actions',
         {'C': [43, 47, 236, 415]}),
    281: ('.notdef must not be cmap-mapped; cmap synthesis, GID 0, GID>=1 assignment order and Format 12 grouping are complementary, rest (prep skip, tables, zero-contour, Standalone maintenance, name resolution) different actions',
         {'C': [278, 279, 282, 286]}),
    284: ('U+FFFF -> GID>=1 must not be stored; cmap synthesis, GID 0 sentinel and Format 12 U+FFFF exclusion are complementary, rest (tables, zero-contour, Standalone) different actions',
         {'C': [278, 279, 286]}),
    330: ('promoted SHPIX displacement must not be inline-pushed; EdgeRef Shift batching duties are complementary, rest (anchor init, EdgeRef definition, locals, asm depth, peak definition, assignment PUSH, slot recovery, exceptions target) different actions',
         {'C': [309, 310]}),
    344: ('no shadow save/restore around asm blocks; prep-level shadow backup / GS restore duty is a different timing scope, rest (anchor, INSTCTRL, asm lexical/depth, shift, SCANCTRL reissue, flag inheritance) different actions',
         {'S': [369]}),
    350: ('shadowing redeclaration is prohibited; tape declaration places and visibility scope are complementary, sibling-block same-name tape is scope-disjoint (neither sibling is an outer scope; 3.7 rule 3 makes it legal), rest (allocation, zero-init, parser, locals, frame/helper, GS init) different actions',
         {'C': [43, 172], 'S': [47]}),
    382: ('direct geometry/when/stab prohibited in composite glyphs; when-delta, first-match, when-range and stab-allocation duties apply to simple glyphs / glyphs with stab, rest (global INSTCTRL, locals, GlyphID, scratch, flag inheritance) different actions',
         {'S': [314, 325, 327, 415]}),
    387: ('guard omission must not propagate outside unsafe; flag inheritance and placement duties are inside-unsafe scope, visibility and zero-contour duties different actions',
         {'S': [200, 201, 323, 395]}),
    417: ('stab allocation must not overlap locals/scratch/tape; same-item 20-slot accounting, tape non-shared allocation and locals accounting are complementary, rest (tape declaration/index/zero-init/parser/lvalue) different actions',
         {'C': [47, 236, 415]}),
    424: ('Modify tape follows the same rules and zero-init must not be replaced by a back-jump loop; sibling non-shared allocation, zero-init, unsafe clamp omission and zero-init timing are complementary, rest (declaration, index, visibility, parser, locals, unsafe placement, stab) different actions',
         {'C': [47, 48, 54, 56]}),
    507: ('round 9: runtime error result (error return or mid-hinting abort, depending on prep/glyf and rasterizer load mode) must not be treated as normal completion; duties are anchor/tape declaration/zero-init/prep-table/twilight/loop-exit/bbox/INSTCTRL/call-graph/Dead-exclusion/GS-restore/compose-compilation/component-flags/GS-init duties sharing only prep/glyf, different actions',
         {}),
}

# --- surface-pair adjudication (round 7) -----------------------
# Human adjudication of all 259 token-less surface pairs,
# grouped by mustNot clause (88 groups; duplicate marker rows
# 106/107, 398/399, 401/402, 406/407, 460/461 share the same
# adjudication).  Segment-ambiguous prohibitions were read
# with section context (e.g. 19 is comment nesting in 2.3,
# 455 is maxStorage in the 5.7.8 table).  None is a confirmed
# contradiction; absence is not proven.
SURFACE_ADJ = {
    2: ('physical limits must not be silently truncated; shift expansion duty only notes the range-exceed reference, different action',
         {}),
    4: ('ambiguous input must not silently become implementation-defined; diagnosing result-affecting ambiguity is complementary, numeric conversion rounding is a defined conversion, different action',
         {'C': [515]}),
    5: ('contour input must not be guessed from declarations; determinism for identical inputs and undetermined-instead-of-guessing are complementary',
         {'C': [3, 151]}),
    10: ('onCurve omission must not be read as on-curve; the off-curve segment definition presupposes the on/off-curve distinction, complementary',
         {'C': [88]}),
    20: ('comment nesting is prohibited (2.3); nested unsafe chains are a scope-disjoint construct, tape-type parser nesting is a different action',
         {'S': [201, 323]}),
    33: ('meta-objects must not enter runtime memory; runtime slot guards and shift guard are different actions',
         {}),
    40: ('tape is not a first-class value; string escape and arithmetic return-value duties are different actions',
         {}),
    50: ('out-of-range dynamic index must not silently access a neighbour slot; Safe clamp duties are complementary, unsafe clamp omission is scope-disjoint',
         {'C': [51, 52], 'S': [54]}),
    55: ('unprovable Safe access must not switch to diagnostic stop per implementation; unsafe clamp omission is scope-disjoint',
         {'S': [54]}),
    68: ('round 9: bare scalar 0 must not be assigned to a unit variable, unit literal required (3.4.2); unit-suffix boundary, literal range and unit/scalar arithmetic table are complementary, zero-polymorphism boundary is the scope-disjoint comparison/ConstExpr-expectation case (3.4.3 note: assignment non-application unchanged), rest (string escape scalar, tape index int, lvalue, scalar arithmetic emulation) different actions',
         {'C': [26, 29, 57], 'S': [58]}),
    72: ('constancy requirement must not extend to unlisted contexts; context-keyword matching is a different context notion',
         {}),
    74: ('implicit type coercion is prohibited; void implicit return is a different implicitness',
         {}),
    82: ('unsafe/asm non-0/1 must not affect normal semantics; diagnosing result-affecting ambiguity is complementary',
         {'C': [515]}),
    83: ('unlisted unit/operation overflow must not be implementation-defined; locals accounting and defined slot-guard behaviour are different actions',
         {}),
    92: ('exact rational judgement must not be changed by float rounding; pair formation, material identity, candidate merge, float-only-if-result-unchanged and refine-or-exact duties are complementary',
         {'C': [107, 110, 117, 118, 132, 144]}),
    94: ('round 9: candidate edge containing one group vertex contains all group vertices, alignment must not tear same-coordinate vertices apart; collinear merge constituent-whole duty is complementary, GPOS tag sorting and stab all-vertices duties share only alignment/all-vertices words, different actions',
         {'C': [89]}),
    95: ('coordinate coincidence alone must not merge vertices; consecutive collinear merge and same-physical-stem merge are scope-disjoint merge grounds, EdgeRef definition and outline preservation different actions',
         {'S': [89, 117, 118]}),
    97: ('curve segment candidates must not be truncated to chord endpoints; onCurve requirement and whole-segment candidate duty are complementary, when-range and outline preservation different actions',
         {'C': [9, 88]}),
    99: ('slanted edges must not change the constituent set; candidate identity, tie judgement and slanted-edge same-rule duties are complementary, INSTCTRL duty different action',
         {'C': [90, 122, 161]}),
    101: ('overlap <1/2 or non-positive facing distance is not a candidate; MIRP flag duty is a different action',
         {}),
    102: ('same-segment candidate edges must not form a pair; pair-formation duty states the same-segment prohibition itself, complementary',
         {'C': [107]}),
    103: ('intersecting belonging-segment sets must not form a pair; constituent-whole and pair-formation duties are complementary, identity/keep-separate/merge duties different actions',
         {'C': [98, 107]}),
    104: ('intersecting constituent sets must not form a pair; pair-formation duty is complementary, identity and tie judgement different actions',
         {'C': [107]}),
    105: ('excluded pairs must not block farther pairs; cmap U+FFFF exclusion and Dead-function exclusion are different exclusions',
         {}),
    106: ('corner-vertex sharing is normal, only pair-boundary sharing is prohibited (clarification); program-quantity distinction is a different action',
         {}),
    108: ('non-minimum-mean high edge is not a candidate; minimum-mean pair formation is complementary, representative point and merge duties different actions',
         {'C': [107]}),
    111: ('coverage must not be decided by control-polygon approximation; material identity, mathematical-definition and approximation-must-not-change duties are complementary, stab interpolation definition is a different action',
         {'C': [110, 132, 133]}),
    113: ('numeric approximation must not change the threshold conclusion; same-segment consider-everything duty is complementary, segment/identity/material duties different actions',
         {'C': [112]}),
    114: ('void/cavity-crossing pairs are not candidates; material-identity duty is the complementary ground',
         {'C': [110]}),
    115: ('extraction thresholds are fixed values, must not be changed by implementations; numeric-literal, direction, collinear and slanted-edge duties are different actions',
         {}),
    116: ('duplicate marker row of 106; same adjudication',
         {}),
    126: ('alias declaration alone must not be tie-judged as pair-wide use; memberless extraction being pair use is the use-site scope, quantity distinction different action',
         {'S': [125]}),
    128: ('candidate edges must not be partially selected by material/contour/Y; identity and merge duties are different actions',
         {}),
    134: ('float pre-judgement approximation must not change the conclusion; same-segment strict-judgement duty is complementary, representative-case determinism different action',
         {'C': [133]}),
    138: ('generation must not re-extract by selector name; same-segment same-rule duty is complementary',
         {'C': [137]}),
    139: ('Modify curve_extreme must not have per-path semantics; U04 merge, extraction API, undefined-Modify diagnosis, guard replacement and typed-AST duties are different actions',
         {}),
    140: ('flat contour pieces must not tie-compete with themselves; collinear merge constituent-whole duty is complementary, slanted-edge/INSTCTRL/stab duties different actions',
         {'C': [89]}),
    142: ('coverage finite procedure must not be changed by float error; material identity and finite-refinement undetermined duties are complementary',
         {'C': [110, 151]}),
    143: ('no extra tolerance may be added to the threshold; CLI file-option duty shares only the word for addition, different action',
         {}),
    145: ('round 9: direction/tie judgement must use exact integer/rational comparison, tolerance must not change ties or boundaries; direction-judgement, tie-judgement use-part and refine-or-exact duties are complementary',
         {'C': [88, 122, 144]}),
    147: ('certifiable band position must not be left undetermined by float closeness; refine-or-exact and same-segment decide duties are complementary, finite refinement limit is the scope-disjoint uncertifiable case',
         {'C': [144, 146], 'S': [151]}),
    149: ('result-neutral / selection-irrelevant undetermined pairs must not be a diagnostic reason; decide-when-certifiable duty is complementary, finite-limit undetermined and diagnose-affecting-ambiguity are scope-disjoint cases, identity/tie/selection/shift duties different actions',
         {'C': [146], 'S': [151, 515]}),
    152: ('representation normalization must not be done silently; OpenType-spec, INSTCTRL and arithmetic normalization duties are different actions',
         {}),
    156: ('axis inference / phase / diagnostic priority must not change via alias; Keep allocation duty is a different action',
         {}),
    159: ('AlignToGrid integration must not be omitted because of another pair; candidate-edge merge duties are a different merge',
         {}),
    180: ('block-scope/shadowing rules must not vary between implementations; sibling tape allocation under the same block-scope rule is complementary',
         {'C': [47]}),
    185: ('identifier case must not ground name-resolution classification; the three duties share only the number 16, different actions',
         {}),
    186: ('round 9: zero-contour glyphs must not pass through by extraction omission; prep GS-restore duty mentioning zero-contour non-output is a different action',
         {}),
    187: ('name resolution must not be omitted in non-body positions; selector property table and body-scan duties are different actions',
         {}),
    190: ('right-hand side effects must not change the left-hand address; exactly-once evaluation and assignment sequence duties are complementary, type-match/lvalue/expr-statement/frame-address/exceptions duties different actions',
         {'C': [188, 353]}),
    211: ('path-dependent stack depth must not silently remain; frame-address and GS-init independence duties are different actions',
         {}),
    222: ('physical placement must not change acceptance/diagnostics/semantics; selection determinism and shift duties are different actions',
         {}),
    223: ('unlisted placement/order changes are prohibited without equivalence proof; individual allocation, clamp proof and individual-term duties are different actions',
         {}),
    225: ('GPOS/GSUB LookupList order must not change; record tag-order duty is complementary, Standalone maintenance different action',
         {'C': [224]}),
    226: ('preserved Modify GPOS/GSUB must not change; record tag-order sorting is the Standalone scope, scope-disjoint',
         {'S': [224]}),
    229: ('judgement must not change with optimization/helper/anchor choices; virtual-anchor placement/init/accounting duties are complementary canonical accounting, size/peak/type-anchor duties different actions',
         {'C': [37, 38, 244]}),
    231: ('smaller actual generation must not accept over-canonical-limit programs; actual<=canonical and quantity-distinction duties are complementary, rest different actions',
         {'C': [230, 469]}),
    233: ('over-limit fonts must not silently be output; zero-init back-jump limit duty is a different limit',
         {}),
    234: ('Dead functions must not be included in output; Dead-exclusion duty is complementary',
         {'C': [360]}),
    240: ('references must not be cancelled by constant operand or algebraic identity; remainder sign, locals, operand save, constant push and shift duties are different actions',
         {}),
    258: ('round 9: loop body must not promote must_clear from false to true; locals slot accounting and SHPIX promotion duties share only the promotion word, different actions',
         {}),
    284: ('U+FFFF -> GID>=1 must not be stored; outputting both Format 4/12 with the sentinel is complementary, reserved-slot guard different action',
         {'C': [285]}),
    318: ('minimum_distance bit must not remain; comparison table, stem, uniqueness, fallback, shift-range and CVT duties are different actions',
         {}),
    330: ('promoted SHPIX displacement must not be inline-pushed; displacement encoding duty is complementary, overflow-equivalence duties different actions',
         {'C': [328]}),
    343: ('subset-restore optimization must not change the restore sequence or length accounting; guard-length accounting and restore-all duties are complementary, prep GS restore different action',
         {'C': [340, 342]}),
    344: ('no shadow save/restore around asm blocks; shadow-slot guard duty is a different action',
         {}),
    350: ('shadowing redeclaration is prohibited; for-scope visibility duty is complementary',
         {'C': [354]}),
    357: ('round 9: multiple cycles must not change position by scan/declaration order; material-identity scanline position and consider-all-positions duties are different actions',
         {}),
    358: ('recursion is prohibited; self-slot recovery duty is a different action',
         {}),
    368: ('unimplemented/mismatching acceptance results must not be treated as success; program/call/mismatch/quantity duties are different actions',
         {}),
    376: ('pure computation must not implicitly access composite contour points; clamp-omission access and implicit return are different actions',
         {}),
    382: ('direct geometry/when/stab prohibited in composite glyphs; BOM tolerance shares only the word for allowance, different action',
         {}),
    417: ('stab allocation must not overlap locals/scratch/tape; scratch-slot guard duty is complementary slot discipline',
         {'C': [336]}),
    419: ('Standalone fixed values must not apply to Modify; header fixed-value duty is the Standalone scope, scope-disjoint, processing duties different actions',
         {'S': [293]}),
    420: ('duplicate marker row of 398; same adjudication',
         {'S': [293]}),
    422: ('Modify profile must not change reserved words/EBNF/diagnostic priority; asm reserved-word relaxation is the pre-existing lexical exception scope, EBNF acceptance different action',
         {'S': [204]}),
    423: ('duplicate marker row of 401; same adjudication',
         {'S': [204]}),
    427: ('silently converted broken fonts must not be output; numeric conversion duty is a defined conversion, different action',
         {}),
    428: ('duplicate marker row of 406; same adjudication',
         {}),
    447: ('Phantom Points must not be included in Modify extraction/counts; extraction API, extraction determinism and selector-extraction guarantee duties presuppose the same extraction scope, complementary',
         {'C': [125, 161, 509]}),
    458: ('direct-API functions are all output, Dead exclusion does not apply; source-path Dead exclusion is the explicit scope-disjoint case, path-widening and typed-AST duties different actions',
         {'S': [360]}),
    460: ('unknown type must not be decided as int; annotation-optional acceptance and mismatch diagnosis are complementary',
         {'C': [459, 461]}),
    463: ('annotation presence must not change generated bytes; annotation acceptance and mismatch diagnosis are complementary, presence/absence duties elsewhere and the compiler7 auto-remove reporting duty (455, shared 除去) different actions',
         {'C': [459, 461]}),
    472: ('round 9: GS initialization byte sequence is fixed across implementations (ja row; fullwidth-parenthesis duplicate of the English-marker row); tape zero-init sequence duty is a different initialization sequence, different action',
         {}),
    473: ('GS initialization byte sequence is fixed; canonical zero-initialization sequence duty is complementary canonical-form discipline',
         {'C': [48]}),
    479: ('round 9: relocation target is allocated at the head of the True# allocation range and must not overlap other uses; Keep+Append allocation-base duty and host time-write-to-relocation-slot duties are complementary, rest (tape allocation, twilight anchors, stab accounting, GS init) different actions',
         {'C': [466, 477, 478]}),
    485: ('maxStorage must not be made smaller than the existing value in Keep mode (5.7.8 table); stab/Keep allocation and GS-init duties are different actions',
         {}),
    486: ('zero-contour True#/Payload instructions must not be counted in maxSizeOfInstructions, retained existing ones are counted; zero-contour generated BytecodeLen=0 is scope-disjoint, accounting/save/direct duties different actions',
         {'S': [303]}),
    488: ('round 9: input file is opened read-only and must not be rewritten (ja row; fullwidth-parenthesis duplicate of the English-marker row); prep GS-restore duty shares only the dedicated-use word, different action',
         {}),
    489: ('input file must not be rewritten; round 9: the former temp-file-rename complementary pair left the surface channel (shared token df crossed the bound), remaining pair is the prep GS-restore duty sharing only the dedicated-use word, different action',
         {}),
    494: ('round 9: unavailable verification means must be stated as unverified, not treated as pass (ja row; fullwidth-parenthesis duplicate of the English-marker row); explicit-statement duties are complementary, prep-table and observable-use duties share only the use word, different actions',
         {'C': [477, 478]}),
    495: ('unavailable verification must not be treated as pass; explicit-statement duties are complementary disclosure, prep-skip and observable-use duties different actions',
         {'C': [477, 478]}),
    497: ('ambiguous extraction must not silently pick a candidate; diagnosing result-affecting ambiguity is complementary',
         {'C': [515]}),
    505: ('registry/body mismatch must not remain at freeze; registry sync and registry/body match duties are complementary, header-value duty different action',
         {'C': [430, 504]}),
    507: ('round 9: runtime error result must not be treated as normal completion; shift/remainder return-value duties share only the return word, different actions',
         {}),
    508: ('infinite loop / limit exceedance must not ground success; shift range-exceed note is a different action',
         {}),
    511: ('round 9: curve material judgement is certified-interval exact judgement, float estimation error must not change the conclusion; float pre-judgement strict-fallback and certified-interval decide duties are complementary',
         {'C': [133, 146]}),
    514: ('broken fonts / partial output must not be generated (listed unsupported inputs); contour requirement, segment definition and touched-point verification are different actions',
         {}),
}


def adjudication_partition(pairs, adj, label):
    by_mn = collections.defaultdict(list)
    for a, b, _t in pairs:
        by_mn[b].append(a)
    ok = sorted(by_mn) == sorted(adj)
    cats = collections.Counter()
    for b, musts in by_mn.items():
        if b not in adj:
            continue
        _why, exc = adj[b]
        named = [a for v in exc.values() for a in v]
        if len(named) != len(set(named)) \
                or not set(named) <= set(musts):
            ok = False
        for cat, lst in exc.items():
            cats[cat] += len(lst)
        cats["D"] += len(musts) - len(named)
    check(f"{label}: every pair adjudicated exactly once "
          f"({len(pairs)} pairs, {len(by_mn)} mustNot groups)",
          ok and sum(cats.values()) == len(pairs),
          f"cats={dict(cats)}")
    return cats


gen_cats = adjudication_partition(analysis["generic_pairs"],
                                  GENERIC_ADJ, "generic")
surf_cats = adjudication_partition(analysis["surface_pairs"],
                                   SURFACE_ADJ, "surface")
check("generic adjudication categories C/S/D snapshot",
      gen_cats == {"C": 27, "S": 14, "D": 200}, str(gen_cats))
check("surface adjudication categories C/S/D snapshot",
      surf_cats == {"C": 79, "S": 19, "D": 194}, str(surf_cats))

# --- synthetic injection non-vacuity (python mirror) -----------
check("surface_tokens: backtick content excluded, kinds tagged",
      ex.surface_tokens("`tape` 宣言スコープ 16 アンカー Anchor")
      == {"J:宣言", "K:スコープ", "N:16", "K:アンカー",
          "A:Anchor"})


def synth_clause(mod, obj, surf):
    return dict(modality=mod, mention=False, historical=False,
                th_emit=[], th_mention=[], has_cond=False,
                cond_mask=0, subject_mask=0, primary_subject=0,
                sec_idx=0, line=1, obj_tokens=set(obj),
                surface_tokens=set(surf))


synth = [
    synth_clause("must", {"tape"}, {"J:宣言"}),      # 0
    synth_clause("mustNot", {"tape"}, {"J:宣言"}),   # 1 generic?
    synth_clause("must", set(), {"J:宣言"}),         # 2 token-less
    synth_clause("mustNot", {"other"}, {"J:宣言"}),  # 3 surface
    synth_clause("must", {"rare"}, set()),            # 4 specific
    synth_clause("mustNot", {"rare"}, set()),         # 5 specific
    # pad tape df above 5 among eligible clauses
    synth_clause("must", {"tape"}, set()),
    synth_clause("must", {"tape"}, set()),
    synth_clause("must", {"tape"}, set()),
    synth_clause("must", {"tape"}, set()),
    synth_clause("must", {"tape"}, set()),
]
sa = ex.codeless_analysis(synth)
check("synthetic channels: generic/surface/specific disjoint "
      "and each fires",
      (0, 1) in [(a, b) for a, b, _t in sa["generic_pairs"]]
      and (2, 3) in [(a, b) for a, b, _t in sa["surface_pairs"]]
      and [(a, b) for a, b, _t in sa["pairs"]] == [(4, 5)]
      and not ({(a, b) for a, b, _t in sa["generic_pairs"]}
               & {(a, b) for a, b, _t in sa["surface_pairs"]})
      and sa["tokenless"] == [2],
      f"gen={sa['generic_pairs']} surf={sa['surface_pairs']} "
      f"spec={sa['pairs']}")

# --- main header disclosure + generator/sync checks ------------
head = main[:56000]  # widened compiler57, compiler80 (header grew; widened compiler84, not-a-proof phrase at 46064; widened compiler86; widened compiler89, not-a-proof phrase at 48879); widened compiler93, not-a-proof phrase at 52761
# Round7 integration: header disclosure moved from "must be
# regenerated at integration" to the regenerated state
# (final-spec SHA, no new pairs, re-synced). The disclosure
# requirements themselves (UNADJUDICATED residual, not a
# proof) are unchanged; only the integration-state wording
# follows the actual header (reports/round7.md).
check("main header: round7 generic+surface adjudicated, "
      "residual UNADJUDICATED, not a proof, regenerated at "
      "integration with no new pairs",
      "genericCandidatePairs" in head
      and "surface-token candidate channel" in head
      and "UNADJUDICATED residual" in head
      and "NOT a proof of absence of contradiction" in head
      and "were regenerated from the final spec" in head
      and "no new pairs" in head)
for script in ("extract_semantic71.py",
               "sync_generated_into_main.py"):
    o = subprocess.run([sys.executable, os.path.join(HERE, script),
                        "--check"], capture_output=True, text=True)
    check(f"{script} --check PASS", o.returncode == 0,
          (o.stdout.strip().splitlines() or [""])[-1][:160])

print(f"RESULT: {count - len(fails)}/{count} PASS, "
      f"{len(fails)} FAIL (FAIL = unadjudicated/stale, not "
      "absorbed; no-shared-token residual unadjudicated; "
      "absence of contradiction unproven; no GA/freeze "
      "declaration)")
sys.exit(1 if fails else 0)
