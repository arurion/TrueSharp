#!/usr/bin/env python3
"""K04 round10: post-fix branch-switch verification, critical-
formula inventory, projection-range prune (reports/round10-k04.md).

Round9 corrected the branch-switch resultant to the equidistant
condition (v_i-alpha*u_i-beta)+(v_j-alpha*u_j-beta)=0.  This
round adds independent verification beyond round9:

  * the round8 switch example under mirror (alpha<0), translation
    (beta!=0), anisotropic scale, and direct secant-slope scaling
    (alpha doubled/halved at the same switch u);
  * known-answer checks for every other critical-point generating
    formula in extraction.py / a01_a05_two_impl.py (inventory in
    the report): resultant common roots (incl. A1=A2=0), root
    isolation, quadratic range vertex, crossing constants,
    polygonal segment intersections, two-impl polygonal
    secant/branch-switch rational formulas, curve_extreme
    critical parameter, secant line alpha/beta, secant-secant
    crossing sign;
  * gap-wise nearest-branch identity constancy on expanded
    random distributions (small integer grid with negative
    coordinates, all-off-curve, larger contours, tiny and huge
    coordinate scales), 9 samples per gap, near-tie samples
    counted separately as ambiguous instead of silently used;
  * certified coverage vs dense sampling of an independent float
    material predicate (direct branch enumeration + float
    winding), not _covered_at_exact;
  * the round10 projection-range prune in _edge_crits: crits
    intersecting the edge projection [lo, hi] are identical to
    the unpruned recomputation and removed crits lie outside
    [lo, hi] (pair overlaps are contained in [lo, hi], so no
    coverage value/verdict/pair can change).

No GA/completion claim; residual FAILs are in the report.
"""
import os
import random
import sys
from collections import Counter
from fractions import Fraction
from math import sqrt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extraction as ex
import a01_a05_two_impl as two

PASS = FAIL = 0


def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"PASS {name}")
    else:
        FAIL += 1
        print(f"FAIL {name} {detail}")


F = Fraction
U_STAR = 113.07576231112648   # round9 independent bisection

# --- 1. Transformed branch-switch known answers ------------------
base = [[(0, 0, 1), (54, 42, 0), (180, -6, 0), (100, 13, 1),
         (100, -300, 1), (0, -300, 1)]]


def switch_crit_present(contours, transform_u, want_alpha):
    edges = ex._candidate_edges(contours, True)
    edge = [e for e in edges if set(e['pts']) == {0, 1, 2, 3}][0]
    alpha, beta = ex._edge_line(edge, True)
    ctx = ex._curve_ctx(contours, True)
    crits = ex._edge_crits(contours, True, edge, alpha, beta,
                           _ctx=ctx)
    u = transform_u(U_STAR)
    return alpha == want_alpha and any(
        float(c.lo) - 1e-9 <= u <= float(c.hi) + 1e-9
        for c in crits)


mirror = [[(-x, y, f) for x, y, f in base[0]]]
check("mirrored switch (alpha=-13/100) crit at -u*",
      switch_crit_present(mirror, lambda u: -u, F(-13, 100)))
moved = [[(x + 500, y - 700, f) for x, y, f in base[0]]]
check("translated switch (beta!=0) crit at u*+500",
      switch_crit_present(moved, lambda u: u + 500, F(13, 100)))
scaled = [[(2 * x, 3 * y, f) for x, y, f in base[0]]]
check("anisotropically scaled switch (alpha=39/200) crit at 2u*",
      switch_crit_present(scaled, lambda u: 2 * u, F(39, 200)))

# Direct secant-slope scaling: scaling every branch value and the
# secant by the same factor leaves the switch u unchanged.
edges0 = ex._candidate_edges(base, True)
edge0 = [e for e in edges0 if set(e['pts']) == {0, 1, 2, 3}][0]
ctx0 = ex._curve_ctx(base, True)
for factor, want_alpha in ((2, F(13, 50)), (F(1, 2), F(13, 200))):
    e = dict(edge0)
    e['curve_pieces'] = tuple(
        (pc[0], float(pc[1] * factor), pc[2],
         float(pc[3] * factor), pc[4], float(pc[5] * factor))
        for pc in edge0['curve_pieces'])
    crits = ex._edge_crits(base, True, e, want_alpha, F(0),
                           _ctx=ctx0)
    check(f"secant slope x{factor} (alpha={want_alpha}) "
          f"switch crit still at u*",
          any(float(c.lo) - 1e-9 <= U_STAR <= float(c.hi) + 1e-9
              for c in crits))

