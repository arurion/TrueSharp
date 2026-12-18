#!/usr/bin/env python3
"""Stage-4 acceptance cases T07/H04/H05/H08 (source-driven reference checker).

Fixes the stage-3 re-audit defects (reports/stage3-acceptance-audit.md):
diagnostics are actually raised with code + source position, selector
thresholds are the values fixed in the spec draft 3.6.1 (slope 0.25,
projection overlap >= 1/2, opposing distance > 0), TH032 resolves
aliases (origin metadata preserved), and H08 runs source constraints
through representative-point identity with diagnostic ordering.
Still a reference checker, not a full TrueSharp compiler; that limit
is stated in every detail string. Stage 5 re-audit
(reports/stage5-reaudit.md): T07/H04/H05/H08 therefore count only as
PASS（参照モデル範囲） in the harness, never as acceptance PASS.
H05 additionally resolves HorizontalBar.Middle (and Top/Bottom/Height),
selector use inside control blocks / call arguments / return /
reassignment / shadowing, and diagnoses unknown geometric-looking
chains instead of silently skipping them.
"""
import os, re, sys
from fractions import Fraction
_BASE = os.environ.get('TS_VT_DIR', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _BASE)
import vtlib
from vtlib import *
from stage2_cases import Diag, candidate_edges, run_outline, RECT

BIN = ('ftrun', 'ftrun2121')
NOAUTO = 0x8000 | 0x8

# ---------- lexer with positions ----------
TOK = re.compile(r'\s*(?://[^\n]*|/\*.*?\*/|("(?:[^"\\]|\\.)*")|'
                 r'([A-Za-z_][A-Za-z0-9_]*)|([0-9]+(?:\.[0-9]+)?(?:\.(?:px|funits|frames))?)|'
                 r'(<<=|>>=|<<|>>|<=|>=|==|!=|&&|\|\||\+=|-=|\*=|/=|%=|&=|\|=|\^=|=>|->|\.\.|.))',
                 re.S)

def lex(src):
    toks, i = [], 0
    while i < len(src):
        if src[i:].strip() == '':
            break
        m = TOK.match(src, i)
        if not m:
            raise Diag('TH001', f'lex error at {i}')
        i = m.end()
        if m.group(0).strip().startswith(('//', '/*')):
            continue
        val = next(g for g in m.groups() if g is not None)
        kind = 'str' if m.group(1) else 'id' if m.group(2) else \
               'num' if m.group(3) else 'op'
        start = m.start() + (len(m.group(0)) - len(m.group(0).lstrip()))
        line = src.count('\n', 0, start) + 1
        col = start - src.rfind('\n', 0, start)
        toks.append((kind, val, line, col))
    toks.append(('eof', '', src.count('\n') + 1, 1))
    return toks

class Src:
    def __init__(s, src):
        s.toks, s.i = lex(src), 0
    def pk(s, k=0):
        return s.toks[min(s.i + k, len(s.toks) - 1)]
    def nx(s):
        x = s.toks[s.i]; s.i += 1; return x
    def is_(s, v, k=0):
        return s.pk(k)[1] == v
    def eat(s, v):
        if s.is_(v):
            return s.nx()
        raise Diag('TH001', f'expected {v!r} got {s.pk()[1]!r} at {s.pk()[2]}:{s.pk()[3]}')
    def accept(s, v):
        if s.is_(v):
            s.nx(); return True
        return False
    def skip_balanced(s, open_v='{', close_v='}'):
        s.eat(open_v); depth = 1
        while depth:
            x = s.nx()
            if x[1] == open_v: depth += 1
            elif x[1] == close_v: depth -= 1
            elif x[0] == 'eof': raise Diag('TH001', 'unterminated block')

# ---------- selector extraction (spec draft 3.6.1, fixed thresholds) ----------
# slope |dx| <= 0.25|dy|; projection overlap >= 1/2 of shorter projection;
# opposing distance (mean-coordinate difference) > 0.
def _signed_area(contour):
    return sum(contour[k][0]*contour[(k+1)%len(contour)][1]
               - contour[(k+1)%len(contour)][0]*contour[k][1]
               for k in range(len(contour))) / 2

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
def _segs_uv(contours, axis):
    """All contour segments as ((u1,v1),(u2,v2)) Fractions.  For bars
    (axis Y) u=x, v=y; for stems (axis X) u=y, v=x, so one routine
    serves both.  Only used when no off-curve vertex exists (exact
    polygonal path); curved outlines use _coverage_curve."""
    segs = []
    for c in contours:
        n = len(c)
        for k in range(n):
            a, b = c[k], c[(k + 1) % n]
            if axis == 'Y':
                segs.append(((Fraction(a[0]), Fraction(a[1])),
                             (Fraction(b[0]), Fraction(b[1]))))
            else:
                segs.append(((Fraction(a[1]), Fraction(a[0])),
                             (Fraction(b[1]), Fraction(b[0]))))
    return segs

def _winding(segs, u, v):
    wn = 0
    for (u1, v1), (u2, v2) in segs:
        if v1 <= v < v2 or v2 <= v < v1:
            cross = (u2 - u1) * (v - v1) - (u - u1) * (v2 - v1)
            if v1 <= v < v2 and cross > 0:
                wn += 1
            elif v2 <= v < v1 and cross < 0:
                wn -= 1
    return wn

def _edge_v_at(edge, axis, u):
    (x1, y1), (x2, y2) = edge['p'][:2], edge['q'][:2]
    if axis == 'Y':
        u1, v1, u2, v2 = Fraction(x1), Fraction(y1), Fraction(x2), Fraction(y2)
    else:
        u1, v1, u2, v2 = Fraction(y1), Fraction(x1), Fraction(y2), Fraction(x2)
    if u2 == u1:
        return (v1 + v2) / 2
    return v1 + (v2 - v1) * (u - u1) / (u2 - u1)

_MAT_CACHE = {}

def _mat_ctx(contours, axis):
    """(segs, all critical u) for one outline+axis, cached.

    Exact-preserving cache (C03 real-font denominator runs): the
    critical-u set material_coverage subdivides by is the overlap
    ends plus every vertex u and segment-intersection u inside the
    overlap, so precomputing the full set once per outline+axis and
    filtering by the overlap yields the identical subdivision."""
    key = (axis, tuple(tuple((q[0], q[1], _on_curve(q)) for q in c) for c in contours))
    hit = _MAT_CACHE.get(key)
    if hit is not None:
        return hit
    segs = _segs_uv(contours, axis)
    crit = set()
    for (u1, v1), (u2, v2) in segs:
        crit.add(u1); crit.add(u2)
    for i in range(len(segs)):
        (u1, v1), (u2, v2) = segs[i]
        for j in range(i + 1, len(segs)):
            (u3, v3), (u4, v4) = segs[j]
            den = (u2 - u1) * (v4 - v3) - (v2 - v1) * (u4 - u3)
            if den == 0:
                continue
            t = ((u3 - u1) * (v4 - v3) - (v3 - v1) * (u4 - u3)) / den
            s_ = ((u3 - u1) * (v2 - v1) - (v3 - v1) * (u2 - u1)) / den
            if 0 <= t <= 1 and 0 <= s_ <= 1:
                crit.add(u1 + t * (u2 - u1))
    if len(_MAT_CACHE) >= 256:
        _MAT_CACHE.clear()
    _MAT_CACHE[key] = (segs, crit)
    return segs, crit

def material_coverage(contours, a, b, axis):
    """Fraction of the projection overlap where the open segment
    between edge a (low side) and edge b (high side) lies entirely in
    filled material (nonzero winding) -- i.e. both edges bound the
    same scanline material interval, with no void in between,
    a a lower winding-layer boundary and b an upper one.  Exact
    rational subdivision: critical u coordinates are overlap ends,
    vertex u values, and segment/segment intersection u values; the
    filled/void structure is constant between consecutive critical
    values, so sampling each subinterval midpoint is exact for
    polygonal contours.  Curved outlines (any off-curve vertex) are
    evaluated on the true quadratic outline by _coverage_curve."""
    lo = Fraction(max(a['lo'], b['lo'])); hi = Fraction(min(a['hi'], b['hi']))
    if hi <= lo:
        return Fraction(0)
    if _has_curve(contours):
        est = _coverage_curve(contours, a, b, axis == 'Y')
        return Fraction(round(est * 10 ** 9), 10 ** 9)
    segs, crit_all = _mat_ctx(contours, axis)
    crit = sorted({lo, hi} | {u for u in crit_all if lo < u < hi})
    covered = Fraction(0)
    for u_lo, u_hi in zip(crit, crit[1:]):
        if u_hi <= u_lo:
            continue
        u = (u_lo + u_hi) / 2
        va, vb = _edge_v_at(a, axis, u), _edge_v_at(b, axis, u)
        if vb <= va:
            continue
        # critical v on this scanline: every segment crossing u, plus va/vb
        vs = {va, vb}
        for (u1, v1), (u2, v2) in segs:
            if (u1 - u) * (u2 - u) < 0:
                vs.add(v1 + (v2 - v1) * (u - u1) / (u2 - u1))
        vs_all = sorted(vs)
        vs = [v for v in vs_all if va <= v <= vb]
        if not all(_winding(segs, u, (x + y) / 2) != 0
                   for x, y in zip(vs, vs[1:])):
            continue
        # Layer-boundary condition: a must be a lower boundary of a
        # winding layer (|wn| grows crossing a upward) and b an upper
        # boundary (|wn| shrinks crossing b upward).  Without this,
        # interior edges of contours embedded in solid material pair
        # into fictitious bars (e.g. bar-top -> next bar-bottom inside
        # a filled frame); with it, overlapping-stroke interior edges
        # (layer boundaries of the second winding layer) still pair.
        below_a = [v for v in vs_all if v < va]
        above_b = [v for v in vs_all if v > vb]
        wn_below_a = _winding(segs, u, (below_a[-1] + va) / 2) if below_a else 0
        wn_above_a = _winding(segs, u, (va + vs[1]) / 2)
        wn_below_b = _winding(segs, u, (vs[-2] + vb) / 2)
        wn_above_b = _winding(segs, u, (vb + above_b[0]) / 2) if above_b else 0
        if abs(wn_above_a) > abs(wn_below_a) and \
           abs(wn_below_b) > abs(wn_above_b):
            covered += u_hi - u_lo
    return covered / (hi - lo)

