#!/usr/bin/env python3
"""K04 round7: result-invariant sharing across material checks
(reports/round7-k04.md).

Equivalence asserted here, against verbatim round6-logic
references:

  * _covered_at_exact (cached scanline structure + O(1) level
    predicate + cached boundary values) equals the round6
    predicate (recompute crossings, exact sort, count_below /
    count_atmost, scan every level interval) on random samples,
    including repeated samples at the same u across pairs, which
    is the cache-hit path.
  * _scanline_structure levels / bounds_wn / zero_pref equal a
    direct grouping of _crossings_exact output.
  * _edge_value_exact with context cache equals the uncached
    direct computation, on first and repeated calls.
  * _edge_crits float superset prefilter equals the exact scan
    (float_ranges disabled), crit list and refine ladder, for
    candidate secants and for extreme alpha/beta; huge-coordinate
    contours take the exact fallback.
  * Root-isolation templates: poly and negated poly, and
    resultant equation pairs in both orders, produce identical
    crit lists (order, intervals, refine ladder) on cache miss
    and hit, for several u_of_t mappings.
  * _pair_edges coord-bisection eligibility equals the round6
    full-scan eligibility and grouping on random contours.
  * _coverage_curve (float-ordered clusters verified exactly,
    float gap order for margin/boolean) equals a reference with
    exact cluster sort and exact widest-first gap order, over a
    shared-state check sequence in all decision modes.
  * _sections cache returns the shared build, equal to the
    uncached build.
  * Real glyphs (when present) extract with pinned pair counts;
    full old/new hash equality is recorded in the report's A/B
    and bench runs.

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
rng = random.Random(20261219)


def clear_caches():
    for n in dir(ex):
        if n.endswith('_CACHE'):
            getattr(ex, n).clear()


def random_contours(r, n_contours=3, n_pts=14, scale=1):
    contours = []
    for _ in range(n_contours):
        c = []
        for _ in range(n_pts):
            c.append((r.randrange(0, 1000) * scale,
                      r.randrange(0, 1400) * scale,
                      r.choice((0, 1, 1))))
        contours.append(c)
    return contours


def crit_signature(crits):
    sig = [(c.lo, c.hi) for c in crits]
    for eps in (F(1, 2 ** 20), F(1, 2 ** 40), F(1, 2 ** 80),
                F(1, 2 ** 200)):
        sig.append(tuple(c.refine(eps) for c in crits))
    return sig


# --- round6 reference material predicate -------------------------
def ref_covered_at_exact(contours, axis_y, a, b, la, lb, u):
    """Verbatim round6 predicate logic (exact sort of crossings,
    count_below/count_atmost, scan of every level interval),
    with uncached boundary values and crossings."""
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


bad_covered = compared_covered = 0
bad_scan = compared_scan = 0
bad_edgeval = compared_edgeval = 0
for trial in range(5):
    contours = random_contours(random.Random(31000 + trial))
    for axis_y in (False, True):
        clear_caches()
        ctx = ex._curve_ctx(contours, axis_y)
        _pieces, polys, crits, _cache, ranges = ctx
        # Scanline structure vs direct grouping, incl. repeat u.
        for _ in range(12):
            u = F(rng.randrange(-100, 1500), rng.choice((1, 2, 3)))
            for _rep in range(2):
                levels, _keys, bounds_wn, zero_pref = \
                    ex._scanline_structure(ctx, u)
            crossings = ex._crossings_exact(polys, u, ranges)
            from functools import cmp_to_key
            crossings.sort(key=cmp_to_key(
                lambda x, y: ex._form_cmp(x[0], y[0])))
            want_levels, want_wn, pref = [], [0], 0
            for i, (v, sgn) in enumerate(crossings):
                pref += sgn
                if i == len(crossings) - 1 or \
                        ex._form_cmp(v, crossings[i + 1][0]) != 0:
                    want_levels.append(v)
                    want_wn.append(pref)
            want_zero = [0]
            for wn in want_wn:
                want_zero.append(want_zero[-1] + (wn == 0))
            compared_scan += 1
            if bounds_wn != want_wn or zero_pref != want_zero \
                    or len(levels) != len(want_levels) or any(
                        ex._form_cmp(x, y) != 0
                        for x, y in zip(levels, want_levels)):
                bad_scan += 1
        edges = ex._candidate_edges(contours, axis_y)
        for edge in edges:
            alpha, beta = ex._edge_line(edge, axis_y)
            for _ in range(4):
                u = F(rng.randrange(-100, 1500),
                      rng.choice((1, 2, 3)))
                want = ex._edge_value_exact(edge, axis_y, alpha,
                                            beta, u)
                for _rep in range(2):
                    got = ex._edge_value_exact(
                        edge, axis_y, alpha, beta, u, _ctx=ctx)
                    compared_edgeval += 1
                    if got != want:
                        bad_edgeval += 1
        pairs = [(a, b) for a in edges for b in edges
                 if b['coord'] > a['coord']]
        rng.shuffle(pairs)
        # A small pool of u values, reused across pairs, so most
        # samples hit the scanline / edge-value caches.
        us = [F(rng.randrange(-100, 1500), rng.choice((1, 2, 3)))
              for _ in range(6)]
        for a, b in pairs[:30]:
            la = ex._edge_line(a, axis_y)
            lb = ex._edge_line(b, axis_y)
            for u in us:
                compared_covered += 1
                if ex._covered_at_exact(contours, axis_y, a, b,
                                        la, lb, u, _ctx=ctx) != \
                        ref_covered_at_exact(contours, axis_y, a,
                                             b, la, lb, u):
                    bad_covered += 1
check(f"scanline structure equivalence ({compared_scan} "
      f"scanlines)", bad_scan == 0, f"mismatch={bad_scan}")
check(f"edge_value cache equivalence ({compared_edgeval} "
      f"calls)", bad_edgeval == 0, f"mismatch={bad_edgeval}")
check(f"covered_at_exact cached equivalence "
      f"({compared_covered} samples)", bad_covered == 0,
      f"mismatch={bad_covered}")

# --- _edge_crits float prefilter vs exact scan -------------------
bad_ec = compared_ec = 0
for trial, scale in ((0, 1), (1, 1), (2, 10 ** 12)):
    contours = random_contours(random.Random(41000 + trial),
                               scale=scale)
    for axis_y in (False, True):
        clear_caches()
        ctx = ex._curve_ctx(contours, axis_y)
        edges = ex._candidate_edges(contours, axis_y)
        cases = [(e, *ex._edge_line(e, axis_y)) for e in edges]
        # Extreme secants: steep, tiny, offset far away.
        for alpha, beta in ((F(10 ** 6), F(0)), (F(-10 ** 6),
                            F(10 ** 9)), (F(1, 10 ** 9), F(-500)),
                            (F(0), F(10 ** 12)), (F(1, 3),
                            F(-10 ** 12))):
            if edges:
                cases.append((edges[0], alpha, beta))
        for edge, alpha, beta in cases:
            ctx[3].clear()          # edge crit cache
            got = crit_signature(ex._edge_crits(
                contours, axis_y, edge, alpha, beta, _ctx=ctx))
            saved = ctx[2].float_ranges
            ctx[2].float_ranges = None
            ctx[3].clear()
            want = crit_signature(ex._edge_crits(
                contours, axis_y, edge, alpha, beta, _ctx=ctx))
            ctx[2].float_ranges = saved
            compared_ec += 1
            if got != want:
                bad_ec += 1
                print(f"  edge_crits mismatch scale={scale} "
                      f"axis_y={axis_y} alpha={alpha} beta={beta}")
check(f"edge_crits float prefilter equivalence ({compared_ec} "
      f"edges)", bad_ec == 0, f"mismatch={bad_ec}")

# --- isolation templates: sign, equation order, cache hit --------
U = (F(300), F(-500), F(700))
U2 = (F(0), F(1000), F(-200))
IDENT = (F(0), F(1), F(0))
bad_iso = compared_iso = 0
polys = []
for _ in range(120):
    deg = rng.randrange(1, 5)
    poly = [F(rng.randrange(-50, 51), rng.choice((1, 1, 2, 3, 7)))
            for _ in range(deg + 1)]
    polys.append(poly)
# Structured: repeated roots, endpoint roots, irrational pairs.
def poly_from_roots(roots, scale=F(1)):
    p = [F(1)]
    for r in roots:
        p = ex._poly_mul(p, [-r, F(1)])
    return ex._poly_scale(p, scale)


polys += [
    poly_from_roots([F(1, 3), F(1, 3), F(2, 3)]),
    poly_from_roots([F(0), F(1, 2), F(1)]),
    ex._poly_mul([F(-1, 2), F(0), F(1)], [F(-1, 3), F(1)]),
    [F(-1, 2), F(0), F(1)],
    [F(2, 9), F(-7, 9), F(1)],
]
for poly in polys:
    for u_of_t in (IDENT, U, U2):
        clear_caches()
        want = crit_signature(ex._isolate_roots(list(poly), u_of_t))
        # Negated poly, cache hit on the normalised key.
        got = crit_signature(ex._isolate_roots(
            [-c for c in poly], u_of_t))
        # Same poly again (cache hit).
        got2 = crit_signature(ex._isolate_roots(list(poly), u_of_t))
        compared_iso += 1
        if got != want or got2 != want:
            bad_iso += 1
check(f"isolate template sign/cache equivalence ({compared_iso} "
      f"polys x mappings)", bad_iso == 0, f"mismatch={bad_iso}")

bad_res = compared_res = 0
for _ in range(80):
    def rand_eq():
        return (F(rng.randrange(-9, 10)), F(rng.randrange(-9, 10)),
                [F(rng.randrange(-50, 51)) for _ in range(3)])
    eq1, eq2 = rand_eq(), rand_eq()
    for u_of_t in (IDENT, U):
        clear_caches()
        want = crit_signature(ex._resultant_crits(eq1, eq2, u_of_t))
        got = crit_signature(ex._resultant_crits(eq2, eq1, u_of_t))
        compared_res += 1
        if got != want:
            bad_res += 1
check(f"resultant template equation-order equivalence "
      f"({compared_res} pairs)", bad_res == 0,
      f"mismatch={bad_res}")

# --- _pair_edges eligibility vs round6 full scan -----------------
def ref_pair_edges(contours, edges, axis):
    """Round6 eligibility scan and grouping, verbatim logic."""
    found = {}
    pts_of = {id(e): frozenset(e['pts']) for e in edges}
    by_coord = sorted(edges, key=lambda e: e['coord'])
    curve = ex._has_curve(contours)
    ctx_holder = [None]
    curve_ctx_holder = [None]
    for a in edges:
        eligible = []
        a_pts = pts_of[id(a)]
        a_sec = a.get('section_id', frozenset())
        for b in by_coord:
            if b['coord'] <= a['coord']:
                continue
            if a_sec & b.get('section_id', frozenset()):
                continue
            if a_pts & pts_of[id(b)]:
                continue
            ov = min(a['hi'], b['hi']) - max(a['lo'], b['lo'])
            if ov * 2 < min(a['hi'] - a['lo'], b['hi'] - b['lo']):
                continue
            eligible.append(b)
        i = 0
        while i < len(eligible):
            j = i
            while j < len(eligible) and \
                    eligible[j]['coord'] == eligible[i]['coord']:
                j += 1
            verdicts = [(b, ex._material_ok(
                contours, a, b, axis, _curve=curve,
                _ctx_holder=ctx_holder,
                _curve_ctx_holder=curve_ctx_holder))
                for b in eligible[i:j]]
            partners = [b for b, v in verdicts if v]
            undet = [b for b, v in verdicts if v is None]
            if undet and (not partners or any(
                    tuple(b['pts']) not in
                    {tuple(x['pts']) for x in partners}
                    for b in undet)):
                raise ex.AmbiguousSelector('undetermined')
            if partners:
                for b in partners:
                    found[(a.get('identity'),
                           b.get('identity'))] = (a, b)
                break
            i = j
    return ex._merge_pairs(list(found.values()))


def pair_sig(pairs):
    return [(tuple(a['pts']), tuple(b['pts']), a['coord'],
             b['coord'], a['lo'], a['hi'], b['lo'], b['hi'],
             a.get('ov')) for a, b in pairs]


bad_pair = compared_pair = 0
for trial in range(6):
    contours = random_contours(random.Random(51000 + trial),
                               n_contours=3, n_pts=12)
    for axis, axis_y in (('X', False), ('Y', True)):
        clear_caches()
        edges = ex._candidate_edges(contours, axis_y)
        try:
            want = ('ok', pair_sig(ref_pair_edges(
                contours, edges, axis)))
        except ex.AmbiguousSelector:
            want = ('ambiguous', None)
        clear_caches()
        edges = ex._candidate_edges(contours, axis_y)
        try:
            got = ('ok', pair_sig(ex._pair_edges(
                contours, edges, axis)))
        except ex.AmbiguousSelector:
            got = ('ambiguous', None)
        compared_pair += 1
        if got != want:
            bad_pair += 1
            print(f"  pair_edges mismatch trial={trial} axis={axis}")
check(f"pair_edges eligibility equivalence ({compared_pair} "
      f"extractions)", bad_pair == 0, f"mismatch={bad_pair}")

# --- _coverage_curve vs exact-order reference --------------------
def ref_coverage_curve(contours, a, b, axis_y, decision=False):
    """Round6 _coverage_curve logic: exact ivs sort, exact
    widest-first gap order, remaining as the gap sum.  Uses the
    current _covered_at_exact (equivalence checked above) and
    the same crit objects' refine/debt evolution."""
    lo = F(max(a['lo'], b['lo']))
    hi = F(min(a['hi'], b['hi']))
    if hi <= lo:
        return False if decision else 0.0
    overlap = hi - lo
    la = ex._edge_line(a, axis_y)
    lb = ex._edge_line(b, axis_y)
    ctx = ex._curve_ctx(contours, axis_y)
    _pieces, _polys, axis_crits, _cache, _ranges = ctx
    sources = [axis_crits,
               ex._edge_crits(contours, axis_y, a, la[0], la[1],
                              _ctx=ctx),
               ex._edge_crits(contours, axis_y, b, lb[0], lb[1],
                              _ctx=ctx)]
    uc = None
    if la[0] != lb[0]:
        uc = (lb[1] - la[1]) / (la[0] - lb[0])
    thresh = overlap * (F(1, 2) - F(1, 10 ** 9))
    band = overlap * F(1, 10 ** 10)
    sample_cache = {}
    eps = overlap / 2 ** 20
    while True:
        ivs = []
        for src in sources:
            pts = src.points
            i = ex.bisect_left(pts, lo)
            j = ex.bisect_right(pts, hi)
            ivs.extend((p, p) for p in pts[i:j])
            for cr in src.intervals:
                if cr.hi < lo or cr.lo > hi:
                    if cr.debt is None or eps < cr.debt:
                        cr.debt = eps
                    continue
                clo, chi = cr.refine(eps)
                if chi < lo or clo > hi:
                    continue
                ivs.append((max(clo, lo), min(chi, hi)))
        if uc is not None and lo <= uc <= hi:
            ivs.append((uc, uc))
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


