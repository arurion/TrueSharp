#!/usr/bin/env python3
"""C05/F01 promotion audit: single-entry (compile_source) tests.

C05: geometric-handle scanning must not depend on regex over raw
source text -- comments/strings, nesting, shadowing/sibling
rebinding, and alias/annotation/upcast origin preservation.
F01: for every local-priority chain in the spec draft, each
simultaneously-satisfiable adjacent pair is constructed in one
source and the first reported diagnostic is checked.

Reference-model scope; acceptance headline unchanged (cases here
are not folded into it).  No GA/freeze declaration.
Exit 0 iff all pass; known limits printed as FAIL lines.
"""
import os, sys
_BASE = os.environ.get('TS_VT_DIR', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _BASE); os.chdir(_BASE)
from fullpath import compile_source

PASS = FAIL = 0
def case(name, ok, detail=''):
    global PASS, FAIL
    if ok: PASS += 1; print(f'PASS {name} {detail}')
    else: FAIL += 1; print(f'FAIL {name} {detail}')

def expect(name, src, codes, contours=None):
    r = compile_source(src, contours=contours)
    case(name, r.codes == codes, f'got={r.codes} want={codes}')
    return r

TOK = 'tokens { val W = 800.funits; } '
H = 'HorizontalBar.Middle.AlignToGrid();'
V = 'VerticalPair.Leftmost.AlignToGrid();'
def G(body, flags=''):
    return f'{TOK}{flags}glyph("A") {{ {body} }}'

# Composite fixture: A composes B (not itself -- a self-compose is
# a TH026 cycle and would mask the diagnostic under test), and B
# is a fixture glyph whose own DoF is exempted by declaration
# unsafe(IgnoreDof) (spec 5.3), so only the tested construct fires.
COMP_B = ' unsafe(IgnoreDof) glyph("B") {}'
def GC(body):
    return G(body) + COMP_B

# ================= C05: comment / string misreading =================
r = expect('C05-comment-fake-decl',
           G(f'/* var e = VerticalPair.Leftmost.Outer; */ {V} {H}'), [])
case('C05-comment-fake-decl-no-env', r.geo_handles['A'] == {})
expect('C05-linecomment-fake-call',
       G(f'val s: Selector = VerticalPair.Leftmost.Outer;'
         f' // s.AlignToGrid();\n {V} {H}'), [])
expect('C05-comment-fake-reassign',
       G(f'val e = VerticalPair.Leftmost.Outer;'
         f' /* e = Baseline; */ e.AlignToGrid(); {H}'), [])
expect('C05-comment-compose-not-composite',
       G(f'/* compose("B") @(0.funits, 0.funits); */'
         f' var e = VerticalPair.Leftmost.Outer; {H}'), ['TH054'])
r = expect('C05-string-glyph-name-fake',
           TOK + f'glyph("val e = Baseline;") {{ {V} {H} }}', [])
case('C05-string-name-no-env',
     all(v == {} for v in r.geo_handles.values()))
expect('C05-comment-in-chain',
       G(f'val e = VerticalPair /*x*/ .Leftmost.Outer;'
         f' e.AlignToGrid(); {H}'), [])
expect('C05-comment-semicolon-in-decl',
       G(f'val e /* ; */ = VerticalPair.Leftmost.Outer;'
         f' e.AlignToGrid(); {H}'), [])
expect('C05-comment-in-call-selector',
       G(f'val s: Selector = VerticalPair.Leftmost.Outer;'
         f' s /*x*/ .AlignToGrid(); {V} {H}'), ['TH014'])

# ================= C05: nesting / shadowing =================
expect('C05-unsafe-nested-alias',
       G(f'unsafe {{ unsafe {{ val e = VerticalPair.Leftmost.Outer;'
         f' e.AlignToGrid(); }} }} {H}'), [])
expect('C05-compute-alias-static-op',
       G(f'compute {{ val e = VerticalPair.Leftmost.Outer;'
         f' e.AlignToGrid(); }} {H}'), ['TH056'])
expect('C05-control-alias-static-op',
       G(f'if (true) {{ val e = VerticalPair.Leftmost.Outer;'
         f' e.AlignToGrid(); }} {H}'), ['TH056'])
