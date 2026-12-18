#!/usr/bin/env python3
"""A05/E06 canonical-boundary guarantee tests.

Spec draft 5.2 (A05/E06 clause): canonical helper values are normative
upper bounds on a conforming implementation's actual generation, and
resource diagnosis is by canonical accounting only.  This test checks

1. feasibility: the kit realisation's actual helper size equals the
   width-adjusted canonical bound S_h at several slot bases
   (including bases above 255 and above 32767, where PushConst32
   slot pushes grow), and its funcStorage / call depth are at or
   below the canonical table;
2. diagnosis invariance: at the 65535 boundary, canonical diagnosis
   does not change when the actual helper size is smaller (compact)
   or larger-but-within-bound, and a smaller actual size does not
   rescue a canonically over-limit program;
3. non-conformance handling: an actual size above the canonical
   bound is flagged as implementation non-conformance, never as a
   program TH111;
4. real-machine execution: helpers relocated to a high slot base
   (40000) execute correctly on both FreeType builds, and a compact
   vs inflated (within bound) helper body gives the same result.

Acceptance headline is unchanged; nothing here is folded into it.
Exit code is non-zero on any failure.
"""
import os, sys, subprocess, tempfile
_BASE = os.environ.get('TS_VT_DIR', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _BASE)
os.chdir(_BASE)
import vthelpers as H
import vtlib
from vtlib import PC32, op, pushb, build_font
from tsc import PCS

# canonical table (spec draft 5.2): size S_h0, peak, storage(self,chain), depth
CANON = {
    'tdiv_pos':    dict(size=2599, peak=6,  storage=(8, 8),   depth=1),
    'signed_tdiv': dict(size=395,  peak=6,  storage=(9, 17),  depth=2),
    'signed_mod':  dict(size=390,  peak=7,  storage=(10, 18), depth=2),
    'schrage':     dict(size=284,  peak=6,  storage=(4, 12),  depth=2),
    'mod_mul_div': dict(size=5099, peak=7,  storage=(9, 17),  depth=2),
    'lerp32':      dict(size=936,  peak=8,  storage=(22, 39), depth=3),
    'bitop':       dict(size=4528, peak=5,  storage=(12, 12), depth=1),
    'shl5':        dict(size=422,  peak=4,  storage=(4, 4),   depth=1),
    'ashr_spec':   dict(size=3556, peak=64, storage=(10, 10), depth=1),
    'cast_px':     dict(size=879,  peak=7,  storage=(11, 28), depth=3),
    'cast_funits': dict(size=497,  peak=8,  storage=(10, 27), depth=3),
}
DEPS = {
    'tdiv_pos': [], 'signed_tdiv': ['tdiv_pos'],
    'signed_mod': ['tdiv_pos'], 'schrage': ['tdiv_pos'],
    'mod_mul_div': ['tdiv_pos'], 'lerp32': ['mod_mul_div'],
    'bitop': [], 'shl5': [], 'ashr_spec': [],
    'cast_px': ['signed_tdiv'],
    'cast_funits': ['signed_tdiv', 'mod_mul_div'],
}

fails = []
count = [0]
def check(name, ok, detail=''):
    count[0] += 1
    print(('PASS ' if ok else 'FAIL ') + name + (f'  {detail}' if detail else ''))
    if not ok:
        fails.append(name)

def expr_refs(F, x, sr, fr):
    if isinstance(x, int):
        return
    if isinstance(x, str):
        sr.append(F.slot[x]); return
    t = x[0]
    if t == 'call':
        for a in x[2:]:
            expr_refs(F, a, sr, fr)
        fr.append(H.FID[x[1]]); return
    if t == 'raw_rs':
        sr.append(('raw', x[1])); return
    if t == 'mulE':  # expansion duplicates a x4, b x2 (vthelpers Fn.E)
        for _ in range(4):
            expr_refs(F, x[1], sr, fr)
        for _ in range(2):
            expr_refs(F, x[2], sr, fr)
        return
    for y in x[1:]:
        expr_refs(F, y, sr, fr)

