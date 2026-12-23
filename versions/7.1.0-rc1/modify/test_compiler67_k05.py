#!/usr/bin/env python3
"""compiler67: 残FAIL縮小 (系統A)。

実体化済み metrics 辞書のグリフ欠落。compiler62〜66 は
宣言・長さ・テーブル対・必須テーブル全般の構造不正を
是正したが、実体化済み hmtx/vmtx の metrics 辞書から
グリフが欠けた形は残FAILだった。実測 (是正前): 直接
TTFont で hmtx.metrics から .notdef/H/A のいずれかを
削除すると make_plan・apply_modify (整列のみ) を素通りし
保存時に未捕捉 KeyError、Payload metrics 明示時は
apply_modify 内で未捕捉 KeyError、vmtx.metrics の欠落も
保存時に未捕捉 KeyError、metrics が辞書でない形は保存時
に未捕捉 TypeError となった。ファイル経路では fontTools
が全グリフ分を実体化するためこの形は生じない。

是正は、欠けた advance/lsb が他のテーブルから一意に
定まらず修復できないため構造として読めない入力として
TH070 で止めることである (仕様5.7.1節の loca 切断・
glyf 切断、compiler62〜66 と同扱い。新規診断コード
なし)。判定は open_input・make_plan・apply_modify 冒頭の
全入口で実体化済みテーブルだけを見て行い (lazy は
実体化しない)、make_plan 後に削除された形や make_plan
を経ない直接 apply_modify でも部分変更前に止める。
Payload metrics が欠けた gid を明示指定する形はその値で
一意に定まり従来どおり受理・生成されていたため止めない。
グリフ順に無い余分な辞書項目は当時保存時に無視される
ため対象外としたが、compiler95 で黙って落ちる metrics
実体の消失として TH070 に含めた。正常入力の生成バイト
は不変である。

残FAIL: metrics 値の形・範囲の不正、グリフ順が読めない
形、生バイト列が読めない形の hhea/vhea 宣言・長さ、
末尾余分バイト自体、必須テーブルが存在するが内容が
構造不正な形の全般検証 (個別是正済みの範囲を除く)、
後方ジャンプ越し保持状態、上界証明不能な動的添字/点番号、
非単点 FDEF ID、CVT 規範の本文明記、注釈なし素通り
(意図的維持)、UNINTEGRATED 3件。失敗は FAIL 明示・
非0終了。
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
import fullpath  # noqa: E402
import modify_proto as mp  # noqa: E402
import source as srcmod  # noqa: E402
from fontTools.ttLib import TTFont, newTable  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
ALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid();')
MALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
          'Baseline.AlignToGrid();')
GLYPH_SRC = f'glyph("A") {{ {MALIGN} }}'
SHP1 = ('unsafe(AllowStackGlitch) { asm { PUSHB[0] 0; '
        'SHP[1]; } }')
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
DEJAVU_MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
NOTO_BI = '/usr/share/fonts/truetype/noto/NotoSans-BoldItalic.ttf'
SAZANAMI = (Path(__file__).resolve().parents[4]
            / 'projects/github-review/OpenSyobonAction'
            / 'res/sazanami-gothic.ttf')
ORDER = ['.notdef', 'H', 'A']
METRICS = {'.notdef': (1024, 100), 'H': (1000, 100),
           'A': (1000, 100)}
VMETRICS = {n: (1400, 0) for n in ORDER}


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def build_base(path, vertical=False):
    rect = [[(100, 0), (100, 1400), (900, 1400), (900, 0)]]
    fullfont.make(path, [('H', 0x48, rect), ('A', 0x41, rect)],
                  [1000, 1000], lsbs=[100, 100])
    if vertical:
        f = TTFont(path, recalcBBoxes=False)
        vhea = newTable('vhea')
        vmtx = newTable('vmtx')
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
        vmtx.metrics = dict(VMETRICS)
        f['vhea'] = vhea
        f['vmtx'] = vmtx
        f.save(path)


def expect_th070(label, fn, *needles):
    try:
        fn()
        check(label, False, '(受理された)')
    except mp.ModifyError as e:
        check(label, e.code == mp.TH070
              and all(n in e.message for n in needles),
              f"({e.code}: {e.message})")
    except Exception as e:  # 未捕捉例外は FAIL として明示
        check(label, False, f'(未捕捉 {type(e).__name__}: {e})')


def broken_font(td, tag, missing, vertical=False):
    base = str(Path(td) / 'base.ttf')
    build_base(base, vertical=vertical)
    font = TTFont(base, recalcBBoxes=False)
    for name in missing:
        del font[tag].metrics[name]
    return font


def main() -> int:
    # --- hmtx 欠落: make_plan 冒頭で TH070、辞書は不変 ---
    # 是正前は make_plan・apply_modify を素通りし保存時に
    # 未捕捉 KeyError だった。
    for name in ORDER:
        with tempfile.TemporaryDirectory() as td:
            font = broken_font(td, 'hmtx', (name,))
            before = dict(font['hmtx'].metrics)
            expect_th070(
                f'hmtx.metrics {name}欠落 -> make_plan TH070',
                lambda: mp.make_plan(font, mp.ModifyConfig(),
                                     mp.Payload()),
                'hmtx', name)
            check(f'hmtx.metrics {name}欠落で辞書不変',
                  dict(font['hmtx'].metrics) == before)
    # --- vmtx 欠落も同形 ---
    for name in ORDER:
        with tempfile.TemporaryDirectory() as td:
            font = broken_font(td, 'vmtx', (name,), vertical=True)
            expect_th070(
                f'vmtx.metrics {name}欠落 -> make_plan TH070',
                lambda: mp.make_plan(font, mp.ModifyConfig(),
                                     mp.Payload()),
                'vmtx', name)
    # 複数欠落はグリフ順の最初、hmtx/vmtx 両方欠落は hmtx を報告。
    with tempfile.TemporaryDirectory() as td:
        font = broken_font(td, 'hmtx', ('A', '.notdef'))
        expect_th070('hmtx.metrics A+.notdef欠落 -> .notdef',
                     lambda: mp.make_plan(font, mp.ModifyConfig(),
                                          mp.Payload()),
                     'hmtx', '.notdef')
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base, vertical=True)
        font = TTFont(base, recalcBBoxes=False)
        del font['hmtx'].metrics['A']
        del font['vmtx'].metrics['H']
        expect_th070('hmtx/vmtx両方欠落 -> hmtx',
                     lambda: mp.make_plan(font, mp.ModifyConfig(),
                                          mp.Payload()),
                     'hmtx', 'A')

    # --- make_plan 後削除 / make_plan 迂回でも apply で止まる ---
    for tag, vertical in (('hmtx', False), ('vmtx', True)):
        with tempfile.TemporaryDirectory() as td:
            base = str(Path(td) / 'base.ttf')
            build_base(base, vertical=vertical)
            font = TTFont(base, recalcBBoxes=False)
            cfg, payload = mp.ModifyConfig(), mp.Payload()
            plan = mp.make_plan(font, cfg, payload)
            del font[tag].metrics['A']
            before = set(font.keys())
            expect_th070(
                f'make_plan後 {tag}.metrics A削除 -> apply TH070',
                lambda: mp.apply_modify(font, cfg, payload, plan),
                tag, 'A')
            check(f'make_plan後 {tag}削除でテーブル集合不変',
                  set(font.keys()) == before)
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        intact = TTFont(base, recalcBBoxes=False)
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(intact, cfg, payload)
        font = broken_font(td, 'hmtx', ('H',))
        expect_th070('make_plan迂回 hmtx欠落 -> apply TH070',
                     lambda: mp.apply_modify(font, cfg, payload,
                                             plan),
                     'hmtx', 'H')

    # --- Payload metrics: 補わない欠落は TH070、補う形は従来受理 ---
    with tempfile.TemporaryDirectory() as td:
        font = broken_font(td, 'hmtx', ('A',))
        expect_th070(
            'hmtx A欠落 + Payload metrics Hのみ -> TH070',
            lambda: mp.make_plan(
                font, mp.ModifyConfig(),
                mp.Payload(metrics={1: (1600, 100)})),
            'hmtx', 'A')
    with tempfile.TemporaryDirectory() as td:
        font = broken_font(td, 'hmtx', ('H', 'A'))
        expect_th070(
            'hmtx H+A欠落 + Payload metrics Hのみ -> AでTH070',
            lambda: mp.make_plan(
                font, mp.ModifyConfig(),
                mp.Payload(metrics={1: (1600, 100)})),
            'hmtx', 'A')
    with tempfile.TemporaryDirectory() as td:
        font = broken_font(td, 'hmtx', ('H',))
        cfg = mp.ModifyConfig()
        payload = mp.Payload(metrics={1: (1600, 100)})
        plan = mp.make_plan(font, cfg, payload)
        mp.apply_modify(font, cfg, payload, plan)
        out = str(Path(td) / 'o.ttf')
        font.save(out)
        check('hmtx H欠落 + Payload metrics H補完 -> 従来受理',
              dict(TTFont(out)['hmtx'].metrics)
              == {**METRICS, 'H': (1600, 100)})

    # --- metrics が辞書でない形も TH070 ---
    for tag, vertical, value in (('hmtx', False, None),
                                 ('hmtx', False, []),
                                 ('vmtx', True, None)):
        with tempfile.TemporaryDirectory() as td:
            base = str(Path(td) / 'base.ttf')
            build_base(base, vertical=vertical)
            font = TTFont(base, recalcBBoxes=False)
            font[tag].metrics = value
            expect_th070(
                f'{tag}.metrics={value!r} -> TH070',
                lambda: mp.make_plan(font, mp.ModifyConfig(),
                                     mp.Payload()),
                tag)

    # --- 余分な辞書項目は compiler95 で TH070 ---
    # (閉じた対象そのものへの旧期待追随。期待緩和ではない)
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, recalcBBoxes=False)
        font['hmtx'].metrics['ZZZ'] = (500, 0)
        expect_th070(
            'hmtx.metrics 余分項目ZZZ -> make_plan TH070 '
            '(compiler95)',
            lambda: mp.make_plan(font, mp.ModifyConfig(),
                                 mp.Payload()),
            'hmtx.metrics', '余分な項目が1件', "'ZZZ'")

    # --- stub 単体 ---
    def stub(tables, order=ORDER):
        return SimpleNamespace(
            tables=tables, getGlyphOrder=lambda: list(order))

    def stub_table(metrics):
        return SimpleNamespace(metrics=metrics)

    try:
        mp._check_materialized_metrics(
            stub({'hmtx': stub_table(dict(METRICS))}))
        check('stub hmtx完全 -> 不変', True)
    except Exception as e:
        check('stub hmtx完全 -> 不変', False,
              f'({type(e).__name__}: {e})')
    expect_th070(
        'stub hmtx A欠落 -> TH070',
        lambda: mp._check_materialized_metrics(stub(
            {'hmtx': stub_table(
                {k: v for k, v in METRICS.items()
                 if k != 'A'})})),
        'hmtx', 'A')
    try:
        mp._check_materialized_metrics(
            stub({'hmtx': stub_table(
                {k: v for k, v in METRICS.items()
                 if k != 'A'})}),
            filled_gids={2})
        check('stub hmtx A欠落 + 補完gid2 -> 不変', True)
    except Exception as e:
        check('stub hmtx A欠落 + 補完gid2 -> 不変', False,
              f'({type(e).__name__}: {e})')
    expect_th070(
        'stub vmtx A欠落 + 補完gid2 -> TH070 (補完欄なし)',
        lambda: mp._check_materialized_metrics(
            stub({'vmtx': stub_table(
                {k: v for k, v in VMETRICS.items()
                 if k != 'A'})}),
            filled_gids={2}),
        'vmtx', 'A')
    try:
        mp._check_materialized_metrics(
            stub({'hmtx': None, 'vmtx': None}))
        check('stub lazy (未実体化) -> 不変', True)
    except Exception as e:
        check('stub lazy (未実体化) -> 不変', False,
              f'({type(e).__name__}: {e})')
    bad_order = SimpleNamespace(
        tables={'hmtx': stub_table({})},
        getGlyphOrder=lambda: (_ for _ in ()).throw(
            KeyError('glyph00003')))
    try:
        mp._check_materialized_metrics(bad_order)
        check('stub グリフ順が読めない -> 数えない (残FAIL)', True)
    except Exception as e:
        check('stub グリフ順が読めない -> 数えない (残FAIL)',
              False, f'({type(e).__name__}: {e})')

    # --- 正常入力は不変 ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build_base(base, vertical=True)
        srcmod.modify_source(base, out, mp.ModifyConfig(),
                             GLYPH_SRC)
        f = TTFont(out, recalcBBoxes=False)
        check('正常入力 (v対あり) -> metrics/vmetrics不変',
              dict(f['hmtx'].metrics) == METRICS
              and dict(f['vmtx'].metrics) == VMETRICS)
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build_base(base)
        mp.modify_file(base, out, mp.ModifyConfig(),
                       mp.Payload(metrics={1: (1600, 100)}))
        check('ファイル経路 Payload metrics -> 従来どおり',
              dict(TTFont(out)['hmtx'].metrics)
              == {**METRICS, 'H': (1600, 100)})
    # lazy テーブルは検査・make_plan で実体化しない。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base, vertical=True)
        font = TTFont(base, lazy=True, recalcBBoxes=False)
        mp._check_materialized_metrics(font)
        check('lazy hmtx/vmtx 検査で実体化なし',
              font.tables.get('hmtx') is None
              and font.tables.get('vmtx') is None)
        mp.make_plan(font, mp.ModifyConfig(), mp.Payload())
        check('lazy hmtx/vmtx make_planで実体化なし',
              font.tables.get('hmtx') is None
              and font.tables.get('vmtx') is None)
    # 実フォント: 実体化済み完全辞書は不変、lazy は実体化なし。
    for label, path in (('DejaVuSans', DEJAVU),
                        ('DejaVuSansMono', DEJAVU_MONO),
                        ('NotoSans-BoldItalic', NOTO_BI),
                        ('Sazanami', str(SAZANAMI))):
        if not Path(path).is_file():
            check(f'{label} metrics検査 (ファイル無しのため対象外)',
                  True)
            continue
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        mp._check_materialized_metrics(font)
        lazy_ok = font.tables.get('hmtx') is None
        metrics = font['hmtx'].metrics
        mp._check_materialized_metrics(font)
        check(f'{label} 実体化なし・完全辞書不変',
              lazy_ok
              and len(metrics) >= len(font.getGlyphOrder()))

    # --- 分類不変形のハッシュ一致 (compiler40/41 ピン) ---
    r = fullpath.compile_source(f'glyph("A") {{ {SHP1} {ALIGN} }}')
    got_hash = hashlib.sha256(r.font_bytes or b'').hexdigest()
    check('font_bytes: Standalone単独SHP1不変',
          r.codes == [] and got_hash.startswith('a3b67c187929913b'),
          f"({r.codes}, {got_hash[:12]}…)")
    r = fullpath.compile_source(f'glyph("A") {{ {ALIGN} }}')
    got_hash = hashlib.sha256(r.font_bytes or b'').hexdigest()
    check('font_bytes: Standalone Alignのみ不変',
          r.codes == [] and got_hash.startswith('9d2643200f39f2b7'),
          f"({r.codes}, {got_hash[:12]}…)")
    with tempfile.TemporaryDirectory() as td:
        out = str(Path(td) / 'out.ttf')
        srcmod.modify_source(
            DEJAVU, out, mp.ModifyConfig(),
            f'glyph("H") {{ {SHP1} {MALIGN} }}')
        got_hash = hashlib.sha256(Path(out).read_bytes()).hexdigest()
        check('Modify既定SHP1: 出力バイト不変',
              got_hash.startswith('53c105f0ba31503a'),
              f"({got_hash[:12]}…)")

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
