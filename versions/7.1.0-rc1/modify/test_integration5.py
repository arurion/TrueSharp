#!/usr/bin/env python3
"""Modify 別名セレクタ幾何操作の接続テスト。

val 別名・別名の別名・型注釈・アップキャスト・TokenRef 別名経由の
AlignToGrid/ConstrainTo/Shift/Touch/InterpolateBetween/when/stab 例外が
直接チェーンと同一のグリフ命令を生成し、FreeType 両ビルドで同一座標に
なることを判別する (受理だけでは合格にしない)。
失敗は FAIL 明示・非0終了。acceptance 見出し (24/7/0) は不変で、
本テストの件数は見出しへ加算しない。GA/凍結宣言ではない。
"""
from __future__ import annotations

import struct
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import modify_proto as mp
import source as srcmod
import vtlib
from fontTools.ttLib import TTFont

RESULTS = []
DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BASE = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
        'Baseline.AlignToGrid(); }')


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


def run_gid(path, gid=43, ppem=32, binary="ftrun"):
    vtlib.FTRUN = str(Path(__file__).parent.parent / "kit" / "patched"
                      / binary)
    r, _ = vtlib.run(str(path), ppem=ppem, interp=35,
                     flags=vtlib.NOAUTO | 0x80, gids=(gid,))
    return r[0]


def checksum_ok(path):
    data = Path(path).read_bytes()
    padded = data + b"\0" * ((4 - len(data) % 4) % 4)
    total = 0
    for i in range(0, len(padded), 4):
        total = (total + struct.unpack(">I", padded[i:i + 4])[0]) \
            & 0xFFFFFFFF
    return total == 0xB1B0AFBA


def glyph_instr(path, name="H"):
    font = TTFont(path)
    glyph = font["glyf"][name]
    prog = getattr(glyph, "program", None)
    return bytes(prog.getBytecode()) if prog is not None else b""


def same_as_direct(tmp, name, alias_src, direct_src, cfg=None,
                   ppems=(32,)):
    """別名形と直接形でグリフ命令バイト列と座標が一致するか。"""
    cfg = cfg or mp.ModifyConfig()
    a_out, d_out = tmp / f"{name}-alias.ttf", tmp / f"{name}-direct.ttf"
    srcmod.modify_source(DEJAVU, a_out, cfg, alias_src)
    srcmod.modify_source(DEJAVU, d_out, cfg, direct_src)
    ia, idr = glyph_instr(a_out), glyph_instr(d_out)
    check(f"{name} 命令一致", ia == idr and len(ia) > 0,
          f"(alias={len(ia)}B direct={len(idr)}B)")
    check(f"{name} チェックサム", checksum_ok(a_out))
    for ppem in ppems:
        for binary in ("ftrun", "ftrun2121"):
            da = run_gid(a_out, ppem=ppem, binary=binary)
            dd = run_gid(d_out, ppem=ppem, binary=binary)
            check(f"{name} {binary} ppem{ppem} 座標一致",
                  da["err"] == 0 and da["pts"] == dd["pts"],
                  f"(err={da['err']})")
    return a_out