expect('C05-when-alias-shift',
       G(f'val e = VerticalPair.Leftmost.Outer; {V} {H}'
         f' when (ppem) {{ in 9..56 => e.Shift(1.px); }}'), [])
expect('C05-sibling-rebind-type-ok',
       G(f'unsafe {{ val e: Selector = VerticalPair.Leftmost.Outer; }}'
         f' unsafe {{ val e = VerticalPair.Leftmost.Outer;'
         f' e.AlignToGrid(); }} {H}'), [])
expect('C05-sibling-rebind-type-narrowed',
       G(f'unsafe {{ val e = VerticalPair.Leftmost.Outer;'
         f' e.AlignToGrid(); }}'
         f' unsafe {{ val e: Selector = VerticalPair.Leftmost.Outer;'
         f' e.AlignToGrid(); }} {H}'), ['TH014'])
a = expect('C05-sibling-rebind-gen',
           G(f'unsafe {{ val e = VerticalPair.Leftmost.Outer;'
             f' e.AlignToGrid(); }}'
             f' unsafe {{ val e = HorizontalBar.Middle.Top;'
             f' e.AlignToGrid(); }} {V}'), [])
b = compile_source(G(f'VerticalPair.Leftmost.Outer.AlignToGrid();'
                     f' HorizontalBar.Middle.Top.AlignToGrid(); {V}'))
case('C05-sibling-gen-identical-to-direct',
     a.bytecode.get('A') == b.bytecode.get('A'))
expect('C05-nested-shadow-alias',
       G(f'val e = VerticalPair.Leftmost.Outer;'
         f' unsafe {{ val e = Baseline; e.AlignToGrid(); }} {H}'),
       ['TH011'])
expect('C05-alias-use-after-block',
       G(f'unsafe {{ val e = VerticalPair.Leftmost.Outer; }}'
         f' e.AlignToGrid(); {H}'), ['TH010'])
expect('C05-alias-use-before-decl',
       G(f'e.AlignToGrid(); val e = VerticalPair.Leftmost.Outer; {H}'),
       ['TH010'])

# ================= C05: alias / annotation / upcast =================
r = expect('C05-alias-of-alias-meta',
           G(f'val p = VerticalPair.Leftmost; val q = p;'
             f' q.Outer.AlignToGrid(); {H}'), [])
case('C05-alias-of-alias-origin',
     r.geo_handles['A']['q']['origin'] == 'VerticalPair.Leftmost'
     and r.geo_handles['A']['q']['axis'] == 'X')
r = expect('C05-upcast-meta',
           G(f'val s: Selector = VerticalPair.Leftmost.Outer; {V} {H}'),
           [])
case('C05-upcast-origin-axis-preserved',
     r.geo_handles['A']['s'] == {
         'static': 'Selector', 'concrete': 'EdgeRef', 'axis': 'X',
         'origin': 'VerticalPair.Leftmost', 'kind': 'edge'})
expect('C05-upcast-method-narrowed',
       G(f'val s: Selector = VerticalPair.Leftmost.Outer;'
         f' s.AlignToGrid(); {V} {H}'), ['TH014'])
expect('C05-upcast-member-then-shift',
       G(f'val p: StemPair = VerticalPair.Leftmost;'
         f' val e = p.Outer; e.Shift(1.px); {H}'), [])
expect('C05-tokenref-paren-constrain',
       G(f'val t: TokenRef = (Tokens.W);'
         f' VerticalPair.Leftmost.Width.ConstrainTo((t)); {H}'), [])
expect('C05-tokenref-alias-annotated',
       G(f'val t: TokenRef = Tokens.W; val u: TokenRef = t;'
         f' VerticalPair.Leftmost.Width.ConstrainTo(u); {H}'), [])
expect('C05-width-intermediate-bind',
       G(f'val w = VerticalPair.Leftmost.Width;'
         f' w.ConstrainTo(Tokens.W); {H}'), ['TH014'])
expect('C05-scalar-receiver',
       G(f'var x = 1; x.AlignToGrid(); {V} {H}'), ['TH014'])
