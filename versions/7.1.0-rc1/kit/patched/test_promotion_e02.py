#!/usr/bin/env python3
"""E02 promotion test: canonical Storage judgement is invariant under
an actually-reusing alternative allocation.

Canonical side: fullpath single entry compile_source() (TH101 judged
on the canonical allocation-plan total, spec draft 5.2).
Contrast side: an independent live-interval colouring allocator in
this file.  It assigns slots to locals by interval overlap (reusing a
slot only when live intervals are disjoint), generates real WS/RS
bytecode from that assignment, and the bytecode is executed on both
FreeType builds (ftrun / ftrun2121).  Observable semantics (result
value, via point shift) must match the canonical generation, while
the reusing total is strictly smaller -- and at the 65535 boundary
the canonical TH101 judgement must not move even when the reusing
allocation would fit (and vice versa for canonical reuse: glyph
ephemeral overlay / sibling frames).

Reference-model scope; acceptance headline PASS 24 / reference 7 /
FAIL 0 unchanged, not folded in.  Exit 0 iff all pass.
"""
import os, sys
_BASE = os.environ.get('TS_VT_DIR', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _BASE); os.chdir(_BASE)
from fullpath import compile_source, UNINTEGRATED
from stage2_cases import RECT, run_outline
from vtlib import op, pushb
from tsc import PCS

PASS = FAIL = 0
def case(name, ok, detail=''):
    global PASS, FAIL
    if ok: PASS += 1; print(f'PASS {name} {detail}')
    else: FAIL += 1; print(f'FAIL {name} {detail}')

ALIGN = ('VerticalPair.Leftmost.Outer.AlignToGrid(); '
         'HorizontalBar.Middle.Bottom.AlignToGrid();')

# ---------- independent reusing allocator (live-interval colouring) ----------
def colour(intervals):
    """intervals: list of (name, start, end) live ranges [start, end).
    Greedy smallest-free-slot assignment in declaration order; a slot
    is reused only for disjoint intervals.  Returns (slot_of, nslots)
    with slot numbers offset by the caller."""
    slot_of, busy_until = {}, []          # busy_until[s] = end of last user
    for name, start, end in intervals:
        for s in range(len(busy_until)):
            if busy_until[s] <= start:
                slot_of[name] = s; busy_until[s] = end; break
        else:
            slot_of[name] = len(busy_until); busy_until.append(end)
    return slot_of, len(busy_until)

def contrast_prog(steps, intervals, res_slot=1, temp_base=2):
    """Generate bytecode for steps=[(name, value)] meaning
    `var name = value; res += name;` under the coloured assignment,
    then shift pt0 in x by res.  Returns (prog, nslots)."""
    slot_of, nslots = colour(intervals)
    prog = op('SVTCA1')
    for name, value in steps:
        slot = temp_base + slot_of[name]
        prog += PCS(slot) + PCS(value) + op('WS')          # name = value
        prog += PCS(res_slot) + PCS(res_slot) + op('RS') \
            + PCS(slot) + op('RS') + op('ADD') + op('WS')  # res += name
    prog += pushb([0]) + PCS(res_slot) + op('RS') + op('SHPIX')
    return prog, nslots

def canonical_delta(src):
    """compile_source + FT both builds; pt0.x minus aligned base 64
    (res is prep global slot 1, observed by shifting pt0 by res)."""
    r = compile_source(src, {'A': RECT})
    obs = op('SVTCA1') + pushb([0]) + PCS(1) + op('RS') + op('SHPIX')
    pts = run_outline(RECT, r.bytecode['A'] + obs, ppem=16,
                      prep=r.prep_bytecode, fpgm=r.fpgm_bytecode)
    return r, {b: pts[b][0][0] - 64 for b in pts}

def contrast_delta(steps, intervals):
    prog, nslots = contrast_prog(steps, intervals)
    base = run_outline(RECT, b'', ppem=16)
    pts = run_outline(RECT, prog, ppem=16)
    return nslots, {b: pts[b][0][0] - base[b][0][0] for b in pts}

# ---------- P1: 10 sequential locals, canonical 13 vs reuse 3 ----------
steps = [(f'a{i}', i + 1) for i in range(10)]
src = ('prep { var res: int = 0; } glyph("A") { compute { '
       + ' '.join(f'var a{i}: int = {i+1}; res += a{i};' for i in range(10))
       + f' }} {ALIGN} }}')
r, delta = canonical_delta(src)
case('E02-seq-canonical-total', r.ok and r.codes == []
     and r.resource['storage'] == 13
     and r.resource['generated_storage'] == 13
     and r.resource['storage_match'] is True,
     f'codes={r.codes} storage={r.resource.get("storage")}')
