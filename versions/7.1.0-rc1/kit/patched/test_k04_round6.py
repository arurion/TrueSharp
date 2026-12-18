#!/usr/bin/env python3
"""K04 round6: structural result-invariant speedups of the
certified curve path (reports/round6-k04.md).

Equivalence asserted here, against verbatim round5-logic
references built from the retained Sturm machinery
(_sturm_seq/_root_count/_crit_from_t/_poly_sign_at):

  * _isolate_roots: quadratic-irrational form isolation,
    single-rational-root direct dyadic interval, and integer
    Sturm sequence/sign evaluation reproduce the Sturm crit
    list exactly (order, intervals, refine ladder).
  * _form_sign integer comparison equals the Fraction form.
  * _crossings_exact with piece u-index + crossing constants
    equals the unindexed scan; _edge_value_exact with cached
    constants equals the direct formula.
  * _covered_at_exact (float-ordered, exactly verified)
    equals the verbatim round5 predicate on random samples.
  * _coverage_curve crit partitioning (point bisection +
    interval refine debt) equals refining every crit on every
    check, over a sequence of checks sharing crit state, in
    all decision modes.
  * Real glyphs (when present) extract with pinned pair
    counts; full old/new hash equality is recorded in the
    report's A/B run.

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


F = Fraction


# --- round5 reference _isolate_roots (verbatim logic) ------------
def ref_isolate_roots(poly, u_of_t):
    poly = ex._poly_trim(poly)
    if len(poly) <= 1:
        return []
    seq = ex._sturm_seq(poly)
    out = []
    for t0 in (F(0), F(1)):
        if ex._poly_sign_at(poly, t0) == 0:
            u = u_of_t[0] * t0 * t0 + u_of_t[1] * t0 + u_of_t[2]
            out.append(ex._Crit(u, u))
    total = ex._root_count(seq, F(0), F(1))
    interior = total - (1 if ex._poly_sign_at(poly, F(1)) == 0
                        else 0)
    if interior <= 0:
        return out
    eps_t = F(1, 2 ** 36)
    stack = [(F(0), F(1), interior)]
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
    sig = [(c.lo, c.hi) for c in crits]
    for eps in (F(1, 2 ** 20), F(1, 2 ** 40), F(1, 2 ** 80),
                F(1, 2 ** 200)):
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


U = (F(300), F(-500), F(700))
U2 = (F(0), F(1000), F(-200))
U3 = (F(-800), F(0), F(100))

# Quadratic irrational: both/one/no interior roots, negative
# leading coefficient, roots near endpoints and dyadic points.
compare_isolate("quadratic irrational", [
    ([F(-1, 2), F(0), F(1)], U),          # roots -/+ sqrt(1/2)
    ([F(-2), F(1), F(3)], U2),
    ([F(1), F(-3), F(2)], U3),            # rational, control
    ([F(-1, 8), F(0), F(1)], U),          # roots +/- sqrt(1/8)
    ([F(1, 8), F(-1), F(1)], U),          # both interior?
    ([F(-3, 4), F(1), F(-1)], U),         # c2 < 0
    ([F(2), F(-3), F(-1)], U2),           # c2 < 0, one interior
    ([F(-1, 10 ** 6), F(0), F(1)], U),    # root near 0
    ([F(1, 10 ** 6) - 1, F(2), F(-1)], U),  # root near 1
    ([F(-1, 4) + F(1, 10 ** 9), F(0), F(1)], U),  # near dyadic 1/2
    ([F(-1, 4) - F(1, 10 ** 9), F(0), F(1)], U),
    ([F(5), F(1), F(1)], U),              # disc < 0 control
    ([F(-7, 3), F(5, 7), F(-11, 13)], U3),
])
rng = random.Random(20261219)
polys = []
for _ in range(200):
    poly = [F(rng.randrange(-60, 61), rng.choice((1, 1, 2, 3, 7)))
            for _ in range(3)]
    if poly[2] == 0:
        poly[2] = F(1)
    u_of_t = (F(rng.randrange(-900, 901)),
              F(rng.randrange(-900, 901)),
              F(rng.randrange(-900, 901)))
    polys.append((poly, u_of_t))
compare_isolate("random quadratic", polys)

# Single rational root direct interval: dyadic (incl. 2^-36
# scale), non-dyadic, endpoint-plus-interior, two interior.
compare_isolate("rational direct interval", [
    ([F(-1, 2), F(1)], U),
    ([F(-1, 2 ** 36), F(1)], U),
    ([F(-(2 ** 36 - 1), 2 ** 36), F(1)], U),
    ([F(-1, 2 ** 37), F(1)], U),
    ([F(-(2 ** 37 - 1), 2 ** 37), F(1)], U),
    ([F(-1, 3), F(1)], U),
    ([F(-999983, 1000000), F(1)], U),
    ([F(0), F(-1, 3), F(1)], U),          # roots 0, 1/3
    ([F(-1, 3), F(4, 3), F(-1)], U),      # roots 1/3, 1
    ([F(2, 9), F(-7, 9), F(1)], U),       # roots 1/3, 2/3
    ([F(1, 8), F(-3, 4), F(1)], U),       # roots 1/4, 1/2
])
polys = []
for _ in range(200):
    deg = rng.randrange(1, 3)
    poly = [F(rng.randrange(-50, 51), rng.choice((1, 2, 3, 7, 16)))
            for _ in range(deg + 1)]
    u_of_t = (F(rng.randrange(-900, 901)),
              F(rng.randrange(-900, 901)),
              F(rng.randrange(-900, 901)))
    polys.append((poly, u_of_t))
compare_isolate("random degree<=2", polys)

# Degree 3-4 integer Sturm: random, repeated roots, endpoint
# roots, negative leading coefficients.
def poly_from_roots(roots, scale=F(1)):
    p = [F(1)]
    for r in roots:
        p = ex._poly_mul(p, [-r, F(1)])
    return ex._poly_scale(p, scale)


compare_isolate("degree>=3 structured", [
    (poly_from_roots([F(1, 3), F(1, 3), F(2, 3)]), U),
    (poly_from_roots([F(1, 2), F(1, 2), F(1, 2), F(1, 4)]), U2),
    (poly_from_roots([F(0), F(1, 3), F(1)]), U),
    (poly_from_roots([F(0), F(0), F(1), F(1)]), U3),
    (poly_from_roots([F(-1), F(1, 7), F(2)], F(-3)), U),
    (ex._poly_mul([F(-1, 2), F(0), F(1)], [F(-1, 3), F(1)]), U),
    (ex._poly_mul([F(-1, 2), F(0), F(1)],
                  [F(-1, 8), F(0), F(1)]), U2),
    (ex._poly_mul([F(-1, 2), F(0), F(1)],
                  [F(-1, 2), F(0), F(1)]), U),   # repeated irrational
])
polys = []
for _ in range(200):
    deg = rng.randrange(3, 5)
    poly = [F(rng.randrange(-50, 51), rng.choice((1, 1, 2, 3, 7)))
            for _ in range(deg + 1)]
    u_of_t = (F(rng.randrange(-900, 901)),
              F(rng.randrange(-900, 901)),
              F(rng.randrange(-900, 901)))
    polys.append((poly, u_of_t))
compare_isolate("random degree 3-4", polys)

# Integer Sturm root counts vs Fraction Sturm, incl. repeated
# roots and root endpoints.
bad = compared = 0
for _ in range(300):
    deg = rng.randrange(1, 5)
    poly = [F(rng.randrange(-30, 31), rng.choice((1, 2, 3)))
            for _ in range(deg + 1)]
    if ex._poly_trim(poly) == [F(0)]:
        continue
    seq = ex._sturm_seq(poly)
    seq_int = ex._sturm_seq_int(ex._int_poly_coeffs(
        ex._poly_trim(poly)))
    for _ in range(4):
        a = F(rng.randrange(-20, 21), rng.choice((1, 2, 4, 7)))
        b = a + F(rng.randrange(0, 20), rng.choice((1, 2, 4, 7)))
        compared += 1
        if ex._root_count(seq, a, b) != \
                ex._root_count_int(seq_int, a, b):
            bad += 1
check(f"integer Sturm root count ({compared} intervals)",
      bad == 0, f"mismatch={bad}")

# _form_sign integer vs Fraction reference.
def ref_form_sign(p, q, d):
    if q == 0 or d == 0:
        return (p > 0) - (p < 0)
    if p == 0:
        return (q > 0) - (q < 0)
    if (p > 0) == (q > 0):
        return 1 if p > 0 else -1
    cmp_ = p * p - q * q * d
    if cmp_ == 0:
        return 0
    if cmp_ > 0:
        return 1 if p > 0 else -1
    return 1 if q > 0 else -1


bad = 0
for _ in range(3000):
    p = F(rng.randrange(-5000, 5001), rng.choice((1, 2, 3, 7, 64)))
    q = F(rng.randrange(-5000, 5001), rng.choice((1, 2, 3, 7, 64)))
    d = F(rng.randrange(0, 5000), rng.choice((1, 2, 3, 7)))
    if ex._form_sign(p, q, d) != ref_form_sign(p, q, d):
        bad += 1
# Exact ties p^2 == q^2 d.
for p, q, d in [(F(2), F(1), F(4)), (F(-3, 2), F(1, 2), F(9)),
                (F(1, 3), F(-1, 6), F(4))]:
    if ex._form_sign(p, q, d) != ref_form_sign(p, q, d):
        bad += 1
check("form_sign integer equivalence (3003 forms)", bad == 0,
      f"mismatch={bad}")


# --- random contours: crossings index/consts, edge value,
# covered predicate, coverage partitioning ----------------------
def random_contours(rng, n_contours=3, n_pts=14):
    contours = []
    for _ in range(n_contours):
        c = []
        for _ in range(n_pts):
            c.append((rng.randrange(0, 1000),
                      rng.randrange(0, 1400),
                      rng.choice((0, 1, 1))))
        contours.append(c)
    return contours


def ref_covered_at_exact(contours, axis_y, a, b, la, lb, u):
    """Verbatim round5 predicate (exact sort, binary searches)."""
    va = ex._edge_value_exact(a, axis_y, la[0], la[1], u)
    vb = ex._edge_value_exact(b, axis_y, lb[0], lb[1], u)
    if ex._form_cmp(vb, va) <= 0:
        return False
    _pieces, polys, _crits, _cache, ranges = \
        ex._curve_ctx(contours, axis_y)
    crossings = ex._crossings_exact(polys, u, ranges)
    from functools import cmp_to_key
    crossings.sort(key=cmp_to_key(
        lambda x, y: ex._form_cmp(x[0], y[0])))
    cvs = [v for v, _s in crossings]
    pref = [0]
    for _v, sgn in crossings:
        pref.append(pref[-1] + sgn)

    def count_below(x):
        lo_i, hi_i = 0, len(cvs)
        while lo_i < hi_i:
            mid = (lo_i + hi_i) // 2
            if ex._form_cmp(cvs[mid], x) < 0:
                lo_i = mid + 1
            else:
                hi_i = mid
        return lo_i

    def count_atmost(x):
        lo_i, hi_i = 0, len(cvs)
        while lo_i < hi_i:
            mid = (lo_i + hi_i) // 2
            if ex._form_cmp(cvs[mid], x) <= 0:
                lo_i = mid + 1
            else:
                hi_i = mid
        return lo_i

    if not (abs(pref[count_atmost(va)])
            > abs(pref[count_below(va)])
            and abs(pref[count_below(vb)])
            > abs(pref[count_atmost(vb)])):
        return False
    levels = []
    for v in cvs:
        if not levels or ex._form_cmp(v, levels[-1]) != 0:
            levels.append(v)
    bounds = [None] + levels + [None]
    for i in range(len(bounds) - 1):
        lo_lv, hi_lv = bounds[i], bounds[i + 1]
        wn = 0 if lo_lv is None else pref[count_atmost(lo_lv)]
        left = va if lo_lv is None \
            or ex._form_cmp(va, lo_lv) > 0 else lo_lv
        right = vb if hi_lv is None \
            or ex._form_cmp(vb, hi_lv) < 0 else hi_lv
        if ex._form_cmp(left, right) < 0 and wn == 0:
            return False
    return True


bad_cross = bad_edgeval = bad_covered = 0
compared_cross = compared_covered = 0
for trial in range(6):
    contours = random_contours(random.Random(7000 + trial))
    for axis_y in (False, True):
        ctx = ex._curve_ctx(contours, axis_y)
        pieces, polys, crits, _cache, ranges = ctx
        for _ in range(30):
            u = F(rng.randrange(-100, 1500), rng.choice((1, 2, 3)))
            compared_cross += 1
            if ex._crossings_exact(
                    polys, u, ranges, _index=crits.piece_index,
                    _consts=crits.cross_consts) != \
                    ex._crossings_exact(polys, u):
                bad_cross += 1
        edges = ex._candidate_edges(contours, axis_y)
        for edge in edges:
            alpha, beta = ex._edge_line(edge, axis_y)
            for _ in range(6):
                u = F(rng.randrange(-100, 1500),
                      rng.choice((1, 2, 3)))
                if ex._edge_value_exact(edge, axis_y, alpha, beta,
                                        u, _ctx=ctx) != \
                        ex._edge_value_exact(edge, axis_y, alpha,
                                             beta, u):
                    bad_edgeval += 1
        pairs = [(a, b) for a in edges for b in edges
                 if b['coord'] > a['coord']]
        rng.shuffle(pairs)
        for a, b in pairs[:25]:
                la = ex._edge_line(a, axis_y)
                lb = ex._edge_line(b, axis_y)
                for _ in range(3):
                    u = F(rng.randrange(-100, 1500),
                          rng.choice((1, 2, 3)))
                    compared_covered += 1
                    if ex._covered_at_exact(
                            contours, axis_y, a, b, la, lb, u,
                            _ctx=ctx) != ref_covered_at_exact(
                            contours, axis_y, a, b, la, lb, u):
                        bad_covered += 1
check(f"crossings index+consts equivalence ({compared_cross} "
      f"scanlines)", bad_cross == 0, f"mismatch={bad_cross}")
check("edge_value consts equivalence", bad_edgeval == 0,
      f"mismatch={bad_edgeval}")
check(f"covered_at_exact equivalence ({compared_covered} "
      f"samples)", bad_covered == 0, f"mismatch={bad_covered}")


# Coverage partitioning vs refining every crit every check,
# over a shared-state sequence in all decision modes.
def ref_coverage_curve(contours, a, b, axis_y, decision=False):
    """Round5 _coverage_curve logic over the same crit objects
    (refine-all).  Uses current _covered_at_exact, whose
    equivalence is checked above, to isolate the partitioning
    / debt change."""
    lo = F(max(a['lo'], b['lo']))
    hi = F(min(a['hi'], b['hi']))
    if hi <= lo:
        return False if decision else 0.0
    overlap = hi - lo
    la = ex._edge_line(a, axis_y)
    lb = ex._edge_line(b, axis_y)
    ctx = ex._curve_ctx(contours, axis_y)
    _pieces, _polys, axis_crits, _cache, _ranges = ctx
    crits = list(axis_crits) \
        + ex._edge_crits(contours, axis_y, a, la[0], la[1],
                         _ctx=ctx) \
        + ex._edge_crits(contours, axis_y, b, lb[0], lb[1],
                         _ctx=ctx)
    if la[0] != lb[0]:
        uc = (lb[1] - la[1]) / (la[0] - lb[0])
        crits.append(ex._Crit(uc, uc))
    thresh = overlap * (F(1, 2) - F(1, 10 ** 9))
    band = overlap * F(1, 10 ** 10)
    sample_cache = {}
    eps = overlap / 2 ** 20
    while True:
        ivs = []
        for cr in crits:
            clo, chi = cr.refine(eps)
            if chi < lo or clo > hi:
                continue
            ivs.append((max(clo, lo), min(chi, hi)))
        ivs.sort()
        clusters = []
        for clo, chi in ivs:
            if clusters and clo <= clusters[-1][1]:
                if chi > clusters[-1][1]:
                    clusters[-1][1] = chi
            else:
                clusters.append([clo, chi])
        cluster_width = sum(chi - clo for clo, chi in clusters)
        gaps = []
        prev = lo
        for clo, chi in clusters:
            if clo > prev:
                gaps.append((prev, clo))
            prev = max(prev, chi)
        if prev < hi:
            gaps.append((prev, hi))
        gaps.sort(key=lambda g: g[1] - g[0], reverse=True)
        lower = F(0)
        remaining = sum(g[1] - g[0] for g in gaps)
        verdict = None
        for glo, ghi in gaps:
            upper = lower + remaining + cluster_width
            verdict = ex._coverage_verdict(decision, lower, upper,
                                           thresh, band, overlap)
            if verdict is not ex._UNDECIDED:
                break
            u = (glo + ghi) / 2
            ok = sample_cache.get(u)
            if ok is None:
                ok = ex._covered_at_exact(contours, axis_y, a, b,
                                          la, lb, u, _ctx=ctx)
                sample_cache[u] = ok
            remaining -= ghi - glo
            if ok:
                lower += ghi - glo
        else:
            upper = lower + cluster_width
            verdict = ex._coverage_verdict(decision, lower, upper,
                                           thresh, band, overlap)
        if verdict is not ex._UNDECIDED:
            return verdict
        if eps <= overlap / 2 ** 140:
            if decision == 'margin':
                return None
            if decision is True:
                return upper >= thresh
            return float((lower + upper) / 2 / overlap)
        eps /= 2 ** 20


def clear_caches():
    for n in ("_EXTRACT_CACHE", "_CAND_CACHE", "_CURVE_CTX_CACHE",
              "_MAT_CACHE", "_SEGS_FLOAT_CACHE",
              "_CRIT_FLOAT_CACHE"):
        getattr(ex, n).clear()


bad_cov = compared_cov = 0
for trial in range(3):
    contours = random_contours(random.Random(9000 + trial),
                               n_contours=3, n_pts=12)
    for axis_y in (False, True):
        edges = ex._candidate_edges(contours, axis_y)
        pairs = [(a, b) for a in edges for b in edges
                 if b['coord'] > a['coord']
                 and min(a['hi'], b['hi']) > max(a['lo'], b['lo'])]
        rng.shuffle(pairs)
        pairs = pairs[:8]
        # Same sequence twice: first the new implementation on
        # fresh crit state, then the reference on fresh state;
        # verdicts (incl. float coverage) must match per step,
        # which also pins shared refine-state evolution.
        for impl in (ex._coverage_curve, ref_coverage_curve):
            clear_caches()
            results = []
            for a, b in pairs:
                for decision in ('margin', True, False):
                    results.append(impl(contours, a, b, axis_y,
                                        decision=decision))
            if impl is ex._coverage_curve:
                want = results
            else:
                compared_cov += len(results)
                if results != want:
                    bad_cov += 1
                    print(f"  coverage sequence mismatch trial="
                          f"{trial} axis_y={axis_y}")
check(f"coverage partitioning/debt equivalence "
      f"({compared_cov} verdicts)", bad_cov == 0,
      f"mismatch={bad_cov}")

# Real glyphs (when DejaVu is present): pinned pair counts.
dejavu = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
if os.path.exists(dejavu):
    from fontTools.ttLib import TTFont
    font = TTFont(dejavu)
    for name, want_stems, want_bars in (("O", 2, 2), ("a", 3, 3),
                                        ("H", None, None),
                                        ("uni0488", 16, 0)):
        g = font["glyf"][name]
        coords, ends, flags = g.getCoordinates(font["glyf"])
        contours, start = [], 0
        for end in ends:
            contours.append([(int(coords[i][0]),
                              int(coords[i][1]),
                              int(flags[i]) & 1)
                             for i in range(start, end + 1)])
            start = end + 1
        clear_caches()
        stems = ex.extract_stems(contours)
        bars = ex.extract_bars(contours)
        ok = len(stems) > 0
        if want_stems is not None:
            ok = ok and len(stems) == want_stems \
                and len(bars) == want_bars
        check(f"real glyph {name}: stems={len(stems)} "
              f"bars={len(bars)}", ok)
else:
    print("SKIP real glyph checks (DejaVu absent)")

print(f"\n{PASS} passed, {FAIL} failed")
sys.exit(1 if FAIL else 0)
