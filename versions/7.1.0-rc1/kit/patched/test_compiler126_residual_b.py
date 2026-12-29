#!/usr/bin/env python3
"""compiler126 系統B: 定数文脈のスカラー後置形の診断化け是正。

テーマ (compiler125残FAIL): 定数文脈 (tape長・tokens・
metrics・kerning・compose・stab右辺・when変位等) で
スカラー後置形 (Tokens.W(); / 1.Foo; / arr.length.Foo; 等)
が TH001、tape長では TH044 に化け、tape長の (e)(); も
TH044 (括弧なし e(); は TH065) だった。

実測 (是正前): 上記全定数文脈で、呼出形・メンバー形・
添字形とも TH001 (tape長のみ TH044)。通常の値文脈では
呼出 TH065: NotCallable (5.5.3節)、メンバー
TH059: UndefinedMember (3.3節・2.6.1節)、添字
TH066: NotIndexable (3.3節)。式内部エラーは定数性違反
TH044/TH041 に優先する (3.4.3節)。

根は _const_eval の primary。スカラー結果 (リテラル・
ppem・Tokens.<name>・arr.length・tape要素・スカラー関数
結果・括弧付きスカラー) への後置継続を消費せず返して
いたため、残りトークンが TH001 になり、tape長では
TH001 を転送しない _tape_validate が定数性違反 TH044
へ落としていた。括弧付き幾何別名も同型だった。

是正: kit/patched/fullpath.py のみ、新規診断コードなし。
_const_eval の primary を包み、後置継続を分類する。
- スカラー: 呼出 TH065 / 添字 TH066 / メンバー TH059。
- 括弧付き幾何/TokenRef 別名: 呼出 TH065 / 添字 TH066 /
  正当なメンバー連鎖は動的ハンドルのまま ((vp).Outer は
  tape長 TH044・cast文脈 TH104 で括弧なし形と一致) /
  幾何メソッド呼出は括弧なし形と同じ動的 void 形 /
  不適合メンバー TH014。
- void 関数結果への後置継続は void 値使用 TH104。
- 裸 cast 後置形の構文 TH001、未知型・直接セレクタ
  TH022、未知名前 TH010/TH057、未知トークン TH005 の
  優先は不変。
正常入力の生成バイトは不変。旧期待追随は
compiler125 の tape長 (e)(); TH044 -> TH065 の1件のみ
(是正対象そのもの)。

残FAIL境界 (本是正の対象外): 括弧なし幾何メンバー呼出形
e.Foo(); / vp.Outer(); / e.AlignToGrid().Foo; の定数文脈
TH044 (値文脈は TH014/TH104)、未知名前の括弧形
(zz)(); の when変位 TH001 (値文脈は TH010)、値文脈の
(vp).Outer[0]; 受理 (括弧なし vp.Outer[0]; は TH066)、
メンバー参照形の振分け、plain350/358 の文面重なり、
未使用 raw_pt 束縛自体の権限要否は従来どおり。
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
         'HorizontalBar.Middle.AlignToGrid(); ')
TOK = 'tokens { val W = 800.funits; const C = 5; } '
FN = ('fpgm { fn f() -> int { return 3; } fn fv() { } '
      'fn g(a: int) -> int { return a; } } ')
DECLS = ('val vp = VerticalPair.Leftmost; '
         'val e: EdgeRef = VerticalPair.Leftmost.Outer; '
         'val t: TokenRef = Tokens.W; tape<int,3> arr; '
         'var xi: int = 1; ')


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def expect(name, src, codes):
    r = fullpath.compile_source(src)
    fatal = [c for c in codes if not c.startswith('TH2')]
    ok = r.codes == codes and bool(r.font_bytes) == (not fatal)
    check(name, ok, f"({r.codes} want={codes})")
    return r


def glyph(body, prefix=TOK + FN):
    return prefix + f'glyph("A") {{ {ALIGN}{DECLS}{body} }}'


def stab(expr, slot='rhs'):
    if slot == 'rhs':
        disp = ('default = 0.px; exceptions = '
                f'{{ VerticalPair.Leftmost.Outer => '
                f'cast<px>({expr}) }};')
        interval = '1.frames'
    elif slot == 'default':
        disp = f'default = cast<px>({expr}); exceptions = {{ }};'
        interval = '1.frames'
    else:
        disp = 'default = 0.px; exceptions = { };'
        interval = f'cast<frames>({expr})'
    return (TOK + FN + 'unsafe(AllowCorruptor, RawPoints) '
            f'glyph("A") {{ {ALIGN}{DECLS}'
            f'stab {{ interval = {interval}; '
            f'displacement {{ {disp} }} }} }}')


# 定数文脈ビルダ: (名前, 式->ソース, arr が見えるか)
CONTEXTS = (
    ('tape長', lambda f: glyph(f'tape<int, {f}> u;'), True),
    ('tokens const',
     lambda f: FN + 'tape<int,3> arr; tokens { '
     'val W = 800.funits; const C = 5; '
     f'const D = {f}; }} glyph("A") {{ {ALIGN} }}', True),
    ('metrics',
     lambda f: TOK + FN + f'metrics("A") {{ advance = '
     f'cast<funits>({f}); }} glyph("A") {{ {ALIGN}{DECLS} }}',
     False),
    ('kerning',
     lambda f: TOK + FN + f'kerning {{ pair("A","B") => '
     f'cast<funits>({f}); }} glyph("A") {{ {ALIGN}{DECLS} }} '
     f'glyph("B") {{ {ALIGN} }}', False),
    ('compose',
     lambda f: TOK + FN + f'glyph("B") {{ {ALIGN} }} '
     f'glyph("A") {{ compose("B" @(cast<funits>({f}),0)); '
     f'{DECLS} }}', False),
    ('stab右辺', lambda f: stab(f, 'rhs'), True),
    ('stab default', lambda f: stab(f, 'default'), True),
    ('stab interval', lambda f: stab(f, 'interval'), True),
    ('when変位',
     lambda f: glyph('when (ppem) { in 9..56 => '
                     'VerticalPair.Leftmost.Outer.ShiftX'
                     f'(cast<px>({f})); }}'), True),
    ('Contour[]',
     lambda f: glyph(f'val q = Contour[{f}].Extremes.Top;'),
     True),
    ('raw_pt',
     lambda f: glyph(f'unsafe(RawPoints) '
                     f'{{ val q = raw_pt({f}); }}'), True),
)

# スカラー後置形: (式, 正コード, arr が要るか)
FORMS = (
    ('Tokens.W()', 'TH065', False),
    ('Tokens.C()', 'TH065', False),
    ('1()', 'TH065', False),
    ('(1)()', 'TH065', False),
    ('true()', 'TH065', False),
    ('1.px()', 'TH065', False),
    ('ppem()', 'TH065', False),
    ('(Tokens.W)()', 'TH065', False),
    ('(1+2)()', 'TH065', False),
    ('f()()', 'TH065', False),
    ('arr.length()', 'TH065', True),
    ('arr[0]()', 'TH065', True),
    ('1.Foo', 'TH059', False),
    ('Tokens.W.Foo', 'TH059', False),
    ('Tokens.C.Foo', 'TH059', False),
    ('1.px.Foo', 'TH059', False),
    ('ppem.Foo', 'TH059', False),
    ('(1).Foo', 'TH059', False),
    ('0x10.Foo', 'TH059', False),
    ('f().Foo', 'TH059', False),
    ('arr.length.Foo', 'TH059', True),
    ('arr[0].Foo', 'TH059', True),
    ('1[0]', 'TH066', False),
    ('Tokens.W[0]', 'TH066', False),
    ('f()[0]', 'TH066', False),
    ('arr[0][0]', 'TH066', True),
)


def main() -> int:
    # --- 全定数文脈 x スカラー後置形 (是正前 TH001/TH044) ---
    for cname, mk, arr_visible in CONTEXTS:
        for form, code, needs_arr in FORMS:
            if needs_arr and not arr_visible:
                continue
            expect(f'定数文脈 {cname} {form} => {code}',
                   mk(form), [code])

    # --- 括弧付き幾何別名・void 結果の後置継続 ---
    for name, src, code in (
            ('tape長 (e)()', glyph('tape<int, (e)()> u;'),
             'TH065'),
            ('tape長 (vp)()', glyph('tape<int, (vp)()> u;'),
             'TH065'),
            ('tape長 (t)()', glyph('tape<int, (t)()> u;'),
             'TH065'),
            ('tape長 ((e))()', glyph('tape<int, ((e))()> u;'),
             'TH065'),
            ('tape長 (e).Foo', glyph('tape<int, (e).Foo> u;'),
             'TH014'),
            ('tape長 (vp).Width',
             glyph('tape<int, (vp).Width> u;'), 'TH014'),
            ('tape長 (vp).Outer.Foo',
             glyph('tape<int, (vp).Outer.Foo> u;'), 'TH014'),
            ('tape長 (e).Foo()',
             glyph('tape<int, (e).Foo()> u;'), 'TH014'),
            ('tape長 (vp).Outer[0]',
             glyph('tape<int, (vp).Outer[0]> u;'), 'TH066'),
            ('when (e)()',
             glyph('when (ppem) { in 9..56 => '
                   'VerticalPair.Leftmost.Outer.ShiftX'
                   '(cast<px>((e)())); }'), 'TH065'),
            ('stab右辺 (e).Foo', stab('(e).Foo'), 'TH014'),
            ('Contour[(e)()]',
             glyph('val q = Contour[(e)()].Extremes.Top;'),
             'TH065'),
            ('raw_pt((e)())',
             glyph('unsafe(RawPoints) '
                   '{ val q = raw_pt((e)()); }'), 'TH065'),
            ('tape長 fv()()', glyph('tape<int, fv()()> u;'),
             'TH104'),
            ('tape長 fv().Foo', glyph('tape<int, fv().Foo> u;'),
             'TH104'),
            ('tokens fv()()',
             FN + 'tokens { const D = fv()(); } '
             f'glyph("A") {{ {ALIGN} }}', 'TH104')):
        expect(f'括弧幾何/void {name} => {code}', src, [code])

    # 正当なメンバー連鎖・幾何メソッド呼出は括弧なし形と一致
    for name, src, code in (
            ('tape長 (vp).Outer',
             glyph('tape<int, (vp).Outer> u;'), 'TH044'),
            ('tape長 vp.Outer',
             glyph('tape<int, vp.Outer> u;'), 'TH044'),
            ('when cast (vp).Outer', stab('(vp).Outer'),
             'TH104'),
            ('tape長 (e).AlignToGrid()',
             glyph('tape<int, (e).AlignToGrid()> u;'), 'TH044'),
            ('tape長 e.AlignToGrid()',
             glyph('tape<int, e.AlignToGrid()> u;'), 'TH044'),
            ('tape長 (vp).Width.ConstrainTo(Tokens.W)',
             glyph('tape<int, (vp).Width.ConstrainTo'
                   '(Tokens.W)> u;'), 'TH044')):
        expect(f'一致 {name} => {code}', src, [code])

    # --- 演算子・引数・cast 内でも内部エラーが優先 ---
    for name, src, code in (
            ('tape長 1+Tokens.W()',
             glyph('tape<int, 1 + Tokens.W()> u;'), 'TH065'),
            ('tape長 Tokens.W()==1',
             glyph('tape<int, Tokens.W() == 1> u;'), 'TH065'),
            ('tape長 !Tokens.W()',
             glyph('tape<int, !Tokens.W()> u;'), 'TH065'),
            ('tape長 cast<int>(1.Foo)',
             glyph('tape<int, cast<int>(1.Foo)> u;'), 'TH059'),
            ('tape長 g(Tokens.W())',
             glyph('tape<int, g(Tokens.W())> u;'), 'TH065'),
            ('tape長 -1.Foo', glyph('tape<int, -1.Foo> u;'),
             'TH059')):
        expect(f'優先 {name} => {code}', src, [code])

    # --- 既存エラー優先・残FAIL境界は不変 ---
    for name, src, code in (
            ('tape長 Tokens.W(zz)',
             glyph('tape<int, Tokens.W(zz)> u;'), 'TH010'),
            ('tape長 Tokens.ZZ()',
             glyph('tape<int, Tokens.ZZ()> u;'), 'TH005'),
            ('tape長 zz()', glyph('tape<int, zz()> u;'),
             'TH057'),
            ('tape長 cast<int>(1).Foo',
             glyph('tape<int, cast<int>(1).Foo> u;'), 'TH001'),
            ('tokens cast<int>(1)()',
             'tokens { const D = cast<int>(1)(); } '
             f'glyph("A") {{ {ALIGN} }}', 'TH001'),
            ('tape長 Baseline()',
             glyph('tape<int, Baseline()> u;'), 'TH022'),
            ('tape長 e()', glyph('tape<int, e()> u;'), 'TH065'),
            ('tape長 xi()', glyph('tape<int, xi()> u;'),
             'TH065'),
            ('tape長 arr.Foo', glyph('tape<int, arr.Foo> u;'),
             'TH059'),
            ('tape長 f()', glyph('tape<int, f()> u;'), 'TH044'),
            ('tape長 fv()', glyph('tape<int, fv()> u;'),
             'TH044'),
            # compiler178 F3是正 (旧期待追随4件、是正対象
            # そのもの): 定数文脈の幾何メンバー呼出化けと
            # 未知名前括弧形の TH001 化け
            ('compiler178 tape長 e.Foo()',
             glyph('tape<int, e.Foo()> u;'), 'TH014'),
            ('compiler178 tape長 vp.Outer()',
             glyph('tape<int, vp.Outer()> u;'), 'TH014'),
            ('compiler178 tape長 e.AlignToGrid().Foo',
             glyph('tape<int, e.AlignToGrid().Foo> u;'),
             'TH104'),
            ('compiler178 when (zz)()',
             glyph('when (ppem) { in 9..56 => '
                   'VerticalPair.Leftmost.Outer.ShiftX'
                   '(cast<px>((zz)())); }'), 'TH010')):
        expect(f'不変 {name} => {code}', src, [code])

    # 値文脈の (vp).Outer[0]; 受理は compiler127 系統Bで
    # TH066 へ是正済み (旧期待追随1件、是正対象そのもの)
    r = fullpath.compile_source(glyph('val x = (vp).Outer[0];'))
    check('compiler127是正 値文脈 (vp).Outer[0]; => TH066',
          r.codes == ['TH066'] and not r.font_bytes,
          f"({r.codes})")

    # --- 正常近傍の受理とバイト不変 (是正前実測ハッシュ) ---
    for name, src, want in (
            ('align', f'glyph("A") {{ {ALIGN} }}',
             '9d2643200f39f2b7'),
            ('tokens', TOK + f'glyph("A") {{ {ALIGN} }}',
             '7387261af72cc611'),
            ('tape arr.length',
             TOK + f'glyph("A") {{ {ALIGN} tape<int,3> arr; '
             'tape<int, arr.length> b; val x = arr.length; }',
             '062a72810913a8ba'),
            ('kerning',
             TOK + 'kerning { pair("A","B") => '
             f'cast<funits>(Tokens.C); }} glyph("A") '
             f'{{ {ALIGN} }} glyph("B") {{ {ALIGN} }}',
             'a6c3436ab8d8e230'),
            # compiler131 E: compose は Composite レコード化
            # (5.5.6)。旧ハッシュはプレースホルダ単純グリフ。
            ('compose',
             TOK + f'glyph("B") {{ {ALIGN} }} glyph("A") '
             '{ compose("B" @(0,0)); }', '272edefbfa6932dc'),
            ('when',
             TOK + f'glyph("A") {{ {ALIGN} when (ppem) '
             '{ in 9..56 => '
             'VerticalPair.Leftmost.Outer.ShiftX(1.px); } }',
             'd3feb4aa43f01a0f'),
            ('stab',
             TOK + 'unsafe(AllowCorruptor, RawPoints) '
             f'glyph("A") {{ {ALIGN} stab '
             '{ interval = 1.frames; displacement '
             '{ default = 0.px; exceptions = '
             '{ VerticalPair.Leftmost.Outer => 2.px }; } } }',
             '9214d6cd9452e642'),
            ('decls (vp).Outer束縛',
             TOK + f'glyph("A") {{ {ALIGN} '
             'val vp = VerticalPair.Leftmost; '
             'val e: EdgeRef = VerticalPair.Leftmost.Outer; '
             'val y: EdgeRef = (vp).Outer; }',
             '7387261af72cc611'),
            ('cast',
             TOK + f'glyph("A") {{ {ALIGN} '
             'val x = cast<int>(Tokens.C); }',
             '4e0a3d52853e736e')):
        r = expect(f'バイト不変 {name}', src, [])
        got = hashlib.sha256(r.font_bytes or b'').hexdigest()[:16]
        check(f'バイト不変 {name} hash', got == want,
              f'({got} want={want})')

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f'{passed}/{len(RESULTS)} PASS')
    return 0 if passed == len(RESULTS) else 1


if __name__ == '__main__':
    sys.exit(main())
