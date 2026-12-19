#!/usr/bin/env python3
"""compiler26: K05 残FAIL縮小 (型証明不能 WS[] の証明範囲拡大)。

compiler25 残FAIL「書込み値の型が証明できない WS[] を含む raw・
tz_*・注釈なし素通り」のうち、型証明不能 WS[] の証明範囲を
広げる。抽象値を単一型から型集合へ拡張し、次を型付き
may-write 代替として追跡する (スロット論理同一性は従来どおり
決め付けない)。

- GC[]/MD[] 由来の書込み値 = px (座標・距離とも F26Dot6)。
- 同単位同士の除算 (px/px 等) = int (仕様3.4 除算表)。
- 分岐合流で枝ごとに型が違う値 = 型集合の和集合。型集合の
  全組合せで結果型が証明できる算術だけ型を保つ。
- 同じ raw 内で全経路書込み済みの既知スロットへの RS[] 由来
  (絶対番号同士の同一性は割当計画に依らない)。動的スロット
  WS[] は既知スロットを全て壊し、条件分岐の合流では両枝に
  残る既知スロットだけを和集合で残す。
- 候補全てが型証明できる動的 CINDEX/MINDEX = 候補型の和集合。

残FAIL (意図的受理・本テストで固定): tz_* (書込み値 0 は
ゼロ多相で自由型であり、代替にしても存在量化の最終値検査では
制約を作れない。int と決め付けると単位ゼロ書込みを誤拒否
する)、注釈なし素通り (既定変更は後方互換を壊すため
strict_types オプトインのまま)、GPV/GFV 由来 (F2Dot14
成分に対応するスカラー型が無い。GETINFO 由来は compiler27
で計画段・ガード表を是正し int として追跡対象へ移した)、
定数・未知 RS[] 由来、片枝のみ書込み済みスロットへの RS[]。

生成バイト列は不変 (代表13件の payload ハッシュを
compiler26 開始時点の値で固定し、受理ガードを兼ねる)。
失敗は FAIL 明示・非0終了。
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import generate as gen            # noqa: E402
import modify_proto as mp         # noqa: E402

DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT = mp.open_input(DEJAVU)
RESULTS: list[tuple[str, bool, str]] = []

OPS = [("align", ("stem", "Leftmost")), ("align", ("edge", "Baseline"))]
COND = ('bin', '>', ('ppem',), ('lit', 8, 'int'))
FU = ('lit', 10, 'funits')
INT = ('lit', 3, 'int')
FR = ('lit', 7, 'frames')
V = lambda n: ('var', n)                       # noqa: E731
D = lambda n, e: ('decl', n, e)                # noqa: E731
A = lambda n, e: ('assign', n, e)              # noqa: E731
BIN = lambda op, a, b: ('bin', op, a, b)       # noqa: E731
D0 = lambda n: D(n, ('lit', 0))                # noqa: E731
USE = lambda n, lit: D('z_' + n, BIN('+', V(n), lit))  # noqa: E731
USE_PX = lambda n: USE(n, ('rcvt', 0))         # noqa: E731
USE_FU = lambda n: USE(n, FU)                  # noqa: E731
USE_FR = lambda n: USE(n, FR)                  # noqa: E731
MUL = BIN('*', V('p'), V('q'))
PRE = [D('w', V('g'))]
# スロット153は下記 fn_g 形の DejaVu 計画で大域 g、159 は
# 仮引数フレーム側の許可スロット (受理ガードの計画段を通す
# ため。型追跡自体は論理同一性を知らない)。
WS_GC = ('raw', bytes([0xB8, 0, 153, 0xB0, 0, 0x46, 0x42]))
WS_MD = ('raw', bytes([0xB8, 0, 153, 0xB0, 0, 0xB0, 1,
                       0x4A, 0x42]))
WS_GETINFO = ('raw', bytes([0xB8, 0, 153, 0xB0, 1, 0x88, 0x42]))
WS_GPV = ('raw', bytes([0xB8, 0, 153, 0x0C, 0x21, 0x42]))
WS_MERGE = ('raw', bytes([0xB8, 0, 153, 0xB0, 1, 0x58, 0x4B,
                          0x1B, 0xB0, 0, 0x45, 0x59, 0x42]))
WS_RS_KNOWN = ('raw', bytes([0xB8, 0, 159, 0xB0, 0, 0x45, 0x42,
                             0xB8, 0, 153, 0xB8, 0, 159,
                             0x43, 0x42]))
WS_DIV_SAME = ('raw', bytes([0xB8, 0, 153, 0xB0, 0, 0x45,
                             0xB0, 0, 0x45, 0x62, 0x42]))
WS_CINDEX = ('raw', bytes([0x4B, 0x4B, 0xB0, 1, 0x88, 0x25,
                           0xB8, 0, 153, 0x23, 0x42]))
WS_MINDEX = ('raw', bytes([0x4B, 0x4B, 0xB0, 1, 0x88, 0x26,
                           0xB8, 0, 153, 0x23, 0x42]))
TZ = ('exprpop', ('hcall', 'tz_0', [('lit', 153)]))


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def base(**kw) -> gen.Program:
    p = gen.Program(glyphs=[gen.GlyphProgram(0x48, ops=list(OPS))],
                    cvt=[200])
    for k, v in kw.items():
        setattr(p, k, v)
    return p


def glyph(stmts, cp=0x48):
    return gen.GlyphProgram(cp, ops=list(OPS), scalar_stmts=stmts)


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
    """受理ガードと生成バイト不変を1回の生成で確認する。"""
    try:
        payload = gen.generate_payload(FONT, mp.ModifyConfig(),
                                       prog).payload
    except Exception as e:  # noqa: BLE001
        check(name, False, f"(例外 {type(e).__name__}: {e})")
        return
    got = hashlib.sha256(repr(payload).encode()).hexdigest()
    check(name, got == digest, f"({got[:12]}…)")


def fn_g(body, use=USE_FR, pre=None, post=None):
    stmts = (pre or []) + [('exprpop', ('call', 'f', [FU, INT]))] + (
        post if post is not None else [use('g')])
    return base(prep_stmts=[D0('g')],
                functions={'f': {'params': ['p', 'q'],
                                 'body': body}},
                glyphs=[glyph(stmts)])


def cond_body(raw):
    return [('if', COND, [raw], [A('g', MUL)]), ('returnvoid',)]


def cond_use(raw, use):
    return fn_g(cond_body(raw), pre=PRE,
                post=[USE_PX('w'), use('g')])


# 生成バイト不変 (compiler26 開始時点の payload ハッシュ)。
BASELINE = {
    'gc_px': '8ca492c33eac1d70ef970e65531d557ec4d2822e9e672793'
             'cac86d8710e360ca',
    'md_px': '8ea66b53802664c607e8e6e84c468da721e17fec7798b8fb'
             'befe99061f19541b',
    'merge_fu': '6d5e1f5085c95ea3ad4b15a45cfe5b0c934549f23a569'
                '3909366eeca800b86c5',
    'merge_px': 'cc2f853844a767b192f2de2d0916732d626b0350fac6c'
                '4536956fec22e527bc4',
    'rs_px': '4e0db9183807d8f5e21d8c9b0f7a82aec6b5dcc3a4563c8d'
             '4c64083bdd762a3a',
    'div_fu': 'c6de308be6d82327ac2b79d83800af323acae5bf8c203f'
              '11ceae2f17dce7fa46',
    'cindex_fu': '5e19b042e3b71e76943473b12aeb6844b6bc48a165c'
                 '486770a24ac22c31f1241',
    'mindex_fu': 'ae77d725a3ac02e6ccd2a8b7ed5821c0b3811a17be9'
                 '50b0dda1df4e1e04d41ad',
    'gpv_fr': '7c1032ccfa3c7c7122d69cf923c3eb4042c4e9b4075872'
              '798c22f3714ff463b5',
    'tz_uncond_fr': '76e51d3342efdc7b41396f2eae48dc9a82c7562f'
                    '4a5485d326744ed99402bb39',
    'tz_else_fr': 'bd714d89ee95e43bed60b5aa186095ea12aa8d43fe'
                  '515e92084021b7b0407bb2',
    'tz_else_fu_fr': '63849d58d0cbe840c1674bb67a8883f45c02b80'
                     '9c6970390df17c8afe8a3579e',
    'ann_none': '86d9d46e07d9112752ce8917a7e8a5d126d7729bae72'
                '93892e21bddc6bd26cc5',
}


def main() -> int:
    may = gen._raw_may_write
    # --- 解析そのもの ---
    check("解析: GC/MD 由来は px、GPV 由来は対象外"
          " (GETINFO は compiler27 で int 追跡)",
          may(WS_GC[1]) == (frozenset({'px'}), frozenset({153}))
          and may(WS_MD[1]) == (frozenset({'px'}),
                                 frozenset({153}))
          and may(WS_GETINFO[1]) == (frozenset({'int'}),
                                      frozenset({153}))
          and may(WS_GPV[1]) is None)
    check("解析: 分岐合流の型集合和集合と証明不能合流",
          may(WS_MERGE[1]) == (frozenset({'int', 'px'}),
                               frozenset({153}))
          and may(bytes([0xB8, 0, 153, 0xB0, 1, 0x58, 0x4B,
                         0x1B, 0xB0, 9, 0x59, 0x42])) is None
          and may(bytes([0xB8, 0, 153, 0xB0, 1, 0x58,
                         0xB1, 1, 2, 0x50, 0x1B, 0x4B, 0x59,
                         0xB0, 1, 0x60, 0x42])) is None)
    check("解析: raw内既知スロット RS 由来 (両枝・上書き合流)",
          may(WS_RS_KNOWN[1]) == (frozenset({'px'}),
                                  frozenset({153, 159}))
          and may(bytes([0xB0, 1, 0x58, 0xB8, 0, 159, 0xB0, 0,
                         0x45, 0x42, 0x1B, 0xB8, 0, 159, 0x4B,
                         0x42, 0x59, 0xB8, 0, 153, 0xB8, 0,
                         159, 0x43, 0x42]))
          == (frozenset({'int', 'px'}), frozenset({153, 159}))
          and may(bytes([0xB8, 0, 159, 0xB0, 0, 0x45, 0x42,
                         0xB0, 1, 0x58, 0xB8, 0, 159, 0x4B,
                         0x42, 0x59, 0xB8, 0, 153, 0xB8, 0,
                         159, 0x43, 0x42]))
          == (frozenset({'int', 'px'}), frozenset({153, 159})))
    check("解析: 片枝のみ既知・動的WS後の RS 由来は対象外",
          may(bytes([0xB0, 1, 0x58, 0xB8, 0, 159, 0xB0, 0,
                     0x45, 0x42, 0x59, 0xB8, 0, 153, 0xB8, 0,
                     159, 0x43, 0x42])) is None
          and may(bytes([0xB8, 0, 159, 0xB0, 0, 0x45, 0x42,
                         0x4B, 0x4B, 0x42, 0xB8, 0, 153,
                         0xB8, 0, 159, 0x43, 0x42])) is None)
    check("解析: 同単位除算は int、動的 CINDEX/MINDEX は和集合",
          may(WS_DIV_SAME[1]) == (frozenset({'int'}),
                                  frozenset({153}))
          and may(WS_CINDEX[1]) == (frozenset({'int'}),
                                    frozenset({153}))
          and may(WS_MINDEX[1]) == (frozenset({'int'}),
                                    frozenset({153})))

    # --- 条件付き最終値として残る形 (旧残FAIL形) ---
    expect_error("条件GC最終値: g frames", "TH104",
                 cond_use(WS_GC, USE_FR))
    expect_ok_hash("条件GCガード+バイト不変: g px",
                   cond_use(WS_GC, USE_PX), BASELINE['gc_px'])
    expect_error("条件MD最終値: g frames", "TH104",
                 cond_use(WS_MD, USE_FR))
    expect_ok_hash("条件MDガード+バイト不変: g px",
                   cond_use(WS_MD, USE_PX), BASELINE['md_px'])
    expect_error("条件合流最終値: int/px書込み・g frames",
                 "TH104", cond_use(WS_MERGE, USE_FR))
    expect_ok_hash("条件合流ガード+バイト不変: g funits",
                   cond_use(WS_MERGE, USE_FU),
                   BASELINE['merge_fu'])
    expect_ok_hash("条件合流ガード+バイト不変: g px",
                   cond_use(WS_MERGE, USE_PX),
                   BASELINE['merge_px'])
    expect_error("条件RS既知最終値: g frames", "TH104",
                 cond_use(WS_RS_KNOWN, USE_FR))
    expect_ok_hash("条件RS既知ガード+バイト不変: g px",
                   cond_use(WS_RS_KNOWN, USE_PX),
                   BASELINE['rs_px'])
    expect_error("条件同単位除算最終値: g frames", "TH104",
                 cond_use(WS_DIV_SAME, USE_FR))
    expect_ok_hash("条件同単位除算ガード+バイト不変: g funits",
                   cond_use(WS_DIV_SAME, USE_FU),
                   BASELINE['div_fu'])
    expect_error("条件動的CINDEX最終値: g frames", "TH104",
                 cond_use(WS_CINDEX, USE_FR))
    expect_ok_hash("条件動的CINDEXガード+バイト不変: g funits",
                   cond_use(WS_CINDEX, USE_FU),
                   BASELINE['cindex_fu'])
    expect_error("条件動的MINDEX最終値: g frames", "TH104",
                 cond_use(WS_MINDEX, USE_FR))
    expect_ok_hash("条件動的MINDEXガード+バイト不変: g funits",
                   cond_use(WS_MINDEX, USE_FU),
                   BASELINE['mindex_fu'])

    # --- 残FAIL の明示 (意図的受理・診断不変) ---
    expect_ok_hash("残FAIL: GPV由来WSが残る条件付き最終値"
                   "+バイト不変",
                   cond_use(WS_GPV, USE_FR), BASELINE['gpv_fr'])
    expect_ok_hash("残FAIL: tz_* 無条件書込み後の g frames "
                   "(単位ゼロ) +バイト不変",
                   fn_g([TZ, ('returnvoid',)]),
                   BASELINE['tz_uncond_fr'])
    expect_ok_hash("残FAIL: tz_* 条件・他枝 frames の g frames"
                   "+バイト不変",
                   fn_g([('if', COND, [TZ],
                          [A('g', BIN('*', FR, INT))]),
                         ('returnvoid',)]),
                   BASELINE['tz_else_fr'])
    expect_ok_hash("残FAIL: tz_* 条件・他枝 funits の g frames "
                   "(ゼロ多相・存在量化) +バイト不変",
                   fn_g([('if', COND, [TZ], [A('g', MUL)]),
                         ('returnvoid',)], pre=PRE,
                        post=[USE_PX('w'), USE_FR('g')]),
                   BASELINE['tz_else_fu_fr'])
    ann = [D('a', ('lit', 100)),
           D('b', BIN('+', V('a'), ('lit', 10)))]
    expect_ok_hash("残FAIL: 注釈なし素通り (既定) +バイト不変",
                   base(prep_stmts=list(ann)),
                   BASELINE['ann_none'])
    expect_error("注釈必須オプトイン: strict_types は TH104",
                 "TH104",
                 base(prep_stmts=list(ann), strict_types=True))

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
