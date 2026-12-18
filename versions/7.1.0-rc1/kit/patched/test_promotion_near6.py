#!/usr/bin/env python3
"""Promotion near-6: single-entry (fullpath compile_source) direct tests.

C09 TH206+TH237 simultaneous warnings, E05 blank-glyph TH069 x4
constructs, E07 compound-assignment order, E08 argument L2R order,
C04 representative point = minimum vertex number, E04 dead-chain
diagnostics / non-rejection / output exclusion.

Every case goes through compile_source; observable semantics are
checked on both FreeType builds with wrong-order / wrong-representative
expectations that must differ.  Reference-model scope; acceptance
headline PASS 24 / reference 7 / FAIL 0 unchanged, not folded in.
Exit 0 iff all pass.
"""
import os, sys
_BASE = os.environ.get('TS_VT_DIR', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _BASE); os.chdir(_BASE)
from fullpath import compile_source, UNINTEGRATED
from stage2_cases import RECT, run_outline
from vtlib import op, pushb
from tsc import PCS

PASS = FAIL = 0
def case(name, ok, detail=''):
    global PASS, FAIL
    if ok: PASS += 1; print(f'PASS {name} {detail}')
    else: FAIL += 1; print(f'FAIL {name} {detail}')

ALIGN = ('VerticalPair.Leftmost.Outer.AlignToGrid(); '
         'HorizontalBar.Middle.Bottom.AlignToGrid();')

def ft(r, contours=RECT, ppem=16, extra=b''):
    return run_outline(contours, r.bytecode['A'] + extra, ppem=ppem,
                       prep=r.prep_bytecode, fpgm=r.fpgm_bytecode,
                       cvt=r.cvt or None)

# ---------- C09: TH206+TH237 simultaneous, code order, warnings-only ----------
# when 8..60 (out of DELTAP band 9..56 -> TH206) with disp 36/64 px
# (not a 1/8 step -> TH237).  Inner edge pts 1,2 shift +36 at ppem16,
# no shift at ppem61 (outside when range).
r = compile_source(
    f'glyph("A") {{ {ALIGN} when (ppem) {{ '
    'in 8..60 => VerticalPair.Leftmost.Inner.ShiftX(0.5625.px); } }')
case('C09-codes-order', r.ok and r.codes == ['TH206', 'TH237'],
     f'ok={r.ok} codes={r.codes}')
case('C09-warnings-only-generates', bool(r.bytecode.get('A')),
     f'len={len(r.bytecode.get("A", b""))}')
# Inner edge scaled x=450 at ppem16; SHPIX +36 -> 486.  (Align-only
# base is 464 because IUP shifts untouched inner points by the outer
# snap delta; touching them in the when arm removes that IUP shift,
# so the discriminating expectation is the absolute 486, and +4 over
# the 0.5px/32-unit variant.)
got16 = ft(r, ppem=16)
r32 = compile_source(
    f'glyph("A") {{ {ALIGN} when (ppem) {{ '
    'in 8..60 => VerticalPair.Leftmost.Inner.ShiftX(0.5.px); } }')
got32 = ft(r32, ppem=16)
case('C09-ft-shift36', all(got16[b][1][0] == 486
                            and got16[b][2][0] == 486
                            and got16[b][1][0] - got32[b][1][0] == 4
                            for b in got16),
     f'got36={got16} got32={got32}')
base61 = ft(compile_source(f'glyph("A") {{ {ALIGN} }}'), ppem=61)
got61 = ft(r, ppem=61)
case('C09-ft-outside-range', all(got61[b][1][0] == base61[b][1][0]
                                 for b in got61),
     f'base={base61} got={got61}')
# negative control: in-band range + 1/8 step -> no warnings
r0 = compile_source(
    f'glyph("A") {{ {ALIGN} when (ppem) {{ '
    'in 9..56 => VerticalPair.Leftmost.Inner.ShiftX(0.5.px); } }')
case('C09-no-warning-control', r0.ok and r0.codes == [], f'codes={r0.codes}')
# fatal suppresses warnings and output (same when, DoF unresolved)
rf = compile_source(
    'glyph("A") { when (ppem) { '
    'in 8..60 => VerticalPair.Leftmost.Inner.ShiftX(0.5625.px); } }')
case('C09-fatal-suppresses', not rf.ok and rf.codes == ['TH002']
     and rf.bytecode == {}, f'codes={rf.codes}')

# ---------- E05: blank glyph TH069 for compute/asm/when/stab ----------
E05 = {
    'compute': 'glyph("A") { compute { var x: int = 1; } }',
    'asm': 'glyph("A") { unsafe(AllowStackGlitch) { '
           'asm { PUSHB[0] 1; POP[]; } } }',
    'when': 'glyph("A") { when (ppem) { '
            'in 8..60 => VerticalPair.Leftmost.Inner.ShiftX(0.5.px); } }',
    'stab': 'unsafe(AllowCorruptor) glyph("A") { '
            'stab { interval = 2.frames; '
            'displacement { default = 0.5.px; } } }',
}
for name, src in E05.items():
    r = compile_source(src, {'A': []})
    case(f'E05-{name}-th069', not r.ok and r.codes == ['TH069']
         and r.bytecode == {}, f'codes={r.codes}')
