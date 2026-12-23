#!/usr/bin/env python3
"""compiler100 系統A: hhea/vhea テーブルの構造不正の是正。

残FAIL「hhea 他欄の実体化形不正」を対称な vhea を含めて
是正した。実測 (是正前) 実体化済み形の tableVersion の
0・2.0 版・int 1・float 1.0・bool (1.0 へ黙って化ける)・
文字列・欠落、ascent/descent/lineGap・集計4欄・caret
3欄・予約4欄の int16/uint16 範囲外・bool (1 へ化ける)・
float・文字列・欠落、metricDataFormat の非ゼロ・型不正・
欠落、numberOfHMetrics の bool (hmtx 生形式では宣言1と
して解釈が変わる)・float・文字列・欠落・uint16 範囲外、
テーブル None・DefaultTable の data 欠落/型不正/36Bで
ない保持形は plan_bases・make_plan・apply_modify・
generate_payload・program_from_source の全入口を受理し、
保存時に未捕捉例外か黙った正規化・実態修復への
紛れ込み・壊れた長さの出力となった。生形式でも長さ36B
でない形は compiler63 が open_input・apply_modify のみで
止めており他入口では素通りし、tableVersion・
metricDataFormat の固定値でない形は全入口でバイト保持の
まま出力されていた (hhea 版数は 1.0 のみ、vhea は
1.0/1.1、metricDataFormat は現行形式の 0 のみ)。

是正は _check_hhea_table を新設し、全入口で OS/2 判定の
後に既存コード TH070 (新規診断なし) で部分変更前に
止めることである。未実体化の lazy 入力は hhea/vhea を
実体化せず生バイト列だけを見る。hhea/vhea 自体の欠落
(必須・対検査は既存入口の担当)、予約欄の非ゼロ値、
caret 傾き・ascent/descent/lineGap の符号等の設計値、
集計欄の実態を包含しない宣言 (compiler57 の実態修復)、
numberOfHMetrics/numberOfVMetrics の uint16 範囲内の
宣言不正 (compiler62 の修復)、vhea 版数 1.1、
extract_outline / cap_height_ref の対象限定受理は維持
する。正常入力の生成バイトは不変 (合成入力
673015a6643118e7…、DejaVuSans Modify Align
a44655de8212… は compiler83〜99 と一致)。システム
フォントの誤拒否0確認は報告参照。失敗は FAIL 明示・
非0終了。GA・凍結・完了宣言ではない。
"""
from __future__ import annotations

import hashlib
import struct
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
from fontTools.ttLib.tables.DefaultTable import DefaultTable  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
MALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
          'Baseline.AlignToGrid();')
GLYPH_SRC = f'glyph("A") {{ {MALIGN} }}'
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
DEJAVU_MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
NOTO_MONO = '/usr/share/fonts/truetype/noto/NotoMono-Regular.ttf'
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


def add_vhea(font, mutate=lambda v: None):
    vhea = newTable('vhea')
    vhea.tableVersion = 0x00011000
    vhea.ascent, vhea.descent, vhea.lineGap = 1400, 0, 0
    vhea.advanceHeightMax = 1400
    vhea.minTopSideBearing = 0
    vhea.minBottomSideBearing = 0
    vhea.yMaxExtent = 1400
    vhea.caretSlopeRise, vhea.caretSlopeRun = 0, 1
    vhea.caretOffset = 0
    vhea.reserved1 = vhea.reserved2 = 0
    vhea.reserved3 = vhea.reserved4 = 0
    vhea.metricDataFormat = 0
    vhea.numberOfVMetrics = 3
    mutate(vhea)
    font['vhea'] = vhea
    vmtx = newTable('vmtx')
    vmtx.metrics = {n: (1400, 0) for n in font.getGlyphOrder()}
    font['vmtx'] = vmtx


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


def good_raw(td, tag='hhea'):
    base = str(Path(td) / 'base.ttf')
    build_base(base)
    return mp.table_bytes(base, tag)   # hhea 36B・版数1.0


def build_raw_font(td, raw, tag='hhea'):
    base = str(Path(td) / 'base.ttf')
    build_base(base)
    font = TTFont(base, recalcBBoxes=False)
    _order = font.getGlyphOrder()
    if tag == 'vhea':
        add_vhea(font)
    table = DefaultTable(tag)
    table.data = raw
    font[tag] = table
    path = str(Path(td) / f'{tag}.ttf')
    font.save(path)
    return path


