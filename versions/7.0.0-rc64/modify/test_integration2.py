#!/usr/bin/env python3
"""Modify 連携 第2段テスト: 曲線輪郭、geo shift、共有ヘルパ FID 再配置、
when/stab、Replace 生成、max_stack 照合、MIRP cut-in。

実フォント (DejaVuSans / NotoSans-Regular) と合成フォント (Replace 用)。
失敗は FAIL 明示・非0終了。acceptance 見出しへは算入しない。
"""
from __future__ import annotations

import hashlib
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import generate as gen
import modify_proto as mp
import vtlib

RESULTS: list[tuple[str, bool, str]] = []
DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
NOTO = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def expect_error(name, code, fn):
    try:
        fn()
    except mp.ModifyError as e:
        check(name, e.code == code, f"({e.code}: {e.message})")
    except Exception as e:  # noqa: BLE001
        check(name, False, f"(想定外例外 {type(e).__name__}: {e})")
    else:
        check(name, False, "(エラーにならなかった)")


def run_gid(path, gid, ppem=32, binary="ftrun"):
    vtlib.FTRUN = str(Path(__file__).parent.parent / "kit" / "patched" / binary)
    r, _ = vtlib.run(str(path), ppem=ppem, interp=35,
                     flags=vtlib.NOAUTO | 0x80, gids=(gid,))
    return r[0]


def checksum_ok(path: Path) -> bool:
    data = path.read_bytes()
    padded = data + b"\0" * ((4 - len(data) % 4) % 4)
    total = 0
    for i in range(0, len(padded), 4):
        total = (total + struct.unpack(">I", padded[i:i + 4])[0]) & 0xFFFFFFFF
    return total == 0xB1B0AFBA


def curve_ops():
    ops = []
    for ci in (0, 1):
        for which in ("Top", "Bottom", "Left", "Right"):
            ops.append(("curve_align", ci, which))
    return ops


def test_curve(tmp):
    src = tmp / "curve-in.ttf"
    out = tmp / "curve-out.ttf"
    shutil.copy(DEJAVU, src)
    prog = gen.Program(glyphs=[gen.GlyphProgram(unicode_cp=0x6F, ops=curve_ops())])
    generated = gen.modify_generated(
        src, out, mp.ModifyConfig(mode="keep-append"), prog)
    gid = generated.glyph_gids[0x6F]
    check("曲線'o'生成連携", out.exists() and checksum_ok(out))
    # 判別: 生成列が実行されれば外輪郭上端代表点 y がグリッドに乗る。
    # 代表点 = Top 構成頂点の最小番号を生成側と同じ規則で求める。
    font = mp.open_input(src)
    contours, flags = gen.extract_outline(font, gid)
    starts = [0, len(contours[0])]
    constituents, val = gen.curve_extreme(contours, flags, starts, 0, "Top")
    rep = min(constituents)
    for binary in ("ftrun", "ftrun2121"):
        d = run_gid(out, gid, ppem=13, binary=binary)
        y = d["pts"][rep][1]
        check(f"曲線極値 {binary} 代表点スナップ",
              d["err"] == 0 and y % 64 == 0,
              f"(rep={rep} constituents={constituents} extremum={val} y={y})")
    # 曖昧タイは TH067 (合成輪郭で直接判定)
    contours2 = [[(0, 0), (250, 1000), (500, 0), (750, 0), (1000, 0), (1250, 1000), (1500, 0)]]
    flags2 = [[1, 0, 1, 1, 1, 0, 1]]
    expect_error("曲線極値タイはTH067", "TH067",
                 lambda: gen.curve_extreme(contours2, flags2, [0], 0, "Top"))


