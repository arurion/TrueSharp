#!/usr/bin/env python3
"""compiler178 system D (F4): extraction work-budget safety cap.

Pins the deterministic work budget in kit/patched/extraction.py:

- normal outlines (straight, curve, composite-like multi-contour,
  CJK-like comb) extract identically with the default cap and with
  an effectively unlimited cap (result invariance below the cap);
- pathological outlines (self-intersecting star, huge vertex
  count) stop with ExtractionWorkLimit instead of running
  unboundedly, deterministically (same outline, cold or warm
  caches, trips the same way);
- explicit specification paths (extreme / curve_extreme, i.e.
  Contour[i].Extremes / raw_pt) stay uncapped on huge outlines;
- the cap is work units, not wall clock: no time source is read
  by the budget machinery.

Counts here are this suite only; not added to acceptance 31.
Not a GA/freeze/completion declaration, and not a performance
guarantee (reports/compiler178-d.md).
"""
import math
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, 'kit', 'patched'))
import extraction as ex  # noqa: E402

PASS = FAIL = 0


def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print(f'FAIL {name} {detail}')


CACHES = ('_EXTRACT_CACHE', '_CAND_CACHE', '_CURVE_CTX_CACHE',
          '_MAT_CACHE', '_SEGS_FLOAT_CACHE', '_CRIT_FLOAT_CACHE',
          '_SECTIONS_CACHE', '_ISOLATE_TEMPLATE_CACHE',
          '_RESULTANT_TEMPLATE_CACHE')


def clear():
    for n in CACHES:
        c = getattr(ex, n, None)
        if c is not None:
            c.clear()


def signature(contours):
    """Extraction result signature (pairs, constituents, coords)."""
    out = []
    for fn in (ex.extract_stems, ex.extract_bars):
        try:
            pairs = fn(contours)
            out.append(tuple(
                (tuple(a['pts']), tuple(b['pts']),
                 str(a['coord']), str(b['coord']),
                 str(a['lo']), str(a['hi']),
                 str(b['lo']), str(b['hi']))
                for a, b in pairs))
        except ex.ExtractionError as e:
            out.append((type(e).__name__, e.code))
    return tuple(out)


H = [[(0, 0, 1), (0, 700, 1), (100, 700, 1), (100, 400, 1),
      (400, 400, 1), (400, 700, 1), (500, 700, 1), (500, 0, 1),
      (400, 0, 1), (400, 300, 1), (100, 300, 1), (100, 0, 1)]]
O = [[(100, 0, 1), (0, 100, 0), (0, 600, 1), (100, 700, 0),
      (400, 700, 1), (500, 600, 0), (500, 100, 1), (400, 0, 0)],
     [(200, 150, 1), (300, 150, 1), (350, 350, 0), (300, 550, 1),
      (200, 550, 1), (150, 350, 0)]]
COMB = [[(0, 0, 1)] + sum(
    [[(i * 100, 1000, 1), (i * 100 + 50, 1000, 1),
      (i * 100 + 50, 200, 1), (i * 100 + 100, 200, 1)]
     for i in range(30)], []) + [(3000, 0, 1)]]


def star(n, curve=False):
    k = n // 2 - 1 if n % 2 == 0 else (n - 1) // 2
    pts = []
    for i in range(n):
        a = 2 * math.pi * ((i * k) % n) / n
        pts.append((round(1000 + 900 * math.cos(a)),
                    round(1000 + 900 * math.sin(a)),
                    0 if curve and i % 2 else 1))
    return [pts]


# --- result invariance below the cap -------------------------------
for name, contours in (('H straight', H), ('O curve+hole', O),
                       ('comb 30 teeth', COMB),
                       ('star straight 60', star(60)),
                       ('star curve 40', star(40, curve=True))):
    clear()
    capped = signature(contours)
    clear()
    saved = ex.WORK_LIMIT
    ex.WORK_LIMIT = 10 ** 15
    try:
        uncapped = signature(contours)
    finally:
        ex.WORK_LIMIT = saved
    check(f'invariance {name}', capped == uncapped,
          f'{capped!r} != {uncapped!r}')
    check(f'no false trip {name}',
          all(not (isinstance(x, tuple) and x
                   and x[0] == 'ExtractionWorkLimit')
              for x in capped))

