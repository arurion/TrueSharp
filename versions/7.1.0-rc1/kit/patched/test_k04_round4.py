#!/usr/bin/env python3
"""K04 round4: 200-vertex polygonal performance, result-invariant
speedups only (scanline crossing cache with prefix/zero/small-gap
indices, line-key snap test, parallel crit columns, keep-list
interval construction, integer crit-filter fallback, per-pairing
coverage context).

Equivalence is asserted against (a) a brute-force all-critical
subdivision with the exact scanline predicate, (b) direct
float-vs-exact scanline comparisons including the no-line-keys
route, and (c) extraction snapshot hashes recorded from the
round3 implementation before the round4 changes.
Residual FAILs are recorded in reports/round4-k04.md; this file
asserts only what round4 claims.  No GA/completion claim.
"""
import hashlib
import os
import random
import sys
import time
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extraction as ex

PASS = FAIL = 0


def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"PASS {name}")
    else:
        FAIL += 1
        print(f"FAIL {name} {detail}")


# --- brute-force reference --------------------------------------
def brute_coverage(contours, a, b, axis, crit_all=None):
    lo = Fraction(max(a['lo'], b['lo']))
    hi = Fraction(min(a['hi'], b['hi']))
    if hi <= lo:
        return Fraction(0)
    segs, crit = ex._mat_ctx(contours, axis)
    if crit_all is None:
        crit_all = crit
    crit = sorted({lo, hi} | {u for u in crit_all if lo < u < hi})
    covered = Fraction(0)
    for u_lo, u_hi in zip(crit, crit[1:]):
        u = (u_lo + u_hi) / 2
        if ex._scanline_ok(segs, u, ex._edge_v_at(a, axis, u),
                           ex._edge_v_at(b, axis, u)):
            covered += u_hi - u_lo
    return covered / (hi - lo)


THRESH = Fraction(1, 2) - Fraction(1, 10 ** 9)


def compare_pairs(name, contours):
    compared = mismatch = 0
    for axis, axis_y in (('X', False), ('Y', True)):
        edges = ex._candidate_edges(contours, axis_y)
        for ea in edges:
            for eb in edges:
                if eb['coord'] <= ea['coord']:
                    continue
                if min(ea['hi'], eb['hi']) \
                        - max(ea['lo'], eb['lo']) <= 0:
                    continue
                compared += 1
                fast = ex.material_coverage(contours, ea, eb, axis)
                slow = brute_coverage(contours, ea, eb, axis)
                dec = ex._coverage_exact(contours, ea, eb, axis,
                                         decision=True)
                if fast != slow or dec != (slow >= THRESH):
                    mismatch += 1
    check(f"{name}: fast == brute ({compared} pairs)",
          compared > 0 and mismatch == 0, f"mismatch={mismatch}")
    return compared


# Random self-intersecting polygons (new seeds vs round3).
for seed in range(3000, 3006):
    rng = random.Random(seed)
    c = [[(rng.randrange(0, 1000), rng.randrange(0, 1400), 1)
          for _ in range(30)]]
    compare_pairs(f"random30 seed{seed}", c)

for seed in (3006, 3007):
    rng = random.Random(seed)
    c = [[(rng.randrange(0, 1000), rng.randrange(0, 1400), 1)
          for _ in range(45)]]
    compare_pairs(f"random45 seed{seed}", c)

# Structured shapes: holes, collinear splits, duplicate and
# shared vertices, bowtie, slanted, negative, large scale,
# half-integer float coordinates, overlapping contours.
rect = [(0, 0, 1), (500, 0, 1), (500, 700, 1), (0, 700, 1)]
hole = [(100, 100, 1), (100, 300, 1), (200, 300, 1), (200, 100, 1)]
compare_pairs("rect+hole", [rect, hole])
compare_pairs("collinear split + duplicates",
              [[(0, 0, 1), (250, 0, 1), (500, 0, 1), (500, 0, 1),
                (500, 700, 1), (0, 700, 1), (0, 350, 1)]])
compare_pairs("bowtie",
              [[(0, 0, 1), (600, 700, 1), (600, 0, 1),
                (0, 700, 1)]])
compare_pairs("slanted parallelogram",
              [[(0, 0, 1), (500, 100, 1), (600, 800, 1),
                (100, 700, 1)]])
compare_pairs("negative coords",
              [[(-500, -700, 1), (100, -700, 1), (100, 200, 1),
                (-500, 200, 1)],
               [(-400, -600, 1), (-400, -100, 1), (-200, -100, 1),
                (-200, -600, 1)]])
compare_pairs("large scale x100000",
              [[(x * 100000, y * 100000, 1) for (x, y, _o) in rect],
               [(x * 100000, y * 100000, 1) for (x, y, _o) in hole]])
