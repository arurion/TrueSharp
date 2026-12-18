import os
# Reference geometry compiler (rectilinear glyphs) following spec 3.6 / 5.3: selectors -> phases 2a,2b,3,5,6
import sys,array
from fractions import Fraction
_BASE=os.environ.get('TS_VT_DIR',os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,_BASE)
from vtlib import *
class DoF(Exception): pass
class Undef(Exception): pass
class Ambiguous(Exception): pass
def area(c): return sum(c[i][0]*c[(i+1)%len(c)][1]-c[(i+1)%len(c)][0]*c[i][1] for i in range(len(c)))/2
# ---------- true quadratic outline: sections, candidates, material ----------
# Spec draft 3.6.1 items 1/3/5 (C01): a contour is a cyclic sequence of
# on/off-curve vertices.  A *section* is a maximal run on-curve ->
# off-curve* -> on-curve (implied on-curve joints between consecutive
# off-curve vertices split it into quadratic pieces).  A curve section
# whose endpoint secant satisfies the direction threshold is one
# candidate edge: constituents are ALL original vertices of the section
# (implied joints have no vertex number), coord is the mean of the
# endpoint v coordinates, and the projection interval includes piece
# u-extrema.  Its constituent chords are then not separate candidates.
# Sections whose secant fails keep the legacy chord candidates.
# Material identity is evaluated on the true quadratic outline
# (nonzero winding), never on the chord polygon through control
# points: that polygon cancels a counter whose boundary bulges into
# the bar and fabricated a Middle bar across the void (C01 blocker).
def _on_curve(q):
    return q[2] if len(q) > 2 else 1

def _sections(contours):
    """[(dict)] sections with pieces [(P0,P1,P2) Fraction xy triples],
    pts (global original indices), start/end xy, chord_keys, contour,
    off_count.  Straight sections have one piece, control = midpoint."""
    out = []
    base = 0
    for ci, c in enumerate(contours):
        n = len(c)
        if n == 0:
            continue
        def xy(k):
            return (Fraction(c[k % n][0]), Fraction(c[k % n][1]))
        ons = [k for k in range(n) if _on_curve(c[k])]
        if not ons:
            # all off-curve: implied joints between consecutive vertices
            pieces = []
            for k in range(n):
                a, b = xy(k - 1), xy(k)
                joint_a = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                d = xy(k + 1)
                joint_b = ((b[0] + d[0]) / 2, (b[1] + d[1]) / 2)
                pieces.append((joint_a, b, joint_b))
            out.append(dict(contour=ci, pieces=pieces,
                            pts=[base + k for k in range(n)],
                            start=pieces[0][0], end=pieces[-1][2],
                            chord_keys={(ci, k) for k in range(n)},
                            off_count=n))
            base += n
            continue
        # walk cyclically from an on-curve vertex, section by section
        order = [(ons[0] + i) % n for i in range(n)]
        i = 0
        while i < n:
            s = order[i]
            offs = []
            j = i + 1
            while j < n and not _on_curve(c[order[j]]):
                offs.append(order[j]); j += 1
            e = order[j % n]
            # pieces: start, off1, implied, off2, ..., end
            nodes = [xy(s)]
            for m, k in enumerate(offs):
                if m:
                    prev = xy(offs[m - 1]); cur = xy(k)
                    nodes.append(((prev[0] + cur[0]) / 2,
                                  (prev[1] + cur[1]) / 2))
                nodes.append(xy(k))
            nodes.append(xy(e))
            if offs:
                pieces = [(nodes[2 * m], nodes[2 * m + 1], nodes[2 * m + 2])
                          for m in range(len(offs))]
            else:
                a, b = xy(s), xy(e)
                pieces = [(a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b)]
            pts = [base + s] + [base + k for k in offs]
            if e != s:
                pts.append(base + e)
            chord_keys = {(ci, order[i + m]) for m in range(len(offs) + 1)}
            out.append(dict(contour=ci, pieces=pieces, pts=pts,
                            start=xy(s), end=xy(e), chord_keys=chord_keys,
                            off_count=len(offs)))
            i = j
        base += n
    return out

def _piece_area2(pieces):
    """Twice signed area of quadratic pieces, exact Fractions."""
    total = Fraction(0)
    for p0, p1, p2 in pieces:
        # x(t)=ax t^2+bx t+cx, y(t)=ay t^2+by t+cy; integral x y'-y x'
        ax = p0[0] - 2 * p1[0] + p2[0]; bx = 2 * (p1[0] - p0[0]); cx = p0[0]
        ay = p0[1] - 2 * p1[1] + p2[1]; by = 2 * (p1[1] - p0[1]); cy = p0[1]
        # integrand coefficients t^2..t^0 (t^3 cancels: 2ax ay-2ay ax=0)
        c2 = 2 * bx * ay - ax * by - ay * bx
        c1 = 2 * (cx * ay - cy * ax)
        c0 = cx * by - cy * bx
        total += c2 / 3 + c1 / 2 + c0
    return total

def _quad_extremum_u(pieces, ui):
    """u values at interior extrema of pieces along coordinate ui."""
    vals = []
    for p0, p1, p2 in pieces:
        a = p0[ui] - 2 * p1[ui] + p2[ui]
        b = 2 * (p1[ui] - p0[ui])
        if a == 0:
            continue
        t = -b / (2 * a)
        if 0 < t < 1:
            vals.append((1 - t) ** 2 * p0[ui] + 2 * (1 - t) * t * p1[ui]
                        + t ** 2 * p2[ui])
    return vals

