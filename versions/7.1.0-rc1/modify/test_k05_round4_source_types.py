#!/usr/bin/env python3
"""K05 round4: ソース経路が型注釈付き AST を出すことのテスト。

fullpath._scalar_stmts(typed=True) が decl/lit/tape 注釈を、
source.program_from_source が関数 param_types/return_type と
top_tapes 要素型を伝播し、generate._validate_program が
ソース検証後も単位整合を再検査できることを固定する。
あわせて後方互換 (注釈除去形と生成バイト列同一、untyped 内部
AST 不変、ゼロ多相 lit 0 の無注釈、兄弟ブロック再宣言の受理)
を確認する。

直接 API で注釈も確定アンカーも無い単位不一致は依然として
素通りする (残FAIL)。その意図的受理も末尾で明示して固定する。
失敗は FAIL 明示・非0終了。
"""
from __future__ import annotations

import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import generate as gen          # noqa: E402
import modify_proto as mp       # noqa: E402
import source as srcmod         # noqa: E402
import fullpath                 # noqa: E402

DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT = mp.open_input(DEJAVU)
RESULTS: list[tuple[str, bool, str]] = []

GLYPH = ('glyph("H") { VerticalPair.Leftmost.Width.'
         'ConstrainTo(Tokens.W); Baseline.AlignToGrid(); %s }')
TOKENS = 'tokens { val W = 240.funits; %s } '

MAIN_SRC = (
    'tokens { val W = 240.funits; const C = 3.px; } '
    'fpgm { fn addpx(p: px) -> px { return p + 1.px; } '
    'fn touch(x: int) { var y: int = x + 1; } } '
    'tape<funits, 2> tt; '
    'prep { var g: px = 2.px; var a = 100.funits; var c = Tokens.C; '
    'var b: bool = g == 0; tape<px, 4> gt; gt[0] = g; tt[0] = a; '
    'touch(1); } '
    'glyph("H") { VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); '
    'Baseline.AlignToGrid(); '
    'compute { var x: px = addpx(g); var f: funits = cast<funits>(x); '
    'var e = a; tape<funits, 2> lt; lt[0] = f; '
    'var n: int = gt.length; '
    'for (var i: int = 0; i < 2; i = i + 1) { x = x + gt[0]; } } '
    'Baseline.ShiftY(1.px); }')


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def from_source(text):
    return srcmod.program_from_source(FONT, text, mp.ModifyConfig())


def expect_ok(name: str, prog):
    try:
        g = gen.generate_payload(FONT, mp.ModifyConfig(), prog)
    except Exception as e:  # noqa: BLE001
        check(name, False, f"(例外 {type(e).__name__}: {e})")
        return None
    check(name, True, f"(helpers={g.helpers} warnings={g.warnings})")
    return g


def expect_error(name: str, code: str, prog) -> None:
    try:
        gen.generate_payload(FONT, mp.ModifyConfig(), prog)
    except mp.ModifyError as e:
        check(name, e.code == code, f"({e.code}: {e.message})")
    except Exception as e:  # noqa: BLE001
        check(name, False, f"(想定外例外 {type(e).__name__}: {e})")
    else:
        check(name, False, "(エラーにならなかった)")


def strip_ann(node):
    if isinstance(node, tuple):
        if len(node) == 4 and node[0] in ('decl', 'tape'):
            return strip_ann(node[:3])
        if len(node) == 3 and node[0] == 'lit':
            return node[:2]
        return tuple(strip_ann(x) for x in node)
    if isinstance(node, list):
        return [strip_ann(x) for x in node]
    return node


