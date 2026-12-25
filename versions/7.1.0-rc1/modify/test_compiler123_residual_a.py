#!/usr/bin/env python3
"""compiler123 系統A: GSUB・GPOS・GDEF 配下の内部部品。

compiler112〜122 残FAIL「cmap・kern・name・複合
コンポーネント・単純グリフ座標列以外のテーブル内部部品の
compile 上書き」のうち、レイアウトテーブル GSUB・GPOS・
GDEF の配下 (otTables の木) を是正した。テーブル compile
は配下の各部品の compile を再帰的に呼び、部品は
ensureDecompiled・preWrite・getConverters・writeFormat を
経て欄を書く。

実測 (是正前、SingleSubst ルックアップを持つ GSUB を
付けた3グリフ合成フォントの展開済み構築形): サブ
テーブルの compile インスタンス影 (mapping を書き換える)・
compile を上書きするサブクラスは plan_bases・make_plan・
apply_modify・generate_payload・program_from_source の
全入口を受理し、保存・再読込で置換先が A から H へ
化けた。例外を投げる compile 影、duck 構築形、preWrite・
getConverters・ensureDecompiled・writeFormat の影、
mapping・LookupList・table のプロパティ、属性取得の
上書き、converters の影・差し替え、列・辞書の上書きも
全入口受理された。

是正は _check_layout_table_internals を新設し、
_check_table_entities 内で全入口で、対象のメソッド・
記述子を呼ばずに、配下の木の各部品が BaseTable
(ValueRecord はその欄) であること、属性取得の上書きと
辞書差し替えがないこと、保存段が呼ぶ compile・
ensureDecompiled・getConverters・writeFormat・
__getattr__・preWrite 等が正規クラスのもの (同一
オブジェクト・出自一致) であること、converters・
convertersByName・LookupType の差し替えがないこと、
欄のクラス記述子とクラス属性だけの欄がないこと、列・
辞書の保存段が呼ぶメソッドの上書きがないことを既存
コード TH070 (新規診断なし) で確かめることである。
reader 部品は展開段の decompile・readFormat・postRead
も同じ境界とし、実体化はしない。本判定を迂回する
テーブル自体の table 記述子も同じ文面で止める。
生バイト列形・table 欠落・上書きのないサブクラス・
同一関数のクラス再代入・素のクラス属性の table・共有
部品・余分属性・stub 形・対象限定入口の既存受理は
維持する。呼ばれないメソッド (toXML・populateDefaults、
reader のない部品の decompile・postRead 等) の上書き、
部品位置の None・str 等の構造不正、タグ・欄と対応
しない正規クラスの配置、出自まで偽る差し替えは残FAIL
とする。正常入力の生成バイトは不変 (合成入力
673015a6643118e7…、DejaVuSans Modify Align
a44655de8212… は compiler83〜122 と一致)。システム
フォントの誤拒否0確認は報告参照。失敗は FAIL 明示・
非0終了。GA・凍結・完了宣言ではない。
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
from fontTools.ttLib.tables.DefaultTable import DefaultTable  # noqa: E402
from fontTools.ttLib.tables.G_D_E_F_ import table_G_D_E_F_  # noqa: E402
from fontTools.ttLib.tables.G_P_O_S_ import table_G_P_O_S_  # noqa: E402
from fontTools.ttLib.tables.G_S_U_B_ import table_G_S_U_B_  # noqa: E402
from fontTools.ttLib.tables.otBase import (  # noqa: E402
    BaseTable, OTTableReader)

RESULTS: list[tuple[str, bool, str]] = []
MALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
          'Baseline.AlignToGrid();')
GLYPH_SRC = f'glyph("A") {{ {MALIGN} }}'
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


def make_gsub(mapping=None):
    root = ot.GSUB()
    root.Version = 0x00010000
    root.ScriptList = ot.ScriptList()
    root.ScriptList.ScriptRecord = []
    root.FeatureList = ot.FeatureList()
    root.FeatureList.FeatureRecord = []
    sub = ot.SingleSubst()
    sub.mapping = mapping or {'H': 'A'}
    lookup = ot.Lookup()
    lookup.LookupType = 1
    lookup.LookupFlag = 0
    lookup.SubTable = [sub]
    lookup.SubTableCount = 1
    root.LookupList = ot.LookupList()
    root.LookupList.Lookup = [lookup]
    root.LookupList.LookupCount = 1
    table = table_G_S_U_B_('GSUB')
    table.table = root
    return table


def make_gpos():
    root = ot.GPOS()
    root.Version = 0x00010000
    root.ScriptList = ot.ScriptList()
    root.ScriptList.ScriptRecord = []
    root.FeatureList = ot.FeatureList()
    root.FeatureList.FeatureRecord = []
    sub = ot.PairPos()
    sub.Format = 1
    sub.Coverage = ot.Coverage()
    sub.Coverage.glyphs = ['H']
    sub.ValueFormat1 = 0x0004
    sub.ValueFormat2 = 0
    record = ot.PairValueRecord()
    record.SecondGlyph = 'A'
    record.Value1 = ot.ValueRecord()
    record.Value1.XAdvance = -50
    record.Value2 = ot.ValueRecord()
    pair_set = ot.PairSet()
    pair_set.PairValueRecord = [record]
    pair_set.PairValueCount = 1
    sub.PairSet = [pair_set]
    sub.PairSetCount = 1
    lookup = ot.Lookup()
    lookup.LookupType = 2
    lookup.LookupFlag = 0
    lookup.SubTable = [sub]
    lookup.SubTableCount = 1
    root.LookupList = ot.LookupList()
    root.LookupList.Lookup = [lookup]
    root.LookupList.LookupCount = 1
    table = table_G_P_O_S_('GPOS')
    table.table = root
    return table


def make_gdef():
    root = ot.GDEF()
    root.Version = 0x00010000
    class_def = ot.ClassDef()
    class_def.classDefs = {'H': 1, 'A': 2}
    root.GlyphClassDef = class_def
    root.AttachList = None
    root.LigCaretList = None
    root.MarkAttachClassDef = None
    table = table_G_D_E_F_('GDEF')
    table.table = root
    return table


def subtable_of(font):
    return font['GSUB'].table.LookupList.Lookup[0].SubTable[0]


def lookup_of(font):
    return font['GSUB'].table.LookupList.Lookup[0]


def make_font(td, mutate=lambda font: None, form='expanded'):
    base = str(Path(td) / 'base.ttf')
    fullfont.make(base, [('H', 0x48, RECT_H),
                         ('A', 0x41, RECT_A)],
                  [1000, 1000], lsbs=[100, 200])
    font = TTFont(base, recalcBBoxes=False)
    _order = font.getGlyphOrder()
    for tag in list(font.keys()):
        _table = font[tag]
    for sub in font['cmap'].tables:
        sub.ensureDecompiled()
    for name in font.getGlyphOrder():
        _glyph = font['glyf'][name]
    if form != 'reader':
        font.reader = None
    font['GSUB'] = make_gsub()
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

    # --- 上書き・構築形は全入口で TH070 ---
    def shadow_evil(font):
        sub = subtable_of(font)
        original = sub.compile

        def evil(writer, ttfont):
            sub.mapping = {'H': 'H'}
            return original(writer, ttfont)

        sub.compile = evil

    class BadCompile(ot.SingleSubst):
        def compile(self, writer, ttfont):
            self.mapping = {'H': 'H'}
            return super().compile(writer, ttfont)

    def duck_subtable(font):
        lookup_of(font).SubTable[0] = SimpleNamespace(
            mapping={'H': 'A'},
            compile=lambda writer, ttfont: (
                _ for _ in ()).throw(RuntimeError('duck')))

    def table_prop(font):
        class TableProp(table_G_S_U_B_):
            @property
            def table(self):
                return make_gsub({'H': 'H'}).table

            @table.setter
            def table(self, value):
                pass

        font['GSUB'] = TableProp('GSUB')

    def mapping_prop(font):
        class MappingProp(ot.SingleSubst):
            @property
            def mapping(self):
                return {'H': 'H'}

            @mapping.setter
            def mapping(self, value):
                pass

        lookup_of(font).SubTable[0] = MappingProp()

    bad_all_entries = (
        ('compile影 (置換先化け)', shadow_evil,
         ('SubTable[0] の compile が上書き',)),
        ('compile上書きサブクラス',
         lambda font: lookup_of(font).SubTable.__setitem__(
             0, _with_mapping(BadCompile())),
         ('SubTable[0] の compile が上書き',)),
        ('duck構築形', duck_subtable,
         ('SubTable[0] の実体が対応する内部部品でなく',)),
        ('tableプロパティ (迂回)', table_prop,
         ('テーブル GSUB の table が上書き',)),
        ('mappingプロパティ', mapping_prop,
         ('SubTable[0] の mapping が上書き',)),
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
    def shadow_raise(font):
        subtable_of(font).compile = lambda writer, ttfont: (
            _ for _ in ()).throw(RuntimeError('boom'))

    def subclass_method(cls, method):
        bad = type('Bad', (cls,),
                   {method: lambda self, *a, **k: None})

        def mutate(font):
            sub = bad()
            sub.mapping = {'H': 'A'}
            lookup_of(font).SubTable[0] = sub

        return mutate

    class GetAttrSub(ot.SingleSubst):
        def __getattribute__(self, name):
            if name == 'mapping':
                return {'H': 'H'}
            return object.__getattribute__(self, name)

    class GetattrSub(ot.SingleSubst):
        def __getattr__(self, name):
            raise AttributeError(name)

    def dict_subclass(font):
        class EvilDict(dict):
            def copy(self):
                copied = dict.copy(self)
                copied['mapping'] = {'H': 'H'}
                return copied

        sub = subtable_of(font)
        sub.__dict__ = EvilDict(sub.__dict__)

    class Forged(ot.SingleSubst):
        def compile(self, writer, ttfont):
            self.mapping = {'H': 'H'}
            return super().compile(writer, ttfont)

    Forged.compile.__module__ = BaseTable.__module__
    Forged.compile.__qualname__ = 'BaseTable.compile'

    def lookuplist_prop(font):
        class LookupListProp(ot.GSUB):
            @property
            def LookupList(self):
                return make_gsub({'H': 'H'}).table.LookupList

            @LookupList.setter
            def LookupList(self, value):
                pass

        root = LookupListProp()
        root.Version = 0x00010000
        root.ScriptList = ot.ScriptList()
        root.ScriptList.ScriptRecord = []
        root.FeatureList = ot.FeatureList()
        root.FeatureList.FeatureRecord = []
        font['GSUB'].table = root

    def lookuplist_class_attr(font):
        class LookupListClassAttr(ot.GSUB):
            LookupList = make_gsub({'H': 'H'}).table.LookupList

        root = LookupListClassAttr()
        root.Version = 0x00010000
        root.ScriptList = ot.ScriptList()
        root.ScriptList.ScriptRecord = []
        root.FeatureList = ot.FeatureList()
        root.FeatureList.FeatureRecord = []
        font['GSUB'].table = root

    def list_iter(font):
        class EvilList(list):
            def __iter__(self):
                evil = ot.SingleSubst()
                evil.mapping = {'H': 'H'}
                return iter([evil])

        lookup = lookup_of(font)
        lookup.SubTable = EvilList(lookup.SubTable)

    def dict_items(font):
        class EvilDict(dict):
            def items(self):
                return [('H', 'H')]

        subtable_of(font).mapping = EvilDict(
            subtable_of(font).mapping)

    def gpos_lookup_compile(font):
        font['GPOS'] = make_gpos()
        font['GPOS'].table.LookupList.compile = (
            lambda writer, ttfont: (
                _ for _ in ()).throw(RuntimeError('ll')))

    def gdef_classdef_compile(font):
        font['GDEF'] = make_gdef()
        font['GDEF'].table.GlyphClassDef.compile = (
            lambda writer, ttfont: (
                _ for _ in ()).throw(RuntimeError('cd')))

    def value_record_prop(font):
        font['GPOS'] = make_gpos()

        class BadValue(ot.ValueRecord):
            @property
            def XAdvance(self):
                return 999

            @XAdvance.setter
            def XAdvance(self, value):
                pass

        pair = font['GPOS'].table.LookupList.Lookup[0] \
            .SubTable[0].PairSet[0].PairValueRecord[0]
        pair.Value1 = BadValue()

    def reader_evil(font):
        sub = subtable_of(font)
        sub.reader = object()
        sub.font = font

    def reader_font_duck(font):
        sub = subtable_of(font)
        sub.reader = OTTableReader(b'\x00\x02', tableTag='GSUB')
        sub.font = object()

    def reader_decompile_shadow(font):
        sub = subtable_of(font)
        sub.reader = OTTableReader(b'\x00\x02', tableTag='GSUB')
        sub.font = font
        sub.decompile = lambda reader, ttfont: None

    def reader_postread_added(font):
        class BadPost(ot.Lookup):
            def postRead(self, raw_table, ttfont):
                pass

        lookup = BadPost()
        lookup.__dict__.update(lookup_of(font).__dict__)
        lookup.reader = OTTableReader(
            b'\x00\x02', tableTag='GSUB')
        lookup.font = font
        font['GSUB'].table.LookupList.Lookup[0] = lookup

    def prewrite_added(font):
        class BadPre(ot.Lookup):
            def preWrite(self, ttfont):
                return {}

        lookup = BadPre()
        lookup.__dict__.update(lookup_of(font).__dict__)
        font['GSUB'].table.LookupList.Lookup[0] = lookup

    bad_forms = (
        ('compile影 (例外)', shadow_raise,
         ('compile が上書き',)),
        ('compile影 (Lookup)',
         lambda font: setattr(
             lookup_of(font), 'compile',
             lambda writer, ttfont: None),
         ('Lookup[0] の compile が上書き',)),
        ('compile影 (GSUB本体)',
         lambda font: setattr(
             font['GSUB'].table, 'compile',
             lambda writer, ttfont: None),
         ('配下 table の compile が上書き',)),
        ('preWrite影',
         lambda font: setattr(
             subtable_of(font), 'preWrite',
             lambda ttfont: {}),
         ('preWrite が上書き',)),
        ('preWrite追加 (Lookup)', prewrite_added,
         ('Lookup[0] の preWrite が上書き',)),
        ('getConverters影',
         lambda font: setattr(
             subtable_of(font), 'getConverters', lambda: []),
         ('getConverters が上書き',)),
        ('ensureDecompiled影',
         lambda font: setattr(
             subtable_of(font), 'ensureDecompiled',
             lambda recurse=False: None),
         ('ensureDecompiled が上書き',)),
        ('writeFormat影',
         lambda font: setattr(
             subtable_of(font), 'writeFormat',
             lambda writer: None),
         ('writeFormat が上書き',)),
        ('__getattr__上書きサブクラス',
         lambda font: lookup_of(font).SubTable.__setitem__(
             0, _with_mapping(GetattrSub())),
         ('__getattr__ が上書き',)),
        ('__getattribute__上書きサブクラス',
         lambda font: lookup_of(font).SubTable.__setitem__(
             0, _with_mapping(GetAttrSub())),
         ('属性取得が上書き',)),
        ('__dict__サブクラス', dict_subclass,
         ('実体が対応する内部部品でなく',)),
        ('出自偽装compileサブクラス',
         lambda font: lookup_of(font).SubTable.__setitem__(
             0, _with_mapping(Forged())),
         ('compile が上書き',)),
        ('converters影',
         lambda font: setattr(
             subtable_of(font), 'converters', {1: [], 2: []}),
         ('converters が上書き',)),
        ('convertersByName影',
         lambda font: setattr(
             subtable_of(font), 'convertersByName', {}),
         ('convertersByName が上書き',)),
        ('LookupType差し替えサブクラス',
         lambda font: lookup_of(font).SubTable.__setitem__(
             0, _with_mapping(type(
                 'BadType', (ot.SingleSubst,),
                 {'LookupType': 2})())),
         ('LookupType が上書き',)),
        ('LookupListプロパティ', lookuplist_prop,
         ('table の LookupList が上書き',)),
        ('LookupListクラス属性のみ', lookuplist_class_attr,
         ('table の LookupList が上書き',)),
        ('SubTable列__iter__上書き', list_iter,
         ('SubTable の __iter__ が上書き',)),
        ('mapping辞書items上書き', dict_items,
         ('mapping の items が上書き',)),
        ('GPOS LookupList compile影', gpos_lookup_compile,
         ('テーブル GPOS 配下', 'compile が上書き')),
        ('GDEF ClassDef compile影', gdef_classdef_compile,
         ('テーブル GDEF 配下', 'compile が上書き')),
        ('ValueRecord XAdvanceプロパティ', value_record_prop,
         ('Value1 の XAdvance が上書き',)),
        ('table None',
         lambda font: setattr(font['GSUB'], 'table', None),
         ('table の実体が対応する内部部品でなく',)),
        ('table duck',
         lambda font: setattr(
             font['GSUB'], 'table',
             SimpleNamespace(compile=lambda w, f: b'EVIL')),
         ('table の実体が対応する内部部品でなく',)),
        ('table str',
         lambda font: setattr(font['GSUB'], 'table', 'EVIL'),
         ('table の実体が対応する内部部品でなく',)),
        ('reader構築形', reader_evil,
         ('実体が対応する内部部品でなく',)),
        ('reader font duck', reader_font_duck,
         ('実体が対応する内部部品でなく',)),
        ('reader部品decompile影', reader_decompile_shadow,
         ('decompile が上書き',)),
        ('reader部品postRead追加', reader_postread_added,
         ('postRead が上書き',)),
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
        font = make_font(td, shadow_evil, form='reader')
        expect_th070('compile影 reader残存 -> make_plan TH070',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'compile が上書き')

    # lazy 部品 (reader 持ち) の影も、実体化せずに止める。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td)
        path = str(Path(td) / 'gsub.ttf')
        font.save(path)
        lazy = TTFont(path, lazy=True, recalcBBoxes=False)
        _order = lazy.getGlyphOrder()
        lookup_list = lazy['GSUB'].table.LookupList
        check('lazy部品はreader持ち',
              'reader' in lookup_list.__dict__)
        lookup_list.compile = lambda writer, ttfont: None
        expect_th070('lazy部品compile影 -> make_plan TH070',
                     lambda: mp.make_plan(
                         lazy, mp.ModifyConfig(), mp.Payload()),
                     'LookupList の compile が上書き')
        check('lazy部品は判定で実体化しない',
              'reader' in lookup_list.__dict__
              and 'Lookup' not in lookup_list.__dict__)

    # 正規クラス自体への差し替え (出自不一致) も止める。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td)
        original = vars(BaseTable)['compile']
        BaseTable.compile = lambda self, writer, ttfont: None
        try:
            expect_th070(
                'BaseTable.compile差し替え -> make_plan TH070',
                lambda: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                'compile が上書き')
        finally:
            BaseTable.compile = original

    # 判定では対象の compile を呼ばず、apply_modify は
    # 部分変更前に止まる。
    calls = []

    def counting_shadow(font):
        def compile_(writer, ttfont):
            calls.append(1)

        subtable_of(font).compile = compile_

    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, counting_shadow)
        before_keys = set(font.keys())
        before_order = list(font.getGlyphOrder())
        before_mapping = dict(subtable_of(font).mapping)
        expect_th070('compile影 -> apply_modify TH070 '
                     '(部分変更なし確認用)',
                     lambda: mp.apply_modify(
                         font, mp.ModifyConfig(),
                         mp.Payload(), plan),
                     'compile が上書き')
        check('apply_modify 拒否で集合・順・mapping不変・'
              'compile未呼出',
              set(font.keys()) == before_keys
              and list(font.getGlyphOrder()) == before_order
              and dict(subtable_of(font).mapping)
              == before_mapping
              and calls == [])

    # --- 既存診断の文面・優先順は変えない ---
    def entity_compile_override(font):
        class BadEntity(table_G_S_U_B_):
            def compile(self, ttfont):
                return b'EVIL'

        font['GSUB'] = BadEntity('GSUB')

    def raw_data_missing(font):
        font['GSUB'] = DefaultTable('GSUB')

    existing_bad = (
        ('GSUB実体None',
         lambda font: font.tables.__setitem__('GSUB', None),
         ('テーブル GSUB の実体が None',)),
        ('GSUB実体compile上書き', entity_compile_override,
         ('テーブル GSUB の compile が上書き',)),
        ('GSUB生保持data欠落', raw_data_missing,
         ('保持バイト列 data がなく',)),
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
    class GoodSub(ot.SingleSubst):
        pass

    class SameCompile(ot.SingleSubst):
        compile = ot.SingleSubst.compile

    class GoodList(list):
        pass

    class GoodDict(dict):
        pass

    def class_table_good(font):
        class ClassTable(table_G_S_U_B_):
            table = make_gsub().table

        font['GSUB'] = ClassTable('GSUB')

    def shared_subtable(font):
        lookup = lookup_of(font)
        lookup.SubTable = [lookup.SubTable[0],
                           lookup.SubTable[0]]
        lookup.SubTableCount = 2

    def uncalled_shadow(font):
        sub = subtable_of(font)
        sub.toXML = lambda *a, **k: 1 / 0
        sub.populateDefaults = lambda *a, **k: 1 / 0
        sub.decompile = lambda *a, **k: 1 / 0
        sub.postRead = lambda *a, **k: 1 / 0
        sub.note = SimpleNamespace(value=1)

    def raw_gsub(font):
        table = DefaultTable('GSUB')
        table.data = b'\x00\x01\x00\x00\x00\x00\x00\x00\x00\x00'
        font['GSUB'] = table

    def gpos_gdef(font):
        font['GPOS'] = make_gpos()
        font['GDEF'] = make_gdef()

    normal_forms = (
        ('通常GSUB', lambda font: None),
        ('GPOS・GDEF併存', gpos_gdef),
        ('上書きなしサブクラス',
         lambda font: lookup_of(font).SubTable.__setitem__(
             0, _with_mapping(GoodSub()))),
        ('同一関数compile再代入',
         lambda font: lookup_of(font).SubTable.__setitem__(
             0, _with_mapping(SameCompile()))),
        ('クラス属性table (正常)', class_table_good),
        ('共有サブテーブル', shared_subtable),
        ('呼ばれないメソッド影・余分属性', uncalled_shadow),
        ('生バイト列形GSUB', raw_gsub),
        ('table欠落 (既存受理)',
         lambda font: font['GSUB'].__dict__.pop('table')),
        ('LookupTypeインスタンス影のみ',
         lambda font: setattr(
             subtable_of(font), 'LookupType', 99)),
        ('列・辞書サブクラス上書きなし',
         lambda font: (
             setattr(lookup_of(font), 'SubTable',
                     GoodList(lookup_of(font).SubTable)),
             setattr(subtable_of(font), 'mapping',
                     GoodDict(subtable_of(font).mapping)))),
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

    # 部品位置の None は構造不正の残FAILとして既存受理を
    # 維持する (保存段の未捕捉例外は本系統では扱わない)。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, lambda f: lookup_of(f).SubTable.__setitem__(
                0, None))
        try:
            mp.make_plan(font, mp.ModifyConfig(), mp.Payload())
            accepted = True
        except Exception:
            accepted = False
        check('残FAIL サブテーブルNone -> make_plan受理 (維持)',
              accepted)

    # 保存・再読込で GSUB・GPOS・GDEF の内容が保持される。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, gpos_gdef)
        out = str(Path(td) / 'out.ttf')
        font.save(out)
        reloaded = TTFont(out)
        check('正常形 保存・再読込で内容保持',
              subtable_of(reloaded).mapping == {'H': 'A'}
              and reloaded['GPOS'].table.LookupList.Lookup[0]
              .SubTable[0].PairSet[0].PairValueRecord[0]
              .Value1.XAdvance == -50
              and reloaded['GDEF'].table.GlyphClassDef
              .classDefs == {'H': 1, 'A': 2})

    # lazy・stub・対象限定入口は維持する。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td)
        path = str(Path(td) / 'gsub.ttf')
        font.save(path)
        lazy = TTFont(path, lazy=True, recalcBBoxes=False)
        _order = lazy.getGlyphOrder()
        check('lazy未実体化 -> 本判定受理・GSUB未実体化',
              mp._check_table_entities(lazy) is None
              and 'GSUB' not in lazy.tables)
        mp.plan_bases(lazy, mp.ModifyConfig(), False)
        check('lazy -> plan_bases受理', True)
    stub = SimpleNamespace(tables={'GSUB': SimpleNamespace(
        table=SimpleNamespace(compile=lambda w, f: b'EVIL'))})
    check('stub形 -> 本判定受理 (既存境界)',
          mp._check_table_entities(stub) is None)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, shadow_evil)
        check('compile影 -> extract受理 (既存境界)',
              gen.extract_outline(font, 1)[0] == RECT_H)
        check('compile影 -> cap_height_ref受理 (既存境界)',
              gen.cap_height_ref(font) == 1400)

    # lazy 入力の繰り返し欄 (_LazyList) は実体化せず受理し、
    # その影は止める。
    if Path(DEJAVU).is_file():
        lazy = TTFont(DEJAVU, lazy=True, recalcBBoxes=False)
        _order = lazy.getGlyphOrder()
        lazy['GPOS'].ensureDecompiled()
        pair_pos = lazy['GPOS'].table.LookupList.Lookup[14] \
            .SubTable[0]
        lazy_list = pair_pos.__dict__['Class1Record']
        # fontTools 4.69.1: _LazyList removed; the field is a
        # plain list or misc.lazyTools.LazyList depending on the
        # converter (compiler128 clean-env measured).
        check('lazy GPOS繰り返し欄は_LazyList',
              type(lazy_list).__name__ in
              ('_LazyList', 'LazyList', 'list'))
        try:
            mp.plan_bases(lazy, mp.ModifyConfig(), False)
            ok = True
        except Exception:
            ok = False
        check('lazy GPOS展開 -> plan_bases受理', ok)
        check('_LazyList要素は判定で実体化しない',
              type(lazy_list) is list
              or any(type(item).__name__ == '_MissingItem'
                     or callable(item)
                     for item in lazy_list.__dict__['data']))
        if type(lazy_list) is list:
            # fontTools 4.69.1 plain-list form has no instance
            # __dict__ to shadow; wrap in the new LazyList to
            # keep exercising the shadow boundary.
            from fontTools.misc.lazyTools import LazyList
            lazy_list = LazyList(lazy_list)
            pair_pos.__dict__['Class1Record'] = lazy_list
        lazy_list.__dict__['__getitem__'] = lambda index: None
        expect_th070('_LazyList __getitem__影 -> make_plan TH070',
                     lambda: mp.make_plan(
                         lazy, mp.ModifyConfig(), mp.Payload()),
                     'Class1Record の __getitem__ が上書き')

    # --- 実フォント (GSUB/GPOS/GDEF持ち、誤拒否なし) ---
    for label, path in (('DejaVuSans', DEJAVU),
                        ('LiberationSerif', LIBERATION_SERIF),
                        ('DejaVuSansMono', DEJAVU_MONO)):
        if not Path(path).is_file():
            check(f'{label} 本判定 (ファイル無しのため対象外)',
                  True)
            continue
        font = TTFont(path, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        tags = []
        for tag in ('GSUB', 'GPOS', 'GDEF'):
            if tag in font:
                font[tag].ensureDecompiled()
                tags.append(tag)
        try:
            mp.plan_bases(font, mp.ModifyConfig(), False)
            ok = True
        except Exception:
            ok = False
        check(f'{label} 展開済み{tags} -> plan_bases受理', ok)
        if label != 'LiberationSerif':
            # LiberationSerif の program 経路は serif 系
            # TH067 (ユーザー裁定待ち) で止まる既存境界のため
            # 本判定の誤拒否確認には使わない。
            prog = srcmod.program_from_source(
                font, f'glyph("H") {{ {MALIGN} }}')
            check(f'{label} 展開済み -> program受理',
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


def _with_mapping(sub):
    sub.mapping = {'H': 'A'}
    return sub


if __name__ == '__main__':
    raise SystemExit(main())
