#!/usr/bin/env python3
"""compiler100 系統B: 既存FAIL 2スイートの原因是正。

(1) test_fail11_group1 D06-canonical-peak (131/132):
`var b: int = 100 / ppem;` の resource peak 実測 7
(`%` は 8) に対し旧期待 6/7。仕様 5.2 の
opRelPeak(/)=4・(%)=5 から式単体の relPeak は
2+4=6 / 2+5=7 だが、スカラー宣言・代入の正規展開は
5.5.1(1) `PushConst32(slot_v); [RHS]; WS[];` で
宛先スロットを先積みし、ピークは
d_cur + max(w(slot_v), 1 + relPeak(RHS)) である
(変更履歴 7.0.0-rc54 で明記)。d_cur=0 では 7/8 が正で、
実装の会計・生成列 (スロット先積み) と一致する。
旧期待はスロット先積みを落としていたため、根拠を
コメントして 7/8 へ追随した (期待緩和ではなく
正規会計の訂正。TH102 境界は従来どおり厳しい側)。
本テストでは条件式内 (スロット先積みなし) の 6/7 と
宣言・代入・複合代入・prep の 7/8 を対で固定する。

(2) test_promotion_e10_c08 E10-modify-cast (27/29):
UPEM 変換行のうち飽和で最小値 -2147483648 になる行
(比較先リテラル `-2147483648.funits` /
`-33554432.000000.px`、入力 `-33554432.000000.px` 等)
が TH073 `lit 2147483648 は 32 ビット整数で
なければならない` で止まっていた。原因は cast では
なく、fullpath `_scalar_expr` が単項マイナス例外
(仕様 2.6.1: `-` 直後の内部値 2147483648 の
リテラルだけ最小値を表す。負数リテラルは単項演算子
としてパースされ定数畳み込みされる) を
`('un', '-', ('lit', 2147483648, 型))` のまま
Modify 向け typed AST へ出していたこと。Modify
Program 形式では lit は符号付き 32 ビット整数で
なければならないため、検証側が形式不正 TH073 と
した。是正は typed モードに限り `-` 直後の内部値
2147483648 リテラルを `('lit', -2147483648, 型)` へ
畳むことのみ。括弧形・二重マイナス・`+` 形・二項の
右辺形は畳まず、従来どおりソース診断 TH049 が
Modify 経路でも先行する。単体 (untyped) 生成列は
従来の `PCS(2147483648); NEG[]` のままバイト不変。

正常入力の生成バイト不変 (是正前実測ハッシュ)、
新規診断コードなし。GA・凍結・完了宣言ではない。
serif 系 TH067 の緩和なし。失敗は FAIL 明示・非0終了。
"""
from __future__ import annotations

import hashlib
import os
import sys
import tempfile
from pathlib import Path

_BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _BASE)
sys.path.insert(0, str(Path(_BASE).parent.parent / 'modify'))
os.chdir(_BASE)
import fullpath  # noqa: E402
from stage2_cases import RECT  # noqa: E402
import modify_proto as mp  # noqa: E402
import source as srcmod  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
ALIGN = ('VerticalPair.Leftmost.Outer.AlignToGrid(); '
         'HorizontalBar.Middle.Bottom.AlignToGrid();')
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
NOTO = '/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf'
M_ALIGN = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
           'Baseline.AlignToGrid(); %s }')
ASM_SHIFT = ('unsafe(AllowStackGlitch) { asm { PUSHB[1] 3, 64; '
             'SHPIX[]; } }')


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def glyph(body: str, prefix: str = "") -> str:
    return (f'{prefix}glyph("A") {{ compute {{ {body} }} '
            f'{ALIGN} }}')


def expect_peak(name, src, peak):
    r = fullpath.compile_source(src, {'A': RECT})
    check(name, r.codes == [] and r.resource['peak'] == peak,
          f"(codes={r.codes} peak={r.resource.get('peak')} "
          f"want={peak})")
    return r


def expect_codes(name, src, codes):
    r = fullpath.compile_source(src, {'A': RECT})
    check(name, r.codes == codes, f"({r.codes} want={codes})")
    return r


