#!/usr/bin/env python3
"""compiler45: K05 残FAIL縮小 (系統A)。

残FAIL候補「stackpeak / ws_guard / generate 補助
解析が区間を持たない保守性」を選定した。調査で
保守性どころか安全側でない既存受理が見つかった。

- kit/patched/ws_guard.py の _fold は compiler30/31
  の exact 畳み込み統一から漏れた唯一の複写で、
  非 exact MUL/DIV を切り捨て畳み込みし、ADD/SUB/
  NEG/ABS は int32 wrap なしだった。実測では
  MUL(12,12) (F26Dot6 で 2.25、VM 丸めで 2 か 3)
  をスロットとする WS[] が「既知スロット 2」と
  誤認され、E03 ガードなしで受理・生成されていた
  (生成 glyph バイト列に素の WS[] が残存し、
  ガードピークは算入済みなのにガード実物なし)。
- modify/source.py の _asm_static_th116 にも同じ
  旧式畳み込みが残り、Modify 経路の TH116 優先
  判定を誤らせ得た (区間 [2,3] のスロットは
  BaseStorage=3 なら 3 で既存範囲外なのに、
  切り捨て 2 で TH116 と誤判定し得る)。
- ws_guard / storage_plan.analyze_raw_access /
  generate._raw_may_write は区間を持たず、単点へ
  潰れる個数 (MAX(MIN(MPPEM,2),2) の SLOOP 等) で
  追跡が切れ、分類側が既知と判定した定数スロット
  をガード側が動的としてガードしていた。逆に
  個数未知の消費後は「長さ保持・値不明」追跡の
  ため、後続 CINDEX/DEPTH が消費済み要素を
  複製・計測し得た。
- modify/stackpeak.py は区間を持たず、単点個数
  SLOOP・単点デルタ件数で出口深度上限が過剰
  (単点 2 SLOOP 均衡形で exit (None,2)、真値 0)、
  単点ジャンプオフセットは警告+unbounded、単点
  fid の CALL は未知呼出扱いだった。これは Modify
  Keep+Append の既存部出口残余合成の精度に直結する。

是正は補助解析へ証明区間スタックを併走させる
形である (区間規則は fullpath / tsc / storage_plan
と同一で、複写一致を本テストで照合する)。
スロット自体は定数スタックでのみ既知とし、区間
単点スロット (クランプ単点) は compiler42 の
裁定どおり動的のままガードする。個数未知の
消費者は追跡スタックごと捨て、後続 CINDEX/DEPTH
の誤複製・誤計測を防ぐ。入口 loop・入口深度の
前提は従来どおりで、入口依存 raw は残FAILのまま。
generate._raw_may_write は入口 loop 未証明のため
未知から始め、列内 SLOOP の単点証明でのみ解決する。
stackpeak は上位要素の証明区間を持ち、条件確定
時の枝剪定・単点オフセット/fid/個数の解決・
有界区間個数の pop 区間を扱う。後方ジャンプの
増分ループで区間端が際限なく広がる場合は
widening で未証明へ倒して停止する。

生成バイト変化は、非 exact MUL/DIV スロット
WS[]/RS[] へのガード挿入 (ピークは従来から
算入済み)、単点個数・単点添字で既知化する
スロットのガード除去 (分類も既知化するため
TH116/許可と一致)、stackpeak 推定値の低下に
よる maxStackElements 合成値の変化に限る。
分類不変形は compiler40/41 のハッシュ一致で
固定する。

残FAIL: MPS/GETINFO/GC/MD/RS/RCVT 由来と
MPPEM そのものの動的点番号、暗黙極値依存端、
巻き戻り・中間積溢れ排除不能 ADD/SUB/MUL、
被除数未証明 DIV・符号未証明除数、証明できない
RP 間接参照、上界 65534 超頭打ち、単独 raw
入口依存・入口未証明経路、SROUND 下/同点
ODD・EVEN、ROUND/NROUND 個数、tz_* 最終値、
注釈なし素通り (意図的維持)、型証明不能 WS[]、
保持上限超過、maxZones 要求 0 でも 2 の過剰。
失敗は FAIL 明示・非0終了。
"""
from __future__ import annotations

import hashlib
import io
import random
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import fullpath  # noqa: E402
import generate as gen  # noqa: E402
import modify_proto as mp  # noqa: E402
import source as srcmod  # noqa: E402
import stackpeak as sp  # noqa: E402
import storage_plan as splan  # noqa: E402
import tsc  # noqa: E402
import ws_guard as wg  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
ALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid();')
MALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
          'Baseline.AlignToGrid();')
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
SHP1 = ('unsafe(AllowStackGlitch) { asm { PUSHB[0] 0; '
        'SHP[1]; } }')
