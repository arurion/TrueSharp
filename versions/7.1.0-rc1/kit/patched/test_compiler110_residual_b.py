#!/usr/bin/env python3
"""compiler110 系統B: stab 例外左辺の非具象ターゲット是正。

テーマ (compiler109 残FAIL候補): stab 例外左辺の TH004 化け。
仕様 5.6.2 節 6 項: exceptions 左辺は具象変位ターゲット
(EdgeRef / PointRef) のみに限定され、StemPair 等の抽象型・
TokenRef・トポロジー中間エンティティ・幾何操作メソッド適用
結果 (void 式含む)・非セレクタ型式 (スカラー値・tape・関数等)
は TH007 より優先して TH014: InapplicableSelectorMethod。
左辺検証の優先は (構文・未定義識別子 TH005/TH004/TH059 等を
除き) TH014 > TH007 > TH044 > TH104。候補なし抽出は TH004、
一意に決まらない場合は TH067。

実測 (是正前): スカラー変数 xi/xb/xp・val sc・tape arr
(TH104)・arr[0]・arr.length・関数名 my_fn/fv・呼出 my_fn()・
リテラル 1/1.px/true・ppem・括弧形・xi.Foo 等のメンバー形・
幾何メソッド結果 e.AlignToGrid() / vp.Outer.ShiftX(1.px) /
Baseline.Touch() 等が全て抽出 TH004 に化けていた。さらに
raw_pt(0).AlignToGrid() / .ShiftX(1.px) / .Foo() /
(raw_pt(0)).AlignToGrid() は RawPoints 付きで受理され、
例外が生成段で黙って落ちて例外なしと同一バイトだった
(安全側でない素通り。根は _chain_handle の raw_pt パターンが
'.AlignToGrid()' を添字テキストへ貪欲に吸収し PointRef と
判定したこと)。

是正: _parse_stab が左辺を _stab_lhs_nonselector で分類し、
既知の非セレクタ形 (スカラー/tape/関数名・呼出結果・
リテラル・幾何メソッド結果、括弧形含む) を TH014 とする。
未知名前 (zz・unknown_fn TH010、unknown_fn() TH057、引数個数
TH016、型名 StemPair/Selector TH010)、未知大文字連鎖
Foo.Bar の存在しないセレクタ基底 TH004、添字形
e[0]/vp.Outer[0]/Baseline[0]、raw_pt(0) 単独の TH007、
中間エンティティ・TokenRef の既存 TH014、文脈禁止
TH022/TH032/TH046/TH047 は従来どおり不変。新規診断コード
なし。正常入力の生成バイトは不変。旧期待追随なし。

残FAIL境界 (本是正の対象外): plain350/358 文面重なり、
不適合レシーバ呼出同士の比較の振分け、幾何ヘッド tape 長
TH022 優先、大域 tape 前方 .length TH044 は従来どおり残FAIL。
(Tokens.ZZ 左辺 TH014・Tokens.W.Width/AlignToGrid() TH005・
Contour.Extremes.Top TH004 の旧期待は compiler111 系統Bで
TH005/TH014/TH014 へ是正され、本テストも追随した。)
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
PRE = ('var xi: int = 1; var xb: bool = true; var xp: px = 1.px; '
       'val vp = VerticalPair.Leftmost; '
       'val hb = HorizontalBar.Middle; '
       'val e: EdgeRef = VerticalPair.Leftmost.Outer; '
       'val t: TokenRef = Tokens.W; '
       'tape<int, 4> arr; val sc = 3; val p = raw_pt(1); ')


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def expect(name, src, codes):
    r = fullpath.compile_source(src)
    ok = r.codes == codes and bool(r.font_bytes) == (not codes)
    check(name, ok, f"({r.codes} want={codes})")
    return r


def stab(lhs, flags='AllowCorruptor, RawPoints', rhs='2.px',
         pre=PRE):
    return (FN + TOK + f'unsafe({flags}) glyph("A") {{ {ALIGN} {pre}'
            'stab { interval = 1.frames; displacement { '
            f'default = 0.px; exceptions = {{ {lhs} => {rhs} }}; '
            '} } }')


def main() -> int:
    # --- 非セレクタ型式・関数名・呼出結果: TH014 (是正前 TH004、
    #     arr のみ TH104) ---
    for lhs in ('xi', 'xb', 'xp', 'sc', 'arr', 'arr[0]',
                'arr.length', 'my_fn', 'fv', 'my_fn()', 'fvi(1)',
                '1', '1.px', 'true', 'ppem', '(xi)', '(1)',
                '(my_fn)', '(-1)', '(xi + 1)', '(1 + 1)', '(!xb)',
                '(cast<int>(1))', 'xi.Foo', 'arr.Foo', 'my_fn.Foo',
                'ppem.Width'):
        expect(f'非セレクタ {lhs} => TH014', stab(lhs), ['TH014'])

    # --- 幾何メソッド結果: TH014 (raw_pt 形は是正前受理され
    #     例外が黙って落ちた) ---
    for lhs in ('raw_pt(0).AlignToGrid()', 'raw_pt(0).Touch()',
                'raw_pt(0).ShiftX(1.px)', 'raw_pt(0).Foo()',
                'raw_pt(0).AlignToGrid(1)',
                '(raw_pt(0)).AlignToGrid()',
                '((raw_pt(0))).ShiftX(1.px)',
                'e.AlignToGrid()', 'e.Touch()',
                'vp.Outer.ShiftX(1.px)', 'vp.AlignToGrid()',
                'p.AlignToGrid()', 'Baseline.Touch()',
                'CapHeight.ShiftY(1.px)',
                'Contour[0].Extremes.Top.AlignToGrid()',
                'VerticalPair.Leftmost.Outer.AlignToGrid()',
                'VerticalPair.Leftmost.AlignToGrid()',
                't.AlignToGrid()', '(vp.Outer).AlignToGrid()',
                '((e)).AlignToGrid()', '(Baseline).AlignToGrid()'):
        expect(f'メソッド結果 {lhs} => TH014', stab(lhs), ['TH014'])

    # --- 優先: TH014 > TH007 / TH104、配置 TH047・文脈禁止は不変 ---
    pre2 = ('var xi: int = 1; '
            'val e: EdgeRef = VerticalPair.Leftmost.Outer; ')
    for name, src, code in (
            ('raw_ptメソッド TH014>TH007',
             stab('raw_pt(0).AlignToGrid()', 'AllowCorruptor',
                  pre=pre2), 'TH014'),
            ('raw_pt単独 TH007',
             stab('raw_pt(0)', 'AllowCorruptor', pre=pre2), 'TH007'),
            ('xi 右辺型不一致 TH014>TH104',
             stab('xi', 'AllowCorruptor', rhs='1', pre=pre2),
             'TH014'),
            ('xi 右辺動的 TH014>TH044',
             stab('xi', 'AllowCorruptor', rhs='xi', pre=pre2),
             'TH014'),
            ('AllowCorruptor欠如 TH047',
             stab('xi', 'RawPoints', pre=pre2), 'TH047'),
            ('正常左辺 右辺型不一致 TH104',
             stab('e', 'AllowCorruptor', rhs='1', pre=pre2),
             'TH104')):
        expect(f'優先 {name}; {code}', src, [code])
    stab_xi = ('stab { interval = 1.frames; displacement { '
               'default = 0.px; exceptions = { xi => 2.px }; } }')
    for name, src, code in (
            ('複合 TH032',
             FN + TOK + 'unsafe(AllowCorruptor) glyph("B") { '
             + ALIGN + ' } glyph("A") { compose("B" @(0, 0)); '
             'var xi: int = 1; ' + stab_xi + ' }', 'TH032'),
            ('prep TH022',
             'prep { var xi: int = 1; ' + stab_xi + ' } '
             'glyph("A") { ' + ALIGN + ' }', 'TH022'),
            ('compute TH046',
             'unsafe(AllowCorruptor) glyph("A") { ' + ALIGN
             + ' var xi: int = 1; compute { ' + stab_xi + ' } }',
             'TH046'),
            ('fn TH022',
             'fpgm { fn f() { var xi: int = 1; ' + stab_xi
             + ' } } glyph("A") { ' + ALIGN + ' }', 'TH022')):
        expect(f'文脈 {name}; {code}', src, [code])

    # --- 近傍の不変 (未知・存在しないセレクタ・添字形等) ---
    for lhs, code in (
            ('StemPair', 'TH010'), ('Selector', 'TH010'),
            ('EdgeRef', 'TH010'), ('Tokens', 'TH010'),
            ('Tokens.W.Width', 'TH014'),
            ('Tokens.W.AlignToGrid()', 'TH014'),
            ('Tokens.ZZ', 'TH005'), ('Tokens.W', 'TH014'),
            ('t', 'TH014'), ('vp', 'TH014'), ('hb', 'TH014'),
            ('VerticalPair.Leftmost', 'TH014'),
            ('Contour[0]', 'TH014'), ('Contour[0].Extremes',
             'TH014'), ('vp.Width', 'TH014'),
            ('VerticalPair.Foo', 'TH014'), ('vp.Foo', 'TH014'),
            ('zz', 'TH010'), ('zz.Outer', 'TH010'),
            ('unknown_fn', 'TH010'), ('unknown_fn()', 'TH057'),
            ('fvi()', 'TH016'), ('my_fn(1)', 'TH016'),
            ('arr[zz]', 'TH010'), ('raw_pt(zz)', 'TH010'),
            ('Foo.Bar', 'TH004'), ('Foo.Bar.Baz', 'TH004'),
            ('e[0]', 'TH004'), ('vp.Outer[0]', 'TH004'),
            ('Baseline[0]', 'TH004'),
            ('Contour.Extremes.Top', 'TH014'),
            ('Contour[9].Extremes.Top', 'TH108'),
            ('1 + 1', 'TH001')):
        expect(f'不変 {lhs} => {code}', stab(lhs), [code])

    # --- 正常近傍の受理 ---
    for lhs in ('VerticalPair.Leftmost.Outer', 'vp.Outer', 'e',
                'Baseline', 'CapHeight', 'Contour[0].Extremes.Top',
                'raw_pt(0)', 'raw_pt(1 + 1)', '(e)', '(vp).Outer',
                '(VerticalPair.Leftmost.Outer)'):
        expect(f'正常 {lhs} => 受理', stab(lhs), [])

    # --- 正常入力バイト不変 (是正前実測ハッシュ) ---
    def stab_src(lhs, pre=''):
        exc = f'exceptions = {{ {lhs} => 2.px }}; ' if lhs else ''
        return ('unsafe(AllowCorruptor, RawPoints) glyph("A") { '
                + ALIGN + ' ' + pre
                + 'stab { interval = 1.frames; displacement { '
                + 'default = 0.px; ' + exc + '} } }')
    for name, src, want in (
            ('Alignのみ', f'glyph("A") {{ {ALIGN} }}',
             '9d2643200f39f2b7'),
            ('stab例外なし', stab_src(None), '462c6485d1f2a3da'),
            ('stab辺例外', stab_src('VerticalPair.Leftmost.Outer'),
             '6fe5f95a1289a550'),
            ('stab別名例外',
             stab_src('e', 'val e = VerticalPair.Leftmost.Inner; '),
             '1beb387912978b8d'),
            ('stab raw_pt例外', stab_src('raw_pt(0)'),
             '845c30c6e3425b82'),
            ('stab Baseline例外', stab_src('Baseline'),
             '1e057acd32ec90ec'),
            ('stab Contour例外',
             stab_src('Contour[0].Extremes.Top'),
             'edcc4ad9a4ddcca8')):
        r = expect(f'バイト不変 {name}', src, [])
        got = hashlib.sha256(r.font_bytes or b'').hexdigest()[:16]
        check(f'バイト不変 {name} hash', got == want,
              f'({got} want={want})')

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f'{passed}/{len(RESULTS)} PASS')
    return 0 if passed == len(RESULTS) else 1


if __name__ == '__main__':
    sys.exit(main())
