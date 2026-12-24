#!/usr/bin/env python3
"""compiler105 系統B: 添字形レシーバの幾何メソッド呼出文の素通り是正。

テーマ (kit/fullpath 系残FAIL候補の実測比較): plain350/358
境界・不適合レシーバ呼出同士比較・幾何ヘッド tape 長・
大域 tape 前方 .length はいずれも拒否方向の振分け境界で
受理はなかったが、隣接する添字形レシーバ
`arr[0].AlignToGrid();` が文形で受理され、生成バイトが
tape 宣言のみと同一 (黙って落ちる no-op) だったため
1テーマとして選んだ。仕様 3.6 節: セレクタ型ごとの
認可メンバー表に不適合な呼び出しは TH014。添字結果は
セレクタ型ではない (tape 要素はスカラー、x[0] 等は
3.3 節 TH066 の非添字可能形)。関数識別子ヘッドは
5.5.3 節 TH058 (compiler104)。文脈優先は prep/fpgm
TH022・複合 TH032・compute/制御の静的操作 TH056。

実測 (是正前): glyph/compute/制御/unsafe 内・prep・
複合グリフの `arr[0].AlignToGrid();` 等 (Align/Shift/
ShiftX/ShiftY/Touch/ConstrainTo/Width.ConstrainTo) と
x[0]・my_fn[0]・1[0]・Tokens.W[0]・ppem[0]・別名[0]・
(arr[0])・my_fn()[0] 形が全て受理されフォントが生成
された (arr[my_fn()] は添字式だけ生成に残った)。
値文脈では既に TH059/TH066/TH058/TH004、when 腕では
TH014 だった。InterpolateBetween 形は raw_pt 引数の
TH007 に化けていた。

是正: geometry_type_stage の parse_call が添字セグメント
(呼出結果への添字・リテラルヘッド含む) をレシーバとして
消費し、process_call が文形の添字レシーバを TH014
(関数ヘッドは TH058) とする。context_geo_stage も
添字レシーバの幾何呼出を文脈禁止 TH022/TH032 として
検出する。新規診断コードなし。値文脈の既存コード・
未知ヘッド TH010・セレクタ基底添字 TH004・raw_pt
TH007/TH004・文脈優先は不変。正常入力の生成バイトは
不変。

残FAIL境界 (本是正の対象外): 添字でない非セレクタ
レシーバ形 fv().AlignToGrid(); / (1).AlignToGrid(); /
!true.AlignToGrid(); / x+1.AlignToGrid(); の素通り、
!arr[0].AlignToGrid(); 等の式文形、不適合レシーバ
呼出同士の比較の振分け、stab 例外左辺の非セレクタ
TH004 化け、vp.Outer[0] の値使用の素通り、plain350/358
文面重なり、幾何ヘッド tape 長 TH022 優先、大域 tape
前方 .length TH044 は従来どおり残FAIL。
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
FN = ('fpgm { fn my_fn() -> int { return 3; } '
      'fn fv() { } } ')
TOK = 'tokens { val W = 800.funits; } '
PRE = ('var x: int = 1; tape<int, 4> arr; '
       'val q = Baseline; val vp = VerticalPair.Leftmost; '
       'val t: TokenRef = Tokens.W; ')


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def expect(name, src, codes):
    r = fullpath.compile_source(src)
    ok = r.codes == codes and bool(r.font_bytes) == (not codes)
    check(name, ok, f"({r.codes} want={codes})")
    return r


def glyph(body, prefix=FN + TOK):
    return prefix + f'glyph("A") {{ {body} {ALIGN} }}'


def compute(body, prefix=FN + TOK):
    return prefix + f'glyph("A") {{ compute {{ {body} }} {ALIGN} }}'


def main() -> int:
    # --- 添字レシーバ文形 (是正前は全て受理・no-op 生成) ---
    for name, body in (
            ('arr[0].Align', PRE + 'arr[0].AlignToGrid();'),
            ('arr[1].Align', PRE + 'arr[1].AlignToGrid();'),
            ('arr[0].ShiftX', PRE + 'arr[0].ShiftX(1.px);'),
            ('arr[0].ShiftY', PRE + 'arr[0].ShiftY(1.px);'),
            ('arr[0].Shift', PRE + 'arr[0].Shift(1.px);'),
            ('arr[0].Touch', PRE + 'arr[0].Touch();'),
            ('arr[0].ConstrainTo',
             PRE + 'arr[0].ConstrainTo(Tokens.W);'),
            ('arr[0].Width.ConstrainTo',
             PRE + 'arr[0].Width.ConstrainTo(Tokens.W);'),
            ('arr[0].Height.ConstrainTo',
             PRE + 'arr[0].Height.ConstrainTo(Tokens.W);'),
            ('arr[0].InterpolateBetween',
             PRE + 'arr[0].InterpolateBetween'
                   '(raw_pt(0), raw_pt(1));'),
            ('arr[my_fn()].Align',
             PRE + 'arr[my_fn()].AlignToGrid();'),
            ('x[0].Align', PRE + 'x[0].AlignToGrid();'),
            ('q[0].Align', PRE + 'q[0].AlignToGrid();'),
            ('vp[0].Align', PRE + 'vp[0].AlignToGrid();'),
            ('vp.Outer[0].Align',
             PRE + 'vp.Outer[0].AlignToGrid();'),
            ('t[0].Align', PRE + 't[0].AlignToGrid();'),
            ('1[0].Align', PRE + '1[0].AlignToGrid();'),
            ('1[0].Width.ConstrainTo',
             PRE + '1[0].Width.ConstrainTo(Tokens.W);'),
            ('1.px[0].Align', PRE + '1.px[0].AlignToGrid();'),
            ('true[0].Align', PRE + 'true[0].AlignToGrid();'),
            ('Tokens.W[0].Align',
             PRE + 'Tokens.W[0].AlignToGrid();'),
            ('ppem[0].Align', PRE + 'ppem[0].AlignToGrid();'),
            ('arr[0][0].Align', PRE + 'arr[0][0].AlignToGrid();'),
            ('(arr[0]).Align', PRE + '(arr[0]).AlignToGrid();'),
            ('((arr[0])).Align',
             PRE + '((arr[0])).AlignToGrid();'),
            ('(1)[0].Align', PRE + '(1)[0].AlignToGrid();'),
            ('my_fn()[0].Align',
             PRE + 'my_fn()[0].AlignToGrid();'),
            ('fv()[0].Align', PRE + 'fv()[0].AlignToGrid();'),
            ('px tape 要素',
             'tape<px, 4> arr; arr[0].AlignToGrid();'),
            ('bool tape 要素',
             'tape<bool, 4> arr; arr[0].ShiftX(1.px);')):
        expect(f'添字レシーバ {name}; TH014', glyph(body),
               ['TH014'])
    expect('添字レシーバ 大域 tape; TH014',
           TOK + f'tape<int, 4> arr; glyph("A") '
                 f'{{ arr[0].AlignToGrid(); {ALIGN} }}',
           ['TH014'])

    # --- 関数識別子ヘッドは TH058 (compiler104 と一致) ---
    for name, body in (
            ('my_fn[0].Align', PRE + 'my_fn[0].AlignToGrid();'),
            ('my_fn[0].ShiftX', PRE + 'my_fn[0].ShiftX(1.px);'),
            ('(my_fn)[0].Align',
             PRE + '(my_fn)[0].AlignToGrid();')):
        expect(f'関数ヘッド {name}; TH058', glyph(body),
               ['TH058'])

    # --- 文脈優先 ---
    for name, src, code in (
            ('compute Align', compute(PRE + 'arr[0].AlignToGrid();'),
             'TH056'),
            ('compute ShiftX',
             compute(PRE + 'arr[0].ShiftX(1.px);'), 'TH014'),
            ('glyph if Align',
             glyph(PRE + 'if (true) { arr[0].AlignToGrid(); }'),
             'TH056'),
            ('glyph if ShiftX',
             glyph(PRE + 'if (true) { arr[0].ShiftX(1.px); }'),
             'TH014'),
            ('while Align',
             glyph(PRE + 'while (false) { arr[0].AlignToGrid(); }'),
             'TH056'),
            ('unsafe Align',
             glyph(PRE + 'unsafe(RawPoints) '
                         '{ arr[0].AlignToGrid(); }'), 'TH014'),
            ('when Align',
             glyph(PRE + 'when (ppem) { in 8..60 => '
                         'arr[0].AlignToGrid(); }'), 'TH014'),
            ('when ShiftX',
             glyph(PRE + 'when (ppem) { in 8..60 => '
                         'arr[0].ShiftX(1.px); }'), 'TH014'),
            ('when my_fn[0].ShiftX',
             glyph(PRE + 'when (ppem) { in 8..60 => '
                         'my_fn[0].ShiftX(1.px); }'), 'TH058'),
            ('prep Align',
             FN + TOK + f'prep {{ tape<int, 4> arr; '
                        f'arr[0].AlignToGrid(); }} '
                        f'glyph("A") {{ {ALIGN} }}', 'TH022'),
            ('prep ShiftX',
             FN + TOK + f'prep {{ tape<int, 4> arr; '
                        f'arr[0].ShiftX(1.px); }} '
                        f'glyph("A") {{ {ALIGN} }}', 'TH022'),
            ('prep Width.ConstrainTo',
             FN + TOK + f'prep {{ tape<int, 4> arr; '
                        f'arr[0].Width.ConstrainTo(Tokens.W); }} '
                        f'glyph("A") {{ {ALIGN} }}', 'TH022'),
            ('複合 Align',
             FN + TOK + f'glyph("B") {{ {ALIGN} }} glyph("A") '
                        f'{{ compose("B" @(0, 0)); '
                        f'tape<int, 4> arr; '
                        f'arr[0].AlignToGrid(); }}', 'TH032'),
            ('fn Align',
             TOK + f'fpgm {{ fn f() {{ tape<int, 4> arr; '
                   f'arr[0].AlignToGrid(); }} }} '
                   f'glyph("A") {{ {ALIGN} }}', 'TH045')):
        expect(f'文脈 {name}; {code}', src, [code])

    # --- 優先順位の不変 ---
    for name, body, code in (
            ('zz[0].Align', PRE + 'zz[0].AlignToGrid();', 'TH010'),
            ('Zz[0].Align', PRE + 'Zz[0].AlignToGrid();', 'TH010'),
            ('Tokens[0].Align', PRE + 'Tokens[0].AlignToGrid();',
             'TH010'),
            ('arr[zz].Align', PRE + 'arr[zz].AlignToGrid();',
             'TH010'),
            ('zz()[0].Align', PRE + 'zz()[0].AlignToGrid();',
             'TH057'),
            ('Baseline[0].Align',
             PRE + 'Baseline[0].AlignToGrid();', 'TH004'),
            ('VerticalPair.Leftmost[0].Align',
             PRE + 'VerticalPair.Leftmost[0].AlignToGrid();',
             'TH004'),
            ('ContourTop[0].Align',
             PRE + 'Contour[0].Extremes.Top[0].AlignToGrid();',
             'TH004'),
            ('raw_pt(0)[0].Align',
             PRE + 'raw_pt(0)[0].AlignToGrid();', 'TH007'),
            ('unsafe raw_pt(0)[0].Align',
             PRE + 'unsafe(RawPoints) '
                   '{ raw_pt(0)[0].AlignToGrid(); }', 'TH004'),
            ('my_fn().Align', PRE + 'my_fn().AlignToGrid();',
             'TH059'),
            ('(my_fn()).Align', PRE + '(my_fn()).AlignToGrid();',
             'TH058'),
            ('x.Align', PRE + 'x.AlignToGrid();', 'TH014'),
            ('arr.Align', PRE + 'arr.AlignToGrid();', 'TH004'),
            ('Baseline.Width.Align',
             PRE + 'Baseline.Width.AlignToGrid();', 'TH014'),
            ('arr[0].Foo()', PRE + 'arr[0].Foo();', 'TH027')):
        expect(f'優先不変 {name}; {code}', glyph(body), [code])

    # --- 値文脈の既存コード不変 ---
    for name, src, code in (
            ('val arr[0].Align',
             glyph(PRE + 'val y = arr[0].AlignToGrid();'),
             'TH059'),
            ('val x[0].Align',
             glyph(PRE + 'val y = x[0].AlignToGrid();'), 'TH066'),
            ('val my_fn[0].Align',
             glyph(PRE + 'val y = my_fn[0].AlignToGrid();'),
             'TH058'),
            ('val 1[0].Align',
             glyph(PRE + 'val y = 1[0].AlignToGrid();'), 'TH066'),
            ('val my_fn()[0].Align',
             glyph(PRE + 'val y = my_fn()[0].AlignToGrid();'),
             'TH066'),
            ('代入 arr[0].Align',
             glyph(PRE + 'var y: int = 0; '
                         'y = arr[0].AlignToGrid();'), 'TH059'),
            ('比較 arr[0].Align',
             glyph(PRE + 'var y: bool = arr[0].AlignToGrid() == '
                         'VerticalPair.Leftmost.AlignToGrid();'),
             'TH023'),
            ('compute val arr[0].Align',
             compute(PRE + 'val y = arr[0].AlignToGrid();'),
             'TH059')):
        expect(f'値文脈 {name}; {code}', src, [code])

    # --- 正常近傍の受理 ---
    for name, src in (
            ('tape 要素代入・読出',
             glyph('tape<int, 4> arr; arr[0] = 1; '
                   'var y: int = arr[0];')),
            ('arr.length',
             glyph('tape<int, 4> arr; var y: int = arr.length;')),
            ('ContourTop ShiftX',
             glyph('Contour[0].Extremes.Top.ShiftX(1.px);')),
            ('Baseline ShiftY', glyph('Baseline.ShiftY(1.px);')),
            ('vp.Outer Align',
             glyph('val vp = VerticalPair.Leftmost; '
                   'vp.Outer.AlignToGrid();')),
            ('Width.ConstrainTo + H',
             TOK + 'glyph("A") { VerticalPair.Leftmost.Width'
                   '.ConstrainTo(Tokens.W); '
                   'HorizontalBar.Middle.AlignToGrid(); }'),
            ('unsafe raw_pt Align',
             glyph('unsafe(RawPoints) '
                   '{ raw_pt(0).AlignToGrid(); }')),
            ('compute Baseline ShiftX',
             compute('Baseline.ShiftY(1.px);'))):
        expect(f'正常 {name}; 受理', src, [])

    # --- 正常入力バイト不変 (是正前実測ハッシュ) ---
    for name, src, want in (
            ('Alignのみ', f'glyph("A") {{ {ALIGN} }}',
             '9d2643200f39f2b7'),
            ('tape 宣言のみ', glyph('tape<int, 4> arr;'),
             '3072ed54c8650886'),
            ('大域 tape のみ',
             TOK + f'tape<int, 4> arr; glyph("A") {{ {ALIGN} }}',
             '412b8c8a0d0ceb00'),
            ('arr.length',
             compute('tape<int, 4> arr; var y: int = arr.length;',
                     prefix=''), '72ef7eff931d06ea')):
        r = expect(f'バイト不変 {name}', src, [])
        got = hashlib.sha256(r.font_bytes or b'').hexdigest()[:16]
        check(f'バイト不変 {name} hash', got == want,
              f'({got} want={want})')

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f'{passed}/{len(RESULTS)} PASS')
    return 0 if passed == len(RESULTS) else 1


if __name__ == '__main__':
    sys.exit(main())
