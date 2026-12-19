#!/usr/bin/env python3
"""コンパイラ第二弾 B: Modify replace モード TH073 範囲の緩和テスト。

仕様5.7.6.1 は「静的走査で参照の無さを証明できない場合は TH073」と
定める。従来実装は保持命令があれば一律 TH073 だった。本テストは
modify_proto._check_orphan_references の証明範囲を固定する:

- 保持コード (非対象グリフ / keep-append 対象の旧命令 / 保持 prep /
  保持 fpgm / 輪郭数0埋め込み) を実デコードし、置換される fpgm への
  CALL/LOOPCALL、置換される cvt への CVT 参照命令、Storage 割当が
  0 へ戻る場合の WS/RS が無ければ受理する。
- 参照がある場合・証明不能 (IDEF/予約 opcode/切断 PUSH/FDEF 衝突等)
  は従来どおり TH073。
- PUSH オペランド値が opcode 値と一致しても参照とみなさない。
- 実フォント (DejaVu/Noto/Liberation) の部分 replace は参照が残る
  ため TH073 のまま。参照グリフを全て対象に含め、参照なしグリフを
  保持する replace は成功し、保持命令バイト列・チェックサム・OTS・
  FreeType を検証する。
"""
from __future__ import annotations

import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import modify_proto as mp  # noqa: E402
import vtlib  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402
from fontTools.ttLib.tables import ttProgram  # noqa: E402

RESULTS = []
ROOT = Path(__file__).parent.parent
DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
NOTO = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
LIBERATION = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"

SVTCA_X = bytes([0x01])
# 保持コードとして安全な列: PUSH オペランドに CALL(0x2B)/RCVT(0x45)/
# WS(0x42) の値を含むが、実デコードでは参照ではない。MDRP は CVT を
# 参照しない。末尾 SVTCA[x]。
CLEAN = bytes([0xB2, 0x2B, 0x45, 0x42, 0x21, 0x21, 0x21, 0xC0, 0x01])


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def expect_th073(name, fn):
    try:
        fn()
    except mp.ModifyError as e:
        check(name, e.code == mp.TH073, f"({e.code}: {e.message[:110]})")
    except Exception as e:  # noqa: BLE001
        check(name, False, f"(想定外 {type(e).__name__}: {e})")
    else:
        check(name, False, "(エラーにならなかった)")


def checksum_ok(path):
    data = Path(path).read_bytes()
    padded = data + b"\0" * ((4 - len(data) % 4) % 4)
    total = 0
    for i in range(0, len(padded), 4):
        total = (total + struct.unpack(">I", padded[i:i + 4])[0]) \
            & 0xFFFFFFFF
    return total == 0xB1B0AFBA


def stripped_font(tmp, name="stripped.ttf", keep_tables=()):
    """DejaVu から既存命令を全除去した合成入力を作る。"""
    f = TTFont(DEJAVU)
    for tag in ("fpgm", "prep", "cvt "):
        if tag in f and tag not in keep_tables:
            del f[tag]
    for gname in f.getGlyphOrder():
        g = f["glyf"][gname]
        if hasattr(g, "program"):
            g.program = ttProgram.Program()
        if g.isComposite():
            for c in g.components:
                c.flags &= ~0x0100
    f["maxp"].maxStorage = 8
    f["maxp"].maxFunctionDefs = 0
    path = tmp / name
    f.save(str(path), reorderTables=False)
    return path


