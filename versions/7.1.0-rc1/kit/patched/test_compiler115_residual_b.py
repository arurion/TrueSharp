#!/usr/bin/env python3
"""compiler115 系統B: 生成側 post 名の衝突の素通り是正。

テーマ (compiler114 残FAIL候補): 生成側 post 名の正規化形
そのものは仕様 5.2.7 の正規化と一致しない場合があり、
仕様正規化では衝突しない対が生成側の改名で衝突して
後出が黙って ".2" 付きへ改名される形を実測し、安全側で
ない既存受理であることを確認して是正した。

実測 (是正前): glyph("あい") と glyph("_3042_3044") の
併存は受理され生成まで届き (生成フォント全体 SHA-256
先頭 90a2140da497266b、逆順も同値)、生成フォントの
グリフ順は ['.notdef', '_3042_3044', '_3042_3044.2'] で
後出が黙って改名されていた。仕様正規化では "あい" は
uni3042_uni3044 で衝突しないため compiler114 の
TH050 には当たらなかった。根は生成側 fullfont.make の
格納名導出 (latin-1 名はそのまま、複数文字の非 ASCII は
_XXXX へ折る) と重複時の ".2" 付与が宣言段で検査されて
いなかったこと。同型は "あA"/"_3042A"、"éあ"/
"_00E9_3042"、"漢字"/"_6F22_5B57"、非 BMP 混じり、
空白・記号混じり、および自動合成 .notdef との関係で
".notdef" (格納名 .notdef.2) と ".notdef.2" の併存
(順序により .notdef.2.2 / .notdef.3 へ改名) でも起きた。

是正: 宣言段で生成側格納名の重複回避改名を模擬し、
改名される後出を既存 TH050 とする (新規診断コード
なし)。格納名の正規化形そのものは変えないため、
衝突しない正常入力の生成バイトは不変 (単独 "あい" の
格納名 _3042_3044、".notdef" 単独の .notdef.2 等は
従来どおり)。仕様正規化で既に TH050 の対と元名完全
一致の重複は二重診断しない。長さ不正 (TH043) の宣言は
種にも対象にもしない (空名+"glyph" は TH043 のまま)。
優先順位は既存の重複宣言 TH050 と同じ (本文の名前解決
TH010 とは位置順、TH043 より先)。Modify
(known_glyph_names あり) は宣言が既存グリフへの別名で
Standalone 合成が出力でないため対象外とし、既知名との
照合は残FAILとして維持する。旧期待追随なし、期待緩和
なし。

GA・凍結・完了宣言ではない。失敗は FAIL 明示・非0終了。
"""
from __future__ import annotations

import hashlib
import io
import os
import sys

_BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _BASE)
import fullpath  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402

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


def order_of(r):
    if not r.font_bytes:
        return None
    return TTFont(io.BytesIO(r.font_bytes)).getGlyphOrder()


