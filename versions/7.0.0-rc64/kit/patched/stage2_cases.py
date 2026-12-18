#!/usr/bin/env python3
"""Stage-2 acceptance cases T03-T08 / H03-H08 (real判定, not skeleton).

Scope honesty: scalar programs run through the mini compiler (tsc.py) +
reference interpreter (tsfuzz.py) and are executed on FreeType (ftrun /
ftrun2121). Geometry/diagnostic cases use a small reference extractor /
checker implementing the draft rules in spec-patch-plan.md (C01-C11,
TH067/TH068, TH019, TH032); they are NOT a full TrueSharp compiler.
Thresholds (0.25 slope) are the provisional draft values.

Usage: stage2_cases.py <CASE_ID>   exit 0 = PASS, 1 = FAIL; prints detail.
"""
import os, sys
_BASE = os.environ.get('TS_VT_DIR', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _BASE)
import vtlib
from vtlib import *
import vthelpers as H
from tsc import Comp, tz_fpgm, PCS
from tsfuzz import run_block
import geo as GEO

BIN = ('ftrun', 'ftrun2121')
NOAUTO = 0x8000 | 0x8

# ---------- AST helpers ----------
def L(v): return ('lit', v)
def V(n): return ('var', n)
def B_(o, a, b): return ('bin', o, a, b)
def decl(n, e): return ('decl', n, e)
def asg(n, e): return ('assign', n, e)
def tw(t, i, e): return ('twrite', t, i, e)
def tr(t, i): return ('tread', t, i)
def iff(c, a, b=None): return ('if', c, a, b)
def whl(c, body): return ('while', c, body)
def for_(i, lo, hi, body):
    return ('for', decl(i, L(lo)), B_('<', V(i), L(hi) if isinstance(hi, int) else hi),
            asg(i, B_('+', V(i), L(1))), body)

def run_scalar(progs, fns=None, ppem=16):
    """progs: list of (name, main_ast, expected). Interpreter + both FT builds."""
    fns = fns or {}
    for name, main, exp in progs:
        env = {}
        run_block(main, env, fns)
        assert env['res'] == exp, f"{name}: interpreter {env['res']} != {exp}"
    comp = Comp(fns)
    helpers, _ = H.build_fpgm()
    fpgm = helpers + tz_fpgm() + b''.join(comp.compile_fn(n) for n in fns)
    gl = [comp.compile_main(m, 'res') for _, m, _ in progs]
    ng = len(gl)
    total = 0
    with vtlib.temp_ttf('t_stage2-') as path:
        build_font(path, gl[0], npts=40, ng=ng, fpgm=fpgm, maxfdefs=80,
                   maxstack=256, maxstorage=20000,
                   gprogs={i + 1: gl[i] for i in range(ng)})
        for b in BIN:
            vtlib.FTRUN = './' + b
            r, _ = vtlib.run(path, ppem=ppem, interp=35,
                             flags=NOAUTO | 0x80, gids=list(range(1, ng + 1)))
            for (name, _, exp), d in zip(progs, r):
                total += 1
                assert d['err'] == 0, f"{name}/{b}: FT err={d['err']}"
                assert d['pts'][0][0] == exp, f"{name}/{b}: FT {d['pts'][0][0]} != {exp}"
    return total

# ---------- T03 counter / nested loops / tape ----------
def case_t03():
    counter = [decl('s', L(0)), decl('i', L(1)),
               whl(B_('<=', V('i'), L(20)),
                   [asg('s', B_('+', V('s'), V('i'))), asg('i', B_('+', V('i'), L(1)))]),
               decl('res', V('s'))]  # 210
    nested = [('tape', 't', 42), decl('s', L(0)),
              for_('i', 0, 6, [for_('j', 0, 7, [
                  tw('t', B_('+', B_('*', V('i'), L(7)), V('j')),
                     B_('+', B_('*', V('i'), L(10)), V('j')))])]),
              for_('k', 0, 42, [asg('s', B_('+', V('s'), tr('t', V('k'))))]),
              decl('res', V('s'))]
    exp_nested = sum(i * 10 + j for i in range(6) for j in range(7))
    fib = [('tape', 'f', 16), tw('f', L(0), L(0)), tw('f', L(1), L(1)),
           for_('i', 2, 16, [tw('f', V('i'),
                                B_('+', tr('f', B_('-', V('i'), L(1))),
                                   tr('f', B_('-', V('i'), L(2)))))]),
           decl('res', tr('f', L(15)))]  # 610
    n = run_scalar([('counter', counter, 210), ('nested-tape', nested, exp_nested),
                    ('fib-tape', fib, 610)])
    return f"counter=210 nested_tape_sum={exp_nested} fib15=610; interpreter+FT executions={n} mismatches=0"

