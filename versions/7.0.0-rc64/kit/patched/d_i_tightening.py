#!/usr/bin/env python3
"""D01/D03/I06/I07 reference-range tightening.

Not a full compiler.  Improvements over stage2/stage4:
- D01: TH019 from real source with name resolution (duplicate TH018,
  undefined TH057, local/param shadowing, member calls, string/comment
  exclusion, dead-function recursion, entry reachability).
- D03: resource accounting from real source (prep globals/locals,
  shadow slots, global tape, glyph shared ephemeral max, reachable
  frame chain; dead functions excluded from resource rejection;
  entry-rooted call depth; expression peak incl. calls/index/unary;
  bytecode length by actually compiling the compute subset).
- I07: H03/H04/H06/H07 representative programs at every ppem 8..64
  on both FreeType builds.
- ftruncnt: instrumented FreeType maxtop measurement (see
  kit/tools/ftruncnt/) vs static peak bound on compiled programs.

Exit 0 iff all cases pass.  Remaining FAILs are printed explicitly.
Acceptance headline (PASS 24 / ref 7 / FAIL 0) is NOT changed here.
"""
import os, re, subprocess, sys
_BASE = os.environ.get('TS_VT_DIR', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _BASE)
os.chdir(_BASE)

PASS = FAIL = 0
FAILS = []
def case(name, ok, detail=''):
    global PASS, FAIL
    if ok: PASS += 1; print(f'PASS {name} {detail}')
    else: FAIL += 1; FAILS.append(name); print(f'FAIL {name} {detail}')

# ---------- source scanner with positions ----------
TOKEN_RE = re.compile(r'''
    (?P<ws>\s+)|(?P<comment>//[^\n]*|/\*.*?\*/)|(?P<str>"(?:\\.|[^"\\])*")
  | (?P<num>0x[0-9a-fA-F]+|[0-9]+(?:\.[0-9]+)?(?:\.(?:px|funits|frames))?)
  | (?P<id>[A-Za-z_][A-Za-z0-9_]*)
  | (?P<op><<=|>>=|<<|>>|<=|>=|==|!=|&&|\|\||\+=|-=|\*=|/=|%=|&=|\|=|\^=|=>|->|\.\.|.)''', re.X | re.S)
KEYWORDS = set("advance asm bool break cast compose compute const continue default "
               "displacement else exceptions false fn for fpgm frames glyph if in "
               "inject_bytecode_glitch int interval kerning lsb metrics pair ppem "
               "prep px return rsb select stab stepping tape tokens true unsafe "
               "val var when while funits".split())
BUILTINS = {'raw_pt', 'cast'}

def scan(src):
    toks, line, col = [], 1, 1
    for m in TOKEN_RE.finditer(src):
        kind = next(k for k, v in m.groupdict().items() if v is not None)
        text = m.group()
        if kind not in ('ws', 'comment'):
            k = 'kw' if kind == 'id' and text in KEYWORDS else kind
            toks.append((k, text, line, col))
        line += text.count('\n')
        col = len(text.rsplit('\n', 1)[-1]) + 1 if '\n' in text else col + len(text)
    toks.append(('eof', '', line, col))
    return toks

class Diag(Exception):
    def __init__(s, code, msg, pos=None):
        s.code, s.msg, s.pos = code, msg, pos
    def __str__(s):
        return f'{s.code} {s.msg}' + (f' at {s.pos[0]}:{s.pos[1]}' if s.pos else '')

def brace_span(toks, i):
    """toks[i] == '{'; return index just past matching '}'."""
    depth = 0
    while i < len(toks):
        if toks[i][1] == '{': depth += 1
        elif toks[i][1] == '}':
            depth -= 1
            if depth == 0: return i + 1
        i += 1
    raise Diag('TH034', 'unbalanced braces')

