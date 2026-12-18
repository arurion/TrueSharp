#!/usr/bin/env python3
"""fullpath.py second integration: tokens/metrics/kerning/stab/asm,
ConstrainTo/InterpolateBetween/Touch generation, compute/fn body
generation, when first-match.  Reference-model scope; acceptance
headline unchanged.  Exit 0 iff all pass; unintegrated printed FAIL.
"""
import os, sys
_BASE = os.environ.get('TS_VT_DIR', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _BASE); os.chdir(_BASE)
from fullpath import compile_source, UNINTEGRATED
from stage2_cases import RECT, run_outline

PASS = FAIL = 0
def case(name, ok, detail=''):
    global PASS, FAIL
    if ok: PASS += 1; print(f'PASS {name} {detail}')
    else: FAIL += 1; print(f'FAIL {name} {detail}')

def expect(name, src, codes, contours=None):
    r = compile_source(src, contours)
    case(name, r.codes == codes, f'got={r.codes} want={codes}')
    return r

def ft(r, contours=RECT, ppem=16):
    return run_outline(contours, r.bytecode['A'], ppem=ppem,
                       prep=r.prep_bytecode, fpgm=r.fpgm_bytecode,
                       cvt=r.cvt or None)

ALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid();')

# tokens / metrics / kerning
r = expect('design-values',
           'tokens { val W = 120.funits; const K = 3; }'
           'metrics("A") { advance = 1000.funits; }'
           'kerning { pair("A","A") => -50.funits; }'
           f'glyph("A") {{ {ALIGN} }}', [])
case('design-result', r.cvt == [120] and r.kerning == [('A', 'A', -50)]
     and r.metrics['A'] == {'advance': 1000, 'lsb': 100, 'rsb': 100},
     f'cvt={r.cvt} metrics={r.metrics} kerning={r.kerning}')
expect('tokens-range', 'tokens { val W = 40000.funits; }', ['TH063'])
expect('tokens-dynamic', 'tokens { val W = x; }', ['TH010'])  # undefined ident: internal error outranks TH044 (3.4.3)
expect('tokens-type', 'tokens { val W = 1; }', ['TH104'])
expect('tokens-duplicate',
       'tokens { val W = 1.funits; val W = 2.funits; }', ['TH011'])
expect('tokens-block-duplicate', 'tokens {} tokens {}', ['TH050'])
expect('tokens-forward-ref',
       'tokens { val A = Tokens.B; val B = 1.funits; }', ['TH005'])
expect('metrics-not-found', 'metrics("Z") { advance = 1.funits; }', ['TH042'])
expect('metrics-duplicate-prop',
       f'metrics("A") {{ advance = 1.funits; advance = 2.funits; }}'
       f'glyph("A") {{ {ALIGN} }}', ['TH050'])
expect('kerning-duplicate',
       # glyph("A") declared so the duplicate pair is isolated:
       # without it the pair glyph is TH033 (spec 5.2.4), which
       # precedes the duplicate's TH050 in source order.
       'kerning { pair("A","A") => 1.funits; pair("A","A") => 2.funits; }'
       f'glyph("A") {{ {ALIGN} }}',
       ['TH050'])
r = expect('metrics-complement',
           f'metrics("A") {{ rsb = 200.funits; }} glyph("A") {{ {ALIGN} }}', [])
case('metrics-complement-values',
     r.metrics['A'] == {'advance': 1100, 'lsb': 100, 'rsb': 200},
     f'{r.metrics}')

# ConstrainTo / Touch / alias generation + FreeType
r = expect('constrain-gen',
           'tokens { val W = 800.funits; } glyph("A") { '
           'VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); '
           'HorizontalBar.Middle.AlignToGrid(); }', [])
pts = ft(r)
case('constrain-freetype',
     all(pts[b][1][0] - pts[b][0][0] == 384 for b in pts), f'{pts}')
expect('constrain-const-token',
       'tokens { const W = 800.funits; } glyph("A") { '
       'VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); '
       'HorizontalBar.Middle.AlignToGrid(); }', ['TH036'])
