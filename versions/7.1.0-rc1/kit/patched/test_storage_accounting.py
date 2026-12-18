#!/usr/bin/env python3
"""Canonical Storage accounting == generated slot allocation.

TH101 is judged once on the allocation-plan total; generation
consumes the same plan, so generated_storage must equal storage
(including reserved slot 0) and maxp.maxStorage must follow.
Reference-model scope; acceptance headline unchanged.
Exit 0 iff all pass.
"""
import io, os, sys
_BASE = os.environ.get('TS_VT_DIR', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _BASE); os.chdir(_BASE)
from fullpath import compile_source
from stage2_cases import RECT

PASS = FAIL = 0
def case(name, ok, detail=''):
    global PASS, FAIL
    if ok: PASS += 1; print(f'PASS {name} {detail}')
    else: FAIL += 1; print(f'FAIL {name} {detail}')

ALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid();')

def match(name, r, total=None):
    case(name, r.ok and r.resource.get('storage_match') is True
         and r.resource.get('generated_storage')
         == r.resource.get('storage')
         and (total is None or r.resource.get('storage') == total)
         and not r.resource.get('unplanned_slots'),
         f"codes={r.codes} resource={ {k: r.resource.get(k) for k in ('storage','generated_storage','storage_match','storage_regions','helpers')} }")

# ---- boundary: exact 65535 accepted, 65536 TH101 (once) ----
r = compile_source('tape<int, 65534> a;')
match('boundary-65535-tape', r, 65535)
r = compile_source('tape<int, 65534> a; prep { var x: int = 0; }')
case('boundary-65536-th101', not r.ok and r.codes == ['TH101']
     and r.resource.get('storage') == 65536,
     f'codes={r.codes} storage={r.resource.get("storage")}')
r = compile_source('tape<int, 65533> a; prep { var x: int = 0; }')
match('boundary-65535-tape+var', r, 65535)
from fontTools.ttLib import TTFont
f = TTFont(io.BytesIO(r.font_bytes))
case('boundary-maxp-maxstorage', f['maxp'].maxStorage == 65535,
     f"maxStorage={f['maxp'].maxStorage}")

# ---- helper-inclusive boundary: referenced helpers counted once ----
# total = reserved1 + prep var1 + tape + frame(signed_tdiv9+tdiv_pos8)
r = compile_source('tape<int, 65516> a; prep { var x: int = 7 / 2; }')
match('boundary-65535-with-helpers', r, 65535)
case('helpers-referenced-only',
     # the 65516-long tape also references tz_0..tz_11 (spec 3.3)
     r.resource.get('helpers') == ['signed_tdiv', 'tdiv_pos']
     + [f'tz_{j}' for j in range(12)]
     and r.resource.get('helper_slots') == 17,
     f"helpers={r.resource.get('helpers')}")
r = compile_source('tape<int, 65517> a; prep { var x: int = 7 / 2; }')
case('boundary-65536-with-helpers-th101',
     not r.ok and r.codes == ['TH101']
     and r.resource.get('storage') == 65536,
     f'codes={r.codes} storage={r.resource.get("storage")}')

# ---- unused helpers: not emitted, not accounted ----
r = compile_source(f'glyph("A") {{ {ALIGN} }}', {'A': RECT})
match('unused-helpers-zero', r, 1)
case('unused-helpers-no-fpgm', r.fpgm_bytecode == b''
     and r.resource.get('helper_slots') == 0,
     f"fpgm={len(r.fpgm_bytecode)}")

# ---- glyph ephemeral overlay: max over glyphs, not sum ----
src = ('glyph("A") { compute { tape<int, 500> t; t[0] = 1; } '
       f'{ALIGN} }} '
       'glyph("B") { compute { tape<int, 300> u; u[0] = 2; } '
       f'{ALIGN} }}')
r = compile_source(src, {'A': RECT, 'B': RECT})
match('glyph-overlay-match', r, 1 + 500)
case('glyph-overlay-max-not-sum',
     r.resource['storage_regions']['glyph_ephemeral'] == 500,
     f"regions={r.resource.get('storage_regions')}")

