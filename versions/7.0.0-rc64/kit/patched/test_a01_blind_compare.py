#!/usr/bin/env python3
"""A01: blind spec-only implementation vs fullpath single entry.

Blind impl (a01_blind_impl.py) was written from the spec draft only,
without reading kit code.  Compare acceptance + first fatal diagnostic
on a corpus covering lexical boundaries, zero polymorphism, unit
comparison, recursion, call depth, tape/Storage limits, composite
TH032.  Cases where blind returns undetermined (accepted=None) are
counted separately, not as agreement.
"""
import os, sys
_BASE = os.environ.get('TS_VT_DIR', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _BASE); os.chdir(_BASE)
from fullpath import compile_source
import a01_blind_impl as blind

RECT = [[(100,0,True),(500,0,True),(500,1400,True),(100,1400,True)]]

def chain(n, entry=True):
    s = 'fpgm { ' + ' '.join(
        f'fn f{i}() -> int {{ return f{i+1}(); }}' for i in range(n))
    s += f' fn f{n}() -> int {{ return 1; }} }} '
    s += 'prep { var x: int = f0(); }' if entry else ''
    return s

CASES = [
    # lexical
    ('bom-ok', b'\xef\xbb\xbfprep { var x: int = 1; }', None),
    ('bom-double', b'\xef\xbb\xbf\xef\xbb\xbfprep {}', None),
    ('bad-utf8', b'prep { var x: int = 1; } // \xff\n', None),
    ('lone-cr', b'prep {\r var x: int = 1; }', None),
    ('crlf-ok', b'prep {\r\n var x: int = 1;\r\n}', None),
    ('unterminated-comment', 'prep {} /* abc', None),
    ('nested-comment', 'prep {} /* /* */ */', None),
    ('bad-num-0X', 'prep { var x: int = 0X10; }', None),
    ('bad-num-exp', 'prep { var x: int = 1e3; }', None),
    ('bad-num-sep', 'prep { var x: int = 1_000; }', None),
    ('bad-num-ident', 'prep { var x: int = 123abc; }', None),
    ('frac-no-unit', 'prep { var x: int = 10.5; }', None),
    ('unterminated-string', 'glyph("A) {}', None),
    # zero polymorphism / unary minus
    ('zero-cmp', 'prep { var p: px = 1.px; var b: bool = p == 0; }', None),
    ('zero-paren', 'prep { var p: px = 1.px; var b: bool = p == -(0); }', None),
    ('zero-double-neg', 'prep { var p: px = 1.px; var b: bool = p == --0; }', None),
    ('zero-nonzero', 'prep { var p: px = 1.px; var b: bool = p == 1; }', None),
    ('zero-assign', 'prep { var p: px = 0; }', None),
    ('int-min', 'prep { var x: int = -2147483648; }', None),
    ('int-over', 'prep { var x: int = 2147483648; }', None),
    ('int-min-paren', 'prep { var x: int = -(2147483648); }', None),
    # unit comparison
    ('unit-vs-unit', 'prep { var p: px = 1.px; var f: funits = 1.funits; var b: bool = p == f; }', None),
    ('bool-order', 'prep { var b: bool = true < false; }', None),
    ('bool-vs-int', 'prep { var b: bool = true == 1; }', None),
    # recursion
    ('rec-direct', 'fpgm { fn f() -> int { return f(); } }', None),
    ('rec-indirect', 'fpgm { fn f() -> int { return g(); } fn g() -> int { return f(); } }', None),
    ('rec-dead', 'fpgm { fn f() -> int { return f(); } } glyph("A") { VerticalPair.Leftmost.AlignToGrid(); HorizontalBar.Middle.AlignToGrid(); }', {'A': RECT}),
    ('rec-none', chain(5), None),
    # depth
    ('depth-32', chain(31), None),
    ('depth-33', chain(32), None),
    ('depth-dead-40', chain(40, entry=False), None),
    # tape / storage
    ('tape-max-ok', 'prep { tape<int, 65534> t; }', None),
    ('tape-over', 'prep { tape<int, 65535> t; }', None),
    ('tape-zero', 'prep { tape<int, 0> t; }', None),
    ('storage-boundary-ok', 'prep { tape<int, 40000> a; tape<int, 25534> b; }', None),
    ('storage-boundary-over', 'prep { tape<int, 40000> a; tape<int, 25535> b; }', None),
    # composite TH032
    ('composite-geo', 'glyph("A") { compose("B" @(0.funits, 0.funits)); VerticalPair.Leftmost.AlignToGrid(); }', None),
    ('composite-pure', 'glyph("A") { compose("B" @(0.funits, 0.funits)); compute { var x: int = 1; } }', None),
]

def main():
    agree = disagree = undet = 0
    rows = []
    for name, src, outlines in CASES:
        b = blind.check(src if isinstance(src, bytes) else src.encode())
        if isinstance(src, bytes):
            try:
                src = src.decode('utf-8')
            except UnicodeDecodeError:
                # fullpath entry takes str; invalid UTF-8 cannot be
                # expressed.  Blind-only case, not agreement.
                undet += 1
                rows.append((name, 'BLIND-ONLY', b.code, None))
                continue
        r = compile_source(src, outlines)
        fcode = r.codes[0] if r.codes else None
        if b.accepted is None:
            undet += 1
            rows.append((name, 'UNDET', b.code, fcode))
            continue
        bcode = None if b.accepted else b.code
        # fullpath may emit warnings only; codes list is fatal-first
        fok = r.ok
        if bool(b.accepted) == bool(fok) and (b.accepted or bcode == fcode):
            agree += 1
            rows.append((name, 'AGREE', bcode, fcode))
        else:
            disagree += 1
            rows.append((name, 'DISAGREE', bcode, fcode))
    for row in rows:
        print(row)
    print(f'agree={agree} disagree={disagree} undetermined={undet} total={len(CASES)}')
    return 1 if disagree else 0

if __name__ == '__main__':
    sys.exit(main())
