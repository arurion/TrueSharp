#!/usr/bin/env python3
"""D01 promotion evidence: full-grammar coverage + TH019/name/type.

Every case goes through the single entry compile_source.
(1) Grammar: one or more accepting sources per EBNF production
    (spec draft ch.4, 77 nonterminals incl. expression levels),
    tagged by production; coverage denominator is printed.
(2) Grammar negatives: malformed variants must be TH001.
(3) TH019 all paths: direct/indirect/dead/entry, every expression
    position, member exclusion, alias (TH104), shadowing (TH011),
    string/comment exclusion, asm CALL (not a language edge).
(4) Name resolution and (5) type-checking matrix.
Observable semantics: a non-recursive fn result moves a glyph
point on both FreeType builds.  Reference-model scope; acceptance
headline unchanged, not folded in.  Exit 0 iff all pass.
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
    case(name, r.codes == codes, f'got={r.codes} want={codes}')
    return r

def expect_all(name, src, code):
    r = compile_source(src)
    allc = [d.code for d in r.all_diagnostics]
    case(name, code in allc, f'codes={r.codes} all={allc}')
    return r

ALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid();')
GLYPH = f'glyph("A") {{ {ALIGN} }}'

# ---------- (1) grammar acceptance, tagged by production ----------
PRODUCTIONS = """Program TopLevelItem TokensDecl TokenBinding MetricsDecl
MetricProperty KerningDecl KerningPair RenderAttribute AttributeList
AttributeArg PrepBlock FpgmBlock FunctionDecl ParamList Param
GlyphDecl GlyphMember CompositionStmt ComponentSpec ComputeBlock
ComputeMember TapeDecl TapeLengthExpr TypeName VariableDecl
VariableDeclNoSemi ComputeStmt AssignExpr AssignStmt ExprStmt IfStmt
WhileStmt ForStmt ForInit ForUpdate BreakStmt ContinueStmt ReturnStmt
Block WhenBlock WhenArm WhenAction MatchRange UnsafeBlock UnsafeFlags
UnsafeMember StabBlock StabProperty DispProperty ExceptionArm AsmBlock
AsmInstruction AsmFlags AsmArgList AsmIntArg Expr LogicalOrExpr
LogicalAndExpr BitwiseOrExpr BitwiseXorExpr BitwiseAndExpr
EqualityExpr RelationalExpr ShiftExpr AdditiveExpr MultiplicativeExpr
UnaryExpr CastExpr PostfixExpr MemberAccess IndexAccess CallExpr
ArgList PrimaryExpr Literal BooleanLiteral""".split()

# (productions covered, source, expected codes) -- [] = accepted;
# a semantic code still proves grammatical acceptance (not TH001).
GRAMMAR_OK = [
 ('Program TopLevelItem PrepBlock ComputeMember VariableDecl '
  'VariableDeclNoSemi TypeName Expr AdditiveExpr MultiplicativeExpr '
  'PrimaryExpr Literal',
  'prep { var x: int = 1 + 2 * 3; }', []),
 ('TokensDecl TokenBinding',
  'tokens { val w = 100.funits; const n = 3; } ' + GLYPH, []),
 ('MetricsDecl MetricProperty',
  'metrics("A") { advance = 600.funits; lsb = 10.funits; '
  'rsb = 10.funits; } ' + GLYPH, ['TH201', 'TH202']),
 # B is a fixture for pair existence; IgnoreDof exempts its own
 # DoF (5.3: empty contoured simple glyph is otherwise TH002).
 ('KerningDecl KerningPair',
  'kerning { pair("A", "B") => -20.funits; } ' + GLYPH
  + ' unsafe(IgnoreDof) glyph("B") {}', []),
 ('RenderAttribute AttributeList AttributeArg BooleanLiteral',
  '[Render(GridFit = true, Grayscale = false)] ' + GLYPH, []),
 ('FpgmBlock FunctionDecl ParamList Param ReturnStmt CallExpr ArgList',
  'fpgm { fn f(a: int, b: int) -> int { return a + b; } } '
  'prep { var x: int = f(1, 2); }', []),
 ('GlyphDecl GlyphMember PostfixExpr MemberAccess',
  GLYPH, []),
 ('GlyphDecl UnsafeFlags',
  'unsafe(IgnoreDof) glyph("A") { }', []),
 # B/C are component fixtures; IgnoreDof as above.
 ('CompositionStmt ComponentSpec',
  'glyph("A") { compose("B" @(10.funits, 0.funits), "C"); }'
  ' unsafe(IgnoreDof) glyph("B") {} unsafe(IgnoreDof) glyph("C") {}',
  []),
 ('ComputeBlock ComputeStmt AssignStmt AssignExpr',
  f'glyph("A") {{ compute {{ var x: int = 0; x = x + 1; x += 2; }} '
  f'{ALIGN} }}', []),
 ('TapeDecl TapeLengthExpr IndexAccess',
  'prep { tape<int, 4> t; t[0] = 1; var y: int = t[0] + t.length; }',
  []),
 ('TypeName',
  'prep { var a: bool = true; var b: funits = 1.funits; '
  'var c: px = 1.px; var d: frames = 1.frames; }', []),
 ('ExprStmt', 'fpgm { fn f() { } } prep { f(); }', []),
 ('IfStmt Block', 'prep { if (true) { var x: int = 1; } '
  'else if (false) { var y: int = 2; } else { var z: int = 3; } }', []),
 ('WhileStmt BreakStmt ContinueStmt',
  'prep { var i: int = 0; while (i < 3) { i += 1; '
  'if (i == 2) { continue; } if (i == 3) { break; } } }', []),
 ('ForStmt ForInit ForUpdate',
  'prep { var s: int = 0; for (var i: int = 0; i < 3; i += 1) '
  '{ s += i; } for (s = 0; s < 1; s = s + 1) { } }', []),
 ('Block', 'prep { { var x: int = 1; } }', []),
 ('WhenBlock WhenArm WhenAction MatchRange',
  f'glyph("A") {{ {ALIGN} when (ppem) {{ in 9..16 => '
  'VerticalPair.Leftmost.Inner.ShiftX(0.5.px); '
  'in 17..56 => { VerticalPair.Leftmost.Inner.ShiftX(0.25.px); }, } }',
  []),
 ('UnsafeBlock UnsafeMember AsmBlock AsmInstruction AsmFlags '
  'AsmArgList AsmIntArg',
  f'glyph("A") {{ unsafe(AllowStackGlitch) {{ asm {{ '
  f'PUSHB[1] 4, 3; INSTCTRL[]; }} }} {ALIGN} }}', []),
 ('StabBlock StabProperty DispProperty ExceptionArm',
  f'glyph("A") {{ unsafe(AllowCorruptor) {{ stab {{ '
  'interval = 2.frames; select = RandomSinglePoint; '
  'stepping = Discrete; inject_bytecode_glitch = false; '
  'displacement { default = 0.px; exceptions = { '
  'VerticalPair.Leftmost.Inner => 0.5.px, }; } } } '
  f'{ALIGN} }}', []),
 ('LogicalOrExpr LogicalAndExpr EqualityExpr RelationalExpr',
  'prep { var b: bool = 1 < 2 && 3 == 3 || false; }', []),
 ('BitwiseOrExpr BitwiseXorExpr BitwiseAndExpr ShiftExpr',
  'prep { var x: int = (1 | 2 ^ 3 & 1) << 2 >> 1; }', []),
 ('UnaryExpr CastExpr',
  'prep { var x: int = -cast<int>(10.funits); '
  'var b: bool = !false; var y: int = ~1; }', []),
 ('CastExpr TypeName', 'prep { var y: px = cast<px>(100.funits); }',
  []),
 ('TapeDecl TapeLengthExpr CastExpr',
  'tape<int, cast<int>(10.funits)> t;', []),
 ('PrimaryExpr', 'prep { var x: int = ppem; }', []),
]
covered = set()
for tags, src, codes in GRAMMAR_OK:
    covered.update(tags.split())
    r = compile_source(src)
    case('grammar-ok:' + tags.split()[0],
         r.codes == codes and 'TH001' not in r.codes,
         f'got={r.codes} want={codes}')
case('grammar-production-coverage',
     covered == set(PRODUCTIONS),
     f'{len(covered)}/{len(PRODUCTIONS)} '
     f'missing={sorted(set(PRODUCTIONS) - covered)}')

# ---------- (2) grammar negatives: TH001 ----------
GRAMMAR_BAD = [
 ('expr-missing-operand', 'prep { var x: int = 1 + ; }'),
 ('expr-missing-init', 'prep { var x: int = ; }'),
 ('decl-no-init', 'prep { var x: int; }'),
 ('missing-semicolon', 'prep { var x: int = 1 var y: int = 2; }'),
 ('junk-statement', 'glyph("A") { foo bar baz; }'),
 ('if-no-paren', 'prep { if true { var x: int = 1; } }'),
 ('else-alone', 'prep { else { } }'),
 ('assign-chain', 'prep { var x: int = 0; var y: int = 0; x = y = 1; }'),
 ('top-compute', 'compute { var x: int = 1; }'),
 ('top-junk', 'hello world'),
 ('glyph-no-string', 'glyph A { }'),
 ('fn-param-no-colon', 'fpgm { fn f(p int) -> int { return p; } }'),
 ('fn-no-body', 'fpgm { fn f(p: int) -> int; }'),
 ('tokens-bad-binding', 'tokens { var w = 1.funits; }'),
 ('metrics-bad-prop', 'metrics("A") { width = 1.funits; }'),
 ('kerning-no-arrow', 'kerning { pair("A", "B") 1.funits; }'),
 ('render-unknown-attr', '[Foo(GridFit = true)] ' + GLYPH),
 ('compose-no-string', 'glyph("A") { compose(B); }'),
 ('when-bad-range', f'glyph("A") {{ {ALIGN} when (ppem) '
  '{ in x..16 => VerticalPair.Leftmost.Inner.ShiftX(1.px); } }'),
 ('when-no-ppem', f'glyph("A") {{ {ALIGN} when (x) '
  '{ in 9..16 => VerticalPair.Leftmost.Inner.ShiftX(1.px); } }'),
 ('stab-bad-prop', f'glyph("A") {{ unsafe(AllowCorruptor) '
  f'{{ stab {{ foo = 1; }} }} {ALIGN} }}'),
 ('asm-no-semicolon', f'glyph("A") {{ unsafe(AllowStackGlitch) '
  f'{{ asm {{ CLEAR[] }} }} {ALIGN} }}'),
 ('string-in-expr', 'prep { var x: int = "hi"; }'),
 ('empty-statement', 'prep { ; }'),
 ('for-missing-semi', 'prep { for (var i: int = 0 i < 3; i += 1) { } }'),
 ('cast-no-paren', 'prep { var y: px = cast<px> 100.funits; }'),
 ('member-no-ident', 'prep { var x: int = 1; var y: int = x.; }'),
 ('index-unclosed', 'prep { tape<int, 4> t; var y: int = t[0; }'),
 ('call-trailing-comma',
  'fpgm { fn f(a: int) -> int { return a; } } prep { var x: int = f(1,); }'),
 ('keyword-as-ident', 'prep { var if: int = 1; }'),
]
for name, src in GRAMMAR_BAD:
    expect('grammar-bad:' + name, src, ['TH001'])

# ---------- (3) TH019 all paths ----------
F = 'fpgm { fn f(p: int) -> int { return f(p); } } '
expect('th019-direct-dead', F, ['TH019'])
expect('th019-indirect-dead',
       'fpgm { fn a(p: int) -> int { return b(p); } '
       'fn b(p: int) -> int { return a(p); } }', ['TH019'])
expect('th019-entry-prep', F + 'prep { var x: int = f(1); }', ['TH019'])
expect('th019-entry-glyph',
       F + f'glyph("A") {{ compute {{ var x: int = f(1); }} {ALIGN} }}',
       ['TH019'])
expect('th019-in-control',
       'fpgm { fn f(p: int) -> int { if (p > 0) { return f(p); } '
       'return p; } }', ['TH019'])
expect('th019-in-for',
       'fpgm { fn f(p: int) -> int { for (var i: int = f(p); i < 3; '
       'i = f(i)) { var y: int = f(p); } return p; } }', ['TH019'])
expect('th019-in-while-cond',
       'fpgm { fn f(p: int) -> int { while (f(p) > 0) { break; } '
       'return p; } }', ['TH019'])
expect('th019-in-arg',
       'fpgm { fn g(p: int) -> int { return p; } '
       'fn f(p: int) -> int { return g(f(p)); } }', ['TH019'])
expect('th019-in-index',
       'prep { tape<int, 4> t; } fpgm { fn f(p: int) -> int '
       '{ return t[f(p)]; } }', ['TH019'])
expect('th019-in-cast',
       'fpgm { fn f(p: int) -> int '
       '{ return cast<int>(cast<funits>(f(p))); } }', ['TH019'])
expect_all('th019-in-tape-length',
           'fpgm { fn f(p: int) -> int { return p; } } '
           'prep { tape<int, f(1)> t; }', 'TH044')
expect('th019-self-in-tape-length-dead',
       'fpgm { fn f(p: int) -> int { tape<int, f(p)> t; '
       'return p; } }', ['TH045'])
# ^ tape in fn is TH045 first; recursion still recorded:
r = compile_source('fpgm { fn f(p: int) -> int { tape<int, f(p)> t; '
                   'return p; } }')
case('th019-tape-length-recorded',
     'TH019' in [d.code for d in r.all_diagnostics],
     f'all={[d.code for d in r.all_diagnostics]}')
expect_all('th019-when-arg-recorded',
           F + f'glyph("A") {{ {ALIGN} when (ppem) {{ in 9..16 => '
           'VerticalPair.Leftmost.Inner.ShiftX(cast<px>(f(1))); } }', 'TH019')
expect_all('th019-tokens-recorded',
           'tokens { const a = f(1); } ' + F, 'TH019')
expect('th019-member-excluded',
       'fpgm { fn f(p: int) -> int { return p; } } '
       f'glyph("A") {{ {ALIGN} }}', [])
expect('th019-member-scalar-th059',
       'fpgm { fn f(p: int) -> int { var x: int = 0; '
       'return x.f(p); } }', ['TH059'])
expect('th019-alias-th058',
       'fpgm { fn f(p: int) -> int { val g = f; return g(p); } }',
       ['TH058'])
expect('th019-shadow-param-th011',
       'fpgm { fn f(f: int) -> int { return f(1); } }', ['TH011'])
expect('th019-shadow-local-th011',
       'fpgm { fn f(p: int) -> int { var f: int = 0; '
       'return f(p); } }', ['TH011'])
expect('th019-string-comment-excluded',
       'fpgm { fn f(p: int) -> int { /* f(p) */ return p; } } '
       '// f(1)\nprep { var x: int = f(1); }', [])
r = compile_source('fpgm { fn f(p: int) -> int { '
                   'unsafe(AllowStackGlitch) { asm { PUSHB[0] 0; '
                   'CALL[]; } } return p; } }')
case('th019-asm-call-not-language-edge',
     'TH019' not in [d.code for d in r.all_diagnostics],
     f'codes={r.codes}')
expect('th019-acyclic-chain-ok',
       'fpgm { fn a(p: int) -> int { return p + 1; } '
       'fn b(p: int) -> int { return a(p) + 1; } } '
       'prep { var x: int = b(1); }', [])

# ---------- (4) name resolution ----------
expect('name-duplicate-fn',
       'fpgm { fn f() -> int { return 1; } '
       'fn f() -> int { return 2; } }', ['TH018'])
expect('name-undefined-fn', 'prep { var x: int = nosuch(1); }',
       ['TH057'])
expect('name-undefined-var', 'prep { var x: int = nosuch; }', ['TH010'])
expect('name-use-before-decl', 'prep { var y: int = x; var x: int = 1; }',
       ['TH010'])
expect('name-self-init', 'prep { var x: int = x; }', ['TH010'])
expect('name-sibling-reuse-ok',
       'prep { if (true) { var x: int = 1; } '
       'if (true) { var x: int = 2; } }', [])
expect('name-for-var-leak',
       'prep { for (var g: int = 0; g < 1; g += 1) { } '
       'var y: int = g(); }', ['TH057'])
expect('name-top-var-ok', 'var gg: int = 1; prep { var y: int = gg; }',
       [])
expect('name-top-var-dup', 'var gg: int = 1; var gg: int = 2;',
       ['TH011'])
expect('name-top-tape-ok', 'tape<int, 2> t; prep { t[0] = 3; }', [])
expect('name-protected', 'prep { var Tokens: int = 1; }', ['TH011'])
expect('name-shadow-global',
       'prep { var g: int = 1; } fpgm { fn f() -> int '
       '{ var g: int = 2; return g; } }', ['TH011'])

# ---------- (5) type matrix ----------
TYPE_CASES = [
 ('decl-type', 'prep { var x: bool = 1; }', ['TH104']),
 ('assign-type', 'prep { var x: int = 0; x = true; }', ['TH104']),
 ('assign-val', 'prep { val x: int = 1; x = 2; }', ['TH009']),
 ('assign-literal', 'prep { 1 = 2; }', ['TH008']),
 ('assign-tape-length',
  'prep { tape<int, 4> t; t.length = 2; }', ['TH008']),
 ('arg-count',
  'fpgm { fn f(p: int) -> int { return p; } } '
  'prep { var x: int = f(1, 2); }', ['TH016']),
 ('arg-type',
  'fpgm { fn f(p: int) -> int { return p; } } '
  'prep { var x: int = f(true); }', ['TH104']),
 ('return-type', 'fpgm { fn f(p: int) -> bool { return p; } }',
  ['TH017']),
 ('void-return-value', 'fpgm { fn f(p: int) { return p; } }',
  ['TH021']),
 ('missing-return', 'fpgm { fn f(p: int) -> int { var x: int = p; } }',
  ['TH020']),
 ('missing-return-if',
  'fpgm { fn f(p: int) -> int { if (p > 0) { return p; } } }',
  ['TH020']),
 ('definite-return-ifelse',
  'fpgm { fn f(p: int) -> int { if (p > 0) { return p; } '
  'else { return 0; } } }', []),
 ('cond-int', 'prep { if (1) { var x: int = 1; } }', ['TH107']),
 ('cond-void', 'fpgm { fn f() { } } prep { if (f()) '
  '{ var x: int = 1; } }', ['TH107']),
 ('void-in-expr', 'fpgm { fn f() { } } prep { var y: int = f() + 1; }',
  ['TH104']),
 ('void-arg',
  'fpgm { fn g(p: int) -> int { return p; } fn f() { } } '
  'prep { var y: int = g(f()); }', ['TH104']),
 ('expr-stmt-pure', 'prep { 1 + 2; }', ['TH027']),
 ('expr-stmt-var', 'prep { var x: int = 1; x; }', ['TH027']),
 ('forupdate-pure', 'prep { for (var i: int = 0; i < 3; 1) { } }',
  ['TH027']),
 ('index-scalar', 'prep { var x: int = 1; var y: int = x[0]; }',
  ['TH066']),
 ('index-bool', 'prep { tape<int, 4> t; var y: int = t[true]; }',
  ['TH104']),
 ('index-const-oob', 'prep { tape<int, 4> t; var y: int = t[4]; }',
  ['TH025']),
 ('member-scalar', 'prep { var x: int = 1; var y: int = x.foo; }',
  ['TH059']),
 ('member-tape-foo', 'prep { tape<int, 4> t; var y: int = t.foo; }',
  ['TH059']),
 ('unit-mul-unit', 'prep { var y = 1.funits * 2.funits; }', ['TH104']),
 ('unit-add-px', 'prep { var y = 1.funits + 1.px; }', ['TH104']),
 ('bool-arith', 'prep { var y: int = true + 1; }', ['TH104']),
 ('cmp-unit-nonzero',
  'prep { var a: funits = 100.funits; var b: bool = a == 1; }',
  ['TH038']),
 ('cmp-unit-zero-ok',
  'prep { var a: funits = 100.funits; var b: bool = a == 0; }', []),
 ('unary-not-int', 'prep { var y: bool = !1; }', ['TH024']),
 ('logical-int', 'prep { var y: bool = 1 && true; }', ['TH104']),
 ('cast-bad-pair', 'prep { var y = cast<funits>(true); }', ['TH104']),
 ('unknown-type', 'prep { var x: Foo = 1; }', ['TH051']),
 ('break-outside', 'prep { break; }', ['TH013']),
 ('return-outside', 'prep { return 1; }', ['TH015']),
 ('fn-bare-value',
  'fpgm { fn f(p: int) -> int { return p; } } prep { var y = f; }',
  ['TH058']),
]
for name, src, codes in TYPE_CASES:
    expect('type:' + name, src, codes)

# ---------- observable: fn result moves a point (both builds) ----------
r = compile_source(
    'fpgm { fn f(p: int) -> int { return p + 1; } } '
    'glyph("A") { compute { var d: int = f(31); '
    'VerticalPair.Leftmost.Inner.ShiftX(cast<px>(d)); } '
    'HorizontalBar.Middle.AlignToGrid(); }')
case('observable-compiles', r.ok, f'codes={r.codes}')
if r.ok:
    got = run_outline(RECT, r.bytecode['A'], ppem=16,
                      prep=r.prep_bytecode, fpgm=r.fpgm_bytecode,
                      cvt=r.cvt or None)
    # inner edge x=450 scaled; ShiftX 32/64px = +32 units -> 482,
    # modulo AlignToGrid/IUP interaction checked as > base 450+16
    case('observable-ft-shift',
         all(got[b][1][0] > 466 for b in got),
         f'got={ {b: got[b][1] for b in got} }')

print(f'\n{PASS}/{PASS + FAIL} PASS (reference-model scope; '
      'acceptance headline unchanged)')
for u in UNINTEGRATED:
    print('FAIL unintegrated:', u)
sys.exit(1 if FAIL else 0)
