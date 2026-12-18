#!/usr/bin/env python3
"""stackpeak.py 単体テスト。

実行: python3 test_stackpeak.py
失敗は FAIL 明示・非0終了。acceptance 見出しへは算入しない。
"""
from __future__ import annotations

import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import stackpeak as sp

RESULTS: list[tuple[str, bool, str]] = []

# opcode 定数 (テスト側で独立に固定する)
IF, ELSE, EIF = 0x58, 0x1B, 0x59
JMPR, JROT, JROF = 0x1C, 0x78, 0x79
CALL, LOOPCALL, FDEF, ENDF, IDEF = 0x2B, 0x2A, 0x2C, 0x2D, 0x89
SLOOP, DELTAP1, DELTAC1 = 0x17, 0x5D, 0x73
SHP1, SHPIX, IP, ALIGNRP, FLIPPT = 0x33, 0x38, 0x39, 0x3C, 0x80
POP, DUP, CLEAR, ADD, RS = 0x21, 0x20, 0x22, 0x60, 0x43
CINDEX, MINDEX, SWAP, ROLL = 0x25, 0x26, 0x23, 0x8A


def P(v: int) -> bytes:
    if 0 <= v <= 255:
        return bytes([0xB0, v])
    return bytes([0xB8]) + struct.pack(">h", v)


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def peak(code, fid_peak=None, **kw):
    return sp.analyze_stack_peak(code, fid_peak, **kw)


def has_warning(report, prefix):
    return any(w.startswith(prefix) for w in report.warnings)


def test_decode():
    code = bytes([0xB2, 1, 2, 3]) + bytes([0xB8]) + struct.pack(">h", -5)
    instrs, warns = sp.decode_instructions(code)
    check("decode PUSHB/PUSHW",
          [i.operands for i in instrs] == [(1, 2, 3), (-5,)]
          and not warns, f"({instrs} {warns})")
    code = bytes([0x40, 3, 7, 8, 9, 0x41, 2]) + struct.pack(">hh", 300, -1)
    instrs, warns = sp.decode_instructions(code)
    check("decode NPUSHB/NPUSHW",
          [i.operands for i in instrs] == [(7, 8, 9), (300, -1)],
          f"({instrs})")
    instrs, _ = sp.decode_instructions(bytes([0xC0 | 0x1D, 0xE0]))
    check("decode MDRP/MIRP フラグ",
          [(i.name, i.operands) for i in instrs]
          == [("MDRP", (0x1D,)), ("MIRP", (0,))], f"({instrs})")
    instrs, warns = sp.decode_instructions(bytes([0xB2, 1]))
    check("decode 切れた push は警告",
          warns and instrs[0].operands == (1,), f"({instrs} {warns})")
    check("空コード peak 0", sp.static_stack_peak(b"") == 0)
    code = bytes([0x40, 255]) + bytes(255)
    check("NPUSHB 255 peak 255", sp.static_stack_peak(code) == 255)


def test_compat_and_call():
    code = b"".join(P(1) for _ in range(300)) + bytes([CLEAR])
    r = peak(code)
    check("互換 push300+CLEAR=300", r.peak == 300
          and r.regions[0].exit_depth == (0, 0) and not r.warnings,
          f"({r.peak} {r.regions[0].exit_depth} {r.warnings})")
    code2 = P(1) + P(2) + P(7) + bytes([CALL, POP])
    check("互換 CALL 加算 (int 表) =12",
          sp.static_stack_peak(code2, {7: 10}) == 12)
    r = peak(code2, {7: 10})
    check("int 表は引数残留+警告",
          r.regions[0].exit_depth == (2, 2)
          and has_warning(r, "call_signature_unknown"),
          f"({r.regions[0].exit_depth} {r.warnings})")
    r = peak(code2, {7: (10, 2, 1)})
    check("署名付き CALL は引数消費・警告なし",
          r.peak == 12 and r.regions[0].exit_depth == (0, 0)
          and not r.warnings,
          f"({r.peak} {r.regions[0].exit_depth} {r.warnings})")
    r = peak(P(7) + bytes([CALL]), {})
    check("未知 fid は既定16+警告",
          r.peak == 16 and r.unknown_calls == (7,)
          and has_warning(r, "unknown_call_fid"),
          f"({r.peak} {r.unknown_calls} {r.warnings})")
    r = peak(P(0) + bytes([RS, CALL]), {7: (10, 0, 1)})
    check("定数でない fid は未知扱い",
          r.unknown_calls == (None,)
          and has_warning(r, "unknown_call_fid"),
          f"({r.unknown_calls} {r.warnings})")
    # LOOPCALL: arg, count, fid
    code = P(1) + P(5) + P(7) + bytes([LOOPCALL])
    r = peak(code, {7: sp.CallInfo(10, nargs=1, nresults=1)})
    check("LOOPCALL 署名付き",
          r.peak == 11 and r.regions[0].exit_depth == (1, 1)
          and not r.warnings,
          f"({r.peak} {r.regions[0].exit_depth} {r.warnings})")