# --- 2. Critical-formula inventory: known answers ----------------
# 2a. Resultant: constructed common root (s0, t0) of both
# equations must give a crit at u_of_t(t0), including the
# A1=A2=0 linear-in-s branch.  (Formula: res =
# (A1C2-A2C1)^2 - (A1B2-A2B1)(B1C2-B2C1), resp. B1C2-B2C1.)
rng = random.Random(1010)
bad = skipped = 0
for trial in range(300):
    t0 = rng.choice((F(1, 3), F(2, 5), F(1, 2), F(3, 7)))
    s0 = F(rng.randrange(-9, 10), rng.choice((1, 2, 3)))
    if trial % 5 == 0:
        a1 = a2 = F(0)
    else:
        a1 = F(rng.randrange(-5, 6))
        a2 = F(rng.randrange(-5, 6))
    b1 = F(rng.randrange(-5, 6))
    b2 = F(rng.randrange(-5, 6))
    if b1 == 0 and b2 == 0:
        b1 = F(1)
    eqs = []
    for a, b in ((a1, b1), (a2, b2)):
        c1 = F(rng.randrange(-9, 10))
        c2 = F(rng.randrange(-9, 10))
        c0 = -(a * s0 * s0 + b * s0) - c1 * t0 - c2 * t0 * t0
        eqs.append((a, b, [c0, c1, c2]))
    u_of_t = (F(10), F(-20), F(5)) if trial % 2 else (F(0), F(100), F(7))
    want_u = float(u_of_t[0] * t0 * t0 + u_of_t[1] * t0 + u_of_t[2])
    crits = ex._resultant_crits(eqs[0], eqs[1], u_of_t)
    if not crits:
        skipped += 1
        continue
    if not any(float(c.lo) - 1e-9 <= want_u <= float(c.hi) + 1e-9
               for c in crits):
        bad += 1
check(f"resultant constructed common roots (300 cases, "
      f"skipped={skipped})", bad == 0 and skipped == 0,
      f"bad={bad} skipped={skipped}")

# 2b. Root isolation: known rational / irrational roots.
bad = 0
for roots in ((F(1, 4), F(1, 2)), (F(1, 3), F(2, 3)),
              (F(0), F(1)), (F(-1, 2), F(3, 4))):
    r1, r2 = roots
    poly = [r1 * r2, -(r1 + r2), F(1)]
    crits = ex._isolate_roots(poly, (F(0), F(100), F(7)))
    for r in roots:
        if 0 <= r <= 1 and not any(
                float(c.lo) - 1e-9 <= 100 * float(r) + 7
                <= float(c.hi) + 1e-9 for c in crits):
            bad += 1
for poly, root in (([F(-1, 2), F(0), F(1)], sqrt(0.5)),
                   ([F(-2), F(1), F(3)], (-1 + sqrt(25)) / 6),
                   ([F(1), F(-3), F(2)], 0.5)):
    crits = ex._isolate_roots(poly, (F(0), F(100), F(7)))
    if not any(float(c.lo) - 1e-9 <= 100 * root + 7
               <= float(c.hi) + 1e-9 for c in crits):
        bad += 1
check("isolate_roots known rational/irrational roots", bad == 0,
      f"bad={bad}")

# 2c. Quadratic range vertex t=-b/(2a): known answers.
check("quad_range vertex values",
      ex._quad_range(F(2), F(-2), F(3), F(0), F(1))
      == (F(5, 2), F(3))
      and ex._quad_range(F(-1), F(1), F(0), F(0), F(1))
      == (F(0), F(1, 4))
      and ex._quad_range(F(0), F(-3), F(5), F(0), F(1))
      == (F(2), F(5)))

