#!/usr/bin/env python3
"""compiler89 系統B: 複合グリフの展開後点数・輪郭数による
asm 参照証明。

対象は compiler88 統合報告の残FAIL「複合グリフの展開後
点数・輪郭数による asm 参照証明」である。実測 (是正前):
1輪郭4点の B を compose した A (展開後1輪郭4点、有効点
0〜7) で、グリフゾーンの点0・点7の SHP は TH025、輪郭0の
SHC は TH108 となり、2成分 (展開後2輪郭8点、有効点0〜11)
でも点11・輪郭1が同じく止まった。入れ子複合・複合から
呼ばれる関数の同形も同様だった。証明側が直接輪郭だけを
見ており、複合は直接輪郭なし (Modify 写像) として未証明
だったためである。幾何操作は複合で TH032 だが、asm は
複合グリフでも正当な形であり、comp-only は受理される。

是正は、compiler85 の maxp 平坦化 (飽和・メモ化 DAG 合計)
を共有し、複合グリフの点数・輪郭数を展開後合計で証明
することである。点は展開後点数+phantom 4点、輪郭は
展開後輪郭数で判定し、範囲外は既存 TH025/TH108 のまま
(新規診断コードなし)。成分の輪郭が証明できない形
(輪郭欠落・未宣言・循環) は従来どおり未証明として
TH025/TH108・TH028・TH026 が立つ。直接輪郭が展開後より
大きい形では展開後が優先するため、従来直接輪郭で通って
いた範囲外参照は止まる (計上強化方向のみ)。正常入力の
生成バイトは不変である。

残FAIL: Modify 入力複合への asm は生成側 TH032 が別に
立つため本証明だけでは通らない (有効参照は TH025 から
TH032 へ移る。範囲外点は TH025 のまま)。保持命令列側の
輪郭番号・twilight 頭打ち・保持側ゾーン番号、余分な
glyf 辞書項目、区間証明できない形の過剰拒否、入口RP
未知等は継続する。失敗は FAIL 明示・非0終了。
"""
from __future__ import annotations

import hashlib
import os
import sys

_BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _BASE)
import fullpath  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
RECT = [[(100, 0, 1), (900, 0, 1), (900, 1400, 1),
         (100, 1400, 1)]]
ALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid();')
RP1 = 'PUSHB[0] 0; SRP1[]; '


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def asm(body: str) -> str:
    return f'unsafe(AllowStackGlitch) {{ asm {{ {body} }} }}'


def comp(body: str, comps: str = '"B" @(0,0)',
         extra: str = '') -> str:
    return (f'glyph("B") {{ {ALIGN} }} {extra} '
            f'glyph("A") {{ compose({comps}); {body} }}')


def expect(name, src, contours, codes):
    r = fullpath.compile_source(src, contours)
    ok = r.codes == codes and bool(r.font_bytes) == (not codes)
    check(name, ok, f"({r.codes})")
    return r