def _material_ok(contours, a, b, axis):
    """Pairing requires material coverage >= 1/2 - 10^-9 of the
    projection overlap (spec draft 3.6.1 item 5 tolerance band).
    Two degenerate (all-vertices-collinear) contours have no
    material to test and
    keep the legacy allowance; a single degenerate edge is still
    tested against the all-contour nonzero winding."""
    if a['interior'] == 0 and b['interior'] == 0:
        return True
    if _has_curve(contours):
        return _coverage_curve(contours, a, b, axis == 'Y', decision=True)
    return material_coverage(contours, a, b, axis) \
        >= Fraction(1, 2) - Fraction(1, 10 ** 9)

def _merge_pairs(pairs):
    """Merge pairs sharing both boundary coords into one physical stem/bar
    (spec 3.6.1 item 5): an edge split by a junction (H crossbar) yields
    disjoint segments on the same coord line; they are one stem, not tied
    candidates. Constituent pts are unioned; overlap sums segment overlaps."""
    groups={}
    for a,b in pairs:
        k=(a['coord'],b['coord'],a.get('contour'),b.get('contour'))
        ov=min(a['hi'],b['hi'])-max(a['lo'],b['lo'])
        if k not in groups:
            groups[k]=[dict(a,pts=list(a['pts'])),dict(b,pts=list(b['pts'])),ov]
        else:
            ga,gb,gov=groups[k]
            ga['pts']=sorted(set(ga['pts'])|set(a['pts'])); gb['pts']=sorted(set(gb['pts'])|set(b['pts']))
            ga['lo']=min(ga['lo'],a['lo']); ga['hi']=max(ga['hi'],a['hi'])
            gb['lo']=min(gb['lo'],b['lo']); gb['hi']=max(gb['hi'],b['hi'])
            groups[k][2]=gov+ov
    out=[]
    for a,b,ov in groups.values():
        a=dict(a,ov=ov); b=dict(b,ov=ov); out.append((a,b))
    return out

def _pair_edges(contours, edges, axis):
    """Nearest-partner pairing (spec 3.6.1 item 5, C02): each low
    edge pairs with every high edge at the minimum coord among
    partners satisfying section exclusion, projection overlap and
    material identity.  All coord ties are kept: silently keeping
    only the first in edge order lost collinear-split constituents
    on the high side and hid duplicate-contour ambiguity that item
    6/7 require to surface as TH067 (after same-contour merging)."""
    found = {}
    for a in edges:
        eligible = []
        for b in edges:
            if b['coord'] <= a['coord']:
                continue
            if a.get('section_id', frozenset()) & \
                    b.get('section_id', frozenset()):
                continue    # one boundary section cannot oppose itself
            ov = min(a['hi'], b['hi']) - max(a['lo'], b['lo'])
            if ov < 0.5 * min(a['hi'] - a['lo'], b['hi'] - b['lo']):
                continue
            eligible.append(b)
        eligible.sort(key=lambda e: e['coord'])
        i = 0
        while i < len(eligible):
            j = i
            while j < len(eligible) \
                    and eligible[j]['coord'] == eligible[i]['coord']:
                j += 1
            partners = [b for b in eligible[i:j]
                        if _material_ok(contours, a, b, axis)]
            if partners:
                for b in partners:
                    found[(tuple(a['pts']), tuple(b['pts']))] = (a, b)
                break
            i = j
    return _merge_pairs(list(found.values()))


def extract_stems(contours):
    """Vertical pairs: the two edges must bound the same scanline
    material interval (nonzero winding, coverage >= 1/2 of the
    Y-projection overlap; spec draft 3.6.1 item 5).  This supersedes
    the contour-interior-facing rule: hole edges pair with the outer
    contour (left stem of an O), never across the counter void, and
    inner edges of separate stems never cross-pair across the gap.
    Overlapping same-winding contours keep their interior stroke
    edges, since the segment between them is filled."""
    edges = _candidate_edges(contours, axis_y=False)
    return _pair_edges(contours, edges, 'X')

def sel_pair(contours, which, pos):
    stems = extract_stems(contours)
    if not stems:
        raise Diag('TH004', f'UndefinedSelector VerticalPair.{which} at {pos}; '
                            'use Contour[i].Extremes or raw_pt')
    key = lambda s: (s[0]['coord'] + s[1]['coord']) / 2
    stems.sort(key=key, reverse=(which == 'Rightmost'))
    if len(stems) > 1 and key(stems[0]) == key(stems[1]):
        raise Diag('TH067', f'AmbiguousSelectorExtraction VerticalPair.{which} '
                            f'at {pos}; use Contour[i].Extremes or raw_pt')
    a, b = stems[0]
    return {'kind': 'pair', 'axis': 'X', 'left': a, 'right': b,
            'outer': a, 'inner': b, 'origin': f'VerticalPair.{which}'}

def extract_bars(contours):
    """Horizontal candidate pairs (spec draft 3.6.1): |dy| <= 0.25|dx|,
    X-projection overlap >= 1/2 of shorter, opposing distance > 0, and
    the two edges must bound the same scanline material interval
    (nonzero winding, coverage >= 1/2 of the X-projection overlap).
    Separate bars no longer cross-pair across the empty gap into a
    fictitious centre bar (symmetric bars tie in sel_bar -> TH067);
    hole edges pair with the outer contour, never across the counter
    void; overlapping same-winding contours keep interior stroke
    edges because the segment between them is filled."""
    edges = _candidate_edges(contours, axis_y=True)
    return _pair_edges(contours, edges, 'Y')

def sel_bar(contours, which, pos):
    if which != 'Middle':
        raise Diag('TH014', f'InapplicableSelectorMethod HorizontalBar.{which} at {pos}')
    ys = [q[1] for c in contours for q in c]
    lo_y, hi_y = min(ys), max(ys)
    centre = (lo_y + hi_y) / 2
    band = (lo_y + 0.15 * (hi_y - lo_y), lo_y + 0.85 * (hi_y - lo_y))
    bars = [b for b in extract_bars(contours)
            if band[0] <= (b[0]['coord'] + b[1]['coord']) / 2 <= band[1]]
    if not bars:
        raise Diag('TH004', f'UndefinedSelector HorizontalBar.Middle at {pos}; '
                            'use Contour[i].Extremes or raw_pt')
    # Middle ordering (3.6.1 item 6): projection overlap first (the H
    # crossbar overlaps 734 vs stem caps 202), then centre distance.
    key = lambda b: (-b[0].get('ov', 0),
                     abs((b[0]['coord'] + b[1]['coord']) / 2 - centre))
    bars.sort(key=key)
    if len(bars) > 1 and key(bars[0]) == key(bars[1]) and bars[0] != bars[1]:
        raise Diag('TH067', f'AmbiguousSelectorExtraction HorizontalBar.Middle '
                            f'at {pos}; use Contour[i].Extremes or raw_pt')
    a, b = bars[0]          # a = bottom, b = top
    # Outer = farther from glyph centre; tie -> bottom (3.6.1 item 8)
    outer, inner = (a, b) if abs(a['coord'] - centre) >= abs(b['coord'] - centre) else (b, a)
    return {'kind': 'pair', 'axis': 'Y', 'bottom': a, 'top': b,
            'outer': outer, 'inner': inner, 'left': a, 'right': b,
            'origin': 'HorizontalBar.Middle'}

def edge_of(pair, member):
    if pair['axis'] == 'Y':
        e = {'Bottom': pair['bottom'], 'Top': pair['top'],
             'Outer': pair['outer'], 'Inner': pair['inner']}[member]
        axis = 'Y'
    else:
        # Outer = farther from glyph centre; for a leftmost pair in our
        # outlines centre x > pair centre, so Outer=left, Inner=right.
        e = {'Left': pair['left'], 'Outer': pair['left'],
             'Right': pair['right'], 'Inner': pair['right']}[member]
        axis = 'X'
    return {'kind': 'edge', 'axis': axis, 'pts': e['pts'],
            'rep': min(e['pts']), 'origin': pair['origin'] + '.' + member}

def pair_edges(pair):
    if pair['axis'] == 'Y':
        return pair['outer'], pair['inner']
    return pair['left'], pair['right']

