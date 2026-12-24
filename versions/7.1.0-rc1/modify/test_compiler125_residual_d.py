#!/usr/bin/env python3
"""compiler125 系統D: コンポーネント transform 列の上書き。

compiler124 残FAIL「他の列・辞書サブクラス上書き」
(transform 列・tables 列・cmap 辞書・kernTables 列・
kernTable 辞書・names 列等) のうち、系統Aの担当域と
重ならない複合グリフのコンポーネント transform 列
(外側と各行) を是正した。判定・保存段
(GlyphComponent.compile) は transform と各行を反復して
走査・書き、平坦化・bbox は transform[0][1] 等の添字で
読み、座標変換は t[0][0] 等の添字で読む。

実測 (是正前、複合グリフ A が H を参照する3グリフ合成
フォントの展開済み構築形): 反復では [[0.5,0],[0,0.5]]
を見せ素の値が [[0.25,0],[0,0.25]] である状態依存の
__iter__ サブクラス (外側・行とも)、素の値が空列なのに
__iter__ で正常な行列を見せるサブクラス、__getitem__
上書き (外側・行とも) は全入口を受理し、保存内容が
走査内容と乖離した (判定の反復回数を超えた時点で素の
値へ切り替わる形で保存・再読込が 0.25 へ化けることを
確認)。__len__・__bool__ は外側では呼ばれず、行では
list(row) の長さヒントとしてのみ呼ばれて内容を決め
ないため既存受理を維持する。

是正は _check_glyph_component_compile 内で全入口で、
対象のメソッドを呼ばずに、複合グリフ (輪郭数-1、輪郭数
自体が記述子の形も含む) の各コンポーネントの transform
外側と素の値で読める各行の列サブクラスの __iter__・
__getitem__ が基底列 (list・tuple) のもの (同一
オブジェクト) であることを既存コード TH070 (新規診断
なし) で確かめることである。素の値が空・1行・範囲外
でも上書きが反復で正常な行列を捏造し得るため除かない。
生データ形・var複合・transform 欠落・列でない形・行が
列でない形・transform=None 等は既存判定・既存受理へ
委ね、未実体化の lazy 入力は glyf を実体化せず判定を
省く。上書きのない列サブクラス・同一メソッドの再代入・
素のクラス属性の transform・tuple 形、内容を決めない
__len__・__bool__ と呼ばれないメソッドの上書き・列への
インスタンス影・stub 形・対象限定入口の既存受理は
維持する。tables 列・cmap 辞書等の他の列・辞書
サブクラス、要素 (数値サブクラス) の演算上書き、
出自・__class__ まで偽る差し替えは残FAILとする。
正常入力の生成バイトは不変 (合成入力
673015a6643118e7…、DejaVuSans Modify Align
a44655de8212… は compiler83〜124 と一致)。
システムフォントの誤拒否0確認は報告参照。失敗は FAIL
明示・非0終了。GA・凍結・完了宣言ではない。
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
from fontTools.ttLib.tables._g_l_y_f import (  # noqa: E402
    Glyph, GlyphComponent)

RESULTS: list[tuple[str, bool, str]] = []
MALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
          'Baseline.AlignToGrid();')
GLYPH_SRC = f'glyph("H") {{ {MALIGN} }}'
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
NOTO_MONO_TRANSFORM = ('/usr/share/fonts/truetype/noto/'
                       'NotoSansMono-SemiCondensedExtraBold.ttf')
LIBERATION_SERIF = ('/usr/share/fonts/truetype/liberation/'
                    'LiberationSerif-Regular.ttf')
RECT_H = [[(100, 0), (100, 1400), (900, 1400), (900, 0)]]
RECT_A = [[(200, 0), (200, 700), (800, 700), (800, 0)]]
GOOD = [[0.5, 0], [0, 0.5]]


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def expect_th070(label, fn, *needles):
    try:
        fn()
        check(label, False, '(受理された)')
    except (gen.GenerateError, mp.ModifyError) as e:
        check(label, e.code == mp.TH070
              and all(n in e.message for n in needles),
              f"({e.code}: {e.message})")
    except Exception as e:  # 未捕捉例外は FAIL として明示
        check(label, False, f'(未捕捉 {type(e).__name__}: {e})')


def comp(x=10, **fields):
    component = GlyphComponent()
    component.glyphName = 'H'
    component.flags = 0
    component.x = x
    component.y = 0
    for key, value in fields.items():
        setattr(component, key, value)
    return component


def make_font(td, mutate=lambda f, c, g: None, form='expanded'):
    base = str(Path(td) / 'base.ttf')
    fullfont.make(base, [('H', 0x48, RECT_H),
                         ('A', 0x41, RECT_A)],
                  [1000, 1000], lsbs=[100, 200])
    font = TTFont(base, recalcBBoxes=False)
    _order = font.getGlyphOrder()
    for tag in list(font.keys()):
        _table = font[tag]
    for subtable in font['cmap'].tables:
        subtable.ensureDecompiled()
    for name in font.getGlyphOrder():
        _glyph = font['glyf'][name]
    if form != 'reader':
        font.reader = None
    glyph = Glyph()
    glyph.numberOfContours = -1
    glyph.xMin, glyph.yMin = 110, 0
    glyph.xMax, glyph.yMax = 910, 1400
    component = comp()
    glyph.components = [component]
    font['glyf']['A'] = glyph
    mutate(font, component, glyph)
    return font


def main() -> int:
    with tempfile.TemporaryDirectory() as td:
        plan = mp.make_plan(make_font(td),
                            mp.ModifyConfig(), mp.Payload())
    entries = (
        ('plan_bases',
         lambda font: mp.plan_bases(font, mp.ModifyConfig(),
                                    False)),
        ('make_plan',
         lambda font: mp.make_plan(font, mp.ModifyConfig(),
                                   mp.Payload())),
        ('apply_modify 迂回',
         lambda font: mp.apply_modify(font, mp.ModifyConfig(),
                                      mp.Payload(), plan)),
        ('generate_payload',
         lambda font: gen.generate_payload(
             font, mp.ModifyConfig(), gen.Program())),
        ('program_from_source',
         lambda font: srcmod.program_from_source(
             font, GLYPH_SRC)),
    )

    # --- 上書きは全入口で TH070 ---
    class StatefulOuterIter(list):
        # 反復では 0.5 の行列を見せ、素の値 (保存される
        # 内容) は 0.25 の行列である。
        def __init__(self):
            super().__init__([[0.25, 0], [0, 0.25]])
            self.n = 0

        def __iter__(self):
            self.n += 1
            return iter([[0.5, 0], [0, 0.5]]) \
                if self.n <= 10 else list.__iter__(self)

    class StatefulInnerIter(list):
        def __init__(self):
            super().__init__([0.25, 0])
            self.n = 0

        def __iter__(self):
            self.n += 1
            return iter([0.5, 0]) if self.n <= 10 \
                else list.__iter__(self)

    class StatefulOuterGetitem(list):
        def __init__(self):
            super().__init__([[0.5, 0], [0, 0.5]])
            self.n = 0

        def __getitem__(self, index):
            self.n += 1
            return list.__getitem__(self, index) \
                if self.n <= 10 else [0.25, 0]

    class StatefulInnerGetitem(list):
        def __init__(self):
            super().__init__([0.5, 0])
            self.n = 0

        def __getitem__(self, index):
            self.n += 1
            return list.__getitem__(self, index) \
                if self.n <= 10 else 0.25

    class EmptyOuterIter(list):
        def __iter__(self):
            return iter([[0.5, 0], [0, 0.5]])

    bad_all_entries = (
        ('transform外側 __iter__状態依存サブクラス',
         lambda f, c, g: setattr(c, 'transform',
                                 StatefulOuterIter()),
         ("グリフ 'A' のコンポーネント0 の transform の "
          "__iter__ が上書き",)),
        ('transform行 __iter__状態依存サブクラス',
         lambda f, c, g: setattr(
             c, 'transform', [StatefulInnerIter(), [0, 0.5]]),
         ('transform[0] の __iter__ が上書き',)),
        ('transform外側 __getitem__状態依存サブクラス',
         lambda f, c, g: setattr(c, 'transform',
                                 StatefulOuterGetitem()),
         ('transform の __getitem__ が上書き',)),
        ('transform行 __getitem__状態依存サブクラス',
         lambda f, c, g: setattr(
             c, 'transform',
             [[0.5, 0], StatefulInnerGetitem()]),
         ('transform[1] の __getitem__ が上書き',)),
        ('空列transform __iter__捏造',
         lambda f, c, g: setattr(c, 'transform',
                                 EmptyOuterIter()),
         ('transform の __iter__ が上書き',)),
    )
    for label, mutate, needles in bad_all_entries:
        for entry_label, entry in entries:
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                expect_th070(
                    f'{label} -> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    *needles)

    # --- その他の上書きも TH070 (make_plan) ---
    def subclass_seq(base, method, value):
        cls = type('BadSeq', (base,),
                   {method: lambda self, *a, **k: None})
        return cls(value)

    class EmptyInnerIter(list):
        def __iter__(self):
            return iter([0.5, 0])

    class OneRowOuterIter(list):
        def __init__(self):
            super().__init__([[0.5, 0]])

        def __iter__(self):
            return iter([[0.5, 0], [0, 0.5]])

    class RangeOuterIter(list):
        def __init__(self):
            super().__init__([[2, 0], [0, 2]])

        def __iter__(self):
            return iter([[0.5, 0], [0, 0.5]])

    def class_transform_outer_bad(font, component, glyph):
        class ClassTransform(GlyphComponent):
            transform = StatefulOuterIter()

        bad = ClassTransform()
        bad.glyphName = 'H'
        bad.flags = 0
        bad.x = 10
        bad.y = 0
        glyph.components = [bad]

    def class_transform_inner_bad(font, component, glyph):
        class ClassTransform(GlyphComponent):
            transform = [StatefulInnerIter(), [0, 0.5]]

        bad = ClassTransform()
        bad.glyphName = 'H'
        bad.flags = 0
        bad.x = 10
        bad.y = 0
        glyph.components = [bad]

    def second_component_bad(font, component, glyph):
        glyph.components = [
            comp(transform=[[0.5, 0], [0, 0.5]]),
            comp(transform=StatefulOuterIter())]

    def anchor_transform_bad(font, component, glyph):
        anchor = GlyphComponent()
        anchor.glyphName = 'H'
        anchor.flags = 0
        anchor.firstPt = 0
        anchor.secondPt = 0
        anchor.transform = [StatefulInnerIter(), [0, 0.5]]
        glyph.components = [comp(x=0), anchor]

    def other_glyph_bad(font, component, glyph):
        other = font['glyf']['H']
        other.numberOfContours = -1
        other.components = [comp(
            transform=StatefulOuterIter())]

    def contour_descriptor_bad(font, component, glyph):
        class ContourProp(Glyph):
            numberOfContours = property(
                lambda self: -1, lambda self, value: None)

        bad_glyph = ContourProp()
        bad_glyph.xMin, bad_glyph.yMin = 110, 0
        bad_glyph.xMax, bad_glyph.yMax = 910, 1400
        bad_glyph.components = [comp(
            transform=StatefulOuterIter())]
        font['glyf']['A'] = bad_glyph

    bad_forms = (
        ('transform tuple外側 __iter__上書き',
         lambda f, c, g: setattr(
             c, 'transform',
             subclass_seq(tuple, '__iter__',
                          ([0.5, 0], [0, 0.5]))),
         ('transform の __iter__ が上書き',)),
        ('transform tuple外側 __getitem__上書き',
         lambda f, c, g: setattr(
             c, 'transform',
             subclass_seq(tuple, '__getitem__',
                          ([0.5, 0], [0, 0.5]))),
         ('transform の __getitem__ が上書き',)),
        ('transform tuple行 __iter__上書き',
         lambda f, c, g: setattr(
             c, 'transform',
             [subclass_seq(tuple, '__iter__', (0.5, 0)),
              [0, 0.5]]),
         ('transform[0] の __iter__ が上書き',)),
        ('transform tuple行 __getitem__上書き',
         lambda f, c, g: setattr(
             c, 'transform',
             [[0.5, 0],
              subclass_seq(tuple, '__getitem__', (0, 0.5))]),
         ('transform[1] の __getitem__ が上書き',)),
        ('空行transform __iter__捏造',
         lambda f, c, g: setattr(
             c, 'transform', [EmptyInnerIter(), [0, 0.5]]),
         ('transform[0] の __iter__ が上書き',)),
        ('1行transform __iter__捏造',
         lambda f, c, g: setattr(c, 'transform',
                                 OneRowOuterIter()),
         ('transform の __iter__ が上書き',)),
        ('範囲外transform __iter__捏造',
         lambda f, c, g: setattr(c, 'transform',
                                 RangeOuterIter()),
         ('transform の __iter__ が上書き',)),
        ('3行目transform __iter__上書き',
         lambda f, c, g: setattr(
             c, 'transform',
             [[0.5, 0], [0, 0.5], StatefulInnerIter()]),
         ('transform[2] の __iter__ が上書き',)),
        ('クラス属性transform外側__iter__上書き',
         class_transform_outer_bad,
         ('transform の __iter__ が上書き',)),
        ('クラス属性transform行__iter__上書き',
         class_transform_inner_bad,
         ('transform[0] の __iter__ が上書き',)),
        ('2件目コンポーネントtransform __iter__上書き',
         second_component_bad,
         ('コンポーネント1 の transform の __iter__ が上書き',)),
        ('アンカーtransform行__iter__上書き',
         anchor_transform_bad,
         ('コンポーネント1 の transform[0] の __iter__ が'
          '上書き',)),
        ('別グリフHのtransform __iter__上書き',
         other_glyph_bad,
         ("グリフ 'H' のコンポーネント0 の transform の "
          "__iter__ が上書き",)),
        ('輪郭数記述子+transform __iter__上書き',
         contour_descriptor_bad,
         ('transform の __iter__ が上書き',)),
    )
    for label, mutate, needles in bad_forms:
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, mutate)
            expect_th070(
                f'{label} -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                *needles)

    # reader が残る書き換え形も同一境界。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td,
            lambda f, c, g: setattr(c, 'transform',
                                    StatefulOuterIter()),
            form='reader')
        expect_th070('transform __iter__上書き reader残存 '
                     '-> make_plan TH070',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'transform の __iter__ が上書き')

    # 判定では対象の __iter__ を呼ばず、apply_modify は
    # 部分変更前に止まる。
    calls = []

    class CountingIter(list):
        def __init__(self):
            super().__init__([[0.25, 0], [0, 0.25]])

        def __iter__(self):
            calls.append(1)
            return iter([[0.5, 0], [0, 0.5]])

    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td,
            lambda f, c, g: setattr(c, 'transform',
                                    CountingIter()))
        before_keys = set(font.keys())
        before_order = list(font.getGlyphOrder())
        before_raw = list.__getitem__(
            font['glyf']['A'].components[0].transform, 0)
        expect_th070('transform __iter__上書き '
                     '-> apply_modify TH070 '
                     '(部分変更なし確認用)',
                     lambda: mp.apply_modify(
                         font, mp.ModifyConfig(),
                         mp.Payload(), plan),
                     'transform の __iter__ が上書き')
        check('apply_modify 拒否で集合・順・素の値不変・'
              '__iter__未呼出',
              set(font.keys()) == before_keys
              and list(font.getGlyphOrder()) == before_order
              and list.__getitem__(
                  font['glyf']['A'].components[0].transform,
                  0) == before_raw
              and calls == [])

    # --- 既存診断の文面・優先順は変えない ---
    def transform_descriptor(font, component, glyph):
        class TransformProp(GlyphComponent):
            transform = property(
                lambda self: [[0.5, 0], [0, 0.5]],
                lambda self, value: None)

        bad = TransformProp()
        bad.glyphName = 'H'
        bad.flags = 0
        bad.x = 10
        bad.y = 0
        glyph.components = [bad]

    def var_iter_override(font, component, glyph):
        glyph.numberOfContours = -2
        component.transform = StatefulOuterIter()

    def simple_attached(font, component, glyph):
        font['glyf']['H'].components = [comp(
            transform=StatefulOuterIter())]

    existing_bad = (
        ('transform None',
         lambda f, c, g: setattr(c, 'transform', None),
         ('transform が None',)),
        ('transform=None・scaleフラグ (委ねる)',
         lambda f, c, g: (setattr(c, 'flags', 0x0008),
                          setattr(c, 'transform', None)),
         ('scale 系フラグ',)),
        ('scaleフラグ・transformなし',
         lambda f, c, g: setattr(c, 'flags', 0x0008),
         ('scale 系フラグ',)),
        ('transform str',
         lambda f, c, g: setattr(c, 'transform', 'x'),
         ('transform=', 'F2DOT14')),
        ('transform範囲外 (素の列)',
         lambda f, c, g: setattr(
             c, 'transform', [[2, 0], [0, 2]]),
         ('transform=', 'F2DOT14')),
        ('transform 3行 (素の列)',
         lambda f, c, g: setattr(
             c, 'transform',
             [[0.5, 0], [0, 0.5], [0.25, 0]]),
         ('transform=', 'F2DOT14')),
        ('transform 1行 (素の列)',
         lambda f, c, g: setattr(c, 'transform', [[0.5, 0]]),
         ('transform=', 'F2DOT14')),
        ('transform記述子 (既存境界)',
         transform_descriptor, ('transform が上書き',)),
        ('輪郭数-2+transform __iter__上書き (委ねる)',
         var_iter_override, ('輪郭数 -2',)),
        ('単純グリフ付着components内transform上書き (委ねる)',
         simple_attached, ('単純グリフに components',)),
        ('参照名ZZZ+素のtransform',
         lambda f, c, g: (setattr(c, 'glyphName', 'ZZZ'),
                          setattr(c, 'transform', GOOD)),
         ('コンポーネント参照', 'ZZZ')),
        ('SCALED/UNSCALED両立て+素のtransform',
         lambda f, c, g: (setattr(c, 'flags', 0x1800),
                          setattr(c, 'transform', GOOD)),
         ('SCALED_COMPONENT_OFFSET',)),
    )
    for label, mutate, needles in existing_bad:
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, mutate)
            expect_th070(
                f'既存診断 {label} -> make_plan TH070 (維持)',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                *needles)

    # --- 正常形・既存受理は維持する ---
    class PlainSeq(list):
        pass

    class PlainSeqTuple(tuple):
        pass

    class SameMethodsSeq(list):
        __iter__ = list.__iter__
        __getitem__ = list.__getitem__

    class LenBoolSeq(list):
        # __len__・__bool__ は内容を決めない (外側では
        # 呼ばれず、行では長さヒントのみ)。
        def __len__(self):
            return 99

        def __bool__(self):
            return False

    class UncalledSeq(list):
        def __contains__(self, item):
            raise RuntimeError('contains')

        def __reversed__(self):
            raise RuntimeError('reversed')

        def append(self, item):
            raise RuntimeError('append')

        def extend(self, items):
            raise RuntimeError('extend')

    def class_transform_good(font, component, glyph):
        class ClassTransform(GlyphComponent):
            transform = [[0.5, 0], [0, 0.5]]

        good = ClassTransform()
        good.glyphName = 'H'
        good.flags = 0
        good.x = 10
        good.y = 0
        glyph.components = [good]

    def instance_shadow(font, component, glyph):
        outer = PlainSeq([PlainSeq([0.5, 0]),
                          PlainSeq([0, 0.5])])
        outer.__iter__ = lambda: iter([[0.25, 0],
                                       [0, 0.25]])
        outer.__getitem__ = lambda index: [0.25, 0]
        outer[0].__iter__ = lambda: iter([0.25, 0])
        outer[0].__getitem__ = lambda index: 0.25
        component.transform = outer

    def anchor_plain_transform(font, component, glyph):
        anchor = GlyphComponent()
        anchor.glyphName = 'H'
        anchor.flags = 0
        anchor.firstPt = 0
        anchor.secondPt = 0
        anchor.transform = [[0.5, 0], [0, 0.5]]
        glyph.components = [comp(x=0), anchor]

    normal_forms = (
        ('通常列transform',
         lambda f, c, g: setattr(c, 'transform', GOOD)),
        ('transformなし', lambda f, c, g: None),
        ('tuple外側・行transform',
         lambda f, c, g: setattr(
             c, 'transform', ((0.5, 0), (0, 0.5)))),
        ('上書きなしlistサブクラス外側・行',
         lambda f, c, g: setattr(
             c, 'transform',
             PlainSeq([PlainSeq([0.5, 0]),
                       PlainSeq([0, 0.5])]))),
        ('上書きなしtupleサブクラス外側・行',
         lambda f, c, g: setattr(
             c, 'transform',
             PlainSeqTuple([PlainSeqTuple((0.5, 0)),
                            PlainSeqTuple((0, 0.5))]))),
        ('同一メソッド再代入サブクラス外側・行',
         lambda f, c, g: setattr(
             c, 'transform',
             SameMethodsSeq(
                 [SameMethodsSeq([0.5, 0]),
                  SameMethodsSeq([0, 0.5])]))),
        ('__len__・__bool__上書きのみ外側・行',
         lambda f, c, g: setattr(
             c, 'transform',
             LenBoolSeq([LenBoolSeq([0.5, 0]),
                         LenBoolSeq([0, 0.5])]))),
        ('呼ばれないメソッド上書きのみ外側・行',
         lambda f, c, g: setattr(
             c, 'transform',
             UncalledSeq([UncalledSeq([0.5, 0]),
                          UncalledSeq([0, 0.5])]))),
        ('列へのインスタンス影のみ', instance_shadow),
        ('クラス属性transform (正常)', class_transform_good),
        ('array行transform',
         lambda f, c, g: setattr(
             c, 'transform',
             [array('d', [0.5, 0]), array('d', [0, 0.5])])),
        ('アンカー形・素のtransform', anchor_plain_transform),
    )
    for label, mutate in normal_forms:
        for entry_label, entry in entries:
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                try:
                    entry(font)
                    accepted = True
                except Exception:
                    accepted = False
                check(f'正常形 {label} -> {entry_label} 受理',
                      accepted)

    # 行が列でない既存受理形は維持する (make_plan)。
    for label, mutate in (
            ('range行transform',
             lambda f, c, g: setattr(
                 c, 'transform', [[0.5, 0], range(2)])),
            ('dict行transform',
             lambda f, c, g: setattr(
                 c, 'transform',
                 [{0.5: 1, 0: 2}, [0, 0.5]]))):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, mutate)
            try:
                mp.make_plan(font, mp.ModifyConfig(),
                             mp.Payload())
                accepted = True
            except Exception:
                accepted = False
            check(f'正常形 {label} -> make_plan受理',
                  accepted)

    # 生データ形・lazy・stub・対象限定入口は維持する。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td,
            lambda f, c, g: setattr(c, 'transform', GOOD))
        raw = font['glyf']['A'].compile(font['glyf'])
        raw_glyph = Glyph()
        raw_glyph.numberOfContours = -1
        # 0.5 倍 transform 適用後の bbox (生データの
        # ヘッダと一致させる)。
        raw_glyph.xMin, raw_glyph.yMin = 60, 0
        raw_glyph.xMax, raw_glyph.yMax = 460, 700
        raw_glyph.data = raw
        font['glyf']['A'] = raw_glyph
        try:
            mp.make_plan(font, mp.ModifyConfig(), mp.Payload())
            out = str(Path(td) / 'out.ttf')
            font.save(out)
            reloaded = TTFont(out)
            ok = reloaded['glyf']['A'].components[0] \
                .transform == GOOD
        except Exception:
            ok = False
        check('生データ形複合transform -> make_plan受理・'
              '保存保持', ok)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td,
            lambda f, c, g: setattr(c, 'transform', GOOD))
        path = str(Path(td) / 'transform.ttf')
        font.save(path)
        lazy = TTFont(path, lazy=True, recalcBBoxes=False)
        _order = lazy.getGlyphOrder()
        check('lazy未実体化 -> 本判定受理・glyf未実体化',
              mp._check_table_entities(lazy) is None
              and 'glyf' not in lazy.tables)
        mp.plan_bases(lazy, mp.ModifyConfig(), False)
        check('lazy -> plan_bases受理', True)
    stub = SimpleNamespace(tables={'glyf': SimpleNamespace(
        glyphs={'A': SimpleNamespace(
            numberOfContours=-1,
            components=[SimpleNamespace(
                transform=StatefulOuterIter())])})})
    check('stub形 -> 本判定受理 (既存境界)',
          mp._check_table_entities(stub) is None)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td,
            lambda f, c, g: setattr(c, 'transform',
                                    StatefulOuterIter()))
        check('transform __iter__上書き -> extract受理 '
              '(既存境界)',
              gen.extract_outline(font, 1)[0] == RECT_H)
        check('transform __iter__上書き -> cap_height_ref受理 '
              '(既存境界)',
              gen.cap_height_ref(font) == 1400)

    # --- 実フォント (transform持ち、誤拒否なし) ---
    for label, path in (('DejaVuSans', DEJAVU),
                        ('LiberationSerif', LIBERATION_SERIF),
                        ('NotoSansMonoTransform',
                         NOTO_MONO_TRANSFORM)):
        if not Path(path).is_file():
            check(f'{label} 本判定 (ファイル無しのため対象外)',
                  True)
            continue
        font = TTFont(path, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        glyf = font['glyf']
        transforms = 0
        for glyph_name in font.getGlyphOrder():
            glyph = glyf[glyph_name]
            glyph.expand(glyf)
            if getattr(glyph, 'numberOfContours', None) == -1:
                transforms += sum(
                    1 for component in glyph.components
                    if getattr(component, 'transform', None)
                    is not None)
        try:
            mp.plan_bases(font, mp.ModifyConfig(), False)
            ok = True
        except Exception:
            ok = False
        check(f'{label} 複合展開 -> plan_bases受理', ok,
              f'(transforms={transforms})')
        if label != 'LiberationSerif':
            # LiberationSerif の program 経路は serif 系
            # TH067 (ユーザー裁定待ち) で止まる既存境界のため
            # 本判定の誤拒否確認には使わない。
            prog = srcmod.program_from_source(font, GLYPH_SRC)
            check(f'{label} 複合展開 -> program受理',
                  prog.glyphs[0].unicode_cp == 0x48)

    # --- 生成バイト不変 (正常入力) ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        fullfont.make(base, [('H', 0x48, RECT_H),
                             ('A', 0x41, RECT_H)],
                      [1000, 1000], lsbs=[100, 100])
        out = str(Path(td) / 'out.ttf')
        srcmod.modify_source(base, out, mp.ModifyConfig(),
                             f'glyph("A") {{ {MALIGN} }}')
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


if __name__ == '__main__':
    raise SystemExit(main())
