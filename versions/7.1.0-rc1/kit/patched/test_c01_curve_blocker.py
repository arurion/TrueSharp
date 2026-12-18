#!/usr/bin/env python3
"""C01 curve-extremum extraction: oracle test through the single entry.

Every case goes through fullpath compile_source(); observable
coordinates are checked on both FreeType builds (ftrun / ftrun2121)
at ppem16 (scale 1/2 in 26.6 units, so 800fu -> 400, snap -> 384).

Oracle (spec draft 3.6.1 items 1-6): curve segments are split at
axis extrema, candidate-edge constituent vertices are the whole
continuous vertex sequence of the physical edge (union over split
sub-segments, implied on-curve points between consecutive off-curve
points included as segment joints), representative = minimum
constituent vertex number, non-representatives follow by SHP, and
pairing requires true scanline material identity (nonzero winding
of the actual quadratic outline, coverage >= 1/2).

Formerly the C01 blocker oracle (3/6, exit 1): asymmetric extremum
and implied-on-curve constituent loss, and chord-approximated
material判定 silently selecting a pair across a counter void.
Now the regression oracle for the fix; it must not be folded into
the acceptance headline (PASS 24 / reference 7 / FAIL 0, unchanged).
"""
import os, sys
from fractions import Fraction
_BASE = os.environ.get('TS_VT_DIR', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _BASE); os.chdir(_BASE)
from fullpath import compile_source
from stage2_cases import run_outline
from stage4_cases import material_coverage, extract_bars, extract_stems

PASS = FAIL = 0
def case(name, ok, detail=''):
    global PASS, FAIL
    if ok: PASS += 1; print(f'PASS {name} {detail}')
    else: FAIL += 1; print(f'FAIL {name} {detail}')

SRC = ('glyph("A") { VerticalPair.Leftmost.Outer.AlignToGrid(); '
       'HorizontalBar.Middle.Bottom.AlignToGrid(); '
       'HorizontalBar.Middle.Top.AlignToGrid(); }')

def ft(cont):
    r = compile_source(SRC, {'A': cont})
    if not r.ok:
        return r, None
    return r, run_outline(cont, r.bytecode['A'], ppem=16,
                          prep=r.prep_bytecode, fpgm=r.fpgm_bytecode)

def quad_extremum(p0, p1, p2, axis):
    """Exact interior axis extremum of a quadratic Bezier, or None."""
    a, b, c = (Fraction(p[axis]) for p in (p0, p1, p2))
    den = a - 2 * b + c
    if den == 0:
        return None
    t = (a - b) / den
    if not (0 < t < 1):
        return None
    pt = tuple((1 - t) ** 2 * Fraction(p0[i])
               + 2 * (1 - t) * t * Fraction(p1[i])
               + t ** 2 * Fraction(p2[i]) for i in (0, 1))
    return t, pt

# ---------- symmetric multi-extremum: constituent union works ----------
# Middle bar bottom sags (extremum (550,570)), top bulges (550,830):
# two extrema in one contour.  Constituents bottom {4,5,6} rep 4,
# top {7,8,9} rep 7; rep y800fu -> 400 -> snap 384 (delta -16),
# off-curve follower 860fu -> 430 - 16 = 414, endpoint 384.
SYM = [[(100, 0, 1), (900, 0, 1), (900, 200, 1), (300, 200, 1),
        (300, 600, 1), (550, 540, 0), (800, 600, 1), (800, 800, 1),
        (550, 860, 0), (300, 800, 1), (300, 1200, 1), (900, 1200, 1),
        (900, 1400, 1), (100, 1400, 1)]]
