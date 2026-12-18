#!/usr/bin/env python3
"""K06 (fullpath when): MatchRange literal forms, parenthesized
receivers, and canonical EdgeRef when generation.

- Leading-zero MatchRange bounds (<016, in 09..56) are decimal,
  not a ValueError crash.
- Hex non-`in` bounds (<0x10, ==0x10, ...) are accepted, not a
  false TH004 from the stage-4 Checker.
- A parenthesized receiver in a when arm is accepted and
  generated exactly as in Phase 3, not TH014.
- EdgeRef when generation is canonical (spec 5.4(5)): native
  DELTAP in <=127 (arg, pt) pair batches per band, promoted /
  out-of-band SHPIX via one s_tmp pre-store plus <=254-point
  SLOOP batches, with resource peak/storage accounting linked
  (a 300-vertex edge in 9..56 is not TH111).
- Modify source conversion (modify/source.py when interval
  conversion only) accepts the same three forms and converts to
  the same ops/instructions as the plain form.  Modify bytecode
  batching itself is generate.py's separate assignment and is
  not asserted here.

Reference-model scope; no GA/freeze/completion declaration.
Exit 0 iff all pass (known unintegrated areas print as FAIL).
"""
import os, sys, tempfile
from pathlib import Path

_BASE = os.environ.get('TS_VT_DIR', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _BASE)
sys.path.insert(0, str(Path(_BASE).parent.parent / 'modify'))
os.chdir(_BASE)
from fullpath import Compiler, compile_source, UNINTEGRATED
from stage2_cases import RECT, run_outline
import modify_proto as mp
import source as srcmod
from fontTools.ttLib import TTFont

PASS = FAIL = 0
def case(name, ok, detail=''):
    global PASS, FAIL
    if ok: PASS += 1; print(f'PASS {name} {detail}')
    else: FAIL += 1; print(f'FAIL {name} {detail}')

ALIGN = ('VerticalPair.Leftmost.Outer.AlignToGrid(); '
         'HorizontalBar.Middle.Bottom.AlignToGrid();')
INNER = 'VerticalPair.Leftmost.Inner'

def when_src(arm, disp='0.5.px', recv=INNER, pre=''):
    return (f'{pre}glyph("A") {{ {ALIGN} when (ppem) {{ {arm} => '
            f'{recv}.ShiftX({disp}); }} }}')

def equiv(name, src_a, src_b, contours=None):
    """Same diagnostics, bytecode, peak and storage."""
    try:
        a = compile_source(src_a, contours)
        b = compile_source(src_b, contours)
    except Exception as e:  # a crash is a FAIL, never hidden
        case(name, False, f'EXC {type(e).__name__}: {e}')
        return None
    ok = (a.codes == b.codes and a.bytecode == b.bytecode
          and a.resource.get('peak') == b.resource.get('peak')
          and a.resource.get('storage') == b.resource.get('storage')
          and a.resource.get('storage_match') is True
          and not a.resource.get('unplanned_slots'))
    case(name, ok,
         f'codes={a.codes}/{b.codes} bc={len(a.bytecode.get("A", b""))}'
         f'/{len(b.bytecode.get("A", b""))} '
         f'peak={a.resource.get("peak")} '
         f'storage={a.resource.get("storage")}')
    return a

def expect(name, src, codes, contours=None):
    try:
        r = compile_source(src, contours)
    except Exception as e:
        case(name, False, f'EXC {type(e).__name__}: {e}')
        return None
    case(name, r.codes == codes, f'got={r.codes} want={codes}')
    return r

# ---------- (1) leading-zero MatchRange bounds are decimal ----------
for arm, plain in (('<016', '<16'), ('<=016', '<=16'),
                   ('>056', '>56'), ('>=057', '>=57'),
                   ('==016', '==16'), ('in 09..056', 'in 9..56'),
                   ('in 009..00056', 'in 9..56'), ('<000', '<0')):
    equiv(f'leading-zero {arm}', when_src(arm), when_src(plain))
expect('leading-zero-huge-th049',
       when_src('in 09..02147483648'), ['TH049'])
expect('leading-zero-dead-th235', when_src('<000'), ['TH235'])

# ---------- (2) hex non-in MatchRange bounds ----------
for arm, plain in (('<0x10', '<16'), ('<=0x10', '<=16'),
                   ('>0x38', '>56'), ('>=0x39', '>=57'),
                   ('==0x10', '==16'), ('< 0x10', '< 16'),
                   ('in 0x9..0x38', 'in 9..56')):
    equiv(f'hex {arm}', when_src(arm), when_src(plain))
