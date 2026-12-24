#!/usr/bin/env python3
"""compiler116 系統B: 幾何メソッド連鎖呼出の黙った脱落の是正。

テーマ (Gemini独立検証 2026-12-24 再現1件目):
Baseline.AlignToGrid().ShiftX(1); が exit 0 で受理され、
出力TTFがShiftXなし版とバイト同一だった。単独の
Baseline.ShiftX(1); は TH104。幾何操作メソッドの適用結果は
void式 (仕様3.1) で、そこへのメソッド呼出は不適合な呼出
TH014 (3.6) であるべき形。

実測 (是正前): AlignToGrid/Touch (無引数) を先頭とする連鎖は
第二呼出の種類 (AlignToGrid/Touch/Shift/ShiftX/ShiftY/
ConstrainTo/Foo) を問わず受理され黙って落ちた。Shift系・
InterpolateBetween・ConstrainTo を先頭とする連鎖は TH004 /
TH005 (生成まで届き font_bytes あり) に化け、括弧形
(Baseline.AlignToGrid()).ShiftX(1.px); と被演算子形
!Baseline.AlignToGrid().ShiftX(1.px); も TH004、compute内の
Shift連鎖も TH004 だった。値文脈 (宣言・代入・条件) は
単独voidと同じ TH104/TH107 だったが、引数・cast・添字位置
では連鎖残余が型付けから漏れて TH059 に化けていた。
prep/fn は TH022、複合は TH032、when腕のAlign連鎖は TH014、
when腕のShift連鎖は TH001、メンバー参照形
Baseline.AlignToGrid().Foo; は TH027 で、既に診断されていた。

是正: geometry_type_stage の parse_call が void結果への継続
(.Member / .Member(args) / [index] の連なり) を消費し、
process_call が文形・被演算子形の連鎖呼出を TH014
(compute/制御で静的操作が継続する形は文脈優先 TH056) と
する。括弧付きvoidレシーバも同じく TH014 とする。
_infer は void結果への継続を消費して void式として型付け
し、値文脈の引数・cast・添字位置が単独voidと同じ TH104、
比較が TH023 になる。新規診断コードなし。第一呼出自体の
エラー (不適合 TH014・引数個数 TH016・引数型 TH104・
トークン TH036/TH005・raw_pt TH007・未知ヘッド TH004・
第二引数の未知名前 TH010) と文脈優先 (prep/fn TH022・
複合 TH032・compute静的操作 TH056・when TH014/TH001) は
不変。メンバー参照形 TH027・比較文形 TH027 は従来どおり。
正常入力の生成バイトは不変。旧期待追随は
test_compiler106_residual_b の比較 fv().Align 1件
(TH104 -> TH023、単独void比較との一致) のみ。

残FAIL境界 (本是正の対象外): メンバー参照形の TH027 と
セレクタ.Foo の TH014 の振分け、void同士比較文形の TH004、
when腕Shift連鎖の TH001、括弧二重形の TH001 は従来どおり。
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
V = 'VerticalPair.Leftmost.AlignToGrid(); '
H = 'HorizontalBar.Middle.AlignToGrid(); '
ALIGN = V + H
TOK = 'tokens { val W = 800.funits; } '
FN = 'fpgm { fn f(p: int) -> int { return p; } fn fv() { } } '


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def expect(name, src, codes):
    r = fullpath.compile_source(src)
    ok = r.codes == codes and bool(r.font_bytes) == (not codes)
    check(name, ok, f"({r.codes} want={codes})")
    return r


def glyph(body, prefix=''):
    return prefix + f'glyph("A") {{ {body} }}'


def extra(expr, prefix=''):
    return glyph(ALIGN + expr, prefix)


def main() -> int:
    # --- Gemini再現そのもの ---
    expect('再現 Baseline.Align().ShiftX(1) => TH014',
           'glyph("H") { ' + V
           + 'Baseline.AlignToGrid().ShiftX(1); }', ['TH014'])
    expect('再現 単独 Baseline.ShiftX(1) => TH104',
           'glyph("H") { ' + V + 'Baseline.ShiftX(1); }',
           ['TH104'])

    # --- 先頭メソッド × 第二呼出 (是正前は受理/TH004化け) ---
    firsts = ('Baseline.AlignToGrid()', 'Baseline.Touch()',
              'Baseline.ShiftY(1.px)',
              'VerticalPair.Leftmost.Outer.Shift(1.px)',
              'VerticalPair.Leftmost.AlignToGrid()',
              'HorizontalBar.Middle.AlignToGrid()')
    seconds = ('AlignToGrid()', 'Touch()', 'ShiftX(1.px)',
               'ShiftY(1.px)', 'Shift(1.px)', 'Foo()',
               'ConstrainTo(Tokens.W)')
    for first in firsts:
        for second in seconds:
            expect(f'連鎖 {first}.{second} => TH014',
                   extra(f'{first}.{second};', TOK), ['TH014'])
    expect('連鎖 InterpolateBetween第二 => TH014',
           'unsafe(RawPoints) ' + extra(
               'Baseline.AlignToGrid()'
               '.InterpolateBetween(raw_pt(1), raw_pt(2));'),
           ['TH014'])
    expect('連鎖 ConstrainTo先頭 => TH014 (是正前TH005+生成)',
           TOK + glyph('VerticalPair.Leftmost.Width'
                       '.ConstrainTo(Tokens.W).AlignToGrid(); '
                       + H), ['TH014'])
    expect('連鎖 InterpolateBetween先頭 => TH014',
           'unsafe(RawPoints) ' + glyph(
               V + 'raw_pt(0).InterpolateBetween'
                   '(raw_pt(1), raw_pt(2)).AlignToGrid();'),
           ['TH014'])
    expect('連鎖 別名レシーバ => TH014',
           extra('val e = Baseline; '
                 'e.AlignToGrid().ShiftX(1.px);'), ['TH014'])
    expect('連鎖 Contourレシーバ => TH014',
           glyph(V + 'Contour[0].Extremes.Top'
                     '.AlignToGrid().ShiftY(1.px);'), ['TH014'])
    expect('連鎖 unsafe raw_pt => TH014',
           'unsafe(RawPoints) ' + extra(
               'raw_pt(0).AlignToGrid().ShiftX(1.px);'),
           ['TH014'])
    expect('連鎖 unsafeブロック内 raw_pt => TH014',
           extra('unsafe(RawPoints) { raw_pt(0)'
                 '.AlignToGrid().ShiftX(1.px); }'), ['TH014'])
    expect('連鎖 三重 => TH014',
           extra('Baseline.AlignToGrid().ShiftX(1.px)'
                 '.Touch().Foo();'), ['TH014'])
    expect('連鎖 メンバー経由 .Outer.Align => TH014',
           extra('Baseline.AlignToGrid().Outer.AlignToGrid();'),
           ['TH014'])
    expect('連鎖 .Width.ConstrainTo => TH014',
           extra('Baseline.AlignToGrid().Width'
                 '.ConstrainTo(Tokens.W);', TOK), ['TH014'])
    expect('連鎖 添字経由 [0].Align => TH014',
           extra('Baseline.AlignToGrid()[0].AlignToGrid();'),
           ['TH014'])

    # --- 括弧形・被演算子形 (是正前TH004) ---
    for name, expr in (
            ('括弧 Align', '(Baseline.AlignToGrid())'
                           '.ShiftX(1.px);'),
            ('括弧 Shift', '(Baseline.ShiftY(1.px))'
                           '.AlignToGrid();'),
            ('括弧 別名', 'val e = Baseline; '
                          '(e.AlignToGrid()).ShiftX(1.px);'),
            ('被演算子 !', '!Baseline.AlignToGrid()'
                           '.ShiftX(1.px);'),
            ('被演算子 !Shift先頭', '!Baseline.ShiftY(1.px)'
                                    '.AlignToGrid();'),
            ('被演算子 x+', 'var x: int = 1; x + Baseline'
                            '.AlignToGrid().ShiftX(1.px);')):
        expect(f'{name} => TH014', extra(expr), ['TH014'])
    expect('括弧 unsafe raw_pt => TH014',
           'unsafe(RawPoints) ' + extra(
               '(raw_pt(0).AlignToGrid()).ShiftX(1.px);'),
           ['TH014'])

    # --- 文脈優先は不変 ---
    expect('文脈 prep => TH022',
           'prep { Baseline.AlignToGrid().ShiftX(1.px); } '
           + glyph(ALIGN), ['TH022'])
    expect('文脈 prep Shift先頭 => TH022',
           'prep { Baseline.ShiftY(1.px).AlignToGrid(); } '
           + glyph(ALIGN), ['TH022'])
    expect('文脈 fn => TH022',
           'fpgm { fn g() { Baseline.AlignToGrid()'
           '.ShiftX(1.px); } } ' + glyph(ALIGN), ['TH022'])
    expect('文脈 複合 => TH032',
           glyph('compose("B" @(0,0)); Baseline.AlignToGrid()'
                 '.ShiftX(1.px);') + ' glyph("B") {}', ['TH032'])
    expect('文脈 複合 Shift先頭 => TH032',
           glyph('compose("B" @(0,0)); Baseline.ShiftY(1.px)'
                 '.AlignToGrid();') + ' glyph("B") {}', ['TH032'])
    expect('文脈 compute Align先頭 => TH056',
           glyph(ALIGN + 'compute { Baseline.AlignToGrid()'
                         '.ShiftX(1.px); }'), ['TH056'])
    expect('文脈 compute Shift->Align => TH056',
           glyph(ALIGN + 'compute { Baseline.ShiftY(1.px)'
                         '.AlignToGrid(); }'), ['TH056'])
    expect('文脈 compute Shift->Shift => TH014',
           glyph(ALIGN + 'compute { VerticalPair.Leftmost'
                         '.Outer.ShiftX(1.px).ShiftX(1.px); }'),
           ['TH014'])
    expect('文脈 制御 Shift->Align => TH056',
           glyph(ALIGN + 'compute { if (true) { Baseline'
                         '.ShiftY(1.px).AlignToGrid(); } }'),
           ['TH056'])
    expect('文脈 when Align連鎖 => TH014',
           glyph(ALIGN + 'when (ppem) { in 9..56 => Baseline'
                         '.AlignToGrid().ShiftX(0.5.px); }'),
           ['TH014'])
    expect('文脈 when Shift連鎖 => TH014 (compiler122是正)',
           glyph(ALIGN + 'when (ppem) { in 9..56 => '
                         'VerticalPair.Leftmost.Inner'
                         '.ShiftX(0.5.px).ShiftX(0.5.px); }'),
           ['TH014'])

    # --- 値文脈: 単独voidと同じコード ---
    for name, src, code in (
            ('宣言', extra('var x: int = Baseline.AlignToGrid()'
                           '.ShiftX(1.px);'), 'TH104'),
            ('宣言 注釈なし', extra('var x = Baseline'
                                    '.AlignToGrid().Foo();'),
             'TH104'),
            ('代入', extra('var x: int = 0; x = Baseline'
                           '.AlignToGrid().ShiftX(1.px);'),
             'TH104'),
            ('複合代入', extra('var x: int = 0; x += Baseline'
                               '.AlignToGrid().ShiftX(1.px);'),
             'TH104'),
            ('条件', glyph(ALIGN + 'compute { if (Baseline'
                                   '.AlignToGrid()'
                                   '.ShiftX(1.px)) '
                                   '{ var y: int = 1; } }'),
             'TH107'),
            ('引数 fn', glyph(ALIGN + 'compute { var y: int = '
                                      'f(Baseline.AlignToGrid()'
                                      '.ShiftX(1.px)); }', FN),
             'TH104'),
            ('引数 cast', extra('var x: int = cast<int>'
                                '(Baseline.AlignToGrid()'
                                '.ShiftX(1.px));', FN), 'TH104'),
            ('引数 幾何', extra('VerticalPair.Leftmost.Outer'
                                '.Shift(Baseline.AlignToGrid()'
                                '.ShiftX(1.px));'), 'TH104'),
            ('添字', glyph(ALIGN + 'compute { tape<int, 4> arr; '
                                   'var y: int = arr[Baseline'
                                   '.AlignToGrid()'
                                   '.ShiftX(1.px)]; }'), 'TH104'),
            ('比較 宣言', extra('var y: bool = Baseline'
                                '.AlignToGrid().ShiftX(1.px) '
                                '== true;'), 'TH023'),
            ('比較 文形', extra('Baseline.AlignToGrid()'
                                '.ShiftX(1.px) == true;'),
             'TH027'),
            ('単項 宣言', extra('var y: bool = !Baseline'
                                '.AlignToGrid().ShiftX(1.px);'),
             'TH024'),
            ('算術 宣言', extra('var y: int = 1 + Baseline'
                                '.AlignToGrid().ShiftX(1.px);'),
             'TH104')):
        expect(f'値文脈 {name} => {code}', src, [code])

    # --- 第一呼出・第二引数の既存エラー優先は不変 ---
    for name, src, code in (
            ('未知ヘッド', extra('Foo.Bar.AlignToGrid()'
                                 '.ShiftX(1.px);'), 'TH004'),
            ('括弧 未知ヘッド', extra('(Foo.AlignToGrid())'
                                      '.ShiftX(1.px);'), 'TH004'),
            ('不適合先頭', extra('VerticalPair.Leftmost'
                                 '.ShiftX(1.px).AlignToGrid();'),
             'TH014'),
            ('引数型先頭', extra('Baseline.ShiftX(1)'
                                 '.AlignToGrid();'), 'TH104'),
            ('引数個数先頭', extra('Baseline.AlignToGrid(1)'
                                   '.ShiftX(1.px);'), 'TH016'),
            ('raw_pt unsafeなし', extra('raw_pt(0)'
                                        '.AlignToGrid()'
                                        '.ShiftX(1.px);'),
             'TH007'),
            ('括弧 raw_pt unsafeなし',
             extra('(raw_pt(0).AlignToGrid())'
                   '.ShiftX(1.px);'), 'TH007'),
            ('第二引数 未知名前', extra('Baseline.AlignToGrid()'
                                        '.ShiftX(zz);'), 'TH010'),
            ('メンバー参照', extra('Baseline.AlignToGrid()'
                                   '.Foo;'), 'TH027'),
            ('添字参照', extra('Baseline.AlignToGrid()[0];'),
             'TH027')):
        expect(f'優先 {name} => {code}', src, [code])

    # --- 正常近傍の受理とバイト不変 (是正前実測ハッシュ) ---
    for name, src, want in (
            ('align', glyph(ALIGN), '9d2643200f39f2b7'),
            ('H baseline', 'glyph("H") { ' + V
                           + 'Baseline.AlignToGrid(); }',
             'a2a4f73a4b8842ee'),
            ('shift', extra('Baseline.ShiftY(1.px);'),
             'fd99cf3e73a6047f'),
            ('括弧セレクタ', glyph('(VerticalPair.Leftmost)'
                                   '.AlignToGrid(); ' + H),
             '9d2643200f39f2b7'),
            ('when', glyph(ALIGN + 'when (ppem) { in 9..56 => '
                                   'VerticalPair.Leftmost.Inner'
                                   '.ShiftX(0.5.px); }'),
             '3fd8f6b95c8d17da'),
            ('compute shift',
             glyph(ALIGN + 'compute { VerticalPair.Leftmost'
                           '.Outer.ShiftX(1.px); }'),
             '780f94c93e23bcf0'),
            ('constrain', TOK + glyph(
                'VerticalPair.Leftmost.Width'
                '.ConstrainTo(Tokens.W); ' + H),
             '30801bf58948c3ca'),
            ('別名', extra('val e = Baseline; e.AlignToGrid();'),
             '9d2643200f39f2b7')):
        r = expect(f'バイト不変 {name}', src, [])
        got = hashlib.sha256(r.font_bytes or b'').hexdigest()[:16]
        check(f'バイト不変 {name} hash', got == want,
              f'({got} want={want})')

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f'{passed}/{len(RESULTS)} PASS')
    return 0 if passed == len(RESULTS) else 1


if __name__ == '__main__':
    sys.exit(main())
