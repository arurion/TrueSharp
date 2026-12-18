#!/usr/bin/env python3
"""E15 residual closure: Modify tz hierarchy, sibling-compute
same-name tape non-shared allocation / TH101, unsafe clamp
omission, tz resource accounting (spec 3.3 / 5.2 / 5.7.0).

Single entry compile_source() plus Modify source entry
(modify/source.modify_source) and the Modify direct Program API
plan.  Observable values are discriminated on both FreeType
builds.  Reference-model scope; the acceptance 31 headline is
unchanged and these cases are not folded into it.  Exit 0 iff
every asserted case passes; residual FAILs (none for E15) would
be printed outside the denominator.
"""
import os, sys, tempfile
from pathlib import Path

_BASE = os.environ.get('TS_VT_DIR', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _BASE)
_MOD = str(Path(_BASE).parent.parent / 'modify')
sys.path.insert(0, _MOD)
os.chdir(_BASE)
from vtlib import op, pushb
from fullpath import compile_source
from stage2_cases import RECT, run_outline
from tsc import PCS, TZ0
import modify_proto as mp
import source as srcmod
import generate as gen
import storage_plan as splan

PASS = FAIL = 0
RESIDUAL = []


def case(name, ok, detail=''):
    global PASS, FAIL
    if ok:
        PASS += 1
        print(f'PASS {name} {detail}')
    else:
        FAIL += 1
        print(f'FAIL {name} {detail}')


ALIGN = ('VerticalPair.Leftmost.Outer.AlignToGrid(); '
         'HorizontalBar.Middle.Bottom.AlignToGrid();')
INNER = 'VerticalPair.Leftmost.Inner'
CLAMP4 = pushb([0]) + op('MAX') + PCS(3) + op('MIN')


def G(body, prefix=''):
    return f'{prefix}glyph("A") {{ {ALIGN} compute {{ {body} }} }}'


def coords(r, ppem=16):
    return run_outline(RECT, r.bytecode['A'], ppem=ppem,
                       prep=r.prep_bytecode, fpgm=r.fpgm_bytecode)


_base = compile_source(f'glyph("A") {{ {ALIGN} }}', {'A': RECT})
_const1 = compile_source(
    f'glyph("A") {{ {ALIGN} {INNER}.ShiftX(1.px); }}', {'A': RECT})
BASE, CONST1 = coords(_base), coords(_const1)


def obs(name, src, want_shift):
    r = compile_source(src, {'A': RECT})
    if not r.ok:
        case(name, False, f'codes={r.codes}')
        return r
    got = coords(r)
    exp = CONST1 if want_shift else BASE
    case(name, got == exp,
         f'want_shift={want_shift} got={got["ftrun"][1]}')
    return r


# ===== sibling compute same-name tapes: non-shared allocation =====
r = compile_source(
    f'glyph("A") {{ {ALIGN} compute {{ tape<int, 40000> t; t[0] = 1; }} '
    f'compute {{ tape<int, 40000> t; t[0] = 2; }} }}', {'A': RECT})
case('sibling-40000x2-TH101-not-TH111',
     r.codes == ['TH101'] and r.resource['storage'] == 80001
     and r.resource['glyph_ephemeral'] == 80000,
     f'codes={r.codes} storage={r.resource.get("storage")}')
r = compile_source(
    f'glyph("A") {{ {ALIGN} compute {{ tape<int, 32767> t; }} '
    f'compute {{ tape<int, 32767> t; }} }}', {'A': RECT})
case('sibling-boundary-65535-ok',
     r.ok and r.resource['storage'] == 65535
     and r.resource['storage_match'],
     f'codes={r.codes} storage={r.resource.get("storage")}')
r = compile_source(
    f'glyph("A") {{ {ALIGN} compute {{ tape<int, 32767> t; }} '
    f'compute {{ tape<int, 32768> t; }} }}', {'A': RECT})
case('sibling-boundary-65536-TH101',
     r.codes == ['TH101'] and r.resource['storage'] == 65536,
     f'codes={r.codes} storage={r.resource.get("storage")}')
# different lengths: storage sums both, .length is per-declaration,
# and the second tape is a distinct zero-initialized range
r = obs('sibling-diff-length-distinct-zero',
        f'glyph("A") {{ {ALIGN} '
        f'compute {{ tape<int, 4> t; t[3] = 5; }} '
        f'compute {{ tape<int, 7> t; '
        f'if (t.length == 7 && t[3] == 0 && t[6] == 0) '
        f'{{ {INNER}.ShiftX(1.px); }} }} }}', True)