def inject(path, out, glyph_bc=None, prep_bc=None, fpgm_bc=None):
    """合成入力へ保持コード候補を注入する。"""
    f = TTFont(str(path))
    order = f.getGlyphOrder()
    for gname, bc in (glyph_bc or {}).items():
        g = f["glyf"][gname]
        prog = ttProgram.Program()
        prog.fromBytecode(bc)
        g.program = prog
        if g.isComposite() and g.components:
            g.components[-1].flags |= 0x0100
    for tag, bc in (("prep", prep_bc), ("fpgm", fpgm_bc)):
        if bc is None:
            continue
        if tag not in f:
            mod = __import__(
                "fontTools.ttLib.tables._p_r_e_p" if tag == "prep"
                else "fontTools.ttLib.tables._f_p_g_m",
                fromlist=["x"])
            f[tag] = getattr(
                mod, "table__p_r_e_p" if tag == "prep"
                else "table__f_p_g_m")()
        prog = ttProgram.Program()
        prog.fromBytecode(bc)
        f[tag].program = prog
    f.save(str(out), reorderTables=False)
    order = TTFont(str(out), lazy=True).getGlyphOrder()
    return {n: order.index(n) for n in ("A", "B", "H")}


def run_case(tmp, label, src, config, payload):
    out = tmp / f"{label}.ttf"
    mp.modify_file(src, out, config, payload)
    return out


