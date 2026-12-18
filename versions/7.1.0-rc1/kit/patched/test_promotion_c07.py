#!/usr/bin/env python3
"""C07 promotion evidence: Phase order / source order / attributes /
stab Continuous 16x unroll bounds, through the single entry
compile_source() only (no isolated checker/generator calls).

Reference-model scope; acceptance headline PASS 24 / reference 7 /
FAIL 0 unchanged and not added to.  Exit 0 iff all cases pass.
The stab total-instruction cap is a spec-defined runtime stop
(spec 7.2(2)): completion is asserted inside the measured bound
and the pedantic err=139 stop outside it, never claimed as
completion for large P.
"""
import os, struct, sys
_BASE = os.environ.get('TS_VT_DIR', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _BASE); os.chdir(_BASE)
import vtlib
from fullpath import compile_source, restore_default_gs, preserve_scan_seq
from stage2_cases import RECT, run_outline, build_outline_font
from vtlib import op, pushb

PASS = FAIL = 0
def case(name, ok, detail=''):
    global PASS, FAIL
    if ok: PASS += 1; print(f'PASS {name} {detail}')
    else: FAIL += 1; print(f'FAIL {name} {detail}')

def expect(name, src, codes, contours=None):
    r = compile_source(src, contours)
    case(name, r.codes == codes, f'got={r.codes} want={codes}')
    return r

def coords(r, ppem=16):
    return run_outline(RECT, r.bytecode['A'], ppem=ppem,
                       prep=r.prep_bytecode, fpgm=r.fpgm_bytecode)

ALIGN = ('VerticalPair.Leftmost.Outer.AlignToGrid(); '
         'HorizontalBar.Middle.Bottom.AlignToGrid();')
PAIR = ('VerticalPair.Leftmost.AlignToGrid(); '
        'HorizontalBar.Middle.AlignToGrid();')
INNER = 'VerticalPair.Leftmost.Inner'

# ---------- A. Phase order: scrambled source, byte-identical ----------
when = f'when (ppem) {{ in 8..60 => {INNER}.ShiftX(0.5.px), }}'
shift = f'{INNER}.ShiftX(0.5.px);'
r1 = expect('A-scrambled-warnings',
            f'glyph("A") {{ {when} {shift} {ALIGN} }}', ['TH206'])
case('A-trace-2346', r1.phase_trace.get('A') == [2, 2, 3, 4, 6],
     f'{r1.phase_trace}')
r2 = compile_source(f'glyph("A") {{ {ALIGN} {shift} {when} }}')
case('A-byte-identical', r1.bytecode == r2.bytecode and r2.ok)
case('A-freetype-both', coords(r1)['ftrun'] == coords(r1)['ftrun2121'])
stab_d = ('stab { interval = 2.frames; stepping = Discrete; '
          'displacement { default = 0.5.px; } }')
when9 = f'when (ppem) {{ in 9..56 => {INNER}.ShiftX(0.5.px), }}'
ra = compile_source(f'unsafe(AllowCorruptor) glyph("A") '
                    f'{{ {stab_d} {when9} {shift} {ALIGN} }}')
rb = compile_source(f'unsafe(AllowCorruptor) glyph("A") '
                    f'{{ {ALIGN} {shift} {when9} {stab_d} }}')
case('A-scramble-with-stab-identical',
     ra.ok and rb.ok and ra.bytecode == rb.bytecode
     and ra.phase_trace['A'] == [2, 2, 3, 4, 6, 7],
     f'{ra.codes} {ra.phase_trace}')
# AlignToGrid canonical sequence (pair): SVTCA, MDAP[1] outer rep,
# SHP[1] batch, MDRP[0x1D] inner rep, SHP[0] batch -- in that order
rp = compile_source(f'glyph("A") {{ {PAIR} }}')
bc = rp.bytecode['A']
seq = [bc.find(bytes([x])) for x in (0x01, 0x2F, 0x33, 0xDD, 0x32)]
case('A-align-canonical-order',
     rp.ok and seq == sorted(seq) and all(x >= 0 for x in seq),
     f'{seq} {bc.hex()}')