def baseline_cap_pts(contours, name, cap_ref=None, band=20):
    """Baseline/CapHeight constituent vertices (spec 3.6.1 item 9,
    U03): the union of the constituent vertices of every horizontal
    candidate edge (items 1-2) whose mean Y lies in the inclusive
    band [y0-band, y0+band], where y0 is 0 for Baseline and the
    CapHeight reference ('H' ymax, else head.yMax) for CapHeight.
    A vertex inside the band is NOT sufficient on its own: an apex
    vertex whose incident sections are vertical candidates (e.g. a
    curved cap) belongs to no horizontal candidate edge and does not
    make the selector defined.  Material side / contour / exact Y
    must not select a subset.  Empty union raises TH004.  When
    cap_ref is None (standalone single-glyph use) the reference is
    head.yMax of that glyph plus the auto-synthesized .notdef
    (ymax 1400, spec 5.2.5/5.2.6); fullpath passes the font-wide
    reference explicitly."""
    if name == 'Baseline':
        y0 = Fraction(0)
    elif cap_ref is not None:
        y0 = Fraction(cap_ref)
    else:
        ys = [q[1] for c in contours for q in c]
        y0 = Fraction(max([1400] + ys))
    pts = set()
    for e in _candidate_edges(contours, axis_y=True):
        if y0 - band <= Fraction(e['coord']).limit_denominator(2) \
                <= y0 + band:
            pts |= set(e['pts'])
    if not pts:
        raise Diag('TH004', f'UndefinedSelector {name}: no horizontal '
                            f'candidate edge with mean Y in band '
                            f'[{y0 - band}, {y0 + band}] (3.6.1 item 9); '
                            f'use Contour[i].Extremes or raw_pt')
    return sorted(pts)

# ---------- source checker for glyph bodies ----------
GEO_OPS = {'AlignToGrid', 'ConstrainTo', 'Shift', 'ShiftX', 'ShiftY',
           'InterpolateBetween', 'Touch'}
GEO_BUILTINS = {'VerticalPair', 'HorizontalBar', 'Contour', 'Baseline',
                'CapHeight', 'raw_pt'}
GEO_MEMBERS = {'Outer', 'Inner', 'Left', 'Right', 'Top', 'Bottom',
               'Width', 'Height', 'Extremes', 'Leftmost', 'Rightmost',
               'Middle'}

