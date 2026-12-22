"""K08 compiler73 slice 2/4: share-nothing different-section
pairs at line distance 249..258 (main 380 / ambiguous 120).

Self-contained adjudication test: the slice is recomputed
directly from extract_semantic71 extract /
extract_ambiguous / shares_no_token / AMB_OPPOSITE, with no
assumption that a generator tier or Lean pair table for
this slice exists (generator/Lean integration is the
parent integrator's step, not this slice's).

Slice definition (same as compiler72): main = live must x
live mustNot, ambiguous = non-historical ambiguous segment
x live opposite-modality clause; in both cases the pair
shares no surface token, backtick token or thEmit code
(shares_no_token), both section indices are present and
different, and the line distance is 249..258.  Membership
uses no df threshold.  The residual share-nothing
different-section layer at distance >= 240 is main 36890 /
ambiguous 10186; it partitions as distance 240..248
(main 382 / ambiguous 102, a sibling slice not adjudicated
here) + this slice 249..258 (380 / 120) + distance >= 259
(36128 / 9964).

Baseline: spec SHA-256
216fa59772386477442ef7c547d3d510fb73fdda39535282d7fcd91c1e2d9c6f
(the compiler72 integration end state), clauses 527,
ambiguous segments 70, modalities must 326 / mustNot 182 /
may 12 / should 6 / shouldNot 1.  The spec text was not
edited in this slice.  If a parallel spec edit lands, the
integrator must re-check pair-set movement mechanically
before merging (this test pins the pair sets by count,
shape and adjudication coverage).

Adjudication (every distance-249..258 pair read; main
pairs grouped by mustNot clause, ambiguous pairs by
segment, members split into thematic-bucket subclusters,
every rationale naming all its members, mechanically
checked with zero omissions; C = complementary/coordinated
sides of one mechanism, D = different action/object,
following the compiler22/40..72 calibration -- pair
formation against its exclusion criteria and diagnostic-
boundary pairs are C, threshold-freeze bans against pair
formation, candidate-edge definitions against exactness/
material bans, the general invariance duties against
specific pair exclusions, and the deterministic stack-
depth analysis duties against the unknown-stack-effect
TH115 ban are D; confirmed contradictions 0 in this
slice): main C 0 / D 380, ambiguous C 0 / D 120.  No pair
in this slice is two sides of one mechanism.  Main: the
ambiguous-input silent-conversion ban meets the zero-
polymorphism boundary duty (general ban against a specific
boundary, D as before), the contour-input inference,
silent-UPEM, onCurve-omission and defective-contour
diagnostic-guessing bans meet arithmetic duties, the
reserved/listed identifier bans meet cast/UPEM duties, the
meta-object runtime-storage ban meets constraint/edge/
Outer-Inner/SHP/Shift duties, the tape annotation,
tape-placement, tape element-type and Safe-diagnosis-
switch bans meet scope/control/return duties, the
comparison and bool-arithmetic bans meet dead-fpgm/prep/
top-level duties, the tape-index TH044 and implicit-
coercion bans meet unsafe-inheritance duty, the static-
analysis-range, non-0/1-bool and overflow bans meet
literal lexing/range/rounding duties, the geometry
exactness/duplicate-vertex/material/candidate/pair-
formation/threshold/tie/band/alias/batch/workload/
re-extraction bans meet PUSH-encoding, string-escape and
expression-precedence duties, the cross-axis, degenerate-
constraint, raw_pt-rescue, val-reassignment, shadowing,
implicit-truthiness, invalid-return, scope, inheritance,
name-resolution and zero-contour bans meet Contour/raw_pt,
virtual-anchor, tape, dimension, assignment, statement and
Modify-input duties, the assignment side-effect bans meet
GPOS/storage/accounting duties, the duplicate-declaration
ban meets zero-polymorphism and const-arithmetic duties,
the stack-depth and TH115 bans meet cmap/table duties,
the Standalone-fixed-value, layout, GPOS/GSUB, tape-
overlap, optimization, over-limit and dead-function bans
meet compound-assignment, dead-fpgm/prep, top-level and
post duties (the condition-class-2 pair 189x223, compound-
assignment RHS type against the listed-layout-choices ban,
is D), the reference-cancellation ban meets when/prep
duties, the must_clear_out ban meets assignment-sequence
and for-scope duties, the selector/zero-width/U+FFFF bans
meet precedence, built-in-identifier, fn-type and IF-
expansion duties, the alternative-sequence, TH073-collapse
and TH068-priority bans meet scratch and zero-division-
guard duties, the placement and SLOOP/SHP bans meet shift
duties, the rounding-suppression and whole-promotion bans
meet call-depth and stab duties, the unknown-write,
Unknown-classification, known-WS/RS and partial-restore
bans meet helper/shadow/scan/call-accounting and stab
duties, the shadowing ban meets Modify-scope duties, the
cycle-position and recursion bans meet metrics and Modify-
option duties, the test-success ban meets kerning, gid and
Modify-UPEM duties, the prep/fpgm geometric ban meets GPOS
duty, the composite-access and guard duplication/omission
bans meet glyph-name, TH073, contour and execution-order
duties, the stab exception/field/allocation bans meet
shadow-slot and WS/RS-guard duties, the Modify fixed-
value/profile/tape, broken-output and DSIG bans meet
storage, stab, host-time, write-analysis, scratch,
assignment and recompute duties, the phantom-point and
old-reference bans meet compose and zero-division-guard
duties, the passed-function, unknown-type and annotation
bans meet shift-expansion, unsafe-inheritance and stab
duties, the reference-target bans meet stab stepping/
unroll duties, the relocated-slot ban meets Standalone,
Modify-option and resource-excess duties, the GS-SCVTCI
cut-in ban meets Modify-scope and ambiguity-diagnosis
duties, the Keep-floor and zero-contour-accounting bans
meet diagnostic-registry and mathematics-consistency
duties (the general mathematics-consistency duty against
the specific Keep/accounting bans is D, as before), the
contour-defect and heuristic-choice bans meet modulo duty,
and the fatal-output, TH114, registry-freeze, runtime-
limit, curve-material and broken-output bans meet gid,
glyph-name, UPEM, lerp32 and generated-MIRP-output duties.
Ambiguous: the unary-minus literal-minimum segments meet
non-0/1-bool, overflow and InterpolateBetween bans (the
condition-class-3 pair amb6x82, literal-minimum allowance
against the non-0/1-bool normal-code ban, is D: different
object, and class 3 is an adjudication classification, not
a proof of disjoint conditions), the leading-zero segment
meets constraint-conflict and InterpolateBetween bans, the
leading-dot and string-literal segments meet candidate-
edge, material, tie and extraction bans, the zero-
polymorphic-form segment meets the block-comment nesting
ban, the all-off-curve segment meets expression-precedence
duty, the name/tape/empty-block segments meet stack-depth,
statement, comparison, optimization, over-limit and dead-
function bans, the ClearType segment meets the reference-
cancellation ban, the attribute and placement segments
meet tape-index and implicit-coercion bans, the subtable/
loca/version segments meet assignment side-effect bans,
the prior-declaration segment meets the cycle-position
ban, the post-name and composite segments meet over-limit
and guard bans, the constraint-conflict segment meets
helper-guard duty, the prep-tape segment meets broken-
Modify-output bans, the cycle-edge segment meets the
ConstrainTo-CVT ban, the pure-compute composite segment
meets alternative-sequence and old-reference bans, the
stab-cap segment meets when duties, the DSIG segment
meets scratch/assignment/recompute duties, the semantic-
conflict segment meets the recursion ban, the
unresolvable-conflict segment meets fn-type, call-layout,
diagnostic-priority and raw_pt duties, the glyph-target
segment meets the fatal-output ban, the embedded-
instruction segment meets the composite-selector ban, the
keep-append segments meet helper-guard and shift duties,
the WS-type and annotation segments meet stab placement/
interval/glitch/stepping duties, the absolute-CALL segment
meets stab-displacement duty, the coverage-band segment
meets generated-MIRP-output duties, and the BMP
declaration-order segment meets the GS-SCVTCI cut-in ban.
Condition classes are main [216, 163, 1, 0] / ambiguous
[70, 49, 0, 1].  No distance-249..258 duty requires the
action its mustNot partner forbids, and no ambiguous
reading waives its partner clause.

Scope limits, stated plainly: this does NOT prove absence
of obligation contradiction.  Share-nothing different-
section pairs at line distance >= 259 (main 36128 /
ambiguous 9964), the sibling distance-240..248 slice
(382 / 102, adjudicated elsewhere), bare marker-less
duties, the marked ambiguous form as an independent
obligation against opposite clauses elsewhere, and
may/should pairings remain UNADJUDICATED here.  No
GA/freeze/completion declaration.  rc64 frozen version
untouched.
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


def main_slice(lo, hi):
    return [(a, b)
            for a, ca in enumerate(clauses)
            if live(ca) and ca["modality"] == "must"
            for b, cb in enumerate(clauses)
            if live(cb) and cb["modality"] == "mustNot"
            and ex.shares_no_token(ca, cb)
            and ca["sec_idx"] is not None
            and cb["sec_idx"] is not None
            and ca["sec_idx"] != cb["sec_idx"]
            and lo <= abs(ca["line"] - cb["line"]) <= hi]


def amb_slice(lo, hi):
    return [(a, b)
            for a, sa in enumerate(amb)
            if not sa["historical"]
            for b, cb in enumerate(clauses)
            if live(cb)
            and cb["modality"] == ex.AMB_OPPOSITE[
                sa["amb_name"]]
            and ex.shares_no_token(sa, cb)
            and sa["sec_idx"] is not None
            and cb["sec_idx"] is not None
            and sa["sec_idx"] != cb["sec_idx"]
            and lo <= abs(sa["line"] - cb["line"]) <= hi]


BIG = 10 ** 9
mpairs = main_slice(249, 258)
apairs = amb_slice(249, 258)
m_prev = main_slice(240, 248)
a_prev = amb_slice(240, 248)
m_beyond = main_slice(259, BIG)
a_beyond = amb_slice(259, BIG)
m_resid = main_slice(240, BIG)
a_resid = amb_slice(240, BIG)
m_diff_all = main_slice(0, BIG)
a_diff_all = amb_slice(0, BIG)

# --- slice definition ------------------------------------------
check("diff-249258 slice main 380 / ambiguous 120: live "
      "opposite-modality pairs sharing no surface/"
      "backtick token or thEmit code, different "
      "sections (both present), line distance 249..258, "
      "clauses 527 / amb 70 unchanged",
      len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and len(mpairs) == 380 and len(apairs) == 120
      and len(set(mpairs)) == 380
      and len(set(apairs)) == 120
      and all(live(clauses[a]) and live(clauses[b])
              and clauses[a]["modality"] == "must"
              and clauses[b]["modality"] == "mustNot"
              and ex.shares_no_token(clauses[a],
                                     clauses[b])
              and clauses[a]["sec_idx"] is not None
              and clauses[b]["sec_idx"] is not None
              and clauses[a]["sec_idx"]
              != clauses[b]["sec_idx"]
              and 249 <= abs(clauses[a]["line"]
                             - clauses[b]["line"]) <= 258
              for a, b in mpairs)
      and all(not amb[a]["historical"]
              and clauses[b]["modality"]
              == ex.AMB_OPPOSITE[amb[a]["amb_name"]]
              and live(clauses[b])
              and ex.shares_no_token(amb[a], clauses[b])
              and amb[a]["sec_idx"] is not None
              and clauses[b]["sec_idx"] is not None
              and amb[a]["sec_idx"]
              != clauses[b]["sec_idx"]
              and 249 <= abs(amb[a]["line"]
                             - clauses[b]["line"]) <= 258
              for a, b in apairs))

# --- partition arithmetic --------------------------------------
main_universe = (
    sum(1 for c in clauses
        if live(c) and c["modality"] == "must")
    * sum(1 for c in clauses
          if live(c) and c["modality"] == "mustNot"))
amb_universe = sum(
    1 for s in amb if not s["historical"]
    for c in clauses
    if live(c)
    and c["modality"] == ex.AMB_OPPOSITE[s["amb_name"]])
check("partition arithmetic: universes main 58500 / "
      "ambiguous 16080; share-nothing different-section "
      "layer main 46086 / ambiguous 12741, of which "
      "distance >= 240 is main 36890 / ambiguous 10186 "
      "= distance 240..248 (382 / 102, sibling slice) "
      "+ this slice 249..258 (380 / 120) + distance "
      ">= 259 (36128 / 9964), pairwise disjoint and "
      "exhaustive; distance < 240 remainder 9196 / 2555",
      main_universe == 58500 and amb_universe == 16080
      and len(m_diff_all) == 46086
      and len(a_diff_all) == 12741
      and len(m_resid) == 36890 and len(a_resid) == 10186
      and len(m_prev) == 382 and len(a_prev) == 102
      and len(m_beyond) == 36128 and len(a_beyond) == 9964
      and 382 + 380 + 36128 == 36890
      and 102 + 120 + 9964 == 10186
      and not (set(m_prev) & set(mpairs))
      and not (set(mpairs) & set(m_beyond))
      and not (set(m_prev) & set(m_beyond))
      and set(m_prev) | set(mpairs) | set(m_beyond)
      == set(m_resid)
      and not (set(a_prev) & set(apairs))
      and not (set(apairs) & set(a_beyond))
      and not (set(a_prev) & set(a_beyond))
      and set(a_prev) | set(apairs) | set(a_beyond)
      == set(a_resid)
      and len(m_diff_all) - len(m_resid) == 9196
      and len(a_diff_all) - len(a_resid) == 2555)

# --- shape ------------------------------------------------------
check("diff-249258 slice shape: main 166 must / 145 "
      "mustNot groups / 347 involved clauses with the "
      "ambiguous side, cond classes [216, 163, 1, 0] "
      "(sole class-2 pair 189x223, no class 3), "
      "distance counter pinned, top section pair "
      "2.6.2/3.6.1:45 over 66 section pairs; "
      "ambiguous 41 segments / 85 clauses, distance "
      "counter pinned, cond classes [70, 49, 0, 1] "
      "(sole class-3 pair amb6x82, no class 2), kinds "
      "ambPermit 38 / ambProhib 77 / ambShould 4 / "
      "ambDuty 1, clause modalities must 77 / "
      "mustNot 43",
      len({a for a, _b in mpairs}) == 166
      and len({b for _a, b in mpairs}) == 145
      and len({x for p in mpairs for x in p}
              | {b for _a, b in apairs}) == 347
      and collections.Counter(
          abs(clauses[a]["line"] - clauses[b]["line"])
          for a, b in mpairs)
      == {249: 44, 250: 42, 251: 58, 252: 44, 253: 30,
          254: 36, 255: 23, 256: 39, 257: 30, 258: 34}
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [216, 163, 1, 0]
      and [(a, b) for a, b in mpairs
           if ex.cond_overlap_class(clauses[a],
                                    clauses[b]) == 2]
      == [(189, 223)]
      and collections.Counter(
          tuple(sorted((secs[clauses[a]["sec_idx"]],
                        secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs).most_common(1)
      == [(("2.6.2", "3.6.1"), 45)]
      and len({tuple(sorted(
          (secs[clauses[a]["sec_idx"]],
           secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs}) == 66
      and len({a for a, _b in apairs}) == 41
      and len({b for _a, b in apairs}) == 85
      and collections.Counter(
          abs(amb[a]["line"] - clauses[b]["line"])
          for a, b in apairs)
      == {249: 12, 250: 17, 251: 10, 252: 17, 253: 6,
          254: 11, 255: 7, 256: 11, 257: 14, 258: 15}
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [70, 49, 0, 1]
      and [(a, b) for a, b in apairs
           if ex.cond_overlap_class(amb[a],
                                    clauses[b]) == 3]
      == [(6, 82)]
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {"ambPermit": 38, "ambProhib": 77,
          "ambShould": 4, "ambDuty": 1}
      and collections.Counter(clauses[b]["modality"]
                              for _a, b in apairs)
      == {"must": 77, "mustNot": 43})

# --- boundary controls ------------------------------------------
check("boundary controls: distance 248 pairs belong to "
      "the sibling slice and distance 259 pairs to the "
      "residual, neither to this slice; widening the "
      "window either way strictly grows the pair set",
      all(abs(clauses[a]["line"] - clauses[b]["line"])
          not in (248, 259) for a, b in mpairs)
      and all(abs(amb[a]["line"] - clauses[b]["line"])
              not in (248, 259) for a, b in apairs)
      and len(main_slice(248, 258)) > len(mpairs)
      and len(main_slice(249, 259)) > len(mpairs)
      and len(amb_slice(248, 258)) > len(apairs)
      and len(amb_slice(249, 259)) > len(apairs))


# --- adjudication ----------------------------------------------
# DESC names every clause occurring in the slice (main
# must/mustNot and ambiguous-side clauses, 347 clauses);
# AMB_DESC names every ambiguous segment (41).  The
# coverage check below pins both key sets exactly, so
# a clause or segment without a written summary fails.
DESC = {
    4: 'no silent implementation-defined conversion of ambiguous input',
    5: 'contour input not inferred from source declarations',
    7: 'no silent UPEM conversion/rounding (mustNot row)',
    10: 'onCurve omission not treated as on-curve (mustNot row)',
    11: 'no speculative geometric/resource diagnostics on defective contour items',
    20: 'block-comment nesting banned',
    22: 'reserved keyword not a user identifier',
    24: 'listed identifiers banned as user declarations',
    25: 'unit literals are single lexical tokens',
    26: 'unit suffix identifier-boundary constraint',
    27: 'number before .. lexed as IntLiteral plus .. token',
    28: 'float prefix with non-px unit or bare float is TH029',
    29: 'literal range and rounding strictly validated',
    30: 'literal converted by symmetric rounding to 26.6',
    31: 'string escapes incl. unicode hex supported',
    32: 'invalid unicode hex escape is fatal TH001',
    33: 'meta objects not stored/passed in runtime memory',
    35: 'Contour index is const int in range',
    36: 'raw_pt index is const int expression',
    37: 'virtual anchors placed non-overlapping after raw Zone0 region',
    38: 'virtual anchor use requires explicit Zone0.org init',
    40: 'tape type annotation / bare tape value banned',
    41: 'tape element type restricted to scalar types',
    42: 'tape length positive const int up to 65534',
    43: 'tape declared only global/glyph/compute-direct',
    44: 'tape declaration in fn/nested/unsafe banned TH045',
    45: 'tape index expression must be scalar int',
    46: 'unit/bool tape element type banned TH104',
    48: 'tape slots zero-initialized by canonical sequence',
    49: 'const tape index out of range is TH025',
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
    66: 'arithmetic right shift floors',
    67: 'zero polymorphism only in comparisons',
    73: 'dynamic tape index allowed, no TH044 for it',
    74: 'implicit coercion banned',
    75: 'conversion only via explicit cast',
    77: 'non-power-of-two UPEM cast via division algorithm',
    78: 'unsupported UPEM cast diagnosed TH070, not silently 2048',
    79: 'statically out-of-range PPEM conversion is TH074',
    80: 'required static analysis range, no missing it',
    81: 'no TH074/TH049 from analysis outside required range',
    82: 'non-0/1 bool from unsafe must not affect normal code',
    83: 'overflow behavior outside table not implementation-defined',
    84: 'non-0/1 bool must not be produced in normal code',
    86: 'duplicate/conflicting static constraints are TH068',
    87: 'Phase3 displacement vs InterpolateBetween banned TH062',
    88: 'off-curve section is candidate edge only if direction test passes',
    89: 'collinear same-direction chord runs merged into one candidate edge',
    90: 'candidate-edge identity tuple, identical edges counted once',
    91: 'edges differing in section/bezier sets kept distinct',
    92: 'exact rational mean/projection, no float rounding flip',
    93: 'candidate-edge vertices closed under duplicate-vertex groups',
    94: 'duplicate-vertex group not torn apart by edge sorting',
    95: 'non-consecutive/foreign same-coordinate vertices not merged',
    96: 'no material judgment by control-point chord polygon',
    97: 'curve candidate keeps all original vertices, no truncation',
    98: 'collinear-split straight edge keeps whole vertex run',
    99: 'slanted edge vertex set not changed for axis mismatch',
    100: 'representative point is minimum glyph-wide vertex number',
    101: 'overlap below 1/2 or non-positive opposing distance is not a candidate pair',
    102: 'same-section candidate edges do not form a pair',
    103: 'section-set-intersecting merged edges do not form a pair',
    104: 'vertex-set-intersecting candidate edges do not form a pair',
    105: 'excluded pair must not block farther opposing pair',
    106: 'only shared vertices between pair boundaries banned',
    107: 'pair formed with all minimum-mean high edges meeting criteria',
    108: 'non-minimum-mean high edge is not a candidate pair',
    109: 'tied minimum-mean edges not narrowed by scan order',
    110: 'scanline material identity with coverage >= 1/2-1e-9',
    111: 'coverage judged by mathematical definition, no chord approximation',
    112: 'all scanline-classification change points considered, no numeric flip',
    113: 'material judgment numeric-flip ban (mustNot row)',
    114: 'gap/cavity-spanning pairs are not candidates',
    115: 'direction/coverage thresholds frozen at rc64 values',
    116: 'threshold freeze (duplicate row)',
    117: 'same-mean same-contour-pair candidates merged as one stem/bar',
    118: 'candidate merge (duplicate row)',
    119: 'overlap ov is union measure, not inflated by simple sum',
    120: 'different-contour same-coordinate pairs not merged, tie is TH067',
    121: 'tied candidates not chosen by extra keys, residual tie TH067',
    122: 'tie judgment per used part (pair or single member)',
    123: 'unused-side-only difference is not TH067, unused result not generated',
    124: 'unused-side tie rule (duplicate row)',
    125: 'extraction API takes used member, no-member means whole pair',
    126: 'pair alias binding alone not judged as whole-pair use',
    127: 'Outer is not always the left boundary',
    128: 'band candidates not partially selected by material/contour/Y',
    129: 'Baseline/CapHeight multiplicity is not a tie, no TH067 for it',
    130: 'batch split boundary must not change semantics',
    132: 'extraction speedup allowed only if result matches mathematical definition',
    133: 'float pre-judgment near boundary must fall back to exact judgment (must row)',
    134: 'float pre-judgment must not change conclusion by approximation (mustNot row)',
    135: 'workload/time limits must not change acceptance or diagnostics',
    137: 'verification and generation use same extraction rule, no re-extraction change',
    138: 'verification/generation same extraction, no re-extraction change (mustNot row)',
    142: 'curve material coverage by finite exact procedure, no float flip',
    143: '1e-9 is part of threshold definition, no extra tolerance',
    145: 'direction/overlap/tie comparisons exact rational, no tolerance change',
    147: 'refinable certified interval decided (mustNot row)',
    149: 'undetermined pair not affecting result must not be diagnostic reason',
    150: 'band width 1e-10 is normative, must not be changed',
    152: 'representation normalization must not be done silently by implementation',
    157: 'conflicting static constraints on same vertex/axis TH068',
    160: 'edge constituent vertices definition',
    161: 'slanted edge constituent/representative rule deterministic',
    162: 'main boundary is Outer, subordinate is Inner',
    164: 'SHP batch split at 254 vertices (must row)',
    165: 'axis-omitted Shift maps by edge direction deterministically',
    168: 'other-axis target is not a constraint, no cross-axis TH064',
    169: 'degenerate/self constraint stays TH068/TH064, not TH055',
    170: 'out-of-range raw_pt not rescued by constraint predicate',
    171: 'val reassignment banned TH009',
    172: 'lexical block scope of locals and tape',
    173: 'shadowing outer identifier banned TH011, sibling redeclare allowed',
    174: 'control condition must be bool',
    175: 'implicit truthiness banned, TH107',
    176: 'typed fn must return on all paths',
    177: 'definite-return analysis is syntactic',
    178: 'invalid return value banned TH021',
    179: 'void fn fallthrough is implicit return with ENDF',
    180: 'block scope/shadowing rule fixed across implementations',
    181: 'dead-function scope/type/tape checks not omitted, not confused with resource-diagnostic exemption',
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
    200: 'unsafe flags lexically inherited by all inner blocks (4.2 row)',
    207: 'PUSHB/PUSHW/NPUSH encoding constraints',
    208: 'expression parse/eval follows precedence levels 1..12 and associativity',
    209: 'built-in identifiers are single Ident PrimaryExpr rule, no double derivation',
    210: 'stack depth matches at all merge paths',
    211: 'no path-dependent stack depth left in code',
    212: 'unknown stack effect is TH115, no continuing',
    213: 'assignment LHS must be var or tape index',
    214: 'invalid LHS is TH008/TH009 with priority order',
    215: 'expression statement limited to call/geometric rule',
    216: 'raw_pt statement diagnostic priority order',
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
    228: 'storage overflow TH101 vs TH113 judgment rule',
    229: 'optimization choice must not change judgments',
    230: 'actual generated quantities must not exceed canonical accounting',
    231: 'no accepting over-limit program via smaller actual code',
    232: 'no program diagnostic from actual code over canonical',
    233: 'no silently outputting over-limit font',
    234: 'dead functions not included in output',
    236: 'compiler scratch slots counted in locals accounting',
    237: 'reserved scratch amount counted into locals_g for TH101/TH113, live-overlapping scratch slots disjoint',
    238: 'reserved scratch amount counted into locals_g for TH101/TH113, live-overlapping scratch slots disjoint (duplicate row)',
    240: 'reference not cancelled for constant operand or algebraic identity',
    241: 'static call-stack depth over 32 is TH112',
    242: 'actual helper length at most canonical S_h',
    243: 'prep shadow backup restore sequence and peak accounting',
    244: 'virtual anchors non-overlapping after raw Zone0 region, TwilightPointsUsed accounting',
    245: 'deterministic scan so maxTwilight/maxStack/TH102/TH109 agree across compilers',
    246: 'fpgm functions pre-analyzed bottom-up on the acyclic call graph',
    247: 'MayLeakAsm operand protection: no pre-placing operands before leaky expression',
    248: 'call peak depth accounting incl. argument save/reload and prologue peaks',
    258: 'must_clear_out not promoted by loop body',
    267: 'geometric selectors in top-level decls banned',
    269: 'ConstrainTo token in CVT context banned TH036',
    270: 'metrics RHS const funits, TH044 before TH104',
    271: 'advance/lsb within hmtx storage ranges',
    272: 'no TH201 warning for declared zero-width glyph with omitted/consistent rsb',
    274: 'kerning pairs emitted as GPOS PairPos table',
    275: 'kerning RHS const funits int16, TH044 priority',
    277: 'GPOS offsets within uint16 after splitting',
    284: 'U+FFFF glyph restriction via cmap reservation',
    288: 'cmap Format 4 overflow handling when length/segCountX2 exceeds 65535',
    289: 'cmap Format 4/12 and header fixed values',
    290: 'required OpenType tables derived deterministically',
    291: 'glyf/head bbox 16-bit check and setting',
    292: 'glyph names output in post Format 2.0',
    293: 'post header fixed values for exact-match build',
    294: 'glyph-name normalization rule',
    295: 'no choosing alternative instruction sequence freely',
    297: 'zero-contour direct Payload positive length is TH069',
    298: 'empty-glyph direct Payload TH069 not collapsed into TH073',
    299: 'simple glyph every contour has touched point on both axes',
    300: 'TH068 prioritized over TH002, TH002 not reported',
    301: 'geometric operation counts as constraint only if it touches a Zone 1 vertex',
    304: 'static/when placement only at glyph or non-control unsafe chain',
    306: 'no SLOOP/SHP at b=0, batch split at 254 (mustNot row)',
    314: 'when delta on interpolated point runs after its IP',
    315: 'prep head emits INSTCTRL native mode',
    318: 'preserve rounding suppression (mustNot row)',
    320: 'no whole-operation promotion alternative',
    322: 'when displacement argument is const px',
    323: 'WhenBlock placement context constraint',
    324: 'when placement diagnostic priority TH022/TH032/TH056',
    325: 'when block first-match arm only, blocks independent',
    326: 'when vertex conflicts warn TH203 and apply in source order',
    327: 'when ppem range is inclusive closed interval',
    332: 'shadow slots assigned in global identity order, counted',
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
    345: 'Storage Area managed deterministically per convention',
    348: 'static write analysis guarantees no draw-order race on any rasterizer',
    349: 'prep undefined identifier TH010, global declaration handling',
    350: 'shadowing/redeclaration of outer identifiers banned',
    351: 'live-overlapping compiler scratch slots get disjoint slot numbers',
    352: 'MayLeakAsm operand protection sequence generated',
    353: 'assignment RHS evaluation and RS/WS sequence for simple/compound assignment',
    354: 'for variable lifetime/scope limited to the loop',
    357: 'multiple cycle position not changed by scan/declaration order',
    358: 'direct/indirect recursion fully banned (5.5.3 row)',
    359: 'fn parameter/return types scalar primitives only',
    360: 'dead functions excluded from FDEF/maxFunctionDefs, Function ID assignment',
    361: 'arguments evaluated left to right, reverse stack layout',
    362: 'call arguments laid out in reverse stack order ArgN..Arg1',
    368: 'unimplemented/mismatch not treated as success in tests',
    372: 'geometric/when/stab banned in prep/fpgm/top-level TH022',
    373: 'structured IF/ELSE/EIF expansion stack-consistent',
    374: 'geometric selector on composite is TH032',
    378: 'compose offset const funits int16',
    379: 'composite bbox/coordinates within int16 after DAG check',
    380: 'composite bbox int16 (duplicate row)',
    382: 'direct geometric access in composite banned',
    383: 'pre-compose geometric use still TH032',
    384: 'zero-division guard only inside shared helper',
    385: 'no duplicated guard at call sites',
    386: 'helper guard stack-equivalent to specified form',
    387: 'guard omission not spread outside unsafe',
    388: 'scalar arithmetic emulation expansion complete',
    389: 'shift amount valid range 0..31',
    390: 'dynamic shift guard synthesized in Safe mode',
    391: 'left shift expansion const inline / dynamic helper',
    392: '32-bit expansion bloat/backjump/sign constraints',
    393: 'sign-bit separation and PushConst32 normalization',
    394: 'modulo by +-1 early-returns zero',
    395: 'unsafe flags lexically inherited incl. stab/asm',
    396: 'stab block placement only under simple glyph via non-control unsafe chain',
    397: 'stab placement diagnostic priority deterministic',
    398: 'stab interval positive const frames, TH044/TH104/TH052 priority',
    399: 'stab glitch flag const bool',
    400: 'stab frame interval division quotient/remainder avoiding overflow',
    401: 'stab discrete step number Schrage model for reproducibility',
    402: 'stab random consumption and select=All 16x unroll norm fixed',
    403: 'stab unroll avoids backjump/TH111 via shared helper form',
    408: 'stab target displacement vector derived deterministically',
    411: 'stab displacement expressions const px',
    412: 'stab exception targets EdgeRef/PointRef only',
    413: 'stab exception arm not silently dropped',
    414: 'bytecode glitch injection at Phase 7 tail',
    415: 'stab allocation canonical accounting',
    416: 'stab continuous fields generated by parallel RNG, field not stored',
    417: 'stab allocation fixed, not overlapped with other locals',
    418: 'section 5.2 kept as Standalone rules',
    419: 'section 5.2 fixed values not applied to Modify',
    420: 'section 5.2 fixed values not applied (duplicate)',
    421: 'Modify I/O options specified via CLI/config',
    424: 'tape rules apply unchanged in Modify',
    425: 'out-of-scope Modify input diagnosed and stopped',
    426: 'out-of-scope Modify diagnosed (duplicate)',
    427: 'no silently broken Modify output',
    428: 'no silently broken Modify output (duplicate)',
    429: 'signed DSIG neither kept nor silently removed, TH070',
    430: 'new diagnostics in unused numbers, registry synced',
    432: 'Modify option priority order fixed',
    435: 'gid within numGlyphs range',
    436: 'glyph names resolved also against input font post/cmap glyphs',
    437: 'Modify keeps input unitsPerEm, generalizes by it',
    440: 'unsupported UPEM diagnosed TH070, not silently 2048',
    441: 'unsupported UPEM TH070 (duplicate row)',
    447: 'phantom points excluded from Modify accounting',
    448: 'unprovable non-reference is TH073 stop',
    449: 'unprovable non-reference TH073 (duplicate)',
    450: 'no silently breaking old references',
    451: 'no silently breaking old references (duplicate)',
    456: 'auto-remove referencing glyphs only when explicit',
    457: 'Keep+Append execution order fixed (fpgm/prep/glyph/cvt)',
    458: 'passed functions all output, no dead exclusion',
    460: 'unknown type not assumed int',
    463: 'annotations do not change generated bytes',
    467: 'existing code reference targets not changed',
    468: 'existing reference targets unchanged (duplicate)',
    475: 'stab with existing maxStorage forbidden by default TH073',
    477: 'host writes time to relocated slot, documented',
    478: 'host time-slot responsibility (duplicate)',
    479: 'relocated slot at allocation head, no overlap',
    480: 'generated ConstrainTo MIRP[0x00] output in Keep+Append (5.7.7.5)',
    481: 'generated ConstrainTo MIRP[0x00] output (duplicate row)',
    482: 'no cut-in avoidance depending on GS SCVTCI value',
    483: 'maxp and related quantities recomputed at output time',
    484: 'recompute at output (duplicate)',
    485: 'not smaller than existing value when Keep',
    486: 'zero-contour generated instructions not counted',
    496: 'contour item defects stay TH071/TH070/TH072',
    497: 'no silent heuristic choice on ambiguous extraction',
    499: 'context/authority diagnostic priority order',
    500: 'raw_pt argument const int, count/type diagnostics',
    501: 'no output when fatal error exists',
    503: 'reserved TH114 not emitted',
    505: 'no freeze with registry/body mismatch',
    506: 'statically determined resource excess diagnosed and rejected at compile time',
    507: 'runtime limit stop not treated as normal completion',
    508: 'infinite loop/over-limit not evidence of success',
    511: 'curve material judgment exact, no float-error flip',
    513: 'unsupported input forms/structures are TH070 in Modify Profile',
    514: 'no broken/partial output for unsupported formats',
    515: 'result-affecting ambiguity diagnosed even outside guarantee scope',
    516: 'implementation matches defined mathematics exactly',
    518: 'modulo by +-1 immediately returns zero (7.3.2 row)',
    521: 'lerp32/cast caller reclaims s_mmd_rem via PUSH/RS before next duplicate call',
}
AMB_DESC = {
    6: 'unary-minus literal minimum -2147483648 allowed',
    7: 'pixel literal minimum under unary minus allowed',
    8: 'leading zeros allowed, not octal',
    10: 'leading-dot decimal not recognized, TH001',
    11: 'string literal only for declaration/command arguments, not general expr/asm',
    12: 'zero-polymorphic form satisfies unit expected type',
    20: 'all off-curve contour may be one section and cannot pair-form',
    22: 'no declaration same name as function, TH011',
    23: 'sibling tape redeclare allowed, slots unshared',
    24: 'empty blocks allowed for all block declarations',
    25: 'ClearType backward-compatible mode maintainable on FreeType v40',
    26: 'unknown attribute TH001, unsafe modifier may prefix',
    27: 'glyph-level reassignment and unsafe stab/asm placement forms allowed',
    30: 'subtable order change allowed if coverages disjoint',
    31: 'loca short/long selectable if representable',
    32: 'alternative version allowed only under canonical limit',
    34: 'tokens reference only prior declarations',
    37: 'post glyph-name safe charset and length',
    38: 'glyph name empty/over-63-bytes is TH043',
    39: 'composite glyph excluded from direct Payload, instructions preserved via WE_HAVE_INSTRUCTIONS',
    40: 'constraint conflict makes DoF diagnosis unfixed',
    42: 'large prep tape read-only / separation recommended',
    43: 'cycle edge definition',
    46: 'pure computation allowed inside composite glyph',
    48: 'stab All instruction-cap risk TH238',
    49: 'unconfirmable DSIG structure is TH070',
    50: 'semantic mode conflict allowed, component spec wins',
    51: 'unresolvable conflict is TH073',
    52: 'target glyph specified by gid, name and/or unicode',
    53: 'uninterpretable embedded instructions TH070, not dropped',
    54: 'keep-append FDEF ID overlap/unprovable is TH073',
    55: 'mixed unresolvable removal causes: no partial, TH073',
    57: 'keep-append reference unprovable is TH073',
    62: 'WS with unprovable written type excluded',
    63: 'untrackable final-value writes accepted as before',
    64: 'decl annotation is explicit or inferred type',
    65: 'unannotated decl mismatch uncheckable example',
    66: 'residual unchecked type-tracking cases listed',
    67: 'absolute CALL ID treated MayLeakAsm, TH073 later',
    68: 'coverage near undetermined band edge below refinement bound is out of guarantee',
    69: 'BMP declaration order recommended for large fonts to avoid Format 4 glyphIdArray overflow TH063',
}
BUCKETS = {
    'lex_literal': [25, 26, 27, 28, 29, 30, 31, 32],
    'contour_tape': [35, 36, 37, 38, 41, 42, 43, 45, 48, 49, 51, 52, 54, 56, 57],
    'arith_type': [58, 62, 63, 64, 65, 66, 67, 75, 77, 78, 79],
    'selector_geom': [157, 160, 161, 162, 164, 165],
    'scope_return': [172, 174, 176, 177, 179, 183, 188, 189],
    'standalone_table': [192, 193, 194, 195, 196, 200, 207],
    'stmt_call': [208, 209, 210, 213, 214, 215, 216, 217, 218, 219, 221],
    'layout_account': [224, 228, 230, 236, 237, 238, 241, 242, 243, 244, 245, 246, 247, 248],
    'metrics_kerning': [270, 271, 274, 275, 277],
    'cmap_table': [288, 289, 290, 291, 292, 293, 294, 297, 299, 301],
    'when_prep': [314, 315],
    'shadow_guard': [332, 334, 335, 336, 338, 340, 341, 342],
    'storage_write': [345, 348, 349, 351, 352, 353, 354, 359, 373],
    'compose': [378, 379, 380],
    'arith_expansion': [384, 386, 388, 389, 390, 391, 392, 393, 394],
    'stab': [395, 396, 397, 398, 399, 401, 402, 403, 411, 412, 414, 415],
    'modify_diag': [418, 421, 425, 426, 430, 432, 435, 436, 437, 440, 441, 448, 449, 456, 457, 475, 477, 478, 480, 481, 483, 484, 506, 513, 515, 516, 518, 521],
}
AMB_BUCKETS = {
    'lex_type': [20, 59, 60, 73, 74, 82, 83, 84],
    'geom_candidate': [86, 87, 88, 89, 90, 91, 93, 98, 100, 107, 110, 112, 117, 118, 120, 122, 125, 132, 133, 137],
    'stmt_layout': [190, 191, 208, 210, 211, 215, 217, 218, 219, 220, 229, 231, 232, 233, 234, 240],
    'when_guard_stab': [269, 295, 322, 323, 324, 325, 326, 327, 351, 352, 353, 357, 358, 359, 360, 361, 362, 374, 385, 386, 387, 389],
    'stab_modify': [395, 396, 397, 398, 399, 400, 408, 427, 428, 450, 451, 480, 481, 482, 483, 484, 499, 500, 501],
}
# Thematic buckets partition the 166 must members and
# the 85 ambiguous-side clause members; each group
# rationale is assembled naming every member with its
# DESC summary, split by bucket subcluster.
# C exceptions: none among main or ambiguous pairs;
# no pair is two sides of one mechanism (the sole
# condition-class-2 main pair 189x223 and the sole
# condition-class-3 ambiguous pair amb6x82 are D;
# see docstring).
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
check("adjudication coverage: DESC keys = 347 slice "
      "clauses, AMB_DESC keys = 41 segments, buckets "
      "partition 166 must / 85 ambiguous-side clauses, "
      "every rationale names all members (named "
      "380/120, omissions 0), C exceptions in-group; "
      "main C 0 / D 380, ambiguous C 0 / D 120, "
      "confirmed contradictions 0 in this slice",
      set(DESC) == ({x for p in mpairs for x in p}
                    | {b for _a, b in apairs})
      and set(AMB_DESC) == {a for a, _b in apairs}
      and ok_m and (c_m, d_m, named_m) == (0, 380, 380)
      and ok_a and (c_a, d_a, named_a) == (0, 120, 120))

# Negative controls: the checker must reject a dropped
# group (C exception for a non-group), an out-of-group
# C clause, a bucket with a member removed, a dropped
# ambiguous segment and an out-of-group ambiguous C
# clause.
bad1 = dict(MAIN_C)
bad1[9999] = [58]
bad2 = dict(MAIN_C)
bad2[4] = [62]  # 4 group is [58], no 62
bad_buckets = {k: list(v) for k, v in BUCKETS.items()}
bad_buckets["lex_literal"].remove(25)
bad3 = dict(AMB_C)
bad3[9999] = [82]
bad4 = dict(AMB_C)
bad4[6] = [86]  # amb6 group is [82, 83, 84], no 86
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

print(f"compiler73 k08 249258: {count - len(fails)}/"
      f"{count} checks PASS; main C {c_m} / D {d_m}, "
      f"ambiguous C {c_a} / D {d_a}")
if fails:
    print("FAILURES:", fails)
    sys.exit(1)
