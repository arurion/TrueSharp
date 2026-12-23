#!/usr/bin/env python3
"""compiler99 系統B: 定数要求文脈で void 同士の比較が
TH044 に化ける実装不整合の是正。

背景 (compiler98 K08 裁定): void 式をオペランドとする
比較演算は 3.4 節の除外句 (「表にない二項演算は、比較
演算を除きすべて TH104。比較演算の型不整合は TH023」)
により TH023 が正であり、7.1 節診断対応表も同じ振分け
である。3.4.3 節は式内部の演算子型不整合 (比較
TH023/TH038、表にない二項演算 TH104、単項 TH024) が
定数性違反 (TH044、compose オフセットでは TH041) に
優先すると定める。

実測 (是正前): 型推論経路 (_infer の combine) は
void/幾何ハンドル型オペランドを比較なら TH023・それ
以外 TH104 としていたが、定数評価経路 (_const_eval の
combine_type) は型が異なる比較しか TH023 とせず、同型
比較は bool を返した。そのため定数要求文脈の
`tokens { const C = g() == h(); }` (g, h は void 関数)
が TH023 でなく TH044 になり、metrics/kerning/tokens
val/tape 長/when 変位でも TH044、compose オフセット
では TH041 に化けた。同じ根で、void 同士の算術
(g() + h() 等) と void * int も同型行・int オペランド
行へ落ちて TH044 になり (正: TH104)、幾何ハンドル
同型比較・算術 (raw_pt(p == p)、when 変位の p == p、
raw_pt(p + p)) も TH044 になった (正: TH023/TH104)。

是正は _const_eval の combine_type 冒頭に _infer と
同じ分岐 (void/幾何ハンドル型オペランドは比較 TH023・
それ以外 TH104) を置くことのみ。新規診断コードなし。
void と非 void の比較、単位型対非ゼロ多相スカラーの
TH038 優先、ゼロ多相比較の受理、単項 TH024、&&/&
の TH104、キャスト TH104 は是正前から正しく、不変で
あることを固定する。正常入力の生成バイトは不変。

残FAIL (本是正の対象外、境界として固定): tape 長式内
では局所幾何エイリアス・局所変数の型が tape 検証時点
で未確定のため、p == p や px 変数 == 1 等の式内部
エラーが TH044 に化ける形が残る (段階順序の問題で、
combine_type の根とは別)。tape 識別子・関数識別子の
値使用も定数文脈では TH044/TH010 に化ける (非定数
文脈では TH104/TH058)。3.1 節・TH023 登録説明の文面
整合は仕様側の残FAILとして維持する。失敗は FAIL
明示・非0終了。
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


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def expect(name, src, codes):
    r = fullpath.compile_source(src)
    ok = r.codes == codes and bool(r.font_bytes) == (not codes)
    check(name, ok, f"({r.codes})")
    return r


def tokens(expr):
    return G + f'tokens {{ const C = {expr}; }}'


def main() -> int:
    # --- 本対象: 定数要求文脈の void 同士比較は TH023
    #     (是正前は TH044、compose では TH041) ---
    for op in ('==', '!=', '<', '<=', '>', '>='):
        expect(f'tokens const g() {op} h(); TH023',
               tokens(f'g() {op} h()'), ['TH023'])
    expect('metrics advance g()==h(); TH023',
           G + f'metrics("A") {{ advance = g() == h(); }} '
           f'glyph("A") {{ {ALIGN} }}', ['TH023'])
    expect('kerning g()==h(); TH023',
           G + f'kerning {{ pair("A","A") => g() == h(); }} '
           f'glyph("A") {{ {ALIGN} }}', ['TH023'])
    expect('tokens val g()==h(); TH023',
           G + 'tokens { val W = g() == h(); }', ['TH023'])
    expect('tape長 g()==h(); TH023',
           G + 'prep { tape<int, g() == h()> a; }', ['TH023'])
    expect('compose @(g()==h(),0); TH023 (TH041でない)',
           G + f'glyph("A") {{ compose("B" @(g() == h(), 0)); '
           f'{ALIGN} }} glyph("B") {{ {ALIGN} }}', ['TH023'])
    expect('when変位 g()==h(); TH023',
           G + f'glyph("A") {{ {ALIGN} when (ppem) '
           f'{{ in 8..60 => '
           f'VerticalPair.Leftmost.ShiftX(g() == h()); }} }}',
           ['TH023'])
    expect('raw_pt(g()==h()); TH023',
           G + f'glyph("A") {{ compute '
           f'{{ val q = raw_pt(g() == h()); }} {ALIGN} }}',
           ['TH023'])
    expect('Contour[g()==h()]; TH023 (是正前から)',
           G + f'glyph("A") {{ compute '
           f'{{ val q = Contour[g() == h()].Extremes.Top; }} '
           f'{ALIGN} }}', ['TH023'])
    expect('stab interval g()==h(); TH023',
           G + f'unsafe(AllowCorruptor) glyph("A") {{ {ALIGN} '
           f'stab {{ interval = g() == h(); '
           f'displacement {{ default = 0.5.px; }} }} }}',
           ['TH023'])
    expect('stab displacement g()==h(); TH023',
           G + f'unsafe(AllowCorruptor) glyph("A") {{ {ALIGN} '
           f'stab {{ interval = 10.frames; '
           f'displacement {{ default = g() == h(); }} }} }}',
           ['TH023'])
    # 入れ子でも式内部エラーが定数性に優先する
    expect('tokens (g()==h())==true; TH023',
           tokens('(g() == h()) == true'), ['TH023'])
    expect('tokens !(g()==h()); TH023',
           tokens('!(g() == h())'), ['TH023'])
    expect('tokens cast<bool>(g()==h()); TH023',
           tokens('cast<bool>(g() == h())'), ['TH023'])
    expect('tokens 1+(g()==h()); TH023 (内側が先)',
           tokens('1 + (g() == h())'), ['TH023'])

    # --- 同じ根: void の非比較演算は TH104
    #     (是正前は同型・int オペランド行へ落ちて TH044) ---
    for expr in ('g() + h()', 'g() - h()', 'g() * h()',
                 'g() / h()', 'g() % h()', 'g() * 1',
                 '1 * g()', '(g() + h()) == 1'):
        expect(f'tokens const {expr}; TH104',
               tokens(expr), ['TH104'])
    expect('metrics advance g()+h(); TH104',
           G + f'metrics("A") {{ advance = g() + h(); }} '
           f'glyph("A") {{ {ALIGN} }}', ['TH104'])
    expect('tape長 g()+h(); TH104',
           G + 'prep { tape<int, g() + h()> a; }', ['TH104'])

    # --- 同じ根: 幾何ハンドル同型の比較・算術 ---
    expect('raw_pt(p==p) StemPair同型; TH023',
           f'glyph("A") {{ compute '
           f'{{ val p = VerticalPair.Leftmost; '
           f'val q = raw_pt(p == p); }} {ALIGN} }}', ['TH023'])
    expect('raw_pt(e==e) EdgeRef同型; TH023',
           f'glyph("A") {{ compute '
           f'{{ val e = HorizontalBar.Middle.Top; '
           f'val q = raw_pt(e == e); }} {ALIGN} }}', ['TH023'])
    expect('raw_pt(s==s) Selector同型; TH023',
           f'glyph("A") {{ compute '
           f'{{ val s: Selector = VerticalPair.Leftmost; '
           f'val q = raw_pt(s == s); }} {ALIGN} }}', ['TH023'])
    expect('raw_pt(t==t) TokenRef同型; TH023',
           'tokens { val W = 10.funits; } glyph("A") '
           '{ compute { val t: TokenRef = Tokens.W; '
           f'val q = raw_pt(t == t); }} {ALIGN} }}', ['TH023'])
    expect('raw_pt(p+p); TH104',
           f'glyph("A") {{ compute '
           f'{{ val p = VerticalPair.Leftmost; '
           f'val q = raw_pt(p + p); }} {ALIGN} }}', ['TH104'])
    expect('raw_pt(p*1); TH104',
           f'glyph("A") {{ compute '
           f'{{ val p = VerticalPair.Leftmost; '
           f'val q = raw_pt(p * 1); }} {ALIGN} }}', ['TH104'])
    expect('when変位 p==p; TH023',
           f'glyph("A") {{ val p = VerticalPair.Leftmost; '
           f'{ALIGN} when (ppem) {{ in 8..60 => '
           f'VerticalPair.Leftmost.ShiftX(p == p); }} }}',
           ['TH023'])

    # --- 近傍不変: 是正前から正しかった振分け ---
    for expr, code in (('g() == 1', 'TH023'),
                       ('1 == g()', 'TH023'),
                       ('g() == true', 'TH023'),
                       ('g() == 1.px', 'TH023'),
                       ('g() == 0', 'TH023'),
                       ('g() == gi()', 'TH023'),
                       ('1.px == 5', 'TH038'),
                       ('5 == 1.px', 'TH038'),
                       ('true < false', 'TH023'),
                       ('true == 0', 'TH023'),
                       ('1.funits == 1.px', 'TH023'),
                       ('!g()', 'TH024'), ('~g()', 'TH024'),
                       ('-g()', 'TH024'), ('+g()', 'TH024'),
                       ('g() && h()', 'TH104'),
                       ('g() & h()', 'TH104'),
                       ('cast<int>(g())', 'TH104')):
        expect(f'tokens const {expr}; {code} (不変)',
               tokens(expr), [code])
    expect('tokens const 1.px==0 ゼロ多相; 受理',
           tokens('1.px == 0'), [])
    expect('tokens const gi() 動的のみ; TH044 (不変)',
           tokens('gi()'), ['TH044'])
    expect('prep var b=g()==h(); TH023 (非定数文脈)',
           G + 'prep { var b: bool = g() == h(); }', ['TH023'])
    expect('prep var x=g()+h(); TH104 (非定数文脈)',
           G + 'prep { var x: int = g() + h(); }', ['TH104'])

    # --- 残FAIL境界 (対象外、現状固定) ---
    expect('残FAIL tape長 p==p 局所型未確定; TH044',
           f'glyph("A") {{ compute '
           f'{{ val p = VerticalPair.Leftmost; '
           f'tape<int, p == p> a; }} {ALIGN} }}', ['TH044'])
    expect('残FAIL tokens arr==arr tape値使用; TH044',
           'prep { tape<int, 4> arr; } '
           'tokens { const C = arr == arr; }', ['TH044'])
    expect('残FAIL tokens g==g 関数値使用; TH010',
           G + 'tokens { const C = g == g; }', ['TH010'])

    # --- 正常入力バイト不変 (是正前実測ハッシュ) ---
    for name, src, want in (
            ('Alignのみ', f'glyph("A") {{ {ALIGN} }}',
             '9d2643200f39f2b7'),
            ('tokens const bool比較',
             'tokens { const C = 1 < 2; const D = 3 == 3; } '
             f'glyph("A") {{ {ALIGN} }}', '9d2643200f39f2b7'),
            ('tokens ゼロ多相+metrics',
             'tokens { const C = 1.px == 0; '
             'val W = 120.funits; } '
             'metrics("A") { advance = 1000.funits; } '
             f'glyph("A") {{ {ALIGN} }}', 'f1cac70ebdf399ce'),
            ('prep void呼出文',
             'fpgm { fn g() { } } prep { g(); '
             'var b: bool = 1 < 2; } '
             f'glyph("A") {{ {ALIGN} }}', 'cfef2350f78106c5'),
            ('tape長 定数式',
             'prep { tape<int, 2 + 3> a; } '
             f'glyph("A") {{ {ALIGN} }}', '71e60287da6cdd08')):
        r = expect(f'バイト不変 {name}', src, [])
        got = hashlib.sha256(r.font_bytes or b'').hexdigest()[:16]
        check(f'バイト不変 {name} hash', got == want,
              f'({got})')

    passed = sum(1 for _, ok, _ in RESULTS if ok)
    print(f'{passed}/{len(RESULTS)} PASS')
    return 0 if passed == len(RESULTS) else 1


if __name__ == '__main__':
    sys.exit(main())
