#!/usr/bin/env python3
"""F05 residuals, through compile_source only (single entry).

1. No geo_used gate (spec 5.3): a contoured simple glyph with no
   geometric op at all is TH002; only glyph-declaration
   unsafe(IgnoreDof) exempts it.
2. Contour-count-0 raw_pt geometric op is TH069 (spec 5.3/7.1),
   with TH032/TH056/TH014 > TH069 > TH007.
3. InterpolateBetween raw_pt target axis is the common
   constrained axis of its references (spec 3.6.1(3)): one or
   both axes, TH055 on empty common set, chains in dependency
   order, IP emitted on exactly the resolved axes.

Reference-model scope; NOT added to the acceptance 31.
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
    print(('PASS' if ok else 'FAIL'), name, 'got=', r.codes,
          'want=', want)
    if not ok:
        fails.append(name)
    return r

def case(name, ok, detail=''):
    global total
    total += 1
    print(('PASS' if ok else 'FAIL'), name, detail)
    if not ok:
        fails.append(name)

E = {'A': []}
TWO = [[(100, 0, 1), (900, 0, 1), (900, 1400, 1), (100, 1400, 1)],
       [(1100, 0, 1), (1500, 0, 1), (1500, 700, 1), (1100, 700, 1)]]

# ---- 1. geo_used gate removed ----
expect('gate-empty', 'glyph("A") {}', ['TH002'])
expect('gate-compute-only',
       'glyph("A") { compute { var x = 1; } }', ['TH002'])
expect('gate-var-only', 'glyph("A") { var x = 1; }', ['TH002'])
expect('gate-block-ignoredof-empty',
       'glyph("A") { unsafe(IgnoreDof) { } }', ['TH002'])
expect('gate-block-ignoredof-x-only',
       'glyph("A") { unsafe(IgnoreDof) {'
       ' VerticalPair.Leftmost.AlignToGrid(); } }', ['TH002'])
expect('gate-decl-ignoredof-empty',
       'unsafe(IgnoreDof) glyph("A") {}', [])
expect('gate-decl-ignoredof-compute',
       'unsafe(IgnoreDof) glyph("A") { compute { var x = 1; } }', [])
expect('gate-asm-only-no-touch',
       'unsafe(AllowStackGlitch) glyph("A") {'
       ' asm { PUSHB[0] 1; POP[]; } }', ['TH002'])
expect('gate-two-contour-empty', 'glyph("A") {}', ['TH002'],
       contours={'A': TWO})
expect('gate-preserve-empty',
       '[PreserveNativeOutlines] glyph("A") {}', ['TH002'])
expect('gate-notdef-explicit-empty', 'glyph(".notdef") {}',
       ['TH002'])
expect('gate-composite-exempt',
       'unsafe(IgnoreDof) glyph("B") {}'
       ' glyph("A") { compose("B" @(0,0)); }', [])
expect('gate-selector-failure-first',
       'glyph("A") { Foo.Bar.AlignToGrid(); }', ['TH004'])

# ---- 2. contour-count-0 raw_pt TH069 ----
expect('th069-raw-align',
       'unsafe(RawPoints) glyph("A") { raw_pt(0).AlignToGrid(); }',
       ['TH069'], contours=E)
expect('th069-raw-align-noflag-beats-th007',
       'glyph("A") { raw_pt(0).AlignToGrid(); }', ['TH069'],
       contours=E)
expect('th069-raw-shift',
       'unsafe(RawPoints) glyph("A") { raw_pt(0).ShiftX(1.px); }',
       ['TH069'], contours=E)
expect('th069-raw-touch',
       'unsafe(RawPoints) glyph("A") { raw_pt(0).Touch(); }',
       ['TH069'], contours=E)
expect('th069-raw-interp',
       'unsafe(RawPoints) glyph("A") {'
       ' raw_pt(0).InterpolateBetween(raw_pt(1), raw_pt(2)); }',
       ['TH069'], contours=E)
expect('th069-raw-alias',
       'unsafe(RawPoints) glyph("A") { val p = raw_pt(0);'
       ' p.AlignToGrid(); }', ['TH069'], contours=E)
expect('th069-raw-alias-noflag',
       'glyph("A") { val p = raw_pt(0); p.AlignToGrid(); }',
       ['TH069'], contours=E)
expect('th069-raw-unsafe-block',
       'glyph("A") { unsafe(RawPoints) {'
       ' raw_pt(0).AlignToGrid(); } }', ['TH069'], contours=E)
expect('th069-bare-raw-not-side-effect',
       'unsafe(RawPoints) glyph("A") { raw_pt(0); }', ['TH027'],
       contours=E)
expect('th069-compute-static-th056-first',
       'glyph("A") { compute { unsafe(RawPoints) {'
       ' raw_pt(0).AlignToGrid(); } } }', ['TH056'], contours=E)
expect('th069-control-static-th056-first',
       'unsafe(RawPoints) glyph("A") { if (true) {'
       ' raw_pt(0).AlignToGrid(); } }', ['TH056'], contours=E)
expect('th069-when-static-th014-first',
       'unsafe(RawPoints) glyph("A") { when (ppem) {'
       ' in 9..24 => raw_pt(0).AlignToGrid(); } }', ['TH014'],
       contours=E)
expect('th069-when-shift',
       'unsafe(RawPoints) glyph("A") { when (ppem) {'
       ' in 9..24 => raw_pt(0).ShiftX(1.px); } }', ['TH069'],
       contours=E)
expect('th069-composite-raw-th032',
       'glyph("B") {} unsafe(RawPoints) glyph("A") {'
       ' compose("B" @(0,0)); raw_pt(0).AlignToGrid(); }',
       ['TH032'], contours={'A': [], 'B': []})
expect('th069-composite-compute-legal',
       'glyph("B") {} glyph("A") { compose("B" @(0,0));'
       ' compute { var x = 1; } }', [],
       contours={'A': [], 'B': []})
expect('th069-selector-th004',
       'glyph("A") { Baseline.AlignToGrid(); }', ['TH004'],
       contours=E)
expect('th069-empty-body-ok', 'glyph("A") {}', [], contours=E)
expect('th069-compute',
       'glyph("A") { compute { var x = 1; } }', ['TH069'],
       contours=E)

# ---- 3. InterpolateBetween raw_pt axis ----
def ip_frag(axis, r0, r1, target):
    # SVTCA0/1, PUSHB r0, SRP1, PUSHB r1, SRP2, PUSHB 1, SLOOP,
    # PUSHB target, IP
    return bytes([0x00 if axis == 'Y' else 0x01,
                  0xB0, r0, 0x11, 0xB0, r1, 0x12,
                  0xB0, 1, 0x17, 0xB0, target, 0x39])

r = expect('interp-y-only-refs',
           'unsafe(RawPoints) glyph("A") { Baseline.AlignToGrid();'
           ' raw_pt(3).ShiftX(1.px);'
           ' raw_pt(2).InterpolateBetween(raw_pt(0), raw_pt(1)); }',
           [])
case('interp-y-ip-axis',
     ip_frag('Y', 0, 1, 2) in r.bytecode['A']
     and ip_frag('X', 0, 1, 2) not in r.bytecode['A'],
     r.bytecode['A'].hex())
r = expect('interp-x-only-refs',
           'unsafe(RawPoints) glyph("A") { raw_pt(0).ShiftX(1.px);'
           ' raw_pt(1).ShiftX(1.px); raw_pt(3).ShiftY(1.px);'
           ' raw_pt(2).InterpolateBetween(raw_pt(0), raw_pt(1)); }',
           [])
case('interp-x-ip-axis',
     ip_frag('X', 0, 1, 2) in r.bytecode['A']
     and ip_frag('Y', 0, 1, 2) not in r.bytecode['A'],
     r.bytecode['A'].hex())
r = expect('interp-both-axes-refs',
           'unsafe(RawPoints) glyph("A") { raw_pt(0).AlignToGrid();'
           ' raw_pt(1).AlignToGrid();'
           ' raw_pt(2).InterpolateBetween(raw_pt(0), raw_pt(1)); }',
           [])
bc = r.bytecode['A']
case('interp-both-ip-y-then-x',
     ip_frag('Y', 0, 1, 2) in bc and ip_frag('X', 0, 1, 2) in bc
     and bc.index(ip_frag('Y', 0, 1, 2))
     < bc.index(ip_frag('X', 0, 1, 2)), bc.hex())
expect('interp-disjoint-refs-th055',
       'unsafe(RawPoints) glyph("A") { raw_pt(0).ShiftY(1.px);'
       ' raw_pt(1).ShiftX(1.px); raw_pt(3).AlignToGrid();'
       ' raw_pt(2).InterpolateBetween(raw_pt(0), raw_pt(1)); }',
       ['TH055'])
expect('interp-unconstrained-refs-th055',
       'unsafe(RawPoints) glyph("A") { raw_pt(3).AlignToGrid();'
       ' raw_pt(2).InterpolateBetween(raw_pt(0), raw_pt(1)); }',
       ['TH055'])
expect('interp-intrinsic-top-y',
       'unsafe(RawPoints) glyph("A") { Baseline.AlignToGrid();'
       ' raw_pt(3).ShiftX(1.px);'
       ' Contour[0].Extremes.Top.InterpolateBetween('
       'raw_pt(0), raw_pt(1)); }', [])
expect('interp-intrinsic-top-x-refs-th055',
       'unsafe(RawPoints) glyph("A") { raw_pt(0).ShiftX(1.px);'
       ' raw_pt(1).ShiftX(1.px); raw_pt(3).ShiftY(1.px);'
       ' Contour[0].Extremes.Top.InterpolateBetween('
       'raw_pt(0), raw_pt(1)); }', ['TH055'])
r = expect('interp-chain-reversed-source',
           'unsafe(RawPoints) glyph("A") { Baseline.AlignToGrid();'
           ' raw_pt(3).ShiftX(1.px);'
           ' raw_pt(3).InterpolateBetween(raw_pt(2), raw_pt(0));'
           ' raw_pt(2).InterpolateBetween(raw_pt(0), raw_pt(1)); }',
           [])
# pt3 ShiftX + interp Y: no conflict; IP order is dependency
# order (target 2 before target 3) despite reversed source.
bc = r.bytecode['A']
case('interp-chain-ip-order',
     ip_frag('Y', 0, 1, 2) in bc and ip_frag('Y', 2, 0, 3) in bc
     and bc.index(ip_frag('Y', 0, 1, 2))
     < bc.index(ip_frag('Y', 2, 0, 3)), bc.hex())
expect('interp-cycle-th064',
       'unsafe(RawPoints) glyph("A") { raw_pt(0).AlignToGrid();'
       ' raw_pt(1).InterpolateBetween(raw_pt(2), raw_pt(0));'
       ' raw_pt(2).InterpolateBetween(raw_pt(1), raw_pt(0)); }',
       ['TH064'])
expect('interp-self-ref-th064',
       'unsafe(RawPoints) glyph("A") { Baseline.AlignToGrid();'
       ' raw_pt(3).ShiftX(1.px);'
       ' raw_pt(2).InterpolateBetween(raw_pt(2), raw_pt(1)); }',
       ['TH064'])
expect('interp-same-refs-th068',
       'unsafe(RawPoints) glyph("A") { Baseline.AlignToGrid();'
       ' raw_pt(3).ShiftX(1.px);'
       ' raw_pt(2).InterpolateBetween(raw_pt(0), raw_pt(0)); }',
       ['TH068'])
expect('interp-follower-conflict-th068',
       # pt2 is an SHP follower of the VerticalPair inner edge
       # (X) and references share both axes: TH068 on X.
       'unsafe(RawPoints) glyph("A") { Baseline.AlignToGrid();'
       ' VerticalPair.Leftmost.AlignToGrid();'
       ' raw_pt(2).InterpolateBetween(raw_pt(0), raw_pt(1)); }',
       ['TH068'])
expect('interp-duplicate-th068',
       'unsafe(RawPoints) glyph("A") { raw_pt(0).AlignToGrid();'
       ' raw_pt(1).AlignToGrid();'
       ' raw_pt(2).InterpolateBetween(raw_pt(0), raw_pt(1));'
       ' raw_pt(2).InterpolateBetween(raw_pt(0), raw_pt(1)); }',
       ['TH068'])
expect('interp-shift-same-axis-th062',
       'unsafe(RawPoints) glyph("A") { Baseline.AlignToGrid();'
       ' raw_pt(3).ShiftX(1.px); raw_pt(2).ShiftY(1.px);'
       ' raw_pt(2).InterpolateBetween(raw_pt(0), raw_pt(1)); }',
       ['TH062'])
expect('interp-shift-other-axis-ok',
       'unsafe(RawPoints) glyph("A") { Baseline.AlignToGrid();'
       ' raw_pt(2).ShiftX(1.px);'
       ' raw_pt(2).InterpolateBetween(raw_pt(0), raw_pt(1)); }',
       [])
expect('interp-compute-shift-ref-not-counted',
       'unsafe(RawPoints) glyph("A") { compute {'
       ' raw_pt(0).ShiftY(1.px); raw_pt(1).ShiftY(1.px); }'
       ' raw_pt(3).AlignToGrid();'
       ' raw_pt(2).InterpolateBetween(raw_pt(0), raw_pt(1)); }',
       ['TH055'])
expect('interp-conditional-shift-ref-not-counted',
       'unsafe(RawPoints) glyph("A") { if (true) {'
       ' raw_pt(0).ShiftY(1.px); raw_pt(1).ShiftY(1.px); }'
       ' raw_pt(3).AlignToGrid();'
       ' raw_pt(2).InterpolateBetween(raw_pt(0), raw_pt(1)); }',
       ['TH055'])
expect('interp-unconditional-shift-ref-counted',
       'unsafe(RawPoints) glyph("A") { raw_pt(0).ShiftY(1.px);'
       ' raw_pt(1).ShiftY(1.px); raw_pt(3).ShiftX(1.px);'
       ' raw_pt(2).InterpolateBetween(raw_pt(0), raw_pt(1)); }',
       [])

expect('th069-ignoredof-does-not-exempt',
       'unsafe(IgnoreDof, RawPoints) glyph("A") {'
       ' raw_pt(0).AlignToGrid(); }', ['TH069'], contours=E)
expect('interp-alias-target-and-refs',
       'unsafe(RawPoints) glyph("A") { Baseline.AlignToGrid();'
       ' raw_pt(3).ShiftX(1.px); val t = raw_pt(2);'
       ' val p = raw_pt(0); val q = raw_pt(1);'
       ' t.InterpolateBetween(p, q); }', [])
expect('interp-ignoredof-th055-stands',
       'unsafe(IgnoreDof, RawPoints) glyph("A") {'
       ' raw_pt(2).InterpolateBetween(raw_pt(0), raw_pt(1)); }',
       ['TH055'])

print(f'\n{total - len(fails)}/{total} PASS'
      ' (reference-model scope; acceptance 31 unchanged,'
      ' not counted)')
sys.exit(1 if fails else 0)
