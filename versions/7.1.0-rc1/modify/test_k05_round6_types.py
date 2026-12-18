#!/usr/bin/env python3
"""K05 round6: 注釈なし単位不一致素通りの縮小テスト。

round5 残FAIL のうち、後方互換を壊さず誤拒否を増やさない範囲を
実装した分の固定:
- 確定文脈での使用によるスロット型の絞り込み (アンカー拡張)
- 分岐・ループ内で確定した型の分岐外への合流 (影束縛は除く)
- tcompound の要素型絞り込み
- hcall 共有ヘルパの型規則 (tz_* は round7 で int->int 化)
- 未注釈シグネチャの本体確定分推論 (呼出側からは推論しない)

あわせて後方互換ガード (単位多相な関数、影束縛、ゼロ多相、
注釈なし lit のみの不一致・raw の意図的受理=残FAIL) を
固定する。別名代入・tz_* の旧残FAIL は round7 で TH104 へ
追随した。失敗は FAIL 明示・非0終了。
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
    # --- 使用による絞り込み (アンカー拡張) ---
    expect_error("使用絞込: x+rcvt の後 x へ funits 代入は TH104",
                 "TH104",
                 base(prep_stmts=[
                     ('decl', 'x', ('lit', 100)),
                     ('decl', 'y', ('bin', '+', ('var', 'x'),
                                    ('rcvt', 0))),
                     ('assign', 'x', FU)]))
    expect_error("使用絞込: x を px と funits の両文脈で使うと TH104",
                 "TH104",
                 base(prep_stmts=[
                     ('decl', 'x', ('lit', 100)),
                     ('decl', 'y', ('bin', '+', ('var', 'x'),
                                    ('rcvt', 0))),
                     ('decl', 'z', ('bin', '+', ('var', 'x'), FU))]))
    expect_error("使用絞込: 条件使用の後 int 代入は TH104", "TH104",
                 base(prep_stmts=[
                     ('decl', 'x', ('lit', 1)),
                     ('if', ('var', 'x'), [], None),
                     ('assign', 'x', ('ppem',))]))
    expect_error("使用絞込: cast 入力使用の後異単位代入は TH104",
                 "TH104",
                 base(prep_stmts=[
                     ('decl', 'x', ('lit', 100)),
                     ('decl', 'y', ('cast2', 'px', ('var', 'x'),
                                    'funits')),
                     ('assign', 'x', PX)]))
    expect_error("使用絞込: tape 読出しの px 文脈後 funits 書込み",
                 "TH104",
                 base(prep_stmts=[
                     ('tape', 't', 4),
                     ('decl', 'y', ('bin', '+',
                                    ('tread', 't', ('lit', 0)),
                                    ('rcvt', 0))),
                     ('twrite', 't', ('lit', 1), FU)]))
    expect_error("確定違反: 型不明 < bool は TH023", "TH023",
                 base(prep_stmts=[
                     ('decl', 'x', ('lit', 1)),
                     ('decl', 'b', ('bin', '<', ('var', 'x'),
                                    ('lit', 1, 'bool')))]))

    # --- 分岐・ループ内確定型の合流 ---
    expect_error("分岐合流: if/else 異型代入は TH104", "TH104",
                 base(prep_stmts=[
                     ('decl', 'x', ('lit', 0)),
                     ('if', COND, [('assign', 'x', ('rcvt', 0))],
                      [('assign', 'x', ('ppem',))])]))
    expect_error("分岐合流: 分岐内代入後の分岐外異型代入は TH104",
                 "TH104",
                 base(prep_stmts=[
                     ('decl', 'x', ('lit', 0)),
                     ('if', COND, [('assign', 'x', ('rcvt', 0))], None),
                     ('assign', 'x', FU)]))
    expect_error("分岐合流: while 内代入後の異型代入は TH104",
                 "TH104",
                 base(prep_stmts=[
                     ('decl', 'x', ('lit', 0)),
                     ('while', COND, [('assign', 'x', ('rcvt', 0)),
                                      ('break',)]),
                     ('assign', 'x', FU)]))
    expect_error("分岐合流: for 本体と step の異型代入は TH104",
                 "TH104",
                 base(prep_stmts=[
                     ('decl', 'x', ('lit', 0)),
                     ('for', ('decl', 'i', ('lit', 0)), COND,
                      ('assign', 'x', FU),
                      [('assign', 'x', ('rcvt', 0))])]))
    expect_error("分岐合流: 分岐内使用絞込後の異型代入は TH104",
                 "TH104",
                 glyph_prog([
                     ('decl', 'x', ('lit', 0)),
                     ('if', COND,
                      [('decl', 'y', ('bin', '+', ('var', 'x'),
                                      ('rcvt', 0)))], None),
                     ('assign', 'x', FU)]))
    expect_error("分岐合流: tape 分岐書込み競合は TH104", "TH104",
                 base(prep_stmts=[
                     ('tape', 't', 4),
                     ('if', COND, [('twrite', 't', ('lit', 0), PX)],
                      [('twrite', 't', ('lit', 0), FU)])]))
    expect_error("分岐合流: 大域分岐代入は次グリフにも効く TH104",
                 "TH104",
                 base(prep_stmts=[('decl', 'g', ('lit', 0))],
                      glyphs=[
                          gen.GlyphProgram(
                              0x48, ops=list(OPS),
                              scalar_stmts=[
                                  ('if', COND,
                                   [('assign', 'g', ('rcvt', 0))],
                                   None)]),
                          gen.GlyphProgram(
                              0x49, ops=list(OPS),
                              scalar_stmts=[('assign', 'g', FU)])]))
    expect_ok("分岐合流ガード: if/else 同型代入は受理",
              base(prep_stmts=[
                  ('decl', 'x', ('lit', 0)),
                  ('if', COND, [('assign', 'x', ('rcvt', 0))],
                   [('assign', 'x', PX)]),
                  ('assign', 'x', PX)]))
    expect_ok("分岐合流ガード: 分岐内影束縛は外へ合流しない",
              glyph_prog([
                  ('decl', 'x', ('lit', 0)),
                  ('if', COND,
                   [('decl', 'x', ('lit', 0)),
                    ('assign', 'x', ('rcvt', 0))], None),
                  ('assign', 'x', FU)]))
    expect_ok("分岐合流ガード: 兄弟再宣言は新しい束縛",
              glyph_prog([('decl', 'x', ('rcvt', 0)),
                          ('decl', 'x', FU),
                          ('assign', 'x', FU)]))

    # --- tcompound 要素型絞り込み ---
    expect_error("tcompound: +=px 後 funits 書込みは TH104", "TH104",
                 base(prep_stmts=[
                     ('tape', 't', 4),
                     ('tcompound', 't', ('lit', 0), '+', ('rcvt', 0)),
                     ('twrite', 't', ('lit', 1), FU)]))
    expect_error("tcompound: &=int 後 px 書込みは TH104", "TH104",
                 base(prep_stmts=[
                     ('tape', 't', 4),
                     ('tcompound', 't', ('lit', 0), '&', ('lit', 1)),
                     ('twrite', 't', ('lit', 1), PX)]))
    expect_error("tcompound: *=px は結果型と要素型が両立せず TH104",
                 "TH104",
                 base(prep_stmts=[
                     ('tape', 't', 4),
                     ('tcompound', 't', ('lit', 0), '*', ('rcvt', 0))]))
    expect_error("tcompound: /=px は結果型と要素型が両立せず TH104",
                 "TH104",
                 base(prep_stmts=[
                     ('tape', 't', 4),
                     ('tcompound', 't', ('lit', 0), '/', ('rcvt', 0))]))
    expect_ok("tcompound ガード: %=px 後 px 書込みは受理",
              base(prep_stmts=[
                  ('tape', 't', 4),
                  ('tcompound', 't', ('lit', 0), '%', ('rcvt', 0)),
                  ('twrite', 't', ('lit', 1), PX)]))
    expect_ok("tcompound ガード: *=int は要素型を決め付けない",
              base(prep_stmts=[
                  ('tape', 't', 4),
                  ('tcompound', 't', ('lit', 0), '*', ('lit', 2,
                                                            'int')),
                  ('twrite', 't', ('lit', 1), PX)]))

    # --- hcall 型規則 ---
    expect_error("hcall: cast_px へ px 引数は TH104", "TH104",
                 base(prep_stmts=[
                     ('decl', 'y', ('hcall', 'cast_px',
                                    [('rcvt', 0), ('ppem',)]))]))
    expect_error("hcall: cast_px 結果へ funits 代入は TH104", "TH104",
                 base(prep_stmts=[
                     ('decl', 'y', ('hcall', 'cast_px',
                                    [('lit', 100), ('ppem',)])),
                     ('assign', 'y', FU)]))
    expect_error("hcall: cast_funits 第2引数 px は TH104", "TH104",
                 base(prep_stmts=[
                     ('decl', 'y', ('hcall', 'cast_funits',
                                    [PX, PX]))]))
    expect_error("hcall: bitop へ px 引数は TH104", "TH104",
                 base(prep_stmts=[
                     ('decl', 'y', ('hcall', 'bitop',
                                    [('rcvt', 0), ('lit', 1),
                                     ('lit', 0)]))]))
    expect_error("hcall: signed_tdiv px/funits は TH104", "TH104",
                 base(prep_stmts=[
                     ('decl', 'y', ('hcall', 'signed_tdiv',
                                    [('rcvt', 0), FU]))]))
    expect_error("hcall: lerp32 D0/D1 異単位は TH104", "TH104",
                 base(prep_stmts=[
                     ('decl', 'y', ('hcall', 'lerp32',
                                    [PX, FU, ('lit', 1),
                                     ('lit', 2)]))]))
    expect_error("hcall: mod_mul_div w が px は TH104", "TH104",
                 base(prep_stmts=[
                     ('decl', 'y', ('hcall', 'mod_mul_div',
                                    [FU, PX, ('lit', 2)]))]))
    expect_ok("hcall ガード: cast_px(funits, ppem) は受理",
              base(prep_stmts=[
                  ('decl', 'y', ('hcall', 'cast_px', [FU, ('ppem',)]),
                   'px')]))
    expect_ok("hcall ガード: signed_tdiv px/px は int",
              base(prep_stmts=[
                  ('decl', 'y', ('hcall', 'signed_tdiv',
                                 [PX, PX]), 'int')]))

    # --- 未注釈シグネチャ推論 (本体確定分のみ) ---
    expect_error("シグネチャ: 本体 px 使用へ funits 呼出は TH104",
                 "TH104",
                 base(functions={'f': {
                     'params': ['x'],
                     'body': [('return', ('bin', '+', ('var', 'x'),
                                          ('rcvt', 0)))]}},
                     prep_stmts=[('decl', 'y',
                                  ('call', 'f', [FU]))]))
    expect_error("シグネチャ: 推論戻り px へ funits 代入は TH104",
                 "TH104",
                 base(functions={'f': {
                     'params': ['x'],
                     'body': [('return', ('rcvt', 0))]}},
                     prep_stmts=[('decl', 'y',
                                  ('call', 'f', [('lit', 1)])),
                                 ('assign', 'y', FU)]))
    expect_error("シグネチャ: 確定 return 型競合は TH017", "TH017",
                 base(functions={'f': {
                     'params': [],
                     'body': [('if', COND,
                               [('return', ('rcvt', 0))],
                               [('return', FU)])]}}))
    expect_error("シグネチャ: 条件使用仮引数へ int 呼出は TH104",
                 "TH104",
                 base(functions={'f': {
                     'params': ['x'],
                     'body': [('if', ('var', 'x'),
                               [('return', ('lit', 1))],
                               [('return', ('lit', 0))])]}},
                     prep_stmts=[('decl', 'y',
                                  ('call', 'f', [('ppem',)]))]))
    expect_error("シグネチャ: 相互呼出経由の戻り型不一致は TH104",
                 "TH104",
                 base(functions={
                     'f': {'params': [],
                           'body': [('return',
                                     ('bin', '+', ('call', 'g', []),
                                      ('rcvt', 0)))]},
                     'g': {'params': [], 'body': [('return', FU)]}},
                     prep_stmts=[('decl', 'y', ('call', 'f', []))]))
    expect_ok("シグネチャガード: 恒等関数は単位多相のまま",
              base(functions={'f': {
                  'params': ['x'],
                  'body': [('return', ('var', 'x'))]}},
                  prep_stmts=[('decl', 'a', ('call', 'f', [PX])),
                              ('decl', 'b', ('call', 'f', [FU]))]))
    expect_ok("シグネチャガード: 多相加算関数は単位多相のまま",
              base(functions={'f': {
                  'params': ['x', 'y'],
                  'body': [('return', ('bin', '+', ('var', 'x'),
                                       ('var', 'y')))]}},
                  prep_stmts=[('decl', 'a', ('call', 'f', [PX, PX])),
                              ('decl', 'b', ('call', 'f', [FU, FU]))]))
    expect_ok("シグネチャガード: 代入で上書きした仮引数は推論しない",
              base(functions={'f': {
                  'params': ['x'],
                  'body': [('assign', 'x', ('rcvt', 0)),
                           ('return', ('var', 'x'))]}},
                  prep_stmts=[('decl', 'a', ('call', 'f', [FU]))]))

    # --- 残FAIL の明示 (意図的受理) ---
    expect_ok("残FAIL: 注釈なし lit のみの不一致は検査不能",
              base(prep_stmts=[
                  ('decl', 'a', ('lit', 100)),
                  ('decl', 'b', ('bin', '+', ('var', 'a'),
                                 ('lit', 10)))]))
    expect_ok("残FAIL: raw asm 内の単位は対象外",
              base(prep_stmts=[('raw', b'\x00')]))
    # round7 で tz_* カーソル int->int と別名代入 (値コピー等式)
    # を厳密化したため、旧残FAIL 2件は TH104 へ追随する
    # (詳細は test_k05_round7_types.py)。
    expect_error("round7: hcall tz_* へ px は TH104", "TH104",
                 base(prep_stmts=[
                     ('decl', 'y', ('hcall', 'tz_0', [PX]))]))
    expect_error("round7: 別名代入経由の不一致は TH104", "TH104",
                 base(prep_stmts=[
                     ('decl', 'y', ('lit', 0)),
                     ('decl', 'x', ('var', 'y')),
                     ('decl', 'z', ('bin', '+', ('var', 'y'),
                                    ('rcvt', 0))),
                     ('assign', 'x', FU)]))
    # prep_call は生値境界: 推論戻り型が int/px でも CVT 格納を
    # 弾かない (従来形式 test_integration2/3 の互換ガード。
    # round6 復旧で前担当の funits 要求 TH104 を撤回)。
    expect_ok("互換: prep_call int 戻り値の CVT 格納は受理",
              base(functions={'calc': {
                  'params': ['x'],
                  'body': [('return', ('bin', '&', ('var', 'x'),
                                       ('lit', 7)))]}},
                  prep_call=('calc', [300], 0)))
    expect_ok("互換: prep_call cast px 戻り値の CVT 格納は受理",
              base(functions={'c': {
                  'params': ['x'],
                  'body': [('return', ('cast', 'cpx',
                                       ('var', 'x')))]}},
                  prep_call=('c', [500], 0)))
    expect_ok("互換: prep_call bool 使用仮引数への生値2は受理",
              base(functions={'f': {
                  'params': ['x'],
                  'body': [('if', ('var', 'x'),
                            [('return', ('lit', 1))],
                            [('return', ('lit', 0))])]}},
                  prep_call=('f', [2], 0)))
    expect_error("境界: 注釈戻り px の prep_call CVT 格納は TH104",
                 "TH104",
                 base(functions={'c': {
                     'params': ['x'], 'return_type': 'px',
                     'body': [('return', ('cast', 'cpx',
                                          ('var', 'x')))]}},
                     prep_call=('c', [500], 0)))
    expect_ok("互換: ゼロ多相比較は受理",
              base(prep_stmts=[
                  ('decl', 'a', PX),
                  ('decl', 'b', ('bin', '>', ('var', 'a'),
                                 ('lit', 0)))]))

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
