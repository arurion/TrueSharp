#!/usr/bin/env python3
"""K05/K06 round12: 明示空集合 build_plan 計上・scratch_demand /
context_info 単体省略・注釈アンカー無し素通りの安全範囲。

- build_plan: 明示集合 (空集合・誤った部分集合) でも関数定義
  から導出した MayLeakAsm 集合との和集合で保護 spill を計上
  する。明示集合の余分な名前は過大計上方向にだけ残る。
- scratch_demand / context_info 単体: may_fns 省略時は
  functions= があれば正確に導出 (明示集合と併用時は和集合)、
  無ければ全ユーザー呼出を保守的に MayLeakAsm とみなす上限値。
  functions なしの明示集合 (空集合含む) は主張として尊重する。
  tsc 版・storage_plan 複写版・fullpath 版で同一式を照合する。
- prep_call 生値境界: 注釈剥離推論との差分で「注釈が無ければ
  確定しなかった」端点型 (局所 decl/lit 注釈・被呼出側注釈を
  種とする分) を適用する。冒頭の無条件コピー decl 注釈は
  使用推論に隠れる bool 含め直接種付ける。注釈なしでも確定
  する使用推論型 (bool 使用・cast 戻り・ビット演算 int) と
  注釈もアンカーも無い素通りは従来どおり受理し、残FAILとして
  明示する。

失敗は FAIL 明示・非0終了。GA/完了/凍結宣言はしない。
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent
                       / "kit" / "patched"))
import fullpath                     # noqa: E402
import generate as gen              # noqa: E402
import modify_proto as mp           # noqa: E402
import storage_plan as splan        # noqa: E402
import tsc                          # noqa: E402

DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT = mp.open_input(DEJAVU)
RESULTS: list[tuple[str, bool, str]] = []
OPS = [("align", ("stem", "Leftmost")),
       ("align", ("edge", "Baseline"))]
CLEAR = bytes([0x22])
V = lambda n: ('var', n)                       # noqa: E731
D = lambda n, e: ('decl', n, e)                # noqa: E731
L = lambda n: ('lit', n)                       # noqa: E731


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def base(**kw) -> gen.Program:
    p = gen.Program(glyphs=[gen.GlyphProgram(0x48, ops=list(OPS))],
                    cvt=[200])
    for k, v in kw.items():
        setattr(p, k, v)
    return p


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


def test_prep_call() -> None:
    # 注釈依存で確定する端点型は TH104
    expect_error("prep_call: 局所 decl px・恒等 CVT", "TH104", base(
        functions={'f': {'params': ['p'], 'body': [
            ('decl', 'x', V('p'), 'px'), ('return', V('x'))]}},
        prep_call=('f', [64], 0)))
    expect_error("prep_call: 局所 decl bool・生値2 (cast 使用)",
                 "TH104", base(
        functions={'f': {'params': ['p'], 'body': [
            ('decl', 'x', V('p'), 'bool'),
            ('return', ('cast2', 'int', V('x'), 'bool'))]}},
        prep_call=('f', [2], 0)))
    expect_error("prep_call: コピー連鎖 decl bool・生値2",
                 "TH104", base(
        functions={'f': {'params': ['p'], 'body': [
            D('y', V('p')), ('decl', 'x', V('y'), 'bool'),
            ('return', ('cast2', 'int', V('x'), 'bool'))]}},
        prep_call=('f', [2], 0)))
    expect_error("prep_call: lit px 戻り CVT", "TH104", base(
        functions={'f': {'params': [],
                         'body': [('return', ('lit', 64, 'px'))]}},
        prep_call=('f', [], 0)))
    expect_error("prep_call: 被呼出側 param 注釈 px 経由 CVT",
                 "TH104", base(
        functions={
            'g': {'params': ['q'], 'param_types': ['px'],
                  'body': [('return', V('q'))]},
            'f': {'params': ['p'], 'body': [
                D('y', ('call', 'g', [V('p')])), ('return', V('y'))]}},
        prep_call=('f', [64], 0)))
    expect_error("prep_call: 被呼出側 return 注釈 px 経由 CVT",
                 "TH104", base(
        functions={
            'g': {'params': ['q'], 'return_type': 'px',
                  'body': [('return', V('q'))]},
            'f': {'params': ['p'],
                  'body': [('return', ('call', 'g', [V('p')]))]}},
        prep_call=('f', [64], 0)))
    expect_error("prep_call: 局所 decl px・乗算戻り CVT",
                 "TH104", base(
        functions={'f': {'params': ['p', 'q'], 'body': [
            ('decl', 'x', V('p'), 'px'),
            ('return', ('bin', '*', V('x'), V('q')))]}},
        prep_call=('f', [64, 2], 0)))
    # 互換ガード: 注釈なしでも確定する使用推論・正当形は受理
    expect_ok("prep_call ガード: 無注釈恒等 CVT", base(
        functions={'f': {'params': ['p'],
                         'body': [('return', V('p'))]}},
        prep_call=('f', [10], 0)))
    expect_ok("prep_call ガード: bool 使用仮引数へ生値2", base(
        functions={'f': {'params': ['p'], 'body': [
            ('if', V('p'), [('return', L(1))],
             [('return', L(0))])]}},
        prep_call=('f', [2], 0)))
    expect_ok("prep_call ガード: cast px 戻り CVT", base(
        functions={'f': {'params': ['p'],
                         'body': [('return', ('cast', 'cpx', V('p')))]}},
        prep_call=('f', [10], 0)))
    expect_ok("prep_call ガード: ビット演算 int 戻り CVT", base(
        functions={'f': {'params': ['p'], 'body': [
            ('return', ('bin', '&', V('p'), L(3)))]}},
        prep_call=('f', [300], 0)))
    expect_ok("prep_call ガード: 局所 decl funits・恒等 CVT", base(
        functions={'f': {'params': ['p'], 'body': [
            ('decl', 'x', V('p'), 'funits'), ('return', V('x'))]}},
        prep_call=('f', [64], 0)))
    expect_ok("prep_call ガード: 局所 decl bool・生値1", base(
        functions={'f': {'params': ['p'], 'body': [
            ('decl', 'x', V('p'), 'bool'),
            ('return', ('cast2', 'int', V('x'), 'bool'))]}},
        prep_call=('f', [1], 0)))
    expect_ok("prep_call ガード: 再代入後の decl bool・生値2",
              base(
        functions={'f': {'params': ['p'], 'body': [
            ('assign', 'p', ('bin', '==', V('p'), L(1))),
            ('decl', 'x', V('p'), 'bool'),
            ('return', ('cast2', 'int', V('x'), 'bool'))]}},
        prep_call=('f', [2], 0)))
    expect_ok("prep_call ガード: prep cast 大域戻り CVT", base(
        prep_stmts=[D('g', ('cast', 'cpx', L(10)))],
        functions={'f': {'params': [],
                         'body': [('return', V('g'))]}},
        prep_call=('f', [], 0)))
    # 残FAIL明示: 注釈もアンカーも無い直接 API 不一致は素通り
    expect_ok("残FAIL: 素の lit 同士の単位不一致は素通り", base(
        glyphs=[gen.GlyphProgram(0x48, ops=list(OPS),
                                 scalar_stmts=[
                                     D('a', L(100)),
                                     D('b', ('bin', '+', V('a'),
                                             L(10)))])]))


FUNCTIONS = {
    'cf': {'params': ['a'],
           'body': [('raw', CLEAR), ('return', V('a'))]},
    'wrap': {'params': ['a'],
             'body': [('return', ('call', 'cf', [V('a')]))]},
    'bal': {'params': ['a'],
            'body': [('raw', bytes([0xB0, 1, 0x21])),
                     ('return', V('a'))]},
}
CF = ('call', 'cf', [L(1)])
BAL = ('call', 'bal', [L(1)])


def test_scratch_demand() -> None:
    cases = [
        # (名前, node, 省略=保守上限, functions=正確, 明示空)
        ("bin-cf", ('bin', '+', L(1), CF), 1, 1, 0),
        ("bin-bal", ('bin', '+', L(1), BAL), 1, 0, 0),
        ("bin-wrap", ('bin', '+', L(1), ('call', 'wrap', [L(1)])),
         1, 1, 0),
        ("hcall-cf", ('hcall', 'signed_tdiv', [L(1), CF]), 2, 2, 0),
        ("hcall-bal", ('hcall', 'signed_tdiv', [L(1), BAL]),
         2, 0, 0),
        ("hcall-first-bal",
         ('hcall', 'signed_tdiv', [BAL, L(1)]), 0, 0, 0),
        ("twrite-bal", ('twrite', 't', L(0), BAL), 1, 0, 0),
        ("plain-call", CF, 0, 0, 0),
        ("no-call", ('bin', '+', L(1), L(2)), 0, 0, 0),
    ]
    for label, node, omit, exact, empty in cases:
        got = (splan.scratch_demand(node),
               tsc.scratch_demand(node),
               fullpath.Compiler._scratch_demand(node),
               splan.scratch_demand(node, functions=FUNCTIONS),
               tsc.scratch_demand(node, functions=FUNCTIONS),
               fullpath.Compiler._scratch_demand(
                   node, functions=FUNCTIONS),
               splan.scratch_demand(node, frozenset()),
               tsc.scratch_demand(node, frozenset()))
        want = (omit, omit, omit, exact, exact, exact, empty, empty)
        check(f"scratch_demand {label} 省略{omit}/正確{exact}",
              got == want, f"(got={got})")
        # 明示空集合 + functions は和集合で正確値 (計上漏れなし)
        check(f"scratch_demand {label} 空集合+functions",
              splan.scratch_demand(node, frozenset(),
                                   functions=FUNCTIONS) == exact
              and tsc.scratch_demand(node, frozenset(),
                                     functions=FUNCTIONS) == exact)
    stmts = [D('y', ('bin', '+', L(1), BAL))]
    check("context_info 省略は保守上限",
          splan.context_info(stmts)['scratch'] == 1)
    check("context_info functions= は正確",
          splan.context_info(stmts,
                             functions=FUNCTIONS)['scratch'] == 0)
    check("context_info 明示空集合は尊重",
          splan.context_info(stmts, frozenset())['scratch'] == 0)
    check("fullpath _context_info 省略は保守上限",
          fullpath.Compiler.__new__(fullpath.Compiler)
          ._context_info(stmts)['scratch'] == 1)


def test_build_plan() -> None:
    def plan_for(stmts, **kw):
        return splan.build_plan(
            base_storage=0, prep_stmts=[], top_tapes=[],
            glyphs=[{'scalar_stmts': stmts, 'stab': None,
                     'npts': 0, 'needs_shift': False}],
            functions=FUNCTIONS, helpers=[], helper_sizes={},
            helper_deps={}, **kw)

    bin_stmts = [D('y', ('bin', '+', L(64), CF))]
    omit = plan_for(bin_stmts)
    for label, kw in [
            ("明示空集合", {'may_leak_fns': frozenset()}),
            ("誤った部分集合", {'may_leak_fns': frozenset({'bal'})}),
            ("正しい集合",
             {'may_leak_fns': tsc.may_leak_fns(FUNCTIONS)})]:
        plan = plan_for(bin_stmts, **kw)
        check(f"build_plan {label}でも保護 spill 計上",
              plan.scratch_pools['glyph:0'][1] == 1
              and plan.total_storage == omit.total_storage
              and plan.scratch_pools == omit.scratch_pools,
              f"(pool={plan.scratch_pools['glyph:0']} "
              f"total={plan.total_storage})")
    hcall_stmts = [D('y', ('hcall', 'signed_tdiv', [L(256), CF]))]
    check("build_plan 明示空集合でも hcall spill 計上",
          plan_for(hcall_stmts,
                   may_leak_fns=frozenset())
          .scratch_pools['glyph:0'][1] == 2)
    wrap_stmts = [D('y', ('bin', '+', L(64),
                          ('call', 'wrap', [L(128)])))]
    check("build_plan 明示空集合でも推移 wrap 計上",
          plan_for(wrap_stmts, may_leak_fns=frozenset())
          .scratch_pools['glyph:0'][1] == 1)
    bal_stmts = [D('y', ('bin', '+', L(64), BAL))]
    check("build_plan 均衡 asm は明示空集合でも計上なし",
          plan_for(bal_stmts, may_leak_fns=frozenset())
          .scratch_pools['glyph:0'][1] == 0)
    # 明示集合の余分な名前は過大計上方向にだけ残る
    check("build_plan 余分な明示名は過大計上 (bal を MayLeak 扱い)",
          plan_for(bal_stmts, may_leak_fns=frozenset({'bal'}))
          .scratch_pools['glyph:0'][1] == 1)


def main() -> int:
    test_prep_call()
    test_scratch_demand()
    test_build_plan()
    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"{passed}/{len(RESULTS)} PASS (round12 K05/K06)")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