def test_synthetic(tmp):
    base = stripped_font(tmp)
    gid = inject(base, tmp / "ids.ttf")
    a, b = gid["A"], gid["B"]
    full = mp.ModifyConfig(mode="replace")

    # 参照なし保持コード (PUSH オペランドの opcode 値含む) は受理
    src = tmp / "clean.ttf"
    inject(base, src, glyph_bc={"B": CLEAN})
    out = run_case(tmp, "clean-out", src, full,
                   mp.Payload(prep=SVTCA_X, cvt=[7],
                              glyph_instr={a: SVTCA_X}, new_storage=2))
    fo = TTFont(str(out), lazy=True)
    check("参照なし保持グリフで full replace 受理",
          fo["glyf"]["B"].program.getBytecode() == CLEAN
          and list(fo["cvt "].values) == [7] and checksum_ok(out))

    # 参照ありは各クラスとも TH073 維持
    cases = {
        "CALL": bytes([0xB0, 0, 0x2B]),
        "LOOPCALL": bytes([0xB1, 1, 0, 0x2A]),
        "RCVT": bytes([0xB0, 0, 0x45, 0x21]),
        "WCVTP": bytes([0xB1, 0, 0, 0x44]),
        "WCVTF": bytes([0xB1, 0, 0, 0x70]),
        "MIAP": bytes([0xB1, 0, 0, 0x3E]),
        "MIRP": bytes([0xB1, 0, 0, 0xE0]),
        "DELTAC1": bytes([0xB0, 0, 0x73]),
        "WS(storage戻り)": bytes([0xB1, 0, 0, 0x42]),
        "RS(storage戻り)": bytes([0xB0, 0, 0x43, 0x21]),
        "IDEF": bytes([0xB0, 0x28, 0x89, 0x2D]),
        "予約opcode": bytes([0x28]),
        "DEBUG": bytes([0xB0, 0, 0x4F]),
        "GETVARIATION": bytes([0x91, 0x21]),
        "切断PUSHB": bytes([0xB2, 0x01]),
        "切断NPUSHW": bytes([0x41, 0x02, 0x00]),
        # compiler4: 確定IDが新規範囲外の保持FDEFは受理する。
        # ここでは証明不能形 (MPPEM;FDEF) を TH073 として固定する。
        "保持内FDEF証明不能": bytes([0x4B, 0x2C, 0x01, 0x2D]),
        "対応なしENDF": bytes([0x2D]),
        "未閉FDEF": bytes([0xB0, 0, 0x2C, 0x01]),
    }
    for label, bc in cases.items():
        src = tmp / f"bad-{label}.ttf"
        inject(base, src, glyph_bc={"B": bc})
        expect_th073(f"保持グリフ {label} は TH073",
                     lambda s=src: run_case(
                         tmp, "bad-out", s, full,
                         mp.Payload(glyph_instr={a: SVTCA_X})))

    # 保持 prep の CALL も止める (fpgm replace + prep keep-append)
    src = tmp / "prep-call.ttf"
    inject(base, src, prep_bc=bytes([0xB0, 0, 0x2B]))
    expect_th073("保持 prep の CALL は TH073",
                 lambda: run_case(
                     tmp, "prep-call-out", src,
                     mp.ModifyConfig(mode="replace",
                                     components={"prep": "keep-append"}),
                     mp.Payload(glyph_instr={a: SVTCA_X})))

    # keep-append 対象グリフの旧命令も保持コード (従来判定の穴)
    src = tmp / "target-call.ttf"
    inject(base, src, glyph_bc={"A": bytes([0xB0, 0, 0x2B])})
    expect_th073("keep-append 対象の旧 CALL は TH073",
                 lambda: run_case(
                     tmp, "target-call-out", src,
                     mp.ModifyConfig(
                         mode="replace",
                         components={"glyph_instr": "keep-append",
                                     "cvt": "keep-append"}),
                     mp.Payload(glyph_instr={a: SVTCA_X})))

    # 保持 fpgm 本体の CVT 参照も止める (従来判定の穴)
    src = tmp / "fpgm-rcvt.ttf"
    inject(base, src, fpgm_bc=bytes([0xB0, 0, 0x2C, 0xB0, 0, 0x45,
                                     0x21, 0x2D]))
    expect_th073("保持 fpgm 内 RCVT + cvt replace は TH073",
                 lambda: run_case(
                     tmp, "fpgm-rcvt-out", src,
                     mp.ModifyConfig(mode="keep-append",
                                     components={"cvt": "replace",
                                                 "prep": "replace",
                                                 "glyph_instr": "replace"}),
                     mp.Payload(glyph_instr={a: SVTCA_X})))

    # 保持 fpgm が CVT 参照なしなら cvt replace 受理
    src = tmp / "fpgm-clean.ttf"
    inject(base, src, fpgm_bc=bytes([0xB0, 0, 0x2C, 0x01, 0x2D]),
           glyph_bc={"B": CLEAN})
    out = run_case(tmp, "fpgm-clean-out", src,
                   mp.ModifyConfig(mode="keep-append",
                                   components={"cvt": "replace",
                                               "prep": "replace",
                                               "glyph_instr": "replace"}),
                   mp.Payload(cvt=[9], glyph_instr={a: SVTCA_X}))
    check("保持 fpgm 参照なしで cvt replace 受理", checksum_ok(out))

    # WS 保持でも Storage が戻らなければ受理 (prep keep-append)
    src = tmp / "ws-kept.ttf"
    inject(base, src, glyph_bc={"B": bytes([0xB1, 0, 0, 0x42])})
    out = run_case(tmp, "ws-kept-out", src,
                   mp.ModifyConfig(mode="replace",
                                   components={"prep": "keep-append"}),
                   mp.Payload(glyph_instr={a: SVTCA_X}, new_storage=2))
    fo = TTFont(str(out), lazy=True)
    check("WS 保持 + Storage 非リセットは受理",
          fo["maxp"].maxStorage >= 8 and checksum_ok(out),
          f"(maxStorage={fo['maxp'].maxStorage})")

    # 輪郭数0埋め込み命令も保持コードとして走査する (CALL は TH073)
    f = TTFont(str(base))
    order = f.getGlyphOrder()
    space = f.getBestCmap()[0x20]
    instr = bytes([0xB0, 0, 0x2B])
    raw = struct.pack(">hhhhh", 0, 0, 0, 0, 0) \
        + struct.pack(">H", len(instr)) + instr
    raw += b"\0" * ((4 - len(raw) % 4) % 4)
    f["glyf"][space].compile = (
        lambda glyfTable, recalcBBoxes=True, boundsDone=None,
        raw=raw: raw)
    src = tmp / "embedded-call.ttf"
    f.save(str(src), reorderTables=False)
    expect_th073("輪郭数0埋め込み CALL は TH073",
                 lambda: run_case(
                     tmp, "embedded-call-out", src, full,
                     mp.Payload(glyph_instr={a: SVTCA_X})))

    # MIRP 保持でも cvt が残れば受理 (fpgm のみ replace)
    src = tmp / "mirp-kept.ttf"
    inject(base, src, glyph_bc={"B": bytes([0xB1, 0, 0, 0xE0])})
    out = run_case(tmp, "mirp-kept-out", src,
                   mp.ModifyConfig(mode="keep-append",
                                   components={"fpgm": "replace",
                                               "prep": "replace",
                                               "glyph_instr": "replace"}),
                   mp.Payload(glyph_instr={a: SVTCA_X}))
    check("MIRP 保持 + cvt keep-append は受理", checksum_ok(out))


