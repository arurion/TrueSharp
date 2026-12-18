#!/usr/bin/env python3
"""生成器 -> Modify 連携の受け入れテスト。

実フォント (DejaVuSans UPEM2048 / NotoSans-Regular UPEM1000) の 'H' へ、
生成器が作った fpgm 関数・prep 呼出・CVT・グリフ命令を Keep+Append し、
FreeType で座標が実際にスナップすることを確認する。失敗は FAIL 明示・非0終了。
"""
from __future__ import annotations

import ctypes
import hashlib
import shutil
import struct
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import generate as gen
import modify_proto as mp

RESULTS: list[tuple[str, bool, str]] = []


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def expect_error(name: str, code: str, fn) -> None:
    try:
        fn()
    except mp.ModifyError as e:
        check(name, e.code == code, f"({e.code}: {e.message})")
    except Exception as e:  # noqa: BLE001
        check(name, False, f"(想定外例外 {type(e).__name__}: {e})")
    else:
        check(name, False, "(エラーにならなかった)")


def ft_render_widths(path: Path, cp: int, ppem: int, load_flags: int):
    """FT_LOAD_RENDER でビットマップ寸法と左ベアリングを返す。"""
    ft = ctypes.CDLL("libfreetype.so.6")
    lib = ctypes.c_void_p()
    if ft.FT_Init_FreeType(ctypes.byref(lib)) != 0:
        return None
    face = ctypes.c_void_p()
    if ft.FT_New_Face(lib, str(path).encode(), 0, ctypes.byref(face)) != 0:
        ft.FT_Done_FreeType(lib)
        return None
    ok = ft.FT_Set_Pixel_Sizes(face, 0, ppem) == 0
    err = ft.FT_Load_Char(face, cp, load_flags | 0x4)  # FT_LOAD_RENDER
    if not ok or err != 0:
        ft.FT_Done_Face(face)
        ft.FT_Done_FreeType(lib)
        return None
    # glyph スロット先頭からの既知オフセットは版依存のため使わない。
    # ここでは受理 (err=0) のみを返し、座標判定は ftrun バイナリ側で行う。
    ft.FT_Done_Face(face)
    ft.FT_Done_FreeType(lib)
    return True


def checksum_ok(path: Path) -> bool:
    data = path.read_bytes()
    padded = data + b"\0" * ((4 - len(data) % 4) % 4)
    total = 0
    for i in range(0, len(padded), 4):
        total = (total + struct.unpack(">I", padded[i:i + 4])[0]) & 0xFFFFFFFF
    return total == 0xB1B0AFBA


