#!/usr/bin/env python3
"""K05 残: Modify 直接 generate.Program API の型・整合検証テスト。

ソース型検査を通らない直接 API へ不正な型・値域・整合の入力を
渡したとき、黙って誤生成したり TypeError/KeyError/IndexError 等の
生例外で落ちたりせず、GenerateError の診断 (原則 TH073、仕様固有
コードがあるものはそのコード) になることを固定する。あわせて
正当な直接 API 形式 (hcall・大きな prep_call 引数・cast2・void
関数の exprpop 等) が引き続き生成できることを確認する。
失敗は FAIL 明示・非0終了。
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import generate as gen          # noqa: E402
import modify_proto as mp       # noqa: E402
import source as srcmod         # noqa: E402

DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT = mp.open_input(DEJAVU)
RESULTS: list[tuple[str, bool, str]] = []


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def base() -> gen.Program:
    return gen.Program(
        glyphs=[gen.GlyphProgram(0x48, ops=[
            ("align", ("stem", "Leftmost")),
            ("align", ("stem", "Rightmost")),
            ("align", ("edge", "Baseline")),
        ])],
        cvt=[200])


def expect_error(name: str, code: str, prog, config=None) -> None:
    try:
        gen.generate_payload(FONT, config or mp.ModifyConfig(), prog)
    except mp.ModifyError as e:
        check(name, e.code == code, f"({e.code}: {e.message})")
    except Exception as e:  # noqa: BLE001
        check(name, False, f"(想定外例外 {type(e).__name__}: {e})")
    else:
        check(name, False, "(エラーにならなかった)")


def expect_ok(name: str, prog, config=None):
    try:
        g = gen.generate_payload(FONT, config or mp.ModifyConfig(), prog)
    except Exception as e:  # noqa: BLE001
        check(name, False, f"(例外 {type(e).__name__}: {e})")
        return None
    check(name, True, f"(helpers={g.helpers} warnings={g.warnings})")
    return g


def mut(fn):
    p = base()
    fn(p)
    return p


def main() -> int:
    # --- 正当形式は生成できる (対照) ---
    expect_ok("対照: 基本プログラム", base())
    expect_ok("対照: 空プログラム", gen.Program())
    expect_ok("対照: Shift軸は固有軸と異なっても可 (仕様3.6)",
              mut(lambda p: (setattr(p.glyphs[0], 'ignore_dof', True),
                             setattr(p.glyphs[0], 'ops',
                                     [("shift", ("edge", "Baseline"),
                                       0, 64)]))))
    g = expect_ok("対照: hcall schrage (1引数) はヘルパ生成込み",
                  mut(lambda p: setattr(
                      p, 'prep_stmts',
                      [('decl', 'x',
                        ('hcall', 'schrage', [('lit', 5)]))])))
    check("hcall ヘルパが依存閉包に入る",
          g is not None and 'schrage' in g.helpers
          and 'tdiv_pos' in g.helpers, f"({g.helpers if g else None})")
    expect_ok("対照: prep_call 大きな引数 (int32)",
              mut(lambda p: (setattr(p, 'functions', {
                  "f": {"params": ["x"],
                        "body": [("return", ("var", "x"))]}}),
                  setattr(p, 'prep_call', ("f", [100000], 0)))))
    expect_ok("対照: void 関数の exprpop",
              mut(lambda p: (setattr(p, 'functions', {
                  "f": {"params": [], "body": [("returnvoid",)]}}),
                  setattr(p, 'prep_stmts', [('exprpop', ('call', 'f', []))]))))
    expect_ok("対照: cast2 認可組合せ",
              mut(lambda p: setattr(p, 'prep_stmts', [
                  ('decl', 'x', ('cast2', 'px', ('lit', 100), 'funits')),
                  ('decl', 'y', ('cast2', 'int', ('lit', 100), 'frames'))])))
    expect_ok("対照: 大域変数をグリフ/関数から読む",
              mut(lambda p: (setattr(p, 'prep_stmts',
                                     [('decl', 'g', ('lit', 7))]),
                             setattr(p.glyphs[0], 'scalar_stmts',
                                     [('decl', 'y', ('var', 'g'))]))))
    # ソース経路の Program が検証で弾かれないこと
    try:
        prog = srcmod.program_from_source(
            FONT,
            'glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
            'VerticalPair.Rightmost.AlignToGrid(); '
            'Baseline.AlignToGrid(); }',
            mp.ModifyConfig())
        expect_ok("対照: ソース経路 Program", prog)
    except Exception as e:  # noqa: BLE001
        check("対照: ソース経路 Program", False,
              f"(例外 {type(e).__name__}: {e})")

    # --- Program / GlyphProgram の型 ---
    expect_error("program=None はTH073", "TH073", None)
    expect_error("program=dict はTH073", "TH073", {})
    try:
        gen.generate_payload(FONT, None, base())
        check("config=None はTH073", False, "(エラーなし)")
    except mp.ModifyError as e:
        check("config=None はTH073", e.code == "TH073", f"({e.code})")
    expect_error("glyphs=str はTH073", "TH073",
                 mut(lambda p: setattr(p, 'glyphs', "H")))
    expect_error("glyph=dict はTH073", "TH073",
                 mut(lambda p: setattr(p, 'glyphs', [{'unicode_cp': 0x48}])))
    expect_error("未知フィールドはTH073", "TH073",
                 mut(lambda p: setattr(p, 'cvt_values', [1])))
    expect_error("unicode_cp=float はTH073", "TH073",
                 mut(lambda p: setattr(p.glyphs[0], 'unicode_cp', 72.0)))
    expect_error("unicode_cp=bool はTH073", "TH073",
                 mut(lambda p: setattr(p.glyphs[0], 'unicode_cp', True)))
    expect_error("unicode_cp 範囲外はTH071", "TH071",
                 mut(lambda p: setattr(p.glyphs[0], 'unicode_cp', 0x110000)))
    expect_error("unicode_cp 重複はTH073", "TH073",
                 mut(lambda p: p.glyphs.append(
                     gen.GlyphProgram(0x48, ignore_dof=True))))
    expect_error("ignore_dof=str はTH073", "TH073",
                 mut(lambda p: setattr(p.glyphs[0], 'ignore_dof', "yes")))
    expect_error("uses_stab=str はTH073", "TH073",
                 mut(lambda p: setattr(p, 'uses_stab', "yes")))
    expect_error("max_stack=0 はTH073", "TH073",
                 mut(lambda p: setattr(p, 'max_stack', 0)))
    expect_error("max_stack=257 はTH073", "TH073",
                 mut(lambda p: setattr(p, 'max_stack', 257)))
    expect_error("max_stack=str はTH073", "TH073",
                 mut(lambda p: setattr(p, 'max_stack', "256")))
    expect_error("warnings=str はTH073", "TH073",
                 mut(lambda p: setattr(p, 'warnings', "TH203")))
    expect_error("warnings 致命コードはTH073", "TH073",
                 mut(lambda p: setattr(p, 'warnings', ["TH002"])))

    # --- cvt / metrics / kerning / top_tapes ---
    expect_error("cvt=str要素はTH073", "TH073",
                 mut(lambda p: setattr(p, 'cvt', ["200"])))
    expect_error("cvt=float はTH073", "TH073",
                 mut(lambda p: setattr(p, 'cvt', [200.5])))
    expect_error("cvt int16範囲外はTH063", "TH063",
                 mut(lambda p: setattr(p, 'cvt', [40000])))
    expect_error("metrics gid範囲外はTH071", "TH071",
                 mut(lambda p: setattr(p, 'metrics', {999999: (100, 0)})))
    expect_error("metrics advance負はTH073", "TH073",
                 mut(lambda p: setattr(p, 'metrics', {10: (-1, 0)})))
    expect_error("metrics 形式不正はTH073", "TH073",
                 mut(lambda p: setattr(p, 'metrics', {10: (100,)})))
    expect_error("kerning gid範囲外はTH071", "TH071",
                 mut(lambda p: setattr(p, 'kerning', [(999999, 10, 50)])))
    expect_error("kerning 値範囲外はTH073", "TH073",
                 mut(lambda p: setattr(p, 'kerning', [(10, 11, 40000)])))
    expect_error("kerning 重複ペアはTH073", "TH073",
                 mut(lambda p: setattr(
                     p, 'kerning', [(10, 11, 50), (10, 11, -50)])))
    expect_error("top_tapes 長さstrはTH073", "TH073",
                 mut(lambda p: setattr(p, 'top_tapes', [("t", "4")])))
    expect_error("top_tapes 長さboolはTH073", "TH073",
                 mut(lambda p: setattr(p, 'top_tapes', [("t", True)])))
    expect_error("top_tapes 名前intはTH073", "TH073",
                 mut(lambda p: setattr(p, 'top_tapes', [(3, 4)])))

    # --- ops ---
    for name, ops in [
            ("未知op", [("frobnicate", 1, 2)]),
            ("op空", [()]),
            ("op文字列", ["align"]),
            ("align引数不足", [("align",)]),
            ("align余分な要素", [("align", ("edge", "Baseline"), "x")]),
            ("align対象種別不正", [("align", ("bogus", "Baseline"))]),
            ("align pt方向不正", [("align", ("pt", 0, "Sideways"))]),
            ("align raw負", [("align", ("raw", -1))]),
            ("align raw範囲外", [("align", ("raw", 9999))]),
            ("constrain次元不一致", [("constrain", "Leftmost", "Height", 0)]),
            ("constrain rel_cvt float",
             [("constrain", "Leftmost", "Width", 0.0)]),
            ("constrain余分な要素",
             [("constrain", "Leftmost", "Width", 0, "x")]),
            ("shift対象不正", [("shift", ("stem", "Leftmost"), 0, 64)]),
            ("shift_pts空", [("shift_pts", [], 0, 64)]),
            ("shift_pts重複点", [("shift_pts", [0, 0], 0, 64)]),
            ("align_pts空", [("align_pts", [], 0)]),
            ("align_pair空outer", [("align_pair", [], [1], 0)]),
            ("align_pair重なり", [("align_pair", [0, 1], [1, 2], 0)]),
            ("constrain_pts重なり", [("constrain_pts", [0], [0], 0, 0)]),
            ("touch_pts空", [("touch_pts", [], 0)]),
            ("interp参照重複", [("interp", 0, 1, 1, 0)]),
            ("interp余分な要素", [("interp", 0, 1, 2, 0, "x")]),
            ("curve_align方向不正", [("curve_align", 0, "Sideways")]),
            ("curve_align輪郭str", [("curve_align", "0", "Top")]),
            ("when点bool", [("when", True, 0, [(10, 20)], 64)]),
    ]:
        expect_error(f"op {name} はTH073", "TH073",
                     mut(lambda p, ops=ops: (
                         setattr(p.glyphs[0], 'ignore_dof', True),
                         setattr(p.glyphs[0], 'ops', ops))))

    # --- 関数 / prep_call ---
    expect_error("functions=list はTH073", "TH073",
                 mut(lambda p: setattr(p, 'functions', [])))
    expect_error("関数定義非dictはTH073", "TH073",
                 mut(lambda p: setattr(p, 'functions', {"f": 42})))
    expect_error("関数 params欠落はTH073", "TH073",
                 mut(lambda p: setattr(
                     p, 'functions', {"f": {"body": [("return", ("lit", 1))]}})))
    expect_error("関数 body欠落はTH073", "TH073",
                 mut(lambda p: setattr(
                     p, 'functions', {"f": {"params": []}})))
    expect_error("関数 未知キーはTH073", "TH073",
                 mut(lambda p: setattr(p, 'functions', {
                     "f": {"params": [], "body": [], "bogus": 1}})))
    expect_error("関数 params=str はTH073", "TH073",
                 mut(lambda p: setattr(p, 'functions', {
                     "f": {"params": "xy", "body": [("return", ("lit", 1))]}})))
    expect_error("関数 引数名重複はTH073", "TH073",
                 mut(lambda p: setattr(p, 'functions', {
                     "f": {"params": ["x", "x"],
                           "body": [("return", ("var", "x"))]}})))
    expect_error("関数名ヘルパ衝突はTH073", "TH073",
                 mut(lambda p: setattr(p, 'functions', {
                     "signed_tdiv": {"params": [],
                                     "body": [("return", ("lit", 1))]}})))
    expect_error("呼出引数数不一致はTH073", "TH073",
                 mut(lambda p: setattr(p, 'functions', {
                     "f": {"params": ["x"], "body": [("return", ("var", "x"))]},
                     "g": {"params": [], "body": [
                         ("return", ("call", "f",
                                     [("lit", 1), ("lit", 2)]))]}})))
    expect_error("void関数を値使用はTH073", "TH073",
                 mut(lambda p: (setattr(p, 'functions', {
                     "f": {"params": [], "body": [("returnvoid",)]}}),
                     setattr(p, 'prep_stmts',
                             [('decl', 'x', ('call', 'f', []))]))))
    expect_error("値return落下経路混在はTH073", "TH073",
                 mut(lambda p: setattr(p, 'functions', {
                     "f": {"params": [], "body": [
                         ("if", ("lit", 1), [("return", ("lit", 1))],
                          None)]}})))
    expect_error("return/returnvoid混在はTH073", "TH073",
                 mut(lambda p: setattr(p, 'functions', {
                     "f": {"params": [], "body": [
                         ("if", ("lit", 1), [("return", ("lit", 1))],
                          [("returnvoid",)])]}})))
    expect_error("prep_call引数数不一致はTH073", "TH073",
                 mut(lambda p: (setattr(p, 'functions', {
                     "f": {"params": ["x", "y"],
                           "body": [("return", ("var", "x"))]}}),
                     setattr(p, 'prep_call', ("f", [1], None)))))
    expect_error("prep_call引数strはTH073", "TH073",
                 mut(lambda p: (setattr(p, 'functions', {
                     "f": {"params": ["x"],
                           "body": [("return", ("var", "x"))]}}),
                     setattr(p, 'prep_call', ("f", ["1"], None)))))
    expect_error("prep_call void関数CVT書込みはTH073", "TH073",
                 mut(lambda p: (setattr(p, 'functions', {
                     "f": {"params": [], "body": [("returnvoid",)]}}),
                     setattr(p, 'prep_call', ("f", [], 0)))))

    # --- スカラー AST ---
    for name, code, stmts in [
            ("未知文", "TH073", [("frobnicate", 1)]),
            ("文文字列", "TH073", ["decl"]),
            ("decl引数不足", "TH073", [("decl", "x")]),
            ("lit文字列", "TH073", [("decl", "x", ("lit", "1"))]),
            ("lit int32範囲外", "TH073", [("decl", "x", ("lit", 2 ** 40))]),
            ("lit bool", "TH073", [("decl", "x", ("lit", True))]),
            ("未宣言var", "TH073", [("decl", "x", ("var", "nope"))]),
            ("未宣言assign", "TH073", [("assign", "nope", ("lit", 1))]),
            ("bin演算子不正", "TH073",
             [("decl", "x", ("bin", "**", ("lit", 2), ("lit", 3)))]),
            ("un演算子不正", "TH073", [("decl", "x", ("un", "~", ("lit", 2)))]),
            ("cast種別不正", "TH073",
             [("decl", "x", ("cast", "bogus", ("lit", 2)))]),
            ("cast2対象型未知", "TH051",
             [("decl", "x", ("cast2", "bogus", ("lit", 2), "int"))]),
            ("cast2未認可組合せ", "TH104",
             [("decl", "x", ("cast2", "frames", ("lit", 2), "px"))]),
            ("hcall未知ヘルパ", "TH073",
             [("decl", "x", ("hcall", "nope", [("lit", 1)]))]),
            ("hcall引数数不一致", "TH073",
             [("decl", "x", ("hcall", "signed_tdiv", [("lit", 1)]))]),
            ("rcvt範囲外", "TH073", [("decl", "x", ("rcvt", 99))]),
            ("rcvt負", "TH073", [("decl", "x", ("rcvt", -1))]),
            ("tread未宣言tape", "TH073",
             [("decl", "x", ("tread", "nope", ("lit", 0)))]),
            ("prep内return", "TH073", [("return", ("lit", 1))]),
            ("breakループ外", "TH073", [("break",)]),
            ("raw文字列", "TH073", [("raw", "abc")]),
            ("prep内dyn_shift", "TH073",
             [("dyn_shift", (0,), 0, ("lit", 64))]),
            ("if引数不足", "TH073",
             [("if", ("lit", 1), [("decl", "x", ("lit", 1))])]),
            ("tape入れ子宣言", "TH045",
             [("if", ("lit", 1), [("tape", "t", 4)], None)]),
    ]:
        expect_error(f"AST {name} は{code}", code,
                     mut(lambda p, stmts=stmts: setattr(
                         p, 'prep_stmts', stmts)))
    expect_error("AST 文リストtupleはTH073", "TH073",
                 mut(lambda p: setattr(
                     p, 'prep_stmts', (('decl', 'x', ('lit', 1)),))))
    expect_error("AST 文ノードlistはTH073", "TH073",
                 mut(lambda p: setattr(
                     p, 'prep_stmts', [['decl', 'x', ('lit', 1)]])))
    expect_error("AST fn内tapeはTH045", "TH045",
                 mut(lambda p: setattr(p, 'functions', {
                     "f": {"params": [], "body": [
                         ("tape", "t", 4), ("return", ("lit", 1))]}})))
    expect_error("AST dyn_shift空点はTH073", "TH073",
                 mut(lambda p: setattr(p.glyphs[0], 'scalar_stmts',
                                       [("dyn_shift", (), 0, ("lit", 64))])))
    expect_error("stab_shift適用先なしはTH073", "TH073",
                 gen.Program(stab_shift=(0, 0, 64)))
    expect_error("stab例外重複点はTH073", "TH073",
                 mut(lambda p: setattr(p.glyphs[0], 'stab', {
                     "interval": 10,
                     "exceptions": [([0, 0], 32, None)]})),
                 config=mp.ModifyConfig(stab_host_time="relocate"))
    # 循環参照 AST
    cyc = []
    cyc.append(("decl", "x", ("bin", "+", ("lit", 1), ("lit", 2))))
    cyc.append(("if", ("lit", 1), cyc, None))
    expect_error("循環参照ASTはTH073", "TH073",
                 mut(lambda p: setattr(p, 'prep_stmts', cyc)))

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
