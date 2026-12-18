#!/usr/bin/env python3
"""E09 promotion test: short-circuit / MayLeakAsm merge TH115.

Single entry compile_source() throughout (Modify: source entry
program_from_source).  Rule under test (spec draft 5.1, rc64):
a statement-level asm block is accepted only with statically
known net 0 and no underflow; leak, underflow, and every
unknown-effect form (undecodable BYTE, absolute CALL/LOOPCALL,
non-constant loop/delta count, IF/ELSE merge mismatch, jump /
FDEF / IDEF / DEBUG / GETVARIATION, dynamic CINDEX/MINDEX) is
TH115 -- except a Modify-profile absolute CALL/LOOPCALL, which
the profile phase stops as TH073.  Decodable BYTE and constant
loop/delta operands are resolved, not diagnosed.  GS restore is
the exact 42-byte RestoreDefaultGS (spec 5.5.3(8)) at glyph
Phase-3 exit, prep end, and asm-fn entry/exit, with the preserve
scan re-issue after it.  Observable behaviour is executed on
both FreeType builds (ftrun / ftrun2121).

Reference-model scope; acceptance headline PASS 24 / reference 7
/ FAIL 0 unchanged, not folded in.  Exit 0 iff all pass.
"""
import os, sys
_BASE = os.environ.get('TS_VT_DIR', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _BASE); os.chdir(_BASE)
from fullpath import compile_source, restore_default_gs, preserve_scan_seq
from stage2_cases import RECT, run_outline

PASS = FAIL = 0
def case(name, ok, detail=''):
    global PASS, FAIL
    if ok: PASS += 1; print(f'PASS {name} {detail}')
    else: FAIL += 1; print(f'FAIL {name} {detail}')

ALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid();')

def asm_codes(a, pre=''):
    r = compile_source(pre + 'glyph("A") { unsafe(AllowStackGlitch) '
                       f'{{ asm {{ {a} }} }} {ALIGN} }}')
    return r

def expect(name, a, want, pre=''):
    r = asm_codes(a, pre)
    case(name, r.codes == want, f'{r.codes} want={want} {r.asm_effects}')

# ---- known-effect asm: accepted (positive / boundary) ----
expect('known-balanced', 'PUSHB[0] 1; POP[];', [])
expect('known-byte-decoded', 'BYTE 0xB0, 1, 0x21;', [])
expect('known-byte-npushw', 'BYTE 0x41, 1, 0x01, 0x00, 0x21;', [])
expect('known-byte-gpv', 'BYTE 0x0C; POP[]; POP[];', [])
expect('known-byte-shpix-loop1', 'BYTE 0xB1, 3, 64, 0x38;', [])
expect('known-sloop-shp', 'PUSHB[0] 2; SLOOP[]; PUSHB[1] 0, 1; SHP[1];', [])
expect('known-sloop-ip', 'PUSHB[0] 2; SLOOP[]; PUSHB[1] 0, 1; IP[];', [])
expect('known-sloop-alignrp',
       'PUSHB[0] 2; SLOOP[]; PUSHB[1] 0, 1; ALIGNRP[];', [])
expect('known-sloop-shpix-k-plus-1',
       'PUSHB[0] 2; SLOOP[]; PUSHB[1] 0, 1; PUSHB[0] 64; SHPIX[];', [])
expect('known-deltap-const', 'PUSHB[1] 9, 0; PUSHB[0] 1; DELTAP1[];', [])
expect('known-deltac-const', 'PUSHB[1] 9, 0; PUSHB[0] 1; DELTAC1[];', [])
expect('known-delta-zero', 'PUSHB[0] 0; DELTAP1[];', [])
expect('known-if-else-match',
       'PUSHB[0] 1; IF[]; PUSHB[0] 2; POP[]; ELSE[]; '
       'PUSHB[0] 3; POP[]; EIF[];', [])
expect('known-if-noelse-match', 'PUSHB[0] 1; IF[]; PUSHB[0] 2; POP[]; EIF[];', [])
expect('known-nested-if',
       'PUSHB[0] 1; IF[]; PUSHB[0] 1; IF[]; PUSHB[0] 2; POP[]; '
       'EIF[]; ELSE[]; PUSHB[0] 3; POP[]; EIF[];', [])
