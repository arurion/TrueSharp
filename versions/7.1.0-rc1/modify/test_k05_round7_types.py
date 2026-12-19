#!/usr/bin/env python3
"""K05 round7: 別名代入経由・tz_*・スロット逐次再利用の厳密化。

round6 残FAIL のうち、後方互換を壊さず誤拒否を増やさない範囲:
- 値コピー (decl/assign/twrite 右辺が var/tread/単項マイナス) の
  等式追跡。使用による絞り込みだけを伝播し、再代入・再宣言・
  raw・大域を書き得る呼出・tz_* Storage 書込みで epoch を切る
  ため、逐次再利用・兄弟再宣言・影束縛は誤って弾かない。
- hcall tz_* はカーソル (Storage 索引) の int->int。
- raw asm 内の単位そのものは対象外のまま (等式 epoch 切断のみ)。

あわせて互換ガード (逐次再利用、恒等関数の単位多相、raw/call
後の再利用、tape 異種再利用の意図的受理=残FAIL) を固定する。
非コピー式経由は round8 で閉じたため TH104 期待へ追随済み。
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
USE_PX_Y = ('decl', 'z', ('bin', '+', ('var', 'y'), ('rcvt', 0)))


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
    # --- 別名代入経由 (値コピー等式) ---
    expect_error("別名: x=y 後 y を px 使用、x へ funits は TH104",
                 "TH104",
                 base(prep_stmts=[('decl', 'y', ('lit', 0)),
                                  ('decl', 'x', ('var', 'y')),
                                  USE_PX_Y, ('assign', 'x', FU)]))
    expect_error("別名: x=y 後 x を px 使用、y へ funits は TH104",
                 "TH104",
                 base(prep_stmts=[
                     ('decl', 'y', ('lit', 0)),
                     ('decl', 'x', ('var', 'y')),
                     ('decl', 'z', ('bin', '+', ('var', 'x'),
                                    ('rcvt', 0))),
                     ('assign', 'y', FU)]))
    expect_error("別名: 連鎖 z=x=y の伝播は TH104", "TH104",
                 base(prep_stmts=[('decl', 'y', ('lit', 0)),
                                  ('decl', 'x', ('var', 'y')),
                                  ('decl', 'z2', ('var', 'x')),
                                  USE_PX_Y, ('assign', 'z2', FU)]))
    expect_error("別名: assign x=y 経由も TH104", "TH104",
                 base(prep_stmts=[('decl', 'y', ('lit', 0)),
                                  ('decl', 'x', ('lit', 0)),
                                  ('assign', 'x', ('var', 'y')),
                                  USE_PX_Y, ('assign', 'x', FU)]))
    expect_error("別名: x=-y 経由も TH104", "TH104",
                 base(prep_stmts=[
                     ('decl', 'y', ('lit', 0)),
                     ('decl', 'x', ('un', '-', ('var', 'y'))),
                     USE_PX_Y, ('assign', 'x', FU)]))
    expect_error("別名: x=tread 後 x を px 使用、t へ funits 書込み",
                 "TH104",
                 base(prep_stmts=[
                     ('tape', 't', 4),
                     ('decl', 'x', ('tread', 't', ('lit', 0))),
                     ('decl', 'z', ('bin', '+', ('var', 'x'),
                                    ('rcvt', 0))),
                     ('twrite', 't', ('lit', 1), FU)]))
    expect_error("別名: twrite t=y 後 y を px 使用、t へ funits",
                 "TH104",
                 base(prep_stmts=[('tape', 't', 4),
                                  ('decl', 'y', ('lit', 0)),
                                  ('twrite', 't', ('lit', 0),
                                   ('var', 'y')),
                                  USE_PX_Y,
                                  ('twrite', 't', ('lit', 1), FU)]))
    expect_error("別名: 分岐内使用の合流伝播は TH104", "TH104",
                 glyph_prog([('decl', 'y', ('lit', 0)),
                             ('decl', 'x', ('var', 'y')),
                             ('if', COND, [USE_PX_Y], None),
                             ('assign', 'x', FU)]))
    expect_error("別名: 分岐内コピー等式の合流は TH104", "TH104",
                 glyph_prog([('decl', 'y', ('lit', 0)),
                             ('decl', 'x', ('lit', 0)),
                             ('if', COND,
                              [('assign', 'x', ('var', 'y'))], None),
                             USE_PX_Y, ('assign', 'x', FU)]))
    expect_error("別名: 添字コピー i=j の int 絞込伝播は TH104",
                 "TH104",
                 base(prep_stmts=[('tape', 't', 4),
                                  ('decl', 'j', ('lit', 0)),
                                  ('decl', 'i', ('var', 'j')),
                                  ('decl', 'x',
                                   ('tread', 't', ('var', 'i'))),
                                  ('assign', 'j', PX)]))
    expect_error("別名: tcompound 要素型確定の伝播は TH104", "TH104",
                 base(prep_stmts=[
                     ('tape', 't', 4),
                     ('decl', 'x', ('tread', 't', ('lit', 0))),
                     ('tcompound', 't', ('lit', 0), '+', ('rcvt', 0)),
                     ('assign', 'x', FU)]))
    expect_error("別名: prep tape 注釈確定の伝播は TH104", "TH104",
                 base(prep_stmts=[
                     ('tape', 't', 4),
                     ('decl', 'x', ('tread', 't', ('lit', 0))),
                     ('tape', 't', 4, 'px'),
                     ('assign', 'x', FU)]))
    expect_error("別名: 自己代入後も等式は残り TH104", "TH104",
                 base(prep_stmts=[('decl', 'y', ('lit', 0)),
                                  ('decl', 'x', ('var', 'y')),
                                  ('assign', 'x', ('var', 'x')),
                                  USE_PX_Y, ('assign', 'x', FU)]))
    expect_error("別名: 大域コピー使用は大域へ伝播し TH104", "TH104",
                 base(prep_stmts=[('decl', 'g', ('lit', 0))],
                      glyphs=[gen.GlyphProgram(
                          0x48, ops=list(OPS),
                          scalar_stmts=[
                              ('decl', 'x', ('var', 'g')),
                              ('decl', 'z', ('bin', '+', ('var', 'x'),
                                             ('rcvt', 0))),
                              ('assign', 'g', FU)])]))
    expect_error("別名: return コピー先の確定戻り型は TH104", "TH104",
                 base(functions={'f': {
                     'params': [],
                     'body': [('decl', 'y', ('lit', 0)),
                              ('decl', 'x', ('var', 'y')),
                              USE_PX_Y,
                              ('return', ('var', 'x'))]}},
                     prep_stmts=[('decl', 'a', ('call', 'f', [])),
                                 ('assign', 'a', FU)]))

    # --- 仮引数由来 (シグネチャ推論への伝播) ---
    expect_error("仮引数由来: x=p の px 使用で呼出 funits は TH104",
                 "TH104",
                 base(functions={'f': {
                     'params': ['p'],
                     'body': [('decl', 'x', ('var', 'p')),
                              ('decl', 'z', ('bin', '+', ('var', 'x'),
                                             ('rcvt', 0))),
                              ('return', ('var', 'x'))]}},
                     prep_stmts=[('decl', 'a', ('call', 'f', [FU]))]))
    expect_error("仮引数由来: p 上書き後も x の使用で推論し TH104",
                 "TH104",
                 base(functions={'f': {
                     'params': ['p'],
                     'body': [('decl', 'x', ('var', 'p')),
                              ('assign', 'p', ('lit', 0)),
                              ('decl', 'z', ('bin', '+', ('var', 'x'),
                                             ('rcvt', 0))),
                              ('return', ('var', 'x'))]}},
                     prep_stmts=[('decl', 'a', ('call', 'f', [FU]))]))
    expect_ok("仮引数ガード: 恒等関数は単位多相のまま",
              base(functions={'f': {
                  'params': ['p'],
                  'body': [('decl', 'x', ('var', 'p')),
                           ('return', ('var', 'x'))]}},
                  prep_stmts=[('decl', 'a', ('call', 'f', [PX])),
                              ('decl', 'b', ('call', 'f', [FU]))]))
    expect_ok("仮引数ガード: 上書きした仮引数は推論しない",
              base(functions={'f': {
                  'params': ['p'],
                  'body': [('assign', 'p', ('rcvt', 0)),
                           ('return', ('var', 'p'))]}},
                  prep_stmts=[('decl', 'a', ('call', 'f', [FU]))]))

    # --- スロット逐次再利用ガード (誤拒否なし) ---
    expect_ok("再利用: x=y 後 y へ px 代入、x へ funits は受理",
              base(prep_stmts=[('decl', 'y', ('lit', 0)),
                               ('decl', 'x', ('var', 'y')),
                               ('assign', 'y', PX),
                               ('assign', 'x', FU)]))
    expect_ok("再利用: x=y 後 x へ px 代入、y の funits 使用は受理",
              base(prep_stmts=[
                  ('decl', 'y', ('lit', 0)),
                  ('decl', 'x', ('var', 'y')),
                  ('assign', 'x', PX),
                  ('decl', 'z', ('bin', '+', ('var', 'y'), FU))]))
    expect_ok("再利用: y 再代入後の px 使用は旧コピーへ伝播しない",
              base(prep_stmts=[('decl', 'y', ('lit', 0)),
                               ('decl', 'x', ('var', 'y')),
                               ('assign', 'y', ('lit', 5)),
                               USE_PX_Y, ('assign', 'x', FU)]))
    expect_ok("再利用: 兄弟再宣言 glyph px->funits は受理",
              glyph_prog([('decl', 'x', PX), ('decl', 'x', FU),
                          ('assign', 'x', FU)]))
    expect_ok("再利用: 兄弟再宣言 prep px->funits は受理",
              base(prep_stmts=[('decl', 'x', PX), ('decl', 'x', FU),
                               ('assign', 'x', FU)]))
    expect_ok("再利用: 分岐内影束縛は外へ合流しない",
              glyph_prog([('decl', 'x', ('lit', 0)),
                          ('if', COND, [('decl', 'x', ('rcvt', 0))],
                           None),
                          ('assign', 'x', FU)]))
    expect_ok("再利用: 再宣言で旧等式は切れる (y=x, decl x funits)",
              glyph_prog([('decl', 'x', ('lit', 0)),
                          ('decl', 'y', ('var', 'x')),
                          ('decl', 'x', FU),
                          ('decl', 'z', ('bin', '+', ('var', 'y'),
                                         ('rcvt', 0))),
                          ('assign', 'x', FU)]))
    expect_ok("再利用: tape 再宣言で旧等式は切れる",
              glyph_prog([('tape', 't', 4),
                          ('decl', 'x', ('tread', 't', ('lit', 0))),
                          ('tape', 't', 4, 'funits'),
                          ('decl', 'z', ('bin', '+', ('var', 'x'),
                                         ('rcvt', 0))),
                          ('twrite', 't', ('lit', 0), FU)]))
    expect_ok("再利用: tape 書込み型付けは旧コピーへ伝播しない",
              base(prep_stmts=[
                  ('tape', 't', 4),
                  ('decl', 'x', ('tread', 't', ('lit', 0))),
                  ('twrite', 't', ('lit', 0), PX),
                  ('assign', 'x', FU)]))
    # compiler23: WS[] 無し raw (SVTCA) は書込み無しと証明
    # できるため等式・制約が切れなくなり、旧ガード期待を
    # TH104 期待へ改める (分母不変)。WS[] 入り raw では
    # 従来どおり切れる。
    expect_error("再利用: WS[]無しraw後は等式が残る (compiler23)",
                 "TH104",
              base(prep_stmts=[('decl', 'y', ('lit', 0)),
                               ('decl', 'x', ('var', 'y')),
                               ('raw', b'\x00'),
                               USE_PX_Y, ('assign', 'x', FU)]))
    expect_ok("再利用: 呼出後は大域等式が切れ旧コピー再利用を受理",
              base(functions={'f': {
                  'params': [],
                  'body': [('assign', 'g', ('lit', 1)),
                           ('returnvoid',)]}},
                  prep_stmts=[('decl', 'g', ('lit', 0)),
                              ('decl', 'x', ('var', 'g')),
                              ('exprpop', ('call', 'f', [])),
                              ('decl', 'z', ('bin', '+', ('var', 'g'),
                                             ('rcvt', 0))),
                              ('assign', 'x', FU)]))
    expect_ok("再利用: tz_* 後は等式が切れ旧コピー再利用を受理",
              base(prep_stmts=[
                  ('decl', 'y', ('lit', 0)),
                  ('decl', 'x', ('var', 'y')),
                  ('decl', 'c', ('hcall', 'tz_0', [('lit', 32)])),
                  USE_PX_Y, ('assign', 'x', FU)]))

    # --- tz_* カーソル型 ---
    expect_error("tz: px 引数は TH104", "TH104",
                 base(prep_stmts=[
                     ('decl', 'y', ('hcall', 'tz_0', [PX]))]))
    expect_error("tz: bool 引数は TH104", "TH104",
                 base(prep_stmts=[
                     ('decl', 'y',
                      ('hcall', 'tz_1', [('lit', 1, 'bool')]))]))
    expect_error("tz: 結果へ funits 代入は TH104", "TH104",
                 base(prep_stmts=[
                     ('decl', 'y', ('hcall', 'tz_3', [('lit', 16)])),
                     ('assign', 'y', FU)]))
    expect_error("tz: 結果と rcvt の加算は TH104", "TH104",
                 base(prep_stmts=[
                     ('decl', 'y', ('hcall', 'tz_11', [('lit', 16)])),
                     ('decl', 'z', ('bin', '+', ('var', 'y'),
                                    ('rcvt', 0)))]))
    expect_ok("tz ガード: int カーソルと結果の int 使用は受理",
              base(prep_stmts=[
                  ('decl', 'c', ('ppem',)),
                  ('decl', 'y', ('hcall', 'tz_2', [('var', 'c')])),
                  ('decl', 'z', ('bin', '+', ('var', 'y'),
                                 ('ppem',)))]))
    expect_ok("tz ガード: 注釈なし lit カーソルは受理",
              base(prep_stmts=[
                  ('decl', 'y', ('hcall', 'tz_0', [('lit', 32)]))]))

    # --- 残FAIL の明示 (意図的受理) ---
    # round8 追随: 非コピー式 x=y+0 経由も型保存式の等式追跡で
    # 閉じたため TH104 期待へ変更 (分母不変、理由は
    # reports/round8-k05.md)。
    expect_error("round8: 非コピー式 x=y+0 経由も TH104", "TH104",
                 base(prep_stmts=[
                     ('decl', 'y', ('lit', 0)),
                     ('decl', 'x', ('bin', '+', ('var', 'y'),
                                    ('lit', 0))),
                     USE_PX_Y, ('assign', 'x', FU)]))
    expect_ok("残FAIL: tape 異種再利用 t=y 後 px 書込み、y funits",
              base(prep_stmts=[('tape', 't', 4),
                               ('decl', 'y', ('lit', 0)),
                               ('twrite', 't', ('lit', 0),
                                ('var', 'y')),
                               ('twrite', 't', ('lit', 1), PX),
                               ('assign', 'y', FU)]))
    expect_ok("残FAIL: raw asm 内の単位は対象外",
              base(prep_stmts=[('raw', b'\x00')]))
    expect_ok("残FAIL: 注釈なし lit のみの不一致は検査不能",
              base(prep_stmts=[
                  ('decl', 'a', ('lit', 100)),
                  ('decl', 'b', ('bin', '+', ('var', 'a'),
                                 ('lit', 10)))]))

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