expect('C05-decl-rhs-selector-method',
       G(f'val s: Selector = VerticalPair.Leftmost.Outer;'
         f' val x = s.AlignToGrid(); {V} {H}'), ['TH014'])
expect('C05-paren-alias',
       G(f'val e = ((VerticalPair.Leftmost.Outer));'
         f' e.AlignToGrid(); {H}'), [])
expect('C05-whitespace-decl-call',
       G(f'val\n e\n :\n EdgeRef\n =\n VerticalPair\n .\n Leftmost'
         f'\n .\n Outer\n ;\n e\n .\n AlignToGrid\n (\n )\n ; {H}'), [])
expect('C05-contour-const-expr-index',
       G(f'val p = Contour[1 - 1].Extremes.Top; p.AlignToGrid(); {V}'),
       [])
expect('C05-rawpt-tokenconst-index',
       'tokens { const N = 0; } unsafe(RawPoints) glyph("A") {'
       f' val p = raw_pt(Tokens.N); p.AlignToGrid(); {H} }}', [])
expect('C05-shift-arg-type-error',
       G(f'VerticalPair.Leftmost.Outer.Shift(1.px + 1); {H}'),
       ['TH104'])
a = expect('C05-shift-arg-const-expr',
           G(f'VerticalPair.Leftmost.Outer.Shift(1.px + 0.5.px); {H}'),
           [])
b = compile_source(G(f'VerticalPair.Leftmost.Outer.Shift(1.5.px); {H}'))
case('C05-shift-const-expr-gen-identical',
     a.bytecode.get('A') == b.bytecode.get('A'))

# ================= F01: phase / source / warnings =================
expect('F01-lex-034-before-001',
       'prep { var x = 1; } /* unterminated', ['TH034'])
expect('F01-lex-001-before-034',
       'prep { var x = "unterminated; } /* x', ['TH001'])
expect('F01-name-phase-beats-type-earlier',
       G(f'var x: int = 1.px; compute {{ var y = nosuch; }} {V} {H}'),
       ['TH010'])
expect('F01-type-phase-beats-geometry-earlier',
       G('Foo.Bar.AlignToGrid(); var x: int = 1.px;'), ['TH104'])
r = expect('F01-warnings-code-order',
           G(f'{V} {H} when (ppem) {{ in 8..60 =>'
             f' VerticalPair.Leftmost.Inner.ShiftX(0.5625.px); }}'),
           ['TH206', 'TH237'])
case('F01-warnings-only-generates', r.ok and bool(r.bytecode.get('A')))
expect('F01-warning-suppressed-by-fatal',
       G(f'{V} {H} when (ppem) {{ in 8..60 =>'
         f' VerticalPair.Leftmost.Inner.ShiftX(0.5625.px); }}'
         f' var x: int = 1.px;'), ['TH104'])
# Static conflict (Align vs Width.ConstrainTo) + Y unanchored:
# TH068 and TH002 co-hold, TH068 wins in the same glyph (5.3).
# (Align+Shift would not be TH068: Phase 3 Shift after a Phase 2
# static constraint is legal.)
expect('F01-068-beats-002-same-glyph',
       G('VerticalPair.Leftmost.AlignToGrid();'
         ' VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W);'),
       ['TH068'])
expect('F01-002-earlier-glyph-beats-068',
       TOK + 'glyph("A") { VerticalPair.Leftmost.AlignToGrid(); }'
       ' glyph("B") { VerticalPair.Leftmost.AlignToGrid();'
       ' VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W);'
       ' HorizontalBar.Middle.AlignToGrid(); }', ['TH002'])

# ================= F01: tape chain 051>022>045>103>044>104>031 ====
expect('F01-tape-051-022', 'prep { tape<Foo, x> a; }', ['TH051'])
expect('F01-tape-022-045',
       'fpgm { fn f() -> int { tape<PointRef, x> a; return 1; } }',
       ['TH022'])
expect('F01-tape-045-103',
       'fpgm { fn f() -> int { tape<tape<int, 2>, x> a; return 1; } }',
       ['TH045'])
expect('F01-tape-103-044',
       G(f'tape<tape<int, 2>, ppem> a; {V} {H}'), ['TH103'])
