#!/usr/bin/env python3
"""K05/K06 round11: prep_call 注釈アンカー伝播・hcall MayLeak
引数保護・build_plan may_leak 省略時導出の安全範囲。

- prep_call 生値境界: 本体推論型は従来どおり適用しないが、
  明示注釈 (仮引数・戻り型・大域 decl/tape 要素型) を種として
  関係・大域関係・選言シグネチャで一意に定まる端点型は
  bool 生値 0/1・CVT 格納 funits と照合する。注釈の無い
  従来形式 (恒等関数・int/px 戻り値 CVT・bool 使用仮引数への
  生値2) は受理のまま。本体内の局所注釈のみを種とする形は
  残FAILとして明示する。
- 手組み直接 API hcall: 先行引数の後に MayLeakAsm 引数が
  ある形は全引数を計画 scratch へ退避して順序どおり再読込
  する。FreeType 両ビルドで結果が正しいことを確認する。
  MayLeak 引数が先頭のみ・均衡 asm・内部 hcall は従来列。
- storage_plan.build_plan: may_leak_fns 省略時は関数定義から
  導出して保護 spill を計上する。明示集合も導出集合との
  和集合を取る (round12 で空集合尊重から変更。関数定義が
  手元にある以上、誤った主張で計上漏れにしない)。
  導出表・集合は tsc 側と一致を照合する。

失敗は FAIL 明示・非0終了。GA/完了/凍結宣言はしない。
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent
                       / "kit" / "patched"))
import generate as gen          # noqa: E402
import modify_proto as mp       # noqa: E402
import storage_plan as splan    # noqa: E402
import tsc                      # noqa: E402
import vtlib                    # noqa: E402

DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT = mp.open_input(DEJAVU)
RESULTS: list[tuple[str, bool, str]] = []
OPS = [("align", ("stem", "Leftmost")),
       ("align", ("edge", "Baseline"))]
CLEAR = bytes([0x22])
V = lambda n: ('var', n)                       # noqa: E731
D = lambda n, e: ('decl', n, e)                # noqa: E731
L = lambda n: ('lit', n)                       # noqa: E731
IDENT = {'params': ['p'], 'body': [('return', V('p'))]}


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
    # 注釈アンカー経由で確定する不一致は TH104
    expect_error("prep_call: 注釈 px 仮引数・恒等戻り CVT",
                 "TH104", base(
                     functions={'f': dict(IDENT,
                                          param_types=['px'])},
                     prep_call=('f', [64], 0)))
    expect_error("prep_call: 注釈 bool 仮引数・恒等戻り CVT",
                 "TH104", base(
                     functions={'f': dict(IDENT,
                                          param_types=['bool'])},
                     prep_call=('f', [1], 0)))
    expect_error("prep_call: 注釈 bool と等式の第2引数生値2",
                 "TH104", base(
                     functions={'f': {
                         'params': ['p', 'q'],
                         'param_types': ['bool', None],
                         'body': [('return',
                                   ('bin', '==', V('p'), V('q')))]}},
                     prep_call=('f', [1, 2], None)))
    expect_error("prep_call: 注釈 px 大域書込み・恒等戻り CVT",
                 "TH104", base(
                     prep_stmts=[('decl', 'g', L(0), 'px')],
                     functions={'f': {'params': ['p'], 'body': [
                         ('assign', 'g', V('p')),
                         ('return', V('p'))]}},
                     prep_call=('f', [64], 0)))
    expect_error("prep_call: 注釈 bool 大域書込み・生値2",
                 "TH104", base(
                     prep_stmts=[('decl', 'g', L(0), 'bool')],
                     functions={'f': {'params': ['p'], 'body': [
                         ('assign', 'g', V('p')),
                         ('return', L(0))]}},
                     prep_call=('f', [2], 0)))
    expect_error("prep_call: 注釈 bool 大域 tape 書込み・生値2",
                 "TH104", base(
                     top_tapes=[('t', 4, 'bool')],
                     functions={'f': {'params': ['p'], 'body': [
                         ('twrite', 't', L(0), V('p')),
                         ('return', L(0))]}},
                     prep_call=('f', [2], 0)))
    expect_error("prep_call: 注釈 px 大域を返す CVT",
                 "TH104", base(
                     prep_stmts=[('decl', 'g', L(0), 'px')],
                     functions={'f': {'params': [],
                                      'body': [('return', V('g'))]}},
                     prep_call=('f', [], 0)))
    expect_error("prep_call: 注釈 px 大域と等式の大域を返す CVT",
                 "TH104", base(
                     prep_stmts=[('decl', 'g', L(0), 'px'),
                                 ('decl', 'h', L(0))],
                     functions={'f': {'params': [], 'body': [
                         D('x', ('bin', '==', V('g'), V('h'))),
                         ('return', V('h'))]}},
                     prep_call=('f', [], 0)))
    expect_error("prep_call: 注釈 px 仮引数・乗算選言戻り CVT",
                 "TH104", base(
                     functions={'f': {
                         'params': ['p', 'q'],
                         'param_types': ['px', None],
                         'body': [('return',
                                   ('bin', '*', V('p'), V('q')))]}},
                     prep_call=('f', [64, 2], 0)))
    expect_error("prep_call: 注釈 px 第2仮引数・乗算選言戻り CVT",
                 "TH104", base(
                     functions={'f': {
                         'params': ['p', 'q'],
                         'param_types': [None, 'px'],
                         'body': [('return',
                                   ('bin', '*', V('p'), V('q')))]}},
                     prep_call=('f', [2, 64], 0)))
    # 互換ガード: 注釈アンカーが無い・一意に定まらない形は受理
    expect_ok("prep_call ガード: 無注釈恒等 CVT (従来形式)",
              base(functions={'f': IDENT}, prep_call=('f', [10], 0)))
    expect_ok("prep_call ガード: 無注釈ビット演算 int 戻り CVT "
              "(従来形式)",
              base(functions={'f': {'params': ['p'], 'body': [
                  ('return', ('bin', '&', V('p'), L(3)))]}},
                  prep_call=('f', [300], 0)))
    expect_ok("prep_call ガード: 無注釈 bool 使用仮引数へ生値2",
              base(functions={'f': {'params': ['p'], 'body': [
                  ('if', V('p'), [('return', L(1))],
                   [('return', L(0))])]}},
                  prep_call=('f', [2], 0)))
    expect_ok("prep_call ガード: 注釈 int 仮引数・乗算選言 CVT",
              base(functions={'f': {
                  'params': ['p', 'q'],
                  'param_types': ['int', None],
                  'body': [('return',
                            ('bin', '*', V('p'), V('q')))]}},
                  prep_call=('f', [2, 10], 0)))
    expect_ok("prep_call ガード: 注釈 px 仮引数・cast funits CVT",
              base(functions={'f': {
                  'params': ['p'], 'param_types': ['px'],
                  'body': [('return',
                            ('cast2', 'funits', V('p'), 'px'))]}},
                  prep_call=('f', [64], 0)))
    expect_ok("prep_call ガード: 注釈 px 恒等・CVT 格納なし",
              base(functions={'f': dict(IDENT,
                                        param_types=['px'])},
                   prep_call=('f', [64], None)))
    expect_ok("prep_call ガード: 注釈 funits 戻り・恒等 CVT",
              base(functions={'f': dict(IDENT,
                                        return_type='funits')},
                   prep_call=('f', [10], 0)))
    expect_ok("prep_call ガード: 注釈 bool 仮引数へ生値1・"
              "cast int 戻り CVT",
              base(functions={'f': {
                  'params': ['p'], 'param_types': ['bool'],
                  'body': [('return',
                            ('cast2', 'int', V('p'), 'bool'))]}},
                  prep_call=('f', [1], 0)))
    # round12 で局所注釈も注釈依存差分で種になるため TH104
    # (旧・残FAIL素通り期待からの追随)
    expect_error("局所 decl 注釈 px・恒等 CVT (round12)",
                 "TH104",
                 base(functions={'f': {'params': ['p'], 'body': [
                     ('decl', 'x', V('p'), 'px'),
                     ('return', V('x'))]}},
                     prep_call=('f', [64], 0)))


def cf_call(n):
    return ("call", "cf", [L(n)])


def hcall_prog(stmts, extra_fns=None, prep_stmts=None):
    fns = {
        "cf": {"params": ["a"],
               "body": [("raw", CLEAR), ("return", V("a"))]},
        "wrap": {"params": ["a"],
                 "body": [("return", ("call", "cf", [V("a")]))]},
        "bal": {"params": ["a"],
                "body": [("raw", bytes([0xB0, 1, 0x21])),
                         ("return", V("a"))]},
        "add2": {"params": ["x", "y"],
                 "body": [("return", ("bin", "+", V("x"), V("y")))]},
        "hf": {"params": ["p"],
               "body": [("return",
                         ("hcall", "signed_tdiv",
                          [V("p"), cf_call(128)]))]},
    }
    if extra_fns:
        fns.update(extra_fns)
    p = gen.Program(
        functions=fns,
        glyphs=[gen.GlyphProgram(0x48, ops=list(OPS),
                                 scalar_stmts=stmts)])
    if prep_stmts is not None:
        p.prep_stmts = prep_stmts
    return p


def run_gid(path, binary):
    vtlib.FTRUN = str(Path(__file__).parent.parent / "kit"
                      / "patched" / binary)
    r, _ = vtlib.run(str(path), ppem=32, interp=35,
                     flags=vtlib.NOAUTO | 0x80, gids=(43,))
    return r[0]


def test_hcall(tmp: Path) -> None:
    # y == want のとき pt3 を +64 する生 asm (SVTCA1; PUSHB 3,64;
    # SHPIX)。基準 (y=0) との差で判定する。
    def gate(want):
        return [("if", ("bin", "==", V("y"), L(want)),
                 [("raw", bytes([0x00, 0xB1, 3, 64, 0x38]))], None)]

    cases = [
        # (名前, stmts, want, glyph scratch, prep_stmts)
        ("tdiv-mayleak2",
         [D("y", ("hcall", "signed_tdiv", [L(256), cf_call(128)]))],
         2, 2, None),
        ("tdiv-wrap2",
         [D("y", ("hcall", "signed_tdiv",
                  [L(256), ("call", "wrap", [L(128)])]))],
         2, 2, None),
        ("mmd-mayleak2",
         [D("y", ("hcall", "mod_mul_div",
                  [L(16), cf_call(128), L(1024)]))],
         2, 3, None),
        ("mmd-mayleak3",
         [D("y", ("hcall", "mod_mul_div",
                  [L(16), L(128), cf_call(1024)]))],
         2, 3, None),
        ("lerp-mayleak4",
         [D("y", ("hcall", "lerp32",
                  [L(0), L(4), L(1), cf_call(2)]))],
         2, 4, None),
        ("bitop-mayleak3",
         [D("y", ("hcall", "bitop", [L(6), L(3), cf_call(0)]))],
         2, 3, None),
        ("nested-bin-hcall",
         [D("y", ("bin", "+", L(64),
                  ("hcall", "signed_tdiv", [L(256), cf_call(128)])))],
         66, 3, None),
        ("hcall-in-call-arg",
         [D("y", ("call", "add2",
                  [L(0), ("hcall", "signed_tdiv",
                          [L(256), cf_call(128)])]))],
         2, 3, None),
        ("hcall-in-fn",
         [D("y", ("call", "hf", [L(256)]))],
         2, 0, None),
        ("hcall-in-prep",
         [D("y", V("gy"))],
         2, 0,
         [D("gy", ("hcall", "signed_tdiv", [L(256), cf_call(128)]))]),
        # ガード: MayLeak が先頭のみ / 均衡 asm は従来列 (scratch 0)
        ("tdiv-mayleak1-guard",
         [D("y", ("hcall", "signed_tdiv", [cf_call(128), L(64)]))],
         2, 0, None),
        ("tdiv-balanced-guard",
         [D("y", ("hcall", "signed_tdiv",
                  [L(256), ("call", "bal", [L(128)])]))],
         2, 0, None),
    ]
    base_out = tmp / "base.ttf"
    gen.modify_generated(DEJAVU, base_out, mp.ModifyConfig(),
                         hcall_prog([D("y", L(0))] + gate(2)))
    base_pt = {b: run_gid(base_out, b)["pts"][3][1]
               for b in ("ftrun", "ftrun2121")}
    for name, stmts, want, want_scratch, prep in cases:
        out = tmp / f"{name}.ttf"
        g = gen.modify_generated(
            DEJAVU, out, mp.ModifyConfig(),
            hcall_prog(stmts + gate(want), prep_stmts=prep))
        pool = g.storage_plan.scratch_pools.get("glyph:0", (0, 0))
        ok = pool[1] == want_scratch
        detail = f"(pool={pool} peak={g.static_stack_peak}"
        if name == "hcall-in-prep":
            prep_pool = g.storage_plan.scratch_pools.get(
                "main", (0, 0))
            ok = ok and prep_pool[1] == 2
            detail += f" prep_pool={prep_pool}"
        if name == "hcall-in-fn":
            fn_pool = g.storage_plan.scratch_pools.get("hf", (0, 0))
            ok = ok and fn_pool[1] == 2
            detail += f" hf_pool={fn_pool}"
        for binary in ("ftrun", "ftrun2121"):
            r = run_gid(out, binary)
            dy = r["pts"][3][1] - base_pt[binary]
            ok = ok and r["err"] == 0 and dy == 64
            detail += f" {binary}:err={r['err']},dy={dy}"
        check(f"hcall {name} scratch={want_scratch} pt3+64",
              ok, detail + ")")


def test_build_plan() -> None:
    functions = {
        'cf': {'params': ['a'],
               'body': [('raw', CLEAR), ('return', V('a'))]},
        'wrap': {'params': ['a'],
                 'body': [('return', ('call', 'cf', [V('a')]))]},
        'bal': {'params': ['a'],
                'body': [('raw', bytes([0xB0, 1, 0x21])),
                         ('return', V('a'))]},
    }
    check("build_plan: 導出表が tsc と一致",
          splan._MAY_LEAK_FIXED == tsc._RAW_FIXED)
    for label, fns in [
            ("clear+wrap+bal", functions),
            ("dynamic-pop", {'f': {'params': [], 'body': [
                ('raw', bytes([0xB0, 1, 0x32])),
                ('return', L(1))]}}),
            ("if-mismatch", {'f': {'params': [], 'body': [
                ('raw', bytes([0xB0, 1, 0x58, 0xB0, 1, 0x59])),
                ('return', L(1))]}}),
            ("non-bytes-raw", {'f': {'params': [], 'body': [
                ('raw', 'x'), ('return', L(1))]}})]:
        check(f"build_plan: may_leak_fns 導出一致 {label}",
              splan.may_leak_fns(fns) == tsc.may_leak_fns(fns),
              f"({sorted(splan.may_leak_fns(fns))})")

    def plan_for(stmts, **kw):
        return splan.build_plan(
            base_storage=0, prep_stmts=[], top_tapes=[],
            glyphs=[{'scalar_stmts': stmts, 'stab': None,
                     'npts': 0, 'needs_shift': False}],
            functions=functions, helpers=[], helper_sizes={},
            helper_deps={}, **kw)

    bin_stmts = [D('y', ('bin', '+', L(64), cf_call(128)))]
    omit = plan_for(bin_stmts)
    explicit = plan_for(
        bin_stmts, may_leak_fns=tsc.may_leak_fns(functions))
    empty = plan_for(bin_stmts, may_leak_fns=frozenset())
    check("build_plan: 省略時は保護 spill 計上 (二項)",
          omit.scratch_pools['glyph:0'][1] == 1
          and omit.total_storage == explicit.total_storage
          and omit.scratch_pools == explicit.scratch_pools,
          f"(omit={omit.scratch_pools['glyph:0']} "
          f"total={omit.total_storage})")
    # round12: 明示空集合でも導出集合との和集合で計上する
    # (旧・空集合尊重で計上なし、からの追随)
    check("build_plan: 明示空集合でも導出で計上 (round12)",
          empty.scratch_pools['glyph:0'][1] == 1
          and empty.total_storage == omit.total_storage)
    hcall_stmts = [D('y', ('hcall', 'signed_tdiv',
                           [L(256), cf_call(128)]))]
    omit_h = plan_for(hcall_stmts)
    check("build_plan: 省略時は hcall spill 計上",
          omit_h.scratch_pools['glyph:0'][1] == 2,
          f"(pool={omit_h.scratch_pools['glyph:0']})")
    wrap_stmts = [D('y', ('bin', '+', L(64),
                          ('call', 'wrap', [L(128)])))]
    check("build_plan: 省略時も推移 wrap を計上",
          plan_for(wrap_stmts).scratch_pools['glyph:0'][1] == 1)
    bal_stmts = [D('y', ('bin', '+', L(64),
                         ('call', 'bal', [L(128)])))]
    check("build_plan: 均衡 asm は省略時も計上なし",
          plan_for(bal_stmts).scratch_pools['glyph:0'][1] == 0)
    # scratch_demand 単体: tsc 側と同一式
    for label, node in [
            ("hcall2", ('hcall', 'signed_tdiv', [L(1), cf_call(2)])),
            ("hcall4", ('hcall', 'lerp32',
                        [L(0), L(4), L(1), cf_call(2)])),
            ("hcall-first", ('hcall', 'signed_tdiv',
                             [cf_call(2), L(1)])),
            ("nested", ('bin', '+', L(1),
                        ('hcall', 'signed_tdiv',
                         [L(1), cf_call(2)])))]:
        may = frozenset({'cf'})
        check(f"scratch_demand 一致 {label}",
              splan.scratch_demand(node, may)
              == tsc.scratch_demand(node, may),
              f"({splan.scratch_demand(node, may)})")


def main() -> int:
    test_prep_call()
    with tempfile.TemporaryDirectory() as td:
        test_hcall(Path(td))
    test_build_plan()
    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"{passed}/{len(RESULTS)} PASS (round11 K05/K06)")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