def main() -> int:
    one = {'A': [], 'B': RECT}
    # --- 1成分: 展開後1輪郭4点、有効点0〜7 ---
    expect('複合 点0 受理', comp(asm('PUSHB[0] 0; SHP[1];')),
           one, [])
    expect('複合 点7 (phantom末尾) 受理',
           comp(asm('PUSHB[0] 7; SHP[1];')), one, [])
    expect('複合 点8 は TH025',
           comp(asm('PUSHB[0] 8; SHP[1];')), one, ['TH025'])
    expect('複合 点-1 は TH025',
           comp(asm('PUSHB[0] 1; NEG[]; SHP[1];')),
           one, ['TH025'])
    expect('複合 輪郭0 受理',
           comp(asm(RP1 + 'PUSHB[0] 0; SHC[1];')), one, [])
    expect('複合 輪郭1 は TH108',
           comp(asm(RP1 + 'PUSHB[0] 1; SHC[1];')),
           one, ['TH108'])
    expect('複合 区間MIN(MPPEM,7) 受理',
           comp(asm('MPPEM[]; PUSHB[0] 7; MIN[]; SHP[1];')),
           one, [])
    expect('複合 区間MIN(MPPEM,8) は TH025',
           comp(asm('MPPEM[]; PUSHB[0] 8; MIN[]; SHP[1];')),
           one, ['TH025'])
    expect('複合 RP間接 SRP2=7 受理',
           comp(asm('PUSHB[0] 7; SRP2[]; PUSHB[0] 0; '
                    'SHP[0];')), one, [])
    expect('複合 RP間接 SRP2=8 は TH025',
           comp(asm('PUSHB[0] 8; SRP2[]; PUSHB[0] 0; '
                    'SHP[0];')), one, ['TH025'])
    expect('複合 ゾーン未知 点7 受理',
           comp(asm('MPPEM[]; PUSHB[0] 1; MIN[]; SZP2[]; '
                    'PUSHB[0] 7; GC[0]; POP[];')), one, [])
    expect('複合 ZP2=0 輪郭0 受理',
           comp(asm('PUSHB[0] 0; SZP2[]; ' + RP1 +
                    'PUSHB[0] 0; SHC[1];')), one, [])
    expect('複合 ZP2=0 輪郭1 は TH108',
           comp(asm('PUSHB[0] 0; SZP2[]; ' + RP1 +
                    'PUSHB[0] 1; SHC[1];')), one, ['TH108'])

    # --- 2成分・入れ子・菱形: 展開後2輪郭8点、点0〜11 ---
    two_src = (f'glyph("C") {{ {ALIGN} }} ')
    two = {'A': [], 'B': RECT, 'C': RECT}
    expect('2成分 点11 受理',
           comp(asm('PUSHB[0] 11; SHP[1];'),
                '"B" @(0,0), "C" @(0,0)', two_src), two, [])
    expect('2成分 点12 は TH025',
           comp(asm('PUSHB[0] 12; SHP[1];'),
                '"B" @(0,0), "C" @(0,0)', two_src),
           two, ['TH025'])
    expect('2成分 輪郭1 受理',
           comp(asm(RP1 + 'PUSHB[0] 1; SHC[1];'),
                '"B" @(0,0), "C" @(0,0)', two_src), two, [])
    expect('2成分 輪郭2 は TH108',
           comp(asm(RP1 + 'PUSHB[0] 2; SHC[1];'),
                '"B" @(0,0), "C" @(0,0)', two_src),
           two, ['TH108'])
    nested = (f'glyph("B") {{ {ALIGN} }} '
              'glyph("C") { compose("B" @(0,0), '
              '"B" @(0,0)); } '
              'glyph("A") { compose("C" @(0,0)); '
              + asm('PUSHB[0] 11; SHP[1];') + ' }')
    expect('入れ子複合 点11 受理', nested,
           {'A': [], 'B': RECT, 'C': []}, [])
    diamond = (f'glyph("B") {{ {ALIGN} }} '
               'glyph("C") { compose("B" @(0,0)); } '
               'glyph("D") { compose("B" @(0,0)); } '
               'glyph("A") { compose("C" @(0,0), '
               '"D" @(0,0)); '
               + asm(RP1 + 'PUSHB[0] 1; SHC[1];') + ' }')
    expect('菱形複合 輪郭1 受理', diamond,
           {'A': [], 'B': RECT, 'C': [], 'D': []}, [])

    # --- 関数文脈: 呼出元の全入口で証明する ---
    fn_head = ('fpgm { fn f() { '
               + asm('PUSHB[0] 7; SHP[1];') + ' } } ')
    expect('複合から呼ぶ関数 点7 受理',
           fn_head + comp('compute { f(); }'), one, [])
    fn11 = ('fpgm { fn f() { '
            + asm('PUSHB[0] 11; SHP[1];') + ' } } '
            f'glyph("B") {{ {ALIGN} }} '
            'glyph("A") { compose("B" @(0,0), '
            '"B" @(0,0)); compute { f(); } } '
            f'glyph("D") {{ compute {{ f(); }} {ALIGN} }}')
    expect('複合+単純から呼ぶ関数 点11 は TH025 '
           '(単純側で範囲外)', fn11,
           {'A': [], 'B': RECT, 'D': RECT}, ['TH025'])
    dead = ('fpgm { fn f() { '
            + asm('PUSHB[0] 8; SHP[1];') + ' } } '
            + comp('compute { var x: int = 1; }'))
    expect('死関数 点8 は診断なし', dead, one, [])
    prep_fn = ('fpgm { fn f() { '
               + asm('PUSHB[0] 0; SHP[1];') + ' } } '
               'prep { f(); } ' + comp(''))
    expect('prepから呼ぶ関数 点0 は TH025', prep_fn,
           one, ['TH025'])

    # --- 証明できない成分は従来どおり ---
    expect('成分輪郭欠落 点0 は TH025',
           comp(asm('PUSHB[0] 0; SHP[1];')), {'A': []},
           ['TH025'])
    expect('未宣言成分 は TH028',
           'glyph("A") { compose("ZZZ" @(0,0)); '
           + asm('PUSHB[0] 0; SHP[1];') + ' }',
           {'A': []}, ['TH028'])
    expect('compose循環 は TH026',
           'glyph("A") { compose("B" @(0,0)); '
           + asm('PUSHB[0] 0; SHP[1];') + ' } '
           'glyph("B") { compose("A" @(0,0)); }',
           {'A': [], 'B': []}, ['TH026'])

    # --- 輪郭指定の形によらない ---
    expect('既定輪郭 複合 点7 受理',
           comp(asm('PUSHB[0] 7; SHP[1];')), None, [])
    expect('リスト輪郭 複合 点7 受理',
           comp(asm('PUSHB[0] 7; SHP[1];')), [RECT, []], [])

    expect('直接輪郭8点でも展開後4点なら点11 は TH025',
           comp(asm('PUSHB[0] 11; SHP[1];')),
           {'A': RECT + RECT, 'B': RECT}, ['TH025'])

    # --- 正常入力バイト不変 (是正前実測ハッシュ) ---
    # 複合2件のハッシュは compiler131 系統E で追随した: 従来は
    # compose がプレースホルダ単純グリフとして合成されていた
    # (仕様5.5.6違反) ため、そのバイト列を固定していた。現在は
    # Composite Glyph レコードとして出力される。
    for name, src, prefix in [
            ('Alignのみ', f'glyph("A") {{ {ALIGN} }}',
             '9d2643200f39f2b7'),
            ('単純 点7',
             f'glyph("A") {{ {asm("PUSHB[0] 7; SHP[1];")} '
             f'{ALIGN} }}', '006642ad98c468cd'),
            ('既定輪郭 複合 点7',
             comp(asm('PUSHB[0] 7; SHP[1];')),
             '33ded890b929f944'),
            ('複合のみ', comp(''), '834a9062fa35226b'),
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
