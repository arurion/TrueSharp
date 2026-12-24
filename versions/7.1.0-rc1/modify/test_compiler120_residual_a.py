#!/usr/bin/env python3
"""compiler120 系統A: name レコードの toBytes 等の上書き。

compiler112〜119 残FAIL「cmap・kern 以外のテーブル内部
部品の compile 上書き」のうち、保持テーブル name の
レコード (NameRecord) を是正した。name テーブル compile
は names を整列 (__lt__、内部で toBytes) し、各レコードの
toBytes (内部で getEncoding) の戻り値を文字列実体として
書き、ID 欄と offset/length は sstruct.pack がレコードの
__dict__ から直接読む。

実測 (是正前、3グリフ合成フォントの展開済み構築形):
bytes 文字列レコードの toBytes インスタンス影 (別文字列
を返す)・toBytes を上書きするサブクラス・toBytes を持つ
duck 構築形は plan_bases・make_plan・apply_modify・
generate_payload・program_from_source の全入口を受理し、
判定で走査した string と保存内容が乖離した (保存・再読込
で Hello が EVIL へ化ける)。例外を投げる影と toBytes を
持たない duck 構築形、__lt__ 上書きサブクラス (例外・
逆順整列)、getEncoding 影・上書き、ID 欄のクラス属性・
プロパティ (保存時未捕捉 KeyError)、offset/length
プロパティ (保存時未捕捉 AttributeError)、__dict__
サブクラス (platformID が化ける)、状態依存の names
プロパティも全入口受理・保存内容乖離か保存時未捕捉例外
となった。str 文字列では判定自体が対象の toBytes を
呼んでいた。

是正は _check_name_record_compile を新設し、
_check_table_entities 内で name テーブル compile 判定の
直後に全入口で、対象のメソッド・記述子を呼ばずに、実体
が NameRecord であること (欄の形が読める duck 形だけを
止め、形不正は既存 name 診断へ委ねる)、属性取得の上書き
と辞書差し替えがないこと、toBytes・getEncoding・__lt__
が正規クラスのもの (同一オブジェクト・出自一致) である
こと、compile と判定が読む欄のクラス記述子と ID 欄の
クラス属性だけの形がないことを既存コード TH070 (新規
診断なし) で確かめることである。本判定を迂回する name
テーブル自体の names・format 記述子も同じ文面で止める。
判定側の文字列長測定も対象の toBytes を呼ばず正規の
符号化規則で直接測る形へ改めた。未実体化の lazy 入力は
name を実体化せず判定を省く。DefaultTable 生バイト列形・
names 欠落・上書きのないサブクラス・同一関数のクラス
再代入・クラス属性の names 列・string・stub 形・対象
限定入口の既存受理は維持する。判定・保存経路で呼ばれ
ないメソッド (toUnicode・toStr・isUnicode・toXML・
fromXML・__eq__ 等) の上書き、names 列のサブクラス
上書き、GSUB 配下等の他の内部部品、出自まで偽る
差し替えは残FAILとする。正常入力の生成バイトは不変
(合成入力 673015a6643118e7…、DejaVuSans Modify Align
a44655de8212… は compiler83〜119 と一致)。システム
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
from fontTools.ttLib.tables._n_a_m_e import (  # noqa: E402
    NameRecord, table__n_a_m_e)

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


def rec(string=b'Hello', cls=NameRecord, nameID=1):
    record = cls()
    record.platformID = 3
    record.platEncID = 1
    record.langID = 0x409
    record.nameID = nameID
    record.string = string
    return record


def add_name(font, records):
    table = newTable('name')
    table.names = list(records)
    font['name'] = table
    return table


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
    def shadow_other(font):
        record = rec()
        record.toBytes = lambda errors='strict': \
            'EVIL'.encode('utf-16-be')
        add_name(font, [record])

    class BadToBytes(NameRecord):
        def toBytes(self, errors='strict'):
            return 'EVIL'.encode('utf-16-be')

    def duck_tobytes(font):
        add_name(font, [SimpleNamespace(
            platformID=3, platEncID=1, langID=0x409, nameID=1,
            string=b'Hello',
            toBytes=lambda errors='strict': b'EVIL')])

    class BadLt(NameRecord):
        def __lt__(self, other):
            raise RuntimeError('lt')

    def names_prop(font):
        good = [rec()]
        evil = [rec(b'EVIL', nameID=9)]
        state = {'n': 0}

        class NamesProp(table__n_a_m_e):
            @property
            def names(self):
                state['n'] += 1
                return good if state['n'] <= 1 else evil

        font['name'] = NamesProp('name')

    bad_all_entries = (
        ('toBytes影 (別文字列)', shadow_other,
         ('name レコード0 の toBytes が上書き',)),
        ('toBytes上書きサブクラス',
         lambda f: add_name(f, [rec(cls=BadToBytes)]),
         ('name レコード0 の toBytes が上書き',)),
        ('duck構築形 (toBytesあり)', duck_tobytes,
         ('name レコード0 の実体が対応する',)),
        ('__lt__上書きサブクラス',
         lambda f: add_name(f, [rec(nameID=2, cls=BadLt),
                                rec(nameID=1, cls=BadLt)]),
         ('name レコード0 の __lt__ が上書き',)),
        ('namesプロパティ (迂回)', names_prop,
         ('テーブル name の names が上書き',)),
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
        record = rec()
        record.toBytes = lambda errors='strict': \
            (_ for _ in ()).throw(RuntimeError('boom'))
        add_name(font, [record])

    class BadEncoding(NameRecord):
        def getEncoding(self, default='ascii'):
            return 'utf-8'

    def encoding_shadow(font):
        record = rec('Hello')
        record.getEncoding = lambda default='ascii': 'utf-8'
        add_name(font, [record])

    def lt_shadow(font):
        record = rec()
        record.__lt__ = lambda other: False
        add_name(font, [record])

    class RevLt(NameRecord):
        def __lt__(self, other):
            return (self.nameID,) > (other.nameID,)

    def second_bad(font):
        record = rec(b'World', nameID=2)
        record.toBytes = lambda errors='strict': b'EVIL'
        add_name(font, [rec(), record])

    class GetAttrRecord(NameRecord):
        def __getattribute__(self, name):
            return object.__getattribute__(self, name)

    class GetattrRecord(NameRecord):
        def __getattr__(self, name):
            raise AttributeError(name)

    class StringProp(NameRecord):
        string = property(lambda self: b'Hello')

    def string_prop(font):
        record = StringProp()
        record.platformID = 3
        record.platEncID = 1
        record.langID = 0x409
        record.nameID = 1
        add_name(font, [record])

    class PlatformProp(NameRecord):
        platformID = property(lambda self: 3)

    def platform_prop(font):
        record = PlatformProp()
        record.platEncID = 1
        record.langID = 0x409
        record.nameID = 1
        record.string = b'Hello'
        add_name(font, [record])

    class ClassFields(NameRecord):
        platformID = 3
        platEncID = 1
        langID = 0x409
        nameID = 1
        string = b'Hello'

    class OffsetProp(NameRecord):
        offset = property(lambda self: 0)

    class LengthProp(NameRecord):
        length = property(lambda self: 5)

    def format_prop(font):
        class FormatProp(table__n_a_m_e):
            format = property(lambda self: 0)

        table = FormatProp('name')
        table.names = [rec()]
        font['name'] = table

    def class_names_bad(font):
        record = rec()
        record.toBytes = lambda errors='strict': b'EVIL'

        class ClassNames(table__n_a_m_e):
            names = [record]

        font['name'] = ClassNames('name')

    class EvilDict(dict):
        def __getitem__(self, key):
            if key == 'platformID':
                return 1
            return dict.__getitem__(self, key)

    def dict_subclass(font):
        record = rec()
        record.__dict__ = EvilDict(record.__dict__)
        add_name(font, [record])

    class Forged(NameRecord):
        def toBytes(self, errors='strict'):
            return b'EVIL'

    Forged.toBytes.__module__ = NameRecord.__module__
    Forged.toBytes.__qualname__ = 'NameRecord.toBytes'

    class DuckClass:
        platformID = 3
        platEncID = 1
        langID = 0x409
        nameID = 1
        string = b'Hello'

        def toBytes(self, errors='strict'):
            return b'EVIL'

    bad_forms = (
        ('toBytes影 (例外)', shadow_raise,
         ('toBytes が上書き',)),
        ('duck構築形 (toBytesなし)',
         lambda f: add_name(f, [SimpleNamespace(
             platformID=3, platEncID=1, langID=0x409,
             nameID=1, string=b'Hello')]),
         ('実体が対応する',)),
        ('duckクラス属性構築形',
         lambda f: add_name(f, [DuckClass()]),
         ('実体が対応する',)),
        ('getEncoding影 (str)', encoding_shadow,
         ('getEncoding が上書き',)),
        ('getEncoding上書きサブクラス (bytes)',
         lambda f: add_name(f, [rec(cls=BadEncoding)]),
         ('getEncoding が上書き',)),
        ('__lt__インスタンス影', lt_shadow,
         ('__lt__ が上書き',)),
        ('__lt__逆順サブクラス',
         lambda f: add_name(f, [rec(nameID=1, cls=RevLt),
                                rec(b'World', nameID=2,
                                    cls=RevLt)]),
         ('__lt__ が上書き',)),
        ('2件目レコードtoBytes影', second_bad,
         ('name レコード1 の toBytes が上書き',)),
        ('__getattribute__上書き',
         lambda f: add_name(f, [rec(cls=GetAttrRecord)]),
         ('属性取得が上書き',)),
        ('__getattr__上書き',
         lambda f: add_name(f, [rec(cls=GetattrRecord)]),
         ('属性取得が上書き',)),
        ('stringプロパティ', string_prop,
         ('name レコード0 の string が上書き',)),
        ('platformIDプロパティ', platform_prop,
         ('platformID が上書き',)),
        ('ID欄クラス属性のみ',
         lambda f: add_name(f, [ClassFields()]),
         ('platformID が上書き',)),
        ('offsetプロパティ',
         lambda f: add_name(f, [rec(cls=OffsetProp)]),
         ('offset が上書き',)),
        ('lengthプロパティ',
         lambda f: add_name(f, [rec(cls=LengthProp)]),
         ('length が上書き',)),
        ('formatプロパティ', format_prop,
         ('テーブル name の format が上書き',)),
        ('クラス属性names内のtoBytes影', class_names_bad,
         ('toBytes が上書き',)),
        ('__dict__サブクラス', dict_subclass,
         ('実体が対応する',)),
        ('出自偽装toBytesサブクラス',
         lambda f: add_name(f, [rec(cls=Forged)]),
         ('toBytes が上書き',)),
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
        expect_th070('toBytes影 reader残存 -> make_plan TH070',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'toBytes が上書き')

    # 正規クラス自体への差し替え (出自不一致) も止める。
    # 合成フォント生成自体が toBytes 等を使うため生成後に
    # 差し替える。
    for method in ('toBytes', 'getEncoding', '__lt__'):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(
                td, lambda f: add_name(f, [rec()]))
            original = vars(NameRecord)[method]
            setattr(NameRecord, method,
                    lambda self, *a, **k: b'EVIL')
            try:
                expect_th070(
                    f'NameRecord.{method}差し替え '
                    '-> make_plan TH070',
                    lambda: mp.make_plan(
                        font, mp.ModifyConfig(), mp.Payload()),
                    f'{method} が上書き')
            finally:
                setattr(NameRecord, method, original)

    # 判定では対象の toBytes を呼ばず、apply_modify は
    # 部分変更前に止まる (str 文字列でも呼ばない)。
    calls = []

    def counting_shadow(font):
        record = rec('Hello')

        def to_bytes(errors='strict'):
            calls.append(errors)
            return b'EVIL'

        record.toBytes = to_bytes
        add_name(font, [record])

    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, counting_shadow)
        before_keys = set(font.keys())
        before_order = list(font.getGlyphOrder())
        before_string = font['name'].names[0].string
        expect_th070('toBytes影 (str) -> apply_modify TH070 '
                     '(部分変更なし確認用)',
                     lambda: mp.apply_modify(
                         font, mp.ModifyConfig(),
                         mp.Payload(), plan),
                     'toBytes が上書き')
        check('apply_modify 拒否で集合・順・文字列不変・'
              'toBytes未呼出',
              set(font.keys()) == before_keys
              and list(font.getGlyphOrder()) == before_order
              and font['name'].names[0].string == before_string
              and calls == [])

    # --- 既存 name 構造診断の文面・優先順は変えない ---
    def platform_bad(font):
        record = rec()
        record.platformID = 70000
        add_name(font, [record])

    def names_none(font):
        table = add_name(font, [rec()])
        table.names = None

    def names_tuple(font):
        table = add_name(font, [rec()])
        table.names = tuple(table.names)

    def string_int(font):
        record = rec()
        record.string = 123
        add_name(font, [record])

    def format_one(font):
        table = add_name(font, [rec()])
        table.format = 1

    existing_bad = (
        ('platformID 70000', platform_bad,
         ('name', 'platformID=70000')),
        ('names None', names_none, ('name', 'names')),
        ('names tuple', names_tuple, ('name', 'names')),
        ('レコード None',
         lambda f: add_name(f, [None]),
         ('name', 'platformID')),
        ('string int', string_int, ('name', 'string=123')),
        ('format 属性 1', format_one, ('name', 'format=1')),
        ('duck platformID 70000 (委ねる)',
         lambda f: add_name(f, [SimpleNamespace(
             platformID=70000, platEncID=1, langID=0x409,
             nameID=1, string=b'Hello')]),
         ('name', 'platformID=70000')),
        ('duck 欄欠落 (委ねる)',
         lambda f: add_name(f, [SimpleNamespace(
             platformID=3, string=b'Hello')]),
         ('name', 'platEncID')),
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
    class GoodRecord(NameRecord):
        pass

    class SameToBytes(NameRecord):
        toBytes = NameRecord.toBytes

    class NameSub(table__n_a_m_e):
        pass

    def uncalled_shadow(font):
        record = rec()
        record.toUnicode = lambda errors='strict': 'EVIL'
        record.toStr = record.toUnicode
        record.isUnicode = lambda: False
        record.toXML = lambda *a, **k: None
        record.fromXML = lambda *a, **k: None
        add_name(font, [record])

    class BadEq(NameRecord):
        def __eq__(self, other):
            raise RuntimeError('eq')

        __hash__ = object.__hash__

    def names_missing(font):
        table = newTable('name')
        font['name'] = table

    def class_names_good(font):
        class ClassNames(table__n_a_m_e):
            names = [rec()]

        font['name'] = ClassNames('name')

    class ClassString(NameRecord):
        string = b'Hello'

    def class_string(font):
        record = ClassString()
        record.platformID = 3
        record.platEncID = 1
        record.langID = 0x409
        record.nameID = 1
        add_name(font, [record])

    class PlainPlatform(NameRecord):
        platformID = 1

    normal_forms = (
        ('name無し', lambda f: f.__delitem__('name')),
        ('通常レコード (bytes)',
         lambda f: add_name(f, [rec()])),
        ('string 文字列',
         lambda f: add_name(f, [rec('Hello')])),
        ('string bytearray',
         lambda f: add_name(f, [rec(bytearray(b'Hello'))])),
        ('names欠落 (空)', names_missing),
        ('names空リスト', lambda f: add_name(f, [])),
        ('重複レコード',
         lambda f: add_name(f, [rec(), rec()])),
        ('並び順逆',
         lambda f: add_name(f, [rec(nameID=2),
                                rec(b'World', nameID=1)])),
        ('上書きなしサブクラス',
         lambda f: add_name(f, [rec(cls=GoodRecord)])),
        ('同一関数toBytes再代入',
         lambda f: add_name(f, [rec(cls=SameToBytes)])),
        ('nameテーブル上書きなしサブクラス',
         lambda f: f.__setitem__(
             'name', NameSub('name')) or f['name'].__setattr__(
                 'names', [rec()])),
        ('クラス属性names (正常)', class_names_good),
        ('クラス属性stringのみ', class_string),
        ('plainクラスplatformID+辞書値',
         lambda f: add_name(f, [rec(cls=PlainPlatform)])),
        ('toUnicode等影のみ', uncalled_shadow),
        ('__eq__上書きのみ',
         lambda f: add_name(f, [rec(cls=BadEq),
                                rec(b'World', nameID=2,
                                    cls=BadEq)])),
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

    # 生バイト列形・lazy・stub・対象限定入口は維持する。
    def raw_name(font):
        table = DefaultTable('name')
        table.data = struct.pack(
            '>HHH', 0, 1, 18) + struct.pack(
                '>HHHHHH', 3, 1, 0x409, 1, 5, 0) + b'Hello'
        font['name'] = table

    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, raw_name)
        try:
            mp.make_plan(font, mp.ModifyConfig(), mp.Payload())
            out = str(Path(td) / 'out.ttf')
            font.save(out)
            reloaded = TTFont(out)
            ok = reloaded['name'].names[0].string == b'Hello'
        except Exception:
            ok = False
        check('生バイト列形name -> make_plan受理・保存保持', ok)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, lambda f: add_name(f, [rec()]))
        path = str(Path(td) / 'name.ttf')
        font.save(path)
        lazy = TTFont(path, lazy=True, recalcBBoxes=False)
        _order = lazy.getGlyphOrder()
        mp.plan_bases(lazy, mp.ModifyConfig(), False)
        check('lazy未実体化 -> plan_bases受理・name未実体化',
              'name' not in lazy.tables)
    stub_calls = []
    stub = SimpleNamespace(
        tables={'name': SimpleNamespace(names=[
            SimpleNamespace(
                platformID=3, platEncID=1, langID=0x409,
                nameID=1, string='Hello',
                toBytes=lambda errors='strict':
                    stub_calls.append(errors) or b'EVIL')])})
    check('stub形 -> 本判定・name判定受理・toBytes未呼出 '
          '(既存境界)',
          mp._check_table_entities(stub) is None
          and mp._check_name_table(stub) is None
          and stub_calls == [])
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, shadow_other)
        check('toBytes影 -> extract受理 (既存境界)',
              gen.extract_outline(font, 1)[0] == RECT_H)
        check('toBytes影 -> cap_height_ref受理 (既存境界)',
              gen.cap_height_ref(font) == 1400)

    # --- 実フォント (name持ち、誤拒否なし) ---
    for label, path in (('DejaVuSans', DEJAVU),
                        ('LiberationSerif', LIBERATION_SERIF),
                        ('DejaVuSansMono', DEJAVU_MONO)):
        if not Path(path).is_file():
            check(f'{label} 本判定 (ファイル無しのため対象外)',
                  True)
            continue
        font = TTFont(path, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        records = font['name'].names if 'name' in font else []
        try:
            mp.plan_bases(font, mp.ModifyConfig(), False)
            ok = True
        except Exception:
            ok = False
        check(f'{label} name実体化 -> plan_bases受理', ok,
              f'(records={len(records)})')
        if label != 'LiberationSerif':
            # LiberationSerif の program 経路は serif 系
            # TH067 (ユーザー裁定待ち) で止まる既存境界のため
            # 本判定の誤拒否確認には使わない。
            prog = srcmod.program_from_source(
                font, f'glyph("H") {{ {MALIGN} }}')
            check(f'{label} name実体化 -> program受理',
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