ext_b = quad_extremum(SYM[0][4], SYM[0][5], SYM[0][6], 1)
ext_t = quad_extremum(SYM[0][7], SYM[0][8], SYM[0][9], 1)
r, pts = ft(SYM)
case('C01-sym-multi-extremum-ft',
     ext_b == (Fraction(1, 2), (Fraction(550), Fraction(570)))
     and ext_t == (Fraction(1, 2), (Fraction(550), Fraction(830)))
     and r.ok and r.codes == [] and pts is not None
     and all(pts[b][4][1] == 320 and pts[b][5][1] == 290
             and pts[b][6][1] == 320 and pts[b][7][1] == 384
             and pts[b][8][1] == 414 and pts[b][9][1] == 384
             for b in pts),
     f'extrema={ext_b},{ext_t} codes={r.codes} pts={pts}')

# ---------- collinear constituent integration incl. cyclic wrap ----------
# Middle bar bottom has a collinear intermediate vertex; rotating the
# contour so the constituent sequence wraps the start must keep the
# union (rep = minimum number) and the same snapped coordinates.
E0 = [(100, 0, 1), (900, 0, 1), (900, 200, 1), (300, 200, 1),
      (300, 600, 1), (500, 600, 1), (800, 600, 1), (800, 800, 1),
      (300, 800, 1), (300, 1200, 1), (900, 1200, 1), (900, 1400, 1),
      (100, 1400, 1)]
r, pts = ft([E0])
case('C01-collinear-constituents-ft',
     r.ok and pts is not None
     and all(pts[b][4][1] == pts[b][5][1] == pts[b][6][1] == 320
             and pts[b][7][1] == pts[b][8][1] == 384 for b in pts),
     f'codes={r.codes} pts={pts}')
rot = E0[5:] + E0[:5]      # bottom constituents become {0,1,12}
r, pts = ft([rot])
case('C01-wrap-constituents-ft',
     r.ok and pts is not None
     and all(pts[b][0][1] == pts[b][1][1] == pts[b][12][1] == 320
             for b in pts),
     f'codes={r.codes} pts={pts}')

# ---------- BLOCKER 1: asymmetric extremum constituent loss ----------
# Top quad (800,800) off(350,860) (300,800): y-extremum at t=1/2 is
# (450,830); split secants slope 30/150=0.20 and 30/350, both within
# the 0.25 direction threshold, so the whole top edge constituents
# are {6,7,8}, rep 6.  The chord segment (350,860)-(300,800) has
# slope 60/50=1.2 and is rejected by the chord extractor, leaving
# constituents {6,7} only: pt8 is not SHP-followed and IUP leaves it
# at 392 instead of the oracle 384 (400 scaled, rep delta -16).
ASYM = [[(100, 0, 1), (900, 0, 1), (900, 200, 1), (300, 200, 1),
         (300, 600, 1), (800, 600, 1), (800, 800, 1), (350, 860, 0),
         (300, 800, 1), (300, 1200, 1), (900, 1200, 1),
         (900, 1400, 1), (100, 1400, 1)]]
ext = quad_extremum(ASYM[0][6], ASYM[0][7], ASYM[0][8], 1)
r, pts = ft(ASYM)
case('C01-asym-extremum-constituents-ft',
     ext == (Fraction(1, 2), (Fraction(450), Fraction(830)))
     and r.ok and pts is not None
     and all(pts[b][6][1] == 384 and pts[b][7][1] == 414
             and pts[b][8][1] == 384 for b in pts),
     f'extremum={ext} codes={r.codes} '
     f'pt6/7/8.y={[(pts[b][6][1], pts[b][7][1], pts[b][8][1]) for b in pts] if pts else None} '
     'oracle (384,414,384)')

# ---------- BLOCKER 2: implied on-curve constituent loss ----------
# Top edge (800,800) off(650,880) off(450,880) (300,800) has an
# implied on-curve joint at (550,880) with no vertex number.  Oracle
# constituents are the original vertices {6,7,8,9}, rep 6 (y800 ->
# snap 384, delta -16; off-curve followers 880fu -> 440-16=424).
# The chord extractor keeps only the off-off chord {7,8}, rep 7,
# snapping the control points to 448 and leaving endpoints at 411.
IMP = [[(100, 0, 1), (900, 0, 1), (900, 200, 1), (300, 200, 1),
        (300, 600, 1), (800, 600, 1), (800, 800, 1), (650, 880, 0),
        (450, 880, 0), (300, 800, 1), (300, 1200, 1), (900, 1200, 1),
        (900, 1400, 1), (100, 1400, 1)]]
