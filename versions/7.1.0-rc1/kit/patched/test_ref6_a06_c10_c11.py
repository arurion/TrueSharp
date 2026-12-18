#!/usr/bin/env python3
"""Ref6 A06/C10/C11 through the single entry compile_source().

A06: ambiguous extraction TH067 across selector forms and
contexts (pair/edge members, Width/Height, Shift/Touch, when,
stab exceptions, alias/upcast), near-tie resolution, Baseline/
CapHeight union (never TH067), TH004 vs TH067 vs TH071/TH056/
TH032 separation, glyph-order priority, geo.py agreement.
C10: InterpolateBetween predicate table (spec 3.6.1(3)):
Align/Constrain/Touch/unconditional Shift count; conditional
(if/else/while/for/compute/when) Shift does not; self-reference
TH064, degenerate refs TH068, per-axis dependency (cross-axis
is TH055, not TH064), duplicate target TH068, target static
conflict TH068, target Shift TH062 / when legal.
C11: exact repetition is idempotent and emitted once (byte
identical to once: direct/alias, Leftmost/Rightmost single
stem, same CVT token, Touch subsumption, Outer merge only for
the same pair); different constraints TH068; TH068 > TH002 in
the same glyph, glyph declaration order across glyphs.
Modify entry: duplicate emission, IB alias, conditional-Shift
predicate, and dynamic Shift displacement generation (direct
and alias byte-identical; connected in ref6-residual-fix).

Reference-model scope; NOT added to the acceptance 31.
Exit 0 iff all pass.
"""
import os, sys, tempfile
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fullpath import compile_source
import geo

fails = []
total = 0

def expect(name, src, want, contours=None):
    global total
    total += 1
    r = compile_source(src, contours=contours)
    got = r.codes[:1] if want else r.codes
    ok = got == want and (bool(want) == (not r.bytecode or
                                         not any(r.bytecode.values()))
                          if want else True)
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

def eq_bytes(name, src_a, src_b, contours=None):
    ra = compile_source(src_a, contours=contours)
    rb = compile_source(src_b, contours=contours)
    case(name, ra.codes == [] and rb.codes == [] and
         ra.bytecode == rb.bytecode,
         f'codes={ra.codes}/{rb.codes} '
         f'len={ {k: len(v) for k, v in ra.bytecode.items()} }/'
         f'{ {k: len(v) for k, v in rb.bytecode.items()} }')
    return ra

def rect(x0, y0, x1, y1):
    return [(x0, y0, 1), (x1, y0, 1), (x1, y1, 1), (x0, y1, 1)]

STACK = {'A': [rect(100, 0, 300, 600), rect(100, 800, 300, 1400)]}
STACK_NEAR = {'A': [rect(100, 0, 300, 600), rect(102, 800, 302, 1400)]}
TWO = {'A': [rect(100, 0, 300, 1400), rect(700, 0, 900, 1400)]}
AMB = {'A': [rect(100, 400, 900, 600), rect(100, 800, 900, 1000),
             rect(100, 0, 900, 1400)]}
NEAR = {'A': [rect(100, 400, 900, 600), rect(100, 802, 900, 1002),
              rect(100, 0, 900, 1400)]}
TRI = {'A': [[(100, 0, 1), (900, 0, 1), (500, 1400, 1)]]}
TOK = 'tokens { val W = 100.funits; val V = 200.funits; } '
ID = 'unsafe(IgnoreDof) glyph("A") { %s }'

# ================= A06: TH067 single-entry coverage =================
for sel in ('VerticalPair.Leftmost', 'VerticalPair.Rightmost'):
    for suf in ('.AlignToGrid()', '.Outer.AlignToGrid()',
                '.Inner.AlignToGrid()', '.Left.AlignToGrid()',
                '.Right.AlignToGrid()',
                '.Width.ConstrainTo(Tokens.W)',
                '.Outer.ShiftX(1.px)', '.Outer.Touch()'):
        src = (TOK if 'ConstrainTo' in suf else '') + ID % (sel + suf + ';')
        expect(f'A06-stack-{sel.split(".")[1]}{suf}', src,
               ['TH067'], STACK)
    expect(f'A06-stacknear-{sel.split(".")[1]}-resolves',
           ID % (sel + '.AlignToGrid(); Baseline.AlignToGrid();'),
           [], STACK_NEAR)

