#!/usr/bin/env python3
"""compiler65: K05 残FAIL縮小 (系統A)。

両方とも無い hhea/hmtx の直接 TTFont の是正。compiler62/63/64
は宣言の構造不正・hhea/vhea 長不正・片方だけのメトリクス
テーブル対を修復または TH070 としたが、hhea/hmtx が両方とも
無い形は必須テーブル全般の直接 API 検証の問題として残FAILと
していた。実測 (是正前): ファイル経路では必須テーブル検査で
TH070 だったが、open_input を経ない直接 TTFont (lazy) では
make_plan・apply_modify を素通りし、必須テーブル hhea/hmtx を
欠いたままの出力が黙って生成された (出力テーブルに hhea/hmtx
が無く、metrics を読めない)。安全側でない既存受理である
(実体化済み metrics 辞書の欠落は直接 API で辞書を壊した場合の
未捕捉 KeyError であり黙って壊れた出力を出さないため、
本弾では両方とも無い hhea/hmtx を優先した)。

是正は、hhea/hmtx が両方とも無い形を、必須テーブル
(REQUIRED_TABLES) の欠落であり欠けた宣言値・metrics が他の
テーブルから一意に定まらず修復できないため、構造として
読めない入力として TH070 で止めることである (仕様5.7.1節の
loca 切断・glyf 切断、compiler62/63/64 と同扱い。新規診断
コードなし)。対の有無は実体化・生バイト列の可読性によらず
証明できるため、実体化済み・生バイト列が読めない形でも
止める。両方とも無い vhea/vmtx は垂直メトリクスなしの正常形
として不変。正常入力 (システムフォント1,845件で hhea/hmtx は
全件両方あり、vhea/vmtx は両方あり3件・両方なし1,842件) は
不変で実体化もしない。判定は open_input と apply_modify
冒頭の両方で行う (_repair_metrics_count 内、冪等。ファイル
経路では必須テーブル検査が先に TH070 とする)。

残FAIL: 他の必須テーブル (head/maxp/cmap/glyf/loca/post) の
直接 TTFont 検証、実体化済み metrics 辞書の欠落、生バイト列が
読めない形の宣言・長さ、末尾余分バイト自体、後方ジャンプ
越し保持状態、上界証明不能な動的添字/点番号、非単点
FDEF ID、CVT 規範の本文明記、注釈なし素通り (意図的維持)、
UNINTEGRATED 3件。失敗は FAIL 明示・非0終了。
"""
from __future__ import annotations

import hashlib
import io
import struct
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
METRICS = {'.notdef': (1024, 100), 'H': (1000, 100),
           'A': (1000, 100)}


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def build_base(path, v=False, nhm=None):
    rect = [[(100, 0), (100, 1400), (900, 1400), (900, 0)]]
    fullfont.make(path, [('H', 0x48, rect), ('A', 0x41, rect)],
                  [1000, 1000], lsbs=[100, 100])
    if v:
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
        vmtx.metrics = {n: (1400, 0) for n in f.getGlyphOrder()}
        f['vhea'] = vhea
        f['vmtx'] = vmtx
        f.save(path)
    if nhm is not None:
        f = TTFont(path, recalcBBoxes=False)
        f['hhea'].numberOfHMetrics = nhm
        f.save(path)


def drop_h_pair(path):
    f = TTFont(path, recalcBBoxes=False)
    del f['hhea']
    del f['hmtx']
    f.save(path)


def expect_th070(label, mutate, run, v=False):
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build_base(base, v=v)
        mutate(base)
        try:
            run(base, out)
            check(label, False, '(受理された)')
        except mp.ModifyError as e:
            check(label, e.code == mp.TH070
                  and not Path(out).exists(),
                  f"({e.code}: {e.message})")
        except Exception as e:  # 未捕捉例外は FAIL として明示
            check(label, False,
                  f'(未捕捉 {type(e).__name__}: {e})')


def align(base, out, **kw):
    srcmod.modify_source(base, out, mp.ModifyConfig(**kw),
                         GLYPH_SRC)