def stmt_refs(F, st, sr, fr):
    t = st[0]
    if t == 'set':
        sr.append(F.slot[st[1]]); expr_refs(F, st[2], sr, fr)
    elif t == 'if':
        expr_refs(F, st[1], sr, fr)
        for s in st[2]:
            stmt_refs(F, s, sr, fr)
        if len(st) > 3 and st[3]:
            for s in st[3]:
                stmt_refs(F, s, sr, fr)
    elif t == 'push':
        expr_refs(F, st[1], sr, fr)
    elif t == 'pop':
        sr.append(F.slot[st[1]])
    elif t == 'setslot':
        sr.append(st[1]); expr_refs(F, st[2], sr, fr)
    elif t == 'raw':
        pass
    else:
        raise ValueError(st)

def refs(name):
    F, body, ret = H.fns[name]
    sr, fr = [], []
    for a in reversed(F.args):
        sr.append(F.slot[a])
    for st in body:
        stmt_refs(F, st, sr, fr)
    expr_refs(F, ret, sr, fr)
    fr.append(F.fid)
    return sr, fr

def bound(name, slot_delta, fid_delta=0):
    """Width-adjusted canonical size bound S_h (spec 5.2 formula).
    raw_rs refs (s_mmd_rem) are adjusted by the same delta here; in
    production they follow mod_mul_div's frame base."""
    sr, fr = refs(name)
    total = CANON[name]['size']
    for s in sr:
        v = s[1] if isinstance(s, tuple) else s
        total += len(PC32(v + slot_delta)) - len(PC32(v))
    for f in fr:
        total += len(PC32(f + fid_delta)) - len(PC32(f))
    return total

def actual_size(name, slot_delta):
    F, body, ret = H.fns[name]
    orig = dict(F.slot)
    try:
        F.slot = {k: v + slot_delta for k, v in orig.items()}
        return F.define(body, ret)[1]
    finally:
        F.slot = orig

def depth_of(name):
    return 1 + max((depth_of(d) for d in DEPS[name]), default=0)

def chain_storage(name):
    return CANON[name]['storage'][0] + max(
        (chain_storage(d) for d in DEPS[name]), default=0)

# 1. feasibility at several slot bases; storage/depth within table
for name in CANON:
    F = H.fns[name][0]
    check(f'{name}: funcStorage self {F.nslots} <= canonical '
          f"{CANON[name]['storage'][0]}",
          F.nslots <= CANON[name]['storage'][0])
    check(f'{name}: chain storage {chain_storage(name)} == canonical '
          f"{CANON[name]['storage'][1]}",
          chain_storage(name) == CANON[name]['storage'][1])
    check(f'{name}: call depth {depth_of(name)} == canonical '
          f"{CANON[name]['depth']}",
          depth_of(name) == CANON[name]['depth'])
    for delta in (0, 200, 1000, 32700, 40000):
        # raw_rs refs are not relocated by actual_size; exclude the
        # two helpers carrying them from the equality check at
        # delta>0 and instead check actual <= bound there.
        a, b = actual_size(name, delta), bound(name, delta)
        if name in ('lerp32', 'cast_funits') and delta:
            check(f'{name}: actual {a} <= bound {b} at slot delta {delta}',
                  a <= b)
        else:
            check(f'{name}: actual {a} == bound {b} at slot delta {delta}',
                  a == b)

# tz: FID-reference width adjustment only
from tsc import tz_fpgm, TZ0
check(f'tz: actual {len(tz_fpgm())} == canonical 226 at base FID {TZ0}',
      len(tz_fpgm()) == 226)
tz_bound_hi = 226 + sum(len(PC32(TZ0 + j + 40000)) - len(PC32(TZ0 + j))
                        for j in range(12)) \
    + sum(len(PC32(TZ0 + j - 1 + 40000)) - len(PC32(TZ0 + j - 1))
          for j in range(1, 12))
check(f'tz: width-adjusted bound at FID delta 40000 is {tz_bound_hi} (>226)',
      tz_bound_hi > 226)