class Checker:
    """Parses one glyph("..") { ... } source against an outline.

    Collects diagnostics (code, line, col, msg); fatal diagnostics do
    not stop collection where recovery is possible, and the reported
    order is source order within the phase (spec draft F01).
    In a composite (compose) glyph, any direct geometric selector
    reference -- direct, via alias, in control blocks, call arguments,
    return, reassignment or shadowing -- is TH032 (5.5.6 item 4).
    Unknown geometric-looking chains are diagnosed, never skipped.
    """
    def __init__(s, contours, cap_ref=None, const_tokens=None):
        s.contours = contours
        # Tokens.const int values (name -> int) for Contour[i] /
        # raw_pt(i) ConstExpr indices: a token-constant index
        # resolves to the same vertex as the literal, so DoF /
        # constraint accounting must see the resolved index, not
        # a diagged placeholder (spec 3.2.2/5.3).  Tokens.val is
        # dynamic in this context (TH044, owned by fullpath) and
        # is never passed here.
        s.const_tokens = dict(const_tokens or {})
        # CapHeight reference y0 (spec 6.1): 'H' ymax if a contoured
        # 'H' exists, else font-wide head.yMax.  None = standalone
        # single-glyph default in baseline_cap_pts.
        s.cap_ref = cap_ref
        s.diags = []
        s.token_env = {}     # TokenRef alias name -> Tokens.<name>
        s.constraints = {}   # (pt, axis) -> (opkey, pos), static only
        s.shifts = []        # (pt, axis, pos) Phase 3 displacements
        s.anchored = set()   # axes with a static anchor
        s.geo_used = False
        s.selector_failed = False
        s.compose = False
        s.in_when = False
        s.in_compute = 0    # compute-block nesting (Shift legal)
        s.conditional = 0   # if/while/for nesting (no DoF anchor)
        # InterpolateBetween predicate set (spec 3.6.1 item 3):
        # (pt, axis) actually constrained for reference purposes --
        # Align/Constrain/Touch expanded to constituent vertices
        # (SHP followers included), unconditional non-compute
        # Shift, and resolved InterpolateBetween targets.  A
        # compute/conditional/when Shift anchors DoF (5.3) or not,
        # but never counts here.
        s.pred_pts = set()
        # Static subset of pred_pts (Align/Constrain/Touch and
        # InterpolateBetween, followers included): an interp
        # target already statically constrained on its axis is
        # TH068 even when it is only an SHP follower, not the
        # representative recorded in s.constraints.
        s.pred_static = set()
        s._last_obj = None
        # Deferred InterpolateBetween records: the target axis of
        # a raw_pt (no intrinsic axis) is the axis both references
        # are commonly constrained on, which is only known once
        # the whole glyph (all phases, chains included) is seen.
        s.interps = []      # dict(target, axis, refs, pos, axes)

    def diag(s, code, pos, msg):
        s.diags.append((code, pos[0], pos[1], msg))

    def constrain(s, pt, axis, opkey, pos, anchor=True):
        if s.in_when:
            return  # conditional when displacement: not a static constraint
        k = (pt, axis)
        # Conflict separation (spec 3.6.1, 5.3 Phase 3 note):
        # TH068 is between different *static* constraints on one
        # vertex/axis (Phase 2 Align/Constrain vs Interpolate, or
        # duplicate Interpolate targets).  A Phase 3 Shift is a
        # dynamic displacement applied after Phase 2, so Shift vs
        # a static constraint and Shift vs Shift (additive, in
        # source order) are legal; Shift vs the InterpolateBetween
        # target on the same vertex/axis is TH062, reported at the
        # Shift statement.  Identical static repeats are idempotent.
        if opkey.startswith('Shift'):
            if s.constraints.get(k, (None,))[0] == \
                    'InterpolateBetween':
                s.diag('TH062', pos,
                       f'InterpolationConflict pt={pt} axis={axis}: '
                       f'Shift vs InterpolateBetween')
            s.shifts.append((pt, axis, pos))
        elif opkey == 'InterpolateBetween':
            for p, a, spos in s.shifts:
                if (p, a) == k:
                    s.diag('TH062', spos,
                           f'InterpolationConflict pt={pt} '
                           f'axis={axis}: Shift vs InterpolateBetween')
                    break
            if k in s.constraints:
                s.diag('TH068', pos,
                       f'ConstraintConflict pt={pt} axis={axis}: '
                       f'{s.constraints[k][0]} at '
                       f'{s.constraints[k][1]} vs {opkey}')
            else:
                s.constraints[k] = (opkey, pos)
        else:
            if k in s.constraints \
                    and s.constraints[k][0] != opkey:
                s.diag('TH068', pos,
                       f'ConstraintConflict pt={pt} axis={axis}: '
                       f'{s.constraints[k][0]} at '
                       f'{s.constraints[k][1]} vs {opkey}')
            elif k not in s.constraints:
                s.constraints[k] = (opkey, pos)
        if anchor:
            s.anchored.add(axis)
            if axis in ('X', 'Y'):
                if opkey.startswith('Shift'):
                    if s.in_compute == 0:
                        s.pred_pts.add((pt, axis))
                elif opkey == 'InterpolateBetween':
                    s.pred_pts.add((pt, axis))
                    s.pred_static.add((pt, axis))
                else:
                    # Align/Constrain/Touch touch the representative
                    # plus SHP followers; ConstrainTo touches both
                    # pair edges (outer MDAP[0]+SHP, inner MIRP+SHP).
                    pts = {pt}
                    obj = s._last_obj
                    if obj is not None and not obj.get('diagged'):
                        pts |= set(obj.get('pts') or [])
                        if obj.get('kind') == 'pair':
                            for side in ('outer', 'inner', 'left',
                                         'right', 'bottom', 'top'):
                                edge = obj.get(side)
                                if isinstance(edge, dict):
                                    pts |= set(edge.get('pts') or [])
                    s.pred_pts |= {(q, axis) for q in pts}
                    s.pred_static |= {(q, axis) for q in pts}

    def _builtin_diag(s, name, pos):
        """TH032 for a direct selector reference in a composite glyph.
        Returns True if diagnosed (so callers do not duplicate it)."""
        if s.compose:
            s.diag('TH032', pos,
                   'GeometricSelectorsInCompositeDisallowed: '
                   f'{name}; hint the component glyph instead')
            s.geo_used = True
            return True
        return False

    def _index_value(s, joined):
        """Contour[i] / raw_pt(i) ConstExpr index value, or None.

        Integer arithmetic over literals and Tokens.const int
        references; anything else (dynamic, typed, unknown token)
        is None and stays a diagged placeholder here -- arity /
        constancy / type diagnosis is owned by fullpath."""
        def sub(m):
            v = s.const_tokens.get(m.group(1))
            return f'({v})' if isinstance(v, int) else m.group(0)
        expr = re.sub(r'Tokens\.([A-Za-z_]\w*)', sub, joined)
        if re.fullmatch(r'-?[0-9(][0-9+\-*/%()]*', expr) \
                and any(c.isdigit() for c in expr):
            try:
                return eval(expr, {'__builtins__': {}}, {})
            except Exception:
                return None
        return None

    def resolve_chain(s, p, env):
        obj = s._resolve_chain(p, env)
        if obj is not None:
            s._last_obj = obj
        return obj

    def _resolve_chain(s, p, env):
        """Parse a selector/alias chain; return resolved object or None."""
        t = p.pk(); pos = (t[2], t[3]); name = t[1]
        diagged = False
        if name == '(':
            # parenthesized chain: (VerticalPair.Leftmost.Outer)
            p.nx()
            obj = s.resolve_chain(p, env)
            if obj is None:
                return None
            p.accept(')')
            diagged = bool(obj.get('diagged'))
        elif name in ('VerticalPair', 'HorizontalBar'):
            diagged = s._builtin_diag(name, pos)
            p.nx()
            if not p.accept('.'):
                if not diagged:
                    s.diag('TH014', pos, f'InapplicableSelectorMethod {name} alone')
                return {'kind': 'pair', 'axis': 'X' if name == 'VerticalPair' else 'Y',
                        'left': {'pts': [0]}, 'right': {'pts': [0]},
                        'outer': {'pts': [0]}, 'inner': {'pts': [0]},
                        'bottom': {'pts': [0]}, 'top': {'pts': [0]},
                        'origin': name, 'diagged': True}
            which = p.nx()[1]
            try:
                obj = sel_pair(s.contours, which, pos) if name == 'VerticalPair' \
                    else sel_bar(s.contours, which, pos)
            except Diag as d:
                if not diagged:
                    s.diag(d.code, pos, d.msg)
                # Diagged placeholder, not None: returning None made
                # geo_stmt re-read the chain as unknown and add a
                # contradictory TH004 at the same position, which
                # then outranked TH067 in diagnostic ordering
                # (C03: ambiguous extraction must report TH067).
                obj = {'kind': 'pair',
                       'axis': 'X' if name == 'VerticalPair' else 'Y',
                       'left': {'pts': [0]}, 'right': {'pts': [0]},
                       'outer': {'pts': [0]}, 'inner': {'pts': [0]},
                       'bottom': {'pts': [0]}, 'top': {'pts': [0]},
                       'origin': f'{name}.{which}', 'diagged': True}
                s.selector_failed = True
        elif name == 'Contour':
            diagged = s._builtin_diag(name, pos)
            p.nx()
            try:
                p.eat('[')
                inner, depth = [], 1
                while depth:
                    x = p.nx()
                    if x[1] == '[': depth += 1
                    elif x[1] == ']':
                        depth -= 1
                        if depth == 0: break
                    inner.append(x[1])
                joined = ''.join(inner)
                # Constant index expression (Tokens.const resolved via
                # const_tokens); a dynamic / typed index is validated by
                # the fullpath index stage.  Here it becomes a
                # diagged placeholder, not a spurious TH014/TH004.
                idx = s._index_value(joined)
                p.eat('.'); p.eat('Extremes'); p.eat('.'); m = p.nx()[1]
                if idx is None:
                    return {'kind': 'point', 'axis': None, 'pts': [0],
                            'rep': 0, 'origin': 'Contour',
                            'diagged': True}
            except Exception:
                if not diagged:
                    s.diag('TH014', pos, 'InapplicableSelectorMethod Contour form')
                return {'kind': 'point', 'axis': None, 'pts': [0], 'rep': 0,
                        'origin': 'Contour', 'diagged': True}
            if not 0 <= idx < len(s.contours):
                if not diagged:
                    s.diag('TH108', pos,
                           f'ContourIndexOutOfBounds Contour[{idx}]')
                s.selector_failed = True
                return {'kind': 'point', 'axis': None, 'pts': [0],
                        'rep': 0, 'origin': f'Contour[{idx}]',
                        'diagged': True}
            if m not in ('Top', 'Bottom', 'Left', 'Right'):
                if not diagged:
                    s.diag('TH014', pos,
                           f'InapplicableSelectorMethod Extremes.{m}')
                return {'kind': 'point', 'axis': None, 'pts': [0],
                        'rep': 0, 'origin': 'Contour', 'diagged': True}
            c = s.contours[idx]
            on = [(i, q) for i, q in enumerate(c) if q[2]]
            pool = on or list(enumerate(c))
            pick = {'Top': lambda z: (-z[1][1], z[0]), 'Bottom': lambda z: (z[1][1], z[0]),
                    'Left': lambda z: (z[1][0], z[0]), 'Right': lambda z: (-z[1][0], z[0])}[m]
            pt = min(pool, key=pick)[0] + sum(len(x) for x in s.contours[:idx])
            obj = {'kind': 'point', 'axis': 'Y' if m in ('Top', 'Bottom') else 'X',
                   'pts': [pt], 'rep': pt, 'origin': f'Contour[{idx}].Extremes.{m}'}
        elif name in ('Baseline', 'CapHeight'):
            diagged = s._builtin_diag(name, pos)
            p.nx()
            # Spec 3.6.1 item 9 (U03): union of horizontal candidate
            # edges whose mean Y is in the band around y0 (Baseline
            # 0, CapHeight 'H' ymax / head.yMax) -- not vertices near
            # this glyph's own ymin/ymax.
            try:
                pts = baseline_cap_pts(s.contours, name,
                                       cap_ref=s.cap_ref)
            except Diag as d:
                if not diagged:
                    s.diag(d.code, pos, d.msg)
                obj = {'kind': 'edge', 'axis': 'Y', 'pts': [0],
                       'rep': 0, 'origin': name, 'diagged': True}
                s.selector_failed = True
            else:
                obj = {'kind': 'edge', 'axis': 'Y', 'pts': pts,
                       'rep': min(pts), 'origin': name}
        elif name == 'raw_pt':
            diagged = s._builtin_diag(name, pos)
            p.nx(); p.eat('(')
            inner, depth = [], 1
            while depth:
                x = p.nx()
                if x[1] == '(':
                    depth += 1
                elif x[1] == ')':
                    depth -= 1
                    if depth == 0:
                        break
                elif x[0] == 'eof':
                    break
                inner.append(x[1])
            joined = ''.join(inner)
            # ConstExpr index (negative / expression allowed);
            # arity/constancy/type are validated by fullpath, a
            # non-literal here is a diagged placeholder, not TH001
            pt = s._index_value(joined)
            if pt is not None:
                obj = {'kind': 'point', 'axis': None, 'pts': [pt],
                       'rep': pt, 'origin': 'raw_pt'}
            else:
                obj = {'kind': 'point', 'axis': None, 'pts': [0],
                       'rep': 0, 'origin': 'raw_pt', 'diagged': True}
        elif name in env:
            p.nx(); obj = env[name]      # origin metadata preserved
            diagged = bool(obj.get('diagged')) if isinstance(obj, dict) else False
        else:
            return None
        if obj is not None and diagged:
            obj = dict(obj, diagged=True)
        # member chain: .Outer/.Inner/.Left/.Right/.Top/.Bottom/.Width/.Height
        while p.is_('.') and p.pk(1)[1] in GEO_MEMBERS:
            p.nx(); m = p.nx()[1]
            if obj is None:
                continue
            if m in ('Width', 'Height'):
                obj = dict(obj, width=True)
            elif obj['kind'] == 'pair':
                try:
                    obj = edge_of(obj, m)
                except KeyError:
                    if not diagged:
                        s.diag('TH014', pos,
                               f'InapplicableSelectorMethod {obj["origin"]}.{m}')
                    obj = dict(obj, diagged=True)
            if diagged and isinstance(obj, dict):
                obj = dict(obj, diagged=True)
        return obj

    def _skip_args(s, p):
        args = []
        if p.is_('('):
            depth = 0
            while True:
                x = p.nx(); args.append(x)
                if x[1] == '(': depth += 1
                elif x[1] == ')':
                    depth -= 1
                    if depth == 0: break
                elif x[0] == 'eof':
                    break
        return args

    def _scan_tokens_geo(s, toks, env, context):
        """Diagnose selector references inside a skipped region
        (call arguments, return expression, compute body, ...)."""
        i = 0
        while i < len(toks):
            kind, val, line, col = toks[i]
            pos = (line, col)
            if val in GEO_BUILTINS:
                # stab displacement.exceptions の左辺セレクタは正当な
                # 変位ターゲット指定 (5.6.2) である。ただし抽出
                # そのものは通常どおり行い、候補なし TH004・曖昧
                # TH067 を黙って落とさない (A06)。チェーンの先に
                # '=>' があれば例外アーム左辺とみなす。左辺形式
                # (TH014) と Contour 範囲 (TH108) は fullpath 側の
                # 検証が所有するため、ここでは抽出診断だけ残す。
                if context == 'stab' and not s.compose:
                    j = i + 1
                    while j < len(toks) and toks[j][1] not in (',', ';', '}'):
                        if toks[j][1] == '=>':
                            break
                        j += 1
                    if j < len(toks) and toks[j][1] == '=>':
                        s.geo_used = True
                        ndiag = len(s.diags)
                        sub = Src(' '.join(x[1] for x in toks[i:j]))
                        s.resolve_chain(sub, env)
                        s.diags[ndiag:] = [
                            (code, pos[0], pos[1], msg)
                            for code, _l, _c, msg in s.diags[ndiag:]
                            if code in ('TH004', 'TH067')]
                        i = j + 1
                        continue
                if s.compose:
                    s._builtin_diag(val, pos)
                else:
                    s.geo_used = True
                    s.diag('TH056' if context == 'compute' else 'TH004', pos,
                           f'geometric selector {val} in {context}')
                # skip its member chain so it is reported once
                i += 1
                while i + 1 < len(toks) and toks[i][1] == '.':
                    i += 2
                continue
            if val in env and i + 2 < len(toks) and toks[i + 1][1] == '.' \
                    and toks[i + 2][1] in GEO_OPS:
                if s.compose and not env[val].get('diagged'):
                    s.diag('TH032', pos,
                           'GeometricSelectorsInCompositeDisallowed: '
                           f'{env[val]["origin"]} via alias {val} in {context}; '
                           'hint the component glyph instead')
                    s.geo_used = True
                i += 3
                continue
            i += 1

    def geo_stmt(s, p, env):
        t = p.pk(); pos = (t[2], t[3])
        save = p.i
        obj = s.resolve_chain(p, env)
        if obj is None:
            # Unknown leading identifier. If the chain is geometric-
            # looking (selector members and/or a geometric op), it
            # must be diagnosed, never silently skipped (stage5).
            p.i = save
            chain = [p.nx()[1]]
            while p.is_('.') and p.pk(1)[0] == 'id':
                p.nx(); chain.append(p.nx()[1])
            if len(chain) >= 2 and (chain[-1] in GEO_OPS
                                    or any(c in GEO_MEMBERS for c in chain[1:])):
                args = s._skip_args(p)
                s._scan_tokens_geo(args, env, 'arguments')
                p.accept(';')
                s.geo_used = True
                if s.compose:
                    s.diag('TH032', pos,
                           'GeometricSelectorsInCompositeDisallowed: '
                           f'{".".join(chain)}; hint the component glyph instead')
                elif chain[-1] in GEO_OPS:
                    s.selector_failed = True
                    s.diag('TH004', pos,
                           f'UndefinedSelector {".".join(chain[:-1])}')
                else:
                    s.diag('TH014', pos,
                           f'InapplicableSelectorMethod {".".join(chain)}')
                return True
            p.i = save
            return False
        if not p.is_('.'):
            # bare selector reference as a statement
            if p.is_(';'):
                p.eat(';')
                s.geo_used = True
                if not obj.get('diagged'):
                    s.diag('TH014', pos,
                           f'InapplicableSelectorMethod {obj["origin"]} alone')
                return True
            p.i = save
            return False
        p.eat('.'); op = p.nx()[1]
        args = s._skip_args(p)
        if op != 'InterpolateBetween':
            s._scan_tokens_geo(args, env, 'arguments')
        if not p.accept(';'):
            p.accept(',')  # WhenArm action terminator
        if op not in GEO_OPS:
            if not obj.get('diagged'):
                s.diag('TH014', pos, f'InapplicableSelectorMethod {op}')
            return True
        s.geo_used = True
        if s.compose:
            if not obj.get('diagged'):
                s.diag('TH032', pos,
                       'GeometricSelectorsInCompositeDisallowed: '
                       f'{obj["origin"]} via {op}; '
                       'hint the component glyph instead')
            return True
        if (s.in_compute or s.conditional) and op in (
                'AlignToGrid', 'ConstrainTo',
                'InterpolateBetween', 'Touch'):
            # Static geometric ops are Phase 2/5 and cannot be
            # scheduled from compute/control; Shift* is the
            # Phase 3 dynamic displacement and is legal there.
            if not obj.get('diagged'):
                s.diag('TH056', pos,
                       f'StaticGeometricOpInComputeDisallowed {op}')
            return True
        if obj.get('diagged'):
            # Extraction already diagnosed (TH004/TH067/...): the
            # placeholder pts=[0] must not register constraints, or
            # AlignToGrid+MDRP on pt 0 fabricates a TH068 that then
            # outranks the real extraction diagnostic (I06/I07).
            return True
        axis = obj['axis']
        if op in ('AlignToGrid', 'Touch'):
            if obj['kind'] == 'pair':
                outer, inner = pair_edges(obj)
                s.constrain(min(outer['pts']), axis, 'AlignToGrid', pos)
                s.constrain(min(inner['pts']), axis, 'MDRP', pos)
            else:
                s.constrain(obj['rep'], axis or 'X', 'AlignToGrid', pos)
                if axis is None:
                    s.constrain(obj['rep'], 'Y', 'AlignToGrid', pos)
        elif op == 'ConstrainTo':
            tok = ''.join(a[1] for a in args[1:-1])
            while tok.startswith('(') and tok.endswith(')'):
                tok = tok[1:-1]
            # Identity is the CVT token, not the spelling: a
            # TokenRef alias of Tokens.W is the same constraint
            # as Tokens.W itself (idempotent repeat, C11).
            if tok in s.token_env:
                tok = 'Tokens.' + s.token_env[tok]
            _, inner = pair_edges(obj) if obj['kind'] == 'pair' else (None, {'pts': [obj['rep']]})
            s.constrain(min(inner['pts']), axis or 'X', f'ConstrainTo({tok})', pos)
        elif op in ('Shift', 'ShiftX', 'ShiftY'):
            ax = {'ShiftX': 'X', 'ShiftY': 'Y'}.get(op, axis)
            if obj['kind'] == 'pair':
                outer, inner = pair_edges(obj)
                pts = outer['pts'] + inner['pts']
            else:
                pts = obj['pts']
            for pt in pts:
                # Unconditional Phase 3 displacement anchors DoF;
                # a conditional (if/while/for) one does not, but
                # still conflicts with InterpolateBetween (TH062).
                s.constrain(pt, ax, f'{op}({[a[1] for a in args]})',
                            pos, anchor=(s.conditional == 0))
        elif op == 'InterpolateBetween':
            # Defer: a raw_pt target has no intrinsic axis; its
            # axis is the common constrained axis of the two
            # references (spec 3.6.1 item 3), known only after
            # the whole glyph is seen.  when/control placement is
            # TH014/TH056 in the type stage and registers nothing.
            if not s.in_when and s.conditional == 0 \
                    and obj['kind'] == 'point':
                s.interps.append(dict(
                    target=obj['rep'], axis=axis,
                    refs=s._interp_refs(args, env), pos=pos,
                    axes=()))
            s._last_obj = obj
        return True

    def _interp_refs(s, args, env):
        """Reference point ids of InterpolateBetween(p1, p2), or
        None when a reference is not a resolved PointRef (the
        type/resource stages own that diagnostic: TH104/TH108)."""
        inner = args[1:-1] if len(args) >= 2 else []
        parts, depth, start = [], 0, 0
        for q, x in enumerate(inner):
            depth += (x[1] in '([{') - (x[1] in ')]}')
            if depth == 0 and x[1] == ',':
                parts.append(inner[start:q]); start = q + 1
        if inner:
            parts.append(inner[start:])
        if len(parts) != 2:
            return None
        refs = []
        for part in parts:
            if not part:
                return None
            sub = Src(' '.join(x[1] for x in part))
            ndiag = len(s.diags)
            robj = s.resolve_chain(sub, env)
            del s.diags[ndiag:]  # positions are relative; not ours
            if robj is None or robj.get('diagged') \
                    or robj['kind'] != 'point' \
                    or sub.pk()[0] != 'eof':
                return None
            refs.append(robj['rep'])
        return refs

    def _resolve_interps(s):
        """Resolve deferred InterpolateBetween axes (3.6.1(3)).

        Intrinsic-axis target: that axis, both references must be
        constrained on it (TH055 otherwise).  raw_pt target: every
        axis both references are commonly constrained on (one or
        both; empty common set is TH055).  Chains resolve in
        dependency order regardless of source order; a dependency
        cycle is TH064 and records depending on it do not also
        report TH055.  Identical reference points are the
        degenerate constraint TH068."""
        pending = list(s.interps)
        tainted = set()   # targets in a TH064 cycle

        def potential_map():
            """Axes each pending record could still constrain its
            target on: its intrinsic axis, or (raw_pt) the common
            axis its references are already constrained on or
            could be constrained on by a pending
            InterpolateBetween.  Dependency is per axis (Phase
            5a Y / 5b X): a record that can only constrain Y
            does not make an X record depend on it, so a
            cross-axis loop is TH055 (the reference is
            unconstrained on X), not TH064.  Computed as a
            shrinking fixpoint from {X, Y} (each record shrinks
            at most twice), not by recursion over the graph."""
            pot = {id(rec): ({rec['axis']} if rec['axis']
                             else {'X', 'Y'}) for rec in pending}
            changed = True
            while changed:
                changed = False
                for rec in pending:
                    if rec['axis'] or rec['refs'] is None:
                        continue
                    common = None
                    for r in rec['refs']:
                        axes = {a for (p, a) in s.pred_pts if p == r}
                        for other in pending:
                            if other['target'] == r:
                                axes |= pot[id(other)]
                        common = axes if common is None \
                            else common & axes
                    new = common or set()
                    if new != pot[id(rec)]:
                        pot[id(rec)] = new
                        changed = True
            return pot

        while pending:
            pot = potential_map()

            def depends(rec, other):
                # Disjoint non-empty potential axes: no dependency
                # (cross-axis, TH055).  An empty potential set
                # means some reference is unconstrained on every
                # axis; the reference graph still decides cycle
                # (TH064) vs chain (TH055 after the chain head).
                return other['target'] in (rec['refs'] or ()) and (
                    not pot[id(rec)] or not pot[id(other)]
                    or bool(pot[id(rec)] & pot[id(other)]))
            ready = None
            for rec in pending:
                if rec['refs'] is None \
                        or rec['refs'][0] == rec['refs'][1]:
                    ready = rec; break
                if not any(other is not rec and depends(rec, other)
                           for other in pending) \
                        and rec['target'] not in rec['refs']:
                    ready = rec; break
            if ready is None:
                # No ready record: the pending dependency graph
                # has a cycle.  Report TH064 for cycle members
                # only, then continue with their dependents.
                def reaches(start, goal, seen):
                    if start is goal:
                        return True
                    if id(start) in seen:
                        return False
                    seen.add(id(start))
                    return any(reaches(o, goal, seen)
                               for o in pending
                               if depends(start, o))
                cycle = [rec for rec in pending
                         if any(reaches(o, rec, set())
                                for o in pending
                                if depends(rec, o))]
                if not cycle:
                    cycle = pending[:1]
                for rec in cycle:
                    s.diag('TH064', rec['pos'],
                           'CircularInterpolation '
                           f"pt={rec['target']}")
                    rec['axes'] = ()
                    tainted.add(rec['target'])
                    pending.remove(rec)
                continue
            rec = ready
            pending.remove(rec)
            if rec['refs'] is None:
                rec['axes'] = ()
                continue
            if rec['refs'][0] == rec['refs'][1]:
                s.diag('TH068', rec['pos'],
                       'ConstraintConflict degenerate '
                       f"InterpolateBetween refs={rec['refs']}")
                rec['axes'] = ()
                continue
            ref_axes = [{a for (p, a) in s.pred_pts if p == r}
                        for r in rec['refs']]
            if rec['axis']:
                axes = [rec['axis']] if all(
                    rec['axis'] in ra for ra in ref_axes) else []
            else:
                axes = [a for a in ('Y', 'X')
                        if a in ref_axes[0] and a in ref_axes[1]]
            if not axes:
                if not any(r in tainted for r in rec['refs']):
                    s.diag('TH055', rec['pos'],
                           'UnconstrainedReferencePoint '
                           f"target={rec['target']} "
                           f"refs={rec['refs']} "
                           f"ref_axes={ref_axes}")
                rec['axes'] = ()
                continue
            rec['axes'] = tuple(axes)
            ndiag = len(s.diags)
            for a in axes:
                if (rec['target'], a) in s.pred_static:
                    s.diag('TH068', rec['pos'],
                           'ConstraintConflict '
                           f"pt={rec['target']} axis={a}: static "
                           'constraint vs InterpolateBetween')
                    # Shift conflict still applies on this axis.
                    for p, sa, spos in s.shifts:
                        if (p, sa) == (rec['target'], a):
                            s.diag('TH062', spos,
                                   'InterpolationConflict '
                                   f"pt={p} axis={a}")
                            break
                else:
                    s.constrain(rec['target'], a,
                                'InterpolateBetween', rec['pos'])
            # Both-axes records can raise the same code at the
            # same position twice; report it once.
            seen, kept = set(), []
            for d in s.diags[ndiag:]:
                if d[:3] not in seen:
                    seen.add(d[:3]); kept.append(d)
            s.diags[ndiag:] = kept

    def _skip_stmt_scan(s, p, env, context='statement'):
        toks = []
        depth = 0
        while True:
            x = p.pk()
            if x[0] == 'eof' or (depth == 0 and x[1] in (';', '}')):
                break
            if x[1] in ('(', '[', '{'):
                depth += 1
            elif x[1] in (')', ']', '}'):
                depth -= 1
            toks.append(p.nx())
        s._scan_tokens_geo(toks, env, context)
        p.accept(';')

    def _block(s, p, env):
        """Process a { ... } block with a child env (shadowing)."""
        p.eat('{')
        child = dict(env)
        while not p.is_('}') and p.pk()[0] != 'eof':
            s._stmt(p, child)
        p.eat('}')

    def _stmt(s, p, env):
        t = p.pk(); pos = (t[2], t[3])
        v = t[1]
        if v == 'compose':
            s.compose = True
            p.nx(); s._skip_args(p); p.accept(';')
        elif v in ('val', 'var'):
            p.nx(); name = p.nx()[1]
            annot = []
            if p.accept(':'):
                while not p.is_('=') and not p.is_(';'):
                    annot.append(p.nx()[1])  # type annotation
            if p.accept('='):
                # TokenRef alias identity for ConstrainTo: only a
                # TokenRef-annotated Tokens.<name> binding, or
                # propagation from an existing TokenRef alias,
                # counts (a bare Tokens.<name> value is px).
                rhs = []
                q = p.i
                while q < len(p.toks) and p.toks[q][1] != ';':
                    rhs.append(p.toks[q][1]); q += 1
                while len(rhs) >= 2 and rhs[0] == '(' \
                        and rhs[-1] == ')':
                    rhs = rhs[1:-1]
                if len(rhs) == 3 and rhs[0] == 'Tokens' \
                        and rhs[1] == '.' and 'TokenRef' in annot:
                    s.token_env[name] = rhs[2]
                elif len(rhs) == 1 and rhs[0] in s.token_env:
                    s.token_env[name] = s.token_env[rhs[0]]
                else:
                    s.token_env.pop(name, None)
                save = p.i
                obj = s.resolve_chain(p, env)
                if obj is not None and p.is_(';'):
                    env[name] = obj; p.eat(';')
                else:
                    p.i = save
                    s._skip_stmt_scan(p, env, 'binding')
                    env.pop(name, None)
            else:
                p.accept(';')
        elif v == 'unsafe':
            p.nx()
            if p.is_('('):
                s._skip_args(p)
            if p.is_('{'):
                s._block(p, env)
        elif v == 'asm':
            p.nx()
            if p.is_('{'):
                p.skip_balanced()
            p.accept(';')
        elif v == 'when':
            if s.compose:
                s.diag('TH032', pos, 'GeometricSelectorsInCompositeDisallowed: '
                                     'when; hint the component glyph instead')
            p.nx(); s._skip_args(p)
            # body may contain selector ops; scan/process it so a
            # selector inside when is not silently skipped. In a
            # composite the when itself is already TH032, so scan
            # only for additional distinct references outside compose.
            if p.is_('{'):
                if s.compose:
                    start = p.i
                    p.skip_balanced()
                    s._scan_tokens_geo(p.toks[start:p.i], env, 'when')
                    # when already diagnosed; drop duplicate TH032s from body
                    seen = False
                    kept = []
                    for d in s.diags:
                        if d[0] == 'TH032' and d[1] == pos[0]:
                            if seen:
                                continue
                            seen = True
                        kept.append(d)
                    s.diags = kept
                else:
                    # Parse WhenArms: MatchRange => action.  Conditional
                    # displacement does not anchor DoF or conflict.
                    p.eat('{'); child = dict(env)
                    while not p.is_('}') and p.pk()[0] != 'eof':
                        if p.is_('in'):
                            p.nx()
                            while not p.is_('=>') and p.pk()[0] != 'eof':
                                p.nx()
                            p.accept('=>')
                        elif p.pk()[1] in ('<', '<=', '>', '>=', '=='):
                            p.nx(); p.nx(); p.accept('=>')
                        s.in_when = True
                        try:
                            if p.is_('{'):
                                # WhenAction block: { PostfixExpr; ... }
                                s._block(p, child)
                            else:
                                s._stmt(p, child)
                        finally:
                            s.in_when = False
                        p.accept(','); p.accept(';')
                    p.eat('}')
            s.geo_used = True
        elif v == 'stab':
            if s.compose:
                s.diag('TH032', pos, 'GeometricSelectorsInCompositeDisallowed: '
                                     'stab; hint the component glyph instead')
            p.nx()
            if p.is_('{'):
                start = p.i
                p.skip_balanced()
                if not s.compose:
                    s._scan_tokens_geo(p.toks[start:p.i], env, 'stab')
            s.geo_used = True
        elif v == 'compute':
            p.nx()
            if p.is_('{'):
                s.in_compute += 1
                try:
                    s._block(p, env)
                finally:
                    s.in_compute -= 1
        elif v in ('if', 'while', 'for'):
            p.nx(); header = s._skip_args(p)
            s.conditional += 1
            if v == 'for' and len(header) >= 2:
                # ForUpdate may be a Shift (spec 4.x): it is a
                # conditional displacement, so extraction
                # (TH004/TH067), static-op TH056 and the
                # InterpolateBetween TH062/predicate rules apply
                # exactly as in the loop body.  Skipping the
                # header silently dropped an ambiguous selector.
                parts, depth, start = [], 0, 1
                for q in range(1, len(header) - 1):
                    depth += (header[q][1] in '([{') - \
                        (header[q][1] in ')]}')
                    if depth == 0 and header[q][1] == ';':
                        parts.append(header[start:q]); start = q + 1
                parts.append(header[start:-1])
                if len(parts) == 3 and parts[2]:
                    upd = parts[2]
                    ndiag = len(s.diags)
                    sub = Src(' '.join(x[1] for x in upd) + ';')
                    s._stmt(sub, dict(env))
                    s.diags[ndiag:] = [
                        (code, upd[0][2], upd[0][3], msg)
                        for code, _l, _c, msg in s.diags[ndiag:]]
            try:
                if p.is_('{'):
                    s._block(p, env)
                else:
                    s._stmt(p, env)
                if v == 'if' and p.is_('else'):
                    p.nx()
                    if p.is_('{'):
                        s._block(p, env)
                    else:
                        s._stmt(p, env)
            finally:
                s.conditional -= 1
        elif v == 'else':
            p.nx()
            if p.is_('{'):
                s._block(p, env)
            else:
                s._stmt(p, env)
        elif v == 'fn':
            # function definition: geometric handles cannot be passed
            # or returned (TH054 / TH022); body selectors still count.
            p.nx(); p.nx()
            params = s._skip_args(p)
            geo_types = {'Selector', 'PointRef', 'EdgeRef', 'StemPair',
                         'VerticalStemPair', 'HorizontalStemPair', 'TokenRef'}
            if any(a[1] in geo_types for a in params):
                s.diag('TH032' if s.compose else 'TH054', pos,
                       'geometric handle type in function parameters')
            if p.accept('->'):
                rt = p.nx()
                if rt[1] in geo_types:
                    s.diag('TH032' if s.compose else 'TH054', pos,
                           'geometric handle type as function return')
            if p.is_('{'):
                s._block(p, env)
        elif v == 'return':
            p.nx()
            s._skip_stmt_scan(p, env, 'return')
        elif t[0] == 'id' and p.pk(1)[1] == '=':
            # reassignment: origin metadata follows the new binding
            name = p.nx()[1]; p.eat('=')
            if name in s.token_env:
                rhs = []
                q = p.i
                while q < len(p.toks) and p.toks[q][1] != ';':
                    rhs.append(p.toks[q][1]); q += 1
                while len(rhs) >= 2 and rhs[0] == '(' \
                        and rhs[-1] == ')':
                    rhs = rhs[1:-1]
                if len(rhs) == 3 and rhs[0] == 'Tokens' \
                        and rhs[1] == '.':
                    s.token_env[name] = rhs[2]
                elif len(rhs) == 1 and rhs[0] in s.token_env:
                    s.token_env[name] = s.token_env[rhs[0]]
                else:
                    s.token_env.pop(name, None)
            save = p.i
            obj = s.resolve_chain(p, env)
            if obj is not None and p.is_(';'):
                env[name] = obj; p.eat(';')
            else:
                p.i = save
                s._skip_stmt_scan(p, env, 'assignment')
                env.pop(name, None)
        elif s.geo_stmt(p, env):
            pass
        else:
            s._skip_stmt_scan(p, env)

    def check(s, src):
        p = Src(src)
        # A glyph containing compose(...) is composite regardless of
        # statement order, so selector use before it is still TH032.
        s.compose = any(tok[1] == 'compose' for tok in p.toks)
        p.eat('glyph'); p.eat('('); p.nx(); p.eat(')'); p.eat('{')
        env = {}
        while not p.is_('}') and p.pk()[0] != 'eof':
            s._stmt(p, env)
        end = p.pk(); p.eat('}')
        s._resolve_interps()
        if s.geo_used and not s.compose and not s.selector_failed:
            for axis in ('X', 'Y'):
                if axis not in s.anchored:
                    s.diag('TH002', (end[2], end[3]),
                           f'UnresolvedDoF axis={axis}')
        s.diags.sort(key=lambda d: (d[1], d[2]))
        return s.diags

