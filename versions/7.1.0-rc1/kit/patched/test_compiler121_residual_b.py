#!/usr/bin/env python3
"""compiler121 系統B: raw_pt 別名経由 Shift の権限検査迂回。

テーマ (compiler120残FAIL): メンバー参照形の診断振分け、
when腕Shift連鎖呼出TH001、plain350/358文面重なりの実測では
いずれも診断自体は出ており素通りはなかったが、近傍の
Shift レシーバ形の実測で raw_pt 別名経由の
unsafe(RawPoints) 権限迂回が見つかった。

実測 (是正前):
compute { val p = raw_pt(0); p.ShiftX(1.px); } は権限なしで
受理され、unsafe(RawPoints) 付きと同一バイト
(972バイト 51e182b46f3d1589) を生成していた。if/else/while/
for本体 (976/976/980/1000バイト、unsafe付きと同一)、
入れ子 if、for更新部 (compute内 992バイト
25a56aa2ecd6fd53、unsafe付きと同一)、別名連鎖
val q = p;、括弧束縛・括弧使用、PointRef 注釈、
unsafe(フラグなし/他フラグ) 内も同型で、頂点番号・
変位量・軸の変更も生成に反映された。直接形
raw_pt(0).ShiftX(1.px); は同じ文脈で TH007、グリフ直下の
別名形も TH007 だった。raw_pt_stage は compute/control/
when では raw_pt 呼出自体の直後に Shift* がある場合だけ
TH007 としていたため、束縛と使用が分かれた別名形を
見失っていた (仕様2.5.2/5.6.1: raw_pt 呼出には
unsafe(RawPoints) 必須で未指定は TH007。3.6.1:
別名経由かどうかで診断優先順位は変わらない。
6.3: TH022 > TH032 > TH056 > TH014 > TH007)。

是正: raw_pt_stage のみ。val 束縛がちょうど raw_pt(...)
(括弧・PointRef 注釈・別名連鎖含む) の名前を追跡し
(ブロック内束縛は兄弟へ漏らさない)、compute/control/
when (for更新部含む) での Shift/ShiftX/ShiftY 使用を
使用位置のフラグで判定して既存 TH007 とする。未使用束縛
の既存受理、静的/メンバー使用の TH056/TH014、
Selector 注釈の TH014・EdgeRef 注釈の TH104、
var/代入形の TH054、文脈優先 (prep TH022・複合 TH032・
when配置 TH056) と名前/引数検査の既存優先は不変
(Shift 引数の型・個数は直接形と同じく TH007 が先行)。
新規診断コードなし。正常入力の生成バイトは不変。
旧期待追随なし。

残FAIL境界 (本是正の対象外): メンバー参照形
Baseline.AlignToGrid().Foo; の TH027 とセレクタ .Foo の
TH014、fv().Foo; の TH004 の振分け、when腕Shift連鎖呼出の
TH001、plain350/358 の文面重なり、未使用 raw_pt 束縛の
compute/control 受理は従来どおり。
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
B = 'val p = raw_pt(0); '
U = 'p.ShiftX(1.px);'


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


def main() -> int:
    # --- 素通り受理だった別名経由 Shift (是正前 exit 0) ---
    for name, body in (
            ('compute', f'compute {{ {B}{U} }}'),
            ('compute ShiftY 2px',
             f'compute {{ {B}p.ShiftY(2.px); }}'),
            ('compute 頂点1',
             'compute { val p = raw_pt(1); p.ShiftX(1.px); }'),
            ('if本体', f'if (true) {{ {B}{U} }}'),
            ('else本体', f'if (false) {{ }} else {{ {B}{U} }}'),
            ('while本体', f'while (false) {{ {B}{U} }}'),
            ('for本体',
             f'for (var i: int = 0; i < 1; i += 1) '
             f'{{ {B}{U} }}'),
            ('compute 入れ子if',
             f'compute {{ {B}if (true) {{ {U} }} }}'),
            ('compute for更新部',
             f'compute {{ {B}for (var i: int = 0; i < 1; '
             'p.ShiftX(1.px)) { } }'),
            ('if内 for更新部',
             f'if (true) {{ {B}for (var i: int = 0; i < 1; '
             'p.ShiftX(1.px)) { } }'),
            ('別名連鎖',
             f'compute {{ {B}val q = p; q.ShiftX(1.px); }}'),
            ('括弧束縛',
             'compute { val p = (raw_pt(0)); p.ShiftX(1.px); }'),
            ('括弧使用', f'compute {{ {B}(p).ShiftX(1.px); }}'),
            ('二重括弧使用',
             f'compute {{ {B}((p)).ShiftY(1.px); }}'),
            ('PointRef注釈',
             'compute { val p: PointRef = raw_pt(0); '
             'p.ShiftX(1.px); }'),
            ('unsafeフラグなし',
             f'compute {{ unsafe {{ {B}{U} }} }}'),
            ('unsafe他フラグ',
             f'compute {{ unsafe(AllowStackGlitch) '
             f'{{ {B}{U} }} }}'),
            ('使用側 unsafe他フラグ',
             f'compute {{ {B}unsafe(AllowStackGlitch) '
             f'{{ {U} }} }}'),
            ('Shift (直接形と同じくTH007先行)',
             f'compute {{ {B}p.Shift(1.px); }}')):
        expect(f'受理是正 別名raw {name} => TH007',
               glyph(ALIGN + body), ['TH007'])

    # --- 既存エラー優先・文脈優先は不変 ---
    for name, src, code in (
            ('Selector注釈',
             glyph(ALIGN + 'compute { val p: Selector = '
                           f'raw_pt(0); {U} }}'), 'TH014'),
            ('EdgeRef注釈',
             glyph(ALIGN + 'compute { val p: EdgeRef = '
                           f'raw_pt(0); {U} }}'), 'TH104'),
            ('別名 Align compute',
             glyph(ALIGN + f'compute {{ {B}p.AlignToGrid(); }}'),
             'TH056'),
            ('別名 Foo compute',
             glyph(ALIGN + f'compute {{ {B}p.Foo; }}'), 'TH014'),
            ('別名 Foo.ShiftX',
             glyph(ALIGN + f'compute {{ {B}p.Foo.ShiftX(1.px); }}'),
             'TH014'),
            ('var別名',
             glyph(ALIGN + f'compute {{ var p = raw_pt(0); {U} }}'),
             'TH054'),
            ('Shift引数zz',
             glyph(ALIGN + f'compute {{ {B}p.ShiftX(zz); }}'),
             'TH010'),
            ('raw引数zz',
             glyph(ALIGN + 'compute { val p = raw_pt(zz); '
                           f'{U} }}'), 'TH010'),
            ('raw引数型',
             glyph(ALIGN + 'compute { val p = raw_pt(1.px); '
                           f'{U} }}'), 'TH104'),
            ('raw引数動的',
             glyph(ALIGN + 'compute { val p = raw_pt(ppem); '
                           f'{U} }}'), 'TH044'),
            ('Shift引数型 (直接形と同じくTH007先行)',
             glyph(ALIGN + f'compute {{ {B}p.ShiftX(1); }}'),
             'TH007'),
            ('Shift個数 (直接形と同じくTH007先行)',
             glyph(ALIGN + f'compute {{ {B}p.ShiftX(); }}'),
             'TH007'),
            ('when配置 if内別名',
             glyph(ALIGN + f'if (true) {{ {B}when (ppem) '
                           '{ in 9..56 => p.ShiftX(1.px); } }'),
             'TH056'),
            ('prep別名',
             f'prep {{ {B}{U} }} ' + glyph(ALIGN), 'TH022'),
            ('複合別名',
             glyph(f'compose("B" @(0,0)); compute {{ {B}{U} }}')
             + ' glyph("B") {}', 'TH032'),
            ('メンバー参照 Align.Foo; (残FAIL振分け)',
             glyph(ALIGN + 'Baseline.AlignToGrid().Foo;'),
             'TH027'),
            ('when Shift連鎖呼出 (compiler122是正)',
             glyph(ALIGN + f'when (ppem) {{ in 9..56 => '
                           f'{I}.ShiftX(0.5.px).ShiftX(0.5.px); }}'),
             'TH014')):
        expect(f'優先 {name} => {code}', src, [code])

    # --- 正常近傍の受理とバイト不変 (是正前実測ハッシュ) ---
    for name, src, want in (
            ('align', glyph(ALIGN), '9d2643200f39f2b7'),
            ('when shift',
             glyph(ALIGN + f'when (ppem) {{ in 9..56 => '
                           f'{I}.ShiftX(0.5.px); }}'),
             '3fd8f6b95c8d17da'),
            ('unsafe compute別名',
             glyph(ALIGN + f'compute {{ unsafe(RawPoints) '
                           f'{{ {B}{U} }} }}'),
             '51e182b46f3d1589'),
            ('unsafe if別名',
             glyph(ALIGN + f'if (true) {{ unsafe(RawPoints) '
                           f'{{ {B}{U} }} }}'),
             '51b7ffd17c52d855'),
            ('unsafe while直接',
             glyph(ALIGN + 'unsafe(RawPoints) { while (false) '
                           '{ raw_pt(0).ShiftX(1.px); } }'),
             'f54f0419b8aee3af'),
            ('unsafe for直接',
             glyph(ALIGN + 'unsafe(RawPoints) '
                           '{ for (var i: int = 0; i < 1; '
                           'i += 1) { raw_pt(0).ShiftX(1.px); } }'),
             '32f9b8874d63fdd9'),
            ('unsafe compute別名for更新部',
             glyph(ALIGN + f'compute {{ unsafe(RawPoints) '
                           f'{{ {B}for (var i: int = 0; i < 1; '
                           'p.ShiftX(1.px)) { } } }'),
             '25a56aa2ecd6fd53'),
            ('束縛外・使用unsafe',
             glyph(ALIGN + f'compute {{ {B}unsafe(RawPoints) '
                           f'{{ {U} }} }}'),
             '51e182b46f3d1589'),
            ('グリフ接頭unsafe別名',
             f'unsafe(RawPoints) glyph("A") {{ {ALIGN}'
             f'compute {{ {B}{U} }} }}',
             '51e182b46f3d1589'),
            ('セレクタ別名',
             glyph(ALIGN + f'compute {{ val p = {I}; '
                           'p.ShiftX(0.5.px); }'),
             '9d79eb94a82c7fbf'),
            ('Contour別名',
             glyph(ALIGN + 'compute { val p = '
                           'Contour[0].Extremes.Top; '
                           'p.ShiftY(1.px); }'),
             '82f4f3bc3944f91e'),
            ('Baseline別名',
             glyph(ALIGN + 'compute { val p = Baseline; '
                           'p.ShiftY(1.px); }'),
             'fd99cf3e73a6047f'),
            ('未使用束縛 (既存受理)',
             glyph(ALIGN + f'compute {{ {B}}}'),
             '9d2643200f39f2b7'),
            ('兄弟compute同名セレクタ',
             glyph(ALIGN + f'compute {{ {B}}} compute '
                           f'{{ val p = {I}; p.ShiftX(0.5.px); }}'),
             '9d79eb94a82c7fbf')):
        r = expect(f'バイト不変 {name}', src, [])
        got = hashlib.sha256(r.font_bytes or b'').hexdigest()[:16]
        check(f'バイト不変 {name} hash', got == want,
              f'({got} want={want})')

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f'{passed}/{len(RESULTS)} PASS')
    return 0 if passed == len(RESULTS) else 1


if __name__ == '__main__':
    sys.exit(main())
