#!/usr/bin/env python3
"""fullpath geometric handle typing: PointRef/EdgeRef/StemPair
static type, intrinsic axis, origin metadata, alias / annotation /
upcast preservation (spec draft 3.2, 3.6, 3.6.1).
Reference-model scope; acceptance headline unchanged.
Exit 0 iff all pass; unintegrated printed FAIL."""
import os, sys
_BASE = os.environ.get('TS_VT_DIR', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _BASE); os.chdir(_BASE)
from fullpath import compile_source, UNINTEGRATED

PASS = FAIL = 0
def case(name, ok, detail=''):
    global PASS, FAIL
    if ok: PASS += 1; print(f'PASS {name} {detail}')
    else: FAIL += 1; print(f'FAIL {name} {detail}')

def expect(name, src, codes):
    r = compile_source(src)
    case(name, r.codes == codes, f'got={r.codes} want={codes}')
    return r

TOK = 'tokens { val W = 800.funits; } '
H = 'HorizontalBar.Middle.AlignToGrid();'
V = 'VerticalPair.Leftmost.AlignToGrid();'
def G(body):
    return f'{TOK}glyph("A") {{ {body} }}'

# ---- alias / annotation / upcast: metadata preserved ----
r = expect('alias-edge-ok', G(f'val e = VerticalPair.Leftmost.Outer; '
                              f'e.AlignToGrid(); {H}'), [])
case('alias-edge-meta', r.geo_handles['A']['e'] == {
    'static': 'EdgeRef', 'concrete': 'EdgeRef', 'axis': 'X',
    'origin': 'VerticalPair.Leftmost', 'kind': 'edge'},
    f"{r.geo_handles}")
r = expect('alias-of-alias-ok', G(f'val p = VerticalPair.Leftmost; '
                                  f'val q = p; q.Outer.AlignToGrid(); {H}'),
           [])
case('alias-of-alias-trace', r.phase_trace.get('A') == [2, 2, 6],
     f'{r.phase_trace}')
case('alias-of-alias-meta',
     r.geo_handles['A']['q']['origin'] == 'VerticalPair.Leftmost'
     and r.geo_handles['A']['q']['axis'] == 'X')
r = expect('alias-shift-axis-preserved',
           G(f'val e = VerticalPair.Leftmost.Outer; val f = e; '
             f'f.Shift(1.px); {H}'), [])
case('alias-shift-trace', r.phase_trace.get('A') == [2, 3, 6],
     f'{r.phase_trace}')
# generation identical: alias vs direct chain
direct = compile_source(G(f'VerticalPair.Leftmost.Outer.Shift(1.px); {H}'))
case('alias-gen-identical',
     r.bytecode.get('A') == direct.bytecode.get('A'))
r = expect('annotate-edge-ok',
           G(f'val e: EdgeRef = VerticalPair.Leftmost.Outer; '
             f'e.AlignToGrid(); {H}'), [])
r = expect('upcast-selector-meta',
           G(f'val s: Selector = VerticalPair.Leftmost.Outer; {V} {H}'), [])
case('upcast-meta-preserved', r.geo_handles['A']['s'] == {
    'static': 'Selector', 'concrete': 'EdgeRef', 'axis': 'X',
    'origin': 'VerticalPair.Leftmost', 'kind': 'edge'},
    f"{r.geo_handles}")
expect('upcast-selector-method-th014',
       G(f'val s: Selector = VerticalPair.Leftmost.Outer; '
         f's.AlignToGrid(); {H}'), ['TH014'])
expect('upcast-selector-member-th014',
       G(f'val s: Selector = VerticalPair.Leftmost; '
         f'val e: EdgeRef = s.Outer; {H}'), ['TH014'])
r = expect('upcast-stempair-outer-ok',
           G(f'val p: StemPair = VerticalPair.Leftmost; '
             f'p.Outer.AlignToGrid(); {H}'), [])
case('upcast-stempair-meta',
     r.geo_handles['A']['p']['concrete'] == 'VerticalStemPair'
     and r.geo_handles['A']['p']['axis'] == 'X')
expect('upcast-stempair-left-th014',
       G(f'val p: StemPair = VerticalPair.Leftmost; '
         f'p.Left.AlignToGrid(); {H}'), ['TH014'])
expect('upcast-stempair-width-th014',
       G(f'val p: StemPair = VerticalPair.Leftmost; '
         f'p.Width.ConstrainTo(Tokens.W); {H}'), ['TH014'])
expect('downcast-th104',
       G(f'val p: StemPair = VerticalPair.Leftmost; '
         f'val q: VerticalStemPair = p; q.AlignToGrid(); {H}'),
       ['TH104'])
expect('alias-of-upcast-stays-selector',
       G(f'val s: Selector = VerticalPair.Leftmost.Outer; '
         f'val t = s; t.AlignToGrid(); {H}'), ['TH014'])

# ---- concrete type / axis rules ----
expect('vertical-height-th014',
       G('VerticalPair.Leftmost.Height.ConstrainTo(Tokens.W);'),
       ['TH014'])
expect('horizontal-width-th014',
       G(f'HorizontalBar.Middle.Width.ConstrainTo(Tokens.W); {V}'),
       ['TH014'])
