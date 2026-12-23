#!/usr/bin/env python3
"""FAIL-11 group1: D05 / D06 / E11 / E15 through the single entry
compile_source() (plus FreeType both builds for observable values,
ftruncnt for helper peak, and spec-draft text checks).

D05 termination non-guarantee vs static resource diagnostics vs
    rasterizer runtime limits (spec 7.2(2)).
D06 zero-division guard in exactly one place, inside the shared
    helpers signed_tdiv/signed_mod (spec 5.5.7); canonical generated
    length / stack peak values (spec 5.2 table).
E11 unit-type / bool internal value ranges, constant-folding
    TH049 vs runtime arithmetic overflow (7.2(7) undefined) vs
    cast saturation (spec 3.5.1 table).
E15 tape diagnostics, dynamic-index clamp column, zero-init
    boundaries (spec 3.3).

Reference-model scope; acceptance 31 headline unchanged and not
folded in.  Residual FAILs are printed separately and are not in
the case denominator.  Exit 0 iff every asserted case passes.
"""
import os, re, subprocess, sys, tempfile
_BASE = os.environ.get('TS_VT_DIR', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _BASE); os.chdir(_BASE)
import vtlib
from vtlib import op, pushb, build_font
from fullpath import compile_source
from stage2_cases import RECT, run_outline
from tsc import PCS, TZ0, tz_fpgm
import vthelpers as H

PASS = FAIL = 0
RESIDUAL = []
def case(name, ok, detail=''):
    global PASS, FAIL
    if ok: PASS += 1; print(f'PASS {name} {detail}')
    else: FAIL += 1; print(f'FAIL {name} {detail}')

ALIGN = ('VerticalPair.Leftmost.Outer.AlignToGrid(); '
         'HorizontalBar.Middle.Bottom.AlignToGrid();')
INNER = 'VerticalPair.Leftmost.Inner'
LO, HI = -2**31, 2**31 - 1

def G(body, prefix=''):
    return f'{prefix}glyph("A") {{ compute {{ {body} }} {ALIGN} }}'

def expect(name, src, codes, contours=None):
    r = compile_source(src, contours)
    case(name, r.codes == codes, f'got={r.codes} want={codes}')
    return r

def coords(r, ppem=16):
    return run_outline(RECT, r.bytecode['A'], ppem=ppem,
                       prep=r.prep_bytecode, fpgm=r.fpgm_bytecode)

_base = compile_source(f'glyph("A") {{ {ALIGN} }}', {'A': RECT})
_const1 = compile_source(f'glyph("A") {{ {ALIGN} {INNER}.ShiftX(1.px); }}',
                         {'A': RECT})
BASE, CONST1 = coords(_base), coords(_const1)

def obs(name, body, cond, want, prefix='', ppem=16):
    """Shift inner edge by 1px iff cond; compare both FT builds
    against the no-shift / const-1px outlines."""
    r = compile_source(
        f'{prefix}glyph("A") {{ {ALIGN} compute {{ {body} '
        f'if ({cond}) {{ {INNER}.ShiftX(1.px); }} }} }}', {'A': RECT})
    if not r.ok:
        case(name, False, f'compile codes={r.codes}')
        return r
    got = coords(r, ppem=ppem)
    if ppem == 16:
        exp = CONST1 if want else BASE
    else:
        exp = coords(_const1 if want else _base, ppem=ppem)
    case(name, got == exp,
         f'want_shift={want} got={got["ftrun"][1]} exp={exp["ftrun"][1]}')
    return r

def run_ft(font_bytes, flags, gids=(1,), ppem=16):
    out = {}
    with tempfile.NamedTemporaryFile(suffix='.ttf', delete=False) as fh:
        fh.write(font_bytes); path = fh.name
    try:
        for b in ('ftrun', 'ftrun2121'):
            r = subprocess.run(['./' + b, path, str(ppem), '35', flags]
                               + [str(g) for g in gids],
                               capture_output=True, text=True, timeout=120)
            rows = []
            for line in r.stdout.strip().split('\n'):
                parts = line.split()
                pts = [tuple(int(v) for v in p.split(','))
                       for p in parts[3:]] if len(parts) > 3 else []
                rows.append((parts[1] if len(parts) > 1 else '?', pts))
            out[b] = rows
    finally:
        os.unlink(path)
    return out

