#!/usr/bin/env python3
"""compiler96 系統B: 直前の合流だけで証明される入口証明への
DEPTH 正確値証明の引き継ぎ。

対象は compiler95 残FAIL「直前の合流だけで証明される入口
証明」である。実測 (是正前): fn 内 (式呼出、呼出時深度2) で
`if { CLEAR } else { CLEAR } if { BAL } else { var a: int = 1; }`
の後の別ブロック `asm { DEPTH[]; SHC[0]; }` は、全経路が
正確値を保っていても TH108 だった (文の入口証明は直前の直接
正確値・均衡ブロックか外側腕の入口証明の運搬だけで、直前の
合流が証明した正確値は数えていなかった)。合流前 CLEAR +
CLEAR/スカラー合流の後の BAL/スカラー、3合流の連鎖、
合流後の no-else、腕内の合流連鎖でも同じだった。安全側
過剰拒否である。安全側でない既存受理は候補実測で無かった
(漏れる腕は TH115、範囲外は既存診断)。

是正は文の入口証明への直前合流の追加である: 同じ構造階層の
直前の if/else 文 (else-if 連鎖含む) の合流が再帰的に正確値
を証明し (その文自身の入口証明も同じ方法で得るため合流は
連鎖する)、合流と文の間に asm ブロックが無く gap が中立
(推移的 asm-free でない通常呼出が無い) 場合に、文の入口は
証明済みとする。直前合流が証明しない形 (入口証明の無い
BAL/スカラー合流、スカラー腕の前の asm 呼出ヘッダ)、
非中立 gap、合流と文の間の asm ブロック、while/for や
when/stab/compose 内の合流、外側構造の入口だけから証明
される形は従来どおり区間 [追跡深度, 未証明] で既存診断
TH108/TH025/TH109/TH105/TH115 (新規診断なし) のまま。
範囲外参照 (DEPTH+1 輪郭1、DEPTH+8 点8) も既存診断の
ままである。return/break/continue のみの腕、外側構造入口
のみ、スカラー腕内入れ子均衡ブロック、while/for 合流への
引き継ぎ、呼出箇所深度集合の証明・保持部残余の証明・
入口 RP 未知・区間証明できない形は残FAILとして継続する。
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
M_CLEAR = f'if (true) {{ {CLEAR} }} else {{ {CLEAR} }}'
M_BAL = f'if (true) {{ {BAL} }} else {{ {SCALAR} }}'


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
    # --- 直前合流の入口証明で受理される形 (是正前は全て
    #     TH108 の過剰拒否) ---
    expect('fn 直前合流CLEAR/CLEAR後BAL/スカラー; DEPTH 受理',
           fn(f'{M_CLEAR} {M_BAL} ' + DEPTH_SHC), [])
    expect('fn 合流前CLEAR 介在合流CLEAR/スカラー後BAL/スカラー; 受理',
           fn(f'{CLEAR} if (true) {{ {CLEAR} }} '
              f'else {{ {SCALAR} }} {M_BAL} '
              + DEPTH_SHC), [])
    expect('fn 合流3連鎖 CLEAR/CLEAR→BAL/スカラー→スカラー/BAL; 受理',
           fn(f'{M_CLEAR} {M_BAL} '
              f'if (true) {{ {SCALAR} }} '
              f'else {{ {BAL} }} ' + DEPTH_SHC), [])
    expect('fn 合流4連鎖; DEPTH 受理',
           fn(f'{M_CLEAR} {M_BAL} {M_BAL} '
              f'if (true) {{ {SCALAR} }} '
              f'else {{ {BAL} }} ' + DEPTH_SHC), [])
    expect('fn 直前合流後no-else BAL; DEPTH 受理',
           fn(f'{M_CLEAR} if (true) {{ {BAL} }} '
              + DEPTH_SHC), [])
    expect('fn 直前合流後no-else CLEAR; DEPTH 受理',
           fn(f'{M_CLEAR} if (true) {{ {CLEAR} }} '
              + DEPTH_SHC), [])
    expect('fn 直前連鎖合流CLEAR/スカラー/CLEAR後BAL/スカラー; 受理',
           fn(f'{CLEAR} if (true) {{ {CLEAR} }} '
              f'else if (true) {{ {SCALAR} }} '
              f'else {{ {CLEAR} }} {M_BAL} '
              + DEPTH_SHC), [])
    expect('fn 直前合流後連鎖スカラー腕; DEPTH 受理',
           fn(f'{M_CLEAR} if (true) {{ {BAL} }} '
              f'else if (true) {{ {SCALAR} }} '
              f'else {{ {CLEAR} }} ' + DEPTH_SHC), [])
    expect('fn 直前no-else BAL合流(合流前CLEAR)後BAL/スカラー; 受理',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'{M_BAL} ' + DEPTH_SHC), [])
    expect('fn 直前入れ子合流腕後BAL/スカラー; DEPTH 受理',
           fn(f'if (true) {{ {CLEAR} }} else {{ '
              f'if (true) {{ {CLEAR} }} '
              f'else {{ {CLEAR} }} }} {M_BAL} '
              + DEPTH_SHC), [])
    expect('fn 直前合流後gap asm-free呼出BAL/スカラー; 受理',
           fn(f'{M_CLEAR} var y: int = g(); {M_BAL} '
              + DEPTH_SHC), [])
    expect('fn 直前合流後gapスカラーBAL/スカラー; 受理',
           fn(f'{M_CLEAR} var y: int = 3; {M_BAL} '
              + DEPTH_SHC), [])
    expect('fn 直前合流後ヘッダasm-free呼出BAL/スカラー; 受理',
           fn(f'{M_CLEAR} if (g() == 1) {{ {BAL} }} '
              f'else {{ {SCALAR} }} ' + DEPTH_SHC), [])
    expect('fn 腕内合流連鎖+else CLEAR; DEPTH 受理',
           fn(f'if (true) {{ {M_CLEAR} {M_BAL} }} '
              f'else {{ {CLEAR} }} ' + DEPTH_SHC), [])
    expect('fn else腕内合流連鎖; DEPTH 受理',
           fn(f'if (true) {{ {CLEAR} }} '
              f'else {{ {M_CLEAR} {M_BAL} }} '
              + DEPTH_SHC), [])
    expect('fn 合流前CLEAR then腕内合流連鎖+elseスカラー; 受理',
           fn(f'{CLEAR} if (true) {{ {M_CLEAR} {M_BAL} }} '
              'else { var b: int = 2; } ' + DEPTH_SHC), [])
    expect('fn ループ内合流連鎖; DEPTH 受理',
           fn(f'var i: int = 0; while (i < 2) {{ '
              f'{M_CLEAR} {M_BAL} {DEPTH_SHC} '
              'i = i + 1; }'), [])
    expect('fn 合流連鎖後if腕内DEPTH 受理',
           fn(f'{M_CLEAR} {M_BAL} '
              f'if (true) {{ {DEPTH_SHC} }} '
              'else { var b: int = 2; }'), [])
    expect('fn 合流連鎖後DEPTH点0 受理',
           fn(f'{M_CLEAR} {M_BAL} '
              + asm('DEPTH[]; MDAP[0];')), [])
    expect('fn 合流連鎖後DEPTHゾーン0 受理',
           fn(f'{M_CLEAR} {M_BAL} '
              + asm('DEPTH[]; SZP1[];')), [])
    expect('fn 合流連鎖後DEPTH CVT0 受理',
           fn(f'{M_CLEAR} {M_BAL} '
              + asm('DEPTH[]; RCVT[]; POP[];')), [])

    # --- 証明を切る形 (従来どおり既存診断) ---
    expect('fn 直前合流BAL/スカラー入口証明なし後BAL/スカラー; TH108',
           fn(f'{M_BAL} {M_BAL} ' + DEPTH_SHC), ['TH108'])
    expect('fn 直前合流ヘッダasm呼出CLEAR/スカラー後BAL/スカラー; TH108',
           fn(f'{CLEAR} if (h() == 1) {{ {CLEAR} }} '
              f'else {{ {SCALAR} }} {M_BAL} '
              + DEPTH_SHC), ['TH108'])
    expect('fn 合流間gap asm呼出; TH108',
           fn(f'{M_CLEAR} var y: int = h(); {M_BAL} '
              + DEPTH_SHC), ['TH108'])
    expect('fn 直前合流後ヘッダasm呼出BAL/スカラー; TH108',
           fn(f'{M_CLEAR} if (h() == 1) {{ {BAL} }} '
              f'else {{ {SCALAR} }} ' + DEPTH_SHC),
           ['TH108'])
    expect('fn 直前合流後スカラー腕asm呼出; TH108',
           fn(f'{M_CLEAR} if (true) {{ {BAL} }} '
              'else { var a: int = h(); } '
              + DEPTH_SHC), ['TH108'])
    expect('fn 介在asmヘッダBAL/スカラー合流; TH108',
           fn(f'{M_CLEAR} if (h() == 1) {{ {BAL} }} '
              f'else {{ {SCALAR} }} {M_BAL} '
              + DEPTH_SHC), ['TH108'])
    expect('fn 直前合流while内・文はループ後; TH108',
           fn(f'var i: int = 0; while (i < 2) {{ '
              f'{M_CLEAR} i = i + 1; }} {M_BAL} '
              + DEPTH_SHC), ['TH108'])
    expect('fn 合流連鎖後while内DEPTH; TH108',
           fn(f'{M_CLEAR} {M_BAL} '
              'var i: int = 0; while (i < 2) { '
              + DEPTH_SHC + ' i = i + 1; }'), ['TH108'])
    expect('fn 直前no-else CLEAR入口証明なし後BAL/スカラー; TH108',
           fn(f'if (true) {{ {CLEAR} }} {M_BAL} '
              + DEPTH_SHC), ['TH108'])
    expect('fn 直前no-else BAL入口証明なし後BAL/スカラー; TH108',
           fn(f'if (true) {{ {BAL} }} {M_BAL} '
              + DEPTH_SHC), ['TH108'])
    expect('fn 直前合流BAL/スカラー入口証明なし後no-else BAL; TH108',
           fn(f'{M_BAL} if (true) {{ {BAL} }} '
              + DEPTH_SHC), ['TH108'])
    expect('fn 腕内直前合流・外側他腕スカラー後BAL/スカラー; TH108',
           fn(f'if (true) {{ {M_CLEAR} }} '
              f'else {{ {SCALAR} }} {M_BAL} '
              + DEPTH_SHC), ['TH108'])
    # 直前合流 CLEAR/return は compiler97 で受理へ移った
    # ため、直前合流スカラー/return (証明なし) の境界へ
    # 寄せる (期待緩和ではない)。
    expect('fn 直前合流スカラー/return後BAL/スカラー; TH108',
           fn(f'if (true) {{ {SCALAR} }} '
              f'else {{ return 1; }} {M_BAL} '
              + DEPTH_SHC), ['TH108'])
    expect('fn 合流前CLEAR 外側腕内入れ子BAL/スカラーDEPTH; TH108 (残FAIL)',
           fn(f'{CLEAR} if (true) {{ if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} }} {DEPTH_SHC} }} '
              'else { var b: int = 2; }'), ['TH108'])
    expect('fn 合流前CLEAR スカラー腕入れ子no-else BAL; TH108 (残FAIL)',
           fn(f'{CLEAR} if (true) {{ {BAL} }} '
              f'else {{ {SCALAR} if (true) {{ {BAL} }} }} '
              + DEPTH_SHC), ['TH108'])
    expect('fn 合流間gap未定義呼出; TH057',
           fn(f'{M_CLEAR} var y: int = nosuch(); '
              f'{M_BAL} ' + DEPTH_SHC), ['TH057'])
    expect('fn 合流間gapシャドウ呼出; TH011',
           fn(f'var g: int = 1; {M_CLEAR} '
              f'var y: int = g(); {M_BAL} '
              + DEPTH_SHC), ['TH011'])
    expect('fn 直前合流CLEAR/漏れ腕後BAL/スカラー; TH115',
           fn(f'if (true) {{ {CLEAR} }} '
              f'else {{ {LEAK} }} {M_BAL} '
              + DEPTH_SHC), ['TH115'])
    expect('fn 合流連鎖後DEPTH+1輪郭1; TH108',
           fn(f'{M_CLEAR} {M_BAL} '
              + asm('DEPTH[]; PUSHB[0] 1; ADD[]; SHC[0];')),
           ['TH108'])
    expect('fn 合流連鎖後DEPTH+8点8; TH025',
           fn(f'{M_CLEAR} {M_BAL} '
              + asm('DEPTH[]; PUSHB[0] 8; ADD[]; MDAP[0];')),
           ['TH025'])

    # --- Modify keep-append 相当 (入口深度未証明) ---
    expect('keep-append glyph 合流連鎖; DEPTH 受理',
           glyph(f'{M_CLEAR} {M_BAL} ' + DEPTH_SHC),
           [], KEEP_APPEND)
    expect('keep-append prep 合流連鎖; DEPTHゾーン 受理',
           f'prep {{ {M_CLEAR} {M_BAL} '
           f'{asm("DEPTH[]; SZP1[];")} }} '
           f'glyph("A") {{ {ALIGN} }}', [], KEEP_APPEND)
    expect('keep-append glyph 直前合流入口証明なし; TH108',
           glyph(f'{M_BAL} {M_BAL} ' + DEPTH_SHC),
           ['TH108'], KEEP_APPEND)

    # --- 正常入力バイト不変 (是正前実測ハッシュ) ---
    for name, src, prefix in [
            ('Alignのみ', glyph(''), '9d2643200f39f2b7'),
            ('fn 合流連鎖 DEPTHなし (通常入力)',
             fn(f'{M_CLEAR} {M_BAL}', extra=G),
             'a4ebab75801d606b'),
            ('fn 両枝CLEAR; DEPTH (compiler92受理)',
             fn(f'{M_CLEAR} ' + DEPTH_SHC, extra=G),
             'b49cfa67631a7153'),
            ('fn 合流前CLEAR BAL/スカラー; DEPTH '
             '(compiler95受理)',
             fn(f'{CLEAR} {M_BAL} ' + DEPTH_SHC, extra=G),
             '7b3011fc5b547583'),
            ('fn CLEAR/return DEPTHなし (通常入力)',
             fn(f'if (true) {{ {CLEAR} }} '
                'else { return 1; }', extra=G),
             '0acc81d3ed7bd2b5'),
            # 直前合流で受理される形 (是正後実測で固定)。
            ('fn 合流連鎖; DEPTH',
             fn(f'{M_CLEAR} {M_BAL} ' + DEPTH_SHC,
                extra=G),
             '3edb903de575027c'),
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
