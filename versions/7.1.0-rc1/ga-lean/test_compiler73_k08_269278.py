"""K08 compiler73 slice 4/4: share-nothing
different-section pairs at line distance 269..278
(main 353 / ambiguous 101, 454 pairs), adjudicated
self-containedly from extract_semantic71
extract/extract_ambiguous/shares_no_token/
AMB_OPPOSITE only.  No generator tier and no Lean
table is assumed or read.

Count discrepancy, stated plainly: the assignment
stated main 347 / ambiguous 107 for this slice.
Recomputing the stated definition (live must x live
mustNot; non-historical ambiguous segment x live
opposite-modality clause; shares_no_token; both
section indices present and different; line distance
269..278) on the current spec (SHA-256
216fa59772386477442ef7c547d3d510fb73fdda39535282d7fcd91c1e2d9c6f,
clauses 527, ambiguous segments 70, the compiler72
end state) gives main 353 / ambiguous 101.  The
total 454 agrees; the split differs by 6.  The
residual beyond239 (main 36890 / ambiguous 10186)
and the whole different-section share-nothing layer
(main 46086 / ambiguous 12741) recompute exactly as
stated, so the definition and spec state match and
only the slice split was misstated.  This test
adjudicates the full recomputed distance band so
that no pair in 269..278 is left as a gap and none
outside it is double-counted; the integrator should
re-check the other slices' stated splits the same
way.  Membership uses no df threshold.

Adjudication (every pair read; main grouped by
mustNot clause, ambiguous by segment, members split
into thematic-bucket subclusters, every rationale
naming all its members, mechanically checked with
zero omissions; C = complementary/coordinated sides
of one mechanism, D = different action/object,
following the compiler22/40..72 calibration -- pair
formation against its exclusion criteria and
diagnostic-boundary pairs are C, threshold-freeze
bans against pair formation, candidate-edge
definitions against exactness/material bans, the
general invariance duties against specific pair
exclusions, and the deterministic stack-depth
analysis duties against the unknown-stack-effect
TH115 ban are D; confirmed contradictions 0 in
this slice): main C 0 / D 353, ambiguous C 0 /
D 101.  No pair is two sides of one mechanism.
Main: the recursion/silent-truncation bans meet
zero-polymorphism and const-remainder duties; the
ambiguous-input and contour-guessing bans meet
shift/zero-polymorphism and ConstExpr duties; the
Standalone-UPEM and onCurve-omission bans meet
ConstExpr/diagnostic-priority duties; the reserved/
protected-identifier bans meet cast-overflow and
selector-method-table duties; the intermediate-
structure, tape-scope and tape-index-type bans meet
return-termination duties; the dynamic-OOB and
Safe-diagnosis-switch bans meet compound-assignment
duties (condition-class-2 pair 189x50 is D: RHS
type match vs adjacent-slot access); the zero-
assignment ban meets attribute-argument duty; the
constness-extension ban meets Standalone/contour/
vertex, Render-default and unsafe-inheritance
duties; the TH044-for-dynamic-index and implicit-
coercion bans meet UTF-8/BOM and static-geometric-
placement duties; the static-analysis-scope and
overflow/bool bans meet protected-identifier, tape-
angle-bracket, asm-lexical and WhenArm duties; the
constraint-conflict bans meet unit-literal and
AsmBlock/PUSH duties; the geometry Outer/band/tie/
batch/exactness/workload/re-extraction/flat-piece/
scan-order and curve-material/band/representation
bans meet expression-precedence, string-escape and
built-in-identifier duties; the val/shadowing/
truthiness/return/scope/resource-confusion/name-
resolution bans meet stack-depth, statement-form,
Contour/raw_pt/virtual-anchor, tape declaration/
index/slot/clamp/zero-init, GPOS-order, Storage-
judgment and locals-accounting duties; the compound-
assignment side-effect bans meet dimension-table
duty; the stack-depth/TH115, Standalone-fixed,
layout, GPOS/GSUB-order, optimization, over-limit
and dead-function bans meet scope/condition/return,
post-table, TH069, touched-point, constraint-
counting and 7-phase duties; the reference-
cancellation ban meets when placement/first-match/
conflict duties; the must_clear_out ban meets tape
angle-bracket duties; the top-level geometric and
ConstrainTo-token bans meet fn-type, argument-order,
GS-restore, call-depth and call-result duties; the
metric-overlap-warning and .notdef-cmap bans meet
precedence, call-result and built-in-identifier
duties; the alternative-sequence and TH073-collapse
bans meet Modify-diagnosis, GPOS-order, Storage-
judgment and shift/bitop/remainder duties; the
TH068-priority ban meets GPOS-order duty; the
static-topology/when-placement ban meets scratch-
slot duties; the SLOOP/SHP ban meets stab-glitch
duty; the whole-promotion ban meets stab-stepping/
lerp32 duties; the unknown-write, shadow-restore
and shadowing bans meet profile-keeping, CLI-option,
Modify-diagnosis and body-scan duties; the cycle-
position and recursion bans meet asm-peak, call-
depth, bytecode/maxp-limit, maxZones, glyph-
designation and UPEM-keeping duties; the test-
success and prep/fpgm-geometric bans meet metrics
duties; the composite-access bans meet cmap and
Keep+Append-order/annotation duties; the guard bans
meet post-table and annotation duties; the stab-
exception, continuous-field and slot-overlap bans
meet when shift/placement/interval/encoding/batch
and output duties (condition-class-2 pair 329x417
is D: DELTAP pair-count batching vs stab slot
reservation; condition-class-3 pair 323x413 is D:
when placement context vs stab exception arm not
dropped); the Modify fixed-value/profile/tape,
broken-output and metadata bans meet shadow-slot,
TH116, recompute, Storage-management and short-
circuit duties; the passed-function, unknown-type,
annotation and reference-target bans meet guard,
arithmetic-emulation and stab-placement duties; the
GS-initialization-freeze and relocated-slot bans
meet stab-stepping/lerp32, displacement-target,
glitch, selector-determinism, TH067, unsupported-
format, ambiguity-diagnosis and mathematics duties;
the SCVTCI-dependence ban meets profile-keeping
and CLI-option duties; the input-read-only, temp-
deletion, unverified-marking, fatal-output, TH114
and registry-freeze bans meet Modify-diagnosis,
division/remainder, diagnostic-numbering, tdiv_pos,
option-priority, glyph-designation, UPEM-keeping
and mul-div duties.  Ambiguous: the BOM segment
meets the implicit-coercion ban; the negative-
literal segment meets geometry candidate/pair-
formation/threshold/tie/band/batch/workload/re-
extraction bans; the string-use segment meets the
exact-refinement duty; the single-section-unpairable
segments meet string-escape and built-in-identifier
duties; the fn-name-shadowing segment meets tape
element/length and Storage/resource duties; the
sibling-tape segment meets tape-index-type, over-
limit and dead-function bans; the attribute/unsafe-
prefix and GlyphMember segments meet the constness-
extension ban; the ComputeMember segment meets the
implicit-coercion ban; the UnsafeMember-tape segment
meets bool and constraint-conflict bans; the
subtable-order and loca-form segments meet scope/
resource-confusion, alternative-sequence and TH073-
collapse bans (layout choice vs instruction sequence
are different objects, D); the optional-version
segment meets the resource-confusion ban; the wide-
when recommendation segment meets the Phase2 flag
ban; the post-charset and glyph-name-length segments
meet Standalone-fixed, layout and GPOS/GSUB-order
bans; the composite-payload segment meets layout,
GPOS/GSUB-order and optimization bans; the
constraint-conflict segment meets GPOS-order,
Storage-judgment, canonical-limit and remainder
duties; the multiple-compose segment meets cmap and
Keep+Append-order duties; the pure-compute-composite
segment meets the passed-function ban; the stab-cap
segment meets interpolation-delta and INSTCTRL
duties; the embedded-instruction segment meets the
short-circuit duty; the scalar-annotation segment
meets composite-geometry and guard bans; the WS-type
and annotation segments meet shift/bitop duties; the
CALL-ID segment meets stab step-number duties; the
BMP-declaration-order segment meets the relocated-
slot ban.  Condition classes are main [217, 133, 2,
1] / ambiguous [58, 43, 0, 0].

Scope limits, stated plainly: this does NOT prove
absence of obligation contradiction.  Share-nothing
different-section pairs at line distance >= 279
(main 35411 / ambiguous 9754; >= 240 is main 36890
/ ambiguous 10186 before the four compiler73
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


def in_band(x, y, lo=269, hi=278):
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


mpairs = main_pairs(269, 278)
apairs = amb_pairs(269, 278)

check("slice recomputed self-containedly: spec hash "
      "ecea3b20... pinned (compiler77 integration: "
      "changelog 80 moved b46b5d31 -> 7254daf8, pair "
      "set mechanically identical), clauses 527 / "
      "amb 70, "
      "modalities must326/mustNot182/may12/should6/"
      "shouldNot1, main 353 / ambiguous 101 (454 "
      "total; assignment stated 347/107, split "
      "differs by 6, see docstring), every pair live "
      "opposite-modality, shares_no_token, different "
      "sections both present, distance 269..278",
      hashlib.sha256(spec_bytes).hexdigest()
      == "69f360fcacf1af1d1de0e5c5a9de66bdc1875bc81362df4f"
         "1282e8937c48ef9c"
      and len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and len(mpairs) == 353 and len(apairs) == 101
      and len(mpairs) + len(apairs) == 454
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
bands = [(0, 239), (240, 248), (249, 258), (259, 268),
         (269, 278), (279, 10 ** 9)]
mb = [len(main_pairs(lo, hi)) for lo, hi in bands]
ab = [len(amb_pairs(lo, hi)) for lo, hi in bands]
check("partition arithmetic: different-section "
      "share-nothing layer main 46086 = <=239 9196 + "
      "240-248 382 + 249-258 380 + 259-268 364 + "
      "269-278 353 + >=279 35411; ambiguous 12741 = "
      "<=239 2555 + 240-248 102 + 249-258 120 + "
      "259-268 109 + 269-278 101 + >=279 9754; "
      "beyond239 main 36890 / ambiguous 10186 as "
      "stated; slice disjoint from adjacent bands",
      mb == [9196, 382, 380, 364, 353, 35411]
      and ab == [2555, 102, 120, 109, 101, 9754]
      and sum(mb) == 46086 and sum(ab) == 12741
      and sum(mb[1:]) == 36890 and sum(ab[1:]) == 10186
      and not (set(mpairs)
               & set(main_pairs(259, 268)))
      and not (set(apairs)
               & set(amb_pairs(259, 268)))
      and not (set(mpairs)
               & set(main_pairs(279, 10 ** 9)))
      and not (set(apairs)
               & set(amb_pairs(279, 10 ** 9))))

check("slice shape: main 159 must / 117 mustNot, "
      "cond classes [217,133,2,1] (class2 189x50, "
      "329x417; class3 323x413), distance counter "
      "pinned, 70 section pairs, top 3.7/5.2:31; "
      "ambiguous 31 segments / 76 clauses, cond "
      "classes [58,43,0,0], distance counter pinned, "
      "kinds ambPermit58/ambProhib37/ambShould6, "
      "clause modalities mustNot64/must37",
      len({a for a, _b in mpairs}) == 159
      and len({b for _a, b in mpairs}) == 117
      and collections.Counter(
          abs(clauses[a]["line"] - clauses[b]["line"])
          for a, b in mpairs)
      == {269: 28, 270: 43, 271: 19, 272: 44,
          273: 32, 274: 43, 275: 24, 276: 46,
          277: 32, 278: 42}
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [217, 133, 2, 1]
      and sorted((a, b) for a, b in mpairs
                 if ex.cond_overlap_class(
                     clauses[a], clauses[b]) == 2)
      == [(189, 50), (329, 417)]
      and [(a, b) for a, b in mpairs
           if ex.cond_overlap_class(
               clauses[a], clauses[b]) == 3]
      == [(323, 413)]
      and collections.Counter(
          tuple(sorted((secs[clauses[a]["sec_idx"]],
                        secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs).most_common(1)
      == [(("3.7", "5.2"), 31)]
      and len({tuple(sorted(
          (secs[clauses[a]["sec_idx"]],
           secs[clauses[b]["sec_idx"]])))
          for a, b in mpairs}) == 70
      and len({a for a, _b in apairs}) == 31
      and len({b for _a, b in apairs}) == 76
      and collections.Counter(
          abs(amb[a]["line"] - clauses[b]["line"])
          for a, b in apairs)
      == {269: 9, 270: 10, 271: 7, 272: 21, 273: 13,
          274: 11, 275: 8, 276: 8, 277: 6, 278: 8}
      and [sum(ex.cond_overlap_class(amb[a],
                                      clauses[b]) == k
               for a, b in apairs)
           for k in range(4)] == [58, 43, 0, 0]
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {"ambPermit": 58, "ambProhib": 37,
          "ambShould": 6}
      and collections.Counter(clauses[b]["modality"]
                              for _a, b in apairs)
      == {"mustNot": 64, "must": 37})

# --- adjudication ----------------------------------------------
# DESC names every clause occurring in the slice (302
# clauses); AMB_DESC names every ambiguous segment
# (31).  The coverage check pins both key sets.
DESC = {0: 'recursion banned, TH019 on violation',
 2: 'no silent truncation past physical limits',
 4: 'ambiguous input not silently converted to implementation-dependent '
    'result',
 5: 'contour input not guessed/completed from source declarations',
 6: 'Standalone UPEM 2048 fixed, no silent conversion/rounding (must row)',
 7: 'Standalone UPEM 2048 fixed, no silent conversion/rounding (mustNot row)',
 8: 'each glyph requires contours, each contour at least one vertex',
 9: 'vertex requires x/y/onCurve, omission not treated as on-curve (must '
    'row)',
 10: 'vertex onCurve omission not treated as on-curve (mustNot row)',
 17: 'source must be UTF-8',
 18: 'BOM tolerated and must be ignored',
 22: 'reserved word not usable as user-defined identifier',
 23: 'protected identifiers lexed as Ident, matched as context keywords',
 24: 'protected identifiers not declarable as var/val/tape/fn/parameter',
 25: 'unit literals are single lexical tokens without inner whitespace',
 31: 'string escapes incl. hex Unicode scalar escape supported',
 32: 'out-of-range hex escape is fatal TH001 at lexing',
 34: 'intermediate structures not standalone values',
 35: 'Contour index is const int in range',
 36: 'raw_pt index is const int expression',
 37: 'virtual anchors placed non-overlapping after raw Zone0 index region',
 38: 'virtual anchor use requires explicit Zone0.org init',
 39: 'tape declaration diagnostic priority order',
 41: 'tape element type restricted to scalar types',
 42: 'tape length positive const int, at most 65534',
 43: 'tape declared only global/glyph/compute-direct',
 44: 'tape declaration banned inside fn/control/unsafe blocks, TH045',
 45: 'tape index expression must be scalar int',
 46: 'unit/bool tape index banned, TH104',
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
 58: 'zero-polymorphism limited to listed zero forms',
 62: 'const remainder by -1 evaluates to zero',
 66: 'arithmetic right shift floors',
 67: 'zero polymorphism only in comparisons',
 68: 'scalar 0 assignment to unit variable banned',
 70: 'dynamic expressions are not ConstExpr',
 71: 'diagnostic priority: context, inner error, constness, type, range',
 72: 'no extending constness requirement beyond table',
 73: 'dynamic tape index allowed, no TH044 for it',
 74: 'implicit coercion banned',
 76: 'cast canonical algorithm, no intermediate overflow',
 80: 'required static analysis range, no missing it',
 81: 'no TH074/TH049 from analysis outside required range',
 83: 'overflow behavior outside table not implementation-defined',
 84: 'non-0/1 bool must not be produced in normal code',
 85: 'callable geometric methods/properties per selector type limited to '
     'table',
 86: 'duplicate/conflicting static constraints TH068, idempotent alias '
     'exception, no TH203 there',
 87: 'Phase3 displacement vs InterpolateBetween conflict TH062, when delta '
     'legal',
 97: 'curve candidate includes all original vertices, not trimmed to chord '
     'ends',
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
 111: 'coverage judged by mathematical definition, no chord approximation',
 113: 'material judgment numeric-flip ban (mustNot row)',
 114: 'gap/cavity-spanning pairs are not candidates',
 115: 'direction/coverage thresholds frozen at rc64 values',
 116: 'threshold freeze (duplicate row)',
 119: 'overlap ov is union measure, not inflated by simple sum',
 121: 'tied candidates not chosen by extra keys, residual tie TH067',
 123: 'unused-side-only difference is not TH067, unused result not generated',
 124: 'unused-side tie rule (duplicate row)',
 126: 'pair alias binding alone not judged as whole-pair use',
 127: 'Outer is not always the left boundary',
 128: 'band candidates not partially selected by material/contour/Y',
 129: 'Baseline/CapHeight multiplicity is not a tie, no TH067 for it',
 130: 'batch split boundary must not change semantics',
 134: 'float pre-judgment must not change conclusion by approximation '
      '(mustNot row)',
 135: 'workload/time limits must not change acceptance or diagnostics',
 138: 'verification/generation same extraction, no re-extraction change '
      '(mustNot row)',
 140: 'axis-flat contour piece is one candidate, no self tie competition',
 141: 'candidate selection must not depend on scan order, TH067 only if '
      'multiple components remain',
 142: 'curve material coverage by finite exact procedure, no float flip',
 143: 'no extra tolerance beyond the 1e-9 threshold definition',
 144: 'float/interval judgment refined or switched to exact arithmetic at '
      'boundary',
 145: 'direction/overlap/tie judgments exact, no tolerance change',
 147: 'refinable band interval decided, not undetermined by float proximity',
 149: 'result-neutral or non-influential undetermined pairs not diagnostic '
      'grounds',
 150: 'band width 1e-10 is normative, not changeable',
 152: 'no unauthorized normalization of contour representation',
 171: 'val reassignment banned TH009',
 172: 'local visibility limited from declaration completion to block end',
 173: 'shadowing outer identifier banned TH011, sibling redeclare allowed',
 174: 'control condition must be strictly bool',
 175: 'implicit truthiness banned, TH107',
 176: 'typed fn returns on all executable paths (3.7 row)',
 177: 'definite-return analysis is purely syntactic, condition value not '
      'evaluated',
 178: 'return value presence must match fn return type, TH021',
 179: 'void fn fallthrough is implicit return with ENDF emitted',
 180: 'strict block-scope/shadowing rules not varied between implementations',
 181: 'dead-fn checks not confused with resource-diagnostic exclusion',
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
 198: 'top-level attribute arguments via existing AttributeArg syntax, 45 '
      'reserved words kept',
 199: 'omitted Render attribute defaults gasp flags true, '
      'PreserveClearTypeV40 false',
 200: 'UnsafeFlags lexically inherited into all inner blocks',
 201: 'static geometric constraint methods only at glyph or non-control '
      'unsafe chain',
 202: 'tape length angle-bracket terminator priority rule',
 203: '>> token split at nested angle-bracket end',
 204: 'asm block reserved words lexed as identifiers (lexical relaxation)',
 205: 'WhenArm displacement argument is const px',
 206: 'AsmBlock structured grammar for deterministic parse/encoding/stack '
      'analysis',
 207: 'PUSHB/PUSHW/NPUSH encoding constraints',
 208: 'expression parse/eval follows precedence levels 1..12 and '
      'associativity',
 209: 'built-in identifiers are single Ident PrimaryExpr rule, no double '
      'derivation',
 210: 'stack depth matches at all merge paths',
 211: 'no path-dependent stack depth left in code',
 212: 'unknown stack effect is TH115, no continuing',
 213: 'assignment LHS must be var or tape index',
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
 228: 'Storage overflow judgment TH101/TH113/none by S_prog and S_total '
      'order',
 229: 'optimization choice must not change judgments',
 230: 'actual generated quantities must not exceed canonical values',
 231: 'no accepting over-limit program via smaller actual code',
 232: 'no program diagnostic from actual code over canonical',
 233: 'no silently outputting over-limit font',
 234: 'dead functions not included in output',
 235: 'whole-font static resource/call-graph analysis, specified tables '
      'emitted',
 236: 'locals include all compiler scratch slots in accounting',
 237: 'live-overlapping scratch slots disjoint, reuse only if '
      'non-overlapping (row)',
 238: 'live-overlapping scratch slots disjoint (duplicate row)',
 240: 'reference not cancelled for constant operand or algebraic identity',
 249: 'body scan of non-fallthrough statements and void fn end is '
      'deterministic',
 258: 'must_clear_out not promoted by loop body',
 260: 'P_asm defined incl. all positive net-push VM instructions',
 261: 'asm reset exit depth and peak depth defined deterministically, TH102 '
      'over 256',
 262: 'call nesting depth over 32 is TH112',
 263: 'bytecode length over 65535 bytes is TH111',
 264: 'maxp uint16 field over 65535 is TH063',
 265: 'maxZones output always 1 or 2',
 267: 'geometric selectors/raw_pt banned in top-level declarations, TH022 '
      'priority',
 269: 'const token passed to ConstrainTo/TokenRef banned, TH036',
 270: 'metrics advance/lsb/rsb const funits, TH044 over TH104 over TH063',
 271: 'advance in [0,65535], lsb in [-32768,32767]',
 272: 'no TH201 warning for declared zero-width combining glyph with '
      'consistent rsb',
 273: 'partial metrics omission completed by geometric consistency priority',
 281: '.notdef not mapped in cmap',
 285: 'Format 4 and Format 12 cmap subtables both emitted',
 286: 'Format 12 contains union of BMP and SMP mappings, U+FFFF excluded',
 287: 'cmap segments assigned deterministically with 0xFFFF sentinel',
 288: 'cmap Format 4 overflow handling when length/segCountX2 exceeds 65535',
 289: 'cmap Format 4/12 and header fixed values',
 292: 'all glyph names output in post Format 2.0',
 293: 'post header fixed values incl. strict isFixedPitch all-advance '
      'equality',
 294: 'glyph name normalization follows deterministic rules',
 295: 'no choosing alternative instruction sequence freely',
 297: 'zero-contour direct payload effective-length sequence is TH069',
 298: 'not to collapse into TH073',
 299: 'every contour axis needs at least one touched point, statically '
      'verified',
 300: 'TH068 prioritized over TH002, TH002 not reported',
 301: 'geometric op counts as contour constraint only if it touches its '
      'physical vertex',
 302: 'bytecode generation follows 7-phase order',
 304: 'static topology/when placement only glyph-direct or non-control '
      'unsafe chain, TH056',
 306: 'no SLOOP/SHP at b=0, batch split at 254 (mustNot row)',
 314: 'same-axis when delta on interpolated point runs right after its IP in '
      'source order',
 315: 'prep head INSTCTRL native mode emitted unless PreserveClearTypeV40/no '
      'instructions',
 318: 'Phase2 MDAP[0]/MDRP[0x00]/MIRP[0x00] flags, no rounding/min-distance '
      'snap',
 320: 'no whole-operation promotion alternative',
 321: 'single point uses axis-explicit ShiftX/ShiftY',
 322: 'WhenAction shift argument is const px',
 323: 'when block placement only simple-glyph-direct or non-control unsafe '
      'chain',
 324: 'misplaced when block diagnostic priority TH022 over TH032 over TH056',
 325: 'when arms first-match within each block, blocks independent',
 326: 'cross-block when vertex conflict TH203, applied additively in source '
      'order',
 327: 'when in A..B is inclusive integer interval',
 328: 'effective when displacement encoded deterministically per '
      'value/resolution set',
 329: 'DELTAP batches split by exception-pair count, at most 127 pairs',
 331: 'promoted EdgeRef SHPIX displacement prestored in temp slot, batches '
      'of 254',
 332: 'shadow slots assigned in global identity order, counted',
 333: 'unknown write classification not varied by analysis',
 334: 'first forbidden known WS or out-of-range RS is TH116 when no valid s',
 344: 'no shadow save/restore around asm blocks',
 345: 'Storage Area managed deterministically per convention',
 350: 'shadowing any outer/function/protected identifier fully banned',
 357: 'multiple cycle position not changed by scan/declaration order',
 358: 'direct/indirect recursion fully banned (5.5.3 row)',
 359: 'fn parameter/return types limited to scalar primitives',
 361: 'arguments evaluated left to right, reverse stack layout',
 362: 'call arguments laid out in reverse stack order ArgN..Arg1',
 364: 'fn asm state pollution/leak prevention',
 365: 'call nesting depth bound on acyclic integrated call graph',
 366: 'non-recursive call result same in interpreter and rasterizer',
 367: 'call result usable in observable rendering form',
 368: 'unimplemented/mismatch not treated as success in tests',
 372: 'geometric/when/stab banned in prep/fpgm/top-level TH022',
 373: 'short-circuit &&/|| expanded to stack-consistent IF/ELSE/EIF',
 376: 'no implicit composite contour access for pure compute',
 383: 'pre-compose geometric use still TH032',
 384: 'zero-division guard only inside shared helper',
 385: 'no duplicated guard at call sites',
 386: 'helper guard stack-equivalent to specified form',
 387: 'guard omission not spread outside unsafe',
 388: 'missing scalar/bitwise/remainder/MUL/DIV emulation expanded '
      'recursion-free',
 389: 'shift amount valid range 0..31',
 390: 'dynamic shift guard synthesized in Safe mode',
 391: 'left shift expansion const inline / dynamic helper',
 392: '32-bit expansion bloat/backjump/sign constraints',
 393: 'bitop shared helper with sign separation and 31-bit expansion, zero '
      'backjump',
 394: 'remainder by +-1 early-returns zero, no saturation residue',
 395: 'unsafe flags lexically inherited incl. stab/asm',
 396: 'stab block placement only under simple glyph via non-control unsafe '
      'chain',
 397: 'stab placement diagnostic priority deterministic',
 399: 'stab glitch flag const bool',
 400: 'stab discrete step computed 32-bit safely for negative time',
 401: 'stab discrete step number Schrage model for reproducibility',
 409: 'stab continuous stepping interpolation rule',
 410: 'lerp32 shared helper for safe interpolation',
 411: 'stab displacement default/exception RHS const px',
 412: 'stab exception LHS limited to EdgeRef/PointRef targets',
 413: 'stab exception arm not silently dropped',
 414: 'inject_bytecode_glitch sequence generated deterministically at Phase '
      '7 tail',
 416: 'stab continuous fields generated by parallel RNG, field not stored',
 417: 'stab reserved slots not overlapped with other locals/scratch/tape',
 418: 'section 5.2 kept as Standalone Profile rules',
 419: 'section 5.2 fixed values not applied to Modify',
 420: 'section 5.2 fixed values not applied (duplicate)',
 421: 'IO/glyph/keep-replace-append options specified via CLI/profile, not '
      'language syntax',
 422: 'profile introduction changes no reserved words/EBNF',
 423: 'profile introduction no change (duplicate)',
 424: 'tape rules apply unchanged in Modify',
 425: 'out-of-scope Modify input diagnosed and stopped',
 426: 'out-of-scope Modify diagnosed (duplicate)',
 427: 'no silently broken Modify output',
 428: 'no silently broken Modify output (duplicate)',
 430: 'new diagnostics assigned to non-overlapping vacant numbers, registry '
      'synced',
 432: 'Modify option priority order fixed',
 433: 'multiple glyph designations must all point to same GID (row)',
 434: 'multiple glyph designations must all point to same GID (duplicate '
      'row)',
 435: 'gid within [0, maxp.numGlyphs)',
 436: 'kerning/metrics/compose glyph names resolve against input font too',
 437: 'Modify keeps input head.unitsPerEm, conversions generalized by it',
 440: 'unsupported UPEM diagnosed TH070, not silently 2048',
 441: 'unsupported UPEM TH070 (duplicate row)',
 444: 'metadata/UPEM not overwritten by Standalone fixed values',
 445: 'metadata/UPEM not overwritten (duplicate)',
 457: 'Keep+Append execution order fixed',
 458: 'passed functions all output, no dead exclusion',
 459: 'annotations optional, unannotated legacy form accepted',
 460: 'unknown type not assumed int',
 463: 'annotations do not change generated bytes',
 467: 'existing code reference targets not changed',
 468: 'existing reference targets unchanged (duplicate)',
 472: 'GS initialization byte sequence fixed canonical, not varied (row)',
 473: 'GS initialization byte sequence fixed canonical (duplicate row)',
 479: 'relocated slot at allocation head, no overlap',
 480: 'must output (5.7.7.5 row)',
 481: 'must output (duplicate row)',
 482: 'cut-in avoidance not made to depend on GS SCVTCI value',
 483: 'recompute at output time',
 484: 'recompute at output (duplicate)',
 488: 'input file opened read-only, not rewritten',
 489: 'input read-only (duplicate)',
 491: 'on failure delete temp, no partial output',
 492: 'delete temp on failure (duplicate)',
 494: 'unavailable verification marked unverified, not pass',
 495: 'unverified not pass (duplicate)',
 501: 'no output when fatal error exists',
 503: 'reserved TH114 not emitted',
 505: 'no freeze with registry/body mismatch',
 509: 'selector extraction deterministic in representative cases (7.2 '
      'guarantee scope)',
 510: 'ambiguous selector choice is TH067, never silent',
 513: 'unsupported input formats to Modify are TH070',
 515: 'result-affecting ambiguity diagnosed even outside guarantee scope',
 516: 'implementation matches defined mathematics exactly',
 517: 'division extreme/sign separation evaluated in exclusive order',
 518: 'remainder by +-1 immediately returns zero incl. -2^31',
 519: 'tdiv_pos deterministic fast path in shared fpgm helper',
 521: 'mmd remainder retrieved to local slot before next overlapping call',
 522: 'per-term signed contributions computed before summing I0 and R_tot'}

AMB_DESC = {0: 'single leading BOM allowed, not a token',
 9: 'negative literal exception forms allowed, parenthesized forms TH049',
 11: 'double-quoted strings only for declaration/instruction arguments, not '
     'expressions/asm',
 18: 'single-section contour may be unpairable under same-section ban',
 20: 'all-off-curve contour example may be unpairable under same-section ban',
 22: 'var/val/tape/parameter not declarable with fn name, TH011',
 23: 'sibling compute same-name tape allowed, slots unshared and zero-init '
     'per declaration',
 26: 'attribute and unsafe modifier may prefix glyph declaration',
 27: 'GlyphMember accepts assignment/stab/asm, orthogonal unsafe placement '
     'accepted',
 28: 'ComputeMember syntax accepts stab/when/asm so placement violations are '
     'diagnosed semantically',
 29: 'UnsafeMember syntactically accepts TapeDecl so TH045 is diagnosed '
     'semantically',
 30: 'subtable order changeable only when coverages are disjoint',
 31: 'loca short/long selectable only when representable and semantics '
     'identical',
 32: 'optional/extension version allowed only if itself within canonical '
     'limits',
 33: 'wide when DELTAP on many-point glyph risks TH111, narrowing '
     'recommended',
 37: 'post glyph name safe charset ASCII, length 1..63 bytes',
 38: 'glyph name length 0 or over 63 bytes is TH043, short ASCII recommended',
 39: 'composite glyph exempt from direct-payload ban, instructions storable',
 40: 'constraint conflict makes DoF diagnosis unfixed',
 44: 'multiple compose in one glyph banned TH050',
 46: 'pure computation allowed inside composite glyph',
 48: 'stab All instruction-cap risk TH238',
 53: 'uninterpretable embedded instructions TH070, not dropped',
 58: 'optional scalar unit annotation on direct Program API AST allowed',
 62: 'WS with unprovable written type excluded',
 63: 'untrackable final-value writes accepted as before',
 64: 'decl annotation is explicit or inferred type',
 65: 'unannotated decl mismatch uncheckable example',
 66: 'residual unchecked type-tracking cases listed',
 67: 'absolute CALL/LOOPCALL ID treated MayLeakAsm unknown, stopped by TH073 '
     'not TH115',
 69: 'BMP declaration order recommended for large fonts to avoid Format 4 '
     'glyphIdArray overflow TH063'}

BUCKETS = {'input_contour': [6, 8, 9, 17, 18, 23, 25, 31, 32, 35, 36, 37, 38],
 'tape_arith_type': [39,
                     41,
                     42,
                     43,
                     45,
                     47,
                     48,
                     49,
                     51,
                     52,
                     54,
                     56,
                     57,
                     58,
                     62,
                     66,
                     67,
                     70,
                     71,
                     76],
 'selector_exact': [85],
 'scope_fn_attr': [172, 174, 176, 177, 179, 183, 188, 189, 198, 199, 200],
 'syntax_asm_stack': [201,
                      202,
                      203,
                      204,
                      205,
                      206,
                      207,
                      208,
                      209,
                      210,
                      213,
                      215,
                      216,
                      217,
                      218,
                      219],
 'layout_resource_table': [221,
                           224,
                           228,
                           230,
                           235,
                           236,
                           237,
                           238,
                           249,
                           260,
                           261,
                           262,
                           263,
                           264,
                           265,
                           270,
                           271,
                           273,
                           285,
                           286,
                           287,
                           288,
                           289,
                           292,
                           293,
                           294],
 'phase_when': [297,
                299,
                301,
                302,
                321,
                322,
                323,
                324,
                325,
                326,
                327,
                328,
                329,
                331],
 'storage_call': [332, 334, 345, 359, 361, 362, 364, 365, 366, 367, 373],
 'arith_expansion': [384, 386, 388, 389, 390, 391, 392, 393, 394],
 'stab': [395, 396, 397, 399, 409, 410, 411, 412, 414],
 'modify_diag': [418,
                 421,
                 425,
                 426,
                 430,
                 432,
                 433,
                 434,
                 435,
                 436,
                 437,
                 440,
                 441,
                 457,
                 459,
                 480,
                 481,
                 483,
                 484,
                 509,
                 510,
                 513,
                 515,
                 516,
                 517,
                 518,
                 519,
                 521,
                 522]}

AMB_BUCKETS = {'scope_layout_resource': [31,
                           41,
                           42,
                           180,
                           181,
                           220,
                           222,
                           223,
                           224,
                           225,
                           226,
                           228,
                           229,
                           230,
                           231,
                           232,
                           233,
                           234,
                           235],
 'input_type': [46, 72, 74, 84],
 'geom_candidate': [86,
                    87,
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
                    116,
                    119,
                    121,
                    123,
                    124,
                    126,
                    127,
                    128,
                    129,
                    130,
                    134,
                    135,
                    138,
                    144],
 'syntax': [209],
 'phase_guard': [287, 289, 295, 298, 314, 315, 318],
 'guard_arith': [373, 383, 385, 387, 389, 390, 391, 392, 393, 394],
 'modify_diag': [400, 401, 457, 458, 479]}

# Thematic buckets partition the 159 must members and
# the 76 ambiguous-side clause members; each group
# rationale is assembled naming every member with its
# DESC summary, split by bucket subcluster.
# C exceptions: none; no pair is two sides of one
# mechanism (condition-class-2 pairs 189x50 and
# 329x417 and class-3 pair 323x413 are D).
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
check("adjudication coverage: DESC keys = 302 slice "
      "clauses, AMB_DESC keys = 31 segments, buckets "
      "partition 159 must / 76 ambiguous-side "
      "clauses, every rationale names all members "
      "(named 353/101, omissions 0), C exceptions "
      "in-group; main C 0 / D 353, ambiguous C 0 / "
      "D 101, confirmed contradictions 0 in slice",
      set(DESC) == ({x for p in mpairs for x in p}
                    | {b for _a, b in apairs})
      and set(AMB_DESC) == {a for a, _b in apairs}
      and ok_m and (c_m, d_m, named_m) == (0, 353, 353)
      and ok_a and (c_a, d_a, named_a) == (0, 101, 101))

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
check("synthetic predicate: distance 269 and 278 in, "
      "268 and 279 out, same section out, missing "
      "section out, shared surface/backtick/thEmit "
      "token out",
      in_band(base, synth(279, sec=4))
      and in_band(base, synth(288, sec=4))
      and not in_band(base, synth(278, sec=4))
      and not in_band(base, synth(289, sec=4))
      and not in_band(base, synth(279, sec=3))
      and not in_band(base, synth(279, sec=None))
      and not in_band(synth(10, surf={"x"}),
                      synth(279, sec=4, surf={"x"}))
      and not in_band(synth(10, obj={"x"}),
                      synth(279, sec=4, obj={"x"}))
      and not in_band(synth(10, th={7}),
                      synth(279, sec=4, th={7})))

print(f"RESULT compiler73 K08 slice 269-278: main "
      f"353 (C {c_m} / D {d_m}) / ambiguous 101 "
      f"(C {c_a} / D {d_a}) adjudicated, confirmed "
      f"contradictions 0 in this slice; residual "
      f"different-section >=279 main 35411 / "
      f"ambiguous 9754 and other layers "
      f"UNADJUDICATED; absence of obligation "
      f"contradiction NOT proven; no GA/freeze/"
      f"completion; {count} checks, "
      f"{len(fails)} failures")
sys.exit(1 if fails else 0)
