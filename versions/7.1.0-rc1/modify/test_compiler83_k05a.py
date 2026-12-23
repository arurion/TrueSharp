#!/usr/bin/env python3
"""compiler83 系統A: 残FAIL縮小。

生 glyf が読めない構築形での loca 中間ずれ・末尾整合。
compiler81・82 は生 glyf が読める形 (ファイル・reader の
残る直接 TTFont) の loca 両端・区間中間ずれを閉じたが、
reader の無い構築形 (直接 TTFont から reader を外した形、
テーブルを新しい TTFont へ写した形、一から組んだ形) は
残FAILだった。実測 (是正前): 実態3グリフ
(loca=[0,40,66,92]) で中間ずれ [0,66,66,92]・
[0,40,40,92]・中間値±4・末尾切断 [0,40,66,66] は
全入口を素通りし、保存時に loca が実態へ黙って
正規化された (reader が残る形では TH070 のため
reader の有無で結果が変わっていた)。候補のうち実体化
済み post の numGlyphs 欄不整合は大きい側が実体化で
情報自体が失われ正常形と区別できず、Unicode cmap を
持たない形は modify_file の既存受理 (保持) と
modify_source の未捕捉例外が混在し編集範囲
(modify_proto のみ) では入口別に閉じられないため、
構築形 loca を選んだ。

是正は、構築形でも実体化済み glyf グリフの compile 長
(recalcBBoxes=False) が定まる範囲で、宣言区間が
compile 長より短い形 (グリフデータが区間へ収まらない
中間ずれ・末尾切断) を既存コード TH070 で止めることで
ある。判定は _check_num_glyphs 内で全入口
(open_input・make_plan・apply_modify・plan_bases・
generate_payload・program_from_source) 共通に行い、
make_plan 後破壊・make_plan 迂回でも部分変更前に
止める。区間が compile 長より長い形はグリフ間ゼロ
パディングとして正当であり既存受理のままである
(展開済み実フォントでは元の4B整列等で区間が compile
長より長い形が通常。末尾過長・輪郭数0ヘッダ相当区間・
padding 設定と異なるパディング配分も含む)。複合
グリフ、tuple・array 形、lazy 正常入力も維持する
(余分な glyf 辞書項目は当時既存受理だったが
compiler93 で TH070 となり、下の期待も追随した)。
apply_modify は構築形に限り
適用後に loca を保存時の実態へ同期するため適用後の
再計画・再適用も維持し、保存バイトは不変である。

残FAIL: パディング配分の範囲内で境界をずらした形、
グリフ順・compile 長が証明できない構築形
(stub・順未導出・compile 不能グリフ)、輪郭数-2以下
(var複合等) の
消費長、区間が偶然有効な別グリフとして読める形、
実体化済み post での numGlyphs 欄不整合、Unicode
cmap を持たない形、必須テーブル内容の構造不正全般の
残り、後方ジャンプ越し保持状態、上界証明不能な動的
添字/点番号、非単点 FDEF ID、CVT 規範の本文明記、
注釈なし素通り (意図的維持)、UNINTEGRATED 3件。
失敗は FAIL 明示・非0終了。
"""
from __future__ import annotations

import hashlib
import sys
import tempfile
from array import array
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import fullfont  # noqa: E402
import generate as gen  # noqa: E402
import modify_proto as mp  # noqa: E402
import source as srcmod  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
MALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
          'Baseline.AlignToGrid();')
GLYPH_SRC = f'glyph("A") {{ {MALIGN} }}'
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
DEJAVU_MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
NOTO_BI = '/usr/share/fonts/truetype/noto/NotoSans-BoldItalic.ttf'
LIBERATION_SERIF = ('/usr/share/fonts/truetype/liberation/'
                    'LiberationSerif-Regular.ttf')
SAZANAMI = (Path(__file__).resolve().parents[4]
            / 'projects/github-review/OpenSyobonAction'
            / 'res/sazanami-gothic.ttf')
RECT = [[(100, 0), (100, 1400), (900, 1400), (900, 0)]]
LOCA = [0, 40, 66, 92]


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def build_base(path, glyphs=None):
    if glyphs is None:
        glyphs = [('H', 0x48, RECT), ('A', 0x41, RECT)]
    fullfont.make(path, glyphs, [1000, 1000], lsbs=[100, 100])


