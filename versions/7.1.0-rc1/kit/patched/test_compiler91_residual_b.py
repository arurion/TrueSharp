#!/usr/bin/env python3
"""compiler91 系統B: 先行ブロックの CLEAR による DEPTH
正確値証明の、gap の推移的 asm-free 呼出越しの引き継ぎ。

対象は compiler90 統合報告の残FAIL「呼出箇所深度集合や
保持部残余の証明による DEPTH 正確値・区間証明できない
形の過剰拒否」のうち、compiler90 が残した「gap に通常
呼出がある形への引き継ぎ」の証明可能な部分である。
実測 (是正前): fn 内 (式呼出、呼出時深度2) で
`asm { CLEAR[]; } var y: int = g(); asm { DEPTH[]; SHC[0]; }`
は、g が asm を含まず asm を呼ぶ fn も呼ばない
(推移的 asm-free) 場合でも TH108 だった。文呼出・
推移的 asm-free・入れ子引数・短絡・while 条件/本体・
if ヘッダ、点/ゾーン/CVT/個数参照、Modify keep-append
相当の glyph/prep でも同じだった。推移的 asm-free な
被呼出先は生成スカラーコードのみで、呼出/復帰は
深度中立である (gap のスカラー文と同じ不変条件。
復帰しない経路は後続ブロックへ到達しない) ため、
CLEAR が戻した物理深度は保たれる安全側過剰拒否である。

是正は、gap の通常呼出 (メソッド呼出でない ident+'(')
のうち、宣言済み fn であって asm_fns 閉包 (asm を含む
fn と、それを直接・推移的に呼ぶ fn) に入らないもの
だけを深度中立として引き継ぎを許すことである。
asm を含む/呼ぶ被呼出先、宣言済みでない名前 (保持
Modify fpgm fn・組み込み・未定義・シャドウ) は従来
どおり証明を切り、既存診断 TH108/TH025/TH109/
TH105/TH115 (新規診断なし) のまま。構造を出る形・
while/for へ入る形・両枝 CLEAR 後に if を出る形・
呼出箇所深度集合の証明・保持部残余の証明は残FAIL
として継続する。正常入力の生成バイトは不変である。
失敗は FAIL 明示・非0終了。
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


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def asm(body: str) -> str:
    return f'unsafe(AllowStackGlitch) {{ asm {{ {body} }} }}'


CLEAR = asm('CLEAR[];')
DEPTH_SHC = asm('DEPTH[]; SHC[0];')


def fn(body: str, call: str = 'var x: int = 1 + 2 + f();',
       extra: str = G) -> str:
    return (f'fpgm {{ {extra} fn f() -> int {{ {body} '
            f'return 0; }} }} glyph("A") {{ compute '
            f'{{ {call} }} {ALIGN} }}')


def expect(name, src, codes, entry=None):
    if entry is not None:
        r = fullpath.Compiler(src, entry_states=entry).compile()
    else:
        r = fullpath.compile_source(src)
    ok = r.codes == codes and bool(r.font_bytes) == (not codes)
    check(name, ok, f"({r.codes})")
    return r


def main() -> int:
    # --- gap asm-free 呼出越しで受理される形 (是正前は
    #     全て TH108 等の過剰拒否) ---
    expect('fn CLEAR; gap asm-free式呼出; DEPTH輪郭0 受理',
           fn(CLEAR + ' var y: int = g(); ' + DEPTH_SHC), [])
    expect('fn CLEAR; gap asm-free文呼出; DEPTH 受理',
           fn(CLEAR + ' g(); ' + DEPTH_SHC), [])
    expect('fn CLEAR; gap 推移的asm-free呼出; DEPTH 受理',
           fn(CLEAR + ' var y: int = g(); ' + DEPTH_SHC,
              extra='fn h() -> int { return 1; } '
                    'fn g() -> int { return h(); }'), [])
    expect('fn CLEAR; gap 相互asm-free呼出; DEPTH 受理',
           fn(CLEAR + ' var y: int = g(); ' + DEPTH_SHC,
              extra='fn g() -> int { return h(); } '
                    'fn h() -> int { return 1; }'), [])
    expect('fn CLEAR; gap 入れ子引数asm-free; DEPTH 受理',
           fn(CLEAR + ' var y: int = g(h()); ' + DEPTH_SHC,
              extra='fn h() -> int { return 1; } '
                    'fn g(n: int) -> int { return n; }'), [])
    expect('fn CLEAR; gap 短絡asm-free呼出; DEPTH 受理',
           fn(CLEAR + ' var y: bool = true || g() == 1; '
              + DEPTH_SHC), [])
    expect('fn CLEAR; gap while条件/本体asm-free; DEPTH 受理',
           fn(CLEAR + ' var i: int = 0; while (g() > i) '
              '{ i = i + g(); } ' + DEPTH_SHC,
              extra='fn g() -> int { return 2; }'), [])
    expect('fn CLEAR; ifヘッダasm-free呼出; DEPTHを枝内 受理',
           fn(CLEAR + ' if (g() == 1) { ' + DEPTH_SHC + ' }'),
           [])
    expect('fn CLEAR; gap asm-free; DEPTH点0 受理',
           fn(CLEAR + ' var y: int = g(); '
              + asm('DEPTH[]; MDAP[0];')), [])
    expect('fn CLEAR; gap asm-free; DEPTHゾーン0 受理',
           fn(CLEAR + ' var y: int = g(); '
              + asm('DEPTH[]; SZP1[];')), [])
    expect('fn CLEAR; gap asm-free; DEPTH CVT0 受理',
           fn(CLEAR + ' var y: int = g(); '
              + asm('DEPTH[]; RCVT[]; POP[];')), [])
    expect('fn CLEAR; gap asm-free; PUSH後DEPTH個数1 受理',
           fn(CLEAR + ' var y: int = g(); '
              + asm('PUSHB[0] 9; DEPTH[]; SLOOP[];'
                    ' PUSHB[0] 0; SHP[1]; POP[];')), [])
    expect('fn CLEAR; gap asm-free除算含む; DEPTH 受理',
           fn(CLEAR + ' var y: int = g(); ' + DEPTH_SHC,
              extra='fn g() -> int { var a: int = 10 / 3; '
                    'return a; }'), [])

    # --- 証明を切る形 (従来どおり既存診断) ---
    expect('fn CLEAR; gap asm含む呼出; DEPTH は TH108',
           fn(CLEAR + ' var y: int = g(); ' + DEPTH_SHC,
              extra='fn g() -> int { '
                    + asm('PUSHB[0] 0; POP[];')
                    + ' return 1; }'), ['TH108'])
    expect('fn CLEAR; gap 推移的asm呼出; DEPTH は TH108',
           fn(CLEAR + ' var y: int = g(); ' + DEPTH_SHC,
              extra='fn h() -> int { '
                    + asm('PUSHB[0] 0; POP[];')
                    + ' return 1; } '
                    'fn g() -> int { return h(); }'),
           ['TH108'])
    expect('fn CLEAR; gap asm CLEAR呼出; DEPTH は TH108',
           fn(CLEAR + ' var y: int = g(); ' + DEPTH_SHC,
              extra='fn g() -> int { ' + CLEAR
                    + ' return 1; }'), ['TH108'])
    expect('fn CLEAR; gap asm-free+asm混在; DEPTH は TH108',
           fn(CLEAR + ' var y: int = g() + h(); ' + DEPTH_SHC,
              extra=G + ' fn h() -> int { '
                    + asm('PUSHB[0] 0; POP[];')
                    + ' return 1; }'), ['TH108'])
    expect('fn CLEAR; gap 未定義呼出; DEPTH は TH057',
           fn(CLEAR + ' var y: int = nosuch(); ' + DEPTH_SHC,
              extra=''), ['TH057'])
    expect('fn CLEAR; gap シャドウ名呼出; DEPTH は TH011',
           fn(CLEAR + ' var g: int = 1; var y: int = g(); '
              + DEPTH_SHC), ['TH011'])
    expect('fn CLEARなし gap asm-free; DEPTH は TH108 (対照)',
           fn('var y: int = g(); ' + DEPTH_SHC), ['TH108'])
    expect('fn if内CLEAR; gap asm-free; 後DEPTH は TH108',
           fn('if (true) { ' + CLEAR + ' } var y: int = g(); '
              + DEPTH_SHC), ['TH108'])
    expect('fn CLEAR; gap asm-free; while内DEPTH は TH108',
           fn(CLEAR + ' var y: int = g(); var i: int = 0; '
              'while (i < 2) { ' + DEPTH_SHC
              + ' i = i + 1; }'), ['TH108'])
    # compiler92 で両枝 CLEAR 後の合流、compiler93 で
    # else-if 全枝 CLEAR 後の合流は受理されるように
    # なったため、境界は else-if 中間枝スカラーへ寄せた
    # (期待緩和ではない。全枝形の受理は
    # test_compiler93_residual_b.py で固定)。
    expect('fn else-if中間枝スカラー; 後DEPTH は TH108',
           fn('if (true) { ' + CLEAR
              + ' } else if (true) { var a: int = 1; } '
              'else { ' + CLEAR + ' } '
              + DEPTH_SHC), ['TH108'])
    expect('fn CLEAR; gap asm-free; DEPTH+1輪郭1 は TH108',
           fn(CLEAR + ' var y: int = g(); '
              + asm('DEPTH[]; PUSHB[0] 1; ADD[]; SHC[0];')),
           ['TH108'])
    expect('fn CLEAR; gap asm-free; DEPTH+8点8 は TH025',
           fn(CLEAR + ' var y: int = g(); '
              + asm('DEPTH[]; PUSHB[0] 8; ADD[]; MDAP[0];')),
           ['TH025'])

    # --- Modify keep-append 相当 (入口深度未証明) ---
    expect('keep-append glyph CLEAR; gap asm-free; DEPTH 受理',
           f'fpgm {{ {G} }} glyph("A") {{ {CLEAR} '
           f'compute {{ var y: int = g(); }} {DEPTH_SHC} '
           f'{ALIGN} }}', [], KEEP_APPEND)
    expect('keep-append prep CLEAR; gap asm-free; DEPTHゾーン0 受理',
           f'fpgm {{ {G} }} prep {{ {CLEAR} '
           'var y: int = g(); ' + asm('DEPTH[]; SZP1[];')
           + f' }} glyph("A") {{ {ALIGN} }}',
           [], KEEP_APPEND)
    expect('keep-append glyph CLEAR; gap asm含む; DEPTH は TH108',
           'fpgm { fn g() -> int { '
           + asm('PUSHB[0] 0; POP[];')
           + f' return 1; }} }} glyph("A") {{ {CLEAR} '
           f'compute {{ var y: int = g(); }} {DEPTH_SHC} '
           f'{ALIGN} }}', ['TH108'], KEEP_APPEND)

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
             fn('var y: int = g();'),
             'ae201adb6caab22e'),
            # 引き継ぎで受理される形 (是正後実測で固定)。
            ('fn CLEAR; gap asm-free; DEPTH',
             fn(CLEAR + ' var y: int = g(); ' + DEPTH_SHC),
             '89d8f1051c29c0d1'),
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
