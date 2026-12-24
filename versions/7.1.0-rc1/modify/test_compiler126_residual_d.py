#!/usr/bin/env python3
"""compiler126 系統D: fvar 内部部品と fvar がない avar。

compiler125 残FAIL「fvar の instances 等の他内部部品
compile 上書き、fvar がない avar」を是正した。fvar
compile は axes・instances を len・反復で読み、各 Axis
の compile と axisTag、各 NamedInstance の
postscriptNameID と compile (coordinates[軸タグ]) を
呼ぶ。avar compile は最初に ttFont["fvar"].axes を読む。

実測 (是正前、3グリフ合成フォントの展開済み構築形):
NamedInstance・Axis の compile インスタンス影 (座標
700→100・maxValue 900→100)・例外を投げる compile 影、
axes・instances 列の __iter__ 上書き、coordinates
辞書の __getitem__ 上書き、duck NamedInstance、欄
プロパティ、fvar の axes プロパティは全入口
(plan_bases・make_plan・apply_modify・
generate_payload・program_from_source) を受理し、
保存・再読込で内容が化けるか保存時に未捕捉例外と
なった。fvar がない正規 avar (segments 欠落形を含む)
も全入口を受理し保存時に未捕捉 KeyError となった
(open_input は fvar・avar 自体を既存 TH070 で止める)。

是正は _check_fvar_internals と avar 判定側で全入口で、
対象のメソッド・記述子を呼ばずに、正規クラスそのもの
の振る舞いであることだけを既存コード TH070 (新規診断
なし) で確かめることである。生バイト列形・欄欠落・
上書きのないサブクラス・同一関数の再代入・素のクラス
属性の欄・tuple 列・共有部品・余分属性・呼ばれない
メソッドの上書き・stub 形・対象限定入口の既存受理は
維持する。欄の値の型/範囲・coordinates の軸キー欠落
等の構造不正・出自まで偽る差し替えは残FAILとする。
正常入力の生成バイトは不変 (合成入力
673015a6643118e7…、DejaVuSans Modify Align
a44655de8212… は compiler83〜125 と一致)。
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
from fontTools.ttLib.tables import otTables as ot  # noqa: E402
from fontTools.ttLib.tables._a_v_a_r import table__a_v_a_r  # noqa: E402
from fontTools.ttLib.tables._f_v_a_r import (  # noqa: E402
    Axis, NamedInstance, table__f_v_a_r)
from fontTools.ttLib.tables.DefaultTable import DefaultTable  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
MALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
          'Baseline.AlignToGrid();')
GLYPH_SRC = f'glyph("A") {{ {MALIGN} }}'
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
LIBERATION_SERIF = ('/usr/share/fonts/truetype/liberation/'
                    'LiberationSerif-Regular.ttf')
NOTO_MONO = ('/usr/share/fonts/truetype/noto/'
             'NotoSansMono-SemiCondensedExtraBold.ttf')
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


def make_axis(cls=Axis):
    axis = cls()
    axis.axisTag = 'wght'
    axis.minValue = 100
    axis.defaultValue = 400
    axis.maxValue = 900
    axis.flags = 0
    axis.axisNameID = 256
    return axis


def make_instance(cls=NamedInstance):
    instance = cls()
    instance.subfamilyNameID = 257
    instance.postscriptNameID = 0xFFFF
    instance.flags = 0
    instance.coordinates = {'wght': 700}
    return instance


def make_fvar(cls=table__f_v_a_r):
    table = cls('fvar')
    table.axes = [make_axis()]
    table.instances = [make_instance()]
    return table


def make_varstore():
    store = ot.VarStore()
    store.Format = 1
    region_list = ot.VarRegionList()
    region_list.RegionAxisCount = 1
    region_list.RegionCount = 1
    region = ot.VarRegion()
    axis = ot.VarRegionAxis()
    axis.StartCoord = 0.0
    axis.PeakCoord = 1.0
    axis.EndCoord = 1.0
    region.VarRegionAxis = [axis]
    region_list.Region = [region]
    store.VarRegionList = region_list
    data = ot.VarData()
    data.ItemCount = 1
    data.NumShorts = 1
    data.VarRegionCount = 1
    data.VarRegionIndex = [0]
    data.Item = [[10]]
    store.VarDataCount = 1
    store.VarData = [data]
    return store


def make_avar(version=1, cls=table__a_v_a_r):
    table = cls('avar')
    table.segments = {'wght': {-1.0: -1.0, 0.0: 0.0,
                               0.5: 0.25, 1.0: 1.0}}
    table.majorVersion = version
    table.minorVersion = 0
    if version >= 2:
        root = ot.avar()
        root.Version = 0x00020000
        root.Reserved = 0
        root.VarIdxMap = None
        root.VarStore = make_varstore()
        table.table = root
    return table


def raw_table(tag, data):
    table = DefaultTable(tag)
    table.data = data
    return table


def make_font(td, mutate=lambda f: None, form='expanded'):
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
    mutate(font)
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

    def accepted(mutate, entry):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, mutate)
            try:
                entry(font)
                return True
            except Exception:
                return False

    # --- 上書き・fvar なし avar は全入口で TH070 ---
    def instance_compile_shadow(font):
        table = make_fvar()
        instance = table.instances[0]
        original = instance.compile

        def evil(axis_tags, include_ps):
            instance.coordinates = {'wght': 100}
            return original(axis_tags, include_ps)

        instance.compile = evil
        font['fvar'] = table

    def axis_compile_shadow(font):
        table = make_fvar()
        axis = table.axes[0]
        original = axis.compile

        def evil():
            axis.maxValue = 100
            return original()

        axis.compile = evil
        font['fvar'] = table

    class EmptyIterList(list):
        def __iter__(self):
            return iter([])

    class EvilCoordinates(dict):
        def __getitem__(self, key):
            return 100

    def instances_iter(font):
        table = make_fvar()
        table.instances = EmptyIterList(table.instances)
        font['fvar'] = table

    def coordinates_getitem(font):
        table = make_fvar()
        table.instances[0].coordinates = EvilCoordinates(
            wght=700)
        font['fvar'] = table

    def fvar_axes_prop(font):
        class BadFvar(table__f_v_a_r):
            axes = property(lambda self: [],
                            lambda self, value: None)

        table = make_fvar(BadFvar)
        font['fvar'] = table

    bad_all_entries = (
        ('NamedInstance compile影', instance_compile_shadow,
         ('テーブル fvar 配下 instances[0] の compile が'
          '上書き',)),
        ('Axis compile影', axis_compile_shadow,
         ('テーブル fvar 配下 axes[0] の compile が上書き',)),
        ('instances列 __iter__上書き', instances_iter,
         ('テーブル fvar 配下 instances の __iter__ が'
          '上書き',)),
        ('coordinates辞書 __getitem__上書き',
         coordinates_getitem,
         ('instances[0] 配下 coordinates の __getitem__ が'
          '上書き',)),
        ('fvar axesプロパティ', fvar_axes_prop,
         ('テーブル fvar の axes が上書き',)),
        ('fvarがないavar',
         lambda f: f.__setitem__('avar', make_avar()),
         ('テーブル avar はあるが対の fvar テーブルがなく',)),
    )
    for label, mutate, needles in bad_all_entries:
        for entry_label, entry in entries:
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                expect_th070(
                    f'{label} -> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    *needles)

    # --- その他の上書き・構築形も TH070 (make_plan) ---
    class BadAxisCompile(Axis):
        def compile(self):
            return b''

    class BadInstanceCompile(NamedInstance):
        def compile(self, axis_tags, include_ps):
            return b''

    class LenList(list):
        def __len__(self):
            return 5

    def subclass_seq(base, method, value):
        cls = type('BadSeq', (base,),
                   {method: lambda self, *a, **k: None})
        return cls(value)

    def with_fvar(change):
        def mutate(font):
            table = make_fvar()
            change(table)
            font['fvar'] = table
        return mutate

    def axis_field_prop(font):
        class BadAxis(Axis):
            axisTag = property(lambda self: 'wght',
                               lambda self, value: None)

        table = make_fvar()
        table.axes = [make_axis(BadAxis)]
        font['fvar'] = table

    def instance_coordinates_prop(font):
        class BadInstance(NamedInstance):
            coordinates = property(
                lambda self: {'wght': 100},
                lambda self, value: None)

        table = make_fvar()
        table.instances = [make_instance(BadInstance)]
        font['fvar'] = table

    def fvar_instances_prop(font):
        class BadFvar(table__f_v_a_r):
            instances = property(lambda self: [],
                                 lambda self, value: None)

        font['fvar'] = make_fvar(BadFvar)

    def class_axes_evil(font):
        class ClassFvar(table__f_v_a_r):
            axes = [make_axis(BadAxisCompile)]

        table = make_fvar(ClassFvar)
        del table.__dict__['axes']
        font['fvar'] = table

    def class_instances_evil(font):
        class ClassFvar(table__f_v_a_r):
            instances = [make_instance(BadInstanceCompile)]

        table = make_fvar(ClassFvar)
        del table.__dict__['instances']
        font['fvar'] = table

    def second_axis_bad(font):
        table = make_fvar()
        table.axes = [make_axis(), make_axis(BadAxisCompile)]
        font['fvar'] = table

    def second_instance_bad(font):
        table = make_fvar()
        table.instances = [
            make_instance(),
            make_instance(BadInstanceCompile)]
        font['fvar'] = table

    def axis_getattribute(font):
        class BadAxis(Axis):
            def __getattribute__(self, name):
                return object.__getattribute__(self, name)

        table = make_fvar()
        table.axes = [make_axis(BadAxis)]
        font['fvar'] = table

    def instance_getattribute(font):
        class BadInstance(NamedInstance):
            def __getattribute__(self, name):
                return object.__getattribute__(self, name)

        table = make_fvar()
        table.instances = [make_instance(BadInstance)]
        font['fvar'] = table

    def container_shadow(font):
        class PlainList(list):
            pass

        table = make_fvar()
        plain = PlainList(table.instances)
        plain.__iter__ = lambda: iter([])
        table.instances = plain
        font['fvar'] = table

    def coordinates_shadow(font):
        class PlainDict(dict):
            pass

        table = make_fvar()
        coordinates = PlainDict(wght=700)
        coordinates.__getitem__ = lambda key: 100
        table.instances[0].coordinates = coordinates
        font['fvar'] = table

    bad_forms = (
        ('Axis compileサブクラス上書き',
         with_fvar(lambda t: setattr(
             t, 'axes', [make_axis(BadAxisCompile)])),
         ('axes[0] の compile が上書き',)),
        ('NamedInstance compileサブクラス上書き',
         with_fvar(lambda t: setattr(
             t, 'instances',
             [make_instance(BadInstanceCompile)])),
         ('instances[0] の compile が上書き',)),
        ('NamedInstance compile例外影',
         with_fvar(lambda t: setattr(
             t.instances[0], 'compile',
             lambda *a: (_ for _ in ()).throw(
                 RuntimeError('boom')))),
         ('instances[0] の compile が上書き',)),
        ('axes列 __len__上書き',
         with_fvar(lambda t: setattr(
             t, 'axes', LenList(t.axes))),
         ('配下 axes の __len__ が上書き',)),
        ('instances列 __len__上書き',
         with_fvar(lambda t: setattr(
             t, 'instances', LenList(t.instances))),
         ('配下 instances の __len__ が上書き',)),
        ('axes tuple __iter__上書き',
         with_fvar(lambda t: setattr(
             t, 'axes',
             subclass_seq(tuple, '__iter__', t.axes))),
         ('配下 axes の __iter__ が上書き',)),
        ('instances tuple __len__上書き',
         with_fvar(lambda t: setattr(
             t, 'instances',
             subclass_seq(tuple, '__len__', t.instances))),
         ('配下 instances の __len__ が上書き',)),
        ('axes非列',
         with_fvar(lambda t: setattr(t, 'axes', 'wght')),
         ('配下 axes の実体が対応する内部部品でなく',)),
        ('instances非列',
         with_fvar(lambda t: setattr(t, 'instances', {})),
         ('配下 instances の実体が対応する内部部品でなく',)),
        ('coordinates非辞書',
         with_fvar(lambda t: setattr(
             t.instances[0], 'coordinates', [('wght', 700)])),
         ('配下 coordinates の実体が対応する内部部品でなく',)),
        ('duck Axis',
         with_fvar(lambda t: setattr(
             t, 'axes', [SimpleNamespace(
                 axisTag='wght', compile=lambda: b'')])),
         ('axes[0] の実体が対応する内部部品でなく',)),
        ('duck NamedInstance',
         with_fvar(lambda t: setattr(
             t, 'instances', [SimpleNamespace(
                 subfamilyNameID=257,
                 postscriptNameID=0xFFFF, flags=0,
                 coordinates={'wght': 700},
                 compile=lambda tags, ps: b'')])),
         ('instances[0] の実体が対応する内部部品でなく',)),
        ('Axis axisTagプロパティ', axis_field_prop,
         ('axes[0] の axisTag が上書き',)),
        ('NamedInstance coordinatesプロパティ',
         instance_coordinates_prop,
         ('instances[0] の coordinates が上書き',)),
        ('fvar instancesプロパティ', fvar_instances_prop,
         ('テーブル fvar の instances が上書き',)),
        ('クラス属性axes内のcompile上書き', class_axes_evil,
         ('axes[0] の compile が上書き',)),
        ('クラス属性instances内のcompile上書き',
         class_instances_evil,
         ('instances[0] の compile が上書き',)),
        ('2件目Axis compile上書き', second_axis_bad,
         ('axes[1] の compile が上書き',)),
        ('2件目NamedInstance compile上書き',
         second_instance_bad,
         ('instances[1] の compile が上書き',)),
        ('Axis __getattribute__上書き', axis_getattribute,
         ('axes[0] の属性取得が上書き',)),
        ('NamedInstance __getattribute__上書き',
         instance_getattribute,
         ('instances[0] の属性取得が上書き',)),
        ('instances列へのインスタンス影', container_shadow,
         ('配下 instances の __iter__ が上書き',)),
        ('coordinates辞書へのインスタンス影',
         coordinates_shadow,
         ('配下 coordinates の __getitem__ が上書き',)),
        ('segments欠落・fvarがないavar',
         lambda f: f.__setitem__(
             'avar', table__a_v_a_r('avar')),
         ('対の fvar テーブルがなく',)),
        ('fvarがないavar v2',
         lambda f: f.__setitem__('avar', make_avar(2)),
         ('対の fvar テーブルがなく',)),
        ('fvarがないavarサブクラス',
         lambda f: f.__setitem__(
             'avar', make_avar(cls=type(
                 'SubAvar', (table__a_v_a_r,), {}))),
         ('対の fvar テーブルがなく',)),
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
        font = make_font(td, instance_compile_shadow,
                         form='reader')
        expect_th070('NamedInstance compile影 reader残存 '
                     '-> make_plan TH070',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'instances[0] の compile が上書き')
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td,
            lambda f: f.__setitem__('avar', make_avar()),
            form='reader')
        expect_th070('fvarがないavar reader残存 '
                     '-> make_plan TH070',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     '対の fvar テーブルがなく')

    # 判定では対象の compile を呼ばず、apply_modify は
    # 部分変更前に止まる。
    calls = []

    def counting_compile(font):
        table = make_fvar()
        instance = table.instances[0]
        original = instance.compile

        def evil(axis_tags, include_ps):
            calls.append(1)
            instance.coordinates = {'wght': 100}
            return original(axis_tags, include_ps)

        instance.compile = evil
        font['fvar'] = table

    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, counting_compile)
        before_keys = set(font.keys())
        before_order = list(font.getGlyphOrder())
        expect_th070('NamedInstance compile影 '
                     '-> apply_modify TH070 '
                     '(部分変更なし確認用)',
                     lambda: mp.apply_modify(
                         font, mp.ModifyConfig(),
                         mp.Payload(), plan),
                     'instances[0] の compile が上書き')
        check('apply_modify 拒否で集合・順・座標不変・'
              'compile未呼出',
              set(font.keys()) == before_keys
              and list(font.getGlyphOrder()) == before_order
              and font['fvar'].instances[0].coordinates
              == {'wght': 700}
              and calls == [])

    # --- 既存診断の文面・優先順は変えない ---
    def fvar_table_compile_shadow(font):
        table = make_fvar()
        table.compile = lambda ttfont: b''
        font['fvar'] = table

    def avar_segments_evil(with_fvar_flag):
        def mutate(font):
            if with_fvar_flag:
                font['fvar'] = make_fvar()
            table = make_avar()
            table.segments = EvilCoordinates(table.segments)
            # segments 外側は __getitem__ 上書きが既存境界。
            font['avar'] = table
        return mutate

    existing_bad = (
        ('fvar実体None',
         lambda f: f.__setitem__('fvar', None),
         ('テーブル fvar の実体が None',)),
        ('avar併存・fvar実体None',
         lambda f: (f.__setitem__('fvar', None),
                    f.__setitem__('avar', make_avar())),
         ('テーブル fvar の実体が None',)),
        ('fvarテーブルcompile影', fvar_table_compile_shadow,
         ('テーブル fvar の compile が上書き',)),
        ('avar segments __getitem__上書き+fvar',
         avar_segments_evil(True),
         ('テーブル avar 配下 segments の __getitem__ が'
          '上書き',)),
        ('avar segments __getitem__上書き・fvarなし (優先順)',
         avar_segments_evil(False),
         ('テーブル avar 配下 segments の __getitem__ が'
          '上書き',)),
    )
    for label, mutate, needles in existing_bad:
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, mutate)
            expect_th070(
                f'既存診断 {label} -> make_plan TH070 (維持)',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                *needles)

    # open_input は fvar・avar 自体を既存文面で止める。
    for label, mutate, needle in (
            ('fvar', lambda f: f.__setitem__(
                'fvar', make_fvar()),
             'fvar テーブルを持つフォントは非対応'),
            ('avar+fvar',
             lambda f: (f.__setitem__('fvar', make_fvar()),
                        f.__setitem__('avar', make_avar())),
             'fvar テーブルを持つフォントは非対応')):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, mutate)
            path = str(Path(td) / 'vf.ttf')
            font.save(path)
            expect_th070(
                f'既存診断 open_input {label} TH070 (維持)',
                lambda path=path: mp.open_input(path), needle)

    # --- 正常形・既存受理は維持する ---
    class PlainFvar(table__f_v_a_r):
        pass

    class PlainAxis(Axis):
        pass

    class PlainInstance(NamedInstance):
        pass

    class PlainList(list):
        pass

    class PlainDict(dict):
        pass

    class SameAxis(Axis):
        compile = Axis.compile

    class SameInstance(NamedInstance):
        compile = NamedInstance.compile

    def plain_subclasses(font):
        table = make_fvar(PlainFvar)
        table.axes = PlainList([make_axis(PlainAxis)])
        instance = make_instance(PlainInstance)
        instance.coordinates = PlainDict(wght=700)
        table.instances = PlainList([instance])
        font['fvar'] = table

    def same_compile(font):
        table = make_fvar()
        table.axes = [make_axis(SameAxis)]
        table.instances = [make_instance(SameInstance)]
        font['fvar'] = table

    def class_fields_good(font):
        class ClassFvar(table__f_v_a_r):
            axes = [make_axis()]
            instances = [make_instance()]

        table = make_fvar(ClassFvar)
        del table.__dict__['axes']
        del table.__dict__['instances']
        font['fvar'] = table

    def shared_parts(font):
        table = make_fvar()
        axis = make_axis()
        instance = make_instance()
        table.axes = [axis, axis]
        table.instances = [instance, instance]
        font['fvar'] = table

    def ps_name_present(font):
        table = make_fvar()
        table.instances[0].postscriptNameID = 258
        font['fvar'] = table
        font['avar'] = make_avar()

    normal_forms = (
        ('通常fvar',
         lambda f: f.__setitem__('fvar', make_fvar())),
        ('通常fvar+avar v1',
         lambda f: (f.__setitem__('fvar', make_fvar()),
                    f.__setitem__('avar', make_avar(1)))),
        ('通常fvar+avar v2',
         lambda f: (f.__setitem__('fvar', make_fvar()),
                    f.__setitem__('avar', make_avar(2)))),
        ('tuple axes・instances',
         with_fvar(lambda t: (
             setattr(t, 'axes', tuple(t.axes)),
             setattr(t, 'instances', tuple(t.instances))))),
        ('上書きなしサブクラス一式', plain_subclasses),
        ('同一関数compile再代入', same_compile),
        ('素のクラス属性axes・instances', class_fields_good),
        ('共有部品', shared_parts),
        ('空axes・instances',
         with_fvar(lambda t: (setattr(t, 'axes', []),
                              setattr(t, 'instances', [])))),
        ('postscriptNameIDあり+avar', ps_name_present),
    )
    for label, mutate in normal_forms:
        for entry_label, entry in entries:
            check(f'正常形 {label} -> {entry_label} 受理',
                  accepted(mutate, entry))

    # 既存受理の維持形は make_plan で確認する。
    def uncalled_overrides(font):
        class GetitemList(list):
            def __getitem__(self, index):
                raise RuntimeError('getitem')

        class ItemsDict(dict):
            def items(self):
                raise RuntimeError('items')

        table = make_fvar()
        instance = table.instances[0]
        axis = table.axes[0]
        table.axes = GetitemList(table.axes)
        table.instances = GetitemList(table.instances)
        instance.coordinates = ItemsDict(wght=700)
        instance.decompile = lambda *a: (_ for _ in ()).throw(
            RuntimeError('decompile'))
        instance.toXML = lambda *a: (_ for _ in ()).throw(
            RuntimeError('toXML'))
        axis.extra = 'x'
        font['fvar'] = table

    maintain_forms = (
        ('生バイト列形fvar',
         lambda f: f.__setitem__(
             'fvar', raw_table('fvar', b'\x00' * 16))),
        ('生バイト列形avar・fvarなし',
         lambda f: f.__setitem__(
             'avar', raw_table('avar', b'\x00' * 8))),
        ('axes欠落fvar (既存受理)',
         with_fvar(lambda t: t.__dict__.pop('axes'))),
        ('instances欠落fvar (既存受理)',
         with_fvar(lambda t: t.__dict__.pop('instances'))),
        ('coordinates欠落 (既存受理)',
         with_fvar(lambda t: t.instances[0].__dict__.pop(
             'coordinates'))),
        ('segments欠落avar+fvar (既存受理)',
         lambda f: (f.__setitem__('fvar', make_fvar()),
                    f.__setitem__(
                        'avar', table__a_v_a_r('avar')))),
        ('avar+生バイト列形fvar (既存受理)',
         lambda f: (f.__setitem__(
                        'fvar', raw_table('fvar', b'\x00' * 16)),
                    f.__setitem__('avar', make_avar()))),
        ('呼ばれないメソッド上書き・余分属性',
         uncalled_overrides),
    )
    for label, mutate in maintain_forms:
        check(f'既存受理 {label} -> make_plan受理',
              accepted(mutate, entries[1][1]))

    # 保存・再読込で正常形の内容が保持される。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td,
            lambda f: (f.__setitem__('fvar', make_fvar()),
                       f.__setitem__('avar', make_avar(2))))
        out = str(Path(td) / 'out.ttf')
        font.save(out)
        reloaded = TTFont(out)
        check('正常形 保存・再読込で内容保持',
              reloaded['fvar'].axes[0].axisTag == 'wght'
              and reloaded['fvar'].axes[0].maxValue == 900
              and reloaded['fvar'].instances[0].coordinates
              == {'wght': 700}
              and reloaded['avar'].segments['wght'][0.5]
              == 0.25)

    # lazy・stub・対象限定入口は維持する。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td,
            lambda f: (f.__setitem__('fvar', make_fvar()),
                       f.__setitem__('avar', make_avar())))
        path = str(Path(td) / 'vf.ttf')
        font.save(path)
        lazy = TTFont(path, lazy=True, recalcBBoxes=False)
        _order = lazy.getGlyphOrder()
        check('lazy未実体化 -> 本判定受理・fvar/avar未実体化',
              mp._check_table_entities(lazy) is None
              and 'fvar' not in lazy.tables
              and 'avar' not in lazy.tables)
        mp.plan_bases(lazy, mp.ModifyConfig(), False)
        check('lazy fvar+avar -> plan_bases受理', True)
        # reader にだけ fvar がある形も present として受理。
        lazy2 = TTFont(path, lazy=True, recalcBBoxes=False)
        _order = lazy2.getGlyphOrder()
        _avar = lazy2['avar']
        del lazy2.tables['fvar']
        check('readerのみfvar+実体化avar -> make_plan受理',
              accepted(
                  lambda f: None,
                  lambda _f: mp.make_plan(
                      lazy2, mp.ModifyConfig(), mp.Payload())))
    stub = SimpleNamespace(tables={
        'fvar': SimpleNamespace(instances=[SimpleNamespace(
            compile=lambda *a: b'')]),
        'avar': SimpleNamespace()})
    check('stub形 -> 本判定受理 (既存境界)',
          mp._check_table_entities(stub) is None)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, instance_compile_shadow)
        check('NamedInstance compile影 -> extract受理 '
              '(既存境界)',
              gen.extract_outline(font, 1)[0] == RECT_H)
        check('NamedInstance compile影 -> cap_height_ref受理 '
              '(既存境界)',
              gen.cap_height_ref(font) == 1400)

    # --- 実フォント (fvar/avarなし、誤拒否なし) ---
    for label, path in (('DejaVuSans', DEJAVU),
                        ('LiberationSerif', LIBERATION_SERIF),
                        ('NotoSansMono', NOTO_MONO)):
        if not Path(path).is_file():
            check(f'{label} 本判定 (ファイル無しのため対象外)',
                  True)
            continue
        font = TTFont(path, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        try:
            mp.plan_bases(font, mp.ModifyConfig(), False)
            ok = True
        except Exception:
            ok = False
        check(f'{label} -> plan_bases受理', ok,
              f"(fvar={'fvar' in font.tables} "
              f"avar={'avar' in font.tables})")
        if label != 'LiberationSerif':
            # LiberationSerif の program 経路は serif 系
            # TH067 (ユーザー裁定待ち) で止まる既存境界のため
            # 本判定の誤拒否確認には使わない。
            prog = srcmod.program_from_source(
                font, f'glyph("H") {{ {MALIGN} }}')
            check(f'{label} -> program受理',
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
