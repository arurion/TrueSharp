#!/usr/bin/env python3
"""K05 full type-checking: inventory-confirmed pass-through fixes.

(1) expression-statement fn-call argument types, (2) for-condition
TH107 + header inner expressions, (3) zero polymorphism limited to
comparison / ConstExpr expected type (combine/_compound_ok/
_const_eval; x /= 0 is TH106), (4) unannotated void initializer
TH104, (5) AlignToGrid/Touch argument count TH016 + inner
expressions, (6) when-arm non-displacement literal/Tokens TH014,
(7) TokenRef alias as Shift argument TH104, (8) geometric alias
index TH066, (C) scoped type environment (sibling blocks, distinct
fn params, distinct glyph locals).

K05-2 additions (section D): tape element type / length and
geometric-alias / TokenRef env are scoped by declaration
position and lexical scope end (sibling compute tapes, distinct
glyphs); a global tape still resolves in fn/glyph bodies
regardless of textual order.  Reference-model scope; no GA
claim.  UNINTEGRATED lines below are a scope record printed as
FAIL, not a per-program diagnostic (see fullpath docstring).
K05-3 additions (section H): prep/top root globals resolve through
a dedicated global table, not the flat var_types fallback, and an
assignment target is a variable use (undeclared -> TH010; only stab
property names are exempt).
K05-4 additions (section I): Shift argument variable types resolve
through a scoped-type pre-pass (geometry stage runs before type
stage, so a local scalar ShiftX(x) passed for any x type);
geometric method arity is TH016 and a non-TokenRef ConstrainTo
argument is TH104 (not the geometry Checker's TH004/TH005/TH014);
the flat var_types/geo_env_all/tape_types tables are deleted.
Exit 0 iff all cases pass; unintegrated printed as FAIL lines.
"""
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
V = 'VerticalPair.Leftmost.AlignToGrid();'
H = 'HorizontalBar.Middle.AlignToGrid();'
def G(body):
    return f'{TOK}glyph("A") {{ {body} }}'

# ---- (1) expression-statement fn call arguments ----
expect('k05-1-exprstmt-arg-mismatch',
       'fpgm { fn f(p: int) { } } prep { f(1.px); }', ['TH104'])
expect('k05-1-exprstmt-arg-void',
       'fpgm { fn g() { } fn f(p: int) { } } prep { f(g()); }',
       ['TH104'])
expect('k05-1-exprstmt-arg-inner',
       'fpgm { fn f(p: int) { } } prep { f(1.px + 1); }', ['TH104'])
expect('k05-1-exprstmt-arg-zero-not-poly',
       'fpgm { fn f(p: funits) { } } prep { f(0); }', ['TH104'])
expect('k05-1-exprstmt-arg-ok',
       'fpgm { fn f(p: int) { } } prep { f(1); }', [])
expect('k05-1-exprstmt-in-compute',
       'fpgm { fn f(p: int) { } } glyph("A") { compute { f(1.px); } '
       f'{V} {H} }}', ['TH104'])
expect('k05-1-exprstmt-geo-alias-arg',
       TOK + 'fpgm { fn f(p: int) { } } glyph("A") { '
       'val e = VerticalPair.Leftmost.Outer; compute { f(e); } '
       f'{H} }}', ['TH104'])

# ---- (2) for condition TH107 + header inner expressions ----
expect('k05-2-for-cond-int',
       'prep { for (var i: int = 0; i; i += 1) { } }', ['TH107'])
expect('k05-2-for-cond-void',
       'fpgm { fn g() { } } prep { for (var i: int = 0; g(); '
       'i += 1) { } }', ['TH107'])
expect('k05-2-for-cond-inner',
       'prep { for (var i: int = 0; 1.px + 1 == 2.px; i += 1) { } }',
       ['TH104'])
expect('k05-2-for-cond-ok',
       'prep { for (var i: int = 0; i < 3; i += 1) { } }', [])
expect('k05-2-for-cond-omitted-ok',
       'prep { for (var i: int = 0;; i += 1) { '
       'if (i > 3) { i = 9; } } }', [])
