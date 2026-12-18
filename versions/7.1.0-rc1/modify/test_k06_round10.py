#!/usr/bin/env python3
"""K06 round10 Modify: MayLeakAsm operand-protection lowering.

The shared tsc.Comp generation now lowers the spec 5.5.1/
5.5.2 protection columns (assign/binary/tape/while-for
condition) in the Modify profile too: spills come from the
planned scratch pool (storage_plan counts them via the
may_leak_fns set passed from generate), and the generated
bytecode peak is measured by the existing CFG analysis, so
maxStackElements follows the protected columns.

Direct-API evidence: a CLEAR[] raw function called next to
pre-stacked operands plans 1-2 scratch slots and keeps the
measured peak at 3.  Source-route evidence: a protected
binary result gates a +1px shift of DejaVu H pt3 on both
FreeType builds.  A leaking asm function stays rejected;
protection does not make it acceptable.

失敗は FAIL 明示・非0終了。GA/完了宣言はしない。
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent
                       / "kit" / "patched"))
import generate as gen
import modify_proto as mp
import source as srcmod
import vtlib

RESULTS = []
DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
OPS = [("align", ("stem", "Leftmost")),
       ("align", ("edge", "Baseline"))]
CLEAR = bytes([0x22])
ALIGN = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
         'Baseline.AlignToGrid(); }')
ASM_SHIFT = ('unsafe(AllowStackGlitch) { asm { PUSHB[1] 3, 64; '
             'SHPIX[]; } }')


def run_gid(path, gid=43, ppem=32, binary="ftrun"):
    vtlib.FTRUN = str(Path(__file__).parent.parent / "kit"
                      / "patched" / binary)
    r, _ = vtlib.run(str(path), ppem=ppem, interp=35,
                     flags=vtlib.NOAUTO | 0x80, gids=(gid,))
    return r[0]


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def prog(stmts):
    return gen.Program(
        functions={
            "cf": {"params": ["a"],
                   "body": [("raw", CLEAR),
                            ("return", ("lit", 128))]},
            "wrap": {"params": ["a"],
                     "body": [("return",
                               ("call", "cf",
                                [("var", "a")]))]}},
        glyphs=[gen.GlyphProgram(0x48, ops=list(OPS),
                                 scalar_stmts=stmts)])


def test_direct(tmp):
    cf = ("call", "cf", [("lit", 1)])
    cases = [
        # (name, stmts, planned glyph scratch)
        ("assign", [("decl", "y", cf)], 0),
        ("binary",
         [("decl", "y", ("bin", "+", ("lit", 64), cf))], 1),
        ("binary-wrap",
         [("decl", "y",
           ("bin", "+", ("lit", 64),
            ("call", "wrap", [("lit", 1)])))], 1),
        ("nested",
         [("decl", "y",
           ("bin", "+", ("lit", 64),
            ("bin", "+", ("lit", 128), cf)))], 2),
        ("tape-compound",
         [("tape", "arr", 4),
          ("twrite", "arr", ("lit", 1), ("lit", 64)),
          ("tcompound", "arr", ("lit", 1), "+", cf)], 2),
        ("while-cond",
         [("decl", "y", ("lit", 64)),
          ("while", ("bin", ">", cf, ("lit", 64)),
           [("assign", "y", ("lit", 192)), ("break",)])], 0),
    ]
    for name, stmts, want_scratch in cases:
        g = gen.modify_generated(
            DEJAVU, tmp / f"{name}.ttf", mp.ModifyConfig(),
            prog(stmts))
        pool = g.storage_plan.scratch_pools.get(
            "glyph:0", (0, 0))
        check(f"直接API {name} scratch={want_scratch} peak=3",
              pool[1] == want_scratch
              and g.static_stack_peak == 3
              and g.payload.max_stack == 3,
              f"(pool={pool} peak={g.static_stack_peak})")


def test_source_ft(tmp):
    src = ('fpgm { fn cf(a: int) -> px { '
           'unsafe(AllowStackGlitch) { asm { CLEAR[]; } } '
           'return 2.px; } } '
           'glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
           'Baseline.AlignToGrid(); '
           'compute { var y: px = 1.px + cf(1); '
           f'if (y == 3.px) {{ {ASM_SHIFT} }} }} }}')
    out = tmp / "src.ttf"
    base = tmp / "base.ttf"
    srcmod.modify_source(DEJAVU, out, mp.ModifyConfig(), src)
    srcmod.modify_source(DEJAVU, base, mp.ModifyConfig(),
                         ALIGN)
    for binary in ("ftrun", "ftrun2121"):
        d0 = run_gid(base, binary=binary)
        d1 = run_gid(out, binary=binary)
        dx = d1["pts"][3][0] - d0["pts"][3][0]
        check(f"ソース経路 保護二項 {binary} pt3 +64",
              d1["err"] == 0 and dx == 64,
              f"(err={d1['err']} dx={dx})")


def main():
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        test_direct(tmp)
        test_source_ft(tmp)
    passed = sum(1 for _n, ok in RESULTS if ok)
    print(f"{passed}/{len(RESULTS)} PASS "
          "(K06 round10 Modify)")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