spec = open(os.path.join(_BASE, '..', '..', 'spec',
                         'truesharp-spec-7.1.0-rc1-draft.md')).read()

# ================= D05: termination / static / VM limits =================
case('D05-spec-text',
     '停止性を保証せず、コンパイラに停止性判定を要求しない' in spec
     and '通常の完了として扱ってはならない' in spec)
# compiler does not decide termination: infinite / runtime-dependent
# loops compile without a termination diagnostic
expect('D05-while-true-compiles',
       G('var i: int = 0; while (true) { i += 1; }'), [], {'A': RECT})
expect('D05-while-runtime-compiles',
       G('var i: int = 0; while (i < ppem * 100000) { i += 1; }'),
       [], {'A': RECT})
# finite loop completes and the post-loop value is observable
obs('D05-finite-loop-completes',
    'var i: int = 0; while (i < 10) { i += 1; }', 'i == 10', True)
# infinite glyph loop: pedantic FT stops with err=139 on both builds;
# default mode silently truncates (err=0 but outline != completed
# finite outline), which must not be read as normal completion
r_inf = expect('D05-inf-compile', G(
    'var i: int = 0; while (true) { i += 1; }'), [], {'A': RECT})
ped = run_ft(r_inf.font_bytes, '8088')
case('D05-inf-glyph-pedantic-139',
     all(ped[b][0][0] == 'err=139' for b in ped), f'{ped}')
dflt = run_ft(r_inf.font_bytes, '8008')
case('D05-inf-glyph-default-truncated-not-complete',
     all(dflt[b][0][0] == 'err=0'
         and dflt[b][0][1][1][0] != CONST1[b][1][0] for b in dflt),
     f'{dflt} completed_inner_x={CONST1["ftrun"][1][0]}')
# infinite prep loop: err=139 in both load modes, both builds
r_prep_inf = compile_source(
    f'prep {{ var i: int = 0; while (true) {{ i += 1; }} }} '
    f'glyph("A") {{ {ALIGN} }}', {'A': RECT})
case('D05-prep-inf-compiles', r_prep_inf.ok, f'{r_prep_inf.codes}')
for flags in ('8088', '8008'):
    got = run_ft(r_prep_inf.font_bytes, flags)
    case(f'D05-prep-inf-139-{flags}',
         all(got[b][0][0] == 'err=139' for b in got), f'{got}')
# static resource excess is a compile-time diagnostic, distinct from
# the runtime limit above: depth / storage / peak / bytecode length
chain = lambda n: ('fpgm { ' + ' '.join(
    f'fn f{i}() -> int {{ return f{i+1}(); }}' for i in range(n))
    + f' fn f{n}() -> int {{ return 1; }} }} prep {{ var x: int = f0(); }}')
expect('D05-static-depth33-TH112', chain(32), ['TH112'])
expect('D05-static-storage-TH101',
       'prep { tape<int, 40000> a; tape<int, 25535> b; }', ['TH101'])
nest = '1'
for _ in range(256):
    nest = f'(1 + {nest})'
expect('D05-static-peak257-TH102', f'prep {{ var x: int = {nest}; }}',
       ['TH102'])
body = ' '.join('x += 1;' for _ in range(20000))
expect('D05-static-length-TH111',
       G(f'var x: int = 0; {body}'), ['TH111'], {'A': RECT})
# recursion is banned statically (TH019), unlike loops
expect('D05-recursion-TH019',
       'fpgm { fn f() -> int { return f(); } } '
       'prep { var x: int = f(); }', ['TH019'])

# ================= D06: zero-division guard, one place =================
case('D06-spec-text',
     '内部に1か所だけ置かなければならない' in spec
     and '呼出側に同じガードを二重に合成してはならない' in spec)
