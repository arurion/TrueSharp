#!/usr/bin/env python3
"""compiler98 系統B: 均衡ブロックの入口証明と exit 腕内の
直前ブロックを数える DEPTH 正確値証明の引き継ぎ。

対象は compiler97 残FAIL「スカラー腕内入れ子均衡
ブロックの入口証明」と「CLEAR/BAL+return」である。
実測 (是正前): fn 内 (式呼出、呼出時深度2) で
合流前 CLEAR + `if { BAL } else { BAL }` の後の別
ブロック `asm { DEPTH[]; SHC[0]; }` は TH108 だった
(else 腕の均衡ブロックは入口が証明されているのに、
兄弟腕のブロックがソース順で割り込むため出口正確値が
記録されず、腕証明が均衡効果を知らなかった。スカラー
腕内入れ子 no-else BAL、入れ子 BAL/BAL、スカラー後
直接 BAL も同じ)。また `if { CLEAR } else { BAL;
return 1; }` 後の DEPTH も TH108 だった (compiler97 は
exit 腕を数えるが、直前ブロックがその腕内の均衡
ブロックで出口未証明のため合流証明自体が走らな
かった)。いずれも全経路で物理深度が追跡残余に戻る
安全側過剰拒否である。安全側でない既存受理は候補
実測で無かった (漏れる腕は TH115、範囲外は既存診断、
入口証明なし BAL/BAL・スカラー/BAL+return、条件付き
exit、while/for 合流、外側入口のみは TH108 のまま)。

是正は履歴への均衡効果 (既知・下溢れなし・net 0) の
記録と、その利用である: 入口が証明された腕 (ヘッダ
中立、compiler95) の最後の直接ブロックが均衡で、
腕内に先行 asm が無く前置・後置が中立なら腕は正確値を
証明し、均衡ブロックは証明済み外側入口を保って入れ子
文の入口証明にもなる。合流証明は、直前ブロックが文の
内側にあればその出口証明を要求しない (全腕が合流を
証明することが条件のままで、直前ブロックの効果は
証明する腕を通してしか合流へ届かない。漏れる
ブロックは TH115 のまま)。同一経路の直接引き継ぎは
従来どおり直前ブロックの出口証明を要求する。入口
証明なし、asm 呼出ヘッダ/前置/後置/gap、腕内均衡
2ブロック、while/for 合流への引き継ぎ、外側構造入口
のみ、条件付き exit のみで fallthrough しない形は
従来どおり区間 [追跡深度, 未証明] で既存診断
TH108/TH025/TH109/TH105/TH115 (新規診断なし) のまま。
範囲外参照 (DEPTH+1 輪郭1、DEPTH+8 点8、DEPTH+2
ゾーン2) も既存診断のままである。呼出箇所深度集合の
証明・保持部残余の証明・入口 RP/ZP 未知・区間証明
できない形は残FAILとして継続する。正常入力の生成
バイトは不変である。失敗は FAIL 明示・非0終了。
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
    # --- exit 腕内の直前ブロックで受理される形 (是正前は
    #     全て TH108 の過剰拒否) ---
    expect('fn CLEAR/BAL+return; DEPTH 受理',
           fn(f'if (true) {{ {CLEAR} }} '
              f'else {{ {BAL} return 1; }} '
              + DEPTH_SHC), [])
    expect('fn CLEAR/スカラー+BAL+return; DEPTH 受理',
           fn(f'if (true) {{ {CLEAR} }} '
              f'else {{ {SCALAR} {BAL} return 1; }} '
              + DEPTH_SHC), [])
    expect('fn CLEAR/BAL+スカラー+return; DEPTH 受理',
           fn(f'if (true) {{ {CLEAR} }} '
              f'else {{ {BAL} {SCALAR} return 1; }} '
              + DEPTH_SHC), [])
    expect('fn CLEAR/BAL+asm呼出+return; DEPTH 受理',
           fn(f'if (true) {{ {CLEAR} }} '
              f'else {{ {BAL} var y: int = h(); '
              'return 1; } ' + DEPTH_SHC), [])
    expect('fn ヘッダasm呼出CLEAR/BAL+return; DEPTH 受理',
           fn(f'if (h() == 1) {{ {CLEAR} }} '
              f'else {{ {BAL} return 1; }} '
              + DEPTH_SHC), [])
    expect('fn 連鎖CLEAR/CLEAR/BAL+return; DEPTH 受理',
           fn(f'if (true) {{ {CLEAR} }} '
              f'else if (true) {{ {CLEAR} }} '
              f'else {{ {BAL} return 1; }} '
              + DEPTH_SHC), [])
    expect('fn 入れ子CLEAR/(CLEAR/BAL+return); DEPTH 受理',
           fn(f'if (true) {{ {CLEAR} }} else {{ '
              f'if (true) {{ {CLEAR} }} '
              f'else {{ {BAL} return 1; }} }} '
              + DEPTH_SHC), [])
    expect('fn ループ内CLEAR/BAL+break; DEPTH 受理',
           fn(f'var i: int = 0; while (i < 2) {{ '
              f'if (true) {{ {CLEAR} }} '
              f'else {{ {BAL} break; }} '
              f'{DEPTH_SHC} i = i + 1; }}'), [])
    expect('fn ループ内CLEAR/BAL+continue; DEPTH 受理',
           fn(f'var i: int = 0; while (i < 2) {{ '
              f'if (true) {{ {CLEAR} }} '
              f'else {{ {BAL} continue; }} '
              f'{DEPTH_SHC} i = i + 1; }}'), [])
    expect('fn for内CLEAR/BAL+break; DEPTH 受理',
           fn(f'for (var i: int = 0; i < 2; '
              f'i = i + 1) {{ if (true) {{ {CLEAR} }} '
              f'else {{ {BAL} break; }} '
              f'{DEPTH_SHC} }}'), [])
    expect('fn CLEAR/while内BAL後return; DEPTH 受理',
           fn(f'if (true) {{ {CLEAR} }} else {{ '
              f'var i: int = 0; while (i < 2) '
              f'{{ {BAL} i = i + 1; }} return 1; }} '
              + DEPTH_SHC), [])
    expect('fn CLEAR/BAL+return後BAL/スカラー; 受理',
           fn(f'if (true) {{ {CLEAR} }} '
              f'else {{ {BAL} return 1; }} '
              f'if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} }} ' + DEPTH_SHC), [])
    expect('fn CLEAR/BAL+return後no-else BAL; 受理',
           fn(f'if (true) {{ {CLEAR} }} '
              f'else {{ {BAL} return 1; }} '
              f'if (true) {{ {BAL} }} ' + DEPTH_SHC), [])
    expect('fn CLEAR/BAL+return後BAL/BAL; 受理',
           fn(f'if (true) {{ {CLEAR} }} '
              f'else {{ {BAL} return 1; }} '
              f'if (true) {{ {BAL} }} '
              f'else {{ {BAL} }} ' + DEPTH_SHC), [])
    expect('fn CLEAR/BAL+return; DEPTH点0 受理',
           fn(f'if (true) {{ {CLEAR} }} '
              f'else {{ {BAL} return 1; }} '
              + asm('DEPTH[]; MDAP[0];')), [])
    expect('fn CLEAR/BAL+return; DEPTHゾーン0 受理',
           fn(f'if (true) {{ {CLEAR} }} '
              f'else {{ {BAL} return 1; }} '
              + asm('DEPTH[]; SZP1[];')), [])
    expect('fn CLEAR/BAL+return; DEPTH CVT0 受理',
           fn(f'if (true) {{ {CLEAR} }} '
              f'else {{ {BAL} return 1; }} '
              + asm('DEPTH[]; RCVT[]; POP[];')), [])
    expect('fn 両腕BAL+return; DEPTHゾーン 受理',
           fn(f'if (true) {{ {BAL} return 1; }} '
              f'else {{ {BAL} return 2; }} '
              + asm('DEPTH[]; SZP1[];')), [])

    # --- 均衡ブロックの入口証明で受理される形 (是正前は
    #     全て TH108 の過剰拒否) ---
    expect('fn 合流前CLEAR BAL/BAL; DEPTH 受理',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else {{ {BAL} }} ' + DEPTH_SHC), [])
    expect('fn 合流前CLEAR BAL/スカラー腕入れ子no-else BAL; 受理',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} if (true) {{ {BAL} }} }} '
              + DEPTH_SHC), [])
    expect('fn 合流前CLEAR BAL/スカラー腕入れ子BAL/BAL; 受理',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} if (true) {{ {BAL} }} '
              f'else {{ {BAL} }} }} ' + DEPTH_SHC), [])
    expect('fn 合流前CLEAR BAL/スカラー後直接BAL; 受理',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} {BAL} }} '
              + DEPTH_SHC), [])
    expect('fn 合流前CLEAR 連鎖BAL/BAL/BAL; 受理',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else if (true) {{ {BAL} }} '
              f'else {{ {BAL} }} ' + DEPTH_SHC), [])
    expect('fn 合流前CLEAR 連鎖BAL/スカラー/BAL; 受理',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else if (true) {{ {SCALAR} }} '
              f'else {{ {BAL} }} ' + DEPTH_SHC), [])
    expect('fn 合流前CLEAR 連鎖スカラー/BAL/BAL; 受理',
           fn(f'{CLEAR} if (true) {{ {SCALAR} }} '
              f'else if (true) {{ {BAL} }} '
              f'else {{ {BAL} }} ' + DEPTH_SHC), [])
    expect('fn 合流前CLEAR 連鎖BAL/BAL最終else無し; 受理',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else if (true) {{ {BAL} }} '
              + DEPTH_SHC), [])
    expect('fn 直前合流CLEAR/CLEAR後BAL/BAL; 受理',
           fn(f'if (true) {{ {CLEAR} }} '
              f'else {{ {CLEAR} }} '
              f'if (true) {{ {BAL} }} '
              f'else {{ {BAL} }} ' + DEPTH_SHC), [])
    expect('fn 合流前CLEAR BAL/(BAL後入れ子BAL/スカラー); 受理',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else {{ {BAL} if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} }} }} ' + DEPTH_SHC), [])
    expect('fn 合流前CLEAR BAL/asm無し呼出+BAL; 受理',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else {{ var y: int = g(); {BAL} }} '
              + DEPTH_SHC), [])
    expect('fn 合流前CLEAR ヘッダasm無し呼出BAL/BAL; 受理',
           fn(f'{CLEAR} if (g() == 1) {{ {BAL} }} '
              f'else {{ {BAL} }} ' + DEPTH_SHC), [])
    expect('fn 合流前CLEAR BAL/BAL gap asm無し呼出; 受理',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else {{ {BAL} }} var y: int = g(); '
              + DEPTH_SHC), [])
    expect('fn ループ内CLEAR/BAL+break後BAL/BAL; 受理',
           fn(f'var i: int = 0; while (i < 2) {{ '
              f'if (true) {{ {CLEAR} }} '
              f'else {{ {BAL} break; }} '
              f'if (true) {{ {BAL} }} '
              f'else {{ {BAL} }} '
              f'{DEPTH_SHC} i = i + 1; }}'), [])
    expect('fn 合流前CLEAR BAL/スカラー腕入れ子no-else BAL後スカラー; 受理',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} if (true) {{ {BAL} }} '
              'var b: int = 2; } ' + DEPTH_SHC), [])

    # --- 証明を切る形 (従来どおり既存診断) ---
    expect('fn スカラー/BAL+return入口証明なし; TH108',
           fn(f'if (true) {{ {SCALAR} }} '
              f'else {{ {BAL} return 1; }} '
              + DEPTH_SHC), ['TH108'])
    expect('fn BAL/BAL+return入口証明なし; TH108',
           fn(f'if (true) {{ {BAL} }} '
              f'else {{ {BAL} return 1; }} '
              + DEPTH_SHC), ['TH108'])
    expect('fn CLEAR/BAL fallthrough; TH108',
           fn(f'if (true) {{ {CLEAR} }} '
              f'else {{ {BAL} }} ' + DEPTH_SHC),
           ['TH108'])
    expect('fn CLEAR/BAL+条件付きreturnのみ; TH108',
           fn(f'if (true) {{ {CLEAR} }} '
              f'else {{ {BAL} if (true) '
              '{ return 1; } } ' + DEPTH_SHC),
           ['TH108'])
    expect('fn CLEAR/漏れ+return; TH115',
           fn(f'if (true) {{ {CLEAR} }} '
              f'else {{ {LEAK} return 1; }} '
              + DEPTH_SHC), ['TH115'])
    expect('fn BAL/BAL入口証明なし; TH108',
           fn(f'if (true) {{ {BAL} }} '
              f'else {{ {BAL} }} ' + DEPTH_SHC),
           ['TH108'])
    expect('fn 入口証明なしBAL/スカラー腕入れ子no-else BAL; TH108',
           fn(f'if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} if (true) {{ {BAL} }} }} '
              + DEPTH_SHC), ['TH108'])
    expect('fn 合流前CLEAR ヘッダasm呼出BAL/BAL; TH108',
           fn(f'{CLEAR} if (h() == 1) {{ {BAL} }} '
              f'else {{ {BAL} }} ' + DEPTH_SHC),
           ['TH108'])
    expect('fn 合流前CLEAR BAL/asm呼出+BAL; TH108',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else {{ var y: int = h(); {BAL} }} '
              + DEPTH_SHC), ['TH108'])
    expect('fn 合流前CLEAR BAL/BAL+asm呼出後置; TH108',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else {{ {BAL} var y: int = h(); }} '
              + DEPTH_SHC), ['TH108'])
    expect('fn 合流前CLEAR BAL/BAL gap asm呼出; TH108',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else {{ {BAL} }} var y: int = h(); '
              + DEPTH_SHC), ['TH108'])
    expect('fn CLEAR/BAL+return gap asm呼出; TH108',
           fn(f'if (true) {{ {CLEAR} }} '
              f'else {{ {BAL} return 1; }} '
              'var y: int = h(); ' + DEPTH_SHC),
           ['TH108'])
    expect('fn 合流前CLEAR BAL/スカラー腕入れ子ヘッダasm呼出; TH108',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} if (h() == 1) '
              f'{{ {BAL} }} }} ' + DEPTH_SHC),
           ['TH108'])
    expect('fn 合流前CLEAR BAL/スカラー腕入れ子後asm呼出; TH108',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} if (true) {{ {BAL} }} '
              'var y: int = h(); } ' + DEPTH_SHC),
           ['TH108'])
    expect('fn 合流前CLEAR BAL/スカラー+BAL+BAL腕内2均衡; TH108 (残FAIL)',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} {BAL} {BAL} }} '
              + DEPTH_SHC), ['TH108'])
    expect('fn 合流前CLEAR BAL/スカラー腕入れ子no-else BAL+BAL; TH108 (残FAIL)',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} if (true) '
              f'{{ {BAL} {BAL} }} }} ' + DEPTH_SHC),
           ['TH108'])
    expect('fn 合流前CLEAR BAL/POP+PUSH下溢れ; TH115',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else {{ {asm("POP[]; PUSHB[0] 9;")} }} '
              + DEPTH_SHC), ['TH115'])
    expect('fn 合流前CLEAR BAL/スカラー腕入れ子no-else漏れ; TH115',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} if (true) '
              f'{{ {LEAK} }} }} ' + DEPTH_SHC),
           ['TH115'])
    expect('fn 直前合流CLEAR/スカラー後BAL/BAL; TH108',
           fn(f'if (true) {{ {CLEAR} }} '
              f'else {{ {SCALAR} }} '
              f'if (true) {{ {BAL} }} '
              f'else {{ {BAL} }} ' + DEPTH_SHC),
           ['TH108'])
    expect('fn 合流前CLEAR 外側腕内入れ子BAL/BAL後DEPTH; TH108 (残FAIL)',
           fn(f'{CLEAR} if (true) {{ '
              f'if (true) {{ {BAL} }} '
              f'else {{ {BAL} }} {DEPTH_SHC} }} '
              'else { var b: int = 2; }'), ['TH108'])
    expect('fn 合流前CLEAR ループ内BAL/BAL; TH108 (残FAIL)',
           fn(f'{CLEAR} var i: int = 0; '
              f'while (i < 2) {{ if (true) {{ {BAL} }} '
              f'else {{ {BAL} }} {DEPTH_SHC} '
              'i = i + 1; }'), ['TH108'])
    expect('fn 合流前CLEAR BALループ後DEPTH; TH108 (残FAIL)',
           fn(f'{CLEAR} var i: int = 0; '
              f'while (i < 2) {{ {BAL} i = i + 1; }} '
              + DEPTH_SHC), ['TH108'])
    expect('fn 合流前CLEAR BAL for後DEPTH; TH108 (残FAIL)',
           fn(f'{CLEAR} for (var i: int = 0; i < 2; '
              f'i = i + 1) {{ {BAL} }} ' + DEPTH_SHC),
           ['TH108'])
    expect('fn CLEAR/入れ子両腕return; TH108 (残FAIL)',
           fn(f'if (true) {{ {CLEAR} }} else {{ '
              'if (true) { return 1; } '
              'else { return 2; } } ' + DEPTH_SHC),
           ['TH108'])
    expect('fn CLEAR/裸ブロックBAL+return; TH108 (残FAIL)',
           fn(f'if (true) {{ {CLEAR} }} '
              f'else {{ {{ {BAL} return 1; }} }} '
              + DEPTH_SHC), ['TH108'])
    expect('fn CLEAR/unsafe内BAL+return; TH108 (残FAIL)',
           fn(f'if (true) {{ {CLEAR} }} else {{ '
              'unsafe(AllowStackGlitch) '
              f'{{ {BAL} return 1; }} }} ' + DEPTH_SHC),
           ['TH108'])
    expect('fn 合流前CLEAR BAL/BAL後DEPTH+1輪郭1; TH108',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else {{ {BAL} }} '
              + asm('DEPTH[]; PUSHB[0] 1; ADD[]; '
                    'SHC[0];')), ['TH108'])
    expect('fn CLEAR/BAL+return後DEPTH+1輪郭1; TH108',
           fn(f'if (true) {{ {CLEAR} }} '
              f'else {{ {BAL} return 1; }} '
              + asm('DEPTH[]; PUSHB[0] 1; ADD[]; '
                    'SHC[0];')), ['TH108'])
    expect('fn 合流前CLEAR BAL/BAL後DEPTH+8点8; TH025',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else {{ {BAL} }} '
              + asm('DEPTH[]; PUSHB[0] 8; ADD[]; '
                    'MDAP[0];')), ['TH025'])
    expect('fn 合流前CLEAR BAL/BAL後DEPTH+2ゾーン2; TH109',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else {{ {BAL} }} '
              + asm('DEPTH[]; PUSHB[0] 2; ADD[]; '
                    'SZP1[];')), ['TH109'])
    expect('fn 合流前CLEAR BAL/未定義呼出+BAL; TH057',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              'else { var y: int = nosuch(); '
              f'{BAL} }} ' + DEPTH_SHC), ['TH057'])
    expect('fn 合流前CLEAR BAL/シャドウ呼出+BAL; TH011',
           fn(f'var g: int = 1; {CLEAR} '
              f'if (true) {{ {BAL} }} '
              'else { var y: int = g(); '
              f'{BAL} }} ' + DEPTH_SHC), ['TH011'])
    expect('fn ループ内CLEAR/BAL+break・DEPTHはループ後; TH108',
           fn(f'var i: int = 0; while (i < 2) {{ '
              f'if (true) {{ {CLEAR} }} '
              f'else {{ {BAL} break; }} '
              'i = i + 1; } ' + DEPTH_SHC), ['TH108'])

    # --- Modify keep-append 相当 (入口深度未証明) ---
    expect('keep-append fn CLEAR/BAL+return; DEPTH 受理',
           fn(f'if (true) {{ {CLEAR} }} '
              f'else {{ {BAL} return 1; }} '
              + DEPTH_SHC), [], KEEP_APPEND)
    expect('keep-append fn 合流前CLEAR BAL/BAL; DEPTH 受理',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else {{ {BAL} }} ' + DEPTH_SHC),
           [], KEEP_APPEND)
    expect('keep-append glyph ループ内CLEAR/BAL+break; DEPTH 受理',
           glyph(f'var i: int = 0; while (i < 2) {{ '
                 f'if (true) {{ {CLEAR} }} '
                 f'else {{ {BAL} break; }} '
                 f'{DEPTH_SHC} i = i + 1; }}'),
           [], KEEP_APPEND)
    expect('keep-append glyph BAL/BAL入口証明なし; TH108',
           glyph(f'if (true) {{ {BAL} }} '
                 f'else {{ {BAL} }} ' + DEPTH_SHC),
           ['TH108'], KEEP_APPEND)

    # --- 正常入力バイト不変 (是正前実測ハッシュ) ---
    for name, src, prefix in [
            ('Alignのみ', glyph(''), '9d2643200f39f2b7'),
            ('fn CLEAR/BAL+return DEPTHなし (通常入力)',
             fn(f'if (true) {{ {CLEAR} }} '
                f'else {{ {BAL} return 1; }}', extra=G),
             '86492f385e191613'),
            ('fn 合流前CLEAR BAL/BAL DEPTHなし (通常入力)',
             fn(f'{CLEAR} if (true) {{ {BAL} }} '
                f'else {{ {BAL} }}', extra=G),
             'd72c08de727f0c8c'),
            ('fn CLEAR/return; DEPTH (compiler97受理)',
             fn(f'if (true) {{ {CLEAR} }} '
                'else { return 1; } ' + DEPTH_SHC,
                extra=G),
             '57935b559bfd55a5'),
            ('fn 合流前CLEAR BAL/スカラー; DEPTH '
             '(compiler95受理)',
             fn(f'{CLEAR} if (true) {{ {BAL} }} '
                f'else {{ {SCALAR} }} ' + DEPTH_SHC,
                extra=G),
             '7b3011fc5b547583'),
            # 本是正で受理される形 (是正後実測で固定)。
            ('fn CLEAR/BAL+return; DEPTH',
             fn(f'if (true) {{ {CLEAR} }} '
                f'else {{ {BAL} return 1; }} '
                + DEPTH_SHC, extra=G),
             '00f8da04c153689d'),
            ('fn 合流前CLEAR BAL/BAL; DEPTH',
             fn(f'{CLEAR} if (true) {{ {BAL} }} '
                f'else {{ {BAL} }} ' + DEPTH_SHC,
                extra=G),
             '3382e3be333c6259'),
            ('fn 合流前CLEAR BAL/スカラー腕入れ子'
             'no-else BAL; DEPTH',
             fn(f'{CLEAR} if (true) {{ {BAL} }} '
                f'else {{ {SCALAR} if (true) '
                f'{{ {BAL} }} }} ' + DEPTH_SHC,
                extra=G),
             '31fa988c23074c33'),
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
