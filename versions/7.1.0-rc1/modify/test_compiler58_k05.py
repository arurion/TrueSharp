#!/usr/bin/env python3
"""compiler58: K05 残FAIL縮小 (系統A)。

グリフヘッダ bbox 自体が座標実態より小さい破損入力の修復。
compiler57 は head/hhea 宣言をグリフヘッダ bbox 基準で広げたが、
ヘッダ自体が小さい形は残っていた。実測 (是正前): 座標
(100,0,900,1400) にヘッダ (400,400,600,1000) の単純・複合
グリフが整列のみ足すと受理・生成され、出力ヘッダも破損した
ままだった。ヘッダを信じてクリップ・確保する消費者では
輪郭が欠け得る安全側でない既存受理である。

是正は、曲線タイト bbox (オンカーブ点・暗黙中点・2次ベジェ
極値。オフカーブ制御点そのものは含めない) を実態とし、
タイト実態がヘッダを1以上超える辺だけ floor/ceil まで
広げることである。タイト bbox の整数丸め (内向き丸めを
含む) では差は1未満に収まるため (実測 Sazanami Gothic
最大0.843)、丸め範囲の正常書体はバイト不変である。複合は
オフセット・軸平行スケール変換で合成し、アンカー点指定・
2x2 変換・循環・欠落・var 複合・切断形は証明できないため
数えず残FAILとする。診断追加は無い。

残FAIL: アンカー・2x2・循環・欠落・var 複合・切断ヘッダの
実態、タイト実態の int16 超過分、差1未満の内向き丸め
(正常範囲として維持)、source metrics の rsb 幅計算が
修復前ヘッダを使う点、後方ジャンプ越し保持状態、非単点
FDEF ID、警告付き保持ピーク、CVT 規範の本文明記、
注釈なし素通り (意図的維持)、UNINTEGRATED 3件。
失敗は FAIL 明示・非0終了。
"""
from __future__ import annotations

import hashlib
import struct
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import fullfont  # noqa: E402
import fullpath  # noqa: E402
import modify_proto as mp  # noqa: E402
import source as srcmod  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphComponent  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
ALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid();')
MALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
          'Baseline.AlignToGrid();')
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
DEJAVU_MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
SAZANAMI = (Path(__file__).resolve().parents[4]
            / 'projects/github-review/OpenSyobonAction'
            / 'res/sazanami-gothic.ttf')
SHP1 = ('unsafe(AllowStackGlitch) { asm { PUSHB[0] 0; '
        'SHP[1]; } }')
GLYPH_SRC = f'glyph("A") {{ {MALIGN} }}'
# .notdef bbox (100,0,924,1400) advance 1024 lsb 100、
# H/A/B/C/D bbox (100,0,900,1400) advance 1000 lsb 100、
# E ヘッダ (63,0,900,1400) のため head xMin は63、
# minRightSideBearing は E の63、xMaxExtent は E の937。
HEAD_ACTUAL = (63, 0, 924, 1400)
HHEA_ACTUAL = (1024, 100, 63, 937)
SHRUNK = (400, 400, 600, 1000)
ACTUAL = (100, 0, 900, 1400)
# E: on(100,0) off(30,700) on(90,1400) on(900,1400) on(900,0)。
# x 極値は 8100/130 = 62.307… でタイト xMin はその値。
CURVE = [[(100, 0), (30, 700, 0), (90, 1400), (900, 1400), (900, 0)]]


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def component(name, x=0, y=0, flags=0x0002, transform=None,
              anchor=False):
    c = GlyphComponent()
    c.glyphName = name
    c.x = x
    c.y = y
    c.flags = flags
    if transform is not None:
        c.transform = transform
    if anchor:
        c.firstPt = 0
        c.secondPt = 0
    return c


def composite(*comps):
    g = Glyph()
    g.numberOfContours = -1
    g.xMin, g.yMin, g.xMax, g.yMax = ACTUAL
    g.components = list(comps)
    return g