nslots, cdelta = contrast_delta(steps, [(f'a{i}', i, i + 1)
                                         for i in range(10)])
case('E02-seq-reuse-total', nslots == 1,
     f'reuse total={1 + 1 + nslots} (reserved+res+temp) vs canonical 13')
case('E02-seq-semantics-ft', delta == cdelta == {'ftrun': 55,
                                                 'ftrun2121': 55},
     f'canonical delta={delta} reuse delta={cdelta} want 55 both builds')

# ---------- P2: 5 simultaneously-live locals must NOT be reused ----------
steps = [(f'a{i}', i + 1) for i in range(5)]
src = ('prep { var res: int = 0; } glyph("A") { compute { '
       + ' '.join(f'var a{i}: int = {i+1};' for i in range(5))
       + f' res = a0 + a1 + a2 + a3 + a4; }} {ALIGN} }}')
r, delta = canonical_delta(src)
nslots, cdelta = contrast_delta(steps, [(f'a{i}', 0, 5) for i in range(5)])
case('E02-overlap-no-reuse', r.ok and r.resource['storage'] == 8
     and nslots == 5,
     f'canonical={r.resource.get("storage")} reuse slots={nslots}')
case('E02-overlap-semantics-ft', delta == cdelta
     and set(delta.values()) == {15},
     f'canonical delta={delta} reuse delta={cdelta} want 15')

# ---------- P3: mixed intervals (one long-lived + two sequential) ----------
# a live throughout, b then c sequential: colouring needs 2 temp
# slots, canonical counts 3 locals.  res = a + b + c = 100+20+3.
steps = [('a', 100), ('b', 20), ('c', 3)]
src = ('prep { var res: int = 0; } glyph("A") { compute { '
       'var a: int = 100; var b: int = 20; res += b; '
       f'var c: int = 3; res += a + c; }} {ALIGN} }}')
r, delta = canonical_delta(src)
nslots, cdelta = contrast_delta(steps, [('a', 0, 3), ('b', 1, 2),
                                        ('c', 2, 3)])
case('E02-mixed-intervals', r.ok and r.resource['storage'] == 6
     and nslots == 2 and delta == cdelta
     and set(delta.values()) == {123},
     f'canonical={r.resource.get("storage")} reuse slots={nslots} '
     f'delta={delta} reuse delta={cdelta} want 123')

# ---------- boundary: reuse would fit, canonical TH101 stands ----------
def boundary_src(tape, nlocals=100):
    return (f'tape<int, {tape}> t; prep {{ var res: int = 0; }} '
            'glyph("A") { compute { '
            + ' '.join(f'var a{i}: int = 1; res += a{i};'
                       for i in range(nlocals))
            + f' }} {ALIGN} }}')

# canonical 1+1+65433+100 = 65535 accepted; reuse total 65436
r = compile_source(boundary_src(65432), {'A': RECT})
case('E02-boundary-65535-accepted', r.ok and r.codes == []
     and r.resource['storage'] == 65535,
     f'codes={r.codes} storage={r.resource.get("storage")}')
# canonical 65536 -> TH101 once, no output; reuse total 65437 fits
r = compile_source(boundary_src(65433), {'A': RECT})
_, reuse_slots = colour([(f'a{i}', i, i + 1) for i in range(100)])
reuse_total = 1 + 1 + 65433 + reuse_slots
case('E02-boundary-th101-despite-reuse-fit',
     not r.ok and r.codes == ['TH101'] and r.bytecode == {}
     and r.resource['storage'] == 65536 and reuse_total == 65436
     and reuse_total <= 65535,
     f'codes={r.codes} canonical={r.resource.get("storage")} '
     f'reuse_total={reuse_total}')
# reuse total exactly 65535, canonical far over: still TH101
r = compile_source(boundary_src(65532), {'A': RECT})
reuse_total = 1 + 1 + 65532 + reuse_slots
case('E02-boundary-reuse-exact-65535-still-th101',
     not r.ok and r.codes == ['TH101'] and reuse_total == 65535
     and r.resource['storage'] == 65635,
     f'codes={r.codes} canonical={r.resource.get("storage")} '
     f'reuse_total={reuse_total}')
# both over: judgement agrees (TH101), reuse does not rescue either
r = compile_source(boundary_src(65533), {'A': RECT})
case('E02-boundary-both-over-th101',
     not r.ok and r.codes == ['TH101']
     and 1 + 1 + 65533 + reuse_slots == 65536,
     f'codes={r.codes} canonical={r.resource.get("storage")}')

