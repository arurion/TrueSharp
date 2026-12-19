#!/usr/bin/env python3
"""compiler18: K05 代替和集合保持上限の拡張と枝違いコピー。

compiler17 の残FAIL「代替和集合として保持する上限
(端点16・代替64・総可能性16,384) を超える形は射影弱化の
範囲を超える分が未追跡 (互いに素10枝の戻り値で実測)」の
うち、端点数だけが上限を超える形を閉じる。保持・消費とも
代替ごとの処理であり作業量は代替数・総可能性数と
端点数×代替数に比例する一方、端点全体への展開は消費側で
可能性数上限により打ち切るため、端点上限を16から32へ
広げても代替64・総可能性16,384が作業量を抑える。あわせて
代替端点6〜32個の枝違いコピー part を、展開せず各代替
端点との対角 part の和集合形式として保持する (展開した
可能性集合と等しい)。

上限を超える形 (互いに素18枝の戻り値・代替33個のコピー)、
未知書込みが最終値として残る経路、注釈なし素通り、
prep_call 生値境界の注釈なし推論型は意図的受理として残す。
生成バイト列は不変 (代表8件の payload ハッシュを
compiler18 開始時点の値で固定)。

失敗は FAIL 明示・非0終了。
"""
from __future__ import annotations

import hashlib
import itertools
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
NAMES = ['q', 'r', 's', 't', 'u', 'v', 'w', 'a', 'b', 'c',
         'd', 'e', 'h', 'i', 'j', 'k', 'l', 'm', 'n', 'o'] + \
    ['p%d' % i for i in range(60)]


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


def disjoint_parts(n):
    pairs = [(NAMES[2 * i], NAMES[2 * i + 1]) for i in range(n)]
    alts = [BIN('*', V(a), V(b)) for a, b in pairs]
    params = [x for pair in pairs for x in pair]
    args = []
    for _a, _b in pairs:
        args += [FU, ('lit', 3, 'int')]
    return alts, params, args


def disjoint(n, use, cond_g=False):
    """互いに素な積 n 枝 (q*r/s*t/u*v/...) の枝違い。"""
    alts, params, args = disjoint_parts(n)
    if cond_g:
        return fn_g(branch_body(alts, dst='g'), args,
                    params=tuple(params), pre=[D('w', V('g'))],
                    post=[USE_PX('w'), use('g')])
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
    return fn_g(branch_body([V(x) for x in names], dst='g'),
                [FU] * n, params=tuple(names),
                pre=[D('w', V('g'))],
                post=[USE_PX('w'), use('g')])


