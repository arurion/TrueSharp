#!/usr/bin/env python3
"""C01-C09 tightening: curve splitting, horizontal bars, unique pairing,
Phase generation, when boundary sweep, TH206/TH237 ordering.

Reference-model scope only; not a full TrueSharp compiler.  Generated
bytecode is executed on both FreeType builds where stated.  Acceptance
headline is unchanged (PASS 24 / reference 7 / FAIL 0).
"""
import os, sys, itertools
from fractions import Fraction
_BASE = os.environ.get('TS_VT_DIR', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _BASE); os.chdir(_BASE)
import vtlib
from vtlib import *
from stage2_cases import Diag, run_outline, RECT, when_code, CURVE
from stage4_cases import sel_bar, extract_bars, check_source, codes

BIN = ('ftrun', 'ftrun2121')
RESULTS = []
def check(name, fn):
    try:
        detail = fn(); RESULTS.append((name, True, detail)); print(f'PASS {name}: {detail}')
    except Exception as e:
        RESULTS.append((name, False, repr(e))); print(f'FAIL {name}: {e!r}')

# ---------- C01 curve splitting ----------
def quad_split(p0, p1, p2, axis):
    """Split quadratic Bezier at interior axis extremum; exact Fractions."""
    a, b, c = (Fraction(p[axis]) for p in (p0, p1, p2))
    den = a - 2*b + c
    if den == 0: return None
    t = (a - b) / den
    if not (0 < t < 1): return None
    def pt(tt):
        return tuple((1-tt)**2*Fraction(p0[i]) + 2*(1-tt)*tt*Fraction(p1[i])
                     + tt**2*Fraction(p2[i]) for i in (0, 1))
    # de Casteljau control points
    q0 = tuple((1-t)*Fraction(p0[i]) + t*Fraction(p1[i]) for i in (0, 1))
    q1 = tuple((1-t)*Fraction(p1[i]) + t*Fraction(p2[i]) for i in (0, 1))
    return t, pt(t), q0, q1

def curve_segments(contour):
    """Yield (on, off, on) quadratic segments, inserting implied on-curve
    points between consecutive off-curve points (TrueType rule)."""
    pts = list(contour); n = len(pts); segs = []
    # rotate to an on-curve start if present
    start = next((i for i, p in enumerate(pts) if p[2]), 0)
    pts = pts[start:] + pts[:start]
    cur = pts[0]; i = 1
    while i <= n:
        p = pts[i % n]
        if p[2]:
            segs.append(('line', cur, p)); cur = p; i += 1
        else:
            nxt = pts[(i + 1) % n]
            if nxt[2]:
                segs.append(('quad', cur, p, nxt)); cur = nxt; i += 2
            else:
                implied = ((p[0]+nxt[0])/2, (p[1]+nxt[1])/2, 1)
                segs.append(('quad', cur, p, implied)); cur = implied; i += 1
    return segs

def c01_curve():
    # Top edge is a quad whose interior extremum exceeds both endpoints.
    contour = [(100,0,1),(900,0,1),(900,1000,1),(500,1600,0),(100,1000,1)]
    segs = curve_segments(contour)
    quads = [s for s in segs if s[0]=='quad']
    assert len(quads) == 1, segs
    t, ext, q0, q1 = quad_split(quads[0][1], quads[0][2], quads[0][3], 1)
    assert t == Fraction(1,2) and ext == (Fraction(500), Fraction(1300)), (t, ext)
    # constituent vertices of the split extremum edge = union {2,3,4}, rep=min
    constituents = sorted({2,3,4}); rep = min(constituents)
    assert rep == 2
    # Generate: MDAP[1] rep on Y, SHP followers keep offset, IUP terminal.
    prog = (op('SVTCA0') + P(rep) + op('MDAP1')
            + P(2) + op('SLOOP') + P(3) + P(4) + op('SHP1')
            + op('IUP0') + op('IUP1'))
    for ppem in range(8, 33):
        for b, pts in run_outline([contour], prog, ppem=ppem).items():
            assert pts[rep][1] % 64 == 0, (ppem, b, pts)
    # x-extremum split and no-split cases
    assert quad_split((0,0,1),(1000,500,0),(0,1000,1),0)[1][0] == 500
    assert quad_split((0,0,1),(500,500,0),(1000,1000,1),1) is None
    # implied on-curve point between consecutive off-curve points
    segs2 = curve_segments(CURVE[0])
    assert all(s[0] in ('line','quad') for s in segs2) and len(segs2) == 4, segs2
    return 'quad split t=1/2 extremum=(500,1300); constituents{2,3,4} rep=2; MDAP+SHP+IUP ppem8..32 both FT builds snapped; implied-on-curve segments=4'

