#!/usr/bin/env python3
"""E16 / F05 residual-FAIL group 2, through compile_source only.

E16: lexical scope / visibility / definite return / unsafe-flag
inheritance boundaries must agree between name resolution and
permission checks (spec draft 3.7, 4.2, 5.6.1).
F05: raw_pt context table (7.1) and per-point / per-contour /
per-axis DoF accounting (5.3): only actually touched in-range
vertices count, conditional/when displacement does not anchor,
IgnoreDof exempts only from the glyph declaration.

Reference-model scope; these cases are NOT added to the
acceptance 31.  Known residuals are printed as FAIL lines at the
end and are not counted in the denominator.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fullpath import compile_source

fails = []
total = 0

def expect(name, src, want, contours=None):
    global total
    total += 1
    r = compile_source(src, contours=contours)
    got = r.codes[:1] if want else r.codes
    ok = got == want
    print(('PASS' if ok else 'FAIL'), name, 'got=', r.codes, 'want=', want)
    if not ok:
        fails.append(name)

G = ' VerticalPair.Leftmost.AlignToGrid(); HorizontalBar.Middle.AlignToGrid(); }'
ASM = 'asm { PUSHB[0] 1; POP[]; }'
STAB = 'stab { interval = 1.frames; }'
TWO = [[(100, 0, 1), (900, 0, 1), (900, 1400, 1), (100, 1400, 1)],
       [(1100, 0, 1), (1500, 0, 1), (1500, 700, 1), (1100, 700, 1)]]

# ================= E16: scope / visibility =================
expect('E16-scope-sibling-reuse',
       'prep { if (true) { var x = 1; } else { var x = 2; }'
       ' unsafe { var x = 3; } unsafe { var x = 4; } }', [])
expect('E16-scope-use-after-block',
       'prep { unsafe { var x = 1; } var y = x; }', ['TH010'])
expect('E16-scope-self-init', 'prep { var x = x; }', ['TH010'])
expect('E16-scope-for-after',
       'prep { for (var i = 0; i < 3; i += 1) { } var y = i; }',
       ['TH010'])
expect('E16-scope-shadow-param',
       'fpgm { fn f(x: int) -> int { val x = 2; return x; } }',
       ['TH011'])
expect('E16-scope-shadow-global-in-fn',
       'prep { var g = 1; } fpgm { fn f() -> int { var g = 2;'
       ' return g; } }', ['TH011'])
expect('E16-scope-shadow-fn-in-glyph',
       'fpgm { fn f() -> int { return 1; } }'
       ' glyph("A") { compute { var f = 2; }' + G, ['TH011'])
expect('E16-scope-alias-after-block',
       'glyph("A") { unsafe { val e = Baseline; e.AlignToGrid(); }'
       ' e.AlignToGrid(); VerticalPair.Leftmost.AlignToGrid(); }',
       ['TH010'])
expect('E16-scope-alias-sibling-rebind',
       'glyph("A") { unsafe { val e = Baseline; e.AlignToGrid(); }'
       ' unsafe { val e = CapHeight; e.AlignToGrid(); }'
       ' VerticalPair.Leftmost.AlignToGrid(); }', [])
expect('E16-scope-compute-var-not-in-glyph',
       'glyph("A") { compute { var x = 1; } var y = x;' + G, ['TH010'])
expect('E16-scope-glyph-var-in-compute',
       'glyph("A") { var x = 1; compute { var y = x; }' + G, [])
# fn/glyph execute after prep: all globals visible, any order
expect('E16-scope-fn-sees-later-global',
       'fpgm { fn f() -> int { return g; } } prep { var g = 1; }', [])
expect('E16-scope-glyph-sees-later-global',
       'glyph("A") { compute { var y = g; }' + G + ' var g = 1;', [])
# prep/top root decls: one sequential namespace in source order
expect('E16-scope-top-use-before-decl', 'var y = g; var g = 1;', ['TH010'])
expect('E16-scope-top-use-after-decl', 'var g = 1; var y = g;', [])
expect('E16-scope-top-sees-earlier-prep',
       'prep { var g = 1; } var y = g;', [])
expect('E16-scope-top-not-later-prep',
       'var y = g; prep { var g = 1; }', ['TH010'])
expect('E16-scope-prep-sees-earlier-top',
       'var g = 1; prep { var y = g; }', [])
expect('E16-scope-prep-not-later-top',
       'prep { var y = g; } var g = 1;', ['TH010'])
expect('E16-scope-top-tape-visible-in-prep',
       'prep { t[0] = 1; } tape<int, 2> t;', [])
expect('E16-scope-dup-prep-then-top',
       'prep { var g = 1; } var g = 2;', ['TH011'])
expect('E16-scope-dup-top-then-prep',
       'var g = 1; prep { var g = 2; }', ['TH011'])
expect('E16-scope-top-call-mediated-before-init',
       'var y = f(); var g = 1;'
       ' fpgm { fn f() -> int { return g; } }', ['TH060'])
expect('E16-scope-top-call-mediated-after-init',
       'var g = 1; var y = f();'
       ' fpgm { fn f() -> int { return g; } }', [])
# non-callable callee: TH065 in every expression position, no edge
expect('E16-call-global-in-init',
       'prep { var x = 1; var y = x(); }', ['TH065'])
expect('E16-call-param-in-return',
       'fpgm { fn f(x: int) -> int { return x(); } }', ['TH065'])
expect('E16-call-local-in-arg',
       'fpgm { fn g(a: int) -> int { return a; }'
       ' fn f() -> int { var x = 1; return g(x()); } }', ['TH065'])
expect('E16-call-tape', 'tape<int, 2> t; prep { var y = t(); }', ['TH065'])
expect('E16-call-tape-element',
       'tape<int, 2> t; prep { var y = t[0](); }', ['TH065'])
expect('E16-call-geo-alias',
       'glyph("A") { val e = Baseline; var y = e();'
       ' VerticalPair.Leftmost.AlignToGrid(); }', ['TH065'])
expect('E16-call-fn-ok',
       'fpgm { fn f() -> int { return 1; } } prep { var y = f(); }', [])
expect('E16-call-undefined', 'prep { var y = nosuch(); }', ['TH057'])
expect('E16-call-for-var-after-loop-not-global',
       'prep { for (var g = 0; g < 1; g += 1) { } var y = g(); }',
       ['TH057'])

# ================= E16: return =================
expect('E16-ret-missing', 'fpgm { fn f() -> int { var x = 1; } }',
       ['TH020'])
expect('E16-ret-if-else',
       'fpgm { fn f() -> int { if (true) { return 1; }'
       ' else { return 2; } } }', [])
expect('E16-ret-if-no-else-true',
       'fpgm { fn f() -> int { if (true) { return 1; } } }', ['TH020'])
expect('E16-ret-else-if-chain',
       'fpgm { fn f() -> int { if (true) { return 1; }'
       ' else if (true) { return 2; } else { return 3; } } }', [])
expect('E16-ret-else-if-no-else',
       'fpgm { fn f() -> int { if (true) { return 1; }'
       ' else if (true) { return 2; } } }', ['TH020'])
expect('E16-ret-while-true',
       'fpgm { fn f() -> int { while (true) { return 1; } } }', ['TH020'])
expect('E16-ret-for',
       'fpgm { fn f() -> int { for (var i = 0; i < 3; i += 1)'
       ' { return 1; } } }', ['TH020'])
expect('E16-ret-while-plus-after',
       'fpgm { fn f() -> int { while (true) { return 1; }'
       ' return 2; } }', [])
expect('E16-ret-nested-block-unsafe',
       'fpgm { fn f() -> int { unsafe { if (true) { return 1; }'
       ' else { return 2; } } } }', [])
expect('E16-ret-void-value', 'fpgm { fn f() { return 1; } }', ['TH021'])
expect('E16-ret-void-bare-ok', 'fpgm { fn f() { return; } }', [])
expect('E16-ret-void-fallthrough-ok', 'fpgm { fn f() { var x = 1; } }', [])
expect('E16-ret-typed-bare', 'fpgm { fn f() -> int { return; } }',
       ['TH021'])
expect('E16-ret-type-mismatch',
       'fpgm { fn f() -> int { return true; } }', ['TH017'])
expect('E16-ret-dead-missing',
       'fpgm { fn dead() -> int { var x = 1; } } prep { var y = 1; }',
       ['TH020'])
expect('E16-ret-dead-mismatch',
       'fpgm { fn dead() -> int { return true; } } prep { var y = 1; }',
       ['TH017'])
expect('E16-ret-outside-prep', 'prep { return; }', ['TH015'])
expect('E16-ret-outside-compute',
       'glyph("A") { compute { return; }' + G, ['TH015'])

# ================= E16: unsafe inheritance =================
expect('E16-unsafe-glyph-raw-ok',
       'unsafe(RawPoints) glyph("A") { raw_pt(0).AlignToGrid(); }', [])
expect('E16-unsafe-nested-noflag-inherits',
       'glyph("A") { unsafe(RawPoints) { unsafe {'
       ' raw_pt(0).AlignToGrid(); } }'
       ' HorizontalBar.Middle.AlignToGrid(); }', [])
expect('E16-unsafe-sibling-no-inherit',
       'glyph("A") { unsafe(RawPoints) { var x = 1; }'
       ' unsafe { raw_pt(0).AlignToGrid(); } }', ['TH007'])
expect('E16-unsafe-after-block-no-inherit',
       'glyph("A") { unsafe(RawPoints) { var x = 1; }'
       ' raw_pt(0).AlignToGrid(); }', ['TH007'])
expect('E16-unsafe-other-glyph-no-inherit',
       'unsafe(RawPoints) glyph("A") { raw_pt(0).AlignToGrid(); }'
       ' glyph("B") { raw_pt(0).AlignToGrid(); }', ['TH007'])
expect('E16-unsafe-glyph-flag-into-compute',
       'unsafe(RawPoints) glyph("A") { compute {'
       ' raw_pt(0).ShiftX(1.px); raw_pt(0).ShiftY(1.px); } }', [])
expect('E16-unsafe-glyph-flag-into-control',
       'unsafe(RawPoints) glyph("A") { compute { if (true) {'
       ' raw_pt(0).ShiftX(1.px); } }' + G, [])
expect('E16-unsafe-asm-glyph-flag',
       f'unsafe(AllowStackGlitch) glyph("A") {{ {ASM}' + G, [])
expect('E16-unsafe-asm-nested-inherits',
       f'glyph("A") {{ unsafe(AllowStackGlitch) {{ unsafe {{ {ASM} }} }}'
       + G, [])
expect('E16-unsafe-asm-sibling-no-inherit',
       f'glyph("A") {{ unsafe(AllowStackGlitch) {{ var x = 1; }} {ASM}'
       + G, ['TH048'])
expect('E16-unsafe-asm-compute-inherits-glyph',
       f'unsafe(AllowStackGlitch) glyph("A") {{ compute {{ {ASM} }}' + G,
       [])
expect('E16-unsafe-asm-fn-needs-own-flag',
       f'fpgm {{ fn f() -> int {{ {ASM} return 1; }} }}', ['TH048'])
expect('E16-unsafe-asm-fn-own-flag',
       f'fpgm {{ fn f() -> int {{ unsafe(AllowStackGlitch) {{ {ASM} }}'
       ' return 1; } }', [])
expect('E16-unsafe-stab-nested-inherits',
       f'glyph("A") {{ unsafe(AllowCorruptor) {{ unsafe {{ {STAB} }} }}'
       + G, [])
expect('E16-unsafe-stab-sibling-no-inherit',
       f'glyph("A") {{ unsafe(AllowCorruptor) {{ var x = 1; }} {STAB}'
       + G, ['TH047'])
expect('E16-unsafe-glitch-needs-stack-flag',
       'unsafe(AllowCorruptor) glyph("A") { stab { interval = 1.frames;'
       ' inject_bytecode_glitch = true; }' + G, ['TH048'])
expect('E16-unsafe-glitch-block-inherits',
       'glyph("A") { unsafe(AllowCorruptor, AllowStackGlitch) { unsafe {'
       ' stab { interval = 1.frames; inject_bytecode_glitch = true; }'
       ' } }' + G, [])
expect('E16-unsafe-unknown-flag',
       'glyph("A") { unsafe(Bogus) { var x = 1; }' + G, ['TH012'])

# ================= F05: raw_pt context table =================
expect('F05-raw-glyph-no-flag',
       'glyph("A") { raw_pt(0).AlignToGrid(); }', ['TH007'])
expect('F05-raw-alias-no-flag',
       'glyph("A") { val p = raw_pt(0); p.AlignToGrid(); }', ['TH007'])
expect('F05-raw-prep-unsafe-still-th022',
       'prep { unsafe(RawPoints) { var x = raw_pt(0); } }', ['TH022'])
expect('F05-raw-fn-th022',
       'fpgm { fn f() -> int { return raw_pt(0); } }', ['TH022'])
expect('F05-raw-top-th022', 'var x = raw_pt(0);', ['TH022'])
expect('F05-raw-composite-flag-th032',
       'unsafe(IgnoreDof) glyph("B") {}'
       ' unsafe(RawPoints) glyph("A") { compose("B" @(0,0));'
       ' raw_pt(0).AlignToGrid(); }', ['TH032'])
expect('F05-raw-composite-noflag-th032',
       'unsafe(IgnoreDof) glyph("B") {}'
       ' glyph("A") { compose("B" @(0,0)); raw_pt(0).AlignToGrid(); }',
       ['TH032'])
expect('F05-raw-compute-static-flag-th056',
       'glyph("A") { compute { unsafe(RawPoints) {'
       ' raw_pt(0).AlignToGrid(); } }' + G, ['TH056'])
expect('F05-raw-compute-static-noflag-th056-first',
       'glyph("A") { compute { raw_pt(0).AlignToGrid(); }' + G, ['TH056'])
expect('F05-raw-control-static-th056',
       'unsafe(RawPoints) glyph("A") { if (true) {'
       ' raw_pt(0).AlignToGrid(); }' + G, ['TH056'])
expect('F05-raw-when-no-flag',
       'glyph("A") { when (ppem) { in 9..24 =>'
       ' raw_pt(0).ShiftX(1.px); }' + G, ['TH007'])
expect('F05-raw-stab-exception-no-flag',
       'unsafe(AllowCorruptor) glyph("A") {' + G[:-1] +
       ' stab { interval = 1.frames; displacement { default = 0.px;'
       ' exceptions = { raw_pt(0) => 1.px }; } } }', ['TH007'])
expect('F05-raw-dynamic-index-th044',
       'unsafe(RawPoints) glyph("A") { compute { var i = 0;'
       ' raw_pt(i).ShiftX(1.px); }' + G, ['TH044'])
expect('F05-raw-const-expr-index-ok',
       'unsafe(RawPoints) glyph("A") { raw_pt(1 + 1).AlignToGrid(); }',
       [])

# ================= F05: per-point/contour/axis DoF =================
expect('F05-dof-x-only', 'glyph("A") { VerticalPair.Leftmost.AlignToGrid(); }',
       ['TH002'])
expect('F05-dof-both-axes', 'glyph("A") {' + G, [])
expect('F05-dof-raw-align-both-axes',
       'unsafe(RawPoints) glyph("A") { raw_pt(3).AlignToGrid(); }', [])
expect('F05-dof-raw-shiftx-only',
       'unsafe(RawPoints) glyph("A") { raw_pt(0).ShiftX(1.px); }',
       ['TH002'])
expect('F05-dof-raw-shiftxy-unconditional',
       'unsafe(RawPoints) glyph("A") { raw_pt(0).ShiftX(1.px);'
       ' raw_pt(0).ShiftY(1.px); }', [])
expect('F05-dof-compute-shift-counts',
       'glyph("A") { compute { unsafe(RawPoints) {'
       ' raw_pt(0).ShiftX(1.px); raw_pt(0).ShiftY(1.px); } } }', [])
expect('F05-dof-conditional-shift-no-anchor',
       'unsafe(RawPoints) glyph("A") { compute { if (true) {'
       ' raw_pt(0).ShiftX(1.px); raw_pt(0).ShiftY(1.px); } } }',
       ['TH002'])
expect('F05-dof-while-shift-no-anchor',
       'unsafe(RawPoints) glyph("A") { compute { while (true) {'
       ' raw_pt(0).ShiftX(1.px); break; } }'
       ' HorizontalBar.Middle.AlignToGrid(); }', ['TH002'])
expect('F05-dof-when-shift-no-anchor',
       'unsafe(RawPoints) glyph("A") { when (ppem) { in 9..24 => {'
       ' raw_pt(0).ShiftX(1.px); raw_pt(0).ShiftY(1.px); } } }',
       ['TH002'])
expect('F05-dof-two-contour-only-first',
       'unsafe(RawPoints) glyph("A") { raw_pt(0).AlignToGrid(); }',
       ['TH002'], contours={'A': TWO})
expect('F05-dof-two-contour-both',
       'unsafe(RawPoints) glyph("A") { raw_pt(0).AlignToGrid();'
       ' raw_pt(4).AlignToGrid(); }', [], contours={'A': TWO})
expect('F05-dof-two-contour-cross-axis',
       'unsafe(RawPoints) glyph("A") { raw_pt(0).ShiftX(1.px);'
       ' raw_pt(4).ShiftY(1.px); }', ['TH002'], contours={'A': TWO})
expect('F05-dof-baseline-union-both-contours-y',
       'unsafe(RawPoints) glyph("A") { Baseline.AlignToGrid();'
       ' raw_pt(0).ShiftX(1.px); raw_pt(4).ShiftX(1.px); }',
       [], contours={'A': TWO})
expect('F05-dof-baseline-union-x-missing-second',
       'unsafe(RawPoints) glyph("A") { Baseline.AlignToGrid();'
       ' raw_pt(0).ShiftX(1.px); }', ['TH002'], contours={'A': TWO})
expect('F05-dof-raw-oob-no-anchor',
       'unsafe(RawPoints) glyph("A") { raw_pt(99).AlignToGrid(); }',
       ['TH002'])
expect('F05-dof-raw-negative-no-anchor',
       'unsafe(RawPoints) glyph("A") { raw_pt(-1).AlignToGrid(); }',
       ['TH002'])
expect('F05-dof-raw-oob-x-valid-y',
       'unsafe(RawPoints) glyph("A") { raw_pt(99).ShiftX(1.px);'
       ' raw_pt(0).ShiftY(1.px); }', ['TH002'])
expect('F05-dof-ignoredof-glyph-exempts',
       'unsafe(IgnoreDof) glyph("A") {'
       ' VerticalPair.Leftmost.AlignToGrid(); }', [])
expect('F05-dof-ignoredof-block-not-exempt',
       'glyph("A") { unsafe(IgnoreDof) {'
       ' VerticalPair.Leftmost.AlignToGrid(); } }', ['TH002'])
expect('F05-dof-rawpoints-not-ignoredof',
       'unsafe(RawPoints) glyph("A") { raw_pt(0).ShiftX(1.px); }',
       ['TH002'])
expect('F05-dof-conflict-suppresses-th002',
       'tokens { val W = 100.funits; } glyph("A") {'
       ' VerticalPair.Leftmost.AlignToGrid();'
       ' VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); }', ['TH068'])
expect('F05-dof-selector-failure-first',
       'glyph("A") { Foo.Bar.AlignToGrid(); }', ['TH004'])
expect('F05-dof-empty-contour-compute-th069',
       'glyph("A") { compute { unsafe(RawPoints) {'
       ' raw_pt(0).ShiftX(1.px); } } }', ['TH069'],
       contours={'A': []})

print(f'\n{total - len(fails)}/{total} PASS'
      ' (reference-model scope; acceptance 31 unchanged, not counted)')
print('FAIL residual (not in denominator): glyph with no geometric'
      ' op at all (empty/compute-only body, or block-only IgnoreDof)'
      ' still passes the Checker geo_used gate without TH002;'
      ' empty-contour raw_pt AlignToGrid is not TH069;'
      ' InterpolateBetween raw_pt axis is the Checker axis, not the'
      ' common constrained axis of its references'
      ' (E16 residuals closed by test_fail7_e16.py)')
sys.exit(1 if fails else 0)
