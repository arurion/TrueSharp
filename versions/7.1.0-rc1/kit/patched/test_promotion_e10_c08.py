#!/usr/bin/env python3
"""Promotion E10/C08: single-entry direct tests.

E10 cast saturation boundaries / extreme ppem / UPEM generalization and
C08 when sign-magnitude combinations / Modify non-`in` interval forms.
Standalone cases go through fullpath compile_source(); Modify cases go
through modify/source.py modify_source() (the Modify source-integration
entry).  Observable semantics are checked on both FreeType builds
(ftrun / ftrun2121) against an independent Fraction model; diagnostics
are checked by exact code list.  Reference-model scope; acceptance
headline PASS 24 / reference 7 / FAIL 0 unchanged, not folded in.
No GA/freeze/promotion declaration.  Exit 0 iff all pass.
"""
import os, sys, tempfile
from fractions import Fraction
from pathlib import Path

_BASE = os.environ.get('TS_VT_DIR', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _BASE)
sys.path.insert(0, str(Path(_BASE).parent.parent / 'modify'))
os.chdir(_BASE)
from fullpath import compile_source
from stage2_cases import RECT, run_outline
from vtlib import op, pushb
import vtlib
from tsc import PCS
import modify_proto as mp
import source as srcmod
from fontTools.ttLib import TTFont

PASS = FAIL = 0
def case(name, ok, detail=''):
    global PASS, FAIL
    if ok: PASS += 1; print(f'PASS {name} {detail}')
    else: FAIL += 1; print(f'FAIL {name} {detail}')

HI, LO = 2147483647, -2147483648
ALIGN = ('VerticalPair.Leftmost.Outer.AlignToGrid(); '
         'HorizontalBar.Middle.Bottom.AlignToGrid();')
INNER = 'VerticalPair.Leftmost.Inner'

def rha(fr):
    """round half away from zero of a Fraction."""
    if fr >= 0:
        return (fr.numerator * 2 + fr.denominator) // (2 * fr.denominator)
    return -rha(-fr)

def clamp(v):
    return max(LO, min(HI, v))

def cast_model(otype, itype, v, ppem, upem=2048):
    if (otype, itype) == ('px', 'funits'):
        return clamp(rha(Fraction(v * ppem * 64, upem)))
    if (otype, itype) == ('funits', 'px'):
        return 0 if ppem == 0 else clamp(rha(Fraction(v * upem, 64 * ppem)))
    if (otype, itype) == ('px', 'int'):
        return clamp(v * 64)
    if (otype, itype) == ('int', 'px'):
        return abs(v) // 64 if v >= 0 else -(abs(v) // 64)
    if (otype, itype) == ('bool', 'int'):
        return 1 if v else 0
    return v  # identity / reinterpretation

def lit(ty, v):
    if ty == 'bool':
        return 'true' if v else 'false'
    if ty == 'px':  # v is raw 26.6; exact 6-decimal form
        sign = '-' if v < 0 else ''
        a = abs(v)
        return f'{sign}{a // 64}.{(a % 64) * 15625:06d}.px'
    return f'{v}.{ty}' if ty in ('funits', 'frames') else f'{v}'

def ft(r, ppem=16, extra=b''):
    return run_outline(RECT, r.bytecode['A'] + extra, ppem=ppem,
                       prep=r.prep_bytecode, fpgm=r.fpgm_bytecode,
                       cvt=r.cvt or None)

_base_x = {}
def base_pt0_x(ppem):
    if ppem not in _base_x:
        r = compile_source(f'glyph("A") {{ {ALIGN} }}')
        _base_x[ppem] = ft(r, ppem=ppem)['ftrun'][0][0]
    return _base_x[ppem]

OBS_CODE = (op('SVTCA1') + pushb([0]) + PCS(3) + op('RS')
            + PCS(4096) + op('MUL') + op('SHPIX'))

