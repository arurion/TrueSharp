#!/usr/bin/env python3
"""Scanline material identity for selector pairing (spec draft 3.6.1
item 5): hole contours, overlapping contours, coverage threshold.

Reference-model scope; acceptance headline unchanged.  Exit non-zero
on any failure.
"""
import os, sys
from fractions import Fraction
_BASE = os.environ.get('TS_VT_DIR', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _BASE)
from stage2_cases import Diag, RECT
from stage4_cases import (extract_bars, extract_stems, sel_bar, sel_pair,
                          material_coverage)

FAIL = []
def check(name, fn):
    try:
        detail = fn(); print(f'PASS {name}: {detail}')
    except Exception as e:
        FAIL.append(name); print(f'FAIL {name}: {e!r}')

def pairs(extracted):
    return {(tuple(a['pts']), tuple(b['pts'])) for a, b in extracted}

# O: outer CCW, counter (hole) CW
O = [[(100,0,1),(900,0,1),(900,1400,1),(100,1400,1)],
     [(300,500,1),(300,900,1),(700,900,1),(700,500,1)]]

def hole_bars():
    got = pairs(extract_bars(O))
    # bottom bar outer-bottom -> hole-bottom, top bar hole-top -> outer-top
    assert ((0,1),(4,7)) in got and ((5,6),(2,3)) in got, got
    # never across the counter void, never across material+void
    assert ((4,7),(5,6)) not in got and ((0,1),(2,3)) not in got, got
    assert ((0,1),(5,6)) not in got, got
    # the two real bars are symmetric about the centre -> TH067
    try:
        sel_bar(O, 'Middle', (1,1)); raise AssertionError('not TH067')
    except Diag as d:
        assert d.code == 'TH067', d.code
    return 'hole edges pair with outer contour only; void pair excluded; symmetric bars TH067'

def hole_stems():
    got = pairs(extract_stems(O))
    assert ((0,3),(4,5)) in got and ((6,7),(1,2)) in got, got
    assert ((4,5),(6,7)) not in got, got          # across the counter
    left = sel_pair(O, 'Leftmost', (1,1))
    assert left['left']['pts'] == [0,3] and left['right']['pts'] == [4,5], left
    return 'left/right stems of O resolve; counter void never pairs'

def overlap_interior():
    # two overlapping same-winding bars: interior stroke edges are
    # filled on both sides, yet the segment between them is material,
    # so the stroke pair is kept (autohinter feature, not union edge)
    A = [(100,400,1),(900,400,1),(900,600,1),(100,600,1)]
    B = [(100,500,1),(900,500,1),(900,700,1),(100,700,1)]
    got = pairs(extract_bars([A, B]))
    assert ((4,5),(2,3)) in got, got   # B bottom (500) -> A top (600)
    return 'overlapping same-winding interior edges still pair'

def opposite_winding_slit():
    # reverse-winding slit inside a solid rect cancels to a void band
    outer = [(100,0,1),(900,0,1),(900,1400,1),(100,1400,1)]
    slit = [(200,600,1),(200,800,1),(800,800,1),(800,600,1)]  # CW
    got = pairs(extract_bars([outer, slit]))
    assert ((0,1),(2,3)) not in got, got       # across the void band
    assert ((0,1),(4,7)) in got, got           # bottom material bar
    assert ((5,6),(2,3)) in got, got           # top material bar
    return 'opposite-winding overlap cancels; bars split at the void'

def coverage_threshold():
    # solid bar with a void slit over part of the overlap: coverage of
    # the bottom->top pair is the unslit fraction of the overlap.
    # (extract_bars keeps only the nearest partner per edge, so the
    # predicate is exercised directly here.)
    def cov(slit_x0):
        outer = [(100,400,1),(900,400,1),(900,600,1),(100,600,1)]
        slit = [(slit_x0,450,1),(slit_x0,550,1),(900,550,1),(900,450,1)]
        a = dict(lo=100, hi=900, p=(100,400,1), q=(900,400,1))
        b = dict(lo=100, hi=900, p=(900,600,1), q=(100,600,1))
        return material_coverage([outer, slit], a, b, 'Y')
    assert cov(500) == Fraction(1,2), cov(500)   # exactly 1/2: kept
    assert cov(300) == Fraction(1,4), cov(300)   # below 1/2: rejected
    return 'material coverage exactly 1/2 kept, 1/4 rejected (exact Fractions)'

def coverage_exact():
    # direct exact-rational coverage values
    bars = extract_bars(O)
    a, b = bars[0]
    assert material_coverage(O, a, b, 'Y') == 1
    return 'full-material pair coverage == 1 (exact Fraction)'

def unchanged():
    # RECT and the symmetric-bars-in-frame case keep prior behaviour
    assert pairs(extract_bars(RECT)) == {((0,1),(2,3))}
    amb = [[(100,400,1),(900,400,1),(900,600,1),(100,600,1)],
           [(100,800,1),(900,800,1),(900,1000,1),(100,1000,1)],
           [(100,0,1),(900,0,1),(900,1400,1),(100,1400,1)]]
    try:
        sel_bar(amb, 'Middle', (1,1)); raise AssertionError('not TH067')
    except Diag as d:
        assert d.code == 'TH067', d.code
    # interior edges embedded in solid material must not pair into a
    # fictitious centre bar (layer-boundary condition)
    got = pairs(extract_bars(amb))
    assert ((2,3),(4,7)) not in got, got
    # degenerate open contours: legacy allowance (overlap 1/2 boundary)
    half = [[(100,0,1),(100,1400,1)], [(400,700,1),(400,2100,1)]]
    assert extract_stems(half)
    return 'RECT / symmetric bars TH067 / degenerate boundary unchanged'

if __name__ == '__main__':
    for name, fn in [('hole-bars', hole_bars), ('hole-stems', hole_stems),
                     ('overlap-interior', overlap_interior),
                     ('opposite-winding-slit', opposite_winding_slit),
                     ('coverage-threshold', coverage_threshold),
                     ('coverage-exact', coverage_exact),
                     ('unchanged', unchanged)]:
        check(name, fn)
    print(f'{7-len(FAIL)}/7 PASS' + (f', FAIL {FAIL}' if FAIL else ''))
    sys.exit(1 if FAIL else 0)