r, pts = ft(IMP)
case('C01-implied-oncurve-constituents-ft',
     r.ok and pts is not None
     and all(pts[b][6][1] == 384 and pts[b][7][1] == 424
             and pts[b][8][1] == 424 and pts[b][9][1] == 384
             for b in pts),
     f'codes={r.codes} '
     f'pt6/7/8/9.y={[(pts[b][6][1], pts[b][7][1], pts[b][8][1], pts[b][9][1]) for b in pts] if pts else None} '
     'oracle (384,424,424,384)')

# ---------- BLOCKER 3: chord material判定 fabricates a bar ----------
# (fixed: true quadratic winding + same-section pairing prohibition)
# Middle bar (y600..800) contains a counter whose left boundary is
# the quad (400,650) off(700,700) (400,750) (true extremum x=550 at
# t=1/2).  True material coverage of the middle pair is 2/5 < 1/2
# (counter spans x400..700), and the counter chord pair
# (400,650)-(700,700) / (700,700)-(400,750) bounds void between the
# chord lines, coverage 0.  Chord-approximated material判定 instead
# gave the counter chord pair coverage 1 (the chord polygon through
# the control point cancels the counter winding), silently selected
# it as HorizontalBar.Middle, and generated code snapping counter
# points.  With true winding the counter pair is excluded (the two
# chords also belong to one curve section, which must not oppose
# itself).  What remains in the central band are the two real
# sub-bars bottom600->counter-bottom650 and counter-top750->top800,
# equal overlap (300) and equal centre distance (75): a genuine tie,
# so the oracle is TH067 (candidate exists, not unique; spec 3.6.1
# item 7), not TH004 and never silent generation.  (The original
# oracle said TH004, overlooking the sub-bars; corrected with the
# sub-bar assertions below so the tie reason is checked, not assumed.)
HOLE = [[(100, 0, 1), (900, 0, 1), (900, 200, 1), (300, 200, 1),
         (300, 600, 1), (800, 600, 1), (800, 800, 1), (300, 800, 1),
         (300, 1200, 1), (900, 1200, 1), (900, 1400, 1),
         (100, 1400, 1)],
        [(400, 650, 1), (700, 700, 0), (400, 750, 1), (700, 750, 1),
         (700, 650, 1)]]
ext = quad_extremum(HOLE[1][0], HOLE[1][1], HOLE[1][2], 0)
chord_cov = material_coverage(
    HOLE,
    dict(pts=[12, 13], coord=675, lo=400, hi=700, contour=1,
         interior=-1, p=(400, 650, 1), q=(700, 700, 0)),
    dict(pts=[13, 14], coord=725, lo=400, hi=700, contour=1,
         interior=1, p=(700, 700, 0), q=(400, 750, 1)), 'Y')
r = compile_source(SRC, {'A': HOLE})
pts = None
if r.ok:
    pts = run_outline(HOLE, r.bytecode['A'], ppem=16,
                      prep=r.prep_bytecode, fpgm=r.fpgm_bytecode)
mid_cov = material_coverage(
    HOLE,
    dict(pts=[4, 5], coord=600, lo=300, hi=800, contour=0,
         interior=-1, p=(300, 600, 1), q=(800, 600, 1)),
    dict(pts=[6, 7], coord=800, lo=300, hi=800, contour=0,
         interior=1, p=(800, 800, 1), q=(300, 800, 1)), 'Y')
bar_pairs = {(tuple(a['pts']), tuple(b['pts']))
             for a, b in extract_bars(HOLE)}
