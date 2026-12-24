#!/usr/bin/env python3
"""compiler119 系統A: kern サブテーブルの compile 上書き。

compiler112〜118 残FAIL「cmap 以外のテーブル内部部品の
compile 上書き」のうち、保持テーブル kern のサブテーブル
を是正した。

実測 (是正前、3グリフ合成フォントの展開済み構築形):
形式0サブテーブルの compile インスタンス影 (別ペア値を
返す)・compile を上書きするサブクラス・compile を持つ
duck 構築形は plan_bases・make_plan・apply_modify・
generate_payload・program_from_source の全入口を受理し、
判定で走査した kernTable と保存内容が乖離した (保存・
再読込で値が -50 から -999 へ化ける、ペアが消える)。
戻り値が str・例外を投げる compile 影と compile を
持たない duck 構築形も全入口受理・保存時未捕捉例外と
なった。未知形式サブテーブルの compile 影・duck 形、
形式と正規クラスが対応しない配置 (形式0クラスに
format=2 と data、未知形式クラスに format=0 と
kernTable) も全入口受理・保存時未捕捉例外となった。

是正は _check_kern_subtable_compile を新設し、
_check_table_entities 内で kern テーブル compile 判定の
直後に全入口で、対象の compile を呼ばずに、形式と正規
クラス (形式0は KernTable_format_0、未知形式は
KernTable_format_unkown) の一致、属性取得の上書き
なし、compile が正規クラスのもの (同一オブジェクト・
出自一致) であること、compile と判定が読む欄のクラス
記述子がないことを既存コード TH070 (新規診断なし) で
確かめることである。本判定を迂回する kern テーブル
自体の version・kernTables 記述子も同じ文面で止める。
未実体化の lazy 入力は kern を実体化せず判定を省く。
DefaultTable 生バイト列形・上書きのないサブクラス・
同一関数のクラス再代入・tuple の kernTables・stub 形・
対象限定入口の既存受理は維持する。判定・保存経路で
呼ばれないメソッド (decompile・toXML・fromXML) の
上書き、kernTables 列・kernTable 辞書のサブクラス
上書き、GSUB 配下等の他の内部部品、出自まで偽る
差し替えは残FAILとする。正常入力の生成バイトは不変
(合成入力 673015a6643118e7…、DejaVuSans Modify Align
a44655de8212… は compiler83〜118 と一致)。システム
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
    KernTable_format_0, KernTable_format_unkown, table__k_e_r_n)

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


def make_font(td, mutate=lambda f: None, form='expanded'):
    base = str(Path(td) / 'base.ttf')
    fullfont.make(base, [('H', 0x48, RECT_H),
                         ('A', 0x41, RECT_A)],
                  [1000, 1000], lsbs=[100, 200])
    if form == 'lazy':
        font = TTFont(base, lazy=True, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        mutate(font)
        return font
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


def format0_sub(pairs=None, apple=False, cls=KernTable_format_0):
    sub = cls(apple)
    sub.coverage = 1
    sub.tupleIndex = 0 if apple else None
    sub.kernTable = dict(pairs or {('H', 'A'): -50})
    return sub


def unknown_sub(version=0, cls=KernTable_format_unkown):
    sub = cls(2)
    if version == 1.0:
        sub.data = struct.pack('>LBBH', 8, 1, 2, 0)
    else:
        sub.data = struct.pack('>HHBB', 0, 6, 2, 1)
    return sub


def add_kern(font, subs=None, version=0, kern_cls=None):
    kern = kern_cls('kern') if kern_cls is not None else newTable('kern')
    kern.version = version
    kern.kernTables = list(subs) if subs is not None \
        else [format0_sub(apple=(version == 1.0))]
    font['kern'] = kern
    return kern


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

    # --- compile 上書き・構築形は全入口で TH070 ---
    def shadow_other(font):
        sub = format0_sub()
        alt = format0_sub({('H', 'A'): -999})
        sub.compile = lambda tt: alt.compile(tt)
        add_kern(font, [sub])

    class BadCompile(KernTable_format_0):
        def compile(self, ttFont):
            return b'\x00' * 20

    def duck_compile(font):
        add_kern(font, [SimpleNamespace(
            format=0, apple=False, coverage=1, tupleIndex=None,
            kernTable={('H', 'A'): -50},
            compile=lambda tt: b'\x00' * 20)])

    def unknown_shadow(font):
        sub = unknown_sub()
        sub.compile = lambda tt: b'\x00' * 6
        add_kern(font, [sub])

    def mismatch_format2(font):
        sub = KernTable_format_0(False)
        sub.format = 2
        sub.data = struct.pack('>HHBB', 0, 6, 2, 1)
        add_kern(font, [sub])

    bad_all_entries = (
        ('compile影 (別ペア値)', shadow_other,
         ('kern サブテーブル0 形式0 の compile が上書き',)),
        ('compile上書きサブクラス',
         lambda f: add_kern(f, [format0_sub(cls=BadCompile)]),
         ('kern サブテーブル0 形式0 の compile が上書き',)),
        ('duck構築形 (compileあり)', duck_compile,
         ('kern サブテーブル0 形式0 の実体が対応する',)),
        ('未知形式compile影', unknown_shadow,
         ('kern サブテーブル0 形式2 の compile が上書き',)),
        ('形式0クラスにformat=2', mismatch_format2,
         ('kern サブテーブル0 形式2 の実体が対応する',)),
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
        sub = format0_sub()
        sub.compile = lambda tt: (_ for _ in ()).throw(
            RuntimeError('boom'))
        add_kern(font, [sub])

    def shadow_str(font):
        sub = format0_sub()
        sub.compile = lambda tt: 'x'
        add_kern(font, [sub])

    class BadUnknown(KernTable_format_unkown):
        def compile(self, ttFont):
            return b'\x00' * 6

    def mismatch_format0(font):
        sub = KernTable_format_unkown(0)
        sub.apple = False
        sub.coverage = 1
        sub.tupleIndex = None
        sub.kernTable = {('H', 'A'): -50}
        add_kern(font, [sub])

    def second_bad(font):
        sub = unknown_sub()
        sub.compile = lambda tt: b'\x00' * 6
        add_kern(font, [format0_sub(), sub])

    class GetAttrSub(KernTable_format_0):
        def __getattribute__(self, name):
            return object.__getattribute__(self, name)

    class GetattrSub(KernTable_format_0):
        def __getattr__(self, name):
            raise AttributeError(name)

    class FormatProp(KernTable_format_0):
        format = property(lambda self: 0)

    class KernTableProp(KernTable_format_0):
        kernTable = property(
            lambda self: {('H', 'A'): -50})

    class CoverageProp(KernTable_format_0):
        coverage = property(lambda self: 1)

    class DataProp(KernTable_format_unkown):
        data = property(
            lambda self: struct.pack('>HHBB', 0, 6, 2, 1))

    def kern_table_prop_sub(cls):
        sub = cls(False)
        sub.coverage = 1
        sub.tupleIndex = None
        return sub

    def coverage_prop_sub(cls):
        sub = cls(False)
        sub.tupleIndex = None
        sub.kernTable = {('H', 'A'): -50}
        return sub

    def data_prop_sub(cls):
        return cls(2)

    class Forged(KernTable_format_0):
        def compile(self, ttFont):
            return b'\x00' * 20

    Forged.compile.__module__ = KernTable_format_0.__module__
    Forged.compile.__qualname__ = 'KernTable_format_0.compile'

    def kern_tables_prop(font):
        sub = format0_sub()
        sub.compile = lambda tt: b'\x00' * 20

        class KernTablesProp(table__k_e_r_n):
            kernTables = property(lambda self: [sub])

        kern = KernTablesProp('kern')
        kern.version = 0
        font['kern'] = kern

    def version_prop(font):
        class VersionProp(table__k_e_r_n):
            version = property(lambda self: 0)

        kern = VersionProp('kern')
        kern.kernTables = [format0_sub()]
        font['kern'] = kern

    def class_list_bad(font):
        sub = format0_sub()
        sub.compile = lambda tt: b'\x00' * 20

        class ClassList(table__k_e_r_n):
            kernTables = [sub]

        kern = ClassList('kern')
        kern.version = 0
        font['kern'] = kern

    bad_forms = (
        ('compile影 (例外)', shadow_raise,
         ('compile が上書き',)),
        ('compile影 (str)', shadow_str,
         ('compile が上書き',)),
        ('duck構築形 (compileなし)',
         lambda f: add_kern(f, [SimpleNamespace(
             format=0, apple=False, coverage=1,
             tupleIndex=None,
             kernTable={('H', 'A'): -50})]),
         ('実体が対応する',)),
        ('未知形式duck構築形',
         lambda f: add_kern(f, [SimpleNamespace(
             format=2,
             data=struct.pack('>HHBB', 0, 6, 2, 1),
             compile=lambda tt: b'\x00' * 6)]),
         ('形式2 の実体が対応する',)),
        ('未知形式compile上書きサブクラス',
         lambda f: add_kern(
             f, [unknown_sub(cls=BadUnknown)]),
         ('形式2 の compile が上書き',)),
        ('未知形式クラスにformat=0', mismatch_format0,
         ('形式0 の実体が対応する',)),
        ('2件目サブテーブルcompile影', second_bad,
         ('kern サブテーブル1 形式2 の compile が上書き',)),
        ('__getattribute__上書き',
         lambda f: add_kern(
             f, [format0_sub(cls=GetAttrSub)]),
         ('属性取得が上書き',)),
        ('__getattr__上書き',
         lambda f: add_kern(
             f, [format0_sub(cls=GetattrSub)]),
         ('属性取得が上書き',)),
        ('formatプロパティ',
         lambda f: add_kern(
             f, [format0_sub(cls=FormatProp)]),
         ('kern サブテーブル0 の format が上書き',)),
        ('kernTableプロパティ',
         lambda f: add_kern(
             f, [kern_table_prop_sub(KernTableProp)]),
         ('kernTable が上書き',)),
        ('coverageプロパティ',
         lambda f: add_kern(
             f, [coverage_prop_sub(CoverageProp)]),
         ('coverage が上書き',)),
        ('dataプロパティ (未知形式)',
         lambda f: add_kern(f, [data_prop_sub(DataProp)]),
         ('形式2 の data が上書き',)),
        ('出自偽装compileサブクラス',
         lambda f: add_kern(f, [format0_sub(cls=Forged)]),
         ('compile が上書き',)),
        ('kernTablesプロパティ (迂回)', kern_tables_prop,
         ('テーブル kern の kernTables が上書き',)),
        ('versionプロパティ',
         version_prop,
         ('テーブル kern の version が上書き',)),
        ('クラス属性kernTables内のcompile影', class_list_bad,
         ('compile が上書き',)),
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
        font = make_font(td, shadow_other, form='reader')
        expect_th070('compile影 reader残存 -> make_plan TH070',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'compile が上書き')

    # 正規クラス自体への差し替え (出自不一致) も止める。
    # 合成フォント生成自体が compile を使うため生成後に差し替える。
    for label, cls, mutate in (
            ('KernTable_format_0', KernTable_format_0,
             lambda f: add_kern(f)),
            ('KernTable_format_unkown', KernTable_format_unkown,
             lambda f: add_kern(f, [unknown_sub()]))):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, mutate)
            original = vars(cls)['compile']
            cls.compile = lambda self, tt: b'\x00' * 20
            try:
                expect_th070(
                    f'{label}.compile差し替え -> make_plan TH070',
                    lambda: mp.make_plan(
                        font, mp.ModifyConfig(), mp.Payload()),
                    'compile が上書き')
            finally:
                cls.compile = original

    # 判定では対象の compile を呼ばず、apply_modify は
    # 部分変更前に止まる。
    calls = []

    def counting_shadow(font):
        sub = format0_sub()

        def compile_shadow(tt):
            calls.append(tt)
            return b'\x00' * 20

        sub.compile = compile_shadow
        add_kern(font, [sub])

    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, counting_shadow)
        before_keys = set(font.keys())
        before_order = list(font.getGlyphOrder())
        before_pairs = dict(
            font['kern'].kernTables[0].kernTable)
        expect_th070('compile影 -> apply_modify TH070 '
                     '(部分変更なし確認用)',
                     lambda: mp.apply_modify(
                         font, mp.ModifyConfig(),
                         mp.Payload(), plan),
                     'compile が上書き')
        check('apply_modify 拒否で集合・順・ペア不変・'
              'compile未呼出',
              set(font.keys()) == before_keys
              and list(font.getGlyphOrder()) == before_order
              and font['kern'].kernTables[0].kernTable
              == before_pairs
              and calls == [])

    # --- 既存 kern 構造診断の文面・優先順は変えない ---
    existing_bad = (
        ('EXTRA ペア',
         lambda f: add_kern(
             f, [format0_sub({('EXTRA', 'A'): -50})]),
         ('kern', "'EXTRA'")),
        ('kernTables None',
         lambda f: add_kern(f).__setattr__('kernTables', None),
         ('kern', 'kernTables')),
        ('format文字列',
         lambda f: add_kern(f, [SimpleNamespace(
             format='x', apple=False, coverage=1,
             tupleIndex=None,
             kernTable={('H', 'A'): -50})]),
         ('kern', 'format=')),
        ('formatなしduck',
         lambda f: add_kern(f, [SimpleNamespace(
             apple=False, coverage=1, tupleIndex=None,
             kernTable={('H', 'A'): -50})]),
         ('kern', 'format がない')),
        ('サブテーブルがint',
         lambda f: add_kern(f, [42]),
         ('kern', 'format がない')),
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
    class GoodSub(KernTable_format_0):
        pass

    class SameCompile(KernTable_format_0):
        compile = KernTable_format_0.compile

    class KernSub(table__k_e_r_n):
        pass

    def decompile_shadow(font):
        sub = format0_sub()
        sub.decompile = lambda data, tt: None
        sub.toXML = lambda *a, **k: None
        sub.fromXML = lambda *a, **k: None
        add_kern(font, [sub])

    def tuple_tables(font):
        kern = add_kern(font)
        kern.kernTables = tuple(kern.kernTables)

    def class_list_good(font):
        class ClassList(table__k_e_r_n):
            kernTables = [format0_sub()]

        kern = ClassList('kern')
        kern.version = 0
        font['kern'] = kern

    normal_forms = (
        ('kern無し', lambda f: None),
        ('Microsoft形式0', lambda f: add_kern(f)),
        ('Apple形式0',
         lambda f: add_kern(f, version=1.0)),
        ('Microsoft未知形式2',
         lambda f: add_kern(f, [unknown_sub()])),
        ('Apple未知形式2',
         lambda f: add_kern(
             f, [unknown_sub(version=1.0)], version=1.0)),
        ('空kernTables', lambda f: add_kern(f, [])),
        ('tuple kernTables', tuple_tables),
        ('上書きなしサブクラス',
         lambda f: add_kern(f, [format0_sub(cls=GoodSub)])),
        ('同一関数compile再代入',
         lambda f: add_kern(
             f, [format0_sub(cls=SameCompile)])),
        ('kernテーブル上書きなしサブクラス',
         lambda f: add_kern(f, kern_cls=KernSub)),
        ('クラス属性kernTables (正常)', class_list_good),
        ('decompile/toXML/fromXML影のみ', decompile_shadow),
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

    # 明示 kerning は正常 kern へ従来どおり反映される。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, lambda f: add_kern(f))
        payload = mp.Payload(kerning=[(1, 2, -80)])
        plan2 = mp.make_plan(font, mp.ModifyConfig(), payload)
        mp.apply_modify(font, mp.ModifyConfig(), payload, plan2)
        check('明示kerning -> 正常kernへ反映',
              font['kern'].kernTables[0].kernTable
              == {('H', 'A'): -80})

    # 生バイト列形・lazy・stub・対象限定入口は維持する。
    def raw_kern(font):
        table = DefaultTable('kern')
        table.data = struct.pack(
            '>HH', 0, 1) + struct.pack(
                '>HHBBHHHHHHh', 0, 20, 0, 1,
                1, 0, 0, 0, 1, 2, -50)
        font['kern'] = table

    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, raw_kern)
        try:
            mp.make_plan(font, mp.ModifyConfig(), mp.Payload())
            out = str(Path(td) / 'out.ttf')
            font.save(out)
            reloaded = TTFont(out)
            ok = reloaded['kern'].kernTables[0].kernTable \
                == {('H', 'A'): -50}
        except Exception:
            ok = False
        check('生バイト列形kern -> make_plan受理・保存保持', ok)
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        fullfont.make(base, [('H', 0x48, RECT_H),
                             ('A', 0x41, RECT_A)],
                      [1000, 1000], lsbs=[100, 200])
        font = TTFont(base, recalcBBoxes=False)
        add_kern(font)
        path = str(Path(td) / 'kern.ttf')
        font.save(path)
        lazy = TTFont(path, lazy=True, recalcBBoxes=False)
        _order = lazy.getGlyphOrder()
        mp.plan_bases(lazy, mp.ModifyConfig(), False)
        check('lazy未実体化 -> plan_bases受理・kern未実体化',
              'kern' not in lazy.tables)
    stub = SimpleNamespace(
        tables={'kern': SimpleNamespace(
            version=0,
            kernTables=[SimpleNamespace(
                format=0, apple=False, coverage=1,
                tupleIndex=None,
                kernTable={('H', 'A'): -50},
                compile=lambda tt: b'\x00' * 20)])},
        glyphOrder=['.notdef', 'H', 'A'],
        getGlyphOrder=lambda: ['.notdef', 'H', 'A'])
    check('stub形 -> 本判定受理 (既存境界)',
          mp._check_table_entities(stub) is None
          and mp._check_kern_table(stub) is None)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, shadow_other)
        check('compile影 -> extract受理 (既存境界)',
              gen.extract_outline(font, 1)[0] == RECT_H)
        check('compile影 -> cap_height_ref受理 (既存境界)',
              gen.cap_height_ref(font) == 1400)

    # --- 実フォント (kern持ち含む、誤拒否なし) ---
    for label, path in (('DejaVuSans', DEJAVU),
                        ('LiberationSerif', LIBERATION_SERIF),
                        ('DejaVuSansMono', DEJAVU_MONO)):
        if not Path(path).is_file():
            check(f'{label} 本判定 (ファイル無しのため対象外)',
                  True)
            continue
        font = TTFont(path, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        has_kern = 'kern' in font
        if has_kern:
            _kern = font['kern']
        try:
            mp.plan_bases(font, mp.ModifyConfig(), False)
            ok = True
        except Exception:
            ok = False
        check(f'{label} kern実体化 -> plan_bases受理',
              ok, f'(kern={has_kern})')
        if label != 'LiberationSerif':
            # LiberationSerif の program 経路は serif 系
            # TH067 (ユーザー裁定待ち) で止まる既存境界のため
            # 本判定の誤拒否確認には使わない。
            prog = srcmod.program_from_source(
                font, f'glyph("H") {{ {MALIGN} }}')
            check(f'{label} kern実体化 -> program受理',
                  prog.glyphs[0].unicode_cp == 0x48)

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


if __name__ == '__main__':
    raise SystemExit(main())