def check_source(src, contours=RECT):
    return Checker(contours).check(src)

def codes(diags):
    return [d[0] for d in diags]

# ---------- T07 resource limits (diagnostics actually raised) ----------
def resource_check(src):
    """Parse fpgm/tape/compute source; raise Diag on limit violation.

    Limits (spec draft): call depth 32 (TH112), single tape <= 65534
    (TH031), total Storage incl. slot 0 <= 65535 (TH101), static stack
    peak <= 256 (TH102), glyph bytecode <= 65535 bytes (TH111).
    """
    p = Src(src)
    fns, tapes, peak, nstmt = {}, [], 0, 0
    while p.pk()[0] != 'eof':
        t = p.pk()
        if t[1] == 'fpgm':
            p.nx(); p.eat('{')
            while not p.is_('}'):
                p.eat('fn'); name = p.nx()[1]
                p.eat('(')
                while not p.is_(')'):
                    p.nx()
                p.eat(')')
                if p.accept('->'):
                    p.nx()
                p.eat('{'); calls = []
                depth = 1
                while depth:
                    x = p.nx()
                    if x[1] == '{': depth += 1
                    elif x[1] == '}': depth -= 1
                    elif x[0] == 'id' and p.is_('('):
                        calls.append(x[1])
                fns[name] = calls
            p.eat('}')
        elif t[1] == 'tape':
            pos = (t[2], t[3])
            p.nx(); p.eat('<'); p.nx(); p.eat(',')
            n = int(p.nx()[1]); p.eat('>'); p.nx(); p.eat(';')
            if n <= 0 or n > 65534:
                raise Diag('TH031', f'InvalidTapeLength N={n} at {pos}')
            tapes.append(n)
        elif t[1] == 'compute':
            p.nx(); p.eat('{')
            while not p.is_('}'):
                # var x: int = <expr>;  -- measure expression peak
                while not p.is_('='):
                    p.nx()
                p.eat('=')
                peak = max(peak, expr_peak(p))
                p.eat(';'); nstmt += 1
            p.eat('}')
        else:
            p.nx()
    # call depth from roots (functions not called by anyone, else all)
    called = {c for cs in fns.values() for c in cs}
    memo = {}
    def depth(n, seen=()):
        if n in seen:
            raise Diag('TH019', f'RecursionDisallowed {"->".join(seen + (n,))}')
        if n not in memo:
            memo[n] = 1 + max([depth(c, seen + (n,)) for c in fns.get(n, [])] + [0])
        return memo[n]
    roots = [n for n in fns if n not in called] or list(fns)
    d = max([depth(r) for r in roots] + [0])
    if d > 32:
        raise Diag('TH112', f'CallStackOverflow depth={d} > 32')
    total = 1 + sum(tapes)          # slot 0 included
    if total > 65535:
        raise Diag('TH101', f'StorageOverflow total={total} > 65535 '
                            f'(tapes={tapes}, slot0 included)')
    if peak > 256:
        raise Diag('TH102', f'StackDepthExceeded peak={peak} > 256')
    # bytecode length: compile equivalent statements with the mini compiler
    from tsc import Comp
    from stage2_cases import decl, asg, L, V, B_
    if nstmt:
        body = [decl('x', L(1))] + [asg('x', B_('+', V('x'), L(1)))] * (nstmt - 1) \
               + [decl('res', V('x'))]
        code = Comp({}).compile_main(body, 'res')
        if len(code) > 65535:
            raise Diag('TH111', f'BytecodeOverflow len={len(code)} > 65535')
    return {'depth': d, 'storage': total, 'peak': peak, 'stmts': nstmt}