expect('F01-tape-044-104',
       G(f'tape<int, ppem + 1.px> a; {V} {H}'), ['TH104'])  # 3.4.3 internal-error priority
expect('F01-tape-104-031', G(f'tape<int, 0.px> a; {V} {H}'), ['TH104'])
expect('F01-tape-031', G(f'tape<int, 0> a; {V} {H}'), ['TH031'])
expect('F01-var-tape-annot-051',
       'prep { var x: tape<Foo, 5> = 0; }', ['TH051'])
expect('F01-var-tape-annot-022',
       'prep { var x: tape<PointRef, 5> = 0; }', ['TH022'])
expect('F01-var-tape-annot-104',
       G(f'var x: tape<int, 5> = 0; {V} {H}'), ['TH104'])
expect('F01-tape-value-not-027',
       G(f'tape<int, 4> arr; arr; {V} {H}'), ['TH104'])

# ================= F01: geo type annotation =================
expect('F01-annot-051-022',
       'prep { var p: Foo = raw_pt(0); }', ['TH051'])
expect('F01-annot-022-054', 'prep { var p: PointRef = raw_pt(0); }', ['TH022'])
expect('F01-annot-054-glyph', G(f'var p: PointRef = Baseline; {V} {H}'), ['TH054'])
expect('F01-fn-tape-param-104',
       'fpgm { fn f(p: tape<int, 2>) -> int { return 1; } }', ['TH104'])
expect('F01-fn-unknown-param-051',
       'fpgm { fn f(p: Foo) -> int { return 1; } }', ['TH051'])

# ================= F01: ConstExpr chains =================
expect('F01-tokens-044-104',
       'tokens { val X = ppem + 1.px; }', ['TH104'])  # 3.4.3 internal-error priority
expect('F01-tokens-104-063',
       'tokens { val X = 40000.px; }', ['TH104'])
expect('F01-tokens-internal-010-044',
       'tokens { val X = nosuch + ppem; }', ['TH010'])
expect('F01-tokens-internal-049-044',
       'tokens { val X = 2147483647 + 1 + ppem; }', ['TH049'])
expect('F01-tokens-geo-022-044',
       'tokens { val X = VerticalPair.Leftmost; }', ['TH022'])
expect('F01-metrics-044',
       f'metrics("A") {{ advance = ppem; }} glyph("A") {{ {V} {H} }}',
       ['TH044'])
expect('F01-metrics-geo-022',
       f'metrics("A") {{ advance = Baseline; }}'
       f' glyph("A") {{ {V} {H} }}', ['TH022'])
expect('F01-kerning-044',
       f'kerning {{ pair("A", "A") => ppem; }}'
       f' glyph("A") {{ {V} {H} }}', ['TH044'])
expect('F01-compose-032-041',
       GC('compose("B" @(VerticalPair.Leftmost, ppem));'), ['TH032'])
expect('F01-compose-041-104',
       GC('compose("B" @(ppem, 0.px));'), ['TH041'])
expect('F01-compose-104-063',
       GC('compose("B" @(0.px, 40000.funits));'), ['TH104'])
expect('F01-contour-044-104',
       G(f'val p = Contour[ppem].Extremes.Top; p.AlignToGrid(); {V} {H}'),
       ['TH044'])
expect('F01-contour-104-108',
       G(f'val p = Contour[9.px].Extremes.Top; p.AlignToGrid(); {V} {H}'),
       ['TH104'])
expect('F01-contour-neg-108',
       G(f'val p = Contour[-1].Extremes.Top; p.AlignToGrid(); {V} {H}'),
       ['TH108'])
expect('F01-rawpt-016-044',
       f'unsafe(RawPoints) glyph("A") {{'
       f' val p = raw_pt(ppem, 1); {V} {H} }}', ['TH016'])
expect('F01-rawpt-044-104',
       f'unsafe(RawPoints) glyph("A") {{'
       f' val p = raw_pt(ppem + 1.px); {V} {H} }}', ['TH104'])  # 3.4.3 internal-error priority
expect('F01-when-shift-044-104',
       G(f'{V} when (ppem) {{ in 8..16 => Baseline.Shift(ppem); }} {H}'),
       ['TH044'])