def build_base(path, shrink=None, head_decl=HEAD_ACTUAL,
               hhea_decl=HHEA_ACTUAL, comp_mode='normal'):
    rect = [[(100, 0), (100, 1400), (900, 1400), (900, 0)]]
    tri = [[(100, 0), (500, 1400), (900, 0)]]
    fullfont.make(
        path,
        [('H', 0x48, rect), ('A', 0x41, rect), ('B', 0x42, tri),
         ('C', 0x43, tri), ('D', 0x44, tri), ('E', 0x45, CURVE),
         ('space', 0x20, [[]])],
        [1000] * 6 + [500],
        lsbs=[100] * 6 + [0])
    # recalcBBoxes=False で保存しないと fontTools がヘッダ・
    # head/hhea を実態へ再計算してしまい破損入力を作れない。
    f = TTFont(path, recalcBBoxes=False)
    if comp_mode == 'normal':
        f['glyf']['C'] = composite(component('H'), component('B'))
        f['glyf']['D'] = composite(
            component('C'), component('C'), component('A'))
    elif comp_mode == 'scale_unscaled':
        f['glyf']['C'] = composite(component(
            'H', 10, 20, 0x0002 | 0x1000, ((0.5, 0), (0, 0.5))))
    elif comp_mode == 'scale_scaled':
        f['glyf']['C'] = composite(component(
            'H', 10, 20, 0x0002 | 0x0800, ((0.5, 0), (0, 0.5))))
    elif comp_mode == 'negative':
        f['glyf']['C'] = composite(component(
            'H', 1000, 0, 0x0002 | 0x1000, ((-0.5, 0), (0, 1.0))))
    elif comp_mode == '2x2':
        f['glyf']['C'] = composite(component(
            'H', 0, 0, 0x0002, ((0, 0.5), (-0.5, 0))))
    elif comp_mode == 'anchor':
        f['glyf']['C'] = composite(component('H', 0, 0, 0, anchor=True))
    elif comp_mode == 'cycle':
        f['glyf']['C'] = composite(component('D'))
        f['glyf']['D'] = composite(component('C'))
    elif comp_mode == 'empty_comp':
        f['glyf']['C'] = composite(
            component('H'), component('space', 500, 500))
    # E の既定ヘッダはタイト xMin 62.307… の内向き丸め 63。
    e = f['glyf']['E']
    e.xMin, e.yMin, e.xMax, e.yMax = 63, 0, 900, 1400
    for name, header in (shrink or {}).items():
        g = f['glyf'][name]
        g.xMin, g.yMin, g.xMax, g.yMax = header
    (f['head'].xMin, f['head'].yMin,
     f['head'].xMax, f['head'].yMax) = head_decl
    h = f['hhea']
    (h.advanceWidthMax, h.minLeftSideBearing,
     h.minRightSideBearing, h.xMaxExtent) = hhea_decl
    f.save(path)


def modify(shrink=None, direct=False, modes=None, payload=None, **kw):
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build_base(base, shrink=shrink, **kw)
        if direct:
            mp.modify_file(base, out, mp.ModifyConfig(),
                           payload or mp.Payload())
        else:
            srcmod.modify_source(
                base, out, mp.ModifyConfig(components=modes or {}),
                GLYPH_SRC)
        f = TTFont(out)
        headers = {
            n: (f['glyf'][n].xMin, f['glyf'][n].yMin,
                f['glyf'][n].xMax, f['glyf'][n].yMax)
            for n in f.getGlyphOrder()
            if getattr(f['glyf'][n], 'numberOfContours', 0) != 0}
        head = (f['head'].xMin, f['head'].yMin,
                f['head'].xMax, f['head'].yMax)
        h = f['hhea']
        hhea = (h.advanceWidthMax, h.minLeftSideBearing,
                h.minRightSideBearing, h.xMaxExtent)
        return headers, head, hhea


class StubGlyph:
    pass


class StubGlyf:
    def __init__(self, glyphs):
        self.glyphs = glyphs


