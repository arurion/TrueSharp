#!/usr/bin/env python3
"""K06 round10: MayLeakAsm operand-protection lowering.

Spec 5.5.1/5.5.2 require operand-safe columns when a
MayLeakAsm expression (a call to a function with d_leak>0 or
HasAsmReset, transitively) is evaluated next to a pre-stacked
operand: scalar assign/init (RHS first, slot, SWAP, WS),
binary A op B (spill A to s_lhs), tape write/compound
(s_addr/s_old spills), while/for condition (cond first,
offset, SWAP, JROF).  Round9 modelled these columns only in
peak accounting; generation did not lower them, so an
accepted CLEAR[]-containing callee destroyed the pre-stacked
operand at run time.  Round10 generates the columns, counts
the spills in the planned scratch pool, and models the same
columns in the token-scan peak.

The accepted MayLeakAsm case is HasAsmReset (CLEAR[]): a
leaking asm function itself stays TH115 (5.1 E09) and is not
made acceptable by protection.  Balanced asm is not
MayLeakAsm and must not gain protection columns.

FreeType execution (both builds) is the run-time evidence:
base left edge x=64 (26.6 units, ppem16), ShiftX by 1/2/3px
gives x=128/192/256.

失敗は FAIL 明示・非0終了。GA/完了宣言はしない。
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import tsc
from fullpath import compile_source
from stage2_cases import RECT, run_outline

RESULTS = []
ALIGN = ('VerticalPair.Leftmost.Outer.AlignToGrid(); '
         'HorizontalBar.Middle.Bottom.AlignToGrid();')
FN = ('fpgm { '
      'fn cf(a: int) -> px { unsafe(AllowStackGlitch) '
      '{ asm { CLEAR[]; } } return 2.px; } '
      'fn wrap(a: int) -> px { return cf(a); } '
      'fn bal(a: int) -> px { unsafe(AllowStackGlitch) '
      '{ asm { PUSHB[0] 1; POP[]; } } return 2.px; } '
      'fn pure(a: int) -> px { return 2.px; } } ')


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def build(body, fn=FN):
    return compile_source(f'{fn}glyph("A") {{ {ALIGN} {body} }}',
                          {'A': RECT})


def shift_x(r):
    out = run_outline(RECT, r.bytecode['A'], ppem=16,
                      prep=r.prep_bytecode, fpgm=r.fpgm_bytecode)
    return {k: v[0][0] for k, v in out.items()}


def test_raw_classification():
    check("均衡 PUSH/POP は MayLeak でない",
          not tsc.raw_may_leak(bytes([0xB0, 1, 0x21])))
    check("CLEAR は MayLeak",
          tsc.raw_may_leak(bytes([0x22])))
    check("リーク PUSH は MayLeak",
          tsc.raw_may_leak(bytes([0xB0, 1])))
    check("push 値 0x22 は CLEAR と誤認しない",
          not tsc.raw_may_leak(bytes([0xB0, 0x22, 0x21])))
    check("条件付き CLEAR (両分岐) は MayLeak",
          tsc.raw_may_leak(bytes([0xB0, 1, 0x58, 0x22, 0x1B,
                                  0x22, 0x59])))
    check("分岐深さ一致の均衡 asm は MayLeak でない",
          not tsc.raw_may_leak(bytes([0xB0, 1, 0x58, 0xB0, 1,
                                      0x21, 0x1B, 0xB0, 2,
                                      0x21, 0x59])))
    check("分岐深さ不一致は MayLeak (保守的)",
          tsc.raw_may_leak(bytes([0xB0, 1, 0x58, 0xB0, 1,
                                  0x1B, 0x59, 0x21])))
    check("動的 pop (SHPIX) は MayLeak (保守的)",
          tsc.raw_may_leak(bytes([0xB0, 1, 0xB0, 0, 0x38])))
    check("切断 push は MayLeak",
          tsc.raw_may_leak(bytes([0x40, 3, 1])))
    fns = {'cf': {'body': [('raw', bytes([0x22]))]},
           'wrap': {'body': [('return', ('call', 'cf',
                                         [('lit', 1)]))]},
           'bal': {'body': [('raw', bytes([0xB0, 1, 0x21]))]}}
    check("MayLeak は推移閉包 (wrap 含む、bal 除く)",
          tsc.may_leak_fns(fns) == frozenset({'cf', 'wrap'}))


def test_scratch_demand():
    may = frozenset({'cf'})
    cf = ('call', 'cf', [('lit', 1)])
    check("二項 B=MayLeak の需要1",
          tsc.scratch_demand(('bin', '+', ('lit', 1), cf),
                             may) == 1)
    check("二項 B=純粋の需要0",
          tsc.scratch_demand(('bin', '+', ('lit', 1),
                              ('lit', 2)), may) == 0)
    check("入れ子二項の需要2",
          tsc.scratch_demand(
              ('bin', '+', ('lit', 1),
               ('bin', '+', ('lit', 2), cf)), may) == 2)
    check("tape 複合 RHS=MayLeak の需要2",
          tsc.scratch_demand(
              ('tcompound', 'arr', ('lit', 1), '+', cf),
              may) == 2)
    check("tape 複合 idx のみ MayLeak の需要1",
          tsc.scratch_demand(
              ('tcompound', 'arr', cf, '+', ('lit', 1)),
              may) == 1)
    check("tape 書込 RHS=MayLeak の需要1",
          tsc.scratch_demand(
              ('twrite', 'arr', ('lit', 1), cf), may) == 1)


def test_ft_operands():
    # (name, body, expected left-edge x in 26.6 units)
    cases = [
        ('assign',
         'compute { var y: px = cf(1); '
         'VerticalPair.Leftmost.Outer.ShiftX(y); }', 192),
        ('binary-B',
         'compute { var y: px = 1.px + cf(1); '
         'VerticalPair.Leftmost.Outer.ShiftX(y); }', 256),
        ('binary-B-wrap(推移)',
         'compute { var y: px = 1.px + wrap(1); '
         'VerticalPair.Leftmost.Outer.ShiftX(y); }', 256),
        ('compound',
         'compute { var y: px = 1.px; y += cf(1); '
         'VerticalPair.Leftmost.Outer.ShiftX(y); }', 256),
        ('tape-write',
         'compute { tape<px, 4> arr; arr[1] = cf(1); '
         'VerticalPair.Leftmost.Outer.ShiftX(arr[1]); }', 192),
        ('tape-compound',
         'compute { tape<px, 4> arr; arr[1] = 1.px; '
         'arr[1] += cf(1); '
         'VerticalPair.Leftmost.Outer.ShiftX(arr[1]); }', 256),
        ('while-cond-true',
         'compute { var y: px = 1.px; '
         'while (cf(1) > 1.px) { y = 3.px; break; } '
         'VerticalPair.Leftmost.Outer.ShiftX(y); }', 256),
        ('while-cond-false',
         'compute { var y: px = 1.px; '
         'while (cf(1) > 3.px) { y = 3.px; break; } '
         'VerticalPair.Leftmost.Outer.ShiftX(y); }', 128),
        ('for-cond',
         'compute { var y: px = 1.px; '
         'for (var i: int = 0; cf(1) > 1.px; i += 1) '
         '{ y = 3.px; break; } '
         'VerticalPair.Leftmost.Outer.ShiftX(y); }', 256),
        ('nested-binary',
         'compute { var y: px = 1.px + (2.px + cf(1)); '
         'VerticalPair.Leftmost.Outer.ShiftX(y); }', 384),
    ]
    for name, body, want in cases:
        r = build(body)
        xs = shift_x(r)
        check(f'FT {name} x={want} 両ビルド',
              r.codes == [] and xs == {'ftrun': want,
                                        'ftrun2121': want}
              and r.resource['storage_match']
              and not r.resource['unplanned_slots'],
              f'(codes={r.codes} xs={xs} '
              f"peak={r.resource['peak']} "
              f"storage={r.resource['storage']})")


def test_balanced_no_protection():
    bal = build('compute { var y: px = 1.px + bal(1); '
                'VerticalPair.Leftmost.Outer.ShiftX(y); }')
    pure = build('compute { var y: px = 1.px + pure(1); '
                 'VerticalPair.Leftmost.Outer.ShiftX(y); }')
    check('均衡 asm は保護列なし (glyph バイト列が純粋関数と同一)',
          bal.codes == [] and pure.codes == []
          and bal.bytecode['A'] == pure.bytecode['A']
          and bal.resource['storage']
          == pure.resource['storage'],
          f"(storage bal={bal.resource['storage']} "
          f"pure={pure.resource['storage']})")


def test_peak_accounting():
    # >> helper peak 64 as A, MayLeak B: protected binary peak
    # is max(64, 2) = 64, not 64+1 (B under A) nor 66 (assign
    # slot under RHS).
    r = build('compute { var x: int = 1000000; '
              'var y: px = cast<px>(x >> 3) + cf(1); '
              'VerticalPair.Leftmost.Outer.ShiftX(y); }')
    check('二項保護 peak=64 (A の上に B を積まない)',
          r.codes == [] and r.resource['peak'] == 64,
          f"(peak={r.resource['peak']})")
    # Residual 254 under a protected assign: 254+2=256 fits;
    # slot-first would be 257.  The glyph asm itself is TH115.
    def leak(n):
        parts = []
        while n >= 8:
            parts.append('PUSHB[7] 1,2,3,4,5,6,7,8;')
            n -= 8
        if n:
            parts.append(f'PUSHB[{n - 1}] '
                         + ','.join(['1'] * n) + ';')
        return ('unsafe(AllowStackGlitch) { asm { '
                + ' '.join(parts) + ' } } ')
    for n, want in ((254, 256), (255, 257)):
        r = build(leak(n) + 'compute { var y: px = cf(1); }')
        check(f'残余{n}+保護代入 peak={want}',
              r.codes == ['TH115']
              and r.resource['peak'] == want,
              f"(codes={r.codes} peak={r.resource['peak']})")
    # Nested spills take two planned scratch slots.
    single = build('compute { var y: px = 1.px + cf(1); '
                   'VerticalPair.Leftmost.Outer.ShiftX(y); }')
    nested = build('compute { var y: px = 1.px + '
                   '(2.px + cf(1)); '
                   'VerticalPair.Leftmost.Outer.ShiftX(y); }')
    check('入れ子 spill は計画 scratch 2枠',
          nested.resource['glyph_ephemeral']
          == single.resource['glyph_ephemeral'] + 1
          and nested.resource['storage_match'],
          f"(eph single={single.resource['glyph_ephemeral']} "
          f"nested={nested.resource['glyph_ephemeral']})")


def main():
    test_raw_classification()
    test_scratch_demand()
    test_ft_operands()
    test_balanced_no_protection()
    test_peak_accounting()
    passed = sum(1 for _n, ok in RESULTS if ok)
    print(f'{passed}/{len(RESULTS)} PASS (K06 round10)')
    return 0 if passed == len(RESULTS) else 1


if __name__ == '__main__':
    sys.exit(main())