r = expect('constrain-token-alias',
           'tokens { val W = 800.funits; } glyph("A") { '
           'val t: TokenRef = Tokens.W; '
           'VerticalPair.Leftmost.Width.ConstrainTo(t); '
           'HorizontalBar.Middle.AlignToGrid(); }', [])
case('constrain-token-alias-gen', bool(r.bytecode.get('A')))
r = expect('touch-gen',
           'glyph("A") { VerticalPair.Leftmost.Outer.Touch(); '
           'HorizontalBar.Middle.AlignToGrid(); }', [])
pts = ft(r)
case('touch-freetype-no-round',
     all(pts[b][0][0] == 50 for b in pts), f'{pts}')
r = expect('alias-gen',
           'glyph("A") { val e = VerticalPair.Leftmost.Outer; '
           'e.AlignToGrid(); HorizontalBar.Middle.AlignToGrid(); }', [])
case('alias-trace', r.phase_trace.get('A') == [2, 2, 6],
     f'{r.phase_trace}')

# InterpolateBetween generation + TH055/TH064
CONT = [[(100, 0, 1), (900, 0, 1), (900, 1400, 1), (500, 1400, 1),
         (100, 1400, 1)]]
# References pt4/pt2 are X-constrained only here (VerticalPair
# edges); Baseline anchors Y without touching the target.  With
# HorizontalBar.Middle as well, the references would share both
# axes and the target would already be Y-constrained by the top
# edge SHP followers, which is TH068 (3.6.1(3)), not a valid IP.
r = expect('interp-gen',
           'unsafe(RawPoints) glyph("A") { '
           'VerticalPair.Leftmost.AlignToGrid(); '
           'Baseline.AlignToGrid(); '
           'raw_pt(3).InterpolateBetween(raw_pt(4), raw_pt(2)); }', [],
           contours={'A': CONT})
pts = ft(r, contours=CONT)
case('interp-freetype-midpoint',
     all(pts[b][3][0] == 256 for b in pts), f'{pts}')
expect('interp-cycle',
       f'unsafe(RawPoints) glyph("A") {{ {ALIGN} '
       'raw_pt(3).InterpolateBetween(raw_pt(3), raw_pt(2)); }',
       ['TH064'], contours={'A': CONT})
expect('interp-unconstrained',
       # disjoint reference axes (pt4 X only, pt2 Y only): the
       # common constrained axis set is empty, TH055 (3.6.1(3))
       'unsafe(RawPoints) glyph("A") { raw_pt(0).AlignToGrid(); '
       'raw_pt(4).ShiftX(1.px); raw_pt(2).ShiftY(1.px); '
       'raw_pt(3).InterpolateBetween(raw_pt(4), raw_pt(2)); }',
       ['TH055'], contours={'A': CONT})

# when first-match: overlapping arms, zero consumes, TH235, TH203
r = expect('when-first-match',
           f'glyph("A") {{ {ALIGN} when (ppem) {{ '
           'in 8..20 => VerticalPair.Leftmost.Inner.ShiftX(0.5.px), '
           'in 16..30 => VerticalPair.Leftmost.Inner.ShiftX(1.px), } }',
           ['TH206'])
base = ft(compile_source(f'glyph("A") {{ {ALIGN} }}'), ppem=18)
got = ft(r, ppem=18)
case('when-first-match-ft18',
     all(got[b][1][0] - base[b][1][0] == 32 for b in got),
     f'base={base} got={got}')
base25 = ft(compile_source(f'glyph("A") {{ {ALIGN} }}'), ppem=25)
got25 = ft(r, ppem=25)
case('when-first-match-ft25',
     all(got25[b][1][0] - base25[b][1][0] == 64 for b in got25),
     f'base={base25} got={got25}')
expect('when-empty-range',
       f'glyph("A") {{ {ALIGN} when (ppem) {{ '
       'in 20..10 => VerticalPair.Leftmost.Inner.ShiftX(0.5.px), } }',
       ['TH235'])
