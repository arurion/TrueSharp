#!/usr/bin/env python3
"""TrueSharp rc64 Modify Profile 最小プロトタイプ。

modify-profile.md の規則のうち、フォント入出力まわりを fontTools で実装する。
True# コンパイラ本体は含まない。生成コードは Payload としてバイト列で受け取る。

対応: B01-B15 の入出力・保持・オフセット・原子性まわり (gasp replace 含む)。
未対応: True# ソースのコンパイル、セレクタ抽出、孤立参照の完全な静的証明
        (保守的に TH073 で止める)。HarfBuzz/OTS 受理はテスト側で検証する。
"""
from __future__ import annotations

import hashlib
import os
import struct
import tempfile
from array import array
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import ttProgram

# --- 診断 -----------------------------------------------------------------

class ModifyError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(f"{code}: {message}")
        self.code = code
        self.message = message

TH069 = "TH069"  # EmptyGlyphSideEffectDisallowed (輪郭数0単純グリフへの命令)
TH070 = "TH070"  # UnsupportedFontProfile
TH071 = "TH071"  # GlyphMappingNotFound
TH072 = "TH072"  # AmbiguousGlyphMapping
TH073 = "TH073"  # ModifyProfileConflict
TH105 = "TH105"  # CvtOverflow (プログラム自体の CVT 数超過)
TH110 = "TH110"  # FunctionDefOverflow (プログラム自体の FDEF 数超過)
TH111 = "TH111"  # BytecodeOverflow (追加命令長自体の超過)
TH113 = "TH113"  # ModifyOffsetOverflow (オフセット配置でのみ超過)
TH116 = "TH116"  # StorageWriteViolation

# --- Graphics State 正規初期化列 (仕様5.7.7.3、7.1.0-rc1 errata) --------
# RestoreDefaultGS (5.3節3項・5.5.3節8項) と同一の42バイト列。
# PUSHB[0]=0xB0 (1要素), SVTCA[1]=0x01, RTG=0x18, FLIPON=0x4D,
# SZPS=0x16, SLOOP=0x17, SDB=0x5E, SDS=0x5F, SMD=0x1A, SCVTCI=0x1D,
# SSWCI=0x1E, SSW=0x1F, SRP0=0x10, SRP1=0x11, SRP2=0x12,
# SCANCTRL=0x85, SCANTYPE=0x8D。
# rc64凍結版の29バイト列 (PUSHB[1]/PUSHW[1]表記、SCVTCI=1、SSWCI=1、
# RTDG) は誤りであり、7.1.0-rc1で本列へ是正した (errata記録参照)。
GS_INIT = bytes.fromhex(
    "01 18 4d"
    " b0 01 16 b0 01 17 b0 09 5e b0 03 5f b0 40 1a b0 44 1d"
    " b0 00 1e b0 00 1f b0 00 10 b0 00 11 b0 00 12 b0 00 85 b0 00 8d")
assert len(GS_INIT) == 42

REQUIRED_TABLES = ["head", "maxp", "hhea", "hmtx", "cmap", "glyf", "loca", "post"]
SUPPORTED_SFNT = {"\x00\x01\x00\x00", "true", "typ1"}
UNSUPPORTED_TAGS = {"CFF ", "CFF2", "fvar"}


@dataclass
class Payload:
    """True# コンパイラが生成したコード断片 (オフセット適用前)。"""
    fpgm: bytes = b""                 # FDEF 群 (関数番号は 0 起点の相対値ではなく
                                      # 呼び出し側で BaseFDEF 適用済みを想定する場合は
                                      # fpgm_preoffset=True)
    prep: bytes = b""
    cvt: list[int] = field(default_factory=list)
    # gid -> 命令列。輪郭数0の単純グリフへの実効追加は TH069
    # (replace の空列のみ受理。keep-append は GS 初期化列分も数える)。
    glyph_instr: dict[int, bytes] = field(default_factory=dict)
    # gasp replace 内容: [(rangeMaxPPEM, behavior), ...]。None は未指定
    # (replace 指定と矛盾するため TH073)、空リストは gasp テーブル削除。
    gasp: list[tuple[int, int]] | None = None
    new_functions: int = 0
    new_storage: int = 0
    uses_stab: bool = False
    max_stack: int = 0
    max_twilight: int = 0
    # ソースで明示指定された場合のみ保持規則の例外として上書きする。
    # metrics: gid -> (advance, lsb)。kerning: [(左gid, 右gid, 値funits)]
    metrics: dict[int, tuple[int, int]] = field(default_factory=dict)
    kerning: list[tuple[int, int, int]] = field(default_factory=list)


@dataclass
class ModifyConfig:
    mode: str = "keep-append"          # "replace" | "keep-append"
    components: dict[str, str] = field(default_factory=dict)
    stab_host_time: str = "forbid"     # "forbid" | "relocate"
    # チェックサム不一致のみで構造が読める入力の継続許可 (§1.4)。
    # 設定プロファイルで明示された場合のみ True にする。既定は不許可。
    allow_checksum_mismatch: bool = False
    # Baseline/CapHeight 帯域半幅の明示指定 (funits、仕様3.6.1-9)。
    # None は UPEM 比例式。指定時は非負整数でなければならない。
    selector_band: int | None = None

    def component_mode(self, name: str) -> str:
        if name in self.components:
            return self.components[name]
        if name == "gasp":
            return "keep"
        return self.mode