def main() -> int:
    prog = from_source(MAIN_SRC)
    prep = prog.prep_stmts
    glyph = prog.glyphs[0].scalar_stmts

    # --- 注釈伝播 ---
    check("伝播: decl 明示型と単位 lit",
          ('decl', 'g', ('lit', 128, 'px'), 'px') in prep, f"({prep})")
    check("伝播: 注釈なし decl は初期化式から推論",
          ('decl', 'a', ('lit', 100, 'funits'), 'funits') in prep)
    check("伝播: Tokens.const は型付き lit",
          ('decl', 'c', ('lit', 192, 'px'), 'px') in prep)
    check("伝播: ゼロ多相 lit 0 は無注釈 (比較を誤って弾かない)",
          ('decl', 'b', ('bin', '==', ('var', 'g'), ('lit', 0)),
           'bool') in prep)
    check("伝播: prep tape 要素型",
          ('tape', 'gt', 4, 'px') in prep)
    check("伝播: top_tapes 要素型",
          prog.top_tapes == [('tt', 2, 'funits')],
          f"({prog.top_tapes})")
    check("伝播: 関数 param_types/return_type",
          prog.functions['addpx'].get('param_types') == ['px']
          and prog.functions['addpx'].get('return_type') == 'px',
          f"({prog.functions.get('addpx')})")
    check("伝播: 戻り型なし関数は void",
          prog.functions['touch'].get('param_types') == ['int']
          and prog.functions['touch'].get('return_type') == 'void')
    check("伝播: glyph decl/tape/for-init 注釈",
          any(st[0] == 'decl' and st[1] == 'e' and len(st) == 4
              and st[3] == 'funits' for st in glyph)
          and any(st[0] == 'tape' and len(st) == 4
                  and st[3] == 'funits' for st in glyph)
          and any(st[0] == 'for' and st[1][0] == 'decl'
                  and len(st[1]) == 4 and st[1][3] == 'int'
                  for st in glyph),
          f"({glyph})")
    check("伝播: tape.length は int lit",
          any(st[0] == 'decl' and st[1] == 'n'
              and st[2] == ('lit', 4, 'int') for st in glyph))
    check("伝播: dyn_shift 変位 lit は px",
          any(st[0] == 'dyn_shift' and st[3] == ('lit', 64, 'px')
              for st in glyph))
    g_ann = expect_ok("生成: 型注釈付きソース Program", prog)

    # --- 後方互換: 注釈除去形とバイト列同一 ---
    plain = copy.deepcopy(prog)
    plain.prep_stmts = strip_ann(plain.prep_stmts)
    plain.top_tapes = [(n, ln) for n, ln, *_ in plain.top_tapes]
    for fn in plain.functions.values():
        fn.pop('param_types', None)
        fn.pop('return_type', None)
        fn['body'] = strip_ann(fn['body'])
    for gp in plain.glyphs:
        gp.scalar_stmts = strip_ann(gp.scalar_stmts)
    g_plain = expect_ok("生成: 注釈除去形", plain)
    check("互換: 注釈の有無で生成バイト列同一",
          g_ann is not None and g_plain is not None
          and g_ann.payload.fpgm == g_plain.payload.fpgm
          and g_ann.payload.prep == g_plain.payload.prep
          and g_ann.payload.glyph_instr == g_plain.payload.glyph_instr
          and g_ann.payload.cvt == g_plain.payload.cvt
          and g_ann.payload.new_storage == g_plain.payload.new_storage
          and g_ann.payload.max_stack == g_plain.payload.max_stack)

    # --- untyped 内部 AST は従来形式のまま ---
    comp = fullpath.Compiler(
        MAIN_SRC, srcmod._font_contours(FONT), asm_call_unknown=True,
        known_glyph_names=set(FONT.getGlyphOrder()),
        selector_band=mp.selector_band(FONT["head"].unitsPerEm),
        cap_ref=gen.cap_height_ref(FONT))
    comp.compile()
    prep_toks = next(b for label, b in comp.entries if label == 'prep')
    untyped = comp._scalar_stmts(prep_toks, context='prep')
    typed = comp._scalar_stmts(prep_toks, context='prep', typed=True)
    check("互換: untyped AST は注釈なし従来形式",
          untyped == strip_ann(typed)
          and all(not (isinstance(st, tuple) and len(st) == 4
                       and st[0] in ('decl', 'tape'))
                  for st in untyped),
          f"(untyped={untyped})")
    check("互換: typed AST は注釈付き",
          typed != untyped
          and ('decl', 'g', ('lit', 128, 'px'), 'px') in typed)

    # --- ソース由来 Program の改変 (下流バグ想定) を再検査で捕る ---
    # round3 以前は注釈が落ちていたため、以下の改変はすべて素通りした。
    mut = copy.deepcopy(prog)
    mut.prep_stmts.append(('assign', 'a', ('lit', 64, 'px')))
    expect_error("再検査: 大域 funits へ px 代入は TH104", "TH104", mut)

    mut = copy.deepcopy(prog)
    mut.prep_stmts.append(('assign', 'g', ('lit', 10, 'funits')))
    expect_error("再検査: 大域 px へ funits 代入は TH104", "TH104", mut)

    mut = copy.deepcopy(prog)
    mut.glyphs[0].scalar_stmts.append(
        ('decl', 'z', ('bin', '+', ('var', 'a'), ('lit', 64, 'px'))))
    expect_error("再検査: funits + px は TH104", "TH104", mut)

    mut = copy.deepcopy(prog)
    mut.prep_stmts.append(('twrite', 'gt', ('lit', 1),
                           ('lit', 10, 'funits')))
    expect_error("再検査: tape<px> へ funits 書込みは TH104",
                 "TH104", mut)

    mut = copy.deepcopy(prog)
    mut.prep_stmts.append(('twrite', 'tt', ('lit', 1),
                           ('lit', 64, 'px')))
    expect_error("再検査: top tape<funits> へ px 書込みは TH104",
                 "TH104", mut)

    mut = copy.deepcopy(prog)
    mut.prep_stmts.append(
        ('decl', 'w', ('call', 'addpx', [('lit', 10, 'funits')])))
    expect_error("再検査: 関数引数の単位不一致は TH104", "TH104", mut)

    mut = copy.deepcopy(prog)
    mut.functions['addpx']['body'] = [('return', ('lit', 10, 'funits'))]
    expect_error("再検査: return の単位不一致は TH017", "TH017", mut)

    mut = copy.deepcopy(prog)
    mut.glyphs[0].scalar_stmts = [
        ('dyn_shift', st[1], st[2], ('lit', 10, 'funits'), st[4])
        if st[0] == 'dyn_shift' else st
        for st in mut.glyphs[0].scalar_stmts]
    expect_error("再検査: dyn_shift 変位 funits は TH104", "TH104", mut)

    # --- 兄弟ブロック再宣言 (平坦化) を誤って弾かない ---
    sibling = from_source(
        'prep { { var x: px = 1.px; x = x + 1.px; } '
        '{ var x: funits = 1.funits; x = x + 1.funits; } } '
        + TOKENS % '' + GLYPH % ('compute { var s: px = 1.px; } '
                                  'compute { var s: funits = 1.funits; }'))
    expect_ok("互換: prep/glyph 兄弟再宣言 (異型) は受理", sibling)

    # --- ソース側の単位不一致は従来どおりソース診断で止まる ---
    try:
        from_source('prep { var a = 100.funits; '
                    'var b = a + 10.px; } '
                    + TOKENS % '' + GLYPH % '')
        check("ソース診断: 注釈なし decl 経由の不一致は TH104",
              False, "(エラーにならなかった)")
    except mp.ModifyError as e:
        check("ソース診断: 注釈なし decl 経由の不一致は TH104",
              e.code == 'TH104', f"({e.code}: {e.message})")

    # --- 残FAIL の明示: 直接 API の無注釈不一致は依然素通り ---
    residual = gen.Program(
        glyphs=[gen.GlyphProgram(
            0x48, ops=[("align", ("stem", "Leftmost")),
                       ("align", ("edge", "Baseline"))])],
        cvt=[200],
        prep_stmts=[('decl', 'a', ('lit', 100)),
                    ('decl', 'b', ('bin', '+', ('var', 'a'),
                                   ('lit', 10)))])
    expect_ok("残FAIL(意図的受理): 直接API無注釈単位不一致は検査不能",
              residual)

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
