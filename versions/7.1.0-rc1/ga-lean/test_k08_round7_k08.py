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
gen = ex.pair_classification(clauses, analysis["generic_pairs"])
surf = ex.pair_classification(clauses, analysis["surface_pairs"])
check("generic tokens 16, generic pairs 225 "
      "(must 59 / mustNot 15 groups)",
      len(analysis["generic"]) == 16 and gen["n"] == 225
      and gen["distinct_must"] == 59
      and gen["distinct_mustnot"] == 15, str(gen))
check("generic classification: cond classes [111,99,14,1], "
      "same-section 18, same-line 1, subject overlap 210, "
      "primary same 97",
      gen["cond_classes"] == [111, 99, 14, 1]
      and gen["same_section"] == 18 and gen["same_line"] == 1
      and gen["subject_overlap"] == 210
      and gen["primary_same"] == 97)
check("generic shared-token counts (tape 103 is the bulk)",
      gen["shared_token_counts"] == {
          "tape": 103, "unsafe": 30, "fpgm": 24, "asm": 20,
          "stab": 16, "prep": 13, "compute": 12, "when": 12,
          ".notdef": 10, "cmap": 7, "SHPIX": 6, "PUSH": 6,
          "EdgeRef": 5}, str(gen["shared_token_counts"]))
n_tl_must = sum(1 for i in analysis["tokenless"]
                if clauses[i]["modality"] == "must")
check("token-less code-less clauses 189 (must 97 / mustNot 92)",
      len(analysis["tokenless"]) == 189 and n_tl_must == 97)
kind_counts = collections.Counter(t.split(":", 1)[0]
                                  for t in analysis["surface"])
check("surface tokens 566 (A/N/K/J kinds), surface pairs 259 "
      "(must 122 / mustNot 88 groups)",
      len(analysis["surface"]) == 566 and surf["n"] == 259
      and surf["distinct_must"] == 122
      and surf["distinct_mustnot"] == 88,
      f"kinds={dict(kind_counts)} surf={surf}")
check("surface classification: cond classes [145,107,6,1], "
      "same-section 92, same-line 25, subject overlap 124, "
      "primary same 62",
      surf["cond_classes"] == [145, 107, 6, 1]
      and surf["same_section"] == 92 and surf["same_line"] == 25
      and surf["subject_overlap"] == 124
      and surf["primary_same"] == 62)
