#!/usr/bin/env python3
"""K06 round 2 (fullpath stab): select=All total-instruction cap
and Continuous Storage accounting.

- Boolean conditions in the stab fragment used bitwise '|'/'&',
  calling the 31-stage unrolled bitop helper on every point/axis
  (disp_assign guard, exception-interval selection).  Logical
  or/and restores the spec 5.6.2(3) measured completion boundary
  (Discrete ~184, Continuous ~68 at r=5/k=10, ~91 at r=0,
  ~19 at k=1e9+7 r=k/3; compiler8 parity generation,
  was 138/54/68/19); before the fix fullpath truncated at
  Discrete P~89 / Continuous P~45 (r=0).
- Executed instructions for select=All are O(P) by semantics and
  cannot be made O(1); the FreeType 1M cap is instead a normative
  compile-time diagnostic: TH238 warning (reserved warning code,
  spec 7.1) when stab_all_estimate -- fitted to ftruncnt INSCNT
  measurements, worst case over host time -- exceeds the cap for
  the stab fragment alone.  Not fatal: the cap is a FreeType
  implementation limit and partial displacement is existing
  accepted behaviour.  No warning is not a completion guarantee
  (other glyph code adds on top).
- Continuous Storage accounting is a flat 20 slots, O(1) in P,
  matching the 20 named vars generation actually uses; the old
  max(20, 16+4P) dummy field reservation is gone.  This diverges
  from spec draft 5.6.2(8) as written; the spec rewrite is
  proposed in reports/round2-k06.md (spec not edited here).

Reference-model scope; no GA/freeze/completion declaration.
Exit 0 iff all pass (known unintegrated areas print as FAIL).
"""
import math, os, re, subprocess, sys, tempfile
from fractions import Fraction

_BASE = os.environ.get('TS_VT_DIR', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _BASE)
os.chdir(_BASE)
from fullpath import (compile_source, stab_all_estimate,
                      STAB_ALL_INS_CAP, UNINTEGRATED)
from stage2_cases import RECT, run_outline, build_outline_font
from vtlib import op
from tsc import PCS

PASS = FAIL = 0
def case(name, ok, detail=''):
    global PASS, FAIL
    if ok: PASS += 1; print(f'PASS {name} {detail}')
    else: FAIL += 1; print(f'FAIL {name} {detail}')

ALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid();')

