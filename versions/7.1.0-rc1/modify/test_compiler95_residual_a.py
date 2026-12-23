#!/usr/bin/env python3
"""compiler95 系統A: 余分な metrics 辞書項目そのものの是正。

グリフ順 (glyphOrder) に無い余分な hmtx/vmtx metrics
辞書項目は compiler67/68 以来「保存時に無視される既存
境界」として受理のまま残FAILだった。実測 (是正前、
3グリフ合成フォント全テーブル実体化の構築形・reader
残存形とも): 別値の余分 metrics 'EXTRA' を hmtx/vmtx
辞書へ足した形は plan_bases・make_plan・apply_modify・
generate_payload・program_from_source の全入口を受理し、
保存・再読込でその metrics が黙って消えた (numGlyphs・
グリフ順は3のまま)。値が None・範囲外、非文字列キー
(整数・None)、空名キーの形も同様に素通りして落ちた。
compiler93 で余分な glyf 辞書項目 (グリフ実体) は閉じた
が、metrics 実体は同じく無言で失われていた。

候補比較では、再導出名一致の形式3.0変更形・宣言を消し
切った WOFF 由来形・sfntVersion 書換え形・生 post の
欄落ち構築形は正常形と区別できず閉じれば誤拒否になり、
予約フラグビット・scale 0・特異な 2x2・OVERLAP 両立て
等は意味が定まり保持される形 (x スケール0・
USE_MY_METRICS 複数は実在) で閉じれば保持を壊すため、
黙って化ける・消える形として閉じられる最重クラスは
metrics 余分項目だった。

是正は _check_materialized_metrics (compiler67/68) に
余分項目判定を加え、open_input・plan_bases・make_plan・
apply_modify・generate_payload・program_from_source の
全入口で、実体化済み hmtx/vmtx の辞書キーが証明済み
グリフ順に無い形を既存コード TH070 (新規診断なし) で
部分変更前に止めることである (plan_bases・
program_from_source・generate_payload 冒頭には従来
本判定の呼び出し自体が無かったため、余分項目だけを
_check_metrics_extra_items として置いた。欠落・値
不正は Payload/source metrics の補完・上書きで定まる
形があるため、それらの入口では従来境界のまま)。余分項目をグリフ順へ繰り入れる
修復は numGlyphs・post・loca・glyf 等の変更が一意に
定まらないため行わず、Payload metrics の順内補完・
上書きでも余分項目は免除しない。未実体化の lazy 入力
(展開時に辞書はグリフ順から作られ余分項目は生じない)、
辞書キーの並び替え (集合は同一)、list 形・境界値の
metrics、Payload metrics が順内欠落・不正値を補う形、
グリフ順が証明できない stub 形 (既存 TH070 判定へ
委譲)、extract_outline・cap_height_ref の対象限定
受理は維持する。正常入力の生成バイトは不変 (合成入力
673015a6643118e7…、DejaVuSans Modify Align
a44655de8212… は compiler83〜94 と一致)。システム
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
from fontTools.ttLib import TTFont, newTable  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
MALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
          'Baseline.AlignToGrid();')
GLYPH_SRC = f'glyph("A") {{ {MALIGN} }}'
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
DEJAVU_MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
NOTO_BI = '/usr/share/fonts/truetype/noto/NotoSans-BoldItalic.ttf'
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


def add_vertical(font):
    vhea = newTable('vhea')
    vmtx = newTable('vmtx')
    vhea.tableVersion = 0x00011000
    vhea.ascent, vhea.descent, vhea.lineGap = 1400, 0, 0
    vhea.advanceHeightMax = 1400
    vhea.minTopSideBearing = vhea.minBottomSideBearing = 0
    vhea.yMaxExtent = 1400
    vhea.caretSlopeRise, vhea.caretSlopeRun = 1, 0
    vhea.caretOffset = 0
    vhea.reserved1 = vhea.reserved2 = 0
    vhea.reserved3 = vhea.reserved4 = 0
    vhea.metricDataFormat = 0
    vhea.numberOfVMetrics = 3
    vmtx.metrics = {name: (1400, 0)
                    for name in font.getGlyphOrder()}
    font['vhea'] = vhea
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


def main() -> int:
    with tempfile.TemporaryDirectory() as td:
        plan = mp.make_plan(make_font(td, lambda f: None),
                            mp.ModifyConfig(), mp.Payload())
    direct_entries = (
        ('plan_bases',
         lambda font: mp.plan_bases(font, mp.ModifyConfig(),
                                    False)),
        ('make_plan',
         lambda font: mp.make_plan(font, mp.ModifyConfig(),
                                   mp.Payload())),
        ('apply_modify 迂回',
         lambda font: mp.apply_modify(font, mp.ModifyConfig(),
                                      mp.Payload(), plan)),
    )

    # --- 余分な metrics 辞書項目は直接全入口で TH070 ---
    def vmtx_extra(font):
        add_vertical(font)
        font['vmtx'].metrics['EXTRA'] = (500, 0)

    def both_extra(font):
        add_vertical(font)
        font['hmtx'].metrics['EXTRA'] = (500, 0)
        font['vmtx'].metrics['EXTRA'] = (500, 0)

    bad_forms = (
        ('hmtx 別値 EXTRA',
         lambda f: f['hmtx'].metrics.__setitem__(
             'EXTRA', (500, 0)),
         ('hmtx.metrics', "余分な項目が1件", "'EXTRA'")),
        ('hmtx 値 None',
         lambda f: f['hmtx'].metrics.__setitem__('EXTRA', None),
         ('hmtx.metrics', "余分な項目が1件", "'EXTRA'")),
        ('hmtx 値範囲外',
         lambda f: f['hmtx'].metrics.__setitem__(
             'EXTRA', (65536, -99999)),
         ('hmtx.metrics', "余分な項目が1件", "'EXTRA'")),
        ('hmtx 整数キー',
         lambda f: f['hmtx'].metrics.__setitem__(3, (500, 0)),
         ('hmtx.metrics', "余分な項目が1件", "先頭 3")),
        ('hmtx None キー',
         lambda f: f['hmtx'].metrics.__setitem__(None, (500, 0)),
         ('hmtx.metrics', "余分な項目が1件", "先頭 None")),
        ('hmtx 空名キー',
         lambda f: f['hmtx'].metrics.__setitem__('', (500, 0)),
         ('hmtx.metrics', "余分な項目が1件", "先頭 ''")),
        ('hmtx 余分2件',
         lambda f: (f['hmtx'].metrics.__setitem__('X', (1, 0)),
                    f['hmtx'].metrics.__setitem__('Y', (2, 0))),
         ('hmtx.metrics', "余分な項目が2件", "'X'")),
        ('vmtx EXTRA', vmtx_extra,
         ('vmtx.metrics', "余分な項目が1件", "'EXTRA'")),
        ('hmtx+vmtx 両方 EXTRA', both_extra,
         ('hmtx.metrics', "余分な項目が1件", "'EXTRA'")),
    )
    for label, mutate, needles in bad_forms:
        for entry_label, entry in direct_entries:
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                expect_th070(
                    f'余分な metrics 辞書項目 {label} 構築形 '
                    f'-> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    *needles)
    # apply_modify は部分変更前に止まり集合・順・辞書を変えない。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, lambda f: f['hmtx'].metrics.__setitem__(
                'EXTRA', (500, 0)))
        before_keys = set(font.keys())
        before_order = list(font.getGlyphOrder())
        before_metrics = list(font['hmtx'].metrics.keys())
        expect_th070('余分な metrics 項目 EXTRA -> apply_modify '
                     'TH070 (部分変更なし確認用)',
                     lambda: mp.apply_modify(
                         font, mp.ModifyConfig(), mp.Payload(), plan),
                     'hmtx.metrics', "'EXTRA'")
        check('apply_modify 拒否でテーブル集合・グリフ順・'
              'metrics 辞書キー不変',
              set(font.keys()) == before_keys
              and list(font.getGlyphOrder()) == before_order
              and list(font['hmtx'].metrics.keys())
              == before_metrics)
    # reader が残る書き換え形も同一境界。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, lambda f: f['hmtx'].metrics.__setitem__(
                'EXTRA', (500, 0)), constructed=False)
        expect_th070('余分な metrics 項目 EXTRA reader残存 '
                     '-> make_plan TH070',
                     lambda: mp.make_plan(font, mp.ModifyConfig(),
                                          mp.Payload()),
                     'hmtx.metrics', "'EXTRA'")
    # Payload metrics の順内補完・上書きでも余分項目は免除しない。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, lambda f: f['hmtx'].metrics.__setitem__(
                'EXTRA', (500, 0)))
        expect_th070('余分項目 + Payload metrics 上書き '
                     '-> make_plan TH070',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(),
                         mp.Payload(metrics={2: (900, 10)})),
                     'hmtx.metrics', "'EXTRA'")
    # ソース・生成経路も同一境界。
    for entry_label, entry in (
            ('generate_payload',
             lambda font: gen.generate_payload(
                 font, mp.ModifyConfig(), gen.Program())),
            ('program_from_source',
             lambda font: srcmod.program_from_source(
                 font, GLYPH_SRC))):
        for label, mutate, needles in (bad_forms[0], bad_forms[1],
                                       bad_forms[7]):
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                expect_th070(
                    f'余分な metrics 辞書項目 {label} 構築形 '
                    f'-> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    *needles)
    # 欠落・値不正は補完の対象になり得るため、補助入口
    # (plan_bases・program_from_source) では従来境界の
    # まま受理し、make_plan 側で補完分を除いて判定する。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, lambda f: f['hmtx'].metrics.__delitem__('A'))
        check('hmtx.metrics A欠落 -> plan_bases 受理 '
              '(補完対象・既存境界)',
              mp.plan_bases(font, mp.ModifyConfig(), False)
              is not None)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, lambda f: f['hmtx'].metrics.__delitem__('A'))
        check('hmtx.metrics A欠落 -> program_from_source 受理 '
              '(補完対象・既存境界)',
              srcmod.program_from_source(font, GLYPH_SRC)
              is not None)
    # 既存構造診断が本判定より先に立つ (順内欠落・値不正)。
    def missing_and_extra(font):
        del font['hmtx'].metrics['A']
        font['hmtx'].metrics['EXTRA'] = (500, 0)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, missing_and_extra)
        expect_th070('A 欠落 + 余分項目 -> make_plan は'
                     '欠落診断が先',
                     lambda: mp.make_plan(font, mp.ModifyConfig(),
                                          mp.Payload()),
                     'hmtx.metrics', "グリフ 'A' がなく")
    def invalid_and_extra(font):
        font['hmtx'].metrics['A'] = None
        font['hmtx'].metrics['EXTRA'] = (500, 0)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, invalid_and_extra)
        expect_th070('A=None + 余分項目 -> make_plan は'
                     '値診断が先',
                     lambda: mp.make_plan(font, mp.ModifyConfig(),
                                          mp.Payload()),
                     'hmtx.metrics', "['A']=None")

    # --- 正常形・既存受理は維持 (直接全入口) ---
    def shuffle_metrics(font):
        metrics = font['hmtx'].metrics
        font['hmtx'].metrics = {
            name: metrics[name]
            for name in reversed(list(metrics.keys()))}

    def list_values(font):
        font['hmtx'].metrics = {
            name: list(value)
            for name, value in font['hmtx'].metrics.items()}

    def boundary_values(font):
        font['hmtx'].metrics['H'] = (0, -32768)
        font['hmtx'].metrics['A'] = (65535, 32767)

    normal_forms = (
        ('一致', lambda f: None),
        ('辞書キー並び替え (集合同一)', shuffle_metrics),
        ('list 形の値', list_values),
        ('境界値', boundary_values),
        ('vmtx 一致', add_vertical),
    )
    for label, mutate in normal_forms:
        for entry_label, entry in direct_entries:
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                try:
                    entry(font)    # apply_modify は None を返す
                    accepted = True
                except Exception:
                    accepted = False
                check(f'正常形 {label} 構築形 '
                      f'-> {entry_label} 受理', accepted)
    # Payload metrics が順内欠落を補う形は従来どおり受理・生成。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, lambda f: f['hmtx'].metrics.__delitem__('A'))
        cfg = mp.ModifyConfig()
        payload = mp.Payload(metrics={2: (900, 10)})
        plan2 = mp.make_plan(font, cfg, payload)
        mp.apply_modify(font, cfg, payload, plan2)
        check('Payload metrics が A 欠落を補完 -> 受理・適用',
              font['hmtx'].metrics['A'] == (900, 10))
    # 未実体化 lazy 入力は本判定で hmtx を実体化しない。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, lazy=True, recalcBBoxes=False)
        mp._check_materialized_metrics(font)
        check('lazy 未実体化 -> 本判定受理・hmtx 未実体化のまま',
              'hmtx' not in font.tables)
    # stub 形: 余分項目は TH070、証明不能形は既存判定へ委譲。
    def stub(metrics, order=('.notdef', 'H')):
        return SimpleNamespace(
            tables={'hmtx': SimpleNamespace(metrics=metrics)},
            getGlyphOrder=lambda: list(order))
    expect_th070('stub 余分項目 -> 本判定 TH070',
                 lambda: mp._check_materialized_metrics(stub(
                     {'.notdef': (1, 0), 'H': (2, 0),
                      'X': (3, 0)})),
                 'hmtx.metrics', "'X'")
    check('stub 辞書一致 -> 本判定受理',
          mp._check_materialized_metrics(stub(
              {'.notdef': (1, 0), 'H': (2, 0)})) is None)
    check('stub 順未証明 -> 本判定は既存判定へ委譲 (受理)',
          mp._check_materialized_metrics(SimpleNamespace(
              tables={'hmtx': SimpleNamespace(
                  metrics={'X': (3, 0)})},
              getGlyphOrder=lambda: (_ for _ in ()).throw(
                  ValueError('no order')))) is None)
    # 輪郭抽出・CapHeight 参照の対象限定受理は維持する。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, lambda f: f['hmtx'].metrics.__setitem__(
                'EXTRA', (500, 0)))
        check('余分項目 EXTRA -> extract 受理 (既存境界)',
              gen.extract_outline(font, 1)[0] == RECT_H)
        check('余分項目 EXTRA -> cap_height_ref 受理 (既存境界)',
              gen.cap_height_ref(font) == 1400)

    # --- 実フォント (誤拒否なし) ---
    for label, path in (('DejaVuSans', DEJAVU),
                        ('DejaVuSansMono', DEJAVU_MONO),
                        ('NotoSans-BoldItalic', NOTO_BI),
                        ('NotoMono', NOTO_MONO),
                        ('LiberationSerif', LIBERATION_SERIF),
                        ('Sazanami', str(SAZANAMI))):
        if not Path(path).is_file():
            check(f'{label} 本判定 (ファイル無しのため対象外)',
                  True)
            continue
        font = TTFont(path, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        _hmtx = font['hmtx']
        _vmtx = font['vmtx'] if 'vmtx' in font else None
        mp._check_materialized_metrics(font)
        check(f'{label} metrics 辞書キー本判定・plan_bases 受理',
              set(_hmtx.metrics.keys()) == set(_order)
              and (_vmtx is None
                   or set(_vmtx.metrics.keys()) == set(_order))
              and mp.plan_bases(font, mp.ModifyConfig(), False)
              is not None,
              f"(numGlyphs={font['maxp'].numGlyphs})")

    # --- 生成バイト不変 (正常入力) ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        # ハッシュ固定用の合成入力は compiler83〜94 と同じ形
        # (H・A とも同一矩形・lsb 100) で作る。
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
