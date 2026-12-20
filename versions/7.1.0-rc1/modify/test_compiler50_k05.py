#!/usr/bin/env python3
"""compiler50: K05 残FAIL縮小 (系統A)。

資源計上の対称性監査を保持コードの実使用へ広げ、安全側でない
既存受理「宣言が保持実使用より小さい破損入力の素通し」を発見し
是正した。compiler48 maxZones・49 fpgm=keep の maxFunctionDefs
と同形である。

実測 (是正前): RS[100] を含む保持 prep に maxStorage=1、
RCVT[100] に cvt 1件/テーブル無し、IDEF 1件に
maxInstructionDefs=0、ピーク50の保持 prep に
maxStackElements=1 のいずれも受理・生成され、宣言が実態より
小さいまま出力された。Storage/CVT は割当ベース
(BaseStorage/BaseCVT) も宣言値から決まるため、新規割当が保持
スロット/エントリへ重なり得た (既存 cvt 1件 + 保持 RCVT[1] +
新規 token では token が保持参照先へ入り込んだ)。

是正は定数スタック模擬で証明できる範囲だけを数え、
BaseStorage/BaseCVT と出力宣言 (maxStorage/cvt 件数/
maxInstructionDefs/maxStackElements) を実態まで上げること
である。宣言が実態以上の正常入力では何も変わらず生成バイト
不変 (分類不変形ハッシュで固定)。診断追加は無い (stab 共存
判定が実態ベースになる形は従来の TH073 条件の実態適用)。

残FAIL: 動的・負・65,535以上の定数 Storage/CVT 添字、保持
Zone 0 点の maxTwilightPoints 反映、警告付き・関数本体
ピークを含む保持スタックピーク、他コンポーネントで定義
された IDEF opcode の使用箇所の復号、直接 Payload の
Storage/CVT 添字 (呼出側申告の範囲)、負・無界 CVT 添字
(生成側)、CVT 規範の本文明記、注釈なし素通り (意図的維持)、
証明できない保持 FDEF ID、輪郭・点数系破損入力の保持、
保持上限超過、UNINTEGRATED 3件。失敗は FAIL 明示・非0終了。
"""
from __future__ import annotations

import hashlib
import sys
import tempfile
from array import array
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import fullfont  # noqa: E402
import fullpath  # noqa: E402
import modify_proto as mp  # noqa: E402
import source as srcmod  # noqa: E402
from fontTools.ttLib import TTFont, newTable  # noqa: E402
from fontTools.ttLib.tables import ttProgram  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
ALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid();')
MALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
          'Baseline.AlignToGrid();')
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
SHP1 = ('unsafe(AllowStackGlitch) { asm { PUSHB[0] 0; '
        'SHP[1]; } }')
GLYPH_SRC = f'glyph("H") {{ {MALIGN} }}'
CVT_SRC = ('tokens { val W = 240.funits; } '
           'glyph("H") { VerticalPair.Leftmost.Width.'
           'ConstrainTo(Tokens.W); Baseline.AlignToGrid(); }')
PREP_VAR_SRC = ('prep { var q: int = 1; } '
                f'glyph("H") {{ compute {{ val x = q; }} {MALIGN} }}')

PUSHB = lambda *vs: bytes([0xB0 + len(vs) - 1]) + bytes(vs)  # noqa: E731
RS100 = PUSHB(100) + bytes([0x43, 0x21])          # RS POP
WS100 = PUSHB(100) + bytes([0x4B, 0x42])          # MPPEM WS (値が動的)
RCVT100 = PUSHB(100) + bytes([0x45, 0x21])        # RCVT POP
IDEF1 = PUSHB(0x28) + bytes([0x89, 0x21, 0x2D])   # IDEF POP ENDF
PEAK50 = bytes([0x40, 50]) + bytes(range(50)) + bytes([0x22])


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def build_base(path, prep_bc=None, fpgm_bc=None, glyph_bc=None,
               cvt=None, **maxp):
    fullfont.make(path, [('H', 0x48,
                          [[(100, 0), (100, 1400),
                            (900, 1400), (900, 0)]])], [1000])
    f = TTFont(path)
    for tag, bc in (('fpgm', fpgm_bc), ('prep', prep_bc)):
        if bc is not None:
            t = newTable(tag)
            pr = ttProgram.Program()
            pr.fromBytecode(bc)
            t.program = pr
            f[tag] = t
    if glyph_bc is not None:
        pr = ttProgram.Program()
        pr.fromBytecode(glyph_bc)
        f['glyf']['H'].program = pr
    if cvt is not None:
        t = newTable('cvt ')
        t.values = array('h', cvt)
        f['cvt '] = t
    for k, v in maxp.items():
        setattr(f['maxp'], k, v)
    f.save(path)


