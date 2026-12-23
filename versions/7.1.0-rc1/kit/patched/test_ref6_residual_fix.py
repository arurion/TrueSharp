#!/usr/bin/env python3
"""ref6 residual fix: C10 Modify dynamic Shift + E14 residuals.

C10: Modify generation connects dynamic Shift displacement
expressions (direct and alias byte-identical, conditional forms
keep their condition, interpolation references shift before IP).
E14: (1) sibling-block tape .length visibility TH010,
(2) unannotated global var dynamic operand internal type error
TH104 in design contexts, (3) Tokens.const-length tape .length
in design contexts.

Single entry compile_source + Modify entry modify_source +
FreeType both builds for the dynamic-shift font.
Reference-model scope; NOT added to the acceptance 31.
Exit 0 iff all pass.  No GA/freeze claim.
"""
import os, sys, tempfile
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fullpath import compile_source

fails = []
total = 0

def case(name, ok, detail=''):
    global total
    total += 1
    print(('PASS' if ok else 'FAIL'), name, detail)
    if not ok:
        fails.append(name)

def expect(name, src, want):
    r = compile_source(src)
    got = r.codes[:1] if want else r.codes
    case(name, got == want, f'got={r.codes} want={want}')
    return r

AL = ('VerticalPair.Leftmost.AlignToGrid(); '
      'HorizontalBar.Middle.AlignToGrid(); ')
GA = 'glyph("A") { ' + AL + ' }'

# ===== C10 single entry: dynamic shift predicate + generation =====
G = lambda body: f'unsafe(RawPoints) glyph("A") {{ {body} }}'
IB = 'raw_pt(2).InterpolateBetween(raw_pt(0), raw_pt(1));'
r = expect('single-dyn-shift-ref-counts',
           G('raw_pt(0).ShiftY(cast<px>(ppem)); '
             'raw_pt(1).ShiftY(cast<px>(ppem)); '
             'raw_pt(3).ShiftX(1.px); ' + IB), [])
case('single-dyn-shift-shpix-before-ip',
     0x38 in r.bytecode['A'] and 0x39 in r.bytecode['A']
     and r.bytecode['A'].index(0x38) < r.bytecode['A'].index(0x39))
expect('single-dyn-shift-cond-not-counted',
       G('if (ppem > 12) { raw_pt(0).ShiftY(cast<px>(ppem)); '
         'raw_pt(1).ShiftY(cast<px>(ppem)); } '
         'raw_pt(3).AlignToGrid(); ' + IB), ['TH055'])
expect('single-dyn-shift-target-th062',
       G('Baseline.AlignToGrid(); raw_pt(3).ShiftX(1.px); '
         'raw_pt(2).ShiftY(cast<px>(ppem)); ' + IB), ['TH062'])

# ===== E14-1 sibling tape .length visibility =====
expect('e14-sibling-tape-length-th010',
       'glyph("A") { ' + AL +
       'compute { tape<int, 4> t; } '
       'compute { tape<int, t.length> u; } }', ['TH010'])
expect('e14-sibling-tape-length-expr-th010',
       'glyph("A") { ' + AL +
       'compute { tape<int, 4> t; } '
       'compute { tape<int, t.length + 3> u; } }', ['TH010'])
expect('e14-same-block-tape-length-ok',
       'glyph("A") { ' + AL +
       'compute { tape<int, 4> t; tape<int, t.length> u; } }', [])
expect('e14-sibling-redecl-uses-inner-length',
       'glyph("A") { ' + AL +
       'compute { tape<int, 4> t; } '
       'compute { tape<int, 7> t; tape<int, t.length> u; '
       'var x = u.length; } }', [])
expect('e14-after-block-tape-length-th010',
       'glyph("A") { ' + AL +
       'compute { tape<int, 4> t; } var x = t.length; }',
       ['TH010'])
expect('e14-glyph-tape-in-metrics-th010',
       'glyph("A") { ' + AL + 'compute { tape<int, 4> t; } } '
       'metrics("A") { advance = cast<funits>(t.length); }',
       ['TH010'])
expect('e14-prep-tape-in-metrics-ok',
       'prep { tape<int, 4> t; } ' + GA +
       ' metrics("A") { advance = 2000.funits + '
       'cast<funits>(t.length); }', [])
expect('e14-self-tape-length-th010',
       'glyph("A") { ' + AL +
       'compute { tape<int, t.length> t; } }', ['TH010'])  # compiler103