def stem_program(stem_width: int) -> gen.Program:
    """f(x)=2x を while で計算し、prep で CVT[0] へ書き、H 左ステムを拘束する。"""
    fn = {"params": ["x"], "body": [
        ("decl", "acc", ("lit", 0)),
        ("decl", "i", ("lit", 0)),
        ("while", ("bin", "<", ("var", "i"), ("lit", 2)), [
            ("assign", "acc", ("bin", "+", ("var", "acc"), ("var", "x"))),
            ("assign", "i", ("bin", "+", ("var", "i"), ("lit", 1))),
        ]),
        ("return", ("var", "acc")),
    ]}
    return gen.Program(
        glyphs=[gen.GlyphProgram(unicode_cp=0x48, ops=[  # 'H'
            ("constrain", "Leftmost", "Width", 0),
            ("align", ("stem", "Rightmost")),
            ("align", ("edge", "Baseline")),
        ])],
        cvt=[stem_width],
        functions={"stemw": fn},
        prep_call=("stemw", [stem_width // 2], 0),
    )


def run_font(tmp: Path, src_path: str, label: str, stem_width: int) -> None:
    src = tmp / f"{label}-in.ttf"
    out = tmp / f"{label}-out.ttf"
    shutil.copy(src_path, src)
    before_hash = hashlib.sha256(src.read_bytes()).hexdigest()
    keep = {t: mp.table_bytes(src, t)
            for t in ("name", "OS/2", "hhea", "cmap", "GPOS", "GSUB")}
    generated = gen.modify_generated(
        src, out, mp.ModifyConfig(mode="keep-append"), stem_program(stem_width))
    plan = generated.plan
    check(f"{label} 生成連携完了", out.exists(),
          f"(BaseFDEF={plan.base_fdef} BaseCVT={plan.base_cvt} "
          f"BaseStorage={plan.base_storage})")
    check(f"{label} 入力不変",
          hashlib.sha256(src.read_bytes()).hexdigest() == before_hash)
    check(f"{label} 保持テーブル生バイト一致",
          all(mp.table_bytes(out, t) == b for t, b in keep.items() if b))
    check(f"{label} 全体チェックサム", checksum_ok(out))
    # 生成物が実際に追記されていること
    font = mp.open_input(out)
    check(f"{label} maxp更新",
          font["maxp"].maxFunctionDefs >= plan.base_fdef + 1
          and font["maxp"].maxStorage >= plan.base_storage + generated.payload.new_storage,
          f"(fdefs={font['maxp'].maxFunctionDefs} storage={font['maxp'].maxStorage})")
    check(f"{label} CVT追記",
          len(font["cvt "].values) == plan.base_cvt + 1
          and font["cvt "].values[plan.base_cvt] == stem_width)
    gid = generated.glyph_gids[0x48]
    glyph = font["glyf"][font.getGlyphOrder()[gid]]
    check(f"{label} グリフ命令追記",
          hasattr(glyph, "program") and len(glyph.program.getBytecode()) > 0,
          f"({len(glyph.program.getBytecode())}B)")
    # FreeType 受理 + 描画 (ppem 網羅、PEDANTIC 含む)
    ok = True
    for ppem in range(8, 65):
        if ft_render_widths(out, 0x48, ppem, 0) is not True:
            ok = False
            break
        if ft_render_widths(out, 0x48, ppem, 0x80) is not True:  # PEDANTIC
            ok = False
            break
    check(f"{label} FreeType ppem8..64 受理・描画", ok)
    # 判別確認: 生成CVT幅は既存ステム幅の約2倍に設定してあるため、
    # 追記命令が実行されれば左ステム幅が入力より明確に広がる。
    # fpgm関数->prep呼出->WCVTP->MIRP の連鎖が切れれば幅は変わらない。
    sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
    import vtlib
    for binary in ("ftrun", "ftrun2121"):
        vtlib.FTRUN = str(Path(__file__).parent.parent / "kit" / "patched" / binary)
        widths = {}
        for tag, path in (("in", src), ("out", out)):
            r, _ = vtlib.run(str(path), ppem=32, interp=35,
                             flags=vtlib.NOAUTO | 0x80, gids=(gid,))
            d = r[0]
            xs = sorted({x for x, _y in d["pts"]})
            widths[tag] = (d["err"], xs)
        def left_stem_width(xs):
            mid = (xs[0] + xs[-1]) / 2
            return max(x for x in xs if x < mid) - xs[0]
        in_w = left_stem_width(widths["in"][1])
        out_w = left_stem_width(widths["out"][1])
        check(f"{label} {binary} 生成ヒントで左ステム幅変化",
              widths["in"][0] == 0 and widths["out"][0] == 0
              and out_w >= in_w + 64,
              f"(ppem32 左ステム幅 in={in_w} out={out_w} [26.6])")


def main() -> int:
    tmp = Path(tempfile.mkdtemp(prefix="modify-integration-"))
    run_font(tmp, "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
             "DejaVu", 404)  # 既存ステム幅202の2倍 (判別用)
    noto = Path("/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf")
    if noto.exists():
        run_font(tmp, str(noto), "Noto1000", 180)  # 既存ステム幅90の2倍 (判別用)
    else:
        check("Noto1000 実在1000UPEM", False, "(NotoSans-Regular.ttf なし)")

    src = tmp / "diag-in.ttf"
    shutil.copy("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", src)
    font = mp.open_input(src)
    # 曲線グリフ 'o' は抽出できるが、X軸のみ拘束では DoF 未解決 -> TH002
    prog = gen.Program(glyphs=[gen.GlyphProgram(
        unicode_cp=0x6F, ops=[("align", ("stem", "Leftmost"))])])
    expect_error("曲線グリフX軸のみはTH002", "TH002",
                 lambda: gen.generate_payload(
                     font, mp.ModifyConfig(mode="keep-append"), prog))
    # 複合グリフ (DejaVu の 'À' U+00C0) -> TH032
    prog2 = gen.Program(glyphs=[gen.GlyphProgram(
        unicode_cp=0xC0, ops=[("align", ("stem", "Leftmost"))])])
    expect_error("複合グリフはTH032", "TH032",
                 lambda: gen.generate_payload(
                     font, mp.ModifyConfig(mode="keep-append"), prog2))
    # Replace 生成は孤立参照が証明できない実フォントでは TH073
    expect_error("Replace生成はTH073", "TH073",
                 lambda: gen.generate_payload(
                     font, mp.ModifyConfig(mode="replace"), stem_program(202)))

    fails = [r for r in RESULTS if not r[1]]
    print(f"\n{len(RESULTS) - len(fails)}/{len(RESULTS)} PASS, {len(fails)} FAIL")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