def standalone_cast_matrix(name, rows):
    """rows: (itype, ival, otype, ppem).  Exact-value equality is
    observed as code=1 shifting pt0 by +64 on both builds."""
    bad = []
    for itype, ival, otype, ppem in rows:
        want = cast_model(otype, itype, ival, ppem)
        src = (f'prep {{ var inp: {itype} = {lit(itype, ival)}; '
               f'var res: {otype} = {lit(otype, 0)}; var code: int = 0; '
               f'res = cast<{otype}>(inp); '
               f'if (res == {lit(otype, want)}) {{ code = 1; }} }} '
               f'glyph("A") {{ {ALIGN} }}')
        r = compile_source(src)
        if not r.ok or r.codes:
            bad.append((itype, ival, otype, ppem, r.codes))
            continue
        pts = ft(r, ppem=ppem, extra=OBS_CODE)
        want_x = base_pt0_x(ppem) + 64
        if not all(pts[b][0][0] == want_x for b in pts):
            bad.append((itype, ival, otype, ppem, 'want', want, pts))
    case(name, not bad, f'n={len(rows)} bad={bad[:4]}')

# ---------- E10 standalone cast matrices ----------
def tpos_tneg(ppem):
    qp, rp = divmod(HI, ppem)
    return 32 * qp + (32 * rp + 15) // ppem, 32 * qp + (32 * rp + 47) // ppem

tp33, tn33 = tpos_tneg(33)
standalone_cast_matrix('E10-cast-px-funits', [
    ('funits', f, 'px', 16) for f in (1, -1, 3, -3, 16, -16)] + [
    ('funits', f, 'px', 1) for f in (HI, LO, 32, -32)] + [
    ('funits', f, 'px', 32) for f in (HI, LO)] + [
    ('funits', f, 'px', 33) for f in (tp33, tp33 + 1, -tn33, -tn33 - 1)] + [
    ('funits', f, 'px', 64)
    for f in (1073741823, 1073741824, -1073741824, -1073741825)] + [
    ('funits', f, 'px', 256) for f in (1000000, -1000000, HI, LO)] + [
    ('funits', f, 'px', 1024) for f in (65536, -65536)] + [
    ('funits', f, 'px', 65535)
    for f in (32, -32, 1048576, -1048576, HI, LO)] + [
    ('funits', HI, 'px', 8), ('funits', LO, 'px', 8)])

T31 = 31 * 67108864
standalone_cast_matrix('E10-cast-funits-px', [
    ('px', v, 'funits', 64) for v in (1, -1, 3, -3, 32, -32)] + [
    ('px', v, 'funits', 1)
    for v in (67108863, 67108864, -67108864, -67108865)] + [
    ('px', v, 'funits', 31) for v in (T31 - 1, T31, -T31, -T31 - 1)] + [
    ('px', v, 'funits', 32) for v in (HI, LO)] + [
    ('px', v, 'funits', 64) for v in (HI, LO)] + [
    ('px', v, 'funits', 2)
    for v in (134217727, 134217728, -134217728, -134217729)] + [
    ('px', v, 'funits', 65535) for v in (HI, LO, 65535, -65535)])

standalone_cast_matrix('E10-cast-px-int', [
    ('int', v, 'px', 16)
    for v in (33554431, 33554432, -33554432, -33554433, 0, 1, -1)] + [
    ('int', 33554432, 'px', 65535), ('int', -33554433, 'px', 1)])
standalone_cast_matrix('E10-cast-int-px', [
    ('px', v, 'int', 16) for v in (65, -65, 63, -63, 64, -64, HI, LO)])
standalone_cast_matrix('E10-cast-reinterpret', [
    ('funits', HI, 'int', 16), ('funits', LO, 'int', 16),
    ('frames', -5, 'int', 16), ('int', HI, 'funits', 16),
    ('int', LO, 'frames', 16), ('bool', 1, 'int', 16),
    ('bool', 0, 'int', 16), ('int', 5, 'bool', 16),
    ('int', 0, 'bool', 16), ('int', -3, 'bool', 16),
    ('px', 12345, 'px', 16), ('funits', -987, 'funits', 16)])

# fn-parameter cast (dynamic int -> px saturates through the call;
# a literal/val argument would be statically determined TH049, so
# the saturating input goes through a var)
r = compile_source(
    'fpgm { fn g(v: int) -> px { return cast<px>(v); } } '
    'prep { var code: int = 0; var inp: int = 33554432; '
    'if (g(inp) == 33554431.984375.px) { code = 1; } } '
    f'glyph("A") {{ {ALIGN} }}')
