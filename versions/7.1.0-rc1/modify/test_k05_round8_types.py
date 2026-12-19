#!/usr/bin/env python3
"""K05 round8: 非コピー式・return/呼出引数経由の型等式追跡。

round7 残FAIL のうち、後方互換を壊さず誤拒否を増やさない範囲:
- 型保存式 (加減算両辺、剰余左辺、int アンカーとの乗除算、
  mod_mul_div/lerp32/signed_mod) の等式と、加減算・比較の
  両辺同士、tcompound 加減算の要素と値の等式。
- 確定文脈の期待型を型保存式の背後スロットへ伝播する。
- 関係シグネチャ推論: 戻り型と一致する仮引数、本体で型が
  等しくなる仮引数同士を本体から推論し、呼出引数同士・
  戻り値と引数の等式を呼出側へ伝播する。呼出側の型からは
  推論しないため単位多相関数は多相のまま。
- 再代入・再宣言・raw・大域を書き得る呼出での epoch 切断は
  round7 のまま。型保存でない式 (未知同士の乗算・除算) 経由、
  raw asm 内、prep_call 生値境界の推論型は残FAILとして固定する。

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
V = lambda n: ('var', n)                       # noqa: E731
D = lambda n, e: ('decl', n, e)                # noqa: E731
A = lambda n, e: ('assign', n, e)              # noqa: E731
BIN = lambda op, a, b: ('bin', op, a, b)       # noqa: E731
D0 = lambda n: D(n, ('lit', 0))                # noqa: E731
USE_PX_Y = D('z', BIN('+', V('y'), ('rcvt', 0)))
IDENT = {'params': ['p'], 'body': [('return', V('p'))]}
ADDFN = {'params': ['p', 'q'],
         'body': [('return', BIN('+', V('p'), V('q')))]}


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def base(**kw) -> gen.Program:
    p = gen.Program(glyphs=[gen.GlyphProgram(0x48, ops=list(OPS))],
                    cvt=[200])
    for k, v in kw.items():
        setattr(p, k, v)
    return p


def glyph_prog(scalar_stmts) -> gen.Program:
    return base(glyphs=[gen.GlyphProgram(0x48, ops=list(OPS),
                                         scalar_stmts=scalar_stmts)])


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
    # --- 非コピー式経由 (型保存式・両辺等式) ---
    expect_error("非コピー: x=y+0 後 y px 使用、x funits は TH104",
                 "TH104", base(prep_stmts=[
                     D0('y'), D('x', BIN('+', V('y'), ('lit', 0))),
                     USE_PX_Y, A('x', FU)]))
    expect_error("非コピー: x=y-z 後 z px 使用、x funits は TH104",
                 "TH104", base(prep_stmts=[
                     D0('y'), D0('z'), D('x', BIN('-', V('y'), V('z'))),
                     D('w', BIN('+', V('z'), ('rcvt', 0))), A('x', FU)]))
    expect_error("非コピー: y+z 後 z px 使用、y funits は TH104",
                 "TH104", base(prep_stmts=[
                     D0('y'), D0('z'),
                     ('exprpop', BIN('+', V('y'), V('z'))),
                     D('w', BIN('+', V('z'), ('rcvt', 0))), A('y', FU)]))
    expect_error("非コピー: y==z 後 z px 使用、y funits は TH104",
                 "TH104", base(prep_stmts=[
                     D0('y'), D0('z'), D('c', BIN('==', V('y'), V('z'))),
                     D('w', BIN('+', V('z'), ('rcvt', 0))), A('y', FU)]))
    expect_error("非コピー: x=y%z 後 y px 使用、x funits は TH104",
                 "TH104", base(prep_stmts=[
                     D0('y'), D0('z'), D('x', BIN('%', V('y'), V('z'))),
                     USE_PX_Y, A('x', FU)]))
    expect_error("非コピー: x=y*ppem 後 y px、x funits は TH104",
                 "TH104", base(prep_stmts=[
                     D0('y'), D('x', BIN('*', V('y'), ('ppem',))),
                     USE_PX_Y, A('x', FU)]))
    expect_error("非コピー: x=y/ppem 後 y px、x funits は TH104",
                 "TH104", base(prep_stmts=[
                     D0('y'), D('x', BIN('/', V('y'), ('ppem',))),
                     USE_PX_Y, A('x', FU)]))
    expect_error("非コピー: mod_mul_div(y) 経由は TH104", "TH104",
                 base(prep_stmts=[
                     D0('y'),
                     D('x', ('hcall', 'mod_mul_div',
                             [V('y'), ('lit', 1), ('lit', 1)])),
                     USE_PX_Y, A('x', FU)]))
    expect_error("非コピー: lerp32(y,z) 後 z px、x funits は TH104",
                 "TH104", base(prep_stmts=[
                     D0('y'), D0('z'),
                     D('x', ('hcall', 'lerp32',
                             [V('y'), V('z'), ('lit', 1), ('lit', 2)])),
                     D('w', BIN('+', V('z'), ('rcvt', 0))), A('x', FU)]))
    expect_error("非コピー: signed_mod(y,z) 経由は TH104", "TH104",
                 base(prep_stmts=[
                     D0('y'), D0('z'),
                     D('x', ('hcall', 'signed_mod', [V('y'), V('z')])),
                     USE_PX_Y, A('x', FU)]))
    expect_error("非コピー: twrite t=y+0 後 y px、t funits は TH104",
                 "TH104", base(prep_stmts=[
                     ('tape', 't', 4), D0('y'),
                     ('twrite', 't', ('lit', 0),
                      BIN('+', V('y'), ('lit', 0))),
                     USE_PX_Y, ('twrite', 't', ('lit', 1), FU)]))
    expect_error("非コピー: tcompound t+=y 後 y px、t funits は TH104",
                 "TH104", base(prep_stmts=[
                     ('tape', 't', 4), D0('y'),
                     ('tcompound', 't', ('lit', 0), '+', V('y')),
                     USE_PX_Y, ('twrite', 't', ('lit', 1), FU)]))
    expect_error("非コピー: 分岐内 x=y+0 の合流伝播は TH104",
                 "TH104", glyph_prog([
                     D0('y'), D0('x'),
                     ('if', COND, [A('x', BIN('+', V('y'), ('lit', 0)))],
                      None),
                     USE_PX_Y, A('x', FU)]))

    # --- 確定文脈から型保存式への伝播 ---
    expect_error("文脈: decl 注釈 px の x=y+0、y funits は TH104",
                 "TH104", base(prep_stmts=[
                     D0('y'),
                     ('decl', 'x', BIN('+', V('y'), ('lit', 0)), 'px'),
                     A('y', FU)]))
    expect_error("文脈: cast 入力 y+0 の funits 絞込は TH104",
                 "TH104", base(prep_stmts=[
                     D0('y'),
                     D('a', ('cast2', 'px',
                             BIN('+', V('y'), ('lit', 0)), 'funits')),
                     A('y', PX)]))
    expect_error("文脈: tape 添字 y+0 の int 絞込は TH104", "TH104",
                 base(prep_stmts=[
                     ('tape', 't', 4), D0('y'),
                     D('a', ('tread', 't', BIN('+', V('y'), ('lit', 0)))),
                     A('y', PX)]))
    expect_error("文脈: 注釈仮引数への f(y+0)、y funits は TH104",
                 "TH104",
                 base(functions={'f': {'params': ['p'],
                                       'body': [('returnvoid',)],
                                       'param_types': ['px']}},
                      prep_stmts=[
                          D0('y'),
                          ('exprpop', ('call', 'f',
                                       [BIN('+', V('y'), ('lit', 0))])),
                          A('y', FU)]))
    expect_error("文脈: 仮引数 x=p+0 の px 使用で呼出 funits は TH104",
                 "TH104",
                 base(functions={'f': {
                     'params': ['p'],
                     'body': [D('x', BIN('+', V('p'), ('lit', 0))),
                              D('z', BIN('+', V('x'), ('rcvt', 0))),
                              ('return', V('x'))]}},
                     prep_stmts=[D('a', ('call', 'f', [FU]))]))

    # --- return / 呼出引数経由 (関係シグネチャ) ---
    expect_error("return: 恒等 x=f(y) 後 y px、x funits は TH104",
                 "TH104", base(functions={'f': IDENT}, prep_stmts=[
                     D0('y'), D('x', ('call', 'f', [V('y')])),
                     USE_PX_Y, A('x', FU)]))
    expect_error("return: 恒等 f(y) の px 文脈、y funits は TH104",
                 "TH104", base(functions={'f': IDENT}, prep_stmts=[
                     D0('y'),
                     D('x', BIN('+', ('call', 'f', [V('y')]),
                                ('rcvt', 0))),
                     A('y', FU)]))
    expect_error("return: return p+0 も恒等関係で TH104", "TH104",
                 base(functions={'f': {
                     'params': ['p'],
                     'body': [('return', BIN('+', V('p'), ('lit', 0)))]}},
                     prep_stmts=[
                         D0('y'), D('x', ('call', 'f', [V('y')])),
                         USE_PX_Y, A('x', FU)]))
    expect_error("return: 入れ子恒等 g(p) 経由も TH104", "TH104",
                 base(functions={
                     'g': IDENT,
                     'f': {'params': ['p'],
                           'body': [('return', ('call', 'g', [V('p')]))]}},
                     prep_stmts=[
                         D0('y'), D('x', ('call', 'f', [V('y')])),
                         USE_PX_Y, A('x', FU)]))
    expect_error("return: 加算関数へ px/funits 引数は TH104", "TH104",
                 base(functions={'f': ADDFN},
                      prep_stmts=[D('a', ('call', 'f', [PX, FU]))]))
    expect_error("return: 加算関数引数同士の等式伝播は TH104",
                 "TH104", base(functions={'f': ADDFN}, prep_stmts=[
                     D0('y'), D0('z'),
                     D('a', ('call', 'f', [V('y'), V('z')])),
                     D('w', BIN('+', V('z'), ('rcvt', 0))), A('y', FU)]))
    expect_error("return: 分岐 return p/q へ px/funits は TH104",
                 "TH104",
                 base(functions={'f': {
                     'params': ['p', 'q'],
                     'body': [('if', COND, [('return', V('p'))],
                               [('return', V('q'))])]}},
                     prep_stmts=[D('a', ('call', 'f', [PX, FU]))]))
    expect_error("return: 分岐 return p/q の結果型付けは TH104",
                 "TH104",
                 base(functions={'f': {
                     'params': ['p', 'q'],
                     'body': [('if', COND, [('return', V('p'))],
                               [('return', V('q'))])]}},
                     prep_stmts=[
                         D0('y'), D('a', ('call', 'f', [V('y'), PX])),
                         A('a', FU)]))
    expect_error("return: return p/rcvt 分岐で呼出 funits は TH104",
                 "TH104",
                 base(functions={'f': {
                     'params': ['p'],
                     'body': [('if', COND, [('return', V('p'))],
                               [('return', ('rcvt', 0))])]}},
                     prep_stmts=[D('a', ('call', 'f', [FU]))]))
    expect_error("return: 注釈戻り px・return p で呼出 funits は TH104",
                 "TH104",
                 base(functions={'f': {'params': ['p'],
                                       'body': [('return', V('p'))],
                                       'return_type': 'px'}},
                      prep_stmts=[D('a', ('call', 'f', [FU]))]))
    expect_error("引数等式: void 本体 p+q へ px/funits は TH104",
                 "TH104",
                 base(functions={'f': {
                     'params': ['p', 'q'],
                     'body': [D('z', BIN('+', V('p'), V('q'))),
                              ('returnvoid',)]}},
                     prep_stmts=[('exprpop', ('call', 'f', [PX, FU]))]))
    expect_error("引数等式: コピー経由 x=p, x+q でも TH104", "TH104",
                 base(functions={'f': {
                     'params': ['p', 'q'],
                     'body': [D('x', V('p')),
                              D('z', BIN('+', V('x'), V('q'))),
                              ('returnvoid',)]}},
                     prep_stmts=[('exprpop', ('call', 'f', [PX, FU]))]))
    expect_error("引数等式: f(y,px) 後 y funits は TH104", "TH104",
                 base(functions={'f': {
                     'params': ['p', 'q'],
                     'body': [D('z', BIN('+', V('p'), V('q'))),
                              ('returnvoid',)]}},
                     prep_stmts=[
                         D0('y'),
                         ('exprpop', ('call', 'f', [V('y'), PX])),
                         A('y', FU)]))

    expect_error("引数等式: 等式成立後の上書きでも制約は残り TH104",
                 "TH104",
                 base(functions={'f': {
                     'params': ['p', 'q'],
                     'body': [D('z', BIN('+', V('p'), V('q'))),
                              A('p', ('lit', 0)),
                              ('returnvoid',)]}},
                     prep_stmts=[('exprpop', ('call', 'f', [PX, FU]))]))

    # --- 互換ガード (誤拒否なし) ---
    expect_ok("ガード: x=y+0 後 y px 代入、x funits は受理",
              base(prep_stmts=[
                  D0('y'), D('x', BIN('+', V('y'), ('lit', 0))),
                  A('y', PX), A('x', FU)]))
    expect_ok("ガード: x=y+0 後 x px 代入、y funits 使用は受理",
              base(prep_stmts=[
                  D0('y'), D('x', BIN('+', V('y'), ('lit', 0))),
                  A('x', PX), D('z', BIN('+', V('y'), FU))]))
    expect_ok("ガード: y+z 後 z px 代入、y funits は受理",
              base(prep_stmts=[
                  D0('y'), D0('z'),
                  ('exprpop', BIN('+', V('y'), V('z'))),
                  A('z', PX), A('y', FU)]))
    expect_ok("ガード: 恒等関数は単位多相のまま",
              base(functions={'f': IDENT},
                   prep_stmts=[D('a', ('call', 'f', [PX])),
                               D('b', ('call', 'f', [FU]))]))
    expect_ok("ガード: 加算関数は単位多相のまま",
              base(functions={'f': ADDFN},
                   prep_stmts=[D('a', ('call', 'f', [PX, PX])),
                               D('b', ('call', 'f', [FU, FU]))]))
    expect_ok("ガード: 引数等式関数も単位多相のまま",
              base(functions={'f': {
                  'params': ['p', 'q'],
                  'body': [D('z', BIN('+', V('p'), V('q'))),
                           ('returnvoid',)]}},
                  prep_stmts=[('exprpop', ('call', 'f', [PX, PX])),
                              ('exprpop', ('call', 'f', [FU, FU]))]))
    expect_ok("ガード: 上書きした仮引数とは等式を作らない",
              base(functions={'f': {
                  'params': ['p', 'q'],
                  'body': [A('p', ('rcvt', 0)),
                           D('z', BIN('+', V('p'), V('q'))),
                           ('returnvoid',)]}},
                  prep_stmts=[('exprpop', ('call', 'f', [FU, PX]))]))
    expect_ok("ガード: x=f(y) 後 y px 代入、x funits は受理",
              base(functions={'f': IDENT}, prep_stmts=[
                  D0('y'), D('x', ('call', 'f', [V('y')])),
                  A('y', PX), A('x', FU)]))
    expect_ok("ガード: 引数等式後 z px 代入、y funits は受理",
              base(functions={'f': ADDFN}, prep_stmts=[
                  D0('y'), D0('z'),
                  D('a', ('call', 'f', [V('y'), V('z')])),
                  A('z', PX), A('y', FU)]))
    # compiler23: WS[] 無し raw (SVTCA) は書込み無しと証明
    # できるため等式・制約が切れなくなり、旧ガード期待を
    # TH104 期待へ改める (分母不変)。WS[] 入り raw では
    # 従来どおり切れる。
    expect_error("WS[]無しraw後は等式が残る (compiler23)",
                 "TH104",
              base(prep_stmts=[
                  D0('y'), D('x', BIN('+', V('y'), ('lit', 0))),
                  ('raw', b'\x00'), USE_PX_Y, A('x', FU)]))
    expect_ok("ガード: 分岐内影束縛は外へ合流しない",
              glyph_prog([
                  D0('x'), D0('y'),
                  ('if', COND,
                   [D('x', BIN('+', V('y'), ('rcvt', 0)))], None),
                  A('x', FU)]))
    expect_ok("ガード: 兄弟再宣言で旧等式は切れる",
              glyph_prog([
                  D0('y'), D('x', BIN('+', V('y'), ('lit', 0))),
                  D('x', FU), USE_PX_Y, A('x', FU)]))
    expect_ok("ガード: return p/rcvt 分岐へ px 呼出は受理",
              base(functions={'f': {
                  'params': ['p'],
                  'body': [('if', COND, [('return', V('p'))],
                            [('return', ('rcvt', 0))])]}},
                  prep_stmts=[D('a', ('call', 'f', [PX]))]))
    expect_ok("ガード: 上書きした仮引数の return は推論しない",
              base(functions={'f': {
                  'params': ['p'],
                  'body': [A('p', ('rcvt', 0)), ('return', V('p'))]}},
                  prep_stmts=[D('a', ('call', 'f', [FU]))]))

    # --- 残FAIL の明示 (意図的受理) ---
    # round9 追随: 型保存でない乗除経由は遅延算術制約で閉じた
    # ため TH104 期待へ変更 (分母不変)。
    expect_error("round9追随: x=y*z 後 z px、x funits は TH104",
                 "TH104", base(prep_stmts=[
                     D0('y'), D0('z'), D('x', BIN('*', V('y'), V('z'))),
                     D('w', BIN('+', V('z'), ('rcvt', 0))), A('x', FU)]))
    expect_error("round9追随: x=y/z 後 z px、x funits は TH104",
                 "TH104", base(prep_stmts=[
                     D0('y'), D0('z'), D('x', BIN('/', V('y'), V('z'))),
                     D('w', BIN('+', V('z'), ('rcvt', 0))), A('x', FU)]))
    expect_ok("残FAIL: prep_call 生値境界へ関係推論は適用しない",
              base(functions={'f': IDENT}, prep_call=('f', [10], 0)))
    expect_ok("残FAIL: 注釈なし lit のみの不一致は検査不能",
              base(prep_stmts=[
                  D('a', ('lit', 100)),
                  D('b', BIN('+', V('a'), ('lit', 10)))]))

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
