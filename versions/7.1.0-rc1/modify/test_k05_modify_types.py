#!/usr/bin/env python3
"""K05 round3: Modify 直接 Program API のスカラー単位型検査テスト。

任意の型注釈 (decl/lit/tape/top_tapes の末尾要素、関数の
param_types/return_type) と、型が確定するノード (cast2/rcvt/ppem/
比較・論理/旧 cast) からの推論で、仕様3.4/3.5 の単位不一致が
診断になることを固定する。あわせて後方互換 (注釈なし従来形式の
受理、注釈付き/なしで生成バイト列同一、呼出側 Program 不変、
ソース経路 Program の誤診断なし) を確認する。

注釈も確定アンカーも無い単位不一致は依然として素通りする
(残FAIL)。その意図的受理も末尾で明示して固定する。
失敗は FAIL 明示・非0終了。
"""
from __future__ import annotations

import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import generate as gen          # noqa: E402
import modify_proto as mp       # noqa: E402
import source as srcmod         # noqa: E402

DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT = mp.open_input(DEJAVU)
RESULTS: list[tuple[str, bool, str]] = []

OPS = [("align", ("stem", "Leftmost")), ("align", ("edge", "Baseline"))]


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


def expect_ok(name: str, prog):
    try:
        g = gen.generate_payload(FONT, mp.ModifyConfig(), prog)
    except Exception as e:  # noqa: BLE001
        check(name, False, f"(例外 {type(e).__name__}: {e})")
        return None
    check(name, True, f"(helpers={g.helpers} warnings={g.warnings})")
    return g


