#!/usr/bin/env python3
"""compiler114 系統A: グリフ補助メソッドの上書き。

compiler113 残FAIL「compile が内部で呼ぶ補助メソッド
(expand・recalcBounds・isComposite 等) の上書き」を是正した。
対象は compile・保存・判定経路が内部で呼ぶ14件 (expand・
decompileComponents・decompileVarComponents・
decompileCoordinates・decompileCoordinatesRaw・isComposite・
isVarComposite・recalcBounds・tryRecalcBoundsComposite・
getCoordinates・compileVarComponents・compileDeltasGreedy・
getMaxpValues・getCompositeMaxpValues) である。

実測 (是正前、3グリフ合成フォントの展開済み構築形):
recalcBounds 影 (bounds 改変)・compileDeltasGreedy 影
(別バイト列)・getCoordinates 影 (別座標)・getMaxpValues 影は
plan_bases・make_plan・apply_modify・generate_payload・
program_from_source の全入口を受理し保存内容が走査内容と
乖離し、isVarComposite 影は全入口受理・保存時未捕捉
AttributeError、isComposite・expand の影 (別戻り・例外) は
4入口で未捕捉例外、program_from_source では受理・保存時
未捕捉例外となった。サブクラス上書き・Glyph 自体への
差し替えも同じである。

是正は、判定で対象の補助メソッドを呼ばず (任意コード実行・
副作用・呼ぶたびに変わる戻り値を避ける)、実体化済み glyf の
全グリフについて補助メソッドのインスタンス影がないことと、
クラスの各メソッドが Glyph のもの (同一オブジェクト) で
出自が一致することを、既存コード TH070 (新規診断なし) で
全入口・部分変更前に確かめることである (compiler113 の
_check_glyph_compile を拡張)。内部影は compile 系3件だけで
補助メソッドの内部設置はない。上書きのないサブクラス・
同一関数のクラス再代入・内部影・stub 形・lazy 未実体化・
対象限定入口の既存受理は維持する。判定・保存経路で呼ば
れないメソッド (getComponentNames・draw 等) の上書き、
テーブル内部部品の compile 上書き、出自まで偽る差し替えは
残FAIL。正常入力の生成バイトは不変 (合成入力
673015a6643118e7…、DejaVuSans Modify Align
a44655de8212… は compiler83〜113 と一致)。システム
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
from fontTools.ttLib.tables._g_l_y_f import Glyph  # noqa: E402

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
AUX_METHODS = (
    'expand', 'decompileComponents', 'decompileVarComponents',
    'decompileCoordinates', 'decompileCoordinatesRaw',
    'isComposite', 'isVarComposite', 'recalcBounds',
    'tryRecalcBoundsComposite', 'getCoordinates',
    'compileVarComponents', 'compileDeltasGreedy',
    'getMaxpValues', 'getCompositeMaxpValues')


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


class PlainGlyph(Glyph):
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

    # --- 代表補助メソッドの影は全入口で TH070・判定で呼ばない ---
    calls = [0]

    def evil_is_composite():
        calls[0] += 1
        return True

    def evil_recalc(font):
        glyph = font['glyf'].glyphs['H']

        def recalc(glyfTable=None, boundsDone=None):
            calls[0] += 1
            glyph.xMin = glyph.yMin = 0
            glyph.xMax = glyph.yMax = 1
        glyph.recalcBounds = recalc

    representative = (
        ('isComposite', shadow('isComposite', evil_is_composite)),
        ('recalcBounds', evil_recalc),
        ('compileDeltasGreedy',
         shadow('compileDeltasGreedy',
                lambda flags, deltas: [b'EVIL'])),
        ('expand',
         shadow('expand',
                lambda glyfTable: (_ for _ in ()).throw(
                    RuntimeError('expand影')))),
    )
    for method, mutate in representative:
        for entry_label, entry in entries:
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                expect_th070(
                    f'H {method}影 -> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    f"グリフ 'H' の {method} が上書きされており")
    check('H 補助メソッド影 -> 判定で呼ばない', calls[0] == 0)

    # --- 残りの補助メソッド14件全ての影も TH070 (make_plan) ---
    for method in AUX_METHODS:
        if method in ('isComposite', 'recalcBounds',
                      'compileDeltasGreedy', 'expand'):
            continue
        with tempfile.TemporaryDirectory() as td:
            font = make_font(
                td, shadow(method, lambda *a, **k: None))
            expect_th070(
                f'H {method}影 -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                f"グリフ 'H' の {method} が上書きされており")

    # --- 上書きの変種 (make_plan) ---
    class EvilAuxGlyph(Glyph):
        def isComposite(self):
            return True

    class EvilDeltasGlyph(Glyph):
        def compileDeltasGreedy(self, flags, deltas):
            return [b'EVIL']

    class PropGlyph(Glyph):
        isComposite = property(lambda self: lambda: True)

    class Descriptor:
        def __init__(self):
            self.calls = 0

        def __get__(self, obj, objtype=None):
            self.calls += 1
            raise RuntimeError('記述子が呼ばれた')

    descriptor = Descriptor()

    class DescGlyph(Glyph):
        isComposite = descriptor

    class DuckMixin:
        def isComposite(self):
            return True

    class MixinGlyph(DuckMixin, Glyph):
        pass

    class ForgedGlyph(Glyph):
        def isComposite(self):
            return True
    ForgedGlyph.isComposite.__module__ = Glyph.__module__

    state_calls = [0]

    def stateful_recalc(font):
        glyph = font['glyf'].glyphs['H']

        def recalc(glyfTable=None, boundsDone=None):
            state_calls[0] += 1
            glyph.xMax = 100 + state_calls[0]
        glyph.recalcBounds = recalc

    for label, mutate, needle in (
            ('サブクラスisComposite',
             replace_glyph(EvilAuxGlyph),
             "の isComposite が上書きされており"),
            ('サブクラスcompileDeltasGreedy',
             replace_glyph(EvilDeltasGlyph),
             "の compileDeltasGreedy が上書きされており"),
            ('プロパティ', replace_glyph(PropGlyph),
             "の isComposite が上書きされており"),
            ('記述子', replace_glyph(DescGlyph),
             "の isComposite が上書きされており"),
            ('多重継承duck優先', replace_glyph(MixinGlyph),
             "の isComposite が上書きされており"),
            ('偽モジュール', replace_glyph(ForgedGlyph),
             "の isComposite が上書きされており"),
            ('正戻り影',
             shadow('isComposite', lambda: False),
             "の isComposite が上書きされており"),
            ('例外影',
             shadow('getCoordinates',
                    lambda glyfTable: (_ for _ in ()).throw(
                        RuntimeError('getCoordinates影'))),
             "の getCoordinates が上書きされており"),
            ('状態依存影', stateful_recalc,
             "の recalcBounds が上書きされており"),
            ('非callable影', shadow('isComposite', True),
             "の isComposite が上書きされており")):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, mutate)
            expect_th070(
                f'H 補助メソッド上書き{label} -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                needle)
    check('H isComposite記述子 -> 判定で呼ばない',
          descriptor.calls == 0)
    check('H recalcBounds状態依存影 -> 判定で呼ばない',
          state_calls[0] == 0)

    # 非対象グリフ (.notdef・A) の影も止める。
    for name in ('.notdef', 'A'):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, shadow(
                'recalcBounds', lambda *a, **k: None, name=name))
            expect_th070(
                f'{name} recalcBounds影 -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                f"グリフ {name!r} の recalcBounds が上書きされており")

    # Glyph 自体への差し替え (出自不一致) も止める。
    # 合成フォント生成自体が補助メソッドを使うため生成後に差し替える。
    for method in ('isComposite', 'recalcBounds'):
        original = vars(Glyph)[method]
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td)
            try:
                setattr(Glyph, method,
                        lambda self, *args, **kwargs: True)
                expect_th070(
                    f'H Glyph.{method}差し替え -> make_plan TH070',
                    lambda font=font: mp.make_plan(
                        font, mp.ModifyConfig(), mp.Payload()),
                    f"の {method} が上書きされており")
            finally:
                setattr(Glyph, method, original)

    # --- 生データ形・reader 残存形・lazy 形も同一境界 ---
    for entry_label, entry in entries:
        with tempfile.TemporaryDirectory() as td:
            font = make_font(
                td, shadow('isComposite', evil_is_composite),
                form='raw')
            expect_th070(
                f'H 生データisComposite影 -> {entry_label} TH070',
                lambda font=font, entry=entry: entry(font),
                "の isComposite が上書きされており")
    for entry_label, entry in (entries[0], entries[1], entries[4]):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(
                td, shadow('isComposite', evil_is_composite),
                form='reader')
            glyph = font['glyf'].glyphs['H']
            expect_th070(
                f'H isComposite影 reader残存 -> {entry_label} TH070',
                lambda font=font, entry=entry: entry(font),
                "の isComposite が上書きされており")
            check(f'H isComposite影 reader残存 -> {entry_label} '
                  '拒否で復活なし',
                  font['glyf'].glyphs['H'] is glyph)
    with tempfile.TemporaryDirectory() as td:
        def lazy_shadow(font):
            glyph = font['glyf']['H']
            glyph.isComposite = evil_is_composite
        font = make_font(td, lazy_shadow, form='lazy')
        expect_th070('H isComposite影 lazy実体化 -> make_plan TH070',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     "の isComposite が上書きされており")
    if Path(DEJAVU).is_file():
        font = TTFont(DEJAVU, lazy=True, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        mp._check_glyph_compile(font)
        check('lazy 未実体化 -> 本判定受理・glyf未実体化',
              'glyf' not in font.tables)

    # 優先順・部分変更なし。
    with tempfile.TemporaryDirectory() as td:
        def mutate(font):
            font['glyf'].glyphs['H'].isComposite = \
                evil_is_composite
            font.tables['hmtx'] = None
        font = make_font(td, mutate)
        expect_th070('H isComposite影+hmtx実体None -> make_plan は'
                     '必須文面',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     '必須テーブル hmtx の実体が None')
    with tempfile.TemporaryDirectory() as td:
        def mutate(font):
            glyph = font['glyf'].glyphs['H']
            glyph.compile = lambda *a, **k: b'EVIL'
            glyph.isComposite = evil_is_composite
        font = make_font(td, mutate)
        expect_th070('H compile影+isComposite影 -> make_plan は'
                     'compile文面が先',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     "の compile が上書きされており")
    with tempfile.TemporaryDirectory() as td:
        def mutate(font):
            font['glyf'].glyphs['H'].isComposite = \
                evil_is_composite
            font['glyf'].glyphs['EXTRA'] = \
                font['glyf'].glyphs['A']
        font = make_font(td, mutate)
        expect_th070('H isComposite影+余分項目 -> make_plan は'
                     '上書き文面',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'isComposite が上書きされており')
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, shadow('isComposite', evil_is_composite))
        before_keys = set(font.keys())
        before_order = list(font.getGlyphOrder())
        glyph = font['glyf'].glyphs['H']
        expect_th070('H isComposite影 -> apply_modify TH070 '
                     '(部分変更なし確認用)',
                     lambda: mp.apply_modify(
                         font, mp.ModifyConfig(), mp.Payload(), plan),
                     'isComposite が上書きされており')
        check('apply_modify 拒否でテーブル集合・グリフ順・'
              'グリフ実体不変',
              set(font.keys()) == before_keys
              and list(font.getGlyphOrder()) == before_order
              and font['glyf'].glyphs['H'] is glyph)

    # --- 正当な形・既存受理は維持する ---
    class SameGlyph(Glyph):
        pass
    for _method in AUX_METHODS:
        setattr(SameGlyph, _method, vars(Glyph)[_method])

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
    accepted('H 補助メソッド同一関数クラス再代入 -> make_plan 受理',
             replace_glyph(SameGlyph))
    accepted('内部影 輪郭数0保持 -> make_plan 受理', zero_contour)
    accepted('内部影 高速compileCoordinates -> make_plan 受理',
             fast_compile)
    accepted('内部影 命令長splice -> make_plan 受理', splice)
    # 判定・保存経路で呼ばれないメソッドの影は既存受理を維持する
    # (残FAILとして明示する境界)。
    accepted('H getComponentNames影 -> make_plan 受理 (既存境界)',
             shadow('getComponentNames', lambda glyfTable: ['ZZZ']))
    accepted('H draw影 -> make_plan 受理 (既存境界)',
             shadow('draw', lambda pen: None))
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
                  glyphs={'H': SimpleNamespace()})})) is None)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, shadow('recalcBounds', lambda *a, **k: None))
        check('H recalcBounds影 -> extract 受理 (既存境界)',
              gen.extract_outline(font, 1)[0] == RECT_H)
        check('H recalcBounds影 -> cap_height_ref 受理 (既存境界)',
              gen.cap_height_ref(font) == 1400)
        check('H recalcBounds影 -> glyph_point_count 受理 (既存境界)',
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