# code is slot 1 here (only prep global); observe slot 1
obs1 = (op('SVTCA1') + pushb([0]) + PCS(1) + op('RS')
        + PCS(4096) + op('MUL') + op('SHPIX'))
pts = ft(r, ppem=16, extra=obs1) if r.ok else {}
case('E10-fn-param-cast-sat',
     r.ok and all(pts[b][0][0] == base_pt0_x(16) + 64 for b in pts),
     f'codes={r.codes} pts={pts}')

# ---------- E10 static diagnostics ----------
def diag_matrix(name, rows):
    bad = []
    for label, src, want_ok, want_codes in rows:
        r = compile_source(src)
        if r.ok != want_ok or r.codes != want_codes:
            bad.append((label, r.ok, r.codes))
        if not want_ok and r.bytecode:
            bad.append((label, 'bytecode-not-empty'))
    case(name, not bad, f'n={len(rows)} bad={bad}')

G = f'glyph("A") {{ {ALIGN} }}'
diag_matrix('E10-static-diagnostics', [
    ('px-int-overflow', f'prep {{ var y: px = cast<px>(33554432); }} {G}',
     False, ['TH049']),
    ('px-int-edge', f'prep {{ var y: px = cast<px>(33554431); }} {G}',
     True, []),
    ('px-int-neg-overflow',
     f'prep {{ var y: px = cast<px>(-33554433); }} {G}', False, ['TH049']),
    ('unknown-target', f'prep {{ var y: int = cast<foo>(1); }} {G}',
     False, ['TH051']),
    ('frames-from-px', f'prep {{ var y: frames = cast<frames>(1.px); }} {G}',
     False, ['TH104']),
    ('funits-from-bool',
     f'prep {{ var y: funits = cast<funits>(true); }} {G}', False, ['TH104']),
    ('px-from-bool', f'prep {{ var y: px = cast<px>(true); }} {G}',
     False, ['TH104']),
    ('bool-from-px', f'prep {{ var y: bool = cast<bool>(1.px); }} {G}',
     False, ['TH104']),
    ('geo-target', f'prep {{ var y: int = cast<Selector>(1); }} {G}',
     False, ['TH104']),
    ('fn-param-bad-combo',
     f'fpgm {{ fn g(v: px) -> frames {{ return cast<frames>(v); }} }} {G}',
     False, ['TH104']),
    ('comment-no-fire',
     f'/* cast<foo>(1) cast<px>(33554432) */ prep {{ var x: int = 1; }} {G}',
     True, []),
    ('nested-cast',
     f'prep {{ var x: int = 33554432; '
     f'var y: px = cast<px>(cast<int>(x)); }} {G}', True, []),
])
diag_matrix('E10-th074-guards', [
    ('ppem0-px',
     f'prep {{ var f: funits = 1.funits; '
     f'if (ppem == 0) {{ var y: px = cast<px>(f); }} }} {G}',
     False, ['TH074']),
    ('ppem0-funits-ok',
     f'prep {{ var p: px = 1.px; '
     f'if (ppem == 0) {{ var y: funits = cast<funits>(p); }} }} {G}',
     True, []),
    ('ppem-neg-funits',
     f'prep {{ var p: px = 1.px; '
     f'if (ppem < 0) {{ var y: funits = cast<funits>(p); }} }} {G}',
     False, ['TH074']),
    ('ppem-huge',
     f'prep {{ var f: funits = 1.funits; '
     f'if (ppem > 65535) {{ var y: px = cast<px>(f); }} }} {G}',
     False, ['TH074']),
    ('else-branch',
     f'prep {{ var f: funits = 1.funits; '
     f'if (ppem >= 1) {{ }} else {{ var y: px = cast<px>(f); }} }} {G}',
     False, ['TH074']),
    ('short-circuit-and',
     f'prep {{ var f: funits = 1.funits; '
     f'var b: bool = ppem == 0 && cast<px>(f) > 0.px; }} {G}',
     False, ['TH074']),
    ('short-circuit-ok',
     f'prep {{ var f: funits = 1.funits; '
     f'var b: bool = ppem >= 1 && cast<px>(f) > 0.px; }} {G}', True, []),
    ('while-guard',
     f'prep {{ var f: funits = 1.funits; '
     f'while (ppem == 0) {{ var y: px = cast<px>(f); }} }} {G}',
     False, ['TH074']),
    ('for-guard',
     f'prep {{ var f: funits = 1.funits; '
     f'for (var i: int = 0; ppem > 65535; i += 1) '
     f'{{ var y: px = cast<px>(f); }} }} {G}', False, ['TH074']),
    ('in-range-guard-ok',
     f'prep {{ var f: funits = 1.funits; '
     f'if (ppem >= 1 && ppem <= 65535) '
     f'{{ var y: px = cast<px>(f); }} }} {G}', True, []),
    ('static-ppem64-overflow',
     f'prep {{ if (ppem == 64) '
     f'{{ var y: px = cast<px>(1073741824.funits); }} }} {G}',
     False, ['TH049']),
    ('th074-priority-over-th049',
     f'prep {{ if (ppem > 65535) '
     f'{{ var y: px = cast<px>(1073741824.funits); }} }} {G}',
     False, ['TH074']),
])