def main() -> int:
    # --- 注釈による検査 ---
    expect_ok("注釈: px 同士の加算と decl 注釈一致",
              base(prep_stmts=[
                  ('decl', 'a', ('lit', 64), 'px'),
                  ('decl', 'b', ('bin', '+', ('var', 'a'),
                                 ('lit', 64, 'px')), 'px')]))
    expect_error("注釈: px + funits は TH104", "TH104",
                 base(prep_stmts=[
                     ('decl', 'a', ('lit', 64), 'px'),
                     ('decl', 'b', ('bin', '+', ('var', 'a'),
                                    ('lit', 10, 'funits')))]))
    expect_error("注釈: decl 初期化の型不一致は TH104", "TH104",
                 base(prep_stmts=[('decl', 'a', ('lit', 10, 'funits'),
                                   'px')]))
    expect_error("注釈: 代入の型不一致は TH104", "TH104",
                 base(prep_stmts=[('decl', 'a', ('lit', 64), 'px'),
                                  ('assign', 'a', ('lit', 10, 'frames'))]))
    expect_error("注釈: 未知の型名は TH051", "TH051",
                 base(prep_stmts=[('decl', 'a', ('lit', 1), 'bogus')]))
    expect_error("注釈: 型名でない注釈は TH073", "TH073",
                 base(prep_stmts=[('decl', 'a', ('lit', 1), 123)]))
    expect_error("注釈: bool リテラル値 2 は TH104", "TH104",
                 base(prep_stmts=[('decl', 'a', ('lit', 2, 'bool'))]))
    expect_error("注釈: 単位型同士の乗算は TH104", "TH104",
                 base(prep_stmts=[('decl', 'a', ('bin', '*',
                                                 ('lit', 64, 'px'),
                                                 ('lit', 2, 'px')))]))
    expect_ok("注釈: px * int と px / px -> int",
              base(prep_stmts=[
                  ('decl', 'a', ('bin', '*', ('lit', 64, 'px'),
                                 ('lit', 2, 'int')), 'px'),
                  ('decl', 'n', ('bin', '/', ('var', 'a'),
                                 ('lit', 64, 'px')), 'int')]))
    expect_error("注釈: px / px の結果を px へ代入は TH104", "TH104",
                 base(prep_stmts=[
                     ('decl', 'a', ('lit', 64), 'px'),
                     ('assign', 'a', ('bin', '/', ('var', 'a'),
                                      ('lit', 64, 'px')))]))
    expect_error("注釈: 異単位比較は TH023", "TH023",
                 base(prep_stmts=[('decl', 'b', ('bin', '==',
                                                 ('lit', 64, 'px'),
                                                 ('lit', 10, 'funits')))]))
    expect_error("注釈: 単位型と int 注釈リテラルの比較は TH038",
                 "TH038",
                 base(prep_stmts=[('decl', 'b', ('bin', '==',
                                                 ('lit', 64, 'px'),
                                                 ('lit', 0, 'int')))]))
    expect_ok("注釈なし lit 0 との比較はゼロ多相として受理",
              base(prep_stmts=[('decl', 'a', ('lit', 64), 'px'),
                               ('decl', 'b', ('bin', '>', ('var', 'a'),
                                              ('lit', 0)), 'bool')]))
    expect_error("注釈: bool 順序比較は TH023", "TH023",
                 base(prep_stmts=[('decl', 'b', ('bin', '<',
                                                 ('lit', 1, 'bool'),
                                                 ('lit', 0, 'bool')))]))
    expect_error("注釈: '!' の非 bool 適用は TH024", "TH024",
                 base(prep_stmts=[('decl', 'b', ('un', '!',
                                                 ('lit', 64, 'px')))]))
    expect_error("注釈: 単項 '-' の bool 適用は TH024", "TH024",
                 base(prep_stmts=[('decl', 'b', ('un', '-',
                                                 ('lit', 1, 'bool')))]))
    expect_error("注釈: 'and' の非 bool オペランドは TH104", "TH104",
                 base(prep_stmts=[('decl', 'b', ('and', ('lit', 1, 'int'),
                                                 ('lit', 1, 'bool')))]))
    expect_error("注釈: 単位型へのビット演算は TH104", "TH104",
                 base(prep_stmts=[('decl', 'a', ('bin', '&',
                                                 ('lit', 64, 'px'),
                                                 ('lit', 1, 'int')))]))
    expect_error("注釈: int 条件は TH107", "TH107",
                 base(prep_stmts=[('decl', 'a', ('lit', 1), 'int'),
                                  ('if', ('var', 'a'), [], None)]))
    expect_ok("注釈なし lit 条件は従来どおり受理 (型不明)",
              base(prep_stmts=[('if', ('lit', 1), [], None)]))

    # --- tape 要素型 ---
    expect_error("注釈: tape 要素型と書込み不一致は TH104", "TH104",
                 base(prep_stmts=[('tape', 't', 4, 'px'),
                                  ('twrite', 't', ('lit', 0),
                                   ('lit', 10, 'funits'))]))
    expect_ok("注釈: tape 要素型と読出し型の一致",
              base(prep_stmts=[('tape', 't', 4, 'px'),
                               ('twrite', 't', ('lit', 0), ('lit', 64, 'px')),
                               ('decl', 'a', ('tread', 't', ('lit', 0)),
                                'px')]))
    expect_error("注釈: tape 添字の単位型は TH104", "TH104",
                 base(prep_stmts=[('tape', 't', 4, 'px'),
                                  ('decl', 'a',
                                   ('tread', 't', ('lit', 1, 'px')))]))
    expect_error("注釈: top_tapes 要素型と prep tape 注釈の競合は TH104",
                 "TH104",
                 base(top_tapes=[('t', 4, 'px')],
                      prep_stmts=[('tape', 't', 4, 'funits')]))
    expect_error("注釈: tcompound 結果型不一致 (px /= px) は TH104",
                 "TH104",
                 base(prep_stmts=[('tape', 't', 4, 'px'),
                                  ('tcompound', 't', ('lit', 0), '/',
                                   ('lit', 64, 'px'))]))

    # --- 関数シグネチャ注釈 ---
    fn_px = {'params': ['x'], 'param_types': ['px'],
             'return_type': 'px', 'body': [('return', ('var', 'x'))]}
    expect_ok("注釈: 関数引数・戻り型の一致",
              base(functions={'f': fn_px},
                   prep_stmts=[('decl', 'y',
                                ('call', 'f', [('lit', 64, 'px')]), 'px')]))
    expect_error("注釈: 関数引数の型不一致は TH104", "TH104",
                 base(functions={'f': fn_px},
                      prep_stmts=[('decl', 'y',
                                   ('call', 'f',
                                    [('lit', 10, 'funits')]))]))
    expect_error("注釈: return の型不一致は TH017", "TH017",
                 base(functions={'f': {
                     'params': [], 'return_type': 'px',
                     'body': [('return', ('lit', 10, 'funits'))]}}))
    expect_error("注釈: return_type=void と値 return の不一致は TH021",
                 "TH021",
                 base(functions={'f': {
                     'params': [], 'return_type': 'void',
                     'body': [('return', ('lit', 1))]}}))
    expect_error("注釈: param_types 長不一致は TH073", "TH073",
                 base(functions={'f': {
                     'params': ['x'], 'param_types': ['px', 'int'],
                     'body': [('return', ('var', 'x'))]}}))
    expect_error("注釈: prep_call 戻り px を CVT (funits) へは TH104",
                 "TH104",
                 base(functions={'f': fn_px}, prep_call=('f', [64], 0)))
    expect_error("注釈: prep_call bool 引数生値 2 は TH104", "TH104",
                 base(functions={'f': {
                     'params': ['x'], 'param_types': ['bool'],
                     'body': [('returnvoid',)]}},
                     prep_call=('f', [2], None)))

    # --- dyn_shift (Shift 変位は px) ---
    expect_error("注釈: dyn_shift 変位 funits は TH104", "TH104",
                 glyph_prog([('dyn_shift', (0,), 0, ('lit', 10, 'funits'))]))
    expect_ok("注釈: dyn_shift 変位 px は受理",
              glyph_prog([('dyn_shift', (0,), 0, ('lit', 64, 'px'))]))

    # --- 注釈なしでも推論できる範囲 ---
    expect_error("推論: cast2 で型付けされた変数への異単位代入は TH104",
                 "TH104",
                 base(prep_stmts=[
                     ('decl', 'a', ('cast2', 'px', ('lit', 100), 'funits')),
                     ('assign', 'a',
                      ('cast2', 'funits', ('lit', 64), 'px'))]))
    expect_error("推論: rcvt (px) + funits 注釈は TH104", "TH104",
                 base(prep_stmts=[('decl', 'a', ('bin', '+', ('rcvt', 0),
                                                 ('lit', 10, 'funits')))]))
    expect_error("推論: cast2 入力の確定型不一致は TH104", "TH104",
                 base(prep_stmts=[
                     ('decl', 'a', ('cast2', 'px', ('lit', 64, 'px'),
                                    'funits'))]))
    expect_error("推論: 旧 cast cpx への px 入力は TH104", "TH104",
                 base(prep_stmts=[('decl', 'a', ('cast', 'cpx',
                                                 ('lit', 64, 'px')))]))
    expect_error("推論: dyn_shift 変位 cast2 funits は TH104", "TH104",
                 glyph_prog([('dyn_shift', (0,), 0,
                              ('cast2', 'funits', ('lit', 64), 'px'))]))
    expect_error("推論: tape 書込みで型付け後の異単位書込みは TH104",
                 "TH104",
                 base(prep_stmts=[
                     ('tape', 't', 4),
                     ('twrite', 't', ('lit', 0),
                      ('cast2', 'px', ('lit', 100), 'funits')),
                     ('twrite', 't', ('lit', 1), ('lit', 10, 'frames'))]))
    expect_error("推論: 大域型はグリフ代入にも効く (TH104)", "TH104",
                 base(prep_stmts=[('decl', 'g', ('lit', 64), 'px')],
                      glyphs=[gen.GlyphProgram(
                          0x48, ops=list(OPS),
                          scalar_stmts=[('assign', 'g',
                                         ('lit', 10, 'funits'))])]))
    expect_ok("推論: 兄弟再宣言は新しい束縛 (型競合しない)",
              glyph_prog([
                  ('decl', 'x', ('cast2', 'px', ('lit', 100), 'funits')),
                  ('decl', 'x', ('cast2', 'funits', ('lit', 64), 'px')),
                  ('assign', 'x', ('lit', 10, 'funits'))]))
    expect_ok("推論: ppem は int (比較・算術)",
              base(prep_stmts=[
                  ('decl', 'b', ('bin', '>', ('ppem',), ('lit', 8, 'int')),
                   'bool')]))

    # --- 後方互換: 生成バイト列同一・呼出側不変 ---
    annotated = base(
        functions={'f': fn_px},
        top_tapes=[('t', 4, 'px')],
        prep_stmts=[('decl', 'g', ('lit', 64), 'px'),
                    ('twrite', 't', ('lit', 0), ('var', 'g'))],
        glyphs=[gen.GlyphProgram(
            0x48, ops=list(OPS),
            scalar_stmts=[('decl', 'y',
                           ('call', 'f', [('tread', 't', ('lit', 0))]),
                           'px'),
                          ('dyn_shift', (0,), 0, ('var', 'y'))])])
    plain = base(
        functions={'f': {'params': ['x'],
                         'body': [('return', ('var', 'x'))]}},
        top_tapes=[('t', 4)],
        prep_stmts=[('decl', 'g', ('lit', 64)),
                    ('twrite', 't', ('lit', 0), ('var', 'g'))],
        glyphs=[gen.GlyphProgram(
            0x48, ops=list(OPS),
            scalar_stmts=[('decl', 'y',
                           ('call', 'f', [('tread', 't', ('lit', 0))])),
                          ('dyn_shift', (0,), 0, ('var', 'y'))])])
    before = copy.deepcopy(annotated)
    g_ann = expect_ok("互換: 注釈付きプログラム生成", annotated)
    g_plain = expect_ok("互換: 注釈なし従来プログラム生成", plain)
    check("互換: 注釈の有無で生成バイト列同一",
          g_ann is not None and g_plain is not None
          and g_ann.payload.fpgm == g_plain.payload.fpgm
          and g_ann.payload.prep == g_plain.payload.prep
          and g_ann.payload.glyph_instr == g_plain.payload.glyph_instr
          and g_ann.payload.cvt == g_plain.payload.cvt
          and g_ann.payload.new_storage == g_plain.payload.new_storage
          and g_ann.payload.max_stack == g_plain.payload.max_stack)
    check("互換: 呼出側 Program は変更されない (注釈保持)",
          annotated == before
          and annotated.prep_stmts[0] == ('decl', 'g', ('lit', 64), 'px')
          and annotated.functions['f'].get('return_type') == 'px')

    # --- ソース経路 Program を誤って弾かない ---
    text = ('tokens { val W = 240.funits; } '
            'fpgm { fn addpx(p: px) -> px { return p + 1.px; } } '
            'prep { var g: px = 2.px; tape<px, 4> gt; gt[0] = g; } '
            'glyph("H") { VerticalPair.Leftmost.Width.'
            'ConstrainTo(Tokens.W); Baseline.AlignToGrid(); '
            'compute { var x: px = addpx(g); '
            'var f: funits = cast<funits>(x); var b: bool = x > 0.px; '
            'tape<funits, 2> lt; lt[0] = f; if (b) { x = x + gt[0]; } '
            'var i: int = 0; while (i < 2) { i = i + 1; } '
            'var n: int = cast<int>(f); var q: int = f / 10.funits; } '
            'Baseline.ShiftY(1.px); }')
    try:
        prog = srcmod.program_from_source(FONT, text, mp.ModifyConfig())
        expect_ok("互換: 型付きソース経路 Program", prog)
    except Exception as e:  # noqa: BLE001
        check("互換: 型付きソース経路 Program", False,
              f"(例外 {type(e).__name__}: {e})")

    # --- 残FAIL の明示: 注釈も確定アンカーも無ければ素通りする ---
    expect_ok("残FAIL(意図的受理): 注釈なし単位不一致は検査不能",
              base(prep_stmts=[('decl', 'a', ('lit', 100)),
                               ('decl', 'b', ('bin', '+', ('var', 'a'),
                                              ('lit', 10)))]))

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
