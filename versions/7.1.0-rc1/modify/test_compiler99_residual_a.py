#!/usr/bin/env python3
"""compiler99 系統A: OS/2 テーブルの構造不正の是正。

残FAIL「必須テーブル内容の構造不正全般の残り」のうち
OS/2 を是正した。版数ごとの宣言長は version 0 が78B、
1 が86B (ulCodePageRange 2欄を含む正規長。システム
フォントの version 1・86B 11件は末尾バイトではない)、
2〜4 が96B、5 が100B である。実測 (是正前) 生 OS/2 の
空・version 欄切断・既知版の宣言長未満は open_input を
受理し modify_file でバイト保持されたまま出力され、
再読込では未捕捉 struct.error となった。実体化済み形
でも version の欠落・未知版・bool (version 1 へ化ける)・
float・文字列、各欄の int16/uint16/uint32 範囲外・
bool/float/文字列・欠落、version 5 の optical size
欠落・bool・NaN/inf・20分の1刻みで表せない値 (別値へ
丸められる)、panose の欠落・None・バイト列・欄の
uint8 範囲外等、achVendID の欠落・型不正・4文字/
4バイトでない形 (切り捨て・ゼロ埋め)・非ASCII文字列は
plan_bases・make_plan・apply_modify・generate_payload・
program_from_source の全入口を受理し、保存時に未捕捉
例外か黙った正規化となった。

是正は _check_os2_table を新設し、全入口で name 判定の
後に既存コード TH070 (新規診断なし) で部分変更前に
止めることである。未実体化の lazy 入力は OS/2 を
実体化せず生バイト列だけを見る。OS/2 自体の欠落
(必須テーブルではない)、宣言長を超える末尾バイト、
未知版 (6以上) の生バイト保持、版数より新しい欄の
属性が残る実体化形、予約ビット・欄幅に収まる仕様
範囲外の値、achVendID の4バイト列・NUL入り4文字、
optical size の整数・逆転した上下、extract_outline /
cap_height_ref の対象限定受理は維持する。正常入力の
生成バイトは不変 (合成入力 673015a6643118e7…、
DejaVuSans Modify Align a44655de8212… は
compiler83〜98 と一致)。システムフォントの誤拒否0
確認は報告参照。失敗は FAIL 明示・非0終了。GA・
凍結・完了宣言ではない。
"""
from __future__ import annotations

import hashlib
import math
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
from fontTools.ttLib import TTFont  # noqa: E402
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


def good_raw(td):
    base = str(Path(td) / 'base.ttf')
    build_base(base)
    return mp.table_bytes(base, 'OS/2')   # version 4・96B


def raw_variant(good, version, length, trailing=b''):
    raw = bytearray(good)
    struct.pack_into('>H', raw, 0, version)
    if length <= len(raw):
        return bytes(raw[:length]) + trailing
    return bytes(raw) + b'\x00' * (length - len(raw)) + trailing


def build_raw_font(td, raw):
    base = str(Path(td) / 'base.ttf')
    build_base(base)
    font = TTFont(base, recalcBBoxes=False)
    table = DefaultTable('OS/2')
    table.data = raw
    font['OS/2'] = table
    path = str(Path(td) / 'os2.ttf')
    font.save(path)
    return path


def set_field(field, value):
    def mutate(font):
        setattr(font['OS/2'], field, value)
    return mutate


def del_field(field):
    def mutate(font):
        delattr(font['OS/2'], field)
    return mutate


