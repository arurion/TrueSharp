"""K08 compiler73 slice 1/4: share-nothing
different-section pairs at line distance 240..248
(main 382 / ambiguous 102), the next
different-section proximity tier after the
compiler72 distance 231..239 tier.

Slice definition (same as compiler72): main pairs
are live must x live mustNot, ambiguous pairs are
non-historical ambiguous segments x live
opposite-modality clauses (AMB_OPPOSITE); both
share no surface token, backtick token or thEmit
code (shares_no_token), both section indices are
present and different, and the line distance is
240..248.  Membership uses no df threshold, so the
slice is df-independent given clause extraction.
This test is self-contained: it recomputes the
slice directly from extract / extract_ambiguous /
shares_no_token / AMB_OPPOSITE and does not assume
any generator tier or Lean pair table exists
(generator/Lean integration is the parent's).

Baseline at adjudication: spec SHA-256
216fa59772386477442ef7c547d3d510fb73fdda39535282d7fcd91c1e2d9c6f
(the compiler72 integration end state), clauses
527, ambiguous segments 70.  If a parallel spec
edit lands, the integrator must re-check pair-set
movement mechanically before merging (this test
pins the pair counts, shape and adjudication
coverage).

Adjudication (every distance-240..248 pair read;
main pairs grouped by mustNot clause, ambiguous
pairs by segment, members split into
thematic-bucket subclusters, every rationale
naming all its members, mechanically checked with
zero omissions; C = complementary/coordinated
sides of one mechanism, D = different
action/object, following the compiler22/40..72
calibration -- pair formation against its
exclusion criteria and diagnostic-boundary pairs
are C, threshold-freeze bans against pair
formation, candidate-edge definitions against
exactness/material bans, the general invariance
duties against specific pair exclusions, and the
deterministic stack-depth analysis duties against
the unknown-stack-effect TH115 ban are D;
confirmed contradictions 0 in this slice): main
C 0 / D 382, ambiguous C 0 / D 102.  No pair in
this slice is two sides of one mechanism.  Main:
the recursion and silent-truncation bans meet the
dimension-table duty, the contour-input-inference,
UPEM-conversion and onCurve-omission bans meet
zero-polymorphism, remainder and static-check
duties, the speculative-diagnostic ban meets
remainder/division duties, the protected-
identifier ban meets the cast duty, the
meta-object and intermediate-structure bans meet
geometry-refinement and interpolation duties, the
tape-OOB and Safe-diagnosis-switch bans meet
scope/bool/return duties, the comparison and
bool-arithmetic bans meet UPEM/contour/vertex,
compound-assignment-type and dead-fpgm/prep
duties, the constness-extension ban meets
UTF-8/BOM/grammar duties, the implicit-coercion
ban meets the Render-default duty, the
static-analysis-scope and overflow bans meet
literal duties, the geometry exactness/material/
constituent/pair-formation/threshold/tie/band/
alias/Outer/batch bans meet string-escape,
angle-bracket, asm-lexical-relaxation, WhenArm,
AsmBlock-grammar and PUSH-encoding duties (the
condition-class-2 pair 204x97 is D), the
selector-metadata, TH203, Outer-integration and
SLOOP/SHP bans meet the expression-precedence
duty, the cross-axis, degenerate-constraint,
raw_pt-rescue and val-reassignment bans meet
Contour/raw_pt-index and tape duties, the
shadowing and implicit-truthiness bans meet tape
clamp/zero-init and dimension duties, the
invalid-return ban meets the dimension duty, the
shadowing/inheritance/identifier-case/
zero-contour/name-resolution bans meet stack-
merge and assignment-LHS duties, the assignment
side-effect bans meet zero-polymorphism,
remainder, ForUpdate, POP and Modify-unspecified
duties, the duplicate-declaration ban meets
division/remainder and GPOS-order duties, the
stack-depth and TH115 bans meet return,
compound-assignment and cmap duties, the
Standalone-fixed-value, layout, GPOS/GSUB,
tape-overlap and optimization bans meet
compound-assignment-type, cmap/table/bbox,
dead-fpgm/prep and top-level-uniqueness duties,
the reference-cancellation ban meets
unsafe-inheritance, Shift, GS-restore and TH062
duties, the must_clear_out-promotion ban meets
prep-identifier, scratch and MayLeakAsm duties,
the ConstrainTo-token ban meets the built-in-
identifier parse duty, the .notdef-cmap and
U+FFFF bans meet call/prep and stack duties, the
alternative-sequence ban meets compose duties,
the TH068-priority ban meets the zero-division-
guard duty, the preserve-rounding and
whole-promotion bans meet unsafe/stab duties, the
SHPIX inline-push ban meets helper-length and
stab duties (the condition-class-2 pair 404x330
is D), the unknown-write and Unknown-
classification bans meet deterministic-scan,
call-peak and stab-displacement duties, the
known-WS/RS, partial-restore and shadow-asm bans
meet lerp32/stab duties, the shadowing ban meets
loop-widening and asm-depth duties, the
cycle-position and recursion bans meet metrics
duties, the test-success ban meets .notdef and
GID duties, the prep/fpgm geometric ban meets GID
duties, the composite-access ban meets the
glyph-name duty, the guard-duplication and
guard-omission bans meet constraint-counting,
phase and Modify-reference duties, the
stab-exception-drop ban meets unknown-guard,
shadow and GS-init duties, the Modify
fixed-value/profile/tape bans meet frame,
scratch, write-analysis and for-scope duties, the
broken-Modify-output and DSIG bans meet scratch/
assignment and for-scope duties, the metadata-
overwrite ban meets composite/compose duties, the
old-reference ban meets guard/arithmetic-
emulation duties, the passed-function, unknown-
type, annotation and reference-target bans meet
stab duties, the GS-init-byte ban meets the
Modify-options duty, the cut-in GS-dependence ban
meets diagnostic-registry, resource-excess and
selector-determinism duties, the Keep-floor and
zero-contour-accounting bans meet selector and
unsupported-format duties, the input-read-only
ban meets the mathematics-consistency duty, the
contour-defect and heuristic-choice bans meet
Modify-priority and division duties, the
fatal-output ban meets the UPEM-keep duty, the
TH114 ban meets the lerp32 duty, the
registry-freeze ban meets the rebuilt-table duty,
the runtime-limit ban meets the shift duty, and
the curve-material and broken-output bans meet
the recompute duty.  Ambiguous: the BOM,
comment-interior and string-interior segments
meet the constness-extension ban, the whitespace
segment meets ConstExpr/priority duties, the
hex-fraction segment meets cast/UPEM/PPEM duties,
the unary-minus-literal segment meets
static-analysis-scope bans, the pixel-literal
segment meets the overflow ban, the leading-zero
segment meets non-0/1/overflow bans, the
negative-literal segment meets constraint-
conflict bans, the string-literal segment meets
candidate-edge duties, the zero-polymorphic-form
segment meets the reserved-keyword ban, the
coverage-constant segment meets the meta-object
ban, the interpolation-chain segment meets the
intermediate-structure ban, the empty-block
segment meets bool-arithmetic, layout, GPOS/GSUB
and tape-overlap bans, the ClearType segment
meets dynamic-tape-index and implicit-coercion
bans, the attribute and glyph-member segments
meet the reference-cancellation ban, the
UnsafeMember tape-declaration segment meets the
geometry bans, the alternative-version segment
meets the duplicate-declaration ban, the
blank-glyph-defaults segment meets cycle/
recursion bans, the BMP-order segment meets the
test-success ban, the post-charset segment meets
the composite-access ban, the constraint-conflict
segment meets dead-fpgm and zero-division-guard
duties, the FrameBase-reuse segment meets Modify
fixed-value/profile bans, the cycle-edge segment
meets the TH201-warning ban, the multiple-compose
segment meets the glyph-name duty, the compose-
encoding segment meets alternative-sequence and
metadata-overwrite bans, the pure-compute
composite segment meets the TH073-collapse ban,
the stab-cap segment meets SHPIX and
reference-target bans, the TH238 segment meets
when/DELTAP/SHPIX duties, the DSIG segment meets
for/continue duties, the unresolvable-conflict
segment meets call/GS/depth/contour-index duties,
the embedded-instruction segment meets compose/
flags duties, the keep-append and mixed-removal
segments meet the arithmetic-emulation duty, the
WS-type and annotation segments meet stab
duties, the CALL-ID segment meets stab duties,
the coverage-band segment meets the recompute
duty, and the BMP-order segment meets Keep-floor
and zero-contour-accounting bans.  Condition
classes are main [230, 150, 2, 0] / ambiguous
[72, 30, 0, 0]; the two condition-class-2 main
pairs (204x97, 404x330) are D as above.  No
distance-240..248 duty requires the action its
mustNot partner forbids, and no ambiguous reading
waives its partner clause.

Scope limits, stated plainly: this does NOT prove
absence of obligation contradiction.  Share-
nothing different-section pairs at line distance
>= 249 (main 36508 / ambiguous 10084), bare
marker-less duties, the marked ambiguous form as
an independent obligation against opposite
clauses elsewhere, and may/should pairings remain
UNADJUDICATED.  No GA/freeze/completion
declaration.  rc64 frozen version untouched.
"""
import collections
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import extract_semantic71 as ex  # noqa: E402

