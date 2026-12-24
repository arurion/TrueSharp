#!/usr/bin/env python3
"""compiler124 系統B: Tokens メンバー参照形の素通り受理。

テーマ (compiler123残FAIL): メンバー参照形の振分け、
plain350/358文面重なり、未使用raw_pt束縛自体の権限要否の
うち、メンバー参照形を選んで近傍実測した。安全側でない形が
見つかった: 未使用 fn 本体の値文脈で未宣言トークン参照
(val x = Tokens.zz; / return / 引数 / 条件 / .Foo / () / [0]
等、tokens ブロック自体が無い場合も含む) が受理され裸の
グリフと同一バイトで生成されていた (glyph/prep/compute/
トップレベル/呼出あり fn では TH005)。同じく宣言済み
トークンへの呼出・添字 (val x = Tokens.W(); / Tokens.W[0];)
も未使用 fn 本体では受理され、glyph では抽出 TH004 に化けて
いた (括弧形 (Tokens.W)() は既に TH065、(Tokens.W)[0] は
TH066)。

根は _infer の primary 2箇所。Tokens.<name> が未宣言でも
無診断で unknown を返し、TH005 を出す段が未使用 fn 本体では
走らなかったことと、スカラー後置呼出/添字の TH065/TH066
判定 (compiler123) から Tokens 始まりの primary が除外
されていたこと。

是正: kit/patched/fullpath.py のみ、新規診断コードなし。
- 未宣言 Tokens.<name> は既存 TH005: UndefinedToken
  (3.2.2節・5.6.2節5項)。
- 宣言済みトークン (val は px、const はその型のスカラー)
  への呼出継続は TH065: NotCallable (5.5.3節)、添字継続は
  TH066: NotIndexable (3.3節)。括弧形と一致する。
文形 Tokens.W(); / Tokens.zz; の TH027、幾何連鎖文
Tokens.zz.AlignToGrid(); の TH014 (glyph) / TH022 (fn/prep)
/ TH056 (compute) / TH032 (複合)、Tokens.W.Foo の TH059、
ConstrainTo(Tokens.zz)・TokenRef 束縛・tokens 内前方参照の
TH005 は不変。正常入力の生成バイトは不変。

残FAIL境界 (本是正の対象外): Baseline.AlignToGrid().Foo;
の TH027 とセレクタ .Foo の TH014 の振分け自体、
plain350/358 の文面重なり、未使用 raw_pt 束縛自体の
権限要否は従来どおり。GA・凍結・完了宣言ではない。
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
         'HorizontalBar.Middle.AlignToGrid(); ')
TOK = 'tokens { val W = 800.funits; const C = 5; } '


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def expect(name, src, codes):
    r = fullpath.compile_source(src)
    fatal = [c for c in codes if not c.startswith('TH2')]
    ok = r.codes == codes and bool(r.font_bytes) == (not fatal)
    check(name, ok, f"({r.codes} want={codes})")
    return r


def glyph(body, prefix=TOK):
    return prefix + f'glyph("A") {{ {ALIGN}{body} }}'


def fn(body, prefix=TOK):
    return (prefix + 'fpgm { fn f(a: px) { } fn g() { ' + body
            + ' } } ' + f'glyph("A") {{ {ALIGN} }}')


def main() -> int:
    # --- 素通りだった未宣言 Tokens.<name> (未使用 fn) => TH005 ---
    for name, src in (
            ('fn val x=Tokens.zz;', fn('val x = Tokens.zz;')),
            ('fn val x: px=Tokens.zz;',
             fn('val x: px = Tokens.zz;')),
            ('fn val x=Tokens.zz+1.px;',
             fn('val x = Tokens.zz + 1.px;')),
            ('fn f(Tokens.zz);', fn('f(Tokens.zz);')),
            ('fn if (Tokens.zz>0.px)',
             fn('if (Tokens.zz > 0.px) { }')),
            ('fn return Tokens.zz;',
             TOK + 'fpgm { fn g() -> px { return Tokens.zz; } } '
             f'glyph("A") {{ {ALIGN} }}'),
            ('fn val x=Tokens.zz.Foo;',
             fn('val x = Tokens.zz.Foo;')),
            ('fn val x=Tokens.zz.Width;',
             fn('val x = Tokens.zz.Width;')),
            ('fn val x=Tokens.zz.AlignToGrid();',
             fn('val x = Tokens.zz.AlignToGrid();')),
            ('fn val x=Tokens.zz();', fn('val x = Tokens.zz();')),
            ('fn val x=Tokens.zz[0];', fn('val x = Tokens.zz[0];')),
            ('fn val x=(Tokens.zz);', fn('val x = (Tokens.zz);')),
            ('fn for内 val x=Tokens.zz;',
             fn('for (var i: int = 0; i < 1; i += 1) '
                '{ val x = Tokens.zz; }')),
            ('tokensなし fn val x=Tokens.W;',
             fn('val x = Tokens.W;', '')),
            ('tokensなし fn val x: px=Tokens.zz;',
             fn('val x: px = Tokens.zz;', '')),
            ('tokensなし fn return Tokens.zz;',
             'fpgm { fn g() -> px { return Tokens.zz; } } '
             f'glyph("A") {{ {ALIGN} }}')):
        expect(f'診断是正 {name} => TH005', src, ['TH005'])

    # --- 素通り/TH004化けだった宣言済みトークン後置 => TH065/66 ---
    for name, src, code in (
            ('fn val x=Tokens.W();', fn('val x = Tokens.W();'),
             'TH065'),
            ('fn val x=Tokens.W[0];', fn('val x = Tokens.W[0];'),
             'TH066'),
            ('fn val x=Tokens.C();', fn('val x = Tokens.C();'),
             'TH065'),
            ('fn val x=Tokens.C[0];', fn('val x = Tokens.C[0];'),
             'TH066'),
            ('fn val x=Tokens.W().Foo;',
             fn('val x = Tokens.W().Foo;'), 'TH065'),
            ('fn val x=Tokens.W()[0];',
             fn('val x = Tokens.W()[0];'), 'TH065'),
            ('fn val x=Tokens.W[0].Foo;',
             fn('val x = Tokens.W[0].Foo;'), 'TH066'),
            ('fn f(Tokens.W());', fn('f(Tokens.W());'), 'TH065'),
            ('fn while内 val x=Tokens.W();',
             fn('while (false) { val x = Tokens.W(); }'),
             'TH065'),
            ('glyph val x=Tokens.W(); (旧TH004)',
             glyph('val x = Tokens.W();'), 'TH065'),
            ('glyph val x=Tokens.W[0]; (旧TH004)',
             glyph('val x = Tokens.W[0];'), 'TH066'),
            ('glyph val x=Tokens.C(); (旧TH004)',
             glyph('val x = Tokens.C();'), 'TH065')):
        expect(f'診断是正 {name} => {code}', src, [code])

    # --- 既存エラー優先・文脈優先は不変 ---
    for name, src, code in (
            ('fn Tokens.W(); 文形', fn('Tokens.W();'), 'TH027'),
            ('glyph Tokens.W(); 文形', glyph('Tokens.W();'),
             'TH027'),
            ('fn Tokens.zz; 文形', fn('Tokens.zz;'), 'TH027'),
            ('glyph Tokens.zz; 文形', glyph('Tokens.zz;'),
             'TH005'),
            ('glyph Tokens.zz.AlignToGrid();',
             glyph('Tokens.zz.AlignToGrid();'), 'TH014'),
            ('fn Tokens.zz.AlignToGrid();',
             fn('Tokens.zz.AlignToGrid();'), 'TH022'),
            ('compute Tokens.zz.AlignToGrid();',
             glyph('compute { Tokens.zz.AlignToGrid(); }'),
             'TH056'),
            ('複合 Tokens.zz.AlignToGrid();',
             TOK + f'glyph("B") {{ {ALIGN} }} glyph("A") '
             '{ compose("B" @(0,0)); '
             'Tokens.zz.AlignToGrid(); }', 'TH032'),
            ('fn val x=Tokens.W.Foo;',
             fn('val x = Tokens.W.Foo;'), 'TH059'),
            ('glyph val x=(Tokens.W)();',
             glyph('val x = (Tokens.W)();'), 'TH065'),
            ('glyph val x=(Tokens.W)[0];',
             glyph('val x = (Tokens.W)[0];'), 'TH066'),
            ('glyph ConstrainTo(Tokens.zz)',
             glyph('VerticalPair.Leftmost.Width'
                   '.ConstrainTo(Tokens.zz);'), 'TH005'),
            ('glyph val t: TokenRef=Tokens.zz;',
             glyph('val t: TokenRef = Tokens.zz;'), 'TH005'),
            ('tokens内前方参照',
             'tokens { val A = Tokens.B; val B = 1.funits; } '
             f'glyph("A") {{ {ALIGN} }}', 'TH005'),
            ('メンバー参照 Align.Foo; (残FAIL振分け)',
             glyph('Baseline.AlignToGrid().Foo;'), 'TH027')):
        expect(f'優先 {name} => {code}', src, [code])

    # 未使用 raw_pt 束縛は既存期待どおり受理維持 (残FAIL裁定)
    r = fullpath.compile_source(
        glyph('compute { val p = raw_pt(0); }', ''))
    check('優先 未使用raw_pt束縛 (残FAIL裁定) => 受理維持',
          r.codes == [] and bool(r.font_bytes), f"({r.codes})")

    # --- 正常近傍の受理とバイト不変 ---
    for name, src, want in (
            ('align', glyph('', ''), '9d2643200f39f2b7'),
            ('tok fn val x: px=Tokens.W',
             fn('val x: px = Tokens.W;'), '7387261af72cc611'),
            ('tok glyph val x: px=Tokens.W',
             glyph('val x: px = Tokens.W;'),
             '774fb07c38fc507c'),
            ('tok const fn val y=Tokens.C+1',
             fn('val y = Tokens.C + 1;'), '7387261af72cc611'),
            ('tok fn return Tokens.W 呼出あり',
             TOK + 'fpgm { fn g() -> px { return Tokens.W; } } '
             f'glyph("A") {{ {ALIGN}val x: px = g(); }}',
             '9fbb1f847c8261c2'),
            ('glyph val t: TokenRef=Tokens.W',
             glyph('val t: TokenRef = Tokens.W;'),
             '7387261af72cc611')):
        r = expect(f'バイト不変 {name}', src, [])
        got = hashlib.sha256(r.font_bytes or b'').hexdigest()[:16]
        check(f'バイト不変 {name} hash', got == want,
              f'({got} want={want})')

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f'{passed}/{len(RESULTS)} PASS')
    return 0 if passed == len(RESULTS) else 1


if __name__ == '__main__':
    sys.exit(main())
