#!/usr/bin/env python3
"""compiler101 系統A: メトリクステーブル対の欠落の全入口是正。

残FAIL「hhea/vhea 自体の欠落・メトリクステーブル対の片方
欠落を一部の既存入口で受理する形」を是正した。実測 (是正前、
3グリフ合成フォントの構築形・reader 残存形・lazy 形):
hhea 欠落・hmtx 欠落・hhea/hmtx 両方欠落は plan_bases・
program_from_source を受理し (make_plan・apply_modify・
generate_payload は必須テーブル検査、open_input・
modify_file は必須テーブル検査で TH070)、vhea のみ・
vmtx のみは plan_bases・make_plan・generate_payload・
program_from_source を受理していた (apply_modify・
open_input・modify_file は compiler64 の対検査で TH070)。
受理形を保存すると必須テーブル hhea/hmtx を欠いた出力や、
宣言の指す vmtx の無い出力・宣言元の無い vmtx を持つ出力が
黙って生成された。仕様は Modify 入力に必須テーブル
hhea・hmtx を要求しており、欠落受理の明示はない。

是正は _check_metrics_table_pairs を新設し (判定本体は
compiler64/65 の _repair_metrics_count 冒頭から共通化、
文面同一)、全入口 (open_input・plan_bases・make_plan・
apply_modify、modify_file は open_input 経由、
generate_payload・program_from_source) で hhea/vhea 欄
判定の直後に既存コード TH070 (新規診断なし) で部分変更
前に止めることである。既存構造診断 (metrics 余分項目・
hhea/vhea 欄不正) が先に立つ優先順は変えず、open_input・
make_plan・apply_modify では必須テーブル検査が先に立つ
ため hhea/hmtx 欠落の文面は従来どおりである。metrics
指定ソースで hmtx 欠落が従来 TH073 だった形も必須
テーブル欠落として TH070 が先に立つ (compiler65 の
Payload metrics と同方向)。両方とも無い vhea/vmtx
(垂直メトリクスなしの正常形)・両方ある形・宣言修復
(compiler62)・lazy 未実体化・extract_outline /
cap_height_ref の対象限定受理は維持する。正常入力の
生成バイトは不変 (合成入力 673015a6643118e7…、
DejaVuSans Modify Align a44655de8212… は compiler83〜
100 と一致)。システムフォントの誤拒否0確認は報告参照。
失敗は FAIL 明示・非0終了。GA・凍結・完了宣言ではない。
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

RESULTS: list[tuple[str, bool, str]] = []
MALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
          'Baseline.AlignToGrid();')
GLYPH_SRC = f'glyph("A") {{ {MALIGN} }}'
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
DEJAVU_MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
NOTO_MONO = '/usr/share/fonts/truetype/noto/NotoMono-Regular.ttf'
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
    except mp.ModifyError as e:
        check(label, e.code == mp.TH070
              and all(n in e.message for n in needles),
              f"({e.code}: {e.message})")
    except gen.GenerateError as e:
        check(label, e.code == mp.TH070
              and all(n in e.message for n in needles),
              f"({e.code}: {e.message})")
    except Exception as e:  # 未捕捉例外は FAIL として明示
        check(label, False, f'(未捕捉 {type(e).__name__}: {e})')


def add_vhea(font):
    vhea = newTable('vhea')
    vhea.tableVersion = 0x00011000
    vhea.ascent, vhea.descent, vhea.lineGap = 1400, 0, 0
    vhea.advanceHeightMax = 1400
    vhea.minTopSideBearing = 0
    vhea.minBottomSideBearing = 0
    vhea.yMaxExtent = 1400
    vhea.caretSlopeRise, vhea.caretSlopeRun = 0, 1
    vhea.caretOffset = 0
    vhea.reserved1 = vhea.reserved2 = 0
    vhea.reserved3 = vhea.reserved4 = 0
    vhea.metricDataFormat = 0
    vhea.numberOfVMetrics = 3
    font['vhea'] = vhea


def add_vmtx(font):
    vmtx = newTable('vmtx')
    vmtx.metrics = {n: (1400, 0) for n in font.getGlyphOrder()}
    font['vmtx'] = vmtx


def make_font(td, mutate, constructed=True):
    base = str(Path(td) / 'base.ttf')
    build_base(base)
    font = TTFont(base, recalcBBoxes=False)
    _order = font.getGlyphOrder()
    for tag in list(font.keys()):
        _table = font[tag]
    if constructed:
        font.reader = None
    mutate(font)
    return font


def build_file(td, mutate):
    font = make_font(td, mutate)
    path = str(Path(td) / 'in.ttf')
    font.save(path)
    return path


def main() -> int:
    with tempfile.TemporaryDirectory() as td:
        plan = mp.make_plan(make_font(td, lambda f: None),
                            mp.ModifyConfig(), mp.Payload())
    # 入口ごとに先に立つ既存診断が違う: make_plan・
    # apply_modify は必須テーブル検査、他は対判定。
    entries = (
        ('plan_bases',
         lambda font: mp.plan_bases(font, mp.ModifyConfig(),
                                    False), 'pair'),
        ('make_plan',
         lambda font: mp.make_plan(font, mp.ModifyConfig(),
                                   mp.Payload()), 'required'),
        ('apply_modify 迂回',
         lambda font: mp.apply_modify(font, mp.ModifyConfig(),
                                      mp.Payload(), plan),
         'required'),
        ('generate_payload',
         lambda font: gen.generate_payload(
             font, mp.ModifyConfig(), gen.Program()), 'pair'),
        ('program_from_source',
         lambda font: srcmod.program_from_source(
             font, GLYPH_SRC), 'pair'),
    )

    def drop(*tags):
        def mutate(font):
            for tag in tags:
                del font[tag]
        return mutate

    # (形, mutate, 対判定の文面断片, 必須検査の文面断片)
    bad_forms = (
        ('hhea欠落', drop('hhea'),
         ('hmtx テーブルはあるが対の hhea',),
         ('必須テーブル hhea がない',)),
        ('hmtx欠落', drop('hmtx'),
         ('hhea テーブルはあるが対の hmtx',),
         ('必須テーブル hmtx がない',)),
        ('hhea+hmtx両方欠落', drop('hhea', 'hmtx'),
         ('必須テーブル hhea/hmtx が両方ともなく',),
         ('必須テーブル hhea がない',)),
        ('vheaのみ', add_vhea,
         ('vhea テーブルはあるが対の vmtx',),
         ('vhea テーブルはあるが対の vmtx',)),
        ('vmtxのみ', add_vmtx,
         ('vmtx テーブルはあるが対の vhea',),
         ('vmtx テーブルはあるが対の vhea',)),
        ('hhea欠落+vhea/vmtx両方',
         lambda f: (add_vhea(f), add_vmtx(f), drop('hhea')(f)),
         ('hmtx テーブルはあるが対の hhea',),
         ('必須テーブル hhea がない',)),
        ('hmtx欠落+vheaのみ',
         lambda f: (add_vhea(f), drop('hmtx')(f)),
         ('hhea テーブルはあるが対の hmtx',),
         ('必須テーブル hmtx がない',)),
    )
    for label, mutate, pair_needles, required_needles in bad_forms:
        for entry_label, entry, kind in entries:
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                needles = pair_needles if kind == 'pair' \
                    else required_needles
                expect_th070(
                    f'対欠落 {label} 構築形 '
                    f'-> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    *needles)
    # apply_modify は部分変更前に止まり集合・順を変えない。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, add_vhea)
        before_keys = set(font.keys())
        before_order = list(font.getGlyphOrder())
        expect_th070('vheaのみ -> apply_modify TH070 '
                     '(部分変更なし確認用)',
                     lambda: mp.apply_modify(
                         font, mp.ModifyConfig(), mp.Payload(), plan),
                     'vhea テーブルはあるが対の vmtx')
        check('apply_modify 拒否でテーブル集合・グリフ順不変',
              set(font.keys()) == before_keys
              and list(font.getGlyphOrder()) == before_order
              and 'vmtx' not in font)
    # reader が残る書き換え形も同一境界。
    for label, mutate, needles in (
            ('hhea欠落', drop('hhea'),
             ('hmtx テーブルはあるが対の hhea',)),
            ('vmtxのみ', add_vmtx,
             ('vmtx テーブルはあるが対の vhea',))):
        for entry_label, entry, _kind in (entries[0], entries[4]):
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate, constructed=False)
                expect_th070(
                    f'対欠落 {label} reader残存 '
                    f'-> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    *needles)
    # lazy 形 (ファイルから削除して保存し lazy で読む) も
    # 同一境界で、判定で他テーブルを実体化しない。
    for label, mutate, pair_needles, required_needles in (
            ('hhea欠落', drop('hhea'),
             ('hmtx テーブルはあるが対の hhea',),
             ('必須テーブル hhea がない',)),
            ('vheaのみ', add_vhea,
             ('vhea テーブルはあるが対の vmtx',),
             ('vhea テーブルはあるが対の vmtx',))):
        for entry_label, entry, kind in (entries[0], entries[1],
                                         entries[4]):
            with tempfile.TemporaryDirectory() as td:
                path = build_file(td, mutate)
                font = TTFont(path, lazy=True, recalcBBoxes=False)
                _order = font.getGlyphOrder()
                needles = pair_needles if kind == 'pair' \
                    else required_needles
                expect_th070(
                    f'対欠落 {label} lazy '
                    f'-> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    *needles)
    # ファイル入口は従来どおり TH070 (文面も従来どおり)。
    for label, mutate, needles in (
            ('hhea欠落', drop('hhea'),
             ('必須テーブル hhea がない',)),
            ('hmtx欠落', drop('hmtx'),
             ('必須テーブル hmtx がない',)),
            ('hhea+hmtx両方欠落', drop('hhea', 'hmtx'),
             ('必須テーブル hhea がない',)),
            ('vheaのみ', add_vhea,
             ('vhea テーブルはあるが対の vmtx',)),
            ('vmtxのみ', add_vmtx,
             ('vmtx テーブルはあるが対の vhea',))):
        with tempfile.TemporaryDirectory() as td:
            path = build_file(td, mutate)
            expect_th070(f'対欠落 {label} -> open_input TH070',
                         lambda path=path: mp.open_input(path),
                         *needles)
    with tempfile.TemporaryDirectory() as td:
        path = build_file(td, add_vmtx)
        out = str(Path(td) / 'out.ttf')
        expect_th070('vmtxのみ -> modify_file TH070',
                     lambda: mp.modify_file(
                         path, out, mp.ModifyConfig(), mp.Payload()),
                     'vmtx テーブルはあるが対の vhea')
        check('modify_file 拒否で出力ファイルなし',
              not Path(out).exists())
    # metrics 指定ソースでも必須テーブル欠落 TH070 が先に
    # 立つ (是正前は TH073 metrics 適用不能)。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, drop('hmtx'))
        expect_th070('hmtx欠落 + metrics指定ソース '
                     '-> program_from_source TH070',
                     lambda: srcmod.program_from_source(
                         font,
                         'metrics("A") { advance = 1200.funits; } '
                         + GLYPH_SRC),
                     'hhea テーブルはあるが対の hmtx')
    # 既存構造診断が対判定より先に立つ (優先順不変)。
    def metrics_and_pair_bad(font):
        font['hmtx'].metrics['EXTRA'] = (500, 0)
        add_vhea(font)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, metrics_and_pair_bad)
        expect_th070('metrics 余分項目 + vheaのみ -> make_plan は'
                     'metrics 診断が先',
                     lambda: mp.make_plan(font, mp.ModifyConfig(),
                                          mp.Payload()),
                     'hmtx.metrics', "'EXTRA'")

    def hhea_field_and_pair_bad(font):
        font['hhea'].ascent = 40000
        add_vhea(font)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, hhea_field_and_pair_bad)
        expect_th070('hhea 欄不正 + vheaのみ -> plan_bases は'
                     '欄診断が先',
                     lambda: mp.plan_bases(font, mp.ModifyConfig(),
                                           False),
                     'hhea', 'ascent=40000')

    # --- 正常形・既存受理は維持 (直接全入口) ---
    def both_v(font):
        add_vhea(font)
        add_vmtx(font)

    def declared_zero(font):
        # 宣言不正は compiler62 の修復対象 (対は両方ある)。
        font['hhea'].numberOfHMetrics = 0

    normal_forms = (
        ('vhea/vmtx両方なし', lambda f: None),
        ('vhea/vmtx両方あり', both_v),
        ('numberOfHMetrics 0 (修復)', declared_zero),
    )
    for label, mutate in normal_forms:
        for entry_label, entry, _kind in entries:
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                try:
                    entry(font)    # apply_modify は None を返す
                    accepted = True
                except Exception:
                    accepted = False
                check(f'正常形 {label} 構築形 '
                      f'-> {entry_label} 受理', accepted)
    # vhea/vmtx 両方ありは modify_file で保持される。
    with tempfile.TemporaryDirectory() as td:
        path = build_file(td, both_v)
        out = str(Path(td) / 'out.ttf')
        mp.modify_file(path, out, mp.ModifyConfig(), mp.Payload())
        check('vhea/vmtx両方あり -> modify_file で保持',
              mp.table_bytes(out, 'vhea') is not None
              and mp.table_bytes(out, 'vmtx') is not None)
    # lazy 入力は本判定で hhea/hmtx/vhea/vmtx を実体化しない。
    with tempfile.TemporaryDirectory() as td:
        path = build_file(td, both_v)
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        mp._check_metrics_table_pairs(font)
        check('lazy 未実体化 -> 本判定受理・対テーブル未実体化',
              all(tag not in font.tables
                  for tag in ('hhea', 'hmtx', 'vhea', 'vmtx')))
    # stub 形: 欠落は TH070、正常は受理、辞書形・tables 形。
    expect_th070('stub h対両方なし -> 本判定 TH070',
                 lambda: mp._check_metrics_table_pairs(
                     SimpleNamespace(tables={})),
                 '必須テーブル hhea/hmtx が両方ともなく')
    expect_th070('stub vheaのみ -> 本判定 TH070',
                 lambda: mp._check_metrics_table_pairs(
                     SimpleNamespace(
                         tables={'hhea': object(),
                                 'hmtx': object(),
                                 'vhea': object()})),
                 'vhea テーブルはあるが対の vmtx')
    check('stub h対両方あり・v対両方なし -> 本判定受理',
          mp._check_metrics_table_pairs(SimpleNamespace(
              tables={'hhea': object(), 'hmtx': object()}))
          is None)
    check('stub 辞書形 h/v両対あり -> 本判定受理',
          mp._check_metrics_table_pairs(
              {'hhea': object(), 'hmtx': object(),
               'vhea': object(), 'vmtx': object()}) is None)
    expect_th070('stub 辞書形 hmtxのみ -> 本判定 TH070',
                 lambda: mp._check_metrics_table_pairs(
                     {'hmtx': object()}),
                 'hmtx テーブルはあるが対の hhea')
    # 輪郭抽出・CapHeight 参照の対象限定受理は維持する。
    for label, mutate in (('hhea欠落', drop('hhea')),
                          ('vheaのみ', add_vhea)):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, mutate)
            check(f'{label} -> extract 受理 (既存境界)',
                  gen.extract_outline(font, 1)[0] == RECT_H)
            check(f'{label} -> cap_height_ref 受理 (既存境界)',
                  gen.cap_height_ref(font) == 1400)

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
        mp._check_metrics_table_pairs(font)
        check(f'{label} 対本判定・plan_bases 受理',
              'hhea' not in font.tables
              and 'hmtx' not in font.tables
              and mp.plan_bases(font, mp.ModifyConfig(), False)
              is not None,
              f"(vhea={'vhea' in font}, "
              f"numGlyphs={font['maxp'].numGlyphs})")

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


if __name__ == "__main__":
    raise SystemExit(main())