for name, body in [
        ('pair-align', 'HorizontalBar.Middle.AlignToGrid();'),
        ('bottom-align', 'HorizontalBar.Middle.Bottom.AlignToGrid();'),
        ('top-align', 'HorizontalBar.Middle.Top.AlignToGrid();'),
        ('height-constrain',
         'HorizontalBar.Middle.Height.ConstrainTo(Tokens.W);'),
        ('shift', 'HorizontalBar.Middle.Bottom.ShiftY(1.px);'),
        ('touch', 'HorizontalBar.Middle.Bottom.Touch();'),
        ('when', 'when (ppem) { in 9..24 => '
                 'HorizontalBar.Middle.Bottom.ShiftY(1.px); }'),
        ('alias', 'val e = HorizontalBar.Middle.Bottom; '
                  'e.AlignToGrid();'),
        ('alias-bind-only', 'val e = HorizontalBar.Middle.Bottom;'),
        ('upcast', 'val p: StemPair = HorizontalBar.Middle; '
                   'p.AlignToGrid();'),
        ('stab-exception',
         'stab { interval = 1.frames; displacement { '
         'default = 0.px; exceptions = { '
         'HorizontalBar.Middle.Bottom => 1.px }; } }'),
]:
    flags = 'AllowCorruptor,IgnoreDof' if 'stab' in name else 'IgnoreDof'
    src = (TOK if 'ConstrainTo' in body else '') + \
        f'unsafe({flags}) glyph("A") {{ {body} }}'
    expect(f'A06-middle-{name}-th067', src, ['TH067'], AMB)

expect('A06-middle-near-resolves',
       ID % 'HorizontalBar.Middle.Bottom.AlignToGrid();', [], NEAR)
expect('A06-middle-overlap-wins',
       ID % 'HorizontalBar.Middle.Bottom.AlignToGrid();', [],
       {'A': [rect(100, 0, 900, 1400), rect(100, 400, 900, 600),
              rect(300, 800, 700, 1000)]})
expect('A06-middle-center-wins',
       ID % 'HorizontalBar.Middle.Bottom.AlignToGrid();', [],
       {'A': [rect(100, 0, 900, 1400), rect(100, 500, 900, 700),
              rect(100, 800, 900, 1000)]})
expect('A06-middle-no-candidate-th004',
       ID % 'HorizontalBar.Middle.Bottom.AlignToGrid();',
       ['TH004'], TRI)
expect('A06-baseline-union-not-th067',
       ID % 'Baseline.AlignToGrid();', [], TWO)
expect('A06-capheight-union-not-th067',
       ID % 'CapHeight.AlignToGrid();', [], TWO)
for y, want in ((20, []), (-20, []), (21, ['TH004']),
                (-21, ['TH004'])):
    expect(f'A06-baseline-band-{y}', ID % 'Baseline.AlignToGrid();',
           want, {'A': [rect(100, y, 900, 1400)]})
expect('A06-single-stem-left-right-not-th067',
       'glyph("A") { VerticalPair.Leftmost.AlignToGrid(); '
       'VerticalPair.Rightmost.AlignToGrid(); '
       'Baseline.AlignToGrid(); }', [])
expect('A06-duplicate-contour-th067',
       ID % 'VerticalPair.Leftmost.AlignToGrid();', ['TH067'],
       {'A': [rect(100, 0, 300, 1400), rect(100, 0, 300, 1400)]})
expect('A06-missing-outline-th071-not-th067',
       ID % 'VerticalPair.Leftmost.AlignToGrid();', ['TH071'],
       {'B': STACK['A']})
expect('A06-empty-outline-th004-not-th067',
       ID % 'VerticalPair.Leftmost.AlignToGrid();', ['TH004'],
       {'A': []})
expect('A06-compute-static-th056-first',
       ID % 'compute { HorizontalBar.Middle.Bottom.AlignToGrid(); }',
       ['TH056'], AMB)
expect('A06-control-static-th056-first',
       ID % 'if (true) { HorizontalBar.Middle.Bottom.AlignToGrid(); }',
       ['TH056'], AMB)
expect('A06-composite-th032-first',
       'unsafe(IgnoreDof) glyph("B") {} glyph("A") { '
       'compose("B" @(0,0)); '
       'HorizontalBar.Middle.Bottom.AlignToGrid(); }',
       ['TH032'], {'A': AMB['A'], 'B': []})
expect('A06-for-update-shift-th067',
       ID % 'for (var i = 0; i < 1; '
            'HorizontalBar.Middle.Bottom.ShiftY(1.px)) { }',
       ['TH067'], AMB)
expect('A06-for-update-static-th056',
       ID % 'for (var i = 0; i < 1; Baseline.AlignToGrid()) { }',
       ['TH056'], AMB)
expect('A06-comment-not-diagnosed',
       ID % '/* HorizontalBar.Middle.Bottom.AlignToGrid(); */',
       [], AMB)