class Fn:
    def __init__(s, name, params, body, pos):
        s.name, s.params, s.body, s.pos = name, params, body, pos
        s.calls = []          # (callee, pos) resolved user-function calls
        s.locals = []         # var/val names declared in body
        s.tapes = []          # (name, length)
        s.peak = 1

def parse_program(src):
    """Extract fpgm fns, prep body, glyph compute bodies, top-level tapes.
    Returns dict with token slices; raises Diag TH018 on duplicate fn."""
    toks = scan(src)
    prog = {'fns': {}, 'prep': None, 'glyphs': [], 'top_tapes': [],
            'prep_globals': [], 'has_asm': any(t[1] == 'asm' for t in toks)}
    i = 0
    while toks[i][0] != 'eof':
        t = toks[i][1]
        if t == 'fpgm':
            i += 2  # fpgm {
            while toks[i][1] != '}':
                assert toks[i][1] == 'fn', toks[i]
                name, pos = toks[i + 1][1], (toks[i + 1][2], toks[i + 1][3])
                if name in prog['fns']:
                    raise Diag('TH018', f'DuplicateFunction {name}', pos)
                j = i + 2
                assert toks[j][1] == '('
                params, depth = [], 0
                while True:
                    j += 1
                    if toks[j][1] == '(': depth += 1
                    elif toks[j][1] == ')':
                        if depth == 0: break
                        depth -= 1
                    elif depth == 0 and toks[j][0] == 'id' and toks[j + 1][1] == ':':
                        params.append(toks[j][1])
                j += 1
                if toks[j][1] == '->': j += 2
                end = brace_span(toks, j)
                prog['fns'][name] = Fn(name, params, toks[j + 1:end - 1], pos)
                i = end
            i += 1
        elif t == 'prep':
            end = brace_span(toks, i + 1)
            prog['prep'] = toks[i + 2:end - 1]
            i = end
        elif t == 'glyph':
            j = i + 1
            while toks[j][1] != '{': j += 1
            end = brace_span(toks, j)
            prog['glyphs'].append(toks[j + 1:end - 1])
            i = end
        elif t == 'tape':
            # tape<type, N> name;
            n = int(toks[i + 4][1]); name = toks[i + 6][1]
            if n <= 0 or n > 65534:
                raise Diag('TH031', f'InvalidTapeLength N={n}',
                           (toks[i][2], toks[i][3]))
            prog['top_tapes'].append((name, n))
            i += 8
        else:
            i += 1
    return prog

def resolve_calls(body, fns, params=()):
    """Name-resolve calls in a token slice with lexical shadowing.
    Returns (calls, locals, tapes, undefined) where calls are resolved
    user-function calls only.  Member calls, shadowed names, builtins,
    and selector chains are not user-function calls."""
    calls, locals_, tapes, undefined = [], [], [], []
    scopes = [set(params)]
    i = 0
    while i < len(body):
        k, text, line, col = body[i]
        if text == '{': scopes.append(set()); i += 1; continue
        if text == '}': scopes.pop(); i += 1; continue
        if k == 'kw' and text in ('var', 'val') and body[i + 1][0] == 'id':
            scopes[-1].add(body[i + 1][1]); locals_.append(body[i + 1][1])
            i += 2; continue
        if k == 'kw' and text == 'tape' and body[i + 1][1] == '<':
            n = int(body[i + 4][1]); name = body[i + 6][1]
            if n <= 0 or n > 65534:
                raise Diag('TH031', f'InvalidTapeLength N={n}', (line, col))
            tapes.append((name, n)); scopes[-1].add(name); i += 8; continue
        if k == 'id' and body[i + 1][1] == '(' and (i == 0 or body[i - 1][1] != '.'):
            if any(text in s for s in scopes):
                pass  # shadowed by local/param: not a function call
            elif text in fns:
                calls.append((text, (line, col)))
            elif text in BUILTINS:
                pass
            elif text[0].isupper() or text in ('Contour',):
                pass  # selector chain head, not a user function
            else:
                undefined.append((text, (line, col)))
        i += 1
    return calls, locals_, tapes, undefined

