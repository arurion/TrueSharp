#!/usr/bin/env python3
"""K06 round7 (fullpath): TH238 estimate re-verification (round8 coefficient
follow-up in test_k06_round8.py), asm
residual-depth peak accounting, P=0 dead-clause cleanup.

- TH238 coefficients re-measured at the actual completion
  boundary (P step 1, ftruncnt INSCNT + pedantic err):
  axis cost is amplitude-dependent (old flat 3650 overestimated
  |amp| = 2^31-2 by ~42% of the fragment) and exception
  selection is 6 (singleton) / 11 (range) per interval/point
  (old flat 20 overestimated many-interval cases ~10%).
  Anchored conditions stay ~1-2%; Continuous mid-range k just
  above 2^25 still overestimates up to ~15% (false warnings,
  documented, asserted here as known behaviour -- not a
  completion guarantee either way).
- asm residual depth: sequential composition within a context
  (CLEAR resets, popping into the residual is consumption),
  and the Phase 4 when batch peak is accounted on top of the
  Phase 3 exit depth d_cur (spec 5.2).  A nonzero residual is
  itself TH115; TH102 position is the when fragment so source
  order decides the first fatal in the resource phase.
- P=0: stab in a contour-count-0 glyph is TH069 (spec 5.3);
  the dead P=0 skip / 0-byte glitch / stabRelPeak=0 clauses
  were removed from the spec.

No GA/freeze/completion declaration.  Exit 0 iff all pass.
"""
import os, re, subprocess, sys, tempfile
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

ALIGN = ('VerticalPair.Leftmost.Outer.AlignToGrid(); '
         'HorizontalBar.Middle.Bottom.AlignToGrid();')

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

def stab_src(stepping='Discrete', k=10, disp='default = 0.5.px;',
             select='All', extra=''):
    return (f'unsafe(AllowCorruptor) glyph("A") {{ {ALIGN} {extra}'
            f'stab {{ interval = {k}.frames; stepping = {stepping}; '
            f'select = {select}; displacement {{ {disp} }} }} }}')

def ft(r, contours, t):
    """(err by build, INSCNT glyf count) at host time t."""
    prep = PCS(0) + PCS(t) + op('WS')
    fd, path = tempfile.mkstemp(suffix='.ttf'); os.close(fd)
    try:
        build_outline_font(path, contours, r.bytecode['A'],
                           prep=prep, fpgm=r.fpgm_bytecode)
        errs = {}
        for binary in ('ftrun', 'ftrun2121'):
            o = subprocess.run(
                [os.path.join(_BASE, binary), path, '16', '35',
                 '8088', '1'], capture_output=True, text=True,
                timeout=120)
            m = re.search(r'gid=1 err=(\d+)', o.stdout)
            errs[binary] = int(m.group(1)) if m else -1
        cnt = None
        exe = os.path.join(_BASE, 'ftruncnt')
        if os.path.exists(exe):
            o = subprocess.run(
                [exe, path, '16', '35', '8088', '1'],
                capture_output=True, text=True, timeout=120,
                env=dict(os.environ, INSCNT='1'))
            ins = [int(c) for rng, c in re.findall(
                r'INSCNT range=(\d) count=(\d+)', o.stderr)
                if rng == '3']
            cnt = ins[0] if ins else None
        return errs, cnt
    finally:
        os.unlink(path)

# ---------- estimate coefficients (unit) ----------
# Anchored conditions; compiler8 parity generation refit
# (axis 3650 -> 2700, amp0/huge 2450 -> 1520).
case('est-anchor-disc136',
     stab_all_estimate(136, 'Discrete', 10, 32) == 740000)
case('est-anchor-cont-k10-52',
     stab_all_estimate(52, 'Continuous', 10, 32) == 770400)
# round8: continuous-log lerp term fitted to worst sampled
# r_t (k/3..0.45k), so the k=1e9+7 anchor estimate rises
# from 811200 (r_t~k/2 model) to 869504; compiler8 axis
# refit lowers it to 808704.
case('est-anchor-cont-kbig-16',
     stab_all_estimate(16, 'Continuous', 1000000007, 32) == 808704)
