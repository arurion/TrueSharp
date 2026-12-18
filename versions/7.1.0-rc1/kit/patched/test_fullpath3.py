#!/usr/bin/env python3
"""fullpath.py third stage: scalar type inference, stab Continuous,
asm stack effect, generated resource accounting, Standalone table
synthesis, raw_pt TH007. Reference-model scope; acceptance headline
unchanged. Exit 0 iff all pass; unintegrated printed FAIL."""
import io, math, os, sys
from fractions import Fraction
_BASE = os.environ.get('TS_VT_DIR', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _BASE); os.chdir(_BASE)
from fullpath import compile_source, UNINTEGRATED
from stage2_cases import RECT, run_outline
from vtlib import op
from tsc import PCS

PASS = FAIL = 0
def case(name, ok, detail=''):
    global PASS, FAIL
    if ok: PASS += 1; print(f'PASS {name} {detail}')
    else: FAIL += 1; print(f'FAIL {name} {detail}')

def expect(name, src, codes, contours=None):
    r = compile_source(src, contours)
    case(name, r.codes == codes, f'got={r.codes} want={codes}')
    return r

ALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid();')
GLYPH = f'glyph("A") {{ {ALIGN} }}'

# ---- type inference ----
expect('type-infer-arith-ok',
       f'prep {{ var a: funits = 10.funits; var b: funits = a + 5.funits; }} {GLYPH}', [])
expect('type-infer-arith-mismatch',
       f'prep {{ var b: funits = 10.funits + 5.px; }} {GLYPH}', ['TH104'])
expect('type-infer-unit-times-int',
       f'prep {{ var b: px = 2 * 3.px; }} {GLYPH}', [])
expect('type-infer-assign-mismatch',
       f'prep {{ var b: int = 0; b = 1.px; }} {GLYPH}', ['TH104'])
expect('type-infer-compound-ok',
       f'prep {{ var b: int = 0; b += 3; }} {GLYPH}', [])
expect('type-infer-return-mismatch',
       f'fpgm {{ fn f(p: int) -> px {{ return p; }} }} {GLYPH}', ['TH017'])
expect('type-infer-arg-mismatch',
       'fpgm { fn f(p: px) -> int { return 1; } } '
       f'prep {{ var x: int = f(3); }} {GLYPH}', ['TH104'])
expect('type-infer-cond-nonbool',
       f'prep {{ var b: int = 0; if (b) {{ b = 1; }} }} {GLYPH}', ['TH107'])
expect('type-infer-cond-ok',
       f'prep {{ var b: int = 0; if (b < 3 && true) {{ b = 1; }} }} {GLYPH}', [])
expect('type-infer-unary-not-int',
       f'prep {{ var b: bool = !3; }} {GLYPH}', ['TH024'])
expect('type-infer-shift-unit',
       f'prep {{ var b: int = 1.px << 2; }} {GLYPH}', ['TH104'])
expect('type-infer-tape-elem',
       f'tape<px, 2> t; prep {{ t[0] = 3; }} {GLYPH}', ['TH104'])
expect('type-infer-cast-ok',
       f'prep {{ var b: px = cast<px>(3); }} {GLYPH}', [])
# K05: zero polymorphism is comparison/ConstExpr-only (3.4.2);
# unit + 0 is plain int arithmetic and therefore TH104.  This
# expectation previously codified the pass-through.
expect('type-infer-zero-poly-arith',
       f'prep {{ var b: funits = 10.funits + 0; }} {GLYPH}', ['TH104'])
expect('type-infer-cmp-unit-nonzero',
       f'prep {{ var a: funits = 1.funits; var b: bool = a == 3; }} {GLYPH}',
       ['TH038'])

# ---- raw_pt TH007 ----
expect('rawpt-no-permission',
       'glyph("A") { raw_pt(0).AlignToGrid(); '
       'HorizontalBar.Middle.AlignToGrid(); }', ['TH007'])
expect('rawpt-glyph-unsafe-ok',
       'unsafe(RawPoints) glyph("A") { raw_pt(0).AlignToGrid(); '
       'HorizontalBar.Middle.AlignToGrid(); }', [])
expect('rawpt-block-unsafe-ok',
       'glyph("A") { unsafe(RawPoints) { raw_pt(0).AlignToGrid(); } '
       'HorizontalBar.Middle.AlignToGrid(); }', [])
expect('rawpt-prep-th022', 'prep { raw_pt(0); }', ['TH022'])
expect('rawpt-fn-th022',
       f'fpgm {{ fn f(p: int) -> int {{ return raw_pt(0); }} }} {GLYPH}',
       ['TH022'])

# ---- asm stack effect ----
r = expect('asm-balanced-ok',
           'glyph("A") { unsafe(AllowStackGlitch) { '
           f'asm {{ PUSHB[0] 1; POP[]; }} }} {ALIGN} }}', [])
case('asm-effect-recorded', r.asm_effects == [(0, 1, True)],
     f'{r.asm_effects}')
expect('asm-leak-th115',
           'glyph("A") { unsafe(AllowStackGlitch) { '
           f'asm {{ PUSHB[0] 1; }} }} {ALIGN} }}', ['TH115'])
expect('asm-underflow-th115',
           'glyph("A") { unsafe(AllowStackGlitch) { '
           f'asm {{ POP[]; }} }} {ALIGN} }}', ['TH115'])
r = expect('asm-byte-unknown-no-diag',
           'glyph("A") { unsafe(AllowStackGlitch) { '
           f'asm {{ BYTE 0xB0, 1, 0x21; }} }} {ALIGN} }}', [])