def expect_th070(label, fn, *needles):
    try:
        fn()
        check(label, False, '(受理された)')
    except mp.ModifyError as e:
        check(label, e.code == mp.TH070
              and all(n in e.message for n in needles),
              f"({e.code}: {e.message})")
    except Exception as e:  # 未捕捉例外は FAIL として明示
        check(label, False, f'(未捕捉 {type(e).__name__}: {e})')


def constructed(td, loca, expand=False, glyphs=None):
    """reader の無い構築形 (全テーブル実体化済み)。"""
    base = str(Path(td) / 'base.ttf')
    build_base(base, glyphs)
    font = TTFont(base, recalcBBoxes=False)
    _order = font.getGlyphOrder()
    for tag in list(font.keys()):
        _table = font[tag]
    if expand:
        for name in font.getGlyphOrder():
            _coords = font['glyf'][name].getCoordinates(
                font['glyf'])
    font.reader = None
    font['loca'].locations = list(loca)
    return font


def full_roundtrip(td, font, payload=None):
    cfg = mp.ModifyConfig()
    if payload is None:
        payload = mp.Payload()
    plan = mp.make_plan(font, cfg, payload)
    mp.apply_modify(font, cfg, payload, plan)
    out = str(Path(td) / 'o.ttf')
    font.save(out)
    return TTFont(out, recalcBBoxes=False)


def contours(font):
    return [(name, font['glyf'][name].numberOfContours)
            for name in font.getGlyphOrder()]


def expect_constructed_bad(label, loca, *needles, **kwargs):
    with tempfile.TemporaryDirectory() as td:
        font = constructed(td, loca, **kwargs)
        before = set(font.keys())
        try:
            mp.make_plan(font, mp.ModifyConfig(), mp.Payload())
            check(label, False, '(受理された)')
        except mp.ModifyError as e:
            check(label, e.code == mp.TH070
                  and all(n in e.message for n in needles)
                  and set(font.keys()) == before,
                  f"({e.code}: {e.message})")
        except Exception as e:
            check(label, False,
                  f'(未捕捉 {type(e).__name__}: {e})')


