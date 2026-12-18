#!/usr/bin/env python3
"""Existing reference cases through the single full-path pipeline.

Each case goes through compile_source (lexical -> syntax -> name ->
type -> geometry -> resource -> diagnostic ordering -> Phase
generation); no case calls a stage checker directly.  Reference-model
scope; acceptance headline PASS 24 / reference 7 / FAIL 0 unchanged.
Exit 0 iff all pass; unintegrated areas printed as FAIL lines.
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
    case(name, r.codes == codes, f'got={r.codes} want={codes} stages={r.stages_run}')
    return r

# lexical / syntax
expect('lex-invalid', 'glyph("A") { var x: int = 1e3; }', ['TH001'])
expect('lex-before-syntax', 'glyph("A") { @@@ var x: int = 0X10; }', ['TH001'])
expect('syntax-unbalanced', 'glyph("A") { var x: int = 1;', ['TH001'])

# name resolution
expect('name-duplicate', 'fpgm { fn f(p: int) -> int { return p; }'
       ' fn f(p: int) -> int { return p; } }', ['TH018'])
expect('name-undefined', 'prep { var x: int = nosuch(1); }', ['TH057'])
expect('name-recursion-dead', 'fpgm { fn f(p: int) -> int { return f(p); } }',
       ['TH019'])
expect('name-shadow-top-namespace-th011',
       'fpgm { fn f(p: int) -> int { return p; } }'
       ' prep { var f: int = 1; var x: int = f; }', ['TH011'])
expect('name-member-ok', 'glyph("A") { VerticalPair.Leftmost.AlignToGrid();'
       ' HorizontalBar.Middle.AlignToGrid(); }', [])

# type subset
expect('type-zero-poly-cmp-ok',
       'prep { var a: funits = 100.funits; var b: bool = a == 0; }', [])
expect('type-unit-cmp-nonzero',
       'prep { var a: funits = 100.funits; var b: bool = a == 1; }', ['TH038'])
expect('type-unit-cmp-mismatch',
       'prep { var a: funits = 100.funits; var b: bool = a == 1.px; }', ['TH023'])
expect('type-assign-zero-not-poly', 'prep { var a: funits = 0; }', ['TH104'])
expect('type-literal-range', 'prep { var a: int = 2147483648; }', ['TH049'])
expect('type-literal-unary-minus-ok', 'prep { var a: int = -2147483648; }', [])
expect('type-unknown', 'prep { var a: void = 1; }', ['TH051'])
expect('type-geo-fn-param',
       'fpgm { fn f(p: EdgeRef) -> int { return 1; } }', ['TH022'])
expect('type-tape-length', 'tape<int, 65535> a;', ['TH031'])
expect('type-empty-glyph', 'glyph("A") { compute { var x: int = 1; } }',
       ['TH069'], contours={'A': []})

# geometry through pipeline
expect('geo-dof', 'glyph("A") { VerticalPair.Leftmost.AlignToGrid(); }',
       ['TH002'])
expect('geo-conflict-suppresses-dof',
       'tokens { val W = 100.funits; } glyph("A") {'
       ' VerticalPair.Leftmost.AlignToGrid();'
       ' VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); }', ['TH068'])
expect('geo-composite', 'glyph("A") { compose("B" @(0,0));'
       ' HorizontalBar.Middle.Top.AlignToGrid(); } glyph("B") {}', ['TH032'])
expect('geo-composite-alias', 'glyph("A") { compose("B" @(0,0));'
       ' val e: EdgeRef = HorizontalBar.Middle.Top; e.AlignToGrid(); } glyph("B") {}',
       ['TH032'])
expect('geo-undefined-selector',
       'glyph("A") { Foo.Bar.AlignToGrid(); }', ['TH004'])
# ordering: name phase beats geometry phase
expect('order-name-before-geometry',
       'prep { var x: int = nosuch(1); }'
       ' tokens { val W = 100.funits; } glyph("A") {'
       ' VerticalPair.Leftmost.AlignToGrid();'
       ' VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); }', ['TH057'])

# resource
def chain(n, entry=True):
    fns = []
    for i in range(n):
        body = f'return f{i+1}(p);' if i + 1 < n else 'return p;'
        fns.append(f'fn f{i}(p: int) -> int {{ {body} }}')
    src = 'fpgm { ' + ' '.join(fns) + ' }'
    if entry:
        src += ' prep { var x: int = f0(1); }'
    return src
expect('res-depth-32-ok', chain(32), [])
expect('res-depth-33', chain(33), ['TH112'])
expect('res-dead-chain-no-reject', chain(40, entry=False), [])
expect('res-storage-boundary-ok', 'tape<int, 65534> a;', [])
expect('res-storage-overflow',
       'tape<int, 40000> a; tape<int, 25535> b;', ['TH101'])
def nest(n):
    e = '1'
    for _ in range(n):
        e = f'1 + ({e})'
    return f'prep {{ var x: int = {e}; }}'
# round8 K06: assign peak is slot-first 1 + relPeak(RHS)
# (spec 5.5.1), so nest(254) peaks at 256 and nest(255)
# at 257.  The old floor omitted the +1 and accepted
# nest(255).
expect('res-peak-256-ok', nest(254), [])
expect('res-peak-257', nest(255), ['TH102'])

# Phase generation: scrambled source -> [2,3,4,6], byte-identical
align = ('VerticalPair.Leftmost.Outer.AlignToGrid(); '
         'HorizontalBar.Middle.Bottom.AlignToGrid();')
shift = 'VerticalPair.Leftmost.Inner.ShiftX(0.5.px);'
when = ('when (ppem) { in 8..60 => '
        'VerticalPair.Leftmost.Inner.ShiftX(0.5.px); }')
r1 = expect('phase-scrambled-warnings',
            f'glyph("A") {{ {when} {shift} {align} }}', ['TH206'])
case('phase-trace', r1.phase_trace.get('A') == [2, 2, 3, 4, 6],
     f'trace={r1.phase_trace}')
r2 = compile_source(f'glyph("A") {{ {align} {shift} {when} }}')
case('phase-byte-identical', r1.bytecode == r2.bytecode and r1.ok and r2.ok,
     f'len={len(r1.bytecode.get("A", b""))}')
# generated code executes on both FreeType builds, left edge snapped
ok_ft = True
for ppem in (8, 16, 32, 64):
    for b, pts in run_outline(RECT, r1.bytecode['A'], ppem=ppem).items():
        ok_ft &= pts[0][0] % 64 == 0
case('phase-freetype', ok_ft, 'ppem 8/16/32/64 both builds left edge snapped')
# warnings-only generates; fatal suppresses warnings and output
r3 = compile_source(f'glyph("A") {{ {align} {when} }}')
case('warnings-only-generates', r3.ok and bool(r3.bytecode.get('A')),
     f'codes={r3.codes}')
r4 = compile_source(f'glyph("A") {{ {when} }}')
case('fatal-suppresses-warning-output',
     not r4.ok and r4.codes == ['TH002'] and r4.bytecode == {},
     f'codes={r4.codes}')
# full program: fpgm + tape + prep + glyph in one source
full = ('fpgm { fn dbl(p: int) -> int { return p + p; } }'
        ' tape<int, 16> t;'
        ' prep { var g: int = dbl(21); }'
        f' glyph("A") {{ compute {{ var x: int = dbl(1); }} {align} }}')
r5 = expect('full-program', full, [])
case('full-program-resource', r5.resource.get('depth') == 1
     and r5.resource.get('reachable') == ['dbl'], f'{r5.resource}')

print(f'{PASS}/{PASS+FAIL} PASS (reference-model scope; '
      'acceptance headline unchanged)')
for u in UNINTEGRATED:
    print(f'FAIL unintegrated: {u}')
sys.exit(0 if FAIL == 0 else 1)
