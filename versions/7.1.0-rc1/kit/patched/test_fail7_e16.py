#!/usr/bin/env python3
"""E16 residuals, through compile_source only (single entry).

Covers the three residuals left by test_fail11_group2:
  1. asm-internal identifiers: mnemonics only, never variable /
     function / selector references (spec 4.4).  Unknown or
     lowercase mnemonics, identifier arguments and flag misuse
     are TH001; every OpenType 1.9.1 standard mnemonic is
     accepted; a mnemonic neither declares nor references a
     same-name user identifier.
  2. Capitalized undeclared names are classified by syntactic
     position, not by capitalization (spec 3.7): scalar/value
     position TH010, call position TH057, unknown selector-chain
     head in a glyph TH004 (geometry phase), plain member chain
     outside a glyph TH010 with the TH022 context priority for
     geometric-looking chains in prep/fpgm.  Protected non-value
     identifiers (member/method/flag/enum/type names, bare
     Tokens) used as values are TH010; their proper positions
     keep TH012/TH001/TH051/TH005.
  3. Name resolution in grammar positions outside the body-scan
     subset: tokens/metrics/kerning/compose offsets, attribute
     arguments, stab enums, unsafe flags, type positions,
     tape length, when ranges.

Reference-model scope; these cases are NOT added to the
acceptance 31.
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
    print(('PASS' if ok else 'FAIL'), name, 'got=', r.codes, 'want=', want)
    if not ok:
        fails.append(name)

def expect_not(name, src, banned):
    global total
    total += 1
    r = compile_source(src)
    ok = banned not in r.codes
    print(('PASS' if ok else 'FAIL'), name, 'got=', r.codes,
          'banned=', banned)
    if not ok:
        fails.append(name)

G = ' VerticalPair.Leftmost.AlignToGrid(); HorizontalBar.Middle.AlignToGrid(); }'
ASM_OK = 'unsafe(AllowStackGlitch) { asm { PUSHB[0] 1; POP[]; } }'

# ===== 2a. capitalized undeclared name, scalar position: TH010 =====
expect('cap-prep-scalar', 'prep { var y = Foo; }', ['TH010'])
expect('cap-top-scalar', 'var y = Foo;', ['TH010'])
expect('cap-fn-return', 'fpgm { fn f() -> int { return Foo; } }',
       ['TH010'])
expect('cap-glyph-compute-scalar',
       'glyph("A") { compute { var y = Foo; }' + G, ['TH010'])
expect('cap-glyph-scalar', 'glyph("A") { var y = Foo;' + G, ['TH010'])
expect('cap-glyph-val-alias', 'glyph("A") { val e = Foo;' + G,
       ['TH010'])
expect('cap-assign-target', 'prep { Foo = 1; }', ['TH010'])
expect('cap-condition', 'prep { if (Foo) { var y = 1; } }', ['TH010'])
expect('cap-forinit',
       'prep { for (var i = Foo; i < 3; i += 1) { } }', ['TH010'])
expect('cap-tape-index', 'tape<int, 2> t; prep { var y = t[Foo]; }',
       ['TH010'])
expect('cap-index-head', 'prep { var y = Foo[0]; }', ['TH010'])
expect('cap-fn-arg',
       'fpgm { fn f(x: int) -> int { return x; } }'
       ' prep { var y = f(Foo); }', ['TH010'])
expect('cap-shift-arg', 'glyph("A") { Baseline.ShiftX(Foo);' + G,
       ['TH010'])
expect('cap-constrain-arg',
       'glyph("A") { VerticalPair.Leftmost.Width.ConstrainTo(Foo);' + G,
       ['TH010'])
expect('cap-rawpt-arg',
       'unsafe(RawPoints) glyph("A") { raw_pt(Foo).AlignToGrid(); }',
       ['TH010'])
expect('cap-contour-index',
       'glyph("A") { Contour[Foo].AlignToGrid(); }', ['TH010'])
expect('cap-declared-after', 'prep { var y = Foo; var Foo = 1; }',
       ['TH010'])
expect('cap-self-init', 'prep { var Foo = Foo; }', ['TH010'])
expect('cap-after-block',
       'prep { unsafe { var Foo = 1; } var y = Foo; }', ['TH010'])
expect('cap-interp-arg',
       'glyph("A") { Baseline.InterpolateBetween(Foo, CapHeight);' + G,
       ['TH010'])

# ===== 2b. chain / call position =====
expect('cap-chain-glyph', 'glyph("A") { Foo.Bar.AlignToGrid(); }',
       ['TH004'])
expect('cap-chain-glyph-empty-contour',
       'glyph("A") { Foo.Bar.AlignToGrid(); }', ['TH004'],
       contours={'A': []})
expect('cap-chain-glyph-single-member',
       'glyph("A") { Foo.AlignToGrid(); }', ['TH004'])
expect('cap-chain-glyph-var', 'glyph("A") { var y = Foo.Bar;' + G,
       ['TH004'])
expect('cap-chain-prep-plain', 'prep { var y = Foo.Bar; }', ['TH010'])
expect('cap-chain-fn-plain',
       'fpgm { fn f() -> int { return Foo.Bar; } }', ['TH010'])
expect('cap-chain-prep-geo-ctx', 'prep { Foo.Bar.AlignToGrid(); }',
       ['TH022'])
expect('cap-call-prep', 'prep { var y = Foo(); }', ['TH057'])
expect('cap-call-glyph', 'glyph("A") { var y = Foo();' + G, ['TH057'])
expect('known-base-call-prep', 'prep { var y = Baseline(); }',
       ['TH022'])

# ===== 2c. declared capitalized names stay legal =====
expect('cap-declared-var', 'prep { var Foo = 1; var y = Foo; }', [])
expect('cap-param', 'fpgm { fn f(Foo: int) -> int { return Foo; } }',
       [])
expect('cap-tape', 'tape<int, 2> Foo; prep { var y = Foo[0]; }', [])
expect('cap-fn-call',
       'fpgm { fn Foo() -> int { return 1; } } prep { var y = Foo(); }',
       [])
expect('cap-fn-bare',
       'fpgm { fn Foo() -> int { return 1; } } prep { var y = Foo; }',
       ['TH058'])
expect('cap-alias-geo',
       'glyph("A") { val E = VerticalPair.Leftmost; E.AlignToGrid();'
       ' HorizontalBar.Middle.AlignToGrid(); }', [])
expect('cap-declared-scalar-chain',
       'glyph("A") { var Foo = 1; Foo.Bar.AlignToGrid(); }', ['TH014'])

# ===== 2d. protected non-value identifiers as values: TH010 =====
for nm in ('Width', 'AlignToGrid', 'RawPoints', 'All', 'PointRef',
           'Render', 'length', 'Tokens'):
    expect(f'protected-bare-{nm}', f'prep {{ var y = {nm}; }}',
           ['TH010'])
expect('protected-Tokens-index', 'prep { var y = Tokens[0]; }',
       ['TH010'])
expect('protected-Tokens-call', 'prep { var y = Tokens(); }',
       ['TH010'])
expect('protected-Width-call', 'prep { var y = Width(); }', ['TH010'])
expect('protected-flag-proper-pos',
       'glyph("A") { unsafe(RawPoints, AllowStackGlitch) {'
       ' raw_pt(0).AlignToGrid(); asm { PUSHB[0] 1; POP[]; } }'
       ' HorizontalBar.Middle.AlignToGrid(); }', [])
expect('protected-enum-proper-pos',
       'unsafe(AllowCorruptor) glyph("A") { stab {'
       ' interval = 1.frames; select = All; stepping = Discrete; }' + G,
       [])
expect('rawpt-bare-glyph',
       'unsafe(RawPoints) glyph("A") { var y = raw_pt;' + G, ['TH058'])
expect('rawpt-bare-prep', 'prep { var y = raw_pt; }', ['TH022'])
expect('tokens-member-undeclared', 'prep { var y = Tokens.nope; }',
       ['TH005'])
expect('tokens-member-declared',
       'tokens { val a = 100.funits; } glyph("A") {'
       ' VerticalPair.Leftmost.Width.ConstrainTo(Tokens.a);'
       ' HorizontalBar.Middle.AlignToGrid(); }', [])

# ===== 1. asm-internal identifiers =====
expect('asm-known', f'glyph("A") {{ {ASM_OK}' + G, [])
expect('asm-unknown-mnemonic',
       'glyph("A") { unsafe(AllowStackGlitch) { asm { BOGUS[]; } }' + G,
       ['TH001'])
expect('asm-unknown-prep',
       'prep { unsafe(AllowStackGlitch) { asm { BOGUS[]; } } }',
       ['TH001'])
expect('asm-unknown-dead-fn',
       'fpgm { fn f() -> int { unsafe(AllowStackGlitch) {'
       ' asm { BOGUS[]; } } return 1; } }', ['TH001'])
expect('asm-unknown-no-flag-outranks-th048',
       'glyph("A") { asm { BOGUS[]; }' + G, ['TH001'])
expect('asm-lower-mnemonic',
       'glyph("A") { unsafe(AllowStackGlitch) {'
       ' asm { pushb[0] 1; POP[]; } }' + G, ['TH001'])
expect('asm-var-name-not-reference',
       'glyph("A") { var x = 1; unsafe(AllowStackGlitch) {'
       ' asm { x; } }' + G, ['TH001'])
expect('asm-keyword-not-mnemonic',
       'glyph("A") { unsafe(AllowStackGlitch) { asm { if; } }' + G,
       ['TH001'])
expect('asm-ident-arg',
       'glyph("A") { unsafe(AllowStackGlitch) {'
       ' asm { PUSHB[0] x; POP[]; } }' + G, ['TH001'])
expect('asm-byte-ident-arg',
       'glyph("A") { unsafe(AllowStackGlitch) { asm { BYTE Foo; } }' + G,
       ['TH001'])
expect('asm-flag-ident',
       'glyph("A") { unsafe(AllowStackGlitch) {'
       ' asm { PUSHB[Foo] 1; POP[]; } }' + G, ['TH001'])
expect('asm-flagged-empty-brackets',
       'glyph("A") { unsafe(AllowStackGlitch) { asm { SVTCA[]; } }' + G,
       ['TH001'])
expect('asm-flagged-omitted',
       'glyph("A") { unsafe(AllowStackGlitch) { asm { SVTCA; } }' + G,
       ['TH001'])
expect('asm-unflagged-with-flag',
       'glyph("A") { unsafe(AllowStackGlitch) { asm { POP[0]; } }' + G,
       ['TH001'])
expect('asm-flag-out-of-range',
       'glyph("A") { unsafe(AllowStackGlitch) { asm { ROUND[3]; } }' + G,
       ['TH001'])
expect('asm-top-level', 'asm { PUSHB[0] 1; POP[]; }', ['TH001'])
expect('asm-in-when',
       'glyph("A") { when (ppem) { in 9..24 =>'
       ' asm { PUSHB[0] 1; POP[]; } }' + G, ['TH001'])
# mnemonic neither declares nor references a same-name user name
expect('asm-mnemonic-eq-local',
       'glyph("A") { var POP = 1; unsafe(AllowStackGlitch) {'
       ' asm { PUSHB[0] 1; POP[]; } } var y = POP;' + G, [])
expect('asm-mnemonic-eq-fn',
       'fpgm { fn POP() -> int { return 1; } }'
       f' glyph("A") {{ {ASM_OK}' + G, [])
expect('asm-mnemonic-not-declared-after',
       f'glyph("A") {{ {ASM_OK} var y = PUSHB;' + G, ['TH010'])
expect('asm-then-declare-mnemonic-name',
       f'glyph("A") {{ {ASM_OK} var PUSHB = 1; var y = PUSHB;' + G, [])
expect('cap-use-after-asm-checked',
       f'glyph("A") {{ {ASM_OK} var y = Foo;' + G, ['TH010'])
# standard mnemonics that the encoder table used to miss:
# accepted as mnemonics (not TH001); stack effect may still
# be diagnosed on its own terms.
for m in ('SPVTL[0]', 'SFVTL[1]', 'SPVFS[]', 'SFVFS[]', 'GPV[]',
          'GFV[]', 'SFVTPV[]', 'ISECT[]', 'RTHG[]', 'SHC[1]',
          'SHZ[0]', 'MSIRP[1]', 'DEBUG[]', 'SROUND[]', 'ROFF[]',
          'RUTG[]', 'RDTG[]', 'SANGW[]', 'AA[]', 'FLIPPT[]',
          'FLIPRGON[]', 'FLIPRGOFF[]', 'SDPVTL[0]', 'GETINFO[]',
          'IDEF[]', 'ROLL[]', 'GETVARIATION[]'):
    expect_not(f'asm-std-{m}',
               'glyph("A") { unsafe(AllowStackGlitch) {'
               f' asm {{ {m}; }} }}' + G, 'TH001')
expect('asm-spvtl-stack-neutral',
       'glyph("A") { unsafe(AllowStackGlitch) {'
       ' asm { PUSHB[1] 0, 1; SPVTL[0]; } }' + G, [])
expect('asm-gpv-stack-neutral',
       'glyph("A") { unsafe(AllowStackGlitch) {'
       ' asm { GPV[]; POP[]; POP[]; } }' + G, [])

# ===== 3. grammar positions outside the body-scan subset =====
expect('tokens-init-lower', 'tokens { val a = foo; }', ['TH010'])
expect('tokens-init-cap', 'tokens { val a = Foo; }', ['TH010'])
expect('tokens-init-self', 'tokens { val a = a; }', ['TH010'])
expect('tokens-init-fwd', 'tokens { val a = Tokens.b; val b = 1; }',
       ['TH005'])
expect('tokens-init-capcall', 'tokens { val a = Foo(); }', ['TH057'])
expect('metrics-lower', 'glyph("A") {} metrics("A") { advance = foo; }',
       ['TH010'])
expect('metrics-cap', 'glyph("A") {} metrics("A") { advance = Foo; }',
       ['TH010'])
expect('metrics-undeclared-glyph', 'metrics("A") { advance = foo; }',
       ['TH042'])
expect('kerning-lower',
       'glyph("A") {} glyph("B") {} kerning { pair("A","B") => foo; }',
       ['TH010'])
expect('kerning-cap',
       'glyph("A") {} glyph("B") {} kerning { pair("A","B") => Foo; }',
       ['TH010'])
expect('kerning-tokens-undeclared',
       'glyph("A") {} glyph("B") {}'
       ' kerning { pair("A","B") => Tokens.nope; }', ['TH005'])
expect('compose-offset-cap',
       'unsafe(IgnoreDof) glyph("B") {}'
       ' glyph("A") { compose("B" @(Foo, 0)); }', ['TH010'])
expect('compose-offset-tokens-undeclared',
       'unsafe(IgnoreDof) glyph("B") {}'
       ' glyph("A") { compose("B" @(Tokens.nope, 0)); }', ['TH005'])
expect('compose-undeclared-component',
       'glyph("A") { compose("Z" @(0, 0)); }', ['TH028'])
expect('attr-unknown-param', '[Render(Bogus = true)] glyph("A") {}',
       ['TH030'])
expect('attr-dup-param',
       '[Render(GridFit = true, GridFit = false)] glyph("A") {}',
       ['TH030'])
expect('attr-ident-value', '[Render(GridFit = Foo)] glyph("A") {}',
       ['TH001'])
expect('attr-unknown', '[Foo] glyph("A") {}', ['TH001'])
expect('stab-select-unknown',
       'unsafe(AllowCorruptor) glyph("A") { stab {'
       ' interval = 1.frames; select = Foo; }' + G, ['TH001'])
expect('unsafe-flag-unknown',
       'glyph("A") { unsafe(Foo) { var x = 1; }' + G, ['TH012'])
expect('tape-len-cap', 'tape<int, Foo> t;', ['TH010'])  # compiler103: 未宣言名はTH010
expect('type-annot-cap', 'prep { var y: Foo = 1; }', ['TH051'])
expect('cast-cap', 'prep { var y = cast<Foo>(1); }', ['TH051'])
expect('fn-param-type-cap',
       'fpgm { fn f(x: Foo) -> int { return 1; } }', ['TH051'])
expect('when-range-ident',
       'glyph("A") { when (ppem) { in Foo..24 =>'
       ' Baseline.ShiftX(1.px); }' + G, ['TH001'])

# unsafe flag inheritance vs placement (spec 3.7 / 5.6.1):
# the flag itself inherits lexically into compute/control;
# static-op placement is judged separately (TH056).
expect('unsafe-flag-into-compute-shift',
       'unsafe(RawPoints) glyph("A") { compute {'
       ' raw_pt(0).ShiftX(1.px); raw_pt(0).ShiftY(1.px); } }', [])
expect('unsafe-flag-static-op-in-compute-th056',
       'unsafe(RawPoints) glyph("A") { compute {'
       ' raw_pt(0).AlignToGrid(); }' + G, ['TH056'])

print(f'\n{total - len(fails)}/{total} PASS'
      ' (reference-model scope; acceptance 31 unchanged, not counted)')
sys.exit(1 if fails else 0)