expect('hex-huge-th049', when_src('<0x80000000'), ['TH049'])
# a bound-looking comment must not be rewritten / must not fire
equiv('hex-in-comment',
      f'glyph("A") {{ {ALIGN} /* <0x10 => x.ShiftX(9.px); */ '
      f'when (ppem) {{ in 9..56 => {INNER}.ShiftX(0.5.px); }} }}',
      when_src('in 9..56'))
# hex bound with a block action and an alias receiver
equiv('hex-block-alias',
      f'glyph("A") {{ {ALIGN} val e = {INNER}; '
      f'when (ppem) {{ <0x10 => {{ e.ShiftX(1.px); }} }} }}',
      f'glyph("A") {{ {ALIGN} val e = {INNER}; '
      f'when (ppem) {{ <16 => {{ e.ShiftX(1.px); }} }} }}')

# ---------- (3) parenthesized receiver in when ----------
for recv, plain in ((f'({INNER})', INNER),
                    (f'(({INNER}))', INNER),
                    ('(VerticalPair.Leftmost).Inner', INNER),
                    ('(Baseline)', 'Baseline')):
    method = 'ShiftY' if plain == 'Baseline' else 'ShiftX'
    equiv(f'paren-when {recv}',
          f'glyph("A") {{ {ALIGN} when (ppem) {{ in 9..56 => '
          f'{recv}.{method}(0.5.px); }} }}',
          f'glyph("A") {{ {ALIGN} when (ppem) {{ in 9..56 => '
          f'{plain}.{method}(0.5.px); }} }}')
equiv('paren-when-alias',
      f'glyph("A") {{ {ALIGN} val e = {INNER}; '
      f'when (ppem) {{ in 9..56 => (e).ShiftX(0.5.px); }} }}',
      when_src('in 9..56'))
equiv('paren-when-alias-member',
      f'glyph("A") {{ {ALIGN} val e = VerticalPair.Leftmost; '
      f'when (ppem) {{ in 9..56 => (e).Inner.ShiftX(0.5.px); }} }}',
      when_src('in 9..56'))
equiv('paren-when-contour',
      f'glyph("A") {{ {ALIGN} when (ppem) {{ in 9..56 => '
      f'(Contour[0].Extremes.Top).ShiftY(0.5.px); }} }}',
      f'glyph("A") {{ {ALIGN} when (ppem) {{ in 9..56 => '
      f'Contour[0].Extremes.Top.ShiftY(0.5.px); }} }}')
equiv('paren-when-spaces',
      f'glyph("A") {{ {ALIGN} when (ppem) {{ in 9..56 => '
      f'( {INNER} ) . ShiftX ( 0.5.px ) ; }} }}',
      when_src('in 9..56'))
# Phase 3 parenthesized receiver: accepted AND generated
equiv('paren-phase3-generated',
      f'glyph("A") {{ {ALIGN} ({INNER}).ShiftX(0.5.px); }}',
      f'glyph("A") {{ {ALIGN} {INNER}.ShiftX(0.5.px); }}')
# non-geometric / inapplicable parenthesized actions stay TH014
for body in ('(1).ShiftX(0.5.px);', '(foo).ShiftX(0.5.px);',
             f'({INNER}).AlignToGrid();', '(1);', f'({INNER});'):
    expect(f'paren-when-th014 {body}',
           f'glyph("A") {{ {ALIGN} when (ppem) {{ in 9..56 => '
           f'{body} }} }}', ['TH014'])

