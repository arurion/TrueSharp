#!/usr/bin/env python3
"""compiler11 C: K05 残FAILの到達定義による厳密化。

読出し位置ごとの到達定義 (初期値・代入・呼出による大域書込み・
未知書込み) を求め、最終値代替・戻り値代替の値式評価で
再代入・分岐内・ループ内の局所代入、仮引数再代入、中間
大域/tape (条件付き・呼出経由を含む) を読出し時点の定義
だけで評価する。代替端点3〜4つの枝違い、ループ条件式呼出の
入力代替正規化、raw/tz 本体で上書き後に確定する書込みの
最終値制約抽出も含む。未知書込みで上書きされ得る最終値・
自己参照ループの入れ子上限・端点/可能性上限超過は残FAIL
として意図的受理を明示する。生成バイト列は不変 (代表5件の
payload ハッシュを compiler11 開始時点の値で固定)。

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
         params=('p', 'q')):
    stmts = (pre or []) + [('exprpop', ('call', 'f', args))] + (
        post if post is not None else [use('g')])
    return base(prep_stmts=prep if prep is not None else [D0('g')],
                functions={'f': {'params': list(params),
                                 'body': body}},
                glyphs=[glyph(stmts)])


def main() -> int:
    # --- 再代入・分岐内・ループ内局所 (到達定義) ---
    # p*q は funits (単位×int=単位)。px 使用はどちらとも合わない。
    expect_error("再代入前: x=q; x=p*q; g=x, g px",
                 "TH104",
                 fn_g([D('x', V('q')), A('x', MUL), A('g', V('x')),
                       ('returnvoid',)], [FU, INT]))
    expect_ok("再代入前ガード: x=q; x=p*q; g=x, g funits",
              fn_g([D('x', V('q')), A('x', MUL), A('g', V('x')),
                    ('returnvoid',)], [FU, INT], use=USE_FU))
    branch_local = [D('x', MUL),
                    ('if', COND, [A('x', BIN('*', V('p'), V('r')))],
                     [A('x', BIN('*', V('q'), V('r')))]),
                    A('g', V('x')), ('returnvoid',)]
    expect_error("分岐内局所: x=p*q/p*r/q*r, g px",
                 "TH104",
                 fn_g(branch_local, [FU, INT, INT],
                      params=('p', 'q', 'r')))
    expect_ok("分岐内局所ガード: g int (q*r 経路)",
              fn_g(branch_local, [FU, INT, INT], use=USE_INT,
                   params=('p', 'q', 'r')))
    expect_error("ループ内局所: x=p*q; while x=p*r; g=x, g px",
                 "TH104",
                 fn_g([D('x', MUL),
                       ('while', COND,
                        [A('x', BIN('*', V('p'), V('r'))),
                         ('break',)]),
                       A('g', V('x')), ('returnvoid',)],
                      [FU, INT, INT], params=('p', 'q', 'r')))
    expect_error("仮引数再代入: p=p*q; g=p, g px",
                 "TH104",
                 fn_g([A('p', MUL), A('g', V('p')),
                       ('returnvoid',)], [FU, INT]))
    expect_ok("仮引数再代入ガード: p=p*q; g=p, g funits",
              fn_g([A('p', MUL), A('g', V('p')),
                    ('returnvoid',)], [FU, INT], use=USE_FU))
    # 書込み後の再代入で大域関係が汚染されないこと。
    expect_ok("コピー再代入ガード: x=p; g=x; x=q, g funits",
              fn_g([D('x', V('p')), A('g', V('x')), A('x', V('q')),
                    ('returnvoid',)], [FU, INT], use=USE_FU))
    expect_error("コピー再代入: x=p; g=x; x=q, g int",
                 "TH104",
                 fn_g([D('x', V('p')), A('g', V('x')), A('x', V('q')),
                       ('returnvoid',)], [FU, INT], use=USE_INT))

    def arg_reassign(use):
        return base(
            prep_stmts=[D0('g')],
            functions={
                'h': {'params': ['a', 'b'],
                      'body': [('return',
                                BIN('*', V('a'), V('b')))]},
                'f': {'params': ['p', 'q'],
                      'body': [D('x', MUL), A('x', V('q')),
                               A('g', ('call', 'h',
                                       [V('x'), V('q')])),
                               ('returnvoid',)]}},
            glyphs=[glyph([('exprpop',
                            ('call', 'f', [FU, INT])), use('g')])])

    expect_error("実引数再代入局所: x=p*q; x=q; g=h(x,q), g px",
                 "TH104", arg_reassign(USE_PX))
    expect_ok("実引数再代入局所ガード: g int",
              arg_reassign(USE_INT))

    # --- 代替3〜4つの枝違い算術 ---
    expect_error("代替3: x=p*q/p*r/q*r の戻り値, y px",
                 "TH104",
                 base(functions={'f': {
                     'params': ['p', 'q', 'r'],
                     'body': branch_local[:-2]
                     + [('return', V('x'))]}},
                     prep_stmts=[D('y', ('call', 'f',
                                         [FU, INT, INT])),
                                 USE_PX('y')]))
    expect_error("代替4: x=p*q/p*r/p*s/q*r, g px",
                 "TH104",
                 fn_g([D('x', MUL),
                       ('if', COND,
                        [A('x', BIN('*', V('p'), V('r')))],
                        [('if', COND2,
                          [A('x', BIN('*', V('p'), V('s')))],
                          [A('x', BIN('*', V('q'), V('r')))])]),
                       A('g', V('x')), ('returnvoid',)],
                      [FU, INT, INT, INT],
                      params=('p', 'q', 'r', 's')))

    # --- 中間大域・tape 経由 ---
    expect_error("中間大域: g2=p*q; g=g2, g px",
                 "TH104",
                 fn_g([A('g2', MUL), A('g', V('g2')),
                       ('returnvoid',)], [FU, INT],
                      prep=[D0('g'), D0('g2')]))
    expect_ok("中間大域ガード: g2=p*q; g=g2, g funits",
              fn_g([A('g2', MUL), A('g', V('g2')),
                    ('returnvoid',)], [FU, INT],
                   prep=[D0('g'), D0('g2')], use=USE_FU))
    expect_error("中間大域連鎖: g3=p*q; g2=g3; g=g2, g px",
                 "TH104",
                 fn_g([A('g3', MUL), A('g2', V('g3')),
                       A('g', V('g2')), ('returnvoid',)],
                      [FU, INT], prep=[D0('g'), D0('g2'), D0('g3')]))
    cond_inter = [('if', COND, [A('g2', MUL)], None),
                  A('g', V('g2')), ('returnvoid',)]
    expect_error("条件付き中間大域: 呼出前g2 px・g frames",
                 "TH104",
                 fn_g(cond_inter, [FU, INT],
                      prep=[D0('g'), D0('g2')], pre=[D('x', V('g2'))],
                      post=[USE_PX('x'), USE_FR('g')]))
    expect_ok("条件付き中間大域ガード: g funits (書込み経路)",
              fn_g(cond_inter, [FU, INT],
                   prep=[D0('g'), D0('g2')], pre=[D('x', V('g2'))],
                   post=[USE_PX('x'), USE_FU('g')]))
    expect_ok("条件付き中間大域ガード: g px (呼出前値経路)",
              fn_g(cond_inter, [FU, INT],
                   prep=[D0('g'), D0('g2')], pre=[D('x', V('g2'))],
                   post=[USE_PX('x'), USE_PX('g')]))

    def tape_inter(body, use):
        return base(
            prep_stmts=[D0('g'), ('tape', 'gt', 4)],
            functions={'f': {'params': ['p', 'q'], 'body': body}},
            glyphs=[glyph([
                D('x', ('tread', 'gt', ('lit', 0))),
                ('exprpop', ('call', 'f', [FU, INT])),
                USE_PX('x'), use])])

    expect_error("中間tape: gt[0]=p*q; g=gt[0], g px",
                 "TH104",
                 tape_inter(
                     [('twrite', 'gt', ('lit', 0), MUL),
                      A('g', ('tread', 'gt', ('lit', 0))),
                      ('returnvoid',)], USE_PX('g')))
    expect_error("条件付き中間tape: 呼出前gt px・g frames",
                 "TH104",
                 tape_inter(
                     [('if', COND,
                       [('twrite', 'gt', ('lit', 0), MUL)], None),
                      A('g', ('tread', 'gt', ('lit', 0))),
                      ('returnvoid',)], USE_FR('g')))
    expect_ok("条件付き中間tapeガード: g funits",
              tape_inter(
                  [('if', COND,
                    [('twrite', 'gt', ('lit', 0), MUL)], None),
                   A('g', ('tread', 'gt', ('lit', 0))),
                   ('returnvoid',)], USE_FU('g')))

    def call_inter(u_body, use):
        return base(
            prep_stmts=[D0('g'), D0('g2')],
            functions={
                'u': {'params': ['p', 'q'], 'body': u_body},
                'f': {'params': ['p', 'q'],
                      'body': [('exprpop',
                                ('call', 'u', [V('p'), V('q')])),
                               A('g', V('g2')),
                               ('returnvoid',)]}},
            glyphs=[glyph([D('x', V('g2')),
                           ('exprpop',
                            ('call', 'f', [FU, INT])),
                           USE_PX('x'), use('g')])])

    expect_error("呼出経由中間大域: u{g2=p*q}; g=g2, g px",
                 "TH104",
                 call_inter([A('g2', MUL), ('returnvoid',)],
                            USE_PX))
    expect_ok("呼出経由中間大域ガード: g funits",
              call_inter([A('g2', MUL), ('returnvoid',)],
                         USE_FU))
    expect_error("呼出条件付き中間: u{if g2=p*q}; 呼出前px・g frames",
                 "TH104",
                 call_inter([('if', COND, [A('g2', MUL)], None),
                             ('returnvoid',)], USE_FR))
    expect_ok("呼出条件付き中間ガード: g px (呼出前値経路)",
              call_inter([('if', COND, [A('g2', MUL)], None),
                          ('returnvoid',)], USE_PX))

    # --- ループ条件式呼出 (入力代替正規化) ---
    def loop_cond(use):
        return base(
            prep_stmts=[D0('g')],
            functions={
                'u': {'params': ['p', 'q'],
                      'body': [A('g', MUL),
                               ('return', ('lit', 1, 'bool'))]},
                'f': {'params': ['p', 'q', 'r'],
                      'body': [('while',
                                ('call', 'u', [V('p'), V('q')]),
                                [A('g', BIN('*', V('q'), V('r'))),
                                 ('break',)]),
                               ('returnvoid',)]}},
            glyphs=[glyph([D('x', V('g')),
                           ('exprpop',
                            ('call', 'f', [FU, INT, INT])),
                           USE_PX('x'), use('g')])])

    expect_error("ループ条件呼出: while u{g=p*q} g=q*r, g frames",
                 "TH104", loop_cond(USE_FR))
    expect_ok("ループ条件呼出ガード: g funits (条件呼出経路)",
              loop_cond(USE_FU))
    expect_ok("ループ条件呼出ガード: g int (本体経路)",
              loop_cond(USE_INT))

    # --- raw/tz 本体の上書き後確定書込み ---
    expect_error("raw推移: u{raw; g=rcvt} f{if u else g=p}, g int",
                 "TH104",
                 base(prep_stmts=[D0('g')],
                      functions={
                          'u': {'params': ['p'],
                                'body': [('raw', b'\x00'),
                                         A('g', ('rcvt', 0)),
                                         ('returnvoid',)]},
                          'f': {'params': ['p', 'q'],
                                'body': [
                                    ('if', COND,
                                     [('exprpop',
                                       ('call', 'u', [V('p')]))],
                                     [A('g', V('p'))]),
                                    ('returnvoid',)]}},
                      glyphs=[glyph([
                          D('x', V('g')),
                          ('exprpop', ('call', 'f', [FU, INT])),
                          USE_PX('x'), USE_INT('g')])]))
    # compiler23: WS[] 無し raw (SVTCA) は書込み無しと証明
    # できるため仮引数関係を作るようになり、旧ガード期待を
    # TH104 期待へ改める (分母不変)。
    expect_error("raw後確定: raw; g=p*q, g px (compiler23)",
                 "TH104",
                 fn_g([('raw', b'\x00'), A('g', MUL),
                       ('returnvoid',)], [FU, INT]))
    expect_error("raw後確定: raw; g=p*q, g int (compiler23)",
                 "TH104",
                 fn_g([('raw', b'\x00'), A('g', MUL),
                       ('returnvoid',)], [FU, INT], use=USE_INT))

    # --- prep_call 生値境界ガード ---
    expect_ok("prep_callガード: 再代入局所経由の生値",
              base(prep_stmts=[D0('g')],
                   functions={'f': {'params': ['p', 'q'],
                                    'body': [D('x', MUL),
                                             A('x', V('q')),
                                             A('g', V('x')),
                                             ('returnvoid',)]}},
                   prep_call=('f', [10, 10], None)))

    # --- 残FAIL の明示 (意図的受理) ---
    # compiler12: 自己参照ループは不動点代替で閉じたため
    # TH104 期待へ追随する (分母不変)。
    expect_error("自己参照ループ g=g*q (compiler12で閉鎖)",
                 "TH104",
              fn_g([('while', COND,
                     [A('g', BIN('*', V('g'), V('q')))]),
                    ('returnvoid',)], [FU, INT],
                   pre=[D('x', V('g'))],
                   post=[USE_PX('x'), USE_FU('g')]))
    expect_ok("残FAIL: 未知呼出で上書きされ得る中間大域",
              call_inter([('raw', b'\x00'),
                          ('returnvoid',)], USE_FR))
    # compiler12: 端点7つの片枝算術書込みは射影制約で
    # 閉じたため TH104 期待へ追随する (分母不変)。
    expect_error("端点上限を超える片枝算術書込み (compiler12)",
                 "TH104",
              base(prep_stmts=[D0('g')],
                   functions={'f': {
                       'params': ['p', 'q', 'r', 's', 't'],
                       'body': [
                           ('if', COND,
                            [A('g', BIN(
                                '*',
                                BIN('*',
                                    BIN('*',
                                        BIN('*', V('p'), V('q')),
                                        V('r')),
                                    V('s')),
                                V('t')))], None),
                           ('returnvoid',)]}},
                   glyphs=[glyph([
                       D('x', V('g')),
                       ('exprpop', ('call', 'f',
                                     [FU, INT, INT, INT, INT])),
                       USE_PX('x'), USE_INT('g')])]))

    # --- 生成バイト不変 (開始時点ハッシュ) ---
    baseline = {
        'branch_local_int':
            '38929e8b5f226b871d68e4726f2322ea7a890295162cbaa3'
            '4dd2b26ee72c7934',
        'loop_cond_fu':
            '69e7feeb5234ae62d5f84d49ec7ed237adc8cb4426b0708'
            'd7b62d44f5b2694c0',
        # compiler23: raw_mul (g px 使用) 形は TH104 に
        # なるため、型の合う raw_mul_fu 形 (compiler23 開始
        # 時点ハッシュ) へ替える (分母不変)。
        'raw_mul_fu':
            '562d8e42cdc0e5938c67d4ce3164e3d965294419b62138a0'
            'b6536d1b8cd15da2',
        'cond_inter_fu':
            '43f171a8b32aa096125eb6af51420e5081e87f505fd5d431'
            'f525d1f744eeb4c8',
        'tape_cond_fu':
            '9950278fe58cdfe0ede31af03f23c513408ecbbb8363b431'
            '2ecb69b138c8c6e0',
    }
    progs = {
        'branch_local_int': fn_g(branch_local, [FU, INT, INT],
                                 use=USE_INT,
                                 params=('p', 'q', 'r')),
        'loop_cond_fu': base(
            prep_stmts=[D0('g')],
            functions={
                'u': {'params': ['p'],
                      'body': [A('g', V('p')),
                               ('return', ('lit', 1, 'bool'))]},
                'f': {'params': ['p', 'q'],
                      'body': [('while',
                                ('call', 'u', [V('p')]),
                                [A('g', V('q')), ('break',)]),
                               ('returnvoid',)]}},
            glyphs=[glyph([D('x', V('g')),
                           ('exprpop',
                            ('call', 'f', [FU, FU])),
                           USE_PX('x'), USE_FU('g')])]),
        'raw_mul_fu': fn_g([('raw', b'\x00'), A('g', MUL),
                            ('returnvoid',)], [FU, INT],
                            use=USE_FU),
        'cond_inter_fu': fn_g(cond_inter, [FU, INT],
                              prep=[D0('g'), D0('g2')],
                              pre=[D('x', V('g2'))],
                              post=[USE_PX('x'), USE_FU('g')]),
        'tape_cond_fu': tape_inter(
            [('if', COND,
              [('twrite', 'gt', ('lit', 0), MUL)], None),
             A('g', ('tread', 'gt', ('lit', 0))),
             ('returnvoid',)], USE_FU('g')),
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
