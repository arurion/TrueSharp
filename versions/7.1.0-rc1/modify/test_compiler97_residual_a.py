#!/usr/bin/env python3
"""compiler97 系統A: gasp テーブルの構造不正の是正。

残FAIL「name/OS/2/gasp 等の他保持テーブル内容の構造
不正」の候補を実測比較した。name 重複レコードは保持
され意味が定まる形、生 name / OS/2 の切断・宣言不一致
は modify_file でバイト保持され入力の破損がそのまま
残る形 (実体化形の欄不正は保存時例外だがファイル
経路は落ちない)、OS/2 version 9 は版数欄の意味論で
閉じると将来版を壊し得る形、hhea 他欄の実体化形不正
も保存時例外にとどまる形だった。保持テーブル gasp は
未判定で、実測 (是正前) 生 gasp の version 7・ヘッダ
切断・空テーブル・numRanges 宣言不一致・余分バイトは
open_input を受理し modify_file が gasp を実体化する段
で未捕捉 AssertionError / struct.error となった
(ファイル経路自体が落ちる)。重複 rangeMaxPPEM は
辞書化で先の rangeGaspBehavior が黙って消えた。
実体化済み形でも rangeMaxPPEM / rangeGaspBehavior の
uint16 範囲外・bool/float/文字列、gaspRange の欠落・
None・list、version 7 等は plan_bases・make_plan・
apply_modify・generate_payload・program_from_source の
全入口を受理し、保存時に未捕捉例外か version の黙った
正規化となった。

是正は _check_gasp_table を新設し、open_input・
plan_bases・make_plan・apply_modify・generate_payload・
program_from_source の全入口で kern 判定の後に既存
コード TH070 (新規診断なし) で部分変更前に止めること
である。未実体化の lazy 入力は gasp を実体化せず生
バイト列だけを見る。rangeMaxPPEM の並び順・behavior
の予約ビット・version と behavior の不整合・
rangeMaxPPEM 0・空の範囲列、実体化形の version 欠落
(compile が behavior から再導出) と numRanges の冗長
欄、extract_outline / cap_height_ref の対象限定受理は
維持する。gasp=replace の明示置換でも既存内容が
読めない入力は同一境界で止める。正常入力の生成
バイトは不変 (合成入力 673015a6643118e7…、
DejaVuSans Modify Align a44655de8212… は
compiler83〜96 と一致)。システムフォントの誤拒否0
確認は報告参照。失敗は FAIL 明示・非0終了。GA・
凍結・完了宣言ではない。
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


def add_gasp(font, ranges=None, version=1):
    gasp = newTable('gasp')
    if version is not Ellipsis:
        gasp.version = version
    gasp.gaspRange = {65535: 15} if ranges is None else ranges
    font['gasp'] = gasp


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


def gasp_raw(records, version=1, num_ranges=None, trailing=b''):
    if num_ranges is None:
        num_ranges = len(records)
    return struct.pack('>HH', version, num_ranges) + b''.join(
        struct.pack('>HH', ppem, behavior)
        for ppem, behavior in records) + trailing


def build_raw_font(td, raw):
    base = str(Path(td) / 'base.ttf')
    build_base(base)
    font = TTFont(base, recalcBBoxes=False)
    table = DefaultTable('gasp')
    table.data = raw
    font['gasp'] = table
    path = str(Path(td) / 'gasp.ttf')
    font.save(path)
    return path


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

    # --- 実体化済み gasp の構造不正は直接全入口で TH070 ---
    def gasp_range_missing(font):
        add_gasp(font)
        del font['gasp'].gaspRange

    def gasp_range_none(font):
        add_gasp(font)
        font['gasp'].gaspRange = None

    def default_no_data(font):
        font['gasp'] = DefaultTable('gasp')

    def default_data_str(font):
        table = DefaultTable('gasp')
        table.data = 'xxxx'
        font['gasp'] = table

    bad_forms = (
        ('rangeMaxPPEM 70000',
         lambda f: add_gasp(f, {70000: 15}),
         ('gasp', 'rangeMaxPPEM=70000')),
        ('rangeMaxPPEM -1',
         lambda f: add_gasp(f, {-1: 15}),
         ('gasp', 'rangeMaxPPEM=-1')),
        ('rangeMaxPPEM bool',
         lambda f: add_gasp(f, {True: 15}),
         ('gasp', 'rangeMaxPPEM=True')),
        ('rangeMaxPPEM float',
         lambda f: add_gasp(f, {10.5: 15}),
         ('gasp', 'rangeMaxPPEM=10.5')),
        ('behavior 99999',
         lambda f: add_gasp(f, {65535: 99999}),
         ('gasp', 'rangeGaspBehavior=99999')),
        ('behavior -1',
         lambda f: add_gasp(f, {65535: -1}),
         ('gasp', 'rangeGaspBehavior=-1')),
        ('behavior bool',
         lambda f: add_gasp(f, {65535: True}),
         ('gasp', 'rangeGaspBehavior=True')),
        ('behavior 文字列',
         lambda f: add_gasp(f, {65535: '15'}),
         ('gasp', 'rangeGaspBehavior')),
        ('gaspRange None', gasp_range_none,
         ('gasp', 'gaspRange')),
        ('gaspRange list',
         lambda f: add_gasp(f, [(65535, 15)]),
         ('gasp', 'gaspRange')),
        ('gaspRange 欠落', gasp_range_missing,
         ('gasp', 'gaspRange')),
        ('version 7',
         lambda f: add_gasp(f, version=7),
         ('gasp', 'version=7')),
        ('version 文字列',
         lambda f: add_gasp(f, version='1'),
         ('gasp', 'version')),
        ('version bool',
         lambda f: add_gasp(f, version=True),
         ('gasp', 'version=True')),
        ('テーブル None',
         lambda f: f.__setitem__('gasp', None),
         ('gasp', 'None')),
        ('DefaultTable data 無し', default_no_data,
         ('gasp', 'data')),
        ('DefaultTable data 文字列', default_data_str,
         ('gasp', 'data')),
    )
    for label, mutate, needles in bad_forms:
        for entry_label, entry in direct_entries:
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                expect_th070(
                    f'gasp 不正 {label} 構築形 '
                    f'-> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    *needles)
    # apply_modify は部分変更前に止まり集合・順・範囲を変えない。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, lambda f: add_gasp(f, {70000: 15}))
        before_keys = set(font.keys())
        before_order = list(font.getGlyphOrder())
        before_ranges = dict(font['gasp'].gaspRange)
        expect_th070('gasp rangeMaxPPEM 70000 -> apply_modify '
                     'TH070 (部分変更なし確認用)',
                     lambda: mp.apply_modify(
                         font, mp.ModifyConfig(), mp.Payload(), plan),
                     'gasp', 'rangeMaxPPEM=70000')
        check('apply_modify 拒否でテーブル集合・グリフ順・'
              'gasp 範囲不変',
              set(font.keys()) == before_keys
              and list(font.getGlyphOrder()) == before_order
              and font['gasp'].gaspRange == before_ranges)
    # reader が残る書き換え形も同一境界。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, lambda f: add_gasp(f, {70000: 15}),
            constructed=False)
        expect_th070('gasp rangeMaxPPEM 70000 reader残存 '
                     '-> make_plan TH070',
                     lambda: mp.make_plan(font, mp.ModifyConfig(),
                                          mp.Payload()),
                     'gasp', 'rangeMaxPPEM=70000')
    # ソース・生成経路も同一境界。
    for entry_label, entry in (
            ('generate_payload',
             lambda font: gen.generate_payload(
                 font, mp.ModifyConfig(), gen.Program())),
            ('program_from_source',
             lambda font: srcmod.program_from_source(
                 font, GLYPH_SRC))):
        for label, mutate, needles in (bad_forms[0], bad_forms[8],
                                       bad_forms[11]):
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                expect_th070(
                    f'gasp 不正 {label} 構築形 '
                    f'-> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    *needles)
    # gasp=replace の明示置換でも既存の読めない内容は止める。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, lambda f: add_gasp(f, {70000: 15}))
        expect_th070('gasp 不正 + gasp=replace -> make_plan TH070',
                     lambda: mp.make_plan(
                         font,
                         mp.ModifyConfig(
                             components={'gasp': 'replace'}),
                         mp.Payload(gasp=[(65535, 15)])),
                     'gasp', 'rangeMaxPPEM=70000')

    # --- 生 gasp の構造不正はファイル入口で TH070 ---
    raw_bad = (
        ('version 7', gasp_raw([(65535, 15)], version=7),
         ('version 7',)),
        ('ヘッダ切断', b'\x00\x01', ('ヘッダに満たない',)),
        ('空テーブル', b'', ('ヘッダに満たない',)),
        ('numRanges 宣言過大',
         gasp_raw([(65535, 15)], num_ranges=2), ('合わない',)),
        ('numRanges 0 + レコード',
         gasp_raw([(65535, 15)], num_ranges=0), ('合わない',)),
        ('余分バイト',
         gasp_raw([(65535, 15)], trailing=b'XYZ'), ('合わない',)),
        ('レコード切断',
         gasp_raw([(65535, 15)])[:-2], ('合わない',)),
        ('重複 rangeMaxPPEM',
         gasp_raw([(100, 1), (100, 2)], version=0), ('重複',)),
    )
    for label, raw, needles in raw_bad:
        with tempfile.TemporaryDirectory() as td:
            path = build_raw_font(td, raw)
            expect_th070(f'生 gasp 不正 {label} -> open_input TH070',
                         lambda path=path: mp.open_input(path),
                         'gasp', *needles)
    with tempfile.TemporaryDirectory() as td:
        path = build_raw_font(td, gasp_raw([(65535, 15)],
                                           version=7))
        out = str(Path(td) / 'out.ttf')
        expect_th070('生 gasp version 7 -> modify_file TH070',
                     lambda: mp.modify_file(
                         path, out, mp.ModifyConfig(), mp.Payload()),
                     'gasp', 'version 7')
        check('modify_file 拒否で出力ファイルなし',
              not Path(out).exists())

    # --- 正常形・既存受理は維持 (直接全入口) ---
    def no_gasp(font):
        del font['gasp']

    def num_ranges_mismatch(font):
        add_gasp(font)
        font['gasp'].numRanges = 99

    normal_forms = (
        ('gasp 無し', no_gasp),
        ('version 1 通常', lambda f: add_gasp(f)),
        ('version 0 behavior 3',
         lambda f: add_gasp(f, {65535: 3}, version=0)),
        ('behavior 予約ビット',
         lambda f: add_gasp(f, {65535: 0xFFFF})),
        ('範囲並び順逆',
         lambda f: add_gasp(f, {100: 1, 50: 2}, version=0)),
        ('空 gaspRange',
         lambda f: add_gasp(f, {}, version=0)),
        ('rangeMaxPPEM 0',
         lambda f: add_gasp(f, {0: 15})),
        ('version 欠落',
         lambda f: add_gasp(f, version=Ellipsis)),
        ('numRanges 冗長欄不一致', num_ranges_mismatch),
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

    # gasp=replace の正常置換は従来どおり反映される。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, lambda f: add_gasp(f))
        config = mp.ModifyConfig(components={'gasp': 'replace'})
        payload = mp.Payload(gasp=[(8, 2), (65535, 15)])
        plan2 = mp.make_plan(font, config, payload)
        mp.apply_modify(font, config, payload, plan2)
        check('gasp=replace 正常置換 -> 範囲反映',
              font['gasp'].gaspRange == {8: 2, 65535: 15}
              and font['gasp'].version == 1)

    # --- 生 gasp の正常形はファイル入口で受理・保持 ---
    raw_normal = (
        ('version 1 通常', gasp_raw([(65535, 15)])),
        ('version 0', gasp_raw([(65535, 3)], version=0)),
        ('version 1 behavior 1 (不整合)',
         gasp_raw([(65535, 1)], version=1)),
        ('behavior 予約ビット', gasp_raw([(65535, 0xFFFF)])),
        ('範囲並び順逆',
         gasp_raw([(100, 1), (50, 2)], version=0)),
        ('空範囲列', gasp_raw([], version=1)),
        ('rangeMaxPPEM 0', gasp_raw([(0, 15)])),
    )
    for label, raw in raw_normal:
        with tempfile.TemporaryDirectory() as td:
            path = build_raw_font(td, raw)
            font = mp.open_input(path)
            check(f'生 gasp 正常形 {label} -> open_input 受理・'
                  'gasp 未実体化',
                  'gasp' not in font.tables)
    with tempfile.TemporaryDirectory() as td:
        path = build_raw_font(td, gasp_raw([(65535, 15)]))
        out = str(Path(td) / 'out.ttf')
        mp.modify_file(path, out, mp.ModifyConfig(), mp.Payload())
        check('生 gasp 正常形 -> modify_file でバイト保持',
              mp.table_bytes(out, 'gasp')
              == gasp_raw([(65535, 15)]))
    with tempfile.TemporaryDirectory() as td:
        path = build_raw_font(
            td, gasp_raw([(100, 1), (50, 2)], version=0))
        out = str(Path(td) / 'out.ttf')
        mp.modify_file(path, out, mp.ModifyConfig(), mp.Payload())
        font = TTFont(out, recalcBBoxes=False)
        check('生 gasp 並び順逆 -> modify_file で範囲保持',
              font['gasp'].gaspRange == {50: 2, 100: 1})
    # lazy 入力は本判定で gasp を実体化しない。
    with tempfile.TemporaryDirectory() as td:
        path = build_raw_font(td, gasp_raw([(65535, 15)]))
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        mp._check_gasp_table(font)
        check('lazy 未実体化 -> 本判定受理・gasp 未実体化のまま',
              'gasp' not in font.tables)

    # stub 形: 不正範囲は TH070、正常は受理、辞書形も判定。
    def stub(ranges, version=1):
        return SimpleNamespace(
            tables={'gasp': SimpleNamespace(
                version=version, gaspRange=ranges)})
    expect_th070('stub rangeMaxPPEM 70000 -> 本判定 TH070',
                 lambda: mp._check_gasp_table(stub({70000: 15})),
                 'gasp', 'rangeMaxPPEM=70000')
    check('stub 正常範囲 -> 本判定受理',
          mp._check_gasp_table(stub({65535: 15})) is None)
    expect_th070('stub 辞書形 version 7 -> 本判定 TH070',
                 lambda: mp._check_gasp_table(
                     {'gasp': SimpleNamespace(
                         version=7, gaspRange={65535: 15})}),
                 'gasp', 'version=7')
    check('stub gasp 無し -> 本判定受理',
          mp._check_gasp_table(SimpleNamespace(tables={})) is None)
    # 輪郭抽出・CapHeight 参照の対象限定受理は維持する。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, lambda f: add_gasp(f, {70000: 15}))
        check('gasp 不正 -> extract 受理 (既存境界)',
              gen.extract_outline(font, 1)[0] == RECT_H)
        check('gasp 不正 -> cap_height_ref 受理 (既存境界)',
              gen.cap_height_ref(font) == 1400)
    # 既存構造診断が本判定より先に立つ (metrics 余分項目)。
    def metrics_and_gasp_bad(font):
        font['hmtx'].metrics['EXTRA'] = (500, 0)
        add_gasp(font, {70000: 15})
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, metrics_and_gasp_bad)
        expect_th070('metrics 余分項目 + gasp 不正 -> make_plan は'
                     'metrics 診断が先',
                     lambda: mp.make_plan(font, mp.ModifyConfig(),
                                          mp.Payload()),
                     'hmtx.metrics', "'EXTRA'")

    # --- 実フォント (誤拒否なし。gasp 持ち含む) ---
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
        has_gasp = 'gasp' in font
        mp._check_gasp_table(font)
        check(f'{label} gasp 本判定・plan_bases 受理',
              'gasp' not in font.tables
              and mp.plan_bases(font, mp.ModifyConfig(), False)
              is not None,
              f"(gasp={has_gasp}, "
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