# ---------- B. Phase 3 source-order interleave ----------
base = compile_source(f'glyph("A") {{ {ALIGN} }}')
const1 = compile_source(f'glyph("A") {{ {ALIGN} {INNER}.ShiftX(1.px); }}')
dyn1 = expect('B-dynamic-shift-compiles',
              f'glyph("A") {{ {ALIGN} var d: px = 1.px; '
              f'{INNER}.ShiftX(d); }}', [])
case('B-dynamic-eq-const-coords', coords(dyn1) == coords(const1),
     f"{coords(dyn1)} vs {coords(const1)}")
case('B-shift-moves-inner',
     coords(const1)['ftrun'][1][0] > coords(base)['ftrun'][1][0])
# shift, reassign, shift: amounts are read in source order (1 then 2)
dyn12 = compile_source(
    f'glyph("A") {{ {ALIGN} var d: px = 1.px; {INNER}.ShiftX(d); '
    f'd = 2.px; {INNER}.ShiftX(d); }}')
const12 = compile_source(
    f'glyph("A") {{ {ALIGN} {INNER}.ShiftX(1.px); '
    f'{INNER}.ShiftX(2.px); }}')
case('B-interleave-assign-order',
     dyn12.ok and coords(dyn12) == coords(const12),
     f'{dyn12.codes} {coords(dyn12) if dyn12.ok else None}')
# reversed assignment order gives a different, larger total (2 then 2
# is not used; assign-first reads 2 twice via the same variable)
assign_first = compile_source(
    f'glyph("A") {{ {ALIGN} var d: px = 1.px; d = 2.px; '
    f'{INNER}.ShiftX(d); {INNER}.ShiftX(d); }}')
case('B-order-matters',
     assign_first.ok
     and coords(assign_first)['ftrun'][1][0]
     > coords(dyn12)['ftrun'][1][0])
# compute block interleave (legal Phase 3 dynamic displacement)
comp12 = expect('B-compute-shift-legal',
                f'glyph("A") {{ {ALIGN} compute {{ var d: px = 1.px; '
                f'{INNER}.ShiftX(d); d = 2.px; {INNER}.ShiftX(d); }} }}',
                [])
case('B-compute-eq-direct', coords(comp12) == coords(const12))
# control flow: if true/false, while, for body, for update
iff = compile_source(f'glyph("A") {{ {ALIGN} compute {{ var d: px = 1.px; '
                     f'if (d > 2.px) {{ {INNER}.ShiftX(d); }} }} }}')
ift = compile_source(f'glyph("A") {{ {ALIGN} compute {{ var d: px = 1.px; '
                     f'if (d > 0.px) {{ {INNER}.ShiftX(d); }} }} }}')
case('B-if-false-no-shift', iff.ok and coords(iff) == coords(base))
case('B-if-true-shift', ift.ok and coords(ift) == coords(const1))
whl = compile_source(f'glyph("A") {{ {ALIGN} compute {{ var i: int = 0; '
                     f'while (i < 3) {{ {INNER}.ShiftX(1.px); '
                     f'i = i + 1; }} }} }}')
case('B-while-3x-eq-const12plus1',
     whl.ok and coords(whl)['ftrun'][1][0]
     == coords(const12)['ftrun'][1][0], f'{whl.codes}')
forb = compile_source(f'glyph("A") {{ {ALIGN} compute {{ '
                      f'for (var i: int = 0; i < 3; i = i + 1) '
                      f'{{ {INNER}.ShiftX(1.px); }} }} }}')
case('B-for-body-3x', forb.ok and coords(forb) == coords(whl))
foru = compile_source(f'glyph("A") {{ {ALIGN} compute {{ '
                      f'for (var i: int = 0; i < 3; {INNER}.ShiftX(1.px)) '
                      f'{{ i = i + 1; }} }} }}')
case('B-for-update-3x', foru.ok and coords(foru) == coords(whl),
     f'{foru.codes}')
# asm between shifts; asm axis change must not leak into the shift
asm_mid = compile_source(
    f'glyph("A") {{ {ALIGN} {INNER}.ShiftX(1.px); '
    f'unsafe(AllowStackGlitch) {{ asm {{ SVTCA[0]; }} }} '
    f'{INNER}.ShiftX(1.px); }}')