def test_if_merge():
    # true 深度2 / false 深度1 で合流し、合流後に2 push。
    # 旧線形走査は EIF で IF 入口深度0へ戻すため peak 2 と過小評価する。
    code = (P(0) + bytes([RS, IF]) + P(2) + P(3) + bytes([ELSE]) + P(4)
            + bytes([EIF]) + P(5) + P(6))
    r = peak(code)
    check("IF/ELSE 合流は hull (peak4)",
          r.peak == 4 and r.regions[0].exit_depth == (3, 4)
          and not r.warnings,
          f"({r.peak} {r.regions[0].exit_depth} {r.warnings})")
    code = P(0) + bytes([RS, IF]) + P(2) + P(3) + bytes([EIF]) + P(4)
    r = peak(code)
    check("ELSE なし IF 合流",
          r.peak == 3 and r.regions[0].exit_depth == (1, 3),
          f"({r.peak} {r.regions[0].exit_depth})")
    # 定数条件で枝刈り: false 枝のみ
    code = P(0) + bytes([IF]) + b"".join(P(i) for i in range(5)) \
        + bytes([EIF]) + P(9)
    r = peak(code)
    check("定数条件 IF 枝刈り", r.peak == 1
          and r.regions[0].exit_depth == (1, 1), f"({r.peak})")
    # 入れ子 IF、両枝深度中立でない
    code = (P(0) + bytes([RS, IF]) + P(1) + bytes([IF]) + P(2) + P(3)
            + bytes([ELSE]) + P(4) + bytes([EIF]) + bytes([ELSE])
            + P(5) + bytes([EIF]))
    r = peak(code)
    check("入れ子 IF 合流",
          r.peak == 2 and r.regions[0].exit_depth == (1, 2)
          and not r.warnings,
          f"({r.peak} {r.regions[0].exit_depth} {r.warnings})")
    r = peak(bytes([ELSE]))
    check("対応なし ELSE は警告", has_warning(r, "unmatched_else"),
          f"({r.warnings})")
    r = peak(P(1) + bytes([IF, POP]))
    check("閉じていない IF は警告", has_warning(r, "unclosed_if"),
          f"({r.warnings})")