expect('e14-forward-tape-length-th010',
       'glyph("A") { ' + AL +
       'compute { tape<int, u.length> t; tape<int, 4> u; } }',
       ['TH010'])  # compiler103

# ===== E14-2 unannotated global var internal type error =====
for name, decl in [
        ('literal', 'var q = 1.funits;'),
        ('chain', 'var a = 1.funits; var q = a;'),
        ('cast', 'var q = cast<funits>(1.px);'),
        ('val', 'val q = 1.funits;')]:
    expect(f'e14-unannot-{name}-th104',
           f'prep {{ {decl} }} ' + GA +
           ' metrics("A") { advance = q + 1.px; }', ['TH104'])
expect('e14-unannot-tokenconst-th104',
       'tokens { const C = 1.funits; } '
       'prep { var q = Tokens.C; } ' + GA +
       ' metrics("A") { advance = q + 1.px; }', ['TH104'])
expect('e14-unannot-fnret-th104',
       'fpgm { fn f() -> funits { return 1.funits; } } '
       'prep { var q = f(); } ' + GA +
       ' metrics("A") { advance = q + 1.px; }', ['TH104'])
expect('e14-unannot-dynamic-ok-th044',
       'prep { var q = 1.funits; } ' + GA +
       ' metrics("A") { advance = q; }', ['TH044'])
expect('e14-unannot-compare-th023',
       'prep { var q = 1.funits; } ' + GA +
       ' metrics("A") { advance = '
       'cast<funits>(q == 1.px); }', ['TH023'])

# ===== E14-3 Tokens.const-length tape .length in design =====
r = expect('e14-constlen-metrics',
           'tokens { const N = 4; } '
           'prep { tape<int, Tokens.N> t; } ' + GA +
           ' metrics("A") { advance = 2000.funits + '
           'cast<funits>(t.length); }', [])
case('e14-constlen-metrics-value',
     r.metrics['A']['advance'] == 2004, str(r.metrics['A']))
expect('e14-constlen-kerning',
       'tokens { const N = 4; } '
       'prep { tape<int, Tokens.N> t; } ' + GA +
       ' kerning { pair("A", "A") => cast<funits>(t.length); }',
       [])
expect('e14-constlen-tape-of-tape',
       'tokens { const N = 4; } '
       'prep { tape<int, Tokens.N> t; tape<int, t.length> u; } '
       + GA, [])

# ===== C10 Modify entry =====
sys.path.insert(0, str(Path(__file__).parent.parent.parent
                       / 'modify'))
import modify_proto as mp
import source as srcmod
import vtlib
from fontTools.ttLib import TTFont
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
HBASE = ('VerticalPair.Leftmost.AlignToGrid(); '
         'Baseline.AlignToGrid(); ')

def modify_file(td, name, src):
    out = Path(td) / f'{name}.ttf'
    srcmod.modify_source(DEJAVU, out, mp.ModifyConfig(), src)
    return out

def glyph_instr(path, name='H'):
    g = TTFont(path)['glyf'][name]
    prog = getattr(g, 'program', None)
    return bytes(prog.getBytecode()) if prog else b''

def modify_code(src):
    try:
        with tempfile.TemporaryDirectory() as td:
            glyph_instr(modify_file(td, 'o', src))
        return 'ok'
    except Exception as e:
        return getattr(e, 'code', type(e).__name__)