expect('A06-th067-beats-th002-same-glyph',
       'glyph("A") { HorizontalBar.Middle.Bottom.AlignToGrid(); }',
       ['TH067'], AMB)
expect('A06-th002-first-glyph-beats-th067-second',
       'glyph("A") { VerticalPair.Leftmost.AlignToGrid(); } '
       'glyph("B") { HorizontalBar.Middle.Bottom.AlignToGrid(); }',
       ['TH002'], {'A': [rect(100, 0, 900, 1400)], 'B': AMB['A']})
expect('A06-th067-first-glyph-beats-th002-second',
       'glyph("A") { HorizontalBar.Middle.Bottom.AlignToGrid(); } '
       'glyph("B") { VerticalPair.Leftmost.AlignToGrid(); }',
       ['TH067'], {'A': AMB['A'], 'B': [rect(100, 0, 900, 1400)]})
r = expect('A06-stab-no-candidate-th004',
           'unsafe(AllowCorruptor,IgnoreDof) glyph("A") { stab { '
           'interval = 1.frames; displacement { default = 0.px; '
           'exceptions = { HorizontalBar.Middle.Bottom => 1.px }; '
           '} } }', ['TH004'], TRI)
case('A06-th067-position-at-selector',
     compile_source(ID % 'HorizontalBar.Middle.Bottom.AlignToGrid();',
                    AMB).diagnostics[0].pos ==
     (ID % '').index('{') + 2)

# Independent extractor agreement on the synthetic ties.
def geo_class(contours, which):
    try:
        geo.Glyph(contours).sel_stem(which)
        return 'ok'
    except geo.Ambiguous:
        return 'TH067'
    except geo.Undef:
        return 'TH004'

for name, contours, which, want in [
        ('stack-left', STACK['A'], 'Leftmost', 'TH067'),
        ('stack-right', STACK['A'], 'Rightmost', 'TH067'),
        ('stacknear-left', STACK_NEAR['A'], 'Leftmost', 'ok'),
        ('amb-middle', AMB['A'], 'Middle', 'TH067'),
        ('near-middle', NEAR['A'], 'Middle', 'ok'),
        ('tri-middle', TRI['A'], 'Middle', 'TH004')]:
    case(f'A06-geo-agree-{name}',
         geo_class(contours, which) == want,
         f'geo={geo_class(contours, which)} want={want}')

# ================= C10: InterpolateBetween predicate =================
G = lambda body: f'unsafe(RawPoints) glyph("A") {{ {body} }}'
BASE = 'Baseline.AlignToGrid(); raw_pt(3).ShiftX(1.px); '
IB = 'raw_pt(2).InterpolateBetween(raw_pt(0), raw_pt(1));'

expect('C10-ref-align-follower-counts', G(BASE + IB), [])
expect('C10-ref-constrain-inner-rep-follower',
       TOK + 'unsafe(RawPoints) glyph("A") { '
       'VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); '
       'Baseline.AlignToGrid(); '
       'raw_pt(4).InterpolateBetween(raw_pt(1), raw_pt(2)); }',
       [], TWO)
expect('C10-ref-constrain-outer-rep-follower',
       TOK + 'unsafe(RawPoints) glyph("A") { '
       'VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); '
       'Baseline.AlignToGrid(); '
       'raw_pt(4).InterpolateBetween(raw_pt(0), raw_pt(3)); }',
       [], TWO)
expect('C10-ref-touch-point-counts',
       G('raw_pt(0).Touch(); raw_pt(1).Touch(); '
         'raw_pt(3).AlignToGrid(); ' + IB), [])
expect('C10-ref-touch-edge-counts',
       G('Baseline.Touch(); raw_pt(3).ShiftX(1.px); ' + IB), [])
expect('C10-ref-uncond-shift-edge-counts',
       G('Baseline.ShiftY(1.px); raw_pt(3).ShiftX(1.px); ' + IB), [])
expect('C10-ref-uncond-shift-dynamic-arg-counts',
       G('raw_pt(0).ShiftY(cast<px>(ppem)); raw_pt(1).ShiftY(1.px); '
         'raw_pt(3).ShiftX(1.px); ' + IB), [])
expect('C10-ref-uncond-shift-unsafe-counts',
       G('unsafe { raw_pt(0).ShiftY(1.px); raw_pt(1).ShiftY(1.px); } '
         'raw_pt(3).ShiftX(1.px); ' + IB), [])
