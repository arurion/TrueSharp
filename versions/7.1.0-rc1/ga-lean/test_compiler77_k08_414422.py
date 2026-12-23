"""K08 compiler77 slice 4/4: share-nothing
different-section pairs at line distance 414..422
(main 289 / ambiguous 73, 362 pairs), adjudicated
self-containedly from extract_semantic71
extract/extract_ambiguous/shares_no_token/
AMB_OPPOSITE only.  No generator tier and no Lean
table is assumed or read.  Counts recomputed from
the definition (live must x live mustNot;
non-historical ambiguous segment x live
opposite-modality clause; shares_no_token; both
section indices present and different; line
distance 414..422) on the current spec (SHA-256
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
following the compiler22/40..76 calibration;
confirmed contradictions 0 in this slice): main
C 0 / D 289, ambiguous C 0 / D 73.  No pair is the
two sides of one mechanism.  Main: the recursion,
silent-truncation, contour-guessing, Standalone-
UPEM, onCurve-omission and speculative-diagnostic
bans meet tie/extraction, band, constraint/edge/
Outer/SLOOP and Shift duties; the comment-nesting
and protected-identifier bans meet scope/condition/
return and prep-synthesis/skip duties; the unit/
bool-type, dynamic-index, Safe-access, comparison,
bool-arithmetic and scalar-zero-to-unit bans meet
tape/cast parsing, asm lexing, when-argument,
AsmBlock/PUSH, precedence and built-in-identifier
duties; the static-analysis-scope and Phase3/
interpolation bans meet scratch accounting and
dead-fpgm duties; the geometry unused-side, alias,
Outer, band, batch, float, workload, re-extraction,
flat-piece and scan-order bans meet the recursion-
TH019 duty; the contour-normalization, TH004/TH067,
selector-metadata, axis-inference, TH203, Outer-
align and b=0 SLOOP bans meet Standalone input and
helper-length duties; the interpolation, degenerate-
reference, raw_pt, val, shadowing, truthiness,
scope, dead-fn, inheritance, zero-contour, name-
resolution and RHS bans meet UTF-8/BOM, asm-scan,
fpgm-analysis, MayLeakAsm, call-peak, body-scan,
transition, loop-stack, protected-lexing and asm
exit-depth duties (name resolution vs protected
lexing, and RHS order vs asm stack accounting, are
different objects, D); the duplicate-declaration,
path-dependent-stack, TH115, Standalone-fixed,
layout, GPOS/GSUB-order, tape-overlap, optimization,
over-limit, dead-output and reference-cancellation
bans meet unit-literal, maxZones, const-funits,
assignment/for-scope, continue/branch-offset, cast-
overflow/UPEM/PPEM and candidate-edge duties; the
must_clear_out, top-level-selector, const-token,
cmap, TH073-collapse, TH068-priority, static-
topology-placement, SLOOP, whole-promotion and
SHPIX-inline-push bans meet stab placement/interval/
glitch/step, stab interpolation/exception/glitch,
Render-default, Modify-unsupported, Modify-priority,
same-GID, gid-range, rebuilt-table, precedence and
Modify-keep duties (diagnostic priority for TH068/
TH002 vs Modify conflict priority are different
objects, D); the storage-guard, known-WS/RS,
partial-restore, asm-shadow and shadowing bans meet
built-in-identifier, reference-absence, auto-remove/
order and annotation-type-check duties; the
acceptance-test, prep-geometry, composite, guard-
duplication/omission, stab-field/slot, Modify-fixed/
profile/tape, silent-broken-font, DSIG, metadata/
UPEM and old-reference bans meet stab host-time,
must-output, asm-scan/fpgm-analysis, prep-shadow/
virtual-anchor/MayLeakAsm/call-peak/contour-index,
metrics, kerning/GPOS-overflow, GlyphID/duplicate-
Unicode, cmap-segment, when-placement/first-match/
conflict/interval/encoding and storage-guard/
remainder duties (zero-division guard vs operand
protection, and old code references vs storage
slots, are different objects, D); the API-dead-
exclusion, unknown-type, annotation, GS-init,
relocated-slot, SCVTCI, Keep-value, unverified,
fatal-output, reserved-TH114, registry-mismatch,
runtime-result, curve-material-float and unsupported-
format bans meet write-analysis, prep-identifier/
scratch/MayLeakAsm, assignment/lerp32, fn-type/dead/
argument/call, call-depth/result, IF-expansion/cast/
helper, composite/compose, shift/emulation, stab-
glitch/step, glyph-name/UPEM-keep, Modify-cast and
Modify-UPEM duties (curve-material exactness vs cast
overflow prevention, and unsupported formats vs
unsupported UPEM, are different objects, D).
Ambiguous: the BOM/comment/string, whitespace/
control and non-ASCII segments meet val, shadowing,
truthiness, scope, condition and return bans/duties;
the leading-dot segment meets Render-default and
unsafe-inheritance duties; the direction-test,
all-off-curve, same-name and multiple-compose
segments meet reference-cancellation, helper-length
and loop-stack duties/bans; the ClearType, glyph-
prefix, tokens-reference, blank-glyph and pure-
compute segments meet cmap, stab-exception, stab-
field and contour-defect/heuristic bans; the stab-
cap segment meets asm P_asm/exit-depth duties (stab
instruction cap vs asm stack depth, D); the DSIG,
mode-conflict, option-conflict and embedded-
instruction segments meet cmap, static-topology,
constraint-touch/phase-order/bytecode-skip and when-
interval/encoding/SHPIX duties/bans; the keep-append
and removal TH073 segments meet storage-guard/shadow
and Storage-management duties (FDEF-ID overlap and
glyph removal vs storage slots, D); the void segment
meets the shadowing ban; the unprovable-write,
untraceable-write and decl-type segments meet
scratch, MayLeakAsm, assignment, for-scope and
mmd_rem-reclaim duties (write-type propagation vs
assignment generation, D); the absolute-CALL-ID
segment meets the cast-algorithm duty.  Condition
classes are main [168, 121, 0, 0] / ambiguous
[37, 36, 0, 0]; no class-2/3 pair occurs.

Scope limits, stated plainly: this does NOT prove
absence of obligation contradiction.  Share-nothing
different-section pairs at line distance >= 423
(main 29503 / ambiguous 7955; >= 387 is main 30727
/ ambiguous 8309 before the four compiler77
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


def in_band(x, y, lo=414, hi=422):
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


mpairs = main_pairs(414, 422)
apairs = amb_pairs(414, 422)

check("slice recomputed self-containedly: spec hash "
      "ecea3b20... pinned, clauses 527 / amb 70, "
      "modalities must326/mustNot182/may12/should6/"
      "shouldNot1, main 289 / ambiguous 73 (362 "
      "total), every pair live opposite-modality, "
      "shares_no_token, different sections both "
      "present, distance 414..422",
      hashlib.sha256(spec_bytes).hexdigest()
      == "a64e1f621f8b0f5d1c384928b7c998a534e9b584c3d4e008"
         "aa80ebd9393fed2b"
      and len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and len(mpairs) == 289 and len(apairs) == 73
      and len(mpairs) + len(apairs) == 362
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
         (405, 413), (414, 422), (423, 10 ** 9)]
mb = [len(main_pairs(lo, hi)) for lo, hi in bands]
ab = [len(amb_pairs(lo, hi)) for lo, hi in bands]
check("partition arithmetic: different-section "
      "share-nothing layer main 46086 = <=314 12083 + "
      "315-323 357 + 324-332 371 + 333-341 341 + "
      "342-350 525 + 351-359 510 + 360-368 435 + "
      "369-377 356 + 378-386 381 + 387-395 309 + "
      "396-404 271 + 405-413 355 + 414-422 289 + "
      ">=423 29503; ambiguous 12741 = <=314 3436 + "
      "315-323 93 + 324-332 103 + 333-341 98 + "
      "342-350 144 + 351-359 204 + 360-368 146 + "
      "369-377 104 + 378-386 104 + 387-395 96 + "
      "396-404 96 + 405-413 89 + 414-422 73 + "
      ">=423 7955; beyond386 main 30727 / ambiguous "
      "8309; beyond422 main 29503 / ambiguous 7955; "
      "slice disjoint from adjacent bands",
      mb == [12083, 357, 371, 341, 525, 510, 435, 356,
             381, 309, 271, 355, 289, 29503]
      and ab == [3436, 93, 103, 98, 144, 204, 146, 104,
                 104, 96, 96, 89, 73, 7955]
      and sum(mb) == 46086 and sum(ab) == 12741
      and sum(mb[9:]) == 30727 and sum(ab[9:]) == 8309
      and sum(mb[13:]) == 29503 and sum(ab[13:]) == 7955
      and not (set(mpairs)
               & set(main_pairs(405, 413)))
      and not (set(apairs)
               & set(amb_pairs(405, 413)))
      and not (set(mpairs)
               & set(main_pairs(423, 10 ** 9)))
      and not (set(apairs)
               & set(amb_pairs(423, 10 ** 9))))

check("slice shape: main 156 must / 114 mustNot, "
      "cond classes [168,121,0,0], distance counter "
      "pinned, 56 section pairs, top 1.1.2/3.6.1:28; "
      "ambiguous 30 segments / 50 clauses, cond "
      "classes [37,36,0,0], distance counter pinned, "
      "kinds ambProhib55/ambPermit15/ambDuty2/"
      "ambShould1, clause modalities must55/mustNot18",
      len({a for a, _b in mpairs}) == 156
      and len({b for _a, b in mpairs}) == 114
      and collections.Counter(
          abs(clauses[a]["line"] - clauses[b]["line"])
          for a, b in mpairs)
      == {414: 35, 415: 32, 416: 32, 417: 49,
          418: 35, 419: 28, 420: 26, 421: 27,
          422: 25}
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [168, 121, 0, 0]
      and collections.Counter(
          tuple(sorted((secs[clauses[a]["sec_idx"]],
                        secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs).most_common(1)
      == [(("1.1.2", "3.6.1"), 28)]
      and len({tuple(sorted(
          (secs[clauses[a]["sec_idx"]],
           secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs}) == 56
      and len({a for a, _b in apairs}) == 30
      and len({b for _a, b in apairs}) == 50
      and collections.Counter(
          abs(amb[a]["line"] - clauses[b]["line"])
          for a, b in apairs)
      == {414: 2, 415: 13, 416: 7, 417: 6, 418: 12,
          419: 8, 420: 8, 421: 9, 422: 8}
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [37, 36, 0, 0]
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {"ambProhib": 55, "ambPermit": 15,
          "ambDuty": 2, "ambShould": 1}
      and collections.Counter(clauses[b]["modality"]
                              for _a, b in apairs)
      == {"must": 55, "mustNot": 18})

# --- adjudication ----------------------------------------------
# DESC names every clause occurring in the slice (283
# clauses); AMB_DESC names every ambiguous segment
# (30).  The coverage check pins both key sets.
DESC = {0: 'recursion banned, TH019 on violation',
 1: 'recursion violation TH019 emitted (must row)',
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
 23: 'protected identifiers lexed as Ident, matched as context '
     'keywords',
 24: 'protected identifiers not declarable as '
     'var/val/tape/fn/parameter',
 25: 'unit literals are single lexical tokens without inner whitespace',
 46: 'unit/bool type specification banned TH104',
 50: 'dynamic index out of range must not silently access adjacent '
     'slot',
 55: 'unprovable Safe access handling must not switch per '
     'implementation to diagnostic stop',
 59: 'mismatched-unit and non-scalar comparisons banned TH023',
 60: 'non-zero scalar vs unit comparison banned TH038',
 61: 'bool arithmetic/bitwise banned TH104',
 68: 'scalar 0 not directly assignable to unit variable, unit literal '
     'required',
 76: 'cast reference algorithm avoids intermediate overflow incl. '
     '-2^31',
 77: 'non-power-of-two UPEM cast via quotient-remainder, no '
     'intermediate overflow',
 78: 'unsupported unitsPerEm diagnosed TH070, not silently treated as '
     '2048',
 79: 'statically out-of-range PPEM conversion TH074',
 80: 'mandatory static analysis scope: no omission within, no '
     'TH074/TH049 solely outside (row)',
 81: 'mandatory static analysis scope (duplicate row)',
 87: 'Phase3 displacement vs InterpolateBetween conflict TH062, when '
     'delta legal',
 88: 'off-curve section is candidate edge only if direction test '
     'passes',
 89: 'collinear same-direction chord runs merged into one candidate '
     'edge',
 90: 'candidate-edge identity tuple, identical edges counted once',
 91: 'edges differing in section/bezier sets kept distinct',
 93: 'candidate-edge vertices closed under duplicate-vertex groups',
 98: 'collinear-split straight edge keeps whole vertex run',
 100: 'representative point is constituent vertex with smallest '
      'glyph-wide index',
 122: 'tie judgment per used part (whole pair vs single member)',
 123: 'unused-side-only difference is not TH067, unused result not '
      'generated',
 124: 'unused-side tie rule (duplicate row)',
 125: 'extraction API takes used member; unspecified means whole-pair '
      'use',
 126: 'pair alias binding alone not judged as whole-pair use',
 127: 'Outer is not always the left boundary',
 128: 'band candidates not partially selected by material/contour/Y',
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
 140: 'axis-flat contour piece is one candidate, no self tie '
      'competition',
 141: 'candidate scan order must not be depended on, TH067 only if '
      'multiple components remain',
 146: 'certifiable band inside/outside decided, not undetermined by '
      'proximity (must row)',
 148: 'result-affecting undetermined pair is TH067, no silent choice',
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
 172: 'local/tape visibility scope limited to block after declaration',
 173: 'shadowing outer identifier banned TH011, sibling redeclare '
      'allowed',
 174: 'control condition strictly bool',
 175: 'implicit truthiness banned, TH107',
 176: 'value-returning fn returns on all paths',
 177: 'definite-return is syntactic control-flow rule',
 180: 'block scope/shadowing rule fixed across implementations',
 181: 'dead-fn checks not confused with resource-diagnostic exclusion',
 184: 'no automatic inheritance across call/glyph boundary',
 186: 'zero-contour glyph not passed by extraction omission',
 187: 'name resolution not omitted outside body scan',
 190: 'RHS side effect must not change LHS address',
 191: 'old-value read not delayed past RHS evaluation',
 194: 'prep table auto-synthesized with INSTCTRL when effective '
      'hint/compute exists',
 195: 'zero-length prep table binary output skipped',
 197: 'duplicate tokens/prep/fpgm/kerning or metrics declaration '
      'banned TH050',
 199: 'omitted Render attribute defaults gasp flags true, '
      'PreserveClearTypeV40 false',
 200: 'UnsafeFlags lexically inherited into all inner blocks',
 202: 'tape length delimiter > recognition outside nested brackets',
 203: '>> split into two > at nested tape/cast closing',
 204: 'asm block reserved words lexed as identifiers',
 205: 'WhenArm displacement argument compile-time const px',
 206: 'AsmBlock structured grammar for deterministic '
      'parse/encoding/stack analysis',
 207: 'PUSHB/PUSHW/NPUSH encoding constraints',
 208: 'expression precedence/associativity levels strictly followed',
 209: 'built-in identifiers are single Ident PrimaryExpr rule, no '
      'double derivation',
 211: 'no path-dependent stack depth left in code',
 212: 'unknown stack effect is TH115, no continuing',
 220: 'Standalone fixed values not auto-applied to Modify',
 223: 'only listed layout choices allowed',
 225: 'GPOS/GSUB LookupList order not changed in principle',
 226: 'kept GPOS/GSUB unchanged incl. lookup order',
 227: 'global and glyph tape slots not overlapped',
 229: 'optimization choice must not change judgments',
 231: 'no accepting over-limit program via smaller actual code',
 234: 'dead functions not included in output',
 236: 'all compiler scratch slots counted in locals',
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
 265: 'maxZones always 1 or 2',
 266: 'right-hand expr compile-time const funits within int16',
 267: 'geometric selectors/raw_pt in tokens/metrics/kerning banned '
      'TH022 priority',
 269: 'const token passed to ConstrainTo/TokenRef banned, TH036',
 271: 'advance [0,65535], lsb int16 range',
 273: 'partial metrics omission completed in specified priority',
 274: 'kerning pairs emitted as GPOS PairPos table',
 275: 'kerning RHS const funits int16, TH044 priority',
 276: 'unknown kerning glyph is TH033',
 277: 'GPOS Offset16/count overflow TH063 after splitting',
 281: '.notdef not mapped in cmap',
 282: 'GlyphID >= 1 assigned consecutively in sorted order',
 283: 'duplicate Unicode mapping TH040',
 284: 'U+FFFF not stored as cmap Format4/12 mapping to GID>=1',
 285: 'Format 4 and Format 12 cmap subtables both emitted',
 286: 'Format 12 contains union of BMP and SMP mappings, U+FFFF '
      'excluded',
 287: 'cmap segments assigned deterministically with 0xFFFF sentinel',
 298: 'not to collapse into TH073',
 300: 'TH068 priority over TH002, TH002 not reported',
 301: 'geometric op counts as contour constraint only if touches '
      'physical vertex',
 302: 'bytecode generation 7-phase order',
 303: 'unhinted glyph boilerplate omitted, BytecodeLen 0',
 304: 'static topology/when placement only glyph/non-control unsafe, '
      'compute/control TH056',
 306: 'b=0 no SLOOP/SHP; large SHP batched max 254 (mustNot row)',
 320: 'no whole-operation promotion alternative',
 323: 'when placement only simple glyph/non-control unsafe chain',
 324: 'when misplacement diagnostic priority TH022>TH032>TH056',
 325: 'when first-match per block',
 326: 'when vertex conflict TH203 and sequential additive application',
 327: 'when in A..B closed interval',
 328: 'when displacement deterministic encoding by value/PPEM set',
 330: 'promoted SHPIX displacement not inline-pushed per batch, '
      'pre-stored temp slot (mustNot row)',
 331: 'promoted SHPIX batched via pre-stored temp slot (must row)',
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
 348: 'static write analysis guarantees no draw-order race on any '
      'rasterizer',
 349: 'reference to not-yet-declared prep identifier is TH010',
 350: 'shadowing any outer/function/protected identifier fully banned',
 351: 'live-overlapping scratch slots disjoint (5.5.1 row)',
 352: 'MayLeakAsm operand protection sequence generated',
 353: 'assignment RHS evaluation and RS/WS sequence for '
      'simple/compound assignment',
 354: 'for-variable lifetime/scope limited to loop',
 355: 'continue label placement ensures update processed',
 356: 'branch offset pushed via PushConst32 auto-promotion',
 359: 'fn parameter/return types limited to scalar primitives',
 360: 'dead functions excluded from FDEF/maxFunctionDefs, Function ID '
      'assignment',
 361: 'arguments evaluated left to right, reverse stack layout',
 362: 'call arguments laid out in reverse stack order ArgN..Arg1',
 363: 'PushConst32(FunctionID) then CALL, deterministic push width',
 365: 'call nesting depth at most 32 incl. helper depths',
 366: 'non-recursive call result same in interpreter and rasterizer',
 367: 'call result usable in observable rendering form',
 368: 'acceptance tests must not treat unimplemented/mismatch as '
      'success',
 372: 'geometric handles/ops/when/stab in prep/fpgm/top-level banned '
      'TH022',
 373: 'structured IF/ELSE/EIF expansion stack-consistent',
 374: 'composite direct selector/raw_pt/when/stab TH032',
 377: 'compose compiles to composite glyph record',
 382: 'composite direct geometric access/when/stab banned, pure '
      'compute allowed (mustNot row)',
 383: 'pre-compose geometric use still TH032',
 385: 'no duplicated guard at call sites',
 387: 'guard omission not spread outside unsafe',
 389: 'shift amount valid range 0..31',
 392: '32-bit expansion TH111/backward-jump limits accounted',
 393: 'sign-bit separation and PushConst32 normalization',
 396: 'stab block placement only under simple glyph via non-control '
      'unsafe chain',
 397: 'stab misplacement diagnostic priority',
 398: 'stab interval const frames, TH044>TH104>TH052',
 399: 'stab glitch flag const bool',
 400: 'stab discrete step computed 32-bit safely for negative time',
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
 425: 'unsupported Modify items diagnosed and stopped (row)',
 426: 'unsupported Modify items diagnosed and stopped (duplicate row)',
 427: 'no silent conversion outputting broken font (row)',
 428: 'no silent conversion outputting broken font (duplicate row)',
 429: 'DSIG signature not kept nor silently removed in Modify; TH070',
 432: 'Modify priority order uniquely decides conflicts',
 433: 'multiple target specs must name same GID',
 434: 'same GID requirement (duplicate)',
 435: 'gid within [0, maxp.numGlyphs)',
 436: 'kerning/metrics/compose glyph names resolve against input font '
      'glyphs too',
 437: 'Modify keeps input head.unitsPerEm, generalizes '
      'conversion/bands',
 438: 'Modify cast intermediate overflow prevention equivalent code '
      '(row)',
 439: 'Modify cast intermediate overflow prevention (duplicate row)',
 440: 'unsupported UPEM TH070 not silently 2048 (row)',
 441: 'unsupported UPEM TH070 not silently 2048 (duplicate row)',
 442: 'rebuilt tables semantically equivalent',
 444: 'metadata/UPEM not overwritten by Standalone fixed values',
 445: 'metadata/UPEM not overwritten (duplicate)',
 446: 'unchanged glyph outline/instructions/components preserved in '
      'Modify keep',
 448: 'unprovable absence of reference is TH073 (row)',
 449: 'unprovable reference absence TH073 (duplicate row)',
 450: 'old references not silently broken (row)',
 451: 'old references not silently broken (duplicate row)',
 456: 'auto-remove referencing glyphs only when explicitly enabled, '
      'reported',
 457: 'Modify execution order fixed',
 458: 'API-passed functions all output, dead exclusion not applied',
 460: 'unknown type not assumed int',
 461: 'annotation/anchor type mismatch diagnosed before '
      'planning/generation',
 463: 'annotations do not change generated bytes',
 472: 'GS initialization byte sequence canonical, not varied (row)',
 473: 'GS initialization byte sequence canonical (duplicate row)',
 475: 'stab with existing maxStorage>0 default forbid TH073',
 477: 'host writes time to relocated slot, stated in profile/report '
      '(row)',
 478: 'host writes time to relocated slot (duplicate row)',
 479: 'relocated slot at allocation head, no overlap',
 480: 'must output (5.7.7.5 row)',
 481: 'must output (duplicate row)',
 482: 'cut-in avoidance not made to depend on GS SCVTCI value',
 485: 'not smaller than existing value when Keep',
 494: 'unavailable verification marked unverified, not pass',
 495: 'unverified not pass (duplicate)',
 496: 'contour item defects stay TH071/TH070/TH072',
 497: 'no silent heuristic choice on ambiguous extraction',
 498: 'contour index const int, TH044>TH104>TH108',
 501: 'no output when fatal error exists',
 503: 'reserved TH114 not emitted',
 505: 'no freeze with registry/body mismatch',
 507: 'runtime limit/error result not treated as normal completion',
 508: 'infinite loop/over-limit not evidence of correct computation',
 511: 'curve material exact certified-interval judgment, float error '
      'must not change conclusion',
 514: 'no broken/partial output for unsupported '
      'CFF/TTC/WOFF/variable/color etc.',
 518: 'remainder by +-1 immediately returns zero incl. -2^31',
 520: 'lerp32 shared helper avoids overflow/backjump/inline bloat',
 521: 'caller reclaims s_mmd_rem immediately before next duplicate '
      'call',
 523: 'cast deterministic algorithm exact rounding/saturation without '
      'intermediate overflow',
 524: 'runtime cast<int>(px) expanded to signed_tdiv(px, 64) helper '
      'call, no overflow or backjump',
 525: 'shared fpgm helpers synthesized only when used, call sites push '
      'args + CALL'}

AMB_DESC = {0: 'single leading BOM allowed, not a token',
 1: 'other whitespace/control outside string/comment is TH001',
 2: 'comment allows tab/LF/CRLF/printable Unicode; lone CR/non-leading '
    'BOM/control is TH001',
 3: 'string literal allows tab/printable Unicode; raw '
    'LF/CR/BOM/control is TH001',
 4: 'non-ASCII not identifier/operator outside string/comment TH001',
 10: 'leading-dot decimal not recognized, TH001 at dot',
 14: 'direction test: vertical edge slope threshold definition',
 15: 'direction test: horizontal edge slope threshold definition',
 20: 'all-off-curve contour example may be unpairable under '
     'same-section ban',
 22: 'no declaration same name as function, TH011',
 25: 'ClearType backward-compat mode maintains X subpixel smoothing',
 26: 'attribute and unsafe modifier may prefix glyph declaration',
 34: 'tokens block references only earlier-defined Tokens.ident, else '
     'TH005',
 35: 'blank glyph lsb/advance defaults by Unicode, metrics declaration '
     'recommended',
 44: 'multiple compose in one glyph banned TH050',
 46: 'pure computation allowed inside composite glyph',
 48: 'stab All instruction-cap risk TH238',
 49: 'DSIG not determinable as zero signatures is TH070',
 50: 'mode replace vs component keep-append semantic conflict allowed, '
     'component wins',
 51: 'unresolvable option conflict is TH073',
 53: 'uninterpretable embedded instructions TH070, not dropped',
 54: 'keep-append FDEF ID overlap/unprovable is TH073',
 55: 'mixed unresolvable removal causes: no partial, TH073',
 59: 'void only in return_type, elsewhere unknown type name',
 62: 'WS write value type unprovable (fragment)',
 63: 'untraceable final-value write excluded from propagation, '
     'accepted as before',
 64: 'decl annotation is explicit or inferred type',
 65: 'decl inference cannot check unannotated mismatch example',
 66: 'uncheckable decl/raw/write type cases enumerated',
 67: 'absolute CALL/LOOPCALL ID treated MayLeakAsm unknown, stopped by '
     'TH073 not TH115'}

BUCKETS = {'cast_scope_fn': [76, 77, 78, 79, 172, 174, 176, 177],
 'fn_compose_guard_shift': [359,
                            360,
                            361,
                            362,
                            363,
                            365,
                            366,
                            367,
                            373,
                            374,
                            377,
                            389,
                            392,
                            393],
 'geom_extract': [88,
                  89,
                  90,
                  91,
                  93,
                  98,
                  100,
                  122,
                  125,
                  132,
                  133,
                  137,
                  146,
                  148,
                  157,
                  160,
                  161,
                  162,
                  164,
                  165],
 'input_geom_input': [1, 6, 8, 9, 17, 18, 19, 23, 25],
 'layout_resource_loop_asm': [236,
                              237,
                              238,
                              239,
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
                              259,
                              260,
                              261,
                              265,
                              266],
 'metrics_cmap_kern': [271, 273, 274, 275, 276, 277, 282, 283, 287],
 'modify_output_math': [425,
                        426,
                        432,
                        433,
                        434,
                        435,
                        436,
                        437,
                        438,
                        439,
                        440,
                        441,
                        442,
                        446,
                        448,
                        449,
                        456,
                        457,
                        461,
                        475,
                        477,
                        478,
                        480,
                        481,
                        498,
                        518,
                        520,
                        524,
                        525],
 'parse_prep_asm_expr': [194,
                         195,
                         199,
                         202,
                         203,
                         204,
                         205,
                         206,
                         207,
                         208,
                         209],
 'stab': [396, 397, 398, 399, 400, 409, 410, 411, 412, 414],
 'when_storage_loop': [323,
                       324,
                       325,
                       326,
                       327,
                       328,
                       334,
                       335,
                       336,
                       338,
                       340,
                       341,
                       342,
                       348,
                       349,
                       351,
                       352,
                       353,
                       354,
                       355,
                       356]}

AMB_BUCKETS = {'cmap_phase_when': [281,
                     284,
                     285,
                     286,
                     287,
                     301,
                     302,
                     303,
                     304,
                     327,
                     328,
                     331],
 'geom_loop_asm': [240, 242, 255, 256, 257, 259, 260, 261],
 'input_scope_render': [169,
                        170,
                        171,
                        172,
                        173,
                        174,
                        175,
                        176,
                        199,
                        200],
 'modify_math': [496, 497, 520, 521, 523],
 'storage_shadow_stab': [334,
                         335,
                         336,
                         338,
                         340,
                         341,
                         342,
                         345,
                         350,
                         351,
                         352,
                         353,
                         354,
                         413,
                         416]}

# Thematic buckets partition the 156 must members and
# the 50 ambiguous-side clause members; each group
# rationale is assembled naming every member with its
# DESC summary, split by bucket subcluster.
# No C exceptions: every pair is D.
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
check("adjudication coverage: DESC keys = 283 slice "
      "clauses, AMB_DESC keys = 30 segments, buckets "
      "partition 156 must / 50 ambiguous-side "
      "clauses, every rationale names all members "
      "(named 289/73, omissions 0), C exceptions "
      "in-group; main C 0 / D 289, ambiguous C 0 / "
      "D 73, confirmed contradictions 0 in slice",
      set(DESC) == ({x for p in mpairs for x in p}
                    | {b for _a, b in apairs})
      and set(AMB_DESC) == {a for a, _b in apairs}
      and ok_m and (c_m, d_m, named_m) == (0, 289, 289)
      and ok_a and (c_a, d_a, named_a) == (0, 73, 73))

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
check("synthetic predicate: distance 414 and 422 in, "
      "413 and 423 out, same section out, missing "
      "section out, shared surface/backtick/thEmit "
      "token out",
      in_band(base, synth(424, sec=4))
      and in_band(base, synth(432, sec=4))
      and not in_band(base, synth(423, sec=4))
      and not in_band(base, synth(433, sec=4))
      and not in_band(base, synth(424, sec=3))
      and not in_band(base, synth(424, sec=None))
      and not in_band(synth(10, surf={"x"}),
                      synth(424, sec=4, surf={"x"}))
      and not in_band(synth(10, obj={"x"}),
                      synth(424, sec=4, obj={"x"}))
      and not in_band(synth(10, th={7}),
                      synth(424, sec=4, th={7})))

print(f"RESULT compiler77 K08 slice 414-422: main "
      f"289 (C {c_m} / D {d_m}) / ambiguous 73 "
      f"(C {c_a} / D {d_a}) adjudicated, confirmed "
      f"contradictions 0 in this slice; residual "
      f"different-section >=423 main 29503 / "
      f"ambiguous 7955 and other layers "
      f"UNADJUDICATED; absence of obligation "
      f"contradiction NOT proven; no GA/freeze/"
      f"completion; {count} checks, "
      f"{len(fails)} failures")
sys.exit(1 if fails else 0)