def main() -> int:
    # --- 生成側格納名の衝突: TH050 (是正前は受理・黙って改名) ---
    pairs = [
        ('あい', '_3042_3044'), ('_3042_3044', 'あい'),
        ('あA', '_3042A'), ('Aあ', 'A_3042'),
        ('éあ', '_00E9_3042'), ('漢字', '_6F22_5B57'),
        ('\U00010000x', '_10000x'), ('x\U00010000', 'x_10000'),
        ('あ ', '_3042 '), (' あ', ' _3042'),
        ('あ+い', '_3042+_3044'), ('あ-い', '_3042-_3044'),
        # 自動合成 .notdef との関係: .notdef の格納名は
        # .notdef.2 なので、リテラル .notdef.2 と併存すると
        # どちらかがさらに改名される (順序依存)
        ('.notdef', '.notdef.2'), ('.notdef.2', '.notdef'),
    ]
    for a, b in pairs:
        expect(f'衝突 {a!r}+{b!r} => TH050',
               glyph(a) + ' ' + glyph(b), ['TH050'])
    expect('衝突 非隣接 あい+A+_3042_3044 => TH050',
           glyph('あい') + ' ' + glyph('A') + ' '
           + glyph('_3042_3044'), ['TH050'])
    expect('衝突 unsafe => TH050',
           'unsafe(RawPoints) ' + glyph('あい') + ' '
           + glyph('_3042_3044'), ['TH050'])
    expect('衝突 + compose("あい") 参照 => TH050',
           glyph('あい') + ' ' + glyph('_3042_3044')
           + ' glyph("B") { compose("あい" @(0, 0)); }',
           ['TH050'])
    expect('衝突 + metrics("_3042_3044") => TH050',
           glyph('あい') + ' ' + glyph('_3042_3044')
           + ' metrics("_3042_3044")'
           ' { advance = 100.funits; }', ['TH050'])
    expect('衝突 + kerning pair => TH050',
           glyph('あい') + ' ' + glyph('_3042_3044')
           + ' kerning { pair("あい", "_3042_3044")'
           ' => 10.funits; }', ['TH050'])
    expect('衝突 三つ巴 あい+_3042_3044+_3042_3044.2'
           ' => TH050',
           glyph('あい') + ' ' + glyph('_3042_3044') + ' '
           + glyph('_3042_3044.2'), ['TH050'])

    # --- 優先順位: 既存の重複宣言 TH050 と同じ ---
    expect('優先 本文zz 1件目 => TH010',
           glyph('あい', 'zz = 1;') + ' ' + glyph('_3042_3044'),
           ['TH010'])
    expect('優先 本文zz 2件目 => TH050',
           glyph('あい') + ' ' + glyph('_3042_3044', 'zz = 1;'),
           ['TH050'])
    expect('優先 衝突+64バイト名 => TH050',
           glyph('あい') + ' ' + glyph('_3042_3044') + ' '
           + glyph('a' * 64), ['TH050'])
    expect('優先 64バイト名+衝突 => TH050',
           glyph('a' * 64) + ' ' + glyph('あい') + ' '
           + glyph('_3042_3044'), ['TH050'])

    # --- 近傍不変: 衝突しない格納名・既存診断 ---
    for name in ('あい', '_3042_3044', '_3042_3044.2',
                 '.notdef', '.notdef.2', 'éあ', '漢字', 'A',
                 'a+b'):
        expect(f'不変 単独 {name!r} => 受理', glyph(name), [])
    for a, b in (('あい', '_3042_3044.2'),
                 ('_3042_3044.2', 'あい'),
                 ('あい', '_3042_3044.3'),
                 ('あい', '_3042_3045'), ('あい', '_3044_3042'),
                 ('あい', 'uni3042'), ('あい', 'A'),
                 ('.notdef', '.notdef.3'),
                 ('.notdef.3', '.notdef'),
                 ('.notdef.2', 'A'), ('.notdef', 'A')):
        expect(f'不変 非衝突 {a!r}+{b!r} => 受理',
               glyph(a) + ' ' + glyph(b), [])
    # 格納名そのものは従来どおり (正規化形は変えていない)
    r = expect('不変 あい単独の格納名', glyph('あい'), [])
    check('不変 あい単独のグリフ順',
          order_of(r) == ['.notdef', '_3042_3044'],
          f'({order_of(r)})')
    r = expect('不変 .notdef単独の格納名', glyph('.notdef'), [])
    check('不変 .notdef単独のグリフ順',
          order_of(r) == ['.notdef', '.notdef.2'],
          f'({order_of(r)})')
    r = expect('不変 あい+_3042_3044.2 の格納名',
               glyph('あい') + ' ' + glyph('_3042_3044.2'), [])
    check('不変 あい+_3042_3044.2 のグリフ順',
          order_of(r) == ['.notdef', '_3042_3044',
                          '_3042_3044.2'],
          f'({order_of(r)})')
    # 既存診断は不変で、二重診断しない
    r = expect('不変 仕様post衝突 あ+uni3042 => TH050',
               glyph('あ') + ' ' + glyph('uni3042'), ['TH050'])
    check('不変 仕様post衝突は単一診断',
          [d.code for d in r.all_diagnostics] == ['TH050'],
          f'({[d.code for d in r.all_diagnostics]})')
    r = expect('不変 仕様post衝突 あい+uni3042_uni3044'
               ' => TH050',
               glyph('あい') + ' ' + glyph('uni3042_uni3044'),
               ['TH050'])
    check('不変 仕様post衝突(複数文字)は単一診断',
          [d.code for d in r.all_diagnostics] == ['TH050'],
          f'({[d.code for d in r.all_diagnostics]})')
    expect('不変 同名重複 あい => TH050',
           glyph('あい') + ' ' + glyph('あい'), ['TH050'])
    expect('不変 同名重複 .notdef => TH050',
           glyph('.notdef') + ' ' + glyph('.notdef'), ['TH050'])
    expect('不変 空名+glyph => TH043',
           glyph('') + ' ' + glyph('glyph'), ['TH043'])
    expect('不変 glyph+空名 => TH043',
           glyph('glyph') + ' ' + glyph(''), ['TH043'])
    # Modify (既知名あり) は対象外: 宣言は既存グリフへの
    # 別名であり Standalone 合成は出力でない (残FAIL維持)
    r = fullpath.Compiler(
        glyph('あい') + ' ' + glyph('_3042_3044'),
        known_glyph_names={'uni3042'},
        asm_call_unknown=True).compile()
    check('不変 Modify既知名ありは対象外 => 受理',
          r.codes == [] and bool(r.font_bytes),
          f'({r.codes})')

    # --- 正常入力バイト不変 (是正前実測ハッシュ) ---
    for name, src, want in (
            ('あいのみ', glyph('あい'), 'aceeabf7738afd01'),
            ('_3042_3044のみ', glyph('_3042_3044'),
             'aceeabf7738afd01'),
            ('.notdefのみ', glyph('.notdef'),
             '458bce0cb4fe3b59'),
            ('.notdef.2のみ', glyph('.notdef.2'),
             '17c336010636368a'),
            ('éあのみ', glyph('éあ'), 'f6f6eab1e8dae3dd'),
            ('Aのみ', glyph('A'), '9d2643200f39f2b7'),
            ('a+bのみ', glyph('a+b'), 'd1c83be08b8b8bf4'),
            ('あい+A', glyph('あい') + ' ' + glyph('A'),
             'fc7efe1f1ed257a2'),
            ('あい+_3042_3044.2',
             glyph('あい') + ' ' + glyph('_3042_3044.2'),
             '90a2140da497266b'),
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