def _candidate_edges(contours, axis_y):
    """Candidate edges for bars (axis_y) or stems.  Edge dicts carry
    pts/coord/lo/hi/contour/interior/p/q as the pairing code expects;
    p/q are the secant endpoints (section endpoints or chord ends).
    Consecutive collinear same-direction chord candidates in one
    contour merge into one candidate edge whose constituents are the
    whole continuous vertex sequence (spec 3.6.1 items 1/3, C02):
    without this a slanted edge split by a collinear intermediate
    vertex fragmented into segment pairs and tied TH067, and a
    horizontal/vertical edge split on the high side lost the far
    segment's constituents.  section_id is the frozenset of section
    indices the edge spans (pairing exclusion is by intersection)."""
    ui = 0 if axis_y else 1
    vi = 1 - ui
    sections = _sections(contours)
    areas = {}
    for sec in sections:
        areas[sec['contour']] = areas.get(sec['contour'], Fraction(0)) \
            + _piece_area2(sec['pieces'])
    edges, suppressed, seen = [], set(), set()
    def curve_pieces(sec):
        return tuple((float(p0[ui]), float(p0[vi]), float(p1[ui]),
                      float(p1[vi]), float(p2[ui]), float(p2[vi]))
                     for p0, p1, p2 in sec['pieces'])
    chord_section = {}
    for si, sec in enumerate(sections):
        for key in sec['chord_keys']:
            chord_section[key] = (si, sec)
    degenerate = set()
    for ci, c in enumerate(contours):
        pts = [(q[0], q[1]) for q in c]
        distinct = [q for q in pts if q != pts[0]] if pts else []
        if not distinct or all(
                (distinct[0][0] - pts[0][0]) * (q[1] - pts[0][1])
                == (distinct[0][1] - pts[0][1]) * (q[0] - pts[0][0])
                for q in pts):
            degenerate.add(ci)
    def interior(ci, dx, dy):
        # 0 marks a degenerate (all-vertices-collinear, material-free)
        # contour for the material-test exemption.  Signed area 0
        # alone is not degenerate: self-intersecting lobes cancel in
        # area but carry material (C02 bowtie / self-crossing curve).
        if ci in degenerate:
            return 0
        area = areas.get(ci, Fraction(0))
        if area == 0:
            return 1
        if axis_y:
            return 1 if (dx > 0) == (area > 0) else -1
        return 1 if (dy < 0) == (area > 0) else -1
    def add(edge):
        key = (edge['contour'], tuple(edge['pts']), edge['coord'],
               edge['lo'], edge['hi'])
        if key not in seen:
            seen.add(key); edges.append(edge)
    for si, sec in enumerate(sections):
        if not sec['off_count']:
            continue
        du = sec['end'][ui] - sec['start'][ui]
        dv = sec['end'][vi] - sec['start'][vi]
        if du == 0 or abs(dv) > abs(du) / 4:
            continue
        us = [sec['start'][ui], sec['end'][ui]] \
            + _quad_extremum_u(sec['pieces'], ui)
        dx = sec['end'][0] - sec['start'][0]
        dy = sec['end'][1] - sec['start'][1]
        add(dict(pts=sorted(set(sec['pts'])),
                 coord=float((sec['start'][vi] + sec['end'][vi]) / 2),
                 lo=float(min(us)), hi=float(max(us)),
                 contour=sec['contour'],
                 interior=interior(sec['contour'], dx, dy),
                 p=(float(sec['start'][0]), float(sec['start'][1]), 1),
                 q=(float(sec['end'][0]), float(sec['end'][1]), 1),
                 curve_pieces=curve_pieces(sec),
                 section_id=frozenset((si,))))
        suppressed |= sec['chord_keys']
    chords = []
    base = 0
    order = 0
    for ci, c in enumerate(contours):
        n = len(c)
        for k in range(n):
            if (ci, k) not in suppressed:
                a, b = c[k], c[(k + 1) % n]
                dx, dy = b[0] - a[0], b[1] - a[1]
                if axis_y:
                    ok = dx != 0 and abs(dy) <= 0.25 * abs(dx)
                else:
                    ok = dy != 0 and abs(dx) <= 0.25 * abs(dy)
                if ok:
                    si, sec = chord_section[(ci, k)]
                    chords.append(dict(
                        order=order, contour=ci, k=k, p=a, q=b,
                        pts=[base + k, base + (k + 1) % n],
                        section=si, sec=sec))
            order += 1
        base += n
    by_key = {(ch['contour'], ch['k']): ch for ch in chords}
    def continues(prev, cur):
        vx = prev['q'][0] - prev['p'][0]
        vy = prev['q'][1] - prev['p'][1]
        wx = cur['q'][0] - cur['p'][0]
        wy = cur['q'][1] - cur['p'][1]
        return vx * wy - vy * wx == 0 and vx * wx + vy * wy > 0
    runs, used = [], set()
    for ch in chords:
        ci, k = ch['contour'], ch['k']
        n = len(contours[ci])
        prev = by_key.get((ci, (k - 1) % n))
        if prev is not None and continues(prev, ch):
            continue
        run = [ch]
        used.add((ci, k))
        cur = ch
        while True:
            nxt = by_key.get((ci, (cur['k'] + 1) % n))
            if nxt is None or (ci, nxt['k']) in used \
                    or not continues(cur, nxt):
                break
            run.append(nxt)
            used.add((ci, nxt['k']))
            cur = nxt
        runs.append(run)
    for ch in chords:
        if (ch['contour'], ch['k']) not in used:
            runs.append([ch])
            used.add((ch['contour'], ch['k']))
    chord_edges = []
    for run in runs:
        p, q = run[0]['p'], run[-1]['q']
        ci = run[0]['contour']
        sections = []
        pieces = []
        for ch in run:
            if ch['section'] not in sections:
                sections.append(ch['section'])
                pieces.extend(curve_pieces(ch['sec']))
        chord_edges.append((run[0]['order'], dict(
            pts=sorted({pt for ch in run for pt in ch['pts']}),
            coord=(p[vi] + q[vi]) / 2,
            lo=min(p[ui], q[ui]), hi=max(p[ui], q[ui]),
            contour=ci,
            interior=interior(ci, q[0] - p[0], q[1] - p[1]),
            p=p, q=q, curve_pieces=tuple(pieces),
            section_id=frozenset(sections))))
    for _order, edge in sorted(chord_edges, key=lambda x: x[0]):
        add(edge)
    return edges

def _has_curve(contours):
    return any(not _on_curve(q) for c in contours for q in c)

_CURVE_CACHE = {}

def _intersection_us(pairs):
    """Approximate u coordinates where quadratic pieces intersect
    (C02): recursive de Casteljau subdivision with control-polygon
    bounding boxes.  The scanline classification can change at a
    piece-piece intersection (crossing order swaps; with nonzero
    base winding a filled interval can become void), so coverage
    subdivision must split there -- endpoints/extrema alone miss
    narrow self-intersection lenses.  Spurious near-miss crit values
    are harmless.  Coincident pieces would subdivide without bound,
    so each pair has a node cap; terminal nodes then sample the
    overlap (classification is constant along it except at the
    already-critical endpoints)."""
    out = []
    def bbox(pc):
        us = [p[0] for p in pc]; vs = [p[1] for p in pc]
        return min(us), max(us), min(vs), max(vs)
    def split(pc):
        (u0, v0), (u1, v1), (u2, v2) = pc
        a = ((u0 + u1) / 2, (v0 + v1) / 2)
        b = ((u1 + u2) / 2, (v1 + v2) / 2)
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        return ((u0, v0), a, m), (m, b, (u2, v2))
    for pa, pb in pairs:
        stack = [(pa, pb)]
        nodes = 0
        while stack:
            a, b = stack.pop()
            nodes += 1
            ba, bb = bbox(a), bbox(b)
            ulo = max(ba[0], bb[0]); uhi = min(ba[1], bb[1])
            vlo = max(ba[2], bb[2]); vhi = min(ba[3], bb[3])
            if ulo > uhi or vlo > vhi:
                continue
            if max(ba[1] - ba[0], ba[3] - ba[2],
                   bb[1] - bb[0], bb[3] - bb[2]) <= 1e-7 \
                    or nodes > 20000:
                out.append((ulo + uhi) / 2)
                continue
            ea = (ba[1] - ba[0]) + (ba[3] - ba[2])
            eb = (bb[1] - bb[0]) + (bb[3] - bb[2])
            if ea >= eb:
                a1, a2 = split(a)
                stack.append((a1, b)); stack.append((a2, b))
            else:
                b1, b2 = split(b)
                stack.append((a, b1)); stack.append((a, b2))
    return out

