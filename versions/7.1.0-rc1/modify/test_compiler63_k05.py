#!/usr/bin/env python3
"""compiler63: K05 残FAIL縮小 (系統A)。

hhea/vhea の長さが固定長36Bでない形 (切断・過長) の是正。
compiler62 は numberOfHMetrics/numberOfVMetrics の構造不正を
修復または TH070 としたが、宣言欄自体が読めない切断
hhea/vhea は残FAILとして触れていなかった。実測 (是正前):
チェックサムまで整合させた hhea 20B/35B/0B・vhea 20B/0B と
挿入で作った hhea/vhea 40B はそのまま受理・生成され、出力の
当該テーブルは fontTools で読むと struct.error (unpack
requires a buffer of 36 bytes) となった。hhea は必須
テーブルであり、出力フォント全体が読めない安全側でない
既存受理である (片方だけの vhea/vmtx・実体化済み metrics
辞書の欠落・末尾余分バイトより実害が大きいため優先した)。

是正は、未実体化 hhea/vhea の生バイト長が36Bでなければ
構造として読めない入力として TH070 で止めることである
(欠けた欄や余分バイトの意味は生長から一意に定まらず修復
できない。仕様5.7.1節の loca 切断・glyf 切断、compiler62
の生長から定まらない宣言と同扱い。新規診断コードなし)。
実体化済み hhea/vhea は保存時に36Bへ再コンパイルされる
ため触れず、生バイト列が読めない形は証明できないため
残FAILとする。正常入力 (システムフォント1,845件で hhea
全件36B、vhea を持つ3件も全件36B) は不変で実体化もしない。
判定は open_input と apply_modify 冒頭の両方で行う
(_repair_metrics_count 内、冪等)。

残FAIL: 片方だけのテーブル (vhea のみ・vmtx のみ等)、
実体化済み metrics 辞書の欠落、生バイト列が読めない形、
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


def _entries(data):
    num_tables = struct.unpack_from('>H', data, 4)[0]
    out = []
    for i in range(num_tables):
        entry = 12 + 16 * i
        out.append((data[entry:entry + 4].decode('latin-1'), entry,
                    *struct.unpack_from('>III', data, entry + 4)))
    return out


def _fix_checksum(data, entry, offset, length):
    raw = bytes(data[offset:offset + length])
    raw += bytes((4 - len(raw) % 4) % 4)
    checksum = sum(struct.unpack(f'>{len(raw) // 4}I', raw)) \
        & 0xFFFFFFFF
    struct.pack_into('>I', data, entry + 4, checksum)


def truncate_table(path, tag, new_length):
    """ディレクトリ長を切り詰め、チェックサムも整合させる
    (allow_checksum_mismatch なしで受理されていた形)。"""
    data = bytearray(Path(path).read_bytes())
    for name, entry, _cs, offset, _length in _entries(data):
        if name == tag:
            struct.pack_into('>I', data, entry + 12, new_length)
            _fix_checksum(data, entry, offset, new_length)
    Path(path).write_bytes(bytes(data))


def extend_table(path, tag, extra=4):
    """テーブル末尾へゼロバイトを挿入し、後続オフセットと
    チェックサムを整合させる (過長形)。"""
    data = bytearray(Path(path).read_bytes())
    entries = _entries(data)
    _name, entry, _cs, offset, length = \
        next(e for e in entries if e[0] == tag)
    insert_at = offset + length
    data[insert_at:insert_at] = bytes(extra)
    for _n, e, _c, off, _l in entries:
        if off >= insert_at:
            struct.pack_into('>I', data, e + 8, off + extra)
    struct.pack_into('>I', data, entry + 12, length + extra)
    _fix_checksum(data, entry, offset, length + extra)
    Path(path).write_bytes(bytes(data))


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
    """生テーブルだけを持つ font の stub (長さ検査の単体用)。"""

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


def main() -> int:
    # --- 切断・過長 hhea/vhea は TH070 (是正前の既存受理) ---
    for length in (0, 10, 20, 35):
        expect_th070(
            f'hhea {length}B (チェックサム整合) -> TH070',
            lambda p, n=length: truncate_table(p, 'hhea', n),
            align)
    for length in (0, 20, 35):
        expect_th070(
            f'vhea {length}B (チェックサム整合) -> TH070',
            lambda p, n=length: truncate_table(p, 'vhea', n),
            align, v=True)
    expect_th070('hhea 40B (過長) -> TH070',
                 lambda p: extend_table(p, 'hhea'), align)
    expect_th070('vhea 40B (過長) -> TH070',
                 lambda p: extend_table(p, 'vhea'), align, v=True)
    # チェックサム不一致の明示許可でも構造破損は継続しない。
    expect_th070(
        'hhea 20B + allow_checksum_mismatch -> TH070',
        lambda p: truncate_table(p, 'hhea', 20),
        lambda b, o: align(b, o, allow_checksum_mismatch=True))
    # metrics 明示経路でも未捕捉例外でなく TH070。
    expect_th070(
        'hhea 20B + ソース metrics -> TH070',
        lambda p: truncate_table(p, 'hhea', 20),
        lambda b, o: srcmod.modify_source(
            b, o, mp.ModifyConfig(),
            'metrics("H") { advance = 1600.funits; } '
            + GLYPH_SRC))
    expect_th070(
        'hhea 20B + 直接Payload metrics -> TH070',
        lambda p: truncate_table(p, 'hhea', 20),
        lambda b, o: mp.modify_file(
            b, o, mp.ModifyConfig(),
            mp.Payload(metrics={1: (1600, 100)})))

    # open_input を経ない直接 TTFont (lazy) でも apply_modify
    # 冒頭で止まる。
    # compiler100 追随 (強化方向): 生 hhea 長不正は
    # make_plan でも TH070 へ変わった (全入口同一境界。
    # 詳細は test_compiler100_residual_a)。apply_modify
    # 単体の境界は正常形で作った plan で引き続き確認する。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        cfg = mp.ModifyConfig()
        payload = mp.Payload()
        normal = TTFont(base, lazy=True, recalcBBoxes=False)
        plan = mp.make_plan(normal, cfg, payload)
        truncate_table(base, 'hhea', 20)
        font = TTFont(base, lazy=True, recalcBBoxes=False)
        try:
            mp.make_plan(font, cfg, payload)
            check('直接TTFont 切断hhea make_plan -> TH070', False,
                  '(受理された)')
        except mp.ModifyError as e:
            check('直接TTFont 切断hhea make_plan -> TH070',
                  e.code == mp.TH070, f"({e.code})")
        try:
            mp.apply_modify(font, cfg, payload, plan)
            check('直接TTFont 切断hhea -> TH070', False,
                  '(受理された)')
        except mp.ModifyError as e:
            check('直接TTFont 切断hhea -> TH070',
                  e.code == mp.TH070, f"({e.code})")

    # --- stub 単体: 境界・実体化済み・読めない生バイト列 ---
    for label, tables in (
            ('hhea 35B', {'hhea': bytes(35), 'hmtx': bytes(10)}),
            ('hhea 37B', {'hhea': bytes(37), 'hmtx': bytes(10)}),
            ('vhea 20B (vmtx無し)', {'vhea': bytes(20)}),
            ('vhea 40B', {'vhea': bytes(40), 'vmtx': bytes(8)})):
        font = StubFont(['g0', 'g1', 'g2'], tables)
        try:
            mp._repair_metrics_count(font)
            check(f'stub {label} -> TH070', False, '(受理された)')
        except mp.ModifyError as e:
            check(f'stub {label} -> TH070', e.code == mp.TH070,
                  f"({e.code})")
    font = StubFont(['g0', 'g1', 'g2'],
                    {'hhea': head_raw(2), 'hmtx': bytes(10)})
    check('stub hhea 36B・有効宣言 -> 不変',
          mp._repair_metrics_count(font) == 0)
    # compiler64 追随 (計上強化方向): 実体化済み・生バイト列
    # なしでも、片方だけの対 (hhea のみ) は対の有無が証明
    # できるため TH070 へ変わった (詳細は
    # test_compiler64_k05)。対が両方ある実体化済み・生バイト
    # 列なし形は従来どおり触れない。
    head = SimpleNamespace(numberOfHMetrics=2)
    metrics = SimpleNamespace(metrics={'g0': (1000, 0)})
    font = StubFont(['g0'], {}, materialized={'hhea': head,
                                              'hmtx': metrics})
    check('stub 実体化済みhhea/hmtx -> 触れない',
          mp._repair_metrics_count(font) == 0
          and head.numberOfHMetrics == 2)
    # 生バイト列が読めない形は宣言・長さを証明できないため
    # 残FAIL (対は両方ある形)。
    font = StubFont(['g0'], {})
    for tag in ('hhea', 'hmtx'):
        dict.__setitem__(font, tag, None)
        font.tables[tag] = None
    check('stub 生バイト列なしhhea/hmtx -> 触れない (残FAIL)',
          mp._repair_metrics_count(font) == 0)

    # --- 正常入力は不変 (compiler62 修復も維持) ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build_base(base, v=True)
        align(base, out)
        f = TTFont(out, recalcBBoxes=False)
        check('正常 hhea/vhea 36B -> 不変・読可',
              f['hhea'].numberOfHMetrics == 2
              and dict(f['hmtx'].metrics) == METRICS
              and f['vhea'].numberOfVMetrics == 1
              and set(f['vmtx'].metrics.values()) == {(1400, 0)})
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
