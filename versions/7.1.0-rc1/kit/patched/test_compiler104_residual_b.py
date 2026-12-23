#!/usr/bin/env python3
"""compiler104 系統B: 関数識別子のメンバー/添字形の素通り是正。

テーマ (compiler103 残FAIL候補 plain350/358 診断振分け境界):
安全側でない既存受理を優先して実測し、関数識別子への
メンバーアクセス `my_fn.length` が受理され int 定数 0 として
生成されていた (生成バイトは `var y: int = 0;` と同一) ため
1テーマとして選んだ。仕様 5.5.3 節: 関数識別子を呼出を
伴わず値または参照として記述した場合は TH058
(`val f = my_fn;` / `my_fn;` / `(my_fn).length` は従来も
TH058)。3.3 節: `.length` は tape のみのプロパティ。
3.4.3 節: 式内部エラーは定数性違反 TH044/TH041 に優先する。

実測 (是正前): compute/glyph/prep/トップレベル/fn 本体/
複合グリフ compute の `var y: int = my_fn.length;` と
`+1`・比較・代入・引数・条件・添字内形が全て受理され
フォントが生成された。`my_fn.foo` / `.Width` / `my_fn[0]`
は抽出 TH004 に化け、定数文脈 (tokens/metrics/kerning/
compose/tape 長/Contour[]/raw_pt) では TH044/TH041 に
化けていた。glyph 文 `my_fn.AlignToGrid();` も TH004。

是正: _infer のメンバー/添字分岐、_const_eval の
メンバー/添字分岐、幾何呼出レシーバ判定で、関数識別子
ヘッドを TH058 とする。新規診断コードなし。文形 TH027・
代入左辺 TH008・compute 静的操作 TH056・同名宣言 TH011・
スカラー `.length` TH059・幾何 `.length` TH014・未知名
TH010/TH004 の優先は不変。正常入力の生成バイトは不変。

残FAIL境界 (本是正の対象外): plain350 (値使用 TH104) と
plain358 (値・参照記述 TH058) の文面重なりの裁定自体、
幾何メソッド呼出同士の比較内レシーバ
(`my_fn.AlignToGrid() == ...AlignToGrid()` の TH023、
不適合レシーバ呼出同士の比較と同族)、stab 例外左辺の
関数名 (`my_fn` / `my_fn.length` とも TH004、仕様は
TH014)、幾何ヘッドを含む tape 長式の TH022 優先、
大域 tape 前方 `.length` の TH044 は従来どおり残FAIL。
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
      'fn g(x: int) -> int { return x; } } ')


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def expect(name, src, codes):
    r = fullpath.compile_source(src)
    ok = r.codes == codes and bool(r.font_bytes) == (not codes)
    check(name, ok, f"({r.codes} want={codes})")
    return r


def compute(body, prefix=FN):
    return prefix + f'glyph("A") {{ compute {{ {body} }} {ALIGN} }}'


def glyph(body, prefix=FN):
    return prefix + f'glyph("A") {{ {body} {ALIGN} }}'


def main() -> int:
    # --- .length 素通り (是正前は全て受理・0 として生成) ---
    for name, src in (
            ('var int', compute('var y: int = my_fn.length;')),
            ('val', compute('val y = my_fn.length;')),
            ('+1', compute('var y: int = my_fn.length + 1;')),
            ('== 0', compute('var y: bool = my_fn.length == 0;')),
            ('== 4', compute('var y: bool = my_fn.length == 4;')),
            ('代入', compute('var y: int = 0; y = my_fn.length;')),
            ('引数', compute('var y: int = g(my_fn.length);')),
            ('条件', compute('if (my_fn.length > 0) '
                             '{ var z: int = 1; }')),
            ('添字内', compute('tape<int, 4> a; '
                               'var y: int = a[my_fn.length];')),
            ('glyph var', glyph('var y: int = my_fn.length;')),
            ('prep var', FN + f'prep {{ var y: int = my_fn.length; }} '
                              f'glyph("A") {{ {ALIGN} }}'),
            ('top var', FN + f'var y: int = my_fn.length; '
                             f'glyph("A") {{ {ALIGN} }}'),
            ('fn 本体 return',
             'fpgm { fn my_fn() -> int { return my_fn.length; } } '
             f'glyph("A") {{ compute {{ var y: int = my_fn(); }} '
             f'{ALIGN} }}'),
            ('複合 compute',
             FN + f'glyph("B") {{ {ALIGN} }} glyph("A") '
                  f'{{ compose("B" @(0, 0)); compute '
                  f'{{ var y: int = my_fn.length; }} }}'),
            ('大文字 Fn',
             'fpgm { fn Fn() -> int { return 3; } } '
             f'glyph("A") {{ compute {{ var y: int = Fn.length; }} '
             f'{ALIGN} }}'),
            ('void fn',
             'fpgm { fn fv() { } } '
             f'glyph("A") {{ compute {{ var y: int = fv.length; }} '
             f'{ALIGN} }}')):
        expect(f'.length {name}; TH058', src, ['TH058'])

    # --- 他メンバー/添字の TH004 化け ---
    for name, body in (
            ('.foo', 'var y: int = my_fn.foo;'),
            ('.Width', 'val y = my_fn.Width;'),
            ('.length.length', 'var y: int = my_fn.length.length;'),
            ('.length()', 'var y: int = my_fn.length();'),
            ('.foo()', 'var y: int = my_fn.foo();'),
            ('[0]', 'var y: int = my_fn[0];'),
            ('[0] 比較', 'var y: bool = my_fn[0] == 1;')):
        expect(f'メンバー {name}; TH058', compute(body), ['TH058'])
    expect('glyph 文 .AlignToGrid(); TH058',
           glyph('my_fn.AlignToGrid();'), ['TH058'])
    expect('glyph var .AlignToGrid(); TH058',
           glyph('var y: int = my_fn.AlignToGrid();'), ['TH058'])

    # --- 定数文脈の TH044/TH041 化け ---
    for name, src in (
            ('tokens const .length',
             FN + f'tokens {{ const C = my_fn.length; }} '
                  f'glyph("A") {{ {ALIGN} }}'),
            ('tokens const .foo',
             FN + f'tokens {{ const C = my_fn.foo; }} '
                  f'glyph("A") {{ {ALIGN} }}'),
            ('tokens const [0]',
             FN + f'tokens {{ const C = my_fn[0]; }} '
                  f'glyph("A") {{ {ALIGN} }}'),
            ('metrics .length',
             FN + f'metrics("A") {{ advance = '
                  f'cast<funits>(my_fn.length); }} '
                  f'glyph("A") {{ {ALIGN} }}'),
            ('kerning .length',
             FN + f'kerning {{ pair("A", "B") => '
                  f'cast<funits>(my_fn.length); }} '
                  f'glyph("A") {{ {ALIGN} }} '
                  f'glyph("B") {{ {ALIGN} }}'),
            ('compose .length',
             FN + f'glyph("B") {{ {ALIGN} }} glyph("A") '
                  f'{{ compose("B" @(cast<funits>(my_fn.length), '
                  f'0)); }}'),
            ('tape 長 .length',
             compute('tape<int, my_fn.length> a;')),
            ('tape 長 .length+4',
             compute('tape<int, my_fn.length + 4> a;')),
            ('tape 長 .foo', compute('tape<int, my_fn.foo> a;')),
            ('tape 長 [0]', compute('tape<int, my_fn[0]> a;')),
            ('Contour[.length]',
             glyph('val q = Contour[my_fn.length].Extremes.Top;')),
            ('raw_pt(.length)',
             glyph('unsafe(RawPoints) '
                   '{ val q = raw_pt(my_fn.length); }'))):
        expect(f'定数文脈 {name}; TH058', src, ['TH058'])

    # --- 優先順位の不変 ---
    for name, src, code in (
            ('裸 my_fn', compute('val f = my_fn;'), 'TH058'),
            ('(my_fn).length',
             compute('var y: int = (my_fn).length;'), 'TH058'),
            ('文 my_fn.length;', compute('my_fn.length;'), 'TH027'),
            ('文 my_fn.foo;', glyph('my_fn.foo;'), 'TH027'),
            ('左辺 my_fn.length = 3;',
             compute('my_fn.length = 3;'), 'TH008'),
            ('compute 文 .AlignToGrid();',
             compute('my_fn.AlignToGrid();'), 'TH056'),
            ('同名 tape 宣言',
             compute('tape<int, 7> my_fn; '
                     'var y: int = my_fn.length;'), 'TH011'),
            ('同名 var 宣言',
             compute('var my_fn: int = 3; '
                     'var y: int = my_fn.length;'), 'TH011'),
            ('スカラー x.length',
             compute('var x: int = 3; var y: int = x.length;',
                     prefix=''), 'TH059'),
            ('tape arr.foo',
             compute('tape<int, 4> arr; var y: int = arr.foo;',
                     prefix=''), 'TH059'),
            ('別名 p.length',
             compute('val p = VerticalPair.Leftmost; '
                     'var y: int = p.length;', prefix=''), 'TH014'),
            ('Baseline.length',
             compute('var y: int = Baseline.length;', prefix=''),
             'TH014'),
            ('未知 zz.length',
             compute('var y: int = zz.length;', prefix=''), 'TH010'),
            ('未知 Zz.foo',
             compute('var y: int = Zz.foo;', prefix=''), 'TH004'),
            ('raw_pt.length',
             compute('var y: int = raw_pt.length;', prefix=''),
             'TH058')):
        expect(f'優先不変 {name}; {code}', src, [code])

    # --- 正常近傍の受理 ---
    for name, src in (
            ('fn 呼出', compute('var y: int = my_fn() + g(1);')),
            ('arr.length',
             compute('tape<int, 4> arr; var y: int = arr.length;',
                     prefix='')),
            ('arr.length 長',
             compute('tape<int, 4> arr; '
                     'tape<int, arr.length> b;', prefix='')),
            ('tokens arr.length',
             f'tape<int, 4> arr; tokens {{ const C = arr.length; }} '
             f'glyph("A") {{ {ALIGN} }}')):
        expect(f'正常 {name}; 受理', src, [])

    # --- 正常入力バイト不変 (是正前実測ハッシュ) ---
    for name, src, want in (
            ('Alignのみ', f'glyph("A") {{ {ALIGN} }}',
             '9d2643200f39f2b7'),
            ('arr.length',
             compute('tape<int, 4> arr; var y: int = arr.length;',
                     prefix=''), '72ef7eff931d06ea'),
            ('fn 呼出', compute('var y: int = my_fn();'),
             '723bdb614dfa45d5'),
            ('tokens arr.length',
             f'tape<int, 4> arr; tokens {{ const C = arr.length; }} '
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
