#!/usr/bin/env python3
"""round5: 輪郭数0グリフへの直接 Payload 命令の黙殺修正テスト。

背景 (reports/round4.md 末尾): 輪郭数0グリフ (space 等) への直接
Payload 命令は、glyf 形式に命令列の置き場が無いため長さによらず
黙って落ち、maxSizeOfInstructions だけが保存されない命令列で
膨らみ得た。生成経路は TH069 で止まるが、直接 Payload 経路は
未診断だった。

修正 (modify_proto._check_zero_contour_glyph_instr):
- 実効追加長 > 0 の輪郭数0単純グリフ対象は TH069
  (EmptyGlyphSideEffectDisallowed)。仕様5.3節の空白グリフ副作用
  禁止と同一条件であり、TH073 (モード競合等) へは潰さない。
- replace の空列は BytecodeLen_g = 0 そのものなので受理する。
- keep-append の非空 Payload には GS 初期化列 42B が追加される。
  空 Payload は compiler4 の空操作対象 ([[modify.glyphs]] 宣言
  なし指定) として GS 初期化も付けず無操作で受理する (旧期待
  TH069 は対象指定手段が無かった時点の保守判定)。
- keep の非空対象指定は適用されないため従来どおり TH073。
  空列は無操作として受理する。
- TH069 は資源算定 (TH111) より先に判定する (仕様7.1節の
  フェーズ順)。65536B でも TH111 ではなく TH069。
- 複合グリフは対象外 (WE_HAVE_INSTRUCTIONS で保存できる)。
  構成要素が空白グリフのみの複合でも受理・保存される。
- maxSizeOfInstructions は輪郭数0グリフの (保存されない)
  program を数えない。
"""
from __future__ import annotations

import hashlib
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import modify_proto as mp
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphComponent
from fontTools.ttLib.tables import ttProgram