# 2d. Crossing constants (_piece_cross_const) vs direct path.
bad = 0
for trial in range(60):
    rng = random.Random(2000 + trial)
    contours = [[(rng.randrange(0, 1000), rng.randrange(0, 1400),
                  rng.choice((0, 1, 1))) for _ in range(12)]
                for _ in range(2)]
    for axis_y in (False, True):
        _pieces, polys, crits_ctx, _cache, ranges = \
            ex._curve_ctx(contours, axis_y)
        for _ in range(10):
            u = F(rng.randrange(-100, 1500), rng.choice((1, 2, 3)))
            if ex._crossings_exact(
                    polys, u, ranges,
                    _index=crits_ctx.piece_index,
                    _consts=crits_ctx.cross_consts) != \
                    ex._crossings_exact(polys, u):
                bad += 1
check("crossing constants vs direct crossings (1200 scanlines)",
      bad == 0, f"bad={bad}")

# 2e. Polygonal segment intersections (_mat_ctx) vs independent
# brute-force enumeration with the same den=0 convention.
bad = 0
for trial in range(20):
    rng = random.Random(3000 + trial)
    contours = [[(rng.randrange(0, 500), rng.randrange(0, 500), 1)
                 for _ in range(10)] for _ in range(2)]
    for axis in ('X', 'Y'):
        segs, crit = ex._mat_ctx(contours, axis)
        want = set()
        for (u1, v1), (u2, v2) in segs:
            want.add(u1)
            want.add(u2)
        for i in range(len(segs)):
            (u1, v1), (u2, v2) = segs[i]
            for j in range(i + 1, len(segs)):
                (u3, v3), (u4, v4) = segs[j]
                den = (u2 - u1) * (v4 - v3) - (v2 - v1) * (u4 - u3)
                if den == 0:
                    continue
                t = ((u3 - u1) * (v4 - v3)
                     - (v3 - v1) * (u4 - u3)) / den
                s = ((u3 - u1) * (v2 - v1)
                     - (v3 - v1) * (u2 - u1)) / den
                if 0 <= t <= 1 and 0 <= s <= 1:
                    want.add(u1 + t * (u2 - u1))
        if set(crit) != want:
            bad += 1
check("mat_ctx segment-intersection crit set vs brute (40 cases)",
      bad == 0, f"bad={bad}")

# 2f. Two-impl polygonal rational formulas: secant/segment
# uc=(beta-c)/(m-alpha); branch switch from
# m_i*u+c_i + m_j*u+c_j = 2(alpha*u+beta), i.e.
# uc=(2beta-c_i-c_j)/(m_i+m_j-2alpha).
outline = two._BOutline([[(0, 0, 1), (200, 0, 1), (200, 100, 1),
                          (0, 100, 1)]])
edge_b = dict(pieces_xy=[((F(0), F(0)), (F(50), F(25)),
                          (F(100), F(50))),
                         ((F(100), F(50)), (F(150), F(0)),
                          (F(200), F(-50)))],
              alpha=F(1, 4), beta=F(10))
edge_b['pieces_key'] = tuple(edge_b['pieces_xy'])
crit_vals = {c.lo for c in outline.edge_crits(True, edge_b)}
# Edge piece lines: m=1/2, c=0 and m=-1, c=150.  Secant/segment
# and same-piece branch switch for piece 1 both give u=40;
# piece 2 same-piece switch: (20-150-150)/(-1-1-1/2)=112;
# cross-piece switch: (20-0-150)/(1/2-1-1/2)=130.
check("two-impl polygonal secant/branch crits contain "
      "40, 112 and 130",
      F(40) in crit_vals and F(112) in crit_vals
      and F(130) in crit_vals,
      f"crits={sorted(crit_vals)}")

# 2g. curve_extreme critical parameter t=(v0-v1)/(v0-2v1+v2):
# known top value 50, plus dense-sample bound on random contours.
known = [[(0, 0, 1), (50, 100, 0), (100, 0, 1), (100, -50, 1),
          (0, -50, 1)]]
check("curve_extreme known Top=50",
      ex.curve_extreme(known, 0, 'Top')[1] == F(50))
