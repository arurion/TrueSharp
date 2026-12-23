#!/usr/bin/env python3
"""compiler59: K05 残FAIL縮小 (系統A)。

アンカー点指定・2x2 変換 (回転・剪断) を含む複合グリフの
ヘッダ bbox 実態修復。compiler58 は単純・軸平行複合の曲線
タイト bbox まで修復したが、アンカー・2x2 複合は証明不能
として数えていなかった。実測 (是正前): 2x2 回転で実態
(-700,50,0,450) の複合も、アンカーで合成実態
(100,0,900,1400) の複合も、ヘッダ (400,400,600,1000) の
まま整列のみで受理・生成され、出力ヘッダも破損したまま
だった。ヘッダを信じてクリップ・確保する消費者では輪郭が
欠け得る安全側でない既存受理である。2x2 は実書体にも
実在する (システムフォント標本120件で160コンポーネント、
例 NotoSans-BoldItalic の回転)。

是正は、アンカー・2x2 を直接含む複合だけ点列を平坦化し
(fontTools getCoordinates と同じ解釈: アンカーは変換後に
firstPt と secondPt の差だけ移動、行列は
x' = x*t00 + y*t10、y' = x*t01 + y*t11)、平坦化点列の
曲線タイト bbox (オンカーブ点・暗黙中点・2次ベジェ極値。
制御点そのものは含めない) がヘッダを1以上超える辺だけ
floor/ceil まで広げることである。bbox の隅の変換では
回転・剪断で過大になりタイト宣言の正常書体を広げるため
採らない。差1未満 (整数丸め範囲)・ヘッダが実態以上の
正常入力は不変。先行点の無いアンカー・範囲外点番号
(ファントム点含む) は compiler88 で TH070、循環・
欠落は compiler87 で TH070。var 複合・切断形・
平坦化点数上限超過は数えず残FAILとする。診断追加は無い。

残FAIL: var 複合・
切断ヘッダの実態、平坦化点数上限超過、タイト実態の
int16 超過分、差1未満の内向き丸め (正常範囲として維持)、
source metrics の rsb 幅計算が修復前ヘッダを使う点、
後方ジャンプ越し保持状態、上界証明不能な動的添字/点番号、
ROUND/NROUND 自体由来、非単点 FDEF ID、警告付き保持
ピーク、CVT 規範の本文明記、注釈なし素通り (意図的維持)、
UNINTEGRATED 3件。失敗は FAIL 明示・非0終了。
"""
from __future__ import annotations

import hashlib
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
NOTO_BI = '/usr/share/fonts/truetype/noto/NotoSans-BoldItalic.ttf'
SAZANAMI = (Path(__file__).resolve().parents[4]
            / 'projects/github-review/OpenSyobonAction'
            / 'res/sazanami-gothic.ttf')
SHP1 = ('unsafe(AllowStackGlitch) { asm { PUSHB[0] 0; '
        'SHP[1]; } }')
GLYPH_SRC = f'glyph("A") {{ {MALIGN} }}'
# .notdef bbox (100,0,924,1400) advance 1024 lsb 100、
# H/A/B/C/D bbox (100,0,900,1400) advance 1000 lsb 100、
# E ヘッダ (63,0,900,1400)、F (全オフカーブ菱形) ヘッダ
# (125,175,875,1225) advance 1000 lsb 125 のため head/hhea
# 実態は compiler58 と同じ。
HEAD_ACTUAL = (63, 0, 924, 1400)
HHEA_ACTUAL = (1024, 100, 63, 937)
SHRUNK = (400, 400, 600, 1000)
ACTUAL = (100, 0, 900, 1400)
CURVE = [[(100, 0), (30, 700, 0), (90, 1400), (900, 1400), (900, 0)]]
DIAMOND = [[(0, 700, 0), (500, 1400, 0), (1000, 700, 0),
            (500, 0, 0)]]
