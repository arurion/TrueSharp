#!/usr/bin/env python3
"""compiler93 系統B: else-if 連鎖合流への DEPTH 正確値
証明の引き継ぎ。

対象は compiler92 残FAIL「else-if 連鎖の合流」である。
実測 (是正前): fn 内 (式呼出、呼出時深度2) で
`if { CLEAR } else if { CLEAR } else { CLEAR }` の後の
別ブロック `asm { DEPTH[]; SHC[0]; }` は、合流へ到達
する全経路が CLEAR を実行していても TH108 だった
(経路モデルが連鎖を平坦化し、内側の組だけでは外側
then 経路が証明を迂回するため compiler92 は対象外)。
点/ゾーン/CVT 参照、while 本体内の連鎖、Modify
keep-append 相当の glyph/prep でも同じだった。安全側
過剰拒否である。

是正は、最終 else から連鎖をリンクごとに辿り、全ての
腕 (各 then 枝と最終 else) が compiler92 の条件を満たす
場合にだけ合流で DEPTH 正確値を引き継ぐことである:
各腕の最後の asm ブロックが腕直下にあって正確値・均衡・
同一追跡残余で終わり、その後に腕内 asm ブロックが無く、
腕尾 (最終 else は合流後 gap まで) に推移的 asm-free で
ない通常呼出が無いこと。あわせて入口状態 (loop/ZP/
round/RP) の遷移も連鎖を辿る: 腕から次腕へは腕の
fallthrough を記録して腕入口から再入し、合流では全腕の
fallthrough を合流し、連鎖前から後段の腕へ入る形と
ループ内 prefix は連鎖頭と各ヘッダを辿る (従来は次腕
入口が未知で、合流後 ZP 未知のため DEPTH 輪郭参照は
深度証明が通っても TH109 になっていた)。
最終 else 無し (全偽経路が未証明で合流へ到達)、証明
ブロックの無い腕、while/for
へ入る形・ループを出る合流、gap/腕尾の asm 呼出は
(入れ子 `else { if ... }` 形は compiler94 で受理へ移り、
下の2件は内側スカラー枝の境界へ追随した)
従来どおり区間 [追跡深度, 未証明] で既存診断 TH108/
TH025/TH109/TH105/TH115 (新規診断なし) のまま。範囲外
参照 (DEPTH+1 輪郭1、DEPTH+8 点8) も既存診断のまま
である。片枝に asm ブロックが無い形の一部、呼出箇所
深度集合の証明・保持部残余の証明・入口 RP 未知・
区間証明できない形は残FAILとして継続する。正常入力の
生成バイトは不変である。失敗は FAIL 明示・非0終了。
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
    # --- else-if 全枝 CLEAR 合流で受理される形 (是正前は
    #     全て TH108 の過剰拒否) ---
    expect('fn else-if全枝CLEAR; DEPTH輪郭0 受理',
           fn(CHAIN + DEPTH_SHC), [])
    expect('fn else-if4枝CLEAR; DEPTH 受理',
           fn(f'if (true) {{ {CLEAR} }} else if (true) '
              f'{{ {CLEAR} }} else if (true) {{ {CLEAR} }} '
              f'else {{ {CLEAR} }} ' + DEPTH_SHC), [])
    expect('fn else-if全枝CLEAR; gap asm-free呼出; DEPTH 受理',
           fn(CHAIN + 'var y: int = g(); ' + DEPTH_SHC), [])
    expect('fn else-if中間枝尾asm-free呼出; DEPTH 受理',
           fn(f'if (true) {{ {CLEAR} }} else if (true) '
              f'{{ {CLEAR} var a: int = g(); }} '
              f'else {{ {CLEAR} }} ' + DEPTH_SHC), [])
    expect('fn else-if条件asm呼出; DEPTH 受理',
           fn(f'if (h() == 1) {{ {CLEAR} }} '
              f'else if (h() == 1) {{ {CLEAR} }} '
              f'else {{ {CLEAR} }} ' + DEPTH_SHC), [])
    expect('fn else-if各枝証明前asm呼出; DEPTH 受理',
           fn(f'if (true) {{ var a: int = h(); {CLEAR} }} '
              f'else if (true) {{ var a: int = h(); {CLEAR} }} '
              f'else {{ var a: int = h(); {CLEAR} }} '
              + DEPTH_SHC), [])
    expect('fn else-if全枝CLEAR+均衡; DEPTH 受理',
           fn(f'if (true) {{ {CLEAR} {BALANCED} }} '
              f'else if (true) {{ {CLEAR} {BALANCED} }} '
              f'else {{ {CLEAR} {BALANCED} }} ' + DEPTH_SHC),
           [])
    expect('fn else-if入れ子両枝CLEAR+均衡腕; DEPTH 受理',
           fn(f'if (true) {{ if (true) {{ {CLEAR} }} '
              f'else {{ {CLEAR} }} {BALANCED} }} '
              f'else if (true) {{ {CLEAR} }} '
              f'else {{ {CLEAR} }} ' + DEPTH_SHC), [])
    expect('fn else-if合流後if内DEPTH 受理',
           fn(CHAIN + f'if (true) {{ {DEPTH_SHC} }}'), [])
    expect('fn else-if合流後else内DEPTH 受理',
           fn(CHAIN + 'if (true) { var a: int = 1; } else { '
              + DEPTH_SHC + ' }'), [])
    expect('fn else-if合流後else-if内DEPTH 受理',
           fn(CHAIN + 'if (true) { var a: int = 1; } '
              'else if (true) { ' + DEPTH_SHC
              + ' } else { var a: int = 2; }'), [])
    expect('fn while内else-if全枝CLEAR; DEPTH 受理',
           fn('var i: int = 0; while (i < 2) { ' + CHAIN
              + DEPTH_SHC + ' i = i + 1; }'), [])
    expect('fn for内else-if全枝CLEAR; DEPTH 受理',
           fn('for (var i: int = 0; i < 2; i = i + 1) { '
              + CHAIN + DEPTH_SHC + ' }'), [])
    expect('fn else-if全枝CLEARを2回; DEPTH 受理',
           fn(CHAIN + CHAIN + DEPTH_SHC), [])
    expect('fn else-if中間枝CLEAR後return; DEPTH 受理',
           fn(f'if (true) {{ {CLEAR} }} else if (true) '
              f'{{ {CLEAR} return 1; }} else {{ {CLEAR} }} '
              + DEPTH_SHC), [])
    expect('fn else-if全枝CLEAR; DEPTH点0 受理',
           fn(CHAIN + asm('DEPTH[]; MDAP[0];')), [])
    expect('fn else-if全枝CLEAR; DEPTHゾーン0 受理',
           fn(CHAIN + asm('DEPTH[]; SZP1[];')), [])
    expect('fn else-if全枝CLEAR; DEPTH CVT0 受理',
           fn(CHAIN + asm('DEPTH[]; RCVT[]; POP[];')), [])
    expect('fn else-if全枝CLEAR; PUSH後DEPTH個数1 受理',
           fn(CHAIN + asm('PUSHB[0] 9; DEPTH[]; SLOOP[];'
                          ' PUSHB[0] 0; SHP[1]; POP[];')), [])
    expect('fn if内else-if合流; 内側DEPTH 受理',
           fn(f'if (true) {{ {CHAIN}{DEPTH_SHC} }}'), [])
    expect('fn else内else-if合流; 内側DEPTH 受理',
           fn('if (true) { var a: int = 1; } else { '
              + CHAIN + DEPTH_SHC + ' }'), [])

    # --- 入口状態 (loop/ZP) の連鎖合流 ---
    expect('glyph else-if全枝SLOOP2; 合流SHP2 受理',
           glyph(f'compute {{ var cnt: int = 1; '
                 f'if (cnt == 1) {{ {S2} }} '
                 f'else if (cnt == 2) {{ {S2} }} '
                 f'else {{ {S2} }} }} {SHP2}'), [])
    expect('glyph 先行SLOOP2; else-if中間枝SHP2 受理',
           glyph(f'{S2} compute {{ var cnt: int = 1; '
                 f'if (cnt == 1) {{ cnt = 3; }} '
                 f'else if (cnt == 2) {{ {SHP2} }} '
                 'else { cnt = 4; } }'), [])
    # ヘッダの asm 呼出は入口で GS を戻すため、中間枝の
    # loop は 1 になる (均衡形のみ受理)。
    expect('glyph 先行SLOOP2; ヘッダasm呼出; 中間枝SHP1 受理',
           f'fpgm {{ {H} }} ' + glyph(
               f'{S2} compute {{ var cnt: int = 1; '
               f'if (h() == 1) {{ cnt = 3; }} '
               f'else if (h() == 2) {{ {SHP1} }} '
               'else { cnt = 4; } }'), [])
    expect('glyph 先行SLOOP2; ヘッダasm呼出; 中間枝SHP2 は TH115',
           f'fpgm {{ {H} }} ' + glyph(
               f'{S2} compute {{ var cnt: int = 1; '
               f'if (h() == 1) {{ cnt = 3; }} '
               f'else if (h() == 2) {{ {SHP2} }} '
               'else { cnt = 4; } }'), ['TH115'])

    # --- 証明を切る形 (従来どおり既存診断) ---
    expect('fn else-if外側スカラー; DEPTH は TH108',
           fn('if (true) { var a: int = 1; } '
              f'else if (true) {{ {CLEAR} }} '
              f'else {{ {CLEAR} }} ' + DEPTH_SHC), ['TH108'])
    expect('fn else-if中間枝スカラー; DEPTH は TH108',
           fn(f'if (true) {{ {CLEAR} }} '
              'else if (true) { var a: int = 1; } '
              f'else {{ {CLEAR} }} ' + DEPTH_SHC), ['TH108'])
    expect('fn else-if最終elseスカラー; DEPTH は TH108',
           fn(f'if (true) {{ {CLEAR} }} else if (true) '
              f'{{ {CLEAR} }} else {{ var a: int = 1; }} '
              + DEPTH_SHC), ['TH108'])
    expect('fn else-if最終else無し; DEPTH は TH108',
           fn(f'if (true) {{ {CLEAR} }} else if (true) '
              f'{{ {CLEAR} }} ' + DEPTH_SHC), ['TH108'])
    # 入れ子 else 形・入れ子合流のみ腕は compiler94 で
    # 受理へ移ったため、内側スカラー枝の境界へ寄せる。
    expect('fn 入れ子else形内側スカラー; DEPTH は TH108',
           fn(f'if (true) {{ {CLEAR} }} else {{ '
              'if (true) { var a: int = 1; } '
              f'else {{ {CLEAR} }} }} '
              + DEPTH_SHC), ['TH108'])
    expect('fn else-if入れ子合流内側スカラー腕; DEPTH は TH108',
           fn('if (true) { if (true) { var a: int = 1; } '
              f'else {{ {CLEAR} }} }} else if (true) '
              f'{{ {CLEAR} }} else {{ {CLEAR} }} '
              + DEPTH_SHC), ['TH108'])
    expect('fn else-if全枝CLEAR; gap asm呼出; DEPTH は TH108',
           fn(CHAIN + 'var y: int = h(); ' + DEPTH_SHC),
           ['TH108'])
    expect('fn else-if外側尾asm呼出; DEPTH は TH108',
           fn(f'if (true) {{ {CLEAR} var a: int = h(); }} '
              f'else if (true) {{ {CLEAR} }} '
              f'else {{ {CLEAR} }} ' + DEPTH_SHC), ['TH108'])
    expect('fn else-if中間枝尾asm呼出; DEPTH は TH108',
           fn(f'if (true) {{ {CLEAR} }} else if (true) '
              f'{{ {CLEAR} var a: int = h(); }} '
              f'else {{ {CLEAR} }} ' + DEPTH_SHC), ['TH108'])
    expect('fn else-if最終else尾asm呼出; DEPTH は TH108',
           fn(f'if (true) {{ {CLEAR} }} else if (true) '
              f'{{ {CLEAR} }} '
              f'else {{ {CLEAR} var a: int = h(); }} '
              + DEPTH_SHC), ['TH108'])
    # 腕内 CLEAR 後の入れ子 no-else 均衡形は compiler95 で
    # 受理へ移ったため、入れ子ヘッダ asm 呼出の境界へ
    # 寄せる (期待緩和ではない)。
    expect('fn else-if中間枝証明後入れ子asmヘッダ呼出; TH108',
           fn(f'if (true) {{ {CLEAR} }} else if (true) '
              f'{{ {CLEAR} if (h() == 1) {{ {BALANCED} }} }} '
              f'else {{ {CLEAR} }} ' + DEPTH_SHC), ['TH108'])
    expect('fn else-if全枝CLEAR; while内DEPTH は TH108',
           fn(CHAIN + 'var i: int = 0; while (i < 2) { '
              + DEPTH_SHC + ' i = i + 1; }'), ['TH108'])
    expect('fn for内else-if全枝CLEAR; ループ後DEPTH は TH108',
           fn('for (var i: int = 0; i < 2; i = i + 1) { '
              + CHAIN + '} ' + DEPTH_SHC), ['TH108'])
    expect('fn else-if全枝CLEAR; gap未定義呼出; DEPTH は TH057',
           fn(CHAIN + 'var y: int = nosuch(); ' + DEPTH_SHC),
           ['TH057'])
    expect('fn else-if全枝CLEAR; gapシャドウ呼出; DEPTH は TH011',
           fn('var g: int = 1; ' + CHAIN
              + 'var y: int = g(); ' + DEPTH_SHC), ['TH011'])
    expect('fn else-if全枝CLEAR; DEPTH+1輪郭1 は TH108',
           fn(CHAIN + asm('DEPTH[]; PUSHB[0] 1; ADD[];'
                          ' SHC[0];')), ['TH108'])
    expect('fn else-if全枝CLEAR; DEPTH+8点8 は TH025',
           fn(CHAIN + asm('DEPTH[]; PUSHB[0] 8; ADD[];'
                          ' MDAP[0];')), ['TH025'])
    expect('fn else-if中間枝SRP2=100; DEPTH SHC は TH025',
           fn(f'if (true) {{ {CLEAR} }} else if (true) {{ '
              + asm('CLEAR[]; PUSHB[0] 100; SRP2[];')
              + f' }} else {{ {CLEAR} }} ' + DEPTH_SHC),
           ['TH025'])
    expect('fn if内else-if合流; 外側DEPTH は TH108',
           fn(f'if (true) {{ {CHAIN} }} ' + DEPTH_SHC),
           ['TH108'])
    # 中間枝 return のみは compiler97 で受理へ移ったため、
    # 最終枝スカラー (証明なし) の境界へ寄せる
    # (期待緩和ではない)。
    expect('fn else-if中間枝return・最終枝スカラー; TH108',
           fn(f'if (true) {{ {CLEAR} }} else if (true) '
              '{ return 1; } else { var a: int = 1; } '
              + DEPTH_SHC), ['TH108'])
    expect('glyph else-if全枝SLOOP2; 合流SHP1リークは TH115',
           glyph(f'compute {{ var cnt: int = 1; '
                 f'if (cnt == 1) {{ {S2} }} '
                 f'else if (cnt == 2) {{ {S2} }} '
                 f'else {{ {S2} }} }} {SHP1}'), ['TH115'])
    expect('glyph else-if外側Shift尾; 合流SHP2 は TH115',
           glyph(f'compute {{ var cnt: int = 1; '
                 f'if (cnt == 1) {{ {S2} '
                 'Baseline.ShiftY(0.5.px); } '
                 f'else if (cnt == 2) {{ {S2} }} '
                 'else { cnt = 3; } } ' + SHP2), ['TH115'])

    # --- Modify keep-append 相当 (入口深度未証明) ---
    expect('keep-append glyph else-if全枝CLEAR; DEPTH 受理',
           glyph(CHAIN + DEPTH_SHC), [], KEEP_APPEND)
    expect('keep-append prep else-if全枝CLEAR; DEPTHゾーン0 受理',
           f'prep {{ {CHAIN}{asm("DEPTH[]; SZP1[];")} }} '
           f'glyph("A") {{ {ALIGN} }}', [], KEEP_APPEND)
    expect('keep-append glyph else-if中間枝スカラー; TH108',
           glyph(f'if (true) {{ {CLEAR} }} '
                 'else if (true) { var a: int = 1; } '
                 f'else {{ {CLEAR} }} ' + DEPTH_SHC),
           ['TH108'], KEEP_APPEND)

    # --- 正常入力バイト不変 (是正前実測ハッシュ) ---
    for name, src, prefix in [
            ('Alignのみ', glyph(''), '9d2643200f39f2b7'),
            ('fn 同一ブロックCLEAR後DEPTH',
             fn(asm('CLEAR[]; DEPTH[]; SHC[0];'), extra=''),
             'b82e5249674752dc'),
            ('fn gapスカラーDEPTH (既存受理)',
             fn(CLEAR + ' var y: int = 3; ' + DEPTH_SHC,
                extra=''),
             '13540a64940ca535'),
            ('fn 両枝CLEAR; DEPTH (compiler92受理)',
             fn(f'if (true) {{ {CLEAR} }} else {{ {CLEAR} }} '
                + DEPTH_SHC, extra=G),
             'b49cfa67631a7153'),
            ('fn else-if全枝CLEAR DEPTHなし (通常入力)',
             fn(CHAIN, extra=G),
             '4b57faa707a39a67'),
            # else-if 合流で受理される形 (是正後実測で固定)。
            ('fn else-if全枝CLEAR; DEPTH',
             fn(CHAIN + DEPTH_SHC, extra=G),
             '82d5e3ecbea2a3cb'),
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
