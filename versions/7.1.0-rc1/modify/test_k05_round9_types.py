#!/usr/bin/env python3
"""K05 round9: 大域スロット介在の文脈跨ぎ等式と、型保存でない
乗除剰余経由の遅延算術制約。

後方互換・誤拒否なしをプローブで裏付けた安全範囲だけを縮小:
- 乗除剰余の型可能性集合を遅延制約として保持し、後から確定
  した結果・オペランド型で剪定して一意に定まるスロットを
  絞り込む (選言のまま残る場合は決め付けない)。
- 大域を書かない関数の戻り値・仮引数・大域同士の型等式、
  無条件最終書込みで大域へ入る仮引数由来値の型等式を
  呼出側へ伝播する。
- prep 外で書かれない大域同士の prep 等式・制約を関数・
  グリフ文脈へ伝播する。
- 再代入・再宣言・raw・tz_*・大域を書き得る呼出での epoch
  切断は従来どおり。条件付き大域書込み、書込み後の上書き、
  prep 外で書かれる大域の prep 等式、prep_call 生値境界は
  残FAILとして固定する (入れ子結果関係・選言シグネチャの
  旧残FAIL 2件は round10 で TH104 期待へ追随済み)。

失敗は FAIL 明示・非0終了。
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import generate as gen          # noqa: E402
import modify_proto as mp       # noqa: E402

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


def main() -> int:
    # --- 型保存でない式経由 (遅延算術制約) ---
    expect_error("乗算: x=y*z, y int・z px 後 x funits は TH104",
                 "TH104", base(prep_stmts=[
                     D0('y'), D0('z'), D('x', BIN('*', V('y'), V('z'))),
                     USE_INT('y'), USE_PX('z'), A('x', FU)]))
    expect_error("乗算: x=y*z, x px 後 y funits は TH104",
                 "TH104", base(prep_stmts=[
                     D0('y'), D0('z'), D('x', BIN('*', V('y'), V('z'))),
                     USE_PX('x'), USE_FU('y')]))
    expect_error("乗算: x=y*z, x px・y int 後 z funits は TH104",
                 "TH104", base(prep_stmts=[
                     D0('y'), D0('z'), D('x', BIN('*', V('y'), V('z'))),
                     USE_PX('x'), USE_INT('y'), USE_FU('z')]))
    expect_error("乗算: x=y*z, x int 後 y px は TH104", "TH104",
                 base(prep_stmts=[
                     D0('y'), D0('z'), D('x', BIN('*', V('y'), V('z'))),
                     USE_INT('x'), USE_PX('y')]))
    expect_error("乗算: x=y*y 後 y px は TH104", "TH104",
                 base(prep_stmts=[
                     D0('y'), D('x', BIN('*', V('y'), V('y'))),
                     USE_PX('y')]))
    expect_error("乗算: 単独 y*z 後 y px・z px は TH104", "TH104",
                 base(prep_stmts=[
                     D0('y'), D0('z'),
                     ('exprpop', BIN('*', V('y'), V('z'))),
                     USE_PX('y'), USE_PX('z')]))
    expect_error("除算: decl x px = y/z 後 y funits は TH104",
                 "TH104", base(prep_stmts=[
                     D0('y'), D0('z'),
                     ('decl', 'x', BIN('/', V('y'), V('z')), 'px'),
                     A('y', FU)]))
    expect_error("除算: decl x px = y/z 後 z px は TH104",
                 "TH104", base(prep_stmts=[
                     D0('y'), D0('z'),
                     ('decl', 'x', BIN('/', V('y'), V('z')), 'px'),
                     USE_PX('z')]))
    expect_error("除算: x=y/z, x int・y px 後 z funits は TH104",
                 "TH104", base(prep_stmts=[
                     D0('y'), D0('z'), D('x', BIN('/', V('y'), V('z'))),
                     USE_INT('x'), USE_PX('y'), USE_FU('z')]))
    expect_error("除算: x=y/z, z int・y px 後 x funits は TH104",
                 "TH104", base(prep_stmts=[
                     D0('y'), D0('z'), D('x', BIN('/', V('y'), V('z'))),
                     USE_INT('z'), USE_PX('y'), A('x', FU)]))
    expect_error("剰余: x=y%z, x int 後 z px は TH104", "TH104",
                 base(prep_stmts=[
                     D0('y'), D0('z'), D('x', BIN('%', V('y'), V('z'))),
                     USE_INT('x'), USE_PX('z')]))
    expect_error("文脈: (y*z)+rcvt 後 y funits は TH104", "TH104",
                 base(prep_stmts=[
                     D0('y'), D0('z'),
                     D('a', BIN('+', BIN('*', V('y'), V('z')),
                                ('rcvt', 0))),
                     USE_FU('y')]))
    expect_error("文脈: if(y*z) は TH107", "TH107",
                 base(prep_stmts=[
                     D0('y'), D0('z'),
                     ('if', BIN('*', V('y'), V('z')), [D0('a')],
                      None)]))
    expect_error("文脈: if(y+z) は TH107", "TH107",
                 base(prep_stmts=[
                     D0('y'), D0('z'),
                     ('if', BIN('+', V('y'), V('z')), [D0('a')],
                      None)]))
    expect_error("tape: t*=y, t px 書込み後 y funits は TH104",
                 "TH104", base(prep_stmts=[
                     ('tape', 't', 4), D0('y'),
                     ('tcompound', 't', ('lit', 0), '*', V('y')),
                     ('twrite', 't', ('lit', 1), PX), USE_FU('y')]))
    expect_error("hcall: x=signed_tdiv(y,z), x px 後 y funits",
                 "TH104", base(prep_stmts=[
                     D0('y'), D0('z'),
                     D('x', ('hcall', 'signed_tdiv',
                             [V('y'), V('z')])),
                     USE_PX('x'), A('y', FU)]))
    expect_error("引数等式: f(p,q){x=p/q, x int} へ px/funits",
                 "TH104",
                 base(functions={'f': {
                     'params': ['p', 'q'],
                     'body': [D('x', BIN('/', V('p'), V('q'))),
                              USE_INT('x'), ('returnvoid',)]}},
                     prep_stmts=[('exprpop',
                                  ('call', 'f', [PX, FU]))]))

    # --- 大域スロット介在の文脈跨ぎ等式 ---
    expect_error("大域: return g, x=f(), g px 後 x funits",
                 "TH104",
                 base(prep_stmts=[D0('g')],
                      functions={'f': {'params': [],
                                       'body': [('return', V('g'))]}},
                      glyphs=[glyph([D('x', ('call', 'f', [])),
                                     USE_PX('g'), A('x', FU)])]))
    expect_error("大域: x=g; return x も return 大域関係",
                 "TH104",
                 base(prep_stmts=[D0('g')],
                      functions={'f': {'params': [],
                                       'body': [D('x', V('g')),
                                                ('return', V('x'))]}},
                      glyphs=[glyph([D('a', ('call', 'f', [])),
                                     USE_PX('g'), A('a', FU)])]))
    expect_error("大域: 入れ子 return 大域も伝播", "TH104",
                 base(prep_stmts=[D0('g')],
                      functions={
                          'h': {'params': [],
                                'body': [('return', V('g'))]},
                          'f': {'params': [],
                                'body': [('return',
                                          ('call', 'h', []))]}},
                      glyphs=[glyph([D('x', ('call', 'f', [])),
                                     USE_PX('g'), A('x', FU)])]))
    expect_error("大域: return tread gt, gt px 使用後 x funits",
                 "TH104",
                 base(prep_stmts=[('tape', 'gt', 4)],
                      functions={'f': {
                          'params': [],
                          'body': [('return',
                                    ('tread', 'gt', ('lit', 0)))]}},
                      glyphs=[glyph([
                          D('x', ('call', 'f', [])),
                          D('z', BIN('+',
                                     ('tread', 'gt', ('lit', 0)),
                                     ('rcvt', 0))),
                          USE_FU('x')])]))
    expect_error("大域: f(p){z=p+g} へ funits, g px 使用",
                 "TH104",
                 base(prep_stmts=[D0('g')],
                      functions={'f': {
                          'params': ['p'],
                          'body': [D('z', BIN('+', V('p'), V('g'))),
                                   ('returnvoid',)]}},
                      glyphs=[glyph([
                          ('exprpop', ('call', 'f', [FU])),
                          USE_PX('g')])]))
    expect_error("大域: f(y) 後 y px 使用, g funits 使用",
                 "TH104",
                 base(prep_stmts=[D0('g')],
                      functions={'f': {
                          'params': ['p'],
                          'body': [D('z', BIN('+', V('p'), V('g'))),
                                   ('returnvoid',)]}},
                      glyphs=[glyph([
                          D0('y'),
                          ('exprpop', ('call', 'f', [V('y')])),
                          USE_PX('y'), USE_FU('g')])]))
    expect_error("大域: f(){z=g1+g2} 後 g1 px・g2 funits",
                 "TH104",
                 base(prep_stmts=[D0('g1'), D0('g2')],
                      functions={'f': {
                          'params': [],
                          'body': [D('z', BIN('+', V('g1'), V('g2'))),
                                   ('returnvoid',)]}},
                      glyphs=[glyph([
                          ('exprpop', ('call', 'f', [])),
                          USE_PX('g1'), USE_FU('g2')])]))
    expect_error("大域: f(p){g=p} へ funits, g px 使用",
                 "TH104",
                 base(prep_stmts=[D0('g')],
                      functions={'f': {
                          'params': ['p'],
                          'body': [A('g', V('p')),
                                   ('returnvoid',)]}},
                      glyphs=[glyph([
                          ('exprpop', ('call', 'f', [FU])),
                          USE_PX('g')])]))
    expect_error("大域: f(p){twrite gt=p} へ funits, gt px 使用",
                 "TH104",
                 base(prep_stmts=[('tape', 'gt', 4)],
                      functions={'f': {
                          'params': ['p'],
                          'body': [('twrite', 'gt', ('lit', 0),
                                    V('p')),
                                   ('returnvoid',)]}},
                      glyphs=[glyph([
                          ('exprpop', ('call', 'f', [FU])),
                          D('z', BIN('+',
                                     ('tread', 'gt', ('lit', 0)),
                                     ('rcvt', 0)))])]))
    expect_error("大域: 制約経由 f(p){x=p/g, x int}, f(px), g funits",
                 "TH104",
                 base(prep_stmts=[D0('g')],
                      functions={'f': {
                          'params': ['p'],
                          'body': [D('x', BIN('/', V('p'), V('g'))),
                                   USE_INT('x'),
                                   ('returnvoid',)]}},
                      glyphs=[glyph([
                          ('exprpop', ('call', 'f', [PX])),
                          USE_FU('g')])]))
    expect_error("大域: prep x=y, グリフで x px・y funits 使用",
                 "TH104",
                 base(prep_stmts=[D0('y'), D('x', V('y'))],
                      glyphs=[glyph([USE_PX('x'), USE_FU('y')])]))
    expect_error("大域: prep x=y*z 制約がグリフへ伝播", "TH104",
                 base(prep_stmts=[
                     D0('y'), D0('z'),
                     D('x', BIN('*', V('y'), V('z')))],
                     glyphs=[glyph([USE_PX('x'), USE_FU('y')])]))

    # --- 互換ガード (誤拒否なし) ---
    expect_ok("ガード: x=y*z, x px・y px・z int は受理",
              base(prep_stmts=[
                  D0('y'), D0('z'), D('x', BIN('*', V('y'), V('z'))),
                  USE_PX('x'), USE_PX('y'), USE_INT('z')]))
    expect_ok("ガード: x=y/z, x int・y px・z px は受理",
              base(prep_stmts=[
                  D0('y'), D0('z'), D('x', BIN('/', V('y'), V('z'))),
                  USE_INT('x'), USE_PX('y'), USE_PX('z')]))
    expect_ok("ガード: x=y*z 後 y px 代入, x funits は受理",
              base(prep_stmts=[
                  D0('y'), D0('z'), D('x', BIN('*', V('y'), V('z'))),
                  A('y', PX), A('x', FU), USE_FU('z')]))
    expect_ok("ガード: x=y*z 後 x px 代入, y funits は受理",
              base(prep_stmts=[
                  D0('y'), D0('z'), D('x', BIN('*', V('y'), V('z'))),
                  A('x', PX), USE_FU('y')]))
    # compiler23: WS[] 無し raw (SVTCA) は書込み無しと証明
    # できるため等式・制約が切れなくなり、旧ガード期待を
    # TH104 期待へ改める (分母不変)。WS[] 入り raw では
    # 従来どおり切れる。
    expect_error("WS[]無しraw後は制約が残る (compiler23)",
                 "TH104",
              base(prep_stmts=[
                  D0('y'), D0('z'), D('x', BIN('*', V('y'), V('z'))),
                  ('raw', b'\x00'), USE_PX('x'), USE_FU('y')]))
    expect_ok("ガード: return g, x=f() 後 g funits 代入, x px 使用",
              base(prep_stmts=[D0('g')],
                   functions={'f': {'params': [],
                                    'body': [('return', V('g'))]}},
                   glyphs=[glyph([D('x', ('call', 'f', [])),
                                  A('g', FU), USE_PX('x')])]))
    expect_ok("ガード: f(y) 後 y px 代入, g funits 使用は受理",
              base(prep_stmts=[D0('g')],
                   functions={'f': {
                       'params': ['p'],
                       'body': [D('z', BIN('+', V('p'), V('g'))),
                                ('returnvoid',)]}},
                   glyphs=[glyph([
                       D0('y'),
                       ('exprpop', ('call', 'f', [V('y')])),
                       A('y', PX), USE_FU('g')])]))
    expect_ok("ガード: 条件付き大域書込みは関係を作らない",
              base(prep_stmts=[D0('g')],
                   functions={'f': {
                       'params': ['p'],
                       'body': [('if', COND, [A('g', V('p'))],
                                 None),
                                ('returnvoid',)]}},
                   glyphs=[glyph([
                       ('exprpop', ('call', 'f', [FU])),
                       USE_PX('g')])]))
    expect_ok("ガード: 大域書込み後の上書きは関係を作らない",
              base(prep_stmts=[D0('g')],
                   functions={'f': {
                       'params': ['p'],
                       'body': [A('g', V('p')), A('g', ('rcvt', 0)),
                                ('returnvoid',)]}},
                   glyphs=[glyph([
                       ('exprpop', ('call', 'f', [FU])),
                       USE_PX('g')])]))
    expect_ok("ガード: 大域書込み後の呼出上書きは関係を作らない",
              base(prep_stmts=[D0('g')],
                   functions={
                       'h': {'params': [],
                             'body': [A('g', FU), ('returnvoid',)]},
                       'f': {'params': ['p'],
                             'body': [A('g', V('p')),
                                      ('exprpop',
                                       ('call', 'h', [])),
                                      ('returnvoid',)]}},
                   glyphs=[glyph([
                       ('exprpop', ('call', 'f', [PX]))])]))
    expect_ok("ガード: 旧大域の return は大域関係を作らない",
              base(prep_stmts=[D0('g')],
                   functions={'f': {
                       'params': [],
                       'body': [D('x', V('g')), A('g', ('rcvt', 0)),
                                ('return', V('x'))]}},
                   glyphs=[glyph([D('a', ('call', 'f', [])),
                                  USE_FU('a')])]))
    expect_ok("ガード: 旧大域との仮引数等式は運ばない",
              base(prep_stmts=[D0('g')],
                   functions={'f': {
                       'params': ['p'],
                       'body': [D('z', BIN('+', V('p'), V('g'))),
                                A('g', ('rcvt', 0)),
                                ('returnvoid',)]}},
                   glyphs=[glyph([
                       ('exprpop', ('call', 'f', [FU]))])]))
    expect_ok("ガード: prep 外で書かれる大域の prep 等式は運ばない",
              base(prep_stmts=[D0('y'), D('x', V('y'))],
                   glyphs=[glyph([A('y', FU)]),
                           glyph([USE_PX('x'), USE_FU('y')], 0x49)]))
    expect_ok("ガード: 制約等式関数へ px/px は受理",
              base(functions={'f': {
                  'params': ['p', 'q'],
                  'body': [D('x', BIN('/', V('p'), V('q'))),
                           USE_INT('x'), ('returnvoid',)]}},
                  prep_stmts=[('exprpop',
                               ('call', 'f', [PX, PX]))]))
    expect_ok("ガード: 再宣言 x=x*z 注釈 px, z px 使用は受理",
              base(glyphs=[glyph([
                  D0('x'), D0('z'),
                  ('decl', 'x', BIN('*', V('x'), V('z')), 'px'),
                  USE_PX('z')])]))

    # --- 残FAIL の明示 (意図的受理) ---
    # round10: 入れ子結果関係を一時型変数で追跡するようになった
    # ため、旧残FAILは TH104 期待へ追随する (分母不変)。
    expect_error("入れ子 (y*z)*(a*b) の結果関係は TH104", "TH104",
              base(prep_stmts=[
                  D0('y'), D0('z'), D0('a'), D0('b'),
                  D('x', BIN('*', BIN('*', V('y'), V('z')),
                             BIN('*', V('a'), V('b')))),
                  USE_PX('x'), USE_FU('y'), USE_INT('z')]))
    # round10: 選言シグネチャを追跡するようになったため、
    # 旧残FAILは TH104 期待へ追随する (分母不変)。
    expect_error("return p*q の選言シグネチャは TH104", "TH104",
              base(functions={'f': {
                  'params': ['p', 'q'],
                  'body': [('return', BIN('*', V('p'), V('q')))]}},
                  prep_stmts=[
                      D('x', BIN('+', ('call', 'f', [PX, PX]),
                                 ('rcvt', 0)))]))
    expect_ok("残FAIL: prep_call 生値境界へ大域関係は適用しない",
              base(prep_stmts=[D0('g')],
                   functions={'f': {
                       'params': ['p'],
                       'body': [A('g', V('p')), ('return', V('p'))]}},
                   prep_call=('f', [10], 0)))
    expect_ok("残FAIL: 注釈なし lit のみの不一致は検査不能",
              base(prep_stmts=[
                  D('a', ('lit', 100)),
                  D('b', BIN('+', V('a'), ('lit', 10)))]))

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