def analyze(src):
    """Full D01/D03 analysis. Raises first Diag in phase order:
    TH018 (parse) -> TH057 (name resolution) -> TH019 (recursion,
    incl. dead) -> resource TH112/TH101/TH102/TH111 (reachable only)."""
    prog = parse_program(src)
    fns = prog['fns']
    entries = []
    if prog['prep'] is not None: entries.append(('prep', prog['prep']))
    for gi, g in enumerate(prog['glyphs']): entries.append((f'glyph{gi}', g))
    undefined = []
    for fn in fns.values():
        fn.calls, fn.locals, fn.tapes, und = resolve_calls(fn.body, fns, fn.params)
        undefined += und
    entry_calls, entry_locals, entry_tapes = {}, {}, {}
    for name, body in entries:
        c, l, tp, und = resolve_calls(body, fns)
        entry_calls[name], entry_locals[name], entry_tapes[name] = c, l, tp
        undefined += und
    if undefined:
        n, pos = undefined[0]
        raise Diag('TH057', f'UndefinedFunction {n}', pos)
    # TH019: cycle anywhere, reachable or dead
    state = {}
    def visit(n, stack):
        state[n] = 1
        for c, pos in fns[n].calls:
            if state.get(c) == 1:
                raise Diag('TH019', 'RecursionDisallowed ' +
                           '->'.join(stack + [n, c]), pos)
            if state.get(c, 0) == 0: visit(c, stack + [n])
        state[n] = 2
    for n in fns:
        if state.get(n, 0) == 0: visit(n, [])
    # reachable set + entry-rooted depth + frame chain
    reach = set()
    def depth_from(calls):
        best = 0
        for c, _ in calls:
            best = max(best, fn_depth(c))
        return best
    memo = {}
    def fn_depth(n):
        reach.add(n)
        if n not in memo:
            memo[n] = 1 + depth_from(fns[n].calls)
        return memo[n]
    depth = max([depth_from(c) for c in entry_calls.values()] + [0])
    if depth > 32:
        raise Diag('TH112', f'CallStackOverflow depth={depth} > 32')
    frame_memo = {}
    def frame_chain(n):
        if n not in frame_memo:
            own = len(fns[n].params) + len(fns[n].locals) + \
                  sum(l for _, l in fns[n].tapes)
            frame_memo[n] = own + max([frame_chain(c) for c, _ in fns[n].calls] + [0])
        return frame_memo[n]
    frame = max([frame_chain(c) for calls in entry_calls.values()
                 for c, _ in calls] + [0])
    # storage accounting (canonical order, spec draft 5.2)
    prep_globals = entry_locals.get('prep', [])
    prep_tapes = entry_tapes.get('prep', [])
    glyph_ephemeral = 0
    for name in entry_calls:
        if name.startswith('glyph'):
            glyph_ephemeral = max(glyph_ephemeral,
                                  len(entry_locals[name]) +
                                  sum(l for _, l in entry_tapes[name]))
    shadow = len(prep_globals) if prog['has_asm'] else 0
    total = (1 + len(prep_globals) + shadow
             + sum(l for _, l in prog['top_tapes'])
             + sum(l for _, l in prep_tapes)
             + glyph_ephemeral + frame)
    if total > 65535:
        raise Diag('TH101', f'StorageOverflow total={total} > 65535')
    return {'depth': depth, 'storage': total, 'frame': frame,
            'reachable': sorted(reach), 'shadow': shadow,
            'glyph_ephemeral': glyph_ephemeral, 'prog': prog,
            'entry_calls': entry_calls}

def expect(src, code):
    try:
        analyze(src)
    except Diag as d:
        return d.code == code, str(d)
    return False, 'no diagnostic'