bad = 0
for trial in range(10):
    rng = random.Random(4000 + trial)
    contour = [(rng.randrange(0, 800), rng.randrange(0, 800),
                rng.choice((0, 1, 1))) for _ in range(12)]
    secs = ex._sections([contour])
    for which, axis, sign in (('Top', 1, 1), ('Bottom', 1, -1),
                              ('Left', 0, -1), ('Right', 0, 1)):
        try:
            _pts, value = ex.curve_extreme([contour], 0, which)
        except ex.AmbiguousSelector:
            continue
        dense = None
        bound = 0.0
        for sec in secs:
            for p0, p1, p2 in sec['pieces']:
                a = float(p0[axis] - 2 * p1[axis] + p2[axis])
                bound = max(bound, abs(a) / 200 ** 2)
                for k in range(201):
                    t = k / 200
                    v = ((1 - t) ** 2 * float(p0[axis])
                         + 2 * (1 - t) * t * float(p1[axis])
                         + t ** 2 * float(p2[axis]))
                    if dense is None or sign * v > sign * dense:
                        dense = v
        if not (sign * float(value) >= sign * dense - 1e-9
                and sign * float(value)
                <= sign * dense + bound + 1e-9):
            bad += 1
check("curve_extreme vs dense sampling bound (10 contours)",
      bad == 0, f"bad={bad}")

# 2h. Secant line alpha/beta identities + degenerate case;
# secant-secant crossing uc=(beta_b-beta_a)/(alpha_a-alpha_b)
# sign pin (both secants equal at uc).
bad = 0
rng = random.Random(5000)
for _ in range(100):
    p = (rng.randrange(-500, 500), rng.randrange(-500, 500), 1)
    q = (rng.randrange(-500, 500), rng.randrange(-500, 500), 1)
    if p[0] == q[0]:
        continue
    alpha, beta = ex._edge_line(dict(p=p, q=q), True)
    if alpha * p[0] + beta != p[1] or alpha * q[0] + beta != q[1]:
        bad += 1
    la = (F(rng.randrange(-9, 10), 4), F(rng.randrange(-99, 100)))
    lb = (F(rng.randrange(-9, 10), 4), F(rng.randrange(-99, 100)))
    if la[0] != lb[0]:
        uc = (lb[1] - la[1]) / (la[0] - lb[0])
        if la[0] * uc + la[1] != lb[0] * uc + lb[1]:
            bad += 1
alpha, beta = ex._edge_line(dict(p=(10, 20, 1), q=(10, 60, 1)),
                            True)
check("edge_line identities, degenerate alpha=0 beta=avg, "
      "secant-secant uc sign", bad == 0 and alpha == 0
      and beta == 40, f"bad={bad} alpha={alpha} beta={beta}")

# --- 3. Projection-range prune equivalence -----------------------
def crit_signature(crits):
    sig = [(c.lo, c.hi) for c in crits]
    for eps in (F(1, 2 ** 20), F(1, 2 ** 40), F(1, 2 ** 80)):
        sig.append(tuple(c.refine(eps) for c in crits))
    return sig