@dataclass
class Plan:
    upem: int
    base_fdef: int
    base_cvt: int
    base_storage: int
    stab_slot: int | None              # STORAGE_HOST_TIME の実スロット (stab 使用時)
    modes: dict[str, str]


# --- cast 一般化 (B06) ------------------------------------------------------

def _clamp_i32(v: int) -> int:
    return max(-2147483648, min(2147483647, v))


def cast_px(funits: int, ppem: int, upem: int) -> int:
    """cast<px>(funits) の 26.6 固定小数点結果 (動的溢れは飽和)。"""
    if ppem == 0:
        return 0
    v = Fraction(abs(funits) * ppem * 64, upem) + Fraction(1, 2)
    r = v.numerator // v.denominator
    return _clamp_i32(r if funits >= 0 else -r)


def cast_funits(px26_6: int, ppem: int, upem: int) -> int:
    """cast<funits>(px) の結果 (ppem=0 は 0、動的溢れは飽和)。"""
    if ppem == 0:
        return 0
    v = Fraction(abs(px26_6) * upem, 64 * ppem) + Fraction(1, 2)
    r = v.numerator // v.denominator
    return _clamp_i32(r if px26_6 >= 0 else -r)


def selector_band(upem: int) -> int:
    """Baseline/CapHeight 帯域半幅 (funits)。UPEM=2048 で 20。"""
    return max(1, (upem + 50) // 100)  # floor(upem/100 + 0.5)


# --- 入力検査 (B01) ---------------------------------------------------------

def _table_checksum(data: bytes, tag: str, offset: int, length: int) -> int:
    """sfnt テーブルチェックサム。4バイト境界まで0パディングして加算する。

    head テーブルは checkSumAdjustment フィールドを0として計算する
    (OpenType 仕様の規定。§1.4 の「checkSumAdjustment を除く」に対応)。
    """
    raw = bytearray(data[offset:offset + length])
    if tag == "head" and len(raw) >= 12:
        raw[8:12] = b"\0\0\0\0"
    raw += b"\0" * ((4 - len(raw) % 4) % 4)
    total = 0
    for (word,) in struct.iter_unpack(">I", bytes(raw)):
        total = (total + word) & 0xFFFFFFFF
    return total


def checksum_mismatches(data: bytes) -> list[str]:
    """テーブルディレクトリのチェックサムと実データが食い違うタグ一覧。

    ディレクトリ自体の構造破損 (エントリ範囲外・オフセット/長さの
    ファイル範囲外・タグ重複) はチェックサム不一致とは別扱いで、
    許可フラグがあっても継続できないため TH070 を送出する。
    head.checkSumAdjustment の値自体は検証対象に含めない
    (出力時に再計算される)。
    """
    if len(data) < 12:
        raise ModifyError(TH070, "ファイルが短すぎる")
    num_tables = struct.unpack(">H", data[4:6])[0]
    if num_tables == 0 or 12 + 16 * num_tables > len(data):
        raise ModifyError(TH070, "テーブルディレクトリがファイル範囲外")
    seen: set[str] = set()
    mismatched: list[str] = []
    for i in range(num_tables):
        entry = 12 + 16 * i
        tag = data[entry:entry + 4].decode("latin-1")
        checksum, offset, length = struct.unpack(
            ">III", data[entry + 4:entry + 16])
        if tag in seen:
            raise ModifyError(TH070, f"テーブルタグ {tag!r} が重複している")
        seen.add(tag)
        if offset > len(data) or length > len(data) - offset:
            raise ModifyError(
                TH070, f"テーブル {tag!r} のオフセット/長さがファイル範囲外")
        if _table_checksum(data, tag, offset, length) != checksum:
            mismatched.append(tag)
    return mismatched


def open_input(path: str | Path,
               allow_checksum_mismatch: bool = False) -> TTFont:
    data = Path(path).read_bytes()
    if len(data) < 12:
        raise ModifyError(TH070, "ファイルが短すぎる")
    sfnt = data[:4].decode("latin-1")
    if sfnt == "ttcf":
        raise ModifyError(TH070, "TTC (フォントコレクション) は非対応")
    if sfnt in ("wOFF", "wOF2"):
        raise ModifyError(TH070, "WOFF/WOFF2 は非対応")
    if sfnt == "OTTO":
        raise ModifyError(TH070, "CFF 輪郭 (OTTO) は非対応")
    if sfnt not in SUPPORTED_SFNT:
        raise ModifyError(TH070, f"未知の sfnt バージョン: {sfnt!r}")
    # ディレクトリ/テーブルチェックサム検証 (§1.4)。不一致は TH070。
    # 明示許可がある場合のみ、構造が読めることを後段で確認しつつ継続する。
    mismatched = checksum_mismatches(data)
    if mismatched and not allow_checksum_mismatch:
        raise ModifyError(
            TH070,
            "テーブルチェックサム不一致: "
            + ", ".join(repr(t) for t in mismatched)
            + " (継続には allow_checksum_mismatch の明示許可が必要)")
    try:
        font = TTFont(str(path), lazy=True, recalcBBoxes=False,
                      recalcTimestamp=False)  # head.created/modified 保持 (B13)
    except Exception as e:
        raise ModifyError(TH070, f"sfnt 構造が読めない: {e}") from e
    for tag in UNSUPPORTED_TAGS:
        if tag in font:
            raise ModifyError(TH070, f"{tag.strip()} テーブルを持つフォントは非対応")
    for tag in REQUIRED_TABLES:
        if tag not in font:
            raise ModifyError(TH070, f"必須テーブル {tag} がない")
    upem = font["head"].unitsPerEm
    if not (16 <= upem <= 16384):
        raise ModifyError(TH070, f"unitsPerEm={upem} が範囲外 (16..16384)")
    return font


# --- グリフ対応付け (B03) ---------------------------------------------------

def resolve_glyph(font: TTFont, gid=None, name=None, unicode_cp=None) -> int:
    order = font.getGlyphOrder()
    found: dict[str, int] = {}
    if gid is not None:
        if not (0 <= gid < len(order)):
            raise ModifyError(TH071, f"gid={gid} が範囲外")
        found["gid"] = gid
    if name is not None:
        hits = [i for i, n in enumerate(order) if n == name]
        if not hits:
            raise ModifyError(TH071, f"グリフ名 {name!r} がない")
        if len(hits) > 1:
            raise ModifyError(TH072, f"グリフ名 {name!r} が曖昧 ({len(hits)} 件)")
        found["name"] = hits[0]
    if unicode_cp is not None:
        cmap = font.getBestCmap()
        gname = cmap.get(unicode_cp)
        if gname is None:
            raise ModifyError(TH071, f"U+{unicode_cp:04X} が cmap にない")
        found["unicode"] = order.index(gname)
    if not found:
        raise ModifyError(TH071, "グリフ指定が空")
    values = set(found.values())
    if len(values) > 1:
        raise ModifyError(TH072, f"グリフ指定が不一致: {found}")
    return values.pop()


def glyph_point_count(font: TTFont, gid: int) -> int:
    """実頂点数。Phantom Points (末尾4点) を含めない (B07)。"""
    name = font.getGlyphOrder()[gid]
    glyph = font["glyf"][name]
    if glyph.isComposite():
        return 0  # 複合グリフ自体は直接輪郭を持たない
    coords, _end_pts, _flags = glyph.getCoordinates(font["glyf"])
    return len(coords)


# --- 既存 FDEF 最大ID -------------------------------------------------------

def existing_max_fdef(font: TTFont) -> int:
    """既存 fpgm 内 FDEF の最大ID。なければ -1。

    バイトコードを直接走査する。TrueType 命令は全て1バイト opcode で、
    即値は PUSH 系命令でのみ現れる。FDEF はスタックトップを関数IDとして
    消費し、ENDF でスタックは FDEF 突入前 (ID消費後) の深さへ戻るとみなす。
    """
    if "fpgm" not in font:
        return -1
    bc = font["fpgm"].program.getBytecode()
    stack: list[int] = []
    depth_at_fdef: list[int] = []
    max_id = -1
    i = 0
    while i < len(bc):
        op = bc[i]
        i += 1
        if 0xB0 <= op <= 0xB7:            # PUSHB[n]
            n = op - 0xAF
            stack.extend(bc[i:i + n]); i += n
        elif 0xB8 <= op <= 0xBF:          # PUSHW[n]
            n = op - 0xB7
            for k in range(n):
                stack.append(struct.unpack(">h", bc[i + 2 * k:i + 2 * k + 2])[0])
            i += 2 * n
        elif op == 0x40:                  # NPUSHB
            n = bc[i]; i += 1
            stack.extend(bc[i:i + n]); i += n
        elif op == 0x41:                  # NPUSHW
            n = bc[i]; i += 1
            for k in range(n):
                stack.append(struct.unpack(">h", bc[i + 2 * k:i + 2 * k + 2])[0])
            i += 2 * n
        elif op == 0x2C:                  # FDEF
            if stack:
                max_id = max(max_id, stack.pop())
            depth_at_fdef.append(len(stack))
        elif op == 0x2D:                  # ENDF
            if depth_at_fdef:
                del stack[depth_at_fdef.pop():]
    return max_id


def has_existing_instructions(font: TTFont, exclude_gids: set[int]) -> bool:
    """対象外グリフまたは prep に既存命令が残るか (孤立参照の保守的判定)。"""
    order = font.getGlyphOrder()
    glyf = font["glyf"]
    for gid, name in enumerate(order):
        if gid in exclude_gids:
            continue
        g = glyf[name]
        if g.isComposite():
            if g.components and any(c.flags & 0x0100 for c in g.components):
                return True
            if hasattr(g, "program") and g.program.getBytecode():
                return True
        elif hasattr(g, "program") and g.program.getBytecode():
            return True
    return False


# --- 計画 (B10, B12) --------------------------------------------------------

def plan_bases(font: TTFont, config: ModifyConfig,
               uses_stab: bool) -> Plan:
    """資源量に依らないベース確定 (モード検証・BaseFDEF/BaseCVT/
    BaseStorage・stab スロット)。生成側が Storage 割当計画を
    BaseStorage オフセット付きで作るために、生成前に呼ぶ。"""
    modes = {c: config.component_mode(c)
             for c in ("fpgm", "prep", "cvt", "glyph_instr", "gasp")}
    for c, m in modes.items():
        allowed = ("keep", "replace") if c == "gasp" else ("keep", "replace", "keep-append")
        if m not in allowed:
            raise ModifyError(TH073, f"{c} のモード {m!r} は不正")

    # コンポーネント混在: ベースはコンポーネントごとに決める。
    # Storage は保持される既存命令 (fpgm/prep/glyph のいずれか keep 系)
    # が使う可能性があるため、その場合は既存 maxStorage の後ろから。
    base_fdef = existing_max_fdef(font) + 1 if modes["fpgm"] == "keep-append" else 0
    base_cvt = (len(font["cvt "].values) if "cvt " in font else 0) \
        if modes["cvt"] == "keep-append" else 0
    kept_code = any(modes[c] != "replace" for c in ("fpgm", "prep", "glyph_instr"))
    base_storage = font["maxp"].maxStorage if kept_code else 0

    # Storage[0] / stab 共存 (B12)
    stab_slot: int | None = None
    if uses_stab:
        if base_storage == 0:
            stab_slot = 0
        elif config.stab_host_time == "relocate":
            stab_slot = base_storage  # 割当範囲先頭に専用確保
        else:
            raise ModifyError(
                TH073,
                "既存フォントが Storage を使用するため Storage[0] を "
                "STORAGE_HOST_TIME として共存できない "
                "(stab_host_time='relocate' の明示が必要)")

    return Plan(upem=font["head"].unitsPerEm, base_fdef=base_fdef,
                base_cvt=base_cvt, base_storage=base_storage,
                stab_slot=stab_slot, modes=modes)


def _check_zero_contour_glyph_instr(font: TTFont, mode: str,
                                    payload: Payload) -> None:
    """輪郭数0の単純グリフへの直接 Payload 命令を TH069 で止める。

    glyf 形式には輪郭数0グリフの命令列の置き場がなく
    (fontTools も numberOfContours == 0 のグリフを空バイト列で
    compile する)、保存されない命令は黙って消える。これは仕様
    5.3節の空白グリフ副作用禁止 (TH069) と同じ条件であり、
    生成経路 (generate.extract_outline) も同じコードで止まる。
    TH073 (ModifyProfileConflict) はモード競合・孤立参照等の
    プロファイル競合用であり、ここでは使わない。

    判定は「適用されれば消える実効追加長」で行う:
    - replace: Payload 命令列自体。空列は BytecodeLen_g = 0
      そのもので副作用がないため受理する。
    - keep-append: GS 初期化列 (42B) が常に追加されるため、
      Payload が空でも実効追加長は 42B で TH069 とする
      (対象指定自体を取り除くよう誘導する)。
    - keep: 命令は適用されず、対象指定との競合として既存の
      TH073 で止まるため、ここでは判定しない。
    複合グリフ (numberOfContours < 0) は対象外であり、
    WE_HAVE_INSTRUCTIONS で命令列を保存できる (仕様5.3節でも
    複合グリフは TH069 の対象外)。
    範囲外 gid は輪郭を判定できないためここでは触らず、
    既存の TH071 判定に委ねる。不正モードも plan_bases の
    TH073 に委ねる。
    """
    if mode not in ("replace", "keep-append"):
        return
    order = font.getGlyphOrder()
    glyf = font["glyf"]
    for gid in sorted(payload.glyph_instr):
        if not (0 <= gid < len(order)):
            continue
        glyph = glyf[order[gid]]
        if glyph.numberOfContours != 0:
            continue
        added_len = len(payload.glyph_instr[gid])
        effective_len = added_len if mode == "replace" \
            else len(GS_INIT) + added_len
        if effective_len:
            raise ModifyError(
                TH069,
                f"輪郭数0のグリフ {order[gid]!r} (gid={gid}) へは"
                f"命令列を保存できない (glyph_instr={mode}、"
                f"実効追加長 {effective_len}B は黙って消える)。"
                "有輪郭グリフか prep へ移すか、対象指定を取り除くこと")


def make_plan(font: TTFont, config: ModifyConfig, payload: Payload) -> Plan:
    # TH069 は型検査・静的意味解析フェーズの診断であり、資源算定
    # (TH111 等)・プロファイル検証 (TH073/TH113) より先に判定する
    # (仕様7.1節のフェーズ順)。長さによらず TH069 が優先する。
    _check_zero_contour_glyph_instr(
        font, config.component_mode("glyph_instr"), payload)
    plan = plan_bases(font, config, payload.uses_stab)
    modes = plan.modes

    # 資源上限 (B10/§7.2)。プログラム自体が 65535 を超えれば
    # TH110 (FDEF) / TH105 (CVT) / TH111 (命令長)、オフセット配置
    # でのみ超えれば TH113 とする。Storage の TH101 (プログラム
    # 自体の超過) は生成側が割当計画で判定し、ここではオフセット
    # 総量の TH113 を見る。ちょうど 65535 は受理する。
    if payload.new_functions > 65535:
        raise ModifyError(
            TH110, f"FDEF 数 {payload.new_functions} が 65535 を超える")
    if plan.base_fdef + payload.new_functions > 65535:
        raise ModifyError(TH113, "FDEF 総数が 65535 を超える")
    if len(payload.cvt) > 65535:
        raise ModifyError(
            TH105, f"CVT 数 {len(payload.cvt)} が 65535 を超える")
    if plan.base_cvt + len(payload.cvt) > 65535:
        raise ModifyError(TH113, "CVT 総数が 65535 を超える")
    if plan.base_storage + payload.new_storage > 65535:
        raise ModifyError(TH113, "Storage 総数が 65535 を超える")

    # 命令長: Payload のバイト列長で判定できる。追加部 (GS 初期化列
    # を含む) 自体が 65535 を超えれば TH111、既存 + 追加部でのみ
    # 超えれば TH113。
    def check_instr_len(label, mode, existing_len, added_len,
                        gs_len=0):
        if mode == "keep":
            return  # 追加部は適用されない (glyph は適用段で TH073)
        effective_added = added_len if mode == "replace" \
            else gs_len + added_len
        if effective_added > 65535:
            raise ModifyError(
                TH111, f"{label} 追加命令長 {effective_added} が "
                       f"65535 を超える")
        total = effective_added if mode == "replace" \
            else existing_len + effective_added
        if total > 65535:
            raise ModifyError(
                TH113, f"{label} 命令長総量 {total} が 65535 を超える "
                       f"(既存 {existing_len} + 追加 {effective_added})")

    def table_instr_len(tag):
        if tag in font and hasattr(font[tag], "program"):
            return len(font[tag].program.getBytecode())
        return 0

    check_instr_len("fpgm", modes["fpgm"], table_instr_len("fpgm"),
                    len(payload.fpgm))
    check_instr_len("prep", modes["prep"], table_instr_len("prep"),
                    len(payload.prep),
                    gs_len=len(GS_INIT) if payload.prep else 0)
    order = font.getGlyphOrder()
    glyf = font["glyf"]
    for gid in sorted(payload.glyph_instr):
        if not (0 <= gid < len(order)):
            raise ModifyError(TH071, f"glyph_instr の gid={gid} が範囲外")
        glyph = glyf[order[gid]]
        existing_len = len(glyph.program.getBytecode()) \
            if hasattr(glyph, "program") else 0
        check_instr_len(f"glyph gid={gid}", modes["glyph_instr"],
                        existing_len, len(payload.glyph_instr[gid]),
                        gs_len=len(GS_INIT))

    # Replace 時の孤立参照 (B08/§6.1): 保守的に止める
    if modes["fpgm"] == "replace" or modes["cvt"] == "replace":
        targets = set(payload.glyph_instr.keys())
        kept_prep = modes["prep"] != "replace" and "prep" in font \
            and len(font["prep"].program.getBytecode()) > 0
        if kept_prep or has_existing_instructions(font, targets):
            raise ModifyError(
                TH073,
                "fpgm/cvt 置換時に保持される既存命令が旧参照を持つ可能性がある "
                "(全グリフを対象にするか Keep+Append を使うこと)")

    return plan


# --- 適用 -------------------------------------------------------------------

def _set_program(table, bytecode: bytes) -> None:
    prog = ttProgram.Program()
    prog.fromBytecode(bytecode)
    table.program = prog


def _install_glyph_instruction_splice(glyph, bytecode: bytes) -> None:
    """glyf instructionLength 32,768..65,535B 用の splice (round4)。

    glyf の instructionLength は uint16 で 65,535 ちょうどまで
    仕様上受理が正 (超過は make_plan の TH111/TH113) だが、
    fontTools は単純グリフ (Glyph.compileCoordinates) でも複合
    グリフ (Glyph.compileComponents) でも長さを符号付き '>h' で
    pack するため、この範囲は未捕捉 struct.error で落ちていた。
    Standalone fullfont.py の splice を移植する: 空プログラムで
    compile し、'>H' 長 + 命令列を差し込む。配置は単純グリフでは
    endPtsOfContours の直後 (head = 2*numberOfContours)、複合
    グリフでは末尾 (空プログラムでも program 属性があるため
    WE_HAVE_INSTRUCTIONS 付きで末尾に '>h' 0 が付くので、それを
    置き換える)。

    32,767B 以下では呼ばない (stock fontTools のバイト列のまま)。
    同一 glyph へ再適用された場合は holder の命令列だけ差し替えて
    二重に包まない。splice は長さによらず stock と同一バイト列を
    出すため、再適用で短くなっても正しい。

    注意: fontTools の読み戻し側も '>h' unpack なので、生成した
    32,768B 超グリフを TTFont で展開すると命令列・座標が壊れて
    見える。検証は生 glyf の '>H' 解析か FreeType で行うこと
    (modify/test_round4_glyph_instr_splice.py)。
    """
    holder = getattr(glyph, "_ts_instr_splice", None)
    if holder is not None:
        holder["bytecode"] = bytecode
        return
    holder = {"bytecode": bytecode}
    glyph._ts_instr_splice = holder
    if glyph.isComposite():
        orig_compile = glyph.compileComponents

        def compile_components(glyfTable, glyph=glyph, holder=holder,
                               orig=orig_compile):
            saved = glyph.program
            glyph.program = ttProgram.Program()
            glyph.program.fromBytecode(b"")
            try:
                raw = orig(glyfTable)
            finally:
                glyph.program = saved
            prog = holder["bytecode"]
            # raw 末尾は空プログラムの '>h' 0 (2バイト)
            return raw[:-2] + struct.pack(">H", len(prog)) + prog

        glyph.compileComponents = compile_components
    else:
        orig_compile = glyph.compileCoordinates

        def compile_coordinates(glyph=glyph, holder=holder,
                                orig=orig_compile):
            saved = glyph.program
            glyph.program = ttProgram.Program()
            glyph.program.fromBytecode(b"")
            try:
                raw = orig()
            finally:
                glyph.program = saved
            prog = holder["bytecode"]
            head = 2 * glyph.numberOfContours
            return (raw[:head] + struct.pack(">H", len(prog))
                    + prog + raw[head + 2:])

        glyph.compileCoordinates = compile_coordinates


def _apply_kerning(font: TTFont, order, pairs) -> None:
    """明示 kerning を kern テーブルと GPOS kern フィーチャへ反映する。

    GPOS は既存 class-based PairPos を壊さず、kern フィーチャが参照する
    各 PairPos ルックアップの先頭へ format1 (個別ペア) サブテーブルを
    挿入して上書きする。複数ルックアップが同時に適用される脚本
    (例: latn で lookup14+15) で二重適用にならないよう、全 kern
    フィーチャ集合に共通するルックアップ1つへ希望値を、他へ 0 を
    入れる。共通ルックアップが無い構造は TH073 で止める。
    GPOS が無い場合は kern テーブルのみ更新/新規作成する。
    """
    from fontTools.ttLib.tables import otTables as ot
    norm = []
    for lgid, rgid, value in pairs:
        if not (0 <= lgid < len(order) and 0 <= rgid < len(order)):
            raise ModifyError(TH071, f"kerning の gid が範囲外: {lgid},{rgid}")
        if not -32768 <= value <= 32767:
            raise ModifyError(TH073, f"kerning 値が範囲外: {value}")
        norm.append((order[lgid], order[rgid], int(value)))

    # GPOS 計画を先に確定する (止める場合は kern も触らない)
    gpos_plan = []  # [(lookup, {pair: 値})]
    if "GPOS" in font:
        gpos = font["GPOS"].table
        if gpos.FeatureList is not None and gpos.LookupList is not None:
            feature_sets = []
            for rec in gpos.FeatureList.FeatureRecord:
                if rec.FeatureTag != "kern":
                    continue
                idxs = [i for i in rec.Feature.LookupListIndex
                        if gpos.LookupList.Lookup[i].LookupType == 2]
                if idxs:
                    feature_sets.append(idxs)
            if feature_sets:
                common = set(feature_sets[0])
                for idxs in feature_sets[1:]:
                    common &= set(idxs)
                if not common:
                    raise ModifyError(
                        TH073, "GPOS kern フィーチャに共通ルックアップが"
                               "なく絶対値を一意に適用できない")
                primary = min(common)
                all_idx = sorted({i for idxs in feature_sets for i in idxs})
                for idx in all_idx:
                    vals = {(l, r): (v if idx == primary else 0)
                            for l, r, v in norm}
                    gpos_plan.append((gpos.LookupList.Lookup[idx], vals))

    # kern テーブル (format0)
    if "kern" not in font:
        from fontTools.ttLib.tables._k_e_r_n import (
            table__k_e_r_n, KernTable_format_0)
        kern = table__k_e_r_n()
        kern.version = 0
        sub = KernTable_format_0()
        sub.version = 0
        sub.coverage = 1
        sub.kernTable = {}
        kern.kernTables = [sub]
        font["kern"] = kern
    for sub in font["kern"].kernTables:
        if getattr(sub, "format", 0) == 0:
            for left, right, value in norm:
                sub.kernTable[(left, right)] = value
            break

    for lookup, vals in gpos_plan:
        by_left: dict[str, list[tuple[str, int]]] = {}
        for (left, right), value in vals.items():
            by_left.setdefault(left, []).append((right, value))
        sub = ot.PairPos()
        sub.Format = 1
        sub.Coverage = ot.Coverage()
        sub.Coverage.Format = 1
        sub.Coverage.glyphs = sorted(by_left, key=order.index)
        sub.ValueFormat1 = 0x0004  # XAdvance
        sub.ValueFormat2 = 0
        sub.PairSet = []
        for left in sub.Coverage.glyphs:
            ps = ot.PairSet()
            ps.PairValueRecord = []
            for right, value in sorted(by_left[left],
                                       key=lambda kv: order.index(kv[0])):
                rec = ot.PairValueRecord()
                rec.SecondGlyph = right
                rec.Value1 = ot.ValueRecord()
                rec.Value1.XAdvance = value
                rec.Value2 = ot.ValueRecord()
                ps.PairValueRecord.append(rec)
            ps.PairValueCount = len(ps.PairValueRecord)
            sub.PairSet.append(ps)
        sub.PairSetCount = len(sub.PairSet)
        lookup.SubTable.insert(0, sub)
        lookup.SubTableCount = len(lookup.SubTable)


def apply_modify(font: TTFont, config: ModifyConfig, payload: Payload,
                 plan: Plan) -> None:
    """font を破壊的に変更する (入力ファイル自体は開き直しで保護される)。"""
    modes = plan.modes

    # make_plan を経ない直接呼び出しでも、輪郭数0グリフへの命令を
    # 黙って落とさない (TH069)。変更を始める前に判定し、部分変更を
    # 残さない。keep の対象指定競合 (TH073) も同じ理由で先に判定する。
    _check_zero_contour_glyph_instr(font, modes["glyph_instr"], payload)
    if modes["glyph_instr"] == "keep" and payload.glyph_instr:
        raise ModifyError(TH073, "glyph_instr=keep で対象グリフ命令が与えられた")

    # fpgm
    if modes["fpgm"] == "replace":
        if payload.fpgm:
            if "fpgm" not in font:
                from fontTools.ttLib.tables._f_p_g_m import table__f_p_g_m
                font["fpgm"] = table__f_p_g_m()
            _set_program(font["fpgm"], payload.fpgm)
        elif "fpgm" in font:
            del font["fpgm"]
    elif modes["fpgm"] == "keep-append" and payload.fpgm:
        if "fpgm" in font:
            old = font["fpgm"].program.getBytecode()
            _set_program(font["fpgm"], old + payload.fpgm)
        else:
            from fontTools.ttLib.tables._f_p_g_m import table__f_p_g_m
            font["fpgm"] = table__f_p_g_m()
            _set_program(font["fpgm"], payload.fpgm)

    # prep: 既存 -> GS初期化 -> 追加 (B09/B11)
    if modes["prep"] == "replace":
        if payload.prep:
            if "prep" not in font:
                from fontTools.ttLib.tables._p_r_e_p import table__p_r_e_p
                font["prep"] = table__p_r_e_p()
            _set_program(font["prep"], payload.prep)
        elif "prep" in font:
            del font["prep"]
    elif modes["prep"] == "keep-append" and payload.prep:
        old = font["prep"].program.getBytecode() if "prep" in font else b""
        if "prep" not in font:
            from fontTools.ttLib.tables._p_r_e_p import table__p_r_e_p
            font["prep"] = table__p_r_e_p()
        _set_program(font["prep"], old + GS_INIT + payload.prep)

    # cvt
    if modes["cvt"] == "replace":
        if payload.cvt:
            if "cvt " not in font:
                from fontTools.ttLib.tables._c_v_t import table__c_v_t
                font["cvt "] = table__c_v_t()
            font["cvt "].values = array('h', payload.cvt)
        elif "cvt " in font:
            del font["cvt "]
    elif modes["cvt"] == "keep-append" and payload.cvt:
        if "cvt " in font:
            font["cvt "].values = array('h', list(font["cvt "].values) + list(payload.cvt))
        else:
            from fontTools.ttLib.tables._c_v_t import table__c_v_t
            font["cvt "] = table__c_v_t()
            font["cvt "].values = array('h', payload.cvt)

    # gasp: replace 指定時のみ置換する (既定 keep)。内容未指定は矛盾として
    # TH073、空リストはテーブル削除。behavior は下位4ビットのみ許容する。
    if modes["gasp"] == "replace":
        if payload.gasp is None:
            raise ModifyError(TH073, "gasp=replace だが置換内容が未指定")
        ranges = payload.gasp
        prev = -1
        for ppem, behavior in ranges:
            if not (0 <= ppem <= 0xFFFF) or ppem <= prev:
                raise ModifyError(TH073, f"gasp rangeMaxPPEM が不正: {ppem}")
            if behavior & ~0x000F:
                raise ModifyError(TH073, f"gasp behavior が不正: {behavior:#x}")
            prev = ppem
        if not ranges:
            if "gasp" in font:
                del font["gasp"]
        else:
            if "gasp" not in font:
                from fontTools.ttLib.tables._g_a_s_p import table__g_a_s_p
                font["gasp"] = table__g_a_s_p()
            gasp = font["gasp"]
            gasp.version = 1
            gasp.numRanges = len(ranges)
            gasp.gaspRange = dict(ranges)

    # 対象グリフ命令
    order = font.getGlyphOrder()
    glyf = font["glyf"]
    for gid, instr in payload.glyph_instr.items():
        glyph = glyf[order[gid]]
        if modes["glyph_instr"] == "replace":
            new = instr
        elif modes["glyph_instr"] == "keep-append":
            old = glyph.program.getBytecode() if hasattr(glyph, "program") else b""
            new = old + GS_INIT + instr
        else:  # keep: 対象指定と矛盾
            raise ModifyError(TH073, "glyph_instr=keep で対象グリフ命令が与えられた")
        prog = ttProgram.Program()
        prog.fromBytecode(new)
        glyph.program = prog
        if len(new) > 32767:
            # 仕様上は 65,535 まで受理 (超過は make_plan で
            # TH111/TH113 済み)。fontTools の符号付き pack を
            # splice で回避する (fullfont.py 方式の移植)。
            _install_glyph_instruction_splice(glyph, new)
        if glyph.isComposite() and glyph.components:
            glyph.components[-1].flags |= 0x0100  # WE_HAVE_INSTRUCTIONS

    # metrics / kerning: ソース明示指定分のみ上書き (未指定は保持)
    if payload.metrics:
        if "hmtx" not in font:
            raise ModifyError(TH073, "hmtx がないため metrics を適用できない")
        hmtx = font["hmtx"]
        for gid, (advance, lsb) in payload.metrics.items():
            if not (0 <= gid < len(order)):
                raise ModifyError(TH071, f"metrics の gid={gid} が範囲外")
            if not (0 <= advance <= 65535 and -32768 <= lsb <= 32767):
                raise ModifyError(
                    TH073, f"metrics 値が範囲外: advance={advance} lsb={lsb}")
            hmtx.metrics[order[gid]] = (int(advance), int(lsb))
        if "hhea" in font:
            hhea = font["hhea"]
            advs = [hmtx.metrics[n][0] for n in order]
            lsbs = [hmtx.metrics[n][1] for n in order]
            hhea.advanceWidthMax = max(advs) if advs else 0
            hhea.minLeftSideBearing = min(lsbs) if lsbs else 0
            # minRightSideBearing / xMaxExtent は輪郭依存のため
            # fontTools の再計算に委ねず、既存値が新しい advance で
            # 明らかに矛盾する場合のみ保守的に更新する。
            rsbs = []
            for n in order:
                g = glyf[n]
                if hasattr(g, "xMin") and hasattr(g, "xMax"):
                    adv, lsb = hmtx.metrics[n]
                    rsbs.append(adv - lsb - (g.xMax - g.xMin))
            if rsbs:
                hhea.minRightSideBearing = min(rsbs)
                hhea.xMaxExtent = max(
                    hmtx.metrics[n][1] + (glyf[n].xMax - glyf[n].xMin)
                    for n in order
                    if hasattr(glyf[n], "xMin") and hasattr(glyf[n], "xMax"))
    if payload.kerning:
        _apply_kerning(font, order, payload.kerning)

    # maxp 再計算 (B13)
    maxp = font["maxp"]
    if modes["fpgm"] == "keep-append":
        maxp.maxFunctionDefs = max(maxp.maxFunctionDefs,
                                   plan.base_fdef + payload.new_functions)
    elif modes["fpgm"] == "replace":
        maxp.maxFunctionDefs = payload.new_functions
    if plan.base_storage:
        maxp.maxStorage = max(maxp.maxStorage,
                              plan.base_storage + payload.new_storage)
    else:
        maxp.maxStorage = payload.new_storage
    maxp.maxStackElements = max(maxp.maxStackElements, payload.max_stack)
    maxp.maxTwilightPoints = max(maxp.maxTwilightPoints, payload.max_twilight)
    # maxSizeOfInstructions: prep + 全グリフ命令の最大長。
    # 輪郭数0グリフの program は glyf へ保存されないため数えない
    # (数えると保存されない命令列で maxSize が膨らむ。直接 Payload
    # 経路は TH069 で止まるが、入力由来・手作業で付いた program への
    # 防御としてここでも除外する)。
    max_instr = 0
    if "prep" in font:
        max_instr = max(max_instr, len(font["prep"].program.getBytecode()))
    for name in order:
        g = glyf[name]
        if g.numberOfContours != 0 and hasattr(g, "program"):
            max_instr = max(max_instr, len(g.program.getBytecode()))
    maxp.maxSizeOfInstructions = max_instr


# --- 原子的出力 (B15) -------------------------------------------------------

def modify_file(input_path: str | Path, output_path: str | Path,
                config: ModifyConfig, payload: Payload) -> Plan:
    inp, out = Path(input_path), Path(output_path)
    if inp.resolve() == out.resolve():
        raise ModifyError(TH073, "出力先が入力ファイルと同一パス")
    before = hashlib.sha256(inp.read_bytes()).hexdigest()
    font = open_input(inp,
                      allow_checksum_mismatch=config.allow_checksum_mismatch)
    # 変更対象テーブルを実体化 (lazy のままでは書き換えられない)
    for tag in ("head", "maxp", "glyf", "fpgm", "prep", "cvt ", "gasp"):
        if tag in font:
            _ = font[tag]
    # metrics/kerning 明示時のみ関連テーブルを実体化する
    # (未指定時は生バイト保持を壊さない)
    extra = []
    if payload.metrics:
        extra += ["hmtx", "hhea"]
    if payload.kerning:
        extra += ["GPOS", "kern"]
    for tag in extra:
        if tag in font:
            _ = font[tag]
    plan = make_plan(font, config, payload)
    apply_modify(font, config, payload, plan)

    out.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(out.parent), suffix=".tmp.ttf")
    os.close(fd)
    try:
        # recalcTimestamp=False: head.created/modified を保持 (B13)
        font.save(tmp, reorderTables=False)
        os.replace(tmp, out)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise
    after = hashlib.sha256(inp.read_bytes()).hexdigest()
    assert before == after, "入力ファイルが変更された"
    return plan


def table_bytes(path: str | Path, tag: str) -> bytes | None:
    """sfnt 内の生テーブルバイト列 (保持検証用)。"""
    data = Path(path).read_bytes()
    num_tables = struct.unpack(">H", data[4:6])[0]
    for i in range(num_tables):
        off = 12 + 16 * i
        t = data[off:off + 4].decode("latin-1")
        _checksum, offset, length = struct.unpack(">III", data[off + 4:off + 16])
        if t == tag:
            return data[offset:offset + length]
    return None
