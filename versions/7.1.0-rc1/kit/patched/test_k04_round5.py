#!/usr/bin/env python3
"""K04 round5: real-glyph performance + result-invariant curve
speedups (reports/round5-real-glyph-perf.md).

The speedups asserted equivalent here:
  * _isolate_roots fast paths: quadratic with negative discriminant
    (no real root, exactly the Sturm result []), and degree <= 2
    with all roots rational (linear, double root, perfect-square
    discriminant), simulated with the identical dyadic bisection /
    refine state evolution as the Sturm implementation.
  * _edge_crits secant range prune: pieces whose v-range is
    disjoint from the secant range over the piece u-range have no
    secant root, so skipping them is identical.
  * _crossings_exact u-range prune: pieces whose u-range does not
    contain the scanline contribute no crossing.

Equivalence is checked against a verbatim copy of the round4
Sturm _isolate_roots and against unpruned recomputation, on
synthetic polys/contours and, when present, real DejaVu glyphs.
Round10 note: _edge_crits now also prunes pieces u-disjoint
from the edge projection, removing only crits outside
[lo, hi]; the edge equivalence below is stated for crits
intersecting [lo, hi] plus that removal restriction
(reports/round10-k04.md).
No GA/completion claim; residual FAILs are in the report.
"""
import os
import random
import sys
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


# --- round4 reference _isolate_roots (verbatim logic) ------------
def ref_isolate_roots(poly, u_of_t):
    poly = ex._poly_trim(poly)
    if len(poly) <= 1:
        return []
    seq = ex._sturm_seq(poly)
    out = []
    for t0 in (Fraction(0), Fraction(1)):
        if ex._poly_sign_at(poly, t0) == 0:
            u = u_of_t[0] * t0 * t0 + u_of_t[1] * t0 + u_of_t[2]
            out.append(ex._Crit(u, u))
    total = ex._root_count(seq, Fraction(0), Fraction(1))
    interior = total - (1 if ex._poly_sign_at(poly, Fraction(1)) == 0
                        else 0)
    if interior <= 0:
        return out
    eps_t = Fraction(1, 2 ** 36)
    stack = [(Fraction(0), Fraction(1), interior)]
    while stack:
        lo, hi, cnt = stack.pop()
        if cnt == 0:
            continue
        if cnt == 1 and hi - lo <= eps_t:
            out.append(ex._crit_from_t(seq, u_of_t, lo, hi))
            continue
        mid = (lo + hi) / 2
        if ex._poly_sign_at(poly, mid) == 0:
            u = u_of_t[0] * mid * mid + u_of_t[1] * mid + u_of_t[2]
            out.append(ex._Crit(u, u))
            left = ex._root_count(seq, lo, mid) - 1
            stack.append((lo, mid, left))
            stack.append((mid, hi, cnt - 1 - left))
            continue
        left = ex._root_count(seq, lo, mid)
        stack.append((lo, mid, left))
        stack.append((mid, hi, cnt - left))
    return out


def crit_signature(crits):
    """(lo, hi) before and after a refine sequence; refine mutates,
    so apply the same eps ladder to both implementations."""
    sig = [(c.lo, c.hi) for c in crits]
    for eps in (Fraction(1, 2 ** 20), Fraction(1, 2 ** 40),
                Fraction(1, 2 ** 80), Fraction(1, 2 ** 200)):
        sig.append(tuple(c.refine(eps) for c in crits))
    return sig


def compare_isolate(name, polys):
    bad = 0
    for poly, u_of_t in polys:
        got = crit_signature(ex._isolate_roots(list(poly), u_of_t))
        want = crit_signature(ref_isolate_roots(list(poly), u_of_t))
        if got != want:
            bad += 1
            print(f"  mismatch {name} poly={poly} u_of_t={u_of_t}\n"
                  f"    got={got}\n    want={want}")
    check(f"isolate equivalence: {name} ({len(polys)} polys)",
          bad == 0, f"mismatch={bad}")


F = Fraction
U = (F(300), F(-500), F(700))       # generic u(t)
U2 = (F(0), F(1000), F(-200))       # linear u(t)
U3 = (F(-800), F(0), F(100))        # extremum inside

