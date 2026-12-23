#!/usr/bin/env python3
"""compiler103 系統B: tape 長式内の名前解決の TH044 化け是正。

テーマ (compiler102 残FAIL): tape 長式内の未宣言名・
前方参照・終了した兄弟ブロックの同名参照の TH044 維持。
実測で現存を確認し、仕様 3.7 節 E16 item 6 (tape 長でも
名前解決を省略しない)・3.4.3 節 (式内部エラーである
未定義識別子は定数性違反 TH044 に優先)・3.7 節
(宣言完了位置以降のみ可視、宣言前・ブロック終了後参照は
TH010) に照らして是正した。新規診断コードなし。
正常入力の生成バイトは不変。serif 系 TH067 の緩和なし。

実測 (是正前): tape<int, zz> は prep/トップレベル/
glyph/compute のいずれでも TH044 で、他の ConstExpr
文脈 (tokens/metrics/kerning/compose/Contour[]/raw_pt)
の未宣言名 TH010 と食い違っていた。前方参照
(tape<int, x> a; var x...)・終了した兄弟ブロックの
同名参照・自己参照・zz.length・zz[0]・保護識別子
Width・裸の Tokens も TH044 だった。あわせて
トップレベル tape は parse 時に長さを検証していたため、
正しい tape<int, Tokens.C> / tape<int, arr.length> が
TH044 で過剰拒否され、重複・保護名のトップレベル tape
(tape<int,4> Width; / 同名2件) が受理されていた。

是正: _scope_walk の tape 宣言で長さ式の名前解決を行い
(可視名は ConstExpr 検査へ、呼出頭は TH057/TH065 へ、
Tokens.<name> は TH005 へ、幾何ヘッドは文脈禁止 TH022
優先のまま、要素型/スコープ診断 TH051/TH022/TH045/
TH054/TH103 と重複名 TH011 の優先は不変)、
トップレベル tape は design 後に順序可視性で再検証する。

残FAIL境界 (本是正の対象外): 幾何ヘッドを含む長さ式
(Baseline + zz / Contour[zz] / raw_pt(zz)) は TH022
優先のまま。大域 tape の前方 .length
(tape<int, arr.length> b; tape<int,4> arr; や glyph から
テキスト後方の prep tape の .length) は大域名が可視の
ため TH044 のまま。tokens 定数がトップレベル tape の
.length に依存しその長さが Tokens.const 依存の形も
TH044 のまま。不適合レシーバのメソッド呼出同士の比較、
plain350/358 の診断振分け境界は従来どおり残FAIL。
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


def compute(body, prefix=''):
    return prefix + f'glyph("A") {{ compute {{ {body} }} {ALIGN} }}'


def glyph(body, prefix=''):
    return prefix + f'glyph("A") {{ {body} {ALIGN} }}'


def main() -> int:
    # --- 未宣言名 (是正前は全て TH044) ---
    for name, src in (
            ('compute zz', compute('tape<int, zz> a;')),
            ('compute Zz (大文字)', compute('tape<int, Zz> a;')),
            ('glyph zz', glyph('tape<int, zz> a;')),
            ('prep zz', f'prep {{ tape<int, zz> a; }} '
                        f'glyph("A") {{ {ALIGN} }}'),
            ('top zz', f'tape<int, zz> a; glyph("A") {{ {ALIGN} }}'),
            ('top Foo', f'tape<int, Foo> t; glyph("A") {{ {ALIGN} }}'),
            ('zz + 1', compute('tape<int, zz + 1> a;')),
            ('zz == zz', compute('tape<int, zz == zz> a;')),
            ('zz == 1', compute('tape<int, zz == 1> a;')),
            ('!zz', compute('tape<int, !zz> a;')),
            ('(zz)', compute('tape<int, (zz)> a;')),
            ('cast<int>(zz)', compute('tape<int, cast<int>(zz)> a;')),
            ('zz.length', compute('tape<int, zz.length> a;')),
            ('zz[0]', compute('tape<int, zz[0]> a;')),
            ('zz.Width', compute('tape<int, zz.Width> a;')),
            ('Foo.Bar', compute('tape<int, Foo.Bar> a;')),
            ('保護 Width', compute('tape<int, Width> a;')),
            ('裸 Tokens', compute('tape<int, Tokens> a;')),
            ('void', compute('tape<int, void> a;')),
            ('1/0 + zz (内部エラー優先)',
             compute('tape<int, 1/0 + zz> a;'))):
        expect(f'未宣言 {name}; TH010', src, ['TH010'])

    # --- 前方参照・自己参照・終了した兄弟ブロック ---
    for name, body in (
            ('前方 var', 'tape<int, x> a; var x: int = 3;'),
            ('前方 px 比較',
             'tape<int, x == 1> a; var x: px = 1.px;'),
            ('兄弟 var',
             'if (ppem > 8) { var x: int = 3; } tape<int, x> a;'),
            ('兄弟 px 比較',
             'if (ppem > 8) { var x: px = 1.px; } '
             'tape<int, x == 1> a;'),
            ('for 終了後',
             'for (var i: int = 0; i < 3; i += 1) { } '
             'tape<int, i> a;'),
            ('自己名', 'tape<int, a> a;'),
            ('前方 tape .length',
             'tape<int, arr.length> b; tape<int, 4> arr;'),
            ('前方 tape 裸', 'tape<int, arr> b; tape<int, 4> arr;')):
        expect(f'不可視 {name}; TH010', compute(body), ['TH010'])
    expect('不可視 兄弟 tape .length; TH010',
           f'glyph("A") {{ compute {{ tape<int, 4> arr; }} '
           f'compute {{ tape<int, arr.length> b; }} {ALIGN} }}',
           ['TH010'])
    expect('不可視 兄弟 tape 裸; TH010',
           f'glyph("A") {{ compute {{ tape<int, 4> arr; }} '
           f'compute {{ tape<int, arr> b; }} {ALIGN} }}', ['TH010'])
    expect('不可視 兄弟 tape 要素; TH010',
           f'glyph("A") {{ compute {{ tape<int, 4> arr; }} '
           f'compute {{ tape<int, arr[0]> b; }} {ALIGN} }}', ['TH010'])
    expect('不可視 prep 前方大域; TH010',
           f'prep {{ tape<int, g> a; var g: int = 3; }} '
           f'glyph("A") {{ {ALIGN} }}', ['TH010'])
    expect('不可視 top 前方大域; TH010',
           f'tape<int, g> a; var g: int = 3; glyph("A") {{ {ALIGN} }}',
           ['TH010'])
    expect('不可視 top 後方 prep tape .length; TH010',
           f'tape<int, arr.length> b; prep {{ tape<int, 4> arr; }} '
           f'glyph("A") {{ {ALIGN} }}', ['TH010'])

    # --- トップレベル tape の過剰拒否・素通り (是正前) ---
    for name, src in (
            ('top Tokens.C (tokens 後)',
             f'tokens {{ const C = 4; }} tape<int, Tokens.C> a; '
             f'glyph("A") {{ {ALIGN} }}'),
            ('top Tokens.C (tokens 前)',
             f'tape<int, Tokens.C> a; tokens {{ const C = 4; }} '
             f'glyph("A") {{ {ALIGN} }}'),
            ('top arr.length',
             f'tape<int, 4> arr; tape<int, arr.length> b; '
             f'glyph("A") {{ {ALIGN} }}'),
            ('top prep tape .length',
             f'prep {{ tape<int, 4> arr; }} tape<int, arr.length> b; '
             f'glyph("A") {{ {ALIGN} }}')):
        expect(f'正常 {name}; 受理', src, [])
    for name, src in (
            ('top 保護名 Width',
             f'tape<int, 4> Width; glyph("A") {{ {ALIGN} }}'),
            ('top 保護名 Tokens',
             f'tape<int, 4> Tokens; glyph("A") {{ {ALIGN} }}'),
            ('top 同名2件',
             f'tape<int, 4> a; tape<int, 5> a; glyph("A") {{ {ALIGN} }}'),
            ('top 同名+zz (後)',
             f'tape<int, 4> a; tape<int, zz> a; '
             f'glyph("A") {{ {ALIGN} }}'),
            ('top 同名+zz (前)',
             f'tape<int, zz> a; tape<int, 4> a; '
             f'glyph("A") {{ {ALIGN} }}')):
        expect(f'重複 {name}; TH011', src, ['TH011'])

    # --- 優先順位の不変 ---
    for name, src, code in (
            ('fn 内 tape zz',
             f'fpgm {{ fn f() {{ tape<int, zz> a; }} }} '
             f'glyph("A") {{ {ALIGN} }}', 'TH045'),
            ('if 内 tape zz',
             compute('if (ppem > 8) { tape<int, zz> a; }'), 'TH045'),
            ('unsafe 内 tape zz',
             glyph('unsafe(RawPoints) { tape<int, zz> a; }'), 'TH045'),
            ('未知要素型 zz', compute('tape<Foo, zz> a;'), 'TH051'),
            ('prep 幾何要素 zz',
             f'prep {{ tape<PointRef, zz> a; }} glyph("A") {{ {ALIGN} }}',
             'TH022'),
            ('glyph 幾何要素 zz', glyph('tape<PointRef, zz> a;'),
             'TH054'),
            ('入れ子要素 zz',
             compute('tape<tape<int, 2>, zz> a;'), 'TH103'),
            ('重複名+zz',
             compute('var a: int = 3; tape<int, zz> a;'), 'TH011'),
            ('外側同名自己参照',
             compute('var a: int = 3; tape<int, a> a;'), 'TH011'),
            ('Baseline 長', compute('tape<int, Baseline> a;'), 'TH022'),
            ('Baseline.Width 長',
             compute('tape<int, Baseline.Width> a;'), 'TH022'),
            ('Baseline + zz 長',
             compute('tape<int, Baseline + zz> a;'), 'TH022'),
            ('Contour[zz] 長',
             compute('tape<int, Contour[zz].Extremes.Top> a;'),
             'TH022'),
            ('raw_pt(zz) 長', compute('tape<int, raw_pt(zz)> a;'),
             'TH022'),
            ('Tokens.zz 長', compute('tape<int, Tokens.zz> a;'),
             'TH005'),
            ('未宣言呼出 長', compute('tape<int, zz()> a;'), 'TH057'),
            ('可視変数呼出 長',
             compute('var x: int = 3; tape<int, x()> a;'), 'TH065'),
            ('fn 名 長',
             'fpgm { fn f() { } } ' + compute('tape<int, f> a;'),
             'TH058'),
            ('cast 未知型 長',
             compute('tape<int, cast<Foo>(1)> a;'), 'TH051'),
            ('cast tape 型 長',
             compute('tape<int, cast<tape<int, zz>>(0)> a;'), 'TH104')):
        expect(f'優先不変 {name}; {code}', src, [code])

    # --- 可視名は従来どおり ConstExpr 検査 ---
    for name, src, code in (
            ('可視 var', compute('var x: int = 3; tape<int, x> a;'),
             'TH044'),
            ('ppem', compute('tape<int, ppem> a;'), 'TH044'),
            ('Tokens.val',
             'tokens { val W = 800.funits; } '
             + compute('tape<int, Tokens.W> a;'), 'TH044'),
            ('fn 呼出',
             'fpgm { fn f() -> int { return 3; } } '
             + compute('tape<int, f()> a;'), 'TH044'),
            ('可視 tape 裸',
             compute('tape<int, 4> arr; tape<int, arr> b;'), 'TH104'),
            ('可視 tape 要素',
             compute('tape<int, 4> arr; tape<int, arr[0]> b;'),
             'TH044'),
            ('可視 px 比較',
             compute('var x: px = 1.px; tape<int, x == 1> a;'),
             'TH038'),
            ('別名 p.Width',
             compute('val p = VerticalPair.Leftmost; '
                     'tape<int, p.Width> a;'), 'TH014'),
            ('別名 p.Outer 比較',
             compute('val p = VerticalPair.Leftmost; '
                     'tape<int, p.Outer == p.Outer> a;'), 'TH023'),
            ('glyph から後方 prep 大域',
             f'glyph("A") {{ compute {{ tape<int, g> a; }} {ALIGN} }} '
             f'prep {{ var g: int = 3; }}', 'TH044'),
            ('大域 tape 前方 .length (残FAIL境界)',
             f'tape<int, arr.length> b; tape<int, 4> arr; '
             f'glyph("A") {{ {ALIGN} }}', 'TH044')):
        expect(f'可視 {name}; {code}', src, [code])

    # --- 正常近傍の受理 ---
    for name, src in (
            ('Tokens.const 長',
             'tokens { const C = 4; } '
             + compute('tape<int, Tokens.C> a;')),
            ('arr.length 長',
             compute('tape<int, 4> arr; tape<int, arr.length> b;')),
            ('定数式長', compute('tape<int, 2 + 3> a;')),
            ('prep arr.length 長',
             f'tape<int, 4> arr; prep {{ tape<int, arr.length> b; }} '
             f'glyph("A") {{ {ALIGN} }}')):
        expect(f'正常 {name}; 受理', src, [])

    # --- 正常入力バイト不変 (是正前実測ハッシュ) ---
    for name, src, want in (
            ('Alignのみ', f'glyph("A") {{ {ALIGN} }}',
             '9d2643200f39f2b7'),
            ('top tape リテラル長',
             f'tape<int, 4> a; glyph("A") {{ {ALIGN} }}',
             'abde7ab18c30c00a'),
            ('prep tape リテラル長',
             f'prep {{ tape<int, 4> a; }} glyph("A") {{ {ALIGN} }}',
             'abde7ab18c30c00a'),
            ('compute arr.length 長',
             compute('tape<int, 4> arr; tape<int, arr.length> b;'),
             'ddb3792ff1209d20'),
            ('Tokens.const 長 compute',
             'tokens { const C = 4; } '
             + compute('tape<int, Tokens.C> a;'),
             '4ba69fe1ef23ebe6'),
            ('top tape 使用',
             f'tape<int, 4> a; prep {{ a[0] = 1; }} '
             f'glyph("A") {{ {ALIGN} }}', '79f3a8514e657961'),
            # 新規受理形はリテラル長と同一バイト
            ('top Tokens.C 長 = リテラル長',
             f'tokens {{ const C = 4; }} tape<int, Tokens.C> a; '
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