def test_shift(tmp):
    src = tmp / "shift-in.ttf"
    out = tmp / "shift-out.ttf"
    shutil.copy(DEJAVU, src)
    # H: 左ステム拘束 + Baseline を +0.5px (32) shift。shift スロットは
    # BaseStorage 以降へ再配置されるはず (既存スロット5を踏まない)。
    prog = gen.Program(
        glyphs=[gen.GlyphProgram(unicode_cp=0x48, ops=[
            ("align", ("stem", "Leftmost")),
            ("align", ("stem", "Rightmost")),
            ("shift", ("edge", "Baseline"), 1, 32),
        ])])
    generated = gen.modify_generated(
        src, out, mp.ModifyConfig(mode="keep-append"), prog)
    gid = generated.glyph_gids[0x48]
    check("shift生成連携", out.exists() and checksum_ok(out),
          f"(new_storage={generated.payload.new_storage})")
    check("shiftスロット確保", generated.payload.new_storage >= 1)
    for binary in ("ftrun", "ftrun2121"):
        din = run_gid(src, gid, ppem=32, binary=binary)
        dout = run_gid(out, gid, ppem=32, binary=binary)
        yin = min(y for _x, y in din["pts"])
        yout = min(y for _x, y in dout["pts"])
        check(f"shift {binary} Baseline変位",
              din["err"] == 0 and dout["err"] == 0 and yout >= yin + 16,
              f"(ymin in={yin} out={yout} [26.6])")


def helper_program():
    """除算・剰余・ビット演算・シフトを含む関数。prep で CVT へ書く。
    f(300) = (300/7)*7 + 300%7 + (5&3) + (1<<4) - (256>>4)
           = 294 + 6 + 1 + 16 - 16 = 301"""
    fn = {"params": ["x"], "body": [
        ("return", ("bin", "-",
                    ("bin", "+",
                     ("bin", "+",
                      ("bin", "+", ("bin", "*", ("bin", "/", ("var", "x"), ("lit", 7)),
                                    ("lit", 7)),
                       ("bin", "%", ("var", "x"), ("lit", 7))),
                      ("bin", "&", ("lit", 5), ("lit", 3))),
                     ("bin", "<<", ("lit", 1), ("lit", 4))),
                    ("bin", ">>", ("lit", 256), ("lit", 4)))),
    ]}
    return gen.Program(
        glyphs=[gen.GlyphProgram(unicode_cp=0x48, ops=[
            ("constrain", "Leftmost", "Width", 0),
            ("align", ("stem", "Rightmost")),
            ("align", ("edge", "Baseline")),
        ])],
        cvt=[202],
        functions={"calc": fn},
        prep_call=("calc", [300], 0),
    )


def test_helpers(tmp):
    for label, path in (("DejaVu", DEJAVU), ("Noto1000", NOTO)):
        if not Path(path).exists():
            check(f"{label} ヘルパ再配置", False, "(フォントなし)")
            continue
        src = tmp / f"helper-{label}-in.ttf"
        out = tmp / f"helper-{label}-out.ttf"
        shutil.copy(path, src)
        generated = gen.modify_generated(
            src, out, mp.ModifyConfig(mode="keep-append"), helper_program())
        plan = generated.plan
        check(f"{label} ヘルパ生成連携", out.exists() and checksum_ok(out),
              f"(helpers={generated.helpers} BaseFDEF={plan.base_fdef})")
        check(f"{label} ヘルパ依存閉包",
              set(generated.helpers) == {"tdiv_pos", "signed_tdiv",
                                         "signed_mod", "bitop",
                                         "shl5", "ashr_spec"},
              f"({generated.helpers})")
        # 判別: prep がヘルパ経由で CVT[BaseCVT]=301 を書き、MIRP が使う。
        # 左ステム幅は 1001 funits 相当へ広がるはず。FID 再配置が壊れれば
        # 既存関数を呼んで幅が変わらないか VM エラーになる。
        gid = generated.glyph_gids[0x48]
        for binary in ("ftrun", "ftrun2121"):
            din = run_gid(src, gid, ppem=32, binary=binary)
            dout = run_gid(out, gid, ppem=32, binary=binary)
            def left_w(d):
                # 行ごとに左ステム幅 (最小xと2番目のxの差) を取り最大値。
                # SHP 追従が部分的でも生成拘束の効果を拾う。
                rows = {}
                for x, y in d["pts"]:
                    rows.setdefault(y, set()).add(x)
                ys = sorted(rows)
                return max(sorted(rows[y])[1] - sorted(rows[y])[0]
                           for y in (ys[0], ys[-1]) if len(rows[y]) >= 2)
            check(f"{label} {binary} ヘルパ計算がCVT経由で反映",
                  din["err"] == 0 and dout["err"] == 0
                  and left_w(dout) >= left_w(din) + 64,
                  f"(左ステム幅 in={left_w(din)} out={left_w(dout)} [26.6])")
    # cast ヘルパは非2048でも一般化生成できる (第3段)
    if Path(NOTO).exists():
        font = mp.open_input(NOTO)
        prog = gen.Program(functions={"f": {"params": ["x"], "body": [
            ("return", ("cast", "cpx", ("var", "x")))]}})
        try:
            g = gen.generate_payload(font, mp.ModifyConfig(mode="keep-append"), prog)
            check("cast非2048一般化生成", "cast_px" in g.helpers,
                  f"(helpers={g.helpers})")
        except Exception as e:  # noqa: BLE001
            check("cast非2048一般化生成", False, f"({e})")


