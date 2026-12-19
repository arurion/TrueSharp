#!/usr/bin/env python3
"""compiler23: K05 未知書込み最終値の縮小 (WS[] 無し raw)。

compiler22 残FAIL「保持上限超過・未知書込み最終値・注釈なし
素通り等」のうち、未知書込み最終値の範囲を前進させる。
従来 raw 文は一律「任意スロットの未知書込み」として最終値・
等式・選言シグネチャ・到達定義の追跡を切っていた。しかし
WS[] を含まず、呼出・ジャンプ・FDEF/IDEF・未知 opcode・
切断 push・IF/ELSE/EIF 不整合も含まない raw (空・SVTCA・
PUSH/POP 等) は Storage スロットを一切書かず次文へ落ちる
ことが証明できるため、未知書込みとして扱わない
(_raw_no_storage_write)。CVT・点・図形状態・スタックへの
作用はスロットの単位型を変えない。

WS[] を含む raw (動的スロット含む) が最終値として残る経路、
ELSE 単独のように後続生成列を飛ばし得る raw、tz_*、注釈なし
素通り、prep_call 生値境界の注釈なし推論型、保持上限
(端点256・代替256・総可能性16,384) 超過は意図的受理の
残FAILとして残す。保持上限は拡張しない: 互いに素129枝・
代替257個のプログラム形は保持上限より先に TH073
(静的スタックピーク・入れ子の深さ) に当たるため
(compiler22 実測)、上限だけ広げても到達可能なプログラム形
は閉じず、端点×代替の作業量だけが増える。

生成バイト列は不変 (代表9件の payload ハッシュを
compiler23 開始時点の値で固定し、型の合う使用の受理
ガードを兼ねる)。失敗は FAIL 明示・非0終了。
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
RAW = ('raw', b'\x00')                         # SVTCA[y]
UWS = ('raw', bytes([0x4B, 0xB0, 1, 0x42]))    # MPPEM;PUSHB 1;WS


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


def expect_ok(name: str, prog) -> None:
    try:
        gen.generate_payload(FONT, mp.ModifyConfig(), prog)
    except Exception as e:  # noqa: BLE001
        check(name, False, f"(例外 {type(e).__name__}: {e})")
    else:
        check(name, True)


def expect_ok_hash(name: str, prog, digest: str) -> None:
    """受理ガードと生成バイト不変を1回の生成で確認する。"""
    try:
        payload = gen.generate_payload(FONT, mp.ModifyConfig(),
                                       prog)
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


# 生成バイト不変 (compiler23 開始時点の payload ハッシュ)。
BASELINE = {
    'cond_raw_fu':
        '45211b7e2eb6ecea842da5c2e3e144a8dee6a38dd82bfc7f'
        'db5c996fe04de49e',
    'raw_mul_fu':
        '562d8e42cdc0e5938c67d4ce3164e3d965294419b62138a0'
        'b6536d1b8cd15da2',
    'raw_branch_fu':
        'cf19067607a7f002f6839cbc9acba5fa55e28be287f2f375'
        '37a93e09a39d5eb4',
    'raw_return_fu':
        '598b73ef6c0f11f454829a866faf76b666e88e6904a315907'
        '387c797b536932f',
    'uws_cond_fr':
        'a615036319fbbca5537510d14c51d0732e6bd313834551bc'
        'ab15174bb8fab394',
    'else_raw_px':
        'd9f84fc0813354623c833a364293c5b66534459dabd6fff01'
        '1de3d61d05f01d7',
    'empty_raw_branch_fu':
        'f983df13ae0d761edae02e19cf1fe910d92376b14b173944e'
        '872e1f257bf71fa',
    'pushpop_raw_mul_fu':
        '19a766c7890f6e7d5154edfd4a03787f4034688b7a303eeb5'
        '1e63e8e15262e64',
    'loop_raw_mul_fu':
        '13976a657c10aaf68fa6488c272905c7e6c621f1ca60b312'
        '5b932b2bf40bf614',
}


def main() -> int:
    # --- 証明述語そのもの ---
    no_write = gen._raw_no_storage_write
    check("述語: 空・SVTCA・PUSH/POP・RS/POP・WCVTP は書込み無し",
          no_write(b'') and no_write(b'\x00')
          and no_write(bytes([0xB0, 1, 0x21]))
          and no_write(bytes([0xB0, 5, 0x43, 0x21]))
          and no_write(bytes([0xB0, 0, 0xB0, 1, 0x44]))
          and no_write(bytes([0xB0, 0x42, 0x21]))
          and no_write(bytearray(b'\x00')))
    check("述語: IF/ELSE/EIF 対応 raw は書込み無し",
          no_write(bytes([0xB0, 1, 0x58, 0xB0, 1, 0x1B,
                          0xB0, 2, 0x59, 0x21])))
    check("述語: WS[] (動的・定数とも) は未知書込み",
          not no_write(bytes([0x4B, 0xB0, 1, 0x42]))
          and not no_write(bytes([0xB1, 5, 9, 0x42])))
    check("述語: CALL/JMPR/FDEF/未知opcode/切断push は未知書込み",
          not no_write(bytes([0xB0, 0, 0x2B]))
          and not no_write(bytes([0xB0, 0, 0x1C]))
          and not no_write(bytes([0xB0, 0, 0x2C, 0x2D]))
          and not no_write(b'\x93')
          and not no_write(bytes([0xB1, 1])))
    check("述語: ELSE単独・IF未閉・非bytes は未知書込み",
          not no_write(b'\x1b')
          and not no_write(bytes([0xB0, 1, 0x58]))
          and not no_write('x') and not no_write(None))

    # --- 条件付き WS[] 無し raw が残る最終値 (旧残FAIL形) ---
    cond_body = [('if', COND, [RAW], [A('g', MUL)]),
                 ('returnvoid',)]
    pre = [D('w', V('g'))]
    expect_error("条件raw最終値: 呼出前px・g frames",
                 "TH104",
                 fn_g(cond_body, pre=pre,
                      post=[USE_PX('w'), USE_FR('g')]))
    expect_ok_hash("条件raw最終値ガード+バイト不変: g funits",
                   fn_g(cond_body, pre=pre,
                        post=[USE_PX('w'), USE_FU('g')]),
                   BASELINE['cond_raw_fu'])
    expect_error("条件raw+return最終値: 呼出前px・g frames",
                 "TH104",
                 fn_g([('if', COND, [RAW, ('returnvoid',)],
                        [A('g', MUL)]), ('returnvoid',)],
                      pre=pre,
                      post=[USE_PX('w'), USE_FR('g')]))

    # --- raw 後の確定書込み・枝違い・ループ・戻り値 ---
    expect_error("raw後確定: raw; g=p*q, g px", "TH104",
                 fn_g([RAW, A('g', MUL), ('returnvoid',)],
                      use=USE_PX))
    expect_ok_hash("raw後確定ガード+バイト不変: g funits",
                   fn_g([RAW, A('g', MUL), ('returnvoid',)],
                        use=USE_FU),
                   BASELINE['raw_mul_fu'])
    branch = [RAW, ('if', COND, [A('g', MUL)], [A('g', V('p'))]),
              ('returnvoid',)]
    expect_error("raw後枝違い: g frames", "TH104", fn_g(branch))
    expect_ok_hash("raw後枝違いガード+バイト不変: g funits",
                   fn_g(branch, use=USE_FU),
                   BASELINE['raw_branch_fu'])
    expect_error("ループ内raw後確定: while raw; g=p*q, g px",
                 "TH104",
                 fn_g([('while', COND, [RAW]), A('g', MUL),
                       ('returnvoid',)], use=USE_PX))
    expect_ok_hash("ループ内raw後確定ガード+バイト不変: g funits",
                   fn_g([('while', COND, [RAW]), A('g', MUL),
                         ('returnvoid',)], use=USE_FU),
                   BASELINE['loop_raw_mul_fu'])

    def ret_prog(use):
        return base(
            prep_stmts=[D('y', ('call', 'f', [FU, INT])), use('y')],
            functions={'f': {'params': ['p', 'q'],
                             'body': [RAW, ('return', MUL)]}})

    expect_error("raw後戻り値: y px", "TH104", ret_prog(USE_PX))
    expect_ok_hash("raw後戻り値ガード+バイト不変: y funits",
                   ret_prog(USE_FU), BASELINE['raw_return_fu'])

    # --- 推移的呼出・空 raw・PUSH/POP raw ---
    trans_extra = {'u': {'params': ['p', 'q'],
                         'body': cond_body}}
    trans_body = [('exprpop',
                   ('call', 'u', [V('p'), V('q')])),
                  ('returnvoid',)]
    expect_error("推移的条件raw最終値: 呼出前px・g frames",
                 "TH104",
                 fn_g(trans_body, pre=pre,
                      post=[USE_PX('w'), USE_FR('g')],
                      extra=trans_extra))
    expect_ok("推移的条件rawガード: 呼出前px・g funits",
              fn_g(trans_body, pre=pre,
                   post=[USE_PX('w'), USE_FU('g')],
                   extra=trans_extra))
    empty_branch = [('raw', b''),
                    ('if', COND, [A('g', MUL)], [A('g', V('p'))]),
                    ('returnvoid',)]
    expect_error("空raw後枝違い: g frames", "TH104",
                 fn_g(empty_branch))
    expect_ok_hash("空raw後枝違いガード+バイト不変: g funits",
                   fn_g(empty_branch, use=USE_FU),
                   BASELINE['empty_raw_branch_fu'])
    pushpop = [('raw', bytes([0xB0, 1, 0x21])), A('g', MUL),
               ('returnvoid',)]
    expect_error("PUSH/POP raw後確定: g px", "TH104",
                 fn_g(pushpop, use=USE_PX))
    expect_ok_hash("PUSH/POP raw後確定ガード+バイト不変: g funits",
                   fn_g(pushpop, use=USE_FU),
                   BASELINE['pushpop_raw_mul_fu'])

    # --- グリフ内コピー等式が raw を跨ぐ ---
    expect_error("コピー等式raw跨ぎ: y=x(funits); raw; y frames",
                 "TH104",
                 base(glyphs=[glyph([D('x', FU), D('y', V('x')),
                                     RAW, USE_FR('y')])]))
    expect_ok("コピー等式raw跨ぎガード: y funits",
              base(glyphs=[glyph([D('x', FU), D('y', V('x')),
                                  RAW, USE_FU('y')])]))

    # --- prep_call 注釈アンカー (raw 本体でも伝播) ---
    def prep_call_prog(param_types):
        fn = {'params': ['p', 'q'],
              'body': [RAW, ('return', MUL)]}
        if param_types is not None:
            fn['param_types'] = param_types
        return base(functions={'f': fn},
                    prep_call=('f', [10, 3], 0))

    expect_ok("prep_call注釈raw本体ガード: funits/int",
              prep_call_prog(['funits', 'int']))
    expect_error("prep_call注釈raw本体: frames/int戻り値CVT格納",
                 "TH104", prep_call_prog(['frames', 'int']))

    # --- 残FAIL の明示 (意図的受理) ---
    expect_ok_hash("残FAIL: WS[]入りrawが残る条件付き最終値"
                   "+バイト不変",
                   fn_g([('if', COND, [UWS], [A('g', MUL)]),
                         ('returnvoid',)],
                        pre=pre,
                        post=[USE_PX('w'), USE_FR('g')]),
                   BASELINE['uws_cond_fr'])
    expect_ok("残FAIL: WS[]入りraw後の確定書込みも未追跡",
              fn_g([UWS, A('g', MUL), ('returnvoid',)],
                   use=USE_PX))
    expect_ok_hash("残FAIL: ELSE単独raw後の確定書込み+バイト不変",
                   fn_g([('raw', b'\x1b'), A('g', MUL),
                         ('returnvoid',)], use=USE_PX),
                   BASELINE['else_raw_px'])
    expect_error("迂回raw診断不変: CALL raw は TH073",
                 "TH073",
                 fn_g([('raw', bytes([0xB0, 0, 0x2B])),
                       A('g', MUL), ('returnvoid',)],
                      use=USE_PX))
    expect_ok("残FAIL: 注釈なし lit のみの単位不一致",
              base(prep_stmts=[D('a', ('lit', 100)),
                               D('b', BIN('+', V('a'),
                                          ('lit', 10)))]))
    expect_ok("残FAIL: prep_call注釈なしraw本体 (生値境界)",
              prep_call_prog(None))
    check("保持上限は端点256・代替256・総可能性16,384 (不変)",
          (gen._UNION_MAX_EPS, gen._UNION_MAX_ALTS,
           gen._UNION_MAX_POSS) == (256, 256, 16384)
          and gen._alts_part([('param', i) for i in range(257)])
          is None)

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