def modify_src(src, modes=None, **build_kw):
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build_base(base, **build_kw)
        try:
            srcmod.modify_source(
                base, out, mp.ModifyConfig(components=modes or {}), src)
        except Exception as e:  # noqa: BLE001
            return False, f"{getattr(e, 'code', type(e).__name__)}: {e}", None
        return True, '', TTFont(out)


def modify_payload(modes, payload, **build_kw):
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build_base(base, **build_kw)
        try:
            mp.modify_file(base, out,
                           mp.ModifyConfig(components=modes or {}),
                           payload)
        except Exception as e:  # noqa: BLE001
            return False, f"{getattr(e, 'code', type(e).__name__)}: {e}", None
        return True, '', TTFont(out)


def main() -> int:
    # --- Storage: 保持定数添字が宣言を超える ---
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=RS100, maxStorage=1)
    check('保持prep RS[100]/宣言1 -> maxStorage=101',
          ok and f['maxp'].maxStorage == 101,
          f"({detail}, got={f['maxp'].maxStorage if ok else None})")
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=WS100, maxStorage=1)
    check('保持prep WS[100](値動的)/宣言1 -> maxStorage=101',
          ok and f['maxp'].maxStorage == 101, f"({detail})")
    ok, detail, f = modify_src(GLYPH_SRC, glyph_bc=RS100, maxStorage=1)
    check('保持glyph RS[100]/宣言1 -> maxStorage=101',
          ok and f['maxp'].maxStorage == 101, f"({detail})")
    # 新規割当は保持スロットの後ろから (重ならない)。
    ok, detail, f = modify_src(PREP_VAR_SRC, prep_bc=RS100, maxStorage=1)
    check('保持RS[100]+新規大域 -> maxStorage>=102',
          ok and f['maxp'].maxStorage >= 102,
          f"({detail}, got={f['maxp'].maxStorage if ok else None})")
    # 宣言が実態以上なら不変。
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=RS100, maxStorage=200)
    check('保持RS[100]/宣言200 -> maxStorage=200 不変',
          ok and f['maxp'].maxStorage == 200, f"({detail})")
    # 動的添字は証明できず従来どおり (残FAIL)。
    dyn_rs = bytes([0x4B, 0x43, 0x21])  # MPPEM RS POP
    ok, detail, f = modify_payload({}, mp.Payload(),
                                   prep_bc=dyn_rs, maxStorage=1)
    check('保持prep 動的RS/宣言1 -> maxStorage=1 (残FAIL)',
          ok and f['maxp'].maxStorage == 1, f"({detail})")
    # stab 共存判定は実態ベース: 宣言0でも保持使用があれば TH073。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base, prep_bc=RS100, maxStorage=0)
        font = TTFont(base)
        try:
            mp.plan_bases(font, mp.ModifyConfig(), uses_stab=True)
            stab_ok, stab_detail = True, ''
        except Exception as e:  # noqa: BLE001
            stab_ok = False
            stab_detail = getattr(e, 'code', type(e).__name__)
        check('保持RS[100]/宣言0 + stab -> TH073',
              not stab_ok and stab_detail == 'TH073',
              f"({stab_detail})")

    # --- CVT: 保持定数添字が件数を超える ---
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=RCVT100, cvt=[7])
    vals = list(f['cvt '].values) if ok and 'cvt ' in f else []
    check('保持prep RCVT[100]/cvt1件 -> 101件へ0パディング',
          ok and len(vals) == 101 and vals[0] == 7
          and vals[1:] == [0] * 100, f"({detail}, len={len(vals)})")
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=RCVT100)
    vals = list(f['cvt '].values) if ok and 'cvt ' in f else []
    check('保持prep RCVT[100]/cvt無し -> 101件生成',
          ok and len(vals) == 101 and vals == [0] * 101,
          f"({detail}, len={len(vals)})")
    ok, detail, f = modify_src(GLYPH_SRC, {'cvt': 'keep'},
                               prep_bc=RCVT100, cvt=[7])
    vals = list(f['cvt '].values) if ok and 'cvt ' in f else []
    check('cvt=keep + 保持RCVT[100] -> 101件へパディング',
          ok and len(vals) == 101 and vals[0] == 7,
          f"({detail}, len={len(vals)})")
    # MIAP/MIRP は [point, cvt] で cvt が頂上。
    mirp = PUSHB(3, 100) + bytes([0xE0])  # PUSHB point=3 cvt=100; MIRP
    ok, detail, f = modify_payload({}, mp.Payload(),
                                   prep_bc=mirp, cvt=[7])
    vals = list(f['cvt '].values) if ok and 'cvt ' in f else []
    check('保持prep MIRP cvt=100 -> 101件',
          ok and len(vals) == 101, f"({detail}, len={len(vals)})")
    # DELTAC は (arg, cvt) 組 + 件数。
    deltac = PUSHB(0x10, 100, 1) + bytes([0x73])
    ok, detail, f = modify_payload({}, mp.Payload(),
                                   prep_bc=deltac, cvt=[7])
    vals = list(f['cvt '].values) if ok and 'cvt ' in f else []
    check('保持prep DELTAC cvt=100 -> 101件',
          ok and len(vals) == 101, f"({detail}, len={len(vals)})")
    # 新規 token は保持参照先へ入り込まない (BaseCVT 実態化)。
    rcvt1 = PUSHB(1) + bytes([0x45, 0x21])
    ok, detail, f = modify_src(CVT_SRC, prep_bc=rcvt1, cvt=[7])
    vals = list(f['cvt '].values) if ok and 'cvt ' in f else []
    check('保持RCVT[1]+新規token -> tokenは添字2 (値は240)',
          ok and vals == [7, 0, 240], f"({detail}, vals={vals})")
    # 正常形は不変。
    ok, detail, f = modify_src(CVT_SRC, cvt=[7])
    vals = list(f['cvt '].values) if ok and 'cvt ' in f else []
    check('新規tokenのみ -> cvt=[7,240] 不変',
          ok and vals == [7, 240], f"({detail}, vals={vals})")

    # --- IDEF: maxInstructionDefs ---
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=IDEF1,
                               maxInstructionDefs=0)
    check('保持prep IDEF1件/宣言0 -> maxInstructionDefs=1',
          ok and f['maxp'].maxInstructionDefs == 1, f"({detail})")
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=IDEF1 + IDEF1,
                               maxInstructionDefs=0)
    check('保持prep IDEF2件/宣言0 -> maxInstructionDefs=2',
          ok and f['maxp'].maxInstructionDefs == 2, f"({detail})")
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=IDEF1,
                               maxInstructionDefs=5)
    check('保持prep IDEF1件/宣言5 -> 5 不変',
          ok and f['maxp'].maxInstructionDefs == 5, f"({detail})")
    ok, detail, f = modify_payload(
        {'fpgm': 'replace'}, mp.Payload(fpgm=IDEF1),
        maxInstructionDefs=0)
    check('Payload IDEF (申告欄なし) -> maxInstructionDefs=1',
          ok and f['maxp'].maxInstructionDefs == 1, f"({detail})")
    # 置換時の保持 IDEF は従来どおり証明不能 TH073。
    ok, detail, _f = modify_src(GLYPH_SRC, {'cvt': 'replace'},
                                prep_bc=IDEF1, maxInstructionDefs=0)
    check('保持IDEF + cvt=replace -> TH073 (従来どおり)',
          not ok and detail.startswith('TH073'), f"({detail})")

    # --- スタックピーク: 保持警告なしピークが宣言を超える ---
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=PEAK50,
                               maxStackElements=1)
    check('保持prep ピーク50/宣言1 -> maxStackElements=50',
          ok and f['maxp'].maxStackElements == 50,
          f"({detail}, got={f['maxp'].maxStackElements if ok else None})")
    ok, detail, f = modify_payload({}, mp.Payload(),
                                   glyph_bc=PEAK50, maxStackElements=1)
    check('保持glyph ピーク50/宣言1 -> maxStackElements=50',
          ok and f['maxp'].maxStackElements == 50, f"({detail})")
    ok, detail, f = modify_payload({}, mp.Payload(),
                                   prep_bc=PEAK50, maxStackElements=100)
    check('保持prep ピーク50/宣言100 -> 100 不変',
          ok and f['maxp'].maxStackElements == 100, f"({detail})")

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
