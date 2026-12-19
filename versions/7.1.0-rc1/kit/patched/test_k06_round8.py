#!/usr/bin/env python3
"""K06 round8 (fullpath): static peak uniformity + TH238
mid-k coefficient improvement.

Peak: before round8 only the Phase 4 when batch composed on
the asm residual depth; expression floors were decl/assign
RHS only at entry depth 0, tape-access floors entry depth 0,
and stabRelPeak (9) was not counted.  Now expression floors
(assign/compound RHS with slot-first +1, conditions, return,
Shift displacement, fn bodies), tape-access floors and the
Phase 7 stab floor all compose on d_cur at their execution
point (Phase 3: residual of the last preceding asm block;
Phase 4/7: final glyph residual).  Tape zero-init stays
entry depth 0 (emitted at the prep/glyph head).  Remaining
non-uniformity is documented in fullpath resource_stage:
fn-body floors are entry-relative (call-site base not
composed), align/interpolate/shadow/GS-restore columns have
no floor, MayLeakAsm protection columns unmodelled.

TH238: the lerp term is now continuous in log2(k)
(2050*max(0, log2(k)-25.5) + 900*frac(log2(k)) for
log2(k) > 25) fitted to the worst sampled r_t in
{k/3, 0.4k, k/2} over k = m*2^e (e=20..30,
m in {1,1.25,1.5,1.75,1.99}); measured lerp-term ratio
0.96..1.10 vs 0.87..1.23 for the old bitlen step
(reports/round8-k06.md).  Warning is not a completion
guarantee either way; unsampled r_t may still under-warn
by a few percent.

No GA/freeze/completion declaration.  Exit 0 iff all pass.
"""
import math, os, re, subprocess, sys, tempfile
from pathlib import Path

_BASE = os.environ.get('TS_VT_DIR', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _BASE)
os.chdir(_BASE)
from fullpath import compile_source, stab_all_estimate, STAB_ALL_INS_CAP
from stage2_cases import build_outline_font
from vtlib import op
from tsc import PCS

PASS = FAIL = 0
def case(name, ok, detail=''):
    global PASS, FAIL
    if ok: PASS += 1; print(f'PASS {name} {detail}')
    else: FAIL += 1; print(f'FAIL {name} {detail}')

RECT = [[(100, 0, 1), (500, 0, 1), (500, 700, 1), (100, 700, 1)]]
ALIGN = ('VerticalPair.Leftmost.Outer.AlignToGrid(); '
         'HorizontalBar.Middle.Bottom.AlignToGrid();')

def leak(n):
    # asm block leaving n residual elements (PUSHB[7] = 8)
    parts = []
    while n >= 8:
        parts.append('PUSHB[7] 1,2,3,4,5,6,7,8;')
        n -= 8
    if n:
        parts.append(f'PUSHB[{n - 1}] '
                     + ','.join(['1'] * n) + ';')
    return ('unsafe(AllowStackGlitch) { asm { '
            + ' '.join(parts) + ' } } ')

def show(src):
    return compile_source(src, {'A': RECT})

# --- expression floors compose on residual ---
r = show(f'glyph("A") {{ {ALIGN} compute {{ var x: int = 1000000; '
         f'var y: int = x >> 3; }} }}')
case('expr-assign-peak65-slot-first',
     r.codes == [] and r.resource.get('peak') == 65,
     f'codes={r.codes} peak={r.resource.get("peak")}')
r = show(f'glyph("A") {{ {ALIGN} {leak(249)} compute '
         f'{{ var x: int = 1000000; var y: int = x >> 3; }} }}')
case('leak249+expr-peak314-th102',
     r.codes == ['TH115'] and r.resource.get('peak') == 314
     and 'TH102' in [d.code for d in r.all_diagnostics],
     f'codes={r.codes} peak={r.resource.get("peak")}')
r = show(f'glyph("A") {{ {ALIGN} compute {{ var x: int = 1000000; '
         f'var y: int = x >> 3; }} {leak(249)} }}')
# round9: peak 250 = leak 249 + Phase 3 exit RestoreDefaultGS
# push (+1); the expression before the leak still does not
# compose (no 314), and no TH102 is invented.
case('expr-before-leak-no-false-compose',
     r.codes == ['TH115'] and r.resource.get('peak') == 250
     and 'TH102' not in [d.code for d in r.all_diagnostics],
     f'codes={r.codes} peak={r.resource.get("peak")}')