const11 = compile_source(f'glyph("A") {{ {ALIGN} {INNER}.ShiftX(1.px); '
                         f'{INNER}.ShiftX(1.px); }}')
case('B-asm-between-shifts',
     asm_mid.ok and coords(asm_mid) == coords(const11),
     f'{asm_mid.codes}')
case('B-asm-gs-restore-present',
     restore_default_gs() in asm_mid.bytecode['A'])
# displacement argument evaluated once for an edge (side effect)
call_once = compile_source(
    'prep { var g: int = 0; } '
    'fpgm { fn nxt() -> px { g = g + 1; return 1.px; } } '
    f'glyph("A") {{ {ALIGN} {INNER}.ShiftX(nxt()); '
    f'{INNER}.ShiftX(cast<px>(g)); }}')
case('B-edge-arg-single-eval',
     call_once.ok and coords(call_once) == coords(const11),
     f'{call_once.codes} '
     f"{coords(call_once) if call_once.ok else None}")
# alias / raw_pt / Contour point receivers, dynamic argument
alias = compile_source(f'glyph("A") {{ {ALIGN} val e = {INNER}; '
                       f'var d: px = 1.px; e.ShiftX(d); }}')
case('B-alias-dynamic', alias.ok and coords(alias) == coords(const1),
     f'{alias.codes}')
rawp = compile_source(f'unsafe(RawPoints) glyph("A") {{ {ALIGN} '
                      f'var d: px = 1.px; raw_pt(1).ShiftX(d); '
                      f'raw_pt(2).ShiftX(d); }}')
case('B-rawpt-dynamic', rawp.ok and coords(rawp) == coords(const1),
     f'{rawp.codes}')
# negatives / boundaries
expect('B-static-in-compute-th056',
       f'glyph("A") {{ {ALIGN} compute {{ {INNER}.AlignToGrid(); }} }}',
       ['TH056'])
expect('B-rawpt-compute-noflag-th007',
       f'glyph("A") {{ {ALIGN} compute {{ raw_pt(1).ShiftX(1.px); }} }}',
       ['TH007'])
expect('B-rawpt-compute-flag-ok',
       f'glyph("A") {{ {ALIGN} compute {{ unsafe(RawPoints) '
       f'{{ raw_pt(1).ShiftX(1.px); raw_pt(2).ShiftX(1.px); }} }} }}', [])
expect('B-shift-arg-type-th104',
       f'glyph("A") {{ {ALIGN} {INNER}.ShiftX(1); }}', ['TH104'])
expect('B-th062-compute-shift-interp',
       # references pt0/pt1 share both axes (Baseline Y +
       # unconditional ShiftX), so the raw_pt target is
       # interpolated on X too and the compute ShiftX on the
       # target conflicts with it (TH062, 3.6.1(3))
       'unsafe(RawPoints) glyph("A") { Baseline.AlignToGrid(); '
       'raw_pt(0).ShiftX(1.px); raw_pt(1).ShiftX(1.px); '
       'compute { raw_pt(2).ShiftX(1.px); } '
       'raw_pt(2).InterpolateBetween(raw_pt(0), raw_pt(1)); }',
       ['TH062'])
expect('B-dof-unconditional-compute-shift',
       'glyph("A") { HorizontalBar.Middle.Bottom.AlignToGrid(); '
       f'compute {{ {INNER}.ShiftX(1.px); }} }}', [])
expect('B-dof-conditional-no-anchor',
       'glyph("A") { HorizontalBar.Middle.Bottom.AlignToGrid(); '
       f'compute {{ var d: px = 1.px; if (d > 0.px) '
       f'{{ {INNER}.ShiftX(d); }} }} }}', ['TH002'])
case('B-storage-match', dyn12.resource.get('storage_match') is True
     and call_once.resource.get('storage_match') is True,
     f"{dyn12.resource.get('storage')} "
     f"{call_once.resource.get('storage')}")

# ---------- C. Attributes ----------
r = compile_source(f'glyph("A") {{ {PAIR} }}')
case('C-render-default-gasp',
     r.codes == [] and r.render['gasp'] == 0x000F
     and r.tables['gasp'] == struct.pack('>HHHH', 1, 1, 0xFFFF, 0x000F))
