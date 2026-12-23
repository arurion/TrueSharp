#!/usr/bin/env python3
"""compiler96 系統A: kern テーブルの構造・参照先不正の是正。

残FAIL「必須テーブル内容の構造不正全般の残り」の候補を
実測比較した。name 重複レコードは保持され意味が定まる
形、OS/2 version 9・gasp version 7 は版数欄の意味論で
閉じると将来版・保持を壊し得る形、再導出名一致の形式
3.0 変更形・宣言を消し切った WOFF 由来形・予約フラグ
等の意味が定まる保持形は既存結論どおり選んでいない。
保持テーブル kern は未判定で、実測 (是正前、3グリフ
合成フォント全テーブル実体化の構築形・reader 残存形
とも) format 0 ペアがグリフ順に無い名 ('EXTRA' 等) を
指す形は plan_bases・make_plan・apply_modify・
generate_payload・program_from_source の全入口を受理し
保存時に未捕捉 KeyError となった ('glyph00003' は
存在しない gid のまま出力、'glyph00002' は別名の A へ
黙って化けた)。値の int16 範囲外・bool/float、ペア形
不正、coverage・version・kernTables・kernTable の形
不正、Apple 形式とサブテーブルの apple 不整合も未捕捉
例外か別形式として読まれる壊れた出力となった。生 kern
でも gid がグリフ数以上のペア・重複ペアは全入口を
素通りし、切断・nPairs/nTables 宣言不一致は再読込で
未捕捉例外となる壊れた出力だった。さらに format 0
サブテーブルが無い kern (未知形式のみ・空) へ明示
kerning を適用すると kern テーブルへ反映されず黙って
消えていた。

是正は _check_kern_table を新設し、open_input・
plan_bases・make_plan・apply_modify・generate_payload・
program_from_source の全入口で glyphOrder 検査の後に
既存コード TH070 (新規診断なし) で部分変更前に止める
ことである。未実体化の lazy 入力は kern を実体化せず
生バイト列だけを見る (fontTools の展開規則、単一
Microsoft 形式 format 0 の length 宣言ずれの再計算、
未知形式サブテーブルのバイト保持を鏡写しにする)。
未知形式サブテーブル (Apple 形式2 等)・Apple 形式1.0・
tupleIndex None・coverage 予約ビット・searchRange 等の
無関係な欄・生形式の余分/末尾バイトとペア並び順・
グリフ順が証明できない stub 形 (既存 TH070 判定へ
委譲)・extract_outline/cap_height_ref の対象限定受理は
維持する。format 0 サブテーブルが無い kern への明示
kerning は version に合う format 0 サブテーブルを追加
して反映する。正常入力の生成バイトは不変 (合成入力
673015a6643118e7…、DejaVuSans Modify Align
a44655de8212… は compiler83〜95 と一致)。システム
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
from fontTools.ttLib.tables._k_e_r_n import (  # noqa: E402
    KernTable_format_0, KernTable_format_unkown)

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


def add_kern(font, pairs, version=0, coverage=1, apple=False,
             tuple_index=None):
    kern = newTable('kern')
    kern.version = version
    sub = KernTable_format_0(apple)
    sub.coverage = coverage
    sub.tupleIndex = tuple_index
    sub.kernTable = dict(pairs)
    kern.kernTables = [sub]
    font['kern'] = kern


def add_unknown(font, version=1.0):
    kern = newTable('kern')
    kern.version = version
    sub = KernTable_format_unkown(2)
    if version == 1.0:
        sub.data = struct.pack('>LBBH', 8, 1, 2, 0)
    else:
        sub.data = struct.pack('>HHBB', 0, 6, 2, 1)
    kern.kernTables = [sub]
    font['kern'] = kern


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


def kern_raw(pairs, version=0, coverage=1, fmt=0, apple=False,
             declared_length=None, trailing=b''):
    body = struct.pack('>HHHH', len(pairs), 0, 0, 0) + b''.join(
        struct.pack('>HHh', left, right, value)
        for left, right, value in pairs)
    if apple:
        length = declared_length or (len(body) + 8)
        sub = struct.pack('>LBBH', length, coverage, fmt, 0) + body
        return struct.pack('>LL', 0x00010000, 1) + sub + trailing
    length = declared_length or (len(body) + 6)
    sub = struct.pack('>HHBB', 0, length, fmt, coverage) + body
    return struct.pack('>HH', version, 1) + sub + trailing


def build_raw_font(td, raw):
    base = str(Path(td) / 'base.ttf')
    build_base(base)
    font = TTFont(base, recalcBBoxes=False)
    table = DefaultTable('kern')
    table.data = raw
    font['kern'] = table
    path = str(Path(td) / 'kern.ttf')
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

    # --- 実体化済み kern の構造・参照先不正は直接全入口で TH070 ---
    def kern_tables_none(font):
        add_kern(font, {('H', 'A'): -50})
        font['kern'].kernTables = None

    def kern_table_list(font):
        add_kern(font, {('H', 'A'): -50})
        font['kern'].kernTables[0].kernTable = [(('H', 'A'), -50)]

    def unknown_no_data(font):
        add_unknown(font)
        del font['kern'].kernTables[0].data

    bad_forms = (
        ('EXTRA ペア',
         lambda f: add_kern(f, {('EXTRA', 'A'): -50}),
         ('kern', "'EXTRA'")),
        ('glyph00003 ペア (存在しない gid)',
         lambda f: add_kern(f, {('glyph00003', 'A'): -50}),
         ('kern', "'glyph00003'")),
        ('glyph00002 ペア (別名へ化ける)',
         lambda f: add_kern(f, {('glyph00002', 'A'): -50}),
         ('kern', "'glyph00002'")),
        ('値 int16 範囲外',
         lambda f: add_kern(f, {('H', 'A'): 99999}),
         ('kern', 'int16')),
        ('値 bool',
         lambda f: add_kern(f, {('H', 'A'): True}),
         ('kern', 'int16')),
        ('ペア非文字列',
         lambda f: add_kern(f, {(1, 'A'): -50}),
         ('kern', 'グリフ名の対')),
        ('ペア要素数1',
         lambda f: add_kern(f, {('H',): -50}),
         ('kern', 'グリフ名の対')),
        ('coverage 256',
         lambda f: add_kern(f, {('H', 'A'): -50}, coverage=256),
         ('kern', 'coverage')),
        ('version 2',
         lambda f: add_kern(f, {('H', 'A'): -50}, version=2),
         ('kern', 'version=2')),
        ('version 1.0 + 非apple サブテーブル',
         lambda f: add_kern(f, {('H', 'A'): -50}, version=1.0),
         ('kern', 'apple=False')),
        ('version 0 + apple サブテーブル',
         lambda f: add_kern(f, {('H', 'A'): -50}, apple=True,
                            tuple_index=0),
         ('kern', 'apple=True')),
        ('kernTables None', kern_tables_none,
         ('kern', 'kernTables')),
        ('kernTable list', kern_table_list,
         ('kern', 'kernTable')),
        ('未知形式 data 無し', unknown_no_data,
         ('kern', 'data')),
    )
    for label, mutate, needles in bad_forms:
        for entry_label, entry in direct_entries:
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                expect_th070(
                    f'kern 不正 {label} 構築形 '
                    f'-> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    *needles)
    # apply_modify は部分変更前に止まり集合・順・ペアを変えない。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, lambda f: add_kern(f, {('EXTRA', 'A'): -50}))
        before_keys = set(font.keys())
        before_order = list(font.getGlyphOrder())
        before_pairs = dict(font['kern'].kernTables[0].kernTable)
        expect_th070('kern EXTRA ペア -> apply_modify TH070 '
                     '(部分変更なし確認用)',
                     lambda: mp.apply_modify(
                         font, mp.ModifyConfig(), mp.Payload(), plan),
                     'kern', "'EXTRA'")
        check('apply_modify 拒否でテーブル集合・グリフ順・'
              'kern ペア不変',
              set(font.keys()) == before_keys
              and list(font.getGlyphOrder()) == before_order
              and font['kern'].kernTables[0].kernTable
              == before_pairs)
    # reader が残る書き換え形も同一境界。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, lambda f: add_kern(f, {('EXTRA', 'A'): -50}),
            constructed=False)
        expect_th070('kern EXTRA ペア reader残存 '
                     '-> make_plan TH070',
                     lambda: mp.make_plan(font, mp.ModifyConfig(),
                                          mp.Payload()),
                     'kern', "'EXTRA'")
    # ソース・生成経路も同一境界。
    for entry_label, entry in (
            ('generate_payload',
             lambda font: gen.generate_payload(
                 font, mp.ModifyConfig(), gen.Program())),
            ('program_from_source',
             lambda font: srcmod.program_from_source(
                 font, GLYPH_SRC))):
        for label, mutate, needles in (bad_forms[0], bad_forms[3],
                                       bad_forms[9]):
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                expect_th070(
                    f'kern 不正 {label} 構築形 '
                    f'-> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    *needles)

    # --- 生 kern の構造・参照先不正はファイル入口で TH070 ---
    raw_bad = (
        ('gid99 ペア', kern_raw([(99, 2, -50)]), ('gid=(99, 2)',)),
        ('gid3=numGlyphs ペア', kern_raw([(3, 2, -50)]),
         ('gid=(3, 2)',)),
        ('重複ペア', kern_raw([(1, 2, -50), (1, 2, -99)]),
         ('重複',)),
        ('ペア切断', kern_raw([(1, 2, -50)])[:-3], ('収まらない',)),
        ('nPairs 宣言不一致',
         struct.pack('>HH', 0, 1)
         + struct.pack('>HHBB', 0, 20, 0, 1)
         + struct.pack('>HHHH', 5, 0, 0, 0)
         + struct.pack('>HHh', 1, 2, -50),
         ('収まらない',)),
        ('version 2', kern_raw([(1, 2, -50)], version=2),
         ('version 2',)),
        ('空テーブル', b'', ('ヘッダに満たない',)),
        ('nTables 宣言不一致',
         struct.pack('>HH', 0, 5) + kern_raw([(1, 2, -50)])[4:],
         ('切断',)),
    )
    for label, raw, needles in raw_bad:
        with tempfile.TemporaryDirectory() as td:
            path = build_raw_font(td, raw)
            expect_th070(f'生 kern 不正 {label} -> open_input TH070',
                         lambda path=path: mp.open_input(path),
                         'kern', *needles)
    with tempfile.TemporaryDirectory() as td:
        path = build_raw_font(td, kern_raw([(99, 2, -50)]))
        out = str(Path(td) / 'out.ttf')
        expect_th070('生 kern gid99 -> modify_file TH070',
                     lambda: mp.modify_file(
                         path, out, mp.ModifyConfig(), mp.Payload()),
                     'kern', 'gid=(99, 2)')
        check('modify_file 拒否で出力ファイルなし',
              not Path(out).exists())

    # --- 正常形・既存受理は維持 (直接全入口) ---
    def empty_kern(font):
        kern = newTable('kern')
        kern.version = 0
        kern.kernTables = []
        font['kern'] = kern

    normal_forms = (
        ('kern 無し', lambda f: None),
        ('Microsoft 形式 format 0',
         lambda f: add_kern(f, {('H', 'A'): -50})),
        ('coverage 予約ビット',
         lambda f: add_kern(f, {('H', 'A'): -50}, coverage=0xF1)),
        ('Apple 形式 format 0',
         lambda f: add_kern(f, {('H', 'A'): -50}, version=1.0,
                            apple=True, tuple_index=0)),
        ('Apple 形式 tupleIndex None',
         lambda f: add_kern(f, {('H', 'A'): -50}, version=1.0,
                            apple=True, tuple_index=None)),
        ('Apple 未知形式2 バイト保持',
         lambda f: add_unknown(f, version=1.0)),
        ('Microsoft 未知形式2 バイト保持',
         lambda f: add_unknown(f, version=0)),
        ('空 kernTables', empty_kern),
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

    # format 0 サブテーブルが無い kern への明示 kerning は
    # 黙って消えず、追加された format 0 へ反映される。
    for label, mutate in (
            ('未知形式のみ (Apple)', lambda f: add_unknown(f)),
            ('未知形式のみ (Microsoft)',
             lambda f: add_unknown(f, version=0)),
            ('空 kernTables', empty_kern)):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, mutate)
            payload = mp.Payload(kerning=[(1, 2, -50)])
            plan2 = mp.make_plan(font, mp.ModifyConfig(), payload)
            mp.apply_modify(font, mp.ModifyConfig(), payload, plan2)
            pairs = [getattr(sub, 'kernTable', {})
                     for sub in font['kern'].kernTables]
            check(f'明示 kerning {label} -> format 0 追加で反映',
                  any(p.get(('H', 'A')) == -50 for p in pairs))

    # --- 生 kern の正常形はファイル入口で受理・保持 ---
    raw_normal = (
        ('Microsoft 形式', kern_raw([(1, 2, -50)])),
        ('Apple 形式 format 0',
         kern_raw([(1, 2, -50)], apple=True)),
        ('Apple 未知形式2',
         struct.pack('>LL', 0x00010000, 1)
         + struct.pack('>LBBH', 16, 1, 2, 0) + b'12345678'),
        ('Microsoft 未知形式2',
         struct.pack('>HH', 0, 1)
         + struct.pack('>HHBB', 0, 14, 2, 1) + b'12345678'),
        ('単一 format 0 length 宣言ずれ',
         kern_raw([(1, 2, -50)], declared_length=6)),
        ('末尾バイト', kern_raw([(1, 2, -50)], trailing=b'\x00\x00')),
        ('ペア並び順逆', kern_raw([(2, 1, -40), (1, 2, -50)])),
    )
    for label, raw in raw_normal:
        with tempfile.TemporaryDirectory() as td:
            path = build_raw_font(td, raw)
            font = mp.open_input(path)
            check(f'生 kern 正常形 {label} -> open_input 受理・'
                  'kern 未実体化',
                  'kern' not in font.tables)
    with tempfile.TemporaryDirectory() as td:
        path = build_raw_font(td, kern_raw([(1, 2, -50)]))
        out = str(Path(td) / 'out.ttf')
        mp.modify_file(path, out, mp.ModifyConfig(), mp.Payload())
        font = TTFont(out, recalcBBoxes=False)
        check('生 kern 正常形 -> modify_file でペア保持',
              font['kern'].kernTables[0].kernTable
              == {('H', 'A'): -50})
    # lazy 入力は本判定で kern を実体化しない。
    with tempfile.TemporaryDirectory() as td:
        path = build_raw_font(td, kern_raw([(1, 2, -50)]))
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        mp._check_kern_table(font)
        check('lazy 未実体化 -> 本判定受理・kern 未実体化のまま',
              'kern' not in font.tables)

    # stub 形: 不正ペアは TH070、一致は受理、順未証明は委譲。
    def stub(pairs, order=('.notdef', 'H', 'A')):
        sub = SimpleNamespace(format=0, apple=False, coverage=1,
                              tupleIndex=None, kernTable=pairs)
        return SimpleNamespace(
            tables={'kern': SimpleNamespace(
                version=0, kernTables=[sub])},
            glyphOrder=list(order),
            getGlyphOrder=lambda: list(order))
    expect_th070('stub EXTRA ペア -> 本判定 TH070',
                 lambda: mp._check_kern_table(
                     stub({('EXTRA', 'A'): -50})),
                 'kern', "'EXTRA'")
    check('stub 正常ペア -> 本判定受理',
          mp._check_kern_table(stub({('H', 'A'): -50})) is None)
    check('stub 順未証明 -> 本判定は既存判定へ委譲 (受理)',
          mp._check_kern_table(SimpleNamespace(
              tables={'kern': SimpleNamespace(
                  version=0, kernTables=[])},
              getGlyphOrder=lambda: (_ for _ in ()).throw(
                  ValueError('no order')))) is None)
    # 輪郭抽出・CapHeight 参照の対象限定受理は維持する。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, lambda f: add_kern(f, {('EXTRA', 'A'): -50}))
        check('kern EXTRA ペア -> extract 受理 (既存境界)',
              gen.extract_outline(font, 1)[0] == RECT_H)
        check('kern EXTRA ペア -> cap_height_ref 受理 (既存境界)',
              gen.cap_height_ref(font) == 1400)
    # 既存構造診断が本判定より先に立つ (metrics 余分項目)。
    def metrics_and_kern_bad(font):
        font['hmtx'].metrics['EXTRA'] = (500, 0)
        add_kern(font, {('EXTRA', 'A'): -50})
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, metrics_and_kern_bad)
        expect_th070('metrics 余分項目 + kern 不正 -> make_plan は'
                     'metrics 診断が先',
                     lambda: mp.make_plan(font, mp.ModifyConfig(),
                                          mp.Payload()),
                     'hmtx.metrics', "'EXTRA'")

    # --- 実フォント (誤拒否なし。kern 持ち含む) ---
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
        has_kern = 'kern' in font
        mp._check_kern_table(font)
        check(f'{label} kern 本判定・plan_bases 受理',
              'kern' not in font.tables
              and mp.plan_bases(font, mp.ModifyConfig(), False)
              is not None,
              f"(kern={has_kern}, "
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
