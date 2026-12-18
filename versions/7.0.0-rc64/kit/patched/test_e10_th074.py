#!/usr/bin/env python3
"""E10 TH074/TH049 static analysis: alias variables, bool predicates,
analyzable fn calls (condition / return / callsite cast) and val
constant propagation, through the single entry compile_source().

Spec draft 3.5.1 defines the required analysis scope exactly;
cases outside it (var constant, tape element, loop-carried value,
fn with loop return, literal-arg fn condition) must NOT diagnose,
so acceptance does not vary by implementation.  Diagnostics are
checked by exact code list and fatal cases produce no bytecode.
Acceptance headline PASS 24 / reference 7 / FAIL 0 unchanged; these
cases are not folded into it.  No GA/freeze declaration.
Exit 0 iff all pass.
"""
import os, sys, tempfile
from pathlib import Path
_BASE = os.environ.get('TS_VT_DIR', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _BASE)
sys.path.insert(0, str(Path(_BASE).parent.parent / 'modify'))
os.chdir(_BASE)
from fullpath import compile_source
import modify_proto as mp
import source as srcmod

PASS = FAIL = 0
def case(name, ok, detail=''):
    global PASS, FAIL
    if ok: PASS += 1; print(f'PASS {name} {detail}')
    else: FAIL += 1; print(f'FAIL {name} {detail}')

G = ('glyph("A") { VerticalPair.Leftmost.Outer.AlignToGrid(); '
     'HorizontalBar.Middle.Bottom.AlignToGrid(); }')
C = 'var y: px = cast<px>(f);'
F = 'var f: funits = 1.funits;'

def matrix(name, rows):
    bad = []
    for label, src, want in rows:
        r = compile_source(src)
        if r.codes != want or r.ok != (not want):
            bad.append((label, r.ok, r.codes))
        if want and r.bytecode:
            bad.append((label, 'bytecode-not-empty'))
    case(name, not bad, f'n={len(rows)} bad={bad}')

matrix('E10-th074-alias', [
    ('var-alias', f'prep {{ var p: int = ppem; {F} if (p == 0) {{ {C} }} }} {G}', ['TH074']),
    ('val-alias', f'prep {{ val p: int = ppem; {F} if (p == 0) {{ {C} }} }} {G}', ['TH074']),
    ('alias-chain', f'prep {{ var p: int = ppem; var q: int = p; {F} if (q > 65535) {{ {C} }} }} {G}', ['TH074']),
    ('alias-arith', f'prep {{ var p: int = ppem + 1; {F} if (p == 1) {{ {C} }} }} {G}', ['TH074']),
    ('alias-arith-ok', f'prep {{ var p: int = ppem + 1; {F} if (p >= 2 && p <= 65536) {{ {C} }} }} {G}', []),
    ('alias-scale', f'prep {{ var p: int = ppem * 2; {F} if (p == 0) {{ {C} }} }} {G}', ['TH074']),
    ('alias-neg', f'prep {{ var p: int = -ppem; {F} if (p == 0) {{ {C} }} }} {G}', ['TH074']),
    ('alias-reassign-kill', f'prep {{ var p: int = ppem; p = 16; {F} if (p == 0) {{ {C} }} }} {G}', []),
    ('alias-reassign-in', f'prep {{ var p: int = 16; p = ppem; {F} if (p == 0) {{ {C} }} }} {G}', ['TH074']),
    ('alias-compound', f'prep {{ var p: int = ppem; p += 1; {F} if (p == 1) {{ {C} }} }} {G}', ['TH074']),
    ('bool-alias', f'prep {{ var b: bool = ppem == 0; {F} if (b) {{ {C} }} }} {G}', ['TH074']),
    ('bool-alias-else', f'prep {{ var b: bool = ppem >= 1; {F} if (b) {{ }} else {{ {C} }} }} {G}', ['TH074']),
    ('bool-alias-not', f'prep {{ val b: bool = ppem == 0; {F} if (!b) {{ }} else {{ {C} }} }} {G}', ['TH074']),
    ('branch-merge-kill', f'prep {{ var p: int = ppem; {F} if (ppem >= 1) {{ p = 16; }} if (p == 0) {{ {C} }} }} {G}', []),
    ('loop-kill', f'prep {{ var p: int = ppem; {F} while (ppem >= 1) {{ p = 16; if (p == 0) {{ {C} }} }} }} {G}', []),
    ('while-alias', f'prep {{ var p: int = ppem; {F} while (p == 0) {{ {C} }} }} {G}', ['TH074']),
    ('short-circuit-alias', f'prep {{ var p: int = ppem; {F} var b: bool = p == 0 && cast<px>(f) > 0.px; }} {G}', ['TH074']),
    ('short-circuit-ok', f'prep {{ var p: int = ppem; {F} var b: bool = p >= 1 && cast<px>(f) > 0.px; }} {G}', []),
    ('funits-ppem0-ok', 'prep { var p: int = ppem; var q: px = 1.px; if (p == 0) { var y: funits = cast<funits>(q); } } ' + G, []),
    ('funits-ppemneg', 'prep { var p: int = ppem; var q: px = 1.px; if (p < 0) { var y: funits = cast<funits>(q); } } ' + G, ['TH074']),
    ('contradiction', f'prep {{ {F} if (ppem == 0 && ppem >= 1) {{ {C} }} }} {G}', []),
    ('comment-no-fire', f'prep {{ var p: int = ppem; {F} /* if (p == 0) {{ {C} }} */ }} {G}', []),
    ('sibling-block', f'prep {{ {F} {{ var p: int = ppem; if (p == 0) {{ {C} }} }} }} {G}', ['TH074']),
])