spec_pairs = {(a, b) for a, b, _t in analysis["pairs"]}
gen_pairs = {(a, b) for a, b, _t in analysis["generic_pairs"]}
surf_pairs = {(a, b) for a, b, _t in analysis["surface_pairs"]}
check("three channels disjoint, union 65+225+259=549",
      not (spec_pairs & gen_pairs) and not (spec_pairs & surf_pairs)
      and not (gen_pairs & surf_pairs)
      and len(spec_pairs | gen_pairs | surf_pairs) == 549)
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
    r"\[([0-9, ]*)\], (\d+), (\d+)⟩")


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
    23: ("protected identifiers must not be declared; tape "
         "declaration-scope duty is a complementary restriction, "
         "other tape duties (index type, allocation, zero-init, "
         "visibility, compound-assign, parser, lvalue, locals, "
         "stab accounting) are different actions",
         {"C": [42]}),
    32: ("meta-objects must not be stored/passed via var/tape/"
         "fpgm arguments; duties are tape declaration/index/"
         "allocation/zero-init/visibility/parser/lvalue/locals/"
         "stab and fpgm frame/helper/anchor/loop duties, none "
         "requires storing a meta-object", {}),
    39: ("tape is not a first-class value; declaration-scope, "
         "compound-assign index side-effect and lvalue index-form "
         "duties are the complementary permitted forms, rest "
         "(allocation, zero-init, visibility, parser, locals, "
         "stab) different actions",
         {"C": [42, 173, 197]}),
    75: ("unsafe/asm non-0/1 values must not affect normal "
         "semantics; unsafe flag inheritance and placement duties "
         "are inside-unsafe scope, rest (anchor, INSTCTRL, asm "
         "lexical/depth, shift batching, zero-contour, visibility) "
         "different actions",
         {"S": [184, 185, 304, 374]}),
    172: ("name resolution must not be omitted in non-body "
          "positions; visibility-scope duty is complementary, rest "
          "(tape/unsafe/when/stab/GlyphID/INSTCTRL/scratch duties) "
          "different actions",
          {"C": [160]}),
    211: ("global and glyph tape slots must not overlap; "
          "declaration scope, sibling non-shared allocation, "
          "locals accounting and stab-before-tape allocation are "
          "complementary, rest different actions",
          {"C": [42, 44, 220, 394]}),
    262: (".notdef must not be cmap-mapped; cmap synthesis, "
          "GID 0, GID>=1 assignment order and Format 12 grouping "
          "are complementary, rest (prep skip, tables, "
          "zero-contour, Standalone maintenance, name resolution) "
          "different actions",
          {"C": [259, 260, 263, 267]}),
    265: ("U+FFFF -> GID>=1 must not be stored; cmap synthesis, "
          "GID 0 sentinel and Format 12 U+FFFF exclusion are "
          "complementary, rest (tables, zero-contour, Standalone) "
          "different actions",
          {"C": [259, 260, 267]}),
    311: ("promoted SHPIX displacement must not be inline-pushed; "
          "EdgeRef Shift batching duties are complementary, rest "
          "(anchor init, EdgeRef definition, locals, asm depth, "
          "peak definition, assignment PUSH, slot recovery, "
          "exceptions target) different actions",
          {"C": [290, 291]}),
    325: ("no shadow save/restore around asm blocks; prep-level "
          "shadow backup / GS restore duty is a different timing "
          "scope, rest (anchor, INSTCTRL, asm lexical/depth, "
          "shift, SCANCTRL reissue, flag inheritance) different "
          "actions",
          {"S": [349]}),
    331: ("shadowing redeclaration is prohibited; tape "
          "declaration places and visibility scope are "
          "complementary, sibling-block same-name tape is "
          "scope-disjoint (neither sibling is an outer scope; "
          "3.7 rule 3 makes it legal), rest (allocation, "
          "zero-init, parser, locals, frame/helper, GS init) "
          "different actions",
          {"C": [42, 160], "S": [44]}),
    362: ("direct geometry/when/stab prohibited in composite "
          "glyphs; when-delta, first-match, when-range and "
          "stab-allocation duties apply to simple glyphs / glyphs "
          "with stab, rest (global INSTCTRL, locals, GlyphID, "
          "scratch, flag inheritance) different actions",
          {"S": [295, 306, 308, 394]}),
    366: ("guard omission must not propagate outside unsafe; "
          "flag inheritance and placement duties are inside-"
          "unsafe scope, visibility and zero-contour duties "
          "different actions",
          {"S": [184, 185, 304, 374]}),
    396: ("stab allocation must not overlap locals/scratch/tape; "
          "same-item 20-slot accounting, tape non-shared "
          "allocation and locals accounting are complementary, "
          "rest (tape declaration/index/zero-init/parser/lvalue) "
          "different actions",
          {"C": [44, 220, 394]}),
    403: ("Modify tape follows the same rules and zero-init must "
          "not be replaced by a back-jump loop; sibling "
          "non-shared allocation, zero-init, unsafe clamp "
          "omission and zero-init timing are complementary, rest "
          "(declaration, index, visibility, parser, locals, "
          "unsafe placement, stab) different actions",
          {"C": [44, 45, 51, 53]}),
}

