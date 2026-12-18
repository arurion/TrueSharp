#!/usr/bin/env python3
"""Promotion C06 + C03: single-entry coverage with denominators.

C06 (composite TH032, all geometric-operation paths): every selector
head, member, operation, alias form and syntactic context (direct,
alias/upcast/reassignment/shadowing, if/else/while/for body+header,
compute, unsafe nesting, when, stab, call/geo-op arguments, return,
compose offset, before-compose order, unknown chain) goes through
fullpath compile_source() in a compose glyph and must report exactly
TH032 as first fatal with no output.  Pure computation, comments and
strings in a composite glyph must not fire; prep/fpgm geometric
references are TH022; a separate-construct name error keeps phase
priority over TH032 (spec 7.1 local priority only).

C03 (ambiguous extraction TH067): synthetic tied/near-tied/no-candidate
outlines plus a real-font denominator -- 4 fonts x printable ASCII
(U+0021..U+007E) x {Leftmost, Rightmost, Middle}, each attempt a
separate compile_source() call whose codes must be exactly [] /
[TH067] / [TH004].  Composite/empty/unmapped glyphs are counted and
excluded from the attempt denominator.  Independent geo.py extractor
agreement (diagnostic + boundary coords) is checked for every TH067
attempt and a deterministic every-6th sample of the rest; the
disagreement rate over that checked denominator is the reported
misdiagnosis proxy (no ground truth is claimed beyond it).

Reference-model scope; acceptance headline PASS 24 / reference 7 /
FAIL 0 unchanged, not folded in.  Exit 0 iff all pass.
"""
import collections
import os
import sys

_BASE = os.environ.get('TS_VT_DIR', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _BASE)
os.chdir(_BASE)
from fullpath import compile_source, UNINTEGRATED
import geo
import stage4_cases as st

PASS = FAIL = 0


def case(name, ok, detail=''):
    global PASS, FAIL
    if ok:
        PASS += 1
        print(f'PASS {name} {detail}')
    else:
        FAIL += 1
        print(f'FAIL {name} {detail}')


C = 'compose("A" @(0, 0)); '
TOK = 'tokens { val W = 800.funits; } '
FDEF = 'fpgm { fn f(p: int) -> int { return p; } } '


def expect(name, src, want, contours=None):
    # spec 5.5.6(2): compose components must be declared glyphs
    # (TH028, name phase, outranks TH032); declare them at the end
    # so diagnostic positions in the original source are unchanged.
    # The component is a fixture, not the subject: exempt its own
    # DoF by declaration unsafe(IgnoreDof) (spec 5.3 -- a contoured
    # simple glyph with an empty body is otherwise TH002, which
    # would mask the composite-glyph verdict under test).
    for comp in ('A', 'B'):
        if (f'"{comp}" @(' in src or f'compose("{comp}"' in src) \
                and f'glyph("{comp}")' not in src:
            src += f' unsafe(IgnoreDof) glyph("{comp}") {{}}'
    r = compile_source(src, contours)
    ok = r.codes == want and (r.ok if not want else
                              not r.ok and r.bytecode == {}
                              and not r.font_bytes)
    case(name, ok, f'got={r.codes} want={want} ok={r.ok}')
    return r


def glyph(body, pre=''):
    return f'{pre}glyph("X") {{ {C}{body} }}'


# ---------- C06: heads / operations / members ----------
for head in ('VerticalPair.Leftmost', 'VerticalPair.Rightmost',
             'HorizontalBar.Middle', 'Contour[0].Extremes.Top',
             'Contour[0].Extremes.Bottom', 'Contour[0].Extremes.Left',
             'Contour[0].Extremes.Right', 'Baseline', 'CapHeight',
             'raw_pt(0)'):
    r = expect(f'C06-head-{head}', glyph(f'{head}.AlignToGrid();'),
               ['TH032'])
    d = r.diagnostics[0]
    case(f'C06-head-{head}-pos',
         glyph(f'{head}.AlignToGrid();')[d.pos:d.pos + len(head)] == head,
         f'pos={d.pos}')
OPS = [('AlignToGrid', ''), ('ConstrainTo', 'Tokens.W'),
       ('InterpolateBetween',
        'Contour[0].Extremes.Left, Contour[0].Extremes.Right'),
       ('Touch', ''), ('Shift', '1.px'), ('ShiftX', '1.px'),
       ('ShiftY', '1.px')]