def set_field(field, value):
    def mutate(font):
        setattr(font['hhea'], field, value)
    return mutate


def del_field(field):
    def mutate(font):
        delattr(font['hhea'], field)
    return mutate


def vhea_form(mutate_vhea):
    def mutate(font):
        add_vhea(font, mutate_vhea)
    return mutate


def main() -> int:
    with tempfile.TemporaryDirectory() as td:
        plan = mp.make_plan(make_font(td, lambda f: None),
                            mp.ModifyConfig(), mp.Payload())
        good = good_raw(td)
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

    # --- 実体化済み hhea の構造不正は直接全入口で TH070 ---
    def default_no_data(font):
        font['hhea'] = DefaultTable('hhea')

    def default_data(value):
        def mutate(font):
            table = DefaultTable('hhea')
            table.data = value
            font['hhea'] = table
        return mutate

    bad_forms = (
        ('tableVersion 0', set_field('tableVersion', 0),
         ('hhea', 'tableVersion=0')),
        ('tableVersion 2.0版', set_field('tableVersion', 0x00020000),
         ('hhea', 'tableVersion=131072')),
        ('tableVersion int 1', set_field('tableVersion', 1),
         ('hhea', 'tableVersion=1')),
        ('tableVersion float 1.0', set_field('tableVersion', 1.0),
         ('hhea', 'tableVersion=1.0')),
        ('tableVersion bool', set_field('tableVersion', True),
         ('hhea', 'tableVersion=True')),
        ('tableVersion 文字列', set_field('tableVersion', '1.0'),
         ('hhea', 'tableVersion')),
        ('tableVersion 欠落', del_field('tableVersion'),
         ('hhea', 'tableVersion がない')),
        ('ascent 40000', set_field('ascent', 40000),
         ('hhea', 'ascent=40000')),
        ('ascent -40000', set_field('ascent', -40000),
         ('hhea', 'ascent=-40000')),
        ('ascent bool', set_field('ascent', True),
         ('hhea', 'ascent=True')),
        ('ascent float', set_field('ascent', 800.0),
         ('hhea', 'ascent=800.0')),
        ('ascent 文字列', set_field('ascent', '800'),
         ('hhea', 'ascent')),
        ('ascent 欠落', del_field('ascent'),
         ('hhea', 'ascent がない')),
        ('descent 40000', set_field('descent', 40000),
         ('hhea', 'descent=40000')),
        ('lineGap 40000', set_field('lineGap', 40000),
         ('hhea', 'lineGap=40000')),
        ('advanceWidthMax 70000',
         set_field('advanceWidthMax', 70000),
         ('hhea', 'advanceWidthMax=70000')),
        ('advanceWidthMax -1', set_field('advanceWidthMax', -1),
         ('hhea', 'advanceWidthMax=-1')),
        ('advanceWidthMax bool',
         set_field('advanceWidthMax', True),
         ('hhea', 'advanceWidthMax=True')),
        ('advanceWidthMax float',
         set_field('advanceWidthMax', 1000.0),
         ('hhea', 'advanceWidthMax=1000.0')),
        ('minLeftSideBearing 40000',
         set_field('minLeftSideBearing', 40000),
         ('hhea', 'minLeftSideBearing=40000')),
        ('minLeftSideBearing bool',
         set_field('minLeftSideBearing', True),
         ('hhea', 'minLeftSideBearing=True')),
        ('minRightSideBearing 40000',
         set_field('minRightSideBearing', 40000),
         ('hhea', 'minRightSideBearing=40000')),
        ('xMaxExtent 40000', set_field('xMaxExtent', 40000),
         ('hhea', 'xMaxExtent=40000')),
        ('caretSlopeRise 40000',
         set_field('caretSlopeRise', 40000),
         ('hhea', 'caretSlopeRise=40000')),
        ('caretSlopeRun 40000', set_field('caretSlopeRun', 40000),
         ('hhea', 'caretSlopeRun=40000')),
        ('caretOffset 40000', set_field('caretOffset', 40000),
         ('hhea', 'caretOffset=40000')),
        ('reserved0 40000', set_field('reserved0', 40000),
         ('hhea', 'reserved0=40000')),
        ('reserved1 bool', set_field('reserved1', True),
         ('hhea', 'reserved1=True')),
        ('reserved2 float', set_field('reserved2', 1.0),
         ('hhea', 'reserved2=1.0')),
        ('reserved3 欠落', del_field('reserved3'),
         ('hhea', 'reserved3 がない')),
        ('metricDataFormat 1', set_field('metricDataFormat', 1),
         ('hhea', 'metricDataFormat=1')),
        ('metricDataFormat -1', set_field('metricDataFormat', -1),
         ('hhea', 'metricDataFormat=-1')),
        ('metricDataFormat 40000',
         set_field('metricDataFormat', 40000),
         ('hhea', 'metricDataFormat=40000')),
        ('metricDataFormat bool',
         set_field('metricDataFormat', True),
         ('hhea', 'metricDataFormat=True')),
        ('metricDataFormat float',
         set_field('metricDataFormat', 0.0),
         ('hhea', 'metricDataFormat=0.0')),
        ('metricDataFormat 欠落', del_field('metricDataFormat'),
         ('hhea', 'metricDataFormat がない')),
        ('numberOfHMetrics 70000',
         set_field('numberOfHMetrics', 70000),
         ('hhea', 'numberOfHMetrics=70000')),
        ('numberOfHMetrics -1', set_field('numberOfHMetrics', -1),
         ('hhea', 'numberOfHMetrics=-1')),
        ('numberOfHMetrics bool',
         set_field('numberOfHMetrics', True),
         ('hhea', 'numberOfHMetrics=True')),
        ('numberOfHMetrics float',
         set_field('numberOfHMetrics', 2.0),
         ('hhea', 'numberOfHMetrics=2.0')),
        ('numberOfHMetrics 文字列',
         set_field('numberOfHMetrics', '2'),
         ('hhea', 'numberOfHMetrics')),
        ('numberOfHMetrics 欠落', del_field('numberOfHMetrics'),
         ('hhea', 'numberOfHMetrics がない')),
        ('テーブル None',
         lambda f: f.__setitem__('hhea', None),
         ('hhea', 'None')),
        ('DefaultTable data 無し', default_no_data,
         ('hhea', 'data')),
        ('DefaultTable data 文字列', default_data('x' * 36),
         ('hhea', 'data')),
        ('DefaultTable 35B', default_data(good[:35]),
         ('hhea', 'テーブル長 35B')),
        ('DefaultTable 37B', default_data(good + b'X'),
         ('hhea', 'テーブル長 37B')),
        ('DefaultTable 版数2.0',
         default_data(struct.pack('>L', 0x00020000) + good[4:]),
         ('hhea', 'tableVersion=0x00020000')),
        ('DefaultTable metricDataFormat 1',
         default_data(good[:32] + struct.pack('>h', 1) + good[34:]),
         ('hhea', 'metricDataFormat=1')),
    )
    for label, mutate, needles in bad_forms:
        for entry_label, entry in direct_entries:
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                expect_th070(
                    f'hhea 不正 {label} 構築形 '
                    f'-> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    *needles)
    # apply_modify は部分変更前に止まり集合・順・欄を変えない。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, set_field('ascent', 40000))
        before_keys = set(font.keys())
        before_order = list(font.getGlyphOrder())
        expect_th070('hhea ascent 40000 -> apply_modify '
                     'TH070 (部分変更なし確認用)',
                     lambda: mp.apply_modify(
                         font, mp.ModifyConfig(), mp.Payload(), plan),
                     'hhea', 'ascent=40000')
        check('apply_modify 拒否でテーブル集合・グリフ順・'
              'hhea 欄不変',
              set(font.keys()) == before_keys
              and list(font.getGlyphOrder()) == before_order
              and font['hhea'].ascent == 40000)
    # reader が残る書き換え形も同一境界。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, set_field('ascent', 40000),
                         constructed=False)
        expect_th070('hhea ascent 40000 reader残存 '
                     '-> make_plan TH070',
                     lambda: mp.make_plan(font, mp.ModifyConfig(),
                                          mp.Payload()),
                     'hhea', 'ascent=40000')

    # --- 実体化済み vhea の構造不正も直接全入口で TH070 ---
    def vset(field, value):
        return vhea_form(lambda v: setattr(v, field, value))

    def vdel(field):
        return vhea_form(lambda v: delattr(v, field))

    def vhea_none(font):
        add_vhea(font)
        font['vhea'] = None

    def vhea_default_35(font):
        add_vhea(font)
        table = DefaultTable('vhea')
        table.data = bytes(35)
        font['vhea'] = table

    vhea_bad = (
        ('tableVersion 0', vset('tableVersion', 0),
         ('vhea', 'tableVersion=0')),
        ('tableVersion 2.0版', vset('tableVersion', 0x00020000),
         ('vhea', 'tableVersion=131072')),
        ('ascent 40000', vset('ascent', 40000),
         ('vhea', 'ascent=40000')),
        ('advanceHeightMax 70000', vset('advanceHeightMax', 70000),
         ('vhea', 'advanceHeightMax=70000')),
        ('minTopSideBearing 40000',
         vset('minTopSideBearing', 40000),
         ('vhea', 'minTopSideBearing=40000')),
        ('minBottomSideBearing bool',
         vset('minBottomSideBearing', True),
         ('vhea', 'minBottomSideBearing=True')),
        ('yMaxExtent 40000', vset('yMaxExtent', 40000),
         ('vhea', 'yMaxExtent=40000')),
        ('caretOffset 文字列', vset('caretOffset', 'x'),
         ('vhea', 'caretOffset')),
        ('reserved4 bool', vset('reserved4', True),
         ('vhea', 'reserved4=True')),
        ('metricDataFormat 1', vset('metricDataFormat', 1),
         ('vhea', 'metricDataFormat=1')),
        ('numberOfVMetrics 文字列', vset('numberOfVMetrics', '3'),
         ('vhea', 'numberOfVMetrics')),
        ('ascent 欠落', vdel('ascent'),
         ('vhea', 'ascent がない')),
        ('テーブル None', vhea_none, ('vhea', 'None')),
        ('DefaultTable 35B', vhea_default_35,
         ('vhea', 'テーブル長 35B')),
    )
    for label, mutate, needles in vhea_bad:
        for entry_label, entry in direct_entries:
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                expect_th070(
                    f'vhea 不正 {label} 構築形 '
                    f'-> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    *needles)
    # ソース・生成経路も同一境界 (hhea・vhea)。
    for entry_label, entry in (
            ('generate_payload',
             lambda font: gen.generate_payload(
                 font, mp.ModifyConfig(), gen.Program())),
            ('program_from_source',
             lambda font: srcmod.program_from_source(
                 font, GLYPH_SRC))):
        for label, mutate, needles in (bad_forms[0], bad_forms[7],
                                       bad_forms[30],
                                       vhea_bad[2]):
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                expect_th070(
                    f'不正 {label} 構築形 '
                    f'-> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    *needles)

    # --- 生 hhea/vhea の構造不正はファイル入口で TH070 ---
    raw_bad = (
        ('hhea 35B', 'hhea', good[:35], ('テーブル長 35B',)),
        ('hhea 37B', 'hhea', good + b'X', ('テーブル長 37B',)),
        ('hhea 0B', 'hhea', b'', ('テーブル長 0B',)),
        ('hhea 版数0', 'hhea',
         struct.pack('>L', 0) + good[4:],
         ('tableVersion=0x00000000',)),
        ('hhea 版数2.0', 'hhea',
         struct.pack('>L', 0x00020000) + good[4:],
         ('tableVersion=0x00020000',)),
        ('hhea metricDataFormat 1', 'hhea',
         good[:32] + struct.pack('>h', 1) + good[34:],
         ('metricDataFormat=1',)),
        ('hhea metricDataFormat -1', 'hhea',
         good[:32] + struct.pack('>h', -1) + good[34:],
         ('metricDataFormat=-1',)),
        ('vhea 35B', 'vhea', bytes(35), ('テーブル長 35B',)),
        ('vhea 版数0', 'vhea',
         struct.pack('>L', 0) + bytes(32),
         ('tableVersion=0x00000000',)),
        ('vhea metricDataFormat 1', 'vhea',
         struct.pack('>L', 0x00011000) + bytes(28)
         + struct.pack('>hH', 1, 3),
         ('metricDataFormat=1',)),
    )
    for label, tag, raw, needles in raw_bad:
        with tempfile.TemporaryDirectory() as td:
            path = build_raw_font(td, raw, tag)
            expect_th070(f'生 {label} -> open_input TH070',
                         lambda path=path: mp.open_input(path),
                         tag, *needles)
    with tempfile.TemporaryDirectory() as td:
        path = build_raw_font(
            td, struct.pack('>L', 0x00020000) + good[4:])
        out = str(Path(td) / 'out.ttf')
        expect_th070('生 hhea 版数2.0 -> modify_file TH070',
                     lambda: mp.modify_file(
                         path, out, mp.ModifyConfig(), mp.Payload()),
                     'hhea', 'tableVersion=0x00020000')
        check('modify_file 拒否で出力ファイルなし',
              not Path(out).exists())
    # 生形式の長さ・版数・形式不正は直接入口でも同一境界
    # (是正前は plan_bases・make_plan・生成・ソースで素通り)。
    for label, raw, needles in (
            ('35B', good[:35], ('テーブル長 35B',)),
            ('版数2.0', struct.pack('>L', 0x00020000) + good[4:],
             ('tableVersion=0x00020000',)),
            ('metricDataFormat 1',
             good[:32] + struct.pack('>h', 1) + good[34:],
             ('metricDataFormat=1',))):
        for entry_label, entry in (
                ('plan_bases', direct_entries[0][1]),
                ('make_plan', direct_entries[1][1]),
                ('generate_payload',
                 lambda font: gen.generate_payload(
                     font, mp.ModifyConfig(), gen.Program())),
                ('program_from_source',
                 lambda font: srcmod.program_from_source(
                     font, GLYPH_SRC))):
            with tempfile.TemporaryDirectory() as td:
                path = build_raw_font(td, raw)
                font = TTFont(path, lazy=True, recalcBBoxes=False)
                _order = font.getGlyphOrder()
                expect_th070(
                    f'生 hhea 不正 {label} lazy '
                    f'-> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    'hhea', *needles)

    # --- 正常形・既存受理は維持 (直接全入口) ---
    def reserved_nonzero(font):
        font['hhea'].reserved0 = 7
        font['hhea'].reserved1 = -1
        font['hhea'].reserved2 = 32767
        font['hhea'].reserved3 = -32768

    def caret_zero(font):
        font['hhea'].caretSlopeRise = 0
        font['hhea'].caretSlopeRun = 0

    def caret_italic(font):
        font['hhea'].caretSlopeRise = 1000
        font['hhea'].caretSlopeRun = 213
        font['hhea'].caretOffset = -50

    def design_signs(font):
        font['hhea'].ascent = -100
        font['hhea'].descent = 100
        font['hhea'].lineGap = -10

    def aggregate_boundary(font):
        font['hhea'].advanceWidthMax = 65535
        font['hhea'].minLeftSideBearing = -32768
        font['hhea'].minRightSideBearing = 32767
        font['hhea'].xMaxExtent = 32767

    def aggregate_under(font):
        # 実態を包含しない宣言は compiler57 の実態修復対象。
        font['hhea'].advanceWidthMax = 1
        font['hhea'].minLeftSideBearing = 500
        font['hhea'].minRightSideBearing = 500
        font['hhea'].xMaxExtent = 1

    normal_forms = (
        ('予約欄非ゼロ', reserved_nonzero),
        ('caret 0/0', caret_zero),
        ('caret 斜体傾き', caret_italic),
        ('ascent/descent 符号逆転', design_signs),
        ('集計欄境界値', aggregate_boundary),
        ('集計欄実態未包含 (実態修復)', aggregate_under),
        ('numberOfHMetrics 0 (修復)', set_field('numberOfHMetrics', 0)),
        ('numberOfHMetrics 99 (修復)',
         set_field('numberOfHMetrics', 99)),
        ('numberOfHMetrics 1', set_field('numberOfHMetrics', 1)),
        ('vhea 版数1.1', lambda f: add_vhea(f)),
        ('vhea 版数1.0',
         vset('tableVersion', 0x00010000)),
        ('vhea 予約欄非ゼロ',
         vhea_form(lambda v: setattr(v, 'reserved1', 7))),
        ('vhea numberOfVMetrics 0 (修復)',
         vset('numberOfVMetrics', 0)),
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

    # --- 生 hhea の正常形はファイル入口で受理・保持 ---
    reserved_raw = good[:24] + struct.pack('>hhhh', 7, -1, 2, 3) \
        + good[32:]
    raw_normal = (
        ('正常36B', good),
        ('予約欄非ゼロ', reserved_raw),
        ('caret 0/0', good[:18] + struct.pack('>hh', 0, 0)
         + good[22:]),
        ('ascent 負値', good[:4] + struct.pack('>h', -100)
         + good[6:]),
        ('numberOfHMetrics 0 (修復)',
         good[:34] + struct.pack('>H', 0)),
        ('numberOfHMetrics 99 (修復)',
         good[:34] + struct.pack('>H', 99)),
    )
    for label, raw in raw_normal:
        with tempfile.TemporaryDirectory() as td:
            path = build_raw_font(td, raw)
            font = mp.open_input(path)
            check(f'生 hhea 正常形 {label} -> open_input 受理',
                  font is not None)
    with tempfile.TemporaryDirectory() as td:
        path = build_raw_font(td, reserved_raw)
        out = str(Path(td) / 'out.ttf')
        mp.modify_file(path, out, mp.ModifyConfig(), mp.Payload())
        check('生 hhea 予約欄非ゼロ -> modify_file でバイト保持',
              mp.table_bytes(out, 'hhea') == reserved_raw)
    # lazy 入力は本判定で hhea/vhea を実体化しない。
    with tempfile.TemporaryDirectory() as td:
        path = build_raw_font(td, good)
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        mp._check_hhea_table(font)
        check('lazy 未実体化 -> 本判定受理・hhea 未実体化のまま',
              'hhea' not in font.tables and 'vhea' not in font.tables)

    # stub 形: 不正欄は TH070、正常・欠落は受理、辞書形も判定。
    def stub_hhea(**kwargs):
        fields = dict(
            tableVersion=0x00010000, ascent=1400, descent=0,
            lineGap=0, advanceWidthMax=1024,
            minLeftSideBearing=100, minRightSideBearing=100,
            xMaxExtent=924, caretSlopeRise=1, caretSlopeRun=0,
            caretOffset=0, reserved0=0, reserved1=0,
            reserved2=0, reserved3=0, metricDataFormat=0,
            numberOfHMetrics=3)
        fields.update(kwargs)
        return SimpleNamespace(**fields)

    def stub(table, tag='hhea'):
        return SimpleNamespace(tables={tag: table})

    expect_th070('stub ascent 40000 -> 本判定 TH070',
                 lambda: mp._check_hhea_table(
                     stub(stub_hhea(ascent=40000))),
                 'hhea', 'ascent=40000')
    check('stub 正常 -> 本判定受理',
          mp._check_hhea_table(stub(stub_hhea())) is None)
    check('stub hhea/vhea 無し -> 本判定受理 (既存境界)',
          mp._check_hhea_table(SimpleNamespace(tables={})) is None)
    expect_th070('stub 辞書形 metricDataFormat 1 -> 本判定 TH070',
                 lambda: mp._check_hhea_table(
                     {'hhea': stub_hhea(metricDataFormat=1)}),
                 'hhea', 'metricDataFormat=1')
    # 境界: 集計欄の最大値・予約欄非ゼロは受理する。
    check('stub 境界値・予約欄非ゼロ -> 本判定受理',
          mp._check_hhea_table(stub(stub_hhea(
              advanceWidthMax=65535, ascent=32767, descent=-32768,
              reserved0=7, numberOfHMetrics=65535))) is None)
    # 輪郭抽出・CapHeight 参照の対象限定受理は維持する。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, set_field('ascent', 40000))
        check('hhea 不正 -> extract 受理 (既存境界)',
              gen.extract_outline(font, 1)[0] == RECT_H)
        check('hhea 不正 -> cap_height_ref 受理 (既存境界)',
              gen.cap_height_ref(font) == 1400)
    # 既存構造診断が本判定より先に立つ (metrics 余分項目)。
    def metrics_and_hhea_bad(font):
        font['hmtx'].metrics['EXTRA'] = (500, 0)
        font['hhea'].ascent = 40000
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, metrics_and_hhea_bad)
        expect_th070('metrics 余分項目 + hhea 不正 -> make_plan は'
                     'metrics 診断が先',
                     lambda: mp.make_plan(font, mp.ModifyConfig(),
                                          mp.Payload()),
                     'hmtx.metrics', "'EXTRA'")

    # --- 実フォント (誤拒否なし) ---
    for label, path in (('DejaVuSans', DEJAVU),
                        ('LiberationSerif', LIBERATION_SERIF),
                        ('DejaVuSansMono', DEJAVU_MONO),
                        ('NotoMono', NOTO_MONO),
                        ('Sazanami', str(SAZANAMI))):
        if not Path(path).is_file():
            check(f'{label} 本判定 (ファイル無しのため対象外)',
                  True)
            continue
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        mp._check_hhea_table(font)
        check(f'{label} hhea/vhea 本判定・plan_bases 受理',
              'hhea' not in font.tables
              and 'vhea' not in font.tables
              and mp.plan_bases(font, mp.ModifyConfig(), False)
              is not None,
              f"(vhea={'vhea' in font}, "
              f"numGlyphs={font['maxp'].numGlyphs})")

    # --- 生成バイト不変 (正常入力) ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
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