matrix('E10-th074-fn', [
    ('cond', f'fpgm {{ fn bad() -> bool {{ return ppem == 0; }} }} prep {{ {F} if (bad()) {{ {C} }} }} {G}', ['TH074']),
    ('cond-param', f'fpgm {{ fn bad(x: int) -> bool {{ return x == 0; }} }} prep {{ {F} if (bad(ppem)) {{ {C} }} }} {G}', ['TH074']),
    ('cond-param-lit', f'fpgm {{ fn bad(x: int) -> bool {{ return x == 0; }} }} prep {{ {F} if (bad(0)) {{ {C} }} }} {G}', []),
    ('cond-param-alias', f'fpgm {{ fn bad(x: int) -> bool {{ return x == 0; }} }} prep {{ var p: int = ppem; {F} if (bad(p)) {{ {C} }} }} {G}', ['TH074']),
    ('cond-else', f'fpgm {{ fn ok() -> bool {{ return ppem >= 1; }} }} prep {{ {F} if (ok()) {{ }} else {{ {C} }} }} {G}', ['TH074']),
    ('cond-if-return', f'fpgm {{ fn bad() -> bool {{ if (ppem >= 1) {{ return false; }} return true; }} }} prep {{ {F} if (bad()) {{ {C} }} }} {G}', ['TH074']),
    ('cond-local-alias', f'fpgm {{ fn bad() -> bool {{ var p: int = ppem; return p == 0; }} }} prep {{ {F} if (bad()) {{ {C} }} }} {G}', ['TH074']),
    ('cond-nested', f'fpgm {{ fn bad() -> bool {{ return ppem == 0; }} fn bad2() -> bool {{ return bad(); }} }} prep {{ {F} if (bad2()) {{ {C} }} }} {G}', ['TH074']),
    ('affine-return', f'fpgm {{ fn getp() -> int {{ return ppem; }} }} prep {{ {F} if (getp() == 0) {{ {C} }} }} {G}', ['TH074']),
    ('affine-alias', f'fpgm {{ fn getp() -> int {{ return ppem + 1; }} }} prep {{ var p: int = getp(); {F} if (p == 1) {{ {C} }} }} {G}', ['TH074']),
    ('bool-alias-from-fn', f'fpgm {{ fn bad() -> bool {{ return ppem == 0; }} }} prep {{ var bb: bool = bad(); {F} if (bb) {{ {C} }} }} {G}', ['TH074']),
    ('callsite-cast', f'fpgm {{ fn convert(inp: funits) -> px {{ return cast<px>(inp); }} }} prep {{ {F} var y: px = 0.px; if (ppem == 0) {{ y = convert(f); }} }} {G}', ['TH074']),
    ('callsite-unguarded', f'fpgm {{ fn convert(inp: funits) -> px {{ return cast<px>(inp); }} }} prep {{ {F} var y: px = convert(f); }} {G}', []),
    ('callsite-param-cond', f'fpgm {{ fn convert(inp: funits, p: int) -> px {{ if (p == 0) {{ return cast<px>(inp); }} return 0.px; }} }} prep {{ {F} var y: px = convert(f, ppem); }} {G}', ['TH074']),
    ('callsite-param-lit', f'fpgm {{ fn convert(inp: funits, p: int) -> px {{ if (p == 0) {{ return cast<px>(inp); }} return 0.px; }} }} prep {{ {F} var y: px = convert(f, 0); }} {G}', []),
    ('callsite-alias-guard', f'fpgm {{ fn convert(inp: funits) -> px {{ return cast<px>(inp); }} }} prep {{ var p: int = ppem; {F} var y: px = 0.px; if (p > 65535) {{ y = convert(f); }} }} {G}', ['TH074']),
    ('dead-fn-cast', f'fpgm {{ fn convert(inp: funits) -> px {{ if (ppem == 0) {{ return cast<px>(inp); }} return 0.px; }} }} prep {{ var z: int = 1; }} {G}', ['TH074']),
    ('loop-return-unknown', f'fpgm {{ fn bad() -> bool {{ while (ppem == 0) {{ return true; }} return false; }} }} prep {{ {F} if (bad()) {{ {C} }} }} {G}', []),
    ('call-kills-var', f'fpgm {{ fn touch() -> int {{ return 1; }} }} prep {{ var p: int = ppem; {F} var z: int = touch(); if (p == 0) {{ {C} }} }} {G}', []),
    ('call-keeps-val', f'fpgm {{ fn touch() -> int {{ return 1; }} }} prep {{ val p: int = ppem; {F} var z: int = touch(); if (p == 0) {{ {C} }} }} {G}', ['TH074']),
])