class StubFont(dict):
    """生テーブルだけを持つ font の stub (対検査の単体用)。"""

    def __init__(self, order, raw_tables, materialized=None):
        super().__init__((tag, None) for tag in raw_tables)
        self._order = order
        self.tables = dict(materialized or {})
        for tag in raw_tables:
            self.tables.setdefault(tag, None)
        blob = b''
        entries = {}
        for tag, raw in raw_tables.items():
            entries[tag] = SimpleNamespace(offset=len(blob),
                                           length=len(raw))
            blob += raw
        self.reader = SimpleNamespace(file=io.BytesIO(blob),
                                      tables=entries)
        for tag, table in (materialized or {}).items():
            dict.__setitem__(self, tag, table)

    def getGlyphOrder(self):
        return self._order


def head_raw(declared=2):
    raw = bytearray(36)
    struct.pack_into('>H', raw, 34, declared)
    return bytes(raw)


def stub_th070(label, font):
    try:
        mp._repair_metrics_count(font)
        check(label, False, '(受理された)')
    except mp.ModifyError as e:
        check(label, e.code == mp.TH070, f"({e.code})")


def direct_th070(label, font, payload=None):
    cfg = mp.ModifyConfig()
    payload = payload if payload is not None else mp.Payload()
    try:
        # compiler66 追随 (計上強化方向): 必須テーブル全般の
        # 検査が make_plan 冒頭へ入り、h対両方なしも apply
        # 冒頭より前に TH070 となる (詳細は
        # test_compiler66_k05)。
        plan = mp.make_plan(font, cfg, payload)
        mp.apply_modify(font, cfg, payload, plan)
        check(label, False, '(受理された)')
    except mp.ModifyError as e:
        check(label, e.code == mp.TH070
              and 'hhea' not in font and 'hmtx' not in font,
              f"({e.code}: {e.message})")
    except Exception as e:  # 未捕捉例外は FAIL として明示
        check(label, False, f'(未捕捉 {type(e).__name__}: {e})')