expect('C10-ref-shift-after-ib-counts',
       G(IB + ' raw_pt(0).ShiftY(1.px); raw_pt(1).ShiftY(1.px); '
         'raw_pt(3).ShiftX(1.px);'), [])
expect('C10-ref-align-after-ib-counts',
       G(IB + ' Baseline.AlignToGrid(); raw_pt(3).ShiftX(1.px);'),
       [])

for name, cond in [
        ('if', 'if (true) { raw_pt(0).ShiftY(1.px); '
               'raw_pt(1).ShiftY(1.px); }'),
        ('else', 'if (false) { } else { raw_pt(0).ShiftY(1.px); '
                 'raw_pt(1).ShiftY(1.px); }'),
        ('while', 'while (false) { raw_pt(0).ShiftY(1.px); '
                  'raw_pt(1).ShiftY(1.px); }'),
        ('for', 'for (var i = 0; i < 1; i = i + 1) { '
                'raw_pt(0).ShiftY(1.px); raw_pt(1).ShiftY(1.px); }'),
        ('compute', 'compute { raw_pt(0).ShiftY(1.px); '
                    'raw_pt(1).ShiftY(1.px); }'),
        ('compute-if', 'compute { if (true) { raw_pt(0).ShiftY(1.px); '
                       'raw_pt(1).ShiftY(1.px); } }'),
        ('nested-unsafe-in-if',
         'if (true) { unsafe(RawPoints) { raw_pt(0).ShiftY(1.px); '
         'raw_pt(1).ShiftY(1.px); } }'),
        ('when', 'when (ppem) { in 9..24 => raw_pt(0).ShiftY(1.px); } '
                 'when (ppem) { in 9..24 => raw_pt(1).ShiftY(1.px); }'),
        ('edge-conditional', 'if (true) { Baseline.ShiftY(1.px); }'),
        ('one-side-only',
         'if (true) { raw_pt(0).ShiftY(1.px); } raw_pt(1).ShiftY(1.px);'),
]:
    expect(f'C10-cond-shift-{name}-th055',
           G(cond + ' raw_pt(3).AlignToGrid(); ' + IB), ['TH055'])
expect('C10-cond-shift-for-update-th055',
       G('for (var i = 0; i < 1; raw_pt(0).ShiftY(1.px)) { '
         'raw_pt(1).ShiftY(1.px); } raw_pt(3).AlignToGrid(); ' + IB),
       ['TH055'])
expect('C10-target-shift-for-update-th062',
       G(BASE + 'for (var i = 0; i < 1; raw_pt(2).ShiftY(1.px)) { }'
         + IB), ['TH062'])
expect('C10-stab-displacement-ref-not-counted',
       'unsafe(RawPoints, AllowCorruptor) glyph("A") { '
       'raw_pt(3).AlignToGrid(); stab { interval = 1.frames; '
       'displacement { default = 0.px; exceptions = { '
       'raw_pt(0) => 1.px, raw_pt(1) => 1.px }; } } ' + IB + ' }',
       ['TH055'])
expect('C10-cond-plus-uncond-counts',
       G('if (true) { raw_pt(0).ShiftY(1.px); } '
         'raw_pt(0).ShiftY(1.px); raw_pt(1).ShiftY(1.px); '
         'raw_pt(3).ShiftX(1.px); ' + IB), [])

for name, sh, want in [
        ('uncond', 'raw_pt(2).ShiftY(1.px);', ['TH062']),
        ('conditional', 'if (true) { raw_pt(2).ShiftY(1.px); }',
         ['TH062']),
        ('compute', 'compute { raw_pt(2).ShiftY(1.px); }', ['TH062']),
        ('when-legal-post-ip',
         'when (ppem) { in 9..24 => raw_pt(2).ShiftY(1.px); }', []),
        ('other-axis', 'raw_pt(2).ShiftX(1.px);', []),
]:
    expect(f'C10-target-shift-{name}', G(BASE + sh + IB), want)

for name, ib, want in [
        ('self-p1', 'raw_pt(2).InterpolateBetween(raw_pt(2), raw_pt(1));',
         ['TH064']),
        ('self-p2', 'raw_pt(2).InterpolateBetween(raw_pt(0), raw_pt(2));',
         ['TH064']),
        ('self-both-degenerate-first',
         'raw_pt(2).InterpolateBetween(raw_pt(2), raw_pt(2));',
         ['TH068']),
        ('self-alias',
         'val t = raw_pt(2); t.InterpolateBetween(raw_pt(0), t);',
         ['TH064']),
        ('same-refs', 'raw_pt(2).InterpolateBetween(raw_pt(0), raw_pt(0));',
         ['TH068']),
        ('same-refs-alias',
         'val q = raw_pt(0); raw_pt(2).InterpolateBetween(raw_pt(0), q);',
         ['TH068']),
        ('3-cycle',
         'raw_pt(1).InterpolateBetween(raw_pt(2), raw_pt(0)); '
         'raw_pt(2).InterpolateBetween(raw_pt(3), raw_pt(0)); '
         'raw_pt(3).InterpolateBetween(raw_pt(1), raw_pt(0));',
         ['TH064']),
        ('duplicate-identical', IB + IB, ['TH068']),
        ('duplicate-diff-refs',
         IB + 'raw_pt(2).InterpolateBetween(raw_pt(1), raw_pt(0));',
         ['TH068']),
]:
    expect(f'C10-{name}', G(BASE + ib), want)
