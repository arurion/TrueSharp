#!/usr/bin/env python3
"""Modify Profile 受け入れテスト (I08)。失敗は FAIL として報告し非0終了する。"""
from __future__ import annotations

import ctypes
import hashlib
import shutil
import struct
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import modify_proto as mp
from fontTools.ttLib import TTFont

SRC = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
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


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def freetype_load(path: Path) -> bool:
    """libfreetype で読み込み、'A' を 16ppem で描画できるか。"""
    ft = ctypes.CDLL("libfreetype.so.6")
    lib = ctypes.c_void_p()
    if ft.FT_Init_FreeType(ctypes.byref(lib)) != 0:
        return False
    face = ctypes.c_void_p()
    err = ft.FT_New_Face(lib, str(path).encode(), 0, ctypes.byref(face))
    if err != 0:
        return False
    ok = ft.FT_Set_Pixel_Sizes(face, 0, 16) == 0
    ok = ok and ft.FT_Load_Char(face, 0x41, 0) == 0  # FT_LOAD_DEFAULT
    ok = ok and ft.FT_Load_Char(face, 0x41, 0x80) == 0  # FT_LOAD_PEDANTIC
    ft.FT_Done_Face(face)
    ft.FT_Done_FreeType(lib)
    return ok


def checksum_ok(path: Path) -> bool:
    data = path.read_bytes()
    num = struct.unpack(">H", data[4:6])[0]
    total = 0
    # 全体チェックサムは 0xB1B0AFBA になるはず
    padded = data + b"\0" * ((4 - len(data) % 4) % 4)
    for i in range(0, len(padded), 4):
        total = (total + struct.unpack(">I", padded[i:i + 4])[0]) & 0xFFFFFFFF
    return total == 0xB1B0AFBA


