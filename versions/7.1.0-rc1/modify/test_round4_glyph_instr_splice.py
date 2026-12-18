#!/usr/bin/env python3
"""round4: Modify グリフ命令総量 32,768..65,535B の splice 境界テスト。

reports/round4-unintegrated.md の残件: glyf instructionLength は
uint16 で 65,535 ちょうどまで仕様上受理が正だが、fontTools が
単純・複合とも符号付き '>h' で pack するため Modify は未捕捉
struct.error で落ちていた。Standalone fullfont.py の splice
(空プログラムで compile し '>H' 長 + 命令列を差し込む) を
modify_proto へ移植したことの境界固定。

読み戻し検証は TTFont のグリフ展開を使わない。fontTools の
decompile 側も '>h' unpack なので 32,768B 超は負長になり
命令列・座標が壊れて見える (生成側の問題ではない)。代わりに
生 sfnt の loca/glyf を uint16 で解析し、FreeType pedantic
実行で受理を確認する。
"""
from __future__ import annotations

import ctypes
import hashlib
import struct
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import modify_proto as mp
from fontTools.ttLib import TTFont

SRC = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
RESULTS: list[tuple[str, bool, str]] = []
# SVTCA[x] の反復。スタック・座標に影響せず、65,535 回実行しても
# FreeType 総命令数上限 (1M) に遠く届かない。
NOP = b"\x01"


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def tables(data: bytes) -> dict[str, tuple[int, int]]:
    num = struct.unpack(">H", data[4:6])[0]
    out = {}
    for i in range(num):
        off = 12 + 16 * i
        tag = data[off:off + 4].decode("latin-1")
        _cs, offset, length = struct.unpack(">III", data[off + 4:off + 16])
        out[tag] = (offset, length)
    return out


def raw_glyph_instructions(path: Path, gid: int) -> bytes:
    """生 glyf から対象グリフの命令列を uint16 長で取り出す。"""
    data = path.read_bytes()
    tab = tables(data)
    head_off, _ = tab["head"]
    index_to_loc = struct.unpack(">h", data[head_off + 50:head_off + 52])[0]
    loca_off, loca_len = tab["loca"]
    if index_to_loc == 0:
        locs = [2 * v for v in struct.unpack(
            f">{loca_len // 2}H", data[loca_off:loca_off + loca_len])]
    else:
        locs = list(struct.unpack(
            f">{loca_len // 4}I", data[loca_off:loca_off + loca_len]))
    glyf_off, _ = tab["glyf"]
    start = glyf_off + locs[gid]
    end = glyf_off + locs[gid + 1]
    if locs[gid] == locs[gid + 1]:
        return b""
    contours = struct.unpack(">h", data[start:start + 2])[0]
    pos = start + 10  # glyph header
    if contours > 0:
        pos += 2 * contours  # endPtsOfContours
    elif contours < 0:
        have_instructions = False
        while True:
            flags, _glyph_index = struct.unpack(">HH", data[pos:pos + 4])
            pos += 4
            pos += 4 if flags & 0x0001 else 2  # ARG_1_AND_2_ARE_WORDS
            if flags & 0x0008:    # WE_HAVE_A_SCALE
                pos += 2
            elif flags & 0x0040:  # WE_HAVE_AN_X_AND_Y_SCALE
                pos += 4
            elif flags & 0x0080:  # WE_HAVE_A_TWO_BY_TWO
                pos += 8
            # WE_HAVE_INSTRUCTIONS は最終コンポーネントにのみ付く
            have_instructions = have_instructions or bool(flags & 0x0100)
            if not flags & 0x0020:  # MORE_COMPONENTS
                break
        if not have_instructions:
            return b""
    else:
        return b""
    length = struct.unpack(">H", data[pos:pos + 2])[0]
    instr = data[pos + 2:pos + 2 + length]
    assert pos + 2 + length <= end, (pos, length, end)
    return instr


def checksum_ok(path: Path) -> bool:
    data = path.read_bytes()
    padded = data + b"\0" * ((4 - len(data) % 4) % 4)
    total = 0
    for i in range(0, len(padded), 4):
        total = (total + struct.unpack(">I", padded[i:i + 4])[0]) & 0xFFFFFFFF
    return total == 0xB1B0AFBA


def freetype_load_pedantic(path: Path, cp: int) -> bool:
    ft = ctypes.CDLL("libfreetype.so.6")
    lib = ctypes.c_void_p()
    if ft.FT_Init_FreeType(ctypes.byref(lib)) != 0:
        return False
    face = ctypes.c_void_p()
    if ft.FT_New_Face(lib, str(path).encode(), 0, ctypes.byref(face)) != 0:
        ft.FT_Done_FreeType(lib)
        return False
    ok = ft.FT_Set_Pixel_Sizes(face, 0, 16) == 0
    ok = ok and ft.FT_Load_Char(face, cp, 0x80) == 0  # FT_LOAD_PEDANTIC
    ft.FT_Done_Face(face)
    ft.FT_Done_FreeType(lib)
    return ok


