#!/usr/bin/env python3
"""E14 (P1, reference scope): ConstExpr 14-row table (spec 3.4.3)
and the common diagnostic table (7.1), verified from real source
expressions through the single entry compile_source() only.

For every ConstExpr context: a valid constant expression (with an
observable value where the entry exposes one), a dynamic expression
(TH044, compose TH041), a constant expression of the wrong type
(TH104) and, where the row has one, the range diagnostic
(TH031/TH052/TH063/TH108).  Internal operator type errors
(TH104/TH023/TH038/TH024), folding errors (TH049/TH106/TH061),
zero-polymorphic forms vs computed zeros, ident.length constancy,
Tokens.val design-space vs runtime constancy, and the priority
context > internal > constancy > expected type > range are covered
across contexts.  General type inference reach (operator table,
declaration/assignment/compound/condition/return/argument typing)
is covered in the last sections.

Reference-model scope; NOT added to the acceptance 31.  Residual
gaps are printed outside the denominator, not asserted as passes.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fullpath import compile_source
from stage2_cases import RECT

fails = []
total = 0
A = {'A': RECT, 'B': RECT}
AL = ('VerticalPair.Leftmost.Outer.AlignToGrid(); '
      'HorizontalBar.Middle.Bottom.AlignToGrid();')
GA = f'glyph("A") {{ {AL} }}'
GB = f'glyph("B") {{ {AL} }}'


def expect(name, src, want, contours=A):
    global total
    total += 1
    r = compile_source(src, contours=contours)
    got = r.codes[:1] if want else r.codes
    # warnings may accompany a valid program; fatal codes may not
    ok = got == want if want else r.ok
    print(('PASS' if ok else 'FAIL'), name, 'got=', r.codes,
          'want=', want)
    if not ok:
        fails.append(name)
    return r


def expect_val(name, src, check, contours=A):
    r = expect(name, src, [], contours)
    global total
    total += 1
    ok = bool(check(r))
    print(('PASS' if ok else 'FAIL'), name + '-value',
          'cvt=', r.cvt, 'metrics=', r.metrics.get('A'),
          'kerning=', r.kerning, 'storage=',
          r.resource.get('storage'))
    if not ok:
        fails.append(name + '-value')
    return r


# ===== row 1: tokens { val X = Expr; } funits / TH044 / TH104 / TH063
expect_val('r01-val-arith', 'tokens { val X = 100.funits + 50.funits; }',
           lambda r: r.cvt == [150])
expect_val('r01-val-constref',
           'tokens { const C = 100.funits; val X = Tokens.C; }',
           lambda r: r.cvt == [100])
expect_val('r01-val-valref-design',
           'tokens { val Y = 100.funits; val X = Tokens.Y; }',
           lambda r: r.cvt == [100, 100])
expect_val('r01-val-length',
           'prep { tape<int, 4> t; } '
           'tokens { val X = cast<funits>(t.length); }',
           lambda r: r.cvt == [4])
expect('r01-val-dynamic-var',
       'prep { var q: funits = 1.funits; } tokens { val X = q; }',
       ['TH044'])
expect('r01-val-dynamic-valvar',
       'val q: funits = 1.funits; tokens { val X = q; }', ['TH044'])
expect('r01-val-dynamic-ppemcast',
       'tokens { val X = cast<funits>(1.px); }', ['TH044'])
expect('r01-val-type-int', 'tokens { val X = 100; }', ['TH104'])
expect('r01-val-type-px', 'tokens { val X = 1.px; }', ['TH104'])
expect('r01-val-range-hi', 'tokens { val X = 32768.funits; }',
       ['TH063'])
expect('r01-val-range-lo', 'tokens { val X = -32769.funits; }',
       ['TH063'])
expect_val('r01-val-range-edge', 'tokens { val X = 32767.funits; }',
           lambda r: r.cvt == [32767])

# ===== row 2: tokens { const C = Expr; } scalar / TH044 / TH104 / none
expect('r02-const-int', 'tokens { const C = 1 + 2; }', [])
expect('r02-const-bool', 'tokens { const C = true && false; }', [])
expect('r02-const-px', 'tokens { const C = 1.px; }', [])
expect('r02-const-frames', 'tokens { const C = 2.frames; }', [])
expect('r02-const-length',
       'prep { tape<int, 4> t; } tokens { const C = t.length + 1; }',
       [])
expect('r02-const-dynamic-ppem', 'tokens { const C = ppem; }',
       ['TH044'])
expect('r02-const-dynamic-ppemcast',
       'tokens { const C = cast<px>(100.funits); }', ['TH044'])
expect('r02-const-dynamic-fncall',
       'fpgm { fn f() -> int { return 1; } } '
       'tokens { const C = f(); }', ['TH044'])
expect('r02-const-dynamic-tapeelem',
       'prep { tape<int, 4> t; } tokens { const C = t[0]; }',
       ['TH044'])
expect('r02-const-dynamic-valvar',
       'val q: int = 3; tokens { const C = q; }', ['TH044'])
# internal operator errors (3.4 table) inside a ConstExpr
expect('r02-internal-unitmul',
       'tokens { const C = 2.funits * 3.funits; }', ['TH104'])
expect('r02-internal-mixadd', 'tokens { const C = 1 + 1.px; }',
       ['TH104'])
expect('r02-internal-boolarith', 'tokens { const C = true + 1; }',
       ['TH104'])
expect('r02-internal-bitunit',
       'tokens { const C = 2.funits & 1.funits; }', ['TH104'])
expect('r02-internal-shiftunit',
       'tokens { const C = 2.funits << 1; }', ['TH104'])
expect('r02-internal-cmp-mismatch',
       'tokens { const C = 1.funits == 1.px; }', ['TH023'])
expect('r02-internal-cmp-zero-form',
       'tokens { const C = 1.funits == 0; }', [])
expect('r02-internal-cmp-zero-expr',
       'tokens { const C = 1.funits == (1 - 1); }', ['TH038'])
expect('r02-internal-cmp-boolord',
       'tokens { const C = true < false; }', ['TH023'])
expect('r02-internal-unary-bool', 'tokens { const C = -true; }',
       ['TH024'])
expect('r02-internal-unary-notint', 'tokens { const C = !1; }',
       ['TH024'])
expect('r02-internal-unary-tildeunit',
       'tokens { const C = ~1.funits; }', ['TH024'])
expect('r02-internal-cast-bad',
       'tokens { const C = cast<frames>(1.px); }', ['TH104'])
expect('r02-internal-cast-unknown',
       'tokens { const C = cast<foo>(1); }', ['TH051'])
expect('r02-internal-member',
       'prep { tape<int, 4> t; } tokens { const C = t.foo; }',
       ['TH059'])
# folding errors
expect('r02-fold-div0', 'tokens { const C = 1 / 0; }', ['TH106'])
expect('r02-fold-divmin', 'tokens { const C = -2147483648 / -1; }',
       ['TH106'])
expect('r02-fold-modmin', 'tokens { const C = -2147483648 % -1; }',
       [])
expect('r02-fold-shift', 'tokens { const C = 1 << 32; }', ['TH061'])
expect('r02-fold-overflow',
       'tokens { const C = 2000000000 + 2000000000; }', ['TH049'])
expect('r02-fold-cast-px-overflow',
       'tokens { const C = cast<px>(33554432); }', ['TH049'])
expect('r02-fold-shortcircuit',
       'tokens { const C = false && (1 / 0 == 0); }', ['TH106'])

# ===== rows 3-5: metrics advance / lsb / rsb
expect_val('r03-advance-expr',
           GA + ' metrics("A") { advance = 500.funits * 2; }',
           lambda r: r.metrics['A']['advance'] == 1000)
expect_val('r03-advance-tokensval',
           'tokens { val W = 1000.funits; } ' + GA +
           ' metrics("A") { advance = Tokens.W; }',
           lambda r: r.metrics['A']['advance'] == 1000)
expect('r03-advance-dynamic',
       'prep { var q: funits = 1.funits; } ' + GA +
       ' metrics("A") { advance = q; }', ['TH044'])
expect('r03-advance-type', GA + ' metrics("A") { advance = 1000; }',
       ['TH104'])
expect('r03-advance-range-hi',
       GA + ' metrics("A") { advance = 65536.funits; }', ['TH063'])
expect('r03-advance-range-neg',
       GA + ' metrics("A") { advance = -1.funits; }', ['TH063'])
expect('r03-advance-internal',
       GA + ' metrics("A") { advance = 2.funits * 3.funits; }',
       ['TH104'])
expect('r04-lsb-range',
       GA + ' metrics("A") { advance = 1000.funits; '
       'lsb = 32768.funits; }', ['TH063'])
expect('r04-lsb-dynamic',
       'prep { var q: funits = 1.funits; } ' + GA +
       ' metrics("A") { advance = 1000.funits; lsb = q; }', ['TH044'])
expect('r05-rsb-range',
       GA + ' metrics("A") { advance = 1000.funits; '
       'rsb = -32769.funits; }', ['TH063'])
expect('r05-rsb-type',
       GA + ' metrics("A") { advance = 1000.funits; rsb = 1.px; }',
       ['TH104'])

# ===== row 6: kerning pair
expect_val('r06-kerning-ok',
           GA + ' ' + GB +
           ' kerning { pair("A","B") => -50.funits; }',
           lambda r: r.kerning == [('A', 'B', -50)])
expect_val('r06-kerning-tokensval',
           'tokens { val W = 50.funits; } ' + GA + ' ' + GB +
           ' kerning { pair("A","B") => Tokens.W; }',
           lambda r: r.kerning == [('A', 'B', 50)])
expect('r06-kerning-dynamic',
       'prep { var q: funits = 1.funits; } ' + GA + ' ' + GB +
       ' kerning { pair("A","B") => q; }', ['TH044'])
expect('r06-kerning-type',
       GA + ' ' + GB + ' kerning { pair("A","B") => 1.px; }',
       ['TH104'])
expect('r06-kerning-range',
       GA + ' ' + GB + ' kerning { pair("A","B") => 32768.funits; }',
       ['TH063'])

# ===== row 7: compose @(x, y)  (TH041)
expect('r07-compose-expr',
       GB + ' glyph("A") { compose("B" @(5.funits * 2, 0)); }', [])
expect('r07-compose-tokensval',
       'tokens { val W = 10.funits; } ' + GB +
       ' glyph("A") { compose("B" @(Tokens.W, 0.funits)); }', [])
expect('r07-compose-dynamic',
       'prep { var q: funits = 1.funits; } ' + GB +
       ' glyph("A") { compose("B" @(q, 0)); }', ['TH041'])
expect('r07-compose-dynamic-ppem',
       GB + ' glyph("A") { compose("B" @(cast<funits>(ppem), 0)); }',
       ['TH041'])
expect('r07-compose-type',
       GB + ' glyph("A") { compose("B" @(1.px, 0)); }', ['TH104'])
expect('r07-compose-range',
       GB + ' glyph("A") { compose("B" @(32768.funits, 0)); }',
       ['TH063'])
expect('r07-compose-internal',
       GB + ' glyph("A") { compose("B" @(2.funits * 3.funits, 0)); }',
       ['TH104'])
expect('r07-compose-geo-context',
       GB + ' glyph("A") { compose("B" @(Baseline, 0)); }', ['TH032'])

# ===== row 8: tape<T, N> length
expect_val('r08-tape-expr', 'prep { tape<int, 2 + 2> t; }',
           lambda r: r.resource.get('storage') == 5)
expect('r08-tape-constref',
       'tokens { const N = 4; } prep { tape<int, Tokens.N> t; }', [])
expect('r08-tape-length-of',
       'prep { tape<int, 4> a; tape<int, a.length> b; }', [])
expect('r08-tape-cast', 'prep { tape<int, cast<int>(4.funits)> t; }',
       [])
expect('r08-tape-dynamic',
       'prep { var q: int = 4; tape<int, q> t; }', ['TH044'])
expect('r08-tape-dynamic-valvar',
       'val q: int = 4; prep { tape<int, q> t; }', ['TH044'])
expect('r08-tape-dynamic-ppem', 'prep { tape<int, ppem> t; }',
       ['TH044'])
expect('r08-tape-dynamic-cast',
       'prep { tape<int, cast<int>(cast<px>(4.funits))> t; }',
       ['TH044'])
expect('r08-tape-type', 'prep { tape<int, 4.funits> t; }', ['TH104'])
expect('r08-tape-range-zero', 'prep { tape<int, 0> t; }', ['TH031'])
expect('r08-tape-range-neg', 'prep { tape<int, -1> t; }', ['TH031'])
expect('r08-tape-range-big', 'prep { tape<int, 65535> t; }',
       ['TH031'])
expect('r08-tape-internal',
       'prep { tape<int, 2.funits * 2.funits> t; }', ['TH104'])
expect('r08-tape-self-length', 'prep { tape<int, t.length> t; }',
       ['TH010'])  # compiler103
expect('r08-tape-forward-length',
       'prep { tape<int, a.length> b; tape<int, 4> a; }', ['TH010'])  # compiler103

# ===== row 9: Contour[expr]
CONT = 'Contour[%s].Extremes.Top.AlignToGrid(); '
expect('r09-contour-expr',
       'glyph("A") { ' + (CONT % '1 - 1') + AL + ' }', [])
expect('r09-contour-length',
       'prep { tape<int, 1> t; } glyph("A") { ' +
       (CONT % 't.length - 1') + AL + ' }', [])
expect('r09-contour-top-tape-length',
       'tape<int, 1> t; glyph("A") { ' + (CONT % 't.length - 1') +
       AL + ' }', [])
expect('r09-contour-dynamic',
       'glyph("A") { var q: int = 0; ' + (CONT % 'q') + AL + ' }',
       ['TH044'])
expect('r09-contour-type',
       'glyph("A") { ' + (CONT % '0.funits') + AL + ' }', ['TH104'])
expect('r09-contour-range',
       'glyph("A") { ' + (CONT % '1') + AL + ' }', ['TH108'])
expect('r09-contour-range-neg',
       'glyph("A") { ' + (CONT % '-1') + AL + ' }', ['TH108'])

# ===== row 10: raw_pt(expr)  (no range diagnostic)
RAW = 'unsafe(RawPoints) glyph("A") { raw_pt(%s).AlignToGrid(); ' + AL + ' }'
expect('r10-raw-expr', RAW % '1 + 1', [])
expect('r10-raw-length',
       'prep { tape<int, 2> t; } ' + (RAW % 't.length'), [])
expect('r10-raw-dynamic',
       'unsafe(RawPoints) glyph("A") { var q: int = 0; '
       'raw_pt(q).AlignToGrid(); ' + AL + ' }', ['TH044'])
expect('r10-raw-type', RAW % '0.funits', ['TH104'])
expect('r10-raw-range-nodiag', RAW % '9999', [])

# ===== row 11: when displacement (px)
WHEN = ('glyph("A") { ' + AL +
        ' when (ppem) { in 9..24 => Baseline.ShiftY(%s); } }')
expect('r11-when-expr', WHEN % '0.5.px + 0.5.px', [])
expect('r11-when-tokensconst',
       'tokens { const P = 1.px; } ' + (WHEN % 'Tokens.P'), [])
expect('r11-when-length',
       'glyph("A") { tape<int, 1> t; ' + AL +
       ' when (ppem) { in 9..24 => '
       'Baseline.ShiftY(cast<px>(t.length - 1)); } }', [])
expect('r11-when-dynamic',
       'glyph("A") { var q: px = 1.px; ' + AL +
       ' when (ppem) { in 9..24 => Baseline.ShiftY(q); } }',
       ['TH044'])
expect('r11-when-dynamic-ppemcast', WHEN % 'cast<px>(100.funits)',
       ['TH044'])
expect('r11-when-dynamic-tokensval',
       'tokens { val W = 100.funits; } ' + (WHEN % 'Tokens.W'),
       ['TH044'])
expect('r11-when-type', WHEN % '1.funits', ['TH104'])
expect('r11-when-internal', WHEN % '1.px * 2.px', ['TH104'])

# ===== rows 12-14: stab interval / inject / displacement
STAB = ('unsafe(AllowCorruptor) glyph("A") { ' + AL +
        ' stab { %s } }')
expect('r12-interval-expr', STAB % 'interval = 1.frames + 1.frames;',
       [])
expect('r12-interval-dynamic',
       'unsafe(AllowCorruptor) glyph("A") { var q: frames = 2.frames; '
       + AL + ' stab { interval = q; } }', ['TH044'])
expect('r12-interval-type', STAB % 'interval = 2;', ['TH104'])
expect('r12-interval-range-zero', STAB % 'interval = 0.frames;',
       ['TH052'])
expect('r12-interval-range-neg', STAB % 'interval = -1.frames;',
       ['TH052'])
expect('r13-inject-expr',
       STAB % 'interval = 2.frames; inject_bytecode_glitch = 1 > 2;',
       [])
expect('r13-inject-dynamic',
       'unsafe(AllowCorruptor) glyph("A") { var q: bool = false; ' +
       AL + ' stab { interval = 2.frames; '
       'inject_bytecode_glitch = q; } }', ['TH044'])
expect('r13-inject-type',
       STAB % 'interval = 2.frames; inject_bytecode_glitch = 1;',
       ['TH104'])
expect('r13-inject-true-noflag',
       STAB % 'interval = 2.frames; inject_bytecode_glitch = true;',
       ['TH048'])
DISP = ('interval = 2.frames; displacement { default = %s; }')
expect('r14-disp-ok', STAB % (DISP % '1.px'), [])
expect('r14-disp-dynamic',
       'unsafe(AllowCorruptor) glyph("A") { var q: px = 1.px; ' + AL +
       ' stab { interval = 2.frames; displacement { default = q; } } }',
       ['TH044'])
expect('r14-disp-type', STAB % (DISP % '1.funits'), ['TH104'])
EXC = ('interval = 2.frames; displacement { default = 0.px; '
       'exceptions = { Baseline => %s }; }')
expect('r14-exc-ok', STAB % (EXC % '1.px'), [])
expect('r14-exc-dynamic',
       'unsafe(AllowCorruptor) glyph("A") { var q: px = 1.px; ' + AL +
       ' stab { interval = 2.frames; displacement { default = 0.px; '
       'exceptions = { Baseline => q }; } } }', ['TH044'])
expect('r14-exc-type', STAB % (EXC % '1.funits'), ['TH104'])
expect('r14-exc-internal', STAB % (EXC % '1.px * 2.px'), ['TH104'])

# ===== zero-polymorphic form vs computed zero (3.4.3 E14)
expect('zero-form-compose',
       GB + ' glyph("A") { compose("B" @(-0, (0))); }', [])
expect('zero-form-metrics',
       GA + ' metrics("A") { advance = 0; }', [])
expect('zero-form-when', WHEN % '0', [])
expect('zero-form-stab-interval', STAB % 'interval = 0;', ['TH052'])
expect('zero-expr-compose',
       GB + ' glyph("A") { compose("B" @(1 - 1, 0.funits)); }',
       ['TH104'])
expect('zero-expr-metrics',
       GA + ' metrics("A") { advance = 1 - 1; }', ['TH104'])
expect('zero-expr-when', WHEN % '1 - 1', ['TH104'])
expect('zero-constref-compose',
       'tokens { const Z = 0; } ' + GB +
       ' glyph("A") { compose("B" @(Tokens.Z, 0.funits)); }',
       ['TH104'])
expect('zero-assign-unit', 'prep { var y: funits = 0; }', ['TH104'])

# ===== priority: context > internal > constancy > type > range
expect('prec-context-geo',
       GA + ' metrics("A") { advance = Baseline; }', ['TH022'])
expect('prec-internal-over-constancy',
       'prep { var q: funits = 1.funits; } ' + GA +
       ' metrics("A") { advance = q + 1.px; }', ['TH104'])
expect('prec-internal-fnret',
       'fpgm { fn f() -> funits { return 1.funits; } } '
       'tokens { const C = f() + 1.px; }', ['TH104'])
expect('prec-internal-tapeelem',
       'prep { tape<funits, 2> t; } '
       'tokens { const C = t[0] + 1.px; }', ['TH104'])
expect('prec-fold-over-constancy',
       'prep { var q: funits = 1.funits; } ' + GA +
       ' metrics("A") { advance = q + (1.funits / 0); }', ['TH106'])
expect('prec-undeclared-over-constancy',
       GA + ' metrics("A") { advance = foo; }', ['TH010'])
expect('prec-undeclared-fn',
       GA + ' metrics("A") { advance = foo(); }', ['TH057'])
expect('prec-constancy-over-type',
       'prep { var q: px = 1.px; } ' + GA +
       ' metrics("A") { advance = q; }', ['TH044'])
expect('prec-type-over-range',
       GA + ' metrics("A") { advance = 70000.px; }', ['TH104'])

# ===== diagnostic table (7.1) + general type inference reach
expect('diag-reserved', 'prep { var glyph = 1; }', ['TH001'])
expect('diag-protected-decl', 'prep { var Width = 1; }', ['TH011'])
expect('diag-unknown-type', 'prep { var y: foo = 1; }', ['TH051'])
expect('diag-void-type', 'prep { var y: void = 1; }', ['TH051'])
expect('diag-tape-annotation', 'prep { var y: tape<int, 2> = 1; }',
       ['TH104'])
expect('diag-tape-value',
       'prep { tape<int, 2> t; var y = t; }', ['TH104'])
expect('diag-binary-table', 'prep { var y = 2.funits * 3.funits; }',
       ['TH104'])
expect('diag-comparison', 'prep { var y: bool = true == 0; }',
       ['TH023'])
expect('diag-zero-comparison',
       'prep { var y: bool = 1.funits == (1 - 1); }', ['TH038'])
expect('diag-unary', 'prep { var y = !1; }', ['TH024'])
expect('diag-condition', 'prep { if (1) { } }', ['TH107'])
expect('diag-condition-void',
       'fpgm { fn f() { } } prep { if (f()) { } }', ['TH107'])
expect('diag-return-type',
       'fpgm { fn f() -> int { return 1.px; } }', ['TH017'])
expect('diag-return-void-value',
       'fpgm { fn f() { return 1; } }', ['TH021'])
expect('diag-return-no-value',
       'fpgm { fn f() -> int { return; } }', ['TH021'])
# inference: declared type is recovered from the initializer and
# then enforced on later assignment / argument / return
expect('infer-decl-arith',
       'prep { var y = 2.funits * 3; var z: funits = y; }', [])
expect('infer-decl-div-unit',
       'prep { var y = 6.funits / 2.funits; var z: int = y; }', [])
expect('infer-decl-mod-unit-int',
       'prep { var y: funits = 5.funits % 2; }', [])
expect('infer-decl-cmp', 'prep { var y = 1 < 2; var z: bool = y; }',
       [])
expect('infer-decl-cast',
       'prep { var y = cast<px>(2); var z: px = y; }', [])
expect('infer-fn-return',
       'fpgm { fn f() -> px { return 1.px; } } '
       'prep { var y = f(); var z: px = y; }', [])
expect('infer-param',
       'fpgm { fn f(x: px) -> px { return x + 1.px; } } '
       'prep { var y: px = f(1.px); }', [])
expect('infer-arg-type',
       'fpgm { fn f(x: px) -> px { return x; } } '
       'prep { var y: px = f(1.funits); }', ['TH104'])
expect('infer-tape-elem',
       'prep { tape<px, 2> t; var y: px = t[0]; }', [])
expect('infer-tape-elem-bad',
       'prep { tape<px, 2> t; var y: funits = t[0]; }', ['TH104'])
expect('infer-tokens-val-px',
       'tokens { val W = 100.funits; } prep { var y: px = Tokens.W; }',
       [])
expect('infer-tokens-const',
       'tokens { const W = 100.funits; } '
       'prep { var y: funits = Tokens.W; }', [])
expect('infer-assign-type',
       'prep { var y: funits = 1.px; }', ['TH104'])
# compound assignment: base op in table + result type == LHS (7.1)
expect('compound-mul-int',
       'prep { var y: funits = 1.funits; y *= 2; }', [])
expect('compound-mul-unit',
       'prep { var y: funits = 1.funits; y *= 2.funits; }', ['TH104'])
expect('compound-add-unit',
       'prep { var y: funits = 1.funits; y += 1.funits; }', [])
expect('compound-add-int',
       'prep { var y: funits = 1.funits; y += 1; }', ['TH104'])
expect('compound-div-unit',
       'prep { var y: funits = 4.funits; y /= 2.funits; }', ['TH104'])
expect('compound-mod-int',
       'prep { var y: funits = 5.funits; y %= 2; }', [])
expect('compound-shift-int',
       'prep { var y: int = 1; y <<= 2; }', [])
expect('compound-shift-unit',
       'prep { var y: funits = 1.funits; y <<= 1; }', ['TH104'])
expect('compound-bit-bool',
       'prep { var y: bool = true; y &= false; }', ['TH104'])
expect('compound-tape-mul-int',
       'prep { tape<funits, 2> t; t[0] *= 2; }', [])
expect('compound-tape-mul-unit',
       'prep { tape<funits, 2> t; t[0] *= 2.funits; }', ['TH104'])

# Former residuals, now asserted (ref6-residual-fix):
expect('residual-sibling-tape-length-th010',
       'glyph("A") { ' + AL +
       ' compute { tape<int, 4> t; } '
       'compute { tape<int, t.length> u; } }', ['TH010'], A)
expect('residual-unannotated-var-internal-th104',
       'prep { var q = 1.funits; } ' + GA +
       ' metrics("A") { advance = q + 1.px; }', ['TH104'], A)
expect('residual-tokens-const-length-design',
       'tokens { const N = 4; } '
       'prep { tape<int, Tokens.N> t; } ' + GA +
       ' metrics("A") { advance = cast<funits>(t.length); }',
       ['TH201'], A)

print(f'{total - len(fails)}/{total} PASS')
sys.exit(1 if fails else 0)
