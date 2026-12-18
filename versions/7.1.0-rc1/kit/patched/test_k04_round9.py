#!/usr/bin/env python3
"""K04 round9: branch-switch critical points (reports/round9-k04.md).

Spec 3.6.1 item 5 defines the boundary value v(u) as the branch
nearest the secant v = alpha*u + beta (tie to the smaller v), and
the finite procedure (iv) requires critical positions to include
where equidistant branches switch.  For branches v_i, v_j at a
common scanline u, opposite-side equidistance is

    (v_i - alpha*u - beta) + (v_j - alpha*u - beta) = 0,
    i.e. v_i + v_j = 2*(alpha*u + beta).

The pre-round9 _edge_crits resultant instead imposed
v_i + v_j - 4*alpha*u - 2*beta = 0 on the common root (alpha*u
subtracted twice), which agrees only when alpha = 0.  This is a
result-changing spec-conformance fix, not an equivalence-preserving
speedup: coverage verdicts and extracted pairs can change where
the old crit set missed a switch (see the flip example below).

Independent references used here (not the resultant code):
  * direct float branch enumeration from the section pieces plus
    bisection on the deviation sum for the switch location;
  * dense midpoint sampling of the material predicate P(u) for
    coverage, with the midpoint-rule error bounded by the number
    of P transitions in the sample sequence;
  * gap-wise nearest-branch identity constancy on random
    contours: between consecutive crit clusters the nearest
    branch (piece, root sign) must not change, since a change
    is exactly a branch switch and belongs in the crit set.

No GA/completion claim; residual FAILs are in the report.
"""
import os
import random
import sys
from fractions import Fraction
from math import sqrt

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


F = Fraction


def branches_float(pieces_uv, u):
    """All branch values at scanline u, direct quadratic formula.
    pieces_uv: ((u0,v0),(u1,v1),(u2,v2)) float triples."""
    out = []
    for (u0, v0), (u1, v1), (u2, v2) in pieces_uv:
        au, bu, cu = u0 - 2 * u1 + u2, 2 * (u1 - u0), u0
        av, bv, cv = v0 - 2 * v1 + v2, 2 * (v1 - v0), v0
        if au == 0 and bu == 0:
            continue
        if au == 0:
            ts = [(u - cu) / bu]
        else:
            disc = bu * bu - 4 * au * (cu - u)
            if disc < 0:
                continue
            ts = [(-bu + s * sqrt(disc)) / (2 * au) for s in (1, -1)]
        for t in ts:
            if 0 <= t <= 1:
                out.append(av * t * t + bv * t + cv)
    return out


# --- 1. The round8 counterexample: switch crit now present -------
# Contour from reports/round8-k04.md.  Horizontal section
# candidate (vertices 0-3), secant alpha=13/100, beta=0,
# projection [0, 20700/143].  Boundary value jumps from ~9.98
# (u=113) to ~19.43 (u=113.1); pre-fix no axis/edge crit lay in
# [113, 113.1].
contours = [[(0, 0, 1), (54, 42, 0), (180, -6, 0), (100, 13, 1),
             (100, -300, 1), (0, -300, 1)]]
edges = ex._candidate_edges(contours, True)
edge = [e for e in edges if set(e['pts']) == {0, 1, 2, 3}][0]
alpha, beta = ex._edge_line(edge, True)
check("counterexample edge is the alpha=13/100 section candidate",
      alpha == F(13, 100) and beta == 0
      and edge['lo'] == 0 and edge['hi'] == F(20700, 143),
      f"alpha={alpha} beta={beta} lo={edge['lo']} hi={edge['hi']}")

v113 = ex._form_float(ex._edge_value_exact(edge, True, alpha, beta,
                                          F(113)))
v1131 = ex._form_float(ex._edge_value_exact(edge, True, alpha, beta,
                                            F(1131, 10)))
