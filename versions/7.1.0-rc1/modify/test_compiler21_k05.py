#!/usr/bin/env python3
"""compiler21: K05 代替和集合保持上限の拡張 (端点・代替64→128)。

compiler20 残FAIL「保持上限を超える形 (互いに素33枝の
戻り値・代替65個のコピー等)・未知書込み最終値・注釈なし
素通り等」のうち、保持上限超過の範囲を前進させる。
総可能性16,384は不変である。

上限だけを128へ広げると、最終値射影の部分集合列挙が
組合せ的に増えて実用を超える (互いに素63枝の受理ガード
単発約71秒、枝違いコピー96代替ガードは列挙だけで支配的)。
そこで次を意味論不変で抑えた上で上限を広げる。

- 作業量見積りは部分集合数・最大長が単調であるため、
  上限超過が確定した時点で列挙を打ち切る。
- 非自明部分集合は自明代替端点集合への当り集合として
  生成する (互いに素な自明集合による剪定と最小集合への
  分岐。探索予算超過時は従来の全列挙へ戻る)。
- 被覆貪欲の利得は part ごとの係数を端点へ配る
  (端点ごとの加算順は part 順のままで値・選択は同一)。

上限を超える形 (互いに素65枝の戻り値・代替129個の
コピー)、未知書込みが最終値として残る経路、注釈なし
素通り、prep_call 生値境界の注釈なし推論型は意図的
受理として残す。生成バイト列は不変 (代表12件の payload
ハッシュを compiler21 開始時点・上限64の値で固定し、
型の合う使用の受理ガードを兼ねる)。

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


# 生成バイト不変 (compiler21 開始時点・上限64の payload
# ハッシュ。受理ガード形は上限64でも受理される)。
BASELINE = {
    'disjoint33_ret_fu':
        '99e87db821a034918ce6c7c924a5c6d6e6ca990a48c7c129cf'
        '84e28f23dca42f',
    'disjoint48_ret_fu':
        '376c24f15c76a1a6ef7e116100318565da09ff6ceb7e8d8c82'
        '35f0b5c0ec77b0',
    'disjoint63_ret_fu':
        '3f54b676cfacc67355386a4f41072f5a6e054603126525ec6c'
        '26ecc35f42c8c4',
    'disjoint33_cond_fu':
        'a727b2e2691081717e546b511fdba22c80e759dbbb71598af7'
        '2219f31eb91eca',
    'disjoint63_cond_fu':
        'd4b492729cd8f165ac17d0f21f027d6a405562b0e70a3fb768'
        '10a785ac051223',
    'copy65_ret_fu':
        '24a98085bdabdbee8e190cd7a95d86f12d56d81204f8b48bf8'
        '218a74fc4fb116',
    'copy96_ret_fu':
        'cc33300f07fa4aaabc990694a579daad845ff41fca5208ac34'
        '9c217989e6bd36',
    'copy127_ret_fu':
        '73b4336ae89af79e81b2bfd29ce1c4c41aa5f33e94bde2de0b'
        'e1e44bfa166d20',
    'copy65_cond_fu':
        'dae70b08bc8739d9d9ed0dbed9f43b6df0f288e35b5ed5b4e02'
        '1e0e236844289',
    'copy96_cond_fu':
        '4b05c07c46a6dcd8dccde04e15f32fc87de864b8a7d7ca6baa'
        'b46f4a5cc59f48',
    'trans33_cond_fu':
        'd9357282984ce58fae44d0bea3eb5469517318f31e442fb6c3'
        'f9a71a58f51e04',
    'prep33_ann_fu':
        '410a9c54b0a0433742143a5c1df45fce82f4834b9c893fcdef'
        'fc10e3845e36dd',
}


def main() -> int:
    # --- 互いに素33・48・63枝の戻り値 (旧残FAILは33枝) ---
    for n in (33, 48, 63):
        expect_error(f"互いに素{n}枝戻り値: y frames",
                     "TH104", disjoint(n, USE_FR))
        expect_ok_hash(f"互いに素{n}枝戻り値ガード+バイト不変: "
                       "y funits",
                       disjoint(n, USE_FU),
                       BASELINE[f'disjoint{n}_ret_fu'])

    # --- 互いに素33・63枝の条件書込み ---
    for n in (33, 63):
        expect_error(f"互いに素{n}枝条件書込み: 呼出前px・"
                     "g frames",
                     "TH104", disjoint(n, USE_FR, cond_g=True))
        expect_ok_hash(f"互いに素{n}枝条件書込みガード+"
                       "バイト不変: g funits",
                       disjoint(n, USE_FU, cond_g=True),
                       BASELINE[f'disjoint{n}_cond_fu'])
    expect_ok("互いに素33枝条件書込みガード: g px",
              disjoint(33, USE_PX, cond_g=True))

    # --- 代替65・96・127個の枝違いコピー (旧残FAILは65個) ---
    for n in (65, 96, 127):
        expect_error(f"枝違いコピー{n}代替戻り値: y frames",
                     "TH104", copy_prog(n, USE_FR))
        expect_ok_hash(f"枝違いコピー{n}代替戻り値ガード+"
                       "バイト不変: y funits",
                       copy_prog(n, USE_FU),
                       BASELINE[f'copy{n}_ret_fu'])
    for n in (65, 96):
        expect_error(f"枝違いコピー{n}代替条件書込み: g frames",
                     "TH104", copy_g(n, USE_FR))
        expect_ok_hash(f"枝違いコピー{n}代替条件書込みガード+"
                       "バイト不変: g funits",
                       copy_g(n, USE_FU),
                       BASELINE[f'copy{n}_cond_fu'])

    # --- 推移的呼出・prep_call 注釈アンカー ---
    alts, params, args = disjoint_parts(33)
    extra = {'hh': {'params': params,
                    'body': branch_body(alts, dst='g')}}
    call_h = [('exprpop',
               ('call', 'hh', [V(x) for x in params])),
              ('returnvoid',)]
    expect_error("推移的互いに素33枝条件書込み: g frames",
                 "TH104",
                 cond_prog(call_h, args, params, USE_FR,
                           extra_fns=extra))
    expect_ok_hash("推移的互いに素33枝条件書込みガード+"
                   "バイト不変: g funits",
                   cond_prog(call_h, args, params, USE_FU,
                             extra_fns=extra),
                   BASELINE['trans33_cond_fu'])

    def prep_call_prog(param_types):
        fn = {'params': params,
              'body': branch_body(alts) + [('return', V('x'))]}
        if param_types is not None:
            fn['param_types'] = param_types
        return base(functions={'f': fn},
                    prep_call=('f', [10] * 66, 0))

    expect_ok_hash("prep_call注釈互いに素33枝ガード+"
                   "バイト不変: funits/int仮引数",
                   prep_call_prog(['funits', 'int'] * 33),
                   BASELINE['prep33_ann_fu'])
    expect_error("prep_call注釈互いに素33枝: frames/int仮引数"
                 "の戻り値CVT格納",
                 "TH104",
                 prep_call_prog(['frames', 'int'] * 33))
    expect_ok("残FAIL: prep_call注釈なし互いに素33枝 "
              "(生値境界の推論型は適用しない)",
              prep_call_prog(None))

    # --- 保持上限そのもの ---
    # compiler22: 端点・代替上限は256へ拡張されたため、
    # 上限値の期待を追随する (分母は不変)。
    check("保持上限は端点256・代替256・総可能性16,384",
          (gen._UNION_MAX_EPS, gen._UNION_MAX_ALTS,
           gen._UNION_MAX_POSS) == (256, 256, 16384))
    part65 = gen._alts_part([('param', i) for i in range(65)])
    check("代替65個コピー part は和集合形式",
          gen._is_union_part(part65)
          and len(part65[0]) == 65
          and len(part65[1][1]) == 65)
    part128 = gen._alts_part([('param', i) for i in range(128)])
    check("代替128個コピー part は和集合形式",
          gen._is_union_part(part128)
          and len(part128[0]) == 128
          and len(part128[1][1]) == 128)
    # compiler22: 代替129個は和集合形式で保持される。
    part129 = gen._alts_part([('param', i) for i in range(129)])
    check("代替129個コピー part は和集合形式",
          gen._is_union_part(part129)
          and len(part129[0]) == 129
          and len(part129[1][1]) == 129)

    # --- 残FAIL の明示 (意図的受理) ---
    # compiler22: 旧残FAIL2件は上限拡張で TH104 になる。
    expect_error("互いに素65枝戻り値: y frames",
                 "TH104", disjoint(65, USE_FR))
    expect_error("枝違いコピー129代替戻り値: y frames",
                 "TH104", copy_prog(129, USE_FR))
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
