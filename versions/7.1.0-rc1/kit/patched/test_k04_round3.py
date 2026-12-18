#!/usr/bin/env python3
"""K04 round3: pair-alias used-part judgement, certified curve
coverage, result-preserving polygonal speedup equivalence.

Residual FAILs are recorded in reports/round3-k04.md; this file
asserts only what round3 claims.
"""
import os, random, sys, time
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


# --- pair alias used-part judgement (spec 3.6.1 item 7) -------
two_holes = [[(0, 0, 1), (500, 0, 1), (500, 700, 1), (0, 700, 1)],
             [(100, 100, 1), (100, 300, 1), (200, 300, 1),
              (200, 100, 1)],
             [(100, 400, 1), (100, 600, 1), (200, 600, 1),
              (200, 400, 1)]]
try:
    from fullpath import compile_source

    def lang(body, contours=two_holes, pre=''):
        return compile_source(
            pre + f'unsafe(IgnoreDof) glyph("A") {{ {body} }}',
            {'A': contours})

    r = lang('val p = VerticalPair.Leftmost; p.Outer.AlignToGrid();')
    check("pair alias Outer resolves + generates",
          r.ok and bool(r.bytecode.get('A')), r.codes)
    direct = lang('VerticalPair.Leftmost.Outer.AlignToGrid();')
    check("pair alias Outer bytecode == direct",
          r.bytecode.get('A') == direct.bytecode.get('A'))
    check("pair alias Inner tie TH067 at use",
          lang('val p = VerticalPair.Leftmost; '
               'p.Inner.AlignToGrid();').codes == ['TH067'])
    check("pair alias whole-pair use TH067",
          lang('val p = VerticalPair.Leftmost; '
               'p.AlignToGrid();').codes == ['TH067'])
    check("unused pair alias TH067 at declaration",
          lang('val p = VerticalPair.Leftmost;').codes == ['TH067'])
    r = lang('val p = VerticalPair.Leftmost; val q = p; '
             'q.Outer.AlignToGrid();')
    check("alias of pair alias Outer resolves",
          r.ok and bool(r.bytecode.get('A')), r.codes)
    r = lang('val p = VerticalPair.Leftmost; val e = p.Outer; '
             'e.AlignToGrid();')
    check("edge alias from pair alias resolves",
          r.ok and bool(r.bytecode.get('A')), r.codes)
    check("pair alias Outer then Inner: second use TH067",
          lang('val p = VerticalPair.Leftmost; '
               'p.Outer.AlignToGrid(); '
               'p.Inner.AlignToGrid();').codes == ['TH067'])
    check("pair alias Width whole-pair TH067",
          lang('val p = VerticalPair.Leftmost; '
               'p.Width.ConstrainTo(Tokens.W);',
               pre='tokens { val W = 100.funits; } ').codes
          == ['TH067'])
    r = lang('val p = VerticalPair.Leftmost; '
             'when (ppem) { in 8..20 => p.Outer.ShiftX(1.px); }')
    check("pair alias Outer in when arm generates",
          bool(r.bytecode.get('A'))
          and 'TH067' not in r.codes, r.codes)
    # HorizontalBar.Middle alias, transposed two_holes: Outer
    # (bottom) agrees, Inner differs.
    two_holes_t = [[(y, x, on) for (x, y, on) in c]
                   for c in two_holes]
    r = lang('val p = HorizontalBar.Middle; p.Outer.AlignToGrid();',
             contours=two_holes_t)
    check("bar alias Outer resolves + generates",
          r.ok and bool(r.bytecode.get('A')), r.codes)
    check("bar alias Inner tie TH067",
          lang('val p = HorizontalBar.Middle; '
               'p.Inner.AlignToGrid();',
               contours=two_holes_t).codes == ['TH067'])
    # Diagnostic position is the use site, not the declaration.
    from stage4_cases import Checker
    diags = Checker(two_holes).check(
        'glyph("A") {\n'
        '  val p = VerticalPair.Leftmost;\n'
        '  p.Inner.AlignToGrid();\n'
        '}')
    th067 = [d for d in diags if d[0] == 'TH067']
    check("TH067 position is use line 3",
          len(th067) == 1 and th067[0][1] == 3, diags)
    diags = Checker(two_holes).check(
        'glyph("A") {\n'
        '  val p = VerticalPair.Leftmost;\n'
        '}')
    th067 = [d for d in diags if d[0] == 'TH067']
    check("unused alias TH067 position is declaration line 2",
          len(th067) == 1 and th067[0][1] == 2, diags)
except Exception as e:  # noqa: BLE001
    check("pair alias language route", False, repr(e))


# --- certified curve coverage ----------------------------------
bar = [(100, 400, 1), (900, 400, 1), (900, 600, 1), (100, 600, 1)]


def lens(w):
    x0 = (1000 - w) // 2
    return [bar, [(x0, 500, 1), (500, 650, 0), (x0 + w, 500, 1),
                  (500, 350, 0)]]


def bar_pair(contours):
    edges = ex._candidate_edges(contours, axis_y=True)
    a = next(e for e in edges if e['coord'] == 400)
    b = next(e for e in edges if e['coord'] == 600)
    return a, b


for w, expect in ((399, True), (400, True), (401, False)):
    c = lens(w)
    a, b = bar_pair(c)
    got = ex._material_ok(c, a, b, 'Y')
    check(f"lens {w} certified decision {expect}",
          got is expect, got)
a, b = bar_pair(lens(400))
cov = ex.material_coverage(lens(400), a, b, 'Y')
check("lens 400 coverage exactly 1/2 decided covered",
      cov == Fraction(1, 2), cov)