def _poly_roots_01(coeffs):
    """Real roots in [0,1] of a float polynomial (coeffs low->high),
    by recursive derivative partitioning + bisection.  Used for
    branch-switch resultants (degree <= 4); tangency roots at a
    derivative root with near-zero value are included."""
    coeffs = list(coeffs)
    scale = max((abs(c) for c in coeffs), default=0.0)
    if scale == 0:
        return []
    while len(coeffs) > 1 and abs(coeffs[-1]) <= scale * 1e-14:
        coeffs.pop()
    if len(coeffs) <= 1:
        return []
    def val(x):
        v = 0.0
        for c in reversed(coeffs):
            v = v * x + c
        return v
    if len(coeffs) == 2:
        r = -coeffs[0] / coeffs[1]
        return [r] if 0.0 <= r <= 1.0 else []
    deriv = [coeffs[i] * i for i in range(1, len(coeffs))]
    cuts = [0.0] + sorted(_poly_roots_01(deriv)) + [1.0]
    roots = []
    for lo, hi in zip(cuts, cuts[1:]):
        vlo, vhi = val(lo), val(hi)
        if abs(vlo) <= scale * 1e-12:
            roots.append(lo)
        if vlo == 0 or vhi == 0 or (vlo > 0) == (vhi > 0):
            continue
        a, b, fa = lo, hi, vlo
        for _ in range(80):
            m = (a + b) / 2
            fm = val(m)
            if (fm > 0) == (fa > 0):
                a, fa = m, fm
            else:
                b = m
        roots.append((a + b) / 2)
    if abs(val(1.0)) <= scale * 1e-12:
        roots.append(1.0)
    return roots

_BRANCH_CRIT_CACHE = {}

def _branch_crit_us(edge, alpha, beta):
    """u where the edge boundary value switches branch: two section
    branches equidistant from the secant.  Resultant of
    Ui(t)=Uj(s) and Vi(t)+Vj(s)=2(alpha u+beta) in s, roots t in
    [0,1] mapped to u=Ui(t); spurious roots are harmless."""
    pieces = edge.get('curve_pieces', ())
    key = (pieces, alpha, beta)
    hit = _BRANCH_CRIT_CACHE.get(key)
    if hit is not None:
        return hit
    polys = []
    for (u0, v0, u1, v1, u2, v2) in pieces:
        polys.append(((u0 - 2 * u1 + u2, 2 * (u1 - u0), u0),
                      (v0 - 2 * v1 + v2, 2 * (v1 - v0), v0)))
    out = []
    for i in range(len(polys)):
        (au, bu, cu), (av, bv, cv) = polys[i]
        wi = (av - 2 * alpha * au, bv - 2 * alpha * bu,
              cv - 2 * alpha * cu - 2 * beta)
        for j in range(i, len(polys)):
            (du, eu, fu), (dv, ev, fv) = polys[j]
            # eq1: du s^2+eu s+(fu-Ui(t)); eq2: (dv-2a du)s^2+...
            A1, B1 = du, eu
            C1 = [fu - cu, -bu, -au]
            A2, B2 = dv - 2 * alpha * du, ev - 2 * alpha * eu
            C2 = [fv - 2 * alpha * fu + wi[2], wi[1], wi[0]]
            if A1 == 0 and A2 == 0:
                if B1 == 0 and B2 == 0:
                    continue
                res = [B1 * C2[k] - B2 * C1[k] for k in range(3)]
            else:
                d1 = [A1 * C2[k] - A2 * C1[k] for k in range(3)]
                d2 = [B1 * C2[k] - B2 * C1[k] for k in range(3)]
                res = [0.0] * 5
                for x in range(3):
                    for y in range(3):
                        res[x + y] += d1[x] * d1[y]
                for k in range(3):
                    res[k] -= (A1 * B2 - A2 * B1) * d2[k]
            for t in _poly_roots_01(res):
                out.append(au * t * t + bu * t + cu)
    if len(_BRANCH_CRIT_CACHE) >= 1024:
        _BRANCH_CRIT_CACHE.clear()
    _BRANCH_CRIT_CACHE[key] = out
    return out


def _curve_pieces(contours, axis_y):
    """Float quadratic pieces in (u,v) + critical u values, cached.
    Piece: (u0,v0,u1,v1,u2,v2,umin,umax).  Critical u includes piece
    endpoints/extrema and piece-piece intersection u (C02)."""
    key = (axis_y, tuple(tuple((q[0], q[1], _on_curve(q)) for q in c)
                          for c in contours))
    hit = _CURVE_CACHE.get(key)
    if hit is not None:
        return hit
    ui = 0 if axis_y else 1
    vi = 1 - ui
    pieces, crit = [], set()
    for sec in _sections(contours):
        for p0, p1, p2 in sec['pieces']:
            u0, v0 = float(p0[ui]), float(p0[vi])
            u1, v1 = float(p1[ui]), float(p1[vi])
            u2, v2 = float(p2[ui]), float(p2[vi])
            us = [u0, u2]
            a = u0 - 2 * u1 + u2; b = 2 * (u1 - u0)
            if a != 0:
                t = -b / (2 * a)
                if 0 < t < 1:
                    us.append((1 - t) ** 2 * u0 + 2 * (1 - t) * t * u1
                              + t ** 2 * u2)
            pieces.append((u0, v0, u1, v1, u2, v2, min(us), max(us)))
            crit.update(us)
    triples = [((p[0], p[1]), (p[2], p[3]), (p[4], p[5]))
               for p in pieces]
    crit.update(_intersection_us(
        [(triples[i], triples[j])
         for i in range(len(triples))
         for j in range(i + 1, len(triples))]))
    if len(_CURVE_CACHE) >= 256:
        _CURVE_CACHE.clear()
    _CURVE_CACHE[key] = (pieces, crit)
    return pieces, crit

def _quad_roots(a, b, c):
    """Real roots of a t^2+b t+c (floats), stable enough for scanlines."""
    if a == 0:
        return [-c / b] if b != 0 else []
    disc = b * b - 4 * a * c
    if disc < 0:
        return [ -b / (2 * a)] if disc > -1e-9 * max(1.0, b * b) else []
    sq = disc ** 0.5
    return [(-b - sq) / (2 * a), (-b + sq) / (2 * a)]

