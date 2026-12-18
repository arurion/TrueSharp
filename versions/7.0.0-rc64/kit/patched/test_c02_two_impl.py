#!/usr/bin/env python3
"""C02 two-implementation material-identity verification.

B (a01_a05_two_impl.py) is an independent selector-extraction /
scanline-material implementation with certified coverage bounds;
A is stage4_cases (and, for the single-entry cases, fullpath
compile_source + FreeType both builds).  Covers seeded fuzz over
self-intersecting / curved / multi-contour outlines, exact coverage
bounds at the 1/2 boundary, and single-entry generation/diagnostics.

Reference-model scope; acceptance headline PASS 24 / reference 7 /
FAIL 0 unchanged and not folded in.  Exit non-zero on any failure.
"""
import os
import random
import sys
from fractions import Fraction

_BASE = os.environ.get('TS_VT_DIR', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _BASE)
os.chdir(_BASE)
import a01_a05_two_impl as two
from fullpath import compile_source
from stage2_cases import run_outline

PASS = FAIL = 0


def case(name, ok, detail=''):
    global PASS, FAIL
    if ok:
        PASS += 1
        print(f'PASS {name} {detail}')
    else:
        FAIL += 1
        print(f'FAIL {name} {detail}')


def agree(contours):
    for axis_y in (True, False):
        if not two._norm_close(two.a_pairs_norm(contours, axis_y),
                               two.b_pairs_norm(contours, axis_y)):
            return False, f'axis_y={axis_y} pairs differ'
    a_sel = [two.a_select(contours, w)
             for w in ('Leftmost', 'Rightmost', 'Middle')]
    b_sel = [two.b_select(contours, w)
             for w in ('Leftmost', 'Rightmost', 'Middle')]
    if not two._norm_close(a_sel, b_sel):
        return False, f'selectors A={a_sel} B={b_sel}'
    return True, ''