for op, arg in OPS:
    expect(f'C06-op-{op}',
           glyph(f'VerticalPair.Leftmost.{op}({arg});', TOK), ['TH032'])
    expect(f'C06-op-alias-{op}',
           glyph(f'val e = VerticalPair.Leftmost.Outer; e.{op}({arg});',
                 TOK), ['TH032'])
for member in ('Outer', 'Inner', 'Left', 'Right', 'Width'):
    expect(f'C06-member-VP.{member}',
           glyph(f'VerticalPair.Leftmost.{member}.AlignToGrid();'),
           ['TH032'])
for member in ('Outer', 'Inner', 'Top', 'Bottom', 'Height'):
    expect(f'C06-member-HB.{member}',
           glyph(f'HorizontalBar.Middle.{member}.AlignToGrid();'),
           ['TH032'])

# ---------- C06: alias / control / argument / return contexts ----------
CTX = {
    'alias-val': 'val e = VerticalPair.Leftmost.Outer; e.AlignToGrid();',
    'alias-annot': 'val e: EdgeRef = VerticalPair.Leftmost.Outer; '
                   'e.AlignToGrid();',
    'alias-upcast': 'val s: Selector = VerticalPair.Leftmost; '
                    's.AlignToGrid();',
    'alias-of-alias': 'val p = VerticalPair.Leftmost; val e = p.Inner; '
                      'e.ShiftX(1.px);',
    'alias-var': 'var e = VerticalPair.Leftmost.Outer; e.AlignToGrid();',
    'alias-unused': 'val e = VerticalPair.Leftmost.Outer;',
    'bare-selector': 'VerticalPair.Leftmost;',
    'bare-alias': 'val e = VerticalPair.Leftmost.Outer; e;',
    'reassign': 'var e = Baseline; e = HorizontalBar.Middle.Top; '
                'e.AlignToGrid();',
    'shadow': 'val e = Baseline; if (ppem > 9) { '
              'val e = HorizontalBar.Middle; e.AlignToGrid(); }',
    'if-body': 'if (ppem > 9) { HorizontalBar.Middle.AlignToGrid(); }',
    'else-body': 'if (ppem > 9) { } else { '
                 'HorizontalBar.Middle.AlignToGrid(); }',
    'while-body': 'compute { while (ppem > 9) { '
                  'HorizontalBar.Middle.AlignToGrid(); } }',
    'for-body': 'compute { for (var i: int = 0; i < 3; i += 1) { '
                'HorizontalBar.Middle.AlignToGrid(); } }',
    'compute-alias-op': 'val e = VerticalPair.Leftmost.Outer; '
                        'compute { e.AlignToGrid(); }',
    'unsafe': 'unsafe(RawPoints) { raw_pt(0).AlignToGrid(); }',
    'unsafe-nested': 'unsafe { unsafe(RawPoints) { '
                     'VerticalPair.Leftmost.AlignToGrid(); } }',
    'when': 'when (ppem) { in 9..20 => '
            'Contour[0].Extremes.Top.ShiftY(1.px); }',
    'when-alias': 'val e = VerticalPair.Leftmost.Inner; when (ppem) { '
                  'in 9..20 => e.ShiftX(1.px); }',
    'when-align': 'when (ppem) { in 9..20 => '
                  'VerticalPair.Leftmost.AlignToGrid(); }',
    'stab': 'stab { interval = 2.frames; '
            'displacement { default = 0.5.px; } }',
    'stab-exception': 'stab { interval = 2.frames; displacement { '
                      'exceptions = { VerticalPair.Leftmost.Outer '
                      '=> 1.px }; default = 0.5.px; } }',
    'return': 'return HorizontalBar.Middle;',
    'return-alias': 'val e = VerticalPair.Leftmost.Outer; '
                    'compute { return e; }',
    'interp-args': 'Contour[0].Extremes.Top.InterpolateBetween('
                   'VerticalPair.Leftmost.Outer, '
                   'HorizontalBar.Middle.Top);',
    'shift-arg-geo': 'VerticalPair.Leftmost.Inner.ShiftX('
                     'HorizontalBar.Middle);',
    'constrain-arg-geo': 'VerticalPair.Leftmost.Width.ConstrainTo('
                         'HorizontalBar.Middle);',
    'constrain-arg-undef': 'VerticalPair.Leftmost.Width.ConstrainTo('
                           'stem_w);',
    'unknown-chain': 'Foo.Bar.AlignToGrid();',
    'unknown-member': 'Foo.Outer.AlignToGrid();',
    'asm-then-geo': 'unsafe(AllowStackGlitch) { asm { PUSHB[0] 1; '
                    'POP[]; } } VerticalPair.Leftmost.AlignToGrid();',
}
for name, body in CTX.items():
    expect(f'C06-ctx-{name}', glyph(body), ['TH032'])