# ---------- (4) canonical DELTAP / SHPIX batches ----------
def decode(code):
    """Minimal stack simulation of a when fragment: returns
    (peak, events) with DELTAP pair batches, SHPIX batch sizes,
    WS/RS counts.  Only the opcodes the fragment emits."""
    stack, peak, events, i = [], 0, [], 0
    def push(v):
        nonlocal peak
        stack.append(v); peak = max(peak, len(stack))
    while i < len(code):
        b = code[i]; i += 1
        if 0xB0 <= b <= 0xB7:      # PUSHB
            for _ in range(b - 0xB0 + 1):
                push(code[i]); i += 1
        elif 0xB8 <= b <= 0xBF:    # PUSHW
            for _ in range(b - 0xB8 + 1):
                v = int.from_bytes(code[i:i + 2], 'big', signed=True)
                i += 2; push(v)
        elif b in (0x5D, 0x71, 0x72):  # DELTAP1..3
            k = stack.pop()
            pairs = [(stack[-2 * (j + 1)], stack[-2 * j - 1])
                     for j in range(k)]
            del stack[-2 * k:]
            events.append(('DELTAP', b, pairs))
        elif b == 0x17:            # SLOOP
            events.append(('SLOOP', stack.pop()))
        elif b == 0x38:            # SHPIX
            disp = stack.pop()
            n = [e[1] for e in events if e[0] == 'SLOOP']
            cnt = n[-1] if n and events[-1][0] != 'SHPIX' else 1
            pts = stack[-cnt:]; del stack[-cnt:]
            events.append(('SHPIX', list(pts), disp))
        elif b == 0x42:            # WS
            val = stack.pop(); slot = stack.pop()
            events.append(('WS', slot, val))
        elif b == 0x43:            # RS
            slot = stack.pop(); push(('RS', slot))
            events.append(('RS', slot))
        elif b == 0x60:            # ADD (PushConst32 synthesis)
            y = stack.pop(); x = stack.pop(); push(x + y)
        elif b == 0x4B:            # MPPEM
            push(('MPPEM',))
        elif b in (0x51, 0x53, 0x5A, 0x5B):  # LTEQ/GTEQ/AND/OR
            stack.pop(); stack.pop(); push(('cond',))
        elif b in (0x00, 0x01, 0x58, 0x59):  # SVTCA/IF/EIF
            if b == 0x58:
                stack.pop()
            events.append(('op', b))
        else:
            raise AssertionError(f'unexpected opcode {b:#x}')
    return peak, events, stack

comp = Compiler('', None)
pts300 = list(range(1, 301))

# DELTAP: 300 pts x 48 ppem, <=127 pairs per band batch
frag = comp._when_fragment(pts300, 'X', [(9, 56)], 32, 0, 0)
peak, events, stack = decode(frag)
deltap = [e for e in events if e[0] == 'DELTAP']
pairs = [p for e in deltap for p in e[2]]
want_pairs = set()
for ppem in range(9, 57):
    band = 0 if ppem <= 24 else 1 if ppem <= 40 else 2
    arg = ((ppem - (9 + 16 * band)) << 4) | 11  # disp 32: mag 7+4
    want_pairs |= {(arg, pt) for pt in pts300}
case('deltap-127-pair-batches',
     peak == 255 and not stack
     and all(len(e[2]) <= 127 for e in deltap)
     and len(pairs) == 300 * 48 and set(pairs) == want_pairs
     and [e[1] for e in deltap] == sorted(e[1] for e in deltap),
     f'batches={len(deltap)} max={max(len(e[2]) for e in deltap)} '
     f'pairs={len(pairs)} peak={peak} len={len(frag)}')

# promoted SHPIX: one s_tmp store, 254+46 batches, RS per batch
frag = comp._when_fragment(pts300, 'X', [(9, 56)], 36, 0, 0, s_tmp=1)
peak, events, stack = decode(frag)
shpix = [e for e in events if e[0] == 'SHPIX']
case('shpix-s_tmp-254-batches',
     peak == 255 and not stack
     and [e for e in events if e[0] == 'WS'] == [('WS', 1, 36)]
     and events.index(('WS', 1, 36)) < events.index(shpix[0])
     and [len(e[1]) for e in shpix] == [254, 46]
     and [pt for e in shpix for pt in e[1]] == pts300
     and all(e[2] == ('RS', 1) for e in shpix)
     and len([e for e in events if e[0] == 'RS']) == 2,
     f'batches={[len(e[1]) for e in shpix]} peak={peak} '
     f'len={len(frag)}')

# out-of-band split: DELTAP in band + conditional SHPIX store/batch
frag = comp._when_fragment(pts300, 'X', [(8, 60)], 32, 0, 0, s_tmp=1)
peak, events, stack = decode(frag)
case('shpix-out-of-band-split',
     peak == 255 and not stack
     and len([p for e in events if e[0] == 'DELTAP'
              for p in e[2]]) == 300 * 48
     and [len(e[1]) for e in events if e[0] == 'SHPIX'] == [254, 46]
     and [e for e in events if e[0] == 'WS'] == [('WS', 1, 32)],
     f'peak={peak} len={len(frag)}')

