#!/usr/bin/env python3
"""compiler115 系統A: cmap サブテーブルの compile 上書き。

compiler112〜114 残FAIL「テーブル内部部品の compile
上書き」のうち、必須テーブル cmap のサブテーブルを是正した。
対象は compile と、保存・判定経路が内部で呼ぶ補助メソッド
(decompile・decompileHeader・ensureDecompiled・isUnicode・
__lt__・__getattr__、形式2の setIDDelta、形式12/13の
_computeGIDs・_IsInSameRun・_format_step) である。

実測 (是正前、3グリフ合成フォントの展開済み構築形):
形式4サブテーブルの compile インスタンス影 (別対応を返す)・
compile を上書きするサブクラスは plan_bases・make_plan・
apply_modify・generate_payload・program_from_source の
全入口を受理し、判定で走査した cmap 辞書と保存内容が
乖離した。戻り値が str・例外を投げる compile 影も全入口
受理・保存時未捕捉例外となった。生データ形の decompile・
ensureDecompiled 影 (別対応を設定) も全入口受理・保存
内容乖離となった。

是正は、判定で対象の compile 等を呼ばず (任意コード実行・
副作用・呼ぶたびに変わる戻り値を避ける)、実体化済み cmap の
全サブテーブルについて対象メソッドのインスタンス影がない
ことと、クラスの各メソッドが正規クラスが継承するもの
(同一オブジェクト) で出自が一致することを、既存コード
TH070 (新規診断なし) で全入口・部分変更前に確かめることで
ある。形式とクラスの不一致・tables が列でない形等の既存
文面は維持する。上書きのないサブクラス・同一関数のクラス
再代入・DefaultTable 生バイト列形・stub 形・lazy
未実体化・対象限定入口の既存受理は維持する。cmap テーブル
自体の補助メソッド上書き、cmap 以外のテーブル内部部品の
compile 上書き、判定・保存経路で呼ばれないメソッド
(toXML 等) の上書き、出自まで偽る差し替えは残FAIL。
正常入力の生成バイトは不変 (合成入力
673015a6643118e7…、DejaVuSans Modify Align
a44655de8212… は compiler83〜114 と一致)。システム
フォントの誤拒否0確認は報告参照。失敗は FAIL 明示・非0
終了。GA・凍結・完了宣言ではない。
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
from fontTools.ttLib.tables.DefaultTable import DefaultTable  # noqa: E402
from fontTools.ttLib.tables._c_m_a_p import (  # noqa: E402
    CmapSubtable, cmap_format_12, cmap_format_4)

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
AUX_METHODS = ('decompile', 'decompileHeader',
               'ensureDecompiled', 'isUnicode', '__lt__',
               '__getattr__')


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
        for subtable in font['cmap'].tables:
            subtable.ensureDecompiled()
        for name in font.getGlyphOrder():
            _glyph = font['glyf'][name]
    if form != 'reader':
        font.reader = None
    mutate(font)
    return font


def replace_subtable(cls, index=0):
    def mutate(font):
        old = font['cmap'].tables[index]
        subtable = cls.__new__(cls)
        subtable.__dict__.clear()
        subtable.__dict__.update(old.__dict__)
        font['cmap'].tables[index] = subtable
    return mutate


def add_subtable(fmt, shadow=None):
    def mutate(font):
        subtable = CmapSubtable.newSubtable(fmt)
        subtable.platformID = 0
        subtable.platEncID = 3
        subtable.language = 0
        subtable.data = None
        if fmt == 14:
            subtable.cmap = {}
            subtable.uvsDict = {}
        else:
            subtable.cmap = {0x41: 'A', 0x48: 'H'}
        if shadow is not None:
            setattr(subtable, shadow, lambda *a, **k: b'EVIL')
        font['cmap'].tables.append(subtable)
    return mutate


class PlainSub(cmap_format_4):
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

    def shadow(method, value, index=0):
        def mutate(font):
            setattr(font['cmap'].tables[index], method, value)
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
            check(f'正常形 展開済みcmap -> {entry_label} 受理', ok)

    # --- compile 影は全入口で TH070・判定で呼ばない ---
    calls = [0]

    def evil_compile(font):
        subtable = font['cmap'].tables[0]
        original = subtable.compile

        def compile(ttFont):
            calls[0] += 1
            saved = dict(subtable.cmap)
            subtable.cmap = {0x48: 'A', 0x41: 'H'}
            try:
                return original(ttFont)
            finally:
                subtable.cmap = saved
        subtable.compile = compile

    for entry_label, entry in entries:
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, evil_compile)
            expect_th070(
                f'形式4 compile影 -> {entry_label} TH070',
                lambda font=font, entry=entry: entry(font),
                'cmap サブテーブル0 形式4 の compile が'
                '上書きされており')
    check('形式4 compile影 -> 判定で呼ばない', calls[0] == 0)

    # --- 補助メソッド影も TH070 (make_plan) ---
    for method in AUX_METHODS:
        with tempfile.TemporaryDirectory() as td:
            font = make_font(
                td, shadow(method, lambda *a, **k: None))
            expect_th070(
                f'形式4 {method}影 -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                f'形式4 の {method} が上書きされており')
    # 形式12 (2番目のサブテーブル) の形式別補助・刻み。
    for method in ('_computeGIDs', '_IsInSameRun',
                   '_format_step'):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(
                td, shadow(method, lambda *a, **k: None, index=1))
            expect_th070(
                f'形式12 {method}影 -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                f'形式12 の {method} が上書きされており')
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, add_subtable(2, shadow='setIDDelta'))
        expect_th070(
            '形式2 setIDDelta影 -> make_plan TH070',
            lambda: mp.make_plan(font, mp.ModifyConfig(),
                                 mp.Payload()),
            '形式2 の setIDDelta が上書きされており')

    # --- 全形式の compile 影も TH070 (make_plan) ---
    for fmt in (0, 2, 4, 6, 12, 13, 14):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, add_subtable(fmt, shadow='compile'))
            expect_th070(
                f'追加形式{fmt} compile影 -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                f'形式{fmt} の compile が上書きされており')

    # --- 上書きの変種 (make_plan) ---
    class EvilCompileSub(cmap_format_4):
        def compile(self, ttFont):
            return b'EVIL'

    class EvilUnicodeSub(cmap_format_4):
        def isUnicode(self):
            return False

    class PropSub(cmap_format_4):
        compile = property(lambda self: lambda ttFont: b'EVIL')

    class Descriptor:
        def __init__(self):
            self.calls = 0

        def __get__(self, obj, objtype=None):
            self.calls += 1
            raise RuntimeError('記述子が呼ばれた')

    descriptor = Descriptor()

    class DescSub(cmap_format_4):
        compile = descriptor

    class DuckMixin:
        def compile(self, ttFont):
            return b'EVIL'

    class MixinSub(DuckMixin, cmap_format_4):
        pass

    class ForgedSub(cmap_format_4):
        def compile(self, ttFont):
            return b'EVIL'
    ForgedSub.compile.__module__ = cmap_format_4.__module__

    class GetAttrSub(cmap_format_4):
        def __getattribute__(self, name):
            return object.__getattribute__(self, name)

    class WrongStepSub(cmap_format_12):
        _format_step = 0

    state_calls = [0]

    def stateful_compile(font):
        subtable = font['cmap'].tables[0]
        original = subtable.compile

        def compile(ttFont):
            state_calls[0] += 1
            return original(ttFont)
        subtable.compile = compile

    def correct_compile(font):
        subtable = font['cmap'].tables[0]
        original = subtable.compile
        subtable.compile = lambda ttFont: original(ttFont)

    for label, mutate, needle in (
            ('サブクラスcompile',
             replace_subtable(EvilCompileSub),
             'の compile が上書きされており'),
            ('サブクラスisUnicode',
             replace_subtable(EvilUnicodeSub),
             'の isUnicode が上書きされており'),
            ('プロパティ', replace_subtable(PropSub),
             'の compile が上書きされており'),
            ('記述子', replace_subtable(DescSub),
             'の compile が上書きされており'),
            ('多重継承duck優先', replace_subtable(MixinSub),
             'の compile が上書きされており'),
            ('偽モジュール', replace_subtable(ForgedSub),
             'の compile が上書きされており'),
            ('属性取得サブクラス', replace_subtable(GetAttrSub),
             'の属性取得が上書きされており'),
            ('属性取得影',
             shadow('__getattribute__', lambda name: None),
             'の属性取得が上書きされており'),
            ('形式12刻みクラス差し替え',
             replace_subtable(WrongStepSub, index=1),
             'の _format_step が上書きされており'),
            ('正戻り影', correct_compile,
             'の compile が上書きされており'),
            ('例外影',
             shadow('compile',
                    lambda ttFont: (_ for _ in ()).throw(
                        RuntimeError('compile影'))),
             'の compile が上書きされており'),
            ('状態依存影', stateful_compile,
             'の compile が上書きされており'),
            ('非callable影', shadow('compile', b'EVIL'),
             'の compile が上書きされており')):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, mutate)
            expect_th070(
                f'形式4 上書き{label} -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                needle)
    check('形式4 compile記述子 -> 判定で呼ばない',
          descriptor.calls == 0)
    check('形式4 compile状態依存影 -> 判定で呼ばない',
          state_calls[0] == 0)

    # 2番目 (形式12) の compile 影も止める。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, shadow('compile', lambda ttFont: b'EVIL', index=1))
        expect_th070(
            '形式12 compile影 -> make_plan TH070',
            lambda: mp.make_plan(font, mp.ModifyConfig(),
                                 mp.Payload()),
            'cmap サブテーブル1 形式12 の compile が'
            '上書きされており')

    # 正規クラス自体への差し替え (出自不一致) も止める。
    # 合成フォント生成自体が compile を使うため生成後に差し替える。
    for cls, method in ((cmap_format_4, 'compile'),
                        (CmapSubtable, 'isUnicode')):
        original = vars(cls)[method]
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td)
            try:
                setattr(cls, method,
                        lambda self, *args, **kwargs: b'EVIL')
                expect_th070(
                    f'{cls.__name__}.{method}差し替え -> '
                    'make_plan TH070',
                    lambda font=font: mp.make_plan(
                        font, mp.ModifyConfig(), mp.Payload()),
                    f'の {method} が上書きされており')
            finally:
                setattr(cls, method, original)

    # --- 生データ形・reader 残存形・lazy 形も同一境界 ---
    for entry_label, entry in entries:
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, evil_compile, form='raw')
            expect_th070(
                f'形式4 生データcompile影 -> {entry_label} TH070',
                lambda font=font, entry=entry: entry(font),
                'の compile が上書きされており')
    for entry_label, entry in (entries[0], entries[1], entries[4]):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, evil_compile, form='reader')
            subtable = font['cmap'].tables[0]
            expect_th070(
                f'形式4 compile影 reader残存 -> {entry_label} TH070',
                lambda font=font, entry=entry: entry(font),
                'の compile が上書きされており')
            check(f'形式4 compile影 reader残存 -> {entry_label} '
                  '拒否で復活なし',
                  font['cmap'].tables[0] is subtable)
    with tempfile.TemporaryDirectory() as td:
        def lazy_shadow(font):
            font['cmap'].tables[0].compile = \
                lambda ttFont: b'EVIL'
        font = make_font(td, lazy_shadow, form='lazy')
        expect_th070('形式4 compile影 lazy実体化 -> make_plan TH070',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'の compile が上書きされており')
    if Path(DEJAVU).is_file():
        font = TTFont(DEJAVU, lazy=True, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        mp._check_cmap_subtable_compile(font)
        check('lazy 未実体化 -> 本判定受理・cmap未実体化',
              'cmap' not in font.tables)

    # 優先順・既存文面・部分変更なし。
    with tempfile.TemporaryDirectory() as td:
        def mutate(font):
            evil_compile(font)
            font.tables['hmtx'] = None
        font = make_font(td, mutate)
        expect_th070('形式4 compile影+hmtx実体None -> make_plan は'
                     '必須文面',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     '必須テーブル hmtx の実体が None')
    with tempfile.TemporaryDirectory() as td:
        def mutate(font):
            evil_compile(font)
            font['cmap'].compile = lambda ttFont: b'EVIL'
        font = make_font(td, mutate)
        expect_th070('cmap compile影+形式4 compile影 -> make_plan '
                     'はテーブル文面が先',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'テーブル cmap の compile が上書きされており')
    with tempfile.TemporaryDirectory() as td:
        def mutate(font):
            font['cmap'].tables[0].format = 12
            font['cmap'].tables[0].compile = \
                lambda ttFont: b'EVIL'
        font = make_font(td, mutate)
        expect_th070('形式12宣言+形式4クラス+compile影 -> '
                     'make_plan は既存クラス不一致文面',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     '形式12 とクラスが一致せず')
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, lambda f: setattr(f['cmap'], 'tables',
                                  tuple(f['cmap'].tables)))
        expect_th070('cmap.tables tuple -> make_plan は既存文面',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'cmap.tables が列でなく')
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, evil_compile)
        before_keys = set(font.keys())
        before_order = list(font.getGlyphOrder())
        subtable = font['cmap'].tables[0]
        expect_th070('形式4 compile影 -> apply_modify TH070 '
                     '(部分変更なし確認用)',
                     lambda: mp.apply_modify(
                         font, mp.ModifyConfig(), mp.Payload(), plan),
                     'の compile が上書きされており')
        check('apply_modify 拒否でテーブル集合・グリフ順・'
              'サブテーブル実体不変',
              set(font.keys()) == before_keys
              and list(font.getGlyphOrder()) == before_order
              and font['cmap'].tables[0] is subtable)

    # --- 正当な形・既存受理は維持する ---
    class SameSub(cmap_format_4):
        pass
    for _method in ('compile', 'decompile', 'decompileHeader',
                    'ensureDecompiled', 'isUnicode', '__lt__',
                    '__getattr__'):
        for _cls in cmap_format_4.__mro__:
            if _method in vars(_cls):
                setattr(SameSub, _method, vars(_cls)[_method])
                break

    class SameStepSub(cmap_format_12):
        _format_step = 1

    def raw_cmap_table(font):
        raw = font['cmap'].compile(font)
        table = DefaultTable('cmap')
        table.data = raw
        font.tables['cmap'] = table

    accepted('形式4 サブクラス上書きなし -> make_plan 受理',
             replace_subtable(PlainSub))
    accepted('形式4 同一関数クラス再代入 -> make_plan 受理',
             replace_subtable(SameSub))
    accepted('形式12 _format_step同値クラス再代入 -> '
             'make_plan 受理',
             replace_subtable(SameStepSub, index=1))
    accepted('cmap DefaultTable生バイト列形 -> make_plan 受理',
             raw_cmap_table)
    # 判定・保存経路で呼ばれないメソッドの影は既存受理を維持する
    # (残FAILとして明示する境界)。
    for method in ('toXML', 'fromXML', 'getEncoding', 'isSymbol'):
        accepted(f'形式4 {method}影 -> make_plan 受理 (既存境界)',
                 shadow(method, lambda *a, **k: None))
    accepted('H getComponentNames影 -> make_plan 受理 (既存境界)',
             lambda f: setattr(f['glyf'].glyphs['H'],
                               'getComponentNames',
                               lambda glyfTable: ['ZZZ']))
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, replace_subtable(PlainSub))
        mp.apply_modify(font, mp.ModifyConfig(), mp.Payload(),
                        mp.make_plan(font, mp.ModifyConfig(),
                                     mp.Payload()))
        out = str(Path(td) / 'out.ttf')
        font.save(out)
        reloaded = TTFont(out)
        check('形式4 サブクラス上書きなし -> 保存・再読込で対応保持',
              reloaded.getBestCmap() == {0x41: 'A', 0x48: 'H'})
    check('stub 辞書形 -> 本判定受理 (維持)',
          mp._check_cmap_subtable_compile({'cmap': None}) is None)
    check('stub tables形 -> 本判定受理 (維持)',
          mp._check_cmap_subtable_compile(SimpleNamespace(
              tables={'cmap': SimpleNamespace(
                  tables=[SimpleNamespace()])})) is None)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, evil_compile)
        check('形式4 compile影 -> extract 受理 (既存境界)',
              gen.extract_outline(font, 1)[0] == RECT_H)
        check('形式4 compile影 -> cap_height_ref 受理 (既存境界)',
              gen.cap_height_ref(font) == 1400)
        check('形式4 compile影 -> glyph_point_count 受理 (既存境界)',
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
        if 'cmap' in font.tables:
            for subtable in font['cmap'].tables:
                subtable.ensureDecompiled()
        mp._check_cmap_subtable_compile(font)
        check(f'{label} 全サブテーブル本判定・plan_bases 受理',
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
