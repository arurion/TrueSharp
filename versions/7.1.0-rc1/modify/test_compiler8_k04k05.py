#!/usr/bin/env python3
"""compiler8 C: K05 必須大域書込み/必須戻り値の選言制約と
K04 抽出入力検証。

K05: 全経路で最終値が定まる大域書込み (算術値 g=p*q、枝違い
g=p/g=q、定数条件の片枝) と複数 return の値違いを、最終値
端点を含む可能性集合の和集合として呼出側へ伝播する。
片枝のみ・上書き・ループ内書込みは呼出前値との選言として
compiler10 で追跡するようになったため、本スイートのガードは
呼出前値で整合する形の受理として残る。raw 本体は対象外
(残FAILとして明示)。局所算術結果経由・推移的書込みも
compiler10 で閉じたため TH104 期待へ追随した。
prep_call 生値境界へは注釈剪定で初めて一意化した端点型だけ
伝播し、cast 結果等の本体推論は漏らさない。

K04: 公開抽出APIの輪郭入力形式 (整数座標・点形式) を検証し、
float/Fraction/文字列座標等を生の TypeError や float 丸めで
なく TH070 で止める。形式が正しい入力の結果は不変であり、
平行移動・整数倍拡大に対する抽出不変性も固定する。

失敗は FAIL 明示・非0終了。
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent
                       / "kit" / "patched"))
import extraction as ex           # noqa: E402
import generate as gen            # noqa: E402
import modify_proto as mp         # noqa: E402

DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT = mp.open_input(DEJAVU)
RESULTS: list[tuple[str, bool, str]] = []

OPS = [("align", ("stem", "Leftmost")), ("align", ("edge", "Baseline"))]
COND = ('bin', '>', ('ppem',), ('lit', 8, 'int'))
PX = ('lit', 64, 'px')
FU = ('lit', 10, 'funits')
INT = ('lit', 3, 'int')
V = lambda n: ('var', n)                       # noqa: E731
D = lambda n, e: ('decl', n, e)                # noqa: E731
A = lambda n, e: ('assign', n, e)              # noqa: E731
BIN = lambda op, a, b: ('bin', op, a, b)       # noqa: E731
D0 = lambda n: D(n, ('lit', 0))                # noqa: E731
USE_PX = lambda n: D('z_' + n, BIN('+', V(n), ('rcvt', 0)))  # noqa: E731
USE_FU = lambda n: D('w_' + n, BIN('+', V(n), FU))           # noqa: E731
USE_INT = lambda n: D('a_' + n, BIN('+', V(n), INT))         # noqa: E731


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def base(**kw) -> gen.Program:
    p = gen.Program(glyphs=[gen.GlyphProgram(0x48, ops=list(OPS))],
                    cvt=[200])
    for k, v in kw.items():
        setattr(p, k, v)
    return p


def glyph(stmts, cp=0x48):
    return gen.GlyphProgram(cp, ops=list(OPS), scalar_stmts=stmts)


def expect_error(name: str, code: str, prog) -> None:
    try:
        gen.generate_payload(FONT, mp.ModifyConfig(), prog)
    except mp.ModifyError as e:
        check(name, e.code == code, f"({e.code}: {e.message})")
    except Exception as e:  # noqa: BLE001
        check(name, False, f"(想定外例外 {type(e).__name__}: {e})")
    else:
        check(name, False, "(エラーにならなかった)")


def expect_ok(name: str, prog) -> None:
    try:
        gen.generate_payload(FONT, mp.ModifyConfig(), prog)
    except Exception as e:  # noqa: BLE001
        check(name, False, f"(例外 {type(e).__name__}: {e})")
    else:
        check(name, True)


def fn_g(body, args, use=USE_PX, prep=None):
    """g へ書く関数 f(p,q) を呼び、g を使う Program。"""
    return base(prep_stmts=prep if prep is not None else [D0('g')],
                functions={'f': {'params': ['p', 'q'], 'body': body}},
                glyphs=[glyph([('exprpop', ('call', 'f', args)),
                               use('g')])])


def main() -> int:
    # --- K05: 算術値の大域書込み (全経路で最終値が定まる) ---
    mul_write = [A('g', BIN('*', V('p'), V('q'))), ('returnvoid',)]
    expect_error("算術書込み: g=p*q, f(funits,int)・g px",
                 "TH104", fn_g(mul_write, [FU, INT]))
    expect_ok("算術書込みガード: g=p*q, f(px,int)・g px は受理",
              fn_g(mul_write, [PX, INT]))
    expect_ok("算術書込みガード: g=p*q, f(funits,int)・g funits",
              fn_g(mul_write, [FU, INT], use=USE_FU))
    expect_error("算術書込み: if/else 両枝 g=p*q",
                 "TH104",
                 fn_g([('if', COND,
                        [A('g', BIN('*', V('p'), V('q')))],
                        [A('g', BIN('*', V('p'), V('q')))]),
                       ('returnvoid',)], [FU, INT]))
    expect_error("算術書込み: g=p/q, f(funits,funits)・g px (int)",
                 "TH104",
                 fn_g([A('g', BIN('/', V('p'), V('q'))),
                       ('returnvoid',)], [FU, FU]))
    expect_error("算術書込み: 入れ子 g=(p*q)*q, f(funits,int)",
                 "TH104",
                 fn_g([A('g', BIN('*', BIN('*', V('p'), V('q')),
                                  V('q'))),
                       ('returnvoid',)], [FU, INT]))
    expect_error("算術書込み: 局所コピー x=p; g=x*q",
                 "TH104",
                 fn_g([D('x', V('p')),
                       A('g', BIN('*', V('x'), V('q'))),
                       ('returnvoid',)], [FU, INT]))
    expect_error("算術書込み: g=p*g2 (書かない大域が端点)",
                 "TH104",
                 base(prep_stmts=[D0('g'), D0('g2')],
                      functions={'f': {'params': ['p'], 'body': [
                          A('g', BIN('*', V('p'), V('g2'))),
                          ('returnvoid',)]}},
                      glyphs=[glyph([
                          ('exprpop', ('call', 'f', [FU])),
                          USE_INT('g2'), USE_PX('g')])]))
    expect_error("算術書込み: twrite gt=p*q・gt px 使用",
                 "TH104",
                 base(prep_stmts=[('tape', 'gt', 4)],
                      functions={'f': {'params': ['p', 'q'],
                                       'body': [
                                           ('twrite', 'gt',
                                            ('lit', 0),
                                            BIN('*', V('p'),
                                                V('q'))),
                                           ('returnvoid',)]}},
                      glyphs=[glyph([
                          ('exprpop', ('call', 'f', [FU, INT])),
                          D('z', BIN('+',
                                     ('tread', 'gt', ('lit', 0)),
                                     ('rcvt', 0)))])]))
    expect_error("書込み値型: g=p<q は bool、g px 使用",
                 "TH104",
                 fn_g([A('g', BIN('<', V('p'), V('q'))),
                       ('returnvoid',)], [FU, FU]))
    expect_error("書込み値型: g=p&q は int、g px 使用",
                 "TH104",
                 fn_g([A('g', BIN('&', V('p'), V('q'))),
                       ('returnvoid',)], [INT, INT]))

    # --- K05: 枝違い・定数条件の条件付き大域書込み ---
    expect_error("枝違い書込み: g=p/g=q, f(funits,funits)・g px",
                 "TH104",
                 fn_g([('if', COND, [A('g', V('p'))],
                        [A('g', V('q'))]),
                       ('returnvoid',)], [FU, FU]))
    expect_error("枝違い書込み: g=p*q/g=p, f(funits,int)・g px",
                 "TH104",
                 fn_g([('if', COND,
                        [A('g', BIN('*', V('p'), V('q')))],
                        [A('g', V('p'))]),
                       ('returnvoid',)], [FU, INT]))
    expect_ok("枝違いガード: g=p/g=rcvt, f(funits)・g px は受理",
              fn_g([('if', COND, [A('g', V('p'))],
                     [A('g', ('rcvt', 0))]),
                    ('returnvoid',)], [FU, INT]))
    expect_error("定数条件: if true g=p (片枝でも必須)",
                 "TH104",
                 fn_g([('if', ('lit', 1, 'bool'), [A('g', V('p'))],
                        None),
                       ('returnvoid',)], [FU, INT]))
    expect_error("定数条件: if false は else 枝 g=q が必須",
                 "TH104",
                 fn_g([('if', ('lit', 0, 'bool'), [A('g', V('p'))],
                        [A('g', V('q'))]),
                       ('returnvoid',)], [PX, FU]))
    expect_ok("定数条件ガード: if false g=p else g=rcvt は受理",
              fn_g([('if', ('lit', 0, 'bool'), [A('g', V('p'))],
                     [A('g', ('rcvt', 0))]),
                    ('returnvoid',)], [FU, INT]))

    # --- K05: 互換ガード (最終値が保証されない形は従来どおり) ---
    expect_ok("ガード: 片枝のみ g=p は関係を作らない",
              fn_g([('if', COND, [A('g', V('p'))], None),
                    ('returnvoid',)], [FU, INT]))
    expect_ok("ガード: g=p*q 後の上書き g=rcvt は関係を作らない",
              fn_g([A('g', BIN('*', V('p'), V('q'))),
                    A('g', ('rcvt', 0)), ('returnvoid',)],
                   [FU, INT]))
    expect_ok("ガード: ループ内 g=p は関係を作らない",
              fn_g([('while', COND, [A('g', V('p')), ('break',)]),
                    ('returnvoid',)], [FU, INT]))
    expect_ok("ガード: 書込み前 return 経路は関係を作らない",
              fn_g([('if', COND, [('returnvoid',)],
                     [A('g', V('p'))]),
                    ('returnvoid',)], [FU, INT]))

    # --- K05: 複数 return の値違い ---
    multi = {'f': {'params': ['p', 'q'], 'body': [
        ('if', COND, [('return', BIN('*', V('p'), V('q')))],
         [('return', V('p'))])]}}
    expect_error("複数return: p*q/p, f(funits,int)・x px",
                 "TH104",
                 base(functions=multi,
                      prep_stmts=[D('x', ('call', 'f', [FU, INT])),
                                  USE_PX('x')]))
    expect_ok("複数returnガード: p*q/p, f(px,int)・x px は受理",
              base(functions=multi,
                   prep_stmts=[D('x', ('call', 'f', [PX, INT])),
                               USE_PX('x')]))
    expect_error("複数return: p/q 値違い, f(funits,funits)・x px",
                 "TH104",
                 base(functions={'f': {'params': ['p', 'q'],
                                       'body': [
                                           ('if', COND,
                                            [('return', V('p'))],
                                            [('return', V('q'))])]}},
                      prep_stmts=[D('x', ('call', 'f', [FU, FU])),
                                  USE_PX('x')]))

    # --- K05: prep_call 生値境界への漏れ防止 ---
    expect_ok("prep_callガード: 注釈 bool 仮引数・cast int 戻り CVT",
              base(functions={'f': {
                  'params': ['p'], 'param_types': ['bool'],
                  'body': [('return',
                            ('cast2', 'int', V('p'), 'bool'))]}},
                  prep_call=('f', [1], 0)))
    expect_ok("prep_callガード: 注釈なし g=p*q 生値",
              base(prep_stmts=[D0('g')],
                   functions={'f': {'params': ['p', 'q'],
                                    'body': mul_write}},
                   prep_call=('f', [10, 10], None)))

    # --- K05: 残FAIL の明示 (意図的受理) ---
    # compiler10 で閉じたため TH104 期待へ追随 (分母不変)。
    expect_error("局所算術結果 x=p*q; g=x (compiler10)",
                 "TH104",
                 fn_g([D('x', BIN('*', V('p'), V('q'))),
                       A('g', V('x')), ('returnvoid',)],
                      [FU, INT]))
    expect_error("推移的書込み h(p,q){f(p,q)} (compiler10)",
                 "TH104",
              base(prep_stmts=[D0('g')],
                   functions={
                       'f': {'params': ['p', 'q'], 'body': mul_write},
                       'h': {'params': ['p', 'q'], 'body': [
                           ('exprpop',
                            ('call', 'f', [V('p'), V('q')])),
                           ('returnvoid',)]}},
                   glyphs=[glyph([
                       ('exprpop', ('call', 'h', [FU, INT])),
                       USE_PX('g')])]))
    # compiler23: WS[] 無し raw (SVTCA) は書込み無しと証明
    # できるため追跡対象になり、旧残FAIL期待を TH104 期待へ
    # 改める (分母不変)。WS[] 入り raw は残FAILのまま。
    expect_error("raw本体の必須書込み (compiler23で追跡)",
                 "TH104",
              fn_g([('raw', b'\x00'),
                    A('g', BIN('*', V('p'), V('q'))),
                    ('returnvoid',)], [FU, INT]))

    # --- K04: 抽出入力検証 ---
    rect = [[(0, 0, 1), (100, 0, 1), (100, 700, 1), (0, 700, 1)]]

    def code_of(fn):
        try:
            fn()
        except ex.ExtractionError as e:
            return e.code
        except Exception as e:  # noqa: BLE001
            return type(e).__name__
        return None

    from fractions import Fraction
    bad_cases = [
        ("float座標", lambda: ex.extract_stems(
            [[(0.5, 0, 1), (100, 0, 1), (100, 700, 1),
              (0, 700, 1)]])),
        ("Fraction座標", lambda: ex.extract_stems(
            [[(Fraction(1, 2), 0, 1), (100, 0, 1), (100, 700, 1),
              (0, 700, 1)]])),
        ("文字列座標", lambda: ex.sel_pair(
            [[('0', 0, 1), (100, 0, 1), (100, 700, 1),
              (0, 700, 1)]], 'Leftmost')),
        ("bool座標", lambda: ex.extract_bars(
            [[(True, 0, 1), (100, 0, 1), (100, 700, 1),
              (0, 700, 1)]])),
        ("不正on-curveフラグ", lambda: ex.baseline_cap_pts(
            [[(0, 0, 2), (100, 0, 1), (100, 700, 1),
              (0, 700, 1)]], 'Baseline')),
        ("点形式崩れ", lambda: ex.curve_extreme(
            [[(0, 0, 1, 9), (100, 0, 1), (100, 700, 1),
              (0, 700, 1)]], 0, 'Top')),
        ("contours非リスト", lambda: ex.extract_stems(None)),
        ("輪郭非リスト", lambda: ex.extreme([42], 0, 'Top')),
    ]
    for label, fn in bad_cases:
        check(f"K04入力検証: {label} は TH070",
              code_of(fn) == 'TH070', f"({code_of(fn)})")
    check("K04入力検証: 整数座標の矩形は従来どおり抽出",
          len(ex.extract_stems(rect)) == 1
          and len(ex.extract_bars(rect)) == 1)
    check("K04入力検証: 2要素点・boolフラグは受理",
          len(ex.extract_stems(
              [[(0, 0), (100, 0), (100, 700), (0, 700)]])) == 1
          and len(ex.extract_stems(
              [[(0, 0, True), (100, 0, True), (100, 700, True),
                (0, 700, True)]])) == 1)

    # --- K04: 平行移動・整数倍拡大の不変性 (厳密値) ---
    def pair_sig(contours):
        def pairs(fn):
            return tuple(sorted(
                tuple(sorted((e['coord'], e['lo'], e['hi'])
                             for e in p))
                for p in fn(contours)))
        return pairs(ex.extract_stems), pairs(ex.extract_bars)

    shape = [[(0, 0, 1), (120, 0, 1), (120, 300, 1), (300, 300, 1),
              (300, 420, 1), (120, 420, 1), (120, 700, 1),
              (0, 700, 1)],
             [(400, 100, 1), (520, 100, 0), (520, 600, 1),
              (400, 600, 0)]]
    base_sig = pair_sig(shape)
    moved = [[(x + 137, y - 59, f) for x, y, f in c]
             for c in shape]
    moved_sig = pair_sig(moved)
    expect_moved = (
        tuple(sorted(tuple(sorted(
            (co + 137, lo - 59, hi - 59) for co, lo, hi in p))
            for p in base_sig[0])),
        tuple(sorted(tuple(sorted(
            (co - 59, lo + 137, hi + 137) for co, lo, hi in p))
            for p in base_sig[1])))
    check("K04不変性: 平行移動で抽出対が平行移動する",
          moved_sig == expect_moved)
    scaled = [[(x * 3, y * 3, f) for x, y, f in c] for c in shape]
    expect_scaled = tuple(
        tuple(sorted(tuple(sorted(
            (co * 3, lo * 3, hi * 3) for co, lo, hi in p))
            for p in axis))
        for axis in base_sig)
    check("K04不変性: 3倍拡大で抽出対が3倍になる",
          pair_sig(scaled) == expect_scaled)

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