# ---------- C08 standalone when ----------
def when_src(arm, disp_raw, method='ShiftX', receiver=INNER, pre=''):
    return (f'{pre}glyph("A") {{ {ALIGN} when (ppem) {{ {arm} => '
            f'{receiver}.{method}({lit("px", disp_raw)}); }} }}')

def inner_x(r, ppem):
    pts = ft(r, ppem=ppem)
    return {b: pts[b][1][0] for b in pts}

# sign/magnitude matrix at ppem16, in-band interval; reference disp=8
ref = compile_source(when_src('in 9..56', 8))
ref_x = inner_x(ref, 16)
disps = [0, 1, -1, 7, -7, 8, -8, 9, -9, 16, -16, 24, -24, 32, -32,
         40, -40, 48, -48, 56, -56, 63, -63, 64, -64, 65, -65,
         72, -72, 128, -128, 1000, -1000]
bad = []
for d in disps:
    r = compile_source(when_src('in 9..56', d))
    want_codes = [] if d == 0 or (abs(d) <= 64 and d % 8 == 0) \
        else ['TH237']
    if not r.ok or r.codes != want_codes:
        bad.append((d, r.codes))
        continue
    got = inner_x(r, 16)
    # zero disp does not touch the point: IUP base = ref_x - 8 + 14
    want = {b: ref_x[b] + (d - 8) for b in got} if d else \
        {b: ref_x[b] + 6 for b in got}
    if got != want:
        bad.append((d, got, want))
case('C08-disp-sign-magnitude', not bad,
     f'n={len(disps)} ref_x={ref_x} bad={bad[:4]}')

# ppem boundaries: DELTAP disp32 in 9..56; promoted disp36 in 8..60
bad = []
for arm, d, ppems in (('in 9..56', 32,
                       (1, 8, 9, 24, 25, 40, 41, 56, 57, 64)),
                      ('in 8..60', 36, (7, 8, 9, 56, 60, 61))):
    r = compile_source(when_src(arm, d))
    rref = compile_source(when_src(arm, 8))
    lo, hi = (9, 56) if d == 32 else (8, 60)
    for ppem in ppems:
        got, base = inner_x(r, ppem), inner_x(rref, ppem)
        want = {b: base[b] + (d - 8 if lo <= ppem <= hi else 0)
                for b in got}
        if got != want:
            bad.append((arm, d, ppem, got, want))
r = compile_source(when_src('in 8..60', 36))
case('C08-ppem-boundaries', not bad and r.codes == ['TH206', 'TH237'],
     f'bad={bad[:4]} codes={r.codes}')

# interval forms: bytecode + warnings identical to equivalent in-form
forms = [('< 16', 'in 1..15'), ('<= 16', 'in 1..16'),
         ('> 56', 'in 57..65535'), ('>= 57', 'in 57..65535'),
         ('== 16', 'in 16..16'), ('>= 1', 'in 1..65535'),
         ('> 0', 'in 1..65535'), ('in 0..8', 'in 1..8'),
         ('in 0x9..0x38', 'in 9..56'), ('< 65536', 'in 1..65535'),
         ('== 65535', 'in 65535..65535'), ('<= 65535', 'in 1..65535')]
