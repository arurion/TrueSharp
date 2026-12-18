#!/usr/bin/env python3
"""K06 Modify テスト: stab RandomSinglePoint 例外/Continuous、
stackpeak DELTAP 件数オペランド、直接 Program API の when/stab 検証。

実機照合は FreeType (ftrun / ftrun2121) で行い、ホスト時間 t!=0 は
生成フォントの prep 末尾へ stab ホストスロットへの WS[] を足して
再現する (ホストが描画前に時間を書く状況の模擬)。変位の期待値は
仕様5.6.2 のモデルをテスト側で独立に計算する。
失敗は FAIL 明示・非0終了。
"""
from __future__ import annotations

import shutil
import struct
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import generate as gen
import modify_proto as mp
import stackpeak as sp
import vtlib
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import ttProgram

RESULTS = []
DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BASE_OPS = [("align", ("stem", "Leftmost")), ("align", ("edge", "Baseline"))]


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


def P(v):
    if 0 <= v <= 255:
        return bytes([0xB0, v])
    return bytes([0xB8]) + struct.pack(">h", v)


# --- stackpeak: DELTAP/DELTAC 件数オペランド --------------------------------

def test_stackpeak_delta():
    # (arg,pt) 2組 + 件数2 -> DELTAP1 は 2*2+1=5 個 pop
    code = P(1) + P(2) + P(3) + P(4) + P(2) + bytes([0x5D])
    r = sp.analyze_stack_peak(code)
    check("DELTAP 件数2で5 pop",
          r.peak == 5 and r.regions[0].exit_depth == (0, 0)
          and not r.warnings,
          f"({r.peak} {r.regions[0].exit_depth} {r.warnings})")
    code = P(1) + P(2) + P(1) + bytes([0x73])       # DELTAC1 件数1
    r = sp.analyze_stack_peak(code)
    check("DELTAC 件数1で3 pop",
          r.peak == 3 and r.regions[0].exit_depth == (0, 0),
          f"({r.peak} {r.regions[0].exit_depth})")
    code = P(0) + bytes([0x71])                     # 件数0
    r = sp.analyze_stack_peak(code)
    check("DELTAP 件数0で1 pop",
          r.peak == 1 and r.regions[0].exit_depth == (0, 0),
          f"({r.peak} {r.regions[0].exit_depth})")
    # 件数が分岐で {1,2} に割れる: pop は [3,5]、出口深度 [0,2]
    code = (P(1) + P(2) + P(3) + P(4)
            + P(0) + bytes([0x43, 0x58]) + P(1)
            + bytes([0x1B]) + P(2) + bytes([0x59, 0x72]))
    r = sp.analyze_stack_peak(code)
    check("DELTAP 件数候補集合",
          r.peak == 5 and r.regions[0].exit_depth == (0, 2),
          f"({r.peak} {r.regions[0].exit_depth} {r.warnings})")
    # 件数不明: pop 下限1で深度上限は保守的、下限は -inf
    code = P(9) + P(0) + bytes([0x43, 0x5D]) + P(7)
    r = sp.analyze_stack_peak(code)
    check("DELTAP 件数不明は保守的区間",
          r.peak == 2 and r.regions[0].exit_depth == (None, 2),
          f"({r.peak} {r.regions[0].exit_depth})")
    # DELTAP は loop 変数を消費・リセットしない:
    # SLOOP=3 の後 DELTAP を挟んでも SHP は3個 pop する
    code = (P(3) + bytes([0x17]) + P(1) + P(2) + P(1) + bytes([0x5D])
            + P(4) + P(5) + P(6) + bytes([0x33]))
    r = sp.analyze_stack_peak(code)
    check("DELTAP は loop を保持",
          r.peak == 3 and r.regions[0].exit_depth == (0, 0)
          and not r.warnings,
          f"({r.peak} {r.regions[0].exit_depth} {r.warnings})")
    r = sp.analyze_stack_peak(P(-1) + bytes([0x5D]))
    check("DELTAP 負件数は警告",
          any(w.startswith("negative_delta_count") for w in r.warnings),
          f"({r.warnings})")
    # 広帯域 when (9..56) x3: 件数オペランドを消費すれば残余は溜まらない
    code = b"".join(gen.when_code(0, 0, 9, 56, 32)[0] for _ in range(3))
    r = sp.analyze_stack_peak(code)
    check("広帯域when x3 スタック残余なし",
          r.peak == 3 and r.regions[0].exit_depth == (0, 0)
          and not r.warnings,
          f"({r.peak} {r.regions[0].exit_depth} {r.warnings})")


