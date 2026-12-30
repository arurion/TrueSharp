#!/usr/bin/env python3
"""Single selector-extraction API for TrueSharp 7.1.0-rc1 (K04).

This module is the ONLY implementation of spec 3.6.1 selector
extraction: candidate edges, scanline material identity, pair
formation/merging, Leftmost/Rightmost/Middle selection,
Baseline/CapHeight union, Contour[i].Extremes and the Modify
direct-API true-curve extremum (curve_extreme, spec 3.6.1 item 12;
not a language selector and not Extremes).  The verification
route (stage4_cases / fullpath), the Standalone generation route
(geo.Glyph / compile_geo) and the Modify generation route all call
this API; route modules only translate exceptions / op forms.
Verified constituent vertices are passed through to generation as
resolved ops, never re-extracted by selector name (Modify source
route, K04-2).

Exceptions carry the diagnostic code: UndefinedSelector=TH004,
AmbiguousSelector=TH067, InapplicableSelector=TH014.

Performance (round5, real glyphs): the certified curve path
dominates real-font extraction; result-invariant prunes only
(degree<=2 rational-root / negative-discriminant fast path in
_isolate_roots reproducing the Sturm crit list exactly, secant
range prune in _edge_crits, scanline u-range prune in
_crossings_exact).  Measured in reports/round5-real-glyph-perf.md
via kit/patched/bench_real_glyphs.py; no cap, no timeout.

Performance (round6, real glyphs): structural, result-invariant
only (reports/round6-k04.md; equivalence in test_k04_round6.py).
Critical values are partitioned into sorted unique point crits
(bisected to the pair overlap; point crits carry no refine state)
and interval crits (out-of-overlap interval crits record a refine
"debt" instead of refining, applied on next use, so the shared
refine state evolution is identical to refining every crit on
every check).  The curve context is built once per _pair_edges
call and threaded through, pieces are indexed by u-range for
scanline crossings, quadratic irrational roots are isolated from
their exact algebraic forms reproducing the Sturm crit list, Sturm
signs are evaluated in integers, and _form_sign compares in
integers.  No semantic/threshold change, no cap, no timeout.

Performance (round7, real glyphs): result-invariant sharing
across the many material checks of one glyph (reports/
round7-k04.md; equivalence in test_k04_round7.py).  Sample
scanlines repeat across checks (86-97% of samples on profiled
glyphs revisit a u already sampled on that axis), so the sorted
crossing levels, winding numbers between levels and zero-winding
prefix counts are cached per (curve context, u), boundary values
per (edge pieces, secant, u), and the material predicate is
evaluated from those in O(1) exact level comparisons instead of
recomputing crossings and scanning every level per sample.
_edge_crits scans pieces through a float superset prefilter
(exact prune still decides), candidate-edge eligibility uses
coord bisection, and sections are shared between axes.  No
semantic/threshold change, no cap, no timeout.

Performance (K04-2): exact-preserving caches (candidate edges,
material context, extracted pairs), bbox pruning of segment/piece
intersection enumeration, a scanline sweep instead of per-subinterval
winding recomputation, and widest-interval-first early exit for the
material *decision* (the >=1/2-10^-9 verdict; the full coverage
value API still evaluates every subinterval).  No vertex/candidate
cap and no timeout diagnostic: spec 3.6.1 item 11.

Performance (round10): _edge_crits prunes secant/branch-switch
generation for pieces whose u-range is disjoint from the edge
projection [lo, hi]; those pieces contribute only crits outside
[lo, hi], which never enter a pair overlap, so coverage values,
margin verdicts and extracted pairs are identical (the crit list
loses only out-of-range crits).  See reports/round10-k04.md.

Safety cap (compiler178, F4; diagnostic code decided in
compiler179): selector extraction carries a deterministic work
budget (WORK_LIMIT units per public extraction call,
VERTEX_LIMIT vertices; see _WorkBudget below), reported as
TH075 ExtractionWorkLimitExceeded.  This supersedes the
"no cap" notes above for pathological outlines only: below the
cap every result is identical, and explicit specification
(extreme / curve_extreme) stays uncapped.  It is a runaway
guard, not a performance guarantee, and it is per extraction
call only: there is deliberately no whole-font / whole-compile
aggregate cap (compiler179 decision, reports/compiler179-b.md),
so total time for many glyphs is the sum over glyphs and is
not guaranteed.  Calibration and measured headroom are in
reports/compiler178-d.md; the normative text is spec 3.6.1
item 11.

Round 2 (K04 residual): coord/lo/hi/ov are exact Fractions (curve
projection extrema included), so ordering/tie/overlap decisions
never depend on float rounding.  Candidate identity (spec 3.6.1
item 1) is (contour, constituents, coord, lo, hi, section_id,
branch pieces as a sorted tuple); traversal direction and the
material-side sign are not identity attributes.  Consecutive
duplicate vertices (same contour, same coordinates, cyclically)
form one duplicate group: an edge containing one member contains
the whole group, so aligning the edge cannot tear the coincident
vertices apart.  Non-consecutive coincident vertices and duplicate
contours are distinct physical vertices and are never merged by
coordinate alone.
"""
import os, sys
from bisect import bisect_left, bisect_right
from fractions import Fraction
from math import gcd, isqrt, sqrt
_BASE = os.environ.get('TS_VT_DIR', os.path.dirname(os.path.abspath(__file__)))
if _BASE not in sys.path:
    sys.path.insert(0, _BASE)


class ExtractionError(Exception):
    code = None
    def __init__(self, msg=''):
        super().__init__(msg)
        self.msg = msg


class UndefinedSelector(ExtractionError):
    code = 'TH004'


class AmbiguousSelector(ExtractionError):
    code = 'TH067'


class InapplicableSelector(ExtractionError):
    code = 'TH014'


class MalformedOutline(ExtractionError):
    # compiler8 (K04): 輪郭入力の形式不正。仕様3.6.1の入力座標は
    # 整数であり、float/Fraction/文字列座標や点形式の崩れは
    # 生の TypeError や float 丸めによる黙った結果変化ではなく
    # TH070 (輪郭入力スキーマ違反) で止める。
    code = 'TH070'


class ExtractionWorkLimit(ExtractionError):
    # compiler178 (F4) safety cap; code decided in compiler179:
    # dedicated TH075 ExtractionWorkLimitExceeded.  The
    # provisional TH070 (UnsupportedFontProfile: unsupported
    # font format / outline schema violation) was rejected
    # because a supported font with a complex glyph is not an
    # unsupported profile, its hint steers to changing the font
    # format, and widening TH070 would break the formal 7.1.0
    # condition that existing code meanings do not change
    # (docs/formal-completion-decisions.md).  TH075 was unused
    # and is the next number after TH074 in the TH001-TH099
    # fatal range; beta still allows this change, the formal
    # version freezes code-ID meanings.  See
    # reports/compiler179-b.md.
    code = 'TH075'


# --- compiler178 (F4): deterministic work budget ---------------------
# Safety cap against pathological outlines (self-intersecting /
# huge vertex counts) making selector extraction run unboundedly
# long.  This is NOT a performance guarantee and does not change
# any extraction result below the cap: charges are deterministic
# work units counted at coarse loop heads (pair examinations,
# critical-value slice sizes, material checks, resultant pairs),
# never wall-clock time, so the same outline trips at the same
# point on every machine.  Cache hits charge the same formula as
# the build they skip (where the cost is stored / derivable), so
# acceptance does not depend on cache warmth, except that a whole
# cached extraction (extract_stems/extract_bars hit) charges 0:
# it only exists if the identical extraction already succeeded
# under the cap.  Explicit specification paths (extreme /
# curve_extreme, i.e. Contour[i].Extremes and raw_pt) are O(V)
# and deliberately uncapped, so the diagnostic can always steer
# to them.  Calibration and measured headroom over real fonts:
# reports/compiler178-d.md.  Spec 3.6.1 item 11 now states this
# cap normatively (compiler179, per amendment clause 3 of
# docs/formal-completion-criteria.md): the limit values, the
# per-public-call scope, determinism and the TH075 diagnostic
# are normative; the exact charge weights below are the shipped
# implementation's, and a compatible release must not change
# them so as to newly reject previously accepted input.  There
# is no aggregate whole-font cap: each public call gets its own
# budget, so batch/total time is unbounded by this guard (it
# only bounds one extraction call).
WORK_LIMIT = 80000000
VERTEX_LIMIT = 16384


class _WorkBudget:
    __slots__ = ('limit', 'used', 'label', 'seen')

    def __init__(self, limit, label):
        self.limit = limit
        self.used = 0
        self.label = label
        # Cache keys already charged in this scope: a repeated
        # cache hit inside one extraction is not repeated work,
        # while a hit warm from an earlier extraction charges
        # the build cost once, like a cold build.
        self.seen = set()

    def charge(self, n, what):
        if n <= 0:
            return
        self.used += n
        if self.used > self.limit:
            raise ExtractionWorkLimit(
                'ExtractionWorkLimitExceeded: selector extraction '
                f'work budget {self.limit} exceeded in {what} '
                f'({self.label}); the outline is too complex for '
                'selector extraction; use Contour[i].Extremes or '
                'raw_pt explicit specification, or simplify / '
                'split the glyph')


_WORK_STACK = []


def _charge(n, what='extraction'):
    if _WORK_STACK:
        _WORK_STACK[-1].charge(n, what)


def _charge_once(key, n, what):
    if _WORK_STACK and key not in _WORK_STACK[-1].seen:
        _WORK_STACK[-1].seen.add(key)
        _WORK_STACK[-1].charge(n, what)


def _mark_charged(key):
    if _WORK_STACK:
        _WORK_STACK[-1].seen.add(key)


class _work_scope:
    """Arm the work budget for one public extraction call.

    Nested public calls share the outermost budget (no reset), so
    splitting one extraction into nested calls cannot evade it.
    Internal calls with no scope armed charge nothing."""

    def __init__(self, contours, label):
        self.contours = contours
        self.label = label
        self.armed = False

    def __enter__(self):
        vertices = sum(len(c) for c in self.contours)
        if vertices > VERTEX_LIMIT:
            raise ExtractionWorkLimit(
                'ExtractionWorkLimitExceeded: selector extraction '
                f'vertex count {vertices} exceeds safety limit '
                f'{VERTEX_LIMIT} ({self.label}); use '
                'Contour[i].Extremes or raw_pt explicit '
                'specification, or simplify / split the glyph')
        if not _WORK_STACK:
            _WORK_STACK.append(_WorkBudget(
                WORK_LIMIT, f'{self.label}, {vertices} vertices'))
            self.armed = True
        return self

    def __exit__(self, *exc):
        if self.armed:
            _WORK_STACK.pop()
        return False


def _validate_contours(contours):
    """公開抽出APIの輪郭入力形式を検証する (compiler8、K04)。

    contours は輪郭の列、各輪郭は点の列、各点は (x, y[, on]) で
    x/y は bool でない整数、on は 0/1/bool とする。整数でない
    座標は曲線片の float 表現で丸められ厳密判定の前提を壊す
    ため受理しない。形式が正しい入力の抽出結果は不変。"""
    if not isinstance(contours, (list, tuple)):
        raise MalformedOutline(
            f'MalformedOutline contours {contours!r} is not a '
            'list of contours')
    for ci, contour in enumerate(contours):
        if not isinstance(contour, (list, tuple)):
            raise MalformedOutline(
                f'MalformedOutline contour {ci} {contour!r} is '
                'not a list of points')
        for pi, q in enumerate(contour):
            if not isinstance(q, (list, tuple)) \
                    or len(q) not in (2, 3):
                raise MalformedOutline(
                    f'MalformedOutline point {ci}[{pi}] {q!r} '
                    'is not (x, y[, on_curve])')
            for coord in q[:2]:
                if not isinstance(coord, int) \
                        or isinstance(coord, bool):
                    raise MalformedOutline(
                        f'MalformedOutline point {ci}[{pi}] '
                        f'coordinate {coord!r} is not an integer')
            if len(q) == 3 and q[2] not in (0, 1, True, False):
                raise MalformedOutline(
                    f'MalformedOutline point {ci}[{pi}] on-curve '
                    f'flag {q[2]!r} is not 0/1')
    return contours


def _norm(contours):
    return tuple(tuple((q[0], q[1], _on_curve(q)) for q in c)
                 for c in contours)


def _on_curve(q):
    return q[2] if len(q) > 2 else 1


def _duplicate_groups(contours):
    """Map global vertex index -> frozenset of its consecutive
    duplicate group (same contour, identical coordinates, cyclic
    adjacency; on/off flag ignored).  Only groups of size > 1 that
    do not cover the whole contour are returned."""
    out = {}
    base = 0
    for c in contours:
        n = len(c)
        if n > 1:
            # runs of equal coordinates in cyclic order
            start = 0
            # rotate so the scan does not split a wrap-around run
            for k in range(n):
                if (c[k][0], c[k][1]) != (c[(k + 1) % n][0],
                                          c[(k + 1) % n][1]):
                    start = (k + 1) % n
                    break
            else:
                start = None      # whole contour coincident
            if start is not None:
                order = [(start + i) % n for i in range(n)]
                run = [order[0]]
                for k in order[1:] + [None]:
                    if k is not None and (c[k][0], c[k][1]) == \
                            (c[run[0]][0], c[run[0]][1]):
                        run.append(k)
                    else:
                        if len(run) > 1:
                            grp = frozenset(base + k for k in run)
                            for k in run:
                                out[base + k] = grp
                        run = [k] if k is not None else []
        base += n
    return out


def _dup_closure(pts, groups):
    if not groups:
        return sorted(set(pts))
    out = set(pts)
    for pt in list(out):
        grp = groups.get(pt)
        if grp:
            out |= grp
    return sorted(out)

_SECTIONS_CACHE = {}


def _sections(contours):
    """[(dict)] sections with pieces [(P0,P1,P2) Fraction xy triples],
    pts (global original indices), start/end xy, chord_keys, contour,
    off_count.  Straight sections have one piece, control = midpoint.
    Cached by outline (round7): candidate edges and curve contexts
    for both axes share one build.  Callers treat sections as
    read-only."""
    key = _norm(contours)
    _charge_once(('sections', key),
                 4 * sum(len(c) for c in contours), 'sections')
    hit = _SECTIONS_CACHE.get(key)
    if hit is not None:
        return hit
    out = _sections_uncached(contours)
    if len(_SECTIONS_CACHE) >= 256:
        _SECTIONS_CACHE.clear()
    _SECTIONS_CACHE[key] = out
    return out


def _sections_uncached(contours):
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

def _candidate_edges_uncached(contours, axis_y):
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
    dup_groups = _duplicate_groups(contours)
    def add(edge):
        # Constituents are duplicate-closed and coord/lo/hi exact
        # before identity is taken (spec 3.6.1 item 1, round 2).
        edge['pts'] = _dup_closure(edge['pts'], dup_groups)
        edge['coord'] = Fraction(edge['coord'])
        edge['lo'] = Fraction(edge['lo'])
        edge['hi'] = Fraction(edge['hi'])
        edge['identity'] = (edge['contour'], tuple(edge['pts']),
                            edge['coord'], edge['lo'], edge['hi'],
                            edge['section_id'],
                            tuple(sorted(edge['curve_pieces'])))
        if edge['identity'] not in seen:
            seen.add(edge['identity']); edges.append(edge)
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
                 coord=(sec['start'][vi] + sec['end'][vi]) / 2,
                 lo=min(us), hi=max(us),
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
            coord=Fraction(p[vi] + q[vi], 2),
            lo=Fraction(min(p[ui], q[ui])),
            hi=Fraction(max(p[ui], q[ui])),
            contour=ci,
            interior=interior(ci, q[0] - p[0], q[1] - p[1]),
            p=p, q=q, curve_pieces=tuple(pieces),
            section_id=frozenset(sections))))
    for _order, edge in sorted(chord_edges, key=lambda x: x[0]):
        add(edge)
    return edges

_CAND_CACHE = {}

def _copy_edge(e):
    return dict(e, pts=list(e['pts']))

def _candidate_edges(contours, axis_y):
    """Cached candidate edges (exact-preserving; copies returned so
    callers may annotate axis/ink without polluting the cache)."""
    key = (axis_y, _norm(contours))
    _charge_once(('candidate', key),
                 8 * sum(len(c) for c in contours),
                 'candidate edges')
    hit = _CAND_CACHE.get(key)
    if hit is None:
        hit = _candidate_edges_uncached(contours, axis_y)
        if len(_CAND_CACHE) >= 256:
            _CAND_CACHE.clear()
        _CAND_CACHE[key] = hit
    return [_copy_edge(e) for e in hit]

def _has_curve(contours):
    return any(not _on_curve(q) for c in contours for q in c)