bad = compared = pruned_pieces = 0
for trial in range(8):
    rng = random.Random(6000 + trial)
    contours = [[(rng.randrange(0, 1000), rng.randrange(0, 1400),
                  rng.choice((0, 1, 1))) for _ in range(14)]
                for _ in range(3)]
    for axis_y in (False, True):
        ctx = ex._curve_ctx(contours, axis_y)
        _pieces, polys, _c, _cache, ranges = ctx
        for edge in ex._candidate_edges(contours, axis_y):
            alpha, beta = ex._edge_line(edge, axis_y)
            elo, ehi = edge['lo'], edge['hi']
            pruned_pieces += sum(
                1 for (ulo, uhi), _vr in ranges
                if uhi < elo or ulo > ehi)
            got = list(ex._edge_crits(contours, axis_y, edge,
                                      alpha, beta, _ctx=ctx))
            want = []
            for (au, bu, cu), (av, bv, cv) in polys:
                poly = [cv - alpha * cu - beta, bv - alpha * bu,
                        av - alpha * au]
                want.extend(ex._isolate_roots(poly, (au, bu, cu)))
            epolys = ex._edge_polys(edge, axis_y)
            for i in range(len(epolys)):
                (au, bu, cu), (av, bv, cv) = epolys[i]
                wi = (av - alpha * au, bv - alpha * bu,
                      cv - alpha * cu - 2 * beta)
                for j in range(i, len(epolys)):
                    (du, eu, fu), (dv, ev, fv) = epolys[j]
                    eq1 = (du, eu, [fu - cu, -bu, -au])
                    eq2 = (dv - alpha * du, ev - alpha * eu,
                           [fv - alpha * fu + wi[2], wi[1], wi[0]])
                    want.extend(ex._resultant_crits(
                        eq1, eq2, (au, bu, cu)))
            compared += 1
            got_in = [c for c in got if c.hi >= elo and c.lo <= ehi]
            want_in = [c for c in want
                       if c.hi >= elo and c.lo <= ehi]
            removed_ok = not (Counter((c.lo, c.hi) for c in got)
                              - Counter((c.lo, c.hi) for c in want))
            if crit_signature(got_in) != crit_signature(want_in) \
                    or not removed_ok:
                bad += 1
check(f"projection-range prune equivalence ({compared} edges, "
      f"{pruned_pieces} u-disjoint piece scans)",
      bad == 0 and pruned_pieces > 0,
      f"bad={bad} pruned_pieces={pruned_pieces}")

# --- 4. Expanded gap branch-identity constancy -------------------
def branch_id(edge, alpha, beta, u):
    """Nearest-branch (piece, root sign) by direct float
    enumeration; (None, False) for secant fallback, ambiguous
    flag when the two nearest branches are within float tie
    tolerance (sample excluded, counted separately)."""
    sec = float(alpha) * u + float(beta)
    cands = []
    for pi, pc in enumerate(edge.get('curve_pieces', ())):
        u0, v0, u1, v1, u2, v2 = pc
        au, bu, cu = u0 - 2 * u1 + u2, 2 * (u1 - u0), u0
        av, bv, cv = v0 - 2 * v1 + v2, 2 * (v1 - v0), v0
        if au == 0 and bu == 0:
            continue
        if au == 0:
            cand = [(0, (u - cu) / bu)]
        else:
            disc = bu * bu - 4 * au * (cu - u)
            if disc < 0:
                continue
            cand = [(s, (-bu + s * sqrt(disc)) / (2 * au))
                    for s in (1, -1)]
        for sgn, t in cand:
            if 0 <= t <= 1:
                v = av * t * t + bv * t + cv
                cands.append((abs(v - sec), (pi, sgn)))
    if not cands:
        return None, False
    cands.sort()
    scale = 1.0 + abs(sec) + cands[0][0]
    amb = len(cands) > 1 \
        and cands[1][0] - cands[0][0] <= 1e-9 * scale \
        and cands[1][1] != cands[0][1]
    return cands[0][1], amb


def gap_run(gen, trials, seed0):
    bad = total = multi = amb_samples = 0
    for trial in range(trials):
        contours = gen(random.Random(seed0 + trial))
        if not ex._has_curve(contours):
            continue
        for axis_y in (False, True):
            ctx = ex._curve_ctx(contours, axis_y)
            for edge in ex._candidate_edges(contours, axis_y):
                if len(edge.get('curve_pieces', ())) < 2:
                    continue
                multi += 1
                alpha, beta = ex._edge_line(edge, axis_y)
                crits = list(ctx[2]) + list(ex._edge_crits(
                    contours, axis_y, edge, alpha, beta, _ctx=ctx))
                ivs = sorted((float(c.lo), float(c.hi))
                             for c in crits)
                clusters = []
                for clo, chi in ivs:
                    if clusters and clo <= clusters[-1][1]:
                        clusters[-1][1] = max(clusters[-1][1], chi)
                    else:
                        clusters.append([clo, chi])
                lo_b, hi_b = float(edge['lo']), float(edge['hi'])
                gaps = []
                if clusters:
                    gaps.append((lo_b, clusters[0][0]))
                    gaps += [(clusters[i][1], clusters[i + 1][0])
                             for i in range(len(clusters) - 1)]
                    gaps.append((clusters[-1][1], hi_b))
                else:
                    gaps.append((lo_b, hi_b))
                for glo, ghi in gaps:
                    glo, ghi = max(glo, lo_b), min(ghi, hi_b)
                    if ghi - glo < 1e-6:
                        continue
                    total += 1
                    ids = set()
                    for k in range(1, 10):
                        bid, amb = branch_id(
                            edge, alpha, beta,
                            glo + (ghi - glo) * k / 10)
                        if amb:
                            amb_samples += 1
                        else:
                            ids.add(bid)
                    if len(ids) > 1:
                        bad += 1
    return bad, total, multi, amb_samples