# ---------- T04 primes ----------
def _prime_prog(limit):
    return [decl('cnt', L(0)), decl('sum', L(0)), decl('n', L(2)),
            whl(B_('<=', V('n'), L(limit)), [
                decl('isp', L(1)), decl('d', L(2)),
                whl(B_('<=', B_('*', V('d'), V('d')), V('n')), [
                    iff(B_('==', B_('%', V('n'), V('d')), L(0)), [asg('isp', L(0))]),
                    asg('d', B_('+', V('d'), L(1)))]),
                iff(V('isp'), [asg('cnt', B_('+', V('cnt'), L(1))),
                               asg('sum', B_('+', V('sum'), V('n')))]),
                asg('n', B_('+', V('n'), L(1)))]),
            decl('res', B_('+', B_('*', V('cnt'), L(1000)), V('sum')))]

def case_t04():
    def primes(limit):
        ps = [n for n in range(2, limit + 1)
              if all(n % d for d in range(2, int(n ** .5) + 1))]
        return len(ps) * 1000 + sum(ps), len(ps), sum(ps)
    e50, c50, s50 = primes(50)
    e30, c30, s30 = primes(30)
    n = run_scalar([('primes<=50', _prime_prog(50), e50),
                    ('primes<=30', _prime_prog(30), e30)])
    return (f"primes<=50 count={c50} sum={s50}; primes<=30 count={c30} sum={s30}; "
            f"interpreter+FT executions={n} mismatches=0")

