#!/usr/bin/env python3
"""K05 round10: 入れ子の型保存でない式・選言シグネチャ・
全経路条件付き大域書込みの安全範囲。

後方互換・誤拒否なしをプローブで裏付けた範囲だけを縮小:
- 入れ子乗除剰余・選言呼出の結果を一時型変数で結び、遅延
  制約を連鎖させる (prep 制約の文脈跨ぎ伝播含む)。
- 本体の遅延制約を仮引数・戻り値 (単一 return)・書かない
  大域端点へ射影した選言シグネチャを呼出側へ適用する
  (raw/tz_* を含む本体、書込み大域端点は除く)。
- if/else 全経路で同じ仮引数・大域由来値を書く条件付き
  大域書込みは無条件最終書込みと同様に関係を伝播する。
  片枝のみ・上書き・書込み前 return・ループ内書込みは
  従来どおり関係を作らない。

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
NEST = BIN('*', BIN('*', V('y'), V('z')), BIN('*', V('a'), V('b')))
DECL4 = [D0('y'), D0('z'), D0('a'), D0('b')]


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
    # --- 入れ子の型保存でない式 (結果一時変数の制約連鎖) ---
    expect_error("入れ子: x=(y*z)*(a*b), x px・y funits・z int",
                 "TH104", base(prep_stmts=DECL4 + [
                     D('x', NEST), USE_PX('x'), USE_FU('y'),
                     USE_INT('z')]))
    expect_error("入れ子: x=(y/z)*(a/b), 全 funits で x px",
                 "TH104", base(prep_stmts=DECL4 + [
                     D('x', BIN('*', BIN('/', V('y'), V('z')),
                                BIN('/', V('a'), V('b')))),
                     USE_PX('x'), USE_FU('y'), USE_FU('z'),
                     USE_FU('a'), USE_FU('b')]))
    expect_error("入れ子: x=(y%z)*(a%b), x px・y funits",
                 "TH104", base(prep_stmts=DECL4 + [
                     D('x', BIN('*', BIN('%', V('y'), V('z')),
                                BIN('%', V('a'), V('b')))),
                     USE_PX('x'), USE_FU('y')]))
    expect_error("入れ子: 深い ((y*z)*(a*b))*c, x px・y funits",
                 "TH104", base(prep_stmts=DECL4 + [D0('c'),
                     D('x', BIN('*', NEST, V('c'))),
                     USE_PX('x'), USE_FU('y'), USE_INT('z')]))
    expect_error("入れ子: ((y*z)*(a*b))+rcvt 後 y funits",
                 "TH104", base(prep_stmts=DECL4 + [
                     D('x', BIN('+', NEST, ('rcvt', 0))),
                     USE_FU('y')]))
    expect_error("入れ子: x=-(y*z), x px・y funits", "TH104",
                 base(prep_stmts=[D0('y'), D0('z'),
                                  D('x', ('un', '-',
                                          BIN('*', V('y'), V('z')))),
                                  USE_PX('x'), USE_FU('y')]))
    expect_error("入れ子: x=(y*z)+a, x px・y funits", "TH104",
                 base(prep_stmts=[D0('y'), D0('z'), D0('a'),
                                  D('x', BIN('+',
                                             BIN('*', V('y'), V('z')),
                                             V('a'))),
                                  USE_PX('x'), USE_FU('y')]))
    expect_error("入れ子: (y*z)==(a*b) の両辺不一致", "TH104",
                 base(prep_stmts=DECL4 + [
                     D('x', BIN('==', BIN('*', V('y'), V('z')),
                                BIN('*', V('a'), V('b')))),
                     USE_FU('y'), USE_INT('z'), USE_PX('a'),
                     USE_INT('b')]))
    expect_error("入れ子: signed_tdiv(y*z,a), x px・y funits",
                 "TH104", base(prep_stmts=[D0('y'), D0('z'), D0('a'),
                     D('x', ('hcall', 'signed_tdiv',
                             [BIN('*', V('y'), V('z')), V('a')])),
                     USE_PX('x'), USE_FU('y')]))
    expect_error("入れ子: t*=(y*z), t px 書込み後 y funits",
                 "TH104", base(prep_stmts=[
                     ('tape', 't', 4), D0('y'), D0('z'),
                     ('tcompound', 't', ('lit', 0), '*',
                      BIN('*', V('y'), V('z'))),
                     ('twrite', 't', ('lit', 1), PX), USE_FU('y')]))
    expect_error("入れ子: prep 制約がグリフへ伝播", "TH104",
                 base(prep_stmts=DECL4 + [D('x', NEST)],
                      glyphs=[glyph([USE_PX('x'), USE_FU('y')])]))
    expect_error("入れ子: 恒等関数へ y*z, x px・y funits",
                 "TH104",
                 base(functions={'f': {
                     'params': ['p'], 'body': [('return', V('p'))]}},
                     prep_stmts=[D0('y'), D0('z'),
                                 D('x', ('call', 'f',
                                         [BIN('*', V('y'), V('z'))])),
                                 USE_PX('x'), USE_FU('y')]))

    # --- 選言シグネチャ ---
    mul = {'f': {'params': ['p', 'q'],
                 'body': [('return', BIN('*', V('p'), V('q')))]}}
    expect_error("選言: return p*q へ px/px を px 文脈で使用",
                 "TH104", base(functions=mul, prep_stmts=[
                     D('x', BIN('+', ('call', 'f', [PX, PX]),
                                ('rcvt', 0)))]))
    expect_error("選言: x=f(px,int) 後 x funits 代入", "TH104",
                 base(functions=mul, prep_stmts=[
                     D('x', ('call', 'f', [PX, INT])), A('x', FU)]))
    expect_error("選言: x=f(y,z), x px・y funits", "TH104",
                 base(functions=mul, prep_stmts=[
                     D0('y'), D0('z'),
                     D('x', ('call', 'f', [V('y'), V('z')])),
                     USE_PX('x'), USE_FU('y')]))
    expect_error("選言: return p/q へ px/funits", "TH104",
                 base(functions={'f': {
                     'params': ['p', 'q'],
                     'body': [('return', BIN('/', V('p'), V('q')))]}},
                     prep_stmts=[('exprpop',
                                  ('call', 'f', [PX, FU]))]))
    expect_error("選言: x=f(px,px) (p/q) 後 x px 使用", "TH104",
                 base(functions={'f': {
                     'params': ['p', 'q'],
                     'body': [('return', BIN('/', V('p'), V('q')))]}},
                     prep_stmts=[D('x', ('call', 'f', [PX, PX])),
                                 USE_PX('x')]))
    expect_error("選言: return p%q, x=f(px,int) 後 x funits",
                 "TH104",
                 base(functions={'f': {
                     'params': ['p', 'q'],
                     'body': [('return', BIN('%', V('p'), V('q')))]}},
                     prep_stmts=[D('x', ('call', 'f', [PX, INT])),
                                 A('x', FU)]))
    expect_error("選言: void 本体 x=p*q, x px へ px/px", "TH104",
                 base(functions={'f': {
                     'params': ['p', 'q'],
                     'body': [D('x', BIN('*', V('p'), V('q'))),
                              USE_PX('x'), ('returnvoid',)]}},
                     prep_stmts=[('exprpop',
                                  ('call', 'f', [PX, PX]))]))
    expect_error("選言: 局所 x=p*q; return x へ px/px", "TH104",
                 base(functions={'f': {
                     'params': ['p', 'q'],
                     'body': [D('x', BIN('*', V('p'), V('q'))),
                              ('return', V('x'))]}},
                     prep_stmts=[('exprpop',
                                  ('call', 'f', [PX, PX]))]))
    expect_error("選言: 入れ子 return (p*q)*(r*s) へ px/px",
                 "TH104",
                 base(functions={'f': {
                     'params': ['p', 'q', 'r', 's'],
                     'body': [('return',
                               BIN('*', BIN('*', V('p'), V('q')),
                                   BIN('*', V('r'), V('s'))))]}},
                     prep_stmts=[('exprpop', ('call', 'f',
                                              [PX, PX, INT, INT]))]))
    expect_error("選言: bool 引数は乗算仮引数に渡せない", "TH104",
                 base(functions=mul, prep_stmts=[
                     ('exprpop', ('call', 'f',
                                  [('lit', 1, 'bool'), INT]))]))
    expect_error("選言: 推移的 g(p,q){return f(p,q)} へ px/px",
                 "TH104",
                 base(functions={
                     'f': mul['f'],
                     'g': {'params': ['p', 'q'],
                           'body': [('return',
                                     ('call', 'f',
                                      [V('p'), V('q')]))]}},
                     prep_stmts=[('exprpop',
                                  ('call', 'g', [PX, PX]))]))
    expect_error("選言: 大域端点 return p/g, f(funits)・g px",
                 "TH104",
                 base(prep_stmts=[D0('g')],
                      functions={'f': {
                          'params': ['p'],
                          'body': [('return',
                                    BIN('/', V('p'), V('g')))]}},
                      glyphs=[glyph([D('x', ('call', 'f', [FU])),
                                     USE_PX('g'), USE_INT('x')])]))
    expect_error("選言: 入れ子実引数 f(y*z,int), x px・y funits",
                 "TH104", base(functions=mul, prep_stmts=[
                     D0('y'), D0('z'),
                     D('x', ('call', 'f',
                             [BIN('*', V('y'), V('z')), INT])),
                     USE_PX('x'), USE_FU('y')]))
    expect_error("選言: 条件付き本体の乗算へ px/px", "TH104",
                 base(functions={'f': {
                     'params': ['p', 'q'],
                     'body': [('if', COND,
                               [D('x', BIN('*', V('p'), V('q')))],
                               None),
                              ('returnvoid',)]}},
                     prep_stmts=[('exprpop',
                                  ('call', 'f', [PX, PX]))]))

    # --- 全経路条件付き大域書込み ---
    both = [('if', COND, [A('g', V('p'))], [A('g', V('p'))]),
            ('returnvoid',)]
    expect_error("条件書込み: if/else 両枝 g=p, f(funits)・g px",
                 "TH104",
                 base(prep_stmts=[D0('g')],
                      functions={'f': {'params': ['p'],
                                       'body': both}},
                      glyphs=[glyph([
                          ('exprpop', ('call', 'f', [FU])),
                          USE_PX('g')])]))
    expect_error("条件書込み: 入れ子 if/else 全経路 g=p", "TH104",
                 base(prep_stmts=[D0('g')],
                      functions={'f': {'params': ['p'], 'body': [
                          ('if', COND,
                           [('if', COND, [A('g', V('p'))],
                             [A('g', V('p'))])],
                           [A('g', V('p'))]),
                          ('returnvoid',)]}},
                      glyphs=[glyph([
                          ('exprpop', ('call', 'f', [FU])),
                          USE_PX('g')])]))
    expect_error("条件書込み: 枝内 return でも全経路 g=p", "TH104",
                 base(prep_stmts=[D0('g')],
                      functions={'f': {'params': ['p'], 'body': [
                          ('if', COND,
                           [A('g', V('p')), ('returnvoid',)],
                           [A('g', V('p'))]),
                          ('returnvoid',)]}},
                      glyphs=[glyph([
                          ('exprpop', ('call', 'f', [FU])),
                          USE_PX('g')])]))
    expect_error("条件書込み: 局所コピー経由 if/else g=x", "TH104",
                 base(prep_stmts=[D0('g')],
                      functions={'f': {'params': ['p'], 'body': [
                          D('x', V('p')),
                          ('if', COND, [A('g', V('x'))],
                           [A('g', V('x'))]),
                          ('returnvoid',)]}},
                      glyphs=[glyph([
                          ('exprpop', ('call', 'f', [FU])),
                          USE_PX('g')])]))
    expect_error("条件書込み: if/else 両枝 decl g=p", "TH104",
                 base(prep_stmts=[D0('g')],
                      functions={'f': {'params': ['p'], 'body': [
                          ('if', COND, [D('g', V('p'))],
                           [D('g', V('p'))]),
                          ('returnvoid',)]}},
                      glyphs=[glyph([
                          ('exprpop', ('call', 'f', [FU])),
                          USE_PX('g')])]))
    expect_error("条件書込み: if/else 両枝 twrite gt=p", "TH104",
                 base(prep_stmts=[('tape', 'gt', 4)],
                      functions={'f': {'params': ['p'], 'body': [
                          ('if', COND,
                           [('twrite', 'gt', ('lit', 0), V('p'))],
                           [('twrite', 'gt', ('lit', 0), V('p'))]),
                          ('returnvoid',)]}},
                      glyphs=[glyph([
                          ('exprpop', ('call', 'f', [FU])),
                          D('z', BIN('+',
                                     ('tread', 'gt', ('lit', 0)),
                                     ('rcvt', 0)))])]))
    expect_error("条件書込み: if/else 両枝 gt+=p", "TH104",
                 base(prep_stmts=[('tape', 'gt', 4)],
                      functions={'f': {'params': ['p'], 'body': [
                          ('if', COND,
                           [('tcompound', 'gt', ('lit', 0), '+',
                             V('p'))],
                           [('tcompound', 'gt', ('lit', 0), '+',
                             V('p'))]),
                          ('returnvoid',)]}},
                      glyphs=[glyph([
                          ('exprpop', ('call', 'f', [FU])),
                          D('z', BIN('+',
                                     ('tread', 'gt', ('lit', 0)),
                                     ('rcvt', 0)))])]))
    expect_error("条件書込み: if/else 両枝 g1=g2, g1 px・g2 funits",
                 "TH104",
                 base(prep_stmts=[D0('g1'), D0('g2')],
                      functions={'f': {'params': [], 'body': [
                          ('if', COND, [A('g1', V('g2'))],
                           [A('g1', V('g2'))]),
                          ('returnvoid',)]}},
                      glyphs=[glyph([
                          ('exprpop', ('call', 'f', [])),
                          USE_PX('g1'), USE_FU('g2')])]))
    expect_error("条件書込み: 他大域を書く呼出後も関係維持",
                 "TH104",
                 base(prep_stmts=[D0('g'), D0('g2')],
                      functions={
                          'h': {'params': [],
                                'body': [A('g2', FU),
                                         ('returnvoid',)]},
                          'f': {'params': ['p'], 'body': [
                              ('if', COND, [A('g', V('p'))],
                               [A('g', V('p'))]),
                              ('exprpop', ('call', 'h', [])),
                              ('returnvoid',)]}},
                      glyphs=[glyph([
                          ('exprpop', ('call', 'f', [FU])),
                          USE_PX('g')])]))

    # --- 互換ガード (誤拒否なし) ---
    expect_ok("ガード: 入れ子 x px・y px・z/a/b int は受理",
              base(prep_stmts=DECL4 + [
                  D('x', NEST), USE_PX('x'), USE_PX('y'),
                  USE_INT('z'), USE_INT('a'), USE_INT('b')]))
    expect_ok("ガード: 入れ子後 y px 代入・x funits は受理",
              base(prep_stmts=DECL4 + [
                  D('x', NEST), A('y', PX), A('x', FU)]))
    # compiler23: WS[] 無し raw (SVTCA) は書込み無しと証明
    # できるため等式・制約が切れなくなり、旧ガード期待を
    # TH104 期待へ改める (分母不変)。WS[] 入り raw では
    # 従来どおり切れる。
    expect_error("入れ子後WS[]無しrawで制約が残る (compiler23)",
                 "TH104",
              base(prep_stmts=DECL4 + [
                  D('x', NEST), ('raw', b'\x00'),
                  USE_PX('x'), USE_FU('y')]))
    expect_ok("ガード: prep 外で書かれる大域の入れ子制約は運ばない",
              base(prep_stmts=DECL4 + [D('x', NEST)],
                   glyphs=[glyph([A('y', FU)]),
                           glyph([USE_PX('x'), USE_FU('y')], 0x49)]))
    expect_ok("ガード: 選言 f(px,int) を px 文脈で使用",
              base(functions=mul, prep_stmts=[
                  D('x', BIN('+', ('call', 'f', [PX, INT]),
                             ('rcvt', 0)))]))
    expect_ok("ガード: 選言 f(funits,int) の結果 funits 使用",
              base(functions=mul, prep_stmts=[
                  D('x', ('call', 'f', [FU, INT])), USE_FU('x')]))
    expect_ok("ガード: 選言 f(frames,int) の結果 frames 使用",
              base(functions=mul, prep_stmts=[
                  D('x', ('call', 'f', [('lit', 2, 'frames'), INT])),
                  D('w', BIN('+', V('x'), ('lit', 1, 'frames')))]))
    expect_ok("ガード: 書込み大域端点は選言へ含めない",
              base(prep_stmts=[D0('g')],
                   functions={'f': {'params': ['p'], 'body': [
                       D('x', BIN('/', V('p'), V('g'))),
                       USE_INT('x'), A('g', ('rcvt', 0)),
                       ('returnvoid',)]}},
                   glyphs=[glyph([
                       ('exprpop', ('call', 'f', [FU])),
                       USE_PX('g')])]))
    expect_ok("ガード: 全経路書込み f(px)・g px は受理",
              base(prep_stmts=[D0('g')],
                   functions={'f': {'params': ['p'], 'body': both}},
                   glyphs=[glyph([
                       ('exprpop', ('call', 'f', [PX])),
                       USE_PX('g')])]))
    expect_ok("ガード: 片枝のみの条件付き書込みは関係を作らない",
              base(prep_stmts=[D0('g')],
                   functions={'f': {'params': ['p'], 'body': [
                       ('if', COND, [A('g', V('p'))], None),
                       ('returnvoid',)]}},
                   glyphs=[glyph([
                       ('exprpop', ('call', 'f', [FU])),
                       USE_PX('g')])]))
    expect_ok("ガード: if/else g=p/g=rcvt は関係を作らない",
              base(prep_stmts=[D0('g')],
                   functions={'f': {'params': ['p'], 'body': [
                       ('if', COND, [A('g', V('p'))],
                        [A('g', ('rcvt', 0))]),
                       ('returnvoid',)]}},
                   glyphs=[glyph([
                       ('exprpop', ('call', 'f', [FU])),
                       USE_PX('g')])]))
    expect_ok("ガード: 全経路書込み後の上書きは関係を作らない",
              base(prep_stmts=[D0('g')],
                   functions={'f': {'params': ['p'], 'body': [
                       ('if', COND, [A('g', V('p'))],
                        [A('g', V('p'))]),
                       A('g', ('rcvt', 0)), ('returnvoid',)]}},
                   glyphs=[glyph([
                       ('exprpop', ('call', 'f', [FU])),
                       USE_PX('g')])]))
    expect_ok("ガード: 書込み前 return 経路は関係を作らない",
              base(prep_stmts=[D0('g')],
                   functions={'f': {'params': ['p'], 'body': [
                       ('if', COND, [('returnvoid',)],
                        [A('g', V('p'))]),
                       ('returnvoid',)]}},
                   glyphs=[glyph([
                       ('exprpop', ('call', 'f', [FU])),
                       USE_PX('g')])]))
    expect_ok("ガード: ループ内書込みは関係を作らない",
              base(prep_stmts=[D0('g')],
                   functions={'f': {'params': ['p'], 'body': [
                       ('while', COND, [A('g', V('p')),
                                        ('break',)]),
                       ('returnvoid',)]}},
                   glyphs=[glyph([
                       ('exprpop', ('call', 'f', [FU])),
                       USE_PX('g')])]))
    expect_ok("ガード: gt*=p は要素型と仮引数型を結ばない",
              base(prep_stmts=[('tape', 'gt', 4)],
                   functions={'f': {'params': ['p'], 'body': [
                       ('if', COND,
                        [('tcompound', 'gt', ('lit', 0), '*',
                          V('p'))],
                        [('tcompound', 'gt', ('lit', 0), '*',
                          V('p'))]),
                       ('returnvoid',)]}},
                   glyphs=[glyph([
                       ('exprpop', ('call', 'f', [INT])),
                       D('z', BIN('+', ('tread', 'gt', ('lit', 0)),
                                  ('rcvt', 0)))])]))
    expect_ok("ガード: 書込み元大域が後で書かれる場合は結ばない",
              base(prep_stmts=[D0('g1'), D0('g2')],
                   functions={'f': {'params': [], 'body': [
                       ('if', COND, [A('g1', V('g2'))],
                        [A('g1', V('g2'))]),
                       A('g2', FU), ('returnvoid',)]}},
                   glyphs=[glyph([
                       ('exprpop', ('call', 'f', [])),
                       USE_PX('g1')])]))

    # --- 残FAIL の明示 (意図的受理) ---
    # compiler23: WS[] 無し raw (SVTCA) は書込み無しと証明
    # できるため等式・制約が切れなくなり、旧ガード期待を
    # TH104 期待へ改める (分母不変)。WS[] 入り raw では
    # 従来どおり切れる。
    expect_error("WS[]無しraw本体の選言シグネチャ "
                 "(compiler23で追跡)", "TH104",
              base(functions={'f': {
                  'params': ['p', 'q'],
                  'body': [('raw', b'\x00'),
                           ('return', BIN('*', V('p'), V('q')))]}},
                  prep_stmts=[('exprpop',
                               ('call', 'f', [PX, PX]))]))
    # compiler8 で必須戻り値・必須大域書込みの選言制約を入れた
    # ため旧残FAIL 2件は TH104 期待へ追随する (分母不変)。
    expect_error("compiler8追随: 複数 return の戻り値選言は TH104",
                 "TH104",
                 base(functions={'f': {
                     'params': ['p', 'q'],
                     'body': [('if', COND,
                               [('return', BIN('*', V('p'), V('q')))],
                               [('return', V('p'))])]}},
                     prep_stmts=[D('x', ('call', 'f', [PX, INT])),
                                 A('x', FU)]))
    expect_error("compiler8追随: 全経路算術値の大域書込みは TH104",
                 "TH104",
                 base(prep_stmts=[D0('g')],
                      functions={'f': {'params': ['p', 'q'], 'body': [
                          ('if', COND,
                           [A('g', BIN('*', V('p'), V('q')))],
                           [A('g', BIN('*', V('p'), V('q')))]),
                          ('returnvoid',)]}},
                      glyphs=[glyph([
                          ('exprpop', ('call', 'f', [FU, INT])),
                          USE_PX('g')])]))
    expect_ok("残FAIL: prep_call 生値境界へ選言は適用しない",
              base(functions=mul, prep_call=('f', [10, 10], 0)))
    expect_ok("残FAIL: 注釈なし lit のみの不一致は検査不能",
              base(prep_stmts=[
                  D('a', ('lit', 100)),
                  D('b', BIN('+', V('a'), ('lit', 10)))]))

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