# argument / control-header contexts, defined and undefined callee:
# context prohibition outranks TH104 (defined) and TH057 (undefined)
for name, body in {
        'arg-defined': 'compute { var x: int = f(HorizontalBar.Middle); }',
        'arg-alias-defined': 'val e = VerticalPair.Leftmost.Outer; '
                             'compute { var x: int = f(e); }',
        'if-cond': 'compute { if (f(HorizontalBar.Middle) > 0) { '
                   'var x: int = 1; } }',
        'while-cond': 'compute { while (f(HorizontalBar.Middle) > 0) { '
                      'var x: int = 1; } }',
        'for-init': 'compute { for (var i: int = f(HorizontalBar.Middle); '
                    'i < 3; i += 1) { var x: int = 1; } }',
        'for-update': 'compute { for (var i: int = 0; i < 3; '
                      'i += f(HorizontalBar.Middle)) { '
                      'var x: int = 1; } }',
}.items():
    expect(f'C06-ctx-{name}', glyph(body, FDEF), ['TH032'])
    expect(f'C06-ctx-{name}-undef-callee', glyph(body), ['TH032'])

# compose offset: geometric -> TH032 both coordinates; dynamic -> TH041
for off in ('HorizontalBar.Middle', 'raw_pt(0)',
            'Contour[0].Extremes.Top', 'Baseline', 'CapHeight',
            'VerticalPair.Leftmost.Width', '-HorizontalBar.Middle'):
    expect(f'C06-compose-offset-x-{off}',
           f'glyph("X") {{ compose("A" @({off}, 0)); }}', ['TH032'])
    expect(f'C06-compose-offset-y-{off}',
           f'glyph("X") {{ compose("A" @(0, {off})); }}', ['TH032'])
expect('C06-compose-offset-ppem',
       'glyph("X") { compose("A" @(ppem, 0)); }', ['TH041'])
expect('C06-compose-offset-call',
       FDEF + 'glyph("X") { compose("A" @(f(1), 0)); }', ['TH041'])
expect('C06-before-compose',
       'glyph("X") { VerticalPair.Leftmost.AlignToGrid(); '
       'compose("A" @(0, 0)); }', ['TH032'])
expect('C06-two-glyphs',
       'glyph("X") { compose("A" @(0, 0)); '
       'VerticalPair.Leftmost.AlignToGrid(); } '
       'glyph("Y") { VerticalPair.Leftmost.Outer.AlignToGrid(); '
       'HorizontalBar.Middle.Bottom.AlignToGrid(); }', ['TH032'])

# ---------- C06 controls: no fire / other contexts / priority ----------
expect('C06-pure-compute-ok',
       glyph('compute { var x: int = 1; }'), [])
expect('C06-comment-no-fire',
       glyph('/* VerticalPair.Leftmost.AlignToGrid(); when stab */ '
             'compute { var x: int = 1; }'), [])
expect('C06-string-no-fire',
       'glyph("VerticalPair") { compose("A" @(0, 0)); '
       'compute { var x: int = 1; } }', [])
expect('C06-simple-glyph-ok',
       'glyph("Y") { VerticalPair.Leftmost.Outer.AlignToGrid(); '
       'HorizontalBar.Middle.Bottom.AlignToGrid(); }', [])
expect('C06-compose-valid-offsets',
       TOK + 'glyph("X") { compose("A" @(Tokens.W, -50.funits), '
             '"B" @(0, 0)); compute { var x: int = 1; } }', [])
expect('C06-prep-geo-th022',
       'prep { VerticalPair.Leftmost.AlignToGrid(); } '
       'glyph("X") { compose("A" @(0, 0)); }', ['TH022'])
expect('C06-prep-expr-geo-th022',
       'prep { var x: int = HorizontalBar.Middle; } '
       'glyph("X") { compose("A" @(0, 0)); }', ['TH022'])