def main():
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        base_out = tmp / "base.ttf"
        srcmod.modify_source(DEJAVU, base_out, mp.ModifyConfig(), BASE)

        # 別名の別名ペア Align + Baseline 別名 Align
        same_as_direct(
            tmp, "pair-alias",
            'glyph("H") { val p = VerticalPair.Leftmost; val q = p; '
            'q.AlignToGrid(); val b = Baseline; b.AlignToGrid(); }',
            BASE)

        # EdgeRef 別名 Align (直接形も従来 TH073 だった経路)
        same_as_direct(
            tmp, "edge-alias",
            'glyph("H") { val e = VerticalPair.Leftmost.Outer; '
            'e.AlignToGrid(); Baseline.AlignToGrid(); }',
            'glyph("H") { VerticalPair.Leftmost.Outer.AlignToGrid(); '
            'Baseline.AlignToGrid(); }', ppems=(13, 32))

        # アップキャスト StemPair 経由 Outer Align
        same_as_direct(
            tmp, "upcast-alias",
            'glyph("H") { val p: StemPair = VerticalPair.Leftmost; '
            'p.Outer.AlignToGrid(); Baseline.AlignToGrid(); }',
            'glyph("H") { VerticalPair.Leftmost.Outer.AlignToGrid(); '
            'Baseline.AlignToGrid(); }')

        # ペア別名 Width.ConstrainTo(TokenRef 別名の別名)
        same_as_direct(
            tmp, "constrain-alias",
            'tokens { val W = 120.funits; } glyph("H") { '
            'val p = VerticalPair.Leftmost; '
            'val t: TokenRef = Tokens.W; val u = t; '
            'p.Width.ConstrainTo(u); Baseline.AlignToGrid(); }',
            'tokens { val W = 120.funits; } glyph("H") { '
            'VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); '
            'Baseline.AlignToGrid(); }')

        # Outer Align + Width ConstrainTo 併合 (別名経由でも MDAP[1] 併合)
        same_as_direct(
            tmp, "outer-constrain-alias",
            'tokens { val W = 120.funits; } glyph("H") { '
            'val p = VerticalPair.Leftmost; p.Outer.AlignToGrid(); '
            'p.Width.ConstrainTo(Tokens.W); Baseline.AlignToGrid(); }',
            'tokens { val W = 120.funits; } glyph("H") { '
            'VerticalPair.Leftmost.Outer.AlignToGrid(); '
            'VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); '
            'Baseline.AlignToGrid(); }')

        # HorizontalBar 別名 Middle Align + Height ConstrainTo
        same_as_direct(
            tmp, "bar-alias",
            'tokens { val W = 200.funits; } glyph("H") { '
            'VerticalPair.Leftmost.AlignToGrid(); '
            'val m = HorizontalBar.Middle; '
            'm.Height.ConstrainTo(Tokens.W); }',
            'tokens { val W = 200.funits; } glyph("H") { '
            'VerticalPair.Leftmost.AlignToGrid(); '
            'HorizontalBar.Middle.Height.ConstrainTo(Tokens.W); }')

        # EdgeRef 別名 Shift (固有軸) : base との差分 +64 でも判別
        out = same_as_direct(
            tmp, "shift-alias",
            'glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
            'Baseline.AlignToGrid(); '
            'val e = VerticalPair.Rightmost.Outer; e.Shift(1.px); }',
            'glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
            'Baseline.AlignToGrid(); '
            'VerticalPair.Rightmost.Outer.Shift(1.px); }')
        for binary in ("ftrun", "ftrun2121"):
            d0 = run_gid(base_out, binary=binary)
            d1 = run_gid(out, binary=binary)
            # K04: Rightmost.Outer is the right edge (pts 5,6), not
            # the left edge of the right stem (old stage4 bug).
            dx = d1["pts"][5][0] - d0["pts"][5][0]
            check(f"shift-alias {binary} pt5 +64",
                  d1["err"] == 0 and dx == 64, f"(dx={dx})")

        # Baseline 別名 ShiftY
        same_as_direct(
            tmp, "baseline-shift-alias",
            'glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
            'val b = Baseline; b.ShiftY(1.px); }',
            'glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
            'Baseline.ShiftY(1.px); }')

        # PointRef 別名 Align + ShiftY
        same_as_direct(
            tmp, "point-alias",
            'glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
            'val p = Contour[0].Extremes.Top; p.AlignToGrid(); }',
            'glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
            'Contour[0].Extremes.Top.AlignToGrid(); }')

        # when 別名 ShiftX (区間内 ppem16 / 区間外 ppem32)
        out = same_as_direct(
            tmp, "when-alias",
            'glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
            'Baseline.AlignToGrid(); '
            'val e = VerticalPair.Rightmost.Outer; '
            'when (ppem) { in 8..16 => e.ShiftX(1.px); } }',
            'glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
            'Baseline.AlignToGrid(); '
            'when (ppem) { in 8..16 => '
            'VerticalPair.Rightmost.Outer.ShiftX(1.px); } }',
            ppems=(16, 32))
        d16 = run_gid(out, ppem=16)
        b16 = run_gid(base_out, ppem=16)
        check("when-alias ppem16 変位あり",
              d16["pts"][5][0] - b16["pts"][5][0] == 64,
              f"(dx={d16['pts'][5][0] - b16['pts'][5][0]})")

        # when Baseline 別名 Shift
        same_as_direct(
            tmp, "when-baseline-alias",
            'glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
            'Baseline.AlignToGrid(); val b = Baseline; '
            'when (ppem) { in 8..16 => b.Shift(1.px); } }',
            'glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
            'Baseline.AlignToGrid(); '
            'when (ppem) { in 8..16 => Baseline.Shift(1.px); } }',
            ppems=(16, 32))

        # Touch 別名 (glyph 命令置換モードで丸めなしを判別)
        cfg = mp.ModifyConfig(mode="keep-append",
                              components={"glyph_instr": "replace"})
        out = same_as_direct(
            tmp, "touch-alias",
            'glyph("H") { val e = VerticalPair.Leftmost.Outer; '
            'e.Touch(); VerticalPair.Rightmost.AlignToGrid(); '
            'Baseline.AlignToGrid(); }',
            'glyph("H") { VerticalPair.Leftmost.Outer.Touch(); '
            'VerticalPair.Rightmost.AlignToGrid(); '
            'Baseline.AlignToGrid(); }',
            cfg=cfg, ppems=(13,))
        d = run_gid(out, ppem=13)
        check("touch-alias 丸めなし pt0 x=82",
              d["err"] == 0 and d["pts"][0][0] == 82,
              f"(pt0={d['pts'][0]})")

        # InterpolateBetween 対象・参照とも別名
        same_as_direct(
            tmp, "interp-alias",
            'unsafe(RawPoints) glyph("H") { '
            'VerticalPair.Leftmost.AlignToGrid(); '
            'Baseline.AlignToGrid(); val p = raw_pt(3); '
            'val a = raw_pt(0); val b = raw_pt(1); '
            'p.InterpolateBetween(a, b); }',
            'unsafe(RawPoints) glyph("H") { '
            'VerticalPair.Leftmost.AlignToGrid(); '
            'Baseline.AlignToGrid(); '
            'raw_pt(3).InterpolateBetween(raw_pt(0), raw_pt(1)); }')

        # stab exceptions 左辺別名 (直接形と同一命令)
        stab_cfg = mp.ModifyConfig(stab_host_time="relocate")
        same_as_direct(
            tmp, "stab-exc-alias",
            'unsafe(AllowCorruptor) glyph("H") { '
            'val e = VerticalPair.Leftmost.Outer; '
            'VerticalPair.Leftmost.AlignToGrid(); '
            'Baseline.AlignToGrid(); '
            'stab { interval = 10.frames; select = All; '
            'stepping = Discrete; displacement { default = 0.5.px; '
            'exceptions = { e => 1.px }; } } }',
            'unsafe(AllowCorruptor) glyph("H") { '
            'VerticalPair.Leftmost.AlignToGrid(); '
            'Baseline.AlignToGrid(); '
            'stab { interval = 10.frames; select = All; '
            'stepping = Discrete; displacement { default = 0.5.px; '
            'exceptions = { VerticalPair.Leftmost.Outer => 1.px }; '
            '} } }',
            cfg=stab_cfg)

        # 診断は TH073 へ潰さず本来のコードで止まる
        expect_error(
            "Selector アップキャスト操作はTH014", "TH014",
            lambda: srcmod.modify_source(
                DEJAVU, tmp / "bad1.ttf", mp.ModifyConfig(),
                'glyph("H") { val s: Selector = '
                'VerticalPair.Leftmost.Outer; s.AlignToGrid(); '
                'Baseline.AlignToGrid(); }'))
        expect_error(
            "未知レシーバはTH004", "TH004",
            lambda: srcmod.modify_source(
                DEJAVU, tmp / "bad2.ttf", mp.ModifyConfig(),
                'glyph("H") { Foo.Bar.AlignToGrid(); '
                'Baseline.AlignToGrid(); }'))
        expect_error(
            "stab 例外ペア別名はTH014", "TH014",
            lambda: srcmod.modify_source(
                DEJAVU, tmp / "bad3.ttf", stab_cfg,
                'unsafe(AllowCorruptor) glyph("H") { '
                'val p = VerticalPair.Leftmost; '
                'VerticalPair.Leftmost.AlignToGrid(); '
                'Baseline.AlignToGrid(); '
                'stab { interval = 10.frames; displacement { '
                'default = 0.5.px; exceptions = { p => 1.px }; } } }'))
        # 非in区間形式 (<16) は in 1..15 と同一生成 (C08)
        same_as_direct(
            tmp, "when-lt16",
            'glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
            'Baseline.AlignToGrid(); '
            'val e = VerticalPair.Rightmost.Outer; '
            'when (ppem) { <16 => e.ShiftX(1.px); } }',
            'glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
            'Baseline.AlignToGrid(); '
            'when (ppem) { in 1..15 => '
            'VerticalPair.Rightmost.Outer.ShiftX(1.px); } }',
            ppems=(15, 16))

    passed = sum(1 for _, ok in RESULTS if ok)
    print(f"\n{passed}/{len(RESULTS)} PASS, "
          f"{len(RESULTS) - passed} FAIL")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
