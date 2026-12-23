#!/usr/bin/env python3
"""compiler90 系統B: 先行ブロックの CLEAR による DEPTH
正確値証明の後続ブロックへの引き継ぎ。

対象は compiler89 統合報告の残FAIL「呼出箇所深度集合や
保持部残余の証明による DEPTH 正確値・区間証明できない
形の過剰拒否」のうち、compiler84 が残した「先行ブロック
の CLEAR を後続ブロックへ引き継ぐ形」である。実測
(是正前): fn 内 (式呼出、呼出時深度2) で
`asm { CLEAR[]; } asm { DEPTH[]; SHC[0]; }` は TH108、
点は TH025、ゾーンは TH109、CVT は TH105、個数は TH115
だった。CLEAR が物理深度を追跡残余へ戻し、ブロック間の
スカラーストリームは深度中立であるため、実行時 DEPTH は
正確に証明できる安全側過剰拒否である。同一ブロック内の
CLEAR 後 DEPTH は compiler84 で既に受理されていた。

是正は、直前ブロックの出口深度が正確 (入口証明あり、
または全経路 CLEAR) で、スタック効果が証明済み・
アンダーフローなし・収支0であり、後続ブロックが同一
構造パスか if/else へ入るだけであり、ブロック間に
通常呼出 (メソッド呼出でない ident+'(') が無い場合に
限り、正確値証明を引き継ぐことである。構造を出る形
(if 内 CLEAR 後・while 内 CLEAR 後・then 内 CLEAR から
else) と while/for へ入る形、gap に通常呼出がある形は
従来どおり区間 [追跡深度, 未証明] で既存診断
(TH108/TH025/TH109/TH105/TH115、新規診断なし) のまま。
呼出箇所深度集合の証明 (文呼出のみの fn 等) と保持部
残余の証明は残FAILとして継続する。正常入力の生成
バイトは不変である (引き継ぎで受理される形のバイトは
同一ブロック形と一致するものを含む)。失敗は FAIL
明示・非0終了。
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


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def asm(body: str) -> str:
    return f'unsafe(AllowStackGlitch) {{ asm {{ {body} }} }}'


CLEAR = asm('CLEAR[];')
DEPTH_SHC = asm('DEPTH[]; SHC[0];')


def fn(body: str, call: str = 'var x: int = 1 + 2 + f();') -> str:
    return (f'fpgm {{ fn f() -> int {{ {body} return 0; }} }} '
            f'glyph("A") {{ compute {{ {call} }} {ALIGN} }}')


def expect(name, src, codes, entry=None):
    if entry is not None:
        r = fullpath.Compiler(src, entry_states=entry).compile()
    else:
        r = fullpath.compile_source(src)
    ok = r.codes == codes and bool(r.font_bytes) == (not codes)
    check(name, ok, f"({r.codes})")
    return r


def main() -> int:
    # --- 引き継ぎで受理される形 (是正前は全て過剰拒否) ---
    expect('fn CLEAR; DEPTH 輪郭0 受理 (式呼出)',
           fn(CLEAR + ' ' + DEPTH_SHC), [])
    expect('fn CLEAR; DEPTH 輪郭0 受理 (文呼出)',
           fn(CLEAR + ' ' + DEPTH_SHC, 'f();'), [])
    expect('fn CLEAR; gapスカラー; DEPTH 受理',
           fn(CLEAR + ' var y: int = 3; ' + DEPTH_SHC), [])
    expect('fn CLEAR; gap if/whileスカラー; DEPTH 受理',
           fn(CLEAR + ' var y: int = 0; if (y == 0) { y = 1; }'
              ' while (y < 2) { y = y + 1; } ' + DEPTH_SHC), [])
    expect('fn CLEAR; DEPTH 点0 受理',
           fn(CLEAR + ' ' + asm('DEPTH[]; MDAP[0];')), [])
    expect('fn CLEAR; DEPTH ゾーン0 受理',
           fn(CLEAR + ' ' + asm('DEPTH[]; SZP1[];')), [])
    expect('fn CLEAR; DEPTH CVT0 受理',
           fn(CLEAR + ' ' + asm('DEPTH[]; RCVT[]; POP[];')), [])
    expect('fn CLEAR; PUSH後DEPTH個数1 受理',
           fn(CLEAR + ' ' + asm('PUSHB[0] 9; DEPTH[]; SLOOP[];'
                                ' PUSHB[0] 0; SHP[1]; POP[];')),
           [])
    expect('fn CLEAR; DEPTH DELTAP個数0 受理',
           fn(CLEAR + ' ' + asm('DEPTH[]; DELTAP1[];')), [])
    expect('fn CLEAR; CINDEX添字DEPTH 受理',
           fn(CLEAR + ' ' + asm('PUSHB[0] 0; DEPTH[]; CINDEX[];'
                                ' SHC[0]; POP[];')), [])
    expect('fn CLEAR; MIN(DEPTH,1) 輪郭0 受理',
           fn(CLEAR + ' ' + asm('DEPTH[]; PUSHB[0] 1; MIN[];'
                                ' SHC[0];')), [])
    expect('fn BYTE形CLEAR; DEPTH 受理',
           fn(asm('BYTE 0x22;') + ' ' + DEPTH_SHC), [])
    expect('fn 両枝CLEARブロック; DEPTH 受理',
           fn(asm('PUSHB[0] 1; IF[]; CLEAR[]; ELSE[]; CLEAR[];'
                  ' EIF[];') + ' ' + DEPTH_SHC), [])
    expect('fn CLEAR; 中間ブロック; DEPTH 受理 (連鎖)',
           fn(CLEAR + ' ' + asm('PUSHB[0] 0; SRP1[];')
              + ' ' + DEPTH_SHC), [])
    expect('fn CLEAR; DEPTH SRP2; 次ブロックSHP 受理',
           fn(CLEAR + ' ' + asm('DEPTH[]; SRP2[];') + ' '
              + asm('PUSHB[0] 1; SLOOP[]; PUSHB[0] 0;'
                    ' SHP[0];')), [])

    # --- 構造パス境界 ---
    expect('fn CLEAR; DEPTHをif内 受理',
           fn(CLEAR + ' if (true) { ' + DEPTH_SHC + ' }'), [])
    expect('fn CLEAR; DEPTHをelse内 受理',
           fn(CLEAR + ' if (true) { var y: int = 1; } else { '
              + DEPTH_SHC + ' }'), [])
    expect('fn 同一if内 CLEAR; DEPTH 受理',
           fn('if (true) { ' + CLEAR + ' ' + DEPTH_SHC + ' }'),
           [])
    expect('fn 同一while内 CLEAR; DEPTH 受理',
           fn('var i: int = 0; while (i < 2) { ' + CLEAR + ' '
              + DEPTH_SHC + ' i = i + 1; }'), [])
    expect('fn 同一for内 CLEAR; DEPTH 受理',
           fn('for (var i: int = 0; i < 2; i = i + 1) { '
              + CLEAR + ' ' + DEPTH_SHC + ' }'), [])
    expect('fn if内CLEAR; 後DEPTH は TH108 (skip経路)',
           fn('if (true) { ' + CLEAR + ' } ' + DEPTH_SHC),
           ['TH108'])
    expect('fn then内CLEAR; else内DEPTH は TH108',
           fn('if (true) { ' + CLEAR + ' } else { '
              + DEPTH_SHC + ' }'), ['TH108'])
    expect('fn CLEAR; while内DEPTH は TH108 (2周目未証明)',
           fn(CLEAR + ' var i: int = 0; while (i < 2) { '
              + DEPTH_SHC + ' i = i + 1; }'), ['TH108'])
    expect('fn while内CLEAR; 後DEPTH は TH108 (0周経路)',
           fn('var i: int = 0; while (i < 2) { ' + CLEAR
              + ' i = i + 1; } ' + DEPTH_SHC), ['TH108'])
    expect('fn 片枝CLEARブロック; DEPTH は TH108',
           fn(asm('PUSHB[0] 1; IF[]; CLEAR[]; EIF[];')
              + ' ' + DEPTH_SHC), ['TH108'])

    # --- gap・直前ブロック境界 ---
    # compiler91 追随: gap の推移的 asm-free 呼出は深度
    # 中立として引き継ぐようになった (閉じた対象そのもの。
    # test_compiler91_residual_b.py で固定) ため、ここでは
    # asm を含む被呼出先で証明を切る境界を維持する。
    expect('fn CLEAR; gap asm含む通常呼出; DEPTH は TH108',
           'fpgm { fn g() -> int { '
           + asm('PUSHB[0] 0; POP[];') + ' return 1; } '
           'fn f() -> int { ' + CLEAR
           + ' var y: int = g(); ' + DEPTH_SHC
           + ' return 0; } } glyph("A") { compute '
           '{ var x: int = 1 + 2 + f(); } ' + ALIGN + ' }',
           ['TH108'])
    expect('fn CLEAR; gap asm含む短絡呼出; DEPTH は TH108',
           'fpgm { fn g() -> int { '
           + asm('PUSHB[0] 0; POP[];') + ' return 1; } '
           'fn f() -> int { ' + CLEAR
           + ' var y: bool = true || g() == 1; ' + DEPTH_SHC
           + ' return 0; } } glyph("A") { compute '
           '{ var x: int = 1 + 2 + f(); } ' + ALIGN + ' }',
           ['TH108'])
    expect('fn CLEARなし DEPTH は TH108 (対照)',
           fn(DEPTH_SHC), ['TH108'])
    expect('fn CLEAR; DEPTH+1 輪郭1 は TH108 (範囲外維持)',
           fn(CLEAR + ' ' + asm('DEPTH[]; PUSHB[0] 1; ADD[];'
                                ' SHC[0];')), ['TH108'])
    expect('fn CLEAR; DEPTH+8 点8 は TH025 (範囲外維持)',
           fn(CLEAR + ' ' + asm('DEPTH[]; PUSHB[0] 8; ADD[];'
                                ' MDAP[0];')), ['TH025'])
    expect('fn CLEAR+CALLブロック; DEPTH は TH115',
           fn(asm('CLEAR[]; PUSHB[0] 0; CALL[];')
              + ' ' + DEPTH_SHC), ['TH115'])
    expect('fn CLEAR+PUSH漏れブロック; DEPTH は TH115',
           fn(asm('CLEAR[]; PUSHB[0] 0;') + ' ' + DEPTH_SHC),
           ['TH115'])

    # --- Modify keep-append 相当 (入口深度未証明) ---
    expect('keep-append glyph CLEAR; DEPTH 受理',
           f'glyph("A") {{ {CLEAR} {DEPTH_SHC} {ALIGN} }}',
           [], KEEP_APPEND)
    expect('keep-append glyph CLEAR; 幾何; DEPTH 受理',
           f'glyph("A") {{ {CLEAR} {ALIGN} {DEPTH_SHC} }}',
           [], KEEP_APPEND)
    expect('keep-append glyph DEPTHのみ は TH108',
           f'glyph("A") {{ {DEPTH_SHC} {ALIGN} }}',
           ['TH108'], KEEP_APPEND)
    expect('keep-append prep CLEAR; DEPTHゾーン0 受理',
           'prep { ' + CLEAR + ' '
           + asm('DEPTH[]; SZP1[];')
           + ' } glyph("A") { ' + ALIGN + ' }',
           [], KEEP_APPEND)

    # --- 正常入力バイト不変 (是正前実測ハッシュ) ---
    for name, src, prefix in [
            ('Alignのみ', f'glyph("A") {{ {ALIGN} }}',
             '9d2643200f39f2b7'),
            ('glyph DEPTH輪郭0',
             f'glyph("A") {{ {DEPTH_SHC} {ALIGN} }}',
             '29626ad42ba2f6b6'),
            ('fn 同一ブロックCLEAR後DEPTH',
             fn(asm('CLEAR[]; DEPTH[]; SHC[0];')),
             'b82e5249674752dc'),
            ('fn MIN(DEPTH,0)輪郭0',
             fn(asm('DEPTH[]; PUSHB[0] 0; MIN[]; SHC[0];')),
             'e410591a4d41bf3f'),
            # 引き継ぎで受理される形は同一ブロック形と
            # 生成バイトが一致する (是正後実測で固定)。
            ('fn 別ブロックCLEAR;DEPTH',
             fn(CLEAR + ' ' + DEPTH_SHC),
             'b82e5249674752dc'),
            ('fn 別ブロック両枝CLEAR;DEPTH',
             fn(asm('PUSHB[0] 1; IF[]; CLEAR[]; ELSE[];'
                    ' CLEAR[]; EIF[];') + ' ' + DEPTH_SHC),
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