SRC = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
RESULTS: list[tuple[str, bool, str]] = []
NOP = b"\x01"  # SVTCA[x]


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def main() -> int:
    src = Path(SRC)
    src_hash = hashlib.sha256(src.read_bytes()).hexdigest()
    font = TTFont(SRC)
    order = font.getGlyphOrder()
    cmap = font.getBestCmap()
    space_gid = order.index(cmap[0x20])
    a_gid = order.index(cmap[0x41])
    nbsp_gid = order.index(cmap[0xA0])
    space_glyph = font["glyf"][cmap[0x20]]
    check("前提 space は輪郭数0単純グリフ",
          space_glyph.numberOfContours == 0
          and not space_glyph.isComposite(),
          f"(gid={space_gid})")
    check("前提 A は有輪郭単純グリフ",
          font["glyf"][cmap[0x41]].numberOfContours > 0,
          f"(gid={a_gid})")
    prep_len = len(font["prep"].program.getBytecode())
    # round6 裁定: maxSizeOfInstructions はグリフ命令列のみの最大長で
    # prep を算入しない (仕様5.2節)。期待値は prep 長ではなく既存
    # グリフ命令最大長とする。
    glyph_max = max(
        len(font["glyf"][name].program.getBytecode())
        for name in order if hasattr(font["glyf"][name], "program"))

    tmp = Path(tempfile.mkdtemp(prefix="modify-zero-contour-test-"))
    seq = 0

    def run(mode, instr, expect_code=None, label=""):
        """modify_file を実行し、期待コード (None=成功) と照合する。"""
        nonlocal seq
        seq += 1
        out = tmp / f"out{seq}.ttf"
        cfg = mp.ModifyConfig(components={"glyph_instr": mode})
        try:
            mp.modify_file(src, out, cfg, mp.Payload(glyph_instr=instr))
        except mp.ModifyError as e:
            check(label, expect_code is not None
                  and e.code == expect_code and not out.exists(),
                  f"({e.code}: {e.message}; out_exists={out.exists()})")
            return None
        except Exception as e:  # noqa: BLE001
            check(label, False,
                  f"(想定外例外 {type(e).__name__}: {e})")
            return None
        check(label, expect_code is None and out.exists(),
              f"(成功; 期待={expect_code})")
        return out if expect_code is None else None

    # --- TH069: 長さによらず止まる ---
    run("replace", {space_gid: NOP}, mp.TH069,
        "Replace space 1B は TH069")
    run("replace", {space_gid: NOP * 65535}, mp.TH069,
        "Replace space 65535B は TH069")
    run("replace", {space_gid: NOP * 65536}, mp.TH069,
        "Replace space 65536B は TH111 でなく TH069 (フェーズ順)")
    run("replace", {nbsp_gid: NOP}, mp.TH069,
        "Replace nonbreakingspace 1B は TH069")
    run("keep-append", {space_gid: NOP}, mp.TH069,
        "Keep+Append space 1B は TH069")
    run("keep-append", {space_gid: b""}, None,
        "Keep+Append space 空列は空操作対象として受理 (compiler4)")
    run("replace", {a_gid: NOP, space_gid: NOP}, mp.TH069,
        "有輪郭と混在しても space 分で TH069")

    # --- 受理される境界 ---
    out = run("replace", {space_gid: b""}, None,
              "Replace space 空列は受理 (BytecodeLen_g=0)")
    if out is not None:
        f2 = TTFont(str(out))
        g2 = f2["glyf"][cmap[0x20]]
        check("Replace space 空列: 出力でも輪郭数0・命令なし",
              g2.numberOfContours == 0 and not hasattr(g2, "program"))
        check("Replace space 空列: maxSize は既存グリフ最大と一致 "
              "(prep は算入しない)",
              f2["maxp"].maxSizeOfInstructions == glyph_max,
              f"(maxSize={f2['maxp'].maxSizeOfInstructions} "
              f"glyph_max={glyph_max} prep={prep_len})")
    out = run("replace", {space_gid: b"", a_gid: NOP * 5000}, None,
              "Replace space 空列 + A 5000B は受理")
    if out is not None:
        f2 = TTFont(str(out))
        check("maxSize は保存される A 5000B を数える",
              f2["maxp"].maxSizeOfInstructions == 5000,
              f"(maxSize={f2['maxp'].maxSizeOfInstructions})")
        check("A の命令列 5000B が保存されている",
              len(f2["glyf"][cmap[0x41]].program.getBytecode()) == 5000)

    # --- keep は従来どおり TH073 (適用されないため TH069 でない) ---
    run("keep", {space_gid: NOP}, mp.TH073,
        "Keep space 1B は TH073")
    run("keep", {space_gid: b""}, None,
        "Keep space 空列は空操作対象として受理 (compiler4)")

    # --- 範囲外 gid は従来どおり TH071 ---
    run("replace", {len(order) + 100: NOP}, mp.TH071,
        "範囲外 gid は TH071")

    # --- make_plan 単体でも止まる (ファイル出力前) ---
    try:
        mp.make_plan(TTFont(SRC),
                     mp.ModifyConfig(components={"glyph_instr": "replace"}),
                     mp.Payload(glyph_instr={space_gid: NOP}))
        check("make_plan 単体で TH069", False, "(エラーにならなかった)")
    except mp.ModifyError as e:
        check("make_plan 単体で TH069", e.code == mp.TH069, f"({e.code})")

    # --- apply_modify 直接呼び出し (make_plan 迂回) でも止まり、
    #     部分変更を残さない ---
    f3 = TTFont(SRC)
    for tag in ("head", "maxp", "glyf", "fpgm", "prep", "cvt ", "gasp"):
        if tag in f3:
            _ = f3[tag]
    cfg = mp.ModifyConfig(components={"glyph_instr": "replace"})
    plan = mp.make_plan(f3, cfg, mp.Payload())
    fpgm_before = f3["fpgm"].program.getBytecode()
    try:
        mp.apply_modify(f3, cfg,
                        mp.Payload(fpgm=b"\x01" * 10,
                                   glyph_instr={space_gid: NOP}), plan)
        check("apply_modify 直接で TH069", False, "(エラーにならなかった)")
    except mp.ModifyError as e:
        check("apply_modify 直接で TH069", e.code == mp.TH069, f"({e.code})")
    check("apply_modify TH069 時に fpgm が部分変更されていない",
          f3["fpgm"].program.getBytecode() == fpgm_before)

    # --- maxSize 防御: 輪郭数0グリフに手作業で付いた program は
    #     保存されないため数えない ---
    f4 = TTFont(SRC)
    for tag in ("head", "maxp", "glyf", "fpgm", "prep", "cvt ", "gasp"):
        if tag in f4:
            _ = f4[tag]
    prog = ttProgram.Program()
    prog.fromBytecode(NOP * 9000)
    f4["glyf"][cmap[0x20]].program = prog
    cfg4 = mp.ModifyConfig()
    plan4 = mp.make_plan(f4, cfg4, mp.Payload())
    mp.apply_modify(f4, cfg4, mp.Payload(), plan4)
    check("maxSize は輪郭数0グリフの保存されない program 9000B を数えない",
          f4["maxp"].maxSizeOfInstructions == glyph_max,
          f"(maxSize={f4['maxp'].maxSizeOfInstructions} "
          f"glyph_max={glyph_max} prep={prep_len})")

    # --- 複合グリフは対象外: 構成要素が空白のみでも保存できる ---
    f5 = TTFont(SRC)
    comp = Glyph()
    comp.numberOfContours = -1
    component = GlyphComponent()
    component.glyphName = cmap[0x20]
    component.x = 0
    component.y = 0
    component.flags = 0x0004  # ROUND_XY_TO_GRID
    comp.components = [component]
    f5["glyf"][cmap[0x41]] = comp
    comp_src = tmp / "composite-of-space.ttf"
    f5.save(str(comp_src))
    f6 = TTFont(str(comp_src))
    ga = f6["glyf"][cmap[0x41]]
    check("前提 A 差し替え複合は展開座標0",
          ga.isComposite()
          and len(ga.getCoordinates(f6["glyf"])[0]) == 0)
    comp_out = tmp / "composite-of-space-out.ttf"
    try:
        mp.modify_file(comp_src, comp_out,
                       mp.ModifyConfig(
                           components={"glyph_instr": "replace"}),
                       mp.Payload(glyph_instr={a_gid: NOP * 5000}))
        f7 = TTFont(str(comp_out))
        stored = len(f7["glyf"][cmap[0x41]].program.getBytecode())
        check("複合(空白のみ構成) 5000B は受理され保存される",
              stored == 5000
              and f7["maxp"].maxSizeOfInstructions == 5000,
              f"(stored={stored} "
              f"maxSize={f7['maxp'].maxSizeOfInstructions})")
    except Exception as e:  # noqa: BLE001
        check("複合(空白のみ構成) 5000B は受理され保存される", False,
              f"(想定外例外 {type(e).__name__}: {e})")

    check("入力ファイル不変",
          hashlib.sha256(src.read_bytes()).hexdigest() == src_hash)

    fails = [r for r in RESULTS if not r[1]]
    print(f"{'FAIL' if fails else 'PASS'} round5-zero-contour "
          f"({len(RESULTS) - len(fails)}/{len(RESULTS)})")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