distributions = [
    ("round9-like 3x14",
     lambda r: [[(r.randrange(0, 1000), r.randrange(0, 1400),
                  r.choice((0, 1, 1))) for _ in range(14)]
                for _ in range(3)], 25, 19000),
    ("small-grid negative 4x10",
     lambda r: [[(r.randrange(-60, 61), r.randrange(-60, 61),
                  r.choice((0, 1))) for _ in range(10)]
                for _ in range(4)], 25, 19100),
    ("all-off-curve 2x12",
     lambda r: [[(r.randrange(0, 1000), r.randrange(0, 1400), 0)
                 for _ in range(12)] for _ in range(2)], 12, 19200),
    ("larger 2x24",
     lambda r: [[(r.randrange(-200, 1200), r.randrange(-200, 1600),
                  r.choice((0, 1, 1))) for _ in range(24)]
                for _ in range(2)], 12, 19300),
    ("tiny scale 3x14",
     lambda r: [[(r.randrange(0, 21), r.randrange(0, 29),
                  r.choice((0, 1, 1))) for _ in range(14)]
                for _ in range(3)], 12, 19400),
    ("huge scale x100000 3x14",
     lambda r: [[(r.randrange(0, 1000) * 100000,
                  r.randrange(0, 1400) * 100000,
                  r.choice((0, 1, 1))) for _ in range(14)]
                for _ in range(3)], 6, 19500),
]
for name, gen, trials, seed0 in distributions:
    bad, total, multi, amb = gap_run(gen, trials, seed0)
    check(f"gap branch identity constant: {name} "
          f"({multi} multi-piece edges, {total} gaps, "
          f"{amb} ambiguous samples excluded)",
          bad == 0, f"bad_gaps={bad}")

# --- 5. Certified coverage vs independent dense float P ----------
def branches_float(pieces_uv, u):
    """(v, sign du/dt) crossings, t in [0, 1), direct float."""
    out = []
    for (u0, v0), (u1, v1), (u2, v2) in pieces_uv:
        au, bu, cu = u0 - 2 * u1 + u2, 2 * (u1 - u0), u0
        av, bv, cv = v0 - 2 * v1 + v2, 2 * (v1 - v0), v0
        if au == 0 and bu == 0:
            continue
        if au == 0:
            cand = [(1 if bu > 0 else -1, (u - cu) / bu)]
        else:
            disc = bu * bu - 4 * au * (cu - u)
            if disc < 0:
                continue
            cand = [(s, (-bu + s * sqrt(disc)) / (2 * au))
                    for s in (1, -1)]
        for sgn, t in cand:
            if 0 <= t < 1:
                out.append((av * t * t + bv * t + cv, sgn))
    return out


def edge_value_float(edge, alpha, beta, u):
    sec = float(alpha) * u + float(beta)
    pieces = [((pc[0], pc[1]), (pc[2], pc[3]), (pc[4], pc[5]))
              for pc in edge.get('curve_pieces', ())]
    best = None
    for v, _sgn in branches_float(pieces, u):
        key = (abs(v - sec), v)
        if best is None or key < best[0]:
            best = (key, v)
    for (u0, v0), (u1, v1), (u2, v2) in pieces:
        if abs(u2 - u) < 1e-9:      # t=1 endpoint branch
            key = (abs(v2 - sec), v2)
            if best is None or key < best[0]:
                best = (key, v2)
    return sec if best is None else best[1]