check("boundary value jumps across the switch (9.98 -> 19.43)",
      abs(v113 - 9.98281) < 1e-4 and abs(v1131 - 19.42550) < 1e-4,
      f"v113={v113} v113.1={v1131}")

# Independent switch location: bisection on the deviation sum of
# the two branches (opposite-side equidistant condition), with
# branches enumerated directly from the two section pieces
# (0,0)-(54,42)-(117,18) and (117,18)-(180,-6)-(100,13).
pieces_uv = [((0, 0), (54, 42), (117, 18)),
             ((117, 18), (180, -6), (100, 13))]


def deviation_sum(u):
    sec = float(alpha) * u + float(beta)
    devs = sorted(v - sec for v in branches_float(pieces_uv, u))
    return devs[0] + devs[-1]


lo_b, hi_b = 113.0, 113.1
assert deviation_sum(lo_b) > 0 > deviation_sum(hi_b)
for _ in range(80):
    mid = (lo_b + hi_b) / 2
    if deviation_sum(mid) > 0:
        lo_b = mid
    else:
        hi_b = mid
u_star = (lo_b + hi_b) / 2
check("independent bisection switch u* ~= 113.0757623111",
      abs(u_star - 113.07576231112648) < 1e-9, f"u*={u_star}")

ctx = ex._curve_ctx(contours, True)
edge_crits = ex._edge_crits(contours, True, edge, alpha, beta,
                            _ctx=ctx)
in_interval = [c for c in edge_crits
               if float(c.lo) <= 113.1 and float(c.hi) >= 113]
check("edge crits now include a crit in [113, 113.1]",
      len(in_interval) >= 1,
      f"crits={sorted((float(c.lo), float(c.hi)) for c in edge_crits)}")
check("a crit interval contains the independent u*",
      any(float(c.lo) - 1e-12 <= u_star <= float(c.hi) + 1e-12
          for c in edge_crits),
      f"u*={u_star} crits="
      f"{sorted((float(c.lo), float(c.hi)) for c in edge_crits)}")
# At u* the two branches are symmetric about the secant:
# v_lo + v_hi = 2*(alpha*u* + beta) (the equidistant condition).
bs = sorted(branches_float(pieces_uv, u_star))
check("branches at u* satisfy v_lo+v_hi = 2*(alpha*u*+beta)",
      abs(bs[0] + bs[-1] - 2 * (float(alpha) * u_star)) < 1e-9,
      f"branches={bs}")

# --- 2. Coverage verdict flip (realizable candidate pair) --------
# Same section, plus a top edge y=15 spanning x in [100, 130].
# Pair (section, top edge): overlap [100, 130], P(u) true exactly
# on [100, u*) (above u* the boundary value 19.43 exceeds the top
# edge), so true coverage is (u*-100)/30 ~= 0.43586 < 1/2-10^-9.
# Pre-fix the gap containing u* was sampled on the true side and
# certified ~= 0.51282, i.e. material_ok True and an extra bar.
flip = [[(0, 0, 1), (54, 42, 0), (180, -6, 0), (100, 13, 1),
         (100, 15, 1), (130, 15, 1), (130, -300, 1), (0, -300, 1)]]
fedges = ex._candidate_edges(flip, True)
fa = [e for e in fedges if e['coord'] == F(13, 2)][0]
fb = [e for e in fedges if e['coord'] == 15][0]
cov = ex._coverage_curve(flip, fa, fb, True, decision=False)
check("flip pair certified coverage ~= (u*-100)/30 = 0.43586",
      abs(cov - (u_star - 100) / 30) < 1e-9, f"cov={cov}")
check("flip pair margin verdict is False (was True pre-fix)",
      ex._coverage_curve(flip, fa, fb, True,
                         decision='margin') is False)
check("flip pair material_ok is False",
      ex._material_ok(flip, fa, fb, 'Y') is False)
bars = [(a['pts'], b['pts']) for a, b in ex.extract_bars(flip)]
check("flip glyph bars no longer contain the spurious pair",
      bars == [([6, 7], [0, 1, 2, 3])], f"bars={bars}")