WS = bytes([0x42])


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def P(v: int) -> bytes:
    return bytes([0xB0, v])


def singleton_count(n: int) -> bytes:
    # MAX(MIN(MPPEM, n), n) = n (MPPEM >= 0)
    return bytes([0x4B]) + P(n) + bytes([0x8C]) + P(n) \
        + bytes([0x8B])


def glyph_instr(r) -> bytes:
    f = TTFont(io.BytesIO(r.font_bytes))
    return f['glyf'][f.getGlyphOrder()[1]].program.getBytecode()


def main() -> int:
    # --- ws_guard._fold の exact 化 (旧複写の是正) ---
    check("fold: 非exact MUL/DIV は畳まない",
          wg._fold(0x63, [12, 12]) is None
          and wg._fold(0x62, [100, 3]) is None)
    check("fold: exact MUL は畳む",
          wg._fold(0x63, [12, 16]) == 3)
    check("fold: ADD wrap",
          wg._fold(0x60, [2**31 - 1, 1]) == -2**31)
    check("fold: NEG/ABS(-2^31) wrap",
          wg._fold(0x65, [-2**31]) == -2**31
          and wg._fold(0x64, [-2**31]) == -2**31)
    check("fold: CEILING 溢れ域は畳まない",
          wg._fold(0x67, [2**31 - 1]) is None)
    check("fold: ODD は証明済み平坦モードの非同点のみ",
          wg._fold(0x56, [100]) is None
          and wg._fold(0x56, [100], 'ROFF') == 1
          and wg._fold(0x56, [32], 'RTG') is None)

    # --- analyze_raw_access と ws_guard の一致 ---
    # (名前, code, 期待スロット, ガード有無)
    access_cases = [
        ('非exact MUL スロットは動的+ガード',
         P(12) + P(12) + bytes([0x63]) + P(99) + WS, None, True),
        ('非exact DIV スロットは動的+ガード',
         P(100) + P(3) + bytes([0x62]) + P(99) + WS, None, True),
        ('exact MUL スロットは既知+無ガード',
         P(12) + P(16) + bytes([0x63]) + P(99) + WS, 3, False),
        ('単点 SHP 後の定数スロットは既知+無ガード',
         P(7) + P(99) + singleton_count(2) + bytes([0x17])
         + P(0) + P(0) + bytes([0x33]) + WS, 7, False),
        ('単点デルタ後の定数スロットは既知+無ガード',
         P(7) + P(99) + P(0) + P(0) + singleton_count(1)
         + bytes([0x5D]) + WS, 7, False),
        ('クランプ単点スロットは動的+ガード (compiler42 裁定)',
         bytes([0x4B]) + P(7) + bytes([0x8C]) + P(7)
         + bytes([0x8B]) + P(99) + WS, None, True),
        ('ROFF 下 ODD スロットは既知+無ガード',
         bytes([0x7A]) + P(100) + bytes([0x56]) + P(99) + WS,
         1, False),
        ('SROUND 下 ODD スロットは動的+ガード (残FAIL)',
         P(64) + bytes([0x76]) + P(100) + bytes([0x56])
         + P(99) + WS, None, True),
        ('ROUND スロットは動的+ガード (残FAIL)',
         bytes([0x18]) + P(128) + bytes([0x68]) + P(99) + WS,
         None, True),
        ('MPPEM スロットは動的+ガード (残FAIL)',
         bytes([0x4B]) + P(99) + WS, None, True),
        ('動的 loop 後 CINDEX 複製は動的+ガード',
         P(7) + P(99) + bytes([0x4B, 0x17]) + P(0)
         + bytes([0x33]) + P(2) + bytes([0x25]) + P(99) + WS,
         None, True),
        ('動的 loop 後に push した定数スロットは既知',
         bytes([0x4B, 0x17]) + P(0) + bytes([0x33])
         + P(7) + P(99) + WS, 7, False),
    ]
    for name, code, want_slot, want_guard in access_cases:
        access = splan.analyze_raw_access(code)
        _out, n_ws, _n_rs = wg.rewrite_raw(code, [(1, 100)], 100)
        check(f"access/guard: {name}",
              access == [('WS', want_slot)]
              and (n_ws == 1) == want_guard,
              f"({access}, guarded={n_ws})")

    # --- Standalone 生成: 非 exact MUL スロットへガード挿入 ---
    r = fullpath.compile_source(
        'glyph("A") { unsafe(AllowStackGlitch) { asm { '
        'PUSHB[1] 12, 12; MUL[]; PUSHB[0] 99; WS[]; } } '
        + ALIGN + ' }')
    instr = glyph_instr(r) if r.font_bytes else b''
    check("Standalone: 非exact MUL スロット WS にガード挿入",
          r.codes == []
          and b'\xb1\x0c\x0c\x63\xb0\x63\x42' not in instr
          and b'\x21\x21\x01\x18\x4d' in instr,
          f"({r.codes}, asm_peak={r.resource.get('asm_peak')})")
    r = fullpath.compile_source(
        'glyph("A") { unsafe(AllowStackGlitch) { asm { '
        'MPPEM[]; PUSHB[0] 7; MIN[]; PUSHB[0] 7; MAX[]; '
        'PUSHB[0] 99; WS[]; } } ' + ALIGN + ' }')
    instr = glyph_instr(r) if r.font_bytes else b''
    check("Standalone: クランプ単点スロットはガード維持",
          r.codes == [] and b'\x21\x21\x01\x18\x4d' in instr,
          f"({r.codes})")
    r = fullpath.compile_source(
        'glyph("A") { unsafe(AllowStackGlitch) { asm { '
        'PUSHB[0] 7; PUSHB[0] 99; MPPEM[]; PUSHB[0] 2; MIN[]; '
        'PUSHB[0] 2; MAX[]; SLOOP[]; PUSHB[1] 0, 0; SHP[1]; '
        'WS[]; } } ' + ALIGN + ' }')
    check("Standalone: 単点 SHP 後のスロット7は既知分類",
          r.codes == ['TH116']
          and r.resource.get('asm_ws_dynamic') == 0
          and ('glyph', None, 7)
          in r.resource.get('asm_ws_writes', []),
          f"({r.codes}, {r.resource.get('asm_ws_writes')})")

    # --- stackpeak の区間追跡 ---
    def peak_case(name, code, want_peak, want_exit,
                  fid_peak=None, want_warn=False):
        rep = sp.analyze_stack_peak(code, fid_peak)
        check(f"stackpeak: {name}",
              rep.peak == want_peak
              and rep.regions[0].exit_depth == want_exit
              and bool(rep.warnings) == want_warn
              and not rep.unbounded,
              f"(peak={rep.peak}, "
              f"exit={rep.regions[0].exit_depth}, "
              f"warn={rep.warnings})")

    peak_case('単点2 SLOOP 均衡は exit (0,0)',
              singleton_count(2) + bytes([0x17])
              + P(0) + P(0) + bytes([0x33]), 2, (0, 0))
    peak_case('MPPEM>=0 由来の単点1個数も exit (0,0)',
              singleton_count(1) + bytes([0x17])
              + P(0) + bytes([0x33]), 2, (0, 0))
    peak_case('単点デルタ1は exit (0,0)',
              P(0) + P(0) + singleton_count(1) + bytes([0x5D]),
              4, (0, 0))
    peak_case('SLOOP 区間[1,2] は pop 区間で exit (0,1)',
              bytes([0x4B]) + P(2) + bytes([0x8C]) + P(1)
              + bytes([0x8B, 0x17]) + P(0) + P(0)
              + bytes([0x33]), 2, (0, 1))
    peak_case('デルタ区間[1,2] は exit (0,2)',
              P(0) + P(0) + P(0) + P(0)
              + bytes([0x4B]) + P(2) + bytes([0x8C]) + P(1)
              + bytes([0x8B, 0x5D]), 6, (0, 2))
    peak_case('単点ジャンプオフセットは警告なしで有界',
              P(3) + bytes([0x1C]) + P(1)
              + bytes([0x21, 0x21]), 1, (-2, -2))
    peak_case('単点 fid CALL は署名で解決',
              P(5) + bytes([0x2B]), 3, (1, 1),
              fid_peak={5: (3, 0, 1)})
    peak_case('IF 条件区間[1,2] で偽枝を剪定',
              bytes([0x4B]) + P(2) + bytes([0x8C]) + P(1)
              + bytes([0x8B, 0x58]) + P(1)
              + bytes([0x21, 0x1B]) + P(1) + P(2) + P(3)
              + bytes([0x22, 0x59]), 2, (0, 0))
    peak_case('動的個数は従来どおり保守的 (残FAIL)',
              bytes([0x4B, 0x17]) + P(0) + bytes([0x33]),
              1, (None, 1))
    peak_case('ROUND 由来個数は未解決 (残FAIL)',
              bytes([0x18]) + P(128) + bytes([0x68, 0x17])
              + P(0) + bytes([0x33]), 1, (None, 1))
    # 後方ジャンプ増分ループ: widening で停止し unbounded
    code = P(0) + bytes([0x20]) + P(1) + bytes([0x60]) \
        + bytes([0xB8]) + (-7).to_bytes(2, 'big', signed=True) \
        + bytes([0x1C])
    t0 = time.time()
    rep = sp.analyze_stack_peak(code)
    check("stackpeak: 増分ループは widening で停止",
          rep.unbounded and time.time() - t0 < 5,
          f"(unbounded={rep.unbounded}, "
          f"{time.time() - t0:.3f}s)")

    # --- source 事前検査 (TH116 優先判定) ---
    def th116(asm: str, base: int) -> bool:
        try:
            srcmod._asm_static_th116(
                f'glyph("H") {{ asm {{ {asm} }} }}', base)
            return False
        except Exception as e:  # noqa: BLE001
            return getattr(e, 'code', None) == 'TH116'

    mul_asm = 'PUSHB[1] 12, 12; MUL[]; PUSHB[0] 99; WS[];'
    check("source: MUL スロット区間[2,3] は BaseStorage=3 で"
          "TH116 にしない (3 は既存範囲外)",
          not th116(mul_asm, 3))
    check("source: MUL スロット区間全値禁止なら TH116",
          th116(mul_asm, 10))
    check("source: クランプ単点スロットは TH116 化しない"
          " (compiler42 裁定)",
          not th116('MPPEM[]; PUSHB[0] 5; MIN[]; PUSHB[0] 5; '
                    'MAX[]; PUSHB[0] 0; WS[];', 10))
    check("source: ADD wrap の負スロットは TH116",
          th116('PUSHW[0] 2147483647; PUSHB[0] 1; ADD[]; '
                'PUSHB[0] 99; WS[];', 10))
    try:
        with tempfile.TemporaryDirectory() as td:
            srcmod.modify_source(
                DEJAVU, str(Path(td) / 'o.ttf'),
                mp.ModifyConfig(),
                'glyph("H") { unsafe(AllowStackGlitch) { asm { '
                + mul_asm + ' } } ' + MALIGN + ' }')
        modify_code = None
    except Exception as e:  # noqa: BLE001
        modify_code = getattr(e, 'code', None)
    check("Modify 実経路: MUL スロット WS は TH116 維持",
          modify_code == 'TH116', f"({modify_code})")

    # --- generate._raw_may_write の単点個数解決 ---
    check("generate: 単点 SHP 越しの型付き WS を追跡",
          gen._raw_may_write(
              bytes([0xB0, 5, 0x4B]) + singleton_count(2)
              + bytes([0x17, 0xB1, 0, 0, 0x33, 0x42]))
          == (frozenset({'int'}), frozenset({5})))
    check("generate: 入口 loop 未証明の SHP は追跡不能 (残FAIL)",
          gen._raw_may_write(bytes([0xB0, 1, 0x32])) is None)
    check("generate: 動的 loop の SHP は追跡不能 (残FAIL)",
          gen._raw_may_write(
              bytes([0xB0, 5, 0x4B, 0x4B, 0x17, 0xB0, 0,
                     0x33, 0x42])) is None)

    # --- 区間規則の複写一致 (fullpath/tsc/storage_plan/
    #     ws_guard/stackpeak) ---
    rng = random.Random(45)
    edges = [None, -2**31, -2147483647, -1000, -65, -64,
             -5, -1, 0, 1, 2, 5, 64, 127, 320, 1000,
             33554431, 2147483647]

    def rand_iv():
        a, b = rng.choice(edges), rng.choice(edges)
        if a is not None and b is not None and a > b:
            a, b = b, a
        return (a, b)

    mismatch = 0
    for _ in range(2000):
        x, y = rand_iv(), rand_iv()
        for nm, opc in (('ADD', 0x60), ('SUB', 0x61),
                        ('MUL', 0x63), ('DIV', 0x62)):
            got = {
                fullpath.Compiler._asm_interval(nm, x, y),
                tsc._interval_fixed(opc, x, y),
                splan._ml_interval_fixed(opc, x, y),
                wg._interval_fixed(opc, x, y),
                sp._interval_fixed(opc, x, y),
            }
            if len(got) != 1:
                mismatch += 1
        for nm, opc in (('ODD', 0x56), ('EVEN', 0x57),
                        ('FLOOR', 0x66), ('CEILING', 0x67),
                        ('ABS', 0x64), ('NEG', 0x65)):
            got = {
                fullpath.Compiler._asm_interval(nm, x),
                tsc._interval_fixed(opc, x),
                splan._ml_interval_fixed(opc, x),
                wg._interval_fixed(opc, x),
                sp._interval_fixed(opc, x),
            }
            if len(got) != 1:
                mismatch += 1
    check("区間規則: 5複写一致2000件x10演算",
          mismatch == 0, f"(mismatch={mismatch})")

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
    r = fullpath.compile_source(
        'glyph("A") { unsafe(AllowStackGlitch) { asm { '
        'PUSHB[0] 5; GC[0]; POP[]; } } ' + ALIGN + ' }')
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
