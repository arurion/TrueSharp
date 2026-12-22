#!/usr/bin/env python3
"""compiler44: K05 残FAIL縮小 (系統A)。

compiler42/43 の区間解析で、片側だけ証明できる
ADD/SUB/MUL/DIV の端点を完成させた。是正前は
ADD/SUB は両区間か単一定数オペランド、MUL/DIV は
両区間が証明できないと端点を一切出さなかった。
そのため次の Zone 0 点は twilight 計上 0 で受理
されていた (実行時に確保されていない Zone 0 点へ
着地し得る、安全側でない既存受理)。

- MAX(5 - MPPEM, 0) (MPPEM >= 0 より点 <= 5)
- MAX(MIN(MPPEM, 5) + MIN(MPS, 0), 0) (点 <= 5)
- MIN(MIN(MPPEM, 1) * MPPEM, 5) の ABS (点 <= 5。
  MUL 結果の下界 0 が出ていなかった)
- MIN(MPPEM, 5) / MAX(MPPEM, 1) (点 <= 320)

あわせて MAX(5 - MPPEM, 5) = 5 等の単点個数が
TH115 / MayLeakAsm の誤拒否だった。

是正は、未証明端を「超えられない int32 極値」
として巻き戻り・中間積の検査にだけ使い、その
極値自体は端点として主張しない形である。
ADD/SUB は両オペランドで証明できた端だけ、
MUL は証明済み端同士の角で達成される極値積の
端だけを主張する (MPPEM そのものや
MIN(MPPEM, 1) * MPPEM の上界は未証明のまま)。
DIV は被除数区間が両端証明済みで除数の符号だけ
証明できればよく、遠端の角の商は中間積 bound
より絶対値 1 未満なので、その端は -1/0/1 の
符号端に限る。巻き戻り・中間積溢れが排除でき
ない形 ([-5, 5] + MIN(MPS, 0)、2 * MPPEM 等) は
従来どおり未証明で残FAILとして固定する。

生成バイト変化は、片側端点で Zone 0 要求が正に
なる形の maxTwilightPoints (とチェックサム)、
単点個数で受理化する形、raw 個数確定で
MayLeak 保護列が外れる形に限る。分類不変形は
compiler40/41 のハッシュ一致で固定する。

残FAIL: MPS/GETINFO/GC/MD/RS/RCVT 由来の下界なし
動的点番号、MPPEM そのものと MUL 上界など暗黙
極値の大きさに依存する端、巻き戻り・中間積
溢れを排除できない ADD/SUB/MUL、被除数が未証明
な DIV・符号未証明の除数、証明できない RP
間接参照、入口依存の単独 raw、入口未証明経路、
単点クランプの無い SROUND 下/同点 ODD・EVEN と
ROUND/NROUND 由来個数、非 exact MUL/DIV の
正確値、CEILING 溢れ域の値、型証明不能 WS[]、
保持上限超過。tz_* と注釈なし素通りは現裁定
どおり FAIL 維持。失敗は FAIL 明示・非0終了。

compiler77 追記: 上記残FAILのうち区間証明できない
Zone 0 直接参照は閉じ、TH109 となった (本ファイルの
残FAIL固定9件を更新。RP 間接参照は残FAILのまま)。
"""
from __future__ import annotations