# Dense midpoint sampling of P(u) agrees with the certified value.
la, lb = ex._edge_line(fa, True), ex._edge_line(fb, True)
fctx = ex._curve_ctx(flip, True)
N = 1200
cnt = sum(ex._covered_at_exact(
    flip, True, fa, fb, la, lb,
    F(100) + F(30 * (2 * k + 1), 2 * N), _ctx=fctx)
    for k in range(N))
check("dense P sampling agrees with certified coverage",
      abs(cnt / N - cov) <= 2 / N, f"dense={cnt}/{N} cov={cov}")

# --- 3. alpha = 0: old and new conditions coincide ---------------
# Section endpoints at equal v (alpha=0) with a multi-piece
# section; the switch (if any) must still be a crit.  Direct
# branch enumeration finds the nearest-branch change, and a crit
# interval must cover it.  (Pre-fix formula was already correct
# here; this pins that the fix did not break the alpha=0 case.)
flat = [[(0, 0, 1), (54, 1000, 0), (180, -900, 0), (100, 0, 1),
         (100, -300, 1), (0, -300, 1)]]
fedges0 = ex._candidate_edges(flat, True)
edge0 = [e for e in fedges0 if set(e['pts']) == {0, 1, 2, 3}][0]
alpha0, beta0 = ex._edge_line(edge0, True)
check("flat section candidate has alpha = 0", alpha0 == 0,
      f"alpha={alpha0}")
pieces0 = [((0, 0), (54, 1000), (117, 50)),
           ((117, 50), (180, -900), (100, 0))]
# Nearest branch to v=0 switches from the lower branch
# (v ~= -111 at u=110) to the upper branch (v ~= 108 at u=113):
# scan densely for the jump in the nearest-branch value.
prev = None
jump = None
for k in range(2001):
    u = 90.0 + k * 0.02
    bs = branches_float(pieces0, u)
    if not bs:
        continue
    near = min(bs, key=abs)
    if prev is not None and abs(near - prev[1]) > 1.0:
        jump = (prev[0], u)
        break
    prev = (u, near)
check("flat section boundary value has a dense-scan jump",
      jump is not None, f"jump={jump}")
if jump is not None:
    ctx0 = ex._curve_ctx(flat, True)
    crits0 = list(ctx0[2]) + list(
        ex._edge_crits(flat, True, edge0, alpha0, beta0, _ctx=ctx0))
    check("flat jump interval contains a crit",
          any(float(c.lo) <= jump[1] and float(c.hi) >= jump[0]
              for c in crits0),
          f"jump={jump}")

# --- 4. Random contours: nearest-branch identity is constant
#        inside every crit gap (boundary continuity) -------------
def branch_id(edge, alpha, beta, u):
    """(piece index, quadratic-root sign) of the branch nearest
    the secant at u, by direct float enumeration; None when no
    piece reaches u (secant fallback)."""
    sec = float(alpha) * u + float(beta)
    best = None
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
                d = abs(v - sec)
                if best is None or d < best[0]:
                    best = (d, (pi, sgn))
    return None if best is None else best[1]


