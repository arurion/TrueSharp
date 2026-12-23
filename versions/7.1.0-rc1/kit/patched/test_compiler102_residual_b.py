#!/usr/bin/env python3
"""compiler102 系統B: 幾何メンバー形の一部の素通り是正。

テーマ (compiler101 残FAIL): raw_pt(0).Width 等の幾何
メンバー形の一部の素通り。実測で現存を確認し、仕様
3.2.1 節 (中間エンティティ単独評価は TH014)・3.6 節
(セレクタ型ごとの認可メンバー表。不適合な呼び出し・
未知メンバー・軸不整合アクセスは TH014) に照らして
是正した。新規診断コードなし。正常入力の生成バイトは
不変。serif 系 TH067 の緩和なし。

実測 (是正前):
(1) PointRef/EdgeRef ヘッド (raw_pt(...),
Contour[i].Extremes.<dir>, Baseline, CapHeight) の
後続メンバーが _chain_handle で一致せず、宣言では
黙って落ちていた: val q = raw_pt(0).Width; /
Contour[0].Extremes.Top.Width / Baseline.Width は
受理され、var x: int = raw_pt(0).Width; のような
スカラー宣言まで受理された。未知メンバー・メソッド名
単独 (raw_pt(0).Foo, Baseline.AlignToGrid) は抽出
TH004 に化け、呼出形 Baseline.Width.ConstrainTo(...) /
Contour[0].Extremes.Top.Width.AlignToGrid() は生成まで
届いて幅拘束・整列として扱われた (単独では TH002、
Align 併用では TH068)。
(2) エイリアス経由のメンバー形が部分式として未知型に
なり素通りしていた: val p = VerticalPair.Leftmost;
の p.Width == 1 / p.Width + 1 / !p.Width / p.Width()
は受理され、if (p.Width) は TH107、cast<int>(p.Width)
は TH104 に化けた。直接ヘッドの比較・算術も
Baseline.Width == Baseline.Width が TH004 だった。
(3) 裸の Baseline/CapHeight (EdgeRef 値) が部分式として
未知型で、Baseline == CapHeight が TH023 でなく
TH004、Baseline + 1 が TH104 でなく TH004 だった。
(4) tape 長式内のエイリアスメンバー形も未知の動的値と
なり、tape<int, p.Width> / p.Outer == p.Outer が
式内部エラー (TH014/TH023、3.4.3 で定数性違反に優先)
でなく TH044 だった。

是正: _chain_handle が PointRef/EdgeRef ヘッドの後続
メンバーを _apply_geo_members へ渡す (いずれも TH014)。
_infer がメンバー形を消費して不適合・width・中間
エンティティをチェーン先頭位置で TH014 とし、裸の
Baseline/CapHeight を EdgeRef と型付けする。全体式
判定は width チェーンを疑似型として返さない。
_const_eval もエイリアスメンバー形を静的型で型付けし、
TH014 を伝播表へ加えた。幾何環境がまだ無い段階
(tape 長検証等) ではスコープ型表の静的型で代用する。
文脈・権限優先は不変: tokens/prep/fn は TH022、
compose/複合グリフは TH032、compute 内静的操作は
TH056、unsafe(RawPoints) なしの raw_pt は TH007。

残FAIL境界 (本是正の対象外): 不適合レシーバの
メソッド呼出同士の比較 (compute 内
Baseline.Width.AlignToGrid() == ...AlignToGrid()) は
有効形の void 同士比較 TH023 (compiler101) と同じ
位置順序で TH023 のまま。InterpolateBetween 引数の
不適合メンバーは引数型不一致 TH104 のまま。
tape 長式内の未宣言名・前方参照の TH044、
plain350/358 の診断振分け境界、3.1 節文面整合は
従来どおり残FAIL。GA・凍結・完了宣言ではない。
失敗は FAIL 明示・非0終了。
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
TOK = 'tokens { val W = 800.funits; } '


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
    # --- (1) 宣言 RHS のメンバー形 (是正前は受理/TH004) ---
    for expr in ('raw_pt(0).Width', 'raw_pt(0).Height',
                 'raw_pt(0).Outer', 'raw_pt(0).Foo',
                 'raw_pt(0).AlignToGrid', 'raw_pt(0).Width()',
                 'Contour[0].Extremes.Top.Width',
                 'Contour[0].Extremes.Top.Foo',
                 'Contour[0].Extremes.Top.AlignToGrid',
                 'Contour[0].Extremes.Width', 'Contour[0].Width',
                 'Contour[0]', 'Contour[0].Extremes',
                 'Baseline.Width', 'Baseline.Height',
                 'Baseline.Outer', 'Baseline.Foo',
                 'Baseline.AlignToGrid', 'Baseline.Foo()',
                 'CapHeight.Width', 'CapHeight.Height',
                 '(raw_pt(0).Width)', '(raw_pt(0)).Width',
                 '(Baseline).Width'):
        expect(f'val q = {expr}; TH014',
               compute(f'val q = {expr};'), ['TH014'])
    for name, body in (
            ('var x: int = raw_pt(0).Width',
             'var x: int = raw_pt(0).Width;'),
            ('var x: int = Baseline.Width',
             'var x: int = Baseline.Width;'),
            ('var b: bool = Baseline.Width',
             'var b: bool = Baseline.Width;'),
            ('var x: int = ContourTop.Width',
             'var x: int = Contour[0].Extremes.Top.Width;'),
            ('scalar use x=raw_pt.Width; y=x+1',
             'var x: int = raw_pt(0).Width; var y: int = x + 1;')):
        expect(f'{name}; TH014', compute(body), ['TH014'])

    # --- (2) 部分式としてのメンバー形 (エイリアス/直接) ---
    alias_p = 'val p = VerticalPair.Leftmost; '
    for name, body in (
            ('p.Width == 1', alias_p + 'var b: bool = p.Width == 1;'),
            ('p.Width + 1', alias_p + 'var x: int = p.Width + 1;'),
            ('!p.Width', alias_p + 'var b: bool = !p.Width;'),
            ('if (p.Width)', alias_p + 'if (p.Width) { }'),
            ('cast<int>(p.Width)',
             alias_p + 'var x: int = cast<int>(p.Width);'),
            ('x = p.Width',
             alias_p + 'var x: int = 0; x = p.Width;'),
            ('p.Foo == 1', alias_p + 'var b: bool = p.Foo == 1;'),
            ('p.AlignToGrid == 1 (呼出なし)',
             alias_p + 'var b: bool = p.AlignToGrid == 1;'),
            ('val q = p.Width()', alias_p + 'val q = p.Width();'),
            ('e.Width == 1 (Baseline別名)',
             'val e = Baseline; var b: bool = e.Width == 1;'),
            ('q.Width == 1 (raw_pt別名)',
             'val q = raw_pt(0); var b: bool = q.Width == 1;'),
            ('Baseline.Width == Baseline.Width',
             'var b: bool = Baseline.Width == Baseline.Width;'),
            ('VP.Width == VP.Width',
             'var b: bool = VerticalPair.Leftmost.Width '
             '== VerticalPair.Leftmost.Width;'),
            ('VP.Foo == 1',
             'var b: bool = VerticalPair.Leftmost.Foo == 1;'),
            ('raw_pt.Width + 1',
             'var x: int = raw_pt(0).Width + 1;'),
            ('!raw_pt.Width', 'var b: bool = !raw_pt(0).Width;'),
            ('if (Baseline.Width)', 'if (Baseline.Width) { }'),
            ('cast<int>(raw_pt.Width)',
             'var x: int = cast<int>(raw_pt(0).Width);'),
            ('Contour[0].Width == 1',
             'var b: bool = Contour[0].Width == 1;'),
            ('Contour[0] == 1', 'var b: bool = Contour[0] == 1;'),
            ('VerticalPair == 1',
             'var b: bool = VerticalPair == 1;')):
        expect(f'部分式 {name}; TH014', compute(body), ['TH014'])
    expect('fn引数 p.Width; TH014',
           'fpgm { fn f(x: int) { } } '
           + compute(alias_p + 'f(p.Width);'), ['TH014'])
    expect('ShiftX引数 p.Width; TH014',
           compute(alias_p
                   + 'VerticalPair.Leftmost.Inner.ShiftX(p.Width);'),
           ['TH014'])
    expect('ShiftX引数 Baseline.Width; TH014',
           glyph('VerticalPair.Leftmost.Inner.ShiftX(Baseline.Width);'),
           ['TH014'])

    # --- (3) 裸の Baseline/CapHeight の部分式型付け ---
    for name, body, code in (
            ('Baseline == CapHeight',
             'var b: bool = Baseline == CapHeight;', 'TH023'),
            ('Baseline + 1', 'var x: int = Baseline + 1;', 'TH104'),
            ('!Baseline', 'var b: bool = !Baseline;', 'TH024'),
            ('if (Baseline)', 'if (Baseline) { }', 'TH107'),
            ('var x: int = Baseline',
             'var x: int = Baseline;', 'TH104'),
            ('cast<int>(Baseline)',
             'var x: int = cast<int>(Baseline);', 'TH104')):
        expect(f'裸 {name}; {code}', compute(body), [code])

    # --- (1b) 呼出形が生成へ届かないこと ---
    for name, src in (
            ('Baseline.Width.ConstrainTo 単独',
             TOK + 'glyph("A") { Baseline.Width.ConstrainTo'
             '(Tokens.W); }'),
            ('CapHeight.Height.ConstrainTo 単独',
             TOK + 'glyph("A") { CapHeight.Height.ConstrainTo'
             '(Tokens.W); }'),
            ('ContourTop.Width.AlignToGrid 単独',
             'glyph("A") { Contour[0].Extremes.Top.Width'
             '.AlignToGrid(); }'),
            ('Baseline.Width.AlignToGrid 単独',
             'glyph("A") { Baseline.Width.AlignToGrid(); }'),
            ('unsafe raw_pt.Width.ConstrainTo',
             TOK + 'glyph("A") { unsafe(RawPoints) '
             '{ raw_pt(0).Width.ConstrainTo(Tokens.W); } }'),
            ('unsafe raw_pt.Foo.AlignToGrid',
             'glyph("A") { unsafe(RawPoints) '
             '{ raw_pt(0).Foo.AlignToGrid(); } }'),
            ('stab例外 raw_pt.Width',
             f'unsafe(AllowCorruptor) glyph("A") {{ {ALIGN} stab '
             '{ interval = 1.frames; displacement '
             '{ default = 0.px; exceptions = '
             '{ raw_pt(0).Width => 1.px }; } } }'),
            ('stab例外 Baseline.Width',
             f'unsafe(AllowCorruptor) glyph("A") {{ {ALIGN} stab '
             '{ interval = 1.frames; displacement '
             '{ default = 0.px; exceptions = '
             '{ Baseline.Width => 1.px }; } } }')):
        expect(f'呼出形 {name}; TH014', src, ['TH014'])

    # --- (4) tape 長式内のエイリアスメンバー形 ---
    for name, expr, code in (
            ('p.Width', 'p.Width', 'TH014'),
            ('p.Width == p.Width', 'p.Width == p.Width', 'TH014'),
            ('p.Foo', 'p.Foo', 'TH014'),
            ('p.AlignToGrid (呼出なし)', 'p.AlignToGrid', 'TH014'),
            ('p.Outer == p.Outer', 'p.Outer == p.Outer', 'TH023'),
            ('p.Outer (動的)', 'p.Outer', 'TH044')):
        expect(f'tape長 {name}; {code}',
               compute(alias_p + f'tape<int, {expr}> a;'), [code])

    # --- 文脈・権限優先の不変 ---
    for name, src, code in (
            ('tokens raw_pt.Width',
             f'tokens {{ const C = raw_pt(0).Width; }} '
             f'glyph("A") {{ {ALIGN} }}', 'TH022'),
            ('prep val Baseline.Width',
             f'prep {{ val q = Baseline.Width; }} '
             f'glyph("A") {{ {ALIGN} }}', 'TH022'),
            ('fn val Baseline.Width',
             f'fpgm {{ fn f() {{ val q = Baseline.Width; }} }} '
             f'glyph("A") {{ {ALIGN} }}', 'TH022'),
            ('tape長 Baseline.Width',
             compute('tape<int, Baseline.Width> a;'), 'TH022'),
            ('compose Baseline.Width',
             f'glyph("A") {{ compose("B" @(Baseline.Width, 0)); '
             f'{ALIGN} }} glyph("B") {{ {ALIGN} }}', 'TH032'),
            ('複合グリフ val Baseline.Width',
             'glyph("A") { compose("B" @(0, 0)); '
             f'val q = Baseline.Width; }} glyph("B") {{ {ALIGN} }}',
             'TH032'),
            ('compute Baseline.Width.Align文',
             compute('Baseline.Width.AlignToGrid();'), 'TH056'),
            ('glyph val raw_pt.Width (unsafeなし)',
             glyph('val q = raw_pt(0).Width;'), 'TH007'),
            ('glyph raw_pt.Width.ConstrainTo (unsafeなし)',
             TOK + glyph('raw_pt(0).Width.ConstrainTo(Tokens.W);'),
             'TH007'),
            ('when Baseline.Width.Align',
             glyph('when (ppem) { in 8..60 => '
                   'Baseline.Width.AlignToGrid(); }'), 'TH014'),
            ('Interp引数 raw_pt.Width (不変)',
             glyph('Contour[0].Extremes.Top.InterpolateBetween'
                   '(raw_pt(0).Width, raw_pt(1));'), 'TH104')):
        expect(f'優先不変 {name}; {code}', src, [code])

    # --- 正常近傍の受理 ---
    for name, src in (
            ('val q = raw_pt(0)', compute('val q = raw_pt(0);')),
            ('val q = ContourTop',
             compute('val q = Contour[0].Extremes.Top;')),
            ('val q = Baseline', compute('val q = Baseline;')),
            ('val q = VP.Outer',
             compute('val q = VerticalPair.Leftmost.Outer;')),
            ('HB.Height.ConstrainTo + V',
             TOK + 'glyph("A") { HorizontalBar.Middle.Height'
             '.ConstrainTo(Tokens.W); '
             'VerticalPair.Leftmost.AlignToGrid(); }'),
            ('VP.Width.ConstrainTo(TokenRef別名) + H',
             TOK + 'glyph("A") { val t: TokenRef = Tokens.W; '
             'VerticalPair.Leftmost.Width.ConstrainTo(t); '
             'HorizontalBar.Middle.AlignToGrid(); }'),
            ('ContourTop ShiftY + V',
             'glyph("A") { val p = Contour[0].Extremes.Top; '
             'p.ShiftY(1.px); '
             'VerticalPair.Leftmost.AlignToGrid(); }'),
            ('stab例外 Baseline',
             f'unsafe(AllowCorruptor) glyph("A") {{ {ALIGN} stab '
             '{ interval = 1.frames; displacement '
             '{ default = 0.px; exceptions = '
             '{ Baseline => 1.px }; } } }')):
        expect(f'正常 {name}; 受理', src, [])
    expect('正常 raw_pt == raw_pt; TH023 (不変)',
           compute('var b: bool = raw_pt(0) == raw_pt(1);'),
           ['TH023'])
    expect('正常 Tokens.W == 1; TH038 (不変)',
           TOK + compute('var b: bool = Tokens.W == 1;'), ['TH038'])

    # --- 正常入力バイト不変 (是正前実測ハッシュ) ---
    for name, src, want in (
            ('Alignのみ', f'glyph("A") {{ {ALIGN} }}',
             '9d2643200f39f2b7'),
            ('unsafe raw_pt Align',
             glyph('unsafe(RawPoints) '
                   '{ raw_pt(0).AlignToGrid(); }'),
             'cf2cc46a3bca8d10'),
            ('val別名 raw_pt', compute('val q = raw_pt(0);'),
             '9d2643200f39f2b7'),
            ('val別名 Baseline', compute('val q = Baseline;'),
             '9d2643200f39f2b7'),
            ('Baseline.Align + Align',
             glyph('Baseline.AlignToGrid();'), '9d2643200f39f2b7')):
        r = expect(f'バイト不変 {name}', src, [])
        got = hashlib.sha256(r.font_bytes or b'').hexdigest()[:16]
        check(f'バイト不変 {name} hash', got == want,
              f'({got} want={want})')

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f'{passed}/{len(RESULTS)} PASS')
    return 0 if passed == len(RESULTS) else 1


if __name__ == '__main__':
    sys.exit(main())