def covered_float(pieces_f, a, b, la, lb, u):
    va = edge_value_float(a, la[0], la[1], u)
    vb = edge_value_float(b, lb[0], lb[1], u)
    if vb <= va:
        return False
    cr = branches_float(pieces_f, u)
    levels = sorted(v for v, _s in cr)
    scale = 1.0 + max([abs(va), abs(vb)]
                      + [abs(v) for v in levels])
    tol = 1e-7 * scale
    if not any(abs(v - va) <= tol for v in levels):
        return False
    if not any(abs(v - vb) <= tol for v in levels):
        return False

    def wn_below(x):
        return sum(s for v, s in cr if v < x - tol)

    def wn_above(x):
        return sum(s for v, s in cr if v <= x + tol)

    if not (abs(wn_above(va)) > abs(wn_below(va))
            and abs(wn_below(vb)) > abs(wn_above(vb))):
        return False
    pts = sorted(set([va, vb]
                     + [v for v in levels if va < v < vb]))
    for x, y in zip(pts, pts[1:]):
        if y - x <= tol:
            continue
        mid = (x + y) / 2
        if sum(s for v, s in cr if v < mid) == 0:
            return False
    return True


pairs = bad_pairs = 0
worst_margin = None
for trial in range(12):
    rng = random.Random(27000 + trial)
    if trial < 6:
        contours = [[(rng.randrange(0, 1000),
                      rng.randrange(0, 1400),
                      rng.choice((0, 1, 1))) for _ in range(14)]
                    for _ in range(3)]
    elif trial < 9:
        contours = [[(rng.randrange(-60, 61),
                      rng.randrange(-60, 61),
                      rng.choice((0, 1))) for _ in range(10)]
                    for _ in range(4)]
    else:
        contours = [[(rng.randrange(0, 1000),
                      rng.randrange(0, 1400), 0)
                     for _ in range(12)] for _ in range(2)]
    if not ex._has_curve(contours):
        continue
    for axis_y in (False, True):
        edges = sorted(ex._candidate_edges(contours, axis_y),
                       key=lambda e: e['coord'])
        ctx = ex._curve_ctx(contours, axis_y)
        pieces_f = [tuple((float(p[0]), float(p[1])) for p in piece)
                    for piece in ctx[0]]
        cand = []
        for i, a in enumerate(edges):
            for b in edges[i + 1:]:
                if b['coord'] <= a['coord']:
                    continue
                lo_o = max(a['lo'], b['lo'])
                hi_o = min(a['hi'], b['hi'])
                if hi_o <= lo_o:
                    continue
                if (hi_o - lo_o) * 2 < min(a['hi'] - a['lo'],
                                           b['hi'] - b['lo']):
                    continue

                def matters(e):
                    al, _be = ex._edge_line(e, axis_y)
                    return al != 0 and len(
                        e.get('curve_pieces', ())) >= 2

                if matters(a) or matters(b):
                    cand.append((a, b, lo_o, hi_o))
        for a, b, lo_o, hi_o in cand[:4]:
            pairs += 1
            cert = ex._coverage_curve(contours, a, b, axis_y,
                                      decision=False, _ctx=ctx)
            la = ex._edge_line(a, axis_y)
            lb = ex._edge_line(b, axis_y)
            nn = 800
            vals = [covered_float(
                pieces_f, a, b, la, lb,
                float(lo_o) + (float(hi_o) - float(lo_o))
                * (2 * k + 1) / (2 * nn)) for k in range(nn)]
            dense = sum(vals) / nn
            trans = sum(1 for x, y in zip(vals, vals[1:])
                        if x != y)
            bound = (trans + 2) / nn + 1e-9
            margin = bound - abs(cert - dense)
            if worst_margin is None or margin < worst_margin:
                worst_margin = margin
            if abs(cert - dense) > bound:
                bad_pairs += 1
check(f"certified coverage vs independent dense float P "
      f"({pairs} alpha!=0 multi-piece pairs, N=800, "
      f"worst margin {worst_margin:.3g})",
      bad_pairs == 0, f"bad_pairs={bad_pairs}")

print(f"\n{PASS} passed, {FAIL} failed")
sys.exit(1 if FAIL else 0)