def test_when_stab(tmp):
    src = tmp / "when-in.ttf"
    out = tmp / "when-out.ttf"
    shutil.copy(DEJAVU, src)
    # H 点0 (左下) を ppem 8..60 で +0.5px。帯域外昇格で TH206。
    prog = gen.Program(glyphs=[gen.GlyphProgram(unicode_cp=0x48, ops=[
        ("align", ("stem", "Leftmost")),
        ("align", ("stem", "Rightmost")),
        ("align", ("edge", "Baseline")),
        ("when", 0, 0, 8, 60, 32),
    ])])
    generated = gen.modify_generated(
        src, out, mp.ModifyConfig(mode="keep-append"), prog)
    gid = generated.glyph_gids[0x48]
    check("when生成連携", out.exists() and checksum_ok(out))
    check("when警告TH206", generated.warnings == ["TH206"],
          f"({generated.warnings})")
    for ppem, expect in ((8, True), (32, True), (61, False)):
        din = run_gid(src, gid, ppem=ppem)
        dout = run_gid(out, gid, ppem=ppem)
        dx = dout["pts"][0][0] - din["pts"][0][0]
        check(f"when ppem{ppem} 変位{'あり' if expect else 'なし'}",
              din["err"] == 0 and dout["err"] == 0
              and (dx >= 16 if expect else abs(dx) < 16),
              f"(dx={dx} [26.6])")
    # 非1/8刻みは TH237 併発・コード順
    _code, warn = gen.when_code(0, 0, 8, 60, 36)
    check("when警告順序", warn == ["TH206", "TH237"], f"({warn})")

    # stab: forbid では TH073、relocate では生成できる
    stab_prog = gen.Program(
        glyphs=[gen.GlyphProgram(unicode_cp=0x48, ops=[
            ("align", ("stem", "Leftmost")),
            ("align", ("stem", "Rightmost")),
            ("align", ("edge", "Baseline")),
        ])],
        uses_stab=True, stab_shift=(0, 0, 32))
    font = mp.open_input(src)
    expect_error("stab forbidはTH073", mp.TH073,
                 lambda: gen.generate_payload(
                     font, mp.ModifyConfig(mode="keep-append"), stab_prog))
    out2 = tmp / "stab-out.ttf"
    generated2 = gen.modify_generated(
        src, out2,
        mp.ModifyConfig(mode="keep-append", stab_host_time="relocate"),
        stab_prog)
    check("stab relocate生成", out2.exists() and checksum_ok(out2),
          f"(stab_slot={generated2.plan.stab_slot} "
          f"BaseStorage={generated2.plan.base_storage})")
    check("stabスロット確保",
          generated2.plan.stab_slot == generated2.plan.base_storage
          and generated2.payload.new_storage >= 1)
    d = run_gid(out2, generated2.glyph_gids[0x48], ppem=32)
    check("stab出力FreeType受理", d["err"] == 0, f"(err={d['err']})")