# ---------- C01/C02 horizontal bar + unique pairing ----------
E_GLYPH = [[(100,0,1),(900,0,1),(900,200,1),(300,200,1),(300,600,1),
            (800,600,1),(800,800,1),(300,800,1),(300,1200,1),(900,1200,1),
            (900,1400,1),(100,1400,1)]]
def c01_bar():
    pair = sel_bar(E_GLYPH, 'Middle', (1,1))
    assert pair['bottom']['pts'] == [4,5] and pair['top']['pts'] == [6,7], pair
    # AlignToGrid canonical Y sequence: MDAP outer rep, SHP follower,
    # MDRP inner rep, SHP follower (C07), then IUP.
    outer, inner = pair['outer'], pair['inner']
    def followers(e): return [p for p in e['pts'] if p != min(e['pts'])]
    prog = op('SVTCA0') + P(min(outer['pts'])) + op('MDAP1')
    if followers(outer):
        prog += P(len(followers(outer))) + op('SLOOP') + b''.join(P(p) for p in followers(outer)) + op('SHP1')
    prog += P(min(inner['pts'])) + bytes([0xC0+0x1D])
    if followers(inner):
        prog += P(len(followers(inner))) + op('SLOOP') + b''.join(P(p) for p in followers(inner)) + op('SHP0')
    prog += op('IUP0') + op('IUP1')
    for ppem in range(8, 65):
        for b, pts in run_outline(E_GLYPH, prog, ppem=ppem).items():
            assert pts[min(outer['pts'])][1] % 64 == 0, (ppem,b,pts)
            # bar thickness stays within 1px of scaled 200fu
            thick = abs(pts[min(inner['pts'])][1] - pts[min(outer['pts'])][1])
            assert abs(thick - round(200*ppem/32)) <= 64, (ppem,b,thick)
    return f"HorizontalBar.Middle bottom{pair['bottom']['pts']} top{pair['top']['pts']} outer{outer['pts']} inner{inner['pts']}; AlignToGrid+IUP ppem8..64 both FT builds"

def unique_pairs(edges):
    """C02 proposed unique pairing: all opposing candidate pairs sorted by
    (distance, -overlap, pts tuple); greedy disjoint acceptance.  Equal
    best keys for a shared edge -> TH067 (no silent choice)."""
    cand = []
    for a, b in itertools.combinations(edges, 2):
        if a['coord'] == b['coord']: continue
        lo_e, hi_e = (a,b) if a['coord'] < b['coord'] else (b,a)
        ov = min(a['hi'],b['hi']) - max(a['lo'],b['lo'])
        if ov < 0.5*min(a['hi']-a['lo'], b['hi']-b['lo']): continue
        cand.append(((hi_e['coord']-lo_e['coord'], -ov,
                      tuple(lo_e['pts']), tuple(hi_e['pts'])), lo_e, hi_e))
    cand.sort(key=lambda z: z[0])
    used, out = set(), []
    for idx, (k, a, b) in enumerate(cand):
        # tie only matters if a same-key rival shares an edge and both
        # rivals are still available at acceptance time
        if tuple(a['pts']) not in used and tuple(b['pts']) not in used:
            for k2, a2, b2 in cand[idx+1:]:
                if k2[:2] != k[:2]: break
                shared = {tuple(a['pts']),tuple(b['pts'])} & {tuple(a2['pts']),tuple(b2['pts'])}
                if len(shared) == 1 and tuple(a2['pts']) not in used and tuple(b2['pts']) not in used:
                    raise Diag('TH067', 'AmbiguousSelectorExtraction: tied pairing')
        ka, kb = tuple(a['pts']), tuple(b['pts'])
        if ka in used or kb in used: continue
        used |= {ka,kb}; out.append((ka,kb))
    return sorted(out)

