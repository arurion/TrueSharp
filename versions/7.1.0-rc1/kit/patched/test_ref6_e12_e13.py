#!/usr/bin/env python3
"""E12/E13 (P1, reference scope) through compile_source only.

Moves the reference-parser confirmed range into the single entry:
  E12 zero polymorphism (29 reference cases) and the unary-minus
      exception (13 reference cases), re-expressed as TrueSharp
      source, plus the same forms in argument/return/condition/
      binary-operand contexts.
  E13 lexical boundaries and TH001 (lexical 16 / numeric 24 /
      string 10 reference cases), plus the previously unverified
      asm-internal lexical relaxation, '>>' angle-bracket
      splitting, and contextual-keyword matching.

Reference-model scope; these cases are NOT added to the
acceptance 31.  No GA/freeze claim.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fullpath import compile_source

fails = []
total = 0

def expect(name, src, want):
    """want == [] means accepted (warnings allowed); otherwise the
    reported diagnostic codes must equal want exactly."""
    global total
    total += 1
    r = compile_source(src)
    got = [] if r.ok else r.codes
    ok = got == want
    print(('PASS' if ok else 'FAIL'), name, 'got=', r.codes,
          'want=', want)
    if not ok:
        fails.append(name)
    return r

G = (' VerticalPair.Leftmost.AlignToGrid();'
     ' HorizontalBar.Middle.AlignToGrid(); }')

# ===== E12: zero polymorphism (spec 2.6.1 / 3.4) =====
for form in ["0", "00", "0x0", "0x00", "+0", "-0", "-0x0", "(0)",
             "-(0)", "+(0)", "((0))", "- /*c*/ ( 0 )"]:
    expect(f'zp-ok {form}',
           f'prep {{ var a: funits = 10.funits;'
           f' var b: bool = a == {form}; }}', [])
for form, code in [("--0", 'TH038'), ("-(-0)", 'TH038'),
                   ("(((0)))", 'TH038'), ("0.px", 'TH023'),
                   ("0.0.px", 'TH023'), ("1-1", 'TH038'),
                   ("0+0", 'TH038')]:
    expect(f'zp-not {form}',
           f'prep {{ var a: funits = 10.funits;'
           f' var b: bool = a == {form}; }}', [code])
expect('zp-same-unit',
       'prep { var a: funits = 10.funits;'
       ' var b: bool = a == 0.funits; }', [])
expect('zp-reversed-px',
       'prep { var a: px = 10.px; var b: bool = -(0) < a; }', [])
expect('zp-frames-ge',
       'prep { var a: frames = 10.frames;'
       ' var b: bool = a >= ((0)); }', [])
expect('zp-ne',
       'prep { var a: px = 1.px; var b: bool = a != +0; }', [])
expect('zp-in-if',
       'prep { var a: funits = 1.funits;'
       ' if (a == -(0)) { var y: int = 1; } }', [])
expect('zp-int-var',
       'prep { var a: funits = 10.funits; var x: int = 0;'
       ' var b: bool = a == x; }', ['TH038'])
expect('zp-tokens-const',
       'tokens { const Z = 0; }'
       ' prep { var a: funits = 10.funits;'
       ' var b: bool = a == Tokens.Z; }', ['TH038'])
expect('zp-bool-zero',
       'prep { var b: bool = true == 0; }', ['TH023'])
# zero polymorphism does not apply to assignment (3.4.2)
expect('zp-assign-0', 'prep { var a: funits = 0; }', ['TH104'])
expect('zp-assign-paren', 'prep { var a: funits = -(0); }',
       ['TH104'])
expect('zp-assign-double-paren',
       'prep { var a: funits = ((0)); }', ['TH104'])
expect('zp-assign-unit', 'prep { var a: funits = 0.funits; }', [])

# ===== E12: unary-minus exception (spec 2.6.1) =====
for form, typ in [("-2147483648", "int"), ("- 2147483648", "int"),
                  ("-0x80000000", "int"), ("-02147483648", "int"),
                  ("- /*c*/ 2147483648", "int"),
                  ("-2147483648.funits", "funits"),
                  ("-2147483648.frames", "frames"),
                  ("-33554432.0.px", "px"),
                  ("(-2147483648)", "int"),
                  ("+(-2147483648)", "int"),
                  ("2147483647", "int")]:
    expect(f'um-ok {form}', f'prep {{ var x: {typ} = {form}; }}', [])
for form, typ in [("+2147483648", "int"), ("-(2147483648)", "int"),
                  ("-((2147483648))", "int"),
                  ("-(((2147483648)))", "int"),
                  ("--2147483648", "int"), ("2147483648", "int"),
                  ("((2147483648))", "int"),
                  ("-2147483649", "int"),
                  ("-2147483649.funits", "funits"),
                  ("33554432.0.px", "px"),
                  ("-(33554432.0.px)", "px"),
                  ("-33554432.015625.px", "px"),
                  ("1 - 2147483648", "int"),
                  ("0 * 2147483648", "int"),
                  ("-(-2147483648)", "int")]:
    expect(f'um-th049 {form}',
           f'prep {{ var x: {typ} = {form}; }}', ['TH049'])
expect('um-binary-unary-ok',
       'prep { var x: int = 2147483647 + -2147483648; }', [])
expect('um-return',
       'fpgm { fn f() -> int { return -2147483648; } }'
       ' prep { var x: int = f(); }', [])
expect('um-arg',
       'fpgm { fn f(a: int) -> int { return a; } }'
       ' prep { var x: int = f(-2147483648); }', [])
expect('um-arg-bare',
       'fpgm { fn f(a: int) -> int { return a; } }'
       ' prep { var x: int = f(2147483648); }', ['TH049'])
expect('um-arg-double-neg',
       'fpgm { fn f(a: int) -> int { return a; } }'
       ' prep { var x: int = f(--2147483648); }', ['TH049'])
expect('um-cond-bare',
       'prep { if (2147483648 > 0) { var y: int = 1; } }',
       ['TH049'])
r = expect('um-tokens-const-value',
           'tokens { const M = -2147483648; }'
           ' prep { var x: int = Tokens.M; }', [])
total += 1
ok = r.tokens.get('M', (None, None))[1] == -2147483648
print(('PASS' if ok else 'FAIL'), 'um-tokens-const-value-check',
      r.tokens.get('M'))
if not ok:
    fails.append('um-tokens-const-value-check')

# ===== E13: lexical boundaries (spec 2.1-2.3) =====
expect('lex-bom-head', '\ufeffprep { var x: int = 1; }', [])
expect('lex-bom-double', '\ufeff\ufeffprep { var x: int = 1; }',
       ['TH001'])
expect('lex-bom-mid', 'prep { var x: int = 1; }\ufeff', ['TH001'])
expect('lex-bom-comment', '// \ufeff\nprep { var x: int = 1; }',
       ['TH001'])
expect('lex-bom-block-comment',
       '/* \ufeff */ prep { var x: int = 1; }', ['TH001'])
expect('lex-bom-string',
       'glyph("A\ufeff") {' + G, ['TH001'])
expect('lex-bom-escape-string', r'glyph("A\u{FEFF}") {' + G, [])
# a lone surrogate reaches the lexer as invalid UTF-8, not a crash
expect('lex-lone-surrogate', 'prep { var \udcffx: int = 1; }',
       ['TH001'])
expect('lex-crlf', 'prep { var x: int = 1;\r\n var y: int = 2; }',
       [])
expect('lex-lone-cr', 'prep { var x: int = 1;\r var y: int = 2; }',
       ['TH001'])
expect('lex-vt', 'prep { var\x0bx: int = 1; }', ['TH001'])
expect('lex-ff', 'prep { var\x0cx: int = 1; }', ['TH001'])
expect('lex-nbsp', 'prep { var\u00a0x: int = 1; }', ['TH001'])
expect('lex-nul', 'prep { var x: int = 1;\x00 }', ['TH001'])
expect('lex-del', 'prep { var x: int = 1;\x7f }', ['TH001'])
expect('lex-nonascii-ident', 'prep { var \u3042: int = 1; }',
       ['TH001'])
expect('lex-nonascii-comment',
       '// \u3042\nprep { var x: int = 1; }', [])
expect('lex-tab', 'prep {\tvar x: int = 1; }', [])
expect('lex-line-comment', '// hi\nprep { var x: int = 1; }', [])
expect('lex-block-comment', '/* hi */ prep { var x: int = 1; }', [])
expect('lex-nested-residue',
       '/* /* */ */ prep { var x: int = 1; }', ['TH001'])
expect('lex-unterminated-comment',
       'prep { var x: int = 1; } /* hi', ['TH034'])
expect('lex-unterm-after-lex-err',
       'prep { var x: int = 0X10; } /* hi', ['TH001'])
expect('lex-unterm-before-lex-err', '/* hi 0X10', ['TH034'])
expect('lex-cr-comment', '// hi\rprep { var x: int = 1; }',
       ['TH001'])
expect('lex-crlf-comment', '// hi\r\nprep { var x: int = 1; }', [])
expect('lex-vt-comment', '// hi\x0b\nprep { var x: int = 1; }',
       ['TH001'])

# ===== E13: numbers / units (spec 2.6.1) =====
for expr, typ, want in [
        ("10", "int", []), ("00", "int", []), ("010", "int", []),
        ("0x10", "int", []), ("0x10abc", "int", []),
        ("0X10", "int", ['TH001']), ("0x", "int", ['TH001']),
        ("1e3", "int", ['TH001']), ("1_000", "int", ['TH001']),
        ("123abc", "int", ['TH001']), ("10px", "int", ['TH001']),
        ("0b101", "int", ['TH001']), ("0o17", "int", ['TH001']),
        ("0x10g", "int", ['TH001']),
        ("10.funits", "funits", []), ("0x80.funits", "funits", []),
        ("10 .funits", "funits", ['TH001']),
        ("10. px", "px", ['TH001']), ("10 .px", "px", ['TH001']),
        ("10 /*c*/.px", "px", ['TH001']),
        ("10.px_foo", "int", ['TH059']),
        ("0x10.funits2", "int", ['TH059']),
        ("0x10.foo", "int", ['TH059']),
        ("10.foo", "int", ['TH059']),
        ("10.px.foo", "px", ['TH059']),
        ("10 .foo", "int", ['TH059']),
        ("0x10.5", "int", ['TH001']),
        ("0x10.5.px", "px", ['TH001']),
        ("10.5.px", "px", []), ("1.px", "px", []),
        ("0.0078125.px", "px", []),
        ("10.5", "int", ['TH029']),
        ("10.5.funits", "funits", ['TH029']),
        ("10.5.frames", "frames", ['TH029']),
        ("10.5.px2", "px", ['TH029']),
        ("10.5.foo", "int", ['TH029']),
        ("10.5abc", "int", ['TH001']),
        ("10.5.", "int", ['TH001']),
        ("10.", "int", ['TH001']), ("0x10.", "int", ['TH001']),
        (".5", "int", ['TH001'])]:
    expect(f'num {expr}', f'prep {{ var x: {typ} = {expr}; }}', want)
# literal values: leading zeros are decimal, px rounds half away
r = expect('num-values',
           'tokens { const A = 010; const B = 0x10;'
           ' const C = 0.0078125.px; }'
           ' prep { var x: int = Tokens.A + Tokens.B; }', [])
total += 1
ok = (r.tokens.get('A', (0, None))[1] == 10
      and r.tokens.get('B', (0, None))[1] == 16
      and r.tokens.get('C', (0, None))[1] == 1)
print(('PASS' if ok else 'FAIL'), 'num-values-check', r.tokens)
if not ok:
    fails.append('num-values-check')
# range operator .. after decimal and hex literals
for rng in ['in 10..20', 'in 0x10..0x20', 'in 10 .. 20']:
    expect(f'when-range {rng}',
           f'glyph("A") {{ when (ppem) {{ {rng} =>'
           ' VerticalPair.Leftmost.Inner.ShiftX(0.5.px); }' + G, [])

# ===== E13: strings (spec 2.6.2) =====
for name, lit, want in [
        ('esc-ok', r'"A\n\t\"\\B"', []),
        ('unicode-esc', r'"A\u{1F600}"', []),
        ('unicode-max', r'"A\u{10FFFF}"', []),
        ('unicode-6digit', r'"A\u{000041}"', []),
        ('bad-esc', r'"A\r"', ['TH001']),
        ('empty-u', r'"A\u{}"', ['TH001']),
        ('7digit-u', r'"A\u{1234567}"', ['TH001']),
        ('surrogate-u', r'"A\u{D800}"', ['TH001']),
        ('oor-u', r'"A\u{110000}"', ['TH001']),
        ('raw-lf', '"A\nB"', ['TH001']),
        ('raw-cr', '"A\rB"', ['TH001']),
        ('raw-tab', '"A\tB"', []),
        ('raw-ctrl', '"A\x01B"', ['TH001']),
        ('nbsp', '"A\u00a0"', []),
        ('unterminated', '"A', ['TH001'])]:
    expect(f'str-{name}', f'glyph({lit}) {{' + G, want)

# ===== E13: asm-internal lexical relaxation (spec 4.4) =====
# Reserved words are relaxed to identifier tokens inside asm, so
# each is then an unknown mnemonic: TH001, never a keyword parse.
KEYWORDS = ("advance asm bool break cast compose compute const "
            "continue default displacement else exceptions false fn "
            "for fpgm frames glyph if in inject_bytecode_glitch int "
            "interval kerning lsb metrics pair ppem prep px return "
            "rsb select stab stepping tape tokens true unsafe val "
            "var when while funits").split()
assert len(KEYWORDS) == 45, len(KEYWORDS)
for word in KEYWORDS:
    expect(f'asm-kw {word}',
           f'prep {{ unsafe(AllowStackGlitch) {{ asm {{ {word}; }} }} }}',
           ['TH001'])
for name, body, want in [
        ('push-pop', 'PUSHB[0] 1; POP[];', []),
        ('comment', 'PUSHB[0] 1; /* hi */ POP[];', []),
        ('line-comment', 'PUSHB[0] 1; // hi\n POP[];', []),
        ('string', 'PUSHB[0] "A";', ['TH001']),
        ('hex-arg', 'PUSHB[0] 0x10; POP[];', []),
        ('0X-arg', 'PUSHB[0] 0X10;', ['TH001']),
        ('unit-arg', 'PUSHB[0] 1.px;', ['TH001']),
        ('float-arg', 'PUSHB[0] 1.5;', ['TH029']),
        ('neg-arg', 'PUSHW[0] -1; POP[];', []),
        ('bom', 'PUSHB[0] 1;\ufeff POP[];', ['TH001']),
        ('vt', 'PUSHB[0]\x0b1; POP[];', ['TH001']),
        ('reserved-arg', 'PUSHB[0] if;', ['TH001']),
        ('glued', 'PUSHBif;', ['TH001']),
        ('lowercase', 'pushb[0] 1;', ['TH001']),
        ('empty', '', []),
        ('semicolon', ';', ['TH001'])]:
    expect(f'asm-{name}',
           f'prep {{ unsafe(AllowStackGlitch) {{ asm {{ {body} }} }} }}',
           want)
# ...while outside asm the same words stay reserved (TH001)
for name, src in [
        ('var-if', 'prep { var if: int = 1; }'),
        ('var-while', 'prep { var while: int = 1; }'),
        ('fn-return', 'fpgm { fn return() -> int { return 1; } }'),
        ('param-cast',
         'fpgm { fn f(cast: int) -> int { return cast; } }'),
        ('tape-name-glyph', 'tape<int, 2> glyph;'),
        ('use-if', 'prep { var x: int = if; }')]:
    expect(f'reserved-{name}', src, ['TH001'])

# ===== E13: '>>' angle-bracket splitting (spec 4.3) =====
for name, src, want in [
        ('cast-tape', 'prep { var x: int = cast<tape<int, 5>>(0); }',
         ['TH104']),
        ('cast-tape-plus',
         'prep { var x: int = cast<tape<int, 2>>(0) + 1; }',
         ['TH104']),
        ('cast-tape-spaced',
         'prep { var x: int = cast<tape<int, 5> >(0); }', ['TH104']),
        ('cast-tape-unknown',
         'prep { var x: int = cast<tape<Foo, 5>>(0); }', ['TH051']),
        ('cast-tape-triple-gt',
         'prep { var x: int = cast<tape<int, 5>>>(0); }', ['TH001']),
        ('tape-len-cast-tape',
         'tape<int, cast<tape<int, 1>>(0)> t;', ['TH104']),
        ('tape-len-cast-int',
         'tape<int, cast<int>(10.funits)> t;', []),
        # K05-2: index 5 > 3 is bool; tape index must be int
        # (3.3 TH104) and that internal error outranks the
        # TH044 constancy violation of the tape element (3.4.3).
        # The old TH044 expectation encoded the index expression
        # being skipped unevaluated.
        ('tape-len-index-gt',
         'tape<int, 2> arr; tape<int, arr[5 > 3]> t;', ['TH104']),
        ('tape-len-lt', 'tape<int, 5 < 8> t;', ['TH104']),
        ('tape-len-shift-paren', 'tape<int, (8 >> 1)> t;', []),
        ('tape-len-shift-bare', 'tape<int, 8 >> 1> t;', ['TH001']),
        ('tape-len-gt-bare', 'tape<int, 5 > 3> t;', ['TH001']),
        ('nested-tape-decl', 'tape<tape<int, 2>, 3> t;', ['TH103']),
        ('var-tape-nested',
         'prep { var x: tape<tape<int, 2>, 3> = 0; }', ['TH104']),
        ('var-tape-nested-unknown',
         'prep { var x: tape<tape<Foo, 2>, 3> = 0; }', ['TH051']),
        ('fn-return-tape',
         'fpgm { fn f() -> tape<int, 2> { return 1; } }', ['TH104']),
        ('fn-return-tape-nested',
         'fpgm { fn f() -> tape<tape<int, 2>, 3> { return 1; } }',
         ['TH104']),
        ('fn-param-tape-nested',
         'fpgm { fn f(x: tape<tape<int, 2>, 3>) -> int'
         ' { return 1; } }', ['TH104']),
        ('shift-normal', 'prep { var x: int = 8 >> 1; }', []),
        ('shift-assign', 'prep { var x: int = 8; x >>= 1; }', []),
        ('cast-cmp',
         'prep { var x: bool = cast<int>(10.funits) > 3; }', [])]:
    expect(f'angle-{name}', src, want)

# ===== E13: contextual keywords (spec 2.5.2 / 4.1.1 / 4.4) =====
r = expect('ctx-render-ok',
           '[Render(GridFit = true)] glyph("A") {' + G, [])
total += 1
ok = r.render.get('gasp') == 1 and r.render.get('GridFit') is True
print(('PASS' if ok else 'FAIL'), 'ctx-render-gasp', r.render)
if not ok:
    fails.append('ctx-render-gasp')
for name, src, want in [
        ('render-unknown-attr',
         '[Foo(GridFit = true)] glyph("A") {' + G, ['TH001']),
        ('render-lowercase',
         '[render(GridFit = true)] glyph("A") {' + G, ['TH001']),
        ('render-bad-param',
         '[Render(Foo = true)] glyph("A") {' + G, ['TH030']),
        ('render-dup-param',
         '[Render(GridFit = true, GridFit = false)] glyph("A") {' + G,
         ['TH030']),
        ('render-nonbool',
         '[Render(GridFit = 1)] glyph("A") {' + G, ['TH030']),
        ('render-no-parens', '[Render] glyph("A") {' + G, ['TH001']),
        ('preserve-ok', '[PreserveNativeOutlines] glyph("A") {' + G,
         []),
        ('preserve-lowercase',
         '[preservenativeoutlines] glyph("A") {' + G, ['TH001']),
        ('preserve-arg',
         '[PreserveNativeOutlines(true)] glyph("A") {' + G,
         ['TH001']),
        ('unknown-glyph-attr', '[Foo] glyph("A") {' + G, ['TH001']),
        ('var-render', 'prep { var Render: int = 1; }', ['TH011']),
        ('var-discrete', 'prep { var Discrete: int = 1; }',
         ['TH011']),
        ('value-render', 'prep { var x: int = Render; }', ['TH010']),
        ('value-discrete', 'prep { var x: int = Discrete; }',
         ['TH010']),
        # tokens namespace is isolated: protected names are legal
        ('tokens-val-render',
         'tokens { val Render = 10.funits; } glyph("A") {'
         ' VerticalPair.Leftmost.Width.ConstrainTo(Tokens.Render);'
         ' HorizontalBar.Middle.AlignToGrid(); }', []),
        ('tokens-val-discrete',
         'tokens { val Discrete = 10.funits; } glyph("A") {'
         ' VerticalPair.Leftmost.Width.ConstrainTo(Tokens.Discrete);'
         ' HorizontalBar.Middle.AlignToGrid(); }', []),
        ('tokens-const-raw-pt',
         'tokens { const raw_pt = 3; }'
         ' prep { var x: int = Tokens.raw_pt; }', []),
        ('unsafe-flag-ok',
         'unsafe(RawPoints) glyph("A")'
         ' { raw_pt(0).AlignToGrid(); }', []),
        ('unsafe-flag-unknown',
         'unsafe(Foo) glyph("A") {' + G, ['TH012']),
        ('unsafe-flag-lowercase',
         'unsafe(rawpoints) glyph("A") {' + G, ['TH012']),
        ('unsafe-flag-dup',
         'unsafe(RawPoints, RawPoints) glyph("A")'
         ' { raw_pt(0).AlignToGrid(); }', []),
        ('metrics-bad-prop',
         'glyph("A") {' + G + ' metrics("A") { foo = 500.funits; }',
         ['TH001']),
        ('metrics-cap-prop',
         'glyph("A") {' + G
         + ' metrics("A") { Advance = 500.funits; }', ['TH001'])]:
    expect(f'ctx-{name}', src, want)
r = expect('ctx-preserve-listed',
           '[PreserveNativeOutlines] glyph("A") {' + G, [])
total += 1
ok = r.preserve_glyphs == ['A']
print(('PASS' if ok else 'FAIL'), 'ctx-preserve-listed-check',
      r.preserve_glyphs)
if not ok:
    fails.append('ctx-preserve-listed-check')
# stab enum contextual keywords: wrong set / case is TH001
def stab(body):
    return ('unsafe(AllowCorruptor) glyph("A") {' + G[:-1]
            + f' stab {{ interval = 1.frames; {body} }} }}')
for name, body, want in [
        ('step-discrete', 'stepping = Discrete;', []),
        ('step-continuous', 'stepping = Continuous;', []),
        ('step-all', 'stepping = All;', ['TH001']),
        ('step-foo', 'stepping = Foo;', ['TH001']),
        ('step-lowercase', 'stepping = discrete;', ['TH001']),
        ('select-all', 'select = All;', []),
        ('select-random', 'select = RandomSinglePoint;', []),
        ('select-discrete', 'select = Discrete;', ['TH001']),
        ('select-foo', 'select = Foo;', ['TH001']),
        ('unknown-prop', 'foo = 1;', ['TH001'])]:
    expect(f'ctx-stab-{name}', stab(body), want)

print(f'\n{total - len(fails)}/{total} PASS, {len(fails)} FAIL'
      + (f' {fails}' if fails else ''))
sys.exit(1 if fails else 0)
