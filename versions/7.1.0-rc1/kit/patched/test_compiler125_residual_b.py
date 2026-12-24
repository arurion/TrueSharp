#!/usr/bin/env python3
"""compiler125 系統B: 括弧付き幾何別名の後置継続の素通り受理。

テーマ (compiler124残FAIL): メンバー参照形の振分け、
plain350/358文面重なり、未使用raw_pt束縛自体の権限要否の
うち、メンバー参照形を選んで近傍実測した。安全側でない形が
見つかった: 括弧付き幾何/TokenRef 別名への後置継続が値文脈で
受理され、継続が黙って落ちて別名宣言のみと同一バイトで生成
されていた (val x = (e)(); / (e).ShiftX(1.px); /
(vp).Width.ConstrainTo(Tokens.W); / (vp).Outer == (vp).Outer
等)。括弧なし形は TH065 (呼出) / TH104 (void 値使用) /
TH023 (幾何同士比較)。文形 (e).ShiftX(1.px); は正当な幾何
操作として生成されていた。

根は _infer の primary。幾何型の結果への後置継続のうち
添字 [ だけが compiler109 で TH066 として消費され、呼出 (
とメンバー . は未消費のままハンドル型が返っていた。

是正: kit/patched/fullpath.py のみ、新規診断コードなし。
別名ヘッド (直接セレクタ連鎖は抽出 TH004 のまま) について
- 呼出継続は TH065: NotCallable (5.5.3節)、
- 幾何メソッド呼出は void 部分式として型付けし、値文脈
  TH104・比較 TH023 (括弧なし形と一致。受信可否・文脈は
  幾何段階の TH014/TH056 のまま)、
- 非幾何メンバー呼出・不適合/中間/幅メンバーは TH014
  (3.2.1/3.6節)、
- 正当なメンバー連鎖 (vp).Outer は従来どおり受理。
文形・when腕・複合・直接セレクタの既存優先は不変。
正常入力の生成バイトは不変。

残FAIL境界 (本是正の対象外): メンバー参照形
Baseline.AlignToGrid().Foo; の TH027 とセレクタ .Foo の
TH014 の振分け自体、plain350/358 の文面重なり、未使用
raw_pt 束縛自体の権限要否、定数文脈 (tape 長等) の
スカラー後置形の TH001/TH044 化けと (e)() の TH044 は
従来どおり。GA・凍結・完了宣言ではない。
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
DECLS = ('val vp = VerticalPair.Leftmost; '
         'val e: EdgeRef = VerticalPair.Leftmost.Outer; '
         'val p = Contour[0].Extremes.Top; '
         'val t: TokenRef = Tokens.W; ')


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
    return prefix + f'glyph("A") {{ {ALIGN}{DECLS}{body} }}'


def main() -> int:
    # --- 素通りだった括弧付き別名呼出 => TH065 ---
    for name, src in (
            ('val x=(e)();', glyph('val x = (e)();')),
            ('val x=(vp)();', glyph('val x = (vp)();')),
            ('val x=(p)();', glyph('val x = (p)();')),
            ('val x=(t)();', glyph('val x = (t)();')),
            ('val x=(vp.Outer)();', glyph('val x = (vp.Outer)();')),
            ('val x=((e))();', glyph('val x = ((e))();')),
            ('val x=(e)(1);', glyph('val x = (e)(1);')),
            ('val x=(e)().Foo;', glyph('val x = (e)().Foo;')),
            ('val x=(e)()[0];', glyph('val x = (e)()[0];')),
            ('val x=(e)()();', glyph('val x = (e)()();')),
            ('val x: int=(e)();', glyph('val x: int = (e)();')),
            ('val x=(e)()+1;', glyph('val x = (e)() + 1;')),
            ('compute val x=(e)();',
             glyph('compute { val x = (e)(); }')),
            ('compute raw_pt別名 val x=(q)();',
             glyph('compute { val q = raw_pt(0); '
                   'val x = (q)(); }')),
            ('引数 f((e)());',
             'fpgm { fn f(a: int) { } } '
             + glyph('f((e)());')),
            ('条件 if ((e)())', glyph('if ((e)()) { }'))):
        expect(f'診断是正 {name} => TH065', src, ['TH065'])

    # --- 素通りだった幾何メソッド呼出の値使用 => TH104 ---
    for name, src in (
            ('val x=(e).AlignToGrid();',
             glyph('val x = (e).AlignToGrid();')),
            ('val x=(e).ShiftX(1.px);',
             glyph('val x = (e).ShiftX(1.px);')),
            ('val x=(e).ShiftY(1.px);',
             glyph('val x = (e).ShiftY(1.px);')),
            ('val x=(e).Touch();', glyph('val x = (e).Touch();')),
            ('val x=(vp).Outer.AlignToGrid();',
             glyph('val x = (vp).Outer.AlignToGrid();')),
            ('val x=(vp).Width.ConstrainTo(Tokens.W);',
             glyph('val x = (vp).Width.ConstrainTo(Tokens.W);')),
            ('val x=(p).ShiftX(1.px);',
             glyph('val x = (p).ShiftX(1.px);')),
            ('val x=((e)).AlignToGrid();',
             glyph('val x = ((e)).AlignToGrid();')),
            ('val x=(vp.Outer).ShiftX(1.px);',
             glyph('val x = (vp.Outer).ShiftX(1.px);')),
            ('compute val x=(e).ShiftX(1.px);',
             glyph('compute { val x = (e).ShiftX(1.px); }')),
            ('val x: int=(e).AlignToGrid();',
             glyph('val x: int = (e).AlignToGrid();'))):
        expect(f'診断是正 {name} => TH104', src, ['TH104'])

    # --- 素通りだった比較・非幾何メンバー => TH023/TH014 ---
    for name, src, code in (
            ('val x=(vp).Outer==(vp).Outer;',
             glyph('val x = (vp).Outer == (vp).Outer;'), 'TH023'),
            ('val x=(e).AlignToGrid()==(e).AlignToGrid();',
             glyph('val x = (e).AlignToGrid() '
                   '== (e).AlignToGrid();'), 'TH023'),
            ('val x=(e).ShiftX(1.px)==(e).ShiftX(1.px);',
             glyph('val x = (e).ShiftX(1.px) '
                   '== (e).ShiftX(1.px);'), 'TH023'),
            ('val x=(e).Foo();', glyph('val x = (e).Foo();'),
             'TH014'),
            ('compute val x=(e).Foo();',
             glyph('compute { val x = (e).Foo(); }'), 'TH014'),
            ('val x=(vp).Width;', glyph('val x = (vp).Width;'),
             'TH014'),
            ('val x=(e).AlignToGrid;',
             glyph('val x = (e).AlignToGrid;'), 'TH014')):
        expect(f'診断是正 {name} => {code}', src, [code])

    # --- 既存エラー優先・文脈優先は不変 ---
    for name, src, code in (
            ('文 (e).AlignToGrid(); 受理',
             glyph('(e).AlignToGrid();'), None),
            ('文 (e).ShiftX(1.px); 受理',
             glyph('(e).ShiftX(1.px);'), None),
            ('compute 文 e.ShiftX(1.px); 受理',
             glyph('compute { e.ShiftX(1.px); }'), None),
            ('compute val x=(e).AlignToGrid();',
             glyph('compute { val x = (e).AlignToGrid(); }'),
             'TH056'),
            ('val x=(t).AlignToGrid();',
             glyph('val x = (t).AlignToGrid();'), 'TH014'),
            ('val x=(e).Width.ConstrainTo(Tokens.W);',
             glyph('val x = (e).Width.ConstrainTo(Tokens.W);'),
             'TH014'),
            ('文 (vp).Width.ConstrainTo(Tokens.W);',
             glyph('(vp).Width.ConstrainTo(Tokens.W);'), 'TH068'),
            ('val x=(Baseline)(); 直接セレクタ',
             glyph('val x = (Baseline)();'), 'TH004'),
            ('val x=(VerticalPair.Leftmost)(); 直接',
             glyph('val x = (VerticalPair.Leftmost)();'), 'TH004'),
            ('文 (e)();', glyph('(e)();'), 'TH027'),
            ('when腕 (e)();',
             glyph('when (ppem) { in 9..56 => (e)(); }'),
             'TH014'),
            ('複合 val x=(e)();',
             TOK + f'glyph("B") {{ {ALIGN} }} glyph("A") '
             '{ compose("B" @(0,0)); ' + DECLS
             + 'val x = (e)(); }', 'TH032'),
            ('メンバー参照 Align.Foo; (残FAIL振分け)',
             glyph('Baseline.AlignToGrid().Foo;'), 'TH027'),
            ('tape長 (e)(); (compiler126でTH065へ是正)',
             glyph('tape<int, (e)()> u;'), 'TH065')):
        expect(f'優先 {name} => {code or "受理"}', src,
               [code] if code else [])

    # 未使用 raw_pt 束縛は既存期待どおり受理維持 (残FAIL裁定)
    r = fullpath.compile_source(
        glyph('compute { val q = raw_pt(0); }'))
    check('優先 未使用raw_pt束縛 (残FAIL裁定) => 受理維持',
          r.codes == [] and bool(r.font_bytes), f"({r.codes})")

    # --- 正常近傍の受理とバイト不変 ---
    for name, src, want in (
            ('align', f'glyph("A") {{ {ALIGN} }}',
             '9d2643200f39f2b7'),
            ('decls', glyph(''), '7387261af72cc611'),
            ('括弧align文', glyph('(e).AlignToGrid();'),
             '7387261af72cc611'),
            ('括弧shift文', glyph('(e).ShiftX(1.px);'),
             '3b902774694ced8a'),
            ('括弧outer束縛',
             glyph('val y: EdgeRef = (vp).Outer;'),
             '7387261af72cc611'),
            ('括弧e束縛', glyph('val y: EdgeRef = (e);'),
             '7387261af72cc611'),
            ('compute shift文',
             glyph('compute { e.ShiftX(1.px); }'),
             '3b902774694ced8a')):
        r = expect(f'バイト不変 {name}', src, [])
        got = hashlib.sha256(r.font_bytes or b'').hexdigest()[:16]
        check(f'バイト不変 {name} hash', got == want,
              f'({got} want={want})')

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f'{passed}/{len(RESULTS)} PASS')
    return 0 if passed == len(RESULTS) else 1


if __name__ == '__main__':
    sys.exit(main())