expect('k05-2-for-update-call-arg',
       'fpgm { fn f(p: int) { } } prep { '
       'for (var i: int = 0; i < 3; f(1.px)) { } }', ['TH104'])
expect('k05-2-for-init-assign-mismatch',
       'prep { var i: int = 0; for (i = 1.px; i < 3; i += 1) { } }',
       ['TH104'])
expect('k05-2-for-update-compound-zero-div',
       'prep { var i: int = 0; for (; i < 3; i /= 0) { } }',
       ['TH106'])

# ---- (3) zero polymorphism: comparison / ConstExpr only ----
expect('k05-3-unit-plus-zero',
       'prep { var a: funits = 100.funits + 0; }', ['TH104'])
expect('k05-3-zero-plus-unit',
       'prep { var a: funits = 0 + 100.funits; }', ['TH104'])
expect('k05-3-zero-minus-unit',
       'prep { var a: funits = 0 - 100.funits; }', ['TH104'])
expect('k05-3-bool-plus-zero',
       'prep { var a: bool = true + 0; }', ['TH104'])
expect('k05-3-unit-times-zero-ok',
       'prep { var a: funits = 100.funits * 0; }', [])
expect('k05-3-zero-times-unit-ok',
       'prep { var a: funits = 0 * 100.funits; }', [])
expect('k05-3-unit-div-zero',
       'prep { var a: funits = 100.funits / 0; }', ['TH106'])
expect('k05-3-unit-mod-zero',
       'prep { var a: funits = 100.funits % 0; }', ['TH106'])
expect('k05-3-cmp-zero-poly-ok',
       'prep { var a: funits = 100.funits; var b: bool = a == 0; }',
       [])
expect('k05-3-cmp-zero-bool',
       'prep { var a: bool = 0 == true; }', ['TH023'])
expect('k05-3-compound-plus-zero',
       'prep { var a: funits = 100.funits; a += 0; }', ['TH104'])
expect('k05-3-compound-times-zero-ok',
       'prep { var a: funits = 100.funits; a *= 0; }', [])
expect('k05-3-compound-div-zero',
       'prep { var a: int = 10; a /= 0; }', ['TH106'])
expect('k05-3-compound-mod-zero',
       'prep { var a: int = 10; a %= 0; }', ['TH106'])
expect('k05-3-compound-div-const-zero',
       'prep { var a: int = 10; a /= 1 - 1; }', ['TH106'])
expect('k05-3-tape-compound-div-zero',
       'tape<int, 2> t; prep { t[0] /= 0; }', ['TH106'])
expect('k05-3-consteval-unit-plus-zero',
       'tokens { const C = 100.funits + 0; }', ['TH104'])
expect('k05-3-constexpr-zero-expected-ok',
       G(f'{V} {H} when (ppem) {{ in 8..60 => '
         'VerticalPair.Leftmost.Inner.ShiftX(0); }'), [])
expect('k05-3-assign-zero-not-poly',
       'prep { var a: funits = 0; }', ['TH104'])

# ---- (4) unannotated void initializer ----
expect('k05-4-val-void-fn',
       'fpgm { fn g() { } } prep { val x = g(); }', ['TH104'])
expect('k05-4-var-void-fn',
       'fpgm { fn g() { } } prep { var x = g(); }', ['TH104'])
expect('k05-4-val-void-geo-method',
       G(f'val x = VerticalPair.Leftmost.Outer.AlignToGrid(); {H}'),
       ['TH104'])
expect('k05-4-val-void-shift',
       G(f'val x = VerticalPair.Leftmost.Outer.Shift(1.px); {H}'),
       ['TH104'])

# ---- (5) AlignToGrid/Touch argument count + inner ----
expect('k05-5-align-one-arg',
       G(f'VerticalPair.Leftmost.Outer.AlignToGrid(1); {H}'),
       ['TH016'])
expect('k05-5-align-alias-arg',
       G(f'val e = VerticalPair.Leftmost.Outer; e.AlignToGrid(1); {H}'),
       ['TH016'])
