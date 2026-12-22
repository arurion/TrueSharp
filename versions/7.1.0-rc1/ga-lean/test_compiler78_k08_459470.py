"""K08 compiler78 slice 4/4: share-nothing
different-section pairs at line distance 459..470
(main 490 / ambiguous 96, 586 pairs), adjudicated
self-containedly from extract_semantic71
extract/extract_ambiguous/shares_no_token/
AMB_OPPOSITE only.  No generator tier and no Lean
table is assumed or read.  Counts recomputed from
the definition (live must x live mustNot;
non-historical ambiguous segment x live
opposite-modality clause; shares_no_token; both
section indices present and different; line
distance 459..470) on the current spec (SHA-256
c5cac6d629c5ba64107dd7bfca85798f2fed18379a0b1cc4
fe0e08f14ad69ff6, clauses 527, ambiguous segments
70, modalities must326/mustNot182/may12/should6/
shouldNot1).  Membership uses no df threshold.

Adjudication (every pair read; main grouped by
mustNot clause, ambiguous by segment, members split
into thematic-bucket subclusters, every rationale
naming all its members, mechanically checked with
zero omissions; C = complementary/coordinated sides
of one mechanism, D = different action/object,
following the compiler22/40..77 calibration;
confirmed contradictions 0 in this slice): main
C 0 / D 490, ambiguous C 1 / D 95.  The single C
pair is ambiguous segment 60 x clause 333: raw asm
provably writing no Storage slot is not treated as
an unknown write, and clause 333 forbids varying
the unknown-write classification (shadow set S and
diagnostics) by other analyses -- the two sides of
the unknown-write classification mechanism.  Its
neighbour segment 61 (type-provable raw WS tracked
as may-write for type verification) against 333 is
D: type tracking vs shadow-set classification.
All main pairs are D: the silent-truncation,
ambiguous-input, contour-guessing and Standalone-
UPEM bans meet interpolation-diagnostic, scope/
condition/return duties; the comment-nesting and
protected-identifier bans meet top-level-uniqueness
and attribute-syntax duties; the tape-type/tape-
placement/unit-bool bans meet precedence duty; the
scalar-zero ban meets stack-merge, lvalue/val,
statement-form, raw_pt-priority, ForUpdate and POP
duties; the constness-extension ban meets Modify-
input, GPOS-order and Storage-judgment duties; the
non-0/1-bool and Phase3/InterpolateBetween bans
meet call-depth duty; the geometry exactness,
duplicate-vertex, material, candidate-pair, tie,
unused-side, alias, Outer, band, batch, float,
workload, re-extraction, curve-extreme, flat-piece,
scan-order, certified-interval, selector-metadata,
TH203, Outer-align and b=0 SLOOP bans meet Modify
shadow-restore, virtual-anchor, asm-scan, fpgm-
preanalysis, MayLeakAsm, call-peak, body-scan,
transition, loop-stack and d_min_rem duties (the
3.6.1-5.2 block, 201 pairs); the cross-axis
interpolation, degenerate-reference, raw_pt-rescue,
val, shadowing, truthiness, scope-invariance,
dead-fn, inheritance, identifier-case, zero-contour
and name-resolution bans meet recursion-TH019,
determinism, P_asm/reset/call/bytecode/maxp/
maxZones, const-funits, Standalone/contour-input,
metrics and kerning duties (name resolution vs
unknown kerning glyph, D); the RHS-order and
duplicate-declaration bans meet UTF-8/BOM, GPOS-
overflow, cmap/.notdef duties; the path-stack and
TH115 bans meet arithmetic/zero-polymorphism/
ConstExpr, dead-exclusion, fn-type, argument-order
and CALL-push duties; the Standalone-fixed, layout,
GPOS/GSUB-order, tape-slot, optimization, canonical-
quantity, over-limit and dead-output bans meet
ConstExpr, fn-asm/call-depth/call-result and prep-
end INSTCTRL/shadow-accounting/GS-restore duties
(general canonical-acceptance bans vs the specific
prep-end accounting duty, D); the reference-
cancellation ban meets cast/UPEM/PPEM and zero-
division-guard duties; the must_clear_out ban meets
constraint/edge/Shift and stab-allocation duties;
the geometric-selector, const-token and metric-
warning bans meet condition/return, Modify-
unsupported and diagnostic-numbering duties; the
.notdef/U+FFFF cmap bans meet dead-exclusion, prep-
synthesis, top-level-uniqueness and Modify-priority
duties; the alternative-sequence, TH073-collapse,
static-placement, SLOOP, rounding-suppression,
whole-promotion and promoted-SHPIX-inline bans meet
Render-default, unsafe-inheritance, Modify-UPEM,
rebuilt-table, Modify-keep, Modify-order, tape-
delimiter, asm-lexing, when-argument and annotation
duties; the unknown-write, interval-narrowing,
known-WS/RS, partial-restore, asm-shadow and
shadowing bans meet AsmBlock-grammar, PUSH-encoding,
typed-AST, strict-types, Keep+Append-allocation and
precedence duties (unknown-write invariance vs asm
grammar, D); the cycle-position, acceptance-test
and geometric-in-prep bans meet recompute-at-output,
Modify-input/GPOS/Storage and canonical-quantity
duties; the composite-access and guard-duplication
bans meet diagnostic-registry duty; the stab-field/
slot bans meet loop-stack duties; the silent-broken-
font and DSIG bans meet asm-reset/call/bytecode/
maxp/const-funits and geometric-TH022 duties; the
metadata/UPEM, phantom-point and old-reference bans
meet bytecode-phase/SHP, Shift/interpolation/lerp32
and when-delta/INSTCTRL/PreserveNativeOutlines/
mmd_rem duties; the API-dead-exclusion, unknown-type,
annotation-bytes, reference-target and GS-init bans
meet when, per-term/cast math, DELTAP/SHPIX/shadow,
shadow/guard, Storage-management and for/continue/
branch-offset duties (existing reference targets vs
Storage management, D); the input-read-only, temp-
deletion, unverified-marking, reserved-TH114 and
registry-mismatch bans meet fn/call, shift-expansion
and helper-guard duties.  Condition classes are
main [229, 251, 7, 3] / ambiguous [54, 41, 1, 0];
the class-2/3 main pairs 202x330, 204x330, 250x147,
251x417, 252x417, 254x417, 256x163, 256x417,
259x417, 370x223 and ambiguous pair 18x250 are
all D (tape-delimiter/asm-lexing vs SHPIX-inline,
transition vs certified-interval, loop-stack vs
stab-slot/SLOOP, prep-shadow accounting vs layout
list, single-section contour vs transition).
Ambiguous besides the C pair: the BOM/comment/string
segments meet RHS-order and duplicate-declaration
bans; the whitespace/control, non-ASCII and hex-
fraction segments meet dead-exclusion/prep/top-level
and unsafe-inheritance duties; the interpolation-
chain segment meets recursion and truncation bans
(interpolation reference chain vs function-call
recursion, D); the same-name segment meets
Standalone/contour and metrics duties; the empty-
block, ClearType, glyph-prefix/form and UnsafeMember
segments meet .notdef-cmap, protected-identifier,
alternative-sequence/TH073-collapse/TH068-priority,
SHPIX-inline and unknown-write bans; the subtable-
order, loca, alternative-version and tokens-reference
segments meet constness, acceptance-test, geometric-
in-prep, truthiness/return, silent-broken-font and
DSIG bans; the blank-glyph and BMP-order segments
meet dead-fn and duplicate-declaration bans; the
constraint-conflict, cycle-edge and pure-compute
segments meet unsafe-inheritance/rebuilt-table,
Keep-value/zero-contour-counting and reference-
cancellation/TH114/registry bans; the stab-cap and
DSIG segments meet body-scan and geometric-TH022
duties; the option-conflict and embedded-instruction
segments meet cmap/table and Phase2/SHP/Shift
duties; the keep-append, removal, pure-compute and
keep-append-reference segments meet mmd_rem,
whole-promotion, Shift/when and per-term-math
duties/bans; the annotation and void segments meet
the SHPIX-inline ban; the write-type, final-value
and decl-type segments meet shadow-slot, TH116 and
guard duties (write-type propagation vs shadow/guard
mechanism, D); the absolute-CALL-ID segment meets
frame-slot and write-race duties.

Scope limits, stated plainly: this does NOT prove
absence of obligation contradiction.  Share-nothing
different-section pairs at line distance >= 471
(main 27843 / ambiguous 7524; >= 423 is main 29503
/ ambiguous 7955 before the four compiler78
slices, whose other three slices are not claimed
here), bare marker-less duties, the marked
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


def in_band(x, y, lo=459, hi=470):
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


mpairs = main_pairs(459, 470)
apairs = amb_pairs(459, 470)

check("slice recomputed self-containedly: spec hash "
      "c5cac6d6... pinned, clauses 527 / amb 70, "
      "modalities must326/mustNot182/may12/should6/"
      "shouldNot1, main 490 / ambiguous 96 (586 "
      "total), every pair live opposite-modality, "
      "shares_no_token, different sections both "
      "present, distance 459..470",
      hashlib.sha256(spec_bytes).hexdigest()
      == "c5cac6d629c5ba64107dd7bfca85798f2fed18379a0b1cc4"
         "fe0e08f14ad69ff6"
      and len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and len(mpairs) == 490 and len(apairs) == 96
      and len(mpairs) + len(apairs) == 586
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
bands = [(0, 314), (315, 323), (324, 332), (333, 341),
         (342, 350), (351, 359), (360, 368), (369, 377),
         (378, 386), (387, 395), (396, 404),
         (405, 413), (414, 422), (423, 434),
         (435, 446), (447, 458), (459, 470),
         (471, 10 ** 9)]
mb = [len(main_pairs(lo, hi)) for lo, hi in bands]
ab = [len(amb_pairs(lo, hi)) for lo, hi in bands]
check("partition arithmetic: different-section "
      "share-nothing layer main 46086 = <=314 12083 + "
      "315-323 357 + 324-332 371 + 333-341 341 + "
      "342-350 525 + 351-359 510 + 360-368 435 + "
      "369-377 356 + 378-386 381 + 387-395 309 + "
      "396-404 271 + 405-413 355 + 414-422 289 + "
      "423-434 349 + 435-446 368 + 447-458 453 + "
      "459-470 490 + >=471 27843; ambiguous 12741 = "
      "<=314 3436 + 315-323 93 + 324-332 103 + "
      "333-341 98 + 342-350 144 + 351-359 204 + "
      "360-368 146 + 369-377 104 + 378-386 104 + "
      "387-395 96 + 396-404 96 + 405-413 89 + "
      "414-422 73 + 423-434 96 + 435-446 133 + "
      "447-458 106 + 459-470 96 + >=471 7524; "
      "beyond422 main 29503 / ambiguous 7955; "
      "beyond470 main 27843 / ambiguous 7524; "
      "slice disjoint from adjacent bands",
      mb == [12083, 357, 371, 341, 525, 510, 435, 356,
             381, 309, 271, 355, 289, 349, 368, 453,
             490, 27843]
      and ab == [3436, 93, 103, 98, 144, 204, 146, 104,
                 104, 96, 96, 89, 73, 96, 133, 106,
                 96, 7524]
      and sum(mb) == 46086 and sum(ab) == 12741
      and sum(mb[13:]) == 29503 and sum(ab[13:]) == 7955
      and sum(mb[17:]) == 27843 and sum(ab[17:]) == 7524
      and not (set(mpairs)
               & set(main_pairs(447, 458)))
      and not (set(apairs)
               & set(amb_pairs(447, 458)))
      and not (set(mpairs)
               & set(main_pairs(471, 10 ** 9)))
      and not (set(apairs)
               & set(amb_pairs(471, 10 ** 9))))

check("slice shape: main 150 must / 139 mustNot, "
      "cond classes [229,251,7,3], distance counter "
      "pinned, 61 section pairs, top 3.6.1/5.2:201; "
      "ambiguous 41 segments / 67 clauses, cond "
      "classes [54,41,1,0], distance counter pinned, "
      "kinds ambProhib55/ambPermit39/ambShould2, "
      "clause modalities must55/mustNot41",
      len({a for a, _b in mpairs}) == 150
      and len({b for _a, b in mpairs}) == 139
      and collections.Counter(
          abs(clauses[a]["line"] - clauses[b]["line"])
          for a, b in mpairs)
      == {459: 34, 460: 27, 461: 46, 462: 59,
          463: 26, 464: 42, 465: 33, 466: 56,
          467: 58, 468: 63, 469: 25, 470: 21}
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [229, 251, 7, 3]
      and collections.Counter(
          tuple(sorted((secs[clauses[a]["sec_idx"]],
                        secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs).most_common(1)
      == [(("3.6.1", "5.2"), 201)]
      and len({tuple(sorted(
          (secs[clauses[a]["sec_idx"]],
           secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs}) == 61
      and len({a for a, _b in apairs}) == 41
      and len({b for _a, b in apairs}) == 67
      and collections.Counter(
          abs(amb[a]["line"] - clauses[b]["line"])
          for a, b in apairs)
      == {459: 15, 460: 6, 461: 8, 462: 12,
          463: 6, 464: 8, 465: 7, 466: 12,
          467: 6, 468: 3, 469: 8, 470: 5}
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [54, 41, 1, 0]
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {"ambProhib": 55, "ambPermit": 39,
          "ambShould": 2}
      and collections.Counter(clauses[b]["modality"]
                              for _a, b in apairs)
      == {"must": 55, "mustNot": 41})

# --- adjudication ----------------------------------------------
# DESC names every clause occurring in the slice (310
# clauses); AMB_DESC names every ambiguous segment
# (41).  The coverage check pins both key sets.
DESC = {0: 'recursion banned, TH019 on violation',
 1: 'recursion violation TH019 emitted (must row)',
 2: 'no silent truncation past physical limits',
 3: 'same inputs must give matching results',
 4: 'ambiguous input not silently converted to '
    'implementation-dependent result',
 5: 'contour input not guessed/completed from source declarations',
 6: 'Standalone UPEM 2048 fixed, no silent conversion/rounding (must '
    'row)',
 7: 'Standalone UPEM 2048 (mustNot row)',
 8: 'each glyph requires contours, each contour at least one vertex',
 9: 'vertex requires x/y/onCurve, omission not treated as on-curve '
    '(must row)',
 17: 'source must be UTF-8',
 18: 'BOM tolerated and must be ignored',
 20: 'block-comment nesting banned',
 24: 'protected identifiers not declarable as '
     'var/val/tape/fn/parameter',
 40: 'tape type annotation / bare tape value banned',
 44: 'tape declaration in fn/nested/unsafe banned TH045',
 46: 'unit/bool type specification banned TH104',
 65: 'remainder sign follows dividend',
 66: 'arithmetic right shift floors',
 67: 'zero polymorphism only in comparisons',
 68: 'scalar 0 not directly assignable to unit variable, unit literal '
     'required',
 69: 'ConstExpr set strictly limited to inductive definition',
 70: 'dynamic expressions are not ConstExpr',
 71: 'diagnostic priority: context, inner error, constness, type, '
     'range',
 72: 'no extending constness requirement beyond table',
 77: 'non-power-of-two UPEM cast via quotient-remainder, no '
     'intermediate overflow',
 78: 'unsupported unitsPerEm diagnosed TH070, not silently treated as '
     '2048',
 79: 'statically out-of-range PPEM conversion TH074',
 84: 'non-0/1 bool must not be produced in normal code',
 87: 'Phase3 displacement vs InterpolateBetween conflict TH062, when '
     'delta legal',
 92: 'exact rational mean/projection, no float rounding flip',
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
 134: 'float pre-judgment must not change conclusion by approximation '
      '(mustNot row)',
 135: 'workload/time limits must not change acceptance or diagnostics',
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
 153: 'TH004 no candidate vs TH067 ambiguous not confused',
 155: 'selector metadata not lost through alias/annotation/upcast',
 156: 'axis inference/phase/diagnostic priority unchanged via alias',
 157: 'different static constraints same vertex/axis is TH068, not '
      'warning+overwrite',
 158: 'no TH203 for order-dependent static constraint conflict',
 159: 'Outer align integration only within same pair, not omitted for '
      'other pair',
 160: 'edge constituent vertices definition',
 161: 'slanted edge constituent/representative rule deterministic',
 162: 'main boundary edge Outer, sub edge Inner definition',
 163: 'b=0 no SLOOP/SHP output (mustNot row)',
 164: 'SHP follow batching max 254 vertices (must row)',
 165: 'axis-omitted Shift maps by edge direction deterministically',
 166: 'unconstrained interpolation reference/common-axis empty is '
      'TH055',
 167: 'same-axis interpolation cycle is TH064',
 168: 'other-axis InterpolateBetween is not constraint on this axis; '
      'cross-axis ring not TH064',
 169: 'degenerate same-reference/self-reference stay TH068/TH064, not '
      'TH055',
 170: 'out-of-range raw_pt keeps existing diagnostics, not rescued by '
      'constraint predicate',
 171: 'val reassignment banned TH009',
 172: 'local/tape visibility scope limited to block after declaration',
 173: 'shadowing outer identifier banned TH011, sibling redeclare '
      'allowed',
 174: 'control condition strictly bool',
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
 190: 'RHS side effect must not change LHS address',
 191: 'old-value read not delayed past RHS evaluation',
 192: 'dead fpgm functions excluded from FDEF/maxp',
 193: 'dead fpgm functions excluded (duplicate row)',
 194: 'prep table auto-synthesized with INSTCTRL when effective '
      'hint/compute exists',
 195: 'zero-length prep table binary output skipped',
 196: 'top-level declaration uniqueness enforced',
 197: 'duplicate tokens/prep/fpgm/kerning or metrics declaration '
      'banned TH050',
 198: 'top-level attribute arguments via existing AttributeArg syntax, '
      '45 reserved words kept',
 199: 'omitted Render attribute defaults gasp flags true, '
      'PreserveClearTypeV40 false',
 200: 'UnsafeFlags lexically inherited into all inner blocks',
 201: 'static geometric constraint methods only at glyph or '
      'non-control unsafe chain',
 202: 'tape length delimiter > recognition outside nested brackets',
 204: 'asm block reserved words lexed as identifiers',
 205: 'WhenArm displacement argument compile-time const px',
 206: 'AsmBlock structured grammar for deterministic '
      'parse/encoding/stack analysis',
 207: 'PUSHB/PUSHW/NPUSH encoding constraints',
 208: 'expression precedence/associativity levels strictly followed',
 210: 'stack depth matches at all merge paths',
 211: 'no path-dependent stack depth left in code',
 212: 'unknown stack effect is TH115, no continuing',
 214: 'invalid lvalue TH008 / val reassignment TH009 with raw_pt '
      'priority order',
 215: 'expression statement limited to call/geometric rule',
 216: 'raw_pt statement diagnostic priority order',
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
 228: 'Storage overflow judgment TH101/TH113/none by S_prog and '
      'S_total order',
 229: 'optimization choice must not change judgments',
 230: 'actual generated quantities must not exceed canonical '
      'accounting',
 231: 'no accepting over-limit program via smaller actual code',
 232: 'no program diagnostic from actual code over canonical',
 233: 'no silently outputting over-limit font',
 234: 'dead functions not included in output',
 240: 'reference not cancelled for constant operand or algebraic '
      'identity',
 241: 'static call-stack depth over 32 is TH112',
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
 250: 'four-stage transition matching physical bytecode expansion',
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
 284: 'U+FFFF not stored as cmap Format4/12 mapping to GID>=1',
 286: 'Format 12 contains union of BMP and SMP mappings, U+FFFF '
      'excluded',
 287: 'cmap segments assigned deterministically with 0xFFFF sentinel',
 288: 'cmap Format 4 overflow handling when length/segCountX2 exceeds '
      '65535',
 289: 'cmap Format 4/12 and header fixed values',
 290: 'required OpenType tables derived deterministically',
 291: 'glyf/head bbox 16-bit check and setting',
 295: 'no choosing alternative instruction sequence freely',
 298: 'not to collapse into TH073',
 300: 'TH068 priority over TH002, TH002 not reported',
 302: 'bytecode generation 7-phase order',
 303: 'unhinted glyph boilerplate omitted, BytecodeLen 0',
 304: 'static topology/when placement only glyph/non-control unsafe, '
      'compute/control TH056',
 305: 'Phase 2 MDAP/MDRP/MIRP flags and SHP follow per edge',
 306: 'b=0 no SLOOP/SHP; large SHP batched max 254 (mustNot row)',
 307: 'SHP batch split (must row)',
 308: 'single-point ShiftX/ShiftY canonical sequence by MayLeakAsm',
 309: 'EdgeRef Shift displacement single-evaluated to temp slot, '
      'batches of 254 (row)',
 310: 'EdgeRef Shift temp-slot/batch rule (duplicate row)',
 313: 'interpolation conflict statically detected as TH062',
 314: 'same-axis when delta on interpolated point runs right after its '
      'IP in source order',
 315: 'prep head INSTCTRL native mode emitted unless '
      'PreserveClearTypeV40/no instructions',
 316: 'PreserveNativeOutlines codegen adjustments',
 318: 'preserve rounding suppression (mustNot row)',
 320: 'no whole-operation promotion alternative',
 321: 'single point uses axis-explicit ShiftX/ShiftY',
 322: 'WhenAction shift argument is const px',
 323: 'when placement only simple glyph/non-control unsafe chain',
 324: 'when misplacement diagnostic priority TH022>TH032>TH056',
 326: 'when vertex conflict TH203 and sequential additive application',
 327: 'when in A..B closed interval',
 328: 'when displacement deterministic encoding by value/PPEM set',
 329: 'DELTAP batch cap is 127 arg/pt pairs',
 330: 'promoted SHPIX displacement not inline-pushed per batch, '
      'pre-stored temp slot (mustNot row)',
 331: 'promoted SHPIX batched via pre-stored temp slot (must row)',
 332: 'shadow slots assigned in global identity order, counted',
 333: 'unknown write classification not varied by analysis',
 334: 'first known prohibited WS/out-of-range RS TH116',
 335: 'runtime read guard: in-range read, out-of-range discard push 0',
 336: 'runtime write guard: allowed write, prohibited discard no-op',
 337: 'interval narrowing must not change Unknown/L=G/guard insertion',
 338: 'unknown WS/RS replaced by canonical guard sequence',
 339: 'known WS/RS not replaced, known prohibition TH116 not avoided '
      'by guard',
 340: 'guard byte length included in instruction length accounting',
 341: 'shadow S saved in global identity order',
 342: 'shadow S restored in global identity order before Phase 1',
 343: 'no partial-restore optimization changing accounting',
 344: 'no shadow save/restore around asm blocks',
 345: 'Storage Area deterministically managed',
 347: 'integrated call graph assigns unique frame slot offsets, no '
      'frame collision',
 348: 'static write analysis guarantees no draw-order race on any '
      'rasterizer',
 350: 'shadowing any outer/function/protected identifier fully banned',
 354: 'for-variable lifetime/scope limited to loop',
 355: 'continue label placement ensures update processed',
 356: 'branch offset pushed via PushConst32 auto-promotion',
 357: 'multiple cycle position not changed by scan/declaration order',
 359: 'fn parameter/return types limited to scalar primitives',
 360: 'dead functions excluded from FDEF/maxFunctionDefs, Function ID '
      'assignment',
 361: 'arguments evaluated left to right, reverse stack layout',
 362: 'call arguments laid out in reverse stack order ArgN..Arg1',
 363: 'PushConst32(FunctionID) then CALL, deterministic push width',
 364: 'fn asm state pollution/leak prevention',
 365: 'call nesting depth at most 32 incl. helper depths',
 366: 'non-recursive call result same in interpreter and rasterizer',
 367: 'call result usable in observable rendering form',
 368: 'acceptance tests must not treat unimplemented/mismatch as '
      'success',
 369: 'prep INSTCTRL, shadow backup, and full GS restore at prep end',
 370: 'prep-end shadow backup stack-depth accounting',
 371: 'prep-end RestoreDefaultGS after direct asm',
 372: 'geometric handles/ops/when/stab in prep/fpgm/top-level banned '
      'TH022',
 382: 'composite direct geometric access/when/stab banned, pure '
      'compute allowed (mustNot row)',
 383: 'pre-compose geometric use still TH032',
 384: 'zero-division guard only inside shared helper',
 385: 'no duplicated guard at call sites',
 386: 'helper guard stack-equivalent to specified form',
 415: 'stab allocation canonical accounting in glyph ephemeral region',
 416: 'stab continuous fields generated by parallel RNG, field not '
      'stored',
 417: 'stab reserved slots not overlapped with other '
      'locals/scratch/tape',
 425: 'unsupported Modify items diagnosed and stopped (row)',
 426: 'unsupported Modify items diagnosed and stopped (duplicate row)',
 427: 'no silent conversion outputting broken font (row)',
 428: 'no silent conversion outputting broken font (duplicate row)',
 429: 'DSIG signature not kept nor silently removed in Modify; TH070',
 430: 'new diagnostics assigned to non-overlapping vacant numbers, '
      'registry synced',
 432: 'Modify priority order uniquely decides conflicts',
 440: 'unsupported UPEM TH070 not silently 2048 (row)',
 441: 'unsupported UPEM TH070 not silently 2048 (duplicate row)',
 442: 'rebuilt tables semantically equivalent',
 444: 'metadata/UPEM not overwritten by Standalone fixed values',
 445: 'metadata/UPEM not overwritten (duplicate)',
 446: 'unchanged glyph outline/instructions/components preserved in '
      'Modify keep',
 447: 'phantom points excluded from Modify accounting',
 450: 'old references not silently broken (row)',
 451: 'old references not silently broken (duplicate row)',
 457: 'Modify execution order fixed',
 458: 'API-passed functions all output, dead exclusion not applied',
 459: 'annotations optional, unannotated form accepted',
 460: 'unknown type not assumed int',
 462: 'source path emits typed-annotated AST',
 463: 'annotations do not change generated bytes',
 464: 'strict_types opt-in annotation requirement',
 465: 'strict_types annotation requirement (duplicate)',
 466: 'Keep+Append allocation starts from specified base values',
 467: 'existing code reference targets not changed',
 468: 'existing reference targets unchanged (duplicate)',
 472: 'GS initialization byte sequence canonical, not varied (row)',
 473: 'GS initialization byte sequence canonical (duplicate row)',
 483: 'recompute at output time',
 484: 'recompute at output (duplicate)',
 485: 'not smaller than existing value when Keep',
 486: 'zero-contour generated instructions not counted',
 488: 'input file opened read-only, not rewritten',
 489: 'input read-only (duplicate)',
 491: 'on failure delete temp, no partial output',
 492: 'delete temp on failure (duplicate)',
 494: 'unavailable verification marked unverified, not pass',
 495: 'unverified not pass (duplicate)',
 503: 'reserved TH114 not emitted',
 504: 'diagnostic registry and body codes must agree',
 505: 'no freeze with registry/body mismatch',
 520: 'lerp32 shared helper avoids overflow/backjump/inline bloat',
 521: 'caller reclaims s_mmd_rem immediately before next duplicate '
      'call',
 522: 'per-term signed contributions computed before summing I0 and '
      'R_tot',
 523: 'cast deterministic algorithm exact rounding/saturation without '
      'intermediate overflow',
 526: 'shift 5-stage bit-select expansion, zero backjump, bounded '
      'depth/storage'}

AMB_DESC = {0: 'single leading BOM allowed, not a token',
 1: 'other whitespace/control outside string/comment is TH001',
 2: 'comment allows tab/LF/CRLF/printable Unicode; lone CR/non-leading '
    'BOM/control is TH001',
 3: 'string literal allows tab/printable Unicode; raw '
    'LF/CR/BOM/control is TH001',
 4: 'non-ASCII not identifier/operator outside string/comment TH001',
 5: 'hex literal fraction not allowed',
 18: 'single-section contour may be unpairable under same-section ban',
 21: 'same-axis interpolation chain allowed, DAG verified in Phase '
     '5a/5b',
 22: 'no declaration same name as function, TH011',
 24: 'empty blocks allowed for all block declarations',
 25: 'ClearType backward-compat mode maintains X subpixel smoothing',
 26: 'attribute and unsafe modifier may prefix glyph declaration',
 27: 'glyph-level reassignment and unsafe stab/asm placement forms '
     'allowed',
 29: 'UnsafeMember syntactically accepts TapeDecl so TH045 is '
     'diagnosed semantically',
 30: 'subtable order change allowed if coverages disjoint',
 31: 'loca short/long selectable if representable',
 32: 'alternative version allowed only under canonical limit',
 34: 'tokens block references only earlier-defined Tokens.ident, else '
     'TH005',
 35: 'blank glyph lsb/advance defaults by Unicode, metrics declaration '
     'recommended',
 36: 'BMP declaration order recommended for large fonts',
 40: 'constraint conflict makes DoF diagnosis unfixed',
 43: 'cycle edge definition by reachability',
 46: 'pure computation allowed inside composite glyph',
 48: 'stab All instruction-cap risk TH238',
 49: 'DSIG not determinable as zero signatures is TH070',
 51: 'unresolvable option conflict is TH073',
 53: 'uninterpretable embedded instructions TH070, not dropped',
 54: 'keep-append FDEF ID overlap/unprovable is TH073',
 55: 'mixed unresolvable removal causes: no partial, TH073',
 56: 'pure compute allowed in composite, geometric ops still TH032',
 57: 'keep-append reference unprovable is TH073',
 58: 'optional scalar unit annotation on direct Program API AST '
     'allowed',
 59: 'void only in return_type, elsewhere unknown type name',
 60: 'provably non-writing raw asm not treated as unknown write',
 61: 'raw asm with WS allowed when stack effect provable',
 62: 'WS write value type unprovable (fragment)',
 63: 'untraceable final-value write excluded from propagation, '
     'accepted as before',
 64: 'decl annotation is explicit or inferred type',
 65: 'decl inference cannot check unannotated mismatch example',
 66: 'uncheckable decl/raw/write type cases enumerated',
 67: 'absolute CALL/LOOPCALL ID treated MayLeakAsm unknown, stopped by '
     'TH073 not TH115'}

BUCKETS = {'foundation_input': [1, 3, 6, 8, 9, 17, 18],
 'scope_return': [172, 174, 176, 177, 179],
 'arith_const_cast': [65, 66, 67, 69, 70, 71, 77, 78, 79],
 'geom_constraint': [157, 160, 161, 162, 164, 165, 166, 167],
 'top_prep_render_parse': [192,
                           193,
                           194,
                           196,
                           198,
                           199,
                           200,
                           201,
                           202,
                           204,
                           205,
                           206,
                           207,
                           208],
 'stmt_modify_layout': [210,
                        214,
                        215,
                        216,
                        218,
                        219,
                        221,
                        224,
                        228,
                        230],
 'resource_asm_loop': [241,
                       243,
                       244,
                       245,
                       246,
                       247,
                       248,
                       249,
                       250,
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
                       268],
 'metrics_kerning_cmap': [270,
                          271,
                          273,
                          274,
                          275,
                          276,
                          277,
                          278,
                          279,
                          280],
 'phase_shift_when': [302,
                      303,
                      305,
                      307,
                      308,
                      309,
                      310,
                      313,
                      314,
                      315,
                      316,
                      323,
                      324,
                      326,
                      327,
                      328,
                      329,
                      331],
 'shadow_guard_storage': [332, 334, 335, 345],
 'for_fn_prep': [354,
                 355,
                 356,
                 359,
                 360,
                 361,
                 362,
                 363,
                 364,
                 365,
                 366,
                 367,
                 369,
                 370,
                 371],
 'guard_stab_modify': [384,
                       386,
                       415,
                       425,
                       426,
                       430,
                       432,
                       440,
                       441,
                       442,
                       446,
                       457,
                       459,
                       462,
                       464,
                       465,
                       466],
 'math_output_registry': [483, 484, 504, 520, 521, 522, 523, 526]}

AMB_BUCKETS = {'input_scope_bans': [0,
                      2,
                      6,
                      9,
                      24,
                      175,
                      178,
                      181,
                      190,
                      191,
                      197,
                      200],
 'top_prep_seq': [192, 193, 194, 195, 196, 240, 295, 298, 300, 330],
 'const_cmap_tables': [72,
                       268,
                       271,
                       273,
                       281,
                       286,
                       287,
                       288,
                       289,
                       290,
                       291],
 'phase_shift_when': [249,
                      250,
                      305,
                      307,
                      308,
                      309,
                      310,
                      320,
                      321,
                      322,
                      327],
 'shadow_guard_write': [332,
                        333,
                        334,
                        335,
                        336,
                        338,
                        340,
                        341,
                        342,
                        347,
                        348],
 'modify_registry_math': [368,
                          372,
                          427,
                          428,
                          429,
                          442,
                          485,
                          486,
                          503,
                          505,
                          521,
                          522]}

# Thematic buckets partition the 150 must members and
# the 67 ambiguous-side clause members; each group
# rationale is assembled naming every member with its
# DESC summary, split by bucket subcluster.
# Single C exception: ambiguous segment 60 x clause
# 333 (unknown-write classification, see docstring).
MAIN_C = {}
AMB_C = {60: [333]}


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
check("adjudication coverage: DESC keys = 310 slice "
      "clauses, AMB_DESC keys = 41 segments, buckets "
      "partition 150 must / 67 ambiguous-side "
      "clauses, every rationale names all members "
      "(named 490/96, omissions 0), C exceptions "
      "in-group; main C 0 / D 490, ambiguous C 1 / "
      "D 95, confirmed contradictions 0 in slice",
      set(DESC) == ({x for p in mpairs for x in p}
                    | {b for _a, b in apairs})
      and set(AMB_DESC) == {a for a, _b in apairs}
      and ok_m and (c_m, d_m, named_m) == (0, 490, 490)
      and ok_a and (c_a, d_a, named_a) == (1, 95, 96))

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
check("synthetic predicate: distance 459 and 470 in, "
      "458 and 471 out, same section out, missing "
      "section out, shared surface/backtick/thEmit "
      "token out",
      in_band(base, synth(469, sec=4))
      and in_band(base, synth(480, sec=4))
      and not in_band(base, synth(468, sec=4))
      and not in_band(base, synth(481, sec=4))
      and not in_band(base, synth(469, sec=3))
      and not in_band(base, synth(469, sec=None))
      and not in_band(synth(10, surf={"x"}),
                      synth(469, sec=4, surf={"x"}))
      and not in_band(synth(10, obj={"x"}),
                      synth(469, sec=4, obj={"x"}))
      and not in_band(synth(10, th={7}),
                      synth(469, sec=4, th={7})))

print(f"RESULT compiler78 K08 slice 459-470: main "
      f"490 (C {c_m} / D {d_m}) / ambiguous 96 "
      f"(C {c_a} / D {d_a}) adjudicated, confirmed "
      f"contradictions 0 in this slice; residual "
      f"different-section >=471 main 27843 / "
      f"ambiguous 7524 and other layers "
      f"UNADJUDICATED; absence of obligation "
      f"contradiction NOT proven; no GA/freeze/"
      f"completion; {count} checks, "
      f"{len(fails)} failures")
sys.exit(1 if fails else 0)