with tempfile.TemporaryDirectory() as td:
    direct = modify_file(
        td, 'direct',
        f'glyph("H") {{ {HBASE} VerticalPair.Leftmost.Outer.'
        'ShiftX(cast<px>(ppem)); }')
    alias = modify_file(
        td, 'alias',
        f'glyph("H") {{ {HBASE} '
        'val e = VerticalPair.Leftmost.Outer; '
        'e.ShiftX(cast<px>(ppem)); }')
    di, ai = glyph_instr(direct), glyph_instr(alias)
    case('modify-dyn-direct-alias-identical',
         di == ai and len(di) > 0)
    case('modify-dyn-shpix-mppem',
         0x38 in di and 0x4B in di)  # SHPIX + MPPEM
    # FreeType both builds execute the dynamic shift font
    for binary in ('ftrun', 'ftrun2121'):
        vtlib.FTRUN = str(Path(__file__).parent / binary)
        res, _ = vtlib.run(str(direct), ppem=32, interp=35,
                           flags=vtlib.NOAUTO | 0x80, gids=(43,))
        case(f'modify-dyn-{binary}-err0', res[0]['err'] == 0,
             str(res[0]['err']))
    # dynamic displacement equal to const at ppem 32:
    # cast<px>(ppem / 32) == 1.px there; coordinates must match
    dyn1 = modify_file(
        td, 'dyn1',
        f'glyph("H") {{ {HBASE} VerticalPair.Leftmost.Outer.'
        'ShiftX(cast<px>(ppem / 32)); }')
    const1 = modify_file(
        td, 'const1',
        f'glyph("H") {{ {HBASE} VerticalPair.Leftmost.Outer.'
        'ShiftX(1.px); }')
    vtlib.FTRUN = str(Path(__file__).parent / 'ftrun')
    rd, _ = vtlib.run(str(dyn1), ppem=32, interp=35,
                      flags=vtlib.NOAUTO | 0x80, gids=(43,))
    rc, _ = vtlib.run(str(const1), ppem=32, interp=35,
                      flags=vtlib.NOAUTO | 0x80, gids=(43,))
    case('modify-dyn-eq-const-coords', rd == rc,
         f"{rd[0]['err']}/{rc[0]['err']}")
    # conditional dynamic shift keeps its condition
    cond = modify_file(
        td, 'cond',
        f'glyph("H") {{ {HBASE} if (ppem > 12) {{ '
        'VerticalPair.Leftmost.Outer.ShiftX(cast<px>(ppem)); } }')
    ci = glyph_instr(cond)
    case('modify-dyn-cond-if-shpix', 0x58 in ci and 0x38 in ci)
    # interpolation reference dynamic shift: SHPIX before IP
    ib = modify_file(
        td, 'ib',
        'unsafe(RawPoints) glyph("H") { ' + HBASE +
        'raw_pt(0).ShiftY(cast<px>(ppem / 32)); '
        'raw_pt(1).ShiftY(1.px); '
        'raw_pt(3).InterpolateBetween(raw_pt(0), raw_pt(1)); }')
    ii = glyph_instr(ib)
    case('modify-dyn-ib-ref-shpix-before-ip',
         0x38 in ii and 0x39 in ii
         and ii.index(0x38) < ii.index(0x39))

case('modify-dyn-var-ok', modify_code(
    f'glyph("H") {{ {HBASE} var d: px = cast<px>(ppem); '
    'VerticalPair.Leftmost.Outer.ShiftX(d + 1.px); }') == 'ok')
case('modify-dyn-baseline-ok', modify_code(
    'glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
    'Baseline.ShiftY(cast<px>(ppem)); }') == 'ok')
case('modify-dyn-rawpt-ok', modify_code(
    'unsafe(RawPoints) glyph("H") { ' + HBASE +
    'raw_pt(3).ShiftX(cast<px>(ppem)); }') == 'ok')
case('modify-dyn-compute-ok', modify_code(
    f'glyph("H") {{ {HBASE} compute {{ '
    'VerticalPair.Leftmost.Outer.ShiftX(cast<px>(ppem)); } }')
    == 'ok')
case('modify-dyn-ib-cond-ref-th055', modify_code(
    'unsafe(RawPoints) glyph("H") { '
    'if (true) { raw_pt(0).ShiftY(cast<px>(ppem)); '
    'raw_pt(1).ShiftY(1.px); } raw_pt(3).AlignToGrid(); '
    'raw_pt(2).InterpolateBetween(raw_pt(0), raw_pt(1)); }')
    == 'TH055')
case('modify-dyn-fncall-ok', modify_code(
    'fpgm { fn d() -> px { return cast<px>(ppem); } } '
    f'glyph("H") {{ {HBASE} '
    'VerticalPair.Leftmost.Outer.ShiftX(d()); }') == 'ok')

case('modify-dyn-direct-asm-ok', modify_code(
    'unsafe(AllowStackGlitch) glyph("H") { ' + HBASE +
    'asm { PUSHB[0] 64; POP[]; } '
    'VerticalPair.Leftmost.Outer.ShiftX(cast<px>(ppem)); }')
    == 'ok')

print(f'\n{total - len(fails)}/{total} PASS'
      ' (reference-model scope; acceptance 31 unchanged,'
      ' not counted)')
if fails:
    print('FAILURES:', fails)
sys.exit(1 if fails else 0)