expect('C10-same-refs-unconstrained-th068',
       G('raw_pt(3).AlignToGrid(); '
         'raw_pt(2).InterpolateBetween(raw_pt(0), raw_pt(0));'),
       ['TH068'])
expect('C10-self-unconstrained-th064',
       G('raw_pt(3).AlignToGrid(); '
         'raw_pt(2).InterpolateBetween(raw_pt(2), raw_pt(1));'),
       ['TH064'])
expect('C10-raw-cycle-unconstrained-ref-th064',
       'unsafe(RawPoints) glyph("A") { Baseline.AlignToGrid(); '
       'raw_pt(0).ShiftX(0.px); '
       'raw_pt(2).InterpolateBetween(raw_pt(3), raw_pt(1)); '
       'raw_pt(3).InterpolateBetween(raw_pt(2), raw_pt(1)); }',
       ['TH064'])
expect('C10-cross-axis-dependency-th055-not-th064',
       'unsafe(RawPoints) glyph("A") { Baseline.AlignToGrid(); '
       'raw_pt(6).ShiftX(1.px); '
       'raw_pt(2).InterpolateBetween(raw_pt(0), raw_pt(4)); '
       'Contour[1].Extremes.Left.InterpolateBetween(raw_pt(2), '
       'raw_pt(6)); }', ['TH055'], TWO)
expect('C10-chain-axis-mismatch-th055',
       'unsafe(RawPoints) glyph("A") { Baseline.AlignToGrid(); '
       'raw_pt(1).ShiftY(1.px); raw_pt(6).ShiftX(1.px); '
       'raw_pt(7).ShiftX(1.px); '
       'raw_pt(2).InterpolateBetween(raw_pt(0), raw_pt(1)); '
       'raw_pt(5).InterpolateBetween(raw_pt(2), raw_pt(6)); }',
       ['TH055'], TWO)
expect('C10-duplicate-diff-axis-legal',
       G('raw_pt(0).ShiftY(1.px); raw_pt(1).ShiftY(1.px); '
         'raw_pt(0).ShiftX(1.px); raw_pt(3).ShiftX(1.px); ' + IB +
         'raw_pt(2).InterpolateBetween(raw_pt(0), raw_pt(3));'), [])
expect('C10-target-static-th068',
       G('raw_pt(0).AlignToGrid(); raw_pt(1).AlignToGrid(); '
         'raw_pt(2).AlignToGrid(); ' + IB), ['TH068'])
expect('C10-target-touch-th068',
       G(BASE + 'raw_pt(2).Touch(); ' + IB), ['TH068'])
expect('C10-target-static-other-axis-legal',
       G(BASE + 'raw_pt(2).ShiftX(1.px); ' + IB), [])
expect('C10-refs-wrong-axis-th055',
       G('raw_pt(0).ShiftX(1.px); raw_pt(1).ShiftX(1.px); '
         'raw_pt(3).ShiftY(1.px); '
         'Contour[0].Extremes.Top.InterpolateBetween(raw_pt(0), '
         'raw_pt(1));'), ['TH055'])
expect('C10-alias-target-and-refs',
       G(BASE + 'val t = raw_pt(2); val p = raw_pt(0); '
         'val q = raw_pt(1); t.InterpolateBetween(p, q);'), [])
expect('C10-ignoredof-th055-stands',
       'unsafe(IgnoreDof, RawPoints) glyph("A") { ' + IB + ' }',
       ['TH055'])
r = expect('C10-chain-reversed-source',
           G(BASE + 'raw_pt(3).InterpolateBetween(raw_pt(2), raw_pt(0)); '
             + IB), [])
def ip_frag(axis, r0, r1, target):
    return bytes([0x00 if axis == 'Y' else 0x01, 0xB0, r0, 0x11,
                  0xB0, r1, 0x12, 0xB0, 1, 0x17, 0xB0, target, 0x39])