expect('known-cindex-const', 'PUSHB[1] 7, 1; CINDEX[]; POP[]; POP[];', [])
expect('known-mindex-const',
       'PUSHB[1] 7, 8; PUSHB[0] 2; MINDEX[]; POP[]; POP[];', [])
expect('known-even-odd-scfs',
       'PUSHB[0] 3; EVEN[]; POP[]; PUSHB[0] 3; ODD[]; POP[]; '
       'PUSHB[1] 0, 0; SCFS[];', [])
expect('known-suffixed-shp0', 'PUSHB[0] 0; SHP0[];', [])
expect('known-arith-const-fold-call-count',
       'PUSHB[1] 1, 1; ADD[]; SLOOP[]; PUSHB[1] 0, 1; SHP[1];', [])

# ---- leak / underflow: TH115 ----
expect('leak', 'PUSHB[0] 1;', ['TH115'])
expect('underflow', 'POP[];', ['TH115'])
expect('byte-leak', 'BYTE 0xB0, 1;', ['TH115'])
expect('byte-underflow', 'BYTE 0xFF;', ['TH115'])
expect('shpix-short-by-one',
       'PUSHB[0] 2; SLOOP[]; PUSHB[1] 3, 64; SHPIX[];', ['TH115'])
expect('cindex-const-oob', 'PUSHB[1] 7, 5; CINDEX[]; POP[]; POP[];',
       ['TH115'])

# ---- unknown effect: TH115 (the E09 residual, now diagnosed) ----
expect('byte-truncated-push', 'BYTE 0xB0;', ['TH115'])
expect('byte-truncated-npush', 'BYTE 0x40, 3, 1;', ['TH115'])
expect('byte-reserved-opcode', 'BYTE 0x83;', ['TH115'])
expect('byte-call', 'BYTE 0xB0, 5, 0x2B;', ['TH115'])
expect('byte-dynamic-sloop', 'BYTE 0x4B, 0x17, 0xB0, 0, 0x33;', ['TH115'])
expect('byte-debug', 'BYTE 0x4F;', ['TH115'])
expect('byte-getvariation', 'BYTE 0x91;', ['TH115'])
expect('byte-idef', 'BYTE 0xB0, 1, 0x89, 0x2D;', ['TH115'])
expect('call-dynamic-target', 'MPPEM[]; CALL[];', ['TH115'])
expect('call-const-absolute', 'PUSHB[0] 5; PUSHB[0] 5; CALL[]; POP[];',
       ['TH115'])
expect('call-const-unknown-id', 'PUSHB[0] 99; CALL[]; POP[];', ['TH115'])
expect('loopcall-dynamic-count',
       'PUSHB[0] 5; MPPEM[]; PUSHB[0] 5; LOOPCALL[];', ['TH115'])
expect('loopcall-const-absolute',
       'PUSHB[0] 5; PUSHB[0] 2; PUSHB[0] 5; LOOPCALL[];', ['TH115'])
expect('sloop-dynamic', 'MPPEM[]; SLOOP[]; PUSHB[0] 0; SHP[1];', ['TH115'])
expect('sloop-zero', 'PUSHB[0] 0; SLOOP[]; SHP[1];', ['TH115'])
expect('sloop-negative', 'PUSHW[0] -1; SLOOP[]; PUSHB[0] 0; SHP[1];',
       ['TH115'])
expect('deltap-dynamic', 'MPPEM[]; DELTAP1[];', ['TH115'])
expect('deltap-negative', 'PUSHW[0] -1; DELTAP1[];', ['TH115'])
expect('deltac-dynamic', 'MPPEM[]; DELTAC1[];', ['TH115'])
expect('if-merge-mismatch',
       'PUSHB[0] 1; IF[]; PUSHB[0] 2; EIF[]; POP[];', ['TH115'])
expect('if-else-merge-mismatch',
       'PUSHB[0] 1; IF[]; PUSHB[0] 2; ELSE[]; PUSHB[0] 3; POP[]; '
       'EIF[]; POP[];', ['TH115'])