r = show(f'glyph("A") {{ {ALIGN} {leak(249)} compute '
         f'{{ var x: int = 1000000; var y: int = 0; y += x >> 3; }} }}')
# round9: 315 = leak 249 + slot + old value under the RHS
# peak 64 (compound assign stacks both; round8 counted 314).
case('leak+compound-assign-th102',
     r.resource.get('peak') == 315
     and 'TH102' in [d.code for d in r.all_diagnostics],
     f'codes={r.codes} peak={r.resource.get("peak")}')
# CLEAR between leak and expression resets composition
r = show(f'glyph("A") {{ {ALIGN} {leak(249)} '
         f'unsafe(AllowStackGlitch) {{ asm {{ CLEAR[]; }} }} '
         f'compute {{ var x: int = 1000000; var y: int = x >> 3; }} }}')
case('clear-resets-expr-compose',
     r.resource.get('peak') == 249
     and 'TH102' not in [d.code for d in r.all_diagnostics],
     f'codes={r.codes} peak={r.resource.get("peak")}')

# --- previously uncounted expression contexts ---
r = show(f'glyph("A") {{ {ALIGN} compute {{ var x: int = 1000000; '
         f'if (x >> 3 > 0) {{ var y: int = 1; }} }} }}')
case('cond-expr-peak64',
     r.codes == [] and r.resource.get('peak') == 64,
     f'codes={r.codes} peak={r.resource.get("peak")}')
r = show(f'glyph("A") {{ {ALIGN} compute {{ var x: int = 1000000; '
         f'for (var i: int = 0; x >> 3 > i; i += 1) {{ }} }} }}')
case('for-cond-expr-peak64',
     r.resource.get('peak', 0) >= 64,
     f'codes={r.codes} peak={r.resource.get("peak")}')
r = show(f'fpgm {{ fn f(a: int) -> int {{ return a >> 3; }} }} '
         f'glyph("A") {{ {ALIGN} compute {{ var y: int = f(1000000); }} }}')
# round9: 65 = slot-first store (1) + peak_internal(f)=64
# composed at the call site (round8 counted the fn body
# entry-relative as 64).
case('fn-return-expr-peak65',
     r.codes == [] and r.resource.get('peak') == 65,
     f'codes={r.codes} peak={r.resource.get("peak")}')
r = show(f'glyph("A") {{ {ALIGN} compute {{ var x: int = 1000000; '
         f'VerticalPair.Leftmost.Inner.ShiftX(cast<px>(x >> 3)); }} }}')
case('shift-disp-expr-counted',
     r.codes == [] and r.resource.get('peak', 0) >= 64,
     f'codes={r.codes} peak={r.resource.get("peak")}')
r = show(f'prep {{ {leak(249)} var x: int = 1000000; '
         f'var y: int = x >> 3; }} glyph("A") {{ {ALIGN} }}')
case('prep-leak+expr-th102',
     r.resource.get('peak') == 314
     and 'TH102' in [d.code for d in r.all_diagnostics],
     f'codes={r.codes} peak={r.resource.get("peak")}')

# --- tape access floor composes; init stays entry 0 ---
r = show('tape<int,100> t; glyph("A") { ' + ALIGN +
         ' compute { var i: int = 3; var y: int = t[i]; } }')
case('tape-access-peak3',
     r.codes == [] and r.resource.get('peak') == 3,
     f'codes={r.codes} peak={r.resource.get("peak")}')
r = show('tape<int,100> t; glyph("A") { ' + ALIGN + f' {leak(254)} '
         'compute { var i: int = 3; var y: int = t[i]; } }')
case('leak254+tape-access-peak257-th102',
     r.codes == ['TH115'] and r.resource.get('peak') == 257
     and 'TH102' in [d.code for d in r.all_diagnostics],
     f'codes={r.codes} peak={r.resource.get("peak")}')

# --- stabRelPeak floor (Phase 7, final residual) ---
r = show(f'unsafe(AllowCorruptor) glyph("A") {{ {ALIGN} '
         f'stab {{ interval = 10.frames; }} }}')
case('stab-peak9',
     r.codes == [] and r.resource.get('peak') == 9,
     f'codes={r.codes} peak={r.resource.get("peak")}')
r = show(f'unsafe(AllowCorruptor) glyph("A") {{ {ALIGN} {leak(249)} '
         f'stab {{ interval = 10.frames; }} }}')