def test_wide_when_generate(tmp):
    src = tmp / "wide-in.ttf"
    shutil.copy(DEJAVU, src)
    prog = gen.Program(glyphs=[gen.GlyphProgram(
        0x48, ops=BASE_OPS + [("when_edge", "Baseline", [(9, 56)], 32)] * 3)])
    g = gen.modify_generated(src, tmp / "wide-out.ttf",
                             mp.ModifyConfig(), prog)
    # 正規形 DELTAP 127ペアバッチ (K06 Modify): Baseline 4頂点 x
    # 帯域16ppem = 64ペアでピーク 2*64+1=129。警告は操作ごと。
    check("広帯域when_edge x3 生成 (誤拒否なし)",
          g.static_stack_peak == 129
          and g.warnings == ["TH203", "TH203"],
          f"(peak={g.static_stack_peak} warn={g.warnings})")


# --- 実機照合ヘルパ -----------------------------------------------------------

def run_gid(path, gid, ppem=32, binary="ftrun"):
    vtlib.FTRUN = str(Path(__file__).parent.parent / "kit" / "patched" / binary)
    r, _ = vtlib.run(str(path), ppem=ppem, interp=35,
                     flags=vtlib.NOAUTO | 0x80, gids=(gid,))
    return r[0]


def diff_pts(base_path, path, gid, npts, ppem=32, binary="ftrun"):
    d0 = run_gid(base_path, gid, ppem=ppem, binary=binary)
    d1 = run_gid(path, gid, ppem=ppem, binary=binary)
    got = [(d1["pts"][i][0] - d0["pts"][i][0],
            d1["pts"][i][1] - d0["pts"][i][1]) for i in range(npts)]
    return d1["err"], got


def with_host_time(src_path, dst_path, slot, t):
    """prep 末尾で stab ホストスロットへ t を書くフォントを作る。"""
    font = TTFont(str(src_path))
    prep = font["prep"].program.getBytecode() if "prep" in font else b""
    prep += vtlib.PC32(slot) + vtlib.PC32(t) + bytes([0x42])   # WS[]
    if "prep" not in font:
        from fontTools.ttLib import newTable
        font["prep"] = newTable("prep")
        font["prep"].program = ttProgram.Program()
    font["prep"].program.fromBytecode(prep)
    font.save(str(dst_path))


# --- 仕様5.6.2 モデル (テスト側独立計算) --------------------------------------