def make_synthetic(path: Path):
    """既存命令なしの最小フォント (Replace 生成用)。"""
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    fb = FontBuilder(2048, isTTF=True)
    fb.setupGlyphOrder([".notdef", "H"])
    fb.setupCharacterMap({0x48: "H"})
    pen = TTGlyphPen(None)
    pen.moveTo((200, 0)); pen.lineTo((200, 1400)); pen.lineTo((400, 1400))
    pen.lineTo((400, 0)); pen.closePath()
    pen.moveTo((800, 0)); pen.lineTo((800, 1400)); pen.lineTo((1000, 1400))
    pen.lineTo((1000, 0)); pen.closePath()
    pen2 = TTGlyphPen(None)
    pen2.moveTo((0, 0)); pen2.lineTo((0, 700)); pen2.lineTo((500, 700))
    pen2.lineTo((500, 0)); pen2.closePath()
    fb.setupGlyf({".notdef": pen2.glyph(), "H": pen.glyph()})
    fb.setupHorizontalMetrics({".notdef": (500, 0), "H": (1200, 200)})
    fb.setupHorizontalHeader(ascent=1600, descent=-400)
    fb.setupNameTable({"familyName": "Synth", "styleName": "Regular"})
    fb.setupOS2()
    fb.setupPost()
    fb.save(str(path))


def test_replace(tmp):
    src = tmp / "synth-in.ttf"
    out = tmp / "synth-out.ttf"
    make_synthetic(src)
    before = hashlib.sha256(src.read_bytes()).hexdigest()
    prog = gen.Program(
        glyphs=[gen.GlyphProgram(unicode_cp=0x48, ops=[
            ("constrain", "Leftmost", "Width", 0),
            ("align", ("stem", "Rightmost")),
            ("align", ("edge", "Baseline")),
        ])],
        cvt=[240],  # cut-in 内 (原距離200との差40<68) で MIRP[0x1D] が効く
        functions={"dbl": {"params": ["x"], "body": [
            ("return", ("bin", "+", ("var", "x"), ("var", "x")))]}},
        prep_call=("dbl", [120], 0),
    )
    generated = gen.modify_generated(
        src, out, mp.ModifyConfig(mode="replace"), prog)
    plan = generated.plan
    check("Replace生成連携", out.exists() and checksum_ok(out),
          f"(BaseFDEF={plan.base_fdef} BaseCVT={plan.base_cvt} "
          f"BaseStorage={plan.base_storage})")
    check("Replaceベース0",
          (plan.base_fdef, plan.base_cvt, plan.base_storage) == (0, 0, 0))
    check("Replace入力不変",
          hashlib.sha256(src.read_bytes()).hexdigest() == before)
    gid = generated.glyph_gids[0x48]
    for binary in ("ftrun", "ftrun2121"):
        d = run_gid(out, gid, ppem=32, binary=binary)
        xs = sorted({x for x, _y in d["pts"]})
        # CVT 400 funits @ppem32/UPEM2048 = 400*32*64/2048 = 400 (26.6)
        width = xs[1] - xs[0]
        check(f"Replace {binary} 左ステム幅=CVT",
              d["err"] == 0 and abs(width - 240) <= 32,
              f"(width={width} err={d['err']} pts={d['pts']})")
    # コンポーネント混在 (第3段で対応): fpgm のみ keep-append
    font = mp.open_input(src)
    try:
        g = gen.generate_payload(
            font, mp.ModifyConfig(mode="replace",
                                  components={"fpgm": "keep-append"}), prog)
        check("混在モード生成", g.plan.modes["fpgm"] == "keep-append",
              f"(modes={g.plan.modes})")
    except Exception as e:  # noqa: BLE001
        check("混在モード生成", False, f"({e})")


