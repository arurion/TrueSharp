#!/usr/bin/env python3
"""compiler48: K05 残FAIL縮小 (系統A)。

資源計上の対称性監査の続きとして maxp の他フィールド
(maxStorage / maxStackElements / maxInstructionDefs /
maxSizeOfInstructions / maxZones / maxPoints / maxContours /
maxCompositePoints 等) の計上と出力を照合した。

Standalone はいずれも計上が出力へ反映されていた
(maxStorage=生成量、maxStackElements=max(32,peak)、
maxInstructionDefs=0 で IDEF は TH115、maxSizeOfInstructions=
グリフ命令列最大長、maxZones=2、maxPoints/maxContours=
実輪郭最大 (.notdef 8点2輪郭含む)、複合系=0 で複合グリフ
無し)。Modify も maxStorage / maxStackElements /
maxSizeOfInstructions (全グリフ再計算) / 輪郭・点数系
(輪郭不変のため既存値保持、仕様5.7.8) は整合していた。

ただし Modify の maxZones だけが素通しだった。仕様5.2節の
式は maxZones = 2 (maxTwilightPoints>0) / 1 (=0) で、
5.7.8節は生成要求量と既存値の大きい方と定めるのに、
apply_modify は maxTwilightPoints を
max(既存値, payload.max_twilight) へ上げるだけで
maxZones を触らなかった。実測 (是正前): maxZones=1・
maxTwilightPoints=0 の入力へ Zone 0 点100参照 (要求101点)
を足すと受理・生成され、出力は maxTwilightPoints=101 なのに
maxZones=1 のままだった (maxZones=0 入力でも0のまま)。
VM が twilight zone を確保しないまま Zone 0 を参照し得る
安全側でない既存受理で、Zone 0 点 (compiler40)・CVT
(compiler46)・maxFunctionDefs (compiler47) と同形の
「計上はあるが出力が欠ける」過少計上である。

是正は、結果の maxTwilightPoints が正なら maxZones=2、
0なら既存値を1..2へ正規化することである。twilight=0 で
既存2の安全側過剰 (Standalone と同種) と既存1はそのまま
残すため、正常な入力の生成バイトは不変。0や3以上の
破損値は仕様の「常に1または2」へ直す。診断・誤拒否の
追加は無い。

生成バイト変化は、入力 maxZones が結果 twilight と
不整合な形 (twilight>0 で zones!=2、twilight=0 で
zones が1..2の外) の maxp.maxZones (とチェックサム) のみに
限る。分類不変形は compiler40/41 のハッシュ一致で固定する。

残FAIL: 負・無界の CVT 添字、直接 API raw CVT 参照、
CVT 規範の本文明記、MPS/GETINFO/GC/MD/RS/RCVT 由来と
MPPEM そのものの動的点番号、証明できない RP 間接参照、
単独 raw 入口依存・入口未証明経路、SROUND 下/同点
ODD・EVEN、ROUND/NROUND 個数、tz_* 最終値、注釈なし
素通り (意図的維持)、型証明不能 WS[]、保持上限超過、
maxZones 要求0でも2 (Standalone) と maxFunctionDefs
下限80の安全側過剰、輪郭・点数系フィールドが実態より
小さい破損入力の保持 (仕様5.7.8で保持可・実態合わせは
任意)。失敗は FAIL 明示・非0終了。
"""
from __future__ import annotations

import hashlib
import io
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

RESULTS: list[tuple[str, bool, str]] = []
ALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid();')
MALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
          'Baseline.AlignToGrid();')
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
SHP1 = ('unsafe(AllowStackGlitch) { asm { PUSHB[0] 0; '
        'SHP[1]; } }')
GC100 = ('unsafe(AllowStackGlitch) { asm { PUSHB[0] 0; '
         'SZP2[]; PUSHB[0] 100; GC[0]; POP[]; } }')
