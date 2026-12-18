#!/usr/bin/env python3
"""K04 round8: interval-crit index, two-root dyadic isolation,
form-compare fast paths (reports/round8-k04.md).

Equivalence asserted here, against verbatim round7-logic
references:

  * _coverage_curve with the interval-crit index (bisect to
    overlapping interval crits; debt updates with
    eps >= max interval width skipped as provably irrelevant;
    eps < max width falls back to the full scan) equals a
    full-scan reference over a shared-state check sequence in
    all decision modes, including tiny-overlap checks that
    take the fallback and deep-refinement iterations.  Final
    crit lo/hi and relevant debt (debt < width; debt >= width
    is equivalent to no debt) also match.
  * _isolate_quad_irrational_templates (direct dyadic cells
    for one and two interior roots) equals the round7
    bisection-stack reference, template order included, for
    random and structured quadratics (both roots interior,
    one interior, roots sharing a 2^-36 cell, large
    coefficients), and crit refine ladders match.
  * _form_cmp fast paths (rational x, shared radicand) equal
    the round7 implementation on random forms including
    equality and rational/irrational mixes.
  * _level_position (comparison reuse) equals the round7
    implementation on random level lists, including x equal
    to a level and float keys that mislead the start point.
  * _form_float rational fast path equals the round7 form.
  * Real glyphs (when present) extract with pinned pair
    counts; full old/new hash equality is recorded in the
    report's A/B and bench runs.

No GA/completion claim; residual FAILs are in the report.
"""
import os
import random
import sys
from fractions import Fraction
from functools import cmp_to_key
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
rng = random.Random(20261220)


def clear_caches():
    for n in dir(ex):
        if n.endswith('_CACHE'):
            getattr(ex, n).clear()


def random_contours(r, n_contours=3, n_pts=14):
    contours = []
    for _ in range(n_contours):
        c = []
        for _ in range(n_pts):
            c.append((r.randrange(0, 1000),
                      r.randrange(0, 1400),
                      r.choice((0, 1, 1))))
        contours.append(c)
    return contours


# --- round7 references -------------------------------------------
def ref_form_cmp(x, y):
    """Verbatim round7 _form_cmp."""
    p = x[0] - y[0]
    if y[1] == 0 or y[2] == 0:
        return ex._form_sign(p, x[1], x[2])
    sl = ex._form_sign(p, x[1], x[2])
    sr = (y[1] > 0) - (y[1] < 0)
    if sl == 0:
        return -sr
    if sr == 0 or sl != sr:
        return sl
    l2p = p * p + x[1] * x[1] * x[2]
    l2q = 2 * p * x[1]
    r2 = y[1] * y[1] * y[2]
    c = ex._form_sign(l2p - r2, l2q, x[2])
    return c if sl > 0 else -c


def ref_form_float(form):
    p, q, d = form
    try:
        if d < 0:
            return float('nan')
        v = float(p) + float(q) * sqrt(float(d))
    except (OverflowError, ValueError):
        return float('nan')
    return v if v == v and abs(v) != float('inf') else float('nan')


def ref_level_position(levels, level_keys, x):
    from bisect import bisect_right
    kx = ref_form_float(x)
    pos = bisect_right(level_keys, kx) if kx == kx else 0
    while pos > 0 and ref_form_cmp(levels[pos - 1], x) > 0:
        pos -= 1
    while pos < len(levels) and ref_form_cmp(levels[pos], x) <= 0:
        pos += 1
    equal = pos > 0 and ref_form_cmp(levels[pos - 1], x) == 0
    return pos, equal