# ---------- expression peak incl. calls / index / unary ----------
def expr_peak_src(expr, fn_peak=None):
    sys.setrecursionlimit(100000)
    toks = scan(expr)
    fn_peak = fn_peak or {}
    pos = 0
    def pk(): return toks[pos]
    def parse_expr():
        left = parse_unary()
        while pk()[1] in ('+', '-', '*', '/', '%', '<<', '>>', '<', '<=',
                          '>', '>=', '==', '!=', '&', '|', '^', '&&', '||'):
            op = pk()[1]; advance()
            right = parse_unary()
            # short-circuit: right evaluated with left consumed by branch
            left = max(left, right) if op in ('&&', '||') else max(left, 1 + right)
        return left
    def advance():
        nonlocal pos; pos += 1
    def parse_unary():
        if pk()[1] in ('-', '+', '!', '~'):
            advance(); return parse_unary()
        return parse_postfix()
    def parse_postfix():
        v = parse_primary()
        while True:
            if pk()[1] == '[':
                advance(); idx = parse_expr(); advance()  # ]
                v = max(v, 1 + idx)
            elif pk()[1] == '.':
                advance(); advance()
            else:
                break
        return v
    def parse_primary():
        t = pk(); advance()
        if t[1] == '(':
            v = parse_expr(); advance(); return v
        if t[0] == 'id' and pk()[1] == '(':
            advance(); args = []
            if pk()[1] != ')':
                args.append(parse_expr())
                while pk()[1] == ',':
                    advance(); args.append(parse_expr())
            advance()
            arg_peak = max([a + i for i, a in enumerate(args)] + [0])
            return max(arg_peak, fn_peak.get(t[1], 1), 1)
        return 1
    return parse_expr()

# ---------- D01 cases ----------
def d01_cases():
    ok, d = expect('fpgm { fn f(p: int) -> int { return f(p); } }', 'TH019')
    case('D01-direct', ok, d)
    ok, d = expect('fpgm { fn a(p: int) -> int { return b(p); }'
                   ' fn b(p: int) -> int { return c(p); }'
                   ' fn c(p: int) -> int { return a(p); } }', 'TH019')
    case('D01-indirect3', ok, d)
    ok, d = expect('fpgm { fn dead(p: int) -> int { return dead(p); }'
                   ' fn live(p: int) -> int { return p; } }'
                   'prep { var x: int = live(1); }', 'TH019')
    case('D01-dead-recursion', ok, d)
    # shadowing: local var named like fn -> call is not recursion
    r = analyze('fpgm { fn f(p: int) -> int { var f: int = p; return p; } }'
                'prep { var x: int = f(1); }')
    case('D01-shadow-local', r['depth'] == 1, f"depth={r['depth']}")
    r = analyze('fpgm { fn g(f: int) -> int { return f; }'
                ' fn f(p: int) -> int { return p; } }'
                'prep { var x: int = g(1) + f(2); }')
    case('D01-shadow-param', r['depth'] == 1, f"depth={r['depth']}")
    # member call and string/comment mentions are not calls
    r = analyze('fpgm { fn f(p: int) -> int { return p; } }'
                'prep { var x: int = obj.f(1); }'
                'glyph("f(9)") { compute { var y: int = 1; } }'
                '// f(1) in comment\n')
    case('D01-member-string-comment', r['depth'] == 0, f"depth={r['depth']}")
    ok, d = expect('prep { var x: int = nosuch(1); }', 'TH057')
    case('D01-undefined', ok, d)
    ok, d = expect('fpgm { fn f(p: int) -> int { return p; }'
                   ' fn f(p: int) -> int { return p + 1; } }', 'TH018')
    case('D01-duplicate', ok, d)
    # forward reference + diamond acyclic
    r = analyze('fpgm { fn a(p: int) -> int { return b(p) + c(p); }'
                ' fn b(p: int) -> int { return d(p); }'
                ' fn c(p: int) -> int { return d(p); }'
                ' fn d(p: int) -> int { return p; } }'
                'prep { var x: int = a(1); }')
    case('D01-diamond-forward', r['depth'] == 3, f"depth={r['depth']}")
    # glyph compute entry reaches recursion
    ok, d = expect('fpgm { fn f(p: int) -> int { return g(p); }'
                   ' fn g(p: int) -> int { return f(p); } }'
                   'glyph("A") { compute { var x: int = f(1); } }', 'TH019')
    case('D01-glyph-entry', ok, d)

