#!/usr/bin/env python3
"""compiler113 系統B: 空グリフ名の素通り是正。

テーマ (残FAIL候補の実測比較): plain350/358 文面重なりと
stab 例外左辺まわりは compiler111/112 実測どおり受理がなく
拒否方向の振分け境界にとどまるため、近傍の宣言まわりを
実測し、安全側でない既存受理として「空グリフ名」を選んだ。

仕様照合: 5.2.7 節、ソース上の元グリフ名および post
正規化後 ASCII 名の双方でバイト長が空文字列 (0 バイト)
または 63 バイト超過なら TH043: InvalidGlyphNameLength。
同一グリフ名の重複宣言は TH050 (5.2.5 節 2 項)。

実測 (是正前): glyph("") { Align... } が受理され生成まで
届いていた (単独 d372ac726673bfb4、"A" 併用
3b527470e00d7dc0、生成フォント全体 SHA-256 先頭)。
空名を2回宣言しても合成名 glyph0/glyph1 に化けて重複
TH050 にも当たらず受理され、compose("") は空名グリフが
宣言済みでも TH028 だった。根は構造解析が空文字列の
グリフ名を falsy として合成名 glyph{連番} へ置換して
おり、既存の TH043 長さ検査 (not decoded) に空名が
届かなかったこと。64 バイト名・非 ASCII 9 文字名の
TH043、63 バイト名・空白名・"+" 名の受理は従来どおり。

是正: 明示された空名は空のまま保持し、既存 TH043 検査に
届かせる (新規診断コードなし)。名前自体がない形は従来
どおり文法 TH001、空名重複は TH050、本文の名前解決
TH010 等の既存優先は不変。正常入力バイトは不変。
旧期待追随なし (是正対象の旧期待は無かった)。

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
    # --- 空グリフ名: TH043 (是正前は受理・生成) ---
    expect('空名 単独 => TH043', glyph(''), ['TH043'])
    expect('空名 空本文 => TH043', glyph('', ''), ['TH043'])
    expect('空名 computeのみ => TH043',
           glyph('', 'compute { var x: int = 1; }'), ['TH043'])
    expect('空名 unsafe => TH043',
           'unsafe(RawPoints) ' + glyph(''), ['TH043'])
    expect('空名 unsafe複数 => TH043',
           'unsafe(RawPoints, AllowCorruptor) ' + glyph(''),
           ['TH043'])
    for other in ('A', 'B', '.notdef', 'glyph0', 'glyph1',
                  ' ', 'a+b'):
        expect(f'空名 + "{other}" => TH043',
               glyph('') + ' ' + glyph(other), ['TH043'])
        expect(f'"{other}" + 空名 => TH043',
               glyph(other) + ' ' + glyph(''), ['TH043'])
    # 空名の重複は合成名に化けず TH050
    expect('空名 重複 => TH050',
           glyph('') + ' ' + glyph(''), ['TH050'])
    expect('空名 重複 (間にA) => TH050',
           glyph('') + ' ' + glyph('A') + ' ' + glyph(''),
           ['TH050'])
    # 空名グリフへの参照があっても TH043 が立つ
    expect('空名 + metrics("") => TH043',
           glyph('') + ' metrics("") { advance = 100.funits; }',
           ['TH043'])
    expect('空名 + compose("") => TH043',
           glyph('') + ' glyph("A") { compose("" @(0, 0)); }',
           ['TH043'])
    expect('空名 + kerning pair("") => TH043',
           glyph('') + ' ' + glyph('A')
           + ' kerning { pair("", "A") => 10.funits; }',
           ['TH043'])
    # 本文の名前解決優先は不変 (64バイト名と同じ順序)
    expect('空名 本文zz => TH010',
           glyph('', 'zz = 1;'), ['TH010'])
    expect('64名 本文zz => TH010',
           glyph('a' * 64, 'zz = 1;'), ['TH010'])

    # --- 近傍不変: 長さ境界・参照不在・文法 ---
    for name, codes in (
            ('a' * 63, []), ('a' * 64, ['TH043']),
            ('a' * 100, ['TH043']),
            ('あ' * 8, []), ('あ' * 9, ['TH043']),
            (' ', []), ('a+b', []), ('.notdef', []),
            ('A', []), ('base_stem', [])):
        expect(f'不変 名前長{len(name)} "{name[:8]}" => {codes}',
               glyph(name), codes)
    expect('不変 metrics("") 宣言なし => TH042',
           glyph('A') + ' metrics("") { advance = 100.funits; }',
           ['TH042'])
    expect('不変 compose("") 宣言なし => TH028',
           glyph('B') + ' glyph("A") { compose("" @(0, 0)); }',
           ['TH028'])
    expect('不変 kerning pair("") 宣言なし => TH033',
           glyph('A') + ' kerning { pair("", "A")'
           ' => 10.funits; }', ['TH033'])
    expect('不変 同名重複 A => TH050',
           glyph('A') + ' ' + glyph('A'), ['TH050'])
    for src in (f'glyph {{ {ALIGN} }}',
                f'glyph() {{ {ALIGN} }}',
                f'glyph(A) {{ {ALIGN} }}',
                f'glyph("A", "B") {{ {ALIGN} }}',
                f'glyph "A" {{ {ALIGN} }}',
                f'glyph("A" 1) {{ {ALIGN} }}'):
        expect(f'不変 宣言形 {src[:18]} => TH001', src, ['TH001'])

    # --- 正常入力バイト不変 (是正前実測ハッシュ) ---
    for name, src, want in (
            ('Aのみ', glyph('A'), '9d2643200f39f2b7'),
            ('63バイト名', glyph('a' * 63), 'fce46cece3437c82'),
            ('空白名', glyph(' '), 'c23996d1e214eae2'),
            ('.notdef+A', glyph('.notdef') + ' ' + glyph('A'),
             'eaedaff025cdc004')):
        r = expect(f'バイト不変 {name}', src, [])
        got = hashlib.sha256(r.font_bytes or b'').hexdigest()[:16]
        check(f'バイト不変 {name} hash', got == want,
              f'({got} want={want})')

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f'{passed}/{len(RESULTS)} PASS')
    return 0 if passed == len(RESULTS) else 1


if __name__ == '__main__':
    sys.exit(main())
