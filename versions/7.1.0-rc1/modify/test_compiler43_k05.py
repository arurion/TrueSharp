#!/usr/bin/env python3
"""compiler43: K05 残FAIL縮小 (系統A)。

compiler42 の区間解析へ、区間の入力源を拡張した。

(1) MPPEM の下界 0。仕様 7.3.4節1項は
``ppem = MPPEM[] >= 0`` と明記するのに、asm/raw 区間
解析は測定読みを一律未証明としていた。是正前は
MIN(MPPEM, 5) に下界が無く、その ABS / -1 / NEG+5 を
Zone 0 点とする GC が twilight 計上 0 で受理されて
いた (実行時に点 5 等へ着地すると確保されていない
Zone 0 点への範囲外アクセスになる、安全側でない
既存受理)。MPPEM>=0 の比較由来個数 (GTEQ 0 = 1、
LT 0 = 0) も TH115 / MayLeakAsm の誤拒否だった。
MPS は仕様文面に下界の明記が無いため与えていない
(入口・測定値の仮定は増やさない)。GETINFO/GC/MD/
RS/RCVT も同様に未証明のままである。

(2) raw DEPTH の下界。呼出側深度は未知だが非負なので
DEPTH >= 列内純スタック長であり、DEPTH>=0 由来個数
が raw 列でも確定する (fullpath asm は従来どおり
正確値)。上界は未証明のまま。

(3) FLOOR/CEILING 区間端点の厳密化。FLOOR 上界は
xhi でなく floor64(xhi)、CEILING 両端は ceil64 で
あり、FLOOR[64,127]=64・CEILING[65,128]=128 の
単点個数が確定し、CEILING 有界点の計上も
xhi+63 から ceil64(xhi) へ下がる。あわせて
CEILING の int32 溢れ (ceil64(2**31-1)=2**31 は
スタック値範囲外で、巻き戻りか飽和か文面で固定
されない) を是正した: 是正前は区間下界に 2**31 が
入り、定数畳み込みも 2**31 を返していた。溢れ得る
区間は両端とも未証明、定数は畳み込まない
(fullpath/tsc/storage_plan の区間・畳み込みと
generate/stackpeak/ws_guard/analyze_raw_access の
補助畳み込み)。

生成バイト変化は、MPPEM 下界で Zone 0 要求が正に
なる形の maxTwilightPoints (とチェックサム)、
FLOOR/CEILING 厳密化で要求が下がる形、単点個数で
受理化する形、raw 個数確定で MayLeak 保護列が
外れる形に限る。分類不変形は compiler40/41 の
ハッシュ一致で固定する。

残FAIL: MPS/GETINFO/GC/MD/RS/RCVT 由来の下界なし
動的点番号、MPPEM そのもの (上界なし) の Zone 0
計上、証明できない RP 間接参照、入口依存の単独
raw、入口未証明経路、単点クランプの無い SROUND
下/同点 ODD・EVEN と ROUND/NROUND 由来個数
(エンジン補償量が文面で固定されない)、非 exact
MUL/DIV の正確値、CEILING 溢れ域の値、型証明不能
WS[]、保持上限超過。tz_* と注釈なし素通りは現裁定
どおり FAIL 維持。失敗は FAIL 明示・非0終了。

compiler77 追記: 上記残FAILのうち下界なし・上界なしの
Zone 0 直接参照と下界負の区間点は閉じ、TH109 となった
(本ファイルの該当固定7件を更新。RP 間接参照は残FAIL)。
"""
from __future__ import annotations

import hashlib
import io
import random
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import fullpath  # noqa: E402
import modify_proto as mp  # noqa: E402
import source as srcmod  # noqa: E402
import storage_plan as splan  # noqa: E402
import tsc  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
ALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid();')
MALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
          'Baseline.AlignToGrid();')
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
SHP1 = ('unsafe(AllowStackGlitch) { asm { PUSHB[0] 0; '
        'SHP[1]; } }')


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def probe(asm: str):
    r = fullpath.compile_source(
        f'glyph("A") {{ unsafe(AllowStackGlitch) '
        f'{{ asm {{ {asm} }} }} {ALIGN} }}')
    maxp = None
    if r.font_bytes:
        maxp = TTFont(io.BytesIO(r.font_bytes))[
            'maxp'].maxTwilightPoints
    return r, maxp


