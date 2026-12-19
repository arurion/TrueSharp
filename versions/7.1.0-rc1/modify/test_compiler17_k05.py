#!/usr/bin/env python3
"""compiler17: K05 代替和集合形式による互いに素枝の追跡。

compiler13 の残FAIL「互いに素な枝が多く、代替ごとに少なく
とも1端点を残す横断集合が射影上限 (和集合5端点・最終制約
6端点) を超える形は未追跡 (互いに素5枝の条件書込み、
互いに素7枝の戻り値)」を閉じる。和集合・最終値選言を
端点全体へ展開すると可能性数が爆発するため、代替 part 列を
展開せず和集合形式のまま保持し、呼出側適用・シグネチャ
代入・prep_call 注釈剪定では代替ごとに処理する。各代替
part はその代替の可能性集合の上位集合であり、和集合も
上位集合であるため誤拒否しない方向の近似である。端点数
16・代替64・総可能性16,384の上限を超える形は従来の射影
弱化へ倒し、残FAILとして明示する。未知書込みが最終値と
して残る経路、注釈なし素通り、prep_call 生値境界の注釈
なし推論型、raw asm 内は意図的受理として残す。生成バイト
列は不変 (代表5件の payload ハッシュを compiler17 開始
時点の値で固定)。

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



def disjoint_parts(n):
    pairs = [(NAMES[2 * i], NAMES[2 * i + 1]) for i in range(n)]
    alts = [BIN('*', V(a), V(b)) for a, b in pairs]
    params = [x for pair in pairs for x in pair]
    args = []
    for _a, _b in pairs:
        args += [FU, INT]
    return alts, params, args


def main() -> int:
    # --- 互いに素5・6枝の条件書込み (旧残FAIL) ---
    expect_error("互いに素5枝条件書込み: 呼出前px・g frames",
                 "TH104", disjoint(5, USE_FR, cond_g=True))
    expect_ok("互いに素5枝条件書込みガード: g funits",
              disjoint(5, USE_FU, cond_g=True))
    expect_ok("互いに素5枝条件書込みガード: g px",
              disjoint(5, USE_PX, cond_g=True))
    expect_error("互いに素6枝条件書込み: 呼出前px・g frames",
                 "TH104", disjoint(6, USE_FR, cond_g=True))
    expect_ok("互いに素6枝条件書込みガード: g funits",
              disjoint(6, USE_FU, cond_g=True))

    # --- 互いに素7・8枝の戻り値 (旧残FAIL) ---
    expect_error("互いに素7枝戻り値: y frames",
                 "TH104", disjoint(7, USE_FR))
    expect_ok("互いに素7枝戻り値ガード: y funits",
              disjoint(7, USE_FU))
    expect_error("互いに素8枝戻り値: y frames",
                 "TH104", disjoint(8, USE_FR))
    expect_ok("互いに素8枝戻り値ガード: y funits",
              disjoint(8, USE_FU))

    # --- 枝ごとに型が違う場合の受理ガード ---
    # 有効な枝の1つが frames*int、他は funits*int、呼出前 px。
    alts, params, args = disjoint_parts(5)
    mixed = list(args)
    mixed[2] = FR
    for name, use in (("frames", USE_FR), ("funits", USE_FU),
                      ("px", USE_PX)):
        expect_ok(f"混在互いに素5枝条件書込みガード: g {name}",
                  fn_g(branch_body(alts, dst='g'), mixed,
                       params=tuple(params), pre=[D('w', V('g'))],
                       post=[USE_PX('w'), use('g')]))
    expect_error("混在互いに素5枝条件書込み: g int",
                 "TH104",
                 fn_g(branch_body(alts, dst='g'), mixed,
                      params=tuple(params), pre=[D('w', V('g'))],
                      post=[USE_PX('w'), USE_INT('g')]))

    # --- 推移的呼出・呼出戻り・複数return・変数実引数 ---
    extra = {'hh': {'params': params,
                    'body': branch_body(alts, dst='g')}}
    call_h = [('exprpop',
               ('call', 'hh', [V(x) for x in params])),
              ('returnvoid',)]
    expect_error("推移的互いに素5枝条件書込み: g frames",
                 "TH104",
                 fn_g(call_h, args, params=tuple(params),
                      pre=[D('w', V('g'))],
                      post=[USE_PX('w'), USE_FR('g')],
                      extra_fns=extra))
    expect_ok("推移的互いに素5枝条件書込みガード: g funits",
              fn_g(call_h, args, params=tuple(params),
                   pre=[D('w', V('g'))],
                   post=[USE_PX('w'), USE_FU('g')],
                   extra_fns=extra))
    alts7, params7, args7 = disjoint_parts(7)
    extra7 = {'hh': {'params': params7,
                     'body': branch_body(alts7)
                     + [('return', V('x'))]}}
    callret = [('if', COND,
                [A('g', ('call', 'hh',
                         [V(x) for x in params7]))], None),
               ('returnvoid',)]
    expect_error("呼出戻り互いに素7枝: 呼出前px・g frames",
                 "TH104",
                 fn_g(callret, args7, params=tuple(params7),
                      pre=[D('w', V('g'))],
                      post=[USE_PX('w'), USE_FR('g')],
                      extra_fns=extra7))
    expect_ok("呼出戻り互いに素7枝ガード: g funits",
              fn_g(callret, args7, params=tuple(params7),
                   pre=[D('w', V('g'))],
                   post=[USE_PX('w'), USE_FU('g')],
                   extra_fns=extra7))
    inner = [('return', alts7[-1])]
    for alt in reversed(alts7[1:-1]):
        inner = [('if', COND, [('return', alt)], inner)]
    multiret = [('if', COND, [('return', alts7[0])], inner)]
    expect_error("複数return互いに素7枝: y frames",
                 "TH104",
                 base(prep_stmts=[D('y', ('call', 'f', args7)),
                                  USE_FR('y')],
                      functions={'f': {'params': params7,
                                       'body': multiret}}))
    expect_ok("複数return互いに素7枝ガード: y funits",
              base(prep_stmts=[D('y', ('call', 'f', args7)),
                               USE_FU('y')],
                   functions={'f': {'params': params7,
                                    'body': multiret}}))
    pre = [D('w', V('g'))] + [
        D('a%d' % i, FU if i % 2 == 0 else INT)
        for i in range(10)]
    varargs = [V('a%d' % i) for i in range(10)]
    expect_error("変数実引数互いに素5枝条件書込み: g frames",
                 "TH104",
                 fn_g(branch_body(alts, dst='g'), varargs,
                      params=tuple(params), pre=pre,
                      post=[USE_PX('w'), USE_FR('g')]))
    expect_ok("変数実引数互いに素5枝条件書込みガード: "
              "g funits",
              fn_g(branch_body(alts, dst='g'), varargs,
                   params=tuple(params), pre=pre,
                   post=[USE_PX('w'), USE_FU('g')]))

    # --- prep_call 注釈アンカー (和集合形式の剪定) ---
    def prep_call_prog(param_types):
        fn = {'params': params7,
              'body': branch_body(alts7) + [('return', V('x'))]}
        if param_types is not None:
            fn['param_types'] = param_types
        return base(functions={'f': fn},
                    prep_call=('f', [10] * 14, 0))

    expect_ok("prep_call注釈互いに素7枝: funits/int仮引数",
              prep_call_prog(['funits', 'int'] * 7))
    expect_error("prep_call注釈互いに素7枝: frames/int仮引数"
                 "の戻り値CVT格納",
                 "TH104",
                 prep_call_prog(['frames', 'int'] * 7))
    expect_ok("残FAIL: prep_call注釈なし互いに素7枝 "
              "(生値境界の推論型は適用しない)",
              prep_call_prog(None))

    # --- 残FAIL の明示 (意図的受理) ---
    # compiler18: 端点上限16→32で互いに素10枝は追跡対象に
    # なったため TH104 期待へ追随する (残FAILは compiler18
    # テストの互いに素18枝で明示)。
    expect_error("互いに素10枝戻り値: y frames (compiler18)",
                 "TH104", disjoint(10, USE_FR))
    expect_ok("残FAIL: 未知書込みが残る条件付き最終値",
              fn_g([('if', COND, [('raw', b'\x00')],
                     [A('g', BIN('*', V('p'), V('q')))]),
                    ('returnvoid',)],
                   [FU, INT], use=USE_FR))
    expect_ok("残FAIL: 注釈なし lit のみの単位不一致",
              base(prep_stmts=[D('a', ('lit', 100)),
                               D('b', BIN('+', V('a'),
                                          ('lit', 10)))]))

    # --- 生成バイト不変 (開始時点ハッシュ) ---
    baseline = {
        'disjoint5_cond_fu':
            'f01d2d8e164be835884ed4e537147525b60895a0d011d'
            '3e1b20a206edee1f8fb',
        'disjoint5_cond_px':
            '17d86be36ece44507ce35f09b5f0279623bad2a956c2'
            '11254f19c29c5f19c752',
        'disjoint6_cond_fu':
            '6bb9db34425ab696172f862f29a4446798abf4514706'
            'b2a1520cfe670681e162',
        'disjoint7_ret_fu':
            'b1df4d6cfce52b38ff548511300fb0eb17a9abdaf8f8'
            '99674f58023b04a2f150',
        'disjoint8_ret_fu':
            '0fa48950eaf2b37b4c0dd29e4bc235973f7c0507bcd'
            'bf06113fd03a04f14a3f9',
    }
    progs = {
        'disjoint5_cond_fu': disjoint(5, USE_FU, cond_g=True),
        'disjoint5_cond_px': disjoint(5, USE_PX, cond_g=True),
        'disjoint6_cond_fu': disjoint(6, USE_FU, cond_g=True),
        'disjoint7_ret_fu': disjoint(7, USE_FU),
        'disjoint8_ret_fu': disjoint(8, USE_FU),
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