def subdiv_rect(p):
    pts = []; per = p // 4
    for i in range(per): pts.append((100 + 400 * i // per, 0, 1))
    for i in range(per): pts.append((500, 700 * i // per, 1))
    for i in range(per): pts.append((500 - 400 * i // per, 700, 1))
    for i in range(per): pts.append((100, 700 - 700 * i // per, 1))
    return [pts]

def stab_src(stepping='Discrete', k=10, disp='default = 0.5.px;',
             select='All', pre='', extra=''):
    return (f'unsafe(AllowCorruptor) glyph("A") {{ {ALIGN} {pre}{extra}'
            f'stab {{ interval = {k}.frames; stepping = {stepping}; '
            f'select = {select}; displacement {{ {disp} }} }} }}')

def compile_p(p, **kw):
    return compile_source(stab_src(**kw), {'A': subdiv_rect(p)})

# ---------- estimate formula (unit) ----------
case('est-disc-boundary',
     stab_all_estimate(184, 'Discrete', 10, 32) <= STAB_ALL_INS_CAP
     < stab_all_estimate(192, 'Discrete', 10, 32),
     f"184={stab_all_estimate(184, 'Discrete', 10, 32)} "
     f"192={stab_all_estimate(192, 'Discrete', 10, 32)}")
case('est-cont-k10-boundary',
     stab_all_estimate(64, 'Continuous', 10, 32) <= STAB_ALL_INS_CAP
     < stab_all_estimate(68, 'Continuous', 10, 32),
     f"64={stab_all_estimate(64, 'Continuous', 10, 32)} "
     f"68={stab_all_estimate(68, 'Continuous', 10, 32)}")
case('est-cont-kbig-boundary',
     stab_all_estimate(16, 'Continuous', 1000000007, 32)
     <= STAB_ALL_INS_CAP
     < stab_all_estimate(20, 'Continuous', 1000000007, 32),
     f"16={stab_all_estimate(16, 'Continuous', 1000000007, 32)} "
     f"20={stab_all_estimate(20, 'Continuous', 1000000007, 32)}")
case('est-cont-k1-is-discrete',
     stab_all_estimate(100, 'Continuous', 1, 32)
     == stab_all_estimate(100, 'Discrete', 1, 32))
case('est-k-monotone',
     stab_all_estimate(20, 'Continuous', 2, 32)
     < stab_all_estimate(20, 'Continuous', 10, 32)
     < stab_all_estimate(20, 'Continuous', 100000, 32)
     < stab_all_estimate(20, 'Continuous', 1000000007, 32))
case('est-amp0-cheaper',
     stab_all_estimate(324, 'Discrete', 10, 0) <= STAB_ALL_INS_CAP
     < stab_all_estimate(328, 'Discrete', 10, 0)
     and stab_all_estimate(100, 'Discrete', 10, 2147483647)
     == stab_all_estimate(100, 'Discrete', 10, 0))
case('est-exc-interval-cost',
     stab_all_estimate(200, 'Discrete', 10, 0,
                       [(0, 199, 128, None)]) > STAB_ALL_INS_CAP
     and stab_all_estimate(200, 'Discrete', 10, 0,
                           [(0, 199, 128, 'X')])
     < stab_all_estimate(200, 'Discrete', 10, 0,
                         [(0, 199, 128, None)]))

# ---------- Storage accounting O(1) in P ----------
for stepping in ('Discrete', 'Continuous'):
    rs = [compile_p(p, stepping=stepping) for p in (20, 52, 200)]
    case(f'storage-flat-{stepping}',
         all(r.resource.get('stab_slots') == {'A': 20} for r in rs)
         and len({r.resource['storage'] for r in rs}) == 1
         and len({r.resource['storage_regions']['glyph_ephemeral']
                  for r in rs}) == 1
         and all(r.resource.get('storage_match') is True for r in rs),
         f"storage={[r.resource['storage'] for r in rs]} "
         f"slots={[r.resource.get('stab_slots') for r in rs]}")
r = compile_p(200, stepping='Continuous', select='RandomSinglePoint')
case('storage-flat-rsp',
     r.resource.get('stab_slots') == {'A': 20}
     and r.resource.get('storage_match') is True,
     f"slots={r.resource.get('stab_slots')}")

# ---------- TH238 warning boundaries ----------
for name, p, kw, warn in (
        ('disc-184', 184, dict(stepping='Discrete'), False),
        ('disc-192', 192, dict(stepping='Discrete'), True),
        ('cont-k10-64', 64, dict(stepping='Continuous'), False),
        ('cont-k10-72', 72, dict(stepping='Continuous'), True),
        ('cont-kbig-16', 16,
         dict(stepping='Continuous', k=1000000007), False),
        ('cont-kbig-20', 20,
         dict(stepping='Continuous', k=1000000007), True),
        ('rsp-cont-200', 200,
         dict(stepping='Continuous', select='RandomSinglePoint'),
         False),
        ('disc-amp0-324', 324,
         dict(stepping='Discrete', disp='default = 0.px;'), False),
        ('disc-amp0-328', 328,
         dict(stepping='Discrete', disp='default = 0.px;'), True),
        ('cont-k1-184', 184, dict(stepping='Continuous', k=1), False),
        ('cont-k1-192', 192, dict(stepping='Continuous', k=1), True)):
    r = compile_p(p, **kw)
    case(f'th238-{name}',
         r.ok and len(r.font_bytes) > 0
         and r.codes == (['TH238'] if warn else []),
         f'codes={r.codes} ok={r.ok} font={len(r.font_bytes)}')

# one warning per over-cap glyph
def _glyph(name):
    return (f'unsafe(AllowCorruptor) glyph("{name}") {{ {ALIGN} '
            'stab { interval = 10.frames; stepping = Discrete; '
            'select = All; displacement { default = 0.5.px; } } }')
r = compile_source(_glyph('A') + _glyph('B'),
                   {'A': subdiv_rect(192), 'B': subdiv_rect(192)})
case('th238-per-glyph',
     r.codes == ['TH238', 'TH238']
     and [d.glyph for d in r.diagnostics] == [0, 1] and r.ok,
     f'codes={r.codes}')

# warning is suppressed by (never emitted past) a fatal
r = compile_source(stab_src(extra='Foo.Bar.AlignToGrid(); '),
                   {'A': subdiv_rect(192)})
case('th238-suppressed-by-fatal',
     r.codes == ['TH004'] and not r.ok, f'codes={r.codes}')

# ---------- FreeType correspondence (both builds + INSCNT) ----------
def ft_err_count(r, contours, t):
    """(errs by build, INSCNT glyf count or None) at host time t."""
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

for name, p, kw, t, warn in (
        ('disc-184', 184, dict(stepping='Discrete'), 0, False),
        ('disc-192', 192, dict(stepping='Discrete'), 0, True),
        ('cont-k10-64-r5', 64, dict(stepping='Continuous'), 5, False),
        ('cont-k10-72-r5', 72, dict(stepping='Continuous'), 5, True),
        # round8: estimate is worst-r_t (k/3) fitted, so the
        # INSCNT closeness check runs at t=k/3, not k/2.
        ('cont-kbig-16', 16, dict(stepping='Continuous',
                                   k=1000000007), 333333002, False),
        ('cont-kbig-20', 20, dict(stepping='Continuous',
                                   k=1000000007), 333333002, True)):
    r = compile_p(p, **kw)
    errs, cnt = ft_err_count(r, subdiv_rect(p), t)
    est = stab_all_estimate(p, kw['stepping'], kw.get('k', 10), 32)
    case(f'ft-{name}',
         r.codes == (['TH238'] if warn else [])
         and all(e == (139 if warn else 0) for e in errs.values()),
         f'codes={r.codes} errs={errs} inscnt={cnt} est={est}')
    if not warn:
        case(f'ft-{name}-estimate-close',
             cnt is not None and abs(cnt - est) <= 0.05 * est,
             f'inscnt={cnt} est={est}')

# ---------- semantics unchanged (logical or/and) ----------
def _adv(x):
    y = 16807 * (x % 127773) - 2836 * (x // 127773)
    return y + 2147483647 if y < 0 else y

def field_all(s, amps, gid=1):
    x = ((s ^ (gid * 32749)) & 0x7fffffff) % 2147483646 + 1
    x = _adv(x)  # warmup X1
    out = []
    for amp, mask in amps:
        x = _adv(x); ux = x
        x = _adv(x); uy = x
        def d(u, a):
            if a == 0:
                return 0
            mag = (u - 1) if abs(a) >= 2147483647 \
                else (u - 1) % (abs(a) + 1)
            return ((1 if u % 2 == 0 else -1)
                    * (1 if a >= 0 else -1) * mag)
        out.append((d(ux, amp if mask in (None, 'X') else 0),
                    d(uy, amp if mask in (None, 'Y') else 0)))
    return out

def lerp(a, b, r, k):
    v = Fraction((k - r) * a + r * b, k)
    return (int(math.floor(abs(v) + Fraction(1, 2)))
            * (1 if v >= 0 else -1))

def expected_all(base, t, k, stepping, amps):
    s, r = t // k, t - (t // k) * k
    d0 = field_all(s, amps)
    if stepping == 'Discrete' or k < 2:
        return [(base[i][0] + d0[i][0], base[i][1] + d0[i][1])
                for i in range(len(base))]
    d1 = field_all(s + 1, amps)
    return [(base[i][0] + lerp(d0[i][0], d1[i][0], r, k),
             base[i][1] + lerp(d0[i][1], d1[i][1], r, k))
            for i in range(len(base))]

base_r = compile_source(f'glyph("A") {{ {ALIGN} }}')
base_rect = run_outline(RECT, base_r.bytecode['A'], ppem=16)['ftrun']
for name, kw, amps, ts in (
        ('disc-default', dict(stepping='Discrete', k=5),
         [(32, None)] * 4, (0, 1, 6, -1, -7, 23)),
        ('cont-default', dict(stepping='Continuous', k=3),
         [(32, None)] * 4, (0, 1, 2, 4, -1, -4, 8)),
        ('disc-exc-alias',
         dict(stepping='Discrete', k=1,
              disp='default = 0.px; exceptions = { e => 2.px };',
              pre='val e = VerticalPair.Leftmost.Inner; '),
         [(0, None), (128, 'X'), (128, 'X'), (0, None)],
         (0, 1, 3, -1, 7)),
        ('cont-exc-alias',
         dict(stepping='Continuous', k=3,
              disp='default = 0.25.px; exceptions = { e => -1.px };',
              pre='val e = VerticalPair.Leftmost.Inner; '),
         [(16, None), (-64, 'X'), (-64, 'X'), (16, None)],
         (0, 1, 2, -1, 10))):
    r = compile_source(stab_src(**kw))
    bad = []
    if r.codes:
        bad = [('codes', r.codes)]
    else:
        for t in ts:
            prep = PCS(0) + PCS(t) + op('WS')
            pts = run_outline(RECT, r.bytecode['A'], ppem=16,
                              prep=prep, fpgm=r.fpgm_bytecode)
            exp = expected_all(base_rect, t, kw['k'],
                               kw['stepping'], amps)
            if not all(pts[b] == exp for b in pts):
                bad.append((t, exp, pts))
    case(f'model-{name}', not bad, f'bad={bad[:1]}')

print(f'{PASS}/{PASS + FAIL} PASS')
for u in UNINTEGRATED:
    print('FAIL unintegrated:', u)
sys.exit(1 if FAIL else 0)