case('sibling-diff-length-storage',
     # tapes 4+7 plus one Shift scratch slot
     r.resource['glyph_ephemeral'] == 12
     and r.resource['storage'] == 13,
     f'eph={r.resource.get("glyph_ephemeral")}')
# overlapping redeclaration stays TH011 (glyph-direct vs compute,
# global vs glyph)
for name, src in [
        ('glyph-vs-compute',
         f'glyph("A") {{ {ALIGN} tape<int, 4> t; '
         f'compute {{ tape<int, 4> t; }} }}'),
        ('global-vs-glyph',
         'prep { tape<int, 4> t; } ' + G('tape<int, 4> t;'))]:
    r = compile_source(src, {'A': RECT})
    case(f'sibling-overlap-{name}-TH011', r.codes == ['TH011'],
         f'codes={r.codes}')

# ===== tz resource accounting (helpers/depth/function_count/peak) =====
for n, tz_k, fpgm_len in [(16, None, 0), (17, 0, 116), (32, 1, 126),
                          (65534, 11, 226)]:
    r = compile_source(f'prep {{ tape<int, {n}> t; }}')
    want_helpers = ([f'tz_{j}' for j in range(tz_k + 1)]
                    if tz_k is not None else [])
    case(f'tz-accounting-N{n}',
         r.ok and r.resource['tz_k'] == tz_k
         and r.resource['tz_helpers'] == want_helpers
         and r.resource['helpers'] == want_helpers
         and r.resource['depth'] == (tz_k + 1 if tz_k is not None else 0)
         and r.resource['function_count'] == len(want_helpers)
         and r.resource['peak'] == (3 if tz_k is not None else 2)
         and len(r.fpgm_bytecode) == fpgm_len,
         f'resource={ {k: r.resource.get(k) for k in ("depth", "peak", "helpers", "function_count")} }')
# glyph tape: tz hierarchy in glyph program too (not inline expansion)
r = obs('glyph-tape-1000-tz-zero-and-last',
        f'glyph("A") {{ {ALIGN} compute {{ tape<int, 1000> t; '
        f'if (t[999] == 0) {{ t[999] = 3; }} '
        f'if (t[999] == 3) {{ {INNER}.ShiftX(1.px); }} }} }}', True)
case('glyph-tape-1000-accounting',
     r.resource['tz_k'] == 5 and r.resource['depth'] == 6
     and r.resource['function_count'] == 6
     and len(r.fpgm_bytecode) == 166
     and len(r.bytecode['A']) < 300,
     f'fpgm={len(r.fpgm_bytecode)} glyph={len(r.bytecode.get("A", b""))}')
# contourless glyph tape references no tz (no program emitted)
r = compile_source('glyph("A") { compute { tape<int, 100> t; } }',
                   {'A': []})
case('contourless-tape-no-tz-reference',
     r.codes == ['TH069'] and r.resource['tz_helpers'] == []
     and r.resource['function_count'] == 0,
     f'codes={r.codes} tz={r.resource.get("tz_helpers")}')
# tz depth is a root maximum, not added to a user call chain
chain = ('fpgm { ' + ' '.join(
    f'fn f{i}() -> int {{ return f{i + 1}(); }}' for i in range(31))
    + ' fn f31() -> int { return 1; } } ')
r = compile_source(chain + 'prep { tape<int, 60000> t; var x: int = f0(); }')
case('tz-depth-root-max-not-sum',
     r.ok and r.resource['depth'] == 32
     and r.resource['function_count'] == 32 + 12,
     f'codes={r.codes} depth={r.resource.get("depth")} '
     f'fc={r.resource.get("function_count")}')

# ===== unsafe clamp omission =====
safe_src = ('prep { tape<int, 4> t; } ' + G(
    'var i: int = ppem; var x: int = t[i]; t[i] = x; t[i] += 1;'))
unsafe_src = ('prep { tape<int, 4> t; } ' + G(
    'var i: int = ppem; unsafe { var x: int = t[i]; t[i] = x; '
    't[i] += 1; }'))
r_safe = compile_source(safe_src, {'A': RECT})
r_unsafe = compile_source(unsafe_src, {'A': RECT})
case('unsafe-clamp-omitted-read-write-compound',
     r_safe.ok and r_unsafe.ok
     and r_safe.bytecode['A'].count(CLAMP4) == 3
     and r_unsafe.bytecode['A'].count(CLAMP4) == 0
     and len(r_safe.bytecode['A']) - len(r_unsafe.bytecode['A'])
     == 3 * len(CLAMP4),
     f'safe_clamps={r_safe.bytecode.get("A", b"").count(CLAMP4)} '
     f'unsafe_clamps={r_unsafe.bytecode.get("A", b"").count(CLAMP4)}')
