#!/usr/bin/env python3
"""compiler42: K05 残FAIL縮小 (系統A)。

compiler41 の上界スタックを区間 [lo, hi] へ拡張し、
両側クランプされた動的値の区間と、単点へ潰れる区間の
正確値を証明できるようにした。

是正前の実測では、両側クランプ形でも計上・個数証明が
できなかった: MAX(MIN(MPPEM, 5), 0) の ABS を Zone 0
点とする GC、クランプ同士の ADD/SUB、NEG、MUL/DIV は
いずれも twilight 計上 0 で受理され (下界が無いため
ABS/NEG/ADD の上界が証明できなかった)、実行時に
確保されていない Zone 0 点へ着地し得た。単点形
MAX(MIN(MPPEM, 2), 2) を SLOOP 個数とする均衡形、
MUL 0・AND 0・OR 1・区間で決まる比較・ROUND 結果や
SROUND 下 ODD 結果を単点へクランプした個数は一律
TH115 / MayLeakAsm で、単点 SZP2=1 は未知ゾーンとして
過剰計上されていた。

是正: asm 抽象解析 (fullpath) と raw 列解析 (tsc /
storage_plan 複写) へ下界を加え、MIN/MAX・比較・
AND/OR/NOT/ODD/EVEN・ABS/NEG・ADD/SUB・MUL/DIV・
FLOOR/CEILING の区間規則 (巻き戻り込みで全入力に
成立するものだけ。ADD/SUB は和/差の全域が int32 内の
場合と定数符号の片側規則、ABS/NEG は -2^31 を含む
場合に証明しない、MUL/DIV は中間積が int32 内で
正確な商範囲の floor/ceil で挟む) と IF 合流
(lo は最小、hi は最大) を入れた。単点区間は正確値
として loop/デルタ個数・CINDEX/MINDEX 添字・
Zone レジスタ・RP 代入・Zone 0 点で使う。ただし
WS[]/RS[] スロットは単点でも動的スロット分類の
ままにし、E03 ガードで安全になっている形を
TH116 へ再分類しない (compiler41 の「上界は
スロットを証明しない」の維持)。ROUND/NROUND 自体と
SROUND 下/同点 ODD・EVEN 自体は従来どおり未証明で、
単点へクランプした場合だけ個数が確定する。単点の
Zone 0 点が 65,534 を超える形は定数点と同じく
TH109 になる (上界のみの形の 65,535 頭打ちは維持)。

生成バイト変化は、区間で Zone 0 要求が正になる形の
maxp.maxTwilightPoints (とチェックサム)、単点 SZP
で過剰計上が外れる形、単点個数で受理化する形、
raw 単点個数で MayLeak 保護列が外れる形に限る。
分類不変形は compiler40/41 のハッシュ一致で固定する。

残FAIL: 区間の証明できない動的点番号 (MPPEM その
もの、下界の無い ABS・負定数 ADD の巻き戻り形等) と
証明できない RP 間接参照の Zone 0 計上、入口依存の
単独 raw、入口未証明経路の単独ブロック、SROUND下/
同点 ODD・EVEN (単点クランプなしの個数)、
ROUND/NROUND 由来個数 (同)、非 exact MUL/DIV の
正確値、証明不能推移呼出 may 合流、到達不能
入れ子ブロック入口証明、型証明不能 WS[]、保持
上限超過。tz_* と注釈なし素通りは現裁定どおり
FAIL 維持。失敗は FAIL 明示・非0終了。

compiler77 追記: 上記残FAILのうち区間下界が負・未証明
または上界未証明の Zone 0 直接参照は閉じ、TH109 と
なった (本ファイルの該当固定5件を更新。上界計上値は
要求量として維持し、RP 間接参照は残FAILのまま)。
"""
from __future__ import annotations

