#!/usr/bin/env python3
"""K06 (fullpath stab): RandomSinglePoint O(1) generation,
font_bytes synthesis for long glyph programs, stab exception
alias LHS.

- RandomSinglePoint generation is O(exceptions), not O(P): the
  dynamic target is SHPIXed directly, exception amplitude / axis
  mask is selected by comparing the target against the exception
  points, Continuous interpolates both the old and the new
  target, and there is no default == 0 short-circuit.  P = 1000
  generates (previously TH111 at P>=110 Discrete / P>=54
  Continuous) with code size essentially independent of P.
  Random consumption order (seed, warmup, target, ux, uy per
  field), t != 0, negative t and k == 1 are preserved; the
  FreeType outline is checked against the reference model.
- A glyph program longer than 32767 bytes (uint16
  instructionLength up to 65535) synthesizes into font_bytes
  instead of being silently swallowed into ok + empty
  font_bytes (fontTools packs the length as signed '>h');
  synthesis failure in general is a TH111 diagnostic stop.
  The 300-vertex when case (60126-byte program) is checked
  end to end, including FreeType acceptance of font_bytes.
- A stab exception LHS written through an alias (or
  parenthesized) resolves to the same generation as the
  concrete chain instead of being silently dropped.

Reference-model scope; no GA/freeze/completion declaration.
Exit 0 iff all pass (known unintegrated areas print as FAIL).
"""
import math, os, struct, sys
from fractions import Fraction

_BASE = os.environ.get('TS_VT_DIR', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _BASE)
os.chdir(_BASE)
from fullpath import compile_source, UNINTEGRATED
from stage2_cases import RECT, run_outline
from vtlib import op
import vtlib
from tsc import PCS
import fullfont

PASS = FAIL = 0
def case(name, ok, detail=''):
    global PASS, FAIL
    if ok: PASS += 1; print(f'PASS {name} {detail}')
    else: FAIL += 1; print(f'FAIL {name} {detail}')

ALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid();')