expect('k05-5-touch-one-arg',
       G(f'VerticalPair.Leftmost.Outer.Touch(1); {H}'), ['TH016'])
r = expect('k05-5-align-inner-recorded',
           G('VerticalPair.Leftmost.Outer.AlignToGrid(1.px + 1); '
             f'{H}'), ['TH016'])
case('k05-5-align-inner-th104-in-all',
     any(d.code == 'TH104' for d in r.all_diagnostics),
     f'all={[d.code for d in r.all_diagnostics]}')
expect('k05-5-align-no-arg-ok', G(f'{V} {H}'), [])

# ---- (6) when-arm non-displacement ----
for name, arm in [('literal', '1'), ('tokens', 'Tokens.W'),
                  ('tokens-bare', 'Tokens'), ('true', 'true'),
                  ('px-literal', '1.px'), ('paren', '(1)'),
                  ('ppem', 'ppem')]:
    expect(f'k05-6-when-{name}',
           G(f'{V} {H} when (ppem) {{ in 8..60 => {arm}; }}'),
           ['TH014'])
expect('k05-6-when-block-literal',
       G(f'{V} {H} when (ppem) {{ in 8..60 => {{ 1; }} }}'),
       ['TH014'])
expect('k05-6-when-second-arm-literal',
       G(f'{V} {H} when (ppem) {{ in 8..20 => '
         'VerticalPair.Leftmost.Inner.ShiftX(1.px); '
         'in 21..60 => 1; }'), ['TH014'])
expect('k05-6-when-shift-ok',
       G(f'{V} {H} when (ppem) {{ in 9..56 => '
         'VerticalPair.Leftmost.Inner.ShiftX(1.px); }'), [])

# ---- (7) TokenRef alias as Shift argument ----
expect('k05-7-shift-tokenref-alias',
       G('val t: TokenRef = Tokens.W; '
         f'VerticalPair.Leftmost.Outer.Shift(t); {H}'), ['TH104'])
expect('k05-7-shiftx-tokenref-alias-of-alias',
       G('val t: TokenRef = Tokens.W; val u: TokenRef = t; '
         f'VerticalPair.Leftmost.Outer.ShiftX(u); {H}'), ['TH104'])
expect('k05-7-shift-geo-alias',
       G('val e = VerticalPair.Leftmost.Outer; '
         f'VerticalPair.Leftmost.Inner.Shift(e); {H}'), ['TH104'])
expect('k05-7-shift-tokens-direct-ok',
       G(f'VerticalPair.Leftmost.Outer.Shift(Tokens.W); {H}'), [])
expect('k05-7-shift-unannotated-token-ok',
       G('val t = Tokens.W; '
         f'VerticalPair.Leftmost.Outer.Shift(t); {H}'), [])

# ---- (8) geometric alias index ----
expect('k05-8-alias-index',
       G(f'val e = VerticalPair.Leftmost.Outer; val y = e[0]; {H}'),
       ['TH066'])
expect('k05-8-pair-alias-index',
       G(f'val p = VerticalPair.Leftmost; val y = p[0]; {H}'),
       ['TH066'])
expect('k05-8-tokenref-index',
       G(f'val t: TokenRef = Tokens.W; val y = t[0]; {V} {H}'),
       ['TH066'])
expect('k05-8-alias-index-in-expr',
       G('val e = VerticalPair.Leftmost.Outer; '
         f'var y: int = e[0] + 1; {H}'), ['TH066'])

# ---- (C) scoped type environment ----
expect('k05-c-sibling-assign',
       'prep { { var x: px = 1.px; x = 1; } { var x: int = 1; } }',
       ['TH104'])
expect('k05-c-sibling-assign-ok',
       'prep { { var x: px = 1.px; x = 2.px; } { var x: int = 1; '
       'x = 2; } }', [])
expect('k05-c-two-fn-params',
       'fpgm { fn f(p: px) -> px { return p; } '
       'fn g(p: int) -> int { var q: px = p; return 1; } }',
       ['TH104'])
expect('k05-c-fn-param-decl',
       'fpgm { fn f(p: px) -> int { var q: int = p; return q; } }',
       ['TH104'])