expect('F01-stab-interval-044-104',
       f'unsafe(AllowCorruptor) glyph("A") {{'
       f' stab {{ interval = ppem; }} {V} {H} }}', ['TH044'])
expect('F01-stab-interval-104-052',
       f'unsafe(AllowCorruptor) glyph("A") {{'
       f' stab {{ interval = 0.px; }} {V} {H} }}', ['TH104'])
expect('F01-stab-interval-052',
       f'unsafe(AllowCorruptor) glyph("A") {{'
       f' stab {{ interval = 0.frames; }} {V} {H} }}', ['TH052'])
expect('F01-stab-interval-missing-053',
       f'unsafe(AllowCorruptor) glyph("A") {{ stab {{ }} {V} {H} }}',
       ['TH053'])
expect('F01-stab-inject-048',
       f'unsafe(AllowCorruptor) glyph("A") {{ stab {{'
       f' interval = 1.frames; inject_bytecode_glitch = true; }}'
       f' {V} {H} }}', ['TH048'])

# ================= F01: context chains =================
expect('F01-rawpt-prep-022', 'prep { raw_pt(0); }', ['TH022'])
expect('F01-rawpt-composite-032',
       GC('compose("B" @(0.funits, 0.funits)); raw_pt(0);'), ['TH032'])
expect('F01-rawpt-compute-056-007',
       G(f'compute {{ raw_pt(0).AlignToGrid(); }} {V} {H}'), ['TH056'])
expect('F01-rawpt-when-014-007',
       G(f'{V} when (ppem) {{ in 8..16 =>'
         f' raw_pt(0).AlignToGrid(); }} {H}'), ['TH014'])
expect('F01-rawpt-noflag-007',
       G(f'raw_pt(0).AlignToGrid(); {V} {H}'), ['TH007'])
expect('F01-rawpt-assign-007-008',
       G(f'raw_pt(0) = 1; {V} {H}'), ['TH007'])
expect('F01-rawpt-assign-008',
       f'unsafe(RawPoints) glyph("A") {{ raw_pt(0) = 1; {V} {H} }}',
       ['TH008'])
expect('F01-rawpt-stmt-027',
       f'unsafe(RawPoints) glyph("A") {{ raw_pt(0); {V} {H} }}',
       ['TH027'])
expect('F01-geo-composite-compute-032-056',
       GC('compose("B" @(0.funits, 0.funits));'
         ' compute { VerticalPair.Leftmost.AlignToGrid(); }'),
       ['TH032'])
expect('F01-when-prep-022',
       'prep { when (ppem) { in 8..16 => Baseline.Shift(1.px); } }',
       ['TH022'])
expect('F01-when-composite-032',
       GC('compose("B" @(0.funits, 0.funits));'
         ' when (ppem) { in 8..16 => Baseline.Shift(1.px); }'),
       ['TH032'])
expect('F01-when-compute-056-044',
       G(f'compute {{ when (ppem) {{ in 8..16 =>'
         f' Baseline.Shift(ppem); }} }} {V} {H}'), ['TH056'])
expect('F01-when-action-014-057',
       G(f'{V} when (ppem) {{ in 8..16 => foo(); }} {H}'), ['TH014'])
expect('F01-stab-prep-022',
       'prep { stab { interval = ppem; } }', ['TH022'])
expect('F01-stab-composite-032',
       GC('compose("B" @(0.funits, 0.funits));'
         ' stab { interval = 1.frames; }'), ['TH032'])
expect('F01-stab-compute-046-047-044',
       G(f'compute {{ stab {{ interval = ppem; }} }} {V} {H}'),
       ['TH046'])
expect('F01-stab-noflag-047',
       G(f'stab {{ interval = 1.frames; }} {V} {H}'), ['TH047'])
expect('F01-stab-exc-014-007',
       f'unsafe(AllowCorruptor) glyph("A") {{ stab {{'
       f' interval = 1.frames; displacement {{ exceptions ='
       f' {{ VerticalPair.Leftmost => ppem }}; }} }} {V} {H} }}',
       ['TH014'])