# adversarial: same words in comment / glyph-name string must not fire
r = compile_source(
    'glyph("A") { /* compute { } asm { } when stab */ } '
    '// compute asm when stab\n', {'A': []})
case('E05-comment-no-fire', r.ok and r.codes == [], f'codes={r.codes}')
r = compile_source('glyph("compute") { }', {'compute': []})
case('E05-string-no-fire', r.ok and r.codes == [], f'codes={r.codes}')
# non-blank control: compute on a real outline is accepted
r = compile_source(
    f'glyph("A") {{ compute {{ var x: int = 1; }} {ALIGN} }}')
case('E05-nonblank-ok', r.ok and r.codes == [], f'codes={r.codes}')

# ---------- E07: compound assignment canonical order ----------
# t[1]=20; t[idx()] += rhs(); idx increments cnt and returns 1,
# rhs clobbers t[1]=999 and returns 5.
# canonical: idx once (cnt=1), old=20 read before rhs, store 25.
# wrong orders give t[1]=1004 (old after rhs) or cnt=2 (idx twice).
# Slots: reserved0, cnt=1, shadow S=[cnt,t[0..3]] (dynamic-index
# compound write shadows all tape) slots2-6, tape base=7 (t[1]=8).  Observe by shifting
# pt0 by t[1] + cnt*64 (26.6): aligned pt0 x=64 -> 64+25+64=153.
SRC_E07 = (
    'tape<int, 4> t; prep { var cnt: int = 0; } '
    'fpgm { fn idx(p: int) -> int { cnt += 1; return 1; } '
    'fn rhs(p: int) -> int { t[1] = 999; return 5; } } '
    f'glyph("A") {{ compute {{ t[1] = 20; t[idx(0)] += rhs(0); }} '
    f'{ALIGN} }}')
r = compile_source(SRC_E07)
case('E07-compiles', r.ok and r.codes == [], f'codes={r.codes}')
obs = (op('SVTCA1') + pushb([0]) + PCS(8) + op('RS') + op('SHPIX')
       + pushb([0]) + PCS(1) + op('RS') + PCS(4096) + op('MUL')
       + op('SHPIX'))
pts = ft(r, extra=obs)
case('E07-order-ft', all(pts[b][0][0] == 153 for b in pts),
     f'pts={pts} want pt0.x=153 (t[1]=25,cnt=1); '
     'old-after-rhs would be 1132, idx-twice 217')
# scalar compound: x=20; x += rhs2() where rhs2 clobbers x=999, returns 5
# old value is read before rhs in bin evaluation -> x=25, observed via
# prep global res (slot1) shift: 64+25=89.
SRC_E07B = (
    'prep { var x: int = 0; } '
    'fpgm { fn rhs2(p: int) -> int { x = 999; return 5; } } '
    f'glyph("A") {{ compute {{ x = 20; x += rhs2(0); }} {ALIGN} }}')
r = compile_source(SRC_E07B)
obs = op('SVTCA1') + pushb([0]) + PCS(1) + op('RS') + op('SHPIX')
pts = ft(r, extra=obs)
case('E07-scalar-order-ft', r.ok and all(pts[b][0][0] == 89 for b in pts),
     f'codes={r.codes} pts={pts} want pt0.x=89 (x=25)')
# other compound operators through the same path (helper-backed / and <<)
SRC_E07C = (
    'tape<int, 4> t; prep { var res: int = 0; } '
    f'glyph("A") {{ compute {{ t[0] = 100; t[0] /= 7; t[1] = 3; '
    f't[1] <<= 4; res = t[0] * 100 + t[1]; }} {ALIGN} }}')
r = compile_source(SRC_E07C)
# slots: reserved0 res=1 tape base=2; res=14*100+48=1448 -> 64+1448
obs = op('SVTCA1') + pushb([0]) + PCS(1) + op('RS') + op('SHPIX')
pts = ft(r, extra=obs)
case('E07-div-shift-ft', r.ok and all(pts[b][0][0] == 1512 for b in pts),
     f'codes={r.codes} pts={pts} want pt0.x=1512 (res=1448)')

# ---------- E08: argument evaluation left-to-right, nested ----------
# inc() increments n and returns it.  L2R: f(1, 2, g(3,4)=34) = 154, n=4.
# R2L would give different values.  Slots: reserved0 n=1 res=2.
# Observe pt0 shift res + n*64: 64+154+256=474.
SRC_E08 = (
    'prep { var n: int = 0; var res: int = 0; } '
    'fpgm { fn inc(p: int) -> int { n += 1; return n; } '
    'fn f(a: int, b: int, c: int) -> int { return a * 100 + b * 10 + c; } '
    'fn g(a: int, b: int) -> int { return a * 10 + b; } } '
    f'glyph("A") {{ compute {{ res = f(inc(0), inc(0), '
    f'g(inc(0), inc(0))); }} {ALIGN} }}')
