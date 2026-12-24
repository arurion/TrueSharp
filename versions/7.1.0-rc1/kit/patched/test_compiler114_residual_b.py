#!/usr/bin/env python3
"""compiler114 系統B: post 正規化後名の衝突の素通り是正。

テーマ (compiler113 残FAIL候補): glyph("あ") と
glyph("uni3042") の併存が受理される形を実測し、安全側で
ない既存受理であることを確認して是正した。

仕様照合: 5.2.7 節、正規化後の post グリフ名が他グリフの
post 名と重複衝突した場合 (例: "あ" と開発用名
"uni3042" の併存、"U+0000" と "U_uni002B_0000" の併存)
は TH050: DuplicateDeclaration。許容文字集合
[A-Za-z0-9._-] 外の文字は単一コードポイントなら
uniXXXX / uXXXXX、複数列なら許容区間を保持し非許容
1 文字ごとに展開して "_" で連結する。

実測 (是正前): 上記併存はいずれも受理され生成まで届き
(あ+uni3042 は生成フォント全体 SHA-256 先頭
1ea8feada08c2dd9)、生成側で後出が uni3042.2 へ黙って
改名されていた。根は宣言段に post 名の重複検査がなく、
元名の完全一致重複 (TH050) と Unicode 写像重複
(TH040) しか見ていなかったこと。別実装 a01_blind2 は
既に post 衝突を TH050 としていた。

是正: 宣言段で正規化後 post 名の重複を既存 TH050 と
する (新規診断コードなし)。エスケープ表記で復号後が
同じ名前になる形 (例: "A" と "\\u{41}") も post 名が
一致するため TH050。元名完全一致の重複は従来どおり
構造解析の TH050 のみで二重診断しない。自動合成
.notdef は種にしないため ".notdef" 単独宣言は従来
どおり合法で、2 件目が同じ post 名へ正規化される場合
だけ衝突する。優先順位は既存の重複宣言と同じ
(name 相: 本文の名前解決 TH010 とは位置順、TH043 /
TH040 より先)。正常入力バイトは不変。旧期待追随なし
(是正対象の旧期待は無かった)。

対象は宣言同士の衝突のみ。Modify の既知グリフ名
(known_glyph_names) との照合と、生成側 post 名の
正規化形そのもの (例: "a+b" 単独の格納名) は本弾の
範囲外として残す。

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


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def expect(name, src, codes):
    r = fullpath.compile_source(src)
    ok = r.codes == codes and bool(r.font_bytes) == (not codes)
    check(name, ok, f"({r.codes} want={codes})")
    return r


def glyph(name, body=ALIGN):
    return f'glyph("{name}") {{ {body} }}'


def main() -> int:
    # --- post 正規化後名の衝突: TH050 (是正前は受理・生成) ---
    pairs = [
        ('あ', 'uni3042'), ('uni3042', 'あ'),
        ('U+0000', 'U_uni002B_0000'),
        ('a+b', 'a_uni002B_b'), (' ', 'uni0020'),
        ('+', 'uni002B'),
        ('あいう', 'uni3042_uni3044_uni3046'),
        ('myGlyph+99', 'myGlyph_uni002B_99'),
        ('\U00010000', 'u10000'), ('é', 'uni00E9'),
        ('a b', 'a_uni0020_b'),
        # エスケープ表記: 復号後の名前・post 名が一致する形
        ('A', r'\u{41}'), ('あ', r'\u{3042}'),
        (r'\u{3042}', 'uni3042'), ('a+b', r'a\u{2B}b'),
        ('.notdef', r'\u{2E}notdef'),
        # cmap 対象外コードポイントでも post 名は衝突する
        ('uniFFFF', '\uffff'), ('u10FFFF', '\U0010ffff'),
    ]
    for a, b in pairs:
        expect(f'衝突 {a!r}+{b!r} => TH050',
               glyph(a) + ' ' + glyph(b), ['TH050'])
    expect('衝突 非隣接 あ+A+uni3042 => TH050',
           glyph('あ') + ' ' + glyph('A') + ' ' + glyph('uni3042'),
           ['TH050'])
    expect('衝突 unsafe => TH050',
           'unsafe(RawPoints) ' + glyph('あ') + ' '
           + glyph('uni3042'), ['TH050'])
    expect('衝突 + compose("あ") 参照 => TH050',
           glyph('あ') + ' ' + glyph('uni3042')
           + ' glyph("B") { compose("あ" @(0, 0)); }', ['TH050'])
    expect('衝突 + metrics("uni3042") => TH050',
           glyph('あ') + ' ' + glyph('uni3042')
           + ' metrics("uni3042") { advance = 100.funits; }',
           ['TH050'])
    expect('衝突 + kerning pair => TH050',
           glyph('あ') + ' ' + glyph('uni3042')
           + ' kerning { pair("あ", "uni3042")'
           ' => 10.funits; }', ['TH050'])

    # --- 優先順位: 既存の重複宣言 TH050 と同じ ---
    expect('優先 本文zz 1件目 => TH010',
           glyph('あ', 'zz = 1;') + ' ' + glyph('uni3042'),
           ['TH010'])
    expect('優先 本文zz 2件目 => TH050',
           glyph('あ') + ' ' + glyph('uni3042', 'zz = 1;'),
           ['TH050'])
    expect('優先 衝突+64バイト名 => TH050',
           glyph('あ') + ' ' + glyph('uni3042') + ' '
           + glyph('a' * 64), ['TH050'])
    expect('優先 64バイト名+衝突 => TH050',
           glyph('a' * 64) + ' ' + glyph('あ') + ' '
           + glyph('uni3042'), ['TH050'])
    expect('優先 あ9+post名リテラル => TH050',
           glyph('あ' * 9) + ' '
           + glyph('_'.join(['uni3042'] * 9)), ['TH050'])

    # --- 近傍不変: 衝突しない名前・既存診断 ---
    for name in ('あ', 'uni3042', 'U+0000', 'U_uni002B_0000',
                 'a+b', 'a_uni002B_b', ' ', 'uni0020', 'A',
                 'uni0041', '.notdef', r'\u{2E}notdef', 'あい'):
        expect(f'不変 単独 {name!r} => 受理', glyph(name), [])
    for a, b in (('あ', 'uni3043'), ('あ', 'い'),
                 ('A', 'uni0041'), ('A', 'uni3042'),
                 ('.notdef', 'A'), ('あ', 'A'),
                 ('あい', 'uni3042')):
        expect(f'不変 非衝突 {a!r}+{b!r} => 受理',
               glyph(a) + ' ' + glyph(b), [])
    expect('不変 同名重複 A => TH050',
           glyph('A') + ' ' + glyph('A'), ['TH050'])
    expect('不変 64バイト名重複 => TH050',
           glyph('a' * 64) + ' ' + glyph('a' * 64), ['TH050'])
    expect('不変 空名重複 => TH050',
           glyph('') + ' ' + glyph(''), ['TH050'])
    expect('不変 空名+A => TH043',
           glyph('') + ' ' + glyph('A'), ['TH043'])
    expect('不変 acute+´ => TH040',
           glyph('acute') + ' ' + glyph('´'), ['TH040'])

    # --- 正常入力バイト不変 (是正前実測ハッシュ) ---
    for name, src, want in (
            ('Aのみ', glyph('A'), '9d2643200f39f2b7'),
            ('あのみ', glyph('あ'), '12fd606b3cc55f33'),
            ('uni3042のみ', glyph('uni3042'),
             '601af820cf1b9723'),
            ('あ+A', glyph('あ') + ' ' + glyph('A'),
             '742e94db04b7e29e'),
            ('.notdef+A', glyph('.notdef') + ' ' + glyph('A'),
             'eaedaff025cdc004'),
            ('a+bのみ', glyph('a+b'), 'd1c83be08b8b8bf4')):
        r = expect(f'バイト不変 {name}', src, [])
        got = hashlib.sha256(r.font_bytes or b'').hexdigest()[:16]
        check(f'バイト不変 {name} hash', got == want,
              f'({got} want={want})')

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f'{passed}/{len(RESULTS)} PASS')
    return 0 if passed == len(RESULTS) else 1


if __name__ == '__main__':
    sys.exit(main())
