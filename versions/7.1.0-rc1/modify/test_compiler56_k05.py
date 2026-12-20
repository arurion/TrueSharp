#!/usr/bin/env python3
"""compiler56: K05 残FAIL縮小 (系統A)。

輪郭・点数系 maxp 6欄 (maxPoints / maxContours /
maxCompositePoints / maxCompositeContours /
maxComponentElements / maxComponentDepth) の宣言修復。
仕様5.7.8節は「輪郭は不変のため既存値を保持する。ただし
既存値が実態より小さい破損フォントでは実態へ合わせて
よい」と定めるが、従来は合わせていなかった。実測 (是正前):
6欄すべて0の入力 (.notdef 実態8点2輪郭) が整列のみ足すと
受理・生成され、出力も0のままだった。compiler48〜55 の
宣言修復 (maxZones・保持 Storage/CVT/Zone 0/FDEF) と同形の
安全側でない既存受理である。

是正は、生 glyf のヘッダ・endPts・コンポーネント列 (展開済み
グリフは endPts/coordinates・components) だけから実態を数え
(座標は展開しない)、既存値と実態の大きい方を書くことである。
複合の点数・輪郭数は平坦化合計、深さは単純・空を0として
複合で1を足す (fontTools maxp.recalc と同一定義で、
DejaVuSans の宣言と完全一致を固定)。既存値が実態以上なら
不変で正常入力の生成バイトは変わらない。診断追加は無い。

残FAIL: 循環・欠落コンポーネント・切断形・var 複合
(輪郭数 -2 以下) の平坦化は証明できないため数えない
(複合として読めた場合の直接コンポーネント個数だけは数える)。
実態が 65,535 を超える形は uint16 欄へ書けないため
65,535 で頭打ちとし超過分は残る。head バウンディング
ボックス・hhea 等メトリクス系の実態より小さい破損入力の
保持、後方ジャンプ越し保持状態、非単点 FDEF ID、警告付き
保持ピーク、CVT 規範の本文明記、注釈なし素通り (意図的
維持)、UNINTEGRATED 3件。失敗は FAIL 明示・非0終了。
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
SHP1 = ('unsafe(AllowStackGlitch) { asm { PUSHB[0] 0; '
        'SHP[1]; } }')
GLYPH_SRC = f'glyph("H") {{ {MALIGN} }}'
KEYS = ('maxPoints', 'maxContours', 'maxCompositePoints',
        'maxCompositeContours', 'maxComponentElements',
        'maxComponentDepth')
# .notdef 8点2輪郭、H/A 4点1輪郭、B 3点1輪郭、
# C=[H,B] 7点2輪郭、D=[C,C,A] 18点5輪郭・要素3・深さ2。
ACTUAL = (8, 2, 18, 5, 3, 2)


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


def build_base(path, decl):
    rect = [[(100, 0), (100, 1400), (900, 1400), (900, 0)]]
    tri = [[(100, 0), (500, 1400), (900, 0)]]
    fullfont.make(path, [('H', 0x48, rect), ('A', 0x41, rect),
                         ('B', 0x42, tri), ('C', 0x43, tri),
                         ('D', 0x44, tri)], [1000] * 5)
    # recalcBBoxes=False で保存しないと fontTools が maxp を
    # 実態へ再計算してしまい破損宣言の入力を作れない。
    f = TTFont(path, recalcBBoxes=False)
    f['glyf']['C'] = composite('H', 'B')
    f['glyf']['D'] = composite('C', 'C', 'A')
    for k, v in zip(KEYS, decl):
        setattr(f['maxp'], k, v)
    f.save(path)


def modify_decl(decl, direct=False, modes=None):
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build_base(base, decl)
        if direct:
            mp.modify_file(base, out, mp.ModifyConfig(), mp.Payload())
        else:
            srcmod.modify_source(
                base, out, mp.ModifyConfig(components=modes or {}),
                GLYPH_SRC)
        m = TTFont(out)['maxp']
        return tuple(getattr(m, k) for k in KEYS)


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


def raw_simple(end_pts):
    return (struct.pack('>hhhhh', len(end_pts), 0, 0, 0, 0)
            + struct.pack(f'>{len(end_pts)}H', *end_pts))


def raw_composite(gids):
    out = struct.pack('>hhhhh', -1, 0, 0, 0, 0)
    for i, gid in enumerate(gids):
        flags = 0x0002 | (0x0020 if i + 1 < len(gids) else 0)
        out += struct.pack('>HHbb', flags, gid, 0, 0)
    return out


def stub_raw(raw):
    g = StubGlyph()
    g.data = raw
    return g


def stub_composite(*names):
    g = StubGlyph()
    g.numberOfContours = -1
    g.components = []
    for name in names:
        c = StubGlyph()
        c.glyphName = name
        g.components.append(c)
    return g


def req(order, glyphs):
    return mp._outline_maxp_requirements(StubFont(order, glyphs))


def main() -> int:
    # --- 是正前の安全側でない既存受理の是正 (宣言修復) ---
    got = modify_decl((0, 0, 0, 0, 0, 0))
    check('保持輪郭 宣言全0 -> 実態 (8,2,18,5,3,2)',
          got == ACTUAL, f"(got={got})")
    got = modify_decl((1, 1, 1, 1, 1, 1))
    check('保持輪郭 宣言全1 -> 実態 (8,2,18,5,3,2)',
          got == ACTUAL, f"(got={got})")
    got = modify_decl((0, 0, 0, 0, 0, 0), direct=True)
    check('直接Payload 宣言全0 -> 実態 (8,2,18,5,3,2)',
          got == ACTUAL, f"(got={got})")
    # 一部だけ不足: 不足欄だけ上がり、過大欄は保持する。
    got = modify_decl((100, 1, 1, 99, 1, 99))
    check('保持輪郭 一部不足 (100,1,1,99,1,99) -> (100,2,18,99,3,99)',
          got == (100, 2, 18, 99, 3, 99), f"(got={got})")
    # 欄ごとに単独不足でもその欄だけ実態へ上がる。
    for i, key in enumerate(KEYS):
        decl = list(ACTUAL)
        decl[i] = 0
        got = modify_decl(tuple(decl))
        check(f'保持輪郭 {key} のみ0 -> 実態へ修復',
              got == ACTUAL, f"(got={got})")
    # コンポーネントモードによらず輪郭実態は同じ。
    got = modify_decl(
        (0, 0, 0, 0, 0, 0),
        modes={c: 'replace' for c in
               ('fpgm', 'prep', 'cvt', 'glyph_instr')})
    check('replace系 宣言全0 -> 実態 (8,2,18,5,3,2)',
          got == ACTUAL, f"(got={got})")

    # --- 宣言が実態以上なら不変 ---
    got = modify_decl(ACTUAL)
    check('保持輪郭 宣言=実態 -> 不変', got == ACTUAL, f"(got={got})")
    got = modify_decl((999, 99, 888, 88, 7, 3))
    check('保持輪郭 宣言過大 -> 不変 (compiler48 ピン維持)',
          got == (999, 99, 888, 88, 7, 3), f"(got={got})")

    # --- 実フォント: 要求量が宣言と完全一致 (過大計上なし) ---
    font = TTFont(DEJAVU, lazy=True)
    decl = tuple(getattr(font['maxp'], k) for k in KEYS)
    got = mp._outline_maxp_requirements(font)
    check('DejaVuSans 生glyf要求量=宣言', got == decl,
          f"(req={got}, decl={decl})")
    for name in font.getGlyphOrder():
        _ = font['glyf'][name]
    got = mp._outline_maxp_requirements(font)
    check('DejaVuSans 展開済み要求量=宣言', got == decl,
          f"(req={got}, decl={decl})")

    # --- 証明できない形は数えない (残FAIL) ---
    # 循環 A<->B: 平坦化は数えず、直接要素数1と単純Sは数える。
    got = req(['S', 'A', 'B'],
              {'S': stub_raw(raw_simple([4])),
               'A': stub_raw(raw_composite([2])),
               'B': stub_raw(raw_composite([1]))})
    check('証明不能 循環複合 -> 単純5点・要素1のみ',
          got == (5, 1, 0, 0, 1, 0), f"(got={got})")
    # 欠落コンポーネント (展開済み): 平坦化は数えず要素数は数える。
    got = req(['S', 'A'],
              {'S': stub_raw(raw_simple([4])),
               'A': stub_composite('S', 'missing')})
    check('証明不能 欠落コンポーネント -> 単純5点・要素2のみ',
          got == (5, 1, 0, 0, 2, 0), f"(got={got})")
    # 範囲外 gid・切断・var 複合は複合として読めず数えない。
    got = req(['S', 'A', 'T', 'V'],
              {'S': stub_raw(raw_simple([4])),
               'A': stub_raw(raw_composite([9])),
               'T': stub_raw(raw_simple([4, 9])[:12]),
               'V': stub_raw(struct.pack('>hhhhh', -2, 0, 0, 0, 0))})
    check('証明不能 範囲外gid/切断/var複合 -> 単純5点のみ',
          got == (5, 1, 0, 0, 0, 0), f"(got={got})")
    # 生複合の scale 系フラグ・word 引数を読み飛ばして数える。
    scaled = (struct.pack('>hhhhh', -1, 0, 0, 0, 0)
              # S: word引数 + WE_HAVE_A_SCALE + MORE
              + struct.pack('>HHhhh', 0x0001 | 0x0008 | 0x0020, 0, 0, 0, 0)
              # S: byte引数 + X_AND_Y_SCALE + MORE
              + struct.pack('>HHbbhh', 0x0040 | 0x0020, 0, 0, 0, 0, 0)
              # S: byte引数 + TWO_BY_TWO
              + struct.pack('>HHbbhhhh', 0x0080, 0, 0, 0, 0, 0, 0, 0))
    got = req(['S', 'A'],
              {'S': stub_raw(raw_simple([2, 5, 9, 11, 14])),
               'A': stub_raw(scaled)})
    check('証明 生複合scale/word引数 -> 複合45点15輪郭・要素3',
          got == (15, 5, 45, 15, 3, 1), f"(got={got})")
    # 展開済み単純グリフは coordinates が endPts より多ければ
    # 多い方を数える (安全側)。
    expanded = StubGlyph()
    expanded.numberOfContours = 2
    expanded.endPtsOfContours = [3, 7]
    expanded.coordinates = [(0, 0)] * 10
    got = req(['S'], {'S': expanded})
    check('証明 展開済み単純 coordinates10点 -> 10点2輪郭',
          got == (10, 2, 0, 0, 0, 0), f"(got={got})")
    # 空グリフのみの複合: 点0・深さ1。
    got = req(['E', 'A'],
              {'E': stub_raw(b''), 'A': stub_composite('E', 'E')})
    check('証明 空のみ複合 -> 要素2・深さ1',
          got == (0, 0, 0, 0, 2, 1), f"(got={got})")
    # 菱形複合の指数的膨張は 65,535 で頭打ち (超過分は残FAIL)。
    glyphs = {'G0': stub_raw(raw_simple([3]))}
    for i in range(1, 21):
        glyphs[f'G{i}'] = stub_composite(f'G{i - 1}', f'G{i - 1}')
    got = req(list(glyphs), glyphs)
    check('頭打ち 菱形複合20段 -> 複合点65535・深さ20',
          got == (4, 1, 65535, 65535, 2, 20), f"(got={got})")
    # 深い鎖でも再帰上限に当たらない。
    glyphs = {'G0': stub_raw(raw_simple([3]))}
    for i in range(1, 5001):
        glyphs[f'G{i}'] = stub_composite(f'G{i - 1}')
    got = req(list(glyphs), glyphs)
    check('証明 複合鎖5000段 -> 深さ5000',
          got == (4, 1, 4, 1, 1, 5000), f"(got={got})")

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