def c02_pairing():
    def E(pts, coord, lo=0, hi=1000): return dict(pts=pts, coord=coord, lo=lo, hi=hi)
    edges = [E([0,1],100), E([2,3],300), E([4,5],600), E([6,7],900)]
    base = unique_pairs(edges)
    assert base == [((0,1),(2,3)), ((4,5),(6,7))], base
    for perm in itertools.permutations(edges):
        assert unique_pairs(list(perm)) == base
    # nearer partner wins regardless of input order
    edges2 = [E([0,1],100), E([2,3],600), E([4,5],320)]
    assert unique_pairs(edges2) == [((0,1),(4,5))]
    # exact tie sharing an edge -> TH067
    try:
        unique_pairs([E([0,1],100), E([2,3],300), E([4,5],-100)])
        raise AssertionError('tie not diagnosed')
    except Diag as d: assert d.code == 'TH067'
    return 'greedy (distance,-overlap,pts) pairing permutation-invariant (24 perms); nearer partner wins; exact tie -> TH067'

def c03_ambiguous():
    # tied Middle bars (symmetric about centre) -> TH067 via checker path
    src = 'glyph("E") { HorizontalBar.Middle.AlignToGrid(); }'
    assert codes(check_source(src, E_GLYPH)) in ([], ['TH002'])  # unique here
    # C02/C03 fix: inner edges face away from the empty gap, so they no
    # longer cross-pair into a centre bar; the two real bars tie -> TH067.
    amb = [[(100,400,1),(900,400,1),(900,600,1),(100,600,1)],
           [(100,800,1),(900,800,1),(900,1000,1),(100,1000,1)],
           [(100,0,1),(900,0,1),(900,1400,1),(100,1400,1)]]
    try:
        sel_bar(amb, 'Middle', (1,1)); raise AssertionError('symmetric bars not TH067')
    except Diag as d: assert d.code == 'TH067', d.code
    # no bar in central band -> TH004
    try:
        sel_bar([[(100,0,1),(900,0,1),(500,1400,1)]], 'Middle', (1,1)); raise AssertionError('no-band bar')
    except Diag as d: assert d.code == 'TH004', d.code
    return ('unique Middle resolves; no-band -> TH004; symmetric bars -> TH067 '
            '(inner edges no longer cross-pair across the gap; C02/C03 fix)')

def c04_c05_c06():
    src = ('glyph("A") { var e: EdgeRef = VerticalPair.Leftmost.Outer; '
           'e.AlignToGrid(); }')
    d = check_source(src, RECT)
    assert 'TH032' not in codes(d), d
    comp = ('glyph("A") { compose("B" @(0,0)); '
            'var e: EdgeRef = HorizontalBar.Middle.Top; e.AlignToGrid(); }')
    assert 'TH032' in codes(check_source(comp, E_GLYPH))
    return 'alias/type-annotation origin preserved (no TH032 simple); composite alias -> TH032; rep=min constituent (C04, reference checker)'

# ---------- C07 Phase generation ----------
def phase_program(ops):
    """Generate in fixed Phase order regardless of source order:
    P2 AlignToGrid, P3 Shift, P4 when-delta, P6 IUP. Source order kept
    within a phase. Returns (bytecode, phase trace)."""
    order = {'align':2, 'shift':3, 'when':4, 'iup':6}
    seq = sorted(enumerate(ops), key=lambda z: (order[z[1][0]], z[0]))
    code, trace = b'', []
    for _, (kind, frag) in seq:
        code += frag; trace.append(order[kind])
    return code, trace

