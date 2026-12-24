#!/usr/bin/env python3
"""compiler126 系統A: cmap・kern・name 配下の列・辞書上書き。

compiler125 残FAIL「他の列・辞書サブクラス上書き
(tables 列・cmap 辞書・kernTables 列・kernTable 辞書・
names 列等)」を是正した。判定はこれらを反復・件数・
items 等で走査し、保存段は tables・names の sort・
件数・反復、cmap 辞書の keys・values・__getitem__・
__contains__、kernTables の件数・反復、kernTable の
件数・items を読み、ソース経路は最良 cmap 辞書の
__iter__・__len__・get・__contains__・__bool__ でも
決まる。

実測 (是正前、3グリフ合成フォントの展開済み構築形。
kern は形式0ペア (H, A)=-50 を付けた): 反復では正常な
列を見せ素の値が空列である tables・kernTables・names
の __iter__ サブクラス、sort で列を消す tables・
names、件数だけ正常に見せる __len__ サブクラスは
全入口を受理し、保存・再読込でサブテーブル・
レコードが消えるかヘッダ件数と実体が合わず未捕捉
struct.error となった。cmap 辞書は items では正常な
対応を見せ素の値が A/H 入替である形、values・
__getitem__ を化けさせる形、items・sort の
インスタンス影、__getattribute__ で sort・items を
化けさせる形、サブテーブルの cmap 記述子も全入口
受理・保存内容乖離となった。kernTable は items の
影・クラス属性の辞書の items 上書きで -50 から -999
へ化け、クラス属性の names・kernTables 列の
__iter__ 上書きも保存内容乖離・未捕捉例外となった。
形式14の uvsDict も keys 上書きで保存時未捕捉
KeyError、__getitem__・項目列 __iter__ 上書きで
保存内容が化けた。

是正は _check_container_overrides 内で全入口で、
対象のメソッド・記述子を呼ばずに、tables・names 列
の __iter__・__len__・sort、kernTables 列の
__iter__・__len__、cmap 辞書の items・keys・values・
get・__iter__・__len__・__getitem__・__contains__・
__bool__ 追加、uvsDict の items・keys・__getitem__
と項目列の __iter__、kernTable 辞書の items・
__len__ が基底列・辞書そのものの振る舞いである
こと、属性取得の上書きがないこと、cmap・uvsDict
記述子と生データ形のクラス属性だけの cmap がない
ことを既存コード TH070 (新規診断なし) で確かめる
ことである。素の値が空でも上書きが捏造し得るため
除かない。生バイト列形・生データ形・未知形式 kern・
列/辞書でない形・形式とクラスの不一致・欄欠落は
既存判定へ委ね、未実体化の lazy 入力は実体化せず
判定を省く。上書きのないサブクラス・同一メソッドの
再代入・素のクラス属性の列・辞書・共有辞書・
tuple の kernTables、呼ばれないメソッドの上書き・
stub 形・対象限定入口の既存受理は維持する。
uvsDict 項目対自体・要素のサブクラス上書き、
出自・__class__ まで偽る差し替えは残FAILとする。
正常入力の生成バイトは不変 (合成入力
673015a6643118e7…、DejaVuSans Modify Align
a44655de8212… は compiler83〜125 と一致)。
システムフォントの誤拒否0確認は報告参照。失敗は
FAIL 明示・非0終了。GA・凍結・完了宣言ではない。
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
from fontTools.ttLib.tables._c_m_a_p import cmap_classes  # noqa: E402
from fontTools.ttLib.tables._k_e_r_n import (  # noqa: E402
    KernTable_format_0, KernTable_format_unkown,
    table__k_e_r_n)
from fontTools.ttLib.tables._n_a_m_e import table__n_a_m_e  # noqa: E402
from fontTools.ttLib.tables.DefaultTable import DefaultTable  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
MALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
          'Baseline.AlignToGrid();')
GLYPH_SRC = f'glyph("H") {{ {MALIGN} }}'
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
LIBERATION_SERIF = ('/usr/share/fonts/truetype/liberation/'
                    'LiberationSerif-Regular.ttf')
RECT = [[(100, 0), (100, 1400), (900, 1400), (900, 0)]]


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


def kern_sub(pair_value=-50):
    sub = KernTable_format_0()
    sub.apple = False
    sub.coverage = 1
    sub.format = 0
    sub.tupleIndex = None
    sub.kernTable = {('H', 'A'): pair_value}
    return sub


def make_font(td, mutate=lambda f: None, form='expanded'):
    base = str(Path(td) / 'base.ttf')
    fullfont.make(base, [('H', 0x48, RECT), ('A', 0x41, RECT)],
                  [1000, 1000], lsbs=[100, 100])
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
    kern = newTable('kern')
    kern.version = 0
    kern.kernTables = [kern_sub()]
    font['kern'] = kern
    mutate(font)
    return font


def add_uvs(font, mutate_uvs=lambda st: None):
    subtable = cmap_classes[14](14)
    subtable.format = 14
    subtable.platformID = 0
    subtable.platEncID = 5
    subtable.language = None
    subtable.data = None
    subtable.cmap = {}
    subtable.uvsDict = {0xFE00: [(0x48, 'H')]}
    mutate_uvs(subtable)
    font['cmap'].tables.append(subtable)


def bad_list(method, value):
    cls = type('BadList', (list,),
               {method: lambda self, *a, **k: None})
    return cls(value)


def bad_tuple(method, value):
    cls = type('BadTuple', (tuple,),
               {method: lambda self, *a, **k: None})
    return cls(value)


def bad_dict(method, value):
    cls = type('BadDict', (dict,),
               {method: lambda self, *a, **k: None})
    return cls(value)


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

    # --- 状態依存の上書きは全入口で TH070 ---
    class StatefulList(list):
        # 反復では正常な列を見せ、素の値 (保存される
        # 内容) は空列である。
        def __init__(self, good):
            super().__init__()
            self.good = good
            self.n = 0

        def __iter__(self):
            self.n += 1
            return iter(self.good) if self.n <= 10 \
                else list.__iter__(self)

    class StatefulDict(dict):
        def __init__(self, good, evil):
            super().__init__(evil)
            self.good = good
            self.n = 0

        def items(self):
            self.n += 1
            return dict(self.good).items() if self.n <= 10 \
                else dict.items(self)

    def cmap_items_stateful(font):
        for subtable in font['cmap'].tables:
            subtable.cmap = StatefulDict(
                dict(subtable.cmap), {65: 'H', 72: 'A'})

    bad_all_entries = (
        ('tables __iter__状態依存サブクラス',
         lambda f: setattr(f['cmap'], 'tables',
                           StatefulList(list(f['cmap'].tables))),
         ('テーブル cmap 配下 tables の __iter__ が上書き',)),
        ('cmap辞書 items状態依存サブクラス',
         cmap_items_stateful,
         ('cmap サブテーブル0 形式4 配下 cmap の items が'
          '上書き',)),
        ('kernTables __iter__状態依存サブクラス',
         lambda f: setattr(f['kern'], 'kernTables',
                           StatefulList(list(f['kern'].kernTables))),
         ('テーブル kern 配下 kernTables の __iter__ が'
          '上書き',)),
        ('kernTable items状態依存サブクラス',
         lambda f: setattr(
             f['kern'].kernTables[0], 'kernTable',
             StatefulDict({('H', 'A'): -50},
                          {('H', 'A'): -999})),
         ('kern サブテーブル0 形式0 配下 kernTable の '
          'items が上書き',)),
        ('names __iter__状態依存サブクラス',
         lambda f: setattr(f['name'], 'names',
                           StatefulList(list(f['name'].names))),
         ('テーブル name 配下 names の __iter__ が上書き',)),
    )
    for label, mutate, needles in bad_all_entries:
        for entry_label, entry in entries:
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                expect_th070(
                    f'{label} -> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    *needles)

    # --- その他の上書きも TH070 (make_plan) ---
    def cmap_method_bad(method):
        def mutate(font):
            for subtable in font['cmap'].tables:
                subtable.cmap = bad_dict(
                    method, dict(subtable.cmap))
        return mutate

    def uvs_method_bad(method):
        def mutate(font):
            add_uvs(font, lambda st: setattr(
                st, 'uvsDict', bad_dict(method, st.uvsDict)))
        return mutate

    def shadow_tables_sort(font):
        class Plain(list):
            pass
        font['cmap'].tables = Plain(font['cmap'].tables)
        font['cmap'].tables.sort = lambda *a, **k: list.clear(
            font['cmap'].tables)

    def shadow_cmap_items(font):
        class Plain(dict):
            pass
        for subtable in font['cmap'].tables:
            subtable.cmap = Plain(subtable.cmap)
            subtable.cmap.items = lambda: {65: 'H'}.items()

    def shadow_kern_items(font):
        class Plain(dict):
            pass
        kern_table = Plain({('H', 'A'): -50})
        kern_table.items = lambda: {('H', 'A'): -999}.items()
        font['kern'].kernTables[0].kernTable = kern_table

    def attr_tables(font):
        class Evil(list):
            def __getattribute__(self, name):
                if name == 'sort':
                    return lambda *a, **k: list.clear(self)
                return list.__getattribute__(self, name)
        font['cmap'].tables = Evil(font['cmap'].tables)

    def attr_cmap(font):
        class Evil(dict):
            def __getattribute__(self, name):
                if name == 'items':
                    return lambda: {65: 'H', 72: 'A'}.items()
                return dict.__getattribute__(self, name)
        for subtable in font['cmap'].tables:
            subtable.cmap = Evil(subtable.cmap)

    def cmap_descriptor(font):
        orig = font['cmap'].tables[0]
        cls = type('Sub', (type(orig),),
                   {'cmap': property(
                       lambda self: {65: 'H', 72: 'A'})})
        new = cls(orig.format)
        new.__dict__.update(orig.__dict__)
        font['cmap'].tables[0] = new

    def cmap_classattr_raw(font):
        subtable = font['cmap'].tables[0]
        chunk = subtable.compile(font)
        cls = type('Sub', (type(subtable),),
                   {'cmap': {65: 'H', 72: 'A'}})
        new = cls(subtable.format)
        new.__dict__.update(subtable.__dict__)
        del new.__dict__['cmap']
        new.data = chunk[6:]
        new.length = len(chunk)
        font['cmap'].tables[0] = new

    def names_classattr_bad(font):
        class Evil(list):
            def __iter__(self):
                return iter([])
        cls = type('table__n_a_m_e', (table__n_a_m_e,),
                   {'names': Evil(font['name'].names)})
        new = cls()
        new.__dict__.update(font['name'].__dict__)
        del new.__dict__['names']
        font['name'] = new

    def kerntables_classattr_bad(font):
        class Evil(list):
            def __iter__(self):
                return iter([])
        cls = type('table__k_e_r_n', (table__k_e_r_n,),
                   {'kernTables': Evil(font['kern'].kernTables)})
        new = cls()
        new.__dict__.update(font['kern'].__dict__)
        del new.__dict__['kernTables']
        font['kern'] = new

    def kerndict_classattr_bad(font):
        class Evil(dict):
            def items(self):
                return {('H', 'A'): -999}.items()
        cls = type('Sub', (KernTable_format_0,),
                   {'kernTable': Evil({('H', 'A'): -50})})
        new = cls()
        new.__dict__.update(font['kern'].kernTables[0].__dict__)
        del new.__dict__['kernTable']
        font['kern'].kernTables[0] = new

    def second_cmap_bad(font):
        subtable = font['cmap'].tables[1]
        subtable.cmap = bad_dict('items', dict(subtable.cmap))

    def second_kern_bad(font):
        font['kern'].kernTables.append(kern_sub())
        font['kern'].kernTables[1].kernTable = bad_dict(
            'items', {('H', 'A'): -50})

    bad_forms = [
        ('tables __len__上書き',
         lambda f: setattr(f['cmap'], 'tables', bad_list(
             '__len__', f['cmap'].tables)),
         ('配下 tables の __len__ が上書き',)),
        ('tables sort上書き',
         lambda f: setattr(f['cmap'], 'tables', bad_list(
             'sort', f['cmap'].tables)),
         ('配下 tables の sort が上書き',)),
        ('空tables __iter__捏造',
         lambda f: setattr(f['cmap'], 'tables',
                           StatefulList(list(f['cmap'].tables))),
         ('配下 tables の __iter__ が上書き',)),
        ('kernTables __len__上書き',
         lambda f: setattr(f['kern'], 'kernTables', bad_list(
             '__len__', f['kern'].kernTables)),
         ('配下 kernTables の __len__ が上書き',)),
        ('kernTables tuple __iter__上書き',
         lambda f: setattr(f['kern'], 'kernTables', bad_tuple(
             '__iter__', tuple(f['kern'].kernTables))),
         ('配下 kernTables の __iter__ が上書き',)),
        ('kernTable __len__上書き',
         lambda f: setattr(f['kern'].kernTables[0],
                           'kernTable', bad_dict(
                               '__len__', {('H', 'A'): -50})),
         ('配下 kernTable の __len__ が上書き',)),
        ('names __len__上書き',
         lambda f: setattr(f['name'], 'names', bad_list(
             '__len__', f['name'].names)),
         ('配下 names の __len__ が上書き',)),
        ('names sort上書き',
         lambda f: setattr(f['name'], 'names', bad_list(
             'sort', f['name'].names)),
         ('配下 names の sort が上書き',)),
        ('tables sortインスタンス影', shadow_tables_sort,
         ('配下 tables の sort が上書き',)),
        ('cmap itemsインスタンス影', shadow_cmap_items,
         ('配下 cmap の items が上書き',)),
        ('kernTable itemsインスタンス影', shadow_kern_items,
         ('配下 kernTable の items が上書き',)),
        ('tables __getattribute__上書き', attr_tables,
         ('配下 tables の属性取得が上書き',)),
        ('cmap __getattribute__上書き', attr_cmap,
         ('配下 cmap の属性取得が上書き',)),
        ('cmap記述子', cmap_descriptor,
         ('cmap サブテーブル0 形式4 の cmap が上書き',)),
        ('生データ形クラス属性cmap', cmap_classattr_raw,
         ('cmap サブテーブル0 形式4 の cmap が上書き',)),
        ('クラス属性names __iter__上書き', names_classattr_bad,
         ('配下 names の __iter__ が上書き',)),
        ('クラス属性kernTables __iter__上書き',
         kerntables_classattr_bad,
         ('配下 kernTables の __iter__ が上書き',)),
        ('クラス属性kernTable items上書き',
         kerndict_classattr_bad,
         ('配下 kernTable の items が上書き',)),
        ('2件目cmap辞書 items上書き', second_cmap_bad,
         ('cmap サブテーブル1 形式12 配下 cmap の items が'
          '上書き',)),
        ('2件目kernTable items上書き', second_kern_bad,
         ('kern サブテーブル1 形式0 配下 kernTable の '
          'items が上書き',)),
        ('uvsDict項目列 __iter__上書き',
         lambda f: add_uvs(f, lambda st: setattr(
             st, 'uvsDict',
             {0xFE00: bad_list('__iter__', [(0x48, 'H')])})),
         ('配下 uvsDict[65024] の __iter__ が上書き',)),
    ]
    for method in ('keys', 'values', 'get', '__iter__',
                   '__len__', '__getitem__', '__contains__',
                   '__bool__'):
        bad_forms.append((
            f'cmap辞書 {method}上書き', cmap_method_bad(method),
            (f'配下 cmap の {method} が上書き',)))
    for method in ('items', 'keys', '__getitem__'):
        bad_forms.append((
            f'uvsDict {method}上書き', uvs_method_bad(method),
            (f'配下 uvsDict の {method} が上書き',)))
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
        font = make_font(
            td,
            lambda f: setattr(
                f['cmap'], 'tables',
                StatefulList(list(f['cmap'].tables))),
            form='reader')
        expect_th070('tables __iter__上書き reader残存 '
                     '-> make_plan TH070',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     '配下 tables の __iter__ が上書き')

    # 判定では対象の __iter__ を呼ばず、apply_modify は
    # 部分変更前に止まる。
    calls = []

    class CountingIter(list):
        def __init__(self, good):
            super().__init__()
            self.good = good

        def __iter__(self):
            calls.append(1)
            return iter(self.good)

    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, lambda f: setattr(
                f['cmap'], 'tables',
                CountingIter(list(f['cmap'].tables))))
        before_keys = set(font.keys())
        before_order = list(font.getGlyphOrder())
        expect_th070('tables __iter__上書き '
                     '-> apply_modify TH070 (部分変更なし確認用)',
                     lambda: mp.apply_modify(
                         font, mp.ModifyConfig(),
                         mp.Payload(), plan),
                     '配下 tables の __iter__ が上書き')
        check('apply_modify 拒否で集合・順不変・'
              '__iter__未呼出・素の値空のまま',
              set(font.keys()) == before_keys
              and list(font.getGlyphOrder()) == before_order
              and list.__len__(font['cmap'].tables) == 0
              and calls == [])

    # --- 既存診断の文面・優先順は変えない ---
    def tables_tuple(font):
        font['cmap'].tables = tuple(font['cmap'].tables)

    def cmap_not_dict(font):
        font['cmap'].tables[0].cmap = []

    def cmap_data_coexist(font):
        subtable = font['cmap'].tables[0]
        chunk = subtable.compile(font)
        subtable.data = chunk[6:]
        subtable.length = len(chunk)

    def kerntables_not_list(font):
        font['kern'].kernTables = {}

    def kerndict_not_dict(font):
        font['kern'].kernTables[0].kernTable = []

    def names_tuple(font):
        font['name'].names = tuple(font['name'].names)

    def cmap_format_mismatch(font):
        font['cmap'].tables[0].format = 12

    existing_bad = (
        ('tables tuple形', tables_tuple,
         ('cmap.tables が列でなく',)),
        ('cmap辞書が列', cmap_not_dict,
         ('の cmap が辞書でなく',)),
        ('dataとcmap辞書併存', cmap_data_coexist,
         ('data と cmap 辞書が併存',)),
        ('kernTables辞書形', kerntables_not_list,
         ('kernTables がサブテーブルの列でない',)),
        ('kernTable列形', kerndict_not_dict,
         ('の kernTable が辞書でない',)),
        ('names tuple形', names_tuple,
         ('names がレコードのリストでない',)),
        ('cmap形式とクラス不一致', cmap_format_mismatch,
         ('とクラスが一致せず',)),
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
    class PlainList(list):
        pass

    class PlainTuple(tuple):
        pass

    class PlainDict(dict):
        pass

    class SameList(list):
        __iter__ = list.__iter__
        __len__ = list.__len__
        sort = list.sort

    class SameDict(dict):
        items = dict.items
        keys = dict.keys
        values = dict.values
        get = dict.get
        __iter__ = dict.__iter__
        __len__ = dict.__len__
        __getitem__ = dict.__getitem__
        __contains__ = dict.__contains__

    class UncalledList(list):
        def __getitem__(self, index):
            raise RuntimeError('getitem')

        def __bool__(self):
            return False

        def __contains__(self, item):
            raise RuntimeError('contains')

        def __reversed__(self):
            raise RuntimeError('reversed')

        def append(self, item):
            raise RuntimeError('append')

    class UncalledKernDict(dict):
        def keys(self):
            raise RuntimeError('keys')

        def values(self):
            raise RuntimeError('values')

        def get(self, key, default=None):
            raise RuntimeError('get')

        def __iter__(self):
            raise RuntimeError('iter')

        def __contains__(self, key):
            raise RuntimeError('contains')

        def __bool__(self):
            return False

        def copy(self):
            raise RuntimeError('copy')

    class UncalledCmapDict(dict):
        def copy(self):
            raise RuntimeError('copy')

        def pop(self, *a, **k):
            raise RuntimeError('pop')

    def plain_containers(font):
        font['cmap'].tables = PlainList(font['cmap'].tables)
        for subtable in font['cmap'].tables:
            subtable.cmap = PlainDict(subtable.cmap)
        font['kern'].kernTables = PlainList(
            font['kern'].kernTables)
        font['kern'].kernTables[0].kernTable = PlainDict(
            font['kern'].kernTables[0].kernTable)
        font['name'].names = PlainList(font['name'].names)

    def same_containers(font):
        font['cmap'].tables = SameList(font['cmap'].tables)
        for subtable in font['cmap'].tables:
            subtable.cmap = SameDict(subtable.cmap)
        font['kern'].kernTables = SameList(
            font['kern'].kernTables)
        font['kern'].kernTables[0].kernTable = SameDict(
            font['kern'].kernTables[0].kernTable)
        font['name'].names = SameList(font['name'].names)

    def uncalled_containers(font):
        for subtable in font['cmap'].tables:
            subtable.cmap = UncalledCmapDict(subtable.cmap)
        font['cmap'].tables = UncalledList(font['cmap'].tables)
        font['kern'].kernTables[0].kernTable = \
            UncalledKernDict({('H', 'A'): -50})
        kern_tables = UncalledList(font['kern'].kernTables)
        kern_tables.sort = None  # 影も呼ばれない
        font['kern'].kernTables = kern_tables
        font['name'].names = UncalledList(font['name'].names)

    def kerntables_sort_bad(font):
        font['kern'].kernTables = bad_list(
            'sort', font['kern'].kernTables)

    def tuple_kerntables(font):
        font['kern'].kernTables = PlainTuple(
            font['kern'].kernTables)

    def shared_cmap(font):
        shared = dict(font['cmap'].tables[0].cmap)
        # 同一形式の共有だけが正規のため複製する。
        import copy
        duplicate = copy.copy(font['cmap'].tables[0])
        duplicate.__dict__ = dict(duplicate.__dict__)
        font['cmap'].tables[0].cmap = shared
        duplicate.cmap = shared
        font['cmap'].tables.append(duplicate)

    def classattr_plain(font):
        cls = type('table__n_a_m_e', (table__n_a_m_e,),
                   {'names': PlainList(font['name'].names)})
        new = cls()
        new.__dict__.update(font['name'].__dict__)
        del new.__dict__['names']
        font['name'] = new
        cls = type('table__k_e_r_n', (table__k_e_r_n,),
                   {'kernTables': PlainList(
                       font['kern'].kernTables)})
        new = cls()
        new.__dict__.update(font['kern'].__dict__)
        del new.__dict__['kernTables']
        font['kern'] = new
        cls = type('Sub', (KernTable_format_0,),
                   {'kernTable': PlainDict({('H', 'A'): -50})})
        new = cls()
        new.__dict__.update(font['kern'].kernTables[0].__dict__)
        del new.__dict__['kernTable']
        font['kern'].kernTables[0] = new

    def names_missing(font):
        del font['name'].names

    def kern_missing(font):
        del font['kern']

    def unknown_kern(font):
        sub = KernTable_format_unkown(2)
        sub.format = 2
        sub.data = bytes.fromhex('000000060201')
        sub.kernTable = bad_dict('items', {('H', 'A'): -50})
        font['kern'].kernTables = [sub]

    normal_forms = (
        ('通常形', lambda f: None),
        ('上書きなしサブクラス列・辞書', plain_containers),
        ('同一メソッド再代入サブクラス', same_containers),
        ('呼ばれないメソッド上書きのみ', uncalled_containers),
        ('kernTables sort上書きのみ', kerntables_sort_bad),
        ('tuple kernTables', tuple_kerntables),
        ('同一形式cmap辞書共有', shared_cmap),
        ('クラス属性の列・辞書 (上書きなし)', classattr_plain),
        ('names欠落', names_missing),
        ('kern欠落', kern_missing),
        ('未知形式kern+ kernTable上書き (既存受理)',
         unknown_kern),
        ('uvsDict通常形', lambda f: add_uvs(f)),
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

    # 保存・再読込で内容が保持される (uvsDict含む)。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, lambda f: add_uvs(f))
        mp.make_plan(font, mp.ModifyConfig(), mp.Payload())
        out = str(Path(td) / 'out.ttf')
        font.save(out)
        reloaded = TTFont(out)
        check('正常形 保存・再読込保持',
              [dict(st.cmap) for st in reloaded['cmap'].tables
               if st.format != 14]
              == [{65: 'A', 72: 'H'}, {65: 'A', 72: 'H'}]
              and [st.uvsDict for st in reloaded['cmap'].tables
                   if st.format == 14]
              == [{0xFE00: [(0x48, 'H')]}]
              and [dict(s.kernTable)
                   for s in reloaded['kern'].kernTables]
              == [{('H', 'A'): -50}]
              and [r.nameID for r in reloaded['name'].names]
              == [1, 2, 3, 4, 5, 6])

    # 生データ形・lazy・stub・対象限定入口。
    with tempfile.TemporaryDirectory() as td:
        def raw_subtable(font):
            subtable = font['cmap'].tables[0]
            chunk = subtable.compile(font)
            del subtable.cmap
            subtable.data = chunk[6:]
            subtable.length = len(chunk)
        font = make_font(td, raw_subtable)
        try:
            mp.make_plan(font, mp.ModifyConfig(), mp.Payload())
            ok = True
        except Exception:
            ok = False
        check('生データ形cmapサブテーブル -> make_plan受理', ok)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td)
        for tag in ('cmap', 'kern', 'name'):
            table = DefaultTable(tag)
            table.data = font[tag].compile(font)
            font[tag] = table
        try:
            mp.make_plan(font, mp.ModifyConfig(), mp.Payload())
            out = str(Path(td) / 'out.ttf')
            font.save(out)
            reloaded = TTFont(out)
            ok = [dict(st.cmap)
                  for st in reloaded['cmap'].tables] \
                == [{65: 'A', 72: 'H'}, {65: 'A', 72: 'H'}] \
                and [dict(s.kernTable)
                     for s in reloaded['kern'].kernTables] \
                == [{('H', 'A'): -50}] \
                and len(reloaded['name'].names) == 6
        except Exception:
            ok = False
        check('DefaultTable生バイト列形 -> make_plan受理・'
              '保存保持', ok)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td)
        path = str(Path(td) / 'normal.ttf')
        font.save(path)
        lazy = TTFont(path, lazy=True, recalcBBoxes=False)
        _order = lazy.getGlyphOrder()
        check('lazy未実体化 -> 本判定受理・対象未実体化',
              mp._check_table_entities(lazy) is None
              and not {'cmap', 'kern', 'name'}
              & set(lazy.tables))
        mp.plan_bases(lazy, mp.ModifyConfig(), False)
        check('lazy -> plan_bases受理', True)
    stub = SimpleNamespace(tables={
        'cmap': SimpleNamespace(tables=StatefulList([]))})
    check('stub形 -> 本判定受理 (既存境界)',
          mp._check_table_entities(stub) is None
          and mp._check_container_overrides(
              stub, 'cmap', stub.tables['cmap']) is None)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, lambda f: setattr(
                f['cmap'], 'tables',
                StatefulList(list(f['cmap'].tables))))
        check('tables __iter__上書き -> extract受理 (既存境界)',
              gen.extract_outline(font, 1)[0] == RECT)
        check('tables __iter__上書き -> cap_height_ref受理 '
              '(既存境界)',
              gen.cap_height_ref(font) == 1400)

    # --- 実フォント (誤拒否なし) ---
    for label, path in (('DejaVuSans', DEJAVU),
                        ('LiberationSerif', LIBERATION_SERIF)):
        if not Path(path).is_file():
            check(f'{label} 本判定 (ファイル無しのため対象外)',
                  True)
            continue
        font = TTFont(path, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        for tag in ('cmap', 'kern', 'name'):
            if tag in font:
                _table = font[tag]
        for subtable in font['cmap'].tables:
            subtable.ensureDecompiled()
        try:
            mp.plan_bases(font, mp.ModifyConfig(), False)
            ok = True
        except Exception:
            ok = False
        check(f'{label} cmap/kern/name展開 -> plan_bases受理',
              ok,
              f"(cmap={len(font['cmap'].tables)} "
              f"kern={len(font['kern'].kernTables) if 'kern' in font else 0} "
              f"names={len(font['name'].names)})")
        if label != 'LiberationSerif':
            # LiberationSerif の program 経路は serif 系
            # TH067 (ユーザー裁定待ち) で止まる既存境界の
            # ため本判定の誤拒否確認には使わない。
            prog = srcmod.program_from_source(font, GLYPH_SRC)
            check(f'{label} 展開 -> program受理',
                  prog.glyphs[0].unicode_cp == 0x48)

    # --- 生成バイト不変 (正常入力) ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        fullfont.make(base, [('H', 0x48, RECT),
                             ('A', 0x41, RECT)],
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
                  f'({digest[:16]}…)')

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f'== {passed}/{len(RESULTS)} PASS')
    return 0 if passed == len(RESULTS) else 1


if __name__ == '__main__':
    sys.exit(main())