# --- surface-pair adjudication (round 7) -----------------------
# Human adjudication of all 259 token-less surface pairs,
# grouped by mustNot clause (88 groups; duplicate marker rows
# 106/107, 398/399, 401/402, 406/407, 459/460 share the same
# adjudication).  Segment-ambiguous prohibitions were read
# with section context (e.g. 19 is comment nesting in 2.3,
# 454 is maxStorage in the 5.7.8 table).  None is a confirmed
# contradiction; absence is not proven.
SURFACE_ADJ = {
    1: ("physical limits must not be silently truncated; shift "
        "expansion duty only notes the range-exceed reference, "
        "different action", {}),
    3: ("ambiguous input must not silently become implementation-"
        "defined; diagnosing result-affecting ambiguity is "
        "complementary, numeric conversion rounding is a defined "
        "conversion, different action", {"C": [480]}),
    4: ("contour input must not be guessed from declarations; "
        "determinism for identical inputs and undetermined-"
        "instead-of-guessing are complementary",
        {"C": [2, 141]}),
    9: ("onCurve omission must not be read as on-curve; the "
        "off-curve segment definition presupposes the on/off-"
        "curve distinction, complementary", {"C": [80]}),
    19: ("comment nesting is prohibited (2.3); nested unsafe "
         "chains are a scope-disjoint construct, tape-type parser "
         "nesting is a different action",
         {"S": [185, 304]}),
    32: ("meta-objects must not enter runtime memory; runtime "
         "slot guards and shift guard are different actions", {}),
    39: ("tape is not a first-class value; string escape and "
         "arithmetic return-value duties are different actions",
         {}),
    47: ("out-of-range dynamic index must not silently access a "
         "neighbour slot; Safe clamp duties are complementary, "
         "unsafe clamp omission is scope-disjoint",
         {"C": [48, 49], "S": [51]}),
    52: ("unprovable Safe access must not switch to diagnostic "
         "stop per implementation; unsafe clamp omission is "
         "scope-disjoint", {"S": [51]}),
    65: ("constancy requirement must not extend to unlisted "
         "contexts; context-keyword matching is a different "
         "context notion", {}),
    67: ("implicit type coercion is prohibited; void implicit "
         "return is a different implicitness", {}),
    75: ("unsafe/asm non-0/1 must not affect normal semantics; "
         "diagnosing result-affecting ambiguity is complementary",
         {"C": [480]}),
    76: ("unlisted unit/operation overflow must not be "
         "implementation-defined; locals accounting and defined "
         "slot-guard behaviour are different actions", {}),
    84: ("exact rational judgement must not be changed by float "
         "rounding; pair formation, material identity, candidate "
         "merge, float-only-if-result-unchanged and refine-or-"
         "exact duties are complementary",
         {"C": [98, 101, 108, 109, 123, 135]}),
    86: ("coordinate coincidence alone must not merge vertices; "
         "consecutive collinear merge and same-physical-stem "
         "merge are scope-disjoint merge grounds, EdgeRef "
         "definition and outline preservation different actions",
         {"S": [81, 108, 109]}),
    88: ("curve segment candidates must not be truncated to "
         "chord endpoints; onCurve requirement and whole-segment "
         "candidate duty are complementary, when-range and "
         "outline preservation different actions",
         {"C": [8, 80]}),
    90: ("slanted edges must not change the constituent set; "
         "candidate identity, tie judgement and slanted-edge "
         "same-rule duties are complementary, INSTCTRL duty "
         "different action", {"C": [82, 113, 151]}),
    92: ("overlap <1/2 or non-positive facing distance is not a "
         "candidate; MIRP flag duty is a different action", {}),
    93: ("same-segment candidate edges must not form a pair; "
         "pair-formation duty states the same-segment prohibition "
         "itself, complementary", {"C": [98]}),
    94: ("intersecting belonging-segment sets must not form a "
         "pair; constituent-whole and pair-formation duties are "
         "complementary, identity/keep-separate/merge duties "
         "different actions", {"C": [89, 98]}),
    95: ("intersecting constituent sets must not form a pair; "
         "pair-formation duty is complementary, identity and tie "
         "judgement different actions", {"C": [98]}),
    96: ("excluded pairs must not block farther pairs; cmap "
         "U+FFFF exclusion and Dead-function exclusion are "
         "different exclusions", {}),
    97: ("corner-vertex sharing is normal, only pair-boundary "
         "sharing is prohibited (clarification); program-quantity "
         "distinction is a different action", {}),
    99: ("non-minimum-mean high edge is not a candidate; "
         "minimum-mean pair formation is complementary, "
         "representative point and merge duties different actions",
         {"C": [98]}),
    102: ("coverage must not be decided by control-polygon "
          "approximation; material identity, mathematical-"
          "definition and approximation-must-not-change duties "
          "are complementary, stab interpolation definition is a "
          "different action", {"C": [101, 123, 124]}),
    104: ("numeric approximation must not change the threshold "
          "conclusion; same-segment consider-everything duty is "
          "complementary, segment/identity/material duties "
          "different actions", {"C": [103]}),
    105: ("void/cavity-crossing pairs are not candidates; "
          "material-identity duty is the complementary ground",
          {"C": [101]}),
    106: ("extraction thresholds are fixed values, must not be "
          "changed by implementations; numeric-literal, direction, "
          "collinear and slanted-edge duties are different actions",
          {}),
    107: ("duplicate marker row of 106; same adjudication", {}),
    117: ("alias declaration alone must not be tie-judged as "
          "pair-wide use; memberless extraction being pair use is "
          "the use-site scope, quantity distinction different "
          "action", {"S": [116]}),
    119: ("candidate edges must not be partially selected by "
          "material/contour/Y; identity and merge duties are "
          "different actions", {}),
    125: ("float pre-judgement approximation must not change the "
          "conclusion; same-segment strict-judgement duty is "
          "complementary, representative-case determinism "
          "different action", {"C": [124]}),
    129: ("generation must not re-extract by selector name; "
          "same-segment same-rule duty is complementary",
          {"C": [128]}),
    130: ("Modify curve_extreme must not have per-path semantics; "
          "U04 merge, extraction API, undefined-Modify diagnosis, "
          "guard replacement and typed-AST duties are different "
          "actions", {}),
    131: ("flat contour pieces must not tie-compete with "
          "themselves; collinear merge constituent-whole duty is "
          "complementary, slanted-edge/INSTCTRL/stab duties "
          "different actions", {"C": [81]}),
    133: ("coverage finite procedure must not be changed by "
          "float error; material identity and finite-refinement "
          "undetermined duties are complementary",
          {"C": [101, 141]}),
    134: ("no extra tolerance may be added to the threshold; CLI "
          "file-option duty shares only the word for addition, "
          "different action", {}),
    137: ("certifiable band position must not be left "
          "undetermined by float closeness; refine-or-exact and "
          "same-segment decide duties are complementary, finite "
          "refinement limit is the scope-disjoint uncertifiable "
          "case", {"C": [135, 136], "S": [141]}),
    139: ("result-neutral / selection-irrelevant undetermined "
          "pairs must not be a diagnostic reason; decide-when-"
          "certifiable duty is complementary, finite-limit "
          "undetermined and diagnose-affecting-ambiguity are "
          "scope-disjoint cases, identity/tie/selection/shift "
          "duties different actions",
          {"C": [136], "S": [141, 480]}),
    142: ("representation normalization must not be done "
          "silently; OpenType-spec, INSTCTRL and arithmetic "
          "normalization duties are different actions", {}),
    146: ("axis inference / phase / diagnostic priority must not "
          "change via alias; Keep allocation duty is a different "
          "action", {}),
    149: ("AlignToGrid integration must not be omitted because "
          "of another pair; candidate-edge merge duties are a "
          "different merge", {}),
    166: ("block-scope/shadowing rules must not vary between "
          "implementations; sibling tape allocation under the "
          "same block-scope rule is complementary",
          {"C": [44]}),
    171: ("identifier case must not ground name-resolution "
          "classification; the three duties share only the number "
          "16, different actions", {}),
    172: ("name resolution must not be omitted in non-body "
          "positions; selector property table and body-scan "
          "duties are different actions", {}),
    175: ("right-hand side effects must not change the left-hand "
          "address; exactly-once evaluation and assignment "
          "sequence duties are complementary, type-match/lvalue/"
          "expr-statement/frame-address/exceptions duties "
          "different actions", {"C": [173, 334]}),
    195: ("path-dependent stack depth must not silently remain; "
          "frame-address and GS-init independence duties are "
          "different actions", {}),
    206: ("physical placement must not change acceptance/"
          "diagnostics/semantics; selection determinism and shift "
          "duties are different actions", {}),
    207: ("unlisted placement/order changes are prohibited "
          "without equivalence proof; individual allocation, "
          "clamp proof and individual-term duties are different "
          "actions", {}),
    209: ("GPOS/GSUB LookupList order must not change; record "
          "tag-order duty is complementary, Standalone "
          "maintenance different action", {"C": [208]}),
    210: ("preserved Modify GPOS/GSUB must not change; record "
          "tag-order sorting is the Standalone scope, "
          "scope-disjoint", {"S": [208]}),
    213: ("judgement must not change with optimization/helper/"
          "anchor choices; virtual-anchor placement/init/"
          "accounting duties are complementary canonical "
          "accounting, size/peak/type-anchor duties different "
          "actions", {"C": [36, 37, 228]}),
    215: ("smaller actual generation must not accept over-"
          "canonical-limit programs; actual<=canonical and "
          "quantity-distinction duties are complementary, rest "
          "different actions", {"C": [214, 440]}),
    217: ("over-limit fonts must not silently be output; "
          "zero-init back-jump limit duty is a different limit",
          {}),
    218: ("Dead functions must not be included in output; "
          "Dead-exclusion duty is complementary",
          {"C": [340]}),
    224: ("references must not be cancelled by constant operand "
          "or algebraic identity; remainder sign, locals, operand "
          "save, constant push and shift duties are different "
          "actions", {}),
    265: ("U+FFFF -> GID>=1 must not be stored; outputting both "
          "Format 4/12 with the sentinel is complementary, "
          "reserved-slot guard different action",
          {"C": [266]}),
    299: ("minimum_distance bit must not remain; comparison "
          "table, stem, uniqueness, fallback, shift-range and CVT "
          "duties are different actions", {}),
    311: ("promoted SHPIX displacement must not be inline-pushed; "
          "displacement encoding duty is complementary, overflow-"
          "equivalence duties different actions",
          {"C": [309]}),
    324: ("subset-restore optimization must not change the "
          "restore sequence or length accounting; guard-length "
          "accounting and restore-all duties are complementary, "
          "prep GS restore different action",
          {"C": [321, 323]}),
    325: ("no shadow save/restore around asm blocks; shadow-slot "
          "guard duty is a different action", {}),
    331: ("shadowing redeclaration is prohibited; for-scope "
          "visibility duty is complementary", {"C": [335]}),
    338: ("recursion is prohibited; self-slot recovery duty is a "
          "different action", {}),
    348: ("unimplemented/mismatching acceptance results must not "
          "be treated as success; program/call/mismatch/quantity "
          "duties are different actions", {}),
    356: ("pure computation must not implicitly access composite "
          "contour points; clamp-omission access and implicit "
          "return are different actions", {}),
    362: ("direct geometry/when/stab prohibited in composite "
          "glyphs; BOM tolerance shares only the word for "
          "allowance, different action", {}),
    396: ("stab allocation must not overlap locals/scratch/tape; "
          "scratch-slot guard duty is complementary slot "
          "discipline", {"C": [317]}),
    398: ("Standalone fixed values must not apply to Modify; "
          "header fixed-value duty is the Standalone scope, "
          "scope-disjoint, processing duties different actions",
          {"S": [274]}),
    399: ("duplicate marker row of 398; same adjudication",
          {"S": [274]}),
    401: ("Modify profile must not change reserved words/EBNF/"
          "diagnostic priority; asm reserved-word relaxation is "
          "the pre-existing lexical exception scope, EBNF "
          "acceptance different action", {"S": [188]}),
    402: ("duplicate marker row of 401; same adjudication",
          {"S": [188]}),
    406: ("silently converted broken fonts must not be output; "
          "numeric conversion duty is a defined conversion, "
          "different action", {}),
    407: ("duplicate marker row of 406; same adjudication", {}),
    425: ("Phantom Points must not be included in Modify "
          "extraction/counts; extraction API, extraction "
          "determinism and selector-extraction guarantee duties "
          "presuppose the same extraction scope, complementary",
          {"C": [116, 151, 475]}),
    431: ("direct-API functions are all output, Dead exclusion "
          "does not apply; source-path Dead exclusion is the "
          "explicit scope-disjoint case, path-widening and "
          "typed-AST duties different actions",
          {"S": [340]}),
    433: ("unknown type must not be decided as int; annotation-"
          "optional acceptance and mismatch diagnosis are "
          "complementary", {"C": [432, 434]}),
    436: ("annotation presence must not change generated bytes; "
          "annotation acceptance and mismatch diagnosis are "
          "complementary, presence/absence duties elsewhere "
          "different actions", {"C": [432, 434]}),
    443: ("GS initialization byte sequence is fixed; canonical "
          "zero-initialization sequence duty is complementary "
          "canonical-form discipline", {"C": [45]}),
    454: ("maxStorage must not be made smaller than the existing "
          "value in Keep mode (5.7.8 table); stab/Keep allocation "
          "and GS-init duties are different actions", {}),
    455: ("zero-contour True#/Payload instructions must not be "
          "counted in maxSizeOfInstructions, retained existing "
          "ones are counted; zero-contour generated BytecodeLen=0 "
          "is scope-disjoint, accounting/save/direct duties "
          "different actions", {"S": [284]}),
    457: ("input file must not be rewritten; temp-file atomic "
          "rename output duty is complementary, file-specification "
          "and INSTCTRL duties different actions",
          {"C": [458]}),
    459: ("partial output must not remain on failure; temp-file "
          "rename duty is complementary, file-specification duty "
          "different action", {"C": [458]}),
    460: ("duplicate marker row of 459; same adjudication",
          {"C": [458]}),
    462: ("unavailable verification must not be treated as pass; "
          "explicit-statement duties are complementary disclosure, "
          "prep-skip and observable-use duties different actions",
          {"C": [447, 448]}),
    464: ("ambiguous extraction must not silently pick a "
          "candidate; diagnosing result-affecting ambiguity is "
          "complementary", {"C": [480]}),
    472: ("registry/body mismatch must not remain at freeze; "
          "registry sync and registry/body match duties are "
          "complementary, header-value duty different action",
          {"C": [408, 471]}),
    474: ("infinite loop / limit exceedance must not ground "
          "success; shift range-exceed note is a different "
          "action", {}),
    479: ("broken fonts / partial output must not be generated "
          "(listed unsupported inputs); contour requirement, "
          "segment definition and touched-point verification are "
          "different actions", {}),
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
      gen_cats == {"C": 27, "S": 14, "D": 184}, str(gen_cats))
check("surface adjudication categories C/S/D snapshot",
      surf_cats == {"C": 68, "S": 18, "D": 173}, str(surf_cats))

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
head = main[:8000]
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
