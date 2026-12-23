#!/usr/bin/env python3
"""compiler108 系統B: prep/fn の裸文形 Tokens.W 幾何呼出の素通り是正。

テーマ (compiler107 残FAIL): prep/fn の裸文形
Tokens.W.AlignToGrid(); の素通り、stab 例外左辺の TH004 化け、
plain350/358 境界。plain350/358 は拒否方向の振分け境界で
受理がなく、stab 例外左辺も診断化け (拒否方向) である一方、
裸 Tokens 文形は受理されて生成まで届く安全側でない素通り
だったため 1 テーマとして選んだ。仕様 5.5.4 節: prep/fpgm
内では幾何操作メソッド・頂点変位を全面的に禁止し TH022 を
送出する (Tokens.val の通常の px/funits 読み出しは合法)。
複合グリフでは TH032、グリフ内では非セレクタレシーバの
TH014 (Width/Height 終端連鎖は TH004) が既存挙動。

実測 (是正前): prep の Tokens.W/H の AlignToGrid / Touch /
ConstrainTo / Width.ConstrainTo / Height.ConstrainTo、fn の
それらに加え ShiftX / ShiftY / Shift が受理され、生成
フォントは空の prep と同一バイト (幾何操作が黙って落ちた)。
未宣言トークン Tokens.ZZ、Tokens.AlignToGrid()、
Tokens.W.Width.AlignToGrid()、Tokens.W.Outer.AlignToGrid()、
引数個数違い AlignToGrid(1)、ConstrainTo(Tokens.ZZ) /
ConstrainTo(1)、InterpolateBetween() も prep/fn で受理。
prep の ShiftX/ShiftY/Shift のみ TH004 に化けていた
(fv().ShiftX(1.px); 等の他レシーバは prep TH022)。
被演算子形 !Tokens.W.AlignToGrid(); (compiler107)、
括弧形 (Tokens.W).AlignToGrid();、複合の裸文形は既に
TH022/TH032 だった。根は context_geo_stage の Tokens 連鎖
検出が被演算子位置 (operand_prefix_ok) のみに限られ、
文頭 (セグメント先頭) の裸文形を見ていなかったこと
(連鎖走査は合法な Tokens.W 値使用のため Tokens を除外)。

是正: context_geo_stage の Tokens 連鎖検出に文頭位置
(セグメント先頭) を加えた。値文脈 (宣言右辺・代入・
条件・return・for ヘッダ) の既存コード TH059/TH015/
TH021、後続演算子形 TH027、未知メソッド TH027、
Tokens.W 値読みの合法性は不変。未知引数 zz は文脈禁止が
優先して TH022/TH032 (他レシーバ・被演算子形と一致)。
新規診断コードなし。正常入力の生成バイトは不変。
旧期待追随なし。

残FAIL境界 (本是正の対象外): stab 例外左辺の非セレクタ
TH004 化け、vp.Outer[0] の値使用の素通り、plain350/358
文面重なり、不適合レシーバ呼出同士の比較の振分け、
幾何ヘッド tape 長 TH022 優先、大域 tape 前方 .length
TH044 は従来どおり残FAIL。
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
      'fn fv() { } fn fvi(a: int) { } } ')
TOK = 'tokens { val W = 800.funits; val H = 600.funits; } '


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def expect(name, src, codes):
    r = fullpath.compile_source(src)
    ok = r.codes == codes and bool(r.font_bytes) == (not codes)
    check(name, ok, f"({r.codes} want={codes})")
    return r


def glyph(body):
    return FN + TOK + f'glyph("A") {{ {body} {ALIGN} }}'


def prep(body):
    return FN + TOK + f'prep {{ {body} }} glyph("A") {{ {ALIGN} }}'


def fnbody(body):
    return (TOK + f'fpgm {{ fn fv() {{ }} '
            f'fn my_fn() -> int {{ return 3; }} '
            f'fn fvi(a: int) {{ }} '
            f'fn f() {{ {body} }} }} glyph("A") {{ {ALIGN} }}')


def comp(body):
    return (FN + TOK + f'glyph("B") {{ {ALIGN} }} glyph("A") '
            f'{{ compose("B" @(0, 0)); {body} }}')


METHODS = (
    'AlignToGrid()', 'Touch()', 'ShiftX(1.px)', 'ShiftY(1.px)',
    'Shift(1.px, 2.px)', 'ConstrainTo(Tokens.W)',
    'Width.ConstrainTo(Tokens.W)',
    'Height.ConstrainTo(Tokens.H)',
    'InterpolateBetween(raw_pt(0), raw_pt(1))',
    'InterpolateBetween()')


def main() -> int:
    # --- 裸文形の全メソッド: prep/fn は TH022 (是正前は受理、
    #     prep の Shift 系のみ TH004 化け) ---
    for ctx, fn in (('prep', prep), ('fn', fnbody)):
        for tok in ('W', 'H'):
            for m in METHODS:
                expect(f'{ctx} Tokens.{tok}.{m}; TH022',
                       fn(f'Tokens.{tok}.{m};'), ['TH022'])

    # --- 連鎖・引数の変種も文脈禁止 (是正前は受理) ---
    for ctx, fn in (('prep', prep), ('fn', fnbody)):
        for name, body in (
                ('Tokens.ZZ.Align', 'Tokens.ZZ.AlignToGrid();'),
                ('Tokens.Align', 'Tokens.AlignToGrid();'),
                ('Tokens.W.Width.Align',
                 'Tokens.W.Width.AlignToGrid();'),
                ('Tokens.W.Height.Align',
                 'Tokens.W.Height.AlignToGrid();'),
                ('Tokens.W.Outer.Align',
                 'Tokens.W.Outer.AlignToGrid();'),
                ('Tokens.W.Leftmost.Align',
                 'Tokens.W.Leftmost.AlignToGrid();'),
                ('Tokens.Width.Align',
                 'Tokens.Width.AlignToGrid();'),
                ('Tokens.W.Align.Align',
                 'Tokens.W.AlignToGrid.AlignToGrid();'),
                ('Tokens.W.Align(1)', 'Tokens.W.AlignToGrid(1);'),
                ('Tokens.W.Touch(1)', 'Tokens.W.Touch(1);'),
                ('Tokens.W.ShiftX()', 'Tokens.W.ShiftX();'),
                ('Tokens.W.ConstrainTo(1)',
                 'Tokens.W.ConstrainTo(1);'),
                ('Tokens.W.ConstrainTo(Tokens.ZZ)',
                 'Tokens.W.ConstrainTo(Tokens.ZZ);'),
                ('Tokens.W.Width.ConstrainTo()',
                 'Tokens.W.Width.ConstrainTo();'),
                ('Tokens.W.Align(zz)',
                 'Tokens.W.AlignToGrid(zz);'),
                ('if内', 'if (true) { Tokens.W.AlignToGrid(); }'),
                ('else内',
                 'if (true) { } else '
                 '{ Tokens.W.AlignToGrid(); }'),
                ('while内',
                 'while (true) { Tokens.W.AlignToGrid(); '
                 'break; }'),
                ('素ブロック内', '{ Tokens.W.AlignToGrid(); }'),
                ('後続文あり', 'Tokens.W.AlignToGrid(); fv();'),
                ('先行文あり', 'fv(); Tokens.W.AlignToGrid();')):
            expect(f'{ctx} {name}; TH022', fn(body), ['TH022'])

    # --- 複合は TH032 (裸文形は従来どおり、未知引数は
    #     文脈禁止優先へ揃えた) ---
    for m in METHODS:
        expect(f'複合 Tokens.W.{m}; TH032',
               comp(f'Tokens.W.{m};'), ['TH032'])
    expect('複合 Tokens.W.Align(zz); TH032',
           comp('Tokens.W.AlignToGrid(zz);'), ['TH032'])
    expect('複合 Tokens.ZZ.Align; TH032',
           comp('Tokens.ZZ.AlignToGrid();'), ['TH032'])

    # --- グリフ内の既存コード不変 ---
    for m in METHODS:
        code = 'TH004' if m.startswith(('Width.', 'Height.')) \
            else 'TH014'
        expect(f'glyph Tokens.W.{m}; {code}',
               glyph(f'Tokens.W.{m};'), [code])

    # --- 優先順位・値文脈の不変 ---
    for ctx, fn, ret in (('prep', prep, 'TH015'),
                         ('fn', fnbody, 'TH021')):
        for name, body, code in (
                ('Tokens.W.Foo', 'Tokens.W.Foo();', 'TH027'),
                ('Tokens.W.Width.Foo',
                 'Tokens.W.Width.Foo();', 'TH027'),
                ('Tokens.W; 単独文', 'Tokens.W;', 'TH027'),
                ('Tokens.W.Align==true',
                 'Tokens.W.AlignToGrid() == true;', 'TH027'),
                ('val y = Tokens.W.Align',
                 'val y = Tokens.W.AlignToGrid();', 'TH059'),
                ('y = Tokens.W.Align',
                 'var y: int = 1; y = Tokens.W.AlignToGrid();',
                 'TH059'),
                ('if (Tokens.W.Align)',
                 'if (Tokens.W.AlignToGrid()) { }', 'TH059'),
                ('for更新 Tokens.W.Align',
                 'for (var i: int = 0; i < 3; '
                 'Tokens.W.AlignToGrid()) { }', 'TH059'),
                ('return Tokens.W.Align',
                 'return Tokens.W.AlignToGrid();', ret),
                ('fvi(Tokens.W.Align)',
                 'fvi(Tokens.W.AlignToGrid());', 'TH022'),
                ('!Tokens.W.Align',
                 '!Tokens.W.AlignToGrid();', 'TH022'),
                ('(Tokens.W).Align',
                 '(Tokens.W).AlignToGrid();', 'TH022'),
                ('when Tokens.W.Align',
                 'when (ppem) { in 8..60 => '
                 'Tokens.W.AlignToGrid(); }', 'TH022')):
            expect(f'{ctx} 優先不変 {name}; {code}',
                   fn(body), [code])

    # --- 正常近傍の受理 (Tokens 値読みは合法) ---
    for name, src in (
            ('prep fv();', prep('fv();')),
            ('prep val y = Tokens.W;', prep('val y = Tokens.W;')),
            ('prep if Tokens.W==Tokens.W',
             prep('if (Tokens.W == Tokens.W) { fv(); }')),
            ('fn val y = Tokens.W;', fnbody('val y = Tokens.W;')),
            ('glyph val t: TokenRef = Tokens.W;',
             glyph('val t: TokenRef = Tokens.W;')),
            ('glyph vp.Align;',
             glyph('val vp = VerticalPair.Leftmost; '
                   'vp.AlignToGrid();')),
            ('複合 val y = Tokens.W;',
             comp('val y = Tokens.W;'))):
        expect(f'正常 {name}; 受理', src, [])

    # --- 正常入力バイト不変 (是正前実測ハッシュ) ---
    for name, src, want in (
            ('Alignのみ', f'glyph("A") {{ {ALIGN} }}',
             '9d2643200f39f2b7'),
            ('prep fv();', prep('fv();'), '1c66bfc3997633f0'),
            ('prep 空', prep(''), 'eadf0f3da97ae1be'),
            ('prep val y = Tokens.W;', prep('val y = Tokens.W;'),
             '638f0945562e905c'),
            ('prep if Tokens.W==Tokens.W',
             prep('if (Tokens.W == Tokens.W) { fv(); }'),
             '5ab99e590a78398e')):
        r = expect(f'バイト不変 {name}', src, [])
        got = hashlib.sha256(r.font_bytes or b'').hexdigest()[:16]
        check(f'バイト不変 {name} hash', got == want,
              f'({got} want={want})')

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f'{passed}/{len(RESULTS)} PASS')
    return 0 if passed == len(RESULTS) else 1


if __name__ == '__main__':
    sys.exit(main())