def main() -> int:
    # --- 両方とも無い hhea/hmtx は TH070 ---
    # ファイル経路は従来から必須テーブル検査で TH070 (維持)。
    expect_th070('ファイル経路 h対両方なし -> TH070',
                 drop_h_pair, align)
    expect_th070('ファイル経路 h対両方なし・v対あり -> TH070',
                 drop_h_pair, align, v=True)
    # チェックサム不一致の明示許可でも構造破損は継続しない。
    expect_th070(
        'h対両方なし + allow_checksum_mismatch -> TH070',
        drop_h_pair,
        lambda b, o: align(b, o, allow_checksum_mismatch=True))
    # metrics 明示経路でも未捕捉例外でなく TH070。
    expect_th070(
        'h対両方なし + ソース metrics -> TH070',
        drop_h_pair,
        lambda b, o: srcmod.modify_source(
            b, o, mp.ModifyConfig(),
            'metrics("H") { advance = 1600.funits; } '
            + GLYPH_SRC))
    expect_th070(
        'h対両方なし + 直接Payload metrics -> TH070',
        drop_h_pair,
        lambda b, o: mp.modify_file(
            b, o, mp.ModifyConfig(),
            mp.Payload(metrics={1: (1600, 100)})))

    # open_input を経ない直接 TTFont (lazy) でも apply_modify
    # 冒頭で止まる (是正前はここを素通りし、hhea/hmtx を
    # 欠いた出力が黙って生成された)。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        drop_h_pair(base)
        font = TTFont(base, lazy=True, recalcBBoxes=False)
        direct_th070('直接TTFont(lazy) h対両方なし -> TH070', font)
    # v対が両方あっても h対の欠落は補えない。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base, v=True)
        drop_h_pair(base)
        font = TTFont(base, lazy=True, recalcBBoxes=False)
        direct_th070('直接TTFont(lazy) h対両方なし・v対あり'
                     ' -> TH070', font)
    # 実体化済み (非 lazy) でも対の有無は証明できるため止める。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, recalcBBoxes=False)
        del font['hhea']
        del font['hmtx']
        direct_th070('直接TTFont(実体化済み) h対両方なし'
                     ' -> TH070', font)
    # 直接 Payload metrics でも TH070 (是正前は TH073
    # 「hmtx がないため metrics を適用できない」。必須
    # テーブル欠落としてファイル経路と同コードへ統一する
    # 計上強化方向の変更であり、緩和ではない)。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        drop_h_pair(base)
        font = TTFont(base, lazy=True, recalcBBoxes=False)
        direct_th070('直接TTFont h対両方なし + Payload metrics'
                     ' -> TH070', font,
                     payload=mp.Payload(metrics={1: (1600, 100)}))

    # --- stub 単体: 両方なし・正常形・残FAIL保持 ---
    stub_th070('stub h対両方なし -> TH070',
               StubFont(['g0'], {}))
    # v対だけ両方あっても h対の欠落は TH070。
    stub_th070('stub h対両方なし・v対両方あり -> TH070',
               StubFont(['g0', 'g1', 'g2'],
                        {'vhea': head_raw(2), 'vmtx': bytes(10)}))
    # h対両方あり・v対両方なしは正常 (垂直メトリクスなし)。
    font = StubFont(['g0', 'g1', 'g2'],
                    {'hhea': head_raw(2), 'hmtx': bytes(10)})
    check('stub h対両方あり・v対両方なし -> 不変',
          mp._repair_metrics_count(font) == 0)
    font = StubFont(['g0', 'g1', 'g2'],
                    {'hhea': head_raw(2), 'hmtx': bytes(10),
                     'vhea': head_raw(2), 'vmtx': bytes(10)})
    check('stub h/v両対あり -> 不変',
          mp._repair_metrics_count(font) == 0)
    # 両方ありで生バイト列が読めない形は宣言・長さを証明
    # できないため残FAIL (compiler63 の保持)。
    font = StubFont(['g0'], {})
    for tag in ('hhea', 'hmtx'):
        dict.__setitem__(font, tag, None)
        font.tables[tag] = None
    check('stub 両方あり・生バイト列なし -> 触れない (残FAIL)',
          mp._repair_metrics_count(font) == 0)

    # --- 正常入力は不変 (compiler62/64 も維持) ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build_base(base, v=True)
        align(base, out)
        f = TTFont(out, recalcBBoxes=False)
        check('正常 h/v両対あり -> 不変・読可',
              f['hhea'].numberOfHMetrics == 2
              and dict(f['hmtx'].metrics) == METRICS
              and f['vhea'].numberOfVMetrics == 1
              and set(f['vmtx'].metrics.values()) == {(1400, 0)})
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build_base(base)  # v対両方なしは正常
        align(base, out)
        f = TTFont(out, recalcBBoxes=False)
        check('正常 v対両方なし -> 不変・読可',
              'vhea' not in f and 'vmtx' not in f
              and dict(f['hmtx'].metrics) == METRICS)
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build_base(base, nhm=0)
        align(base, out)
        f = TTFont(out, recalcBBoxes=False)
        check('numberOfHMetrics=0 -> 修復維持 (compiler62)',
              f['hhea'].numberOfHMetrics == 2
              and dict(f['hmtx'].metrics) == METRICS)
    # 片方だけの対は compiler64 のまま TH070。
    def drop_vhea(path):
        f = TTFont(path, recalcBBoxes=False)
        del f['vhea']
        f.save(path)
    expect_th070('vmtxのみ -> TH070 維持 (compiler64)',
                 drop_vhea, align, v=True)

    # --- 実フォント: 修復0件・hhea/hmtx 未実体化のまま ---
    for label, path in (('DejaVuSans', DEJAVU),
                        ('DejaVuSansMono', DEJAVU_MONO),
                        ('NotoSans-BoldItalic', NOTO_BI),
                        ('Sazanami', str(SAZANAMI))):
        if not Path(path).is_file():
            check(f'{label} 修復0件 (ファイル無しのため対象外)', True)
            continue
        font = mp.open_input(path)
        check(f'{label} 修復0件・hhea/hmtx未実体化',
              font.tables.get('hhea') is None
              and font.tables.get('hmtx') is None)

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
