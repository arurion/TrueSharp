#!/usr/bin/env python3
"""compiler124 系統D: 複合グリフ components 列の上書き。

compiler123 残FAIL「他の列・辞書サブクラス上書き」のうち、
系統A (BASE・STAT・MATH 内部部品・OS/2 担当) と重ならない
複合グリフの components 列を是正した。グリフ compile は
compileComponents 経由で components の件数・添字を読み、
判定・平坦化は反復で走査し、有無は真理値で読む。

実測 (是正前、複合グリフ A が H を x=10 で参照する
3グリフ合成フォントの展開済み構築形): 反復では x=10 の
コンポーネントを返し素の値が x=999 である状態依存の
__iter__ サブクラス、判定中は件数1で保存時に件数2となり
x=999 の2件目が混入する状態依存の __len__ サブクラス、
素の値が空列なのに __bool__・__iter__ でコンポーネントが
あるように見せるサブクラスは全入口を受理し、保存内容が
走査内容と乖離した／保存時未捕捉例外となった。
__getitem__・__bool__ の上書きも受理された。単純グリフへ
付着した components 列は素の形では既存構造判定が件数で
止めるが、__len__ が0を返すサブクラスはその件数読みを
迂回して全入口受理され、付着列が黙って落ちた。

是正は _check_glyph_component_compile 内で全入口で、
対象のメソッドを呼ばずに、複合グリフ (輪郭数-1、輪郭数
自体が記述子の形も含む) の components 列サブクラスの
__iter__・__getitem__・__len__ が基底列 (list・tuple) の
もの (同一オブジェクト) で __bool__ の追加がないこと、
単純・輪郭数0グリフへ付着した素の値が非空の列では既存
構造判定の件数読みを迂回させる __len__ 上書きがない
ことを既存コード TH070 (新規診断なし) で確かめることで
ある。生データ形・var複合・欠落・列でない形・輪郭数の
形不正は既存判定へ委ね、未実体化の lazy 入力は glyf を
実体化せず判定を省く。上書きのない列サブクラス・同一
メソッドの再代入・素のクラス属性の列・tuple 形、呼ばれ
ないメソッドの上書きと列へのインスタンス影、stub 形・
対象限定入口の既存受理は維持する。transform 列・tables
列・cmap 辞書等の他の列・辞書サブクラス、出自・__class__
まで偽る差し替えは残FAILとする。正常入力の生成バイトは
不変 (合成入力 673015a6643118e7…、DejaVuSans Modify
Align a44655de8212… は compiler83〜123 と一致)。
システムフォントの誤拒否0確認は報告参照。失敗は FAIL
明示・非0終了。GA・凍結・完了宣言ではない。
"""
from __future__ import annotations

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
    Glyph, GlyphComponent)

RESULTS: list[tuple[str, bool, str]] = []
MALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
          'Baseline.AlignToGrid();')
GLYPH_SRC = f'glyph("H") {{ {MALIGN} }}'
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
DEJAVU_MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
LIBERATION_SERIF = ('/usr/share/fonts/truetype/liberation/'
                    'LiberationSerif-Regular.ttf')