bc = r.bytecode['A']
case('C10-chain-ip-dependency-order',
     ip_frag('Y', 0, 1, 2) in bc and ip_frag('Y', 2, 0, 3) in bc
     and bc.index(ip_frag('Y', 0, 1, 2)) <
     bc.index(ip_frag('Y', 2, 0, 3)), bc.hex())

# ================= C11: idempotence / conflict / priority =================
ONCE_PAIR = 'glyph("A") { VerticalPair.Leftmost.AlignToGrid(); Baseline.AlignToGrid(); }'
eq_bytes('C11-pair-align-repeat-once',
         'glyph("A") { VerticalPair.Leftmost.AlignToGrid(); '
         'VerticalPair.Leftmost.AlignToGrid(); Baseline.AlignToGrid(); }',
         ONCE_PAIR)
eq_bytes('C11-left-right-align-repeat-once',
         'glyph("A") { VerticalPair.Leftmost.AlignToGrid(); '
         'VerticalPair.Rightmost.AlignToGrid(); Baseline.AlignToGrid(); }',
         ONCE_PAIR)
eq_bytes('C11-alias-align-repeat-once',
         'glyph("A") { val p = VerticalPair.Leftmost; p.AlignToGrid(); '
         'VerticalPair.Leftmost.AlignToGrid(); Baseline.AlignToGrid(); }',
         ONCE_PAIR)
eq_bytes('C11-edge-align-repeat-once',
         'glyph("A") { Baseline.AlignToGrid(); Baseline.AlignToGrid(); '
         'VerticalPair.Leftmost.AlignToGrid(); }',
         'glyph("A") { Baseline.AlignToGrid(); '
         'VerticalPair.Leftmost.AlignToGrid(); }')
eq_bytes('C11-raw-align-repeat-once',
         G('raw_pt(0).AlignToGrid(); raw_pt(0).AlignToGrid(); '
           'raw_pt(3).ShiftX(1.px);'),
         G('raw_pt(0).AlignToGrid(); raw_pt(3).ShiftX(1.px);'))
eq_bytes('C11-touch-repeat-once',
         'glyph("A") { Baseline.Touch(); Baseline.Touch(); '
         'VerticalPair.Leftmost.AlignToGrid(); }',
         'glyph("A") { Baseline.Touch(); '
         'VerticalPair.Leftmost.AlignToGrid(); }')
eq_bytes('C11-constrain-same-token-repeat-once',
         TOK + 'glyph("A") { VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); '
         'VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); '
         'Baseline.AlignToGrid(); }',
         TOK + 'glyph("A") { VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); '
         'Baseline.AlignToGrid(); }')
eq_bytes('C11-left-right-constrain-same-token-once',
         TOK + 'glyph("A") { VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); '
         'VerticalPair.Rightmost.Width.ConstrainTo(Tokens.W); '
         'Baseline.AlignToGrid(); }',
         TOK + 'glyph("A") { VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); '
         'Baseline.AlignToGrid(); }')
eq_bytes('C11-token-alias-constrain-repeat-once',
         TOK + 'glyph("A") { val t: TokenRef = Tokens.W; '
         'VerticalPair.Leftmost.Width.ConstrainTo(t); '
         'VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); '
         'Baseline.AlignToGrid(); }',
         TOK + 'glyph("A") { VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); '
         'Baseline.AlignToGrid(); }')
eq_bytes('C11-height-constrain-repeat-once',
         TOK + 'glyph("A") { HorizontalBar.Middle.Height.ConstrainTo(Tokens.W); '
         'HorizontalBar.Middle.Height.ConstrainTo(Tokens.W); '
         'VerticalPair.Leftmost.AlignToGrid(); }',
         TOK + 'glyph("A") { HorizontalBar.Middle.Height.ConstrainTo(Tokens.W); '
         'VerticalPair.Leftmost.AlignToGrid(); }')
eq_bytes('C11-bar-align-repeat-once',
         'glyph("A") { HorizontalBar.Middle.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid(); '
         'VerticalPair.Leftmost.AlignToGrid(); }',
         'glyph("A") { HorizontalBar.Middle.AlignToGrid(); '
         'VerticalPair.Leftmost.AlignToGrid(); }')
eq_bytes('C11-outer-align-plus-pair-align-once',
         'glyph("A") { VerticalPair.Leftmost.Outer.AlignToGrid(); '
         'VerticalPair.Leftmost.AlignToGrid(); Baseline.AlignToGrid(); }',
         ONCE_PAIR)
