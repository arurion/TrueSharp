#!/usr/bin/env python3
"""compiler93 系統A: 余分な glyf 辞書項目そのものの是正。

グリフ順 (glyphOrder) に無い余分な glyf 辞書項目は
compiler75 以来「保存時に無視される既存境界」として
受理のまま残FAILだった。実測 (是正前、3グリフ合成
フォント全テーブル実体化の構築形・reader 残存形とも):
別輪郭の余分グリフ 'EXTRA' を辞書へ足した形は
plan_bases・make_plan・apply_modify・generate_payload・
program_from_source の全入口を受理し、保存・再読込で
そのグリフが黙って消えた (numGlyphs・グリフ順は3の
まま)。値が None・輪郭数-2、非文字列キー (整数・None)、
空名キー、glyf.glyphOrder 属性無しの形も同様に素通り
して落ちた。複合コンポーネントや cmap が余分項目を
参照する形は既存 TH070 で止まっていたが、参照の無い
余分グリフ実体そのものは無言で失われていた。

是正は _check_glyf_glyph_order (compiler92) に余分項目
判定を加え、open_input・plan_bases・make_plan・
apply_modify・generate_payload・program_from_source の
全入口で既存構造診断の後・実態超過 TH063 より前に、
実体化済み glyf の辞書キーが証明済みグリフ順に無い形
を既存コード TH070 (新規診断なし) で部分変更前に
止めることである。余分項目をグリフ順へ繰り入れる修復
は numGlyphs・post・loca・metrics 等の変更が一意に
定まらないため行わない。未実体化の lazy 入力 (展開時
に辞書はグリフ順から作られ余分項目は生じない)、
glyf.glyphOrder 属性が無い正常形、辞書キーの並び替え
(集合は同一)、metrics 辞書キーの並び替え (集合は同一。
metrics の余分項目自体は compiler95 で TH070)、
グリフ順が証明できない stub 形・glyphs が
辞書でない形 (既存 TH070 判定へ委譲)、extract_outline・
cap_height_ref の対象限定受理は維持する。正常入力の
生成バイトは不変 (合成入力 673015a6643118e7…、
DejaVuSans Modify Align a44655de8212… は compiler83〜92
と一致)。システムフォント1,849ファイル (glyf 持ち
1,844件・glyf 無し1件・TTC 4件は読込対象外) は全件
glyf 辞書キーがグリフ順と一致し本判定を通り誤拒否
0件 (報告参照)。失敗は FAIL 明示・非0終了。GA・凍結・
完了宣言ではない。
"""
from __future__ import annotations

import copy
import hashlib
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import fullfont  # noqa: E402
import generate as gen  # noqa: E402
import modify_proto as mp  # noqa: E402
import source as srcmod  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402
from fontTools.ttLib.tables._g_l_y_f import (  # noqa: E402
    Glyph, GlyphComponent, GlyphCoordinates)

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
RECT_H = [[(100, 0), (100, 1400), (900, 1400), (900, 0)]]
RECT_A = [[(200, 0), (200, 700), (800, 700), (800, 0)]]


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def build_base(path):
    fullfont.make(path, [('H', 0x48, RECT_H), ('A', 0x41, RECT_A)],
                  [1000, 1000], lsbs=[100, 200])


def expect_th070(label, fn, *needles):
    try:
        fn()
        check(label, False, '(受理された)')
    except mp.ModifyError as e:
        check(label, e.code == mp.TH070
              and all(n in e.message for n in needles),
              f"({e.code}: {e.message})")
    except gen.GenerateError as e:
        check(label, e.code == mp.TH070
              and all(n in e.message for n in needles),
              f"({e.code}: {e.message})")
    except Exception as e:  # 未捕捉例外は FAIL として明示
        check(label, False, f'(未捕捉 {type(e).__name__}: {e})')


def make_font(td, mutate, constructed=True):
    base = str(Path(td) / 'base.ttf')
    build_base(base)
    font = TTFont(base, recalcBBoxes=False)
    _order = font.getGlyphOrder()
    for tag in list(font.keys()):
        _table = font[tag]
    if constructed:
        font.reader = None
    mutate(font)
    return font


def add_extra_distinct(font):
    glyph = copy.deepcopy(font['glyf'].glyphs['A'])
    glyph.expand(font['glyf'])
    glyph.coordinates = GlyphCoordinates(
        [(x + 50, y + 50) for x, y in glyph.coordinates])
    glyph.recalcBounds(font['glyf'])
    font['glyf'].glyphs['EXTRA'] = glyph