import hashlib
import io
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
CLAMP5 = 'MPPEM[]; PUSHB[0] 5; MIN[]; PUSHB[0] 0; MAX[]; '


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
    # --- 区間が証明できる動的点番号 (是正前は計上 0) ---
    for name, asm, want in [
            ('clamp[0,5] ABS GC 点<=5',
             'PUSHB[0] 0; SZP2[]; ' + CLAMP5
             + 'ABS[]; GC[0]; POP[];', 6),
            ('clamp[-5,5] ABS GC 点<=5',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHB[0] 5; MIN[]; '
             'PUSHB[0] 5; NEG[]; MAX[]; ABS[]; GC[0]; POP[];',
             6),
            ('clamp[0,5]+clamp[0,7] GC 点<=12',
             'PUSHB[0] 0; SZP2[]; ' + CLAMP5
             + 'MPPEM[]; PUSHB[0] 7; MIN[]; PUSHB[0] 0; MAX[]; '
             'ADD[]; GC[0]; POP[];', 13),
            # compiler43 追随: MPPEM>=0 のため
            # MIN(MPPEM,7) MAX -3 は [-3,7] でなく [0,7]、
            # MIN(MPPEM,0) は単点 0。期待は厳密化方向。
            ('NEG MIN(MPPEM,0)=0 GC 点=0',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHB[0] 0; MIN[]; '
             'PUSHB[0] 5; NEG[]; MAX[]; NEG[]; GC[0]; POP[];',
             1),
            ('MUL clamp[0,5]*64 GC 点<=5',
             'PUSHB[0] 0; SZP2[]; ' + CLAMP5
             + 'PUSHB[0] 64; MUL[]; GC[0]; POP[];', 6),
            ('MUL clamp[0,320]*32 GC 点<=160',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHW[0] 320; MIN[]; '
             'PUSHB[0] 0; MAX[]; PUSHB[0] 32; MUL[]; GC[0]; '
             'POP[];', 161),
            ('DIV clamp[0,320]/32 GC 点<=640',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHW[0] 320; MIN[]; '
             'PUSHB[0] 0; MAX[]; PUSHB[0] 32; DIV[]; GC[0]; '
             'POP[];', 641),
            # compiler43 追随の MUL/DIV [0,320]*-32 形は
            # 下界負のため compiler77 で TH109 へ移した。
            ('IF合流 clamp[0,5]/[0,7] ABS GC 点<=7',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; IF[]; ' + CLAMP5
             + 'ELSE[]; MPPEM[]; PUSHB[0] 7; MIN[]; '
             'PUSHB[0] 0; MAX[]; EIF[]; ABS[]; GC[0]; POP[];',
             8),
            ('FLOOR単点320 GC',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHW[0] 320; MIN[]; '
             'PUSHW[0] 320; MAX[]; FLOOR[]; GC[0]; POP[];', 321),
            ('CEILING単点320 GC',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHW[0] 320; MIN[]; '
             'PUSHW[0] 320; MAX[]; CEILING[]; GC[0]; POP[];',
             321),
    ]:
        expect_twilight(f"区間点: {name}", asm, want)

    # --- 単点区間の正確値 (個数・添字。是正前は TH115) ---
    for name, asm in [
            ('clamp単点2 SLOOP均衡',
             'MPPEM[]; PUSHB[0] 2; MIN[]; PUSHB[0] 2; MAX[]; '
             'SLOOP[]; PUSHB[1] 0, 0; SHP[1];'),
            ('MUL0+1 SLOOP',
             'MPPEM[]; PUSHB[0] 0; MUL[]; PUSHB[0] 1; ADD[]; '
             'SLOOP[]; PUSHB[0] 0; SHP[1];'),
            ('AND0+1 SLOOP',
             'MPPEM[]; PUSHB[0] 0; AND[]; PUSHB[0] 1; ADD[]; '
             'SLOOP[]; PUSHB[0] 0; SHP[1];'),
            ('OR1 SLOOP',
             'MPPEM[]; PUSHB[0] 1; OR[]; SLOOP[]; '
             'PUSHB[0] 0; SHP[1];'),
            ('ROUND単点クランプ2 SLOOP',
             'MPPEM[]; ROUND[0]; PUSHB[0] 2; MIN[]; '
             'PUSHB[0] 2; MAX[]; SLOOP[]; PUSHB[1] 0, 0; '
             'SHP[1];'),
            ('SROUND ODD単点クランプ1 SLOOP',
             'PUSHB[0] 64; SROUND[]; MPPEM[]; ODD[]; '
             'PUSHB[0] 1; MIN[]; PUSHB[0] 1; MAX[]; SLOOP[]; '
             'PUSHB[0] 0; SHP[1];'),
            ('比較LT区間確定 SLOOP',
             CLAMP5 + 'PUSHB[0] 10; LT[]; SLOOP[]; '
             'PUSHB[0] 0; SHP[1];'),
            ('比較EQ区間確定0+1 SLOOP',
             CLAMP5 + 'PUSHB[0] 7; EQ[]; PUSHB[0] 1; ADD[]; '
             'SLOOP[]; PUSHB[0] 0; SHP[1];'),
            ('NOT単点0 SLOOP',
             'MPPEM[]; PUSHB[0] 0; MIN[]; PUSHB[0] 0; MAX[]; '
             'NOT[]; SLOOP[]; PUSHB[0] 0; SHP[1];'),
            ('AND非零両辺 SLOOP',
             'MPPEM[]; PUSHB[0] 5; MAX[]; MPPEM[]; '
             'PUSHB[0] 3; MAX[]; AND[]; SLOOP[]; '
             'PUSHB[0] 0; SHP[1];'),
            ('ODD単点64 RTG SLOOP',
             'RTG[]; MPPEM[]; PUSHB[0] 64; MIN[]; '
             'PUSHB[0] 64; MAX[]; ODD[]; SLOOP[]; '
             'PUSHB[0] 0; SHP[1];'),
            ('DIV 0/非零+1 SLOOP',
             'PUSHB[0] 0; MPPEM[]; PUSHB[0] 5; MAX[]; DIV[]; '
             'PUSHB[0] 1; ADD[]; SLOOP[]; PUSHB[0] 0; SHP[1];'),
            ('BYTE単点2 SLOOP',
             'MPPEM[]; PUSHB[0] 2; BYTE 0x8c; PUSHB[0] 2; '
             'BYTE 0x8b; SLOOP[]; PUSHB[1] 0, 0; SHP[1];'),
            ('CINDEX単点添字',
             'PUSHB[0] 9; MPPEM[]; PUSHB[0] 1; MIN[]; '
             'PUSHB[0] 1; MAX[]; CINDEX[]; POP[]; POP[];'),
            ('MINDEX単点添字',
             'PUSHB[0] 9; PUSHB[0] 8; MPPEM[]; PUSHB[0] 2; '
             'MIN[]; PUSHB[0] 2; MAX[]; MINDEX[]; POP[]; '
             'POP[];'),
    ]:
        expect_codes(f"単点個数: {name}", asm, [])
    expect_twilight(
        "単点個数: DELTAP単点1 pt5",
        'PUSHB[0] 0; SZP0[]; PUSHB[1] 1, 5; MPPEM[]; '
        'PUSHB[0] 1; MIN[]; PUSHB[0] 1; MAX[]; DELTAP1[];', 6)
    # 単点個数のリーク形は TH115 のまま (均衡だけ受理化)。
    expect_codes(
        "単点個数: clamp単点2 SLOOPリークはTH115",
        'MPPEM[]; PUSHB[0] 2; MIN[]; PUSHB[0] 2; MAX[]; '
        'SLOOP[]; PUSHB[0] 0; SHP[1];', ['TH115'])

    # --- 単点 SZP / RP、WS スロット分類の維持 ---
    expect_twilight(
        "単点SZP: SZP2単点1は非計上",
        'MPPEM[]; PUSHB[0] 1; MIN[]; PUSHB[0] 1; MAX[]; '
        'SZP2[]; PUSHB[0] 5; GC[0]; POP[];', 0)
    expect_twilight(
        "単点SZP: SZP2単点0は計上",
        'MPPEM[]; PUSHB[0] 0; MIN[]; PUSHB[0] 0; MAX[]; '
        'SZP2[]; PUSHB[0] 5; GC[0]; POP[];', 6)
    expect_twilight(
        "単点RP: SRP1単点5 SHP[1]",
        CLAMP5.replace('PUSHB[0] 0; MAX[]; ',
                       'PUSHB[0] 5; MAX[]; ')
        + 'SRP1[]; PUSHB[0] 0; SZP0[]; PUSHB[0] 0; SHP[1];', 6)
    r = fullpath.compile_source(
        'glyph("A") { unsafe(AllowStackGlitch) { asm { '
        'MPPEM[]; PUSHB[0] 5; MIN[]; PUSHB[0] 5; MAX[]; '
        'SRP1[]; } } unsafe(AllowStackGlitch) { asm { '
        'PUSHB[0] 0; SZP0[]; PUSHB[0] 0; SHP[1]; } } '
        + ALIGN + ' }')
    check("単点RP: ブロック跨ぎ SRP1単点5",
          r.codes == [] and r.resource.get('twilight') == 6,
          f"({r.codes}, {r.resource.get('twilight')})")
    r, _maxp = probe(
        'MPPEM[]; PUSHB[0] 5; MIN[]; PUSHB[0] 5; MAX[]; '
        'PUSHB[0] 0; WS[];')
    check("単点WS: スロットは動的分類のまま (TH116化しない)",
          r.codes == []
          and r.resource.get('asm_ws_dynamic') == 1,
          f"({r.codes}, {r.resource.get('asm_ws_dynamic')})")

    # --- 残FAIL・非証明範囲 ---
    # compiler43 追随: MPPEM>=0 (仕様7.3.4節1項) のため
    # MIN(MPPEM,5) は [0,5] で ABS/-1 形は計上される
    # ようになった (旧期待 0 は安全側でない既存受理)。
    # 下界の無い形の残FAILは MPS 版で compiler43 が固定。
    expect_twilight(
        "compiler43: MIN(MPPEM,5) ABSは計上",
        'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHB[0] 5; MIN[]; '
        'ABS[]; GC[0]; POP[];', 6)
    # compiler77 で下界負・未証明の直接参照残FAILを閉じた:
    # 下の5形は上界計上値 (要求量) を維持したまま TH109 に
    # なる (旧期待の変更はこの5件のみ。詳細は
    # test_compiler77_k05b.py)。
    for name, asm, want in [
            ('clamp[0,5]-[0,7] GC (下界負)',
             'PUSHB[0] 0; SZP2[]; ' + CLAMP5
             + 'MPPEM[]; PUSHB[0] 7; MIN[]; PUSHB[0] 3; NEG[]; '
             'MAX[]; SUB[]; GC[0]; POP[];', 6),
            ('MUL [0,320]*-32 GC (下界負)',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHW[0] 320; MIN[]; '
             'PUSHW[0] 320; NEG[]; MAX[]; PUSHB[0] 32; NEG[]; '
             'MUL[]; GC[0]; POP[];', 1),
            ('DIV [0,320]/-32 GC (下界負)',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHW[0] 320; MIN[]; '
             'PUSHW[0] 320; NEG[]; MAX[]; PUSHB[0] 32; NEG[]; '
             'DIV[]; GC[0]; POP[];', 1),
            ('MIN(MPPEM,5)-1 GC (下界-1)',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHB[0] 5; MIN[]; '
             'PUSHB[0] 1; NEG[]; ADD[]; GC[0]; POP[];', 5),
            ('DIV除数区間が0を含む GC (上界未証明)',
             'PUSHB[0] 0; SZP2[]; PUSHW[0] 320; MPPEM[]; '
             'PUSHB[0] 5; MIN[]; PUSHB[0] 5; NEG[]; MAX[]; '
             'DIV[]; GC[0]; POP[];', 0),
    ]:
        r, _maxp = probe(asm)
        check(f"compiler77: {name} は TH109",
              r.codes == ['TH109'] and not r.font_bytes
              and r.resource.get('twilight') == want,
              f"({r.codes}, resource={r.resource.get('twilight')})")
    expect_codes(
        "残FAIL: ODD同点単点32 RTGはTH115",
        'RTG[]; MPPEM[]; PUSHB[0] 32; MIN[]; PUSHB[0] 32; '
        'MAX[]; ODD[]; PUSHB[0] 1; ADD[]; SLOOP[]; '
        'PUSHB[1] 0, 0; SHP[1];', ['TH115'])
    expect_codes(
        "残FAIL: ROUND未クランプ個数はTH115",
        'MPPEM[]; ROUND[0]; SLOOP[]; PUSHB[0] 0; SHP[1];',
        ['TH115'])
    expect_codes(
        "残FAIL: 有界のみSLOOPはTH115",
        'MPPEM[]; PUSHB[0] 2; MIN[]; SLOOP[]; '
        'PUSHB[1] 0, 0; SHP[1];', ['TH115'])
    expect_codes(
        "単点点70000は定数点と同じくTH109",
        'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHW[0] 32767; '
        'PUSHW[0] 32767; ADD[]; PUSHW[0] 4466; ADD[]; MIN[]; '
        'PUSHW[0] 32767; PUSHW[0] 32767; ADD[]; '
        'PUSHW[0] 4466; ADD[]; MAX[]; GC[0]; POP[];',
        ['TH109'])

    # --- 区間規則の境界 (巻き戻り方向) ---
    iv = fullpath.Compiler._asm_interval
    for name, got, want in [
            ('ADD区間', iv('ADD', (-5, 5), (-5, 5)), (-10, 10)),
            ('ADD負定数下界なし', iv('ADD', (None, 5), (-1, -1)),
             (None, None)),
            ('ADD正定数上界なし', iv('ADD', (-5, None), (1, 1)),
             (None, None)),
            ('SUB区間', iv('SUB', (0, 5), (0, 7)), (-7, 5)),
            ('ABS下界なし', iv('ABS', (None, 5)), (None, None)),
            ('ABS上界なし', iv('ABS', (-5, None)), (0, None)),
            ('NEG上界なし', iv('NEG', (-5, None)), (None, 5)),
            ('NEG下界なし', iv('NEG', (None, 5)), (None, None)),
            ('MIN片側', iv('MIN', (None, 5), (0, 0)), (None, 0)),
            ('MAX片側', iv('MAX', (None, 5), (0, None)),
             (0, None)),
    ]:
        check(f"区間規則: {name}", got == want, f"({got})")

    # --- raw 列 (tsc / storage_plan 複写) ---
    raw_cases = [
            ('単点2 SLOOP均衡',
             bytes([0x4B, 0xB0, 2, 0x8C, 0xB0, 2, 0x8B, 0x17,
                    0xB1, 0, 0, 0x33]), False),
            ('単点2 SLOOPリーク',
             bytes([0x4B, 0xB0, 2, 0x8C, 0xB0, 2, 0x8B, 0x17,
                    0xB0, 0, 0x33]), True),
            ('MUL0+1',
             bytes([0x4B, 0xB0, 0, 0x63, 0xB0, 1, 0x60, 0x17,
                    0xB0, 0, 0x33]), False),
            ('ROUND単点クランプ2',
             bytes([0x4B, 0x68, 0xB0, 2, 0x8C, 0xB0, 2, 0x8B,
                    0x17, 0xB1, 0, 0, 0x33]), False),
            ('SROUND ODD単点クランプ1',
             bytes([0xB0, 64, 0x76, 0x4B, 0x56, 0xB0, 1, 0x8C,
                    0xB0, 1, 0x8B, 0x17, 0xB0, 0, 0x33]), False),
            ('IF単点合流',
             bytes([0x4B, 0x58, 0x4B, 0xB0, 2, 0x8C, 0xB0, 2,
                    0x8B, 0x1B, 0xB0, 2, 0x59, 0x17, 0xB1, 0, 0,
                    0x33]), False),
            ('動的SLOOP残FAIL',
             bytes([0x4B, 0x17, 0xB0, 0, 0x33]), True),
            ('有界のみSLOOP残FAIL',
             bytes([0x4B, 0xB0, 2, 0x8C, 0x17, 0xB1, 0, 0,
                    0x33]), True),
    ]
    for name, raw, want_leak in raw_cases:
        check(f"raw MayLeak: {name}",
              tsc.raw_may_leak(raw) == want_leak
              and splan._raw_may_leak(raw) == want_leak,
              f"(tsc={tsc.raw_may_leak(raw)}, "
              f"splan={splan._raw_may_leak(raw)})")
    fns = {'cf': {'params': ['a'], 'body': [
        ('raw', raw_cases[0][1]), ('return', ('lit', 128))]}}
    check("raw MayLeak: 単点関数は非MayLeak",
          tsc.may_leak_fns(fns) == frozenset()
          and splan._derive_may_leak_fns(fns) == frozenset(),
          f"({tsc.may_leak_fns(fns)})")

    # --- Modify ソース経路 ---
    font_in = mp.open_input(DEJAVU)
    prog = srcmod.program_from_source(
        font_in,
        'glyph("H") { unsafe(AllowStackGlitch) { asm { '
        'MPPEM[]; PUSHB[0] 2; MIN[]; PUSHB[0] 2; MAX[]; '
        'SLOOP[]; PUSHB[1] 0, 0; SHP[1]; } } '
        + MALIGN + ' }', mp.ModifyConfig())
    check("Modify: 単点SLOOP均衡で生成可",
          prog.max_twilight == 0, f"({prog.max_twilight})")
    prog = srcmod.program_from_source(
        font_in,
        'glyph("H") { unsafe(AllowStackGlitch) { asm { '
        'MPPEM[]; PUSHB[0] 1; MIN[]; PUSHB[0] 1; MAX[]; '
        'SZP2[]; PUSHB[0] 5; GC[0]; POP[]; } } '
        + MALIGN + ' }', mp.ModifyConfig())
    check("Modify: 単点SZP2=1で要求0 (過剰計上なし)",
          prog.max_twilight == 0, f"({prog.max_twilight})")
    with tempfile.TemporaryDirectory() as td:
        out = str(Path(td) / 'out.ttf')
        srcmod.modify_source(
            DEJAVU, out, mp.ModifyConfig(),
            'glyph("H") { unsafe(AllowStackGlitch) { asm { '
            'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHB[0] 100; '
            'MIN[]; PUSHB[0] 0; MAX[]; ABS[]; GC[0]; POP[]; '
            '} } ' + MALIGN + ' }')
        got = TTFont(out)['maxp'].maxTwilightPoints
        check("Modify: clamp ABS点<=100で maxTwilightPoints=101",
              got == 101, f"({got}, 既存16)")
    try:
        srcmod.program_from_source(
            font_in,
            'glyph("H") { unsafe(AllowStackGlitch) { asm { '
            'MPPEM[]; PUSHB[0] 5; MIN[]; PUSHB[0] 5; MAX[]; '
            'PUSHB[0] 0; WS[]; } } ' + MALIGN + ' }',
            mp.ModifyConfig())
        ws_code = ''
    except Exception as e:  # noqa: BLE001
        ws_code = str(e)
    check("Modify: 単点WSは従来どおりTH073 (TH116化しない)",
          'TH073' in ws_code, f"({ws_code})")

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