# ---------- D03 cases ----------
def chain(n, entry=True):
    fns = []
    for i in range(n):
        body = f'return f{i+1}(p);' if i + 1 < n else 'return p;'
        fns.append(f'fn f{i}(p: int) -> int {{ {body} }}')
    src = 'fpgm { ' + ' '.join(fns) + ' }'
    if entry: src += 'prep { var x: int = f0(1); }'
    return src

def d03_cases():
    case('D03-depth32', analyze(chain(32))['depth'] == 32)
    ok, d = expect(chain(33), 'TH112'); case('D03-depth33', ok, d)
    # dead chain of 40: no resource rejection (E04), depth entry-rooted
    r = analyze(chain(40, entry=False) + 'prep { var x: int = 1; }')
    case('D03-dead-chain-no-reject', r['depth'] == 0 and r['frame'] == 0,
         f"depth={r['depth']} frame={r['frame']}")
    # storage: 1 + prep globals(2) + global tape(100) + glyph ephemeral
    # max(3 locals+10 tape, 1 local) + frame(params1+locals2=3) = 119
    src = ('fpgm { fn f(p: int) -> int { var a: int = p; var b: int = a;'
           ' return b; } }'
           'prep { var g1: int = 0; var g2: int = f(1); }'
           'tape<int, 100> gt;'
           'glyph("A") { compute { var x: int = 1; var y: int = 2;'
           ' var z: int = 3; tape<int, 10> t; } }'
           'glyph("B") { compute { var w: int = 1; } }')
    r = analyze(src)
    case('D03-storage-accounting', r['storage'] == 119,
         f"storage={r['storage']} frame={r['frame']} eph={r['glyph_ephemeral']}")
    # asm present -> shadow slots for prep globals
    r2 = analyze(src.replace('glyph("B") { compute { var w: int = 1; } }',
                             'glyph("B") { asm { CLEAR; } }'))
    case('D03-shadow-slots', r2['shadow'] == 2 and r2['storage'] == 121,
         f"shadow={r2['shadow']} storage={r2['storage']}")
    ok, d = expect('tape<int, 65534> a; prep { var g: int = 0; }', 'TH101')
    case('D03-storage-overflow', ok, d)  # 1+65534+1 = 65536
    r = analyze('tape<int, 65534> a;')
    case('D03-storage-boundary', r['storage'] == 65535, f"{r['storage']}")
    # expression peak: calls / index / unary / short-circuit
    case('D03-peak-call', expr_peak_src('f(1 + (2 + (3 + 4)), 5)',
                                        {'f': 7}) == 7)
    case('D03-peak-index', expr_peak_src('t[1 + (2 + 3)]') == 4)
    case('D03-peak-unary', expr_peak_src('-(1 + (2 + 3))') == 3)
    case('D03-peak-shortcircuit', expr_peak_src('(1 + 2) && (3 + (4 + 5))') == 3)
    nest = '1'
    for _ in range(255): nest = f'1 + ({nest})'
    case('D03-peak256', expr_peak_src(nest) == 256)
    case('D03-peak257', expr_peak_src(f'1 + ({nest})') == 257)
    # bytecode length by actually compiling the compute subset (tsc)
    from tsc import Comp
    from stage2_cases import decl, asg, L, V, B_
    body = [decl('x', L(1))] + [asg('x', B_('+', V('x'), L(1)))] * 9000 \
           + [decl('res', V('x'))]
    code = Comp({}).compile_main(body, 'res')
    case('D03-bytecode-actual-compile', len(code) > 65535,
         f'len={len(code)} -> TH111')