def _scanline_covered(pieces, u, va, vb):
    """True iff open segment (u,va)-(u,vb) lies in nonzero-winding
    material with a a lower and b an upper winding-layer boundary.
    Winding along the scanline changes by sign(du/dt) at each outline
    crossing (CCW bottom edge du>0: 0->1; top edge du<0: 1->0)."""
    if vb <= va:
        return False
    crossings = []
    for (u0, v0, u1, v1, u2, v2, umin, umax) in pieces:
        if u < umin - 1e-9 or u > umax + 1e-9:
            continue
        a = u0 - 2 * u1 + u2; b = 2 * (u1 - u0); c = u0 - u
        if a == 0 and b == 0:
            if c == 0:      # piece lies on the scanline: partition only
                crossings.append((v0, 0)); crossings.append((v2, 0))
            continue
        for t in _quad_roots(a, b, c):
            if t < -1e-12 or t >= 1 - 1e-12:
                continue    # half-open: shared vertex counted once
            t = max(0.0, t)
            du = 2 * a * t + b
            sign = 1 if du > 1e-12 else -1 if du < -1e-12 else 0
            v = (1 - t) ** 2 * v0 + 2 * (1 - t) * t * v1 + t ** 2 * v2
            crossings.append((v, sign))
    crossings.sort()
    # winding just below / above a level, and inside (va,vb)
    tol = 1e-9
    def wn_below(x):
        return sum(s for v, s in crossings if v < x - tol)
    def wn_above(x):
        return sum(s for v, s in crossings if v <= x + tol)
    if not (abs(wn_above(va)) > abs(wn_below(va))
            and abs(wn_below(vb)) > abs(wn_above(vb))):
        return False
    wn = 0; prev = None
    i = 0
    while i < len(crossings):
        v = crossings[i][0]
        if prev is not None and v > prev + 1e-9:
            lo_i, hi_i = max(prev, va), min(v, vb)
            if hi_i > lo_i + 1e-9 and wn == 0:
                return False
        while i < len(crossings) and crossings[i][0] <= v + 1e-9:
            wn += crossings[i][1]; i += 1
        prev = v
    if prev is not None and vb > max(prev, va) + 1e-9 and wn == 0:
        return False
    if prev is None:
        return False
    return True

def _coverage_curve(contours, a, b, axis_y, decision=False):
    """Material coverage of pair (a,b) on the true quadratic outline.
    Adaptive subdivision of the projection overlap: initial intervals
    are split at piece endpoint/extremum u and at u where the a/b
    secant lines meet the outline; an interval is accepted when the
    scanline classification agrees at 1/4, 1/2, 3/4, else bisected.
    decision=True returns coverage >= 1/2 - 10^-9 (spec 3.6.1
    item 5 tolerance band) with early exit once the covered (or
    uncovered) measure alone settles it.  Initial intervals split at
    piece endpoints/extrema, piece-piece intersections, secant-line
    intersections and edge branch switches (C02), where the scanline
    classification can change."""
    lo = float(max(a['lo'], b['lo'])); hi = float(min(a['hi'], b['hi']))
    if hi <= lo:
        return False if decision else 0.0
    pieces, crit_all = _curve_pieces(contours, axis_y)
    ui = 0 if axis_y else 1
    vi = 1 - ui
    def line(edge):
        (x1, y1), (x2, y2) = edge['p'][:2], edge['q'][:2]
        u1, v1 = float((x1, y1)[ui]), float((x1, y1)[vi])
        u2, v2 = float((x2, y2)[ui]), float((x2, y2)[vi])
        if u2 == u1:
            return 0.0, (v1 + v2) / 2
        alpha = (v2 - v1) / (u2 - u1)
        return alpha, v1 - alpha * u1
    la, lb = line(a), line(b)
    def edge_v(edge, ln, u):
        # True boundary v(u) of the candidate's curve section; the
        # secant line only selects the branch (folded section) and
        # extrapolates where the section does not reach u (merged
        # disjoint segments, chord projection beyond the curve).
        # Using the secant itself would put va/vb inside the material
        # for a sagging/bulging edge and fail the layer-boundary test.
        secant = ln[0] * u + ln[1]
        best = None
        for (u0, v0, u1, v1, u2, v2) in edge.get('curve_pieces', ()):
            if u < min(u0, u2) - 1e-9 or u > max(u0, u2) + 1e-9:
                # u-extremum may extend beyond endpoints
                qa = u0 - 2 * u1 + u2; qb = 2 * (u1 - u0)
                if qa == 0:
                    continue
                t = -qb / (2 * qa)
                if not 0 < t < 1:
                    continue
                ue = (1 - t) ** 2 * u0 + 2 * (1 - t) * t * u1 + t ** 2 * u2
                if u < min(u0, u2, ue) - 1e-9 or u > max(u0, u2, ue) + 1e-9:
                    continue
            qa = u0 - 2 * u1 + u2; qb = 2 * (u1 - u0); qc = u0 - u
            if qa == 0 and qb == 0:
                continue
            for t in _quad_roots(qa, qb, qc):
                if -1e-12 <= t <= 1 + 1e-12:
                    t = min(1.0, max(0.0, t))
                    v = (1 - t) ** 2 * v0 + 2 * (1 - t) * t * v1 + t ** 2 * v2
                    # branch nearest the secant; tie to the smaller v
                    # (spec 3.6.1 item 5, C02)
                    if best is None \
                            or abs(v - secant) < abs(best - secant) - 1e-9 \
                            or (abs(abs(v - secant)
                                    - abs(best - secant)) <= 1e-9
                                and v < best):
                        best = v
        return secant if best is None else best
    crit = {lo, hi}
    crit.update(u for u in crit_all if lo < u < hi)
    for edge, (alpha, beta) in ((a, la), (b, lb)):
        crit.update(u for u in _branch_crit_us(edge, alpha, beta)
                    if lo < u < hi)
    for alpha, beta in (la, lb):
        for (u0, v0, u1, v1, u2, v2, umin, umax) in pieces:
            qa = (v0 - 2 * v1 + v2) - alpha * (u0 - 2 * u1 + u2)
            qb = 2 * (v1 - v0) - alpha * 2 * (u1 - u0)
            qc = v0 - alpha * u0 - beta
            for t in _quad_roots(qa, qb, qc):
                if 0 <= t <= 1:
                    u = (1 - t) ** 2 * u0 + 2 * (1 - t) * t * u1 + t ** 2 * u2
                    if lo < u < hi:
                        crit.add(u)
    crit = sorted(crit)
    # merge crit values closer than 1e-9 (float noise at shared joints)
    merged = []
    for u in crit:
        if not merged or u - merged[-1] > 1e-9:
            merged.append(u)
    stack = [(merged[i], merged[i + 1]) for i in range(len(merged) - 1)
             if merged[i + 1] > merged[i]]
    stack.sort(key=lambda iv: iv[1] - iv[0])   # pop() = widest first
    total = hi - lo
    covered = uncovered = 0.0
    min_width = total * 1e-12
    while stack:
        u_lo, u_hi = stack.pop()
        width = u_hi - u_lo
        samples = []
        for f in (0.25, 0.5, 0.75):
            u = u_lo + f * width
            samples.append(_scanline_covered(
                pieces, u, edge_v(a, la, u), edge_v(b, lb, u)))
        if all(samples) or not any(samples):
            if samples[0]:
                covered += width
            else:
                uncovered += width
        elif width <= min_width:
            covered += width * sum(samples) / 3
            uncovered += width * (3 - sum(samples)) / 3
        else:
            mid = (u_lo + u_hi) / 2
            stack.append((u_lo, mid)); stack.append((mid, u_hi))
            continue
        if decision:
            if covered >= total / 2 - total * 1e-9:
                return True
            if uncovered > total / 2 + total * 1e-9:
                return False
    if decision:
        return covered >= total / 2 - total * 1e-9
    return covered / total