def main() -> int:
    with tempfile.TemporaryDirectory() as td:
        plan = mp.make_plan(make_font(td, lambda f: None),
                            mp.ModifyConfig(), mp.Payload())
    direct_entries = (
        ('plan_bases',
         lambda font: mp.plan_bases(font, mp.ModifyConfig(),
                                    False)),
        ('make_plan',
         lambda font: mp.make_plan(font, mp.ModifyConfig(),
                                   mp.Payload())),
        ('apply_modify 迂回',
         lambda font: mp.apply_modify(font, mp.ModifyConfig(),
                                      mp.Payload(), plan)),
    )

    # --- 余分な glyf 辞書項目は直接全入口で TH070 ---
    bad_forms = (
        ('別輪郭 EXTRA', add_extra_distinct,
         ("余分な項目が1件", "'EXTRA'")),
        ('別名 X (H の別名)',
         lambda f: f['glyf'].glyphs.__setitem__(
             'X', f['glyf'].glyphs['H']),
         ("余分な項目が1件", "'X'")),
        ('値 None',
         lambda f: f['glyf'].glyphs.__setitem__('X', None),
         ("余分な項目が1件", "'X'")),
        ('値 輪郭数-2',
         lambda f: f['glyf'].glyphs.__setitem__(
             'extra', SimpleNamespace(numberOfContours=-2)),
         ("余分な項目が1件", "'extra'")),
        ('整数キー',
         lambda f: f['glyf'].glyphs.__setitem__(
             3, f['glyf'].glyphs['H']),
         ("余分な項目が1件", "先頭 3")),
        ('None キー',
         lambda f: f['glyf'].glyphs.__setitem__(
             None, f['glyf'].glyphs['H']),
         ("余分な項目が1件", "先頭 None")),
        ('空名キー',
         lambda f: f['glyf'].glyphs.__setitem__(
             '', f['glyf'].glyphs['H']),
         ("余分な項目が1件", "先頭 ''")),
        ('余分2件',
         lambda f: (f['glyf'].glyphs.__setitem__(
                        'X', f['glyf'].glyphs['H']),
                    f['glyf'].glyphs.__setitem__(
                        'Y', f['glyf'].glyphs['A'])),
         ("余分な項目が2件", "'X'")),
        ('glyf.glyphOrder 属性なし',
         lambda f: (add_extra_distinct(f),
                    delattr(f['glyf'], 'glyphOrder')),
         ("余分な項目が1件", "'EXTRA'")),
        ('glyf.glyphOrder 一致 tuple',
         lambda f: (add_extra_distinct(f),
                    setattr(f['glyf'], 'glyphOrder',
                            ('.notdef', 'H', 'A'))),
         ("余分な項目が1件", "'EXTRA'")),
    )
    for label, mutate, needles in bad_forms:
        for entry_label, entry in direct_entries:
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                expect_th070(
                    f'余分な glyf 辞書項目 {label} 構築形 '
                    f'-> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    'glyf.glyphs', *needles)
    # apply_modify は部分変更前に止まり集合・順・辞書を変えない。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, add_extra_distinct)
        before_keys = set(font.keys())
        before_order = list(font.getGlyphOrder())
        before_glyphs = list(font['glyf'].glyphs.keys())
        expect_th070('余分な glyf 辞書項目 EXTRA -> apply_modify '
                     'TH070 (部分変更なし確認用)',
                     lambda: mp.apply_modify(
                         font, mp.ModifyConfig(), mp.Payload(), plan),
                     'glyf.glyphs', "'EXTRA'")
        check('apply_modify 拒否でテーブル集合・グリフ順・'
              'glyf 辞書キー不変',
              set(font.keys()) == before_keys
              and list(font.getGlyphOrder()) == before_order
              and list(font['glyf'].glyphs.keys())
              == before_glyphs)
    # reader が残る書き換え形も同一境界。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, add_extra_distinct, constructed=False)
        expect_th070('余分な glyf 辞書項目 EXTRA reader残存 '
                     '-> make_plan TH070',
                     lambda: mp.make_plan(font, mp.ModifyConfig(),
                                          mp.Payload()),
                     'glyf.glyphs', "'EXTRA'")
    # ソース・生成経路も同一境界。
    for entry_label, entry in (
            ('generate_payload',
             lambda font: gen.generate_payload(
                 font, mp.ModifyConfig(), gen.Program())),
            ('program_from_source',
             lambda font: srcmod.program_from_source(
                 font, GLYPH_SRC))):
        for label, mutate, needles in (bad_forms[0], bad_forms[2],
                                       bad_forms[8]):
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                expect_th070(
                    f'余分な glyf 辞書項目 {label} 構築形 '
                    f'-> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    'glyf.glyphs', *needles)
    # 既存構造診断が本判定より先に立つ。
    def contour_and_extra(font):
        glyph = font['glyf'].glyphs['H']
        glyph.expand(font['glyf'])
        glyph.numberOfContours = -2
        add_extra_distinct(font)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, contour_and_extra)
        expect_th070('輪郭数-2 + 余分項目 -> make_plan は'
                     '輪郭数診断が先',
                     lambda: mp.make_plan(font, mp.ModifyConfig(),
                                          mp.Payload()),
                     '輪郭数 -2')
    def order_and_extra(font):
        font['glyf'].glyphOrder = ['A', 'H', '.notdef']
        add_extra_distinct(font)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, order_and_extra)
        expect_th070('glyf.glyphOrder 入替え + 余分項目 '
                     '-> make_plan は glyphOrder 診断が先',
                     lambda: mp.make_plan(font, mp.ModifyConfig(),
                                          mp.Payload()),
                     'glyf.glyphOrder が glyphOrder と一致せず')
    def missing_and_extra(font):
        del font['glyf'].glyphs['H']
        add_extra_distinct(font)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, missing_and_extra)
        expect_th070('H 欠落 + 余分項目 -> make_plan は'
                     '欠落診断が先',
                     lambda: mp.make_plan(font, mp.ModifyConfig(),
                                          mp.Payload()),
                     "グリフ 'H' がなく")

    # 余分項目への参照形も同一境界 (cmap 参照は既存診断が先、
    # 複合参照は是正前 program_from_source だけ受理していた)。
    def cmap_and_extra(font):
        add_extra_distinct(font)
        for subtable in font['cmap'].tables:
            if subtable.isUnicode():
                subtable.cmap[0x58] = 'EXTRA'
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, cmap_and_extra)
        expect_th070('cmap -> EXTRA 参照 + 余分項目 '
                     '-> make_plan は cmap 診断が先',
                     lambda: mp.make_plan(font, mp.ModifyConfig(),
                                          mp.Payload()),
                     'cmap', "'EXTRA'")
    def composite_and_extra(font):
        add_extra_distinct(font)
        glyph = Glyph()
        glyph.numberOfContours = -1
        component = GlyphComponent()
        component.glyphName = 'EXTRA'
        component.x = 0
        component.y = 0
        component.flags = 0x0004 | 0x0002
        glyph.components = [component]
        glyph.recalcBounds(font['glyf'])
        font['glyf'].glyphs['H'] = glyph
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, composite_and_extra)
        expect_th070('複合 -> EXTRA 参照 + 余分項目 '
                     '-> program_from_source TH070',
                     lambda: srcmod.program_from_source(
                         font, GLYPH_SRC),
                     'glyf.glyphs', "'EXTRA'")

    # --- 正常形・既存受理は維持 (直接全入口) ---
    def shuffle_glyphs(font):
        glyphs = font['glyf'].glyphs
        font['glyf'].glyphs = {
            name: glyphs[name]
            for name in reversed(list(glyphs.keys()))}
    normal_forms = (
        ('一致 list', lambda f: None),
        ('一致 tuple',
         lambda f: setattr(f['glyf'], 'glyphOrder',
                           ('.notdef', 'H', 'A'))),
        ('glyf.glyphOrder 属性なし',
         lambda f: delattr(f['glyf'], 'glyphOrder')),
        ('setGlyphOrder 同順',
         lambda f: f.setGlyphOrder(['.notdef', 'H', 'A'])),
        ('辞書キー並び替え (集合同一)', shuffle_glyphs),
        ('metrics 辞書キー並び替え (集合同一)',
         lambda f: setattr(
             f['hmtx'], 'metrics',
             {name: f['hmtx'].metrics[name] for name in
              reversed(list(f['hmtx'].metrics.keys()))})),
    )
    for label, mutate in normal_forms:
        for entry_label, entry in direct_entries:
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                try:
                    entry(font)    # apply_modify は None を返す
                    accepted = True
                except Exception:
                    accepted = False
                check(f'正常形 {label} 構築形 '
                      f'-> {entry_label} 受理', accepted)
    # 未実体化 lazy 入力は本判定で glyf を実体化しない。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, lazy=True, recalcBBoxes=False)
        mp._check_glyf_glyph_order(font)
        check('lazy 未実体化 -> 本判定受理・glyf 未実体化のまま',
              'glyf' not in font.tables)
    # stub 形: 余分項目は TH070、証明不能形は既存判定へ委譲。
    expect_th070('stub 余分項目 -> 本判定 TH070',
                 lambda: mp._check_glyf_glyph_order(
                     SimpleNamespace(
                         tables={'glyf': SimpleNamespace(
                             glyphOrder=['.notdef', 'H'],
                             glyphs={'.notdef': None, 'H': None,
                                     'X': None})},
                         glyphOrder=['.notdef', 'H'])),
                 'glyf.glyphs', "'X'")
    check('stub 辞書一致 -> 本判定受理',
          mp._check_glyf_glyph_order(SimpleNamespace(
              tables={'glyf': SimpleNamespace(
                  glyphOrder=['.notdef', 'H'],
                  glyphs={'.notdef': None, 'H': None})},
              glyphOrder=['.notdef', 'H'])) is None)
    check('stub glyphs 属性なし -> 本判定は既存判定へ委譲',
          mp._check_glyf_glyph_order(SimpleNamespace(
              tables={'glyf': SimpleNamespace(
                  glyphOrder=['.notdef', 'H'])},
              glyphOrder=['.notdef', 'H'])) is None)
    check('stub glyphs 非辞書 -> 本判定は既存判定へ委譲',
          mp._check_glyf_glyph_order(SimpleNamespace(
              tables={'glyf': SimpleNamespace(
                  glyphOrder=['.notdef', 'H'], glyphs=['H'])},
              glyphOrder=['.notdef', 'H'])) is None)
    check('stub 順未証明 -> 本判定は既存判定へ委譲 (受理)',
          mp._check_glyf_glyph_order(SimpleNamespace(
              tables={'glyf': SimpleNamespace(
                  glyphs={'.notdef': None, 'X': None})})) is None)
    # 輪郭抽出・CapHeight 参照の対象限定受理は維持する。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, add_extra_distinct)
        check('余分項目 EXTRA -> extract 受理 (既存境界)',
              gen.extract_outline(font, 1)[0] == RECT_H)
        check('余分項目 EXTRA -> cap_height_ref 受理 (既存境界)',
              gen.cap_height_ref(font) == 1400)

    # --- 実フォント (誤拒否なし) ---
    for label, path in (('DejaVuSans', DEJAVU),
                        ('DejaVuSansMono', DEJAVU_MONO),
                        ('NotoSans-BoldItalic', NOTO_BI),
                        ('LiberationSerif', LIBERATION_SERIF),
                        ('Sazanami', str(SAZANAMI))):
        if not Path(path).is_file():
            check(f'{label} 本判定 (ファイル無しのため対象外)',
                  True)
            continue
        font = TTFont(path, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        _glyf = font['glyf']
        mp._check_glyf_glyph_order(font)
        check(f'{label} glyf 辞書キー本判定・plan_bases 受理',
              set(_glyf.glyphs.keys()) == set(_order)
              and mp.plan_bases(font, mp.ModifyConfig(), False)
              is not None,
              f"(numGlyphs={font['maxp'].numGlyphs})")

    # --- 生成バイト不変 (正常入力) ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        # ハッシュ固定用の合成入力は compiler83〜92 と同じ形
        # (H・A とも同一矩形・lsb 100) で作る。
        fullfont.make(base, [('H', 0x48, RECT_H),
                             ('A', 0x41, RECT_H)],
                      [1000, 1000], lsbs=[100, 100])
        out = str(Path(td) / 'out.ttf')
        srcmod.modify_source(base, out, mp.ModifyConfig(),
                             GLYPH_SRC)
        digest = hashlib.sha256(
            Path(out).read_bytes()).hexdigest()
        check('合成正常入力 modify_source 出力バイト不変',
              digest.startswith('673015a6643118e7'),
              f'({digest[:16]}…)')
    if Path(DEJAVU).is_file():
        with tempfile.TemporaryDirectory() as td:
            out = str(Path(td) / 'out.ttf')
            srcmod.modify_source(
                DEJAVU, out, mp.ModifyConfig(),
                f'glyph("H") {{ {MALIGN} }}')
            digest = hashlib.sha256(
                Path(out).read_bytes()).hexdigest()
            check('DejaVuSans Modify Align 出力バイト不変',
                  digest.startswith('a44655de8212'),
                  f'({digest[:12]}…)')

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
