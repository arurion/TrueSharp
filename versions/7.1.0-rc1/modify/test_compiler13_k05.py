#!/usr/bin/env python3
"""compiler13: K05 上限超過選言の射影弱化による残FAIL縮小。

compiler12 の残FAIL「代替7つ以上の条件書込み等、端点数・
可能性数・作業量の上限を超える選言制約の未追跡範囲」を、
可能性集合の上位集合への弱化のみで縮小する。和集合・結合・
シグネチャ代入・局所制約射影が上限を超える場合は自由 part
や None へ潰さず、端点部分集合への射影 (落とした端点は
自由) へ弱める。最終値選言の全部分集合構築が作業量上限を
超える場合は、部分集合を小さくする代わりに最大6端点の
部分集合を代替 part の被覆で順位付けし、密度の小さい
射影制約を選ぶ。いずれも元の可能性集合の上位集合であり、
誤拒否しない方向の近似である。

未知書込みが最終値として残る経路、注釈なし素通り、
prep_call 生値境界、raw asm 内は意図的受理として残す。
互いに素な枝が多く横断集合が射影上限を超える形
(互いに素5枝の条件書込み・7枝の戻り値) は compiler17 で
追跡できるようになったため TH104 期待へ追随した。
生成バイト列は不変 (代表6件の payload ハッシュを
compiler13 開始時点の値で固定)。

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
USE_INT = lambda n: USE(n, INT)                # noqa: E731
USE_FR = lambda n: USE(n, FR)                  # noqa: E731
NAMES = ['q', 'r', 's', 't', 'u', 'v', 'w', 'a', 'b', 'c',
         'd', 'e', 'h', 'i', 'j', 'k', 'l', 'm', 'n', 'o']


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


def fn_g(body, args, use=USE_PX, prep=None, pre=None, post=None,
         params=('p', 'q'), extra_fns=None):
    stmts = (pre or []) + [('exprpop', ('call', 'f', args))] + (
        post if post is not None else [use('g')])
    functions = {'f': {'params': list(params), 'body': body}}
    if extra_fns:
        functions.update(extra_fns)
    return base(prep_stmts=prep if prep is not None else [D0('g')],
                functions=functions,
                glyphs=[glyph(stmts)])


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


def altn(n, use, cond_g=False):
    """代替 n 個の算術枝違い (p*q/p*r/.../q*r)。"""
    names = NAMES[:n - 1]
    alts = [BIN('*', V('p'), V(x)) for x in names] + [
        BIN('*', V('q'), V('r'))]
    params = ['p'] + names
    args = [FU] + [INT] * len(names)
    if cond_g:
        return fn_g(branch_body(alts, dst='g'), args,
                    params=tuple(params), pre=[D('w', V('g'))],
                    post=[USE_PX('w'), use('g')])
    return base(prep_stmts=[D('y', ('call', 'f', args)), use('y')],
                functions={'f': {'params': params,
                                 'body': branch_body(alts)
                                 + [('return', V('x'))]}})


def disjoint(n, use, cond_g=False):
    """互いに素な積 n 枝 (q*r/s*t/u*v/...) の枝違い。"""
    pairs = [(NAMES[2 * i], NAMES[2 * i + 1]) for i in range(n)]
    alts = [BIN('*', V(a), V(b)) for a, b in pairs]
    params = [x for pair in pairs for x in pair]
    args = []
    for _a, _b in pairs:
        args += [FU, INT]
    if cond_g:
        return fn_g(branch_body(alts, dst='g'), args,
                    params=tuple(params), pre=[D('w', V('g'))],
                    post=[USE_PX('w'), use('g')])
    return base(prep_stmts=[D('y', ('call', 'f', args)), use('y')],
                functions={'f': {'params': params,
                                 'body': branch_body(alts)
                                 + [('return', V('x'))]}})


def alt_params(n):
    names = NAMES[:n - 1]
    alts = [BIN('*', V('p'), V(x)) for x in names] + [
        BIN('*', V('q'), V('r'))]
    return alts, ['p'] + names


def main() -> int:
    # --- 代替6つ以上の条件書込み・戻り値 (射影弱化) ---
    expect_error("代替6条件書込み: 呼出前px・g frames",
                 "TH104", altn(6, USE_FR, cond_g=True))
    expect_ok("代替6条件書込みガード: g funits",
              altn(6, USE_FU, cond_g=True))
    expect_ok("代替6条件書込みガード: g px",
              altn(6, USE_PX, cond_g=True))
    expect_error("代替7条件書込み: 呼出前px・g frames",
                 "TH104", altn(7, USE_FR, cond_g=True))
    expect_ok("代替7条件書込みガード: g funits",
              altn(7, USE_FU, cond_g=True))
    expect_ok("代替7条件書込みガード: g px",
              altn(7, USE_PX, cond_g=True))
    expect_error("代替7戻り値: y px", "TH104", altn(7, USE_PX))
    expect_ok("代替7戻り値ガード: y funits", altn(7, USE_FU))
    expect_ok("代替7戻り値ガード: y int", altn(7, USE_INT))
    expect_error("代替10条件書込み: 呼出前px・g frames",
                 "TH104", altn(10, USE_FR, cond_g=True))
    expect_ok("代替10条件書込みガード: g funits",
              altn(10, USE_FU, cond_g=True))
    expect_error("代替10戻り値: y px", "TH104", altn(10, USE_PX))
    expect_ok("代替10戻り値ガード: y int", altn(10, USE_INT))

    # --- 互いに素な枝 (横断集合への射影) ---
    expect_error("互いに素4枝条件書込み: 呼出前px・g frames",
                 "TH104", disjoint(4, USE_FR, cond_g=True))
    expect_ok("互いに素4枝条件書込みガード: g funits",
              disjoint(4, USE_FU, cond_g=True))
    expect_ok("互いに素4枝条件書込みガード: g px",
              disjoint(4, USE_PX, cond_g=True))
    expect_error("互いに素5枝戻り値: y frames",
                 "TH104", disjoint(5, USE_FR))
    expect_ok("互いに素5枝戻り値ガード: y funits",
              disjoint(5, USE_FU))
    expect_error("互いに素6枝戻り値: y frames",
                 "TH104", disjoint(6, USE_FR))
    expect_ok("互いに素6枝戻り値ガード: y funits",
              disjoint(6, USE_FU))

    # --- 推移的呼出・呼出戻り・中間大域経由 ---
    alts, params = alt_params(7)
    args = [FU] + [INT] * (len(params) - 1)
    call_h = [('exprpop',
               ('call', 'h', [V(x) for x in params])),
              ('returnvoid',)]
    extra = {'h': {'params': params,
                   'body': branch_body(alts, dst='g')}}
    expect_error("推移的代替7条件書込み: 呼出前px・g frames",
                 "TH104",
                 fn_g(call_h, args, params=tuple(params),
                      pre=[D('w', V('g'))],
                      post=[USE_PX('w'), USE_FR('g')],
                      extra_fns=extra))
    expect_ok("推移的代替7条件書込みガード: g funits",
              fn_g(call_h, args, params=tuple(params),
                   pre=[D('w', V('g'))],
                   post=[USE_PX('w'), USE_FU('g')],
                   extra_fns=extra))
    expect_ok("推移的代替7条件書込みガード: g px",
              fn_g(call_h, args, params=tuple(params),
                   pre=[D('w', V('g'))],
                   post=[USE_PX('w'), USE_PX('g')],
                   extra_fns=extra))
    callret = [('if', COND,
                [A('g', ('call', 'h',
                         [V(x) for x in params]))], None),
               ('returnvoid',)]
    extra_ret = {'h': {'params': params,
                       'body': branch_body(alts)
                       + [('return', V('x'))]}}
    expect_error("呼出戻り代替7条件書込み: 呼出前px・g frames",
                 "TH104",
                 fn_g(callret, args, params=tuple(params),
                      pre=[D('w', V('g'))],
                      post=[USE_PX('w'), USE_FR('g')],
                      extra_fns=extra_ret))
    expect_ok("呼出戻り代替7条件書込みガード: g funits",
              fn_g(callret, args, params=tuple(params),
                   pre=[D('w', V('g'))],
                   post=[USE_PX('w'), USE_FU('g')],
                   extra_fns=extra_ret))
    alts8, params8 = alt_params(8)
    args8 = [FU] + [INT] * (len(params8) - 1)
    inter = branch_body(alts8, dst='g2')[:-1] + [
        A('g', V('g2')), ('returnvoid',)]
    expect_error("中間大域代替8: 呼出前g2 px・g frames",
                 "TH104",
                 fn_g(inter, args8, params=tuple(params8),
                      prep=[D0('g'), D0('g2')],
                      pre=[D('w', V('g2'))],
                      post=[USE_PX('w'), USE_FR('g')]))
    expect_ok("中間大域代替8ガード: g funits",
              fn_g(inter, args8, params=tuple(params8),
                   prep=[D0('g'), D0('g2')],
                   pre=[D('w', V('g2'))],
                   post=[USE_PX('w'), USE_FU('g')]))
    expect_ok("中間大域代替8ガード: g px",
              fn_g(inter, args8, params=tuple(params8),
                   prep=[D0('g'), D0('g2')],
                   pre=[D('w', V('g2'))],
                   post=[USE_PX('w'), USE_PX('g')]))

    # --- 入れ子算術枝・積和・多因子積 ---
    nest_names = [x for x in NAMES if x != 'q'][:7]
    nest_alts = [BIN('*', BIN('*', V('p'), V(x)), V('q'))
                 for x in nest_names]
    nest_params = ['p', 'q'] + nest_names
    nest_args = [FU, INT] + [INT] * len(nest_names)
    expect_error("入れ子代替7条件書込み: 呼出前px・g frames",
                 "TH104",
                 fn_g(branch_body(nest_alts, dst='g'), nest_args,
                      params=tuple(nest_params),
                      pre=[D('w', V('g'))],
                      post=[USE_PX('w'), USE_FR('g')]))
    expect_ok("入れ子代替7条件書込みガード: g funits",
              fn_g(branch_body(nest_alts, dst='g'), nest_args,
                   params=tuple(nest_params),
                   pre=[D('w', V('g'))],
                   post=[USE_PX('w'), USE_FU('g')]))
    pairs = [(NAMES[2 * i], NAMES[2 * i + 1]) for i in range(7)]
    expr = BIN('*', V(pairs[0][0]), V(pairs[0][1]))
    for a, b in pairs[1:]:
        expr = BIN('+', expr, BIN('*', V(a), V(b)))
    sp_params = [x for pair in pairs for x in pair]
    sp_args = []
    for _a, _b in pairs:
        sp_args += [FU, INT]
    expect_error("積和7条件書込み: 呼出前px・g frames",
                 "TH104",
                 fn_g([('if', COND, [A('g', expr)], None),
                       ('returnvoid',)], sp_args,
                      params=tuple(sp_params),
                      pre=[D('w', V('g'))],
                      post=[USE_PX('w'), USE_FR('g')]))
    expect_ok("積和7条件書込みガード: g funits",
              fn_g([('if', COND, [A('g', expr)], None),
                    ('returnvoid',)], sp_args,
                   params=tuple(sp_params),
                   pre=[D('w', V('g'))],
                   post=[USE_PX('w'), USE_FU('g')]))
    factors = ['p'] + NAMES[:9]
    prod = V(factors[0])
    for x in factors[1:]:
        prod = BIN('*', prod, V(x))
    expect_error("10因子積条件書込み: 呼出前px・g int",
                 "TH104",
                 fn_g([('if', COND, [A('g', prod)], None),
                       ('returnvoid',)],
                      [FU] + [INT] * 9,
                      params=tuple(factors),
                      pre=[D('w', V('g'))],
                      post=[USE_PX('w'), USE_INT('g')]))
    expect_ok("10因子積条件書込みガード: g funits",
              fn_g([('if', COND, [A('g', prod)], None),
                    ('returnvoid',)],
                   [FU] + [INT] * 9,
                   params=tuple(factors),
                   pre=[D('w', V('g'))],
                   post=[USE_PX('w'), USE_FU('g')]))

    # --- 残FAIL の明示 (意図的受理) ---
    # compiler17: 互いに素5枝条件書込み・7枝戻り値は代替
    # 和集合形式の保持で追跡できるようになったため、旧
    # 残FAIL 2件は TH104 期待へ追随する (分母不変)。
    expect_error("互いに素5枝条件書込み "
                 "(compiler17で追跡)",
                 "TH104", disjoint(5, USE_FR, cond_g=True))
    expect_error("互いに素7枝戻り値 "
                 "(compiler17で追跡)",
                 "TH104", disjoint(7, USE_FR))
    expect_ok("残FAIL: 未知書込みが残る条件付き最終値",
              fn_g([('if', COND, [('raw', b'\x00')],
                     [A('g', BIN('*', V('p'), V('q')))]),
                    ('returnvoid',)],
                   [FU, INT], use=USE_FR))
    expect_ok("残FAIL: 注釈なし lit のみの単位不一致",
              base(prep_stmts=[D('a', ('lit', 100)),
                               D('b', BIN('+', V('a'),
                                          ('lit', 10)))]))
    loop_self = [('while', COND,
                  [A('g', BIN('*', V('g'), V('q')))]),
                 ('returnvoid',)]
    expect_ok("残FAIL: prep_call 生値境界の再代入局所",
              base(prep_stmts=[D0('g')],
                   functions={'f': {'params': ['p', 'q'],
                                    'body': loop_self}},
                   prep_call=('f', [10, 10], None)))

    # --- 生成バイト不変 (開始時点ハッシュ) ---
    baseline = {
        'alt7_cond_fu':
            '234ddbee0f48966b4faca79211093bbb6523c547d879c'
            '458458324c9317ff584',
        'alt6_cond_fu':
            '1bf36bf7791ec78ba4e83aa92974b0d8de7f54ba423b'
            '6562d4117e9d5b54b009',
        'alt8_ret_fu':
            '91373de538e0a5fb57724e84076a8ab50b4bd3336704d'
            'c9a46b925961d6d9cb0',
        'disjoint4_cond_fu':
            'fbf0fd2e7abb2dbc15dbe089c1af499793296cd1ca391'
            '31b063c7313899616f2',
        'disjoint5_ret_fu':
            '988121e50659c38698d7083e2bf5e90268dc2529d4f00'
            '584cf0ece12978f02fb',
        # compiler23: raw_mul_px 形は TH104 になるため、
        # 型の合う raw_mul_fu 形 (compiler23 開始時点ハッシュ)
        # へ替える (分母不変)。
        'raw_mul_fu':
            '562d8e42cdc0e5938c67d4ce3164e3d965294419b62138a0'
            'b6536d1b8cd15da2',
    }
    progs = {
        'alt7_cond_fu': altn(7, USE_FU, cond_g=True),
        'alt6_cond_fu': altn(6, USE_FU, cond_g=True),
        'alt8_ret_fu': altn(8, USE_FU),
        'disjoint4_cond_fu': disjoint(4, USE_FU, cond_g=True),
        'disjoint5_ret_fu': disjoint(5, USE_FU),
        'raw_mul_fu': fn_g(
            [('raw', b'\x00'),
             A('g', BIN('*', V('p'), V('q'))),
             ('returnvoid',)], [FU, INT], use=USE_FU),
    }
    for name, prog in progs.items():
        payload = gen.generate_payload(FONT, mp.ModifyConfig(),
                                       prog)
        digest = hashlib.sha256(
            repr(payload).encode()).hexdigest()
        check(f"生成バイト不変: {name}",
              digest == baseline[name], f"({digest[:12]}…)")

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