def test_jumps():
    # JMPR 前方: pc2 の JMPR から offset7 で pc9 (=末尾) へ。
    code = P(7) + bytes([JMPR]) + P(1) + P(2) + P(3)
    r = peak(code)
    check("JMPR 前方スキップ",
          r.peak == 1 and r.regions[0].exit_depth == (0, 0)
          and not r.warnings,
          f"({r.peak} {r.regions[0].exit_depth} {r.warnings})")
    # JMPR 後方・深度中立ループ (無限ループでも peak は有限)
    code = P(1) + bytes([POP]) + P(-6) + bytes([JMPR])
    r = peak(code)
    check("JMPR 後方 中立ループは有界",
          r.peak == 1 and not r.unbounded
          and r.regions[0].exit_depth is None and not r.warnings,
          f"({r.peak} {r.unbounded} {r.warnings})")
    # JMPR 後方・毎回 +1 push は unbounded
    code = P(1) + P(-5) + bytes([JMPR])
    r = peak(code)
    check("JMPR 後方 +1/回は unbounded",
          r.unbounded and r.peak is None
          and sp.static_stack_peak(code) == sp.UNBOUNDED_PEAK,
          f"({r.unbounded} {r.peak})")
    # JROF 前方・定数条件: offset は cond の下、対象は JROF pc 相対
    code = P(5) + P(0) + bytes([JROF]) + P(1) + P(2)
    r = peak(code)
    check("JROF 前方 定数条件",
          r.peak == 2 and r.regions[0].exit_depth == (0, 0),
          f"({r.peak} {r.regions[0].exit_depth})")
    # JROT 前方・不明条件: 両経路を見る
    code = P(5) + P(0) + bytes([RS, JROT]) + P(1) + P(2)
    r = peak(code)
    check("JROT 不明条件は両経路",
          r.peak == 2 and r.regions[0].exit_depth == (0, 2)
          and not r.warnings,
          f"({r.peak} {r.regions[0].exit_depth} {r.warnings})")
    # 定数畳み込みでオフセット解決: 3+4=7, JMPR pc5 -> pc12 の P(9)
    code = P(3) + P(4) + bytes([ADD, JMPR]) + P(1) + P(2) + P(3) + P(9)
    r = peak(code)
    check("ADD 畳み込みオフセット",
          r.peak == 2 and r.regions[0].exit_depth == (1, 1)
          and not r.warnings,
          f"({r.peak} {r.regions[0].exit_depth} {r.warnings})")
    # while ループ: 条件不明・本体中立
    # L: P(off_exit) P(0) RS JROF P(1) POP P(off_L) JMPR exit: P(9)
    # pc: 0:P(2) 2:P(2) 4:RS 5:JROF 6:P(2) 8:POP 9:PUSHW(3) 12:JMPR
    #     13:P(9)  off_exit=13-5=8, off_L=0-12=-12
    code = (P(8) + P(0) + bytes([RS, JROF]) + P(1) + bytes([POP])
            + P(-12) + bytes([JMPR]) + P(9))
    r = peak(code)
    check("while ループ 中立本体は有界",
          r.peak == 2 and not r.unbounded
          and r.regions[0].exit_depth == (1, 1) and not r.warnings,
          f"({r.peak} {r.regions[0].exit_depth} {r.warnings})")
    # while ループ本体が +1/回
    code = (P(7) + P(0) + bytes([RS, JROF]) + P(1)
            + P(-11) + bytes([JMPR]) + P(9))
    r = peak(code)
    check("while ループ +1/回は unbounded", r.unbounded,
          f"({r.unbounded} {r.peak})")
    # 不明オフセット
    code = P(0) + bytes([RS, JMPR])
    r = peak(code)
    check("不明オフセットは全命令辺+警告",
          r.peak == 1 and has_warning(r, "unknown_jump_offset"),
          f"({r.peak} {r.warnings})")
    # 境界でない対象: JMPR pc2 -> pc4 (PUSHW のオペランド内)
    code = P(2) + bytes([JMPR]) + P(300)
    r = peak(code)
    check("境界でないジャンプ対象は警告",
          has_warning(r, "jump_not_on_boundary"), f"({r.warnings})")
    # 範囲外対象
    code = P(100) + bytes([JMPR])
    r = peak(code)
    check("範囲外ジャンプは警告",
          has_warning(r, "jump_out_of_range"), f"({r.warnings})")