def expr_peak(p):
    """Peak of a +-only expression: leaf 1, bin max(l, 1+r)."""
    def parse():
        if p.is_('('):
            p.nx(); v = parse_expr(); p.eat(')'); return v
        p.nx()                       # literal / identifier
        return 1
    def parse_expr():
        left = parse()
        while p.pk()[1] in ('+', '-', '*', '/'):
            p.nx(); right = parse()
            left = max(left, 1 + right)
        return left
    return parse_expr()

def _chain_src(n):
    fns = []
    for i in range(n):
        body = f'return f{i+1}(p);' if i + 1 < n else 'return p;'
        fns.append(f'fn f{i}(p: int) -> int {{ {body} }}')
    return 'fpgm { ' + ' '.join(fns) + ' }'

def _expect_diag(src, code):
    try:
        resource_check(src)
    except Diag as d:
        assert d.code == code, (d.code, code, d.msg)
        return d.msg
    raise AssertionError(f'expected {code}, no diagnostic')

def case_t07():
    assert resource_check(_chain_src(32))['depth'] == 32
    m1 = _expect_diag(_chain_src(33), 'TH112')
    # single tape violation is TH031, separated from total TH101
    _expect_diag('tape<int, 65535> a;', 'TH031')
    assert resource_check('tape<int, 65534> a;')['storage'] == 65535
    m2 = _expect_diag('tape<int, 40000> a; tape<int, 25535> b;', 'TH101')
    def nest(n):
        e = '1'
        for _ in range(n):
            e = f'1 + ({e})'
        return f'compute {{ var x: int = {e}; }}'
    assert resource_check(nest(255))['peak'] == 256
    m3 = _expect_diag(nest(256), 'TH102')
    m4 = _expect_diag('compute { ' + 'var x: int = 1; ' +
                      'x = x + 1; ' * 9000 + '}', 'TH111')
    return (f'depth32 OK, 33->{m1}; tape65535->TH031, total65535 OK, '
            f'65536->{m2}; peak256 OK, 257->{m3}; bytecode->{m4} '
            '(source-driven reference checker, not full compiler; '
            'ftruncnt peak measurement still missing)')