r = compile_source(SRC_E08)
obs = (op('SVTCA1') + pushb([0]) + PCS(2) + op('RS') + op('SHPIX')
       + pushb([0]) + PCS(1) + op('RS') + PCS(4096) + op('MUL')
       + op('SHPIX'))
pts = ft(r, extra=obs)
case('E08-l2r-nested-ft', r.ok and all(pts[b][0][0] == 474 for b in pts),
     f'codes={r.codes} pts={pts} want pt0.x=474 (res=154,n=4)')

# ---------- C04: representative point = minimum vertex number ----------
# Left edge constituent vertices {0,3} with different x (110 vs 90).
# ppem16 scale 0.5 (26.6): rep=pt0 x110->55 snapped to 64 (delta+9),
# pt3 45+9=54.  If rep were pt3: pt3->64, pt0=74.  Numbering swapped
# contour must flip which physical vertex is representative.
CONT_A = [[(110, 1400, 1), (900, 1400, 1), (900, 0, 1), (90, 0, 1)]]
CONT_B = [[(90, 0, 1), (900, 0, 1), (900, 1400, 1), (110, 1400, 1)]]
# K04: Outer is bbox-centre-distance based (here the right edge),
# so rep-min is tested via .Left explicitly.
SRC_C04 = ('glyph("A") { VerticalPair.Leftmost.Left.AlignToGrid(); '
           'HorizontalBar.Middle.Bottom.AlignToGrid(); }')
r = compile_source(SRC_C04, {'A': CONT_A})
pts = ft(r, contours=CONT_A)
case('C04-rep-min-a', r.ok and all(
    pts[b][0][0] == 64 and pts[b][3][0] == 54 for b in pts),
    f'codes={r.codes} pts={pts} want pt0.x=64 pt3.x=54')
r = compile_source(SRC_C04, {'A': CONT_B})
pts = ft(r, contours=CONT_B)
case('C04-rep-min-b-swapped', r.ok and all(
    pts[b][0][0] == 64 and pts[b][3][0] == 74 for b in pts),
    f'codes={r.codes} pts={pts} want pt0.x=64 pt3.x=74')

# ---------- E04: dead chain diagnostics, non-rejection, exclusion ----------
def chain_src(n, entry=False):
    fns = []
    for i in range(n):
        body = f'return d{i+1}(p);' if i + 1 < n else 'return p;'
        fns.append(f'fn d{i}(p: int) -> int {{ {body} }}')
    src = 'fpgm { ' + ' '.join(fns) + ' fn live(p: int) -> int ' \
          '{ return p + 1; } } prep { var x: int = live(1); }'
    return src
r = compile_source(chain_src(40))
case('E04-dead-chain40-no-reject', r.ok and r.codes == []
     and r.resource.get('reachable') == ['live']
     and r.resource.get('depth') == 1,
     f'codes={r.codes} resource={r.resource}')
case('E04-dead-excluded-from-fpgm', 0 < len(r.fpgm_bytecode) < 40,
     f'fpgm_len={len(r.fpgm_bytecode)} (live only)')
E04_BAD = {
    'recursion': ('fpgm { fn a(p: int) -> int { return b(p); } '
                  'fn b(p: int) -> int { return c(p); } '
                  'fn c(p: int) -> int { return a(p); } }', ['TH019']),
    'undefined': ('fpgm { fn a(p: int) -> int { return b(p); } '
                  'fn b(p: int) -> int { return nosuch(p); } }', ['TH057']),
    'type': ('fpgm { fn a(p: int) -> int { return b(p); } '
             'fn b(p: int) -> int { var x: funits = 1.px; '
             'return p; } }', ['TH104']),
    'argtype': ('fpgm { fn a(p: int) -> int { return b(1.px); } '
                'fn b(p: int) -> int { return p; } }', ['TH104']),
}
for name, (src, want) in E04_BAD.items():
    r = compile_source(src)
    case(f'E04-dead-{name}', not r.ok and r.codes == want,
         f'got={r.codes} want={want}')
# dead fn with huge expression peak alone must not resource-reject
huge = '1+(' * 300 + 'p' + ')' * 300
r = compile_source(f'fpgm {{ fn a(p: int) -> int {{ return {huge}; }} }}')
case('E04-dead-huge-peak-no-reject', r.ok and r.codes == []
     and r.fpgm_bytecode == b'', f'codes={r.codes}')

print(f'{PASS}/{PASS+FAIL} PASS (reference-model scope; '
      'acceptance headline unchanged)')
for u in UNINTEGRATED:
    print(f'FAIL unintegrated: {u}')
sys.exit(0 if FAIL == 0 else 1)
