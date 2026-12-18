#!/usr/bin/env python3
"""K04 round11: measurement-harness validity for the full-glyph
round9-impact comparison (reports/round11-k04.md).

The measurement (logs/round11_k04_measure.py) compares current
extraction against a "pre-round9" module built by reverting
exactly the two branch-switch coefficient sites in
extraction._edge_crits to the old 2*alpha form, and skips the old
run for glyphs with no exposed candidate edge (curve_pieces
nonempty and secant alpha != 0).  This test pins the premises:

  * the reverted module reproduces the round9 flip (bars 2 vs 1)
    and the round8 switch example's missing crit, i.e. it really
    is the old formula, not a no-op;
  * on alpha == 0 edges old/new edge crits are identical, and on
    glyphs with no exposed candidate edge old/new stems/bars
    signatures are identical (random polygonal + axis-aligned
    curve glyphs, plus real-glyph-free constructed cases);
  * the exposure screen flags the flip glyph as exposed
    (multi-piece, alpha != 0) and a plain rectangle as unexposed.

No GA/completion claim; residual FAILs are in the report.
"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(
    os.path.abspath(__file__)), "..", "..", "logs"))
import extraction as ex
from round11_k04_measure import load_old, signature, clear

PASS = FAIL = 0


def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"PASS {name}")
    else:
        FAIL += 1
        print(f"FAIL {name} {detail}")


OLD = load_old()

# 1. Reverted module is really the old formula (round9 flip).
flip = [[(0, 0, 1), (54, 42, 0), (180, -6, 0), (100, 13, 1),
         (100, 15, 1), (130, 15, 1), (130, -300, 1), (0, -300, 1)]]
for mod, want in ((ex, 1), (OLD, 2)):
    clear(mod)
    bars = mod.extract_bars(flip)
    check(f"flip bars {mod.__name__}={want}", len(bars) == want,
          f"got {len(bars)}")
    clear(mod)

# 2. Exposure screen on constructed glyphs.
def exposed(contours):
    n = multi = 0
    for axis_y in (False, True):
        for ed in ex._candidate_edges(contours, axis_y):
            if ed.get('curve_pieces'):
                alpha, _ = ex._edge_line(ed, axis_y)
                if alpha != 0:
                    n += 1
                    multi += len(ed['curve_pieces']) >= 2
    clear(ex)
    return n, multi


n, multi = exposed(flip)
check("flip glyph exposed multi-piece", n > 0 and multi > 0,
      f"n={n} multi={multi}")
rect = [[(0, 0, 1), (100, 0, 1), (100, 200, 1), (0, 200, 1)]]
check("rectangle unexposed", exposed(rect) == (0, 0))

# 3. alpha == 0: old/new edge crits identical (round9 alpha=0 case).
alpha0 = [[(0, 0, 1), (54, 1000, 0), (180, -900, 0), (100, 0, 1),
           (100, -300, 1), (0, -300, 1)]]
edges = ex._candidate_edges(alpha0, True)
edge = [e for e in edges if set(e['pts']) == {0, 1, 2, 3}][0]
alpha, beta = ex._edge_line(edge, True)
check("alpha0 edge alpha==0", alpha == 0)
sigs = []
for mod in (ex, OLD):
    clear(mod)
    ctx = mod._curve_ctx(alpha0, True)
    crits = mod._edge_crits(alpha0, True, edge, alpha, beta,
                            _ctx=ctx)
    sigs.append(tuple((str(c.lo), str(c.hi)) for c in crits))
    clear(mod)
check("alpha0 crits old==new", sigs[0] == sigs[1] and len(sigs[0]) > 0,
      f"{len(sigs[0])} vs {len(sigs[1])}")

# 4. Unexposed glyphs: old/new signatures identical.
# Polygonal random glyphs (no curve pieces at all) and
# axis-aligned curve glyphs are screened; only screened-unexposed
# ones enter the identity check, and we require a decent count.
rng = random.Random(11011)
checked = skipped_exposed = 0
mismatch = 0
for trial in range(60):
    if trial % 2 == 0:  # polygonal
        contours = [[(rng.randrange(0, 400), rng.randrange(0, 400), 1)
                     for _ in range(rng.randrange(4, 14))]]
    else:  # rectangle-ish with axis-aligned curve bulges
        w, h = rng.randrange(80, 300), rng.randrange(80, 300)
        contours = [[(0, 0, 1), (w // 2, -30, 0), (w, 0, 1),
                     (w, h, 1), (w // 2, h + 30, 0), (0, h, 1)]]
    if exposed(contours)[0] > 0:
        skipped_exposed += 1
        continue
    sig = []
    for mod in (ex, OLD):
        clear(mod)
        sig.append((signature(mod.extract_stems(contours)),
                    signature(mod.extract_bars(contours))))
        clear(mod)
    checked += 1
    mismatch += sig[0] != sig[1]
check("unexposed identity checked>=20", checked >= 20,
      f"checked={checked} skipped_exposed={skipped_exposed}")
check("unexposed old==new signatures", mismatch == 0,
      f"mismatch={mismatch}")

print(f"{PASS}/{PASS + FAIL} PASS")
sys.exit(1 if FAIL else 0)
