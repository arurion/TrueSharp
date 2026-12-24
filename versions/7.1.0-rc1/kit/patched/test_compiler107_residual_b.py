#!/usr/bin/env python3
"""compiler107 系統B: 式文形（演算子被演算子位置）の幾何
メソッド呼出の素通り是正。

テーマ (compiler106 残FAIL候補): 式文形の素通り、
演算子後置の裸レシーバ、prep/fn の裸 Tokens.W 形、
plain350/358 診断振分け境界。plain350/358 は拒否方向の
振分け境界で受理はなかったが、幾何メソッド呼出が式文の
演算子被演算子位置にある形 (!fv().AlignToGrid(); /
x + 1.AlignToGrid(); / !vp.AlignToGrid(); 等) が受理され
生成まで届く安全側でない素通りだったため 1 テーマとして
選んだ。仕様 5.1 節: ExprStmt のトップレベルはユーザー
定義関数呼出か幾何ルール呼出に限られ、それ以外は TH027。
非セレクタレシーバは 3.6 節で不適合な呼び出し TH014
(文形・!x.AlignToGrid(); と同じ)、非 void 呼出結果は
TH059、裸 tape 名は TH104。文脈優先は prep/fpgm TH022・
複合 TH032・compute/制御の静的操作 TH056。

実測 (是正前): glyph/unsafe 内の !fv() / !arr[0] / !(1) /
!true / x+1 / 1+2 / -1 / !1.px / !ppem / !arr.length /
!Tokens.W() / !(1).Width.ConstrainTo 等の非セレクタ
レシーバ被演算子形、!my_fn() (非 void)、!vp.AlignToGrid
/ x+vp.AlignToGrid / !vp.Touch / !vp.Width.ConstrainTo 等の
正常セレクタ被演算子形が受理されフォントが生成された
(x + 1.AlignToGrid(); は宣言のみと同一バイト、!fv() 形は
fv() 呼出だけ生成され幾何操作が黙って落ちた)。
compute/制御の Shift 被演算子形も受理。prep/fn/複合では
!1 / x+1 / !(1).Width.ConstrainTo / !Tokens.W /
!my_fn() (TH059 であるべき形) が受理されていた
(文脈検出が .Width 終端・リテラルレシーバ・Tokens 連鎖を
見ていなかった。fv().Width.ConstrainTo(); / 1.AlignToGrid();
の文形も prep/fn で受理されていた)。正常セレクタ連鎖の
被演算子形 (!VerticalPair.Leftmost.AlignToGrid(); 等) は
TH004、((vp.AlignToGrid())); は TH001 に化けていた。

是正: geometry_type_stage が式文の被演算子位置を判定し
(代入・宣言右辺・条件・引数・return・for ヘッダ等の値
文脈は対象外)、process_call が非セレクタレシーバを
TH014 (非 void 呼出結果 TH059・裸 tape 名 TH104)、正常
セレクタの Align/Touch/ConstrainTo 被演算子形を TH027 と
する。parse_call はリテラルレシーバ (1.AlignToGrid()) も
消費する (裸文形の TH004 は不変)。context_geo_stage は
.Width/.Height 終端・リテラルレシーバ・Tokens 被演算子
連鎖を検出して TH022/TH032、非 void 呼出結果被演算子形を
TH059 とする。新規診断コードなし。未知呼出 TH057・変数
呼出 TH065・引数個数 TH016・関数識別子 TH058・未知
ヘッド TH010/TH004・セレクタ基底/連鎖の既存診断・
raw_pt TH007・値文脈の既存コード・when 腕 TH001・
Shift/InterpolateBetween 被演算子形の TH014 は不変。
正常入力の生成バイトは不変。旧期待追随なし。

残FAIL境界 (本是正の対象外): prep/fn の裸文形
Tokens.W.AlignToGrid(); の素通り、stab 例外左辺の
非セレクタ TH004 化け、vp.Outer[0] の値使用の素通り、
plain350/358 文面重なり、不適合レシーバ呼出同士の比較の
振分け、幾何ヘッド tape 長 TH022 優先、大域 tape 前方
.length TH044 は従来どおり残FAIL。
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


def prep(body):
    return FN + TOK + f'prep {{ {body} }} glyph("A") {{ {ALIGN} }}'


def comp(body):
    return (FN + TOK + f'glyph("B") {{ {ALIGN} }} glyph("A") '
            f'{{ compose("B" @(0, 0)); {body} }}')


def fnbody(body):
    return (TOK + f'fpgm {{ fn fv() {{ }} '
            f'fn my_fn() -> int {{ return 3; }} '
            f'fn f() {{ {body} }} }} glyph("A") {{ {ALIGN} }}')


def main() -> int:
    # --- 非セレクタレシーバ被演算子形 (是正前は受理) ---
    for name, body in (
            ('!fv().Align', PRE + '!fv().AlignToGrid();'),
            ('!fv().ShiftX', PRE + '!fv().ShiftX(1.px);'),
            ('x+fv().Align', PRE + 'x + fv().AlignToGrid();'),
            ('x&&fv().Align', PRE + 'x && fv().AlignToGrid();'),
            ('!!fv().Align', PRE + '!!fv().AlignToGrid();'),
            ('(!fv().Align)', PRE + '(!fv().AlignToGrid());'),
            ('(x+fv().Align)', PRE + '(x + fv().AlignToGrid());'),
            ('!arr[0].Align', PRE + '!arr[0].AlignToGrid();'),
            ('x*arr[0].ShiftX', PRE + 'x * arr[0].ShiftX(1.px);'),
            ('!(1).Align', PRE + '!(1).AlignToGrid();'),
            ('!(1).Width.ConstrainTo',
             PRE + '!(1).Width.ConstrainTo(Tokens.W);'),
            ('!true.Align', PRE + '!true.AlignToGrid();'),
            ('x+true.Align', PRE + 'x + true.AlignToGrid();'),
            ('-true.Align', PRE + '-true.AlignToGrid();'),
            ('x+1.Align', PRE + 'x + 1.AlignToGrid();'),
            ('1+2.Align', PRE + '1 + 2.AlignToGrid();'),
            ('-1.Align', PRE + '-1.AlignToGrid();'),
            ('!1.Align', PRE + '!1.AlignToGrid();'),
            ('~1.Align', PRE + '~1.AlignToGrid();'),
            ('!1.px.Align', PRE + '!1.px.AlignToGrid();'),
            ('!ppem.Align', PRE + '!ppem.AlignToGrid();'),
            ('x+ppem.ShiftX', PRE + 'x + ppem.ShiftX(1.px);'),
            ('!arr.length.Align',
             PRE + '!arr.length.AlignToGrid();'),
            ('x+arr.length.Align',
             PRE + 'x + arr.length.AlignToGrid();'),
            ('!Tokens.W().Align',
             PRE + '!Tokens.W().AlignToGrid();'),
            ('!Tokens.W.Align', PRE + '!Tokens.W.AlignToGrid();'),
            ('x==1.Align', PRE + 'x == 1.AlignToGrid();'),
            ('!fvi(1).Align', PRE + '!fvi(1).AlignToGrid();'),
            ('!fv().InterpolateBetween',
             PRE + '!fv().InterpolateBetween'
                   '(raw_pt(0), raw_pt(1));')):
        expect(f'被演算子 {name}; TH014', glyph(body), ['TH014'])

    # --- 正常セレクタ被演算子形は TH027 (5.1 ExprStmt) ---
    for name, body in (
            ('!vp.Align', PRE + '!vp.AlignToGrid();'),
            ('x+vp.Align', PRE + 'x + vp.AlignToGrid();'),
            ('!vp.Touch', PRE + '!vp.Touch();'),
            ('x+vp.Touch', PRE + 'x + vp.Touch();'),
            ('!vp.Width.ConstrainTo',
             PRE + '!vp.Width.ConstrainTo(Tokens.W);'),
            ('(!vp.Align)', PRE + '(!vp.AlignToGrid());'),
            ('((vp.Align))', PRE + '((vp.AlignToGrid()));'),
            ('!VerticalPair.Leftmost.Align',
             PRE + '!VerticalPair.Leftmost.AlignToGrid();'),
            ('!Baseline.Align', PRE + '!Baseline.AlignToGrid();'),
            ('!Contour[0].Extremes.Left.Align',
             PRE + '!Contour[0].Extremes.Left.AlignToGrid();')):
        expect(f'正常セレクタ被演算子 {name}; TH027',
               glyph(body), ['TH027'])

    # --- 文脈優先 ---
    for name, src, code in (
            ('compute !fv().Align',
             compute(PRE + '!fv().AlignToGrid();'), 'TH056'),
            ('compute !fv().ShiftX',
             compute(PRE + '!fv().ShiftX(1.px);'), 'TH014'),
            ('compute x+arr[0].ShiftX',
             compute(PRE + 'x + arr[0].ShiftX(1.px);'), 'TH014'),
            ('compute !true.ShiftX',
             compute(PRE + '!true.ShiftX(1.px);'), 'TH014'),
            ('compute !vp.Align',
             compute(PRE + '!vp.AlignToGrid();'), 'TH056'),
            ('glyph if !fv().Align',
             glyph(PRE + 'if (true) { !fv().AlignToGrid(); }'),
             'TH056'),
            ('glyph if !fv().ShiftX',
             glyph(PRE + 'if (true) { !fv().ShiftX(1.px); }'),
             'TH014'),
            ('unsafe !fv().Align',
             glyph(PRE + 'unsafe(RawPoints) '
                         '{ !fv().AlignToGrid(); }'), 'TH014'),
            ('unsafe !vp.Align',
             glyph(PRE + 'unsafe(RawPoints) '
                         '{ !vp.AlignToGrid(); }'), 'TH027'),
            ('unsafe x+raw_pt(0).Align',
             glyph(PRE + 'unsafe(RawPoints) '
                         '{ x + raw_pt(0).AlignToGrid(); }'),
             'TH027'),
            ('when !fv().ShiftX',
             glyph(PRE + 'when (ppem) { in 8..60 => '
                         '!fv().ShiftX(1.px); }'), 'TH001'),
            ('prep !1.Align',
             prep('var x: int = 1; !1.AlignToGrid();'), 'TH022'),
            ('prep x+1.Align',
             prep('var x: int = 1; x + 1.AlignToGrid();'),
             'TH022'),
            ('prep !(1).Width.ConstrainTo',
             prep('!(1).Width.ConstrainTo(Tokens.W);'), 'TH022'),
            ('prep fv().Width.ConstrainTo 文形',
             prep('fv().Width.ConstrainTo(Tokens.W);'), 'TH022'),
            ('prep 1.Align 文形',
             prep('1.AlignToGrid();'), 'TH022'),
            ('prep !Tokens.W.Align',
             prep('!Tokens.W.AlignToGrid();'), 'TH022'),
            ('prep x+Tokens.W.Align',
             prep('var x: int = 1; x + Tokens.W.AlignToGrid();'),
             'TH022'),
            ('prep !my_fn().Align',
             prep('!my_fn().AlignToGrid();'), 'TH059'),
            ('fn !1.Align',
             fnbody('var x: int = 1; !1.AlignToGrid();'), 'TH022'),
            ('fn !Tokens.W.Align',
             fnbody('!Tokens.W.AlignToGrid();'), 'TH022'),
            ('fn !my_fn().Align',
             fnbody('!my_fn().AlignToGrid();'), 'TH059'),
            ('複合 !1.Align',
             comp('!1.AlignToGrid();'), 'TH032'),
            ('複合 !(1).Width.ConstrainTo',
             comp('!(1).Width.ConstrainTo(Tokens.W);'),
             'TH032'),
            ('複合 !Tokens.W.Align',
             comp('!Tokens.W.AlignToGrid();'), 'TH032'),
            ('複合 !my_fn().Align',
             comp('!my_fn().AlignToGrid();'), 'TH059')):
        expect(f'文脈 {name}; {code}', src, [code])

    # --- 優先順位の不変 ---
    for name, body, code in (
            ('!my_fn().Align', PRE + '!my_fn().AlignToGrid();',
             'TH059'),
            ('x+my_fn().ShiftX',
             PRE + 'x + my_fn().ShiftX(1.px);', 'TH059'),
            ('!zz().Align', PRE + '!zz().AlignToGrid();', 'TH057'),
            ('!x().Align', PRE + '!x().AlignToGrid();', 'TH065'),
            ('!fv(1).Align', PRE + '!fv(1).AlignToGrid();',
             'TH016'),
            ('!fv(zz).Align', PRE + '!fv(zz).AlignToGrid();',
             'TH010'),
            ('!(my_fn()).Align', PRE + '!(my_fn()).AlignToGrid();',
             'TH058'),
            ('!my_fn.Align', PRE + '!my_fn.AlignToGrid();',
             'TH058'),
            ('!(zz).Align', PRE + '!(zz).AlignToGrid();', 'TH010'),
            ('!zz.Align', PRE + '!zz.AlignToGrid();', 'TH010'),
            ('!Foo.Bar.Align', PRE + '!Foo.Bar.AlignToGrid();',
             'TH004'),
            ('!(arr).Align', PRE + '!(arr).AlignToGrid();',
             'TH104'),
            ('!arr.Align', PRE + '!arr.AlignToGrid();', 'TH104'),
            ('!raw_pt(0).Align', PRE + '!raw_pt(0).AlignToGrid();',
             'TH007'),
            # compiler117 residual B: TH004 -> TH027 (void
            # geometric operand statement, as !vp.AlignToGrid();)
            ('!Baseline.ShiftY', PRE + '!Baseline.ShiftY(1.px);',
             'TH027'),
            ('!vp.ShiftX', PRE + '!vp.ShiftX(1.px);', 'TH014'),
            ('x+vp.ShiftX', PRE + 'x + vp.ShiftX(1.px);',
             'TH014'),
            ('!vp.InterpolateBetween',
             PRE + '!vp.InterpolateBetween'
                   '(raw_pt(0), raw_pt(1));', 'TH014'),
            ('!vp.Align(1)', PRE + '!vp.AlignToGrid(1);',
             'TH016'),
            ('!vp.ConstrainTo(1)', PRE + '!vp.ConstrainTo(1);',
             'TH014'),
            ('1.Align 文形', PRE + '1.AlignToGrid();', 'TH004'),
            ('true.Align 文形', PRE + 'true.AlignToGrid();',
             'TH004'),
            ('ppem.Align 文形', PRE + 'ppem.AlignToGrid();',
             'TH004'),
            ('arr.length.Align 文形',
             PRE + 'arr.length.AlignToGrid();', 'TH004'),
            ('!arr[zz].Align', PRE + '!arr[zz].AlignToGrid();',
             'TH010')):
        expect(f'優先不変 {name}; {code}', glyph(body), [code])

    # --- 値文脈の既存コード不変 ---
    for name, body, code in (
            ('val !fv().Align',
             PRE + 'val y = !fv().AlignToGrid();', 'TH024'),
            ('val !vp.Align',
             PRE + 'var y: bool = !vp.AlignToGrid();', 'TH024'),
            ('x = fv().Align', PRE + 'x = fv().AlignToGrid();',
             'TH104'),
            ('x = !my_fn().Align',
             PRE + 'x = !my_fn().AlignToGrid();', 'TH059'),
            ('if (!fv().Align)',
             PRE + 'if (!fv().AlignToGrid()) { }', 'TH024'),
            ('if (vp.Align)',
             PRE + 'if (vp.AlignToGrid()) { }', 'TH107'),
            ('fvi(fv().Align)',
             PRE + 'fvi(fv().AlignToGrid());', 'TH104'),
            ('fvi(!fv().Align)',
             PRE + 'fvi(!fv().AlignToGrid());', 'TH024'),
            ('return fv().Align',
             PRE + 'return fv().AlignToGrid();', 'TH015'),
            ('for更新 !fv().ShiftX',
             PRE + 'for (var i: int = 0; i < 3; '
                   '!fv().ShiftX(1.px)) { }', 'TH024'),
            ('vp.Align()==true',
             PRE + 'vp.AlignToGrid() == true;', 'TH027'),
            ('!fv().Align()==true',
             PRE + '!fv().AlignToGrid() == true;', 'TH027')):
        expect(f'値文脈 {name}; {code}', glyph(body), [code])

    # --- 正常近傍の受理 ---
    for name, src in (
            ('fv(); 単独呼出文', glyph(PRE + 'fv();')),
            ('my_fn(); 単独呼出文', glyph(PRE + 'my_fn();')),
            ('vp.Align();', glyph(PRE + 'vp.AlignToGrid();')),
            ('Baseline.ShiftY', glyph(PRE + 'Baseline.ShiftY(1.px);')),
            ('(Baseline).ShiftY',
             glyph('(Baseline).ShiftY(1.px);')),
            ('x = x + 1;', glyph(PRE + 'x = x + 1;')),
            ('x += 1;', glyph(PRE + 'x += 1;')),
            ('fvi(x + 1);', glyph(PRE + 'fvi(x + 1);')),
            ('arr[0] = x + 1;', glyph(PRE + 'arr[0] = x + 1;')),
            ('var y: px = 1.px;', glyph(PRE + 'var y: px = 1.px;')),
            ('prep fv();',
             FN + TOK + f'prep {{ fv(); }} '
                        f'glyph("A") {{ {ALIGN} }}')):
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