def ref_quad_irrational_templates(poly):
    """Round7 _isolate_quad_irrational_templates: single-root
    direct cell, otherwise the bisection stack."""
    c0, c1, c2 = poly
    disc = c1 * c1 - 4 * c2 * c0
    centre = -c1 / (2 * c2)
    q = F(1, 1) / (2 * abs(c2))
    roots = ((centre, -q, disc), (centre, q, disc))
    zero = (F(0), F(0), F(0))
    one = (F(1), F(0), F(0))
    interior = [r for r in roots
                if ref_form_cmp(r, zero) > 0
                and ref_form_cmp(r, one) < 0]
    if not interior:
        return ()
    eps_t = F(1, 2 ** 36)
    if len(interior) == 1:
        r = interior[0]
        k = None
        try:
            guess = float(r[0]) + float(r[1]) * sqrt(float(r[2]))
            cand = int(guess * 2 ** 36)
        except (OverflowError, ValueError):
            cand = None
        if cand is not None and 0 <= cand < 2 ** 36:
            for _ in range(16):
                if ref_form_cmp(r, (F(cand, 2 ** 36),
                                    F(0), F(0))) < 0:
                    cand -= 1
                elif ref_form_cmp(r, (F(cand + 1, 2 ** 36),
                                      F(0), F(0))) >= 0:
                    cand += 1
                else:
                    k = cand
                    break
                if not 0 <= cand < 2 ** 36:
                    break
        if k is not None:
            lo = F(k, 2 ** 36)
            return (('forms', roots, lo, lo + eps_t),)
    stack = [(F(0), F(1), len(interior))]
    out = []
    while stack:
        lo, hi, cnt = stack.pop()
        if cnt == 0:
            continue
        if cnt == 1 and hi - lo <= eps_t:
            out.append(('forms', roots, lo, hi))
            continue
        mid = (lo + hi) / 2
        lo_form = (lo, F(0), F(0))
        mid_form = (mid, F(0), F(0))
        left = sum(1 for r in roots
                   if ref_form_cmp(r, lo_form) > 0
                   and ref_form_cmp(r, mid_form) <= 0)
        stack.append((lo, mid, left))
        stack.append((mid, hi, cnt - left))
    return tuple(out)


def ref_coverage_curve(contours, a, b, axis_y, decision=False):
    """Round7 _coverage_curve logic: full interval scan with
    debt recording, exact ivs sort, exact widest-first gaps."""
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


def crit_state(contours, axis_y, edges):
    """(lo, hi, relevant debt) for axis + edge interval crits.
    Relevant debt is debt when debt < width, else None: a
    recorded debt >= width cannot affect any later refine."""
    ctx = ex._curve_ctx(contours, axis_y)
    state = []
    sources = [ctx[2]]
    for e in edges:
        la = ex._edge_line(e, axis_y)
        sources.append(ex._edge_crits(contours, axis_y, e,
                                      la[0], la[1], _ctx=ctx))
    for src in sources:
        for cr in src.intervals:
            width = cr.hi - cr.lo
            debt = cr.debt if (cr.debt is not None
                               and cr.debt < width) else None
            state.append((cr.lo, cr.hi, debt))
    return state


# --- _form_cmp / _form_float fast paths --------------------------
def random_form(r):
    kind = r.randrange(4)
    p = F(r.randrange(-2000, 2000), r.choice((1, 2, 3, 7)))
    if kind == 0:
        return (p, F(0), F(r.randrange(0, 50)))
    if kind == 1:
        return (p, F(r.randrange(-50, 50), r.choice((1, 2, 5))),
                F(0))
    d = F(r.randrange(1, 500), r.choice((1, 2, 3)))
    return (p, F(r.randrange(-50, 51), r.choice((1, 2, 5))), d)


bad = compared = 0
forms = [random_form(rng) for _ in range(300)]
# Shared-radicand and equality cases.
for _ in range(100):
    d = F(rng.randrange(1, 500), 3)
    forms.append((F(rng.randrange(-100, 100)),
                  F(rng.randrange(-20, 21), 2), d))
    forms.append((F(rng.randrange(-100, 100)),
                  F(rng.randrange(-20, 21), 2), d))
forms += forms[:20]
for x in forms:
    for y in rng.sample(forms, 12):
        compared += 1
        if ex._form_cmp(x, y) != ref_form_cmp(x, y):
            bad += 1
    fx, rfx = ex._form_float(x), ref_form_float(x)
    if not (fx == rfx or (fx != fx and rfx != rfx)):
        bad += 1
check(f"form_cmp/form_float fast paths ({compared} compares)",
      bad == 0, f"mismatch={bad}")

# --- _level_position ---------------------------------------------
bad = compared = 0
for _trial in range(200):
    levels = [random_form(rng) for _ in range(rng.randrange(0, 25))]
    levels.sort(key=cmp_to_key(ref_form_cmp))
    # Dedupe exact-equal levels, as scanline structure does.
    dedup = []
    for lv in levels:
        if not dedup or ref_form_cmp(dedup[-1], lv) != 0:
            dedup.append(lv)
    levels = dedup
    keys = [ref_form_float(lv) for lv in levels]
    xs = [random_form(rng) for _ in range(8)]
    if levels:
        xs += [rng.choice(levels)]
    for x in xs:
        compared += 1
        if ex._level_position(levels, keys, x) != \
                ref_level_position(levels, keys, x):
            bad += 1
check(f"level_position comparison reuse ({compared} queries)",
      bad == 0, f"mismatch={bad}")