def max_size_of_instructions(path: Path) -> int:
    data = path.read_bytes()
    off, _ = tables(data)["maxp"]
    # maxp 1.0: maxSizeOfInstructions は offset 26 の uint16
    return struct.unpack(">H", data[off + 26:off + 28])[0]


def main() -> int:
    src = Path(SRC)
    src_hash = hashlib.sha256(src.read_bytes()).hexdigest()
    font = TTFont(SRC)
    order = font.getGlyphOrder()
    cmap = font.getBestCmap()
    targets = {}
    for cp, label in ((0x41, "simple A"), (0xC0, "composite Agrave")):
        gid = order.index(cmap[cp])
        glyph = font["glyf"][cmap[cp]]
        existing = (len(glyph.program.getBytecode())
                    if hasattr(glyph, "program") else 0)
        targets[label] = (cp, gid, existing)
        check(f"前提 {label} 形状",
              glyph.isComposite() == (cp == 0xC0),
              f"(gid={gid} contours={glyph.numberOfContours} "
              f"existing={existing})")

    tmp = Path(tempfile.mkdtemp(prefix="modify-splice-test-"))
    seq = 0

    def run(label, cp, gid, mode, added_len):
        nonlocal seq
        seq += 1
        out = tmp / f"out{seq}.ttf"
        cfg = mp.ModifyConfig(mode="keep-append",
                              components={"glyph_instr": mode})
        payload = mp.Payload(glyph_instr={gid: NOP * added_len})
        mp.modify_file(src, out, cfg, payload)
        return out

    # Replace: 総量そのものが境界。32,767 (stock) / 32,768 (splice
    # 下限) / 65,535 (uint16 上限) を単純・複合とも固定する。
    for label, (cp, gid, _existing) in targets.items():
        for total in (32767, 32768, 65535):
            out = run(label, cp, gid, "replace", total)
            raw = raw_glyph_instructions(out, gid)
            check(f"Replace {label} 総量{total}B 生glyf一致",
                  raw == NOP * total, f"(raw={len(raw)})")
            check(f"Replace {label} 総量{total}B チェックサム",
                  checksum_ok(out))
            if total == 65535:
                check(f"Replace {label} maxSizeOfInstructions=65535",
                      max_size_of_instructions(out) == 65535,
                      f"({max_size_of_instructions(out)})")
                check(f"Replace {label} 総量65535B FreeType pedantic",
                      freetype_load_pedantic(out, cp))

    # Keep+Append: 総量 = 既存 + GS_INIT(42) + 追加。
    for label, (cp, gid, existing) in targets.items():
        old = b""
        if existing:
            glyph = font["glyf"][cmap[cp]]
            old = glyph.program.getBytecode()
        for total in (32768, 65535):
            added = total - existing - len(mp.GS_INIT)
            out = run(label, cp, gid, "keep-append", added)
            raw = raw_glyph_instructions(out, gid)
            check(f"Keep+Append {label} 総量{total}B 生glyf一致",
                  raw == old + mp.GS_INIT + NOP * added,
                  f"(existing={existing} added={added} raw={len(raw)})")
            check(f"Keep+Append {label} 総量{total}B チェックサム",
                  checksum_ok(out))
            if total == 65535:
                check(f"Keep+Append {label} 総量65535B FreeType pedantic",
                      freetype_load_pedantic(out, cp))

    # 超過は従来どおり診断であり、splice で握り潰さない。
    cp, gid, existing = targets["simple A"]
    for name, mode, added, code in (
            ("Replace 追加65536B は TH111", "replace", 65536, mp.TH111),
            ("Keep+Append 総量65536B は TH113", "keep-append",
             65536 - existing - len(mp.GS_INIT), mp.TH113)):
        out = tmp / f"reject-{code}.ttf"
        cfg = mp.ModifyConfig(mode="keep-append",
                              components={"glyph_instr": mode})
        try:
            mp.modify_file(src, out, cfg,
                           mp.Payload(glyph_instr={gid: NOP * added}))
        except mp.ModifyError as e:
            check(name, e.code == code and not out.exists(),
                  f"({e.code}: {e.message})")
        except Exception as e:  # noqa: BLE001
            check(name, False, f"(想定外例外 {type(e).__name__}: {e})")
        else:
            check(name, False, "(エラーにならなかった)")

    check("入力ファイル不変",
          hashlib.sha256(src.read_bytes()).hexdigest() == src_hash)

    fails = [r for r in RESULTS if not r[1]]
    print(f"{'FAIL' if fails else 'PASS'} round4-glyph-instr-splice "
          f"({len(RESULTS) - len(fails)}/{len(RESULTS)})")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