expect('k05-c-two-glyph-locals',
       'glyph("A") { compute { var x: px = 1.px; x = 1; } '
       f'{V} {H} }} glyph("B") {{ compute {{ var x: int = 1; }} '
       f'{V} {H} }}', ['TH104'])
expect('k05-c-unannotated-chain',
       'prep { val a = 1.px; var b: int = a; }', ['TH104'])

# ---- (D) K05-2 scoped tape element/length + geo-alias env ----
expect('k05-d-tape-sibling-ok',
       f'glyph("A") {{ compute {{ tape<px,2> t; var x: px = t[0]; '
       f't[0] = 1.px; }} compute {{ tape<int,2> t; var y: int = t[0]; '
       f't[0] = 1; }} {V} {H} }}', [])
expect('k05-d-tape-sibling-bad-first',
       f'glyph("A") {{ compute {{ tape<px,2> t; t[0] = 1; }} '
       f'compute {{ tape<int,2> t; }} {V} {H} }}', ['TH104'])
expect('k05-d-tape-sibling-bad-second',
       f'glyph("A") {{ compute {{ tape<int,2> t; }} '
       f'compute {{ tape<px,2> t; t[0] = 1; }} {V} {H} }}',
       ['TH104'])
expect('k05-d-tape-sibling-expr-bad',
       f'glyph("A") {{ compute {{ tape<px,2> t; }} '
       f'compute {{ tape<int,2> t; var y: px = t[0]; }} {V} {H} }}',
       ['TH104'])
expect('k05-d-tape-length-sibling-bad',
       f'glyph("A") {{ compute {{ tape<int,2> t; var x: int = t[5]; }} '
       f'compute {{ tape<int,9> t; }} {V} {H} }}', ['TH025'])
expect('k05-d-tape-length-sibling-ok',
       f'glyph("A") {{ compute {{ tape<int,9> t; var x: int = t[5]; }} '
       f'compute {{ tape<int,2> t; var y: int = t[1]; }} {V} {H} }}',
       [])
expect('k05-d-tape-two-glyph-ok',
       f'glyph("A") {{ compute {{ tape<px,2> t; t[0] = 1.px; }} '
       f'{V} {H} }} glyph("B") {{ compute {{ tape<int,2> t; '
       f't[0] = 1; }} {V} {H} }}', [])
expect('k05-d-tape-global-after-glyph-ok',
       f'glyph("A") {{ compute {{ var x: px = t[0]; t[0] = 1.px; }} '
       f'{V} {H} }} tape<px,2> t;', [])
expect('k05-d-tape-length-ended-sibling',
       f'glyph("A") {{ compute {{ tape<int,2> t; }} '
       f'compute {{ tape<int,t.length> u; }} {V} {H} }}', ['TH010'])
expect('k05-d-geo-token-then-px-ok',
       TOK + f'glyph("A") {{ val e: TokenRef = Tokens.W; {V} {H} }} '
       f'glyph("B") {{ val e = Tokens.W; '
       f'VerticalPair.Leftmost.Outer.Shift(e); {H} }}', [])
expect('k05-d-geo-px-then-token-bad',
       TOK + f'glyph("A") {{ val e = Tokens.W; {V} {H} }} '
       f'glyph("B") {{ val e: TokenRef = Tokens.W; '
       f'VerticalPair.Leftmost.Outer.Shift(e); {H} }}', ['TH104'])
expect('k05-d-geo-scalar-then-edge',
       TOK + f'glyph("A") {{ val e = Tokens.W; '
       f'compute {{ var x: int = e; }} {V} {H} }} '
       f'glyph("B") {{ val e = VerticalPair.Leftmost.Outer; {H} }}',
       ['TH104'])
expect('k05-d-geo-alias-of-alias-ok',
       TOK + f'glyph("A") {{ val e = VerticalPair.Leftmost.Outer; '
       f'val f = e; f.AlignToGrid(); {H} }}', [])