# constant zero divisor is TH106, never delegated to the runtime guard
for name, expr in [('div0', '100 / 0'), ('mod0', '100 % 0'),
                   ('div-expr0', '100 / (1 - 1)'),
                   ('short-circuit', 'false && (1 / 0 == 0)')]:
    src = (G(f'var b: bool = {expr};') if '&&' in expr
           else G(f'var b: int = {expr};'))
    expect(f'D06-const-{name}-TH106', src, ['TH106'])
# dynamic zero divisor returns 0 for both / and % (both FT builds);
# divisor is ppem-16 == 0 at ppem 16, so it is not constant-folded
obs('D06-dyn-div-zero', 'var a: int = ppem - 16; var q: int = 100 / a;',
    'q == 0', True)
obs('D06-dyn-mod-zero', 'var a: int = ppem - 16; var q: int = 100 % a;',
    'q == 0', True)
obs('D06-dyn-div-zero-neg-dividend',
    'var a: int = ppem - 16; var q: int = -100 / a;', 'q == 0', True)
# compound assignment through the same helper tail
obs('D06-compound-div-zero',
    'var a: int = ppem - 16; var x: int = 7; x /= a;', 'x == 0', True)
obs('D06-tape-compound-mod-zero', 'var a: int = ppem - 16; t[0] = 7;'
    ' t[0] %= a;', 't[0] == 0', True, prefix='prep { tape<int, 4> t; } ')
# truncation toward zero / remainder sign follows dividend
for name, expr, want in [('div-neg', '-7 / (ppem - 14)', -3),
                         ('mod-neg', '-7 % (ppem - 14)', -1),
                         ('mod-neg-divisor', '7 % (14 - ppem)', 1),
                         ('div-lo-lo', f'{LO} / ({LO} + ppem - 16)', 1),
                         ('div-by-lo', f'100 / ({LO} + ppem - 16)', 0),
                         ('mod-by-lo', f'100 % ({LO} + ppem - 16)', 100),
                         ('div-lo-neg1-sat', f'{LO} / (15 - ppem)', HI),
                         ('mod-lo-neg1', f'{LO} % (15 - ppem)', 0)]:
    obs(f'D06-{name}', f'var q: int = {expr};', f'q == {want}', True)
# guard placement: helper bodies contain the B==0 guard exactly as
# the outermost branch; generated call sites are bare PUSH fid; CALL
# with no DUP/IF...ELSE/POP/POP/0/EIF caller guard column.
for hname in ('signed_tdiv', 'signed_mod'):
    hbody = H.fns[hname][1]
    case(f'D06-guard-inside-{hname}',
         len(hbody) == 1 and hbody[0][0] == 'if'
         and hbody[0][1] == ('eq', 'B', 0)
         and hbody[0][2] == [('set', 'res', 0)], f'{hbody[0][:3]}')
r_div = expect('D06-divmod-compile',
               G('var a: int = ppem; var b: int = 100 / a;'
                 ' var c: int = 100 % a;'), [], {'A': RECT})
guard_col = op('DUP') + op('IF')
case('D06-callsite-no-caller-guard',
     guard_col not in r_div.bytecode['A']
     and PCS(H.FID['signed_tdiv']) + op('CALL') in r_div.bytecode['A']
     and PCS(H.FID['signed_mod']) + op('CALL') in r_div.bytecode['A'],
     r_div.bytecode['A'].hex())
# canonical generated length / peak (spec 5.2): helper FDEF lengths
# include the in-helper guard; fpgm total and resource peak match
# the canonical accounting (opRelPeak / =4, % =5, so the bare
# expression relPeak is 2+4=6 / 2+5=7; the scalar declaration
# below additionally pre-pushes the destination slot, spec
# 5.5.1(1) PushConst32(slot_v); [RHS]; WS[]; with peak
# d_cur + max(w(slot_v), 1 + relPeak(RHS)) = 7 / 8 at d_cur=0.
# The earlier 6/7 expectation omitted that slot pre-push).
_helpers, _info = H.build_fpgm()
case('D06-canonical-helper-sizes',
     _info['signed_tdiv'][1] == 395 and _info['signed_mod'][1] == 390
     and _info['tdiv_pos'][1] == 2599,
     f"tdiv={_info['signed_tdiv']} mod={_info['signed_mod']}")