matrix('E10-th049-val', [
    ('val', f'prep {{ val x: int = 33554432; var y: px = cast<px>(x); }} {G}', ['TH049']),
    ('val-chain', f'prep {{ val x: int = 33554432; val z: int = x; var y: px = cast<px>(z); }} {G}', ['TH049']),
    ('val-arith', f'prep {{ val x: int = 16777216; var y: px = cast<px>(x * 2); }} {G}', ['TH049']),
    ('val-edge-ok', f'prep {{ val x: int = 33554431; var y: px = cast<px>(x); }} {G}', []),
    ('val-neg', f'prep {{ val x: int = -33554433; var y: px = cast<px>(x); }} {G}', ['TH049']),
    ('var-no-propagate', f'prep {{ var x: int = 33554432; var y: px = cast<px>(x); }} {G}', []),
    ('tokens-const', f'tokens {{ const W = 33554432; }} prep {{ var y: px = cast<px>(Tokens.W); }} {G}', ['TH049']),
    ('ppem64-val', 'prep { if (ppem == 64) { val x: funits = 1073741824.funits; var y: px = cast<px>(x); } } ' + G, ['TH049']),
    ('alias-ppem64-val', 'prep { var p: int = ppem; val x: funits = 1073741824.funits; if (p == 64) { var y: px = cast<px>(x); } } ' + G, ['TH049']),
    ('th074-priority', 'prep { var p: int = ppem; val x: funits = 1073741824.funits; if (p > 65535) { var y: px = cast<px>(x); } } ' + G, ['TH074']),
    ('fn-param-val', f'fpgm {{ fn convert(inp: int) -> px {{ return cast<px>(inp); }} }} prep {{ val x: int = 33554432; var y: px = convert(x); }} {G}', ['TH049']),
    ('fn-param-literal', f'fpgm {{ fn convert(inp: int) -> px {{ return cast<px>(inp); }} }} prep {{ var y: px = convert(33554432); }} {G}', ['TH049']),
    ('fn-param-var-ok', f'fpgm {{ fn convert(inp: int) -> px {{ return cast<px>(inp); }} }} prep {{ var x: int = 33554432; var y: px = convert(x); }} {G}', []),
    ('global-val-glyph', 'prep { val x: int = 33554432; } glyph("A") { compute { var y: px = cast<px>(x); } VerticalPair.Leftmost.Outer.AlignToGrid(); HorizontalBar.Middle.Bottom.AlignToGrid(); }', ['TH049']),
    ('global-val-fn', f'prep {{ val x: int = 33554432; }} fpgm {{ fn convert() -> px {{ return cast<px>(x); }} }} {G}', ['TH049']),
])

# Modify source-integration entry: same TH074, no output written
with tempfile.TemporaryDirectory() as td:
    out = Path(td) / 'o.ttf'
    try:
        srcmod.modify_source(
            '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', out,
            mp.ModifyConfig(),
            'glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
            'Baseline.AlignToGrid(); compute { var p: int = ppem; '
            'var f: funits = 1.funits; '
            'if (p == 0) { var y: px = cast<px>(f); } } }')
        case('E10-th074-modify-entry', False, 'no diagnostic')
    except Exception as e:  # noqa: BLE001
        case('E10-th074-modify-entry',
             'TH074' in str(e) and not out.exists(), str(e))

print(f'\n{PASS}/{PASS + FAIL} PASS, {FAIL} FAIL')
sys.exit(0 if FAIL == 0 else 1)