def test_loop_instructions():
    # DELTAP/DELTAC は loop でなく頂上の件数 k で 2k+1 個 pop する
    code = b"".join(P(i) for i in range(6)) + P(3) + bytes([DELTAP1])
    r = peak(code)
    check("DELTAP 件数3で7 pop",
          r.peak == 7 and r.regions[0].exit_depth == (0, 0),
          f"({r.peak} {r.regions[0].exit_depth})")
    code = b"".join(P(i) for i in range(4)) + P(2) + bytes([DELTAC1])
    r = peak(code)
    check("DELTAC 件数2で5 pop",
          r.peak == 5 and r.regions[0].exit_depth == (0, 0),
          f"({r.peak} {r.regions[0].exit_depth})")
    for name, op, npush in (("SHP", SHP1, 3), ("IP", IP, 3),
                            ("ALIGNRP", ALIGNRP, 3),
                            ("FLIPPT", FLIPPT, 3), ("SHPIX", SHPIX, 4)):
        code = P(3) + bytes([SLOOP]) \
            + b"".join(P(i) for i in range(npush)) + bytes([op])
        r = peak(code)
        check(f"SLOOP+{name}",
              r.peak == npush and r.regions[0].exit_depth == (0, 0),
              f"({r.peak} {r.regions[0].exit_depth})")
    # loop は使用後 1 に戻る
    code = (P(3) + bytes([SLOOP]) + P(1) + P(2) + P(3) + bytes([SHP1])
            + P(4) + bytes([SHP1]))
    r = peak(code)
    check("loop 使用後リセット",
          r.peak == 3 and r.regions[0].exit_depth == (0, 0),
          f"({r.peak} {r.regions[0].exit_depth})")
    # 不明 SLOOP: pop 下限0で上限側は保守的、下限は -inf
    code = P(0) + bytes([RS, SLOOP]) + P(1) + P(2) + bytes([SHP1]) + P(3)
    r = peak(code)
    check("不明 SLOOP は保守的区間",
          r.peak == 3 and r.regions[0].exit_depth == (None, 3),
          f"({r.peak} {r.regions[0].exit_depth})")
    # 分岐で loop 数が割れる合流: loop 区間 [1,3], SHP pop [1,3]
    code = (P(0) + bytes([RS, IF]) + P(3) + bytes([ELSE]) + P(1)
            + bytes([EIF, SLOOP]) + b"".join(P(i) for i in range(6))
            + bytes([SHP1]) + P(9))
    r = peak(code)
    check("SLOOP 分岐合流区間",
          r.peak == 6 and r.regions[0].exit_depth == (4, 6),
          f"({r.peak} {r.regions[0].exit_depth} {r.warnings})")


def test_fdef():
    code = P(7) + bytes([FDEF]) + P(1) + P(2) + P(3) + bytes([ENDF]) + P(4)
    r = peak(code)
    top, body = r.regions
    check("FDEF 本体分離",
          top.kind == "top" and top.peak == 1
          and top.exit_depth == (1, 1)
          and body.kind == "fdef" and body.fid == 7 and body.peak == 3
          and r.peak == 3 and not r.warnings,
          f"({r.regions} {r.warnings})")
    code = P(7) + bytes([FDEF, POP, POP]) + P(1) + bytes([ENDF])
    r = peak(code)
    body = r.regions[1]
    check("FDEF 本体 引数消費は負深度",
          body.peak == 0 and body.min_depth == -2
          and body.exit_depth == (-1, -1),
          f"({body})")
    code = (P(7) + bytes([FDEF]) + P(8) + bytes([FDEF]) + P(1) + P(2)
            + bytes([ENDF, ENDF]))
    r = peak(code)
    check("入れ子 FDEF 分離",
          [x.fid for x in r.regions] == [None, 7, 8] and r.peak == 2,
          f"({r.regions})")
    r = peak(P(7) + bytes([FDEF]) + P(1))
    check("閉じていない FDEF は警告",
          has_warning(r, "unclosed_fdef"), f"({r.warnings})")
    r = peak(bytes([ENDF]))
    check("浮いた ENDF は警告", has_warning(r, "stray_endf"),
          f"({r.warnings})")
    # 本体 CLEAR: 入口深度不明のため相対深度 (-inf, 0]
    code = P(7) + bytes([FDEF]) + P(1) + P(2) + bytes([CLEAR]) + P(3) \
        + bytes([ENDF])
    r = peak(code)
    body = r.regions[1]
    check("FDEF 本体 CLEAR",
          body.peak == 2 and body.exit_depth == (None, 1),
          f"({body})")
    # 領域を跨ぐジャンプ: top から本体 pc6 へ
    code = P(4) + bytes([JMPR]) + P(7) + bytes([FDEF]) + P(1) \
        + bytes([ENDF])
    r = peak(code)
    check("領域跨ぎジャンプは警告",
          has_warning(r, "cross_region_jump"), f"({r.warnings})")
    # IDEF 定義 opcode の使用
    code = P(0x28) + bytes([IDEF]) + P(1) + bytes([POP, ENDF, 0x28])
    r = peak(code)
    check("IDEF opcode は不明効果+警告",
          r.peak == 16
          and has_warning(r, "idef_opcode_effect_unknown")
          and r.unknown_opcodes == (),
          f"({r.peak} {r.warnings} {r.unknown_opcodes})")