def set_optical(lower, upper):
    def mutate(font):
        font['OS/2'].version = 5
        font['OS/2'].usLowerOpticalPointSize = lower
        font['OS/2'].usUpperOpticalPointSize = upper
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

    # --- 実体化済み OS/2 の構造不正は直接全入口で TH070 ---
    def default_no_data(font):
        font['OS/2'] = DefaultTable('OS/2')

    def default_data_str(font):
        table = DefaultTable('OS/2')
        table.data = 'xxxx'
        font['OS/2'] = table

    def default_data_raw_bad(font):
        table = DefaultTable('OS/2')
        table.data = raw_variant(good, 4, 95)
        font['OS/2'] = table

    def panose_field(field, value):
        def mutate(font):
            setattr(font['OS/2'].panose, field, value)
        return mutate

    def panose_del(font):
        del font['OS/2'].panose.bWeight

    bad_forms = (
        ('version 9', set_field('version', 9),
         ('OS/2', 'version=9')),
        ('version -1', set_field('version', -1),
         ('OS/2', 'version=-1')),
        ('version bool', set_field('version', True),
         ('OS/2', 'version=True')),
        ('version float', set_field('version', 4.0),
         ('OS/2', 'version=4.0')),
        ('version 文字列', set_field('version', '4'),
         ('OS/2', 'version')),
        ('version 欠落', del_field('version'),
         ('OS/2', 'version がない')),
        ('version 5 optical 欠落', set_field('version', 5),
         ('OS/2', 'usLowerOpticalPointSize がない')),
        ('usWeightClass 70000',
         set_field('usWeightClass', 70000),
         ('OS/2', 'usWeightClass=70000')),
        ('usWeightClass bool',
         set_field('usWeightClass', True),
         ('OS/2', 'usWeightClass=True')),
        ('usWeightClass float',
         set_field('usWeightClass', 400.0),
         ('OS/2', 'usWeightClass=400.0')),
        ('xAvgCharWidth 40000',
         set_field('xAvgCharWidth', 40000),
         ('OS/2', 'xAvgCharWidth=40000')),
        ('xAvgCharWidth -40000',
         set_field('xAvgCharWidth', -40000),
         ('OS/2', 'xAvgCharWidth=-40000')),
        ('ulUnicodeRange1 2^32',
         set_field('ulUnicodeRange1', 2 ** 32),
         ('OS/2', 'ulUnicodeRange1=4294967296')),
        ('ulUnicodeRange1 -1',
         set_field('ulUnicodeRange1', -1),
         ('OS/2', 'ulUnicodeRange1=-1')),
        ('fsSelection 70000', set_field('fsSelection', 70000),
         ('OS/2', 'fsSelection=70000')),
        ('sTypoAscender 文字列',
         set_field('sTypoAscender', 'x'),
         ('OS/2', 'sTypoAscender')),
        ('sTypoAscender 欠落', del_field('sTypoAscender'),
         ('OS/2', 'sTypoAscender がない')),
        ('ulCodePageRange1 2^32',
         set_field('ulCodePageRange1', 2 ** 32),
         ('OS/2', 'ulCodePageRange1=4294967296')),
        ('sxHeight 40000', set_field('sxHeight', 40000),
         ('OS/2', 'sxHeight=40000')),
        ('usDefaultChar 70000',
         set_field('usDefaultChar', 70000),
         ('OS/2', 'usDefaultChar=70000')),
        ('achVendID 3文字', set_field('achVendID', 'ABC'),
         ('OS/2', 'achVendID')),
        ('achVendID 5文字', set_field('achVendID', 'ABCDE'),
         ('OS/2', 'achVendID')),
        ('achVendID int', set_field('achVendID', 1234),
         ('OS/2', 'achVendID=1234')),
        ('achVendID 非ASCII',
         set_field('achVendID', 'あいうえ'),
         ('OS/2', 'achVendID', 'ASCII')),
        ('achVendID 欠落', del_field('achVendID'),
         ('OS/2', 'achVendID がない')),
        ('panose None', set_field('panose', None),
         ('OS/2', 'panose.bFamilyType')),
        ('panose バイト列', set_field('panose', bytes(10)),
         ('OS/2', 'panose.bFamilyType')),
        ('panose 欠落', del_field('panose'),
         ('OS/2', 'panose がない')),
        ('panose.bFamilyType 300',
         panose_field('bFamilyType', 300),
         ('OS/2', 'panose.bFamilyType=300')),
        ('panose.bWeight bool',
         panose_field('bWeight', True),
         ('OS/2', 'panose.bWeight=True')),
        ('panose.bWeight 欠落', panose_del,
         ('OS/2', 'panose.bWeight がない')),
        ('optical 6.03 (刻み外)', set_optical(6.03, 18.0),
         ('OS/2', 'usLowerOpticalPointSize=6.03')),
        ('optical 4000 (超過)', set_optical(4000.0, 18.0),
         ('OS/2', 'usLowerOpticalPointSize=4000.0')),
        ('optical bool', set_optical(True, 18.0),
         ('OS/2', 'usLowerOpticalPointSize=True')),
        ('optical NaN', set_optical(math.nan, 18.0),
         ('OS/2', 'usLowerOpticalPointSize')),
        ('テーブル None',
         lambda f: f.__setitem__('OS/2', None),
         ('OS/2', 'None')),
        ('DefaultTable data 無し', default_no_data,
         ('OS/2', 'data')),
        ('DefaultTable data 文字列', default_data_str,
         ('OS/2', 'data')),
        ('DefaultTable 生切断', default_data_raw_bad,
         ('OS/2', '宣言長 96B')),
    )
    for label, mutate, needles in bad_forms:
        for entry_label, entry in direct_entries:
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                expect_th070(
                    f'OS/2 不正 {label} 構築形 '
                    f'-> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    *needles)
    # apply_modify は部分変更前に止まり集合・順・欄を変えない。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, set_field('usWeightClass', 70000))
        before_keys = set(font.keys())
        before_order = list(font.getGlyphOrder())
        expect_th070('OS/2 usWeightClass 70000 -> apply_modify '
                     'TH070 (部分変更なし確認用)',
                     lambda: mp.apply_modify(
                         font, mp.ModifyConfig(), mp.Payload(), plan),
                     'OS/2', 'usWeightClass=70000')
        check('apply_modify 拒否でテーブル集合・グリフ順・'
              'OS/2 欄不変',
              set(font.keys()) == before_keys
              and list(font.getGlyphOrder()) == before_order
              and font['OS/2'].usWeightClass == 70000)
    # reader が残る書き換え形も同一境界。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, set_field('usWeightClass', 70000),
            constructed=False)
        expect_th070('OS/2 usWeightClass 70000 reader残存 '
                     '-> make_plan TH070',
                     lambda: mp.make_plan(font, mp.ModifyConfig(),
                                          mp.Payload()),
                     'OS/2', 'usWeightClass=70000')
    # ソース・生成経路も同一境界。
    for entry_label, entry in (
            ('generate_payload',
             lambda font: gen.generate_payload(
                 font, mp.ModifyConfig(), gen.Program())),
            ('program_from_source',
             lambda font: srcmod.program_from_source(
                 font, GLYPH_SRC))):
        for label, mutate, needles in (bad_forms[0], bad_forms[7],
                                       bad_forms[20]):
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                expect_th070(
                    f'OS/2 不正 {label} 構築形 '
                    f'-> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    *needles)

    # --- 生 OS/2 の構造不正はファイル入口で TH070 ---
    raw_bad = (
        ('空テーブル', b'', ('version 欄に満たない',)),
        ('1B', b'\x00', ('version 欄に満たない',)),
        ('version 4・2B', raw_variant(good, 4, 2),
         ('version 4 の宣言長 96B',)),
        ('version 0・68B', raw_variant(good, 0, 68),
         ('version 0 の宣言長 78B',)),
        ('version 1・78B', raw_variant(good, 1, 78),
         ('version 1 の宣言長 86B',)),
        ('version 2・86B', raw_variant(good, 2, 86),
         ('version 2 の宣言長 96B',)),
        ('version 4・95B', raw_variant(good, 4, 95),
         ('version 4 の宣言長 96B',)),
        ('version 5・96B', raw_variant(good, 5, 96),
         ('version 5 の宣言長 100B',)),
    )
    for label, raw, needles in raw_bad:
        with tempfile.TemporaryDirectory() as td:
            path = build_raw_font(td, raw)
            expect_th070(f'生 OS/2 不正 {label} -> open_input TH070',
                         lambda path=path: mp.open_input(path),
                         'OS/2', *needles)
    with tempfile.TemporaryDirectory() as td:
        path = build_raw_font(td, raw_variant(good, 4, 95))
        out = str(Path(td) / 'out.ttf')
        expect_th070('生 OS/2 切断 -> modify_file TH070',
                     lambda: mp.modify_file(
                         path, out, mp.ModifyConfig(), mp.Payload()),
                     'OS/2', '宣言長 96B')
        check('modify_file 拒否で出力ファイルなし',
              not Path(out).exists())

    # --- 正常形・既存受理は維持 (直接全入口) ---
    def no_os2(font):
        del font['OS/2']

    normal_forms = (
        ('OS/2 無し', no_os2),
        ('version 0 (新欄属性残存)', set_field('version', 0)),
        ('version 1 (新欄属性残存)', set_field('version', 1)),
        ('version 2', set_field('version', 2)),
        ('version 3', set_field('version', 3)),
        ('version 5 optical 6/18', set_optical(6.0, 18.0)),
        ('version 5 optical 整数', set_optical(6, 18)),
        ('version 5 optical 逆転', set_optical(18.0, 6.0)),
        ('achVendID 4バイト列',
         set_field('achVendID', b'ABCD')),
        ('achVendID bytearray',
         set_field('achVendID', bytearray(b'ABCD'))),
        ('achVendID NUL入り4文字',
         set_field('achVendID', 'AB\x00\x00')),
        ('fsSelection 予約ビット全立て',
         set_field('fsSelection', 0xFFFF)),
        ('usWeightClass 65535 (欄幅内)',
         set_field('usWeightClass', 65535)),
        ('xAvgCharWidth -32768 (境界)',
         set_field('xAvgCharWidth', -32768)),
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

    # --- 生 OS/2 の正常形はファイル入口で受理・保持 ---
    raw_normal = (
        ('version 0・78B', raw_variant(good, 0, 78)),
        ('version 1・86B (実フォント形)',
         raw_variant(good, 1, 86)),
        ('version 2・96B', raw_variant(good, 2, 96)),
        ('version 3・96B', raw_variant(good, 3, 96)),
        ('version 4・96B', raw_variant(good, 4, 96)),
        ('version 5・100B', raw_variant(good, 5, 100)),
        ('末尾バイト', raw_variant(good, 4, 96, b'XYZ')),
        ('未知版 9・96B (生保持)', raw_variant(good, 9, 96)),
        ('未知版 9・2B (生保持)', raw_variant(good, 9, 2)),
    )
    for label, raw in raw_normal:
        with tempfile.TemporaryDirectory() as td:
            path = build_raw_font(td, raw)
            font = mp.open_input(path)
            check(f'生 OS/2 正常形 {label} -> open_input 受理・'
                  'OS/2 未実体化',
                  'OS/2' not in font.tables)
    for label, raw in (('version 1・86B',
                        raw_variant(good, 1, 86)),
                       ('末尾バイト',
                        raw_variant(good, 4, 96, b'XYZ')),
                       ('未知版 9 (生保持)',
                        raw_variant(good, 9, 96))):
        with tempfile.TemporaryDirectory() as td:
            path = build_raw_font(td, raw)
            out = str(Path(td) / 'out.ttf')
            mp.modify_file(path, out, mp.ModifyConfig(),
                           mp.Payload())
            check(f'生 OS/2 {label} -> modify_file でバイト保持',
                  mp.table_bytes(out, 'OS/2') == raw)
    # lazy 入力は本判定で OS/2 を実体化しない。
    with tempfile.TemporaryDirectory() as td:
        path = build_raw_font(td, raw_variant(good, 4, 96))
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        mp._check_os2_table(font)
        check('lazy 未実体化 -> 本判定受理・OS/2 未実体化のまま',
              'OS/2' not in font.tables)

    # stub 形: 不正欄は TH070、正常は受理、辞書形も判定。
    def stub_table(**kwargs):
        fields = dict(
            version=4, xAvgCharWidth=0,
            ySubscriptXSize=0, ySubscriptYSize=0,
            ySubscriptXOffset=0, ySubscriptYOffset=0,
            ySuperscriptXSize=0, ySuperscriptYSize=0,
            ySuperscriptXOffset=0, ySuperscriptYOffset=0,
            yStrikeoutSize=0, yStrikeoutPosition=0,
            sFamilyClass=0, sTypoAscender=0, sTypoDescender=0,
            sTypoLineGap=0, usWeightClass=400, usWidthClass=5,
            fsType=0, fsSelection=0, usFirstCharIndex=0,
            usLastCharIndex=0, usWinAscent=0, usWinDescent=0,
            ulUnicodeRange1=0, ulUnicodeRange2=0,
            ulUnicodeRange3=0, ulUnicodeRange4=0,
            ulCodePageRange1=0, ulCodePageRange2=0,
            sxHeight=0, sCapHeight=0, usDefaultChar=0,
            usBreakChar=0, usMaxContext=0,
            panose=SimpleNamespace(
                bFamilyType=0, bSerifStyle=0, bWeight=0,
                bProportion=0, bContrast=0, bStrokeVariation=0,
                bArmStyle=0, bLetterForm=0, bMidline=0,
                bXHeight=0),
            achVendID='ABCD')
        fields.update(kwargs)
        return SimpleNamespace(**fields)

    def stub(table):
        return SimpleNamespace(tables={'OS/2': table})

    expect_th070('stub usWeightClass 70000 -> 本判定 TH070',
                 lambda: mp._check_os2_table(
                     stub(stub_table(usWeightClass=70000))),
                 'OS/2', 'usWeightClass=70000')
    check('stub 正常 -> 本判定受理',
          mp._check_os2_table(stub(stub_table())) is None)
    expect_th070('stub 辞書形 version 9 -> 本判定 TH070',
                 lambda: mp._check_os2_table(
                     {'OS/2': stub_table(version=9)}),
                 'OS/2', 'version=9')
    check('stub OS/2 無し -> 本判定受理',
          mp._check_os2_table(SimpleNamespace(tables={})) is None)
    # 境界: panose 255・optical 最大値は受理する。
    boundary = stub_table(version=5,
                          usLowerOpticalPointSize=65535 / 20,
                          usUpperOpticalPointSize=65535 / 20)
    boundary.panose.bFamilyType = 255
    check('stub panose 255・optical 最大値 -> 本判定受理',
          mp._check_os2_table(stub(boundary)) is None)
    # 輪郭抽出・CapHeight 参照の対象限定受理は維持する。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, set_field('usWeightClass', 70000))
        check('OS/2 不正 -> extract 受理 (既存境界)',
              gen.extract_outline(font, 1)[0] == RECT_H)
        check('OS/2 不正 -> cap_height_ref 受理 (既存境界)',
              gen.cap_height_ref(font) == 1400)
    # 既存構造診断が本判定より先に立つ (metrics 余分項目)。
    def metrics_and_os2_bad(font):
        font['hmtx'].metrics['EXTRA'] = (500, 0)
        font['OS/2'].usWeightClass = 70000
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, metrics_and_os2_bad)
        expect_th070('metrics 余分項目 + OS/2 不正 -> make_plan は'
                     'metrics 診断が先',
                     lambda: mp.make_plan(font, mp.ModifyConfig(),
                                          mp.Payload()),
                     'hmtx.metrics', "'EXTRA'")

    # --- 実フォント (誤拒否なし。OS/2 持ち含む) ---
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
        has_os2 = 'OS/2' in font
        mp._check_os2_table(font)
        check(f'{label} OS/2 本判定・plan_bases 受理',
              'OS/2' not in font.tables
              and mp.plan_bases(font, mp.ModifyConfig(), False)
              is not None,
              f"(OS/2={has_os2}, "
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