case('leak249+stab-peak258-th102',
     r.codes == ['TH115'] and r.resource.get('peak') == 258
     and 'TH102' in [d.code for d in r.all_diagnostics],
     f'codes={r.codes} peak={r.resource.get("peak")}')

# --- TH238 coefficient: unit values ---
case('est-k33m-35-no-warn',
     stab_all_estimate(35, 'Continuous', 33554432, 32) == 984200
     <= STAB_ALL_INS_CAP)
case('est-k33m-36-warn',
     stab_all_estimate(36, 'Continuous', 33554432, 32) == 1012000
     > STAB_ALL_INS_CAP)
case('est-kbig-20-warn',
     stab_all_estimate(20, 'Continuous', 1000000007, 32) == 1008080
     > STAB_ALL_INS_CAP)
case('est-k10-compiler8-axis',
     stab_all_estimate(52, 'Continuous', 10, 32) == 770400)
# continuity at k = 2^25: no bitlen jump
e_below = stab_all_estimate(16, 'Continuous', 33554431, 32)
e_at = stab_all_estimate(16, 'Continuous', 33554432, 32)
e_above = stab_all_estimate(16, 'Continuous', 33554433, 32)
case('est-continuous-at-2pow25',
     abs(e_at - e_below) < 20000 and abs(e_above - e_at) < 20000,
     f'below={e_below} at={e_at} above={e_above}')
# Not monotone in k: the mantissa term resets at powers of
# two, as the measured worst-r_t cost does (k=1.99*2^25
# measured above k=2^26).  Dips stay bounded (<10%).
ks = [int(m * (1 << e)) for e in range(20, 31)
      for m in (1.0, 1.25, 1.5, 1.75, 1.99)]
ests = [stab_all_estimate(16, 'Continuous', k, 32) for k in ks]
dips = [b / a for a, b in zip(ests, ests[1:]) if b < a]
case('est-mantissa-dips-bounded',
     all(d > 0.9 for d in dips),
     f'dips={[round(d, 3) for d in dips]}')

# --- TH238 measured slope vs estimate (worst sampled r_t) ---
def rect(p):
    pts = []
    for i in range(p):
        s = i / p * 4
        side = int(s) % 4
        f = s - int(s)
        x, y = [(100 + 400 * f, 0), (500, 700 * f),
                (500 - 400 * f, 700), (100, 700 - 700 * f)][side]
        pts.append((round(x), round(y), 1))
    return [pts]

def inscnt(k, p, t):
    src = (f'unsafe(AllowCorruptor) glyph("A") {{ {ALIGN} '
           f'stab {{ interval = {k}.frames; stepping = Continuous; '
           f'select = All; displacement {{ default = 0.5.px; }} }} }}')
    r = compile_source(src, {'A': rect(p)})
    prep = PCS(0) + PCS(t) + op('WS')
    fd, path = tempfile.mkstemp(suffix='.ttf'); os.close(fd)
    try:
        build_outline_font(path, rect(p), r.bytecode['A'],
                           prep=prep, fpgm=r.fpgm_bytecode)
        o = subprocess.run(
            [os.path.join(_BASE, 'ftruncnt'), path, '16', '35',
             '8088', '1'], capture_output=True, text=True,
            timeout=120, env=dict(os.environ, INSCNT='1'))
        ins = [int(c) for rng, c in
               re.findall(r'INSCNT range=(\d) count=(\d+)', o.stderr)
               if rng == '3']
        return ins[0] if ins else None
    finally:
        os.unlink(path)

# Slope (per point) at worst sampled r_t vs estimate slope;
# fragment-level ratio must stay within the round8 band.
for k in (33554432, 67108864, 268435456, 1000000007, 2136746229):
    worst_slope = 0
    for frac in (1 / 3, 0.4, 0.5):
        t = int(k * frac)
        c8, c16 = inscnt(k, 8, t), inscnt(k, 16, t)
        worst_slope = max(worst_slope, (c16 - c8) / 8)
    est_slope = (stab_all_estimate(16, 'Continuous', k, 32)
                 - stab_all_estimate(8, 'Continuous', k, 32)) / 8
    ratio = est_slope / worst_slope
    case(f'est-slope-k{k}', 0.95 <= ratio <= 1.08,
         f'est_slope={est_slope:.0f} worst_slope={worst_slope:.0f} '
         f'ratio={ratio:.3f}')

print(f'{PASS}/{PASS + FAIL} PASS (K06 round8 fullpath)')
sys.exit(1 if FAIL else 0)