# nested control inside unsafe inherits; code after unsafe does not
r = compile_source(
    'prep { tape<int, 4> t; } ' + G(
        'var i: int = ppem; '
        'unsafe { if (true) { var x: int = t[i]; } } '
        'var y: int = t[i];'), {'A': RECT})
case('unsafe-clamp-lexical-scope',
     r.ok and r.bytecode['A'].count(CLAMP4) == 1,
     f'clamps={r.bytecode.get("A", b"").count(CLAMP4)}')
# glyph unsafe modifier (with and without flags) omits clamp
for name, mod in [('bare', 'unsafe'), ('flags', 'unsafe(IgnoreDof)')]:
    r = compile_source(
        'prep { tape<int, 4> t; } '
        f'{mod} glyph("A") {{ {ALIGN} compute {{ '
        'var i: int = ppem; var x: int = t[i]; } }', {'A': RECT})
    case(f'unsafe-glyph-modifier-{name}',
         r.ok and r.bytecode['A'].count(CLAMP4) == 0,
         f'codes={r.codes} clamps={r.bytecode.get("A", b"").count(CLAMP4)}')
# a callee does not inherit caller unsafe; unsafe inside fn omits
r = compile_source(
    'prep { tape<int, 4> t; } '
    'fpgm { fn rd(i: int) -> int { return t[i]; } '
    'fn ru(i: int) -> int { unsafe { return t[i]; } } } '
    + G('var i: int = ppem; unsafe { var x: int = rd(i) + ru(i); }'),
    {'A': RECT})
case('unsafe-clamp-not-inherited-by-callee',
     r.ok and r.fpgm_bytecode.count(CLAMP4) == 1
     and r.bytecode['A'].count(CLAMP4) == 0,
     f'codes={r.codes} fpgm_clamps={r.fpgm_bytecode.count(CLAMP4)}')
# unsafe access in range still computes the same value (both FT)
obs('unsafe-in-range-value',
    f'glyph("A") {{ {ALIGN} compute {{ tape<int, 4> t; t[2] = 9; '
    f'unsafe {{ var i: int = ppem - 14; t[i] += 1; '
    f'if (t[i] == 10) {{ {INNER}.ShiftX(1.px); }} }} }} }}', True)
# prep unsafe omits; safe prep access keeps the column
r = compile_source(
    'prep { tape<int, 4> t; var i: int = ppem; '
    'unsafe { t[i] = 1; } t[i] = 2; } '
    f'glyph("A") {{ {ALIGN} }}', {'A': RECT})
case('unsafe-prep-clamp-omitted',
     r.ok and r.prep_bytecode.count(CLAMP4) == 1,
     f'codes={r.codes} prep_clamps={r.prep_bytecode.count(CLAMP4)}')

# ===== Modify Profile: tz hierarchy / sibling / unsafe =====
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
ASM_SHIFT = ('unsafe(AllowStackGlitch) { asm { PUSHB[1] 3, 64; '
             'SHPIX[]; } }')
MOD_ALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
             'Baseline.AlignToGrid();')


def modify_run(src):
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / 'out.ttf'
        g = srcmod.modify_source(DEJAVU, out, mp.ModifyConfig(), src)
        return g, out.read_bytes()


def run_gid_bytes(font_bytes, binary, gid=43, ppem=32):
    import vtlib
    vtlib.FTRUN = str(Path(_BASE) / binary)
    with tempfile.NamedTemporaryFile(suffix='.ttf', delete=False) as fh:
        fh.write(font_bytes)
        path = fh.name
    try:
        r, _ = vtlib.run(path, ppem=ppem, interp=35,
                         flags=vtlib.NOAUTO | 0x80, gids=(gid,))
        return r[0]
    finally:
        os.unlink(path)


# large prep + sibling glyph tapes through Modify source entry:
# tz stages are new functions, allocations are non-shared, and the
# zero-init is observable on both FreeType builds (a backward-jump
# loop of 5000/3000 would exceed the rasterizer jump limit)
mod_src = f'''
prep {{ tape<int, 5000> g; g[4999] = 7; }}
glyph("H") {{ {MOD_ALIGN}
  compute {{ tape<int, 3000> t; t[2999] = 1; }}
  compute {{ tape<int, 3000> t;
    if (t[2999] == 0 && g[4999] == 7) {{ {ASM_SHIFT} }} }} }}
'''
g, font_bytes = modify_run(mod_src)
allocs = g.storage_plan.tape_allocs
case('modify-tz-helpers-and-function-count',
     g.helpers == [f'tz_{j}' for j in range(9)]
     and g.payload.new_functions == 9
     and g.storage_plan.tz_helpers == g.helpers,
     f'helpers={g.helpers} newfn={g.payload.new_functions}')