# Half-integer Fraction coordinates: segment/boundary line
# keys and integer coeffs are all None, exercising the exact
# fallback routes.  (Half-integer float contour coordinates
# are rejected upstream in _candidate_edges_uncached --
# Fraction(float, 2) -- in round3 as well; fabricated float
# boundary lines are covered below.)
_h = Fraction(1, 2)
compare_pairs("half-integer Fraction coords",
              [[(_h, _h, 1), (500 + _h, 10 + _h, 1),
                (490 + _h, 700 + _h, 1), (10 + _h, 690 + _h, 1)],
               [(100 + _h, 100 + _h, 1), (100 + _h, 300 + _h, 1),
                (200 + _h, 300 + _h, 1), (200 + _h, 100 + _h, 1)]])
compare_pairs("overlapping contours",
              [rect,
               [(250, 100, 1), (750, 100, 1), (750, 800, 1),
                (250, 800, 1)]])
compare_pairs("thin bar",
              [[(0, 0, 1), (900, 0, 1), (900, 20, 1), (0, 20, 1)]])

# Fabricated edges: u-constant boundary lines (du == 0 coeff
# branch), crossing boundary lines, crossing exactly at a kept
# critical point (dedup), degenerate point edge.
square = [[(0, 0, 1), (1000, 0, 1), (1000, 1000, 1), (0, 1000, 1)]]
pent = [[(0, 0, 1), (1000, 0, 1), (1000, 1000, 1), (500, 500, 1),
         (0, 1000, 1)]]


def fab(p, q):
    return dict(p=p, q=q, lo=Fraction(0), hi=Fraction(1000),
                coord=Fraction(0), interior=1, pts=[0, 1],
                contour=0)


fab_cases = [
    ("u-constant both", square,
     fab((100, 0, 1), (100, 200, 1)), fab((500, 400, 1),
                                          (500, 600, 1))),
    ("u-constant one", square,
     fab((100, 0, 1), (100, 200, 1)), fab((0, 800, 1),
                                          (1000, 800, 1))),
    ("crossing lines", square,
     fab((0, 0, 1), (1000, 1000, 1)), fab((0, 1000, 1),
                                           (1000, 0, 1))),
    ("crossing at kept crit", pent,
     fab((0, 0, 1), (1000, 1000, 1)), fab((0, 1000, 1),
                                           (1000, 0, 1))),
    ("degenerate point edge", square,
     fab((500, 100, 1), (500, 100, 1)), fab((0, 800, 1),
                                            (1000, 800, 1))),
    ("half-integer lines", square,
     fab((0.5, 100.5, 1), (999.5, 200.5, 1)),
     fab((0.5, 800.5, 1), (999.5, 700.5, 1))),
]
for name, contours, ea, eb in fab_cases:
    fast = ex.material_coverage(contours, ea, eb, 'Y')
    slow = brute_coverage(contours, ea, eb, 'Y')
    dec = ex._coverage_exact(contours, ea, eb, 'Y', decision=True)
    check(f"fabricated {name}: fast == brute",
          fast == slow and dec == (slow >= THRESH),
          f"fast={fast} slow={slow} dec={dec}")

# Artificial critical set: two crit u closer than float
# resolution at this scale (small-gap exact-sort path) and a
# crit exactly at the boundary-line crossing (dedup path).
try:
    segs, _crit = ex._mat_ctx(square, 'Y')
    custom = {
        Fraction(250): {Fraction(250)},
        Fraction(500): {Fraction(500)},
        Fraction(500) + Fraction(1, 10 ** 12): {Fraction(500)},
        Fraction(750): {Fraction(750)},
    }
    ea = fab((0, 0, 1), (1000, 1000, 1))
    eb = fab((0, 1000, 1), (1000, 0, 1))
    slow = brute_coverage(square, ea, eb, 'Y', crit_all=custom)
    orig = ex._mat_ctx
    ex._mat_ctx = lambda contours, axis: (segs, custom)
    try:
        fast = ex._coverage_exact(square, ea, eb, 'Y')
        dec = ex._coverage_exact(square, ea, eb, 'Y',
                                 decision=True)
    finally:
        ex._mat_ctx = orig
    check("artificial small-gap crit set: fast == brute",
          fast == slow and dec == (slow >= THRESH),
          f"fast={fast} slow={slow} dec={dec}")
except Exception as e:  # noqa: BLE001
    check("artificial small-gap crit set", False, repr(e))

# --- line-key units ----------------------------------------------
check("line key collinear same",
      ex._line_key(0, 0, 10, 10) == ex._line_key(20, 20, 5, 5)
      == ex._line_key(0, 0, 1, 1))
check("line key parallel distinct",
      ex._line_key(0, 1, 10, 11) != ex._line_key(0, 0, 10, 10))
check("line key degenerate None",
      ex._line_key(3, 3, 3, 3) is None)