case('C01-chord-material-no-fabricated-bar',
     ext == (Fraction(1, 2), (Fraction(550), Fraction(700)))
     and chord_cov == 0 and mid_cov == Fraction(2, 5)
     and ((12, 13), (13, 14)) not in bar_pairs
     and ((4, 5), (12, 16)) in bar_pairs
     and ((14, 15), (6, 7)) in bar_pairs
     and not r.ok and r.codes == ['TH067'] and r.bytecode == {},
     f'extremum={ext} chord_coverage_counter_pair={chord_cov} '
     f'middle_coverage={mid_cov} bar_pairs={sorted(bar_pairs)} '
     f'codes={r.codes} ok={r.ok} '
     'oracle TH067 (sub-bar tie), no output')


# ---------- boundary / adversarial additions ----------
# Transposed HOLE: the same void must not fabricate a vertical stem;
# sub-stems (600->650, 750->800) remain, counter chords never pair.
TR = [[(y, x, f) for x, y, f in c] for c in HOLE]
stem_pairs = {(tuple(a['pts']), tuple(b['pts']))
              for a, b in extract_stems(TR)}
case('C01-transposed-no-fabricated-stem',
     ((12, 13), (13, 14)) not in stem_pairs
     and ((4, 5), (12, 16)) in stem_pairs
     and ((14, 15), (6, 7)) in stem_pairs,
     f'stem_pairs={sorted(stem_pairs)}')

# Curved-counter coverage exactly 1/2 (counter right edge x=650, void
# width 250 of overlap 500) and +-1 funit either side: the >=1/2
# boundary is decided on the true curve, not the chord polygon.
def _mid_cov(rx):
    H = [HOLE[0], [(400, 650, 1), (550, 700, 0), (400, 750, 1),
                   (rx, 750, 1), (rx, 650, 1)]]
    return material_coverage(
        H, dict(pts=[4, 5], coord=600, lo=300, hi=800, contour=0,
                interior=-1, p=(300, 600, 1), q=(800, 600, 1)),
        dict(pts=[6, 7], coord=800, lo=300, hi=800, contour=0,
             interior=1, p=(800, 800, 1), q=(300, 800, 1)), 'Y')
case('C01-curved-coverage-half-boundary',
     _mid_cov(649) == Fraction(251, 500)
     and _mid_cov(650) == Fraction(1, 2)
     and _mid_cov(651) == Fraction(249, 500),
     f'cov649={_mid_cov(649)} cov650={_mid_cov(650)} cov651={_mid_cov(651)}')

# Secant direction threshold boundary: |dy|=0.25|dx| exactly keeps the
# whole curve section as one candidate (constituents {6,7,8}); one
# funit over falls back to chord candidates only ({7,8} here).
def _secant_bars(dy):
    C = [[(100, 0, 1), (900, 0, 1), (900, 200, 1), (300, 200, 1),
          (300, 600, 1), (800, 600, 1), (800, 800, 1), (550, 900, 0),
          (300, 800 + dy, 1), (300, 1200, 1), (900, 1200, 1),
          (900, 1400, 1), (100, 1400, 1)]]
    return {(tuple(a['pts']), tuple(b['pts'])) for a, b in extract_bars(C)}
case('C01-secant-threshold-boundary',
     ((4, 5), (6, 7, 8)) in _secant_bars(125)
     and ((4, 5), (6, 7, 8)) not in _secant_bars(126)
     and ((4, 5), (7, 8)) in _secant_bars(126),
     f'at={sorted(_secant_bars(125))} over={sorted(_secant_bars(126))}')

# All-off-curve contour: one section (spec 3.6.1 item 1), no opposing
# pair, so Middle is TH004 through the single entry, never fabricated.
OVAL = [[(500, 0, 0), (900, 700, 0), (500, 1400, 0), (100, 700, 0)]]
r = compile_source('glyph("A") { HorizontalBar.Middle.Bottom.AlignToGrid(); }',
                   {'A': OVAL})
case('C01-all-offcurve-no-fabrication',
     not r.ok and r.codes == ['TH004'] and r.bytecode == {},
     f'codes={r.codes} ok={r.ok}')

print(f'{PASS}/{PASS+FAIL} PASS (C01 oracle; acceptance headline '
      'unchanged, not folded in)')
sys.exit(0 if FAIL == 0 else 1)