# ---------- canonical reuse direction: glyph overlay, not sum ----------
# Two glyphs each with tape 500 share one ephemeral region: canonical
# 1+65034+500 = 65535 accepted, although a non-reusing (sum)
# allocation would need 66035.  Judgement follows canonical.
def overlay_src(gt):
    return (f'tape<int, {gt}> g; '
            'glyph("A") { compute { tape<int, 500> t; t[0] = 1; } '
            + ALIGN + ' } '
            'glyph("B") { compute { tape<int, 500> u; u[0] = 2; } '
            + ALIGN + ' }')
r = compile_source(overlay_src(65034), {'A': RECT, 'B': RECT})
case('E02-overlay-65535-accepted', r.ok and r.codes == []
     and r.resource['storage'] == 65535
     and r.resource['storage_regions']['glyph_ephemeral'] == 500,
     f'codes={r.codes} storage={r.resource.get("storage")} '
     f'regions={r.resource.get("storage_regions")}')
r = compile_source(overlay_src(65035), {'A': RECT, 'B': RECT})
case('E02-overlay-65536-th101', not r.ok and r.codes == ['TH101']
     and r.resource['storage'] == 65536,
     f'codes={r.codes} storage={r.resource.get("storage")}')

# ---------- sibling frames share, chain frames stack (canonical) ----------
params = ', '.join(f'p{i}: int' for i in range(10))
args = ', '.join(str(i) for i in range(10))
sib = (f'fpgm {{ fn f({params}) -> int {{ return p0; }} '
       f'fn g({params}) -> int {{ return p0; }} }} '
       f'prep {{ var x: int = f({args}) + g({args}); }}')
r = compile_source(sib)
case('E02-sibling-frames-share', r.ok
     and r.resource['storage_regions']['frame'] == 10,
     f'regions={r.resource.get("storage_regions")}')
chain = (f'fpgm {{ fn g({params}) -> int {{ return p0; }} '
         f'fn f({params}) -> int {{ return g({args}); }} }} '
         f'prep {{ var x: int = f({args}); }}')
r = compile_source(chain)
case('E02-chain-frames-stack', r.ok
     and r.resource['storage_regions']['frame'] == 29,
     f'regions={r.resource.get("storage_regions")} '
     '(f frame 10 params + 9 spill, g frame 10 below)')

# ---------- shadow slots are canonical, reuse cannot drop them ----------
def shadow_src(tape):
    return (f'tape<int, {tape}> t; '
            'prep { var x: int = 1; var y: int = 2; } '
            'glyph("A") { unsafe(AllowStackGlitch) { '
            f'asm {{ PUSHB[0] 1; PUSHB[0] 99; WS[]; }} }} {ALIGN} }}')
r = compile_source(shadow_src(65531), {'A': RECT})
case('E02-shadow-65535-accepted', r.ok and r.codes == []
     and r.resource['storage'] == 65535
     and r.resource['storage_regions']['shadow'] == 1,
     f'codes={r.codes} storage={r.resource.get("storage")}')
r = compile_source(shadow_src(65532), {'A': RECT})
case('E02-shadow-th101-despite-drop-fit',
     not r.ok and r.codes == ['TH101']
     and r.resource['storage'] == 65536,
     f'codes={r.codes} canonical={r.resource.get("storage")} '
     'dropping shadow would give 65535')

# ---------- adversarial: comment/string decls do not allocate ----------
src = ('prep { var res: int = 0; } glyph("A") { /* '
       + ' '.join(f'var a{i}: int = 1;' for i in range(50))
       + ' */ compute { var a: int = 3; res = a; } ' + ALIGN + ' }')
r, delta = canonical_delta(src)
case('E02-comment-no-alloc', r.ok and r.codes == []
     and r.resource['storage'] == 4 and set(delta.values()) == {3},
     f'codes={r.codes} storage={r.resource.get("storage")} delta={delta}')
# sibling blocks redeclaring the same name: one canonical slot
src = ('prep { var res: int = 0; } glyph("A") { '
       + ' '.join(f'compute {{ var x: int = {i+1}; res += x; }}'
                  for i in range(5))
       + f' {ALIGN} }}')
r, delta = canonical_delta(src)
case('E02-sibling-same-name', r.ok and r.codes == []
     and r.resource['storage'] == 4 and set(delta.values()) == {15},
     f'codes={r.codes} storage={r.resource.get("storage")} delta={delta}')

print(f'{PASS}/{PASS+FAIL} PASS (E02; reference-model scope; '
      'acceptance headline unchanged)')
for u in UNINTEGRATED:
    print(f'FAIL unintegrated: {u}')
sys.exit(0 if FAIL == 0 else 1)