# --- 実フォント --------------------------------------------------------

_CALL = {0x2A, 0x2B}
_CVT = ({0x3E, 0x3F, 0x44, 0x45, 0x70, 0x73, 0x74, 0x75}
        | set(range(0xE0, 0x100)))
_STORAGE = {0x42, 0x43}


def _opcodes(bc):
    out, i = set(), 0
    while i < len(bc):
        op = bc[i]
        i += 1
        out.add(op)
        if 0xB0 <= op <= 0xB7:
            i += op - 0xAF
        elif 0xB8 <= op <= 0xBF:
            i += 2 * (op - 0xB7)
        elif op == 0x40:
            i += 1 + bc[i]
        elif op == 0x41:
            i += 1 + 2 * bc[i]
    return out


def classify(path):
    """(参照あり gid 集合, 参照なし命令あり gid 集合) を独立走査で返す。"""
    f = mp.open_input(path)
    embedded = mp._embedded_zero_contour(f)
    referencing, clean = set(), set()
    for gid, name in enumerate(f.getGlyphOrder()):
        g = f["glyf"][name]
        bc = embedded[gid][12:] if gid in embedded else (
            g.program.getBytecode() if hasattr(g, "program") else b"")
        if not bc:
            continue
        if _opcodes(bc) & (_CALL | _CVT | _STORAGE | {0x89, 0x2C}):
            referencing.add(gid)
        else:
            clean.add(gid)
    return f, referencing, clean


def test_real_fonts(tmp):
    for label, path in (("DejaVu", DEJAVU), ("Noto", NOTO),
                        ("Liberation", LIBERATION)):
        if not Path(path).exists():
            check(f"{label} 実フォント存在", False, f"({path} なし)")
            continue
        f, referencing, clean = classify(path)
        order = f.getGlyphOrder()
        gid_h = order.index("H")
        # 一部グリフのみ対象の full replace は参照が残り TH073 のまま
        expect_th073(
            f"{label} 部分 replace (H のみ) は TH073",
            lambda p=path, g=gid_h: mp.modify_file(
                p, tmp / "partial.ttf", mp.ModifyConfig(mode="replace"),
                mp.Payload(glyph_instr={g: SVTCA_X})))
        # 参照グリフを全て対象 (空列で明示除去) にし、参照なし
        # グリフを保持する replace は成功する
        out = tmp / f"{label}-replace.ttf"
        mp.modify_file(
            path, out,
            mp.ModifyConfig(mode="replace",
                            components={"cvt": "keep-append"}),
            mp.Payload(prep=SVTCA_X,
                       glyph_instr={g: b"" for g in referencing}))
        fo = TTFont(str(out), lazy=True)
        retained_ok = all(
            (fo["glyf"][order[g]].program.getBytecode()
             if hasattr(fo["glyf"][order[g]], "program") else b"")
            == (f["glyf"][order[g]].program.getBytecode()
                if hasattr(f["glyf"][order[g]], "program") else b"")
            for g in clean)
        check(f"{label} 参照全対象 replace 成功 "
              f"(対象{len(referencing)}/保持{len(clean)})",
              checksum_ok(out) and retained_ok
              and fo.getGlyphOrder() == order
              and fo["head"].unitsPerEm == f["head"].unitsPerEm
              and fo.getBestCmap() == f.getBestCmap())
        ots = ROOT / "kit/tools/ots-build/build/ots-sanitize"
        if ots.is_file():
            r = subprocess.run([str(ots), str(out)],
                               capture_output=True, text=True)
            check(f"{label} replace 出力 OTS 受理", r.returncode == 0,
                  r.stdout.strip()[:80])
        else:
            check(f"{label} replace 出力 OTS 受理", False,
                  "(ots-sanitize なし: 未検証)")
        # FreeType: 保持グリフ標本と H がエラーなく描画できる
        vtlib.FTRUN = str(ROOT / "kit" / "patched" / "ftrun")
        sample = sorted(clean)[:10] + [gid_h]
        errs = []
        for gid in sample:
            for ppem in (12, 32):
                r, _ = vtlib.run(str(out), ppem=ppem, interp=35,
                                 flags=vtlib.NOAUTO | 0x80, gids=(gid,))
                if r[0]["err"]:
                    errs.append((gid, ppem, r[0]["err"]))
        check(f"{label} replace 出力 FreeType err=0", not errs,
              f"({errs[:3]})")


