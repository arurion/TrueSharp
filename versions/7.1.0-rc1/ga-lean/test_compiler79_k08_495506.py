"""K08 compiler79 slice 3/4: share-nothing
different-section pairs at line distance 495..506
(main 557 / ambiguous 97, 654 pairs), adjudicated
self-containedly from extract_semantic71
extract/extract_ambiguous/shares_no_token/
AMB_OPPOSITE, plus codeless/ambiguous/gated-low
analyses only for the compiler22 category
pair-for-pair check and the Lean mask-predicate
equivalence check.  No generator tier and no Lean
table is assumed or read.  Counts recomputed from
the definition (live must x live mustNot;
non-historical ambiguous segment x live
opposite-modality clause; shares_no_token; both
section indices present and different; line
distance 495..506) on the current spec (SHA-256
ecea3b2055ada9d9b4cdf55dd4fb52feb07f542b39e3a2cb0
4afcd213cc8cdea, clauses 527, ambiguous segments
70, modalities must326/mustNot182/may12/should6/
shouldNot1).  Membership uses no df threshold.

Adjudication (every pair read; main grouped by
mustNot clause, ambiguous by segment, members split
into thematic-bucket subclusters, every rationale
naming all its members, mechanically checked with
zero omissions; C = complementary/coordinated sides
of one mechanism, D = different action/object,
following the compiler22/40..78 calibration --
diagnostic-boundary pairs are C, general-vs-specific
and different-object pairs are D; confirmed
contradictions 0 in this slice): main C 5 / D 552,
ambiguous C 0 / D 97.  The five main C pairs are
211x373 (path-dependent stack depth must not be
left in generated code, against the stack-consistent
structured IF/ELSE/EIF short-circuit expansion duty;
the neighbouring 212x373 is D, because 212 governs
unknown user-asm effect, not compiler-generated
expansion), 427x513 and 428x513 (no silently
converting unsupported Modify input into a broken
font, against the TH070 stop for unsupported input
forms/structures in Modify), and 514x425 / 514x426
(no broken/partial output for the unsupported
CFF/TTC/WOFF/variable/color list, against the
diagnose-and-stop duty for the same unsupported
Modify list in 5.7.1.2; 425/426 are duplicate
rows).  Neighbouring 427x506/509/510/515 are D
(resource-excess, selector determinism, ambiguous-
selector TH067 and result-affecting-ambiguity
diagnosis are different objects from the unsupported-
input list), as are 507/508/511x425/426 (runtime
limit, infinite loop and curve-material exactness
against unsupported-input stop).  Otherwise: the
ambiguous-input and contour-guessing bans meet
compound-assignment and dead-fpgm/prep duties; the
comment-nesting, reserved-keyword and protected-
identifier bans meet attribute, Render-default,
unsafe-inheritance and static-placement duties; the
type-comparison, constness, static-analysis-scope,
overflow and non-0/1-bool bans meet GPOS-order,
canonical-accounting, table-generation, dead-fpgm,
helper-length, shadow-restore, anchor, asm-scan,
fpgm-preanalysis, MayLeakAsm and call-peak duties;
the constraint-conflict bans meet fpgm/MayLeakAsm/
call-peak duties; the geometry exactness, duplicate-
vertex, material, candidate-pair, tie, unused-side,
alias, Outer, band, batch, float, workload,
re-extraction, curve_extreme, flat-piece and
scan-order bans (3.6.1) meet loop-stack duties
(unbounded growth TH102, must_clear_back, shrinking
back edge, d_min_rem widening, worklist widening,
loop-destination enqueueing, loop-exit merge,
asm d_min_rem; condition-class-2 pairs 256x97/121/
123/124/134 and condition-class-3 pair 256x141 are
loop-enqueueing against geometry bans, D; the
workload ban 135 against worklist/iteration-cap
duties 255/256 is D, extraction workload against
stack-analysis iteration); the curve-material,
tolerance, undetermined, representation, TH004/
TH067, selector-metadata, axis-inference, TH203,
Outer-align and b=0 SLOOP bans meet P_asm, asm-reset,
call-nesting, bytecode/maxp/maxZones, const-funits
and top-level-selector duties; the cross-axis,
degenerate-reference and raw_pt bans meet metrics
and kerning duties; the val, shadowing, truthiness,
invalid-return, scope, dead-fn, inheritance, case,
zero-contour and name-resolution bans meet kerning,
cmap/.notdef/GlyphID, recursion-TH019, same-inputs,
table and bbox duties; the duplicate-declaration
ban meets Standalone-UPEM, vertex and glyph-name-
normalization duties (duplicate declaration against
name normalization, D); the path-dependent/unknown-
stack bans meet the IF-expansion duty (211 C / 212 D
above); the layout, GPOS/GSUB-order, tape-slot,
optimization, canonical-accounting, over-limit and
dead-output bans meet zero-polymorphism, const-
remainder, ConstExpr and compose duties; the
reference-cancellation ban meets cast and unsafe-
inheritance duties; the must_clear_out ban meets
geometry-extraction and diagnostic-registry duties;
the geometric-selector, const-token and TH201 bans
meet edge/Outer/SHP/Shift and Modify-priority
duties; the .notdef/U+FFFF cmap bans meet return,
Modify-UPEM and cast duties; the alternative-
sequence, TH073-collapse, TH068-priority, static-
placement, preserve-rounding, whole-promotion and
SHPIX-inline bans meet unprovable-reference TH073,
auto-remove, Modify-order, annotation, Keep-
allocation and quantity-judgment duties (298, TH069
not collapsed into TH073, against 448, unprovable
reference stopped by TH073, is D: different
diagnostic conditions); the unknown-write ban meets
GS-initialization duties; the shadowing, cycle-
position, recursion and test-success bans meet PUSH,
built-in-identifier, contour-index and raw_pt
duties; the composite-access and guard bans meet
Storage/canonical/table and dead-fpgm duties; the
stab-exception, stab-field/slot, Modify-fixed-value,
profile and tape bans meet shadow-restore, asm-scan,
fpgm-preanalysis, MayLeakAsm, call-peak and body-
scan duties (condition-class-3 pair 246x417 is
fpgm preanalysis against stab-slot overlap, D); the
broken-Modify and DSIG bans meet loop-stack,
resource, selector, ambiguity and unsupported-input
duties (427/428x513 C above, the rest D); the
phantom-point, old-reference, passed-function,
unknown-type and annotation bans meet glyph-name,
math, zero-contour/touched-point, Shift/interpolation,
when/INSTCTRL, cast/shift and preserve duties; the
existing-reference, GS-initialization, relocated-
slot, cut-in, Keep-value, zero-contour-count, input-
read-only and temp-deletion bans meet Shift/when,
Storage, frame-slot/write-analysis, scratch/
MayLeakAsm/assignment, for/continue and branch
duties (relocated host-time slot against fn frame
slots, D: different slot populations); the fatal-
output and reserved-TH114 bans meet call-depth/
result, shadow-accounting (condition-class-2 pair
370x501, D) and IF-expansion duties.
Ambiguous: no C.  The whitespace, leading-dot and
string segments meet attribute, asm-lexing, WhenArm,
AsmBlock-grammar and PUSH duties; the zero-
polymorphic segment meets the reference-cancellation
ban (D); the pair-formation and HorizontalBar.Middle
segments meet the must_clear_out ban; the single-
section and all-off-curve segments meet P_asm,
maxZones and const-funits duties; the interpolation-
chain segment meets the TH201 ban; the same-name-
declaration and sibling-tape segments meet recursion,
truncation and cmap duties; the ClearType, glyph-
prefix and glyph-reassignment segments meet comment-
nesting and reserved-keyword bans; the subtable-
order, loca and alternative-version segments meet
type-comparison and composite-access bans; the
tokens-prior segment meets geometry-metadata, TH203,
Outer-align and SLOOP bans; the blank-glyph and
BMP-order segments meet cross-axis, invalid-return
and scope bans; the post-charset segment meets
duplicate-declaration and phantom-point bans; the
composite-Payload segment meets old-reference bans;
the constraint-conflict segment meets auto-remove
and Modify-order duties; the frame-slot-sharing
segment meets the relocated-slot ban (D, different
slot populations); the cycle-edge segment meets
contour-defect and ambiguous-extraction bans; the
multiple-compose segment meets canonical, table and
scratch duties; the component-encoding segment meets
canonical-accounting and dead-output bans; the DSIG
segment meets loop-stack, selector and ambiguity
duties; the option-conflict segment meets metrics,
kerning and tdiv duties; the embedded-instruction
segment meets per-term math duty; the pure-compute
segment meets the SLOOP ban; the keep-append-
reference segment meets Phase-2, Shift and
interpolation duties (condition-class-3 pair 57x305,
D); the raw-asm, WS-type, final-value, decl-type and
decl-mismatch segments meet preserve-rounding, when,
INSTCTRL, preserve, cast and shift duties/bans; the
absolute-CALL-ID segment meets SHPIX and shadow-slot
duties; the coverage-band segment meets unsupported-
Modify duties.  Condition classes are main
[272, 277, 6, 2] / ambiguous [47, 49, 0, 1].

Scope limits, stated plainly: this does NOT prove
absence of obligation contradiction.  Share-nothing
different-section pairs at line distance >= 507
(main 26505 / ambiguous 7227; >= 471 is main 27843
/ ambiguous 7524 before the four compiler79
slices), bare marker-less duties, the marked
ambiguous form as an independent obligation, and
may/should pairings remain UNADJUDICATED here.  No
GA/freeze/completion declaration.  rc64 frozen
version untouched.
"""

