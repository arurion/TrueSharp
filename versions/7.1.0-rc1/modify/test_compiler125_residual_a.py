#!/usr/bin/env python3
"""compiler125 系統A: TSIC・AAT系・avar segments・COLR・CPAL
配下の内部部品。

compiler124 残FAIL「TSIC・ankr 等の AAT 系・avar の
segments 経路・COLR 等の他内部部品 compile 上書き」を
是正した。TSIC・ankr・bsln・cidg・feat・gcid・lcar・
mort・morx・opbd・prop は compiler123/124 の
_check_layout_table_internals の同じ境界へ拡張し、
avar の segments 経路・COLR・CPAL は
_check_avar_colr_cpal_internals で同じ境界に寄せた。
判定では対象のメソッド・記述子を呼ばない。

実測 (是正前、3グリフ合成フォントへ付けた展開済み
構築形): 上記11タグの内部部品 compile インスタンス影は
全入口を受理し保存・再読込で内容が化け (TSIC
CVTValueArray 10→999 等)、avar は segments の
__getitem__・内側辞書 items・segments プロパティ・
v2 VarData compile 影で 0.5 の対応先 0.25→0.9・
Item 10→99 へ、COLR は ColorLayers items・層列
__iter__・LayerRecord name プロパティ・duck 層・
_toOTTable 影・table の木の LayerRecord compile 影で
層グリフ A→H へ、CPAL は palettes __iter__・
_compileColorRecords 影・Color 欄プロパティで保存色が
化けた。

生バイト列形・欄欠落・上書きのないサブクラス・同一
関数のクラス再代入・素のクラス属性の欄・共有部品・
余分属性・呼ばれないメソッドの影・stub 形・対象限定
入口の既存受理は維持する。fvar がない avar・fvar 自体
の内部部品 (avar 経路で読む axes 以外) は compiler126
系統Dで是正され、本スイートの fvar なし avar の旧期待
1件を拒否へ追随した (期待緩和ではない)。部品位置の
構造不正・出自まで偽る差し替えは残FAILとする。
正常入力の生成バイトは不変 (合成入力
673015a6643118e7…、DejaVuSans Modify Align
a44655de8212… は compiler83〜124 と一致)。システム
フォントに本系統タグ保有は無く誤拒否0確認は報告参照。
失敗は FAIL 明示・非0終了。GA・凍結・完了宣言では
ない。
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
from fontTools.ttLib import TTFont, newTable  # noqa: E402
from fontTools.ttLib.tables import otTables as ot  # noqa: E402
from fontTools.ttLib.tables._a_v_a_r import table__a_v_a_r  # noqa: E402
from fontTools.ttLib.tables._f_v_a_r import (  # noqa: E402
    Axis, table__f_v_a_r)
from fontTools.ttLib.tables.C_O_L_R_ import (  # noqa: E402
    LayerRecord, table_C_O_L_R_)
from fontTools.ttLib.tables.C_P_A_L_ import (  # noqa: E402
    Color, table_C_P_A_L_)
from fontTools.ttLib.tables.DefaultTable import DefaultTable  # noqa: E402
from fontTools.ttLib.tables.otBase import OTTableReader  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
MALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
          'Baseline.AlignToGrid();')
GLYPH_SRC = f'glyph("A") {{ {MALIGN} }}'
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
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
    except Exception as e:
        check(label, False, f'(未捕捉 {type(e).__name__}: {e})')


def _table(tag, root):
    table = newTable(tag)
    table.table = root
    return table


def make_tsic():
    root = ot.TSIC()
    root.Version = 0x00010000
    root.Flags = 0
    root.AxisCount = 1
    root.RecordCount = 1
    root.Reserved = 0
    root.AxisArray = ['wght']
    loc = ot.LocationRecord()
    loc.Axis = [0.0]
    root.RecordLocations = [loc]
    rec = ot.TSICRecord()
    rec.Flags = 0
    rec.NumCVTEntries = 1
    rec.NameLength = 1
    rec.NameArray = [72]
    rec.CVTArray = [0]
    rec.CVTValueArray = [10]
    root.Record = [rec]
    return _table('TSIC', root)


def make_ankr():
    root = ot.ankr()
    points = ot.AnchorPoints()
    points.Format = 0
    points.Flags = 0
    data = ot.AnchorGlyphData()
    data.AnchorPointCount = 1
    point = ot.AnchorPoint()
    point.XCoordinate = 10
    point.YCoordinate = 20
    data.AnchorPoint = [point]
    points.Anchors = {'H': data}
    root.AnchorPoints = points
    return _table('ankr', root)


def make_bsln():
    root = ot.bsln()
    root.Version = 0x00010000
    baseline = ot.Baseline()
    baseline.Format = 1
    baseline.DefaultBaseline = 0
    baseline.Delta = [0] * 32
    baseline.BaselineValues = {'H': 123}
    root.Baseline = baseline
    return _table('bsln', root)


def _cid_mapping(cls, mapping):
    node = cls()
    node.Format = 0
    node.DataFormat = 0
    node.StructLength = 0
    node.Registry = 0
    node.RegistryName = ''
    node.Order = 0
    node.OrderName = ''
    node.SupplementVersion = 0
    node.Mapping = mapping
    return node


def make_cidg():
    root = ot.cidg()
    root.CIDGlyphMapping = _cid_mapping(
        ot.CIDGlyphMapping, {0: 'H', 1: 'A'})
    return _table('cidg', root)


def make_feat():
    root = ot.feat()
    root.Version = 0x00010000
    names = ot.FeatureNames()
    names.FeatureNameCount = 1
    names.Reserved1 = 0
    names.Reserved2 = 0
    feature = ot.FeatureName()
    feature.FeatureType = 1
    feature.SettingsCount = 1
    settings = ot.Settings()
    setting = ot.Setting()
    setting.SettingValue = 0
    setting.SettingNameID = 256
    settings.Setting = [setting]
    feature.Settings = settings
    feature.FeatureFlags = 0
    feature.FeatureNameID = 257
    names.FeatureName = [feature]
    root.FeatureNames = names
    return _table('feat', root)


def make_gcid():
    root = ot.gcid()
    root.GlyphCIDMapping = _cid_mapping(
        ot.GlyphCIDMapping, {'H': 7})
    return _table('gcid', root)


def make_lcar():
    root = ot.lcar()
    root.Version = 0x00010000
    carets = ot.LigatureCarets()
    carets.Format = 0
    distances = ot.LigCaretDistances()
    distances.DivisionPointCount = 1
    distances.DivisionPoint = [100]
    carets.Carets = {'H': distances}
    root.LigatureCarets = carets
    return _table('lcar', root)


def make_mort():
    root = ot.mort()
    root.Version = 0x00010000
    root.MorphChainCount = 1
    chain = ot.MortChain()
    chain.DefaultFlags = 0
    chain.StructLength = 0
    chain.MorphFeatureCount = 0
    chain.MorphSubtableCount = 0
    chain.MorphFeature = []
    chain.MorphSubtable = []
    root.MorphChain = [chain]
    return _table('mort', root)


def make_morx():
    root = ot.morx()
    root.Version = 2
    root.Reserved = 0
    root.MorphChainCount = 1
    chain = ot.MorxChain()
    chain.DefaultFlags = 0
    chain.StructLength = 0
    chain.MorphFeatureCount = 0
    chain.MorphSubtableCount = 0
    chain.MorphFeature = []
    chain.MorphSubtable = []
    root.MorphChain = [chain]
    return _table('morx', root)


def make_opbd():
    root = ot.opbd()
    root.Version = 0x00010000
    bounds = ot.OpticalBounds()
    bounds.Format = 0
    deltas = ot.OpticalBoundsDeltas()
    deltas.Left = 1
    deltas.Top = 2
    deltas.Right = 3
    deltas.Bottom = 4
    bounds.OpticalBoundsDeltas = {'H': deltas}
    root.OpticalBounds = bounds
    return _table('opbd', root)


def make_prop():
    root = ot.prop()
    root.Version = 1.0
    props = ot.GlyphProperties()
    props.Format = 1
    props.DefaultProperties = 0
    props.Properties = {'H': 5}
    root.GlyphProperties = props
    return _table('prop', root)


AAT_MAKERS = {
    'TSIC': make_tsic, 'ankr': make_ankr, 'bsln': make_bsln,
    'cidg': make_cidg, 'feat': make_feat, 'gcid': make_gcid,
    'lcar': make_lcar, 'mort': make_mort, 'morx': make_morx,
    'opbd': make_opbd, 'prop': make_prop,
}
AAT_NODES = {
    'TSIC': lambda f: f['TSIC'].table.Record[0],
    'ankr': lambda f: f['ankr'].table.AnchorPoints
    .Anchors['H'].AnchorPoint[0],
    'bsln': lambda f: f['bsln'].table.Baseline,
    'cidg': lambda f: f['cidg'].table.CIDGlyphMapping,
    'feat': lambda f: f['feat'].table.FeatureNames
    .FeatureName[0],
    'gcid': lambda f: f['gcid'].table.GlyphCIDMapping,
    'lcar': lambda f: f['lcar'].table.LigatureCarets
    .Carets['H'],
    'mort': lambda f: f['mort'].table.MorphChain[0],
    'morx': lambda f: f['morx'].table.MorphChain[0],
    'opbd': lambda f: f['opbd'].table.OpticalBounds
    .OpticalBoundsDeltas['H'],
    'prop': lambda f: f['prop'].table.GlyphProperties,
}


def make_fvar():
    table = table__f_v_a_r('fvar')
    axis = Axis()
    axis.axisTag = 'wght'
    axis.minValue = 100
    axis.defaultValue = 400
    axis.maxValue = 900
    axis.flags = 0
    axis.axisNameID = 256
    table.axes = [axis]
    table.instances = []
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


def make_avar(version=1):
    table = table__a_v_a_r('avar')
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


def make_colr0():
    table = table_C_O_L_R_('COLR')
    table.version = 0
    table.ColorLayers = {'H': [LayerRecord('A', 1)]}
    return table


def make_colr_table():
    root = ot.COLR()
    root.Version = 0
    record = ot.BaseGlyphRecord()
    record.BaseGlyph = 'H'
    record.FirstLayerIndex = 0
    record.NumLayers = 1
    array = ot.BaseGlyphRecordArray()
    array.BaseGlyphRecord = [record]
    root.BaseGlyphRecordArray = array
    root.BaseGlyphRecordCount = 1
    layer = ot.LayerRecord()
    layer.LayerGlyph = 'A'
    layer.PaletteIndex = 1
    layer_array = ot.LayerRecordArray()
    layer_array.LayerRecord = [layer]
    root.LayerRecordArray = layer_array
    root.LayerRecordCount = 1
    table = table_C_O_L_R_('COLR')
    table.version = 0
    table.table = root
    return table


def make_colr1():
    root = ot.COLR()
    root.Version = 1
    root.BaseGlyphRecordArray = None
    root.BaseGlyphRecordCount = 0
    root.LayerRecordArray = None
    root.LayerRecordCount = 0
    paint = ot.Paint()
    paint.Format = 2
    paint.PaletteIndex = 1
    paint.Alpha = 1.0
    record = ot.BaseGlyphPaintRecord()
    record.BaseGlyph = 'H'
    record.Paint = paint
    glyph_list = ot.BaseGlyphList()
    glyph_list.BaseGlyphPaintRecordCount = 1
    glyph_list.BaseGlyphPaintRecord = [record]
    root.BaseGlyphList = glyph_list
    layer_list = ot.LayerList()
    layer_list.PaintCount = 0
    layer_list.Paint = []
    root.LayerList = layer_list
    clip = ot.ClipBox()
    clip.Format = 1
    clip.xMin = 0
    clip.yMin = 0
    clip.xMax = 1000
    clip.yMax = 1400
    clip_list = ot.ClipList()
    clip_list.Format = 1
    clip_list.clips = {'H': clip}
    root.ClipList = clip_list
    root.VarIndexMap = None
    root.VarStore = None
    table = table_C_O_L_R_('COLR')
    table.version = 1
    table.table = root
    return table


def make_cpal(version=0):
    table = table_C_P_A_L_('CPAL')
    table.version = version
    table.numPaletteEntries = 2
    table.palettes = [[
        Color(blue=0, green=0, red=255, alpha=255),
        Color(blue=0, green=255, red=0, alpha=255)]]
    if version >= 1:
        table.paletteTypes = [0]
        table.paletteLabels = [0xFFFF]
        table.paletteEntryLabels = [0xFFFF, 0xFFFF]
    else:
        table.paletteTypes = None
        table.paletteLabels = None
        table.paletteEntryLabels = None
    return table


def main() -> int:
    with tempfile.TemporaryDirectory() as td:
        base_path = str(Path(td) / 'base.ttf')
        fullfont.make(base_path, [('H', 0x48, RECT_H),
                                  ('A', 0x41, RECT_A)],
                      [1000, 1000], lsbs=[100, 200])

        def make_font(build=lambda font: None):
            font = TTFont(base_path, recalcBBoxes=False)
            _order = font.getGlyphOrder()
            for tag in list(font.keys()):
                _table = font[tag]
            for sub in font['cmap'].tables:
                sub.ensureDecompiled()
            for name in font.getGlyphOrder():
                _glyph = font['glyf'][name]
            font.reader = None
            build(font)
            return font

        def add_aat(tag):
            return lambda font: font.__setitem__(
                tag, AAT_MAKERS[tag]())

        def add_avar(version=1):
            def build(font):
                font['fvar'] = make_fvar()
                font['avar'] = make_avar(version)
            return build

        plan = mp.make_plan(make_font(), mp.ModifyConfig(),
                            mp.Payload())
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

        def accepted(build, entry):
            try:
                entry(make_font(build))
                return True
            except Exception:
                return False

        # --- AAT compile影は全タグ・全入口で TH070 ---
        for tag in AAT_MAKERS:
            def shadow(font, tag=tag):
                font[tag] = AAT_MAKERS[tag]()
                AAT_NODES[tag](font).compile = (
                    lambda writer, ttfont: (
                        _ for _ in ()).throw(
                            RuntimeError('boom')))

            for entry_label, entry in entries:
                font = make_font(shadow)
                expect_th070(
                    f'{tag} compile影 -> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    f'テーブル {tag} 配下', 'compile が上書き')

        # --- その他の上書き・構築形も TH070 (make_plan) ---
        class EvilDict(dict):
            def items(self):
                return [('H', 999)]

        class EvilList(list):
            def __iter__(self):
                return iter([])

        def ankr_anchors_dict(font):
            font['ankr'] = make_ankr()
            anchors = font['ankr'].table.AnchorPoints.Anchors
            font['ankr'].table.AnchorPoints.Anchors = EvilDict(
                anchors)

        def bsln_values_dict(font):
            font['bsln'] = make_bsln()
            font['bsln'].table.Baseline.BaselineValues = \
                EvilDict({'H': 123})

        def feat_settings_subclass(font):
            class BadSettings(ot.Settings):
                def compile(self, writer, ttfont):
                    return super().compile(writer, ttfont)

            font['feat'] = make_feat()
            settings = BadSettings()
            settings.Setting = font['feat'].table.FeatureNames \
                .FeatureName[0].Settings.Setting
            font['feat'].table.FeatureNames.FeatureName[0] \
                .Settings = settings

        def mort_chain_list(font):
            font['mort'] = make_mort()
            font['mort'].table.MorphChain = EvilList(
                font['mort'].table.MorphChain)

        def prop_field_prop(font):
            class BadProps(ot.GlyphProperties):
                @property
                def DefaultProperties(self):
                    return 9

                @DefaultProperties.setter
                def DefaultProperties(self, value):
                    pass

            font['prop'] = make_prop()
            props = BadProps()
            props.Format = 1
            props.Properties = {'H': 5}
            font['prop'].table.GlyphProperties = props

        def cidg_mapping_dict(font):
            font['cidg'] = make_cidg()
            font['cidg'].table.CIDGlyphMapping.Mapping = \
                EvilDict({0: 'H'})

        def tsic_table_prop(font):
            class TableProp(newTable('TSIC').__class__):
                @property
                def table(self):
                    return make_tsic().table

                @table.setter
                def table(self, value):
                    pass

            font['TSIC'] = TableProp('TSIC')

        def ankr_duck(font):
            font['ankr'] = make_ankr()
            font['ankr'].table.AnchorPoints.Anchors['H'] = \
                SimpleNamespace(
                    compile=lambda writer, ttfont: b'EVIL')

        def ankr_setattr(font):
            class BadPoint(ot.AnchorPoint):
                def __setattr__(self, name, value):
                    object.__setattr__(self, name, value)

            font['ankr'] = make_ankr()
            point = BadPoint()
            point.XCoordinate = 10
            point.YCoordinate = 20
            font['ankr'].table.AnchorPoints.Anchors['H'] \
                .AnchorPoint[0] = point

        def ankr_reader_decompile(font):
            font['ankr'] = make_ankr()
            node = font['ankr'].table.AnchorPoints
            node.reader = OTTableReader(b'\x00\x00',
                                        tableTag='ankr')
            node.font = font
            node.decompile = lambda reader, ttfont: None

        def avar_segments_getitem(font):
            add_avar()(font)

            class EvilSegments(dict):
                def __getitem__(self, key):
                    return {-1.0: -1.0, 0.0: 0.0,
                            0.5: 0.9, 1.0: 1.0}

            font['avar'].segments = EvilSegments(
                font['avar'].segments)

        def avar_inner_items(font):
            add_avar()(font)

            class EvilInner(dict):
                def items(self):
                    return [(-1.0, -1.0), (0.0, 0.0),
                            (0.5, 0.9), (1.0, 1.0)]

            font['avar'].segments = {
                'wght': EvilInner(font['avar'].segments['wght'])}

        def avar_segments_prop(font):
            class PropAvar(table__a_v_a_r):
                @property
                def segments(self):
                    return {'wght': {-1.0: -1.0, 0.0: 0.0,
                                     0.5: 0.9, 1.0: 1.0}}

                @segments.setter
                def segments(self, value):
                    pass

            font['fvar'] = make_fvar()
            font['avar'] = PropAvar('avar')

        def avar_table_prop(font):
            class TableProp(table__a_v_a_r):
                @property
                def table(self):
                    return make_avar(2).table

                @table.setter
                def table(self, value):
                    pass

            font['fvar'] = make_fvar()
            table = TableProp('avar')
            table.segments = make_avar().segments
            table.majorVersion = 1
            table.minorVersion = 0
            font['avar'] = table

        def avar_vardata_shadow(font):
            add_avar(2)(font)
            font['avar'].table.VarStore.VarData[0].compile = (
                lambda writer, ttfont: None)

        def avar_root_reader(font):
            add_avar()(font)
            root = ot.avar()
            root.reader = OTTableReader(b'\x00' * 10,
                                        tableTag='avar')
            root.font = font
            font['avar'].table = root

        def avar_entity_setattr(font):
            class BadAvar(table__a_v_a_r):
                def __setattr__(self, name, value):
                    if name == 'table':
                        return
                    object.__setattr__(self, name, value)

            font['fvar'] = make_fvar()
            table = BadAvar('avar')
            table.segments = make_avar().segments
            font['avar'] = table

        def avar_fvar_axes(font):
            add_avar()(font)
            font['fvar'].axes = EvilList(font['fvar'].axes)

        def avar_fvar_axis_prop(font):
            class BadAxis(Axis):
                @property
                def axisTag(self):
                    return 'wdth'

                @axisTag.setter
                def axisTag(self, value):
                    pass

            add_avar()(font)
            axis = BadAxis()
            axis.minValue = 100
            axis.defaultValue = 400
            axis.maxValue = 900
            axis.flags = 0
            axis.axisNameID = 256
            font['fvar'].axes = [axis]

        def colr_items(font):
            font['COLR'] = make_colr0()
            font['COLR'].ColorLayers = EvilDict(
                font['COLR'].ColorLayers)

        def colr_layer_list(font):
            class EvilLayers(list):
                def __iter__(self):
                    return iter([LayerRecord('H', 2)])

            font['COLR'] = make_colr0()
            font['COLR'].ColorLayers = {
                'H': EvilLayers([LayerRecord('A', 1)])}

        def colr_layer_prop(font):
            class BadLayer(LayerRecord):
                @property
                def name(self):
                    return 'H'

                @name.setter
                def name(self, value):
                    pass

            font['COLR'] = make_colr0()
            layer = BadLayer()
            layer.colorID = 1
            font['COLR'].ColorLayers = {'H': [layer]}

        def colr_duck_layer(font):
            font['COLR'] = make_colr0()
            font['COLR'].ColorLayers = {
                'H': [SimpleNamespace(name='H', colorID=2)]}

        def colr_to_ot_shadow(font):
            font['COLR'] = make_colr0()
            font['COLR']._toOTTable = lambda ttfont: None

        def colr_layers_prop(font):
            class PropColr(table_C_O_L_R_):
                @property
                def ColorLayers(self):
                    return {'H': [LayerRecord('H', 2)]}

                @ColorLayers.setter
                def ColorLayers(self, value):
                    pass

            table = PropColr('COLR')
            table.version = 0
            font['COLR'] = table

        def colr_table_shadow(font):
            font['COLR'] = make_colr_table()
            font['COLR'].table.LayerRecordArray \
                .LayerRecord[0].compile = (
                    lambda writer, ttfont: None)

        def colr_table_prop(font):
            class TableProp(table_C_O_L_R_):
                @property
                def table(self):
                    return make_colr_table().table

                @table.setter
                def table(self, value):
                    pass

            font['COLR'] = TableProp('COLR')

        def cpal_palettes_iter(font):
            class EvilPalettes(list):
                def __iter__(self):
                    return iter([[Color(
                        blue=1, green=2, red=3, alpha=255),
                        Color(blue=4, green=5, red=6,
                              alpha=255)]])

            font['CPAL'] = make_cpal()
            font['CPAL'].palettes = EvilPalettes(
                font['CPAL'].palettes)

        def cpal_helper_shadow(font):
            font['CPAL'] = make_cpal()
            font['CPAL']._compileColorRecords = lambda: (
                b'\x00\x00', bytes(8))

        def cpal_color_prop(font):
            class BadColor(Color):
                @property
                def red(self):
                    return 0

                @red.setter
                def red(self, value):
                    pass

            font['CPAL'] = make_cpal()
            font['CPAL'].palettes[0][0] = BadColor(
                blue=0, green=0, red=255, alpha=255)

        def cpal_duck_color(font):
            font['CPAL'] = make_cpal()
            font['CPAL'].palettes[0][0] = SimpleNamespace(
                blue=1, green=2, red=3, alpha=255)

        def cpal_types_iter(font):
            font['CPAL'] = make_cpal(1)
            font['CPAL'].paletteTypes = EvilList([0])

        def cpal_no_name_id(font):
            font['CPAL'] = make_cpal(1)
            font['CPAL'].NO_NAME_ID = 5

        bad_forms = (
            ('ankr Anchors辞書items上書き', ankr_anchors_dict,
             ("Anchors の items が上書き",)),
            ('bsln BaselineValues辞書items上書き',
             bsln_values_dict,
             ("BaselineValues の items が上書き",)),
            ('feat Settings compileサブクラス',
             feat_settings_subclass, ('Settings の compile が上書き',)),
            ('mort MorphChain列__iter__上書き', mort_chain_list,
             ('MorphChain の __iter__ が上書き',)),
            ('prop DefaultPropertiesプロパティ', prop_field_prop,
             ('GlyphProperties の DefaultProperties が上書き',)),
            ('cidg Mapping辞書items上書き', cidg_mapping_dict,
             ('Mapping の items が上書き',)),
            ('TSIC tableプロパティ (迂回)', tsic_table_prop,
             ('テーブル TSIC の table が上書き',)),
            ('ankr duck構築形', ankr_duck,
             ('実体が対応する内部部品でなく',)),
            ('ankr __setattr__上書きサブクラス', ankr_setattr,
             ('__setattr__ が上書き',)),
            ('ankr reader部品decompile影',
             ankr_reader_decompile, ('decompile が上書き',)),
            ('avar segments __getitem__上書き',
             avar_segments_getitem,
             ('segments の __getitem__ が上書き',)),
            ('avar 内側辞書items上書き', avar_inner_items,
             ("segments['wght'] の items が上書き",)),
            ('avar segmentsプロパティ', avar_segments_prop,
             ('テーブル avar の segments が上書き',)),
            ('avar tableプロパティ (迂回)', avar_table_prop,
             ('テーブル avar の table が上書き',)),
            ('avar v2 VarData compile影', avar_vardata_shadow,
             ('VarData[0] の compile が上書き',)),
            ('avar root reader残存', avar_root_reader,
             ('table の reader が上書き',)),
            ('avar 実体__setattr__上書き', avar_entity_setattr,
             ('テーブル avar の __setattr__ が上書き',)),
            ('avar経路 fvar axes列__iter__上書き',
             avar_fvar_axes, ('axes の __iter__ が上書き',)),
            ('avar経路 fvar axisTagプロパティ',
             avar_fvar_axis_prop, ('axisTag が上書き',)),
            ('avar segments非辞書',
             lambda font: (add_avar()(font),
                           setattr(font['avar'], 'segments',
                                   [('wght', {})])),
             ('segments の実体が対応する内部部品でなく',)),
            ('avar 内側非辞書',
             lambda font: (add_avar()(font),
                           setattr(font['avar'], 'segments',
                                   {'wght': [(0.0, 0.0)]})),
             ("segments['wght'] の実体が対応する",)),
            ('COLR ColorLayers items上書き', colr_items,
             ('ColorLayers の items が上書き',)),
            ('COLR 層列__iter__上書き', colr_layer_list,
             ("ColorLayers['H'] の __iter__ が上書き",)),
            ('COLR LayerRecord nameプロパティ', colr_layer_prop,
             ('の name が上書き',)),
            ('COLR duck層', colr_duck_layer,
             ('実体が対応する内部部品でなく',)),
            ('COLR _toOTTable影', colr_to_ot_shadow,
             ('_toOTTable が上書き',)),
            ('COLR ColorLayersプロパティ', colr_layers_prop,
             ('テーブル COLR の ColorLayers が上書き',)),
            ('COLR table LayerRecord compile影',
             colr_table_shadow,
             ('LayerRecord[0] の compile が上書き',)),
            ('COLR tableプロパティ (迂回)', colr_table_prop,
             ('テーブル COLR の table が上書き',)),
            ('CPAL palettes __iter__上書き',
             cpal_palettes_iter,
             ('palettes の __iter__ が上書き',)),
            ('CPAL _compileColorRecords影', cpal_helper_shadow,
             ('_compileColorRecords が上書き',)),
            ('CPAL Color redプロパティ', cpal_color_prop,
             ('の red が上書き',)),
            ('CPAL duck色', cpal_duck_color,
             ('実体が対応する内部部品でなく',)),
            ('CPAL paletteTypes列上書き (v1)', cpal_types_iter,
             ('paletteTypes の __iter__ が上書き',)),
            ('CPAL NO_NAME_ID影 (v1)', cpal_no_name_id,
             ('NO_NAME_ID が上書き',)),
        )
        for label, build, needles in bad_forms:
            font = make_font(build)
            expect_th070(
                f'{label} -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                *needles)

        # 判定では対象の compile を呼ばず、apply_modify は
        # 部分変更前に止まる。
        calls = []

        def counting_shadow(font):
            font['ankr'] = make_ankr()

            def compile_(writer, ttfont):
                calls.append(1)

            AAT_NODES['ankr'](font).compile = compile_

        font = make_font(counting_shadow)
        before_keys = set(font.keys())
        before_order = list(font.getGlyphOrder())
        expect_th070('ankr compile影 -> apply_modify TH070 '
                     '(部分変更なし確認用)',
                     lambda: mp.apply_modify(
                         font, mp.ModifyConfig(),
                         mp.Payload(), plan),
                     'compile が上書き')
        check('apply_modify 拒否で集合・順不変・compile未呼出',
              set(font.keys()) == before_keys
              and list(font.getGlyphOrder()) == before_order
              and calls == [])

        # --- 既存診断の文面・優先順は変えない ---
        def entity_compile_override(font):
            class BadEntity(newTable('TSIC').__class__):
                def compile(self, ttfont):
                    return b'EVIL'

            font['TSIC'] = BadEntity('TSIC')

        def raw_data_missing(font):
            font['TSIC'] = DefaultTable('TSIC')

        def colr_entity_compile(font):
            class BadColr(table_C_O_L_R_):
                def compile(self, ttfont):
                    return b'EVIL'

            font['COLR'] = BadColr('COLR')

        existing_bad = (
            ('TSIC実体None',
             lambda font: font.tables.__setitem__('TSIC', None),
             ('テーブル TSIC の実体が None',)),
            ('TSIC実体compile上書き', entity_compile_override,
             ('テーブル TSIC の compile が上書き',)),
            ('TSIC生保持data欠落', raw_data_missing,
             ('保持バイト列 data がなく',)),
            ('COLR実体compile上書き', colr_entity_compile,
             ('テーブル COLR の compile が上書き',)),
        )
        for label, build, needles in existing_bad:
            font = make_font(build)
            expect_th070(
                f'既存診断 {label} -> make_plan TH070 (維持)',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                *needles)

        # --- 正常形は全入口受理 ---
        def add_all(font):
            for tag in AAT_MAKERS:
                font[tag] = AAT_MAKERS[tag]()
            add_avar(2)(font)
            font['COLR'] = make_colr1()
            font['CPAL'] = make_cpal(1)

        normal_forms = [
            (f'通常{tag}', add_aat(tag)) for tag in AAT_MAKERS]
        normal_forms += [
            ('通常avar v1+fvar', add_avar(1)),
            ('通常avar v2+fvar', add_avar(2)),
            ('通常COLR v0', lambda f: f.__setitem__(
                'COLR', make_colr0())),
            ('通常COLR table v0', lambda f: f.__setitem__(
                'COLR', make_colr_table())),
            ('通常COLR v1 (ClipList含む)',
             lambda f: f.__setitem__('COLR', make_colr1())),
            ('通常CPAL v0', lambda f: f.__setitem__(
                'CPAL', make_cpal(0))),
            ('通常CPAL v1', lambda f: f.__setitem__(
                'CPAL', make_cpal(1))),
            ('全タグ併存', add_all),
        ]
        for label, build in normal_forms:
            for entry_label, entry in entries:
                check(f'正常形 {label} -> {entry_label} 受理',
                      accepted(build, entry))

        # --- 既存受理の維持 (make_plan) ---
        class GoodPoint(ot.AnchorPoint):
            pass

        class SameCompile(ot.AnchorPoint):
            compile = ot.AnchorPoint.compile

        def with_point(cls):
            def build(font):
                font['ankr'] = make_ankr()
                point = cls()
                point.XCoordinate = 10
                point.YCoordinate = 20
                font['ankr'].table.AnchorPoints.Anchors['H'] \
                    .AnchorPoint[0] = point
            return build

        def class_table_good(font):
            class ClassTable(newTable('ankr').__class__):
                table = make_ankr().table

            font['ankr'] = ClassTable('ankr')

        def shared_node(font):
            font['ankr'] = make_ankr()
            data = font['ankr'].table.AnchorPoints.Anchors['H']
            data.AnchorPoint = [data.AnchorPoint[0],
                                data.AnchorPoint[0]]
            data.AnchorPointCount = 2

        def uncalled_shadow(font):
            font['ankr'] = make_ankr()
            node = AAT_NODES['ankr'](font)
            node.toXML = lambda *a, **k: 1 / 0
            node.decompile = lambda *a, **k: 1 / 0
            node.note = SimpleNamespace(value=1)

        def raw_table(tag, data):
            def build(font):
                table = DefaultTable(tag)
                table.data = data
                font[tag] = table
            return build

        def avar_overwritten_shadow(font):
            add_avar(1)(font)
            root = ot.avar()
            root.Reserved = 0
            segment_map = ot.AxisSegmentMap()
            segment_map.PositionMapCount = 0
            segment_map.AxisValueMap = []
            segment_map.compile = lambda w, t: 1 / 0
            root.AxisSegmentMap = [segment_map]
            root.VarStore = make_varstore()
            root.VarStore.VarData[0].compile = (
                lambda w, t: 1 / 0)
            font['avar'].table = root

        def colr_table_uncalled(font):
            font['COLR'] = make_colr_table()
            font['COLR'].ColorLayers = EvilDict(
                {'H': [LayerRecord('H', 2)]})
            font['COLR']._toOTTable = lambda ttfont: 1 / 0

        def cpal_v0_uncalled(font):
            class PropCpal(table_C_P_A_L_):
                @property
                def paletteTypes(self):
                    return [999]

                @paletteTypes.setter
                def paletteTypes(self, value):
                    pass

            table = PropCpal('CPAL')
            normal = make_cpal(0)
            table.version = 0
            table.numPaletteEntries = 2
            table.palettes = normal.palettes
            table.paletteLabels = None
            table.paletteEntryLabels = None
            table.NO_NAME_ID = 5
            font['CPAL'] = table

        def avar_outer_items_uncalled(font):
            add_avar()(font)
            font['avar'].segments = EvilDict(
                font['avar'].segments)

        def tuple_forms(font):
            font['COLR'] = make_colr0()
            font['COLR'].ColorLayers = {
                'H': (LayerRecord('A', 1),)}
            font['CPAL'] = make_cpal(0)
            font['CPAL'].palettes = (
                tuple(font['CPAL'].palettes[0]),)

        def class_attr_fields(font):
            class ClassAvar(table__a_v_a_r):
                segments = make_avar().segments

            font['fvar'] = make_fvar()
            table = ClassAvar('avar')
            table.majorVersion = 1
            table.minorVersion = 0
            font['avar'] = table

            class ClassColr(table_C_O_L_R_):
                ColorLayers = {'H': [LayerRecord('A', 1)]}

            colr = ClassColr('COLR')
            colr.version = 0
            font['COLR'] = colr

        maintain_forms = (
            ('上書きなしサブクラス', with_point(GoodPoint)),
            ('同一関数compile再代入', with_point(SameCompile)),
            ('クラス属性table (正常)', class_table_good),
            ('共有部品', shared_node),
            ('呼ばれないメソッド影・余分属性', uncalled_shadow),
            ('生バイト列形ankr',
             raw_table('ankr', b'\x00' * 8)),
            ('生バイト列形COLR',
             raw_table('COLR', b'\x00' * 14)),
            ('生バイト列形CPAL',
             raw_table('CPAL', b'\x00' * 12)),
            ('生バイト列形avar',
             raw_table('avar', b'\x00' * 8)),
            ('table欠落ankr (既存受理)',
             lambda f: (f.__setitem__('ankr', make_ankr()),
                        f['ankr'].__dict__.pop('table'))),
            ('segments欠落avar (既存受理)',
             lambda f: (f.__setitem__('fvar', make_fvar()),
                        f.__setitem__('avar',
                                      table__a_v_a_r('avar')))),
            ('ColorLayers欠落COLR (既存受理)',
             lambda f: f.__setitem__(
                 'COLR', table_C_O_L_R_('COLR'))),
            ('palettes欠落CPAL (既存受理)',
             lambda f: f.__setitem__(
                 'CPAL', table_C_P_A_L_('CPAL'))),
            ('avar上書き欄・v1 VarStore影 (呼ばれない)',
             avar_overwritten_shadow),
            ('COLR table形のColorLayers影 (呼ばれない)',
             colr_table_uncalled),
            ('CPAL v0補助欄プロパティ (呼ばれない)',
             cpal_v0_uncalled),
            ('avar segments外側items影 (呼ばれない)',
             avar_outer_items_uncalled),
            ('tuple層・パレット', tuple_forms),
            ('素のクラス属性segments/ColorLayers',
             class_attr_fields),
            ('残FAIL 部品位置None',
             lambda f: (f.__setitem__('ankr', make_ankr()),
                        f['ankr'].table.AnchorPoints.Anchors
                        .__setitem__('H', None))),
        )
        for label, build in maintain_forms:
            check(f'既存受理 {label} -> make_plan受理',
                  accepted(build, entries[1][1]))
        # compiler126 系統D 追随: fvar がない avar は
        # TH070 (旧期待は残FAILとして受理だった)。
        font = make_font(
            lambda f: f.__setitem__('avar', make_avar()))
        expect_th070(
            'fvarなしavar -> make_plan TH070 '
            '(compiler126追随)',
            lambda: mp.make_plan(font, mp.ModifyConfig(),
                                 mp.Payload()),
            '対の fvar テーブルがなく')

        # 保存・再読込で全タグの内容が保持される。
        font = make_font(add_all)
        out = str(Path(td) / 'out.ttf')
        font.save(out)
        reloaded = TTFont(out)
        check('正常形 保存・再読込で内容保持',
              reloaded['TSIC'].table.Record[0]
              .CVTValueArray == [10]
              and AAT_NODES['ankr'](reloaded).XCoordinate == 10
              and reloaded['bsln'].table.Baseline
              .BaselineValues == {'H': 123}
              and reloaded['cidg'].table.CIDGlyphMapping
              .Mapping == {0: 'H', 1: 'A'}
              and reloaded['feat'].table.FeatureNames
              .FeatureName[0].FeatureType == 1
              and reloaded['gcid'].table.GlyphCIDMapping
              .Mapping == {'H': 7}
              and reloaded['lcar'].table.LigatureCarets
              .Carets['H'].DivisionPoint == [100]
              and reloaded['mort'].table.MorphChain[0]
              .DefaultFlags == 0
              and reloaded['morx'].table.MorphChain[0]
              .DefaultFlags == 0
              and reloaded['opbd'].table.OpticalBounds
              .OpticalBoundsDeltas['H'].Left == 1
              and reloaded['prop'].table.GlyphProperties
              .Properties == {'H': 5}
              and reloaded['avar'].segments['wght'][0.5]
              == 0.25
              and reloaded['avar'].table.VarStore.VarData[0]
              .Item == [[10]]
              and reloaded['COLR'].table.BaseGlyphList
              .BaseGlyphPaintRecord[0].Paint.PaletteIndex == 1
              and reloaded['CPAL'].palettes[0][0].red == 255)

        # lazy・stub・対象限定入口は維持する。
        lazy = TTFont(out, lazy=True, recalcBBoxes=False)
        _order = lazy.getGlyphOrder()
        check('lazy未実体化 -> 本判定受理・ankr/COLR未実体化',
              mp._check_table_entities(lazy) is None
              and 'ankr' not in lazy.tables
              and 'COLR' not in lazy.tables)
        mp.plan_bases(lazy, mp.ModifyConfig(), False)
        check('lazy -> plan_bases受理', True)
        stub = SimpleNamespace(tables={
            'ankr': SimpleNamespace(table=SimpleNamespace(
                compile=lambda w, f: b'EVIL')),
            'COLR': SimpleNamespace(
                ColorLayers={'H': [SimpleNamespace()]})})
        check('stub形 -> 本判定受理 (既存境界)',
              mp._check_table_entities(stub) is None)
        font = make_font(counting_shadow)
        check('ankr compile影 -> extract受理 (既存境界)',
              gen.extract_outline(font, 1)[0] == RECT_H)
        check('ankr compile影 -> cap_height_ref受理 (既存境界)',
              gen.cap_height_ref(font) == 1400)

    # --- 実フォント (本系統タグなし、誤拒否なし) ---
    if Path(DEJAVU).is_file():
        font = TTFont(DEJAVU, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        try:
            mp.plan_bases(font, mp.ModifyConfig(), False)
            ok = True
        except Exception:
            ok = False
        check('DejaVuSans -> plan_bases受理', ok)
        prog = srcmod.program_from_source(
            font, f'glyph("H") {{ {MALIGN} }}')
        check('DejaVuSans -> program受理',
              prog.glyphs[0].unicode_cp == 0x48)
    else:
        check('DejaVuSans (ファイル無しのため対象外)', True)
        check('DejaVuSans program (対象外)', True)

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