def test_max_stack(tmp):
    # 静的推定: push 300 は 300、CALL はヘルパピーク加算
    from vtlib import P, op
    code = b''.join(P(1) for _ in range(300)) + op('CLEAR')
    check("静的ピークpush300", gen.static_stack_peak(code) == 300)
    code2 = P(1) + P(2) + P(7) + op('CALL') + op('POP')
    check("静的ピークCALL加算",
          gen.static_stack_peak(code2, {7: 10}) == 12,
          f"({gen.static_stack_peak(code2, {7: 10})})")
    # 実生成物の静的推定 <= 申告上限、かつ ftruncnt 実測 <= 静的推定
    src = tmp / "stack-in.ttf"
    out = tmp / "stack-out.ttf"
    shutil.copy(DEJAVU, src)
    generated = gen.modify_generated(
        src, out, mp.ModifyConfig(mode="keep-append"), helper_program())
    check("静的ピーク<=申告上限",
          0 < generated.static_stack_peak <= 256,
          f"(peak={generated.static_stack_peak})")
    check("payload.max_stack=静的推定",
          generated.payload.max_stack == generated.static_stack_peak)
    exe = Path(__file__).parent.parent / "kit" / "patched" / "ftruncnt"
    if not exe.exists():
        check("ftruncnt実測照合", False, "(ftruncnt なし: FAILとして明記)")
        return
    gid = generated.glyph_gids[0x48]
    o = subprocess.run([str(exe), str(out), "32", "35", "8088", str(gid)],
                       capture_output=True, text=True,
                       env=dict(os.environ, INSCNT="1"))
    peaks = {}
    for line in o.stderr.splitlines():
        m = re.match(r"INSCNT range=(\d) count=(\d+) maxtop=(\d+)", line)
        if m:
            peaks[int(m.group(1))] = int(m.group(3))
    measured = max(peaks.values()) if peaks else None
    # 実測は既存命令分を含むため、静的推定 (生成分のみ) との直接比較は
    # 生成分が支配的でない限り成立しない。ここでは maxp 申告が実測を
    # 下回らないことだけを確認する。
    font = mp.open_input(out)
    check("ftruncnt実測<=maxp.maxStackElements",
          measured is not None
          and measured <= font["maxp"].maxStackElements,
          f"(measured={measured} peaks={peaks} "
          f"maxStack={font['maxp'].maxStackElements} "
          f"static_generated={generated.static_stack_peak})")


def test_mirp_cutin(tmp):
    # Keep+Append 生成列に MIRP[0x00] (0xE0) が入り、MIRP[0x1D] (0xFD)
    # が入らないこと。Replace では逆。
    font = mp.open_input(DEJAVU)
    prog = gen.Program(
        glyphs=[gen.GlyphProgram(unicode_cp=0x48, ops=[
            ("constrain", "Leftmost", "Width", 0),
            ("align", ("stem", "Rightmost")),
            ("align", ("edge", "Baseline")),
        ])], cvt=[404])
    generated = gen.generate_payload(
        font, mp.ModifyConfig(mode="keep-append"), prog)
    code = generated.payload.glyph_instr[generated.glyph_gids[0x48]]
    check("Keep+Append MIRP[0x00]", b"\xe0" in code and b"\xfd" not in code,
          f"({len(code)}B)")


def main() -> int:
    tmp = Path(tempfile.mkdtemp(prefix="modify-integration2-"))
    test_curve(tmp)
    test_shift(tmp)
    test_helpers(tmp)
    test_when_stab(tmp)
    test_replace(tmp)
    test_max_stack(tmp)
    test_mirp_cutin(tmp)
    fails = [r for r in RESULTS if not r[1]]
    print(f"\n{len(RESULTS) - len(fails)}/{len(RESULTS)} PASS, {len(fails)} FAIL")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