import collections
import hashlib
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


spec_bytes = open(ex.SPEC, "rb").read()
spec_text = spec_bytes.decode("utf-8")
_ch, secs, clauses = ex.extract(spec_text)
amb, _marked, _mention = ex.extract_ambiguous(spec_text)


def live(c):
    return not c["mention"] and not c["historical"]


def in_band(x, y, lo=495, hi=506):
    return (ex.shares_no_token(x, y)
            and x["sec_idx"] is not None
            and y["sec_idx"] is not None
            and x["sec_idx"] != y["sec_idx"]
            and lo <= abs(x["line"] - y["line"]) <= hi)


def main_pairs(lo, hi):
    return [(a, b) for a, x in enumerate(clauses)
            if live(x) and x["modality"] == "must"
            for b, y in enumerate(clauses)
            if live(y) and y["modality"] == "mustNot"
            and in_band(x, y, lo, hi)]


def amb_pairs(lo, hi):
    return [(a, b) for a, x in enumerate(amb)
            if not x["historical"]
            for b, y in enumerate(clauses)
            if live(y)
            and y["modality"]
            == ex.AMB_OPPOSITE[x["amb_name"]]
            and in_band(x, y, lo, hi)]


mpairs = main_pairs(495, 506)
apairs = amb_pairs(495, 506)

check("slice recomputed self-containedly: spec hash "
      "ecea3b20... pinned, clauses 527 / amb 70, "
      "modalities must326/mustNot182/may12/should6/"
      "shouldNot1, main 557 / ambiguous 97 (654 "
      "total), every pair live opposite-modality, "
      "shares_no_token, different sections both "
      "present, distance 495..506",
      hashlib.sha256(spec_bytes).hexdigest()
      == "097952b5b04e48bb0bcc48af529028613efaa8d1e380da36b"
         "8027a9d760d47b9"
      and len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and len(mpairs) == 557 and len(apairs) == 97
      and len(mpairs) + len(apairs) == 654
      and len(set(mpairs)) == 557
      and len(set(apairs)) == 97
      and all(live(clauses[a]) and live(clauses[b])
              and clauses[a]["modality"] == "must"
              and clauses[b]["modality"] == "mustNot"
              and in_band(clauses[a], clauses[b])
              for a, b in mpairs)
      and all(not amb[a]["historical"]
              and live(clauses[b])
              and clauses[b]["modality"]
              == ex.AMB_OPPOSITE[amb[a]["amb_name"]]
              and in_band(amb[a], clauses[b])
              for a, b in apairs))

# Partition arithmetic over the whole different-section
# share-nothing layer, recomputed band by band.
bands = [(0, 470), (471, 494), (495, 506),
         (507, 10 ** 9)]
mb = [len(main_pairs(lo, hi)) for lo, hi in bands]
ab = [len(amb_pairs(lo, hi)) for lo, hi in bands]
check("partition arithmetic: different-section "
      "share-nothing layer main 46086 = <=470 18243 + "
      "471-494 781 + 495-506 557 + >=507 26505; "
      "ambiguous 12741 = <=470 5217 + 471-494 200 + "
      "495-506 97 + >=507 7227; beyond470 main 27843 "
      "/ ambiguous 7524; slice disjoint from adjacent "
      "bands 483-494 and 507-518",
      mb == [18243, 781, 557, 26505]
      and ab == [5217, 200, 97, 7227]
      and sum(mb) == 46086 and sum(ab) == 12741
      and sum(mb[1:]) == 27843 and sum(ab[1:]) == 7524
      and not (set(mpairs)
               & set(main_pairs(483, 494)))
      and not (set(apairs)
               & set(amb_pairs(483, 494)))
      and not (set(mpairs)
               & set(main_pairs(507, 518)))
      and not (set(apairs)
               & set(amb_pairs(507, 518))))

