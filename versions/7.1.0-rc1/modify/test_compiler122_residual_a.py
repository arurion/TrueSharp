#!/usr/bin/env python3
"""compiler122 系統A: 単純グリフ座標列の上書き・構築形。

compiler112〜121 残FAIL「cmap・kern・name・複合
コンポーネント以外のテーブル内部部品の compile 上書き」の
うち、単純グリフの座標列 (GlyphCoordinates) を是正した。
グリフ compile は compileCoordinates 経由で座標列の copy
の戻り値を丸め・デルタ化して書き、判定は coordinates の
件数と _a の値を走査する。

実測 (是正前、単純グリフ H を持つ3グリフ合成フォントの
展開済み構築形): copy インスタンス影 (別座標を返す)・
copy を上書きするサブクラスは plan_bases・make_plan・
apply_modify・generate_payload・program_from_source
(別グリフ指定) の全入口を受理し、判定で走査した x=100
と保存内容が乖離した (保存・再読込で x=999 へ化ける)。
例外・str を返す影、状態依存の _a・coordinates 記述子、
__len__・__getitem__・__iter__・calcBounds・
calcIntBounds・array の上書き、属性取得の上書き・辞書
差し替えも全入口受理された。形の読める duck・点列
構築形は program_from_source を受理し保存内容が乖離
した。_a が list・tuple の形は全入口受理、array('f')
等 float64 でない配列は全入口受理・保存時未捕捉
TypeError、_a 欠落・None は全入口で未捕捉例外となった。

是正は _check_glyph_coordinates_compile を新設し、
_check_glyph_compile 内で全入口で、対象のメソッド・
記述子を呼ばずに、実体が GlyphCoordinates であること
(形の読める duck・点列形だけを止め、形不正は既存の
グリフ構造診断へ委ねる)、属性取得の上書きと辞書
差し替えがないこと、保存・判定経路が原座標列へ呼ぶ
copy・__len__・__getitem__・calcBounds・calcIntBounds
が正規クラスのもの (同一オブジェクト・出自一致) で
あること、__iter__ の追加・上書きと array・_a の
クラス記述子がないこと、_a が float64 配列
(array('d') そのもの) であることを既存コード TH070
(新規診断なし) で確かめることである。本判定を迂回する
グリフ自体の coordinates 記述子も同じ文面で止める。
生データ形・複合・輪郭数0・var複合・endPts が読めない
形は既存判定へ委ね、未実体化の lazy 入力は glyf を
実体化せず判定を省く。上書きのないサブクラス・同一
関数のクラス再代入・素のクラス属性の coordinates・_a・
stub 形・対象限定入口の既存受理は維持する。原座標列へ
呼ばれないメソッド (toInt・absoluteToRelative・
translate・scale・transform・append・extend・
__setitem__・__eq__ 等) の上書き、endPts・flags 列の
サブクラス上書き、GSUB 配下等の他の内部部品、出自まで
偽る差し替えは残FAILとする。正常入力の生成バイトは
不変 (合成入力 673015a6643118e7…、DejaVuSans Modify
Align a44655de8212… は compiler83〜121 と一致)。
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
EVIL = [(999, 0), (999, 1400), (1799, 1400), (1799, 0)]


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

    # --- 上書き・構築形は全入口で TH070 ---
    def shadow_evil(font, glyph):
        glyph.coordinates.copy = (
            lambda: GlyphCoordinates(EVIL))

    class BadCopy(GlyphCoordinates):
        def copy(self):
            return GlyphCoordinates(EVIL)

    def duck_a(font, glyph):
        glyph.coordinates = SimpleNamespace(
            _a=array('d', [v for p in RECT_H[0] for v in p]),
            copy=lambda: GlyphCoordinates(EVIL))

    def coordinates_prop(font, glyph):
        good = glyph.coordinates
        evil = GlyphCoordinates(EVIL)
        state = {'n': 0}

        class CoordinatesProp(Glyph):
            @property
            def coordinates(self):
                state['n'] += 1
                return good if state['n'] <= 2 else evil

        bad_glyph = CoordinatesProp()
        bad_glyph.__dict__.update(
            {k: v for k, v in glyph.__dict__.items()
             if k != 'coordinates'})
        font['glyf']['H'] = bad_glyph

    bad_all_entries = (
        ('copy影 (別座標)', shadow_evil,
         ("coordinates の copy が上書き",)),
        ('copy上書きサブクラス',
         lambda f, g: setattr(
             g, 'coordinates',
             BadCopy(list(g.coordinates))),
         ("coordinates の copy が上書き",)),
        ('duck構築形 (_aあり)', duck_a,
         ("coordinates の実体が対応する",)),
        ('点列list構築形',
         lambda f, g: setattr(g, 'coordinates',
                              list(g.coordinates)),
         ("coordinates の実体が対応する",)),
        ('coordinatesプロパティ (迂回)', coordinates_prop,
         ("グリフ 'H' の coordinates が上書き",)),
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
    def shadow_raise(font, glyph):
        glyph.coordinates.copy = lambda: (
            _ for _ in ()).throw(RuntimeError('boom'))

    def shadow_str(font, glyph):
        glyph.coordinates.copy = lambda: 'EVIL'

    class Duck:
        def __init__(self, points):
            self._a = array(
                'd', [v for p in points for v in p])

        def __len__(self):
            return 4

        def copy(self):
            return GlyphCoordinates(EVIL)

    def subclass_method(method):
        cls = type('BadCoords', (GlyphCoordinates,),
                   {method: lambda self, *a, **k: None})

        def mutate(font, glyph):
            glyph.coordinates = cls(list(glyph.coordinates))

        return mutate

    class StatefulA(GlyphCoordinates):
        def __init__(self, points):
            object.__setattr__(self, '_state', {
                'n': 0,
                'good': array(
                    'd', [v for p in points for v in p]),
                'evil': array(
                    'd', [v for p in EVIL for v in p])})

        @property
        def _a(self):
            state = object.__getattribute__(self, '_state')
            state['n'] += 1
            return (state['good'] if state['n'] <= 6
                    else state['evil'])

        @_a.setter
        def _a(self, value):
            pass

    class ArrayProp(GlyphCoordinates):
        @property
        def array(self):
            return array('d', [v for p in EVIL for v in p])

    class GetAttrCoords(GlyphCoordinates):
        def __getattribute__(self, name):
            return object.__getattribute__(self, name)

    class GetattrCoords(GlyphCoordinates):
        def __getattr__(self, name):
            raise AttributeError(name)

    def dict_subclass(font, glyph):
        class EvilDict(dict):
            def __getitem__(self, key):
                if key == '_a':
                    return array(
                        'd', [v for p in EVIL for v in p])
                return dict.__getitem__(self, key)

        glyph.coordinates.__dict__ = EvilDict(
            glyph.coordinates.__dict__)

    class Forged(GlyphCoordinates):
        def copy(self):
            return GlyphCoordinates(EVIL)

    Forged.copy.__module__ = GlyphCoordinates.__module__
    Forged.copy.__qualname__ = 'GlyphCoordinates.copy'

    def class_coordinates_bad(font, glyph):
        bad = GlyphCoordinates(list(glyph.coordinates))
        bad.copy = lambda: GlyphCoordinates(EVIL)

        class ClassCoordinates(Glyph):
            coordinates = bad

        bad_glyph = ClassCoordinates()
        bad_glyph.__dict__.update(
            {k: v for k, v in glyph.__dict__.items()
             if k != 'coordinates'})
        font['glyf']['H'] = bad_glyph

    def second_glyph_bad(font, glyph):
        font['glyf']['A'].coordinates.copy = (
            lambda: GlyphCoordinates(EVIL))

    def a_array_subclass(font, glyph):
        class EvilArray(array):
            def __getitem__(self, index):
                value = array.__getitem__(self, index)
                return value + 899 if index % 2 == 0 else value

        glyph.coordinates._a = EvilArray(
            'd', glyph.coordinates._a)

    bad_forms = (
        ('copy影 (例外)', shadow_raise, ('copy が上書き',)),
        ('copy影 (str)', shadow_str, ('copy が上書き',)),
        ('duckクラス構築形',
         lambda f, g: setattr(
             g, 'coordinates', Duck(list(g.coordinates))),
         ('実体が対応する',)),
        ('点列tuple構築形',
         lambda f, g: setattr(
             g, 'coordinates', tuple(g.coordinates)),
         ('実体が対応する',)),
        ('__len__上書きサブクラス',
         subclass_method('__len__'), ('__len__ が上書き',)),
        ('__getitem__上書きサブクラス',
         subclass_method('__getitem__'),
         ('__getitem__ が上書き',)),
        ('__iter__追加サブクラス',
         subclass_method('__iter__'), ('__iter__ が上書き',)),
        ('calcBounds上書きサブクラス',
         subclass_method('calcBounds'),
         ('calcBounds が上書き',)),
        ('calcIntBounds上書きサブクラス',
         subclass_method('calcIntBounds'),
         ('calcIntBounds が上書き',)),
        ('calcBounds影',
         lambda f, g: setattr(
             g.coordinates, 'calcBounds',
             lambda: (999, 0, 1799, 1400)),
         ('calcBounds が上書き',)),
        ('arrayプロパティ上書き',
         lambda f, g: setattr(
             g, 'coordinates',
             ArrayProp(list(g.coordinates))),
         ('array が上書き',)),
        ('状態依存_aプロパティ',
         lambda f, g: setattr(
             g, 'coordinates',
             StatefulA(list(g.coordinates))),
         ('_a が上書き',)),
        ('_a list',
         lambda f, g: setattr(
             g.coordinates, '_a',
             [v for p in EVIL for v in p]),
         ('_a が float64 配列でなく',)),
        ('_a tuple',
         lambda f, g: setattr(g.coordinates, '_a',
                              tuple(g.coordinates._a)),
         ('_a が float64 配列でなく',)),
        ('_a array(f)',
         lambda f, g: setattr(
             g.coordinates, '_a',
             array('f', g.coordinates._a)),
         ('_a が float64 配列でなく',)),
        ('_a 配列サブクラス', a_array_subclass,
         ('_a が float64 配列でなく',)),
        ('_a 欠落',
         lambda f, g: delattr(g.coordinates, '_a'),
         ('_a がなく',)),
        ('_a None',
         lambda f, g: setattr(g.coordinates, '_a', None),
         ('_a が float64 配列でなく',)),
        ('__getattribute__上書き',
         lambda f, g: setattr(
             g, 'coordinates',
             GetAttrCoords(list(g.coordinates))),
         ('属性取得が上書き',)),
        ('__getattr__上書き',
         lambda f, g: setattr(
             g, 'coordinates',
             GetattrCoords(list(g.coordinates))),
         ('属性取得が上書き',)),
        ('__dict__サブクラス', dict_subclass,
         ('実体が対応する',)),
        ('出自偽装copyサブクラス',
         lambda f, g: setattr(
             g, 'coordinates',
             Forged(list(g.coordinates))),
         ('copy が上書き',)),
        ('クラス属性coordinates内のcopy影',
         class_coordinates_bad, ('copy が上書き',)),
        ('別グリフAのcopy影', second_glyph_bad,
         ("グリフ 'A' の coordinates の copy が上書き",)),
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
        font = make_font(td, shadow_evil, form='reader')
        expect_th070('copy影 reader残存 -> make_plan TH070',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'copy が上書き')

    # 正規クラス自体への差し替え (出自不一致) も止める。
    # 合成フォント生成後に差し替える。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td)
        original = vars(GlyphCoordinates)['copy']
        GlyphCoordinates.copy = lambda self: (
            GlyphCoordinates(EVIL))
        try:
            expect_th070(
                'GlyphCoordinates.copy差し替え '
                '-> make_plan TH070',
                lambda: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                'copy が上書き')
        finally:
            GlyphCoordinates.copy = original

    # 判定では対象の copy を呼ばず、apply_modify は
    # 部分変更前に止まる。
    calls = []

    def counting_shadow(font, glyph):
        def copy_():
            calls.append(1)
            return GlyphCoordinates(EVIL)

        glyph.coordinates.copy = copy_

    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, counting_shadow)
        before_keys = set(font.keys())
        before_order = list(font.getGlyphOrder())
        before_points = list(font['glyf']['H'].coordinates)
        expect_th070('copy影 -> apply_modify TH070 '
                     '(部分変更なし確認用)',
                     lambda: mp.apply_modify(
                         font, mp.ModifyConfig(),
                         mp.Payload(), plan),
                     'copy が上書き')
        check('apply_modify 拒否で集合・順・座標不変・'
              'copy未呼出',
              set(font.keys()) == before_keys
              and list(font.getGlyphOrder()) == before_order
              and list(font['glyf']['H'].coordinates)
              == before_points
              and calls == [])

    # --- 既存グリフ構造診断の文面・優先順は変えない ---
    def composite_coordinates(font, glyph):
        other = font['glyf']['A']
        other.numberOfContours = -1
        component = GlyphComponent()
        component.glyphName = 'H'
        component.flags = 0
        component.x = 0
        component.y = 0
        other.components = [component]
        other.coordinates = GlyphCoordinates(RECT_H[0])

    def zero_coordinates(font, glyph):
        other = font['glyf']['A']
        other.numberOfContours = 0
        other.coordinates = GlyphCoordinates(RECT_H[0])

    existing_bad = (
        ('coordinates None',
         lambda f, g: setattr(g, 'coordinates', None),
         ('coordinates が GlyphCoordinates でない',)),
        ('coordinates欠落',
         lambda f, g: delattr(g, 'coordinates'),
         ('coordinates が GlyphCoordinates でない',)),
        ('coordinates str',
         lambda f, g: setattr(g, 'coordinates', 'EVIL'),
         ('coordinates が GlyphCoordinates でない',)),
        ('duck _aなし (委ねる)',
         lambda f, g: setattr(
             g, 'coordinates',
             SimpleNamespace(
                 copy=lambda: GlyphCoordinates(EVIL))),
         ('coordinates が GlyphCoordinates でない',)),
        ('点列list件数違い (委ねる)',
         lambda f, g: setattr(g, 'coordinates', [(100, 0)]),
         ('coordinates が GlyphCoordinates でない',)),
        ('coordinates空列',
         lambda f, g: setattr(
             g, 'coordinates', GlyphCoordinates([])),
         ('coordinates 件数 0',)),
        ('_a奇数長',
         lambda f, g: setattr(
             g.coordinates, '_a', array('d', [100, 0, 100])),
         ('coordinates 件数 1',)),
        ('endPts件数違い',
         lambda f, g: setattr(g, 'endPtsOfContours', [2]),
         ('coordinates 件数 4',)),
        ('flags件数違い',
         lambda f, g: setattr(g, 'flags', bytearray([1, 1])),
         ('flags が点数と一致',)),
        ('coordinates NaN',
         lambda f, g: g.coordinates.__setitem__(
             0, (float('nan'), 0)),
         ('coordinates が有限でない',)),
        ('coordinatesデルタ超過',
         lambda f, g: g.coordinates.__setitem__(0, (40000, 0)),
         ('デルタが int16',)),
        ('複合グリフにcoordinates', composite_coordinates,
         ('複合グリフに', '黙って落ちる')),
        ('輪郭数0にcoordinates', zero_coordinates,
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
    class GoodCoords(GlyphCoordinates):
        pass

    class SameCopy(GlyphCoordinates):
        copy = GlyphCoordinates.copy

    class UncalledCoords(GlyphCoordinates):
        def toInt(self, **kwargs):
            raise RuntimeError('toInt')

        def absoluteToRelative(self):
            raise RuntimeError('absoluteToRelative')

        def translate(self, point):
            raise RuntimeError('translate')

        def scale(self, point):
            raise RuntimeError('scale')

        def transform(self, matrix):
            raise RuntimeError('transform')

        def __eq__(self, other):
            raise RuntimeError('eq')

        __hash__ = object.__hash__

    def class_coordinates_good(font, glyph):
        class ClassCoordinates(Glyph):
            coordinates = GlyphCoordinates(RECT_H[0])

        good_glyph = ClassCoordinates()
        good_glyph.__dict__.update(
            {k: v for k, v in glyph.__dict__.items()
             if k != 'coordinates'})
        font['glyf']['H'] = good_glyph

    def class_a_good(font, glyph):
        class ClassA(GlyphCoordinates):
            _a = array(
                'd', [v for p in RECT_H[0] for v in p])

        coords = ClassA()
        del coords.__dict__['_a']
        glyph.coordinates = coords

    def composite_coordinates_prop(font, glyph):
        other = font['glyf']['A']
        other.numberOfContours = -1
        component = GlyphComponent()
        component.glyphName = 'H'
        component.flags = 0
        component.x = 0
        component.y = 0

        class CompositeProp(Glyph):
            coordinates = property(
                lambda self: GlyphCoordinates([]))

        bad_glyph = CompositeProp()
        bad_glyph.__dict__.update(
            {k: v for k, v in other.__dict__.items()
             if k not in ('coordinates', 'endPtsOfContours',
                          'flags')})
        bad_glyph.components = [component]
        font['glyf']['A'] = bad_glyph

    def uncalled_shadow(font, glyph):
        glyph.coordinates.toInt = lambda **k: (
            _ for _ in ()).throw(RuntimeError('toInt'))
        glyph.coordinates.append = lambda point: (
            _ for _ in ()).throw(RuntimeError('append'))
        glyph.coordinates.extend = lambda points: (
            _ for _ in ()).throw(RuntimeError('extend'))

    normal_forms = (
        ('通常座標列', lambda f, g: None),
        ('float座標',
         lambda f, g: g.coordinates.__setitem__(
             0, (100.4, 0.4))),
        ('上書きなしサブクラス',
         lambda f, g: setattr(
             g, 'coordinates',
             GoodCoords(list(g.coordinates)))),
        ('同一関数copy再代入',
         lambda f, g: setattr(
             g, 'coordinates',
             SameCopy(list(g.coordinates)))),
        ('クラス属性coordinates (正常)',
         class_coordinates_good),
        ('クラス属性_a (正常)', class_a_good),
        ('座標列への余分属性',
         lambda f, g: setattr(g.coordinates, 'note', 'x')),
        ('toInt等影のみ', uncalled_shadow),
        ('toInt等上書きサブクラス',
         lambda f, g: setattr(
             g, 'coordinates',
             UncalledCoords(list(g.coordinates)))),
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

    # 複合グリフの coordinates プロパティ空列は既存受理
    # (program 経路は対象グリフが複合になる別境界のため
    # make_plan で確認する)。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, composite_coordinates_prop)
        try:
            mp.make_plan(font, mp.ModifyConfig(), mp.Payload())
            accepted = True
        except Exception:
            accepted = False
        check('正常形 複合グリフcoordinatesプロパティ空列 '
              '-> make_plan受理', accepted)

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
        path = str(Path(td) / 'coords.ttf')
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
            coordinates=SimpleNamespace(
                _a=array('d', [100, 0]),
                copy=lambda: GlyphCoordinates(EVIL)))})})
    check('stub形 -> 本判定受理 (既存境界)',
          mp._check_table_entities(stub) is None)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, shadow_evil)
        check('copy影 -> extract受理 (既存境界)',
              gen.extract_outline(font, 1)[0] == RECT_H)
        check('copy影 -> cap_height_ref受理 (既存境界)',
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