# single point promoted: direct form, no s_tmp / SLOOP
frag = comp._when_fragment([7], 'X', [(9, 56)], 36, 0, 0, s_tmp=1)
peak, events, stack = decode(frag)
case('shpix-single-point-direct',
     [e for e in events if e[0] == 'SHPIX'] == [('SHPIX', [7], 36)]
     and not [e for e in events if e[0] in ('WS', 'RS', 'SLOOP')],
     f'events={events}')

# resource accounting: peak / storage linkage
r = expect('res-deltap-rect', when_src('in 9..56'), [])
case('res-deltap-rect-peak-storage',
     r.resource['peak'] == 65 and r.resource['storage'] == 1
     and r.resource['storage_match'] is True
     and not r.resource['unplanned_slots'],
     f"peak={r.resource['peak']} storage={r.resource['storage']}")
r = expect('res-promoted-rect', when_src('in 9..56', '0.5625.px'),
           ['TH237'])
case('res-promoted-rect-peak-storage',
     r.resource['peak'] == 3 and r.resource['storage'] == 2
     and r.resource['storage_match'] is True
     and not r.resource['unplanned_slots'],
     f"peak={r.resource['peak']} storage={r.resource['storage']}")
r = expect('res-out-of-band-rect', when_src('<16', '1.px'), ['TH206'])
case('res-out-of-band-rect-peak-storage',
     r.resource['peak'] == 29 and r.resource['storage'] == 2,
     f"peak={r.resource['peak']} storage={r.resource['storage']}")
# zero / fully shadowed promoted arms reserve no s_tmp
# (round8 K06 peak uniformization: the AlignToGrid expression
# statements now carry an expression-statement floor of 1 --
# the generated MDAP column really pushes the point index,
# spec 5.2 Phase 2 batch peak max((j-1)+w(pt)) >= 1 -- so
# peak is 1, not the old undercounted 0; storage is unchanged)
r = expect('res-zero-disp-no-s_tmp', when_src('in 8..60', '0.px'), [])
case('res-zero-disp-storage',
     r.resource['storage'] == 1 and r.resource['peak'] == 1,
     f"peak={r.resource['peak']} storage={r.resource['storage']}")
r = expect('res-shadowed-promoted-no-s_tmp',
           f'glyph("A") {{ {ALIGN} when (ppem) {{ '
           f'in 9..56 => {INNER}.ShiftX(0.5.px); '
           f'in 9..56 => {INNER}.ShiftX(0.5625.px); }} }}',
           ['TH235'])
case('res-shadowed-promoted-storage',
     r.resource['storage'] == 1,
     f"storage={r.resource['storage']}")

# illegal placement generates nothing: no s_tmp; peak is the
# AlignToGrid floor 1 above, not a when contribution
r = expect('res-illegal-placement-no-s_tmp',
           f'glyph("A") {{ {ALIGN} compute {{ when (ppem) {{ '
           f'<0x10 => {INNER}.ShiftX(1.px); }} }} }}', ['TH056'])
case('res-illegal-placement-storage',
     r.resource['storage'] == 1 and r.resource['peak'] == 1,
     f"peak={r.resource['peak']} storage={r.resource['storage']}")

# 300-vertex edge: in 9..56 is not TH111 (DELTAP), promoted and
# out-of-band forms fit too, peak/storage accounted
contour300 = [[(100, 0, 1)] + [(900, 4 * i, 1) for i in range(300)]
              + [(100, 1196, 1)]]
for arm, disp, codes, storage in (
        ('in 9..56', '0.5.px', [], 1),
        ('in 9..56', '0.5625.px', ['TH237'], 2),
        ('in 8..60', '0.5.px', ['TH206'], 2),
        ('<016', '1.px', ['TH206'], 2),
        ('<0x10', '1.px', ['TH206'], 2)):
    r = expect(f'300pt {arm} {disp}', when_src(arm, disp), codes,
               contours={'A': contour300})
    case(f'300pt {arm} {disp} resource',
         'TH111' not in r.codes
         and 0 < len(r.bytecode.get('A', b'')) <= 65535
         and r.resource['peak'] == 255
         and r.resource['storage'] == storage
         and r.resource['storage_match'] is True
         and not r.resource['unplanned_slots'],
         f"bc={len(r.bytecode.get('A', b''))} "
         f"peak={r.resource['peak']} storage={r.resource['storage']}")

# FreeType: batched DELTAP / SHPIX move every edge vertex alike
base = compile_source(f'glyph("A") {{ {ALIGN} }}',
                      {'A': contour300})