eq_bytes('C11-touch-plus-align-once',
         'glyph("A") { Baseline.Touch(); Baseline.AlignToGrid(); '
         'VerticalPair.Leftmost.AlignToGrid(); }',
         'glyph("A") { Baseline.AlignToGrid(); '
         'VerticalPair.Leftmost.AlignToGrid(); }')
eq_bytes('C11-pair-touch-plus-pair-align-once',
         'glyph("A") { VerticalPair.Leftmost.Touch(); '
         'VerticalPair.Leftmost.AlignToGrid(); Baseline.AlignToGrid(); }',
         ONCE_PAIR)
eq_bytes('C11-outer-touch-plus-constrain-once',
         TOK + 'glyph("A") { VerticalPair.Leftmost.Outer.Touch(); '
         'VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); '
         'Baseline.AlignToGrid(); }',
         TOK + 'glyph("A") { VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); '
         'Baseline.AlignToGrid(); }')
eq_bytes('C11-outer-align-constrain-merge-order-free',
         TOK + 'glyph("A") { VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); '
         'VerticalPair.Leftmost.Outer.AlignToGrid(); '
         'Baseline.AlignToGrid(); }',
         TOK + 'glyph("A") { VerticalPair.Leftmost.Outer.AlignToGrid(); '
         'VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); '
         'Baseline.AlignToGrid(); }')
# Outer align of one pair must not merge into another pair's
# ConstrainTo (silently dropped align bug).
r_both = compile_source(
    TOK + 'unsafe(IgnoreDof) glyph("A") { '
    'VerticalPair.Leftmost.Outer.AlignToGrid(); '
    'VerticalPair.Rightmost.Width.ConstrainTo(Tokens.W); '
    'Baseline.AlignToGrid(); }', TWO)
r_con = compile_source(
    TOK + 'unsafe(IgnoreDof) glyph("A") { '
    'VerticalPair.Rightmost.Width.ConstrainTo(Tokens.W); '
    'Baseline.AlignToGrid(); }', TWO)
case('C11-outer-align-other-pair-constrain-not-dropped',
     r_both.codes == [] and r_con.codes == [] and
     len(r_both.bytecode['A']) > len(r_con.bytecode['A']),
     f"both={len(r_both.bytecode['A'])} constrain-only="
     f"{len(r_con.bytecode['A'])}")
r_shift2 = compile_source(
    'glyph("A") { Baseline.ShiftY(1.px); Baseline.ShiftY(1.px); '
    'VerticalPair.Leftmost.AlignToGrid(); }')
r_shift1 = compile_source(
    'glyph("A") { Baseline.ShiftY(1.px); '
    'VerticalPair.Leftmost.AlignToGrid(); }')
case('C11-shift-repeat-additive-not-idempotent',
     r_shift2.codes == [] and
     len(r_shift2.bytecode['A']) > len(r_shift1.bytecode['A']))

for name, src in [
        ('constrain-diff-token',
         TOK + 'glyph("A") { VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); '
         'VerticalPair.Leftmost.Width.ConstrainTo(Tokens.V); '
         'Baseline.AlignToGrid(); }'),
        ('constrain-same-value-diff-token',
         'tokens { val W = 100.funits; val V = 100.funits; } '
         'glyph("A") { VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); '
         'VerticalPair.Leftmost.Width.ConstrainTo(Tokens.V); '
         'Baseline.AlignToGrid(); }'),
        ('align-vs-constrain',
         TOK + 'glyph("A") { VerticalPair.Leftmost.AlignToGrid(); '
         'VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); '
         'Baseline.AlignToGrid(); }'),
        ('left-align-right-constrain-single-stem',
         TOK + 'glyph("A") { VerticalPair.Leftmost.AlignToGrid(); '
         'VerticalPair.Rightmost.Width.ConstrainTo(Tokens.W); '
         'Baseline.AlignToGrid(); }'),
        ('inner-align-plus-constrain',
         TOK + 'glyph("A") { VerticalPair.Leftmost.Inner.AlignToGrid(); '
         'VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); '
         'Baseline.AlignToGrid(); }'),
        ('height-diff-token',
         TOK + 'glyph("A") { HorizontalBar.Middle.Height.ConstrainTo(Tokens.W); '
         'HorizontalBar.Middle.Height.ConstrainTo(Tokens.V); '
         'VerticalPair.Leftmost.AlignToGrid(); }'),
]:
    expect(f'C11-diff-{name}-th068', src, ['TH068'])

expect('C11-th068-beats-th002-same-glyph',
       TOK + 'glyph("A") { VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); '
       'VerticalPair.Leftmost.Width.ConstrainTo(Tokens.V); }',
       ['TH068'])