r = expect('when-cross-block-th203',
           f'glyph("A") {{ {ALIGN} '
           'when (ppem) { in 10..20 => '
           'VerticalPair.Leftmost.Inner.ShiftX(0.5.px), } '
           'when (ppem) { in 15..25 => '
           'VerticalPair.Leftmost.Inner.ShiftX(0.5.px), } }',
           ['TH203'])
case('when-th203-still-generates', r.ok and bool(r.bytecode.get('A')))

# compute / fn body generation
r = expect('compute-fn-gen',
           'fpgm { fn dbl(p: int) -> int { return p + p; } } '
           'glyph("A") { compute { var x: int = dbl(21); } '
           f'{ALIGN} }}', [])
case('compute-fn-bytecode',
     bool(r.fpgm_bytecode) and r.phase_trace.get('A') == [2, 2, 3, 6],
     f'fpgm={len(r.fpgm_bytecode)} trace={r.phase_trace}')
pts = ft(r)
case('compute-fn-freetype', all(pts[b][0][0] == 64 for b in pts), f'{pts}')
r = expect('compute-loop-tape',
           'tape<int, 4> t; prep { var g: int = 0; } '
           'glyph("A") { compute { var s: int = 0; '
           'for (var i: int = 0; i < 4; i += 1) { t[i] = i; s += t[i]; } } '
           f'{ALIGN} }}', [])
case('compute-loop-gen', bool(r.bytecode.get('A')) and bool(r.prep_bytecode))
pts = ft(r)
case('compute-loop-freetype', all(pts[b][0][0] == 64 for b in pts), f'{pts}')

# asm
r = expect('asm-gen',
           'glyph("A") { unsafe(AllowStackGlitch) { '
           'asm { PUSHB[0] 1; POP[]; } } '
           f'{ALIGN} }}', [])
pts = ft(r)
case('asm-freetype', all(pts[b][0][0] == 64 for b in pts), f'{pts}')
expect('asm-no-permission',
       f'glyph("A") {{ asm {{ PUSHB[0] 1; POP[]; }} {ALIGN} }}', ['TH048'])
expect('asm-unknown-mnemonic',
       'glyph("A") { unsafe(AllowStackGlitch) { asm { NOSUCH[]; } } '
       f'{ALIGN} }}', ['TH001'])

# stab
r = expect('stab-discrete-gen',
           'unsafe(AllowCorruptor) glyph("A") { '
           f'{ALIGN} stab {{ interval = 2.frames; '
           'displacement { default = 0.5.px; } } }', [])
case('stab-trace', r.phase_trace.get('A') == [2, 2, 6, 7],
     f'{r.phase_trace} stab={r.stab}')
pts = ft(r)
# Schrage model at t=0, gid=1: dx=[-29,1,21,31], dy=[25,10,16,11]
# from aligned base [(64,0),(448,0),(448,704),(64,704)]
exp = [(35, 25), (449, 10), (469, 720), (95, 715)]
case('stab-freetype-model', all(pts[b] == exp for b in pts), f'{pts}')
expect('stab-no-permission',
       f'glyph("A") {{ {ALIGN} stab {{ interval = 2.frames; }} }}', ['TH047'])
expect('stab-missing-interval',
       'unsafe(AllowCorruptor) glyph("A") { '
       f'{ALIGN} stab {{ select = All; }} }}', ['TH053'])
expect('stab-bad-interval',
       'unsafe(AllowCorruptor) glyph("A") { '
       f'{ALIGN} stab {{ interval = 0.frames; }} }}', ['TH052'])
expect('stab-duplicate-prop',
       'unsafe(AllowCorruptor) glyph("A") { '
       f'{ALIGN} stab {{ interval = 2.frames; interval = 3.frames; }} }}',
       ['TH050'])
expect('stab-in-compute',
       'unsafe(AllowCorruptor) glyph("A") { '
       f'{ALIGN} compute {{ stab {{ interval = 2.frames; }} }} }}',
       ['TH046'])

print(f'{PASS}/{PASS+FAIL} PASS (reference-model scope; '
      'acceptance headline unchanged)')
for u in UNINTEGRATED:
    print(f'FAIL unintegrated: {u}')
sys.exit(0 if FAIL == 0 else 1)