def test_unknown_and_misc():
    code = P(1) + bytes([0x28]) + P(2)
    r = peak(code)
    check("未知命令は 1 push 保守+警告",
          r.peak == 3 and r.unknown_opcodes == (0x28,)
          and has_warning(r, "unknown_opcode"),
          f"({r.peak} {r.unknown_opcodes} {r.warnings})")
    r = peak(bytes([0x91]))                     # GETVARIATION
    check("GETVARIATION は警告付き保守",
          r.peak == 16 and has_warning(r, "getvariation"),
          f"({r.peak} {r.warnings})")
    # MINDEX net -1 / CINDEX net 0
    code = P(10) + P(20) + P(2) + bytes([MINDEX])
    r = peak(code)
    check("MINDEX net -1",
          r.peak == 3 and r.regions[0].exit_depth == (2, 2),
          f"({r.peak} {r.regions[0].exit_depth})")
    code = P(10) + P(20) + P(2) + bytes([CINDEX, ADD])
    r = peak(code)
    check("CINDEX net 0",
          r.peak == 3 and r.regions[0].exit_depth == (2, 2),
          f"({r.peak} {r.regions[0].exit_depth})")
    code = P(1) + P(2) + bytes([SWAP, POP, POP]) \
        + P(1) + P(2) + P(3) + bytes([ROLL, POP, POP, POP]) \
        + P(5) + bytes([DUP, POP, POP])
    r = peak(code)
    check("SWAP/ROLL/DUP 深度",
          r.peak == 3 and r.regions[0].exit_depth == (0, 0)
          and not r.warnings,
          f"({r.peak} {r.regions[0].exit_depth} {r.warnings})")
    # tsc 除算パターン: A B DUP IF fid CALL ELSE POP POP 0 EIF
    code = (P(10) + P(2) + bytes([DUP, IF]) + P(7) + bytes([CALL])
            + bytes([ELSE, POP, POP]) + P(0) + bytes([EIF]))
    r = peak(code, {7: (6, 2, 1)})
    check("除算パターン IF/CALL/ELSE 合流",
          r.peak == 8 and r.regions[0].exit_depth == (1, 1)
          and not r.warnings,
          f"({r.peak} {r.regions[0].exit_depth} {r.warnings})")
    # 同パターンを while ループ内で繰り返しても有界
    body = code + bytes([POP])
    # L: P(off_exit) P(0) RS JROF body P(off_L) JMPR exit:
    head_len = 2 + 2 + 1 + 1
    tail_len = 3 + 1                      # PUSHW(off_L) + JMPR
    off_exit = (head_len + len(body) + tail_len) - 5
    off_l = -(head_len + len(body) + tail_len) + 0
    # JMPR pc = head+body+3, target 0
    off_l = -(head_len + len(body) + 3)
    code2 = P(off_exit) + P(0) + bytes([RS, JROF]) + body \
        + P(off_l) + bytes([JMPR])
    r = peak(code2, {7: (6, 2, 1)})
    check("ループ内 CALL (署名付き) は有界",
          not r.unbounded and r.peak == 8 and not r.warnings,
          f"({r.peak} {r.unbounded} {r.warnings})")


def main():
    test_decode()
    test_compat_and_call()
    test_if_merge()
    test_jumps()
    test_loop_instructions()
    test_fdef()
    test_unknown_and_misc()
    failed = [x for x in RESULTS if not x[1]]
    print(f"\n{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
