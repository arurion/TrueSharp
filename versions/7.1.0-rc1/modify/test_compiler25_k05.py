#!/usr/bin/env python3
"""compiler25: K05 WS[] 入り raw 最終値の縮小 (型付き may-write)。

compiler23 残FAIL「WS[] を含む raw・tz_* が最終値として残る
経路」のうち、書込み値の型由来が証明できる raw を閉じる。
型検証は割当計画より前であり、既知 WS[] スロットの絶対番号が
どの論理スロットに対応するかは BaseStorage・shadow サイズ・
フレーム割当に依存するため、スロット同一性は決め付けない
(決め付けると割当が変わるフォント・プログラムで誤拒否になる)。
代わりに、スタック効果が証明でき (入口 underflow なし・
IF/ELSE/EIF 厳密対応・分岐合流深度一致・loop 個数依存命令と
迂回命令なし)、全 WS[] の書込み値型が証明できる raw
(MPPEM/MPS/DEPTH=int、RCVT=px、比較・論理=bool、それらの
型保存算術) を「任意スロットをその型で書き得る」may-write
として弱めて追跡する: 最終値代替では入力代替と ('fixed', 型)
代替の和集合、到達定義では従来定義と raw 書込み定義の和集合。
動的スロット WS[] も生成時ガードの no-op 経路を含めて同じ
代替で sound である。条件分岐内の WS[] も和集合に含まれる。

残FAIL (意図的受理): 書込み値の型が証明できない WS[]
(定数・RS[] 由来等。定数 0 はゼロ多相で自由型)、スタック
効果が証明できない raw、ELSE 単独等後続列を飛ばし得る raw、
既知スロットの論理同一性そのもの (書込み先が当該大域か
否かは決め付けないため、型が合う代替が1つでも残れば受理)、
tz_* (書込み値 0 はゼロ多相で自由型であり、int と決め付ける
と正当な単位ゼロ書込みを誤って弾く)、等式 epoch・選言
シグネチャ射影の除外 (従来どおり保守的)、注釈なし素通り。
常時 TH116 の既知スロット (0 以下・65535 超) への WS[] は
計画段の TH116 を前倒ししないため追跡対象外である。

生成バイト列は不変 (代表11件の payload ハッシュを
compiler25 開始時点の値で固定し、受理ガードを兼ねる)。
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
# スロット153は下記 fn_g 形の DejaVu 計画で大域 g の実スロット
# (受理ガードの計画段を通すため。型追跡自体は同一性を知らない)。
WS_INT = ('raw', bytes([0xB8, 0, 153, 0x4B, 0x42]))
WS_PX = ('raw', bytes([0xB8, 0, 153, 0xB0, 0, 0x45, 0x42]))
WS_BOOL = ('raw', bytes([0xB8, 0, 153, 0xB1, 1, 2, 0x50, 0x42]))
WS_DYN_INT = ('raw', bytes([0x4B, 0x4B, 0x42]))
WS_CONST = ('raw', bytes([0xB8, 0, 153, 0xB0, 9, 0x42]))
WS_RS = ('raw', bytes([0xB8, 0, 153, 0xB8, 0, 153, 0x43, 0x42]))
WS_SLOT0 = ('raw', bytes([0xB0, 0, 0x4B, 0x42]))
WS_COND_IN = ('raw', bytes([0xB0, 1, 0x58, 0xB8, 0, 153,
                            0x4B, 0x42, 0x59]))
WS_MULTI = ('raw', bytes([0xB8, 0, 153, 0x4B, 0x42,
                          0xB8, 0, 153, 0xB0, 0, 0x45, 0x42]))
ELSE_WS = ('raw', bytes([0x1B, 0xB8, 0, 153, 0x4B, 0x42]))
PRE = [D('w', V('g'))]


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


def fn_g(body, use=USE_FR, pre=None, post=None, extra=None):
    stmts = (pre or []) + [('exprpop', ('call', 'f', [FU, INT]))] + (
        post if post is not None else [use('g')])
    functions = {'f': {'params': ['p', 'q'], 'body': body}}
    if extra:
        functions.update(extra)
    return base(prep_stmts=[D0('g')], functions=functions,
                glyphs=[glyph(stmts)])


def cond_body(raw):
    return [('if', COND, [raw], [A('g', MUL)]), ('returnvoid',)]


# 生成バイト不変 (compiler25 開始時点の payload ハッシュ)。
BASELINE = {
    'cond_int_fu':
        '918c83de7efd6e81a9c2f2f0c243166c79c65448d4165af6e9'
        'b0505cecd24d03',
    'cond_px_px':
        '0fb1782a4d298f378dbee5b94fc1f5d1586f5705f5345e21f0'
        'ffa91350c9cfac',
    'cond_dyn_fu':
        '1b8b32525f22110ff1c319d71a802f9c1fc6eca34c0ef3009f1'
        '081ca2d5d80a9',
    'after_int_fu':
        '1067b6da087af24ee2f4cff60a8f44c5285bdc85667f85b4c69'
        '4e39e23a4cffd',
    'before_int_fu':
        'a4bfe88a7eca24b201553c35b9fbb5f369884b2dca6efa1dc91'
        'ca66e9c751497',
    'loop_fu':
        '65546f7cd1ffac92baaddc16a651b04f2c5cf44b7c15662c2f8'
        '9d401b2c2892d',
    'trans_fu':
        'ad667f0e5085fa81d104e4d48640861a8c3039358cd099d11b5'
        '6a9099a81331a',
    'ret_fu':
        'e743aff96f575ed1b4ff62e2ee0b813c4070aa173d8376e0ee7'
        '6983e0a645617',
    'const_fr':
        '339a937976cb0d8f75a96be3336d9d98b8de1f1fe0815997f38'
        'b4bafb9c88013',
    'rs_fr':
        '14a28f44de1c689706c880e6123fcc1fa773726ed7bfa6fb83f'
        '83a97e7e3eb5c',
    'tz_fr':
        '63849d58d0cbe840c1674bb67a8883f45c02b809c6970390df1'
        '7c8afe8a3579e',
}


def main() -> int:
    # --- may-write 解析そのもの ---
    may = gen._raw_may_write
    check("解析: 既知スロット int/px/bool 書込み",
          may(WS_INT[1]) == (frozenset({'int'}), frozenset({153}))
          and may(WS_PX[1]) == (frozenset({'px'}),
                                 frozenset({153}))
          and may(WS_BOOL[1]) == (frozenset({'bool'}),
                                   frozenset({153})))
    check("解析: 動的スロット・条件内 WS・複数 WS の和集合",
          may(WS_DYN_INT[1]) == (frozenset({'int'}),
                                  frozenset({None}))
          and may(WS_COND_IN[1]) == (frozenset({'int'}),
                                      frozenset({153}))
          and may(WS_MULTI[1]) == (frozenset({'int', 'px'}),
                                    frozenset({153})))
    check("解析: 型保存算術と CINDEX の由来",
          may(bytes([0xB8, 0, 153, 0xB0, 0, 0x45, 0xB0, 64,
                     0x60, 0x42]))[0] == frozenset({'px'})
          and may(bytes([0xB8, 0, 153, 0x4B, 0xB0, 2, 0x63,
                         0x42]))[0] == frozenset({'int'})
          and may(bytes([0x4B, 0xB0, 1, 0x25, 0xB8, 0, 153,
                         0x23, 0x42])) == (frozenset({'int'}),
                                            frozenset({153})))
    check("解析: 定数・RS由来・異型加算の書込み値は追跡不能",
          may(WS_CONST[1]) is None and may(WS_RS[1]) is None
          and may(bytes([0xB8, 0, 153, 0xB0, 0, 0x45, 0x4B,
                         0x60, 0x42])) is None)
    check("解析: スロット0・underflow・ELSE単独・CALL・"
          "loop命令・合流深度不一致は追跡不能",
          may(WS_SLOT0[1]) is None
          and may(bytes([0x4B, 0x42])) is None
          and may(ELSE_WS[1]) is None
          and may(bytes([0xB0, 0, 0x2B])) is None
          and may(bytes([0xB0, 1, 0x32])) is None
          and may(bytes([0xB0, 1, 0x58, 0xB0, 1, 0x1B, 0x59,
                         0xB8, 0, 153, 0x4B, 0x42])) is None
          and may('x') is None and may(None) is None)
    check("解析: WS無し raw は空型集合 (compiler23 が優先)",
          may(b'\x00') == (frozenset(), frozenset()))

    # --- 条件付き型付き WS が残る最終値 (旧残FAIL形) ---
    expect_error("条件WS最終値: 呼出前px・int書込み・g frames",
                 "TH104",
                 fn_g(cond_body(WS_INT), pre=PRE,
                      post=[USE_PX('w'), USE_FR('g')]))
    expect_ok_hash("条件WS最終値ガード+バイト不変: g funits",
                   fn_g(cond_body(WS_INT), pre=PRE,
                        post=[USE_PX('w'), USE_FU('g')]),
                   BASELINE['cond_int_fu'])
    expect_error("条件WS最終値: px書込み・g frames", "TH104",
                 fn_g(cond_body(WS_PX), pre=PRE,
                      post=[USE_PX('w'), USE_FR('g')]))
    expect_ok_hash("条件WS最終値ガード+バイト不変: g px",
                   fn_g(cond_body(WS_PX), pre=PRE,
                        post=[USE_PX('w'), USE_PX('g')]),
                   BASELINE['cond_px_px'])
    expect_error("条件WS最終値: bool書込み・g frames", "TH104",
                 fn_g(cond_body(WS_BOOL), pre=PRE,
                      post=[USE_PX('w'), USE_FR('g')]))
    expect_error("条件WS最終値: 動的スロット int書込み",
                 "TH104",
                 fn_g(cond_body(WS_DYN_INT), pre=PRE,
                      post=[USE_PX('w'), USE_FR('g')]))
    expect_ok_hash("動的WSガード+バイト不変: g funits",
                   fn_g(cond_body(WS_DYN_INT), pre=PRE,
                        post=[USE_PX('w'), USE_FU('g')]),
                   BASELINE['cond_dyn_fu'])
    expect_error("複数WS最終値: int+px書込み・g frames",
                 "TH104",
                 fn_g(cond_body(WS_MULTI), pre=PRE,
                      post=[USE_PX('w'), USE_FR('g')]))

    # --- 確定書込みの前後・raw内条件・ループ ---
    expect_error("WS後段: g=p*q; WS int, g frames", "TH104",
                 fn_g([A('g', MUL), WS_INT, ('returnvoid',)]))
    expect_ok_hash("WS後段ガード+バイト不変: g funits",
                   fn_g([A('g', MUL), WS_INT, ('returnvoid',)],
                        use=USE_FU),
                   BASELINE['after_int_fu'])
    expect_error("WS前段: WS int; g=p*q, g frames "
                 "(到達定義で p 上書き代替)", "TH104",
                 fn_g([WS_INT, A('g', MUL), ('returnvoid',)]))
    expect_ok_hash("WS前段ガード+バイト不変: g funits",
                   fn_g([WS_INT, A('g', MUL), ('returnvoid',)],
                        use=USE_FU),
                   BASELINE['before_int_fu'])
    expect_error("raw内条件WS: g=p*q; IF内WS int, g frames",
                 "TH104",
                 fn_g([A('g', MUL), WS_COND_IN, ('returnvoid',)]))
    expect_error("ループ内WS: g=p*q; while WS int, g frames",
                 "TH104",
                 fn_g([A('g', MUL), ('while', COND, [WS_INT]),
                       ('returnvoid',)]))
    expect_ok_hash("ループ内WSガード+バイト不変: g funits",
                   fn_g([A('g', MUL), ('while', COND, [WS_INT]),
                         ('returnvoid',)], use=USE_FU),
                   BASELINE['loop_fu'])

    # --- 推移的呼出・戻り値 ---
    trans_extra = {'u': {'params': ['p', 'q'],
                         'body': cond_body(WS_INT)}}
    trans_body = [('exprpop', ('call', 'u', [V('p'), V('q')])),
                  ('returnvoid',)]
    expect_error("推移的条件WS最終値: g frames", "TH104",
                 fn_g(trans_body, pre=PRE,
                      post=[USE_PX('w'), USE_FR('g')],
                      extra=trans_extra))
    expect_ok_hash("推移的条件WSガード+バイト不変: g funits",
                   fn_g(trans_body, pre=PRE,
                        post=[USE_PX('w'), USE_FU('g')],
                        extra=trans_extra),
                   BASELINE['trans_fu'])

    def ret_prog(use):
        return base(
            prep_stmts=[D('y', ('call', 'f', [FU, INT])), use('y')],
            functions={'f': {'params': ['p', 'q'],
                             'body': [WS_INT, ('return', MUL)]}})

    expect_error("WS後戻り値: y frames", "TH104", ret_prog(USE_FR))
    expect_ok_hash("WS後戻り値ガード+バイト不変: y funits",
                   ret_prog(USE_FU), BASELINE['ret_fu'])

    # --- 残FAIL の明示 (意図的受理・診断不変) ---
    expect_ok_hash("残FAIL: 定数値WSが残る条件付き最終値"
                   "+バイト不変",
                   fn_g(cond_body(WS_CONST), pre=PRE,
                        post=[USE_PX('w'), USE_FR('g')]),
                   BASELINE['const_fr'])
    expect_ok_hash("残FAIL: RS由来値WSが残る条件付き最終値"
                   "+バイト不変",
                   fn_g(cond_body(WS_RS), pre=PRE,
                        post=[USE_PX('w'), USE_FR('g')]),
                   BASELINE['rs_fr'])
    expect_error("診断不変: スロット0 WS は TH116 (前倒しなし)",
                 "TH116",
                 fn_g(cond_body(WS_SLOT0), pre=PRE,
                      post=[USE_PX('w'), USE_FR('g')]))
    try:
        gen.generate_payload(
            FONT, mp.ModifyConfig(),
            fn_g([ELSE_WS, A('g', MUL), ('returnvoid',)]))
        check("残FAIL: ELSE単独raw後の確定書込み", True)
    except Exception as e:  # noqa: BLE001
        check("残FAIL: ELSE単独raw後の確定書込み", False,
              f"(例外 {type(e).__name__}: {e})")
    expect_ok_hash("残FAIL: tz_* が残る条件付き最終値"
                   " (ゼロ多相) +バイト不変",
                   fn_g([('if', COND,
                          [('exprpop',
                            ('hcall', 'tz_0', [('lit', 153)]))],
                          [A('g', MUL)]), ('returnvoid',)],
                        pre=PRE,
                        post=[USE_PX('w'), USE_FR('g')]),
                   BASELINE['tz_fr'])

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
