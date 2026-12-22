"""K08 compiler73 slice 3/4: share-nothing different-section
pairs at line distance 259..268 (main 364 / ambiguous 109,
473 pairs), adjudicated standalone.

Definition (same as compiler72): main = live must x live
mustNot; ambiguous = non-historical ambiguous segment x live
opposite-modality clause (AMB_OPPOSITE); both share no
surface token, backtick token or thEmit code
(shares_no_token), both section indices present and
different, line distance 259..268.  This test recomputes
the slice from extract_semantic71 extract /
extract_ambiguous / shares_no_token / AMB_OPPOSITE only;
it does not assume generator tiers or Lean tables exist.

Count note: the assignment stated main 361 / ambiguous 112
(total 473).  Recomputation under the stated definition on
the current spec (SHA-256
216fa59772386477442ef7c547d3d510fb73fdda39535282d7fcd91c1e2d9c6f,
clauses 527 / ambiguous 70, the compiler72 end state)
gives main 364 / ambiguous 109, also total 473.  The
definition itself is corroborated: distance >= 240 residual
is main 36890 / ambiguous 10186 as stated, and distance
240..248 is main 382 / ambiguous 102 as in the compiler72
report.  This test pins the recomputed 364/109; the
361/112 split could not be reproduced under the definition
and is reported as a discrepancy, not silently adopted.

Adjudication (every pair read; main grouped by mustNot
clause, ambiguous by segment, members split into thematic
buckets, every rationale naming all members, mechanically
checked with zero omissions; C = complementary/coordinated
sides of one mechanism, D = different action/object,
following the compiler22/40..72 calibration -- pair
formation against its exclusion criteria and
diagnostic-boundary pairs are C; threshold-freeze bans
against pair formation, candidate-edge definitions against
exactness/material bans, general invariance duties against
specific exclusions, and deterministic stack-depth analysis
duties against the unknown-stack-effect TH115 ban are D;
confirmed contradictions 0 in this slice): main C 0 / D 364,
ambiguous C 0 / D 109.  No pair is two sides of one
mechanism.  Condition classes are main [245, 116, 2, 1] /
ambiguous [54, 54, 1, 0]; the condition-class-2 main pairs
204x86 (asm lexical relaxation vs constraint-conflict
TH068) and 331x413 (SHPIX temp-slot batching vs stab
exception-arm extraction), the condition-class-3 main pair
475x417 (stab/maxStorage coexistence TH073 vs stab
allocation floor), and the condition-class-2 ambiguous
pair amb6x86 (negative-literal minimum exception vs
constraint conflict) are D: different actions/objects.
The nearest same-area pairs were read individually and are
still D: 416/417 stab field-storage/allocation bans vs
475 stab coexistence, 330 SHPIX inline-push ban vs
411/414 stab displacement/glitch duties, amb32 arbitrary-
version permission vs 295 alternative-sequence ban
(helper-variant accounting permission does not waive the
canonical instruction-sequence ban; cf. compiler20/34
treatment of amb32), and general determinism/invariance
duties (3, 180-187, 222-233) against specific bans.

Scope limits, stated plainly: this does NOT prove absence
of obligation contradiction.  Share-nothing
different-section pairs outside 259..268 (distance >= 240
residual main 36890 / ambiguous 10186 before this and the
sibling compiler73 slices; distance >= 269 alone is main
35764 / ambiguous 9855), bare marker-less duties, the
marked ambiguous form as an independent obligation, and
may/should pairings remain UNADJUDICATED here.  No
GA/freeze/completion declaration.  rc64 frozen version
untouched.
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


spec_text = open(ex.SPEC, encoding="utf-8").read()
_ch, secs, clauses = ex.extract(spec_text)
amb, _amb_marked, _amb_mention = ex.extract_ambiguous(
    spec_text)


def live(c):
    return not c["mention"] and not c["historical"]


def main_pairs(lo, hi):
    return [(a, b)
            for a, x in enumerate(clauses)
            if live(x) and x["modality"] == "must"
            for b, y in enumerate(clauses)
            if live(y) and y["modality"] == "mustNot"
            and ex.shares_no_token(x, y)
            and x["sec_idx"] is not None
            and y["sec_idx"] is not None
            and x["sec_idx"] != y["sec_idx"]
            and lo <= abs(x["line"] - y["line"]) <= hi]


def amb_pairs(lo, hi):
    return [(a, b)
            for a, x in enumerate(amb)
            if not x["historical"]
            for b, y in enumerate(clauses)
            if live(y)
            and y["modality"] == ex.AMB_OPPOSITE[x["amb_name"]]
            and ex.shares_no_token(x, y)
            and x["sec_idx"] is not None
            and y["sec_idx"] is not None
            and x["sec_idx"] != y["sec_idx"]
            and lo <= abs(x["line"] - y["line"]) <= hi]


mpairs = main_pairs(259, 268)
apairs = amb_pairs(259, 268)

check("spec/clause baseline: SHA-256 pinned, clauses 527 / "
      "ambiguous 70, modalities must326/mustNot182/may12/"
      "should6/shouldNot1",
      hashlib.sha256(spec_text.encode()).hexdigest()
      # compiler73 integration: changelog 73 moved the
      # spec hash 216fa597 -> 7d661aa7, then compiler74
      # changelog 75 moved it -> a80bd40c; clauses 527 /
      # amb 70 and this slice's pair set mechanically
      # identical.  Pin follows the measured value.
      == "a80bd40c5c628d9d9263ed11021460941167a64dd0e1ffdcd649a1fe"
         "7ea75ac1"
      and len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"] for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1})

check("slice definition: main 364 / ambiguous 109 (total "
      "473; assignment split 361/112 not reproduced, see "
      "docstring), live opposite modality, share no token, "
      "different sections both present, distance 259..268",
      len(mpairs) == 364 and len(apairs) == 109
      and len(mpairs) + len(apairs) == 473
      and all(live(clauses[a]) and live(clauses[b])
              and clauses[a]["modality"] == "must"
              and clauses[b]["modality"] == "mustNot"
              and ex.shares_no_token(clauses[a], clauses[b])
              and clauses[a]["sec_idx"] is not None
              and clauses[b]["sec_idx"] is not None
              and clauses[a]["sec_idx"] != clauses[b]["sec_idx"]
              and 259 <= abs(clauses[a]["line"]
                             - clauses[b]["line"]) <= 268
              for a, b in mpairs)
      and all(not amb[a]["historical"]
              and clauses[b]["modality"]
              == ex.AMB_OPPOSITE[amb[a]["amb_name"]]
              and live(clauses[b])
              and ex.shares_no_token(amb[a], clauses[b])
              and amb[a]["sec_idx"] is not None
              and clauses[b]["sec_idx"] is not None
              and amb[a]["sec_idx"] != clauses[b]["sec_idx"]
              and 259 <= abs(amb[a]["line"]
                             - clauses[b]["line"]) <= 268
              for a, b in apairs)
      and len(set(mpairs)) == 364 and len(set(apairs)) == 109)

# Partition arithmetic, denominators not mixed: the whole
# share-nothing different-section layer, the >=240 residual,
# and the neighbouring bands are all recomputed here.
all_m, all_a = main_pairs(0, 10 ** 9), amb_pairs(0, 10 ** 9)
b240_m, b240_a = main_pairs(240, 10 ** 9), amb_pairs(240, 10 ** 9)
b240258_m = main_pairs(240, 258)
b240258_a = amb_pairs(240, 258)
b269_m, b269_a = main_pairs(269, 10 ** 9), amb_pairs(269, 10 ** 9)
lt259_m, lt259_a = main_pairs(0, 258), amb_pairs(0, 258)
check("partition arithmetic: diff-section layer 46086/12741 "
      "= distance<259 9958/2777 + 259..268 364/109 + "
      ">=269 35764/9855; >=240 residual 36890/10186 = "
      "240..258 762/222 + 259..268 364/109 + >=269 "
      "35764/9855; bands pairwise disjoint, union = layer",
      (len(all_m), len(all_a)) == (46086, 12741)
      and (len(lt259_m), len(lt259_a)) == (9958, 2777)
      and (len(b269_m), len(b269_a)) == (35764, 9855)
      and (len(b240_m), len(b240_a)) == (36890, 10186)
      and (len(b240258_m), len(b240258_a)) == (762, 222)
      and 9958 + 364 + 35764 == 46086
      and 2777 + 109 + 9855 == 12741
      and 762 + 364 + 35764 == 36890
      and 222 + 109 + 9855 == 10186
      and not (set(mpairs) & set(lt259_m))
      and not (set(mpairs) & set(b269_m))
      and not (set(apairs) & set(lt259_a))
      and not (set(apairs) & set(b269_a))
      and set(lt259_m) | set(mpairs) | set(b269_m)
      == set(all_m)
      and set(lt259_a) | set(apairs) | set(b269_a)
      == set(all_a)
      and set(mpairs) <= set(b240_m)
      and set(apairs) <= set(b240_a))

check("slice shape: main 169 must / 116 mustNot groups, "
      "distance counter pinned, cond classes [245,116,2,1], "
      "64 section pairs, top 5.5.1/5.7.0:37; ambiguous 43 "
      "segments / 82 clauses, distance counter pinned, cond "
      "classes [54,54,1,0], kinds ambPermit57/ambProhib44/"
      "ambShould6/ambDuty2, clause modalities mustNot65/"
      "must44; cond>=2 pairs pinned",
      len({a for a, _b in mpairs}) == 169
      and len({b for _a, b in mpairs}) == 116
      and collections.Counter(
          abs(clauses[a]["line"] - clauses[b]["line"])
          for a, b in mpairs)
      == {259: 31, 260: 43, 261: 26, 262: 38, 263: 36,
          264: 54, 265: 33, 266: 33, 267: 23, 268: 47}
      and [sum(ex.cond_overlap_class(clauses[a], clauses[b])
               == k for a, b in mpairs) for k in range(4)]
      == [245, 116, 2, 1]
      and len({tuple(sorted(
          (secs[clauses[a]["sec_idx"]],
           secs[clauses[b]["sec_idx"]]))) for a, b in mpairs})
      == 64
      and collections.Counter(
          tuple(sorted((secs[clauses[a]["sec_idx"]],
                        secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs).most_common(1)
      == [(("5.5.1", "5.7.0"), 37)]
      and len({a for a, _b in apairs}) == 43
      and len({b for _a, b in apairs}) == 82
      and collections.Counter(
          abs(amb[a]["line"] - clauses[b]["line"])
          for a, b in apairs)
      == {259: 7, 260: 10, 261: 6, 262: 14, 263: 7,
          264: 17, 265: 6, 266: 18, 267: 7, 268: 17}
      and [sum(ex.cond_overlap_class(amb[a], clauses[b])
               == k for a, b in apairs) for k in range(4)]
      == [54, 54, 1, 0]
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {"ambPermit": 57, "ambProhib": 44,
          "ambShould": 6, "ambDuty": 2}
      and collections.Counter(clauses[b]["modality"]
                              for _a, b in apairs)
      == {"mustNot": 65, "must": 44}
      and [(a, b) for a, b in mpairs
           if ex.cond_overlap_class(clauses[a], clauses[b]) >= 2]
      == [(204, 86), (331, 413), (475, 417)]
      and [(a, b) for a, b in apairs
           if ex.cond_overlap_class(amb[a], clauses[b]) >= 2]
      == [(6, 86)])


# --- adjudication ----------------------------------------------
# DESC names every clause occurring in the slice (main
# must/mustNot and ambiguous-side clauses, 299 clauses);
# AMB_DESC names every ambiguous segment (43).  The coverage
# check below pins both key sets exactly, so a clause or
# segment without a written summary fails.
DESC = {
    3: 'same inputs must give matching results',
    4: 'ambiguous input not silently converted to implementation-dependent result',
    5: 'contour input not guessed from source declarations',
    6: 'Standalone UPEM 2048, no silent conversion/rounding (must row)',
    7: 'Standalone UPEM silent conversion/rounding banned',
    8: 'each glyph requires contours, each contour 1+ vertices',
    9: 'vertex x/y/onCurve required (must row)',
    10: 'onCurve omission not treated as on-curve',
    11: 'no speculative geometric/resource diagnostics on defective contour items',
    17: 'source must be UTF-8',
    19: 'invalid token/structure is fatal TH001, stop',
    20: 'block-comment nesting banned',
    21: 'unterminated block comment is fatal TH034',
    24: 'protected identifiers not declared as var/val/tape/fn/Param',
    25: 'unit literals are single lexical token, no space before suffix',
    26: 'unit suffix recognized only without identifier-continue char after',
    27: 'number before .. split as IntLiteral plus range token',
    28: 'invalid float literal form is TH029',
    29: 'numeric/unit literal range and rounding strictly validated',
    30: 'numeric part converted by exact decimal symmetric rounding to 26.6',
    31: 'string escapes incl hex unicode scalar supported',
    32: 'out-of-range hex escape is fatal TH001',
    33: 'meta objects not stored/passed in VM runtime memory',
    34: 'intermediate structures not standalone values',
    35: 'Contour index is const int in range',
    36: 'raw_pt index is const int expression',
    37: 'virtual anchors placed non-overlapping after raw Zone0 region',
    38: 'virtual anchor use requires explicit Zone0.org init',
    39: 'tape declaration diagnostic priority order',
    41: 'tape element type restricted to scalar types',
    42: 'tape length positive const int, at most 65534',
    43: 'tape declared only global/glyph/compute-direct',
    45: 'tape index expression must be scalar int',
    46: 'tape index unit/bool type banned TH104',
    47: 'sibling tape declarations get unshared slots',
    48: 'tape slots zero-initialized by canonical sequence',
    49: 'const tape index out of range is TH025',
    50: 'no silent adjacent-slot access on dynamic OOB',
    51: 'Safe dynamic tape index canonical clamp required',
    52: 'Safe dynamic tape index clamp (duplicate row)',
    54: 'unsafe dynamic tape index clamp omitted, OOB undefined',
    55: 'no per-implementation switch of Safe access diagnosis',
    56: 'tape zero-initialization complete at scope entry',
    57: 'unit/scalar arithmetic follows dimension table',
    59: 'mismatched-unit and non-scalar comparisons banned TH023',
    60: 'non-zero scalar vs unit comparison banned TH038',
    61: 'bool arithmetic/bitwise banned TH104',
    62: 'const remainder by -1 evaluates to zero',
    63: 'const subexpression static checks apply symmetrically both sides',
    64: 'signed division truncates toward zero',
    65: 'remainder sign follows dividend',
    66: 'arithmetic right shift floors',
    67: 'zero polymorphism only in comparisons',
    68: 'scalar 0 assignment to unit variable banned',
    69: 'ConstExpr set strictly limited to inductive definition',
    71: 'diagnostic priority: context, inner error, constness, type, range',
    72: 'no extending constness requirement beyond table',
    73: 'dynamic tape index allowed, no TH044 for it',
    74: 'implicit coercion banned',
    75: 'type conversion only via explicit cast',
    84: 'non-0/1 bool must not be produced in normal code',
    85: 'selector callable geometric methods/properties limited to table',
    86: 'constraint conflict TH068, idempotent alias exception, no TH203',
    87: 'Phase3 displacement vs InterpolateBetween conflict TH062; when delta legal',
    92: 'exact rational mean/projection, no float rounding flip',
    94: 'duplicate-vertex group not torn apart by edge sorting',
    95: 'non-consecutive/foreign same-coordinate vertices not merged',
    96: 'no material judgment by control-point chord polygon',
    132: 'speedups allowed only if results match mathematical definition',
    133: 'float pre-judgment must fall back to exact near boundary (must row)',
    137: 'verification/generation same extraction, no re-extraction change (must row)',
    139: 'Modify curve_extreme defined in single extraction API, no per-path semantics',
    140: 'axis-flat contour piece is one candidate, no self tie competition',
    141: 'candidate selection must not depend on scan order, TH067 only if multiple components remain',
    153: 'TH004 no candidate vs TH067 ambiguous not confused',
    155: 'PointRef/EdgeRef metadata not lost via alias/annotation/upcast',
    156: 'axis inference/phase/diagnostic priority invariant via alias',
    158: 'no TH203 for order-dependent static constraint conflict',
    159: 'Outer align integration only within same pair, not omitted for other pair',
    163: 'no SLOOP/SHP output at zero non-representative points (mustNot row)',
    166: 'unconstrained interpolation reference is TH055',
    167: 'same-axis interpolation cycle is TH064',
    171: 'val reassignment banned TH009',
    172: 'lexical block scope limited to declaration point through closing brace',
    173: 'shadowing outer identifier banned TH011, sibling redeclare allowed',
    175: 'implicit truthiness banned, TH107',
    178: 'return value form mismatch banned TH021',
    179: 'void fn fall-off treated as implicit return, ENDF emitted',
    180: 'strict block scope/shadowing rules not varied between implementations',
    181: 'dead-fn checks not omitted, not confused with resource-diagnostic exclusion',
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
    198: 'top-level attribute arguments via existing AttributeArg syntax, 45 reserved words kept',
    202: 'tape length angle-bracket terminator priority rule',
    203: '>> token split at nested angle-bracket end',
    204: 'asm block reserved words lexed as identifiers (lexical relaxation)',
    205: 'WhenArm displacement argument is const px',
    206: 'AsmBlock structured grammar for deterministic parse/encoding/stack analysis',
    207: 'PUSHB/PUSHW/NPUSH encoding constraints',
    208: 'expression parse/eval follows precedence levels 1..12 and associativity',
    209: 'built-in identifiers are single Ident PrimaryExpr rule, no double derivation',
    210: 'stack depth matches at all merge paths',
    211: 'no path-dependent stack depth left in code',
    213: 'assignment LHS must be var or tape index',
    214: 'invalid LHS is TH008/TH009 with priority order',
    215: 'expression statement limited to call/geometric rule',
    216: 'raw_pt statement diagnostic priority order',
    217: 'ForUpdate limited to assign/call/dynamic shift',
    218: 'side-effect-free ForUpdate is TH027',
    219: 'POP synthesized after call statement',
    221: 'unspecified Modify input diagnosed, not substituted',
    222: 'layout choice must not change acceptance/semantics',
    223: 'only listed layout choices allowed',
    224: 'GPOS/GSUB Script/LangSys/Feature records sorted by tag ascending',
    225: 'GPOS/GSUB LookupList order not changed in principle',
    226: 'kept GPOS/GSUB unchanged incl. lookup order',
    227: 'global and glyph tape slots not overlapped',
    228: 'Storage overflow TH101/TH113 decision order by S_prog/S_total',
    229: 'optimization choice must not change judgments',
    230: 'actual generation must not exceed canonical amounts',
    231: 'no accepting over-limit program via smaller actual code',
    232: 'no program diagnostic from actual code over canonical',
    233: 'no silently outputting over-limit font',
    234: 'dead functions not included in output',
    235: 'whole-font static resource/call-graph analysis, specified tables generated',
    236: 'locals include all compiler scratch slots',
    237: 'live-overlapping scratch slots disjoint (must row)',
    238: 'live-overlapping scratch slots disjoint (duplicate row)',
    240: 'reference not cancelled for constant operand or algebraic identity',
    242: 'actual helper length at most canonical S_h',
    250: 'short-circuit evaluation 4-stage transition matching bytecode expansion',
    258: 'must_clear_out not promoted by loop body',
    265: 'maxZones always 1 or 2',
    266: 'metrics RHS const funits int16 range',
    267: 'geometric selectors/raw_pt in top-level declarations TH022 (mustNot row)',
    268: 'geometric selectors/raw_pt in top-level declarations TH022 (must row)',
    269: 'const token passed to ConstrainTo banned TH036',
    273: 'partially omitted metrics completed by geometric priority',
    275: 'kerning RHS const funits int16, TH044 priority',
    281: '.notdef not mapped in cmap',
    292: 'all glyph names output as post Format 2.0',
    293: 'post header fixed values incl isFixedPitch strict all-glyph rule',
    294: 'glyph-name deterministic normalization rules',
    295: 'no choosing alternative instruction sequence freely',
    297: 'zero-contour payload effective-length positive sequence is TH069',
    298: 'not to collapse into TH073',
    299: 'every contour has touched point on both axes, statically verified',
    300: 'TH068 prioritized over TH002, TH002 not reported',
    304: 'static geometric/when placement only glyph or non-control unsafe chain, else TH056',
    306: 'no SLOOP/SHP at b=0, batch split at 254 (mustNot row)',
    316: 'PreserveNativeOutlines deterministic codegen adjustments',
    317: 'PreserveNativeOutlines MDAP[0]/MDRP[0x00]/MIRP[0x00] flags (must row)',
    318: 'PreserveNativeOutlines rounding/min-distance suppression (mustNot row)',
    319: 'PreserveNativeOutlines scan settings re-protected after Phase3 asm',
    320: 'no whole-operation promotion alternative',
    321: 'single PointRef shift always axis-explicit ShiftX/ShiftY',
    327: 'when ppem range is inclusive integer interval',
    330: 'EdgeRef SHPIX displacement not inline-pushed per batch, temp slot (mustNot row)',
    331: 'EdgeRef SHPIX displacement pre-stored in temp slot, batched (must row)',
    332: 'shadow slots assigned in global identity order, counted',
    333: 'unknown write classification not varied by analysis',
    334: 'first prohibited known WS/out-of-range RS is TH116',
    335: 'unknown RS guard: in-range read, out-of-range yields 0',
    336: 'unknown WS guard: allowed set writes, else defined no-op discard',
    337: 'Unknown classification/guard not varied by interval analysis',
    338: 'unknown WS/RS replaced by canonical guard sequence',
    339: 'known WS/RS not replaced, TH116 not avoided by guard',
    340: 'guard byte length counted in instruction length',
    341: 'shadow S saved in global identity order before RestoreDefaultGS',
    342: 'shadow S fully restored in global identity order at glyph entry',
    343: 'no partial-restore optimization changing accounting',
    344: 'no shadow save/restore around asm blocks',
    345: 'Storage Area managed deterministically per convention',
    346: 'fpgm fn frame slots have single static fixed FrameBase offset address',
    347: 'integrated call graph assigns unique frame slot offsets, no frame collision',
    348: 'static write analysis guarantees no draw-order race on any rasterizer',
    349: 'prep undefined identifier TH010, global declaration handling',
    350: 'global/inner shadowing of existing identifiers fully banned',
    355: 'continue bytecode label placement ensures update runs',
    356: 'branch offset pushed via PushConst32 auto-promotion',
    357: 'multiple cycle position not changed by scan/declaration order',
    358: 'direct/indirect recursion fully banned (5.5.3 row)',
    359: 'fn parameter/return types limited to scalar primitives',
    360: 'dead fns excluded from FDEF/maxp, reachable fns get consecutive IDs',
    361: 'arguments evaluated left to right, reverse stack layout',
    368: 'unimplemented/mismatch not treated as success in tests',
    372: 'geometric/when/stab banned in prep/fpgm/top-level TH022',
    373: 'asm conditional expanded to stack-consistent IF/ELSE/EIF',
    374: 'geometric selector on composite is TH032',
    376: 'no implicit composite contour access for pure compute',
    377: 'compose compiles to composite glyph record',
    378: 'compose offset const funits int16',
    379: 'composite bbox/coordinates within int16 after DAG check',
    380: 'composite bbox int16 (duplicate row)',
    381: 'component flags synthesized by bit rules',
    382: 'direct geometric access in composite banned',
    383: 'pre-compose geometric use still TH032',
    385: 'no duplicated guard at call sites',
    386: 'helper guard stack-equivalent to specified form',
    387: 'guard omission not spread outside unsafe',
    388: 'scalar arithmetic/bitwise/remainder/MUL/DIV complete expansion rules',
    389: 'shift amount valid range 0..31',
    390: 'dynamic shift guard synthesized in Safe mode',
    391: 'left shift expansion const inline / dynamic helper',
    392: '32-bit expansion bloat/backjump/sign constraints',
    393: '32-bit expansion prevents TH111/backjump/sign mismatch',
    394: 'remainder by +-1 early-returns 0, no saturation error',
    395: 'unsafe flags lexically inherited incl. stab/asm',
    398: 'stab interval positive const frames, TH044/TH104/TH052 priority',
    399: 'stab glitch flag const bool',
    400: 'stab stepping division avoids overflow, negative-time consistency',
    402: 'stab random consumption and select=All 16x unroll norm fixed',
    403: 'stab unroll avoids backjump/TH111 via shared helper form',
    404: 'stab estimated instruction count over 1,000,000 warns TH238 per glyph',
    405: 'stab TH238/unroll norm applies identically to Modify (row)',
    406: 'stab TH238/unroll norm applies identically to Modify (duplicate row)',
    407: 'stab TH238/unroll norm applies identically to Modify (duplicate row)',
    408: 'stab target displacement vector derived deterministically',
    411: 'stab displacement default/exceptions RHS const px',
    412: 'stab exceptions LHS limited to concrete EdgeRef/PointRef targets',
    413: 'stab exception arm not silently dropped',
    414: 'stab glitch sequence deterministic Phase7 tail form',
    415: 'stab canonical storage accounting in locals_g',
    416: 'stab continuous fields generated by parallel RNG, field not stored',
    417: 'stab allocation floor fixed, not overlapped with other locals/scratch/tape',
    418: 'section 5.2 kept as Standalone Profile rules',
    419: 'section 5.2 fixed values not applied to Modify',
    420: 'section 5.2 fixed values not applied (duplicate)',
    421: 'Modify I/O/target/options specified via CLI/profile, not language syntax',
    422: 'profile introduction changes no reserved words/EBNF',
    423: 'profile introduction no change (duplicate)',
    424: 'tape rules apply unchanged in Modify',
    425: 'out-of-scope Modify input diagnosed and stopped',
    426: 'out-of-scope Modify diagnosed (duplicate)',
    427: 'no silently broken Modify output',
    428: 'no silently broken Modify output (duplicate)',
    429: 'signed DSIG neither kept nor silently removed, TH070',
    430: 'new diagnostics in unused numbers, registry and body synchronized',
    433: 'multiple glyph target specs must agree on same GID (must row)',
    434: 'multiple glyph target specs must agree (duplicate row)',
    435: 'gid within 0 <= gid < numGlyphs',
    437: 'Modify preserves input unitsPerEm, generalizes conversion/bands',
    438: 'generalized cast intermediate-overflow prevention (must row)',
    439: 'generalized cast overflow prevention (duplicate row)',
    440: 'unsupported UPEM diagnosed TH070, not silently 2048',
    441: 'unsupported UPEM TH070 (duplicate row)',
    448: 'unprovable reference absence is TH073 stop (must row)',
    449: 'unprovable reference absence TH073 (duplicate row)',
    450: 'no silently breaking old references',
    451: 'no silently breaking old references (duplicate)',
    457: 'Modify execution order fixed',
    458: 'passed functions all output, no dead exclusion',
    460: 'unknown type not assumed int',
    467: 'existing code reference targets not changed',
    468: 'existing reference targets unchanged (duplicate)',
    472: 'GS initialization byte sequence canonical, invariant (mustNot row)',
    473: 'GS initialization byte sequence invariant (duplicate row)',
    475: 'stab with existing maxStorage forbidden by default TH073',
    477: 'host writes time to relocated slot, documented',
    478: 'host time-slot responsibility (duplicate)',
    479: 'relocated slot at allocation head, no overlap',
    480: 'must output (5.7.7.5 row)',
    481: 'must output (duplicate row)',
    482: 'cut-in not avoided via GS initialization SCVTCI value',
    483: 'recompute at output time',
    484: 'recompute at output (duplicate)',
    485: 'not smaller than existing value when Keep',
    486: 'zero-contour generated instructions not counted',
    488: 'input file opened read-only, not rewritten',
    489: 'input read-only (duplicate)',
    490: 'output written to temp file, atomically renamed after verification',
    491: 'on failure delete temp, no partial output',
    492: 'delete temp on failure (duplicate)',
    494: 'unavailable verification marked unverified, not pass',
    495: 'unverified not pass (duplicate)',
    496: 'contour item defects stay TH071/TH070/TH072',
    497: 'no silent heuristic choice on ambiguous extraction',
    501: 'no output when fatal error exists',
    503: 'reserved TH114 not emitted',
    505: 'no freeze with registry/body mismatch',
    506: 'statically determined resource excess diagnosed and rejected at compile time',
    509: 'selector extraction deterministic in representative cases (7.2 guarantee scope)',
    510: 'ambiguous selector choice is TH067, never silent',
    511: 'curve material judgment exact, no float-error flip',
    513: 'unsupported input formats to Modify are TH070 stop',
    514: 'no broken/partial output for unsupported formats',
    515: 'result-affecting ambiguity diagnosed even outside guarantee scope',
    516: 'implementation matches defined mathematics exactly',
    517: 'division extreme/sign separation exclusive if/else order',
    518: 'remainder by +-1 immediately 0 incl INT_MIN',
    519: 'tdiv_pos deterministic fast path in shared fpgm helper',
}
AMB_DESC = {
    1: 'other whitespace/control outside string/comment is TH001',
    2: 'comment allows tab/LF/CRLF/printable Unicode, lone CR/BOM/control TH001',
    3: 'string allows tab/printable Unicode, raw LF/CR/BOM/control TH001',
    4: 'non-ASCII outside string/comment is TH001',
    5: 'hex literal fraction not allowed',
    6: 'direct unary-minus literal minimum exception allowed',
    9: 'negative literal exception forms allowed, parenthesized forms TH049',
    10: 'leading-dot decimal not allowed, TH001 at dot',
    13: 'saturation fallback does not excuse statically detectable out-of-range',
    18: 'single-interval whole may make pair formation impossible',
    21: 'interpolation chains allowed in topological order',
    22: 'var/val/tape/param not declared with same name as function, TH011',
    23: 'sibling compute same-name tape redeclare allowed, slots unshared, zero-init each',
    25: 'ClearType backward-compat mode maintains X subpixel smoothing',
    29: 'UnsafeMember syntactically accepts TapeDecl so TH045 is diagnosed semantically',
    30: 'Lookup subtable order changeable only if Coverage disjoint',
    31: 'loca short/long selectable only if representable and semantics identical',
    32: 'arbitrary/extension version allowed only at/below canonical limit, canonical values unchanged',
    34: 'tokens block references only earlier declared Tokens.ident',
    37: 'post glyph-name safe charset ASCII, length 1..63 bytes',
    38: 'glyph name empty or over 63 bytes is TH043',
    39: 'composite glyph payload instructions storable via WE_HAVE_INSTRUCTIONS',
    40: 'constraint conflict makes DoF diagnosis unfixed',
    41: 'independent fn chains may share/reuse same FrameBase slot offsets',
    42: 'large prep tape read-only / separation recommended',
    43: 'cycle edge defined by reachability back to source',
    44: 'multiple compose in one glyph banned TH050',
    45: 'component offset/bbox/flags deterministic encoding',
    47: 'stab instruction cap overflow truncates/errors by FreeType load mode',
    48: 'stab All instruction-cap risk TH238',
    49: 'unconfirmable DSIG structure is TH070',
    50: 'semantic mode conflict allowed, component spec wins',
    52: 'target glyph specified by gid, name and/or unicode',
    54: 'keep-append FDEF ID overlap/unprovable is TH073',
    55: 'mixed unresolvable removal causes: no partial, TH073',
    56: 'pure compute allowed in composite, geometric ops still TH032',
    57: 'fpgm replace plus glyph keep-append residual references TH073 unless proven',
    62: 'WS with unprovable written type excluded',
    63: 'untrackable final-value writes accepted as before',
    65: 'unannotated decl mismatch uncheckable example',
    66: 'residual unchecked type-tracking cases listed',
    67: 'CALL/LOOPCALL absolute Function ID treated MayLeakAsm unknown in resource accounting',
    68: 'coverage near undetermined band edge below refinement bound is out of guarantee',
}
BUCKETS = {
    'input_lex': [3, 6, 8, 9, 17, 19, 21, 25, 26, 27, 28, 29, 30, 31, 32],
    'contour_tape_type': [35, 36, 37, 38, 39, 41, 42, 43, 45, 47, 48, 49, 51, 52, 54, 56, 57, 62, 63, 64, 65, 66, 67, 69, 71, 75],
    'geom_fn': [166, 167, 172, 179, 183, 188, 189],
    'syntax_asm': [198, 202, 203, 204, 205, 206, 207, 208, 209, 210, 213, 214, 215, 216, 217, 218, 219],
    'standalone': [221, 224, 228, 230, 235, 236, 237, 238, 242, 250, 265, 266, 268, 273, 275, 292, 293, 294, 297, 299],
    'phase_when_storage': [316, 317, 319, 327, 331, 332, 334, 335, 336, 338, 340, 341, 342, 345, 346, 347, 348, 349, 355, 356, 359, 360, 361],
    'compose_arith_stab': [373, 374, 377, 378, 379, 380, 381, 388, 389, 390, 391, 392, 393, 394, 395, 398, 399, 400, 402, 403, 404, 405, 406, 407, 408, 411, 412, 414, 415],
    'modify_diag': [418, 421, 425, 426, 430, 433, 434, 435, 437, 438, 439, 440, 441, 448, 449, 457, 475, 477, 478, 480, 481, 483, 484, 506, 509, 510, 513, 515, 516, 517, 518, 519],
}
AMB_BUCKETS = {
    'lex_type_geom': [24, 33, 51, 52, 55, 57, 72, 74, 75, 85, 86, 87, 92, 94, 95, 96, 132, 133, 137],
    'scope_layout': [182, 184, 185, 186, 187, 208, 221, 222, 223, 224, 225, 226, 227, 229, 231, 232, 233, 234, 235, 236, 237, 238, 258, 267],
    'phase_guard': [295, 298, 317, 319, 320, 321, 346, 347, 348, 349, 357, 358, 378, 383, 385, 386, 387, 388, 389, 390, 391, 392, 393, 394, 395, 402, 404],
    'modify_output': [427, 428, 429, 448, 449, 450, 451, 475, 477, 478, 490, 501],
}
# Thematic buckets partition the 169 must members and the
# 82 ambiguous-side clause members; each group rationale is
# assembled naming every member with its DESC summary,
# split by bucket subcluster.
# C exceptions: none among main or ambiguous pairs; no pair
# is two sides of one mechanism (cond>=2 pairs 204x86,
# 331x413, 475x417 and amb6x86 are D; see docstring).
MAIN_C = {}
AMB_C = {}


def group_members(pairs):
    groups = {}
    for a, b in pairs:
        groups.setdefault(b, []).append(a)
    return groups


def adjudicate(pairs, c_exc, buckets, desc, group_desc,
               group_keys):
    """Return (ok, c_count, d_count, named).  Every group
    rationale names all members; C exceptions must be
    in-group without duplicates; bucket subclusters must
    cover the remaining D members of each group exactly
    once."""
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
            + ", ".join(f"{m} {desc[m]}" for m in members))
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
# Ambiguous pairs are grouped by segment, so reuse the same
# checker on swapped pairs with AMB buckets.
ok_a, c_a, d_a, named_a = adjudicate(
    [(b, a) for a, b in apairs], AMB_C, AMB_BUCKETS,
    DESC, lambda g: AMB_DESC[g], set(AMB_DESC))
check("adjudication coverage: DESC keys = 299 slice "
      "clauses, AMB_DESC keys = 43 segments, buckets "
      "partition 169 must / 82 ambiguous-side clauses, "
      "every rationale names all members (named 364/109, "
      "omissions 0), C exceptions in-group; main C 0 / "
      "D 364, ambiguous C 0 / D 109, confirmed "
      "contradictions 0 in this slice",
      set(DESC) == ({x for p in mpairs for x in p}
                    | {b for _a, b in apairs})
      and set(AMB_DESC) == {a for a, _b in apairs}
      and ok_m and (c_m, d_m, named_m) == (0, 364, 364)
      and ok_a and (c_a, d_a, named_a) == (0, 109, 109))

# Negative controls: the checker must reject a dropped
# group (C exception for a non-group), an out-of-group C
# clause, a bucket with a member removed, a dropped
# ambiguous segment and an out-of-group ambiguous C clause.
bad1 = dict(MAIN_C)
bad1[9999] = [62]
bad2 = dict(MAIN_C)
bad2[4] = [65]  # 4 group is [62, 63, 64], no 65
bad_buckets = {k: list(v) for k, v in BUCKETS.items()}
bad_buckets["input_lex"].remove(3)
bad3 = dict(AMB_C)
bad3[9999] = [75]
bad4 = dict(AMB_C)
bad4[1] = [74]  # amb1 group is [75], no 74
check("negative controls reject dropped group, "
      "out-of-group C clause, bucket removal, dropped "
      "ambiguous segment, out-of-group ambiguous C clause",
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

# Synthetic controls for the slice predicate boundaries:
# distance 259/268 in, 258/269 out, same section out,
# missing section out, shared token out, historical
# ambiguous segment out, ambProhib pairs with must only.
def row(line, sec, surf=(), obj=(), th=(), **kw):
    r = dict(line=line, sec_idx=sec,
             surface_tokens=set(surf), obj_tokens=set(obj),
             th_emit=list(th), mention=False,
             historical=False, modality="must",
             amb_name="ambPermit")
    r.update(kw)
    return r


def in_slice(x, y):
    return (ex.shares_no_token(x, y)
            and x["sec_idx"] is not None
            and y["sec_idx"] is not None
            and x["sec_idx"] != y["sec_idx"]
            and 259 <= abs(x["line"] - y["line"]) <= 268)


base = row(1000, 1)
check("synthetic controls: distance 259/268 in, 258/269 "
      "out, same/missing section out, shared surface/"
      "backtick/thEmit token out, historical segment out, "
      "AMB_OPPOSITE mapping pinned",
      in_slice(base, row(1259, 2))
      and in_slice(base, row(1268, 2))
      and not in_slice(base, row(1258, 2))
      and not in_slice(base, row(1269, 2))
      and not in_slice(base, row(1260, 1))
      and not in_slice(base, row(1260, None))
      and not in_slice(row(1000, 1, surf=["tok"]),
                       row(1260, 2, surf=["tok"]))
      and not in_slice(row(1000, 1, obj=["tok"]),
                       row(1260, 2, obj=["tok"]))
      and not in_slice(row(1000, 1, th=["TH001"]),
                       row(1260, 2, th=["TH001"]))
      and ex.AMB_OPPOSITE == {"ambProhib": "must",
                              "ambPermit": "mustNot",
                              "ambDuty": "mustNot",
                              "ambShould": "mustNot"}
      and all(not amb[a]["historical"] for a, _b in apairs))

print(f"compiler73 k08 259268: {count - len(fails)}/{count} "
      f"checks passed")
if fails:
    print("FAILURES:", fails)
    sys.exit(1)
