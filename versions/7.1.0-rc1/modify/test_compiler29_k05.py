#!/usr/bin/env python3
"""compiler29: MayLeak 表欠落の是正 (系統A)。

compiler28 で記録のみとした MayLeak 表の欠落を是正した。

- 固定効果: SHC/SHZ (0x34-0x37、輪郭/ゾーン番号1個の固定
  (1,0)) と S45ROUND (0x77、(1,0)) が tsc._RAW_FIXED /
  storage_plan._MAY_LEAK_FIXED に無く、均衡な列でも
  MayLeakAsm 扱いだった。fullpath 側はさらに S45ROUND の
  ニモニック自体が無く TH001、BYTE 0x77 は復号不能で
  TH115、SHC/SHZ は loop 個数 pop として解析していたため、
  SLOOP 2 の下でリークする形 (実スタック純増 +1) を受理し
  均衡形を TH115 にする安全側でない食い違いがあった。
- loop/デルタ系: 同一 raw 列内で定数確定する個数
  (定数 SLOOP k>=1 の後の SHP/SHPIX/IP/ALIGNRP/FLIPPT、
  定数 n>=0 の DELTAP/DELTAC) は解決する。入口 loop は
  未知とする (先行 raw ブロックや生成列が任意の値を
  残し得るため) ので、SLOOP 無しの loop 消費・動的個数・
  範囲外・深度不足は従来どおり MayLeakAsm。
- CINDEX/MINDEX: 定数・範囲内添字の場合だけ自己完結とし、
  動的・範囲外添字は呼出元スタックを読み/動かし得るため
  MayLeakAsm とした (仕様 E09 の動的添字規則と整合。
  従来は均衡な動的 MINDEX 列が非 MayLeak だった)。

生成バイト: 分類が変わる形 (SHC/SHZ/S45ROUND/定数 loop/
定数デルタの均衡 raw 関数を二項右辺で呼ぶ形) では
オペランド保護列が外れて payload が変わるのが是正その
ものである。動的 MINDEX 形は逆に保護列が入って変わる。
分類不変形 (CLEAR、SLOOP 無し SHPIX、均衡 PUSH/POP) は
是正前 payload ハッシュと一致する (実測)。

残FAIL (本テストでは固定しない): tz_* と注釈なし素通りは
現裁定どおり FAIL 維持。入口 loop に依存する形・動的
個数の loop/デルタ・MUL/DIV 由来の個数 (F26Dot6 丸めが
実装依存のため畳み込まない) は保守的 MayLeak のまま。
失敗は FAIL 明示・非0終了。
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import generate as gen            # noqa: E402
import modify_proto as mp         # noqa: E402
import stackpeak                  # noqa: E402
import storage_plan as splan      # noqa: E402
import tsc                        # noqa: E402
import ws_guard                   # noqa: E402
import fullpath                   # noqa: E402
import test_compiler26_k05 as t26  # noqa: E402

FONT = t26.FONT
RESULTS: list[tuple[str, bool, str]] = []
OPS = [("align", ("stem", "Leftmost")),
       ("align", ("edge", "Baseline"))]


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


# 均衡・自己完結で MayLeak でない列。
NON_LEAK = {
    'SHC0': bytes([0xB0, 0, 0x34]),
    'SHC1': bytes([0xB0, 0, 0x35]),
    'SHZ0': bytes([0xB0, 0, 0x36]),
    'SHZ1': bytes([0xB0, 0, 0x37]),
    'S45ROUND': bytes([0xB0, 32, 0x77]),
    'SLOOP_SHP': bytes([0xB0, 2, 0x17, 0xB1, 0, 1, 0x33]),
    'SLOOP_SHPIX': bytes([0xB0, 2, 0x17, 0xB2, 0, 1, 64, 0x38]),
    'SLOOP_IP': bytes([0xB0, 1, 0x17, 0xB0, 0, 0x39]),
    'SLOOP_ALIGNRP': bytes([0xB0, 1, 0x17, 0xB0, 0, 0x3C]),
    'SLOOP_FLIPPT': bytes([0xB0, 2, 0x17, 0xB1, 0, 1, 0x80]),
    # SHC は loop を消費しない: SLOOP 2 の後も SHP は2個 pop。
    'SHC_keeps_loop': bytes([0xB0, 2, 0x17, 0xB0, 0, 0x34,
                             0xB1, 0, 1, 0x33]),
    # loop 消費後は loop=1 が確定する。
    'loop_reset_1': bytes([0xB0, 2, 0x17, 0xB1, 0, 1, 0x33,
                           0xB0, 0, 0x33]),
    'DELTAP_const': bytes([0xB1, 9, 0, 0xB0, 1, 0x5D]),
    'DELTAC_zero': bytes([0xB0, 0, 0x73]),
    # 個数の定数畳み込み (ADD) と分岐合流 (両枝同じ loop)。
    'SLOOP_add_fold': bytes([0xB1, 1, 1, 0x60, 0x17,
                             0xB1, 0, 1, 0x33]),
    'SLOOP_branch_merge': bytes([0xB0, 1, 0x58, 0xB0, 2, 0x17,
                                 0x1B, 0xB0, 2, 0x17, 0x59,
                                 0xB1, 0, 1, 0x33]),
    'CINDEX_in_range': bytes([0xB1, 7, 1, 0x25, 0x21, 0x21]),
    'MINDEX_in_range': bytes([0xB1, 7, 8, 0xB0, 2, 0x26,
                              0x21, 0x21]),
    'bal_pushpop': bytes([0xB0, 1, 0x21]),
}

# MayLeak のままの列 (保守的近似・安全側)。
LEAK = {
    'CLEAR': bytes([0x22]),
    # 入口 loop 未知: SLOOP 無しの loop 消費は解決しない。
    'SHPIX_no_sloop': bytes([0xB1, 3, 64, 0x38]),
    'SHP_no_sloop': bytes([0xB0, 0, 0x33]),
    'SLOOP_dynamic': bytes([0x4B, 0x17, 0xB0, 0, 0x33]),
    'SLOOP_zero': bytes([0xB0, 0, 0x17, 0x33]),
    'SLOOP_negative': bytes([0xB8, 0xFF, 0xFF, 0x17, 0x33]),
    'SLOOP_depth_short': bytes([0xB0, 2, 0x17, 0xB0, 0, 0x33]),
    # 片枝だけの SLOOP は合流後 loop 未知。
    'SLOOP_one_branch': bytes([0xB0, 1, 0x58, 0xB0, 2, 0x17,
                               0x59, 0xB1, 0, 1, 0x33]),
    # MUL/DIV 由来の個数は畳み込まない (丸め実装依存)。
    'SLOOP_div_fold': bytes([0xB1, 128, 64, 0x62, 0x17,
                             0xB1, 0, 1, 0x33]),
    'DELTA_dynamic': bytes([0x4B, 0x5D]),
    'DELTA_negative': bytes([0xB8, 0xFF, 0xFF, 0x5D]),
    'DELTA_depth_short': bytes([0xB0, 9, 0xB0, 1, 0x5D]),
    'CINDEX_dynamic': bytes([0x4B, 0x4B, 0xB0, 1, 0x88, 0x25,
                             0x21, 0x21]),
    'MINDEX_dynamic': bytes([0x4B, 0x4B, 0xB0, 1, 0x88, 0x26,
                             0x21, 0x21]),
    'MINDEX_oob': bytes([0xB1, 0, 5, 0x26, 0x21, 0x21]),
    'SHC_leak': bytes([0xB1, 0, 1, 0x34]),
    'S45_leak': bytes([0xB1, 32, 0x77]),
    'reserved_7B': bytes([0xB0, 1, 0x7B, 0x21]),
    'truncated_push': bytes([0xB1, 1]),
    'branch_mismatch': bytes([0xB0, 1, 0x58, 0xB0, 2, 0x59]),
}

# 二項右辺で raw 関数を呼ぶ形の payload ハッシュ (是正後)。
# SHC/SHZ/S45/SLOOP_SHP/DELTAP は保護列が外れて是正前と
# 変化、MINDEX_dyn は保護列が入って変化、CLEAR/
# SHPIX_nosloop/bal は是正前と同値 (分類不変)。
PAYLOAD = {
    'SHC': (NON_LEAK['SHC0'],
            'ce73cccd05b4a7684218343a969641be92d4c1b3e963c7f'
            '120e656dd2478e0c3'),
    'SHZ': (NON_LEAK['SHZ1'],
            '1776a358461c79e1b01ebf7a4b49dcc90f924ef22d2f2ce'
            '878c1134be3c135a0'),
    'S45': (NON_LEAK['S45ROUND'],
            'cc5796719f54e3cae29034a8fdcc52a75fa941448a9b78a'
            '175da686e2da1d940'),
    'SLOOP_SHP': (NON_LEAK['SLOOP_SHP'],
                  '1d96be848ab3adde091d4c57ce9fa4016afa4b35a20'
                  'dfaf27471d8fa0026b0cc'),
    'DELTAP': (NON_LEAK['DELTAP_const'],
               '0028cff35822086b764c2411568428d63a8f560834a20'
               '9f54eeba1b80dc31539'),
    'MINDEX_dyn': (LEAK['MINDEX_dynamic'],
                   'be3934c417cda92def4e593b37e7af847d63a5706f9'
                   'a982df1db07e6801651ef'),
    'CLEAR': (LEAK['CLEAR'],
              '466787481957df27ae4d1007dd6e57a4c00100f167380'
              'ddef08f8d3ffe14fb50'),
    'SHPIX_nosloop': (LEAK['SHPIX_no_sloop'],
                      '2c68e4d53a759cafb08787ac2edf7914884ad1c72'
                      'dd2d4ea097cd80c38d78fb5'),
    'bal': (NON_LEAK['bal_pushpop'],
            '2428a9df59e722a4757bfc18f2d300a88f94b1c58b33ada'
            '41ad64549346ef948'),
}


def prog(raw):
    return gen.Program(
        functions={"cf": {"params": ["a"],
                          "body": [("raw", raw),
                                   ("return", ("lit", 128))]}},
        glyphs=[gen.GlyphProgram(
            0x48, ops=list(OPS),
            scalar_stmts=[("decl", "y",
                           ("bin", "+", ("lit", 64),
                            ("call", "cf", [("lit", 1)])))])])


def main() -> int:
    # --- 表の同期と値 ---
    check("MayLeak表: tsc/storage_plan 同一・176件",
          tsc._RAW_FIXED == splan._MAY_LEAK_FIXED
          and len(tsc._RAW_FIXED) == 176)
    check("MayLeak表: SHC/SHZ/S45ROUND は固定 (1,0)",
          all(tsc._RAW_FIXED[op] == (1, 0)
              for op in (0x34, 0x35, 0x36, 0x37, 0x77)))
    tables = {
        'sp_RAW': splan._RAW_EFFECT,
        'sp_MAYLEAK': splan._MAY_LEAK_FIXED,
        'ws_guard': ws_guard._EFFECT,
        'gen_RAW_FIXED': gen._RAW_FIXED_EFFECT,
        'stackpeak': stackpeak._EFFECT,
        'tsc': tsc._RAW_FIXED,
    }
    mismatches = [op for op in range(256)
                  if len({t[op] for t in tables.values()
                          if op in t}) > 1]
    check("全表横断: 固定効果の値食い違い0件",
          mismatches == [], f"({mismatches})")
    comp = fullpath.Compiler
    check("fullpath: S45ROUND ニモニック/効果/BYTE復号",
          comp._ASM_OPS.get('S45ROUND') == 0x77
          and comp._ASM_EFFECT.get('S45ROUND') == (1, 0)
          and comp._BYTE_EXTRA.get(0x77) == 'S45ROUND')
    check("fullpath: SHC/SHZ は固定 (1,0)",
          comp._ASM_EFFECT.get('SHC') == (1, 0)
          and comp._ASM_EFFECT.get('SHZ') == (1, 0))

    # --- raw 分類 (tsc / storage_plan 両方) ---
    for name, raw in NON_LEAK.items():
        check(f"非MayLeak: {name}",
              not tsc.raw_may_leak(raw)
              and not splan._raw_may_leak(raw))
    for name, raw in LEAK.items():
        check(f"MayLeak維持: {name}",
              tsc.raw_may_leak(raw)
              and splan._raw_may_leak(raw))
    check("may_leak_fns: SHC関数は対象外・CLEAR関数は対象",
          tsc.may_leak_fns({'f': {'body': [('raw',
                                            NON_LEAK['SHC0'])]}})
          == frozenset()
          and tsc.may_leak_fns({'f': {'body': [('raw',
                                                LEAK['CLEAR'])]}})
          == frozenset({'f'}))

    # --- 生成バイト (変化形と不変形) ---
    for name, (raw, digest) in PAYLOAD.items():
        try:
            payload = gen.generate_payload(
                FONT, mp.ModifyConfig(), prog(raw)).payload
            got = hashlib.sha256(
                repr(payload).encode()).hexdigest()
            check(f"payload: {name}", got == digest,
                  f"({got[:12]}…)")
        except Exception as e:  # noqa: BLE001
            check(f"payload: {name}", False,
                  f"(例外 {type(e).__name__}: {e})")

    # --- ソース経路 asm 解析 (fullpath E09) ---
    align = ('VerticalPair.Leftmost.AlignToGrid(); '
             'HorizontalBar.Middle.AlignToGrid();')

    def codes(asm):
        r = fullpath.compile_source(
            'glyph("A") { unsafe(AllowStackGlitch) '
            f'{{ asm {{ {asm} }} }} {align} }}')
        return r.codes

    for name, asm, want in [
            ('S45ROUND名', 'PUSHB[0] 32; S45ROUND[];', []),
            ('S45ROUND BYTE', 'BYTE 0xB0, 32, 0x77;', []),
            ('SHC SLOOP2均衡',
             'PUSHB[0] 2; SLOOP[]; PUSHB[0] 0; SHC[0]; '
             'PUSHB[1] 0, 1; SHP[1];', []),
            ('SHC SLOOP2リーク',
             'PUSHB[0] 2; SLOOP[]; PUSHB[1] 0, 1; SHC[0];',
             ['TH115']),
            ('SHZ SLOOP2リーク',
             'PUSHB[0] 2; SLOOP[]; PUSHB[1] 0, 1; SHZ[0];',
             ['TH115']),
            ('SHC BYTEリーク',
             'BYTE 0xB0, 2, 0x17, 0xB1, 0, 1, 0x34;',
             ['TH115'])]:
        check(f"ソースasm: {name}", codes(asm) == want,
              f"({codes(asm)})")

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
