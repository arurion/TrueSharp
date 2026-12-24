#!/usr/bin/env python3
"""compiler112 系統B: 裸セレクタ基底への代入の素通り是正。

テーマ (残FAIL候補の実測比較): plain350/358 文面重なりは
compiler111 実測どおり受理なし、K05 注釈なし・大域 tape
前方 .length 等も仕様どおりの境界だったため、近傍の
代入左辺を実測し、安全側でない既存受理として
「裸セレクタ基底への代入」を選んだ。

仕様照合: 5.1 節 1 項、代入左辺は可変変数 (var) または
tape インデックス式のみで、違反は TH008: InvalidLValue
(tape.length への代入等を含む)。Baseline/CapHeight は
EdgeRef、VerticalPair/HorizontalBar/Contour は中間
エンティティ (3.2.2 節) で、いずれも左辺値ではない。
文脈禁止 TH022 (prep/fn)・TH032 (複合) の優先は不変。

実測 (是正前): glyph/compute 内の Baseline = 1; /
CapHeight = 1.px; / VerticalPair = e; / HorizontalBar = 1; /
Contour = 1; が全て受理され、右辺で変わるバイト列が
生成されていた (Align のみと別ハッシュ)。根は代入左辺
検証が単独識別子について val (TH009)・関数名・tape 本体
(TH008) のみを見ており、保護識別子であるセレクタ基底は
名前解決の TH010 にも当たらず素通りしたこと。複合代入
Baseline += 1; は抽出 TH004、VerticalPair += 1; 等は
TH014 に化けていた。(Baseline) = 1;・vp.Outer = 1;・
Tokens.W = 1;・raw_pt(0) = 1; は従来から TH008、
e = 1; (val 別名) は TH009 だった。

是正: 代入左辺が単独のセレクタ基底識別子なら既存
TH008 とする (新規診断コードなし)。prep/fn の TH022・
複合の TH032 優先、正常な var/tape 要素代入、セレクタ
操作・別名束縛の受理は不変。正常入力バイトは不変。
旧期待追随なし (是正対象の旧期待は無かった)。

GA・凍結・完了宣言ではない。失敗は FAIL 明示・非0終了。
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
BASES = ('Baseline', 'CapHeight', 'VerticalPair',
         'HorizontalBar', 'Contour')
PRE = ('var xi: int = 1; val yi: int = 1; '
       'val vp = VerticalPair.Leftmost; '
       'val e: EdgeRef = VerticalPair.Leftmost.Outer; '
       'tape<int, 4> arr; ')
FN = ('fpgm { fn my_fn() -> int { return 3; } } '
      'tokens { val W = 800.funits; const C = 5; } ')


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def expect(name, src, codes):
    r = fullpath.compile_source(src)
    ok = r.codes == codes and bool(r.font_bytes) == (not codes)
    check(name, ok, f"({r.codes} want={codes})")
    return r


def glyph(stmt, flags=''):
    return FN + f'{flags}glyph("A") {{ {ALIGN} {PRE}{stmt} }}'


def main() -> int:
    # --- 裸セレクタ基底への代入: TH008 (是正前は受理・生成) ---
    for base in BASES:
        for rhs in ('1', '1.px', 'e', 'xi', 'Baseline'):
            expect(f'代入 {base} = {rhs} => TH008',
                   glyph(f'{base} = {rhs};'), ['TH008'])
    # 複合代入 (是正前 Baseline は TH004、他は TH014 化け)
    for base in BASES:
        for op in ('+=', '-=', '*=', '/=', '%='):
            expect(f'複合代入 {base} {op} 1 => TH008',
                   glyph(f'{base} {op} 1;'), ['TH008'])

    # --- 文脈・配置 (優先不変) ---
    for base in BASES:
        expect(f'compute {base} = 1 => TH008',
               glyph(f'compute {{ {base} = 1; }}'), ['TH008'])
        expect(f'prep {base} = 1 => TH022',
               FN + f'prep {{ {base} = 1; }} '
               f'glyph("A") {{ {ALIGN} }}', ['TH022'])
        expect(f'fn {base} = 1 => TH022',
               f'fpgm {{ fn f() {{ {base} = 1; }} }} '
               f'glyph("A") {{ {ALIGN} }}', ['TH022'])
        expect(f'複合 {base} = 1 => TH032',
               FN + f'glyph("B") {{ {ALIGN} }} glyph("A") '
               f'{{ compose("B" @(0, 0)); {base} = 1; }}',
               ['TH032'])
    expect('unsafe内 Baseline = 1 => TH008',
           glyph('Baseline = 1;', flags='unsafe(RawPoints) '),
           ['TH008'])
    expect('if内 Baseline = 1 => TH008',
           glyph('if (ppem > 8) { Baseline = 1; }'), ['TH008'])
    expect('for更新 Baseline += 1 => TH008',
           glyph('for (var i: int = 0; i < 3; Baseline += 1) { }'),
           ['TH008'])
    expect('for初期化 Baseline = 0 => TH008',
           glyph('for (Baseline = 0; ppem > 8; xi += 1) { }'),
           ['TH008'])

    # --- 近傍不変: 既存の左辺診断 ---
    for stmt, code in (
            ('(Baseline) = 1;', 'TH008'),
            ('Baseline.Outer = 1;', 'TH008'),
            ('vp.Outer = 1;', 'TH008'),
            ('VerticalPair.Leftmost.Outer = 1;', 'TH008'),
            ('Contour[0].Extremes.Top = 1;', 'TH008'),
            ('Tokens.W = 1;', 'TH008'),
            ('Tokens.C = 1;', 'TH008'),
            ('arr.length = 1;', 'TH008'),
            ('arr = 1;', 'TH008'),
            ('my_fn = 1;', 'TH008'),
            ('ppem = 1;', 'TH008'),
            ('1 = 1;', 'TH008'),
            ('true = 1;', 'TH008'),
            ('e = 1;', 'TH009'),
            ('yi = 1;', 'TH009'),
            ('yi += 1;', 'TH009'),
            ('zz = 1;', 'TH010'),
            ('Tokens = 1;', 'TH010'),
            ('Width = 1;', 'TH010')):
        expect(f'不変 {stmt} => {code}', glyph(stmt), [code])
    expect('不変 raw_pt(0) = 1 (RawPoints) => TH008',
           glyph('raw_pt(0) = 1;', flags='unsafe(RawPoints) '),
           ['TH008'])
    expect('不変 raw_pt = 1 (RawPoints欠如) => TH007',
           glyph('raw_pt = 1;'), ['TH007'])

    # --- 正常近傍の受理 ---
    for stmt in ('xi = 2;', 'xi += 1;', 'arr[0] = 2;',
                 'arr[0] += 1;', 'Baseline.AlignToGrid();',
                 'Baseline.Touch();',
                 'val q = Baseline;', 'val q2 = CapHeight;',
                 'vp.AlignToGrid();', 'e.AlignToGrid();'):
        expect(f'正常 {stmt} => 受理', glyph(stmt), [])

    # --- 正常入力バイト不変 (是正前実測ハッシュ) ---
    for name, src, want in (
            ('Alignのみ', f'glyph("A") {{ {ALIGN} }}',
             '9d2643200f39f2b7'),
            ('Baseline Align',
             f'glyph("A") {{ {ALIGN} Baseline.AlignToGrid(); }}',
             '9d2643200f39f2b7'),
            ('var代入',
             f'glyph("A") {{ {ALIGN} var xi: int = 1; '
             'xi = 2; xi += 1; }', 'aa19cf4cce655c36'),
            ('tape要素代入',
             f'glyph("A") {{ {ALIGN} tape<int, 4> arr; '
             'arr[0] = 2; arr[0] += 1; }', '54c07a66e145fa38')):
        r = expect(f'バイト不変 {name}', src, [])
        got = hashlib.sha256(r.font_bytes or b'').hexdigest()[:16]
        check(f'バイト不変 {name} hash', got == want,
              f'({got} want={want})')

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f'{passed}/{len(RESULTS)} PASS')
    return 0 if passed == len(RESULTS) else 1


if __name__ == '__main__':
    sys.exit(main())
