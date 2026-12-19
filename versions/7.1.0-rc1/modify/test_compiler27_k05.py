#!/usr/bin/env python3
"""compiler27: K05 残FAIL縮小 (GETINFO 計画表是正と型証明拡大)。

compiler26 残FAIL「GETINFO 由来 WS[]」の原因は、計画段
(storage_plan._RAW_EFFECT) と生成時ガード (ws_guard._EFFECT) の
固定効果表が GETINFO を VM 意味論 (1 pop/1 push) と食い違う
(0 pop/1 push) としていたことである。是正前は次の両方が起きた。

- 正当形 PUSHW 153; PUSHB 1; GETINFO; WS[] が「WS[] スロット 1」
  として TH116 になる (誤拒否)。
- PUSHB 5; PUSHW 153; PUSHB 1; GETINFO; POP; WS[] は実スタック
  では既存スロット 5 への書込みだが、追跡上は許可スロット 153
  への既知書込みと判定され、ガードなしで受理される (E03 迂回)。

本弾で両表を (1, 1) へ是正し (_MAY_LEAK_FIXED・
generate._RAW_FIXED_EFFECT・stackpeak・tsc・fullpath の既存値と
一致)、_raw_may_write へ GETINFO = int を加える。スロット論理
同一性は従来どおり決め付けず may-write 弱化のままである。

生成バイト不変の範囲: GETINFO を含まない形と、是正前後で
スロット分類が変わらない GETINFO 形 (WS 無し、POP 後既知
スロット書込み、動的スロット書込み、動的 CINDEX/MINDEX の
添字源、GPV 形) は是正前 payload ハッシュと一致する。
分類が変わる GETINFO 形は、誤 TH116 だった正当形が受理され
(新規受理ハッシュを固定)、無ガード受理されていた既存
スロット書込みが TH116 になる。これは是正そのものである。

残FAIL (意図的受理・本テストで固定): GPV/GFV 由来、定数値
WS[] (動的スロットでも)、未知 RS[] 由来。tz_* と注釈なし
素通りは compiler26 の裁定どおり変更しない (同テストで固定)。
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
import storage_plan as splan      # noqa: E402
import ws_guard                   # noqa: E402
# compiler26 テストの足場 (プログラム形・受理ガード) を再利用する。
import test_compiler26_k05 as t26  # noqa: E402

FONT = t26.FONT
RESULTS: list[tuple[str, bool, str]] = []

WS_GETINFO = t26.WS_GETINFO
# 実スタックでは既存スロット5への書込み (是正前は無ガード受理)。
WS_BYPASS = ('raw', bytes([0xB0, 5, 0xB8, 0, 153, 0xB0, 1,
                           0x88, 0x21, 0x42]))
WS_DYN = ('raw', bytes([0x4B, 0xB0, 1, 0x88, 0x42]))
WS_ARITH = ('raw', bytes([0xB8, 0, 153, 0xB0, 1, 0x88,
                          0xB0, 2, 0x60, 0x42]))
WS_MERGE = ('raw', bytes([0xB8, 0, 153, 0xB0, 1, 0x58,
                          0xB0, 1, 0x88, 0x1B, 0xB0, 0,
                          0x45, 0x59, 0x42]))
WS_RS_CHAIN = ('raw', bytes([0xB8, 0, 159, 0xB0, 1, 0x88, 0x42,
                             0xB8, 0, 153, 0xB8, 0, 159,
                             0x43, 0x42]))
# 是正前後で分類不変の GETINFO 形 (バイト不変の対象)。
GETINFO_NOWS = ('raw', bytes([0xB0, 1, 0x88, 0x21]))
WS_SAME = ('raw', bytes([0xB0, 1, 0x88, 0x21, 0xB8, 0, 153,
                         0xB0, 9, 0x42]))
WS_DYN2 = ('raw', bytes([0xB0, 1, 0x88, 0x4B, 0x42]))
WS_DYN_CONST = ('raw', bytes([0xB0, 1, 0x88, 0xB0, 9, 0x42]))
WS_RS_GET = ('raw', bytes([0xB8, 0, 153, 0xB0, 1, 0x88,
                           0x43, 0x42]))

# 是正前 (compiler27 開始時点) の payload ハッシュ。
BASELINE = {
    'nows_fu': '3e73e8a8c255a0e2ce9e0f833a9bbc02b2ec12c9e2138'
               '099b4ddc7614b0d83d4',
    'same_fu': 'd3d50768e602539ad5dfff9853707ca5ce37f199dd7bc'
               'f376083ffbeb6c21a74',
    'dyn2_fu': 'e8f8ab7ded58ccdab36e356261217e18298a0e44fc93c'
               '0c316b3001571aa7d6f',
    'dyn_const_fr': 'd5abd21b655453967b134686cbae07d73c88afd3'
                    '16271ea1ce63e9438fc4ff56',
    'cindex_fu': t26.BASELINE['cindex_fu'],
    'mindex_fu': t26.BASELINE['mindex_fu'],
    'gpv_fr': t26.BASELINE['gpv_fr'],
    'gc_px': t26.BASELINE['gc_px'],
}
# 是正で新規受理された形のハッシュ (是正前は TH116)。
NEW_ACCEPT = {
    'getinfo_fu': '1cbf5bcdf0bfa5786ad988d0a460fc9e104649c4d3'
                  'cfe0bfecc9cb90b1ea76dc',
    'dyn_fu': '25551fb0256b9ca2d695fe51a9d05fe7d9391816a5e6c3'
              '38b28902b060733cfe',
    'arith_fu': '72f9e93d0fd06ad31d361e882b292fb457dece5abeb0'
                'c050cc2cbc16bb89fa01',
    'merge_fu': 'eb926844bcf397c3e2314731be178a4e2b354053d3ed'
                'ab3455550977114c7afe',
    'rs_chain_fu': '3080a2fe56e5b67f1b816af767124fc2c791b1087'
                   'fcd3ad567f642011c9d07d7',
}


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def expect_error(name: str, code: str, prog) -> None:
    try:
        gen.generate_payload(FONT, mp.ModifyConfig(), prog)
    except mp.ModifyError as e:
        check(name, e.code == code, f"({e.code}: {e.message})")
    except Exception as e:  # noqa: BLE001
        check(name, False, f"(想定外例外 {type(e).__name__}: {e})")
    else:
        check(name, False, "(エラーにならなかった)")


def expect_ok_hash(name: str, prog, digest: str) -> None:
    try:
        payload = gen.generate_payload(FONT, mp.ModifyConfig(),
                                       prog).payload
    except Exception as e:  # noqa: BLE001
        check(name, False, f"(例外 {type(e).__name__}: {e})")
        return
    got = hashlib.sha256(repr(payload).encode()).hexdigest()
    check(name, got == digest, f"({got[:12]}…)")


def main() -> int:
    may = gen._raw_may_write
    cond = t26.cond_use

    # --- 効果表の是正と解析 ---
    check("効果表: GETINFO は全表 (1, 1) で一致",
          splan._RAW_EFFECT[0x88] == (1, 1)
          and ws_guard._EFFECT[0x88] == (1, 1)
          and splan._MAY_LEAK_FIXED[0x88] == (1, 1)
          and gen._RAW_FIXED_EFFECT[0x88] == (1, 1))
    check("解析: GETINFO 由来は int、スロット153を正しく識別",
          may(WS_GETINFO[1]) == (frozenset({'int'}),
                                 frozenset({153}))
          and splan.analyze_raw_access(WS_GETINFO[1])
          == [('WS', 153)]
          and ws_guard.rewrite_raw(WS_GETINFO[1],
                                   [(153, 154)], 200)
          == (WS_GETINFO[1], 0, 0))
    check("解析: 動的・算術・合流・RS連鎖の GETINFO 由来",
          may(WS_DYN[1]) == (frozenset({'int'}),
                             frozenset({None}))
          and splan.analyze_raw_access(WS_DYN[1])
          == [('WS', None)]
          and may(WS_ARITH[1]) == (frozenset({'int'}),
                                   frozenset({153}))
          and may(WS_MERGE[1]) == (frozenset({'int', 'px'}),
                                   frozenset({153}))
          and may(WS_RS_CHAIN[1]) == (frozenset({'int'}),
                                      frozenset({153, 159})))
    check("解析: 迂回形は既存スロット5と識別、残FAIL形は対象外",
          splan.analyze_raw_access(WS_BYPASS[1]) == [('WS', 5)]
          and may(t26.WS_GPV[1]) is None
          and may(WS_DYN_CONST[1]) is None
          and may(WS_RS_GET[1]) is None)

    # --- 条件付き最終値として残る形 (旧残FAIL形) ---
    expect_error("条件GETINFO最終値: g frames", "TH104",
                 cond(WS_GETINFO, t26.USE_FR))
    expect_ok_hash("条件GETINFOガード (新規受理): g funits",
                   cond(WS_GETINFO, t26.USE_FU),
                   NEW_ACCEPT['getinfo_fu'])
    expect_error("条件GETINFO動的最終値: g frames", "TH104",
                 cond(WS_DYN, t26.USE_FR))
    expect_ok_hash("条件GETINFO動的ガード (新規受理): g funits",
                   cond(WS_DYN, t26.USE_FU), NEW_ACCEPT['dyn_fu'])
    expect_error("条件GETINFO算術最終値: g frames", "TH104",
                 cond(WS_ARITH, t26.USE_FR))
    expect_ok_hash("条件GETINFO算術ガード (新規受理): g funits",
                   cond(WS_ARITH, t26.USE_FU),
                   NEW_ACCEPT['arith_fu'])
    expect_error("条件GETINFO合流最終値: int/px・g frames",
                 "TH104", cond(WS_MERGE, t26.USE_FR))
    expect_ok_hash("条件GETINFO合流ガード (新規受理): g funits",
                   cond(WS_MERGE, t26.USE_FU),
                   NEW_ACCEPT['merge_fu'])
    expect_error("条件GETINFO・RS連鎖最終値: g frames", "TH104",
                 cond(WS_RS_CHAIN, t26.USE_FR))
    expect_ok_hash("条件GETINFO・RS連鎖ガード (新規受理): "
                   "g funits",
                   cond(WS_RS_CHAIN, t26.USE_FU),
                   NEW_ACCEPT['rs_chain_fu'])

    # --- 是正の診断変化 (迂回形の拒否) ---
    expect_error("迂回形: 既存スロット5書込みは TH116",
                 "TH116", cond(WS_BYPASS, t26.USE_FU))

    # --- 生成バイト不変 (分類不変形・GETINFO 無し形) ---
    expect_ok_hash("バイト不変: GETINFO WS無し・g funits",
                   cond(GETINFO_NOWS, t26.USE_FU),
                   BASELINE['nows_fu'])
    expect_ok_hash("バイト不変: GETINFO後POP既知書込み・g funits",
                   cond(WS_SAME, t26.USE_FU), BASELINE['same_fu'])
    expect_ok_hash("バイト不変: GETINFO値・動的スロット・g funits",
                   cond(WS_DYN2, t26.USE_FU), BASELINE['dyn2_fu'])
    expect_ok_hash("バイト不変+残FAIL: 動的スロット定数値・"
                   "g frames",
                   cond(WS_DYN_CONST, t26.USE_FR),
                   BASELINE['dyn_const_fr'])
    expect_ok_hash("バイト不変: 動的CINDEX添字源GETINFO・g funits",
                   cond(t26.WS_CINDEX, t26.USE_FU),
                   BASELINE['cindex_fu'])
    expect_ok_hash("バイト不変: 動的MINDEX添字源GETINFO・g funits",
                   cond(t26.WS_MINDEX, t26.USE_FU),
                   BASELINE['mindex_fu'])
    expect_ok_hash("バイト不変+残FAIL: GPV由来・g frames",
                   cond(t26.WS_GPV, t26.USE_FR),
                   BASELINE['gpv_fr'])
    expect_ok_hash("バイト不変: GC由来 (GETINFO無し)・g px",
                   cond(t26.WS_GC, t26.USE_PX), BASELINE['gc_px'])

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
