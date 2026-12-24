#!/usr/bin/env python3
"""compiler109 系統B: vp.Outer[0] 値使用の素通り是正。

テーマ (compiler108 残FAIL候補): stab 例外左辺の TH004 化けと
vp.Outer[0] 値使用の素通り。stab 左辺は拒否方向の診断化け
である一方、vp.Outer[0] は受理されて生成まで届く安全側で
ない素通りだったため 1 テーマとして選んだ。仕様 3.3 節:
tape (および組み込み Contour) 以外の式へのインデックス
アクセスは TH066: NotIndexable。裸別名 e[0]・vp[0]・t[0] は
従来から TH066 だった。

実測 (是正前): val x = vp.Outer[0]; / var x: int・bool・px・
funits = vp.Outer[0]; / vp.Inner・Left・Right、hb.Top・
Bottom・Outer の添字、(vp.Outer)[0]・((vp.Outer))[0]・
(e)[0]・(vp)[0]・(t)[0]、vp.Outer[0][1]・[0].Width・
[0].Outer、添字 true・-1・1+1・my_fn()・arr[0]・1/0、
vp.Outer[0] + 1、==・< 比較、compute/unsafe 内が全て受理
され、生成バイトは添字なしの別名値と同一 (添字が黙って
落ちた)。根は _infer の幾何連鎖型付けがハンドル型を返して
後続の [添字] を消費せず、呼び出し側が残りを無視したこと。
定数文脈 (tape 長・arr 添字・cast) では TH044/TH104 に
化けていた (e[0] は 3.4.3 の内部エラー優先で TH066)。

是正: _infer の primary が、幾何/TokenRef 別名連鎖
(括弧付き含む) への後続添字を TH066 とし、添字と後続の
メンバー/添字/呼出連鎖を消費する。_const_eval も同じ形を
TH066 とする (内部エラー優先)。直接セレクタ連鎖
VerticalPair.Leftmost.Outer[0]・Baseline[0] の抽出 TH004、
不適合メンバー vp.Width[0] の TH014、未知ヘッド zz の
TH010、文脈禁止 prep/fn TH022・複合 TH032、裸文 TH027、
添字レシーバ呼出文 TH014、左辺 TH008、幾何型注釈宣言の
TH104 は従来どおり不変。新規診断コードなし。正常入力の
生成バイトは不変。旧期待追随なし。

残FAIL境界 (本是正の対象外): stab 例外左辺の非セレクタ
TH004 化け、plain350/358 文面重なり、不適合レシーバ呼出
同士の比較の振分け、幾何ヘッド tape 長 TH022 優先、大域
tape 前方 .length TH044 は従来どおり残FAIL。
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
TOK = 'tokens { val W = 800.funits; val H = 600.funits; } '
PRE = ('var x0: int = 1; tape<int, 4> arr; '
       'val vp = VerticalPair.Leftmost; '
       'val hb = HorizontalBar.Middle; '
       'val e: EdgeRef = VerticalPair.Leftmost.Outer; '
       'val t: TokenRef = Tokens.W; ')


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def expect(name, src, codes):
    r = fullpath.compile_source(src)
    ok = r.codes == codes and bool(r.font_bytes) == (not codes)
    check(name, ok, f"({r.codes} want={codes})")
    return r


def glyph(body):
    return FN + TOK + f'glyph("A") {{ {body} {ALIGN} }}'


def prep(body):
    return FN + TOK + f'prep {{ {body} }} glyph("A") {{ {ALIGN} }}'


def fnbody(body):
    return (TOK + 'fpgm { fn fv() { } '
            f'fn f() {{ {body} }} }} glyph("A") {{ {ALIGN} }}')


def comp(body):
    return (FN + TOK + f'glyph("B") {{ {ALIGN} }} glyph("A") '
            f'{{ compose("B" @(0, 0)); {body} }}')


def main() -> int:
    # --- 別名連鎖・括弧別名への添字: TH066 (是正前は受理) ---
    for expr in ('vp.Outer[0]', 'vp.Inner[1]', 'vp.Left[0]',
                 'vp.Right[0]', 'hb.Top[0]', 'hb.Bottom[0]',
                 'hb.Outer[0]', '(vp.Outer)[0]',
                 '((vp.Outer))[0]', '(e)[0]', '(vp)[0]',
                 '(t)[0]', 'vp.Outer[0][1]', 'vp.Outer[0].Width',
                 'vp.Outer[0].Outer', 'vp.Outer[true]',
                 'vp.Outer[-1]', 'vp.Outer[1 + 1]',
                 'vp.Outer[my_fn()]', 'vp.Outer[arr[0]]',
                 'vp.Outer[1 / 0]'):
        expect(f'val x = {expr}; TH066',
               glyph(PRE + f'val x = {expr};'), ['TH066'])
    for ann in ('int', 'bool', 'px', 'funits'):
        expect(f'var x: {ann} = vp.Outer[0]; TH066',
               glyph(PRE + f'var x: {ann} = vp.Outer[0];'),
               ['TH066'])

    # --- 値文脈の変種も TH066 (裸別名 e[0] と一致) ---
    for name, body in (
            ('+1', 'val x = vp.Outer[0] + 1;'),
            ('1+', 'val x = 1 + vp.Outer[0];'),
            ('==', 'val x = vp.Outer[0] == vp.Outer[0];'),
            ('<1', 'val x = vp.Outer[0] < 1;'),
            ('単項-', 'val x = -vp.Outer[0];'),
            ('if', 'if (vp.Outer[0]) { fv(); }'),
            ('if ==', 'if (vp.Outer[0] == 1) { fv(); }'),
            ('fvi引数', 'fvi(vp.Outer[0]);'),
            ('代入', 'var y: int = 1; y = vp.Outer[0];'),
            ('compute', 'compute { val x = vp.Outer[0]; }'),
            ('unsafe', 'unsafe { val x = vp.Outer[0]; }'),
            ('cast', 'val x = cast<int>(vp.Outer[0]);'),
            ('arr添字', 'val x = arr[vp.Outer[0]];'),
            ('tape長', 'tape<int, vp.Outer[0]> a2;'),
            ('tape長括弧', 'tape<int, (vp.Outer)[0]> a2;')):
        expect(f'{name} vp.Outer[0]; TH066',
               glyph(PRE + body), ['TH066'])

    # --- 優先順位・近傍の不変 ---
    for name, src, code in (
            ('prep 文脈禁止',
             prep('val vp = VerticalPair.Leftmost; '
                  'val x = vp.Outer[0];'), 'TH022'),
            ('fn 文脈禁止',
             fnbody('val vp = VerticalPair.Leftmost; '
                    'val x = vp.Outer[0];'), 'TH022'),
            ('複合 文脈禁止',
             comp('val vp = VerticalPair.Leftmost; '
                  'val x = vp.Outer[0];'), 'TH032'),
            ('未知添字 zz',
             glyph(PRE + 'val x = vp.Outer[zz];'), 'TH010'),
            ('不適合 vp.Width[0]',
             glyph(PRE + 'val x = vp.Width[0];'), 'TH014'),
            ('不適合 vp.Foo[0]',
             glyph(PRE + 'val x = vp.Foo[0];'), 'TH014'),
            ('不適合 e.Width[0]',
             glyph(PRE + 'val x = e.Width[0];'), 'TH014'),
            ('直接セレクタ Outer[0]',
             glyph(PRE + 'val x = '
                   'VerticalPair.Leftmost.Outer[0];'), 'TH004'),
            ('Baseline[0]',
             glyph(PRE + 'val x = Baseline[0];'), 'TH004'),
            ('(Baseline)[0]',
             glyph(PRE + 'val x = (Baseline)[0];'), 'TH004'),
            ('Tokens.W[0] (compiler124でTH004から是正)',
             glyph(PRE + 'val x = Tokens.W[0];'), 'TH066'),
            ('未知 zz.Outer[0]',
             glyph(PRE + 'val x = zz.Outer[0];'), 'TH010'),
            ('裸文 vp.Outer[0];',
             glyph(PRE + 'vp.Outer[0];'), 'TH027'),
            ('添字レシーバ呼出文',
             glyph(PRE + 'vp.Outer[0].AlignToGrid();'), 'TH014'),
            ('左辺 vp.Outer[0] = 1;',
             glyph(PRE + 'vp.Outer[0] = 1;'), 'TH008'),
            ('幾何型注釈宣言',
             glyph(PRE + 'var x: EdgeRef = vp.Outer[0];'),
             'TH104'),
            ('裸別名 e[0]',
             glyph(PRE + 'val x = e[0];'), 'TH066'),
            ('裸別名 vp[0]',
             glyph(PRE + 'val x = vp[0];'), 'TH066'),
            ('裸別名 t[0]',
             glyph(PRE + 'val x = t[0];'), 'TH066')):
        expect(f'不変 {name}; {code}', src, [code])

    # --- 正常近傍の受理 ---
    for name, src in (
            ('val x = vp.Outer;', glyph(PRE + 'val x = vp.Outer;')),
            ('val x = e;', glyph(PRE + 'val x = e;')),
            ('val x = arr[0];', glyph(PRE + 'val x = arr[0];')),
            ('val x = arr.length;',
             glyph(PRE + 'val x = arr.length;')),
            ('vp.AlignToGrid();',
             glyph(PRE + 'vp.AlignToGrid();')),
            ('(vp.Outer).AlignToGrid();',
             glyph(PRE + '(vp.Outer).AlignToGrid();')),
            ('prep fv();', prep('fv();'))):
        expect(f'正常 {name}; 受理', src, [])

    # --- 正常入力バイト不変 (是正前実測ハッシュ) ---
    for name, src, want in (
            ('Alignのみ', f'glyph("A") {{ {ALIGN} }}',
             '9d2643200f39f2b7'),
            ('val x = vp.Outer;',
             (FN + 'tokens { val W = 800.funits; } '
             'glyph("A") { val vp = VerticalPair.Leftmost; '
                   'val e: EdgeRef = VerticalPair.Leftmost.Outer; '
                   'tape<int, 4> arr; val x = vp.Outer; ' + ALIGN + ' }'),
             '3072ed54c8650886'),
            ('val x = arr[0];',
             (FN + 'tokens { val W = 800.funits; } '
             'glyph("A") { val vp = VerticalPair.Leftmost; '
                   'val e: EdgeRef = VerticalPair.Leftmost.Outer; '
                   'tape<int, 4> arr; val x = arr[0]; ' + ALIGN + ' }'),
             'cc6a143865ae31b1'),
            ('val x = arr.length;',
             (FN + 'tokens { val W = 800.funits; } '
             'glyph("A") { val vp = VerticalPair.Leftmost; '
                   'val e: EdgeRef = VerticalPair.Leftmost.Outer; '
                   'tape<int, 4> arr; val x = arr.length; ' + ALIGN + ' }'),
             '8e84d5fd0bb01e80')):
        r = expect(f'バイト不変 {name}', src, [])
        got = hashlib.sha256(r.font_bytes or b'').hexdigest()[:16]
        check(f'バイト不変 {name} hash', got == want,
              f'({got} want={want})')

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f'{passed}/{len(RESULTS)} PASS')
    return 0 if passed == len(RESULTS) else 1


if __name__ == '__main__':
    sys.exit(main())
