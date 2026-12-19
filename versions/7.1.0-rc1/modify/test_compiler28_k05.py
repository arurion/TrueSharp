#!/usr/bin/env python3
"""compiler28: 計画表他 opcode 食い違いの全数監査と是正 (系統A)。

compiler27 残FAIL「計画表の他 opcode 食い違い」を全数監査した。
計画段 storage_plan._RAW_EFFECT と生成時ガード ws_guard._EFFECT が
VM 意味論と食い違っていたのは次の各群である (是正前の実測は
reports/compiler28-residual.md)。

- GPV/GFV (0,2) を計画段が (2,0)、SFVTPV/ROFF (0,0) を (1,0)
  (ROFF はガードも (1,0))、RUTG/RDTG (0,0) を計画段が (2,0)、
  ISECT (5,0) を計画段が (1,0)、SDPVTL (2,0) を計画段が (1,0)。
- SHPIX は loop+1 pop だが計画段は固定 (2,0) (loop!=1 で誤分類)。
- SHC/SHZ は輪郭/ゾーン番号1個の固定 (1,0) だが、計画段は未知扱い、
  ガードは loop 個数 pop としていた。
- ALIGNPTS (2,0) が計画段・ガード表に無く誤 TH073 だった。
- 予約 opcode 0x7B/0x83/0x84/0x8F が計画段表に (1,0) で載り
  (0x7B はガード表にも) 素通り/不整合だった。DEBUG 0x4F の
  計画段 (0,0) も表から外した (_RAW_REJECT が止める)。
- generate._STACK_EFFECT (参照されていない表) の INSTCTRL/MINDEX。

是正前は、正当な既知スロット153書込みの誤 TH116 (SDPVTL/ISECT/
SHPIX loop=2)・誤 TH073 (ALIGNPTS)・未知扱いによる余分な
ガード/shadow (GPV 等) と、実スタックでは既存スロット5への
書込みを計画段が許可スロット153と誤認する (または未知扱いで
ガードが入らない) 無ガード受理形が各群にあった。是正後は
正当形が既知153として受理され、迂回形は全て TH116、予約は
TH073 になる。

生成バイト不変の範囲: 分類が変わらない形 (対象 opcode の
WS 無し形、SHPIX loop=1 の既知書込み、GETINFO 形) は是正前
payload ハッシュと一致する。分類が変わる形 (ROFF 正当形の
ガード除去、SDPVTL/ISECT/SHPIX 正当形と ALIGNPTS の新規受理、
迂回形の TH116 化、予約の TH073 化) でバイト・診断が変わる
のは是正そのものである。GPV/GFV/SFVTPV/RUTG/RDTG/SHC/SHZ
正当形は分類が未知->既知153へ変わっても payload ハッシュは
是正前と一致した (実測)。

残FAIL (本テストでは固定しない): tz_* と注釈なし素通りは現裁定
どおり FAIL 維持。GPV/GFV 由来 WS[] の型証明不能も不変
(compiler26/27 テストで固定)。MayLeak 表 (tsc/_MAY_LEAK_FIXED/
fullpath) の S45ROUND・SHC/SHZ 等の欠落は保守的 MayLeak 扱いで
安全側のため本弾では触れていない。失敗は FAIL 明示・非0終了。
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
import test_compiler26_k05 as t26  # noqa: E402

FONT = t26.FONT
RESULTS: list[tuple[str, bool, str]] = []


def raw(*bs):
    return ('raw', bytes(bs))


def pushw(v):
    return [0xB8, v >> 8, v & 255]


def pushb(v):
    return [0xB0, v]


# 正当形: 実スタックで既知スロット153への書込み。
LEGIT = {}
for _name, _op in [('GPV', 0x0C), ('GFV', 0x0D)]:
    LEGIT[_name] = raw(*pushw(153), _op, 0x21, 0x42)
for _name, _op in [('SFVTPV', 0x0E), ('ROFF', 0x7A),
                   ('RUTG', 0x7C), ('RDTG', 0x7D)]:
    LEGIT[_name] = raw(*pushw(153), *pushb(9), _op, 0x42)
for _name, _op in [('SDPVTL0', 0x86), ('SDPVTL1', 0x87)]:
    LEGIT[_name] = raw(*pushw(153), *pushb(9), *pushb(1),
                       *pushb(2), _op, 0x42)
LEGIT['ISECT'] = raw(*pushw(153), *pushb(9),
                     *[0xB4, 1, 2, 3, 4, 5], 0x0F, 0x42)
LEGIT['SHPIX2'] = raw(*pushb(2), 0x17, *pushw(153), *pushb(9),
                      *pushb(1), *pushb(2), *pushb(3), 0x38, 0x42)
for _name, _op in [('SHC0', 0x34), ('SHZ0', 0x36)]:
    LEGIT[_name] = raw(*pushw(153), *pushb(9), *pushb(0), _op, 0x42)
LEGIT['ALIGNPTS'] = raw(*pushw(153), *pushb(9), *pushb(1),
                        *pushb(2), 0x27, 0x42)

# 迂回形: 実スタックでは既存スロット5への書込み。是正前は
# 計画段が153と誤認する (または未知扱いでガードなし) ため
# 無ガード受理されていた。
BYPASS = {}
for _name, _op in [('GPV', 0x0C), ('GFV', 0x0D)]:
    BYPASS[_name] = raw(*pushb(5), *pushw(153), _op, 0x21, 0x21, 0x42)
for _name, _op in [('SFVTPV', 0x0E), ('ROFF', 0x7A)]:
    BYPASS[_name] = raw(*pushw(153), *pushw(153), *pushb(5),
                        *pushb(9), _op, 0x42)
for _name, _op in [('RUTG', 0x7C), ('RDTG', 0x7D)]:
    BYPASS[_name] = raw(*pushw(153), *pushw(153), *pushb(5),
                        *pushb(9), _op, 0x42)
for _name, _op in [('SDPVTL0', 0x86), ('SDPVTL1', 0x87)]:
    BYPASS[_name] = raw(*pushb(9), *pushb(5), *pushw(153),
                        *pushb(7), *pushb(8), _op, 0x42)
BYPASS['ISECT'] = raw(*pushb(5), *pushb(9), *pushb(1), *pushb(1),
                      *pushw(153), *pushb(7), *pushb(8), 0x0F, 0x42)
BYPASS['SHPIX2'] = raw(*pushb(2), 0x17, *pushb(9), *pushb(5),
                       *pushw(153), *pushb(7), *pushb(8),
                       *pushb(6), 0x38, 0x42)
for _name, _op in [('SHC0', 0x34), ('SHZ0', 0x36)]:
    BYPASS[_name] = raw(*pushb(2), 0x17, *pushb(9), *pushb(5),
                        *pushw(153), *pushb(0), _op, 0x42)

RESERVED = {f'RES{_op:02X}': raw(*pushw(153), *pushw(153),
                                 *pushb(9), _op, 0x42)
            for _op in (0x7B, 0x83, 0x84, 0x8F)}

# 正当形の payload ハッシュ (是正後。GPV/GFV/SFVTPV/RUTG/RDTG/
# SHC0/SHZ0 は是正前と同値、ROFF はガード除去で変化、
# SDPVTL/ISECT/SHPIX2/ALIGNPTS は新規受理)。
LEGIT_HASH = {
    'GPV': '1307a380c4d59f1c8e2df337ca048e64296953a8b096c8405'
           '30e35fe5eb94476',
    'GFV': '2df55a67ddc38e7da93229ba8238176b9cbb044720d816fc7'
           'b0cb9ffb396ab21',
    'SFVTPV': 'a76189d6fa3282f0175132a6180303ead74d5868729348'
              '40c8b5b80d0bb80326',
    'ROFF': 'a4d8da10c975f2240e880dc4a87457d09d148f4a229ca30a'
            '21b8a4b36a9a5494',
    'RUTG': 'a2b8dece33db912bad51f4199d8a68177515082605bf43e'
            'fb68a6d759777c444',
    'RDTG': '1e3efb0b75ce69825bbff17d1ccfbb2ee71858dda7960d6'
            '3957e3f8c05628252',
    'SDPVTL0': '17d2bddebb56d240b27ce3f2ffcbc4b2136a42ea2b3c'
               'ae6f2e81b572e0cdbcda',
    'SDPVTL1': '3c23c78c3c4e78b18a101b61ed20fbcfbd030bf98b2a'
               '8ce4d4eb697ea4358611',
    'ISECT': 'bc615b76734c803567e75d3d669dfc2c8700bfa501dda1'
             '5fc1dfdfe633237ed4',
    'SHPIX2': 'e8cc6a07cb295a420d415b02dfff3303c7c39dd1ea4e7'
              '6bbd720c4abe1a4b442',
    'SHC0': 'a6c55131e0e9138e2b2005b9a6c60c65bfd374933fbfba6f'
            '9a208a1b4ce35f17',
    'SHZ0': 'c7da99a183af894828237885ec981f4b227fda678f1635c'
            '697a4a64f01fb9612',
    'ALIGNPTS': '587ca6423a1ca60e6512932717542f486888ddb221b'
                '2d69cb2e2a2d86dd12c1c',
}

# 分類不変形: 是正前ハッシュと一致すること。
INVARIANT = {
    'gpv_nows': (raw(0x0C, 0x21, 0x21),
                 '7c6fefeff35f6907d884a4418ddba6f3869325ce24714f9'
                 'cb77863dfd097a260'),
    'sfvtpv_nows': (raw(0x0E),
                    '118017b46368d36323f0b0476a01ceacf4bae95438ad'
                    'fcca06b86d0e2bcfa6ce'),
    'roff_nows': (raw(0x7A),
                  '00c604fd6c91c6eba812d05ed56aeaee2ae078232d4488'
                  '260d92e35265555d3d'),
    'rutg_nows': (raw(0x7C),
                  '71cdd543154ede261b722223f87de1a3e249eafa324f39'
                  '345e307b21c9ce4779'),
    'sdpvtl_nows': (raw(*pushb(1), *pushb(2), 0x86),
                    '618fad923a29e09b0299198521ab4c8fa47cea83a16f7'
                    '50cbe1bad95906019f2'),
    'isect_nows': (raw(*[0xB4, 1, 2, 3, 4, 5], 0x0F),
                   'fe0c7f7ebd1d982a16dd51417d9009a749027cdc0ed195'
                   '833b051acab4a26cd5'),
    'shpix1_ws': (raw(*pushw(153), *pushb(9), *pushb(1),
                      *pushb(3), 0x38, 0x42),
                  '36827864df2a1bafa1e9c90346f266cf04c5943534d84c5'
                  '267d39f75896d5950'),
    'shc_nows': (raw(*pushb(0), 0x34),
                 '9424cbaf8b2d4e2907b9ec66b8e6eae73835018dcb54dd4'
                 '6e238c07922e5eee2'),
    'getinfo_ws': (t26.WS_GETINFO,
                   '1cbf5bcdf0bfa5786ad988d0a460fc9e104649c4d3cfe0'
                   'bfecc9cb90b1ea76dc'),
}


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def expect_error(name: str, code: str, prog) -> None:
    try:
        gen.generate_payload(FONT, mp.ModifyConfig(), prog)
    except mp.ModifyError as e:
        check(name, e.code == code, f"({e.code})")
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
    # --- 全表横断: 値の食い違いが無いこと ---
    tables = {
        'sp_RAW': splan._RAW_EFFECT,
        'sp_MAYLEAK': splan._MAY_LEAK_FIXED,
        'ws_guard': ws_guard._EFFECT,
        'gen_RAW_FIXED': gen._RAW_FIXED_EFFECT,
        'stackpeak': stackpeak._EFFECT,
        'tsc': tsc._RAW_FIXED,
    }
    mismatches = []
    for op in range(256):
        vals = {t[op] for t in tables.values() if op in t}
        if len(vals) > 1:
            mismatches.append(op)
    check("全表横断: 固定効果の値食い違い0件",
          mismatches == [], f"({mismatches})")
    check("効果表: 是正対象 opcode の値",
          splan._RAW_EFFECT[0x0C] == (0, 2)
          and splan._RAW_EFFECT[0x0D] == (0, 2)
          and splan._RAW_EFFECT[0x0E] == (0, 0)
          and splan._RAW_EFFECT[0x0F] == (5, 0)
          and splan._RAW_EFFECT[0x27] == (2, 0)
          and splan._RAW_EFFECT[0x34] == (1, 0)
          and splan._RAW_EFFECT[0x37] == (1, 0)
          and splan._RAW_EFFECT[0x7A] == (0, 0)
          and splan._RAW_EFFECT[0x7C] == (0, 0)
          and splan._RAW_EFFECT[0x7D] == (0, 0)
          and splan._RAW_EFFECT[0x86] == (2, 0)
          and splan._RAW_EFFECT[0x87] == (2, 0)
          and ws_guard._EFFECT[0x7A] == (0, 0)
          and ws_guard._EFFECT[0x27] == (2, 0)
          and ws_guard._EFFECT[0x34] == (1, 0)
          and 0x38 not in splan._RAW_EFFECT
          and 0x38 not in ws_guard._EFFECT
          and 0x38 in splan._RAW_SPECIAL)
    check("効果表: 予約/DEBUG は計画段・ガード表に無い",
          all(op not in splan._RAW_EFFECT
              and op not in ws_guard._EFFECT
              for op in (0x28, 0x7B, 0x83, 0x84, 0x8F, 0x90))
          and 0x4F not in splan._RAW_EFFECT
          and all(splan.raw_bypass_reason(bytes([op])) is not None
                  for op in (0x7B, 0x83, 0x84, 0x8F)))
    check("解析: 正当形は全て既知153、迂回形は全て既知5",
          all(splan.analyze_raw_access(r[1]) == [('WS', 153)]
              for r in LEGIT.values())
          and all(splan.analyze_raw_access(r[1]) == [('WS', 5)]
                  for r in BYPASS.values()))

    # --- 正当形の受理 (ハッシュ固定) ---
    for name, r in LEGIT.items():
        expect_ok_hash(f"正当形受理: {name} 既知153",
                       t26.cond_use(r, t26.USE_FU),
                       LEGIT_HASH[name])

    # --- 迂回形の拒否 ---
    for name, r in BYPASS.items():
        expect_error(f"迂回形拒否: {name} 既存スロット5",
                     "TH116", t26.cond_use(r, t26.USE_FU))

    # --- 予約 opcode の拒否 ---
    for name, r in RESERVED.items():
        expect_error(f"予約拒否: {name}", "TH073",
                     t26.cond_use(r, t26.USE_FU))

    # --- 分類不変形のバイト不変 ---
    for name, (r, digest) in INVARIANT.items():
        expect_ok_hash(f"バイト不変: {name}",
                       t26.cond_use(r, t26.USE_FU), digest)

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