for name, arm, disp, ppem, want_zero in (
        ('ft-300-deltap', 'in 9..16', '0.5.px', 16, False),
        ('ft-300-deltap-out', 'in 9..16', '0.5.px', 8, True),
        ('ft-300-shpix-promoted', 'in 9..56', '0.5625.px', 16, False),
        ('ft-300-shpix-out-of-band', 'in 57..60', '0.5.px', 60, False)):
    r = compile_source(when_src(arm, disp), {'A': contour300})
    a = run_outline(contour300, base.bytecode['A'], ppem=ppem,
                    prep=base.prep_bytecode)
    b = run_outline(contour300, r.bytecode['A'], ppem=ppem,
                    prep=r.prep_bytecode)
    dxs = {k: {b[k][i][0] - a[k][i][0] for i in range(1, 301)}
           for k in b}
    case(name,
         all(len(v) == 1 for v in dxs.values())
         and all((next(iter(v)) == 0) == want_zero
                 for v in dxs.values()),
         f'ppem={ppem} dx={dxs}')

# ---------- Modify source conversion (source.py when only) ----------
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
M_ALIGN = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
           'Baseline.AlignToGrid(); %s }')
font = TTFont(DEJAVU)
def modify_ops(body):
    prog = srcmod.program_from_source(
        font, M_ALIGN % body, mp.ModifyConfig())
    return [gp.ops for gp in prog.glyphs]
for name, body, plain in (
        ('leading-zero',
         'when (ppem) { <016 => '
         'VerticalPair.Rightmost.Outer.ShiftX(1.px); }',
         'when (ppem) { <16 => '
         'VerticalPair.Rightmost.Outer.ShiftX(1.px); }'),
        ('leading-zero-in',
         'when (ppem) { in 09..56 => '
         'VerticalPair.Rightmost.Outer.ShiftX(1.px); }',
         'when (ppem) { in 9..56 => '
         'VerticalPair.Rightmost.Outer.ShiftX(1.px); }'),
        ('hex-non-in',
         'when (ppem) { ==0x10 => '
         'VerticalPair.Rightmost.Outer.ShiftX(1.px); }',
         'when (ppem) { ==16 => '
         'VerticalPair.Rightmost.Outer.ShiftX(1.px); }'),
        ('paren-receiver',
         'when (ppem) { in 9..56 => '
         '(VerticalPair.Rightmost.Outer).ShiftX(1.px); }',
         'when (ppem) { in 9..56 => '
         'VerticalPair.Rightmost.Outer.ShiftX(1.px); }'),
        ('paren-member',
         'when (ppem) { in 9..56 => '
         '(VerticalPair.Rightmost).Outer.ShiftX(1.px); }',
         'when (ppem) { in 9..56 => '
         'VerticalPair.Rightmost.Outer.ShiftX(1.px); }'),
        ('paren-alias-hex',
         'val e = VerticalPair.Rightmost.Outer; '
         'when (ppem) { <0x10 => (e).ShiftX(1.px); }',
         'when (ppem) { <16 => '
         'VerticalPair.Rightmost.Outer.ShiftX(1.px); }')):
    try:
        got, want = modify_ops(body), modify_ops(plain)
        case(f'modify-convert {name}', got == want and bool(got),
             f'ops={got}')
    except Exception as e:
        case(f'modify-convert {name}', False,
             f'EXC {type(e).__name__} {getattr(e, "code", "")}: {e}')

# one end-to-end Modify pair: hex + paren == plain instructions
def glyph_instr(path):
    f = TTFont(path)
    prog = getattr(f['glyf']['H'], 'program', None)
    return bytes(prog.getBytecode()) if prog is not None else b''
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    results = []
    for i, body in enumerate((
            'when (ppem) { <0x10 => '
            '(VerticalPair.Rightmost.Outer).ShiftX(1.px); }',
            'when (ppem) { <16 => '
            'VerticalPair.Rightmost.Outer.ShiftX(1.px); }')):
        out = td / f'm{i}.ttf'
        g = srcmod.modify_source(DEJAVU, out, mp.ModifyConfig(),
                                 M_ALIGN % body)
        results.append((g.warnings, glyph_instr(out)))
    case('modify-end-to-end hex+paren',
         results[0] == results[1] and bool(results[0][1]),
         f'warnings={results[0][0]} len={len(results[0][1])}')

print(f'{PASS}/{PASS+FAIL} PASS (reference-model scope; '
      'acceptance headline unchanged)')
for u in UNINTEGRATED:
    print(f'FAIL unintegrated: {u}')
sys.exit(0 if FAIL == 0 else 1)
