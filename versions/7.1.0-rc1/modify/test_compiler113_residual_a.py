#!/usr/bin/env python3
"""compiler113 系統A: グリフ実体の compile 上書き/構築形。

compiler112 残FAIL「グリフ実体の compile 上書き」を是正した。
実測 (是正前、3グリフ合成フォントの展開済み構築形): H の
compile インスタンス影・compileCoordinates 影・
compileComponents 影、compile を上書きする Glyph
サブクラス、compile を持つ構築形 (Glyph でない実体) は、
戻り値が走査した輪郭と別内容・状態依存でも plan_bases・
make_plan・apply_modify・generate_payload・
program_from_source の全入口を受理し保存内容が乖離し、
戻り値が str・例外を投げる形は全入口受理・保存時未捕捉
例外となった。生データ形の compile 影は計画・生成系では
生データ併存の既存 TH070 で止まっていたが、
program_from_source では受理され保存内容が乖離した。

是正は、判定で対象の compile を呼ばず (任意コード実行・
副作用・呼ぶたびに変わる戻り値を避ける)、実体化済み glyf
の全グリフについて、実体が Glyph のインスタンスである
こと、属性取得・辞書差し替え・compile /
compileCoordinates / compileComponents のインスタンス影が
ないこと (適用・保存段が設置する内部影だけは識別子と対の
保持データで認める)、クラスの各メソッドが Glyph のもの
(同一オブジェクト) で出自が一致することを、既存コード
TH070 (新規診断なし) で全入口・部分変更前に確かめること
である。上書きのないサブクラス・同一関数のクラス再代入・
内部影・stub 形・lazy 未実体化・対象限定入口の既存受理は
維持する。compile が内部で呼ぶ補助メソッドの上書き、
テーブル内部部品の compile 上書き、出自・識別子まで偽る
差し替えは残FAIL。正常入力の生成バイトは不変 (合成入力
673015a6643118e7…、DejaVuSans Modify Align
a44655de8212… は compiler83〜112 と一致)。システム
フォントの誤拒否0確認は報告参照。失敗は FAIL 明示・非0
終了。GA・凍結・完了宣言ではない。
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
from fontTools.ttLib import TTFont  # noqa: E402
from fontTools.ttLib.tables._g_l_y_f import (  # noqa: E402
    Glyph, GlyphComponent)

RESULTS: list[tuple[str, bool, str]] = []
MALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
          'Baseline.AlignToGrid();')
GLYPH_SRC = f'glyph("A") {{ {MALIGN} }}'
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
DEJAVU_MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
NOTO_MONO = '/usr/share/fonts/truetype/noto/NotoMono-Regular.ttf'
NOTO_EMOJI = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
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
    except (gen.GenerateError, mp.ModifyError) as e:
        check(label, e.code == mp.TH070
              and all(n in e.message for n in needles),
              f"({e.code}: {e.message})")
    except Exception as e:  # 未捕捉例外は FAIL として明示
        check(label, False, f'(未捕捉 {type(e).__name__}: {e})')


def make_font(td, mutate=lambda f: None, form='expanded'):
    base = str(Path(td) / 'base.ttf')
    build_base(base)
    if form == 'lazy':
        font = TTFont(base, lazy=True, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        mutate(font)
        return font
    font = TTFont(base, recalcBBoxes=False)
    _order = font.getGlyphOrder()
    for tag in list(font.keys()):
        _table = font[tag]
    if form in ('expanded', 'reader'):
        for name in font.getGlyphOrder():
            _glyph = font['glyf'][name]
    if form != 'reader':
        font.reader = None
    mutate(font)
    return font


def replace_glyph(cls, name='H'):
    def mutate(font):
        old = font['glyf'].glyphs[name]
        glyph = cls()
        glyph.__dict__.clear()
        glyph.__dict__.update(old.__dict__)
        font['glyf'].glyphs[name] = glyph
    return mutate


class EvilGlyph(Glyph):
    def compile(self, glyfTable, recalcBBoxes=True,
                boundsDone=None):
        self.calls = getattr(self, 'calls', 0) + 1
        return b'EVIL'


class PlainGlyph(Glyph):
    pass


class DuckGlyph:
    """compile 構築形。判定で呼ばれてはならない。"""

    def __init__(self, old):
        self.__dict__.update(old.__dict__)
        self.calls = 0

    def compile(self, glyfTable=None, recalcBBoxes=True,
                boundsDone=None, **kwargs):
        self.calls += 1
        return b'EVIL'

    def isComposite(self):
        return False

    def expand(self, glyfTable):
        pass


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

    def accepted(label, mutate, form='expanded'):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, mutate, form=form)
            try:
                mp.make_plan(font, mp.ModifyConfig(), mp.Payload())
                ok = True
            except Exception:
                ok = False
            check(label, ok)

    def shadow(method, value, name='H'):
        def mutate(font):
            setattr(font['glyf'].glyphs[name], method, value)
        return mutate

    # --- 正常形 (展開済み) は全入口で受理する ---
    for entry_label, entry in entries:
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td)
            try:
                entry(font)
                ok = True
            except Exception:
                ok = False
            check(f'正常形 展開済みグリフ -> {entry_label} 受理', ok)

    # --- compile インスタンス影は全入口で TH070 ---
    calls = [0]

    def evil_compile(glyfTable=None, recalcBBoxes=True,
                     boundsDone=None, **kwargs):
        calls[0] += 1
        return b'EVIL'

    for entry_label, entry in entries:
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, shadow('compile', evil_compile))
            expect_th070(
                f'H compile影 -> {entry_label} TH070',
                lambda font=font, entry=entry: entry(font),
                "グリフ 'H' の compile が上書きされており")
    check('H compile影 -> 判定で呼ばない', calls[0] == 0)

    # --- compileCoordinates 影も全入口で TH070 ---
    for entry_label, entry in entries:
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, shadow(
                'compileCoordinates', lambda **kwargs: b'EVIL'))
            expect_th070(
                f'H compileCoordinates影 -> {entry_label} TH070',
                lambda font=font, entry=entry: entry(font),
                "グリフ 'H' の compileCoordinates が上書きされており")

    # --- サブクラス compile 上書きも全入口で TH070 ---
    for entry_label, entry in entries:
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, replace_glyph(EvilGlyph))
            expect_th070(
                f'H サブクラスcompile上書き -> {entry_label} TH070',
                lambda font=font, entry=entry: entry(font),
                "グリフ 'H' の compile が上書きされており")

    # --- compile 構築形 (Glyph でない実体) も全入口で TH070 ---
    ducks = []

    def duck(font):
        glyph = DuckGlyph(font['glyf'].glyphs['H'])
        ducks.append(glyph)
        font['glyf'].glyphs['H'] = glyph

    for entry_label, entry in entries:
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, duck)
            expect_th070(
                f'H compile構築形 -> {entry_label} TH070',
                lambda font=font, entry=entry: entry(font),
                "グリフ 'H' の実体がグリフでなく")
    check('H compile構築形 -> 判定で呼ばない',
          all(g.calls == 0 for g in ducks))

    # --- 上書きの変種 (make_plan) ---
    class BadReturn(Glyph):
        def compile(self, glyfTable, recalcBBoxes=True,
                    boundsDone=None):
            return 'ab'

    class Raiser(Glyph):
        def compile(self, glyfTable, recalcBBoxes=True,
                    boundsDone=None):
            raise RuntimeError('boom')

    class PropGlyph(Glyph):
        @property
        def compile(self):
            return lambda *args, **kwargs: b'EVIL'

    class EvilDescriptor:
        def __init__(self):
            self.calls = 0

        def __get__(self, obj, objtype=None):
            self.calls += 1
            return lambda *args, **kwargs: b'EVIL'

    descriptor = EvilDescriptor()

    class DescGlyph(Glyph):
        compile = descriptor

    class DuckMixin:
        def compile(self, glyfTable, recalcBBoxes=True,
                    boundsDone=None):
            return b'EVIL'

    class MixinGlyph(DuckMixin, Glyph):
        pass

    class CoordGlyph(Glyph):
        def compileCoordinates(self, **kwargs):
            return b'EVIL'

    class CompGlyph(Glyph):
        def compileComponents(self, glyfTable):
            return b'EVIL'

    class ForgedGlyph(Glyph):
        def compile(self, glyfTable, recalcBBoxes=True,
                    boundsDone=None):
            return b'EVIL'

    ForgedGlyph.__module__ = 'fontTools.ttLib.tables._g_l_y_f'

    def stateful(font):
        count = [0]

        def compile_(glyfTable=None, recalcBBoxes=True,
                     boundsDone=None, **kwargs):
            count[0] += 1
            return b'EVIL%d' % count[0]

        font['glyf'].glyphs['H'].compile = compile_

    def composite_shadow(font):
        glyph = Glyph()
        glyph.numberOfContours = -1
        glyph.xMin, glyph.yMin = 200, 0
        glyph.xMax, glyph.yMax = 800, 700
        component = GlyphComponent()
        component.glyphName = 'A'
        component.x = 0
        component.y = 0
        component.flags = 0x0004 | 0x0002
        glyph.components = [component]
        glyph.compileComponents = lambda glyfTable: b'EVIL'
        font['glyf'].glyphs['H'] = glyph

    for label, mutate, needle in (
            ('戻り値strサブクラス', replace_glyph(BadReturn),
             "の compile が上書きされており"),
            ('例外サブクラス', replace_glyph(Raiser),
             "の compile が上書きされており"),
            ('プロパティ', replace_glyph(PropGlyph),
             "の compile が上書きされており"),
            ('記述子', replace_glyph(DescGlyph),
             "の compile が上書きされており"),
            ('多重継承duck優先', replace_glyph(MixinGlyph),
             "の compile が上書きされており"),
            ('偽モジュール', replace_glyph(ForgedGlyph),
             "の compile が上書きされており"),
            ('compileCoordinatesサブクラス',
             replace_glyph(CoordGlyph),
             "の compileCoordinates が上書きされており"),
            ('compileComponentsサブクラス',
             replace_glyph(CompGlyph),
             "の compileComponents が上書きされており"),
            ('状態依存影', stateful,
             "の compile が上書きされており"),
            ('影None', shadow('compile', None),
             "の compile が上書きされており"),
            ('影bytearray戻り値',
             shadow('compile', lambda *a, **k: bytearray(b'EVIL')),
             "の compile が上書きされており"),
            ('単純形compileComponents影',
             shadow('compileComponents', lambda glyfTable: b'EVIL'),
             "の compileComponents が上書きされており"),
            ('複合形compileComponents影', composite_shadow,
             "の compileComponents が上書きされており")):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, mutate)
            expect_th070(
                f'H compile上書き{label} -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                needle)
    check('H compile記述子 -> 判定で呼ばない',
          descriptor.calls == 0)

    # 非対象グリフ (.notdef・A) の影も止める。
    for name in ('.notdef', 'A'):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, shadow('compile', evil_compile,
                                        name=name))
            expect_th070(
                f'{name} compile影 -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                f"グリフ {name!r} の compile が上書きされており")

    # Glyph 自体への差し替え (出自不一致) も止める。
    # 合成フォント生成自体が Glyph.compile を使うため、
    # 生成後に差し替える。
    for method in ('compile', 'compileCoordinates'):
        original = vars(Glyph)[method]
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td)
            try:
                setattr(Glyph, method,
                        lambda self, *args, **kwargs: b'EVIL')
                expect_th070(
                    f'H Glyph.{method}差し替え -> make_plan TH070',
                    lambda font=font: mp.make_plan(
                        font, mp.ModifyConfig(), mp.Payload()),
                    f"の {method} が上書きされており")
            finally:
                setattr(Glyph, method, original)

    # --- 属性取得・辞書差し替えの上書き ---
    class GetAttrGlyph(Glyph):
        def __getattribute__(self, name):
            return object.__getattribute__(self, name)

    class GetAttr2Glyph(Glyph):
        def __getattr__(self, name):
            return None

    class EvilDict(dict):
        pass

    def dict_swap(font):
        glyph = font['glyf'].glyphs['H']
        glyph.__dict__ = EvilDict(glyph.__dict__)

    for label, mutate, needle in (
            ('__getattribute__', replace_glyph(GetAttrGlyph),
             "グリフ 'H' の属性取得が上書きされており"),
            ('__getattr__', replace_glyph(GetAttr2Glyph),
             "グリフ 'H' の属性取得が上書きされており"),
            ('辞書差し替え', dict_swap,
             "グリフ 'H' の実体がグリフでなく")):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, mutate)
            expect_th070(
                f'H 属性取得{label} -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                needle)

    # 内部影の識別子を文字列で偽った形・対の保持データが
    # 無い形は内部設置と認めない。
    def forged_marker(font):
        def compile_(glyfTable=None, recalcBBoxes=True,
                     boundsDone=None, **kwargs):
            return b'EVIL'
        compile_._ts_internal_glyph_compile = 'zero-contour'
        glyph = font['glyf'].glyphs['H']
        glyph._ts_zero_contour_raw = b'EVIL'
        glyph.compile = compile_

    def marker_without_raw(font):
        def compile_(glyfTable=None, recalcBBoxes=True,
                     boundsDone=None, **kwargs):
            return b'EVIL'
        compile_._ts_internal_glyph_compile = \
            mp._INTERNAL_GLYPH_COMPILE
        font['glyf'].glyphs['H'].compile = compile_

    for label, mutate in (('識別子文字列偽装', forged_marker),
                          ('保持データなし', marker_without_raw)):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, mutate)
            expect_th070(
                f'H 内部影{label} -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                "の compile が上書きされており")

    # --- 生データ形・reader 残存形・lazy 形も同一境界 ---
    for entry_label, entry in entries:
        needle = "の compile が上書きされており"
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, shadow('compile', evil_compile),
                             form='raw')
            expect_th070(
                f'H 生データcompile影 -> {entry_label} TH070',
                lambda font=font, entry=entry: entry(font),
                needle)
    for entry_label, entry in (entries[0], entries[1], entries[4]):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, shadow('compile', evil_compile),
                             form='reader')
            glyph = font['glyf'].glyphs['H']
            expect_th070(
                f'H compile影 reader残存 -> {entry_label} TH070',
                lambda font=font, entry=entry: entry(font),
                "の compile が上書きされており")
            check(f'H compile影 reader残存 -> {entry_label} '
                  '拒否で復活なし',
                  font['glyf'].glyphs['H'] is glyph)
    with tempfile.TemporaryDirectory() as td:
        def lazy_shadow(font):
            glyph = font['glyf']['H']
            glyph.compile = evil_compile
        font = make_font(td, lazy_shadow, form='lazy')
        expect_th070('H compile影 lazy実体化 -> make_plan TH070',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     "の compile が上書きされており")
    if Path(DEJAVU).is_file():
        font = TTFont(DEJAVU, lazy=True, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        mp._check_glyph_compile(font)
        check('lazy 未実体化 -> 本判定受理・glyf未実体化',
              'glyf' not in font.tables)

    # 優先順・部分変更なし。
    with tempfile.TemporaryDirectory() as td:
        def mutate(font):
            font['glyf'].glyphs['H'].compile = evil_compile
            font.tables['hmtx'] = None
        font = make_font(td, mutate)
        expect_th070('H compile影+hmtx実体None -> make_plan は'
                     '必須文面',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     '必須テーブル hmtx の実体が None')
    with tempfile.TemporaryDirectory() as td:
        def mutate(font):
            font['glyf'].glyphs['H'].compile = evil_compile
            font['glyf'].glyphs['EXTRA'] = \
                font['glyf'].glyphs['A']
        font = make_font(td, mutate)
        # H 自体の compile 影が先に立つ (余分項目だけの形は
        # compiler93 の余分項目文面を維持する)。
        expect_th070('H compile影+余分項目 -> make_plan は'
                     'compile上書き文面',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'compile が上書きされており')
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, shadow('compile', evil_compile))
        before_keys = set(font.keys())
        before_order = list(font.getGlyphOrder())
        glyph = font['glyf'].glyphs['H']
        expect_th070('H compile影 -> apply_modify TH070 '
                     '(部分変更なし確認用)',
                     lambda: mp.apply_modify(
                         font, mp.ModifyConfig(), mp.Payload(), plan),
                     'compile が上書きされており')
        check('apply_modify 拒否でテーブル集合・グリフ順・'
              'グリフ実体不変',
              set(font.keys()) == before_keys
              and list(font.getGlyphOrder()) == before_order
              and font['glyf'].glyphs['H'] is glyph)

    # --- 正当な形・既存受理は維持する ---
    class SameGlyph(Glyph):
        compile = Glyph.compile
        compileCoordinates = Glyph.compileCoordinates
        compileComponents = Glyph.compileComponents

    def zero_contour(font):
        raw = struct.pack('>hhhhhH', 0, 0, 0, 0, 0, 2) + b'\x00\x00'
        mp._install_zero_contour_preservation(
            font['glyf'].glyphs['.notdef'], raw)

    def fast_compile(font):
        font['glyf'].glyphs['H']._ts_fast_expanded = True
        mp._install_fast_glyph_compile(font)

    def splice(font):
        mp._install_glyph_instruction_splice(
            font['glyf'].glyphs['H'], b'')

    accepted('H サブクラス上書きなし -> make_plan 受理',
             replace_glyph(PlainGlyph))
    accepted('H 同一関数クラス再代入 -> make_plan 受理',
             replace_glyph(SameGlyph))
    accepted('内部影 輪郭数0保持 -> make_plan 受理', zero_contour)
    accepted('内部影 高速compileCoordinates -> make_plan 受理',
             fast_compile)
    accepted('内部影 命令長splice -> make_plan 受理', splice)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, replace_glyph(PlainGlyph))
        mp.apply_modify(font, mp.ModifyConfig(), mp.Payload(),
                        mp.make_plan(font, mp.ModifyConfig(),
                                     mp.Payload()))
        out = str(Path(td) / 'out.ttf')
        font.save(out)
        reloaded = TTFont(out)
        check('H サブクラス上書きなし -> 保存・再読込で輪郭保持',
              reloaded['glyf']['H'].numberOfContours == 1)
    check('stub 辞書形 -> 本判定受理 (維持)',
          mp._check_glyph_compile({'glyf': None}) is None)
    check('stub tables形 -> 本判定受理 (維持)',
          mp._check_glyph_compile(SimpleNamespace(
              tables={'glyf': SimpleNamespace(
                  glyphs={'H': DuckGlyph(Glyph())})})) is None)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, shadow('compile', evil_compile))
        check('H compile影 -> extract 受理 (既存境界)',
              gen.extract_outline(font, 1)[0] == RECT_H)
        check('H compile影 -> cap_height_ref 受理 (既存境界)',
              gen.cap_height_ref(font) == 1400)
        check('H compile影 -> glyph_point_count 受理 (既存境界)',
              mp.glyph_point_count(font, 1) == 4)
    if Path(DEJAVU).is_file():
        check('正常形 -> open_input 受理',
              mp.open_input(DEJAVU) is not None)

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
        for tag in list(font.keys()):
            if tag != 'GlyphOrder':
                _table = font[tag]
        mp._check_glyph_compile(font)
        check(f'{label} 全グリフ本判定・plan_bases 受理',
              mp.plan_bases(font, mp.ModifyConfig(), False)
              is not None,
              f"(numGlyphs={font['maxp'].numGlyphs})")
    if Path(NOTO_EMOJI).is_file():
        expect_th070('NotoColorEmoji (glyf無し) -> open_input TH070',
                     lambda: mp.open_input(NOTO_EMOJI),
                     '必須テーブル glyf がない')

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
