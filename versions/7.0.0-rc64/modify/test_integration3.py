#!/usr/bin/env python3
"""Modify 連携 第3段テスト: フルソース統合、非2048 cast一般化、
stab本体、when EdgeRef/複数区間、コンポーネント混在モード、
max_stack厳密化。失敗は FAIL 明示・非0終了。acceptance 見出し不変。
"""
from __future__ import annotations

import hashlib
import shutil
import struct
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import generate as gen
import modify_proto as mp
import source as srcmod
import vtlib

RESULTS = []
DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
NOTO = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def expect_error(name, code, fn):
    try:
        fn()
    except mp.ModifyError as e:
        check(name, e.code == code, f"({e.code}: {e.message})")
    except Exception as e:  # noqa: BLE001
        check(name, False, f"(想定外 {type(e).__name__}: {e})")
    else:
        check(name, False, "(エラーにならなかった)")


def run_gid(path, gid, ppem=32, binary="ftrun"):
    vtlib.FTRUN = str(Path(__file__).parent.parent / "kit" / "patched" / binary)
    r, _ = vtlib.run(str(path), ppem=ppem, interp=35,
                     flags=vtlib.NOAUTO | 0x80, gids=(gid,))
    return r[0]


def checksum_ok(path):
    data = Path(path).read_bytes()
    padded = data + b"\0" * ((4 - len(data) % 4) % 4)
    total = 0
    for i in range(0, len(padded), 4):
        total = (total + struct.unpack(">I", padded[i:i + 4])[0]) & 0xFFFFFFFF
    return total == 0xB1B0AFBA


BASE_OPS = [("align", ("stem", "Leftmost")), ("align", ("edge", "Baseline"))]


def test_cast(tmp):
    # Noto UPEM=1000, ppem=32: cast_px(500)=round(500*32*64/1000)=1024
    # cast_funits(2048)=round(2048*1000/(64*32))=1000
    for label, kind, arg, want_cvt in (
            ("cast_px", "cpx", 500, 1024), ("cast_funits", "cfu", 2048, 1000)):
        src, out = tmp / f"{label}-in.ttf", tmp / f"{label}-out.ttf"
        shutil.copy(NOTO, src)
        fn = {"params": ["x"], "body": [("return", ("cast", kind, ("var", "x")))]}
        prog = gen.Program(
            glyphs=[gen.GlyphProgram(0x48, ops=[
                ("constrain", "Leftmost", "Width", 0),
                ("align", ("edge", "Baseline"))])],
            cvt=[202], functions={"c": fn}, prep_call=("c", [arg], 0))
        g = gen.modify_generated(src, out, mp.ModifyConfig(), prog)
        check(f"{label} 非2048生成", out.exists() and checksum_ok(out),
              f"(helpers={g.helpers})")
        gid = g.glyph_gids[0x48]
        for binary in ("ftrun", "ftrun2121"):
            d = run_gid(out, gid, ppem=32, binary=binary)
            xs = sorted({x for x, _y in d["pts"]})
            width = xs[1] - xs[0]
            want_w = round(want_cvt * 32 * 64 / 1000)
            check(f"{label} {binary} 左ステム幅",
                  d["err"] == 0 and abs(width - want_w) <= 64,
                  f"(width={width} want~{want_w} cvt={want_cvt})")


def test_when_edge(tmp):
    src = tmp / "when-in.ttf"
    shutil.copy(DEJAVU, src)
    prog = gen.Program(glyphs=[gen.GlyphProgram(0x48, ops=BASE_OPS + [
        ("when_edge", "Baseline", [(8, 20), (30, 40)], 32),
        ("when", 0, 0, [(8, 20)], 32),
    ])])
    out = tmp / "when-out.ttf"
    g = gen.modify_generated(src, out, mp.ModifyConfig(), prog)
    base = gen.modify_generated(
        src, tmp / "when-base.ttf", mp.ModifyConfig(),
        gen.Program(glyphs=[gen.GlyphProgram(0x48, ops=BASE_OPS)]))
    gid = g.glyph_gids[0x48]
    check("when EdgeRef生成", checksum_ok(out), f"(warn={g.warnings})")
    for ppem, want in ((16, 32), (25, 0), (35, 32)):
        for binary in ("ftrun", "ftrun2121"):
            d0 = run_gid(tmp / "when-base.ttf", gid, ppem=ppem, binary=binary)
            d1 = run_gid(out, gid, ppem=ppem, binary=binary)
            dy = min(y for _x, y in d1["pts"]) - min(y for _x, y in d0["pts"])
            check(f"when EdgeRef {binary} ppem{ppem}",
                  d1["err"] == 0 and abs(dy - want) <= 8,
                  f"(dy={dy} want={want})")


