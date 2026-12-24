#!/usr/bin/env python3
"""compiler111 系統B: stab 例外左辺の未知 Tokens メンバー・
セレクタ基底形の診断是正と plain350/358 影響実測。

テーマ (compiler110 残FAIL): Tokens.ZZ 左辺の既存 TH014 と
plain350/358 文面重なり周辺。

仕様照合:
- 3.2.2 節 1 項: Tokens 名前空間に対する未知トークン参照は
  TH005: UndefinedToken。Contour に対するインデックスなし
  アクセス (Contour.Extremes 等) や呼出形式 Contour(0) は
  TH014。
- 5.6.2 節 6 項: exceptions 左辺は EdgeRef/PointRef のみ。
  TokenRef・中間エンティティ・非セレクタ型式は TH014。
  ただし構文・未定義識別子エラー (TH005 未知トークン /
  TH004 存在しないセレクタ / TH059 等) を除いた左辺検証の
  優先は TH014 > TH007 > TH044 > TH104。
- E16 (3.7 節): グリフ内でメンバーアクセスを伴う未知の
  大文字開始チェーン先頭 (Foo.Bar) は存在しないセレクタ
  基底として TH004。Tokens.ident の未宣言は TH005。
  raw_pt 裸使用はグリフ内 TH058。

実測 (是正前): stab 左辺 Tokens.ZZ (括弧形含む) は宣言済み
Tokens.W と同じ TH014 で、未知トークン TH005 でなかった
(根は _chain_handle が Tokens.<name> を宣言有無によらず
token_candidate とし、_parse_stab が一律 TH014 としたこと)。
宣言済みトークンの後続形 Tokens.W.Width /
.AlignToGrid() / () / [0] は TH005 で、宣言済みを未定義と
誤標識していた。Contour.Extremes[.Top] / Contour.Foo /
Contour(0) は抽出 TH004 で、値文脈の TH014 と食い違って
いた。未知大文字連鎖 Foo.Bar 等は TH004、VerticalPair.Foo
等既知基底の未知メンバーは TH014 で仕様どおりだった。

是正: _parse_stab が左辺を _stab_lhs_base_diag で分類し、
Tokens.<未宣言> を TH005、宣言済みトークンの後続形と
添字なし Contour 形を TH014 とする (括弧形含む)。
宣言済みトークン単独の TH014、Foo.Bar の TH004、文脈禁止
TH022/TH032、配置 TH047 (Contour 形) 等の優先は不変。
TH005 は名前解決フェーズのため compute 配置 TH046・
AllowCorruptor 欠如 TH047 より先立つ (zz の TH010・
Tokens.ZZ.Width の従来 TH005 と同じ)。新規診断コードなし。
正常入力の生成バイトは不変。旧期待追随は compiler110
テストの該当4件 (Tokens.ZZ、Tokens.W.Width、
Tokens.W.AlignToGrid()、Contour.Extremes.Top) のみ。

plain350/358 実測: plain350 (5.5.3 節冒頭、関数識別子の
値使用 TH104) と plain358 (5.5.3 節 3 項、値・参照記述
TH058) は文面が重なる。実測では値文脈 (別名束縛・代入・
引数・返却・比較・算術・メンバー/添字形・定数文脈・
tape 長・compose オフセット・ConstrainTo 引数等) は一律
TH058 で受理はなく、stab 例外左辺のみ 5.6.2 節 6 項の
特定規則で TH014、tape 識別子の値使用は 3.3 節どおり
TH104 と対象で分かれる。したがって重なりは拒否方向の
振分け境界にとどまり、TH104/TH058 のどちらへ寄せるかの
裁定自体は残FAIL (本是正では変更しない)。raw_pt 裸形の
stab 左辺 TH058 (E16) と関数名左辺 TH014 (5.6.2 節 6 項)
の境界も裁定事項として残FAILに明記する。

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
TOK = 'tokens { val W = 800.funits; const C = 5; } '
PRE = ('var xi: int = 1; '
       'val vp = VerticalPair.Leftmost; '
       'val e: EdgeRef = VerticalPair.Leftmost.Outer; '
       'val t: TokenRef = Tokens.W; tape<int, 4> arr; ')


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def expect(name, src, codes):
    r = fullpath.compile_source(src)
    ok = r.codes == codes and bool(r.font_bytes) == (not codes)
    check(name, ok, f"({r.codes} want={codes})")
    return r


def stab(lhs, flags='AllowCorruptor, RawPoints', rhs='2.px',
         pre=PRE, tok=TOK):
    return (FN + tok + f'unsafe({flags}) glyph("A") {{ {ALIGN} {pre}'
            'stab { interval = 1.frames; displacement { '
            f'default = 0.px; exceptions = {{ {lhs} => {rhs} }}; '
            '} } }')


def main() -> int:
    # --- 未知 Tokens メンバー: TH005 (是正前は単独形 TH014) ---
    for lhs in ('Tokens.ZZ', '(Tokens.ZZ)', '((Tokens.ZZ))',
                '(Tokens).ZZ', 'Tokens . ZZ', 'Tokens.ZZ.Width',
                'Tokens.ZZ.Outer', 'Tokens.ZZ.AlignToGrid()',
                'Tokens.ZZ[0]', 'Tokens.ZZ()',
                'Tokens.AlignToGrid()', 'Tokens.Foo()',
                'Tokens.val_W'):
        expect(f'未知トークン {lhs} => TH005', stab(lhs),
               ['TH005'])
    # tokens ブロック自体がない場合も未宣言
    expect('未知トークン Tokens.W (宣言なし) => TH005',
           stab('Tokens.W', tok='', pre='var xi: int = 1; '),
           ['TH005'])
    # 宣言すれば単独形は TokenRef として TH014 に戻る
    expect('宣言済み Tokens.ZZ => TH014',
           stab('Tokens.ZZ',
                tok='tokens { val W = 800.funits; '
                    'val ZZ = 1.funits; } '),
           ['TH014'])

    # --- 宣言済みトークン単独・後続形: TH014
    #     (後続形は是正前 TH005 の誤標識) ---
    for lhs in ('Tokens.W', 'Tokens.C', '(Tokens.W)',
                'Tokens.W.Width', 'Tokens.W.Foo',
                'Tokens.W.Outer', 'Tokens.W.AlignToGrid()',
                'Tokens.W.Foo()', 'Tokens.W()', 'Tokens.W[0]',
                'Tokens.C.Width', '(Tokens.W).Width',
                'Tokens.W.Width.ConstrainTo(Tokens.W)'):
        expect(f'宣言済みトークン {lhs} => TH014', stab(lhs),
               ['TH014'])

    # --- 添字なし Contour 形: TH014 (是正前 TH004) ---
    for lhs in ('Contour.Extremes', 'Contour.Extremes.Top',
                'Contour.Foo', 'Contour(0)',
                '(Contour.Extremes.Top)',
                '(Contour).Extremes.Top', '((Contour(0)))',
                'Contour(0).Extremes.Top'):
        expect(f'添字なしContour {lhs} => TH014', stab(lhs),
               ['TH014'])

    # --- 未知大文字連鎖・既知基底の近傍不変 ---
    for lhs, code in (
            ('Foo', 'TH010'), ('Foo.Bar', 'TH004'),
            ('Foo.Bar.Baz', 'TH004'), ('Foo.Outer', 'TH004'),
            ('Foo.AlignToGrid()', 'TH004'),
            ('Foo.Bar.AlignToGrid()', 'TH004'),
            ('(Foo.Bar)', 'TH004'), ('FOO.BAR', 'TH004'),
            ('foo.Bar', 'TH010'), ('Foo[0]', 'TH010'),
            ('Foo()', 'TH057'), ('zz', 'TH010'),
            ('zz.Outer', 'TH010'),
            ('VerticalPair.Foo', 'TH014'),
            ('HorizontalBar.Foo', 'TH014'),
            ('VerticalPair.Leftmost.Foo', 'TH014'),
            ('Baseline.Foo', 'TH014'),
            ('CapHeight.Foo', 'TH014'),
            ('Contour[0].Foo', 'TH014'),
            ('Contour[0].Extremes.ZZ', 'TH014'),
            ('Tokens', 'TH010'), ('Tokens[0]', 'TH010'),
            ('Tokens()', 'TH010'), ('(Tokens).W', 'TH010'),
            ('Contour', 'TH014'), ('Contour[0]', 'TH014'),
            ('Contour[0].Extremes', 'TH014'),
            ('Contour[9].Extremes.Top', 'TH108')):
        expect(f'不変 {lhs} => {code}', stab(lhs), [code])

    # --- 優先・文脈 ---
    stab_zz = ('stab { interval = 1.frames; displacement { '
               'default = 0.px; '
               'exceptions = { Tokens.ZZ => 2.px }; } }')
    stab_ct = ('stab { interval = 1.frames; displacement { '
               'default = 0.px; '
               'exceptions = { Contour.Extremes.Top => 2.px }; '
               '} }')
    for name, src, code in (
            ('ZZ 右辺型不一致 TH005',
             stab('Tokens.ZZ', rhs='1'), 'TH005'),
            ('ZZ 右辺動的 TH005',
             stab('Tokens.ZZ', rhs='xi'), 'TH005'),
            ('W 右辺型不一致 TH014>TH104',
             stab('Tokens.W', rhs='1'), 'TH014'),
            ('ZZ AllowCorruptor欠如 TH005 (名前解決優先)',
             stab('Tokens.ZZ', flags='RawPoints'), 'TH005'),
            ('Contour形 AllowCorruptor欠如 TH047',
             stab('Contour.Extremes.Top', flags='RawPoints'),
             'TH047'),
            ('ZZ prep TH022',
             TOK + 'prep { ' + stab_zz + ' } glyph("A") { '
             + ALIGN + ' }', 'TH022'),
            ('ZZ fn TH022',
             TOK + 'fpgm { fn f() { ' + stab_zz
             + ' } } glyph("A") { ' + ALIGN + ' }', 'TH022'),
            ('ZZ 複合 TH032',
             TOK + 'glyph("B") { ' + ALIGN
             + ' } unsafe(AllowCorruptor) glyph("A") { '
             'compose("B" @(0, 0)); ' + stab_zz + ' }', 'TH032'),
            ('ZZ compute TH005 (zz TH010 と同順)',
             TOK + 'unsafe(AllowCorruptor) glyph("A") { '
             + ALIGN + ' compute { ' + stab_zz + ' } }', 'TH005'),
            ('Contour形 prep TH022',
             TOK + 'prep { ' + stab_ct + ' } glyph("A") { '
             + ALIGN + ' }', 'TH022'),
            ('Contour形 compute TH046',
             TOK + 'unsafe(AllowCorruptor) glyph("A") { '
             + ALIGN + ' compute { ' + stab_ct + ' } }', 'TH046')):
        expect(f'優先 {name}; {code}', src, [code])

    # --- plain350/358 実測: 値文脈は一律 TH058 (受理なし)、
    #     stab 左辺のみ TH014、tape は TH104 ---
    for name, src, code in (
            ('val f = my_fn',
             FN + f'glyph("A") {{ {ALIGN} val f = my_fn; }}',
             'TH058'),
            ('my_fn; 文',
             FN + f'glyph("A") {{ {ALIGN} my_fn; }}', 'TH058'),
            ('var x: int = my_fn',
             FN + f'glyph("A") {{ {ALIGN} var x: int = my_fn; }}',
             'TH058'),
            ('xi = my_fn',
             FN + f'glyph("A") {{ {ALIGN} var xi: int = 1; '
             'xi = my_fn; }', 'TH058'),
            ('fvi(my_fn) 引数',
             FN + f'glyph("A") {{ {ALIGN} fvi(my_fn); }}',
             'TH058'),
            ('my_fn == my_fn',
             FN + f'glyph("A") {{ {ALIGN} '
             'val b = my_fn == my_fn; }', 'TH058'),
            ('my_fn + 1',
             FN + f'glyph("A") {{ {ALIGN} val b = my_fn + 1; }}',
             'TH058'),
            ('(my_fn) 括弧',
             FN + f'glyph("A") {{ {ALIGN} val f = (my_fn); }}',
             'TH058'),
            ('my_fn.length',
             FN + f'glyph("A") {{ {ALIGN} '
             'val f = my_fn.length; }', 'TH058'),
            ('my_fn.foo',
             FN + f'glyph("A") {{ {ALIGN} val f = my_fn.foo; }}',
             'TH058'),
            ('my_fn[0]',
             FN + f'glyph("A") {{ {ALIGN} val f = my_fn[0]; }}',
             'TH058'),
            ('prep val f = my_fn',
             FN + f'prep {{ val f = my_fn; }} glyph("A") '
             f'{{ {ALIGN} }}', 'TH058'),
            ('fn return my_fn',
             'fpgm { fn my_fn() -> int { return 3; } '
             'fn g() -> int { return my_fn; } } '
             f'glyph("A") {{ {ALIGN} }}', 'TH058'),
            ('tokens const C = my_fn',
             FN + 'tokens { const C = my_fn; } '
             f'glyph("A") {{ {ALIGN} }}', 'TH058'),
            ('tape 長 my_fn',
             FN + f'glyph("A") {{ {ALIGN} tape<int, my_fn> a; }}',
             'TH058'),
            ('compose オフセット my_fn',
             FN + f'glyph("B") {{ {ALIGN} }} glyph("A") '
             '{ compose("B" @(my_fn, 0)); }', 'TH058'),
            ('ConstrainTo(my_fn)',
             FN + 'glyph("A") { '
             'VerticalPair.Leftmost.Width.ConstrainTo(my_fn); '
             'HorizontalBar.Middle.AlignToGrid(); }', 'TH058'),
            ('stab 右辺 my_fn', stab('e', rhs='my_fn'), 'TH058'),
            ('stab 左辺 my_fn', stab('my_fn'), 'TH014'),
            ('stab 左辺 fv (void関数)', stab('fv'), 'TH014'),
            ('stab 左辺 (my_fn)', stab('(my_fn)'), 'TH014'),
            ('stab 左辺 my_fn.Foo', stab('my_fn.Foo'), 'TH014'),
            ('stab 左辺 raw_pt 裸形 (残FAIL境界)',
             stab('raw_pt'), 'TH058'),
            ('tape 値使用 val q = arr',
             f'glyph("A") {{ {ALIGN} tape<int, 4> arr; '
             'val q = arr; }', 'TH104')):
        expect(f'plain350/358 {name}; {code}', src, [code])
    expect('正常呼出 var xi = my_fn()',
           FN + f'glyph("A") {{ {ALIGN} var xi: int = my_fn(); }}',
           [])

    # --- 正常近傍の受理 ---
    for lhs in ('VerticalPair.Leftmost.Outer', 'vp.Outer', 'e',
                'Baseline', 'CapHeight',
                'Contour[0].Extremes.Top', 'raw_pt(0)', '(e)'):
        expect(f'正常 {lhs} => 受理', stab(lhs), [])

    # --- 正常入力バイト不変 (compiler110 実測ハッシュ) ---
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