expect('C11-th002-first-glyph-beats-th068-second',
       TOK + 'glyph("A") { VerticalPair.Leftmost.AlignToGrid(); } '
       'glyph("B") { VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); '
       'VerticalPair.Leftmost.Width.ConstrainTo(Tokens.V); '
       'Baseline.AlignToGrid(); }', ['TH002'])
expect('C11-th068-first-glyph-beats-th002-second',
       TOK + 'glyph("A") { VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); '
       'VerticalPair.Leftmost.Width.ConstrainTo(Tokens.V); '
       'Baseline.AlignToGrid(); } '
       'glyph("B") { VerticalPair.Leftmost.AlignToGrid(); }',
       ['TH068'])
expect('C11-ignoredof-th068-stands',
       TOK + 'unsafe(IgnoreDof) glyph("A") { '
       'VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); '
       'VerticalPair.Leftmost.Width.ConstrainTo(Tokens.V); }',
       ['TH068'])
src_multi = (TOK + 'glyph("A") { '
             'VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); '
             'Baseline.AlignToGrid(); '
             'VerticalPair.Leftmost.Width.ConstrainTo(Tokens.V); '
             'HorizontalBar.Middle.Height.ConstrainTo(Tokens.W); '
             'HorizontalBar.Middle.Height.ConstrainTo(Tokens.V); }')
r = expect('C11-multi-th068-first-later-op', src_multi, ['TH068'])
case('C11-multi-th068-position',
     r.diagnostics[0].pos ==
     src_multi.index('VerticalPair.Leftmost.Width.ConstrainTo(Tokens.V)'))

# ================= Modify entry + honest residual =================
sys.path.insert(0, str(Path(__file__).parent.parent.parent / 'modify'))
import modify_proto as mp
import source as srcmod
from fontTools.ttLib import TTFont
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'

def modify_instr(src):
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / 'o.ttf'
        srcmod.modify_source(DEJAVU, out, mp.ModifyConfig(), src)
        g = TTFont(out)['glyf']['H']
        prog = getattr(g, 'program', None)
        return bytes(prog.getBytecode()) if prog else b''

def modify_code(src):
    try:
        modify_instr(src)
        return 'ok'
    except Exception as e:
        return getattr(e, 'code', type(e).__name__)

once = modify_instr(
    'glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
    'Baseline.AlignToGrid(); }')
case('Modify-align-repeat-once',
     modify_instr('glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
                  'VerticalPair.Leftmost.AlignToGrid(); '
                  'Baseline.AlignToGrid(); }') == once)
case('Modify-alias-align-repeat-once',
     modify_instr('glyph("H") { val p = VerticalPair.Leftmost; '
                  'p.AlignToGrid(); VerticalPair.Leftmost.AlignToGrid(); '
                  'Baseline.AlignToGrid(); }') == once)
case('Modify-ib-alias-ok',
     modify_code('unsafe(RawPoints) glyph("H") { '
                 'VerticalPair.Leftmost.AlignToGrid(); '
                 'Baseline.AlignToGrid(); val p = raw_pt(3); '
                 'val a = raw_pt(0); val b = raw_pt(1); '
                 'p.InterpolateBetween(a, b); }') == 'ok')
case('Modify-ib-cond-shift-ref-th055',
     modify_code('unsafe(RawPoints) glyph("H") { '
                 'if (true) { raw_pt(0).ShiftY(1.px); '
                 'raw_pt(1).ShiftY(1.px); } raw_pt(3).AlignToGrid(); '
                 'raw_pt(2).InterpolateBetween(raw_pt(0), raw_pt(1)); }')
     == 'TH055')
# Dynamic Shift displacement generation in Modify (direct and
# alias byte-identical; ref6-residual-fix).
_dyn_direct = modify_instr(
    'glyph("H") { VerticalPair.Leftmost.Outer.'
    'ShiftX(cast<px>(ppem)); Baseline.AlignToGrid(); }')
case('Modify-dynamic-shift-ok', len(_dyn_direct) > 0
     and 0x38 in _dyn_direct)  # SHPIX present
case('Modify-dynamic-shift-alias-identical',
     modify_instr('glyph("H") { val e = VerticalPair.Leftmost.Outer; '
                  'e.ShiftX(cast<px>(ppem)); Baseline.AlignToGrid(); }')
     == _dyn_direct)

print(f'\n{total - len(fails)}/{total} PASS'
      ' (reference-model scope; acceptance 31 unchanged,'
      ' not counted)')
if fails:
    print('FAILURES:', fails)
sys.exit(1 if fails else 0)
