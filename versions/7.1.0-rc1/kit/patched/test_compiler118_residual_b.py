#!/usr/bin/env python3
"""compiler118 系統B: when腕 Shift呼出へのメンバー/添字継続の
素通り受理の是正。

テーマ (compiler117残FAIL): メンバー参照形の診断振分け、
when腕Shift連鎖TH001、plain350/358文面重なりのうち、安全側
でない形を実測で選んだ。メンバー参照形
Baseline.AlignToGrid().Foo; は TH027、when腕Shift連鎖呼出は
TH001 で診断自体は出ていたが、when腕のメンバー継続形に
素通り受理が見つかった。

実測 (是正前): when腕
VerticalPair.Leftmost.Inner.ShiftX(0.5.px).Foo; が受理され、
生成バイトは when ブロックなし (alignのみ) と同一
(968バイト、SHA-256先頭16桁 9d2643200f39f2b7) で、腕が
黙って落ちていた。.Foo.Bar / [0] / [0].Foo、ShiftY/Shift
先頭、別名レシーバ、unsafe内、raw_pt (unsafe時)、
ブロック腕内、セミコロンなし腕も同型。変位引数の型
(ShiftX(1))・定数性 (ShiftX(ppem))・引数個数 (ShiftX())
の検査も一緒に素通りしていた。カンマ終端腕だけは幾何
Checker の TH004 に化けていた。一方、グリフ直下・compute
の Shift.Foo; は TH027、when腕 AlignToGrid().Foo; は
TH014、連鎖呼出 ShiftX(...).ShiftX(...); は TH001 だった。

根は、geometry_type_stage の parse_call がメンバー/添字のみ
の継続を chained=None (継続なしと区別不能) として消費し、
type_stage の TH027 は when腕文を見ず、when変位走査
(_GEO_RE) はメンバーが続く呼出に一致しなかったこと。
when腕のアクションは単一の Shift/ShiftX/ShiftY 変位だけ
(仕様5.4) なので、メンバー/添字継続は非変位アクション
として既存 TH014 (when腕 AlignToGrid().Foo; と一致) と
した。新規診断コードなし。when腕外のメンバー/添字形は
従来どおり TH027、値文脈は TH104、文脈優先 (prep TH022、
複合 TH032、compute内配置 TH056) と既存エラー優先
(未知名前 TH010、腕構文 TH001、不適合/未知ヘッド TH014)
は不変。正常入力の生成バイトは不変。旧期待追随なし。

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


def when(arm, prefix=''):
    return glyph(ALIGN + f'when (ppem) {{ in 9..56 => {arm} }}',
                 prefix)


def main() -> int:
    # --- 素通り受理だった形 (是正前 exit 0・腕が落ちて生成) ---
    for name, src in (
            ('Shift.Foo;', when(S + '.Foo;')),
            ('Shift.Foo.Bar;', when(S + '.Foo.Bar;')),
            ('Shift[0];', when(S + '[0];')),
            ('Shift[0].Foo;', when(S + '[0].Foo;')),
            ('Shift.Foo[0];', when(S + '.Foo[0];')),
            ('ShiftY.Foo;',
             when('Baseline.ShiftY(1.px).Foo;')),
            ('Shift.Foo; (Outer)',
             when('VerticalPair.Leftmost.Outer'
                  '.Shift(1.px).Foo;')),
            ('別名 Shift.Foo;',
             glyph(ALIGN + f'val e = {I}; when (ppem) '
                           '{ in 9..56 => e.ShiftX(0.5.px)'
                           '.Foo; }')),
            ('unsafe内 when Shift.Foo;',
             glyph(ALIGN + f'unsafe {{ when (ppem) '
                           f'{{ in 9..56 => {S}.Foo; }} }}')),
            ('raw Shift.Foo; (unsafe)',
             'unsafe(RawPoints) ' + when(
                 'raw_pt(0).ShiftX(1.px).Foo;')),
            ('ブロック腕 Shift.Foo; Shift;',
             glyph(ALIGN + f'when (ppem) {{ in 9..56 => '
                           f'{{ {S}.Foo; {S}; }} }}')),
            ('ブロック腕 Shift; Shift.Foo;',
             glyph(ALIGN + f'when (ppem) {{ in 9..56 => '
                           f'{{ {S}; {S}.Foo; }} }}')),
            ('セミコロンなし腕 Shift.Foo',
             glyph(ALIGN + f'when (ppem) {{ in 9..56 => '
                           f'{S}.Foo }}')),
            ('他範囲腕 Shift.Foo;',
             glyph(ALIGN + f'when (ppem) {{ in 57..100 => '
                           f'{S}.Foo; }}'))):
        expect(f'受理是正 when {name} => TH014', src, ['TH014'])
    # カンマ終端腕は是正前 TH004 化けだった
    expect('化け是正 when Shift.Foo, 次腕 => TH014',
           glyph(ALIGN + f'when (ppem) {{ in 9..56 => {S}.Foo, '
                         f'in 57..100 => {S}; }}'), ['TH014'])
    # 変位検査の素通りも一緒に止まる (非変位アクション優先)
    for name, arm in (
            ('ShiftX(1).Foo;', I + '.ShiftX(1).Foo;'),
            ('ShiftX(ppem).Foo;', I + '.ShiftX(ppem).Foo;'),
            ('ShiftX().Foo;', I + '.ShiftX().Foo;')):
        expect(f'受理是正 when {name} => TH014', when(arm),
               ['TH014'])

    # --- 既存エラー優先・文脈優先は不変 ---
    for name, src, code in (
            ('when ShiftX(zz).Foo;',
             when(I + '.ShiftX(zz).Foo;'), 'TH010'),
            ('when ShiftX(1.px, 2.px).Foo;',
             when(I + '.ShiftX(1.px, 2.px).Foo;'), 'TH014')  # compiler179 F3: was TH001 garbling,
            ('when 不適合 Shift.Foo;',
             when('VerticalPair.Leftmost.ShiftX(1.px).Foo;'),
             'TH014'),
            ('when 未知ヘッド Shift.Foo;',
             when('Foo.Bar.ShiftX(1.px).Foo;'), 'TH014'),
            ('when Align.Foo;',
             when('Baseline.AlignToGrid().Foo;'), 'TH014'),
            ('when Touch.Foo;',
             when('Baseline.Touch().Foo;'), 'TH014'),
            ('when Shift連鎖呼出 (compiler122是正)',
             when(S + '.ShiftX(0.5.px);'), 'TH014'),
            ('when Shift.Foo(); (compiler122是正)', when(S + '.Foo();'), 'TH014'),
            ('prep when Shift.Foo;',
             f'prep {{ when (ppem) {{ in 9..56 => {S}.Foo; }} }} '
             + glyph(ALIGN), 'TH022'),
            ('compute内 when Shift.Foo;',
             glyph(ALIGN + f'compute {{ when (ppem) '
                           f'{{ in 9..56 => {S}.Foo; }} }}'),
             'TH056'),
            ('複合 when Shift.Foo;',
             glyph(f'compose("B" @(0,0)); when (ppem) '
                   f'{{ in 9..56 => {S}.Foo; }}')
             + ' glyph("B") {}', 'TH032'),
            ('raw Shift.Foo; unsafeなし',
             when('raw_pt(0).ShiftX(1.px).Foo;'), 'TH007')):
        expect(f'優先 {name} => {code}', src, [code])

    # --- when腕外のメンバー/添字形は従来どおり ---
    for name, src, code in (
            ('グリフ Shift.Foo;', glyph(ALIGN + S + '.Foo;'),
             'TH027'),
            ('グリフ Shift[0];', glyph(ALIGN + S + '[0];'),
             'TH027'),
            ('compute Shift.Foo;',
             glyph(ALIGN + f'compute {{ {S}.Foo; }}'), 'TH027'),
            ('制御 Shift.Foo;',
             glyph(ALIGN + f'compute {{ if (true) '
                           f'{{ {S}.Foo; }} }}'), 'TH027'),
            ('メンバー参照 Align.Foo; (残FAIL振分け)',
             glyph(ALIGN + 'Baseline.AlignToGrid().Foo;'),
             'TH027'),
            ('セレクタ.Foo;',
             glyph(ALIGN + 'Baseline.Foo;'), 'TH014'),
            ('宣言 Shift.Foo',
             glyph(ALIGN + f'var y: int = {S}.Foo;'), 'TH104'),
            ('宣言 Align.Foo',
             glyph(ALIGN + 'var y: int = Baseline'
                           '.AlignToGrid().Foo;'), 'TH104')):
        expect(f'不変 {name} => {code}', src, [code])

    # --- 正常近傍の受理とバイト不変 (是正前実測ハッシュ) ---
    for name, src, codes, want in (
            ('align', glyph(ALIGN), [], '9d2643200f39f2b7'),
            ('when shift', when(S + ';'), [],
             '3fd8f6b95c8d17da'),
            ('when baseline shifty',
             when('Baseline.ShiftY(1.px);'), [],
             'b4517abd82b2c2e1'),
            ('when alias',
             glyph(ALIGN + f'val e = {I}; when (ppem) '
                           '{ in 9..56 => e.ShiftX(0.5.px); }'),
             [], '3fd8f6b95c8d17da'),
            ('glyph shift',
             glyph(ALIGN + 'Baseline.ShiftY(1.px);'), [],
             'fd99cf3e73a6047f'),
            ('compute shift',
             glyph(ALIGN + f'compute {{ {S}; }}'), [],
             '9d79eb94a82c7fbf'),
            ('when block two (警告TH203)',
             glyph(ALIGN + f'when (ppem) {{ in 9..56 => '
                           f'{{ {S}; {S}; }} }}'),
             ['TH203'], '89a4d64fc1a5101c'),
            ('when two arms (警告TH206)',
             glyph(ALIGN + f'when (ppem) {{ in 9..56 => {S}; '
                           f'in 57..100 => {S}; }}'),
             ['TH206'], '26935660a9b0be45')):
        r = expect(f'バイト不変 {name}', src, codes)
        got = hashlib.sha256(r.font_bytes or b'').hexdigest()[:16]
        check(f'バイト不変 {name} hash', got == want,
              f'({got} want={want})')

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f'{passed}/{len(RESULTS)} PASS')
    return 0 if passed == len(RESULTS) else 1


if __name__ == '__main__':
    sys.exit(main())