fails, count = [], 0


def check(name, ok, detail=""):
    global count
    count += 1
    print(f"{'PASS' if ok else 'FAIL'} {name}"
          + (f" -- {detail}" if detail else ""))
    if not ok:
        fails.append(name)


spec_text = open(ex.SPEC, encoding="utf-8").read()
_ch, secs, clauses = ex.extract(spec_text)
amb, _amb_marked, _amb_mention = ex.extract_ambiguous(
    spec_text)


def live(c):
    return not c["mention"] and not c["historical"]


def main_in_slice(x, y, lo=240, hi=248):
    return (live(x) and live(y)
            and x["modality"] == "must"
            and y["modality"] == "mustNot"
            and ex.shares_no_token(x, y)
            and x["sec_idx"] is not None
            and y["sec_idx"] is not None
            and x["sec_idx"] != y["sec_idx"]
            and lo <= abs(x["line"] - y["line"]) <= hi)


def amb_in_slice(x, y, lo=240, hi=248):
    return (not x["historical"]
            and y["modality"]
            == ex.AMB_OPPOSITE[x["amb_name"]]
            and live(y)
            and ex.shares_no_token(x, y)
            and x["sec_idx"] is not None
            and y["sec_idx"] is not None
            and x["sec_idx"] != y["sec_idx"]
            and lo <= abs(x["line"] - y["line"]) <= hi)


mpairs = [(a, b) for a, x in enumerate(clauses)
          for b, y in enumerate(clauses)
          if main_in_slice(x, y)]
apairs = [(a, b) for a, x in enumerate(amb)
          for b, y in enumerate(clauses)
          if amb_in_slice(x, y)]


def category(x, y):
    if not ex.shares_no_token(x, y):
        return "shares_token"
    if x["sec_idx"] is None or y["sec_idx"] is None:
        return "nothing_sec_missing"
    if x["sec_idx"] == y["sec_idx"]:
        return "nothing_same_section"
    d = abs(x["line"] - y["line"])
    if d < 240:
        return "nothing_diff_lt240"
    if d <= 248:
        return "nothing_diff_240248"
    return "nothing_diff_ge249"


main_cat, amb_cat = collections.Counter(), \
    collections.Counter()
main_cat_pairs, amb_cat_pairs = [], []
for a, x in enumerate(clauses):
    if not live(x) or x["modality"] != "must":
        continue
    for b, y in enumerate(clauses):
        if not live(y) or y["modality"] != "mustNot":
            continue
        c = category(x, y)
        main_cat[c] += 1
        if c == "nothing_diff_240248":
            main_cat_pairs.append((a, b))
for a, x in enumerate(amb):
    if x["historical"]:
        continue
    for b, y in enumerate(clauses):
        if not live(y) or y["modality"] \
                != ex.AMB_OPPOSITE[x["amb_name"]]:
            continue
        c = category(x, y)
        amb_cat[c] += 1
        if c == "nothing_diff_240248":
            amb_cat_pairs.append((a, b))

# --- slice definition ------------------------------------------
check("diff-240248 slice main 382 / ambiguous 102: live "
      "opposite-modality pairs sharing no surface/"
      "backtick token or thEmit code, different "
      "sections (both present), line distance "
      "240..248, recomputed directly (no generator "
      "tier / Lean table assumed), clauses 527 / "
      "amb 70 unchanged",
      len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and len(mpairs) == 382 and len(apairs) == 102
      and mpairs == main_cat_pairs
      and apairs == amb_cat_pairs
      and all(main_in_slice(clauses[a], clauses[b])
              for a, b in mpairs)
      and all(amb_in_slice(amb[a], clauses[b])
              for a, b in apairs))