expect('if-unmatched', 'PUSHB[0] 1; IF[]; PUSHB[0] 2; POP[];', ['TH115'])
expect('else-stray', 'ELSE[];', ['TH115'])
expect('jmpr', 'PUSHB[0] 0; JMPR[];', ['TH115'])
expect('jrot', 'PUSHB[1] 1, 0; JROT[];', ['TH115'])
expect('jrof', 'PUSHB[1] 1, 0; JROF[];', ['TH115'])
expect('fdef-in-asm', 'PUSHB[0] 30; FDEF[]; PUSHB[0] 1; ENDF[];', ['TH115'])
expect('endf-stray', 'ENDF[];', ['TH115'])
expect('cindex-dynamic', 'PUSHB[0] 7; MPPEM[]; CINDEX[]; POP[]; POP[];',
       ['TH115'])
expect('mindex-dynamic',
       'PUSHB[1] 7, 8; MPPEM[]; MINDEX[]; POP[]; POP[];', ['TH115'])
# unknown inside one IF branch still diagnoses (no branch-local escape)
expect('unknown-in-branch',
       'PUSHB[0] 1; IF[]; MPPEM[]; CALL[]; ELSE[]; EIF[];', ['TH115'])
# adversarial: asm-looking text in comment does not trigger anything
r = compile_source(f'glyph("A") {{ /* asm {{ PUSHB[0] 1; }} */ {ALIGN} }}')
case('comment-asm-ignored', r.codes == []
     and restore_default_gs() not in r.bytecode['A'], f'{r.codes}')

# ---- peak boundary: 256 accepted, 257 TH102 ----
pushes = 'NPUSHB ' + ', '.join(['0'] * 255) + '; CLEAR[];'
expect('peak-255-clear', pushes, [])
pushes = 'NPUSHB ' + ', '.join(['0'] * 255) + '; PUSHB[0] 0; CLEAR[];'
expect('peak-256-clear', pushes, [])
pushes = ('NPUSHB ' + ', '.join(['0'] * 255) +
          '; PUSHB[1] 0, 0; CLEAR[];')
r = asm_codes(pushes)
case('peak-257-th102', 'TH102' in r.codes, f'{r.codes}')

# ---- short-circuit merge via single entry + FreeType ----
def sc_src(expr):
    return ('prep { var cnt: int = 0; } '
            'fpgm { fn inc() -> bool { cnt = cnt + 1; return true; } } '
            f'glyph("A") {{ compute {{ var b: bool = {expr}; '
            'if (cnt == 1) { unsafe(AllowStackGlitch) { asm { '
            'SVTCA[1]; PUSHB[1] 0, 64; SHPIX[]; } } } } '
            f'{ALIGN} }}')
for expr, want_x in [('false && inc()', 64), ('true || inc()', 64),
                     ('true && inc()', 128), ('false || inc()', 128)]:
    r = compile_source(sc_src(expr))
    ok = r.codes == []
    if ok:
        pts = run_outline(RECT, r.bytecode['A'], ppem=16,
                          prep=r.prep_bytecode, fpgm=r.fpgm_bytecode)
        ok = all(v[0][0] == want_x for v in pts.values())
    case(f'shortcircuit-ft-{expr}', ok, f'{r.codes} want_x={want_x}')
# leaking / unknown-effect asm fn in the RHS: TH115 on both operators
for op in ['&&', '||']:
    for body, tag in [('PUSHB[0] 9;', 'leak'),
                      ('MPPEM[]; CALL[];', 'unknown'),
                      ('PUSHB[0] 9; POP[];', 'balanced')]:
        src = ('fpgm { fn f() -> bool { unsafe(AllowStackGlitch) '
               f'{{ asm {{ {body} }} }} return true; }} }} '
               f'glyph("A") {{ compute {{ var b: bool = true {op} f(); }} '
               f'{ALIGN} }}')
        r = compile_source(src)
        want = [] if tag == 'balanced' else ['TH115']
        case(f'shortcircuit-rhs-{tag}-{op}', r.codes == want,
             f'{r.codes} want={want}')