def test_mixed(tmp):
    src = tmp / "mix-in.ttf"
    shutil.copy(DEJAVU, src)
    prog = gen.Program(glyphs=[gen.GlyphProgram(0x48, ops=BASE_OPS)])
    # prep のみ replace、他 keep-append
    cfg = mp.ModifyConfig(mode="keep-append", components={"prep": "replace"})
    out = tmp / "mix-out.ttf"
    g = gen.modify_generated(src, out, cfg, prog)
    check("混在 prep=replace 生成", checksum_ok(out),
          f"(modes={g.plan.modes} base_fdef={g.plan.base_fdef})")
    check("混在 prep=replace ベース",
          g.plan.base_fdef > 0 and g.plan.base_cvt > 0
          and g.plan.base_storage > 0)
    d = run_gid(out, g.glyph_gids[0x48], ppem=32)
    check("混在 prep=replace FreeType", d["err"] == 0, f"(err={d['err']})")
    # cvt replace + 既存命令保持は孤立参照保守停止 TH073
    cfg2 = mp.ModifyConfig(mode="keep-append", components={"cvt": "replace"})
    expect_error("混在 cvt=replace 孤立参照はTH073", "TH073",
                 lambda: gen.modify_generated(src, tmp / "mix2.ttf", cfg2, prog))


def test_source(tmp):
    src = tmp / "src-in.ttf"
    shutil.copy(DEJAVU, src)
    text = ('tokens { val W = 240.funits; } '
            'fpgm { fn dbl(p: int) -> int { return p + p; } } '
            'glyph("H") { VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); '
            'Baseline.AlignToGrid(); '
            'when (ppem) { in 8..20 => Baseline.ShiftY(0.5.px), '
            'in 30..40 => Baseline.ShiftY(1.px), } }')
    out = tmp / "src-out.ttf"
    g = srcmod.modify_source(src, out, mp.ModifyConfig(), text)
    check("ソース統合生成", checksum_ok(out), f"(warn={g.warnings})")
    d = run_gid(out, g.glyph_gids[0x48], ppem=16)
    check("ソース統合 FreeType", d["err"] == 0, f"(err={d['err']})")
    # 診断がソース経路で止まる (再帰 TH019)
    bad = ('fpgm { fn f(p: int) -> int { return f(p); } } '
           'glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
           'Baseline.AlignToGrid(); }')
    expect_error("ソース再帰はTH019", "TH019",
                 lambda: srcmod.modify_source(src, tmp / "src-bad.ttf",
                                              mp.ModifyConfig(), bad))
    # stab ソース
    text2 = ('unsafe(AllowCorruptor) glyph("H") { '
             'VerticalPair.Leftmost.AlignToGrid(); Baseline.AlignToGrid(); '
             'stab { interval = 10.frames; select = All; '
             'stepping = Discrete; displacement { default = 0.5.px; } } }')
    out2 = tmp / "src-stab.ttf"
    g2 = srcmod.modify_source(
        src, out2, mp.ModifyConfig(stab_host_time="relocate"), text2)
    check("ソース stab 生成", checksum_ok(out2),
          f"(helpers={g2.helpers} storage={g2.payload.new_storage})")


