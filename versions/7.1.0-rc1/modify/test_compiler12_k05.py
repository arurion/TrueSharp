#!/usr/bin/env python3
"""compiler12 B: K05 残FAILの不動点・射影による厳密化。

自己参照書込み・tape 複合代入・推移的呼出のループ繰り返しを
変換テンプレート集合の閉包である不動点代替として、到達定義の
循環 (中間大域・tape・局所のループ内自己参照) を定義ごとの
単調反復で追跡する。代替端点5つは可能性上限の引上げで、
端点7つ以上の最終値選言は最終値端点を含む端点部分集合への
射影制約列で追跡する。未知書込みを入力とする代替は入力型を
自由として評価し、型が確定する後続書込みを追跡する。枝違い
算術結果の戻り値に対する遅延制約射影の誤拒否も修正する。
未知書込みが残る最終値・prep_call 生値境界は残FAILとして
意図的受理を明示する (代替7条件書込みは compiler13 の
射影弱化で追跡できるようになり期待を追随した)。
生成バイト列は不変 (代表5件の payload ハッシュを compiler12
開始時点の値で固定)。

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
COND2 = ('bin', '>', ('ppem',), ('lit', 16, 'int'))
PX = ('lit', 64, 'px')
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
MUL = BIN('*', V('p'), V('q'))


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



def altn(n, use, cond_g=False):
    """代替 n 個の算術枝違い (p*q/p*r/.../q*r)。"""
    names = ['q', 'r', 's', 't', 'u', 'v', 'w'][:n - 1]
    alts = [BIN('*', V('p'), V(x)) for x in names] + [
        BIN('*', V('q'), V('r'))]
    body = [D('x', alts[0])]
    inner = [A('x', alts[-1])]
    for a in reversed(alts[1:-1]):
        inner = [('if', COND, [A('x', a)], inner)]
    body += inner
    params = ['p'] + names
    args = [FU] + [INT] * len(names)
    if cond_g:
        return fn_g([('if', COND, body + [A('g', V('x'))], None),
                     ('returnvoid',)], args,
                    params=tuple(params), pre=[D('w', V('g'))],
                    post=[USE_PX('w'), use('g')])
    return base(prep_stmts=[D('y', ('call', 'f', args)), use('y')],
                functions={'f': {'params': params,
                                 'body': body + [('return',
                                                   V('x'))]}})


def main() -> int:
    # --- 自己参照ループの不動点代替 (入れ子上限) ---
    loop_self = [('while', COND,
                  [A('g', BIN('*', V('g'), V('q')))]),
                 ('returnvoid',)]
    expect_error("ループ自己参照: while g=g*q, 呼出前px・g funits",
                 "TH104",
                 fn_g(loop_self, [FU, INT], pre=[D('x', V('g'))],
                      post=[USE_PX('x'), USE_FU('g')]))
    expect_ok("ループ自己参照ガード: g px",
              fn_g(loop_self, [FU, INT], pre=[D('x', V('g'))],
                   post=[USE_PX('x'), USE_PX('g')]))
    expect_error("ループ自己参照: g int も不一致",
                 "TH104",
                 fn_g(loop_self, [FU, INT], pre=[D('x', V('g'))],
                      post=[USE_PX('x'), USE_INT('g')]))

    def tape_loop(use, final=False):
        body = [('while', COND,
                 [('tcompound', 'gt', ('lit', 0), '*', V('q'))])]
        if not final:
            body += [A('g', ('tread', 'gt', ('lit', 0)))]
        body += [('returnvoid',)]
        post = [USE_PX('x')]
        if final:
            post += [D('y', ('tread', 'gt', ('lit', 0))), use('y')]
        else:
            post += [use('g')]
        return base(
            prep_stmts=[D0('g'), ('tape', 'gt', 4)],
            functions={'f': {'params': ['p', 'q'], 'body': body}},
            glyphs=[glyph([D('x', ('tread', 'gt', ('lit', 0))),
                           ('exprpop', ('call', 'f', [FU, INT]))]
                          + post)])

    expect_error("中間tapeループ: while gt*=q; g=gt[0], g funits",
                 "TH104", tape_loop(USE_FU))
    expect_ok("中間tapeループガード: g px", tape_loop(USE_PX))
    expect_error("tape最終ループ: while gt*=q, gt funits",
                 "TH104", tape_loop(USE_FU, final=True))
    expect_ok("tape最終ループガード: gt px",
              tape_loop(USE_PX, final=True))
    expect_error("中間大域ループ: while g2=g2*q; g=g2, g funits",
                 "TH104",
                 fn_g([('while', COND,
                        [A('g2', BIN('*', V('g2'), V('q')))]),
                       A('g', V('g2')), ('returnvoid',)],
                      [FU, INT], prep=[D0('g'), D0('g2')],
                      pre=[D('x', V('g2'))],
                      post=[USE_PX('x'), USE_FU('g')]))
    expect_ok("中間大域ループガード: g px",
              fn_g([('while', COND,
                     [A('g2', BIN('*', V('g2'), V('q')))]),
                    A('g', V('g2')), ('returnvoid',)],
                   [FU, INT], prep=[D0('g'), D0('g2')],
                   pre=[D('x', V('g2'))],
                   post=[USE_PX('x'), USE_PX('g')]))
    expect_error("呼出ループ: while u{g=g*q}, g funits",
                 "TH104",
                 fn_g([('while', COND,
                        [('exprpop',
                          ('call', 'u', [V('q')]))]),
                       ('returnvoid',)], [FU, INT],
                      pre=[D('x', V('g'))],
                      post=[USE_PX('x'), USE_FU('g')],
                      extra_fns={'u': {
                          'params': ['q'],
                          'body': [A('g', BIN('*', V('g'),
                                              V('q'))),
                                   ('returnvoid',)]}}))
    branch_loop = [('while', COND,
                    [('if', COND2,
                      [A('g', BIN('*', V('g'), V('q')))],
                      [A('g', MUL)])]),
                   ('returnvoid',)]
    expect_error("枝違いループ: while if g=g*q else g=p*q, g int",
                 "TH104",
                 fn_g(branch_loop, [FU, INT],
                      pre=[D('x', V('g'))],
                      post=[USE_PX('x'), USE_INT('g')]))
    expect_ok("枝違いループガード: g funits",
              fn_g(branch_loop, [FU, INT], pre=[D('x', V('g'))],
                   post=[USE_PX('x'), USE_FU('g')]))
    expect_ok("枝違いループガード: g px",
              fn_g(branch_loop, [FU, INT], pre=[D('x', V('g'))],
                   post=[USE_PX('x'), USE_PX('g')]))
    expect_error("複合ループ: while g=g*q; g=g*r, g funits",
                 "TH104",
                 fn_g([('while', COND,
                        [A('g', BIN('*', V('g'), V('q'))),
                         A('g', BIN('*', V('g'), V('r')))]),
                       ('returnvoid',)], [FU, INT, INT],
                      params=('p', 'q', 'r'),
                      pre=[D('x', V('g'))],
                      post=[USE_PX('x'), USE_FU('g')]))
    expect_error("直線自己参照列: g=p; g=g*q ×3, g px",
                 "TH104",
                 fn_g([A('g', V('p'))]
                      + [A('g', BIN('*', V('g'), V('q')))] * 3
                      + [('returnvoid',)], [FU, INT]))

    # --- 代替端点5つ以上 (射影制約・可能性上限) ---
    expect_error("代替5戻り値: x=p*q/.../q*r, y px",
                 "TH104", altn(5, USE_PX))
    expect_ok("代替5戻り値ガード: y funits", altn(5, USE_FU))
    expect_ok("代替5戻り値ガード: y int", altn(5, USE_INT))
    expect_error("代替5条件書込み: 呼出前px・g frames",
                 "TH104", altn(5, USE_FR, cond_g=True))
    expect_ok("代替5条件書込みガード: g funits",
              altn(5, USE_FU, cond_g=True))
    expect_ok("代替5条件書込みガード: g px",
              altn(5, USE_PX, cond_g=True))
    arith5 = [('if', COND,
               [A('g', BIN('*', BIN('*', BIN('*',
                                            BIN('*', V('p'),
                                                V('q')),
                                            V('r')),
                                   V('s')),
                           V('t')))], None),
              ('returnvoid',)]
    expect_error("算術5条件書込み: g=p*q*r*s*t, 呼出前px・g int",
                 "TH104",
                 fn_g(arith5, [FU, INT, INT, INT, INT],
                      params=('p', 'q', 'r', 's', 't'),
                      pre=[D('x', V('g'))],
                      post=[USE_PX('x'), USE_INT('g')]))
    expect_ok("算術5条件書込みガード: g funits",
              fn_g(arith5, [FU, INT, INT, INT, INT],
                   params=('p', 'q', 'r', 's', 't'),
                   pre=[D('x', V('g'))],
                   post=[USE_PX('x'), USE_FU('g')]))
    expect_error("代替6戻り値: y px (射影)",
                 "TH104", altn(6, USE_PX))
    expect_ok("代替6戻り値ガード: y funits", altn(6, USE_FU))
    # 戻り値射影の誤拒否修正: 枝違い算術結果の戻り値は
    # 各枝の制約を連言化せず選言として扱う。
    expect_ok("代替3戻り値ガード: y funits (誤拒否修正)",
              altn(3, USE_FU))
    expect_ok("代替3戻り値ガード: y int (誤拒否修正)",
              altn(3, USE_INT))
    expect_error("代替3戻り値: y px", "TH104", altn(3, USE_PX))

    # --- 未知書込み上書き後の型確定書込み ---
    lerp_g = ('hcall', 'lerp32',
              [V('g'), ('rcvt', 0), INT, INT])
    expect_error("未知後確定: raw; g=lerp32(g,rcvt), g int",
                 "TH104",
                 fn_g([('raw', b'\x00'), A('g', lerp_g),
                       ('returnvoid',)], [FU, INT],
                      use=USE_INT))
    expect_ok("未知後確定ガード: raw; g=lerp32(g,rcvt), g px",
              fn_g([('raw', b'\x00'), A('g', lerp_g),
                    ('returnvoid',)], [FU, INT], use=USE_PX))
    expect_error("未知呼出後確定: u{raw}; g=lerp32(g,rcvt), g int",
                 "TH104",
                 fn_g([('exprpop', ('call', 'u', [V('p')])),
                       A('g', lerp_g), ('returnvoid',)],
                      [FU, INT], use=USE_INT,
                      extra_fns={'u': {
                          'params': ['p'],
                          'body': [('raw', b'\x00'),
                                   ('returnvoid',)]}}))
    # compiler23: WS[] 無し raw (SVTCA) は書込み無しと証明
    # できるため仮引数関係を作るようになり、旧ガード期待を
    # TH104 期待へ改める (分母不変)。
    expect_error("raw後確定: raw; g=p*q, g px (compiler23)",
                 "TH104",
                 fn_g([('raw', b'\x00'), A('g', MUL),
                       ('returnvoid',)], [FU, INT]))

    # --- 残FAIL の明示 (意図的受理) ---
    expect_ok("残FAIL: 未知書込みが残る条件付き最終値",
              fn_g([('if', COND, [('raw', b'\x00')],
                     [A('g', MUL)]), ('returnvoid',)],
                   [FU, INT], use=USE_FR))
    # compiler13 追随: 代替7条件書込みは上限超過選言の
    # 射影弱化 (和集合の端点部分集合への射影と最大6端点の
    # 選択射影制約) で追跡できるようになったため、旧残FAIL
    # の意図的受理期待を TH104 期待へ改める。
    expect_error("代替7条件書込み: 呼出前px・g frames "
                 "(compiler13 で追跡)",
                 "TH104", altn(7, USE_FR, cond_g=True))
    expect_ok("残FAIL: prep_call 生値境界の再代入局所",
              base(prep_stmts=[D0('g')],
                   functions={'f': {'params': ['p', 'q'],
                                    'body': loop_self}},
                   prep_call=('f', [10, 10], None)))

    # --- 生成バイト不変 (開始時点ハッシュ) ---
    baseline = {
        'loop_self_px':
            'bd41840de0b460c29e6a2ea2dafc06a9793b36c71a4ade6b'
            '78b64f4b2778f44c',
        'tape_loop_px':
            'ccd3ff3b777fed3471ff6e3aed6430acccd99be3527cf23c'
            '213dc7d0e65d20cb',
        'alt5_cond_fu':
            '056fc144c5f6d8fe0a289207e41a553862248357e37c37c'
            '58b8084494539332b',
        'branch_alt_fu':
            '0e258864c65d7e088f618f766cf7536cc20cd0a86a11a38'
            '7e96b4bb2d12c18d9',
        # compiler23: raw_mul_px 形は TH104 になるため、
        # 型の合う raw_mul_fu 形 (compiler23 開始時点ハッシュ)
        # へ替える (分母不変)。
        'raw_mul_fu':
            '562d8e42cdc0e5938c67d4ce3164e3d965294419b62138a0'
            'b6536d1b8cd15da2',
    }
    branch_local = [D('x', MUL),
                    ('if', COND,
                     [A('x', BIN('*', V('p'), V('r')))],
                     [A('x', BIN('*', V('q'), V('r')))]),
                    A('g', V('x')), ('returnvoid',)]
    progs = {
        'loop_self_px': fn_g(loop_self, [FU, INT],
                             pre=[D('x', V('g'))],
                             post=[USE_PX('x'), USE_PX('g')]),
        'tape_loop_px': tape_loop(USE_PX),
        'alt5_cond_fu': fn_g(arith5, [FU, INT, INT, INT, INT],
                             params=('p', 'q', 'r', 's', 't'),
                             pre=[D('x', V('g'))],
                             post=[USE_PX('x'), USE_FU('g')]),
        'branch_alt_fu': fn_g(branch_local, [FU, INT, INT],
                              params=('p', 'q', 'r'),
                              use=USE_FU),
        'raw_mul_fu': fn_g([('raw', b'\x00'), A('g', MUL),
                            ('returnvoid',)], [FU, INT],
                            use=USE_FU),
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