RECT_H = [[(100, 0), (100, 1400), (900, 1400), (900, 0)]]
RECT_A = [[(200, 0), (200, 700), (800, 700), (800, 0)]]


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
    class StatefulIter(list):
        # 反復では x=10 を見せ、素の値 (添字・件数で保存
        # される内容) は x=999 である。
        def __init__(self):
            super().__init__([comp(x=999)])
            self.n = 0

        def __iter__(self):
            self.n += 1
            return iter([comp(x=10)]) if self.n <= 10 \
                else list.__iter__(self)

    class StatefulLen(list):
        # 判定中は件数1、後で件数2となり2件目が混入する。
        def __init__(self, component):
            super().__init__([component, comp(x=999)])
            self.n = 0

        def __len__(self):
            self.n += 1
            return 1 if self.n <= 10 else 2

    class StatefulGetitem(list):
        def __init__(self, component):
            super().__init__([component])
            self.n = 0

        def __getitem__(self, index):
            self.n += 1
            return list.__getitem__(self, index) \
                if self.n <= 10 else comp(x=999)

    class BoolAdded(list):
        def __bool__(self):
            return True

    class LenZero(list):
        def __len__(self):
            return 0

    bad_all_entries = (
        ('components __iter__状態依存サブクラス',
         lambda f, c, g: setattr(g, 'components',
                                 StatefulIter()),
         ("グリフ 'A' の components の __iter__ が上書き",)),
        ('components __len__状態依存サブクラス',
         lambda f, c, g: setattr(g, 'components',
                                 StatefulLen(c)),
         ("components の __len__ が上書き",)),
        ('components __getitem__状態依存サブクラス',
         lambda f, c, g: setattr(g, 'components',
                                 StatefulGetitem(c)),
         ("components の __getitem__ が上書き",)),
        ('components __bool__追加サブクラス',
         lambda f, c, g: setattr(g, 'components',
                                 BoolAdded([c])),
         ("components の __bool__ が上書き",)),
        ('単純グリフ付着components __len__0サブクラス',
         lambda f, c, g: setattr(
             f['glyf']['H'], 'components', LenZero([comp()])),
         ("グリフ 'H' の components の __len__ が上書き",)),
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
    def subclass_comps(base, method):
        cls = type('BadComps', (base,),
                   {method: lambda self, *a, **k: None})

        def mutate(font, component, glyph):
            glyph.components = cls([component])

        return mutate

    class EmptyIter(list):
        def __iter__(self):
            return iter([comp(x=999)])

    class EmptyLen(list):
        def __len__(self):
            return 1

    class EmptyBoolIter(list):
        def __bool__(self):
            return True

        def __iter__(self):
            return iter([comp(x=999)])

    def class_comps_bad(font, component, glyph):
        class ClassComps(Glyph):
            components = StatefulIter()

        bad_glyph = ClassComps()
        bad_glyph.numberOfContours = -1
        bad_glyph.xMin, bad_glyph.yMin = 110, 0
        bad_glyph.xMax, bad_glyph.yMax = 910, 1400
        font['glyf']['A'] = bad_glyph

    def other_glyph_bad(font, component, glyph):
        other = font['glyf']['H']
        other.numberOfContours = -1
        other.components = StatefulIter()

    def contour_descriptor_bad(font, component, glyph):
        class ContourProp(Glyph):
            numberOfContours = property(
                lambda self: -1, lambda self, value: None)

        bad_glyph = ContourProp()
        bad_glyph.xMin, bad_glyph.yMin = 110, 0
        bad_glyph.xMax, bad_glyph.yMax = 910, 1400
        bad_glyph.components = StatefulIter()
        font['glyf']['A'] = bad_glyph

    def zero_attached_len(font, component, glyph):
        glyph.numberOfContours = 0
        glyph.components = LenZero([component])

    class LenZeroTuple(tuple):
        def __len__(self):
            return 0

    bad_forms = (
        ('components tuple __iter__上書き',
         subclass_comps(tuple, '__iter__'),
         ('components の __iter__ が上書き',)),
        ('components tuple __getitem__上書き',
         subclass_comps(tuple, '__getitem__'),
         ('components の __getitem__ が上書き',)),
        ('components tuple __len__上書き',
         subclass_comps(tuple, '__len__'),
         ('components の __len__ が上書き',)),
        ('components tuple __bool__追加',
         subclass_comps(tuple, '__bool__'),
         ('components の __bool__ が上書き',)),
        ('空列components __iter__捏造',
         lambda f, c, g: setattr(g, 'components', EmptyIter()),
         ('components の __iter__ が上書き',)),
        ('空列components __len__捏造',
         lambda f, c, g: setattr(g, 'components', EmptyLen()),
         ('components の __len__ が上書き',)),
        ('空列components __bool__+__iter__捏造',
         lambda f, c, g: setattr(g, 'components',
                                 EmptyBoolIter()),
         ('components の __iter__ が上書き',)),
        ('クラス属性components内の__iter__上書き',
         class_comps_bad,
         ('components の __iter__ が上書き',)),
        ('別グリフHのcomponents __iter__上書き',
         other_glyph_bad,
         ("グリフ 'H' の components の __iter__ が上書き",)),
        ('輪郭数記述子+components __iter__上書き',
         contour_descriptor_bad,
         ('components の __iter__ が上書き',)),
        ('輪郭数0付着components __len__0',
         zero_attached_len,
         ('components の __len__ が上書き',)),
        ('単純グリフ付着components tuple __len__0',
         lambda f, c, g: setattr(
             f['glyf']['H'], 'components',
             LenZeroTuple([comp()])),
         ("グリフ 'H' の components の __len__ が上書き",)),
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
            lambda f, c, g: setattr(g, 'components',
                                    StatefulIter()),
            form='reader')
        expect_th070('components __iter__上書き reader残存 '
                     '-> make_plan TH070',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'components の __iter__ が上書き')

    # 判定では対象の __iter__ を呼ばず、apply_modify は
    # 部分変更前に止まる。
    calls = []

    class CountingIter(list):
        def __iter__(self):
            calls.append(1)
            return iter([comp(x=999)])

    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td,
            lambda f, c, g: setattr(
                g, 'components', CountingIter([c])))
        before_keys = set(font.keys())
        before_order = list(font.getGlyphOrder())
        before_x = list.__getitem__(
            font['glyf']['A'].components, 0).x
        expect_th070('components __iter__上書き '
                     '-> apply_modify TH070 '
                     '(部分変更なし確認用)',
                     lambda: mp.apply_modify(
                         font, mp.ModifyConfig(),
                         mp.Payload(), plan),
                     'components の __iter__ が上書き')
        check('apply_modify 拒否で集合・順・x不変・'
              '__iter__未呼出',
              set(font.keys()) == before_keys
              and list(font.getGlyphOrder()) == before_order
              and list.__getitem__(
                  font['glyf']['A'].components, 0).x == before_x
              and calls == [])

    # --- 既存グリフ構造診断の文面・優先順は変えない ---
    def components_missing(font, component, glyph):
        del glyph.components

    def zero_plain_components(font, component, glyph):
        glyph.numberOfContours = 0

    def var_plain(font, component, glyph):
        glyph.numberOfContours = -2

    def var_iter_override(font, component, glyph):
        glyph.numberOfContours = -2
        glyph.components = StatefulIter()

    existing_bad = (
        ('components None',
         lambda f, c, g: setattr(g, 'components', None),
         ('components が空でない列でない',)),
        ('components空列',
         lambda f, c, g: setattr(g, 'components', []),
         ('components が空でない列でない',)),
        ('components str',
         lambda f, c, g: setattr(g, 'components', 'EVIL'),
         ('components が空でない列でない',)),
        ('components欠落', components_missing,
         ('components が空でない列でない',)),
        ('単純グリフにcomponents (素の列)',
         lambda f, c, g: setattr(
             f['glyf']['H'], 'components', [comp()]),
         ('単純グリフに components',)),
        ('単純グリフ付着・空列__len__1 (委ねる)',
         lambda f, c, g: setattr(
             f['glyf']['H'], 'components', EmptyLen()),
         ('単純グリフに components',)),
        ('輪郭数0グリフにcomponents (素の列)',
         zero_plain_components,
         ('輪郭数0グリフに components',)),
        ('輪郭数-2 (素の列)', var_plain, ('輪郭数 -2',)),
        ('輪郭数-2+__iter__上書き (委ねる)',
         var_iter_override, ('輪郭数 -2',)),
        ('参照名ZZZ',
         lambda f, c, g: setattr(c, 'glyphName', 'ZZZ'),
         ('コンポーネント参照', 'ZZZ')),
        ('x 40000',
         lambda f, c, g: setattr(c, 'x', 40000),
         ('x=40000',)),
        ('transform範囲外',
         lambda f, c, g: setattr(
             c, 'transform', [[2, 0], [0, 2]]),
         ('transform=', 'F2DOT14')),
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
    class PlainComps(list):
        pass

    class PlainCompsTuple(tuple):
        pass

    class SameMethodsComps(list):
        __iter__ = list.__iter__
        __getitem__ = list.__getitem__
        __len__ = list.__len__

    class UncalledComps(list):
        def __contains__(self, item):
            raise RuntimeError('contains')

        def __reversed__(self):
            raise RuntimeError('reversed')

        def append(self, item):
            raise RuntimeError('append')

        def extend(self, items):
            raise RuntimeError('extend')

    def class_comps_good(font, component, glyph):
        class ClassComps(Glyph):
            components = [comp()]

        good_glyph = ClassComps()
        good_glyph.numberOfContours = -1
        good_glyph.xMin, good_glyph.yMin = 110, 0
        good_glyph.xMax, good_glyph.yMax = 910, 1400
        font['glyf']['A'] = good_glyph

    def class_comps_plain_subclass(font, component, glyph):
        class ClassComps(Glyph):
            components = PlainComps([comp()])

        good_glyph = ClassComps()
        good_glyph.numberOfContours = -1
        good_glyph.xMin, good_glyph.yMin = 110, 0
        good_glyph.xMax, good_glyph.yMax = 910, 1400
        font['glyf']['A'] = good_glyph

    def instance_shadow(font, component, glyph):
        comps = PlainComps([component])
        comps.__iter__ = lambda: iter([comp(x=999)])
        comps.__getitem__ = lambda index: comp(x=999)
        comps.__len__ = lambda: 99
        comps.__bool__ = lambda: False
        glyph.components = comps

    def anchor_plain_subclass(font, component, glyph):
        anchor = GlyphComponent()
        anchor.glyphName = 'H'
        anchor.flags = 0
        anchor.firstPt = 0
        anchor.secondPt = 0
        glyph.components = PlainComps([comp(x=0), anchor])

    normal_forms = (
        ('通常列', lambda f, c, g: None),
        ('上書きなしlistサブクラス',
         lambda f, c, g: setattr(g, 'components',
                                 PlainComps([c]))),
        ('上書きなしtupleサブクラス',
         lambda f, c, g: setattr(g, 'components',
                                 PlainCompsTuple([c]))),
        ('同一メソッド再代入サブクラス',
         lambda f, c, g: setattr(g, 'components',
                                 SameMethodsComps([c]))),
        ('tuple形',
         lambda f, c, g: setattr(g, 'components', (c,))),
        ('クラス属性components (正常)', class_comps_good),
        ('クラス属性components上書きなしサブクラス',
         class_comps_plain_subclass),
        ('呼ばれないメソッド上書きのみ',
         lambda f, c, g: setattr(g, 'components',
                                 UncalledComps([c]))),
        ('列へのインスタンス影のみ', instance_shadow),
        ('アンカー形・上書きなしサブクラス',
         anchor_plain_subclass),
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

    # 単純グリフへ付着した素の値が空の列は、反復・件数の
    # 上書きがあっても落ちる内容がなく既存受理を維持する
    # (make_plan で確認する)。
    for label, mutate in (
            ('単純グリフ付着・空列__iter__上書き',
             lambda f, c, g: setattr(
                 f['glyf']['H'], 'components', EmptyIter())),
            ('単純グリフ付着・空列__len__0上書き',
             lambda f, c, g: setattr(
                 f['glyf']['H'], 'components', LenZero([])))):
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
        font = make_font(td)
        raw = font['glyf']['A'].compile(font['glyf'])
        raw_glyph = Glyph()
        raw_glyph.numberOfContours = -1
        raw_glyph.xMin, raw_glyph.yMin = 110, 0
        raw_glyph.xMax, raw_glyph.yMax = 910, 1400
        raw_glyph.data = raw
        font['glyf']['A'] = raw_glyph
        try:
            mp.make_plan(font, mp.ModifyConfig(), mp.Payload())
            out = str(Path(td) / 'out.ttf')
            font.save(out)
            reloaded = TTFont(out)
            ok = reloaded['glyf']['A'].components[0].x == 10
        except Exception:
            ok = False
        check('生データ形複合 -> make_plan受理・保存保持', ok)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td)
        path = str(Path(td) / 'comps.ttf')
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
            components=StatefulIter())})})
    check('stub形 -> 本判定受理 (既存境界)',
          mp._check_table_entities(stub) is None)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td,
            lambda f, c, g: setattr(g, 'components',
                                    StatefulIter()))
        check('components __iter__上書き -> extract受理 '
              '(既存境界)',
              gen.extract_outline(font, 1)[0] == RECT_H)
        check('components __iter__上書き -> cap_height_ref受理 '
              '(既存境界)',
              gen.cap_height_ref(font) == 1400)

    # --- 実フォント (複合持ち、誤拒否なし) ---
    for label, path in (('DejaVuSans', DEJAVU),
                        ('LiberationSerif', LIBERATION_SERIF),
                        ('DejaVuSansMono', DEJAVU_MONO)):
        if not Path(path).is_file():
            check(f'{label} 本判定 (ファイル無しのため対象外)',
                  True)
            continue
        font = TTFont(path, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        glyf = font['glyf']
        composites = 0
        components = 0
        for glyph_name in font.getGlyphOrder():
            glyph = glyf[glyph_name]
            glyph.expand(glyf)
            if getattr(glyph, 'numberOfContours', None) == -1:
                composites += 1
                components += len(glyph.components)
        try:
            mp.plan_bases(font, mp.ModifyConfig(), False)
            ok = True
        except Exception:
            ok = False
        check(f'{label} 複合展開 -> plan_bases受理', ok,
              f'(composites={composites} '
              f'components={components})')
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