def main() -> int:
    # --- 構築形 loca の中間ずれ・末尾整合 ---
    for label, loca, needles in (
            ('中間ずれ隣接値へ寄せ', [0, 66, 66, 92],
             ('gid=1', '構築形', 'compile 長 26B')),
            ('中間ずれA区間混入', [0, 40, 40, 92],
             ('gid=1', '構築形', 'compile 長 26B')),
            ('中間値-4', [0, 36, 66, 92],
             ('gid=0', '構築形')),
            ('中間値+4', [0, 44, 66, 92],
             ('gid=1', '構築形')),
            ('末尾切断', [0, 40, 66, 66],
             ('gid=2', '構築形', '末尾整合'))):
        expect_constructed_bad(
            f'構築形 loca{label} -> make_plan TH070',
            loca, *needles)
    # 展開済みグリフでも同じ (compile 長で判定)。
    expect_constructed_bad(
        '構築形 展開済み loca中間ずれ -> TH070',
        [0, 66, 66, 92], '構築形', expand=True)
    expect_constructed_bad(
        '構築形 展開済み loca末尾切断 -> TH070',
        [0, 40, 66, 66], '構築形', expand=True)
    # テーブルを新しい TTFont へ写した形。
    with tempfile.TemporaryDirectory() as td:
        font = constructed(td, LOCA)
        copied = TTFont(recalcBBoxes=False)
        copied.setGlyphOrder(font.getGlyphOrder())
        for tag in font.keys():
            copied[tag] = font[tag]
        copied['loca'].locations = [0, 66, 66, 92]
        expect_th070('写した TTFont loca中間ずれ -> TH070',
                     lambda: mp.make_plan(
                         copied, mp.ModifyConfig(), mp.Payload()),
                     '構築形')
    # 区間が compile 長より長い形はパディングとして受理。
    for label, loca, glyphs in (
            ('末尾過長', [0, 40, 66, 200], None),
            ('パディング相当区間', [0, 44, 70, 96], None),
            ('輪郭数0ヘッダ相当区間', [0, 40, 66, 78],
             [('H', 0x48, RECT), ('A', 0x41, [])])):
        with tempfile.TemporaryDirectory() as td:
            got = full_roundtrip(
                td, constructed(td, loca, glyphs=glyphs))
            check(f'構築形 {label} -> 受理 (パディング)',
                  contours(got)[1][1] == 1)

    # --- 他入口・make_plan後破壊・迂回 ---
    with tempfile.TemporaryDirectory() as td:
        font = constructed(td, [0, 66, 66, 92])
        expect_th070('構築形 loca中間ずれ -> plan_bases TH070',
                     lambda: mp.plan_bases(
                         font, mp.ModifyConfig(), False),
                     '構築形')
        expect_th070('構築形 loca中間ずれ '
                     '-> generate_payload TH070',
                     lambda: gen.generate_payload(
                         font, mp.ModifyConfig(), gen.Program()),
                     '構築形')
        expect_th070('構築形 loca中間ずれ '
                     '-> program_from_source TH070',
                     lambda: srcmod.program_from_source(
                         font, GLYPH_SRC),
                     '構築形')
    with tempfile.TemporaryDirectory() as td:
        font = constructed(td, LOCA)
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(font, cfg, payload)
        font['loca'].locations = [0, 40, 66, 66]
        before = set(font.keys())
        expect_th070('make_plan後 構築形 loca末尾切断 '
                     '-> apply_modify TH070',
                     lambda: mp.apply_modify(
                         font, cfg, payload, plan),
                     '構築形')
        check('make_plan後破壊でテーブル集合不変',
              set(font.keys()) == before)
    with tempfile.TemporaryDirectory() as td:
        good = constructed(td, LOCA)
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(good, cfg, payload)
        font = constructed(td, [0, 66, 66, 92])
        before = set(font.keys())
        expect_th070('make_plan迂回 構築形 loca中間ずれ '
                     '-> apply_modify TH070',
                     lambda: mp.apply_modify(
                         font, cfg, payload, plan),
                     '構築形')
        check('make_plan迂回でテーブル集合不変',
              set(font.keys()) == before)

    # --- padding 設定とパディング配分 ---
    # 宣言区間が compile 長以上なら padding 設定と異なる
    # 配分でも受理し、保存時は padding 規則の loca になる。
    for label, padding, loca, loc_format, saved in (
            ('padding4実態', 4, [0, 40, 68, 96], 0,
             [0, 40, 68, 96]),
            ('padding4に通常loca', 4, LOCA, 0, [0, 40, 68, 96]),
            ('padding0実態奇数', 0, [0, 40, 65, 90], 1,
             [0, 40, 65, 90]),
            ('padding0に通常loca', 0, LOCA, 0, [0, 40, 65, 90]),
            ('padding1実態', 1, LOCA, 0, LOCA),
            ('padding2実態', 2, LOCA, 0, LOCA)):
        with tempfile.TemporaryDirectory() as td:
            font = constructed(td, loca, expand=True)
            font['glyf'].padding = padding
            font['head'].indexToLocFormat = loc_format
            got = full_roundtrip(td, font)
            check(f'構築形 {label} -> 受理',
                  list(got['loca'].locations) == saved
                  and contours(got) == [('.notdef', 2),
                                        ('H', 1), ('A', 1)])

    # --- 複合グリフの構築形 ---
    def composite_font(td, loca):
        from fontTools.ttLib.tables._g_l_y_f import (
            Glyph, GlyphComponent)
        font = constructed(td, loca)
        comp = Glyph()
        comp.numberOfContours = -1
        comp.xMin, comp.yMin = 100, 0
        comp.xMax, comp.yMax = 900, 1400
        component = GlyphComponent()
        component.glyphName = 'H'
        component.x, component.y = 0, 0
        component.flags = 0x0004 | 0x0002
        comp.components = [component]
        font['glyf'].glyphs['A'] = comp
        return font

    with tempfile.TemporaryDirectory() as td:
        got = full_roundtrip(td, composite_font(td, [0, 40, 66, 82]))
        check('構築形 複合グリフ実態loca -> 受理・保持',
              list(got['loca'].locations) == [0, 40, 66, 82]
              and contours(got) == [('.notdef', 2), ('H', 1),
                                     ('A', -1)])
    with tempfile.TemporaryDirectory() as td:
        font = composite_font(td, [0, 40, 66, 80])
        expect_th070('構築形 複合グリフlocaずれ -> TH070',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'gid=2', 'compile 長 16B')

    # --- 一から組んだ形 (FontBuilder 直接) ---
    def fb_font(loca):
        from fontTools.fontBuilder import FontBuilder
        from fontTools.pens.ttGlyphPen import TTGlyphPen
        fb = FontBuilder(2048, isTTF=True)
        fb.setupGlyphOrder(['.notdef', 'H', 'A'])
        fb.setupCharacterMap({0x48: 'H', 0x41: 'A'})
        glyphs = {}
        for name in ('.notdef', 'H', 'A'):
            pen = TTGlyphPen(None)
            pen.moveTo((100, 0))
            pen.lineTo((100, 1400))
            pen.lineTo((900, 1400))
            pen.lineTo((900, 0))
            pen.closePath()
            glyphs[name] = pen.glyph()
        fb.setupGlyf(glyphs)
        fb.setupHorizontalMetrics(
            {name: (1000, 100) for name in glyphs})
        fb.setupHorizontalHeader(ascent=1600, descent=-400)
        fb.setupNameTable({"familyName": "Synth",
                           "styleName": "Regular"})
        fb.setupOS2()
        fb.setupPost()
        font = fb.font
        font['maxp'].numGlyphs = 3
        font['loca'].locations = list(loca)
        font['post'].italicAngle = 0.0
        return font

    with tempfile.TemporaryDirectory() as td:
        got = full_roundtrip(td, fb_font([0, 26, 52, 78]))
        check('FontBuilder直接 実態loca -> 受理・保持',
              list(got['loca'].locations) == [0, 26, 52, 78]
              and contours(got) == [('.notdef', 1), ('H', 1),
                                     ('A', 1)])
    expect_th070('FontBuilder直接 loca中間ずれ -> TH070',
                 lambda: mp.make_plan(
                     fb_font([0, 52, 52, 78]),
                     mp.ModifyConfig(), mp.Payload()),
                 '構築形', 'compile 長 25B')

    # --- 既存受理は従来どおり ---
    with tempfile.TemporaryDirectory() as td:
        got = full_roundtrip(td, constructed(td, LOCA))
        check('構築形 正常loca -> 受理・保持',
              list(got['loca'].locations) == LOCA
              and contours(got) == [('.notdef', 2), ('H', 1),
                                     ('A', 1)])
    with tempfile.TemporaryDirectory() as td:
        got = full_roundtrip(td, constructed(td, LOCA,
                                             expand=True))
        check('構築形 展開済み正常loca -> 受理・保持',
              list(got['loca'].locations) == LOCA
              and contours(got) == [('.notdef', 2), ('H', 1),
                                     ('A', 1)])
    with tempfile.TemporaryDirectory() as td:
        # 未展開グリフの生データに含まれるゼロパディング。
        font = constructed(td, [0, 40, 70, 96])
        glyph = font['glyf'].glyphs['H']
        glyph.data = glyph.data + b'\0' * 4
        got = full_roundtrip(td, font)
        check('構築形 生データ内ゼロパディング -> 受理',
              contours(got) == [('.notdef', 2), ('H', 1),
                                 ('A', 1)])
    with tempfile.TemporaryDirectory() as td:
        got = full_roundtrip(
            td, constructed(td, [0, 40, 66, 66],
                            glyphs=[('H', 0x48, RECT),
                                    ('A', 0x41, [])]))
        check('構築形 末尾空グリフ -> 受理',
              list(got['loca'].locations) == [0, 40, 66, 66]
              and contours(got) == [('.notdef', 2), ('H', 1),
                                     ('A', 0)])
    for label, values in (('tuple', tuple(LOCA)),
                          ('array', array('I', LOCA))):
        with tempfile.TemporaryDirectory() as td:
            font = constructed(td, LOCA)
            font['loca'].locations = values
            got = full_roundtrip(td, font)
            check(f'構築形 loca.locations {label}形 -> 受理',
                  list(got['loca'].locations) == LOCA)
    with tempfile.TemporaryDirectory() as td:
        font = constructed(td, LOCA)
        font['glyf'].glyphs['extra'] = font['glyf'].glyphs['H']
        expect_th070('構築形 余分なglyf辞書項目 -> TH070 '
                     '(compiler93)',
                     lambda: full_roundtrip(td, font),
                     'glyf.glyphs', "'extra'")
    # 適用後の再計画・再適用 (loca 同期)。
    with tempfile.TemporaryDirectory() as td:
        font = constructed(td, LOCA)
        cfg = mp.ModifyConfig()
        payload = mp.Payload(glyph_instr={1: b'\x00'})
        plan = mp.make_plan(font, cfg, payload)
        mp.apply_modify(font, cfg, payload, plan)
        synced = list(font['loca'].locations)
        check('構築形 適用後にlocaが実態へ同期',
              synced != LOCA
              and synced == mp._constructed_loca_locations(font, 3),
              f'({synced})')
        payload2 = mp.Payload(glyph_instr={1: b'\x00'})
        plan2 = mp.make_plan(font, cfg, payload2)
        mp.apply_modify(font, cfg, payload2, plan2)
        out = str(Path(td) / 'o.ttf')
        font.save(out)
        got = TTFont(out, recalcBBoxes=False)
        check('構築形 適用後の再計画・再適用 -> 受理',
              list(got['loca'].locations)
              == list(font['loca'].locations)
              and contours(got) == [('.notdef', 2), ('H', 1),
                                     ('A', 1)])
    # reader のある通常形・lazy・ファイル経路は不変。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, lazy=True, recalcBBoxes=False)
        mp._check_num_glyphs(font)
        check('lazy 検査で head・maxp・loca・glyf・post・hmtx '
              '実体化なし',
              all(font.tables.get(tag) is None
                  for tag in ('head', 'maxp', 'loca', 'glyf',
                              'post', 'hmtx')))
        got = full_roundtrip(td, font)
        check('lazy 正常入力 -> 受理・輪郭保持',
              contours(got) == [('.notdef', 2), ('H', 1),
                                 ('A', 1)])
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build_base(base)
        srcmod.modify_source(base, out, mp.ModifyConfig(),
                             GLYPH_SRC)
        check('正常入力 modify_source -> 受理',
              contours(TTFont(out)) == [('.notdef', 2), ('H', 1),
                                        ('A', 1)])
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        font['loca'].locations = [0, 66, 66, 92]
        expect_th070('reader残存 loca中間ずれ -> TH070 '
                     '(compiler82境界)',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     '区間')

    # --- stub 単体 (証明できない形は残FAIL境界) ---
    def stub_font(glyf_table, locations):
        font = {
            'head': SimpleNamespace(indexToLocFormat=1),
            'maxp': SimpleNamespace(numGlyphs=3),
            'loca': SimpleNamespace(locations=list(locations)),
        }
        if glyf_table is not None:
            font['glyf'] = glyf_table
        return font

    check('stub glyf無し中間ずれ -> 受理 (残FAIL境界)',
          mp._check_num_glyphs(stub_font(
              None, [0, 66, 66, 92])) is None)
    check('stub 順未導出中間ずれ -> 受理 (残FAIL境界)',
          mp._check_num_glyphs(stub_font(
              SimpleNamespace(glyphs={}),
              [0, 66, 66, 92])) is None)

    def boom(glyf_table=None, recalc=False):
        raise ValueError('boom')

    check('stub compile不能中間ずれ -> 受理 (残FAIL境界)',
          mp._check_num_glyphs(stub_font(
              SimpleNamespace(
                  glyphOrder=['.notdef', 'H', 'A'],
                  glyphs={name: SimpleNamespace(compile=boom)
                          for name in ('.notdef', 'H', 'A')}),
              [0, 66, 66, 92])) is None)
    check('stub 区間がcompile長以上 -> 受理 (パディング)',
          mp._check_num_glyphs(stub_font(
              SimpleNamespace(
                  glyphOrder=['.notdef', 'H', 'A'], padding=3,
                  glyphs={name: SimpleNamespace(
                      compile=lambda _g, _r: b'\0' * 10)
                      for name in ('.notdef', 'H', 'A')}),
              [0, 40, 66, 92])) is None)
    # stub でも順・compile 長が証明できれば判定する。
    expect_th070('stub 証明可能中間ずれ -> TH070',
                 lambda: mp._check_num_glyphs(stub_font(
                     SimpleNamespace(
                         glyphOrder=['.notdef', 'H', 'A'],
                         glyphs={
                             '.notdef': SimpleNamespace(
                                 compile=lambda _g, _r:
                                 b'\0' * 40),
                             'H': SimpleNamespace(
                                 compile=lambda _g, _r:
                                 b'\0' * 25),
                             'A': SimpleNamespace(
                                 compile=lambda _g, _r:
                                 b'\0' * 25)}),
                     [0, 66, 66, 92])),
                 '構築形', 'compile 長 25B')

    # --- 実フォント (生経路の誤拒否なし) ---
    for label, path in (('DejaVuSans', DEJAVU),
                        ('DejaVuSansMono', DEJAVU_MONO),
                        ('NotoSans-BoldItalic', NOTO_BI),
                        ('LiberationSerif', LIBERATION_SERIF),
                        ('Sazanami', str(SAZANAMI))):
        if not Path(path).is_file():
            check(f'{label} loca検査 '
                  '(ファイル無しのため対象外)', True)
            continue
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        mp._check_num_glyphs(font)
        unmaterialized = all(
            font.tables.get(tag) is None
            for tag in ('head', 'maxp', 'loca', 'glyf', 'post',
                        'hmtx'))
        num = font['maxp'].numGlyphs
        check(f'{label} loca正常・実体化なし',
              unmaterialized and num >= 1
              and len(font.getGlyphOrder()) == num,
              f'(numGlyphs={num})')

    # 展開済み実フォントの構築形: 元 loca 区間は4B整列等で
    # compile 長より長いため、等号ではなく区間不足だけを
    # 判定する境界で誤拒否しないこと。
    if Path(LIBERATION_SERIF).is_file():
        font = TTFont(LIBERATION_SERIF, recalcBBoxes=False)
        order = font.getGlyphOrder()
        loca = list(font['loca'].locations)
        for tag in list(font.keys()):
            _table = font[tag]
        for name in order:
            _coords = font['glyf'][name].getCoordinates(
                font['glyf'])
        font.reader = None
        font['loca'].locations = loca
        check('LiberationSerif 展開済み構築形 loca -> 受理',
              mp._check_num_glyphs(font) is None,
              f'(numGlyphs={len(order)})')

    # --- 生成バイト不変 (判定・同期の有無で一致) ---
    hashes = []
    for disable in (False, True):
        orig = (mp._constructed_glyph_lengths,
                mp._constructed_loca_locations)
        if disable:
            mp._constructed_glyph_lengths = lambda *a, **k: None
            mp._constructed_loca_locations = lambda *a, **k: None
        try:
            with tempfile.TemporaryDirectory() as td:
                font = constructed(td, LOCA)
                font.recalcTimestamp = False
                cfg = mp.ModifyConfig()
                payload = mp.Payload(glyph_instr={1: b'\x00'})
                plan = mp.make_plan(font, cfg, payload)
                mp.apply_modify(font, cfg, payload, plan)
                out = str(Path(td) / 'out.ttf')
                font.save(out)
                hashes.append(hashlib.sha256(
                    Path(out).read_bytes()).hexdigest())
        finally:
            (mp._constructed_glyph_lengths,
             mp._constructed_loca_locations) = orig
    check('構築形 Modify: 出力バイト不変 (判定有無で一致)',
          hashes[0] == hashes[1], f"({hashes[0][:12]}…)")
    hashes = []
    for disable in (False, True):
        orig = (mp._constructed_glyph_lengths,
                mp._constructed_loca_locations)
        if disable:
            mp._constructed_glyph_lengths = lambda *a, **k: None
            mp._constructed_loca_locations = lambda *a, **k: None
        try:
            with tempfile.TemporaryDirectory() as td:
                out = str(Path(td) / 'out.ttf')
                srcmod.modify_source(
                    DEJAVU, out, mp.ModifyConfig(),
                    f'glyph("H") {{ {MALIGN} }}')
                hashes.append(hashlib.sha256(
                    Path(out).read_bytes()).hexdigest())
        finally:
            (mp._constructed_glyph_lengths,
             mp._constructed_loca_locations) = orig
    check('Modify Align: 出力バイト不変 (判定有無で一致)',
          hashes[0] == hashes[1], f"({hashes[0][:12]}…)")

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