ROT = ((0, 0.5), (-0.5, 0))    # x'=-0.5y, y'=0.5x


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def component(name, x=0, y=0, flags=0x0002, transform=None,
              anchor=None):
    c = GlyphComponent()
    c.glyphName = name
    c.x = x
    c.y = y
    c.flags = flags
    if transform is not None:
        c.transform = transform
    if anchor is not None:
        c.firstPt, c.secondPt = anchor
        c.flags = 0
    return c


def composite(*comps):
    g = Glyph()
    g.numberOfContours = -1
    g.xMin, g.yMin, g.xMax, g.yMax = ACTUAL
    g.components = list(comps)
    return g


def build_base(path, shrink=None, head_decl=HEAD_ACTUAL,
               hhea_decl=HHEA_ACTUAL, comps=None):
    rect = [[(100, 0), (100, 1400), (900, 1400), (900, 0)]]
    tri = [[(100, 0), (500, 1400), (900, 0)]]
    fullfont.make(
        path,
        [('H', 0x48, rect), ('A', 0x41, rect), ('B', 0x42, tri),
         ('C', 0x43, tri), ('D', 0x44, tri), ('E', 0x45, CURVE),
         ('F', 0x46, DIAMOND), ('space', 0x20, [[]])],
        [1000] * 7 + [500],
        lsbs=[100] * 6 + [125, 0])
    f = TTFont(path, recalcBBoxes=False)
    default = {'C': [component('H'), component('B')],
               'D': [component('C'), component('C'),
                     component('A')]}
    for name, cs in (comps if comps is not None else default).items():
        f['glyf'][name] = composite(*cs)
    e = f['glyf']['E']
    e.xMin, e.yMin, e.xMax, e.yMax = 63, 0, 900, 1400
    fg = f['glyf']['F']
    fg.xMin, fg.yMin, fg.xMax, fg.yMax = 125, 175, 875, 1225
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


def stub_composite(comps, header):
    g = StubGlyph()
    g.numberOfContours = -1
    g.components = comps
    g.xMin, g.yMin, g.xMax, g.yMax = header
    return g