case('D06-canonical-fpgm-len',
     len(r_div.fpgm_bytecode) == 2599 + 395 + 390
     and r_div.resource['fpgm_len'] == len(r_div.fpgm_bytecode)
     and r_div.resource['helpers'] == ['signed_mod', 'signed_tdiv',
                                       'tdiv_pos'],
     f"len={len(r_div.fpgm_bytecode)} res={r_div.resource['fpgm_len']}")
r_only_div = compile_source(G('var b: int = 100 / ppem;'), {'A': RECT})
r_only_mod = compile_source(G('var b: int = 100 % ppem;'), {'A': RECT})
case('D06-canonical-peak',
     r_only_div.resource['peak'] == 7 and r_only_mod.resource['peak'] == 8,
     f"div_peak={r_only_div.resource['peak']} "
     f"mod_peak={r_only_mod.resource['peak']}")
# measured helper peak (ftruncnt maxtop, empty-stack convention of
# helper_size_audit) incl. B=0 inputs stays within peak_internal
def measure_peak(prog, fpgm):
    with tempfile.NamedTemporaryFile(suffix='.ttf', delete=False) as fh:
        path = fh.name
    try:
        build_font(path, prog, npts=8, fpgm=fpgm, maxfdefs=80,
                   maxstack=512, maxstorage=65535)
        env = dict(os.environ, INSCNT='1')
        o = subprocess.run([os.path.join(_BASE, 'ftruncnt'), path, '16',
                            '35', '8088', '1'], capture_output=True,
                           text=True, env=env, timeout=120)
        m = re.search(r'gid=1 err=(\d+)', o.stdout)
        peaks = [int(x) for x in re.findall(
            r'INSCNT range=3 count=\d+ maxtop=(\d+)', o.stderr)]
        return (int(m.group(1)) if m else -1,
                max(peaks) if peaks else None)
    finally:
        os.unlink(path)

for hname, bound, inputs in [
        ('signed_tdiv', 6, [(LO, 3), (HI, 7), (LO, LO), (100, 0),
                            (LO, 0)]),
        ('signed_mod', 7, [(LO, 3), (HI, 7), (LO, LO), (100, 0),
                           (LO, 0)])]:
    fid = _info[hname][0]
    results = [measure_peak(PCS(a) + PCS(b) + PCS(fid) + op('CALL')
                            + op('POP'), _helpers)
               for a, b in inputs]
    case(f'D06-measured-peak-{hname}',
         all(e == 0 and p is not None and p <= bound
             for e, p in results),
         f'bound={bound} results={results}')

# ================= E11: unit / bool ranges, overflow =================
case('E11-spec-text',
     '| `bool` | `0` または `1` のみ' in spec
     and '実行時 32 ビット符号付き整数オーバーフロー' in spec
     and '33554431.984375' in spec)
# literal boundaries per type (internal 32-bit / 26.6 raw range)
for name, decl, codes in [
        ('int-max', f'var x: int = {HI};', []),
        ('int-min', f'var x: int = {LO};', []),
        ('int-over', f'var x: int = {HI + 1};', ['TH049']),
        ('funits-max', f'var x: funits = {HI}.funits;', []),
        ('funits-min', f'var x: funits = {LO}.funits;', []),
        ('funits-over', f'var x: funits = {HI + 1}.funits;', ['TH049']),
        ('frames-max', f'var x: frames = {HI}.frames;', []),
        ('frames-over', f'var x: frames = {HI + 1}.frames;', ['TH049']),
        ('px-max', 'var x: px = 33554431.984375.px;', []),
        ('px-min', 'var x: px = -33554432.0.px;', []),
        ('px-over', 'var x: px = 33554432.0.px;', ['TH049'])]:
    expect(f'E11-lit-{name}', G(decl), codes)
