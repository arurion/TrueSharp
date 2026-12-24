#!/usr/bin/env python3
"""compiler122 系統B: when腕 Shift連鎖呼出の TH001 化け。

テーマ (compiler121残FAIL): メンバー参照形の診断振分け、
when腕Shift連鎖呼出TH001、plain350/358文面重なり、
未使用raw_pt束縛の権限要否のうち、when腕Shift連鎖呼出を
選んだ。近傍実測では素通り受理は見つからなかった
(メンバー継続・括弧・別名・スコープ漏れ等はいずれも診断
あり) が、診断化け自体が残っていた。

実測 (是正前): when腕
VerticalPair.Leftmost.Inner.ShiftX(0.5.px).ShiftX(0.5.px);
は TH001 だった。同じ連鎖は compute/グリフ直下では
TH014、メンバー継続 .Foo; は when腕でも TH014、
Align/Touch 先頭連鎖も when腕で TH014 だった。
WhenAction は PostfixExpr (4.4節) で連鎖呼出は構文上
正しく、幾何操作結果は void (3.1節) なので継続呼出は
不適合メソッド TH014 (3.6節、5.4節: when腕の非変位操作は
TH014) が正しい。根は cast_stage の when変位検査が使う
_GEO_RE の arg 捕捉が文末 ');' に錨止めされ、連鎖継続
').ShiftX(0.5.px' まで引数に飲み込んで変位検査が TH001
を出し、幾何型段階の TH014 を字句段階の優先で覆って
いたこと (all_diagnostics には TH014 が既にあった)。

是正: cast_stage のみ。後置継続 (.Method(...) / [..]、
括弧レシーバの閉じ括弧越し含む) が続く場合は第一呼出の
括弧釣合の取れた引数だけを変位検査し、第一引数の
TH044/TH104・名前 TH010 の優先は不変。裸の () 継続・
引数個数違い・演算子継続の TH001、配置 TH056・複合
TH032、raw_pt 連鎖の TH007 (権限なし) / TH014
(unsafe(RawPoints) 付き) は不変。新規診断コードなし。
正常入力の生成バイトは不変。旧期待追随は
compiler116/118/119/120/121 の when連鎖 TH001 期待
6件を TH014 へ (本是正対象そのもの)。

残FAIL境界 (本是正の対象外): メンバー参照形
Baseline.AlignToGrid().Foo; の TH027 とセレクタ .Foo の
TH014 の振分け、plain350/358 の文面重なり、未使用
raw_pt 束縛自体の権限要否は従来どおり。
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
         'HorizontalBar.Middle.AlignToGrid(); ')
I = 'VerticalPair.Leftmost.Inner'
S = f'{I}.ShiftX(0.5.px)'


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def expect(name, src, codes):
    r = fullpath.compile_source(src)
    fatal = [c for c in codes if not c.startswith('TH2')]
    ok = r.codes == codes and bool(r.font_bytes) == (not fatal)
    check(name, ok, f"({r.codes} want={codes})")
    return r


def glyph(body, prefix=''):
    return prefix + f'glyph("A") {{ {body} }}'


def when(action, sep=';'):
    return glyph(ALIGN + f'when (ppem) {{ in 9..56 => '
                         f'{action}{sep} }}')


def main() -> int:
    # --- TH001 化けだった when腕連鎖呼出 => TH014 ---
    for name, src in (
            ('Shift連鎖', when(f'{S}.ShiftX(0.5.px)')),
            ('Shift連鎖カンマ終端', when(f'{S}.ShiftX(0.5.px)', ',')),
            ('Shift連鎖ブロック腕',
             glyph(ALIGN + f'when (ppem) {{ in 9..56 => '
                           f'{{ {S}.ShiftX(0.5.px); }} }}')),
            ('括弧レシーバ連鎖', when(f'({S}).ShiftX(0.5.px)')),
            ('二重括弧レシーバ連鎖',
             when(f'(({S})).ShiftY(0.5.px)')),
            ('Foo()継続', when(f'{S}.Foo()')),
            ('Foo.Bar()継続', when(f'{S}.Foo.Bar()')),
            ('Align継続', when('Baseline.ShiftY(1.px)'
                                '.AlignToGrid()')),
            ('添字呼出継続', when(f'{S}[0]()')),
            ('三連鎖', when(f'{S}.ShiftY(0.5.px).ShiftX(0.5.px)')),
            ('空白入り連鎖', when(f'{S} . ShiftX ( 0.5.px )')),
            ('raw連鎖 unsafe付き',
             glyph(ALIGN + 'unsafe(RawPoints) { when (ppem) '
                           '{ in 9..56 => raw_pt(0).ShiftX(1.px)'
                           '.ShiftX(1.px); } }'))):
        expect(f'診断是正 when {name} => TH014', src, ['TH014'])

    # --- 既存エラー優先・文脈優先は不変 ---
    for name, src, code in (
            ('第一引数動的',
             glyph(ALIGN + 'var x: px = 1.px; when (ppem) '
                           f'{{ in 9..56 => {I}.ShiftX(x)'
                           '.ShiftX(0.5.px); }'), 'TH044'),
            ('第一引数型',
             when(f'{I}.ShiftX(1).ShiftX(0.5.px)'), 'TH104'),
            ('第一引数未知名前',
             when(f'{I}.ShiftX(zz).ShiftX(0.5.px)'), 'TH010'),
            ('第二引数未知名前',
             when(f'{S}.ShiftX(zz)'), 'TH010'),
            ('raw連鎖 権限なし',
             when('raw_pt(0).ShiftX(1.px).ShiftX(1.px)'),
             'TH007'),
            ('裸の()継続', when(f'{S}()'), 'TH001'),
            ('括弧裸の()継続', when(f'({S})()'), 'TH001'),
            ('引数個数違い',
             when(f'{I}.ShiftX(0.5.px, 0.5.px)'), 'TH001'),
            ('演算子継続', when(f'{S}+1'), 'TH001'),
            ('メンバー継続', when(f'{S}.Foo'), 'TH014'),
            ('単独引数動的',
             glyph(ALIGN + 'var x: px = 1.px; when (ppem) '
                           f'{{ in 9..56 => {I}.ShiftX(x); }}'),
             'TH044'),
            ('単独引数型', when(f'{I}.ShiftX(1)'), 'TH104'),
            ('compute内when連鎖',
             glyph(ALIGN + f'compute {{ when (ppem) '
                           f'{{ in 9..56 => {S}.ShiftX(0.5.px); '
                           '} }'), 'TH056'),
            ('複合when連鎖',
             glyph(f'compose("B" @(0,0)); when (ppem) '
                   f'{{ in 9..56 => {S}.ShiftX(0.5.px); }}')
             + ' glyph("B") {}', 'TH032'),
            ('compute連鎖',
             glyph(ALIGN + f'compute {{ {S}.ShiftX(0.5.px); }}'),
             'TH014'),
            ('メンバー参照 Align.Foo; (残FAIL振分け)',
             glyph(ALIGN + 'Baseline.AlignToGrid().Foo;'),
             'TH027')):
        expect(f'優先 {name} => {code}', src, [code])

    # --- 正常近傍の受理とバイト不変 (是正前実測ハッシュ) ---
    for name, src, want in (
            ('align', glyph(ALIGN), '9d2643200f39f2b7'),
            ('when shift', when(S), '3fd8f6b95c8d17da'),
            ('when カンマ終端', when(S, ','), '3fd8f6b95c8d17da'),
            ('when 括弧レシーバ', when(f'({I}).ShiftX(0.5.px)'),
             '3fd8f6b95c8d17da'),
            ('when 括弧引数', when(f'{I}.ShiftX((0.5.px))'),
             '3fd8f6b95c8d17da'),
            ('when 式引数',
             when(f'{I}.ShiftX(0.25.px+(0.25.px))'),
             '3fd8f6b95c8d17da'),
            ('when ブロック二変位',
             glyph(ALIGN + f'when (ppem) {{ in 9..56 => '
                           f'{{ {S}; {I}.ShiftY(0.5.px); }} }}'),
             '8ca282765754b98b'),
            ('compute shift',
             glyph(ALIGN + f'compute {{ {S}; }}'),
             '9d79eb94a82c7fbf'),
            ('unsafe raw when',
             glyph(ALIGN + 'unsafe(RawPoints) { when (ppem) '
                           '{ in 9..56 => raw_pt(0)'
                           '.ShiftX(1.px); } }'),
             'cdc91044750c29d3')):
        r = expect(f'バイト不変 {name}', src, [])
        got = hashlib.sha256(r.font_bytes or b'').hexdigest()[:16]
        check(f'バイト不変 {name} hash', got == want,
              f'({got} want={want})')

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f'{passed}/{len(RESULTS)} PASS')
    return 0 if passed == len(RESULTS) else 1


if __name__ == '__main__':
    sys.exit(main())