# ---- (E) spec judgments: EdgeRef both-axis Shift ----
expect('k05-e-edge-shifty-only-th002',
       G(f'VerticalPair.Leftmost.Outer.ShiftY(1.px); {H}'),
       ['TH002'])
expect('k05-e-edge-both-shift-ok',
       G('VerticalPair.Leftmost.Outer.ShiftX(1.px); '
         'VerticalPair.Leftmost.Outer.ShiftY(1.px);'), [])
expect('k05-e-edge-alias-shifty-th002',
       G(f'val e = VerticalPair.Leftmost.Outer; e.ShiftY(1.px); {H}'),
       ['TH002'])
expect('k05-e-hbar-shiftx-only-th002',
       G(f'HorizontalBar.Middle.Outer.ShiftX(1.px); {V}'), ['TH002'])

# ---- (F) spec judgment: .Touch formalized (7.1) ----
expect('k05-f-touch-pair-ok',
       G(f'VerticalPair.Leftmost.Touch(); {H}'), [])
expect('k05-f-touch-stempair-abstract-ok',
       G(f'val s: StemPair = VerticalPair.Leftmost; s.Touch(); {H}'),
       [])
expect('k05-f-touch-edge-ok',
       G(f'VerticalPair.Leftmost.Outer.Touch(); {H}'), [])
expect('k05-f-touch-point-ok',
       G(f'Contour[0].Extremes.Top.Touch(); {V}'), [])
expect('k05-f-touch-selector-th014',
       G('val s: Selector = VerticalPair.Leftmost.Outer; '
         f's.Touch(); {V} {H}'), ['TH014'])
expect('k05-f-touch-tokenref-th014',
       G(f'val t: TokenRef = Tokens.W; t.Touch(); {V} {H}'),
       ['TH014'])
expect('k05-f-touch-arg-th016',
       G(f'VerticalPair.Leftmost.Outer.Touch(1); {H}'), ['TH016'])
expect('k05-f-touch-pair-constrain-th068',
       G('VerticalPair.Leftmost.Touch(); '
         f'VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); {H}'),
       ['TH068'])
expect('k05-f-touch-outer-constrain-ok',
       G('VerticalPair.Leftmost.Outer.Touch(); '
         f'VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); {H}'),
       [])
expect('k05-f-touch-protected-th011',
       'prep { var Touch: int = 1; }', ['TH011'])
expect('k05-f-touch-in-compute-th056',
       G(f'compute {{ VerticalPair.Leftmost.Outer.Touch(); }} {V} {H}'),
       ['TH056'])

# ---- (G) spec judgment: ConstExpr internal errors outrank TH044 ----
FN = 'fpgm { fn f(p: int) -> int { return p; } fn g() { } } '
expect('k05-g-constexpr-call-ok-th044',
       FN + 'tokens { const C = f(1); }', ['TH044'])
expect('k05-g-constexpr-call-div0',
       FN + 'tokens { const C = f(1/0); }', ['TH106'])
expect('k05-g-constexpr-call-arg-type',
       FN + 'tokens { const C = f(1.px); }', ['TH104'])
expect('k05-g-constexpr-call-count',
       FN + 'tokens { const C = f(); }', ['TH016'])
expect('k05-g-constexpr-call-void-arg',
       FN + 'tokens { const C = f(g()); }', ['TH104'])
expect('k05-g-constexpr-call-unknown-type',
       FN + 'tokens { const C = f(cast<Unknown>(1)); }', ['TH051'])
expect('k05-g-constexpr-source-order',
       FN + 'tokens { const C = f(1/0) + (1.px + 1); }', ['TH106'])
expect('k05-g-tape-length-call-div0',
       FN + 'tape<int, f(1/0)> t;', ['TH106'])
expect('k05-g-tape-length-unknown-fn',
       'tape<int, h(1/0)> t;', ['TH057'])
expect('k05-g-tape-index-div0',
       'tape<int,4> t; tokens { const C = t[1/0]; }', ['TH106'])
expect('k05-g-contour-call-div0',
       FN + G(f'Contour[f(1/0)].Extremes.Top.AlignToGrid(); {V}'),
       ['TH106'])