case('est-anchor-amp0-200',
     stab_all_estimate(200, 'Discrete', 10, 0) == 613600)
# Amplitude dependence: monotone falling, near-huge close to
# the huge/zero fast path.
amps = [1, 32, 1000, 1000000, 100000000, 2147483646]
ests = [stab_all_estimate(100, 'Discrete', 10, a) for a in amps]
case('est-amp-monotone-falling',
     ests == sorted(ests, reverse=True)
     and ests[0] == 553600 and ests[-1] == 339200,
     f'ests={ests}')
case('est-amp-huge-unchanged',
     stab_all_estimate(100, 'Discrete', 10, 2147483647) == 309600
     and stab_all_estimate(100, 'Discrete', 10, -2147483648)
     == 309600)
# Exception selection: singleton 6, range 11 per interval/point.
base = stab_all_estimate(100, 'Discrete', 10, 32)
case('est-exc-singleton-6',
     stab_all_estimate(100, 'Discrete', 10, 32,
                       [(i, i, 32, None) for i in range(50)])
     == base + 100 * 50 * 6)
case('est-exc-range-11',
     stab_all_estimate(100, 'Discrete', 10, 32,
                       [(i, i + 4, 32, None)
                        for i in range(0, 100, 10)])
     == base + 100 * 10 * 11)

# ---------- boundary collation (FreeType, P step 1) ----------
# (name, P, kwargs, t, warn, err) -- measured round7.
for name, p, kw, t, warn, err in (
        ('disc-184', 184, dict(), 0, False, 0),
        ('disc-185', 185, dict(), 0, True, 139),
        ('disc-amp0-327', 327, dict(disp='default = 0.px;'),
         0, False, 0),
        ('disc-amp0-328', 328, dict(disp='default = 0.px;'),
         0, True, 139),
        ('cont-k10-67', 67, dict(stepping='Continuous'), 5,
         False, 0),
        ('cont-k10-68-false-warn-1pt', 68,
         dict(stepping='Continuous'), 5, True, 0),
        ('cont-k10-69', 69, dict(stepping='Continuous'), 5,
         True, 139),
        # compiler8: warns from P=20 (worst r_t=k/3 exceeds
        # the cap at P=20); at t=k/2 P=21 still completes.
        ('cont-kbig-19', 19,
         dict(stepping='Continuous', k=1000000007),
         500000003, False, 0),
        ('cont-kbig-21-warn-complete', 21,
         dict(stepping='Continuous', k=1000000007),
         500000003, True, 0),
        ('cont-kbig-22', 22,
         dict(stepping='Continuous', k=1000000007),
         500000003, True, 139),
        # round8 continuous-log lerp term + compiler8 axis
        # refit: warning starts at P=36 (worst sampled r_t
        # exceeds the cap there), while at t=k/2 P=37 still
        # completes.
        ('cont-k33m-35-no-warn', 35,
         dict(stepping='Continuous', k=33554432),
         16777216, False, 0),
        ('cont-k33m-36-warn', 36,
         dict(stepping='Continuous', k=33554432),
         16777216, True, 0),
        ('cont-k33m-38', 38,
         dict(stepping='Continuous', k=33554432),
         16777216, True, 139)):
    r = compile_source(stab_src(**kw), {'A': rect(p)})
    errs, cnt = ft(r, rect(p), t)
    case(f'boundary-{name}',
         r.codes == (['TH238'] if warn else [])
         and errs == {'ftrun': err, 'ftrun2121': err},
         f'codes={r.codes} errs={errs} inscnt={cnt}')

