#!/usr/bin/env python3
"""compiler101 系統B: compiler99 残FAIL 3件の是正。

候補課題 (compiler100 残FAIL): (1) tape 長式内の局所型
未確定による TH044 化、(2) tape／関数識別子の値使用の
定数文脈での化け、(3) 幾何メソッド呼出の void 同士
比較の振分け。いずれも実測で現存を確認し、仕様
3.4 節 (比較の型不整合 TH023、単位型対非ゼロ多相
スカラー TH038、表にない二項演算 TH104、単項 TH024)
と 3.4.3 節 (式内部エラーが定数性違反 TH044/TH041 に
優先し、型が宣言から確定する範囲には注釈なし
var/val の推論型も含む) に照らして是正した。新規
診断コードなし。正常入力の生成バイトは不変。

実測 (是正前) と根:
(1) tape 長検証は scope 段階で走るが、局所型環境
(_scoped_types) は geometry-type 段階の直前で初めて
構築されていたため、compute/glyph 局所の幾何
エイリアス・スカラー変数の型が未確定で、
tape<int, p == p> (StemPair 同型比較、正 TH023)、
px 変数 == 1 (正 TH038)、bool 変数同士の加算
(正 TH104)、!p (正 TH024) 等が全て TH044 だった。
prep ルート変数 (大域型表) と tape 要素型は確定
していたため prep 側は正しかった。是正は無言の
型環境事前構築 (_prebuild_scoped_types、K05-4 で
geometry-type 前に導入済み) を design 段階の後・
scope 段階の前にも行うことのみ。design 文脈を
先に済ませるため、局所型が tokens/metrics/kerning/
compose へ漏れることはない (そこでは局所名は
不可視で TH010 のまま)。
(2) 定数評価 (_const_eval) の primary が、裸の
tape 識別子・関数識別子を未知型の動的参照として
返していたため、tokens { const C = arr == arr; } が
TH044 (compose では TH041)、g == g が design 事前
走査で TH010 になっていた (非定数文脈では
TH104/TH058)。是正は裸の関数識別子を TH058
(5.5.3)、[expr]/.length を伴わない可視 tape
識別子を TH104 (3.3) の式内部エラーとして送出し、
design 事前走査では関数名を未定義扱いせず、
tape 長検証・定数文脈検証の伝播表へ TH058
(tape 長は幾何文脈禁止 TH022 も) を加えること。
局所 tape を design 文脈で名指す形は不可視のまま
TH010、arr.length と tape 要素アクセスは不変。
(3) 型推論 (_infer) の全体式幾何チェーン判定の
メソッド引数パターン (.*) が貪欲で、
AlignToGrid() == AlignToGrid() 全体を単一の void
呼出とみなしていたため、宣言型不一致として
TH104 になっていた (右辺がリテラル等で終わる形や
括弧形は正しく TH023)。是正は最上位演算子がある
式へ全体式判定を適用しないこと。あわせて
raw_pt(0).AlignToGrid() と
Contour[i].Extremes.<dir>.AlignToGrid() の
レシーバ形も void 部分式として型付けし、同士の
比較が TH023 になるようにした (従来 TH104/
TH056/TH004)。定数文脈では従来どおり文脈禁止
TH022 が先行し、tape 長でも TH044 でなく TH022。

残FAIL境界 (本是正の対象外、現状固定): tape 長式内の
未宣言名・前方参照・終了した兄弟ブロックの同名
参照は TH044 のまま (既存 test_fail7_e16 の
tape-len-cap 期待も TH044)。raw_pt(0).Width 等の
メンバー形の素通り、3.1 節・TH023 登録説明の文面
整合も維持する。GA・凍結・完了宣言ではない。
serif 系 TH067 の緩和なし。失敗は FAIL 明示・非0終了。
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
G = ('fpgm { fn g() { } fn h() { } '
     'fn gi() -> int { return 1; } } ')
VM = 'VerticalPair.Leftmost.AlignToGrid()'
HM = 'HorizontalBar.Middle.AlignToGrid()'


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def expect(name, src, codes):
    r = fullpath.compile_source(src)
    ok = r.codes == codes and bool(r.font_bytes) == (not codes)
    check(name, ok, f"({r.codes} want={codes})")
    return r


def tapelen(decls, expr):
    return (f'glyph("A") {{ compute {{ {decls} '
            f'tape<int, {expr}> a; }} {ALIGN} }}')


def tokens(expr, prefix=''):
    return (prefix + G + f'tokens {{ const C = {expr}; }} '
            f'glyph("A") {{ {ALIGN} }}')


def main() -> int:
    # --- (1) tape 長式内の局所型確定による式内部エラー ---
    for name, decls, expr, code in (
            ('p==p StemPair同型', 'val p = VerticalPair.Leftmost;',
             'p == p', 'TH023'),
            ('p==e 異種ハンドル',
             'val p = VerticalPair.Leftmost; '
             'val e = HorizontalBar.Middle.Top;', 'p == e', 'TH023'),
            ('p==1', 'val p = VerticalPair.Leftmost;',
             'p == 1', 'TH023'),
            ('!p', 'val p = VerticalPair.Leftmost;', '!p', 'TH024'),
            ('p+p', 'val p = VerticalPair.Leftmost;',
             'p + p', 'TH104'),
            ('cast<int>(p)', 'val p = VerticalPair.Leftmost;',
             'cast<int>(p)', 'TH104'),
            ('Selector注釈 s==s',
             'val s: Selector = VerticalPair.Leftmost;',
             's == s', 'TH023'),
            ('EdgeRef e==e', 'val e = HorizontalBar.Middle.Top;',
             'e == e', 'TH023'),
            ('エイリアス連鎖 q==q',
             'val p = VerticalPair.Leftmost; val q = p;',
             'q == q', 'TH023'),
            ('x px ==1', 'var x: px = 1.px;', 'x == 1', 'TH038'),
            ('1==x px', 'var x: px = 1.px;', '1 == x', 'TH038'),
            ('注釈なし x px ==1', 'var x = 1.px;',
             'x == 1', 'TH038'),
            ('推論連鎖 y==1', 'var x: px = 1.px; var y = x;',
             'y == 1', 'TH038'),
            ('x px +1', 'var x: px = 1.px;', 'x + 1', 'TH104'),
            ('x px + y funits',
             'var x: px = 1.px; var y: funits = 1.funits;',
             'x + y', 'TH104'),
            ('cast<frames>(x px)', 'var x: px = 1.px;',
             'cast<frames>(x)', 'TH104'),
            ('b+c bool加算', 'var b: bool = true; '
             'var c: bool = false;', 'b + c', 'TH104'),
            ('b<c bool順序', 'var b: bool = true; '
             'var c: bool = false;', 'b < c', 'TH023'),
            ('注釈なし bool加算', 'var b = true; var c = false;',
             'b + c', 'TH104'),
            ('!x int', 'var x: int = ppem;', '!x', 'TH024'),
            ('~b bool', 'var b: bool = true;', '~b', 'TH024'),
            ('-b bool', 'var b: bool = true;', '-b', 'TH024')):
        expect(f'tape長 {name}; {code}',
               G + tapelen(decls, expr), [code])
    expect('tape長 glyph直下 p==p; TH023',
           f'glyph("A") {{ val p = VerticalPair.Leftmost; '
           f'tape<int, p == p> a; {ALIGN} }}', ['TH023'])
    expect('tape長 TokenRef注釈 t==t; TH023',
           'tokens { val W = 10.funits; } glyph("A") '
           '{ compute { val t: TokenRef = Tokens.W; '
           f'tape<int, t == t> a; }} {ALIGN} }}', ['TH023'])
    # 型が合う動的式・ゼロ多相は従来どおり TH044 (定数性)
    for name, decls, expr in (
            ('x int動的', 'var x: int = ppem;', 'x'),
            ('x int +1', 'var x: int = ppem;', 'x + 1'),
            ('x px ==0 ゼロ多相', 'var x: px = 1.px;', 'x == 0'),
            ('b==c bool等価', 'var b: bool = true; '
             'var c: bool = false;', 'b == c')):
        expect(f'tape長 {name}; TH044 (不変)',
               G + tapelen(decls, expr), ['TH044'])
    expect('tape長 arr.length; 受理 (不変)',
           tapelen('tape<int, 4> arr;', 'arr.length'), [])
    # 局所型が design 文脈へ漏れないこと
    expect('tokens 局所px ==1 不可視; TH010 (不変)',
           f'glyph("A") {{ compute {{ var x: px = 1.px; }} '
           f'{ALIGN} }} tokens {{ const C = x == 1; }}', ['TH010'])
    expect('compose 局所px ==1 不可視; TH010 (不変)',
           f'glyph("A") {{ var x: px = 1.px; '
           f'compose("B" @(x == 1, 0)); {ALIGN} }} '
           f'glyph("B") {{ {ALIGN} }}', ['TH010'])

    # --- (2) tape／関数識別子の値使用 (定数文脈) ---
    for expr in ('arr == arr', 'arr != arr', 'arr + 1', 'arr',
                 '!arr', 'cast<int>(arr)', 'arr == 1', '1 == arr',
                 'arr.length == arr', 'arr[0] == arr'):
        expect(f'tokens {expr}; TH104',
               tokens(expr, 'prep { tape<int, 4> arr; } '),
               ['TH104'])
    for expr in ('g == g', 'g != h', 'g + 1', 'g', '!g',
                 'cast<int>(g)', 'g == 1', 'gi == gi', 'gi',
                 'g() == g'):
        expect(f'tokens {expr}; TH058', tokens(expr), ['TH058'])
    for name, src, code in (
            ('metrics arr==arr',
             'prep { tape<int,4> arr; } metrics("A") '
             '{ advance = arr == arr; } '
             f'glyph("A") {{ {ALIGN} }}', 'TH104'),
            ('metrics g==g',
             G + 'metrics("A") { advance = g == g; } '
             f'glyph("A") {{ {ALIGN} }}', 'TH058'),
            ('compose arr==arr (TH041でない)',
             'prep { tape<int,4> arr; } glyph("A") '
             f'{{ compose("B" @(arr == arr, 0)); {ALIGN} }} '
             f'glyph("B") {{ {ALIGN} }}', 'TH104'),
            ('compose g==g (TH041でない)',
             G + f'glyph("A") {{ compose("B" @(g == g, 0)); '
             f'{ALIGN} }} glyph("B") {{ {ALIGN} }}', 'TH058'),
            ('raw_pt(arr==arr)',
             f'glyph("A") {{ compute {{ tape<int,4> arr; '
             f'val q = raw_pt(arr == arr); }} {ALIGN} }}', 'TH104'),
            ('raw_pt(g==g)',
             G + f'glyph("A") {{ compute '
             f'{{ val q = raw_pt(g == g); }} {ALIGN} }}', 'TH058'),
            ('when arr==arr',
             f'glyph("A") {{ tape<int,4> arr; {ALIGN} '
             f'when (ppem) {{ in 8..60 => '
             f'VerticalPair.Leftmost.Inner.ShiftX(arr == arr); '
             f'}} }}', 'TH104'),
            ('when g==g',
             G + f'glyph("A") {{ {ALIGN} when (ppem) '
             f'{{ in 8..60 => '
             f'VerticalPair.Leftmost.Inner.ShiftX(g == g); '
             f'}} }}', 'TH058'),
            ('Contour[arr==arr]',
             f'glyph("A") {{ compute {{ tape<int,4> arr; '
             f'val q = Contour[arr == arr].Extremes.Top; }} '
             f'{ALIGN} }}', 'TH104'),
            ('Contour[g==g]',
             G + f'glyph("A") {{ compute '
             f'{{ val q = Contour[g == g].Extremes.Top; }} '
             f'{ALIGN} }}', 'TH058'),
            ('tape長 arr==arr 局所',
             tapelen('tape<int, 4> arr;', 'arr == arr'), 'TH104'),
            ('tape長 g==g', G + tapelen('', 'g == g'), 'TH058'),
            ('tape長 arr==arr トップレベル',
             'tape<int, 4> arr; tape<int, arr == arr> b; '
             f'glyph("A") {{ {ALIGN} }}', 'TH104'),
            ('stab interval arr==arr',
             f'unsafe(AllowCorruptor) glyph("A") '
             f'{{ tape<int,4> arr; {ALIGN} stab '
             f'{{ interval = arr == arr; displacement '
             f'{{ default = 0.5.px; }} }} }}', 'TH104'),
            ('stab interval g==g',
             G + f'unsafe(AllowCorruptor) glyph("A") '
             f'{{ {ALIGN} stab {{ interval = g == g; '
             f'displacement {{ default = 0.5.px; }} }} }}',
             'TH058')):
        expect(f'{name}; {code}', src, [code])
    # 近傍不変: 不可視・未宣言・正規の tape 参照
    expect('tokens 局所tape不可視 arr==arr; TH010 (不変)',
           f'glyph("A") {{ compute {{ tape<int,4> arr; }} '
           f'{ALIGN} }} tokens {{ const C = arr == arr; }}',
           ['TH010'])
    expect('tokens 未宣言 zz==zz; TH010 (不変)',
           tokens('zz == zz'), ['TH010'])
    expect('tokens arr.length; 受理 (不変)',
           tokens('arr.length', 'prep { tape<int, 4> arr; } '), [])
    expect('tokens arr[0]==1 px要素; TH038 (不変)',
           tokens('arr[0] == 1', 'prep { tape<px, 4> arr; } '),
           ['TH038'])
    expect('非定数 var b=arr==arr; TH104 (不変)',
           f'glyph("A") {{ compute {{ tape<int,4> arr; '
           f'var b: bool = arr == arr; }} {ALIGN} }}', ['TH104'])
    expect('非定数 var b=g==g; TH058 (不変)',
           G + f'glyph("A") {{ compute '
           f'{{ var b: bool = g == g; }} {ALIGN} }}', ['TH058'])

    # --- (3) 幾何メソッド呼出の void 同士比較 ---
    for name, src, code in (
            ('var b = VM==HM',
             f'glyph("A") {{ compute '
             f'{{ var b: bool = {VM} == {HM}; }} {ALIGN} }}',
             'TH023'),
            ('var b = VM!=HM',
             f'glyph("A") {{ compute '
             f'{{ var b: bool = {VM} != {HM}; }} {ALIGN} }}',
             'TH023'),
            ('代入 b = VM==HM',
             f'glyph("A") {{ compute {{ var b: bool = true; '
             f'b = {VM} == {HM}; }} {ALIGN} }}', 'TH023'),
            ('if (VM==HM)',
             f'glyph("A") {{ compute '
             f'{{ if ({VM} == {HM}) {{ }} }} {ALIGN} }}', 'TH023'),
            ('ShiftX void == HM',
             f'glyph("A") {{ compute {{ var b: bool = '
             f'VerticalPair.Leftmost.Inner.ShiftX(1.px) '
             f'== {HM}; }} {ALIGN} }}', 'TH023'),
            ('Touch void == HM',
             f'glyph("A") {{ compute {{ var b: bool = '
             f'VerticalPair.Leftmost.Outer.Touch() == {HM}; }} '
             f'{ALIGN} }}', 'TH023'),
            ('エイリアス p.Align == HM',
             f'glyph("A") {{ compute '
             f'{{ val p = VerticalPair.Leftmost; '
             f'var b: bool = p.AlignToGrid() == {HM}; }} '
             f'{ALIGN} }}', 'TH023'),
            ('raw_pt method同士',
             f'glyph("A") {{ compute {{ var b: bool = '
             f'raw_pt(0).AlignToGrid() == '
             f'raw_pt(1).AlignToGrid(); }} {ALIGN} }}', 'TH023'),
            ('Contour extremes method同士',
             f'glyph("A") {{ compute {{ var b: bool = '
             f'Contour[0].Extremes.Top.AlignToGrid() == '
             f'Contour[0].Extremes.Bottom.AlignToGrid(); }} '
             f'{ALIGN} }}', 'TH023'),
            ('Contour extremes同士',
             f'glyph("A") {{ compute {{ var b: bool = '
             f'Contour[0].Extremes.Top == '
             f'Contour[0].Extremes.Bottom; }} {ALIGN} }}', 'TH023'),
            ('VM == g() 混在',
             G + f'glyph("A") {{ compute '
             f'{{ var b: bool = {VM} == g(); }} {ALIGN} }}',
             'TH023'),
            ('g() == VM 混在',
             G + f'glyph("A") {{ compute '
             f'{{ var b: bool = g() == {VM}; }} {ALIGN} }}',
             'TH023'),
            ('var x = VM+HM 算術',
             f'glyph("A") {{ compute '
             f'{{ var x: int = {VM} + {HM}; }} {ALIGN} }}',
             'TH104'),
            ('var b = VM&&HM',
             f'glyph("A") {{ compute '
             f'{{ var b: bool = {VM} && {HM}; }} {ALIGN} }}',
             'TH104'),
            ('var x: int = VM 単独',
             f'glyph("A") {{ compute '
             f'{{ var x: int = {VM}; }} {ALIGN} }}', 'TH104'),
            ('if (VM) 条件単独',
             f'glyph("A") {{ compute '
             f'{{ if ({VM}) {{ }} }} {ALIGN} }}', 'TH107'),
            ('tokens VM==HM 文脈禁止',
             f'tokens {{ const C = {VM} == {HM}; }} '
             f'glyph("A") {{ {ALIGN} }}', 'TH022'),
            ('tape長 VM==HM 文脈禁止',
             tapelen('', f'{VM} == {HM}'), 'TH022'),
            ('raw_pt(VM==HM) 文脈禁止',
             f'glyph("A") {{ compute '
             f'{{ val q = raw_pt({VM} == {HM}); }} {ALIGN} }}',
             'TH022')):
        expect(f'幾何void {name}; {code}', src, [code])

    # --- 残FAIL境界 (対象外、現状固定) ---
    expect('compiler103是正 tape長 未宣言 zz==zz; TH010',
           tapelen('', 'zz == zz'), ['TH010'])
    expect('compiler103是正 tape長 前方参照 x px; TH010',
           tapelen('', 'x == 1').replace(
               'tape<int, x == 1> a;',
               'tape<int, x == 1> a; var x: px = 1.px;'),
           ['TH010'])
    expect('compiler103是正 tape長 兄弟ブロック x px; TH010',
           f'glyph("A") {{ compute '
           f'{{ if (ppem > 8) {{ var x: px = 1.px; }} '
           f'tape<int, x == 1> a; }} {ALIGN} }}', ['TH010'])

    # --- 正常入力バイト不変 (是正前実測ハッシュ) ---
    for name, src, want in (
            ('Alignのみ', f'glyph("A") {{ {ALIGN} }}',
             '9d2643200f39f2b7'),
            ('tokens const bool比較',
             'tokens { const C = 1 < 2; const D = 3 == 3; } '
             f'glyph("A") {{ {ALIGN} }}', '9d2643200f39f2b7'),
            ('tape長 定数式',
             'prep { tape<int, 2 + 3> a; } '
             f'glyph("A") {{ {ALIGN} }}', '71e60287da6cdd08'),
            ('tape局所使用',
             f'glyph("A") {{ compute {{ var x: px = 1.px; '
             f'tape<int, 4> a; a[0] = cast<int>(x); '
             f'var b: bool = x == 0; }} {ALIGN} }}',
             '3cdd1932e01a9958'),
            ('幾何エイリアス',
             f'glyph("A") {{ val p = VerticalPair.Leftmost; '
             f'p.AlignToGrid(); '
             f'HorizontalBar.Middle.AlignToGrid(); }}',
             '9d2643200f39f2b7'),
            ('prep void呼出文',
             'fpgm { fn g() { } } prep { g(); '
             'var b: bool = 1 < 2; } '
             f'glyph("A") {{ {ALIGN} }}', 'cfef2350f78106c5'),
            ('arr.length tokens',
             'prep { tape<int, 4> arr; } '
             'tokens { const C = arr.length; } '
             f'glyph("A") {{ {ALIGN} }}', 'abde7ab18c30c00a')):
        r = expect(f'バイト不変 {name}', src, [])
        got = hashlib.sha256(r.font_bytes or b'').hexdigest()[:16]
        check(f'バイト不変 {name} hash', got == want,
              f'({got} want={want})')

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f'{passed}/{len(RESULTS)} PASS')
    return 0 if passed == len(RESULTS) else 1


if __name__ == '__main__':
    sys.exit(main())
