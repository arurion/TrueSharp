#!/usr/bin/env python3
"""compiler92 系統B: 両枝 CLEAR 後に if を出る形の
DEPTH 正確値証明の引き継ぎ。

対象は compiler91 統合報告の残FAIL「呼出箇所深度集合や
保持部残余の証明による DEPTH 正確値・区間証明できない
形の過剰拒否」のうち、compiler91 が残した「両枝 CLEAR
後に if を出る形への引き継ぎ」である。実測 (是正前):
fn 内 (式呼出、呼出時深度2) で
`if (true) { asm { CLEAR[]; } } else { asm { CLEAR[]; } }`
の後の別ブロック `asm { DEPTH[]; SHC[0]; }` は、合流へ
到達する全経路が CLEAR を実行していても TH108 だった。
gap の asm-free 呼出、合流後に if/else へ入る形、while
本体内の合流、点/ゾーン/CVT/個数参照、Modify
keep-append 相当の glyph/prep でも同じだった。安全側
過剰拒否である。

是正は、直前ブロックが else 枝の最後の asm ブロックで、
then 枝の最後の asm ブロックが枝直下にあって正確値・
均衡・同一追跡残余で終わり、対象ブロックが合流位置か
そこから if/else へ入る位置にあり、両枝の証明ブロック
後尾と合流後 gap に推移的 asm-free でない通常呼出が
無い場合にだけ、合流で DEPTH 正確値を引き継ぐことで
ある。else-if 連鎖は経路モデルが平坦化し外側 then 経路
が内側の組の証明を迂回するため本弾では対象外だったが、
compiler93 で全枝証明形は受理されるようになったため、
境界は中間枝スカラー形へ寄せた (外側 then がスカラーの
みの else-if 両枝 CLEAR 形も TH108 のまま)。
片枝のみ・枝内後続 asm ブロック・while/for へ入る形・
ループを出る合流・合流前 asm 呼出は従来どおり区間
[追跡深度, 未証明] で既存診断 TH108/TH025/TH109/
TH105/TH115 (新規診断なし) のまま。範囲外参照
(DEPTH+1 輪郭1、DEPTH+8 点8) も既存診断のままである。
呼出箇所深度集合の証明・保持部残余の証明・入口 RP
未知・区間証明できない形は残FAILとして継続する。
正常入力の生成バイトは不変である。失敗は FAIL 明示・
非0終了。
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
# Modify keep-append 相当: GS 入口は証明済みだが入口深度は
# 未証明 (保持部残余が残り得る)。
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
BOTH = (f'if (true) {{ {CLEAR} }} else {{ {CLEAR} }} ')


def fn(body: str, extra: str = G + ' ' + H) -> str:
    return (f'fpgm {{ {extra} fn f() -> int {{ {body} '
            f'return 0; }} }} glyph("A") {{ compute '
            f'{{ var x: int = 1 + 2 + f(); }} {ALIGN} }}')


def expect(name, src, codes, entry=None):
    if entry is not None:
        r = fullpath.Compiler(src, entry_states=entry).compile()
    else:
        r = fullpath.compile_source(src)
    ok = r.codes == codes and bool(r.font_bytes) == (not codes)
    check(name, ok, f"({r.codes})")
    return r


def main() -> int:
    # --- 両枝 CLEAR 合流で受理される形 (是正前は全て
    #     TH108 等の過剰拒否) ---
    expect('fn 両枝CLEAR; DEPTH輪郭0 受理',
           fn(BOTH + DEPTH_SHC), [])
    expect('fn 両枝CLEAR; gap asm-free呼出; DEPTH 受理',
           fn(BOTH + 'var y: int = g(); ' + DEPTH_SHC), [])
    expect('fn 両枝CLEAR; then尾asm-free呼出; DEPTH 受理',
           fn(f'if (true) {{ {CLEAR} var a: int = g(); }} '
              f'else {{ {CLEAR} }} ' + DEPTH_SHC), [])
    expect('fn 両枝CLEAR; else証明前asm呼出; DEPTH 受理',
           fn(f'if (true) {{ {CLEAR} }} '
              f'else {{ var a: int = h(); {CLEAR} }} '
              + DEPTH_SHC), [])
    expect('fn 両枝CLEAR; 条件asm呼出; DEPTH 受理',
           fn(f'if (h() == 1) {{ {CLEAR} }} '
              f'else {{ {CLEAR} }} ' + DEPTH_SHC), [])
    expect('fn 両枝CLEAR; 合流後if内DEPTH 受理',
           fn(BOTH + f'if (true) {{ {DEPTH_SHC} }}'), [])
    expect('fn 両枝CLEAR; 合流後else内DEPTH 受理',
           fn(BOTH + 'if (true) { var a: int = 1; } else { '
              + DEPTH_SHC + ' }'), [])
    expect('fn while内両枝CLEAR; DEPTH 受理',
           fn('var i: int = 0; while (i < 2) { ' + BOTH
              + DEPTH_SHC + ' i = i + 1; }'), [])
    expect('fn 両枝CLEAR; DEPTH点0 受理',
           fn(BOTH + asm('DEPTH[]; MDAP[0];')), [])
    expect('fn 両枝CLEAR; DEPTHゾーン0 受理',
           fn(BOTH + asm('DEPTH[]; SZP1[];')), [])
    expect('fn 両枝CLEAR; DEPTH CVT0 受理',
           fn(BOTH + asm('DEPTH[]; RCVT[]; POP[];')), [])
    expect('fn 両枝CLEAR; PUSH後DEPTH個数1 受理',
           fn(BOTH + asm('PUSHB[0] 9; DEPTH[]; SLOOP[];'
                         ' PUSHB[0] 0; SHP[1]; POP[];')), [])
    expect('fn 両枝CLEAR+後続均衡ブロック; DEPTH 受理',
           fn(f'if (true) {{ {CLEAR} {BALANCED} }} '
              f'else {{ {CLEAR} }} ' + DEPTH_SHC), [])
    expect('fn 入れ子両枝CLEAR+均衡; 外側合流DEPTH 受理',
           fn(f'if (true) {{ if (true) {{ {CLEAR} }} '
              f'else {{ {CLEAR} }} {BALANCED} }} '
              f'else {{ {CLEAR} }} ' + DEPTH_SHC), [])
    expect('fn 両枝CLEARを2回; DEPTH 受理',
           fn(BOTH + BOTH + DEPTH_SHC), [])
    expect('fn then CLEAR後return; 両枝合流DEPTH 受理',
           fn(f'if (true) {{ {CLEAR} return 1; }} '
              f'else {{ {CLEAR} }} ' + DEPTH_SHC), [])

    # --- 証明を切る形 (従来どおり既存診断) ---
    expect('fn thenのみCLEAR; DEPTH は TH108',
           fn(f'if (true) {{ {CLEAR} }} ' + DEPTH_SHC),
           ['TH108'])
    expect('fn elseのみCLEAR; DEPTH は TH108',
           fn('if (true) { var a: int = 1; } '
              f'else {{ {CLEAR} }} ' + DEPTH_SHC), ['TH108'])
    # compiler93 で全枝 CLEAR 形は受理されるため、境界は
    # 中間枝スカラー形へ寄せた (期待緩和ではない)。
    expect('fn else-if中間枝スカラー; DEPTH は TH108',
           fn(f'if (true) {{ {CLEAR} }} '
              'else if (true) { var a: int = 1; } '
              f'else {{ {CLEAR} }} ' + DEPTH_SHC),
           ['TH108'])
    expect('fn else-if外側thenスカラー; DEPTH は TH108',
           fn('if (true) { var a: int = 1; } '
              f'else if (true) {{ {CLEAR} }} '
              f'else {{ {CLEAR} }} ' + DEPTH_SHC), ['TH108'])
    # 入れ子合流のみ腕は compiler94 で受理へ移ったため、
    # 内側スカラー枝の境界へ寄せる (期待緩和ではない)。
    expect('fn 入れ子内側スカラー; 外側合流DEPTH は TH108',
           fn('if (true) { if (true) { var a: int = 1; } '
              f'else {{ {CLEAR} }} }} else {{ {CLEAR} }} '
              + DEPTH_SHC), ['TH108'])
    expect('fn 両枝CLEAR; gap asm呼出; DEPTH は TH108',
           fn(BOTH + 'var y: int = h(); ' + DEPTH_SHC),
           ['TH108'])
    expect('fn then尾asm呼出; 両枝CLEAR; DEPTH は TH108',
           fn(f'if (true) {{ {CLEAR} var a: int = h(); }} '
              f'else {{ {CLEAR} }} ' + DEPTH_SHC), ['TH108'])
    expect('fn else尾asm呼出; 両枝CLEAR; DEPTH は TH108',
           fn(f'if (true) {{ {CLEAR} }} '
              f'else {{ {CLEAR} var a: int = h(); }} '
              + DEPTH_SHC), ['TH108'])
    # 腕内 CLEAR 後の入れ子 no-else 均衡形は compiler95 で
    # 受理へ移ったため、入れ子ヘッダ asm 呼出の境界へ
    # 寄せる (期待緩和ではない)。
    expect('fn then証明後入れ子asmヘッダ呼出; DEPTH は TH108',
           fn(f'if (true) {{ {CLEAR} if (h() == 1) '
              f'{{ {BALANCED} }} }} else {{ {CLEAR} }} '
              + DEPTH_SHC), ['TH108'])
    expect('fn else証明後入れ子asmヘッダ呼出; DEPTH は TH108',
           fn(f'if (true) {{ {CLEAR} }} else {{ {CLEAR} '
              f'if (h() == 1) {{ {BALANCED} }} }} '
              + DEPTH_SHC), ['TH108'])
    expect('fn 両枝CLEAR; while内DEPTH は TH108',
           fn(BOTH + 'var i: int = 0; while (i < 2) { '
              + DEPTH_SHC + ' i = i + 1; }'), ['TH108'])
    expect('fn for内両枝CLEAR; ループ後DEPTH は TH108',
           fn('for (var i: int = 0; i < 2; i = i + 1) { '
              + BOTH + '} ' + DEPTH_SHC), ['TH108'])
    expect('fn 両枝CLEAR; gap未定義呼出; DEPTH は TH057',
           fn(BOTH + 'var y: int = nosuch(); ' + DEPTH_SHC),
           ['TH057'])
    expect('fn 両枝CLEAR; gapシャドウ呼出; DEPTH は TH011',
           fn('var g: int = 1; ' + BOTH
              + 'var y: int = g(); ' + DEPTH_SHC), ['TH011'])
    expect('fn 両枝CLEAR; DEPTH+1輪郭1 は TH108',
           fn(BOTH + asm('DEPTH[]; PUSHB[0] 1; ADD[];'
                         ' SHC[0];')), ['TH108'])
    expect('fn 両枝CLEAR; DEPTH+8点8 は TH025',
           fn(BOTH + asm('DEPTH[]; PUSHB[0] 8; ADD[];'
                         ' MDAP[0];')), ['TH025'])
    expect('fn then CLEAR+SRP2=100; DEPTH SHC は TH025',
           fn('if (true) { '
              + asm('CLEAR[]; PUSHB[0] 100; SRP2[];')
              + f' }} else {{ {CLEAR} }} ' + DEPTH_SHC),
           ['TH025'])

    # --- Modify keep-append 相当 (入口深度未証明) ---
    expect('keep-append glyph両枝CLEAR; DEPTH 受理',
           f'glyph("A") {{ {BOTH} {DEPTH_SHC} {ALIGN} }}',
           [], KEEP_APPEND)
    expect('keep-append prep両枝CLEAR; DEPTHゾーン0 受理',
           f'prep {{ {BOTH} {asm("DEPTH[]; SZP1[];")} }} '
           f'glyph("A") {{ {ALIGN} }}', [], KEEP_APPEND)
    expect('keep-append glyph片枝CLEAR; DEPTH は TH108',
           f'glyph("A") {{ if (true) {{ {CLEAR} }} '
           f'{DEPTH_SHC} {ALIGN} }}', ['TH108'], KEEP_APPEND)

    # --- 正常入力バイト不変 (是正前実測ハッシュ) ---
    for name, src, prefix in [
            ('Alignのみ', f'glyph("A") {{ {ALIGN} }}',
             '9d2643200f39f2b7'),
            ('fn 同一ブロックCLEAR後DEPTH',
             fn(asm('CLEAR[]; DEPTH[]; SHC[0];'), extra=''),
             'b82e5249674752dc'),
            ('fn gapスカラーDEPTH (既存受理)',
             fn(CLEAR + ' var y: int = 3; ' + DEPTH_SHC,
                extra=''),
             '13540a64940ca535'),
            ('fn gap asm-free呼出 DEPTHなし (通常入力)',
             fn('var y: int = g();', extra=G),
             'ae201adb6caab22e'),
            # 両枝合流で受理される形 (是正後実測で固定)。
            ('fn 両枝CLEAR; DEPTH',
             fn(BOTH + DEPTH_SHC, extra=G),
             'b49cfa67631a7153'),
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