case('modify-sibling-nonshared-allocs',
     len(allocs.get('glyph:0', [])) == 2
     and allocs['glyph:0'][1][1] - allocs['glyph:0'][0][1] == 3000
     and allocs['global'][0][2] == 5000,
     f'allocs={allocs}')
case('modify-tz-fpgm-length',
     len(g.payload.fpgm) == 116 + 10 * 8,
     f'fpgm={len(g.payload.fpgm)}')
_g0, base_bytes = modify_run(f'glyph("H") {{ {MOD_ALIGN} }}')
for binary in ('ftrun', 'ftrun2121'):
    d0 = run_gid_bytes(base_bytes, binary)
    d1 = run_gid_bytes(font_bytes, binary)
    dx = d1['pts'][3][0] - d0['pts'][3][0]
    case(f'modify-large-tape-zero-init-{binary}',
         d1['err'] == 0 and dx == 64,
         f'err={d1["err"]} dx={dx}')
# Modify sibling overflow is TH101 through the source entry
try:
    modify_run(f'glyph("H") {{ {MOD_ALIGN} '
               'compute { tape<int, 40000> t; } '
               'compute { tape<int, 40000> t; } }')
    case('modify-sibling-40000x2-TH101', False, 'no error')
except mp.ModifyError as e:
    case('modify-sibling-40000x2-TH101', e.code == 'TH101',
         f'code={e.code}')
# Modify unsafe clamp omission vs safe column in generated glyph code
g_safe, _ = modify_run(
    f'glyph("H") {{ {MOD_ALIGN} compute {{ tape<int, 4> t; '
    'var i: int = ppem; var x: int = t[i]; t[i] = x; } }')
g_unsafe, _ = modify_run(
    f'glyph("H") {{ {MOD_ALIGN} compute {{ tape<int, 4> t; '
    'var i: int = ppem; unsafe { var x: int = t[i]; t[i] = x; } } }')
safe_code = b''.join(g_safe.payload.glyph_instr.values())
unsafe_code = b''.join(g_unsafe.payload.glyph_instr.values())
case('modify-unsafe-clamp-omitted',
     safe_code.count(CLAMP4) == 2 and unsafe_code.count(CLAMP4) == 0
     and len(safe_code) - len(unsafe_code) == 2 * len(CLAMP4),
     f'safe={safe_code.count(CLAMP4)} unsafe={unsafe_code.count(CLAMP4)}')
# Modify direct Program API: duplicate tape declarations sum and
# resolve accesses by occurrence
plan = splan.build_plan(
    base_storage=0, prep_stmts=[], top_tapes=[],
    glyphs=[{'scalar_stmts': [('tape', 't', 4), ('tape', 't', 7)],
             'stab': None, 'npts': 0, 'needs_shift': False}],
    functions={}, helpers=[], helper_sizes={}, helper_deps={})
case('modify-direct-api-duplicate-tape-sum',
     plan.glyph_ephemeral == 11
     and [a[2] for a in plan.tape_allocs['glyph:0']] == [4, 7]
     and plan.tape_allocs['glyph:0'][1][1]
     - plan.tape_allocs['glyph:0'][0][1] == 4,
     f'allocs={plan.tape_allocs}')
comp = gen._GenComp({})
comp.plan = plan
comp.used_slots = set()
code = comp.assemble(comp.B(
    [('tape', 't', 4), ('twrite', 't', ('lit', 0), ('lit', 1)),
     ('tape', 't', 7), ('twrite', 't', ('lit', 0), ('lit', 2))],
    'glyph:0', None))
bases = [a[1] for a in plan.tape_allocs['glyph:0']]
case('modify-direct-api-occurrence-access',
     code.find(PCS(bases[0])) != -1
     and code.find(PCS(bases[1])) > code.find(PCS(bases[0])),
     f'bases={bases} code={code.hex()}')

for u in RESIDUAL:
    print(f'FAIL residual: {u}')
print(f'{PASS}/{PASS + FAIL} PASS (reference-model scope; '
      f'acceptance 31 headline unchanged, not folded in; '
      f'{len(RESIDUAL)} residual FAIL listed above)')
sys.exit(0 if FAIL == 0 else 1)
