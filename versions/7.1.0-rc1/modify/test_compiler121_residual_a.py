#!/usr/bin/env python3
"""compiler121 系統A: 複合グリフのコンポーネント compile 上書き。

compiler112〜120 残FAIL「cmap・kern・name 以外のテーブル
内部部品の compile 上書き」のうち、複合グリフの
コンポーネント (GlyphComponent) を是正した。グリフ compile
は compileComponents 経由で各コンポーネントの compile の
戻り値をそのまま書き、判定は glyphName・flags・x/y・
アンカー点・transform を走査する。

実測 (是正前、複合グリフ A が H を x=10 で参照する
3グリフ合成フォントの展開済み構築形): compile
インスタンス影 (別オフセットを返す)・compile を上書きする
サブクラス・compile を持つ duck 構築形は plan_bases・
make_plan・apply_modify・generate_payload・
program_from_source (別グリフ指定) の全入口を受理し、
判定で走査した x=10 と保存内容が乖離した (保存・再読込で
x=999 へ化ける)。例外・str を返す影と compile を持たない
duck 構築形、状態依存の x・transform プロパティ、グリフ
自体の状態依存 components プロパティも全入口受理・保存
内容乖離か保存時未捕捉例外となった。transform=None は
判定が「なし」と読むのに compile が hasattr で有りと読み
保存時未捕捉例外となった。

是正は _check_glyph_component_compile を新設し、
_check_glyph_compile 内で全入口で、対象の compile・記述子
を呼ばずに、実体が GlyphComponent であること (欄の形が
読める duck 形だけを止め、形不正は既存のグリフ構造診断へ
委ねる)、属性取得の上書きと辞書差し替えがないこと、
compile が正規クラスのもの (同一オブジェクト・出自一致)
であること、compile と判定が読む欄のクラス記述子と
transform=None がないことを既存コード TH070 (新規診断
なし) で確かめることである。本判定を迂回するグリフ自体の
components 記述子も同じ文面で止める。生データ形・単純・
輪郭数0・var複合・列でない/空の components は既存判定へ
委ね、未実体化の lazy 入力は glyf を実体化せず判定を
省く。上書きのないサブクラス・同一関数のクラス再代入・
素のクラス属性の欄・components tuple・クラス属性の
components 列・stub 形・対象限定入口の既存受理は維持
する。判定・保存経路で呼ばれないメソッド
(getComponentInfo・decompile・toXML・fromXML・__eq__ 等)
の上書き、components 列・transform 列のサブクラス上書き、
GSUB 配下等の他の内部部品、出自まで偽る差し替えは
残FAILとする。正常入力の生成バイトは不変 (合成入力
673015a6643118e7…、DejaVuSans Modify Align
a44655de8212… は compiler83〜120 と一致)。システム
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
from fontTools.ttLib.tables._g_l_y_f import (  # noqa: E402
    Glyph, GlyphComponent)

RESULTS: list[tuple[str, bool, str]] = []
MALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
          'Baseline.AlignToGrid();')
GLYPH_SRC = f'glyph("H") {{ {MALIGN} }}'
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


def comp(cls=GlyphComponent, x=10, **fields):
    component = cls()
    component.glyphName = 'H'
    component.flags = 0
    component.x = x
    component.y = 0
    for key, value in fields.items():
        setattr(component, key, value)
    return component


def evil_compile(more, have_instructions, glyf_table):
    return GlyphComponent.compile(
        comp(x=999), more, have_instructions, glyf_table)


def make_font(td, mutate=lambda f, c, g: None, form='expanded'):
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
    glyph = Glyph()
    glyph.numberOfContours = -1
    glyph.xMin, glyph.yMin = 110, 0
    glyph.xMax, glyph.yMax = 910, 1400
    component = comp()
    glyph.components = [component]
    font['glyf']['A'] = glyph
    mutate(font, component, glyph)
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
    def shadow_evil(font, component, glyph):
        component.compile = evil_compile

    class BadCompile(GlyphComponent):
        def compile(self, more, have_instructions, glyf_table):
            return evil_compile(more, have_instructions,
                                glyf_table)

    def duck_compile(font, component, glyph):
        glyph.components = [SimpleNamespace(
            glyphName='H', flags=0, x=10, y=0,
            compile=evil_compile)]

    class StatefulX(GlyphComponent):
        def __init__(self):
            self.n = 0

        @property
        def x(self):
            self.n += 1
            return 10 if self.n <= 3 else 999

    def stateful_x(font, component, glyph):
        bad = StatefulX()
        bad.glyphName = 'H'
        bad.flags = 0
        bad.y = 0
        glyph.components = [bad]

    def components_prop(font, component, glyph):
        good = [component]
        evil = [comp(x=999)]
        state = {'n': 0}

        class ComponentsProp(Glyph):
            @property
            def components(self):
                state['n'] += 1
                return good if state['n'] <= 2 else evil

        bad_glyph = ComponentsProp()
        bad_glyph.numberOfContours = -1
        bad_glyph.xMin, bad_glyph.yMin = 110, 0
        bad_glyph.xMax, bad_glyph.yMax = 910, 1400
        font['glyf']['A'] = bad_glyph

    bad_all_entries = (
        ('compile影 (別オフセット)', shadow_evil,
         ("コンポーネント0 の compile が上書き",)),
        ('compile上書きサブクラス',
         lambda f, c, g: setattr(
             g, 'components', [comp(cls=BadCompile)]),
         ("コンポーネント0 の compile が上書き",)),
        ('duck構築形 (compileあり)', duck_compile,
         ("コンポーネント0 の実体が対応する",)),
        ('状態依存xプロパティ', stateful_x,
         ("コンポーネント0 の x が上書き",)),
        ('componentsプロパティ (迂回)', components_prop,
         ("グリフ 'A' の components が上書き",)),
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
    def shadow_raise(font, component, glyph):
        component.compile = lambda *a: (
            _ for _ in ()).throw(RuntimeError('boom'))

    def shadow_str(font, component, glyph):
        component.compile = lambda *a: 'EVIL'

    def duck_anchor(font, component, glyph):
        anchor = SimpleNamespace(
            glyphName='H', flags=0, firstPt=0, secondPt=0)
        glyph.components = [comp(x=0), anchor]

    def second_bad(font, component, glyph):
        bad = comp(x=20)
        bad.compile = evil_compile
        glyph.components = [component, bad]

    def anchor_second_bad(font, component, glyph):
        anchor = GlyphComponent()
        anchor.glyphName = 'H'
        anchor.flags = 0
        anchor.firstPt = 0
        anchor.secondPt = 0
        anchor.compile = evil_compile
        glyph.components = [comp(x=0), anchor]

    class GetAttrComp(GlyphComponent):
        def __getattribute__(self, name):
            return object.__getattribute__(self, name)

    class GetattrComp(GlyphComponent):
        def __getattr__(self, name):
            raise AttributeError(name)

    def prop_comp(field, value):
        cls = type('PropComp', (GlyphComponent,),
                   {field: property(lambda self: value)})

        def mutate(font, component, glyph):
            bad = cls()
            bad.__dict__.update(
                glyphName='H', flags=0, x=10, y=0)
            if field in ('firstPt', 'secondPt'):
                bad.__dict__.update(firstPt=0, secondPt=0)
                del bad.__dict__['x']
                del bad.__dict__['y']
                del bad.__dict__[field]
                glyph.components = [comp(x=0), bad]
            else:
                bad.__dict__.pop(field, None)
                glyph.components = [bad]

        return mutate

    def class_components_bad(font, component, glyph):
        bad = comp()
        bad.compile = evil_compile

        class ClassComponents(Glyph):
            components = [bad]

        bad_glyph = ClassComponents()
        bad_glyph.numberOfContours = -1
        bad_glyph.xMin, bad_glyph.yMin = 110, 0
        bad_glyph.xMax, bad_glyph.yMax = 910, 1400
        font['glyf']['A'] = bad_glyph

    class EvilDict(dict):
        def __getitem__(self, key):
            if key == 'x':
                return 999
            return dict.__getitem__(self, key)

    def dict_subclass(font, component, glyph):
        component.__dict__ = EvilDict(component.__dict__)

    class Forged(GlyphComponent):
        def compile(self, more, have_instructions, glyf_table):
            return evil_compile(more, have_instructions,
                                glyf_table)

    Forged.compile.__module__ = GlyphComponent.__module__
    Forged.compile.__qualname__ = 'GlyphComponent.compile'

    class DuckClass:
        glyphName = 'H'
        flags = 0
        x = 10
        y = 0

        def compile(self, more, have_instructions, glyf_table):
            return evil_compile(more, have_instructions,
                                glyf_table)

    bad_forms = (
        ('compile影 (例外)', shadow_raise,
         ('compile が上書き',)),
        ('compile影 (str)', shadow_str,
         ('compile が上書き',)),
        ('duck構築形 (compileなし)',
         lambda f, c, g: setattr(
             g, 'components',
             [SimpleNamespace(glyphName='H', flags=0,
                              x=10, y=0)]),
         ('実体が対応する',)),
        ('duckクラス属性構築形',
         lambda f, c, g: setattr(g, 'components',
                                 [DuckClass()]),
         ('実体が対応する',)),
        ('duckアンカー構築形', duck_anchor,
         ('コンポーネント1 の実体が対応する',)),
        ('duck transform構築形',
         lambda f, c, g: setattr(
             g, 'components',
             [SimpleNamespace(
                 glyphName='H', flags=0, x=10, y=0,
                 transform=[[0.5, 0], [0, 0.5]])]),
         ('実体が対応する',)),
        ('2件目compile影', second_bad,
         ('コンポーネント1 の compile が上書き',)),
        ('アンカー2件目compile影', anchor_second_bad,
         ('コンポーネント1 の compile が上書き',)),
        ('__getattribute__上書き',
         lambda f, c, g: setattr(
             g, 'components', [comp(cls=GetAttrComp)]),
         ('属性取得が上書き',)),
        ('__getattr__上書き',
         lambda f, c, g: setattr(
             g, 'components', [comp(cls=GetattrComp)]),
         ('属性取得が上書き',)),
        ('glyphNameプロパティ', prop_comp('glyphName', 'H'),
         ('glyphName が上書き',)),
        ('flagsプロパティ', prop_comp('flags', 0),
         ('flags が上書き',)),
        ('yプロパティ', prop_comp('y', 0),
         ('y が上書き',)),
        ('firstPtプロパティ', prop_comp('firstPt', 0),
         ('firstPt が上書き',)),
        ('secondPtプロパティ', prop_comp('secondPt', 0),
         ('secondPt が上書き',)),
        ('transformプロパティ',
         prop_comp('transform', [[0.5, 0], [0, 0.5]]),
         ('transform が上書き',)),
        ('transform=None',
         lambda f, c, g: setattr(c, 'transform', None),
         ('transform が None',)),
        ('クラス属性components内のcompile影',
         class_components_bad, ('compile が上書き',)),
        ('__dict__サブクラス', dict_subclass,
         ('実体が対応する',)),
        ('出自偽装compileサブクラス',
         lambda f, c, g: setattr(
             g, 'components', [comp(cls=Forged)]),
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
        font = make_font(td, shadow_evil, form='reader')
        expect_th070('compile影 reader残存 -> make_plan TH070',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'compile が上書き')

    # 正規クラス自体への差し替え (出自不一致) も止める。
    # 合成フォント生成後に差し替える。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td)
        original = vars(GlyphComponent)['compile']
        GlyphComponent.compile = lambda self, *a: b'EVIL'
        try:
            expect_th070(
                'GlyphComponent.compile差し替え '
                '-> make_plan TH070',
                lambda: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                'compile が上書き')
        finally:
            GlyphComponent.compile = original

    # 判定では対象の compile を呼ばず、apply_modify は
    # 部分変更前に止まる。
    calls = []

    def counting_shadow(font, component, glyph):
        def compile_(more, have_instructions, glyf_table):
            calls.append(more)
            return evil_compile(more, have_instructions,
                                glyf_table)

        component.compile = compile_

    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, counting_shadow)
        before_keys = set(font.keys())
        before_order = list(font.getGlyphOrder())
        before_x = font['glyf']['A'].components[0].x
        expect_th070('compile影 -> apply_modify TH070 '
                     '(部分変更なし確認用)',
                     lambda: mp.apply_modify(
                         font, mp.ModifyConfig(),
                         mp.Payload(), plan),
                     'compile が上書き')
        check('apply_modify 拒否で集合・順・x不変・'
              'compile未呼出',
              set(font.keys()) == before_keys
              and list(font.getGlyphOrder()) == before_order
              and font['glyf']['A'].components[0].x == before_x
              and calls == [])

    # --- 既存グリフ構造診断の文面・優先順は変えない ---
    def name_bad(font, component, glyph):
        component.glyphName = 'ZZZ'

    def flags_bad(font, component, glyph):
        component.flags = 70000

    def x_bad(font, component, glyph):
        component.x = 40000

    def components_none(font, component, glyph):
        glyph.components = None

    def components_empty(font, component, glyph):
        glyph.components = []

    def transform_bad(font, component, glyph):
        component.transform = [[2, 0], [0, 2]]

    def scale_no_transform(font, component, glyph):
        component.flags = 0x0008

    def transform_none_scale(font, component, glyph):
        component.flags = 0x0008
        component.transform = None

    def simple_components(font, component, glyph):
        font['glyf']['H'].components = [comp()]

    def var_composite(font, component, glyph):
        glyph.numberOfContours = -2

    existing_bad = (
        ('参照名ZZZ', name_bad, ('コンポーネント参照', 'ZZZ')),
        ('flags 70000', flags_bad, ('flags=70000',)),
        ('x 40000', x_bad, ('x=40000',)),
        ('components None', components_none,
         ('components が空でない列でない',)),
        ('components空列', components_empty,
         ('components が空でない列でない',)),
        ('duck flags不正 (委ねる)',
         lambda f, c, g: setattr(
             g, 'components',
             [SimpleNamespace(glyphName='H', flags=70000,
                              x=10, y=0)]),
         ('flags=70000',)),
        ('duck glyphName欠落 (委ねる)',
         lambda f, c, g: setattr(
             g, 'components',
             [SimpleNamespace(flags=0, x=10, y=0)]),
         ('コンポーネント参照',)),
        ('transform範囲外', transform_bad,
         ('transform=', 'F2DOT14')),
        ('scaleフラグ・transformなし', scale_no_transform,
         ('scale 系フラグ',)),
        ('transform=None・scaleフラグ (委ねる)',
         transform_none_scale, ('scale 系フラグ',)),
        ('単純グリフにcomponents', simple_components,
         ('単純グリフに components',)),
        ('輪郭数-2', var_composite, ('輪郭数 -2',)),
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
    class GoodComp(GlyphComponent):
        pass

    class SameCompile(GlyphComponent):
        compile = GlyphComponent.compile

    class ClassFields(GlyphComponent):
        glyphName = 'H'
        flags = 0
        x = 10
        y = 0

    class GoodGlyph(Glyph):
        pass

    def anchor_normal(font, component, glyph):
        anchor = GlyphComponent()
        anchor.glyphName = 'H'
        anchor.flags = 0
        anchor.firstPt = 0
        anchor.secondPt = 0
        glyph.components = [comp(x=0), anchor]

    def class_components_good(font, component, glyph):
        class ClassComponents(Glyph):
            components = [comp()]

        good_glyph = ClassComponents()
        good_glyph.numberOfContours = -1
        good_glyph.xMin, good_glyph.yMin = 110, 0
        good_glyph.xMax, good_glyph.yMax = 910, 1400
        font['glyf']['A'] = good_glyph

    def glyph_subclass(font, component, glyph):
        good_glyph = GoodGlyph()
        good_glyph.numberOfContours = -1
        good_glyph.xMin, good_glyph.yMin = 110, 0
        good_glyph.xMax, good_glyph.yMax = 910, 1400
        good_glyph.components = [component]
        font['glyf']['A'] = good_glyph

    def uncalled_shadow(font, component, glyph):
        component.getComponentInfo = lambda: (
            _ for _ in ()).throw(RuntimeError('gci'))
        component.decompile = lambda *a: (
            _ for _ in ()).throw(RuntimeError('dec'))
        component.toXML = lambda *a, **k: None
        component.fromXML = lambda *a, **k: None

    class BadEq(GlyphComponent):
        def __eq__(self, other):
            raise RuntimeError('eq')

        __hash__ = object.__hash__

    def simple_components_prop(font, component, glyph):
        class SimpleProp(Glyph):
            components = property(lambda self: [])

        simple = SimpleProp()
        simple.__dict__.update(font['glyf']['H'].__dict__)
        font['glyf']['H'] = simple

    normal_forms = (
        ('通常コンポーネント', lambda f, c, g: None),
        ('アンカー形', anchor_normal),
        ('transform 0.5',
         lambda f, c, g: setattr(
             c, 'transform', [[0.5, 0], [0, 0.5]])),
        ('float x', lambda f, c, g: setattr(c, 'x', 10.4)),
        ('上書きなしサブクラス',
         lambda f, c, g: setattr(
             g, 'components', [comp(cls=GoodComp)])),
        ('同一関数compile再代入',
         lambda f, c, g: setattr(
             g, 'components', [comp(cls=SameCompile)])),
        ('クラス属性の欄',
         lambda f, c, g: setattr(g, 'components',
                                 [ClassFields()])),
        ('components tuple',
         lambda f, c, g: setattr(g, 'components', (c,))),
        ('クラス属性components (正常)',
         class_components_good),
        ('グリフ上書きなしサブクラス', glyph_subclass),
        ('getComponentInfo等影のみ', uncalled_shadow),
        ('__eq__上書きのみ',
         lambda f, c, g: setattr(
             g, 'components', [comp(cls=BadEq)])),
        ('単純グリフcomponentsプロパティ空列',
         simple_components_prop),
        ('予約flagsビット',
         lambda f, c, g: setattr(c, 'flags', 0xE000)),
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

    # 生データ形・lazy・stub・対象限定入口は維持する。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td)
        raw = font['glyf']['A'].compile(font['glyf'])
        raw_glyph = Glyph()
        raw_glyph.numberOfContours = -1
        raw_glyph.xMin, raw_glyph.yMin = 110, 0
        raw_glyph.xMax, raw_glyph.yMax = 910, 1400
        raw_glyph.data = raw
        font['glyf']['A'] = raw_glyph
        try:
            mp.make_plan(font, mp.ModifyConfig(), mp.Payload())
            out = str(Path(td) / 'out.ttf')
            font.save(out)
            reloaded = TTFont(out)
            ok = reloaded['glyf']['A'].components[0].x == 10
        except Exception:
            ok = False
        check('生データ形複合 -> make_plan受理・保存保持', ok)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td)
        path = str(Path(td) / 'comp.ttf')
        font.save(path)
        lazy = TTFont(path, lazy=True, recalcBBoxes=False)
        _order = lazy.getGlyphOrder()
        check('lazy未実体化 -> 本判定受理・glyf未実体化',
              mp._check_table_entities(lazy) is None
              and 'glyf' not in lazy.tables)
        mp.plan_bases(lazy, mp.ModifyConfig(), False)
        check('lazy -> plan_bases受理', True)
    stub = SimpleNamespace(tables={'glyf': SimpleNamespace(
        glyphs={'A': SimpleNamespace(components=[
            SimpleNamespace(
                glyphName='H', flags=0, x=10, y=0,
                compile=evil_compile)])})})
    check('stub形 -> 本判定受理 (既存境界)',
          mp._check_table_entities(stub) is None)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, shadow_evil)
        check('compile影 -> extract受理 (既存境界)',
              gen.extract_outline(font, 1)[0] == RECT_H)
        check('compile影 -> cap_height_ref受理 (既存境界)',
              gen.cap_height_ref(font) == 1400)

    # --- 実フォント (複合持ち、誤拒否なし) ---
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
        composites = 0
        components = 0
        for glyph_name in font.getGlyphOrder():
            glyph = glyf[glyph_name]
            glyph.expand(glyf)
            if getattr(glyph, 'numberOfContours', None) == -1:
                composites += 1
                components += len(glyph.components)
        try:
            mp.plan_bases(font, mp.ModifyConfig(), False)
            ok = True
        except Exception:
            ok = False
        check(f'{label} 複合展開 -> plan_bases受理', ok,
              f'(composites={composites} '
              f'components={components})')
        if label != 'LiberationSerif':
            # LiberationSerif の program 経路は serif 系
            # TH067 (ユーザー裁定待ち) で止まる既存境界のため
            # 本判定の誤拒否確認には使わない。
            prog = srcmod.program_from_source(font, GLYPH_SRC)
            check(f'{label} 複合展開 -> program受理',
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
