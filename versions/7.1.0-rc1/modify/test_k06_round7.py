#!/usr/bin/env python3
"""K06 round7 Modify: TH238 coefficient refit, when_pts strict
operation boundaries, asm residual depth in bytecode peak.

- Estimate coefficients are shared with fullpath (spec
  5.6.2(3)): amplitude-dependent axis cost and singleton/range
  exception selection, re-measured with ftruncnt INSCNT on
  Modify generation (many-interval and near-huge amplitude
  cases that the old flat coefficients overestimated by
  ~10% / ~42%).
- when operation boundaries are explicit: source route emits
  one when_pts point-set op per action; separate single-point
  when ops are never bundled by guessing (warning multiplicity
  and s_tmp allocation are per operation).
- Modify peak accounting is CFG analysis over the generated
  bytecode, so a raw asm residual depth composes into the
  following when batch peak (verified, not assumed).

失敗は FAIL 明示・非0終了。GA/完了宣言はしない。
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import generate as gen
import modify_proto as mp
import source as srcmod
from fontTools.ttLib import TTFont
from fullpath import stab_all_estimate as fp_estimate
from stage2_cases import build_outline_font

RESULTS = []
KIT = Path(__file__).parent.parent / "kit" / "patched"
DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BASE_OPS = [("align", ("stem", "Leftmost")),
            ("align", ("edge", "Baseline"))]
BASELINE_PTS = [6, 7, 10, 11]


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def subdiv(p):
    pts = []
    per = p // 4
    for i in range(per):
        pts.append((100 + 400 * i // per, 0, 1))
    for i in range(per):
        pts.append((500, 700 * i // per, 1))
    for i in range(per):
        pts.append((500 - 400 * i // per, 700, 1))
    for i in range(per):
        pts.append((100, 700 - 700 * i // per, 1))
    return [pts]


def make_stab(tmp, name, p, stab):
    inp = tmp / f"{name}-in.ttf"
    out = tmp / f"{name}.ttf"
    build_outline_font(str(inp), subdiv(p), b"")
    f = TTFont(str(inp))
    f["maxp"].maxStorage = 0
    f.save(str(inp))
    prog = gen.Program(glyphs=[gen.GlyphProgram(
        0x47, ops=[], ignore_dof=True, stab=stab)])
    g = gen.modify_generated(inp, out, mp.ModifyConfig(mode="replace"),
                             prog)
    return g, out


def ft_count(path):
    o = subprocess.run(
        [str(KIT / "ftruncnt"), str(path), "16", "35", "8088", "1"],
        capture_output=True, text=True, timeout=120,
        env=dict(os.environ, INSCNT="1"))
    m = re.search(r"gid=1 err=(\d+)", o.stdout)
    ins = [int(c) for rng, c in re.findall(
        r"INSCNT range=(\d) count=(\d+)", o.stderr) if rng == "3"]
    return (int(m.group(1)) if m else -1), (ins[0] if ins else None)


def stab(stepping="Discrete", k=10, default=32, **kw):
    return dict(interval=k, select="All", stepping=stepping,
                default=default, **kw)


# --- 推定式共有 + 実測近接 ---------------------------------------------------

def test_estimate(tmp):
    bad = []
    for stepping in ("Discrete", "Continuous"):
        for k in (1, 2, 10, 33554432, 1000000007):
            for amp in (0, 1, 32, 1000000, 2147483646,
                        2147483647, -2147483648):
                for exc_m, exc_f in (
                        ((), ()),
                        (((0, 0, 128, None), (2, 2, 128, None)),
                         ((0, 0, 128, None), (2, 2, 128, None))),
                        (((0, 9, 128, 0),), ((0, 9, 128, "X"),))):
                    a = gen.stab_all_estimate(100, stepping, k, amp,
                                              exc_m)
                    b = fp_estimate(100, stepping, k, amp, exc_f)
                    if a != b:
                        bad.append((stepping, k, amp, a, b))
    check("推定式はfullpathと同値 (round7係数)", not bad,
          f"(bad={bad[:2]})")

    # 実測近接: 旧係数が大きく外していた条件を含む
    cases = (
        ("exc-alt-50iv", 100,
         stab(exceptions=[([i], 128, None)
                          for i in range(0, 100, 2)]),
         [(i, i, 128, None) for i in range(0, 100, 2)]),
        ("exc-range-10iv", 100,
         stab(exceptions=[(list(range(i, i + 5)), 128, None)
                          for i in range(0, 100, 10)]),
         [(i, i + 4, 128, None) for i in range(0, 100, 10)]),
        ("amp-near-huge", 100, stab(default=2147483646), ()),
        ("amp1", 100, stab(default=1), ()),
        ("amp-1m", 100, stab(default=1000000), ()),
    )
    for name, p, st, iv in cases:
        g, out = make_stab(tmp, name, p, st)
        err, cnt = ft_count(out)
        est = gen.stab_all_estimate(p, st["stepping"],
                                    st["interval"], st["default"],
                                    iv)
        check(f"推定近接 {name}",
              err == 0 and cnt is not None
              and abs(est / cnt - 1) < 0.03
              and g.warnings == [],
              f"(est={est} inscnt={cnt} "
              f"ratio={est / cnt:.4f} warn={g.warnings})"
              if cnt else f"(err={err} cnt={cnt})")


# --- when_pts 操作境界 --------------------------------------------------------

def generate(tmp, name, ops, scalar_stmts=None):
    src = tmp / "in.ttf"
    if not src.exists():
        shutil.copy(DEJAVU, src)
    return gen.modify_generated(
        src, tmp / f"{name}.ttf", mp.ModifyConfig(),
        gen.Program(glyphs=[gen.GlyphProgram(
            0x48, ops=ops, scalar_stmts=scalar_stmts or [])]))


def test_when_pts(tmp):
    # 別々の単頂点 when (同条件・連続) は束ねない
    g = generate(tmp, "singles", BASE_OPS + [
        ("when", pt, 1, [(8, 20)], 32) for pt in BASELINE_PTS])
    check("単頂点列は束ねない",
          g.warnings == ["TH206"] * 4
          and g.storage_plan.shift_slots == {},
          f"(warn={g.warnings} shift={g.storage_plan.shift_slots})")
    # when_pts 1操作は EdgeRef と同一生成・警告1回・s_tmp確保
    g_edge = generate(tmp, "edge", BASE_OPS + [
        ("when_edge", "Baseline", [(8, 20)], 32)])
    g_pts = generate(tmp, "pts", BASE_OPS + [
        ("when_pts", BASELINE_PTS, 1, [(8, 20)], 32)])
    check("when_ptsはEdgeRefと同一生成",
          g_pts.payload.glyph_instr == g_edge.payload.glyph_instr
          and g_pts.warnings == ["TH206"]
          and g_pts.storage_plan.shift_slots
          == g_edge.storage_plan.shift_slots,
          f"(warn={g_pts.warnings})")
    # 形式不正は TH073 (空・重複・範囲外点)
    for name, ops in (
            ("empty", [("when_pts", [], 1, [(8, 20)], 32)]),
            ("dup", [("when_pts", [6, 6], 1, [(8, 20)], 32)]),
            ("oob", [("when_pts", [9999], 1, [(8, 20)], 32)])):
        try:
            generate(tmp, f"bad-{name}", BASE_OPS + ops)
        except mp.ModifyError as e:
            check(f"when_pts {name}はTH073", e.code == "TH073",
                  f"({e.code})")
        else:
            check(f"when_pts {name}はTH073", False, "(エラーなし)")

    # ソース経路: 別々の PointRef アクションは別操作
    # (各 TH206、s_tmp なし)、EdgeRef 1アクションは1操作
    def run_src(name, body):
        text = ('unsafe(RawPoints) glyph("H") { '
                'VerticalPair.Leftmost.AlignToGrid(); '
                f'Baseline.AlignToGrid(); {body} }}')
        return srcmod.modify_source(
            DEJAVU, tmp / f"{name}.ttf", mp.ModifyConfig(), text)

    g = run_src("src-two-points",
                'when (ppem) { in 8..20 => raw_pt(6).ShiftY(0.5.px); '
                'in 8..20 => raw_pt(7).ShiftY(0.5.px); }')
    # first-match: 2番目のアームは完全影蔽で TH235 側。別ブロックで確認
    g2 = run_src("src-two-blocks",
                 'when (ppem) { in 8..20 => raw_pt(6).ShiftY(0.5.px); } '
                 'when (ppem) { in 8..20 => raw_pt(7).ShiftY(0.5.px); }')
    check("ソース別PointRefは別操作 (TH206x2・s_tmpなし)",
          g2.warnings == ["TH206", "TH206"]
          and g2.storage_plan.shift_slots == {},
          f"(warn={g2.warnings} shift={g2.storage_plan.shift_slots} "
          f"shadowed-arm warn={g.warnings})")
    g3 = run_src("src-edge",
                 'when (ppem) { in 8..20 => Baseline.ShiftY(0.5.px); }')
    check("ソースEdgeRefは1操作 (TH206x1・s_tmpあり)",
          g3.warnings == ["TH206"]
          and 0 in g3.storage_plan.shift_slots,
          f"(warn={g3.warnings} shift={g3.storage_plan.shift_slots})")


# --- asm 残余深度 (Modify バイトコード peak) ----------------------------------

def test_asm_residual_peak(tmp):
    # when_pts 帯域内: 4頂点x16ppem=64ペアで peak 129
    ops = BASE_OPS + [("when_pts", BASELINE_PTS, 1, [(9, 56)], 32)]
    g = generate(tmp, "peak-clean", ops)
    check("whenバッチpeak129",
          g.static_stack_peak == 129, f"({g.static_stack_peak})")
    # raw asm が2要素残すと後続 when バッチ peak に合成される
    # (CFG 解析。入口深度0基準の過小評価をしない)
    g = generate(tmp, "peak-leak", ops,
                 scalar_stmts=[("raw", bytes([0xB1, 1, 2]))])
    check("asm残余2+whenバッチpeak131",
          g.static_stack_peak == 131, f"({g.static_stack_peak})")
    g = generate(tmp, "peak-clear", ops,
                 scalar_stmts=[("raw", bytes([0xB1, 1, 2, 0x22]))])
    check("asm CLEAR後は残余なしpeak129",
          g.static_stack_peak == 129, f"({g.static_stack_peak})")


def main():
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        test_estimate(tmp)
        test_when_pts(tmp)
        test_asm_residual_peak(tmp)
    passed = sum(1 for _n, ok in RESULTS if ok)
    print(f"{passed}/{len(RESULTS)} PASS (K06 round7 Modify)")
    sys.exit(0 if passed == len(RESULTS) else 1)


if __name__ == "__main__":
    main()