# constant-folding overflow is TH049 (divisor -1 / LO is TH106,
# LO % -1 folds to 0); shift amount range is TH061
for name, decl, codes in [
        ('add-over', f'var x: int = {HI} + 1;', ['TH049']),
        ('funits-add-over', f'var x: funits = {HI}.funits + 1.funits;',
         ['TH049']),
        ('px-add-over', 'var x: px = 33554431.984375.px + 0.015625.px;',
         ['TH049']),
        ('frames-mul-over', 'var x: frames = 100000.frames * 100000;',
         ['TH049']),
        ('neg-lo', f'var x: int = -({LO});', ['TH049']),
        ('shift-over', 'var x: int = 1 << 31;', ['TH049']),
        ('shift-amt', 'var x: int = 1 << 32;', ['TH061']),
        ('div-lo-neg1', f'var x: int = {LO} / -1;', ['TH106']),
        ('mod-lo-neg1-ok', f'var x: int = {LO} % -1;', [])]:
    expect(f'E11-const-{name}', G(decl), codes)
obs('E11-const-mod-lo-neg1-value', f'var x: int = {LO} % -1;',
    'x == 0', True)
# type rules that keep bool / unit values inside their ranges
for name, decl, codes in [
        ('bool-arith', 'var b: bool = true + false;', ['TH104']),
        ('bool-order', 'var b: bool = true < false;', ['TH023']),
        ('bool-eq-int', 'var b: bool = true == 1;', ['TH023']),
        ('unit-mix', 'var x: funits = 1.funits + 1.px;', ['TH104']),
        ('unit-mul-unit', 'var x: funits = 2.funits * 3.funits;',
         ['TH104']),
        ('cast-bool-px', 'var b: bool = cast<bool>(1.px);', ['TH104']),
        ('cast-frames-px', 'var x: frames = cast<frames>(1.px);',
         ['TH104']),
        ('not-int', 'var b: bool = !1;', ['TH024']),
        ('bitnot-bool', 'var x: int = ~true;', ['TH024'])]:
    expect(f'E11-type-{name}', G(decl), codes)
# bool internal value is always normalized to 0/1 on every
# generation path: cast, comparison, logic, tape storage
obs('E11-bool-cast-neg', 'var b: bool = cast<bool>(ppem - 21);'
    ' var x: int = cast<int>(b);', 'x == 1', True)
obs('E11-bool-cast-zero', 'var b: bool = cast<bool>(ppem - 16);'
    ' var x: int = cast<int>(b);', 'x == 0', True)
obs('E11-bool-compare-logic',
    'var b: bool = ppem > 10 && !(ppem < 10) || false;'
    ' var x: int = cast<int>(b);', 'x == 1', True)
obs('E11-bool-tape', 't[0] = cast<bool>(ppem);'
    ' var x: int = cast<int>(t[0]);', 'x == 1', True,
    prefix='prep { tape<bool, 2> t; } ')
# dynamic cast output overflow saturates (not UB, not wrap)
obs('E11-cast-px-int-sat-hi',
    'var x: int = ppem + 33554431; var p: px = cast<px>(x);',
    'p == 33554431.984375.px', True)
obs('E11-cast-px-int-sat-lo',
    'var x: int = ppem - 33554448; var p: px = cast<px>(x);',
    'p == -33554432.0.px', True)
# ppem 64: HI funits * 64 / 32 overflows the px raw range
obs('E11-cast-px-funits-sat-hi',
    f'var f: funits = {HI}.funits; var p: px = cast<px>(f);',
    'p == 33554431.984375.px', True, ppem=64)
obs('E11-cast-funits-px-sat-hi',
    'var p: px = 33554431.984375.px; var f: funits = cast<funits>(p);',
    f'f == {HI}.funits', True)
obs('E11-cast-int-px-trunc',
    'var p: px = -1.5.px; var x: int = cast<int>(p + cast<px>(ppem - 16));',
    'x == -1', True)
# dynamic arithmetic overflow: not diagnosed at compile time and
# not saturated; the result is 7.2(7) undefined behaviour, so no
# FT value is asserted here (only that generation succeeds).
expect('E11-dyn-overflow-compiles-UB',
       G(f'var x: int = ppem + {HI};'), [], {'A': RECT})
expect('E11-dyn-overflow-unit-compiles-UB',
       G(f'var x: funits = cast<funits>(ppem) + {HI}.funits;'),
       [], {'A': RECT})