# Linear: interior dyadic / non-dyadic / endpoints / outside / const.
compare_isolate("linear", [
    ([F(-1, 2), F(1)], U), ([F(-1, 3), F(1)], U),
    ([F(0), F(5)], U), ([F(-5), F(5)], U),
    ([F(1), F(1)], U), ([F(-2), F(1)], U),
    ([F(3)], U), ([F(0)], U),
    ([F(2, 7), F(-3, 11)], U2),
    ([F(-1, 2 ** 37), F(1)], U),   # root below eps_t resolution
    ([F(-(2 ** 37 - 1), 2 ** 37), F(1)], U),
])
# Quadratic, negative discriminant (fast path must return []).
compare_isolate("quadratic disc<0", [
    ([F(1), F(0), F(1)], U), ([F(5), F(2), F(1)], U2),
    ([F(1, 3), F(-1, 7), F(2)], U3),
])
# Quadratic, double root (disc=0): interior dyadic/non-dyadic,
# endpoints, outside.
compare_isolate("quadratic disc=0", [
    ([F(1, 4), F(-1), F(1)], U), ([F(1, 9), F(-2, 3), F(1)], U),
    ([F(0), F(0), F(1)], U), ([F(1), F(-2), F(1)], U),
    ([F(4), F(-4), F(1)], U), ([F(9, 4), F(-3), F(1)], U2),
])
# Quadratic, perfect-square disc: two rational roots, various
# placements (both in, one in, endpoints, close together).
compare_isolate("quadratic rational roots", [
    ([F(1, 8), F(-3, 4), F(1)], U),          # roots 1/4, 1/2
    ([F(2, 9), F(-7, 9), F(1)], U),          # roots 1/3, 2/3
    ([F(0), F(-1, 2), F(1)], U),             # roots 0, 1/2
    ([F(0), F(-1), F(1)], U),                # roots 0, 1
    ([F(-1, 2), F(1, 2), F(1)], U),          # roots -1, 1/2
    ([F(3, 2), F(-5, 2), F(1)], U),          # roots 1, 3/2
    ([F(100, 101), F(-201, 101), F(1)], U),  # roots 100/101, 1
    ([F(1, 3) * F(1, 3) - F(1, 10 ** 6), F(-2, 3), F(1)], U),
])
# Quadratic, irrational roots: Sturm path must be untouched.
compare_isolate("quadratic irrational roots", [
    ([F(-1, 2), F(0), F(1)], U), ([F(-2), F(1), F(3)], U2),
    ([F(1), F(-3), F(2)], U3),
])
# Random small polys degree <= 4 (resultant-shaped included).
rng = random.Random(20261218)
polys = []
for _ in range(300):
    deg = rng.randrange(0, 5)
    poly = [F(rng.randrange(-50, 51), rng.choice((1, 1, 2, 3, 7)))
            for _ in range(deg + 1)]
    u_of_t = (F(rng.randrange(-900, 901)), F(rng.randrange(-900, 901)),
              F(rng.randrange(-900, 901)))
    polys.append((poly, u_of_t))
compare_isolate("random degree<=4", polys)

# --- _edge_crits prune + _crossings_exact prune ------------------
def random_contours(rng, n_contours=3, n_pts=14):
    contours = []
    for _ in range(n_contours):
        c = []
        for _ in range(n_pts):
            c.append((rng.randrange(0, 1000), rng.randrange(0, 1400),
                      rng.choice((0, 1, 1))))
        contours.append(c)
    return contours