bad = []
for arm, equiv in forms:
    r, e = compile_source(when_src(arm, 32)), \
        compile_source(when_src(equiv, 32))
    if not r.ok or r.codes != e.codes or \
            r.bytecode.get('A') != e.bytecode.get('A'):
        bad.append((arm, r.codes, e.codes))
case('C08-interval-forms', not bad, f'n={len(forms)} bad={bad}')
# FT at extreme ppem for ==65535 (SHPIX condition with 65535 bound)
r = compile_source(when_src('== 65535', 32))
e = compile_source(when_src('== 65535', 8))
got, base = inner_x(r, 65535), inner_x(e, 65535)
case('C08-ft-ppem65535',
     all(got[b] - base[b] == 24 for b in got),
     f'got={got} base={base}')

# dead / shadowed / zero-first / partial / multi-block / multi-action
align_only = compile_source(f'glyph("A") {{ {ALIGN} }}')
bad = []
for arm in ('< 0', '<= 0', '< 1', '== 0', 'in 20..10', '> 65535',
            '>= 65536'):
    r = compile_source(when_src(arm, 32))
    if not r.ok or r.codes != ['TH235'] or \
            r.bytecode.get('A') != align_only.bytecode.get('A'):
        bad.append((arm, r.codes))
case('C08-dead-arms', not bad, f'bad={bad}')

src = (f'glyph("A") {{ {ALIGN} when (ppem) {{ '
       f'in 9..56 => {INNER}.ShiftX(0.5.px); '
       f'in 16..20 => {INNER}.ShiftX(0.25.px); }} }}')
r = compile_source(src)
single = compile_source(when_src('in 9..56', 32))
case('C08-fully-shadowed',
     r.ok and r.codes == ['TH235']
     and r.bytecode.get('A') == single.bytecode.get('A'),
     f'codes={r.codes}')
src = (f'glyph("A") {{ {ALIGN} when (ppem) {{ '
       f'in 9..20 => {INNER}.ShiftX(0.5.px); '
       f'in 16..56 => {INNER}.ShiftX(0.25.px); }} }}')
r = compile_source(src)
eff = compile_source(
    f'glyph("A") {{ {ALIGN} when (ppem) {{ '
    f'in 9..20 => {INNER}.ShiftX(0.5.px); '
    f'in 21..56 => {INNER}.ShiftX(0.25.px); }} }}')
case('C08-partially-shadowed',
     r.ok and r.codes == eff.codes == []
     and r.bytecode.get('A') == eff.bytecode.get('A')
     and inner_x(r, 16) == inner_x(single, 16),
     f'codes={r.codes}')
src = (f'glyph("A") {{ {ALIGN} when (ppem) {{ '
       f'in 9..56 => {INNER}.ShiftX(0.px); '
       f'in 9..56 => {INNER}.ShiftX(0.5.px); }} }}')
r = compile_source(src)
case('C08-zero-first-match',
     r.ok and r.codes == ['TH235']
     and r.bytecode.get('A') == align_only.bytecode.get('A'),
     f'codes={r.codes}')
src = (f'glyph("A") {{ {ALIGN} '
       f'when (ppem) {{ in 9..56 => {INNER}.ShiftX(0.5.px); }} '
       f'when (ppem) {{ in 9..56 => {INNER}.ShiftX(0.25.px); }} }}')
r = compile_source(src)
got = inner_x(r, 16)
case('C08-multi-block-th203-additive',
     r.ok and r.codes == ['TH203']
     and all(got[b] == ref_x[b] + 40 for b in got),
     f'codes={r.codes} got={got} ref={ref_x}')
src = (f'glyph("A") {{ {ALIGN} when (ppem) {{ in 9..56 => '
       f'{{ {INNER}.ShiftX(0.5.px); HorizontalBar.Middle.Inner.ShiftY(0.25.px); }} }} }}')