expect('vertical-top-th014',
       G(f'VerticalPair.Leftmost.Top.AlignToGrid(); {H}'), ['TH014'])
expect('horizontal-left-th014',
       G(f'HorizontalBar.Middle.Left.AlignToGrid(); {V}'), ['TH014'])
r = expect('horizontal-height-ok',
           G(f'HorizontalBar.Middle.Height.ConstrainTo(Tokens.W); {V}'),
           [])
expect('edge-constrain-th014',
       G(f'VerticalPair.Leftmost.Outer.ConstrainTo(Tokens.W); {H}'),
       ['TH014'])
expect('pair-shift-th014',
       G(f'VerticalPair.Leftmost.Shift(1.px); {H}'), ['TH014'])
expect('point-shift-th014',
       G(f'val p: PointRef = Contour[0].Extremes.Top; '
         f'p.Shift(1.px); {V} {H}'), ['TH014'])
r = expect('point-axis-meta',
           G(f'val p = Contour[0].Extremes.Top; p.ShiftY(1.px); {V}'),
           [])
case('point-axis-y', r.geo_handles['A']['p']['axis'] == 'Y'
     and r.geo_handles['A']['p']['static'] == 'PointRef')
expect('point-as-edge-th104',
       G(f'val e: EdgeRef = Contour[0].Extremes.Top; {V} {H}'),
       ['TH104'])
expect('edge-as-point-th104',
       G(f'val p: PointRef = VerticalPair.Leftmost.Outer; {H}'),
       ['TH104'])
expect('cross-pair-th104',
       G('val p: VerticalStemPair = HorizontalBar.Middle; '
         'p.AlignToGrid();'), ['TH104'])
r = expect('baseline-edge-y',
           G(f'val e = Baseline; e.AlignToGrid(); {V}'), [])
case('baseline-meta', r.geo_handles['A']['e']['axis'] == 'Y'
     and r.geo_handles['A']['e']['origin'] == 'Baseline')
r = expect('rawpt-no-axis',
           'unsafe(RawPoints) glyph("A") { val p = raw_pt(0); '
           f'p.AlignToGrid(); {H} }}', [])
case('rawpt-axis-none', r.geo_handles['A']['p']['axis'] is None
     and r.geo_handles['A']['p']['origin'] == 'raw_pt(0)')

# ---- storage / scalar contexts ----
expect('var-geo-th054',
       G(f'var e = VerticalPair.Leftmost.Outer; e.AlignToGrid(); {H}'),
       ['TH054'])
expect('var-geo-annotated-th054',
       G(f'var e: EdgeRef = VerticalPair.Leftmost.Outer; {H}'),
       ['TH054'])
expect('scalar-decl-geo-th104',
       G(f'val x: int = VerticalPair.Leftmost.Outer; {V} {H}'),
       ['TH104'])
expect('geo-decl-scalar-th104',
       G(f'val e: EdgeRef = 3; {V} {H}'), ['TH104'])
expect('geo-arith-th104',
       G(f'val e = VerticalPair.Leftmost.Outer; '
         f'var y: int = e + 1; {H}'), ['TH104'])
expect('geo-alias-reassign-th009',
       G(f'val e = VerticalPair.Leftmost.Outer; '
         f'e = VerticalPair.Leftmost.Inner; {H}'), ['TH009'])
expect('intermediate-width-th014',
       G(f'val w = VerticalPair.Leftmost.Width; {V} {H}'), ['TH014'])
expect('intermediate-pair-th014',
       G(f'val w = VerticalPair; {V} {H}'), ['TH014'])
expect('shift-arg-type-th104',
       G(f'VerticalPair.Leftmost.Outer.Shift(1); {H}'), ['TH104'])
expect('interp-edge-arg-th104',
       'unsafe(RawPoints) glyph("A") { '
       f'{V} {H} raw_pt(0).InterpolateBetween('
       'VerticalPair.Leftmost.Outer, raw_pt(1)); }', ['TH104'])
expect('interp-selector-arg-th104',
       'unsafe(RawPoints) glyph("A") { '
       f'{V} {H} val s: Selector = Contour[0].Extremes.Top; '
       'raw_pt(0).InterpolateBetween(s, raw_pt(1)); }', ['TH104'])

# ---- TokenRef propagation (not a Selector) ----
r = expect('tokenref-alias-chain',
           G(f'val t: TokenRef = Tokens.W; val u = t; '
             f'VerticalPair.Leftmost.Width.ConstrainTo(u); {H}'), [])
case('tokenref-gen', bool(r.bytecode.get('A')))
expect('tokenref-as-selector-th104',
       G(f'val s: Selector = Tokens.W; {V} {H}'), ['TH104'])
expect('tokenref-method-th014',
       G(f'val t: TokenRef = Tokens.W; t.AlignToGrid(); {V} {H}'),
       ['TH014'])

print(f'{PASS}/{PASS + FAIL} PASS (reference-model scope; '
      f'acceptance headline unchanged)')
for u in UNINTEGRATED:
    print(f'FAIL unintegrated: {u}')
sys.exit(0 if FAIL == 0 else 1)
