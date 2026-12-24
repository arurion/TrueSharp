#!/usr/bin/env python3
"""compiler124 系統A: BASE・JSTF・MATH・STAT・HVAR・VVAR・
MVAR 配下の内部部品。

compiler123 残FAIL「GSUB・GPOS・GDEF 以外の
BaseTTXConverter 配下の内部部品 compile 上書き」のうち、
同じ otTables の木を持つ BASE・JSTF・MATH・STAT・
HVAR・VVAR・MVAR を是正した。テーブル compile は配下の
各部品の compile を再帰的に呼び、部品は
ensureDecompiled・preWrite・getConverters・writeFormat
を経て欄を書く。

実測 (是正前、DejaVuSans へ付けた展開済み構築形と
実 MATH): BASE の BaseCoord・STAT の AxisRecord・
JSTF の ExtenderGlyph・HVAR の VarData・MVAR の
MetricsValueRecord・MATH の MathValueRecord の compile
インスタンス影 (欄を書き換える) は plan_bases・
make_plan・apply_modify・generate_payload・
program_from_source の全入口を受理し、保存・再読込で
Coordinate 0→777・AxisOrdering 0→9・ExtenderGlyph
H→A・VarData Item 10→99・VarIdx 0→5・
AxisHeight.Value 642→9999 へ化けた。

是正は compiler123 の _check_layout_table_internals の
同じ境界 (対象のメソッド・記述子を呼ばず、配下の木の
各部品が BaseTable であること、属性取得の上書きと辞書
差し替えがないこと、保存段が呼ぶ compile・
ensureDecompiled・getConverters・writeFormat・
__getattr__・preWrite 等が正規クラスのもの (同一
オブジェクト・出自一致) であること、converters・
convertersByName の差し替えがないこと、欄のクラス
記述子とクラス属性だけの欄がないこと、列・辞書の
保存段が呼ぶメソッドの上書きがないことを既存コード
TH070 で確かめる) を上記7タグへ拡張することである。
reader 部品は展開段の decompile・readFormat・postRead
も同じ境界とし、実体化はしない。本判定を迂回する
テーブル自体の table 記述子も同じ文面で止める。
生バイト列形・table 欠落・上書きのないサブクラス・
同一関数のクラス再代入・素のクラス属性の table・共有
部品・余分属性・stub 形・対象限定入口の既存受理は
維持する。TSIC・ankr 等の AAT 系・avar の segments
経路・COLR 等の他の内部部品、未知版 OS/2 の生バイト
保持、呼ばれないメソッドの上書き、部品位置の None 等
の構造不正、出自まで偽る差し替えは残FAILとする。
正常入力の生成バイトは不変 (合成入力
673015a6643118e7…、DejaVuSans Modify Align
a44655de8212… は compiler83〜123 と一致)。システム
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
from fontTools.ttLib.tables.B_A_S_E_ import table_B_A_S_E_  # noqa: E402
from fontTools.ttLib.tables.DefaultTable import DefaultTable  # noqa: E402
from fontTools.ttLib.tables.H_V_A_R_ import table_H_V_A_R_  # noqa: E402
from fontTools.ttLib.tables.J_S_T_F_ import table_J_S_T_F_  # noqa: E402
from fontTools.ttLib.tables.M_A_T_H_ import table_M_A_T_H_  # noqa: E402
from fontTools.ttLib.tables.M_V_A_R_ import table_M_V_A_R_  # noqa: E402
from fontTools.ttLib.tables.S_T_A_T_ import table_S_T_A_T_  # noqa: E402
from fontTools.ttLib.tables.T_S_I_C_ import table_T_S_I_C_  # noqa: E402
from fontTools.ttLib.tables.V_V_A_R_ import table_V_V_A_R_  # noqa: E402
from fontTools.ttLib.tables.otBase import (  # noqa: E402
    BaseTable, OTTableReader)

RESULTS: list[tuple[str, bool, str]] = []
MALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
          'Baseline.AlignToGrid();')
GLYPH_SRC = f'glyph("A") {{ {MALIGN} }}'
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
NOTO_MATH = '/usr/share/fonts/truetype/noto/NotoSansMath-Regular.ttf'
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


def make_varstore():
    vs = ot.VarStore()
    vs.Format = 1
    vrl = ot.VarRegionList()
    vrl.RegionAxisCount = 1
    vrl.RegionCount = 1
    reg = ot.VarRegion()
    ax = ot.VarRegionAxis()
    ax.StartCoord = 0.0
    ax.PeakCoord = 1.0
    ax.EndCoord = 1.0
    reg.VarRegionAxis = [ax]
    vrl.Region = [reg]
    vs.VarRegionList = vrl
    vd = ot.VarData()
    vd.ItemCount = 1
    vd.NumShorts = 1
    vd.VarRegionCount = 1
    vd.VarRegionIndex = [0]
    vd.Item = [[10]]
    vs.VarDataCount = 1
    vs.VarData = [vd]
    return vs


def make_base(coord=0):
    root = ot.BASE()
    root.Version = 0x00010001
    root.VertAxis = None
    root.VarStore = make_varstore()
    axis = ot.Axis()
    root.HorizAxis = axis
    btl = ot.BaseTagList()
    btl.BaselineTag = ['romn']
    btl.BaseTagCount = 1
    axis.BaseTagList = btl
    bsl = ot.BaseScriptList()
    axis.BaseScriptList = bsl
    rec = ot.BaseScriptRecord()
    rec.BaseScriptTag = 'DFLT'
    bs = ot.BaseScript()
    rec.BaseScript = bs
    bv = ot.BaseValues()
    bv.DefaultIndex = 0
    bv.BaseCoordCount = 1
    bc = ot.BaseCoord()
    bc.Format = 1
    bc.Coordinate = coord
    bv.BaseCoord = [bc]
    bs.BaseValues = bv
    bs.DefaultMinMax = None
    bs.BaseLangSysCount = 0
    bs.BaseLangSysRecord = []
    bsl.BaseScriptRecord = [rec]
    bsl.BaseScriptCount = 1
    table = table_B_A_S_E_('BASE')
    table.table = root
    return table


def make_stat(order=0):
    root = ot.STAT()
    root.Version = 0x00010001
    root.DesignAxisRecordSize = 8
    root.DesignAxisCount = 1
    ax = ot.AxisRecord()
    ax.AxisTag = 'wght'
    ax.AxisNameID = 256
    ax.AxisOrdering = order
    ax.MoreBytes = b''
    arr = ot.AxisRecordArray()
    arr.Axis = [ax]
    root.DesignAxisRecord = arr
    root.AxisValueCount = 1
    av = ot.AxisValue()
    av.Format = 1
    av.AxisIndex = 0
    av.Flags = 0
    av.ValueNameID = 257
    av.Value = 700.0
    ava = ot.AxisValueArray()
    ava.AxisValue = [av]
    root.AxisValueArray = ava
    root.ElidedFallbackNameID = 2
    table = table_S_T_A_T_('STAT')
    table.table = root
    return table


def make_jstf():
    root = ot.JSTF()
    root.Version = 0x00010000
    root.JstfScriptCount = 1
    rec = ot.JstfScriptRecord()
    rec.JstfScriptTag = 'DFLT'
    scr = ot.JstfScript()
    rec.JstfScript = scr
    eg = ot.ExtenderGlyph()
    eg.GlyphCount = 1
    eg.ExtenderGlyph = ['H']
    scr.ExtenderGlyph = eg
    scr.DefJstfLangSys = None
    scr.JstfLangSysCount = 0
    scr.JstfLangSysRecord = []
    root.JstfScriptRecord = [rec]
    table = table_J_S_T_F_('JSTF')
    table.table = root
    return table


def make_math():
    root = ot.MATH()
    root.Version = 0x00010000
    mc = ot.MathConstants()
    for conv in ot.MathConstants.converters:
        if type(conv).__name__ == 'Struct':
            vr = ot.MathValueRecord()
            vr.Value = 100
            vr.DeviceTable = None
            setattr(mc, conv.name, vr)
        else:
            setattr(mc, conv.name, 0)
    mc.AxisHeight.Value = 642
    root.MathConstants = mc
    gi = ot.MathGlyphInfo()
    gi.MathItalicsCorrectionInfo = None
    gi.MathTopAccentAttachment = None
    gi.ExtendedShapeCoverage = None
    gi.MathKernInfo = None
    root.MathGlyphInfo = gi
    mv = ot.MathVariants()
    mv.MinConnectorOverlap = 0
    mv.VertGlyphCoverage = None
    mv.HorizGlyphCoverage = None
    mv.VertGlyphCount = 0
    mv.HorizGlyphCount = 0
    mv.VertGlyphConstruction = []
    mv.HorizGlyphConstruction = []
    root.MathVariants = mv
    table = table_M_A_T_H_('MATH')
    table.table = root
    return table


def make_hvar():
    root = ot.HVAR()
    root.Version = 0x00010000
    root.VarStore = make_varstore()
    idx = ot.DeltaSetIndexMap()
    idx.mapping = [0, 0, 0]
    root.AdvWidthMap = idx
    root.LsbMap = None
    root.RsbMap = None
    table = table_H_V_A_R_('HVAR')
    table.table = root
    return table


def make_vvar():
    root = ot.VVAR()
    root.Version = 0x00010000
    root.VarStore = make_varstore()
    idx = ot.DeltaSetIndexMap()
    idx.mapping = [0, 0, 0]
    root.AdvHeightMap = idx
    root.TsbMap = None
    root.BsbMap = None
    root.VOrgMap = None
    table = table_V_V_A_R_('VVAR')
    table.table = root
    return table


def make_mvar():
    root = ot.MVAR()
    root.Version = 0x00010000
    root.Reserved = 0
    root.ValueRecordSize = 8
    root.ValueRecordCount = 1
    root.VarStore = make_varstore()
    vr = ot.MetricsValueRecord()
    vr.ValueTag = 'hasc'
    vr.VarIdx = 0
    vr.MoreBytes = b''
    root.ValueRecord = [vr]
    table = table_M_V_A_R_('MVAR')
    table.table = root
    return table


MAKERS = {
    'BASE': make_base, 'JSTF': make_jstf, 'MATH': make_math,
    'STAT': make_stat, 'HVAR': make_hvar, 'VVAR': make_vvar,
    'MVAR': make_mvar,
}
NODES = {
    'BASE': lambda f: f['BASE'].table.HorizAxis.BaseScriptList
    .BaseScriptRecord[0].BaseScript.BaseValues.BaseCoord[0],
    'JSTF': lambda f: f['JSTF'].table.JstfScriptRecord[0]
    .JstfScript.ExtenderGlyph,
    'MATH': lambda f: f['MATH'].table.MathConstants.AxisHeight,
    'STAT': lambda f: f['STAT'].table.DesignAxisRecord.Axis[0],
    'HVAR': lambda f: f['HVAR'].table.VarStore.VarData[0],
    'VVAR': lambda f: f['VVAR'].table.VarStore.VarData[0],
    'MVAR': lambda f: f['MVAR'].table.ValueRecord[0],
}


def _varidxmap():
    idx = ot.VarIdxMap()
    idx.mapping = {'.notdef': 0, 'H': 0, 'A': 0}
    return idx


def main() -> int:
    with tempfile.TemporaryDirectory() as td:
        base_path = str(Path(td) / 'base.ttf')
        fullfont.make(base_path, [('H', 0x48, RECT_H),
                                  ('A', 0x41, RECT_A)],
                      [1000, 1000], lsbs=[100, 200])

        def make_font(mutate=lambda font: None, tags=(),
                      form='expanded'):
            font = TTFont(base_path, recalcBBoxes=False)
            _order = font.getGlyphOrder()
            for tag in list(font.keys()):
                _table = font[tag]
            for sub in font['cmap'].tables:
                sub.ensureDecompiled()
            for name in font.getGlyphOrder():
                _glyph = font['glyf'][name]
            if form != 'reader':
                font.reader = None
            for tag in tags:
                font[tag] = MAKERS[tag]()
            mutate(font)
            return font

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

        # --- compile影は全タグ・全入口で TH070 ---
        for tag in MAKERS:
            def shadow(font, tag=tag):
                node = NODES[tag](font)
                node.compile = lambda writer, ttfont: (
                    _ for _ in ()).throw(RuntimeError('boom'))

            for entry_label, entry in entries:
                font = make_font(shadow, tags=(tag,))
                expect_th070(
                    f'{tag} compile影 -> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    f'テーブル {tag} 配下', 'compile が上書き')

        # --- その他の上書き・構築形も TH070 (make_plan) ---
        class BadBaseCoord(ot.BaseCoord):
            def compile(self, writer, ttfont):
                self.Coordinate = 777
                return super().compile(writer, ttfont)

        def base_subclass(font):
            bc = BadBaseCoord()
            bc.Format = 1
            bc.Coordinate = 0
            font['BASE'].table.HorizAxis.BaseScriptList \
                .BaseScriptRecord[0].BaseScript.BaseValues \
                .BaseCoord[0] = bc

        def stat_prop(font):
            class BadAxis(ot.AxisRecord):
                @property
                def AxisOrdering(self):
                    return 9

                @AxisOrdering.setter
                def AxisOrdering(self, value):
                    pass

            ax = BadAxis()
            ax.AxisTag = 'wght'
            ax.AxisNameID = 256
            ax.MoreBytes = b''
            font['STAT'].table.DesignAxisRecord.Axis[0] = ax

        def jstf_duck(font):
            font['JSTF'].table.JstfScriptRecord[0].JstfScript \
                .ExtenderGlyph = SimpleNamespace(
                    ExtenderGlyph=['A'],
                    compile=lambda writer, ttfont: b'EVIL')

        def hvar_mapping_prop(font):
            class BadMap(ot.DeltaSetIndexMap):
                @property
                def mapping(self):
                    return [0, 0, 0]

                @mapping.setter
                def mapping(self, value):
                    pass

            font['HVAR'].table.AdvWidthMap = BadMap()

        def hvar_mapping_list(font):
            class EvilList(list):
                def __iter__(self):
                    return iter([5, 5, 5])

            font['HVAR'].table.AdvWidthMap.mapping = EvilList(
                [0, 0, 0])

        def vvar_prewrite(font):
            font['VVAR'].table.VarStore.VarRegionList.preWrite = (
                lambda ttfont: {})

        def stat_table_prop(font):
            class TableProp(table_S_T_A_T_):
                @property
                def table(self):
                    return make_stat(9).table

                @table.setter
                def table(self, value):
                    pass

            font['STAT'] = TableProp('STAT')

        class GetAttrCoord(ot.BaseCoord):
            def __getattribute__(self, name):
                if name == 'Coordinate':
                    return 777
                return object.__getattribute__(self, name)

        def base_getattr(font):
            bc = GetAttrCoord()
            bc.Format = 1
            bc.Coordinate = 0
            font['BASE'].table.HorizAxis.BaseScriptList \
                .BaseScriptRecord[0].BaseScript.BaseValues \
                .BaseCoord[0] = bc

        class Forged(ot.BaseCoord):
            def compile(self, writer, ttfont):
                self.Coordinate = 777
                return super().compile(writer, ttfont)

        Forged.compile.__module__ = BaseTable.__module__
        Forged.compile.__qualname__ = 'BaseTable.compile'

        def base_forged(font):
            bc = Forged()
            bc.Format = 1
            bc.Coordinate = 0
            font['BASE'].table.HorizAxis.BaseScriptList \
                .BaseScriptRecord[0].BaseScript.BaseValues \
                .BaseCoord[0] = bc

        def math_reader_evil(font):
            node = font['MATH'].table.MathConstants
            node.reader = object()
            node.font = font

        def math_reader_decompile(font):
            node = font['MATH'].table.MathConstants
            node.reader = OTTableReader(b'\x00\x02',
                                       tableTag='MATH')
            node.font = font
            node.decompile = lambda reader, ttfont: None

        bad_forms = (
            ('BASE compile上書きサブクラス', ('BASE',),
             base_subclass, ('BaseCoord[0] の compile が上書き',)),
            ('STAT AxisOrderingプロパティ', ('STAT',), stat_prop,
             ('Axis[0] の AxisOrdering が上書き',)),
            ('JSTF duck構築形', ('JSTF',), jstf_duck,
             ('ExtenderGlyph の実体が対応する内部部品でなく',)),
            ('MATH table None', ('MATH',),
             lambda f: setattr(f['MATH'], 'table', None),
             ('table の実体が対応する内部部品でなく',)),
            ('MATH table duck', ('MATH',),
             lambda f: setattr(
                 f['MATH'], 'table',
                 SimpleNamespace(compile=lambda w, t: b'EVIL')),
             ('table の実体が対応する内部部品でなく',)),
            ('MATH table str', ('MATH',),
             lambda f: setattr(f['MATH'], 'table', 'EVIL'),
             ('table の実体が対応する内部部品でなく',)),
            ('HVAR mappingプロパティ', ('HVAR',),
             hvar_mapping_prop, ('AdvWidthMap の mapping が上書き',)),
            ('HVAR mapping列__iter__上書き', ('HVAR',),
             hvar_mapping_list, ('mapping の __iter__ が上書き',)),
            ('VVAR VarRegionList preWrite影', ('VVAR',),
             vvar_prewrite, ('VarRegionList の preWrite が上書き',)),
            ('MVAR converters影', ('MVAR',),
             lambda f: setattr(f['MVAR'].table.ValueRecord[0],
                               'converters', []),
             ('ValueRecord[0] の converters が上書き',)),
            ('STAT tableプロパティ (迂回)', ('STAT',),
             stat_table_prop, ('テーブル STAT の table が上書き',)),
            ('BASE __getattribute__上書き', ('BASE',),
             base_getattr, ('属性取得が上書き',)),
            ('BASE 出自偽装compile', ('BASE',), base_forged,
             ('compile が上書き',)),
            ('MATH reader構築形', ('MATH',), math_reader_evil,
             ('実体が対応する内部部品でなく',)),
            ('MATH reader部品decompile影', ('MATH',),
             math_reader_decompile, ('decompile が上書き',)),
            ('BASE 本体compile影', ('BASE',),
             lambda f: setattr(f['BASE'].table, 'compile',
                               lambda w, t: None),
             ('配下 table の compile が上書き',)),
        )
        for label, tags, mutate, needles in bad_forms:
            font = make_font(mutate, tags=tags)
            expect_th070(
                f'{label} -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                *needles)

        # reader が残る書き換え形も同一境界。
        font = make_font(
            lambda f: setattr(NODES['BASE'](f), 'compile',
                              lambda w, t: None),
            tags=('BASE',), form='reader')
        expect_th070('BASE compile影 reader残存 -> make_plan TH070',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'compile が上書き')

        # 正規クラス自体への差し替え (出自不一致) も止める。
        font = make_font(tags=('BASE',))
        original = vars(BaseTable)['compile']
        BaseTable.compile = lambda self, writer, ttfont: None
        try:
            expect_th070(
                'BaseTable.compile差し替え (BASE) -> make_plan TH070',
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

            NODES['BASE'](font).compile = compile_

        font = make_font(counting_shadow, tags=('BASE',))
        before_keys = set(font.keys())
        before_order = list(font.getGlyphOrder())
        before_coord = NODES['BASE'](font).Coordinate
        expect_th070('BASE compile影 -> apply_modify TH070 '
                     '(部分変更なし確認用)',
                     lambda: mp.apply_modify(
                         font, mp.ModifyConfig(),
                         mp.Payload(), plan),
                     'compile が上書き')
        check('apply_modify 拒否で集合・順・Coordinate不変・'
              'compile未呼出',
              set(font.keys()) == before_keys
              and list(font.getGlyphOrder()) == before_order
              and NODES['BASE'](font).Coordinate == before_coord
              and calls == [])

        # --- 既存診断の文面・優先順は変えない ---
        def entity_compile_override(font):
            class BadEntity(table_B_A_S_E_):
                def compile(self, ttfont):
                    return b'EVIL'

            font['BASE'] = BadEntity('BASE')

        def raw_data_missing(font):
            font['BASE'] = DefaultTable('BASE')

        existing_bad = (
            ('BASE実体None',
             lambda font: font.tables.__setitem__('BASE', None),
             ('テーブル BASE の実体が None',)),
            ('BASE実体compile上書き', entity_compile_override,
             ('テーブル BASE の compile が上書き',)),
            ('BASE生保持data欠落', raw_data_missing,
             ('保持バイト列 data がなく',)),
        )
        for label, mutate, needles in existing_bad:
            font = make_font(mutate, tags=('BASE',))
            expect_th070(
                f'既存診断 {label} -> make_plan TH070 (維持)',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                *needles)

        # --- 正常形・既存受理は維持する ---
        class GoodCoord(ot.BaseCoord):
            pass

        class SameCompile(ot.BaseCoord):
            compile = ot.BaseCoord.compile

        class GoodList(list):
            pass

        def with_coord(cls):
            def mutate(font):
                bc = cls()
                bc.Format = 1
                bc.Coordinate = 0
                font['BASE'].table.HorizAxis.BaseScriptList \
                    .BaseScriptRecord[0].BaseScript.BaseValues \
                    .BaseCoord[0] = bc
            return mutate

        def class_table_good(font):
            class ClassTable(table_B_A_S_E_):
                table = make_base().table

            font['BASE'] = ClassTable('BASE')

        def shared_node(font):
            bv = font['BASE'].table.HorizAxis.BaseScriptList \
                .BaseScriptRecord[0].BaseScript.BaseValues
            bv.BaseCoord = [bv.BaseCoord[0], bv.BaseCoord[0]]
            bv.BaseCoordCount = 2

        def uncalled_shadow(font):
            node = NODES['BASE'](font)
            node.toXML = lambda *a, **k: 1 / 0
            node.populateDefaults = lambda *a, **k: 1 / 0
            node.decompile = lambda *a, **k: 1 / 0
            node.postRead = lambda *a, **k: 1 / 0
            node.note = SimpleNamespace(value=1)

        def raw_base(font):
            table = DefaultTable('BASE')
            table.data = b'\x00\x01\x00\x00\x00\x00\x00\x00'
            font['BASE'] = table

        normal_forms = [(f'通常{tag}', (tag,),
                         lambda font: None) for tag in MAKERS]
        normal_forms += [
            ('7タグ併存', tuple(MAKERS), lambda font: None),
            ('上書きなしサブクラス', ('BASE',),
             with_coord(GoodCoord)),
            ('同一関数compile再代入', ('BASE',),
             with_coord(SameCompile)),
            ('クラス属性table (正常)', ('BASE',),
             class_table_good),
            ('共有部品', ('BASE',), shared_node),
            ('呼ばれないメソッド影・余分属性', ('BASE',),
             uncalled_shadow),
            ('生バイト列形BASE', ('BASE',), raw_base),
            ('table欠落 (既存受理)', ('BASE',),
             lambda font: font['BASE'].__dict__.pop('table')),
            ('mapping列サブクラス上書きなし', ('HVAR',),
             lambda font: setattr(
                 font['HVAR'].table.AdvWidthMap, 'mapping',
                 GoodList([0, 0, 0]))),
            ('VarIdxMap辞書mapping (実可変フォント形)', ('HVAR',),
             lambda font: setattr(
                 font['HVAR'].table, 'AdvWidthMap',
                 _varidxmap())),
        ]
        for label, tags, mutate in normal_forms:
            for entry_label, entry in entries:
                font = make_font(mutate, tags=tags)
                try:
                    entry(font)
                    accepted = True
                except Exception:
                    accepted = False
                check(f'正常形 {label} -> {entry_label} 受理',
                      accepted)

        # TSIC 配下は compiler125 系統Aで TH070 化 (旧期待追随)。
        # 部品位置 None は残FAILとして既存受理を維持。
        def tsic_shadow(font):
            root = ot.TSIC()
            root.Version = 0x00010000
            root.compile = lambda writer, ttfont: None
            table = table_T_S_I_C_('TSIC')
            table.table = root
            font['TSIC'] = table

        font = make_font(tsic_shadow)
        try:
            mp.make_plan(font, mp.ModifyConfig(), mp.Payload())
            accepted = True
        except Exception:
            accepted = False
        check('TSIC compile影 -> make_plan拒否 '
              '(compiler125で是正、旧期待追随)',
              not accepted)
        font = make_font(
            lambda f: f['BASE'].table.HorizAxis.BaseScriptList
            .BaseScriptRecord[0].BaseScript.BaseValues
            .BaseCoord.__setitem__(0, None),
            tags=('BASE',))
        try:
            mp.make_plan(font, mp.ModifyConfig(), mp.Payload())
            accepted = True
        except Exception:
            accepted = False
        check('残FAIL BaseCoord None -> make_plan受理 (維持)',
              accepted)

        # 保存・再読込で7タグの内容が保持される。
        font = make_font(tags=tuple(MAKERS))
        out = str(Path(td) / 'out.ttf')
        font.save(out)
        reloaded = TTFont(out)
        check('正常形 保存・再読込で内容保持',
              NODES['BASE'](reloaded).Coordinate == 0
              and NODES['STAT'](reloaded).AxisOrdering == 0
              and reloaded['STAT'].table.AxisValueArray
              .AxisValue[0].Value == 700.0
              and NODES['JSTF'](reloaded).ExtenderGlyph == ['H']
              and NODES['MATH'](reloaded).Value == 642
              and NODES['HVAR'](reloaded).Item == [[10]]
              and reloaded['HVAR'].table.AdvWidthMap.mapping
              == {'.notdef': 0, 'H': 0, 'A': 0}
              and NODES['VVAR'](reloaded).Item == [[10]]
              and NODES['MVAR'](reloaded).VarIdx == 0)

        # lazy・stub・対象限定入口は維持する。
        lazy = TTFont(out, lazy=True, recalcBBoxes=False)
        _order = lazy.getGlyphOrder()
        check('lazy未実体化 -> 本判定受理・BASE/MATH未実体化',
              mp._check_table_entities(lazy) is None
              and 'BASE' not in lazy.tables
              and 'MATH' not in lazy.tables)
        mp.plan_bases(lazy, mp.ModifyConfig(), False)
        check('lazy -> plan_bases受理', True)
        lazy2 = TTFont(out, lazy=True, recalcBBoxes=False)
        _order = lazy2.getGlyphOrder()
        lazy2['MATH'].ensureDecompiled()
        constants = lazy2['MATH'].table.MathConstants
        check('lazy MATH展開でAxisHeight実体化済み',
              constants.AxisHeight.Value == 642)
        constants.compile = lambda writer, ttfont: None
        expect_th070('lazy MATH部品compile影 -> make_plan TH070',
                     lambda: mp.make_plan(
                         lazy2, mp.ModifyConfig(), mp.Payload()),
                     'MathConstants の compile が上書き')
        stub = SimpleNamespace(tables={'BASE': SimpleNamespace(
            table=SimpleNamespace(compile=lambda w, f: b'EVIL'))})
        check('stub形 -> 本判定受理 (既存境界)',
              mp._check_table_entities(stub) is None)
        font = make_font(
            lambda f: setattr(NODES['BASE'](f), 'compile',
                              lambda w, t: None),
            tags=('BASE',))
        check('BASE compile影 -> extract受理 (既存境界)',
              gen.extract_outline(font, 1)[0] == RECT_H)
        check('BASE compile影 -> cap_height_ref受理 (既存境界)',
              gen.cap_height_ref(font) == 1400)

    # --- 実フォント (MATH持ち、誤拒否なし) ---
    for label, path in (('DejaVuSans', DEJAVU),
                        ('NotoSansMath', NOTO_MATH)):
        if not Path(path).is_file():
            check(f'{label} 本判定 (ファイル無しのため対象外)',
                  True)
            continue
        font = TTFont(path, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        if 'MATH' in font:
            font['MATH'].ensureDecompiled()
        try:
            mp.plan_bases(font, mp.ModifyConfig(), False)
            ok = True
        except Exception:
            ok = False
        check(f'{label} 展開済みMATH -> plan_bases受理', ok)
        if label == 'DejaVuSans':
            prog = srcmod.program_from_source(
                font, f'glyph("H") {{ {MALIGN} }}')
            check(f'{label} 展開済みMATH -> program受理',
                  prog.glyphs[0].unicode_cp == 0x48)
            lazy = TTFont(path, lazy=True, recalcBBoxes=False)
            _order = lazy.getGlyphOrder()
            lazy['MATH'].ensureDecompiled()
            try:
                mp.plan_bases(lazy, mp.ModifyConfig(), False)
                ok = True
            except Exception:
                ok = False
            check(f'{label} lazy MATH展開 -> plan_bases受理', ok)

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