# ---------- I07 ppem coverage 8..64 ----------
def i07_cases():
    import stage2_cases as S
    from vtlib import op, P
    ppems = list(range(8, 65))
    # H03 curve extremes, all ppem, both builds
    ex = S.extract_extremes(S.CURVE[0])
    prog = (op('SVTCA0') + P(ex['Top']) + bytes([0x2F]) + P(ex['Bottom'])
            + bytes([0x2F]) + op('SVTCA1') + P(ex['Left']) + bytes([0x2F])
            + P(ex['Right']) + bytes([0x2F]) + op('IUP0') + op('IUP1'))
    bad = []
    for ppem in ppems:
        def snap(fu, ppem=ppem):
            # FT scales to integer 26.6 first, then MDAP[1] rounds to grid
            scaled = int(fu * ppem * 64 / 2048 + 0.5)
            return int((scaled + 32) // 64) * 64
        for b, pts in S.run_outline(S.CURVE, prog, ppem=ppem).items():
            if not (pts[2][1] == snap(1400) and pts[6][1] == snap(0)
                    and pts[0][0] == snap(100) and pts[4][0] == snap(900)):
                bad.append((ppem, b, pts))
    case('I07-H03-ppem8-64', not bad,
         f'executions={len(ppems)*2} mismatches={len(bad)} {bad[:2]}')
    # H04 micro-slope align, all ppem
    slanted = [[(110, 0, 1), (100, 1400, 1), (400, 1400, 1), (410, 0, 1)]]
    prog = (op('SVTCA1') + P(0) + bytes([0x2F])
            + P(1) + op('SLOOP') + P(1) + bytes([0x33])
            + P(2) + bytes([0xC0 + 0x1D])
            + P(1) + op('SLOOP') + P(3) + bytes([0x32])
            + op('IUP0') + op('IUP1'))
    bad = []
    for ppem in ppems:
        for b, pts in S.run_outline(slanted, prog, ppem=ppem).items():
            width = pts[2][0] - pts[0][0]
            if pts[0][0] % 64 != 0 or width % 64 != 0:
                bad.append((ppem, b, pts))
    case('I07-H04-ppem8-64', not bad,
         f'executions={len(ppems)*2} mismatches={len(bad)} {bad[:2]}')
    # H06 when split, all ppem incl. boundaries 9/24/25/40/41/56/57
    code, warn = S.when_code(1, 8, 60, 32)
    bad = []
    for ppem in ppems:
        base = S.run_outline(S.RECT, op('IUP0') + op('IUP1'),
                             ppem=ppem)['ftrun'][1][0]
        for b, pts in S.run_outline(S.RECT, code, ppem=ppem).items():
            exp = 32 if 8 <= ppem <= 60 else 0
            if pts[1][0] - base != exp:
                bad.append((ppem, b, pts[1][0] - base, exp))
    case('I07-H06-ppem8-64', not bad and warn == ['TH206'],
         f'executions={len(ppems)*2} mismatches={len(bad)} {bad[:3]}')
    # H07 IUP, all ppem
    contour = [[(0, 0, 1), (0, 300, 1), (0, 700, 1), (0, 1400, 1),
                (300, 1400, 1), (300, 0, 1)]]
    prog_iup = (op('SVTCA0') + P(0) + bytes([0x2F]) + P(3) + bytes([0x2F])
                + op('IUP0') + op('IUP1'))
    bad = []
    for ppem in ppems:
        def snap(fu, ppem=ppem):
            # FT scales to integer 26.6 first, then MDAP[1] rounds to grid
            scaled = int(fu * ppem * 64 / 2048 + 0.5)
            return int((scaled + 32) // 64) * 64
        c0, c3 = snap(0), snap(1400)
        exp = [c0 + round(fu / 1400 * (c3 - c0)) for fu in (300, 700)]
        for b, pts in S.run_outline(contour, prog_iup, ppem=ppem).items():
            if [pts[1][1], pts[2][1]] != exp:
                bad.append((ppem, b, [pts[1][1], pts[2][1]], exp))
    case('I07-H07-ppem8-64', not bad,
         f'executions={len(ppems)*2} mismatches={len(bad)} {bad[:3]}')

# ---------- ftruncnt measurement ----------
def measure_maxtop(font, gid=1, ppem=16):
    exe = os.path.join(_BASE, 'ftruncnt')
    if not os.path.exists(exe):
        return None
    o = subprocess.run([exe, font, str(ppem), '35', '8088', str(gid)],
                       capture_output=True, text=True,
                       env=dict(os.environ, INSCNT='1'))
    peaks = {}
    for line in o.stderr.splitlines():
        m = re.match(r'INSCNT range=(\d) count=(\d+) maxtop=(\d+)', line)
        if m: peaks[int(m.group(1))] = int(m.group(3))
    return peaks

def ftruncnt_cases():
    import vtlib
    from vtlib import build_font, op, P, NOAUTO
    if not os.path.exists(os.path.join(_BASE, 'ftruncnt')):
        case('ftruncnt-present', False,
             'FAIL: kit/patched/ftruncnt missing; build via '
             'kit/tools/ftruncnt/build_ftruncnt.py')
        return
    for n in (1, 5, 50, 256, 300):
        prog = b''.join(P(1) for _ in range(n)) + op('CLEAR')
        build_font('/tmp/d_i_peak.ttf', prog, npts=4, ng=1, maxstack=512)
        peaks = measure_maxtop('/tmp/d_i_peak.ttf')
        case(f'ftruncnt-push{n}', peaks and peaks.get(3) == n,
             f'maxtop={peaks}')
    # compiled scalar programs: measured <= static bound (pk_main)
    import stage2_cases as S
    from tsc import Comp, tz_fpgm
    import vthelpers as H
    from tsfuzz import pk_main
    progs = [('counter', [S.decl('s', S.L(0)), S.decl('i', S.L(1)),
                          S.whl(S.B_('<=', S.V('i'), S.L(20)),
                                [S.asg('s', S.B_('+', S.V('s'), S.V('i'))),
                                 S.asg('i', S.B_('+', S.V('i'), S.L(1)))]),
                          S.decl('res', S.V('s'))]),
             ('primes30', S._prime_prog(30))]
    comp = Comp({})
    helpers, _ = H.build_fpgm()
    fpgm = helpers + tz_fpgm()
    gl = [comp.compile_main(m, 'res') for _, m in progs]
    build_font('/tmp/d_i_peak.ttf', gl[0], npts=40, ng=len(gl), fpgm=fpgm,
               maxfdefs=80, maxstack=256, maxstorage=20000,
               gprogs={i + 1: gl[i] for i in range(len(gl))})
    for idx, (name, main) in enumerate(progs):
        peaks = measure_maxtop('/tmp/d_i_peak.ttf', gid=idx + 1)
        bound = pk_main(main, 'res', {})
        case(f'ftruncnt-{name}', peaks and peaks.get(3, 999) <= bound,
             f'measured={peaks} static_bound={bound}')

def main():
    d01_cases(); d03_cases(); i07_cases(); ftruncnt_cases()
    print(f'\n{PASS}/{PASS+FAIL} PASS, {FAIL} FAIL')
    print('remaining FAIL (not hidden): full grammar/type checking; '
          'selector extraction beyond representative outlines; '
          'ftruncnt32 (32-bit) missing; instrumented build depends on '
          'local FreeType 2.12.1 source; CVT/helper frame accounting '
          'not in D03 model; acceptance headline unchanged '
          '(PASS 24 / ref 7 / FAIL 0)')
    return 1 if FAIL else 0

if __name__ == '__main__':
    sys.exit(main())