import hashlib
import io
import random
import sys
import tempfile
from fractions import Fraction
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
Z = 'PUSHB[0] 0; SZP2[]; '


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
    # --- 片側端点による Zone 0 計上 (是正前は計上 0) ---
    for name, asm, want in [
            ('MAX(5-MPPEM,0) GC 点<=5',
             Z + 'PUSHB[0] 5; MPPEM[]; SUB[]; PUSHB[0] 0; '
             'MAX[]; GC[0]; POP[];', 6),
            ('MAX(clamp5-MPPEM,0) GC 点<=5',
             Z + 'MPPEM[]; PUSHB[0] 5; MIN[]; MPPEM[]; '
             'SUB[]; PUSHB[0] 0; MAX[]; GC[0]; POP[];', 6),
            ('MAX(clamp5+MIN(MPS,0),0) GC 点<=5',
             Z + 'MPPEM[]; PUSHB[0] 5; MIN[]; MPS[]; '
             'PUSHB[0] 0; MIN[]; ADD[]; PUSHB[0] 0; '
             'MAX[]; GC[0]; POP[];', 6),
            ('MIN(MPPEM+[-5,0],5) ABS GC 点<=5',
             Z + 'MPPEM[]; MPS[]; PUSHB[0] 0; MIN[]; '
             'PUSHB[0] 5; NEG[]; MAX[]; ADD[]; '
             'PUSHB[0] 5; MIN[]; ABS[]; GC[0]; POP[];', 6),
            ('MIN(clamp1*MPPEM,5) ABS GC 点<=5',
             Z + 'MPPEM[]; PUSHB[0] 1; MIN[]; MPPEM[]; '
             'MUL[]; PUSHB[0] 5; MIN[]; ABS[]; '
             'GC[0]; POP[];', 6),
            ('MAX([-1,0]*MPPEM+5,0) GC 点<=5',
             Z + 'MPS[]; PUSHB[0] 0; MIN[]; PUSHB[0] 1; '
             'NEG[]; MAX[]; MPPEM[]; MUL[]; PUSHB[0] 5; '
             'ADD[]; PUSHB[0] 0; MAX[]; GC[0]; POP[];', 6),
            ('clamp5/MAX(MPPEM,1) GC 点<=320',
             Z + 'MPPEM[]; PUSHB[0] 5; MIN[]; MPPEM[]; '
             'PUSHB[0] 1; MAX[]; DIV[]; GC[0]; POP[];', 321),
            ('MIN([5,10]/MAX(MPPEM,1),5) ABS GC 点<=5',
             Z + 'MPPEM[]; PUSHB[0] 10; MIN[]; PUSHB[0] 5; '
             'MAX[]; MPPEM[]; PUSHB[0] 1; MAX[]; DIV[]; '
             'PUSHB[0] 5; MIN[]; ABS[]; GC[0]; POP[];', 6),
            ('clamp5/MIN(MPS,-1) ABS GC 点<=320',
             Z + 'MPPEM[]; PUSHB[0] 5; MIN[]; MPS[]; '
             'PUSHB[0] 1; NEG[]; MIN[]; DIV[]; ABS[]; '
             'GC[0]; POP[];', 321),
            ('SRP1 MAX(5-MPPEM,0)後 SHP[1] 点<=5',
             'PUSHB[0] 5; MPPEM[]; SUB[]; PUSHB[0] 0; '
             'MAX[]; SRP1[]; PUSHB[0] 0; SZP0[]; '
             'PUSHB[0] 0; SHP[1];', 6),
            ('DELTAP pt=MAX(5-MPPEM,0) 点<=5',
             'PUSHB[0] 0; SZP0[]; PUSHB[0] 1; PUSHB[0] 5; '
             'MPPEM[]; SUB[]; PUSHB[0] 0; MAX[]; '
             'PUSHB[0] 1; DELTAP1[];', 6),
            ('BYTE SUB/MAX MAX(5-MPPEM,0) GC 点<=5',
             Z + 'PUSHB[0] 5; MPPEM[]; BYTE 0x61; '
             'PUSHB[0] 0; BYTE 0x8b; GC[0]; POP[];', 6),
    ]:
        expect_twilight(f"片側端点点: {name}", asm, want)

    # --- 片側端点の単点個数 (是正前 TH115) ---
    for name, asm in [
            ('MAX(5-MPPEM,5)-4=1 SLOOP均衡',
             'PUSHB[0] 5; MPPEM[]; SUB[]; PUSHB[0] 5; '
             'MAX[]; PUSHB[0] 4; SUB[]; SLOOP[]; '
             'PUSHB[0] 0; SHP[1];'),
            ('MAX(clamp5+MIN(MPS,0),5)-4=1 SLOOP均衡',
             'MPPEM[]; PUSHB[0] 5; MIN[]; MPS[]; '
             'PUSHB[0] 0; MIN[]; ADD[]; PUSHB[0] 5; '
             'MAX[]; PUSHB[0] 4; SUB[]; SLOOP[]; '
             'PUSHB[0] 0; SHP[1];'),
            ('MIN(clamp1*MPPEM,0)+1=1 SLOOP均衡',
             'MPPEM[]; PUSHB[0] 1; MIN[]; MPPEM[]; '
             'MUL[]; PUSHB[0] 0; MIN[]; PUSHB[0] 1; '
             'ADD[]; SLOOP[]; PUSHB[0] 0; SHP[1];'),
            ('MIN(clamp5/MAX(MPPEM,1),0)+1=1 SLOOP均衡',
             'MPPEM[]; PUSHB[0] 5; MIN[]; MPPEM[]; '
             'PUSHB[0] 1; MAX[]; DIV[]; PUSHB[0] 0; '
             'MIN[]; PUSHB[0] 1; ADD[]; SLOOP[]; '
             'PUSHB[0] 0; SHP[1];'),
            ('MAX([-10,-5]/MAX(MPPEM,1),0)+1=1 SLOOP均衡',
             'MPS[]; PUSHB[0] 5; NEG[]; MIN[]; '
             'PUSHB[0] 10; NEG[]; MAX[]; MPPEM[]; '
             'PUSHB[0] 1; MAX[]; DIV[]; PUSHB[0] 0; '
             'MAX[]; PUSHB[0] 1; ADD[]; SLOOP[]; '
             'PUSHB[0] 0; SHP[1];'),
            ('MIN(MPPEM+[-5,0],-5)+6=1 SLOOP均衡',
             'MPPEM[]; MPS[]; PUSHB[0] 0; MIN[]; '
             'PUSHB[0] 5; NEG[]; MAX[]; ADD[]; '
             'PUSHB[0] 5; NEG[]; MIN[]; PUSHB[0] 6; '
             'ADD[]; SLOOP[]; PUSHB[0] 0; SHP[1];'),
    ]:
        expect_codes(f"単点個数: {name}", asm, [])
    # 個数のリーク形は TH115 のまま。
    expect_codes(
        "単点個数: MAX(5-MPPEM,5)-3=2 SLOOPリークはTH115",
        'PUSHB[0] 5; MPPEM[]; SUB[]; PUSHB[0] 5; MAX[]; '
        'PUSHB[0] 3; SUB[]; SLOOP[]; PUSHB[0] 0; SHP[1];',
        ['TH115'])

    # --- 残FAIL: 暗黙極値の大きさ・巻き戻り・溢れ ---
    for name, asm in [
            ('MPPEMそのものは上界なし',
             Z + 'MPPEM[]; GC[0]; POP[];'),
            ('clamp1*MPPEM直接は上界なし',
             Z + 'MPPEM[]; PUSHB[0] 1; MIN[]; MPPEM[]; '
             'MUL[]; GC[0]; POP[];'),
            ('[-5,5]+MIN(MPS,0)は巻き戻り排除不能',
             Z + 'MPS[]; PUSHB[0] 5; MIN[]; PUSHB[0] 5; '
             'NEG[]; MAX[]; MPS[]; PUSHB[0] 0; MIN[]; '
             'ADD[]; PUSHB[0] 0; MAX[]; GC[0]; POP[];'),
            ('MIN(MPS,5)-[0,5]は巻き戻り排除不能',
             Z + 'MPS[]; PUSHB[0] 5; MIN[]; MPS[]; '
             'PUSHB[0] 5; MIN[]; PUSHB[0] 0; MAX[]; '
             'SUB[]; PUSHB[0] 0; MAX[]; GC[0]; POP[];'),
            ('2*MPPEMは中間積溢れ排除不能',
             Z + 'PUSHB[0] 2; MPPEM[]; MUL[]; PUSHB[0] 5; '
             'MIN[]; ABS[]; GC[0]; POP[];'),
            ('MPPEM/MAX(MPPEM,1)は被除数未証明',
             Z + 'MPPEM[]; MPPEM[]; PUSHB[0] 1; MAX[]; '
             'DIV[]; GC[0]; POP[];'),
            ('clamp5/[-1,1]は除数符号未証明',
             Z + 'MPPEM[]; PUSHB[0] 5; MIN[]; MPS[]; '
             'PUSHB[0] 1; NEG[]; MAX[]; PUSHB[0] 1; '
             'MIN[]; DIV[]; GC[0]; POP[];'),
            ('MAX(5-MPS,0)はMPS下界なし',
             Z + 'PUSHB[0] 5; MPS[]; SUB[]; PUSHB[0] 0; '
             'MAX[]; GC[0]; POP[];'),
    ]:
        # compiler77: 区間証明できない直接参照は計上 0 で
        # 受理されず TH109 (旧期待の変更はこの節8件と
        # Modify 1件の計9件のみ)。
        expect_codes(f"compiler77: {name} は TH109", asm,
                     ['TH109'])

    # --- 区間規則の境界 ---
    iv = fullpath.Compiler._asm_interval
    for name, got, want in [
            ('SUB 5-[0,None]', iv('SUB', (5, 5), (0, None)),
             (None, 5)),
            ('ADD [0,5]+[None,0]',
             iv('ADD', (0, 5), (None, 0)), (None, 5)),
            ('ADD [0,None]+[-5,0]',
             iv('ADD', (0, None), (-5, 0)), (-5, None)),
            ('ADD [-5,5]+[None,0]巻き戻り',
             iv('ADD', (-5, 5), (None, 0)), (None, None)),
            ('SUB [None,5]-[0,5]巻き戻り',
             iv('SUB', (None, 5), (0, 5)), (None, None)),
            ('SUB [0,5]-[0,None]',
             iv('SUB', (0, 5), (0, None)), (None, 5)),
            ('MUL [0,1]*[0,None]',
             iv('MUL', (0, 1), (0, None)), (0, None)),
            ('MUL [-1,0]*[0,None]',
             iv('MUL', (-1, 0), (0, None)), (None, 0)),
            ('MUL [2,2]*[0,None]溢れ',
             iv('MUL', (2, 2), (0, None)), (None, None)),
            ('MUL [0,None]*[0,1]',
             iv('MUL', (0, None), (0, 1)), (0, None)),
            ('DIV [0,5]/[1,None]',
             iv('DIV', (0, 5), (1, None)), (0, 320)),
            ('DIV [5,10]/[1,None]符号端',
             iv('DIV', (5, 10), (1, None)), (0, 640)),
            ('DIV [-10,-5]/[1,None]符号端',
             iv('DIV', (-10, -5), (1, None)), (-640, 0)),
            ('DIV [0,5]/[None,-1]',
             iv('DIV', (0, 5), (None, -1)), (-320, 0)),
            ('DIV [0,None]/[1,None]被除数未証明',
             iv('DIV', (0, None), (1, None)), (None, None)),
    ]:
        check(f"区間規則: {name}", got == want, f"({got})")
    # 3複写の一致 (ランダム区間、極値込み) と
    # ADD/SUB/MUL/DIV 健全性のサンプル点検。MUL/DIV は
    # 中間積が int32 内の標本だけを対象とし、丸め規約に
    # 依らないよう商の floor/ceil 両端を点検する。
    rng = random.Random(44)
    edges = [None, -2**31, -2147483647, -1000, -65, -64,
             -5, -1, 0, 1, 2, 5, 64, 127, 320, 1000,
             33554431, 2147483647]

    def rand_iv():
        a, b = rng.choice(edges), rng.choice(edges)
        if a is not None and b is not None and a > b:
            a, b = b, a
        return (a, b)

    def samples(ivv):
        lo, hi = ivv
        cand = [lo if lo is not None else -2**31,
                hi if hi is not None else 2**31 - 1,
                0, -1, 1, -2**31, 2**31 - 1, 5, -5]
        return [v for v in cand
                if (lo is None or v >= lo)
                and (hi is None or v <= hi)]

    wrap = lambda v: ((v + 2**31) % 2**32) - 2**31
    mismatch = unsound = 0
    for _ in range(4000):
        x, y = rand_iv(), rand_iv()
        for nm, opc in (('ADD', 0x60), ('SUB', 0x61),
                        ('MUL', 0x63), ('DIV', 0x62)):
            r1 = iv(nm, x, y)
            r2 = tsc._interval_fixed(opc, x, y)
            r3 = splan._ml_interval_fixed(opc, x, y)
            if not (r1 == r2 == r3):
                mismatch += 1
            lo, hi = r1
            for a in samples(x):
                for b in samples(y):
                    if nm == 'ADD':
                        vals = [wrap(a + b)]
                    elif nm == 'SUB':
                        vals = [wrap(a - b)]
                    elif nm == 'MUL':
                        if abs(a * b) > 2**31 - 1:
                            continue
                        vals = [(a * b) // 64,
                                -((-(a * b)) // 64)]
                    else:
                        if b == 0 or abs(a * 64) > 2**31 - 1:
                            continue
                        q = Fraction(a * 64, b)
                        vals = [q.numerator // q.denominator,
                                -((-q.numerator)
                                  // q.denominator)]
                    for v in vals:
                        if (lo is not None and v < lo) or \
                                (hi is not None and v > hi):
                            unsound += 1
    check("区間規則: 3複写一致4000件x4演算・健全性サンプル",
          mismatch == 0 and unsound == 0,
          f"(mismatch={mismatch}, unsound={unsound})")

    # --- raw 列 (tsc / storage_plan 複写) ---
    raw_cases = [
            ('MAX(5-MPPEM,5)-4個数1',
             bytes([0xB0, 5, 0x4B, 0x61, 0xB0, 5, 0x8B,
                    0xB0, 4, 0x61, 0x17, 0xB0, 0, 0x33]),
             False),
            ('MIN(clamp1*MPPEM,0)+1個数1',
             bytes([0x4B, 0xB0, 1, 0x8C, 0x4B, 0x63,
                    0xB0, 0, 0x8C, 0xB0, 1, 0x60, 0x17,
                    0xB0, 0, 0x33]), False),
            ('MIN(clamp5/MAX(MPPEM,1),0)+1個数1',
             bytes([0x4B, 0xB0, 5, 0x8C, 0x4B, 0xB0, 1,
                    0x8B, 0x62, 0xB0, 0, 0x8C, 0xB0, 1,
                    0x60, 0x17, 0xB0, 0, 0x33]), False),
            ('MAX(5-MPS,5)-4残FAIL',
             bytes([0xB0, 5, 0x4C, 0x61, 0xB0, 5, 0x8B,
                    0xB0, 4, 0x61, 0x17, 0xB0, 0, 0x33]),
             True),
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
        'PUSHB[0] 0; SZP2[]; PUSHW[0] 100; MPPEM[]; '
        'SUB[]; PUSHB[0] 0; MAX[]; GC[0]; POP[]; } } '
        + MALIGN + ' }', mp.ModifyConfig())
    check("Modify: MAX(100-MPPEM,0)で要求101",
          prog.max_twilight == 101, f"({prog.max_twilight})")
    # compiler77: Modify でも上界未証明の直接参照は TH109。
    try:
        srcmod.program_from_source(
            font_in,
            'glyph("H") { unsafe(AllowStackGlitch) { asm { '
            'PUSHB[0] 0; SZP2[]; PUSHW[0] 100; MPS[]; '
            'SUB[]; PUSHB[0] 0; MAX[]; GC[0]; POP[]; } } '
            + MALIGN + ' }', mp.ModifyConfig())
        code = None
    except Exception as e:  # noqa: BLE001
        code = getattr(e, 'code', None)
    check("compiler77: Modify MAX(100-MPS,0)は TH109",
          code == 'TH109', f"({code})")
    with tempfile.TemporaryDirectory() as td:
        out = str(Path(td) / 'out.ttf')
        srcmod.modify_source(
            DEJAVU, out, mp.ModifyConfig(),
            'glyph("H") { unsafe(AllowStackGlitch) { asm { '
            'PUSHB[0] 0; SZP2[]; PUSHW[0] 100; MPPEM[]; '
            'SUB[]; PUSHB[0] 0; MAX[]; GC[0]; POP[]; } } '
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