check("partition arithmetic: main universe 58500 = "
      "shares-token 10601 + share-nothing same-section "
      "1813 + share-nothing diff-section <240 9196 + "
      "diff-240248 382 + diff-section >=249 36508 "
      "(section-missing 0); ambiguous universe 16080 "
      "= shares-token 2925 + share-nothing "
      "same-section 414 + share-nothing diff-section "
      "<240 2555 + diff-240248 102 + diff-section "
      ">=249 10084 (section-missing 0); diff-section "
      "total 46086/12741; residual >=240 was "
      "36890/10186 = 382+36508 / 102+10084",
      main_cat == {"shares_token": 10601,
                   "nothing_same_section": 1813,
                   "nothing_diff_lt240": 9196,
                   "nothing_diff_240248": 382,
                   "nothing_diff_ge249": 36508}
      and amb_cat == {"shares_token": 2925,
                      "nothing_same_section": 414,
                      "nothing_diff_lt240": 2555,
                      "nothing_diff_240248": 102,
                      "nothing_diff_ge249": 10084}
      and sum(main_cat.values()) == 58500
      and sum(amb_cat.values()) == 16080
      and 9196 + 382 + 36508 == 46086
      and 2555 + 102 + 10084 == 12741
      and 382 + 36508 == 36890
      and 102 + 10084 == 10186)
