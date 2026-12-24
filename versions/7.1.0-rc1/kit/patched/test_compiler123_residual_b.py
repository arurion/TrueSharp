#!/usr/bin/env python3
"""compiler123 系統B: メンバー参照形の振分け近傍の素通り受理。

テーマ (compiler122残FAIL): メンバー参照形の振分け、未使用
raw_pt束縛自体の権限要否、plain350/358文面重なりのうち、
メンバー参照形を選んだ。近傍実測で安全側でない形が見つかった:
未使用 fn 本体の文 fv().Foo; / fv()[0]; / fv()(); が受理され
裸の呼出と同一バイトで生成されていた (glyph/compute/prep では
TH004、括弧形 (fv()).Foo; は TH027、Baseline.AlignToGrid().Foo;
も TH027)。同じくスカラー結果への後置呼出・添字
(val x = my_fn()(); / my_fn()[0]; / 1(); / (1)[0]; 等) も
未使用 fn 本体では受理され、glyph では TH004 に化けていた。

根は2つ。type_stage の式文検査が「関数名 + '('」で始まる文を
後続によらず合法な呼出文として免除し、_infer が void 結果への
メンバー/添字継続を診断なしに消費していたこと (文形は
geometry_type_stage が診断する前提だったが、同段はグリフ本体
しか走査しない)。もう1つは _infer の primary がスカラー結果
への '(' / '[' 継続を消費せず、呼出側が残りを黙って落として
いたこと。

是正: kit/patched/fullpath.py のみ、新規診断コードなし。
- void 関数呼出文に後置継続 (.member / [index] / (call)) が
  続く場合は ExprStmt (5.1) の合法形でないため既存 TH027
  (括弧形・幾何 void メンバー参照と一致)。継続内部で既に
  診断済み (幾何メソッド TH022/TH014、引数個数 TH016、
  名前 TH010) の場合はそのコードを維持する。
- スカラー結果への呼出継続は TH065: NotCallable (5.5.3)、
  添字継続は TH066: NotIndexable (3.3)。Tokens.W()/W[0] の
  既存 TH104、スカラーメンバー TH059、void 値使用 TH104/
  TH107、when腕 TH014 は不変。
正常入力の生成バイトは不変。

残FAIL境界 (本是正の対象外): Baseline.AlignToGrid().Foo; の
TH027 とセレクタ .Foo の TH014 の振分け自体、plain350/358 の
文面重なり、未使用 raw_pt 束縛自体の権限要否は従来どおり。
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
FN = ('fpgm { fn fv() { } fn my_fn() -> int { return 3; } '
      'fn fvi(a: int) { } } ')


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def expect(name, src, codes):
    r = fullpath.compile_source(src)
    fatal = [c for c in codes if not c.startswith('TH2')]
    ok = r.codes == codes and bool(r.font_bytes) == (not fatal)
    check(name, ok, f"({r.codes} want={codes})")
    return r


def glyph(body, prefix=FN):
    return prefix + f'glyph("A") {{ {body} }}'


def fn(body):
    return ('fpgm { fn fv() { } fn my_fn() -> int { return 3; } '
            'fn fvi(a: int) { } fn g() { ' + body + ' } } '
            f'glyph("A") {{ {ALIGN} }}')


def main() -> int:
    # --- 素通りだった void 呼出文の後置継続 => TH027 ---
    for name, src in (
            ('fn fv().Foo;', fn('fv().Foo;')),
            ('fn fv().Foo();', fn('fv().Foo();')),
            ('fn fv().Foo.Bar;', fn('fv().Foo.Bar;')),
            ('fn fv().length;', fn('fv().length;')),
            ('fn fv()[0];', fn('fv()[0];')),
            ('fn fv()[0]();', fn('fv()[0]();')),
            ('fn fv()();', fn('fv()();')),
            ('fn fv().AlignToGrid; (呼出なし)',
             fn('fv().AlignToGrid;')),
            ('fn if内 fv().Foo;',
             fn('if (true) { fv().Foo; }')),
            ('fn while内 fv().Foo;',
             fn('while (false) { fv().Foo; }')),
            ('fn fv().Foo; 呼出あり',
             'fpgm { fn fv() { } fn g() { fv().Foo; } } '
             + glyph(ALIGN + 'g();', '')),
            ('glyph fv().Foo; (旧TH004)',
             glyph(ALIGN + 'fv().Foo;')),
            ('glyph fv()(); (旧TH004)',
             glyph(ALIGN + 'fv()();')),
            ('compute fv().Foo;',
             glyph(ALIGN + 'compute { fv().Foo; }')),
            ('prep fv().Foo;',
             FN + f'prep {{ fv().Foo; }} glyph("A") '
                  f'{{ {ALIGN} }}'),
            ('for更新 fv().Foo',
             glyph(ALIGN + 'compute { for (var i: int = 0; '
                           'i < 1; fv().Foo) { } }')),
            ('glyph fv()().AlignToGrid(); (旧受理)',
             glyph(ALIGN + 'fv()().AlignToGrid();'))):
        expect(f'診断是正 {name} => TH027', src, ['TH027'])

    # --- 素通りだったスカラー後置呼出/添字 => TH065/TH066 ---
    for name, src, code in (
            ('fn my_fn()();', fn('my_fn()();'), 'TH065'),
            ('fn my_fn()[0];', fn('my_fn()[0];'), 'TH066'),
            ('fn val x=my_fn()();',
             fn('val x = my_fn()();'), 'TH065'),
            ('fn val x: int=my_fn()[0];',
             fn('val x: int = my_fn()[0];'), 'TH066'),
            ('fn return my_fn()();',
             'fpgm { fn my_fn() -> int { return 3; } '
             'fn g() -> int { return my_fn()(); } } '
             f'glyph("A") {{ {ALIGN} }}', 'TH065'),
            ('fn fvi(my_fn()[0])',
             fn('fvi(my_fn()[0]);'), 'TH066'),
            ('fn val x=1();', fn('val x = 1();'), 'TH065'),
            ('fn val x=1[0];', fn('val x = 1[0];'), 'TH066'),
            ('fn val x=ppem();', fn('val x = ppem();'), 'TH065'),
            ('fn val x=(1)();', fn('val x = (1)();'), 'TH065'),
            ('fn val x=(my_fn())[0];',
             fn('val x = (my_fn())[0];'), 'TH066'),
            ('fn val x=my_fn()()+1;',
             fn('val x = my_fn()() + 1;'), 'TH065'),
            ('glyph val x=my_fn()(); (旧TH004)',
             glyph(ALIGN + 'val x = my_fn()();'), 'TH065'),
            ('glyph my_fn()[0]; (旧TH004)',
             glyph(ALIGN + 'my_fn()[0];'), 'TH066')):
        expect(f'診断是正 {name} => {code}', src, [code])

    # --- 既存エラー優先・文脈優先は不変 ---
    for name, src, code in (
            ('fn fv().AlignToGrid();',
             fn('fv().AlignToGrid();'), 'TH022'),
            ('fn fv().ShiftX(1.px);',
             fn('fv().ShiftX(1.px);'), 'TH022'),
            ('glyph fv().AlignToGrid();',
             glyph(ALIGN + 'fv().AlignToGrid();'), 'TH014'),
            ('glyph fv().Foo.AlignToGrid();',
             glyph(ALIGN + 'fv().Foo.AlignToGrid();'), 'TH014'),
            ('fn fv(1).Foo;', fn('fv(1).Foo;'), 'TH016'),
            ('fn fv(zz).Foo;', fn('fv(zz).Foo;'), 'TH010'),
            ('fn fv().Foo(zz);', fn('fv().Foo(zz);'), 'TH010'),
            ('fn my_fn().Foo;', fn('my_fn().Foo;'), 'TH059'),
            ('fn val x=fv().Foo;',
             fn('val x = fv().Foo;'), 'TH104'),
            ('fn val x=fv()[0];',
             fn('val x = fv()[0];'), 'TH104'),
            ('fn if(fv().Foo)',
             fn('if (fv().Foo) { }'), 'TH107'),
            ('when fv().Foo;',
             glyph(ALIGN + 'when (ppem) { in 9..56 => '
                           'fv().Foo; }'), 'TH014'),
            ('when my_fn()();',
             glyph(ALIGN + 'when (ppem) { in 9..56 => '
                           'my_fn()(); }'), 'TH014'),
            ('Tokens.W() 値',
             'tokens { val W = 10.px; } '
             + glyph(ALIGN + 'val x = Tokens.W();'),
             'TH104'),
            ('メンバー参照 Align.Foo; (残FAIL振分け)',
             glyph(ALIGN + 'Baseline.AlignToGrid().Foo;'),
             'TH027'),
            ('未使用raw_pt束縛 (残FAIL裁定)',
             glyph(ALIGN + 'compute { val p = raw_pt(0); }',
                   ''), None)):
        if code is None:
            r = fullpath.compile_source(src)
            check(f'優先 {name} => 受理維持',
                  r.codes == [] and bool(r.font_bytes),
                  f"({r.codes})")
        else:
            expect(f'優先 {name} => {code}', src, [code])

    # --- 正常近傍の受理とバイト不変 ---
    for name, src, want in (
            ('align', glyph(ALIGN, ''), '9d2643200f39f2b7'),
            ('fn fv(); 未使用', fn('fv();'),
             '9d2643200f39f2b7'),
            ('glyph fv();', glyph(ALIGN + 'fv();'),
             'fcb4f59c5cbc001d'),
            ('fn val x=my_fn();', fn('val x = my_fn();'),
             '9d2643200f39f2b7'),
            ('glyph my_fn();', glyph(ALIGN + 'my_fn();'),
             'e32c8b0d6705e884'),
            ('tape要素',
             glyph(ALIGN + 'tape<int, 2> a; val x = a[0];',
                   ''), '2762bc70ffa2d294'),
            ('when shift',
             glyph(ALIGN + 'when (ppem) { in 9..56 => '
                           'VerticalPair.Leftmost.Inner'
                           '.ShiftX(0.5.px); }', ''),
             '3fd8f6b95c8d17da'),
            ('for更新 fv();',
             glyph(ALIGN + 'compute { for (var i: int = 0; '
                           'i < 1; fv()) { } }'),
             '22a7387adafcda99')):
        r = expect(f'バイト不変 {name}', src, [])
        got = hashlib.sha256(r.font_bytes or b'').hexdigest()[:16]
        check(f'バイト不変 {name} hash', got == want,
              f'({got} want={want})')

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f'{passed}/{len(RESULTS)} PASS')
    return 0 if passed == len(RESULTS) else 1


if __name__ == '__main__':
    sys.exit(main())