# BYTE streams are now decoded (PUSHB[0] 1; POP): effect known.
case('asm-byte-decoded-known',
     r.asm_effects == [(0, 1, True)], f'{r.asm_effects}')
# peak: 257 pushes then CLEAR (unknown net, peak counted -> TH102)
pushes = ' '.join('PUSHB[0] 1;' for _ in range(257))
expect('asm-peak-th102',
       'glyph("A") { unsafe(AllowStackGlitch) { asm { ' + pushes +
       f' CLEAR[]; }} }} {ALIGN} }}', ['TH102'])

# ---- stab Continuous ----
def field(n, gid=1, P=4, d=32):
    x = ((n ^ (gid * 32749)) & 0x7fffffff) % 2147483646 + 1
    def adv(x):
        y = 16807 * (x % 127773) - 2836 * (x // 127773)
        return y + 2147483647 if y < 0 else y
    x = adv(x); out = []
    for _i in range(P):
        ds = []
        for _ax in range(2):
            x = adv(x)
            mag = (x - 1) % (abs(d) + 1)
            ds.append((1 if x % 2 == 0 else -1) * mag)
        out.append(tuple(ds))
    return out

def lerp(a, b, rr, k):
    v = Fraction((k - rr) * a + rr * b, k)
    return int(math.floor(abs(v) + Fraction(1, 2))) * (1 if v >= 0 else -1)

SRC_CONT = ('unsafe(AllowCorruptor) glyph("A") { ' + ALIGN +
            ' stab { interval = 2.frames; stepping = Continuous; '
            'displacement { default = 0.5.px; } } }')
r = expect('stab-continuous-gen', SRC_CONT, [])
case('stab-continuous-trace', r.phase_trace.get('A') == [2, 2, 6, 7],
     f'{r.phase_trace}')
base = [(64, 0), (448, 0), (448, 704), (64, 704)]
for t in (0, 1, 2, 3, -1, 5):
    k = 2; s = t // k; rr = t - s * k
    f0, f1 = field(s), field(s + 1)
    exp = [(base[i][0] + lerp(f0[i][0], f1[i][0], rr, k),
            base[i][1] + lerp(f0[i][1], f1[i][1], rr, k))
           for i in range(4)]
    prep = PCS(0) + PCS(t) + op('WS')
    pts = run_outline(RECT, r.bytecode['A'], ppem=16, prep=prep,
                      fpgm=r.fpgm_bytecode)
    case(f'stab-continuous-ft-t{t}', all(pts[b] == exp for b in pts),
         f'exp={exp} got={pts}')
r = expect('stab-continuous-rsp',
           SRC_CONT.replace('stepping = Continuous;',
                            'stepping = Continuous; '
                            'select = RandomSinglePoint;'), [])
prep = PCS(0) + PCS(1) + op('WS')
pts = run_outline(RECT, r.bytecode['A'], ppem=16, prep=prep,
                  fpgm=r.fpgm_bytecode)
case('stab-continuous-rsp-ft',
     all(pts[b] == [(64, 0), (448, 0), (433, 717), (78, 712)]
         for b in pts), f'{pts}')
expect('stab-continuous-k1-discrete-equiv',
       SRC_CONT.replace('interval = 2.frames', 'interval = 1.frames'), [])

# ---- generated resource accounting + table synthesis ----
r = expect('tables-gen',
           'tokens { val W = 120.funits; } '
           'metrics("A") { advance = 1000.funits; } '
           'kerning { pair("A","A") => -50.funits; } ' + GLYPH, [])
case('resource-generated',
     r.resource.get('cvt_count') == 1
     # no helper is referenced: none is emitted or accounted
     and r.resource.get('helper_slots') == 0
     and r.resource.get('generated_storage')
     == r.resource.get('storage') == 1
     and r.resource.get('storage_match') is True
     and r.resource.get('fpgm_len') == 0
     and r.resource.get('glyph_lens', {}).get('A', 0) > 0,
     f"{r.resource}")
case('tables-present',
     all(t in r.tables for t in
         ('glyf', 'hmtx', 'cmap', 'GPOS', 'cvt ', 'maxp'))
     and 'fpgm' not in r.tables
     and len(r.font_bytes) > 0, f'{sorted(r.tables)}')
from fontTools.ttLib import TTFont
f = TTFont(io.BytesIO(r.font_bytes))
case('tables-fonttools',
     f.getGlyphOrder() == ['.notdef', 'A']
     and f['hmtx']['A'][0] == 1000
     and list(f['cvt '].values) == [120]
     and f['maxp'].maxStorage == r.resource['generated_storage']
     and len(f['glyf']['A'].program.getBytecode())
     == len(r.bytecode['A']),
     f"order={f.getGlyphOrder()} hmtx={f['hmtx']['A']}")
# synthesized font executes on FreeType (glyph A = gid 1)
import vtlib
with vtlib.temp_ttf('t_fullpath3-') as path:
    with open(path, 'wb') as fh:
        fh.write(r.font_bytes)
    got = {}
    for b in ('ftrun', 'ftrun2121'):
        vtlib.FTRUN = './' + b
        res, _ = vtlib.run(path, ppem=16, interp=35,
                           flags=0x8000 | 0x8 | 0x80, gids=[1])
        got[b] = res[0]['pts'] if res and isinstance(res[0], dict) else res
case('tables-freetype',
     all(got[b] == [(64, 0), (448, 0), (448, 704), (64, 704)]
         for b in got), f'{got}')

print(f'{PASS}/{PASS+FAIL} PASS (reference-model scope; '
      'acceptance headline unchanged)')
for u in UNINTEGRATED:
    print(f'FAIL unintegrated: {u}')
sys.exit(0 if FAIL == 0 else 1)
