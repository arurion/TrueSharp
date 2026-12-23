#!/usr/bin/env python3
"""compiler68: 残FAIL縮小 (系統A)。

実体化済み metrics 値の形・範囲の不正。compiler62〜67 は
宣言・長さ・テーブル対・必須テーブル全般・metrics 辞書の
グリフ欠落を是正したが、値の形・範囲の不正は残FAIL
だった。実測 (是正前): 直接 TTFont で hmtx.metrics の値を
None・整数・文字列・要素数1/3の対・文字列/None要素の対に
すると make_plan・apply_modify (整列のみ) を素通りし保存時に
未捕捉 TypeError/ValueError、advance が負・65536以上または
lsb が int16 範囲外では保存時に未捕捉
struct.error/OverflowError、float 要素は保存時に黙って
丸められて値が変わり、bool 要素は 0/1 として黙って
出力された。vmtx.metrics も同形だった。ファイル経路では
fontTools が欄の型どおりに実体化するためこの形は生じない。

是正は、advance (uint16)・lsb/tsb (int16) の欄へ書けない
形・範囲の値を、他のテーブルから一意に定まらず修復
できないため構造として読めない入力として TH070 で止める
ことである (仕様5.7.1節の loca 切断・glyf 切断、
compiler62〜67 と同扱い。新規診断コードなし)。判定は
open_input・make_plan・apply_modify 冒頭の全入口で
実体化済みテーブルだけを見て行い (lazy は実体化しない)、
make_plan 後に壊された形や make_plan を経ない直接
apply_modify でも部分変更前に止める。list 形の整数対は
Payload metrics の既存検証と同じく従来どおり受理し、
Payload metrics が不正値を持つ gid 自体を明示指定して
上書きする形はその値で一意に定まり従来どおり受理・生成
されていたため止めない。グリフ順に無い余分な辞書項目は
当時保存時に無視されるため対象外としたが、compiler95
で黙って落ちる metrics 実体の消失として TH070 に含めた。
正常入力の生成バイトは不変である。

残FAIL: head.unitsPerEm 範囲外の直接 TTFont 素通り、
グリフ順が読めない形での metrics 欠落・値不正、生バイト列が
読めない形の hhea/vhea 宣言・長さ、末尾余分バイト自体、
必須テーブルが存在するが内容が構造不正な形の全般検証
(個別是正済みの範囲を除く)、後方ジャンプ越し保持状態、
上界証明不能な動的添字/点番号、非単点 FDEF ID、CVT 規範の
本文明記、注釈なし素通り (意図的維持)、UNINTEGRATED 3件。
失敗は FAIL 明示・非0終了。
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


def broken_font(td, tag, name, value, vertical=False):
    base = str(Path(td) / 'base.ttf')
    build_base(base, vertical=vertical)
    font = TTFont(base, recalcBBoxes=False)
    font[tag].metrics[name] = value
    return font


def applied_metrics(td, font, payload=None):
    cfg = mp.ModifyConfig()
    payload = payload or mp.Payload()
    plan = mp.make_plan(font, cfg, payload)
    mp.apply_modify(font, cfg, payload, plan)
    out = str(Path(td) / 'o.ttf')
    font.save(out)
    return TTFont(out, recalcBBoxes=False)


def main() -> int:
    # --- hmtx 値不正: make_plan 冒頭で TH070 ---
    # 是正前は make_plan・apply_modify を素通りし保存時に
    # 未捕捉例外、または float 丸め・bool の 0/1 化で
    # 黙って値が変わって出力されていた。
    bad_h = [None, 1000, 'ab', (1000,), (1000, 100, 5), (),
             (1000.0, 100), (1000.5, 100), ('1000', 100),
             (None, 100), (True, 100), (1000, True),
             (-1, 100), (65536, 100),
             (1000, -32769), (1000, 32768)]
    for value in bad_h:
        with tempfile.TemporaryDirectory() as td:
            font = broken_font(td, 'hmtx', 'H', value)
            before = dict(font['hmtx'].metrics)
            expect_th070(
                f'hmtx.metrics H={value!r} -> make_plan TH070',
                lambda: mp.make_plan(font, mp.ModifyConfig(),
                                     mp.Payload()),
                'hmtx', 'H')
            check(f'hmtx.metrics H={value!r} で辞書不変',
                  dict(font['hmtx'].metrics) == before)
    for name in ('.notdef', 'A'):
        with tempfile.TemporaryDirectory() as td:
            font = broken_font(td, 'hmtx', name, (-1, 100))
            expect_th070(
                f'hmtx.metrics {name}=(-1,100) -> TH070',
                lambda: mp.make_plan(font, mp.ModifyConfig(),
                                     mp.Payload()),
                'hmtx', name)
    # --- vmtx 値不正も同形 ---
    bad_v = [None, (1400,), (-1, 0), (65536, 0),
             (1400, 32768), (1400, -32769),
             (1400.5, 0), (True, 0)]
    for value in bad_v:
        with tempfile.TemporaryDirectory() as td:
            font = broken_font(td, 'vmtx', 'H', value,
                               vertical=True)
            expect_th070(
                f'vmtx.metrics H={value!r} -> make_plan TH070',
                lambda: mp.make_plan(font, mp.ModifyConfig(),
                                     mp.Payload()),
                'vmtx', 'H')
    # 複数不正はグリフ順の最初、hmtx/vmtx 両方不正は hmtx を報告。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, recalcBBoxes=False)
        font['hmtx'].metrics['A'] = None
        font['hmtx'].metrics['.notdef'] = None
        expect_th070('hmtx.metrics A+.notdef不正 -> .notdef',
                     lambda: mp.make_plan(font, mp.ModifyConfig(),
                                          mp.Payload()),
                     'hmtx', '.notdef')
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base, vertical=True)
        font = TTFont(base, recalcBBoxes=False)
        font['hmtx'].metrics['A'] = None
        font['vmtx'].metrics['H'] = None
        expect_th070('hmtx/vmtx両方不正 -> hmtx',
                     lambda: mp.make_plan(font, mp.ModifyConfig(),
                                          mp.Payload()),
                     'hmtx', 'A')

    # --- make_plan 後破壊 / make_plan 迂回でも apply で止まる ---
    for tag, vertical in (('hmtx', False), ('vmtx', True)):
        with tempfile.TemporaryDirectory() as td:
            base = str(Path(td) / 'base.ttf')
            build_base(base, vertical=vertical)
            font = TTFont(base, recalcBBoxes=False)
            cfg, payload = mp.ModifyConfig(), mp.Payload()
            plan = mp.make_plan(font, cfg, payload)
            font[tag].metrics['A'] = (65536, 0)
            before = set(font.keys())
            expect_th070(
                f'make_plan後 {tag}.metrics A破壊 -> apply TH070',
                lambda: mp.apply_modify(font, cfg, payload, plan),
                tag, 'A')
            check(f'make_plan後 {tag}破壊でテーブル集合不変',
                  set(font.keys()) == before)
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        intact = TTFont(base, recalcBBoxes=False)
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(intact, cfg, payload)
        font = broken_font(td, 'hmtx', 'H', None)
        expect_th070('make_plan迂回 hmtx値不正 -> apply TH070',
                     lambda: mp.apply_modify(font, cfg, payload,
                                             plan),
                     'hmtx', 'H')

    # --- Payload metrics: 上書きしない不正は TH070、上書きは従来受理 ---
    with tempfile.TemporaryDirectory() as td:
        font = broken_font(td, 'hmtx', 'A', None)
        expect_th070(
            'hmtx A不正 + Payload metrics Hのみ -> TH070',
            lambda: mp.make_plan(
                font, mp.ModifyConfig(),
                mp.Payload(metrics={1: (1600, 100)})),
            'hmtx', 'A')
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, recalcBBoxes=False)
        font['hmtx'].metrics['H'] = None
        font['hmtx'].metrics['A'] = (-1, 100)
        expect_th070(
            'hmtx H+A不正 + Payload metrics Hのみ -> AでTH070',
            lambda: mp.make_plan(
                font, mp.ModifyConfig(),
                mp.Payload(metrics={1: (1600, 100)})),
            'hmtx', 'A')
    with tempfile.TemporaryDirectory() as td:
        font = broken_font(td, 'hmtx', 'H', (-1, 100))
        out = applied_metrics(
            td, font, mp.Payload(metrics={1: (1600, 100)}))
        check('hmtx H不正 + Payload metrics H上書き -> 従来受理',
              dict(out['hmtx'].metrics)
              == {**METRICS, 'H': (1600, 100)})
    with tempfile.TemporaryDirectory() as td:
        font = broken_font(td, 'vmtx', 'H', None, vertical=True)
        expect_th070(
            'vmtx H不正 + Payload metrics H -> TH070 (上書き欄なし)',
            lambda: mp.make_plan(
                font, mp.ModifyConfig(),
                mp.Payload(metrics={1: (1600, 100)})),
            'vmtx', 'H')

    # --- 従来受理の維持: list 形・境界値・余分項目 ---
    with tempfile.TemporaryDirectory() as td:
        font = broken_font(td, 'hmtx', 'H', [1000, 100])
        out = applied_metrics(td, font)
        check('hmtx.metrics H=[1000,100] list形 -> 不変',
              dict(out['hmtx'].metrics) == METRICS)
    for value in ((0, -32768), (65535, 32767)):
        with tempfile.TemporaryDirectory() as td:
            font = broken_font(td, 'hmtx', 'H', value)
            out = applied_metrics(td, font)
            check(f'hmtx.metrics H={value!r} 境界値 -> 不変',
                  dict(out['hmtx'].metrics)
                  == {**METRICS, 'H': value})
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, recalcBBoxes=False)
        font['hmtx'].metrics['ZZZ'] = None
        # compiler95: 余分項目は値によらず TH070 (閉じた
        # 対象そのものへの旧期待追随。期待緩和ではない)。
        expect_th070(
            'hmtx.metrics 余分項目ZZZ=None -> make_plan '
            'TH070 (compiler95)',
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
        'stub hmtx A=None -> TH070',
        lambda: mp._check_materialized_metrics(stub(
            {'hmtx': stub_table({**METRICS, 'A': None})})),
        'hmtx', 'A')
    expect_th070(
        'stub hmtx A=(65536,0) -> TH070',
        lambda: mp._check_materialized_metrics(stub(
            {'hmtx': stub_table({**METRICS, 'A': (65536, 0)})})),
        'hmtx', 'A')
    try:
        mp._check_materialized_metrics(
            stub({'hmtx': stub_table({**METRICS, 'A': None})}),
            filled_gids={2})
        check('stub hmtx A不正 + 上書きgid2 -> 不変', True)
    except Exception as e:
        check('stub hmtx A不正 + 上書きgid2 -> 不変', False,
              f'({type(e).__name__}: {e})')
    expect_th070(
        'stub vmtx A不正 + 上書きgid2 -> TH070 (上書き欄なし)',
        lambda: mp._check_materialized_metrics(
            stub({'vmtx': stub_table({**VMETRICS, 'A': None})}),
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
        tables={'hmtx': stub_table({'A': None})},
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