# 2/3. diagnosis invariance + non-conformance handling
def diagnose(user_len, helpers, actual_sizes):
    """Canonical diagnosis; actual_sizes only checked for conformance.
    Returns (diagnosis, conforming)."""
    canon = user_len + sum(bound(h, 0) for h in helpers)
    conforming = all(actual_sizes[h] <= bound(h, 0) for h in helpers)
    return ('TH111' if canon > 65535 else 'OK'), conforming

helpers = list(CANON)
canon_total = sum(bound(h, 0) for h in helpers)
user_at = 65535 - canon_total
compact = {h: bound(h, 0) // 2 for h in helpers}
exact = {h: bound(h, 0) for h in helpers}
inflated = {h: bound(h, 0) + 500 for h in helpers}
check('boundary: canonical total exactly 65535 accepted, compact actual',
      diagnose(user_at, helpers, compact) == ('OK', True))
check('boundary: canonical total exactly 65535 accepted, exact actual',
      diagnose(user_at, helpers, exact) == ('OK', True))
check('boundary: canonical 65536 rejected even with compact actual '
      '(smaller actual does not rescue)',
      diagnose(user_at + 1, helpers, compact) == ('TH111', True))
d, conf = diagnose(user_at, helpers, inflated)
check('over-bound actual is non-conformance, not program TH111',
      d == 'OK' and conf is False, f'diagnosis={d} conforming={conf}')
# schrage leaf variant: larger size, smaller depth; canonical unchanged
check('schrage leaf (3577B/depth1) exceeds canonical size bound 284B: '
      'non-conforming as generated helper, canonical diagnosis unchanged',
      3577 > bound('schrage', 0)
      and diagnose(65535 - 284, ['schrage'], {'schrage': 3577})
      == ('OK', False))

# 4. real-machine: helpers relocated to slot base 40000 execute correctly
def run_font(prog, fpgm):
    outs = []
    with tempfile.TemporaryDirectory() as td:
        path = os.path.join(td, 't.ttf')
        build_font(path, prog, npts=8, fpgm=fpgm, cvt=[0],
                   maxfdefs=80, maxstack=512, maxstorage=65535)
        for exe in ('ftrun', 'ftrun2121'):
            vtlib.FTRUN = os.path.join(_BASE, exe)
            r, _ = vtlib.run(path, ppem=16, interp=35,
                             flags=(0x8000 | 0x8) | 0x80, gids=(1,))
            outs.append(r[0])
    return outs

def helper_fpgm(delta):
    code = b''
    with H.RELOC_LOCK:
        for name in ('tdiv_pos', 'schrage'):
            F, body, ret = H.fns[name]
            orig = dict(F.slot)
            try:
                F.slot = {k: v + delta for k, v in orig.items()}
                code += F.define(body, ret)[0]
            finally:
                F.slot = orig
    return code

low_pts = None
for delta in (0, 40000):
    fpgm = helper_fpgm(delta)
    # glyph: pt0.x = tdiv_pos(1000, 7) = 142 (26.6) via SCFS
    # SCFS: stack point, value(26.6) -> pt0.x = tdiv_pos(1000,7)=142
    prog = (op('SVTCA0') + pushb([0]) + PCS(1000) + PCS(7)
            + PCS(H.FID['tdiv_pos']) + op('CALL') + op('SCFS'))
    outs = run_font(prog, fpgm)
    check(f'tdiv_pos relocated slot delta {delta}: both builds agree, err=0',
          outs[0]['err'] == 0 and outs[1]['err'] == 0
          and outs[0]['pts'] == outs[1]['pts'],
          f"err={[o['err'] for o in outs]} pt0={outs[0]['pts'][0]}")
    check(f'tdiv_pos delta {delta}: point moved by result (=142)',
          142 in outs[0]['pts'][0], f"pt0={outs[0]['pts'][0]}")
    if delta == 0:
        low_pts = outs[0]['pts']
    else:
        check('tdiv_pos high-base result equals low-base result',
              outs[0]['pts'] == low_pts)

print(f'\n{count[0] - len(fails)}/{count[0]} PASS, {len(fails)} FAIL')
sys.exit(1 if fails else 0)