r = compile_source(f'[Render()] glyph("A") {{ {PAIR} }}')
case('C-render-empty-all-false',
     r.codes == [] and r.render['gasp'] == 0
     and r.tables['gasp'][-2:] == b'\x00\x00')
r = compile_source('[Render(GridFit = true, ClearType = true)] '
                   f'glyph("A") {{ {PAIR} }}')
case('C-render-partial-unspecified-false',
     r.codes == [] and r.render['gasp'] == 0x0009)
r = compile_source('[Render(GridFit = true, Grayscale = true, '
                   'SymmetricGridFit = true, ClearType = true, '
                   f'PreserveClearTypeV40 = true)] glyph("A") {{ {PAIR} }}')
case('C-render-v40-gasp-unaffected-instctrl-suppressed',
     r.codes == [] and r.render['gasp'] == 0x000F
     and b'\x8e' not in r.prep_bytecode, f'{r.prep_bytecode.hex()}')
r = compile_source(f'glyph("A") {{ {PAIR} }}')
case('C-instctrl-head-default',
     r.prep_bytecode[:4] == bytes([0xB1, 4, 3, 0x8E]))
expect('C-render-duplicate-th039',
       '[Render(GridFit = true)] [Render()] glyph("A") { }', ['TH039'])
expect('C-render-duplicate-param-th030',
       '[Render(GridFit = true, GridFit = false)] glyph("A") { }',
       ['TH030'])
expect('C-render-unknown-param-th030',
       '[Render(Bogus = true)] glyph("A") { }', ['TH030'])
expect('C-render-nonbool-th030',
       '[Render(GridFit = 1)] glyph("A") { }', ['TH030'])
expect('C-unknown-attribute-th001', '[Foo] glyph("A") { }', ['TH001'])
r = expect('C-preserve-unsafe-glyph',
           f'[PreserveNativeOutlines] unsafe(AllowCorruptor) '
           f'glyph("A") {{ {PAIR} }}', [])
bc = r.bytecode['A']
case('C-preserve-phase1-scan-mdap0',
     r.phase_trace['A'][0] == 1 and preserve_scan_seq() in bc
     and 0x2E in bc and 0x2F not in bc and 0xC0 in bc and 0xDD not in bc,
     f'{r.phase_trace} {bc.hex()}')
r = compile_source(f'[PreserveNativeOutlines] glyph("A") {{ {PAIR} '
                   f'unsafe(AllowStackGlitch) '
                   f'{{ asm {{ PUSHB[0] 1; POP[]; }} }} }}')
bc = r.bytecode['A']
scan_at = [i for i in range(len(bc))
           if bc.startswith(preserve_scan_seq(), i)]
case('C-preserve-asm-scan-reissue-after-gs-restore',
     r.ok and len(scan_at) == 2
     and bc.find(restore_default_gs()) < scan_at[1],
     f'{r.codes} {scan_at}')
r = compile_source('[PreserveNativeOutlines] glyph("A") { }', {'A': []})
case('C-preserve-empty-contour-no-output',
     r.codes == [] and r.bytecode['A'] == b''
     and r.prep_bytecode == b'', f'{r.codes} {r.prep_bytecode.hex()}')
expect('C-preserve-duplicate-th001',
       '[PreserveNativeOutlines] [PreserveNativeOutlines] '
       'glyph("A") { }', ['TH001'])

