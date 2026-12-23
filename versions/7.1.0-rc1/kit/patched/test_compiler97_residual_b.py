#!/usr/bin/env python3
"""compiler97 系統B: 合流へ到達しない腕 (return/break/
continue) を数える DEPTH 正確値証明の引き継ぎ。

対象は compiler96 残FAIL「return/break/continue のみの腕」
である。実測 (是正前): fn 内 (式呼出、呼出時深度2) で
`if { CLEAR } else { return 1; }` の後の別ブロック
`asm { DEPTH[]; SHC[0]; }` は、合流へ到達するのは CLEAR
腕だけなのに TH108 だった (腕証明は直接正確値ブロック・
入れ子合流・入口証明を保つスカラー腕だけで、合流へ到達
しない腕を数えていなかった)。return/CLEAR、else-if 連鎖
の return 腕、入れ子合流の return 腕、直前合流 CLEAR/
return の後の BAL/スカラー、ループ内 CLEAR/break・
CLEAR/continue の後のループ内 DEPTH でも同じだった。
安全側過剰拒否である。安全側でない既存受理は候補実測で
無かった (漏れる腕は TH115、範囲外は既存診断、条件付き
exit・スカラー腕内入れ子均衡・while/for 合流・外側入口
のみは TH108 のまま)。

是正は腕証明への非 fallthrough 腕の追加である: 腕直下
(腕自身の括弧階層・文境界) に return/break/continue 文が
ある腕は合流へ到達しないため、その手前で深度をどう動か
しても (return 式の asm 呼出を含む) 合流の正確値を空虚に
証明する。他の腕と、最終 else 無し文の skip 経路は従来
どおり証明が要る。条件付き exit (入れ子 if/while/for・
裸ブロック・unsafe ラッパ内)、証明の無い兄弟腕、ループ
外への合流引き継ぎ、腕内 asm ブロックが直前ブロックで
その出口が未証明な形 (CLEAR/BAL+return) は従来どおり
区間 [追跡深度, 未証明] で既存診断
TH108/TH025/TH109/TH105/TH115 (新規診断なし) のまま。
範囲外参照 (DEPTH+1 輪郭1、DEPTH+8 点8) も既存診断の
ままである。スカラー腕内入れ子均衡ブロック、while/for
合流への引き継ぎ、外側構造入口のみ、呼出箇所深度集合の
証明・保持部残余の証明・入口 RP/ZP 未知・区間証明でき
ない形は残FAILとして継続する。正常入力の生成バイトは
不変である。失敗は FAIL 明示・非0終了。
"""
from __future__ import annotations

import hashlib
import os
import sys

_BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _BASE)
import fullpath  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
ALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid();')
KEEP_APPEND = {'glyph': True, 'prep': True, 'fn': True,
               'depth': {'glyph': False, 'prep': False,
                         'fn': False}}
G = 'fn g() -> int { return 1; }'
H = ('fn h() -> int { unsafe(AllowStackGlitch) '
     '{ asm { PUSHB[0] 0; POP[]; } } return 1; }')


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def asm(body: str) -> str:
    return f'unsafe(AllowStackGlitch) {{ asm {{ {body} }} }}'


CLEAR = asm('CLEAR[];')
DEPTH_SHC = asm('DEPTH[]; SHC[0];')
BAL = asm('PUSHB[0] 9; POP[];')
LEAK = asm('PUSHB[0] 9;')
SCALAR = 'var a: int = 1;'


def fn(body: str, extra: str = G + ' ' + H) -> str:
    return (f'fpgm {{ {extra} fn f() -> int {{ {body} '
            f'return 0; }} }} glyph("A") {{ compute '
            f'{{ var x: int = 1 + 2 + f(); }} {ALIGN} }}')


def glyph(body: str) -> str:
    return f'glyph("A") {{ {body} {ALIGN} }}'


def expect(name, src, codes, entry=None):
    if entry is not None:
        r = fullpath.Compiler(src, entry_states=entry).compile()
    else:
        r = fullpath.compile_source(src)
    ok = r.codes == codes and bool(r.font_bytes) == (not codes)
    check(name, ok, f"({r.codes})")
    return r