def main() -> int:
    # --- 互いに素9〜15枝の戻り値 (旧残FAILは10枝) ---
    for n in (9, 10, 12, 15):
        expect_error(f"互いに素{n}枝戻り値: y frames",
                     "TH104", disjoint(n, USE_FR))
        expect_ok(f"互いに素{n}枝戻り値ガード: y funits",
                  disjoint(n, USE_FU))

    # --- 互いに素10・15枝の条件書込み ---
    for n in (10, 15):
        expect_error(f"互いに素{n}枝条件書込み: 呼出前px・"
                     "g frames",
                     "TH104", disjoint(n, USE_FR, cond_g=True))
        expect_ok(f"互いに素{n}枝条件書込みガード: g funits",
                  disjoint(n, USE_FU, cond_g=True))
        expect_ok(f"互いに素{n}枝条件書込みガード: g px",
                  disjoint(n, USE_PX, cond_g=True))

    # --- 代替20・31個の枝違いコピー ---
    for n in (20, 31):
        expect_error(f"枝違いコピー{n}代替戻り値: y frames",
                     "TH104", copy_prog(n, USE_FR))
        expect_ok(f"枝違いコピー{n}代替戻り値ガード: y funits",
                  copy_prog(n, USE_FU))
    expect_error("枝違いコピー20代替条件書込み: g frames",
                 "TH104", copy_g(20, USE_FR))
    expect_ok("枝違いコピー20代替条件書込みガード: g funits",
              copy_g(20, USE_FU))

    # --- 推移的呼出・prep_call 注釈アンカー ---
    alts, params, args = disjoint_parts(12)
    extra = {'hh': {'params': params,
                    'body': branch_body(alts, dst='g')}}
    call_h = [('exprpop',
               ('call', 'hh', [V(x) for x in params])),
              ('returnvoid',)]
    expect_error("推移的互いに素12枝条件書込み: g frames",
                 "TH104",
                 fn_g(call_h, args, params=tuple(params),
                      pre=[D('w', V('g'))],
                      post=[USE_PX('w'), USE_FR('g')],
                      extra_fns=extra))
    expect_ok("推移的互いに素12枝条件書込みガード: g funits",
              fn_g(call_h, args, params=tuple(params),
                   pre=[D('w', V('g'))],
                   post=[USE_PX('w'), USE_FU('g')],
                   extra_fns=extra))

    def prep_call_prog(param_types):
        fn = {'params': params,
              'body': branch_body(alts) + [('return', V('x'))]}
        if param_types is not None:
            fn['param_types'] = param_types
        return base(functions={'f': fn},
                    prep_call=('f', [10] * 24, 0))

    expect_ok("prep_call注釈互いに素12枝: funits/int仮引数",
              prep_call_prog(['funits', 'int'] * 12))
    expect_error("prep_call注釈互いに素12枝: frames/int仮引数"
                 "の戻り値CVT格納",
                 "TH104",
                 prep_call_prog(['frames', 'int'] * 12))
    expect_ok("残FAIL: prep_call注釈なし互いに素12枝 "
              "(生値境界の推論型は適用しない)",
              prep_call_prog(None))

    # --- _alts_part の和集合形式が展開形と等しいこと ---
    eps6 = [('param', i) for i in range(6)]
    part6 = gen._alts_part(eps6)
    check("代替6個コピー part は和集合形式",
          gen._is_union_part(part6) and part6[0] == tuple(eps6))
    materialized = gen._materialize_part(part6, cap=200000)
    brute = set()
    for alt in range(6):
        for assign in itertools.product(gen._ALL_TYPES,
                                        repeat=6):
            brute.add(assign + (assign[alt],))
    check("代替6個コピー part の展開が全探索と一致",
          materialized is not None
          and materialized[0] == tuple(eps6)
          and set(materialized[1]) == brute,
          f"({len(brute)}件)")
    # compiler20: 端点上限64へ拡張したため代替33個は
    # 和集合形式で追跡する (旧残FAILの追随)。
    check("代替33個コピー part は和集合形式 (compiler20)",
          gen._is_union_part(
              gen._alts_part([('param', i) for i in range(33)])))
    part5 = gen._alts_part([('param', i) for i in range(5)])
    check("代替5個コピー part は従来の展開形のまま",
          not gen._is_union_part(part5)
          and len(part5[1]) == 10505)

    # --- 残FAIL の明示 (意図的受理) ---
    # compiler20: 端点上限64へ拡張したため互いに素18枝・
    # 代替33個コピーは TH104 になる (旧残FAILの追随。
    # 新しい上限超えは test_compiler20_k05.py で明示)。
    expect_error("互いに素18枝戻り値 (compiler20で追跡)",
                 "TH104", disjoint(18, USE_FR))
    expect_error("枝違いコピー33代替戻り値 (compiler20で追跡)",
                 "TH104", copy_prog(33, USE_FR))
    expect_ok("残FAIL: 未知書込みが残る条件付き最終値",
              fn_g([('if', COND, [('raw', b'\x00')],
                     [A('g', BIN('*', V('p'), V('q')))]),
                    ('returnvoid',)],
                   [FU, ('lit', 3, 'int')], use=USE_FR))
    expect_ok("残FAIL: 注釈なし lit のみの単位不一致",
              base(prep_stmts=[D('a', ('lit', 100)),
                               D('b', BIN('+', V('a'),
                                          ('lit', 10)))]))

    # --- 生成バイト不変 (開始時点ハッシュ) ---
    baseline = {
        'disjoint9_ret_fu':
            '86ff002220fccebcb0f2ddbcc2edfc5f33cbb69c2eb620e6'
            '08ac6e7855c456e6',
        'disjoint10_ret_fu':
            '2b97267183c1fa1f01014d996c1818f9be5bcdc00ade9'
            'e81dba2ca9aa5a48990',
        'disjoint12_ret_fu':
            '8e1f045bb2da291a866c517125eefd51fc984dbfe0a3f'
            '1f71421793ee2e551f5',
        'disjoint15_ret_fu':
            '9d5241ef7f01d81369106a9daeda34a76d8202250ef34'
            '3844c40fbe88e51ead8',
        'disjoint10_cond_fu':
            '2474cbed9fa7f5d2644ce2822ed2b56dc127e6d8b3f22'
            '143df011498421fd887',
        'disjoint15_cond_fu':
            '61c0bbc011b6bb791e62f38197f526fccdee166637602'
            '301616bc88206585e04',
        'copy20_ret_fu':
            '49af5e73edf1f0cfd3297f25dfedcd09132e08bfec513'
            'c7dde6ad41dfaa21f52',
        'copy20_cond_fu':
            '96b0b2cbd6584c518d27c1148ed2c81b8ad299094691594'
            '57f7f82399458cc01',
    }
    progs = {
        'disjoint9_ret_fu': disjoint(9, USE_FU),
        'disjoint10_ret_fu': disjoint(10, USE_FU),
        'disjoint12_ret_fu': disjoint(12, USE_FU),
        'disjoint15_ret_fu': disjoint(15, USE_FU),
        'disjoint10_cond_fu': disjoint(10, USE_FU, cond_g=True),
        'disjoint15_cond_fu': disjoint(15, USE_FU, cond_g=True),
        'copy20_ret_fu': copy_prog(20, USE_FU),
        'copy20_cond_fu': copy_g(20, USE_FU),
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