def main() -> int:
    tmp = Path(tempfile.mkdtemp(prefix="modify-test-"))
    src = tmp / "input.ttf"
    shutil.copy(SRC, src)
    src_hash = sha(src)
    font = mp.open_input(src)
    order = font.getGlyphOrder()
    gid_a = mp.resolve_glyph(font, unicode_cp=0x41)
    check("B03 unicode解決", order[gid_a] == "A", f"(gid={gid_a})")
    check("B03 複数指定一致", mp.resolve_glyph(font, gid=gid_a, name="A", unicode_cp=0x41) == gid_a)
    expect_error("B03 指定不一致はTH072", mp.TH072,
                 lambda: mp.resolve_glyph(font, gid=gid_a, name="B"))
    expect_error("B03 未収録はTH071", mp.TH071,
                 lambda: mp.resolve_glyph(font, unicode_cp=0x10FFFF))

    # B06 cast / 帯域
    check("B06 cast 2048帰着", mp.cast_px(2048, 16, 2048) == 1024
          and mp.cast_funits(1024, 16, 2048) == 2048)
    check("B06 cast 1000UPEM", mp.cast_px(1000, 16, 1000) == 1024
          and mp.cast_funits(1024, 16, 1000) == 1000
          and mp.cast_px(500, 10, 1000) == 320)
    check("B06 帯域", mp.selector_band(2048) == 20 and mp.selector_band(1000) == 10)

    # B07 Phantom Points: 'A' の実頂点数 (phantom 4点を含まない)
    npts = mp.glyph_point_count(font, gid_a)
    check("B07 実頂点数", npts > 0, f"(A points={npts})")

    # 保持対象テーブルの生バイト
    keep_tags = ["name", "OS/2", "hhea", "cmap", "GPOS", "GSUB", "GDEF", "kern"]
    before_tables = {t: mp.table_bytes(src, t) for t in keep_tags}
    comp_before = None
    glyf = font["glyf"]
    for name in order:
        g = glyf[name]
        if g.isComposite() and any(c.flags & 0x0008 for c in g.components):
            comp_before = (name, [(c.glyphName, c.flags) for c in g.components])
            break
    if comp_before is None:  # SCALE 付きがなければ任意の複合で代用し明記
        for name in order:
            g = glyf[name]
            if g.isComposite():
                comp_before = (name, [(c.glyphName, c.flags) for c in g.components])
                break
    check("B05 複合グリフ存在", comp_before is not None, f"({comp_before[0] if comp_before else None})")

    # --- Keep+Append (B09/B10/B11) ---
    # 追加 FDEF: PUSHB[1] BaseFDEF; FDEF; ENDF を計画後に組み立てるため
    # まず計画だけ取得する
    probe_payload = mp.Payload(new_functions=1, new_storage=4, cvt=[100, 200])
    plan = mp.make_plan(font, mp.ModifyConfig(mode="keep-append"), probe_payload)
    check("B10 BaseCVT", plan.base_cvt == len(font["cvt "].values), f"({plan.base_cvt})")
    check("B10 BaseStorage", plan.base_storage == font["maxp"].maxStorage, f"({plan.base_storage})")
    check("B10 BaseFDEF", plan.base_fdef == mp.existing_max_fdef(font) + 1, f"({plan.base_fdef})")

    fdef_instr = bytes([0xB0, plan.base_fdef, 0x2C, 0x2D])  # PUSHB[1] id; FDEF; ENDF
    # 対象グリフ追加命令: SVTCA[1]; MDAP[1] point0 相当の無害な列
    glyph_add = bytes([0x01, 0xB0, 0x00, 0x2E | 0x01])  # SVTCA[1]; PUSHB[1] 0; MDAP[1]
    payload = mp.Payload(
        fpgm=fdef_instr, prep=bytes([0x01]), cvt=[100, 200],
        glyph_instr={gid_a: glyph_add}, new_functions=1, new_storage=4)
    out1 = tmp / "append.ttf"
    plan1 = mp.modify_file(src, out1, mp.ModifyConfig(mode="keep-append"), payload)
    check("B15 入力不変(append)", sha(src) == src_hash)

    f1 = TTFont(str(out1), lazy=True)
    check("B04 unitsPerEm保持", f1["head"].unitsPerEm == font["head"].unitsPerEm)
    for t in keep_tags:
        check(f"B04/B14 {t} バイト保持", mp.table_bytes(out1, t) == before_tables[t])
    check("B09 cvt追加", list(f1["cvt "].values)[-2:] == [100, 200]
          and len(f1["cvt "].values) == plan.base_cvt + 2)
    check("B10 maxStorage", f1["maxp"].maxStorage >= plan.base_storage + 4)
    check("B10 maxFunctionDefs", f1["maxp"].maxFunctionDefs >= plan.base_fdef + 1)
    prep_bc = f1["prep"].program.getBytecode()
    check("B11 prepにGS初期化", mp.GS_INIT in prep_bc)
    a_bc = f1["glyf"]["A"].program.getBytecode()
    check("B11 グリフ命令にGS初期化", mp.GS_INIT in a_bc and a_bc.endswith(glyph_add))
    if comp_before:
        g = f1["glyf"][comp_before[0]]
        check("B05 複合フラグ保持",
              [(c.glyphName, c.flags) for c in g.components] == comp_before[1])
    check("B13 チェックサム", checksum_ok(out1))
    check("I08 FreeType受理(append)", freetype_load(out1))

    # --- Replace (B08): 孤立参照があるため TH073 が正 ---
    expect_error("B08 孤立参照ReplaceはTH073", mp.TH073,
                 lambda: mp.modify_file(src, tmp / "replace.ttf",
                                        mp.ModifyConfig(mode="replace"),
                                        mp.Payload(glyph_instr={gid_a: glyph_add})))
    check("B15 入力不変(replace失敗)", sha(src) == src_hash)
    check("B15 部分出力なし", not (tmp / "replace.ttf").exists())

    # Replace 成功ケース: 既存命令を全除去した合成フォントを作る
    stripped = tmp / "stripped.ttf"
    sf = TTFont(str(src))
    for tag in ("fpgm", "prep", "cvt "):
        if tag in sf:
            del sf[tag]
    for name in sf.getGlyphOrder():
        g = sf["glyf"][name]
        if hasattr(g, "program"):
            from fontTools.ttLib.tables import ttProgram as _tp
            g.program = _tp.Program()
        if g.isComposite():
            for c in g.components:
                c.flags &= ~0x0100
    sf["maxp"].maxStorage = 0
    sf["maxp"].maxFunctionDefs = 0
    sf.save(str(stripped), reorderTables=False)
    out2 = tmp / "replace-ok.ttf"
    mp.modify_file(stripped, out2, mp.ModifyConfig(mode="replace"),
                   mp.Payload(fpgm=bytes([0xB0, 0, 0x2C, 0x2D]),
                              prep=bytes([0x01]), cvt=[42],
                              glyph_instr={gid_a: glyph_add},
                              new_functions=1, new_storage=2))
    f2 = TTFont(str(out2), lazy=True)
    check("B08 Replace成功", list(f2["cvt "].values) == [42]
          and f2["glyf"]["A"].program.getBytecode() == glyph_add)
    check("B13 チェックサム(replace)", checksum_ok(out2))
    check("I08 FreeType受理(replace)", freetype_load(out2))

    # --- 非2048 UPEM 合成 (B06): head.unitsPerEm=1000 にした複製で計画確認 ---
    upem_src = tmp / "upem1000.ttf"
    uf = TTFont(str(src))
    uf["head"].unitsPerEm = 1000
    uf.save(str(upem_src), reorderTables=False)
    ufont = mp.open_input(upem_src)
    uplan = mp.make_plan(ufont, mp.ModifyConfig(), mp.Payload())
    check("B06 非2048計画", uplan.upem == 1000)

    # --- stab 共存 (B12) ---
    expect_error("B12 stab共存不可はTH073", mp.TH073,
                 lambda: mp.make_plan(font, mp.ModifyConfig(),
                                      mp.Payload(uses_stab=True, new_storage=1)))
    rplan = mp.make_plan(font, mp.ModifyConfig(stab_host_time="relocate"),
                         mp.Payload(uses_stab=True, new_storage=1))
    check("B12 stab relocate", rplan.stab_slot == rplan.base_storage,
          f"(slot={rplan.stab_slot})")

    # --- 非対応入力 (B01) ---
    for label, magic in [("OTTO", b"OTTO"), ("ttcf", b"ttcf"), ("wOF2", b"wOF2")]:
        bad = tmp / f"bad-{label}.ttf"
        bad.write_bytes(magic + b"\0" * 64)
        expect_error(f"B01 {label}はTH070", mp.TH070, lambda p=bad: mp.open_input(p))

    # --- 原子性 (B15) ---
    expect_error("B15 同一パスはTH073", mp.TH073,
                 lambda: mp.modify_file(src, src, mp.ModifyConfig(), mp.Payload()))
    check("B15 入力不変(最終)", sha(src) == src_hash)

    # --- 資源超過 (TH113) ---
    expect_error("B10 資源超過はTH113", mp.TH113,
                 lambda: mp.make_plan(font, mp.ModifyConfig(),
                                      mp.Payload(new_storage=70000)))


    # --- B05 SCALE付き複合 (合成) と head timestamp 保持 ---
    scaled = tmp / "scaled.ttf"
    cf = TTFont(str(src))
    cg = cf["glyf"][comp_before[0]]
    cg.components[0].transform = [[0.5, 0.0], [0.0, 0.5]]  # WE_HAVE_A_SCALE 相当
    cf.save(str(scaled), reorderTables=False)
    out3 = tmp / "scaled-append.ttf"
    mp.modify_file(scaled, out3, mp.ModifyConfig(mode="keep-append"),
                   mp.Payload(glyph_instr={gid_a: glyph_add}, new_storage=1))
    f3 = TTFont(str(out3), lazy=True)
    c0 = f3["glyf"][comp_before[0]].components[0]
    _scale = getattr(c0, "scale", None)
    if _scale is None and hasattr(c0, "transform"):
        _scale = (c0.transform[0][0], c0.transform[1][1])
    # fontTools は scale フラグを transform へ展開して保持するため、
    # 意味論的保持 (transform) で判定する。生フラグは TEST-REPORT 参照。
    check("B05 SCALE変換保持(合成)", _scale is not None and abs(_scale[0] - 0.5) < 0.01,
          f"(flags={hex(c0.flags)}, scale={_scale})")
    check("B13 head.modified保持",
          TTFont(str(out1), lazy=True)["head"].modified == font["head"].modified)
    check("I08 FreeType受理(scaled)", freetype_load(out3))
    # 生バイトで WE_HAVE_A_SCALE (0x0008) 保持を確認
    _gid = f3.getGlyphOrder().index(comp_before[0])
    _loca = f3["loca"].locations
    _glyf = mp.table_bytes(out3, "glyf")
    _flags, _cgid = struct.unpack(">HH", _glyf[_loca[_gid] + 10:_loca[_gid] + 14])
    check("B05 SCALE生フラグ保持", bool(_flags & 0x0008), f"(flags={hex(_flags)})")

    # --- 第3段階: gasp replace (M02) ---
    gasp_cfg = mp.ModifyConfig(mode="keep-append",
                               components={"gasp": "replace"})
    out_gasp = tmp / "gasp.ttf"
    mp.modify_file(src, out_gasp, gasp_cfg,
                   mp.Payload(glyph_instr={gid_a: glyph_add}, new_storage=1,
                              gasp=[(8, 0x0002), (0xFFFF, 0x000F)]))
    fg = TTFont(str(out_gasp), lazy=True)
    check("B08 gasp replace",
          fg["gasp"].version == 1
          and fg["gasp"].gaspRange == {8: 0x0002, 0xFFFF: 0x000F},
          f"(version={fg['gasp'].version}, range={fg['gasp'].gaspRange})")
    check("B08 gasp replaceチェックサム", checksum_ok(out_gasp))
    check("I08 FreeType受理(gasp)", freetype_load(out_gasp))
    # 既定 keep では gasp 生バイト保持
    check("B08 gasp既定keep保持",
          mp.table_bytes(out1, "gasp") == mp.table_bytes(src, "gasp"))
    expect_error("B08 gasp内容未指定はTH073", mp.TH073,
                 lambda: mp.modify_file(src, tmp / "gasp-none.ttf", gasp_cfg,
                                        mp.Payload(new_storage=1)))
    expect_error("B08 gasp behavior不正はTH073", mp.TH073,
                 lambda: mp.modify_file(src, tmp / "gasp-bad.ttf", gasp_cfg,
                                        mp.Payload(new_storage=1,
                                                   gasp=[(0xFFFF, 0x0010)])))

    # --- 第3段階: 可変フォント fvar 入力診断 (M08) ---
    var_src = tmp / "variable.ttf"
    vf = TTFont(str(src))
    from fontTools.ttLib.tables._f_v_a_r import table__f_v_a_r, Axis
    fvar = table__f_v_a_r()
    axis = Axis()
    axis.axisTag, axis.minValue, axis.defaultValue, axis.maxValue = \
        "wght", 100.0, 400.0, 900.0
    axis.flags, axis.axisNameID = 0, 256
    fvar.axes = [axis]
    fvar.instances = []
    vf["fvar"] = fvar
    vf.save(str(var_src), reorderTables=False)
    expect_error("B01 fvarはTH070", mp.TH070, lambda: mp.open_input(var_src))

    # --- 第3段階: XY_SCALE / 2x2 複合保持 (M06, 合成) ---
    for label, transform, flag in [
            ("XY_SCALE", [[0.5, 0.0], [0.0, 0.25]], 0x0040),
            ("2x2", [[0.5, 0.125], [-0.125, 0.5]], 0x0080)]:
        xf_src = tmp / f"xform-{label}.ttf"
        xf = TTFont(str(src))
        xf["glyf"][comp_before[0]].components[0].transform = transform
        xf.save(str(xf_src), reorderTables=False)
        xf_out = tmp / f"xform-{label}-append.ttf"
        mp.modify_file(xf_src, xf_out, mp.ModifyConfig(mode="keep-append"),
                       mp.Payload(glyph_instr={gid_a: glyph_add},
                                  new_storage=1))
        fx = TTFont(str(xf_out), lazy=True)
        _gid = fx.getGlyphOrder().index(comp_before[0])
        _loca = fx["loca"].locations
        _glyf = mp.table_bytes(xf_out, "glyf")
        _flags, _cgid = struct.unpack(
            ">HH", _glyf[_loca[_gid] + 10:_loca[_gid] + 14])
        _tr = fx["glyf"][comp_before[0]].components[0].transform
        _ok = bool(_flags & flag) and all(
            abs(_tr[i][j] - transform[i][j]) < 0.001
            for i in range(2) for j in range(2))
        check(f"B05 {label}保持(合成)", _ok,
              f"(flags={hex(_flags)}, transform={_tr})")
        check(f"I08 FreeType受理({label})", freetype_load(xf_out))

    # --- 第3段階: 実在1000 UPEMフォント (M04) ---
    noto = Path("/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf")
    if noto.exists():
        nsrc = tmp / "noto1000.ttf"
        shutil.copy(noto, nsrc)
        nfont = mp.open_input(nsrc)
        check("B06 実在1000UPEM入力", nfont["head"].unitsPerEm == 1000,
              f"(upem={nfont['head'].unitsPerEm})")
        ngid = mp.resolve_glyph(nfont, unicode_cp=0x41)
        nplan = mp.make_plan(nfont, mp.ModifyConfig(mode="keep-append"),
                             mp.Payload(new_storage=1, cvt=[50]))
        nout = tmp / "noto1000-append.ttf"
        mp.modify_file(nsrc, nout, mp.ModifyConfig(mode="keep-append"),
                       mp.Payload(prep=bytes([0x01]), cvt=[50],
                                  glyph_instr={ngid: glyph_add},
                                  new_storage=1))
        fn = TTFont(str(nout), lazy=True)
        check("B06 実在1000UPEM保持・計画",
              fn["head"].unitsPerEm == 1000 and nplan.upem == 1000
              and list(fn["cvt "].values)[-1] == 50
              and mp.cast_px(1000, 16, 1000) == 1024
              and mp.selector_band(1000) == 10,
              f"(base_cvt={nplan.base_cvt}, base_storage={nplan.base_storage})")
        check("B06 実在1000UPEMチェックサム", checksum_ok(nout))
        check("I08 FreeType受理(1000UPEM)", freetype_load(nout))
    else:
        check("B06 実在1000UPEM入力", False, "(NotoSans-Regular.ttf なし)")

    # --- 第3段階: HarfBuzz / OTS 受理 (M07) ---
    # HB は監査venvの uharfbuzz、OTS は kit/tools/ots-build で構築した
    # ots-sanitize 9.2.0 を使う。どちらも無ければ FAIL として記録する。
    import subprocess
    rev = Path(__file__).resolve().parent.parent
    hb_py = (rev.parent / "audit-rc64-pre6" / "repro" / "venv" / "bin"
             / "python")
    if hb_py.exists():
        hb_code = (
            "import uharfbuzz as hb,sys\n"
            "def shape(p):\n"
            "    font=hb.Font(hb.Face(open(p,'rb').read()))\n"
            "    buf=hb.Buffer(); buf.add_str('AV kerning 123')\n"
            "    buf.guess_segment_properties(); hb.shape(font,buf)\n"
            "    return [(i.codepoint,p.x_advance,p.y_advance,p.x_offset,"
            "p.y_offset) for i,p in zip(buf.glyph_infos,"
            "buf.glyph_positions)]\n"
            "outs=[shape(p) for p in sys.argv[1:]]\n"
            "print(outs); assert outs[0]==outs[1] and len(outs[0])>0\n")
        r = subprocess.run([str(hb_py), "-c", hb_code, str(src), str(out1)],
                           capture_output=True, text=True, timeout=120)
        check("I08 HarfBuzz整形一致(append)", r.returncode == 0,
              f"(exit={r.returncode})" if r.returncode else "")
    else:
        check("I08 HarfBuzz整形一致(append)", False,
              "(監査venv uharfbuzz なし)")
    ots = rev / "kit" / "tools" / "ots-build" / "build" / "ots-sanitize"
    if ots.exists():
        r = subprocess.run([str(ots), str(out1), str(tmp / "ots-out.ttf")],
                           capture_output=True, text=True, timeout=120)
        check("I08 OTS受理(append)", r.returncode == 0,
              f"(exit={r.returncode}, {r.stderr.strip()[:120]})"
              if r.returncode else "(ots-sanitize 9.2.0)")
    else:
        check("I08 OTS受理(append)", False, "(ots-sanitize 未構築)")

    # --- チェックサム不一致入力 (§1.4): 既定 TH070、明示許可時のみ継続 ---
    def dir_entry(data: bytes, tag: str) -> int:
        num = struct.unpack(">H", data[4:6])[0]
        for i in range(num):
            if data[12 + 16 * i:16 + 16 * i].decode("latin-1") == tag:
                return 12 + 16 * i
        raise AssertionError(tag)

    orig = src.read_bytes()

    # (a) ディレクトリ側チェックサムフィールド破損
    bad_dir = bytearray(orig)
    bad_dir[dir_entry(orig, "name") + 4] ^= 0xFF
    bad_dir_path = tmp / "bad-dir-checksum.ttf"
    bad_dir_path.write_bytes(bytes(bad_dir))
    expect_error("B01 ディレクトリチェックサム不一致はTH070", mp.TH070,
                 lambda: mp.open_input(bad_dir_path))
    check("B01 チェックサム不一致は明示許可で継続",
          mp.open_input(bad_dir_path,
                        allow_checksum_mismatch=True)["head"].unitsPerEm
          == font["head"].unitsPerEm)

    # (b) テーブル実データ破損 (name 内1バイト。構造は読める)
    bad_data = bytearray(orig)
    _e = dir_entry(orig, "name")
    _off, _len = struct.unpack(">II", orig[_e + 8:_e + 16])
    bad_data[_off + _len - 1] ^= 0xFF
    bad_data_path = tmp / "bad-table-checksum.ttf"
    bad_data_path.write_bytes(bytes(bad_data))
    expect_error("B01 テーブルチェックサム不一致はTH070", mp.TH070,
                 lambda: mp.open_input(bad_data_path))
    expect_error("B01 許可なしmodify_fileもTH070", mp.TH070,
                 lambda: mp.modify_file(bad_data_path, tmp / "bad-out.ttf",
                                        mp.ModifyConfig(),
                                        mp.Payload(new_storage=1)))
    check("B01 チェックサム不一致失敗時に部分出力なし",
          not (tmp / "bad-out.ttf").exists())
    allow_out = tmp / "checksum-allowed.ttf"
    mp.modify_file(bad_data_path, allow_out,
                   mp.ModifyConfig(mode="keep-append",
                                   allow_checksum_mismatch=True),
                   mp.Payload(glyph_instr={gid_a: glyph_add}, new_storage=1))
    check("B01 許可継続時は出力チェックサム再計算",
          checksum_ok(allow_out) and freetype_load(allow_out))

    # (c) head.checkSumAdjustment のみの不一致は検証対象外 (§1.4)
    bad_adj = bytearray(orig)
    _e = dir_entry(orig, "head")
    _off = struct.unpack(">I", orig[_e + 8:_e + 12])[0]
    bad_adj[_off + 8] ^= 0xFF
    bad_adj_path = tmp / "bad-adjustment.ttf"
    bad_adj_path.write_bytes(bytes(bad_adj))
    check("B01 checkSumAdjustmentのみ不一致は対象外",
          mp.open_input(bad_adj_path)["head"].unitsPerEm
          == font["head"].unitsPerEm)

    # (d) オフセット範囲外は構造破損であり、許可があっても TH070
    bad_off = bytearray(orig)
    _e = dir_entry(orig, "name")
    bad_off[_e + 8:_e + 12] = struct.pack(">I", len(orig) + 4096)
    bad_off_path = tmp / "bad-offset.ttf"
    bad_off_path.write_bytes(bytes(bad_off))
    expect_error("B01 オフセット範囲外は許可あってもTH070", mp.TH070,
                 lambda: mp.open_input(bad_off_path,
                                       allow_checksum_mismatch=True))

    failed = [r for r in RESULTS if not r[1]]
    print(f"\n{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS, {len(failed)} FAIL")
    shutil.rmtree(tmp, ignore_errors=True)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