expect('C06-fpgm-body-geo-th022',
       'fpgm { fn g(p: int) -> int { '
       'VerticalPair.Leftmost.AlignToGrid(); return p; } } '
       'glyph("X") { compose("A" @(0, 0)); }', ['TH022'])
expect('C06-fpgm-return-geo-th022',
       'fpgm { fn g(p: int) -> int { return HorizontalBar.Middle; } } '
       'glyph("X") { compose("A" @(0, 0)); }', ['TH022'])
expect('C06-fpgm-param-geo-th022',
       'fpgm { fn g(e: EdgeRef) -> int { return 1; } } '
       'glyph("X") { compose("A" @(0, 0)); }', ['TH022'])
# separate construct: name-phase error keeps priority (7.1)
expect('C06-separate-undef-priority',
       glyph('compute { var x: int = nosuch; } '
             'VerticalPair.Leftmost.AlignToGrid();'), ['TH010'])

# ---------- C03 synthetic: tie / near-tie / none / fallback ----------
AMB_BAR = [[(100, 400, 1), (900, 400, 1), (900, 600, 1), (100, 600, 1)],
           [(100, 800, 1), (900, 800, 1), (900, 1000, 1), (100, 1000, 1)],
           [(100, 0, 1), (900, 0, 1), (900, 1400, 1), (100, 1400, 1)]]
NEAR_BAR = [[(100, 400, 1), (900, 400, 1), (900, 600, 1), (100, 600, 1)],
            [(100, 802, 1), (900, 802, 1), (900, 1002, 1), (100, 1002, 1)],
            [(100, 0, 1), (900, 0, 1), (900, 1400, 1), (100, 1400, 1)]]
O_GLYPH = [[(100, 0, 1), (900, 0, 1), (900, 1400, 1), (100, 1400, 1)],
           [(300, 500, 1), (300, 900, 1), (700, 900, 1), (700, 500, 1)]]
TRI = [[(100, 0, 1), (900, 0, 1), (500, 1400, 1)]]
MID = ('unsafe(IgnoreDof) glyph("A") { HorizontalBar.Middle.Bottom.AlignToGrid(); '
       'Contour[0].Extremes.Left.AlignToGrid(); }')
expect('C03-amb-bar-th067', MID, ['TH067'], {'A': AMB_BAR})
expect('C03-near-bar-resolves', MID, [], {'A': NEAR_BAR})
expect('C03-hole-middle-th067', MID, ['TH067'], {'A': O_GLYPH})
expect('C03-no-candidate-th004', MID, ['TH004'], {'A': TRI})
expect('C03-amb-alias-th067',
       'unsafe(IgnoreDof) glyph("A") { val e = HorizontalBar.Middle.Bottom; '
       'e.AlignToGrid(); Contour[0].Extremes.Left.AlignToGrid(); }',
       ['TH067'], {'A': AMB_BAR})
expect('C03-fallback-contour-ok',
       'unsafe(IgnoreDof) glyph("A") { Contour[0].Extremes.Bottom.AlignToGrid(); '
       'Contour[0].Extremes.Left.AlignToGrid(); }', [], {'A': AMB_BAR})
expect('C03-fallback-raw-ok',
       'unsafe(RawPoints, IgnoreDof) glyph("A") { raw_pt(0).AlignToGrid(); '
       'Contour[0].Extremes.Left.AlignToGrid(); }', [], {'A': AMB_BAR})
expect('C03-contour-oob-th108',
       'unsafe(IgnoreDof) glyph("A") { Contour[9].Extremes.Bottom.AlignToGrid(); '
       'Contour[0].Extremes.Left.AlignToGrid(); }',
       ['TH108'], {'A': AMB_BAR})

# ---------- C03 real-font denominator ----------
from fontTools.ttLib import TTFont  # noqa: E402

FONTS = ['/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
         '/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf',
         '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf',
         '/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf']
SRC = {
    'Leftmost': 'unsafe(IgnoreDof) glyph("A") { VerticalPair.Leftmost.Outer.AlignToGrid(); '
                'Contour[0].Extremes.Bottom.AlignToGrid(); }',
    'Rightmost': 'unsafe(IgnoreDof) glyph("A") { VerticalPair.Rightmost.Outer.AlignToGrid(); '
                 'Contour[0].Extremes.Bottom.AlignToGrid(); }',
    'Middle': MID,
}