# ---------- D. stab Continuous 16x unroll bounds ----------
def subdiv(p):
    pts, per = [], p // 4
    for i in range(per): pts.append((100 + 400 * i // per, 0, 1))
    for i in range(per): pts.append((500, 700 * i // per, 1))
    for i in range(per): pts.append((500 - 400 * i // per, 700, 1))
    for i in range(per): pts.append((100, 700 - 700 * i // per, 1))
    return [pts]

STAB = ('unsafe(AllowCorruptor) glyph("A") { ' + PAIR +
        ' stab { interval = 10.frames; stepping = Continuous; '
        'displacement { default = 0.5.px; } } }')

def decode(code):
    out, i = [], 0
    while i < len(code):
        op_, start, vals = code[i], i, []
        i += 1
        if 0xB0 <= op_ <= 0xB7:
            n = op_ - 0xB0 + 1; vals = list(code[i:i + n]); i += n
        elif 0xB8 <= op_ <= 0xBF:
            n = op_ - 0xB8 + 1
            vals = [int.from_bytes(code[i + 2 * j:i + 2 * j + 2],
                                   'big', signed=True)
                    for j in range(n)]
            i += 2 * n
        elif op_ in (0x40, 0x41):
            n = code[i]; i += 1
            if op_ == 0x40:
                vals = list(code[i:i + n]); i += n
            else:
                vals = [int.from_bytes(code[i + 2 * j:i + 2 * j + 2],
                                       'big', signed=True)
                        for j in range(n)]
                i += 2 * n
        out.append((start, op_, vals))
    assert i == len(code)
    return out

r32 = compile_source(STAB, {'A': subdiv(32)})
r96 = compile_source(STAB, {'A': subdiv(96)})
case('D-stab-code-o1-in-p',
     r32.ok and r96.ok
     and abs(len(r96.bytecode['A']) - len(r32.bytecode['A'])) < 256,
     f"{len(r32.bytecode.get('A', b''))} vs "
     f"{len(r96.bytecode.get('A', b''))}")
case('D-stab-storage-canonical',
     r96.resource['storage'] - r32.resource['storage'] == 4 * 64
     and r32.resource['storage_match'] and r96.resource['storage_match'],
     f"{r32.resource['storage']} vs {r96.resource['storage']}")
# exactly one backward jump in the glyph program (the 16x loop
# back-edge, executed ceil(P/16) times) and no jumps at all in the
# shared helpers it calls: backward-jump count is ceil(P/16),
# far under min(100*ng, 100+10*(npts-1)) for every P where the
# total-instruction cap allows completion at all.
glyph_ins = decode(r32.bytecode['A'])
back = []
last = None
for off, op_, vals in glyph_ins:
    if vals: last = vals[-1]
    if op_ in (0x1C, 0x78, 0x79) and last is not None and last < 0:
        back.append((off, last))
fpgm_ins = decode(r32.fpgm_bytecode)
helper_jumps = [op_ for _o, op_, _v in fpgm_ins
                if op_ in (0x1C, 0x78, 0x79)]
case('D-one-backward-jump-helpers-jumpless',
     len(back) == 1 and helper_jumps == [],
     f'back={back} helper_jumps={len(helper_jumps)}')
# completion inside the measured bound, spec-defined stop outside
set_t5 = pushb([0]) + pushb([5]) + op('WS')  # host time t=5, r=5/10
def ft_errs(p, prep, flags):
    r = compile_source(STAB, {'A': subdiv(p)})
    assert r.ok, r.codes
    errs = []
    with vtlib.temp_ttf('c07stab-') as path:
        build_outline_font(path, subdiv(p), r.bytecode['A'],
                           prep=prep(r), fpgm=r.fpgm_bytecode)
        for b in ('ftrun', 'ftrun2121'):
            vtlib.FTRUN = './' + b
            res, _ = vtlib.run(path, ppem=16, interp=35,
                               flags=flags, gids=(1,))
            errs.append(res[0]['err'])
    return errs

case('D-stab-p52-t5-completes-both',
     ft_errs(52, lambda r: r.prep_bytecode + set_t5,
             0x8000 | 0x8 | 0x80) == [0, 0])
case('D-stab-p68-t0-completes-both',
     ft_errs(68, lambda r: r.prep_bytecode,
             0x8000 | 0x8 | 0x80) == [0, 0])
case('D-stab-p80-pedantic-stop-139-both',
     ft_errs(80, lambda r: r.prep_bytecode,
             0x8000 | 0x8 | 0x80) == [139, 139])
case('D-stab-p80-default-mode-err0',
     ft_errs(80, lambda r: r.prep_bytecode, 0x8000 | 0x8) == [0, 0])

print(f'\n{PASS}/{PASS + FAIL} PASS (reference-model scope; '
      f'acceptance headline unchanged)')
print('FAIL unintegrated: stab Continuous completion beyond the '
      'FreeType ~1M total-instruction cap is a spec-defined '
      'runtime stop (7.2(2)), not completion; measured bound '
      'P<=52 at r=5/k=10, P<=68 at r=0 for this generation')
sys.exit(0 if FAIL == 0 else 1)