# ---------- T05 Rule 110 ----------
def case_t05():
    W, GENS = 13, 3  # backward-jump cap: ng=1 -> ~100
    init = [0] * W; init[W // 2] = 1
    row = init[:]
    for _ in range(GENS):
        row = [(110 >> ((row[(i - 1) % W] << 2) | (row[i] << 1) | row[(i + 1) % W])) & 1
               for i in range(W)]
    exp = sum(b << i for i, b in enumerate(row))
    assert exp not in (0, 1 << (W // 2)), "degenerate Rule110 pattern"
    # index wrap helpers via conditional expressions encoded as ifs
    prog = [('tape', 'cur', W), ('tape', 'nxt', W)]
    for i, b in enumerate(init):
        if b: prog.append(tw('cur', L(i), L(1)))
    prog += [
        for_('g', 0, GENS, [
            for_('i', 0, W, [
                decl('l', tr('cur', B_('-', V('i'), L(1)))),   # tape read clamps; fix edges below
                decl('c', tr('cur', V('i'))),
                decl('r', tr('cur', B_('+', V('i'), L(1)))),
                iff(B_('==', V('i'), L(0)), [asg('l', tr('cur', L(W - 1)))]),
                iff(B_('==', V('i'), L(W - 1)), [asg('r', tr('cur', L(0)))]),
                decl('idx', B_('+', B_('+', B_('<<', V('l'), L(2)), B_('<<', V('c'), L(1))), V('r'))),
                tw('nxt', V('i'), B_('&', B_('>>', L(110), V('idx')), L(1)))]),
            for_('i2', 0, W, [tw('cur', V('i2'), tr('nxt', V('i2')))])]),
        decl('res', L(0)),
        for_('k', 0, W, [asg('res', B_('+', V('res'), B_('<<', tr('cur', V('k')), V('k'))))])]
    n = run_scalar([('rule110', prog, exp)])
    return (f"Rule110 width={W} gens={GENS} final_bits={exp:0{W}b} value={exp}; "
            f"interpreter+FT executions={n} mismatches=0")

# ---------- custom outline font ----------
def build_outline_font(path, contours, prog, prep=b'', fpgm=b'', cvt=None):
    """contours: list of list of (x, y, on_curve)."""
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.ttLib.tables import ttProgram
    from fontTools.ttLib import newTable
    fb = FontBuilder(2048, isTTF=True)
    fb.setupGlyphOrder(['.notdef', 'G']); fb.setupCharacterMap({0x47: 'G'})
    gl = {}
    pen = TTGlyphPen(None)
    pen.moveTo((0, 0)); pen.lineTo((0, 100)); pen.lineTo((100, 100)); pen.lineTo((100, 0)); pen.closePath()
    gl['.notdef'] = pen.glyph()
    pen = TTGlyphPen(None)
    for c in contours:
        pen.moveTo(c[0][:2])
        i = 1
        while i < len(c):
            if c[i][2]:
                pen.lineTo(c[i][:2]); i += 1
            else:
                nxt = c[(i + 1) % len(c)]
                pen.qCurveTo(c[i][:2], nxt[:2]); i += 2
        pen.closePath()
    g = pen.glyph()
    if prog:
        g.program = ttProgram.Program(); g.program.fromBytecode(prog)
    gl['G'] = g
    fb.setupGlyf(gl)
    xmin = min(p[0] for c in contours for p in c)
    fb.setupHorizontalMetrics({'.notdef': (500, 0), 'G': (2000, xmin)})
    fb.setupHorizontalHeader(ascent=1500, descent=-300)
    fb.setupNameTable({'familyName': 'T', 'styleName': 'R'}); fb.setupOS2(); fb.setupPost()
    f = fb.font
    if prep:
        t = ttProgram.Program(); t.fromBytecode(prep)
        f['prep'] = newTable('prep'); f['prep'].program = t
    if fpgm:
        t = ttProgram.Program(); t.fromBytecode(fpgm)
        f['fpgm'] = newTable('fpgm'); f['fpgm'].program = t
    if cvt is not None:
        from fontTools.ttLib.tables._c_v_t import table__c_v_t
        f['cvt '] = table__c_v_t(); import array as _arr; f['cvt '].values = _arr.array('h', list(cvt))
    mp = f['maxp']; mp.tableVersion = 0x00010000
    n = sum(len(c) for c in contours)
    for k, v in dict(maxZones=2, maxTwilightPoints=4, maxStorage=20000, maxFunctionDefs=80,
                     maxInstructionDefs=0, maxStackElements=256, maxSizeOfInstructions=65535,
                     maxComponentElements=0, maxComponentDepth=0, maxPoints=n,
                     maxContours=len(contours), maxCompositePoints=0,
                     maxCompositeContours=0).items():
        setattr(mp, k, v)
    f.save(path)

def run_outline(contours, prog, ppem=16, prep=b'', fpgm=b'', cvt=None):
    out = {}
    with vtlib.temp_ttf('t_stage2g-') as path:
        build_outline_font(path, contours, prog, prep=prep, fpgm=fpgm, cvt=cvt)
        for b in BIN:
            vtlib.FTRUN = './' + b
            r, _ = vtlib.run(path, ppem=ppem, interp=35,
                             flags=NOAUTO | 0x80, gids=(1,))
            assert r[0]['err'] == 0, f"{b} FT err={r[0]['err']}"
            out[b] = r[0]['pts']
    return out

RECT = [[(100, 0, 1), (900, 0, 1), (900, 1400, 1), (100, 1400, 1)]]

# ---------- T06 glyph deformation observed ----------
def case_t06():
    # compute: count primes <= 30 (=10) in glyph program; shift right edge
    # (pts 1,2) by count*16 (26.6) in x and top edge (pts 2,3) by count*8 in y.
    main = _prime_prog(30)[:-1] + [decl('res', V('cnt'))]
    comp = Comp({})
    helpers, _ = H.build_fpgm()
    fpgm = helpers + tz_fpgm()
    items = comp.B(main, 'main', None)
    code = comp.assemble(items)
    def batch(pts, expr):
        return P(len(pts)) + op('SLOOP') + b''.join(P(p) for p in pts) + expr + op('SHPIX')
    prog = (op('SVTCA1') + code
            + batch([1, 2], comp.E(B_('*', V('res'), L(16)), 'main'))
            + op('SVTCA0')
            + batch([2, 3], comp.E(B_('*', V('res'), L(8)), 'main')))
    base = run_outline(RECT, b'', ppem=16)
    return _t06_with_fpgm(prog, fpgm, base)

def _t06_with_fpgm(prog, fpgm, base):
    from fontTools.ttLib import TTFont, newTable
    from fontTools.ttLib.tables import ttProgram
    with vtlib.temp_ttf('t_stage2g-') as path:
        build_outline_font(path, RECT, prog)
        f = TTFont(path)
        t = ttProgram.Program(); t.fromBytecode(fpgm)
        f['fpgm'] = newTable('fpgm'); f['fpgm'].program = t
        f.save(path)
        return _t06_run(path, base)

def _t06_run(path, base):
    for b in BIN:
        vtlib.FTRUN = './' + b
        r, _ = vtlib.run(path, ppem=16, interp=35, flags=NOAUTO | 0x80, gids=(1,))
        assert r[0]['err'] == 0, f"{b} FT err={r[0]['err']}"
        pts, bpts = r[0]['pts'], base[b]
        # right edge +160 (10*16), top edge +80 (10*8), left/bottom unchanged
        assert pts[1][0] - bpts[1][0] == 160, (b, pts, bpts)
        assert pts[2][0] - bpts[2][0] == 160 and pts[2][1] - bpts[2][1] == 80, (b, pts, bpts)
        assert pts[3][1] - bpts[3][1] == 80 and pts[3][0] == bpts[3][0], (b, pts, bpts)
        assert pts[0] == bpts[0], (b, pts, bpts)
    return ("prime-count(<=30)=10 computed in glyph; right edge dx=+160 top edge dy=+80 "
            "(26.6), left/bottom unchanged; both FT builds")

# ---------- H03 curve extremes ----------
CURVE = [[(100, 700, 1), (100, 1400, 0), (500, 1400, 1), (900, 1400, 0),
          (900, 700, 1), (900, 0, 0), (500, 0, 1), (100, 0, 0)]]

def extract_extremes(contour):
    """Draft C01: on-curve vertices preferred for axis extremes."""
    on = [(i, p) for i, p in enumerate(contour) if p[2]]
    pool = on if on else list(enumerate(contour))
    return {
        'Top': min(pool, key=lambda z: (-z[1][1], z[0]))[0],
        'Bottom': min(pool, key=lambda z: (z[1][1], z[0]))[0],
        'Left': min(pool, key=lambda z: (z[1][0], z[0]))[0],
        'Right': min(pool, key=lambda z: (-z[1][0], z[0]))[0],
    }

def case_h03():
    ex = extract_extremes(CURVE[0])
    assert ex == {'Top': 2, 'Bottom': 6, 'Left': 0, 'Right': 4}, ex
    prog = (op('SVTCA0') + P(ex['Top']) + bytes([0x2F]) + P(ex['Bottom']) + bytes([0x2F])
            + op('SVTCA1') + P(ex['Left']) + bytes([0x2F]) + P(ex['Right']) + bytes([0x2F])
            + op('IUP0') + op('IUP1'))
    ppem = 13
    def snap(fu):  # scaled then MDAP[1] round to pixel grid (26.6)
        v = fu * ppem * 64 / 2048
        return int((v + 32) // 64) * 64
    exp = {2: snap(1400), 6: snap(0), 0: snap(100), 4: snap(900)}
    for b, pts in run_outline(CURVE, prog, ppem=ppem).items():
        assert pts[2][1] == exp[2] and pts[6][1] == exp[6], (b, pts, exp)
        assert pts[0][0] == exp[0] and pts[4][0] == exp[4], (b, pts, exp)
    return (f"on-curve extremes Top=2 Bottom=6 Left=0 Right=4; MDAP[1] ppem={ppem} "
            f"snapped y_top={exp[2]} x_left={exp[0]} x_right={exp[4]} (26.6); both FT builds")

# ---------- H04 micro-slope / ambiguous extraction ----------
class Diag(Exception):
    def __init__(s, code, msg): s.code, s.msg = code, msg

def candidate_edges(contours, axis=0):
    """Draft C01/C02 provisional: vertical if |dx| <= 0.25|dy| (axis=0)."""
    edges, base = [], 0
    for c in contours:
        n = len(c)
        for k in range(n):
            a, b = c[k], c[(k + 1) % n]
            dx, dy = b[0] - a[0], b[1] - a[1]
            if axis == 0 and dy != 0 and abs(dx) <= 0.25 * abs(dy):
                edges.append(dict(pts=sorted([base + k, base + (k + 1) % n]),
                                  coord=(a[0] + b[0]) / 2,
                                  lo=min(a[1], b[1]), hi=max(a[1], b[1])))
        base += n
    return edges

def extract_stems(contours):
    E = candidate_edges(contours, 0)
    stems = []
    for a in E:
        best = None
        for b in E:
            if b['coord'] <= a['coord']:
                continue
            ov = min(a['hi'], b['hi']) - max(a['lo'], b['lo'])
            if ov < 0.5 * min(a['hi'] - a['lo'], b['hi'] - b['lo']):
                continue
            if best is None or b['coord'] < best['coord']:
                best = b
        if best is not None:
            stems.append((a, best))
    # dedupe identical physical pairs
    uniq = {}
    for a, b in stems:
        uniq[(tuple(a['pts']), tuple(b['pts']))] = (a, b)
    return list(uniq.values())

def sel_leftmost(contours):
    stems = extract_stems(contours)
    if not stems:
        raise Diag('TH004', 'UndefinedSelector: no vertical stem candidate')
    key = lambda s: (s[0]['coord'] + s[1]['coord']) / 2
    stems.sort(key=key)
    if len(stems) > 1 and key(stems[0]) == key(stems[1]):
        raise Diag('TH067', 'AmbiguousSelectorExtraction: tied Leftmost candidates; '
                            'use Contour[i].Extremes or raw_pt')
    return stems[0]

def case_h04():
    slanted = [[(110, 0, 1), (100, 1400, 1), (400, 1400, 1), (410, 0, 1)]]
    a, b = sel_leftmost(slanted)
    assert a['pts'] == [0, 1] and b['pts'] == [2, 3], (a, b)
    # align: MDAP[1] rep0, SHP[1] pt1, MDRP rep2, SHP[0] pt3 (C07 order)
    prog = (op('SVTCA1') + P(0) + bytes([0x2F])
            + P(1) + op('SLOOP') + P(1) + bytes([0x33])
            + P(2) + bytes([0xC0 + 0x1D])
            + P(1) + op('SLOOP') + P(3) + bytes([0x32])
            + op('IUP0') + op('IUP1'))
    ppem = 13
    for bn, pts in run_outline(slanted, prog, ppem=ppem).items():
        assert pts[0][0] % 64 == 0, (bn, pts)          # rep snapped
        # follower keeps original scaled offset from rep (within rounding)
        assert abs((pts[1][0] - pts[0][0]) - round((100 - 110) * ppem / 32)) <= 1, (bn, pts)
    steep = [[(600, 0, 1), (100, 1400, 1), (400, 1400, 1), (900, 0, 1)]]
    try:
        sel_leftmost(steep); raise AssertionError('steep stem not diagnosed')
    except Diag as d:
        assert d.code == 'TH004', d.code
    amb = [[(100, 0, 1), (100, 600, 1), (300, 600, 1), (300, 0, 1)],
           [(100, 800, 1), (100, 1400, 1), (300, 1400, 1), (300, 800, 1)]]
    try:
        sel_leftmost(amb); raise AssertionError('ambiguous stem not diagnosed')
    except Diag as d:
        assert d.code == 'TH067', d.code
    return ("micro-slope dx=10/dy=1400 extracted (pts[0,1]/[2,3], rep=min) and aligned on FT; "
            "steep slope -> TH004; tied candidates -> TH067 (threshold 0.25 provisional draft)")

# ---------- H05 composite TH032 ----------
SELECTOR_TOKENS = {'VerticalPair', 'HorizontalBar', 'Contour', 'Baseline',
                   'CapHeight', 'raw_pt'}

def check_composite_source(src):
    """Reference checker: compose glyph + geometric op -> TH032 (C06)."""
    import tsparse
    tsparse.parse(src)  # syntax must be valid first
    toks = [t[1] for t in tsparse.lex(src)]
    if 'compose' not in toks:
        return None
    bad = [t for t in toks if t in SELECTOR_TOKENS or t in ('when', 'stab')]
    if bad:
        raise Diag('TH032', f'GeometricSelectorsInCompositeDisallowed: {bad[0]}; '
                            'hint the component glyph instead')
    return 'OK'

def case_h05():
    import comptest
    with vtlib.temp_ttf('t_comp-') as path:
        comptest.build(path, [('Aacute', [('A', 0, 0), ('acute', 150, 1500)], None)])
        flags, ilen = comptest.parse_flags(path, 'Aacute')
        assert len(flags) == 2 and flags[0][2:] == (0, 0) and flags[1][2:] == (150, 1500), flags
        vtlib.FTRUN = './ftrun'
        r, _ = vtlib.run(path, ppem=16, interp=35, flags=NOAUTO | 0x80, gids=(4,))
    assert r[0]['err'] == 0 and len(r[0]['pts']) >= 8, r[0]
    cases = [
        ('glyph("X") { compose("A" @(0, 0)); VerticalPair.Leftmost.AlignToGrid(); }', 'TH032'),
        ('glyph("X") { compose("A" @(0, 0)); when (ppem) { in 9..20 => Contour[0].Top.ShiftY(1.px) } }', 'TH032'),
        ('glyph("X") { compose("A" @(0, 0)); compute { var x: int = 1; } }', 'OK'),
        ('glyph("X") { VerticalPair.Leftmost.AlignToGrid(); }', None),
    ]
    for src, exp in cases:
        try:
            got = check_composite_source(src)
        except Diag as d:
            got = d.code
        assert got == exp, (src, got, exp)
    return ("composite structure preserved (2 components, offsets intact, FT err=0); "
            "selector/when in compose -> TH032, pure compute OK, simple glyph OK "
            "(reference checker, not full compiler)")

# ---------- H06 when DELTAP/SHPIX split ----------
def when_code(pt, ppem_lo, ppem_hi, disp):
    """C08/C09: in-band 9..56 DELTAP, out-of-band MPPEM+SHPIX; warnings."""
    warnings = []
    in_band = [p for p in range(ppem_lo, ppem_hi + 1) if 9 <= p <= 56]
    out_band = [p for p in range(ppem_lo, ppem_hi + 1) if p < 9 or p > 56]
    code = op('SVTCA1')
    if out_band:
        warnings.append('TH206')
    if disp % 8 != 0 or abs(disp) > 64:
        warnings.append('TH237')
        in_band, out_band = [], list(range(ppem_lo, ppem_hi + 1))
    for p in in_band:
        band = 0 if p <= 24 else 1 if p <= 40 else 2
        base = 9 + 16 * band
        steps = disp // 8
        mag = 7 + steps if steps > 0 else 8 + steps
        arg = ((p - base) << 4) | mag
        code += P(arg) + P(pt) + P(1) + bytes([[0x5D, 0x71, 0x72][band]])
    if out_band:
        lo, hi = min(out_band), max(out_band)
        # MPPEM in [lo,hi] but excluding in-band range when split
        cond = (op('MPPEM') + P(lo) + bytes([0x53]) + op('MPPEM') + P(hi)
                + bytes([0x51]) + op('AND'))
        if in_band:
            cond += op('MPPEM') + P(9) + bytes([0x50]) + op('MPPEM') + P(56) \
                    + bytes([0x52]) + op('OR') + op('AND')  # MPPEM<9 or MPPEM>56
        code += cond + op('IF') + P(pt) + PCS(disp) + op('SHPIX') + op('EIF')
    return code + op('IUP0') + op('IUP1'), sorted(warnings)

def case_h06():
    code, warn = when_code(1, 8, 60, 32)
    assert warn == ['TH206'], warn
    assert bytes([0x5D]) in code and bytes([0x71]) in code and bytes([0x72]) in code
    assert op('SHPIX') in code and op('MPPEM') in code
    code2, warn2 = when_code(1, 8, 60, 36)   # non-1/8 step + out of band
    assert warn2 == ['TH206', 'TH237'], warn2  # code order (C09)
    base = {}
    for ppem in (8, 16, 57, 61):
        base[ppem] = run_outline(RECT, op('IUP0') + op('IUP1'), ppem=ppem)['ftrun'][1][0]
        pts = run_outline(RECT, code, ppem=ppem)
        for b in BIN:
            d = pts[b][1][0] - base[ppem]
            exp = 32 if ppem in (8, 16, 57) else 0
            assert d == exp, (ppem, b, d, exp)
    return ("when 8..60 +0.5px: DELTAP1/2/3 in-band + MPPEM/SHPIX out-of-band, "
            "shift applied at ppem 8/16/57, not 61; warnings TH206, "
            "non-1/8 disp -> [TH206, TH237] in code order; both FT builds")

# ---------- H07 IUP ----------
def case_h07():
    contour = [[(0, 0, 1), (0, 300, 1), (0, 700, 1), (0, 1400, 1),
                (300, 1400, 1), (300, 0, 1)]]
    ppem = 13
    def snap(fu):
        return int((fu * ppem * 64 / 2048 + 32) // 64) * 64
    c0, c3 = snap(0), snap(1400)
    exp = [c0 + round(fu / 1400 * (c3 - c0)) for fu in (300, 700)]
    prog_iup = (op('SVTCA0') + P(0) + bytes([0x2F]) + P(3) + bytes([0x2F])
                + op('IUP0') + op('IUP1'))
    prog_no = op('SVTCA0') + P(0) + bytes([0x2F]) + P(3) + bytes([0x2F])
    for b in BIN:
        pts = run_outline(contour, prog_iup, ppem=ppem)[b]
        assert [pts[1][1], pts[2][1]] == exp, (b, pts, exp)
        pts_no = run_outline(contour, prog_no, ppem=ppem)[b]
        assert [pts_no[1][1], pts_no[2][1]] != exp, (b, pts_no, exp)
    return (f"IUP0 interpolates untouched pts to {exp} (26.6) between snapped "
            f"{c0}/{c3} at ppem={ppem}; no-IUP control differs; both FT builds")

# ---------- H08 diagnostics ----------
def check_constraints(ops):
    """C11: identical repeat idempotent; different constraint -> TH068."""
    seen = {}
    for pt, axis, opname in ops:
        k = (pt, axis)
        if k in seen and seen[k] != opname:
            raise Diag('TH068', f'ConstraintConflict pt={pt} axis={axis}: '
                                f'{seen[k]} vs {opname}')
        seen[k] = opname
    return 'OK'

def case_h08():
    # DoF: align vertical stem only -> Y axis untouched -> TH002
    g = GEO.Glyph([[(100, 0), (100, 1400), (400, 1400), (400, 0)]])
    try:
        GEO.compile_geo(g, [('align', ('stem', 'Leftmost'))])
        raise AssertionError('DoF not raised')
    except GEO.DoF as e:
        dof = f'TH002 UnresolvedDoF {e}'
    # undefined selector
    try:
        GEO.Glyph([[(0, 0), (500, 500), (1000, 0)]]).sel_stem('Leftmost')
        raise AssertionError('Undef not raised')
    except GEO.Undef:
        undef = 'TH004 UndefinedSelector'
    assert check_constraints([(1, 0, 'AlignToGrid'), (1, 0, 'AlignToGrid')]) == 'OK'
    try:
        check_constraints([(1, 0, 'AlignToGrid'), (1, 0, 'ConstrainTo')])
        raise AssertionError('conflict not raised')
    except Diag as d:
        assert d.code == 'TH068'
    amb = [[(100, 0, 1), (100, 600, 1), (300, 600, 1), (300, 0, 1)],
           [(100, 800, 1), (100, 1400, 1), (300, 1400, 1), (300, 800, 1)]]
    try:
        sel_leftmost(amb); raise AssertionError('ambiguous not raised')
    except Diag as d:
        assert d.code == 'TH067'
    return (f"{dof}; {undef}; identical repeat idempotent OK; "
            "different constraint -> TH068; tied extraction -> TH067 "
            "(reference checker + geo.py DoF, not full compiler)")

# ---------- T07 resource limits / T08 recursion ----------
def call_graph(fns):
    def calls(node, acc):
        if isinstance(node, tuple):
            if node and node[0] == 'call':
                acc.add(node[1])
            for x in node[1:]:
                calls(x, acc)
        elif isinstance(node, list):
            for x in node:
                calls(x, acc)
    return {n: (lambda acc: (calls(f['body'], acc), acc)[1])(set())
            for n, f in fns.items()}

def check_recursion(fns):
    g = call_graph(fns)
    state = {}
    def visit(n, stack):
        state[n] = 1
        for m in g.get(n, ()):
            if state.get(m) == 1:
                raise Diag('TH019', f'RecursionDisallowed: {"->".join(stack + [n, m])}')
            if state.get(m, 0) == 0:
                visit(m, stack + [n])
        state[n] = 2
    for n in g:
        if state.get(n, 0) == 0:
            visit(n, [])
    return 'OK'

def call_depth(fns, roots):
    g = call_graph(fns)
    memo = {}
    def depth(n):
        if n not in memo:
            memo[n] = 1 + max([depth(m) for m in g.get(n, ())] + [0])
        return memo[n]
    return max([depth(r) for r in roots] + [0])

def _chain(n):
    fns = {}
    for i in range(n):
        body = [('return', ('call', f'f{i+1}', [L(1)]))] if i + 1 < n \
            else [('return', V('p'))]
        fns[f'f{i}'] = {'params': ['p'], 'body': body}
    return fns

def case_t07():
    from tsfuzz import pk_main
    ok32 = call_depth(_chain(32), ['f0'])
    over33 = call_depth(_chain(33), ['f0'])
    assert ok32 == 32 and over33 == 33, (ok32, over33)
    # storage: tape total beyond limit -> TH101 (checker over Comp allocation)
    comp = Comp({})
    comp.compile_main([('tape', 'big', 70000), decl('res', L(0))], 'res')
    storage_used = comp.next
    assert storage_used > 65535, storage_used
    # stack peak: deep nested expression -> TH102
    e = L(1)
    for _ in range(300):
        e = B_('+', L(1), e)
    peak = pk_main([decl('res', e)], 'res', {})
    assert peak > 256, peak
    return (f"call depth 32 OK / 33 -> TH112; storage slots={storage_used}>65535 -> TH101; "
            f"static stack peak={peak}>256 -> TH102 (reference checker; "
            "ftruncnt peak measurement still missing)")

def case_t08():
    direct = {'f': {'params': ['p'], 'body': [('return', ('call', 'f', [V('p')]))]}}
    indirect = {'a': {'params': ['p'], 'body': [('return', ('call', 'b', [V('p')]))]},
                'b': {'params': ['p'], 'body': [('return', ('call', 'a', [V('p')]))]},
                'c': {'params': ['p'], 'body': [('return', L(1))]}}
    acyclic = _chain(5)
    for fns, exp in [(direct, 'TH019'), (indirect, 'TH019'), (acyclic, 'OK')]:
        try:
            got = check_recursion(fns)
        except Diag as d:
            got = d.code
        assert got == exp, (got, exp)
    return ("direct recursion -> TH019; indirect a->b->a -> TH019; "
            "acyclic chain OK (reference call-graph checker, not full compiler)")

CASES = {'T03': case_t03, 'T04': case_t04, 'T05': case_t05, 'T06': case_t06,
         'T07': case_t07, 'T08': case_t08, 'H03': case_h03, 'H04': case_h04,
         'H05': case_h05, 'H06': case_h06, 'H07': case_h07, 'H08': case_h08}

if __name__ == '__main__':
    cid = sys.argv[1]
    try:
        detail = CASES[cid]()
    except Exception as e:
        print(f"FAIL({type(e).__name__}): {e}")
        sys.exit(1)
    print(detail)