def contours_of(font, name):
    g = font['glyf'][name]
    if g.isComposite():
        return 'composite'
    if g.numberOfContours == 0:
        return 'empty'
    coords, end, flags = g.getCoordinates(font['glyf'])
    out, s = [], 0
    for e in end:
        out.append([(coords[i][0], coords[i][1], flags[i] & 1)
                    for i in range(s, e + 1)])
        s = e + 1
    return out


def stage_norm(c, which):
    try:
        r = st.sel_bar(c, 'Middle', (1, 1)) if which == 'Middle' \
            else st.sel_pair(c, which, (1, 1))
        a, b = (r['bottom'], r['top']) if which == 'Middle' \
            else (r['left'], r['right'])
        return ('ok', a['coord'], b['coord'])
    except st.Diag as d:
        return (d.args[0],)


def geo_norm(g, which):
    try:
        r = g.sel_stem(which)
        return ('ok', float(r['lo']['coord']), float(r['hi']['coord']))
    except geo.Undef:
        return ('TH004',)
    except geo.Ambiguous:
        return ('TH067',)


attempts = []  # (font, char, which, contours, compile_class)
for path in FONTS:
    font = TTFont(path)
    cmap = font.getBestCmap()
    cnt = collections.Counter()
    for cp in range(0x21, 0x7F):
        name = cmap.get(cp)
        if not name:
            cnt['unmapped'] += 1
            continue
        c = contours_of(font, name)
        if isinstance(c, str):
            cnt[c] += 1
            continue
        cnt['simple'] += 1
        for which, src in SRC.items():
            r = compile_source(src, {'A': c})
            cls = 'ok' if r.ok and r.codes == [] else \
                r.codes[0] if len(r.codes) == 1 else '+'.join(r.codes)
            cnt[(which, cls)] += 1
            attempts.append((os.path.basename(path), chr(cp), which, c, cls))
    print(f'DENOM {os.path.basename(path)} upem={font["head"].unitsPerEm} '
          f'range=U+0021..U+007E mapped={94 - cnt["unmapped"]} '
          f'simple={cnt["simple"]} composite={cnt["composite"]} '
          f'empty={cnt["empty"]} unmapped={cnt["unmapped"]} '
          f'attempts={cnt["simple"] * 3} ' +
          ' '.join(f'{w}:ok={cnt[(w, "ok")]} '
                   f'TH067={cnt[(w, "TH067")]} TH004={cnt[(w, "TH004")]}'
                   for w in SRC))
total = collections.Counter(a[4] for a in attempts)
print(f'DENOM total attempts={len(attempts)} ok={total["ok"]} '
      f'TH067={total["TH067"]} TH004={total["TH004"]} '
      f'other={len(attempts) - total["ok"] - total["TH067"] - total["TH004"]} '
      f'TH067_rate={total["TH067"]}/{len(attempts)}='
      f'{total["TH067"] / len(attempts):.4f}')
case('C03-denominator-classes',
     set(total) <= {'ok', 'TH067', 'TH004'} and len(attempts) > 0,
     f'classes={dict(total)} attempts={len(attempts)}')

# independent geo agreement: every TH067 + every 6th other attempt
checked = mism = 0
geo_cache = {}
for i, (fname, ch, which, c, cls) in enumerate(attempts):
    if cls != 'TH067' and i % 6 != 0:
        continue
    key = (fname, ch)
    if key not in geo_cache:
        geo_cache[key] = geo.Glyph(c)
    a, b = stage_norm(c, which), geo_norm(geo_cache[key], which)
    checked += 1
    if a != b or a[0] != cls:
        mism += 1
        print(f'MISMATCH {fname} {ch!r} {which} compile={cls} '
              f'stage={a} geo={b}')
print(f'DENOM geo-checked={checked} mismatch={mism} '
      f'disagreement_rate={mism}/{checked}')
case('C03-geo-agreement', mism == 0 and checked > 0,
     f'checked={checked} mismatch={mism}')

print(f'{PASS}/{PASS + FAIL} PASS (reference-model scope; '
      'acceptance headline unchanged)')
for u in UNINTEGRATED:
    print(f'FAIL unintegrated: {u}')
sys.exit(0 if FAIL == 0 else 1)