# ---------- certified curve coverage (K04 round3) ----------
# Spec 3.6.1 item 5 finite exact procedure: the scanline
# classification P(u) is constant between critical u values
# (piece endpoints/extrema, piece-piece intersections, secant
# intersections, boundary branch switches, secant crossing).
# Critical values are algebraic (resultant roots, degree <= 4)
# and are held as refinable isolating intervals obtained by
# exact Sturm bisection over Fraction coefficients.  Each gap
# between critical clusters is classified exactly at a rational
# sample u: crossing ordinates are P + Q*sqrt(D) forms compared
# exactly, never by float.  Covered measure is therefore a
# certified interval [lower, upper] whose width is the total
# critical-cluster width; refinement shrinks it until the
# decision (threshold 1/2-10^-9, undetermined band +-10^-10)
# is certified.  The only non-certified residue is a coverage
# value within the final refinement width (overlap/2^140) of a
# band edge, reported as undetermined (None) rather than
# guessed; see reports/round3-k04.md.

def _poly_trim(p):
    p = list(p)
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    return p


def _poly_add(a, b, sign=1):
    n = max(len(a), len(b))
    return _poly_trim([(a[i] if i < len(a) else Fraction(0))
                       + sign * (b[i] if i < len(b) else Fraction(0))
                       for i in range(n)])