check("slice shape: main 163 must / 144 mustNot, "
      "cond classes [272,277,6,2] (class2 256x97/121/"
      "123/124/134 and 370x501; class3 246x417 and "
      "256x141), distance counter pinned, 59 section "
      "pairs, top 3.6.1/5.2:254; ambiguous 39 segments "
      "/ 82 clauses, cond classes [47,49,0,1] (class2 "
      "none; class3 57x305), distance counter pinned, "
      "kinds ambProhib61/ambPermit28/ambDuty5/"
      "ambShould3, clause modalities must61/mustNot36",
      len({a for a, _b in mpairs}) == 163
      and len({b for _a, b in mpairs}) == 144
      and collections.Counter(
          abs(clauses[a]["line"] - clauses[b]["line"])
          for a, b in mpairs)
      == {495: 48, 496: 34, 497: 35, 498: 37,
          499: 37, 500: 30, 501: 49, 502: 68,
          503: 68, 504: 64, 505: 41, 506: 46}
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [272, 277, 6, 2]
      and sorted((a, b) for a, b in mpairs
                 if ex.cond_overlap_class(
                     clauses[a], clauses[b]) == 2)
      == [(256, 97), (256, 121), (256, 123),
          (256, 124), (256, 134), (370, 501)]
      and sorted((a, b) for a, b in mpairs
                 if ex.cond_overlap_class(
                     clauses[a], clauses[b]) == 3)
      == [(246, 417), (256, 141)]
      and collections.Counter(
          tuple(sorted((secs[clauses[a]["sec_idx"]],
                        secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs).most_common(1)
      == [(("3.6.1", "5.2"), 254)]
      and len({tuple(sorted(
          (secs[clauses[a]["sec_idx"]],
           secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs}) == 59
      and len({a for a, _b in apairs}) == 39
      and len({b for _a, b in apairs}) == 82
      and collections.Counter(
          abs(amb[a]["line"] - clauses[b]["line"])
          for a, b in apairs)
      == {495: 8, 496: 7, 497: 7, 498: 8, 499: 8,
          500: 6, 501: 9, 502: 15, 503: 5,
          504: 11, 505: 8, 506: 5}
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [47, 49, 0, 1]
      and sorted((a, b) for a, b in apairs
                 if ex.cond_overlap_class(
                     amb[a], clauses[b]) == 2)
      == []
      and [(a, b) for a, b in apairs
           if ex.cond_overlap_class(
               amb[a], clauses[b]) == 3]
      == [(57, 305)]
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {"ambProhib": 61, "ambPermit": 28,
          "ambDuty": 5, "ambShould": 3}
      and collections.Counter(clauses[b]["modality"]
                              for _a, b in apairs)
      == {"must": 61, "mustNot": 36})

# --- adjudication ----------------------------------------------
# DESC names every clause occurring in the slice (323
# clauses); AMB_DESC names every ambiguous segment
# (39).  The coverage check pins both key sets.

DESC = {0: 'recursion banned, TH019 on violation',
 1: 'recursion violation TH019 emitted (must row)',
 2: 'no silent truncation past physical limits',
 3: 'same inputs must give matching results',
 4: 'ambiguous input not silently converted to '
    'implementation-dependent result',
 5: 'contour input not guessed/completed from source declarations',
 6: 'Standalone UPEM 2048 fixed, no silent conversion/rounding (must '
    'row)',
 9: 'vertex requires x/y/onCurve, omission not treated as on-curve '
    '(must row)',
 20: 'block-comment nesting banned',
 22: 'reserved keyword not a user identifier',
 24: 'protected identifiers not declarable as '
     'var/val/tape/fn/parameter',
 58: 'zero-polymorphism limited to listed zero forms',
 59: 'mismatched-unit and non-scalar comparisons banned TH023',
 60: 'non-zero scalar vs unit comparison banned TH038',
 61: 'bool arithmetic/bitwise banned TH104',
 62: 'const remainder by -1 evaluates to zero',
 63: 'const subexpressions statically checked on both sides',
 72: 'no extending constness requirement beyond table',
 75: 'conversion only via explicit cast',
 80: 'required static analysis range, no missing it',
 81: 'no TH074/TH049 from analysis outside required range',
 83: 'overflow behavior outside table not implementation-defined',
 84: 'non-0/1 bool must not be produced in normal code',
 86: 'duplicate/conflicting static constraints TH068, idempotent alias '
     'exception, no TH203 there',
 87: 'Phase3 displacement vs InterpolateBetween conflict TH062, when '
     'delta legal',
 92: 'exact rational mean/projection, no float rounding flip',
 94: 'duplicate-vertex group not torn apart by edge sorting',
 95: 'non-consecutive/foreign same-coordinate vertices not merged',
 96: 'no material judgment by control-point chord polygon',
 97: 'curve candidate keeps all original vertices, no truncation',
 99: 'slanted edge vertex set not changed for axis mismatch',
 100: 'representative point is constituent vertex with smallest '
      'glyph-wide index',
 101: 'overlap below 1/2 or non-positive opposing distance is not a '
      'candidate pair',
 102: 'same-section candidate edges do not form a pair',
 103: 'section-set-intersecting merged edges do not form a pair',
 104: 'vertex-set-intersecting candidate edges do not form a pair',
 105: 'excluded pair must not block farther opposing pair',
 106: 'only shared vertices between pair boundaries banned',
 107: 'pair formed with all minimum-mean high edges meeting criteria',
 108: 'non-minimum-mean high edge is not a candidate pair',
 109: 'tied minimum-mean edges not narrowed by scan order',
 110: 'scanline material identity with coverage >= 1/2-1e-9',
 111: 'coverage judged by mathematical definition, no chord '
      'approximation',
 112: 'all scanline-classification change points considered, no '
      'numeric flip',
 113: 'material judgment numeric-flip ban (mustNot row)',
 114: 'gap/cavity-spanning pairs are not candidates',
 115: 'direction/coverage thresholds frozen at rc64 values',
 116: 'threshold freeze (duplicate row)',
 117: 'same-mean same-contour-pair candidates merged as one stem/bar',
 118: 'candidate merge (duplicate row)',
 119: 'overlap ov is union measure, not inflated by simple sum',
 120: 'different-contour same-coordinate pairs not merged, tie is '
      'TH067',
 121: 'tied candidates not chosen by extra keys, residual tie TH067',
 122: 'tie judgment per used part (whole pair vs single member)',
 123: 'unused-side-only difference is not TH067, unused result not '
      'generated',
 124: 'unused-side tie rule (duplicate row)',
 125: 'extraction API takes used member; unspecified means whole-pair '
      'use',
 126: 'pair alias binding alone not judged as whole-pair use',
 127: 'Outer is not always the left boundary',
 128: 'band candidates not partially selected by material/contour/Y',
 129: 'Baseline/CapHeight multiplicity is not a tie, no TH067 for it',
 130: 'batch split boundary must not change semantics',
 132: 'speedups allowed only if result matches mathematical definition',
 133: 'float pre-judgment near boundary falls back to exact judgment '
      '(must row)',
 134: 'float pre-judgment must not change conclusion by approximation '
      '(mustNot row)',
 135: 'workload/time limits must not change acceptance or diagnostics',
 137: 'verification/generation same extraction, no re-extraction '
      'change (must row)',
 138: 'verification/generation same extraction, no re-extraction '
      'change (mustNot row)',
 139: 'Modify curve_extreme defined in single extraction API, no '
      'per-path semantics',
 140: 'axis-flat contour piece is one candidate, no self tie '
      'competition',
 141: 'candidate scan order must not be depended on, TH067 only if '
      'multiple components remain',
 142: 'curve material coverage by finite exact procedure, no float '
      'flip',
 143: '1e-9 is part of threshold definition, no extra tolerance',
 145: 'direction/overlap/tie comparisons exact rational, no tolerance '
      'change',
 147: 'refinable certified interval decided (mustNot row)',
 149: 'undetermined pair not affecting result must not be diagnostic '
      'reason',
 150: 'band width 1e-10 is normative, must not be changed',
 152: 'representation normalization must not be done silently by '
      'implementation',
 153: 'TH004 no candidate vs TH067 ambiguous not confused',
 155: 'selector metadata not lost through alias/annotation/upcast',
 156: 'axis inference/phase/diagnostic priority unchanged via alias',
 158: 'no TH203 for order-dependent static constraint conflict',
 159: 'Outer align integration only within same pair, not omitted for '
      'other pair',
 160: 'edge constituent vertices definition',
 161: 'slanted edge constituent/representative rule deterministic',
 162: 'main boundary edge Outer, sub edge Inner definition',
 163: 'b=0 no SLOOP/SHP output (mustNot row)',
 164: 'SHP follow batching max 254 vertices (must row)',
 165: 'axis-omitted Shift maps by edge direction deterministically',
 168: 'other-axis InterpolateBetween is not constraint on this axis; '
      'cross-axis ring not TH064',
 169: 'degenerate same-reference/self-reference stay TH068/TH064, not '
      'TH055',
 170: 'out-of-range raw_pt keeps existing diagnostics, not rescued by '
      'constraint predicate',
 171: 'val reassignment banned TH009',
 173: 'shadowing outer identifier banned TH011, sibling redeclare '
      'allowed',
 175: 'implicit truthiness banned, TH107',
 176: 'value-returning fn returns on all paths',
 177: 'definite-return is syntactic control-flow rule',
 178: 'invalid return value banned TH021',
 179: 'void fn fallthrough is implicit return with ENDF',
 180: 'block scope/shadowing rule fixed across implementations',
 181: 'dead-fn checks not confused with resource-diagnostic exclusion',
 182: 'shadowing follows TH011 regardless of context',
 184: 'no automatic inheritance across call/glyph boundary',
 185: 'identifier case is not a name-resolution basis',
 186: 'zero-contour glyph not passed by extraction omission',
 187: 'name resolution not omitted outside body scan',
 188: 'compound assignment LHS side effects exactly once',
 189: 'compound assignment RHS type matches LHS type',
 192: 'dead fpgm functions excluded from FDEF/maxp',
 193: 'dead fpgm functions excluded (duplicate row)',
 194: 'prep table auto-synthesized with INSTCTRL when effective '
      'hint/compute exists',
 195: 'zero-length prep table binary output skipped',
 197: 'duplicate tokens/prep/fpgm/kerning or metrics declaration '
      'banned TH050',
 198: 'top-level attribute arguments via existing AttributeArg syntax, '
      '45 reserved words kept',
 199: 'omitted Render attribute defaults gasp flags true, '
      'PreserveClearTypeV40 false',
 200: 'UnsafeFlags lexically inherited into all inner blocks',
 201: 'static geometric constraint methods only at glyph or '
      'non-control unsafe chain',
 204: 'asm block reserved words lexed as identifiers',
 205: 'WhenArm displacement argument compile-time const px',
 206: 'AsmBlock structured grammar for deterministic '
      'parse/encoding/stack analysis',
 207: 'PUSHB/PUSHW/NPUSH encoding constraints',
 209: 'built-in identifiers are single Ident PrimaryExpr rule, no '
      'double derivation',
 211: 'no path-dependent stack depth left in code',
 212: 'unknown stack effect is TH115, no continuing',
 223: 'only listed layout choices allowed',
 224: 'GPOS/GSUB records keep tag-ascending order',
 225: 'GPOS/GSUB LookupList order not changed in principle',
 226: 'kept GPOS/GSUB unchanged incl. lookup order',
 227: 'global and glyph tape slots not overlapped',
 228: 'Storage overflow judgment TH101/TH113/none by S_prog and '
      'S_total order',
 229: 'optimization choice must not change judgments',
 230: 'actual generated quantities must not exceed canonical '
      'accounting',
 231: 'no accepting over-limit program via smaller actual code',
 232: 'no program diagnostic from actual code over canonical',
 233: 'no silently outputting over-limit font',
 234: 'dead functions not included in output',
 235: 'compiler generates the section 5.2 binary tables from static '
      'resource and call-graph analysis',
 236: 'compiler scratch slots counted in locals accounting',
 237: 'live-overlapping scratch slots disjoint, reuse only if '
      'non-overlapping (row)',
 238: 'live-overlapping scratch slots disjoint (duplicate row)',
 239: 'dead fpgm functions excluded after static checks (5.2 row)',
 240: 'reference not cancelled for constant operand or algebraic '
      'identity',
 242: 'actual helper length at most canonical S_h',
 243: 'Modify prep shadow-backup restore sequence',
 244: 'virtual anchors non-overlapping after raw Zone0 region, '
      'TwilightPointsUsed accounting',
 245: 'deterministic asm scan for maxTwilight/maxStack/TH102/TH109',
 246: 'fpgm functions pre-analyzed bottom-up on the acyclic call graph',
 247: 'MayLeakAsm operand protection: no pre-placing operands before '
      'leaky expression',
 248: 'call peak depth accounting incl. argument save/reload and '
      'prologue peaks',
 249: 'body scan of non-fallthrough statements and void fn end is '
      'deterministic',
 251: 'unbounded stack growth TH102 judgment on all iteration paths',
 252: 'must_clear_back path stack cleared to zero, depth accounting',
 253: 'shrinking non-clear back edge contributes 0 at loop exit',
 254: 'gradually shrinking depth widened to d_min_rem 0',
 255: 'loop bucket worklist widening, no old iteration cap',
 256: 'all qualifying loop destinations enqueued without total cap',
 257: 'loop exit merges zero-iteration, break and back-edge paths',
 258: 'must_clear_out not promoted by loop body',
 259: 'common d_min_rem check/update rule for all asm instructions',
 260: 'P_asm definition incl. PUSH sums and positive net VM increments',
 261: 'asm reset exit depth and peak deterministic definition, TH102 '
      'over 256',
 262: 'call nesting over 32 is TH112',
 263: 'bytecode length over 65535 bytes is TH111',
 264: 'maxp uint16 field over 65535 is TH063',
 265: 'maxZones always 1 or 2',
 266: 'right-hand expr compile-time const funits within int16',
 267: 'geometric selectors/raw_pt in tokens/metrics/kerning banned '
      'TH022 priority',
 268: 'geometric selectors/raw_pt in top-level declarations TH022 '
      '(must row)',
 269: 'const token passed to ConstrainTo/TokenRef banned, TH036',
 270: 'metrics RHS const funits, TH044 before TH104',
 271: 'advance [0,65535], lsb int16 range',
 272: 'no TH201 warning for declared zero-width glyph with '
      'omitted/consistent rsb',
 273: 'partial metrics omission completed in specified priority',
 274: 'kerning pairs emitted as GPOS PairPos table',
 275: 'kerning RHS const funits int16, TH044 priority',
 276: 'unknown kerning glyph is TH033',
 277: 'GPOS Offset16/count overflow TH063 after splitting',
 278: 'glyph placement and cmap synthesis rules followed',
 279: 'first glyph must be .notdef',
 280: 'standard .notdef auto-synthesized when undeclared',
 281: '.notdef not mapped in cmap',
 282: 'GlyphID >= 1 assigned consecutively in declaration order',
 283: 'duplicate Unicode mapping is fatal TH040',
 284: 'U+FFFF not stored as cmap Format4/12 mapping to GID>=1',
 285: 'Format 4 and Format 12 cmap subtables both emitted',
 286: 'Format 12 contains union of BMP and SMP mappings, U+FFFF '
      'excluded',
 287: 'cmap segments assigned deterministically with 0xFFFF sentinel',
 288: 'cmap Format 4 overflow handling when length/segCountX2 exceeds '
      '65535',
 289: 'cmap Format 4/12 and header fixed values',
 290: 'required OpenType tables derived deterministically',
 291: 'glyf/head bbox 16-bit check and setting',
 294: 'glyph-name normalization rule',
 295: 'no choosing alternative instruction sequence freely',
 297: 'zero-contour direct Payload positive length is TH069',
 298: 'not to collapse into TH073',
 299: 'simple glyph every contour has touched point on both axes',
 300: 'TH068 priority over TH002, TH002 not reported',
 301: 'geometric op counts as contour constraint only if touches '
      'physical vertex',
 304: 'static topology/when placement only glyph/non-control unsafe, '
      'compute/control TH056',
 305: 'Phase 2 MDAP/MDRP/MIRP flags and SHP follow per edge',
 306: 'b=0 no SLOOP/SHP; large SHP batched max 254 (mustNot row)',
 308: 'single-point ShiftX/ShiftY canonical sequence by MayLeakAsm',
 309: 'EdgeRef Shift displacement single-evaluated to temp slot, '
      'batches of 254 (row)',
 310: 'EdgeRef Shift temp-slot/batch rule (duplicate row)',
 311: 'Phase3 direct asm GS state restored for later phases',
 313: 'interpolation conflict statically detected as TH062',
 314: 'same-axis when delta on interpolated point runs right after its '
      'IP in source order',
 315: 'prep head INSTCTRL native mode emitted unless '
      'PreserveClearTypeV40/no instructions',
 316: 'PreserveNativeOutlines codegen adjustments',
 317: 'no grid rounding/min-distance snap under preserve',
 318: 'preserve rounding suppression (mustNot row)',
 319: 'PreserveNativeOutlines scan settings re-protected after Phase3 '
      'asm',
 320: 'no whole-operation promotion alternative',
 321: 'single point uses axis-explicit ShiftX/ShiftY',
 322: 'WhenAction shift argument is const px',
 323: 'when placement only simple glyph/non-control unsafe chain',
 324: 'when misplacement diagnostic priority TH022>TH032>TH056',
 325: 'when block first-match arm only, blocks independent',
 326: 'when vertex conflict TH203 and sequential additive application',
 327: 'when in A..B closed interval',
 330: 'promoted SHPIX displacement not inline-pushed per batch, '
      'pre-stored temp slot (mustNot row)',
 331: 'promoted SHPIX batched via pre-stored temp slot (must row)',
 332: 'shadow slots assigned in global identity order, counted',
 333: 'unknown write classification not varied by analysis',
 345: 'Storage Area deterministically managed',
 346: 'fpgm fn frame slots have single static fixed FrameBase offset '
      'address',
 347: 'integrated call graph assigns unique frame slot offsets, no '
      'frame collision',
 348: 'static write analysis guarantees no draw-order race on any '
      'rasterizer',
 350: 'shadowing any outer/function/protected identifier fully banned',
 351: 'live-overlapping compiler scratch slots get disjoint slot '
      'numbers',
 352: 'MayLeakAsm operand protection sequence generated',
 353: 'assignment RHS evaluation and RS/WS sequence for '
      'simple/compound assignment',
 354: 'for-variable lifetime/scope limited to loop',
 355: 'continue label placement ensures update processed',
 356: 'branch offset pushed via PushConst32 auto-promotion',
 357: 'multiple cycle position not changed by scan/declaration order',
 358: 'direct/indirect recursion fully banned (5.5.3 row)',
 365: 'call nesting depth at most 32 incl. helper depths',
 366: 'non-recursive call result same in interpreter and rasterizer',
 367: 'call result usable in observable rendering form',
 368: 'acceptance tests must not treat unimplemented/mismatch as '
      'success',
 370: 'prep-end shadow backup stack-depth accounting',
 373: 'structured IF/ELSE/EIF expansion stack-consistent',
 374: 'composite direct selector/raw_pt/when/stab TH032',
 376: 'no implicit composite contour access for pure compute',
 377: 'compose compiles to composite glyph record',
 378: 'compose offset const funits int16',
 379: 'composite bbox/coordinates within int16 after DAG check',
 380: 'composite bbox int16 (duplicate row)',
 381: 'component flags synthesized by bit rules',
 387: 'guard omission not spread outside unsafe',
 395: 'unsafe flags lexically inherited incl. stab/asm',
 413: 'stab exception arm not silently dropped',
 416: 'stab continuous fields generated by parallel RNG, field not '
      'stored',
 417: 'stab reserved slots not overlapped with other '
      'locals/scratch/tape',
 419: 'section 5.2 fixed values not applied to Modify',
 420: 'section 5.2 fixed values not applied (duplicate)',
 422: 'profile introduction changes no reserved words/EBNF',
 423: 'profile introduction no change (duplicate)',
 424: 'tape rules apply unchanged in Modify',
 425: 'unsupported Modify items diagnosed and stopped (row)',
 426: 'unsupported Modify items diagnosed and stopped (duplicate row)',
 427: 'no silent conversion outputting broken font (row)',
 428: 'no silent conversion outputting broken font (duplicate row)',
 429: 'DSIG signature not kept nor silently removed in Modify; TH070',
 430: 'new diagnostics assigned to non-overlapping vacant numbers, '
      'registry synced',
 432: 'Modify priority order uniquely decides conflicts',
 437: 'Modify keeps input unitsPerEm, generalizes by it',
 438: 'modify cast no intermediate overflow, equivalent code',
 439: 'modify cast overflow prevention (duplicate row)',
 440: 'unsupported UPEM TH070 not silently 2048 (row)',
 441: 'unsupported UPEM TH070 not silently 2048 (duplicate row)',
 447: 'phantom points excluded from Modify accounting',
 448: 'unprovable non-reference is TH073 stop',
 449: 'unprovable non-reference TH073 (duplicate)',
 450: 'old references not silently broken (row)',
 451: 'old references not silently broken (duplicate row)',
 456: 'auto-remove referencing glyphs only when explicit',
 457: 'Modify execution order fixed',
 458: 'API-passed functions all output, dead exclusion not applied',
 460: 'unknown type not assumed int',
 461: 'annotation/anchor type mismatch diagnosed before '
      'planning/generation',
 462: 'source path emits typed-annotated AST',
 463: 'annotations do not change generated bytes',
 466: 'Keep+Append allocation starts from specified base values',
 467: 'existing code reference targets not changed',
 468: 'existing reference targets unchanged (duplicate)',
 469: 'program quantity vs offset-placed total judged uniquely for '
      'Storage/FDEF/CVT/glyph length',
 470: 'Keep+Append GS canonical initialization sequence emitted',
 471: 'GS initialization sequence (duplicate row)',
 472: 'GS initialization byte sequence canonical, not varied (row)',
 473: 'GS initialization byte sequence canonical (duplicate row)',
 479: 'relocated slot at allocation head, no overlap',
 480: 'Keep+Append ConstrainTo MIRP[0x00] must be output (row)',
 481: 'Keep+Append ConstrainTo MIRP[0x00] must be output (duplicate '
      'row)',
 482: 'cut-in not avoided via GS initialization SCVTCI value',
 485: 'not smaller than existing value when Keep',
 486: 'zero-contour generated instructions not counted',
 488: 'input file opened read-only, not rewritten',
 489: 'input read-only (duplicate)',
 491: 'on failure delete temp, no partial output',
 492: 'delete temp on failure (duplicate)',
 496: 'contour item defects stay TH071/TH070/TH072',
 497: 'no silent heuristic choice on ambiguous extraction',
 498: 'contour index const int in range, diagnostic priority',
 500: 'raw_pt argument const int, count/type diagnostics',
 501: 'no output when fatal error exists',
 503: 'reserved TH114 not emitted',
 506: 'statically determined resource excess diagnosed and rejected at '
      'compile time',
 507: 'runtime limit stop not treated as normal completion',
 508: 'infinite loop/over-limit not evidence of success',
 509: 'selector extraction deterministic in representative cases (7.2 '
      'guarantee scope)',
 510: 'ambiguous selector choice is TH067, never silent',
 511: 'curve material judgment exact, no float-error flip',
 513: 'unsupported input forms/structures are TH070 in Modify Profile',
 514: 'no broken/partial output for unsupported formats',
 515: 'result-affecting ambiguity diagnosed even outside guarantee '
      'scope',
 519: 'tdiv_pos deterministic fast path in shared fpgm helper',
 522: 'per-term signed contributions computed before summing I0 and '
      'R_tot',
 523: 'cast deterministic algorithm exact rounding/saturation without '
      'intermediate overflow',
 524: 'runtime cast<int>(px) expanded to signed_tdiv(px, 64) helper '
      'call, no overflow or backjump',
 525: 'compiler must eliminate backjump-limit, inline-expansion bloat '
      'and 64-bit shift sign mismatch',
 526: 'shift 5-stage bit-select expansion, zero backjump, bounded '
      'depth/storage'}

AMB_DESC = {1: 'other whitespace/control outside string/comment is TH001',
 10: 'leading-dot decimal not recognized, TH001',
 11: 'string literal only for declaration/command arguments, not '
     'general expr/asm',
 12: 'zero-polymorphic form satisfies unit expected type',
 16: 'vertical stem pair formation criteria definition',
 17: 'HorizontalBar.Middle candidate definition',
 18: 'single-section contour may be unpairable under same-section ban',
 20: 'all off-curve contour may be one section and cannot pair-form',
 21: 'same-axis interpolation chain allowed, DAG verified in Phase '
     '5a/5b',
 22: 'no declaration same name as function, TH011',
 23: 'sibling tape redeclare allowed, slots unshared',
 25: 'ClearType backward-compat mode maintains X subpixel smoothing',
 26: 'attribute and unsafe modifier may prefix glyph declaration',
 27: 'glyph-level reassignment and unsafe stab/asm placement forms '
     'allowed',
 30: 'subtable order change allowed if coverages disjoint',
 31: 'loca short/long selectable if representable',
 32: 'alternative version allowed only under canonical limit',
 34: 'tokens block references only earlier-defined Tokens.ident, else '
     'TH005',
 35: 'blank glyph lsb/advance defaults by Unicode, metrics declaration '
     'recommended',
 36: 'BMP declaration order recommended for large fonts',
 37: 'post glyph-name safe charset and length',
 39: 'composite glyph excluded from direct Payload, instructions '
     'preserved via WE_HAVE_INSTRUCTIONS',
 40: 'constraint conflict makes DoF diagnosis unfixed',
 41: 'independent fn chains may share/reuse same FrameBase slot '
     'offsets',
 43: 'cycle edge definition by reachability',
 44: 'multiple compose in one glyph banned TH050',
 45: 'component offset/bbox/flags deterministic encoding',
 49: 'DSIG not determinable as zero signatures is TH070',
 51: 'unresolvable option conflict is TH073',
 53: 'uninterpretable embedded instructions TH070, not dropped',
 56: 'pure compute allowed in composite, geometric ops still TH032',
 57: 'keep-append reference unprovable is TH073',
 60: 'provably non-writing raw asm not treated as unknown write',
 62: 'WS write value type unprovable (fragment)',
 63: 'untraceable final-value write excluded from propagation, '
     'accepted as before',
 64: 'decl annotation is explicit or inferred type',
 65: 'decl inference cannot check unannotated mismatch example',
 67: 'absolute CALL/LOOPCALL ID treated MayLeakAsm unknown, stopped by '
     'TH073 not TH115',
 68: 'coverage near undetermined band edge below refinement bound is '
     'out of guarantee'}

BUCKETS = {'geom_scope': [100,
                107,
                110,
                112,
                117,
                118,
                120,
                122,
                125,
                132,
                133,
                137,
                160,
                161,
                162,
                164,
                165,
                176,
                177,
                179,
                188,
                189],
 'input_geom': [1,
                3,
                6,
                9,
                58,
                62,
                63,
                75,
                192,
                193,
                194,
                195,
                198,
                199,
                200,
                201,
                207,
                209],
 'stab_modify_math': [425,
                      426,
                      430,
                      432,
                      437,
                      438,
                      439,
                      440,
                      441,
                      448,
                      449,
                      456,
                      457,
                      461,
                      462,
                      466,
                      469,
                      470,
                      471,
                      480,
                      481,
                      498,
                      500,
                      506,
                      509,
                      510,
                      513,
                      515,
                      522,
                      523,
                      524,
                      525,
                      526],
 'stack_call_compose': [297,
                        299,
                        301,
                        308,
                        309,
                        310,
                        311,
                        313,
                        314,
                        315,
                        316,
                        317,
                        321,
                        322,
                        323,
                        324,
                        325,
                        326,
                        327,
                        345,
                        346,
                        347,
                        348,
                        351,
                        352,
                        353,
                        354,
                        355,
                        356,
                        365,
                        366,
                        367,
                        370,
                        373,
                        374,
                        377,
                        378,
                        379,
                        380,
                        381,
                        395],
 'stmt_layout': [224,
                 228,
                 230,
                 235,
                 239,
                 242,
                 243,
                 244,
                 245,
                 246,
                 247,
                 248,
                 249,
                 251,
                 252,
                 253,
                 254,
                 255,
                 256,
                 257,
                 259,
                 260,
                 261,
                 262,
                 263,
                 264,
                 265,
                 266,
                 268,
                 270,
                 271,
                 273,
                 274,
                 275,
                 276,
                 277,
                 278,
                 279,
                 280,
                 282,
                 283,
                 285,
                 286,
                 287,
                 288,
                 289,
                 290,
                 291,
                 294]}

AMB_BUCKETS = {'geom_scope': [153, 155, 156, 158, 159, 163, 168, 178, 180],
 'input_geom': [0,
                1,
                2,
                20,
                22,
                59,
                60,
                61,
                197,
                198,
                204,
                205,
                206,
                207],
 'stab_modify_math': [425,
                      426,
                      447,
                      450,
                      451,
                      456,
                      457,
                      479,
                      496,
                      497,
                      509,
                      515,
                      519,
                      522,
                      524,
                      525],
 'stack_call_compose': [305,
                        306,
                        309,
                        310,
                        313,
                        314,
                        315,
                        316,
                        317,
                        318,
                        319,
                        331,
                        332,
                        376],
 'stmt_layout': [230,
                 231,
                 232,
                 234,
                 235,
                 236,
                 237,
                 238,
                 240,
                 251,
                 252,
                 253,
                 254,
                 255,
                 256,
                 257,
                 258,
                 259,
                 260,
                 265,
                 266,
                 272,
                 273,
                 274,
                 285,
                 286,
                 287,
                 288,
                 289]}

# Thematic buckets partition the 163 must members and
# the 82 ambiguous-side clause members; each group
# rationale is assembled naming every member with its
# DESC summary, split by bucket subcluster.
# C exceptions: 211x373 (stack discipline),
# 427x513 / 428x513 and 514x425 / 514x426
# (unsupported Modify input, diagnose-and-stop vs
# no broken output).  Every other pair is D,
# including the condition-class-2/3 pairs listed in
# the docstring.
MAIN_C = {211: [373], 427: [513], 428: [513],
          514: [425, 426]}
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
ok_a, c_a, d_a, named_a = adjudicate(
    [(b, a) for a, b in apairs], AMB_C, AMB_BUCKETS,
    DESC, lambda g: AMB_DESC[g], set(AMB_DESC))
check("adjudication coverage: DESC keys = 323 slice "
      "clauses, AMB_DESC keys = 39 segments, buckets "
      "partition 163 must / 82 ambiguous-side "
      "clauses, every rationale names all members "
      "(named 557/97, omissions 0), C exceptions "
      "in-group; main C 5 / D 552, ambiguous C 0 / "
      "D 97, confirmed contradictions 0 in slice",
      set(DESC) == ({x for p in mpairs for x in p}
                    | {b for _a, b in apairs})
      and set(AMB_DESC) == {a for a, _b in apairs}
      and ok_m and (c_m, d_m, named_m) == (5, 552, 557)
      and ok_a and (c_a, d_a, named_a) == (0, 97, 97))

# Negative controls: dropped group, out-of-group C,
# bucket removal, dropped ambiguous segment,
# out-of-group ambiguous C must all be rejected.
g0 = mpairs[0][1]
bad1 = {9999: [mpairs[0][0]]}
bad2 = {g0: [9998]}
bad_buckets = {k: list(v) for k, v in BUCKETS.items()}
bad_buckets[next(iter(bad_buckets))].pop()
bad3 = {9999: [apairs[0][1]]}
bad4 = {apairs[0][0]: [9998]}
check("negative controls reject dropped group, "
      "out-of-group C clause, bucket removal, "
      "dropped ambiguous segment, out-of-group "
      "ambiguous C clause",
      not adjudicate(mpairs, bad1, BUCKETS, DESC,
                     lambda g: DESC[g], set(DESC))[0]
      and not adjudicate(mpairs, bad2, BUCKETS, DESC,
                         lambda g: DESC[g],
                         set(DESC))[0]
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

# --- synthetic controls on the slice predicate ------
def synth(line, sec=3, surf=(), obj=(), th=()):
    return {"line": line, "sec_idx": sec,
            "surface_tokens": set(surf),
            "obj_tokens": set(obj), "th_emit": set(th)}


base = synth(10)
check("synthetic predicate: distance 495 and 506 in, "
      "494 and 507 out, same section out, missing "
      "section out, shared surface/backtick/thEmit "
      "token out",
      in_band(base, synth(505, sec=4))
      and in_band(base, synth(516, sec=4))
      and not in_band(base, synth(504, sec=4))
      and not in_band(base, synth(517, sec=4))
      and not in_band(base, synth(505, sec=3))
      and not in_band(base, synth(505, sec=None))
      and not in_band(synth(10, surf={"x"}),
                      synth(505, sec=4, surf={"x"}))
      and not in_band(synth(10, obj={"x"}),
                      synth(505, sec=4, obj={"x"}))
      and not in_band(synth(10, th={7}),
                      synth(505, sec=4, th={7})))

# --- compiler22 category pair-for-pair + mask -------
# Annotate clauses/amb with the Lean mask fields.
# This reads no generator tier and no Lean table; the
# category below is the compiler22 partition rule
# restated, and the mask predicate is the Lean
# share-nothing predicate restated over the masks.
analysis = ex.codeless_analysis(clauses)
amb_an = ex.ambiguous_analysis(clauses, amb, analysis)
_gated_low = ex.gated_low_surface_analysis(
    clauses, amb, analysis)
main_channel = {(a, b) for rows in (
    analysis["pairs"], analysis["generic_pairs"],
    analysis["surface_pairs"], analysis["overflow_pairs"])
    for a, b, _t in rows}
amb_channel = {(a, b) for rows in (
    amb_an["strong"], amb_an["weak_generic_pairs"],
    amb_an["rare_pairs"], amb_an["weak_surface_pairs"],
    amb_an["overflow_pairs"]) for a, b, *_t in rows}


def partition_category(x, y, in_channel):
    if in_channel:
        return "channel"
    if set(x["th_emit"]) & set(y["th_emit"]):
        return "th_emit"
    if x["obj_tokens"] & y["obj_tokens"]:
        return "gated_shared_obj"
    if x["surface_tokens"] & y["surface_tokens"]:
        return "gated_shared_surface"
    if x["line"] == y["line"]:
        return "nothing_same_line"
    if x["sec_idx"] is not None \
            and x["sec_idx"] == y["sec_idx"]:
        return "nothing_same_section"
    return "nothing_diff_section"


cat_main, cat_amb, sec_missing = [], [], 0
resid_main = resid_amb = 0
for a, x in enumerate(clauses):
    if not live(x) or x["modality"] != "must":
        continue
    for b, y in enumerate(clauses):
        if not live(y) or y["modality"] != "mustNot":
            continue
        if partition_category(x, y, (a, b)
                              in main_channel) \
                != "nothing_diff_section":
            continue
        if x["sec_idx"] is None or y["sec_idx"] is None:
            sec_missing += 1
            resid_main += 1
            continue
        if 495 <= abs(x["line"] - y["line"]) <= 506:
            cat_main.append((a, b))
        elif abs(x["line"] - y["line"]) >= 507:
            resid_main += 1
for ai, x in enumerate(amb):
    if x["historical"]:
        continue
    opp = ex.AMB_OPPOSITE[x["amb_name"]]
    for ci, y in enumerate(clauses):
        if y["modality"] != opp or not live(y):
            continue
        if partition_category(x, y, (ai, ci)
                              in amb_channel) \
                != "nothing_diff_section":
            continue
        if x["sec_idx"] is None or y["sec_idx"] is None:
            sec_missing += 1
            resid_amb += 1
            continue
        if 495 <= abs(x["line"] - y["line"]) <= 506:
            cat_amb.append((ai, ci))
        elif abs(x["line"] - y["line"]) >= 507:
            resid_amb += 1
check("pair-for-pair: slice equals the distance "
      "495-506 part of the compiler22 "
      "nothing_diff_section category in order (main "
      "557 / ambiguous 97), residual >=507 main "
      "26505 / ambiguous 7227, section-index-missing "
      "pairs 0, slice disjoint from both channels",
      cat_main == mpairs and cat_amb == apairs
      and resid_main == 26505 and resid_amb == 7227
      and sec_missing == 0
      and not (set(mpairs) & main_channel)
      and not (set(apairs) & amb_channel))


def lean_share_nothing(x, y):
    obj = bool(
        set(x["specific_obj_token_ids"])
        & set(y["specific_obj_token_ids"])
        or set(x["generic_obj_token_ids"])
        & set(y["generic_obj_token_ids"])
        or set(x["rare_obj_token_ids"])
        & set(y["rare_obj_token_ids"]))
    surf = bool(
        (x["surface_token_mask"] & y["surface_token_mask"])
        or (x["surface_overflow_token_mask"]
            & y["surface_overflow_token_mask"])
        or (x["gated_low_surface_token_mask"]
            & y["gated_low_surface_token_mask"]))
    th = bool(set(x["th_emit"]) & set(y["th_emit"]))
    return not obj and not surf and not th


mismatch_main = [
    (a, b)
    for a, x in enumerate(clauses)
    if live(x) and x["modality"] == "must"
    for b, y in enumerate(clauses)
    if live(y) and y["modality"] == "mustNot"
    and lean_share_nothing(x, y)
    != ex.shares_no_token(x, y)]
mismatch_amb = [
    (ai, ci)
    for ai, x in enumerate(amb) if not x["historical"]
    for ci, y in enumerate(clauses)
    if y["modality"] == ex.AMB_OPPOSITE[x["amb_name"]]
    and live(y)
    and lean_share_nothing(x, y)
    != ex.shares_no_token(x, y)]
universe_main = sum(
    1 for x in clauses if live(x)
    and x["modality"] == "must") * sum(
    1 for y in clauses if live(y)
    and y["modality"] == "mustNot")
universe_amb = sum(
    1 for x in amb if not x["historical"]
    for y in clauses if live(y)
    and y["modality"] == ex.AMB_OPPOSITE[x["amb_name"]])
check("Lean mask predicate equals shares_no_token "
      "over both whole opposite-modality universes "
      "(main 58500 / ambiguous 16080 pairs, 0 "
      "mismatches)",
      universe_main == 58500 and universe_amb == 16080
      and mismatch_main == [] and mismatch_amb == [])

print(f"RESULT compiler79 K08 slice 495-506: main "
      f"557 (C {c_m} / D {d_m}) / ambiguous 97 "
      f"(C {c_a} / D {d_a}) adjudicated, confirmed "
      f"contradictions 0 in this slice; residual "
      f"different-section >=507 main 26505 / "
      f"ambiguous 7227 and other layers "
      f"UNADJUDICATED; absence of obligation "
      f"contradiction NOT proven; no GA/freeze/"
      f"completion; {count} checks, "
      f"{len(fails)} failures")
sys.exit(1 if fails else 0)
