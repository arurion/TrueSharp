#!/usr/bin/env python3
"""compiler112 系統A: 保持テーブル全般の compile
上書き/構築形。

compiler111 残FAIL「prep/fpgm 以外の保持テーブルの
compile 上書き/構築形」を是正した。実測 (是正前、
3グリフ合成フォントの構築形): GSUB・name・head・glyf・
cvt・未知タグ等の compile 上書き (サブクラス・
インスタンス影) と compile を持つ構築形 (DefaultTable
でない実体) は、戻り値が走査内容と別内容・状態依存でも
plan_bases・make_plan・apply_modify・generate_payload・
program_from_source の全入口を受理し保存内容が乖離し、
戻り値が str/None・例外を投げる形は全入口受理・保存時
未捕捉例外となった。DefaultTable サブクラス (生保持形)
の data 欠落・str も全入口受理・保存時未捕捉例外となった
(data 判定は DefaultTable そのものの場合だけだった)。

是正は、判定で対象の compile を呼ばず (任意コード実行・
副作用・呼ぶたびに変わる戻り値を避ける)、実 TTFont の
実体化済みテーブルについて、実体が DefaultTable の
インスタンスであること、属性取得・インスタンス影・
クラスの compile が正規クラス (MRO 中の最初の
fontTools テーブルクラス) の継承する fontTools の
compile そのもの (上書きなし) であること、生保持形
(compile が DefaultTable のもの) では data がバイト列で
あることを、既存コード TH070 (新規診断なし) で全入口・
部分変更前に確かめることである。上書きのない
サブクラス・正規クラスそのもの・生保持 data の
bytes/bytearray・stub 形・lazy 未実体化・GlyphOrder
疑似テーブル・対象限定入口の既存受理は維持する。
グリフ実体の compile 上書き、テーブル内部の部品
(cmap サブテーブル・GSUB 配下等) の compile 上書き、
出自まで偽る差し替えは残FAIL。正常入力の生成バイトは
不変 (合成入力 673015a6643118e7…、DejaVuSans Modify
Align a44655de8212… は compiler83〜111 と一致)。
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
from fontTools.ttLib.tables.DefaultTable import DefaultTable  # noqa: E402
from fontTools.ttLib.tables.G_S_U_B_ import table_G_S_U_B_  # noqa: E402
from fontTools.ttLib.tables.T_T_F_A_ import table_T_T_F_A_  # noqa: E402
from fontTools.ttLib.tables._c_v_t import table__c_v_t  # noqa: E402
from fontTools.ttLib.tables._n_a_m_e import table__n_a_m_e  # noqa: E402
from fontTools.ttLib.tables.otBase import BaseTTXConverter  # noqa: E402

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


def make_font(td, mutate=lambda f: None, form='constructed'):
    base = str(Path(td) / 'base.ttf')
    build_base(base)
    if form == 'lazy':
        font = TTFont(base, lazy=True, recalcBBoxes=False)
    else:
        font = TTFont(base, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        for tag in list(font.keys()):
            _table = font[tag]
        if form == 'constructed':
            font.reader = None
    mutate(font)
    return font


def set_entity(tag, value):
    return lambda f: f.tables.__setitem__(tag, value)


class DuckTable:
    """compile 構築形。判定で呼ばれてはならない。"""

    def __init__(self, value=b'EVIL'):
        self.value = value
        self.calls = 0

    def compile(self, font):
        self.calls += 1
        if isinstance(self.value, Exception):
            raise self.value
        return self.value


class StatefulDuck:
    def __init__(self):
        self.calls = 0

    def compile(self, font):
        self.calls += 1
        return b'EVIL%d' % self.calls


class GSUBOverride(table_G_S_U_B_):
    def compile(self, font):
        self.calls = getattr(self, 'calls', 0) + 1
        return b'EVIL'


class GSUBPlain(table_G_S_U_B_):
    pass


class RawOverride(DefaultTable):
    def compile(self, font):
        return b'EVIL'


class RawPlain(DefaultTable):
    pass


def raw_table(cls, tag, data=b'GOOD'):
    table = cls(tag)
    if data is not Ellipsis:
        table.data = data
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

    def accepted(label, mutate):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, mutate)
            try:
                mp.make_plan(font, mp.ModifyConfig(), mp.Payload())
                ok = True
            except Exception:
                ok = False
            check(label, ok)

    # --- 正常形は全入口で受理する ---
    def proper(font):
        font.tables['XYZW'] = raw_table(DefaultTable, 'XYZW')
        font.tables['zzzz'] = raw_table(RawPlain, 'zzzz',
                                        bytearray(b'GOOD'))
    for entry_label, entry in entries:
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, proper)
            try:
                entry(font)
                ok = True
            except Exception:
                ok = False
            check(f'正常形 生保持data/サブクラス -> '
                  f'{entry_label} 受理', ok)

    # --- compile 上書き (サブクラス) は全入口で TH070 ---
    override = GSUBOverride('GSUB')
    for entry_label, entry in entries:
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, set_entity('GSUB', override))
            expect_th070(
                f'GSUB compile上書き -> {entry_label} TH070',
                lambda font=font, entry=entry: entry(font),
                'テーブル GSUB の compile が上書きされており')
    check('GSUB compile上書き -> 判定で呼ばない',
          getattr(override, 'calls', 0) == 0)

    # --- compile 構築形 (DefaultTable でない実体) ---
    duck = DuckTable(b'EVIL')
    for entry_label, entry in entries:
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, set_entity('GSUB', duck))
            expect_th070(
                f'GSUB compile構築形 bytes -> {entry_label} TH070',
                lambda font=font, entry=entry: entry(font),
                'テーブル GSUB の実体がテーブルでなく')
    check('GSUB compile構築形 bytes -> 判定で呼ばない',
          duck.calls == 0)
    for label, value in (
            ('str', 'ab'), ('None', None), ('int', 3),
            ('list', [1]), ('bytearray', bytearray(b'EVIL')),
            ('例外', RuntimeError('boom'))):
        duck = DuckTable(value)
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, set_entity('GSUB', duck))
            expect_th070(
                f'GSUB compile構築形 {label} -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                'テーブル GSUB の実体がテーブルでなく')
            check(f'GSUB compile構築形 {label} -> 判定で呼ばない',
                  duck.calls == 0)
    stateful = StatefulDuck()
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, set_entity('XYZW', stateful))
        expect_th070('XYZW compile構築形 状態依存 -> make_plan TH070',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'テーブル XYZW の実体がテーブルでなく')
        check('XYZW compile構築形 状態依存 -> 判定で呼ばない',
              stateful.calls == 0)

    # --- インスタンス影 (必須・保持・生保持・cvt) ---
    def shadow(tag):
        def mutate(font):
            if tag not in font.tables:
                if tag == 'cvt ':
                    table = table__c_v_t()
                    table.values = array('h', [1])
                else:
                    table = raw_table(DefaultTable, tag)
                font.tables[tag] = table
            font.tables[tag].compile = lambda f: b'EVIL'
        return mutate
    for tag in ('name', 'head', 'glyf', 'cmap', 'cvt ', 'XYZW'):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, shadow(tag))
            expect_th070(
                f'{tag} compileインスタンス影 -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                f'テーブル {tag} の compile が上書きされており')
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, set_entity('GSUB', GSUBPlain('GSUB')))
        font.tables['GSUB'].compile = None
        expect_th070('GSUB compileインスタンス影None -> '
                     'make_plan TH070',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'テーブル GSUB の compile が上書きされており')

    # --- 上書きの変種 ---
    class GSUBBad(table_G_S_U_B_):
        def compile(self, font):
            return 'ab'

    class GSUBRaise(table_G_S_U_B_):
        def compile(self, font):
            raise RuntimeError('boom')

    class GSUBProp(table_G_S_U_B_):
        @property
        def compile(self):
            return lambda font: b'EVIL'

    class EvilDescriptor:
        def __init__(self):
            self.calls = 0

        def __get__(self, obj, objtype=None):
            self.calls += 1
            return lambda font: b'EVIL'

    descriptor = EvilDescriptor()

    class GSUBDesc(table_G_S_U_B_):
        compile = descriptor

    class DuckMixin:
        def compile(self, font):
            return b'EVIL'

    class GSUBMixin(DuckMixin, table_G_S_U_B_):
        pass

    for label, table in (
            ('戻り値str', GSUBBad('GSUB')),
            ('例外', GSUBRaise('GSUB')),
            ('プロパティ', GSUBProp('GSUB')),
            ('記述子', GSUBDesc('GSUB')),
            ('多重継承duck優先', GSUBMixin('GSUB')),
            ('生保持サブクラス', raw_table(RawOverride, 'zzzz'))):
        tag = 'zzzz' if label == '生保持サブクラス' else 'GSUB'
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, set_entity(tag, table))
            expect_th070(
                f'{tag} compile上書き{label} -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                f'テーブル {tag} の compile が上書きされており')
    check('GSUB compile記述子 -> 判定で呼ばない',
          descriptor.calls == 0)

    # 正規クラス自体への差し替え (出自不一致) も止める。
    original = BaseTTXConverter.compile
    try:
        BaseTTXConverter.compile = lambda self, font: b'EVIL'
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, set_entity(
                'GSUB', table_G_S_U_B_('GSUB')))
            expect_th070('GSUB 正規compile差し替え -> '
                         'make_plan TH070',
                         lambda: mp.make_plan(
                             font, mp.ModifyConfig(), mp.Payload()),
                         'テーブル GSUB の compile が上書きされており')
    finally:
        BaseTTXConverter.compile = original

    # モジュール名を偽ったサブクラス上書きも止める
    # (関数の出自が所有クラスと一致しない)。
    class Forged(table_G_S_U_B_):
        def compile(self, font):
            return b'EVIL'
    Forged.__module__ = 'fontTools.ttLib.tables.forged'
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, set_entity('GSUB', Forged('GSUB')))
        expect_th070('GSUB 偽モジュールcompile上書き -> '
                     'make_plan TH070',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'テーブル GSUB の compile が上書きされており')

    # --- 生保持形の data の形 ---
    for label, data, needle in (
            ('data欠落', Ellipsis, '保持バイト列 data がなく'),
            ('data=None', None, '保持バイト列 data がなく'),
            ('data=str', 'ab', '保持バイト列 data がバイト列でなく'),
            ('data=int', 3, '保持バイト列 data がバイト列でなく'),
            ('data=list', [1],
             '保持バイト列 data がバイト列でなく')):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, set_entity(
                'zzzz', raw_table(RawPlain, 'zzzz', data)))
            expect_th070(
                f'zzzz 生保持サブクラス{label} -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                needle)
    # 正規生保持クラス (TTFA: compile は DefaultTable のもの)。
    for label, data, needle in (
            ('data欠落', Ellipsis, '保持バイト列 data がなく'),
            ('data=str', 'ab', '保持バイト列 data がバイト列でなく')):
        table = table_T_T_F_A_('TTFA')
        if data is not Ellipsis:
            table.data = data
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, set_entity('TTFA', table))
            expect_th070(
                f'TTFA 正規生保持{label} -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                needle)
    accepted('TTFA 正規生保持data=bytes -> make_plan 受理',
             set_entity('TTFA', raw_table(table_T_T_F_A_, 'TTFA')))

    # --- 属性取得・辞書差し替えの上書き ---
    class GSUBGetAttr(table_G_S_U_B_):
        def __getattribute__(self, name):
            return object.__getattribute__(self, name)

    class GSUBGetAttr2(table_G_S_U_B_):
        def __getattr__(self, name):
            return None

    class EvilDict(dict):
        pass

    evil = GSUBPlain('GSUB')
    evil.__dict__ = EvilDict(evil.__dict__)
    for label, table, needle in (
            ('__getattribute__', GSUBGetAttr('GSUB'),
             'テーブル GSUB の属性取得が上書きされており'),
            ('__getattr__', GSUBGetAttr2('GSUB'),
             'テーブル GSUB の属性取得が上書きされており'),
            ('辞書差し替え', evil,
             'テーブル GSUB の実体がテーブルでなく')):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, set_entity('GSUB', table))
            expect_th070(
                f'GSUB 属性取得{label} -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                needle)

    # reader 残存形・lazy 形も同一境界。
    for label, table, needle in (
            ('compile上書き', GSUBOverride('GSUB'),
             'compile が上書きされており'),
            ('compile構築形', DuckTable(),
             '実体がテーブルでなく')):
        for entry_label, entry in (entries[0], entries[1],
                                   entries[4]):
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, set_entity('GSUB', table),
                                 form='reader')
                expect_th070(
                    f'GSUB {label} reader残存 -> '
                    f'{entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    needle)
                check(f'GSUB {label} reader残存 -> '
                      f'{entry_label} 拒否で復活なし',
                      font.tables['GSUB'] is table)
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, set_entity('GSUB', table),
                             form='lazy')
            expect_th070(
                f'GSUB {label} lazy -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                needle)

    # 優先順・部分変更なし。
    with tempfile.TemporaryDirectory() as td:
        def mutate(font):
            font.tables['GSUB'] = GSUBOverride('GSUB')
            font.tables['hmtx'] = None
        font = make_font(td, mutate)
        expect_th070('GSUB compile上書き+hmtx実体None -> '
                     'make_plan は必須文面',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     '必須テーブル hmtx の実体が None')
    with tempfile.TemporaryDirectory() as td:
        table = GSUBOverride('GSUB')
        font = make_font(td, set_entity('GSUB', table))
        before_keys = set(font.keys())
        before_order = list(font.getGlyphOrder())
        expect_th070('GSUB compile上書き -> apply_modify TH070 '
                     '(部分変更なし確認用)',
                     lambda: mp.apply_modify(
                         font, mp.ModifyConfig(), mp.Payload(), plan),
                     'compile が上書きされており')
        check('apply_modify 拒否でテーブル集合・グリフ順不変',
              set(font.keys()) == before_keys
              and list(font.getGlyphOrder()) == before_order
              and font.tables['GSUB'] is table)

    # --- 正当な形・既存受理は維持する ---
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, proper)
        mp.apply_modify(font, mp.ModifyConfig(), mp.Payload(),
                        mp.make_plan(font, mp.ModifyConfig(),
                                     mp.Payload()))
        out = str(Path(td) / 'out.ttf')
        font.save(out)
        reloaded = TTFont(out)
        check('正常形 生保持data/サブクラス -> 保存・再読込で保持',
              reloaded['XYZW'].data == b'GOOD'
              and reloaded['zzzz'].data == b'GOOD')

    class GSUBSame(table_G_S_U_B_):
        compile = table_G_S_U_B_.compile

    class NamePlain(table__n_a_m_e):
        pass

    class CvtPlain(table__c_v_t):
        pass

    def name_plain(font):
        table = NamePlain('name')
        table.__dict__.update(font.tables['name'].__dict__)
        font.tables['name'] = table

    def cvt_plain(font):
        table = CvtPlain('cvt ')
        table.values = array('h', [1, -2])
        font.tables['cvt '] = table

    accepted('GSUB サブクラス上書きなし -> make_plan 受理',
             set_entity('GSUB', GSUBPlain('GSUB')))
    accepted('GSUB compile同一関数再代入 -> make_plan 受理',
             set_entity('GSUB', GSUBSame('GSUB')))
    accepted('name サブクラス上書きなし -> make_plan 受理',
             name_plain)
    accepted('cvt サブクラス上書きなし -> make_plan 受理',
             cvt_plain)
    accepted('XYZW 生保持data=bytearray -> make_plan 受理',
             set_entity('XYZW', raw_table(
                 DefaultTable, 'XYZW', bytearray(b'GOOD'))))
    # stub 形・lazy 未実体化・GlyphOrder・対象限定入口。
    check('stub 辞書形 GSUB値None -> 本判定受理 (維持)',
          mp._check_table_entities({'GSUB': None}) is None)
    check('stub tables形 GSUB構築形 -> 本判定受理 (維持)',
          mp._check_table_entities(SimpleNamespace(
              tables={'GSUB': DuckTable()})) is None)
    accepted('GlyphOrder実体=str -> make_plan 受理 (既存境界)',
             set_entity('GlyphOrder', 'x'))
    if Path(DEJAVU).is_file():
        font = TTFont(DEJAVU, lazy=True, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        mp._check_table_entities(font)
        check('lazy 未実体化 -> 本判定受理・GSUB未実体化',
              'GSUB' not in font.tables)
        check('正常形 -> open_input 受理',
              mp.open_input(DEJAVU) is not None)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, set_entity('GSUB',
                                        GSUBOverride('GSUB')))
        check('GSUB compile上書き -> extract 受理 (既存境界)',
              gen.extract_outline(font, 1)[0] == RECT_H)
        check('GSUB compile上書き -> cap_height_ref 受理 (既存境界)',
              gen.cap_height_ref(font) == 1400)
        check('GSUB compile上書き -> glyph_point_count 受理 '
              '(既存境界)',
              mp.glyph_point_count(font, 1) == 4)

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
        mp._check_table_entities(font)
        check(f'{label} 全テーブル実体化・本判定・plan_bases 受理',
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