# Estimate vs INSCNT at anchored / refitted conditions (<3%).
for name, p, kw, t, amp in (
        ('disc32-p100', 100, dict(), 0, 32),
        ('disc1000px-p100', 100, dict(disp='default = 1000.px;'),
         0, 64000),
        ('cont-k10-p52', 52, dict(stepping='Continuous'), 5, 32)):
    r = compile_source(stab_src(**kw), {'A': rect(p)})
    _errs, cnt = ft(r, rect(p), t)
    est = stab_all_estimate(p, kw.get('stepping', 'Discrete'),
                            kw.get('k', 10), amp)
    case(f'est-vs-inscnt-{name}',
         cnt is not None and abs(est / cnt - 1) < 0.03,
         f'est={est} inscnt={cnt} ratio={est / cnt:.4f}'
         if cnt else 'no inscnt')

# ---------- asm residual depth + when peak ----------
def when_src(extra='', when_first=False):
    when = ('when (ppem) { in 9..56 => '
            'VerticalPair.Leftmost.Inner.ShiftX(0.5.px); } ')
    body = (when + extra) if when_first else (extra + when)
    return f'glyph("A") {{ {ALIGN} {body} }}'

r = compile_source(when_src(), {'A': rect(40)})
case('when-peak-255-clean',
     r.codes == [] and r.resource.get('peak') == 255
     and r.resource.get('asm_residual_glyph') == [0],
     f'codes={r.codes} peak={r.resource.get("peak")}')
leak = 'unsafe(AllowStackGlitch) { asm { PUSHB[1] 1, 2; } } '
r = compile_source(when_src(leak), {'A': rect(40)})
case('asm-leak-when-peak-257',
     r.codes == ['TH115'] and r.resource.get('peak') == 257
     and r.resource.get('asm_residual_glyph') == [2]
     and 'TH102' in [d.code for d in r.all_diagnostics],
     f'codes={r.codes} peak={r.resource.get("peak")} '
     f'all={[d.code for d in r.all_diagnostics]}')
r = compile_source(when_src(leak, when_first=True), {'A': rect(40)})
case('asm-leak-when-first-th102',
     r.codes == ['TH102'] and r.resource.get('peak') == 257,
     f'codes={r.codes} peak={r.resource.get("peak")}')
for name, extra in (
        ('clear-resets',
         leak + 'unsafe(AllowStackGlitch) { asm { CLEAR[]; } } '),
        ('pop-consumes-residual',
         leak + 'unsafe(AllowStackGlitch) '
                '{ asm { POP[]; POP[]; } } '),
        ('balanced',
         'unsafe(AllowStackGlitch) '
         '{ asm { PUSHB[1] 1, 2; POP[]; POP[]; } } ')):
    r = compile_source(when_src(extra), {'A': rect(40)})
    want = [] if name == 'balanced' else ['TH115']
    case(f'asm-residual-{name}',
         r.codes == want and r.resource.get('peak') == 255
         and r.resource.get('asm_residual_glyph') == [0],
         f'codes={r.codes} peak={r.resource.get("peak")} '
         f'residual={r.resource.get("asm_residual_glyph")}')

# ---------- P=0 dead clauses ----------
for name, src in (
        ('stab', 'unsafe(AllowCorruptor) glyph(" ") '
                 '{ stab { interval = 10.frames; } }'),
        ('rsp', 'unsafe(AllowCorruptor) glyph(" ") '
                '{ stab { interval = 10.frames; '
                'select = RandomSinglePoint; } }'),
        ('glitch', 'unsafe(AllowCorruptor, AllowStackGlitch) '
                   'glyph(" ") { stab { interval = 10.frames; '
                   'inject_bytecode_glitch = true; } }')):
    r = compile_source(src, {' ': []})
    case(f'p0-{name}-th069', r.codes == ['TH069'],
         f'codes={r.codes}')
spec = (Path(_BASE).parent.parent / 'spec'
        / 'truesharp-spec-7.1.0-rc1-draft.md').read_text()
case('spec-p0-dead-clauses-removed',
     '$P == 0$ 時' not in spec
     and '空グリフではスキップ' not in spec
     and '0 バイト（無出力' not in spec
     and '$P = 0$ のとき 0 要素' not in spec)

print(f'{PASS}/{PASS + FAIL} PASS (K06 round7 fullpath)')
sys.exit(1 if FAIL else 0)
