#!/usr/bin/env python3
"""compiler64: K05 残FAIL縮小 (系統A)。

片方だけのメトリクステーブル対 (hhea/hmtx・vhea/vmtx の
どちらか一方のみ) の是正。compiler62/63 は宣言の構造不正と
hhea/vhea 長不正を修復または TH070 としたが、片方だけの対は
残FAILとして触れていなかった。実測 (是正前): vmtx のみの
入力は整列のみで受理・生成され、出力 vmtx は fontTools で
読むと TTLibError (not enough 'vmtx' table data) となった
(numberOfVMetrics の宣言元 vhea が無いため解釈できない)。
vhea のみは垂直メトリクス欠落のまま受理され、宣言が指す
vmtx が出力に無かった。hhea/hmtx の片方欠落はファイル経路
では必須テーブル検査 (TH070) で止まっていたが、open_input を
経ない直接 TTFont では apply_modify を素通りしていた。
安全側でない既存受理である (実体化済み metrics 辞書の欠落は
直接 API で辞書を壊した場合の未捕捉 KeyError であり黙って
壊れた出力を出さないため、末尾余分バイトは解釈が宣言どおり
で実害がないため、本弾では片方だけの対を優先した)。

是正は、対の片方だけが存在する形を、欠けた側の内容
(宣言値・metrics) が残った側から一意に定まらず修復できない
ため、構造として読めない入力として TH070 で止めることである
(仕様5.7.1節の loca 切断・glyf 切断、compiler62/63 と
同扱い。新規診断コードなし)。対の有無は実体化・生バイト列の
可読性によらず証明できるため、実体化済み・生バイト列が
読めない形でも止める。正常入力 (システムフォント1,845件で
片方だけの対は0件。hhea/hmtx は全件両方あり、vhea/vmtx は
両方あり3件・両方なし1,842件) は不変で実体化もしない。
判定は open_input と apply_modify 冒頭の両方で行う
(_repair_metrics_count 内、冪等)。

残FAIL: 両方とも無い hhea/hmtx の直接 TTFont (必須テーブル
全般の直接 API 検証の問題。ファイル経路は TH070)、実体化済み
metrics 辞書の欠落、生バイト列が読めない形の宣言・長さ、
末尾余分バイト自体、後方ジャンプ越し保持状態、上界証明
不能な動的添字/点番号、非単点 FDEF ID、CVT 規範の本文
明記、注釈なし素通り (意図的維持)、UNINTEGRATED 3件。
失敗は FAIL 明示・非0終了。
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


def drop_table(path, tag):
    f = TTFont(path, recalcBBoxes=False)
    del f[tag]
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


def main() -> int:
    # --- 片方だけの対は TH070 (是正前の既存受理) ---
    expect_th070('vmtxのみ (vhea欠落) -> TH070',
                 lambda p: drop_table(p, 'vhea'), align, v=True)
    expect_th070('vheaのみ (vmtx欠落) -> TH070',
                 lambda p: drop_table(p, 'vmtx'), align, v=True)
    # hhea/hmtx 片方欠落はファイル経路では従来から必須
    # テーブル検査で TH070 (維持の確認)。
    expect_th070('hmtxのみ (hhea欠落) -> TH070',
                 lambda p: drop_table(p, 'hhea'), align, v=True)
    expect_th070('hheaのみ (hmtx欠落) -> TH070',
                 lambda p: drop_table(p, 'hmtx'), align, v=True)
    # チェックサム不一致の明示許可でも構造破損は継続しない。
    expect_th070(
        'vmtxのみ + allow_checksum_mismatch -> TH070',
        lambda p: drop_table(p, 'vhea'),
        lambda b, o: align(b, o, allow_checksum_mismatch=True),
        v=True)
    # metrics 明示経路でも未捕捉例外でなく TH070。
    expect_th070(
        'vheaのみ + ソース metrics -> TH070',
        lambda p: drop_table(p, 'vmtx'),
        lambda b, o: srcmod.modify_source(
            b, o, mp.ModifyConfig(),
            'metrics("H") { advance = 1600.funits; } '
            + GLYPH_SRC),
        v=True)
    expect_th070(
        'vmtxのみ + 直接Payload metrics -> TH070',
        lambda p: drop_table(p, 'vhea'),
        lambda b, o: mp.modify_file(
            b, o, mp.ModifyConfig(),
            mp.Payload(metrics={1: (1600, 100)})),
        v=True)

    # open_input を経ない直接 TTFont (lazy) でも apply_modify
    # 冒頭で止まる (hhea/hmtx 片方欠落は是正前ここを素通り)。
    for tag in ('vhea', 'vmtx', 'hhea', 'hmtx'):
        with tempfile.TemporaryDirectory() as td:
            base = str(Path(td) / 'base.ttf')
            build_base(base, v=True)
            drop_table(base, tag)
            font = TTFont(base, lazy=True, recalcBBoxes=False)
            cfg = mp.ModifyConfig()
            payload = mp.Payload()
            try:
                # compiler66 追随 (計上強化方向): hhea/hmtx
                # 片方欠落は必須テーブル検査で make_plan 冒頭に
                # TH070 となる (vhea/vmtx 片方欠落は従来どおり
                # apply 冒頭。詳細は test_compiler66_k05)。
                plan = mp.make_plan(font, cfg, payload)
                mp.apply_modify(font, cfg, payload, plan)
                check(f'直接TTFont {tag}欠落 -> TH070', False,
                      '(受理された)')
            except mp.ModifyError as e:
                check(f'直接TTFont {tag}欠落 -> TH070',
                      e.code == mp.TH070, f"({e.code})")

    # --- stub 単体: 片方だけ・実体化済み・生バイト列なし ---
    for label, tables in (
            ('vheaのみ', {'vhea': head_raw(2)}),
            ('vmtxのみ', {'vmtx': bytes(10)}),
            ('hheaのみ', {'hhea': head_raw(2)}),
            ('hmtxのみ', {'hmtx': bytes(10)})):
        stub_th070(f'stub {label} -> TH070',
                   StubFont(['g0', 'g1', 'g2'], tables))
    # 実体化済みでも対の有無は証明できるため止める。
    head = SimpleNamespace(numberOfHMetrics=2)
    stub_th070('stub 実体化済みhheaのみ -> TH070',
               StubFont(['g0'], {}, materialized={'hhea': head}))
    # 生バイト列が読めなくても対の有無は証明できるため止める。
    font = StubFont(['g0'], {})
    dict.__setitem__(font, 'vmtx', None)
    font.tables['vmtx'] = None
    stub_th070('stub 生バイト列なしvmtxのみ -> TH070', font)
    # 両方あり・両方なしは不変 (v対の両方なしは正常)。
    font = StubFont(['g0', 'g1', 'g2'],
                    {'hhea': head_raw(2), 'hmtx': bytes(10)})
    check('stub h対両方あり・v対両方なし -> 不変',
          mp._repair_metrics_count(font) == 0)
    font = StubFont(['g0', 'g1', 'g2'],
                    {'hhea': head_raw(2), 'hmtx': bytes(10),
                     'vhea': head_raw(2), 'vmtx': bytes(10)})
    check('stub h/v両対あり -> 不変',
          mp._repair_metrics_count(font) == 0)
    # compiler65 追随 (計上強化方向): 両方とも無い hhea/hmtx は
    # 「触れない (残FAIL)」から TH070 へ変わった。直接 TTFont
    # では必須テーブルを欠いた出力が黙って生成されていた
    # 安全側でない既存受理の是正であり、緩和ではない
    # (詳細は test_compiler65_k05)。
    font = StubFont(['g0'], {})
    try:
        mp._repair_metrics_count(font)
        check('stub h対両方なし -> TH070 (compiler65)', False,
              '(受理された)')
    except mp.ModifyError as e:
        check('stub h対両方なし -> TH070 (compiler65)',
              e.code == mp.TH070, f"({e.code})")
    # 両方ありで生バイト列が読めない形は宣言・長さを証明
    # できないため残FAIL (compiler63 の保持)。
    font = StubFont(['g0'], {})
    for tag in ('hhea', 'hmtx'):
        dict.__setitem__(font, tag, None)
        font.tables[tag] = None
    check('stub 両方あり・生バイト列なし -> 触れない (残FAIL)',
          mp._repair_metrics_count(font) == 0)

    # --- 正常入力は不変 (compiler62 修復も維持) ---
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