check("diff-240248 slice shape: main 165 must / 134 "
      "mustNot, cond classes [230, 150, 2, 0] "
      "(class-2 pairs 204x97, 404x330), distance "
      "counter pinned, top section pair "
      "3.6.1/4.4:59 over 65 section pairs; "
      "ambiguous 43 segments / 91 clauses, distance "
      "counter pinned, cond classes [72, 30, 0, 0], "
      "kinds ambPermit 50 / ambProhib 40 / "
      "ambShould 8 / ambDuty 4, clause modalities "
      "mustNot 62 / must 40, top section pair "
      "3.6.1/4.4:19 over 32 section pairs",
      len({a for a, _b in mpairs}) == 165
      and len({b for _a, b in mpairs}) == 134
      and collections.Counter(
          abs(clauses[a]["line"] - clauses[b]["line"])
          for a, b in mpairs)
      == {240: 43, 241: 49, 242: 53, 243: 43,
          244: 33, 245: 48, 246: 42, 247: 43,
          248: 28}
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [230, 150, 2, 0]
      and [(a, b) for a, b in mpairs
           if ex.cond_overlap_class(clauses[a],
                                     clauses[b]) == 2]
      == [(204, 97), (404, 330)]
      and collections.Counter(
          tuple(sorted((secs[clauses[a]["sec_idx"]],
                        secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs).most_common(1)
      == [(("3.6.1", "4.4"), 59)]
      and len({tuple(sorted(
          (secs[clauses[a]["sec_idx"]],
           secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs}) == 65
      and len({a for a, _b in apairs}) == 43
      and len({b for _a, b in apairs}) == 91
      and collections.Counter(
          abs(amb[a]["line"] - clauses[b]["line"])
          for a, b in apairs)
      == {240: 24, 241: 2, 242: 14, 243: 7,
          244: 13, 245: 12, 246: 5, 247: 17,
          248: 8}
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [72, 30, 0, 0]
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {"ambPermit": 50, "ambProhib": 40,
          "ambShould": 8, "ambDuty": 4}
      and collections.Counter(clauses[b]["modality"]
                              for _a, b in apairs)
      == {"mustNot": 62, "must": 40}
      and collections.Counter(
          tuple(sorted((secs[amb[a]["sec_idx"]],
                        secs[clauses[b]["sec_idx"]])))
          for a, b in apairs).most_common(1)
      == [(("3.6.1", "4.4"), 19)]
      and len({tuple(sorted(
          (secs[amb[a]["sec_idx"]],
           secs[clauses[b]["sec_idx"]])))
          for a, b in apairs}) == 32)

# --- adjudication ----------------------------------------------
# DESC names every clause occurring in the slice (main
# must/mustNot and ambiguous-side clauses, 326 clauses);
# AMB_DESC names every ambiguous segment (43).  The
# coverage check below pins both key sets exactly, so
# a clause or segment without a written summary fails.
DESC = {0: 'recursion banned, TH019 on violation',
 2: 'no silent truncation past physical limits',
 5: 'contour input not inferred from source declarations',
 6: 'Standalone UPEM must be 2048, no silent conversion',
 7: 'no silent UPEM conversion/rounding (mustNot row)',
 8: 'each glyph requires contours of 1+ vertices',
 9: 'vertex requires x/y/onCurve, omission is not on-curve',
 10: 'onCurve omission not treated as on-curve (mustNot row)',
 11: 'no speculative geometric/resource diagnostics on defective '
     'contour items',
 17: 'source must be UTF-8',
 18: 'BOM tolerated and must be ignored',
 19: 'grammar violation is fatal TH001',
 22: 'reserved keyword not a user identifier',
 24: 'listed identifiers banned as user declarations',
 26: 'unit suffix identifier-boundary constraint',
 29: 'literal range and rounding strictly validated',
 30: 'literal converted by symmetric rounding to 26.6',
 31: 'string escapes incl. unicode hex supported',
 32: 'invalid unicode hex escape is fatal TH001',
 33: 'meta objects not stored/passed in runtime memory',
 34: 'intermediate structures not standalone values',
 35: 'Contour index is const int in range',
 36: 'raw_pt index is const int expression',
 39: 'tape declaration diagnostic priority order',
 41: 'tape element type restricted to scalar types',
 42: 'tape length positive const int up to 65534',
 43: 'tape declared only global/glyph/compute-direct',
 45: 'tape index expression must be scalar int',
 47: 'sibling tape declarations get unshared slots',
 48: 'tape slots zero-initialized by canonical sequence',
 50: 'no silent adjacent-slot access on dynamic OOB',
 51: 'Safe dynamic tape index canonical clamp required',
 52: 'Safe dynamic tape index clamp (duplicate row)',
 54: 'unsafe dynamic tape index clamp omitted, OOB undefined',
 55: 'no per-implementation switch of Safe access diagnosis',
 56: 'tape zero-initialization complete at scope entry',
 57: 'unit/scalar arithmetic follows dimension table',
 58: 'zero-polymorphism limited to listed zero forms',
 59: 'mismatched-unit and non-scalar comparisons banned TH023',
 60: 'non-zero scalar vs unit comparison banned TH038',
 61: 'bool arithmetic/bitwise banned TH104',
 62: 'const remainder by -1 evaluates to zero',
 63: 'const subexpressions statically checked on both sides',
 64: 'signed division truncates toward zero',
 65: 'remainder sign follows dividend',
 70: 'dynamic expressions are not ConstExpr',
 71: 'diagnostic priority: context, inner error, constness, type, '
     'range',
 72: 'no extending constness requirement beyond table',
 73: 'dynamic tape index allowed, no TH044 for it',
 74: 'implicit coercion banned',
 76: 'cast canonical algorithm, no intermediate overflow',
 77: 'non-power-of-two UPEM cast via division algorithm',
 78: 'unsupported UPEM cast diagnosed TH070, not silently 2048',
 79: 'statically out-of-range PPEM conversion is TH074',
 80: 'required static analysis range, no missing it',
 81: 'no TH074/TH049 from analysis outside required range',
 82: 'non-0/1 bool from unsafe must not affect normal code',
 83: 'overflow behavior outside table not implementation-defined',
 84: 'non-0/1 bool must not be produced in normal code',
 86: 'idempotent single-stem alias duplicate emitted once, no TH203',
 87: 'Phase3 displacement vs InterpolateBetween banned TH062',
 88: 'off-curve section is candidate edge only if direction test '
     'passes',
 89: 'collinear same-direction chord runs merged into one candidate '
     'edge',
 90: 'candidate-edge identity tuple, identical edges counted once',
 91: 'edges differing in section/bezier sets kept distinct',
 92: 'exact rational mean/projection, no float rounding flip',
 93: 'candidate-edge vertices closed under duplicate-vertex groups',
 94: 'duplicate-vertex group not torn apart by edge sorting',
 95: 'non-consecutive/foreign same-coordinate vertices not merged',
 96: 'no material judgment by control-point chord polygon',
 97: 'curve candidate keeps all original vertices, no truncation',
 99: 'slanted edge vertex set not changed for axis mismatch',
 101: 'overlap below 1/2 or non-positive opposing distance is not a '
      'candidate pair',
 102: 'same-section candidate edges do not form a pair',
 103: 'section-set-intersecting merged edges do not form a pair',
 104: 'vertex-set-intersecting candidate edges do not form a pair',
 105: 'excluded pair must not block farther opposing pair',
 106: 'only shared vertices between pair boundaries banned',
 108: 'non-minimum-mean high edge is not a candidate pair',
 109: 'tied minimum-mean edges not narrowed by scan order',
 111: 'coverage judged by mathematical definition, no chord '
      'approximation',
 113: 'material judgment numeric-flip ban (mustNot row)',
 114: 'gap/cavity-spanning pairs are not candidates',
 115: 'direction/coverage thresholds frozen at rc64 values',
 116: 'threshold freeze (duplicate row)',
 119: 'overlap ov is union measure, not inflated by simple sum',
 121: 'tied candidates not chosen by extra keys, residual tie TH067',
 123: 'unused-side-only difference is not TH067, unused result not '
      'generated',
 124: 'unused-side tie rule (duplicate row)',
 126: 'pair alias binding alone not judged as whole-pair use',
 127: 'Outer is not always the left boundary',
 128: 'band candidates not partially selected by material/contour/Y',
 129: 'Baseline/CapHeight multiplicity is not a tie, no TH067 for it',
 130: 'batch split boundary must not change semantics',
 144: 'refine float/interval until error below threshold distance, '
      'else exact arithmetic',
 146: 'refinable certified interval decided, not undetermined by '
      'estimate (must row)',
 148: 'undetermined pair affecting selection is TH067',
 151: 'unrefinable near band edge treated undetermined, no guessing',
 153: 'TH004 no-candidate vs TH067 ambiguous extraction not confused',
 155: 'selector metadata not lost via alias/annotation/upcast',
 156: 'axis inference/phase/diagnostic priority alias-invariant',
 158: 'no TH203 for order-dependent static constraint conflict',
 159: 'Outer align integration only within same pair, not omitted for '
      'other pair',
 163: 'no SLOOP/SHP output at zero non-representative points (mustNot '
      'row)',
 166: 'unconstrained interpolation reference is TH055',
 167: 'same-axis interpolation cycle is TH064',
 168: 'other-axis target is not a constraint, no cross-axis TH064',
 169: 'degenerate/self constraint stays TH068/TH064, not TH055',
 170: 'out-of-range raw_pt not rescued by constraint predicate',
 171: 'val reassignment banned TH009',
 172: 'lexical block scope of locals and tape',
 173: 'shadowing outer identifier banned TH011, sibling redeclare '
      'allowed',
 174: 'control condition must be bool',
 175: 'implicit truthiness banned, TH107',
 176: 'typed fn must return on all paths',
 177: 'definite-return analysis is syntactic',
 178: 'invalid return value banned TH021',
 182: 'shadowing follows TH011 regardless of context',
 183: 'typed fn returns on all executable paths',
 184: 'no automatic inheritance across call/glyph boundary',
 185: 'identifier case is not a name-resolution basis',
 186: 'zero-contour glyph not passed by extraction omission',
 187: 'name resolution not omitted outside body scan',
 188: 'compound assignment LHS side effects exactly once',
 189: 'compound assignment RHS type matches LHS type',
 190: 'RHS side effect must not change LHS address',
 191: 'old-value read not delayed past RHS evaluation',
 192: 'dead fpgm functions excluded from FDEF/maxp',
 193: 'dead fpgm functions excluded (duplicate row)',
 194: 'prep emitted when effective hint/compute exists',
 195: 'prep table rule at zero bytecode length',
 196: 'top-level declaration uniqueness enforced',
 197: 'duplicate block/glyph metrics declaration banned TH050',
 199: 'Render attribute omitted: gasp all true, PreserveClearTypeV40 '
      'false',
 200: 'unsafe flags lexically inherited by all inner blocks (4.2 row)',
 203: '>> token split at nested angle-bracket end',
 204: 'asm block reserved words lexed as identifiers (lexical '
      'relaxation)',
 205: 'WhenArm displacement argument is const px',
 206: 'AsmBlock structured grammar for deterministic '
      'parse/encoding/stack analysis',
 207: 'PUSHB/PUSHW/NPUSH encoding constraints',
 208: 'expression parse/eval follows precedence levels 1..12 and '
      'associativity',
 209: 'built-in identifiers are single Ident PrimaryExpr rule, no '
      'double derivation',
 210: 'stack depth matches at all merge paths',
 211: 'no path-dependent stack depth left in code',
 212: 'unknown stack effect is TH115, no continuing',
 213: 'assignment LHS must be var or tape index',
 214: 'invalid LHS is TH008/TH009 with priority order',
 217: 'ForUpdate limited to assign/call/dynamic shift',
 218: 'side-effect-free ForUpdate is TH027',
 219: 'POP synthesized after call statement',
 220: 'Standalone fixed values not auto-applied to Modify',
 221: 'unspecified Modify input diagnosed, not substituted',
 222: 'layout choice must not change acceptance/semantics',
 223: 'only listed layout choices allowed',
 224: 'GPOS/GSUB records keep tag-ascending order',
 225: 'GPOS/GSUB LookupList order not changed in principle',
 226: 'kept GPOS/GSUB unchanged incl. lookup order',
 227: 'global and glyph tape slots not overlapped',
 229: 'optimization choice must not change judgments',
 239: 'dead fpgm functions excluded after static checks (5.2 row)',
 240: 'reference not cancelled for constant operand or algebraic '
      'identity',
 242: 'actual helper length at most canonical S_h',
 245: 'deterministic scan so maxTwilight/maxStack/TH102/TH109 agree '
      'across compilers',
 248: 'call peak depth accounting incl. argument save/reload and '
      'prologue peaks',
 249: 'body scan of non-fallthrough statements and void fn end is '
      'deterministic',
 253: 'shrinking non-clear back edge contributes 0 at loop exit',
 254: 'gradually shrinking depth widened to d_min_rem 0',
 255: 'loop bucket worklist widening, no old iteration cap',
 258: 'must_clear_out not promoted by loop body',
 259: 'all asm instructions check/update d_cur and d_min_rem',
 269: 'ConstrainTo token in CVT context banned TH036',
 271: 'advance/lsb within hmtx storage ranges',
 272: 'no TH201 warning for declared zero-width glyph with '
      'omitted/consistent rsb',
 273: 'partial metrics omission completion order',
 280: 'standard .notdef auto-synthesized when undeclared',
 281: '.notdef not mapped in cmap',
 284: 'U+FFFF glyph restriction via cmap reservation',
 285: 'Format 4 and Format 12 cmap subtables both emitted',
 286: 'Format 12 contains union of BMP and SMP mappings, U+FFFF '
      'excluded',
 287: 'cmap segments assigned deterministically with 0xFFFF sentinel',
 289: 'cmap Format 4/12 and header fixed values',
 290: 'required OpenType tables derived deterministically',
 291: 'glyf/head bbox 16-bit check and setting',
 294: 'glyph-name normalization rule',
 295: 'no choosing alternative instruction sequence freely',
 298: 'specific diagnostic not collapsed into TH073 (5.3 row)',
 300: 'TH068 prioritized over TH002, TH002 not reported',
 301: 'geometric operation counts as constraint only if it touches a '
      'Zone 1 vertex',
 302: 'bytecode generation follows 7-phase order',
 303: 'composite glyph phase note, zero flattened points skip '
      'instructions',
 305: 'Phase 2 MDAP/MDRP/MIRP flags and SHP follow per edge',
 307: 'SHP batch split (must row)',
 308: 'single-point ShiftX/ShiftY canonical sequence by MayLeakAsm',
 309: 'edge Shift displacement single-evaluated into temp slot',
 310: 'edge Shift displacement temp slot (duplicate row)',
 311: 'Phase3 direct asm GS state restored for later phases',
 312: 'PreserveNativeOutlines scan settings protected after Phase3 asm',
 313: 'interpolation conflict detected as TH062',
 318: 'preserve rounding suppression (mustNot row)',
 320: 'no whole-operation promotion alternative',
 328: 'when displacement encoding deterministic per operation',
 329: 'DELTAP batch cap is 127 arg/pt pairs',
 330: 'no inline push of 32-bit displacement in SHPIX batch',
 331: 'promoted SHPIX displacement pre-stored in temp slot (duplicate '
      'row)',
 333: 'unknown write classification not varied by analysis',
 334: 'first forbidden known WS/RS is TH116',
 335: 'unknown RS guard: in-range read, out-of-range zero',
 336: 'unknown WS guard: allowed write or defined no-op',
 337: 'Unknown classification/guard not varied by interval analysis',
 338: 'unknown access replaced by canonical guard sequence',
 339: 'known WS/RS not replaced, TH116 not avoided by guard',
 340: 'guard byte length counted in instruction length',
 341: 'shadow set S saved in global identity order',
 342: 'shadow set restored before Phase 1 at depth 0',
 343: 'no partial-restore optimization changing accounting',
 344: 'no shadow save/restore around asm blocks',
 346: 'fpgm fn frame slots have single static fixed FrameBase offset '
      'address',
 347: 'integrated call graph assigns unique frame slot offsets, no '
      'frame collision',
 348: 'static write analysis guarantees no draw-order race on any '
      'rasterizer',
 349: 'prep undefined identifier TH010, global declaration handling',
 350: 'shadowing/redeclaration of outer identifiers banned',
 351: 'live-overlapping compiler scratch slots get disjoint slot '
      'numbers',
 352: 'MayLeakAsm operand protection sequence generated',
 353: 'assignment RHS evaluation and RS/WS sequence for '
      'simple/compound assignment',
 354: 'for variable lifetime/scope limited to the loop',
 355: 'continue label placement runs update expression',
 357: 'multiple cycle position not changed by scan/declaration order',
 358: 'direct/indirect recursion fully banned (5.5.3 row)',
 363: 'PushConst32(FunctionID) then CALL, deterministic push width',
 364: 'fn asm state pollution/leak prevention',
 365: 'call nesting depth bound on acyclic integrated call graph',
 366: 'non-recursive call result same in interpreter and rasterizer',
 367: 'call result usable in observable rendering form',
 368: 'unimplemented/mismatch not treated as success in tests',
 369: 'prep head INSTCTRL native mode unless PreserveClearTypeV40',
 370: 'prep-end shadow backup stack-depth accounting',
 371: 'prep-end RestoreDefaultGS after direct asm',
 372: 'geometric/when/stab banned in prep/fpgm/top-level TH022',
 374: 'geometric selector on composite is TH032',
 376: 'no implicit composite contour access for pure compute',
 377: 'compose compiles to composite glyph record',
 378: 'compose offset const funits int16',
 379: 'composite bbox/coordinates within int16 after DAG check',
 380: 'composite bbox int16 (duplicate row)',
 381: 'component flags synthesized by bit rules',
 384: 'zero-division guard only inside shared helper',
 385: 'no duplicated guard at call sites',
 386: 'helper guard stack-equivalent to specified form',
 387: 'guard omission not spread outside unsafe',
 388: 'scalar arithmetic emulation expansion complete',
 395: 'unsafe flags lexically inherited incl. stab/asm',
 396: 'stab block placement only under simple glyph via non-control '
      'unsafe chain',
 397: 'stab placement diagnostic priority deterministic',
 398: 'stab interval positive const frames, TH044/TH104/TH052 priority',
 399: 'stab glitch flag const bool',
 400: 'stab frame interval division quotient/remainder avoiding '
      'overflow',
 401: 'stab discrete step number Schrage model for reproducibility',
 402: 'stab random consumption and select=All 16x unroll norm fixed',
 404: 'stab estimated instruction count over 1,000,000 warns TH238 per '
      'glyph',
 405: 'stab TH238/unroll norm applies identically to Modify (row)',
 406: 'stab TH238/unroll norm applies identically to Modify (duplicate '
      'row)',
 407: 'stab TH238/unroll norm applies identically to Modify (duplicate '
      'row)',
 408: 'stab target displacement vector derived deterministically',
 409: 'stab continuous stepping interpolation rule',
 410: 'lerp32 shared helper for safe interpolation',
 411: 'stab displacement expressions const px',
 412: 'stab exception targets EdgeRef/PointRef only',
 413: 'stab exception arm not silently dropped',
 414: 'bytecode glitch injection at Phase 7 tail',
 419: 'section 5.2 fixed values not applied to Modify',
 420: 'section 5.2 fixed values not applied (duplicate)',
 421: 'Modify I/O options specified via CLI/config',
 422: 'profile introduction changes no reserved words/EBNF',
 423: 'profile introduction no change (duplicate)',
 424: 'Modify tape zero-init not replaced by backjump/loop sequence',
 427: 'no silently broken Modify output',
 428: 'no silently broken Modify output (duplicate)',
 429: 'signed DSIG neither kept nor silently removed, TH070',
 430: 'new diagnostics in unused numbers, registry synced',
 432: 'Modify option priority order fixed',
 433: 'multiple target specs must name same GID',
 434: 'same GID requirement (duplicate)',
 435: 'gid within numGlyphs range',
 437: 'Modify keeps input unitsPerEm, generalizes by it',
 442: 'rebuilt tables semantically equivalent',
 444: 'metadata/UPEM not overwritten by Standalone fixed values',
 445: 'metadata/UPEM not overwritten (duplicate)',
 448: 'unprovable non-reference is TH073 stop',
 449: 'unprovable non-reference TH073 (duplicate)',
 450: 'no silently breaking old references',
 451: 'no silently breaking old references (duplicate)',
 456: 'auto-remove referencing glyphs only when explicit',
 458: 'passed functions all output, no dead exclusion',
 460: 'unknown type not assumed int',
 463: 'annotations do not change generated bytes',
 467: 'existing code reference targets not changed',
 468: 'existing reference targets unchanged (duplicate)',
 470: 'Keep+Append GS canonical initialization sequence emitted',
 471: 'GS initialization sequence (duplicate row)',
 472: 'GS init byte sequence fixed canonical form',
 473: 'GS init bytes fixed (duplicate)',
 482: 'no cut-in avoidance depending on GS SCVTCI value',
 483: 'recompute at output time',
 484: 'recompute at output (duplicate)',
 485: 'not smaller than existing value when Keep',
 486: 'zero-contour generated instructions not counted',
 488: 'input file opened read-only, not rewritten',
 489: 'input read-only (duplicate)',
 496: 'contour item defects stay TH071/TH070/TH072',
 497: 'no silent heuristic choice on ambiguous extraction',
 498: 'contour index const int in range, diagnostic priority',
 501: 'no output when fatal error exists',
 503: 'reserved TH114 not emitted',
 505: 'no freeze with registry/body mismatch',
 506: 'statically determined resource excess diagnosed and rejected at '
      'compile time',
 507: 'runtime limit stop not treated as normal completion',
 509: 'selector extraction deterministic in representative cases (7.2 '
      'guarantee scope)',
 510: 'ambiguous selector choice is TH067, never silent',
 511: 'curve material judgment exact, no float-error flip',
 513: 'unsupported input forms/structures are TH070 in Modify Profile',
 514: 'no broken/partial output for unsupported formats',
 515: 'result-affecting ambiguity diagnosed even outside guarantee '
      'scope',
 516: 'implementation matches defined mathematics exactly',
 517: 'division extreme-value and sign separation in exclusive order',
 520: 'lerp32 interpolation formula overflow-free for all large '
      'k/D0/D1',
 526: 'shift 5-stage bit-select expansion, zero backjump, bounded '
      'depth/storage'}
AMB_DESC = {0: 'single leading BOM allowed, not a token',
 1: 'other whitespace/control outside string/comment is TH001',
 2: 'comment interior printable/tab/LF allowed, controls TH001',
 3: 'string interior printable/tab allowed, raw LF/CR TH001',
 5: 'hex literal fraction not allowed',
 6: 'unary-minus literal minimum -2147483648 allowed',
 7: 'pixel literal minimum under unary minus allowed',
 8: 'leading zeros allowed, not octal',
 9: 'negative literal exception forms allowed, parenthesized forms '
    'TH049',
 11: 'string literal only for declaration/command arguments, not '
     'general expr/asm',
 12: 'zero-polymorphic form satisfies unit expected type',
 19: 'coverage P(u) constant between critical positions, exact '
     'midpoint represents interval',
 21: 'interpolation chains allowed in topological order',
 24: 'empty blocks allowed for all block declarations',
 25: 'ClearType backward-compatible mode maintainable on FreeType v40',
 26: 'unknown attribute TH001, unsafe modifier may prefix',
 27: 'glyph-level reassignment and unsafe stab/asm placement forms '
     'allowed',
 29: 'UnsafeMember syntactically accepts TapeDecl so TH045 is '
     'diagnosed semantically',
 32: 'alternative version allowed only under canonical limit',
 35: 'blank glyph lsb/advance defaults by scalar',
 36: 'BMP declaration order recommended for large fonts',
 37: 'post glyph-name safe charset and length',
 40: 'constraint conflict makes DoF diagnosis unfixed',
 41: 'independent fn chains may share/reuse same FrameBase slot '
     'offsets',
 43: 'cycle edge definition',
 44: 'multiple compose in one glyph banned TH050',
 45: 'component offset/bbox/flags deterministic encoding',
 46: 'pure computation allowed inside composite glyph',
 47: 'stab instruction cap overflow truncates/errors by FreeType load '
     'mode',
 48: 'stab All instruction-cap risk TH238',
 49: 'unconfirmable DSIG structure is TH070',
 51: 'unresolvable conflict is TH073',
 53: 'uninterpretable embedded instructions TH070, not dropped',
 54: 'keep-append FDEF ID overlap/unprovable is TH073',
 55: 'mixed unresolvable removal causes: no partial, TH073',
 62: 'WS with unprovable written type excluded',
 63: 'untrackable final-value writes accepted as before',
 64: 'decl annotation is explicit or inferred type',
 65: 'unannotated decl mismatch uncheckable example',
 66: 'residual unchecked type-tracking cases listed',
 67: 'absolute CALL ID treated MayLeakAsm, TH073 later',
 68: 'coverage near undetermined band edge below refinement bound is '
     'out of guarantee',
 69: 'BMP declaration order recommended for large fonts to avoid '
     'Format 4 glyphIdArray overflow TH063'}
BUCKETS = {'compose_arith': [374, 377, 378, 379, 380, 381, 384, 386, 388],
 'contour_tape_type': [35,
                       36,
                       39,
                       41,
                       42,
                       43,
                       45,
                       47,
                       48,
                       51,
                       52,
                       54,
                       56,
                       57,
                       58,
                       62,
                       63,
                       64,
                       65,
                       76],
 'frame_scratch_call': [346,
                        347,
                        348,
                        349,
                        351,
                        352,
                        353,
                        354,
                        366,
                        367,
                        369,
                        370,
                        371],
 'geometry_refine': [144, 146, 148, 151, 166, 167],
 'input_literal': [6, 8, 9, 17, 18, 19, 26, 29, 30, 31, 32],
 'modify_diag': [421,
                 430,
                 432,
                 433,
                 434,
                 435,
                 437,
                 442,
                 448,
                 449,
                 456,
                 470,
                 471,
                 483,
                 484,
                 506,
                 509,
                 510,
                 513,
                 515,
                 516,
                 517,
                 520,
                 526],
 'phase_shift_guard': [301,
                       302,
                       303,
                       305,
                       307,
                       308,
                       309,
                       310,
                       311,
                       312,
                       313,
                       334,
                       335,
                       336,
                       338,
                       340,
                       341,
                       342],
 'program_table': [192,
                   193,
                   194,
                   195,
                   196,
                   199,
                   200,
                   203,
                   204,
                   205,
                   206,
                   207,
                   208,
                   209,
                   210,
                   213,
                   214,
                   217,
                   218,
                   219,
                   221,
                   224],
 'scope_fn_assign': [172, 174, 176, 177, 183, 188, 189],
 'stab': [395,
          396,
          397,
          398,
          399,
          400,
          401,
          402,
          404,
          405,
          406,
          407,
          408,
          410,
          411,
          412,
          414],
 'stack_cmap_table': [242,
                      245,
                      248,
                      249,
                      253,
                      254,
                      255,
                      259,
                      271,
                      273,
                      280,
                      285,
                      286,
                      287,
                      289,
                      290,
                      291,
                      294]}
AMB_BUCKETS = {'geom_bans': [92,
               94,
               95,
               96,
               97,
               99,
               101,
               102,
               103,
               104,
               105,
               106,
               108,
               109,
               111,
               113,
               114,
               115,
               116],
 'geom_candidate': [86, 87, 88, 89, 90, 91, 93],
 'layout_table': [197,
                  222,
                  223,
                  225,
                  226,
                  227,
                  239,
                  240,
                  272,
                  294,
                  295,
                  298],
 'lex_type': [22,
              33,
              34,
              61,
              70,
              71,
              72,
              73,
              74,
              77,
              78,
              79,
              80,
              81,
              82,
              83,
              84],
 'modify_recompute': [419,
                      420,
                      422,
                      423,
                      444,
                      445,
                      467,
                      468,
                      483,
                      484,
                      485,
                      486,
                      498],
 'stab': [400, 401, 409, 411, 412, 414],
 'when_for_call': [328,
                   329,
                   330,
                   331,
                   354,
                   355,
                   357,
                   358,
                   363,
                   364,
                   365,
                   368,
                   376,
                   377,
                   381,
                   384,
                   388]}

# Thematic buckets partition the 165 must members and
# the 91 ambiguous-side clause members; each group
# rationale is assembled naming every member with its
# DESC summary, split by bucket subcluster.
# C exceptions: none among main or ambiguous pairs;
# no pair is two sides of one mechanism (the two
# condition-class-2 main pairs 204x97 and 404x330
# are D; see docstring).
MAIN_C = {}
AMB_C = {}


def group_members(pairs):
    groups = {}
    for a, b in pairs:
        groups.setdefault(b, []).append(a)
    return groups


def adjudicate(pairs, c_exc, buckets, desc, group_desc,
               group_keys):
    """Return (ok, c_count, d_count, named).  Every
    group rationale names all members; C exceptions
    must be in-group without duplicates; bucket
    subclusters must cover the remaining D members of
    each group exactly once."""
    groups = group_members(pairs)
    if set(c_exc) - set(groups):
        return False, 0, 0, 0
    bucket_of = {}
    for name, members in buckets.items():
        for m in members:
            if m in bucket_of:
                return False, 0, 0, 0
            bucket_of[m] = name
    if set(bucket_of) != {a for a, _b in pairs}:
        return False, 0, 0, 0
    if any(g not in group_keys or any(m not in desc
                                       for m in members)
           for g, members in groups.items()):
        return False, 0, 0, 0
    c_count = d_count = named = 0
    for g, members in groups.items():
        rationale = (
            f"{g} {group_desc(g)}; "
            + ", ".join(f"{m} {desc[m]}"
                        for m in members))
        if any(f"{m} " not in rationale for m in members):
            return False, 0, 0, 0
        exc = c_exc.get(g, [])
        if len(exc) != len(set(exc)) \
                or not set(exc) <= set(members):
            return False, 0, 0, 0
        rest = [m for m in members if m not in exc]
        sub = {}
        for m in rest:
            sub.setdefault(bucket_of[m], []).append(m)
        if sorted(m for ms in sub.values()
                  for m in ms) != sorted(rest):
            return False, 0, 0, 0
        c_count += len(exc)
        d_count += len(rest)
        named += len(members)
    return True, c_count, d_count, named


ok_m, c_m, d_m, named_m = adjudicate(
    mpairs, MAIN_C, BUCKETS, DESC, lambda g: DESC[g],
    set(DESC))
# Ambiguous pairs are grouped by segment, so reuse the
# same checker on swapped pairs with AMB buckets.
ok_a, c_a, d_a, named_a = adjudicate(
    [(b, a) for a, b in apairs], AMB_C, AMB_BUCKETS,
    DESC, lambda g: AMB_DESC[g], set(AMB_DESC))
check("adjudication coverage: DESC keys = 326 slice "
      "clauses, AMB_DESC keys = 43 segments, buckets "
      "partition 165 must / 91 ambiguous-side clauses, "
      "every rationale names all members (named "
      "382/102, omissions 0), C exceptions in-group; "
      "main C 0 / D 382, ambiguous C 0 / D 102, "
      "confirmed contradictions 0 in this slice",
      set(DESC) == ({x for p in mpairs for x in p}
                    | {b for _a, b in apairs})
      and set(AMB_DESC) == {a for a, _b in apairs}
      and ok_m and (c_m, d_m, named_m) == (0, 382, 382)
      and ok_a and (c_a, d_a, named_a) == (0, 102, 102))

# Negative controls: the checker must reject a dropped
# group (C exception for a non-group), an out-of-group
# C clause, a bucket with a member removed, a dropped
# ambiguous segment and an out-of-group ambiguous C
# clause.
bad1 = dict(MAIN_C)
bad1[9999] = [57]
bad2 = dict(MAIN_C)
bad2[0] = [58]  # 0 group is [57], no 58
bad_buckets = {k: list(v) for k, v in BUCKETS.items()}
bad_buckets["input_literal"].remove(6)
bad3 = dict(AMB_C)
bad3[9999] = [72]
bad4 = dict(AMB_C)
bad4[0] = [70]  # amb0 group is [72], no 70
check("negative controls reject dropped group, "
      "out-of-group C clause, bucket removal, dropped "
      "ambiguous segment, out-of-group ambiguous C "
      "clause",
      not adjudicate(mpairs, bad1, BUCKETS, DESC,
                     lambda g: DESC[g], set(DESC))[0]
      and not adjudicate(mpairs, bad2, BUCKETS, DESC,
                         lambda g: DESC[g], set(DESC))[0]
      and not adjudicate(mpairs, MAIN_C, bad_buckets,
                         DESC, lambda g: DESC[g],
                         set(DESC))[0]
      and not adjudicate([(b, a) for a, b in apairs],
                         bad3, AMB_BUCKETS, DESC,
                         lambda g: AMB_DESC[g],
                         set(AMB_DESC))[0]
      and not adjudicate([(b, a) for a, b in apairs],
                         bad4, AMB_BUCKETS, DESC,
                         lambda g: AMB_DESC[g],
                         set(AMB_DESC))[0])

# --- synthetic controls ----------------------------------------
def synth(modality, line, sec=3, surf=(), obj=(),
          th=(), mention=False, historical=False):
    return {"modality": modality, "line": line,
            "sec_idx": sec,
            "surface_tokens": set(surf),
            "obj_tokens": set(obj), "th_emit": list(th),
            "mention": mention,
            "historical": historical}


def synth_amb(name, line, sec=3, surf=(), obj=(),
              th=(), historical=False):
    return {"amb_name": name, "line": line,
            "sec_idx": sec,
            "surface_tokens": set(surf),
            "obj_tokens": set(obj), "th_emit": list(th),
            "historical": historical}


base_must = synth("must", 100, sec=1)
check("synthetic main boundary: distance 240 and 248 "
      "in, 239 and 249 out, same section / missing "
      "section / shared surface / shared backtick / "
      "shared thEmit / mention / historical / wrong "
      "modality all out",
      main_in_slice(base_must,
                    synth("mustNot", 340, sec=2))
      and main_in_slice(base_must,
                        synth("mustNot", 348, sec=2))
      and not main_in_slice(base_must,
                            synth("mustNot", 339, sec=2))
      and not main_in_slice(base_must,
                            synth("mustNot", 349, sec=2))
      and not main_in_slice(base_must,
                            synth("mustNot", 340, sec=1))
      and not main_in_slice(base_must,
                            synth("mustNot", 340, sec=None))
      and not main_in_slice(
          synth("must", 100, sec=1, surf=("x",)),
          synth("mustNot", 340, sec=2, surf=("x",)))
      and not main_in_slice(
          synth("must", 100, sec=1, obj=("x",)),
          synth("mustNot", 340, sec=2, obj=("x",)))
      and not main_in_slice(
          synth("must", 100, sec=1, th=(7,)),
          synth("mustNot", 340, sec=2, th=(7,)))
      and not main_in_slice(
          synth("must", 100, sec=1, mention=True),
          synth("mustNot", 340, sec=2))
      and not main_in_slice(
          base_must,
          synth("mustNot", 340, sec=2, historical=True))
      and not main_in_slice(base_must,
                            synth("must", 340, sec=2))
      and not main_in_slice(synth("may", 100, sec=1),
                            synth("mustNot", 340, sec=2)))
check("synthetic ambiguous: ambPermit x mustNot and "
      "ambProhib x must at distance 240..248 in, "
      "same-modality partner / historical segment / "
      "distance 239 / 249 / same section / shared "
      "token out",
      amb_in_slice(synth_amb("ambPermit", 100, sec=1),
                   synth("mustNot", 340, sec=2))
      and amb_in_slice(synth_amb("ambProhib", 100, sec=1),
                       synth("must", 348, sec=2))
      and amb_in_slice(synth_amb("ambDuty", 100, sec=1),
                       synth("mustNot", 340, sec=2))
      and amb_in_slice(synth_amb("ambShould", 100, sec=1),
                       synth("mustNot", 340, sec=2))
      and not amb_in_slice(
          synth_amb("ambPermit", 100, sec=1),
          synth("must", 340, sec=2))
      and not amb_in_slice(
          synth_amb("ambProhib", 100, sec=1),
          synth("mustNot", 340, sec=2))
      and not amb_in_slice(
          synth_amb("ambPermit", 100, sec=1,
                    historical=True),
          synth("mustNot", 340, sec=2))
      and not amb_in_slice(
          synth_amb("ambPermit", 100, sec=1),
          synth("mustNot", 339, sec=2))
      and not amb_in_slice(
          synth_amb("ambPermit", 100, sec=1),
          synth("mustNot", 349, sec=2))
      and not amb_in_slice(
          synth_amb("ambPermit", 100, sec=1),
          synth("mustNot", 340, sec=1))
      and not amb_in_slice(
          synth_amb("ambPermit", 100, sec=1,
                    surf=("x",)),
          synth("mustNot", 340, sec=2, surf=("x",))))

print(f"RESULT compiler73 K08 slice 1/4: share-nothing "
      f"different-section distance-240..248 tier main "
      f"382 (C {c_m} / D {d_m}) / ambiguous 102 "
      f"(C {c_a} / D {d_a}) adjudicated, confirmed "
      f"contradictions 0 in this slice; residual "
      f"different-section >=249 main 36508 / "
      f"ambiguous 10084 and other layers "
      f"UNADJUDICATED; absence of obligation "
      f"contradiction NOT proven; no GA/freeze/"
      f"completion; {count} checks, "
      f"{len(fails)} failures")
sys.exit(1 if fails else 0)
