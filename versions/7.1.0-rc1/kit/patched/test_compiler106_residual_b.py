#!/usr/bin/env python3
"""compiler106 系統B: 添字でない非セレクタレシーバの幾何
メソッド呼出文の素通り是正。

テーマ (compiler105 残FAIL候補): 添字でない非セレクタ
レシーバ形・式文形の素通り、plain350/358 診断振分け境界。
plain350/358 は拒否方向の振分け境界で受理はなかったが、
添字でない非セレクタレシーバの幾何メソッド呼出文が受理
され、生成バイトが宣言のみと同一 (黙って落ちる no-op)
だったため 1 テーマとして選んだ。仕様 3.6 節: セレクタ型
ごとの認可メンバー表に不適合な呼び出しは TH014。void 呼出
結果・括弧付き非セレクタ式・メンバー呼出結果はいずれも
セレクタ型ではない (スカラー x.AlignToGrid(); は従来も
TH014、非 void 呼出結果 my_fn().AlignToGrid(); は TH059)。
文脈優先は prep/fpgm TH022・複合 TH032・compute/制御の
静的操作 TH056。

実測 (是正前): glyph/compute/制御/unsafe 内・prep・複合
グリフ・fn 本体の fv().AlignToGrid(); (void 呼出結果、
ShiftX/Touch/Width.ConstrainTo 含む)、(1)/(true)/(ppem)/
(1.px)/(-x)/(!true)/(arr.length)/(cast<int>(1))/(1+2) 等の
括弧付き非セレクタ、vp.Outer()/Tokens.W() のメンバー呼出
結果が受理されフォントが生成された。fv().InterpolateBetween
形は raw_pt 引数の TH007、prep/fn の fv().ShiftX・(1).ShiftX
形は TH004 に化けていた。値文脈では既に TH059/TH104/TH107、
when 腕では TH014 だった。

是正: geometry_type_stage の parse_call が呼出結果・括弧
付きレシーバを消費し、process_call が文形の void 呼出結果・
括弧付き非セレクタ・メンバー呼出結果を TH014 とする。
context_geo_stage も同形を文脈禁止 TH022/TH032 として検出
する。新規診断コードなし。非 void 呼出結果 TH059・未知
呼出 TH057・変数呼出 TH065・引数個数 TH016・関数識別子
TH058・未知ヘッド TH010/TH004・セレクタ基底 TH004・
raw_pt TH007・括弧付きセレクタ (Baseline)/(vp) の受理と
生成・値文脈の既存コードは不変。正常入力の生成バイトは
不変。

残FAIL境界 (本是正の対象外): 式文形 !fv().AlignToGrid(); /
!arr[0].AlignToGrid(); / !(1).AlignToGrid();、演算子後置の
裸レシーバ !true.AlignToGrid(); / x+1.AlignToGrid();、
prep/fn の裸 Tokens.W.AlignToGrid(); の素通り、不適合
レシーバ呼出同士の比較の振分け、stab 例外左辺の非セレクタ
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
      'fn fv() { } fn fvi(a: int) { } } ')
TOK = 'tokens { val W = 800.funits; } '
PRE = ('var x: int = 1; tape<int, 4> arr; '
       'val vp = VerticalPair.Leftmost; '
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
    # --- void 呼出結果レシーバ文形 (是正前は受理・no-op) ---
    for name, body in (
            ('fv().Align', PRE + 'fv().AlignToGrid();'),
            ('fv().ShiftX', PRE + 'fv().ShiftX(1.px);'),
            ('fv().ShiftY', PRE + 'fv().ShiftY(1.px);'),
            ('fv().Shift', PRE + 'fv().Shift(1.px);'),
            ('fv().Touch', PRE + 'fv().Touch();'),
            ('fv().ConstrainTo',
             PRE + 'fv().ConstrainTo(Tokens.W);'),
            ('fv().Width.ConstrainTo',
             PRE + 'fv().Width.ConstrainTo(Tokens.W);'),
            ('fv().Height.ConstrainTo',
             PRE + 'fv().Height.ConstrainTo(Tokens.W);'),
            ('fv().InterpolateBetween',
             PRE + 'fv().InterpolateBetween'
                   '(raw_pt(0), raw_pt(1));'),
            ('fvi(1).Align', PRE + 'fvi(1).AlignToGrid();'),
            ('vp.Outer().Align',
             PRE + 'vp.Outer().AlignToGrid();'),
            ('Tokens.W().Align',
             PRE + 'Tokens.W().AlignToGrid();')):
        expect(f'void/メンバー呼出 {name}; TH014', glyph(body),
               ['TH014'])

    # --- 括弧付き非セレクタレシーバ文形 ---
    for name, body in (
            ('(1).Align', PRE + '(1).AlignToGrid();'),
            ('((1)).Align', PRE + '((1)).AlignToGrid();'),
            ('(true).Align', PRE + '(true).AlignToGrid();'),
            ('(false).ShiftX', PRE + '(false).ShiftX(1.px);'),
            ('(ppem).Align', PRE + '(ppem).AlignToGrid();'),
            ('(1.px).Align', PRE + '(1.px).AlignToGrid();'),
            ('(-x).Align', PRE + '(-x).AlignToGrid();'),
            ('(!true).Align', PRE + '(!true).AlignToGrid();'),
            ('(~x).Align', PRE + '(~x).AlignToGrid();'),
            ('(+x).Align', PRE + '(+x).AlignToGrid();'),
            ('(x+1).Align', PRE + '(x+1).AlignToGrid();'),
            ('(1+2).Align', PRE + '(1+2).AlignToGrid();'),
            ('(arr.length).Align',
             PRE + '(arr.length).AlignToGrid();'),
            ('(cast<int>(1)).Align',
             PRE + '(cast<int>(1)).AlignToGrid();'),
            ('(1).Width.ConstrainTo',
             PRE + '(1).Width.ConstrainTo(Tokens.W);'),
            ('(Tokens.W).Align',
             PRE + '(Tokens.W).AlignToGrid();'),
            ('(t).Align', PRE + '(t).AlignToGrid();')):
        expect(f'括弧付き {name}; TH014', glyph(body), ['TH014'])

    # --- 文脈優先 ---
    for name, src, code in (
            ('compute fv().Align',
             compute(PRE + 'fv().AlignToGrid();'), 'TH056'),
            ('compute fv().ShiftX',
             compute(PRE + 'fv().ShiftX(1.px);'), 'TH014'),
            ('compute (1).Align',
             compute(PRE + '(1).AlignToGrid();'), 'TH056'),
            ('compute (1).ShiftX',
             compute(PRE + '(1).ShiftX(1.px);'), 'TH014'),
            ('glyph if fv().Align',
             glyph(PRE + 'if (true) { fv().AlignToGrid(); }'),
             'TH056'),
            ('glyph if (1).ShiftX',
             glyph(PRE + 'if (true) { (1).ShiftX(1.px); }'),
             'TH014'),
            ('while fv().Align',
             glyph(PRE + 'while (false) { fv().AlignToGrid(); }'),
             'TH056'),
            ('unsafe fv().Align',
             glyph(PRE + 'unsafe(RawPoints) '
                         '{ fv().AlignToGrid(); }'), 'TH014'),
            ('unsafe (1).Align',
             glyph(PRE + 'unsafe(RawPoints) '
                         '{ (1).AlignToGrid(); }'), 'TH014'),
            ('when fv().Align',
             glyph(PRE + 'when (ppem) { in 8..60 => '
                         'fv().AlignToGrid(); }'), 'TH014'),
            ('when fv().ShiftX',
             glyph(PRE + 'when (ppem) { in 8..60 => '
                         'fv().ShiftX(1.px); }'), 'TH014'),
            ('when (1).ShiftX',
             glyph(PRE + 'when (ppem) { in 8..60 => '
                         '(1).ShiftX(1.px); }'), 'TH014'),
            ('prep fv().Align',
             FN + TOK + f'prep {{ fv().AlignToGrid(); }} '
                        f'glyph("A") {{ {ALIGN} }}', 'TH022'),
            ('prep fv().ShiftX',
             FN + TOK + f'prep {{ fv().ShiftX(1.px); }} '
                        f'glyph("A") {{ {ALIGN} }}', 'TH022'),
            ('prep (1).Align',
             FN + TOK + f'prep {{ (1).AlignToGrid(); }} '
                        f'glyph("A") {{ {ALIGN} }}', 'TH022'),
            ('prep (1).ShiftX',
             FN + TOK + f'prep {{ (1).ShiftX(1.px); }} '
                        f'glyph("A") {{ {ALIGN} }}', 'TH022'),
            ('prep (x).Align',
             FN + TOK + f'prep {{ var x: int = 1; '
                        f'(x).AlignToGrid(); }} '
                        f'glyph("A") {{ {ALIGN} }}', 'TH022'),
            ('prep (Tokens.W).Align',
             FN + TOK + f'prep {{ (Tokens.W).AlignToGrid(); }} '
                        f'glyph("A") {{ {ALIGN} }}', 'TH022'),
            ('prep Tokens.W().Align',
             FN + TOK + f'prep {{ Tokens.W().AlignToGrid(); }} '
                        f'glyph("A") {{ {ALIGN} }}', 'TH022'),
            ('prep (my_fn()).Align',
             FN + TOK + f'prep {{ (my_fn()).AlignToGrid(); }} '
                        f'glyph("A") {{ {ALIGN} }}', 'TH022'),
            ('複合 fv().Align',
             FN + TOK + f'glyph("B") {{ {ALIGN} }} glyph("A") '
                        f'{{ compose("B" @(0, 0)); '
                        f'fv().AlignToGrid(); }}', 'TH032'),
            ('複合 fv().ShiftX',
             FN + TOK + f'glyph("B") {{ {ALIGN} }} glyph("A") '
                        f'{{ compose("B" @(0, 0)); '
                        f'fv().ShiftX(1.px); }}', 'TH032'),
            ('複合 (1).Align',
             FN + TOK + f'glyph("B") {{ {ALIGN} }} glyph("A") '
                        f'{{ compose("B" @(0, 0)); '
                        f'(1).AlignToGrid(); }}', 'TH032'),
            ('複合 (x).Align',
             FN + TOK + f'glyph("B") {{ {ALIGN} }} glyph("A") '
                        f'{{ compose("B" @(0, 0)); '
                        f'var x: int = 1; (x).AlignToGrid(); }}',
             'TH032'),
            ('fn fv().Align',
             TOK + f'fpgm {{ fn fv() {{ }} '
                   f'fn f() {{ fv().AlignToGrid(); }} }} '
                   f'glyph("A") {{ {ALIGN} }}', 'TH022'),
            ('fn (1).Align',
             TOK + f'fpgm {{ fn f() {{ (1).AlignToGrid(); }} }} '
                   f'glyph("A") {{ {ALIGN} }}', 'TH022'),
            ('fn (a).Align 引数',
             TOK + f'fpgm {{ fn f(a: int) '
                   f'{{ (a).AlignToGrid(); }} }} '
                   f'glyph("A") {{ {ALIGN} }}', 'TH022'),
            # 文脈禁止が内部診断に優先する形 (是正前は
            # TH059/TH057/TH104 に化けていた)
            ('compute my_fn().Align',
             compute(PRE + 'my_fn().AlignToGrid();'), 'TH056'),
            ('compute zz().Align',
             compute(PRE + 'zz().AlignToGrid();'), 'TH056'),
            ('prep val fv().Align',
             FN + TOK + f'prep {{ val y = fv().AlignToGrid(); }} '
                        f'glyph("A") {{ {ALIGN} }}', 'TH022'),
            ('複合 val fv().Align',
             FN + TOK + f'glyph("B") {{ {ALIGN} }} glyph("A") '
                        f'{{ compose("B" @(0, 0)); '
                        f'val y = fv().AlignToGrid(); }}',
             'TH032')):
        expect(f'文脈 {name}; {code}', src, [code])

    # --- 優先順位の不変 ---
    for name, body, code in (
            ('my_fn().Align', PRE + 'my_fn().AlignToGrid();',
             'TH059'),
            ('my_fn().Width.ConstrainTo',
             PRE + 'my_fn().Width.ConstrainTo(Tokens.W);',
             'TH059'),
            ('zz().Align', PRE + 'zz().AlignToGrid();', 'TH057'),
            ('x().Align', PRE + 'x().AlignToGrid();', 'TH065'),
            ('arr().Align', PRE + 'arr().AlignToGrid();',
             'TH065'),
            ('fv(1).Align 引数個数',
             PRE + 'fv(1).AlignToGrid();', 'TH016'),
            ('fv(zz).Align', PRE + 'fv(zz).AlignToGrid();',
             'TH010'),
            ('(fv()).Align', PRE + '(fv()).AlignToGrid();',
             'TH058'),
            ('(my_fn()).Align', PRE + '(my_fn()).AlignToGrid();',
             'TH058'),
            ('(my_fn).Align', PRE + '(my_fn).AlignToGrid();',
             'TH058'),
            ('(zz).Align', PRE + '(zz).AlignToGrid();', 'TH010'),
            ('(-zz).Align', PRE + '(-zz).AlignToGrid();',
             'TH010'),
            ('(Foo.Bar).Align', PRE + '(Foo.Bar).AlignToGrid();',
             'TH004'),
            ('(arr).Align', PRE + '(arr).AlignToGrid();',
             'TH104'),
            ('Baseline().Align', PRE + 'Baseline().AlignToGrid();',
             'TH004'),
            ('raw_pt(0).Align', PRE + 'raw_pt(0).AlignToGrid();',
             'TH007'),
            ('(raw_pt(0)).Align',
             PRE + '(raw_pt(0)).AlignToGrid();', 'TH007'),
            ('x.Align', PRE + 'x.AlignToGrid();', 'TH014'),
            ('arr[0].Align', PRE + 'arr[0].AlignToGrid();',
             'TH014'),
            ('my_fn()[0].Align', PRE + 'my_fn()[0].AlignToGrid();',
             'TH014'),
            ('fv()[0].Align', PRE + 'fv()[0].AlignToGrid();',
             'TH014'),
            ('fv().Foo()', PRE + 'fv().Foo();', 'TH004')):
        expect(f'優先不変 {name}; {code}', glyph(body), [code])
    for name, src, code in (
            ('prep my_fn().Align',
             FN + TOK + f'prep {{ my_fn().AlignToGrid(); }} '
                        f'glyph("A") {{ {ALIGN} }}', 'TH059'),
            ('prep zz().Align',
             FN + TOK + f'prep {{ zz().AlignToGrid(); }} '
                        f'glyph("A") {{ {ALIGN} }}', 'TH057'),
            ('prep (zz).Align',
             FN + TOK + f'prep {{ (zz).AlignToGrid(); }} '
                        f'glyph("A") {{ {ALIGN} }}', 'TH010'),
            ('複合 my_fn().Align',
             FN + TOK + f'glyph("B") {{ {ALIGN} }} glyph("A") '
                        f'{{ compose("B" @(0, 0)); '
                        f'my_fn().AlignToGrid(); }}', 'TH059'),
            ('fn my_fn().Align',
             TOK + f'fpgm {{ fn my_fn() -> int {{ return 3; }} '
                   f'fn f() {{ my_fn().AlignToGrid(); }} }} '
                   f'glyph("A") {{ {ALIGN} }}', 'TH059')):
        expect(f'優先不変 {name}; {code}', src, [code])

    # --- 値文脈の既存コード不変 ---
    for name, src, code in (
            ('val fv().Align',
             glyph(PRE + 'val y = fv().AlignToGrid();'), 'TH104'),
            ('val (1).Align',
             glyph(PRE + 'val y = (1).AlignToGrid();'), 'TH059'),
            ('val vp.Outer().Align',
             glyph(PRE + 'val y = vp.Outer().AlignToGrid();'),
             'TH014'),
            ('if fv().Align',
             glyph(PRE + 'if (fv().AlignToGrid()) { }'), 'TH107'),
            ('if (1).Align',
             glyph(PRE + 'if ((1).AlignToGrid()) { }'), 'TH059'),
            # compiler116 追随: void 結果への連鎖は void 式として
            # 型付けされるため、比較は単独 void 比較と同じ
            # TH023 (3.4) で、従来の TH104 は連鎖残余が
            # 型付けから漏れた化けだった
            ('比較 fv().Align',
             glyph(PRE + 'var y: bool = fv().AlignToGrid() == '
                         'true;'), 'TH023'),
            ('compute val fv().ShiftX',
             compute(PRE + 'val y = fv().ShiftX(1.px);'),
             'TH104')):
        expect(f'値文脈 {name}; {code}', src, [code])

    # --- 正常近傍の受理 ---
    for name, src in (
            ('fv(); 単独呼出文', glyph(PRE + 'fv();')),
            ('my_fn(); 単独呼出文', glyph(PRE + 'my_fn();')),
            ('fvi(1);', glyph(PRE + 'fvi(1);')),
            ('compute var y = my_fn()',
             compute(PRE + 'var y: int = my_fn();')),
            ('(Baseline).ShiftY',
             glyph('(Baseline).ShiftY(1.px);')),
            ('(vp).Align',
             glyph('val vp = VerticalPair.Leftmost; '
                   '(vp).AlignToGrid();')),
            ('(vp.Outer).Align',
             glyph('val vp = VerticalPair.Leftmost; '
                   '(vp.Outer).AlignToGrid();')),
            ('unsafe (raw_pt(0)).Align',
             glyph('unsafe(RawPoints) '
                   '{ (raw_pt(0)).AlignToGrid(); }')),
            ('prep fv();',
             FN + TOK + f'prep {{ fv(); }} '
                        f'glyph("A") {{ {ALIGN} }}'),
            ('arr.length 値',
             glyph('tape<int, 4> arr; var y: int = arr.length;'))):
        expect(f'正常 {name}; 受理', src, [])

    # --- 正常入力バイト不変 (是正前実測ハッシュ) ---
    for name, src, want in (
            ('Alignのみ', f'glyph("A") {{ {ALIGN} }}',
             '9d2643200f39f2b7'),
            ('fv(); 文', glyph('fv();'), 'ddd06c978a5b26c8'),
            ('my_fn(); 文', glyph('my_fn();'), '10ab983f98820b62'),
            ('(Baseline).ShiftY',
             f'glyph("A") {{ (Baseline).ShiftY(1.px); {ALIGN} }}',
             'fd99cf3e73a6047f'),
            ('unsafe (raw_pt(0)).Align',
             f'glyph("A") {{ unsafe(RawPoints) '
             f'{{ (raw_pt(0)).AlignToGrid(); }} {ALIGN} }}',
             'cf2cc46a3bca8d10'),
            ('prep fv();',
             FN + TOK + f'prep {{ fv(); }} '
                        f'glyph("A") {{ {ALIGN} }}',
             '69a021af27030524')):
        r = expect(f'バイト不変 {name}', src, [])
        got = hashlib.sha256(r.font_bytes or b'').hexdigest()[:16]
        check(f'バイト不変 {name} hash', got == want,
              f'({got} want={want})')

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f'{passed}/{len(RESULTS)} PASS')
    return 0 if passed == len(RESULTS) else 1


if __name__ == '__main__':
    sys.exit(main())
