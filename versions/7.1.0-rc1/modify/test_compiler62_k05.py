#!/usr/bin/env python3
"""compiler62: K05 残FAIL縮小 (系統A)。

hhea.numberOfHMetrics / vhea.numberOfVMetrics の構造不正修復。
compiler57 は hhea 4欄を実態へ広げたが、numberOfHMetrics 自体が
0・グリフ数超過・hmtx 生長不足の形は「証明できない hmtx」と
して数えず残FAILとしていた。実測 (是正前): 整列のみでは
metrics の読めない出力がそのまま受理・生成され (出力 hmtx を
fontTools で読むと IndexError / TTLibError)、metrics 明示時は
未捕捉の IndexError / TTLibError で落ちていた。vhea/vmtx も
同形である。安全側でない既存受理 (黙って壊れた出力) である。

是正は、メトリクステーブルの生長がちょうど
4*cand + 2*(numGlyphs-cand) (1<=cand<=numGlyphs) の形では
生長と整合する宣言が cand のみで一意に定まるため宣言を cand
へ修復し (システムフォント1,845件で生長=厳密長が全件)、
宣言が不正で生長から一意に定まらない形 (切断・奇数長・過長)
は構造として読めない入力として TH070 で止めることである
(仕様5.7.1節の loca 切断・glyf 切断と同扱い)。宣言が構造的
に有効な形 (末尾余分バイト含む) は不変で hhea/hmtx を実体化
しない。修復は open_input (ソース metrics 読取り・Payload
metrics 実体化より前) と apply_modify 冒頭 (直接 TTFont) の
両方で行う (冪等)。

残FAIL: 片方だけのテーブル (vhea のみ等)、宣言欄自体が読め
ない切断 hhea/vhea、実体化済み metrics 辞書の欠落、bbox 属性
の無い展開済みグリフ、後方ジャンプ越し保持状態、上界証明
不能な動的添字/点番号、ROUND/NROUND 自体由来、非単点
FDEF ID、警告付き保持ピーク、CVT 規範の本文明記、注釈なし
素通り (意図的維持)、UNINTEGRATED 3件。失敗は FAIL 明示・
非0終了。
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
# .notdef advance1024 lsb100、H/A advance1000 lsb100、
# bbox (100,0,900,1400) のため numberOfHMetrics 実態は2
# (末尾 A は advance 共有)、hmtx 生長10B、hhea 実態は下記。
METRICS = {'.notdef': (1024, 100), 'H': (1000, 100),
           'A': (1000, 100)}
HHEA_ACTUAL = (1024, 100, 100, 924)


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def build_base(path, nhm=None, vnhm=None, broken_hhea=False):
    rect = [[(100, 0), (100, 1400), (900, 1400), (900, 0)]]
    fullfont.make(path, [('H', 0x48, rect), ('A', 0x41, rect)],
                  [1000, 1000], lsbs=[100, 100])
    if vnhm is not None:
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
        # vmtx は再コンパイルで numberOfVMetrics=1・生長8B になる。
        # vhea だけ実体化して宣言を壊すと vmtx 生バイトは保持される。
        f = TTFont(path, recalcBBoxes=False)
        f['vhea'].numberOfVMetrics = vnhm
        f.save(path)
    if nhm is not None or broken_hhea:
        f = TTFont(path, recalcBBoxes=False)
        if nhm is not None:
            f['hhea'].numberOfHMetrics = nhm
        if broken_hhea:
            h = f['hhea']
            (h.advanceWidthMax, h.minLeftSideBearing,
             h.minRightSideBearing, h.xMaxExtent) = (1, 500, 500, 1)
        f.save(path)


def run_modify(fn, **kw):
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build_base(base, **kw)
        fn(base, out)
        f = TTFont(out, recalcBBoxes=False)
        h = f['hhea']
        result = {
            'nhm': h.numberOfHMetrics,
            'hhea': (h.advanceWidthMax, h.minLeftSideBearing,
                     h.minRightSideBearing, h.xMaxExtent),
            'metrics': dict(f['hmtx'].metrics),
        }
        if 'vhea' in f:
            result['nvm'] = f['vhea'].numberOfVMetrics
            result['vmetrics'] = dict(f['vmtx'].metrics)
        return result


def align(base, out):
    srcmod.modify_source(base, out, mp.ModifyConfig(), GLYPH_SRC)


class StubFont(dict):
    """生テーブルだけを持つ font の stub (宣言修復の単体検査用)。"""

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
        self.holders = {}
        for tag, table in (materialized or {}).items():
            dict.__setitem__(self, tag, table)

    def __getitem__(self, tag):
        # 生テーブルの実体化 (font[tag]) は宣言保持オブジェクトで代用。
        value = dict.__getitem__(self, tag)
        if value is None and tag in ('hhea', 'vhea'):
            return self.holders.setdefault(tag, SimpleNamespace())
        return value

    def getGlyphOrder(self):
        return self._order


def head_raw(declared):
    raw = bytearray(36)
    struct.pack_into('>H', raw, 34, declared)
    return bytes(raw)


def stub_case(declared, metrics_len, ng=3, head_tag='hhea',
              metrics_tag='hmtx'):
    font = StubFont(['g%d' % i for i in range(ng)],
                    {head_tag: head_raw(declared),
                     metrics_tag: bytes(metrics_len)})
    return font, font.holders.setdefault(head_tag, SimpleNamespace())


def main() -> int:
    # --- 構造不正宣言の修復 (是正前の安全側でない既存受理) ---
    for nhm in (0, 99, 3):
        r = run_modify(align, nhm=nhm)
        check(f'numberOfHMetrics={nhm} -> 生長から2へ修復・metrics読可',
              r['nhm'] == 2 and r['metrics'] == METRICS
              and r['hhea'] == HHEA_ACTUAL, f"({r})")
    r = run_modify(align, nhm=0, broken_hhea=True)
    check('numberOfHMetrics=0+破損hhea4欄 -> 両方実態へ修復',
          r['nhm'] == 2 and r['hhea'] == HHEA_ACTUAL, f"({r})")
    r = run_modify(
        lambda b, o: srcmod.modify_source(
            b, o, mp.ModifyConfig(components={
                c: 'replace' for c in
                ('fpgm', 'prep', 'cvt', 'glyph_instr')}),
            GLYPH_SRC),
        nhm=0)
    check('replace系 numberOfHMetrics=0 -> 修復',
          r['nhm'] == 2 and r['metrics'] == METRICS, f"({r})")

    # metrics 明示時は是正前は未捕捉例外で落ちていた。
    r = run_modify(
        lambda b, o: mp.modify_file(
            b, o, mp.ModifyConfig(),
            mp.Payload(metrics={1: (1600, 100)})),
        nhm=0)
    check('直接Payload metrics+numberOfHMetrics=0 -> 適用・読可',
          r['metrics']['H'] == (1600, 100)
          and r['metrics']['A'] == (1000, 100), f"({r})")
    r = run_modify(
        lambda b, o: srcmod.modify_source(
            b, o, mp.ModifyConfig(),
            'metrics("H") { advance = 1600.funits; } ' + GLYPH_SRC),
        nhm=99)
    check('ソース metrics+numberOfHMetrics=99 -> 適用・読可',
          r['metrics']['H'] == (1600, 100)
          and r['metrics']['A'] == (1000, 100), f"({r})")

    # vhea/vmtx も同形に修復する。
    for vnhm in (0, 99):
        r = run_modify(align, vnhm=vnhm)
        check(f'numberOfVMetrics={vnhm} -> 生長から1へ修復・読可',
              r['nvm'] == 1
              and set(r['vmetrics'].values()) == {(1400, 0)}
              and r['nhm'] == 2, f"({r})")

    # --- 正常入力は不変 ---
    r = run_modify(align)
    check('正常宣言 -> 不変',
          r['nhm'] == 2 and r['metrics'] == METRICS
          and r['hhea'] == HHEA_ACTUAL, f"({r})")

    # 生長から一意に定まらない不正宣言は TH070 (黙って壊れた
    # 出力を出さない)。hmtx ディレクトリ長を6Bへ切り詰める。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build_base(base, nhm=0)
        data = bytearray(Path(base).read_bytes())
        num_tables = struct.unpack_from('>H', data, 4)[0]
        for i in range(num_tables):
            entry = 12 + 16 * i
            if data[entry:entry + 4] == b'hmtx':
                struct.pack_into('>I', data, entry + 12, 6)
        Path(base).write_bytes(bytes(data))
        try:
            srcmod.modify_source(
                base, out,
                mp.ModifyConfig(allow_checksum_mismatch=True),
                GLYPH_SRC)
            check('切断hmtx+numberOfHMetrics=0 -> TH070', False,
                  '(受理された)')
        except mp.ModifyError as e:
            check('切断hmtx+numberOfHMetrics=0 -> TH070',
                  e.code == mp.TH070, f"({e.code}: {e.message})")

    # --- stub 単体: 修復境界・有効宣言の保持・TH070 ---
    font, holder = stub_case(0, 8)          # cand=1 (下限)
    check('stub cand=1 -> 修復',
          mp._repair_metrics_count(font) == 1
          and holder.numberOfHMetrics == 1)
    font, holder = stub_case(99, 12)        # cand=numGlyphs (上限)
    check('stub cand=numGlyphs -> 修復',
          mp._repair_metrics_count(font) == 1
          and holder.numberOfHMetrics == 3)
    font, _holder = stub_case(2, 10)        # 有効・厳密長
    check('stub 有効宣言・厳密長 -> 不変',
          mp._repair_metrics_count(font) == 0)
    font, _holder = stub_case(2, 14)        # 有効・末尾余分
    check('stub 有効宣言・末尾余分バイト -> 不変',
          mp._repair_metrics_count(font) == 0)
    font, _holder = stub_case(1, 10)        # 有効 (生長は余る)
    check('stub 有効宣言1・生長10B -> 解釈は宣言どおり不変',
          mp._repair_metrics_count(font) == 0)
    for label, declared, length in (('奇数長', 0, 9),
                                    ('過長', 0, 16),
                                    ('切断', 0, 6),
                                    ('生長不足で候補なし', 3, 9)):
        font, _holder = stub_case(declared, length)
        try:
            mp._repair_metrics_count(font)
            check(f'stub 不正宣言・{label} -> TH070', False,
                  '(受理された)')
        except mp.ModifyError as e:
            check(f'stub 不正宣言・{label} -> TH070',
                  e.code == mp.TH070, f"({e.code})")
    # 実体化済み metrics は保存時再計算に委ねる。
    head = SimpleNamespace(numberOfHMetrics=0)
    metrics = SimpleNamespace(metrics={'g0': (1000, 0)})
    font = StubFont(['g0'], {}, materialized={'hhea': head,
                                              'hmtx': metrics})
    check('stub 実体化済みmetrics+宣言0 -> 触れない',
          mp._repair_metrics_count(font) == 0
          and head.numberOfHMetrics == 0)
    # compiler64 追随 (計上強化方向): 片方だけのテーブル対は
    # 「触れない」から TH070 へ変わった。vmtx のみは出力が
    # 読めず、vhea のみは宣言の指す vmtx が欠けたまま受理
    # されていた安全側でない既存受理の是正であり、緩和では
    # ない (詳細は test_compiler64_k05)。
    font = StubFont(['g0'], {'vhea': head_raw(0)})
    try:
        mp._repair_metrics_count(font)
        check('stub vheaのみ -> TH070 (compiler64)', False,
              '(受理された)')
    except mp.ModifyError as e:
        check('stub vheaのみ -> TH070 (compiler64)',
              e.code == mp.TH070, f"({e.code})")
    # compiler63 追随 (計上強化方向): 切断 hhea は「触れない」
    # から TH070 へ変わった。出力 hhea が読めないまま受理
    # されていた安全側でない既存受理の是正であり、緩和では
    # ない (詳細は test_compiler63_k05)。
    font = StubFont(['g0', 'g1', 'g2'],
                    {'hhea': bytes(20), 'hmtx': bytes(10)})
    try:
        mp._repair_metrics_count(font)
        check('stub 切断hhea -> TH070 (compiler63)', False,
              '(受理された)')
    except mp.ModifyError as e:
        check('stub 切断hhea -> TH070 (compiler63)',
              e.code == mp.TH070, f"({e.code})")
    # h/v 両方不正なら両方修復する。
    font = StubFont(['g0', 'g1', 'g2'],
                    {'hhea': head_raw(0), 'hmtx': bytes(10),
                     'vhea': head_raw(99), 'vmtx': bytes(8)})
    check('stub h/v両方不正 -> 2件修復',
          mp._repair_metrics_count(font) == 2
          and font.holders['hhea'].numberOfHMetrics == 2
          and font.holders['vhea'].numberOfVMetrics == 1)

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
