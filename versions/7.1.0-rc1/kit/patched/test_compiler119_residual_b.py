#!/usr/bin/env python3
"""compiler119 系統B: when腕で値返却ユーザー関数呼出結果を
レシーバとする Shift/ShiftX/ShiftY の素通り受理の是正。

テーマ (compiler118残FAIL): メンバー参照形の診断振分け、
when腕Shift連鎖呼出TH001、plain350/358文面重なりのうち、
安全側でない形を実測で選んだ。メンバー参照形
Baseline.AlignToGrid().Foo; は TH027、when腕Shift連鎖呼出は
TH001 で診断自体は出ていたが、その実測で when腕の
f(1).ShiftX(1.px); (f は int 返却) に素通り受理が
見つかった。

実測 (是正前): 上記 when腕が受理され 1000 バイト生成。
ShiftX/ShiftY/Shift の別、変位量 (1.px/2.px/0.px)、
レシーバ引数 (f(1)/f(2)) のいずれを変えても生成バイトは
同一 (SHA-256先頭16桁 aa405eb46e9e1749) で、レシーバ・
メソッド・変位がすべて黙って落ちていた。bool/px/funits
返却、入れ子呼出 f(f(1))、中間メンバー f(1).Foo.ShiftX /
.Foo().ShiftX / .length.ShiftX、ブロック腕・セミコロンなし
腕・unsafe内・他腕も同型で、レシーバ引数の型
(f(1.px))・変位引数の型 (ShiftX(1))・定数性
(ShiftX(ppem))・個数 (ShiftX()) の検査も素通りし、
継続 .Foo / .ShiftX(...) / [0] まで受理された。
カンマ終端腕だけは幾何Checkerの TH004 に化けていた。
一方、when腕外の f(1).ShiftX(1.px); は TH059、when腕の
void呼出 fv().ShiftX・変数 x.ShiftX・リテラル 1.ShiftX は
TH014 だった。

根は geometry_type_stage の process_call で、呼出結果
レシーバは void の場合だけ TH014 とし、非void結果は
型段階の TH059 に委ねていたが、型段階は when腕文を見ない
こと。when腕のアクションは単一の Shift/ShiftX/ShiftY
変位だけ (仕様5.4) で、スカラー呼出結果は
EdgeRef/PointRef ではないため、非変位アクションとして
既存 TH014 (when腕 fv().ShiftX と一致) とした。
新規診断コードなし。when腕外の TH059、文脈優先
(prep TH022、複合 TH032、compute内配置 TH056) と
既存エラー優先 (未知名前 TH010、腕構文 TH001、
引数個数 TH016、未定義関数 TH057) は不変。
正常入力の生成バイトは不変。旧期待追随なし。

残FAIL境界 (本是正の対象外): メンバー参照形
Baseline.AlignToGrid().Foo; の TH027 とセレクタ .Foo の
TH014、fv().Foo; の TH004 の振分け、when腕Shift連鎖呼出の
TH001、plain350/358 の文面重なりは従来どおり。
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
I = 'VerticalPair.Leftmost.Inner'
S = I + '.ShiftX(0.5.px)'
FN = ('fpgm { fn f(p: int) -> int { return p; } fn fv() { } '
      'fn fb() -> bool { return true; } '
      'fn fp() -> px { return 1.px; } '
      'fn ff() -> funits { return 1.funits; } } ')


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def expect(name, src, codes):
    r = fullpath.compile_source(src)
    fatal = [c for c in codes if not c.startswith('TH2')]
    ok = r.codes == codes and bool(r.font_bytes) == (not fatal)
    check(name, ok, f"({r.codes} want={codes})")
    return r


def glyph(body, prefix=FN):
    return prefix + f'glyph("A") {{ {body} }}'


def when(arm):
    return glyph(ALIGN + f'when (ppem) {{ in 9..56 => {arm} }}')


def main() -> int:
    # --- 素通り受理だった形 (是正前 exit 0・腕が落ちて生成) ---
    for name, src in (
            ('f(1).ShiftX;', when('f(1).ShiftX(1.px);')),
            ('fb().ShiftY;', when('fb().ShiftY(1.px);')),
            ('fp().Shift;', when('fp().Shift(1.px);')),
            ('ff().ShiftX;', when('ff().ShiftX(1.px);')),
            ('f(f(1)).ShiftX;', when('f(f(1)).ShiftX(1.px);')),
            ('f(1).Foo.ShiftX;', when('f(1).Foo.ShiftX(1.px);')),
            ('f(1).Foo().ShiftX;',
             when('f(1).Foo().ShiftX(1.px);')),
            ('f(1).length.ShiftX;',
             when('f(1).length.ShiftX(1.px);')),
            ('f(1).ShiftX.Foo;',
             when('f(1).ShiftX(1.px).Foo;')),
            ('f(1).ShiftX.ShiftX;',
             when('f(1).ShiftX(1.px).ShiftX(1.px);')),
            ('f(1).ShiftX[0];', when('f(1).ShiftX(1.px)[0];')),
            ('ブロック腕 f.ShiftX;',
             glyph(ALIGN + 'when (ppem) { in 9..56 => '
                           '{ f(1).ShiftX(1.px); } }')),
            ('ブロック腕 Shift; f.ShiftX;',
             glyph(ALIGN + f'when (ppem) {{ in 9..56 => '
                           f'{{ {S}; f(1).ShiftX(1.px); }} }}')),
            ('セミコロンなし腕 f.ShiftX',
             glyph(ALIGN + 'when (ppem) { in 9..56 => '
                           'f(1).ShiftX(1.px) }')),
            ('unsafe内 when f.ShiftX;',
             glyph(ALIGN + 'unsafe { when (ppem) '
                           '{ in 9..56 => f(1).ShiftX(1.px); } }')),
            ('他範囲腕 f.ShiftX;',
             glyph(ALIGN + f'when (ppem) {{ in 9..56 => {S}; '
                           'in 57..100 => f(1).ShiftX(1.px); }'))):
        expect(f'受理是正 when {name} => TH014', src, ['TH014'])
    # カンマ終端腕は是正前 TH004 化けだった
    expect('化け是正 when f.ShiftX, 次腕 => TH014',
           glyph(ALIGN + f'when (ppem) {{ in 9..56 => '
                         f'f(1).ShiftX(1.px), '
                         f'in 57..100 => {S}; }}'), ['TH014'])
    # 引数検査の素通りも一緒に止まる (非変位アクション優先)
    for name, arm in (
            ('f(1.px).ShiftX;', 'f(1.px).ShiftX(1.px);'),
            ('f(1).ShiftX(1);', 'f(1).ShiftX(1);'),
            ('f(1).ShiftX(ppem);', 'f(1).ShiftX(ppem);'),
            ('f(1).ShiftX();', 'f(1).ShiftX();')):
        expect(f'受理是正 when {name} => TH014', when(arm),
               ['TH014'])

    # --- 既存エラー優先・文脈優先は不変 ---
    for name, src, code in (
            ('when f(zz).ShiftX;', when('f(zz).ShiftX(1.px);'),
             'TH010'),
            ('when f(1).ShiftX(zz);', when('f(1).ShiftX(zz);'),
             'TH010'),
            ('when f().ShiftX;', when('f().ShiftX(1.px);'),
             'TH016'),
            ('when fb(1).ShiftX;', when('fb(1).ShiftX(1.px);'),
             'TH016'),
            ('when zz(1).ShiftX;', when('zz(1).ShiftX(1.px);'),
             'TH057'),
            ('when f(1,2).ShiftX;', when('f(1,2).ShiftX(1.px);'),
             'TH016')  # compiler179 F3: was TH001 garbling,
            ('when f(1).ShiftX(2引数);',
             when('f(1).ShiftX(1.px, 2.px);'), 'TH014')  # compiler179 F3,
            ('when fv().ShiftX;', when('fv().ShiftX(1.px);'),
             'TH014'),
            ('when f(1).Align;', when('f(1).AlignToGrid();'),
             'TH014'),
            ('when f(1).Foo();', when('f(1).Foo();'), 'TH014'),
            ('when (f(1)).ShiftX;', when('(f(1)).ShiftX(1.px);'),
             'TH058'),
            ('when Shift連鎖呼出 (compiler122是正)',
             when(S + '.ShiftX(0.5.px);'), 'TH014'),
            ('prep when f.ShiftX;',
             FN + 'prep { when (ppem) '
                  '{ in 9..56 => f(1).ShiftX(1.px); } } '
             + glyph(ALIGN, ''), 'TH022'),
            ('compute内 when f.ShiftX;',
             glyph(ALIGN + 'compute { when (ppem) '
                           '{ in 9..56 => f(1).ShiftX(1.px); } }'),
             'TH056'),
            ('複合 when f.ShiftX;',
             glyph('compose("B" @(0,0)); when (ppem) '
                   '{ in 9..56 => f(1).ShiftX(1.px); }')
             + ' glyph("B") {}', 'TH032')):
        expect(f'優先 {name} => {code}', src, [code])

    # --- when腕外の呼出結果レシーバ形は従来どおり ---
    for name, src, code in (
            ('グリフ f.ShiftX;',
             glyph(ALIGN + 'f(1).ShiftX(1.px);'), 'TH059'),
            ('compute f.ShiftX;',
             glyph(ALIGN + 'compute { f(1).ShiftX(1.px); }'),
             'TH059'),
            ('宣言 f.ShiftX',
             glyph(ALIGN + 'var y: int = f(1).ShiftX(1.px);'),
             'TH059'),
            ('グリフ fv.ShiftX;',
             glyph(ALIGN + 'fv().ShiftX(1.px);'), 'TH014'),
            ('メンバー参照 Align.Foo; (残FAIL振分け)',
             glyph(ALIGN + 'Baseline.AlignToGrid().Foo;'),
             'TH027'),
            ('セレクタ.Foo;',
             glyph(ALIGN + 'Baseline.Foo;'), 'TH014')):
        expect(f'不変 {name} => {code}', src, [code])

    # --- 正常近傍の受理とバイト不変 (是正前実測ハッシュ) ---
    for name, src, codes, want in (
            ('align', glyph(ALIGN), [], '9d2643200f39f2b7'),
            ('when shift', when(S + ';'), [],
             '3fd8f6b95c8d17da'),
            ('when baseline shifty',
             when('Baseline.ShiftY(1.px);'), [],
             'b4517abd82b2c2e1'),
            ('compute f call',
             glyph(ALIGN + 'compute { var y: int = f(1); }'),
             [], '83d8b34fbb0ee6f8'),
            ('when alias',
             glyph(ALIGN + f'val e = {I}; when (ppem) '
                           '{ in 9..56 => e.ShiftX(0.5.px); }'),
             [], '3fd8f6b95c8d17da'),
            ('glyph shift',
             glyph(ALIGN + 'Baseline.ShiftY(1.px);'), [],
             'fd99cf3e73a6047f'),
            ('when block two (警告TH203)',
             glyph(ALIGN + f'when (ppem) {{ in 9..56 => '
                           f'{{ {S}; {S}; }} }}'),
             ['TH203'], '89a4d64fc1a5101c')):
        r = expect(f'バイト不変 {name}', src, codes)
        got = hashlib.sha256(r.font_bytes or b'').hexdigest()[:16]
        check(f'バイト不変 {name} hash', got == want,
              f'({got} want={want})')

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f'{passed}/{len(RESULTS)} PASS')
    return 0 if passed == len(RESULTS) else 1


if __name__ == '__main__':
    sys.exit(main())