def main() -> int:
    # --- 2x2 変換 (是正前の安全側でない既存受理) ---
    # H 矩形 (100,0)-(900,1400) を ROT で回すと実態
    # (-700,50,0,450)。広い辺 (xMax/yMax) は縮めない。
    comps = {'C': [component('H', transform=ROT)]}
    headers, head, _hhea = modify({'C': SHRUNK}, comps=comps)
    check('2x2回転 破損ヘッダ -> 超えた辺だけ修復・head追随',
          headers['C'] == (-700, 50, 600, 1000)
          and head == (-700, 0, 924, 1400),
          f"(C={headers['C']}, head={head})")
    headers, head, hhea = modify(
        {'C': (-700, 50, 0, 450)}, comps=comps,
        head_decl=(-700, 0, 924, 1400))
    check('2x2回転 実態どおりのヘッダ -> 不変',
          headers['C'] == (-700, 50, 0, 450)
          and head == (-700, 0, 924, 1400) and hhea == HHEA_ACTUAL,
          f"(C={headers['C']}, head={head}, hhea={hhea})")
    headers, _head, _hhea = modify(
        {'C': (-1000, 0, 1000, 1000)}, comps=comps)
    check('2x2回転 ヘッダが実態より広い -> 不変 (縮めない)',
          headers['C'] == (-1000, 0, 1000, 1000),
          f"(C={headers['C']})")
    # 剪断 x'=x+0.5y: 実態 (100,0,1600,1400)。
    headers, _head, _hhea = modify(
        {'C': SHRUNK},
        comps={'C': [component('H', transform=((1, 0), (0.5, 1)))]})
    check('2x2剪断 破損ヘッダ -> 実態へ修復',
          headers['C'] == ACTUAL[:2] + (1600, 1400),
          f"(C={headers['C']})")
    # 曲線 E (タイト xMin 62.307…) を回すと実態
    # (-1400,62.307…,0,900)。制御点 x=30 まで広げない。
    comps_e = {'C': [component('E', transform=((0, 1), (-1, 0)))]}
    headers, _head, _hhea = modify({'C': SHRUNK}, comps=comps_e)
    check('2x2回転+曲線 -> タイト実態へ修復 (制御点までは広げない)',
          headers['C'] == (-1400, 62, 600, 1000),
          f"(C={headers['C']})")
    headers, _head, _hhea = modify(
        {'C': (-1400, 63, 0, 900)}, comps=comps_e)
    check('2x2回転+曲線 内向き丸め差1未満 -> 不変',
          headers['C'] == (-1400, 63, 0, 900), f"(C={headers['C']})")
    # 全オフカーブ菱形 F (タイト (125,175,875,1225)) を ROT:
    # 実態 (-612.5,62.5,-87.5,437.5)。
    headers, _head, _hhea = modify(
        {'C': (0, 100, 0, 400)},
        comps={'C': [component('F', transform=ROT)]})
    check('2x2回転+全オフカーブ暗黙中点 -> floor/ceilへ修復',
          headers['C'] == (-613, 62, 0, 438), f"(C={headers['C']})")
    # SCALED/UNSCALED offset と 2x2 の組合せ。
    headers, _head, _hhea = modify(
        {'C': SHRUNK},
        comps={'C': [component('H', 10, 20, 0x0002 | 0x0800, ROT)]})
    check('2x2+SCALED offset -> (-710,55,600,1000)',
          headers['C'] == (-710, 55, 600, 1000),
          f"(C={headers['C']})")
    headers, _head, _hhea = modify(
        {'C': SHRUNK},
        comps={'C': [component('H', 10, 20, 0x0002 | 0x1000, ROT)]})
    check('2x2+UNSCALED offset -> (-690,70,600,1000)',
          headers['C'] == (-690, 70, 600, 1000),
          f"(C={headers['C']})")
    try:
        modify({'C': SHRUNK},
               comps={'C': [component(
                   'H', 10, 20, 0x0002 | 0x0800 | 0x1000, ROT)]})
        code = None
    except Exception as e:  # noqa: BLE001
        code = getattr(e, 'code', type(e).__name__)
    check('2x2+SCALED/UNSCALED両指定は TH070 (compiler88)',
          code == 'TH070', f"({code})")
    # 空コンポーネント混在。
    headers, _head, _hhea = modify(
        {'C': SHRUNK},
        comps={'C': [component('space', 500, 500),
                     component('H', transform=ROT)]})
    check('2x2 空コンポーネント混在 -> 空を無視して修復',
          headers['C'] == (-700, 50, 600, 1000),
          f"(C={headers['C']})")
    # 入れ子: 軸平行の親の下の 2x2 子、2x2 子を軸スケール。
    headers, _head, _hhea = modify(
        {'C': (-700, 50, 0, 450), 'D': SHRUNK},
        comps={'C': [component('H', transform=ROT)],
               'D': [component('C')]})
    check('入れ子 軸平行親+2x2子 破損親ヘッダ -> 修復',
          headers['D'] == (-700, 50, 600, 1000)
          and headers['C'] == (-700, 50, 0, 450),
          f"(C={headers['C']}, D={headers['D']})")
    headers, _head, _hhea = modify(
        {'C': (-700, 50, 0, 450), 'D': (0, 0, 10, 10)},
        comps={'C': [component('H', transform=ROT)],
               'D': [component('C', 0, 0, 0x0002 | 0x1000,
                               ((0.5, 0), (0, 0.5)))]})
    # 実態 (-350,25,0,225) に対し広い辺 (yMin/xMax) は縮めない。
    check('入れ子 2x2子を軸スケール -> (-350,0,10,225)',
          headers['D'] == (-350, 0, 10, 225), f"(D={headers['D']})")
    # 直接 Payload・replace 系でも同じ。
    headers, _head, _hhea = modify(
        {'C': SHRUNK}, direct=True,
        comps={'C': [component('H', transform=ROT)]})
    check('直接Payload 2x2破損ヘッダ -> 修復',
          headers['C'] == (-700, 50, 600, 1000),
          f"(C={headers['C']})")
    headers, _head, _hhea = modify(
        {'C': SHRUNK},
        modes={c: 'replace' for c in
               ('fpgm', 'prep', 'cvt', 'glyph_instr')},
        comps={'C': [component('H', transform=ROT)]})
    check('replace系 2x2破損ヘッダ -> 修復',
          headers['C'] == (-700, 50, 600, 1000),
          f"(C={headers['C']})")

    # --- アンカー点指定 ---
    # B 三角形点0 (100,0) へ H 点0 (100,0) を合わせる: 合成
    # 実態 ACTUAL。
    headers, _head, _hhea = modify(
        {'C': SHRUNK},
        comps={'C': [component('B'),
                     component('H', anchor=(0, 0))]})
    check('アンカー 破損ヘッダ -> 合成実態へ修復',
          headers['C'] == ACTUAL, f"(C={headers['C']})")
    # B 点1 (500,1400) へ H 点2 (900,1400): H は (-400,0)
    # ずれて (-300,0,500,1400)、合成 (-300,0,900,1400)。
    headers, _head, _hhea = modify(
        {'C': SHRUNK},
        comps={'C': [component('B'),
                     component('H', anchor=(1, 2))]})
    check('アンカー ずれた合成 -> (-300,0,900,1400)',
          headers['C'] == (-300, 0, 900, 1400), f"(C={headers['C']})")
    # アンカー+軸スケール: 変換後 H (50,0)-(450,700) の点0
    # (50,0) を B 点0 (100,0) へ。合成 ACTUAL。
    headers, _head, _hhea = modify(
        {'C': SHRUNK},
        comps={'C': [component('B'),
                     component('H', transform=((0.5, 0), (0, 0.5)),
                               anchor=(0, 0))]})
    check('アンカー+軸スケール 破損ヘッダ -> 合成実態へ修復',
          headers['C'] == ACTUAL, f"(C={headers['C']})")
    # アンカー+2x2: 変換後 H (-700,50)-(0,450) の点0 (0,50)
    # を B 点0 (100,0) へ。合成 (-600,0,900,1400)。
    headers, _head, _hhea = modify(
        {'C': SHRUNK},
        comps={'C': [component('B'),
                     component('H', transform=ROT, anchor=(0, 0))]})
    check('アンカー+2x2 破損ヘッダ -> (-600,0,900,1400)',
          headers['C'] == (-600, 0, 900, 1400), f"(C={headers['C']})")
    # 空コンポーネントは点番号を消費しない。
    headers, _head, _hhea = modify(
        {'C': SHRUNK},
        comps={'C': [component('space', 500, 500), component('B'),
                     component('H', anchor=(0, 0))]})
    check('アンカー 空コンポーネント先行 -> 点番号は空を除いて数える',
          headers['C'] == ACTUAL, f"(C={headers['C']})")
    # アンカーの参照先が複合 (平坦化点列) の形。
    headers, _head, _hhea = modify(
        {'C': ACTUAL, 'D': SHRUNK},
        comps={'C': [component('H'), component('B')],
               'D': [component('B'),
                     component('C', anchor=(0, 0))]})
    check('アンカー 参照先が複合 -> 合成実態へ修復',
          headers['D'] == ACTUAL, f"(D={headers['D']})")

    # --- アンカー範囲外は compiler88 で TH070 ---
    for label, cs in (
            ('先行点の無いアンカー',
             [component('H', anchor=(0, 0))]),
            ('firstPt範囲外',
             [component('B'), component('H', anchor=(99, 0))]),
            ('secondPt範囲外 (ファントム点含む)',
             [component('B'), component('H', anchor=(0, 99))]),
            ('空コンポーネントへのアンカー',
             [component('B'), component('space', anchor=(0, 0))])):
        try:
            modify({'C': SHRUNK}, comps={'C': cs})
            code = None
        except Exception as e:  # noqa: BLE001
            code = getattr(e, 'code', type(e).__name__)
        check(f'{label} は TH070 (compiler88)',
              code == 'TH070', f"({code})")
    # 循環複合 (アンカー経由) は compiler87 で TH070 として止める。
    try:
        modify({'C': SHRUNK},
               comps={'C': [component('B'),
                            component('D', anchor=(0, 0))],
                      'D': [component('C')]})
        code = None
    except Exception as e:  # noqa: BLE001
        code = getattr(e, 'code', type(e).__name__)
    check('循環複合 (アンカー経由) は TH070 (compiler87)',
          code == 'TH070', f"({code})")
    # stub: 欠落・非整数座標・壊れた行列・平坦化上限。
    rect_stub = stub_simple(
        [(100, 0), (100, 1400), (900, 1400), (900, 0)],
        [1, 1, 1, 1], ACTUAL)
    missing = stub_composite(
        [component('H'), component('ZZZ', anchor=(0, 0))], SHRUNK)
    font = StubFont(['H', 'C'], {'H': rect_stub, 'C': missing})
    check('証明不能 stub 欠落コンポーネント (アンカー) -> 保持',
          mp._repair_glyph_header_bboxes(font) == 0
          and (missing.xMin, missing.yMin,
               missing.xMax, missing.yMax) == SHRUNK)
    nonint = stub_simple([(100.5, 0), (900, 1400)], [1, 1], ACTUAL)
    comp_ni = stub_composite(
        [component('N', transform=ROT)], SHRUNK)
    font = StubFont(['N', 'C'], {'N': nonint, 'C': comp_ni})
    check('証明不能 stub 非整数座標 (2x2子) -> 保持',
          mp._repair_glyph_header_bboxes(font) == 0
          and (comp_ni.xMin, comp_ni.yMin,
               comp_ni.xMax, comp_ni.yMax) == SHRUNK)
    nan_comp = stub_composite(
        [component('H', transform=((float('nan'), 0), (0, 1)))],
        SHRUNK)
    font = StubFont(['H', 'C'], {'H': rect_stub, 'C': nan_comp})
    check('証明不能 stub NaN行列 -> 保持・落ちない',
          mp._repair_glyph_header_bboxes(font) == 0
          and (nan_comp.xMin, nan_comp.yMin,
               nan_comp.xMax, nan_comp.yMax) == SHRUNK)
    # DAG 倍増: G17 の平坦化は 4*2^17 点で上限超過。
    glyphs = {'G0': stub_simple(
        [(100, 0), (100, 1400), (900, 1400), (900, 0)],
        [1, 1, 1, 1], ACTUAL)}
    order = ['G0']
    for i in range(1, 18):
        glyphs[f'G{i}'] = stub_composite(
            [component(f'G{i - 1}'), component(f'G{i - 1}')],
            ACTUAL)
        order.append(f'G{i}')
    glyphs['C'] = stub_composite(
        [component('G17', transform=ROT)], SHRUNK)
    order.append('C')
    font = StubFont(order, glyphs)
    check('証明不能 stub 平坦化点数上限超過 -> 保持 (残FAIL)',
          mp._repair_glyph_header_bboxes(font) == 0
          and (glyphs['C'].xMin, glyphs['C'].yMin,
               glyphs['C'].xMax, glyphs['C'].yMax) == SHRUNK)

    # --- 正常入力は不変 ---
    headers, head, hhea = modify()
    check('正常ヘッダ (軸平行複合) -> 不変',
          headers['H'] == ACTUAL and headers['C'] == ACTUAL
          and headers['E'] == (63, 0, 900, 1400)
          and headers['F'] == (125, 175, 875, 1225)
          and head == HEAD_ACTUAL and hhea == HHEA_ACTUAL,
          f"(headers={headers}, head={head}, hhea={hhea})")

    # --- 実フォント: 修復0件 (正常書体を広げない) ---
    for label, path in (('DejaVuSans', DEJAVU),
                        ('DejaVuSansMono', DEJAVU_MONO),
                        ('NotoSans-BoldItalic (2x2実在)', NOTO_BI),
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