def main() -> int:
    # --- 非 fallthrough 腕で受理される形 (是正前は全て
    #     TH108 の過剰拒否) ---
    expect('fn CLEAR/return; DEPTH 受理',
           fn(f'if (true) {{ {CLEAR} }} '
              'else { return 1; } ' + DEPTH_SHC), [])
    expect('fn return/CLEAR; DEPTH 受理',
           fn(f'if (true) {{ return 1; }} '
              f'else {{ {CLEAR} }} ' + DEPTH_SHC), [])
    expect('fn CLEAR/スカラー+return; DEPTH 受理',
           fn(f'if (true) {{ {CLEAR} }} '
              f'else {{ {SCALAR} return 1; }} '
              + DEPTH_SHC), [])
    expect('fn CLEAR/asm呼出+return; DEPTH 受理',
           fn(f'if (true) {{ {CLEAR} }} '
              'else { var a: int = h(); return 1; } '
              + DEPTH_SHC), [])
    expect('fn CLEAR/return asm呼出式; DEPTH 受理',
           fn(f'if (true) {{ {CLEAR} }} '
              'else { return h(); } ' + DEPTH_SHC), [])
    expect('fn BAL+return/CLEAR; DEPTH 受理',
           fn(f'if (true) {{ {BAL} return 1; }} '
              f'else {{ {CLEAR} }} ' + DEPTH_SHC), [])
    expect('fn 連鎖CLEAR/return/CLEAR; DEPTH 受理',
           fn(f'if (true) {{ {CLEAR} }} '
              'else if (true) { return 1; } '
              f'else {{ {CLEAR} }} ' + DEPTH_SHC), [])
    expect('fn 連鎖return/CLEAR/CLEAR; DEPTH 受理',
           fn('if (true) { return 1; } '
              f'else if (true) {{ {CLEAR} }} '
              f'else {{ {CLEAR} }} ' + DEPTH_SHC), [])
    expect('fn 入れ子合流CLEAR/(CLEAR/return); DEPTH 受理',
           fn(f'if (true) {{ {CLEAR} }} else {{ '
              f'if (true) {{ {CLEAR} }} '
              'else { return 1; } } ' + DEPTH_SHC), [])
    expect('fn 入れ子合流(return/CLEAR)/CLEAR; DEPTHゾーン 受理',
           fn('if (true) { if (true) { return 1; } '
              f'else {{ {CLEAR} }} }} '
              f'else {{ {CLEAR} }} '
              + asm('DEPTH[]; SZP1[];')), [])
    expect('fn 直前合流CLEAR/return後BAL/スカラー; 受理',
           fn(f'if (true) {{ {CLEAR} }} '
              'else { return 1; } '
              f'if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} }} ' + DEPTH_SHC), [])
    expect('fn 直前合流CLEAR/return後no-else BAL; 受理',
           fn(f'if (true) {{ {CLEAR} }} '
              'else { return 1; } '
              f'if (true) {{ {BAL} }} ' + DEPTH_SHC), [])
    expect('fn ループ内CLEAR/break; DEPTH 受理',
           fn(f'var i: int = 0; while (i < 2) {{ '
              f'if (true) {{ {CLEAR} }} else {{ break; }} '
              f'{DEPTH_SHC} i = i + 1; }}'), [])
    expect('fn ループ内CLEAR/continue; DEPTH 受理',
           fn(f'var i: int = 0; while (i < 2) {{ '
              f'if (true) {{ {CLEAR} }} '
              'else { continue; } '
              f'{DEPTH_SHC} i = i + 1; }}'), [])
    expect('fn for内CLEAR/break; DEPTH 受理',
           fn(f'for (var i: int = 0; i < 2; i = i + 1) {{ '
              f'if (true) {{ {CLEAR} }} else {{ break; }} '
              f'{DEPTH_SHC} }}'), [])
    expect('fn ループ内CLEAR/スカラー+break; DEPTH 受理',
           fn(f'var i: int = 0; while (i < 2) {{ '
              f'if (true) {{ {CLEAR} }} '
              f'else {{ {SCALAR} break; }} '
              f'{DEPTH_SHC} i = i + 1; }}'), [])
    expect('fn ループ内CLEAR/break後BAL/スカラー; 受理',
           fn(f'var i: int = 0; while (i < 2) {{ '
              f'if (true) {{ {CLEAR} }} else {{ break; }} '
              f'if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} }} '
              f'{DEPTH_SHC} i = i + 1; }}'), [])
    expect('glyph ループ内CLEAR/break; DEPTH 受理',
           glyph(f'var i: int = 0; while (i < 2) {{ '
              f'if (true) {{ {CLEAR} }} else {{ break; }} '
              f'{DEPTH_SHC} i = i + 1; }}'), [])
    expect('prep ループ内CLEAR/continue; DEPTHゾーン 受理',
           f'prep {{ var i: int = 0; while (i < 2) {{ '
           f'if (true) {{ {CLEAR} }} '
           'else { continue; } '
           f'{asm("DEPTH[]; SZP1[];")} i = i + 1; }} }} '
           f'glyph("A") {{ {ALIGN} }}', [])
    expect('fn ループ内CLEAR/return; DEPTH 受理',
           fn(f'var i: int = 0; while (i < 2) {{ '
              f'if (true) {{ {CLEAR} }} '
              'else { return 1; } '
              f'{DEPTH_SHC} i = i + 1; }}'), [])
    expect('fn CLEAR/入れ子if後return; DEPTH 受理',
           fn(f'if (true) {{ {CLEAR} }} else {{ '
              f'if (true) {{ {SCALAR} }} return 1; }} '
              + DEPTH_SHC), [])
    expect('fn CLEAR/while後return; DEPTH 受理',
           fn(f'if (true) {{ {CLEAR} }} else {{ '
              'var i: int = 0; while (i < 2) '
              '{ i = i + 1; } return 1; } '
              + DEPTH_SHC), [])
    expect('fn ヘッダasm呼出CLEAR/return; DEPTH 受理',
           fn(f'if (h() == 1) {{ {CLEAR} }} '
              'else { return 1; } ' + DEPTH_SHC), [])
    expect('fn ヘッダasm呼出return/CLEAR; DEPTH 受理',
           fn('if (h() == 1) { return 1; } '
              f'else {{ {CLEAR} }} ' + DEPTH_SHC), [])
    expect('fn CLEAR/return; DEPTH点0 受理',
           fn(f'if (true) {{ {CLEAR} }} '
              'else { return 1; } '
              + asm('DEPTH[]; MDAP[0];')), [])
    expect('fn CLEAR/return; DEPTHゾーン0 受理',
           fn(f'if (true) {{ {CLEAR} }} '
              'else { return 1; } '
              + asm('DEPTH[]; SZP1[];')), [])
    expect('fn CLEAR/return; DEPTH CVT0 受理',
           fn(f'if (true) {{ {CLEAR} }} '
              'else { return 1; } '
              + asm('DEPTH[]; RCVT[]; POP[];')), [])
    expect('fn ループ内break/CLEAR; DEPTHゾーン 受理',
           fn(f'var i: int = 0; while (i < 2) {{ '
              f'if (true) {{ break; }} '
              f'else {{ {CLEAR} }} '
              + asm('DEPTH[]; SZP1[];')
              + ' i = i + 1; }'), [])
    expect('fn 両腕return(CLEAR一方); DEPTHゾーン 受理',
           fn(f'if (true) {{ {CLEAR} return 1; }} '
              'else { return 2; } '
              + asm('DEPTH[]; SZP1[];')), [])

    # --- 証明を切る形 (従来どおり既存診断) ---
    expect('fn スカラー/return; TH108',
           fn(f'if (true) {{ {SCALAR} }} '
              'else { return 1; } ' + DEPTH_SHC),
           ['TH108'])
    expect('fn BAL/return入口証明なし; TH108',
           fn(f'if (true) {{ {BAL} }} '
              'else { return 1; } ' + DEPTH_SHC),
           ['TH108'])
    expect('fn CLEAR/BAL+return直前出口未証明; TH108 (残FAIL)',
           fn(f'if (true) {{ {CLEAR} }} '
              f'else {{ {BAL} return 1; }} '
              + DEPTH_SHC), ['TH108'])
    expect('fn 連鎖CLEAR/return最終else無しskip; TH108',
           fn(f'if (true) {{ {CLEAR} }} '
              'else if (true) { return 1; } '
              + DEPTH_SHC), ['TH108'])
    expect('fn 連鎖return/CLEAR最終else無しskip; TH108',
           fn('if (true) { return 1; } '
              f'else if (true) {{ {CLEAR} }} '
              + DEPTH_SHC), ['TH108'])
    expect('fn 連鎖スカラー/return/CLEAR; TH108',
           fn(f'if (true) {{ {SCALAR} }} '
              'else if (true) { return 1; } '
              f'else {{ {CLEAR} }} ' + DEPTH_SHC),
           ['TH108'])
    expect('fn CLEAR/条件付きreturnのみ; TH108',
           fn(f'if (true) {{ {CLEAR} }} else {{ '
              'if (true) { return 1; } } '
              + DEPTH_SHC), ['TH108'])
    expect('fn CLEAR/条件付きreturn/スカラー; TH108',
           fn(f'if (true) {{ {CLEAR} }} else {{ '
              'if (true) { return 1; } '
              f'else {{ {SCALAR} }} }} ' + DEPTH_SHC),
           ['TH108'])
    expect('fn CLEAR/入れ子while break; TH108',
           fn(f'if (true) {{ {CLEAR} }} else {{ '
              'var i: int = 0; while (i < 2) '
              '{ break; } } ' + DEPTH_SHC), ['TH108'])
    expect('fn CLEAR/裸ブロックreturn; TH108 (残FAIL)',
           fn(f'if (true) {{ {CLEAR} }} '
              'else { { return 1; } } ' + DEPTH_SHC),
           ['TH108'])
    expect('fn CLEAR/unsafe内return; TH108 (残FAIL)',
           fn(f'if (true) {{ {CLEAR} }} else {{ '
              'unsafe(AllowStackGlitch) '
              '{ return 1; } } ' + DEPTH_SHC), ['TH108'])
    expect('fn ループ内CLEAR/break・DEPTHはループ後; TH108',
           fn(f'var i: int = 0; while (i < 2) {{ '
              f'if (true) {{ {CLEAR} }} else {{ break; }} '
              'i = i + 1; } ' + DEPTH_SHC), ['TH108'])
    expect('fn ループ内CLEAR/入れ子while break; TH108',
           fn(f'var i: int = 0; while (i < 2) {{ '
              f'if (true) {{ {CLEAR} }} else {{ '
              'var j: int = 0; while (j < 2) '
              f'{{ break; }} }} {DEPTH_SHC} '
              'i = i + 1; }'), ['TH108'])
    expect('fn 直前合流スカラー/return後BAL/スカラー; TH108',
           fn(f'if (true) {{ {SCALAR} }} '
              'else { return 1; } '
              f'if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} }} ' + DEPTH_SHC),
           ['TH108'])
    expect('fn 直前合流CLEAR/return gap asm呼出; TH108',
           fn(f'if (true) {{ {CLEAR} }} '
              'else { return 1; } var y: int = h(); '
              f'if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} }} ' + DEPTH_SHC),
           ['TH108'])
    expect('fn CLEAR/return後DEPTH+1輪郭1; TH108',
           fn(f'if (true) {{ {CLEAR} }} '
              'else { return 1; } '
              + asm('DEPTH[]; PUSHB[0] 1; ADD[]; SHC[0];')),
           ['TH108'])
    expect('fn CLEAR/return後DEPTH+8点8; TH025',
           fn(f'if (true) {{ {CLEAR} }} '
              'else { return 1; } '
              + asm('DEPTH[]; PUSHB[0] 8; ADD[]; MDAP[0];')),
           ['TH025'])
    expect('fn CLEAR/漏れ+return; TH115',
           fn(f'if (true) {{ {CLEAR} }} '
              f'else {{ {LEAK} return 1; }} '
              + DEPTH_SHC), ['TH115'])
    expect('fn return後漏れ/CLEAR; TH115',
           fn(f'if (true) {{ return 1; {LEAK} }} '
              f'else {{ {CLEAR} }} ' + DEPTH_SHC),
           ['TH115'])
    expect('fn CLEAR/return未定義呼出; TH057',
           fn(f'if (true) {{ {CLEAR} }} '
              'else { return nosuch(); } '
              + DEPTH_SHC), ['TH057'])
    expect('fn CLEAR/returnシャドウ呼出; TH011',
           fn(f'var g: int = 1; if (true) {{ {CLEAR} }} '
              'else { return g(); } ' + DEPTH_SHC),
           ['TH011'])
    expect('fn CLEAR/breakループ外; TH013',
           fn(f'if (true) {{ {CLEAR} }} '
              'else { break; } ' + DEPTH_SHC), ['TH013'])
    expect('glyph CLEAR/return; TH015',
           glyph(f'if (true) {{ {CLEAR} }} '
              'else { return; } ' + DEPTH_SHC), ['TH015'])
    expect('fn ループ内break/CLEAR; SHCはTH109 (入口状態残FAIL)',
           fn(f'var i: int = 0; while (i < 2) {{ '
              f'if (true) {{ break; }} '
              f'else {{ {CLEAR} }} '
              f'{DEPTH_SHC} i = i + 1; }}'), ['TH109'])
    expect('fn 合流前CLEAR スカラー腕入れ子no-else BAL; TH108 (残FAIL)',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} if (true) {{ {BAL} }} }} '
              + DEPTH_SHC), ['TH108'])
    expect('fn 合流前CLEAR BALループ後DEPTH; TH108 (残FAIL)',
           fn(f'{CLEAR} var i: int = 0; '
              f'while (i < 2) {{ {BAL} i = i + 1; }} '
              + DEPTH_SHC), ['TH108'])
    expect('fn 合流前CLEAR 外側腕内入れ子BAL/スカラーDEPTH; TH108 (残FAIL)',
           fn(f'{CLEAR} if (true) {{ if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} }} {DEPTH_SHC} }} '
              'else { var b: int = 2; }'), ['TH108'])

    # --- Modify keep-append 相当 (入口深度未証明) ---
    expect('keep-append fn CLEAR/return; DEPTH 受理',
           fn(f'if (true) {{ {CLEAR} }} '
              'else { return 1; } ' + DEPTH_SHC),
           [], KEEP_APPEND)
    expect('keep-append glyph ループ内CLEAR/break; DEPTH 受理',
           glyph(f'var i: int = 0; while (i < 2) {{ '
              f'if (true) {{ {CLEAR} }} else {{ break; }} '
              f'{DEPTH_SHC} i = i + 1; }}'),
           [], KEEP_APPEND)
    expect('keep-append glyph ループ内スカラー/break; TH108',
           glyph(f'var i: int = 0; while (i < 2) {{ '
              f'if (true) {{ {SCALAR} }} else {{ break; }} '
              f'{DEPTH_SHC} i = i + 1; }}'),
           ['TH108'], KEEP_APPEND)

    # --- 正常入力バイト不変 (是正前実測ハッシュ) ---
    for name, src, prefix in [
            ('Alignのみ', glyph(''), '9d2643200f39f2b7'),
            ('fn CLEAR/return DEPTHなし (通常入力)',
             fn(f'if (true) {{ {CLEAR} }} '
                'else { return 1; }', extra=G),
             '0acc81d3ed7bd2b5'),
            ('fn 両枝CLEAR; DEPTH (compiler92受理)',
             fn(f'if (true) {{ {CLEAR} }} '
                f'else {{ {CLEAR} }} ' + DEPTH_SHC,
                extra=G),
             'b49cfa67631a7153'),
            ('fn ループ内CLEAR/break DEPTHなし (通常入力)',
             fn(f'var i: int = 0; while (i < 2) {{ '
                f'if (true) {{ {CLEAR} }} '
                'else { break; } i = i + 1; }', extra=G),
             'a72903b235e8dbce'),
            # 非 fallthrough 腕で受理される形 (是正後実測で固定)。
            ('fn CLEAR/return; DEPTH',
             fn(f'if (true) {{ {CLEAR} }} '
                'else { return 1; } ' + DEPTH_SHC,
                extra=G),
             '57935b559bfd55a5'),
            ('fn ループ内CLEAR/break; DEPTH',
             fn(f'var i: int = 0; while (i < 2) {{ '
                f'if (true) {{ {CLEAR} }} '
                f'else {{ break; }} {DEPTH_SHC} '
                'i = i + 1; }', extra=G),
             '4912ae76caf6facf'),
            ('fn 連鎖CLEAR/return/CLEAR; DEPTH',
             fn(f'if (true) {{ {CLEAR} }} '
                'else if (true) { return 1; } '
                f'else {{ {CLEAR} }} ' + DEPTH_SHC,
                extra=G),
             'bc8fef1ae1f6414e'),
    ]:
        r = fullpath.compile_source(src)
        got = hashlib.sha256(r.font_bytes or b'').hexdigest()
        check(f'font_bytes: {name}不変',
              r.codes == [] and got.startswith(prefix),
              f"({r.codes}, {got[:12]}…)")

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