# --- quadratic irrational isolation ------------------------------
def quad_poly(r, scale=1):
    # Roots are irrational iff disc > 0 and not a square;
    # caller filters with _rational_roots_deg_le2.
    return [F(r.randrange(-200, 201) * scale),
            F(r.randrange(-400, 401) * scale),
            F(r.choice((-3, -2, -1, 1, 2, 3)) * scale)]


polys = []
while len(polys) < 400:
    p = quad_poly(rng)
    if ex._rational_roots_deg_le2(p) is None:
        polys.append(p)
while len(polys) < 450:
    p = quad_poly(rng, scale=10 ** 9)
    if ex._rational_roots_deg_le2(p) is None:
        polys.append(p)
# Both roots interior: (t - c)^2 - d with c in (0, 1) and
# sqrt(d) < min(c, 1 - c), d a non-square rational.
added = 0
while added < 200:
    c = F(rng.randrange(20, 81), 100)
    d = F(rng.randrange(1, 300), 10000)
    if d >= min(c, 1 - c) ** 2:
        continue
    p = [c * c - d, -2 * c, F(1)]
    if ex._rational_roots_deg_le2(p) is None:
        polys.append(p)
        added += 1
# Structured: roots at 1/2 +- sqrt(2)/2^40 (shared 2^-36 cell,
# stack fallback), 1/2 +- sqrt(2)/4 (both interior, direct),
# one interior root, roots outside [0, 1].
polys += [
    [F(1, 4) - F(2, 2 ** 80), F(-1), F(1)],
    [F(1, 4) - F(1, 8), F(-1), F(1)],
    [F(-2), F(0), F(1)],
    [F(7), F(-6), F(1)],
    [F(7), F(6), F(1)],
]
bad = two_root = 0
for p in polys:
    got = ex._isolate_quad_irrational_templates(p)
    want = ref_quad_irrational_templates(p)
    if len(want) == 2:
        two_root += 1
    if got != want:
        bad += 1
        if bad <= 3:
            print(f"  quad mismatch poly={p} got={got} want={want}")
    # Refine ladder through crit construction.
    for u_of_t in ((F(3), F(-2), F(7)), (F(0), F(100), F(-5))):
        got_crits = ex._crits_from_templates(got, u_of_t)
        want_crits = ex._crits_from_templates(want, u_of_t)
        for eps in (F(1, 2 ** 20), F(1, 2 ** 60)):
            if [c.refine(eps) for c in got_crits] != \
                    [c.refine(eps) for c in want_crits]:
                bad += 1
check(f"quad irrational isolation ({len(polys)} polys, "
      f"{two_root} two-crit)", bad == 0, f"mismatch={bad}")

# --- _coverage_curve interval index ------------------------------
bad_cov = compared_cov = 0
for trial in range(4):
    contours = random_contours(random.Random(81000 + trial),
                               n_contours=3, n_pts=12)
    for axis_y in (False, True):
        edges = ex._candidate_edges(contours, axis_y)
        pairs = [(a, b) for a in edges for b in edges
                 if b['coord'] > a['coord']
                 and min(a['hi'], b['hi']) > max(a['lo'], b['lo'])]
        rng.shuffle(pairs)
        pairs = pairs[:8]
        # Tiny-overlap variants: eps << interval widths, so
        # the index falls back to the full scan and refinement
        # iterations actually shrink crits.
        tiny = []
        for a, b in pairs[:4]:
            lo = max(a['lo'], b['lo'])
            hi = min(a['hi'], b['hi'])
            mid = (lo + hi) / 2
            for width in (F(1, 10 ** 7), F(1, 10 ** 4)):
                a2 = dict(a, lo=mid - width, hi=mid + width)
                b2 = dict(b, lo=mid - width, hi=mid + width)
                tiny.append((a2, b2))
        sequence = pairs + tiny + pairs[:4]
        results = {}
        states = {}
        for label, impl in (('new', ex._coverage_curve),
                            ('ref', ref_coverage_curve)):
            clear_caches()
            out = []
            for a, b in sequence:
                for decision in ('margin', True, False):
                    out.append(impl(contours, a, b, axis_y,
                                    decision=decision))
            results[label] = out
            states[label] = crit_state(contours, axis_y, edges)
        compared_cov += len(results['new'])
        if results['new'] != results['ref'] \
                or states['new'] != states['ref']:
            bad_cov += 1
            print(f"  coverage mismatch trial={trial} "
                  f"axis_y={axis_y} verdicts_equal="
                  f"{results['new'] == results['ref']} "
                  f"state_equal={states['new'] == states['ref']}")
check(f"coverage_curve interval index ({compared_cov} verdicts)",
      bad_cov == 0, f"mismatch={bad_cov}")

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
