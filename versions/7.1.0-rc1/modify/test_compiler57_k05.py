#!/usr/bin/env python3
"""compiler57: K05 残FAIL縮小 (系統A)。

head バウンディングボックスと hhea 4欄 (advanceWidthMax /
minLeftSideBearing / minRightSideBearing / xMaxExtent) の宣言修復。
仕様5.7.8節は「head のバウンディングボックス、hhea、OS/2 の
メトリクス系フィールド: 輪郭・メトリクス不変のため保持する」と
定めるが、宣言が実態を包含しない破損入力でも保持されていた。
実測 (是正前): head 全0・advanceWidthMax=1・
minLeftSideBearing=minRightSideBearing=500・xMaxExtent=1 の入力
(実態 head (100,0,924,1400)、advanceWidthMax=1024、
minLeftSideBearing=minRightSideBearing=100、xMaxExtent=924) が
整列のみ足すと受理・生成され、出力も破損宣言のままだった。
compiler56 の輪郭・点数系 maxp 修復と同形の安全側でない既存
受理である (宣言を信じてクリップ・確保する消費者では輪郭が
欠け得る)。

是正は、グリフヘッダ bbox (出力でも recalcBBoxes=False で保持
される) と hmtx の advance/lsb から実態を数え (座標は展開
しない)、宣言を包含方向へだけ広げることである。宣言が実態を
包含する正常入力では何も変わらず、hhea/hmtx も実体化しない
(hmtx 実体化は再コンパイルでバイトが変わる書体がある)。
hhea.ascender/descender・OS/2 sTypo*/usWin* は設計上の行
メトリクスで bbox を包含しない書体が実在するため対象外。
診断追加は無い。

残FAIL: 切断グリフヘッダ・bbox 属性の無い展開済みグリフ・
証明できない hmtx (numberOfHMetrics が0/グリフ数超過等) の
実態、minRightSideBearing/xMaxExtent 実態の int16 超過分、
グリフヘッダ bbox 自体が座標より小さい形の座標実態、
ascender/descender・OS/2 メトリクス系、後方ジャンプ越し
保持状態、非単点 FDEF ID、警告付き保持ピーク、CVT 規範の
本文明記、注釈なし素通り (意図的維持)、UNINTEGRATED 3件。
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
SHP1 = ('unsafe(AllowStackGlitch) { asm { PUSHB[0] 0; '
        'SHP[1]; } }')
GLYPH_SRC = f'glyph("H") {{ {MALIGN} }}'
# .notdef bbox (100,0,924,1400) advance 1024 lsb 100、
# H/A/B/C/D bbox (100,0,900,1400) advance 1000 lsb 100。
HEAD_ACTUAL = (100, 0, 924, 1400)
HHEA_ACTUAL = (1024, 100, 100, 924)


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def composite(*names):
    g = Glyph()
    g.numberOfContours = -1
    g.xMin, g.yMin, g.xMax, g.yMax = 100, 0, 900, 1400
    g.components = []
    for name in names:
        c = GlyphComponent()
        c.glyphName = name
        c.x = 0
        c.y = 0
        c.flags = 0x0002  # ARGS_ARE_XY_VALUES
        g.components.append(c)
    return g


def build_base(path, head_decl, hhea_decl, nhm=None, wide_header=False):
    rect = [[(100, 0), (100, 1400), (900, 1400), (900, 0)]]
    tri = [[(100, 0), (500, 1400), (900, 0)]]
    fullfont.make(path, [('H', 0x48, rect), ('A', 0x41, rect),
                         ('B', 0x42, tri), ('C', 0x43, tri),
                         ('D', 0x44, tri)], [1000] * 5)
    # recalcBBoxes=False で保存しないと fontTools が head/hhea を
    # 実態へ再計算してしまい破損宣言の入力を作れない。
    f = TTFont(path, recalcBBoxes=False)
    f['glyf']['C'] = composite('H', 'B')
    f['glyf']['D'] = composite('C', 'C', 'A')
    if wide_header:
        # ヘッダ bbox だけ int16 全域へ広げる (座標は不変)。
        # rsb 実態 1000-100-65535=-64635、extent 実態 65635。
        g = f['glyf']['H']
        g.xMin, g.xMax = -32768, 32767
    (f['head'].xMin, f['head'].yMin,
     f['head'].xMax, f['head'].yMax) = head_decl
    h = f['hhea']
    (h.advanceWidthMax, h.minLeftSideBearing,
     h.minRightSideBearing, h.xMaxExtent) = hhea_decl
    if nhm is not None:
        h.numberOfHMetrics = nhm
    f.save(path)


def modify_decl(head_decl, hhea_decl, direct=False, modes=None,
                payload=None, **kw):
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build_base(base, head_decl, hhea_decl, **kw)
        if direct:
            mp.modify_file(base, out, mp.ModifyConfig(),
                           payload or mp.Payload())
        else:
            srcmod.modify_source(
                base, out, mp.ModifyConfig(components=modes or {}),
                GLYPH_SRC)
        f = TTFont(out)
        head = (f['head'].xMin, f['head'].yMin,
                f['head'].xMax, f['head'].yMax)
        h = f['hhea']
        hhea = (h.advanceWidthMax, h.minLeftSideBearing,
                h.minRightSideBearing, h.xMaxExtent)
        return head, hhea


class StubGlyph:
    pass


class StubGlyf:
    def __init__(self, glyphs):
        self.glyphs = glyphs


class StubHmtx:
    def __init__(self, metrics):
        self.metrics = metrics


class StubFont(dict):
    def __init__(self, order, glyphs, metrics=None):
        super().__init__(glyf=StubGlyf(glyphs))
        if metrics is not None:
            self['hmtx'] = StubHmtx(metrics)
        self.tables = dict(self)
        self.reader = None
        self._order = order

    def getGlyphOrder(self):
        return self._order


def raw_glyph(n_contours, bbox):
    return struct.pack('>hhhhh', n_contours, *bbox)


def main() -> int:
    # --- 是正前の安全側でない既存受理の是正 (宣言修復) ---
    head, hhea = modify_decl((0, 0, 0, 0), (1, 500, 500, 1))
    check('破損宣言 head全0/hhea破損 -> 包含へ修復',
          head == (0, 0, 924, 1400) and hhea == HHEA_ACTUAL,
          f"(head={head}, hhea={hhea})")
    head, hhea = modify_decl((500, 500, 600, 600), HHEA_ACTUAL)
    check('破損宣言 head内側box -> 実態 (100,0,924,1400)',
          head == HEAD_ACTUAL and hhea == HHEA_ACTUAL,
          f"(head={head}, hhea={hhea})")
    head, hhea = modify_decl((0, 0, 0, 0), (1, 500, 500, 1),
                             direct=True)
    check('直接Payload 破損宣言 -> 包含へ修復',
          head == (0, 0, 924, 1400) and hhea == HHEA_ACTUAL,
          f"(head={head}, hhea={hhea})")
    head, hhea = modify_decl(
        (0, 0, 0, 0), (1, 500, 500, 1),
        modes={c: 'replace' for c in
               ('fpgm', 'prep', 'cvt', 'glyph_instr')})
    check('replace系 破損宣言 -> 包含へ修復',
          head == (0, 0, 924, 1400) and hhea == HHEA_ACTUAL,
          f"(head={head}, hhea={hhea})")
    # hhea 欄ごとに単独破損でもその欄だけ実態へ広がる。
    broken = (1, 500, 500, 1)
    for i in range(4):
        decl = list(HHEA_ACTUAL)
        decl[i] = broken[i]
        _head, hhea = modify_decl(HEAD_ACTUAL, tuple(decl))
        check(f'破損宣言 hhea欄{i}のみ -> 実態へ修復',
              hhea == HHEA_ACTUAL, f"(hhea={hhea})")
    # head 辺ごとに単独破損でもその辺だけ実態へ広がる。
    for i, v in enumerate((500, 500, 600, 600)):
        decl = list(HEAD_ACTUAL)
        decl[i] = v
        head, _hhea = modify_decl(tuple(decl), HHEA_ACTUAL)
        check(f'破損宣言 head辺{i}のみ -> 実態へ修復',
              head == HEAD_ACTUAL, f"(head={head})")

    # --- 宣言が実態を包含するなら不変 ---
    head, hhea = modify_decl(HEAD_ACTUAL, HHEA_ACTUAL)
    check('宣言=実態 -> 不変',
          head == HEAD_ACTUAL and hhea == HHEA_ACTUAL,
          f"(head={head}, hhea={hhea})")
    head, hhea = modify_decl((-100, -200, 2000, 3000),
                             (5000, -500, -600, 4000))
    check('宣言が実態を包含 (過大) -> 不変',
          head == (-100, -200, 2000, 3000)
          and hhea == (5000, -500, -600, 4000),
          f"(head={head}, hhea={hhea})")
    # 包含する正常入力では hhea/hmtx を実体化しない
    # (実体化すると再コンパイルでバイトが変わる書体がある)。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base, HEAD_ACTUAL, HHEA_ACTUAL)
        font = mp.open_input(base)
        plan = mp.make_plan(font, mp.ModifyConfig(), mp.Payload())
        mp.apply_modify(font, mp.ModifyConfig(), mp.Payload(), plan)
        check('宣言=実態 -> hhea/hmtx 未実体化のまま',
              font.tables.get('hhea') is None
              and font.tables.get('hmtx') is None)
        build_base(base, (0, 0, 0, 0), (1, 500, 500, 1))
        font = mp.open_input(base)
        plan = mp.make_plan(font, mp.ModifyConfig(), mp.Payload())
        mp.apply_modify(font, mp.ModifyConfig(), mp.Payload(), plan)
        check('破損宣言 -> hheaのみ実体化・hmtx未実体化',
              font.tables.get('hhea') is not None
              and font.tables.get('hmtx') is None)

    # --- metrics 明示時は従来の実態書込みと競合しない ---
    # gid1=H の advance/lsb を変えると hhea は metrics 分岐が
    # 実態値を書き、包含修復でそれ以上広がらない。
    _head, hhea = modify_decl(
        HEAD_ACTUAL, (1, 500, 500, 1), direct=True,
        payload=mp.Payload(metrics={1: (2000, 50)}))
    check('metrics明示+破損宣言 -> metrics実態値',
          hhea == (2000, 50, 100, 924), f"(hhea={hhea})")

    # --- 証明できない形は数えない (残FAIL) ---
    for nhm in (0, 99):
        # compiler62 追随 (計上強化方向): numberOfHMetrics 不正は
        # hmtx 生長から一意に定まる宣言へ修復されるようになった
        # ため、hhea 4欄も実態へ修復される (旧期待は hhea 保持)。
        head, hhea = modify_decl((0, 0, 0, 0), (1, 500, 500, 1),
                                 nhm=nhm)
        check(f'numberOfHMetrics={nhm} -> 宣言修復・hhea/head修復',
              head == (0, 0, 924, 1400) and hhea == HHEA_ACTUAL,
              f"(head={head}, hhea={hhea})")
    # int16 超過実態は頭打ちで落ちない (超過分は残FAIL)。
    _head, hhea = modify_decl(HEAD_ACTUAL, HHEA_ACTUAL,
                              wide_header=True)
    check('頭打ち ヘッダ全域 -> minRSB=-32768・xMaxExtent=32767',
          hhea == (1024, 100, -32768, 32767), f"(hhea={hhea})")
    # stub: 輪郭数0・切断ヘッダ・空は数えず、展開済みは属性で数える。
    expanded = StubGlyph()
    expanded.numberOfContours = 1
    expanded.xMin, expanded.yMin = -50, -10
    expanded.xMax, expanded.yMax = 300, 700
    truncated = StubGlyph()
    truncated.data = b'\x00\x01\x00'
    zero = StubGlyph()
    zero.data = raw_glyph(0, (-999, -999, 999, 999))
    simple = StubGlyph()
    simple.data = raw_glyph(1, (100, 0, 900, 1400))
    font = StubFont(
        ['S', 'E', 'T', 'Z'],
        {'S': simple, 'E': expanded, 'T': truncated, 'Z': zero},
        metrics={'S': (1000, 100), 'E': (500, -50),
                 'T': (2000, 0), 'Z': (3000, 0)})
    got = mp._metrics_requirements(font)
    check('証明 stub 輪郭数0/切断除外・展開済み属性',
          got == ((-50, -10, 900, 1400), 3000, -50, 100, 900),
          f"(got={got})")
    # hmtx が証明できなければ head bbox だけ返す。
    font = StubFont(['S'], {'S': simple})
    got = mp._metrics_requirements(font)
    check('証明 stub hmtx無し -> headのみ',
          got == ((100, 0, 900, 1400), None, None, None, None),
          f"(got={got})")
    # 全て輪郭数0なら bbox/min系は None、advance 最大だけ数える。
    font = StubFont(['Z'], {'Z': zero}, metrics={'Z': (700, 0)})
    got = mp._metrics_requirements(font)
    check('証明 stub 全輪郭数0 -> bbox無し・advanceのみ',
          got == (None, 700, None, None, None), f"(got={got})")

    # --- 実フォント: 要求量が宣言と完全一致 (過大計上なし) ---
    font = TTFont(DEJAVU, lazy=True, recalcBBoxes=False)
    decl = ((font['head'].xMin, font['head'].yMin,
             font['head'].xMax, font['head'].yMax),
            font['hhea'].advanceWidthMax,
            font['hhea'].minLeftSideBearing,
            font['hhea'].minRightSideBearing,
            font['hhea'].xMaxExtent)
    got = mp._metrics_requirements(font)
    check('DejaVuSans 生glyf要求量=宣言', got == decl,
          f"(req={got}, decl={decl})")
    for name in font.getGlyphOrder():
        _ = font['glyf'][name]
    got = mp._metrics_requirements(font)
    check('DejaVuSans 展開済み要求量=宣言', got == decl,
          f"(req={got}, decl={decl})")
    # DejaVuSansMono はグリフヘッダ bbox が座標より1広いグリフが
    # あり、ヘッダ基準の実態が宣言を僅かに超える (安全側の
    # 過大修復)。Modify 出力ではその2欄だけ広がる。
    font = TTFont(DEJAVU_MONO, lazy=True, recalcBBoxes=False)
    got = mp._metrics_requirements(font)
    check('DejaVuSansMono ヘッダ基準要求量 (minRSB-238/xExtent1471)',
          got[3] == -238 and got[4] == 1471
          and font['hhea'].minRightSideBearing == -236
          and font['hhea'].xMaxExtent == 1470,
          f"(req={got})")
    with tempfile.TemporaryDirectory() as td:
        out = str(Path(td) / 'o.ttf')
        srcmod.modify_source(
            DEJAVU_MONO, out, mp.ModifyConfig(),
            f'glyph("H") {{ {SHP1} {MALIGN} }}')
        h = TTFont(out)['hhea']
        check('DejaVuSansMono Modify -> 2欄のみ安全側へ広がる',
              (h.minRightSideBearing, h.xMaxExtent) == (-238, 1471),
              f"({h.minRightSideBearing}, {h.xMaxExtent})")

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
