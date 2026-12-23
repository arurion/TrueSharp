#!/usr/bin/env python3
"""compiler94 系統B: 入れ子 else { if ... } 形の合流への
DEPTH 正確値証明の引き継ぎ。

対象は compiler93 残FAIL「入れ子 `else { if ... }` 形の
合流、入れ子合流のみで腕直下の証明ブロックが無い形」で
ある。実測 (是正前): fn 内 (式呼出、呼出時深度2) で
`if { CLEAR } else { if { CLEAR } else { CLEAR } }` の後の
別ブロック `asm { DEPTH[]; SHC[0]; }` は、合流へ到達する
全経路が CLEAR を実行していても TH108 だった (外側 else
腕に腕直下の証明ブロックが無く、内側合流だけでは外側
then 経路が証明を迂回するため compiler92/93 は対象外)。
入れ子 then 腕・二重入れ子・else-if 腕内の入れ子合流・
点/ゾーン参照・while 本体内・Modify keep-append 相当の
glyph/prep でも同じだった。安全側過剰拒否である。
入口状態 (loop/ZP/round/RP) は入れ子合流でも既に正しく
合流していた (全枝 SLOOP2 の合流後 SHP2 受理、SHP1
リーク TH115 を是正前に実測) ため、是正は深度証明だけ
である。

是正は腕の証明の再帰化である: 腕は、compiler92/93 の
腕直下の正確値・均衡ブロックで終わるか、腕直下の
if/else (または else-if 連鎖) の全腕が再帰的に証明し、
その合流後に腕内 asm ブロックが無く、合流から腕尾まで
推移的 asm-free でない通常呼出が無い場合に、腕出口で
正確値を証明する。腕直下の文は腕の全 fallthrough 経路
で到達し (手前の return/break/continue は合流へ到達
しない)、while/for や when/stab/compose の中の文は
腕直下ではないため数えない。引き継ぐ合流は、前ブロック
と対象ブロックの共通接頭辞の直下の文で、対象がそこから
if/else へ入る位置にあり、合流から対象までの gap に
推移的 asm-free でない通常呼出が無い場合に限る。
最終 else 無し、証明の無い腕 (スカラーのみ・return のみ)、
while/for へ入る形・ループを出る合流、gap/腕尾の asm
呼出は従来どおり区間 [追跡深度, 未証明] で既存診断
TH108／TH025／TH109／TH105／TH115 (新規診断なし) の
まま。範囲外参照 (DEPTH+1 輪郭1、DEPTH+8 点8) も既存
診断のままである。合流前 CLEAR + 片枝スカラーのような
片枝に asm ブロックが無い形の一部、呼出箇所深度集合の
証明・保持部残余の証明・入口 RP 未知・区間証明できない
形は残FAILとして継続する。正常入力の生成バイトは不変
である。失敗は FAIL 明示・非0終了。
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
BALANCED = asm('PUSHB[0] 9; POP[];')
NEST = (f'if (true) {{ {CLEAR} }} else {{ '
        f'if (true) {{ {CLEAR} }} else {{ {CLEAR} }} }} ')
CHAIN = (f'if (true) {{ {CLEAR} }} else if (true) '
         f'{{ {CLEAR} }} else {{ {CLEAR} }} ')
S2 = asm('PUSHB[0] 2; SLOOP[];')
SHP2 = asm('PUSHB[0] 0; PUSHB[0] 1; SHP[1];')
SHP1 = asm('PUSHB[0] 0; SHP[1];')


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
    # --- 入れ子合流で受理される形 (是正前は全て TH108 の
    #     過剰拒否) ---
    expect('fn 入れ子else全枝CLEAR; DEPTH輪郭0 受理',
           fn(NEST + DEPTH_SHC), [])
    expect('fn 入れ子then合流のみ+else CLEAR; DEPTH 受理',
           fn(f'if (true) {{ if (true) {{ {CLEAR} }} '
              f'else {{ {CLEAR} }} }} else {{ {CLEAR} }} '
              + DEPTH_SHC), [])
    expect('fn 二重入れ子else全枝CLEAR; DEPTH 受理',
           fn(f'if (true) {{ {CLEAR} }} else {{ '
              f'if (true) {{ {CLEAR} }} else {{ '
              f'if (true) {{ {CLEAR} }} else {{ {CLEAR} }} '
              f'}} }} ' + DEPTH_SHC), [])
    expect('fn 両腕入れ子合流; DEPTH 受理',
           fn(f'if (true) {{ if (true) {{ {CLEAR} }} '
              f'else {{ {CLEAR} }} }} else {{ '
              f'if (true) {{ {CLEAR} }} else {{ {CLEAR} }} '
              f'}} ' + DEPTH_SHC), [])
    expect('fn else内else-if連鎖合流; DEPTH 受理',
           fn(f'if (true) {{ {CLEAR} }} else {{ '
              f'if (true) {{ {CLEAR} }} else if (true) '
              f'{{ {CLEAR} }} else {{ {CLEAR} }} }} '
              + DEPTH_SHC), [])
    expect('fn else-if中間枝入れ子合流のみ; DEPTH 受理',
           fn(f'if (true) {{ {CLEAR} }} else if (true) '
              f'{{ if (true) {{ {CLEAR} }} '
              f'else {{ {CLEAR} }} }} else {{ {CLEAR} }} '
              + DEPTH_SHC), [])
    expect('fn else-if両端入れ子合流; DEPTH 受理',
           fn(f'if (true) {{ if (true) {{ {CLEAR} }} '
              f'else {{ {CLEAR} }} }} else if (true) '
              f'{{ {CLEAR} }} else {{ '
              f'if (true) {{ {CLEAR} }} else {{ {CLEAR} }} '
              f'}} ' + DEPTH_SHC), [])
    expect('fn 入れ子else全枝CLEAR; gap asm-free呼出; DEPTH 受理',
           fn(NEST + 'var y: int = g(); ' + DEPTH_SHC), [])
    expect('fn 入れ子内側枝尾asm-free呼出; DEPTH 受理',
           fn(f'if (true) {{ {CLEAR} }} else {{ '
              f'if (true) {{ {CLEAR} var a: int = g(); }} '
              f'else {{ {CLEAR} }} }} ' + DEPTH_SHC), [])
    expect('fn 入れ子合流後外側else尾asm-free呼出; DEPTH 受理',
           fn(f'if (true) {{ {CLEAR} }} else {{ '
              f'if (true) {{ {CLEAR} }} else {{ {CLEAR} }} '
              f'var a: int = g(); }} ' + DEPTH_SHC), [])
    expect('fn 入れ子条件asm呼出; DEPTH 受理',
           fn(f'if (h() == 1) {{ {CLEAR} }} else {{ '
              f'if (h() == 1) {{ {CLEAR} }} '
              f'else {{ {CLEAR} }} }} ' + DEPTH_SHC), [])
    expect('fn 入れ子各枝証明前asm呼出; DEPTH 受理',
           fn(f'if (true) {{ {CLEAR} }} else {{ '
              f'if (true) {{ var a: int = h(); {CLEAR} }} '
              f'else {{ var a: int = h(); {CLEAR} }} }} '
              + DEPTH_SHC), [])
    expect('fn 入れ子合流後均衡腕; DEPTH 受理',
           fn(f'if (true) {{ {CLEAR} }} else {{ '
              f'if (true) {{ {CLEAR} }} else {{ {CLEAR} }} '
              f'{BALANCED} }} ' + DEPTH_SHC), [])
    expect('fn 入れ子合流後if内DEPTH 受理',
           fn(NEST + f'if (true) {{ {DEPTH_SHC} }}'), [])
    expect('fn 入れ子合流後else内DEPTH 受理',
           fn(NEST + 'if (true) { var a: int = 1; } else { '
              + DEPTH_SHC + ' }'), [])
    expect('fn while内入れ子else全枝CLEAR; DEPTH 受理',
           fn('var i: int = 0; while (i < 2) { ' + NEST
              + DEPTH_SHC + ' i = i + 1; }'), [])
    expect('fn for内入れ子else全枝CLEAR; DEPTH 受理',
           fn('for (var i: int = 0; i < 2; i = i + 1) { '
              + NEST + DEPTH_SHC + ' }'), [])
    expect('fn 入れ子合流を2回; DEPTH 受理',
           fn(NEST + NEST + DEPTH_SHC), [])
    expect('fn 入れ子else全枝CLEAR; DEPTH点0 受理',
           fn(NEST + asm('DEPTH[]; MDAP[0];')), [])
    expect('fn 入れ子else全枝CLEAR; DEPTHゾーン0 受理',
           fn(NEST + asm('DEPTH[]; SZP1[];')), [])
    expect('fn 入れ子else全枝CLEAR; DEPTH CVT0 受理',
           fn(NEST + asm('DEPTH[]; RCVT[]; POP[];')), [])
    expect('fn if内入れ子合流; 内側DEPTH 受理',
           fn(f'if (true) {{ {NEST}{DEPTH_SHC} }}'), [])
    expect('fn while内入れ子break枝; DEPTH 受理',
           fn(f'var i: int = 0; while (i < 2) {{ '
              f'if (true) {{ {CLEAR} }} else {{ '
              f'if (true) {{ {CLEAR} break; }} '
              f'else {{ {CLEAR} }} }} {DEPTH_SHC} '
              f'i = i + 1; }}'), [])

    # --- 入口状態 (loop/ZP) の入れ子合流 (是正前から正しい
    #     ことの固定) ---
    expect('glyph 入れ子else全枝SLOOP2; 合流SHP2 受理',
           glyph(f'compute {{ var cnt: int = 1; '
                 f'if (cnt == 1) {{ {S2} }} else {{ '
                 f'if (cnt == 2) {{ {S2} }} '
                 f'else {{ {S2} }} }} }} {SHP2}'), [])
    expect('glyph 入れ子else全枝SLOOP2; 合流SHP1リークは TH115',
           glyph(f'compute {{ var cnt: int = 1; '
                 f'if (cnt == 1) {{ {S2} }} else {{ '
                 f'if (cnt == 2) {{ {S2} }} '
                 f'else {{ {S2} }} }} }} {SHP1}'), ['TH115'])

    # --- 証明を切る形 (従来どおり既存診断) ---
    expect('fn 入れ子外側thenスカラー; DEPTH は TH108',
           fn('if (true) { var a: int = 1; } else { '
              f'if (true) {{ {CLEAR} }} else {{ {CLEAR} }} '
              f'}} ' + DEPTH_SHC), ['TH108'])
    expect('fn 入れ子内側thenスカラー; DEPTH は TH108',
           fn(f'if (true) {{ {CLEAR} }} else {{ '
              'if (true) { var a: int = 1; } '
              f'else {{ {CLEAR} }} }} ' + DEPTH_SHC),
           ['TH108'])
    expect('fn 入れ子内側elseスカラー; DEPTH は TH108',
           fn(f'if (true) {{ {CLEAR} }} else {{ '
              f'if (true) {{ {CLEAR} }} '
              'else { var a: int = 1; } } ' + DEPTH_SHC),
           ['TH108'])
    expect('fn 入れ子内側else無し; DEPTH は TH108',
           fn(f'if (true) {{ {CLEAR} }} else {{ '
              f'if (true) {{ {CLEAR} }} }} ' + DEPTH_SHC),
           ['TH108'])
    expect('fn 入れ子内側連鎖最終else無し; DEPTH は TH108',
           fn(f'if (true) {{ {CLEAR} }} else {{ '
              f'if (true) {{ {CLEAR} }} else if (true) '
              f'{{ {CLEAR} }} }} ' + DEPTH_SHC), ['TH108'])
    expect('fn 入れ子while内合流のみ; DEPTH は TH108',
           fn(f'if (true) {{ {CLEAR} }} else {{ '
              'var i: int = 0; while (i < 2) { '
              f'if (true) {{ {CLEAR} }} else {{ {CLEAR} }} '
              'i = i + 1; } } ' + DEPTH_SHC), ['TH108'])
    expect('fn 入れ子if無else内合流のみ; DEPTH は TH108',
           fn(f'if (true) {{ {CLEAR} }} else {{ '
              f'if (true) {{ if (true) {{ {CLEAR} }} '
              f'else {{ {CLEAR} }} }} }} ' + DEPTH_SHC),
           ['TH108'])
    # compiler96 で入れ子合流後の均衡 if 無else そのものは
    # 受理へ移ったため、if 無else ヘッダ asm 呼出の境界へ
    # 寄せた (期待緩和ではない。受理形は
    # test_compiler96_residual_b.py の腕内合流連鎖で固定)。
    expect('fn 入れ子合流後均衡if無elseヘッダasm呼出; DEPTH は TH108',
           fn(f'if (true) {{ {CLEAR} }} else {{ '
              f'if (true) {{ {CLEAR} }} else {{ {CLEAR} }} '
              f'if (h() == 1) {{ {BALANCED} }} }} '
              + DEPTH_SHC),
           ['TH108'])
    # 内側 return のみ枝は compiler97 で受理へ移ったため、
    # 内側他枝スカラー (証明なし) の境界へ寄せる
    # (期待緩和ではない)。
    expect('fn 入れ子内側return/スカラー枝; DEPTH は TH108',
           fn(f'if (true) {{ {CLEAR} }} else {{ '
              'if (true) { return 1; } '
              'else { var a: int = 1; } } ' + DEPTH_SHC),
           ['TH108'])
    # 腕内 CLEAR + 内側スカラー枝は compiler95 で受理へ
    # 移ったため、内側スカラー枝 asm 呼出の境界へ寄せる
    # (期待緩和ではない)。
    expect('fn 合流前CLEAR+内側スカラー枝asm呼出; TH108',
           fn(f'if (true) {{ {CLEAR} }} else {{ {CLEAR} '
              f'if (true) {{ {BALANCED} }} '
              'else { var a: int = h(); } } ' + DEPTH_SHC),
           ['TH108'])
    expect('fn 入れ子else全枝CLEAR; gap asm呼出; DEPTH は TH108',
           fn(NEST + 'var y: int = h(); ' + DEPTH_SHC),
           ['TH108'])
    expect('fn 入れ子内側枝尾asm呼出; DEPTH は TH108',
           fn(f'if (true) {{ {CLEAR} }} else {{ '
              f'if (true) {{ {CLEAR} var a: int = h(); }} '
              f'else {{ {CLEAR} }} }} ' + DEPTH_SHC),
           ['TH108'])
    expect('fn 入れ子合流後外側else尾asm呼出; DEPTH は TH108',
           fn(f'if (true) {{ {CLEAR} }} else {{ '
              f'if (true) {{ {CLEAR} }} else {{ {CLEAR} }} '
              f'var a: int = h(); }} ' + DEPTH_SHC),
           ['TH108'])
    expect('fn 入れ子合流後else内DEPTH; then内asm呼出は TH108',
           fn(NEST + 'if (true) { var a: int = h(); } '
              'else { ' + DEPTH_SHC + ' }'), ['TH108'])
    expect('fn 入れ子else全枝CLEAR; while内DEPTH は TH108',
           fn(NEST + 'var i: int = 0; while (i < 2) { '
              + DEPTH_SHC + ' i = i + 1; }'), ['TH108'])
    expect('fn for内入れ子else全枝CLEAR; ループ後DEPTH は TH108',
           fn('for (var i: int = 0; i < 2; i = i + 1) { '
              + NEST + '} ' + DEPTH_SHC), ['TH108'])
    expect('fn 入れ子else全枝CLEAR; gap未定義呼出; DEPTH は TH057',
           fn(NEST + 'var y: int = nosuch(); ' + DEPTH_SHC),
           ['TH057'])
    expect('fn 入れ子else全枝CLEAR; gapシャドウ呼出; DEPTH は TH011',
           fn('var g: int = 1; ' + NEST
              + 'var y: int = g(); ' + DEPTH_SHC), ['TH011'])
    expect('fn 入れ子else全枝CLEAR; DEPTH+1輪郭1 は TH108',
           fn(NEST + asm('DEPTH[]; PUSHB[0] 1; ADD[];'
                         ' SHC[0];')), ['TH108'])
    expect('fn 入れ子else全枝CLEAR; DEPTH+8点8 は TH025',
           fn(NEST + asm('DEPTH[]; PUSHB[0] 8; ADD[];'
                         ' MDAP[0];')), ['TH025'])
    expect('fn 入れ子内側枝SRP2=100; DEPTH SHC は TH025',
           fn(f'if (true) {{ {CLEAR} }} else {{ '
              f'if (true) {{ '
              + asm('CLEAR[]; PUSHB[0] 100; SRP2[];')
              + f' }} else {{ {CLEAR} }} }} ' + DEPTH_SHC),
           ['TH025'])
    expect('fn if内入れ子合流; 外側DEPTH は TH108',
           fn(f'if (true) {{ {NEST} }} ' + DEPTH_SHC),
           ['TH108'])

    # --- Modify keep-append 相当 (入口深度未証明) ---
    expect('keep-append glyph 入れ子else全枝CLEAR; DEPTH 受理',
           glyph(NEST + DEPTH_SHC), [], KEEP_APPEND)
    expect('keep-append prep 入れ子else全枝CLEAR; DEPTHゾーン0 受理',
           f'prep {{ {NEST}{asm("DEPTH[]; SZP1[];")} }} '
           f'glyph("A") {{ {ALIGN} }}', [], KEEP_APPEND)
    expect('keep-append glyph 入れ子内側スカラー; TH108',
           glyph(f'if (true) {{ {CLEAR} }} else {{ '
                 'if (true) { var a: int = 1; } '
                 f'else {{ {CLEAR} }} }} ' + DEPTH_SHC),
           ['TH108'], KEEP_APPEND)

    # --- 正常入力バイト不変 (是正前実測ハッシュ) ---
    for name, src, prefix in [
            ('Alignのみ', glyph(''), '9d2643200f39f2b7'),
            ('fn 同一ブロックCLEAR後DEPTH',
             fn(asm('CLEAR[]; DEPTH[]; SHC[0];'), extra=''),
             'b82e5249674752dc'),
            ('fn 両枝CLEAR; DEPTH (compiler92受理)',
             fn(f'if (true) {{ {CLEAR} }} else {{ {CLEAR} }} '
                + DEPTH_SHC, extra=G),
             'b49cfa67631a7153'),
            ('fn else-if全枝CLEAR; DEPTH (compiler93受理)',
             fn(CHAIN + DEPTH_SHC, extra=G),
             '82d5e3ecbea2a3cb'),
            ('fn 入れ子else全枝CLEAR DEPTHなし (通常入力)',
             fn(NEST, extra=G),
             'a188bee0561e18c5'),
            # 入れ子合流で受理される形 (是正後実測で固定)。
            ('fn 入れ子else全枝CLEAR; DEPTH',
             fn(NEST + DEPTH_SHC, extra=G),
             '77e8d328f9b8137c'),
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
