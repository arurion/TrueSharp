#!/usr/bin/env python3
"""compiler123 系統D: 単純グリフ endPts/flags 列の上書き。

compiler122 残FAIL「GSUB 配下・endPts/flags 列等の内部
部品 compile 上書き」のうち、系統A (GSUB 配下担当) と
重ならない単純グリフの endPtsOfContours・flags 列を
是正した。グリフ compile は compileCoordinates 経由で
endPts を反復して書き flags を compileDeltasGreedy で
反復し、判定は両列の件数・反復・添字を走査する。

実測 (是正前、単純グリフ H を持つ3グリフ合成フォントの
展開済み構築形): 状態依存の __iter__ を持つ endPts・
flags 列サブクラスと状態依存の endPts・flags 記述子は
全入口を受理し、判定で走査した endPts=[3]・
flags=[1,1,1,1] と保存内容が乖離した (保存・再読込で
endPts=[1] へ化けて座標が壊れる／flags が全て
off-curve へ化ける形を確認)。__getitem__・__len__・
__bool__ の上書き、flags 要素の __or__ 上書きも受理
され保存内容が乖離した。あわせて座標列判定が endPts
列サブクラスを「読めない形」として委ね、座標列判定
自体が迂回される形もあった。

是正は _check_glyph_contour_sequences_compile を新設し、
_check_glyph_compile 内で全入口で、対象のメソッド・
記述子を呼ばずに、グリフ自体の endPtsOfContours・
flags 記述子がないこと、列サブクラスの __iter__・
__getitem__・__len__ が基底列 (list・tuple・array・
bytes・bytearray) のもの (同一オブジェクト) で
__bool__ の追加がないこと、list・tuple 要素の int
サブクラスが判定・保存の呼ぶ演算を上書きしていない
ことを既存コード TH070 (新規診断なし) で確かめる
ことである。座標列判定の点数読みも基底クラスの素の
値で行う。生データ形・複合・輪郭数0・var複合・欠落・
列でない形・要素の形不正は既存判定へ委ね、未実体化の
lazy 入力は glyf を実体化せず判定を省く。上書きのない
列サブクラス・同一メソッドの再代入・素のクラス属性の
列・tuple・array 形の endPts、bytes・list・tuple・
array 形の flags、上書きのない int サブクラス要素、
呼ばれないメソッドの上書きと列へのインスタンス影・
stub 形・対象限定入口の既存受理は維持する。GSUB 配下
等の他の内部部品、components 列・transform 列等の他
の列サブクラス、出自・__class__ まで偽る差し替えは
残FAILとする。正常入力の生成バイトは不変 (合成入力
673015a6643118e7…、DejaVuSans Modify Align
a44655de8212… は compiler83〜122 と一致)。
システムフォントの誤拒否0確認は報告参照。失敗は FAIL
明示・非0終了。GA・凍結・完了宣言ではない。
"""
from __future__ import annotations

import hashlib
import sys
import tempfile
from array import array
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import fullfont  # noqa: E402
import generate as gen  # noqa: E402
import modify_proto as mp  # noqa: E402
import source as srcmod  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402
from fontTools.ttLib.tables._g_l_y_f import (  # noqa: E402
    Glyph, GlyphComponent, GlyphCoordinates)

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


