#!/usr/bin/env python3
"""compiler120 系統B: raw_pt 変位の unsafe(RawPoints) 権限検査迂回。

テーマ (compiler119残FAIL): メンバー参照形の診断振分け、
when腕Shift連鎖呼出TH001、plain350/358文面重なりの実測では
いずれも診断自体は出ており素通りはなかったが、近傍の
Shift レシーバ形の実測で raw_pt 変位の権限迂回が2形
見つかった。

実測 (是正前):
(1) 括弧レシーバ (raw_pt(0)).ShiftX(1.px); は compute /
    if / while / for本体 / when腕 (ブロック腕含む) で受理され、
    unsafe(RawPoints) 付きと同一バイトを生成していた
    (compute 972バイト 51e182b46f3d1589、when腕 1168バイト
    cdc91044750c29d3)。頂点番号・変位量も生成に反映された。
    非括弧形は同じ文脈で TH007、グリフ直下は括弧形も TH007
    だった。raw_pt_stage のメソッド判定が raw_pt(...) の
    直後のトークンだけを見ており、グループ化括弧の ')' で
    Shift* を見失っていた (compute/control/when では
    Shift* の場合だけ TH007 とする分岐のため)。
(2) for更新部 raw_pt(0).ShiftX(1.px) (括弧形・入れ子for・
    compute内・if内・unsafe(フラグなし/他フラグ)内含む) も
    受理され、unsafe(RawPoints) 付きと同一バイト
    (992バイト 25a56aa2ecd6fd53) を生成していた。
    raw_pt_stage の walk が for ヘッダ括弧を丸ごと
    読み飛ばしていたため。ForUpdate は Shift の合法位置
    (仕様5.1) だが raw_pt には unsafe(RawPoints) が必須
    (仕様5.5.2/6.3、TH007)。

是正: raw_pt_stage のみ。メソッド判定で raw_pt 呼出を
包むグループ化括弧だけを読み飛ばす (呼出引数
f(raw_pt(0)).ShiftX の TH059/TH014 は不変)。for ヘッダは
更新部 (2つ目のトップレベル ';' 以降) だけを制御文脈
として走査する (初期化 TH001・条件 TH107、裸/メンバー
更新部の TH014、prep TH022・複合 TH032 は不変)。
新規診断コードなし (既存 TH007)。正常入力の生成バイトは
不変。旧期待追随なし。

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
R = 'raw_pt(0).ShiftX(1.px)'
P = '(raw_pt(0)).ShiftX(1.px)'
FN = 'fpgm { fn f(p: int) -> int { return p; } } '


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
    # --- 素通り受理だった括弧レシーバ形 (是正前 exit 0) ---
    for name, body in (
            ('compute', f'compute {{ {P}; }}'),
            ('compute 二重括弧',
             'compute { ((raw_pt(0))).ShiftY(2.px); }'),
            ('if本体', f'if (true) {{ {P}; }}'),
            ('while本体', f'while (false) {{ {P}; }}'),
            ('for本体',
             f'for (var i: int = 0; i < 1; i += 1) {{ {P}; }}'),
            ('when腕',
             f'when (ppem) {{ in 9..56 => {P}; }}'),
            ('whenブロック腕',
             f'when (ppem) {{ in 9..56 => {{ {P}; }} }}'),
            ('when腕 頂点1',
             'when (ppem) { in 9..56 => '
             '(raw_pt(1)).ShiftX(1.px); }'),
            ('when腕 変位2px',
             'when (ppem) { in 9..56 => '
             '(raw_pt(0)).ShiftX(2.px); }'),
            ('unsafeフラグなし when',
             f'unsafe {{ when (ppem) {{ in 9..56 => {P}; }} }}'),
            ('unsafe他フラグ when',
             'unsafe(AllowStackGlitch) { when (ppem) '
             f'{{ in 9..56 => {P}; }} }}')):
        expect(f'受理是正 括弧raw {name} => TH007',
               glyph(ALIGN + body), ['TH007'])

    # --- 素通り受理だった for更新部形 (是正前 exit 0) ---
    for name, body in (
            ('forupd', f'for (var i: int = 0; i < 1; {R}) {{ }}'),
            ('forupd 括弧', f'for (var i: int = 0; i < 1; {P}) {{ }}'),
            ('forupd 二重括弧',
             'for (var i: int = 0; i < 1; '
             '((raw_pt(0))).ShiftY(2.px)) { }'),
            ('forupd 頂点1',
             'for (var i: int = 0; i < 1; '
             'raw_pt(1).ShiftX(1.px)) { }'),
            ('入れ子for upd',
             'for (var i: int = 0; i < 1; i += 1) '
             f'{{ for (var j: int = 0; j < 1; {R}) {{ }} }}'),
            ('compute forupd',
             f'compute {{ for (var i: int = 0; i < 1; {R}) {{ }} }}'),
            ('if内 forupd',
             f'if (true) {{ for (var i: int = 0; i < 1; {R}) {{ }} }}'),
            ('unsafeフラグなし forupd',
             f'unsafe {{ for (var i: int = 0; i < 1; {R}) {{ }} }}'),
            ('unsafe他フラグ forupd',
             'unsafe(AllowStackGlitch) '
             f'{{ for (var i: int = 0; i < 1; {R}) {{ }} }}')):
        expect(f'受理是正 {name} => TH007',
               glyph(ALIGN + body), ['TH007'])

    # --- 既存エラー優先・文脈優先は不変 ---
    for name, src, code in (
            ('for初期化 raw shift',
             glyph(ALIGN + f'for ({R}; true; i += 1) {{ }}'),
             'TH001'),
            ('for条件 raw shift',
             glyph(ALIGN + f'for (var i: int = 0; {R}; '
                           'i += 1) { }'), 'TH107'),
            ('forupd 裸raw',
             glyph(ALIGN + 'for (var i: int = 0; i < 1; '
                           'raw_pt(0)) { }'), 'TH014'),
            ('forupd raw.Foo',
             glyph(ALIGN + 'for (var i: int = 0; i < 1; '
                           'raw_pt(0).Foo) { }'), 'TH014'),
            ('forupd raw.Align',
             glyph(ALIGN + 'for (var i: int = 0; i < 1; '
                           'raw_pt(0).AlignToGrid()) { }'),
             'TH056'),
            ('forupd shift引数zz',
             glyph(ALIGN + 'for (var i: int = 0; i < 1; '
                           'raw_pt(0).ShiftX(zz)) { }'), 'TH010'),
            ('forupd raw引数zz',
             glyph(ALIGN + 'for (var i: int = 0; i < 1; '
                           'raw_pt(zz).ShiftX(1.px)) { }'),
             'TH010'),
            ('compute 括弧raw.Align',
             glyph(ALIGN + 'compute { (raw_pt(0))'
                           '.AlignToGrid(); }'), 'TH056'),
            ('when 括弧raw.Foo',
             glyph(ALIGN + 'when (ppem) { in 9..56 => '
                           '(raw_pt(0)).Foo; }'), 'TH014'),
            ('compute f(raw).ShiftX',
             glyph(ALIGN + 'compute { f(raw_pt(0))'
                           '.ShiftX(1.px); }', FN), 'TH059'),
            ('when f(raw).ShiftX',
             glyph(ALIGN + 'when (ppem) { in 9..56 => '
                           'f(raw_pt(0)).ShiftX(1.px); }', FN),
             'TH014'),
            ('prep forupd raw',
             FN + f'prep {{ for (var i: int = 0; i < 1; {R}) '
                  f'{{ }} }} ' + glyph(ALIGN), 'TH022'),
            ('複合 forupd raw',
             glyph(f'compose("B" @(0,0)); '
                   f'for (var i: int = 0; i < 1; {R}) {{ }}')
             + ' glyph("B") {}', 'TH032'),
            ('メンバー参照 Align.Foo; (残FAIL振分け)',
             glyph(ALIGN + 'Baseline.AlignToGrid().Foo;'),
             'TH027'),
            ('when Shift連鎖呼出 (compiler122是正)',
             glyph(ALIGN + f'when (ppem) {{ in 9..56 => '
                           f'{S}.ShiftX(0.5.px); }}'), 'TH014')):
        expect(f'優先 {name} => {code}', src, [code])

    # --- 正常近傍の受理とバイト不変 (是正前実測ハッシュ) ---
    for name, src, codes, want in (
            ('align', glyph(ALIGN), [], '9d2643200f39f2b7'),
            ('when shift',
             glyph(ALIGN + f'when (ppem) {{ in 9..56 => {S}; }}'),
             [], '3fd8f6b95c8d17da'),
            ('unsafe raw',
             glyph(ALIGN + f'unsafe(RawPoints) {{ {R}; }}'),
             [], '51e182b46f3d1589'),
            ('unsafe compute 括弧raw',
             glyph(ALIGN + 'compute { unsafe(RawPoints) '
                           f'{{ {P}; }} }}'),
             [], '51e182b46f3d1589'),
            ('unsafe when 括弧raw',
             glyph(ALIGN + 'unsafe(RawPoints) { when (ppem) '
                           f'{{ in 9..56 => {P}; }} }}'),
             [], 'cdc91044750c29d3'),
            ('unsafe forupd raw',
             glyph(ALIGN + 'unsafe(RawPoints) '
                           f'{{ for (var i: int = 0; i < 1; {R}) '
                           '{ } }'),
             [], '25a56aa2ecd6fd53'),
            ('forupd selector shift',
             glyph(ALIGN + f'for (var i: int = 0; i < 1; {S}) '
                           '{ }'),
             [], '3484e648cbd5008a'),
            ('compute 括弧selector shift',
             glyph(ALIGN + 'compute { (Baseline)'
                           '.ShiftY(1.px); }'),
             [], 'fd99cf3e73a6047f'),
            ('when 括弧selector shift',
             glyph(ALIGN + f'when (ppem) {{ in 9..56 => '
                           f'({I}).ShiftX(0.5.px); }}'),
             [], '3fd8f6b95c8d17da')):
        r = expect(f'バイト不変 {name}', src, codes)
        got = hashlib.sha256(r.font_bytes or b'').hexdigest()[:16]
        check(f'バイト不変 {name} hash', got == want,
              f'({got} want={want})')

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f'{passed}/{len(RESULTS)} PASS')
    return 0 if passed == len(RESULTS) else 1


if __name__ == '__main__':
    sys.exit(main())