bad_gaps = total_gaps = multi_edges = 0
for trial in range(15):
    rng = random.Random(9000 + trial)
    contours_r = [[(rng.randrange(0, 1000), rng.randrange(0, 1400),
                    rng.choice((0, 1, 1))) for _ in range(14)]
                  for _ in range(3)]
    for axis_y in (False, True):
        ctx_r = ex._curve_ctx(contours_r, axis_y)
        for edge_r in ex._candidate_edges(contours_r, axis_y):
            if len(edge_r.get('curve_pieces', ())) < 2:
                continue
            multi_edges += 1
            alpha_r, beta_r = ex._edge_line(edge_r, axis_y)
            crits_r = list(ctx_r[2]) + list(ex._edge_crits(
                contours_r, axis_y, edge_r, alpha_r, beta_r,
                _ctx=ctx_r))
            ivs = sorted((float(c.lo), float(c.hi)) for c in crits_r)
            clusters = []
            for clo, chi in ivs:
                if clusters and clo <= clusters[-1][1]:
                    clusters[-1][1] = max(clusters[-1][1], chi)
                else:
                    clusters.append([clo, chi])
            lo_bnd, hi_bnd = float(edge_r['lo']), float(edge_r['hi'])
            gaps = []
            if clusters:
                gaps.append((lo_bnd, clusters[0][0]))
                for i in range(len(clusters) - 1):
                    gaps.append((clusters[i][1], clusters[i + 1][0]))
                gaps.append((clusters[-1][1], hi_bnd))
            else:
                gaps.append((lo_bnd, hi_bnd))
            for glo, ghi in gaps:
                glo, ghi = max(glo, lo_bnd), min(ghi, hi_bnd)
                if ghi - glo < 1e-6:
                    continue
                total_gaps += 1
                ids = {branch_id(edge_r, alpha_r, beta_r,
                                 glo + (ghi - glo) * k / 6)
                       for k in range(1, 6)}
                if len(ids) > 1:
                    bad_gaps += 1
check(f"nearest-branch identity constant in crit gaps "
      f"({multi_edges} multi-piece edges, {total_gaps} gaps)",
      bad_gaps == 0, f"bad_gaps={bad_gaps}")

# --- 5. Random pairs: certified coverage vs dense P sampling -----
pairs = bad_pairs = 0
for trial in range(4):
    rng = random.Random(7000 + trial)
    contours_r = [[(rng.randrange(0, 1000), rng.randrange(0, 1400),
                    rng.choice((0, 1, 1))) for _ in range(12)]
                  for _ in range(2)]
    if not ex._has_curve(contours_r):
        continue
    for axis_y in (False, True):
        edges_r = sorted(ex._candidate_edges(contours_r, axis_y),
                         key=lambda e: e['coord'])
        ctx_r = ex._curve_ctx(contours_r, axis_y)
        for i, a in enumerate(edges_r):
            for b in edges_r[i + 1:]:
                if b['coord'] <= a['coord']:
                    continue
                lo_o = max(a['lo'], b['lo'])
                hi_o = min(a['hi'], b['hi'])
                if hi_o <= lo_o:
                    continue
                if (hi_o - lo_o) * 2 < min(a['hi'] - a['lo'],
                                           b['hi'] - b['lo']):
                    continue
                # Only pairs where the fix can matter: a
                # multi-piece edge with alpha != 0.
                def matters(e):
                    al, _be = ex._edge_line(e, axis_y)
                    return al != 0 and len(
                        e.get('curve_pieces', ())) >= 2
                if not (matters(a) or matters(b)):
                    continue
                pairs += 1
                cert = ex._coverage_curve(contours_r, a, b, axis_y,
                                          decision=False, _ctx=ctx_r)
                la_r = ex._edge_line(a, axis_y)
                lb_r = ex._edge_line(b, axis_y)
                NN = 200
                vals = [ex._covered_at_exact(
                    contours_r, axis_y, a, b, la_r, lb_r,
                    lo_o + (hi_o - lo_o) * F(2 * k + 1, 2 * NN),
                    _ctx=ctx_r) for k in range(NN)]
                dense = sum(vals) / NN
                trans = sum(1 for x, y in zip(vals, vals[1:])
                            if x != y)
                if abs(cert - dense) > (trans + 2) / NN + 1e-9:
                    bad_pairs += 1
check(f"certified coverage matches dense P sampling "
      f"({pairs} alpha!=0 multi-piece pairs)",
      bad_pairs == 0, f"bad_pairs={bad_pairs}")

print(f"\n{PASS} passed, {FAIL} failed")
sys.exit(1 if FAIL else 0)
