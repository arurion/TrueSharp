#!/usr/bin/env python3
"""compiler22: K05 代替和集合保持上限の拡張 (端点・代替128→256)。

compiler21 残FAIL「保持上限を超える形 (互いに素65枝の
戻り値・代替129個のコピー等)・未知書込み最終値・注釈なし
素通り等」のうち、保持上限超過の範囲を前進させる。
総可能性16,384は不変である。

上限だけを256へ広げると大きな形の推論時間が秒単位になる
(上限だけ変えた実測・単発: 互いに素127枝戻り値ガード
約6.8秒、127枝条件書込みガード約8.4秒、枝違いコピー
192代替条件書込みガード約5.4秒)。そこで次を意味論不変で
抑えた上で上限を広げる。

- 遅延制約評価は、入力 (変数・可能性列・スロット型・
  仮引数由来の版数) が前回評価時と同一の制約を飛ばす
  (剪定・一意型絞込・仮引数等式記録はいずれも冪等)。
  同一列の変数はまとめて判定し、由来ラベルは同列変数が
  2つ以上ある列についてだけ集める。
- 大域書込み走査 (_may_write_key) と return 有無判定は
  AST ノード単位でキャッシュする (ノードは検証中に
  in-place 変更されない前提。大域集合は内容で鍵に含める)。

これにより同じ実測条件で互いに素127枝戻り値ガードは
約5.4秒、127枝条件書込みガード約6.1秒、コピー192代替
条件書込みガード約3.1秒になった (単発値であり性能保証は
しない)。

上限を超える形は、互いに素129枝・代替257個とも別の
上限 (静的スタックピーク・入れ子の深さ TH073) に先に
当たるため、本スイートでは _alts_part の境界 (代替256個
は和集合形式・257個は None) で明示し、プログラム形の
残FAILとしては主張しない。未知書込みが最終値として残る
経路、注釈なし素通り、prep_call 生値境界の注釈なし
推論型は意図的受理として残す。生成バイト列は不変
(代表11件の payload ハッシュを compiler22 開始時点・
上限128の値で固定し、型の合う使用の受理ガードを兼ねる)。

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
NAMES = ['v%d' % i for i in range(400)]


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


def branch_body(alts, dst=None):
    """x へ枝違い代入する文列 (dst があれば条件付きで書く)。"""
    body = [D('x', alts[0])]
    inner = [A('x', alts[-1])]
    for alt in reversed(alts[1:-1]):
        inner = [('if', COND, [A('x', alt)], inner)]
    body += inner
    if dst is not None:
        return [('if', COND, body + [A(dst, V('x'))], None),
                ('returnvoid',)]
    return body


def disjoint_parts(n):
    pairs = [(NAMES[2 * i], NAMES[2 * i + 1]) for i in range(n)]
    alts = [BIN('*', V(a), V(b)) for a, b in pairs]
    params = [x for pair in pairs for x in pair]
    args = []
    for _a, _b in pairs:
        args += [FU, ('lit', 3, 'int')]
    return alts, params, args


def cond_prog(body, args, params, use, extra_fns=None):
    """条件付きで g を書く関数をグリフから呼び、g を使う。"""
    stmts = [D('w', V('g')),
             ('exprpop', ('call', 'f', args)),
             USE_PX('w'), use('g')]
    functions = {'f': {'params': list(params), 'body': body}}
    if extra_fns:
        functions.update(extra_fns)
    return base(prep_stmts=[D0('g')], functions=functions,
                glyphs=[glyph(stmts)])


def disjoint(n, use, cond_g=False):
    """互いに素な積 n 枝 (v0*v1/v2*v3/...) の枝違い。"""
    alts, params, args = disjoint_parts(n)
    if cond_g:
        return cond_prog(branch_body(alts, dst='g'), args,
                         params, use)
    return base(prep_stmts=[D('y', ('call', 'f', args)), use('y')],
                functions={'f': {'params': params,
                                 'body': branch_body(alts)
                                 + [('return', V('x'))]}})


def copy_prog(n, use):
    """仮引数 n 個の枝違いコピーを返す。"""
    names = NAMES[:n]
    return base(
        prep_stmts=[D('y', ('call', 'f', [FU] * n)), use('y')],
        functions={'f': {'params': names,
                         'body': branch_body(
                             [V(x) for x in names])
                         + [('return', V('x'))]}})


def copy_g(n, use):
    names = NAMES[:n]
    return cond_prog(branch_body([V(x) for x in names], dst='g'),
                     [FU] * n, names, use)


# 生成バイト不変 (compiler22 開始時点・上限128の payload
# ハッシュ。受理ガード形は上限64でも受理される)。
BASELINE = {
    'disjoint65_ret_fu':
        '026182cc4f167eb78270def645634d1ed9a1e7827ab10fb78'
        'df1fd223a892fe2',
    'disjoint127_ret_fu':
        '2d8c7fb0584ee7f07d7eb580a1cc564046e71a141ad57ec146'
        '462e69582f1c99',
    'disjoint65_cond_fu':
        'e6b1fd11dec3d5311382fb332abefbbeacf853d28485b68844'
        'badffab9fbe828',
    'disjoint96_cond_fu':
        '66274af3f5eb9ae17f6a9cb8fbe966354d9bc0ae19d4c354de'
        'dac1aa7841302c',
    'copy129_ret_fu':
        '46c227597c724c5c6ca25dc4655148e3a9df519685aac3a91e'
        'a66938478b9854',
    'copy192_ret_fu':
        '929eafe34c12874edd859a66059bb74b8d94aa9b2cdb3dfd7d7'
        'c8b4678d37f08',
    'copy220_ret_fu':
        'ccb0cacc4ec4590850dd846f90f511902a9434e3b3e1efd46c1'
        'be8ed8ec0a8dc',
    'copy129_cond_fu':
        'c6f9f59b0d3dd6280e4375d467e5bc01be95d014895f0720de6'
        '751df518561f9',
    'copy192_cond_fu':
        '531d9d18bd48a8f30f44e9d44bba0b8d552f27e4a21441a1014'
        '88204cb1acc6b',
    'trans65_cond_fu':
        '3c2b010aa20360c085517cbc93ab6d273c8d38118c85a7755d9'
        '0e866a4ddc887',
    'prep65_ann_fu':
        '53c47ae87aa622e51d063cd6141312e2f793d1cbb00536b571a'
        'd9f95b259002a',
}


def main() -> int:
    # --- 互いに素65・127枝の戻り値 (旧残FAILは65枝) ---
    for n in (65, 127):
        expect_error(f"互いに素{n}枝戻り値: y frames",
                     "TH104", disjoint(n, USE_FR))
        expect_ok_hash(f"互いに素{n}枝戻り値ガード+バイト不変: "
                       "y funits",
                       disjoint(n, USE_FU),
                       BASELINE[f'disjoint{n}_ret_fu'])

    # --- 互いに素65・96枝の条件書込み ---
    for n in (65, 96):
        expect_error(f"互いに素{n}枝条件書込み: 呼出前px・"
                     "g frames",
                     "TH104", disjoint(n, USE_FR, cond_g=True))
        expect_ok_hash(f"互いに素{n}枝条件書込みガード+"
                       "バイト不変: g funits",
                       disjoint(n, USE_FU, cond_g=True),
                       BASELINE[f'disjoint{n}_cond_fu'])
    expect_ok("互いに素65枝条件書込みガード: g px",
              disjoint(65, USE_PX, cond_g=True))

    # --- 代替129・192・220個の枝違いコピー (旧残FAILは129個) ---
    for n in (129, 192, 220):
        expect_error(f"枝違いコピー{n}代替戻り値: y frames",
                     "TH104", copy_prog(n, USE_FR))
        expect_ok_hash(f"枝違いコピー{n}代替戻り値ガード+"
                       "バイト不変: y funits",
                       copy_prog(n, USE_FU),
                       BASELINE[f'copy{n}_ret_fu'])
    for n in (129, 192):
        expect_error(f"枝違いコピー{n}代替条件書込み: g frames",
                     "TH104", copy_g(n, USE_FR))
        expect_ok_hash(f"枝違いコピー{n}代替条件書込みガード+"
                       "バイト不変: g funits",
                       copy_g(n, USE_FU),
                       BASELINE[f'copy{n}_cond_fu'])

    # --- 推移的呼出・prep_call 注釈アンカー ---
    alts, params, args = disjoint_parts(65)
    extra = {'hh': {'params': params,
                    'body': branch_body(alts, dst='g')}}
    call_h = [('exprpop',
               ('call', 'hh', [V(x) for x in params])),
              ('returnvoid',)]
    expect_error("推移的互いに素65枝条件書込み: g frames",
                 "TH104",
                 cond_prog(call_h, args, params, USE_FR,
                           extra_fns=extra))
    expect_ok_hash("推移的互いに素65枝条件書込みガード+"
                   "バイト不変: g funits",
                   cond_prog(call_h, args, params, USE_FU,
                             extra_fns=extra),
                   BASELINE['trans65_cond_fu'])

    def prep_call_prog(param_types):
        fn = {'params': params,
              'body': branch_body(alts) + [('return', V('x'))]}
        if param_types is not None:
            fn['param_types'] = param_types
        return base(functions={'f': fn},
                    prep_call=('f', [10] * 130, 0))

    expect_ok_hash("prep_call注釈互いに素65枝ガード+"
                   "バイト不変: funits/int仮引数",
                   prep_call_prog(['funits', 'int'] * 65),
                   BASELINE['prep65_ann_fu'])
    expect_error("prep_call注釈互いに素65枝: frames/int仮引数"
                 "の戻り値CVT格納",
                 "TH104",
                 prep_call_prog(['frames', 'int'] * 65))
    expect_ok("残FAIL: prep_call注釈なし互いに素65枝 "
              "(生値境界の推論型は適用しない)",
              prep_call_prog(None))

    # --- 保持上限そのもの ---
    check("保持上限は端点256・代替256・総可能性16,384",
          (gen._UNION_MAX_EPS, gen._UNION_MAX_ALTS,
           gen._UNION_MAX_POSS) == (256, 256, 16384))
    part129 = gen._alts_part([('param', i) for i in range(129)])
    check("代替129個コピー part は和集合形式",
          gen._is_union_part(part129)
          and len(part129[0]) == 129
          and len(part129[1][1]) == 129)
    part256 = gen._alts_part([('param', i) for i in range(256)])
    check("代替256個コピー part は和集合形式",
          gen._is_union_part(part256)
          and len(part256[0]) == 256
          and len(part256[1][1]) == 256)
    check("代替257個コピー part は追跡不能 (None)",
          gen._alts_part([('param', i) for i in range(257)])
          is None)

    # --- 残FAIL の明示 (意図的受理) ---
    unknown = cond_prog(
        [('if', COND, [('raw', b'\x00')],
          [A('g', BIN('*', V('v0'), V('v1')))]),
         ('returnvoid',)],
        [FU, ('lit', 3, 'int')], ('v0', 'v1'), USE_FR)
    # compiler23: WS[] 無し raw (SVTCA) は書込み無しと証明
    # できるため追跡対象になり、旧残FAIL期待を TH104 期待へ
    # 改める (分母不変)。WS[] 入り raw は残FAILのまま。
    expect_error("WS[]無しrawが残る条件付き最終値 "
                 "(compiler23で追跡)", "TH104", unknown)
    expect_ok("残FAIL: 注釈なし lit のみの単位不一致",
              base(prep_stmts=[D('a', ('lit', 100)),
                               D('b', BIN('+', V('a'),
                                          ('lit', 10)))]))

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