def _poly_mul(a, b):
    if a == [Fraction(0)] or b == [Fraction(0)]:
        return [Fraction(0)]
    out = [Fraction(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                out[i + j] += x * y
    return _poly_trim(out)


def _poly_scale(a, s):
    return _poly_trim([x * s for x in a])


def _poly_divmod(a, b):
    a = _poly_trim(a[:])
    b = _poly_trim(b)
    q = [Fraction(0)] * max(1, len(a) - len(b) + 1)
    while len(a) >= len(b) and a != [Fraction(0)]:
        k = len(a) - len(b)
        f = a[-1] / b[-1]
        q[k] = f
        for i in range(len(b)):
            a[k + i] -= f * b[i]
        a = _poly_trim(a)
    return _poly_trim(q), a


def _poly_gcd(a, b):
    a, b = _poly_trim(a), _poly_trim(b)
    while b != [Fraction(0)]:
        _, r = _poly_divmod(a, b)
        a, b = b, r
    return a


def _poly_deriv(a):
    if len(a) <= 1:
        return [Fraction(0)]
    return _poly_trim([a[i] * i for i in range(1, len(a))])


def _poly_sign_at(a, x):
    v = Fraction(0)
    for c in reversed(a):
        v = v * x + c
    return (v > 0) - (v < 0)


def _sturm_seq(p):
    """Sturm sequence of the squarefree part of p."""
    p = _poly_trim(p)
    if len(p) <= 1:
        return [p]
    g = _poly_gcd(p, _poly_deriv(p))
    if len(g) > 1:
        p, _ = _poly_divmod(p, g)
    seq = [p, _poly_deriv(p)]
    while True:
        _, r = _poly_divmod(seq[-2], seq[-1])
        r = _poly_scale(r, Fraction(-1))
        if r == [Fraction(0)]:
            break
        seq.append(r)
        if len(r) == 1:
            break
    return seq


def _root_count(seq, a, b):
    """Distinct roots in (a, b] by Sturm sign variations."""
    def variations(x):
        signs = []
        for p in seq:
            s = _poly_sign_at(p, x)
            if s:
                signs.append(s)
        return sum(1 for i in range(len(signs) - 1)
                   if signs[i] != signs[i + 1])
    return variations(a) - variations(b)


def _int_poly_coeffs(p):
    """Integer coefficients positively proportional to Fraction
    poly p (signs at every x identical), content divided out."""
    den = 1
    for c in p:
        den = den * c.denominator // gcd(den, c.denominator)
    coeffs = [c.numerator * (den // c.denominator) for c in p]
    g = 0
    for c in coeffs:
        g = gcd(g, c)
    if g > 1:
        coeffs = [c // g for c in coeffs]
    return coeffs


def _int_poly_sign_at(coeffs, x):
    """Sign of the integer-coeff poly at rational x, in integers:
    with x = m/d (d > 0) the sign is that of
    sum_i c_i m^i d^(n-i).  Identical to _poly_sign_at on any
    positively proportional Fraction poly (round6)."""
    m, d = x.numerator, x.denominator
    acc = coeffs[-1]
    dpow = d
    for i in range(len(coeffs) - 2, -1, -1):
        acc = acc * m + coeffs[i] * dpow
        dpow *= d
    return (acc > 0) - (acc < 0)


def _poly_prem_int(a, b):
    """Integer pseudo-remainder: lc(b)^(deg a-deg b+1) times the
    rational remainder of a by b (deg a >= deg b >= 1)."""
    r = list(a)
    db = len(b) - 1
    lc = b[-1]
    for k in range(len(a) - len(b), -1, -1):
        coeff = r[db + k] if db + k < len(r) else 0
        r = [lc * x for x in r]
        if coeff:
            for j in range(len(b)):
                r[j + k] -= coeff * b[j]
        while len(r) > 1 and r[-1] == 0:
            r.pop()
    return r


def _primitive_int(p):
    """Primitive part of an integer poly (content divided out,
    leading coefficient made positive)."""
    p = list(p)
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    g = 0
    for c in p:
        g = gcd(g, c)
    if g > 1:
        p = [c // g for c in p]
    if p[-1] < 0:
        p = [-c for c in p]
    return p


def _poly_gcd_int(a, b):
    """Primitive gcd of integer polys by primitive PRS."""
    a, b = _primitive_int(a), _primitive_int(b)
    while len(b) > 1:
        if len(a) < len(b):
            a, b = b, a
            continue
        r = _poly_prem_int(a, b)
        if all(c == 0 for c in r):
            return b
        a, b = b, _primitive_int(r)
    return [1]


def _poly_div_exact_int(a, b):
    """Exact quotient of integer polys (b primitive, quotient
    known integral by Gauss's lemma)."""
    r = list(a)
    q = [0] * (len(a) - len(b) + 1)
    for k in range(len(a) - len(b), -1, -1):
        coeff = r[len(b) - 1 + k] // b[-1]
        q[k] = coeff
        for j in range(len(b)):
            r[j + k] -= coeff * b[j]
    while len(q) > 1 and q[-1] == 0:
        q.pop()
    return q


def _sturm_seq_int(poly):
    """Sturm sequence in integer coefficients (round6): each
    term is a positive multiple of the corresponding term of
    _sturm_seq on any positively proportional Fraction poly,
    so sign variations and root counts are identical.  The
    pseudo-remainder sign factor lc(b)^(deg a-deg b+1) is
    divided out by sign, and positive content is removed.
    Like _sturm_seq, the poly is first reduced to its
    squarefree part p/gcd(p, p') (resultant polys routinely
    have a repeated factor; without the reduction variation
    differences do not count distinct roots).  Equivalence in
    test_k04_round6.py."""
    p = list(poly)
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    if len(p) <= 1:
        return [p]
    deriv0 = [p[i] * i for i in range(1, len(p))]
    g = _poly_gcd_int(p, deriv0)
    if len(g) > 1:
        p = _poly_div_exact_int(_primitive_int(p), g)
    deriv = [p[i] * i for i in range(1, len(p))]
    while len(deriv) > 1 and deriv[-1] == 0:
        deriv.pop()
    seq = [p, deriv]
    while len(seq[-1]) > 1:
        a, b = seq[-2], seq[-1]
        if len(a) < len(b):
            break
        prem = _poly_prem_int(a, b)
        if all(c == 0 for c in prem):
            break
        k = len(a) - len(b) + 1
        sign = 1 if b[-1] > 0 or k % 2 == 0 else -1
        nxt = [-sign * c for c in prem]
        g = 0
        for c in nxt:
            g = gcd(g, c)
        if g > 1:
            nxt = [c // g for c in nxt]
        seq.append(nxt)
    return seq


def _root_count_int(seq_int, a, b):
    """_root_count with integer Sturm sign evaluation; the sign
    variations, hence the count, are identical."""
    def variations(x):
        signs = []
        for coeffs in seq_int:
            s = _int_poly_sign_at(coeffs, x)
            if s:
                signs.append(s)
        return sum(1 for i in range(len(signs) - 1)
                   if signs[i] != signs[i + 1])
    return variations(a) - variations(b)


class _Crit:
    """Critical u with a refinable isolating interval.

    debt (round6): the smallest eps a check would have refined
    this crit to while it lay outside that check's overlap.
    Refining is path-independent (refine(e1) then refine(e2)
    ends in the same dyadic state as refine(min(e1, e2)): the
    bisection decisions depend only on the root location and
    the stopping rule only on the final eps), so deferring the
    refine until the crit is next in range, then applying
    refine(min(eps, debt)), reproduces the shared-state
    evolution of refining every crit on every check exactly,
    including undetermined-band edge behaviour."""
    __slots__ = ('lo', 'hi', '_refine', 'debt')

    def __init__(self, lo, hi, refine=None):
        self.lo, self.hi, self._refine = lo, hi, refine
        self.debt = None

    def refine(self, eps):
        if self.debt is not None:
            if self.debt < eps:
                eps = self.debt
            self.debt = None
        if self.hi - self.lo > eps and self._refine is not None:
            self.lo, self.hi = self._refine(eps)
        return self.lo, self.hi


class _CritList(list):
    """A crit list (contents identical to the plain list it
    replaces) carrying a partition for _coverage_curve: points
    is the sorted list of unique point-crit values (lo == hi,
    no refine state, so out-of-overlap points can be skipped
    by bisection with no state change) and intervals the
    remaining refinable crits.  The curve-context instance
    also carries piece_index (u-range index over pieces) and
    epolys_cache.  Duplicate point crits stay in the list
    itself; only the coverage loop reads the partition, where
    duplicate [u, u] intervals merge into the same cluster."""
    points = ()
    intervals = ()
    piece_index = None
    epolys_cache = None
    edge_consts_cache = None
    cross_consts = None
    # Round7 per-context sharing (curve-context instance only):
    # scanline_cache maps sample u to the sorted crossing-level
    # structure, edge_value_cache maps (curve_pieces, alpha, beta,
    # u) to the boundary-value form, float_ranges holds per-piece
    # float (u, v) ranges for the _edge_crits superset prefilter
    # (None when float ranges are not safely usable).
    scanline_cache = None
    edge_value_cache = None
    float_ranges = None
    # Round8 interval-crit index: interval_order is intervals
    # sorted by initial lo, interval_los the parallel initial
    # lo list, interval_max_width the maximum initial width.
    # Refine only shrinks a crit, so initial lo <= current lo
    # and current width <= interval_max_width for the life of
    # the list; _coverage_curve uses this to bisect to a
    # superset of the overlapping interval crits instead of
    # scanning all of them on every check.
    interval_order = None
    interval_los = None
    interval_max_width = None


def _partition_crits(crits):
    out = _CritList(crits)
    out.points = sorted({c.lo for c in crits
                         if c.lo == c.hi and c._refine is None})
    out.intervals = [c for c in crits
                     if not (c.lo == c.hi and c._refine is None)]
    out.interval_order = sorted(out.intervals,
                                 key=lambda c: (c.lo, c.hi))
    out.interval_los = [c.lo for c in out.interval_order]
    out.interval_max_width = max(
        (c.hi - c.lo for c in out.intervals), default=Fraction(0))
    return out


def _quad_range(a, b, c, tlo, thi):
    """Exact range of a t^2+b t+c over [tlo, thi]."""
    vals = [a * tlo * tlo + b * tlo + c,
            a * thi * thi + b * thi + c]
    if a != 0:
        tv = -b / (2 * a)
        if tlo < tv < thi:
            vals.append(a * tv * tv + b * tv + c)
    return min(vals), max(vals)


def _crit_from_t(seq, u_of_t, tlo, thi):
    state = [tlo, thi]

    def refine(eps):
        lo, hi = state
        while hi - lo > Fraction(1, 2 ** 160):
            ulo, uhi = _quad_range(u_of_t[0], u_of_t[1], u_of_t[2],
                                   lo, hi)
            if uhi - ulo <= eps:
                break
            mid = (lo + hi) / 2
            if _root_count(seq, lo, mid) >= 1:
                hi = mid
            else:
                lo = mid
        state[0], state[1] = lo, hi
        return _quad_range(u_of_t[0], u_of_t[1], u_of_t[2], lo, hi)

    lo, hi = _quad_range(u_of_t[0], u_of_t[1], u_of_t[2], tlo, thi)
    return _Crit(lo, hi, refine)


def _crit_from_t_roots(roots, u_of_t, tlo, thi):
    """_crit_from_t with the Sturm root count replaced by the exact
    rational root list: _root_count(seq, lo, mid) >= 1 holds iff a
    root lies in (lo, mid].  State evolution is identical."""
    state = [tlo, thi]

    def refine(eps):
        lo, hi = state
        while hi - lo > Fraction(1, 2 ** 160):
            ulo, uhi = _quad_range(u_of_t[0], u_of_t[1], u_of_t[2],
                                   lo, hi)
            if uhi - ulo <= eps:
                break
            mid = (lo + hi) / 2
            if any(lo < r <= mid for r in roots):
                hi = mid
            else:
                lo = mid
        state[0], state[1] = lo, hi
        return _quad_range(u_of_t[0], u_of_t[1], u_of_t[2], lo, hi)

    lo, hi = _quad_range(u_of_t[0], u_of_t[1], u_of_t[2], tlo, thi)
    return _Crit(lo, hi, refine)


def _crit_from_t_int(seq_int, u_of_t, tlo, thi):
    """_crit_from_t with integer Sturm sign evaluation; refine
    decisions and state evolution are identical (round6)."""
    state = [tlo, thi]

    def refine(eps):
        lo, hi = state
        while hi - lo > Fraction(1, 2 ** 160):
            ulo, uhi = _quad_range(u_of_t[0], u_of_t[1], u_of_t[2],
                                   lo, hi)
            if uhi - ulo <= eps:
                break
            mid = (lo + hi) / 2
            if _root_count_int(seq_int, lo, mid) >= 1:
                hi = mid
            else:
                lo = mid
        state[0], state[1] = lo, hi
        return _quad_range(u_of_t[0], u_of_t[1], u_of_t[2], lo, hi)

    lo, hi = _quad_range(u_of_t[0], u_of_t[1], u_of_t[2], tlo, thi)
    return _Crit(lo, hi, refine)


def _crit_from_t_forms(roots, u_of_t, tlo, thi):
    """_crit_from_t_roots with roots as exact algebraic forms
    (P, Q, D) = P + Q*sqrt(D): the refine decision
    _root_count(seq, lo, mid) >= 1 holds iff a root lies in
    (lo, mid], tested exactly with _form_cmp.  State evolution
    is identical to the Sturm version (round6)."""
    state = [tlo, thi]

    def refine(eps):
        lo, hi = state
        while hi - lo > Fraction(1, 2 ** 160):
            ulo, uhi = _quad_range(u_of_t[0], u_of_t[1], u_of_t[2],
                                   lo, hi)
            if uhi - ulo <= eps:
                break
            mid = (lo + hi) / 2
            mid_form = (mid, Fraction(0), Fraction(0))
            lo_form = (lo, Fraction(0), Fraction(0))
            if any(_form_cmp(r, lo_form) > 0
                   and _form_cmp(r, mid_form) <= 0 for r in roots):
                hi = mid
            else:
                lo = mid
        state[0], state[1] = lo, hi
        return _quad_range(u_of_t[0], u_of_t[1], u_of_t[2], lo, hi)

    lo, hi = _quad_range(u_of_t[0], u_of_t[1], u_of_t[2], tlo, thi)
    return _Crit(lo, hi, refine)


def _rational_roots_deg_le2(poly):
    """Distinct rational roots of a degree 1-2 poly, or None when
    the roots are not all rational (quadratic, discriminant > 0
    and not a perfect square).  [] means no real root at all
    (discriminant < 0).  Round5 real-glyph perf: most secant
    polys are linear (straight pieces) or root-free, and the
    generic Sturm machinery dominated extraction time."""
    if len(poly) == 2:
        return [-poly[0] / poly[1]]
    c0, c1, c2 = poly
    disc = c1 * c1 - 4 * c2 * c0
    if disc < 0:
        return []
    num, den = disc.numerator, disc.denominator
    sn, sd = isqrt(num), isqrt(den)
    if sn * sn != num or sd * sd != den:
        return None
    sq = Fraction(sn, sd)
    if sq == 0:
        return [-c1 / (2 * c2)]
    return sorted(((-c1 - sq) / (2 * c2), (-c1 + sq) / (2 * c2)))


# Root-isolation templates (round7): isolation of a polynomial's
# roots t in [0, 1] depends only on the polynomial, not on the
# u_of_t mapping applied afterwards, and negating the polynomial
# (which is what swapping the two resultant equations, or the
# two axes in _curve_ctx, does) leaves every isolation decision
# unchanged.  Templates are therefore cached by sign-normalised
# polynomial and by resultant equation pair, so the second axis
# reuses the first axis's piece-pair intersection isolation
# instead of recomputing it; crit construction from a template
# reproduces the identical crit list (order, intervals, refine
# state evolution) for each u_of_t.  Template forms:
#   ('point', t)                 exact root t
#   ('roots', roots, tlo, thi)   _crit_from_t_roots
#   ('forms', roots, tlo, thi)   _crit_from_t_forms
#   ('sturm', seq_int, tlo, thi) _crit_from_t_int
_ISOLATE_TEMPLATE_CACHE = {}
_RESULTANT_TEMPLATE_CACHE = {}


def _crits_from_templates(templates, u_of_t):
    out = []
    for tmpl in templates:
        kind = tmpl[0]
        if kind == 'point':
            t = tmpl[1]
            u = u_of_t[0] * t * t + u_of_t[1] * t + u_of_t[2]
            out.append(_Crit(u, u))
        elif kind == 'roots':
            out.append(_crit_from_t_roots(tmpl[1], u_of_t,
                                          tmpl[2], tmpl[3]))
        elif kind == 'forms':
            out.append(_crit_from_t_forms(tmpl[1], u_of_t,
                                          tmpl[2], tmpl[3]))
        else:
            out.append(_crit_from_t_int(tmpl[1], u_of_t,
                                        tmpl[2], tmpl[3]))
    return out


def _isolate_rational_templates(roots):
    """The Sturm isolation algorithm with root counts and
    sign-at-midpoint tests evaluated from the exact root list,
    as templates.  Produces the identical crit list (order
    included) once mapped through u_of_t."""
    roots = tuple(roots)
    out = []
    for t0 in (Fraction(0), Fraction(1)):
        if t0 in roots:
            out.append(('point', t0))
    interior = sum(1 for r in roots if 0 < r < 1)
    if interior <= 0:
        return tuple(out)
    eps_t = Fraction(1, 2 ** 36)
    if interior == 1:
        # Direct dyadic interval (round6): single-root bisection
        # stops at the width-2^-36 dyadic interval containing
        # the root, or earlier at a midpoint hit iff the root
        # is dyadic with reduced denominator <= 2^36.  The crit
        # (and its position after endpoint crits) is identical.
        r = next(r for r in roots if 0 < r < 1)
        if r.denominator & (r.denominator - 1) == 0 \
                and r.denominator <= 2 ** 36:
            out.append(('point', r))
        else:
            lo = Fraction((r.numerator << 36) // r.denominator,
                          2 ** 36)
            out.append(('roots', roots, lo, lo + eps_t))
        return tuple(out)
    stack = [(Fraction(0), Fraction(1), interior)]
    while stack:
        lo, hi, cnt = stack.pop()
        if cnt == 0:
            continue
        if cnt == 1 and hi - lo <= eps_t:
            out.append(('roots', roots, lo, hi))
            continue
        mid = (lo + hi) / 2
        if mid in roots:
            out.append(('point', mid))
            left = sum(1 for r in roots if lo < r < mid)
            stack.append((lo, mid, left))
            stack.append((mid, hi, cnt - 1 - left))
            continue
        left = sum(1 for r in roots if lo < r <= mid)
        stack.append((lo, mid, left))
        stack.append((mid, hi, cnt - left))
    return tuple(out)


def _isolate_quad_irrational_templates(poly):
    """Quadratic with positive non-square discriminant: the
    Sturm isolation algorithm with root counts evaluated from
    the exact algebraic root forms centre -/+ sqrt(disc)
    / (2|c2|), as templates.  Roots are irrational, so
    endpoints/midpoints are never roots and every bisection
    decision (roots in (lo, mid]) matches the Sturm count; the
    crit list, order and refine state evolution are identical
    (round6)."""
    c0, c1, c2 = poly
    disc = c1 * c1 - 4 * c2 * c0
    centre = -c1 / (2 * c2)
    q = Fraction(1, 1) / (2 * abs(c2))
    roots = ((centre, -q, disc), (centre, q, disc))
    zero = (Fraction(0), Fraction(0), Fraction(0))
    one = (Fraction(1), Fraction(0), Fraction(0))
    interior = [r for r in roots
                if _form_cmp(r, zero) > 0 and _form_cmp(r, one) < 0]
    if not interior:
        return ()
    eps_t = Fraction(1, 2 ** 36)

    def dyadic_k(r):
        # k with k/2^36 <= r < (k+1)/2^36, or None.  A float
        # guess is only a starting point; the interval is
        # verified/adjusted exactly.
        try:
            guess = float(r[0]) + float(r[1]) * sqrt(float(r[2]))
            cand = int(guess * 2 ** 36)
        except (OverflowError, ValueError):
            return None
        if not 0 <= cand < 2 ** 36:
            return None
        for _ in range(16):
            if _form_cmp(r, (Fraction(cand, 2 ** 36),
                             Fraction(0), Fraction(0))) < 0:
                cand -= 1
            elif _form_cmp(r, (Fraction(cand + 1, 2 ** 36),
                               Fraction(0), Fraction(0))) >= 0:
                cand += 1
            else:
                return cand
            if not 0 <= cand < 2 ** 36:
                return None
        return None

    if len(interior) == 1:
        # Direct dyadic interval, as in the rational path:
        # bisection stops at [floor(r*2^36)/2^36, +2^-36).
        k = dyadic_k(interior[0])
        if k is not None:
            lo = Fraction(k, 2 ** 36)
            return (('forms', roots, lo, lo + eps_t),)
    elif len(interior) == 2:
        # Round8: both roots interior.  The bisection stack
        # below explores the right half first, so it emits
        # the larger root's crit before the smaller one's;
        # each root's final interval is its width-2^-36
        # dyadic cell, unless both roots share one cell, in
        # which case bisection continues below 2^-36 to
        # separate them.  Direct cells therefore reproduce
        # the stack output exactly (order included) when the
        # cells differ; shared-cell and float-guess failures
        # fall back to the stack.
        k_lo = dyadic_k(interior[0])
        k_hi = dyadic_k(interior[1])
        if k_lo is not None and k_hi is not None \
                and k_lo != k_hi:
            lo_hi = Fraction(k_hi, 2 ** 36)
            lo_lo = Fraction(k_lo, 2 ** 36)
            return (('forms', roots, lo_hi, lo_hi + eps_t),
                    ('forms', roots, lo_lo, lo_lo + eps_t))
    stack = [(Fraction(0), Fraction(1), len(interior))]
    out = []
    while stack:
        lo, hi, cnt = stack.pop()
        if cnt == 0:
            continue
        if cnt == 1 and hi - lo <= eps_t:
            out.append(('forms', roots, lo, hi))
            continue
        mid = (lo + hi) / 2
        lo_form = (lo, Fraction(0), Fraction(0))
        mid_form = (mid, Fraction(0), Fraction(0))
        left = sum(1 for r in roots
                   if _form_cmp(r, lo_form) > 0
                   and _form_cmp(r, mid_form) <= 0)
        stack.append((lo, mid, left))
        stack.append((mid, hi, cnt - left))
    return tuple(out)


def _isolate_templates(poly):
    """Isolation templates for roots t in [0, 1] of poly, cached
    by sign-normalised polynomial (round7).  Degree <= 2 with
    all roots rational (or none) takes a fast path that
    reproduces the Sturm crit list exactly, including dyadic
    bisection intervals and refine state evolution (round5);
    quadratic-irrational forms and integer Sturm evaluation
    likewise (round6).  Sign normalisation is safe: negating
    the polynomial changes no root, root count, endpoint or
    midpoint sign test, or bisection decision in any path."""
    poly = _poly_trim(poly)
    if len(poly) <= 1:
        return ()
    if poly[-1] < 0:
        poly = [-c for c in poly]
    key = tuple(poly)
    hit = _ISOLATE_TEMPLATE_CACHE.get(key)
    if hit is not None:
        return hit
    if len(poly) <= 3:
        roots = _rational_roots_deg_le2(poly)
        if roots is not None:
            templates = _isolate_rational_templates(roots)
        else:
            templates = _isolate_quad_irrational_templates(poly)
    else:
        poly_int = _int_poly_coeffs(poly)
        seq_int = tuple(tuple(row)
                        for row in _sturm_seq_int(poly_int))
        out = []
        for t0 in (Fraction(0), Fraction(1)):
            if _int_poly_sign_at(poly_int, t0) == 0:
                out.append(('point', t0))
        total = _root_count_int(seq_int, Fraction(0), Fraction(1))
        interior = total - (1 if _int_poly_sign_at(
            poly_int, Fraction(1)) == 0 else 0)
        if interior > 0:
            eps_t = Fraction(1, 2 ** 36)
            stack = [(Fraction(0), Fraction(1), interior)]
            while stack:
                lo, hi, cnt = stack.pop()
                if cnt == 0:
                    continue
                if cnt == 1 and hi - lo <= eps_t:
                    out.append(('sturm', seq_int, lo, hi))
                    continue
                mid = (lo + hi) / 2
                if _int_poly_sign_at(poly_int, mid) == 0:
                    out.append(('point', mid))
                    left = _root_count_int(seq_int, lo, mid) - 1
                    stack.append((lo, mid, left))
                    stack.append((mid, hi, cnt - 1 - left))
                    continue
                left = _root_count_int(seq_int, lo, mid)
                stack.append((lo, mid, left))
                stack.append((mid, hi, cnt - left))
        templates = tuple(out)
    if len(_ISOLATE_TEMPLATE_CACHE) >= 8192:
        _ISOLATE_TEMPLATE_CACHE.clear()
    _ISOLATE_TEMPLATE_CACHE[key] = templates
    return templates


def _isolate_roots(poly, u_of_t):
    """Crit intervals for u_of_t(t) at roots t in [0,1] of poly.
    Spurious roots are harmless (they only split intervals);
    missing roots would not be, so isolation is exact Sturm
    bisection, never float root finding."""
    return _crits_from_templates(_isolate_templates(poly), u_of_t)


def _resultant_crits(eq1, eq2, u_of_t):
    """Crit u for intersections of two quadratics in s whose
    constant terms are polynomials in t: eq = (A, B, Cpoly) for
    A s^2+B s+C(t).  Resultant in s, roots t in [0,1].
    Templates are cached by the unordered equation pair
    (round7): swapping eq1/eq2 negates or preserves the
    resultant, so isolation is identical; this is exactly the
    axis swap in _curve_ctx piece-pair intersections."""
    eq1t = (eq1[0], eq1[1], tuple(eq1[2]))
    eq2t = (eq2[0], eq2[1], tuple(eq2[2]))
    key = (eq1t, eq2t) if eq1t <= eq2t else (eq2t, eq1t)
    templates = _RESULTANT_TEMPLATE_CACHE.get(key)
    if templates is None:
        A1, B1, C1 = eq1
        A2, B2, C2 = eq2
        if A1 == 0 and A2 == 0:
            if B1 == 0 and B2 == 0:
                templates = ()
            else:
                res = _poly_add(_poly_scale(C2, B1),
                                _poly_scale(C1, B2), -1)
                templates = () if _poly_trim(res) == [Fraction(0)] \
                    else _isolate_templates(res)
        else:
            d1 = _poly_add(_poly_scale(C2, A1),
                           _poly_scale(C1, A2), -1)
            d2 = _poly_add(_poly_scale(C2, B1),
                           _poly_scale(C1, B2), -1)
            res = _poly_add(_poly_mul(d1, d1),
                            _poly_scale(d2, A1 * B2 - A2 * B1), -1)
            # Shared component: endpoints/extrema are crit.
            templates = () if _poly_trim(res) == [Fraction(0)] \
                else _isolate_templates(res)
        if len(_RESULTANT_TEMPLATE_CACHE) >= 8192:
            _RESULTANT_TEMPLATE_CACHE.clear()
        _RESULTANT_TEMPLATE_CACHE[key] = templates
    return _crits_from_templates(templates, u_of_t)

# Exact algebraic ordinate forms P + Q*sqrt(D), Fractions.
def _form_sign(p, q, d):
    if q == 0 or d == 0:
        return (p > 0) - (p < 0)
    if p == 0:
        return (q > 0) - (q < 0)
    if (p > 0) == (q > 0):
        return 1 if p > 0 else -1
    # Sign of p^2 - q^2*d in integers (round6): multiplying by
    # pd^2*qd^2*dd > 0 gives the integer below; identical sign
    # to the Fraction expression, without gcd normalisation.
    cmp_ = (p.numerator * p.numerator
            * q.denominator * q.denominator * d.denominator
            - q.numerator * q.numerator * d.numerator
            * p.denominator * p.denominator)
    if cmp_ == 0:
        return 0
    if cmp_ > 0:
        return 1 if p > 0 else -1
    return 1 if q > 0 else -1


def _form_float(form):
    """Float approximation of a form, for ordering guesses only
    (callers verify/adjust exactly); nan when not finite."""
    p, q, d = form
    try:
        if q == 0:
            v = float(p)
            return v if v == v and abs(v) != float('inf') \
                else float('nan')
        if d < 0:
            return float('nan')
        v = float(p) + float(q) * sqrt(float(d))
    except (OverflowError, ValueError):
        return float('nan')
    return v if v == v and abs(v) != float('inf') else float('nan')


def _form_cmp(x, y):
    """Compare (P,Q,D) forms exactly; return -1/0/1."""
    # Round8 fast paths, exact identities: a rational x
    # compares by negating the sign of y - x, and forms
    # sharing the same radicand D > 0 compare as the single
    # form (x0-y0) + (x1-y1)*sqrt(D).
    if x[1] == 0 or x[2] == 0:
        if y[2] >= 0:
            return -_form_sign(y[0] - x[0], y[1], y[2])
    elif x[2] == y[2] and x[2] > 0 and y[1] != 0:
        return _form_sign(x[0] - y[0], x[1] - y[1], x[2])
    p = x[0] - y[0]
    if y[1] == 0 or y[2] == 0:
        return _form_sign(p, x[1], x[2])
    sl = _form_sign(p, x[1], x[2])
    sr = (y[1] > 0) - (y[1] < 0)
    if sl == 0:
        return -sr
    if sr == 0 or sl != sr:
        return sl
    l2p = p * p + x[1] * x[1] * x[2]
    l2q = 2 * p * x[1]
    r2 = y[1] * y[1] * y[2]
    c = _form_sign(l2p - r2, l2q, x[2])
    return c if sl > 0 else -c


def _form_abs_cmp(x, y):
    def sq(f):
        return (f[0] * f[0] + f[1] * f[1] * f[2],
                2 * f[0] * f[1], f[2])
    return _form_cmp(sq(x), sq(y))


_CURVE_CTX_CACHE = {}


def _piece_u_index(ranges):
    """Index over pieces by exact u-range for scanline queries
    (round6): pieces sorted by ulo, segment tree of max uhi.
    _pieces_containing_u returns exactly the indices with
    ulo <= u <= uhi, in original piece order."""
    order = sorted(range(len(ranges)), key=lambda i: ranges[i][0][0])
    ulos = [ranges[i][0][0] for i in order]
    size = 1
    while size < len(order):
        size *= 2
    seg = [None] * (2 * size)
    for pos, i in enumerate(order):
        seg[size + pos] = ranges[i][0][1]
    for node in range(size - 1, 0, -1):
        a, b = seg[2 * node], seg[2 * node + 1]
        seg[node] = b if a is None else a if b is None \
            else max(a, b)
    return (order, ulos, seg, size)


def _pieces_containing_u(index, u):
    order, ulos, seg, size = index
    k = bisect_right(ulos, u)
    out = []
    stack = [(1, 0, size)]
    while stack:
        node, lo, hi = stack.pop()
        if lo >= k or seg[node] is None or seg[node] < u:
            continue
        if hi - lo == 1:
            out.append(order[lo])
            continue
        mid = (lo + hi) // 2
        stack.append((2 * node, lo, mid))
        stack.append((2 * node + 1, mid, hi))
    out.sort()
    return out


def _piece_cross_const(poly):
    """Per-piece constants for scanline crossings (round6), or
    None for au == 0 pieces (linear/constant path).  With
    disc = disc_base + disc_slope*u, the crossing parameter
    forms are (tP, +/-tQ, disc) and the ordinate forms
    (vP_base + vP_slope*u, +/-vQ, disc): exact Fraction
    identities for the expressions in _crossings_exact /
    _edge_value_exact, precomputed once per piece."""
    (au, bu, cu), (av, bv, cv) = poly
    if au == 0:
        return None
    inv2au = Fraction(1, 2) / au
    t_p = -bu * inv2au
    m = bv - av * bu / au
    return (bu * bu - 4 * au * cu, 4 * au,
            t_p, t_p - 1, inv2au,
            cv - av * cu / au - m * bu * inv2au, av / au,
            m * inv2au)


def _float_ranges(ranges):
    """Per-piece float (ulo, uhi, vlo, vhi) for the _edge_crits
    superset prefilter (round7), or None when any range end is
    not finite in float or exceeds 1e15 in magnitude (the exact
    scan is used then).  Float conversion of a range end errs by
    at most half an ulp; _edge_crits expands its separation test
    by a margin orders of magnitude above the total float error,
    so every piece the exact prune would keep is kept."""
    out = []
    umax = vmax = 0.0
    for (ulo, uhi), (vlo, vhi) in ranges:
        try:
            fr = (float(ulo), float(uhi), float(vlo), float(vhi))
        except OverflowError:
            return None
        if not all(x == x and abs(x) <= 1e15 for x in fr):
            return None
        umax = max(umax, abs(fr[0]), abs(fr[1]))
        vmax = max(vmax, abs(fr[2]), abs(fr[3]))
        out.append(fr)
    return out, umax, vmax


def _curve_ctx(contours, axis_y):
    """Exact quadratic pieces in (u,v) + axis critical values
    (endpoints/extrema + piece-piece intersections), cached.
    Piece: ((u0,v0),(u1,v1),(u2,v2)) Fractions; polys are
    ((au,bu,cu),(av,bv,cv)) with U(t)=au t^2+bu t+cu."""
    key = (axis_y, _norm(contours))
    hit = _CURVE_CTX_CACHE.get(key)
    if hit is not None:
        _charge_once(('curve-ctx', key),
                     getattr(hit[2], 'work_cost', 0),
                     'curve context')
        return hit
    _mark_charged(('curve-ctx', key))
    ui = 0 if axis_y else 1
    vi = 1 - ui
    pieces, polys, ranges = [], [], []
    crits = []
    for sec in _sections(contours):
        for p0, p1, p2 in sec['pieces']:
            piece = tuple((p[ui], p[vi]) for p in (p0, p1, p2))
            (u0, v0), (u1, v1), (u2, v2) = piece
            pieces.append(piece)
            au, bu = u0 - 2 * u1 + u2, 2 * (u1 - u0)
            av, bv = v0 - 2 * v1 + v2, 2 * (v1 - v0)
            polys.append(((au, bu, u0), (av, bv, v0)))
            ranges.append((_quad_range(au, bu, u0, Fraction(0),
                                       Fraction(1)),
                           _quad_range(av, bv, v0, Fraction(0),
                                       Fraction(1))))
            crits.append(_Crit(u0, u0))
            crits.append(_Crit(u2, u2))
            if au != 0:
                t = -bu / (2 * au)
                if 0 < t < 1:
                    ue = au * t * t + bu * t + u0
                    crits.append(_Crit(ue, ue))
    # Piece-pair intersections: sweep by ulo so only u-overlapping
    # pairs are bbox-tested (round6); the candidate pair set is
    # exactly the bbox-overlapping pairs, and resultants run in
    # the original (i, j) order, so the crit list is identical.
    pairs = []
    active = []
    sweep_exams = 0
    for j in sorted(range(len(pieces)),
                    key=lambda i: ranges[i][0][0]):
        ju_lo, ju_hi = ranges[j][0]
        jv_lo, jv_hi = ranges[j][1]
        sweep_exams += len(active)
        _charge(len(active), 'curve context sweep')
        active = [i for i in active if ranges[i][0][1] >= ju_lo]
        for i in active:
            iv_lo, iv_hi = ranges[i][1]
            if iv_hi < jv_lo or jv_hi < iv_lo:
                continue    # exact bbox-disjoint: no intersection
            pairs.append((i, j) if i < j else (j, i))
        active.append(j)
    _charge(1024 * len(pairs), 'curve context resultants')
    for i, j in sorted(pairs):
        (au, bu, cu), (av, bv, cv) = polys[i]
        (du, eu, fu), (dv, ev, fv) = polys[j]
        eq1 = (du, eu, [fu - cu, -bu, -au])
        eq2 = (dv, ev, [fv - cv, -bv, -av])
        crits.extend(_resultant_crits(eq1, eq2, (au, bu, cu)))
    if len(_CURVE_CTX_CACHE) >= 256:
        _CURVE_CTX_CACHE.clear()
    # ranges (exact per-piece (u,v) ranges) ride along for the
    # result-invariant prunes in _edge_crits / _crossings_exact.
    # crits is a _CritList: same contents, plus the point/
    # interval partition, piece u-index and edge-poly cache.
    crits = _partition_crits(crits)
    crits.work_cost = sweep_exams + 1024 * len(pairs)
    crits.piece_index = _piece_u_index(ranges)
    crits.epolys_cache = {}
    crits.edge_consts_cache = {}
    crits.cross_consts = [_piece_cross_const(p) for p in polys]
    crits.scanline_cache = {}
    crits.edge_value_cache = {}
    crits.float_ranges = _float_ranges(ranges)
    ctx = (pieces, polys, crits, {}, ranges)
    _CURVE_CTX_CACHE[key] = ctx
    return ctx


def _edge_line(edge, axis_y):
    """Secant line v = alpha*u + beta, exact Fractions."""
    ui = 0 if axis_y else 1
    vi = 1 - ui
    (x1, y1), (x2, y2) = edge['p'][:2], edge['q'][:2]
    u1, v1 = Fraction((x1, y1)[ui]), Fraction((x1, y1)[vi])
    u2, v2 = Fraction((x2, y2)[ui]), Fraction((x2, y2)[vi])
    if u2 == u1:
        return Fraction(0), (v1 + v2) / 2
    alpha = (v2 - v1) / (u2 - u1)
    return alpha, v1 - alpha * u1


def _edge_polys(edge, axis_y):
    """Edge section pieces as (u,v) polys.  curve_pieces holds
    float coordinates of integer / half-integer vertices, which
    are exact in float at font coordinate scale; Fraction(float)
    recovers them exactly."""
    ui = 0 if axis_y else 1
    vi = 1 - ui
    out = []
    for pc in edge.get('curve_pieces', ()):
        pts = [(Fraction(pc[0]), Fraction(pc[1])),
               (Fraction(pc[2]), Fraction(pc[3])),
               (Fraction(pc[4]), Fraction(pc[5]))]
        # pc is already in (u,v) order for this axis
        (u0, v0), (u1, v1), (u2, v2) = pts
        out.append(((u0 - 2 * u1 + u2, 2 * (u1 - u0), u0),
                    (v0 - 2 * v1 + v2, 2 * (v1 - v0), v0)))
    return out


def _epolys_cached(ctx, edge, axis_y):
    """_edge_polys memoised in the curve context by curve_pieces
    (the axis is fixed within a context); lists are read-only
    for callers."""
    cache = ctx[2].epolys_cache
    key = edge.get('curve_pieces', ())
    hit = cache.get(key)
    if hit is None:
        hit = _edge_polys(edge, axis_y)
        if len(cache) >= 1024:
            cache.clear()
        cache[key] = hit
    return hit


def _edge_crits(contours, axis_y, edge, alpha, beta, _ctx=None):
    """Secant-line intersections + branch switches for one edge,
    cached in the curve context.

    Round10 projection-range prune: a secant crit from outline
    piece i lies in piece i's u-range (its t root is in [0, 1]),
    and a branch-switch crit from edge piece i lies in that
    piece's u-range (crit u = u_i(t), t in [0, 1]).  Pieces
    whose u-range is disjoint from the edge projection
    [edge lo, edge hi] therefore contribute only crits outside
    that range.  Every pair overlap using this edge is contained
    in [lo, hi], so such crits never enter a coverage cluster;
    their refine/debt state affects no other crit.  Dropping
    them leaves every coverage value, margin verdict and
    extracted pair identical (the crit list itself loses only
    out-of-range crits; equivalence in test_k04_round10.py and
    the updated test_k04_round5.py).  The cache key carries
    lo/hi because the same pieces/secant could in principle be
    reused with a different projection range."""
    pieces, polys, _crits, edge_cache, ranges = \
        _ctx if _ctx is not None else _curve_ctx(contours, axis_y)
    edge_lo = edge.get('lo')
    edge_hi = edge.get('hi')
    if edge_lo is not None:
        edge_lo = Fraction(edge_lo)
        edge_hi = Fraction(edge_hi)
    key = (edge.get('curve_pieces', ()), alpha, beta,
           edge_lo, edge_hi)
    hit = edge_cache.get(key)
    if hit is not None:
        _charge_once(('edge-crits', key),
                     getattr(hit, 'work_cost', 0),
                     'edge critical values')
        return hit
    _mark_charged(('edge-crits', key))
    _charge(4 * len(polys), 'edge critical values')
    work_cost = 4 * len(polys)
    crits = []
    # Float superset prefilter (round7): scanning every piece in
    # Fractions for every distinct edge was an edges x pieces
    # term.  A piece is skipped here only when the float ranges
    # are separated by more than `margin`, which bounds the total
    # float error (range-end conversion, alpha/beta conversion,
    # two products and sums: each step <= 2^-53 relative, so the
    # absolute error is below 1e-15 * scale, and margin is
    # 1e-12 * scale).  Separation beyond margin therefore implies
    # exact separation, i.e. the exact prune below would skip the
    # piece too; every other piece goes through the exact prune
    # in original order, so the crit list is identical.  The
    # prefilter is disabled (exact scan) unless float ranges are
    # usable and alpha/beta are moderate.
    idxs = None
    if _crits.float_ranges is not None:
        franges, umax, vmax = _crits.float_ranges
        try:
            alpha_f, beta_f = float(alpha), float(beta)
        except OverflowError:
            alpha_f = beta_f = float('nan')
        if alpha_f == alpha_f and beta_f == beta_f \
                and abs(alpha_f) <= 1e12 and abs(beta_f) <= 1e15:
            scale = 1.0 + abs(alpha_f) * umax + abs(beta_f) + vmax
            margin = scale * 1e-12
            idxs = []
            for i, (ulo_f, uhi_f, vlo_f, vhi_f) in \
                    enumerate(franges):
                s1 = alpha_f * ulo_f + beta_f
                s2 = alpha_f * uhi_f + beta_f
                if s1 > s2:
                    s1, s2 = s2, s1
                if vhi_f < s1 - margin or vlo_f > s2 + margin:
                    continue
                idxs.append(i)
    if idxs is None:
        idxs = range(len(polys))
    _charge(6 * len(idxs), 'edge critical values')
    work_cost += 6 * len(idxs)
    for i in idxs:
        (au, bu, cu), (av, bv, cv) = polys[i]
        (ulo, uhi), (vlo, vhi) = ranges[i]
        # Round10: u-range disjoint from the edge projection
        # (see docstring); its secant crits lie outside [lo, hi].
        if edge_lo is not None and (uhi < edge_lo
                                    or ulo > edge_hi):
            continue
        # Exact prune (round5): if the piece v-range is disjoint
        # from the secant range over the piece u-range, the secant
        # poly has no root and _isolate_roots would return [].
        s_lo = alpha * ulo + beta
        s_hi = alpha * uhi + beta
        if s_lo > s_hi:
            s_lo, s_hi = s_hi, s_lo
        if vhi < s_lo or vlo > s_hi:
            continue
        poly = [cv - alpha * cu - beta, bv - alpha * bu,
                av - alpha * au]
        crits.extend(_isolate_roots(poly, (au, bu, cu)))
    epolys = _epolys_cached(
        (pieces, polys, _crits, edge_cache, ranges), edge, axis_y)
    # Branch switches (spec 3.6.1 finite procedure (iv)): two
    # branches of pieces i (parameter t) and j (parameter s) at a
    # common scanline u are equidistant from the secant
    # v = alpha*u + beta on opposite sides iff their signed
    # deviations sum to zero,
    #   (v_i(t) - alpha*u_i(t) - beta)
    #     + (v_j(s) - alpha*u_j(s) - beta) = 0,
    # i.e. v_i + v_j = 2*(alpha*u + beta) on u_i(t) = u_j(s) = u.
    # eq2 below is that sum (the -2*beta sits in wi's constant
    # term); eq1 is u_j(s) - u_i(t) = 0.  Round9 fix: this used
    # 2*alpha in place of alpha, i.e. v_i + v_j - 4*alpha*u
    # - 2*beta = 0 on the common root, which coincides with the
    # equidistant condition only when alpha = 0 and otherwise
    # misses branch switches of multi-piece section candidates
    # (reports/round9-k04.md).  Same-side equidistant branches
    # have v_i = v_j, a piece-piece intersection already in the
    # axis crits.
    for i in range(len(epolys)):
        (au, bu, cu), (av, bv, cv) = epolys[i]
        if edge_lo is not None:
            # Round10: crit u = u_i(t) lies in piece i's u-range.
            i_ulo, i_uhi = _quad_range(au, bu, cu,
                                       Fraction(0), Fraction(1))
            if i_uhi < edge_lo or i_ulo > edge_hi:
                continue
        wi = (av - alpha * au, bv - alpha * bu,
              cv - alpha * cu - 2 * beta)
        _charge(1024 * (len(epolys) - i),
                'edge branch-switch resultants')
        work_cost += 1024 * (len(epolys) - i)
        for j in range(i, len(epolys)):
            (du, eu, fu), (dv, ev, fv) = epolys[j]
            eq1 = (du, eu, [fu - cu, -bu, -au])
            eq2 = (dv - alpha * du, ev - alpha * eu,
                   [fv - alpha * fu + wi[2], wi[1], wi[0]])
            crits.extend(_resultant_crits(eq1, eq2, (au, bu, cu)))
    crits = _partition_crits(crits)
    crits.work_cost = work_cost
    if len(edge_cache) >= 1024:
        edge_cache.clear()
    edge_cache[key] = crits
    return crits


def _crossings_exact(polys, u, ranges=None, _index=None,
                     _consts=None):
    """Outline crossings of scanline u as (v_form, sign) with
    sign = sign(du/dt) at the crossing (half-open t in [0,1),
    shared vertices counted once; a piece lying on the scanline
    partitions with sign 0).  Exact at rational u.  With ranges
    (exact per-piece (u,v) ranges from _curve_ctx), pieces whose
    u-range does not contain u are skipped: they contribute no
    crossing (round5, result-invariant).  With _index (round6
    piece u-range index) exactly those pieces are visited, in
    original order, and _consts supplies per-piece crossing
    constants; the output list is identical either way."""
    out = []
    zero = (Fraction(0), Fraction(0), Fraction(0))
    one = (Fraction(1), Fraction(0), Fraction(0))
    if _index is not None:
        idxs = _pieces_containing_u(_index, u)
    elif ranges is None:
        idxs = range(len(polys))
    else:
        idxs = [i for i, rng in enumerate(ranges)
                if rng[0][0] <= u <= rng[0][1]]
    for i in idxs:
        (au, bu, cu), (av, bv, cv) = polys[i]
        if _consts is not None and _consts[i] is not None:
            (disc_base, disc_slope, t_p, t_p_m1, t_q,
             v_p_base, v_p_slope, v_q) = _consts[i]
            disc = disc_base + disc_slope * u
            if disc < 0:
                continue
            v_p = v_p_base + v_p_slope * u
            for sgn in (1, -1):
                q = sgn * t_q
                if _form_sign(t_p, q, disc) >= 0 \
                        and _form_sign(t_p_m1, q, disc) < 0:
                    out.append(((v_p, sgn * v_q, disc),
                                sgn if disc > 0 else 0))
                if disc == 0:
                    break
            continue
        if au == 0 and bu == 0:
            if cu == u:
                out.append(((cv, Fraction(0), Fraction(0)), 0))
                out.append(((av + bv + cv, Fraction(0),
                             Fraction(0)), 0))
            continue
        if au == 0:
            t = (u - cu) / bu
            if 0 <= t < 1:
                out.append(((av * t * t + bv * t + cv,
                             Fraction(0), Fraction(0)),
                            1 if bu > 0 else -1))
            continue
        disc = bu * bu - 4 * au * (cu - u)
        if disc < 0:
            continue
        m = bv - av * bu / au
        const = cv - av * (cu - u) / au
        for sgn in (1, -1):
            tform = (-bu / (2 * au), Fraction(sgn) / (2 * au), disc)
            if _form_cmp(tform, zero) >= 0 \
                    and _form_cmp(tform, one) < 0:
                out.append(((const - m * bu / (2 * au),
                             sgn * m / (2 * au), disc),
                            sgn if disc > 0 else 0))
            if disc == 0:
                break
    return out


def _edge_value_exact(edge, axis_y, alpha, beta, u, _ctx=None):
    """True boundary value v(u) of the candidate edge as a form:
    branch nearest the secant, tie to the smaller v; the secant
    value where no section piece reaches u (spec 3.6.1 item 5).
    With a curve context the value is cached by (curve_pieces,
    alpha, beta, u) (round7): it depends on nothing else, and
    the same edge is sampled at the same u by many checks."""
    value_cache = _ctx[2].edge_value_cache if _ctx is not None \
        else None
    cache_key = None
    if value_cache is not None:
        cache_key = (edge.get('curve_pieces', ()), alpha, beta, u)
        hit = value_cache.get(cache_key)
        if hit is not None:
            return hit
    secant = (alpha * u + beta, Fraction(0), Fraction(0))
    best = None
    zero = (Fraction(0), Fraction(0), Fraction(0))
    one = (Fraction(1), Fraction(0), Fraction(0))
    epolys = _epolys_cached(_ctx, edge, axis_y) if _ctx is not None \
        else _edge_polys(edge, axis_y)
    consts = None
    if _ctx is not None:
        cache = _ctx[2].edge_consts_cache
        key = edge.get('curve_pieces', ())
        consts = cache.get(key)
        if consts is None:
            consts = [_piece_cross_const(p) for p in epolys]
            if len(cache) >= 1024:
                cache.clear()
            cache[key] = consts
    for idx, ((au, bu, cu), (av, bv, cv)) in enumerate(epolys):
        cand = []
        if consts is not None and consts[idx] is not None:
            (disc_base, disc_slope, t_p, t_p_m1, t_q,
             v_p_base, v_p_slope, v_q) = consts[idx]
            disc = disc_base + disc_slope * u
            if disc >= 0:
                v_p = v_p_base + v_p_slope * u
                for sgn in (1, -1):
                    q = sgn * t_q
                    if _form_sign(t_p, q, disc) >= 0 \
                            and _form_sign(t_p_m1, q, disc) <= 0:
                        cand.append((v_p, sgn * v_q, disc))
                    if disc == 0:
                        break
        elif au == 0 and bu == 0:
            continue
        elif au == 0:
            t = (u - cu) / bu
            if 0 <= t <= 1:
                cand.append((av * t * t + bv * t + cv,
                             Fraction(0), Fraction(0)))
        else:
            disc = bu * bu - 4 * au * (cu - u)
            if disc < 0:
                continue
            m = bv - av * bu / au
            const = cv - av * (cu - u) / au
            for sgn in (1, -1):
                tform = (-bu / (2 * au),
                         Fraction(sgn) / (2 * au), disc)
                if _form_cmp(tform, zero) >= 0 \
                        and _form_cmp(tform, one) <= 0:
                    cand.append((const - m * bu / (2 * au),
                                 sgn * m / (2 * au), disc))
                if disc == 0:
                    break
        for vform in cand:
            if best is None:
                best = vform
                continue
            d_new = (vform[0] - secant[0], vform[1], vform[2])
            d_best = (best[0] - secant[0], best[1], best[2])
            c = _form_abs_cmp(d_new, d_best)
            if c < 0 or (c == 0 and _form_cmp(vform, best) < 0):
                best = vform
    result = secant if best is None else best
    if value_cache is not None:
        if len(value_cache) >= 16384:
            value_cache.clear()
        value_cache[cache_key] = result
    return result


def _scanline_structure(ctx, u):
    """Sorted crossing levels at scanline u, cached in the curve
    context (round7): (levels, level_keys, bounds_wn, zero_pref)
    where levels are the distinct crossing ordinates in exact
    ascending order, bounds_wn[i] is the winding number in the
    open interval above levels[i-1] (bounds_wn[0] below the first
    level, bounds_wn[len(levels)] above the last), and
    zero_pref[i] counts zero-winding intervals among
    bounds_wn[:i].  The same u is sampled by many material checks
    on one glyph, so crossings are computed and sorted once per
    (context, u) instead of once per sample.  Sorting follows
    round6: float order verified exactly on adjacent pairs, with
    exact-sort fallback; float only chooses starting points."""
    _pieces, polys, crits, _cache, ranges = ctx
    cache = crits.scanline_cache
    if cache is not None:
        hit = cache.get(u)
        if hit is not None:
            return hit
    crossings = _crossings_exact(polys, u, ranges,
                                 _index=crits.piece_index,
                                 _consts=crits.cross_consts)
    keys = [_form_float(v) for v, _s in crossings]
    eq_next = None
    if all(k == k for k in keys):
        order = sorted(range(len(crossings)), key=keys.__getitem__)
        crossings = [crossings[i] for i in order]
        eq_next = []
        for i in range(len(crossings) - 1):
            c = _form_cmp(crossings[i][0], crossings[i + 1][0])
            if c > 0:
                eq_next = None
                break
            eq_next.append(c == 0)
    if eq_next is None:
        from functools import cmp_to_key
        crossings.sort(key=cmp_to_key(
            lambda x, y: _form_cmp(x[0], y[0])))
        eq_next = [_form_cmp(crossings[i][0],
                             crossings[i + 1][0]) == 0
                   for i in range(len(crossings) - 1)]
    levels = []
    bounds_wn = [0]
    pref = 0
    for i, (v, sgn) in enumerate(crossings):
        pref += sgn
        if i == len(crossings) - 1 or not eq_next[i]:
            levels.append(v)
            bounds_wn.append(pref)
    zero_pref = [0]
    for wn in bounds_wn:
        zero_pref.append(zero_pref[-1] + (1 if wn == 0 else 0))
    structure = (levels, [_form_float(v) for v in levels],
                 bounds_wn, zero_pref)
    if cache is not None:
        if len(cache) >= 8192:
            cache.clear()
        cache[u] = structure
    return structure


def _level_position(levels, level_keys, x):
    """(count of levels <= x, whether x equals a level), exact.
    Float bisection chooses the starting point (round6); exact
    comparisons adjust it, so the result is exact for any
    starting point in range."""
    kx = _form_float(x)
    pos = bisect_right(level_keys, kx) if kx == kx else 0
    # Round8: keep the last exact comparison so the equality
    # test does not repeat it.  cmp_prev is _form_cmp of
    # levels[pos-1] against x whenever pos > 0 at the end:
    # the downward loop leaves it <= 0 for the surviving
    # pos-1, and each upward step stores the <= 0 comparison
    # for the level just passed.
    cmp_prev = None
    while pos > 0:
        cmp_prev = _form_cmp(levels[pos - 1], x)
        if cmp_prev <= 0:
            break
        pos -= 1
        cmp_prev = None
    while pos < len(levels):
        c = _form_cmp(levels[pos], x)
        if c > 0:
            break
        pos += 1
        cmp_prev = c
    return pos, cmp_prev == 0


def _covered_at_exact(contours, axis_y, a, b, la, lb, u,
                      _ctx=None):
    """Material predicate P(u) at rational u, exact: open segment
    between the two boundary values lies in nonzero-winding
    material, a a lower and b an upper winding-layer boundary.

    Round7 form, identical predicate to round6: with the cached
    scanline structure, pref[count_atmost(x)] is bounds_wn[g]
    for g = #levels <= x, and pref[count_below(x)] is the same
    unless x equals a level, when it is bounds_wn[g-1].  Hence
    the layer-boundary conditions require va and vb to equal
    crossing levels with winding magnitude increasing above va
    and decreasing above vb.  The level intervals overlapping
    (va, vb) with positive length are exactly bounds_wn indices
    #levels<=va .. #levels<vb, so the no-zero-winding condition
    is a zero_pref range query.  Equivalence with the round6
    predicate is asserted in test_k04_round7.py."""
    va = _edge_value_exact(a, axis_y, la[0], la[1], u, _ctx=_ctx)
    vb = _edge_value_exact(b, axis_y, lb[0], lb[1], u, _ctx=_ctx)
    if _form_cmp(vb, va) <= 0:
        return False
    ctx = _ctx if _ctx is not None else _curve_ctx(contours, axis_y)
    levels, level_keys, bounds_wn, zero_pref = \
        _scanline_structure(ctx, u)
    ga, eq_a = _level_position(levels, level_keys, va)
    if not eq_a or not abs(bounds_wn[ga]) > abs(bounds_wn[ga - 1]):
        return False
    gb, eq_b = _level_position(levels, level_keys, vb)
    if not eq_b or not abs(bounds_wn[gb - 1]) > abs(bounds_wn[gb]):
        return False
    # Intervals bounds_wn[ga .. gb-1] overlap (va, vb): ga is
    # #levels <= va (interval above va) and gb-1 is #levels < vb
    # (vb equals levels[gb-1], so the interval below vb).
    return zero_pref[gb] - zero_pref[ga] == 0

def _coverage_curve(contours, a, b, axis_y, decision=False,
                    _ctx=None):
    """Certified material coverage of pair (a,b) on the true
    quadratic outline (spec 3.6.1 item 5, K04 round3).

    decision='margin' returns True / False / None: coverage
    certified >= threshold+band, certified <= threshold-band,
    or certified inside the undetermined band (threshold
    1/2-10^-9, band +-10^-10 of the overlap), refining
    critical intervals until one holds.  decision=True returns
    the >= threshold verdict.  decision=False returns the
    certified interval midpoint as a float, refined to width
    <= 10^-12 of the overlap.  A straddle remaining at the
    refinement floor (overlap/2^140, i.e. coverage within that
    width of a band edge) returns None for 'margin' instead of
    guessing."""
    lo = Fraction(max(a['lo'], b['lo']))
    hi = Fraction(min(a['hi'], b['hi']))
    if hi <= lo:
        return False if decision else 0.0
    overlap = hi - lo
    la = _edge_line(a, axis_y)
    lb = _edge_line(b, axis_y)
    ctx = _ctx if _ctx is not None else _curve_ctx(contours, axis_y)
    _pieces, _polys, axis_crits, _cache, _ranges = ctx
    # Crit sources are _CritLists (round6): point crits are
    # bisected to [lo, hi] (no refine state to preserve,
    # duplicates merge into the same cluster), interval crits
    # outside [lo, hi] record a refine debt instead of
    # refining (see _Crit), and in-range interval crits refine
    # as before.  The interval set entering clustering, and
    # the shared refine state after the check, are identical
    # to refining every crit on every check.
    sources = [axis_crits,
               _edge_crits(contours, axis_y, a, la[0], la[1],
                           _ctx=ctx),
               _edge_crits(contours, axis_y, b, lb[0], lb[1],
                           _ctx=ctx)]
    uc = None
    if la[0] != lb[0]:
        uc = (lb[1] - la[1]) / (la[0] - lb[0])
    thresh = overlap * (Fraction(1, 2) - Fraction(1, 10 ** 9))
    band = overlap * Fraction(1, 10 ** 10)
    sample_cache = {}
    eps = overlap / 2 ** 20
    while True:
        ivs = []
        for src in sources:
            pts = src.points
            i = bisect_left(pts, lo)
            j = bisect_right(pts, hi)
            _charge(24 * (j - i), 'curve coverage critical values')
            ivs.extend((p, p) for p in pts[i:j])
            if src.interval_order is not None \
                    and eps >= src.interval_max_width:
                # Round8 interval index.  eps >= W (the maximum
                # initial interval width; widths only shrink)
                # makes every debt update in this iteration
                # irrelevant: recording debt = eps >= width can
                # never change a later refine, since refine
                # applies min(eps', debt) and either eps' >=
                # width (no shrink either way) or eps' < width
                # <= debt (min is eps' either way).  Likewise
                # an in-range refine(eps) with eps >= width
                # shrinks only via a recorded debt < width.
                # So out-of-range crits need no visit at all,
                # and in-range crits are exactly the candidates
                # with initial lo in [lo - 2W, hi]: an
                # overlapping crit has initial lo <= current
                # lo <= hi and initial lo >= current lo - W
                # >= lo - 2W (current hi >= lo and current
                # width <= W).  Candidates are filtered
                # exactly, so the iv set is identical; the
                # only state difference from the full scan is
                # debt values >= width left unrecorded, which
                # the argument above shows cannot affect any
                # later lo/hi or verdict.  eps < W (tiny
                # overlap or deep refinement) falls back to
                # the full scan below, unchanged.
                width = src.interval_max_width
                i = bisect_left(src.interval_los, lo - 2 * width)
                j = bisect_right(src.interval_los, hi)
                _charge(24 * (j - i),
                        'curve coverage critical values')
                for cr in src.interval_order[i:j]:
                    if cr.hi < lo or cr.lo > hi:
                        continue
                    if cr.debt is not None \
                            and cr.debt < cr.hi - cr.lo:
                        clo, chi = cr.refine(eps)
                    else:
                        cr.debt = None
                        clo, chi = cr.lo, cr.hi
                    if chi < lo or clo > hi:
                        continue
                    ivs.append((clo if clo > lo else lo,
                                chi if chi < hi else hi))
                continue
            _charge(24 * len(src.intervals),
                    'curve coverage critical values')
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
        # Sort by float lo, verified exactly on adjacent pairs
        # with exact-sort fallback (round7, as in scanline
        # ordering): clusters are the union of the same interval
        # set either way.  Float keys only choose the order;
        # any exact inversion triggers the exact sort.
        try:
            ivs.sort(key=lambda iv: float(iv[0]))
            for k in range(len(ivs) - 1):
                if ivs[k + 1][0] < ivs[k][0]:
                    ivs.sort()
                    break
        except OverflowError:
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
            prev = chi    # clusters are disjoint and ascending
        if prev < hi:
            gaps.append((prev, hi))
        if decision is False:
            # The float midpoint return can depend on sampling
            # order, so keep the exact widest-first order.
            gaps.sort(key=lambda g: g[1] - g[0], reverse=True)
        else:
            # Margin/boolean verdicts are certified bounds:
            # sampling order cannot change the verdict (a
            # decided bound stays decided under further
            # sampling, and an undecided check samples every
            # gap before refining), so float widths may order
            # the gaps.  Round8 orders by float endpoint
            # difference instead of float exact width: still
            # only a sampling order, never a decision input.
            # Overflow falls back to exact widths.
            try:
                gaps.sort(key=lambda g: float(g[1]) - float(g[0]),
                          reverse=True)
            except OverflowError:
                gaps.sort(key=lambda g: g[1] - g[0], reverse=True)
        lower = Fraction(0)
        remaining = overlap - cluster_width
        verdict = None
        _charge(len(gaps) * max(4, len(_pieces) // 12),
                'curve coverage samples')
        for glo, ghi in gaps:
            upper = lower + remaining + cluster_width
            verdict = _coverage_verdict(decision, lower, upper,
                                        thresh, band, overlap)
            if verdict is not _UNDECIDED:
                break
            u = (glo + ghi) / 2
            ok = sample_cache.get(u)
            if ok is None:
                ok = _covered_at_exact(contours, axis_y, a, b,
                                       la, lb, u, _ctx=ctx)
                sample_cache[u] = ok
            width = ghi - glo
            remaining -= width
            if ok:
                lower += width
        else:
            upper = lower + cluster_width
            verdict = _coverage_verdict(decision, lower, upper,
                                        thresh, band, overlap)
        if verdict is not _UNDECIDED:
            return verdict
        if eps <= overlap / 2 ** 140:
            # Refinement floor: coverage is within the remaining
            # interval width of a decision boundary.  Report
            # undetermined for 'margin' rather than guessing.
            if decision == 'margin':
                return None
            if decision is True:
                return upper >= thresh
            return float((lower + upper) / 2 / overlap)
        eps /= 2 ** 20


class _Undecided:
    pass


_UNDECIDED = _Undecided()


def _coverage_verdict(decision, lower, upper, thresh, band,
                      overlap):
    if decision == 'margin':
        if lower >= thresh + band:
            return True
        if upper <= thresh - band:
            return False
        if lower > thresh - band and upper < thresh + band:
            return None
        return _UNDECIDED
    if decision is True:
        if lower >= thresh:
            return True
        if upper < thresh:
            return False
        return _UNDECIDED
    if upper - lower <= overlap * Fraction(1, 10 ** 12):
        return float((lower + upper) / 2 / overlap)
    return _UNDECIDED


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
    key = (axis, _norm(contours))
    hit = _MAT_CACHE.get(key)
    if hit is not None:
        _segs_hit, _crit_hit = hit
        _charge_once(('mat-ctx', key),
                     len(_segs_hit) * (len(_segs_hit) - 1) // 2
                     + 4 * len(_crit_hit), 'material context')
        return hit
    _mark_charged(('mat-ctx', key))
    segs = _segs_uv(contours, axis)
    # crit: u -> set of v at which classification can change there
    # (vertex v / segment-intersection v).  _coverage_exact keeps
    # only crit whose v lies between the pair's boundary values at
    # that u: an event outside the band cannot change the material
    # predicate (winding inside the band changes only by a crossing
    # entering/leaving through a boundary or swapping order inside).
    crit = {}
    for (u1, v1), (u2, v2) in segs:
        crit.setdefault(u1, set()).add(v1)
        crit.setdefault(u2, set()).add(v2)
    # Float bboxes prune clearly-disjoint pairs; pairs whose
    # float bboxes are within eps still get the exact check, so
    # pruning never drops an intersecting pair (round3 perf).
    bbs = [(float(min(u1, u2)), float(max(u1, u2)),
            float(min(v1, v2)), float(max(v1, v2)))
           for (u1, v1), (u2, v2) in segs]
    bb_scale = max([1.0] + [abs(x) for bb in bbs for x in bb])
    bb_eps = bb_scale * 1e-12
    for i in range(len(segs)):
        _charge(len(segs) - 1 - i, 'material context pairs')
        (u1, v1), (u2, v2) = segs[i]
        bi = bbs[i]
        for j in range(i + 1, len(segs)):
            bj = bbs[j]
            if bi[1] < bj[0] - bb_eps or bj[1] < bi[0] - bb_eps \
                    or bi[3] < bj[2] - bb_eps \
                    or bj[3] < bi[2] - bb_eps:
                continue
            (u3, v3), (u4, v4) = segs[j]
            if max(u1, u2) < min(u3, u4) or max(u3, u4) < min(u1, u2) \
                    or max(v1, v2) < min(v3, v4) \
                    or max(v3, v4) < min(v1, v2):
                continue    # bbox-disjoint: cannot intersect (exact)
            if u1.denominator == u2.denominator == v1.denominator \
                    == v2.denominator == u3.denominator \
                    == u4.denominator == v3.denominator \
                    == v4.denominator == 1:
                # Integer form (round3): same rational
                # intersection, one Fraction construction per
                # coordinate instead of Fraction t/s arithmetic.
                iu1, iv1, iu2, iv2 = (u1.numerator, v1.numerator,
                                      u2.numerator, v2.numerator)
                iu3, iv3, iu4, iv4 = (u3.numerator, v3.numerator,
                                      u4.numerator, v4.numerator)
                den = (iu2 - iu1) * (iv4 - iv3) \
                    - (iv2 - iv1) * (iu4 - iu3)
                if den == 0:
                    continue
                tn = (iu3 - iu1) * (iv4 - iv3) \
                    - (iv3 - iv1) * (iu4 - iu3)
                sn = (iu3 - iu1) * (iv2 - iv1) \
                    - (iv3 - iv1) * (iu2 - iu1)
                if den < 0:
                    den, tn, sn = -den, -tn, -sn
                if 0 <= tn <= den and 0 <= sn <= den:
                    crit.setdefault(
                        Fraction(iu1 * den + tn * (iu2 - iu1), den),
                        set()).add(
                        Fraction(iv1 * den + tn * (iv2 - iv1), den))
                continue
            den = (u2 - u1) * (v4 - v3) - (v2 - v1) * (u4 - u3)
            if den == 0:
                continue
            t = ((u3 - u1) * (v4 - v3) - (v3 - v1) * (u4 - u3)) / den
            s_ = ((u3 - u1) * (v2 - v1) - (v3 - v1) * (u2 - u1)) / den
            if 0 <= t <= 1 and 0 <= s_ <= 1:
                crit.setdefault(u1 + t * (u2 - u1), set()).add(
                    v1 + t * (v2 - v1))
    _charge(4 * len(crit), 'material context')
    if len(_MAT_CACHE) >= 256:
        _MAT_CACHE.clear()
    _MAT_CACHE[key] = (segs, crit)
    return segs, crit

def _scanline_ok(segs, u, va, vb):
    """Material predicate at one scanline u (polygonal, exact).

    Same semantics as the former per-subinterval _winding sampling:
    every open subinterval of (va, vb) split at segment-crossing v
    values has nonzero winding, |wn| grows crossing va upward and
    shrinks crossing vb upward.  Computed by one sweep: moving the
    sample point upward across a segment that strictly crosses the
    scanline changes winding by sign(du) of that segment (u is a
    critical-interval midpoint, hence equal to no vertex u, so every
    winding change is at such a crossing).  Prefix sums + bisect
    give each subinterval winding in O(log S) instead of O(S)."""
    if vb <= va:
        return False
    crossings = []
    for (u1, v1), (u2, v2) in segs:
        if (u1 - u) * (u2 - u) < 0:
            crossings.append((v1 + (v2 - v1) * (u - u1) / (u2 - u1),
                              1 if u2 > u1 else -1))
    crossings.sort()
    cvs = [v for v, _d in crossings]
    pref = [0]
    for _v, d in crossings:
        pref.append(pref[-1] + d)
    # winding just below x / just above x
    def wn_below(x):
        return pref[bisect_left(cvs, x)]
    def wn_above(x):
        return pref[bisect_right(cvs, x)]
    vs = sorted({va, vb} | {v for v in cvs if va < v < vb})
    # subinterval (vs[i], vs[i+1]) winding = wn_above(vs[i])
    if any(wn_above(vs[i]) == 0 for i in range(len(vs) - 1)):
        return False
    return abs(wn_above(va)) > abs(wn_below(va)) and \
        abs(wn_above(vs[-2])) > abs(wn_above(vb))


_SEGS_FLOAT_CACHE = {}

def _int_coord(x):
    """Exact int value of an integral coordinate, else None.
    Floats are accepted only when integral and within the
    exactly-representable range, so int(x) is the exact value
    the former Fraction arithmetic would have used (round4)."""
    if type(x) is int:
        return x
    if type(x) is Fraction:
        return x.numerator if x.denominator == 1 else None
    if type(x) is float and x.is_integer() and abs(x) <= 2 ** 53:
        return int(x)
    return None


def _line_key(u1, v1, u2, v2):
    """Normalised (A, B, C) with A*u + B*v = C for the line
    through two integral points, or None for a degenerate
    (single-point) line.  Two non-degenerate integral segments
    are collinear (both endpoints of each on the other's line,
    the former exact test) iff their keys are equal (round4)."""
    a = v1 - v2
    b = u2 - u1
    if a == 0 and b == 0:
        return None
    g = gcd(a, b)
    a //= g
    b //= g
    c = a * u1 + b * v1
    if a < 0 or (a == 0 and b < 0):
        a, b, c = -a, -b, -c
    return (a, b, c)


def _boundary_line_key(line):
    ints = [_int_coord(x) for x in line]
    if any(x is None for x in ints):
        return None
    return _line_key(*ints)


def _segs_float(segs):
    hit = _SEGS_FLOAT_CACHE.get(id(segs))
    if hit is not None and hit[0] is segs:
        return hit[1], hit[2], hit[3], hit[4]
    # Flat (minu, maxu, u1, v1, slope, sign, idx): crossing v is
    # v1 + slope*(u-u1) with slope precomputed once.  The float
    # error stays bounded by ~|dv|*2^-52 (slope rounding times
    # |u-u1| <= |du|), far below the eps gap check in
    # _scanline_ok_float, so verdicts are unchanged (round3).
    # seg_line_keys[idx] is the segment's normalised integral
    # line key (or None), for the snap collinearity test.
    sf = []
    seg_line_keys = []
    scale = 1.0
    for idx, ((u1, v1), (u2, v2)) in enumerate(segs):
        fu1, fv1, fu2, fv2 = float(u1), float(v1), float(u2), float(v2)
        scale = max(scale, abs(fu1), abs(fv1), abs(fu2), abs(fv2))
        slope = (fv2 - fv1) / (fu2 - fu1) if fu2 != fu1 else 0.0
        sf.append((min(fu1, fu2), max(fu1, fu2), fu1, fv1, slope,
                   1 if fu2 > fu1 else -1, idx))
        ints = [_int_coord(x) for x in (u1, v1, u2, v2)]
        seg_line_keys.append(
            None if any(x is None for x in ints)
            else _line_key(*ints))
    if len(_SEGS_FLOAT_CACHE) >= 64:
        _SEGS_FLOAT_CACHE.clear()
    # Per-scanline raw crossings cache: interval midpoints
    # repeat across candidate pairs of one outline, and the
    # raw crossing list depends only on (segs, u) (round3).
    _SEGS_FLOAT_CACHE[id(segs)] = (segs, sf, scale, {},
                                   seg_line_keys)
    return sf, scale, _SEGS_FLOAT_CACHE[id(segs)][3], seg_line_keys


def _edge_v_float(edge, axis, u):
    (x1, y1), (x2, y2) = edge['p'][:2], edge['q'][:2]
    if axis == 'Y':
        u1, v1, u2, v2 = x1, y1, x2, y2
    else:
        u1, v1, u2, v2 = y1, x1, y2, x2
    if u2 == u1:
        return (v1 + v2) / 2
    return v1 + (v2 - v1) * (u - u1) / (u2 - u1)


def _collinear(segs, seg_line_keys, line_keys, lines, idx, which):
    """Exact segment-on-boundary-line test: normalised line-key
    equality when both sides are integral and non-degenerate,
    otherwise the former endpoint-on-line Fraction test."""
    if line_keys is not None and seg_line_keys is not None:
        lk = line_keys[which]
        sk = seg_line_keys[idx]
        if lk is not None and sk is not None:
            return lk == sk
    lu1, lv1, lu2, lv2 = lines[which]
    (su1, sv1), (su2, sv2) = segs[idx]
    return (lu2 - lu1) * (sv1 - lv1) == (su1 - lu1) * (lv2 - lv1) \
        and (lu2 - lu1) * (sv2 - lv1) == (su2 - lu1) * (lv2 - lv1)


def _scanline_ok_float(segs_f, segs, scale, u, va, vb, lines,
                       cross_cache=None, line_keys=None,
                       seg_line_keys=None):
    """Float scanline predicate, or None when too close to a
    boundary to trust float ordering (caller falls back to exact).
    Integer coordinates bound the float error in each crossing v
    below ~1e-6 at int16 scale (slope <= 65534, u float error
    <= 1e-11); eps is two orders above that, scaled for larger
    direct-API coordinates.  When every relevant gap exceeds eps,
    float order equals exact order and the verdict is exact."""
    eps = max(1e-4, scale * 1e-9)
    if vb - va <= eps:
        return None
    cached = cross_cache.get(u) if cross_cache is not None else None
    if cached is None:
        raw = sorted([(v1 + slope * (u - u1), sign, idx)
                      for minu, maxu, u1, v1, slope, sign, idx
                      in segs_f if minu < u < maxu])
        cvs_raw = [v for v, _sign, _idx in raw]
        # Prefix winding sums, zero-prefix positions and
        # small-gap positions depend only on (segs, u, eps);
        # caching them with the crossings makes repeat queries
        # O(log n + near-boundary crossings) instead of
        # rebuilding crossings/cvs/pref per query (round4).
        pref = [0]
        for _v, d, _idx in raw:
            pref.append(pref[-1] + d)
        zero_idx = [i for i, p in enumerate(pref) if p == 0]
        small_gaps = [k for k in range(len(cvs_raw) - 1)
                      if cvs_raw[k + 1] - cvs_raw[k] <= eps]
        cached = (raw, cvs_raw, pref, zero_idx, small_gaps, eps)
        if cross_cache is not None:
            if len(cross_cache) >= 16384:
                cross_cache.clear()
            cross_cache[u] = cached
    raw, cvs_raw, pref, zero_idx, small_gaps, eps_cached = cached
    if vb - va > 2 * eps and eps_cached == eps:
        # Fast path (round4): the eps-neighbourhoods of va and
        # vb are disjoint, so every near crossing snaps to its
        # own boundary (or the verdict is None) and the snapped
        # index ranges are exactly the near ranges: crossings
        # before the va range are < va-eps, after it > va+eps,
        # and likewise for vb.  Interior crossings (between
        # the ranges) keep their raw values, so the former
        # small-gap scan is a lookup in small_gaps and the
        # zero-winding scan a lookup in zero_idx; check order
        # (snap, then gap -> None, then zero -> False) and the
        # final comparison are the former ones verbatim.
        i_va_lo = bisect_left(cvs_raw, va - eps)
        i_va_hi = bisect_right(cvs_raw, va + eps, i_va_lo)
        i_vb_lo = bisect_left(cvs_raw, vb - eps, i_va_hi)
        i_vb_hi = bisect_right(cvs_raw, vb + eps, i_vb_lo)
        lk_a = line_keys[0] if line_keys is not None else None
        lk_b = line_keys[1] if line_keys is not None else None
        for k in range(i_va_lo, i_va_hi):
            if lk_a is not None and seg_line_keys is not None \
                    and (sk := seg_line_keys[raw[k][2]]) is not None:
                if sk != lk_a:
                    return None
            elif not _collinear(segs, seg_line_keys, line_keys,
                                lines, raw[k][2], 0):
                return None
        for k in range(i_vb_lo, i_vb_hi):
            if lk_b is not None and seg_line_keys is not None \
                    and (sk := seg_line_keys[raw[k][2]]) is not None:
                if sk != lk_b:
                    return None
            elif not _collinear(segs, seg_line_keys, line_keys,
                                lines, raw[k][2], 1):
                return None
        gi = bisect_left(small_gaps, i_va_hi)
        if gi < len(small_gaps) and small_gaps[gi] <= i_vb_lo - 2:
            return None
        zi = bisect_left(zero_idx, i_va_hi)
        if zi < len(zero_idx) and zero_idx[zi] <= i_vb_lo:
            return False
        last = pref[i_vb_lo] if i_vb_lo > i_va_hi else pref[i_va_hi]
        return abs(pref[i_va_hi]) > abs(pref[i_va_lo]) and \
            abs(last) > abs(pref[i_vb_hi])
    crossings = [(v, sign) for v, sign, _idx in raw]
    # The candidate edges themselves cross at exactly va/vb.
    # Snap crossings of segments collinear with a boundary line
    # (exact integer test) to the boundary; any other crossing
    # that close is genuinely ambiguous in float.  Only
    # crossings within eps of a boundary need the test, located
    # by bisect on the sorted raw values (round3).
    near = set()
    for bound in (va, vb):
        near.update(range(bisect_left(cvs_raw, bound - eps),
                          bisect_right(cvs_raw, bound + eps)))
    for k in near:
        v, sign, idx = raw[k]
        for (lu1, lv1, lu2, lv2), bound in zip(lines, (va, vb)):
            if abs(v - bound) <= eps:
                (su1, sv1), (su2, sv2) = segs[idx]
                if (lu2 - lu1) * (sv1 - lv1) == (su1 - lu1) * (lv2 - lv1) \
                        and (lu2 - lu1) * (sv2 - lv1) == \
                        (su2 - lu1) * (lv2 - lv1):
                    crossings[k] = (bound, sign)
                    break
                return None
    # Index arithmetic on the sorted crossings (round3): the
    # winding above a level is the prefix sum up to its last
    # crossing index; inside levels are the index range
    # (va, vb).  Identical verdict to the former vs-list form.
    # pref is the cached prefix sum of the raw signs, which
    # snapping does not change.
    cvs = [v for v, _d in crossings]
    i_va_lo = bisect_left(cvs, va)
    i_va_hi = bisect_right(cvs, va)
    i_vb_lo = bisect_left(cvs, vb)
    i_vb_hi = bisect_right(cvs, vb)
    for k in range(i_va_hi, i_vb_lo - 1):
        if cvs[k + 1] - cvs[k] <= eps:
            return None
    if pref[i_va_hi] == 0:
        return False
    for k in range(i_va_hi, i_vb_lo):
        if pref[k + 1] == 0:
            return False
    last = pref[i_vb_lo] if i_vb_lo > i_va_hi else pref[i_va_hi]
    return abs(pref[i_va_hi]) > abs(pref[i_va_lo]) and \
        abs(last) > abs(pref[i_vb_hi])


_CRIT_FLOAT_CACHE = {}

def _crit_float(crit_all):
    """Parallel (ufs, vf_mins, vf_maxs, u_vs) lists sorted by
    uf, cached.  Parallel lists let the crit filter zip-slice
    in C instead of unpacking a 5-tuple per crit (round4);
    contents and order are the former lst entries verbatim."""
    hit = _CRIT_FLOAT_CACHE.get(id(crit_all))
    if hit is not None and hit[0] is crit_all:
        return hit[1]
    lst = []
    for u, vs in crit_all.items():
        vfs = [float(v) for v in vs]
        lst.append((float(u), min(vfs), max(vfs), (u, vs)))
    lst.sort(key=lambda e: e[0])
    cols = tuple(list(col) for col in zip(*lst)) if lst \
        else ([], [], [], [])
    if len(_CRIT_FLOAT_CACHE) >= 64:
        _CRIT_FLOAT_CACHE.clear()
    _CRIT_FLOAT_CACHE[id(crit_all)] = (crit_all, cols)
    return cols


def _coverage_ctx(contours, axis):
    segs, crit_all = _mat_ctx(contours, axis)
    segs_f, scale, cross_cache, seg_line_keys = _segs_float(segs)
    return (segs, crit_all, segs_f, scale, cross_cache,
            seg_line_keys)


def _coverage_exact(contours, a, b, axis, decision=False,
                    _ctx=None):
    """Exact polygonal coverage; decision=True returns only the
    >= 1/2 - 10^-9 verdict, processing critical intervals widest
    first and stopping once covered (or uncovered) measure alone
    settles it.  Interval order cannot change the sum, so the
    verdict is identical to evaluating every interval."""
    lo = Fraction(max(a['lo'], b['lo'])); hi = Fraction(min(a['hi'], b['hi']))
    if hi <= lo:
        return False if decision else Fraction(0)
    # _ctx (round4): a _coverage_ctx for this outline+axis,
    # built once by _pair_edges instead of re-deriving the
    # cache keys (_norm + hash) for every candidate pair.
    if _ctx is None:
        _ctx = _coverage_ctx(contours, axis)
    segs, crit_all, segs_f, scale, cross_cache, \
        seg_line_keys = _ctx
    def _line_uv(edge):
        (x1, y1), (x2, y2) = edge['p'][:2], edge['q'][:2]
        return (x1, y1, x2, y2) if axis == 'Y' else (y1, x1, y2, x2)
    lines = (_line_uv(a), _line_uv(b))
    line_keys = (_boundary_line_key(lines[0]),
                 _boundary_line_key(lines[1]))
    # Integer coefficients for the exact crit-filter fallback:
    # for a boundary line (u1,v1)-(u2,v2) with du=u2-u1 != 0,
    # v_line(u) = (dv*un + c*ud)/(du*ud) where u=un/ud,
    # dv=v2-v1, c=v1*du-dv*u1; for du == 0 the line value is
    # the constant (v1+v2)/2.  Sign(v - v_line(u)) is then an
    # integer cross product, no Fraction construction (round4).
    coeffs = []
    for line in lines:
        ints = [_int_coord(x) for x in line]
        if any(x is None for x in ints):
            coeffs = None
            break
        u1, v1, u2, v2 = ints
        du, dv = u2 - u1, v2 - v1
        coeffs.append((du, v1 + v2, 0) if du == 0
                      else (du, dv, v1 * du - dv * u1))
    if coeffs is not None:
        (du_a, dv_a, c_a), (du_b, dv_b, c_b) = coeffs

        def _between(u, vs):
            # any v in vs with min(va,vb) <= v <= max(va,vb),
            # i.e. v-va and v-vb of opposite sign or zero.
            un, ud = u.numerator, u.denominator
            for v in vs:
                vn, vd = v.numerator, v.denominator
                if du_a == 0:
                    sa = 2 * vn - dv_a * vd
                else:
                    d = vn * du_a * ud - vd * (dv_a * un + c_a * ud)
                    sa = d if du_a > 0 else -d
                if du_b == 0:
                    sb = 2 * vn - dv_b * vd
                else:
                    d = vn * du_b * ud - vd * (dv_b * un + c_b * ud)
                    sb = d if du_b > 0 else -d
                if sa == 0 or sb == 0 or (sa > 0) != (sb > 0):
                    return True
            return False
    # boundary lines as alpha*u+beta (float) for the crit filter
    def _alpha_beta(line):
        u1, v1, u2, v2 = line
        if u2 == u1:
            return 0.0, (v1 + v2) / 2
        alpha = (v2 - v1) / (u2 - u1)
        return alpha, v1 - alpha * u1
    (aa, ab), (ba, bb) = (_alpha_beta(lines[0]), _alpha_beta(lines[1]))
    margin = max(1e-3, scale * 1e-8)
    ufs, vf_mins, vf_maxs, u_vs = _crit_float(crit_all)
    lo_f, hi_f = float(lo), float(hi)
    i0 = bisect_right(ufs, lo_f)
    i1 = bisect_left(ufs, hi_f)
    _charge(6 * max(0, i1 - i0),
            'polygonal coverage critical values')
    # The float slice already bounds uf to (lo_f, hi_f); exact
    # lo<u<hi can only fail within float rounding of the ends,
    # so the Fraction comparison is needed only there (round3).
    # Kept crits arrive in float order (the slice is sorted),
    # so keep_us/keep_fs are built already float-sorted: no
    # Fraction set, no float(u) reconversion and no re-sort
    # (round4).  small_gap tracks the former adjacent-gap
    # test incrementally over exactly the kept sequence.
    eps_u = scale * 1e-12
    keep_us = [lo]
    keep_fs = [lo_f]
    keep_u_append = keep_us.append
    keep_f_append = keep_fs.append
    prev_f = lo_f
    small_gap = False
    for uf, vf_min, vf_max, (u, vs) in zip(
            ufs[i0:i1], vf_mins[i0:i1], vf_maxs[i0:i1],
            u_vs[i0:i1]):
        if (uf <= lo_f + eps_u or uf >= hi_f - eps_u) \
                and not lo < u < hi:
            continue
        vaf = aa * uf + ab
        vbf = ba * uf + bb
        if vaf <= vbf:
            vlo_f, vhi_f = vaf, vbf
        else:
            vlo_f, vhi_f = vbf, vaf
        # v-range form of the former per-v float filter: all v
        # strictly inside (with margin) keeps the crit, all v
        # outside the margin band drops it, anything else falls
        # to the exact check below (round3, same verdict).
        if vf_max < vlo_f - margin or vf_min > vhi_f + margin:
            continue
        if not (vlo_f + margin < vf_min
                and vf_max < vhi_f - margin):
            if coeffs is not None:
                if not _between(u, vs):
                    continue
            else:
                va, vb = _edge_v_at(a, axis, u), \
                    _edge_v_at(b, axis, u)
                vlo, vhi = (va, vb) if va <= vb else (vb, va)
                if not any(vlo <= v <= vhi for v in vs):
                    continue
        if uf - prev_f <= eps_u:
            small_gap = True
        prev_f = uf
        keep_u_append(u)
        keep_f_append(uf)
    if hi_f - prev_f <= eps_u:
        small_gap = True
    keep_u_append(hi)
    keep_f_append(hi_f)
    # va == vb crossing of the two boundary lines.
    # va(u)-vb(u) linear in u (constant if a line is u-constant);
    # solve via values at lo/hi when signs differ.  Float values
    # clearly of one sign (margin >> rounding) skip the exact
    # evaluation; near-zero or sign-changing cases are exact.
    da_lo_f = (aa - ba) * lo_f + (ab - bb)
    da_hi_f = (aa - ba) * hi_f + (ab - bb)
    if not ((da_lo_f > eps_u and da_hi_f > eps_u)
            or (da_lo_f < -eps_u and da_hi_f < -eps_u)):
        da_lo = _edge_v_at(a, axis, lo) - _edge_v_at(b, axis, lo)
        da_hi = _edge_v_at(a, axis, hi) - _edge_v_at(b, axis, hi)
        if da_lo != 0 and da_hi != 0 \
                and (da_lo > 0) != (da_hi > 0):
            uc = lo + (hi - lo) * da_lo / (da_lo - da_hi)
            ucf = float(uc)
            pos = bisect_left(keep_fs, ucf)
            # Former set semantics: an exact duplicate of a
            # kept crit (necessarily at the same float value,
            # hence in the equal-float run around pos) or of
            # lo/hi (excluded here, uc is strictly inside)
            # adds nothing.
            dup = False
            k = pos
            while k < len(keep_fs) and keep_fs[k] == ucf:
                if keep_us[k] == uc:
                    dup = True
                    break
                k += 1
            k = pos - 1
            while not dup and k >= 0 and keep_fs[k] == ucf:
                if keep_us[k] == uc:
                    dup = True
                k -= 1
            if not dup:
                if pos > 0 and ucf - keep_fs[pos - 1] <= eps_u:
                    small_gap = True
                if pos < len(keep_fs) \
                        and keep_fs[pos] - ucf <= eps_u:
                    small_gap = True
                keep_us.insert(pos, uc)
                keep_fs.insert(pos, ucf)
        # da_lo == 0 / da_hi == 0 formerly added lo / hi to
        # the keep set; both are already kept.
    # When every adjacent float gap exceeds eps_u (>> float
    # rounding of the exact values) the float order is the
    # exact order.  Otherwise fall back to the exact Fraction
    # sort (round3, result unchanged).  Kept crits are
    # distinct and strictly inside (lo, hi) and the crossing
    # was deduplicated, so consecutive bounds strictly
    # increase in either order.
    if small_gap:
        pairs = sorted(zip(keep_us, keep_fs))
        keep_us = [u for u, _f in pairs]
        keep_fs = [f for _u, f in pairs]
    # Decorated with negative float width so the decision
    # sort is a built-in tuple sort, no per-interval key
    # lambda (round4); equal widths order by exact bounds,
    # which cannot change the sum or the verdict.
    intervals = [(-(f_hi - f_lo), u_lo, u_hi, f_lo, f_hi)
                 for u_lo, u_hi, f_lo, f_hi in zip(
                     keep_us, keep_us[1:], keep_fs, keep_fs[1:])]
    if decision:
        # Widest first by float width: interval order cannot
        # change the exact sum or the early-exit verdict.
        intervals.sort()
    total = hi - lo
    thresh = total * (Fraction(1, 2) - Fraction(1, 10 ** 9))
    # Float covered/uncovered sums settle the decision when
    # they clear the threshold by margin_f, a bound >1000x the
    # accumulated float error (each width and the threshold
    # err by ~scale*2^-52, summed over the intervals).  Near
    # the threshold the exact Fraction sums are materialised
    # from the stored interval bounds and maintained exactly
    # from then on, so the verdict is unchanged (round3).
    _charge(len(intervals) * max(4, len(segs) // 5),
            'polygonal coverage samples')
    margin_f = scale * (len(intervals) + 10) * 1e-12
    thresh_f = float(thresh)
    rest_f = float(total - thresh)
    covered_f = uncovered_f = 0.0
    covered_ivs, uncovered_ivs = [], []
    exact = None        # [covered, uncovered] Fractions
    for _neg_w, u_lo, u_hi, lo_f2, hi_f2 in intervals:
        # Float midpoint when the interval is wide enough that
        # rounding cannot leave it (classification is constant
        # inside); exact midpoint for narrow intervals and for
        # the exact fallback (round3).
        if hi_f2 - lo_f2 > 4 * eps_u:
            uf = (lo_f2 + hi_f2) / 2
        else:
            uf = float((u_lo + u_hi) / 2)
        ok = _scanline_ok_float(
            segs_f, segs, scale, uf,
            aa * uf + ab, ba * uf + bb, lines, cross_cache,
            line_keys, seg_line_keys)
        if ok is None:
            # compiler182 (AT-20): the exact Fraction scanline
            # fallback is O(len(segs)) with a large constant
            # (measured ~59ms at 4000 segments, ~36 budget
            # units per segment at the compiler178-d heavy-call
            # calibration of ~2.44M units/s) and was previously
            # uncharged, so a dense zigzag outline (every
            # interval falling back to exact) ran for >360s
            # without tripping TH075.  Charge it per segment;
            # float-settled outlines are unaffected.
            _charge(64 * len(segs),
                    'polygonal coverage exact scanline')
            u = (u_lo + u_hi) / 2
            va, vb = _edge_v_at(a, axis, u), _edge_v_at(b, axis, u)
            ok = _scanline_ok(segs, u, va, vb)
        if ok:
            covered_f += hi_f2 - lo_f2
            covered_ivs.append((u_lo, u_hi))
        else:
            uncovered_f += hi_f2 - lo_f2
            uncovered_ivs.append((u_lo, u_hi))
        if decision:
            if exact is None:
                if covered_f >= thresh_f + 2 * margin_f:
                    return True
                if uncovered_f > rest_f + 2 * margin_f:
                    return False
                if covered_f < thresh_f - 2 * margin_f \
                        and uncovered_f <= rest_f - 2 * margin_f:
                    continue
                exact = [sum((x[1] - x[0] for x in covered_ivs),
                             Fraction(0)),
                         sum((x[1] - x[0] for x in uncovered_ivs),
                             Fraction(0))]
            else:
                if ok:
                    exact[0] += u_hi - u_lo
                else:
                    exact[1] += u_hi - u_lo
            if exact[0] >= thresh:
                return True
            if exact[1] > total - thresh:
                return False
    if decision:
        if exact is None:
            exact = [sum((x[1] - x[0] for x in covered_ivs),
                         Fraction(0)),
                     Fraction(0)]
        return exact[0] >= thresh
    return sum((x[1] - x[0] for x in covered_ivs),
               Fraction(0)) / total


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
    _validate_contours(contours)
    with _work_scope(contours, 'material_coverage'):
        lo = Fraction(max(a['lo'], b['lo']))
        hi = Fraction(min(a['hi'], b['hi']))
        if hi <= lo:
            return Fraction(0)
        if _has_curve(contours):
            est = _coverage_curve(contours, a, b, axis == 'Y')
            return Fraction(round(est * 10 ** 9), 10 ** 9)
        return _coverage_exact(contours, a, b, axis)


# Spec 3.6.1 item 5 (K04 round3): curve coverage is a
# certified interval; coverage certified within 1e-10 of the
# 1/2-1e-9 threshold is undetermined, exactly 1/2 (symmetric
# outlines) is decided as covered.

def _material_ok(contours, a, b, axis, _curve=None,
                 _ctx_holder=None, _curve_ctx_holder=None):
    """True/False/None: material coverage >= 1/2 - 10^-9 of the
    projection overlap (spec 3.6.1 item 5).  Polygonal coverage is
    exact-rational, hence never undetermined.  Curve coverage is
    certified (_coverage_curve): within 1e-10 of the threshold
    the result is None (undetermined) and _pair_edges propagates
    it to TH067 only when it can change the selected pair.  Two
    degenerate (all-vertices-collinear) contours have no material
    to test and keep the legacy allowance; a single degenerate
    edge is still tested against the all-contour nonzero winding."""
    _charge(32, 'material check')
    if a['interior'] == 0 and b['interior'] == 0:
        return True
    # _curve/_ctx_holder (round4): _pair_edges computes the
    # curve flag once per outline and lazily builds one
    # coverage context per axis, instead of rescanning the
    # outline and re-deriving cache keys per candidate pair.
    # The holder lives only for that _pair_edges call.
    # _curve_ctx_holder (round6) does the same for the curve
    # context, threaded through _coverage_curve so per-check
    # and per-sample cache-key derivation disappears.
    if _curve is None:
        _curve = _has_curve(contours)
    if _curve:
        if _curve_ctx_holder is not None:
            if _curve_ctx_holder[0] is None:
                _curve_ctx_holder[0] = _curve_ctx(contours,
                                                  axis == 'Y')
            cov = _coverage_curve(contours, a, b, axis == 'Y',
                                  decision='margin',
                                  _ctx=_curve_ctx_holder[0])
        else:
            cov = _coverage_curve(contours, a, b, axis == 'Y',
                                  decision='margin')
        if cov is None or isinstance(cov, bool):
            return cov
        # Legacy float return (monkeypatched coverage in tests):
        # apply the undetermined band to the estimate.
        if abs(cov - (0.5 - 1e-9)) < 1e-10:
            return None
        return cov >= 0.5 - 1e-9
    if _ctx_holder is not None:
        if _ctx_holder[0] is None:
            _ctx_holder[0] = _coverage_ctx(contours, axis)
        return _coverage_exact(contours, a, b, axis,
                               decision=True, _ctx=_ctx_holder[0])
    return _coverage_exact(contours, a, b, axis, decision=True)


def _interval_union_measure(intervals):
    """Exact measure of the union of [lo, hi] Fraction intervals.
    Merged overlap is this union measure, never the sum of segment
    overlaps: overlapping segment pairs must not inflate ov beyond
    the projection span actually shared (spec 3.6.1 item 6)."""
    total = Fraction(0)
    cur_lo = cur_hi = None
    for lo, hi in sorted(intervals):
        if hi <= lo:
            continue
        if cur_lo is None:
            cur_lo, cur_hi = lo, hi
        elif lo <= cur_hi:
            cur_hi = max(cur_hi, hi)
        else:
            total += cur_hi - cur_lo
            cur_lo, cur_hi = lo, hi
    if cur_lo is not None:
        total += cur_hi - cur_lo
    return total


def _merge_pairs(pairs):
    """Merge pairs sharing both boundary coords into one physical
    stem/bar (spec 3.6.1 item 6, round-2 clarification): merging
    requires the same ordered contour pair (a.contour, b.contour)
    as well as identical coords.  Cross-contour pairs (outer/hole)
    therefore merge with their own split segments, but a pair from
    a different contour pair -- including a duplicate contour at
    the same coordinates -- never merges and stays a tie candidate.
    Within one contour pair, same-coordinate segment pairs are one
    candidate even when their projection intervals are disjoint
    (junction-split stem) or overlapping; constituents, section
    sets and branch pieces are unioned, lo/hi become the span, and
    ov is the union measure of the segment overlap intervals."""
    groups = {}
    order = []
    for a, b in pairs:
        k = (a['coord'], b['coord'], a.get('contour'), b.get('contour'))
        ov_lo = max(a['lo'], b['lo'])
        ov_hi = min(a['hi'], b['hi'])
        if k not in groups:
            groups[k] = [dict(a, pts=list(a['pts'])),
                         dict(b, pts=list(b['pts'])),
                         [(ov_lo, ov_hi)],
                         [(a.get('identity'), b.get('identity'))]]
            order.append(k)
        else:
            ga, gb, ivs, ids = groups[k]
            for g, e in ((ga, a), (gb, b)):
                g['pts'] = sorted(set(g['pts']) | set(e['pts']))
                g['lo'] = min(g['lo'], e['lo'])
                g['hi'] = max(g['hi'], e['hi'])
                g['section_id'] = g.get('section_id', frozenset()) | \
                    e.get('section_id', frozenset())
                pieces = list(g.get('curve_pieces', ()))
                for pc in e.get('curve_pieces', ()):
                    if pc not in pieces:
                        pieces.append(pc)
                g['curve_pieces'] = tuple(pieces)
            ivs.append((ov_lo, ov_hi))
            ids.append((a.get('identity'), b.get('identity')))
    out = []
    for k in order:
        a, b, ivs, ids = groups[k]
        ov = _interval_union_measure(ivs)
        for e in (a, b):
            e['ov'] = ov
            # Merged identity: the constituent segment identities,
            # in deterministic encounter order.  A single-segment
            # pair keeps its plain candidate identity.
            if len(ids) > 1:
                side = 0 if e is a else 1
                e['identity'] = ('merged', e['contour'],
                                 tuple(e['pts']), e['coord'],
                                 e['lo'], e['hi'], e['section_id'],
                                 tuple(i[side] for i in ids))
        out.append((a, b))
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
    # Precomputed constituent sets and a coord-sorted scan order
    # (stable, so eligible order is identical to sorting each
    # eligible list by coord) avoid rebuilding sets / re-sorting
    # per low edge (round3 perf, result unchanged).  Round7:
    # scan rows are precomputed tuples and each low edge starts
    # at the first coord above its own (bisect on the sorted
    # coords), so the coord <= a half of the scan and per-pair
    # dict lookups disappear; the eligible list is identical.
    rows = [(e['coord'], e['lo'], e['hi'], e['hi'] - e['lo'],
             e.get('section_id', frozenset()),
             frozenset(e['pts']), e) for e in edges]
    rows.sort(key=lambda r: r[0])
    coords = [r[0] for r in rows]
    curve = _has_curve(contours)
    ctx_holder = [None]
    curve_ctx_holder = [None]
    for a in edges:
        eligible = []
        a_pts = frozenset(a['pts'])
        a_sec = a.get('section_id', frozenset())
        a_lo, a_hi = a['lo'], a['hi']
        a_len = a_hi - a_lo
        _scan_start = bisect_right(coords, a['coord'])
        _charge(len(rows) - _scan_start, 'candidate pair scan')
        for _coord, b_lo, b_hi, b_len, b_sec, b_pts, b in \
                rows[_scan_start:]:
            if a_sec & b_sec:
                continue    # one boundary section cannot oppose itself
            if a_pts & b_pts:
                # Shared-vertex pair (spec 3.6.1 item 5, round 2):
                # the two boundaries meet at a constituent vertex,
                # so outer/inner are not independent edges (the
                # shared vertex would be SHP follower of both).
                # Not a candidate pair; it also does not block a
                # farther partner.  Candidate edges sharing a
                # corner vertex remain normal.
                continue
            ov = min(a_hi, b_hi) - max(a_lo, b_lo)
            if ov * 2 < min(a_len, b_len):
                continue
            eligible.append(b)
        i = 0
        while i < len(eligible):
            j = i
            while j < len(eligible) \
                    and eligible[j]['coord'] == eligible[i]['coord']:
                j += 1
            verdicts = [(b, _material_ok(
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
                # Undetermined at the nearest coord group: resolving
                # it either way could change this low edge's partner
                # set (or pre-empt a farther definite partner), so
                # the extraction is ambiguous (spec 3.6.1 item 5).
                # An undetermined edge whose constituents duplicate
                # a definite partner cannot change the result.
                raise AmbiguousSelector( 'AmbiguousSelectorExtraction: '
                           'material coverage undetermined within '
                           '(1/2-2e-9, 1/2); use '
                           'Contour[i].Extremes or raw_pt')
            if partners:
                for b in partners:
                    # Pair identity is the candidate-identity pair;
                    # constituent-identical pairs from different
                    # sections/branches stay distinct here and are
                    # collapsed only at selection (item 7).
                    found[(a.get('identity'), b.get('identity'))] = (a, b)
                break
            i = j
    return _merge_pairs(list(found.values()))


def _extract_stems_uncached(contours):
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

_EXTRACT_CACHE = {}

def _extract_cached(contours, axis):
    # Key includes the _coverage_curve function object so a
    # monkeypatched coverage (tests) cannot hit a stale entry.
    key = (axis, _norm(contours), _coverage_curve)
    hit = _EXTRACT_CACHE.get(key)
    if hit is None:
        hit = (_extract_stems_uncached(contours) if axis == 'X'
               else _extract_bars_uncached(contours))
        if len(_EXTRACT_CACHE) >= 256:
            _EXTRACT_CACHE.clear()
        _EXTRACT_CACHE[key] = hit
    return [(_copy_edge(a), _copy_edge(b)) for a, b in hit]


def extract_stems(contours):
    """Vertical pairs (see _extract_stems_uncached); cached."""
    _validate_contours(contours)
    with _work_scope(contours, 'extract_stems'):
        return _extract_cached(contours, 'X')


def _outer_inner(a, b, centre):
    """Outer = farther from bbox centre by mean coord; tie -> low
    edge (left/bottom), spec 3.6.1 item 8.  Exact Fractions."""
    if abs(a['coord'] - centre) >= abs(b['coord'] - centre):
        return a, b
    return b, a


def _member_pts(pair_ab, member, centre, axis):
    a, b = pair_ab
    outer, inner = _outer_inner(a, b, centre)
    table = {'Outer': outer, 'Inner': inner}
    if axis == 'X':
        table.update({'Left': a, 'Right': b})
    else:
        table.update({'Bottom': a, 'Top': b})
    return tuple(table[member]['pts'])


def _select_tied(cands, key, member, centre, axis, label, pos):
    """Order candidates by key; resolve the tied top group by the
    used part (spec 3.6.1 item 7, round 2): with member=None the
    whole pair is used, so distinct constituent pairs tie TH067.
    With a member, only that member's constituents are used; tied
    candidates agreeing on the member do not raise, and the caller
    must not use the returned pair's other side.  Constituent-
    identical candidates always collapse (first in deterministic
    extraction order wins)."""
    cands = sorted(cands, key=key)
    top = key(cands[0])
    tied = [c for c in cands if key(c) == top]
    if member is None:
        sigs = {(tuple(a['pts']), tuple(b['pts'])) for a, b in tied}
        ambiguous = len(sigs) > 1
    else:
        sigs = {_member_pts(c, member, centre, axis) for c in tied}
        ambiguous = len(sigs) > 1
    if ambiguous:
        raise AmbiguousSelector(
            f'AmbiguousSelectorExtraction {label} at {pos}; '
            'use Contour[i].Extremes or raw_pt')
    return tied[0]


def sel_pair(contours, which, pos=(1, 1), member=None):
    if which not in ('Leftmost', 'Rightmost'):
        raise InapplicableSelector(
            f'InapplicableSelectorMethod VerticalPair.{which} at {pos}')
    if member is not None and member not in ('Left', 'Right',
                                             'Outer', 'Inner'):
        raise InapplicableSelector(
            f'InapplicableSelectorMethod VerticalPair.{which}.{member} '
            f'at {pos}')
    stems = extract_stems(contours)
    if not stems:
        raise UndefinedSelector(
            f'UndefinedSelector VerticalPair.{which} at {pos}; '
            'use Contour[i].Extremes or raw_pt')
    xs = [q[0] for c in contours for q in c]
    mid = Fraction(min(xs) + max(xs), 2)
    centre = lambda s: (s[0]['coord'] + s[1]['coord']) / 2
    key = (lambda s: -centre(s)) if which == 'Rightmost' else centre
    a, b = _select_tied(stems, key, member, mid, 'X',
                        f'VerticalPair.{which}', pos)
    outer, inner = _outer_inner(a, b, mid)
    return {'kind': 'pair', 'axis': 'X', 'left': a, 'right': b,
            'outer': outer, 'inner': inner,
            'origin': f'VerticalPair.{which}',
            'used_member': member}

def _extract_bars_uncached(contours):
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

def extract_bars(contours):
    """Horizontal pairs (see _extract_bars_uncached); cached."""
    _validate_contours(contours)
    with _work_scope(contours, 'extract_bars'):
        return _extract_cached(contours, 'Y')


def sel_bar(contours, which, pos=(1, 1), member=None):
    if which != 'Middle':
        raise InapplicableSelector(
            f'InapplicableSelectorMethod HorizontalBar.{which} at {pos}')
    if member is not None and member not in ('Bottom', 'Top',
                                             'Outer', 'Inner'):
        raise InapplicableSelector(
            f'InapplicableSelectorMethod HorizontalBar.{which}.{member} '
            f'at {pos}')
    _validate_contours(contours)
    ys = [q[1] for c in contours for q in c]
    if not ys:
        raise UndefinedSelector(
            f'UndefinedSelector HorizontalBar.Middle at {pos}; '
            'use Contour[i].Extremes or raw_pt')
    lo_y, hi_y = min(ys), max(ys)
    if hi_y == lo_y:
        # Spec 3.6.1 item 6: flat glyph has no Middle candidate.
        raise UndefinedSelector(
            f'UndefinedSelector HorizontalBar.Middle at {pos}; '
            'use Contour[i].Extremes or raw_pt')
    centre = Fraction(lo_y + hi_y, 2)
    band = (lo_y + Fraction(15, 100) * (hi_y - lo_y),
            lo_y + Fraction(85, 100) * (hi_y - lo_y))
    bars = [b for b in extract_bars(contours)
            if band[0] <= (b[0]['coord'] + b[1]['coord']) / 2 <= band[1]]
    if not bars:
        raise UndefinedSelector(
            f'UndefinedSelector HorizontalBar.Middle at {pos}; '
            'use Contour[i].Extremes or raw_pt')
    # Middle ordering (3.6.1 item 6): projection overlap (exact ov,
    # union measure) first, then centre distance; both exact.
    key = lambda b: (-b[0].get('ov', Fraction(0)),
                     abs((b[0]['coord'] + b[1]['coord']) / 2 - centre))
    a, b = _select_tied(bars, key, member, centre, 'Y',
                        'HorizontalBar.Middle', pos)
    outer, inner = _outer_inner(a, b, centre)
    return {'kind': 'pair', 'axis': 'Y', 'bottom': a, 'top': b,
            'outer': outer, 'inner': inner, 'left': a, 'right': b,
            'origin': 'HorizontalBar.Middle',
            'used_member': member}

def edge_of(pair, member):
    if pair['axis'] == 'Y':
        e = {'Bottom': pair['bottom'], 'Top': pair['top'],
             'Outer': pair['outer'], 'Inner': pair['inner']}[member]
        axis = 'Y'
    else:
        e = {'Left': pair['left'], 'Outer': pair['outer'],
             'Right': pair['right'], 'Inner': pair['inner']}[member]
        axis = 'X'
    return {'kind': 'edge', 'axis': axis, 'pts': e['pts'],
            'rep': min(e['pts']), 'origin': pair['origin'] + '.' + member}

def pair_edges(pair):
    return pair['outer'], pair['inner']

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
    _validate_contours(contours)
    if name == 'Baseline':
        y0 = Fraction(0)
    elif cap_ref is not None:
        y0 = Fraction(cap_ref)
    else:
        ys = [q[1] for c in contours for q in c]
        y0 = Fraction(max([1400] + ys))
    pts = set()
    with _work_scope(contours, name):
        for e in _candidate_edges(contours, axis_y=True):
            if y0 - band <= e['coord'] <= y0 + band:
                pts |= set(e['pts'])
    if not pts:
        raise UndefinedSelector( f'UndefinedSelector {name}: no horizontal '
                            f'candidate edge with mean Y in band '
                            f'[{y0 - band}, {y0 + band}] (3.6.1 item 9); '
                            f'use Contour[i].Extremes or raw_pt')
    return sorted(pts)



def extreme(contours, ci, which):
    """Contour[ci].Extremes.<which> global vertex index (spec 6.1):
    on-curve vertices first (off-curve only when the contour has no
    on-curve vertex), tie to the smallest vertex number.  Empty
    contour is TH004; out-of-range contour index is TH108
    (InapplicableSelector is not used; code carried on the error)."""
    if which not in ('Top', 'Bottom', 'Left', 'Right'):
        raise InapplicableSelector(
            f'InapplicableSelectorMethod Contour[{ci}].Extremes.{which}')
    _validate_contours(contours)
    if not isinstance(ci, int) or isinstance(ci, bool) \
            or not 0 <= ci < len(contours):
        err = UndefinedSelector(
            f'Contour[{ci}] out of range ({len(contours)} contours)')
        err.code = 'TH108'
        raise err
    c = contours[ci]
    if not c:
        raise UndefinedSelector(f'Contour[{ci}].Extremes.{which}')
    pool = [k for k, q in enumerate(c) if _on_curve(q)] \
        or list(range(len(c)))
    key = {'Top': lambda k: (-c[k][1], k),
           'Bottom': lambda k: (c[k][1], k),
           'Left': lambda k: (c[k][0], k),
           'Right': lambda k: (-c[k][0], k)}[which]
    return sum(len(x) for x in contours[:ci]) + min(pool, key=key)


def _outline_pieces(contour, base):
    """Quadratic outline pieces of one contour as
    (p0, p1, p2, piece_constituents, end0_constituents,
    end1_constituents) with Fraction coordinates and global vertex
    indices.  Implied on-curve joints have no vertex number; their
    endpoint constituents are the two off-curve vertices whose
    midpoint the joint is, since moving either moves the joint.
    Straight sections are degenerate quadratics (control = the
    section start, so the axis function is linear)."""
    n = len(contour)
    def xy(k):
        q = contour[k % n]
        return (Fraction(q[0]), Fraction(q[1]))
    pieces = []
    ons = [k for k in range(n) if _on_curve(contour[k])]
    if not ons:
        # All off-curve: implied joints between consecutive vertices.
        for k in range(n):
            prev, cur, nxt = (k - 1) % n, k, (k + 1) % n
            ja = tuple((xy(prev)[i] + xy(cur)[i]) / 2 for i in (0, 1))
            jb = tuple((xy(cur)[i] + xy(nxt)[i]) / 2 for i in (0, 1))
            pieces.append((ja, xy(cur), jb,
                           frozenset((base + prev, base + cur,
                                      base + nxt)),
                           frozenset((base + prev, base + cur)),
                           frozenset((base + cur, base + nxt))))
        return pieces
    order = [(ons[0] + i) % n for i in range(n)]
    i = 0
    while i < n:
        start = order[i]
        offs = []
        j = i + 1
        while j < n and not _on_curve(contour[order[j]]):
            offs.append(order[j])
            j += 1
        end = order[j % n]
        if not offs:
            pieces.append((xy(start), xy(start), xy(end),
                           frozenset((base + start, base + end)),
                           frozenset((base + start,)),
                           frozenset((base + end,))))
        else:
            # nodes: start, off1, implied, off2, ..., end
            nodes = [(xy(start), frozenset((base + start,)))]
            for m, k in enumerate(offs):
                if m:
                    prev = offs[m - 1]
                    joint = tuple((xy(prev)[t] + xy(k)[t]) / 2
                                  for t in (0, 1))
                    nodes.append((joint, frozenset((base + prev,
                                                     base + k))))
                nodes.append((xy(k), frozenset((base + k,))))
            nodes.append((xy(end), frozenset((base + end,))))
            for m, k in enumerate(offs):
                (p0, c0), (_pc, _cc), (p2, c2) = (nodes[2 * m],
                                                  nodes[2 * m + 1],
                                                  nodes[2 * m + 2])
                pieces.append((p0, xy(k), p2,
                               c0 | c2 | {base + k}, c0, c2))
        i = j
    return pieces


def curve_extreme(contours, ci, which):
    """True-curve extremum of one contour (spec 3.6.1 item 12):
    (sorted constituent vertex indices, exact Fraction extremum).

    This is the single implementation behind the Modify direct-API
    'curve_align' op.  It is NOT Contour[i].Extremes: Extremes is a
    single on-curve-priority vertex (PointRef), while this returns
    every vertex defining the extremal locus of the true quadratic
    outline.  Candidates are, per outline piece, the interior
    critical value when it lies in (0, 1) and both endpoint values
    (implied joints included, attributed to their two defining
    off-curve vertices); a piece flat along the axis contributes
    one candidate with all its defining vertices, so a flat top
    aligns as a whole instead of tying against itself.  Tied
    winners whose constituent sets intersect (directly or through
    a chain of shared vertices) union into one locus; tied winners
    in disjoint components are TH067.  Constituents are
    duplicate-closed.  Empty contour is TH004, out-of-range index
    TH108, unknown direction TH014."""
    if which not in ('Top', 'Bottom', 'Left', 'Right'):
        raise InapplicableSelector(
            f'InapplicableSelectorMethod curve_extreme {which!r}')
    _validate_contours(contours)
    if not isinstance(ci, int) or isinstance(ci, bool) \
            or not 0 <= ci < len(contours):
        err = UndefinedSelector(
            f'Contour[{ci}] out of range ({len(contours)} contours)')
        err.code = 'TH108'
        raise err
    contour = contours[ci]
    if not contour:
        raise UndefinedSelector(
            f'UndefinedSelector curve_extreme Contour[{ci}].{which}: '
            'empty contour; use raw_pt')
    base = sum(len(c) for c in contours[:ci])
    axis = 1 if which in ('Top', 'Bottom') else 0
    sign = 1 if which in ('Top', 'Right') else -1
    groups = _duplicate_groups(contours)
    def closed(constituents):
        return frozenset(_dup_closure(sorted(constituents), groups))
    candidates = []          # (signed value, constituents, value)
    if len(contour) == 1:
        value = Fraction(contour[0][axis])
        return [base], value
    for p0, p1, p2, piece_pts, end0, end1 in \
            _outline_pieces(contour, base):
        v0, v1, v2 = p0[axis], p1[axis], p2[axis]
        if v0 == v1 == v2:
            candidates.append((sign * v0, closed(piece_pts), v0))
            continue
        candidates.append((sign * v0, closed(end0), v0))
        candidates.append((sign * v2, closed(end1), v2))
        den = v0 - 2 * v1 + v2
        if den != 0:
            t = (v0 - v1) / den
            if 0 < t < 1:
                value = ((1 - t) ** 2 * v0 + 2 * (1 - t) * t * v1
                         + t ** 2 * v2)
                candidates.append((sign * value, closed(piece_pts),
                                   value))
    best = max(c[0] for c in candidates)
    winners = [c for c in candidates if c[0] == best]
    # Connected components of winners under constituent overlap;
    # order-independent (a chain A-B-C unions even if A and C are
    # disjoint).  More than one component is a genuine tie.
    components = []
    for _key, constituents, _value in winners:
        hits = [comp for comp in components if comp & constituents]
        merged = set(constituents)
        for comp in hits:
            merged |= comp
            components.remove(comp)
        components.append(merged)
    if len(components) > 1:
        raise AmbiguousSelector(
            f'AmbiguousSelectorExtraction curve_extreme '
            f'Contour[{ci}].{which} tied at {winners[0][2]} between '
            f'disjoint loci '
            f'{[sorted(c) for c in components]}; use raw_pt')
    return sorted(components[0]), winners[0][2]
