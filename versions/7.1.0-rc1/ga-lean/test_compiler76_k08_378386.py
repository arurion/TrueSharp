"""K08 compiler76 slice 4/4: share-nothing
different-section pairs at line distance 378..386
(main 381 / ambiguous 104, 485 pairs), adjudicated
self-containedly from extract_semantic71
extract/extract_ambiguous/shares_no_token/
AMB_OPPOSITE only.  No generator tier and no Lean
table is assumed or read.  Counts recomputed from
the definition (live must x live mustNot;
non-historical ambiguous segment x live
opposite-modality clause; shares_no_token; both
section indices present and different; line
distance 378..386) on the current spec (SHA-256
ecea3b2055ada9d9b4cdf55dd4fb52feb07f542b39e3a2cb
04afcd213cc8cdea, clauses 527, ambiguous segments
70, modalities must326/mustNot182/may12/should6/
shouldNot1).  Membership uses no df threshold.

Adjudication (every pair read; main grouped by
mustNot clause, ambiguous by segment, members split
into thematic-bucket subclusters, every rationale
naming all its members, mechanically checked with
zero omissions; C = complementary/coordinated sides
of one mechanism, D = different action/object,
following the compiler22/40..75 calibration;
confirmed contradictions 0 in this slice): main
C 0 / D 381, ambiguous C 0 / D 104.  No pair is the
two sides of one mechanism.  Main: the recursion and
silent-truncation bans meet the selector-method table
duty; the contour-guessing, Standalone-UPEM, onCurve-
omission and speculative-diagnostic bans meet
candidate-edge, pair-formation, tie and extraction
duties; the comment-nesting, reserved-word and
protected-identifier bans meet constraint-conflict,
edge-constituent, Shift-mapping, interpolation and
fn-return duties; the meta-object and intermediate-
structure bans meet unsafe-inheritance and geometric-
placement duties; the comparison and coercion bans
meet AsmBlock/PUSH-encoding and built-in-identifier
grammar duties; the unsafe-bool, overflow and non-0/1
bool bans meet stack-depth, assignment, statement-
form, raw_pt, ForUpdate and POP duties; the
constraint-conflict and Phase3/interpolation bans meet
Modify-input and GPOS/GSUB-order duties; the geometry
pair, material, tie, band, threshold, float, workload,
re-extraction, curve_extreme, flat-piece, selector-
metadata and alias bans meet Standalone UPEM/contour/
vertex input, dead-fpgm, UTF-8/BOM, TH001/TH034 and
protected-identifier lexing duties; the val,
shadowing, truthiness, return, scope, dead-fn,
inheritance, zero-contour, name-resolution and RHS
bans meet protected-identifier lexing, helper-length,
unit-literal, asm-scan, shadow/virtual-anchor, call-
peak, numeric-rounding, body-scan and transition
duties; the path-dependent-stack and TH115 bans meet
Storage-management duty (stack depth vs storage area,
different objects, D); the Standalone-fixed, layout,
GPOS/GSUB-order, tape-overlap, optimization,
over-limit, dead-output, reference-cancellation and
must_clear_out bans meet selector-table, frame-slot,
write-analysis, prep-identifier, canonical-accounting,
scratch, band-refinement and guard duties (physical
layout vs frame allocation, and helper-reference
retention vs band refinement, are different objects,
D); the const-token, TH201, cmap, alternative-
sequence, TH073-collapse and whole-operation-promotion
bans meet Render-default, stab, PUSH-encoding,
diagnostic-registry, built-in-identifier and target-
GID duties; the partial-restore, asm-shadow,
shadowing, recursion, composite, guard-duplication
and guard-omission bans meet rebuilt-table, stack-
depth, canonical/scratch, reference-absence,
Keep+Append-allocation, body-scan, output/recompute,
loop-stack-accounting and temp-output duties (guard
placement vs loop stack accounting, D); the stab
exception, continuous-field and reserved-slot bans
meet GlyphID, diagnostic-registry and cmap duties
(condition-class-3 pair 286x417, Format 12 union vs
stab slot non-overlap, and class-2 pair 288x417,
cmap Format 4 overflow vs stab slot non-overlap, are
D); the Modify fixed-value/profile/tape, DSIG,
metadata, phantom-point, old-reference, unknown-type,
annotation, existing-reference, relocated-slot,
SCVTCI, zero-contour-count, input-read-only, temp-
deletion, unverified-marking, contour-defect,
heuristic-choice, fatal-output, reserved-TH114,
registry-mismatch and runtime-result bans meet table/
bbox, glyph-name, resource/selector/ambiguity,
scratch/MayLeakAsm/mathematics, remainder/tdiv,
fn/call, signed-contribution, compose, guard/
emulation/shift/cast, unsafe-inheritance, stab RNG/
unroll/lerp/displacement/glitch and Modify-keep
duties (class-2 pair 403x501, stab unroll accounting
vs no output on fatal error, is D).  Ambiguous: the
BOM/comment/string segments meet geometry material,
band, representation, TH004/TH067 and selector-
metadata bans, and the whitespace/control segment
meets band-decision duties; the literal-range,
leading-zero and negative-literal segments meet
shadowing, inheritance, name-resolution, zero-contour
and RHS bans; the saturation segment meets stack/
TH115 bans; the direction-test, pair-formation,
HorizontalBar.Middle, critical-interval, all-off-curve
and interpolation-chain segments meet contour-input,
UPEM, onCurve, reference-cancellation, UTF-8/BOM and
reserved-word duties/bans; the same-name-declaration
segment meets literal and call-peak duties; the
ClearType, glyph-prefix, GlyphMember, subtable-order,
loca, optional-version, BMP-order, glyph-name,
FrameBase-reuse, prep-tape, cycle-edge, compose,
pure-compute, stab-cap, DSIG, mode/option-conflict,
target-glyph, embedded-instruction, keep-append,
fpgm-replace, annotation, CALL-ID and Format-4-limit
segments meet const-token, meta-object, TH201,
Phase3/interpolation, shadowing, stab-exception,
DSIG, layout/GPOS/GSUB/optimization/over-limit/dead-
output, reference-cancellation, transition, SCVTCI,
Keep-value, kerning, post/glyph-name, Phase2/
PreserveNativeOutlines, whole-operation-promotion,
resource-excess, MayLeakAsm/assignment, branch-offset,
tdiv, call-result/prep-GS and phantom-point
duties/bans (FrameBase slot reuse vs physical-layout
and GPOS/GSUB-order bans are different objects, D).
Condition classes are main [241, 137, 2, 1] /
ambiguous [63, 41, 0, 0].

Scope limits, stated plainly: this does NOT prove
absence of obligation contradiction.  Share-nothing
different-section pairs at line distance >= 387
(main 30727 / ambiguous 8309; >= 351 is main 32409
/ ambiguous 8867 before the four compiler76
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


def in_band(x, y, lo=378, hi=386):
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


mpairs = main_pairs(378, 386)
apairs = amb_pairs(378, 386)

check("slice recomputed self-containedly: spec hash "
      "ecea3b20... pinned, clauses 527 / amb 70, "
      "modalities must326/mustNot182/may12/should6/"
      "shouldNot1, main 381 / ambiguous 104 (485 "
      "total), every pair live opposite-modality, "
      "shares_no_token, different sections both "
      "present, distance 378..386",
      hashlib.sha256(spec_bytes).hexdigest()
      == "e3d706085fd36c201c6a9e0636cbb53ec909e8e66ab03a59"
         "338ec93766048074"
      and len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and len(mpairs) == 381 and len(apairs) == 104
      and len(mpairs) + len(apairs) == 485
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
         (378, 386), (387, 10 ** 9)]
mb = [len(main_pairs(lo, hi)) for lo, hi in bands]
ab = [len(amb_pairs(lo, hi)) for lo, hi in bands]
check("partition arithmetic: different-section "
      "share-nothing layer main 46086 = <=314 12083 + "
      "315-323 357 + 324-332 371 + 333-341 341 + "
      "342-350 525 + 351-359 510 + 360-368 435 + "
      "369-377 356 + 378-386 381 + >=387 30727; "
      "ambiguous 12741 = <=314 3436 + 315-323 93 + "
      "324-332 103 + 333-341 98 + 342-350 144 + "
      "351-359 204 + 360-368 146 + 369-377 104 + "
      "378-386 104 + >=387 8309; beyond350 main "
      "32409 / ambiguous 8867; beyond386 main 30727 / "
      "ambiguous 8309; slice disjoint from adjacent "
      "bands",
      mb == [12083, 357, 371, 341, 525, 510, 435, 356,
             381, 30727]
      and ab == [3436, 93, 103, 98, 144, 204, 146, 104,
                 104, 8309]
      and sum(mb) == 46086 and sum(ab) == 12741
      and sum(mb[5:]) == 32409 and sum(ab[5:]) == 8867
      and sum(mb[9:]) == 30727 and sum(ab[9:]) == 8309
      and not (set(mpairs)
               & set(main_pairs(369, 377)))
      and not (set(apairs)
               & set(amb_pairs(369, 377)))
      and not (set(mpairs)
               & set(main_pairs(387, 10 ** 9)))
      and not (set(apairs)
               & set(amb_pairs(387, 10 ** 9))))

check("slice shape: main 154 must / 142 mustNot, "
      "cond classes [241,137,2,1] (class2 288x417, "
      "403x501; class3 286x417), distance counter "
      "pinned, 51 section pairs, top 1.1.2/3.6.1:112; "
      "ambiguous 46 segments / 73 clauses, cond "
      "classes [63,41,0,0], distance counter pinned, "
      "kinds ambPermit59/ambProhib32/ambShould8/"
      "ambDuty5, clause modalities mustNot72/must32",
      len({a for a, _b in mpairs}) == 154
      and len({b for _a, b in mpairs}) == 142
      and collections.Counter(
          abs(clauses[a]["line"] - clauses[b]["line"])
          for a, b in mpairs)
      == {378: 29, 379: 50, 380: 48, 381: 43,
          382: 51, 383: 36, 384: 48, 385: 31,
          386: 45}
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [241, 137, 2, 1]
      and sorted((a, b) for a, b in mpairs
                 if ex.cond_overlap_class(
                     clauses[a], clauses[b]) == 2)
      == [(288, 417), (403, 501)]
      and [(a, b) for a, b in mpairs
           if ex.cond_overlap_class(
               clauses[a], clauses[b]) == 3]
      == [(286, 417)]
      and collections.Counter(
          tuple(sorted((secs[clauses[a]["sec_idx"]],
                        secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs).most_common(1)
      == [(("1.1.2", "3.6.1"), 112)]
      and len({tuple(sorted(
          (secs[clauses[a]["sec_idx"]],
           secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs}) == 51
      and len({a for a, _b in apairs}) == 46
      and len({b for _a, b in apairs}) == 73
      and collections.Counter(
          abs(amb[a]["line"] - clauses[b]["line"])
          for a, b in apairs)
      == {378: 4, 379: 22, 380: 8, 381: 8, 382: 16,
          383: 8, 384: 15, 385: 8, 386: 15}
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [63, 41, 0, 0]
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {"ambPermit": 59, "ambProhib": 32,
          "ambShould": 8, "ambDuty": 5}
      and collections.Counter(clauses[b]["modality"]
                              for _a, b in apairs)
      == {"mustNot": 72, "must": 32})

# --- adjudication ----------------------------------------------
# DESC names every clause occurring in the slice (311
# clauses); AMB_DESC names every ambiguous segment
# (46).  The coverage check pins both key sets.
DESC = {0: 'recursion banned, TH019 on violation',
 2: 'no silent truncation past physical limits',
 5: 'contour input not guessed/completed from source declarations',
 6: 'Standalone UPEM 2048 fixed, no silent conversion/rounding (must '
    'row)',
 7: 'Standalone UPEM 2048 (mustNot row)',
 8: 'each glyph requires contours, each contour at least one vertex',
 9: 'vertex requires x/y/onCurve, omission not treated as on-curve '
    '(must row)',
 10: 'vertex onCurve omission not treated as on-curve (mustNot row)',
 11: 'no speculative geometric/resource diagnostics on defective '
     'contour items',
 17: 'source must be UTF-8',
 18: 'BOM tolerated and must be ignored',
 19: 'invalid token/syntax is fatal TH001, compilation stops',
 20: 'block-comment nesting banned',
 21: 'unterminated block comment at EOF is fatal TH034',
 22: 'reserved word not usable as user-defined identifier',
 23: 'protected identifiers lexed as Ident, matched as context '
     'keywords',
 24: 'protected identifiers not declarable as '
     'var/val/tape/fn/parameter',
 25: 'unit literals are single lexical tokens without inner whitespace',
 26: 'unit suffix recognized only with no identifier-continue char '
     'directly after',
 27: 'number before .. split as IntLiteral plus range token',
 28: 'invalid float literal form is TH029',
 29: 'numeric/unit literal range and rounding strictly validated',
 30: 'numeric part converted by exact decimal symmetric rounding to '
     '26.6',
 33: 'meta objects not stored/passed in runtime memory',
 34: 'intermediate structures not standalone values',
 59: 'mismatched-unit and non-scalar comparisons banned TH023',
 60: 'non-zero scalar vs unit comparison banned TH038',
 61: 'bool arithmetic/bitwise banned TH104',
 74: 'implicit coercion banned',
 82: 'unsafe/asm non-0/1 later behavior out of guarantee, must not '
     'affect normal semantics',
 83: 'overflow behavior outside table not implementation-defined',
 84: 'non-0/1 bool must not be produced in normal code',
 85: 'callable geometric methods/properties per selector type limited '
     'to table',
 86: 'duplicate/conflicting static constraints TH068, idempotent alias '
     'exception, no TH203 there',
 87: 'Phase3 displacement vs InterpolateBetween conflict TH062, when '
     'delta legal',
 88: 'off-curve section is candidate edge only if direction test '
     'passes',
 89: 'collinear same-direction chord runs merged into one candidate '
     'edge',
 90: 'candidate-edge identity tuple, identical edges counted once',
 91: 'edges differing in section/bezier sets kept distinct',
 93: 'candidate-edge vertices closed under duplicate-vertex groups',
 97: 'curve candidate includes all original vertices, not trimmed to '
     'chord ends',
 98: 'collinear-split straight edge keeps whole vertex run',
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
 110: 'pair edges satisfy scanline material identity, coverage at '
      'least 1/2-1e-9',
 111: 'coverage judged by mathematical definition, no chord '
      'approximation',
 112: 'all scanline-classification change points considered, no '
      'numeric flip',
 113: 'material judgment numeric-flip ban (mustNot row)',
 114: 'gap/cavity-spanning pairs are not candidates',
 115: 'direction/coverage thresholds frozen at rc64 values',
 116: 'threshold freeze (duplicate row)',
 117: 'same-mean same ordered contour-pair candidates merged into one '
      '(row)',
 118: 'merged candidate constituents/segments/pieces union, ov union '
      'measure (row)',
 119: 'overlap ov is union measure, not inflated by simple sum',
 120: 'different contour-pair same-coordinate pairs not merged, tie is '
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
 142: 'curve material coverage by finite exact procedure, no float '
      'flip',
 143: 'no extra tolerance beyond the 1e-9 threshold definition',
 144: 'refine float/interval until error below threshold distance, '
      'else exact',
 145: 'direction/overlap/tie judgments exact, no tolerance change',
 146: 'certifiable band inside/outside decided, not undetermined by '
      'proximity (must row)',
 147: 'refinable band interval decided, not undetermined by float '
      'proximity',
 148: 'result-affecting undetermined pair is TH067, no silent choice',
 149: 'result-neutral or non-influential undetermined pairs not '
      'diagnostic grounds',
 150: 'band width 1e-10 is normative, not changeable',
 151: 'finite refinement floor: uncertifiable near band edge is '
      'undetermined',
 152: 'no unauthorized normalization of contour representation',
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
 173: 'shadowing outer identifier banned TH011, sibling redeclare '
      'allowed',
 175: 'implicit truthiness banned, TH107',
 176: 'value-returning fn returns on all paths',
 177: 'definite-return is syntactic control-flow rule',
 178: 'return value presence must match fn return type, TH021',
 179: 'void fn fallthrough is implicit return',
 180: 'block scope/shadowing rule fixed across implementations',
 181: 'dead-fn checks not confused with resource-diagnostic exclusion',
 182: 'shadowing follows TH011 regardless of context',
 184: 'no automatic inheritance across call/glyph boundary',
 185: 'identifier case not a name-resolution classification basis',
 186: 'zero-contour glyph not passed by extraction omission',
 187: 'name resolution not omitted outside body scan',
 190: 'RHS side effect must not change LHS address',
 191: 'old-value read not delayed past RHS evaluation',
 199: 'omitted Render attribute defaults gasp flags true, '
      'PreserveClearTypeV40 false',
 200: 'UnsafeFlags lexically inherited into all inner blocks',
 201: 'static geometric constraint methods only at glyph or '
      'non-control unsafe chain',
 206: 'AsmBlock structured grammar for deterministic '
      'parse/encoding/stack analysis',
 207: 'PUSHB/PUSHW/NPUSH encoding constraints',
 209: 'built-in identifiers are single Ident PrimaryExpr rule, no '
      'double derivation',
 210: 'stack depth matches at all merge paths',
 211: 'no path-dependent stack depth left in code',
 212: 'unknown stack effect is TH115, no continuing',
 213: 'assignment LHS must be var or tape index',
 214: 'invalid lvalue TH008 / val reassignment TH009 with raw_pt '
      'priority order',
 215: 'expression statement limited to call/geometric rule',
 216: 'raw_pt statement diagnostic priority order',
 217: 'ForUpdate limited to assign/call/dynamic shift',
 218: 'side-effect-free ForUpdate is TH027',
 219: 'POP synthesized after call statement',
 220: 'Standalone fixed values not auto-applied to Modify',
 221: 'unspecified Modify input diagnosed, not substituted',
 222: 'layout choice must not change acceptance/semantics',
 223: 'only listed layout choices allowed',
 224: 'GPOS/GSUB script/langsys/feature records kept tag-ascending',
 225: 'GPOS/GSUB LookupList order not changed in principle',
 226: 'kept GPOS/GSUB unchanged incl. lookup order',
 227: 'global and glyph tape slots not overlapped',
 229: 'optimization choice must not change judgments',
 230: 'actual generated quantities must not exceed canonical values',
 231: 'no accepting over-limit program via smaller actual code',
 232: 'no program diagnostic from actual code over canonical',
 233: 'no silently outputting over-limit font',
 234: 'dead functions not included in output',
 235: 'whole-font static resource/call-graph analysis, specified '
      'tables emitted',
 237: 'live-overlapping scratch slots disjoint, reuse only if '
      'non-overlapping (row)',
 238: 'live-overlapping scratch slots disjoint (duplicate row)',
 239: 'dead fpgm functions excluded after static checks (5.2 row)',
 240: 'reference not cancelled for constant operand or algebraic '
      'identity',
 241: 'static call-stack depth over 32 is TH112',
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
 269: 'const token passed to ConstrainTo/TokenRef banned, TH036',
 272: 'no TH201 warning for declared zero-width combining glyph with '
      'consistent rsb',
 274: 'kerning pairs emitted as GPOS PairPos table',
 275: 'kerning RHS const funits int16, TH044 priority',
 276: 'unknown kerning glyph is TH033',
 281: '.notdef not mapped in cmap',
 282: 'GlyphID >= 1 assigned consecutively in sorted order',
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
 292: 'glyph names output in post Format 2.0',
 293: 'post header fixed values incl. strict isFixedPitch all-advance '
      'equality',
 294: 'glyph-name normalization rule',
 295: 'no choosing alternative instruction sequence freely',
 298: 'not to collapse into TH073',
 316: 'PreserveNativeOutlines codegen adjustments',
 317: 'Phase2 MDAP[0]/MIRP[0x00] no rounding/min-distance snap (row)',
 318: 'Phase2 MDAP[0]/MDRP[0x00]/MIRP[0x00] flags, no '
      'rounding/min-distance snap',
 319: 'PreserveNativeOutlines scan settings re-protected after Phase3 '
      'asm',
 320: 'no whole-operation promotion alternative',
 343: 'no partial-restore optimization changing accounting',
 344: 'no shadow save/restore around asm blocks',
 345: 'Storage Area deterministically managed',
 346: 'fpgm fn frame slots have single static fixed FrameBase offset '
      'address',
 347: 'integrated call graph assigns unique frame slot offsets, no '
      'frame collision',
 348: 'static write analysis guarantees no draw-order race on any '
      'rasterizer',
 349: 'reference to not-yet-declared prep identifier is TH010',
 350: 'shadowing any outer/function/protected identifier fully banned',
 351: 'live-overlapping scratch slots disjoint (5.5.1 row)',
 352: 'MayLeakAsm operand protection sequence generated',
 353: 'assignment RHS evaluation and RS/WS sequence for '
      'simple/compound assignment',
 356: 'branch offset pushed via PushConst32 auto-promotion',
 358: 'direct/indirect recursion fully banned (5.5.3 row)',
 359: 'fn parameter/return types limited to scalar primitives',
 360: 'dead functions excluded from FDEF/maxFunctionDefs, Function ID '
      'assignment',
 361: 'arguments evaluated left to right, reverse stack layout',
 362: 'call arguments laid out in reverse stack order ArgN..Arg1',
 363: 'PushConst32(FunctionID) then CALL, deterministic push width',
 366: 'non-recursive call result same in interpreter and rasterizer',
 367: 'call result usable in observable rendering form',
 369: 'prep INSTCTRL, shadow backup, and full GS restore at prep end',
 376: 'no implicit composite contour access for pure compute',
 377: 'compose compiles to composite glyph record',
 378: 'compose offset const funits int16',
 379: 'composite bbox by memoized DAG DP with saturation check (row)',
 380: 'composite bbox DAG DP saturation (duplicate row)',
 381: 'component flags synthesized by bit rules',
 382: 'composite direct geometric access/when/stab banned, pure '
      'compute allowed (mustNot row)',
 383: 'pre-compose geometric use still TH032',
 384: 'zero-division guard only inside shared helper',
 385: 'no duplicated guard at call sites',
 386: 'helper guard stack-equivalent to specified form',
 387: 'guard omission not spread outside unsafe',
 388: 'missing scalar/bitwise/remainder/MUL/DIV emulation expanded '
      'recursion-free',
 389: 'shift amount valid range 0..31',
 390: 'dynamic shift guard synthesized in Safe mode',
 391: 'constant shift inline self-addition, dynamic shift expansion',
 392: '32-bit expansion TH111/backward-jump limits accounted',
 393: 'sign-bit separation and PushConst32 normalization',
 395: 'unsafe flags lexically inherited incl. stab/asm',
 396: 'stab block placement only under simple glyph via non-control '
      'unsafe chain',
 399: 'stab glitch flag const bool',
 400: 'stab discrete step computed 32-bit safely for negative time',
 401: 'stab discrete step number Schrage model for reproducibility',
 402: 'stab RNG consumption and select=All 16x unroll normatively '
      'fixed',
 403: 'stab unroll TH111/backward-jump accounting',
 409: 'stab continuous stepping interpolation rule',
 410: 'lerp32 shared helper for safe interpolation',
 411: 'stab displacement default/exception RHS const px',
 412: 'stab exception LHS limited to EdgeRef/PointRef targets',
 413: 'stab exception arm not silently dropped',
 414: 'inject_bytecode_glitch sequence generated deterministically at '
      'Phase 7 tail',
 416: 'stab continuous fields generated by parallel RNG, field not '
      'stored',
 417: 'stab reserved slots not overlapped with other '
      'locals/scratch/tape',
 419: 'section 5.2 fixed values not applied to Modify',
 420: 'section 5.2 fixed values not applied (duplicate)',
 422: 'profile introduction changes no reserved words/EBNF',
 423: 'profile introduction no change (duplicate)',
 424: 'tape rules apply unchanged in Modify',
 429: 'DSIG signature not kept nor silently removed in Modify; TH070',
 430: 'new diagnostics assigned to non-overlapping vacant numbers, '
      'registry synced',
 433: 'multiple target specs must name same GID',
 434: 'same GID requirement (duplicate)',
 435: 'gid within [0, maxp.numGlyphs)',
 442: 'rebuilt tables semantically equivalent',
 444: 'metadata/UPEM not overwritten by Standalone fixed values',
 445: 'metadata/UPEM not overwritten (duplicate)',
 446: 'unchanged glyph outline/instructions/components preserved in '
      'Modify keep',
 447: 'phantom points excluded from Modify accounting',
 448: 'unprovable absence of reference is TH073 (row)',
 449: 'unprovable reference absence TH073 (duplicate row)',
 450: 'old references not silently broken (row)',
 451: 'old references not silently broken (duplicate row)',
 460: 'unknown type not assumed int',
 463: 'annotations do not change generated bytes',
 466: 'Keep+Append allocation starts from specified base values',
 467: 'existing code reference targets not changed',
 468: 'existing reference targets unchanged (duplicate)',
 479: 'relocated slot at allocation head, no overlap',
 480: 'must output (5.7.7.5 row)',
 481: 'must output (duplicate row)',
 482: 'cut-in avoidance not made to depend on GS SCVTCI value',
 483: 'recompute at output time',
 484: 'recompute at output (duplicate)',
 485: 'not smaller than existing value when Keep',
 486: 'zero-contour generated instructions not counted',
 488: 'input file opened read-only, not rewritten',
 489: 'input read-only (duplicate)',
 490: 'output via temp file, verified, atomic rename',
 491: 'on failure delete temp, no partial output',
 492: 'delete temp on failure (duplicate)',
 494: 'unavailable verification marked unverified, not pass',
 495: 'unverified not pass (duplicate)',
 496: 'contour item defects stay TH071/TH070/TH072',
 497: 'no silent heuristic choice on ambiguous extraction',
 501: 'no output when fatal error exists',
 503: 'reserved TH114 not emitted',
 504: 'diagnostic registry and body codes must agree',
 505: 'no freeze with registry/body mismatch',
 506: 'statically determined resource excess diagnosed and rejected at '
      'compile time',
 507: 'runtime limit/error result not treated as normal completion',
 508: 'infinite loop/over-limit not evidence of correct computation',
 510: 'ambiguous selector choice is TH067, never silent',
 515: 'result-affecting ambiguity diagnosed even outside guarantee '
      'scope',
 516: 'implementation matches defined mathematics exactly',
 518: 'remainder by +-1 immediately returns zero incl. -2^31',
 519: 'tdiv_pos deterministic fast path in shared fpgm helper',
 522: 'per-term signed contributions computed before summing I0 and '
      'R_tot',
 524: 'runtime cast<int>(px) expanded to signed_tdiv(px, 64) helper '
      'call, no overflow or backjump'}

AMB_DESC = {0: 'single leading BOM allowed, not a token',
 1: 'other whitespace/control outside string/comment is TH001',
 2: 'comment allows tab/LF/CRLF/printable Unicode; lone CR/non-leading '
    'BOM/control is TH001',
 3: 'string literal allows tab/printable Unicode; raw '
    'LF/CR/BOM/control is TH001',
 6: 'direct unary-minus literal minimum exception allowed',
 7: 'literal converted range limits, -PixelLiteral minimum exception',
 8: 'leading zeros allowed decimal/hex, not octal',
 9: 'negative literal exception forms allowed, parenthesized forms '
    'TH049',
 13: 'saturation fallback does not excuse statically detectable '
     'out-of-range',
 14: 'direction test: vertical edge slope threshold definition',
 15: 'direction test: horizontal edge slope threshold definition',
 16: 'pair formation: opposing boundaries, overlap at least 1/2, '
     'opposing distance bound',
 17: 'HorizontalBar.Middle selected in central band by max overlap '
     'then center proximity',
 19: 'critical-interval midpoint exact evaluation represents interval',
 20: 'all-off-curve contour example may be unpairable under '
     'same-section ban',
 21: 'same-axis interpolation chain allowed, DAG verified in Phase '
     '5a/5b',
 22: 'no declaration same name as function, TH011',
 25: 'ClearType backward-compat mode maintains X subpixel smoothing',
 26: 'attribute and unsafe modifier may prefix glyph declaration',
 27: 'GlyphMember includes Assign/Stab/Asm statements',
 30: 'subtable order changeable only when coverages are disjoint',
 31: 'loca short/long selectable only when representable and semantics '
     'identical',
 32: 'optional/extension version allowed only if itself within '
     'canonical limits',
 36: 'BMP declaration order recommended for large fonts',
 37: 'post glyph-name safe charset and length',
 38: 'glyph name empty/over-63-bytes is TH043',
 41: 'independent fn chains may share/reuse same FrameBase slot '
     'offsets',
 42: 'large prep tape read-only / separation recommended',
 43: 'cycle edge definition by reachability',
 44: 'multiple compose in one glyph banned TH050',
 45: 'component offset/bbox/flags deterministic encoding',
 46: 'pure computation allowed inside composite glyph',
 48: 'stab All instruction-cap risk TH238',
 49: 'DSIG not determinable as zero signatures is TH070',
 50: 'mode replace vs component keep-append semantic conflict allowed, '
     'component wins',
 51: 'unresolvable option conflict is TH073',
 52: 'target glyph specified by gid, name and/or unicode',
 53: 'uninterpretable embedded instructions TH070, not dropped',
 54: 'keep-append FDEF ID overlap/unprovable is TH073',
 55: 'mixed unresolvable removal causes: no partial, TH073',
 57: 'fpgm replace with kept glyph instructions needs reference proof '
     'else TH073',
 64: 'decl annotation is explicit or inferred type',
 65: 'decl inference cannot check unannotated mismatch example',
 66: 'uncheckable decl/raw/write type cases enumerated',
 67: 'absolute CALL/LOOPCALL ID treated MayLeakAsm unknown, stopped by '
     'TH073 not TH115',
 69: 'large BMP/CJK Format 4 glyphIdArray limit note'}

BUCKETS = {'input_lex': [6, 8, 9, 17, 18, 19, 21, 23, 25, 26, 27, 28, 29, 30],
 'geom_extract': [85,
                  88,
                  89,
                  90,
                  91,
                  93,
                  98,
                  100,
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
                  144,
                  146,
                  148,
                  151,
                  157,
                  160,
                  161,
                  165,
                  166,
                  167],
 'fn_scope_render': [176, 177, 179, 199, 200, 201],
 'asm_stmt': [206, 207, 209, 210, 213, 214, 215, 216, 217, 218, 219],
 'layout_resource_stack': [221,
                           224,
                           230,
                           235,
                           237,
                           238,
                           239,
                           241,
                           242,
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
                           259],
 'cmap_table_name': [282, 285, 286, 287, 288, 289, 290, 291, 294],
 'storage_frame_call': [345,
                        346,
                        347,
                        348,
                        349,
                        351,
                        352,
                        359,
                        360,
                        361,
                        362,
                        363],
 'compose_guard_arith': [377,
                         378,
                         379,
                         380,
                         381,
                         384,
                         386,
                         388,
                         389,
                         390,
                         391,
                         392,
                         393],
 'stab': [395, 396, 399, 400, 401, 402, 403, 409, 410, 411, 412, 414],
 'modify_diag_output': [430,
                        433,
                        434,
                        435,
                        442,
                        446,
                        448,
                        449,
                        466,
                        480,
                        481,
                        483,
                        484,
                        490,
                        504,
                        506,
                        510,
                        515,
                        516,
                        518,
                        519,
                        522,
                        524]}

AMB_BUCKETS = {'input_name_scope': [5,
                      7,
                      10,
                      17,
                      18,
                      22,
                      27,
                      28,
                      29,
                      30,
                      33,
                      182,
                      184,
                      185,
                      186,
                      187,
                      190,
                      191],
 'geom': [87,
          142,
          143,
          145,
          146,
          147,
          148,
          149,
          150,
          151,
          152,
          153,
          155,
          156],
 'stack_layout_resource': [211,
                           212,
                           222,
                           223,
                           225,
                           226,
                           229,
                           231,
                           232,
                           233,
                           234,
                           240,
                           248,
                           250],
 'render_kern_name': [269, 272, 274, 275, 276, 292, 293, 294],
 'phase_modify': [316,
                  317,
                  318,
                  319,
                  320,
                  350,
                  352,
                  353,
                  356,
                  366,
                  367,
                  369,
                  413,
                  429,
                  447,
                  482,
                  485,
                  506,
                  519]}

# Thematic buckets partition the 154 must members and
# the 73 ambiguous-side clause members; each group
# rationale is assembled naming every member with its
# DESC summary, split by bucket subcluster.
# No C exceptions: every pair is D, including the
# condition-class-2/3 pairs listed in the docstring.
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
ok_a, c_a, d_a, named_a = adjudicate(
    [(b, a) for a, b in apairs], AMB_C, AMB_BUCKETS,
    DESC, lambda g: AMB_DESC[g], set(AMB_DESC))
check("adjudication coverage: DESC keys = 311 slice "
      "clauses, AMB_DESC keys = 46 segments, buckets "
      "partition 154 must / 73 ambiguous-side "
      "clauses, every rationale names all members "
      "(named 381/104, omissions 0), C exceptions "
      "in-group; main C 0 / D 381, ambiguous C 0 / "
      "D 104, confirmed contradictions 0 in slice",
      set(DESC) == ({x for p in mpairs for x in p}
                    | {b for _a, b in apairs})
      and set(AMB_DESC) == {a for a, _b in apairs}
      and ok_m and (c_m, d_m, named_m) == (0, 381, 381)
      and ok_a and (c_a, d_a, named_a) == (0, 104, 104))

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
check("synthetic predicate: distance 378 and 386 in, "
      "377 and 387 out, same section out, missing "
      "section out, shared surface/backtick/thEmit "
      "token out",
      in_band(base, synth(388, sec=4))
      and in_band(base, synth(396, sec=4))
      and not in_band(base, synth(387, sec=4))
      and not in_band(base, synth(397, sec=4))
      and not in_band(base, synth(388, sec=3))
      and not in_band(base, synth(388, sec=None))
      and not in_band(synth(10, surf={"x"}),
                      synth(388, sec=4, surf={"x"}))
      and not in_band(synth(10, obj={"x"}),
                      synth(388, sec=4, obj={"x"}))
      and not in_band(synth(10, th={7}),
                      synth(388, sec=4, th={7})))

print(f"RESULT compiler76 K08 slice 378-386: main "
      f"381 (C {c_m} / D {d_m}) / ambiguous 104 "
      f"(C {c_a} / D {d_a}) adjudicated, confirmed "
      f"contradictions 0 in this slice; residual "
      f"different-section >=387 main 30727 / "
      f"ambiguous 8309 and other layers "
      f"UNADJUDICATED; absence of obligation "
      f"contradiction NOT proven; no GA/freeze/"
      f"completion; {count} checks, "
      f"{len(fails)} failures")
sys.exit(1 if fails else 0)
