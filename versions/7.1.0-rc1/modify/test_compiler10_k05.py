#!/usr/bin/env python3
"""compiler10 C: K05 片枝・枝違い・ループ内・上書きを挟む
大域書込みと算術値大域書込み等の最終値選言制約。

最終値が呼出前値か書込み値かになる条件付き書込みを、呼出前
大域端点を含む型可能性集合の和集合として呼出側へ伝播する。
呼出前値は epoch 切断前のスナップショット一時変数へ結び、
呼出前のコピー関係・遅延制約と照合する。あわせて局所算術
結果経由 (x=p*q; g=x)、推移的書込み (h{f})、呼出結果の
書込み・戻り値、ループ内 return、自己参照・tape 複合代入の
条件付き書込みを追跡する。追跡できない経路が残る形・raw
本体・再代入のある局所算術・端点上限超過は残FAILとして
意図的受理を明示する。生成バイト列は不変 (代表5件の
payload ハッシュを compiler10 開始時点の値で固定)。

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
PX = ('lit', 64, 'px')
FU = ('lit', 10, 'funits')
INT = ('lit', 3, 'int')
V = lambda n: ('var', n)                       # noqa: E731
D = lambda n, e: ('decl', n, e)                # noqa: E731
A = lambda n, e: ('assign', n, e)              # noqa: E731
BIN = lambda op, a, b: ('bin', op, a, b)       # noqa: E731
D0 = lambda n: D(n, ('lit', 0))                # noqa: E731
USE = lambda n, lit: D('z_' + n, BIN('+', V(n), lit))  # noqa: E731
USE_PX = lambda n: USE(n, ('rcvt', 0))         # noqa: E731
USE_FU = lambda n: USE(n, FU)                  # noqa: E731
USE_INT = lambda n: USE(n, INT)                # noqa: E731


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


def fn_g(body, args, use=USE_PX, prep=None, pre=None, post=None):
    """g へ書く関数 f(p,q) を呼び、g を使う Program。"""
    stmts = (pre or []) + [('exprpop', ('call', 'f', args))] + (
        post if post is not None else [use('g')])
    return base(prep_stmts=prep if prep is not None else [D0('g')],
                functions={'f': {'params': ['p', 'q'], 'body': body}},
                glyphs=[glyph(stmts)])


def pre_rel(body, args, use=USE_INT):
    """呼出前 g のコピー x を px、呼出後 g を use で使う形。

    呼出前値が px と関係付けられるため、書込み値も px でない
    条件付き書込みでは use の型が最終値のどちらとも合わない
    場合に TH104 になる。"""
    return fn_g(body, args, pre=[D('x', V('g'))],
                post=[USE_PX('x'), use('g')])


def main() -> int:
    # --- 片枝のみ・枝違い (呼出前値との選言) ---
    partial = [('if', COND, [A('g', V('p'))], None),
               ('returnvoid',)]
    expect_error("片枝: if g=p, 呼出前px・f(funits)・g int",
                 "TH104", pre_rel(partial, [FU, INT]))
    expect_ok("片枝ガード: 呼出前px・g px 使用は受理",
              pre_rel(partial, [FU, INT], use=USE_PX))
    expect_ok("片枝ガード: 呼出前関係なし・g px 使用は受理",
              fn_g(partial, [FU, INT]))
    expect_error("片枝算術: if g=p*q, 呼出前px・g int",
                 "TH104",
                 pre_rel([('if', COND,
                           [A('g', BIN('*', V('p'), V('q')))],
                           None), ('returnvoid',)], [FU, INT]))
    expect_error("枝違い: g=p*q/g=q, 呼出前px・g int",
                 "TH104",
                 pre_rel([('if', COND,
                           [A('g', BIN('*', V('p'), V('q')))],
                           [A('g', V('q'))]),
                          ('returnvoid',)], [FU, INT]))
    expect_error("書込み前return: return/g=p, 呼出前px・g int",
                 "TH104",
                 pre_rel([('if', COND, [('returnvoid',)],
                           [A('g', V('p'))]),
                          ('returnvoid',)], [FU, INT]))
    expect_error("自己参照片枝: if g=g+p, 呼出前px・g int",
                 "TH104",
                 pre_rel([('if', COND,
                           [A('g', BIN('+', V('g'), V('p')))],
                           None), ('returnvoid',)], [FU, INT]))

    expect_error("片枝prep: 大域コピーx=g・呼出前px・g int",
                 "TH104",
                 base(prep_stmts=[
                     D0('g'), D('x', V('g')),
                     ('exprpop', ('call', 'f', [FU])),
                     USE_PX('x'), USE_INT('g')],
                     functions={'f': {'params': ['p'], 'body': [
                         ('if', COND, [A('g', V('p'))], None),
                         ('returnvoid',)]}}))

    # --- ループ内書込み ---
    expect_error("ループ: while g=p, 呼出前px・g int",
                 "TH104",
                 pre_rel([('while', COND,
                           [A('g', V('p')), ('break',)]),
                          ('returnvoid',)], [FU, INT]))
    expect_error("ループ算術: while g=p*q, 呼出前px・g int",
                 "TH104",
                 pre_rel([('while', COND,
                           [A('g', BIN('*', V('p'), V('q'))),
                            ('break',)]),
                          ('returnvoid',)], [FU, INT]))
    expect_error("forループ: g=p, 呼出前px・g int",
                 "TH104",
                 pre_rel([('for', D('i', INT), COND,
                           A('i', BIN('+', V('i'), INT)),
                           [A('g', V('p'))]),
                          ('returnvoid',)], [FU, INT]))
    expect_ok("ループガード: 呼出前関係なし・g px 使用は受理",
              fn_g([('while', COND, [A('g', V('p')), ('break',)]),
                    ('returnvoid',)], [FU, INT]))

    # --- 上書きを挟む書込み ---
    expect_error("上書き: g=p*q; if g=p, g int 使用",
                 "TH104",
                 fn_g([A('g', BIN('*', V('p'), V('q'))),
                       ('if', COND, [A('g', V('p'))], None),
                       ('returnvoid',)], [FU, INT], use=USE_INT))
    expect_ok("上書きガード: g=p*q; if g=p, g funits 使用",
              fn_g([A('g', BIN('*', V('p'), V('q'))),
                    ('if', COND, [A('g', V('p'))], None),
                    ('returnvoid',)], [FU, INT], use=USE_FU))
    expect_error("上書き: 未知書込み後に g=p*q で確定・g px",
                 "TH104",
                 base(prep_stmts=[D0('g')],
                      functions={
                          'u': {'params': ['p'], 'body': [
                              ('raw', b'\x00'), A('g', V('p')),
                              ('returnvoid',)]},
                          'f': {'params': ['p', 'q'], 'body': [
                              ('exprpop', ('call', 'u', [V('p')])),
                              A('g', BIN('*', V('p'), V('q'))),
                              ('returnvoid',)]}},
                      glyphs=[glyph([
                          ('exprpop', ('call', 'f', [FU, INT])),
                          USE_PX('g')])]))
    # compiler23: WS[] 無し raw (SVTCA) は書込み無しと証明
    # できるため追跡対象になり、旧残FAIL期待を TH104 期待へ
    # 改める (分母不変)。WS[] 入り raw は残FAILのまま。
    expect_error("WS[]無しrawで上書きされ得る最終値 "
                 "(compiler23で追跡)", "TH104",
              base(prep_stmts=[D0('g')],
                   functions={
                       'u': {'params': ['p', 'q'], 'body': [
                           ('raw', b'\x00'),
                           A('g', BIN('*', V('p'), V('q'))),
                           ('returnvoid',)]},
                       'f': {'params': ['p', 'q'], 'body': [
                           ('if', COND,
                            [('exprpop',
                              ('call', 'u', [V('p'), V('q')]))],
                            [A('g', V('p'))]),
                           ('returnvoid',)]}},
                   glyphs=[glyph([
                       ('exprpop', ('call', 'f', [FU, INT])),
                       USE_PX('g')])]))

    # --- tape 複合代入の条件付き書込み ---
    expect_error("tcompound片枝: if gt+=p, 呼出前px・gt int",
                 "TH104",
                 base(prep_stmts=[('tape', 'gt', 4)],
                      functions={'f': {'params': ['p', 'q'],
                                       'body': [
                                           ('if', COND,
                                            [('tcompound', 'gt',
                                              ('lit', 0), '+',
                                              V('p'))], None),
                                           ('returnvoid',)]}},
                      glyphs=[glyph([
                          D('x', ('tread', 'gt', ('lit', 0))),
                          ('exprpop', ('call', 'f', [FU, INT])),
                          USE_PX('x'),
                          D('z', BIN('+',
                                     ('tread', 'gt', ('lit', 0)),
                                     INT))])]))

    # --- 局所算術結果経由・推移的書込み・呼出結果 ---
    expect_error("局所算術: x=p*q; g=x, g px 使用",
                 "TH104",
                 fn_g([D('x', BIN('*', V('p'), V('q'))),
                       A('g', V('x')), ('returnvoid',)],
                      [FU, INT]))
    expect_ok("局所算術ガード: x=p*q; g=x, f(px,int)・g px",
              fn_g([D('x', BIN('*', V('p'), V('q'))),
                    A('g', V('x')), ('returnvoid',)], [PX, INT]))
    # compiler11 で到達定義により閉じたため TH104 期待へ追随
    # (書込み後の再代入は書込み時点の定義に影響しない)。
    expect_error("再代入のある局所算術結果 (compiler11)",
                 "TH104",
                 fn_g([D('x', BIN('*', V('p'), V('q'))),
                       A('g', V('x')), A('x', ('rcvt', 0)),
                       ('returnvoid',)], [FU, INT]))

    def transitive(f_body, h_body, use=USE_PX, pre=None,
                   post=None):
        stmts = (pre or []) + [
            ('exprpop', ('call', 'h', [FU, INT]))] + (
            post if post is not None else [use('g')])
        return base(prep_stmts=[D0('g')],
                    functions={
                        'f': {'params': ['p', 'q'], 'body': f_body},
                        'h': {'params': ['p', 'q'], 'body': h_body}},
                    glyphs=[glyph(stmts)])

    mul_write = [A('g', BIN('*', V('p'), V('q'))),
                 ('returnvoid',)]
    call_f = [('exprpop', ('call', 'f', [V('p'), V('q')])),
              ('returnvoid',)]
    expect_error("推移的: h{f(p,q) g=p*q}, g px 使用",
                 "TH104", transitive(mul_write, call_f))
    expect_error("推移的片枝: h{if g=p}, 呼出前px・g int",
                 "TH104",
                 transitive(
                     [('if', COND, [A('g', V('p'))], None),
                      ('returnvoid',)], call_f,
                     pre=[D('x', V('g'))],
                     post=[USE_PX('x'), USE_INT('g')]))
    expect_ok("推移的片枝ガード: 呼出前px・g px 使用は受理",
              transitive(
                  [('if', COND, [A('g', V('p'))], None),
                   ('returnvoid',)], call_f,
                  pre=[D('x', V('g'))],
                  post=[USE_PX('x'), USE_PX('g')]))
    expect_error("呼出結果書込み: h{g=f(p,q)=p*q}, g px 使用",
                 "TH104",
                 transitive(
                     [('return', BIN('*', V('p'), V('q')))],
                     [A('g', ('call', 'f', [V('p'), V('q')])),
                      ('returnvoid',)]))

    expect_error("局所呼出結果: x=f(p,q)=p*q; g=x, g px 使用",
                 "TH104",
                 transitive(
                     [('return', BIN('*', V('p'), V('q')))],
                     [D('x', ('call', 'f', [V('p'), V('q')])),
                      A('g', V('x')), ('returnvoid',)]))
    expect_error("注釈局所: decl x px; g=x, g int 使用",
                 "TH104",
                 fn_g([('decl', 'x', ('lit', 0), 'px'),
                       A('g', V('x')), ('returnvoid',)],
                      [FU, INT], use=USE_INT))

    # --- 戻り値代替 (局所算術・ループ内・推移的) ---
    def return_use(body, args, use=USE_PX, extra=None):
        functions = {'f': {'params': ['p', 'q'], 'body': body}}
        if extra:
            functions.update(extra)
        return base(functions=functions,
                    prep_stmts=[D('y', ('call', 'f', args)),
                                use('y')])

    expect_error("戻り値局所算術: x=p*q; return x, y px",
                 "TH104",
                 return_use([D('x', BIN('*', V('p'), V('q'))),
                             ('return', V('x'))], [FU, INT]))
    expect_error("戻り値ループ: while return p / return p*q",
                 "TH104",
                 return_use([('while', COND,
                              [('return', V('p'))]),
                             ('return',
                              BIN('*', V('p'), V('q')))],
                            [FU, INT]))
    expect_ok("戻り値ループガード: f(px,int)・y px は受理",
              return_use([('while', COND, [('return', V('p'))]),
                          ('return', BIN('*', V('p'), V('q')))],
                         [PX, INT]))
    expect_error("戻り値推移的: h{return f(p,q)=p*q}, y px",
                 "TH104",
                 base(functions={
                     'f': {'params': ['p', 'q'], 'body': [
                         ('return', BIN('*', V('p'), V('q')))]},
                     'h': {'params': ['p', 'q'], 'body': [
                         ('return',
                          ('call', 'f', [V('p'), V('q')]))]}},
                     prep_stmts=[
                         D('y', ('call', 'h', [FU, INT])),
                         USE_PX('y')]))

    # --- prep_call 生値境界ガード ---
    expect_ok("prep_callガード: 注釈px大域への片枝書込み生値",
              base(prep_stmts=[('decl', 'g', ('lit', 0), 'px')],
                   functions={'f': {'params': ['p'], 'body': [
                       ('if', COND, [A('g', V('p'))], None),
                       ('returnvoid',)]}},
                   prep_call=('f', [10], None)))
    expect_ok("prep_callガード: 注釈なし片枝書込み生値",
              base(prep_stmts=[D0('g')],
                   functions={'f': {'params': ['p', 'q'],
                                    'body': partial}},
                   prep_call=('f', [10, 10], None)))

    # --- 残FAIL の明示 (意図的受理) ---
    # compiler23: WS[] 無し raw (SVTCA) は書込み無しと証明
    # できるため追跡対象になり、旧残FAIL期待を TH104 期待へ
    # 改める (分母不変)。WS[] 入り raw は残FAILのまま。
    expect_error("raw本体の片枝書込み (compiler23で追跡)",
                 "TH104",
              pre_rel([('raw', b'\x00'),
                       ('if', COND, [A('g', V('p'))], None),
                       ('returnvoid',)], [FU, INT]))
    # compiler12: 射影制約で閉じたため TH104 期待へ追随
    # する (分母不変)。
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
        'partial_guard':
            '5475f5750b5d4fffd00fa2318f7edb7efdd0dd798c17621'
            'bddfade4b28b9b74d',
        'loop_guard':
            '16059064ff2a06166066a9ef833385535ae84eb5bfdd3b4'
            'adbfa6819946f0878',
        'must_arith':
            '153fa52946369d09012fd515c5ba348a560e5fd12e7f712'
            '8d33e2e913474d1ef',
        'local_arith':
            '91778719fccde0b3e622190ab1760fb87f893d3cdbc6b9a'
            '5af49c36e5f286ae5',
        'plain':
            '88b7c1d6c662a45b85dce16beefc34c1a89d9809b79c2a6e'
            '007a0dab2a2856e6',
    }
    use_z = [D('z', BIN('+', V('g'), ('rcvt', 0)))]
    progs = {
        'partial_guard': fn_g(partial, [FU, INT], post=use_z),
        'loop_guard': fn_g(
            [('while', COND, [A('g', V('p')), ('break',)]),
             ('returnvoid',)], [FU, INT], post=use_z),
        'must_arith': fn_g(mul_write, [PX, INT], post=use_z),
        'local_arith': fn_g(
            [D('x', BIN('*', V('p'), V('q'))), A('g', V('x')),
             ('returnvoid',)], [PX, INT], post=use_z),
        'plain': base(prep_stmts=[D0('g')],
                      glyphs=[glyph([D('z', BIN(
                          '+', ('rcvt', 0), PX))])]),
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