# ---- GS restore: exact 42B form and placement ----
GS = restore_default_gs()
case('gs-42b', len(GS) == 42, f'{len(GS)}B {GS.hex()}')
r = compile_source('glyph("A") { unsafe(AllowStackGlitch) { asm { '
                   f'PUSHB[0] 0; SZPS[]; }} }} {ALIGN} }}')
bc = r.bytecode['A']
case('gs-glyph-phase3-exit', r.codes == [] and GS in bc
     and bc.index(GS) > bc.index(bytes([0xB0, 0, 0x16])),
     f'{r.codes}')
pts = run_outline(RECT, bc, ppem=16, prep=r.prep_bytecode,
                  fpgm=r.fpgm_bytecode)
case('gs-glyph-ft-both', pts['ftrun'] == pts['ftrun2121'], f'{pts}')
r = compile_source('prep { unsafe(AllowStackGlitch) { asm { '
                   'PUSHB[0] 0; SZPS[]; } } } '
                   f'glyph("A") {{ {ALIGN} }}')
case('gs-prep-end', r.codes == [] and r.prep_bytecode.endswith(GS),
     f'{r.codes} {r.prep_bytecode.hex()}')
r = compile_source('fpgm { fn f(p: int) -> int { '
                   'unsafe(AllowStackGlitch) { asm { PUSHB[0] 0; '
                   'SZPS[]; } } if (p > 0) { return p; } return 0; } } '
                   f'glyph("A") {{ compute {{ var y: int = f(3); }} '
                   f'{ALIGN} }}')
case('gs-fn-entry-exit', r.codes == []
     and r.fpgm_bytecode.count(GS) == 2
     and r.fpgm_bytecode.endswith(GS + bytes([0x2D])),
     f'{r.codes} count={r.fpgm_bytecode.count(GS)}')
pts = run_outline(RECT, r.bytecode['A'], ppem=16,
                  prep=r.prep_bytecode, fpgm=r.fpgm_bytecode)
case('gs-fn-ft-both', pts['ftrun'] == pts['ftrun2121'], f'{pts}')
r = compile_source('[PreserveNativeOutlines] glyph("A") { '
                   'unsafe(AllowStackGlitch) { asm { PUSHB[0] 0; '
                   f'SZPS[]; }} }} {ALIGN} }}')
bc = r.bytecode['A']
case('gs-preserve-scan-reissue', r.codes == [] and GS in bc
     and bc[bc.index(GS) + 42:bc.index(GS) + 49] == preserve_scan_seq(),
     f'{r.codes}')
r = compile_source(f'glyph("A") {{ {ALIGN} }}')
case('gs-absent-without-asm', r.codes == [] and GS not in r.bytecode['A'],
     f'{r.codes}')

# ---- Modify profile: absolute CALL is TH073, other unknown TH115 ----
sys.path.insert(0, os.path.join(_BASE, '..', '..', 'modify'))
try:
    import source as srcmod
    from fontTools.ttLib import TTFont
    font = TTFont('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
    def modify_code(asm):
        src = ('glyph("H") { unsafe(AllowStackGlitch) { asm { ' + asm +
               ' } } VerticalPair.Leftmost.AlignToGrid(); '
               'Baseline.AlignToGrid(); }')
        try:
            srcmod.program_from_source(font, src)
            return None
        except Exception as e:  # GenerateError carries .code
            return getattr(e, 'code', type(e).__name__)
    case('modify-call-th073', modify_code('PUSHB[0] 0; CALL[];') == 'TH073')
    case('modify-loopcall-th073',
         modify_code('PUSHB[0] 1; PUSHB[0] 0; LOOPCALL[];') == 'TH073')
    case('modify-dynamic-sloop-th115',
         modify_code('MPPEM[]; SLOOP[]; PUSHB[0] 0; SHP[1];') == 'TH115')
except Exception as e:
    case('modify-entry-available', False, f'{type(e).__name__}: {e}')

print(f"{'FAIL' if FAIL else 'PASS'} promotion-e09 "
      f"({PASS}/{PASS + FAIL} pass, {FAIL} fail)")
sys.exit(1 if FAIL else 0)