# ---------- scanline material identity (nonzero winding) ----------
# Ported from stage4_cases.py (spec draft 3.6.1 item 5): a candidate
# pair must bound the same scanline material interval, with no void
# between, the low edge a lower winding-layer boundary and the high
# edge an upper one, over >= 1/2 of the projection overlap.  Without
# this, geo fabricated full-height bars across counters/gaps (Sans
# 'x'/'7' Middle, Serif '5'/'7' Middle, 's' Middle) and resolved
# Serif '1' Leftmost where stage4 raises TH067.  Axis here is geo's:
# 0 = vertical stems (u=y, v=x), 1 = horizontal bars (u=x, v=y);
# curved outlines use true quadratic winding (_coverage_curve).
def _segs_uv(contours,axis):
    segs=[]
    for c in contours:
        n=len(c)
        for k in range(n):
            a,b=c[k],c[(k+1)%n]
            if axis==1:
                segs.append(((Fraction(a[0]),Fraction(a[1])),(Fraction(b[0]),Fraction(b[1]))))
            else:
                segs.append(((Fraction(a[1]),Fraction(a[0])),(Fraction(b[1]),Fraction(b[0]))))
    return segs
def _winding(segs,u,v):
    wn=0
    for (u1,v1),(u2,v2) in segs:
        if v1<=v<v2 or v2<=v<v1:
            cross=(u2-u1)*(v-v1)-(u-u1)*(v2-v1)
            if v1<=v<v2 and cross>0: wn+=1
            elif v2<=v<v1 and cross<0: wn-=1
    return wn
def _edge_v_at(edge,axis,u):
    (x1,y1),(x2,y2)=edge['p'][:2],edge['q'][:2]
    if axis==1:
        u1,v1,u2,v2=Fraction(x1),Fraction(y1),Fraction(x2),Fraction(y2)
    else:
        u1,v1,u2,v2=Fraction(y1),Fraction(x1),Fraction(y2),Fraction(x2)
    if u2==u1: return (v1+v2)/2
    return v1+(v2-v1)*(u-u1)/(u2-u1)
def material_coverage(contours,a,b,axis,segs=None,crit_all=None):
    """Exact-rational subdivision as in stage4_cases: critical u are
    overlap ends, vertex u values, segment-intersection u values;
    filled/void structure is constant between consecutive critical
    values, so midpoint sampling is exact for polygonal contours.
    segs/crit_all may be precomputed per glyph+axis (cache only;
    crit_all is filtered to the overlap, same set as stage4)."""
    lo=Fraction(max(a['lo'],b['lo'])); hi=Fraction(min(a['hi'],b['hi']))
    if hi<=lo: return Fraction(0)
    if _has_curve(contours):
        return Fraction(round(_coverage_curve(contours,a,b,axis==1)*10**9),10**9)
    if segs is None: segs=_segs_uv(contours,axis)
    crit={lo,hi}
    if crit_all is not None:
        crit.update(u for u in crit_all if lo<u<hi)
    else:
        for (u1,v1),(u2,v2) in segs:
            for u in (u1,u2):
                if lo<u<hi: crit.add(u)
        for i in range(len(segs)):
            (u1,v1),(u2,v2)=segs[i]
            for j in range(i+1,len(segs)):
                (u3,v3),(u4,v4)=segs[j]
                den=(u2-u1)*(v4-v3)-(v2-v1)*(u4-u3)
                if den==0: continue
                t=((u3-u1)*(v4-v3)-(v3-v1)*(u4-u3))/den
                s_=((u3-u1)*(v2-v1)-(v3-v1)*(u2-u1))/den
                if 0<=t<=1 and 0<=s_<=1:
                    u=u1+t*(u2-u1)
                    if lo<u<hi: crit.add(u)
    crit=sorted(crit); covered=Fraction(0)
    for u_lo,u_hi in zip(crit,crit[1:]):
        if u_hi<=u_lo: continue
        u=(u_lo+u_hi)/2
        va,vb=_edge_v_at(a,axis,u),_edge_v_at(b,axis,u)
        if vb<=va: continue
        vs={va,vb}
        for (u1,v1),(u2,v2) in segs:
            if (u1-u)*(u2-u)<0: vs.add(v1+(v2-v1)*(u-u1)/(u2-u1))
        vs_all=sorted(vs); vs=[v for v in vs_all if va<=v<=vb]
        if not all(_winding(segs,u,(x+y)/2)!=0 for x,y in zip(vs,vs[1:])): continue
        below_a=[v for v in vs_all if v<va]; above_b=[v for v in vs_all if v>vb]
        wn_below_a=_winding(segs,u,(below_a[-1]+va)/2) if below_a else 0
        wn_above_a=_winding(segs,u,(va+vs[1])/2)
        wn_below_b=_winding(segs,u,(vs[-2]+vb)/2)
        wn_above_b=_winding(segs,u,(vb+above_b[0])/2) if above_b else 0
        if abs(wn_above_a)>abs(wn_below_a) and abs(wn_below_b)>abs(wn_above_b):
            covered+=u_hi-u_lo
    return covered/(hi-lo)
def _crit_all(segs):
    """All vertex/intersection u values (superset of any overlap's
    critical set; filtered per pair in material_coverage)."""
    crit=set()
    for (u1,v1),(u2,v2) in segs: crit.update((u1,u2))
    for i in range(len(segs)):
        (u1,v1),(u2,v2)=segs[i]
        for j in range(i+1,len(segs)):
            (u3,v3),(u4,v4)=segs[j]
            den=(u2-u1)*(v4-v3)-(v2-v1)*(u4-u3)
            if den==0: continue
            t=((u3-u1)*(v4-v3)-(v3-v1)*(u4-u3))/den
            s_=((u3-u1)*(v2-v1)-(v3-v1)*(u2-u1))/den
            if 0<=t<=1 and 0<=s_<=1: crit.add(u1+t*(u2-u1))
    return crit
