#!/usr/bin/env python3
"""K06 round3 Modify: select=All TH238 と実コスト係数検証。

round2 残FAIL「Modify直接APIでTH238警告なし、推定係数は
Standalone基準でModify実コスト未測定」への対応。

実測で判明した旧 Modify 生成の問題: RNG進行・変位算術を頂点
ごとにインライン展開しており Discrete で約1,068B/点・
約9,650命令/点、P>=31 で glyph命令長32,767B超の未捕捉
struct.error、P>=62 相当で TH111 となり、FreeType 総命令数
上限 (1M) より先にコード量で死んでいた。TH238 を足すだけでは
到達不能な警告になるため、生成を仕様5.6.2(3) の16倍
アンロールループ＋共有ヘルパ (schrage/signed_mod/lerp32) 形へ
Standalone と揃え、その上で同じ固定係数の推定式で TH238 を
直接 Program API でも送出する。

本テストは境界での警告有無と FreeType err=0/139 の対応、
INSCNT 実測と推定の近接 (5%以内)、コード量 O(1)、変位場の
仕様モデル一致、ソース経路での二重警告なしを検証する。
失敗は FAIL 明示・非0終了。GA/完了宣言はしない。
compiler8 で偶奇生成を替えたため境界は Discrete 184/188 等へ
追随した (旧 136/140)。
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import generate as gen
import modify_proto as mp
import source as srcmod
import vtlib
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import ttProgram
from fullpath import stab_all_estimate as fp_estimate
from stage2_cases import build_outline_font
from vtlib import PC32, op

RESULTS = []
KIT = Path(__file__).parent.parent / "kit" / "patched"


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


def make(tmp, name, p, stab, t=0):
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
    if t:
        f = TTFont(str(out))
        prep = f["prep"].program.getBytecode() if "prep" in f else b""
        prep += PC32(g.plan.stab_slot) + PC32(t) + op("WS")
        if "prep" not in f:
            f["prep"] = newTable("prep")
            f["prep"].program = ttProgram.Program()
        f["prep"].program.fromBytecode(prep)
        f.save(str(out))
    return g, out


def ft(path, binary="ftruncnt"):
    exe = KIT / binary
    env = dict(os.environ, INSCNT="1") if binary == "ftruncnt" else None
    o = subprocess.run([str(exe), str(path), "16", "35", "8088", "1"],
                       capture_output=True, text=True, timeout=120,
                       env=env)
    m = re.search(r"gid=1 err=(\d+)", o.stdout)
    ins = [int(c) for rng, c in re.findall(
        r"INSCNT range=(\d) count=(\d+)", o.stderr) if rng == "3"]
    return (int(m.group(1)) if m else -1), (ins[0] if ins else None)


def stab(stepping="Discrete", k=10, default=32, select="All", **kw):
    return dict(interval=k, select=select, stepping=stepping,
                default=default, **kw)


# --- 推定式: fullpath と同値 (係数共有の固定) -------------------------------

def test_estimate_shared():
    bad = []
    for stepping in ("Discrete", "Continuous"):
        for k in (1, 2, 10, 100000, 1000000007, 2147483647):
            for amp in (0, 32, -32, 2147483647, -2147483648):
                for exc_m, exc_f in (
                        ((), ()),
                        (((0, 9, 128, None),), ((0, 9, 128, None),)),
                        (((0, 9, 128, 0),), ((0, 9, 128, "X"),)),
                        (((5, 5, -64, 1),), ((5, 5, -64, "Y"),))):
                    a = gen.stab_all_estimate(100, stepping, k, amp,
                                              exc_m)
                    b = fp_estimate(100, stepping, k, amp, exc_f)
                    if a != b:
                        bad.append((stepping, k, amp, exc_m, a, b))
    check("推定式はfullpathと同値", not bad, f"(bad={bad[:2]})")


# --- TH238 境界 + FreeType 対応 + 推定近接 ----------------------------------

BOUNDARY = (
    ("disc-184", 184, stab(), 0, False),
    ("disc-188", 188, stab(), 0, True),
    ("cont-k10-64-r5", 64, stab("Continuous"), 5, False),
    ("cont-k10-72-r5", 72, stab("Continuous"), 5, True),
    # round8: 推定は最悪 r_t (k/3) 基準のため実測も t=k/3。
    ("cont-kbig-16", 16, stab("Continuous", k=1000000007),
     333333002, False),
    ("cont-kbig-20", 20, stab("Continuous", k=1000000007),
     333333002, True),
    ("disc-amp0-324", 324, stab(default=0), 0, False),
    ("disc-amp0-328", 328, stab(default=0), 0, True),
    ("cont-k1-184", 184, stab("Continuous", k=1), 0, False),
    ("cont-k1-188", 188, stab("Continuous", k=1), 0, True),
    ("rsp-cont-200", 200, stab("Continuous",
                               select="RandomSinglePoint"), 5, False),
)


def test_boundary(tmp):
    for name, p, st, t, warn in BOUNDARY:
        g, out = make(tmp, name, p, st, t)
        err, cnt = ft(out)
        err2, _ = ft(out, "ftrun2121")
        est = gen.stab_all_estimate(p, st["stepping"], st["interval"],
                                    st["default"])
        check(f"th238-{name}",
              g.warnings == (["TH238"] if warn else [])
              and err == (139 if warn else 0)
              and err2 == (139 if warn else 0),
              f"(warn={g.warnings} err={err}/{err2} inscnt={cnt} "
              f"est={est})")
        if not warn and st["select"] == "All":
            # r_t=0 の Continuous は最悪ケース推定より安いのが
            # 正しい (境界表の cont は r=5 / r~k/2 で測る)。
            check(f"estimate-close-{name}",
                  cnt is not None and abs(cnt - est) <= 0.05 * est,
                  f"(inscnt={cnt} est={est})")


def test_code_size_o1(tmp):
    for stepping in ("Discrete", "Continuous"):
        lens = []
        for p in (20, 200):
            g, _out = make(tmp, f"o1-{stepping}-{p}", p,
                           stab(stepping))
            lens.append(len(g.payload.glyph_instr[1]))
            check(f"alloc20-{stepping}-{p}",
                  g.storage_plan.stab_allocs[0] == 20
                  and "schrage" in g.helpers,
                  f"(alloc={g.storage_plan.stab_allocs} "
                  f"helpers={g.helpers})")
        check(f"code-size-o1-{stepping}", lens[0] == lens[1],
              f"(lens={lens})")


# --- 変位場モデル一致 --------------------------------------------------------

def _advance(x):
    y = 16807 * (x % 127773) - 2836 * (x // 127773)
    return y + 2147483647 if y < 0 else y


def _disp(d, u):
    if d == 0:
        return 0
    mag = (u - 1) % (abs(d) + 1) if abs(d) < 2147483647 else u - 1
    return (1 if u % 2 == 0 else -1) * (1 if d > 0 else -1) * mag


def field_all(gid, npts, s, default, exceptions):
    amps = [(default, None)] * npts
    seen = set()
    for pts, disp, mask in exceptions:
        for pt in pts:
            if pt not in seen:
                seen.add(pt)
                amps[pt] = (disp, mask)
    x = _advance(((s ^ (gid * 32749)) & 0x7FFFFFFF) % 2147483646 + 1)
    out = []
    for d, mask in amps:
        x = _advance(x)
        dx = _disp(d, x) if mask in (None, 0) else 0
        x = _advance(x)
        dy = _disp(d, x) if mask in (None, 1) else 0
        out.append((dx, dy))
    return out


def _lerp(a, b, r, k):
    v = Fraction((k - r) * a + r * b, k)
    q = (abs(v) + Fraction(1, 2)).numerator // \
        (abs(v) + Fraction(1, 2)).denominator
    return q if v >= 0 else -q


def expected(gid, npts, t, st):
    k = st["interval"]
    s, r = divmod(t, k)
    f0 = field_all(gid, npts, s, st["default"],
                   st.get("exceptions", []))
    if st["stepping"] == "Discrete" or k == 1:
        return f0
    f1 = field_all(gid, npts, s + 1, st["default"],
                   st.get("exceptions", []))
    return [(_lerp(a[0], b[0], r, k), _lerp(a[1], b[1], r, k))
            for a, b in zip(f0, f1)]


def run_pts(path, binary):
    vtlib.FTRUN = str(KIT / binary)
    r, _ = vtlib.run(str(path), ppem=16, interp=35,
                     flags=vtlib.NOAUTO | 0x80, gids=(1,))
    return r[0]


def test_semantics(tmp):
    p = 20
    _g, base = make(tmp, "sem-base", p, None)
    cases = (
        ("disc-exc-mask-neg", stab(default=-32, exceptions=[
            ([0, 1, 2, 3], 128, 0), ([5], -64, 1)]), 7),
        ("cont-exc", stab("Continuous", k=3, default=16, exceptions=[
            (list(range(10)), 64, None)]), -4),
        ("disc-huge", stab(default=2147483647), 0),
        ("disc-huge-neg", stab(default=-2147483648), 3),
        ("disc-amp0-exc", stab(default=0, exceptions=[
            ([2, 3], 96, None)]), 11),
        ("cont-k1-tmax", stab("Continuous", k=1, default=32),
         2147483647),
        ("disc-partial16", stab(default=48), 23),  # P=20 端数ガード
    )
    for name, st, t in cases:
        g, out = make(tmp, f"sem-{name}", p, st, t)
        want = expected(1, p, t, st)
        for binary in ("ftrun", "ftrun2121"):
            d0 = run_pts(base, binary)
            d1 = run_pts(out, binary)
            got = [(d1["pts"][i][0] - d0["pts"][i][0],
                    d1["pts"][i][1] - d0["pts"][i][1])
                   for i in range(p)]
            check(f"model-{name}-{binary}",
                  d1["err"] == 0 and got == want,
                  f"(err={d1['err']} got={got[:3]} want={want[:3]})")


# --- グリフごと / 致命時抑制 / ソース経路 -------------------------------------

def test_per_glyph_and_fatal(tmp):
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    inp = tmp / "two-in.ttf"
    fb = FontBuilder(2048, isTTF=True)
    fb.setupGlyphOrder([".notdef", "G", "H"])
    fb.setupCharacterMap({0x47: "G", 0x48: "H"})
    gl = {}
    for name, p in ((".notdef", 4), ("G", 188), ("H", 188)):
        pen = TTGlyphPen(None)
        pts = subdiv(p)[0]
        pen.moveTo(pts[0][:2])
        for x, y, _on in pts[1:]:
            pen.lineTo((x, y))
        pen.closePath()
        gl[name] = pen.glyph()
    fb.setupGlyf(gl)
    fb.setupHorizontalMetrics({n: (2000, 100) for n in gl})
    fb.setupHorizontalHeader(ascent=1500, descent=-300)
    fb.setupNameTable({"familyName": "T", "styleName": "R"})
    fb.setupOS2()
    fb.setupPost()
    fb.font["maxp"].maxStorage = 0
    fb.save(str(inp))
    prog = gen.Program(glyphs=[
        gen.GlyphProgram(cp, ops=[], ignore_dof=True, stab=stab())
        for cp in (0x47, 0x48)])
    g = gen.modify_generated(inp, tmp / "two.ttf",
                             mp.ModifyConfig(mode="replace"), prog)
    check("th238-per-glyph", g.warnings == ["TH238", "TH238"],
          f"(warn={g.warnings})")
    # 致命診断では警告は残らない (例外で生成自体が止まる)
    bad = gen.Program(glyphs=[gen.GlyphProgram(
        0x47, ops=[], ignore_dof=True,
        stab=stab(exceptions=[([999], 32, None)]))])
    try:
        gen.modify_generated(inp, tmp / "bad.ttf",
                             mp.ModifyConfig(mode="replace"), bad)
        check("th238-suppressed-by-fatal", False, "(エラーなし)")
    except mp.ModifyError as e:
        check("th238-suppressed-by-fatal", e.code == "TH073",
              f"({e.code})")


def test_source_route(tmp):
    for p, warn in ((184, []), (188, ["TH238"])):
        inp = tmp / f"src{p}-in.ttf"
        build_outline_font(str(inp), subdiv(p), b"")
        f = TTFont(str(inp))
        f["maxp"].maxStorage = 0
        f.save(str(inp))
        src = ('unsafe(AllowCorruptor) glyph("G") { '
               "VerticalPair.Leftmost.AlignToGrid(); "
               "HorizontalBar.Middle.AlignToGrid(); "
               "stab { interval = 10.frames; stepping = Discrete; "
               "select = All; displacement { default = 0.5.px; } } }")
        g = srcmod.modify_source(inp, tmp / f"src{p}.ttf",
                                 mp.ModifyConfig(mode="replace"), src)
        check(f"source-route-{p}", g.warnings == warn,
              f"(warn={g.warnings})")


def main():
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        for name, fn in (
                ("test_estimate_shared", lambda: test_estimate_shared()),
                ("test_boundary", lambda: test_boundary(tmp)),
                ("test_code_size_o1", lambda: test_code_size_o1(tmp)),
                ("test_semantics", lambda: test_semantics(tmp)),
                ("test_per_glyph_and_fatal",
                 lambda: test_per_glyph_and_fatal(tmp)),
                ("test_source_route", lambda: test_source_route(tmp))):
            try:
                fn()
            except Exception as e:  # noqa: BLE001
                check(name, False, f"(例外 {type(e).__name__}: {e})")
    passed = sum(1 for _n, ok in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