expect('k05-g-when-call-div0',
       'fpgm { fn f(p: int) -> px { return 1.px; } } ' + TOK +
       f'glyph("A") {{ {V} {H} when (ppem) {{ in 9..56 => '
       'VerticalPair.Leftmost.Inner.ShiftX(f(1/0)); } }', ['TH106'])
expect('k05-g-compose-call-div0',
       FN + f'glyph("A") {{ {V} {H} }} '
       'glyph("B") { compose("A" @(f(1/0), 0)); }', ['TH106'])

# ---- (H) global scalar table; assignment target is a use ----
expect('k05-h-assign-undeclared',
       G(f'compute {{ x = 2.px; }} {V} {H}'), ['TH010'])
expect('k05-h-assign-undeclared-after-semi',
       'prep { var a: int = 1; x = 2; }', ['TH010'])
expect('k05-h-assign-other-glyph-local-type',
       TOK + f'glyph("A") {{ compute {{ var x: px = 1.px; }} {V} {H} }} '
       f'glyph("B") {{ compute {{ x = 2.px; }} {V} {H} }}', ['TH010'])
expect('k05-h-assign-global-ok',
       TOK + f'prep {{ var x: px = 1.px; }} '
       f'glyph("B") {{ compute {{ x = 2.px; }} {V} {H} }}', [])
expect('k05-h-assign-global-mismatch',
       TOK + f'prep {{ var x: px = 1.px; }} '
       f'glyph("B") {{ compute {{ x = 2; }} {V} {H} }}', ['TH104'])
expect('k05-h-global-use-ok',
       TOK + f'prep {{ var x: px = 1.px; }} '
       f'glyph("A") {{ compute {{ var y: px = x; }} {V} {H} }}', [])
expect('k05-h-global-unannotated-mismatch',
       TOK + f'prep {{ var x = 1.px; }} '
       f'glyph("A") {{ compute {{ var y: int = x; }} {V} {H} }}',
       ['TH104'])
expect('k05-h-global-unannotated-chain',
       'prep { var x = 1.px; var y = x; } '
       f'glyph("A") {{ compute {{ var z: int = y; }} {V} {H} }}',
       ['TH104'])
expect('k05-h-top-global-mismatch',
       'var x: px = 1.px; prep { var y: int = x; }', ['TH104'])
expect('k05-h-constexpr-global-internal-error',
       'prep { var x: px = 1.px; } tokens { val W = x + 1; }',
       ['TH104'])
expect('k05-h-constexpr-local-not-global',
       f'glyph("A") {{ compute {{ var x: px = 1.px; }} {V} {H} }} '
       'tokens { val W = x + 1; }', ['TH010'])
expect('k05-h-stab-property-names-exempt',
       TOK + f'unsafe(AllowCorruptor) glyph("A") {{ {V} {H} '
       'stab { interval = 2.frames; stepping = Discrete; } }', [])
expect('k05-h-param-use-ok',
       'fpgm { fn f(x: px) -> px { return x; } }', [])


expect('k05-h-unary-minus-geo',
       TOK + f'glyph("A") {{ val e = VerticalPair.Leftmost.Outer; '
       f'compute {{ var b: int = -e; }} {V} {H} }}', ['TH024'])
expect('k05-h-unary-plus-geo',
       TOK + f'glyph("A") {{ val e = VerticalPair.Leftmost.Outer; '
       f'compute {{ var b: int = +e; }} {V} {H} }}', ['TH024'])
expect('k05-h-unary-minus-unit-ok',
       'prep { var b: px = -1.px; }', [])

# ---- (I) K05-4: Shift var arg, geo method arity/arg type ----
for _ty, _val in [('int', '1'), ('funits', '1.funits'),
                  ('bool', 'true'), ('frames', '1.frames')]:
    expect(f'k05-i-shift-var-{_ty}',
           G(f'var x: {_ty} = {_val}; '
             f'VerticalPair.Leftmost.Outer.ShiftX(x); {H}'),
           ['TH104'])
    expect(f'k05-i-shift-var-compute-{_ty}',
           G(f'compute {{ var x: {_ty} = {_val}; '
             f'VerticalPair.Leftmost.Outer.ShiftX(x); }} {H}'),
           ['TH104'])