def main() -> int:
    # --- (1) D06 canonical peak: 式 relPeak とスロット先積み
    expect_peak('peak-var-div', glyph('var b: int = 100 / ppem;'), 7)
    expect_peak('peak-var-mod', glyph('var b: int = 100 % ppem;'), 8)
    expect_peak('peak-assign-div',
                glyph('var b: int = 0; b = 100 / ppem;'), 7)
    expect_peak('peak-compound-div',
                glyph('var b: int = 100; b /= ppem;'), 7)
    expect_peak('peak-compound-mod',
                glyph('var b: int = 100; b %= ppem;'), 8)
    expect_peak('peak-prep-var-div',
                f'prep {{ var b: int = 100 / ppem; }} '
                f'glyph("A") {{ {ALIGN} }}', 7)
    # 条件式内は宛先スロット先積みがなく式 relPeak そのまま
    expect_peak('peak-if-div',
                glyph('if (100 / ppem == 6) { }'), 6)
    expect_peak('peak-if-mod',
                glyph('if (100 % ppem == 6) { }'), 7)
    # 近傍: 葉・加算・乗算も宣言では +1 (relPeak 1/2/5)
    expect_peak('peak-var-ppem', glyph('var b: int = ppem;'), 2)
    expect_peak('peak-var-add', glyph('var b: int = 100 + ppem;'), 3)
    expect_peak('peak-var-mul', glyph('var b: int = 100 * ppem;'), 6)
    # TH102 境界: 入れ子加算 relPeak=k+1、宣言 peak=k+2
    for k, codes in [(254, []), (255, ['TH102'])]:
        expr = 'ppem'
        for _ in range(k):
            expr = f'(1 + {expr})'
        expect_codes(f'peak-boundary-k{k}',
                     glyph(f'var b: int = {expr};'), codes)

    # --- (2) 単体側の最小値リテラル診断は従来どおり
    for name, decl, codes in [
            ('lo-int', 'var x: int = -2147483648;', []),
            ('lo-funits', 'var x: funits = -2147483648.funits;', []),
            ('lo-frames', 'var x: frames = -2147483648.frames;', []),
            ('lo-px', 'var x: px = -33554432.0.px;', []),
            ('lo-hex', 'var x: int = -0x80000000;', []),
            ('lo-paren-inner', 'var x: int = (-2147483648);', []),
            ('lo-double-neg', 'var x: int = --2147483648;', ['TH049']),
            ('lo-paren', 'var x: int = -(2147483648);', ['TH049']),
            ('lo-plus', 'var x: int = +2147483648;', ['TH049']),
            ('lo-bare', 'var x: int = 2147483648;', ['TH049']),
            ('lo-binary-rhs', 'var x: int = 1 - 2147483648;',
             ['TH049'])]:
        expect_codes(f'standalone-{name}', glyph(decl), codes)

    # --- 正常入力バイト不変 (是正前実測、先頭16桁)
    for name, src, want in [
            ('align', f'glyph("A") {{ {ALIGN} }}',
             '304af7e3db5174d3'),
            ('div', glyph('var b: int = 100 / ppem;'),
             '7b0e6815a0b83125'),
            ('mod', glyph('var b: int = 100 % ppem;'),
             '9bf3d74f859c41e8'),
            ('neg-lo', glyph('var x: int = -2147483648;'),
             '48e4689e4f3d1f21'),
            ('neg-small',
             glyph('var x: int = -5; var y: funits = -5.funits; '
                   'var z: px = -1.5.px;'),
             '8a49de6612dac793'),
            ('cast',
             glyph('var inp: funits = 500.funits; '
                   'var res: px = cast<px>(inp);'),
             '5cc1d1fde5c2e6dd')]:
        r = fullpath.compile_source(src, {'A': RECT})
        digest = hashlib.sha256(
            r.bytecode['A'] + b'|' + r.prep_bytecode + b'|'
            + r.fpgm_bytecode).hexdigest()[:16]
        check(f'bytes-{name}',
              r.codes == [] and digest == want,
              f"({digest} want={want})")

    # --- (2) Modify 経路: 最小値リテラル各形が TH073 にならない
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        counter = [0]

        def modify_ok(name, font, cfg, src):
            counter[0] += 1
            try:
                g = srcmod.modify_source(
                    font, td / f'm{counter[0]}.ttf', cfg, src)
                check(name, True, f"(warnings={g.warnings})")
            except Exception as e:  # noqa: BLE001
                check(name, False, f"({e!r})")

        def modify_code(name, src, code):
            counter[0] += 1
            try:
                g = srcmod.modify_source(
                    DEJAVU, td / f'm{counter[0]}.ttf',
                    mp.ModifyConfig(), src)
                check(name, False,
                      f"(accepted warnings={g.warnings})")
            except Exception as e:  # noqa: BLE001
                check(name, getattr(e, 'code', None) == code,
                      f"({e!r} want={code})")

        replace = mp.ModifyConfig(
            components={'prep': 'replace',
                        'glyph_instr': 'replace'})
        # 本対象: 飽和最小値との比較・最小値入力 (E10 失敗行)
        modify_ok(
            'modify-cast-noto-neg-px', NOTO, replace, M_ALIGN % (
                'compute { var inp: funits = -1048576000.funits; '
                'var res: px = cast<px>(inp); '
                'if (res == -33554432.000000.px) '
                f'{{ {ASM_SHIFT} }} }}'))
        modify_ok(
            'modify-cast-noto-px-lo-input', NOTO, replace,
            M_ALIGN % (
                'compute { var inp: px = -33554432.000000.px; '
                'var res: funits = cast<funits>(inp); '
                'if (res == -512008.funits) '
                f'{{ {ASM_SHIFT} }} }}'))
        modify_ok(
            'modify-cast-dejavu-neg-px', DEJAVU,
            mp.ModifyConfig(), M_ALIGN % (
                'compute { var inp: int = -33554433; '
                'var res: px = cast<px>(inp); '
                'if (res == -33554432.000000.px) '
                f'{{ {ASM_SHIFT} }} }}'))
        # 各型・各文脈 (prep / fn 戻り・引数 / 比較 / cast 入力)
        for name, body in [
                ('decl-int', 'var x: int = -2147483648;'),
                ('decl-funits',
                 'var x: funits = -2147483648.funits;'),
                ('decl-frames',
                 'var x: frames = -2147483648.frames;'),
                ('decl-px', 'var x: px = -33554432.0.px;'),
                ('decl-hex', 'var x: int = -0x80000000;'),
                ('decl-space', 'var x: int = - 2147483648;'),
                ('decl-paren-inner',
                 'var x: int = (-2147483648);'),
                ('binary-plus',
                 'var x: int = 2147483647 + -2147483648;'),
                ('cast-input',
                 'var x: int = cast<int>(-2147483648.funits);'),
                ('compare',
                 'var x: int = ppem; '
                 'if (x == -2147483648) { }')]:
            modify_ok(f'modify-{name}', DEJAVU, mp.ModifyConfig(),
                      M_ALIGN % f'compute {{ {body} }}')
        modify_ok(
            'modify-prep-fn-lo', DEJAVU, mp.ModifyConfig(),
            'prep { var p: int = -2147483648; } '
            'fpgm { fn f(x: int) -> int { return -2147483648; } '
            'fn g() -> funits { return -2147483648.funits; } } '
            + M_ALIGN % ('compute { var i: int = f(-2147483648); '
                         'var j: funits = g(); }'))
        # 例外対象外は畳まず TH049 (TH073 に化けない)
        for name, expr in [
                ('double-neg', '--2147483648'),
                ('paren', '-(2147483648)'),
                ('plus', '+2147483648'),
                ('bare', '2147483648'),
                ('binary-rhs', '1 - 2147483648'),
                ('below-lo', '-2147483649')]:
            modify_code(
                f'modify-{name}-TH049',
                M_ALIGN % f'compute {{ var x: int = {expr}; }}',
                'TH049')

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"\n{passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == '__main__':
    sys.exit(main())