GC5 = ('unsafe(AllowStackGlitch) { asm { PUSHB[0] 0; '
       'SZP2[]; PUSHB[0] 5; GC[0]; POP[]; } }')


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def modify_zones(zones_in, twi_in, body):
    """小フォント入力の maxZones/maxTwilightPoints を指定して
    Modify ソース経路を通し、出力の (maxZones, twilight) を返す。"""
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        fullfont.make(base, [('H', 0x48,
                              [[(100, 0), (100, 1400),
                                (900, 1400), (900, 0)]])], [1000])
        f = TTFont(base)
        f['maxp'].maxZones = zones_in
        f['maxp'].maxTwilightPoints = twi_in
        f.save(base)
        srcmod.modify_source(base, out, mp.ModifyConfig(),
                             f'glyph("H") {{ {body} {MALIGN} }}')
        m = TTFont(out)['maxp']
        return m.maxZones, m.maxTwilightPoints


def expect_zones(name, zones_in, twi_in, body, want):
    got = modify_zones(zones_in, twi_in, body)
    check(name, got == want, f"(in=({zones_in},{twi_in}), "
                             f"out={got}, want={want})")


def main() -> int:
    # --- 是正前は不整合のまま受理されていた形 ---
    expect_zones('Modify: zones=1/twi=0 + GC点100 -> (2,101)',
                 1, 0, GC100, (2, 101))
    expect_zones('Modify: zones=0/twi=0 + GC点100 -> (2,101)',
                 0, 0, GC100, (2, 101))
    expect_zones('Modify: zones=1/twi=16 + GC点100 -> (2,101)',
                 1, 16, GC100, (2, 101))
    # 既存 twilight 自体が zones と不整合で、新規要求が無くても
    # 結果の twilight に合わせて直す。
    expect_zones('Modify: zones=1/twi=16 + 要求なし -> (2,16)',
                 1, 16, '', (2, 16))
    expect_zones('Modify: zones=5/twi=10 + GC点5 -> (2,10)',
                 5, 10, GC5, (2, 10))

    # --- 正常形は不変 (生成バイト不変の分類) ---
    expect_zones('Modify: zones=2/twi=0 + GC点100 -> (2,101)',
                 2, 0, GC100, (2, 101))
    expect_zones('Modify: zones=1/twi=0 + 要求なし -> (1,0)不変',
                 1, 0, '', (1, 0))
    expect_zones('Modify: zones=2/twi=0 + 要求なし -> (2,0)過剰維持',
                 2, 0, '', (2, 0))
    expect_zones('Modify: zones=2/twi=16 + GC点5 -> (2,16)既存保持',
                 2, 16, GC5, (2, 16))

    # --- twilight=0 の破損 zones は1..2へ正規化 ---
    expect_zones('Modify: zones=0/twi=0 + 要求なし -> (1,0)',
                 0, 0, '', (1, 0))
    expect_zones('Modify: zones=5/twi=0 + 要求なし -> (2,0)',
                 5, 0, '', (2, 0))

    # --- 直接 Payload API: max_twilight 明示でも連動する ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        fullfont.make(base, [('H', 0x48,
                              [[(100, 0), (100, 1400),
                                (900, 1400), (900, 0)]])], [1000])
        f = TTFont(base)
        f['maxp'].maxZones = 1
        f['maxp'].maxTwilightPoints = 0
        f.save(base)
        mp.modify_file(base, out, mp.ModifyConfig(),
                       mp.Payload(max_twilight=50))
        m = TTFont(out)['maxp']
        check('直接Payload: max_twilight=50 で zones=1->2',
              (m.maxZones, m.maxTwilightPoints) == (2, 50),
              f"({m.maxZones}, {m.maxTwilightPoints})")

    # --- 監査した他フィールド: Standalone の整合確認 ---
    r = fullpath.compile_source(f'glyph("A") {{ {GC100} {ALIGN} }}')
    m = TTFont(io.BytesIO(r.font_bytes))['maxp'] \
        if r.font_bytes else None
    check('Standalone GC点100: zones=2・twi=101',
          r.codes == [] and m is not None
          and (m.maxZones, m.maxTwilightPoints) == (2, 101),
          f"({r.codes}, {m.maxZones if m else None}, "
          f"{m.maxTwilightPoints if m else None})")
    r = fullpath.compile_source(f'glyph("A") {{ {ALIGN} }}')
    f = TTFont(io.BytesIO(r.font_bytes))
    m = f['maxp']
    glyph_len = max(
        len(f['glyf'][n].program.getBytecode())
        if hasattr(f['glyf'][n], 'program') else 0
        for n in f.getGlyphOrder())
    check('Standalone他フィールド整合 (points/contours/複合系/'
          'idef/size/storage/stack)',
          r.codes == [] and m.numGlyphs == 2
          and m.maxPoints == 8 and m.maxContours == 2
          and m.maxCompositePoints == 0
          and m.maxCompositeContours == 0
          and m.maxComponentElements == 0
          and m.maxComponentDepth == 0
          and m.maxInstructionDefs == 0
          and m.maxSizeOfInstructions == glyph_len
          and m.maxStorage == r.resource.get('generated_storage')
          and m.maxStackElements
          == max(32, r.resource.get('peak', 0)),
          f"(pts={m.maxPoints}, ct={m.maxContours}, "
          f"size={m.maxSizeOfInstructions}/{glyph_len}, "
          f"storage={m.maxStorage}, stack={m.maxStackElements})")

    # --- 監査した他フィールド: Modify の保持・再計算確認 ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        fullfont.make(base, [('H', 0x48,
                              [[(100, 0), (100, 1400),
                                (900, 1400), (900, 0)]])], [1000])
        f = TTFont(base)
        # 輪郭・点数系と idef は既存値保持 (仕様5.7.8)、
        # size は全グリフ再計算で既存の過大値を引き継がない。
        f['maxp'].maxPoints = 999
        f['maxp'].maxContours = 99
        f['maxp'].maxCompositePoints = 888
        f['maxp'].maxCompositeContours = 88
        f['maxp'].maxComponentElements = 7
        f['maxp'].maxComponentDepth = 3
        f['maxp'].maxInstructionDefs = 4
        f['maxp'].maxSizeOfInstructions = 60000
        f.save(base)
        srcmod.modify_source(base, out, mp.ModifyConfig(),
                             f'glyph("H") {{ {MALIGN} }}')
        fo = TTFont(out)
        m = fo['maxp']
        glyph_len = max(
            len(fo['glyf'][n].program.getBytecode())
            if hasattr(fo['glyf'][n], 'program') else 0
            for n in fo.getGlyphOrder())
        check('Modify他フィールド: 輪郭系/idef保持・size再計算',
              (m.maxPoints, m.maxContours, m.maxCompositePoints,
               m.maxCompositeContours, m.maxComponentElements,
               m.maxComponentDepth, m.maxInstructionDefs)
              == (999, 99, 888, 88, 7, 3, 4)
              and m.maxSizeOfInstructions == glyph_len,
              f"(pts={m.maxPoints}, idef={m.maxInstructionDefs}, "
              f"size={m.maxSizeOfInstructions}/{glyph_len})")

    # --- 分類不変形のハッシュ一致 (compiler40/41 ピン) ---
    r = fullpath.compile_source(f'glyph("A") {{ {SHP1} {ALIGN} }}')
    got = hashlib.sha256(r.font_bytes or b'').hexdigest()
    check('font_bytes: Standalone単独SHP1不変',
          r.codes == [] and got.startswith('a3b67c187929913b'),
          f"({r.codes}, {got[:12]}…)")
    r = fullpath.compile_source(f'glyph("A") {{ {ALIGN} }}')
    got = hashlib.sha256(r.font_bytes or b'').hexdigest()
    check('font_bytes: Standalone Alignのみ不変',
          r.codes == [] and got.startswith('9d2643200f39f2b7'),
          f"({r.codes}, {got[:12]}…)")
    r = fullpath.compile_source(
        'glyph("A") { unsafe(AllowStackGlitch) { asm { '
        f'PUSHB[0] 5; GC[0]; POP[]; }} }} {ALIGN} }}')
    got = hashlib.sha256(r.font_bytes or b'').hexdigest()
    check('font_bytes: ZP=1 GC不変',
          r.codes == [] and got.startswith('51dd492be1a4b661'),
          f"({r.codes}, {got[:12]}…)")
    with tempfile.TemporaryDirectory() as td:
        out = str(Path(td) / 'out.ttf')
        srcmod.modify_source(
            DEJAVU, out, mp.ModifyConfig(),
            f'glyph("H") {{ {SHP1} {MALIGN} }}')
        got = hashlib.sha256(Path(out).read_bytes()).hexdigest()
        check('Modify既定SHP1: 出力バイト不変',
              got.startswith('53c105f0ba31503a'),
              f"({got[:12]}…)")

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
