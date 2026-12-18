#!/usr/bin/env python3
"""Strict block scope / shadowing + prep/fpgm TH022 vs TH054.

Spec draft 3.7 strict-scope rules and 5.5.4(2) priority table.
Reference-model scope; does not change acceptance headline.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fullpath import compile_source

fails = []
total = 0

def expect(name, src, want):
    global total
    total += 1
    r = compile_source(src)
    got = r.codes[:1] if want else r.codes
    ok = got == want
    print(('PASS' if ok else 'FAIL'), name, 'got=', r.codes, 'want=', want)
    if not ok:
        fails.append(name)

G = ' VerticalPair.Leftmost.AlignToGrid(); HorizontalBar.Middle.AlignToGrid(); }'

# --- shadowing: TH011 ---
expect('shadow-prep-global-in-if',
       'prep { var x = 1; if (true) { var x = 2; } }', ['TH011'])
expect('shadow-param-in-body',
       'fpgm { fn f(x: int) -> int { var x = 2; return x; } }'
       ' prep { var y = f(1); }', ['TH011'])
expect('dup-same-block', 'prep { var x = 1; var x = 2; }', ['TH011'])
expect('shadow-fn-by-global',
       'fpgm { fn f() -> int { return 1; } } prep { var f = 2; }', ['TH011'])
expect('shadow-global-by-fn',
       'prep { var f = 2; } fpgm { fn f() -> int { return 1; } }', ['TH011'])
expect('shadow-protected', 'prep { var Tokens = 1; }', ['TH011'])
expect('shadow-protected-tape', 'prep { tape<int, 4> Baseline; }', ['TH011'])
expect('param-shadow-global',
       'prep { var g = 1; } fpgm { fn f(g: int) -> int { return g; } }',
       ['TH011'])
expect('param-dup', 'fpgm { fn f(a: int, a: int) -> int { return a; } }',
       ['TH011'])
expect('param-protected',
       'fpgm { fn f(Baseline: int) -> int { return 1; } }', ['TH011'])
expect('shadow-glyph-decl-in-compute',
       'glyph("A") { var x = 1; compute { var x = 2; }' + G, ['TH011'])
expect('self-init-with-outer-th011-first',
       'prep { var x = 1; if (true) { var x = x; } }', ['TH011'])

# --- visibility: TH010 / legal reuse ---
expect('use-after-block',
       'prep { if (true) { var x = 1; } var y = x; }', ['TH010'])
expect('self-init', 'prep { var x = x; }', ['TH010'])
expect('use-before-decl', 'prep { var y = x; var x = 1; }', ['TH010'])
expect('for-var-after-loop',
       'prep { for (var i = 0; i < 3; i += 1) { } var y = i; }', ['TH010'])
expect('undefined-var', 'prep { var y = nosuch; }', ['TH010'])
expect('sibling-reuse-ok',
       'prep { if (true) { var x = 1; } if (true) { var x = 2; } }', [])
expect('for-redecl-ok',
       'prep { for (var i = 0; i < 3; i += 1) { }'
       ' for (var i = 0; i < 3; i += 1) { } }', [])
expect('inner-use-outer-ok',
       'prep { var x = 1; if (true) { var y = x; } }', [])
expect('global-in-fn-ok',
       'prep { var g = 1; } fpgm { fn f() -> int { return g; } }', [])
expect('global-in-fn-before-prep-ok',
       'fpgm { fn f() -> int { return g; } } prep { var g = 1; }', [])
expect('global-in-glyph-ok',
       'prep { var g = 1; } glyph("A") { compute { var y = g; }' + G, [])
expect('top-tape-in-prep-ok', 'tape<int, 2> t; prep { t[0] = 3; }', [])

# --- tape declaration scope: TH045 (geo/unknown take priority) ---
expect('tape-in-if-th045', 'prep { if (true) { tape<int, 4> a; } }',
       ['TH045'])
expect('tape-in-fn-th045',
       'fpgm { fn f() -> int { tape<int, 4> a; return a[0]; } }', ['TH045'])
expect('tape-in-dead-fn-th045',
       'fpgm { fn dead(a: int) -> int { tape<int, 60000> t;'
       ' return a + t[0]; } } prep { var x = 1; }', ['TH045'])
expect('tape-in-compute-ok',
       'glyph("A") { compute { tape<int, 4> a; a[0] = 1; }' + G, [])

# --- geo type annotation priority: TH051 > TH022 > TH054/TH045 ---
expect('prep-var-geo-th022', 'prep { var p: PointRef = raw_pt(0); }', ['TH022'])
expect('prep-val-geo-th022', 'prep { val p: PointRef = raw_pt(0); }',
       ['TH022'])
expect('prep-tape-geo-th022', 'prep { tape<PointRef, 4> a; }', ['TH022'])
expect('fpgm-param-geo-th022',
       'fpgm { fn f(p: PointRef) -> int { return 1; } }', ['TH022'])
expect('fpgm-ret-geo-th022',
       'fpgm { fn f() -> PointRef { return raw_pt(0); } }', ['TH022'])
expect('fpgm-var-geo-th022',
       'fpgm { fn f() -> int { var p: EdgeRef = Baseline; return 1; } }', ['TH022'])
expect('fpgm-tape-geo-th022-over-th045',
       'fpgm { fn f() -> int { tape<PointRef, 4> a; return 1; } }',
       ['TH022'])
expect('top-tape-geo-th022', 'tape<PointRef, 4> a;', ['TH022'])
expect('glyph-var-geo-th054', 'glyph("A") { var p: PointRef = Baseline;' + G,
       ['TH054'])
expect('compute-var-geo-th054',
       'glyph("A") { compute { var p: PointRef = Baseline; }' + G, ['TH054'])
expect('glyph-tape-geo-th054', 'glyph("A") { tape<PointRef, 4> a;' + G,
       ['TH054'])
expect('glyph-val-geo-ok',
       'glyph("A") { val p: EdgeRef = Baseline; p.AlignToGrid();'
       ' VerticalPair.Leftmost.AlignToGrid(); }', [])
expect('prep-unknown-th051-over-th022', 'prep { var p: Foo = 1; }', ['TH051'])
expect('prep-void-th051', 'prep { var p: void = 1; }', ['TH051'])
expect('fpgm-param-unknown-th051',
       'fpgm { fn f(p: Foo) -> int { return 1; } }', ['TH051'])

print(f'\n{total - len(fails)}/{total} PASS'
      ' (reference-model scope; acceptance headline unchanged)')
# asm-internal identifiers / capitalized undeclared names /
# grammar-subset name resolution: closed by test_fail7_e16.py.
sys.exit(1 if fails else 0)
