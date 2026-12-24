#!/usr/bin/env python3
"""compiler117 系統A: cmap テーブル自体の補助メソッド上書き。

compiler115 残FAIL「cmap テーブル自体の補助メソッド
上書き」のうち、判定・保存・実体化経路が呼ぶ補助メソッド
(getcmap・getBestCmap・buildReversed・decompile・
ensureDecompiled) と tables・tableVersion 記述子を是正した。

実測 (是正前、3グリフ合成フォントの展開済み構築形):
getBestCmap 影 (例外・文字列) は plan_bases・make_plan・
apply_modify・generate_payload を受理し、
program_from_source では未捕捉例外となった。getcmap 影
(None) は全入口受理され文字リテラル宣言が TH071 へ化け、
tables プロパティ ([] を返す) は全入口受理され cmap を
欠いた保存内容になった。DefaultTable 生バイト列形への
getBestCmap 影・duck クラスも全入口受理された。

是正は、判定で対象の補助メソッドを呼ばず (任意コード
実行・副作用・呼ぶたびに変わる戻り値を避ける)、実体化済み
cmap 実体について対象メソッドのインスタンス影がないことと、
クラスの各メソッドが正規クラス (table__c_m_a_p) のもの
(同一オブジェクト) で出自が一致すること、tables・
tableVersion のクラス記述子がないことを、既存コード
TH070 (新規診断なし) で全入口・部分変更前に確かめることで
ある。正規クラスでない実体は補助メソッドを提供する形だけ
止める。上書きのないサブクラス・同一関数のクラス再代入・
影のない DefaultTable 生バイト列形・stub 形・lazy
未実体化・対象限定入口の既存受理は維持する。判定・保存
経路で呼ばれないメソッド (toXML・fromXML) の上書き、
cmap 以外のテーブル内部部品の compile 上書き、出自まで
偽る差し替えは残FAIL。正常入力の生成バイトは不変
(合成入力 673015a6643118e7…、DejaVuSans Modify Align
a44655de8212… は compiler83〜115 と一致)。システム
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
from fontTools.ttLib.tables._c_m_a_p import table__c_m_a_p  # noqa: E402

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
AUX_METHODS = ('getcmap', 'getBestCmap', 'buildReversed',
               'decompile', 'ensureDecompiled')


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


def replace_cmap(cls):
    def mutate(font):
        old = font['cmap']
        table = cls.__new__(cls)
        table.__dict__.clear()
        table.__dict__.update(old.__dict__)
        font.tables['cmap'] = table
    return mutate


class PlainCmap(table__c_m_a_p):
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

    def shadow(method, value):
        def mutate(font):
            setattr(font['cmap'], method, value)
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

    # --- getBestCmap 影は全入口で TH070・判定で呼ばない ---
    calls = [0]

    def evil_best(font):
        def get_best(*args, **kwargs):
            calls[0] += 1
            raise RuntimeError('getBestCmap影')
        font['cmap'].getBestCmap = get_best

    for entry_label, entry in entries:
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, evil_best)
            expect_th070(
                f'getBestCmap影 -> {entry_label} TH070',
                lambda font=font, entry=entry: entry(font),
                'テーブル cmap の getBestCmap が上書きされており')
    check('getBestCmap影 -> 判定で呼ばない', calls[0] == 0)

    # --- 補助メソッド影・欄記述子も TH070 (make_plan) ---
    for method in AUX_METHODS:
        if method == 'getBestCmap':
            continue
        with tempfile.TemporaryDirectory() as td:
            font = make_font(
                td, shadow(method, lambda *a, **k: None))
            expect_th070(
                f'{method}影 -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                f'テーブル cmap の {method} が上書きされており')

    class TablesProp(table__c_m_a_p):
        @property
        def tables(self):
            return []

    class VersionProp(table__c_m_a_p):
        @property
        def tableVersion(self):
            return 9

    for label, cls, field in (
            ('tablesプロパティ', TablesProp, 'tables'),
            ('tableVersionプロパティ', VersionProp,
             'tableVersion')):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, replace_cmap(cls))
            expect_th070(
                f'{label} -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                f'テーブル cmap の {field} が上書きされており')

    # --- 上書きの変種 (make_plan) ---
    class EvilBest(table__c_m_a_p):
        def getBestCmap(self, *args, **kwargs):
            return {0x41: 'H', 0x48: 'A'}

    class EvilReversed(table__c_m_a_p):
        def buildReversed(self):
            return {'H': {0x41}, 'A': {0x48}}

    class PropBest(table__c_m_a_p):
        getBestCmap = property(
            lambda self: lambda *a, **k: {0x41: 'H'})

    class Descriptor:
        def __init__(self):
            self.calls = 0

        def __get__(self, obj, objtype=None):
            self.calls += 1
            raise RuntimeError('記述子が呼ばれた')

    descriptor = Descriptor()

    class DescBest(table__c_m_a_p):
        getBestCmap = descriptor

    class DuckMixin:
        def getBestCmap(self, *args, **kwargs):
            return {0x41: 'H'}

    class MixinCmap(DuckMixin, table__c_m_a_p):
        pass

    class ForgedBest(table__c_m_a_p):
        def getBestCmap(self, *args, **kwargs):
            return {0x41: 'H'}
    ForgedBest.getBestCmap.__module__ = table__c_m_a_p.__module__

    class GetAttrCmap(table__c_m_a_p):
        def __getattr__(self, name):
            raise AttributeError(name)

    state_calls = [0]

    def stateful_best(font):
        original = font['cmap'].getBestCmap

        def get_best(*args, **kwargs):
            state_calls[0] += 1
            return original(*args, **kwargs)
        font['cmap'].getBestCmap = get_best

    def correct_best(font):
        original = font['cmap'].getBestCmap
        font['cmap'].getBestCmap = \
            lambda *a, **k: original(*a, **k)

    for label, mutate, needle in (
            ('サブクラスgetBestCmap', replace_cmap(EvilBest),
             'の getBestCmap が上書きされており'),
            ('サブクラスbuildReversed',
             replace_cmap(EvilReversed),
             'の buildReversed が上書きされており'),
            ('プロパティ', replace_cmap(PropBest),
             'の getBestCmap が上書きされており'),
            ('記述子', replace_cmap(DescBest),
             'の getBestCmap が上書きされており'),
            ('多重継承duck優先', replace_cmap(MixinCmap),
             'の getBestCmap が上書きされており'),
            ('偽モジュール', replace_cmap(ForgedBest),
             'の getBestCmap が上書きされており'),
            ('属性取得サブクラス', replace_cmap(GetAttrCmap),
             'の属性取得が上書きされており'),
            ('属性取得影',
             shadow('__getattribute__', lambda name: None),
             'の属性取得が上書きされており'),
            ('__getattr__影',
             shadow('__getattr__', lambda name: None),
             'の属性取得が上書きされており'),
            ('正戻り影', correct_best,
             'の getBestCmap が上書きされており'),
            ('例外影',
             shadow('getBestCmap',
                    lambda *a, **k: (_ for _ in ()).throw(
                        RuntimeError('getBestCmap影'))),
             'の getBestCmap が上書きされており'),
            ('状態依存影', stateful_best,
             'の getBestCmap が上書きされており'),
            ('非callable影', shadow('getBestCmap', b'EVIL'),
             'の getBestCmap が上書きされており')):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, mutate)
            expect_th070(
                f'cmap 上書き{label} -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                needle)
    check('getBestCmap記述子 -> 判定で呼ばない',
          descriptor.calls == 0)
    check('getBestCmap状態依存影 -> 判定で呼ばない',
          state_calls[0] == 0)

    # 正規クラス自体への差し替え (出自不一致) も止める。
    for method in ('getBestCmap', 'buildReversed'):
        original = vars(table__c_m_a_p)[method]
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td)
            try:
                setattr(table__c_m_a_p, method,
                        lambda self, *args, **kwargs: None)
                expect_th070(
                    f'table__c_m_a_p.{method}差し替え -> '
                    'make_plan TH070',
                    lambda font=font: mp.make_plan(
                        font, mp.ModifyConfig(), mp.Payload()),
                    f'の {method} が上書きされており')
            finally:
                setattr(table__c_m_a_p, method, original)

    # --- reader 残存形・lazy 形も同一境界 ---
    for entry_label, entry in (entries[0], entries[1], entries[4]):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, evil_best, form='reader')
            table = font['cmap']
            expect_th070(
                f'getBestCmap影 reader残存 -> {entry_label} TH070',
                lambda font=font, entry=entry: entry(font),
                'の getBestCmap が上書きされており')
            check(f'getBestCmap影 reader残存 -> {entry_label} '
                  '拒否で復活なし',
                  font['cmap'] is table)
    with tempfile.TemporaryDirectory() as td:
        def lazy_shadow(font):
            font['cmap'].getBestCmap = lambda *a, **k: {}
        font = make_font(td, lazy_shadow, form='lazy')
        expect_th070('getBestCmap影 lazy実体化 -> make_plan TH070',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'の getBestCmap が上書きされており')
    if Path(DEJAVU).is_file():
        font = TTFont(DEJAVU, lazy=True, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        mp._check_cmap_table_aux(font)
        check('lazy 未実体化 -> 本判定受理・cmap未実体化',
              'cmap' not in font.tables)

    # --- DefaultTable 生バイト列形の影・duck も止める ---
    def raw_cmap_table(font):
        raw = font['cmap'].compile(font)
        table = DefaultTable('cmap')
        table.data = raw
        font.tables['cmap'] = table

    def raw_shadow(font):
        raw_cmap_table(font)
        font.tables['cmap'].getBestCmap = \
            lambda *a, **k: {0x41: 'H'}

    class DuckRaw(DefaultTable):
        def getBestCmap(self, *args, **kwargs):
            return {0x41: 'H'}

    def duck_raw(font):
        raw = font['cmap'].compile(font)
        table = DuckRaw('cmap')
        table.data = raw
        font.tables['cmap'] = table

    for label, mutate in (('生形getBestCmap影', raw_shadow),
                          ('生形duckクラス', duck_raw)):
        for entry_label, entry in (entries[1], entries[4]):
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                expect_th070(
                    f'{label} -> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    'の getBestCmap が上書きされており')

    # 優先順・既存文面・部分変更なし。
    with tempfile.TemporaryDirectory() as td:
        def mutate(font):
            evil_best(font)
            font.tables['hmtx'] = None
        font = make_font(td, mutate)
        expect_th070('getBestCmap影+hmtx実体None -> make_plan は'
                     '必須文面',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     '必須テーブル hmtx の実体が None')
    with tempfile.TemporaryDirectory() as td:
        def mutate(font):
            evil_best(font)
            font['cmap'].compile = lambda ttFont: b'EVIL'
        font = make_font(td, mutate)
        expect_th070('cmap compile影+getBestCmap影 -> make_plan '
                     'はテーブルcompile文面が先',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'テーブル cmap の compile が上書きされており')
    with tempfile.TemporaryDirectory() as td:
        def mutate(font):
            evil_best(font)
            font['cmap'].tables[0].compile = \
                lambda ttFont: b'EVIL'
        font = make_font(td, mutate)
        expect_th070('getBestCmap影+形式4 compile影 -> '
                     'make_plan はテーブル補助文面が先',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'テーブル cmap の getBestCmap が'
                     '上書きされており')
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, lambda f: setattr(f['cmap'], 'tables',
                                  tuple(f['cmap'].tables)))
        expect_th070('cmap.tables tuple -> make_plan は既存文面',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'cmap.tables が列でなく')
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, evil_best)
        before_keys = set(font.keys())
        before_order = list(font.getGlyphOrder())
        table = font['cmap']
        subtables = list(table.tables)
        expect_th070('getBestCmap影 -> apply_modify TH070 '
                     '(部分変更なし確認用)',
                     lambda: mp.apply_modify(
                         font, mp.ModifyConfig(), mp.Payload(), plan),
                     'の getBestCmap が上書きされており')
        check('apply_modify 拒否でテーブル集合・グリフ順・'
              'cmap実体・サブテーブル列不変',
              set(font.keys()) == before_keys
              and list(font.getGlyphOrder()) == before_order
              and font['cmap'] is table
              and list(font['cmap'].tables) == subtables)

    # --- 正当な形・既存受理は維持する ---
    class SameCmap(table__c_m_a_p):
        pass
    for _method in AUX_METHODS:
        setattr(SameCmap, _method,
                vars(table__c_m_a_p)[_method])

    accepted('cmap サブクラス上書きなし -> make_plan 受理',
             replace_cmap(PlainCmap))
    accepted('cmap 同一関数クラス再代入 -> make_plan 受理',
             replace_cmap(SameCmap))
    accepted('cmap DefaultTable生バイト列形 -> make_plan 受理',
             raw_cmap_table)
    # 判定・保存経路で呼ばれないメソッドの影は既存受理を維持する
    # (残FAILとして明示する境界)。
    for method in ('toXML', 'fromXML'):
        accepted(f'cmap {method}影 -> make_plan 受理 (既存境界)',
                 shadow(method, lambda *a, **k: None))
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, replace_cmap(PlainCmap))
        mp.apply_modify(font, mp.ModifyConfig(), mp.Payload(),
                        mp.make_plan(font, mp.ModifyConfig(),
                                     mp.Payload()))
        out = str(Path(td) / 'out.ttf')
        font.save(out)
        reloaded = TTFont(out)
        check('cmap サブクラス上書きなし -> 保存・再読込で対応保持',
              reloaded.getBestCmap() == {0x41: 'A', 0x48: 'H'})
    check('stub 辞書形 -> 本判定受理 (維持)',
          mp._check_cmap_table_aux({'cmap': None}) is None)
    check('stub tables形 -> 本判定受理 (維持)',
          mp._check_cmap_table_aux(SimpleNamespace(
              tables={'cmap': SimpleNamespace()})) is None)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, evil_best)
        check('getBestCmap影 -> extract 受理 (既存境界)',
              gen.extract_outline(font, 1)[0] == RECT_H)
        check('getBestCmap影 -> cap_height_ref 受理 (既存境界)',
              gen.cap_height_ref(font) == 1400)
        check('getBestCmap影 -> resolve unicode受理 (既存境界)',
              mp.resolve_glyph(font, unicode_cp=0x48) == 1)
        check('getBestCmap影 -> glyph_point_count 受理 (既存境界)',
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
        mp._check_cmap_table_aux(font)
        check(f'{label} cmap本判定・plan_bases 受理',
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