class Glyph:
    def __init__(s,contours,capH=None):
        s.contours=contours; s.pts=[]; s.cidx=[]; s.start=[]
        for ci,c in enumerate(contours):
            s.start.append(len(s.pts))
            for p in c: s.pts.append(p); s.cidx.append(ci)
        s.n=len(s.pts)
        xs=[p[0] for p in s.pts]; ys=[p[1] for p in s.pts]
        s.xmin,s.xmax,s.ymin,s.ymax=min(xs),max(xs),min(ys),max(ys)
        s.cx=(s.xmin+s.xmax)/2; s.cy=(s.ymin+s.ymax)/2
        s.capH=capH if capH is not None else s.ymax
        s.edges=s.find_edges()
    def pid(s,ci,k): return s.start[ci]+k
    def find_edges(s):
        """maximal runs of consecutive vertices sharing x (vertical) or y (horizontal); ink normal from travel dir (ink to the right)."""
        out=[]
        for ci,c in enumerate(s.contours):
            n=len(c)
            for axis in (0,1):    # 0: vertical edge (same x), 1: horizontal edge (same y)
                coord=lambda k:c[k%n][axis]
                other=1-axis
                i=0; seen=set()
                for k in range(n):
                    if c[k][axis]==c[(k+1)%n][axis] and c[k]!=c[(k+1)%n]:
                        # start of run: previous segment not in same run
                        if c[(k-1)%n][axis]==c[k][axis] and c[(k-1)%n]!=c[k] and n>2: continue
                        run=[k]; j=k
                        while c[j%n][axis]==c[(j+1)%n][axis] and c[j%n]!=c[(j+1)%n] and len(run)<n:
                            j+=1; run.append(j%n)
                            if (j+1)%n==k: break
                        idx=[s.pid(ci,q%n) for q in run]
                        a,b=c[run[0]],c[run[-1]]
                        d=(b[0]-a[0],b[1]-a[1])
                        normal=(d[1],-d[0])
                        nrm=(1 if normal[0]>0 else -1 if normal[0]<0 else 0, 1 if normal[1]>0 else -1 if normal[1]<0 else 0)
                        out.append(dict(axis=axis,coord=c[run[0]][axis],pts=sorted(idx),lo=min(c[q%n][other] for q in run),hi=max(c[q%n][other] for q in run),ink=nrm,contour=ci))
        return out
    def stems(s,axis):
        cache=getattr(s,'_stems_cache',None)
        if cache is None: cache=s._stems_cache={}
        if axis in cache: return list(cache[axis])
        out=s._stems_uncached(axis); cache[axis]=out; return list(out)
    def _stems_uncached(s,axis):
        """axis 0: vertical stems (pairs of vertical edges, ink between); axis 1: horizontal"""
        # candidate segment edges with spec slope threshold 0.25 (3.6.1
        # item 2), not only exact same-coord runs: curved glyphs (e/s/x)
        # must extract identically to the stage4 reference checker.
        E=_candidate_edges(s.contours,axis_y=(axis==1))
        for e in E:
            e['axis']=axis
            d=(e['q'][0]-e['p'][0],e['q'][1]-e['p'][1])
            normal=(d[1],-d[0])
            ink=1 if normal[axis]>0 else -1 if normal[axis]<0 else 0
            e['ink']=(ink,ink)
        # pairing as in stage4: every edge as low side, nearest high
        # edge whose scanline material coverage is >= 1/2 (two
        # degenerate edges keep the legacy allowance).  The old
        # ink-direction-only pairing kept void-crossing pairs.
        cache=getattr(s,'_mat_cache',None)
        if cache is None: cache=s._mat_cache={}
        if axis not in cache:
            segs=_segs_uv(s.contours,axis); cache[axis]=(segs,_crit_all(segs))
        segs,crit_all=cache[axis]
        res_dict={}
        for a in E:
            # nearest-partner pairing, all coord ties kept (spec
            # 3.6.1 item 5, C02; mirrors stage4 _pair_edges)
            eligible=[]
            for b in E:
                if b['coord']<=a['coord']: continue
                if a.get('section_id',frozenset()) & b.get('section_id',frozenset()): continue
                ov=min(a['hi'],b['hi'])-max(a['lo'],b['lo'])
                if ov<0.5*min(a['hi']-a['lo'],b['hi']-b['lo']): continue
                eligible.append(b)
            eligible.sort(key=lambda e:e['coord'])
            i=0
            while i<len(eligible):
                j=i
                while j<len(eligible) and eligible[j]['coord']==eligible[i]['coord']: j+=1
                partners=[b for b in eligible[i:j] if (a['interior']==0 and b['interior']==0) or (
                   _coverage_curve(s.contours,a,b,axis==1,decision=True)
                   if _has_curve(s.contours) else
                   material_coverage(s.contours,a,b,axis,segs,crit_all)>=Fraction(1,2)-Fraction(1,10**9))]
                if partners:
                    for b in partners: res_dict[(tuple(a['pts']),tuple(b['pts']))]=(a,b)
                    break
                i=j
        res=list(res_dict.values())
        # merge pairs sharing both boundary coords into one physical
        # stem/bar (spec 3.6.1 item 5; H inner edge split by crossbar)
        groups={}
        for a,b in res:
            k=(a['coord'],b['coord'],a.get('contour'),b.get('contour')); ov=min(a['hi'],b['hi'])-max(a['lo'],b['lo'])
            if k not in groups: groups[k]=[dict(a,pts=list(a['pts'])),dict(b,pts=list(b['pts'])),ov]
            else:
                ga,gb,gov=groups[k]
                ga['pts']=sorted(set(ga['pts'])|set(a['pts'])); gb['pts']=sorted(set(gb['pts'])|set(b['pts']))
                ga['lo']=min(ga['lo'],a['lo']); ga['hi']=max(ga['hi'],a['hi'])
                gb['lo']=min(gb['lo'],b['lo']); gb['hi']=max(gb['hi'],b['hi'])
                groups[k][2]=gov+ov
        out=[]
        for a,b,ov in groups.values():
            ca=abs(a['coord']-(s.cx if axis==0 else s.cy)); cb=abs(b['coord']-(s.cx if axis==0 else s.cy))
            outer,inner=(a,b) if ca>=cb else (b,a)      # tie -> left/bottom is Outer
            out.append(dict(outer=outer,inner=inner,lo=a,hi=b,axis=axis,ov=ov))
        return out
    def sel_stem(s,name):
        if name=='Leftmost':
            st=s.stems(0)
            if not st: raise Undef(name)
            st.sort(key=lambda z:(z['lo']['coord']+z['hi']['coord'])/2)
            if len(st)>1 and (st[0]['lo']['coord']+st[0]['hi']['coord'])==(st[1]['lo']['coord']+st[1]['hi']['coord']): raise Ambiguous(name)
            return st[0]
        if name=='Rightmost':
            st=s.stems(0)
            if not st: raise Undef(name)
            st.sort(key=lambda z:-(z['lo']['coord']+z['hi']['coord'])/2)
            if len(st)>1 and (st[0]['lo']['coord']+st[0]['hi']['coord'])==(st[1]['lo']['coord']+st[1]['hi']['coord']): raise Ambiguous(name)
            return st[0]
        if name=='Middle':
            H=s.ymax-s.ymin
            st=[z for z in s.stems(1) if s.ymin+.15*H<=(z['lo']['coord']+z['hi']['coord'])/2<=s.ymin+.85*H]
            if not st: raise Undef(name)
            # overlap first, then centre distance (3.6.1 item 6); tie=TH067
            st.sort(key=lambda z:(-z['ov'],abs((z['lo']['coord']+z['hi']['coord'])/2-s.cy)))
            if len(st)>1 and st[0]['ov']==st[1]['ov'] and abs((st[0]['lo']['coord']+st[0]['hi']['coord'])/2-s.cy)==abs((st[1]['lo']['coord']+st[1]['hi']['coord'])/2-s.cy): raise Ambiguous(name)
            return st[0]
    def sel_edge(s,name):
        if name=='Baseline':
            E=[e for e in s.edges if e['axis']==1 and e['ink'][1]==1 and -20<=e['coord']<=20]
        else:
            E=[e for e in s.edges if e['axis']==1 and e['ink'][1]==-1 and s.capH-20<=e['coord']<=s.capH+20]
        if not E: raise Undef(name)
        pts=sorted({p for e in E for p in e['pts']})
        return dict(axis=1,pts=pts,coord=E[0]['coord'])
    def extreme(s,ci,which):
        idx=range(s.start[ci],s.start[ci]+len(s.contours[ci]))
        key={'Top':lambda p:(-s.pts[p][1],p),'Bottom':lambda p:(s.pts[p][1],p),'Left':lambda p:(s.pts[p][0],p),'Right':lambda p:(-s.pts[p][0],p)}[which]
        return min(idx,key=key)