check("int coord forms",
      ex._int_coord(5) == 5
      and ex._int_coord(Fraction(6, 2)) == 3
      and ex._int_coord(Fraction(1, 2)) is None
      and ex._int_coord(7.0) == 7
      and ex._int_coord(7.5) is None
      and ex._int_coord(True) is None)

# --- direct scanline float vs exact ------------------------------
rng = random.Random(42)
c60 = [[(rng.randrange(0, 1000), rng.randrange(0, 1400), 1)
        for _ in range(60)]]
scan_compared = scan_mismatch = scan_none = 0
for axis, axis_y in (('X', False), ('Y', True)):
    segs, crit_all = ex._mat_ctx(c60, axis)
    segs_f, scale, cross_cache, seg_keys = ex._segs_float(segs)
    edges = ex._candidate_edges(c60, axis_y)
    crit_sorted = sorted(crit_all)
    us = [float((x + y) / 2)
          for x, y in zip(crit_sorted[::37], crit_sorted[37::37])]
    eps = max(1e-4, scale * 1e-9)
    for ea in edges[::3]:
        for eb in edges[::4]:
            if eb['coord'] <= ea['coord']:
                continue
            lines = tuple(
                (e['p'][0], e['p'][1], e['q'][0], e['q'][1])
                if axis == 'Y' else
                (e['p'][1], e['p'][0], e['q'][1], e['q'][0])
                for e in (ea, eb))
            line_keys = tuple(ex._boundary_line_key(ln)
                              for ln in lines)
            for u in us:
                va = ex._edge_v_float(ea, axis, u)
                vb = ex._edge_v_float(eb, axis, u)
                for vi, (va2, vb2) in enumerate(
                        ((va, vb), (va, va + eps / 2),
                         (va, va + 1.5 * eps), (vb, va))):
                    got = ex._scanline_ok_float(
                        segs_f, segs, scale, u, va2, vb2, lines,
                        cross_cache, line_keys, seg_keys)
                    got_nokeys = ex._scanline_ok_float(
                        segs_f, segs, scale, u, va2, vb2, lines,
                        {}, None, None)
                    scan_compared += 1
                    if got != got_nokeys:
                        scan_mismatch += 1
                        continue
                    if got is None:
                        scan_none += 1
                        continue
                    if vi != 0:
                        # Arbitrary va/vb variants only assert
                        # keys == no-keys above: the snap
                        # semantics treat a collinear crossing
                        # within eps as exactly on the boundary,
                        # so an exact predicate at the float
                        # va/vb is not the reference.
                        continue
                    exact = ex._scanline_ok(
                        segs, Fraction(u),
                        ex._edge_v_at(ea, axis, Fraction(u)),
                        ex._edge_v_at(eb, axis, Fraction(u)))
                    if got != exact:
                        scan_mismatch += 1
check(f"scanline float == exact / no-keys "
      f"({scan_compared} calls, {scan_none} None)",
      scan_compared > 0 and scan_mismatch == 0,
      f"mismatch={scan_mismatch}")

# --- extraction snapshots recorded from round3 -------------------
snapshots = [
    (200, 0, 15, 4,
     '49fc97bdb210701252b603917edd434c5bcc3865371f83fd38afa1'
     'faad310757'),
    (100, 0, 8, 5,
     'c4567a08a8c68d6cf645db655a0771934902ad369b5bf8d954d72e'
     'afb2ba9bf3'),
    (120, 4, 4, 5,
     '8409888a58ef7d86ffcd5b1ff5e01e2fdd296881f6caf95d7e752'
     '43b19d5f988'),
    (80, 1, 3, 0,
     '3092926745d39615e3bad2592e462197bd79b5e48249f7fb4d074'
     '4f6b6c5e370'),
    (80, 2, 8, 5,
     '8045fff26b9d185e942a556af10090c944c77a2954658c2f4cb70'
     '6fea3b5a263'),
    (50, 3, 7, 1,
     '16974767521c024e06bb882c6739db9d78c2c4efeaecfedfca42f'
     '785f25865e3'),
]
for n, seed, ns, nb, want in snapshots:
    rng = random.Random(seed)
    c = [[(rng.randrange(0, 1000), rng.randrange(0, 1400), 1)
          for _ in range(n)]]
    t0 = time.time()
    s = ex.extract_stems(c)
    b = ex.extract_bars(c)
    dt = time.time() - t0
    got = hashlib.sha256(repr((s, b)).encode()).hexdigest()
    # Loose wall bound only: the shared-CPU environment makes
    # tight timing asserts flaky; performance numbers are in
    # reports/round4-k04.md (CPU time + call counts).
    check(f"snapshot n={n} seed={seed} ({dt:.2f}s wall)",
          (len(s), len(b)) == (ns, nb) and got == want
          and dt < 120.0,
          f"counts={(len(s), len(b))} hash={got} {dt:.2f}s")

print(f"{PASS}/{PASS + FAIL} PASS (K04 round4)")
sys.exit(1 if FAIL else 0)