def contour(P):
    return [[(100, 0, 1)]
            + [(900, 1400 * i // (P - 2), 1) for i in range(P - 2)]
            + [(100, 1400, 1)]]

def stab_src(k=1, stepping='Discrete', disp='default = 0.5.px;',
             pre='', flags='AllowCorruptor', align=ALIGN,
             select='RandomSinglePoint', extra=''):
    return (f'unsafe({flags}) glyph("A") {{ {align} {pre}'
            f'stab {{ interval = {k}.frames; stepping = {stepping}; '
            f'select = {select}; {extra}'
            f'displacement {{ {disp} }} }} }}')

# ---------- reference model ----------
def _adv(x):
    y = 16807 * (x % 127773) - 2836 * (x // 127773)
    return y + 2147483647 if y < 0 else y

def field(s, P, amps, gid=1):
    """(target, dx, dy) of field s: seed, warmup, target, ux, uy."""
    x = ((s ^ (gid * 32749)) & 0x7fffffff) % 2147483646 + 1
    x = _adv(x); pt = x % P
    x = _adv(x); ux = x
    x = _adv(x); uy = x
    amp, mask = amps[pt]
    def d(u, a):
        return ((1 if u % 2 == 0 else -1)
                * (1 if a >= 0 else -1) * ((u - 1) % (abs(a) + 1)))
    return (pt,
            d(ux, amp if mask in (None, 'X') else 0),
            d(uy, amp if mask in (None, 'Y') else 0))

def lerp(a, b, r, k):
    v = Fraction((k - r) * a + r * b, k)
    return (int(math.floor(abs(v) + Fraction(1, 2)))
            * (1 if v >= 0 else -1))

def expected(base, t, k, stepping, amps, glitch=False):
    P = len(base)
    s, r = t // k, t - (t // k) * k
    out = list(base)
    if stepping == 'Discrete' or k < 2:
        pt, dx, dy = field(s, P, amps)
        out[pt] = (out[pt][0] + dx, out[pt][1] + dy)
    else:
        pt0, dx0, dy0 = field(s, P, amps)
        pt1, dx1, dy1 = field(s + 1, P, amps)
        for pt in {pt0, pt1}:
            out[pt] = (
                out[pt][0] + lerp(dx0 if pt == pt0 else 0,
                                  dx1 if pt == pt1 else 0, r, k),
                out[pt][1] + lerp(dy0 if pt == pt0 else 0,
                                  dy1 if pt == pt1 else 0, r, k))
    if glitch:
        # gid 1: point (1*32749) % P, delta -2 on X
        pg = 32749 % P
        out[pg] = (out[pg][0] - 2, out[pg][1])
    return out

def ft_model(name, src, outline, base, k, stepping, amps, ts,
             glitch=False):
    # outline None = default RECT contours in compile_source
    r = compile_source(src, {'A': outline} if outline else None)
    contours = outline or RECT
    if r.codes:
        case(name, False, f'codes={r.codes}')
        return r
    bad = []
    for t in ts:
        prep = PCS(0) + PCS(t) + op('WS')
        pts = run_outline(contours, r.bytecode['A'], ppem=16,
                          prep=prep, fpgm=r.fpgm_bytecode)
        exp = expected(base, t, k, stepping, amps, glitch)
        if not all(pts[b] == exp for b in pts):
            bad.append((t, exp, pts))
    case(name, not bad,
         f'ts={list(ts)}' + (f' bad={bad[:1]}' if bad else ''))
    return r

# ---------- (1) O(1) generation in P ----------
deltas = {}
for P in (10, 110, 300, 1000):
    base = compile_source(f'glyph("A") {{ {ALIGN} }}',
                          {'A': contour(P)})
    for stepping, k, disp in (('Discrete', 1, 'default = 0.5.px;'),
                              ('Continuous', 2, 'default = 0.5.px;'),
                              ('Discrete', 1, 'default = 0.px;'),
                              ('Continuous', 2, 'default = 0.px;')):
        r = compile_source(stab_src(k, stepping, disp),
                           {'A': contour(P)})
        delta = (len(r.bytecode.get('A', b''))
                 - len(base.bytecode.get('A', b'')))
        deltas.setdefault((stepping, disp), []).append(delta)
        case(f'o1 P={P} {stepping} {disp}',
             r.codes == [] and r.ok and len(r.font_bytes) > 0
             and 0 < len(r.bytecode['A']) <= 65535
             and r.resource.get('storage_match') is True
             and not r.resource.get('unplanned_slots'),
             f'bc={len(r.bytecode.get("A", b""))} delta={delta} '
             f'font={len(r.font_bytes)} '
             f'storage={r.resource.get("storage")}')
for key, ds in deltas.items():
    # only the pts_total literal push width may vary with P
    case(f'o1 delta-constant {key}', max(ds) - min(ds) <= 2,
         f'deltas={ds}')
# default == 0 is not short-circuited: identical size to 0.5.px
case('default0-uniform-size',
     deltas[('Discrete', 'default = 0.px;')]
     == deltas[('Discrete', 'default = 0.5.px;')]
     and deltas[('Continuous', 'default = 0.px;')]
     == deltas[('Continuous', 'default = 0.5.px;')],
     f'{deltas}')
# exception count, not P, drives the extra code
exc_disp = ('default = 0.px; exceptions = { '
            'VerticalPair.Leftmost.Inner => 2.px, '
            'Contour[0].Extremes.Top => -1.px };')
exc_deltas = []
for P in (300, 1000):
    base = compile_source(f'glyph("A") {{ {ALIGN} }}',
                          {'A': contour(P)})
    r = compile_source(stab_src(2, 'Continuous', exc_disp),
                       {'A': contour(P)})
    exc_deltas.append(len(r.bytecode.get('A', b''))
                      - len(base.bytecode.get('A', b'')))
    case(f'o1-exceptions P={P}', r.codes == [] and r.ok,
         f'bc={len(r.bytecode.get("A", b""))}')
case('o1-exceptions delta-constant',
     abs(exc_deltas[0] - exc_deltas[1]) <= 4, f'{exc_deltas}')

# ---------- (1) FreeType vs model, t != 0 / negative / k == 1 ----------
base_r = compile_source(f'glyph("A") {{ {ALIGN} }}')
base_rect = run_outline(RECT, base_r.bytecode['A'], ppem=16)['ftrun']
case('rect-base', base_rect == [(64, 0), (448, 0), (448, 704),
                                (64, 704)], f'{base_rect}')
ft_model('ft-disc-default', stab_src(), None, base_rect,
         1, 'Discrete', [(32, None)] * 4,
         (0, 1, 2, 3, -1, -2, -7, 5, 100))
ft_model('ft-disc-k5-negative-default',
         stab_src(5, 'Discrete', 'default = -0.5.px;'), None,
         base_rect, 5, 'Discrete', [(-32, None)] * 4,
         (0, 1, 4, 5, 6, -1, -5, -6, 23))
ft_model('ft-cont-default', stab_src(2, 'Continuous'), None,
         base_rect, 2, 'Continuous', [(32, None)] * 4,
         (0, 1, 2, 3, -1, -2, -3, 5, 101))
ft_model('ft-cont-k3', stab_src(3, 'Continuous'), None,
         base_rect, 3, 'Continuous', [(32, None)] * 4,
         (0, 1, 2, 3, 4, -1, -4, 8))
# k == 1 Continuous behaves as Discrete
ft_model('ft-cont-k1', stab_src(1, 'Continuous'), None,
         base_rect, 1, 'Continuous', [(32, None)] * 4,
         (0, 1, -1, 7))
# exception through an alias: Leftmost.Inner = pts 1,2, X mask;
# t values include exception hits with nonzero displacement
amps_exc = [(0, None), (128, 'X'), (128, 'X'), (0, None)]
hits = [t for t in range(50)
        if field(t, 4, amps_exc)[0] in (1, 2)
        and field(t, 4, amps_exc)[1] != 0]
case('ft-disc-exc-alias-coverage', len(hits) >= 3, f'hits={hits}')
ft_model('ft-disc-exc-alias',
         stab_src(1, 'Discrete',
                  'default = 0.px; exceptions = { e => 2.px };',
                  pre='val e = VerticalPair.Leftmost.Inner; '),
         None, base_rect, 1, 'Discrete', amps_exc,
         (0, 1, 3, -1) + tuple(hits[:3]))
amps_cont_exc = [(16, None), (-64, 'X'), (-64, 'X'), (16, None)]
ft_model('ft-cont-exc-alias',
         stab_src(3, 'Continuous',
                  'default = 0.25.px; exceptions = { e => -1.px };',
                  pre='val e = VerticalPair.Leftmost.Inner; '),
         None, base_rect, 3, 'Continuous', amps_cont_exc,
         (0, 1, 2, 4, -1, -5, 10))
# coincident old/new targets (P=7): single interpolated
# displacement, not a double application
align7 = 'VerticalPair.Leftmost.AlignToGrid();'
base7_r = compile_source(
    f'unsafe(IgnoreDof) glyph("A") {{ {align7} }}',
    {'A': contour(7)})
base7 = run_outline(contour(7), base7_r.bytecode['A'],
                    ppem=16)['ftrun']
amps7 = [(32, None)] * 7
coincident = [t for t in range(-20, 200)
              if field(t // 2, 7, amps7)[0]
              == field(t // 2 + 1, 7, amps7)[0] and t % 2 == 1]
case('ft-cont-coincident-coverage', bool(coincident),
     f't={coincident[:3]}')
ft_model('ft-cont-coincident',
         stab_src(2, 'Continuous', align=align7,
                  flags='AllowCorruptor, IgnoreDof'),
         contour(7), base7, 2, 'Continuous', amps7,
         tuple(coincident[:2]) + (1, -1))
# large P against the model (base outline from the align program)
for P, stepping, k, ts in ((300, 'Discrete', 1, (1, -3)),
                           (300, 'Continuous', 2, (1, -3)),
                           (1000, 'Discrete', 1, (7,))):
    b = compile_source(f'glyph("A") {{ {ALIGN} }}',
                       {'A': contour(P)})
    base_p = run_outline(contour(P), b.bytecode['A'],
                         ppem=16)['ftrun']
    ft_model(f'ft-P{P}-{stepping}', stab_src(k, stepping),
             contour(P), base_p, k, stepping,
             [(32, None)] * P, ts)
# huge amplitude: |amp| + 1 must not overflow the displacement
ft_model('ft-huge-amp',
         stab_src(1, 'Discrete',
                  'default = 33554431.984375.px;'),
         None, base_rect, 1, 'Discrete',
         [(2147483647, None)] * 4, (3,))
ft_model('ft-huge-neg-amp',
         stab_src(1, 'Discrete', 'default = -33554432.px;'),
         None, base_rect, 1, 'Discrete',
         [(-2147483648, None)] * 4, (3,))
# inject glitch still applied after the stab displacement
ft_model('ft-inject',
         stab_src(1, 'Discrete',
                  flags='AllowCorruptor, AllowStackGlitch',
                  extra='inject_bytecode_glitch = true; '),
         None, base_rect, 1, 'Discrete', [(32, None)] * 4,
         (1, 2), glitch=True)

# ---------- (3) exception alias LHS equivalence ----------
def equiv(name, src_a, src_b):
    a = compile_source(src_a)
    b = compile_source(src_b)
    case(name,
         a.codes == b.codes == []
         and a.bytecode == b.bytecode
         and a.fpgm_bytecode == b.fpgm_bytecode
         and a.stab == b.stab,
         f'codes={a.codes}/{b.codes} '
         f'bc={len(a.bytecode.get("A", b""))}'
         f'/{len(b.bytecode.get("A", b""))} '
         f'exc={a.stab.get("A", {}).get("exceptions")}')
    return a

disp_e = 'default = 0.px; exceptions = { %s => 2.px };'
concrete = stab_src(1, 'Discrete',
                    disp_e % 'VerticalPair.Leftmost.Inner')
equiv('alias-edge', stab_src(
    1, 'Discrete', disp_e % 'e',
    pre='val e = VerticalPair.Leftmost.Inner; '), concrete)
equiv('alias-pair-member', stab_src(
    1, 'Discrete', disp_e % 'p.Inner',
    pre='val p = VerticalPair.Leftmost; '), concrete)
equiv('alias-paren', stab_src(
    1, 'Discrete', disp_e % '(e)',
    pre='val e = VerticalPair.Leftmost.Inner; '), concrete)
equiv('paren-concrete', stab_src(
    1, 'Discrete', disp_e % '(VerticalPair.Leftmost.Inner)'),
    concrete)
equiv('alias-baseline', stab_src(
    1, 'Discrete', disp_e % 'e', pre='val e = Baseline; '),
    stab_src(1, 'Discrete', disp_e % 'Baseline'))
equiv('alias-raw-pt', stab_src(
    1, 'Discrete', disp_e % 'e', pre='val e = raw_pt(1); ',
    flags='AllowCorruptor, RawPoints'),
    stab_src(1, 'Discrete', disp_e % 'raw_pt(1)',
             flags='AllowCorruptor, RawPoints'))
# alias does not bypass the RawPoints flag
r = compile_source(stab_src(1, 'Discrete', disp_e % 'e',
                            pre='val e = raw_pt(1); '))
case('alias-raw-pt-th007', r.codes == ['TH007'], f'{r.codes}')
# Continuous + select=All see the same normalized exception
equiv('alias-continuous', stab_src(
    2, 'Continuous', disp_e % 'e',
    pre='val e = VerticalPair.Leftmost.Inner; '),
    stab_src(2, 'Continuous',
             disp_e % 'VerticalPair.Leftmost.Inner'))
equiv('alias-all', stab_src(
    1, 'Discrete', disp_e % 'e', select='All',
    pre='val e = VerticalPair.Leftmost.Inner; '),
    stab_src(1, 'Discrete',
             disp_e % 'VerticalPair.Leftmost.Inner',
             select='All'))

# ---------- (2) font_bytes for long glyph programs ----------
def glyf_program(data, gid):
    """(instructionLength, program bytes) parsed raw from glyf:
    fontTools unpacks the length signed and cannot read back
    programs over 32767 bytes, so do not use it here."""
    num = struct.unpack('>H', data[4:6])[0]
    tables = {}
    for i in range(num):
        off = 12 + 16 * i
        tag = data[off:off + 4].decode('latin1')
        _cs, toff, tlen = struct.unpack('>III',
                                        data[off + 4:off + 16])
        tables[tag] = (toff, tlen)
    goff, _glen = tables['glyf']
    loff, _llen = tables['loca']
    hoff, _hlen = tables['head']
    locfmt = struct.unpack('>h', data[hoff + 50:hoff + 52])[0]
    if locfmt == 0:
        loca = [struct.unpack('>H',
                              data[loff + 2 * i:loff + 2 * i + 2])[0] * 2
                for i in (gid, gid + 1)]
    else:
        loca = [struct.unpack('>I',
                              data[loff + 4 * i:loff + 4 * i + 4])[0]
                for i in (gid, gid + 1)]
    g = data[goff + loca[0]:goff + loca[1]]
    nc = struct.unpack('>h', g[:2])[0]
    ilen = struct.unpack('>H', g[10 + 2 * nc:12 + 2 * nc])[0]
    return ilen, g[12 + 2 * nc:12 + 2 * nc + ilen]

def ft_font(name, data, ppem=16):
    with vtlib.temp_ttf('t-k06stab-') as path:
        with open(path, 'wb') as fh:
            fh.write(data)
        out = {}
        for b in ('ftrun', 'ftrun2121'):
            vtlib.FTRUN = './' + b
            res, _ = vtlib.run(path, ppem=ppem, interp=35,
                               flags=vtlib.NOAUTO | 0x80, gids=(1,))
            out[b] = res[0]
        case(name, all(v['err'] == 0 for v in out.values()),
             f'err={[v["err"] for v in out.values()]}')
        return out

# 300-vertex when: 60126-byte program
align_w = ('VerticalPair.Leftmost.Outer.AlignToGrid(); '
           'HorizontalBar.Middle.Bottom.AlignToGrid();')
contour300 = [[(100, 0, 1)] + [(900, 4 * i, 1) for i in range(300)]
              + [(100, 1196, 1)]]
r = compile_source(
    f'glyph("A") {{ {align_w} when (ppem) {{ in 9..56 => '
    'VerticalPair.Leftmost.Inner.ShiftX(0.5.px); } }',
    {'A': contour300})
case('when300-font-bytes',
     r.codes == [] and r.ok and len(r.font_bytes) > 0
     and len(r.bytecode['A']) == 60126,
     f'codes={r.codes} bc={len(r.bytecode.get("A", b""))} '
     f'font={len(r.font_bytes)}')
ilen, prog = glyf_program(r.font_bytes, 1)
case('when300-glyf-program',
     ilen == 60126 and prog == r.bytecode['A'],
     f'ilen={ilen}')
out = ft_font('when300-freetype', r.font_bytes)
# reference: same glyph without the when arm, also through
# font_bytes (run_outline cannot build a font with the
# 60126-byte program: it also goes through fontTools).  At
# ppem 16 the in-band DELTAP moves every Inner vertex
# (pts 1..300) by one uniform nonzero dx and leaves the outer
# vertices; the exact dx is the align/DELTAP/IUP interaction,
# already covered as uniform-nonzero by test_k06_when.
base_w = compile_source(f'glyph("A") {{ {align_w} }}',
                        {'A': contour300})
base_out = ft_font('when300-base-freetype', base_w.font_bytes)
def dxs(pts):
    base_pts = base_out['ftrun']['pts']
    return ({pts[i][0] - base_pts[i][0] for i in range(1, 301)},
            pts[0][0] - base_pts[0][0],
            pts[301][0] - base_pts[301][0])
case('when300-freetype-pts',
     all(len(dxs(out[b]['pts'])[0]) == 1
         and next(iter(dxs(out[b]['pts'])[0])) != 0
         and dxs(out[b]['pts'])[1:] == (0, 0) for b in out),
     f'dx={dxs(out["ftrun"]["pts"])}')
# fullfont boundary lengths, direct
for n in (32767, 32768, 65535):
    with vtlib.temp_ttf('t-k06stab-') as path:
        fullfont.make(
            path,
            [('A', 65, [[(100, 0), (900, 0), (900, 1400),
                         (100, 1400)]])],
            [1000], hint_prog={'A': b'\x00' * n})
        with open(path, 'rb') as fh:
            data = fh.read()
    ilen, prog = glyf_program(data, 1)
    case(f'fullfont-len-{n}',
         ilen == n and prog == b'\x00' * n, f'ilen={ilen}')
    ft_font(f'fullfont-len-{n}-freetype', data)
with vtlib.temp_ttf('t-k06stab-') as path:
    try:
        fullfont.make(
            path,
            [('A', 65, [[(100, 0), (900, 0), (900, 1400),
                         (100, 1400)]])],
            [1000], hint_prog={'A': b'\x00' * 65536})
        case('fullfont-len-65536', False, 'no exception')
    except ValueError as e:
        case('fullfont-len-65536', True, f'{e}')
# over-length glyph program: TH111, not ok, no silent font
contour1000w = [[(100, 0, 1)]
                + [(900, 4 * i, 1) for i in range(1000)]
                + [(100, 3996, 1)]]
r = compile_source(
    f'glyph("A") {{ {align_w} when (ppem) {{ in 9..56 => '
    'VerticalPair.Leftmost.Inner.ShiftX(0.5.px); } }',
    {'A': contour1000w})
case('when1000-th111',
     r.codes == ['TH111'] and not r.ok and r.font_bytes == b'',
     f'codes={r.codes} ok={r.ok} font={len(r.font_bytes)}')
# any other synthesis failure is a diagnostic stop, not ok+empty
orig_make = fullfont.make
try:
    def boom(*a, **kw):
        raise RuntimeError('synthesis boom')
    fullfont.make = boom
    r = compile_source(f'glyph("A") {{ {ALIGN} }}')
finally:
    fullfont.make = orig_make
case('synthesis-failure-th111',
     r.codes == ['TH111'] and not r.ok and r.font_bytes == b'',
     f'codes={r.codes} ok={r.ok} font={len(r.font_bytes)}')

print(f'{PASS}/{PASS+FAIL} PASS (reference-model scope; '
      'acceptance headline unchanged)')
for u in UNINTEGRATED:
    print(f'FAIL unintegrated: {u}')
sys.exit(0 if FAIL == 0 else 1)