# Verdict band logic (certified interval inside band -> None).
ov = Fraction(800)
thresh = ov * (Fraction(1, 2) - Fraction(1, 10 ** 9))
band = ov * Fraction(1, 10 ** 10)
check("verdict inside band is None",
      ex._coverage_verdict('margin', thresh, thresh, thresh,
                           band, ov) is None)
check("verdict above band is True",
      ex._coverage_verdict('margin', thresh + band,
                           thresh + band, thresh, band, ov) is True)
check("verdict below band is False",
      ex._coverage_verdict('margin', thresh - band,
                           thresh - band, thresh, band, ov) is False)

# Root isolation: (t-1/3)(t-2/3) crit u values bracket the roots.
crits = ex._isolate_roots(
    [Fraction(2, 9), Fraction(-1), Fraction(1)],
    (Fraction(0), Fraction(1), Fraction(0)))
ivs = sorted((float(c.lo), float(c.hi)) for c in crits)
check("Sturm isolation brackets 1/3 and 2/3",
      len(ivs) == 2 and ivs[0][0] <= 1 / 3 <= ivs[0][1]
      and ivs[1][0] <= 2 / 3 <= ivs[1][1], ivs)

# Certified decision agrees with independent implementation B
# bounds on random curved outlines (skipping band-straddles).
try:
    import a01_a05_two_impl as B
    T = Fraction(1, 2) - Fraction(1, 10 ** 9)
    BAND = Fraction(1, 10 ** 10)
    rng = random.Random(7)
    compared = mismatch = 0
    for _trial in range(30):
        contours = [[(rng.randrange(0, 1000),
                      rng.randrange(0, 1400),
                      rng.choice([0, 1, 1]))
                     for _ in range(rng.randrange(4, 13))]
                    for _ in range(rng.choice([1, 1, 2]))]
        if not ex._has_curve(contours):
            continue
        for axis, axis_y in (('X', False), ('Y', True)):
            edges = ex._candidate_edges(contours, axis_y)
            for ea in edges:
                for eb in edges:
                    if eb['coord'] <= ea['coord']:
                        continue
                    if min(ea['hi'], eb['hi']) \
                            - max(ea['lo'], eb['lo']) <= 0:
                        continue
                    bounds = B.b_coverage_bounds(
                        contours, axis_y, ea['pts'], eb['pts'])
                    if bounds is None or bounds[1] is None:
                        continue
                    _ok, lo_b, hi_b = bounds
                    if hi_b <= T - BAND:
                        expect = False
                    elif lo_b >= T + BAND:
                        expect = True
                    elif lo_b > T - BAND and hi_b < T + BAND:
                        expect = None
                    else:
                        continue
                    compared += 1
                    if ex._material_ok(contours, ea, eb,
                                       axis) is not expect:
                        mismatch += 1
    check(f"certified vs B bounds ({compared} pairs)",
          compared > 0 and mismatch == 0,
          f"mismatch={mismatch}")
except Exception as e:  # noqa: BLE001
    check("certified vs B bounds", False, repr(e))


# --- polygonal speedup equivalence ------------------------------
def brute_coverage(contours, a, b, axis):
    lo = Fraction(max(a['lo'], b['lo']))
    hi = Fraction(min(a['hi'], b['hi']))
    if hi <= lo:
        return Fraction(0)
    segs, crit_all = ex._mat_ctx(contours, axis)
    crit = sorted({lo, hi} | {u for u in crit_all if lo < u < hi})
    covered = Fraction(0)
    for u_lo, u_hi in zip(crit, crit[1:]):
        u = (u_lo + u_hi) / 2
        if ex._scanline_ok(segs, u, ex._edge_v_at(a, axis, u),
                           ex._edge_v_at(b, axis, u)):
            covered += u_hi - u_lo
    return covered / (hi - lo)


mismatch = compared = 0
for seed in range(8):
    rng = random.Random(2000 + seed)
    c = [[(rng.randrange(0, 1000), rng.randrange(0, 1400), 1)
          for _ in range(30)]]
    for axis, axis_y in (('X', False), ('Y', True)):
        edges = ex._candidate_edges(c, axis_y)
        for ea in edges:
            for eb in edges:
                if eb['coord'] <= ea['coord']:
                    continue
                if min(ea['hi'], eb['hi']) \
                        - max(ea['lo'], eb['lo']) <= 0:
                    continue
                compared += 1
                fast = ex.material_coverage(c, ea, eb, axis)
                slow = brute_coverage(c, ea, eb, axis)
                dec = ex._coverage_exact(c, ea, eb, axis,
                                         decision=True)
                if fast != slow or dec != (
                        slow >= Fraction(1, 2)
                        - Fraction(1, 10 ** 9)):
                    mismatch += 1
check(f"fast coverage == brute ({compared} pairs)",
      mismatch == 0, f"mismatch={mismatch}")

# 100-vertex benchmark shape: result snapshot + loose time bound
# (the 200-vertex pathological case remains a residual FAIL;
# see report -- no tight timing assert here).
rng = random.Random(0)
c100 = [[(rng.randrange(0, 1000), rng.randrange(0, 1400), 1)
         for _ in range(100)]]
t0 = time.time()
ns = len(ex.extract_stems(c100))
nb = len(ex.extract_bars(c100))
dt = time.time() - t0
check(f"100-vertex extraction ({dt:.2f}s stems={ns} bars={nb})",
      (ns, nb) == (8, 5) and dt < 30.0, f"{dt:.2f}s")

print(f"{PASS}/{PASS + FAIL} PASS (K04 round3)")
sys.exit(1 if FAIL else 0)