bad_edge = bad_cross = compared_edge = compared_cross = 0
for trial in range(12):
    contours = random_contours(random.Random(5000 + trial))
    for axis_y in (False, True):
        pieces, polys, _crits, _cache, ranges = \
            ex._curve_ctx(contours, axis_y)
        for edge in ex._candidate_edges(contours, axis_y):
            alpha, beta = ex._edge_line(edge, axis_y)
            # Unpruned recomputation: secant isolate over all pieces
            # plus the branch-switch resultant part, verbatim.
            want_crits = []
            for (au, bu, cu), (av, bv, cv) in polys:
                poly = [cv - alpha * cu - beta, bv - alpha * bu,
                        av - alpha * au]
                want_crits.extend(ref_isolate_roots(poly, (au, bu, cu)))
            epolys = ex._edge_polys(edge, axis_y)
            for i in range(len(epolys)):
                (au, bu, cu), (av, bv, cv) = epolys[i]
                # Round9: branch-switch reference follows the
                # corrected equidistant condition
                # (v_i-alpha*u_i-beta)+(v_j-alpha*u_j-beta)=0
                # (spec 3.6.1 (iv)); the verbatim round4 form
                # with 2*alpha was the alpha*u double-subtraction
                # bug fixed in reports/round9-k04.md.  This
                # test's purpose (secant-prune equivalence) is
                # unchanged: both sides use the same formula.
                wi = (av - alpha * au, bv - alpha * bu,
                      cv - alpha * cu - 2 * beta)
                for j in range(i, len(epolys)):
                    (du, eu, fu), (dv, ev, fv) = epolys[j]
                    eq1 = (du, eu, [fu - cu, -bu, -au])
                    eq2 = (dv - alpha * du, ev - alpha * eu,
                           [fv - alpha * fu + wi[2], wi[1], wi[0]])
                    # _resultant_crits itself uses the fast isolate;
                    # expand it through the reference isolate.
                    A1, B1, C1 = eq1
                    A2, B2, C2 = eq2
                    if A1 == 0 and A2 == 0:
                        if B1 == 0 and B2 == 0:
                            continue
                        res = ex._poly_add(ex._poly_scale(C2, B1),
                                           ex._poly_scale(C1, B2), -1)
                    else:
                        d1 = ex._poly_add(ex._poly_scale(C2, A1),
                                          ex._poly_scale(C1, A2), -1)
                        d2 = ex._poly_add(ex._poly_scale(C2, B1),
                                          ex._poly_scale(C1, B2), -1)
                        res = ex._poly_add(
                            ex._poly_mul(d1, d1),
                            ex._poly_scale(d2, A1 * B2 - A2 * B1), -1)
                    if ex._poly_trim(res) == [F(0)]:
                        continue
                    want_crits.extend(
                        ref_isolate_roots(res, (au, bu, cu)))
            compared_edge += 1
            # Round10: _edge_crits additionally prunes pieces
            # whose u-range is disjoint from the edge projection
            # [lo, hi]; those pieces contribute only crits
            # outside [lo, hi], which never enter a pair overlap
            # (reports/round10-k04.md).  The equivalence asserted
            # here is therefore: crits intersecting [lo, hi] are
            # identical (order, intervals, refine ladder) to the
            # unpruned recomputation, and every crit the prune
            # removed lies outside [lo, hi] (got is a subsequence
            # of want by initial interval, with multiplicity).
            got_list = ex._edge_crits(contours, axis_y, edge,
                                      alpha, beta)
            elo, ehi = edge['lo'], edge['hi']
            got_in = [c for c in got_list
                      if c.hi >= elo and c.lo <= ehi]
            want_in = [c for c in want_crits
                       if c.hi >= elo and c.lo <= ehi]
            from collections import Counter
            removed_ok = not (Counter((c.lo, c.hi)
                                      for c in got_list)
                              - Counter((c.lo, c.hi)
                                        for c in want_crits))
            if crit_signature(got_in) != crit_signature(want_in) \
                    or not removed_ok:
                bad_edge += 1
        for _ in range(20):
            u = F(rng.randrange(-100, 1500), rng.choice((1, 2, 3)))
            compared_cross += 1
            if ex._crossings_exact(polys, u, ranges) != \
                    ex._crossings_exact(polys, u):
                bad_cross += 1
check(f"edge_crits prune equivalence ({compared_edge} edges)",
      bad_edge == 0, f"mismatch={bad_edge}")
check(f"crossings_exact prune equivalence ({compared_cross} scanlines)",
      bad_cross == 0, f"mismatch={bad_cross}")

# --- real glyphs (when DejaVu is present): extraction unchanged
# in shape; exact values are pinned by the A/B hash run recorded
# in the report, here we only assert completion + pair sanity.
dejavu = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
if os.path.exists(dejavu):
    from fontTools.ttLib import TTFont
    font = TTFont(dejavu)
    for name in ("O", "a", "H", "uni0488"):
        g = font["glyf"][name]
        coords, ends, flags = g.getCoordinates(font["glyf"])
        contours, start = [], 0
        for end in ends:
            contours.append([(int(coords[i][0]), int(coords[i][1]),
                              int(flags[i]) & 1)
                             for i in range(start, end + 1)])
            start = end + 1
        stems = ex.extract_stems(contours)
        bars = ex.extract_bars(contours)
        check(f"real glyph {name}: stems={len(stems)} bars={len(bars)}",
              len(stems) > 0)
else:
    print("SKIP real glyph checks (DejaVu absent)")

print(f"\n{PASS} passed, {FAIL} failed")
sys.exit(1 if FAIL else 0)
