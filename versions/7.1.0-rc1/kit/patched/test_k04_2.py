#!/usr/bin/env python3
"""K04-2: single extraction API, resolved ops, performance.

- stage4_cases and geo both delegate to extraction.py (no second
  implementation): monkeypatching extraction._coverage_curve hits
  both routes (also covered in test_k04_extraction.py).
- Resolved ops (align_pair/constrain_pts/align_pts/shift_pts)
  emit byte-identical code to legacy name ops.
- Modify source route emits only resolved ops (no name
  re-extraction in generation).
- Exact polygonal coverage (crit filtering + float prefilter +
  widest-first decision) equals brute-force all-crit subdivision
  on random polygons.
- 50-vertex random polygon extraction (the k04-start 32.8s case
  class) completes well under a generous bound.
"""
import os
import random
import sys
import time
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "modify"))
import extraction as ex
import geo
import stage4_cases as st

PASS = FAIL = 0


def check(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print(f"FAIL {name} {detail}")


H = [[(0, 0, 1), (0, 700, 1), (100, 700, 1), (100, 400, 1),
      (400, 400, 1), (400, 700, 1), (500, 700, 1), (500, 0, 1),
      (400, 0, 1), (400, 300, 1), (100, 300, 1), (100, 0, 1)]]

# Single API identity: stage4 names are extraction functions/wraps.
check("stage4 extract_stems is extraction",
      st.extract_stems is ex.extract_stems)
check("stage4 material_coverage is extraction",
      st.material_coverage is ex.material_coverage)
check("geo _coverage_curve is extraction",
      geo._coverage_curve is ex._coverage_curve)
check("geo _candidate_edges is extraction",
      geo._candidate_edges is ex._candidate_edges)

# Resolved ops byte-identical to name ops.
g = geo.Glyph(H)
name_ops = [('align', ('stem', 'Leftmost')),
            ('align', ('edge', 'Baseline')),
            ('constrain', 'Rightmost', 'Width', 3),
            ('shift', ('edge', 'Baseline'), 1, 32)]
left = ex.sel_pair(H, 'Leftmost')
right = ex.sel_pair(H, 'Rightmost')
base_pts = ex.baseline_cap_pts(H, 'Baseline')
resolved_ops = [('align_pair', left['outer']['pts'],
                 left['inner']['pts'], 0),
                ('align_pts', base_pts, 1),
                ('constrain_pts', right['outer']['pts'],
                 right['inner']['pts'], 0, 3),
                ('shift_pts', base_pts, 1, 32, True)]
a = geo.compile_geo(g, name_ops, ignore_dof=True)
b = geo.compile_geo(g, resolved_ops, ignore_dof=True)
check("resolved ops byte-identical", a == b,
      f"{len(a[0])} vs {len(b[0])}")

# Outer align_pts + constrain_pts merge (MDAP[1] upgrade, no dup).
merged = geo.compile_geo(
    g, [('align_pts', right['outer']['pts'], 0),
        ('constrain_pts', right['outer']['pts'],
         right['inner']['pts'], 0, 3)], ignore_dof=True)[0]
plain = geo.compile_geo(
    g, [('constrain_pts', right['outer']['pts'],
         right['inner']['pts'], 0, 3)], ignore_dof=True)[0]
check("outer align merge changes outer MDAP only",
      merged != plain and len(merged) == len(plain))

# Extremes diagnostics.
try:
    ex.extreme(H, 9, 'Top')
    check("extreme out of range TH108", False)
except ex.ExtractionError as e:
    check("extreme out of range TH108", e.code == 'TH108', e.code)
try:
    geo.Glyph(H).sel_stem('Bogus')
    check("geo unknown selector Undef", False)
except geo.Undef:
    check("geo unknown selector Undef", True)


def brute_coverage(contours, a, b, axis):
    """All-crit subdivision, exact scanline predicate (reference)."""
    lo = Fraction(max(a['lo'], b['lo']))
    hi = Fraction(min(a['hi'], b['hi']))
    if hi <= lo:
        return Fraction(0)
    segs, crit_all = ex._mat_ctx(contours, axis)
    crit = sorted({lo, hi} | {u for u in crit_all if lo < u < hi})
    covered = Fraction(0)
    for u_lo, u_hi in zip(crit, crit[1:]):
        u = (u_lo + u_hi) / 2
        va = ex._edge_v_at(a, axis, u)
        vb = ex._edge_v_at(b, axis, u)
        if ex._scanline_ok(segs, u, va, vb):
            covered += u_hi - u_lo
    return covered / (hi - lo)


mismatch = compared = 0
for seed in range(12):
    rng = random.Random(1000 + seed)
    c = [[(rng.randrange(0, 1000), rng.randrange(0, 1400), 1)
          for _ in range(24)]]
    for axis, axis_y in (('X', False), ('Y', True)):
        edges = ex._candidate_edges(c, axis_y)
        for a in edges:
            for b in edges:
                if b['coord'] <= a['coord']:
                    continue
                ov = min(a['hi'], b['hi']) - max(a['lo'], b['lo'])
                if ov <= 0:
                    continue
                compared += 1
                fast = ex.material_coverage(c, a, b, axis)
                slow = brute_coverage(c, a, b, axis)
                dec = ex._coverage_exact(c, a, b, axis, decision=True)
                if fast != slow or dec != (
                        slow >= Fraction(1, 2) - Fraction(1, 10 ** 9)):
                    mismatch += 1
                    print("MISMATCH", seed, axis, fast, slow, dec)
check(f"coverage fast==brute ({compared} pairs)", mismatch == 0,
      f"mismatch={mismatch}")

# Performance: 50-vertex random polygon, both axes.
rng = random.Random(0)
c50 = [[(rng.randrange(0, 1000), rng.randrange(0, 1400), 1)
        for _ in range(50)]]
t0 = time.time()
ns = len(ex.extract_stems(c50))
nb = len(ex.extract_bars(c50))
dt = time.time() - t0
check(f"50-vertex extraction fast ({dt:.2f}s stems={ns} bars={nb})",
      dt < 5.0, f"{dt:.2f}s")

# Modify source route: only resolved ops, no name re-extraction.
try:
    import modify_proto as mp
    import source as srcmod
    font = mp.open_input(
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    src = ('tokens { val W = 100.funits; } '
           'glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
           'VerticalPair.Rightmost.Width.ConstrainTo(Tokens.W); '
           'Baseline.AlignToGrid(); '
           'when (ppem) { in 8..20 => Baseline.ShiftY(1.px); } }')
    prog = srcmod.program_from_source(font, src, mp.ModifyConfig())
    ops = [o for gp in prog.glyphs for o in gp.ops]
    name_forms = [o for o in ops if o[0] in
                  ('align', 'constrain', 'when_edge', 'shift')]
    check("modify source ops resolved only", not name_forms,
          repr(ops))
    kinds = {o[0] for o in ops}
    # K06 round7: source when is one when_pts point-set op per
    # action (was per-point 'when' expansion + bundling guess).
    check("modify source resolved kinds",
          {'align_pair', 'constrain_pts', 'align_pts',
           'when_pts'} <= kinds,
          repr(kinds))
except Exception as e:  # noqa: BLE001
    check("modify source ops resolved only", False, repr(e))

print(f"{PASS}/{PASS + FAIL} PASS (K04-2)")
sys.exit(1 if FAIL else 0)
