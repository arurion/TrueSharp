#!/usr/bin/env python3
"""Modify ソース連携 第2段テスト: compute/prep 本体/asm/Touch/
InterpolateBetween/metrics/kerning/compose 一致無操作の接続。
失敗は FAIL 明示・非0終了。acceptance 見出し (24/7/0) は不変で、
本テストの件数は見出しへ加算しない。GA/凍結宣言ではない。
"""
from __future__ import annotations

import struct
import subprocess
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
AUDIT_PY = (Path(__file__).resolve().parents[2]
            / "audit-rc64-pre6" / "repro" / "venv" / "bin" / "python")
ALIGN = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
         'Baseline.AlignToGrid(); }')
ASM_SHIFT = ('unsafe(AllowStackGlitch) { asm { PUSHB[1] 3, 64; '
             'SHPIX[]; } }')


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


def hb_advances(path, text):
    """audit venv の uharfbuzz で整形し x_advance 列を返す。"""
    if not AUDIT_PY.exists():
        return None
    code = (
        "import uharfbuzz as hb, sys\n"
        "data=open(sys.argv[1],'rb').read()\n"
        "font=hb.Font(hb.Face(data))\n"
        "buf=hb.Buffer(); buf.add_str(sys.argv[2])\n"
        "buf.guess_segment_properties(); hb.shape(font,buf)\n"
        "print(' '.join(str(p.x_advance) for p in buf.glyph_positions))\n")
    r = subprocess.run([str(AUDIT_PY), "-c", code, str(path), text],
                       capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        return None
    return [int(x) for x in r.stdout.split()]


def shifted(tmp, name, src):
    """base との pt3 x 差分が両 FreeType ビルドで +64 か確認する。"""
    out = tmp / f"{name}.ttf"
    srcmod.modify_source(DEJAVU, out, mp.ModifyConfig(), src)
    base = tmp / "base.ttf"
    if not base.exists():
        srcmod.modify_source(DEJAVU, base, mp.ModifyConfig(), ALIGN)
    for binary in ("ftrun", "ftrun2121"):
        d0 = run_gid(base, binary=binary)
        d1 = run_gid(out, binary=binary)
        dx = d1["pts"][3][0] - d0["pts"][3][0]
        check(f"{name} {binary} pt3 +64", d1["err"] == 0 and dx == 64,
              f"(err={d1['err']} dx={dx})")
    check(f"{name} チェックサム", checksum_ok(out))


def main():
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        # compute + prep 本体 + トップ tape + asm (prep が書いた値を
        # glyph compute が読んで分岐し、asm が点を動かす)
        shifted(tmp, "compute-prep-tape-asm", f"""
            tape<int,4> t;
            prep {{ t[0] = 42; }}
            glyph("H") {{ VerticalPair.Leftmost.AlignToGrid();
              Baseline.AlignToGrid();
              compute {{ var x: int = t[0] + 1;
                if (x == 43) {{ {ASM_SHIFT} }} }} }}""")

        # prep 本体から fpgm 関数呼出
        shifted(tmp, "prep-fn-call", f"""
            tape<int,2> t;
            fpgm {{ fn dbl(p: int) -> int {{ return p * 2; }} }}
            prep {{ t[0] = dbl(21); }}
            glyph("H") {{ VerticalPair.Leftmost.AlignToGrid();
              Baseline.AlignToGrid();
              compute {{ if (t[0] == 42) {{ {ASM_SHIFT} }} }} }}""")

        # 素のスカラー文 (compute で包まない) を落とさない
        shifted(tmp, "plain-scalar", f"""
            glyph("H") {{ VerticalPair.Leftmost.AlignToGrid();
              Baseline.AlignToGrid();
              var x: int = 43;
              if (x == 43) {{ {ASM_SHIFT} }} }}""")

        # compute 内 tape + for ループ
        shifted(tmp, "compute-loop-tape", f"""
            glyph("H") {{ VerticalPair.Leftmost.AlignToGrid();
              Baseline.AlignToGrid();
              compute {{ tape<int,8> a; var s: int = 0;
                for (var i: int = 0; i < 8; i += 1)
                  {{ a[i] = i; s += a[i]; }}
                if (s == 28) {{ {ASM_SHIFT} }} }} }}""")

        # cast<px> + Tokens 参照 (ヘルパ再配置経路)
        shifted(tmp, "cast-tokens", f"""
            tokens {{ val W = 120.funits; }}
            glyph("H") {{ VerticalPair.Leftmost.AlignToGrid();
              Baseline.AlignToGrid();
              compute {{ var y: px = cast<px>(Tokens.W);
                if (y > 0.px) {{ {ASM_SHIFT} }} }} }}""")

        # asm WS[] スロット0は予約書込み TH116 (旧期待 TH073 は、
        # 静的確定 WS の TH116 条件を再配置不能 TH073 より優先する
        # 仕様是正に合わせて変更した)。
        expect_error("asm-ws-slot0", mp.TH116,
                     lambda: srcmod.modify_source(
                         DEJAVU, tmp / "bad.ttf", mp.ModifyConfig(),
                         'glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
                         'Baseline.AlignToGrid(); unsafe(AllowStackGlitch) '
                         '{ asm { PUSHB[1] 0, 1; WS[]; } } }'))
        # asm 絶対参照は個別 TH073 (黙って通さない)
        for name, asm in (
                ("asm-byte", "BYTE 0xB0, 1, 0x21;"),
                ("asm-call", "PUSHB[0] 0; CALL[];")):
            expect_error(name, mp.TH073, lambda asm=asm: srcmod.modify_source(
                DEJAVU, tmp / "bad.ttf", mp.ModifyConfig(),
                'glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
                'Baseline.AlignToGrid(); unsafe(AllowStackGlitch) '
                f'{{ asm {{ {asm} }} }} }}'))

        # Touch: glyph 命令置換モードで MDAP[0] 丸めなしを判別
        cfg = mp.ModifyConfig(mode="keep-append",
                              components={"glyph_instr": "replace"})
        touch_out, align_out = tmp / "touch.ttf", tmp / "align.ttf"
        srcmod.modify_source(
            DEJAVU, touch_out, cfg,
            'glyph("H") { VerticalPair.Leftmost.Outer.Touch(); '
            'VerticalPair.Rightmost.AlignToGrid(); '
            'Baseline.AlignToGrid(); }')
        srcmod.modify_source(DEJAVU, align_out, cfg, ALIGN)
        for binary in ("ftrun", "ftrun2121"):
            dt = run_gid(touch_out, ppem=13, binary=binary)
            da = run_gid(align_out, ppem=13, binary=binary)
            check(f"touch {binary} 丸めなし",
                  dt["err"] == 0 and dt["pts"][0][0] == 82
                  and da["pts"][0][0] == 64,
                  f"(touch={dt['pts'][0]} align={da['pts'][0]})")

        # InterpolateBetween: IP の原座標比どおりに pt3 が移る
        interp_out = tmp / "interp.ttf"
        srcmod.modify_source(
            DEJAVU, interp_out, mp.ModifyConfig(),
            'unsafe(RawPoints) glyph("H") { '
            'VerticalPair.Leftmost.AlignToGrid(); '
            'Baseline.AlignToGrid(); '
            'raw_pt(3).InterpolateBetween(raw_pt(0), raw_pt(1)); }')
        for binary in ("ftrun", "ftrun2121"):
            d = run_gid(interp_out, binary=binary)
            # org: pt0=201 pt1=403 pt3=1137。cur 比で外挿した期待値
            x0, x1, x3 = d["pts"][0][0], d["pts"][1][0], d["pts"][3][0]
            want = x0 + (x1 - x0) * (1137 - 201) / (403 - 201)
            check(f"interp {binary} IP比", d["err"] == 0
                  and abs(x3 - want) <= 2,
                  f"(x3={x3} want={want:.1f})")

        # metrics: 明示グリフのみ advance/lsb 上書き、他は保持
        met_out = tmp / "metrics.ttf"
        srcmod.modify_source(
            DEJAVU, met_out, mp.ModifyConfig(),
            'metrics("H") { advance = 1600.funits; lsb = 100.funits; } '
            + ALIGN)
        fin, fout = TTFont(DEJAVU), TTFont(met_out)
        check("metrics hmtx 上書き",
              fout["hmtx"].metrics["H"] == (1600, 100),
              f"({fout['hmtx'].metrics['H']})")
        check("metrics 未指定保持",
              fout["hmtx"].metrics["A"] == fin["hmtx"].metrics["A"]
              and fout["hmtx"].metrics["g"] == fin["hmtx"].metrics["g"])
        check("metrics hhea 再計算",
              fout["hhea"].advanceWidthMax
              == max(a for a, _ in fout["hmtx"].metrics.values()))
        check("metrics チェックサム", checksum_ok(met_out))
        adv = hb_advances(met_out, "H")
        check("metrics HarfBuzz advance", adv == [1600], f"({adv})")

        # kerning: kern テーブル + GPOS (二重適用なし) を HarfBuzz で判別
        kern_out = tmp / "kerning.ttf"
        srcmod.modify_source(
            DEJAVU, kern_out, mp.ModifyConfig(),
            'kerning { pair("H","A") => -300.funits; } ' + ALIGN)
        fout = TTFont(kern_out)
        check("kerning kern テーブル",
              fout["kern"].kernTables[0].kernTable.get(("H", "A")) == -300)
        check("kerning チェックサム", checksum_ok(kern_out))
        adv_in = hb_advances(DEJAVU, "HA")
        adv_out = hb_advances(kern_out, "HA")
        check("kerning HarfBuzz -300 一回だけ",
              adv_in is not None and adv_out is not None
              and adv_out[0] == adv_in[0] - 300
              and adv_out[1] == adv_in[1],
              f"(in={adv_in} out={adv_out})")
        d = run_gid(kern_out)
        check("kerning FreeType 受理", d["err"] == 0, f"(err={d['err']})")

        # compose: 一致は無操作受理、不一致・単純グリフは TH073
        comp_out = tmp / "compose.ttf"
        srcmod.modify_source(
            DEJAVU, comp_out, mp.ModifyConfig(),
            'glyph("Á") { compose("A" @(0.funits,0.funits), '
            '"Acute" @(1212.funits,373.funits)); }')
        fout = TTFont(comp_out)
        comps = [(c.glyphName, c.x, c.y)
                 for c in fout["glyf"]["Aacute"].components]
        check("compose 一致無操作",
              comps == [("A", 0, 0), ("Acute", 1212, 373)]
              and checksum_ok(comp_out), f"({comps})")
        expect_error("compose 不一致", mp.TH073,
                     lambda: srcmod.modify_source(
                         DEJAVU, tmp / "bad2.ttf", mp.ModifyConfig(),
                         'glyph("Á") { compose("A" @(0.funits,0.funits)); }'))
        expect_error("compose 単純グリフ", mp.TH073,
                     lambda: srcmod.modify_source(
                         DEJAVU, tmp / "bad3.ttf", mp.ModifyConfig(),
                         'glyph("H") { compose("A" @(0.funits,0.funits)); }'))

        # 名前解決: kerning/metrics/compose のグリフ名は入力
        # フォント内グリフで解決する (上の pair("H","A") の A、
        # compose の A/Acute は未宣言だがフォント内)。ソースにも
        # フォントにも無い名前だけ TH033/TH042/TH028 (5.7.3)。
        expect_error("kerning 不在グリフ", "TH033",
                     lambda: srcmod.modify_source(
                         DEJAVU, tmp / "bad4.ttf", mp.ModifyConfig(),
                         'kerning { pair("H","NoSuchGlyphXYZ")'
                         ' => -20.funits; } ' + ALIGN))
        expect_error("metrics 不在グリフ", "TH042",
                     lambda: srcmod.modify_source(
                         DEJAVU, tmp / "bad5.ttf", mp.ModifyConfig(),
                         'metrics("NoSuchGlyphXYZ")'
                         ' { advance = 600.funits; } ' + ALIGN))
        expect_error("compose 不在コンポーネント", "TH028",
                     lambda: srcmod.modify_source(
                         DEJAVU, tmp / "bad6.ttf", mp.ModifyConfig(),
                         'glyph("Á") { compose("NoSuchGlyphXYZ"'
                         ' @(0.funits,0.funits)); }'))
        # metrics はフォント内未宣言グリフにも適用できる
        met2_out = tmp / "metrics2.ttf"
        srcmod.modify_source(
            DEJAVU, met2_out, mp.ModifyConfig(),
            'metrics("A") { advance = 1500.funits; } ' + ALIGN)
        check("metrics フォント内未宣言グリフ",
              TTFont(met2_out)["hmtx"].metrics["A"][0] == 1500
              and checksum_ok(met2_out))

    passed = sum(1 for _, ok in RESULTS if ok)
    print(f"\n{passed}/{len(RESULTS)} PASS, "
          f"{len(RESULTS) - passed} FAIL")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