# ---------- program ops
# ('align', ('stem',name)|('edge',name)|('pt',ci,which)|('raw',n,axis_or_both))
# ('constrain', stem_name, 'Width'|'Height', cvt_index)   ('shift', edge_name|('pt',..), axis, dx26.6)   ('interp', target, p1, p2)
def compile_geo(g,ops,preserve=False,ignore_dof=False,constrain_flags=None,phase3=b''):
    # constrain_flags: MIRP flag override (Modify Keep+Append uses 0x00 so
    # cvt_cut_in cannot silently discard the generated CVT distance;
    # AlignToGrid MDRP/MDAP flags stay governed by `preserve`).
    touched={0:set(),1:set()}      # axis -> points (0:x,1:y)
    code={'2a':b'','2b':b'','3':b'','5a':b'','5b':b''}
    md=0x2E if preserve else 0x2F
    fl=0x00 if preserve else 0x1D
    def batch(pts,sh):
        if not pts: return b''
        out=b''
        for i in range(0,len(pts),254):
            ch=pts[i:i+254]; out+=P(len(ch))+op('SLOOP')+b''.join(PC32(p) for p in ch)+bytes([0x32+sh])
        return out
    def rep(pts): return min(pts)
    # figure which stems/edges have Outer.AlignToGrid companion for ConstrainTo merge
    aligned_outer=set()
    for o in ops:
        if o[0]=='align' and o[1][0]=='stem_outer': aligned_outer.add(o[1][1])
    # ('align_pts', pts, axis) for an Outer edge (direct or via alias)
    # merges into a companion ConstrainTo of the same stem: the
    # constrain's outer MDAP becomes MDAP[1] and the separate align
    # is not emitted twice (fullpath Phase 2 merge rule).
    merged_align_pts=set()
    for o in ops:
        if o[0]=='constrain':
            try: st=g.sel_stem(o[1])
            except Exception: continue
            for a in ops:
                if a[0]=='align_pts' and a[2]==st['axis'] and set(a[1])==set(st['outer']['pts']):
                    aligned_outer.add(o[1]); merged_align_pts.add(id(a))
    # Idempotent emission (spec 3.6.1, C11): an exact static
    # repetition is emitted once, by resolved physical target
    # (direct/alias and Leftmost/Rightmost single-stem forms
    # dedupe).  A Touch covered by an AlignToGrid or a
    # ConstrainTo outer MDAP on the same points/axis, and an
    # outer-edge align covered by the pair align, are not
    # emitted separately.  Shift (additive) and interp
    # (duplicate target is TH068 upstream) are never deduped.
    def _pk(pts): return tuple(sorted(set(pts)))
    align_cover=set(); constrain_outers=set(); stem_align_outers=set()
    for o in ops:
        try:
            if o[0]=='align' and o[1][0]=='stem':
                st=g.sel_stem(o[1][1])
                align_cover.add((st['axis'],_pk(st['outer']['pts']+st['inner']['pts'])))
                align_cover.add((st['axis'],_pk(st['outer']['pts'])))
                stem_align_outers.add((st['axis'],_pk(st['outer']['pts'])))
            elif o[0]=='align' and o[1][0]=='edge':
                align_cover.add((1,_pk(g.sel_edge(o[1][1])['pts'])))
            elif o[0]=='align' and o[1][0]=='pt':
                align_cover.add((1 if o[1][2] in ('Top','Bottom') else 0,
                                 (g.extreme(o[1][1],o[1][2]),)))
            elif o[0]=='align' and o[1][0]=='raw':
                align_cover.add((0,(o[1][1],))); align_cover.add((1,(o[1][1],)))
            elif o[0]=='align' and o[1][0]=='stem_outer':
                st=g.sel_stem(o[1][1])
                align_cover.add((st['axis'],_pk(st['outer']['pts'])))
            elif o[0]=='align_pts':
                align_cover.add((o[2],_pk(o[1])))
            elif o[0]=='constrain':
                st=g.sel_stem(o[1])
                constrain_outers.add((st['axis'],_pk(st['outer']['pts'])))
                # Outer align under another name (Leftmost outer
                # + Rightmost constrain on one stem) still merges.
                for a in ops:
                    if a[0]=='align' and a[1][0]=='stem_outer':
                        sta=g.sel_stem(a[1][1])
                        if sta['axis']==st['axis'] and _pk(sta['outer']['pts'])==_pk(st['outer']['pts']):
                            aligned_outer.add(o[1])
        except Exception:
            continue
    def _static_key(o):
        try:
            if o[0]=='align' and o[1][0]=='stem':
                st=g.sel_stem(o[1][1])
                return ('align-stem',st['axis'],_pk(st['outer']['pts']),_pk(st['inner']['pts']))
            if o[0]=='align' and o[1][0]=='edge':
                return ('align-pts',1,_pk(g.sel_edge(o[1][1])['pts']))
            if o[0]=='align' and o[1][0]=='pt':
                return ('align-pt',g.extreme(o[1][1],o[1][2]),
                        1 if o[1][2] in ('Top','Bottom') else 0)
            if o[0]=='align' and o[1][0]=='raw':
                return ('align-raw',o[1][1])
            if o[0]=='align' and o[1][0]=='stem_outer':
                st=g.sel_stem(o[1][1])
                return ('align-pts',st['axis'],_pk(st['outer']['pts']))
            if o[0]=='align_pts':
                return ('align-pts',o[2],_pk(o[1]))
            if o[0]=='touch_pts':
                return ('touch',o[2],_pk(o[1]))
            if o[0]=='constrain':
                st=g.sel_stem(o[1])
                return ('constrain',st['axis'],_pk(st['outer']['pts']),
                        _pk(st['inner']['pts']),o[3])
        except Exception:
            return None
        return None
    _seen=set(); _ops=[]
    for o in ops:
        if o[0]=='touch_pts' and ((o[2],_pk(o[1])) in align_cover
                                 or (o[2],_pk(o[1])) in constrain_outers):
            continue
        if o[0]=='align_pts' and (id(o) in merged_align_pts
                                  or (o[2],_pk(o[1])) in stem_align_outers):
            continue
        if o[0]=='align' and o[1][0]=='stem_outer':
            try:
                st=g.sel_stem(o[1][1])
                if (st['axis'],_pk(st['outer']['pts'])) in constrain_outers:
                    continue
            except Exception:
                pass
        key=_static_key(o)
        if key is not None:
            if key in _seen: continue
            _seen.add(key)
        _ops.append(o)
    ops=_ops
    pend_interp=[]
    for o in ops:
        k=o[0]
        if k=='align':
            t=o[1]
            if t[0]=='stem':
                st=g.sel_stem(t[1]); ax=st['axis']; key='2b' if ax==0 else '2a'   # axis 0=X vertical -> 2b
                ob=st['outer']['pts']; ib=st['inner']['pts']
                c=P(rep(ob))+bytes([md])+batch([p for p in ob if p!=rep(ob)],1)+P(rep(ib))+bytes([0xC0+fl])+batch([p for p in ib if p!=rep(ib)],0)
                code[key]+=c; yax=0 if ax==0 else 1   # touched axis: vertical stem constrains X
                touched[ax].update(ob); touched[ax].update(ib)
            elif t[0]=='edge':
                e=g.sel_edge(t[1]); pts=e['pts']; ax=1
                code['2a']+=P(rep(pts))+bytes([md])+batch([p for p in pts if p!=rep(pts)],1)
                touched[1].update(pts)
            elif t[0]=='pt':
                p=g.extreme(t[1],t[2]); ax=1 if t[2] in ('Top','Bottom') else 0
                code['2a' if ax==1 else '2b']+=P(p)+bytes([md]); touched[ax].add(p)
            elif t[0]=='raw':
                p=t[1]
                for ax in (1,0):
                    code['2a' if ax==1 else '2b']+=P(p)+bytes([md]); touched[ax].add(p)
            elif t[0]=='stem_outer':
                st=g.sel_stem(t[1]); ax=st['axis']; pts=st['outer']['pts']
                if not any(x[0]=='constrain' and x[1]==t[1] for x in ops):
                    code['2b' if ax==0 else '2a']+=P(rep(pts))+bytes([md])+batch([p for p in pts if p!=rep(pts)],1)
                touched[ax].update(pts)
        elif k=='constrain':
            _,sname,dim,cvt=o
            st=g.sel_stem(sname); ax=st['axis']; key='2b' if ax==0 else '2a'
            ob=st['outer']['pts']; ib=st['inner']['pts']
            outer_md=md if (sname in aligned_outer) else 0x2E
            c=P(rep(ob))+bytes([outer_md])+batch([p for p in ob if p!=rep(ob)],1)+P(rep(ib))+P(cvt)+bytes([0xE0+(fl if constrain_flags is None else constrain_flags)])+batch([p for p in ib if p!=rep(ib)],0)
            code[key]+=c; touched[ax].update(ob); touched[ax].update(ib)
        elif k=='shift':
            _,tgt,ax,dx=o
            op_axis=op('SVTCA0') if ax==1 else op('SVTCA1')
            if tgt[0]=='edge':
                e=g.sel_edge(tgt[1]); pts=e['pts']
                c=op_axis+P(5)+PC32(dx)+op('WS')       # s_tmp slot 5
                for i in range(0,len(pts),254):
                    ch=pts[i:i+254]; c+=P(len(ch))+op('SLOOP')+b''.join(PC32(p) for p in ch)+P(5)+op('RS')+op('SHPIX')
                code['3']+=c; touched[ax].update(pts)
            else:
                p=g.extreme(tgt[1],tgt[2]); code['3']+=op_axis+PC32(p)+PC32(dx)+op('SHPIX'); touched[ax].add(p)
        elif k=='align_pts':
            # ('align_pts', pts, axis): MDAP[1] rounding anchor + SHP
            # batch (Modify source EdgeRef/PointRef AlignToGrid, direct
            # or via alias; pts resolved by caller)
            _,pts,ax=o; key='2b' if ax==0 else '2a'
            if pts:
                if id(o) not in merged_align_pts:
                    code[key]+=P(rep(pts))+bytes([md])+batch([q for q in pts if q!=rep(pts)],1)
                touched[ax].update(pts)
        elif k=='touch_pts':
            # ('touch_pts', pts, axis): MDAP[0] anchor without rounding
            # (Modify source Touch connection; pts resolved by caller)
            _,pts,ax=o; key='2b' if ax==0 else '2a'
            if pts:
                code[key]+=P(rep(pts))+bytes([0x2E])+batch([q for q in pts if q!=rep(pts)],1)
                touched[ax].update(pts)
        elif k=='interp':
            pend_interp.append(o)
    # phase 5 (single pass, source order; test inputs are DAG-ordered)
    for _,tp,p1,p2,ax in pend_interp:
        key='5a' if ax==1 else '5b'
        code[key]+=PC32(p1)+op('SRP1')+PC32(p2)+op('SRP2')+P(1)+op('SLOOP')+PC32(tp)+bytes([0x39]); touched[ax].add(tp)
    # DoF check
    if not ignore_dof:
        for ci,c in enumerate(g.contours):
            idx=set(range(g.start[ci],g.start[ci]+len(c)))
            for ax in (0,1):
                if not (idx&touched[ax]): raise DoF((ci,'XY'[ax]))
    pro=op('SVTCA0')
    if preserve: pro+=pushw([0x07FF])+op('SCANCTRL')+P(4)+op('SCANTYPE')
    body=pro
    body+=op('SVTCA0')+code['2a']+op('SVTCA1')+code['2b']
    body+=code['3']
    # Phase 3 dynamic compute/shift fragment (spec 5.3 item 3):
    # after Phase 2 static constraints, before Phase 5 IP, so an
    # unconditional Shift of an interpolation reference point is
    # in effect when IP reads it (C10 predicate generation side)
    body+=phase3
    body+=op('SVTCA0')+code['5a']+op('SVTCA1')+code['5b']
    body+=op('IUP0')+op('IUP1')
    return body,touched