def expect_twilight(name: str, asm: str, want: int) -> None:
    r, maxp = probe(asm)
    check(name,
          r.codes == [] and r.resource.get('twilight') == want
          and maxp == want,
          f"({r.codes}, resource={r.resource.get('twilight')}, "
          f"maxp={maxp})")


def expect_codes(name: str, asm: str, want: list) -> None:
    r, _maxp = probe(asm)
    check(name, r.codes == want, f"({r.codes})")


def main() -> int:
    # --- MPPEM 下界による Zone 0 計上 (是正前は計上 0) ---
    for name, asm, want in [
            ('MIN(MPPEM,5) ABS GC 点<=5',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHB[0] 5; MIN[]; '
             'ABS[]; GC[0]; POP[];', 6),
            ('NEG MIN(MPPEM,5)+5 GC 点<=5',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHB[0] 5; MIN[]; '
             'NEG[]; PUSHB[0] 5; ADD[]; GC[0]; POP[];', 6),
            ('BYTE MPPEM MIN5 ABS GC 点<=5',
             'PUSHB[0] 0; SZP2[]; BYTE 0x4b; PUSHB[0] 5; '
             'MIN[]; ABS[]; GC[0]; POP[];', 6),
            ('SRP1 MIN(MPPEM,5) ABS後 SHP[1] 点<=5',
             'MPPEM[]; PUSHB[0] 5; MIN[]; ABS[]; SRP1[]; '
             'PUSHB[0] 0; SZP0[]; PUSHB[0] 0; SHP[1];', 6),
            ('DELTAP pt=MIN(MPPEM,5) ABS 点<=5',
             'PUSHB[0] 0; SZP0[]; PUSHB[0] 1; MPPEM[]; '
             'PUSHB[0] 5; MIN[]; ABS[]; PUSHB[0] 1; '
             'DELTAP1[];', 6),
    ]:
        expect_twilight(f"MPPEM下界点: {name}", asm, want)

    # --- MPPEM 下界・FLOOR/CEILING 単点の個数 (是正前 TH115) ---
    for name, asm in [
            ('MPPEM>=0 は1 SLOOP均衡',
             'MPPEM[]; PUSHB[0] 0; GTEQ[]; SLOOP[]; '
             'PUSHB[0] 0; SHP[1];'),
            ('MPPEM<0 は0 +1 SLOOP均衡',
             'MPPEM[]; PUSHB[0] 0; LT[]; PUSHB[0] 1; ADD[]; '
             'SLOOP[]; PUSHB[0] 0; SHP[1];'),
            ('MIN(MPPEM,0)=0 +1 SLOOP均衡',
             'MPPEM[]; PUSHB[0] 0; MIN[]; PUSHB[0] 1; ADD[]; '
             'SLOOP[]; PUSHB[0] 0; SHP[1];'),
            ('FLOOR[64,127]=64 -63 SLOOP均衡',
             'MPPEM[]; PUSHB[0] 127; MIN[]; PUSHB[0] 64; '
             'MAX[]; FLOOR[]; PUSHB[0] 63; SUB[]; SLOOP[]; '
             'PUSHB[0] 0; SHP[1];'),
            ('CEILING[65,128]=128 -127 SLOOP均衡',
             'MPPEM[]; PUSHW[0] 128; MIN[]; PUSHB[0] 65; '
             'MAX[]; CEILING[]; PUSHW[0] 127; SUB[]; '
             'SLOOP[]; PUSHB[0] 0; SHP[1];'),
            ('DEPTH正確値1 SLOOP均衡 (fullpath従来)',
             'PUSHB[0] 9; DEPTH[]; SLOOP[]; PUSHB[0] 0; '
             'SHP[1]; POP[];'),
    ]:
        expect_codes(f"単点個数: {name}", asm, [])
    # 個数のリーク形は TH115 のまま。
    expect_codes(
        "単点個数: MPPEM>=0 SLOOPリークはTH115",
        'MPPEM[]; PUSHB[0] 0; GTEQ[]; SLOOP[]; '
        'PUSHB[1] 0, 0; SHP[1];', ['TH115'])

    # --- FLOOR/CEILING 厳密化による計上減 ---
    expect_twilight(
        "厳密化: FLOOR[64,127] GC 点=64",
        'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHB[0] 127; MIN[]; '
        'PUSHB[0] 64; MAX[]; FLOOR[]; GC[0]; POP[];', 65)
    expect_twilight(
        "厳密化: CEILING[65,128] GC 点=128",
        'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHW[0] 128; MIN[]; '
        'PUSHB[0] 65; MAX[]; CEILING[]; GC[0]; POP[];', 129)
    expect_twilight(
        "厳密化: CEILING MIN(MPPEM,320) GC 点<=320",
        'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHW[0] 320; MIN[]; '
        'CEILING[]; GC[0]; POP[];', 321)

    # --- compiler77: 下界の明記が無い測定読み等は TH109 ---
    # 旧期待 (計上 0 で受理) の変更はこの節と下の3件の
    # 計7件のみ。詳細は test_compiler77_k05b.py。
    for name, asm, want in [
            ('MIN(MPS,5) ABSは下界なし',
             'PUSHB[0] 0; SZP2[]; MPS[]; PUSHB[0] 5; MIN[]; '
             'ABS[]; GC[0]; POP[];', 0),
            ('MIN(GETINFO,5) ABSは下界なし',
             'PUSHB[0] 0; SZP2[]; PUSHB[0] 1; GETINFO[]; '
             'PUSHB[0] 5; MIN[]; ABS[]; GC[0]; POP[];', 0),
            ('MIN(GC由来,5) ABSは下界なし',
             'PUSHB[0] 0; GC[0]; PUSHB[0] 5; MIN[]; ABS[]; '
             'PUSHB[0] 0; SZP2[]; GC[0]; POP[];', 0),
            ('MPPEMそのものは上界なし',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; GC[0]; POP[];', 0),
            ('MIN(MPPEM,5)-1 GC (下界-1)',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHB[0] 5; MIN[]; '
             'PUSHB[0] 1; NEG[]; ADD[]; GC[0]; POP[];', 5),
    ]:
        r, _maxp = probe(asm)
        check(f"compiler77: {name} は TH109",
              r.codes == ['TH109'] and not r.font_bytes
              and r.resource.get('twilight') == want,
              f"({r.codes}, resource={r.resource.get('twilight')})")
    expect_codes(
        "残FAIL: MPS>=0個数はTH115",
        'MPS[]; PUSHB[0] 0; GTEQ[]; SLOOP[]; PUSHB[0] 0; '
        'SHP[1];', ['TH115'])
    expect_codes(
        "残FAIL: ROUND未クランプ個数はTH115",
        'MPPEM[]; ROUND[0]; SLOOP[]; PUSHB[0] 0; SHP[1];',
        ['TH115'])
    expect_codes(
        "残FAIL: 有界のみMIN(MPPEM,2) SLOOPはTH115",
        'MPPEM[]; PUSHB[0] 2; MIN[]; SLOOP[]; '
        'PUSHB[1] 0, 0; SHP[1];', ['TH115'])
    # MPS の真の両側クランプでは compiler42 の区間結果が
    # そのまま出る (MPPEM 追随で失われた形の保存)。
    # compiler77: 下界負のため上界計上 161 点のまま TH109。
    r, _maxp = probe(
        'PUSHB[0] 0; SZP2[]; MPS[]; PUSHW[0] 320; MIN[]; '
        'PUSHW[0] 320; NEG[]; MAX[]; PUSHB[0] 32; NEG[]; '
        'MUL[]; GC[0]; POP[];')
    check("compiler77: MPS両側クランプ[-320,320]*-32 GC "
          "は TH109",
          r.codes == ['TH109'] and not r.font_bytes
          and r.resource.get('twilight') == 161,
          f"({r.codes}, resource={r.resource.get('twilight')})")

    # --- 区間規則の境界・CEILING 溢れ ---
    iv = fullpath.Compiler._asm_interval
    for name, got, want in [
            ('FLOOR[64,127]', iv('FLOOR', (64, 127)), (64, 64)),
            ('FLOOR上界なし', iv('FLOOR', (64, None)),
             (64, None)),
            ('FLOOR下界なし', iv('FLOOR', (None, 127)),
             (None, 64)),
            ('CEILING[65,128]', iv('CEILING', (65, 128)),
             (128, 128)),
            ('CEILING下界なし', iv('CEILING', (None, 320)),
             (None, 320)),
            ('CEILING上界なしは両端未証明',
             iv('CEILING', (0, None)), (None, None)),
            ('CEILING溢れ域は両端未証明',
             iv('CEILING', (2147483640, 2147483647)),
             (None, None)),
            ('CEILING単点溢れは未証明',
             iv('CEILING', (2147483647, 2147483647)),
             (None, None)),
            ('CEILING境界2147483584は証明可',
             iv('CEILING', (2147483521, 2147483584)),
             (2147483584, 2147483584)),
    ]:
        check(f"区間規則: {name}", got == want, f"({got})")
    check("畳み込み: CEILING溢れ定数は畳まない (3複写)",
          tsc._fold_fixed(0x67, [2147483647]) is None
          and splan._ml_fold_fixed(0x67, [2147483647]) is None
          and tsc._fold_fixed(0x67, [65]) == 128
          and splan._ml_fold_fixed(0x67, [65]) == 128)
    # 3複写の一致 (ランダム区間、極値込み) と
    # FLOOR/CEILING 健全性のサンプル点検。
    rng = random.Random(43)
    edges = [None, -2**31, -1000, -129, -128, -65, -64, -1, 0,
             1, 63, 64, 65, 127, 128, 320, 1000,
             2147483520, 2147483584, 2147483647]
    mismatch = unsound = 0
    for _ in range(4000):
        a, b = rng.choice(edges), rng.choice(edges)
        if a is not None and b is not None and a > b:
            a, b = b, a
        for nm, opc in (('FLOOR', 0x66), ('CEILING', 0x67)):
            r1 = iv(nm, (a, b))
            r2 = tsc._interval_fixed(opc, (a, b))
            r3 = splan._ml_interval_fixed(opc, (a, b))
            if not (r1 == r2 == r3):
                mismatch += 1
            lo, hi = r1
            if a is not None and b is not None:
                for v in {a, b, min(max(0, a), b)}:
                    res = (v >> 6) << 6 if nm == 'FLOOR' \
                        else -((-v >> 6) << 6)
                    if res > 2**31 - 1:
                        if (lo, hi) != (None, None):
                            unsound += 1
                    elif (lo is not None and res < lo) or \
                            (hi is not None and res > hi):
                        unsound += 1
    check("区間規則: 3複写一致4000件・健全性サンプル",
          mismatch == 0 and unsound == 0,
          f"(mismatch={mismatch}, unsound={unsound})")

    # --- raw 列 (tsc / storage_plan 複写) ---
    raw_cases = [
            ('MPPEM>=0個数1',
             bytes([0x4B, 0xB0, 0, 0x53, 0x17, 0xB0, 0,
                    0x33]), False),
            ('MPPEM<0+1個数1',
             bytes([0x4B, 0xB0, 0, 0x50, 0xB0, 1, 0x60,
                    0x17, 0xB0, 0, 0x33]), False),
            ('DEPTH>=0個数1',
             bytes([0x24, 0xB0, 0, 0x53, 0x17, 0xB0, 0,
                    0x33]), False),
            ('DEPTH純長2>=2個数1',
             bytes([0xB0, 9, 0xB0, 9, 0x24, 0xB0, 2, 0x53,
                    0x17, 0xB0, 0, 0x33, 0x21, 0x21]), False),
            ('FLOOR単点個数1',
             bytes([0x4B, 0xB0, 127, 0x8C, 0xB0, 64, 0x8B,
                    0x66, 0xB0, 63, 0x61, 0x17, 0xB0, 0,
                    0x33]), False),
            ('CEILING単点個数1',
             bytes([0x4B, 0xB8, 0, 128, 0x8C, 0xB0, 65,
                    0x8B, 0x67, 0xB0, 127, 0x61, 0x17, 0xB0,
                    0, 0x33]), False),
            ('MPS>=0残FAIL',
             bytes([0x4C, 0xB0, 0, 0x53, 0x17, 0xB0, 0,
                    0x33]), True),
            ('有界のみMPPEM残FAIL',
             bytes([0x4B, 0xB0, 2, 0x8C, 0x17, 0xB1, 0, 0,
                    0x33]), True),
            ('DEPTH上界なし残FAIL',
             bytes([0x24, 0x17, 0xB0, 0, 0x33]), True),
    ]
    for name, raw, want_leak in raw_cases:
        check(f"raw MayLeak: {name}",
              tsc.raw_may_leak(raw) == want_leak
              and splan._raw_may_leak(raw) == want_leak,
              f"(tsc={tsc.raw_may_leak(raw)}, "
              f"splan={splan._raw_may_leak(raw)})")

    # --- Modify ソース経路 ---
    font_in = mp.open_input(DEJAVU)
    prog = srcmod.program_from_source(
        font_in,
        'glyph("H") { unsafe(AllowStackGlitch) { asm { '
        'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHB[0] 100; MIN[]; '
        'ABS[]; GC[0]; POP[]; } } ' + MALIGN + ' }',
        mp.ModifyConfig())
    check("Modify: MIN(MPPEM,100) ABSで要求101",
          prog.max_twilight == 101, f"({prog.max_twilight})")
    # compiler77: Modify でも下界未証明の直接参照は TH109。
    try:
        srcmod.program_from_source(
            font_in,
            'glyph("H") { unsafe(AllowStackGlitch) { asm { '
            'PUSHB[0] 0; SZP2[]; MPS[]; PUSHB[0] 100; MIN[]; '
            'ABS[]; GC[0]; POP[]; } } ' + MALIGN + ' }',
            mp.ModifyConfig())
        code = None
    except Exception as e:  # noqa: BLE001
        code = getattr(e, 'code', None)
    check("compiler77: Modify MIN(MPS,100) ABSは TH109",
          code == 'TH109', f"({code})")
    prog = srcmod.program_from_source(
        font_in,
        'glyph("H") { unsafe(AllowStackGlitch) { asm { '
        'MPPEM[]; PUSHB[0] 0; GTEQ[]; SLOOP[]; PUSHB[0] 0; '
        'SHP[1]; } } ' + MALIGN + ' }', mp.ModifyConfig())
    check("Modify: MPPEM>=0個数で生成可",
          prog.max_twilight == 0, f"({prog.max_twilight})")
    with tempfile.TemporaryDirectory() as td:
        out = str(Path(td) / 'out.ttf')
        srcmod.modify_source(
            DEJAVU, out, mp.ModifyConfig(),
            'glyph("H") { unsafe(AllowStackGlitch) { asm { '
            'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHB[0] 100; '
            'MIN[]; ABS[]; GC[0]; POP[]; } } '
            + MALIGN + ' }')
        got = TTFont(out)['maxp'].maxTwilightPoints
        check("Modify: 出力 maxTwilightPoints=101",
              got == 101, f"({got}, 既存16)")

    # --- 分類不変形のハッシュ一致 (compiler40/41 ピン) ---
    r = fullpath.compile_source(f'glyph("A") {{ {SHP1} {ALIGN} }}')
    got = hashlib.sha256(r.font_bytes or b'').hexdigest()
    check("font_bytes: Standalone単独SHP1不変",
          r.codes == [] and got.startswith('a3b67c187929913b'),
          f"({r.codes}, {got[:12]}…)")
    r = fullpath.compile_source(f'glyph("A") {{ {ALIGN} }}')
    got = hashlib.sha256(r.font_bytes or b'').hexdigest()
    check("font_bytes: Standalone Alignのみ不変",
          r.codes == [] and got.startswith('9d2643200f39f2b7'),
          f"({r.codes}, {got[:12]}…)")
    r, _maxp = probe('PUSHB[0] 5; GC[0]; POP[];')
    got = hashlib.sha256(r.font_bytes or b'').hexdigest()
    check("font_bytes: ZP=1 GC不変",
          r.codes == [] and got.startswith('51dd492be1a4b661'),
          f"({r.codes}, {got[:12]}…)")
    with tempfile.TemporaryDirectory() as td:
        out = str(Path(td) / 'out.ttf')
        srcmod.modify_source(
            DEJAVU, out, mp.ModifyConfig(),
            f'glyph("H") {{ {SHP1} {MALIGN} }}')
        got = hashlib.sha256(Path(out).read_bytes()).hexdigest()
        check("Modify既定SHP1: 出力バイト不変",
              got.startswith('53c105f0ba31503a'),
              f"({got[:12]}…)")

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