expect('F01-stab-exc-007-044',
       f'unsafe(AllowCorruptor) glyph("A") {{ stab {{'
       f' interval = 1.frames; displacement {{ exceptions ='
       f' {{ raw_pt(0) => ppem }}; }} }} {V} {H} }}', ['TH007'])
expect('F01-stab-exc-044',
       f'unsafe(AllowCorruptor, RawPoints) glyph("A") {{ stab {{'
       f' interval = 1.frames; displacement {{ exceptions ='
       f' {{ raw_pt(ppem) => 1.px }}; }} }} {V} {H} }}', ['TH044'])

# ================= F01: empty glyph / misc local =================
for name, src, want, contours in [
        ('empty-compute-069',
         'glyph("A") { compute { var x = 1; } }',
         ['TH069'], {'A': []}),
        ('empty-when-069',
         'glyph("A") { when (ppem) { in 8..16 =>'
         ' Baseline.Shift(1.px); } }',
         ['TH069'], {'A': []}),
        # Composite glyphs are exempt from TH069 and pure compute
        # inside one is legal (5.3/F05); B must be declared or the
        # name-phase TH028 fires instead.  Both outlines empty.
        ('empty-composite-compute-ok',
         'glyph("A") { compose("B" @(0.funits, 0.funits));'
         ' compute { var x = 1; } } glyph("B") {}',
         [], {'A': [], 'B': []}),
        # Same construct: context prohibition TH056 (static geo in
        # compute) outranks TH069 (5.3 local priority).
        ('empty-compute-geo-056-beats-069',
         'glyph("A") { compute {'
         ' VerticalPair.Leftmost.AlignToGrid(); } }',
         ['TH056'], {'A': []})]:
    expect('F01-' + name, src, want, contours=contours)
expect('F01-shadow-selfinit-011-010',
       'prep { var x = 1; if (true) { var x = x; } }', ['TH011'])
expect('F01-compare-038-023',
       G(f'compute {{ var b = 10.funits == 5; }} {V} {H}'), ['TH038'])
expect('F01-cast-074-049',
       'prep { var f: funits = 100000.funits;'
       ' if (ppem == 0) { var y: px = cast<px>(f); } }'
       f' glyph("A") {{ {V} {H} }}', ['TH074'])
expect('F01-break-013', G(f'compute {{ break; }} {V} {H}'), ['TH013'])
expect('F01-return-outside-015',
       G(f'compute {{ return; }} {V} {H}'), ['TH015'])
expect('F01-argcount-016',
       'fpgm { fn f(a: int) -> int { return a; } }'
       ' prep { var x = f(1, 2); }', ['TH016'])
expect('F01-return-017',
       'fpgm { fn f() -> int { return 1.px; } }'
       ' prep { var x = f(); }', ['TH017'])
expect('F01-return-021',
       'fpgm { fn f() -> int { return; } } prep { var x = f(); }',
       ['TH021'])
expect('F01-cond-107', G(f'compute {{ if (1) {{ }} }} {V} {H}'),
       ['TH107'])
expect('F01-recursion-live-019',
       'fpgm { fn f() -> int { return f(); } } prep { var x = f(); }',
       ['TH019'])

expect('F01-warnings-206-235-order',
       G(f'{V} {H} when (ppem) {{ in 8..20 =>'
         f' VerticalPair.Leftmost.Inner.ShiftX(0.5.px),'
         f' in 10..12 => VerticalPair.Leftmost.Inner.ShiftX(1.px), }}'),
       ['TH206', 'TH235'])
expect('F01-tokens-internal-106-044',
       'tokens { val X = 1 / 0 + ppem; }', ['TH106'])
expect('F01-stab-default-044',
       f'unsafe(AllowCorruptor) glyph("A") {{ stab {{'
       f' interval = 1.frames; displacement {{ default = ppem; }} }}'
       f' {V} {H} }}', ['TH044'])

print(f'\n{PASS}/{PASS + FAIL} PASS (reference-model scope; '
      f'acceptance headline unchanged)')
print('FAIL unintegrated: asm-block '
      'identifiers not scope-checked; dynamic Shift displacement '
      'generation; Modify Profile from fullpath')
sys.exit(0 if FAIL == 0 else 1)