def make_font(td, mutate=lambda f, g: None, form='expanded'):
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
    mutate(font, font['glyf']['H'])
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

    # --- 上書き・記述子は全入口で TH070 ---
    class StatefulEnds(list):
        def __init__(self):
            super().__init__([3])
            self.n = 0

        def __iter__(self):
            self.n += 1
            return iter([3] if self.n <= 8 else [1])

    class StatefulFlags(bytearray):
        def __init__(self):
            super().__init__([1, 1, 1, 1])
            self.n = 0

        def __iter__(self):
            self.n += 1
            return iter([1, 1, 1, 1] if self.n <= 8
                        else [0, 0, 0, 0])

    def field_prop(field, good, evil):
        def mutate(font, glyph):
            state = {'n': 0}

            class FieldProp(Glyph):
                pass

            def getter(self):
                state['n'] += 1
                return good if state['n'] <= 8 else evil

            setattr(FieldProp, field, property(getter))
            bad_glyph = FieldProp()
            bad_glyph.__dict__.update(
                {k: v for k, v in glyph.__dict__.items()
                 if k != field})
            font['glyf']['H'] = bad_glyph

        return mutate

    class EvilOrInt(int):
        def __or__(self, other):
            return 0

        __ror__ = __or__

    bad_all_entries = (
        ('endPts __iter__状態依存サブクラス',
         lambda f, g: setattr(g, 'endPtsOfContours',
                              StatefulEnds()),
         ("endPtsOfContours の __iter__ が上書き",)),
        ('flags __iter__状態依存サブクラス',
         lambda f, g: setattr(g, 'flags', StatefulFlags()),
         ("flags の __iter__ が上書き",)),
        ('endPtsプロパティ (迂回)',
         field_prop('endPtsOfContours', [3], [1]),
         ("グリフ 'H' の endPtsOfContours が上書き",)),
        ('flagsプロパティ (迂回)',
         field_prop('flags', bytearray([1, 1, 1, 1]),
                    bytearray([0, 0, 0, 0])),
         ("グリフ 'H' の flags が上書き",)),
        ('flags要素 __or__上書き',
         lambda f, g: setattr(
             g, 'flags', [EvilOrInt(1)] * 4),
         ("flags の要素が上書き",)),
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
    def subclass_seq(base, values, method):
        cls = type('BadSeq', (base,),
                   {method: lambda self, *a, **k: None})

        def mutate(font, glyph):
            field = ('endPtsOfContours'
                     if values == [3] else 'flags')
            if base is array:
                value = cls('H' if values == [3] else 'B',
                            values)
            elif base in (bytes, bytearray):
                value = cls(bytes(values))
            else:
                value = cls(values)
            setattr(glyph, field, value)

        return mutate

    class EvilIndexInt(int):
        def __index__(self):
            return 1

    class EvilAddInt(int):
        def __add__(self, other):
            return 1

        __radd__ = __add__

    class EvilEqInt(int):
        def __eq__(self, other):
            return True

        __hash__ = int.__hash__

    class EvilAndInt(int):
        def __and__(self, other):
            return 0

        __rand__ = __and__

    def class_ends_bad(font, glyph):
        class BadEnds(list):
            def __iter__(self):
                return iter([1])

        class ClassEnds(Glyph):
            endPtsOfContours = BadEnds([3])

        bad_glyph = ClassEnds()
        bad_glyph.__dict__.update(
            {k: v for k, v in glyph.__dict__.items()
             if k != 'endPtsOfContours'})
        font['glyf']['H'] = bad_glyph

    def second_glyph_bad(font, glyph):
        font['glyf']['A'].flags = StatefulFlags()

    def plain_ends_copy_shadow(font, glyph):
        class PlainEnds(list):
            pass

        glyph.endPtsOfContours = PlainEnds([3])
        glyph.coordinates.copy = (
            lambda: GlyphCoordinates(
                [(999, 0), (999, 1400), (1799, 1400),
                 (1799, 0)]))

    bad_forms = (
        ('endPts __getitem__上書き',
         subclass_seq(list, [3], '__getitem__'),
         ('endPtsOfContours の __getitem__ が上書き',)),
        ('endPts __len__上書き',
         subclass_seq(list, [3], '__len__'),
         ('endPtsOfContours の __len__ が上書き',)),
        ('endPts __bool__追加',
         subclass_seq(list, [3], '__bool__'),
         ('endPtsOfContours の __bool__ が上書き',)),
        ('flags list __getitem__上書き',
         subclass_seq(list, [1, 1, 1, 1], '__getitem__'),
         ('flags の __getitem__ が上書き',)),
        ('flags tuple __iter__上書き',
         subclass_seq(tuple, [1, 1, 1, 1], '__iter__'),
         ('flags の __iter__ が上書き',)),
        ('flags bytes __iter__上書き',
         subclass_seq(bytes, [1, 1, 1, 1], '__iter__'),
         ('flags の __iter__ が上書き',)),
        ('flags __bool__追加',
         subclass_seq(bytearray, [1, 1, 1, 1], '__bool__'),
         ('flags の __bool__ が上書き',)),
        ('endPts array __iter__上書き',
         subclass_seq(array, [3], '__iter__'),
         ('endPtsOfContours の __iter__ が上書き',)),
        ('flags array __len__上書き',
         subclass_seq(array, [1, 1, 1, 1], '__len__'),
         ('flags の __len__ が上書き',)),
        ('endPts要素 __index__上書き',
         lambda f, g: setattr(g, 'endPtsOfContours',
                              [EvilIndexInt(3)]),
         ('endPtsOfContours の要素が上書き',)),
        ('endPts要素 __add__上書き',
         lambda f, g: setattr(g, 'endPtsOfContours',
                              [EvilAddInt(3)]),
         ('endPtsOfContours の要素が上書き',)),
        ('endPts要素 __eq__上書き',
         lambda f, g: setattr(g, 'endPtsOfContours',
                              [EvilEqInt(3)]),
         ('endPtsOfContours の要素が上書き',)),
        ('flags要素 __and__上書き',
         lambda f, g: setattr(g, 'flags',
                              [EvilAndInt(1)] * 4),
         ('flags の要素が上書き',)),
        ('クラス属性endPts内の__iter__上書き',
         class_ends_bad,
         ('endPtsOfContours の __iter__ が上書き',)),
        ('別グリフAのflags __iter__上書き',
         second_glyph_bad,
         ("グリフ 'A' の flags の __iter__ が上書き",)),
        ('上書きなしendPtsサブクラス+copy影 '
         '(座標列判定迂回閉塞)',
         plain_ends_copy_shadow,
         ('coordinates の copy が上書き',)),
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
        font = make_font(
            td,
            lambda f, g: setattr(g, 'flags',
                                 StatefulFlags()),
            form='reader')
        expect_th070('flags __iter__上書き reader残存 '
                     '-> make_plan TH070',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'flags の __iter__ が上書き')

    # 判定では対象の __iter__ を呼ばず、apply_modify は
    # 部分変更前に止まる。
    calls = []

    class CountingFlags(bytearray):
        def __iter__(self):
            calls.append(1)
            return iter([0, 0, 0, 0])

    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td,
            lambda f, g: setattr(
                g, 'flags', CountingFlags([1, 1, 1, 1])))
        before_keys = set(font.keys())
        before_order = list(font.getGlyphOrder())
        before_points = list(font['glyf']['H'].coordinates)
        expect_th070('flags __iter__上書き '
                     '-> apply_modify TH070 '
                     '(部分変更なし確認用)',
                     lambda: mp.apply_modify(
                         font, mp.ModifyConfig(),
                         mp.Payload(), plan),
                     'flags の __iter__ が上書き')
        check('apply_modify 拒否で集合・順・座標不変・'
              '__iter__未呼出',
              set(font.keys()) == before_keys
              and list(font.getGlyphOrder()) == before_order
              and list(font['glyf']['H'].coordinates)
              == before_points
              and calls == [])

    # --- 既存グリフ構造診断の文面・優先順は変えない ---
    def composite_ends(font, glyph):
        other = font['glyf']['A']
        other.numberOfContours = -1
        component = GlyphComponent()
        component.glyphName = 'H'
        component.flags = 0
        component.x = 0
        component.y = 0
        other.components = [component]
        other.endPtsOfContours = [3]

    def zero_flags(font, glyph):
        other = font['glyf']['A']
        other.numberOfContours = 0
        other.flags = bytearray([1, 1, 1, 1])

    existing_bad = (
        ('endPts None',
         lambda f, g: setattr(g, 'endPtsOfContours', None),
         ('単調増加な',)),
        ('endPts欠落',
         lambda f, g: delattr(g, 'endPtsOfContours'),
         ('単調増加な',)),
        ('endPts str',
         lambda f, g: setattr(g, 'endPtsOfContours',
                              'EVIL'),
         ('単調増加な',)),
        ('endPts件数違い (loca区間診断が先行する既存形)',
         lambda f, g: setattr(g, 'endPtsOfContours',
                              [3, 3]),
         ('loca.locations 区間',)),
        ('endPts bool要素',
         lambda f, g: setattr(g, 'endPtsOfContours',
                              [True]),
         ('単調増加な',)),
        ('endPts末尾と座標件数違い',
         lambda f, g: setattr(g, 'endPtsOfContours', [2]),
         ('coordinates 件数 4',)),
        ('flags None',
         lambda f, g: setattr(g, 'flags', None),
         ('flags が点数と一致',)),
        ('flags欠落',
         lambda f, g: delattr(g, 'flags'),
         ('flags が点数と一致',)),
        ('flags str',
         lambda f, g: setattr(g, 'flags', 'EVIL'),
         ('flags が点数と一致',)),
        ('flags件数違い',
         lambda f, g: setattr(g, 'flags',
                              bytearray([1, 1])),
         ('flags が点数と一致',)),
        ('flags bool要素',
         lambda f, g: setattr(g, 'flags', [True] * 4),
         ('flags が点数と一致',)),
        ('flags符号化ビット',
         lambda f, g: setattr(
             g, 'flags', bytearray([3, 1, 1, 1])),
         ('flags に符号化ビット',)),
        ('複合グリフにendPts', composite_ends,
         ('複合グリフに', '黙って落ちる')),
        ('輪郭数0にflags', zero_flags,
         ('輪郭数0グリフに', '黙って落ちる')),
        ('輪郭数-2',
         lambda f, g: setattr(g, 'numberOfContours', -2),
         ('輪郭数 -2',)),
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
    class PlainEnds(list):
        pass

    class PlainFlags(bytearray):
        pass

    class SameIterEnds(list):
        __iter__ = list.__iter__
        __getitem__ = list.__getitem__
        __len__ = list.__len__

    class PlainInt(int):
        pass

    class UncalledFlags(list):
        def __contains__(self, item):
            raise RuntimeError('contains')

        def __reversed__(self):
            raise RuntimeError('reversed')

        def append(self, item):
            raise RuntimeError('append')

    def class_sequences_good(font, glyph):
        class ClassSeq(Glyph):
            endPtsOfContours = [3]
            flags = bytearray([1, 1, 1, 1])

        good_glyph = ClassSeq()
        good_glyph.__dict__.update(
            {k: v for k, v in glyph.__dict__.items()
             if k not in ('endPtsOfContours', 'flags')})
        font['glyf']['H'] = good_glyph

    def instance_shadow(font, glyph):
        flags = PlainFlags([1, 1, 1, 1])
        flags.__iter__ = lambda: iter([0, 0, 0, 0])
        glyph.flags = flags
        ends = PlainEnds([3])
        ends.__iter__ = lambda: iter([1])
        glyph.endPtsOfContours = ends

    normal_forms = (
        ('通常列', lambda f, g: None),
        ('上書きなしサブクラス',
         lambda f, g: (setattr(g, 'endPtsOfContours',
                               PlainEnds([3])),
                       setattr(g, 'flags',
                               PlainFlags([1, 1, 1, 1])))),
        ('同一メソッド再代入サブクラス',
         lambda f, g: setattr(g, 'endPtsOfContours',
                              SameIterEnds([3]))),
        ('tuple endPts・tuple flags',
         lambda f, g: (setattr(g, 'endPtsOfContours',
                               (3,)),
                       setattr(g, 'flags', (1, 1, 1, 1)))),
        ('array endPts・array flags',
         lambda f, g: (setattr(g, 'endPtsOfContours',
                               array('H', [3])),
                       setattr(g, 'flags',
                               array('B', [1, 1, 1, 1])))),
        ('bytes flags',
         lambda f, g: setattr(g, 'flags',
                              bytes([1, 1, 1, 1]))),
        ('クラス属性列 (正常)', class_sequences_good),
        ('上書きなしintサブクラス要素',
         lambda f, g: (setattr(g, 'endPtsOfContours',
                               [PlainInt(3)]),
                       setattr(g, 'flags',
                               [PlainInt(1)] * 4))),
        ('呼ばれないメソッド上書きのみ',
         lambda f, g: setattr(
             g, 'flags', UncalledFlags([1, 1, 1, 1]))),
        ('列へのインスタンス影のみ', instance_shadow),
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

    # 複合・輪郭数0グリフの endPts/flags プロパティ空列は
    # 既存受理 (make_plan で確認する)。
    def composite_seq_prop(font, glyph):
        other = font['glyf']['A']
        other.numberOfContours = -1
        component = GlyphComponent()
        component.glyphName = 'H'
        component.flags = 0
        component.x = 0
        component.y = 0

        class CompositeProp(Glyph):
            endPtsOfContours = property(lambda self: [])
            flags = property(lambda self: bytearray())

        bad_glyph = CompositeProp()
        bad_glyph.__dict__.update(
            {k: v for k, v in other.__dict__.items()
             if k not in ('coordinates', 'endPtsOfContours',
                          'flags')})
        bad_glyph.components = [component]
        font['glyf']['A'] = bad_glyph

    def zero_seq_prop(font, glyph):
        other = font['glyf']['A']
        other.numberOfContours = 0

        class ZeroProp(Glyph):
            endPtsOfContours = property(lambda self: [])
            flags = property(lambda self: bytearray())

        bad_glyph = ZeroProp()
        bad_glyph.__dict__.update(
            {k: v for k, v in other.__dict__.items()
             if k not in ('coordinates', 'endPtsOfContours',
                          'flags')})
        font['glyf']['A'] = bad_glyph

    for label, mutate in (
            ('複合グリフendPts/flagsプロパティ空列',
             composite_seq_prop),
            ('輪郭数0グリフendPts/flagsプロパティ空列',
             zero_seq_prop)):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, mutate)
            try:
                mp.make_plan(font, mp.ModifyConfig(),
                             mp.Payload())
                accepted = True
            except Exception:
                accepted = False
            check(f'正常形 {label} -> make_plan受理',
                  accepted)

    # 生データ形・lazy・stub・対象限定入口は維持する。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td)
        raw = font['glyf']['H'].compile(font['glyf'])
        raw_glyph = Glyph()
        raw_glyph.numberOfContours = 1
        raw_glyph.xMin, raw_glyph.yMin = 100, 0
        raw_glyph.xMax, raw_glyph.yMax = 900, 1400
        raw_glyph.data = raw
        font['glyf']['H'] = raw_glyph
        try:
            mp.make_plan(font, mp.ModifyConfig(), mp.Payload())
            out = str(Path(td) / 'out.ttf')
            font.save(out)
            reloaded = TTFont(out)
            ok = list(
                reloaded['glyf']['H'].coordinates)[0] == (100, 0)
        except Exception:
            ok = False
        check('生データ形単純 -> make_plan受理・保存保持', ok)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td)
        path = str(Path(td) / 'seq.ttf')
        font.save(path)
        lazy = TTFont(path, lazy=True, recalcBBoxes=False)
        _order = lazy.getGlyphOrder()
        check('lazy未実体化 -> 本判定受理・glyf未実体化',
              mp._check_table_entities(lazy) is None
              and 'glyf' not in lazy.tables)
        mp.plan_bases(lazy, mp.ModifyConfig(), False)
        check('lazy -> plan_bases受理', True)
    stub = SimpleNamespace(tables={'glyf': SimpleNamespace(
        glyphs={'H': SimpleNamespace(
            numberOfContours=1,
            endPtsOfContours=StatefulEnds(),
            flags=StatefulFlags())})})
    check('stub形 -> 本判定受理 (既存境界)',
          mp._check_table_entities(stub) is None)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td,
            lambda f, g: setattr(g, 'flags',
                                 StatefulFlags()))
        check('flags __iter__上書き -> extract受理 '
              '(既存境界)',
              gen.extract_outline(font, 1)[0] == RECT_H)
        check('flags __iter__上書き -> cap_height_ref受理 '
              '(既存境界)',
              gen.cap_height_ref(font) == 1400)

    # --- 実フォント (単純グリフ持ち、誤拒否なし) ---
    for label, path in (('DejaVuSans', DEJAVU),
                        ('LiberationSerif', LIBERATION_SERIF),
                        ('DejaVuSansMono', DEJAVU_MONO)):
        if not Path(path).is_file():
            check(f'{label} 本判定 (ファイル無しのため対象外)',
                  True)
            continue
        font = TTFont(path, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        glyf = font['glyf']
        simple = 0
        points = 0
        for glyph_name in font.getGlyphOrder():
            glyph = glyf[glyph_name]
            glyph.expand(glyf)
            if getattr(glyph, 'numberOfContours', None) \
                    and glyph.numberOfContours > 0:
                simple += 1
                points += len(glyph.coordinates)
        try:
            mp.plan_bases(font, mp.ModifyConfig(), False)
            ok = True
        except Exception:
            ok = False
        check(f'{label} 単純展開 -> plan_bases受理', ok,
              f'(simple={simple} points={points})')
        if label != 'LiberationSerif':
            # LiberationSerif の program 経路は serif 系
            # TH067 (ユーザー裁定待ち) で止まる既存境界のため
            # 本判定の誤拒否確認には使わない。
            prog = srcmod.program_from_source(
                font, f'glyph("H") {{ {MALIGN} }}')
            check(f'{label} 単純展開 -> program受理',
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


if __name__ == '__main__':
    raise SystemExit(main())