bad_cov = compared_cov = 0
for trial in range(3):
    contours = random_contours(random.Random(61000 + trial),
                               n_contours=3, n_pts=12)
    for axis_y in (False, True):
        edges = ex._candidate_edges(contours, axis_y)
        pairs = [(a, b) for a in edges for b in edges
                 if b['coord'] > a['coord']
                 and min(a['hi'], b['hi']) > max(a['lo'], b['lo'])]
        rng.shuffle(pairs)
        pairs = pairs[:8]
        results = {}
        for label, impl in (('new', ex._coverage_curve),
                            ('ref', ref_coverage_curve)):
            clear_caches()
            out = []
            for a, b in pairs:
                for decision in ('margin', True, False):
                    out.append(impl(contours, a, b, axis_y,
                                    decision=decision))
            results[label] = out
        compared_cov += len(results['new'])
        if results['new'] != results['ref']:
            bad_cov += 1
            print(f"  coverage mismatch trial={trial} "
                  f"axis_y={axis_y}\n    new={results['new']}\n"
                  f"    ref={results['ref']}")
check(f"coverage_curve order equivalence ({compared_cov} "
      f"verdicts)", bad_cov == 0, f"mismatch={bad_cov}")

# --- sections cache ----------------------------------------------
contours = random_contours(random.Random(71000))
clear_caches()
sec1 = ex._sections(contours)
sec2 = ex._sections(contours)
check("sections cache shared and equal to uncached",
      sec1 is sec2 and sec1 == ex._sections_uncached(contours))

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