# selector entry points still work on normal outlines
clear()
check('sel_pair H', ex.sel_pair(H, 'Leftmost')['left']['coord'] == 0)
check('sel_bar H', ex.sel_bar(H, 'Middle') is not None)
check('baseline H', ex.baseline_cap_pts(H, 'Baseline') == [0, 7, 8, 11])

# --- pathological outlines stop with the diagnostic ----------------
# A tiny budget makes the trip fast and deterministic in tests;
# the default-budget trip on genuinely pathological outlines is
# measured in reports/compiler178-d.md.
for name, contours in (('star straight 200', star(200)),
                       ('star curve 100', star(100, curve=True)),
                       ('comb 200 teeth',
                        [[(0, 0, 1)] + sum(
                            [[(i * 100, 1000, 1),
                              (i * 100 + 50, 1000, 1),
                              (i * 100 + 50, 200, 1),
                              (i * 100 + 100, 200, 1)]
                             for i in range(200)], [])
                         + [(20000, 0, 1)]])):
    clear()
    saved = ex.WORK_LIMIT
    ex.WORK_LIMIT = 200000
    try:
        try:
            ex.extract_stems(contours)
            tripped = None
        except ex.ExtractionWorkLimit as e:
            tripped = e
    finally:
        ex.WORK_LIMIT = saved
    check(f'work limit trips {name}', tripped is not None)
    if tripped is not None:
        check(f'work limit code {name}', tripped.code == 'TH070',
              tripped.code)
        check(f'work limit guidance {name}',
              'Extremes' in tripped.msg and 'raw_pt' in tripped.msg,
              tripped.msg)

# determinism: warm caches do not change the trip
clear()
saved = ex.WORK_LIMIT
ex.WORK_LIMIT = 10 ** 15
try:
    ex.extract_stems(star(100, curve=True))  # warm every cache
finally:
    ex.WORK_LIMIT = saved
# (extract cache hit charges 0 by design; clear only that cache so
# the extraction itself reruns over warm sub-caches)
ex._EXTRACT_CACHE.clear()
ex.WORK_LIMIT = 200000
try:
    try:
        ex.extract_stems(star(100, curve=True))
        warm_tripped = False
    except ex.ExtractionWorkLimit:
        warm_tripped = True
finally:
    ex.WORK_LIMIT = saved
check('warm sub-caches still trip', warm_tripped)

# huge vertex count trips before extraction, on every selector API
big = [[(i, 0, 1) for i in range(10002)]
       + [(10001 - i, 500, 1) for i in range(10002)]]
for name, fn in (('extract_stems', lambda: ex.extract_stems(big)),
                 ('extract_bars', lambda: ex.extract_bars(big)),
                 ('sel_pair', lambda: ex.sel_pair(big, 'Leftmost')),
                 ('baseline', lambda: ex.baseline_cap_pts(
                     big, 'Baseline'))):
    clear()
    try:
        fn()
        tripped = False
    except ex.ExtractionWorkLimit:
        tripped = True
    check(f'vertex limit {name}', tripped)

# explicit specification paths stay uncapped on the huge outline
check('extreme uncapped', ex.extreme(big, 0, 'Top') == 10002)
pts, value = ex.curve_extreme(big, 0, 'Top')
check('curve_extreme uncapped', value == 500 and len(pts) == 10002)

# budget machinery reads no wall clock
src = open(os.path.join(ROOT, 'kit', 'patched',
                        'extraction.py')).read()
budget_src = src[src.index('class ExtractionWorkLimit'):
                 src.index('def _validate_contours')]
check('no wall clock in budget',
      'import time' not in budget_src
      and 'time.' not in budget_src
      and 'perf_counter' not in budget_src
      and 'monotonic' not in budget_src)
check('default limits sane',
      ex.WORK_LIMIT >= 50000000 and ex.VERTEX_LIMIT >= 8192,
      f'{ex.WORK_LIMIT} {ex.VERTEX_LIMIT}')

print(f'compiler178 F4 D: PASS {PASS} FAIL {FAIL}')
sys.exit(1 if FAIL else 0)