# ---- frame interference: siblings share, chain stacks ----
params = ', '.join(f'p{i}: int' for i in range(10))
args = ', '.join(str(i) for i in range(10))
sib = (f'fpgm {{ fn f({params}) -> int {{ return p0; }} '
       f'fn g({params}) -> int {{ return p0; }} }} '
       f'prep {{ var x: int = f({args}) + g({args}); }}')
r = compile_source(sib)
match('frame-siblings-match', r)
case('frame-siblings-share',
     r.resource['storage_regions']['frame'] == 10,
     f"regions={r.resource.get('storage_regions')}")
chain = (f'fpgm {{ fn g({params}) -> int {{ return p0; }} '
         f'fn f({params}) -> int {{ return g({args}); }} }} '
         f'prep {{ var x: int = f({args}); }}')
r = compile_source(chain)
match('frame-chain-match', r)
# f frame = 10 params + 9 call-arg spill scratch, g frame 10 below it
case('frame-chain-stacks',
     r.resource['storage_regions']['frame'] == 29,
     f"regions={r.resource.get('storage_regions')}")

# ---- call-arg spill scratch counted ----
src = ('fpgm { fn g(a: int, b: int, c: int) -> int { return a + b + c; } '
       'fn h(a: int, b: int) -> int { return a + b; } '
       'fn f(a: int, b: int) -> int { return a + b; } } '
       'prep { var x: int = f(g(1, 2, 3), h(4, 5)); }')
r = compile_source(src)
match('scratch-match', r)
case('scratch-counted',
     r.resource['storage_regions']['prep_scratch'] == 2,
     f"regions={r.resource.get('storage_regions')}")

# ---- shadow slots counted when asm present ----
src = ('prep { var x: int = 1; var y: int = 2; } '
       'glyph("A") { unsafe(AllowStackGlitch) { '
       f'asm {{ PUSHB[0] 1; PUSHB[0] 99; WS[]; }} }} {ALIGN} }}')
r = compile_source(src, {'A': RECT})
# 既知WSが大域xを指すためS=[x]、shadow=1（asm有無では決まらない）
match('shadow-match', r, 1 + 2 + 1)
case('shadow-counted', r.resource.get('shadow') == 1,
     f"shadow={r.resource.get('shadow')}")

# ---- stab scratch/field vars counted in glyph ephemeral ----
src = ('unsafe(AllowCorruptor) glyph("A") { ' + ALIGN +
       ' stab { interval = 2.frames; stepping = Continuous; '
       'displacement { default = 0.5.px; } } }')
r = compile_source(src, {'A': RECT})
match('stab-match', r)
# Expectation changed (K06 round2 integration): stab accounting is
# a flat 20 slots (spec 5.6.2(8) revised; parallel-RNG generation
# in both profiles).  The old Continuous max(20,16+4P)=32 at P=4
# was dummy padding generation never referenced.
case('stab-vars-counted',
     r.resource['storage_regions']['glyph_ephemeral'] == 20,
     f"regions={r.resource.get('storage_regions')}")

# ---- dead function: no allocation, no resource rejection ----
# tape inside fn is TH045 (spec 3.3) even when dead; dead-fn
# non-allocation is checked with a plain local instead.
src = ('fpgm { fn dead(a: int) -> int { var t: int = a; '
       'return a + t; } } prep { var x: int = 1; }')
r = compile_source(src)
match('dead-fn-not-allocated', r, 2)

# ---- division semantics through relocated helpers (FreeType) ----
from stage2_cases import run_outline
src = ('prep { var x: int = 1000 / 3; } '
       'glyph("A") { compute { var y: int = x; } '
       f'{ALIGN} }}')
r = compile_source(src, {'A': RECT})
match('relocated-helper-match', r)
pts = run_outline(RECT, r.bytecode['A'], ppem=16,
                  prep=r.prep_bytecode, fpgm=r.fpgm_bytecode)
case('relocated-helper-freetype',
     all(p[0][0] == 64 for p in pts.values()), f'{pts}')

print(f'{PASS}/{PASS + FAIL} PASS')
sys.exit(1 if FAIL else 0)