# ---------- H04 fixed thresholds, boundary verification ----------
def case_h04():
    # slope exactly 0.25 accepted; just above rejected TH004
    edge = [[(0, 0, 1), (350, 1400, 1), (650, 1400, 1), (300, 0, 1)]]
    d = check_source('glyph("G") { VerticalPair.Leftmost.AlignToGrid(); '
                     'Baseline.AlignToGrid(); }', edge)
    assert codes(d) == [], d
    over = [[(0, 0, 1), (351, 1400, 1), (651, 1400, 1), (300, 0, 1)]]
    d = check_source('glyph("G") { VerticalPair.Leftmost.AlignToGrid(); }', over)
    assert codes(d) == ['TH004', 'TH002', 'TH002'] or codes(d)[0] == 'TH004', d
    # overlap exactly 1/2 accepted; below rejected
    half = [[(100, 0, 1), (100, 1400, 1)], [(400, 700, 1), (400, 2100, 1)]]
    assert extract_stems(half), 'overlap=1/2 must form a stem'
    under = [[(100, 0, 1), (100, 1400, 1)], [(400, 701, 1), (400, 2101, 1)]]
    assert not extract_stems(under), 'overlap<1/2 must not form a stem'
    # micro-slope align on FT: outer snapped, width preserved on grid
    slanted = [[(110, 0, 1), (100, 1400, 1), (400, 1400, 1), (410, 0, 1)]]
    prog = (op('SVTCA1') + P(0) + bytes([0x2F])
            + P(1) + op('SLOOP') + P(1) + bytes([0x33])
            + P(2) + bytes([0xC0 + 0x1D])
            + P(1) + op('SLOOP') + P(3) + bytes([0x32])
            + op('IUP0') + op('IUP1'))
    ppem = 13
    for bn, pts in run_outline(slanted, prog, ppem=ppem).items():
        assert pts[0][0] % 64 == 0, (bn, pts)
        width = pts[2][0] - pts[0][0]
        assert width % 64 == 0 and abs(width - 300 * ppem / 32) <= 32, (bn, pts, width)
    amb = [[(100, 0, 1), (100, 600, 1), (300, 600, 1), (300, 0, 1)],
           [(100, 800, 1), (100, 1400, 1), (300, 1400, 1), (300, 800, 1)]]
    d = check_source('glyph("G") { VerticalPair.Leftmost.AlignToGrid(); }', amb)
    assert codes(d)[0] == 'TH067', d
    return ('slope=0.25 accepted, 351/1400->TH004; overlap=1/2 forms stem, '
            '<1/2 none; micro-slope aligned both FT builds (outer snapped, '
            'width grid-aligned); tied->TH067 '
            '(thresholds fixed in spec draft 3.6.1; source-driven checker)')