class StubFont(dict):
    def __init__(self, order, glyphs):
        super().__init__(glyf=StubGlyf(glyphs))
        self._order = order

    def getGlyphOrder(self):
        return self._order


def stub_simple(coords, flags, header):
    g = StubGlyph()
    g.numberOfContours = 1
    g.coordinates = coords
    g.flags = flags
    g.endPtsOfContours = [len(coords) - 1]
    g.xMin, g.yMin, g.xMax, g.yMax = header
    return g


def main() -> int:
    # --- 是正前の安全側でない既存受理の是正 ---
    headers, head, hhea = modify({'H': SHRUNK})
    check('破損ヘッダ 単純H -> 座標実態へ修復',
          headers['H'] == ACTUAL and headers['C'] == ACTUAL
          and head == HEAD_ACTUAL and hhea == HHEA_ACTUAL,
          f"(H={headers['H']}, head={head}, hhea={hhea})")
    headers, _head, _hhea = modify({'C': SHRUNK})
    check('破損ヘッダ 複合C -> 合成実態へ修復',
          headers['C'] == ACTUAL and headers['D'] == ACTUAL,
          f"(C={headers['C']}, D={headers['D']})")
    headers, _head, _hhea = modify({'D': SHRUNK})
    check('破損ヘッダ 入れ子複合D -> 合成実態へ修復',
          headers['D'] == ACTUAL, f"(D={headers['D']})")
    headers, head, hhea = modify(
        {'H': SHRUNK, 'A': SHRUNK, 'B': SHRUNK, 'C': SHRUNK,
         'D': SHRUNK},
        head_decl=(0, 0, 0, 0), hhea_decl=(1, 500, 500, 1))
    check('破損ヘッダ全件+head/hhea破損 -> 全て実態へ修復',
          all(headers[n] == ACTUAL for n in 'HABCD')
          and head == (0, 0, 924, 1400) and hhea == HHEA_ACTUAL,
          f"(headers={headers}, head={head}, hhea={hhea})")
    headers, _head, _hhea = modify({'H': SHRUNK, 'C': SHRUNK})
    check('破損ヘッダ コンポーネントと親の両方 -> 両方修復',
          headers['H'] == ACTUAL and headers['C'] == ACTUAL,
          f"(H={headers['H']}, C={headers['C']})")
    headers, _head, _hhea = modify({'H': SHRUNK}, direct=True)
    check('直接Payload 破損ヘッダ -> 修復',
          headers['H'] == ACTUAL, f"(H={headers['H']})")
    headers, _head, _hhea = modify(
        {'H': SHRUNK},
        modes={c: 'replace' for c in
               ('fpgm', 'prep', 'cvt', 'glyph_instr')})
    check('replace系 破損ヘッダ -> 修復',
          headers['H'] == ACTUAL, f"(H={headers['H']})")
    # 辺ごとに差1ちょうどでも修復する (整数丸めでは説明できない)。
    for i, header in enumerate([(101, 0, 900, 1400),
                                (100, 1, 900, 1400),
                                (100, 0, 899, 1400),
                                (100, 0, 900, 1399)]):
        headers, _head, _hhea = modify({'H': header})
        check(f'破損ヘッダ 辺{i}差1 -> 実態へ修復',
              headers['H'] == ACTUAL, f"(H={headers['H']})")

    # --- 正常範囲は不変 ---
    headers, head, hhea = modify()
    check('正常ヘッダ -> 不変',
          headers['H'] == ACTUAL and headers['C'] == ACTUAL
          and headers['E'] == (63, 0, 900, 1400)
          and head == HEAD_ACTUAL and hhea == HHEA_ACTUAL,
          f"(headers={headers}, head={head}, hhea={hhea})")
    headers, _head, _hhea = modify({'H': (-100, -100, 2000, 2000)})
    check('ヘッダが実態より広い -> 不変 (縮めない)',
          headers['H'] == (-100, -100, 2000, 2000),
          f"(H={headers['H']})")
    # タイト xMin 62.307… に対しヘッダ63は差0.692 (内向き丸め)
    # で不変、64は差1.692で floor 62 へ修復。制御点 x=30 まで
    # は広げない。
    headers, _head, _hhea = modify({'E': (63, 0, 900, 1400)})
    check('曲線タイト 内向き丸め差1未満 -> 不変',
          headers['E'] == (63, 0, 900, 1400), f"(E={headers['E']})")
    headers, _head, _hhea = modify({'E': (64, 0, 900, 1400)})
    check('曲線タイト 差1以上 -> floorへ修復 (制御点までは広げない)',
          headers['E'] == (62, 0, 900, 1400), f"(E={headers['E']})")

    # --- 複合変換 ---
    headers, _head, _hhea = modify(
        {'C': (200, 200, 300, 400)}, comp_mode='scale_unscaled')
    check('複合スケール UNSCALED offset -> (60,20,460,720)',
          headers['C'] == (60, 20, 460, 720), f"(C={headers['C']})")
    headers, _head, _hhea = modify(
        {'C': (200, 200, 300, 400)}, comp_mode='scale_scaled')
    check('複合スケール SCALED offset -> (55,10,455,710)',
          headers['C'] == (55, 10, 455, 710), f"(C={headers['C']})")
    headers, _head, _hhea = modify(
        {'C': (200, 200, 300, 400)}, comp_mode='negative')
    check('複合負スケール -> 超えた辺だけ修復',
          headers['C'] == (200, 0, 950, 1400), f"(C={headers['C']})")
    headers, _head, _hhea = modify(
        {'C': SHRUNK}, comp_mode='empty_comp')
    check('複合 空コンポーネント混在 -> 空を無視して修復',
          headers['C'] == ACTUAL, f"(C={headers['C']})")

    # --- 証明できない形は数えない (残FAIL) ---
    # compiler59 で 2x2 は平坦化して修復するようになった
    # (計上強化方向の旧期待追随)。anchor は先行点の無い形
    # のため compiler88 で TH070 として止める。
    headers, _head, _hhea = modify({'C': SHRUNK}, comp_mode='2x2')
    check('2x2 (compiler59で修復) -> 超えた辺だけ修復',
          headers['C'] == (-700, 50, 600, 1000),
          f"(C={headers['C']})")
    try:
        modify({'C': SHRUNK}, comp_mode='anchor')
        code = None
    except Exception as e:  # noqa: BLE001
        code = getattr(e, 'code', type(e).__name__)
    check('先行点の無い anchor は TH070 (compiler88)',
          code == 'TH070', f"({code})")
    # 循環複合は compiler87 で TH070 として止める。
    try:
        modify({'C': SHRUNK}, comp_mode='cycle')
        code = None
    except Exception as e:  # noqa: BLE001
        code = getattr(e, 'code', type(e).__name__)
    check('循環複合は TH070 (compiler87)', code == 'TH070',
          f"({code})")
    # stub: 欠落コンポーネント・var複合・切断・非整数座標・
    # int16頭打ち・暗黙中点・連続オフカーブ。
    missing = StubGlyph()
    missing.numberOfContours = -1
    missing.xMin, missing.yMin, missing.xMax, missing.yMax = SHRUNK
    missing.components = [component('ZZZ')]
    font = StubFont(['C'], {'C': missing})
    check('証明不能 stub 欠落コンポーネント -> 保持',
          mp._repair_glyph_header_bboxes(font) == 0
          and (missing.xMin, missing.yMin,
               missing.xMax, missing.yMax) == SHRUNK)
    var = StubGlyph()
    var.numberOfContours = -2
    var.xMin, var.yMin, var.xMax, var.yMax = SHRUNK
    font = StubFont(['V'], {'V': var})
    check('証明不能 stub var複合 -> 保持',
          mp._repair_glyph_header_bboxes(font) == 0
          and (var.xMin, var.yMin, var.xMax, var.yMax) == SHRUNK)
    truncated = StubGlyph()
    truncated.data = b'\x00\x01\x00'
    font = StubFont(['T'], {'T': truncated})
    check('証明不能 stub 切断ヘッダ -> 保持・落ちない',
          mp._repair_glyph_header_bboxes(font) == 0)
    zero = StubGlyph()
    zero.data = struct.pack('>hhhhh', 0, *SHRUNK) + b'\x00\x00'
    font = StubFont(['Z'], {'Z': zero})
    check('対象外 stub 輪郭数0 -> 展開せず保持',
          mp._repair_glyph_header_bboxes(font) == 0
          and zero.data == struct.pack('>hhhhh', 0, *SHRUNK)
          + b'\x00\x00')
    nonint = stub_simple([(100.5, 0), (900, 1400)], [1, 1], SHRUNK)
    font = StubFont(['N'], {'N': nonint})
    check('証明不能 stub 非整数座標 -> 保持',
          mp._repair_glyph_header_bboxes(font) == 0
          and (nonint.xMin, nonint.yMin,
               nonint.xMax, nonint.yMax) == SHRUNK)
    wide = stub_simple(
        [(-40000, 0), (40000, 0), (40000, 1400)], [1, 1, 1], SHRUNK)
    font = StubFont(['W'], {'W': wide})
    check('頭打ち stub int16超過実態 -> ±32768/32767',
          mp._repair_glyph_header_bboxes(font) == 1
          and (wide.xMin, wide.yMin, wide.xMax, wide.yMax)
          == (-32768, 0, 32767, 1400),
          f"({wide.xMin}, {wide.yMin}, {wide.xMax}, {wide.yMax})")
    diamond = stub_simple(
        [(0, 0), (200, 0), (200, 200), (0, 200)], [0, 0, 0, 0],
        (50, 50, 150, 150))
    font = StubFont(['D'], {'D': diamond})
    check('曲線タイト stub 全オフカーブ暗黙中点 -> (0,0,200,200)',
          mp._repair_glyph_header_bboxes(font) == 1
          and (diamond.xMin, diamond.yMin,
               diamond.xMax, diamond.yMax) == (0, 0, 200, 200),
          f"({diamond.xMin}, {diamond.yMin}, "
          f"{diamond.xMax}, {diamond.yMax})")
    consec = stub_simple(
        [(100, 0), (0, 100), (0, 300), (100, 400), (900, 400),
         (900, 0)],
        [1, 0, 0, 1, 1, 1], SHRUNK)
    font = StubFont(['K'], {'K': consec})
    check('曲線タイト stub 連続オフカーブ -> xMin0へ修復',
          mp._repair_glyph_header_bboxes(font) == 1
          and (consec.xMin, consec.yMin,
               consec.xMax, consec.yMax) == (0, 0, 900, 1000),  # yMax は広いヘッダを縮めない
          f"({consec.xMin}, {consec.yMin}, "
          f"{consec.xMax}, {consec.yMax})")

    # --- metrics 明示と競合しない ---
    headers, _head, hhea = modify(
        {'H': SHRUNK}, direct=True,
        payload=mp.Payload(metrics={1: (2000, 50)}))
    check('metrics明示+破損ヘッダ -> ヘッダ修復・hhea包含',
          headers['H'] == ACTUAL and hhea == (2000, 0, 63, 937),
          f"(H={headers['H']}, hhea={hhea})")

    # --- 実フォント: 修復0件 (正常書体を広げない) ---
    for label, path in (('DejaVuSans', DEJAVU),
                        ('DejaVuSansMono', DEJAVU_MONO),
                        ('Sazanami', str(SAZANAMI))):
        if not Path(path).is_file():
            check(f'{label} 修復0件 (ファイル無しのため対象外)', True)
            continue
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        for name in font.getGlyphOrder():
            _ = font['glyf'][name]
        repaired = mp._repair_glyph_header_bboxes(font)
        check(f'{label} 修復0件', repaired == 0,
              f"(repaired={repaired})")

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