expect('k05-i-shift-var-px-ok',
       G(f'var x: px = 1.px; '
         f'VerticalPair.Leftmost.Outer.ShiftX(x); {H}'), [])
expect('k05-i-shift-val-int',
       G(f'val x = 1; VerticalPair.Leftmost.Outer.ShiftX(x); {H}'),
       ['TH104'])
expect('k05-i-shift-paren-var-int',
       G(f'var x: int = 1; '
         f'VerticalPair.Leftmost.Outer.ShiftX((x)); {H}'), ['TH104'])
expect('k05-i-shift-neg-var-int',
       G(f'var x: int = 1; '
         f'VerticalPair.Leftmost.Outer.ShiftX(-x); {H}'), ['TH104'])
expect('k05-i-shift-alias-recv-var-int',
       G(f'val e = VerticalPair.Leftmost.Outer; var x: int = 1; '
         f'e.ShiftX(x); {H}'), ['TH104'])
expect('k05-i-shift-sibling-scope-px',
       G(f'compute {{ var x: int = 1; }} '
         f'compute {{ var x: px = 1.px; '
         f'VerticalPair.Leftmost.Outer.ShiftX(x); }} {H}'), [])
expect('k05-i-shift-0args',
       G(f'VerticalPair.Leftmost.Outer.ShiftX(); {H}'), ['TH016'])
expect('k05-i-shift-2args',
       G(f'VerticalPair.Leftmost.Outer.ShiftX(1.px, 2.px); {H}'),
       ['TH016'])
expect('k05-i-constrain-int',
       G(f'VerticalPair.Leftmost.Width.ConstrainTo(100); {H}'),
       ['TH104'])
expect('k05-i-constrain-funits',
       G(f'VerticalPair.Leftmost.Width.ConstrainTo(100.funits); {H}'),
       ['TH104'])
expect('k05-i-constrain-scalar-var',
       G(f'var x: px = 1.px; '
         f'VerticalPair.Leftmost.Width.ConstrainTo(x); {H}'),
       ['TH104'])
expect('k05-i-constrain-div0-inner',
       G(f'VerticalPair.Leftmost.Width.ConstrainTo(1 / 0); {H}'),
       ['TH106'])
expect('k05-i-constrain-unknown-token',
       G(f'VerticalPair.Leftmost.Width.ConstrainTo(Tokens.ZZZ); {H}'),
       ['TH005'])
expect('k05-i-constrain-0args',
       G(f'VerticalPair.Leftmost.Width.ConstrainTo(); {H}'),
       ['TH016'])
expect('k05-i-constrain-2args',
       G(f'VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W, '
         f'Tokens.W); {H}'), ['TH016'])
expect('k05-i-constrain-token-ok',
       G(f'VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); {H}'),
       [])
expect('k05-i-constrain-tokenref-chain-ok',
       G(f'val t: TokenRef = Tokens.W; val u = t; '
         f'VerticalPair.Leftmost.Width.ConstrainTo(u); {H}'), [])
expect('k05-i-interp-1arg',
       G(f'Contour[0].Extremes.Top.InterpolateBetween('
         f'Contour[0].Extremes.Bottom); {V} {H}'), ['TH016'])
expect('k05-i-interp-3args',
       G(f'Contour[0].Extremes.Top.InterpolateBetween('
         f'Contour[0].Extremes.Bottom, Contour[0].Extremes.Left, '
         f'Contour[0].Extremes.Right); {V} {H}'), ['TH016'])
expect('k05-i-interp-0args',
       G(f'Contour[0].Extremes.Top.InterpolateBetween(); {V} {H}'),
       ['TH016'])


print(f'{PASS}/{PASS + FAIL} PASS (K05 reference-model scope; '
      'no GA claim)')
for u in UNINTEGRATED:
    print(f'FAIL unintegrated: {u}')
sys.exit(0 if FAIL == 0 else 1)