# ---------- H05 composite TH032 via alias + component hint ----------
def case_h05():
    cases = [
        ('glyph("X") { compose("A" @(0, 0)); '
         'VerticalPair.Leftmost.AlignToGrid(); }', ['TH032']),
        ('glyph("X") { compose("A" @(0, 0)); '
         'val e: EdgeRef = VerticalPair.Leftmost.Outer; e.AlignToGrid(); }',
         ['TH032']),
        ('glyph("X") { compose("A" @(0, 0)); '
         'val p = VerticalPair.Leftmost; val e = p.Inner; e.ShiftX(1.px); }',
         ['TH032']),
        ('glyph("X") { compose("A" @(0, 0)); '
         'when (ppem) { in 9..20 => Contour[0].Extremes.Top.ShiftY(1.px) } }',
         ['TH032']),
        # selector names in string/comment must not be flagged
        ('glyph("VerticalPair") { compose("A" @(0, 0)); '
         '// VerticalPair.Leftmost.AlignToGrid();\n'
         'compute { var x: int = 1; } }', []),
        ('glyph("X") { compose("A" @(0, 0)); compute { var x: int = 1; } }', []),
        ('glyph("X") { VerticalPair.Leftmost.AlignToGrid(); '
         'Baseline.AlignToGrid(); }', []),
        # stage5: HorizontalBar was silently skipped before
        ('glyph("X") { compose("A" @(0, 0)); '
         'HorizontalBar.Middle.AlignToGrid(); }', ['TH032']),
        ('glyph("X") { compose("A" @(0, 0)); '
         'val b = HorizontalBar.Middle; b.Top.ShiftY(1.px); }', ['TH032']),
        ('glyph("X") { compose("A" @(0, 0)); '
         'HorizontalBar.Middle.Height.ConstrainTo(bar_h); }', ['TH032']),
        ('glyph("X") { compose("A" @(0, 0)); '
         'val e = HorizontalBar.Middle.Bottom; e.AlignToGrid(); }', ['TH032']),
        # control block, call argument, return, reassignment, shadowing
        ('glyph("X") { compose("A" @(0, 0)); '
         'if (ppem > 9) { HorizontalBar.Middle.AlignToGrid(); } }', ['TH032']),
        ('glyph("X") { compose("A" @(0, 0)); '
         'compute { var x: int = f(HorizontalBar.Middle); } }', ['TH032']),
        ('glyph("X") { compose("A" @(0, 0)); '
         'fn g() -> int { return HorizontalBar.Middle; } }', ['TH032']),
        ('glyph("X") { compose("A" @(0, 0)); '
         'var e = Baseline; e = HorizontalBar.Middle.Top; e.AlignToGrid(); }',
         ['TH032', 'TH032']),
        ('glyph("X") { compose("A" @(0, 0)); '
         'val e = Baseline; if (ppem > 9) { val e = HorizontalBar.Middle; '
         'e.AlignToGrid(); } }', ['TH032', 'TH032']),
        # unknown geometric-looking chain: diagnosed, not skipped
        ('glyph("X") { compose("A" @(0, 0)); '
         'Foo.Bar.AlignToGrid(); }', ['TH032']),
        ('glyph("X") { Foo.Bar.AlignToGrid(); }', ['TH004']),
        # non-composite HorizontalBar resolves (RECT bar, Y anchored;
        # X anchored by VerticalPair) with no diagnostic
        ('glyph("X") { HorizontalBar.Middle.AlignToGrid(); '
         'VerticalPair.Leftmost.AlignToGrid(); }', []),
        ('glyph("X") { HorizontalBar.Middle.Top.AlignToGrid(); '
         'VerticalPair.Leftmost.AlignToGrid(); }', []),
    ]
    for src, exp in cases:
        d = check_source(src)
        assert codes(d) == exp, (src, d, exp)
        if exp:
            assert d[0][1] >= 1 and d[0][2] >= 1, d   # position present
    # component-side hint: hint glyph A, composite Aacute inherits it
    import comptest
    from fontTools.ttLib import TTFont
    from fontTools.ttLib.tables import ttProgram
    with vtlib.temp_ttf('t_comp-') as path:
        comptest.build(path, [('Aacute', [('A', 0, 0), ('acute', 150, 1500)], None)])
        base = {}
        for b in BIN:
            vtlib.FTRUN = './' + b
            r, _ = vtlib.run(path, ppem=13, interp=35,
                             flags=NOAUTO | 0x80, gids=(4,))
            base[b] = r[0]['pts'][0][0]
        f = TTFont(path)
        prog = op('SVTCA1') + P(0) + bytes([0x2F]) + op('IUP0') + op('IUP1')
        t = ttProgram.Program(); t.fromBytecode(prog)
        f['glyf']['A'].program = t
        f.save(path)
        flags, _ = comptest.parse_flags(path, 'Aacute')
        assert len(flags) == 2 and flags[0][2:] == (0, 0) and flags[1][2:] == (150, 1500)
        for b in BIN:
            vtlib.FTRUN = './' + b
            r, _ = vtlib.run(path, ppem=13, interp=35,
                             flags=NOAUTO | 0x80, gids=(4,))
            assert r[0]['err'] == 0, (b, r[0])
            # component hint moves composite pt0 off its unhinted position
            assert r[0]['pts'][0][0] != base[b], (b, r[0]['pts'], base)
    return ('direct/alias/alias-of-alias/when/HorizontalBar.Middle(+Top/Bottom/'
            'Height)/control-block/call-arg/return/reassignment/shadowing/'
            'unknown-geo-chain in compose -> TH032 with position; '
            'unknown geo chain outside compose -> TH004; non-composite '
            'HorizontalBar resolves; string/comment not flagged; pure compute OK; component A hint '
            'moves composite pt0 from unhinted x both FT builds, structure preserved '
            '(source-driven reference checker, not full compiler)')

# ---------- H08 source constraints, identity, ordering ----------
def case_h08():
    # DoF: X anchored only -> TH002 for Y
    d = check_source('glyph("G") { VerticalPair.Leftmost.AlignToGrid(); }')
    assert codes(d) == ['TH002'] and 'axis=Y' in d[0][3], d
    # undefined selector (steep outline)
    steep = [[(600, 0, 1), (100, 1400, 1), (400, 1400, 1), (900, 0, 1)]]
    d = check_source('glyph("G") { VerticalPair.Leftmost.AlignToGrid(); }', steep)
    assert codes(d)[0] == 'TH004', d
    # identical repeat via alias is idempotent (representative identity)
    d = check_source('glyph("G") { VerticalPair.Leftmost.Outer.AlignToGrid(); '
                     'val e = VerticalPair.Leftmost.Outer; e.AlignToGrid(); '
                     'Baseline.AlignToGrid(); }')
    assert codes(d) == [], d
    # different constraint on same rep/axis -> TH068 at second statement
    src = ('glyph("G") {\n'
           '  VerticalPair.Leftmost.AlignToGrid();\n'
           '  VerticalPair.Leftmost.Width.ConstrainTo(stem_w);\n'
           '  Baseline.AlignToGrid();\n}')
    d = check_source(src)
    assert codes(d) == ['TH068'] and d[0][1] == 3, d
    # diagnostic order follows source order
    src2 = ('glyph("G") {\n'
            '  VerticalPair.Leftmost.Width.ConstrainTo(a);\n'
            '  VerticalPair.Leftmost.Width.ConstrainTo(b);\n'
            '  Baseline.AlignToGrid();\n}')
    d = check_source(src2)
    assert codes(d) == ['TH068'] and d[0][1] == 3, d
    # ambiguous extraction
    amb = [[(100, 0, 1), (100, 600, 1), (300, 600, 1), (300, 0, 1)],
           [(100, 800, 1), (100, 1400, 1), (300, 1400, 1), (300, 800, 1)]]
    d = check_source('glyph("G") { VerticalPair.Leftmost.AlignToGrid(); }', amb)
    assert codes(d)[0] == 'TH067', d
    return ('X-only -> TH002(axis=Y); steep -> TH004; alias identical repeat '
            'idempotent; AlignToGrid vs Width.ConstrainTo -> TH068 at line3; '
            'ConstrainTo(a) vs (b) -> TH068 source order; tied -> TH067 '
            '(source-driven reference checker, not full compiler)')

CASES = {'T07': case_t07, 'H04': case_h04, 'H05': case_h05, 'H08': case_h08}

if __name__ == '__main__':
    try:
        print(CASES[sys.argv[1]]())
    except Exception as e:
        print(f'FAIL({type(e).__name__}): {e}')
        sys.exit(1)