def _stab_expected(gid, npts, default):
    # t=0, s=0 の Discrete 変位場 (仕様 5.6.2 のモデル)
    x = ((0 ^ (gid * 32749)) & 0x7FFFFFFF) % 2147483646 + 1
    def advance(x):
        x = 16807 * (x % 127773) - 2836 * (x // 127773)
        return x + 2147483647 if x < 0 else x
    x = advance(x)
    out = []
    for _ in range(npts):
        ds = []
        for _axis in range(2):
            x = advance(x)
            u = x
            mag = (u - 1) % (abs(default) + 1)
            sign = 1 if u % 2 == 0 else -1
            ds.append(sign * (1 if default > 0 else -1) * mag)
        out.append(tuple(ds))
    return out


def test_stab(tmp):
    src = tmp / "stab-in.ttf"
    shutil.copy(DEJAVU, src)
    base_out = tmp / "stab-base.ttf"
    gb = gen.modify_generated(
        src, base_out, mp.ModifyConfig(),
        gen.Program(glyphs=[gen.GlyphProgram(0x48, ops=BASE_OPS)]))
    gid = gb.glyph_gids[0x48]
    for stepping in ("Discrete", "Continuous"):
        prog = gen.Program(glyphs=[gen.GlyphProgram(
            0x48, ops=BASE_OPS,
            stab={'interval': 10, 'select': 'All', 'stepping': stepping,
                  'default': 32, 'exceptions': [], 'inject': False})])
        out = tmp / f"stab-{stepping}.ttf"
        g = gen.modify_generated(
            src, out, mp.ModifyConfig(stab_host_time="relocate"), prog)
        check(f"stab {stepping} 生成", checksum_ok(out),
              f"(helpers={g.helpers} peak={g.static_stack_peak})")
        for binary in ("ftrun", "ftrun2121"):
            d0 = run_gid(base_out, gid, ppem=32, binary=binary)
            d1 = run_gid(out, gid, ppem=32, binary=binary)
            font0 = mp.open_input(src)
            contours0, _f = gen.extract_outline(font0, gid)
            npts = sum(len(c) for c in contours0)  # phantom 点を除く
            want = _stab_expected(gid, npts, 32)
            got = [(d1["pts"][i][0] - d0["pts"][i][0],
                    d1["pts"][i][1] - d0["pts"][i][1]) for i in range(npts)]
            check(f"stab {stepping} {binary} t=0変位場",
                  d1["err"] == 0 and got == want,
                  f"(got={got[:3]} want={want[:3]})")
    # RandomSinglePoint + inject + 例外
    prog = gen.Program(glyphs=[gen.GlyphProgram(
        0x48, ops=BASE_OPS,
        stab={'interval': 5, 'select': 'RandomSinglePoint',
              'stepping': 'Discrete', 'default': 16,
              'exceptions': [], 'inject': True})])
    out = tmp / "stab-rsp.ttf"
    g = gen.modify_generated(src, out, mp.ModifyConfig(stab_host_time="relocate"), prog)
    d = run_gid(out, gid, ppem=32)
    check("stab RandomSinglePoint+inject", checksum_ok(out) and d["err"] == 0)
    # forbid 共存は TH073
    expect_error("stab forbid はTH073", "TH073",
                 lambda: gen.modify_generated(src, tmp / "stab-x.ttf",
                                              mp.ModifyConfig(), prog))


def test_max_stack(tmp):
    # 静的推定が実測 (ftruncnt) 以上で、かつ過大でないこと
    src = tmp / "ms-in.ttf"
    shutil.copy(DEJAVU, src)
    prog = gen.Program(glyphs=[gen.GlyphProgram(
        0x48, ops=BASE_OPS,
        stab={'interval': 10, 'select': 'All', 'stepping': 'Discrete',
              'default': 32, 'exceptions': [], 'inject': False})])
    out = tmp / "ms-out.ttf"
    g = gen.modify_generated(src, out, mp.ModifyConfig(stab_host_time="relocate"), prog)
    check("max_stack 静的推定が上限内", 0 < g.static_stack_peak <= 64,
          f"(peak={g.static_stack_peak})")
    font = mp.open_input(out)
    check("max_stack maxp反映",
          font["maxp"].maxStackElements >= g.static_stack_peak,
          f"(maxp={font['maxp'].maxStackElements})")


def main():
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        for fn in (test_cast, test_when_edge, test_mixed, test_source,
                   test_stab, test_max_stack):
            try:
                fn(tmp)
            except Exception as e:  # noqa: BLE001
                check(fn.__name__, False, f"(例外 {type(e).__name__}: {e})")
    passed = sum(1 for _n, ok in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