r = compile_source(src)
pts = ft(r, ppem=16) if r.ok else {}
case('C08-multi-action-block',
     r.ok and r.codes == []
     and all(pts[b][1][0] == ref_x[b] + 24 for b in pts),
     f'codes={r.codes} pts={pts}')

diag_matrix('C08-disp-expr-diagnostics', [
    ('const-arith', when_src('in 9..56', 0).replace(
        '0.000000.px', '0.25.px + 0.25.px'), True, []),
    ('const-paren', when_src('in 9..56', 0).replace(
        '0.000000.px', '(0.5.px)'), True, []),
    ('const-cast', when_src('in 9..56', 0).replace(
        '0.000000.px', 'cast<px>(1)'), True, []),
    ('tokens-const', when_src('in 9..56', 0,
                              pre='tokens { const W = 0.5.px; } ').replace(
        '0.000000.px', 'Tokens.W'), True, []),
    ('dynamic-var', when_src('in 9..56', 0,
                             pre='prep { var x: px = 0.5.px; } ').replace(
        '0.000000.px', 'x'), False, ['TH044']),
    ('tokens-val-cast', when_src(
        'in 9..56', 0, pre='tokens { val W = 120.funits; } ').replace(
        '0.000000.px', 'cast<px>(Tokens.W)'), False, ['TH044']),
    ('wrong-type', when_src('in 9..56', 0).replace(
        '0.000000.px', '1.funits'), False, ['TH104']),
    ('overflow', when_src('in 9..56', 0).replace(
        '0.000000.px', 'cast<px>(33554432)'), False, ['TH049']),
    ('negative-bound', when_src('< -1', 32), False, ['TH001']),
    ('nonliteral-bound',
     when_src('in x..10', 32, pre='prep { var x: int = 9; } '),
     False, ['TH001']),
    ('huge-bound', when_src('in 1..2147483648', 32), False, ['TH049']),
    ('comment-when-no-fire',
     f'glyph("A") {{ {ALIGN} '
     f'/* when (ppem) {{ < -1 => x.ShiftX(9.px); }} */ '
     f'when (ppem) {{ in 9..56 => {INNER}.ShiftX(0.5.px); }} }}',
     True, []),
])

# ---------- Modify (source-integration entry) ----------
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
NOTO = '/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf'
ASM_SHIFT = ('unsafe(AllowStackGlitch) { asm { PUSHB[1] 3, 64; '
             'SHPIX[]; } }')
M_ALIGN = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
           'Baseline.AlignToGrid(); %s }')

def run_font(path, gid, ppem, binary):
    vtlib.FTRUN = str(Path(_BASE) / binary)
    r, _ = vtlib.run(str(path), ppem=ppem, interp=35,
                     flags=vtlib.NOAUTO | 0x80, gids=(gid,))
    return r[0]

def glyph_instr(path):
    font = TTFont(path)
    prog = getattr(font['glyf']['H'], 'program', None)
    return bytes(prog.getBytecode()) if prog is not None else b''

