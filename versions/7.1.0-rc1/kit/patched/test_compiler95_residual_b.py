#!/usr/bin/env python3
"""compiler95 系統B: 合流前証明の asm ブロックの無い片枝・
最終 else 無しの skip 経路への DEPTH 正確値証明の引き継ぎ。

対象は compiler94 残FAIL「片枝に asm ブロックが無い形の
一部 (合流前 CLEAR + 片枝 CLEAR 等)」である。実測 (是正前):
fn 内 (式呼出、呼出時深度2) で合流前 CLEAR の後の
`if { BAL } else { var a: int = 1; }` の後の別ブロック
`asm { DEPTH[]; SHC[0]; }` は、全経路が正確値を保って
いても TH108 だった (スカラー腕に証明ブロックが無く、
compiler92-94 の腕証明は腕直下の正確値ブロックか入れ子
合流だけを数えていた)。スカラー/CLEAR・CLEAR/スカラー・
else-if 連鎖のスカラー腕・最終 else 無し (skip 経路)・
腕内 CLEAR 後の入れ子 BAL/スカラー合流・入れ子 no-else
均衡でも同じだった。安全側過剰拒否である。

是正は腕証明への入口証明の伝播である: 腕は、従来の直接
ブロック/入れ子合流に加え、入口が証明済みで asm ブロック
が全く無く腕全体が中立 (推移的 asm-free でない通常呼出が
無い) 場合にも正確値を証明する。文は全腕が証明し、最終
else が無い場合は入口証明と全ヘッダ中立で skip 経路も
証明する場合に合流で証明する。文の入口証明は、文と同じ
構造階層の直前の直接正確値・均衡ブロック (同一追跡残余、
間に asm ブロック無し、gap 中立)、または入れ子文では
外側腕の入口証明を中立で asm の無い腕接頭辞越しに運んだ
ものである。各腕の入口証明には、その腕へ到達する経路で
評価されるヘッダの中立性も要る (asm 呼出ヘッダの後の
スカラー腕は動いた深度を保つだけであり、後続ヘッダは
先行腕に影響しない)。合流前証明が無い形、非中立の
ヘッダ/gap/スカラー腕、証明ブロックと文の間の asm
ブロック、直前の合流だけで証明される形、外側構造の入口
から証明される形、ループへ入る形は従来どおり区間
[追跡深度, 未証明] で既存診断 TH108/TH025/TH109/
TH105/TH115 (新規診断なし) のまま。範囲外参照
(DEPTH+1 輪郭1、DEPTH+8 点8) も既存診断のままである。
return/break/continue のみの腕、呼出箇所深度集合の証明・
保持部残余の証明・入口 RP 未知・区間証明できない形は
残FAILとして継続する。正常入力の生成バイトは不変である。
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
    # --- 合流前証明で受理される形 (是正前は全て TH108 の
    #     過剰拒否) ---
    expect('fn 合流前CLEAR BAL/スカラー; DEPTH輪郭0 受理',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} }} ' + DEPTH_SHC), [])
    expect('fn 合流前CLEAR スカラー/CLEAR; DEPTH 受理',
           fn(f'{CLEAR} if (true) {{ {SCALAR} }} '
              f'else {{ {CLEAR} }} ' + DEPTH_SHC), [])
    expect('fn 合流前CLEAR CLEAR/スカラー; DEPTH 受理',
           fn(f'{CLEAR} if (true) {{ {CLEAR} }} '
              f'else {{ {SCALAR} }} ' + DEPTH_SHC), [])
    expect('fn 合流前CLEAR 連鎖BAL/スカラー/CLEAR; DEPTH 受理',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else if (true) {{ {SCALAR} }} '
              f'else {{ {CLEAR} }} ' + DEPTH_SHC), [])
    expect('fn 合流前CLEAR 連鎖スカラー/BAL/スカラー; 受理',
           fn(f'{CLEAR} if (true) {{ {SCALAR} }} '
              f'else if (true) {{ {BAL} }} '
              'else { var b: int = 2; } ' + DEPTH_SHC), [])
    expect('fn 合流前CLEAR no-else BAL; DEPTH 受理',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              + DEPTH_SHC), [])
    expect('fn 合流前CLEAR no-else CLEAR; DEPTH 受理',
           fn(f'{CLEAR} if (true) {{ {CLEAR} }} '
              + DEPTH_SHC), [])
    expect('fn 合流前CLEAR 連鎖no-else BAL/スカラー; 受理',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else if (true) {{ {SCALAR} }} '
              + DEPTH_SHC), [])
    expect('fn 合流前CLEAR 連鎖no-else スカラー/BAL; 受理',
           fn(f'{CLEAR} if (true) {{ {SCALAR} }} '
              f'else if (true) {{ {BAL} }} '
              + DEPTH_SHC), [])
    expect('fn 合流前CLEAR ヘッダasm-free呼出 BAL/スカラー; 受理',
           fn(f'{CLEAR} if (g() == 1) {{ {BAL} }} '
              f'else {{ {SCALAR} }} ' + DEPTH_SHC), [])
    expect('fn 合流前CLEAR スカラー/連鎖asm呼出CLEAR/CLEAR; 受理',
           fn(f'{CLEAR} if (true) {{ {SCALAR} }} '
              f'else if (h() == 1) {{ {CLEAR} }} '
              f'else {{ {CLEAR} }} ' + DEPTH_SHC), [])
    expect('fn 合流前CLEAR gap asm-free呼出 BAL/スカラー; 受理',
           fn(f'{CLEAR} var y: int = g(); '
              f'if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} }} ' + DEPTH_SHC), [])
    expect('fn 腕内CLEAR 入れ子BAL/スカラー+else CLEAR; 受理',
           fn(f'if (true) {{ {CLEAR} if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} }} }} else {{ {CLEAR} }} '
              + DEPTH_SHC), [])
    expect('fn 腕内CLEAR 入れ子no-else BAL+else CLEAR; 受理',
           fn(f'if (true) {{ {CLEAR} if (true) '
              f'{{ {BAL} }} }} else {{ {CLEAR} }} '
              + DEPTH_SHC), [])
    expect('fn else腕内CLEAR 入れ子BAL/スカラー; 受理',
           fn(f'if (true) {{ {CLEAR} }} else {{ {CLEAR} '
              f'if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} }} }} ' + DEPTH_SHC), [])
    expect('fn 合流前CLEAR 腕スカラー接頭辞入れ子BAL/スカラー; 受理',
           fn(f'{CLEAR} if (true) {{ {SCALAR} '
              f'if (true) {{ {BAL} }} '
              'else { var b: int = 2; } } '
              'else { var c: int = 3; } ' + DEPTH_SHC), [])
    expect('fn 合流前CLEAR 入れ子BAL/スカラー+外側スカラー; 受理',
           fn(f'{CLEAR} if (true) {{ if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} }} }} '
              'else { var b: int = 2; } ' + DEPTH_SHC), [])
    expect('fn 合流前CLEAR スカラー腕asm-free呼出; 受理',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              'else { var a: int = g(); } '
              + DEPTH_SHC), [])
    expect('fn 合流前CLEAR スカラー腕whileスカラー; 受理',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              'else { var i: int = 0; '
              'while (i < 2) { i = i + 1; } } '
              + DEPTH_SHC), [])
    expect('fn 合流前CLEAR スカラー腕return; 受理',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              'else { return 1; } ' + DEPTH_SHC), [])
    expect('fn 合流前CLEAR スカラー腕入れ子no-else CLEAR; 受理',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} if (true) {{ {CLEAR} }} }} '
              + DEPTH_SHC), [])
    expect('fn ループ内CLEAR BAL/スカラー; DEPTH 受理',
           fn(f'var i: int = 0; while (i < 2) {{ {CLEAR} '
              f'if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} }} {DEPTH_SHC} '
              'i = i + 1; }'), [])
    expect('fn 合流前CLEAR BAL/スカラー; gap asm-free; 受理',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} }} var y: int = g(); '
              + DEPTH_SHC), [])
    expect('fn 合流前CLEAR BAL/スカラー; 合流後else内DEPTH 受理',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} }} '
              'if (true) { var b: int = 2; } else { '
              + DEPTH_SHC + ' }'), [])
    expect('fn 合流前CLEAR BAL/スカラー; DEPTH点0 受理',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} }} '
              + asm('DEPTH[]; MDAP[0];')), [])
    expect('fn 合流前CLEAR BAL/スカラー; DEPTHゾーン0 受理',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} }} '
              + asm('DEPTH[]; SZP1[];')), [])
    expect('fn 合流前CLEAR BAL/スカラー; DEPTH CVT0 受理',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} }} '
              + asm('DEPTH[]; RCVT[]; POP[];')), [])

    # --- 証明を切る形 (従来どおり既存診断) ---
    expect('fn 合流前証明なし BAL/スカラー; DEPTH は TH108',
           fn(f'if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} }} ' + DEPTH_SHC),
           ['TH108'])
    expect('fn 合流前未証明BAL BAL/スカラー; DEPTH は TH108',
           fn(f'{BAL} if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} }} ' + DEPTH_SHC),
           ['TH108'])
    expect('fn 合流前CLEAR ヘッダasm呼出 BAL/スカラー; TH108',
           fn(f'{CLEAR} if (h() == 1) {{ {BAL} }} '
              f'else {{ {SCALAR} }} ' + DEPTH_SHC),
           ['TH108'])
    expect('fn 合流前CLEAR ヘッダasm呼出 CLEAR/スカラー; TH108',
           fn(f'{CLEAR} if (h() == 1) {{ {CLEAR} }} '
              f'else {{ {SCALAR} }} ' + DEPTH_SHC),
           ['TH108'])
    expect('fn 合流前CLEAR BAL/連鎖asm呼出スカラー/CLEAR; TH108',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else if (h() == 1) {{ {SCALAR} }} '
              f'else {{ {CLEAR} }} ' + DEPTH_SHC),
           ['TH108'])
    expect('fn 合流前CLEAR 連鎖no-elseヘッダasm呼出; TH108',
           fn(f'{CLEAR} if (h() == 1) {{ {BAL} }} '
              f'else if (true) {{ {SCALAR} }} '
              + DEPTH_SHC), ['TH108'])
    expect('fn 合流前CLEAR スカラー腕asm呼出; TH108',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              'else { var a: int = h(); } '
              + DEPTH_SHC), ['TH108'])
    expect('fn 合流前CLEAR gap asm呼出 BAL/スカラー; TH108',
           fn(f'{CLEAR} var y: int = h(); '
              f'if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} }} ' + DEPTH_SHC),
           ['TH108'])
    expect('fn 合流前CLEAR BAL尾asm呼出/スカラー; TH108',
           fn(f'{CLEAR} if (true) {{ {BAL} '
              'var a: int = h(); } '
              'else { var b: int = 1; } ' + DEPTH_SHC),
           ['TH108'])
    expect('fn 合流前CLEAR BAL/スカラー腕CLEAR尾asm呼出; TH108',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else {{ {CLEAR} var a: int = h(); }} '
              + DEPTH_SHC), ['TH108'])
    expect('fn 腕内CLEAR 入れ子BAL/スカラーasm呼出; TH108',
           fn(f'if (true) {{ {CLEAR} if (true) {{ {BAL} }} '
              'else { var a: int = h(); } } '
              f'else {{ {CLEAR} }} ' + DEPTH_SHC),
           ['TH108'])
    expect('fn 腕内CLEAR 入れ子ヘッダasm呼出no-else BAL; TH108',
           fn(f'if (true) {{ {CLEAR} if (h() == 1) '
              f'{{ {BAL} }} }} else {{ {CLEAR} }} '
              + DEPTH_SHC), ['TH108'])
    # compiler96 で介在合流・直前合流そのものは受理へ
    # 移ったため、合流間 gap asm 呼出・後段ヘッダ asm
    # 呼出の境界へ寄せた (期待緩和ではない。受理形は
    # test_compiler96_residual_b.py で固定済み)。
    expect('fn 合流前CLEAR 介在合流後gap asm呼出BAL/スカラー; TH108',
           fn(f'{CLEAR} if (true) {{ {CLEAR} }} '
              f'else {{ {SCALAR} }} var y: int = h(); '
              f'if (true) {{ {BAL} }} '
              'else { var b: int = 2; } ' + DEPTH_SHC),
           ['TH108'])
    expect('fn 直前合流CLEAR/CLEAR後ヘッダasm呼出BAL/スカラー; TH108',
           fn(f'if (true) {{ {CLEAR} }} '
              f'else {{ {CLEAR} }} '
              f'if (h() == 1) {{ {BAL} }} '
              f'else {{ {SCALAR} }} ' + DEPTH_SHC),
           ['TH108'])
    expect('fn 合流前CLEAR 外側腕内入れ子BAL/スカラーDEPTH; TH108 (残FAIL)',
           fn(f'{CLEAR} if (true) {{ if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} }} {DEPTH_SHC} }} '
              'else { var b: int = 2; }'), ['TH108'])
    expect('fn 合流前CLEAR while内BAL/スカラーDEPTH; TH108',
           fn(f'{CLEAR} var i: int = 0; while (i < 2) {{ '
              f'if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} }} {DEPTH_SHC} '
              'i = i + 1; }'), ['TH108'])
    expect('fn 合流前CLEAR BAL/スカラー; while内DEPTH は TH108',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} }} '
              'var i: int = 0; while (i < 2) { '
              + DEPTH_SHC + ' i = i + 1; }'), ['TH108'])
    expect('fn 合流前証明なし 連鎖no-else CLEAR/CLEAR; TH108',
           fn(f'if (true) {{ {CLEAR} }} '
              f'else if (true) {{ {CLEAR} }} '
              + DEPTH_SHC), ['TH108'])
    expect('fn 合流前CLEAR スカラー腕入れ子no-else BAL; TH108 (残FAIL)',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} if (true) {{ {BAL} }} }} '
              + DEPTH_SHC), ['TH108'])
    expect('fn 合流前CLEAR BAL/スカラー; gap asm呼出; TH108',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} }} var y: int = h(); '
              + DEPTH_SHC), ['TH108'])
    expect('fn 合流前CLEAR BAL/スカラー; スカラー腕未定義呼出; TH057',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              'else { var a: int = nosuch(); } '
              + DEPTH_SHC), ['TH057'])
    expect('fn 合流前CLEAR BAL/スカラー; スカラー腕シャドウ呼出; TH011',
           fn(f'var g: int = 1; {CLEAR} '
              f'if (true) {{ {BAL} }} '
              'else { var a: int = g(); } '
              + DEPTH_SHC), ['TH011'])
    expect('fn 合流前CLEAR BAL/スカラー; DEPTH+1輪郭1 は TH108',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} }} '
              + asm('DEPTH[]; PUSHB[0] 1; ADD[]; SHC[0];')),
           ['TH108'])
    expect('fn 合流前CLEAR BAL/スカラー; DEPTH+8点8 は TH025',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} }} '
              + asm('DEPTH[]; PUSHB[0] 8; ADD[]; MDAP[0];')),
           ['TH025'])

    # --- Modify keep-append 相当 (入口深度未証明) ---
    expect('keep-append glyph 合流前CLEAR BAL/スカラー; 受理',
           glyph(f'{CLEAR} if (true) {{ {BAL} }} '
                 f'else {{ {SCALAR} }} ' + DEPTH_SHC),
           [], KEEP_APPEND)
    expect('keep-append prep 合流前CLEAR スカラー/CLEAR; 受理',
           f'prep {{ {CLEAR} if (true) {{ {SCALAR} }} '
           f'else {{ {CLEAR} }} '
           f'{asm("DEPTH[]; SZP1[];")} }} '
           f'glyph("A") {{ {ALIGN} }}', [], KEEP_APPEND)
    expect('keep-append glyph 合流前証明なしスカラー/CLEAR; TH108',
           glyph(f'if (true) {{ {SCALAR} }} '
                 f'else {{ {CLEAR} }} ' + DEPTH_SHC),
           ['TH108'], KEEP_APPEND)

    # --- 正常入力バイト不変 (是正前実測ハッシュ) ---
    for name, src, prefix in [
            ('Alignのみ', glyph(''), '9d2643200f39f2b7'),
            ('fn 合流前CLEAR スカラー/スカラーDEPTH (既存受理)',
             fn(f'{CLEAR} if (true) {{ {SCALAR} }} '
                'else { var a: int = 2; } ' + DEPTH_SHC,
                extra=G),
             '9c618c4692706f1a'),
            ('fn 合流前CLEAR BAL/スカラー DEPTHなし (通常入力)',
             fn(f'{CLEAR} if (true) {{ {BAL} }} '
                f'else {{ {SCALAR} }}', extra=G),
             '01cb3e1dd90aacd0'),
            ('fn 両枝CLEAR; DEPTH (compiler92受理)',
             fn(f'if (true) {{ {CLEAR} }} '
                f'else {{ {CLEAR} }} ' + DEPTH_SHC,
                extra=G),
             'b49cfa67631a7153'),
            ('fn 入れ子else全枝CLEAR; DEPTH (compiler94受理)',
             fn(f'if (true) {{ {CLEAR} }} else {{ '
                f'if (true) {{ {CLEAR} }} '
                f'else {{ {CLEAR} }} }} ' + DEPTH_SHC,
                extra=G),
             '77e8d328f9b8137c'),
            # 合流前証明で受理される形 (是正後実測で固定)。
            ('fn 合流前CLEAR BAL/スカラー; DEPTH',
             fn(f'{CLEAR} if (true) {{ {BAL} }} '
                f'else {{ {SCALAR} }} ' + DEPTH_SHC,
                extra=G),
             '7b3011fc5b547583'),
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