def test_cli_derived(tmp):
    """参照なしグリフだけ残した派生 DejaVu へ CLI 部分 replace。"""
    _f, referencing, clean = classify(DEJAVU)
    f = TTFont(DEJAVU)
    order = f.getGlyphOrder()
    for gid in referencing:
        g = f["glyf"][order[gid]]
        if hasattr(g, "program"):
            g.program = ttProgram.Program()
        if g.isComposite():
            for c in g.components:
                c.flags &= ~0x0100
    derived = tmp / "dejavu-clean-only.ttf"
    f.save(str(derived), reorderTables=False)
    out = tmp / "dejavu-clean-replace.ttf"
    r = subprocess.run(
        [sys.executable, str(ROOT / "truesharp.py"),
         str(ROOT / "examples/hint-H.tsharp"),
         "--input-font", str(derived), "-o", str(out),
         "--mode", "replace"],
        capture_output=True, text=True)
    check("CLI 部分 replace (保持は参照なしのみ) 成功",
          r.returncode == 0 and checksum_ok(out),
          (r.stdout + r.stderr).strip()[:120])
    if r.returncode != 0:
        return
    # 保持グリフの描画点列が派生入力と一致する (prep 置換後も)
    vtlib.FTRUN = str(ROOT / "kit" / "patched" / "ftrun")
    diff = err = 0
    for gid in sorted(clean):
        for ppem in (12, 32):
            r0, _ = vtlib.run(str(derived), ppem=ppem, interp=35,
                              flags=vtlib.NOAUTO | 0x80, gids=(gid,))
            r1, _ = vtlib.run(str(out), ppem=ppem, interp=35,
                              flags=vtlib.NOAUTO | 0x80, gids=(gid,))
            if r0[0]["err"] or r1[0]["err"]:
                err += 1
            elif r0[0]["pts"] != r1[0]["pts"]:
                diff += 1
    check(f"保持{len(clean)}グリフ点列一致 (ppem12/32)",
          diff == 0 and err == 0, f"(diff={diff} err={err})")
    ots = ROOT / "kit/tools/ots-build/build/ots-sanitize"
    if ots.is_file():
        r = subprocess.run([str(ots), str(out)],
                           capture_output=True, text=True)
        check("CLI replace 出力 OTS 受理", r.returncode == 0)


def main():
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        test_synthetic(tmp)
        test_real_fonts(tmp)
        test_cli_derived(tmp)
    fails = [r for r in RESULTS if not r[1]]
    print(f"\n{len(RESULTS) - len(fails)}/{len(RESULTS)} PASS, "
          f"{len(fails)} FAIL")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