def _advance(x):
    x = 16807 * (x % 127773) - 2836 * (x // 127773)
    return x + 2147483647 if x < 0 else x


def _seed(gid, n):
    return ((n ^ (gid * 32749)) & 0x7FFFFFFF) % 2147483646 + 1


def _disp(d, u):
    if d == 0:
        return 0
    mag = (u - 1) % (abs(d) + 1) if abs(d) < 2147483647 else u - 1
    sign = 1 if u % 2 == 0 else -1
    return sign * (1 if d > 0 else -1) * mag


def _amps(npts, default, exceptions):
    amps = [(default, None)] * npts
    seen = set()
    for pts, disp, mask in exceptions:
        for pt in pts:
            if pt not in seen:
                seen.add(pt)
                amps[pt] = (disp, mask)
    return amps


def field_rsp(gid, npts, s, default, exceptions):
    """(選択点, dx, dy)。例外の振幅・軸マスクを適用する。"""
    amps = _amps(npts, default, exceptions)
    x = _advance(_seed(gid, s))                     # X1
    pt = x % npts
    d, mask = amps[pt]
    out = []
    for axis in (0, 1):
        x = _advance(x)
        out.append(_disp(d, x) if mask in (None, axis) else 0)
    return pt, out[0], out[1]


def field_all(gid, npts, s, default, exceptions):
    amps = _amps(npts, default, exceptions)
    x = _advance(_seed(gid, s))
    out = []
    for pt in range(npts):
        d, mask = amps[pt]
        ds = []
        for axis in (0, 1):
            x = _advance(x)
            ds.append(_disp(d, x) if mask in (None, axis) else 0)
        out.append(tuple(ds))
    return out


def _lerp(d0, d1, r, k):
    a = Fraction((k - r) * d0 + r * d1, k)
    # 対称四捨五入 (0.5 はゼロから遠い側)
    q = (abs(a) + Fraction(1, 2)).numerator // (abs(a) + Fraction(1, 2)).denominator
    return q if a >= 0 else -q


def expected_rsp(gid, npts, t, k, stepping, default, exceptions):
    s, r = divmod(t, k)          # Python の divmod はユークリッド剰余
    want = [(0, 0)] * npts
    if stepping == "Discrete" or k == 1:
        pt, dx, dy = field_rsp(gid, npts, s, default, exceptions)
        want[pt] = (dx, dy)
        return want
    pt0, dx0, dy0 = field_rsp(gid, npts, s, default, exceptions)
    pt1, dx1, dy1 = field_rsp(gid, npts, s + 1, default, exceptions)
    if pt0 == pt1:
        want[pt0] = (_lerp(dx0, dx1, r, k), _lerp(dy0, dy1, r, k))
    else:
        want[pt0] = (_lerp(dx0, 0, r, k), _lerp(dy0, 0, r, k))
        want[pt1] = (_lerp(0, dx1, r, k), _lerp(0, dy1, r, k))
    return want


def glyph_info():
    font = mp.open_input(DEJAVU)
    gid = mp.resolve_glyph(font, unicode_cp=0x48)
    contours, _f = gen.extract_outline(font, gid)
    return gid, sum(len(c) for c in contours)


def make_stab(tmp, name, stab):
    src = tmp / f"{name}-in.ttf"
    if not src.exists():
        shutil.copy(DEJAVU, src)
    prog = gen.Program(glyphs=[gen.GlyphProgram(
        0x48, ops=BASE_OPS, stab=stab)])
    out = tmp / f"{name}.ttf"
    g = gen.modify_generated(src, out,
                             mp.ModifyConfig(stab_host_time="relocate"), prog)
    return out, g


def check_stab_case(tmp, base_out, name, stab, t, binaries=("ftrun",)):
    gid, npts = glyph_info()
    out, g = make_stab(tmp, name, stab)
    timed = tmp / f"{name}-t.ttf"
    with_host_time(out, timed, g.plan.stab_slot, t)
    want = expected_rsp(gid, npts, t, stab["interval"], stab["stepping"],
                        stab.get("default", 0), stab.get("exceptions", [])) \
        if stab["select"] == "RandomSinglePoint" else None
    if want is None:
        k = stab["interval"]
        s, r = divmod(t, k)
        if stab["stepping"] == "Discrete" or k == 1:
            want = field_all(gid, npts, s, stab.get("default", 0),
                             stab.get("exceptions", []))
        else:
            f0 = field_all(gid, npts, s, stab.get("default", 0),
                           stab.get("exceptions", []))
            f1 = field_all(gid, npts, s + 1, stab.get("default", 0),
                           stab.get("exceptions", []))
            want = [(_lerp(a[0], b[0], r, k), _lerp(a[1], b[1], r, k))
                    for a, b in zip(f0, f1)]
    for binary in binaries:
        err, got = diff_pts(base_out, timed, gid, npts, binary=binary)
        check(f"{name} {binary} t={t} 変位場",
              err == 0 and got == want,
              f"(err={err} got={[x for x in got if x != (0, 0)]} "
              f"want={[x for x in want if x != (0, 0)]})")
    return g


def test_stab_rsp(tmp, base_out):
    gid, npts = glyph_info()
    # (a) Discrete: 選択点が例外 (振幅64・Y軸マスク) に合致する t!=0。
    #     default=16 のままでは dx!=0 / dy の振幅が違うはず。
    case = None
    for s in range(1, 200):
        pt, _dx, _dy = field_rsp(gid, npts, s, 16, [])
        exc = [([pt], 64, 1)]
        pt2, dx, dy = field_rsp(gid, npts, s, 16, exc)
        if pt2 == pt and dy != 0:
            case = (s * 10, exc)
            break
    check("RSP Discrete 例外ケース探索", case is not None, f"({case})")
    t, exc = case
    check_stab_case(tmp, base_out, "rsp-disc-exc",
                    {"interval": 10, "select": "RandomSinglePoint",
                     "stepping": "Discrete", "default": 16,
                     "exceptions": exc, "inject": False},
                    t, binaries=("ftrun", "ftrun2121"))
    # (b) Discrete: 選択点が例外に合致せず default が効く t!=0
    pt, _dx, _dy = field_rsp(gid, npts, 3, 32, [])
    other = (pt + 1) % npts
    check_stab_case(tmp, base_out, "rsp-disc-default",
                    {"interval": 10, "select": "RandomSinglePoint",
                     "stepping": "Discrete", "default": 32,
                     "exceptions": [([other], 64, 0)], "inject": False},
                    35)
    # (c) Continuous: 選択点が移動し、両点が補間される (r=5, k=10)。
    #     旧点は X マスク例外、新点は Y マスク例外。
    case = None
    for s in range(0, 500):
        pt0, _a, _b = field_rsp(gid, npts, s, 16, [])
        pt1, _c, _d = field_rsp(gid, npts, s + 1, 16, [])
        if pt0 == pt1:
            continue
        exc = [([pt0], 64, 0), ([pt1], 48, 1)]
        _p, dx0, dy0 = field_rsp(gid, npts, s, 16, exc)
        _p, dx1, dy1 = field_rsp(gid, npts, s + 1, 16, exc)
        if abs(_lerp(dx0, 0, 5, 10)) >= 8 and abs(_lerp(0, dy1, 5, 10)) >= 8:
            case = (s * 10 + 5, exc)
            break
    check("RSP Continuous 移動ケース探索", case is not None, f"({case})")
    t, exc = case
    g = check_stab_case(tmp, base_out, "rsp-cont-move",
                        {"interval": 10, "select": "RandomSinglePoint",
                         "stepping": "Continuous", "default": 16,
                         "exceptions": exc, "inject": False},
                        t, binaries=("ftrun", "ftrun2121"))
    # 期待値変更 (K06 round2 統合): 確保量は一律20 (旧
    # max(20,16+4P) はフィールドテープ前提、並行RNG化で廃止)。
    check("RSP Continuous 確保量は正規会計",
          g.storage_plan.stab_allocs[0] == 20,
          f"({g.storage_plan.stab_allocs})")
    # (d) Continuous: 選択点が同じで、その点だけ補間される
    case = None
    for s in range(0, 5000):
        # 選択点は通常ステップごとに大きく移るため同一点は稀
        if _advance(_seed(gid, s)) % npts != _advance(_seed(gid, s + 1)) % npts:
            continue
        pt0, dx0, dy0 = field_rsp(gid, npts, s, 32, [])
        pt1, dx1, dy1 = field_rsp(gid, npts, s + 1, 32, [])
        if pt0 == pt1 and (_lerp(dx0, dx1, 5, 10), _lerp(dy0, dy1, 5, 10)) != (0, 0):
            case = s * 10 + 5
            break
    check("RSP Continuous 同一点ケース探索", case is not None, f"({case})")
    check_stab_case(tmp, base_out, "rsp-cont-same",
                    {"interval": 10, "select": "RandomSinglePoint",
                     "stepping": "Continuous", "default": 32,
                     "exceptions": [], "inject": False},
                    case)
    # (e) Continuous k=1, t=2^31-1: 次ステップを作らず D_s のまま
    pt, _dx, _dy = field_rsp(gid, npts, 2147483647, 16, [])
    check_stab_case(tmp, base_out, "rsp-cont-k1-tmax",
                    {"interval": 1, "select": "RandomSinglePoint",
                     "stepping": "Continuous", "default": 16,
                     "exceptions": [([pt], 64, 0)], "inject": False},
                    2147483647, binaries=("ftrun", "ftrun2121"))
    # (f) Continuous All, 負時刻 t=-3 (s=-1, r=7) + 例外マスク
    check_stab_case(tmp, base_out, "all-cont-neg",
                    {"interval": 10, "select": "All",
                     "stepping": "Continuous", "default": 32,
                     "exceptions": [([0], 64, 0)], "inject": False},
                    -3, binaries=("ftrun", "ftrun2121"))
    # (g) Continuous All k=1, t=2^31-1
    check_stab_case(tmp, base_out, "all-cont-k1-tmax",
                    {"interval": 1, "select": "All",
                     "stepping": "Continuous", "default": 32,
                     "exceptions": [], "inject": False},
                    2147483647)


# --- when 直接 API --------------------------------------------------------------

def test_when_api(tmp, base_out):
    gid, npts = glyph_info()
    src = tmp / "when-in.ttf"
    shutil.copy(DEJAVU, src)
    # 同一操作内の重複区間は合併され二重変位にならない (TH203)
    prog = gen.Program(glyphs=[gen.GlyphProgram(
        0x48, ops=BASE_OPS + [("when", 0, 0, [(9, 20), (15, 25)], 64)])])
    out = tmp / "when-dup.ttf"
    g = gen.modify_generated(src, out, mp.ModifyConfig(), prog)
    err, got = diff_pts(base_out, out, gid, npts, ppem=16)
    check("when 重複区間は単一変位+TH203",
          err == 0 and abs(got[0][0] - 64) <= 8 and "TH203" in g.warnings,
          f"(dx={got[0][0]} warn={g.warnings})")
    # 別操作の重複は仕様どおり加算 + TH203
    prog = gen.Program(glyphs=[gen.GlyphProgram(
        0x48, ops=BASE_OPS + [("when", 0, 0, [(9, 20)], 32),
                              ("when", 0, 0, [(15, 25)], 32)])])
    out = tmp / "when-two.ttf"
    g = gen.modify_generated(src, out, mp.ModifyConfig(), prog)
    err, got = diff_pts(base_out, out, gid, npts, ppem=16)
    check("when 別操作重複は加算+TH203",
          err == 0 and abs(got[0][0] - 64) <= 8 and "TH203" in g.warnings,
          f"(dx={got[0][0]} warn={g.warnings})")
    # 空区間は TH235 で、DoF に算入されない (X軸未拘束 -> TH002)
    prog = gen.Program(glyphs=[gen.GlyphProgram(
        0x48, ops=[("align", ("edge", "Baseline")),
                   ("when", 0, 0, [(20, 10)], 32)])])
    expect_error("when 空区間はDoF非算入でTH002", "TH002",
                 lambda: gen.modify_generated(
                     src, tmp / "when-empty.ttf", mp.ModifyConfig(), prog))
    prog = gen.Program(glyphs=[gen.GlyphProgram(
        0x48, ops=BASE_OPS + [("when", 0, 0, [], 32),
                              ("when", 1, 1, [(0, 0)], 32)])])
    g = gen.modify_generated(src, tmp / "when-empty2.ttf",
                             mp.ModifyConfig(), prog)
    check("when 空区間はTH235", "TH235" in g.warnings,
          f"(warn={g.warnings})")
    # 軸不正は KeyError でなく TH073
    for label, ops in (
            ("when axis=2", BASE_OPS + [("when", 0, 2, 9, 20, 32)]),
            ("when axis='x'", BASE_OPS + [("when", 0, "x", 9, 20, 32)]),
            ("when axis=True", BASE_OPS + [("when", 0, True, 9, 20, 32)]),
            ("shift_pts axis=2", BASE_OPS + [("shift_pts", [0], 2, 32)]),
            ("align_pts axis=2", BASE_OPS + [("align_pts", [0], 2)]),
            ("when 区間非int", BASE_OPS + [("when", 0, 0, [("9", 20)], 32)]),
            ("when 変位非int", BASE_OPS + [("when", 0, 0, 9, 20, 32.5)]),
    ):
        prog = gen.Program(glyphs=[gen.GlyphProgram(0x48, ops=ops)])
        expect_error(f"{label} はTH073", "TH073",
                     lambda prog=prog: gen.modify_generated(
                         src, tmp / "when-bad.ttf", mp.ModifyConfig(), prog))
    expect_error("when_code axis=2 はTH073", "TH073",
                 lambda: gen.when_code(0, 2, 9, 20, 32))


# --- stab / config 直接 API 検証 --------------------------------------------------

def test_stab_validation(tmp):
    src = tmp / "val-in.ttf"
    shutil.copy(DEJAVU, src)
    font = mp.open_input(src)
    relocate = mp.ModifyConfig(stab_host_time="relocate")

    def prog_with(stab, **kw):
        return gen.Program(
            glyphs=[gen.GlyphProgram(0x48, ops=BASE_OPS, stab=stab)], **kw)

    cases = [
        ("stab={} はTH053", "TH053", prog_with({}), relocate),
        ("stab interval欠落はTH053", "TH053",
         prog_with({"select": "All"}), relocate),
        ("stab interval文字列はTH073", "TH073",
         prog_with({"interval": "10"}), relocate),
        ("stab interval floatはTH073", "TH073",
         prog_with({"interval": 10.5}), relocate),
        ("stab interval boolはTH073", "TH073",
         prog_with({"interval": True}), relocate),
        ("stab interval=0はTH052", "TH052",
         prog_with({"interval": 0}), relocate),
        ("stab interval負はTH052", "TH052",
         prog_with({"interval": -3}), relocate),
        ("stab mask=2はTH073", "TH073",
         prog_with({"interval": 10, "exceptions": [([0], 32, 2)]}), relocate),
        ("stab mask文字列はTH073", "TH073",
         prog_with({"interval": 10, "exceptions": [([0], 32, "x")]}), relocate),
        ("stab mask boolはTH073", "TH073",
         prog_with({"interval": 10, "exceptions": [([0], 32, True)]}), relocate),
        ("stab default非intはTH073", "TH073",
         prog_with({"interval": 10, "default": "x"}), relocate),
        ("stab 例外形式不正はTH073", "TH073",
         prog_with({"interval": 10, "exceptions": [([0], 32)]}), relocate),
        ("stab select不正はTH073", "TH073",
         prog_with({"interval": 10, "select": "One"}), relocate),
        ("stab stepping不正はTH073", "TH073",
         prog_with({"interval": 10, "stepping": "Smooth"}), relocate),
        ("stab 未知キーはTH073", "TH073",
         prog_with({"interval": 10, "selct": "All"}), relocate),
        ("stab inject非boolはTH073", "TH073",
         prog_with({"interval": 10, "inject": 1}), relocate),
        ("stab 非dictはTH073", "TH073", prog_with("x"), relocate),
        ("stab_shift axis=2はTH073", "TH073",
         prog_with(None, stab_shift=(0, 2, 32)), relocate),
        ("stab_host_time不正はTH073", "TH073",
         prog_with({"interval": 10}),
         mp.ModifyConfig(stab_host_time="relocete")),
        ("stab_host_time不正(stabなし)もTH073", "TH073",
         prog_with(None), mp.ModifyConfig(stab_host_time="")),
    ]
    for label, code, prog, cfg in cases:
        expect_error(label, code,
                     lambda prog=prog, cfg=cfg:
                     gen.generate_payload(font, cfg, prog))


def main():
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        src = tmp / "base-in.ttf"
        shutil.copy(DEJAVU, src)
        base_out = tmp / "base.ttf"
        gen.modify_generated(
            src, base_out, mp.ModifyConfig(),
            gen.Program(glyphs=[gen.GlyphProgram(0x48, ops=BASE_OPS)]))
        for name, fn in (("test_stackpeak_delta", test_stackpeak_delta),
                         ("test_wide_when_generate",
                          lambda: test_wide_when_generate(tmp)),
                         ("test_stab_rsp",
                          lambda: test_stab_rsp(tmp, base_out)),
                         ("test_when_api",
                          lambda: test_when_api(tmp, base_out)),
                         ("test_stab_validation",
                          lambda: test_stab_validation(tmp))):
            try:
                fn()
            except Exception as e:  # noqa: BLE001
                check(name, False, f"(例外 {type(e).__name__}: {e})")
    passed = sum(1 for _n, ok in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