# ================= E15: tape diagnostics / clamp / zero-init =================
case('E15-spec-text',
     '正規クランプ列の生成を必須とし' in spec
     and 'ゼロ初期化は、宣言スコープへ入る時点で完了' in spec)
TAPE4 = 'prep { tape<int, 4> t; } '
# declaration diagnostics
for name, src, codes in [
        ('len0', 'prep { tape<int, 0> t; }', ['TH031']),
        ('len65535', 'prep { tape<int, 65535> t; }', ['TH031']),
        ('len-dyn', 'prep { tape<int, ppem> t; }', ['TH044']),
        ('len-unit', 'prep { tape<int, 4.px> t; }', ['TH104']),
        ('elem-void', 'prep { tape<void, 4> t; }', ['TH051']),
        ('elem-nested', G('tape<tape<int, 2>, 4> t;'), ['TH103']),
        ('fn-scope', 'fpgm { fn f() -> int { tape<int, 4> t;'
                     ' return 1; } } prep { var x: int = f(); }',
         ['TH045']),
        ('if-scope', G('if (true) { tape<int, 4> t; }'), ['TH045']),
        ('length-assign', TAPE4 + G('t.length = 3;'), ['TH008'])]:
    expect(f'E15-decl-{name}', src, codes)
# constant index out of range is TH025 on read / write / compound,
# for every ConstExpr form; index type is TH104 on both sides;
# folding errors inside the index keep their own codes.
for name, body, codes in [
        ('read-lit', 'var x: int = t[4];', ['TH025']),
        ('read-neg', 'var x: int = t[-1];', ['TH025']),
        ('read-expr', 'var x: int = t[2 + 2];', ['TH025']),
        ('read-paren', 'var x: int = t[(4)];', ['TH025']),
        ('read-length', 'var x: int = t[t.length];', ['TH025']),
        ('read-length-ok', 'var x: int = t[t.length - 1];', []),
        ('read-div0-idx', 'var x: int = t[1 / 0];', ['TH106']),
        ('read-overflow-idx', f'var x: int = t[{HI} + 1];', ['TH049']),
        ('read-bool-idx', 'var x: int = t[true];', ['TH104']),
        ('read-unit-idx', 'var x: int = t[1.funits];', ['TH104']),
        ('write-lit', 't[4] = 1;', ['TH025']),
        ('write-expr', 't[2 + 2] = 1;', ['TH025']),
        ('write-bool-idx', 't[true] = 1;', ['TH104']),
        ('compound-lit', 't[4] += 1;', ['TH025']),
        ('compound-bitand', 't[4] &= 1;', ['TH025']),
        ('compound-unit-idx', 't[1.px] += 1;', ['TH104']),
        ('dyn-idx-ok', 'var x: int = t[ppem];', []),
        ('val-idx-dynamic', 'val i: int = 4; var x: int = t[i];', [])]:
    expect(f'E15-idx-{name}', TAPE4 + G(body), codes)
expect('E15-idx-tokens-const',
       'tokens { const I = 4; } ' + TAPE4
       + G('var x: int = t[Tokens.I];'), ['TH025'])
obs('E15-length-value', 'var x: int = t.length;', 'x == 4', True,
    prefix=TAPE4)
# dynamic index clamp: read saturates to [0, N-1] on both ends
obs('E15-clamp-read-hi',
    't[0] = 10; t[3] = 40; var i: int = ppem; var x: int = t[i];',
    'x == 40', True, prefix=TAPE4)
obs('E15-clamp-read-lo',
    't[0] = 10; t[3] = 40; var i: int = ppem - 21; var x: int = t[i];',
    'x == 10', True, prefix=TAPE4)
# write clamp lands on the edge element, neighbour tape untouched
obs('E15-clamp-write-hi',
    'var i: int = ppem + 84; t[i] = 99;',
    't[3] == 99 && u[0] == 0', True,
    prefix='prep { tape<int, 4> t; tape<int, 4> u; } ')
obs('E15-clamp-write-lo',
    'var i: int = 0 - ppem; t[i] = 77;',
    't[0] == 77 && u[3] == 0', True,
    prefix='prep { tape<int, 4> t; tape<int, 4> u; } ')
