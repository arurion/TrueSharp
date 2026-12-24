#!/usr/bin/env python3
"""compiler117 系統B: void幾何呼出を被演算子とする式文の
素通り受理・診断化けの是正。

テーマ (compiler116残FAIL): void同士比較文形の TH004 化けと
メンバー参照形の診断振分けのうち、安全側でない形を実測で
選んだ。メンバー参照形 Baseline.AlignToGrid().Foo; は TH027
で診断自体は出ていたが、void同士比較文形の実測で素通り受理
が見つかった。

実測 (是正前): Baseline.AlignToGrid() == fv(); が受理され
生成バイトまで出た (== f(1); / == fb(); / == (fv()); /
== !fv(); / == cast<int>(1);、Touch先頭、+ - * && || & |
< > != 等の他演算子、別名レシーバ、unsafeブロック内、
(Baseline) 括弧レシーバ、連鎖・メンバー経由の比較も同型)。
void同士 (Align == Align) と Shift系先頭の比較文形は
geometry Checker の TH004 に化け、ConstrainTo先頭は生成段の
TH005 に化けて font_bytes が生成されていた。raw_pt の
Align比較文形 (unsafe時) と Align.Foo; 経由も受理された。
一方、相手がリテラル・名前の形 (Align == true;) は TH027、
宣言等の値文脈 (var y: bool = Align == Align;) は TH023、
fv() == Align; は TH023 だった。

根は type_stage の TH027 免除が「幾何メソッド名を含み ')'
で終わる文」全体に掛かっていたこと。ExprStmt (仕様5.1) で
許されるのはトップレベルの幾何呼出だけなので、免除を
「幾何呼出で終わる受信チェーンちょうど」の文形に狭め、
文内に既に致命診断が記録されている形 (文脈優先 TH022 /
TH032 / TH056、連鎖 TH014、引数 TH016 / TH104、名前
TH010 / TH057、構文 TH001、ForUpdate比較 TH023) は従来
コードを維持する。被演算子形は相手によらず TH027
(Align == true; と一致)、値文脈の TH023 は不変。
新規診断コードなし。正常入力の生成バイトは不変。
旧期待追随は test_compiler107_residual_b の
!Baseline.ShiftY; 1件 (TH004 -> TH027、!Align と一致) のみ。

残FAIL境界 (本是正の対象外): メンバー参照形
Baseline.AlignToGrid().Foo; の TH027 とセレクタ .Foo の
TH014、fv().Foo; の TH004 の振分け、when腕Shift連鎖の
TH001、二重括弧形の TH001 は従来どおり。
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
FN = ('fpgm { fn f(p: int) -> int { return p; } fn fv() { } '
      'fn fb() -> bool { return true; } } ')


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
    # --- 素通り受理だった形 (是正前 exit 0・生成あり) ---
    for name, expr in (
            ('Align == fv()', 'Baseline.AlignToGrid() == fv();'),
            ('Align == f(1)', 'Baseline.AlignToGrid() == f(1);'),
            ('Align == fb()', 'Baseline.AlignToGrid() == fb();'),
            ('Align == (fv())',
             'Baseline.AlignToGrid() == (fv());'),
            ('Align == !fv()', 'Baseline.AlignToGrid() == !fv();'),
            ('Align == cast',
             'Baseline.AlignToGrid() == cast<int>(1);'),
            ('Touch == fv()', 'Baseline.Touch() == fv();'),
            ('別名 Align == fv()',
             'val e = Baseline; e.AlignToGrid() == fv();'),
            ('括弧レシーバ Align == fv()',
             '(Baseline).AlignToGrid() == fv();'),
            ('連鎖比較 Align.ShiftX == fv()',
             'Baseline.AlignToGrid().ShiftX(1.px) == fv();'),
            ('メンバー経由 Align.Foo == fv()',
             'Baseline.AlignToGrid().Foo == fv();'),
            ('unsafe内 Align == fv()',
             'unsafe(RawPoints) { Baseline.AlignToGrid()'
             ' == fv(); }')):
        expect(f'受理是正 {name} => TH027', extra(expr, FN),
               ['TH027'])
    for op in ('+', '-', '*', '&&', '||', '&', '|', '<', '>',
               '!=', '<=', '>='):
        expect(f'受理是正 Align {op} fv() => TH027',
               extra(f'Baseline.AlignToGrid() {op} fv();', FN),
               ['TH027'])
    expect('受理是正 raw Align == true (unsafe) => TH027',
           'unsafe(RawPoints) ' + extra(
               'raw_pt(0).AlignToGrid() == true;'), ['TH027'])
    expect('受理是正 raw Align.Foo; (unsafe) => TH027',
           'unsafe(RawPoints) ' + extra(
               'raw_pt(0).AlignToGrid().Foo;'), ['TH027'])

    # --- TH004 / TH005 化けだった比較文形 ---
    for name, expr in (
            ('Align == Align',
             'Baseline.AlignToGrid() == Baseline.AlignToGrid();'),
            ('Align != Touch',
             'Baseline.AlignToGrid() != Baseline.Touch();'),
            ('Align < Align',
             'Baseline.AlignToGrid() < Baseline.AlignToGrid();'),
            ('ShiftY == fv()', 'Baseline.ShiftY(1.px) == fv();'),
            ('ShiftY == Align',
             'Baseline.ShiftY(1.px) == Baseline.AlignToGrid();'),
            ('Shift == fv()',
             'VerticalPair.Leftmost.Outer.Shift(1.px) == fv();'),
            ('true == ShiftY', 'true == Baseline.ShiftY(1.px);'),
            ('!ShiftY', '!Baseline.ShiftY(1.px);'),
            ('x + ShiftY',
             'var x: int = 1; x + Baseline.ShiftY(1.px);'),
            ('!(Align == Align)',
             '!(Baseline.AlignToGrid()'
             ' == Baseline.AlignToGrid());'),
            ('true && Align == fv()',
             'true && Baseline.AlignToGrid() == fv();')):
        expect(f'化け是正 {name} => TH027', extra(expr, FN),
               ['TH027'])
    expect('化け是正 Constrain == fv() => TH027 (生成なし)',
           TOK + glyph('VerticalPair.Leftmost.Width'
                       '.ConstrainTo(Tokens.W) == fv(); ' + H, FN),
           ['TH027'])
    expect('化け是正 compute Shift == fv() => TH027',
           glyph(ALIGN + 'compute { Baseline.ShiftY(1.px)'
                         ' == fv(); }', FN), ['TH027'])
    expect('化け是正 compute Shift == Shift => TH027',
           glyph(ALIGN + 'compute { Baseline.ShiftY(1.px)'
                         ' == Baseline.ShiftY(1.px); }'), ['TH027'])

    # --- 既に正しかった振分けは不変 ---
    for name, src, code in (
            ('Align == true 文形',
             extra('Baseline.AlignToGrid() == true;'), 'TH027'),
            ('fv() == Align 文形',
             extra('fv() == Baseline.AlignToGrid();', FN),
             'TH023'),
            ('f(1) == ShiftY 文形',
             extra('f(1) == Baseline.ShiftY(1.px);', FN),
             'TH023'),
            ('宣言 void == void',
             extra('var y: bool = Baseline.AlignToGrid()'
                   ' == Baseline.AlignToGrid();'), 'TH023'),
            ('宣言 void == fv()',
             extra('var y: bool = Baseline.AlignToGrid()'
                   ' == fv();', FN), 'TH023'),
            ('条件 void == void',
             glyph(ALIGN + 'compute { if (Baseline.AlignToGrid()'
                           ' == Baseline.AlignToGrid())'
                           ' { var y: int = 1; } }'), 'TH023'),
            ('メンバー参照 void.Foo; (残FAIL振分け)',
             extra('Baseline.AlignToGrid().Foo;'), 'TH027'),
            ('メンバー参照 fv().Foo; (残FAIL振分け)',
             extra('fv().Foo;', FN), 'TH004'),
            ('セレクタ.Foo;',
             extra('Baseline.Foo;'), 'TH014')):
        expect(f'不変 {name} => {code}', src, [code])

    # --- 文脈優先は不変 ---
    for name, src, code in (
            ('prep Align == fv()',
             'prep { Baseline.AlignToGrid() == fv(); } '
             + glyph(ALIGN, FN), 'TH022'),
            ('fn Align == Align',
             'fpgm { fn g() { Baseline.AlignToGrid()'
             ' == Baseline.AlignToGrid(); } } ' + glyph(ALIGN),
             'TH022'),
            ('複合 Align == fv()',
             glyph('compose("B" @(0,0)); Baseline.AlignToGrid()'
                   ' == fv();', FN) + ' glyph("B") {}', 'TH032'),
            ('compute Align == fv()',
             glyph(ALIGN + 'compute { Baseline.AlignToGrid()'
                           ' == fv(); }', FN), 'TH056'),
            ('when Shift == fv()',
             glyph(ALIGN + 'when (ppem) { in 9..56 => '
                           'VerticalPair.Leftmost.Inner'
                           '.ShiftX(0.5.px) == fv(); }', FN),
             'TH001'),
            ('ForUpdate Shift == fv()',
             glyph(ALIGN + 'compute { for (var i: int = 0;'
                           ' i < 1; VerticalPair.Leftmost.Outer'
                           '.ShiftX(1.px) == fv()) { } }', FN),
             'TH023'),
            ('ForUpdate Align == fv()',
             glyph(ALIGN + 'compute { for (var i: int = 0;'
                           ' i < 1; Baseline.AlignToGrid()'
                           ' == fv()) { } }', FN), 'TH056')):
        expect(f'文脈 {name} => {code}', src, [code])

    # --- 第一呼出・相手側の既存エラー優先は不変 ---
    for name, src, code in (
            ('未知ヘッド文形',
             extra('Foo.Bar.AlignToGrid();'), 'TH004'),
            ('未知ヘッド連鎖',
             extra('Foo.AlignToGrid().ShiftX(1.px);'), 'TH004'),
            ('不適合先頭 == fv()',
             extra('VerticalPair.Leftmost.ShiftX(1.px)'
                   ' == fv();', FN), 'TH014'),
            ('引数個数先頭 == fv()',
             extra('Baseline.AlignToGrid(1) == fv();', FN),
             'TH016'),
            ('引数型先頭 == fv()',
             extra('Baseline.ShiftX(1) == fv();', FN), 'TH104'),
            ('相手 引数個数',
             extra('Baseline.AlignToGrid() == fv(1);', FN),
             'TH016'),
            ('相手 未知名前',
             extra('Baseline.AlignToGrid() == f(zz);', FN),
             'TH010'),
            ('相手 未知関数',
             extra('Baseline.AlignToGrid() == zz();'), 'TH057'),
            ('raw_pt unsafeなし == fv()',
             extra('raw_pt(0).AlignToGrid() == fv();', FN),
             'TH007'),
            ('裸 AlignToGrid();',
             extra('AlignToGrid();'), 'TH010'),
            ('x(Align);',
             extra('var x: int = 1; x(Baseline.AlignToGrid());'),
             'TH065'),
            ('1.Align 文形', extra('1.AlignToGrid();'), 'TH004'),
            ('f(1).Align 文形',
             extra('f(1).AlignToGrid();', FN), 'TH059'),
            ('連鎖文形',
             extra('Baseline.AlignToGrid().ShiftX(1.px);'),
             'TH014')):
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
    expect('正常 ForUpdate Shift 文形',
           glyph(ALIGN + 'compute { for (var i: int = 0; i < 1;'
                         ' VerticalPair.Leftmost.Outer'
                         '.ShiftX(1.px)) { } }'), [])
    expect('正常 fv(); 文形', extra('fv();', FN), [])

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f'{passed}/{len(RESULTS)} PASS')
    return 0 if passed == len(RESULTS) else 1


if __name__ == '__main__':
    sys.exit(main())