with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    counter = [0]
    def modify(font_path, src):
        counter[0] += 1
        out = td / f'm{counter[0]}.ttf'
        g = srcmod.modify_source(font_path, out, mp.ModifyConfig(), src)
        return g, out

    # C08 Modify interval forms == equivalent in-form (instr + warnings),
    # FT coordinates at in/out ppem for representatives.
    bad = []
    for arm, equiv in (('<16', 'in 1..15'), ('<=16', 'in 1..16'),
                       ('>16', 'in 17..65535'), ('>=16', 'in 16..65535'),
                       ('==16', 'in 16..16'), ('>=1', 'in 1..65535'),
                       ('in 0..8', 'in 1..8')):
        ga, oa = modify(DEJAVU, M_ALIGN % (
            f'when (ppem) {{ {arm} => '
            'VerticalPair.Rightmost.Outer.ShiftX(1.px); }'))
        ge, oe = modify(DEJAVU, M_ALIGN % (
            f'when (ppem) {{ {equiv} => '
            'VerticalPair.Rightmost.Outer.ShiftX(1.px); }'))
        if ga.warnings != ge.warnings or \
                glyph_instr(oa) != glyph_instr(oe):
            bad.append((arm, ga.warnings, ge.warnings))
    case('C08-modify-interval-forms', not bad, f'bad={bad}')

    gbase, obase = modify(DEJAVU, M_ALIGN % '')
    gid = gbase.glyph_gids[0x48]
    bad = []
    for arm, ppem, want_dx in (('<16', 15, 64), ('<16', 16, 0),
                               ('==16', 16, 64), ('==16', 17, 0),
                               ('>56', 57, 64), ('>56', 56, 0),
                               ('>=1', 1, 64)):
        g, out = modify(DEJAVU, M_ALIGN % (
            f'when (ppem) {{ {arm} => '
            'VerticalPair.Rightmost.Outer.ShiftX(1.px); }'))
        for binary in ('ftrun', 'ftrun2121'):
            d0 = run_font(obase, gid, ppem, binary)
            d1 = run_font(out, gid, ppem, binary)
            dx = d1['pts'][5][0] - d0['pts'][5][0]  # K04 Outer=right edge
            if d1['err'] != 0 or dx != want_dx:
                bad.append((arm, ppem, binary, d1['err'], dx))
    case('C08-modify-ft-boundaries', not bad, f'bad={bad}')

    # first-match / zero / dead in Modify
    g, out = modify(DEJAVU, M_ALIGN % (
        'when (ppem) { in 9..56 => '
        'VerticalPair.Rightmost.Outer.ShiftX(1.px); '
        'in 16..20 => VerticalPair.Rightmost.Outer.ShiftX(0.5.px); }'))
    ge, oe = modify(DEJAVU, M_ALIGN % (
        'when (ppem) { in 9..56 => '
        'VerticalPair.Rightmost.Outer.ShiftX(1.px); }'))
    case('C08-modify-shadowed',
         g.warnings == ['TH206', 'TH235'] or g.warnings == ['TH235'],
         f'warnings={g.warnings}')
    case('C08-modify-shadowed-instr',
         glyph_instr(out) == glyph_instr(oe),
         f'len={len(glyph_instr(out))}/{len(glyph_instr(oe))}')
    g, out = modify(DEJAVU, M_ALIGN % (
        'when (ppem) { in 9..56 => '
        'VerticalPair.Rightmost.Outer.ShiftX(0.px); '
        'in 9..56 => VerticalPair.Rightmost.Outer.ShiftX(1.px); }'))
    case('C08-modify-zero-first',
         g.warnings == ['TH235']
         and glyph_instr(out) == glyph_instr(obase),
         f'warnings={g.warnings}')
    g, out = modify(DEJAVU, M_ALIGN % (
        'when (ppem) { <=0 => '
        'VerticalPair.Rightmost.Outer.ShiftX(1.px); }'))
    case('C08-modify-dead',
         g.warnings == ['TH235']
         and glyph_instr(out) == glyph_instr(obase),
         f'warnings={g.warnings}')

    # sign/magnitude representatives + warnings in Modify
    bad = []
    for disp, want_warn, want_dx in (
            ('-1.px', [], -64), ('1.015625.px', ['TH237'], 65),
            ('-0.140625.px', ['TH237'], -9), ('0.px', [], 0),
            ('2.px', ['TH237'], 128)):
        g, out = modify(DEJAVU, M_ALIGN % (
            f'when (ppem) {{ in 9..56 => '
            f'VerticalPair.Rightmost.Outer.ShiftX({disp}); }}'))
        if g.warnings != want_warn:
            bad.append((disp, g.warnings))
        for binary in ('ftrun', 'ftrun2121'):
            d0 = run_font(obase, gid, 16, binary)
            d1 = run_font(out, gid, 16, binary)
            dx = d1['pts'][5][0] - d0['pts'][5][0]  # K04 Outer=right edge
            if d1['err'] != 0 or dx != want_dx:
                bad.append((disp, binary, d1['err'], dx))
    case('C08-modify-sign-magnitude', not bad, f'bad={bad}')

    # alias receiver with non-in form
    ga, oa = modify(DEJAVU, M_ALIGN % (
        'val e = VerticalPair.Rightmost.Outer; '
        'when (ppem) { <16 => e.ShiftX(1.px); }'))
    ge, oe = modify(DEJAVU, M_ALIGN % (
        'when (ppem) { in 1..15 => '
        'VerticalPair.Rightmost.Outer.ShiftX(1.px); }'))
    case('C08-modify-alias-nonin',
         ga.warnings == ge.warnings
         and glyph_instr(oa) == glyph_instr(oe),
         f'warnings={ga.warnings}')

    # E10 Modify cast: exact equality observed as pt3 +64 (asm shift)
    def modify_cast_matrix(name, font_path, upem, rows):
        cfg = mp.ModifyConfig(components={'prep': 'replace',
                                          'glyph_instr': 'replace'}) \
            if upem != 2048 else mp.ModifyConfig()
        counter[0] += 1
        ob = td / f'm{counter[0]}.ttf'
        gb = srcmod.modify_source(font_path, ob, cfg, M_ALIGN % '')
        gid_ = gb.glyph_gids[0x48]
        bad_ = []
        for itype, ival, otype, ppem in rows:
            want = cast_model(otype, itype, ival, ppem, upem=upem)
            src = M_ALIGN % (
                f'compute {{ var inp: {itype} = {lit(itype, ival)}; '
                f'var res: {otype} = cast<{otype}>(inp); '
                f'if (res == {lit(otype, want)}) {{ {ASM_SHIFT} }} }}')
            try:
                counter[0] += 1
                out_ = td / f'm{counter[0]}.ttf'
                g_ = srcmod.modify_source(font_path, out_, cfg, src)
            except Exception as e:  # noqa: BLE001
                bad_.append((itype, ival, otype, ppem, repr(e)))
                continue
            for binary in ('ftrun', 'ftrun2121'):
                d0 = run_font(ob, gid_, ppem, binary)
                d1 = run_font(out_, gid_, ppem, binary)
                dx = d1['pts'][3][0] - d0['pts'][3][0]
                if d1['err'] != 0 or dx != 64:
                    bad_.append((itype, ival, otype, ppem, binary,
                                 'want', want, d1['err'], dx))
        case(name, not bad_, f'n={len(rows)} bad={bad_[:4]}')

    # Noto UPEM=1000 saturation thresholds (independent model search)
    def sat_threshold(fn):
        lo_, hi_ = 0, HI
        while lo_ < hi_:
            mid = (lo_ + hi_ + 1) // 2
            if fn(mid) <= HI:
                lo_ = mid
            else:
                hi_ = mid - 1
        return lo_
    t_px = sat_threshold(lambda f: rha(Fraction(f * 32 * 64, 1000)))
    t_fu = sat_threshold(lambda v: rha(Fraction(v * 1000, 64)))
    modify_cast_matrix('E10-modify-cast-upem1000', NOTO, 1000, [
        ('funits', 500, 'px', 32), ('funits', 1, 'px', 8),
        ('funits', -1, 'px', 8), ('funits', 1, 'px', 7),
        ('funits', t_px, 'px', 32), ('funits', t_px + 1, 'px', 32),
        ('funits', -t_px - 1, 'px', 32), ('funits', -t_px - 2, 'px', 32),
        ('funits', 16, 'px', 65535), ('funits', HI, 'px', 1),
        ('px', 2048, 'funits', 32), ('px', 3, 'funits', 64),
        ('px', -3, 'funits', 64),
        ('px', t_fu, 'funits', 1), ('px', t_fu + 1, 'funits', 1),
        ('px', -t_fu - 1, 'funits', 1), ('px', -t_fu - 2, 'funits', 1),
        ('px', HI, 'funits', 65535), ('px', LO, 'funits', 65535),
    ])
    modify_cast_matrix('E10-modify-cast-upem2048', DEJAVU, 2048, [
        ('int', 33554432, 'px', 16), ('int', -33554433, 'px', 16),
        ('px', 65, 'int', 16), ('px', -65, 'int', 16),
        ('int', 5, 'bool', 16), ('funits', 1073741824, 'px', 64),
        ('px', 67108864, 'funits', 1),
    ])

print(f'\n{PASS}/{PASS + FAIL} PASS, {FAIL} FAIL')
sys.exit(0 if FAIL == 0 else 1)