obs('E15-clamp-compound',
    't[3] = 5; var i: int = ppem; t[i] += 2;', 't[3] == 7', True,
    prefix=TAPE4)
# canonical clamp column [idx]; PUSHB 0; MAX; PushConst32(N-1); MIN
r_clamp = compile_source(
    TAPE4 + G('var i: int = ppem; var x: int = t[i]; t[i] = x;'),
    {'A': RECT})
clamp_col = pushb([0]) + op('MAX') + PCS(3) + op('MIN')
case('E15-clamp-column-generated',
     r_clamp.ok and r_clamp.bytecode['A'].count(clamp_col) == 2,
     f"count={r_clamp.bytecode.get('A', b'').count(clamp_col)} "
     f"{r_clamp.bytecode.get('A', b'').hex()}")
# zero-init boundaries: N<=16 inline, N>16 tz hierarchy with only
# the needed stages (k = floor(log2(N/16)))
for n, fpgm_len in [(1, 0), (16, 0), (17, 116), (32, 126),
                    (33, 126), (65534, 226)]:
    r = compile_source(f'prep {{ tape<int, {n}> t; }}')
    case(f'E15-zero-init-N{n}',
         r.ok and len(r.fpgm_bytecode) == fpgm_len,
         f'ok={r.ok} codes={r.codes} fpgm={len(r.fpgm_bytecode)} '
         f'prep={len(r.prep_bytecode)}')
case('E15-tz-stage-lengths',
     [len(tz_fpgm(k)) for k in range(12)]
     == [116 + 10 * k for k in range(12)])
# zero-init is observable: a second sibling compute re-enters the
# tape scope and reads 0, not the first block's stored value
r_sib = compile_source(
    f'glyph("A") {{ {ALIGN} compute {{ tape<int, 4> t; t[0] = 5; }} '
    f'compute {{ tape<int, 4> t; if (t[0] == 0) '
    f'{{ {INNER}.ShiftX(1.px); }} }} }}', {'A': RECT})
case('E15-zero-init-reentry',
     r_sib.ok and coords(r_sib) == CONST1, f'{r_sib.codes}')
# prep tape read before any write is the zero-initialized value,
# and a prep write after declaration survives into the glyph
obs('E15-zero-init-prep-read', 'var x: int = t[2];', 'x == 0', True,
    prefix=TAPE4)
obs('E15-prep-write-visible', 'var x: int = t[0];', 'x == 5', True,
    prefix='prep { tape<int, 4> t; t[0] = 5; } ')
# storage boundary with the reserved slot 0 counted
r_max = compile_source('prep { tape<int, 65534> t; }')
case('E15-storage-max-ok',
     r_max.ok and r_max.resource['storage'] == 65535
     and r_max.resource['storage_match'], f"{r_max.resource}")
expect('E15-storage-over-TH101',
       'prep { var g: int = 1; tape<int, 65534> t; }', ['TH101'])

# ---- residual FAILs (printed, not in the denominator) ----
RESIDUAL += [
    # E15 residuals (Modify tz, sibling non-shared allocation,
    # unsafe clamp omission, tz resource accounting) are resolved
    # and covered by test_e15_residual.py; only the D06 half of
    # the old unsafe residual remains:
    'D06 unsafe scope: zero-division guard omission inside '
    'unsafe is not implemented; the safe guard is retained '
    '(within 7.2 undefined-behaviour scope, but the canonical '
    'unsafe column is not matched)',
    'E11 runtime arithmetic overflow is 7.2(7) undefined: no '
    'value asserted; 32-bit FT_Long wrap behaviour not verified '
    'in this test',
    'D05 rasterizers other than FreeType and the exact total-'
    'instruction cap formula are not verified; only the FT '
    'err=139 / silent-truncation distinction is measured',
]
for u in RESIDUAL:
    print(f'FAIL residual: {u}')
print(f'{PASS}/{PASS + FAIL} PASS (reference-model scope; '
      f'acceptance 31 headline unchanged, not folded in; '
      f'{len(RESIDUAL)} residual FAIL listed above)')
sys.exit(0 if FAIL == 0 else 1)