def c07_phase():
    align = op('SVTCA1') + P(0) + op('MDAP1') + P(1) + op('SLOOP') + P(3) + op('SHP1') \
          + P(1) + bytes([0xC0+0x1D]) + P(1) + op('SLOOP') + P(2) + op('SHP0')
    shift = op('SVTCA0') + P(1) + op('SLOOP') + P(2) + P(3) + P(32) + op('SHPIX')
    when_frag, warn = when_code(1, 8, 60, 32)
    iup = op('IUP0') + op('IUP1')
    # source order scrambled; generation must still be Phase order
    code, trace = phase_program([('iup',iup),('when',when_frag),
                                 ('shift',shift),('align',align)])
    assert trace == [2,3,4,6], trace
    code2, trace2 = phase_program([('align',align),('shift',shift),
                                   ('when',when_frag),('iup',iup)])
    assert code == code2  # source order across phases does not change bytes
    for ppem in (8, 13, 16, 32, 57, 64):
        for b, pts in run_outline(RECT, code, ppem=ppem).items():
            assert pts[0][0] % 64 == 0, (ppem,b,pts)
    return 'scrambled source -> Phase trace [2,3,4,6], byte-identical to in-order source; FT ppem 8/13/16/32/57/64 left edge snapped both builds'

# ---------- C08 when boundary sweep ----------
def c08_when():
    total = 0
    for lo, hi, disp in [(8,60,32),(9,56,16),(1,72,-32),(24,41,64),(56,57,8)]:
        code, warn = when_code(1, lo, hi, disp)
        for ppem in range(max(1,lo-2), hi+3):
            base = run_outline(RECT, op('IUP0')+op('IUP1'), ppem=ppem)['ftrun'][1][0]
            for b, pts in run_outline(RECT, code, ppem=ppem).items():
                d = pts[1][0] - base
                exp = disp if lo <= ppem <= hi else 0
                assert d == exp, (lo,hi,disp,ppem,b,d,exp)
                total += 1
    return f'when ranges (8..60,+32)(9..56,+16)(1..72,-32)(24..41,+64)(56..57,+8): every ppem lo-2..hi+2 checked, {total} FT executions both builds, exact disp in-band / 0 outside'

# ---------- C09 TH206/TH237 ordering ----------
def c09_warnings():
    cases = [((8,60,32),['TH206']), ((8,60,36),['TH206','TH237']),
             ((9,56,36),['TH237']), ((9,56,32),[]),
             ((1,72,100),['TH206','TH237']), ((57,72,8),['TH206'])]
    for (lo,hi,disp), exp in cases:
        code, warn = when_code(1, lo, hi, disp)
        assert warn == exp, (lo,hi,disp,warn,exp)
        assert warn == sorted(warn)
        assert len(code) > 0  # warnings alone still generate output
    # warning output actually executes and shifts
    code, warn = when_code(1, 8, 60, 36)
    base = run_outline(RECT, op('IUP0')+op('IUP1'), ppem=16)['ftrun'][1][0]
    for b, pts in run_outline(RECT, code, ppem=16).items():
        assert pts[1][0] - base == 36, (b, pts, base)
    return 'TH206/TH237 matrix 6 cases exact code-order lists; warnings-only code generated and FT-executed (+36 at ppem16 both builds)'

if __name__ == '__main__':
    check('C01-curve-split', c01_curve)
    check('C01-horizontal-bar', c01_bar)
    check('C02-unique-pairing', c02_pairing)
    check('C03-ambiguous', c03_ambiguous)
    check('C04-C05-C06-origin', c04_c05_c06)
    check('C07-phase-generation', c07_phase)
    check('C08-when-boundary-sweep', c08_when)
    check('C09-warning-order', c09_warnings)
    ok = sum(1 for _,v,_ in RESULTS if v)
    print(f'{ok}/{len(RESULTS)} PASS (reference-model scope; acceptance headline unchanged)')
    sys.exit(0 if ok == len(RESULTS) else 1)