# ---------- seeded fuzz: self-intersecting / curved / multi-contour ----------
def fuzz_cases():
    rng = random.Random(20261217)
    out = []
    # random polygons (frequently self-intersecting), 1-3 contours
    for _ in range(90):
        contours = []
        for _c in range(rng.randint(1, 3)):
            n = rng.randint(3, 8)
            contours.append([(rng.randrange(0, 1001, 50),
                              rng.randrange(0, 1401, 50), 1)
                             for _i in range(n)])
        out.append(contours)
    # random curved contours (mixed on/off, incl. all-off)
    for _ in range(90):
        contours = []
        for _c in range(rng.randint(1, 2)):
            n = rng.randint(3, 7)
            contours.append([(rng.randrange(0, 1001, 50),
                              rng.randrange(0, 1401, 50),
                              rng.randint(0, 1)) for _i in range(n)])
        out.append(contours)
    # template bars with random hole / slit / overlap contours
    for _ in range(60):
        x0 = rng.randrange(100, 600, 25)
        x1 = x0 + rng.randrange(100, 500, 25)
        y0 = rng.randrange(350, 650, 25)
        y1 = y0 + rng.randrange(50, 300, 25)
        kind = rng.randint(0, 3)
        if kind == 0:      # reverse-winding rectangular slit
            inner = [(x0, y0, 1), (x0, y1, 1), (x1, y1, 1), (x1, y0, 1)]
        elif kind == 1:    # same-winding overlapping bar
            inner = [(x0, y0, 1), (x1, y0, 1), (x1, y1, 1), (x0, y1, 1)]
        elif kind == 2:    # curved lens slit
            inner = [(x0, 500, 1), ((x0 + x1) // 2, y1, 0),
                     (x1, 500, 1), ((x0 + x1) // 2, y0, 0)]
        else:              # curved counter
            inner = [(x0, y0, 1), (x1, (y0 + y1) // 2, 0),
                     (x0, y1, 1), (x1, y1, 1), (x1, y0, 1)]
        out.append([[(100, 400, 1), (900, 400, 1), (900, 600, 1),
                     (100, 600, 1)], inner])
    return out


fuzz = fuzz_cases()
bad = []
for i, contours in enumerate(fuzz):
    ok, detail = agree(contours)
    if not ok:
        bad.append((i, detail, contours))
case('C02-fuzz-A-B-agreement', not bad,
     f'{len(fuzz) - len(bad)}/{len(fuzz)} outlines agree '
     f'(pair sets both axes + 3 selectors, seed 20261217)'
     + (f' first bad: {bad[0]}' if bad else ''))

# ---------- certified coverage bounds at the boundary ----------
HOLE0 = [(100, 0, 1), (900, 0, 1), (900, 200, 1), (300, 200, 1),
         (300, 600, 1), (800, 600, 1), (800, 800, 1), (300, 800, 1),
         (300, 1200, 1), (900, 1200, 1), (900, 1400, 1), (100, 1400, 1)]


def bounds_case(name, contours, axis_y, low, high, exact, ok_expected):
    got = two.b_coverage_bounds(contours, axis_y, low, high)
    ok = got is not None and got[0] == ok_expected \
        and got[1] <= exact <= got[2] \
        and got[2] - got[1] < Fraction(1, 10 ** 9)
    case(name, ok, f'B bounds={got} exact={exact}')


for rx, exact, ok_exp in [(649, Fraction(251, 500), True),
                          (650, Fraction(1, 2), True),
                          (651, Fraction(249, 500), False)]:
    bounds_case(f'C02-coverage-boundary-{rx}',
                [HOLE0, [(400, 650, 1), (550, 700, 0), (400, 750, 1),
                         (rx, 750, 1), (rx, 650, 1)]],
                True, (4, 5), (6, 7), exact, ok_exp)

bar = [(100, 400, 1), (900, 400, 1), (900, 600, 1), (100, 600, 1)]
for w, ok_exp in [(399, True), (400, True), (401, False)]:
    x0 = (1000 - w) // 2
    bounds_case(f'C02-coverage-lens-{w}',
                [bar, [(x0, 500, 1), (500, 650, 0), (x0 + w, 500, 1),
                       (500, 350, 0)]],
                True, (0, 1), (2, 3), Fraction(800 - w, 800), ok_exp)

# self-intersecting curve / straight: coverage 0, never fabricated
bounds_case('C02-coverage-self-intersect-curve',
            [[(100, 400, 1), (900, 1000, 0), (900, 400, 1),
              (100, 1000, 0)]],
            False, (0, 3), (1, 2), Fraction(0), False)
bounds_case('C02-coverage-bowtie',
            [[(100, 0, 1), (900, 1400, 1), (900, 0, 1), (100, 1400, 1)]],
            False, (0, 3), (1, 2), Fraction(0), False)

# ---------- single entry: compile_source + FreeType both builds ----------
SRC = ('glyph("A") { VerticalPair.Leftmost.Outer.AlignToGrid(); '
       'HorizontalBar.Middle.Bottom.AlignToGrid(); '
       'HorizontalBar.Middle.Top.AlignToGrid(); }')


def entry(name, contours, codes, expected_pts=None):
    r = compile_source(SRC, {'A': contours})
    ok = r.codes == codes and r.ok == (not codes) \
        and (bool(r.bytecode) == (not codes))
    detail = f'codes={r.codes}'
    if ok and expected_pts is not None:
        pts = run_outline(contours, r.bytecode['A'], ppem=16,
                          prep=r.prep_bytecode, fpgm=r.fpgm_bytecode)
        ok = all(pts[b] == expected_pts for b in pts)
        detail += f' pts={pts}'
    case(name, ok, detail)


# slanted collinear constituents {0,1,2}/{3,4,5} all SHP-follow:
# bottom rep y400->192 (delta -8), top rep y700->320 (delta -30)
entry('C02-entry-slanted-collinear-ft',
      [[(100, 400, 1), (500, 450, 1), (900, 500, 1), (900, 700, 1),
        (500, 650, 1), (100, 600, 1)]],
      [], [(64, 192), (264, 217), (464, 242), (464, 320), (264, 295),
           (64, 270)])
entry('C02-entry-top-split-ft',
      [[(100, 400, 1), (900, 400, 1), (900, 600, 1), (500, 600, 1),
        (100, 600, 1)]],
      [], [(64, 192), (464, 192), (464, 320), (264, 320), (64, 320)])
entry('C02-entry-duplicate-TH067', [bar, list(bar)], ['TH067'])
entry('C02-entry-bowtie-TH004',
      [[(100, 0, 1), (900, 1400, 1), (900, 0, 1), (100, 1400, 1)]],
      ['TH004'])
entry('C02-entry-oval-TH004',
      [[(500, 0, 0), (900, 700, 0), (500, 1400, 0), (100, 700, 0)]],
      ['TH004'])
entry('C02-entry-lens401-TH004',
      [bar, [(299, 500, 1), (500, 650, 0), (700, 500, 1),
             (500, 350, 0)]],
      ['TH004'])
entry('C02-entry-hole-O-TH067',
      [[(100, 0, 1), (900, 0, 1), (900, 1400, 1), (100, 1400, 1)],
       [(300, 500, 1), (300, 900, 1), (700, 900, 1), (700, 500, 1)]],
      ['TH067'])

print(f'{PASS}/{PASS + FAIL} PASS (C02 two-implementation; acceptance '
      f'headline unchanged, not folded in)')
sys.exit(0 if FAIL == 0 else 1)
