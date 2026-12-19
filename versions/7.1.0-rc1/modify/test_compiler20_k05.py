#!/usr/bin/env python3
"""compiler20: K05 代替和集合保持上限の拡張 (端点32→64)。

compiler19 残FAIL「K05 代替和集合保持上限超過・未知書込み
最終値・注釈なし素通り等」のうち、保持上限超過の範囲を
前進させる。端点上限だけを32から64へ広げる (代替64・
総可能性16,384は不変)。あわせて消費側のうち端点数に
比例しない作業 (最終値射影の自明判定・構築、遅延制約
評価の変数対走査、呼出側射影の見積り・自由展開、被覆
候補生成の集合再構築) を意味論不変で抑える。これらが
無いと互いに素30枝の受理ガードは単発実測で30秒台に
なる (compiler20 報告参照)。

上限を超える形 (互いに素33枝の戻り値・代替65個の
コピー)、未知書込みが最終値として残る経路、注釈なし
素通り、prep_call 生値境界の注釈なし推論型は意図的
受理として残す。生成バイト列は不変 (代表10件の
payload ハッシュを compiler20 開始時点の値で固定し、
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


# 生成バイト不変 (compiler20 開始時点の payload ハッシュ)。
BASELINE = {
    'disjoint18_ret_fu':
        '554b4fd3801aa0c9d1249fd962d7ccb05d811a23cb06eae6'
        'ae9239aff9e3d0e9',
    'disjoint24_ret_fu':
        '5a853b391e16527952ab1eb41464370576ae635695243990'
        'be7e89d5213236f4',
    'disjoint30_ret_fu':
        'ed7ea0e4c1302e01cfa70bb525df6b9cf2d2840e53734fc86'
        'efb84915664808a',
    'disjoint31_ret_fu':
        '06014190d20d7abe81c873e51201afd4f8de1ea687de677a'
        '355046d36682518e',
    'disjoint18_cond_fu':
        '947b0ba8ba785cef47d2a713b7af44398e8ed7e37637ce139'
        '10d145ba54d818f',
    'disjoint24_cond_fu':
        '3b5f30e8d9cdef3a3421ab1e69128fbca7b2058b70377d559'
        'db28e881e27a12e',
    'copy33_ret_fu':
        '28178a0998f5986a99c9e2a1e4d731ccef37072b2972b3ad0'
        '380978b30fea312',
    'copy48_ret_fu':
        'e163cdbf536cbea68ea7fa157e6d1743791573d99dd464eb3'
        '6f2f062f5bf6463',
    'copy63_ret_fu':
        '86aa287ef0aaa861c21657edc1b788175a3ec8b8c57a30636'
        '28f4a29c49c900b',
    'copy33_cond_fu':
        '5f714405b0496e82942df56b6fe2126b8bb49de9f61359078'
        '0e6a4b7ed64eb35',
    'trans18_cond_fu':
        '4ac08f146b2f594c26017f521bacd66cd0c78facc076c384b'
        'f5267e3050f7247',
    'prep18_ann_fu':
        'cba14db7cbc6113a9eb05b3a417a4037b30549cdbdd2c477d'
        '5eecd5eeebd7133',
}


def main() -> int:
    # --- 互いに素18〜31枝の戻り値 (旧残FAILは18枝) ---
    for n in (18, 24, 30, 31):
        expect_error(f"互いに素{n}枝戻り値: y frames",
                     "TH104", disjoint(n, USE_FR))
        expect_ok_hash(f"互いに素{n}枝戻り値ガード+バイト不変: "
                       "y funits",
                       disjoint(n, USE_FU),
                       BASELINE[f'disjoint{n}_ret_fu'])

    # --- 互いに素18・24枝の条件書込み ---
    for n in (18, 24):
        expect_error(f"互いに素{n}枝条件書込み: 呼出前px・"
                     "g frames",
                     "TH104", disjoint(n, USE_FR, cond_g=True))
        expect_ok_hash(f"互いに素{n}枝条件書込みガード+"
                       "バイト不変: g funits",
                       disjoint(n, USE_FU, cond_g=True),
                       BASELINE[f'disjoint{n}_cond_fu'])
    expect_ok("互いに素18枝条件書込みガード: g px",
              disjoint(18, USE_PX, cond_g=True))

    # --- 代替33・48・63個の枝違いコピー (旧残FAILは33個) ---
    for n in (33, 48, 63):
        expect_error(f"枝違いコピー{n}代替戻り値: y frames",
                     "TH104", copy_prog(n, USE_FR))
        expect_ok_hash(f"枝違いコピー{n}代替戻り値ガード+"
                       "バイト不変: y funits",
                       copy_prog(n, USE_FU),
                       BASELINE[f'copy{n}_ret_fu'])
    expect_error("枝違いコピー33代替条件書込み: g frames",
                 "TH104", copy_g(33, USE_FR))
    expect_ok_hash("枝違いコピー33代替条件書込みガード+"
                   "バイト不変: g funits",
                   copy_g(33, USE_FU),
                   BASELINE['copy33_cond_fu'])

    # --- 推移的呼出・prep_call 注釈アンカー ---
    alts, params, args = disjoint_parts(18)
    extra = {'hh': {'params': params,
                    'body': branch_body(alts, dst='g')}}
    call_h = [('exprpop',
               ('call', 'hh', [V(x) for x in params])),
              ('returnvoid',)]
    expect_error("推移的互いに素18枝条件書込み: g frames",
                 "TH104",
                 fn_g(call_h, args, params=tuple(params),
                      pre=[D('w', V('g'))],
                      post=[USE_PX('w'), USE_FR('g')],
                      extra_fns=extra))
    expect_ok_hash("推移的互いに素18枝条件書込みガード+"
                   "バイト不変: g funits",
                   fn_g(call_h, args, params=tuple(params),
                        pre=[D('w', V('g'))],
                        post=[USE_PX('w'), USE_FU('g')],
                        extra_fns=extra),
                   BASELINE['trans18_cond_fu'])

    def prep_call_prog(param_types):
        fn = {'params': params,
              'body': branch_body(alts) + [('return', V('x'))]}
        if param_types is not None:
            fn['param_types'] = param_types
        return base(functions={'f': fn},
                    prep_call=('f', [10] * 36, 0))

    expect_ok_hash("prep_call注釈互いに素18枝ガード+"
                   "バイト不変: funits/int仮引数",
                   prep_call_prog(['funits', 'int'] * 18),
                   BASELINE['prep18_ann_fu'])
    expect_error("prep_call注釈互いに素18枝: frames/int仮引数"
                 "の戻り値CVT格納",
                 "TH104",
                 prep_call_prog(['frames', 'int'] * 18))
    expect_ok("残FAIL: prep_call注釈なし互いに素18枝 "
              "(生値境界の推論型は適用しない)",
              prep_call_prog(None))

    # --- 保持上限そのもの ---
    # compiler21: 端点・代替上限は128へ、compiler22 で
    # 256へ拡張されたため、上限値の期待を追随する
    # (分母は不変)。
    check("保持上限は端点256・代替256・総可能性16,384",
          (gen._UNION_MAX_EPS, gen._UNION_MAX_ALTS,
           gen._UNION_MAX_POSS) == (256, 256, 16384))
    part33 = gen._alts_part([('param', i) for i in range(33)])
    check("代替33個コピー part は和集合形式",
          gen._is_union_part(part33)
          and len(part33[0]) == 33
          and len(part33[1][1]) == 33)
    part64 = gen._alts_part([('param', i) for i in range(64)])
    check("代替64個コピー part は和集合形式",
          gen._is_union_part(part64)
          and len(part64[0]) == 64
          and len(part64[1][1]) == 64)
    # compiler21: 代替65個は和集合形式で保持される。
    part65 = gen._alts_part([('param', i) for i in range(65)])
    check("代替65個コピー part は和集合形式",
          gen._is_union_part(part65)
          and len(part65[0]) == 65
          and len(part65[1][1]) == 65)
    part5 = gen._alts_part([('param', i) for i in range(5)])
    check("代替5個コピー part は従来の展開形のまま",
          not gen._is_union_part(part5)
          and len(part5[1]) == 10505)

    # --- 残FAIL の明示 (意図的受理) ---
    # compiler21: 旧残FAIL2件は上限拡張で TH104 になる。
    expect_error("互いに素33枝戻り値: y frames",
                 "TH104", disjoint(33, USE_FR))
    expect_error("枝違いコピー65代替戻り値: y frames",
                 "TH104", copy_prog(65, USE_FR))
    expect_ok("残FAIL: 未知書込みが残る条件付き最終値",
              fn_g([('if', COND, [('raw', b'\x00')],
                     [A('g', BIN('*', V('p'), V('q')))]),
                    ('returnvoid',)],
                   [FU, ('lit', 3, 'int')], use=USE_FR))
    expect_ok("残FAIL: 注釈なし lit のみの単位不一致",
              base(prep_stmts=[D('a', ('lit', 100)),
                               D('b', BIN('+', V('a'),
                                          ('lit', 10)))]))

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
