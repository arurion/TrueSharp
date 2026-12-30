#!/usr/bin/env python3
"""TrueSharp rc64 Modify Profile 最小プロトタイプ。

modify-profile.md の規則のうち、フォント入出力まわりを fontTools で実装する。
True# コンパイラ本体は含まない。生成コードは Payload としてバイト列で受け取る。

対応: B01-B15 の入出力・保持・オフセット・原子性まわり (gasp replace 含む)。
Replace 時の孤立参照は、保持される既存命令を実デコードして置換対象
(fpgm/cvt、割当が 0 へ戻る場合の Storage) への参照が無いことを証明
できた範囲だけ受理し、証明できない場合は原因保持コードを全件列挙
して TH073 で止める (_check_orphan_references、仕様5.7.6.1)。
参照グリフの自動除去は auto_remove_referencing_glyphs の明示
オプトイン時のみ行い、参照命令自体の書き換えは行わない。
未対応: True# ソースのコンパイル、セレクタ抽出。
HarfBuzz/OTS 受理はテスト側で検証する。
"""
from __future__ import annotations

import hashlib
import math
import os
import struct
import sys
import tempfile
import types
from array import array
from dataclasses import dataclass, field
from fractions import Fraction
from itertools import repeat as _repeat_absent
from operator import is_ as _is_identical, le as _le
from pathlib import Path

from fontTools import agl as _agl
from fontTools.ttLib import TTFont
from fontTools.ttLib.standardGlyphOrder import standardGlyphOrder
from fontTools.ttLib.tables import ttProgram
from fontTools.ttLib.tables._a_v_a_r import table__a_v_a_r
from fontTools.ttLib.tables._c_m_a_p import cmap_classes, table__c_m_a_p
from fontTools.ttLib.tables.C_O_L_R_ import (
    LayerRecord as _ColrLayerRecord, table_C_O_L_R_)
from fontTools.ttLib.tables.C_P_A_L_ import (
    Color as _CpalColor, table_C_P_A_L_)
from fontTools.ttLib.tables._f_v_a_r import (
    Axis as _FvarAxis, NamedInstance as _FvarNamedInstance,
    table__f_v_a_r)
from fontTools.ttLib.tables._g_l_y_f import (
    Glyph, GlyphComponent, GlyphCoordinates)
from fontTools.ttLib.tables._k_e_r_n import (
    KernTable_format_0, KernTable_format_unkown, table__k_e_r_n)
from fontTools.ttLib.tables._n_a_m_e import (
    NameRecord, table__n_a_m_e)
from fontTools.ttLib.tables.otBase import (
    BaseTable, BaseTTXConverter, OTTableReader,
    ValueRecord as _LayoutValueRecord)
try:
    # fontTools <= 4.6x (measured 4.46.0): lazy repeated fields
    # are otConverters._LazyList with _MissingItem placeholders.
    from fontTools.ttLib.tables.otConverters import (
        _LazyList, _MissingItem)
    _LAZY_LIST_NEW = False
except ImportError:
    # fontTools 4.69.1 (measured in compiler128 clean-env):
    # _LazyList/_MissingItem were removed; lazy repeated fields
    # are misc.lazyTools.LazyList whose unmaterialized elements
    # are read_item callables from otConverters.
    from fontTools.misc.lazyTools import LazyList as _LazyList
    _MissingItem = None
    _LAZY_LIST_NEW = True

# --- 診断 -----------------------------------------------------------------

class ModifyError(Exception):
    def __init__(self, code: str, message: str, references=None,
                 target_gids=None):
        super().__init__(f"{code}: {message}")
        self.code = code
        self.message = message
        # 孤立参照 TH073 の場合のみ: 参照保持コードの全件列挙
        # (list_orphan_references と同形式の dict リスト) と、
        # その時点の対象 gid 一覧。CLI の具体策・JSON・
        # --list-references が使う。それ以外は None。
        self.references = references
        self.target_gids = target_gids

TH063 = "TH063"  # BinaryFieldOverflow (実態が uint16 欄に収まらない)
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
# fvar に加え、fvar 無しで残ったバリエーションテーブル
# (gvar/cvar/avar/HVAR/VVAR/MVAR) も TH070 で止める。これらは
# fvar の軸定義なしでは意味を持たず、保持したまま出力すると
# OTS が Item Variation Store 等で拒否する壊れたフォントになる
# (実在 VF から fvar のみ除去した派生入力で実測、compiler7)。
# STAT は静的フォントにも正当に存在するため対象外。
UNSUPPORTED_TAGS = ("CFF ", "CFF2", "fvar", "gvar", "cvar", "avar",
                    "HVAR", "VVAR", "MVAR")


def _all_str_names(order) -> bool:
    """全要素が str (サブクラス含む) か (compiler133 系統C)。

    正確型 str だけの通常形は型集合の一括判定で済ませ、型が
    混ざる形は従来の isinstance 走査で判定する (受理範囲は
    従来と同一)。
    """
    if type(order) in (list, tuple) \
            and set(map(type, order)) <= {str}:
        return True
    return all(isinstance(name, str) for name in order)


def _names_latin1_short(names) -> bool:
    """正確型の名列が全て255文字以下の latin-1 文字列かを
    一括判定する (compiler133 系統C)。

    結合した文字列の encode 1回で全名を判定する。正確型で
    ない名・空名を含む場合は False を返し、呼出側が従来の
    1件ずつの判定で最初の不正と文面を決める (空名は呼出側
    の条件で別に見る)。
    """
    if type(names) not in (list, tuple) or not names:
        return False
    if set(map(type, names)) != {str}:
        return False
    if max(map(len, names)) > 255:
        return False
    try:
        "".join(names).encode("latin-1")
    except UnicodeEncodeError:
        return False
    return True


def _all_nonempty_str_names(order) -> bool:
    """全要素が空でない str か (compiler133 系統C、同上)。"""
    if type(order) in (list, tuple) \
            and set(map(type, order)) <= {str}:
        return "" not in order
    return all(isinstance(name, str) and name
               for name in order)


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
    # 保持 prep/glyph 内 FDEF の確定最大ID (_check_orphan_references
    # が設定。maxFunctionDefs 算定用。無ければ -1)
    retained_max_fdef: int = -1
    new_storage: int = 0
    uses_stab: bool = False
    max_stack: int = 0
    # True when max_stack already includes the existing-part
    # residual composition (generate.py, K06 round9); the
    # direct-Payload path composes in apply_modify instead.
    max_stack_composed: bool = False
    max_twilight: int = 0
    # ソースで明示指定された場合のみ保持規則の例外として上書きする。
    # metrics: gid -> (advance, lsb)。kerning: [(左gid, 右gid, 値funits)]
    metrics: dict[int, tuple[int, int]] = field(default_factory=dict)
    kerning: list[tuple[int, int, int]] = field(default_factory=list)
    # auto_remove_referencing_glyphs 明示オプトイン時に make_plan が
    # 空操作対象として自動追加した参照グリフ gid (compiler7)。
    # 既定 (オプトインなし) では常に空。
    auto_removed_gids: list[int] = field(default_factory=list)



def existing_exit_residual(code: bytes):
    """(top_peak, exit_residual) of an existing instruction
    part, or None when the CFG analysis cannot certify it
    (K06 round9).

    Keep+Append runs the added part on whatever stack depth
    the existing part leaves, so the composed peak is
    residual + max(1 (GS_INIT push),
    added_relative_peak); the existing peak itself remains
    on the existing maxStackElements side of the max-merge.  The residual is only
    trusted when stackpeak analyses the part warning-free:
    an unknown CALL/LOOPCALL signature makes the exit depth
    a conservative overestimate (arguments modelled as
    remaining), and composing that would inflate
    maxStackElements / invent TH073 on real fonts (measured:
    DejaVuSans prep exit depth 1040 under unknown-call
    modelling).  Warning-carrying existing parts keep the
    old max-merge with the declared maxStackElements and
    remain a documented residual FAIL."""
    if not code:
        return (0, 0)
    try:
        import stackpeak as _sp
    except Exception:
        return None
    report = _sp.analyze_stack_peak(code)
    if report.unbounded or report.warnings:
        return None
    top = next((r for r in report.regions if r.kind == 'top'),
               None)
    if top is None or top.exit_depth is None \
            or top.exit_depth[1] is None or top.peak is None:
        return None
    return (top.peak, max(top.exit_depth[1], 0))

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
    # [[modify.glyphs]] 対象グリフ指定 (仕様5.7.2/5.7.3)。各要素は
    # {'unicode':int} / {'name':str} / {'gid':int} の併記可 dict。
    # 空 = ソース宣言のみが対象。非空時は対象リストとして扱い、
    # ソース宣言はその部分集合でなければならず (TH073)、宣言の
    # 無い指定グリフは空操作の対象になる (replace では命令除去、
    # keep-append では無操作)。重複は除去する (5.7.3-6)。
    glyphs: list = field(default_factory=list)
    # Replace 時の参照グリフ自動除去の明示オプトイン (compiler7)。
    # True の場合のみ、孤立参照の原因が全て glyph_instr=replace の
    # 非対象グリフであるときに限り、それらを空操作対象 (既存命令
    # 除去) として自動追加する。保持 prep/fpgm の参照等、グリフ
    # 除去で解消できない参照が1件でもあれば従来どおり TH073 で
    # 止め、部分的な自動除去はしない。参照命令自体の書き換えは
    # 行わない。既定 False (列挙は診断・list_orphan_references)。
    auto_remove_referencing_glyphs: bool = False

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
    raw = data[offset:offset + length]
    if tag == "head" and len(raw) >= 12:
        raw = raw[:8] + b"\0\0\0\0" + raw[12:]
    raw += b"\0" * ((4 - len(raw) % 4) % 4)
    # compiler8: 語単位の Python ループを array 一括変換 + sum へ。
    # 加算は mod 2^32 で結合的なので結果は従来と同一。
    words = array("I")
    if words.itemsize != 4:  # 想定外プラットフォームでは従来形
        return sum(struct.unpack(f">{len(raw) // 4}I", raw)) & 0xFFFFFFFF
    words.frombytes(raw)
    if sys.byteorder == "little":
        words.byteswap()
    return sum(words) & 0xFFFFFFFF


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
    # compiler180 (F7): sfnt ヘッダの searchRange/entrySelector/
    # rangeShift は numTables から一意に定まる固定値であり、
    # 矛盾する形はディレクトリ構造不正として止める (固定
    # コーパス M05 実測。層B母集団1,870件は全件整合)。
    _search_range, _entry_selector, _range_shift = struct.unpack(
        ">HHH", data[6:12])
    _max_pow = 1
    _selector = 0
    while _max_pow * 2 <= num_tables:
        _max_pow *= 2
        _selector += 1
    if (_search_range, _entry_selector, _range_shift) != (
            _max_pow * 16, _selector, num_tables * 16 - _max_pow * 16):
        raise ModifyError(
            TH070,
            f"sfnt ヘッダの searchRange={_search_range} "
            f"entrySelector={_entry_selector} "
            f"rangeShift={_range_shift} が numTables={num_tables} "
            "と矛盾し構造として読めない")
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


# compiler9 保存高速化: Modify パイプラインは同一入力を
# source / generate / modify_file で3回 open_input し、そのたびに
# 全テーブルチェックサムを再計算していた (Sazanami 7.7MB で
# 1回約0.06秒CPU)。内容アドレス (長さ + SHA-256) を鍵に不一致
# 一覧だけをキャッシュする。内容が変われば鍵が変わるため陳腐化
# はなく、許可判定 (allow_checksum_mismatch) は呼び出しごとに
# 従来どおり行う。構造破損の TH070 はキャッシュせず毎回送出する。
# 上限4件の FIFO で、大きな入力を保持しない (値はタグ一覧のみ)。
_CHECKSUM_MISMATCH_CACHE: dict[tuple[int, str], list[str]] = {}


def _checksum_mismatches_cached(data: bytes) -> list[str]:
    key = (len(data), hashlib.sha256(data).hexdigest())
    hit = _CHECKSUM_MISMATCH_CACHE.get(key)
    if hit is not None:
        return list(hit)
    mismatched = checksum_mismatches(data)
    if len(_CHECKSUM_MISMATCH_CACHE) >= 4:
        _CHECKSUM_MISMATCH_CACHE.pop(next(iter(_CHECKSUM_MISMATCH_CACHE)))
    _CHECKSUM_MISMATCH_CACHE[key] = list(mismatched)
    return mismatched


def _parse_zero_contour_raw(gid: int, raw: bytes) -> bytes | None:
    """輪郭数0単純グリフの生 glyf データから埋め込み命令列を取り出す。

    生形式には置き場がある (10B ヘッダ + instructionLength uint16 +
    命令列)。fontTools は展開時にこれを捨て、compile では空バイト列に
    するため、Modify の保持 (§5.2) のためには生バイト列を別途捕捉する
    必要がある (round6)。命令長が正なら、末尾のゼロパディングを除いた
    正規化済み生データ (ヘッダ + 長さ + 命令列) を返す。命令長0・空・
    全ゼロパディングは保持対象なしとして None。解釈できない埋め込み
    (長さが範囲を超える、命令列の後に非ゼロの余分なバイトがある等) は
    黙って捨てず TH070 で止める。
    """
    if not raw or not any(raw):
        return None
    if len(raw) < 10:
        raise ModifyError(
            TH070, f"gid={gid} の glyf データがヘッダ長未満 ({len(raw)}B)")
    if struct.unpack(">h", raw[:2])[0] != 0:
        return None
    if len(raw) < 12:
        raise ModifyError(
            TH070,
            f"gid={gid} の輪郭数0グリフに instructionLength がない "
            f"({len(raw)}B)")
    instr_len = struct.unpack(">H", raw[10:12])[0]
    if instr_len > len(raw) - 12:
        raise ModifyError(
            TH070,
            f"gid={gid} の輪郭数0グリフ埋め込み命令長 {instr_len} が "
            f"glyf データ範囲 ({len(raw) - 12}B) を超える")
    trailing = raw[12 + instr_len:]
    if any(trailing):
        raise ModifyError(
            TH070,
            f"gid={gid} の輪郭数0グリフ命令列の後に解釈できない"
            f"非ゼロバイトが {len(trailing)}B ある")
    if instr_len == 0:
        return None
    return raw[:12 + instr_len]


def _scan_zero_contour_embedded(data: bytes) -> dict[int, bytes]:
    """sfnt 生バイト列から輪郭数0グリフ埋め込み命令を gid 別に捕捉する。"""
    num_tables = struct.unpack(">H", data[4:6])[0]
    tables: dict[str, tuple[int, int]] = {}
    for i in range(num_tables):
        entry = 12 + 16 * i
        tag = data[entry:entry + 4].decode("latin-1")
        _checksum, offset, length = struct.unpack(
            ">III", data[entry + 4:entry + 16])
        tables[tag] = (offset, length)
    if not all(tag in tables for tag in ("glyf", "loca", "head", "maxp")):
        return {}
    head_off, head_len = tables["head"]
    maxp_off, maxp_len = tables["maxp"]
    glyf_off, glyf_len = tables["glyf"]
    loca_off, loca_len = tables["loca"]
    if head_len < 52 or maxp_len < 6:
        raise ModifyError(TH070, "head/maxp テーブルが短すぎる")
    loc_format = struct.unpack(
        ">h", data[head_off + 50:head_off + 52])[0]
    if loc_format not in (0, 1):
        raise ModifyError(
            TH070, f"head.indexToLocFormat={loc_format} が不正")
    num_glyphs = struct.unpack(">H", data[maxp_off + 4:maxp_off + 6])[0]
    entry_size = 2 if loc_format == 0 else 4
    if loca_len < entry_size * (num_glyphs + 1):
        raise ModifyError(TH070, "loca テーブルが numGlyphs に対して短い")
    # compiler8: loca は一括 unpack (値は従来の逐次 unpack と同一)。
    if loc_format == 0:
        loca = list(map((2).__mul__, _packed_struct(
            f">{num_glyphs + 1}H").unpack_from(data, loca_off)))
    else:
        loca = list(_packed_struct(
            f">{num_glyphs + 1}I").unpack_from(data, loca_off))
    embedded: dict[int, bytes] = {}
    for gid in range(num_glyphs):
        start, end = loca[gid], loca[gid + 1]
        if end < start or end > glyf_len:
            raise ModifyError(
                TH070,
                f"gid={gid} の loca 範囲 [{start}, {end}) が "
                f"glyf テーブル長 {glyf_len} の範囲外")
        # 早期剪定: ヘッダ長以上で輪郭数 != 0 のグリフは
        # _parse_zero_contour_raw が必ず None を返すため、生データの
        # コピーと全バイト走査を省く (診断・結果は不変)。
        if end - start >= 10 and struct.unpack(
                ">h", data[glyf_off + start:glyf_off + start + 2])[0] != 0:
            continue
        parsed = _parse_zero_contour_raw(
            gid, data[glyf_off + start:glyf_off + end])
        if parsed is not None:
            embedded[gid] = parsed
    return embedded


def _embedded_zero_contour(font: TTFont) -> dict[int, bytes]:
    """捕捉済み輪郭数0埋め込み命令 (gid -> 正規化生データ)。

    open_input 経由では生 sfnt 走査結果が font に付いている。直接
    TTFont を渡された場合は、まだ展開されていない glyph.data が残って
    いればそこから捕捉する。fontTools が既に展開して捨てた後は検出
    できない (FAIL として報告に明記する)。
    """
    stashed = getattr(font, "_ts_zero_contour_instr", None)
    if stashed is not None:
        return stashed
    embedded: dict[int, bytes] = {}
    if "glyf" in font:
        glyf = font["glyf"]
        for gid, name in enumerate(font.getGlyphOrder()):
            raw = glyf.glyphs[name].__dict__.get("data") \
                if name in glyf.glyphs else None
            if raw:
                parsed = _parse_zero_contour_raw(gid, raw)
                if parsed is not None:
                    embedded[gid] = parsed
    font._ts_zero_contour_instr = embedded
    return embedded


def _check_dsig_raw(raw: bytes | None) -> None:
    """実署名付き DSIG を TH070 で止める (compiler25 裁定)。

    DSIG の署名はフォント全体 (DSIG 自体と checkSumAdjustment を
    除く) に対するもので、Modify で内容を変えれば必ず陳腐化する。
    バイト保持すれば無効な署名を「署名済み」の見かけのまま出力し、
    黙って除去すれば保持規則 (§5.1) の例外を警告なしに作る。
    警告には新規診断コードの登録が要るため、現行では安全側に
    倒して非対応入力として拒否する (TH070 再利用、新規コードなし)。
    署名数0のダミー DSIG (実フォントの大半) は署名が無く陳腐化も
    しないため、従来どおりバイト保持で受理する。署名の暗号学的
    検証はしない: 署名レコードが1件でもあれば、既に無効な署名でも
    拒否する (有効性を証明できないため)。構造として署名数0と
    確定できない DSIG (短すぎる・未知 version) も TH070 とする。
    """
    if raw is None:
        return
    if len(raw) < 8:
        raise ModifyError(
            TH070,
            f"DSIG テーブルが短すぎる ({len(raw)}B): "
            "署名の有無を確定できないため非対応")
    version, num_sigs, _flags = struct.unpack(">IHH", raw[:8])
    if version != 1:
        raise ModifyError(
            TH070,
            f"DSIG version {version} は非対応: "
            "署名の有無を確定できないため処理しない")
    if num_sigs >= 1:
        raise ModifyError(
            TH070,
            f"DSIG に実署名が {num_sigs} 件あるフォントは非対応: "
            "Modify 後の署名は無効になるため、署名を保持したまま"
            "出力しない。DSIG を除去した未署名フォントを入力し、"
            "必要なら出力後に再署名してください")


def _raw_table(data: bytes, tag: str) -> bytes | None:
    """sfnt 生バイト列から指定テーブルの生バイト列を取り出す。"""
    num_tables = struct.unpack(">H", data[4:6])[0]
    for i in range(num_tables):
        entry = 12 + 16 * i
        if data[entry:entry + 4].decode("latin-1") != tag:
            continue
        _cs, offset, length = struct.unpack(
            ">III", data[entry + 4:entry + 16])
        return data[offset:offset + length]
    return None


def _check_dsig_font(font: TTFont) -> None:
    """TTFont 経由でも実署名 DSIG を止める (open_input 迂回対策)。

    open_input 経由では生バイト列が font に付いており、それを見る
    (lazy テーブルを展開するとダミー DSIG のバイト保持が壊れ得る
    ため)。直接 TTFont を渡された場合は reader の生バイト列を
    展開なしで読み、reader が無い場合のみテーブルオブジェクトを
    見る。open_input 後に DSIG が差し替え・追加された場合
    (font.tables に実体化している) は現在のオブジェクトを優先する。
    """
    tables = getattr(font, "tables", {}) or {}
    if "DSIG" in tables and tables["DSIG"] is not None:
        table = tables["DSIG"]
        num = getattr(table, "usNumSigs", None)
        records = getattr(table, "signatureRecords", None)
        if (isinstance(num, int) and num >= 1) or records:
            _check_dsig_raw(struct.pack(
                ">IHH", 1, max(num or 0, len(records or [])), 0))
        if num == 0 and not records:
            return
        _check_dsig_raw(table.compile(font))
        return
    stashed = getattr(font, "_ts_dsig_raw", None)
    if stashed is not None:
        _check_dsig_raw(stashed)
        return
    if "DSIG" not in font:
        return
    reader = getattr(font, "reader", None)
    entry = getattr(reader, "tables", {}).get("DSIG") \
        if reader is not None else None
    if entry is not None:
        try:
            pos = reader.file.tell()
            try:
                reader.file.seek(entry.offset)
                raw = reader.file.read(entry.length)
            finally:
                reader.file.seek(pos)
        except Exception:
            raw = None
        if raw is not None and len(raw) == entry.length:
            _check_dsig_raw(raw)
            return
    _check_dsig_raw(font["DSIG"].compile(font))


def _check_container_declaration(font: TTFont) -> None:
    """容器宣言 (flavor・flavorData・sfntVersion) の不整合を
    TH070 で止める (compiler91 系統A)。

    ファイル経路 (open_input) は従来から WOFF/WOFF2・TTC・
    CFF (OTTO)・未知 sfnt を TH070 としていたが、直接 TTFont
    では容器宣言を検証していなかった。実測 (是正前、3グリフ
    合成フォントを全テーブル実体化した構築形・読込後に宣言
    だけ書き換えた形): flavor='woff'/'woff2' は plan_bases・
    make_plan・apply_modify・generate_payload・
    program_from_source の全入口を素通りし、保存すると
    非対応容器 WOFF/WOFF2 の出力が黙って生成された。
    flavor='xyz'・1・True は保存時に未捕捉 AssertionError、
    flavor=''・False は黙って通常容器へ正規化された。
    flavor=None でも flavorData が残る形 (WOFF 読込後に
    flavor だけ消した形を含む) はメタデータ等が保存時に
    黙って落ちた。sfntVersion='OTTO' は glyf テーブルを
    持つまま CFF 容器として出力され再入力で TH070 になる
    壊れた出力となり、'ttcf'・'XXXX'・None・属性欠落は
    保存時に未捕捉例外となった。実 WOFF/WOFF2 ファイルを
    読んで実体化した形は従来も loca 生判定の TH070 で
    止まっていたが、診断が容器でなく loca の不整合を
    指していた。

    Modify の対応容器は通常 sfnt (SUPPORTED_SFNT) のみで
    あり、flavor 付き容器への変換・メタデータの破棄・
    sfntVersion の書き換えは入力の黙った変換になるため、
    修復・変換して継続せず構造として読めない入力として
    既存コード TH070 (新規診断なし、WOFF/WOFF2・TTC・
    OTTO は open_input と同じ文面) で止める。判定は
    open_input・plan_bases・make_plan・apply_modify・
    generate_payload・program_from_source の全入口冒頭で、
    部分変更前に行う (make_plan 後に書き換えられた形や
    make_plan を経ない直接 apply_modify でも止める)。
    一方、輪郭抽出・CapHeight 参照 (generate.extract_outline・
    cap_height_ref) は WOFF 読込形の既存受理を維持する
    ため本判定の対象外とし、そちらでは呼ばない。flavor と
    flavorData の両方を消した WOFF 由来形や sfntVersion を
    対応値へ書き換えた形は通常容器の構築形と区別できず
    残FAILとする。正常入力 (flavor・flavorData とも None、
    sfntVersion が SUPPORTED_SFNT) の生成バイトは不変で
    ある。
    """
    missing = object()
    flavor = getattr(font, "flavor", missing)
    if flavor is missing:
        raise ModifyError(
            TH070, "flavor がなく容器宣言が読めず"
            "構造として読めない")
    if flavor in ("woff", "woff2"):
        raise ModifyError(TH070, "WOFF/WOFF2 は非対応")
    if flavor is not None:
        raise ModifyError(
            TH070,
            f"flavor={flavor!r} が不正 "
            "(None でなければならない。flavor 付き容器は"
            "非対応)")
    flavor_data = getattr(font, "flavorData", missing)
    if flavor_data is missing:
        raise ModifyError(
            TH070, "flavorData がなく容器宣言が読めず"
            "構造として読めない")
    if flavor_data is not None:
        raise ModifyError(
            TH070,
            "flavor=None なのに flavorData が残っており"
            "保存時にメタデータ等が黙って落ちるため"
            "構造として読めない")
    sfnt_version = getattr(font, "sfntVersion", missing)
    if sfnt_version is missing:
        raise ModifyError(
            TH070, "sfntVersion がなく容器宣言が読めず"
            "構造として読めない")
    if sfnt_version == "ttcf":
        raise ModifyError(
            TH070, "TTC (フォントコレクション) は非対応")
    if sfnt_version == "OTTO":
        raise ModifyError(TH070, "CFF 輪郭 (OTTO) は非対応")
    if not isinstance(sfnt_version, str) \
            or sfnt_version not in SUPPORTED_SFNT:
        raise ModifyError(
            TH070,
            f"sfntVersion={sfnt_version!r} が不正 "
            "(対応する sfnt バージョンでなければ"
            "ならない)")


def _check_required_tables(font: TTFont,
                           entities_only: bool = False) -> None:
    """必須テーブル全般の欠落・実体 None を TH070 で止める
    (compiler66・102)。

    ファイル経路 (open_input) は従来から必須テーブル検査で
    TH070 としていたが、open_input を経ない直接 TTFont では
    hhea/hmtx (compiler64/65) 以外は検証が無かった。実測
    (是正前): cmap/post 欠落は make_plan・apply_modify を
    素通りし、必須テーブルを欠いた出力が黙って生成された
    (安全側でない既存受理)。head/maxp/glyf/loca 欠落は
    make_plan 内で未捕捉 KeyError となった。欠けた内容は
    他のテーブルから一意に定まらず修復できないため、
    構造として読めない入力として TH070 とする (仕様5.7.1節
    の loca 切断・glyf 切断、compiler62〜65 と同扱い。
    新規診断コードなし)。有無の判定は lazy テーブルを
    実体化せず、正常入力の生成バイトは不変である。
    判定は open_input・make_plan・apply_modify 冒頭の
    全入口で行う (make_plan 後に削除された形や make_plan を
    経ない直接 apply_modify でも部分変更前に止める)。

    compiler102: 残っていた入口不整合を是正する。実測
    (是正前、3グリフ合成フォントの構築形・reader 残存形・
    lazy 形): cmap 欠落は plan_bases を受理し保存すると
    cmap を欠いた出力が黙って生成され、cmap・glyf 欠落は
    program_from_source が未捕捉 KeyError となった
    (open_input・make_plan・apply_modify・generate_payload
    は TH070)。必須テーブルの実体が明示的に None の形
    (font.tables[tag] = None) は、hmtx では全入口
    (plan_bases・make_plan・apply_modify・
    generate_payload・program_from_source) を受理し
    保存時に未捕捉 AttributeError となり、glyf では
    generate_payload・program_from_source が未捕捉
    KeyError、reader が残る cmap・hmtx の None は全入口を
    受理し保存時に未捕捉 AttributeError となった
    (kern・gasp・name・OS/2・hhea の実体 None は
    compiler96〜100 で TH070 済み)。欠けた実体は他の
    テーブルから一意に定まらず、reader の生バイト列から
    黙って復活させる形は実体化の有無で結果が変わるため、
    既存コード TH070 (新規診断なし) で部分変更前に止める。

    判定は open_input・make_plan・apply_modify 冒頭
    (modify_file は open_input 経由) に加え、plan_bases・
    generate_payload・program_from_source では実体 None
    だけを入口直後 (entities_only。実体化で None が
    置き換わる前に捕捉し、make_plan 側と同一境界にする)
    に、欠落を含む全判定をメトリクステーブル対判定
    (compiler101) の直後に行い、既存構造診断・対判定が
    先に立つ優先順は変えない。lazy 未実体化 (tables に
    項目が無い形)・stub 辞書形 (値 None が存在を表す形)・
    extract_outline の対象限定受理は維持する。正常入力
    バイトは不変である。
    """
    tables = getattr(font, "tables", None)
    for tag in REQUIRED_TABLES:
        if not entities_only:
            try:
                present = tag in font
            except Exception:
                # tables だけを持つ stub 形は tables の有無で見る
                present = isinstance(tables, dict) \
                    and tag in tables
            if not present:
                raise ModifyError(
                    TH070, f"必須テーブル {tag} がない")
        if isinstance(tables, dict) and tag in tables \
                and tables[tag] is None \
                and not isinstance(font, dict):
            raise ModifyError(
                TH070,
                f"必須テーブル {tag} の実体が None で"
                "構造として読めない")


# 実体 None の文面・判定を既に持つテーブル (必須8件は
# _check_required_tables、kern・gasp・name・OS/2・hhea/vhea は
# compiler96〜100 の個別判定)。compiler103 の任意テーブル
# 判定ではこれらを除き、既存文面を変えない。
_TABLE_ENTITY_NONE_HANDLED = frozenset(REQUIRED_TABLES) | {
    "kern", "gasp", "name", "OS/2", "hhea", "vhea"}


def _validate_program(program):
    """Program 実体の内容が一意に定まるか判定する
    (compiler111)。定まれば命令列バイト列を、定まらなければ
    (None, 理由) を返す。判定では対象の getBytecode/compile を
    呼ばない (任意コード実行・副作用・呼ぶたびに変わる戻り値を
    避ける)。assembly の内容だけは、素の Program の複製へ
    組み立てて検証する (対象自体は変更しない)。

    compiler110 までは assembly の内容・getBytecode 戻り値の形を
    残FAILとしていた。実測 (是正前): assembly のみの未知
    ニーモニック・構文不正・PUSH 範囲外・INSTR999 等は
    plan_bases・make_plan・apply_modify・generate_payload で
    未捕捉 KeyError/tt_instructions_error/AssertionError/
    AttributeError、program_from_source では受理 (保存時
    未捕捉例外) となった。bytecode と併存する assembly は
    内容が乖離・不正・文字列でない形でも全入口受理され、
    保存は bytecode 側だけが残り assembly は黙って落ちた
    (どちらが正か定まらない)。getBytecode を持つ構築形
    (Program でない形) は戻り値が str/list/int/None/array の
    形で未捕捉例外・黙った再解釈・保存時例外に分かれ、
    呼ぶたびに変わる戻り値・例外を投げる形・bytecode と
    別内容を返す Program サブクラス/インスタンス上書き・
    _assemble 上書き・bytecode array の tobytes 上書き・
    assembly list サブクラスの状態依存イテレーション・
    program/bytecode のプロパティ上書きも全入口受理され、
    走査内容と保存内容が乖離した。これらは戻り値を1回
    呼んで確かめても次回の一致・副作用の無さは証明できない
    ため、fontTools の Program そのものの振る舞い
    (上書きなし) と、組み立て可能な assembly・bytecode と
    一致する assembly だけを受理し、他は TH070 とする。
    上書きのない Program サブクラス・空 Program・
    assembly 列形 (list/tuple)・array('b') bytecode・
    bytecode と一致する assembly (getAssembly(preserve=True)
    生成形を含む) は既存受理を維持する。
    """
    if not isinstance(program, ttProgram.Program):
        return None, "program が命令列でなく構造として読めない"
    if type(program).__getattribute__ \
            is not object.__getattribute__:
        return None, ("program の属性取得が上書きされており"
                      "保存内容が定まらない")
    try:
        fields = object.__getattribute__(program, "__dict__")
    except AttributeError:
        fields = None
    if type(fields) is not dict:
        return None, "program が命令列でなく構造として読めない"
    for name in ("getBytecode", "_assemble"):
        if name in fields:
            if not callable(fields[name]):
                return None, ("program が命令列でなく"
                              "構造として読めない")
            return None, (f"program.{name} が上書きされており"
                          "保存内容が定まらない")
        if getattr(type(program), name, None) \
                is not getattr(ttProgram.Program, name):
            if not callable(getattr(type(program), name, None)):
                return None, ("program が命令列でなく"
                              "構造として読めない")
            return None, (f"program.{name} が上書きされており"
                          "保存内容が定まらない")
    for name in ("bytecode", "assembly"):
        if any(name in vars(cls)
               for cls in type(program).__mro__):
            return None, (f"program.{name} が上書きされており"
                          "保存内容が定まらない")
    missing = object()
    bytecode = fields.get("bytecode", missing)
    bytecode_bytes = None
    if bytecode is not missing:
        # 実フォント・fromBytecode の形は array('B')。
        # 1バイト要素の array('b') はバイト列として同内容
        # のため維持し、多バイト要素・bytes/str/list 等は
        # getBytecode が未捕捉例外か長さの黙った再解釈に
        # なるため止める (compiler110)。
        if not isinstance(bytecode, array) \
                or bytecode.typecode not in ("B", "b"):
            return None, ("program.bytecode がバイト列でなく"
                          "構造として読めない")
        if type(bytecode).__getattribute__ \
                is not array.__getattribute__ \
                or type(bytecode).tobytes is not array.tobytes \
                or "tobytes" in getattr(bytecode, "__dict__", {}):
            return None, ("program.bytecode.tobytes が"
                          "上書きされており保存内容が定まらない")
        bytecode_bytes = bytecode.tobytes()
    assembly = fields.get("assembly", missing)
    if assembly is missing:
        # 空 Program は空命令列の既存受理。
        return (bytecode_bytes if bytecode_bytes is not None
                else b""), None
    if not isinstance(assembly, (list, tuple)) or any(
            not isinstance(line, str) for line in assembly):
        return None, ("program.assembly が文字列の列でなく"
                      "構造として読めない")
    _seq = list if isinstance(assembly, list) else tuple
    if type(assembly).__iter__ is not _seq.__iter__ \
            or type(assembly).__getattribute__ \
            is not _seq.__getattribute__:
        return None, ("program.assembly の走査が上書きされて"
                      "おり保存内容が定まらない")
    # assembly の内容は複製で組み立てて検証する。未知
    # ニーモニック・構文不正・PUSH 範囲外等は保存時と同じ
    # 例外になるため、ここで TH070 に倒す。対象の
    # getBytecode は呼ばないので、assembly のみの形でも
    # bytecode のキャッシュ等の副作用は判定では生じない。
    probe = ttProgram.Program()
    probe.assembly = list(assembly)
    try:
        assembled = probe.getBytecode()
    except Exception:
        return None, ("program.assembly が命令列として"
                      "読めない")
    if bytecode_bytes is not None and assembled != bytecode_bytes:
        return None, ("program.assembly と bytecode が"
                      "一致せずどちらが正か定まらない")
    return assembled, None


def _check_program_table(tag: str, table) -> None:
    """prep/fpgm 実体の program の形を TH070 で止める
    (compiler110・111)。判定本体は _check_table_entities
    参照。"""
    from fontTools.ttLib.tables._f_p_g_m import table__f_p_g_m
    from fontTools.ttLib.tables._p_r_e_p import table__p_r_e_p
    # prep/fpgm は保持専用でなく、入口が program を走査し
    # 保存が program から再コンパイルする。生バイト列保持
    # (DefaultTable)・compile 構築形・汎用サブクラスは
    # 走査内容と保存内容が乖離し得る (program と data/
    # compile 戻り値が別内容でも全入口受理・保存は後者)
    # ため、program から再コンパイルする実体クラスで
    # なければならない。prep/fpgm 両クラスは同形のため
    # 相互配置の既存受理は維持する。
    if not isinstance(table, (table__p_r_e_p, table__f_p_g_m)):
        raise ModifyError(
            TH070,
            f"テーブル {tag} の実体が prep/fpgm テーブルでなく"
            "構造として読めない")
    # compiler111: compile の上書き (サブクラス・インスタンス
    # 影) は、走査する program と別内容・バイト列でない値・
    # 例外・呼ぶたびに変わる値・program 自体の書き換えを
    # 保存時に生じさせ得るが、判定で呼ぶと副作用そのものが
    # 起き、1回の戻り値では次回一致も証明できない。
    # fontTools の compile そのもの (上書きなし) だけを受理
    # する。属性取得の上書き・program プロパティも同様に、
    # 判定で読んだ program と保存時に読む program が
    # 乖離し得るため止める。
    if type(table).__getattribute__ \
            is not object.__getattribute__:
        raise ModifyError(
            TH070,
            f"テーブル {tag} の属性取得が上書きされており"
            "保存内容が定まらない")
    try:
        fields = object.__getattribute__(table, "__dict__")
    except AttributeError:
        fields = None
    if type(fields) is not dict:
        raise ModifyError(
            TH070,
            f"テーブル {tag} の program がなく"
            "構造として読めない")
    if "compile" in fields \
            or getattr(type(table), "compile", None) \
            is not table__f_p_g_m.compile:
        raise ModifyError(
            TH070,
            f"テーブル {tag} の compile が上書きされており"
            "保存内容が定まらない")
    if any("program" in vars(cls) for cls in type(table).__mro__):
        raise ModifyError(
            TH070,
            f"テーブル {tag} の program が上書きされており"
            "保存内容が定まらない")
    missing = object()
    program = fields.get("program", missing)
    if program is missing:
        raise ModifyError(
            TH070,
            f"テーブル {tag} の program がなく"
            "構造として読めない")
    _bytecode, reason = _validate_program(program)
    if reason is not None:
        raise ModifyError(TH070, f"テーブル {tag} の {reason}")


def _check_cvt_table(table) -> None:
    """cvt 実体の values の形を TH070 で止める
    (compiler110)。判定本体は _check_table_entities 参照。"""
    from fontTools.ttLib.tables._c_v_t import table__c_v_t
    if not isinstance(table, table__c_v_t):
        raise ModifyError(
            TH070,
            "テーブル cvt の実体が cvt テーブルでなく"
            "構造として読めない")
    missing = object()
    values = getattr(table, "values", missing)
    if values is missing:
        raise ModifyError(
            TH070,
            "テーブル cvt の values がなく構造として読めない")
    # 実フォント・構築形の values は array('h') (int16)。
    # list/str 等は全入口受理・保存時未捕捉例外となり、
    # array('H'/'i'/'d' 等) は要素の黙った再解釈で
    # 件数・符号・値が化けたまま保存されるため止める。
    if not isinstance(values, array) or values.typecode != "h":
        raise ModifyError(
            TH070,
            "テーブル cvt の values が int16 配列でなく"
            "構造として読めない")


def _check_table_compile(tag: str, table, default_table) -> None:
    """保持テーブル全般の compile の形を TH070 で止める
    (compiler112)。判定本体は _check_table_entities 参照。

    prep/fpgm は compiler111 で compile 上書きまで止めたが、
    それ以外の保持テーブルは残っていた。実測 (是正前、
    3グリフ合成フォントの構築形): GSUB・name・head・glyf・
    cvt・未知タグ等の compile 上書き (サブクラス・
    インスタンス影) と compile を持つ構築形
    (DefaultTable でない実体) は、戻り値が走査内容と別内容・
    状態依存でも plan_bases・make_plan・apply_modify・
    generate_payload・program_from_source の全入口を受理し
    保存内容が乖離し、戻り値が str/None・例外を投げる形は
    全入口受理・保存時未捕捉例外となった。DefaultTable
    サブクラス (生保持形) の data 欠落・str も全入口受理・
    保存時未捕捉例外となった (data 判定は実体が
    DefaultTable そのものの場合だけだった)。判定で対象の
    compile を呼ぶと任意コード実行と副作用が起き、1回の
    戻り値では次回一致も証明できないため、呼ばずに
    fontTools そのものの compile (上書きなし) であること
    だけを確かめる。実在フォントの実体化済みテーブルは
    全て DefaultTable のサブクラスで compile の所有元は
    fontTools.ttLib.tables 配下であるため (システムフォント
    1,845件で実測)、誤拒否なしに閉じられる。

    境界: 実体は DefaultTable のインスタンスでなければ
    ならず (compile 構築形は止める)、属性取得
    (__getattribute__/__getattr__) の上書きとインスタンス
    影の compile は止め、クラスの compile は MRO 中の
    最初の fontTools テーブルクラス (正規クラス) が継承する
    compile そのもの (同一オブジェクト) でなければならず、
    その関数の出自 (__module__/__qualname__) が所有クラスと
    一致しない形 (正規クラス自体への差し替え) も止める。
    compile が DefaultTable のもの (生保持形。未知タグの
    DefaultTable・そのサブクラス・TTFA/TSIV 等の正規
    クラス) は、保存内容が data そのものになるため data が
    バイト列であることまで確かめる。上書きのない
    サブクラス・正規クラスそのもの・生保持 data の
    bytes/bytearray・lazy 未実体化・stub 形・GlyphOrder
    疑似テーブル・対象限定入口の既存受理は維持する。
    """
    if not isinstance(table, default_table):
        # prep/fpgm/cvt の compile 構築形は既存の個別文面を
        # 維持する (compiler110。compile を持たない実体は
        # compiler109 の汎用文面が先に立つ)。compile の
        # 有無は記述子を呼ばずに素の値で見る。
        raw_compile = None
        fields0 = getattr(table, "__dict__", None)
        if isinstance(fields0, dict) and "compile" in fields0:
            raw_compile = fields0["compile"]
        else:
            for cls in type(table).__mro__:
                if "compile" in vars(cls):
                    raw_compile = vars(cls)["compile"]
                    break
        if callable(raw_compile) or hasattr(
                raw_compile, "__get__"):
            if tag in ("prep", "fpgm"):
                raise ModifyError(
                    TH070,
                    f"テーブル {tag} の実体が prep/fpgm "
                    "テーブルでなく構造として読めない")
            if tag == "cvt ":
                raise ModifyError(
                    TH070,
                    "テーブル cvt の実体が cvt テーブルでなく"
                    "構造として読めない")
        raise ModifyError(
            TH070,
            f"テーブル {tag} の実体がテーブルでなく"
            "構造として読めない")
    # 属性取得の上書きは、判定で読んだ内容と保存時に
    # compile が読む内容・compile 自体の解決を乖離させ得る
    # (prep/fpgm は compiler111 で同じ文面で止めている)。
    if type(table).__getattribute__ \
            is not object.__getattribute__ or any(
                "__getattr__" in vars(cls)
                and not cls.__module__.startswith("fontTools.")
                for cls in type(table).__mro__):
        raise ModifyError(
            TH070,
            f"テーブル {tag} の属性取得が上書きされており"
            "保存内容が定まらない")
    try:
        fields = object.__getattribute__(table, "__dict__")
    except AttributeError:
        fields = None
    if fields is not None and type(fields) is not dict \
            and tag not in ("prep", "fpgm"):
        # prep/fpgm の辞書差し替えは既存文面 (program が
        # ない) を維持するため _check_program_table へ委ねる。
        raise ModifyError(
            TH070,
            f"テーブル {tag} の実体がテーブルでなく"
            "構造として読めない")
    if isinstance(fields, dict) \
            and dict.__contains__(fields, "compile"):
        raise ModifyError(
            TH070,
            f"テーブル {tag} の compile が上書きされており"
            "保存内容が定まらない")
    mro = type(table).__mro__
    canonical = next(
        cls for cls in mro
        if cls.__module__.startswith("fontTools.ttLib.tables"))
    expected_owner = next(
        cls for cls in canonical.__mro__
        if "compile" in vars(cls))
    expected = vars(expected_owner)["compile"]
    actual_owner = next(
        cls for cls in mro if "compile" in vars(cls))
    if vars(actual_owner)["compile"] is not expected \
            or getattr(expected, "__module__", None) \
            != expected_owner.__module__ \
            or getattr(expected, "__qualname__", None) \
            != expected_owner.__qualname__ + ".compile":
        raise ModifyError(
            TH070,
            f"テーブル {tag} の compile が上書きされており"
            "保存内容が定まらない")
    if expected_owner is default_table \
            and tag not in ("prep", "fpgm", "cvt "):
        # prep/fpgm/cvt の生保持・汎用サブクラスは既存の
        # 個別判定 (_check_program_table/_check_cvt_table)
        # がクラス不正として止めるため、ここでは data の
        # 形を問わず既存文面・優先順を維持する。
        # 生保持形は compile が data をそのまま返すため、
        # data がバイト列の場合だけ保存・再読込で同じ
        # 内容になる (compiler109 の DefaultTable そのもの
        # の判定をサブクラス・正規生保持クラスへ広げる)。
        missing = object()
        if isinstance(fields, dict):
            data = dict.get(fields, "data", missing)
        else:
            try:
                data = object.__getattribute__(table, "data")
            except AttributeError:
                data = missing
        if data is missing or data is None:
            raise ModifyError(
                TH070,
                f"テーブル {tag} の保持バイト列 data が"
                "なく構造として読めない")
        if not isinstance(data, (bytes, bytearray)):
            raise ModifyError(
                TH070,
                f"テーブル {tag} の保持バイト列 data が"
                "バイト列でなく構造として読めない")


def _check_cmap_table_aux(font: TTFont) -> None:
    """cmap テーブル自体の補助メソッド上書きを TH070 で
    止める (compiler117)。

    compiler115 残FAIL「cmap テーブル自体の補助メソッド
    上書き」を是正する。実測 (是正前、3グリフ合成
    フォントの展開済み構築形): getBestCmap インスタンス
    影 (例外を投げる・文字列を返す) は plan_bases・
    make_plan・apply_modify・generate_payload を受理し、
    program_from_source では未捕捉 RuntimeError/TypeError
    となった (同経路は font.getBestCmap() で既知グリフ・
    文字別名を決める)。getcmap 影 (None を返す) は
    全入口受理され、文字リテラル宣言が cmap にあるのに
    TH071 へ化けた。getBestCmap・buildReversed・
    decompile・ensureDecompiled 影と getBestCmap を
    上書きするサブクラス、tables/tableVersion プロパティ
    (判定が読む __dict__ の値と compile・補助メソッドが
    読む値が乖離する。tables=[] を返す形は全入口受理され
    cmap を欠いた保存内容になった) も全入口受理された。
    DefaultTable 生バイト列形へ getBestCmap 影・duck
    クラスを付けた形も全入口受理され、ソース経路だけが
    その戻り値で決まった。判定で対象の補助メソッドを
    呼ぶと任意コード実行と副作用が起き、1回の戻り値では
    次回一致も証明できないため、呼ばずに fontTools の
    正規クラスそのものの振る舞い (上書きなし) である
    ことだけを確かめる。実在フォントの cmap 実体は全て
    正規クラスそのものであるため (システムフォントで
    実測)、誤拒否なしに閉じられる。

    境界: 実体化済み cmap 実体について、判定・保存・
    実体化経路が呼ぶ補助メソッド getcmap・getBestCmap・
    buildReversed・decompile・ensureDecompiled の
    インスタンス影がないこと、クラスの各メソッドが
    正規クラス (table__c_m_a_p) のもの (同一
    オブジェクト) で関数の出自が所有クラスと一致する
    こと (正規クラス自体への差し替えも止める)、
    tables・tableVersion のクラス記述子 (プロパティ等)
    がないことを、既存コード TH070 (新規診断なし) で
    確かめる。属性取得 (__getattribute__/__getattr__) の
    上書きは compiler112 のテーブル判定が既に止めるため、
    ここではインスタンス影だけを同じ文面で止める。
    正規クラスでない実体 (DefaultTable 生バイト列形等)
    は、getcmap・getBestCmap・buildReversed・
    ensureDecompiled を影・クラスで提供する形だけを
    止める (ソース経路・グリフ順導出がその戻り値で
    決まるため)。判定は _check_table_entities 内で
    cmap テーブル compile 判定の直後・サブテーブル判定の
    前に全入口 (open_input・plan_bases・make_plan・
    apply_modify・generate_payload・
    program_from_source) で行い、部分変更前に止める。
    未実体化の lazy 入力は cmap を実体化せず判定を省く
    (ファイル由来の実体に Python 上書きは生じない)。
    上書きのないサブクラス・同一関数のクラス再代入・
    影のない DefaultTable 生バイト列形・stub 形・
    対象限定入口 (extract_outline・cap_height_ref・
    resolve_glyph・glyph_point_count 等。補助メソッドを
    呼ばず実体構造を直接読む) の既存受理は維持する。
    判定・保存経路で呼ばれないメソッド (toXML・
    fromXML) の上書き、正規クラスでない実体の
    decompile 上書き、cmap 以外のテーブル内部部品の
    compile 上書き、tables 列・cmap 辞書のサブクラス
    上書き、出自まで偽る差し替え等の判定材料自体を
    偽るものは残FAILとする。正常入力バイトは不変である。
    """
    if not isinstance(font, TTFont):
        return            # stub 形は既存境界を維持する
    tables = getattr(font, "tables", None)
    if not isinstance(tables, dict):
        return
    cmap_table = tables.get("cmap")
    if cmap_table is None:
        return            # 未実体化・欠落・実体 None は既存判定へ
    try:
        fields = object.__getattribute__(cmap_table, "__dict__")
    except AttributeError:
        return            # 形不正は既存判定へ委ねる
    if not isinstance(fields, dict):
        return
    if dict.__contains__(fields, "__getattribute__") \
            or dict.__contains__(fields, "__getattr__"):
        raise ModifyError(
            TH070,
            "テーブル cmap の属性取得が上書きされており"
            "保存内容が定まらない")
    if not isinstance(cmap_table, table__c_m_a_p):
        # 生バイト列形等は既存受理を維持するが、補助
        # メソッドを提供する形は判定材料がその戻り値に
        # なるため止める (影・duck クラスとも呼ばない)。
        for method in ("getcmap", "getBestCmap",
                       "buildReversed", "ensureDecompiled"):
            if dict.__contains__(fields, method) or any(
                    method in vars(cls)
                    for cls in type(cmap_table).__mro__):
                raise ModifyError(
                    TH070,
                    f"テーブル cmap の {method} が上書きされて"
                    "おり保存内容が定まらない")
        return
    for method in ("getcmap", "getBestCmap", "buildReversed",
                   "decompile", "ensureDecompiled"):
        if dict.__contains__(fields, method):
            raise ModifyError(
                TH070,
                f"テーブル cmap の {method} が上書きされており"
                "保存内容が定まらない")
        expected_owner = next(
            cls for cls in table__c_m_a_p.__mro__
            if method in vars(cls))
        expected = vars(expected_owner)[method]
        actual_owner = next(
            (cls for cls in type(cmap_table).__mro__
             if method in vars(cls)), None)
        if actual_owner is None \
                or vars(actual_owner)[method] is not expected \
                or getattr(expected, "__module__", None) \
                != expected_owner.__module__ \
                or getattr(expected, "__qualname__", None) \
                != expected_owner.__qualname__ + "." + method:
            raise ModifyError(
                TH070,
                f"テーブル cmap の {method} が上書きされており"
                "保存内容が定まらない")
    # tables・tableVersion は compile と補助メソッドが読む
    # 欄であり、クラス記述子は判定が読む __dict__ の値と
    # 保存時に読む値を乖離させ得る (compiler111 の
    # program プロパティと同境界)。記述子は呼ばない。
    for field in ("tables", "tableVersion"):
        if any(field in vars(cls)
               for cls in type(cmap_table).__mro__):
            raise ModifyError(
                TH070,
                f"テーブル cmap の {field} が上書きされており"
                "保存内容が定まらない")


def _check_cmap_subtable_compile(font: TTFont) -> None:
    """cmap サブテーブルの compile・補助メソッド上書きを
    TH070 で止める (compiler115)。

    compiler112〜114 残FAIL「テーブル内部部品の compile
    上書き」のうち、必須テーブル cmap のサブテーブルを
    是正する。実測 (是正前、3グリフ合成フォントの展開済み
    構築形): 形式4サブテーブルの compile インスタンス影
    (別対応を返す)・compile を上書きするサブクラスは
    plan_bases・make_plan・apply_modify・
    generate_payload・program_from_source の全入口を
    受理し、判定で走査した cmap 辞書と保存内容が乖離した
    (保存ハッシュが正常形と不一致)。戻り値が str・例外を
    投げる compile 影も全入口受理・保存時未捕捉例外と
    なった。生データ形の decompile・ensureDecompiled 影
    (別対応を設定) も全入口受理・保存内容乖離となった
    (保存段が cmap 属性取得で遅延展開を起こすため)。
    判定で対象の compile 等を呼ぶと任意コード実行と
    副作用が起き、1回の戻り値では次回一致も証明できない
    ため、呼ばずに fontTools の正規クラスそのものの
    振る舞い (上書きなし) であることだけを確かめる。
    実在フォントのサブテーブル実体は全て正規クラス
    そのものであるため (システムフォントで実測)、
    誤拒否なしに閉じられる。

    境界: 実体化済み cmap (table__c_m_a_p) の全サブ
    テーブルについて、形式と正規クラスが一致する形
    (不一致・形式不正・tables が列でない形は既存の
    cmap 判定の文面・優先順を保つためここでは除く) に
    ついて、属性取得 (__getattribute__) の上書きと、
    compile・decompile・decompileHeader・
    ensureDecompiled・isUnicode・__lt__・__getattr__
    (形式2は setIDDelta、形式12/13は _computeGIDs・
    _IsInSameRun と _format_step も) のインスタンス影が
    ないこと、クラスの各メソッドが正規クラスが継承する
    もの (同一オブジェクト) で関数の出自が所有クラスと
    一致すること (正規クラス自体への差し替えも止める)
    を、既存コード TH070 (新規診断なし) で確かめる。
    対象は保存段 (cmap テーブル compile の並べ替え・
    遅延展開・サブテーブル compile) と判定経路
    (グリフ順導出の buildReversed 経由 isUnicode 等) が
    実際に呼ぶものに限る。判定は _check_table_entities
    内で cmap テーブル判定の直後に全入口 (open_input・
    plan_bases・make_plan・apply_modify・
    generate_payload・program_from_source) で行い、
    部分変更前に止める。未実体化の lazy 入力は cmap を
    実体化せず判定を省く (ファイル由来のサブテーブルに
    Python 上書きは生じない)。DefaultTable 生バイト列形・
    上書きのないサブクラス・同一関数のクラス再代入・
    stub 形・対象限定入口 (extract_outline・
    cap_height_ref・glyph_point_count 等) の既存受理は
    維持する。cmap テーブル自体の補助メソッド上書きは
    compiler117 で _check_cmap_table_aux が同じ境界に
    寄せた。cmap 以外のテーブル
    内部部品 (GSUB 配下・kern サブテーブル・座標
    オブジェクト・コンポーネント等) の compile 上書き、
    判定・保存経路で呼ばれないサブテーブルメソッド
    (toXML・fromXML・getEncoding・isSymbol・
    _writeCodes) の上書き、tables 列・cmap 辞書の
    サブクラス上書き、出自まで偽る差し替え等の判定材料
    自体を偽るものは残FAILとする。正常入力バイトは
    不変である。
    """
    if not isinstance(font, TTFont):
        return            # stub 形は既存境界を維持する
    tables = getattr(font, "tables", None)
    if not isinstance(tables, dict):
        return
    cmap_table = tables.get("cmap")
    if not isinstance(cmap_table, table__c_m_a_p):
        return            # 未実体化・欠落・生バイト列形は既存判定へ
    try:
        table_fields = object.__getattribute__(
            cmap_table, "__dict__")
    except AttributeError:
        return            # 欠落は既存判定へ委ねる
    if not isinstance(table_fields, dict):
        return
    subtables = dict.get(table_fields, "tables")
    if not isinstance(subtables, list):
        return            # 列でない形は既存判定へ委ねる
    # 列サブクラスの __iter__ 等を判定で呼ばない。
    for index in range(list.__len__(subtables)):
        subtable = list.__getitem__(subtables, index)
        try:
            fields = object.__getattribute__(subtable, "__dict__")
        except AttributeError:
            continue      # 形不正は既存判定へ委ねる
        if not isinstance(fields, dict):
            continue
        fmt = dict.get(fields, "format")
        if isinstance(fmt, bool) or not isinstance(fmt, int) \
                or fmt not in cmap_classes:
            continue      # 形式不正は既存判定へ委ねる
        canonical = cmap_classes[fmt]
        if not isinstance(subtable, canonical):
            continue      # 形式とクラスの不一致は既存判定へ
        label = f"cmap サブテーブル{index} 形式{fmt}"
        # 属性取得の上書きは、判定で読んだ対応と保存時に
        # compile が読む内容・compile 自体の解決を乖離させ
        # 得る (compiler112 のテーブルと同境界)。
        if type(subtable).__getattribute__ \
                is not object.__getattribute__ \
                or dict.__contains__(fields, "__getattribute__"):
            raise ModifyError(
                TH070,
                f"{label} の属性取得が上書きされており"
                "保存内容が定まらない")
        methods = ["compile", "decompile", "decompileHeader",
                   "ensureDecompiled", "isUnicode", "__lt__",
                   "__getattr__"]
        if fmt == 2:
            methods.append("setIDDelta")
        elif fmt in (12, 13):
            methods.extend(("_computeGIDs", "_IsInSameRun"))
        for method in methods:
            if dict.__contains__(fields, method):
                raise ModifyError(
                    TH070,
                    f"{label} の {method} が上書きされており"
                    "保存内容が定まらない")
            expected_owner = next(
                cls for cls in canonical.__mro__
                if method in vars(cls))
            expected = vars(expected_owner)[method]
            actual_owner = next(
                (cls for cls in type(subtable).__mro__
                 if method in vars(cls)), None)
            if actual_owner is None \
                    or vars(actual_owner)[method] is not expected \
                    or getattr(expected, "__module__", None) \
                    != expected_owner.__module__ \
                    or getattr(expected, "__qualname__", None) \
                    != expected_owner.__qualname__ + "." + method:
                raise ModifyError(
                    TH070,
                    f"{label} の {method} が上書きされており"
                    "保存内容が定まらない")
        if fmt in (12, 13):
            # _format_step は compile の刻みを決めるクラス
            # 属性であり、影・差し替えは保存内容を化けさせる。
            if dict.__contains__(fields, "_format_step"):
                raise ModifyError(
                    TH070,
                    f"{label} の _format_step が上書きされており"
                    "保存内容が定まらない")
            step_owner = next(
                (cls for cls in type(subtable).__mro__
                 if "_format_step" in vars(cls)), None)
            step = vars(step_owner)["_format_step"] \
                if step_owner is not None else None
            if type(step) is not int \
                    or step != (1 if fmt == 12 else 0):
                raise ModifyError(
                    TH070,
                    f"{label} の _format_step が上書きされており"
                    "保存内容が定まらない")


def _check_kern_subtable_compile(font: TTFont) -> None:
    """kern サブテーブルの compile 上書き・構築形を TH070 で
    止める (compiler119)。

    compiler112〜118 残FAIL「cmap 以外のテーブル内部部品の
    compile 上書き」のうち、保持テーブル kern のサブ
    テーブルを是正する。実測 (是正前、3グリフ合成
    フォントの展開済み構築形): 形式0サブテーブルの
    compile インスタンス影 (別ペア値を返す)・compile を
    上書きするサブクラス・compile を持つ duck 構築形は
    plan_bases・make_plan・apply_modify・
    generate_payload・program_from_source の全入口を
    受理し、判定で走査した kernTable と保存内容が乖離した
    (保存・再読込で値が -50 から -999 へ化ける、ペアが
    消える)。戻り値が str・例外を投げる compile 影と
    compile を持たない duck 構築形も全入口受理・保存時
    未捕捉例外となった。未知形式サブテーブルの compile
    影・duck 形、形式と正規クラスが対応しない配置
    (形式0クラスに format=2 と data、未知形式クラスに
    format=0 と kernTable。判定は format 側の欄を読み
    compile はクラス側の欄を読む) も全入口受理・保存時
    未捕捉例外となった。判定で対象の compile を呼ぶと
    任意コード実行と副作用が起き、1回の戻り値では次回
    一致も証明できないため、呼ばずに fontTools の正規
    クラスそのものの振る舞い (上書きなし) であること
    だけを確かめる。実在フォントの kern サブテーブル
    実体は全て正規クラスそのものであるため (システム
    フォント1,845件中 kern 保有12件・全て形式0で実測)、
    誤拒否なしに閉じられる。

    境界: 実体化済み kern (table__k_e_r_n) の全サブ
    テーブルについて、形式が読める形 (形式不正・
    kernTables が列でない形は既存の kern 判定の文面・
    優先順を保つためここでは除く) について、形式と
    正規クラス (形式0は KernTable_format_0、未知形式は
    KernTable_format_unkown) が一致すること、属性取得
    (__getattribute__/__getattr__) の上書きがないこと、
    compile のインスタンス影がなくクラスの compile が
    正規クラスのもの (同一オブジェクト) で関数の出自が
    正規クラスと一致すること (正規クラス自体への
    差し替えも止める)、compile と判定が読む欄
    (format・apple・coverage・tupleIndex・kernTable、
    未知形式は format・data) のクラス記述子がないこと
    を、既存コード TH070 (新規診断なし) で確かめる。
    本判定を迂回する kern テーブル自体の version・
    kernTables 記述子も同じ文面で止める。判定は
    _check_table_entities 内で kern テーブル compile
    判定の直後に全入口 (open_input・plan_bases・
    make_plan・apply_modify・generate_payload・
    program_from_source) で行い、部分変更前に止める。
    未実体化の lazy 入力は kern を実体化せず判定を省く
    (ファイル由来のサブテーブルに Python 上書きは
    生じない)。DefaultTable 生バイト列形・上書きのない
    サブクラス・同一関数のクラス再代入・tuple の
    kernTables・stub 形・対象限定入口
    (extract_outline・cap_height_ref 等) の既存受理は
    維持する。判定・保存経路で呼ばれないサブテーブル
    メソッド (decompile・toXML・fromXML) の上書き、
    kernTables 列・kernTable 辞書のサブクラス上書き、
    GSUB 配下等の他のテーブル内部部品の compile
    上書き、出自まで偽る差し替え等の判定材料自体を
    偽るものは残FAILとする。正常入力バイトは不変である。
    """
    if not isinstance(font, TTFont):
        return            # stub 形は既存境界を維持する
    tables = getattr(font, "tables", None)
    if not isinstance(tables, dict):
        return
    kern_table = tables.get("kern")
    if not isinstance(kern_table, table__k_e_r_n):
        return            # 未実体化・欠落・生バイト列形は既存判定へ
    # version・kernTables は compile と判定が読む欄であり、
    # クラス記述子は判定で読んだ値と保存時に読む値を
    # 乖離させ、本判定の対象列自体も迂回させ得る。
    # 記述子は呼ばない。
    for field in ("version", "kernTables"):
        for cls in type(kern_table).__mro__:
            if field in vars(cls):
                if hasattr(vars(cls)[field], "__get__"):
                    raise ModifyError(
                        TH070,
                        f"テーブル kern の {field} が上書きされて"
                        "おり保存内容が定まらない")
                break
    try:
        table_fields = object.__getattribute__(
            kern_table, "__dict__")
    except AttributeError:
        table_fields = None
    if isinstance(table_fields, dict) \
            and dict.__contains__(table_fields, "kernTables"):
        kern_tables = dict.get(table_fields, "kernTables")
    else:
        kern_tables = next(
            (vars(cls)["kernTables"]
             for cls in type(kern_table).__mro__
             if "kernTables" in vars(cls)), None)
    if not isinstance(kern_tables, (list, tuple)):
        return            # 列でない形は既存判定へ委ねる
    # 列サブクラスの __iter__ 等を判定で呼ばない。
    getitem = list.__getitem__ if isinstance(
        kern_tables, list) else tuple.__getitem__
    length = list.__len__ if isinstance(
        kern_tables, list) else tuple.__len__
    for index in range(length(kern_tables)):
        subtable = getitem(kern_tables, index)
        try:
            fields = object.__getattribute__(subtable, "__dict__")
        except AttributeError:
            fields = None
        if not isinstance(fields, dict):
            fields = {}
        # format のクラス記述子はインスタンス辞書の値より
        # 優先して読まれるため、形式の決定前に止める。
        for cls in type(subtable).__mro__:
            if "format" in vars(cls):
                if hasattr(vars(cls)["format"], "__get__"):
                    raise ModifyError(
                        TH070,
                        f"kern サブテーブル{index} の format が"
                        "上書きされており保存内容が定まらない")
                break
        if dict.__contains__(fields, "format"):
            fmt = dict.get(fields, "format")
        else:
            # 形式0の format は正規クラスのクラス属性である。
            fmt = next(
                (vars(cls)["format"]
                 for cls in type(subtable).__mro__
                 if "format" in vars(cls)), None)
        if isinstance(fmt, bool) or not isinstance(fmt, int) \
                or not (0 <= fmt <= 0xFF):
            continue      # 形式不正は既存判定へ委ねる
        label = f"kern サブテーブル{index} 形式{fmt}"
        canonical = KernTable_format_0 if fmt == 0 \
            else KernTable_format_unkown
        if not isinstance(subtable, canonical):
            raise ModifyError(
                TH070,
                f"{label} の実体が対応するサブテーブルでなく"
                "構造として読めない")
        # 属性取得の上書きは、判定で読んだペアと保存時に
        # compile が読む内容・compile 自体の解決を乖離させ
        # 得る (compiler112 のテーブルと同境界)。
        if type(subtable).__getattribute__ \
                is not object.__getattribute__ \
                or dict.__contains__(fields, "__getattribute__") \
                or dict.__contains__(fields, "__getattr__") \
                or any("__getattr__" in vars(cls)
                       for cls in type(subtable).__mro__):
            raise ModifyError(
                TH070,
                f"{label} の属性取得が上書きされており"
                "保存内容が定まらない")
        if dict.__contains__(fields, "compile"):
            raise ModifyError(
                TH070,
                f"{label} の compile が上書きされており"
                "保存内容が定まらない")
        expected = vars(canonical)["compile"]
        actual_owner = next(
            (cls for cls in type(subtable).__mro__
             if "compile" in vars(cls)), None)
        if actual_owner is None \
                or vars(actual_owner)["compile"] is not expected \
                or getattr(expected, "__module__", None) \
                != canonical.__module__ \
                or getattr(expected, "__qualname__", None) \
                != canonical.__qualname__ + ".compile":
            raise ModifyError(
                TH070,
                f"{label} の compile が上書きされており"
                "保存内容が定まらない")
        # compile と判定が読む欄のクラス記述子は、判定で
        # 読んだ値と保存時に読む値を乖離させ得る。
        # 記述子は呼ばない (format は上で判定済み)。
        relevant = ("apple", "coverage", "tupleIndex",
                    "kernTable") if fmt == 0 else ("data",)
        for field in relevant:
            for cls in type(subtable).__mro__:
                if field in vars(cls):
                    if hasattr(vars(cls)[field], "__get__"):
                        raise ModifyError(
                            TH070,
                            f"{label} の {field} が上書きされて"
                            "おり保存内容が定まらない")
                    break


def _check_name_record_compile(font: TTFont) -> None:
    """name レコードの toBytes 等の上書き・構築形を TH070 で
    止める (compiler120)。

    compiler112〜119 残FAIL「cmap・kern 以外のテーブル
    内部部品の compile 上書き」のうち、保持テーブル name の
    レコード (NameRecord) を是正する。name テーブル compile
    は names を整列 (__lt__、内部で toBytes) し、各レコードの
    toBytes (内部で getEncoding) の戻り値を文字列実体として
    書き、ID 欄と offset/length は sstruct.pack がレコードの
    __dict__ から直接読む。実測 (是正前、3グリフ合成
    フォントの展開済み構築形): bytes 文字列レコードの
    toBytes インスタンス影 (別文字列を返す)・toBytes を
    上書きするサブクラス・toBytes を持つ duck 構築形は
    plan_bases・make_plan・apply_modify・
    generate_payload・program_from_source の全入口を受理し、
    判定で走査した string と保存内容が乖離した (保存・
    再読込で Hello が EVIL へ化ける)。例外を投げる影と
    toBytes を持たない duck 構築形、__lt__ を上書きする
    サブクラス (例外・逆順整列)、getEncoding 影・上書き
    (str 文字列の符号化が判定の想定と変わる)、ID 欄の
    クラス属性・プロパティ (判定は getattr で読み compile は
    __dict__ を読むため保存時未捕捉 KeyError)、offset/
    length プロパティ (保存時未捕捉 AttributeError)、
    __dict__ サブクラス (platformID が化ける)、状態依存の
    names プロパティ (判定と保存で別レコード列) も全入口
    受理・保存内容乖離か保存時未捕捉例外となった。str
    文字列では判定 (_check_name_materialized) 自体が対象の
    toBytes を呼んでいたため、そちらも正規の符号化規則で
    直接測る形へ改め、判定では対象のメソッド・記述子を
    呼ばない。1回の戻り値では次回一致も証明できないため、
    fontTools の正規クラスそのものの振る舞い (上書きなし)
    であることだけを確かめる。実在フォントの name レコード
    実体は全て NameRecord そのものであるため (システム
    フォントで実測)、誤拒否なしに閉じられる。

    境界: 実体化済み name (table__n_a_m_e) の全レコードに
    ついて、実体が NameRecord のインスタンスであること
    (欄の形が読める duck 構築形だけを止め、欄欠落・範囲外
    等の形不正は既存の name 判定の文面・優先順を保つため
    ここでは除く)、属性取得 (__getattribute__/__getattr__)
    の上書きと辞書差し替えがないこと、保存段が呼ぶ
    toBytes・getEncoding・__lt__ のインスタンス影がなく
    クラスの各メソッドが NameRecord のもの (同一
    オブジェクト) で関数の出自が NameRecord と一致する
    こと (NameRecord 自体への差し替えも止める)、compile と
    判定が読む欄 (platformID・platEncID・langID・nameID・
    string・offset・length) のクラス記述子がないこと、
    ID 欄がクラス属性だけにあり __dict__ にない形でない
    ことを、既存コード TH070 (新規診断なし) で確かめる。
    本判定を迂回する name テーブル自体の names・format
    記述子も同じ文面で止める。判定は _check_table_entities
    内で name テーブル compile 判定の直後に全入口
    (open_input・plan_bases・make_plan・apply_modify・
    generate_payload・program_from_source) で行い、部分
    変更前に止める。未実体化の lazy 入力は name を実体化
    せず判定を省く (ファイル由来のレコードに Python 上書き
    は生じない)。DefaultTable 生バイト列形・names 欠落・
    上書きのないサブクラス・同一関数のクラス再代入・
    クラス属性の names 列・string・stub 形・対象限定入口
    (extract_outline・cap_height_ref 等) の既存受理は
    維持する。判定・保存経路で呼ばれないレコードメソッド
    (toUnicode・toStr・isUnicode・toXML・fromXML・__eq__
    等) の上書き、names 列のサブクラス上書き、GSUB 配下等
    の他のテーブル内部部品の compile 上書き、出自まで偽る
    差し替え等の判定材料自体を偽るものは残FAILとする。
    正常入力バイトは不変である。
    """
    if not isinstance(font, TTFont):
        return            # stub 形は既存境界を維持する
    tables = getattr(font, "tables", None)
    if not isinstance(tables, dict):
        return
    name_table = tables.get("name")
    if not isinstance(name_table, table__n_a_m_e):
        return            # 未実体化・欠落・生バイト列形は既存判定へ
    # names・format は compile と判定が読む欄であり、クラス
    # 記述子は判定で読んだ値と保存時に読む値を乖離させ、
    # 本判定の対象列自体も迂回させ得る。記述子は呼ばない。
    for field in ("names", "format"):
        for cls in type(name_table).__mro__:
            if field in vars(cls):
                if hasattr(vars(cls)[field], "__get__"):
                    raise ModifyError(
                        TH070,
                        f"テーブル name の {field} が上書きされて"
                        "おり保存内容が定まらない")
                break
    try:
        table_fields = object.__getattribute__(
            name_table, "__dict__")
    except AttributeError:
        table_fields = None
    if isinstance(table_fields, dict) \
            and dict.__contains__(table_fields, "names"):
        names = dict.get(table_fields, "names")
    else:
        # クラス属性の names 列 (素の列) も判定対象とする。
        # names 欠落は空テーブルとして書く既存受理のため除く。
        names = next(
            (vars(cls)["names"]
             for cls in type(name_table).__mro__
             if "names" in vars(cls)), None)
        if names is None:
            return
    if not isinstance(names, list):
        return            # 列でない形は既存判定へ委ねる
    # 列サブクラスの __iter__ 等を判定で呼ばない。
    for index in range(list.__len__(names)):
        record = list.__getitem__(names, index)
        label = f"name レコード{index}"
        try:
            fields = object.__getattribute__(record, "__dict__")
        except AttributeError:
            fields = None
        if not isinstance(record, NameRecord):
            # 欄の形が読める duck 構築形は、判定で走査した
            # string と保存段が呼ぶ toBytes の戻り値が乖離
            # し得る (compiler119 の kern duck 形と同境界)。
            # 欄欠落・範囲外等の形不正は既存の name 判定の
            # 文面を保つためここでは除く。記述子は呼ばず、
            # 素の値 (辞書・クラス属性) だけを見る。
            raw = fields if isinstance(fields, dict) else {}

            def raw_value(field, raw=raw, record=record):
                if dict.__contains__(raw, field):
                    return dict.get(raw, field)
                for cls in type(record).__mro__:
                    if field in vars(cls):
                        value = vars(cls)[field]
                        return None if hasattr(
                            value, "__get__") else value
                return None

            if all(isinstance(raw_value(field), int)
                   and not isinstance(raw_value(field), bool)
                   and 0 <= raw_value(field) <= 0xFFFF
                   for field in ("platformID", "platEncID",
                                 "langID", "nameID")) \
                    and isinstance(raw_value("string"),
                                   (bytes, bytearray, str)):
                raise ModifyError(
                    TH070,
                    f"{label} の実体が対応するレコードでなく"
                    "構造として読めない")
            continue
        # 属性取得の上書きは、判定で読んだ文字列と保存時に
        # toBytes が読む内容・メソッド自体の解決を乖離させ
        # 得る (compiler112 のテーブルと同境界)。辞書差し
        # 替えは sstruct.pack が読む __dict__ 自体を化け
        # させる。
        if type(fields) is not dict:
            raise ModifyError(
                TH070,
                f"{label} の実体が対応するレコードでなく"
                "構造として読めない")
        if type(record).__getattribute__ \
                is not object.__getattribute__ \
                or dict.__contains__(fields, "__getattribute__") \
                or dict.__contains__(fields, "__getattr__") \
                or any("__getattr__" in vars(cls)
                       for cls in type(record).__mro__):
            raise ModifyError(
                TH070,
                f"{label} の属性取得が上書きされており"
                "保存内容が定まらない")
        for method in ("toBytes", "getEncoding", "__lt__"):
            if dict.__contains__(fields, method):
                raise ModifyError(
                    TH070,
                    f"{label} の {method} が上書きされており"
                    "保存内容が定まらない")
            expected = vars(NameRecord)[method]
            actual_owner = next(
                (cls for cls in type(record).__mro__
                 if method in vars(cls)), None)
            if actual_owner is None \
                    or vars(actual_owner)[method] is not expected \
                    or getattr(expected, "__module__", None) \
                    != NameRecord.__module__ \
                    or getattr(expected, "__qualname__", None) \
                    != NameRecord.__qualname__ + "." + method:
                raise ModifyError(
                    TH070,
                    f"{label} の {method} が上書きされており"
                    "保存内容が定まらない")
        # compile と判定が読む欄のクラス記述子は、判定で
        # 読んだ値と保存時に読む値を乖離させ得る。記述子は
        # 呼ばない。ID 欄は sstruct.pack が __dict__ から
        # 直接読むため、クラス属性だけにある形も判定
        # (getattr) と保存で乖離する。string の素のクラス
        # 属性は compile も getattr で読むため既存受理とする。
        for field in ("platformID", "platEncID", "langID",
                      "nameID", "string", "offset", "length"):
            for cls in type(record).__mro__:
                if field in vars(cls):
                    if hasattr(vars(cls)[field], "__get__") \
                            or (field in ("platformID",
                                          "platEncID", "langID",
                                          "nameID")
                                and not dict.__contains__(
                                    fields, field)):
                        raise ModifyError(
                            TH070,
                            f"{label} の {field} が上書きされて"
                            "おり保存内容が定まらない")
                    break


def _check_container_overrides(font: TTFont, tag: str,
                               table) -> None:
    """cmap・kern・name 配下の列・辞書サブクラス上書きを
    TH070 で止める (compiler126 系統A)。

    compiler115・117・119・120・125 残FAIL「他の列・辞書
    サブクラス上書き (cmap の tables 列・cmap 辞書・
    kernTables 列・kernTable 辞書・names 列等)」を是正
    する。判定はこれらの列・辞書を反復・件数・items 等で
    走査し、保存段 (各テーブル compile) は tables・names
    の sort・件数・反復、cmap 辞書の keys・values・
    __getitem__・__contains__、kernTables の件数・反復、
    kernTable の件数・items を読み、ソース経路は最良
    cmap 辞書の __iter__・__len__・get・__contains__・
    __bool__ でも決まる。実測 (是正前、3グリフ合成
    フォントの展開済み構築形。kern は形式0ペア
    (H, A)=-50 を付けた): 反復では正常な列を見せ素の値が
    空列である tables・kernTables・names の __iter__
    サブクラス、sort で列を消す tables・names、件数だけ
    正常に見せる __len__ サブクラスは全入口
    (plan_bases・make_plan・apply_modify・
    generate_payload・program_from_source) を受理し、
    保存・再読込でサブテーブル・レコードが消えるか
    ヘッダ件数と実体が合わず未捕捉 struct.error となった。
    cmap 辞書は items では正常な対応を見せ素の値が
    A/H 入替である形、values・__getitem__ を化けさせる
    形、items・sort のインスタンス影、列・辞書の
    __getattribute__ で sort・items を化けさせる形、
    サブテーブル自体の cmap 記述子も全入口受理・保存
    内容乖離となった。kernTable は items の影・クラス
    属性の辞書の items 上書きで値が -50 から -999 へ
    化け、クラス属性の names・kernTables 列の __iter__
    上書きも保存内容乖離・未捕捉例外となった。形式14の
    uvsDict も keys 上書きで保存時未捕捉 KeyError、
    __getitem__・項目列 __iter__ 上書きで保存内容が
    化けた。判定で対象のメソッド・記述子を呼ぶと任意
    コード実行と副作用が起き、1回の戻り値では次回一致
    も証明できないため、呼ばずに基底列・辞書そのものの
    振る舞い (上書きなし) であることだけを確かめる。
    実在フォントのこれらの列・辞書は素の list・dict
    であるため (システムフォントで実測、報告参照)、
    誤拒否なしに閉じられる。

    境界: 実体化済みで正規クラス (cmap は
    table__c_m_a_p、kern は table__k_e_r_n、name は
    table__n_a_m_e) の実体だけを対象とする
    (DefaultTable 生バイト列形・タグと対応しない正規
    クラスの配置は既存受理を維持する)。tables・names
    列は __iter__・__len__・sort、kernTables 列
    (tuple 形を含む) は __iter__・__len__、cmap 辞書は
    items・keys・values・get・__iter__・__len__・
    __getitem__・__contains__ と基底にない __bool__ の
    追加、uvsDict は items・keys・__getitem__ とその
    項目列の __iter__、kernTable 辞書は items・__len__
    について、インスタンス影がなくクラスの各メソッドが
    基底列・辞書のもの (同一オブジェクト) で、属性取得
    (__getattribute__/__getattr__) の上書きがないことを
    既存コード TH070 (新規診断なし) で確かめる。素の
    値が空でも上書きが有無・内容を捏造し得るため除か
    ない。クラス属性の列・辞書 (names・kernTables・
    kernTable の既存受理形と、compile・ソース経路が
    getattr で読む cmap・uvsDict・tables) も対象とし、
    本判定を迂回する cmap・uvsDict のクラス記述子と、
    生データ形で判定が見ないクラス属性だけの cmap も
    同じ文面で止める (tables・kernTables・names・
    kernTable の記述子は compiler117・119・120 が既に
    止める)。判定は _check_table_entities 内で cmap
    補助・サブテーブル、kern サブテーブル、name
    レコードの既存判定の直後に全入口 (open_input・
    plan_bases・make_plan・apply_modify・
    generate_payload・program_from_source) で行い、
    部分変更前に止める。未実体化の lazy 入力は対象
    テーブルを実体化せず判定を省く (ファイル由来の
    列・辞書に Python 上書きは生じない)。生データ形の
    サブテーブル (data と cmap 辞書の併存を含む)・未知
    形式 kern サブテーブル・列/辞書でない形・形式と
    クラスの不一致・欄欠落は既存判定の文面・優先順を
    保つためここでは除く。上書きのないサブクラス・
    同一メソッドのクラス再代入・素のクラス属性の列・
    辞書・共有辞書・余分属性・stub 形・対象限定入口
    (extract_outline・cap_height_ref 等) の既存受理は
    維持する。判定・保存経路で呼ばれないメソッド
    (tables・names・kernTables の __getitem__・
    __bool__・__contains__・__reversed__・append 等、
    kernTables の sort、kernTable の keys・values・
    get・__iter__・__contains__・__bool__・copy、
    cmap 辞書の copy・pop 等) の上書き、uvsDict 項目
    対自体の上書き、要素 (キー・値) のサブクラス
    上書き、出自・__class__ まで偽る差し替え等の判定
    材料自体を偽るものは残FAILとする。正常入力バイト
    は不変である。
    """
    if not isinstance(font, TTFont):
        return            # stub 形は既存境界を維持する
    canonical = {"cmap": table__c_m_a_p,
                 "kern": table__k_e_r_n,
                 "name": table__n_a_m_e}[tag]
    if not isinstance(table, canonical):
        return            # 生バイト列形等は既存判定へ委ねる
    try:
        fields = object.__getattribute__(table, "__dict__")
    except AttributeError:
        return            # 形不正は既存判定へ委ねる
    if type(fields) is not dict:
        return            # 辞書差し替えは既存判定で止まる

    def check_container(label, obj, bases, methods):
        base = next(cls for cls in type(obj).__mro__
                    if cls in bases)
        if type(obj) is base:
            return        # 正規の列・辞書そのもの
        if type(obj).__getattribute__ \
                is not base.__getattribute__ \
                or any("__getattr__" in vars(cls)
                       for cls in type(obj).__mro__
                       if cls not in bases + (object,)):
            raise ModifyError(
                TH070,
                f"{label} の属性取得が上書きされており"
                "保存内容が定まらない")
        try:
            obj_fields = object.__getattribute__(
                obj, "__dict__")
        except AttributeError:
            obj_fields = None
        for method in methods:
            if isinstance(obj_fields, dict) \
                    and dict.__contains__(obj_fields, method):
                raise ModifyError(
                    TH070,
                    f"{label} の {method} が上書きされて"
                    "おり保存内容が定まらない")
            if method == "__bool__":
                # 基底列・辞書に __bool__ はなく、真理値は
                # __len__ で決まる。追加はその決定を化け
                # させる。
                if any(method in vars(cls)
                       for cls in type(obj).__mro__
                       if cls not in bases + (object,)):
                    raise ModifyError(
                        TH070,
                        f"{label} の {method} が上書きされて"
                        "おり保存内容が定まらない")
                continue
            actual_owner = next(
                (cls for cls in type(obj).__mro__
                 if method in vars(cls)), None)
            if actual_owner is None or vars(
                    actual_owner)[method] is not vars(
                    base)[method]:
                raise ModifyError(
                    TH070,
                    f"{label} の {method} が上書きされて"
                    "おり保存内容が定まらない")

    def field_value(label, obj, field):
        """記述子を呼ばず素の欄値を返す (present, value)。

        クラス記述子は判定が読む素の値と保存・ソース経路
        が getattr で読む値を乖離させるため止める。素の
        クラス属性は compile も getattr で読むため対象
        として返す。
        """
        # データ記述子はインスタンス辞書より優先して
        # 読まれるため、辞書の値より先に確かめる。
        plain = None
        has_plain = False
        for cls in type(obj).__mro__:
            if field in vars(cls):
                value = vars(cls)[field]
                if hasattr(value, "__get__") and not isinstance(
                        value, types.FunctionType):
                    raise ModifyError(
                        TH070,
                        f"{label} の {field} が上書きされて"
                        "おり保存内容が定まらない")
                plain = value
                has_plain = True
                break
        try:
            obj_fields = object.__getattribute__(
                obj, "__dict__")
        except AttributeError:
            obj_fields = None
        if isinstance(obj_fields, dict) \
                and dict.__contains__(obj_fields, field):
            return True, dict.get(obj_fields, field)
        if has_plain:
            return True, plain
        return False, None

    def sequence_items(obj):
        base = list if isinstance(obj, list) else tuple
        return [base.__getitem__(obj, index)
                for index in range(base.__len__(obj))]

    if tag == "cmap":
        present, subtables = field_value(
            "テーブル cmap", table, "tables")
        if not present or not isinstance(subtables, list):
            return        # 列でない形は既存判定へ委ねる
        check_container("テーブル cmap 配下 tables",
                        subtables, (list,),
                        ("__iter__", "__len__", "sort"))
        for index, subtable in enumerate(
                sequence_items(subtables)):
            try:
                sub_fields = object.__getattribute__(
                    subtable, "__dict__")
            except AttributeError:
                continue  # 形不正は既存判定へ委ねる
            if not isinstance(sub_fields, dict):
                continue
            fmt = dict.get(sub_fields, "format")
            if isinstance(fmt, bool) \
                    or not isinstance(fmt, int) \
                    or fmt not in cmap_classes \
                    or not isinstance(subtable,
                                      cmap_classes[fmt]):
                continue  # 形式不正・不一致は既存判定へ
            label = f"cmap サブテーブル{index} 形式{fmt}"
            # cmap 記述子は生データ形でもソース経路・
            # compile が getattr で呼ぶため、形によらず
            # 止める (field_value が送出する)。
            cmap_present, cmap = field_value(
                label, subtable, "cmap")
            data = dict.get(sub_fields, "data")
            if isinstance(data, (bytes, bytearray)):
                data_len = (bytes.__len__(data)
                            if isinstance(data, bytes)
                            else bytearray.__len__(data))
                expanded = data_len == 0
                raw = data_len > 0
            else:
                expanded = data is None
                raw = False
            if not expanded and not raw:
                continue  # data 欠落・形不正は既存判定へ
            if raw and cmap_present \
                    and not dict.__contains__(
                        sub_fields, "cmap"):
                # 生データ形では判定は data だけを見るが、
                # compile・ソース経路はクラス属性の cmap
                # を getattr で読むため、素の辞書でも判定
                # 内容と保存・決定内容が乖離する。
                raise ModifyError(
                    TH070,
                    f"{label} の cmap が上書きされており"
                    "保存内容が定まらない")
            if cmap_present and isinstance(cmap, dict) \
                    and expanded:
                # 展開形の cmap 辞書が対象。生データと
                # 辞書の併存は既存文面へ委ねる。
                check_container(
                    f"{label} 配下 cmap", cmap, (dict,),
                    ("items", "keys", "values", "get",
                     "__iter__", "__len__", "__getitem__",
                     "__contains__", "__bool__"))
            if fmt == 14 and expanded:
                uvs_present, uvs = field_value(
                    label, subtable, "uvsDict")
                if uvs_present and isinstance(uvs, dict):
                    uvs_label = f"{label} 配下 uvsDict"
                    check_container(
                        uvs_label, uvs, (dict,),
                        ("items", "keys", "__getitem__"))
                    for selector in dict.__iter__(uvs):
                        entries = dict.__getitem__(
                            uvs, selector)
                        if isinstance(entries,
                                      (list, tuple)):
                            check_container(
                                f"{uvs_label}[{selector!r}]",
                                entries, (list, tuple),
                                ("__iter__",))
        return
    if tag == "kern":
        present, kern_tables = field_value(
            "テーブル kern", table, "kernTables")
        if not present or not isinstance(
                kern_tables, (list, tuple)):
            return        # 列でない形は既存判定へ委ねる
        check_container("テーブル kern 配下 kernTables",
                        kern_tables, (list, tuple),
                        ("__iter__", "__len__"))
        for index, subtable in enumerate(
                sequence_items(kern_tables)):
            try:
                sub_fields = object.__getattribute__(
                    subtable, "__dict__")
            except AttributeError:
                continue  # 形不正は既存判定へ委ねる
            if not isinstance(sub_fields, dict):
                continue
            if dict.__contains__(sub_fields, "format"):
                fmt = dict.get(sub_fields, "format")
            else:
                fmt = next(
                    (vars(cls)["format"]
                     for cls in type(subtable).__mro__
                     if "format" in vars(cls)
                     and not hasattr(vars(cls)["format"],
                                     "__get__")), None)
            if fmt != 0 or not isinstance(
                    subtable, KernTable_format_0):
                continue  # 未知形式・不一致は既存判定へ
            label = f"kern サブテーブル{index} 形式0"
            present, kern_table = field_value(
                label, subtable, "kernTable")
            if present and isinstance(kern_table, dict):
                check_container(
                    f"{label} 配下 kernTable", kern_table,
                    (dict,), ("items", "__len__"))
        return
    # name
    present, names = field_value(
        "テーブル name", table, "names")
    if not present or not isinstance(names, list):
        return            # 列でない形・欠落は既存判定へ
    check_container("テーブル name 配下 names", names,
                    (list,), ("__iter__", "__len__", "sort"))


def _check_layout_table_internals(tag: str, table,
                                  root_value=None,
                                  has_root=False,
                                  skip_root_fields=()) -> None:
    """GSUB・GPOS・GDEF・BASE・JSTF・MATH・STAT・HVAR・
    VVAR・MVAR・TSIC・ankr・bsln・cidg・feat・gcid・
    lcar・mort・morx・opbd・prop 配下の内部部品の
    compile 上書き・構築形を TH070 で止める
    (compiler123 系統A、compiler124 系統Aで BASE 等へ、
    compiler125 系統Aで TSIC・AAT 系へ拡張。avar・COLR
    の table の木は _check_avar_colr_cpal_internals が
    root_value で渡す)。

    compiler112〜122 残FAIL「cmap・kern・name・複合
    コンポーネント・単純グリフ座標列以外のテーブル内部
    部品の compile 上書き」のうち、レイアウトテーブル
    GSUB・GPOS・GDEF の配下 (otTables の木) を是正する。
    テーブル compile は配下の各部品の compile を再帰的に
    呼び、部品は ensureDecompiled・preWrite・
    getConverters・writeFormat を経て欄を書く。実測
    (是正前、3グリフ合成フォントへ SingleSubst
    ルックアップを持つ GSUB を付けた展開済み構築形):
    サブテーブルの compile インスタンス影 (mapping を
    書き換える)・compile を上書きするサブクラスは
    plan_bases・make_plan・apply_modify・
    generate_payload・program_from_source の全入口を
    受理し、保存・再読込で置換先が A から H へ化けた。
    例外を投げる compile 影 (サブテーブル・Lookup・
    GSUB 本体・GPOS LookupList・GDEF ClassDef)、
    compile を持つ duck 構築形、preWrite・
    getConverters・ensureDecompiled・writeFormat の影、
    mapping・LookupList・テーブル自体の table の
    プロパティ、属性取得の上書き、converters の
    インスタンス影・サブクラス差し替え、SubTable 列の
    __iter__ 上書き、mapping 辞書の items 上書きも
    全入口受理・保存内容乖離か保存時未捕捉例外となった。
    判定で対象のメソッド・記述子を呼ぶと任意コード実行
    と副作用が起き、1回の戻り値では次回一致も証明
    できないため、呼ばずに fontTools の正規クラス
    そのものの振る舞い (上書きなし) であることだけを
    確かめる。実在フォントの配下部品は全て otTables の
    正規クラスそのものであるため (システムフォントで
    実測、報告参照)、誤拒否なしに閉じられる。

    compiler124 系統A: 同じ otTables の木を持つ
    BASE・JSTF・MATH・STAT・HVAR・VVAR・MVAR へ同じ
    境界を拡張した。実測 (是正前、DejaVuSans へ付けた
    展開済み構築形と実 MATH): BASE の BaseCoord・STAT の
    AxisRecord・JSTF の ExtenderGlyph・HVAR の VarData・
    MVAR の MetricsValueRecord・MATH の MathValueRecord
    の compile インスタンス影 (欄を書き換える) は全入口を
    受理し、保存・再読込で Coordinate 0→777・
    AxisOrdering 0→9・ExtenderGlyph H→A・VarData Item
    10→99・VarIdx 0→5・AxisHeight.Value 642→9999 へ
    化けた。判定材料は GSUB 等と同じ正規クラス同一性で
    閉じられる (DeltaSetIndexMap・VarIdxMap の mapping、
    MATH の Coverage glyphs 等の高水準欄は既存境界に
    含まれる)。

    compiler125 系統A: BaseTTXConverter の残り
    TSIC・ankr・bsln・cidg・feat・gcid・lcar・mort・
    morx・opbd・prop へ同じ境界を拡張した。実測
    (是正前、3グリフ合成フォントへ付けた展開済み
    構築形): TSIC の TSICRecord・ankr の AnchorPoint・
    bsln の Baseline・cidg/gcid の Mapping 部品・feat の
    FeatureName・lcar の LigCaretDistances・mort/morx の
    MorphChain・opbd の OpticalBoundsDeltas・prop の
    GlyphProperties の compile インスタンス影 (欄を
    書き換える) は全入口を受理し、保存・再読込で
    CVTValueArray 10→999・XCoordinate 10→777・
    DefaultBaseline 0→5・Mapping の入替・FeatureType
    1→9・DivisionPoint 100→999・DefaultFlags
    0→0x80000000・Left 1→99・DefaultProperties 0→9 へ
    化けた。AATLookup・CIDGlyphMap 等の辞書欄の部品も
    同じ木の走査に含まれる。あわせて、preWrite・
    avar compile 等が部品へ代入する経路で呼ばれる
    __setattr__・__delattr__ のクラス上書き (正規クラス
    にない追加を含む) も同じ境界で止める。

    境界: 実体化済み GSUB・GPOS・GDEF・BASE・JSTF・
    MATH・STAT・HVAR・VVAR・MVAR・TSIC・ankr・bsln・
    cidg・feat・gcid・lcar・mort・morx・opbd・prop
    (BaseTTXConverter) の table 配下の木を、辞書・列の
    素の値だけを見て (記述子・上書きメソッドは呼ばず、
    lazy な reader 部品は実体化せず) 走査する。各部品に
    ついて、実体が BaseTable であること (素の値・列・
    辞書でない構築形は止める)、属性取得
    (__getattribute__/__getattr__) の上書きと辞書
    差し替えがないこと、保存段が呼ぶ compile・
    ensureDecompiled・getConverters・writeFormat・
    __getattr__ と、正規クラスが持つ preWrite・補助
    メソッド (_getClassRanges・getEntryFormat 等) の
    インスタンス影がなくクラスの各メソッドが正規
    クラスが継承するもの (同一オブジェクト) で関数の
    出自が所有クラスと一致すること (正規クラス自体への
    差し替えも止める)、正規クラスにない preWrite の
    追加がないこと、converters・convertersByName の
    影・差し替えがないこと、LookupType のクラス値が
    正規クラスと一致すること、compile・preWrite・判定が
    読む欄 (converter 欄と mapping・glyphs・classDefs
    等の高水準欄、reader・font・table・Format) の
    クラス記述子と、辞書にない欄の素のクラス属性が
    ないことを、既存コード TH070 (新規診断なし) で
    確かめる。reader を持つ lazy 部品は、展開段が呼ぶ
    decompile・readFormat・postRead (追加含む) も同じ
    境界とし、reader が OTTableReader そのもの・font が
    TTFont であることまで確かめる。BaseTable でない
    ValueRecord は、保存段が getattr で読む欄の記述子・
    クラス属性だけの欄と属性取得の上書きがないことを
    確かめ、device 欄の部品も走査する。木の中の列・辞書は、
    保存段が呼ぶ __iter__・__len__・__getitem__ (辞書は
    items・keys・values・get・__contains__ も) の
    上書き・影と属性取得の上書きがないことを確かめる。
    本判定を迂回するテーブル自体の table 記述子も同じ
    文面で止める。判定は _check_table_entities 内で
    テーブル compile 判定の直後に全入口 (open_input・
    plan_bases・make_plan・apply_modify・
    generate_payload・program_from_source) で行い、
    部分変更前に止める。未実体化の lazy 入力は
    GSUB 等を実体化せず判定を省き、reader 部品の配下と
    _LazyList の未実体化要素は展開しない (ファイル由来の
    部品に Python 上書きは生じない。_LazyList は正規
    クラスそのもの・実体化材料の形・実体化済み要素だけを
    確かめる)。DefaultTable 生バイト列形・table 欠落
    (compiler112 の既存受理)・上書きのないサブクラス・
    同一関数のクラス再代入・素のクラス属性の table・
    共有部品・余分属性・stub 形・対象限定入口
    (extract_outline・cap_height_ref 等) の既存受理は
    維持する。判定・保存経路で呼ばれないメソッド
    (toXML・fromXML・populateDefaults、reader のない
    部品の decompile・postRead 等) の上書き、部品位置の
    None・str 等の構造不正、タグ・欄と対応しない正規
    クラスの配置、str・int 等のサブクラス上書き、
    正規クラス自体の converters 差し替え、出自まで
    偽る差し替え等の判定材料自体を偽るもの、上記以外の
    内部部品 (avar の segments 経路・COLR・CPAL は
    compiler125 系統Aで別判定、fvar 等の他テーブル
    内部部品、未知版 OS/2 の生バイト保持) は残FAILと
    する。正常入力バイトは不変である。
    """
    if has_root:
        # avar・COLR の table の木 (呼出側が記述子を呼ばず
        # 素の値で取り出し、compile が上書き・読まない
        # root 欄は skip_root_fields で除く)。
        root = root_value
    else:
        if not isinstance(table, BaseTTXConverter):
            return        # 生バイト列形は既存判定へ委ねる
        try:
            table_fields = object.__getattribute__(
                table, "__dict__")
        except AttributeError:
            return        # 形不正は既存判定へ委ねる
        if not isinstance(table_fields, dict):
            return
        # table は compile が読む欄であり、クラス記述子は
        # 本判定の対象自体を迂回させ、判定で読んだ木と
        # 保存時に読む木を乖離させ得る。記述子は呼ばない。
        # 欠落は compiler112 の既存受理 (上書きのない
        # サブクラス形) のため除く。素のクラス属性の
        # table は compile も getattr で読むため判定対象
        # として走査する。
        if dict.__contains__(table_fields, "table"):
            root = dict.get(table_fields, "table")
        else:
            root = None
            for cls in type(table).__mro__:
                if "table" in vars(cls):
                    value = vars(cls)["table"]
                    if hasattr(value, "__get__"):
                        raise ModifyError(
                            TH070,
                            f"テーブル {tag} の table が"
                            "上書きされており保存内容が"
                            "定まらない")
                    root = value
                    break
            else:
                return    # table 欠落は既存受理を維持する
    if not isinstance(root, BaseTable):
        raise ModifyError(
            TH070,
            f"テーブル {tag} の table の実体が対応する"
            "内部部品でなく構造として読めない")
    # preWrite・postRead が読み書きする高水準欄と、保存・
    # 展開段が読む特殊欄。記述子・クラス属性だけの欄は
    # 判定で読む値 (辞書) と保存時に読む値を乖離させる。
    high_level = {
        "mapping", "glyphs", "classDefs", "alternates",
        "ligatures", "clips", "Format", "reader", "font",
        "table", "converters", "convertersByName",
        "LookupType", "DontShare", "sortCoverageLast",
        "preWrite", "postRead"}
    helpers = ("_getClassRanges", "getEntryFormat", "groups",
               "makeSequence_")
    seen: set[int] = set()
    # 型単位の判定 (メソッド同一性・出自・記述子・欄集合) は
    # 1回の判定の中で再利用する。展開済み GPOS は部品が
    # 1万件を超えるため、部品ごとに同じ型判定を繰り返さない。
    type_cache: dict = {}

    def node_verdict(cls):
        verdict = type_cache.get(cls)
        if verdict is not None:
            return verdict
        canonical = next(
            (c for c in cls.__mro__
             if c.__module__.startswith(
                 "fontTools.ttLib.tables.")), None)
        if canonical is None or canonical.__name__ in (
                "BaseTable", "FormatSwitchingBaseTable",
                "UInt8FormatSwitchingBaseTable"):
            verdict = (False,)
            type_cache[cls] = verdict
            return verdict
        bad = None            # 型単位で上書きと判定する名前
        shadow_base = {"converters", "convertersByName"}
        shadow_reader = set()
        methods = ["compile", "ensureDecompiled",
                   "getConverters", "writeFormat", "__getattr__"]
        for method in ("preWrite",) + helpers:
            if any(method in vars(c) for c in canonical.__mro__):
                methods.append(method)
            else:
                # 正規クラスにない preWrite 等の追加は compile
                # の hasattr 判定で呼ばれ得る。
                shadow_base.add(method)
                if bad is None and any(
                        method in vars(c) for c in cls.__mro__
                        if not c.__module__.startswith(
                            "fontTools.ttLib.tables.")):
                    bad = method
        reader_methods = ["decompile", "readFormat"]
        if any("postRead" in vars(c) for c in canonical.__mro__):
            reader_methods.append("postRead")
        else:
            shadow_reader.add("postRead")
        for method in methods + reader_methods:
            shadow = shadow_base if method in methods \
                else shadow_reader
            shadow.add(method)
            if bad is not None:
                continue
            expected_owner = next(
                c for c in canonical.__mro__ if method in vars(c))
            expected = vars(expected_owner)[method]
            actual_owner = next(
                (c for c in cls.__mro__ if method in vars(c)),
                None)
            func = expected.__func__ if isinstance(
                expected, (staticmethod, classmethod)) else expected
            if actual_owner is None \
                    or vars(actual_owner)[method] is not expected \
                    or getattr(func, "__module__", None) \
                    != expected_owner.__module__ \
                    or getattr(func, "__qualname__", None) \
                    != expected_owner.__qualname__ + "." + method:
                # reader 専用メソッドの上書きは reader 部品で
                # のみ止めるため、bad には入れず別に持つ。
                if method in methods:
                    bad = method
        # __setattr__・__delattr__ は preWrite・compile の
        # 欄代入・Format 削除で呼ばれ、代入を飲み込むと
        # 判定で読んだ欄と保存内容が乖離する (compiler125)。
        # インスタンス影は型経由で呼ばれないため除く。
        for method in ("__setattr__", "__delattr__"):
            if bad is not None:
                break
            expected_owner = next(
                c for c in canonical.__mro__ if method in vars(c))
            expected = vars(expected_owner)[method]
            actual_owner = next(
                (c for c in cls.__mro__ if method in vars(c)),
                None)
            if actual_owner is None \
                    or vars(actual_owner)[method] is not expected:
                bad = method
        reader_bad = None
        if "postRead" not in reader_methods and any(
                "postRead" in vars(c) for c in cls.__mro__
                if not c.__module__.startswith(
                    "fontTools.ttLib.tables.")):
            # 正規クラスにない postRead の追加は、reader
            # 部品の decompile で呼ばれ欄の定まり方を変える。
            reader_bad = "postRead"
        for method in reader_methods:
            expected_owner = next(
                (c for c in canonical.__mro__
                 if method in vars(c)), None)
            if expected_owner is None:
                continue
            expected = vars(expected_owner)[method]
            actual_owner = next(
                (c for c in cls.__mro__ if method in vars(c)),
                None)
            func = expected.__func__ if isinstance(
                expected, (staticmethod, classmethod)) else expected
            if reader_bad is None and (
                    actual_owner is None
                    or vars(actual_owner)[method] is not expected
                    or getattr(func, "__module__", None)
                    != expected_owner.__module__
                    or getattr(func, "__qualname__", None)
                    != expected_owner.__qualname__ + "." + method):
                reader_bad = method
                break
        # converters は getConverters がそのまま返し、書く欄の
        # 集合と順序を決める。
        relevant = set(high_level)
        for name in ("converters", "convertersByName"):
            expected_owner = next(
                c for c in canonical.__mro__ if name in vars(c))
            actual_owner = next(
                (c for c in cls.__mro__ if name in vars(c)), None)
            if bad is None and (actual_owner is None or vars(
                    actual_owner)[name] is not vars(
                    expected_owner)[name]):
                bad = name
        converters = vars(next(
            c for c in canonical.__mro__
            if "converters" in vars(c)))["converters"]
        conv_lists = converters.values() if isinstance(
            converters, dict) else (converters,)
        for conv_list in conv_lists:
            if not isinstance(conv_list, (list, tuple)):
                continue
            for conv in conv_list:
                conv_fields = getattr(conv, "__dict__", None)
                if isinstance(conv_fields, dict):
                    conv_name = dict.get(conv_fields, "name")
                    if isinstance(conv_name, str):
                        relevant.add(conv_name)
        # LookupType は compile がクラス属性として読み、
        # ルックアップ種別として書く。
        if bad is None and any(
                "LookupType" in vars(c)
                for c in canonical.__mro__):
            expected = next(
                vars(c)["LookupType"] for c in canonical.__mro__
                if "LookupType" in vars(c))
            actual = next(
                (vars(c)["LookupType"] for c in cls.__mro__
                 if "LookupType" in vars(c)), None)
            if type(actual) is not int or actual != expected:
                bad = "LookupType"
        plain_fields = []
        for name in relevant:
            for c in cls.__mro__:
                if name not in vars(c):
                    continue
                if c.__module__.startswith(
                        "fontTools.ttLib.tables."):
                    break    # 正規クラスの欄・記述子
                value = vars(c)[name]
                if hasattr(value, "__get__") and not isinstance(
                        value, types.FunctionType):
                    if bad is None:
                        bad = name
                elif name not in (
                        "converters", "convertersByName",
                        "LookupType", "DontShare",
                        "sortCoverageLast"):
                    # compile は辞書の複製から欄を読むため、
                    # クラス属性だけの欄は判定で読む木と保存
                    # 内容が乖離する (辞書にある場合は除く)。
                    plain_fields.append(name)
                break
        child_keys = relevant - {
            "reader", "font", "table", "converters",
            "convertersByName", "LookupType", "DontShare",
            "sortCoverageLast", "preWrite", "postRead"}
        verdict = (True, bad, reader_bad,
                   frozenset(shadow_base),
                   frozenset(shadow_reader),
                   tuple(plain_fields), frozenset(child_keys),
                   cls.__getattribute__
                   is object.__getattribute__)
        type_cache[cls] = verdict
        return verdict

    stack = [(root, f"テーブル {tag} 配下 table")]
    while stack:
        obj, path = stack.pop()
        if id(obj) in seen:
            continue      # 共有部品・循環は1回だけ判定する
        seen.add(id(obj))
        if isinstance(obj, BaseTable):
            try:
                fields = object.__getattribute__(obj, "__dict__")
            except AttributeError:
                fields = None
            if type(fields) is not dict:
                raise ModifyError(
                    TH070,
                    f"{path} の実体が対応する内部部品でなく"
                    "構造として読めない")
            verdict = node_verdict(type(obj))
            if not verdict[0]:
                raise ModifyError(
                    TH070,
                    f"{path} の実体が対応する内部部品でなく"
                    "構造として読めない")
            (_ok, bad, reader_bad, shadow_base, shadow_reader,
             plain_fields, child_keys, attr_ok) = verdict
            if dict.__contains__(fields, "__getattribute__") \
                    or dict.__contains__(fields, "__getattr__") \
                    or not attr_ok:
                raise ModifyError(
                    TH070,
                    f"{path} の属性取得が上書きされており"
                    "保存内容が定まらない")
            reader = dict.get(fields, "reader")
            shadow = shadow_base | shadow_reader \
                if reader is not None else shadow_base
            shadowed = shadow.intersection(fields)
            if shadowed:
                raise ModifyError(
                    TH070,
                    f"{path} の {sorted(shadowed)[0]} が上書き"
                    "されており保存内容が定まらない")
            if bad is not None:
                raise ModifyError(
                    TH070,
                    f"{path} の {bad} が上書きされており"
                    "保存内容が定まらない")
            if reader is not None:
                # lazy 部品は保存段の ensureDecompiled が
                # decompile を呼び、readFormat・postRead を
                # 経て欄が定まる。
                if reader_bad is not None:
                    raise ModifyError(
                        TH070,
                        f"{path} の {reader_bad} が上書きされて"
                        "おり保存内容が定まらない")
                if type(reader) is not OTTableReader \
                        or not isinstance(
                            dict.get(fields, "font"), TTFont):
                    raise ModifyError(
                        TH070,
                        f"{path} の実体が対応する内部部品でなく"
                        "構造として読めない")
            for name in plain_fields:
                if obj is root and name in skip_root_fields:
                    continue  # compile が上書きする root 欄
                if not dict.__contains__(fields, name):
                    raise ModifyError(
                        TH070,
                        f"{path} の {name} が上書きされており"
                        "保存内容が定まらない")
            # 子は辞書の素の値だけを走査する。対象は
            # converter 欄と高水準欄で、reader・font は展開
            # 材料、余分属性・呼ばれないメソッドの影は保存段が
            # 読まないため辿らない (既存受理を維持する)。
            children = [
                (value, f"{path}.{key}")
                for key, value in dict.items(fields)
                if key in child_keys and value is not None
                and not (obj is root
                         and key in skip_root_fields)
                and type(value) not in (
                    int, float, str, bytes, bytearray)]
            stack.extend(reversed(children))
        elif isinstance(obj, _LayoutValueRecord):
            # ValueRecord は BaseTable でなく、保存段は欄を
            # getattr で読んで書く (device 欄は部品 compile)。
            try:
                fields = object.__getattribute__(obj, "__dict__")
            except AttributeError:
                fields = None
            if type(fields) is not dict:
                raise ModifyError(
                    TH070,
                    f"{path} の実体が対応する内部部品でなく"
                    "構造として読めない")
            if dict.__contains__(fields, "__getattribute__") \
                    or dict.__contains__(fields, "__getattr__") \
                    or type(obj).__getattribute__ \
                    is not object.__getattribute__ \
                    or any("__getattr__" in vars(cls)
                           for cls in type(obj).__mro__
                           if cls is not object):
                raise ModifyError(
                    TH070,
                    f"{path} の属性取得が上書きされており"
                    "保存内容が定まらない")
            value_fields = (
                "XPlacement", "YPlacement", "XAdvance",
                "YAdvance", "XPlaDevice", "YPlaDevice",
                "XAdvDevice", "YAdvDevice")
            for name in value_fields if type(
                    obj) is not _LayoutValueRecord else ():
                for cls in type(obj).__mro__:
                    if name not in vars(cls):
                        continue
                    if cls.__module__.startswith(
                            "fontTools.ttLib.tables."):
                        break
                    if hasattr(vars(cls)[name], "__get__") \
                            or not dict.__contains__(fields, name):
                        raise ModifyError(
                            TH070,
                            f"{path} の {name} が上書きされて"
                            "おり保存内容が定まらない")
                    break
            children = [
                (value, f"{path}.{key}")
                for key, value in dict.items(fields)
                if key in value_fields and value is not None
                and type(value) not in (
                    int, float, str, bytes, bytearray)]
            stack.extend(reversed(children))
        elif type(obj) is _LazyList:
            # lazy 入力の繰り返し欄は _LazyList で、要素は
            # 保存段の走査で初めて実体化する。判定では要素を
            # 実体化せず、実体化済みの要素だけを走査する。
            try:
                fields = object.__getattribute__(obj, "__dict__")
            except AttributeError:
                fields = None
            if type(fields) is not dict \
                    or type(dict.get(fields, "data")) is not list:
                raise ModifyError(
                    TH070,
                    f"{path} の実体が対応する内部部品でなく"
                    "構造として読めない")
            for name in ("__getitem__", "__iter__", "__len__",
                         "__getattribute__", "__getattr__"):
                if dict.__contains__(fields, name):
                    raise ModifyError(
                        TH070,
                        f"{path} の {name} が上書きされており"
                        "保存内容が定まらない")
            data = dict.get(fields, "data")
            children = []
            has_missing = False
            for index in range(list.__len__(data)):
                value = list.__getitem__(data, index)
                if _MissingItem is not None \
                        and type(value) is _MissingItem:
                    has_missing = True
                elif _LAZY_LIST_NEW and callable(value):
                    # Unmaterialized element (fontTools 4.69.1
                    # LazyList): do not call it here.  Only the
                    # genuine otConverters read_item shape is
                    # accepted; anything else is not a regular
                    # internal part.
                    if not (getattr(value, "__module__", "")
                            .startswith("fontTools.ttLib.tables.")
                            and getattr(value, "__qualname__", "")
                            .endswith("read_item")):
                        raise ModifyError(
                            TH070,
                            f"{path} の実体が対応する内部部品でなく"
                            "構造として読めない")
                elif value is not None and type(value) not in (
                        int, float, str, bytes, bytearray):
                    children.append((value, f"{path}[{index}]"))
            if has_missing:
                conv = dict.get(fields, "conv")
                conv_fields = getattr(conv, "__dict__", None)
                if type(dict.get(fields, "reader")) \
                        is not OTTableReader \
                        or not isinstance(
                            dict.get(fields, "font"), TTFont) \
                        or not type(conv).__module__.startswith(
                            "fontTools.ttLib.tables.") \
                        or (isinstance(conv_fields, dict)
                            and dict.__contains__(
                                conv_fields, "read")) \
                        or type(dict.get(fields, "pos")) is not int \
                        or type(dict.get(
                            fields, "recordSize")) is not int:
                    raise ModifyError(
                        TH070,
                        f"{path} の実体が対応する内部部品でなく"
                        "構造として読めない")
            stack.extend(reversed(children))
        elif isinstance(obj, (list, tuple, dict)):
            base = type(obj) if type(obj) in (
                list, tuple, dict) else next(
                cls for cls in type(obj).__mro__
                if cls in (list, tuple, dict))
            if type(obj) is base:
                pass            # 正規の列・辞書そのもの
            elif type(obj).__getattribute__ \
                    is not base.__getattribute__ \
                    or any("__getattr__" in vars(cls)
                           for cls in type(obj).__mro__
                           if cls not in (list, tuple, dict,
                                          object)):
                raise ModifyError(
                    TH070,
                    f"{path} の属性取得が上書きされており"
                    "保存内容が定まらない")
            methods = () if type(obj) is base else (
                ("__iter__", "__len__", "__getitem__")
                + (("items", "keys", "values", "get",
                    "__contains__") if base is dict else ()))
            try:
                obj_fields = object.__getattribute__(
                    obj, "__dict__")
            except AttributeError:
                obj_fields = None
            for method in methods:
                if isinstance(obj_fields, dict) \
                        and dict.__contains__(obj_fields, method):
                    raise ModifyError(
                        TH070,
                        f"{path} の {method} が上書きされて"
                        "おり保存内容が定まらない")
                actual_owner = next(
                    (cls for cls in type(obj).__mro__
                     if method in vars(cls)), None)
                if actual_owner is None or vars(
                        actual_owner)[method] is not vars(
                        base)[method]:
                    raise ModifyError(
                        TH070,
                        f"{path} の {method} が上書きされて"
                        "おり保存内容が定まらない")
            if base is dict:
                children = []
                for key in dict.__iter__(obj):
                    if key is not None and type(key) not in (
                            int, float, str, bytes, bytearray):
                        children.append((key, f"{path} のキー"))
                    value = dict.__getitem__(obj, key)
                    if value is not None and type(value) not in (
                            int, float, str, bytes, bytearray):
                        children.append(
                            (value, f"{path}[{key!r}]"))
                stack.extend(reversed(children))
            else:
                getitem = base.__getitem__
                children = [
                    (value, f"{path}[{index}]")
                    for index in range(base.__len__(obj))
                    if (value := getitem(obj, index)) is not None
                    and type(value) not in (
                        int, float, str, bytes, bytearray)]
                stack.extend(reversed(children))
        elif obj is None or isinstance(
                obj, (int, float, str, bytes, bytearray)):
            continue      # 素の値は保存段がそのまま書く
        else:
            raise ModifyError(
                TH070,
                f"{path} の実体が対応する内部部品でなく"
                "構造として読めない")

def _check_avar_colr_cpal_internals(font: TTFont, tag: str,
                                    table) -> None:
    """avar の segments 経路・COLR・CPAL 配下の内部部品の
    compile 上書き・構築形を TH070 で止める
    (compiler125 系統A)。

    compiler124 残FAIL「TSIC・ankr 等の AAT 系・avar の
    segments 経路・COLR 等の他内部部品 compile 上書き」
    のうち、BaseTTXConverter でない・segments から table
    を再構築する別経路を是正する (AAT 系は
    _check_layout_table_internals へ拡張済み)。実測
    (是正前、3グリフ合成フォントへ付けた展開済み
    構築形): avar は segments 辞書の __getitem__・内側
    辞書の items・segments プロパティの上書きが全入口を
    受理し保存・再読込で 0.5 の対応先が 0.25→0.9 へ
    化け、v2 の VarStore 配下 VarData の compile 影も
    Item 10→99 へ化けた。COLR は ColorLayers 辞書の
    items・層列の __iter__・LayerRecord の name
    プロパティ・duck 層・ColorLayers プロパティ・
    _toOTTable 影・table の木の LayerRecord compile 影が
    全入口を受理し層グリフ A→H・PaletteIndex 1→2 へ
    化けた。CPAL は palettes 列の __iter__・
    _compileColorRecords 影・Color の欄プロパティが
    全入口を受理し保存色が化けた。判定で対象の
    メソッド・記述子を呼ぶと任意コード実行と副作用が
    起き、1回の戻り値では次回一致も証明できないため、
    呼ばずに fontTools の正規クラスそのものの振る舞い
    (上書きなし) であることだけを確かめる。実在
    フォントの部品は正規クラスそのもの・列/辞書は素の
    list/dict であるため、誤拒否なしに閉じられる
    (システムフォントに avar・COLR・CPAL 保有は無く、
    合成正常形の保存・再読込で確認した。報告参照)。

    境界: 実体化済みで正規クラス (avar は
    table__a_v_a_r、COLR は table_C_O_L_R_、CPAL は
    table_C_P_A_L_) の実体だけを対象とする
    (DefaultTable 生バイト列形・タグと対応しない正規
    クラスの配置は既存受理を維持する)。
    avar は compile が読む segments・majorVersion・
    minorVersion・table のクラス記述子、実体の
    __setattr__ 上書き (compile が table を代入する)、
    segments が辞書でない構築形と __getitem__ 上書き、
    内側対応辞書が辞書でない構築形と items・__len__
    上書き、table の木 (compile が上書きする
    Version・AxisCount・AxisSegmentMap と、版1以下では
    書かれない VarIdxMap・VarStore を除く。記述子は
    代入を飲み込み得るため除かない) の
    _check_layout_table_internals と同じ境界、root の
    reader 残存 (segments で上書きした欄を展開段が
    生バイト列で戻し得る)、compile が軸タグを読む
    実体化済み fvar の axes 列・Axis の axisTag 記述子
    を確かめる。COLR は table がある形では table の木を
    同じ境界で確かめ (version・ColorLayers・
    _toOTTable は呼ばれないため除く)、table がない形
    では _toOTTable・version・ColorLayers の記述子、
    ColorLayers 辞書の items 上書き、層列の
    __iter__・__len__ 上書き、層が LayerRecord でない
    duck 構築形と name・colorID 記述子を確かめる。
    CPAL は compile が呼ぶ _compile* 補助メソッド、
    version・numPaletteEntries・palettes の記述子、
    palettes・各パレット列の __iter__・__len__ 上書き、
    色が Color でない duck 構築形と欄のサブクラス
    再定義、版1以上で読む paletteTypes・
    paletteLabels・paletteEntryLabels の記述子と列
    上書き・NO_NAME_ID の差し替えを確かめる。列・辞書は
    保存段が呼ぶメソッドの上書き・影と属性取得の
    上書きがないことを確かめる。判定は
    _check_table_entities 内でテーブル compile 判定の
    直後に全入口 (open_input・plan_bases・make_plan・
    apply_modify・generate_payload・
    program_from_source) で行い、部分変更前に止める。
    未実体化の lazy 入力は実体化せず判定を省く。
    生バイト列形・欄欠落 (segments・table・version・
    ColorLayers・palettes 等。table 欠落の既存受理と
    同じ境界)・上書きのないサブクラス・同一関数の
    クラス再代入・素のクラス属性の欄・共有部品・
    余分属性・呼ばれないメソッドの影・stub 形・
    対象限定入口の既存受理は維持する。fvar がない
    正規 avar と fvar 自体の内部部品は compiler126
    系統Dで同じ境界に寄せた (詳細は
    _check_fvar_internals)。欄の値の型/範囲・部品位置の
    構造不正・
    str・float 等のサブクラス上書き・出自まで偽る
    差し替え等の判定材料自体を偽るもの、上記以外の
    テーブル内部部品は残FAILとする。正常入力バイトは
    不変である。
    """
    canonical = {"avar": table__a_v_a_r,
                 "COLR": table_C_O_L_R_,
                 "CPAL": table_C_P_A_L_}[tag]
    if not isinstance(table, canonical):
        return            # 生バイト列形等は既存判定へ委ねる
    try:
        fields = object.__getattribute__(table, "__dict__")
    except AttributeError:
        return
    if type(fields) is not dict:
        return            # 辞書差し替えは既存判定で止まる

    def field_value(label, obj, field):
        """記述子を呼ばず素の欄値を返す (present, value)。"""
        try:
            obj_fields = object.__getattribute__(obj, "__dict__")
        except AttributeError:
            obj_fields = None
        if isinstance(obj_fields, dict) \
                and dict.__contains__(obj_fields, field):
            return True, dict.get(obj_fields, field)
        for cls in type(obj).__mro__:
            if field in vars(cls):
                value = vars(cls)[field]
                if hasattr(value, "__get__") and not isinstance(
                        value, types.FunctionType):
                    raise ModifyError(
                        TH070,
                        f"{label} の {field} が上書きされて"
                        "おり保存内容が定まらない")
                return True, value
        return False, None

    def check_method(label, obj, canonical_cls, method):
        try:
            obj_fields = object.__getattribute__(obj, "__dict__")
        except AttributeError:
            obj_fields = None
        if isinstance(obj_fields, dict) \
                and dict.__contains__(obj_fields, method):
            raise ModifyError(
                TH070,
                f"{label} の {method} が上書きされており"
                "保存内容が定まらない")
        expected_owner = next(
            c for c in canonical_cls.__mro__
            if method in vars(c))
        expected = vars(expected_owner)[method]
        actual_owner = next(
            (c for c in type(obj).__mro__ if method in vars(c)),
            None)
        func = expected.__func__ if isinstance(
            expected, (staticmethod, classmethod)) else expected
        if actual_owner is None \
                or vars(actual_owner)[method] is not expected \
                or getattr(func, "__module__", None) \
                != expected_owner.__module__ \
                or getattr(func, "__qualname__", None) \
                != expected_owner.__qualname__ + "." + method:
            raise ModifyError(
                TH070,
                f"{label} の {method} が上書きされており"
                "保存内容が定まらない")

    def check_container(label, obj, bases, methods):
        base = next(cls for cls in type(obj).__mro__
                    if cls in bases)
        if type(obj) is base:
            return        # 正規の列・辞書そのもの
        if type(obj).__getattribute__ \
                is not base.__getattribute__ \
                or any("__getattr__" in vars(cls)
                       for cls in type(obj).__mro__
                       if cls not in bases + (object,)):
            raise ModifyError(
                TH070,
                f"{label} の属性取得が上書きされており"
                "保存内容が定まらない")
        try:
            obj_fields = object.__getattribute__(obj, "__dict__")
        except AttributeError:
            obj_fields = None
        for method in methods:
            if isinstance(obj_fields, dict) \
                    and dict.__contains__(obj_fields, method):
                raise ModifyError(
                    TH070,
                    f"{label} の {method} が上書きされており"
                    "保存内容が定まらない")
            actual_owner = next(
                (cls for cls in type(obj).__mro__
                 if method in vars(cls)), None)
            if actual_owner is None or vars(
                    actual_owner)[method] is not vars(
                    base)[method]:
                raise ModifyError(
                    TH070,
                    f"{label} の {method} が上書きされており"
                    "保存内容が定まらない")

    def check_plain_object(label, obj):
        try:
            obj_fields = object.__getattribute__(obj, "__dict__")
        except AttributeError:
            obj_fields = None
        if type(obj_fields) is not dict:
            raise ModifyError(
                TH070,
                f"{label} の実体が対応する内部部品でなく"
                "構造として読めない")
        if type(obj).__getattribute__ \
                is not object.__getattribute__ \
                or dict.__contains__(obj_fields,
                                     "__getattribute__") \
                or dict.__contains__(obj_fields, "__getattr__") \
                or any("__getattr__" in vars(cls)
                       for cls in type(obj).__mro__
                       if not cls.__module__.startswith(
                           "fontTools.")):
            raise ModifyError(
                TH070,
                f"{label} の属性取得が上書きされており"
                "保存内容が定まらない")

    def sequence_items(obj):
        base = list if isinstance(obj, list) else tuple
        return [base.__getitem__(obj, index)
                for index in range(base.__len__(obj))]

    label = f"テーブル {tag}"
    if tag == "avar":
        if type(table).__setattr__ is not object.__setattr__:
            raise ModifyError(
                TH070,
                f"{label} の __setattr__ が上書きされており"
                "保存内容が定まらない")
        present, segments = field_value(label, table, "segments")
        if present:
            seg_label = f"{label} 配下 segments"
            if not isinstance(segments, dict):
                raise ModifyError(
                    TH070,
                    f"{seg_label} の実体が対応する内部部品で"
                    "なく構造として読めない")
            # compile は segments[軸タグ] だけを読む。
            check_container(seg_label, segments, (dict,),
                            ("__getitem__",))
            for axis in dict.__iter__(segments):
                inner = dict.__getitem__(segments, axis)
                inner_label = f"{seg_label}[{axis!r}]"
                if not isinstance(inner, dict):
                    raise ModifyError(
                        TH070,
                        f"{inner_label} の実体が対応する"
                        "内部部品でなく構造として読めない")
                # compile は sorted(内側.items()) と
                # len(内側) を読む。
                check_container(inner_label, inner, (dict,),
                                ("items", "__len__"))
        _present, major = field_value(
            label, table, "majorVersion")
        field_value(label, table, "minorVersion")
        # compiler126 系統D: avar compile は最初に
        # ttFont["fvar"].axes を読むため、fvar が実体化済み
        # テーブルにも reader にもない正規 avar は保存時に
        # 未捕捉 KeyError となる (実測は
        # _check_fvar_internals 参照)。reader にある lazy
        # fvar は compile が実体化するため present とし、
        # ここでは実体化しない。fvar 実体が None・生保持形・
        # 対応しない正規クラスの配置は既存判定・既存受理へ
        # 委ねるため、タグ自体の不在だけを止める。生保持形
        # avar は本関数冒頭で除かれており compile が fvar を
        # 読まないため対象外である。
        tables0 = getattr(font, "tables", None)
        if isinstance(tables0, dict) \
                and not dict.__contains__(tables0, "fvar"):
            try:
                reader = object.__getattribute__(font, "reader")
            except AttributeError:
                reader = None
            reader_tables = getattr(reader, "tables", None)
            if not (isinstance(reader_tables, dict)
                    and dict.__contains__(reader_tables,
                                          "fvar")):
                raise ModifyError(
                    TH070,
                    "テーブル avar はあるが対の fvar テーブルが"
                    "なく構造として読めない")
        # compile が軸タグを読む実体化済み fvar の axes。
        # lazy・生バイト列形の fvar は実体化しない。
        tables = getattr(font, "tables", None)
        fvar = tables.get("fvar") if isinstance(
            tables, dict) else None
        if isinstance(fvar, table__f_v_a_r):
            present, axes = field_value(
                "テーブル fvar", fvar, "axes")
            if present:
                axes_label = "テーブル fvar 配下 axes"
                if not isinstance(axes, (list, tuple)):
                    raise ModifyError(
                        TH070,
                        f"{axes_label} の実体が対応する"
                        "内部部品でなく構造として読めない")
                check_container(axes_label, axes,
                                (list, tuple),
                                ("__iter__", "__len__"))
                for index, axis in enumerate(
                        sequence_items(axes)):
                    axis_label = f"{axes_label}[{index}]"
                    if not isinstance(axis, _FvarAxis):
                        raise ModifyError(
                            TH070,
                            f"{axis_label} の実体が対応する"
                            "内部部品でなく構造として"
                            "読めない")
                    check_plain_object(axis_label, axis)
                    field_value(axis_label, axis, "axisTag")
        present, root = field_value(label, table, "table")
        if present:
            if isinstance(root, BaseTable):
                try:
                    root_fields = object.__getattribute__(
                        root, "__dict__")
                except AttributeError:
                    root_fields = None
                if isinstance(root_fields, dict) \
                        and dict.get(root_fields,
                                     "reader") is not None:
                    # segments で上書きした欄を展開段が
                    # 生バイト列で戻し得る。
                    raise ModifyError(
                        TH070,
                        f"{label} 配下 table の reader が"
                        "上書きされており保存内容が"
                        "定まらない")
            skip = {"Version", "AxisCount", "AxisSegmentMap"}
            if not (type(major) is int and major >= 2):
                skip |= {"VarIdxMap", "VarStore"}
            _check_layout_table_internals(
                tag, table, root_value=root, has_root=True,
                skip_root_fields=skip)
        return
    if tag == "COLR":
        present, root = field_value(label, table, "table")
        if present:
            # compile は table の木だけを書く。
            _check_layout_table_internals(
                tag, table, root_value=root, has_root=True)
            return
        check_method(label, table, canonical, "_toOTTable")
        field_value(label, table, "version")
        present, layers_by_glyph = field_value(
            label, table, "ColorLayers")
        if not present:
            return
        layers_label = f"{label} 配下 ColorLayers"
        if not isinstance(layers_by_glyph, dict):
            raise ModifyError(
                TH070,
                f"{layers_label} の実体が対応する内部部品で"
                "なく構造として読めない")
        check_container(layers_label, layers_by_glyph,
                        (dict,), ("items",))
        for glyph in dict.__iter__(layers_by_glyph):
            layers = dict.__getitem__(layers_by_glyph, glyph)
            glyph_label = f"{layers_label}[{glyph!r}]"
            if not isinstance(layers, (list, tuple)):
                raise ModifyError(
                    TH070,
                    f"{glyph_label} の実体が対応する内部"
                    "部品でなく構造として読めない")
            check_container(glyph_label, layers,
                            (list, tuple),
                            ("__iter__", "__len__"))
            for index, layer in enumerate(
                    sequence_items(layers)):
                layer_label = f"{glyph_label}[{index}]"
                if not isinstance(layer, _ColrLayerRecord):
                    raise ModifyError(
                        TH070,
                        f"{layer_label} の実体が対応する"
                        "内部部品でなく構造として読めない")
                check_plain_object(layer_label, layer)
                field_value(layer_label, layer, "name")
                field_value(layer_label, layer, "colorID")
        return
    # CPAL
    for method in ("_compileColorRecords", "_compilePalette",
                   "_compilePaletteTypes",
                   "_compilePaletteLabels",
                   "_compilePaletteEntryLabels"):
        check_method(label, table, canonical, method)
    _present, version = field_value(label, table, "version")
    field_value(label, table, "numPaletteEntries")
    present, palettes = field_value(label, table, "palettes")
    if present:
        palettes_label = f"{label} 配下 palettes"
        if not isinstance(palettes, (list, tuple)):
            raise ModifyError(
                TH070,
                f"{palettes_label} の実体が対応する内部"
                "部品でなく構造として読めない")
        check_container(palettes_label, palettes,
                        (list, tuple), ("__iter__", "__len__"))
        for index, palette in enumerate(
                sequence_items(palettes)):
            palette_label = f"{palettes_label}[{index}]"
            if not isinstance(palette, (list, tuple)):
                raise ModifyError(
                    TH070,
                    f"{palette_label} の実体が対応する"
                    "内部部品でなく構造として読めない")
            check_container(palette_label, palette,
                            (list, tuple),
                            ("__iter__", "__len__"))
            for color_index, color in enumerate(
                    sequence_items(palette)):
                color_label = f"{palette_label}[{color_index}]"
                if not isinstance(color, _CpalColor):
                    raise ModifyError(
                        TH070,
                        f"{color_label} の実体が対応する"
                        "内部部品でなく構造として読めない")
                if type(color).__getattribute__ \
                        is not tuple.__getattribute__ \
                        or any("__getattr__" in vars(cls)
                               for cls in type(color).__mro__
                               if not cls.__module__.startswith(
                                   "fontTools.")):
                    raise ModifyError(
                        TH070,
                        f"{color_label} の属性取得が上書き"
                        "されており保存内容が定まらない")
                for field in ("blue", "green", "red",
                              "alpha"):
                    if any(field in vars(cls)
                           for cls in type(color).__mro__
                           if not cls.__module__.startswith(
                               "fontTools.")):
                        raise ModifyError(
                            TH070,
                            f"{color_label} の {field} が"
                            "上書きされており保存内容が"
                            "定まらない")
    if type(version) is int and version < 1:
        return            # 版0では補助欄・定数を読まない
    if dict.__contains__(fields, "NO_NAME_ID"):
        raise ModifyError(
            TH070,
            f"{label} の NO_NAME_ID が上書きされており"
            "保存内容が定まらない")
    owner = next((cls for cls in type(table).__mro__
                  if "NO_NAME_ID" in vars(cls)), None)
    if owner is None or vars(owner)["NO_NAME_ID"] \
            is not vars(canonical)["NO_NAME_ID"]:
        raise ModifyError(
            TH070,
            f"{label} の NO_NAME_ID が上書きされており"
            "保存内容が定まらない")
    for field in ("paletteTypes", "paletteLabels",
                  "paletteEntryLabels"):
        present, value = field_value(label, table, field)
        if not present or value is None:
            continue
        field_label = f"{label} 配下 {field}"
        if not isinstance(value, (list, tuple)):
            raise ModifyError(
                TH070,
                f"{field_label} の実体が対応する内部部品で"
                "なく構造として読めない")
        check_container(field_label, value, (list, tuple),
                        ("__iter__", "__len__"))


def _check_fvar_internals(font: TTFont, table) -> None:
    """fvar 配下の内部部品の compile 上書き・構築形と、
    fvar がない avar を TH070 で止める
    (compiler126 系統D)。

    compiler125 残FAIL「fvar の instances 等の他内部部品
    compile 上書き、fvar がない avar」を是正する。fvar
    compile は axes・instances を len・反復で読み、各
    Axis の compile と axisTag、各 NamedInstance の
    postscriptNameID と compile (coordinates[軸タグ] を
    読む) を呼ぶ。実測 (是正前、3グリフ合成フォントへ
    付けた展開済み構築形): NamedInstance・Axis の
    compile インスタンス影 (座標 700→100・maxValue
    900→100 へ書き換える)・例外を投げる compile 影、
    axes・instances 列の __iter__ 上書き (空列を見せる)、
    coordinates 辞書の __getitem__ 上書き、compile を
    持つ duck NamedInstance、Axis・NamedInstance の欄
    プロパティ、fvar の axes プロパティは
    plan_bases・make_plan・apply_modify・
    generate_payload・program_from_source の全入口を
    受理し、保存・再読込で内容が化けるか保存時に
    未捕捉例外となった (open_input は fvar・avar 自体を
    既存 TH070 で止める)。fvar がない正規 avar
    (segments 欠落形を含む) も全入口を受理し、保存時に
    avar compile が ttFont["fvar"] で未捕捉 KeyError と
    なった。判定で対象のメソッド・記述子を呼ぶと任意
    コード実行と副作用が起き、1回の戻り値では次回一致も
    証明できないため、呼ばずに fontTools の正規クラス
    そのものの振る舞い (上書きなし) であることだけを
    確かめる。実在フォントの部品は正規クラスそのもの・
    列/辞書は素の list/dict であるため、誤拒否なしに
    閉じられる (システムフォント1,845件に fvar・avar
    保有は無く、合成正常形の保存・再読込で確認した。
    報告参照)。

    境界: 実体化済みで正規クラス (table__f_v_a_r) の
    実体だけを対象とする (DefaultTable 生バイト列形・
    タグと対応しない正規クラスの配置は既存受理を
    維持する)。axes・instances のクラス記述子、列で
    ない構築形と __iter__・__len__ 上書き、各要素が
    Axis・NamedInstance でない duck 構築形、要素の
    属性取得の上書き、compile のインスタンス影・
    サブクラス上書き (同一関数の再代入は除く)、
    compile が読む欄 (Axis の axisTag・minValue・
    defaultValue・maxValue・flags・axisNameID、
    NamedInstance の subfamilyNameID・flags・
    postscriptNameID・coordinates) のクラス記述子、
    coordinates が辞書でない構築形と __getitem__
    上書きを確かめる。列・辞書は保存段が呼ぶメソッドの
    上書き・影と属性取得の上書きがないことを確かめる。
    fvar がない avar は _check_avar_colr_cpal_internals
    側で、実体化済みテーブルにも reader にも fvar
    タグがない正規 avar だけを同じ TH070 で止める
    (reader にある lazy fvar は実体化せず present と
    し、生保持形 avar・fvar 実体 None・生保持形 fvar・
    対応しない正規クラスの配置は既存判定・既存受理へ
    委ねる)。判定は _check_table_entities 内で
    テーブル compile 判定の直後に全入口 (open_input・
    plan_bases・make_plan・apply_modify・
    generate_payload・program_from_source) で行い、
    部分変更前に止める。未実体化の lazy 入力は
    実体化せず判定を省く。生バイト列形・欄欠落
    (axes・instances・coordinates・要素の欄等。
    compiler125 の欄欠落の既存受理と同じ境界)・
    上書きのないサブクラス・同一関数のクラス再代入・
    素のクラス属性の欄・tuple 列・共有部品・余分属性・
    呼ばれないメソッド (decompile・toXML・列の
    __getitem__・coordinates の items 等) の上書き・
    stub 形・対象限定入口の既存受理は維持する。
    欄の値の型/範囲・coordinates の軸キー欠落等の
    部品位置の構造不正・str・float 等のサブクラス
    上書き・出自まで偽る差し替え等の判定材料自体を
    偽るもの、上記以外のテーブル内部部品は残FAILと
    する。正常入力バイトは不変である。
    """
    if not isinstance(table, table__f_v_a_r):
        return            # 生バイト列形等は既存判定へ委ねる
    try:
        fields = object.__getattribute__(table, "__dict__")
    except AttributeError:
        return
    if type(fields) is not dict:
        return            # 辞書差し替えは既存判定で止まる

    def field_value(label, obj, field):
        """記述子を呼ばず素の欄値を返す (present, value)。"""
        try:
            obj_fields = object.__getattribute__(obj, "__dict__")
        except AttributeError:
            obj_fields = None
        if isinstance(obj_fields, dict) \
                and dict.__contains__(obj_fields, field):
            return True, dict.get(obj_fields, field)
        for cls in type(obj).__mro__:
            if field in vars(cls):
                value = vars(cls)[field]
                if hasattr(value, "__get__") and not isinstance(
                        value, types.FunctionType):
                    raise ModifyError(
                        TH070,
                        f"{label} の {field} が上書きされて"
                        "おり保存内容が定まらない")
                return True, value
        return False, None

    def check_compile(label, obj, canonical_cls):
        try:
            obj_fields = object.__getattribute__(obj, "__dict__")
        except AttributeError:
            obj_fields = None
        if isinstance(obj_fields, dict) \
                and dict.__contains__(obj_fields, "compile"):
            raise ModifyError(
                TH070,
                f"{label} の compile が上書きされており"
                "保存内容が定まらない")
        expected = vars(canonical_cls)["compile"]
        actual_owner = next(
            (c for c in type(obj).__mro__
             if "compile" in vars(c)), None)
        if actual_owner is None \
                or vars(actual_owner)["compile"] is not expected \
                or getattr(expected, "__module__", None) \
                != canonical_cls.__module__ \
                or getattr(expected, "__qualname__", None) \
                != canonical_cls.__qualname__ + ".compile":
            raise ModifyError(
                TH070,
                f"{label} の compile が上書きされており"
                "保存内容が定まらない")

    def check_container(label, obj, bases, methods):
        base = next(cls for cls in type(obj).__mro__
                    if cls in bases)
        if type(obj) is base:
            return        # 正規の列・辞書そのもの
        if type(obj).__getattribute__ \
                is not base.__getattribute__ \
                or any("__getattr__" in vars(cls)
                       for cls in type(obj).__mro__
                       if cls not in bases + (object,)):
            raise ModifyError(
                TH070,
                f"{label} の属性取得が上書きされており"
                "保存内容が定まらない")
        try:
            obj_fields = object.__getattribute__(obj, "__dict__")
        except AttributeError:
            obj_fields = None
        for method in methods:
            if isinstance(obj_fields, dict) \
                    and dict.__contains__(obj_fields, method):
                raise ModifyError(
                    TH070,
                    f"{label} の {method} が上書きされて"
                    "おり保存内容が定まらない")
            actual_owner = next(
                (cls for cls in type(obj).__mro__
                 if method in vars(cls)), None)
            if actual_owner is None or vars(
                    actual_owner)[method] is not vars(
                    base)[method]:
                raise ModifyError(
                    TH070,
                    f"{label} の {method} が上書きされて"
                    "おり保存内容が定まらない")

    def check_plain_object(label, obj):
        try:
            obj_fields = object.__getattribute__(obj, "__dict__")
        except AttributeError:
            obj_fields = None
        if type(obj_fields) is not dict:
            raise ModifyError(
                TH070,
                f"{label} の実体が対応する内部部品でなく"
                "構造として読めない")
        if type(obj).__getattribute__ \
                is not object.__getattribute__ \
                or dict.__contains__(obj_fields,
                                     "__getattribute__") \
                or dict.__contains__(obj_fields, "__getattr__") \
                or any("__getattr__" in vars(cls)
                       for cls in type(obj).__mro__
                       if not cls.__module__.startswith(
                           "fontTools.")):
            raise ModifyError(
                TH070,
                f"{label} の属性取得が上書きされており"
                "保存内容が定まらない")

    def sequence_items(obj):
        base = list if isinstance(obj, list) else tuple
        return [base.__getitem__(obj, index)
                for index in range(base.__len__(obj))]

    label = "テーブル fvar"
    present, axes = field_value(label, table, "axes")
    if present:
        axes_label = f"{label} 配下 axes"
        if not isinstance(axes, (list, tuple)):
            raise ModifyError(
                TH070,
                f"{axes_label} の実体が対応する内部部品で"
                "なく構造として読めない")
        # compile は len(axes) と反復で軸を読む。
        check_container(axes_label, axes, (list, tuple),
                        ("__iter__", "__len__"))
        for index, axis in enumerate(sequence_items(axes)):
            axis_label = f"{axes_label}[{index}]"
            if not isinstance(axis, _FvarAxis):
                raise ModifyError(
                    TH070,
                    f"{axis_label} の実体が対応する内部部品で"
                    "なく構造として読めない")
            check_plain_object(axis_label, axis)
            check_compile(axis_label, axis, _FvarAxis)
            for field in ("axisTag", "minValue",
                          "defaultValue", "maxValue", "flags",
                          "axisNameID"):
                field_value(axis_label, axis, field)
    present, instances = field_value(label, table, "instances")
    if present:
        instances_label = f"{label} 配下 instances"
        if not isinstance(instances, (list, tuple)):
            raise ModifyError(
                TH070,
                f"{instances_label} の実体が対応する内部"
                "部品でなく構造として読めない")
        # compile は len(instances)・反復と各要素の
        # postscriptNameID・compile を読む。
        check_container(instances_label, instances,
                        (list, tuple), ("__iter__", "__len__"))
        for index, instance in enumerate(
                sequence_items(instances)):
            inst_label = f"{instances_label}[{index}]"
            if not isinstance(instance, _FvarNamedInstance):
                raise ModifyError(
                    TH070,
                    f"{inst_label} の実体が対応する内部部品で"
                    "なく構造として読めない")
            check_plain_object(inst_label, instance)
            check_compile(inst_label, instance,
                          _FvarNamedInstance)
            for field in ("subfamilyNameID", "flags",
                          "postscriptNameID"):
                field_value(inst_label, instance, field)
            present, coordinates = field_value(
                inst_label, instance, "coordinates")
            if present:
                coord_label = f"{inst_label} 配下 coordinates"
                if not isinstance(coordinates, dict):
                    raise ModifyError(
                        TH070,
                        f"{coord_label} の実体が対応する内部"
                        "部品でなく構造として読めない")
                # NamedInstance.compile は
                # coordinates[軸タグ] だけを読む。
                check_container(coord_label, coordinates,
                                (dict,), ("__getitem__",))


def _check_table_entities(font: TTFont) -> None:
    """任意テーブルの実体 None を TH070 で止める (compiler103)。

    compiler102 が必須テーブルの実体 None を全入口化したが、
    任意テーブル (DSIG・GDEF・GSUB・GPOS・prep・fpgm・
    cvt・FFTM 等) の実体 None は残っていた。実測 (是正前、
    3グリフ合成フォントの構築形と DejaVuSans の reader
    残存形・lazy 形): GSUB・GPOS・GDEF・FFTM 等の None は
    plan_bases・make_plan・apply_modify・
    generate_payload・program_from_source の全入口を
    受理し、保存時に未捕捉 AttributeError となった。
    prep・fpgm・cvt の None は構築形で plan_bases・
    make_plan・apply_modify・generate_payload が未捕捉
    KeyError、reader 残存形・lazy 形では入口内で生バイト列
    から黙って復活して受理された (実体化の有無で結果が
    変わる)。DSIG の None は make_plan・apply_modify・
    generate_payload が未捕捉 KeyError、plan_bases・
    program_from_source は受理した。欠けた実体は他の
    テーブルから一意に定まらず、落とせば保持テーブルが
    黙って消えるため、必須テーブル (compiler102)・
    kern〜hhea (compiler96〜100) と同じ既存コード TH070
    (新規診断なし) で部分変更前に止める。

    判定は open_input・plan_bases・make_plan・
    apply_modify (modify_file は open_input 経由)・
    generate_payload・program_from_source の全入口で、
    実体化・DSIG 判定で None が置き換わる・未捕捉例外に
    なる前に行う。必須テーブルと個別判定済みテーブルは
    既存文面を維持するため本判定では除く (そちらの判定が
    同じ入口群で TH070 とする)。lazy 未実体化 (tables に
    項目が無い形)・stub 辞書形 (値 None が存在を表す形)・
    extract_outline・cap_height_ref の対象限定受理は
    維持する。正常入力バイトは不変である。

    compiler109: 実体 None の次に残っていた、None でない
    がテーブルとして読めない実体も同じ境界で止める。
    実測 (是正前、3グリフ合成フォントの構築形・reader
    残存形・lazy 形): GSUB・GPOS・GDEF・FFTM・STAT・
    BASE・hdmx・未知タグ等の実体が str/int/list/dict/
    object/bytes/bool の形と、name 実体が int/list/
    dict/object/bytes/bool の形 (names 欄が無いため空
    テーブルとして素通りした) は全入口を受理し、保存時
    に未捕捉 AttributeError となった。prep・fpgm・cvt・
    DSIG の同形は入口により未捕捉 AttributeError/
    TypeError か受理に分かれた。DefaultTable そのもの
    で保持バイト列 data が欠落・None・str/int/list の
    形 (任意タグ・GSUB・FFTM 等) も全入口を受理し保存
    時に未捕捉例外となった。タグキーが文字列でない・
    4文字でない・ASCII で表せない形も全入口を受理し
    保存時に未捕捉例外となった。実在フォントの実体化
    済みテーブルは全て DefaultTable のサブクラスであり
    (システムフォント1,845件で実測)、未知タグの正当な
    保持形は DefaultTable＋バイト列 data であるため、
    これらと compile を持つ構築形 (保存でバイト列に
    なる既存受理)・GlyphOrder 疑似テーブル項目・
    stub 形 (辞書形と TTFont でない tables 形)・lazy
    未実体化は維持し、テーブルとして読めない実体だけ
    を既存コード TH070 (新規診断なし) で止める。実体
    None の既存文面・優先順は変えない (必須・個別判定
    済みテーブルの None はそちらの判定へ委ねる)。

    compiler110: prep/fpgm の program と cvt の values の
    形も同じ境界で止める。実測 (是正前、3グリフ合成
    フォントの構築形・reader 残存形・lazy 形):
    program 欠落・None・str/bytes/int/list/object の形と
    Program.bytecode が bytes/str/list/None・多バイト要素
    array の形、assembly が文字列・非文字列要素の形は
    plan_bases・make_plan・apply_modify・
    generate_payload で未捕捉 AttributeError/TypeError、
    program_from_source では受理 (保存時未捕捉例外) と
    入口で分かれた。cvt values 欠落・None の形は入口に
    より未捕捉例外か受理、list/str/bytes/tuple/dict の
    形は全入口受理・保存時未捕捉例外、array('H'/'b'/
    'i'/'d' 等) の形は要素が黙って再解釈され件数・
    符号・値が化けたまま保存された (array('i',[1,2]) が
    [0,1,0,2]、array('H',[40000]) が [-25536] 等)。
    prep/fpgm/cvt 実体が DefaultTable 生保持・compile
    構築形・汎用サブクラスの形は入口により未捕捉例外か
    受理に分かれ、program/values と data/compile 戻り値
    が別内容でも全入口受理して保存は後者になる乖離も
    あった。実在フォントの prep/fpgm/cvt は全て対応
    テーブルクラス＋Program(array('B') bytecode)/
    array('h') values であるため (システムフォント
    1,845件中 prep/fpgm 各1,693件・cvt 1,695件で実測)、
    これらと prep/fpgm 相互配置・対応クラス/Program/
    array のサブクラス・空 Program・assembly 列形・
    array('b') bytecode・getBytecode 構築形・stub 形・
    lazy 未実体化・対象限定入口の既存受理は維持し、
    読めない program/values だけを既存コード TH070
    (新規診断なし) で止める。assembly の内容・
    getBytecode/compile 戻り値の形は残FAILとする。

    compiler111: その残FAIL (program.assembly の内容、
    getBytecode/compile 戻り値の形) を同じ境界で止める。
    実測 (是正前): assembly のみの未知ニーモニック・構文
    不正・PUSH 範囲外・INSTR999 等は4入口で未捕捉例外、
    program_from_source では受理 (保存時未捕捉例外)。
    bytecode と併存する assembly は乖離・不正でも全入口
    受理され保存で黙って落ちた。getBytecode 構築形の
    戻り値 str/list/int/None/array は未捕捉例外・黙った
    再解釈・保存時例外に分かれ、状態依存・例外・別内容を
    返す getBytecode/_assemble/compile/tobytes 上書き
    (サブクラス・インスタンス影) と program/bytecode
    プロパティ、assembly list の状態依存走査も全入口
    受理され走査内容と保存内容が乖離した。判定で対象の
    getBytecode/compile を呼ぶと任意コード実行と副作用が
    起き、1回の戻り値では次回一致も証明できないため、
    呼ばずに fontTools そのものの振る舞い (上書きなし)
    であることだけを確かめ、assembly の内容は素の
    Program の複製で組み立てて検証し、bytecode と併存
    する場合は一致を要求する。グリフ program も
    _check_glyph_structure 側で同じ判定に寄せる
    (program_from_source のグリフ構造判定なしは既存境界
    として残る)。上書きのないサブクラス・空 Program・
    assembly 列形・array('b') bytecode・bytecode と一致
    する assembly (getAssembly(preserve=True) 生成形)・
    対応クラス実体の冗長 data・stub 形・lazy 未実体化・
    対象限定入口の既存受理は維持する。prep/fpgm 以外の
    保持テーブルの compile 上書き/構築形の戻り値の形、
    グリフ実体の compile 上書き、属性取得そのものを
    偽る形のうち判定材料自体を偽るものは残FAILとする。

    compiler112: その残FAILのうち、prep/fpgm 以外を含む
    保持テーブル全般の compile 上書き/構築形を同じ境界で
    止める (判定本体は _check_table_compile)。実測
    (是正前): GSUB・name・head・glyf・cvt・未知タグ等の
    compile 上書き (サブクラス・インスタンス影) と
    compile を持つ構築形 (DefaultTable でない実体) は、
    戻り値が別内容・状態依存でも全入口受理され保存内容が
    走査内容と乖離し、str/None・例外の形は保存時未捕捉
    例外となった。DefaultTable サブクラス (生保持形) の
    data 欠落・str も全入口受理・保存時未捕捉例外となった。
    判定では対象の compile を呼ばず、正規クラスが継承する
    fontTools の compile そのもの (上書きなし) であること
    と、生保持形では data がバイト列であることだけを
    確かめる。上書きのないサブクラス・正規クラスそのもの・
    生保持 data の bytes/bytearray・stub 形・lazy
    未実体化・GlyphOrder 疑似テーブル・対象限定入口の
    既存受理は維持する。グリフ実体の compile 上書き、
    テーブル内部の部品 (cmap サブテーブル・GSUB 配下等) の
    compile 上書き、compile が内部で呼ぶ補助メソッドの
    上書き、タグと対応しない正規クラスの配置、正規クラス
    自体への差し替えで出自まで偽る形等の判定材料自体を
    偽るものは残FAILとする。

    compiler113: グリフ実体の compile 上書き・構築形を
    _check_glyph_compile で同じ境界に寄せた (詳細は同関数)。
    compiler114: compile・保存・判定経路が内部で呼ぶ
    グリフ補助メソッド14件 (expand・isComposite・
    recalcBounds・compileDeltasGreedy 等) の上書きも同関数で
    止める。実測 (是正前) では全入口受理・保存内容乖離か、
    入口内・保存時の未捕捉例外となった。判定では対象を
    呼ばない。テーブル内部部品の compile 上書き、判定・
    保存経路で呼ばれないグリフメソッドの上書き、出自まで
    偽る差し替えは残FAILとする。

    compiler115: その残FAILのうち、cmap サブテーブルの
    compile と保存・判定経路が内部で呼ぶ補助メソッド
    (decompile・ensureDecompiled・isUnicode・__lt__ 等、
    形式別の setIDDelta・_computeGIDs・_IsInSameRun・
    _format_step を含む) の上書きを
    _check_cmap_subtable_compile で同じ境界に寄せた
    (詳細は同関数)。実測 (是正前) では全入口受理・保存
    内容乖離か保存時未捕捉例外となった。判定では対象を
    呼ばない。cmap テーブル自体の補助メソッド上書き、
    cmap 以外のテーブル内部部品の compile 上書き、判定・
    保存経路で呼ばれないメソッドの上書き、出自まで偽る
    差し替えは残FAILとする。

    compiler117: その残FAILのうち、cmap テーブル自体の
    補助メソッド (getcmap・getBestCmap・buildReversed・
    decompile・ensureDecompiled) と tables・
    tableVersion 記述子の上書きを
    _check_cmap_table_aux で同じ境界に寄せた
    (詳細は同関数)。実測 (是正前) では全入口受理され、
    ソース経路の未捕捉例外・TH071 化け・保存内容乖離と
    なった。判定では対象を呼ばない。cmap 以外のテーブル
    内部部品の compile 上書き、判定・保存経路で呼ばれ
    ないメソッドの上書き、出自まで偽る差し替えは
    残FAILとする。

    compiler119: その残FAILのうち、kern サブテーブルの
    compile 上書き・構築形・形式と正規クラスの不一致を
    _check_kern_subtable_compile で同じ境界に寄せた
    (詳細は同関数)。実測 (是正前) では全入口受理され、
    保存内容乖離か保存時未捕捉例外となった。判定では
    対象を呼ばない。GSUB 配下等の他のテーブル内部部品の
    compile 上書き、判定・保存経路で呼ばれないメソッド
    の上書き、出自まで偽る差し替えは残FAILとする。

    compiler120: その残FAILのうち、name レコードの
    toBytes・getEncoding・__lt__ 上書き・構築形・欄記述子
    を _check_name_record_compile で同じ境界に寄せた
    (詳細は同関数)。実測 (是正前) では全入口受理され、
    保存内容乖離か保存時未捕捉例外となり、str 文字列では
    判定自体が対象の toBytes を呼んでいた。判定では対象を
    呼ばない。GSUB 配下等の他のテーブル内部部品の
    compile 上書き、判定・保存経路で呼ばれないメソッド
    の上書き、出自まで偽る差し替えは残FAILとする。

    compiler121: その残FAILのうち、複合グリフの
    コンポーネントの compile 上書き・構築形・欄記述子を
    _check_glyph_compile 経由の
    _check_glyph_component_compile で同じ境界に寄せた
    (詳細は _check_glyph_compile)。実測 (是正前) では
    全入口受理され、保存内容乖離か保存時未捕捉例外と
    なった。判定では対象を呼ばない。GSUB 配下等の他の
    テーブル内部部品の compile 上書き、判定・保存経路で
    呼ばれないメソッドの上書き、出自まで偽る差し替えは
    残FAILとする。

    compiler122: その残FAILのうち、単純グリフの座標列
    (GlyphCoordinates) の copy 等の上書き・構築形・_a
    の形を _check_glyph_compile 経由の
    _check_glyph_coordinates_compile で同じ境界に寄せた
    (詳細は _check_glyph_compile)。実測 (是正前) では
    全入口受理され、保存内容乖離か保存時未捕捉例外と
    なった。判定では対象を呼ばない。GSUB 配下等の他の
    テーブル内部部品の compile 上書き、判定・保存経路で
    呼ばれないメソッドの上書き、出自まで偽る差し替えは
    残FAILとする。

    compiler123 系統A: その残FAILのうち、GSUB・GPOS・
    GDEF 配下の内部部品 (otTables の木) の compile・
    preWrite 等の上書き・構築形・欄記述子・列/辞書の
    上書きを _check_layout_table_internals で同じ境界に
    寄せた (詳細は同関数)。実測 (是正前) では全入口
    受理され、保存内容乖離か保存時未捕捉例外となった。
    判定では対象を呼ばず、lazy な reader 部品は実体化
    しない。他のテーブル内部部品の compile 上書き、
    判定・保存経路で呼ばれないメソッドの上書き、出自
    まで偽る差し替えは残FAILとする。

    compiler124 系統A: その残FAILのうち、BASE・JSTF・
    MATH・STAT・HVAR・VVAR・MVAR 配下の内部部品
    (otTables の木) の compile・preWrite 等の上書き・
    構築形・欄記述子・列/辞書の上書きを
    _check_layout_table_internals の同じ境界へ拡張した
    (詳細は同関数)。実測 (是正前) では全入口受理され、
    保存・再読込で内容が化けた。判定では対象を呼ばず、
    lazy な reader 部品は実体化しない。TSIC・AAT 系・
    avar・COLR 等の他のテーブル内部部品、未知版 OS/2
    の生バイト保持、判定・保存経路で呼ばれないメソッド
    の上書き、出自まで偽る差し替えは残FAILとする。

    compiler125 系統A: その残FAILのうち、TSIC・ankr・
    bsln・cidg・feat・gcid・lcar・mort・morx・opbd・
    prop 配下の内部部品 (otTables の木) を
    _check_layout_table_internals の同じ境界へ拡張し、
    avar の segments 経路・COLR・CPAL 配下の内部部品を
    _check_avar_colr_cpal_internals で同じ境界に寄せた
    (詳細は各関数)。実測 (是正前) では全入口受理され、
    保存・再読込で内容が化けた。判定では対象を呼ばず、
    lazy な reader 部品は実体化しない。fvar 等の他
    テーブル内部部品、未知版 OS/2 の生バイト保持、
    判定・保存経路で呼ばれないメソッドの上書き、
    出自まで偽る差し替えは残FAILとする。

    compiler126 系統D: その残FAILのうち、fvar 配下の
    内部部品 (axes・instances・Axis・NamedInstance・
    coordinates) の compile・欄記述子・列/辞書上書き・
    構築形と、fvar がない正規 avar を
    _check_fvar_internals と avar 判定側で同じ境界に
    寄せた (詳細は同関数)。実測 (是正前) では全入口
    受理され、保存内容乖離か保存時未捕捉例外となった。
    判定では対象を呼ばず、lazy な fvar は実体化しない。
    他のテーブル内部部品、未知版 OS/2 の生バイト保持、
    判定・保存経路で呼ばれないメソッドの上書き、
    出自まで偽る差し替えは残FAILとする。

    compiler126 系統A: その残FAILのうち、cmap の
    tables 列・cmap 辞書 (形式14の uvsDict を含む)・
    kernTables 列・kernTable 辞書・names 列の
    サブクラス上書きを _check_container_overrides で
    同じ境界に寄せた (詳細は同関数)。実測 (是正前) では
    全入口受理され、保存内容乖離か保存時未捕捉例外と
    なった。判定では対象のメソッド・記述子を呼ばない。
    判定・保存経路で呼ばれないメソッドの上書き、
    出自まで偽る差し替えは残FAILとする。
    """
    if isinstance(font, dict):
        return    # stub 辞書形は値 None が存在を表す既存境界
    tables = getattr(font, "tables", None)
    if not isinstance(tables, dict):
        return
    # stub tables 形 (TTFont でない形) は実体 None の既存
    # 境界だけを維持し、型判定は実 TTFont に限る。
    real_font = isinstance(font, TTFont)
    if real_font:
        from fontTools.ttLib.tables.DefaultTable import (
            DefaultTable)
    for tag, table in list(tables.items()):
        if table is None:
            if tag not in _TABLE_ENTITY_NONE_HANDLED:
                raise ModifyError(
                    TH070,
                    f"テーブル {tag} の実体が None で"
                    "構造として読めない")
            continue
        if not real_font or tag == "GlyphOrder":
            # GlyphOrder は疑似テーブルで保存時に無視される
            # 既存受理 (None のみ上記で止める)。
            continue
        if not isinstance(tag, str) or len(tag) != 4:
            raise ModifyError(
                TH070,
                f"テーブルタグ {tag!r} が4文字の文字列でなく"
                "構造として読めない")
        try:
            tag.encode("ascii")
        except UnicodeEncodeError:
            raise ModifyError(
                TH070,
                f"テーブルタグ {tag!r} が ASCII で表せず"
                "構造として読めない") from None
        # compiler112: compile 上書き/構築形と生保持形の
        # data の形まで判定する (prep/fpgm は compiler111
        # と同じ文面・境界で、ここでも止まる)。
        _check_table_compile(tag, table, DefaultTable)
        if tag in ("GSUB", "GPOS", "GDEF", "BASE", "JSTF",
                   "MATH", "STAT", "HVAR", "VVAR", "MVAR",
                   "TSIC", "ankr", "bsln", "cidg", "feat",
                   "gcid", "lcar", "mort", "morx", "opbd",
                   "prop"):
            # compiler123・124・125 系統A: 配下の内部部品の
            # compile・preWrite 等の上書き・構築形も TH070
            # とする。判定では対象のメソッド・記述子を
            # 呼ばず、lazy な reader 部品は実体化しない
            # (判定本体は _check_layout_table_internals)。
            _check_layout_table_internals(tag, table)
        if tag in ("avar", "COLR", "CPAL"):
            # compiler125 系統A: avar の segments 経路・
            # COLR・CPAL 配下の内部部品の compile・補助
            # メソッド上書き・構築形も TH070 とする。
            # 判定では対象のメソッド・記述子を呼ばない
            # (判定本体は _check_avar_colr_cpal_internals)。
            _check_avar_colr_cpal_internals(font, tag, table)
        if tag == "fvar":
            # compiler126 系統D: fvar 配下の内部部品の
            # compile・欄記述子・列/辞書上書き・構築形も
            # TH070 とする。判定では対象のメソッド・記述子を
            # 呼ばない (判定本体は _check_fvar_internals。
            # fvar がない avar は avar 側で同じ境界)。
            _check_fvar_internals(font, table)
        if tag == "cmap":
            # compiler117: cmap テーブル自体の補助メソッド・
            # tables/tableVersion 記述子の上書きも TH070 と
            # する。判定では対象を呼ばない (判定本体は
            # _check_cmap_table_aux)。
            _check_cmap_table_aux(font)
            # compiler115: cmap サブテーブルの compile・
            # 補助メソッド上書きも TH070 とする。判定では
            # 対象の compile 等を呼ばない (判定本体は
            # _check_cmap_subtable_compile)。
            _check_cmap_subtable_compile(font)
            # compiler126 系統A: tables 列・cmap 辞書
            # (uvsDict を含む) のサブクラス上書きも TH070
            # とする。判定では対象のメソッド・記述子を
            # 呼ばない (判定本体は
            # _check_container_overrides)。
            _check_container_overrides(font, tag, table)
        if tag == "kern":
            # compiler119: kern サブテーブルの compile
            # 上書き・構築形も TH070 とする。判定では対象の
            # compile を呼ばない (判定本体は
            # _check_kern_subtable_compile)。
            _check_kern_subtable_compile(font)
            # compiler126 系統A: kernTables 列・kernTable
            # 辞書のサブクラス上書きも TH070 とする。
            # 判定では対象のメソッド・記述子を呼ばない
            # (判定本体は _check_container_overrides)。
            _check_container_overrides(font, tag, table)
        if tag == "name":
            # compiler120: name レコードの toBytes 等の
            # 上書き・構築形も TH070 とする。判定では対象の
            # メソッド・記述子を呼ばない (判定本体は
            # _check_name_record_compile)。
            _check_name_record_compile(font)
            # compiler126 系統A: names 列のサブクラス
            # 上書きも TH070 とする。判定では対象の
            # メソッド・記述子を呼ばない (判定本体は
            # _check_container_overrides)。
            _check_container_overrides(font, tag, table)
        if tag == "glyf":
            # compiler113・114・121・122: グリフ実体と複合
            # コンポーネント・単純グリフ座標列の compile・
            # 補助メソッド上書き・構築形も TH070 とする。
            # loca 区間判定が compile
            # 長を測る前に判定し、対象の compile・補助
            # メソッド・記述子を呼ばない (判定本体は
            # _check_glyph_compile)。
            _check_glyph_compile(font)
        # compiler110: prep/fpgm/cvt は program/values の
        # 形まで判定する (生保持・compile 構築形・汎用
        # サブクラスはここで止まる)。
        if tag in ("prep", "fpgm"):
            _check_program_table(tag, table)
        elif tag == "cvt ":
            _check_cvt_table(table)


def _check_units_per_em(font: TTFont) -> int:
    """head.unitsPerEm の形・範囲の不正を TH070 で止める
    (compiler69)。

    ファイル経路 (open_input) は従来から unitsPerEm が
    16..16384 の範囲外なら TH070 としていたが、open_input を
    経ない直接 TTFont では検証が無かった。実測 (是正前):
    0・1・15・16385・65535 は make_plan・plan_bases・
    generate_payload・program_from_source・apply_modify を
    素通りし、範囲外のまま保存・出力された (安全側でない
    既存受理。仕様5.7.1.1節・5.7.6節の「範囲外は黙って
    2048 として処理せず TH070」違反)。True/False は 1/0
    として黙って出力された。65536 以上・負・float・文字列・
    None は計画を素通りし保存時またはソース変換時に未捕捉
    例外となり、属性欠落は make_plan 内で未捕捉
    AttributeError となった。unitsPerEm は他のテーブルから
    一意に定まらず修復できないため、構造として読めない
    入力として TH070 とする (仕様5.7.1節の loca 切断・
    glyf 切断、compiler62〜68 と同扱い。新規診断コード
    なし)。bool は整数として数えない (compiler68 の
    metrics 値と同じ境界)。判定は open_input・make_plan・
    apply_modify・plan_bases (generate_payload 経由)・
    program_from_source の全入口で行い、make_plan 後に
    壊された形や make_plan を経ない直接 apply_modify でも
    部分変更前に止める。head の参照は従来の make_plan・
    plan_bases・open_input でも行われており、新たな
    実体化は増えない。正常入力の生成バイトは不変である。
    """
    if "head" not in font:
        raise ModifyError(TH070, "必須テーブル head がない")
    missing = object()
    upem = getattr(font["head"], "unitsPerEm", missing)
    if upem is missing:
        raise ModifyError(
            TH070, "head.unitsPerEm がなく構造として読めない")
    if isinstance(upem, bool) or not isinstance(upem, int) \
            or not (16 <= upem <= 16384):
        raise ModifyError(
            TH070, f"unitsPerEm={upem!r} が範囲外 (16..16384)")
    return upem


def _check_head_fixed_fields(font: TTFont) -> None:
    """head 固定値欄 (magicNumber/glyphDataFormat) の不正を
    TH070 で止める (compiler70)。

    magicNumber は 0x5F0F3CF5、glyphDataFormat は 0 と
    OpenType 仕様で固定された欄である。実測 (是正前):
    magicNumber=0・0x5F0F3CF4、glyphDataFormat=1・-1・32767
    の直接 TTFont も、チェックサム整合した同内容のファイル
    も、open_input・make_plan・plan_bases・
    generate_payload・program_from_source・apply_modify を
    素通りし、不正値のまま保存・出力された (安全側でない
    既存受理。検証器に拒否される出力になる)。True は
    magicNumber=1・glyphDataFormat=1、False は
    glyphDataFormat=0 として黙って出力された。float・
    文字列・None・属性欠落は計画を素通りし保存時に未捕捉
    例外となった。

    magicNumber が固定値でない head は head テーブルとして
    検証できず他欄の解釈も信頼できない。glyphDataFormat
    が 0 でない形は未知のグリフデータ形式であり、glyf を
    現行形式として解釈する前提が成り立たない。いずれも
    宣言の修復 (compiler56〜59) とは異なり、固定値へ
    書き換えて継続する根拠が無いため、構造として読めない
    入力として TH070 とする (仕様5.7.1.4節、compiler62〜69
    と同扱い。新規診断コードなし)。bool は整数として
    数えない (compiler68・69 と同じ境界)。判定は
    open_input・make_plan・apply_modify・plan_bases
    (generate_payload 経由)・program_from_source の全入口で
    行い、make_plan 後に壊された形や make_plan を経ない
    直接 apply_modify でも部分変更前に止める。head の参照
    は compiler69 の unitsPerEm 検査でも行われており、
    新たな実体化は増えない。正常入力の生成バイトは
    不変である。
    """
    if "head" not in font:
        raise ModifyError(TH070, "必須テーブル head がない")
    head = font["head"]
    missing = object()
    for field, expected in (("magicNumber", 0x5F0F3CF5),
                            ("glyphDataFormat", 0)):
        value = getattr(head, field, missing)
        if value is missing:
            raise ModifyError(
                TH070, f"head.{field} がなく構造として読めない")
        if isinstance(value, bool) or not isinstance(value, int) \
                or value != expected:
            raise ModifyError(
                TH070,
                f"head.{field}={value!r} が不正 "
                f"({expected:#x} でなければならない)")


def _check_table_versions(font: TTFont) -> None:
    """head/maxp 版数欄 (tableVersion) の不正を TH070 で止める
    (compiler71)。

    本プロファイルが扱う glyf 輪郭フォントでは head 版数は
    Fixed 1.0、maxp 版数は 0x00010000 (Version 1.0) と
    OpenType 仕様で定まる (maxp 0.5 は CFF 輪郭用で、
    numGlyphs のみの短い形である。システムの glyf フォント
    1,844件でも全件この値だった)。実測 (是正前):
    head.tableVersion=0.0・0.5・2.0 の直接 TTFont も
    チェックサム整合した同内容のファイルも全入口を素通りし
    不正値のまま出力され、int 1・True は 1.0 として黙って
    出力され、文字列・None・属性欠落は計画を素通りし保存時
    に未捕捉例外となった。maxp.tableVersion=0x00005000 は
    直接 TTFont では全入口を素通りし短い maxp のまま出力
    され、ファイル経路では版数に応じた欄 (maxStorage 等)
    が無く modify_file・modify_source が未捕捉
    AttributeError となった。0・0x00020000・float・bool・
    文字列・None・属性欠落の直接 TTFont は素通りし保存時に
    黙って 0x00010000 へ書き換えられていた。

    版数はテーブルの欄構成と解釈を決める欄であり、固定値
    でない形は未知の版として他欄の解釈を信頼できない。
    maxp 0.5 は CFF 用の欄構成で glyf 輪郭の前提と両立
    しない。いずれも宣言の修復 (compiler56〜59) とは異なり
    固定値へ書き換えて継続する根拠が無いため、構造として
    読めない入力として TH070 とする (仕様5.7.1.4節、
    compiler62〜70 と同扱い。新規診断コードなし)。head は
    Fixed のため float 1.0 のみを受理し int・bool は整数
    として数えない (compiler68〜70 と同じ境界)。判定は
    open_input・make_plan・apply_modify・plan_bases
    (generate_payload 経由)・program_from_source の全入口で
    行い、make_plan 後に壊された形や make_plan を経ない
    直接 apply_modify でも部分変更前に止める。head の参照
    は compiler69・70 の検査でも、maxp の参照は従来の
    plan_bases・apply_modify でも行われており、新たな
    実体化は増えない (lazy 入力でも hmtx は実体化しない)。
    正常入力の生成バイトは不変である。
    """
    if "head" not in font:
        raise ModifyError(TH070, "必須テーブル head がない")
    if "maxp" not in font:
        raise ModifyError(TH070, "必須テーブル maxp がない")
    missing = object()
    # compiler180 (F7): 生 maxp 版数が 0x00010000 でない形は、
    # 実体化すると fontTools の展開 assert (版数0.5で欄構成が
    # 違い余分バイトで AssertionError) が未捕捉例外になるため、
    # 実体化前に生バイト列で止める (固定コーパス M08 実測)。
    _maxp_table, _maxp_raw = _table_state(font, "maxp")
    if _maxp_raw is not None and len(_maxp_raw) >= 4:
        _raw_maxp_version = struct.unpack(">I", _maxp_raw[:4])[0]
        if _raw_maxp_version != 0x00010000:
            raise ModifyError(
                TH070,
                f"maxp.tableVersion={_raw_maxp_version:#010x} が不正 "
                "(0x00010000 でなければならない)")
    head_version = getattr(font["head"], "tableVersion", missing)
    if head_version is missing:
        raise ModifyError(
            TH070, "head.tableVersion がなく構造として読めない")
    if not isinstance(head_version, float) or head_version != 1.0:
        raise ModifyError(
            TH070,
            f"head.tableVersion={head_version!r} が不正 "
            "(Fixed 1.0 でなければならない)")
    maxp_version = getattr(font["maxp"], "tableVersion", missing)
    if maxp_version is missing:
        raise ModifyError(
            TH070, "maxp.tableVersion がなく構造として読めない")
    if isinstance(maxp_version, bool) \
            or not isinstance(maxp_version, int) \
            or maxp_version != 0x00010000:
        raise ModifyError(
            TH070,
            f"maxp.tableVersion={maxp_version!r} が不正 "
            "(0x00010000 でなければならない)")


# head の他欄 (compiler69〜71 検査済みの unitsPerEm・
# magicNumber・glyphDataFormat・tableVersion 以外) の整数欄と
# その受理範囲。fontDirectionHint は OpenType 仕様の列挙値
# -2..2、indexToLocFormat は 0 (短形式) / 1 (長形式) のみ。
# created/modified は LONGDATETIME だが fontTools が展開時に
# 上位4バイトを捨てるため、直接 TTFont では uint32 範囲まで
# しか往復できず、それを超える形は黙って切り捨てられる。
_HEAD_INT_FIELDS = (
    ("checkSumAdjustment", 0, 0xFFFFFFFF),
    ("flags", 0, 65535),
    ("created", 0, 0xFFFFFFFF),
    ("modified", 0, 0xFFFFFFFF),
    ("xMin", -32768, 32767),
    ("yMin", -32768, 32767),
    ("xMax", -32768, 32767),
    ("yMax", -32768, 32767),
    ("macStyle", 0, 65535),
    ("lowestRecPPEM", 0, 65535),
    ("fontDirectionHint", -2, 2),
    ("indexToLocFormat", 0, 1),
)


def _check_head_other_fields(font: TTFont) -> None:
    """head 他欄の形・範囲の不正を TH070 で止める (compiler74)。

    対象は compiler69〜71 で検査済みの unitsPerEm・
    magicNumber・glyphDataFormat・tableVersion 以外の全欄
    (fontRevision・checkSumAdjustment・flags・created・
    modified・xMin・yMin・xMax・yMax・macStyle・
    lowestRecPPEM・fontDirectionHint・indexToLocFormat) と
    生 head 長である。実測 (是正前): 直接 TTFont で各欄を
    型範囲外・True・float・文字列・None・属性欠落にすると
    make_plan・plan_bases・generate_payload・
    program_from_source を素通りし、apply_modify の bbox
    修復段 (部分変更の後) や保存時に未捕捉
    TypeError/AttributeError/KeyError/struct.error となった。
    indexToLocFormat の 0/1 以外 (True・float・文字列含む)
    は計画段で未捕捉 TTLibError、None・False は 0 として
    黙って出力された。True は他欄でも 1 として、bbox 欄の
    範囲外・float・True の一部は compiler57 の実態修復に
    紛れて、checkSumAdjustment・modified
    (recalcTimestamp 時) は再計算・上書きで、created の
    uint32 超過は fontTools の上位バイト切り捨てで、
    fontRevision の int・True・Fixed で表せない float
    (1.1 等) は 1.0 化・量子化で、それぞれ黙って
    正規化されていた。チェックサム整合した生 head 長が
    固定長54Bでないファイル (切断・55B・60B 等) も
    open_input を素通りし未捕捉 struct.error/
    AssertionError となった。fontDirectionHint の列挙値
    -2..2 外 (5・-3 等) はファイル経路でも不正値のまま
    出力されていた。

    型として書けない形・属性欠落・列挙値外・固定長でない
    生 head は構造として読めない入力として TH070 とする
    (仕様5.7.1.4節、compiler62〜73 と同扱い。新規診断
    コードなし)。上書き・実態修復で結果が定まる欄
    (checkSumAdjustment・modified・bbox 欄) でも形の
    取り違えは compiler68〜73 と同じ境界で止める
    (計画・ソース変換の入口では再計算されず素通りする
    ため)。bool は整数として数えず、fontRevision は
    Fixed のため float のみを受理し、Fixed 16.16 で
    正確に表せる値 (1/65536 の倍数) 以外は量子化で値が
    変わるため止める。一方、型範囲内の宣言値そのものは
    従来どおり受理する: bbox が実態を包含しない宣言は
    compiler57 の実態修復、flags・macStyle の予約ビット、
    lowestRecPPEM=0、fontRevision の負値等の設計値は
    判定しない。生 head の末尾にゼロ2バイトが付いた56B形
    は fontTools が明示的に許容し従来も受理・54Bへ
    正規化されていたため維持し、created/modified の
    生値が 0 や uint32 超過の形も fontTools の展開時
    正規化 (unix 時刻扱い・上位バイト無視) を従来どおり
    受理する (直接 TTFont の uint32 超過だけを止める)。
    判定は open_input・make_plan・apply_modify・
    plan_bases (generate_payload 経由)・
    program_from_source の全入口で、head を実体化する
    unitsPerEm 等の検査や glyf を読む段より前に行い、
    make_plan 後に壊された形や make_plan を経ない直接
    apply_modify でも部分変更前に止める。未実体化の
    lazy 入力は生バイト列だけを見て head・hmtx を
    実体化しない (_table_state)。正常入力の生成バイトは
    不変である (システムの glyf フォント1,844件は全件
    head 長54B・fontDirectionHint=2・indexToLocFormat は
    0 が1,038件/1 が806件・他欄は型範囲内。created=0 が
    7件あるが展開時正規化で受理される)。
    """
    if "head" not in font:
        raise ModifyError(TH070, "必須テーブル head がない")
    table, raw = _table_state(font, "head")
    if raw is not None:
        if len(raw) == 56 and raw[54:] == b"\0\0":
            pass        # fontTools が許容する末尾ゼロ2バイト形
        elif len(raw) != 54:
            raise ModifyError(
                TH070,
                f"head テーブル長 {len(raw)}B が固定長54Bでなく"
                "構造として読めない")
        # 生欄は型範囲内として読める形のみ。列挙値だけを見る。
        direction_hint, loc_format = struct.unpack(
            ">hh", raw[48:52])
        if not (-2 <= direction_hint <= 2):
            raise ModifyError(
                TH070,
                f"head.fontDirectionHint={direction_hint} が不正 "
                "(-2..2 でなければならない)")
        if loc_format not in (0, 1):
            raise ModifyError(
                TH070,
                f"head.indexToLocFormat={loc_format} が不正 "
                "(0・1 のいずれかでなければならない)")
        return
    if table is None:
        try:
            table = font["head"]
        except Exception as e:
            raise ModifyError(
                TH070,
                f"head テーブルが読めず構造として読めない: {e}"
            ) from e
    missing = object()
    revision = getattr(table, "fontRevision", missing)
    if revision is missing:
        raise ModifyError(
            TH070, "head.fontRevision がなく構造として読めない")
    if not isinstance(revision, float) \
            or not math.isfinite(revision) \
            or not (-32768.0 <= revision
                    <= 32767.0 + 65535 / 65536) \
            or revision * 65536 != int(revision * 65536):
        raise ModifyError(
            TH070,
            f"head.fontRevision={revision!r} が不正 "
            "(Fixed 16.16 で正確に表せる float でなければ"
            "ならない)")
    for field, lo, hi in _HEAD_INT_FIELDS:
        value = getattr(table, field, missing)
        if value is missing:
            raise ModifyError(
                TH070, f"head.{field} がなく構造として読めない")
        if isinstance(value, bool) or not isinstance(value, int) \
                or not (lo <= value <= hi):
            raise ModifyError(
                TH070,
                f"head.{field}={value!r} が不正 "
                f"({lo}..{hi} の整数でなければならない)")


def _table_state_prefix(font: TTFont, tag: str, prefix_len: int):
    """(実体化済みテーブル|None, 生長|None, 生先頭バイト列)。

    _table_state と同じく lazy テーブルを展開しないが、生
    バイト列は先頭 prefix_len バイトだけを読む (loca・post
    のようなグリフ数に比例するテーブルを丸ごと複写しない
    ため)。実体化済みの場合は生長を None とする。
    """
    tables = getattr(font, "tables", {}) or {}
    if tables.get(tag) is not None:
        return tables[tag], None, b""
    reader = getattr(font, "reader", None)
    entry = getattr(reader, "tables", {}).get(tag) \
        if reader is not None else None
    if entry is None:
        return None, None, b""
    try:
        pos = reader.file.tell()
        try:
            reader.file.seek(entry.offset)
            prefix = reader.file.read(min(prefix_len, entry.length))
        finally:
            reader.file.seek(pos)
    except Exception:
        return None, None, b""
    if len(prefix) != min(prefix_len, entry.length):
        return None, None, b""
    return None, entry.length, prefix


def _glyf_raw_source(font: TTFont):
    """生 glyf の (長さ, 生バイト列|None, reader項目|None)。

    DefaultTable 等で生バイト列を持つ実体化済み glyf は
    その長さを使い、それ以外は reader の宣言長を正と
    する。実体化済み glyf でも reader が残っていれば宣言
    長で loca の両端を判定する (compiler81。glyf 実体化の
    有無で結果が変わる形を止めるため)。reader も生バイト
    列も無い構築形 (stub・一から組んだ TTFont) では生長さ
    を証明できないため (None, None, None) とし、loca 値の
    形・単調性・先頭に加え、宣言区間が実体化済み glyf
    グリフの compile 長以上であることを判定する
    (compiler83。証明できない形は残FAIL)。
    """
    tables = getattr(font, "tables", None)
    glyf_table = tables.get("glyf") \
        if isinstance(tables, dict) else None
    if glyf_table is None and isinstance(font, dict):
        glyf_table = font.get("glyf")
    if glyf_table is not None:
        data = getattr(glyf_table, "__dict__", {}).get("data")
        if isinstance(data, (bytes, bytearray)):
            return len(data), data, None
    reader = getattr(font, "reader", None)
    entry = getattr(reader, "tables", {}).get("glyf") \
        if reader is not None else None
    if entry is not None:
        length = getattr(entry, "length", None)
        if isinstance(length, int) and length >= 0:
            return length, None, entry
    return None, None, None


def _glyf_range_nonzero(font: TTFont, source, start: int,
                        end: int):
    """生 glyf の [start, end) に非ゼロバイトがあるか。

    読めなければ None。lazy テーブルは実体化せず reader
    から範囲だけを読む (大きな範囲でも非ゼロが見つかれば
    そこで止める)。
    """
    _length, data, entry = source
    if data is not None:
        return any(data[start:end])
    reader = getattr(font, "reader", None)
    if entry is None or reader is None:
        return None
    try:
        pos = reader.file.tell()
        try:
            reader.file.seek(entry.offset + start)
            remaining = end - start
            while remaining > 0:
                chunk = reader.file.read(min(remaining, 65536))
                if not chunk:
                    return None
                if any(chunk):
                    return True
                remaining -= len(chunk)
            return False
        finally:
            reader.file.seek(pos)
    except Exception:
        return None


# compiler82: loca 区間の中間ずれ判定は全グリフの生データ
# 消費長を数えるため、CJK 全量では1回約0.4〜0.8秒かかる
# (Sazanami 13,584グリフ実測)。判定結果は生 glyf バイト列と
# loca 値列だけで決まるため、内容アドレス (長さ + SHA-256 +
# 値列) を鍵に成功だけをキャッシュし、同一入力への繰返し
# 検査 (open_input・make_plan・apply_modify 等) では再走査
# しない。内容が変われば鍵が変わるため陳腐化はない。上限
# 4件の FIFO で、大きな入力を保持しない (値は True のみ)。
_LOCA_INTERVAL_CACHE: dict[tuple[int, str, tuple], bool] = {}
# 単純グリフのフラグ -> 座標デルタ合計バイト数 (x + y)。
_FLAG_COORD_LEN_TABLE = bytes(
    (1 if i & 0x02 else 0 if i & 0x10 else 2)
    + (1 if i & 0x04 else 0 if i & 0x20 else 2)
    for i in range(256))
# compiler133 系統C (性能、結果不変): フラグ repeat 展開で
# bytes((flag,)) を毎回作らないための1バイト列の保持。
_SINGLE_BYTES = tuple(bytes((i,)) for i in range(256))
# compiler133 系統C: loca 等の件数依存書式の Struct 保持
# (書式文字列の生成・解析を入口ごとに繰り返さない)。
_PACKED_STRUCTS: dict[str, struct.Struct] = {}


def _packed_struct(fmt: str) -> struct.Struct:
    cached = _PACKED_STRUCTS.get(fmt)
    if cached is None:
        if len(_PACKED_STRUCTS) >= 1024:
            _PACKED_STRUCTS.clear()
        cached = struct.Struct(fmt)
        _PACKED_STRUCTS[fmt] = cached
    return cached


def _glyf_raw_bytes(font: TTFont, source):
    """生 glyf バイト列全体 (読めなければ None)。

    lazy テーブルは実体化せず reader から読む。実体化済み
    glyf でも reader が残っていれば宣言長分の生バイト列を
    読む (_glyf_raw_source と同じ境界。実体化状態で結果が
    変わる形を止めるため)。
    """
    length, data, entry = source
    if data is not None:
        # compiler132 系統C: bytes は不変のため複製しない
        # (bytearray は従来どおり複製して読み取り中の変化を断つ)。
        return data if type(data) is bytes else bytes(data)
    reader = getattr(font, "reader", None)
    if entry is None or reader is None:
        return None
    try:
        pos = reader.file.tell()
        try:
            reader.file.seek(entry.offset)
            raw = reader.file.read(length)
        finally:
            reader.file.seek(pos)
    except Exception:
        return None
    return raw if len(raw) == length else None


def _check_loca_intervals(font: TTFont, values, source,
                          label: str) -> None:
    """loca 区間の中間ずれを TH070 で止める (compiler82)。

    compiler81 は loca 値の形・単調性・両端整合を閉じたが、
    区間の中間ずれ (単調性・両端は正しいがグリフ境界が
    データ内部と食い違う形) は残FAILだった。実測 (是正前):
    実態3グリフ (loca=[0,40,66,92]) で中間値を隣接値へ
    寄せた [0,66,66,92]・[0,40,40,92] は modify_file を
    素通りし中間グリフ H が空化して黙って出力され
    (cmap は空グリフを指したまま)、中間値-4
    ([0,36,66,92]・[0,40,62,92]) は未捕捉 struct.error、
    +4 は輪郭数0走査の TH070 だけが止めていた。直接
    TTFont の loca.locations 中間ずれも glyf 未実体化では
    グリフ空化のまま出力され、glyf 実体化済みでは保存時
    に黙って正規化されて実体化状態で結果が変わっていた。
    候補のうち実体化済み post の numGlyphs 欄不整合は
    大きい側が名前・輪郭を保ったまま正規化され小さい側は
    既存 TH070、Unicode cmap を持たない形は modify_file
    では正しく保持され modify_source の未捕捉例外のみで
    あったため、グリフ自体が黙って消える本クラスを最も
    安全側でないと判断した。

    判定は、各 loca 区間が空・全ゼロパディングであるか、
    区間先頭からグリフデータ (単純: ヘッダ・endPts・
    instructionLength・命令列・フラグ列・座標列、輪郭数0:
    ヘッダ・instructionLength・命令列、複合: ヘッダ・
    コンポーネント列・任意の命令列) が厳密に読めて消費長
    が区間内に収まり、残りがゼロパディングのみである
    ことである。instructionLength は仕様どおり uint16 と
    して数える (32,768以上も既存受理のまま)。空グリフ・
    グリフ間ゼロパディング (長さ不問)・長形式の奇数
    オフセットは既存受理として維持する。区間が偶然その
    まま有効な別グリフとして読める形は実在グリフと区別
    できず残FAILとする。輪郭数-2以下は compiler84 で
    TH070 とする (下記 _check_num_glyphs 参照。-2 は
    var複合で可変フォントの構造、-3以下は未定義であり、
    どちらも本プロファイルの対象外である)。生 glyf が読め
    ない構築形では本判定を行わず残FAILとする (compiler81
    の末尾整合と同じ境界)。未実体化の lazy 入力は loca・
    glyf を実体化せず生バイト列だけを見る。正常入力の
    生成バイトは不変である (システムの glyf フォント
    1,844件・1,830,636グリフは全件本判定を通り、余りは
    ゼロ0〜3Bのみであった)。
    """
    glyf = _glyf_raw_bytes(font, source)
    if glyf is None:
        raise ModifyError(
            TH070,
            "glyf テーブルが読めず loca 区間整合を証明できず"
            "構造として読めない")
    key = (len(glyf), hashlib.sha256(glyf).hexdigest(),
           tuple(values))
    if key in _LOCA_INTERVAL_CACHE:
        return
    # compiler133 系統C (性能、結果不変): 区間スライスの複製と
    # グリフごとの fail 関数生成をやめ、glyf への絶対位置で
    # 読む。判定・文面・優先順は従来どおりである。
    def fail(gid, start, end, reason):
        raise ModifyError(
            TH070,
            f"gid={gid} の {label} 区間 [{start}, {end}) が "
            f"glyf データと一致せず構造として読めない "
            f"({reason})")

    coord_len_table = _FLAG_COORD_LEN_TABLE
    for gid in range(len(values) - 1):
        start, end = values[gid], values[gid + 1]
        length = end - start
        if length == 0:
            continue
        if length < 10:
            if any(glyf[start:end]):
                fail(gid, start, end,
                     f"ヘッダ長未満の非ゼロデータ {length}B")
            continue
        n_contours = (glyf[start] << 8) | glyf[start + 1]
        if 0 < n_contours < 32768:
            pos = start + 10 + 2 * n_contours
            if pos + 2 > end:
                fail(gid, start, end,
                     "endPts・instructionLength が切断")
            n_points = ((glyf[pos - 2] << 8)
                        | glyf[pos - 1]) + 1
            pos += 2 + ((glyf[pos] << 8) | glyf[pos + 1])
            if pos > end:
                fail(gid, start, end, "命令列が切断")
            # compiler133 系統C: フラグ列を展開せず座標列長を
            # 蓄積する (展開後の translate+sum と同値)。
            remaining = n_points
            coord_len = 0
            while remaining > 0:
                if pos >= end:
                    fail(gid, start, end, "フラグ列が切断")
                flag = glyf[pos]
                pos += 1
                if flag & 0x08:    # flagRepeat
                    if pos >= end:
                        fail(gid, start, end, "フラグ列が切断")
                    repeat = glyf[pos] + 1
                    pos += 1
                    coord_len += coord_len_table[flag] * repeat
                    remaining -= repeat
                else:
                    coord_len += coord_len_table[flag]
                    remaining -= 1
            if remaining != 0:
                fail(gid, start, end,
                     f"フラグが点数 {n_points} を超過")
            pos += coord_len
            if pos > end:
                fail(gid, start, end, "座標列が切断")
        elif n_contours == 0:
            if length < 12:
                if any(glyf[start:end]):
                    fail(gid, start, end,
                         "輪郭数0グリフに instructionLength がない")
                continue
            pos = start + 12 + ((glyf[start + 10] << 8)
                                | glyf[start + 11])
            if pos > end:
                fail(gid, start, end,
                     "輪郭数0グリフの命令列が切断")
        elif n_contours == 65535:    # 輪郭数 -1 (複合)
            pos = start + 10
            have_instructions = False
            while True:
                if pos + 4 > end:
                    fail(gid, start, end, "コンポーネント列が切断")
                flags = (glyf[pos] << 8) | glyf[pos + 1]
                pos += 4
                pos += 4 if flags & 0x0001 else 2
                if flags & 0x0008:        # WE_HAVE_A_SCALE
                    pos += 2
                elif flags & 0x0040:      # WE_HAVE_AN_X_AND_Y_SCALE
                    pos += 4
                elif flags & 0x0080:      # WE_HAVE_A_TWO_BY_TWO
                    pos += 8
                if pos > end:
                    fail(gid, start, end, "コンポーネント列が切断")
                have_instructions = have_instructions or bool(
                    flags & 0x0100)       # WE_HAVE_INSTRUCTIONS
                if not flags & 0x0020:    # MORE_COMPONENTS
                    break
            if have_instructions:
                if pos + 2 > end:
                    fail(gid, start, end, "複合グリフの命令列が切断")
                pos += 2 + ((glyf[pos] << 8) | glyf[pos + 1])
                if pos > end:
                    fail(gid, start, end, "複合グリフの命令列が切断")
        else:
            # compiler84: 輪郭数-2以下 (-2 var複合・-3以下
            # 未定義) は対象外構造として TH070 とする。
            fail(gid, start, end,
                 f"輪郭数 {n_contours - 65536} が -2以下 "
                 "(var複合・未定義) で対象外")
        if pos < end and any(glyf[pos:end]):
            fail(gid, start, end,
                 f"グリフデータの後に非ゼロバイト "
                 f"{end - pos}B が残り、隣接グリフの"
                 "データが区間へ混入している")
    if len(_LOCA_INTERVAL_CACHE) >= 4:
        _LOCA_INTERVAL_CACHE.pop(
            next(iter(_LOCA_INTERVAL_CACHE)))
    _LOCA_INTERVAL_CACHE[key] = True


def _constructed_glyph_lengths(font: TTFont, num_glyphs: int):
    """構築形 glyf グリフの compile 長列 (証明できなければ
    None) (compiler83)。

    生 glyf バイト列が読めない構築形 (reader の無い直接
    TTFont、テーブルを写した TTFont 等) でも、実体化済み
    glyf の glyphs 辞書とグリフ順が証明できれば、各グリフ
    の compile 長 (recalcBBoxes=False。未展開グリフは生
    データそのもの、展開済みは座標・コンポーネントから
    再構成した長さ) が定まる。loca 区間はこの長さ以上で
    なければならない (超える分はグリフ間ゼロパディング
    として正当であり、展開済み実フォントでは元の4B整列
    等で区間が compile 長より長い形が通常である)。
    グリフ順が証明できない形、順のグリフが辞書に無い形、
    compile できないグリフ (var複合の軸不足等) は証明
    できないため None とし残FAILとする (順・欠落自体は
    _check_num_glyphs・_check_glyph_order の担当)。
    """
    tables = getattr(font, "tables", None)
    glyf_table = tables.get("glyf") \
        if isinstance(tables, dict) else None
    if glyf_table is None and isinstance(font, dict):
        glyf_table = font.get("glyf")
    glyphs = getattr(glyf_table, "glyphs", None)
    if not isinstance(glyphs, dict):
        return None
    order = getattr(font, "glyphOrder", None)
    if order is None:
        order = getattr(glyf_table, "glyphOrder", None)
    if not isinstance(order, (list, tuple)) \
            or len(order) != num_glyphs \
            or any(not isinstance(name, str) for name in order) \
            or any(name not in glyphs for name in order):
        return None
    lengths = []
    for name in order:
        compile_glyph = getattr(glyphs[name], "compile", None)
        if not callable(compile_glyph):
            return None
        try:
            data = compile_glyph(glyf_table, False)
        except Exception:
            return None
        if not isinstance(data, (bytes, bytearray)):
            return None
        lengths.append(len(data))
    return lengths


def _constructed_loca_locations(font: TTFont, num_glyphs: int):
    """構築形で保存時に書かれる loca 値列 (証明できなければ
    None) (compiler83)。

    compile 長列に glyf.padding の規則 (fontTools の glyf
    compile と同じ: padding 2・4 は各グリフをその倍数へ、
    padding 1 は短形式に収まる場合だけ奇数長グリフへ1B、
    padding 0 は無し) を適用した累積値である。apply_modify
    の適用後同期に使う。padding が 0・1・2・4 でない形は
    保存時の値が定まらないため None とする。
    """
    lengths = _constructed_glyph_lengths(font, num_glyphs)
    if lengths is None:
        return None
    tables = getattr(font, "tables", None)
    glyf_table = tables.get("glyf") \
        if isinstance(tables, dict) else None
    if glyf_table is None and isinstance(font, dict):
        glyf_table = font.get("glyf")
    padding = getattr(glyf_table, "padding", 1)
    if isinstance(padding, bool) or padding not in (0, 1, 2, 4):
        return None
    if padding > 1:
        lengths = [length + (-length % padding)
                   for length in lengths]
    elif padding == 1:
        odd = sum(1 for length in lengths if length % 2)
        total = sum(lengths)
        if total < 0x20000 and total + odd < 0x20000:
            lengths = [length + (length % 2)
                       for length in lengths]
    locations = [0]
    for length in lengths:
        locations.append(locations[-1] + length)
    return locations


def _check_loca_values_slow(values, loc_format: int,
                            label: str) -> None:
    """loca 値の従来ループ判定 (compiler132 で分離)。

    一括判定 (_check_loca_values) が外れた形だけがここへ来て、
    先頭の文面・優先順は従来どおりである。
    """
    for i, value in enumerate(values):
        if isinstance(value, bool) or not isinstance(value, int):
            raise ModifyError(
                TH070,
                f"{label}[{i}]={value!r} が整数でなく"
                "構造として読めない")
        if loc_format == 0:
            if value < 0 or value > 131070 or value % 2:
                raise ModifyError(
                    TH070,
                    f"{label}[{i}]={value} が短形式 loca で"
                    "書けず (偶数・0..131070) 構造として"
                    "読めない")
        elif value < 0 or value > 0xFFFFFFFF:
            raise ModifyError(
                TH070,
                f"{label}[{i}]={value} が長形式 loca で"
                "書けず (0..4294967295) 構造として読めない")
    for gid in range(len(values) - 1):
        if values[gid + 1] < values[gid]:
            raise ModifyError(
                TH070,
                f"gid={gid} の loca 範囲 "
                f"[{values[gid]}, {values[gid + 1]}) が逆転し"
                "構造として読めない")


def _check_loca_values(font: TTFont, values, loc_format: int,
                       label: str) -> None:
    """loca の値自体の構造不正を TH070 で止める (compiler81)。

    判定は、値が宣言形式で書ける整数であること (短形式は
    偶数・131070以下、長形式は uint32。bool・float・文字列
    は数えない)、単調非減少であること、生 glyf 長が読める
    場合は loca 区間列が glyf の非ゼロバイト全体を覆う
    こと (末尾が glyf 長を超えず、先頭より前・末尾より後
    はゼロパディングのみ。Sazanami Gothic は glyf 末尾に
    ゼロ4Bを持つ実在形) である。空グリフ (隣接値が等しい
    形)・グリフ間のパディング (区間がグリフデータより
    長い形)・長形式の奇数オフセット (システムフォントに
    実在) は既存受理として維持する。compiler82 で、区間の
    中間ずれ (単調性・両端は正しいがグリフ境界がデータ
    内部と食い違う形) も同じ判定に含めた
    (_check_loca_intervals。各区間のグリフデータ消費長が
    区間内に収まり残りがゼロパディングのみであること)。
    輪郭数-2以下は compiler84 で TH070 とする
    (_check_num_glyphs 参照)。

    compiler83 で、生 glyf が読めない構築形の中間ずれ・
    末尾整合も同じ判定に含めた。実測 (是正前): 実態
    3グリフ (loca=[0,40,66,92]) の直接 TTFont から
    reader を外す・テーブルを新しい TTFont へ写すと、
    中間ずれ [0,66,66,92]・[0,40,40,92]・中間値±4・
    末尾切断 [0,40,66,66] は全入口を素通りし、保存時に
    loca が実態へ黙って正規化された (reader が残る形では
    compiler81・82 が TH070 とするため、reader の有無で
    結果が変わっていた)。構築形では実体化済み glyf
    グリフの compile 長が定まるため
    (_constructed_glyph_lengths)、宣言区間が compile 長
    より短い形 (グリフデータが区間へ収まらない中間ずれ・
    末尾切断) を TH070 とする。区間が compile 長より
    長い形はグリフ間ゼロパディングとして正当であり
    既存受理のままである (展開済み実フォントでは元の
    4B整列等で区間が compile 長より長い形が通常であり、
    システムフォント標本32件・51,011グリフを展開済み
    構築形にして区間不足は無かった。末尾過長・輪郭数0
    ヘッダ相当区間・padding 設定と異なるパディング配分
    もこの範囲で受理する)。パディング配分の範囲内で
    境界をずらした形は正当なパディング配分と区別できず
    残FAILとする。グリフ順・compile 長が証明できない
    構築形 (stub・順未導出・compile 不能グリフ) も
    残FAILとする。apply_modify は構築形に限り適用後に
    loca を保存時の実態へ同期するため、適用後の再計画・
    再適用の既存受理は保たれる (保存バイトは不変)。
    """
    # compiler132 系統C: 全値が正確な int で範囲内・単調非減少
    # (短形式は偶数) の通常形は一括判定 (C ループ) で済ませる。
    # 1つでも外れれば下の従来ループが先頭の文面・優先順を
    # そのまま作る。
    values_ok = False
    if type(values) in (list, tuple) and values \
            and set(map(type, values)) == {int}:
        # compiler133 系統C: 単調非減少なら最小・最大は両端で
        # 定まるため、sorted 複製と min/max 走査を省く。
        monotonic = all(map(_le, values, values[1:]))
        if loc_format == 0:
            values_ok = monotonic and values[0] >= 0 \
                and values[-1] <= 131070 \
                and not max(map((1).__and__, values))
        else:
            values_ok = monotonic and values[0] >= 0 \
                and values[-1] <= 0xFFFFFFFF
    if not values_ok:
        _check_loca_values_slow(values, loc_format, label)
    source = _glyf_raw_source(font)
    glyf_len = source[0]
    if glyf_len is None:
        if values[0] != 0:
            raise ModifyError(
                TH070,
                f"{label}[0]={values[0]} が0でなく glyf 先頭"
                f"{values[0]}B がどのグリフにも属さず黙って"
                "捨てられるため構造として読めない")
        # compiler83: 構築形では実体化済み glyf グリフの
        # compile 長が定まるため、宣言区間がそれより短い
        # 中間ずれ・末尾切断も判定する (区間が長い形は
        # ゼロパディングとして受理。証明できない形は
        # 残FAIL)。
        lengths = _constructed_glyph_lengths(
            font, len(values) - 1)
        if lengths is not None:
            order = getattr(font, "glyphOrder", None)
            if order is None:
                tables = getattr(font, "tables", None)
                glyf_table = tables.get("glyf") \
                    if isinstance(tables, dict) else None
                if glyf_table is None and isinstance(font, dict):
                    glyf_table = font.get("glyf")
                order = getattr(glyf_table, "glyphOrder", [])
            for gid, length in enumerate(lengths):
                interval = values[gid + 1] - values[gid]
                if interval < length:
                    raise ModifyError(
                        TH070,
                        f"gid={gid} の {label} 区間 "
                        f"[{values[gid]}, {values[gid + 1]}) "
                        f"({interval}B) が構築形 glyf グリフ "
                        f"{order[gid]!r} の compile 長 "
                        f"{length}B より短くグリフデータが"
                        "区間へ収まらず中間ずれ・末尾整合が"
                        "取れず構造として読めない")
        return
    if values[-1] > glyf_len:
        raise ModifyError(
            TH070,
            f"{label} 末尾 {values[-1]} が glyf テーブル長 "
            f"{glyf_len} を超え末尾整合が取れず"
            "構造として読めない")
    if values[0] > 0:
        leading = _glyf_range_nonzero(font, source, 0,
                                      values[0])
        if leading is None:
            raise ModifyError(
                TH070,
                "glyf 先頭が読めず loca 先頭整合を証明できず"
                "構造として読めない")
        if leading:
            raise ModifyError(
                TH070,
                f"{label}[0]={values[0]} が0でなく glyf 先頭"
                f"{values[0]}B の非ゼロデータがどのグリフにも"
                "属さず黙って捨てられるため構造として読めない")
    if values[-1] < glyf_len:
        tail = _glyf_range_nonzero(font, source, values[-1],
                                   glyf_len)
        if tail is None:
            raise ModifyError(
                TH070,
                "glyf 末尾が読めず loca 末尾整合を証明できず"
                "構造として読めない")
        if tail:
            raise ModifyError(
                TH070,
                f"{label} 末尾 {values[-1]} が glyf テーブル長 "
                f"{glyf_len} より短く、末尾の非ゼロ glyf "
                f"データ {glyf_len - values[-1]}B がどの"
                "グリフにも属さず黙って捨てられるため"
                "末尾整合が取れず構造として読めない")
    # compiler82: 区間の中間ずれ (境界がグリフデータ内部と
    # 食い違う形) も全入口共通に止める。
    _check_loca_intervals(font, values, source, label)


def _check_num_glyphs(font: TTFont) -> None:
    """maxp.numGlyphs とグリフ実態の不整合を TH070 で止める
    (compiler75)。

    候補3クラス (post 形式別内容の切断・numGlyphs とグリフ
    実態の不整合・indexToLocFormat と loca 実態の不整合) を
    実測して選んだ。post 切断は未捕捉例外とグリフ名の黙った
    glyphNNNNN 化、indexToLocFormat 反転は大半が既存 TH070
    か未捕捉例外で止まっていたのに対し、numGlyphs の不整合
    はグリフ自体の黙った消失と壊れた出力に至っていたため
    最も安全側でないと判断した。実測 (是正前): 実態3グリフ
    の合成フォントで生 maxp.numGlyphs=2 のファイルは
    modify_file を素通りし、グリフ A が出力から消え cmap の
    U+0041 は存在しない glyph00002 を指したまま生成された
    (numGlyphs=1 でも numberOfHMetrics を合わせれば同様に
    H・A が消えた)。numGlyphs=0 のファイルは open_input を
    素通りし modify_file・modify_source が未捕捉 TTLibError、
    直接 TTFont の 0・実態超過 (4・99)・float・文字列・
    None・属性欠落は全入口で未捕捉 ValueError/KeyError/
    TypeError/AttributeError、-1 は壊れた出力 (読取時に
    ValueError) となった。直接 TTFont で numGlyphs=1・2・
    True は計画入口を素通りし、結果は glyphOrder が
    キャッシュ済みかどうかで変わった (未キャッシュでは
    グリフ順が切り捨てられてグリフが消え、キャッシュ済み
    では保存時に実態へ黙って修復された)。setGlyphOrder で
    グリフ順を切り捨てた形・font.glyphOrder を直接切り
    捨てた形も同様にグリフ消失・未捕捉例外となった。
    post 形式2.0 の numGlyphs 欄が maxp と食い違う形
    (0・1・2・4・99) は未捕捉例外かグリフ名の黙った
    glyphNNNNN 化となり、形式4.0 の長さが 32+2*numGlyphs
    でない形 (切断・奇数長・過長) も未捕捉例外か黙った
    改名・余分バイトの黙った破棄となった。loca 長が
    indexToLocFormat の定める 1件の大きさ×(numGlyphs+1)
    でない形 (過長) は未捕捉 TTLibError、実体化済み
    loca.locations の切断・属性欠落は未捕捉 KeyError/
    AttributeError、過長は黙って正規化された。glyf 実体化
    済みでグリフが辞書から欠けた形も未捕捉 KeyError で
    あった。

    グリフ数は他の全テーブルの解釈の前提であり、宣言と
    実態のどちらへ寄せてもグリフ・グリフ名が黙って消える
    か化けるため、修復せず構造として読めない入力として
    TH070 とする (仕様5.7.1.4節、compiler62〜74 と同扱い。
    新規診断コードなし)。判定する整合は、numGlyphs の形
    (1..65535 の整数。.notdef を欠く 0 は不正。bool は
    数えない)、loca 長・loca.locations 件数が
    indexToLocFormat と numGlyphs から定まる件数と一致
    すること、生 post 形式2.0 の numGlyphs 欄と形式4.0 の
    長さが numGlyphs と一致すること (形式2.0 で欄自体が
    切断された形を含む)、キャッシュ済み glyphOrder の
    件数と実体化済み glyf 辞書の欠落が無いことである。
    保存時に再計算されて結果が定まる形 (glyphOrder
    キャッシュ済みでの numGlyphs ずれ、glyf 展開後の
    loca.locations ずれ) でも、キャッシュ状態で結果が
    変わる形は compiler68〜74 と同じ境界で止める。一方、
    グリフ順に無い余分な glyf 辞書項目は当時保存時に無視
    されるため対象外としたが、compiler93 で黙って落ちる
    グリフ実体の消失として TH070 に含めた
    (metrics の余分項目は compiler95 で TH070 に含めた)、
    post 形式1.0・3.0 の余分バイト、post 形式2.0 の
    名前索引列・追加名の切断は対象外として残FAILに残す。
    実体化済み post は numGlyphs 欄を保持しないため、
    その形での欄不整合は
    証明できず残FAILとする (生バイト列が読める形では
    判定する。compiler89 で reader 残存形は直接 Payload
    経路でも _check_post_raw_reader が判定するようになった。
    reader が無い構築形は残FAILのまま)。判定は open_input・make_plan・
    apply_modify・plan_bases (generate_payload 経由)・
    program_from_source の全入口で、glyphOrder を導出する
    metrics 検査や glyf を読む段より前に行い、make_plan
    後に壊された形や make_plan を経ない直接 apply_modify
    でも部分変更前に止める。未実体化の lazy 入力は生
    テーブルの長さと先頭だけを見て head・maxp・loca・
    post・hmtx を実体化しない。正常入力の生成バイトは
    不変である (システムの glyf フォント1,844件は全件
    loca 長が宣言形式×(numGlyphs+1) と一致し末尾が glyf
    長と一致、post 形式2.0 の1,843件は numGlyphs 欄が
    maxp と一致、形式3.0 の1件は長さ32B)。

    compiler81 で、loca の値自体も同じ判定に含めた
    (_check_loca_values)。実測 (是正前): 生 loca の末尾
    切断 (末尾が glyf 長未満) は末尾グリフが空化して
    黙って出力されるか切断位置により未捕捉 struct.error、
    先頭が0でない形・全ゼロ・全末尾値は先頭・全グリフが
    空化して黙って出力され、逆転・glyf 範囲超過は
    open_input の生走査だけが TH070 としていた。直接
    TTFont の loca.locations 逆転・範囲外・負・文字列・
    None・bool・短形式の奇数は glyf 未実体化で未捕捉
    例外、float・数値文字列は黙って変換され、glyf
    実体化済みでは逆転・文字列・範囲外が保存時に黙って
    正規化されていた (実体化状態で結果が変わる)。判定は
    値が宣言形式で書ける整数であること、単調非減少で
    あること、生 glyf 長が読める場合は loca 区間列が
    glyf の非ゼロバイト全体を覆うこと (末尾が glyf 長を
    超えず、先頭より前・末尾より後はゼロパディングのみ)
    である。空グリフ・グリフ間パディング・長形式の奇数
    オフセット・glyf 両端のゼロパディングは既存受理と
    して維持する (システムの glyf フォント1,844件は全件
    先頭0・単調・末尾が glyf 長と一致し、長形式806件中
    17件に奇数オフセットが実在した。Sazanami Gothic は
    末尾が glyf 長より4B短く残りはゼロ4Bの実在形で、
    末尾完全一致を要求すると誤拒否になる)。compiler82
    で区間の中間ずれ (単調性・両端は正しいがグリフ境界が
    データ内部と食い違う形) も同じ判定に含めた
    (_check_loca_intervals。各区間のグリフデータ消費長が
    区間内に収まり残りがゼロパディングのみであること。
    実測 (是正前) は同関数の docstring 参照。システムの
    glyf フォント1,844件・1,830,636グリフは全件本判定を
    通り余りはゼロ0〜3Bのみ)。compiler83 で生 glyf が
    読めない構築形の中間ずれ・末尾整合も同じ判定に
    含めた (宣言区間が実体化済み glyf グリフの compile
    長以上であること。実測は _check_loca_values の
    docstring 参照)。グリフ順・
    compile 長が証明できない構築形、区間が偶然有効な
    別グリフとして読める形は証明できず残FAILとする。
    未実体化の lazy 入力は loca・glyf を実体化せず生
    バイト列だけを見る。正常入力の生成バイトは不変で
    ある。

    compiler84 で、輪郭数-2以下のグリフも同じ判定に
    含めた。候補の実体化済み post の numGlyphs 欄
    不整合は、形式2.0 の大きい側・形式4.0 の長さ違いが
    実体化で情報自体が失われ正常形と区別できず (小さい
    側の形式2.0 は既存 TH070)、安全側でない受理として
    閉じられないため、同じ残FAILの輪郭数-2以下を選んだ。
    実測 (是正前): 生 glyf の H ヘッダ輪郭数を -2・-3・
    -4・-32768 にしたファイルは open_input を素通りし
    modify_file・直接 make_plan・program_from_source が
    未捕捉 IndexError/struct.error となった。正規の
    var複合 (輪郭数-2、軸数0の部品2件で区間ちょうど) も
    modify_file は保持したが modify_source は未捕捉
    NotImplementedError であった。直接 TTFont で展開済み
    グリフの numberOfContours を -2・-3 にした形と
    属性だけ書き換えた形は make_plan・plan_bases・
    generate_payload を素通りし、保存時に未捕捉
    AttributeError か輪郭数-3 のままの不正出力となった。
    輪郭数-2 は var複合で可変フォントの構造であり
    (fvar・バリエーションテーブルは対象外として既に
    TH070)、-3以下は未定義であるため、消費長を証明
    して保持するのではなく対象外構造として既存コード
    TH070 (新規診断なし) で全入口 (open_input・
    make_plan・apply_modify・plan_bases・
    generate_payload・program_from_source) 共通に、
    部分変更前に止める。判定は生 glyf 区間ヘッダ
    (_check_loca_intervals) と、実体化済み glyf で
    グリフ順が証明できる範囲のグリフ実体
    (numberOfContours 属性・未展開 data 先頭のどちらか
    が -2以下) である。空グリフ・輪郭数0・単純・複合
    (-1)・lazy 正常入力は既存受理のまま、正常入力の
    生成バイトは不変である (グリフ順に無い余分な辞書
    項目は compiler93 で TH070)。グリフ順が証明できない
    実体化済み形の輪郭数は残FAILとする。
    """
    for tag in ("head", "maxp", "loca"):
        if tag not in font:
            raise ModifyError(TH070, f"必須テーブル {tag} がない")
    missing = object()

    def materialize(tag):
        try:
            return font[tag]
        except Exception as e:
            raise ModifyError(
                TH070,
                f"{tag} テーブルが読めず構造として読めない: {e}"
            ) from e

    # numGlyphs の形と値。
    maxp_table, maxp_len, maxp_raw = _table_state_prefix(
        font, "maxp", 6)
    if maxp_len is not None:
        if maxp_len < 6:
            raise ModifyError(
                TH070,
                f"maxp テーブル長 {maxp_len}B が短すぎて"
                "numGlyphs が読めず構造として読めない")
        num_glyphs = struct.unpack(">H", maxp_raw[4:6])[0]
    else:
        if maxp_table is None:
            maxp_table = materialize("maxp")
        value = getattr(maxp_table, "numGlyphs", missing)
        if value is missing:
            raise ModifyError(
                TH070, "maxp.numGlyphs がなく構造として読めない")
        if isinstance(value, bool) or not isinstance(value, int) \
                or not (1 <= value <= 65535):
            raise ModifyError(
                TH070,
                f"maxp.numGlyphs={value!r} が不正 "
                "(1..65535 の整数でなければならない)")
        num_glyphs = value
    if num_glyphs == 0:
        raise ModifyError(
            TH070,
            "maxp.numGlyphs=0 が不正 (.notdef を含む1以上で"
            "なければならない)")

    # indexToLocFormat (形・範囲は compiler74 の検査が先に
    # 判定するが、単体でも読めない形はここで止める)。
    head_table, head_len, head_raw = _table_state_prefix(
        font, "head", 52)
    if head_len is not None:
        if head_len < 52:
            raise ModifyError(
                TH070,
                f"head テーブル長 {head_len}B が短すぎて"
                "indexToLocFormat が読めず構造として読めない")
        loc_format = struct.unpack(">h", head_raw[50:52])[0]
    else:
        if head_table is None:
            head_table = materialize("head")
        loc_format = getattr(head_table, "indexToLocFormat",
                             missing)
    if isinstance(loc_format, bool) \
            or not isinstance(loc_format, int) \
            or loc_format not in (0, 1):
        raise ModifyError(
            TH070,
            f"head.indexToLocFormat={loc_format!r} が不正 "
            "(0・1 のいずれかでなければならない)")
    entry_size = 2 if loc_format == 0 else 4

    # loca の件数実態と値自体 (compiler81: 先頭0・単調性・
    # 末尾整合。lazy 入力は実体化せず生バイト列だけを見る)。
    loca_table, loca_len, _loca_raw = _table_state_prefix(
        font, "loca", 0)
    if loca_len is not None:
        expected = entry_size * (num_glyphs + 1)
        if loca_len != expected:
            raise ModifyError(
                TH070,
                f"loca テーブル長 {loca_len}B が "
                f"maxp.numGlyphs={num_glyphs}・"
                f"head.indexToLocFormat={loc_format} から定まる"
                f"{expected}B と一致せず構造として読めない")
        _t, _l, loca_raw = _table_state_prefix(
            font, "loca", expected)
        if len(loca_raw) != expected:
            raise ModifyError(
                TH070,
                "loca テーブルが読めず構造として読めない")
        if loc_format == 0:
            loca_values = list(map((2).__mul__, _packed_struct(
                f">{num_glyphs + 1}H").unpack(loca_raw)))
        else:
            loca_values = list(_packed_struct(
                f">{num_glyphs + 1}I").unpack(loca_raw))
        _check_loca_values(font, loca_values, loc_format,
                           "loca")
    else:
        if loca_table is None:
            loca_table = materialize("loca")
        locations = getattr(loca_table, "locations", missing)
        if locations is missing \
                or not isinstance(locations, (list, tuple, array)):
            raise ModifyError(
                TH070,
                "loca.locations が列でなく構造として読めない")
        if len(locations) != num_glyphs + 1:
            raise ModifyError(
                TH070,
                f"loca.locations 件数 {len(locations)} が "
                f"maxp.numGlyphs={num_glyphs} から定まる"
                f"{num_glyphs + 1} 件と一致せず"
                "構造として読めない")
        _check_loca_values(font, list(locations), loc_format,
                           "loca.locations")

    # 生 post のグリフ数宣言 (形式2.0 の欄・形式4.0 の長さ)。
    # 実体化済み post は欄を保持しないため判定しない。
    if "post" in font:
        _post_table, post_len, post_raw = _table_state_prefix(
            font, "post", 34)
        if post_len is not None and post_len >= 32:
            post_format = struct.unpack(">I", post_raw[:4])[0]
            if post_format == 0x00020000:
                if post_len < 34:
                    raise ModifyError(
                        TH070,
                        f"post テーブル長 {post_len}B で形式2.0 の"
                        "numGlyphs 欄が切断され構造として読めない")
                post_num = struct.unpack(
                    ">H", post_raw[32:34])[0]
                if post_num != num_glyphs:
                    raise ModifyError(
                        TH070,
                        f"post.numGlyphs={post_num} が "
                        f"maxp.numGlyphs={num_glyphs} と一致せず"
                        "構造として読めない")
            elif post_format == 0x00040000:
                expected = 32 + 2 * num_glyphs
                if post_len != expected:
                    raise ModifyError(
                        TH070,
                        f"post テーブル長 {post_len}B が形式4.0・"
                        f"maxp.numGlyphs={num_glyphs} から定まる"
                        f"{expected}B と一致せず"
                        "構造として読めない")

    # キャッシュ済みグリフ順と実体化済み glyf 辞書の実態。
    # 未キャッシュのグリフ順は numGlyphs から導出されるため
    # ここでは導出しない (導出自体が post 切断等で落ち得る)。
    order = getattr(font, "glyphOrder", None)
    if order is not None:
        if not isinstance(order, (list, tuple)) \
                or not _all_str_names(order):
            raise ModifyError(
                TH070,
                "glyphOrder がグリフ名の列でなく"
                "構造として読めない")
        if len(order) != num_glyphs:
            raise ModifyError(
                TH070,
                f"glyphOrder 件数 {len(order)} が "
                f"maxp.numGlyphs={num_glyphs} と一致せず"
                "構造として読めない")
    tables = getattr(font, "tables", {}) or {}
    glyf_table = tables.get("glyf") \
        if isinstance(tables, dict) else None
    if glyf_table is None and isinstance(font, dict):
        glyf_table = font.get("glyf")    # stub 辞書形
    if glyf_table is not None:
        glyphs = getattr(glyf_table, "glyphs", missing)
        if glyphs is missing and isinstance(font, dict):
            glyphs = None    # stub 生データ形は区間判定のみ
        if glyphs is not None and not isinstance(glyphs, dict):
            raise ModifyError(
                TH070,
                "glyf.glyphs が辞書でなく構造として読めない")
        if order is not None and glyphs is not None \
                and not isinstance(font, dict):
            # compiler133 系統C: 欠落なしの通常形は集合包含の
            # 一括判定で済ませ、欠落がある形だけ従来列挙で
            # 先頭の文面を作る。
            if type(glyphs) is dict \
                    and type(order) in (list, tuple) \
                    and set(map(type, order)) <= {str} \
                    and set(order) <= glyphs.keys():
                absent = []
            else:
                absent = [name for name in order
                          if name not in glyphs]
            if absent:
                raise ModifyError(
                    TH070,
                    f"glyf にグリフ {absent[0]!r} がなく"
                    "構造として読めない")
        elif glyphs is not None and not isinstance(font, dict) \
                and len(glyphs) < num_glyphs:
            raise ModifyError(
                TH070,
                f"glyf.glyphs 件数 {len(glyphs)} が "
                f"maxp.numGlyphs={num_glyphs} より少なく"
                "構造として読めない")
        # compiler84: 実体化済みグリフの輪郭数-2以下
        # (var複合・未定義) も TH070 とする。生 glyf 区間
        # ヘッダは _check_loca_intervals が判定済みだが、
        # 実体化後に書き換えられた形・構築形はここで見る。
        # グリフ順はキャッシュ・glyf/post の一時属性で
        # 証明できる範囲だけ判定する。余分な辞書項目の
        # 輪郭数は見ないが、項目自体は compiler93 の
        # _check_glyf_glyph_order が TH070 とする。
        glyph_order = order
        if glyph_order is None:
            glyph_order = getattr(glyf_table, "glyphOrder", None)
        if glyph_order is None and isinstance(tables, dict):
            post_table = tables.get("post")
            glyph_order = getattr(post_table, "glyphOrder", None)
        if glyphs is not None \
                and isinstance(glyph_order, (list, tuple)) \
                and len(glyph_order) == num_glyphs \
                and _all_str_names(glyph_order) \
                and (set(glyph_order) <= glyphs.keys()
                     if type(glyphs) is dict
                     and type(glyph_order) in (list, tuple)
                     and set(map(type, glyph_order)) <= {str}
                     else all(name in glyphs
                              for name in glyph_order)):
            # compiler133 系統C: 正確型 Glyph でクラス側に
            # data/numberOfContours の既定も属性取得の上書きも
            # ない通常形は辞書直接読で済ませる。それ以外は
            # 従来の getattr 経路そのままである。文面で使う
            # 輪郭数は data 由来を優先する従来順序を保つ。
            glyph_fast = Glyph.__mro__ == (Glyph, object) \
                and Glyph.__getattribute__ \
                is object.__getattribute__ \
                and "__getattr__" not in vars(Glyph) \
                and "data" not in vars(Glyph) \
                and "numberOfContours" not in vars(Glyph)
            for gid, name in enumerate(glyph_order):
                glyph = glyphs[name]
                bad = None
                if glyph_fast and type(glyph) is Glyph:
                    fields = glyph.__dict__
                    if type(fields) is dict and (
                            fields.get("data") is None
                            or type(fields.get("data"))
                            in (bytes, bytearray)):
                        data = fields.get("data")
                        if data is not None and len(data) >= 2:
                            count = (data[0] << 8) | data[1]
                            if 32768 <= count <= 65534:
                                bad = count - 65536
                        if bad is None:
                            value = fields.get(
                                "numberOfContours")
                            if type(value) is int \
                                    and value <= -2:
                                bad = value
                            elif value is not None \
                                    and type(value) is not int:
                                # int サブクラス等の従来判定へ。
                                if isinstance(value, int) \
                                        and not isinstance(
                                            value, bool) \
                                        and value <= -2:
                                    bad = value
                        if bad is not None:
                            raise ModifyError(
                                TH070,
                                f"gid={gid} のグリフ {name!r} の"
                                f"輪郭数 {bad} が -2以下 "
                                "(var複合・未定義) で対象外であり"
                                "構造として読めない")
                        continue
                counts = []
                data = getattr(glyph, "data", None)
                if isinstance(data, (bytes, bytearray)) \
                        and len(data) >= 2:
                    counts.append(
                        struct.unpack_from(">h", data, 0)[0])
                value = getattr(glyph, "numberOfContours", None)
                if isinstance(value, int) \
                        and not isinstance(value, bool):
                    counts.append(value)
                bad_counts = [count for count in counts
                              if count <= -2]
                if bad_counts:
                    raise ModifyError(
                        TH070,
                        f"gid={gid} のグリフ {name!r} の輪郭数 "
                        f"{bad_counts[0]} が -2以下 (var複合・未定義) "
                        "で対象外であり構造として読めない")


# maxp Version 1.0 の numGlyphs 以外の宣言欄 (いずれも uint16)。
# numGlyphs 自体とグリフ実態の整合は compiler75 の
# _check_num_glyphs が判定する。
_MAXP_UINT16_FIELDS = (
    "maxPoints", "maxContours", "maxCompositePoints",
    "maxCompositeContours", "maxZones", "maxTwilightPoints",
    "maxStorage", "maxFunctionDefs", "maxInstructionDefs",
    "maxStackElements", "maxSizeOfInstructions",
    "maxComponentElements", "maxComponentDepth",
)


def _check_maxp_fields(font: TTFont) -> None:
    """maxp 各欄 (numGlyphs 以外) の形・範囲の不正を TH070 で
    止める (compiler73)。

    maxp Version 1.0 は固定長32Bで、numGlyphs 以外の13欄
    (maxPoints・maxContours・maxCompositePoints・
    maxCompositeContours・maxZones・maxTwilightPoints・
    maxStorage・maxFunctionDefs・maxInstructionDefs・
    maxStackElements・maxSizeOfInstructions・
    maxComponentElements・maxComponentDepth) はいずれも
    uint16 の宣言欄である。実測 (是正前): 直接 TTFont で
    各欄を負・65536以上・True・float・文字列・None・属性
    欠落にすると、make_plan・plan_bases・generate_payload・
    program_from_source の多くを素通りし、apply_modify の
    maxp 再計算段 (部分変更の後) や保存時に未捕捉
    TypeError/AttributeError/struct.error となった。負・
    True・float の一部は max(既存値, 実態) の実態修復に
    紛れて黙って正規化され、maxZones の負・65536以上は
    1..2 へ、maxSizeOfInstructions の全不正形と replace 時
    の maxFunctionDefs・maxStorage の一部は上書きで黙って
    消えた。maxStorage の文字列・None・属性欠落は
    plan_bases・program_from_source でも未捕捉例外となった。
    チェックサム整合した生 maxp が32Bでないファイル
    (0B・6B・20B・31B の切断、33B・40B の過長) も
    open_input を素通りし、版数検査の実体化で未捕捉
    struct.error/AssertionError となった。

    uint16 として書けない形・属性欠落・固定長でない生
    maxp は、欄の宣言として読めず構造として読めない入力
    として TH070 とする (仕様5.7.1.4節、compiler62〜72 と
    同扱い。新規診断コードなし)。上書き・実態修復で結果
    が定まる欄でも、形の取り違えは compiler68〜72 と同じ
    境界で止める (計画・ソース変換の入口では再計算されず
    素通りするため)。bool は整数として数えない。一方、
    uint16 範囲内の宣言値そのものは従来どおり受理する:
    実態より小さい宣言 (0 を含む) は compiler48〜56 等の
    実態修復・再計算で引き上げ、maxZones の 0・3〜65535
    は compiler48 の 1..2 正規化、大きい宣言は保持する
    (既存修復を壊さない)。判定は open_input・make_plan・
    apply_modify・plan_bases (generate_payload 経由)・
    program_from_source の全入口で、版数検査が maxp を
    実体化する前に行い、make_plan 後に壊された形や
    make_plan を経ない直接 apply_modify でも部分変更前に
    止める。未実体化の lazy 入力は生バイト列だけを見て
    maxp・hmtx を実体化しない (_table_state)。版数 0.5 の
    短い形 (生6B・実体化済みで欄が無い形) は欄構成自体が
    異なるため本検査では触れず、版数検査 (compiler71) の
    TH070 に委ねる。正常入力の生成バイトは不変である
    (システムの glyf フォント
    1,844件は全件 maxp 長32B・版数 0x00010000 で、13欄は
    uint16 範囲内、maxZones は 1 が146件・2 が1,698件)。
    """
    if "maxp" not in font:
        raise ModifyError(TH070, "必須テーブル maxp がない")
    table, raw = _table_state(font, "maxp")
    if raw is not None:
        if len(raw) == 6 and struct.unpack(">I", raw[:4])[0] \
                == 0x00005000:
            return        # maxp 0.5 形は版数検査 (compiler71) へ
        if len(raw) != 32:
            raise ModifyError(
                TH070,
                f"maxp テーブル長 {len(raw)}B が固定長32Bでなく"
                "構造として読めない")
        return            # 生欄は uint16 として読める形のみ
    if table is None:
        try:
            table = font["maxp"]
        except Exception as e:
            raise ModifyError(
                TH070,
                f"maxp テーブルが読めず構造として読めない: {e}"
            ) from e
    if getattr(table, "tableVersion", None) == 0x00005000:
        return            # maxp 0.5 形は版数検査 (compiler71) へ
    missing = object()
    for field in _MAXP_UINT16_FIELDS:
        value = getattr(table, field, missing)
        if value is missing:
            raise ModifyError(
                TH070, f"maxp.{field} がなく構造として読めない")
        if isinstance(value, bool) or not isinstance(value, int) \
                or not (0 <= value <= 65535):
            raise ModifyError(
                TH070,
                f"maxp.{field}={value!r} が不正 "
                "(0..65535 の整数でなければならない)")


def _check_post_format(font: TTFont) -> None:
    """post 形式欄 (formatType) の不正を TH070 で止める
    (compiler72)。

    post.formatType はグリフ名の格納形式を決める Fixed 欄で、
    本プロファイルが読める形は 1.0・2.0・3.0 (OpenType) と
    4.0 (Apple 形式。fontTools が展開・再コンパイルでき、
    従来も受理・出力されていた) である。実測 (是正前):
    formatType=0.0・2.5・5.0・文字列・None・属性欠落の直接
    TTFont は make_plan・plan_bases・generate_payload・
    program_from_source・apply_modify を素通りし、保存時に
    未捕捉 TTLibError/TypeError/KeyError となった。int 2 は
    2.0 として、True は 1.0 として黙って出力され、後者は
    グリフ名が標準名列へ化けた。チェックサム整合した
    formatType=0.0・5.0・2.5・2.000015… のファイルも
    open_input を素通りし、modify_file・modify_source が
    未捕捉 TTLibError (illegal use of getGlyphOrder()) と
    なった。生 post が固定ヘッダ長32B未満のファイルも同様に
    素通りして未捕捉例外となった。2.5 は Apple の旧形式だが
    fontTools が展開も再コンパイルもできず現行経路では
    未捕捉例外になる形であり、変換して継続する根拠が無い。

    形式が読めない post はグリフ順・グリフ名の解釈を信頼
    できず、固定形式へ書き換えればグリフ名が化けるため、
    宣言の修復 (compiler56〜59) とは異なり構造として読め
    ない入力として TH070 とする (仕様5.7.1.4節、
    compiler62〜71 と同扱い。新規診断コードなし)。Fixed の
    ため float のみを受理し int・bool は数えない
    (compiler68〜71 と同じ境界)。判定は open_input・
    make_plan・apply_modify・plan_bases (generate_payload
    経由)・program_from_source の全入口で行い、make_plan
    後に壊された形や make_plan を経ない直接 apply_modify
    でも部分変更前に止める。未実体化の lazy 入力は生
    バイト列だけを見て post・hmtx を実体化しない
    (_table_state)。正常入力の生成バイトは不変である
    (システムの glyf フォント1,844件は formatType 2.0 が
    1,843件・3.0 が1件で、生 post 長は最小32B)。
    """
    if "post" not in font:
        raise ModifyError(TH070, "必須テーブル post がない")
    table, raw = _table_state(font, "post")
    if raw is not None:
        if len(raw) < 32:
            raise ModifyError(
                TH070,
                f"post テーブル長 {len(raw)}B が固定ヘッダ長"
                "32B未満で構造として読めない")
        fixed = struct.unpack(">I", raw[:4])[0]
        if fixed not in (0x00010000, 0x00020000, 0x00030000,
                         0x00040000):
            raise ModifyError(
                TH070,
                f"post.formatType={fixed / 65536!r} が不正 "
                "(1.0・2.0・3.0・4.0 のいずれかでなければ"
                "ならない)")
        return
    if table is None:
        try:
            table = font["post"]
        except Exception as e:
            raise ModifyError(
                TH070,
                f"post テーブルが読めず構造として読めない: {e}"
            ) from e
    missing = object()
    value = getattr(table, "formatType", missing)
    if value is missing:
        raise ModifyError(
            TH070, "post.formatType がなく構造として読めない")
    if not isinstance(value, float) \
            or value not in (1.0, 2.0, 3.0, 4.0):
        raise ModifyError(
            TH070,
            f"post.formatType={value!r} が不正 "
            "(1.0・2.0・3.0・4.0 のいずれかの float で"
            "なければならない)")


# post ヘッダ他欄 (compiler72 検査済みの formatType 以外) の
# 整数欄とその受理範囲。underlinePosition・
# underlineThickness は FWORD (int16)、isFixedPitch と
# min/maxMemType42・min/maxMemType1 は uint32 である。
_POST_HEADER_INT_FIELDS = (
    ("underlinePosition", -32768, 32767),
    ("underlineThickness", -32768, 32767),
    ("isFixedPitch", 0, 0xFFFFFFFF),
    ("minMemType42", 0, 0xFFFFFFFF),
    ("maxMemType42", 0, 0xFFFFFFFF),
    ("minMemType1", 0, 0xFFFFFFFF),
    ("maxMemType1", 0, 0xFFFFFFFF),
)


def _check_post_header_fields(font: TTFont) -> None:
    """post ヘッダ他欄8欄の形・範囲の不正を TH070 で止める
    (compiler77)。

    対象は compiler72 で検査済みの formatType 以外の固定
    ヘッダ32Bの全欄 (italicAngle・underlinePosition・
    underlineThickness・isFixedPitch・minMemType42・
    maxMemType42・minMemType1・maxMemType1) である。
    italicAngle は Fixed 16.16、underlinePosition・
    underlineThickness は FWORD (int16)、残り5欄は
    uint32 である。実測 (是正前): 直接 TTFont で各欄を
    型範囲外・True・float (italicAngle は int)・文字列・
    None・属性欠落にすると、open_input を経ない
    make_plan・plan_bases・generate_payload・
    program_from_source を素通りし、apply_modify の後
    保存時に未捕捉 TypeError/ValueError/OverflowError/
    KeyError/struct.error となった (形式1.0・3.0・4.0
    でもヘッダは常時再コンパイルされるため同形)。
    True/False は整数欄で 1/0、italicAngle では
    1.0/0.0 として、italicAngle の int は float として、
    Fixed で表せない float (0.1 等) は量子化で値が
    変わって、それぞれ黙って正規化されていた。

    型として書けない形・属性欠落は、欄の宣言として
    読めず構造として読めない入力として TH070 とする
    (仕様5.7.1.4節、compiler62〜76 と同扱い。新規診断
    コードなし)。bool は整数として数えず、italicAngle
    は Fixed のため float のみを受理し、Fixed 16.16 で
    正確に表せる値 (1/65536 の倍数) 以外は量子化で値が
    変わるため止める (compiler68〜74 と同じ境界)。一方、
    型範囲内の宣言値そのものは従来どおり受理する:
    isFixedPitch の 2 以上の値 (仕様上は非0が等幅)、
    min/maxMem の 0 (情報なし) や min が max を超える
    形、underlineThickness の 0・負値、italicAngle の
    正値・極端な角度等の設計値は判定せず、往復で正確に
    保持される既存受理を維持する。生バイト列の欄は型
    範囲内として読める形のみのため、生 post が固定
    ヘッダ長32B以上であれば判定しない (32B未満は
    compiler72・76 と同じく TH070)。判定は open_input・
    make_plan・apply_modify・plan_bases
    (generate_payload 経由)・program_from_source の
    全入口で、glyphOrder を導出する metrics 検査や
    glyf を読む段より前に行い、make_plan 後に壊された
    形や make_plan を経ない直接 apply_modify でも
    部分変更前に止める。未実体化の lazy 入力は生
    ヘッダ先頭だけを見て post・hmtx を実体化しない
    (_table_state_prefix)。正常入力の生成バイトは
    不変である (システムの glyf フォント1,844件は
    italicAngle -16.333…〜0.0・underlinePosition
    -393〜-2・underlineThickness 20〜215・
    isFixedPitch 0 が1,799件/1 が45件・min/maxMem
    4欄は全件0で、いずれも型範囲内)。
    """
    if "post" not in font:
        raise ModifyError(TH070, "必須テーブル post がない")
    table, raw_len, _prefix = _table_state_prefix(font, "post", 32)
    if raw_len is not None:
        if raw_len < 32:
            raise ModifyError(
                TH070,
                f"post テーブル長 {raw_len}B が固定ヘッダ長"
                "32B未満で構造として読めない")
        return            # 生欄は型範囲内として読める形のみ
    if table is None:
        try:
            table = font["post"]
        except Exception as e:
            raise ModifyError(
                TH070,
                f"post テーブルが読めず構造として読めない: {e}"
            ) from e
    missing = object()
    angle = getattr(table, "italicAngle", missing)
    if angle is missing:
        raise ModifyError(
            TH070, "post.italicAngle がなく構造として読めない")
    if not isinstance(angle, float) \
            or not math.isfinite(angle) \
            or not (-32768.0 <= angle
                    <= 32767.0 + 65535 / 65536) \
            or angle * 65536 != int(angle * 65536):
        raise ModifyError(
            TH070,
            f"post.italicAngle={angle!r} が不正 "
            "(Fixed 16.16 で正確に表せる float でなければ"
            "ならない)")
    for field, lo, hi in _POST_HEADER_INT_FIELDS:
        value = getattr(table, field, missing)
        if value is missing:
            raise ModifyError(
                TH070, f"post.{field} がなく構造として読めない")
        if isinstance(value, bool) or not isinstance(value, int) \
                or not (lo <= value <= hi):
            raise ModifyError(
                TH070,
                f"post.{field}={value!r} が不正 "
                f"({lo}..{hi} の整数でなければならない)")


# post 形式2.0 の標準名 (索引0..257)。追加名 (索引258以上) が
# 標準名と重なると fontTools の再コンパイルで標準索引へ黙って
# 正規化されるため、compiler76 の判定で使う。
_POST_STANDARD_NAMES = frozenset(standardGlyphOrder)


def _declared_num_glyphs(font: TTFont):
    """maxp.numGlyphs の宣言値 (読めなければ None)。

    lazy テーブルは実体化せず生バイト列の欄だけを見る。
    形・実態との整合自体は _check_num_glyphs (compiler75) の
    担当で、ここでは post 形式1.0 の上限判定にだけ使う。
    """
    try:
        if "maxp" not in font:
            return None
    except Exception:
        return None
    table, raw = _table_state(font, "maxp")
    if raw is not None:
        if len(raw) < 6:
            return None
        return struct.unpack(">H", raw[4:6])[0]
    if table is None:
        if isinstance(font, TTFont):
            return None    # lazy を実体化しない
        table = font["maxp"]   # stub 辞書形
    if table is None:
        return None
    value = getattr(table, "numGlyphs", None)
    if isinstance(value, bool) or not isinstance(value, int):
        return None
    return value


def _materialized_glyph_order(font, table):
    """実体化済み post と対応するグリフ順 (証明できなければ None)。

    font のキャッシュ済み glyphOrder を優先し (保存はこちらを
    使う)、無ければ post.glyphOrder 一時属性を見る。列でない・
    非文字列・空名・重複を含む形は compiler78 の glyphOrder
    検査が TH070 とするため、ここでは証明不能として None を
    返し診断をそちらへ委ねる。順を新たに導出したり post を
    実体化したりはしない。
    """
    missing = object()
    order = getattr(font, "glyphOrder", missing)
    if order is missing:
        order = getattr(table, "glyphOrder", missing)
    if not isinstance(order, (list, tuple)) \
            or any(not isinstance(name, str) or not name
                   for name in order) \
            or len(set(order)) != len(order):
        return None
    return list(order)


def _simulate_ps_name_mapping(ps_names):
    """PostScript 名列を再読込したときの内部グリフ名列。

    fontTools の build_psNameMapping と同一規則 (空名は
    glyphNNNNN、重複は #連番) で、保存・再読込でグリフ名が
    どう化けるかを実体化済み属性だけから証明するために使う。
    """
    internal = []
    counts = {}
    for gid, ps_name in enumerate(ps_names):
        name = ps_name if ps_name else f"glyph{gid:05d}"
        if name in counts:
            n = counts[name]
            while f"{name}#{n}" in counts:
                n += 1
            counts[name] = n + 1
            name = f"{name}#{n}"
        counts[name] = 1
        internal.append(name)
    return internal


def _cmap_note_min_code(min_codes, code: int, gid: int) -> None:
    """gid へ対応する最小コードを記録する (gid0 は除く)。

    cmap の展開は gid0 への対応を捨てる (_make_map) ため、
    再導出でも gid0 の対応は名前を決めない。範囲外 gid は
    呼び出し側の構造検証で証明不能として扱う。
    """
    if gid and gid < len(min_codes):
        current = min_codes[gid]
        if current is None or code < current:
            min_codes[gid] = code


def _cmap_min_codes_raw_subtable(chunk: bytes, num_glyphs: int,
                                 min_codes) -> bool:
    """生 cmap サブテーブル1件の最小コードを集める。

    構造が証明できない形は False を返し、診断は compiler80
    の cmap 検査へ委ねる (ここでは TH070 を出さない)。
    形式14 (UVS) は cmap 辞書を持たず再導出へ寄与しない。
    """
    try:
        _check_cmap_raw_subtable(chunk, num_glyphs, "cmap")
    except ModifyError:
        return False
    fmt = struct.unpack(">H", chunk[:2])[0]
    if fmt in (12, 13):
        length = struct.unpack(">I", chunk[4:8])[0]
    elif fmt == 14:
        length = struct.unpack(">I", chunk[2:6])[0]
    else:
        length = struct.unpack(">H", chunk[2:4])[0]
    chunk = chunk[:length]
    if fmt == 0:
        for code, gid in enumerate(chunk[6:]):
            _cmap_note_min_code(min_codes, code, gid)
    elif fmt == 2:
        keys = struct.unpack(">256H", chunk[6:518])
        count = max(keys) // 8 + 1
        sub_headers = []
        for i in range(count):
            sub_headers.append(struct.unpack(
                ">HHhH", chunk[518 + 8 * i:526 + 8 * i]))
        for first_byte in range(256):
            index = keys[first_byte] // 8
            first, entries, delta, range_offset = \
                sub_headers[index]
            if not entries:
                continue
            start = 518 + 8 * index + 6 + range_offset
            words = struct.unpack(
                f">{entries}H",
                chunk[start:start + 2 * entries])
            if index == 0:
                if first <= first_byte < first + entries:
                    word = words[first_byte - first]
                    if word:
                        _cmap_note_min_code(
                            min_codes, first_byte,
                            (word + delta) & 0xFFFF)
            else:
                for offset, word in enumerate(words):
                    if word:
                        _cmap_note_min_code(
                            min_codes,
                            first_byte * 256 + first + offset,
                            (word + delta) & 0xFFFF)
    elif fmt == 4:
        seg_count = struct.unpack(">H", chunk[6:8])[0] // 2
        end_codes = struct.unpack(
            f">{seg_count}H", chunk[14:14 + 2 * seg_count])
        start_codes = struct.unpack(
            f">{seg_count}H",
            chunk[16 + 2 * seg_count:16 + 4 * seg_count])
        deltas = struct.unpack(
            f">{seg_count}h",
            chunk[16 + 4 * seg_count:16 + 6 * seg_count])
        range_offsets = struct.unpack(
            f">{seg_count}H",
            chunk[16 + 6 * seg_count:16 + 8 * seg_count])
        glyph_array = chunk[16 + 8 * seg_count:]
        words = struct.unpack(
            f">{len(glyph_array) // 2}H", glyph_array) \
            if glyph_array else ()
        for i in range(seg_count):
            start, end = start_codes[i], end_codes[i]
            delta, range_offset = deltas[i], range_offsets[i]
            if not range_offset:
                for code in range(start, end + 1):
                    _cmap_note_min_code(
                        min_codes, code,
                        (code + delta) & 0xFFFF)
            else:
                first_index = range_offset // 2 + i - seg_count
                for offset in range(end - start + 1):
                    word = words[first_index + offset]
                    if word:
                        _cmap_note_min_code(
                            min_codes, start + offset,
                            (word + delta) & 0xFFFF)
    elif fmt == 6:
        first, entries = struct.unpack(">HH", chunk[6:10])
        words = struct.unpack(
            f">{entries}H", chunk[10:10 + 2 * entries])
        for offset, gid in enumerate(words):
            _cmap_note_min_code(min_codes, first + offset, gid)
    elif fmt == 12:
        n_groups = struct.unpack(">I", chunk[12:16])[0]
        for i in range(n_groups):
            start, end, gid = struct.unpack(
                ">III", chunk[16 + 12 * i:28 + 12 * i])
            # 範囲外 gid を含む群は構造検証で弾かれている
            # ため、ここで辿る gid は num_glyphs 未満である。
            for offset in range(end - start + 1):
                _cmap_note_min_code(
                    min_codes, start + offset, gid + offset)
    elif fmt == 13:
        n_groups = struct.unpack(">I", chunk[12:16])[0]
        for i in range(n_groups):
            start, _end, gid = struct.unpack(
                ">III", chunk[16 + 12 * i:28 + 12 * i])
            _cmap_note_min_code(min_codes, start, gid)
    return True


def _cmap_min_codes_raw(raw, num_glyphs: int, min_codes) -> bool:
    """生 cmap 全体の Unicode 対応の最小コードを集める。

    記録・サブテーブル構造が証明できない形は False を返し、
    診断は compiler80 の cmap 検査へ委ねる。非 Unicode
    サブテーブルも構造だけは検証し、再導出へは寄与させ
    ない (fontTools の buildReversed と同一境界)。
    """
    if not isinstance(raw, (bytes, bytearray)):
        return False
    raw = bytes(raw)
    if len(raw) < 4:
        return False
    _version, n_tables = struct.unpack(">HH", raw[:4])
    if _version != 0:
        return False    # compiler180 (F7): 版数不正は TH070 側へ
    if 4 + 8 * n_tables > len(raw):
        return False
    for i in range(n_tables):
        platform, encoding, offset = struct.unpack(
            ">HHI", raw[4 + 8 * i:12 + 8 * i])
        if offset < 4 + 8 * n_tables or offset >= len(raw):
            return False
        chunk = raw[offset:]
        if platform == 0 or (platform == 3
                             and encoding in (0, 1, 10)):
            if not _cmap_min_codes_raw_subtable(
                    chunk, num_glyphs, min_codes):
                return False
        else:
            try:
                _check_cmap_raw_subtable(
                    chunk, num_glyphs, "cmap")
            except ModifyError:
                return False
    return True


def _cmap_min_codes_materialized(table, order, min_codes) -> bool:
    """実体化済み cmap の Unicode 対応の最小コードを集める。

    形が compiler80 の受理形と一致しない場合は False を
    返し、診断はそちらへ委ねる。属性は __dict__ から直接
    読む (getattr は遅延展開を起こしバイト保持を壊す)。
    """
    missing = object()
    num_glyphs = len(order)
    order_index = {name: gid for gid, name in enumerate(order)}
    table_dict = getattr(table, "__dict__", None)
    if not isinstance(table_dict, dict):
        return False
    if not isinstance(table, table__c_m_a_p):
        raw = table_dict.get("data", missing)
        if "tables" not in table_dict \
                and isinstance(raw, (bytes, bytearray)):
            return _cmap_min_codes_raw(raw, num_glyphs, min_codes)
        return False
    if "data" in table_dict:
        return False
    version = table_dict.get("tableVersion", missing)
    if isinstance(version, bool) \
            or not isinstance(version, int) \
            or version != 0:
        return False    # compiler180 (F7): 版数不正は TH070 側へ
    subtables = table_dict.get("tables", missing)
    if not isinstance(subtables, list):
        return False
    shared: dict[int, int] = {}
    for subtable in subtables:
        sub_dict = getattr(subtable, "__dict__", None)
        if not isinstance(sub_dict, dict):
            return False
        fmt = sub_dict.get("format", missing)
        if isinstance(fmt, bool) or not isinstance(fmt, int) \
                or fmt not in _CMAP_FORMATS:
            return False
        if not isinstance(subtable, cmap_classes[fmt]):
            return False
        platform = sub_dict.get("platformID", missing)
        encoding = sub_dict.get("platEncID", missing)
        for value in (platform, encoding):
            if isinstance(value, bool) \
                    or not isinstance(value, int) \
                    or not (0 <= value <= 0xFFFF):
                return False
        language = sub_dict.get("language", missing)
        max_language = 0xFFFFFFFF if fmt in (12, 13) else 0xFFFF
        if not (fmt == 14 and language is None) and (
                isinstance(language, bool)
                or not isinstance(language, int)
                or not (0 <= language <= max_language)):
            return False
        is_unicode = platform == 0 or (
            platform == 3 and encoding in (0, 1, 10))
        data = sub_dict.get("data", missing)
        if data is missing:
            return False
        if data:
            if not isinstance(data, (bytes, bytearray)) \
                    or "cmap" in sub_dict \
                    or "uvsDict" in sub_dict:
                return False
            length = sub_dict.get("length", missing)
            if isinstance(length, bool) \
                    or not isinstance(length, int) \
                    or length != _CMAP_HEADER_LEN[fmt] + len(data):
                return False
            if fmt in (12, 13):
                reserved = sub_dict.get("reserved", missing)
                n_groups = sub_dict.get("nGroups", missing)
                if isinstance(reserved, bool) \
                        or not isinstance(reserved, int) \
                        or not (0 <= reserved <= 0xFFFF) \
                        or isinstance(n_groups, bool) \
                        or not isinstance(n_groups, int) \
                        or n_groups < 0:
                    return False
                chunk = struct.pack(
                    ">HHIII", fmt, reserved, length, language,
                    n_groups) + bytes(data)
            elif fmt == 14:
                n_records = sub_dict.get(
                    "numVarSelectorRecords", missing)
                if isinstance(n_records, bool) \
                        or not isinstance(n_records, int) \
                        or not (0 <= n_records <= 0xFFFFFFFF):
                    return False
                chunk = struct.pack(
                    ">HII", fmt, length, n_records) + bytes(data)
            elif fmt == 0:
                chunk = struct.pack(
                    ">HHH", 0, 262, language) + bytes(data)
            else:
                chunk = struct.pack(
                    ">HHH", fmt, length, language) + bytes(data)
            if is_unicode and fmt != 14:
                if not _cmap_min_codes_raw_subtable(
                        chunk, num_glyphs, min_codes):
                    return False
            else:
                try:
                    _check_cmap_raw_subtable(
                        chunk, num_glyphs, "cmap")
                except ModifyError:
                    return False
            continue
        if data is not None and data != b"":
            return False
        cmap = sub_dict.get("cmap", missing)
        if not isinstance(cmap, dict):
            return False
        if fmt == 14:
            if cmap:
                return False
            uvs_dict = sub_dict.get("uvsDict", missing)
            if not isinstance(uvs_dict, dict):
                return False
            for selector, entries in uvs_dict.items():
                if isinstance(selector, bool) \
                        or not isinstance(selector, int) \
                        or not (0 <= selector <= 0x10FFFF) \
                        or not isinstance(entries, (list, tuple)):
                    return False
                for entry in entries:
                    if not isinstance(entry, (list, tuple)) \
                            or len(entry) != 2:
                        return False
                    uv, name = entry
                    if isinstance(uv, bool) \
                            or not isinstance(uv, int) \
                            or not (0 <= uv <= 0x10FFFF) \
                            or (name is not None
                                and name not in order_index):
                        return False
            continue
        if id(cmap) in shared and shared[id(cmap)] != fmt:
            return False
        shared[id(cmap)] = fmt
        max_key = _CMAP_MAX_KEY[fmt]
        min_key = max_key_seen = None
        # compiler132 系統C: 正確型 (int キー・str 名) の通常形は
        # isinstance 列と _cmap_note_min_code 呼出を省く。型が
        # 違う形は従来判定そのもので False を返す。
        order_index_get = order_index.get
        for code, name in cmap.items():
            if type(code) is int and type(name) is str \
                    and 0 <= code <= max_key:
                gid = order_index_get(name)
                if gid is None:
                    return False
            elif isinstance(code, bool) \
                    or not isinstance(code, int) \
                    or not (0 <= code <= max_key) \
                    or not isinstance(name, str) \
                    or name not in order_index:
                return False
            else:
                gid = order_index[name]
            if min_key is None or code < min_key:
                min_key = code
            if max_key_seen is None or code > max_key_seen:
                max_key_seen = code
            if is_unicode and gid:
                current = min_codes[gid]
                if current is None or code < current:
                    min_codes[gid] = code
        if fmt == 6 and min_key is not None \
                and max_key_seen - min_key + 1 > 0xFFFF:
            return False
    return True


# compiler132 系統C: 再導出名列は最小コード列の内容だけで決まる
# ため内容鍵で保持する (cmap 走査・検証自体は入口ごとに従来
# どおり行い、名前付けのループだけを省く)。上限4件 FIFO。
_POST3_DERIVED_CACHE: dict[tuple, tuple] = {}


def _post3_derived_order(font, order):
    """形式3.0 の保存・再読込で再導出されるグリフ名列。

    fontTools の _getGlyphNamesFromCmap と同一規則 (gid0 は
    .notdef、Unicode cmap の最小コードから AGL 名・
    uniXXXX・uXXXXX、対応の無いグリフは glyphNNNNN、
    同名の後方は .alt 連番) で、cmap を実体化せずに
    証明する。cmap が無い・読めない・形が証明できない
    場合は None を返し、診断は必須テーブル・cmap 検査へ
    委ねる。
    """
    num_glyphs = len(order)
    min_codes: list = [None] * num_glyphs
    tables = getattr(font, "tables", None)
    cmap_table = tables.get("cmap") \
        if isinstance(tables, dict) else None
    if cmap_table is None and isinstance(font, dict):
        cmap_table = font.get("cmap")
    if cmap_table is None:
        try:
            present = "cmap" in font
        except Exception:
            present = False
        if not present:
            return None
        _table, raw = _table_state(font, "cmap")
        if raw is None or not _cmap_min_codes_raw(
                raw, num_glyphs, min_codes):
            return None
    elif not _cmap_min_codes_materialized(
            cmap_table, order, min_codes):
        return None
    # compiler132: 正確な int/None だけの最小コード列は内容鍵で
    # 名前付け結果を再利用する (int サブクラスの書式上書き等の
    # 形は従来ループへ戻す)。返却は複製で、呼出側の書換えが
    # 保持内容へ届かない。
    cache_key = None
    if set(map(type, min_codes)) <= {int, type(None)} \
            and type(_agl.UV2AGL) is dict:
        # AGL 表自体の書換えも鍵に含め、陳腐化させない。
        cache_key = (tuple(min_codes),
                     tuple(_agl.UV2AGL.items()))
        cached = _POST3_DERIVED_CACHE.get(cache_key)
        if cached is not None:
            return list(cached)
    derived = []
    derived_append = derived.append
    use_counts: dict[str, int] = {}
    use_counts_get = use_counts.get
    uv2agl_get = _agl.UV2AGL.get
    for gid, code in enumerate(min_codes):
        if code is None:
            derived_append(
                ".notdef" if gid == 0 else f"glyph{gid:05d}")
            continue
        name = uv2agl_get(code)
        if name is None:
            name = f"uni{code:04X}" if code <= 0xFFFF \
                else f"u{code:X}"
        count = use_counts_get(name, 0) + 1
        use_counts[name] = count
        if count > 1:
            name = f"{name}.alt{count - 1}"
        derived_append(name)
    if cache_key is not None:
        if len(_POST3_DERIVED_CACHE) >= 4:
            _POST3_DERIVED_CACHE.pop(
                next(iter(_POST3_DERIVED_CACHE)))
        _POST3_DERIVED_CACHE[cache_key] = tuple(derived)
    return derived


def _check_post_format3_names(font, order) -> None:
    """形式3.0 の内部名が再導出名と一致するか判定する。

    グリフ順が証明できない形 (順未導出・件数不一致) と
    cmap から再導出を証明できない形は判定せず、既存の
    glyphOrder・cmap・必須テーブル検査へ委ねる。
    """
    num_glyphs = _declared_num_glyphs(font)
    if order is None or num_glyphs is None \
            or not (1 <= num_glyphs <= 65535) \
            or len(order) != num_glyphs:
        return
    derived = _post3_derived_order(font, order)
    if derived is None:
        return
    # compiler132 系統C: 一致する通常形は列比較 (C) で済ませ、
    # 不一致の形だけ従来ループで先頭の文面を作る。
    if type(order) is list and order == derived:
        return
    for gid, (name, expected) in enumerate(zip(order, derived)):
        if name != expected:
            raise ModifyError(
                TH070,
                f"post 形式3.0 のグリフ順 gid={gid} の名 "
                f"{name!r} が cmap から再導出される名 "
                f"{expected!r} と一致せず保存時にグリフ名が"
                "黙って化けるため構造として読めない")


def _check_post_content(font: TTFont) -> None:
    """post 形式別内容の切断・構造不正を TH070 で止める
    (compiler76)。

    compiler72 は formatType の形・値と生 post 32B未満、
    compiler75 は形式2.0 の numGlyphs 欄と形式4.0 の長さを
    閉じたが、形式別内容そのものは残FAILだった。実測
    (是正前): 形式2.0 の名前索引列が切断されたファイル
    (長さ34〜39B、3グリフ) は open_input を素通りし
    modify_file が未捕捉 TTLibError/AttributeError となり、
    追加名の切断 (索引258・259 に対し追加名が不足・途中で
    切れる形) と名前索引の範囲外 (258・999・65535 で追加名
    なし) はグリフ名が黙って glyphNNNNN 化して出力された。
    追加名が空の形・長さ欄が実データを超える形も同様に
    glyphNNNNN 化し、索引が指さない追加名・内容末尾の余分
    バイトは保存時に黙って破棄され、追加名が標準名と重なる
    形は標準索引へ黙って正規化された。形式1.0・3.0 の
    固定長32Bを超える余分バイトも黙って破棄され、形式1.0
    で numGlyphs が標準名258件を超える形はグリフ順全体が
    cmap 由来の名へ黙って化けた。直接 TTFont の形式2.0 で
    extraNames が文字列・None・属性欠落・非文字列要素・
    256文字以上・latin-1 で書けない名、mapping が属性欠落・
    非文字列値・長すぎる値・latin-1 で書けない値は保存時に
    未捕捉 TypeError/AttributeError/ValueError/
    UnicodeEncodeError となり、extraNames の標準名・
    mapping の空文字列値は黙った正規化・glyphNNNNN 化、
    mapping の非辞書・非文字列キー・空キーは黙って無視
    された。

    形式別内容が切断・範囲外の post はグリフ名の解釈を
    信頼できず、補完すればグリフ名が黙って化けるため、
    構造として読めない入力として TH070 とする (仕様
    5.7.1.4節、compiler62〜75 と同扱い。新規診断コード
    なし)。判定する整合は、生形式2.0 の名前索引列が
    numGlyphs 件分あること、索引258以上が指す追加名
    (最大索引から定まる件数) が Pascal 文字列として
    厳密に読め空でなく標準名と重ならず、内容末尾に余分
    バイトが無いこと、生形式1.0・3.0 が固定長32Bである
    こと、形式1.0 の numGlyphs が258以下であること、
    実体化済み形式2.0 の extraNames が空でない
    255文字以下の latin-1 文字列の列で標準名と重ならず、
    mapping が空でない文字列キーから空でない255文字以下
    の latin-1 文字列への辞書であることである。形式4.0 の
    長さは compiler75、formatType の形・値は compiler72 が
    判定済みのため重ねない (形式が読めない形はそちらへ
    委ねる)。一方、重複したグリフ名・追加名 (システムの
    LiberationSerif 系4件に実在し、fontTools が # 連番で
    区別して保持する)、索引の重複、実体化済み extraNames
    の末尾でない未使用名 (保存時に保持される。末尾の
    未使用名は compiler90 で TH070)、空白・記号・
    latin-1 の非ASCII文字を含む追加名 (往復で保持される)、
    mapping による PostScript 名の付け替え自体は既存受理
    として維持する。形式1.0・3.0・4.0 の実体化済み
    extraNames/mapping は再コンパイルで使われないため
    判定しない。判定は open_input・make_plan・
    apply_modify・plan_bases (generate_payload 経由)・
    program_from_source の全入口で、glyphOrder を導出する
    metrics 検査や glyf を読む段より前に行い、make_plan
    後に壊された形や make_plan を経ない直接 apply_modify
    でも部分変更前に止める。未実体化の lazy 入力は生
    バイト列だけを見て post・hmtx を実体化しない
    (_table_state)。正常入力の生成バイトは不変である
    (システムの glyf フォント1,844件は形式2.0 が1,843件で
    全件名前索引列・追加名が厳密に読め末尾余分・空名・
    標準名との重なりは無く、形式3.0 の1件は長さ32B)。

    compiler90: reader が無い構築形と実体化後に formatType
    自体を変えた形のうち、実体化済み属性 (グリフ順・
    extraNames・mapping) から宣言形式で表せないことが
    証明できる形も同じ TH070 とする。実測 (是正前、3グリフ
    合成フォントの構築形・形式変更形とも全入口受理):
    形式1.0 でグリフ順が標準名列でない形は保存・再読込で
    全グリフ名が標準名へ化け cmap の指す名も変わった。
    形式4.0 で文字コードへ往復できない名 (foo・AB・
    A.swash・u1F600・uniFFFF・単独の H#1 等) は
    glyphNNNNN・H 等へ黙って化け、uniZZZZ 等の
    uni+非16進名は保存時に未捕捉 ValueError となった。
    形式2.0 で末尾の追加名がどのグリフからも使われない
    形は、保存した出力自体が末尾余分バイトとして本判定の
    生 post 検査に TH070 で弾かれる壊れた出力になり、
    mapping のキーがグリフ順に無い形は保存時に黙って
    破棄され、PostScript 名の重複が #連番形でない形
    (mapping で2グリフを同名へ寄せる・他グリフの名へ
    寄せる形) は再読込で後方が #連番へ黙って改名され、
    使われる追加名の索引が65,535を超える形は保存時に
    未捕捉 OverflowError となった。判定は、形式1.0 の
    グリフ順が標準名列の先頭 numGlyphs 件と一致すること、
    形式4.0 の各名が AGL 名・uniXXXX・glyphNNNNN
    (gid位置と一致)・重複の #連番形として文字コードへ
    往復すること (gid0 の .notdef は文字コード無し
    0xFFFF の慣用名として往復扱いする)、形式2.0 の
    mapping キーがグリフ順に含まれること・PostScript 名
    重複の再読込結果がグリフ順と一致すること・末尾の
    追加名が使われていること・使われる名前索引が
    65,535以下であることである。一方、mapping による
    付け替え自体 (PostScript 名が重複しない形)、末尾で
    ない未使用追加名・重複追加名 (保存・再読込で保持
    される)、重複 PostScript 名の #連番形、グリフ順が
    証明できない stub 形は既存受理として維持する。生
    post の欄・内容そのものが落ちた構築形 (末尾余分・
    numGlyphs 欄の不整合等で実体化済み属性が正常形と
    一致する形) は区別できないため残FAILとして維持する。

    compiler94: 名前を持たない形式3.0 の内部名不整合も
    同じ TH070 とする。実測 (是正前、3グリフ合成
    フォントの構築形・reader 残存の形式変更形・生形式
    3.0 へ手で置いたキャッシュ形とも全入口受理): 内部名
    foo・H/A 入替え・.notdef 以外の gid0 名・cmap 最小
    コードと合わない名 (Alpha のみ対応する H 等)・
    Unicode 対応の無いグリフのカスタム名は、保存・
    再読込で cmap から再導出される名 (H・A・.notdef・
    Alpha・glyphNNNNN 等) へ黙って化けた。判定は、
    証明済みグリフ順 (キャッシュ、無ければ
    post.glyphOrder 一時属性) が、Unicode cmap の最小
    コードから fontTools と同一規則で再導出される名列
    (AGL 名・uniXXXX・uXXXXX、対応なしは glyphNNNNN、
    gid0 は .notdef、同名の後方は .alt 連番。gid0 への
    対応と形式14 UVS は再導出へ寄与しない) と一致する
    ことである。cmap は実体化せず、生・未展開・辞書の
    各形から最小コードだけを集める。順が未導出の正常な
    一時状態 (post.glyphOrder=None・生形式3.0 で
    キャッシュ無し) は再導出名そのものになるため受理し、
    再導出名と一致する内部名の形式3.0 への変更形は
    正規の形式3.0 と区別できず名前も保持されるため
    既存受理として維持する。cmap の形・参照先が証明
    できない形は compiler80 の cmap 検査へ委ねる。
    """
    if "post" not in font:
        raise ModifyError(TH070, "必須テーブル post がない")
    table, raw = _table_state(font, "post")
    if raw is not None:
        if len(raw) < 32:
            raise ModifyError(
                TH070,
                f"post テーブル長 {len(raw)}B が固定ヘッダ長"
                "32B未満で構造として読めない")
        fixed = struct.unpack(">I", raw[:4])[0]
        if fixed in (0x00010000, 0x00030000):
            if len(raw) != 32:
                raise ModifyError(
                    TH070,
                    f"post テーブル長 {len(raw)}B が形式"
                    f"{fixed / 65536:.1f} の固定長32Bでなく"
                    "末尾余分バイトが保存時に黙って破棄され"
                    "構造として読めない")
            if fixed == 0x00010000:
                num_glyphs = _declared_num_glyphs(font)
                if num_glyphs is not None and num_glyphs > 258:
                    raise ModifyError(
                        TH070,
                        f"post 形式1.0 は標準名258件までしか"
                        f"表せず maxp.numGlyphs={num_glyphs} と"
                        "一致せず構造として読めない")
            elif fixed == 0x00030000:
                # compiler94: 生形式3.0 でも手で置かれた
                # キャッシュ順が再導出名と食い違う形は
                # 保存時に名が化ける。キャッシュが無い形は
                # 再導出名そのものになるため判定しない。
                order = getattr(font, "glyphOrder", None)
                if not isinstance(order, (list, tuple)) \
                        or any(not isinstance(name, str)
                               or not name for name in order) \
                        or len(set(order)) != len(order):
                    order = None
                _check_post_format3_names(
                    font, list(order) if order else None)
            return
        if fixed != 0x00020000:
            # 形式4.0 の長さは compiler75、読めない形式は
            # compiler72 の formatType 検査へ委ねる。
            return
        if len(raw) < 34:
            raise ModifyError(
                TH070,
                f"post テーブル長 {len(raw)}B で形式2.0 の"
                "numGlyphs 欄が切断され構造として読めない")
        post_num = struct.unpack(">H", raw[32:34])[0]
        index_end = 34 + 2 * post_num
        if len(raw) < index_end:
            raise ModifyError(
                TH070,
                f"post テーブル長 {len(raw)}B が形式2.0 の"
                f"名前索引列 {post_num} 件分 ({index_end}B) に"
                "不足し切断され構造として読めない")
        indices = struct.unpack(
            f">{post_num}H", raw[34:index_end]) if post_num else ()
        max_index = max(indices) if indices else 0
        need = max(0, max_index - 257)
        pos = index_end
        for _ in range(need):
            if pos >= len(raw):
                raise ModifyError(
                    TH070,
                    f"post 形式2.0 の追加名が切断され構造として"
                    f"読めない (名前索引最大 {max_index} に対し"
                    f"追加名 {need} 件が必要)")
            name_len = raw[pos]
            pos += 1
            if pos + name_len > len(raw):
                raise ModifyError(
                    TH070,
                    f"post 形式2.0 の追加名が切断され構造として"
                    f"読めない (名前索引最大 {max_index} に対し"
                    f"追加名 {need} 件が必要)")
            name = raw[pos:pos + name_len].decode("latin-1")
            pos += name_len
            if not name:
                raise ModifyError(
                    TH070,
                    "post 形式2.0 の追加名が空でグリフ名が"
                    "黙って化けるため構造として読めない")
            # compiler180 (F7): 追加名が標準名と同名の形は、保存時に
            # 標準索引へ正規化されてもグリフ名自体は同一に保たれる
            # (IPA フォント ipag/ipagp の '.null'/'CR' が実在し、
            # 層Bスイープで誤拒否となった)。名前が化ける形では
            # ないため既存受理へ改める (compiler62 の宣言修復と
            # 同型の名前保存的正規化)。重複名自体は glyphOrder
            # 検査が別途止める。
        if pos != len(raw):
            raise ModifyError(
                TH070,
                f"post テーブルに形式2.0 の内容の末尾余分"
                f"バイト {len(raw) - pos}B があり保存時に"
                "黙って破棄され構造として読めない")
        return
    if table is None:
        try:
            table = font["post"]
        except Exception as e:
            raise ModifyError(
                TH070,
                f"post テーブルが読めず構造として読めない: {e}"
            ) from e
    missing = object()
    fmt = getattr(table, "formatType", missing)
    if not isinstance(fmt, float) or fmt not in (1.0, 2.0, 3.0, 4.0):
        return            # formatType の形・値は compiler72 へ
    if fmt == 1.0:
        num_glyphs = _declared_num_glyphs(font)
        if num_glyphs is not None and num_glyphs > 258:
            raise ModifyError(
                TH070,
                f"post 形式1.0 は標準名258件までしか表せず "
                f"maxp.numGlyphs={num_glyphs} と一致せず"
                "構造として読めない")
        # compiler90: 形式1.0 のグリフ名は標準名列そのもので
        # あり、順が食い違う構築形・形式変更形は保存・再読込
        # で全グリフ名が黙って化ける。
        order = _materialized_glyph_order(font, table)
        if order is not None and num_glyphs is not None \
                and 1 <= num_glyphs <= 258 \
                and len(order) == num_glyphs:
            for gid, (name, standard) in enumerate(
                    zip(order, standardGlyphOrder)):
                if name != standard:
                    raise ModifyError(
                        TH070,
                        f"post 形式1.0 のグリフ順 gid={gid} の名 "
                        f"{name!r} が標準名 {standard!r} と一致せず"
                        "保存時にグリフ名が黙って化けるため"
                        "構造として読めない")
        return
    if fmt == 4.0:
        # compiler90: 形式4.0 のグリフ名は文字コード列であり、
        # 往復できない名の構築形・形式変更形は保存・再読込で
        # 黙って化けるか (uni+非16進名は) 未捕捉例外になる。
        num_glyphs = _declared_num_glyphs(font)
        order = _materialized_glyph_order(font, table)
        if order is not None and num_glyphs is not None \
                and 1 <= num_glyphs <= 65535 \
                and len(order) == num_glyphs:
            decoded = []
            for gid, name in enumerate(order):
                base = name.split("#")[0]
                if gid == 0 and name == ".notdef":
                    decoded.append(".notdef")
                    continue
                if base in _agl.AGL2UV:
                    code = _agl.AGL2UV[base]
                elif len(base) == 7 and base[:3] == "uni":
                    try:
                        code = int(base[3:], 16)
                    except ValueError:
                        raise ModifyError(
                            TH070,
                            f"post 形式4.0 のグリフ名 {name!r} が"
                            " uniXXXX (16進) 形式でなく保存時に"
                            "未捕捉例外となるため構造として"
                            "読めない") from None
                else:
                    code = 0xFFFF
                if code == 0xFFFF:
                    decoded.append(f"glyph{gid:05d}")
                elif code in _agl.UV2AGL:
                    decoded.append(_agl.UV2AGL[code])
                else:
                    decoded.append(f"uni{code:04X}")
            internal = _simulate_ps_name_mapping(decoded)
            for gid, (name, reloaded) in enumerate(
                    zip(order, internal)):
                if name != reloaded:
                    raise ModifyError(
                        TH070,
                        f"post 形式4.0 のグリフ順 gid={gid} の名 "
                        f"{name!r} が文字コードへ往復できず"
                        f"保存・再読込で {reloaded!r} へ黙って"
                        "化けるため構造として読めない")
        return
    if fmt == 3.0:
        # compiler94: 形式3.0 は名前を持たず、内部名が
        # cmap からの再導出名と食い違う構築形・形式変更形
        # は保存・再読込で名が黙って化ける。順未導出
        # (post.glyphOrder=None) は再導出名そのものになる。
        _check_post_format3_names(
            font, _materialized_glyph_order(font, table))
        return
    if fmt != 2.0:
        return

    def check_name(field, name):
        if not isinstance(name, str) or not name \
                or len(name) > 255:
            raise ModifyError(
                TH070,
                f"{field} のグリフ名 {name!r} が不正 "
                "(空でない255文字以下の文字列でなければ"
                "ならない)")
        try:
            name.encode("latin-1")
        except UnicodeEncodeError:
            raise ModifyError(
                TH070,
                f"{field} のグリフ名 {name!r} が latin-1 で"
                "書けず構造として読めない") from None

    extra_names = getattr(table, "extraNames", missing)
    if extra_names is missing:
        raise ModifyError(
            TH070, "post.extraNames がなく構造として読めない")
    if not isinstance(extra_names, (list, tuple)):
        raise ModifyError(
            TH070,
            f"post.extraNames={extra_names!r} がグリフ名の列で"
            "なく構造として読めない")
    # compiler133 系統C: 正常形は一括判定し、外れたら従来
    # ループが最初の不正と文面を決める。
    # compiler180 (F7): extraNames の標準名は名前保存的正規化
    # として受理する (生形式と同一境界)。
    if not (_names_latin1_short(extra_names)
            and "" not in extra_names):
        for name in extra_names:
            check_name("post.extraNames", name)
    mapping = getattr(table, "mapping", missing)
    if mapping is missing:
        raise ModifyError(
            TH070, "post.mapping がなく構造として読めない")
    if not isinstance(mapping, dict):
        raise ModifyError(
            TH070,
            f"post.mapping={mapping!r} が辞書でなく構造として"
            "読めない")
    for key, value in mapping.items():
        if not isinstance(key, str) or not key:
            raise ModifyError(
                TH070,
                f"post.mapping のキー {key!r} が不正 "
                "(空でない文字列でなければならない)")
        check_name("post.mapping", value)
    # compiler90: 構築形・形式変更形の mapping/extraNames と
    # グリフ順の不整合 (保存時の黙った破棄・改名・未捕捉例外
    # と、出力自体が末尾余分で再入力 TH070 になる形) を止める。
    # グリフ順が証明できない stub 形は判定しない。
    num_glyphs = _declared_num_glyphs(font)
    order = _materialized_glyph_order(font, table)
    if order is None or num_glyphs is None \
            or not (1 <= num_glyphs <= 65535) \
            or len(order) != num_glyphs:
        return
    order_set = set(order)
    for key in mapping:
        if key not in order_set:
            raise ModifyError(
                TH070,
                f"post.mapping のキー {key!r} がグリフ順に無く"
                "保存時に黙って破棄されるため構造として"
                "読めない")
    ps_names = [mapping.get(name, name) for name in order]
    if len(set(ps_names)) != len(ps_names) \
            and _simulate_ps_name_mapping(ps_names) != order:
        seen_ps = set()
        duplicated = next(
            name for name in ps_names
            if name in seen_ps or seen_ps.add(name))
        raise ModifyError(
            TH070,
            f"post 形式2.0 の PostScript 名 {duplicated!r} が"
            "重複し #連番形のグリフ順と一致せず保存・再読込で"
            "グリフ名が黙って改名されるため構造として読めない")
    # 使われる名前索引の溢れ (保存時の未捕捉 OverflowError)。
    # fontTools は最後の出現を使う
    extra_index = {name: pos for pos, name
                   in enumerate(extra_names)}
    appended = 0
    # compiler133 系統C: 索引が上限へ届き得ない件数では、
    # 追加名の件数を集合演算で数える (溢れる形は従来ループ
    # が最初の溢れと文面を決める)。
    if 258 + len(extra_names) + len(ps_names) <= 65535:
        ps_set = set(ps_names)
        appended = len(ps_set - extra_index.keys()
                       - _POST_STANDARD_NAMES)
        if extra_names and not appended \
                and extra_names[-1] not in ps_set:
            raise ModifyError(
                TH070,
                f"post 形式2.0 の末尾の追加名 {extra_names[-1]!r} が"
                "どのグリフからも使われず保存した出力が末尾余分"
                "バイトとして再入力で弾かれるため構造として"
                "読めない")
        return
    appended_index = {}
    for ps_name in ps_names:
        if ps_name in extra_index:
            index = 258 + extra_index[ps_name]
        elif ps_name in _POST_STANDARD_NAMES:
            continue
        elif ps_name in appended_index:
            index = appended_index[ps_name]
        else:
            index = 258 + len(extra_names) + appended
            appended_index[ps_name] = index
            appended += 1
        if index > 65535:
            raise ModifyError(
                TH070,
                f"post 形式2.0 の追加名 {ps_name!r} の名前索引 "
                f"{index} が uint16 上限 65535 を超え保存時に"
                "未捕捉例外となるため構造として読めない")
    # 付け替え先等の新しい追加名が後ろへ付く形では元の末尾も
    # 再読込で読まれるため、追加が無く末尾が未使用の形だけ止める。
    if extra_names and not appended \
            and extra_names[-1] not in set(ps_names):
        raise ModifyError(
            TH070,
            f"post 形式2.0 の末尾の追加名 {extra_names[-1]!r} が"
            "どのグリフからも使われず保存した出力が末尾余分"
            "バイトとして再入力で弾かれるため構造として"
            "読めない")


def _check_post_raw_reader(font: TTFont) -> None:
    """reader に残る生 post の宣言・内容不整合を TH070 とする
    (compiler89。判定本体は compiler87・88 の
    generate._check_post_num_glyphs_raw と同一境界)。

    compiler72・75・76 は未実体化の生 post の formatType・
    固定ヘッダ長、形式2.0 の numGlyphs 欄・形式4.0 の長さ、
    形式別内容 (形式1.0・3.0 の固定長、形式2.0 の名前索引列・
    追加名・末尾余分バイト) を判定するが、post を先に
    実体化すると欄・余分バイトの情報が落ちる。compiler87・88
    はソース・生成経路 (program_from_source・
    generate_payload・extract_outline・cap_height_ref) で
    reader に残る生 post を読んでこの evasion を止めたが、
    直接 Payload 経路 (plan_bases・make_plan・apply_modify)
    はその判定を通らず残FAILだった。実測 (是正前、3グリフ
    合成フォントで post 実体化済み・reader 残存形): 形式2.0
    numGlyphs=4、形式2.0 末尾余分1B・未使用追加名、形式1.0・
    3.0 長さ33B、形式4.0 長さ違い (4件分) は plan_bases・
    make_plan・apply_modify (make_plan 迂回) を全て受理し、
    保存まで通ってグリフ順3件のまま黙って正規化された
    (未実体化では既存 TH070)。小さい側の形式2.0 numGlyphs=2
    や追加名切断・空名・標準名重なりは実体化済み属性側の
    既存判定で TH070 であった。

    reader が残る形では生 post 全体がまだ読めるため、実体化の
    有無で結果が変わる形として区別できる。本判定はその形を
    既存コード TH070 (新規診断なし、文面も compiler72・75・76
    と同一) で、open_input・plan_bases・make_plan・
    apply_modify の部分変更前に止める。generate 側の同名判定は
    本関数へ委譲し、ソース・生成経路と同一境界を保つ。
    reader が無い構築形、実体化後に formatType 自体を変えた形
    は本判定では証明できないため判定しないが、宣言形式で
    表せないことが実体化済み属性から証明できる形は
    compiler90・94 で _check_post_content が TH070 とする
    (実体化済み属性が正常形と一致する形と、再導出名と
    一致する内部名の形式3.0 への変更形は区別できず
    既存受理維持)。WOFF 等の
    flavor 形、生 post が読めない形も本判定では判定しない
    (flavor・sfntVersion の容器宣言自体は compiler91 で
    _check_container_declaration が Modify 全入口で TH070
    とし、抽出・CapHeight の WOFF 既存受理だけが残る)。
    正常入力では生宣言・内容が
    一致するため何もせず、生成バイトは不変である。post を
    実体化せず reader 位置も戻す。
    """
    try:
        if "post" not in font:
            return
    except Exception:
        return
    if getattr(font, "flavor", None):
        return    # WOFF 等は reader の生バイトが圧縮形で読めない
    reader = getattr(font, "reader", None)
    entry = getattr(reader, "tables", {}).get("post") \
        if reader is not None else None
    if entry is None:
        return
    length = getattr(entry, "length", None)
    offset = getattr(entry, "offset", None)
    if isinstance(length, bool) or not isinstance(length, int) \
            or isinstance(offset, bool) \
            or not isinstance(offset, int) \
            or length < 0 or offset < 0:
        return
    try:
        pos = reader.file.tell()
        try:
            reader.file.seek(offset)
            prefix = reader.file.read(min(34, length))
        finally:
            reader.file.seek(pos)
    except Exception:
        return
    if len(prefix) != min(34, length):
        return
    raw_format = struct.unpack(">I", prefix[:4])[0] \
        if length >= 4 else None
    tables = getattr(font, "tables", None)
    post_table = tables.get("post") \
        if isinstance(tables, dict) else None
    if post_table is not None and raw_format is not None:
        fmt = getattr(post_table, "formatType", None)
        if fmt != raw_format / 65536:
            return    # 形式変換の編集と区別できない (残FAIL)
    if length < 32:
        raise ModifyError(
            TH070,
            f"post テーブル長 {length}B が固定ヘッダ長"
            "32B未満で構造として読めない")
    if raw_format not in (0x00010000, 0x00020000, 0x00030000,
                          0x00040000):
        raise ModifyError(
            TH070,
            f"post.formatType={raw_format / 65536!r} が不正 "
            "(1.0・2.0・3.0・4.0 のいずれかでなければ"
            "ならない)")
    num_glyphs = _declared_num_glyphs(font)
    if num_glyphs is not None \
            and not (1 <= num_glyphs <= 65535):
        num_glyphs = None    # maxp の形自体は compiler75 の担当
    if raw_format in (0x00010000, 0x00030000):
        if length != 32:
            raise ModifyError(
                TH070,
                f"post テーブル長 {length}B が形式"
                f"{raw_format / 65536:.1f} の固定長32Bでなく"
                "末尾余分バイトが保存時に黙って破棄され"
                "構造として読めない")
        if raw_format == 0x00010000 and num_glyphs is not None \
                and num_glyphs > 258:
            raise ModifyError(
                TH070,
                f"post 形式1.0 は標準名258件までしか表せず "
                f"maxp.numGlyphs={num_glyphs} と一致せず"
                "構造として読めない")
        return
    if raw_format == 0x00040000:
        if num_glyphs is not None:
            expected = 32 + 2 * num_glyphs
            if length != expected:
                raise ModifyError(
                    TH070,
                    f"post テーブル長 {length}B が形式4.0・"
                    f"maxp.numGlyphs={num_glyphs} から定まる"
                    f"{expected}B と一致せず"
                    "構造として読めない")
        return
    # 形式2.0: numGlyphs 欄・名前索引列・追加名・末尾余分。
    if length < 34:
        raise ModifyError(
            TH070,
            f"post テーブル長 {length}B で形式2.0 の"
            "numGlyphs 欄が切断され構造として読めない")
    post_num = struct.unpack(">H", prefix[32:34])[0]
    if num_glyphs is not None and post_num != num_glyphs:
        raise ModifyError(
            TH070,
            f"post.numGlyphs={post_num} が "
            f"maxp.numGlyphs={num_glyphs} と一致せず"
            "構造として読めない")
    index_end = 34 + 2 * post_num
    if length < index_end:
        raise ModifyError(
            TH070,
            f"post テーブル長 {length}B が形式2.0 の"
            f"名前索引列 {post_num} 件分 ({index_end}B) に"
            "不足し切断され構造として読めない")
    try:
        pos = reader.file.tell()
        try:
            reader.file.seek(offset)
            raw = reader.file.read(length)
        finally:
            reader.file.seek(pos)
    except Exception:
        return
    if len(raw) != length:
        return        # 生 post が読めない形は証明できない
    indices = struct.unpack(
        f">{post_num}H", raw[34:index_end]) if post_num else ()
    max_index = max(indices) if indices else 0
    need = max(0, max_index - 257)
    pos = index_end
    for _ in range(need):
        if pos >= len(raw) or pos + 1 + raw[pos] > len(raw):
            raise ModifyError(
                TH070,
                f"post 形式2.0 の追加名が切断され構造として"
                f"読めない (名前索引最大 {max_index} に対し"
                f"追加名 {need} 件が必要)")
        name_len = raw[pos]
        name = raw[pos + 1:pos + 1 + name_len].decode("latin-1")
        pos += 1 + name_len
        if not name:
            raise ModifyError(
                TH070,
                "post 形式2.0 の追加名が空でグリフ名が"
                "黙って化けるため構造として読めない")
        # compiler180 (F7): 追加名=標準名は名前保存的正規化として
        # 受理する (_check_post_content と同一境界)。
    if pos != len(raw):
        raise ModifyError(
            TH070,
            f"post テーブルに形式2.0 の内容の末尾余分"
            f"バイト {len(raw) - pos}B があり保存時に"
            "黙って破棄され構造として読めない")


def _check_reverse_glyph_order(font: TTFont, order,
                               label: str) -> None:
    """逆引きキャッシュ _reverseGlyphOrderDict の陳腐化を
    TH070 で止める (compiler79)。

    fontTools は cmap 等の再コンパイルで名前 -> gid の
    逆引きキャッシュをそのまま使う。glyphOrder を
    setGlyphOrder を経ずに代入・その場書換えすると
    キャッシュが古い対応のまま残り、実測では cmap を
    実体化したうえで H/A を入れ替えた形が全入口を
    素通りし、保存・再読込で U+0041/U+0048 の指す
    グリフが黙って入れ替わった。改名形も、名前で引く
    テーブルと gid で保持される対応のどちらが正か
    定まらない。手で置いた値違い・欠落・余分・bool/
    float/文字列値・辞書でない形も、黙った入れ替わり
    か保存時の未捕捉 TypeError となった。キャッシュは
    glyphOrder から一意に定まる派生値であり、正規の
    構築 (getReverseGlyphMap) と setGlyphOrder (削除)
    では常に完全一致か不在であるため、不一致は修復
    せず構造として読めない入力として TH070 とする
    (仕様5.7.1.4節、compiler62〜78 と同扱い。新規
    診断コードなし)。グリフ順がまだ導出されておらず
    証明できない形 (lazy 未キャッシュ、post 形式3.0
    の一時属性 None) にキャッシュだけがある形も、
    正規の構築では順のキャッシュが先に立つため生じ
    得ず、実体化して確かめる代わりに TH070 とする
    (lazy 入力を実体化しない)。キャッシュ不在と
    完全一致は従来どおり受理し、生成バイトは不変。
    """
    missing = object()
    reverse = getattr(font, "_reverseGlyphOrderDict", missing)
    if reverse is missing:
        return
    if order is None:
        raise ModifyError(
            TH070,
            "_reverseGlyphOrderDict があるが glyphOrder が"
            "導出されておらず対応を証明できず構造として"
            "読めない")
    if not isinstance(reverse, dict):
        raise ModifyError(
            TH070,
            f"_reverseGlyphOrderDict={reverse!r} が辞書で"
            "なく構造として読めない")
    if len(reverse) != len(order):
        raise ModifyError(
            TH070,
            f"_reverseGlyphOrderDict 件数 {len(reverse)} が "
            f"{label} 件数 {len(order)} と一致せず陳腐化して"
            "おり構造として読めない")
    for gid, name in enumerate(order):
        value = reverse.get(name, missing)
        if value is missing or not isinstance(value, int) \
                or isinstance(value, bool) or value != gid:
            shown = "なし" if value is missing else repr(value)
            raise ModifyError(
                TH070,
                f"_reverseGlyphOrderDict[{name!r}]={shown} "
                f"が {label} の gid={gid} と一致せず陳腐化"
                "しており構造として読めない")


# cmap サブテーブル形式のうち、fontTools が再コンパイルでき
# 参照先 gid を証明できる形式 (compiler80)。形式8・10 と
# 未知形式は fontTools が cmap 辞書を持たず、保存時に未捕捉
# AttributeError となるため TH070 とする。
_CMAP_FORMATS = (0, 2, 4, 6, 12, 13, 14)
_CMAP_HEADER_LEN = {0: 6, 2: 6, 4: 6, 6: 6, 12: 16, 13: 16, 14: 10}
_CMAP_MAX_KEY = {0: 0xFF, 2: 0xFFFF, 4: 0xFFFF, 6: 0xFFFF,
                 12: 0x10FFFF, 13: 0x10FFFF}


def _cmap_num_glyphs(font: TTFont, order) -> int:
    """cmap 参照先判定に使うグリフ数 (証明できなければ TH070)。"""
    num = len(order) if order is not None \
        else _declared_num_glyphs(font)
    if isinstance(num, bool) or not isinstance(num, int) \
            or not (1 <= num <= 65535):
        raise ModifyError(
            TH070,
            f"cmap の参照先を証明できず maxp.numGlyphs={num!r} "
            "が不正で構造として読めない")
    return num


def _check_cmap_raw_subtable(chunk: bytes, num_glyphs: int,
                             label: str) -> None:
    """生 cmap サブテーブル1件の参照先 gid を TH070 で止める
    (compiler80)。chunk はサブテーブル先頭から cmap 末尾まで
    で、長さ欄で切り取る。gid=0 (.notdef・欠落) は従来どおり
    受理する。"""
    if len(chunk) < 2:
        raise ModifyError(
            TH070, f"{label} が切断され構造として読めない")
    fmt = struct.unpack(">H", chunk[:2])[0]
    if fmt not in _CMAP_FORMATS:
        raise ModifyError(
            TH070,
            f"{label} 形式{fmt} は参照先を証明できず構造として"
            "読めない")
    label = f"{label} 形式{fmt}"
    if fmt in (12, 13):
        if len(chunk) < 16:
            raise ModifyError(
                TH070, f"{label} が切断され構造として読めない")
        length = struct.unpack(">I", chunk[4:8])[0]
    elif fmt == 14:
        if len(chunk) < 10:
            raise ModifyError(
                TH070, f"{label} が切断され構造として読めない")
        length = struct.unpack(">I", chunk[2:6])[0]
    else:
        if len(chunk) < 6:
            raise ModifyError(
                TH070, f"{label} が切断され構造として読めない")
        length = struct.unpack(">H", chunk[2:4])[0]
    if length < _CMAP_HEADER_LEN[fmt] or length > len(chunk):
        raise ModifyError(
            TH070,
            f"{label} サブテーブル長 {length}B が切断され構造"
            "として読めない")
    chunk = chunk[:length]

    def check_gid(gid: int, code: int) -> None:
        if gid and gid >= num_glyphs:
            raise ModifyError(
                TH070,
                f"{label} の参照先 gid={gid} (コード {code:#x}) "
                f"が maxp.numGlyphs={num_glyphs} の範囲外で"
                "構造として読めない")

    if fmt == 0:
        if length != 262:
            raise ModifyError(
                TH070,
                f"{label} サブテーブル長 {length}B が固定長262B"
                "でなく構造として読めない")
        for code, gid in enumerate(chunk[6:]):
            check_gid(gid, code)
    elif fmt == 2:
        if length < 6 + 512 + 8:
            raise ModifyError(
                TH070, f"{label} が切断され構造として読めない")
        keys = struct.unpack(">256H", chunk[6:518])
        if any(key % 8 for key in keys):
            raise ModifyError(
                TH070,
                f"{label} の subHeaderKeys が8の倍数でなく"
                "参照先を証明できず構造として読めない")
        count = max(keys) // 8 + 1
        if length < 518 + 8 * count:
            raise ModifyError(
                TH070, f"{label} が切断され構造として読めない")
        for i in range(count):
            first, entries, delta, range_offset = struct.unpack(
                ">HHhH", chunk[518 + 8 * i:526 + 8 * i])
            if first + entries > 256:
                raise ModifyError(
                    TH070,
                    f"{label} の subHeader{i} の範囲 "
                    f"{first}..{first + entries - 1} が1バイト"
                    "範囲外で構造として読めない")
            if not entries:
                continue
            start = 518 + 8 * i + 6 + range_offset
            if start + 2 * entries > length:
                raise ModifyError(
                    TH070,
                    f"{label} の subHeader{i} の "
                    "glyphIndexArray が切断され構造として"
                    "読めない")
            words = struct.unpack(
                f">{entries}H", chunk[start:start + 2 * entries])
            for j, word in enumerate(words):
                gid = 0 if not word else (word + delta) & 0xFFFF
                check_gid(gid, first + j)
    elif fmt == 4:
        if length < 14 or length % 2:
            raise ModifyError(
                TH070, f"{label} が切断され構造として読めない")
        seg_count_x2 = struct.unpack(">H", chunk[6:8])[0]
        if not seg_count_x2 or seg_count_x2 % 2:
            raise ModifyError(
                TH070,
                f"{label} の segCountX2={seg_count_x2} が不正で"
                "構造として読めない")
        seg_count = seg_count_x2 // 2
        if length < 16 + 8 * seg_count:
            raise ModifyError(
                TH070, f"{label} が切断され構造として読めない")
        end_codes = struct.unpack(
            f">{seg_count}H", chunk[14:14 + 2 * seg_count])
        start_codes = struct.unpack(
            f">{seg_count}H",
            chunk[16 + 2 * seg_count:16 + 4 * seg_count])
        deltas = struct.unpack(
            f">{seg_count}h",
            chunk[16 + 4 * seg_count:16 + 6 * seg_count])
        range_offsets = struct.unpack(
            f">{seg_count}H",
            chunk[16 + 6 * seg_count:16 + 8 * seg_count])
        glyph_array = chunk[16 + 8 * seg_count:]
        words = struct.unpack(
            f">{len(glyph_array) // 2}H", glyph_array) \
            if glyph_array else ()
        if start_codes[-1] != 0xFFFF or end_codes[-1] != 0xFFFF:
            raise ModifyError(
                TH070,
                f"{label} の最終セグメントが 0xffff..0xffff "
                "でなく末尾の対応が黙って捨てられ構造として"
                "読めない")
        for i in range(seg_count):
            start, end = start_codes[i], end_codes[i]
            delta, range_offset = deltas[i], range_offsets[i]
            if start > end or (i and start <= end_codes[i - 1]):
                raise ModifyError(
                    TH070,
                    f"{label} のセグメント{i} の範囲 "
                    f"{start:#x}..{end:#x} が不正または重なり"
                    "構造として読めない")
            if not range_offset:
                for code in range(start, end + 1):
                    check_gid((code + delta) & 0xFFFF, code)
            else:
                if range_offset % 2:
                    raise ModifyError(
                        TH070,
                        f"{label} のセグメント{i} の "
                        f"idRangeOffset={range_offset} が奇数で"
                        "構造として読めない")
                first_index = range_offset // 2 + i - seg_count
                last_index = first_index + (end - start)
                if first_index < 0 or last_index >= len(words):
                    raise ModifyError(
                        TH070,
                        f"{label} のセグメント{i} の "
                        "glyphIndexArray 参照が範囲外で構造"
                        "として読めない")
                for j in range(end - start + 1):
                    word = words[first_index + j]
                    gid = 0 if not word \
                        else (word + delta) & 0xFFFF
                    check_gid(gid, start + j)
    elif fmt == 6:
        if length < 10:
            raise ModifyError(
                TH070, f"{label} が切断され構造として読めない")
        first, entries = struct.unpack(">HH", chunk[6:10])
        if first + entries > 0x10000:
            raise ModifyError(
                TH070,
                f"{label} の範囲 {first:#x}.."
                f"{first + entries - 1:#x} がBMP範囲外で構造"
                "として読めない")
        if length < 10 + 2 * entries:
            raise ModifyError(
                TH070, f"{label} が切断され構造として読めない")
        words = struct.unpack(
            f">{entries}H", chunk[10:10 + 2 * entries]) \
            if entries else ()
        for j, gid in enumerate(words):
            check_gid(gid, first + j)
    elif fmt in (12, 13):
        n_groups = struct.unpack(">I", chunk[12:16])[0]
        if length != 16 + 12 * n_groups:
            raise ModifyError(
                TH070,
                f"{label} サブテーブル長 {length}B が "
                f"nGroups={n_groups} から定まる"
                f"{16 + 12 * n_groups}B と一致せず構造として"
                "読めない")
        prev_end = -1
        for i in range(n_groups):
            start, end, gid = struct.unpack(
                ">III", chunk[16 + 12 * i:28 + 12 * i])
            if start > end or end > 0x10FFFF or start <= prev_end:
                raise ModifyError(
                    TH070,
                    f"{label} のグループ{i} の範囲 "
                    f"{start:#x}..{end:#x} が不正または重なり"
                    "構造として読めない")
            prev_end = end
            max_gid = gid if fmt == 13 else gid + (end - start)
            if max_gid and max_gid >= num_glyphs:
                raise ModifyError(
                    TH070,
                    f"{label} の参照先 gid={gid}..{max_gid} "
                    f"(コード {start:#x}..{end:#x}) が "
                    f"maxp.numGlyphs={num_glyphs} の範囲外で"
                    "構造として読めない")
    else:  # fmt == 14
        n_records = struct.unpack(">I", chunk[6:10])[0]
        if length < 10 + 11 * n_records:
            raise ModifyError(
                TH070, f"{label} が切断され構造として読めない")
        for i in range(n_records):
            pos = 10 + 11 * i
            selector = int.from_bytes(chunk[pos:pos + 3], "big")
            if selector > 0x10FFFF:
                raise ModifyError(
                    TH070,
                    f"{label} の varSelector={selector:#x} が"
                    "範囲外で構造として読めない")
            default_offset, non_default_offset = struct.unpack(
                ">II", chunk[pos + 3:pos + 11])
            if default_offset:
                if default_offset < 10 \
                        or default_offset + 4 > length:
                    raise ModifyError(
                        TH070,
                        f"{label} の defaultUVSOffset が範囲外で"
                        "構造として読めない")
                count = struct.unpack(
                    ">I", chunk[default_offset:
                                default_offset + 4])[0]
                if default_offset + 4 + 4 * count > length:
                    raise ModifyError(
                        TH070,
                        f"{label} の default UVS 範囲が切断され"
                        "構造として読めない")
                for j in range(count):
                    rec = default_offset + 4 + 4 * j
                    uv = int.from_bytes(chunk[rec:rec + 3], "big")
                    if uv + chunk[rec + 3] > 0x10FFFF:
                        raise ModifyError(
                            TH070,
                            f"{label} の default UVS 範囲 "
                            f"{uv:#x}..{uv + chunk[rec + 3]:#x} "
                            "が範囲外で構造として読めない")
            if non_default_offset:
                if non_default_offset < 10 \
                        or non_default_offset + 4 > length:
                    raise ModifyError(
                        TH070,
                        f"{label} の nonDefaultUVSOffset が範囲外"
                        "で構造として読めない")
                count = struct.unpack(
                    ">I", chunk[non_default_offset:
                                non_default_offset + 4])[0]
                if non_default_offset + 4 + 5 * count > length:
                    raise ModifyError(
                        TH070,
                        f"{label} の non-default UVS 対応が切断"
                        "され構造として読めない")
                for j in range(count):
                    rec = non_default_offset + 4 + 5 * j
                    uv = int.from_bytes(chunk[rec:rec + 3], "big")
                    if uv > 0x10FFFF:
                        raise ModifyError(
                            TH070,
                            f"{label} の UV={uv:#x} が範囲外で"
                            "構造として読めない")
                    gid = struct.unpack(
                        ">H", chunk[rec + 3:rec + 5])[0]
                    check_gid(gid, uv)


def _check_cmap_raw(raw, num_glyphs: int) -> None:
    """生 cmap テーブル全体の参照先 gid を TH070 で止める
    (compiler80)。lazy テーブルを実体化しない。"""
    if not isinstance(raw, (bytes, bytearray)):
        raise ModifyError(
            TH070, "cmap テーブルがバイト列でなく構造として読めない")
    raw = bytes(raw)
    if len(raw) < 4:
        raise ModifyError(
            TH070,
            f"cmap テーブル長 {len(raw)}B が切断され構造として"
            "読めない")
    _version, n_tables = struct.unpack(">HH", raw[:4])
    # compiler180 (F7): cmap 版数は OpenType 仕様で 0 固定であり、
    # 非0のまま保持すると出力 cmap も非0の不正形になる (固定
    # コーパス M12/M24 で黙った破損出力として実測)。参照先と
    # 無関係な欄として既存受理を維持していた compiler80 の
    # 境界をここだけ改め、構造として読めない入力として止める。
    if _version != 0:
        raise ModifyError(
            TH070,
            f"cmap 版数 {_version} が不正 (0 でなければならない) "
            "で構造として読めない")
    if 4 + 8 * n_tables > len(raw):
        raise ModifyError(
            TH070,
            f"cmap テーブル長 {len(raw)}B に対しサブテーブル"
            f"記録 {n_tables} 件が切断され構造として読めない")
    seen_offsets = set()
    for i in range(n_tables):
        platform, encoding, offset = struct.unpack(
            ">HHI", raw[4 + 8 * i:12 + 8 * i])
        if offset < 4 + 8 * n_tables or offset >= len(raw):
            raise ModifyError(
                TH070,
                f"cmap サブテーブル記録{i} の offset={offset} が"
                "範囲外で構造として読めない")
        if offset in seen_offsets:
            continue    # 同一サブテーブルの共有記録
        seen_offsets.add(offset)
        _check_cmap_raw_subtable(
            raw[offset:], num_glyphs,
            f"cmap サブテーブル (platform={platform}, "
            f"encoding={encoding})")


def _check_cmap_dict(fmt: int, cmap: dict, order_set: set,
                     label: str) -> None:
    """実体化済み cmap 辞書のキー形と参照先名を TH070 で
    止める (compiler80)。"""
    max_key = _CMAP_MAX_KEY[fmt]
    # compiler133 系統C: 正確型 dict の正常形は一括判定する
    # (キーの正確 int・範囲、値の正確 str・順への包含)。
    # どれか外れたら従来ループが最初の不正と文面を決める。
    if type(cmap) is dict:
        if not cmap:
            return
        if set(map(type, cmap)) == {int} \
                and 0 <= min(cmap) and max(cmap) <= max_key \
                and set(map(type, cmap.values())) == {str} \
                and set(cmap.values()) <= order_set:
            if fmt == 6 and max(cmap) - min(cmap) + 1 > 0xFFFF:
                raise ModifyError(
                    TH070,
                    f"{label} のコード範囲 {min(cmap):#x}.."
                    f"{max(cmap):#x} が entryCount 欄へ書けず構造"
                    "として読めない")
            return
    min_key = max_key_seen = None
    track_range = fmt == 6   # compiler131: 範囲は形式6だけが使う
    for code, name in cmap.items():
        if type(code) is not int and (
                isinstance(code, bool)
                or not isinstance(code, int)) \
                or not (0 <= code <= max_key):
            raise ModifyError(
                TH070,
                f"{label} のキー {code!r} が不正 "
                f"(0..{max_key:#x} の整数でなければならない) "
                "で構造として読めない")
        if not isinstance(name, str) or name not in order_set:
            raise ModifyError(
                TH070,
                f"{label} の参照先グリフ名 {name!r} "
                f"(コード {code:#x}) が glyphOrder になく"
                "構造として読めない")
        if track_range:
            min_key = code if min_key is None \
                else min(min_key, code)
            max_key_seen = code if max_key_seen is None \
                else max(max_key_seen, code)
    if fmt == 6 and min_key is not None \
            and max_key_seen - min_key + 1 > 0xFFFF:
        raise ModifyError(
            TH070,
            f"{label} のコード範囲 {min_key:#x}.."
            f"{max_key_seen:#x} が entryCount 欄へ書けず構造"
            "として読めない")


def _check_cmap_uvs(uvs_dict: dict, order_set: set,
                    label: str) -> None:
    """実体化済み形式14 uvsDict の形と参照先名を TH070 で
    止める (compiler80)。"""
    for selector, entries in uvs_dict.items():
        if isinstance(selector, bool) \
                or not isinstance(selector, int) \
                or not (0 <= selector <= 0x10FFFF):
            raise ModifyError(
                TH070,
                f"{label} の uvsDict キー {selector!r} が不正で"
                "構造として読めない")
        if not isinstance(entries, (list, tuple)):
            raise ModifyError(
                TH070,
                f"{label} の uvsDict[{selector:#x}] が列でなく"
                "構造として読めない")
        for entry in entries:
            if not isinstance(entry, (list, tuple)) \
                    or len(entry) != 2:
                raise ModifyError(
                    TH070,
                    f"{label} の uvsDict 項目 {entry!r} が"
                    "(UV, グリフ名) 対でなく構造として読めない")
            uv, name = entry
            if isinstance(uv, bool) or not isinstance(uv, int) \
                    or not (0 <= uv <= 0x10FFFF):
                raise ModifyError(
                    TH070,
                    f"{label} の UV={uv!r} が不正で構造として"
                    "読めない")
            if name is not None and (not isinstance(name, str)
                                     or name not in order_set):
                raise ModifyError(
                    TH070,
                    f"{label} の参照先グリフ名 {name!r} "
                    f"(UV {uv:#x}) が glyphOrder になく構造"
                    "として読めない")


def _check_cmap_materialized(font: TTFont, table, order) -> None:
    """実体化済み cmap テーブルの参照先を TH070 で止める
    (compiler80)。

    サブテーブルは、未展開の生データ (data) を保持する形と
    展開済み cmap 辞書 (形式14は uvsDict) の形がある。前者は
    生バイト列として、後者は参照先名がグリフ順にあることで
    判定する。属性は __dict__ から直接読む: getattr は
    fontTools の遅延展開を起こし、バイト保持を壊すためである。
    DefaultTable へ生バイト列を入れた形 (fullfont 等の構築
    経路) も生 cmap として判定する。
    """
    missing = object()
    table_dict = getattr(table, "__dict__", None)
    if not isinstance(table_dict, dict):
        raise ModifyError(
            TH070, "cmap テーブルが構造として読めない")
    if not isinstance(table, table__c_m_a_p):
        raw = table_dict.get("data", missing)
        if "tables" not in table_dict \
                and isinstance(raw, (bytes, bytearray)):
            _check_cmap_raw(raw, _cmap_num_glyphs(font, order))
            return
        raise ModifyError(
            TH070,
            "cmap テーブルがサブテーブル列でも生バイト列でも"
            "なく構造として読めない")
    if "data" in table_dict:
        raise ModifyError(
            TH070,
            "cmap.data がサブテーブル列と併存し保存時に黙って"
            "無視され構造として読めない")
    version = table_dict.get("tableVersion", missing)
    # compiler180 (F7): 実体化形も版数0固定 (生形式と同一境界)。
    if isinstance(version, bool) or not isinstance(version, int) \
            or version != 0:
        raise ModifyError(
            TH070,
            f"cmap.tableVersion="
            f"{'なし' if version is missing else repr(version)} "
            "が不正 (0 でなければならない) で構造として"
            "読めない")
    subtables = table_dict.get("tables", missing)
    if not isinstance(subtables, list):
        raise ModifyError(
            TH070,
            "cmap.tables が列でなく構造として読めない")

    # (種別, 形式, ラベル, 生チャンク|cmap辞書, サブテーブル辞書)
    states = []
    for index, subtable in enumerate(subtables):
        sub_dict = getattr(subtable, "__dict__", None)
        if not isinstance(sub_dict, dict):
            raise ModifyError(
                TH070,
                f"cmap サブテーブル{index} が構造として読めない")
        fmt = sub_dict.get("format", missing)
        if isinstance(fmt, bool) or not isinstance(fmt, int) \
                or fmt not in _CMAP_FORMATS:
            raise ModifyError(
                TH070,
                f"cmap サブテーブル{index} 形式{fmt!r} は"
                "参照先を証明できず構造として読めない")
        if not isinstance(subtable, cmap_classes[fmt]):
            raise ModifyError(
                TH070,
                f"cmap サブテーブル{index} の形式{fmt} と"
                "クラスが一致せず保存時に化けるため構造として"
                "読めない")
        label = f"cmap サブテーブル{index} 形式{fmt}"
        for field in ("platformID", "platEncID"):
            value = sub_dict.get(field, missing)
            if isinstance(value, bool) \
                    or not isinstance(value, int) \
                    or not (0 <= value <= 0xFFFF):
                raise ModifyError(
                    TH070,
                    f"{label} の {field}={value!r} が不正で"
                    "構造として読めない")
        language = sub_dict.get("language", missing)
        max_language = 0xFFFFFFFF if fmt in (12, 13) else 0xFFFF
        if not (fmt == 14 and language is None) and (
                isinstance(language, bool)
                or not isinstance(language, int)
                or not (0 <= language <= max_language)):
            raise ModifyError(
                TH070,
                f"{label} の language={language!r} が不正で"
                "構造として読めない")
        data = sub_dict.get("data", missing)
        if data is missing:
            raise ModifyError(
                TH070,
                f"{label} に data がなく構造として読めない")
        if data:
            if not isinstance(data, (bytes, bytearray)):
                raise ModifyError(
                    TH070,
                    f"{label} の data がバイト列でなく構造として"
                    "読めない")
            if "cmap" in sub_dict or "uvsDict" in sub_dict:
                raise ModifyError(
                    TH070,
                    f"{label} の data と cmap 辞書が併存し"
                    "どちらが正か定まらず構造として読めない")
            length = sub_dict.get("length", missing)
            if isinstance(length, bool) \
                    or not isinstance(length, int) \
                    or length != _CMAP_HEADER_LEN[fmt] + len(data):
                raise ModifyError(
                    TH070,
                    f"{label} の length={length!r} が data 長"
                    f"{len(data)}B と一致せず構造として読めない")
            if fmt in (12, 13):
                reserved = sub_dict.get("reserved", missing)
                n_groups = sub_dict.get("nGroups", missing)
                if isinstance(reserved, bool) \
                        or not isinstance(reserved, int) \
                        or not (0 <= reserved <= 0xFFFF) \
                        or isinstance(n_groups, bool) \
                        or not isinstance(n_groups, int) \
                        or n_groups < 0:
                    raise ModifyError(
                        TH070,
                        f"{label} の reserved/nGroups が不正で"
                        "構造として読めない")
                chunk = struct.pack(
                    ">HHIII", fmt, reserved, length, language,
                    n_groups) + bytes(data)
            elif fmt == 14:
                n_records = sub_dict.get(
                    "numVarSelectorRecords", missing)
                if isinstance(n_records, bool) \
                        or not isinstance(n_records, int) \
                        or not (0 <= n_records <= 0xFFFFFFFF):
                    raise ModifyError(
                        TH070,
                        f"{label} の numVarSelectorRecords="
                        f"{n_records!r} が不正で構造として"
                        "読めない")
                chunk = struct.pack(
                    ">HII", fmt, length, n_records) + bytes(data)
            elif fmt == 0:
                chunk = struct.pack(
                    ">HHH", 0, 262, language) + bytes(data)
            else:
                chunk = struct.pack(
                    ">HHH", fmt, length, language) + bytes(data)
            states.append(("raw", fmt,
                           f"cmap サブテーブル{index}",
                           chunk, sub_dict))
        else:
            if data is not None and data != b"":
                raise ModifyError(
                    TH070,
                    f"{label} の data={data!r} が不正で構造"
                    "として読めない")
            cmap = sub_dict.get("cmap", missing)
            if not isinstance(cmap, dict):
                raise ModifyError(
                    TH070,
                    f"{label} の cmap が辞書でなく構造として"
                    "読めない")
            states.append(("dict", fmt, label, cmap, sub_dict))

    # 同一辞書の共有は同一形式の記録共有でのみ正規であり、
    # 形式が違うと保存時の重複排除で後方が黙って消える。
    shared: dict[int, int] = {}
    for kind, fmt, label, payload, _sub_dict in states:
        if kind != "dict":
            continue
        if id(payload) in shared and shared[id(payload)] != fmt:
            raise ModifyError(
                TH070,
                f"{label} の cmap 辞書が形式"
                f"{shared[id(payload)]} のサブテーブルと共有"
                "され保存時に黙って消えるため構造として"
                "読めない")
        shared[id(payload)] = fmt

    if order is None and any(kind == "dict"
                             for kind, *_rest in states):
        # 辞書形の参照先名はグリフ順なしには証明できない。
        # cmap が既に実体化している形でのみ順を導出する
        # (lazy 生 cmap は導出せず生 gid で判定する)。
        try:
            order = font.getGlyphOrder()
        except Exception as e:
            raise ModifyError(
                TH070,
                f"cmap の参照先を証明できず glyphOrder が"
                f"導出できず構造として読めない: {e}") from e
        if not isinstance(order, (list, tuple)) or any(
                not isinstance(name, str) for name in order):
            raise ModifyError(
                TH070,
                "cmap の参照先を証明できず glyphOrder が"
                "グリフ名の列でなく構造として読めない")
    num_glyphs = _cmap_num_glyphs(font, order)
    order_set = set(order) if order is not None else set()
    for kind, fmt, label, payload, sub_dict in states:
        if kind == "raw":
            _check_cmap_raw_subtable(payload, num_glyphs, label)
        elif fmt == 14:
            if payload:
                raise ModifyError(
                    TH070,
                    f"{label} の cmap 辞書が空でなく保存時に"
                    "黙って無視され構造として読めない")
            uvs_dict = sub_dict.get("uvsDict", object())
            if not isinstance(uvs_dict, dict):
                raise ModifyError(
                    TH070,
                    f"{label} の uvsDict が辞書でなく構造として"
                    "読めない")
            _check_cmap_uvs(uvs_dict, order_set, label)
        else:
            _check_cmap_dict(fmt, payload, order_set, label)


def _check_cmap_references(font: TTFont, order) -> None:
    """cmap の参照先欠落・形不正を TH070 で止める
    (compiler80)。

    compiler79 は逆引きキャッシュの陳腐化を閉じたが、cmap
    自体の参照先は残FAILだった。実測 (是正前): 生形式12で
    gid=99・3 (numGlyphs=3) を指すファイルは全入口を素通り
    し、出力で U+0041 が存在しない glyph00099・glyph00003
    を指した。形式0・2・4 (idDelta・glyphIndexArray)・6・
    13・14 (non-default UVS) の範囲外 gid も同様に
    glyphNNNNN 名として黙って出力され、形式12のグループ
    範囲で末尾だけ範囲外になる形、形式4の最終セグメント
    以外・重なるセグメント・切断・記録 offset 範囲外・
    形式8/10/未知形式は黙った対応消失か未捕捉例外となった。
    直接 TTFont の実体化済み辞書で参照先名が無い・空・
    非文字列の形は保存時に未捕捉 KeyError、キー形不正
    (文字列・None・負・形式容量超過) は未捕捉例外、
    bool/float キーは黙って別コードへ化け、形式12の
    U+110000 キーは不正なコードのまま出力された。
    cmap.tables・サブテーブル欄・形式とクラスの不一致・
    data と辞書の併存・形式違いの辞書共有も未捕捉例外か
    黙った消失・化けとなった。

    参照先が無い対応は補完すれば文字が黙って別グリフへ
    化けるため、修復せず構造として読めない入力として
    TH070 とする (仕様5.7.1.4節、compiler62〜79 と同扱い。
    新規診断コードなし)。判定は、生 cmap (lazy・未展開
    サブテーブル・DefaultTable 生バイト列) では形式
    0・2・4・6・12・13・14 の全参照 gid が 0 か
    numGlyphs 未満であることと、参照先を特定するのに要る
    構造 (記録・長さ・セグメント/グループの単調性・配列
    範囲) が読めること、実体化済み辞書ではキーが形式容量
    内の整数で参照先名がグリフ順にあること (形式14は
    uvsDict) である。判定は _check_glyph_order 内で全入口
    (open_input・make_plan・apply_modify・plan_bases・
    generate_payload・program_from_source) 共通に行い、
    make_plan 後破壊・make_plan 迂回でも部分変更前に止める。
    未実体化の lazy 入力は cmap・post を実体化せず生
    バイト列だけを見る。辞書形でグリフ順が未導出の形だけ
    順を導出して確かめる (cmap 実体化済みのためバイト保持
    の対象外)。一方、gid=0・.notdef への対応、空の cmap・
    空辞書、重複した記録・同一形式の辞書共有、形式6の
    末尾余分バイト、cmap reserved・searchRange 等の
    参照先と無関係な欄、サロゲート範囲のコードは既存受理
    として維持する (cmap 版数非0は compiler180 F7 で
    TH070 化。出力へ不正版数が保持されるため)。正常入力の生成バイトは不変である
    (システムの glyf フォント1,844件は生 cmap の全参照
    gid・セグメント/グループ構造が本判定を通る)。
    Unicode cmap を持たない形 (空 cmap・Mac/symbol 等の
    非Unicodeサブテーブルのみ) も本判定では止めない。
    cmap バイト保持と gid/name 指定は正当であり
    (compiler85系統A実測)、unicode 指定だけが
    resolve_glyph で TH071 となる。対象限定入口
    (cap_height_ref・resolve_glyph の unicode 指定・
    source._name_to_cp) の cmap 実体構造不正は
    compiler107 で _best_unicode_cmap が、結果の決定に
    必要な範囲だけを同じ TH070 で止める。
    """
    tables = getattr(font, "tables", None)
    if isinstance(tables, dict) and tables.get("cmap") is not None:
        table = tables["cmap"]
    elif isinstance(font, dict) and font.get("cmap") is not None:
        table = font["cmap"]
    else:
        # lazy テーブルは tables にキーが無い形が正常であり、
        # 有無は reader 側で判定する。明示的に None を置いた
        # 形も生バイト列が読めなければ TH070 とする。
        explicit_none = (isinstance(tables, dict)
                         and "cmap" in tables) or (
                             isinstance(font, dict)
                             and "cmap" in font)
        try:
            present = "cmap" in font
        except Exception:
            present = False
        if not present and not explicit_none:
            return    # cmap 欠落は必須テーブル検査の担当
        table = None
    if table is None:
        _table, raw = _table_state(font, "cmap")
        if raw is None:
            raise ModifyError(
                TH070,
                "cmap テーブルが読めず構造として読めない")
        _check_cmap_raw(raw, _cmap_num_glyphs(font, order))
        return
    _check_cmap_materialized(font, table, order)


def _check_glyph_order(font: TTFont) -> None:
    """glyphOrder キャッシュ・post 一時属性の形、逆引き
    キャッシュの陳腐化、cmap の参照先欠落の不正を TH070 で
    止める (compiler78/79/80)。

    compiler75 はキャッシュ済み glyphOrder の型と件数、
    compiler76 は post 形式別内容 (追加名の空・標準名との
    重なり等) を閉じたが、グリフ順そのものの空名・重複と
    一時属性の形は残FAILだった。実測 (是正前): 直接
    TTFont で font.glyphOrder を重複名 (['.notdef', 'H',
    'H']) にすると全入口を素通りし、glyf 辞書のキー衝突で
    一方の輪郭が消え (未実体化では後勝ちで前方の輪郭が、
    実体化済みでは hmtx が名前引きで他方の値になり)、
    保存・再読込で後方が 'H#1' へ黙って改名され cmap も
    その名を指した (形式1.0・3.0・4.0 でも輪郭消失は
    同形)。空名は 'glyphNNNNN' へ黙って改名され
    (glyf 実体化済みでは compiler75 の欠落判定が先に
    TH070)、font.glyphOrder=None と、キャッシュを消した
    うえで post 一時属性も消費済みの形は未捕捉
    TypeError/TTLibError (illegal use of getGlyphOrder())
    となった。post 実体化済み・font 未キャッシュで
    post.glyphOrder 一時属性を重複・空名・切断・None
    (形式2.0)・削除にすると、重複・空名は上記と同じ壊れた
    出力、切断・None は cmap 由来名への黙った再導出
    (カスタム名は化ける)、削除は未捕捉 TTLibError と
    なった。実体化済み post 形式2.0 で mapping に無い
    256文字以上・latin-1 で書けないグリフ名は保存時に
    未捕捉 ValueError/UnicodeEncodeError となった。

    グリフ順は glyf・hmtx・cmap の名前引きの前提であり、
    重複・空名を補完・改名すればグリフ・グリフ名が黙って
    消えるか化けるため、構造として読めない入力として
    TH070 とする (仕様5.7.1.4節、compiler62〜77 と同扱い。
    新規診断コードなし)。判定は、キャッシュ済み
    font.glyphOrder が None でなく空名・重複を含まない
    グリフ名の列で件数が maxp.numGlyphs と一致すること
    (型・件数は compiler75 と重なるが、一時属性側にも
    同じ判定を当てるためここでも見る)、font 未キャッシュ
    で post 実体化済みの場合は post.glyphOrder 一時属性が
    存在し同じ形であること、実体化済み post 形式2.0 で
    mapping に無い名が255文字以下の latin-1 文字列で
    あることである。一方、次は既存受理として維持する:
    生 post の重複した PostScript 名 (システムの
    LiberationSerif 系に実在し、fontTools が '#連番' と
    mapping で一意化して導出するため、導出後の
    glyphOrder 自体は重複しない。ファイル経路は
    一時属性が未実体化のため本検査では触れない)、
    形式3.0 の post.glyphOrder=None (fontTools の正常な
    一時状態で、cmap 由来名へ導出される)、font
    キャッシュ済みでの post.glyphOrder 残存 (保存では
    使われず出力不変)、tuple・list 派生形、空白・記号・
    latin-1 非ASCII・255文字の名、mapping で付け替え
    られた256文字以上・latin-1 外の内部名 (形式2.0 の
    保存は mapping 先の名を書く)、lazy 入力へ手で置いた
    キャッシュの長い名 (形式2.0 の生 post 未実体化では
    生 post が保持され保存で落ちないため、mapping を
    知る術も無く判定しない。形式3.0 で再導出名と
    食い違う内部名は compiler94 で _check_post_content
    が TH070 とし本検査では重ねない)。判定は
    open_input・make_plan・
    apply_modify・plan_bases (generate_payload 経由)・
    program_from_source の全入口で、glyphOrder を導出
    する metrics 検査や glyf を読む段より前に行い、
    make_plan 後に壊された形や make_plan を経ない直接
    apply_modify でも部分変更前に止める。未実体化の
    lazy 入力は post を実体化しない。正常入力の生成
    バイトは不変である (システムの glyf フォント
    1,844件は導出後の glyphOrder に重複・空名・
    256文字以上・latin-1 外の名は無く、形式2.0 が
    1,843件・3.0 が1件)。compiler79 で、逆引き
    キャッシュ _reverseGlyphOrderDict が存在する場合は
    上記のグリフ順と完全一致すること (順が未導出なら
    証明不能として拒否) も同じ判定に含めた
    (_check_reverse_glyph_order)。compiler80 で、cmap の
    参照先欠落・形不正も同じ判定に含めた
    (_check_cmap_references。順が未導出の早期復帰路でも
    生 cmap は numGlyphs で、辞書形は導出した順で判定し、
    導出が起きた場合は順そのものも再判定する)。
    """
    tables = getattr(font, "tables", None)
    post_table = tables.get("post") \
        if isinstance(tables, dict) else None
    if post_table is None and isinstance(font, dict):
        post_table = font.get("post")    # stub 辞書形
    missing = object()
    order = getattr(font, "glyphOrder", missing)
    label = "glyphOrder"
    if order is missing:
        if post_table is None:
            # lazy の導出は生 post 検査の担当。ただし逆引き
            # キャッシュだけ手で置かれた形は証明できない
            # ため TH070 (compiler79、実体化はしない)。
            _check_reverse_glyph_order(font, None, label)
            _check_cmap_references(font, None)
            if getattr(font, "glyphOrder", missing) is not missing:
                _check_glyph_order(font)
            return
        order = getattr(post_table, "glyphOrder", missing)
        label = "post.glyphOrder"
        if order is missing:
            raise ModifyError(
                TH070,
                "post.glyphOrder 一時属性がなく glyphOrder を"
                "導出できず構造として読めない")
        if order is None:
            fmt = getattr(post_table, "formatType", missing)
            if isinstance(fmt, float) and fmt == 3.0:
                # 形式3.0 の正常な一時状態。逆引きキャッシュ
                # だけがある形は証明できないため TH070。
                _check_reverse_glyph_order(font, None, label)
                _check_cmap_references(font, None)
                if getattr(font, "glyphOrder", missing) \
                        is not missing:
                    _check_glyph_order(font)
                return
            if not isinstance(fmt, float) \
                    or fmt not in (1.0, 2.0, 3.0, 4.0):
                _check_reverse_glyph_order(font, None, label)
                _check_cmap_references(font, None)
                if getattr(font, "glyphOrder", missing) \
                        is not missing:
                    _check_glyph_order(font)
                return    # formatType の形・値は compiler72 へ
            raise ModifyError(
                TH070,
                f"post.glyphOrder=None が post 形式{fmt:.1f} と"
                "一致せずグリフ名が黙って再導出され構造として"
                "読めない")
    elif order is None:
        raise ModifyError(
            TH070,
            "glyphOrder=None でグリフ順が読めず構造として"
            "読めない")
    if not isinstance(order, (list, tuple)) \
            or any(not isinstance(name, str) for name in order):
        raise ModifyError(
            TH070,
            f"{label} がグリフ名の列でなく構造として読めない")
    num_glyphs = _declared_num_glyphs(font)
    if num_glyphs is not None and 1 <= num_glyphs <= 65535 \
            and len(order) != num_glyphs:
        raise ModifyError(
            TH070,
            f"{label} 件数 {len(order)} が "
            f"maxp.numGlyphs={num_glyphs} と一致せず"
            "構造として読めない")
    # compiler132 系統C: 空名なし・重複なしの通常形は一括判定
    # で済ませ、外れた形だけ従来ループで先頭の文面を作る。
    if "" in order or len(set(order)) != len(order):
        seen = set()
        for name in order:
            if not name:
                raise ModifyError(
                    TH070,
                    f"{label} に空のグリフ名があり保存時に黙って"
                    "改名され構造として読めない")
            if name in seen:
                raise ModifyError(
                    TH070,
                    f"{label} にグリフ名 {name!r} が重複し"
                    "グリフが黙って消えるため構造として読めない")
            seen.add(name)
    # 実体化済み post 形式2.0 の保存は mapping に無い名を
    # Pascal 文字列として書くため、書けない名はここで止める
    # (mapping 先の形は compiler76 の判定が担当する)。
    if post_table is not None:
        fmt = getattr(post_table, "formatType", None)
        if isinstance(fmt, float) and fmt == 2.0:
            mapping = getattr(post_table, "mapping", None)
            mapped = mapping if isinstance(mapping, dict) else {}
            # compiler133 系統C: 全名が一括判定を通れば
            # mapping で付け替えられた名も含め正常であり、
            # 外れたら従来ループが最初の不正と文面を決める。
            if not _names_latin1_short(order):
                for name in order:
                    if name in mapped:
                        continue
                    if len(name) > 255:
                        raise ModifyError(
                            TH070,
                            f"{label} のグリフ名 {name!r} が"
                            "255文字を超え post 形式2.0 へ書けず"
                            "構造として読めない")
                    try:
                        name.encode("latin-1")
                    except UnicodeEncodeError:
                        raise ModifyError(
                            TH070,
                            f"{label} のグリフ名 {name!r} が"
                            "latin-1 で書けず post 形式2.0 へ"
                            "書けず構造として読めない") from None
    # compiler79: 逆引きキャッシュの陳腐化も TH070 とする
    # (順そのものの不正を先に報告するため末尾で見る)。
    _check_reverse_glyph_order(font, order, label)
    # compiler80: cmap の参照先欠落・形不正も TH070 とする。
    _check_cmap_references(font, order)


def _check_glyf_glyph_order(font: TTFont) -> None:
    """glyf テーブルの glyphOrder 一時属性の不整合を TH070 で
    止める (compiler92)。

    compiler78 は font.glyphOrder キャッシュと
    post.glyphOrder 一時属性、compiler79 は逆引きキャッシュ
    の陳腐化を閉じたが、glyf テーブル自身の glyphOrder
    一時属性は未判定だった。fontTools は glyf の展開時に
    glyphOrder を証明済みグリフ順と同一に置き、保存時は
    この属性の順に glyf 辞書を引いて輪郭を書く (属性が
    無ければ証明済み順で補う)。実測 (是正前、3グリフ
    合成フォント全テーブル実体化の構築形・reader 残存形
    とも): glyf.glyphOrder を入替えた形・重複名にした形は
    plan_bases・make_plan・apply_modify・generate_payload・
    program_from_source の全入口を受理し、保存・再読込で
    輪郭が別グリフのものへ黙って化けた。切断した形は
    末尾グリフが落ちた壊れた出力となり再入力で loca 長
    不整合の TH070 になった。辞書に無い名・余分な名・
    文字列・None は保存時に未捕捉 KeyError/TypeError と
    なった。glyf の書出し順はグリフの同一性を決めるため、
    証明済み順と食い違う属性を補完・書換えで継続すれば
    輪郭が黙って化けるか消える。構造として読めない入力
    として既存コード TH070 (新規診断なし、仕様5.7.1.4節、
    compiler62〜91 と同扱い) で全入口 (open_input・
    plan_bases・make_plan・apply_modify、modify_file は
    open_input 経由、generate_payload・program_from_source)
    共通に部分変更前に止める。診断優先順は構造不正 TH070
    群の一部として、輪郭数-2以下等の既存構造診断の後・
    実態超過 TH063 より先である。一方、次は既存受理として
    維持する: 属性が無い形 (保存時に証明済み順で補われ
    出力不変)、証明済み順と一致する tuple 形、
    setGlyphOrder で順を変えた形 (fontTools が glyf 側も
    同期する)、未実体化の lazy 入力 (展開時に証明済み順
    と同一に置かれるため判定で実体化しない)、グリフ順が
    証明できない stub 形 (順導出失敗の原因である既存
    TH070 判定へ委ねる)、輪郭抽出・CapHeight
    参照 (extract_outline・cap_height_ref) の対象限定
    受理。正常入力の生成バイトは不変である。

    compiler93 で、グリフ順に無い余分な glyf 辞書項目
    そのものも同じ判定に含めた。実測 (是正前): 別輪郭の
    余分グリフ 'EXTRA' を辞書へ足した構築形・reader
    残存形は全入口を受理し、保存・再読込でそのグリフが
    黙って消えた (numGlyphs・グリフ順は3のまま)。値が
    None・輪郭数-2・非文字列キー・glyf.glyphOrder 属性
    無しの形も同様に素通りして落ちた。余分項目を
    グリフ順へ繰り入れる修復は numGlyphs・post・loca・
    metrics 等のどれをどう変えるか一意に定まらず、黙って
    落とせばグリフ実体が消えるため、属性不整合と同形に
    既存 TH070 (新規診断なし) で部分変更前に止める。
    判定は実体化済み glyf の辞書キーが証明済みグリフ順
    の集合に含まれることであり、glyf.glyphOrder 属性の
    有無によらない。未実体化の lazy 入力 (展開時に辞書は
    グリフ順から作られ余分項目は生じない)、グリフ順が
    証明できない stub 形 (既存 TH070 判定へ委ねる)、
    glyphs が辞書でない・属性が無い形 (欠落・辞書形の
    既存 TH070 判定へ委ねる)、metrics の余分項目
    (compiler95 で _check_materialized_metrics が TH070
    とする)、extract_outline・
    cap_height_ref の対象限定受理は維持する。診断優先順
    は glyf.glyphOrder 不整合・輪郭数-2等の既存構造診断
    の後、実態超過 TH063 より先である。
    """
    tables = getattr(font, "tables", None)
    glyf_table = tables.get("glyf") \
        if isinstance(tables, dict) else None
    if glyf_table is None and isinstance(font, dict):
        glyf_table = font.get("glyf")    # stub 辞書形
    if glyf_table is None:
        return            # 未実体化は展開時に同一に置かれる
    missing = object()
    glyf_order = getattr(glyf_table, "glyphOrder", missing)
    order = getattr(font, "glyphOrder", missing)
    if order is missing:
        try:
            order = font.getGlyphOrder()
        except Exception:
            return        # 順が証明できない形は既存判定へ
    if not isinstance(order, (list, tuple)) \
            or any(not isinstance(name, str) for name in order):
        return            # 順そのものの形は compiler78 へ
    # compiler132 系統C: glyf.glyphOrder が証明済み順と同一
    # オブジェクトの通常形では、型走査と比較を繰り返さない。
    if glyf_order is not missing and glyf_order is not order and (
            not isinstance(glyf_order, (list, tuple))
            or any(not isinstance(name, str)
                   for name in glyf_order)):
        raise ModifyError(
            TH070,
            "glyf.glyphOrder がグリフ名の列でなく保存時に"
            "未捕捉例外となるため構造として読めない")
    if glyf_order is not missing and glyf_order is not order \
            and list(glyf_order) != list(order):
        for gid, (got, want) in enumerate(
                zip(glyf_order, order)):
            if got != want:
                detail = (f"gid={gid} で {got!r} != {want!r}")
                break
        else:
            detail = (f"件数 {len(glyf_order)} != "
                      f"{len(order)}")
        raise ModifyError(
            TH070,
            f"glyf.glyphOrder が glyphOrder と一致せず "
            f"({detail}) 保存時に輪郭が黙って化けるか"
            "消えるため構造として読めない")
    # compiler93: グリフ順に無い余分な glyf 辞書項目も
    # TH070 とする (保存時にグリフ実体が黙って落ちる)。
    glyphs = getattr(glyf_table, "glyphs", missing)
    if glyphs is missing or not isinstance(glyphs, dict):
        return            # 欠落・辞書形は既存判定へ委ねる
    order_set = set(order)
    extra_count = 0
    extra_first = missing
    # compiler132: 余分が無い通常形は集合の包含判定 (C) で
    # 済ませ、余分がある形だけ従来列挙で件数・先頭を作る。
    if not order_set.issuperset(glyphs):
        for name in glyphs:
            if name not in order_set:
                extra_count += 1
                if extra_first is missing:
                    extra_first = name
    if extra_count:
        raise ModifyError(
            TH070,
            f"glyf.glyphs にグリフ順に無い余分な項目が"
            f"{extra_count}件あり (先頭 {extra_first!r}) "
            "保存時にグリフが黙って消えるため構造として"
            "読めない")


# compiler113: 適用・保存段がグリフへ設置する内部 compile
# 影 (輪郭数0保持・命令長 splice) の識別子。判定材料自体を
# 偽る形は残FAILとする (compiler112 の出自偽装と同境界)。
_INTERNAL_GLYPH_COMPILE = object()


def _is_internal_glyph_compile(glyph, fields, name, shadow):
    """内部設置の compile 影かどうか (compiler113)。"""
    if name == "compileCoordinates" \
            and isinstance(shadow, types.MethodType) \
            and shadow.__func__ is _fast_compile_coordinates \
            and shadow.__self__ is glyph:
        # 高速展開グリフの高速 compileCoordinates
        # (_install_fast_glyph_compile)。stock と同一
        # バイト列を返すことが compiler9 で検証済みである。
        return True
    if getattr(shadow, "_ts_internal_glyph_compile", None) \
            is not _INTERNAL_GLYPH_COMPILE:
        return False
    if name == "compile":
        # 輪郭数0埋め込み命令の保持
        # (_install_zero_contour_preservation)。保持生
        # データと影が対でなければ内部設置とは認めない。
        raw = fields.get("_ts_zero_contour_raw")
        return isinstance(raw, (bytes, bytearray))
    if name in ("compileCoordinates", "compileComponents"):
        # 命令長 splice (_install_glyph_instruction_splice)。
        holder = fields.get("_ts_instr_splice")
        return isinstance(holder, dict) \
            and isinstance(holder.get("bytecode"),
                           (bytes, bytearray))
    return False


def _check_glyph_component_compile(name, glyph, fields,
                                   order_set) -> None:
    """複合グリフのコンポーネント compile 上書き等を止める
    (compiler121。compiler124 系統D で components 列、
    compiler125 系統D で transform 列サブクラスの上書きも
    同じ境界に寄せる。判定本体の説明は
    _check_glyph_compile)。"""
    # 素の値 (辞書・クラス属性) だけを見て、記述子は呼ばない。
    # 戻りは (形, 値)。形は dict/class/descriptor/missing。
    def plain(obj_fields, obj, field):
        if isinstance(obj_fields, dict) \
                and dict.__contains__(obj_fields, field):
            return "dict", dict.get(obj_fields, field)
        for cls in type(obj).__mro__:
            if field in vars(cls):
                value = vars(cls)[field]
                if hasattr(value, "__get__"):
                    return "descriptor", None
                return "class", value
        return "missing", None

    if dict.get(fields, "data") is not None:
        return            # 生データ形は既存判定へ委ねる
    n_kind, n_contours = plain(fields, glyph,
                               "numberOfContours")
    comps_kind, comps = plain(fields, glyph, "components")
    if comps_kind == "descriptor":
        # 状態依存の components 記述子は、判定で読んだ列と
        # 保存時に compileComponents が読む列を乖離させ、
        # 本判定の対象列自体も迂回させる。複合でない素の
        # 輪郭数では既存受理 (単純グリフの空列等) を維持する。
        if n_kind == "descriptor" or (
                isinstance(n_contours, int)
                and not isinstance(n_contours, bool)
                and n_contours == -1):
            raise ModifyError(
                TH070,
                f"グリフ {name!r} の components が上書きされて"
                "おり保存内容が定まらない")
        return
    # compiler124 系統D: components 列サブクラスの上書きは、
    # 判定が反復で走査したコンポーネントと保存段が件数・
    # 添字で書くコンポーネント (compileComponents)、
    # 真理値で読む有無を乖離させる。対象のメソッドは呼ばず、
    # 基底列そのものの振る舞いであることだけを確かめる
    # (endPts/flags 列の compiler123 系統D と同境界。
    # BASE・STAT・MATH 内部部品・OS/2 の系統Aとは重なら
    # ないグリフ内部部品である)。複合 (輪郭数-1、輪郭数
    # 自体が記述子の形も含む) では反復・添字・件数・真理値
    # の全てが読まれるため全てを対象とし、素の値が空の列
    # でも上書きが有無・内容を捏造し得るため除かない。
    # 単純・輪郭数0グリフへ付着した列は保存時に黙って
    # 落ちるため既存構造判定が件数で止めるが、__len__
    # 上書きはその件数読み自体を迂回させるため、素の値が
    # 非空の場合だけ __len__ を対象とする (反復・添字・
    # 真理値は単純・輪郭数0の保存・判定経路では列へ
    # 呼ばれない)。呼ばれないメソッド (__contains__・
    # __reversed__・append 等) の上書きと列へのインスタンス
    # 影 (特殊メソッドは型で解決され影は呼ばれない) は
    # 既存受理を維持する。列でない・欠落・var複合・輪郭数
    # の形不正は既存判定へ委ねる。
    if isinstance(comps, (list, tuple)):
        comps_base = list if isinstance(comps, list) else tuple
        if type(comps) is not comps_base:
            n_is_int = isinstance(n_contours, int) \
                and not isinstance(n_contours, bool)
            composite = n_kind == "descriptor" or (
                n_is_int and n_contours == -1)
            attached = n_is_int and n_contours >= 0 \
                and comps_base.__len__(comps) > 0
            if composite or attached:
                methods = ("__iter__", "__getitem__",
                           "__len__") if composite \
                    else ("__len__",)
                for method in methods:
                    owner = next(
                        (cls for cls in type(comps).__mro__
                         if method in vars(cls)), None)
                    if owner is None or vars(owner)[method] \
                            is not vars(comps_base)[method]:
                        raise ModifyError(
                            TH070,
                            f"グリフ {name!r} の components の "
                            f"{method} が上書きされており"
                            "保存内容が定まらない")
                if composite:
                    # 基底列に __bool__ はなく真理値は件数で
                    # 定まる。追加された __bool__ は有無の
                    # 読みだけを変え得る。
                    for cls in type(comps).__mro__:
                        if cls is comps_base:
                            break
                        if "__bool__" in vars(cls):
                            raise ModifyError(
                                TH070,
                                f"グリフ {name!r} の components "
                                "の __bool__ が上書きされて"
                                "おり保存内容が定まらない")
    if n_kind != "descriptor" and not (
            isinstance(n_contours, int)
            and not isinstance(n_contours, bool)
            and n_contours == -1):
        return            # 複合でない・形不正は既存判定へ
    if not isinstance(comps, (list, tuple)) or not comps:
        return            # 列でない・空は既存判定へ委ねる
    # 正規クラス自体への差し替えも止めるため、正規クラスの
    # compile の出自と欄記述子の有無を先に確かめる。
    canonical_compile = vars(GlyphComponent).get("compile")
    canonical_clean = (
        canonical_compile is not None
        and getattr(canonical_compile, "__module__", None)
        == GlyphComponent.__module__
        and getattr(canonical_compile, "__qualname__", None)
        == GlyphComponent.__qualname__ + ".compile"
        and GlyphComponent.__getattribute__
        is object.__getattribute__
        and "__getattr__" not in vars(GlyphComponent)
        and not any(
            field in vars(GlyphComponent)
            and hasattr(vars(GlyphComponent)[field], "__get__")
            for field in ("glyphName", "flags", "x", "y",
                          "firstPt", "secondPt", "transform")))
    # 列サブクラスの __iter__ 等を判定で呼ばない。
    getitem = list.__getitem__ if isinstance(comps, list) \
        else tuple.__getitem__
    length = list.__len__ if isinstance(comps, list) \
        else tuple.__len__
    for index in range(length(comps)):
        comp = getitem(comps, index)
        label = f"グリフ {name!r} のコンポーネント{index}"
        try:
            comp_fields = object.__getattribute__(
                comp, "__dict__")
        except AttributeError:
            comp_fields = None
        if not isinstance(comp, GlyphComponent):
            # 欄の形が読める duck 構築形は、判定で走査した
            # 参照・オフセットと保存段が呼ぶ compile の
            # 戻り値が乖離し得る (compiler119・120 の duck
            # 形と同境界)。欄欠落・範囲外等の形不正は既存の
            # グリフ構造判定の文面を保つためここでは除く。
            def raw(field):
                kind, value = plain(comp_fields, comp, field)
                return value if kind in ("dict", "class") \
                    else None

            def present(field):
                kind, _value = plain(comp_fields, comp, field)
                return kind in ("dict", "class")

            def is_int(value):
                return isinstance(value, int) \
                    and not isinstance(value, bool)

            def is_num(value):
                return isinstance(value, (int, float)) \
                    and not isinstance(value, bool) \
                    and math.isfinite(value)

            comp_name = raw("glyphName")
            comp_flags = raw("flags")
            has_xy = present("x") or present("y")
            has_anchor = present("firstPt") \
                or present("secondPt")
            transform = raw("transform")
            transform_ok = True
            if present("transform") and transform is not None:
                try:
                    rows = [list(row) for row in transform] \
                        if isinstance(transform, (list, tuple)) \
                        else []
                except Exception:
                    rows = []
                transform_ok = len(rows) == 2 and all(
                    len(row) == 2 for row in rows) and all(
                        is_num(v) and -2 <= v < 2
                        for row in rows for v in row)
            if isinstance(comp_name, str) \
                    and (order_set is None
                         or comp_name in order_set) \
                    and is_int(comp_flags) \
                    and 0 <= comp_flags <= 65535 \
                    and has_xy != has_anchor \
                    and transform_ok \
                    and not (comp_flags & (0x0008 | 0x0040
                                           | 0x0080)
                             and transform is None) \
                    and (all(is_num(raw(axis)) and -32768
                             <= math.floor(raw(axis) + 0.5)
                             <= 32767 for axis in ("x", "y"))
                         if has_xy else
                         all(is_int(raw(point))
                             and 0 <= raw(point) <= 65535
                             for point in ("firstPt",
                                           "secondPt"))):
                raise ModifyError(
                    TH070,
                    f"{label} の実体が対応するコンポーネントで"
                    "なく構造として読めない")
            continue
        if type(comp_fields) is not dict:
            raise ModifyError(
                TH070,
                f"{label} の実体が対応するコンポーネントでなく"
                "構造として読めない")
        # 属性取得の上書きは、判定で読んだ参照・オフセットと
        # 保存時に compile が読む内容・compile 自体の解決を
        # 乖離させ得る (compiler112 のテーブルと同境界)。
        if dict.__contains__(comp_fields, "__getattribute__") \
                or dict.__contains__(comp_fields, "__getattr__") \
                or type(comp).__getattribute__ \
                is not object.__getattribute__ \
                or any("__getattr__" in vars(cls)
                       for cls in type(comp).__mro__):
            raise ModifyError(
                TH070,
                f"{label} の属性取得が上書きされており"
                "保存内容が定まらない")
        if dict.__contains__(comp_fields, "compile"):
            raise ModifyError(
                TH070,
                f"{label} の compile が上書きされており"
                "保存内容が定まらない")
        if type(comp) is not GlyphComponent \
                or not canonical_clean:
            actual_owner = next(
                (cls for cls in type(comp).__mro__
                 if "compile" in vars(cls)), None)
            if not canonical_clean or actual_owner is None \
                    or vars(actual_owner)["compile"] \
                    is not canonical_compile:
                raise ModifyError(
                    TH070,
                    f"{label} の compile が上書きされており"
                    "保存内容が定まらない")
            # compile と判定が読む欄のクラス記述子は、判定で
            # 読んだ値と保存時に読む値を乖離させ得る。
            # 記述子は呼ばない。素のクラス属性は compile も
            # getattr で読むため既存受理とする。
            for field in ("glyphName", "flags", "x", "y",
                          "firstPt", "secondPt", "transform"):
                for cls in type(comp).__mro__:
                    if field in vars(cls):
                        if hasattr(vars(cls)[field], "__get__"):
                            raise ModifyError(
                                TH070,
                                f"{label} の {field} が上書き"
                                "されており保存内容が定まらない")
                        break
        # transform=None は判定が「transform なし」と読むのに
        # compile は hasattr で有りと読み、保存時未捕捉例外
        # となる。scale 系フラグ併存形は既存の構造診断文面を
        # 保つためここでは除く。
        transform_kind, transform = plain(
            comp_fields, comp, "transform")
        if transform_kind in ("dict", "class") \
                and transform is None:
            _kind, comp_flags = plain(comp_fields, comp,
                                      "flags")
            if not (isinstance(comp_flags, int)
                    and not isinstance(comp_flags, bool)
                    and comp_flags & (0x0008 | 0x0040 | 0x0080)):
                raise ModifyError(
                    TH070,
                    f"{label} の transform が None で"
                    "保存内容が定まらない")
        # compiler125 系統D: transform 列 (外側と各行) の
        # サブクラス上書きは、判定が反復で走査した行列と
        # 保存段が反復で書く行列 (GlyphComponent.compile)、
        # 平坦化・bbox が添字で読む行列 (transform[0][1] 等・
        # GlyphCoordinates.transform の t[0][0] 等) を乖離
        # させる。対象のメソッドは呼ばず、基底列そのものの
        # 振る舞いであることだけを確かめる (components 列の
        # compiler124 系統D と同境界。系統Aの担当域とは
        # 重ならないグリフ内部部品である)。素の値が空・
        # 1行・範囲外でも上書きが反復で正常な行列を捏造し
        # 得るため除かない。__len__・__bool__ は外側では
        # 呼ばれず、行では list(row) の長さヒントとしてのみ
        # 呼ばれて内容を決めないため、呼ばれないメソッド
        # (__contains__・__reversed__・append 等) や列への
        # インスタンス影 (特殊メソッドは型で解決され影は
        # 呼ばれない) と同じく既存受理を維持する。列でない
        # 形 (str・dict・array 等) と行が列でない形
        # (array・range・dict 等) は既存判定・既存受理へ
        # 委ねる。行は素の値 (基底列の添字・件数) でだけ
        # 読む。
        if transform_kind in ("dict", "class") \
                and isinstance(transform, (list, tuple)):
            def check_transform_seq(value, seq_label):
                base = list if isinstance(value, list) \
                    else tuple
                if type(value) is base:
                    return
                for method in ("__iter__", "__getitem__"):
                    owner = next(
                        (cls for cls in type(value).__mro__
                         if method in vars(cls)), None)
                    if owner is None or vars(owner)[method] \
                            is not vars(base)[method]:
                        raise ModifyError(
                            TH070,
                            f"{seq_label} の {method} が上書き"
                            "されており保存内容が定まらない")

            check_transform_seq(
                transform, f"{label} の transform")
            outer_base = list if isinstance(transform, list) \
                else tuple
            for row_index in range(
                    outer_base.__len__(transform)):
                row = outer_base.__getitem__(
                    transform, row_index)
                if isinstance(row, (list, tuple)):
                    check_transform_seq(
                        row,
                        f"{label} の transform[{row_index}]")


def _check_glyph_coordinates_compile(name, glyph, fields) -> None:
    """単純グリフの座標列 (GlyphCoordinates) の上書き等を
    止める (compiler122。判定本体の説明は
    _check_glyph_compile)。"""
    # 素の値 (辞書・クラス属性) だけを見て、記述子は呼ばない。
    # 戻りは (形, 値)。形は dict/class/descriptor/missing。
    def plain(obj_fields, obj, field):
        if isinstance(obj_fields, dict) \
                and dict.__contains__(obj_fields, field):
            return "dict", dict.get(obj_fields, field)
        for cls in type(obj).__mro__:
            if field in vars(cls):
                value = vars(cls)[field]
                if hasattr(value, "__get__"):
                    return "descriptor", None
                return "class", value
        return "missing", None

    def is_int(value):
        return isinstance(value, int) \
            and not isinstance(value, bool)

    if dict.get(fields, "data") is not None:
        return            # 生データ形は既存判定へ委ねる
    n_kind, n_contours = plain(fields, glyph,
                               "numberOfContours")
    coords_kind, coords = plain(fields, glyph, "coordinates")
    if coords_kind == "descriptor":
        # 状態依存の coordinates 記述子は、判定で読んだ座標列と
        # 保存時に compileCoordinates が読む座標列を乖離させ、
        # 本判定の対象自体も迂回させる。単純でない素の輪郭数
        # では既存受理 (複合・輪郭数0の空列等) を維持する。
        if n_kind == "descriptor" or (
                is_int(n_contours) and n_contours > 0):
            raise ModifyError(
                TH070,
                f"グリフ {name!r} の coordinates が上書きされて"
                "おり保存内容が定まらない")
        return
    if n_kind != "descriptor" and not (
            is_int(n_contours) and n_contours > 0):
        return            # 単純でない・形不正は既存判定へ
    if coords_kind == "missing":
        return            # 欠落は既存判定へ委ねる
    label = f"グリフ {name!r} の coordinates"
    # 点数が素の値で定まる場合は、形の読める構築形だけを
    # 止め、endPts の形不正は既存のグリフ構造診断へ委ねる。
    n_points = None
    if is_int(n_contours):
        ends_kind, ends = plain(fields, glyph,
                                "endPtsOfContours")
        # compiler123: 列サブクラスでも基底クラスの素の値で
        # 点数を読む (上書きメソッドは呼ばない。列自体の
        # 上書き判定は _check_glyph_contour_sequences_compile
        # が担い、ここで委ねると座標列判定が迂回される)。
        ends_base = next(
            (cls for cls in type(ends).__mro__
             if cls in (list, tuple, array)), None) \
            if ends_kind in ("dict", "class") else None
        if ends_base is not None:
            getitem = ends_base.__getitem__
            length = ends_base.__len__
            values = [getitem(ends, i)
                      for i in range(length(ends))]
            if len(values) == n_contours and all(
                    is_int(v) and v >= 0 for v in values) \
                    and all(values[i] <= values[i + 1]
                            for i in range(len(values) - 1)):
                n_points = values[-1] + 1
            else:
                return    # endPts 形不正は既存判定へ委ねる
        else:
            return        # endPts が読めない形は既存判定へ
    if not isinstance(coords, GlyphCoordinates):
        # 形の読める duck・点列構築形は、判定で走査した座標と
        # 保存段が呼ぶ copy の戻り値が乖離し得る
        # (compiler119〜121 の duck 形と同境界)。形不正は
        # 既存のグリフ構造診断の文面を保つためここでは除く。
        # 記述子・列サブクラスの走査は呼ばず素の値だけを見る。
        readable = False
        if isinstance(coords, (list, tuple)):
            getitem = list.__getitem__ \
                if isinstance(coords, list) \
                else tuple.__getitem__
            length = list.__len__ \
                if isinstance(coords, list) \
                else tuple.__len__
            pairs = [getitem(coords, i)
                     for i in range(length(coords))]
            readable = bool(pairs) and (
                n_points is None or len(pairs) == n_points) \
                and all(
                    isinstance(pair, (list, tuple))
                    and len(pair) == 2
                    and all(
                        isinstance(v, (int, float))
                        and not isinstance(v, bool)
                        and math.isfinite(v) for v in pair)
                    for pair in pairs)
        else:
            try:
                coords_fields = object.__getattribute__(
                    coords, "__dict__")
            except AttributeError:
                coords_fields = None
            a_kind, a_value = plain(coords_fields, coords, "_a")
            readable = a_kind in ("dict", "class") \
                and type(a_value) is array \
                and a_value.typecode == "d" \
                and 0 < len(a_value) \
                and len(a_value) % 2 == 0 \
                and (n_points is None
                     or len(a_value) == 2 * n_points)
        if readable:
            raise ModifyError(
                TH070,
                f"{label} の実体が対応する座標列でなく"
                "構造として読めない")
        return
    try:
        coords_fields = object.__getattribute__(
            coords, "__dict__")
    except AttributeError:
        coords_fields = None
    if type(coords_fields) is not dict:
        raise ModifyError(
            TH070,
            f"{label} の実体が対応する座標列でなく"
            "構造として読めない")
    methods = ("copy", "__len__", "__getitem__",
               "calcBounds", "calcIntBounds")
    # 正規クラス自体への差し替えも止めるため、正規クラスの
    # メソッド・array 記述子の出自と欄記述子の有無を先に
    # 確かめる。実在フォントの座標列は全てこの形であるため
    # 通常形はここで素早く通し、判定費用を増やさない。
    canonical = vars(GlyphCoordinates)
    array_prop = canonical.get("array")
    canonical_clean = (
        GlyphCoordinates.__getattribute__
        is object.__getattribute__
        and "__getattr__" not in canonical
        and "_a" not in canonical
        and isinstance(array_prop, property)
        and getattr(array_prop.fget, "__module__", None)
        == GlyphCoordinates.__module__
        and getattr(array_prop.fget, "__qualname__", None)
        == GlyphCoordinates.__qualname__ + ".array"
        and all(
            method in canonical
            and getattr(canonical[method], "__module__", None)
            == GlyphCoordinates.__module__
            and getattr(canonical[method], "__qualname__", None)
            == GlyphCoordinates.__qualname__ + "." + method
            for method in methods)
        and ("__iter__" not in canonical or (
            getattr(canonical["__iter__"], "__module__", None)
            == GlyphCoordinates.__module__
            and getattr(canonical["__iter__"],
                        "__qualname__", None)
            == GlyphCoordinates.__qualname__ + ".__iter__")))
    if canonical_clean and type(coords) is GlyphCoordinates \
            and set(coords_fields) == {"_a"}:
        a_value = dict.get(coords_fields, "_a")
        if type(a_value) is array \
                and a_value.typecode == "d":
            return        # 通常形 (件数整合は既存判定へ)
    # 属性取得の上書きは、判定で読んだ座標と保存時に
    # compile が読む内容・メソッド自体の解決を乖離させ得る
    # (compiler112 のテーブルと同境界)。
    if dict.__contains__(coords_fields, "__getattribute__") \
            or dict.__contains__(coords_fields, "__getattr__") \
            or type(coords).__getattribute__ \
            is not object.__getattribute__ \
            or any("__getattr__" in vars(cls)
                   for cls in type(coords).__mro__):
        raise ModifyError(
            TH070,
            f"{label} の属性取得が上書きされており"
            "保存内容が定まらない")
    # 保存・判定経路が原座標列へ呼ぶメソッドだけを対象と
    # する。copy は compileCoordinates、__len__・
    # __getitem__ は件数・走査・平坦化、calcBounds・
    # calcIntBounds は recalcBounds 経由の bbox である。
    # toInt・absoluteToRelative 等は copy の戻り値 (正規
    # クラス) へ呼ばれ原座標列の上書きは効かないため、
    # 呼ばれないメソッドとして既存受理を維持する。
    for method in methods:
        if dict.__contains__(coords_fields, method):
            raise ModifyError(
                TH070,
                f"{label} の {method} が上書きされており"
                "保存内容が定まらない")
        expected = canonical.get(method)
        owner = next(
            (cls for cls in type(coords).__mro__
             if method in vars(cls)), None)
        if not canonical_clean or owner is None \
                or vars(owner)[method] is not expected:
            raise ModifyError(
                TH070,
                f"{label} の {method} が上書きされており"
                "保存内容が定まらない")
    # 正規クラスに __iter__ はなく走査は __getitem__ の
    # 列走査である。__iter__ を足す形は走査内容だけを
    # 変え得るため止める (正規クラスが持つ版では同一
    # オブジェクト・出自一致を要求する)。
    if dict.__contains__(coords_fields, "__iter__") \
            or ("__iter__" in canonical and (
                not canonical_clean or next(
                    (vars(cls)["__iter__"]
                     for cls in type(coords).__mro__
                     if "__iter__" in vars(cls)), None)
                is not canonical["__iter__"])) \
            or ("__iter__" not in canonical and any(
                "__iter__" in vars(cls)
                for cls in type(coords).__mro__
                if cls is not object)):
        raise ModifyError(
            TH070,
            f"{label} の __iter__ が上書きされており"
            "保存内容が定まらない")
    if dict.__contains__(coords_fields, "array") \
            or not canonical_clean or next(
                (vars(cls)["array"]
                 for cls in type(coords).__mro__
                 if "array" in vars(cls)), None) \
            is not array_prop:
        raise ModifyError(
            TH070,
            f"{label} の array が上書きされており"
            "保存内容が定まらない")
    # _a は判定 (_check_glyph_structure) が素の配列として
    # 読み、保存段は copy が array('d') へ extend する。
    # 記述子・欠落・float64 配列でない形は判定と保存で
    # 読む内容が乖離するか未捕捉例外となるため止める。
    # 素のクラス属性の _a はどちらも getattr で読むため
    # 既存受理とし、件数・偶数整合は既存判定へ委ねる。
    for cls in type(coords).__mro__:
        if "_a" in vars(cls):
            if hasattr(vars(cls)["_a"], "__get__"):
                raise ModifyError(
                    TH070,
                    f"{label} の _a が上書きされており"
                    "保存内容が定まらない")
            break
    a_kind, a_value = plain(coords_fields, coords, "_a")
    if a_kind == "missing":
        raise ModifyError(
            TH070,
            f"{label} の _a がなく構造として読めない")
    if a_kind == "descriptor" or type(a_value) is not array \
            or a_value.typecode != "d":
        raise ModifyError(
            TH070,
            f"{label} の _a が float64 配列でなく"
            "構造として読めない")


def _check_glyph_contour_sequences_compile(
        name, glyph, fields) -> None:
    """単純グリフの endPtsOfContours・flags 列の上書き等を
    止める (compiler123 系統D。判定本体の説明は
    _check_glyph_compile)。GSUB 配下 (系統A 担当) とは
    重ならないグリフ内部部品である。"""
    # 素の値 (辞書・クラス属性) だけを見て、記述子は呼ばない。
    def plain(obj_fields, obj, field):
        if isinstance(obj_fields, dict) \
                and dict.__contains__(obj_fields, field):
            return "dict", dict.get(obj_fields, field)
        for cls in type(obj).__mro__:
            if field in vars(cls):
                value = vars(cls)[field]
                if hasattr(value, "__get__"):
                    return "descriptor", None
                return "class", value
        return "missing", None

    def is_int(value):
        return isinstance(value, int) \
            and not isinstance(value, bool)

    if dict.get(fields, "data") is not None:
        return            # 生データ形は既存判定へ委ねる
    n_kind, n_contours = plain(fields, glyph,
                               "numberOfContours")
    if n_kind != "descriptor" and not (
            is_int(n_contours) and n_contours > 0):
        return            # 単純でない・形不正は既存判定へ
    # 保存・判定経路が列へ呼ぶのは反復・添字・件数・真理値
    # である (compileCoordinates の array 化と
    # compileDeltasGreedy の zip、構造判定の走査・添字、
    # 平坦化・bbox の添字・件数・真理値)。呼ばれない
    # メソッド (__contains__・__reversed__・append 等) の
    # 上書きとインスタンス影 (特殊メソッドは型で解決され
    # 影は呼ばれない) は既存受理を維持する。
    for field, allowed in (
            ("endPtsOfContours", (list, tuple, array)),
            ("flags", (bytes, bytearray, list, tuple,
                       array))):
        kind, value = plain(fields, glyph, field)
        if kind == "descriptor":
            # 状態依存の記述子は、判定で読んだ列と保存時に
            # compile が読む列を乖離させ、本判定の対象自体も
            # 迂回させる (coordinates 記述子と同境界)。
            raise ModifyError(
                TH070,
                f"グリフ {name!r} の {field} が上書きされて"
                "おり保存内容が定まらない")
        if kind == "missing" \
                or not isinstance(value, allowed):
            continue      # 欠落・形不正は既存判定へ委ねる
        base = next(
            (cls for cls in type(value).__mro__
             if cls in allowed), None)
        if base is None:
            continue      # 実体が列でない形は既存判定へ
        if type(value) is not base:
            for method in ("__iter__", "__getitem__",
                           "__len__"):
                owner = next(
                    (cls for cls in type(value).__mro__
                     if method in vars(cls)), None)
                if owner is None or vars(owner)[method] \
                        is not vars(base)[method]:
                    raise ModifyError(
                        TH070,
                        f"グリフ {name!r} の {field} の "
                        f"{method} が上書きされており"
                        "保存内容が定まらない")
            # 基底列に __bool__ はなく真理値は件数で定まる。
            # 追加された __bool__ は真理値だけを変え得る。
            for cls in type(value).__mro__:
                if cls is base:
                    break
                if "__bool__" in vars(cls):
                    raise ModifyError(
                        TH070,
                        f"グリフ {name!r} の {field} の "
                        "__bool__ が上書きされており"
                        "保存内容が定まらない")
        # list・tuple の要素は int サブクラスであり得る。
        # 判定・保存が要素へ呼ぶ演算 (比較・ビット演算・
        # 加算・__index__) の上書きは、走査した値と保存
        # 内容を乖離させる。bytes・bytearray・array の要素
        # は素の int であり、上書きのない int サブクラス・
        # 非整数要素は既存判定・既存受理へ委ねる。
        if base in (list, tuple):
            getitem = base.__getitem__
            for i in range(base.__len__(value)):
                elem = getitem(value, i)
                if type(elem) is int or not is_int(elem):
                    continue
                for method in (
                        "__index__", "__or__", "__ror__",
                        "__and__", "__rand__", "__eq__",
                        "__ne__", "__lt__", "__le__",
                        "__gt__", "__ge__", "__add__",
                        "__radd__"):
                    owner = next(
                        (cls for cls in type(elem).__mro__
                         if method in vars(cls)), None)
                    if owner is not None and \
                            vars(owner)[method] is not \
                            vars(int).get(method):
                        raise ModifyError(
                            TH070,
                            f"グリフ {name!r} の {field} の"
                            "要素が上書きされており"
                            "保存内容が定まらない")


def _check_glyph_compile(font: TTFont) -> None:
    """グリフ実体の compile・補助メソッド上書きを TH070 で
    止める (compiler113・114)。

    compiler112 残FAILのうちグリフ実体の compile 上書きを
    是正する。実測 (是正前、3グリフ合成フォントの展開済み
    構築形): H の compile インスタンス影・compileCoordinates
    影・compileComponents 影、compile を上書きする Glyph
    サブクラス、compile を持つ構築形 (Glyph でない実体) は、
    戻り値が走査した輪郭と別内容 (b'EVIL')・状態依存でも
    plan_bases・make_plan・apply_modify・generate_payload・
    program_from_source の全入口を受理し保存内容が乖離し、
    戻り値が str・例外を投げる形は全入口受理・保存時未捕捉
    例外となった。生データ形の compile 影は計画・生成系では
    生データ併存の既存 TH070 で止まっていたが、
    program_from_source では受理され保存内容が乖離した。
    判定で対象の compile を呼ぶと任意コード実行と副作用が
    起き、1回の戻り値では次回一致も証明できないため、
    呼ばずに fontTools の Glyph そのものの振る舞い
    (上書きなし) であることだけを確かめる。実在フォントの
    グリフ実体は全て Glyph そのものであるため (システム
    フォントで実測)、誤拒否なしに閉じられる。

    境界: 実体化済み glyf の全グリフについて、実体が
    Glyph のインスタンスであること、属性取得
    (__getattribute__/__getattr__) の上書きと辞書差し替えが
    ないこと、compile・compileCoordinates・
    compileComponents のインスタンス影がないこと (適用・
    保存段が設置する内部影だけは識別子と対の保持データで
    認める)、クラスの各メソッドが Glyph のもの (同一
    オブジェクト) で関数の出自が Glyph と一致すること
    (Glyph 自体への差し替えも止める) を、既存コード
    TH070 (新規診断なし) で確かめる。判定は
    _check_table_entities 内で glyf テーブル判定の直後に
    全入口 (open_input・plan_bases・make_plan・
    apply_modify・generate_payload・program_from_source) で
    行う。loca 区間判定 (_constructed_glyph_lengths) が
    compile 長を測るため、それより前に止めなければ判定
    自体が上書き compile を呼んでしまう。必須テーブル・
    テーブル実体の既存診断は先に立つ。未実体化の lazy
    入力は glyf を実体化せず判定を省く (ファイル由来の
    グリフに Python 上書きは生じない)。上書きのない
    サブクラス・同一関数のクラス再代入・内部影・stub 形・
    対象限定入口 (extract_outline・cap_height_ref・
    glyph_point_count) の既存受理は維持する。compile が
    内部で呼ぶ補助メソッド (expand・recalcBounds・
    isComposite 等) の上書き、テーブル内部部品の compile
    上書き、出自・識別子まで偽る差し替え等の判定材料自体を
    偽るものは残FAILとする。正常入力バイトは不変である。

    compiler114: その残FAILのうち、compile・保存・判定経路が
    内部で呼ぶグリフ補助メソッドの上書きを同じ境界で止める。
    対象は expand・decompileComponents・
    decompileVarComponents・decompileCoordinates・
    decompileCoordinatesRaw・isComposite・isVarComposite・
    recalcBounds・tryRecalcBoundsComposite・getCoordinates・
    compileVarComponents・compileDeltasGreedy・getMaxpValues・
    getCompositeMaxpValues の14件である。実測 (是正前、
    3グリフ合成フォントの展開済み構築形): recalcBounds 影
    (bounds 改変)・compileDeltasGreedy 影 (別バイト列)・
    getCoordinates 影 (別座標)・getMaxpValues 影は全入口
    (plan_bases・make_plan・apply_modify・
    generate_payload・program_from_source) を受理し保存
    内容が走査内容と乖離し、isVarComposite 影は全入口受理・
    保存時未捕捉 AttributeError、isComposite・expand の影
    (別戻り・例外) は4入口で未捕捉例外、
    program_from_source では受理・保存時未捕捉例外となった。
    サブクラス上書き・Glyph 自体への差し替えも同じである。
    判定では対象の補助メソッドを呼ばず (compile と同じ理由)、
    インスタンス影がないこととクラスのメソッドが Glyph の
    もの (同一オブジェクト) で出自が一致することだけを
    確かめる。内部影は compile 系3件だけであり補助メソッド
    の内部設置はないため、補助メソッドの影は例外なく止める。
    戻り値がたまたま正しい上書きも止まるが、実在フォントの
    グリフ実体は全て Glyph そのものであるため (compiler113
    実測)、誤拒否なしに閉じられる。判定・保存経路で呼ば
    れないメソッド (getComponentNames・compact・trim・
    removeHinting・draw・drawPoints・toXML・fromXML・
    compileDeltasOptimal) の上書き、テーブル内部部品の
    compile 上書き、出自まで偽る差し替えは残FAILとする。

    compiler121: その残FAILのうち、複合グリフの
    コンポーネント (GlyphComponent) の compile 上書き・
    構築形・欄記述子を _check_glyph_component_compile で
    同じ境界に寄せる。グリフ compile は compileComponents
    経由で各コンポーネントの compile の戻り値をそのまま
    書き、判定は glyphName・flags・x/y・アンカー点・
    transform を走査する。実測 (是正前、複合グリフを持つ
    3グリフ合成フォントの展開済み構築形): compile
    インスタンス影 (別オフセットを返す)・compile を
    上書きするサブクラス・compile を持つ duck 構築形は
    plan_bases・make_plan・apply_modify・
    generate_payload・program_from_source (別グリフ指定)
    の全入口を受理し、判定で走査した x=10 と保存内容が
    乖離した (保存・再読込で x=999 へ化ける)。例外・str
    を返す影と compile を持たない duck 構築形、状態依存の
    x・transform プロパティ、グリフ自体の状態依存
    components プロパティも全入口受理・保存内容乖離か
    保存時未捕捉例外となった。transform=None は判定が
    「なし」と読むのに compile が hasattr で有りと読み
    保存時未捕捉例外となった。判定で対象の compile・
    記述子を呼ぶと任意コード実行と副作用が起き、1回の
    戻り値では次回一致も証明できないため、呼ばずに
    fontTools の正規クラスそのものの振る舞い (上書き
    なし) であることだけを確かめる。実在フォントの
    コンポーネント実体は全て GlyphComponent そのもので
    あるため (システムフォントで実測)、誤拒否なしに
    閉じられる。

    境界: 輪郭数-1 (素の値。輪郭数自体が記述子の形も
    対象列が読める範囲で含む) のグリフの全コンポーネント
    について、実体が GlyphComponent のインスタンスである
    こと (欄の形が読める duck 構築形だけを止め、欄欠落・
    範囲外等の形不正は既存のグリフ構造判定の文面・優先順
    を保つためここでは除く)、属性取得
    (__getattribute__/__getattr__) の上書きと辞書差し替え
    がないこと、compile のインスタンス影がなくクラスの
    compile が GlyphComponent のもの (同一オブジェクト)
    で関数の出自が GlyphComponent と一致すること
    (GlyphComponent 自体への差し替えも止める)、compile
    と判定が読む欄 (glyphName・flags・x・y・firstPt・
    secondPt・transform) のクラス記述子がないこと、
    transform=None (scale 系フラグ併存形は既存文面へ
    委ねる) でないことを、既存コード TH070 (新規診断
    なし) で確かめる。本判定を迂回するグリフ自体の
    components 記述子も同じ文面で止める (複合でない素の
    輪郭数では既存受理を維持する)。生データ形・単純・
    輪郭数0・var複合 (輪郭数-2以下)・components が列で
    ない/空の形は既存判定へ委ねる。未実体化の lazy 入力
    は glyf を実体化せず判定を省く (ファイル由来の
    コンポーネントに Python 上書きは生じない)。上書きの
    ないサブクラス・同一関数のクラス再代入・素のクラス
    属性の欄・components tuple・クラス属性の components
    列・stub 形・対象限定入口 (extract_outline・
    cap_height_ref 等) の既存受理は維持する。判定・保存
    経路で呼ばれないコンポーネントメソッド
    (getComponentInfo・decompile・toXML・fromXML・__eq__・
    __ne__) の上書き、components 列・transform 列の
    サブクラス上書き、GSUB 配下等の他のテーブル内部部品
    の compile 上書き、出自まで偽る差し替え等の判定材料
    自体を偽るものは残FAILとする。正常入力バイトは
    不変である。

    compiler122: その残FAILのうち、単純グリフの座標列
    (GlyphCoordinates) の上書き・構築形・_a の形を
    _check_glyph_coordinates_compile で同じ境界に寄せる。
    グリフ compile は compileCoordinates 経由で座標列の
    copy の戻り値を丸め・デルタ化して書き、判定は
    coordinates の件数と _a の値を走査する。実測
    (是正前、単純グリフ H を持つ3グリフ合成フォントの
    展開済み構築形): copy インスタンス影 (別座標を返す)・
    copy を上書きするサブクラスは plan_bases・make_plan・
    apply_modify・generate_payload・program_from_source
    (別グリフ指定) の全入口を受理し、判定で走査した
    x=100 と保存内容が乖離した (保存・再読込で x=999 へ
    化ける)。例外・str を返す影、状態依存の _a・
    coordinates 記述子、__len__・__getitem__・__iter__・
    calcBounds・calcIntBounds・array の上書き、属性取得の
    上書き・辞書差し替えも全入口受理された。形の読める
    duck・点列構築形は program_from_source を受理し保存
    内容が乖離した。_a が list・tuple の形は全入口受理、
    array('f') 等 float64 でない配列は全入口受理・保存時
    未捕捉 TypeError、_a 欠落・None は全入口で未捕捉
    例外となった。判定で対象のメソッド・記述子を呼ぶと
    任意コード実行と副作用が起き、1回の戻り値では次回
    一致も証明できないため、呼ばずに fontTools の正規
    クラスそのものの振る舞い (上書きなし) であることと
    _a が float64 配列であることだけを確かめる。実在
    フォントの座標列実体は全て GlyphCoordinates そのもの
    で _a は array('d') であるため (システムフォントで
    実測)、誤拒否なしに閉じられる。

    境界: 輪郭数正 (素の値。輪郭数自体が記述子の形も
    対象が読める範囲で含む) のグリフの coordinates に
    ついて、実体が GlyphCoordinates のインスタンスで
    あること (形の読める duck・点列構築形だけを止め、
    欠落・None・件数違い等の形不正は既存のグリフ構造
    判定の文面・優先順を保つためここでは除く)、属性
    取得 (__getattribute__/__getattr__) の上書きと辞書
    差し替えがないこと、保存・判定経路が原座標列へ呼ぶ
    copy・__len__・__getitem__・calcBounds・
    calcIntBounds のインスタンス影がなくクラスの各
    メソッドが GlyphCoordinates のもの (同一
    オブジェクト) で関数の出自が一致すること
    (GlyphCoordinates 自体への差し替えも止める)、
    __iter__ の追加・上書きと array 記述子の上書きが
    ないこと、_a のクラス記述子がなく _a が float64
    配列 (array('d') そのもの) であることを、既存コード
    TH070 (新規診断なし) で確かめる。本判定を迂回する
    グリフ自体の coordinates 記述子も同じ文面で止める
    (単純でない素の輪郭数では既存受理を維持する)。
    生データ形・複合・輪郭数0・var複合 (輪郭数-2以下)・
    endPts が読めない形は既存判定へ委ねる。未実体化の
    lazy 入力は glyf を実体化せず判定を省く (ファイル
    由来の座標列に Python 上書きは生じない)。上書きの
    ないサブクラス・同一関数のクラス再代入・素のクラス
    属性の coordinates・_a・stub 形・対象限定入口
    (extract_outline・cap_height_ref 等) の既存受理は
    維持する。原座標列へ呼ばれないメソッド (toInt・
    absoluteToRelative・translate・scale・transform・
    append・extend・__setitem__・__eq__ 等。copy の
    戻り値である正規クラスへ呼ばれるものを含む) の
    上書き、endPts・flags 列のサブクラス上書き、GSUB
    配下等の他のテーブル内部部品の compile 上書き、
    出自まで偽る差し替え等の判定材料自体を偽るものは
    残FAILとする。正常入力バイトは不変である。

    compiler123 系統D: その残FAILのうち、単純グリフの
    endPtsOfContours・flags 列のサブクラス上書きと
    グリフ自体の同欄記述子・列要素 (int サブクラス) の
    演算上書きを _check_glyph_contour_sequences_compile
    で同じ境界に寄せる (GSUB 配下は系統Aの担当であり
    重ならない)。グリフ compile は compileCoordinates
    経由で endPts を反復して書き flags を
    compileDeltasGreedy で反復し、判定は両列の件数・
    反復・添字を走査する。実測 (是正前、単純グリフ H
    を持つ3グリフ合成フォントの展開済み構築形):
    状態依存の __iter__ を持つ endPts・flags 列
    サブクラスと状態依存の endPts・flags 記述子は
    全入口 (plan_bases・make_plan・apply_modify・
    generate_payload・program_from_source) を受理し、
    判定で走査した endPts=[3]・flags=[1,1,1,1] と保存
    内容が乖離した (保存・再読込で endPts=[1] へ化けて
    座標が壊れる／flags が全て off-curve へ化ける形を
    確認)。__getitem__・__len__・__bool__ の上書き、
    flags 要素の __or__ 上書きも受理され保存内容が
    乖離した。判定で対象のメソッド・記述子を呼ぶと
    任意コード実行と副作用が起き、1回の戻り値では
    次回一致も証明できないため、呼ばずに列の反復・
    添字・件数が基底列 (list・tuple・array・bytes・
    bytearray) そのものの振る舞いであることだけを
    確かめる。実在フォントの endPts は全て list、
    flags は全て bytearray、要素は全て素の int である
    ため (システムフォントで実測)、誤拒否なしに
    閉じられる。あわせて座標列判定が endPts 列
    サブクラスを「読めない形」として委ね座標列判定
    自体を迂回していた形も、基底クラスの素の値で
    点数を読むよう寄せる (上書きメソッドは呼ばない)。

    境界: 輪郭数正 (素の値。輪郭数自体が記述子の形も
    対象が読める範囲で含む) のグリフの
    endPtsOfContours・flags について、グリフ自体の
    同欄記述子がないこと、列サブクラスの __iter__・
    __getitem__・__len__ が基底列のもの (同一
    オブジェクト) で __bool__ の追加がないこと、
    list・tuple 要素の int サブクラスが判定・保存の
    呼ぶ演算 (__index__・__or__・__ror__・__and__・
    __rand__・__eq__・__ne__・__lt__・__le__・__gt__・
    __ge__・__add__・__radd__) を上書きしていない
    ことを、既存コード TH070 (新規診断なし) で
    確かめる。生データ形・複合・輪郭数0・var複合
    (輪郭数-2以下)・欠落・列でない形・要素の形不正は
    既存判定へ委ねる。未実体化の lazy 入力は glyf を
    実体化せず判定を省く。上書きのない列サブクラス・
    同一メソッドの再代入・素のクラス属性の列・
    tuple・array 形の endPts、bytes・list・tuple・
    array 形の flags、上書きのない int サブクラス
    要素、呼ばれないメソッド (__contains__・
    __reversed__・append 等) の上書きと列への
    インスタンス影、stub 形・対象限定入口
    (extract_outline・cap_height_ref 等) の既存受理は
    維持する。GSUB 配下等の他のテーブル内部部品の
    compile 上書き、components 列・transform 列等の
    他の列サブクラス上書き、出自・__class__ まで偽る
    差し替え等の判定材料自体を偽るものは残FAILと
    する。正常入力バイトは不変である。

    compiler124 系統D: その残FAILのうち、複合グリフの
    components 列のサブクラス上書きを
    _check_glyph_component_compile で同じ境界に寄せる
    (BASE・STAT・MATH 内部部品・OS/2 は系統Aの担当で
    あり重ならないグリフ内部部品である)。グリフ compile
    は compileComponents 経由で components の件数・添字を
    読み、判定・平坦化は反復で走査し、有無は真理値で
    読む。実測 (是正前、複合グリフ A が H を x=10 で
    参照する3グリフ合成フォントの展開済み構築形):
    反復では x=10 のコンポーネントを返し素の値が x=999
    である状態依存の __iter__ サブクラス、判定中は件数1
    で保存時に件数2となり x=999 の2件目が混入する
    状態依存の __len__ サブクラス、素の値が空列なのに
    __bool__・__iter__ でコンポーネントがあるように
    見せるサブクラスは全入口 (plan_bases・make_plan・
    apply_modify・generate_payload・
    program_from_source) を受理し、保存内容が走査内容と
    乖離した／保存時未捕捉例外となった。__getitem__・
    __bool__ の上書きも受理された。単純グリフへ付着した
    components 列は素の形では既存構造判定が件数で止める
    が、__len__ が0を返すサブクラスはその件数読みを
    迂回して全入口受理され、付着列が黙って落ちた。
    判定で対象のメソッドを呼ぶと任意コード実行と副作用
    が起き、1回の戻り値では次回一致も証明できないため、
    呼ばずに列の反復・添字・件数・真理値が基底列
    (list・tuple) そのものの振る舞いであることだけを
    確かめる。実在フォントの components は全て list で
    あるため (システムフォントで実測)、誤拒否なしに
    閉じられる。

    境界: 輪郭数-1 (素の値。輪郭数自体が記述子の形も
    対象列が読める範囲で含む) のグリフの components に
    ついて、列サブクラスの __iter__・__getitem__・
    __len__ が基底列のもの (同一オブジェクト) で
    __bool__ の追加がないことを、既存コード TH070
    (新規診断なし) で確かめる。素の値が空の列でも
    上書きが有無・内容を捏造し得るため除かない。
    単純・輪郭数0グリフへ付着した素の値が非空の列では、
    既存構造判定の件数読みを迂回させる __len__ 上書き
    だけを同じ文面で止める。生データ形・var複合
    (輪郭数-2以下)・欠落・列でない形・輪郭数の形不正は
    既存判定へ委ねる。未実体化の lazy 入力は glyf を
    実体化せず判定を省く。上書きのない列サブクラス・
    同一メソッドの再代入・素のクラス属性の列・tuple 形、
    呼ばれないメソッド (__contains__・__reversed__・
    append 等) の上書きと列へのインスタンス影、stub 形・
    対象限定入口 (extract_outline・cap_height_ref 等) の
    既存受理は維持する。transform 列・tables 列・cmap
    辞書等の他の列・辞書サブクラス上書き、判定/保存経路
    で呼ばれないメソッド上書き、出自・__class__ まで
    偽る差し替え等の判定材料自体を偽るものは残FAILと
    する。正常入力バイトは不変である。

    compiler125 系統D: その残FAILのうち、複合グリフの
    コンポーネント transform 列 (外側と各行) の
    サブクラス上書きを _check_glyph_component_compile で
    同じ境界に寄せる (系統Aの担当域とは重ならない
    グリフ内部部品である)。判定・保存段
    (GlyphComponent.compile) は transform と各行を反復
    して走査・書き、平坦化・bbox は transform[0][1] 等の
    添字で読み、座標変換は t[0][0] 等の添字で読む。
    実測 (是正前、複合グリフ A が H を参照する3グリフ
    合成フォントの展開済み構築形): 反復では
    [[0.5,0],[0,0.5]] を見せ素の値が [[0.25,0],[0,0.25]]
    である状態依存の __iter__ サブクラス (外側・行とも)、
    素の値が空列なのに __iter__ で正常な行列を見せる
    サブクラス、__getitem__ 上書き (外側・行とも) は
    全入口 (plan_bases・make_plan・apply_modify・
    generate_payload・program_from_source) を受理し、
    保存内容が走査内容と乖離した。判定で対象のメソッド
    を呼ぶと任意コード実行と副作用が起き、1回の戻り値
    では次回一致も証明できないため、呼ばずに列の反復・
    添字が基底列 (list・tuple) そのものの振る舞いである
    ことだけを確かめる。実在フォントの transform は
    外側・行とも全て list であるため (システムフォント
    で実測)、誤拒否なしに閉じられる。

    境界: 輪郭数-1 (素の値。輪郭数自体が記述子の形も
    対象列が読める範囲で含む) のグリフの各コンポーネント
    の transform について、外側と素の値で読める各行の
    列サブクラスの __iter__・__getitem__ が基底列のもの
    (同一オブジェクト) であることを、既存コード TH070
    (新規診断なし) で確かめる。素の値が空・1行・範囲外
    でも上書きが反復で正常な行列を捏造し得るため
    除かない。生データ形・var複合 (輪郭数-2以下)・
    transform 欠落・列でない形 (str・dict・array 等)・
    行が列でない形 (array・range・dict 等)・
    transform=None 等の既存形は既存判定・既存受理へ
    委ねる。未実体化の lazy 入力は glyf を実体化せず
    判定を省く。上書きのない列サブクラス・同一メソッド
    の再代入・素のクラス属性の transform・tuple 形、
    内容を決めない __len__・__bool__ (外側では呼ばれず
    行では長さヒントのみ) と呼ばれないメソッド
    (__contains__・__reversed__・append 等) の上書きと
    列へのインスタンス影、要素 (数値サブクラス) の
    演算上書き、stub 形・対象限定入口
    (extract_outline・cap_height_ref 等) の既存受理は
    維持する。tables 列・cmap 辞書・kernTables 列・
    kernTable 辞書・names 列等の他の列・辞書サブクラス
    上書き、判定/保存経路で呼ばれないメソッド上書き、
    出自・__class__ まで偽る差し替え等の判定材料自体を
    偽るものは残FAILとする。正常入力バイトは不変である。
    """
    if not isinstance(font, TTFont):
        return            # stub 形は既存境界を維持する
    tables = getattr(font, "tables", None)
    if not isinstance(tables, dict):
        return
    glyf_table = tables.get("glyf")
    if glyf_table is None:
        return            # 未実体化・欠落・None は既存判定へ
    try:
        glyphs = object.__getattribute__(glyf_table, "glyphs")
    except AttributeError:
        return            # 欠落は既存判定へ委ねる
    if not isinstance(glyphs, dict):
        return            # 辞書形は既存判定へ委ねる
    # グリフ順が定まる場合は順内のグリフだけを判定し、
    # 余分な辞書項目は既存の余分項目診断 (compiler93) の
    # 文面を保つ。順が導出できない形は全項目を判定する。
    order = getattr(font, "__dict__", {}).get("glyphOrder")
    if not isinstance(order, (list, tuple)) \
            or not _all_str_names(order):
        try:
            glyf_fields = object.__getattribute__(
                glyf_table, "__dict__")
        except AttributeError:
            glyf_fields = {}
        order = glyf_fields.get("glyphOrder") \
            if isinstance(glyf_fields, dict) else None
    if not isinstance(order, (list, tuple)) \
            or not _all_str_names(order):
        try:
            order = font.getGlyphOrder()
        except Exception:
            order = None
    missing_glyph = object()
    if isinstance(order, (list, tuple)) \
            and _all_str_names(order):
        # compiler132 系統C: 項目列は zip+map で遅延取得する
        # (辞書に無い名は missing_glyph で飛ばし、従来どおり
        # 余分・欠落の診断は既存判定へ委ねる)。
        if type(glyphs) is dict:
            items = zip(order, map(glyphs.get, order,
                                   _repeat_absent(missing_glyph)))
        else:
            items = [(name, glyphs[name]) for name in order
                     if name in glyphs]
        # compiler132 系統C: order_set は展開済みグリフの副判定で
        # だけ要るため、要る時まで作らない (生データ形が大半)。
        order_set = None
        order_valid = True
    else:
        items = list(glyphs.items())
        order_set = None
        order_valid = False
    # compiler133 系統C (性能、結果不変): 項目列の反復・取得で
    # 利用者コードが走り得ない形では、クラス側判定 (属性取得・
    # 実体の同一性) をグリフごとに繰り返さず、利用者コードが
    # 走り得たグリフ (影・展開済み副判定・サブクラス等) の後
    # だけ再検証する。遅延 zip の形は順・辞書キーとも正確型
    # str の場合だけ対象とし (str サブクラスの __hash__/__eq__
    # 経由の書換えを捕捉するため)、項目列を実体化した形は
    # 反復自体では利用者コードが走らない。同一性判定そのもの
    # は弱めず、再検証時は従来どおり全実体を同一性で比べる。
    if not order_valid or type(glyphs) is not dict:
        items_no_user_code = True
    else:
        items_no_user_code = type(order) in (list, tuple) \
            and set(map(type, order)) <= {str} \
            and set(map(type, glyphs)) <= {str}
    # compiler130 系統C (性能、結果不変): 実在フォントのグリフは
    # 全て Glyph そのもの (type が Glyph) であり、その場合クラス側
    # 判定 (owner 解決と出自) はグリフによらず同一である。従来は
    # 全グリフ×19メソッドで vars(Glyph)・MRO 走査・出自 getattr を
    # 繰り返していた (DejaVu 6,253グリフで1回約0.10秒、Modify
    # 全量では入口ごとに8回)。type が Glyph のグリフに限り、
    # メソッドごとの (vars(Glyph) の実体, 出自判定) をこの呼出内
    # だけで保持して再利用する。owner は MRO 先頭の Glyph 自身で
    # あるため vars(owner)[method] is expected は自明に真であり、
    # 残る出自判定だけが保持対象である。保持は実体の同一性で
    # 検証し、Glyph への差し替え・削除・追加が呼出の途中で起き
    # れば再計算する。Glyph.__module__/__qualname__ の変更も
    # グリフごとに検出して保持を捨てる。サブクラス・構築形は
    # 従来経路のままである。実体の __module__/__qualname__ を
    # 同一オブジェクトのまま呼出途中で書き換える形は、判定材料
    # 自体を偽る既存の残FAILの範囲である。診断の優先順・文面は
    # 不変である (影判定を先に行う順序も保つ)。
    # compiler131 系統C (性能、結果不変): compiler130 の呼出内保持を
    # さらに寄せる。(a) メソッド列をグリフごとのタプル生成でなく
    # 呼出内定数にする。(b) type が Glyph のグリフでは、クラス側
    # 実体の列を map の同一性比較で一括検証し (差し替え・削除・
    # 追加・出自変更は従来どおりグリフごとに検出して再計算する)、
    # インスタンス影は辞書キー集合との積集合で探し、影がある形
    # だけ従来のメソッド順 (影判定とクラス側判定の交互) へ戻す。(c) 属性取得判定は MRO が
    # 呼出開始時と同一オブジェクトの間だけ __getattr__ の在否を
    # 直接見る形にし、MRO が変われば従来の走査へ戻す。
    # (d) 生データ形では副判定3件がいずれも冒頭で戻るため、
    # 呼出自体を省く (判定内容は同一)。
    glyph_vars = vars(Glyph)
    glyph_vars_get = glyph_vars.get
    glyph_methods = ("compile", "compileCoordinates",
                     "compileComponents",
                     "expand", "decompileComponents",
                     "decompileVarComponents",
                     "decompileCoordinates",
                     "decompileCoordinatesRaw",
                     "isComposite", "isVarComposite",
                     "recalcBounds",
                     "tryRecalcBoundsComposite",
                     "getCoordinates", "_getCoordinates",
                     "compileVarComponents",
                     "compileDeltasGreedy",
                     "compileDeltasForSpeed",
                     "getMaxpValues",
                     "getCompositeMaxpValues")
    glyph_method_set = frozenset(glyph_methods)
    glyph_absent = object()
    object_vars = vars(object)
    object_getattribute = object.__getattribute__
    glyph_mro_snap = Glyph.__mro__

    def glyph_class_snap():
        """(実体列, 最初の出自不正index|None, module, qualname)。"""
        entities = []
        first_bad = None
        module = Glyph.__module__
        qualname = Glyph.__qualname__
        for index, method in enumerate(glyph_methods):
            if method not in glyph_vars:
                entities.append(glyph_absent)
                continue
            expected = glyph_vars[method]
            entities.append(expected)
            if first_bad is None and not (
                    getattr(expected, "__module__", None) == module
                    and getattr(expected, "__qualname__", None)
                    == qualname + "." + method):
                first_bad = index
        return tuple(entities), first_bad, module, qualname

    glyph_entities = None
    glyph_first_bad = None
    glyph_snap_module = glyph_snap_qualname = None
    class_dirty = True
    glyph_attr_bad = None
    for name, glyph in items:
        if glyph is missing_glyph:
            continue
        exact_glyph = type(glyph) is Glyph
        if not exact_glyph and not isinstance(glyph, Glyph):
            # compile 構築形は保存内容が走査内容と乖離し
            # 得る (compiler112 のテーブル構築形と同境界)。
            raise ModifyError(
                TH070,
                f"グリフ {name!r} の実体がグリフでなく"
                "構造として読めない")
        # 属性取得の上書きは、判定で読んだ輪郭と保存時に
        # compile が読む内容・compile 自体の解決を乖離させ
        # 得る (compiler112 のテーブルと同境界)。
        if exact_glyph and Glyph.__mro__ is glyph_mro_snap:
            if not class_dirty and glyph_attr_bad is not None:
                attr_bad = glyph_attr_bad
            else:
                attr_bad = Glyph.__getattribute__ \
                    is not object_getattribute or (
                        "__getattr__" in glyph_vars
                        and not Glyph.__module__.startswith(
                            "fontTools.")) or (
                        "__getattr__" in object_vars
                        and not object.__module__.startswith(
                            "fontTools."))
                # MRO が (Glyph, object) 以外の形では上記は
                # 不足するため、その形だけ従来走査で補う。
                if not attr_bad and len(glyph_mro_snap) > 2:
                    attr_bad = any(
                        "__getattr__" in vars(cls)
                        and not cls.__module__.startswith(
                            "fontTools.")
                        for cls in glyph_mro_snap[1:-1])
                glyph_attr_bad = attr_bad
        else:
            if exact_glyph:
                # MRO が変わった形はクラス側も再検証する。
                class_dirty = True
                glyph_attr_bad = None
            attr_bad = type(glyph).__getattribute__ \
                is not object_getattribute or any(
                    "__getattr__" in vars(cls)
                    and not cls.__module__.startswith(
                        "fontTools.")
                    for cls in type(glyph).__mro__)
        if attr_bad:
            raise ModifyError(
                TH070,
                f"グリフ {name!r} の属性取得が上書きされて"
                "おり保存内容が定まらない")
        try:
            # compiler132: 属性取得の上書き判定を通過した後であり、
            # __getattribute__ は object のものと確認済みのため、
            # 直接の __dict__ 取得で同じ辞書が得られる。
            fields = glyph.__dict__
        except AttributeError:
            fields = None
        if type(fields) is not dict:
            raise ModifyError(
                TH070,
                f"グリフ {name!r} の実体がグリフでなく"
                "構造として読めない")
        # compiler114: compile 系3件に加え、compile・保存・
        # 判定経路が内部で呼ぶ補助メソッド14件も同じ境界で
        # 判定する (内部影は compile 系だけであり、
        # _is_internal_glyph_compile は補助メソッドの影を
        # 認めない)。判定ではいずれも呼ばない。
        raw_data_present = None
        if exact_glyph:
            fields_exact_str_keys = items_no_user_code \
                and set(map(type, fields)) <= {str}
            # compiler132: 影なしが通常形であり、集合を作らず
            # isdisjoint で済ませる。影がある形だけ積集合を作る。
            shadowed = None if glyph_method_set.isdisjoint(fields) \
                else fields.keys() & glyph_method_set
            if shadowed:
                # 影判定は対象オブジェクトの属性取得を伴い得る
                # ため、影がある形だけ従来のメソッド順 (影判定と
                # クラス側判定の交互) をそのまま行う。
                for index, method in enumerate(glyph_methods):
                    if method in shadowed and not                             _is_internal_glyph_compile(
                                glyph, fields, method,
                                dict.__getitem__(fields, method)):
                        raise ModifyError(
                            TH070,
                            f"グリフ {name!r} の {method} が上書き"
                            "されており保存内容が定まらない")
                    if glyph_entities is None                             or Glyph.__module__                             is not glyph_snap_module                             or Glyph.__qualname__                             is not glyph_snap_qualname                             or not all(map(
                                _is_identical,
                                map(glyph_vars_get, glyph_methods,
                                    _repeat_absent(glyph_absent)),
                                glyph_entities)):
                        (glyph_entities, glyph_first_bad,
                         glyph_snap_module,
                         glyph_snap_qualname) = glyph_class_snap()
                    if glyph_first_bad == index:
                        raise ModifyError(
                            TH070,
                            f"グリフ {name!r} の {method} が上書き"
                            "されており保存内容が定まらない")
                class_dirty = True
            else:
                can_skip_class_check = items_no_user_code \
                    and not class_dirty \
                    and fields_exact_str_keys \
                    and glyph_entities is not None \
                    and Glyph.__module__ is glyph_snap_module \
                    and Glyph.__qualname__ is glyph_snap_qualname
                if not can_skip_class_check and (
                        glyph_entities is None
                        or Glyph.__module__
                        is not glyph_snap_module
                        or Glyph.__qualname__
                        is not glyph_snap_qualname
                        or not all(map(
                            _is_identical,
                            map(glyph_vars_get, glyph_methods,
                                _repeat_absent(glyph_absent)),
                            glyph_entities))):
                    (glyph_entities, glyph_first_bad,
                     glyph_snap_module,
                     glyph_snap_qualname) = glyph_class_snap()
                if glyph_first_bad is not None:
                    method = glyph_methods[glyph_first_bad]
                    raise ModifyError(
                        TH070,
                        f"グリフ {name!r} の {method} が上書き"
                        "されており保存内容が定まらない")
                raw_data_present = dict.get(fields, "data") \
                    is not None
                # 生データ形でキーも正確型 str なら、この
                # グリフの処理では利用者コードが走っておらず
                # 次のグリフでもクラス側判定を再利用できる。
                # 展開済み形は副判定で利用者コードが走り得る。
                class_dirty = not (
                    fields_exact_str_keys and raw_data_present)
        else:
            for method in glyph_methods:
                if dict.__contains__(fields, method) \
                        and not _is_internal_glyph_compile(
                            glyph, fields, method,
                            dict.__getitem__(fields, method)):
                    raise ModifyError(
                        TH070,
                        f"グリフ {name!r} の {method} が上書き"
                        "されており保存内容が定まらない")
                if method not in vars(Glyph):
                    # fontTools 4.69.1 removed
                    # decompileVarComponents /
                    # compileVarComponents / isVarComposite (and
                    # older fontTools lacks _getCoordinates /
                    # compileDeltasForSpeed).  A method this
                    # fontTools does not have is never called on
                    # the compile / save path; the
                    # instance-shadow check above still applies.
                    # compiler128 clean-env measured.
                    continue
                expected = vars(Glyph)[method]
                owner = next(
                    cls for cls in type(glyph).__mro__
                    if method in vars(cls))
                if vars(owner)[method] is not expected \
                        or getattr(expected, "__module__", None) \
                        != Glyph.__module__ \
                        or getattr(expected, "__qualname__",
                                   None) \
                        != Glyph.__qualname__ + "." + method:
                    raise ModifyError(
                        TH070,
                        f"グリフ {name!r} の {method} が上書き"
                        "されており保存内容が定まらない")
            class_dirty = True
        if raw_data_present is None:
            raw_data_present = dict.get(fields, "data") is not None
        if raw_data_present:
            continue      # 生データ形は副判定3件とも冒頭で戻る
        if order_set is None and order_valid:
            order_set = set(order)
        _check_glyph_component_compile(
            name, glyph, fields, order_set)
        # compiler122: 単純グリフの座標列 (GlyphCoordinates)
        # の copy 等の上書き・構築形・_a の形も同じ境界で
        # 判定する (判定本体は
        # _check_glyph_coordinates_compile)。判定では対象の
        # メソッド・記述子を呼ばない。
        _check_glyph_coordinates_compile(name, glyph, fields)
        # compiler123 系統D: 単純グリフの endPtsOfContours・
        # flags 列のサブクラス上書き・同欄記述子・要素演算
        # 上書きも同じ境界で判定する (判定本体は
        # _check_glyph_contour_sequences_compile)。判定では
        # 対象のメソッド・記述子を呼ばない。
        _check_glyph_contour_sequences_compile(
            name, glyph, fields)


# compiler87: 生単純・輪郭数0グリフの消費長検証は内容だけで
# 決まるため、検証済み生データをキャッシュし入口ごとの再走査を
# 避ける (loca 区間判定のキャッシュと同趣旨)。
# compiler131 系統C (性能、結果不変): 値は単純・輪郭数0では点数、
# 複合では (参照 gid 列, (gid, アンカー|None) 列) とし、複合の
# 内容だけで決まる検証 (切断・scale 排他・末尾等) も保持する。
# グリフ順に依存する参照名解決と gid 範囲判定だけは命中時にも
# 行い、範囲外の文面・順序は従来どおりである。単純形は命中時に
# endPts の再読も省く (同一内容で検証済みのため)。
_GLYPH_RAW_OK_CACHE: dict[bytes, object] = {}
_GLYPH_RAW_HYBRID_OK = frozenset(
    ("data", "numberOfContours", "xMin", "yMin", "xMax", "yMax"))


def _check_glyph_structure(font: TTFont) -> None:
    """壊れた展開済みグリフと平坦化不能な複合を TH070 で止める
    (compiler87)。

    compiler86 の残FAILは2クラスだった。第一に、形の壊れた
    展開済みグリフ (非整数・bool・None・欠落の
    numberOfContours、名前の読めない・欠落したコンポーネント、
    endPts/coordinates/flags の型・件数不整合等) は計画段
    (plan_bases / make_plan) を受理し、apply_modify 後段か
    保存時に未捕捉例外 (TypeError / AttributeError /
    struct.error / AssertionError 等) になるか、輪郭・座標・
    コンポーネントが黙って落ちた壊れた出力になっていた。
    実測 (是正前): numberOfContours='x' は計画受理・適用で
    TypeError、1.0・None は保存で struct.error、True は
    1 として黙って出力、グリフ実体が None・文字列・
    object() の形は計画段自体が未捕捉 AttributeError、
    endPts 件数違い・空・減少・座標数超過は保存で例外か
    読戻し不能な出力、coordinates が list・None・文字列、
    flags 欠落・件数違い、座標の NaN・inf・int16 デルタ超過、
    bbox の非整数・欠落・int16 範囲外、components が
    None・文字列・要素 None、コンポーネント名が
    list・None・int・欠落・グリフ順に無い名、flags 非整数、
    x/y・firstPt/secondPt・transform の型・範囲不正、
    scale フラグだけあって transform が無い形 (scale が
    黙って落ちる)、生データと展開済み属性の併存 (どちらが
    正か定まらず一方は黙って落ちる)、輪郭数0に座標・
    コンポーネントが付いた形 (黙って落ちる)
    がいずれも素通りしていた。第二に、循環複合グリフ
    (自己循環・相互循環・長さ3以上の循環、生・展開済み
    とも) と欠落コンポーネント・範囲外 gid の複合は
    平坦化できず maxp 実態・bbox 実態を証明できないまま
    全入口で受理・出力されていた (循環は出力自体は
    書けるため、頭打ち・未計上のまま壊れた意味論の
    フォントが黙って生成されていた)。

    平坦化不能形を止める根拠: 複合の展開後点数・輪郭数・
    深さと bbox 実態は、参照グラフが有限 DAG で参照先が
    全て存在して初めて定まる。循環・欠落では実態が定まらず、
    宣言保持・頭打ち・部分計上のどれへ寄せても maxp・
    bbox が実態を包含する保証が失われるため、修復せず
    構造として読めない入力として既存コード TH070
    (新規診断なし、仕様5.7.1.4節、compiler62〜86 と同扱い)
    で全直接入口 (open_input・plan_bases・make_plan・
    apply_modify、modify_file は open_input 経由) 共通に
    部分変更前に止める。診断優先順は構造不正 TH070 群の
    一部として TH063 (maxp 実態超過) より先である
    (要素数65,536の循環・欠落形も TH070 が先に立つ)。
    疑い直す条件: 循環・欠落を保持したまま平坦化実態を
    証明する代替意味論 (例: 循環を空として扱う規範) が
    仕様へ明記された場合、または実在フォントに循環・
    欠落複合が正当な形として存在する実測が出た場合。

    compiler88 で残FAILのうちアンカー点番号の実在範囲と
    保持される形の一部を是正した。実測 (是正前): 先行点の
    無いアンカー・firstPt が先行コンポーネントの平坦化
    点数以上 (ファントム点相当の同値含む)・secondPt が
    参照先の平坦化点数以上・空コンポーネントへの
    アンカーは全入口受理・出力され、出力の
    getCoordinates は IndexError、ヘッダ bbox 実態修復も
    証明不能として破損ヘッダのままだった (参照点が
    実在せずオフセットの意味が定まらない)。
    SCALED_COMPONENT_OFFSET と UNSCALED_COMPONENT_OFFSET
    の両立て (xy 形で transform がある場合) も受理・
    保持され、getCoordinates は AssertionError、bbox
    実態は証明不能だった (オフセットをスケール前後
    どちらで解釈するか定まらない)。展開済み単純形の
    flags に符号化ビット 0x3e (x/y-short・repeat・
    x/y-same) が立った形は、fontTools の展開では
    生じない形 (展開済み flags は on-curve と予約
    ビットのみ) で、保存時に符号化ビットが座標列の
    解釈を変えて座標が黙って壊れるか (0x02/0x04/0x10/
    0x20)、未捕捉 IndexError になった (0x08)。これら
    は意味が定まらない・黙って壊れる形として既存コード
    TH070 で止める。アンカー判定は循環検出の後に行い、
    平坦化点数は DAG 上でメモ化して 65,536 で頭打ちに
    する (アンカー値は uint16 のため判定は正確)。
    疑い直す条件: ファントム点等、平坦化点列の外を
    指すアンカーに意味を与える代替意味論が仕様へ明記
    された場合、または実在フォントに範囲外アンカー・
    両立てが正当な形として存在する実測が出た場合。

    判定はグリフ順の全グリフについて、生データ形は
    ヘッダ・endPts 単調非減少・命令列・フラグ/座標消費長・
    コンポーネント列 (参照 gid 範囲・scale フラグの排他・
    SCALED/UNSCALED 両立ての排他・アンカー点番号の
    実在範囲・消費長・末尾ゼロパディングのみ) を、
    展開済み形は
    numberOfContours の型、bbox 4欄の int16 整数性
    (輪郭数0は欠落可、存在すれば同じ型)、単純形の
    endPts 件数・単調非減少・coordinates (GlyphCoordinates・
    有限・丸め後デルタ int16) と flags の件数一致・
    符号化ビット不在、
    複合形の components 非空列・参照名の実在・flags の
    uint16 整数性・xy/アンカーの排他と型範囲と実在範囲・
    SCALED/UNSCALED 両立ての排他・transform
    の 2x2 有限 F2DOT14 範囲、輪郭数0・単純・複合で
    使われない属性 (座標・コンポーネント等) が非空で
    ないこと、program が読める命令列であることを見る。
    最後に参照グラフの循環を検出する。一方、次は既存受理
    として維持する: 空グリフ・輪郭数0 (手作業 program は保存されず
    数えない既存境界・埋め込み命令保持形を含む)・単純・複合・菱形複合・
    空コンポーネント参照、空輪郭
    (endPts 同値。compiler85/86 の輪郭数境界形)、float 座標と float の x/y
    (保存時丸めで意味が定まる)、transform だけあって
    scale フラグが無い形 (保存時にフラグが定まる)、
    tuple・array 形の endPts/flags、list・tuple 形の
    flags、scale 0 (一様・x のみ・y のみ) と特異な
    2x2・負スケール (意味が定まり bbox・平坦化も正しく
    数えられる。x スケール0は実在フォントに3件)、
    予約フラグビット (複合 0xe000 は保存時に落ちて
    意味が保たれ、点 0xc0 は保持され無視されて座標は
    壊れない。head 予約ビット不判定の前例と同境界)、
    OVERLAP と NON_OVERLAPPING の両立て・USE_MY_METRICS
    複数 (後者は DejaVu に実在2件)・アンカーへの
    ROUND_XY_TO_GRID・効かない形の SCALED/UNSCALED
    両立て (アンカー形・transform 無し) 等、構造と
    実態証明を壊さない保持形、
    ちょうど65,535点/輪郭/要素 (TH063 判定の担当。
    グリフ順に無い余分な glyf 辞書項目は compiler93 で
    _check_glyf_glyph_order が TH070 とする)。正常入力の
    生成バイトは不変である (システムの glyf フォント
    1,844件・全1,830,636グリフ・複合要素1,160,574件・
    単純点52,933,281点で、アンカー使用0件・複合/点
    予約ビット0件・SCALED/UNSCALED 両立て0件・
    OVERLAP 両立て0件、x スケール0が3件、
    USE_MY_METRICS 複数が2件を実測。循環・欠落・
    範囲外アンカーの実在形は無い)。
    """
    if "glyf" not in font:
        raise ModifyError(TH070, "必須テーブル glyf がない")
    try:
        order = font.getGlyphOrder()
    except Exception:
        # グリフ順が証明できない形は、順導出失敗の原因である
        # post 形式等の既存 TH070 判定へ委ねる (診断文面と
        # 優先順を変えない。compiler84 の境界と同形)。
        return
    if not isinstance(order, (list, tuple)) \
            or not _all_nonempty_str_names(order):
        raise ModifyError(
            TH070, "glyphOrder がグリフ名の列でなく"
            "構造として読めない")
    try:
        glyf_table = font["glyf"]
    except Exception as e:
        raise ModifyError(
            TH070,
            f"glyf テーブルが読めず構造として読めない: {e}"
        ) from e
    glyphs = getattr(glyf_table, "glyphs", None)
    if not isinstance(glyphs, dict):
        raise ModifyError(
            TH070, "glyf.glyphs が辞書でなく構造として読めない")
    # compiler132 系統C: order_set は展開済み複合の参照名判定で
    # だけ要るため遅延生成する (生データ形が大半の通常入力)。
    order_set = None
    missing = object()

    def fail(gid, name, reason):
        raise ModifyError(
            TH070,
            f"gid={gid} のグリフ {name!r} が構造として"
            f"読めない ({reason})")

    def is_int(value):
        return isinstance(value, int) \
            and not isinstance(value, bool)

    def is_num(value):
        return (isinstance(value, (int, float))
                and not isinstance(value, bool)
                and math.isfinite(value))

    edges: dict[str, tuple] = {}
    # compiler88: アンカー実在範囲の判定材料。anchor_glyphs は
    # アンカーを含む複合だけに (参照名, (firstPt, secondPt)|None)
    # の列を持ち、base_counts は単純・空グリフの点数を持つ。
    anchor_glyphs: dict[str, tuple] = {}
    base_counts: dict[str, int] = {}

    def check_raw(gid, name, raw):
        """生グリフデータを検証し、(参照名列|None, 点数|None)
        を返す。複合は参照名列、単純・空は点数を返す。"""
        if not raw:
            return None, 0
        if len(raw) < 10:
            if any(raw):
                fail(gid, name,
                     f"ヘッダ長未満の非ゼロデータ {len(raw)}B")
            return None, 0
        cache_key = raw if type(raw) is bytes else bytes(raw)
        cached = _GLYPH_RAW_OK_CACHE.get(cache_key)
        if cached is not None:
            if type(cached) is int:
                return None, cached
            comp_gids, spec_gids, has_anchor = cached
            if max(comp_gids) >= len(order):
                for comp_gid in comp_gids:
                    if comp_gid >= len(order):
                        fail(gid, name,
                             f"コンポーネント gid={comp_gid} が"
                             f"グリフ数 {len(order)} の範囲外")
            if has_anchor:
                anchor_glyphs[name] = tuple(
                    (order[g], anchor) for g, anchor in spec_gids)
            return tuple(map(order.__getitem__, comp_gids)), None
        # compiler133 系統C: ヘッダ・コンポーネント列はバイト
        # 直接読で済ませる (struct.unpack_from と同値)。
        n_contours = (raw[0] << 8) | raw[1]
        if 32768 <= n_contours <= 65534:
            fail(gid, name,
                 f"輪郭数 {n_contours - 65536} が -2以下 "
                 "(var複合・未定義) で対象外")
        if n_contours == 65535:
            comps = []
            comp_gids = []
            specs = []
            spec_gids = []
            pos = 10
            have_instructions = False
            while True:
                if pos + 4 > len(raw):
                    fail(gid, name, "コンポーネント列が切断")
                flags = (raw[pos] << 8) | raw[pos + 1]
                comp_gid = (raw[pos + 2] << 8) | raw[pos + 3]
                pos += 4
                if comp_gid >= len(order):
                    fail(gid, name,
                         f"コンポーネント gid={comp_gid} が"
                         f"グリフ数 {len(order)} の範囲外")
                comps.append(order[comp_gid])
                comp_gids.append(comp_gid)
                scale_bits = flags & (0x0008 | 0x0040 | 0x0080)
                if scale_bits & (scale_bits - 1):
                    fail(gid, name,
                         "scale 系フラグが複数立っており"
                         "消費長が一意に定まらない")
                # compiler88: xy 形で scale がある場合の
                # SCALED/UNSCALED 両立てはオフセット解釈が
                # 定まらない。アンカー形・scale 無しでは
                # 効かないため従来どおり受理する。
                if flags & 0x1800 == 0x1800 and flags & 0x0002 \
                        and scale_bits:
                    fail(gid, name,
                         "SCALED_COMPONENT_OFFSET と "
                         "UNSCALED_COMPONENT_OFFSET が両方"
                         "立っておりオフセットのスケール解釈が"
                         "定まらない")
                arg_len = 4 if flags & 0x0001 else 2
                if pos + arg_len > len(raw):
                    fail(gid, name, "コンポーネント列が切断")
                if flags & 0x0002:
                    specs.append((order[comp_gid], None))
                    spec_gids.append((comp_gid, None))
                else:
                    anchor = (((raw[pos] << 8) | raw[pos + 1],
                               (raw[pos + 2] << 8)
                               | raw[pos + 3])
                              if arg_len == 4
                              else (raw[pos], raw[pos + 1]))
                    specs.append((order[comp_gid], anchor))
                    spec_gids.append((comp_gid, anchor))
                pos += arg_len
                if flags & 0x0008:
                    pos += 2
                elif flags & 0x0040:
                    pos += 4
                elif flags & 0x0080:
                    pos += 8
                if pos > len(raw):
                    fail(gid, name, "コンポーネント列が切断")
                have_instructions = have_instructions or bool(
                    flags & 0x0100)
                if not flags & 0x0020:
                    break
            if have_instructions:
                if pos + 2 > len(raw):
                    fail(gid, name, "複合グリフの命令列が切断")
                pos += 2 + ((raw[pos] << 8) | raw[pos + 1])
                if pos > len(raw):
                    fail(gid, name, "複合グリフの命令列が切断")
            if pos < len(raw) and any(raw[pos:]):
                fail(gid, name,
                     "グリフデータの後に非ゼロバイトが残る")
            if any(anchor is not None for _n, anchor in specs):
                anchor_glyphs[name] = tuple(specs)
            if len(_GLYPH_RAW_OK_CACHE) >= 16384:
                _GLYPH_RAW_OK_CACHE.clear()
            _GLYPH_RAW_OK_CACHE[cache_key] = (
                tuple(comp_gids), tuple(spec_gids),
                any(anchor is not None
                    for _g, anchor in spec_gids))
            return tuple(comps), None
        # 単純・輪郭数0は内容だけで決まるため成功と点数を
        # キャッシュする (命中時は冒頭で戻る)。
        if n_contours > 0:
            pos = 10 + 2 * n_contours
            if pos + 2 > len(raw):
                fail(gid, name,
                     "endPts・instructionLength が切断")
            ends = _end_pts_struct(n_contours).unpack_from(
                raw, 10)
            if ends != tuple(sorted(ends)):
                fail(gid, name,
                     f"endPtsOfContours {list(ends)} が"
                     "単調非減少でない")
            n_points = ends[-1] + 1
        else:
            n_points = 0
        if n_contours > 0:
            pos += 2 + ((raw[pos] << 8) | raw[pos + 1])
            if pos > len(raw):
                fail(gid, name, "命令列が切断")
            # compiler133 系統C: フラグ列を展開せず座標列長を
            # 蓄積する (展開後の translate+sum と同値)。
            remaining = n_points
            coord_len = 0
            coord_len_table = _FLAG_COORD_LEN_TABLE
            while remaining > 0:
                if pos >= len(raw):
                    fail(gid, name, "フラグ列が切断")
                flag = raw[pos]
                pos += 1
                if flag & 0x08:
                    if pos >= len(raw):
                        fail(gid, name, "フラグ列が切断")
                    repeat = raw[pos] + 1
                    pos += 1
                    coord_len += coord_len_table[flag] * repeat
                    remaining -= repeat
                else:
                    coord_len += coord_len_table[flag]
                    remaining -= 1
            if remaining != 0:
                fail(gid, name, "フラグが点数を超過")
            pos += coord_len
            if pos > len(raw):
                fail(gid, name, "座標列が切断")
        else:    # 輪郭数0
            if len(raw) < 12:
                fail(gid, name,
                     "輪郭数0グリフに instructionLength がない")
            pos = 12 + ((raw[10] << 8) | raw[11])
            if pos > len(raw):
                fail(gid, name, "輪郭数0グリフの命令列が切断")
        if pos < len(raw) and any(raw[pos:]):
            fail(gid, name,
                 "グリフデータの後に非ゼロバイトが残る")
        if len(_GLYPH_RAW_OK_CACHE) >= 16384:
            _GLYPH_RAW_OK_CACHE.clear()
        _GLYPH_RAW_OK_CACHE[cache_key] = n_points
        return None, n_points

    def check_program(gid, name, glyph):
        program = getattr(glyph, "program", missing)
        if program is missing:
            return None
        # compiler111: prep/fpgm と同じ境界で、assembly の
        # 内容・bytecode との一致・getBytecode 上書き/構築形を
        # 判定する。従来は getBytecode を1回呼んで戻り値の型
        # だけを見ていたため、bytecode と乖離する assembly・
        # 呼ぶたびに変わる戻り値・bytecode と別内容を返す
        # 上書きが全入口受理され、走査内容と保存内容が
        # 乖離した (assembly のみの不正内容は従来も TH070)。
        bytecode, reason = _validate_program(program)
        if reason is not None:
            fail(gid, name, reason)
        return bytecode

    def unused_nonempty(glyph, attrs):
        for attr in attrs:
            value = getattr(glyph, attr, None)
            if value is None:
                continue
            try:
                if len(value):
                    return attr
            except Exception:
                return attr
        return None

    # compiler132 系統C: グリフ取得は zip+map で遅延化する。
    if type(glyphs) is dict:
        pairs = zip(order, map(glyphs.get, order,
                               _repeat_absent(missing)))
    else:
        pairs = ((name, glyphs[name] if name in glyphs
                  else missing) for name in order)
    raw_cache_get = _GLYPH_RAW_OK_CACHE.get
    for gid, (name, glyph) in enumerate(pairs):
        if glyph is missing:
            fail(gid, name, "glyf 辞書にグリフがない")
        try:
            glyph_dict = glyph.__dict__
        except AttributeError:
            glyph_dict = None
        if type(glyph_dict) is not dict \
                and not isinstance(glyph_dict, dict):
            fail(gid, name, "グリフ実体が読めない")
        raw = glyph_dict.get("data")
        if raw is not None:
            if type(raw) is not bytes \
                    and not isinstance(raw, (bytes, bytearray)):
                fail(gid, name, "data がバイト列でない")
            # 生データと展開済み属性の併存は、輪郭数・bbox が
            # 生ヘッダと一致する範囲だけ許す (Glyph() 既定の
            # numberOfContours=0 へ data を置く構築形等)。
            # 座標・コンポーネント・program 等の併存や不一致は
            # どちらが正か定まらず一方が黙って落ちるため止める。
            # compiler131: 許容キーだけの通常形は集合差で済ませ、
            # 余分がある形だけ従来の列挙 (先頭の文面) を行う。
            # compiler132: 実在フォントの生グリフは data だけを
            # 持つ形が大半であり、その形では併存判定もヘッダ
            # 照合も自明に通るため省く (data 以外のキーが1つでも
            # あれば従来判定をそのまま行う)。
            if len(glyph_dict) != 1:
                hybrid = []
                if glyph_dict.keys() - _GLYPH_RAW_HYBRID_OK:
                    hybrid = [key for key in glyph_dict
                              if key not in _GLYPH_RAW_HYBRID_OK
                              and not key.startswith("_ts_")]
                if hybrid:
                    fail(gid, name,
                         f"生データと展開済み属性 {hybrid[0]!r} が"
                         "併存しどちらが正か定まらない")
                if len(raw) >= 10:
                    header = _STRUCT_GLYPH_HEADER.unpack_from(
                        raw, 0)
                elif not any(raw):
                    header = (0, 0, 0, 0, 0)
                else:
                    header = None
                if header is not None:
                    for key, want in zip(
                            ("numberOfContours", "xMin", "yMin",
                             "xMax", "yMax"), header):
                        if key in glyph_dict and (
                                not is_int(glyph_dict[key])
                                or glyph_dict[key] != want):
                            fail(gid, name,
                                 f"生データと {key}="
                                 f"{glyph_dict[key]!r} が一致せず"
                                 "どちらが正か定まらない")
            # compiler132: 単純・空の内容キャッシュ命中は呼出を
            # 省いてここで済ませる (複合・未命中は check_raw の
            # 従来判定。命中した単純形は内容だけで検証済み)。
            if type(raw) is bytes and len(raw) >= 10:
                cached_points = raw_cache_get(raw)
                if type(cached_points) is int:
                    base_counts[name] = cached_points
                    continue
            comps, raw_points = check_raw(gid, name, raw)
            if comps is not None:
                edges[name] = comps
            else:
                base_counts[name] = raw_points
            continue
        # 展開済み形。
        n_contours = getattr(glyph, "numberOfContours", missing)
        if not is_int(n_contours):
            fail(gid, name,
                 f"numberOfContours={n_contours!r} が"
                 "整数でない")
        if n_contours <= -2:
            fail(gid, name,
                 f"輪郭数 {n_contours} が -2以下 "
                 "(var複合・未定義) で対象外")
        for field_name in ("xMin", "yMin", "xMax", "yMax"):
            value = getattr(glyph, field_name, missing)
            if value is missing:
                if n_contours != 0:
                    fail(gid, name, f"{field_name} がない")
                continue
            if not is_int(value) \
                    or not (-32768 <= value <= 32767):
                fail(gid, name,
                     f"{field_name}={value!r} が int16 の"
                     "整数でない")
        bytecode = check_program(gid, name, glyph)
        if n_contours == 0:
            attr = unused_nonempty(
                glyph, ("endPtsOfContours", "coordinates",
                        "flags", "components"))
            if attr is not None:
                fail(gid, name,
                     f"輪郭数0グリフに {attr} が付いており"
                     "保存時に黙って落ちる")
            base_counts[name] = 0
            continue
        if n_contours > 0:
            attr = unused_nonempty(glyph, ("components",))
            if attr is not None:
                fail(gid, name,
                     "単純グリフに components が付いており"
                     "保存時に黙って落ちる")
            ends = getattr(glyph, "endPtsOfContours", missing)
            coords = getattr(glyph, "coordinates", missing)
            flags = getattr(glyph, "flags", missing)
            if not isinstance(ends, (list, tuple, array)) \
                    or len(ends) != n_contours \
                    or any(not is_int(end) or end < 0
                           for end in ends) \
                    or any(ends[i] > ends[i + 1]
                           for i in range(len(ends) - 1)):
                fail(gid, name,
                     f"endPtsOfContours={ends!r} が輪郭数 "
                     f"{n_contours} と一致する単調増加な"
                     "非負整数列でない")
            if not isinstance(coords, GlyphCoordinates):
                fail(gid, name,
                     "coordinates が GlyphCoordinates でない")
            n_points = ends[-1] + 1
            if len(coords) != n_points:
                fail(gid, name,
                     f"coordinates 件数 {len(coords)} が "
                     f"endPts 末尾から定まる点数 {n_points} と"
                     "一致しない")
            if not isinstance(
                    flags, (bytes, bytearray, list, tuple, array)) \
                    or len(flags) != n_points \
                    or any(not is_int(flag)
                           or not (0 <= flag <= 255)
                           for flag in flags):
                fail(gid, name,
                     "flags が点数と一致するバイト列でない")
            # compiler88: 展開済み flags は on-curve と予約
            # ビットのみで、符号化ビット 0x3e が立つと保存時
            # に座標列の解釈が変わり座標が黙って壊れるか
            # 未捕捉例外になる。生データ形の符号化ビットは
            # 正当な符号化そのものなので対象外。予約ビット
            # 0xc0 は保持され無視されるため従来どおり受理。
            if any(flag & 0x3e for flag in flags):
                fail(gid, name,
                     "flags に符号化ビット (0x3e) が立っており"
                     "保存時に座標が壊れる")
            values = getattr(coords, "_a", None)
            if not isinstance(values, array) \
                    or len(values) != 2 * n_points:
                values = array(
                    "d", [v for pair in coords for v in pair])
            prev_x = prev_y = 0
            for i in range(n_points):
                x, y = values[2 * i], values[2 * i + 1]
                if not (math.isfinite(x) and math.isfinite(y)):
                    fail(gid, name, "coordinates が有限でない")
                rounded_x = math.floor(x + 0.5)
                rounded_y = math.floor(y + 0.5)
                if not (-32768 <= rounded_x - prev_x <= 32767
                        and -32768 <= rounded_y - prev_y <= 32767):
                    fail(gid, name,
                         "coordinates のデルタが int16 に"
                         "収まらない")
                prev_x, prev_y = rounded_x, rounded_y
            base_counts[name] = n_points
            continue
        # 複合形 (n_contours == -1)。
        attr = unused_nonempty(
            glyph, ("endPtsOfContours", "coordinates", "flags"))
        if attr is not None:
            fail(gid, name,
                 f"複合グリフに {attr} が付いており"
                 "保存時に黙って落ちる")
        comps = getattr(glyph, "components", missing)
        if not isinstance(comps, (list, tuple)) or not comps:
            fail(gid, name,
                 "components が空でない列でない")
        comp_names = []
        specs = []
        if order_set is None:
            order_set = set(order)
        for comp in comps:
            comp_name = getattr(comp, "glyphName", missing)
            if not isinstance(comp_name, str) \
                    or comp_name not in order_set:
                fail(gid, name,
                     f"コンポーネント参照 {comp_name!r} が"
                     "グリフ順にない")
            comp_names.append(comp_name)
            comp_flags = getattr(comp, "flags", missing)
            if not is_int(comp_flags) \
                    or not (0 <= comp_flags <= 65535):
                fail(gid, name,
                     f"コンポーネント flags={comp_flags!r} が"
                     "uint16 の整数でない")
            has_xy = hasattr(comp, "x") or hasattr(comp, "y")
            has_anchor = hasattr(comp, "firstPt") \
                or hasattr(comp, "secondPt")
            if has_xy and has_anchor:
                fail(gid, name,
                     "コンポーネントに xy とアンカー点が"
                     "併存し一方が黙って落ちる")
            if has_xy:
                specs.append((comp_name, None))
                for axis in ("x", "y"):
                    value = getattr(comp, axis, missing)
                    if not is_num(value) or not (
                            -32768 <= math.floor(value + 0.5)
                            <= 32767):
                        fail(gid, name,
                             f"コンポーネント {axis}={value!r} が"
                             "int16 に収まる有限数でない")
            elif has_anchor:
                anchor = []
                for point in ("firstPt", "secondPt"):
                    value = getattr(comp, point, missing)
                    if not is_int(value) \
                            or not (0 <= value <= 65535):
                        fail(gid, name,
                             f"コンポーネント {point}={value!r} が"
                             "uint16 の整数でない")
                    anchor.append(value)
                specs.append((comp_name, tuple(anchor)))
            else:
                fail(gid, name,
                     "コンポーネントに xy もアンカー点もない")
            transform = getattr(comp, "transform", None)
            if transform is None:
                if comp_flags & (0x0008 | 0x0040 | 0x0080):
                    fail(gid, name,
                         "scale 系フラグがあるのに transform が"
                         "なく scale が黙って落ちる")
            else:
                try:
                    rows = [list(row) for row in transform]
                except Exception:
                    rows = []
                if len(rows) != 2 \
                        or any(len(row) != 2 for row in rows) \
                        or any(not is_num(v) or not (-2 <= v < 2)
                               for row in rows for v in row):
                    fail(gid, name,
                         f"コンポーネント transform={transform!r} "
                         "が F2DOT14 範囲の 2x2 有限数行列でない")
                # compiler88: xy 形で transform がある場合の
                # SCALED/UNSCALED 両立ては生形と同境界。
                if has_xy and comp_flags & 0x1800 == 0x1800:
                    fail(gid, name,
                         "SCALED_COMPONENT_OFFSET と "
                         "UNSCALED_COMPONENT_OFFSET が両方"
                         "立っておりオフセットのスケール解釈が"
                         "定まらない")
        edges[name] = tuple(comp_names)
        if any(anchor is not None for _n, anchor in specs):
            anchor_glyphs[name] = tuple(specs)

    # 参照グラフの循環検出 (反復 DFS、深い鎖でも再帰しない)。
    state: dict[str, int] = {}    # 1=訪問中、2=完了
    # compiler132: 複合が無いフォントでは循環検出の走査自体を省く。
    for root in order if edges else ():
        if root not in edges or state.get(root) == 2:
            continue
        stack = [(root, iter(edges[root]))]
        state[root] = 1
        path = [root]
        while stack:
            node, children = stack[-1]
            advanced = False
            for child in children:
                child_state = state.get(child, 0)
                if child_state == 1:
                    cycle = path[path.index(child):] + [child]
                    raise ModifyError(
                        TH070,
                        "複合グリフの参照が循環している: "
                        + " -> ".join(repr(n) for n in cycle)
                        + " (平坦化実態が定まらず構造として"
                        "読めない)")
                if child_state == 0 and child in edges:
                    state[child] = 1
                    stack.append((child, iter(edges[child])))
                    path.append(child)
                    advanced = True
                    break
                if child_state == 0:
                    state[child] = 2
            if not advanced:
                state[node] = 2
                stack.pop()
                path.pop()

    # compiler88: アンカー点番号の実在範囲。firstPt は先行
    # コンポーネントの平坦化点列、secondPt は参照先の平坦化
    # 点列を指す (fontTools getCoordinates と同じ解釈で、
    # ファントム点は含まない)。範囲外は参照点が実在せず
    # オフセットの意味が定まらないため TH070 とする。
    # 平坦化点数は DAG 上でメモ化し 65,536 で頭打ちにする
    # (アンカー値は uint16 のため判定は正確で、DAG の指数
    # 展開でも点列自体は作らない)。
    if anchor_glyphs:
        flat_counts = dict(base_counts)

        def flat_count(root):
            if root in flat_counts:
                return flat_counts[root]
            stack = [(root, False)]
            while stack:
                node, expanded = stack.pop()
                if node in flat_counts:
                    continue
                if not expanded:
                    stack.append((node, True))
                    for child in edges.get(node, ()):
                        if child not in flat_counts:
                            stack.append((child, False))
                else:
                    flat_counts[node] = min(
                        65536,
                        sum(flat_counts[child]
                            for child in edges.get(node, ())))
            return flat_counts[root]

        for gid, name in enumerate(order):
            specs = anchor_glyphs.get(name)
            if specs is None:
                continue
            accumulated = 0
            for comp_name, anchor in specs:
                sub_points = flat_count(comp_name)
                if anchor is not None:
                    first_pt, second_pt = anchor
                    if first_pt >= accumulated:
                        fail(gid, name,
                             f"アンカー firstPt={first_pt} が"
                             "先行コンポーネントの平坦化点数 "
                             f"{accumulated} の範囲外で参照点が"
                             "実在しない")
                    if second_pt >= sub_points:
                        fail(gid, name,
                             f"アンカー secondPt={second_pt} が"
                             f"参照先 {comp_name!r} の平坦化点数 "
                             f"{sub_points} の範囲外で参照点が"
                             "実在しない")
                accumulated = min(65536,
                                  accumulated + sub_points)


def _raise_if_metrics_extra(tag, metrics, order_set) -> None:
    """グリフ順に無い余分な metrics 項目を TH070 とする
    (compiler95。保存時に metrics が黙って落ちる)。"""
    extra_count = 0
    extra_first = None
    for name in metrics:
        if name not in order_set:
            if extra_count == 0:
                extra_first = name
            extra_count += 1
    if extra_count:
        raise ModifyError(
            TH070,
            f"{tag}.metrics にグリフ順に無い余分な項目が"
            f"{extra_count}件あり (先頭 {extra_first!r}) "
            "保存時に metrics が黙って消えるため構造として"
            "読めない")


def _check_metrics_extra_items(font: TTFont) -> None:
    """余分な metrics 辞書項目だけを TH070 とする
    (compiler95)。

    plan_bases・program_from_source・generate_payload
    冒頭用。欠落・値不正は Payload/source metrics の
    補完・上書きで一意に定まる形があるためここでは
    判定せず (make_plan・apply_modify・open_input の
    _check_materialized_metrics が補完分を除いて判定
    する)、補完では定まらない余分項目だけを全入口で
    同一境界にする。実体化済みテーブルだけを見て lazy
    は実体化せず、グリフ順が証明できない形・metrics が
    辞書でない形は既存判定へ委ねる。
    """
    tables = getattr(font, "tables", {}) or {}
    present = [(tag, tables.get(tag)) for tag in ("hmtx", "vmtx")
               if tables.get(tag) is not None]
    if not present:
        return
    try:
        order = font.getGlyphOrder()
    except Exception:
        return            # グリフ順が証明できない形は既存判定へ
    if not isinstance(order, (list, tuple)) \
            or any(not isinstance(name, str) for name in order):
        return            # 順そのものの形は compiler78 へ
    order_set = set(order)
    for tag, table in present:
        metrics = getattr(table, "metrics", None)
        if isinstance(metrics, dict):
            _raise_if_metrics_extra(tag, metrics, order_set)


def _check_materialized_metrics(font: TTFont,
                                filled_gids=()) -> None:
    """実体化済み metrics 辞書の欠落・値不正を TH070 で止める
    (compiler67/68)。

    compiler62〜66 で宣言・長さ・テーブル対・必須テーブル
    全般の構造不正を是正し、compiler67 で実体化済み
    hmtx/vmtx の metrics 辞書からグリフが欠けた形と
    metrics が辞書でない形を是正したが、値の形・範囲の
    不正は残FAILだった。実測 (compiler68是正前): 直接
    TTFont で hmtx.metrics の値を None・整数・文字列・
    要素数1/3の対・文字列/None要素の対にすると
    make_plan・apply_modify (整列のみ) を素通りし保存時に
    未捕捉 TypeError/ValueError、advance が負・65536以上
    または lsb が int16 範囲外では保存時に未捕捉
    struct.error/OverflowError、float 要素 (1000.5 等) は
    保存時に黙って丸められて値が変わり、bool 要素は
    0/1 として黙って出力された。vmtx.metrics も同形
    だった。advance は uint16、lsb/tsb は int16 の欄で
    あり、形・範囲の不正な値は欄へ書けず他のテーブル
    からも一意に定まらず修復できないため、構造として
    読めない入力として TH070 とする (仕様5.7.1節の
    loca 切断・glyf 切断、compiler62〜67 と同扱い。
    新規診断コードなし)。ファイル経路では fontTools が
    欄の型どおりに実体化するためこの形は生じない。

    判定は実体化済みテーブルだけを見る (lazy テーブルは
    実体化せず、生バイト列の宣言・長さは
    _repair_metrics_count の担当)。グリフ順が読めない形は
    証明できないため数えず残FAILとする。

    compiler95 で、グリフ順に無い余分な metrics 辞書項目
    そのものも同じ判定に含めた。実測 (是正前、3グリフ
    合成フォント全テーブル実体化の構築形・reader 残存形
    とも): 'EXTRA' の metrics を hmtx/vmtx へ足した形は
    plan_bases・make_plan・apply_modify・
    generate_payload・program_from_source の全入口を
    受理し、保存・再読込でその metrics が黙って消えた
    (numGlyphs・グリフ順は3のまま、診断なし)。値が
    None・範囲外、非文字列キー (整数・None)・空名キーの
    形も同様に素通りして落ちた。余分項目をグリフ順へ
    繰り入れる修復は numGlyphs・post・loca・glyf 等の
    どれをどう変えるか一意に定まらず、黙って落とせば
    metrics 実体が消えるため、欠落・値不正と同形に既存
    TH070 (新規診断なし) で部分変更前に止める。判定は
    実体化済み hmtx/vmtx の辞書キーが証明済みグリフ順の
    集合に含まれることであり、Payload metrics の補完・
    上書き (順内の gid) では余分項目は定まらないため
    免除しない。未実体化の lazy 入力 (展開時に辞書は
    グリフ順から作られ余分項目は生じない)、辞書キーの
    並び替え (集合は同一)、グリフ順が証明できない stub
    形 (既存 TH070 判定へ委ねる)、extract_outline・
    cap_height_ref の対象限定受理は維持する。余分項目
    だけは _check_metrics_extra_items として、本判定の
    呼び出しが無かった plan_bases・program_from_source・
    generate_payload 冒頭にも置き全入口で同一境界にした
    (欠落・値不正は Payload/source metrics の補完・
    上書きで定まる形があるため、それらの入口では従来
    境界のまま。make_plan 経由では補完分を除いて判定
    する)。診断優先順は順内グリフの欠落・値不正の
    既存診断の後である。
    値は (advance, lsb/tsb) の整数対とし、list 形は
    Payload metrics の既存検証 (generate._is_seq) と同じく
    従来どおり受理する (出力バイトも不変)。bool は整数
    として数えない (既存検証の _is_int と同じ)。Payload
    metrics が欠けた gid を明示指定する形は、その値で
    一意に定まり従来どおり受理・生成されていたため、
    filled_gids に含まれる hmtx の欠落だけは止めない
    (vmtx を補う Payload 欄は無い)。不正な値を持つ gid
    自体を Payload metrics が明示指定して上書きする形も、
    上書き後の値で一意に定まり従来どおり受理・生成
    されていたため止めない。判定は open_input・
    make_plan・apply_modify 冒頭の全入口で行い、
    make_plan 後に壊された形や make_plan を経ない直接
    apply_modify でも部分変更前に止める。
    """
    tables = getattr(font, "tables", {}) or {}
    present = [(tag, tables.get(tag)) for tag in ("hmtx", "vmtx")
               if tables.get(tag) is not None]
    if not present:
        return
    try:
        order = font.getGlyphOrder()
    except Exception:
        return            # グリフ順が証明できない形は残FAIL
    filled = {order[gid] for gid in filled_gids
              if isinstance(gid, int) and 0 <= gid < len(order)}
    for tag, table in present:
        metrics = getattr(table, "metrics", None)
        if not isinstance(metrics, dict):
            raise ModifyError(
                TH070,
                f"{tag}.metrics が辞書でなく構造として読めない")
        for name in order:
            if name not in metrics:
                if not (tag == "hmtx" and name in filled):
                    raise ModifyError(
                        TH070,
                        f"{tag}.metrics にグリフ {name!r} がなく"
                        "構造として読めない")
                continue
            if tag == "hmtx" and name in filled:
                continue    # Payload metrics が上書きする分
            value = metrics[name]
            if not isinstance(value, (list, tuple)) \
                    or len(value) != 2 \
                    or not all(isinstance(x, int)
                               and not isinstance(x, bool)
                               for x in value):
                raise ModifyError(
                    TH070,
                    f"{tag}.metrics[{name!r}]={value!r} が "
                    "(advance, lsb) 整数対でなく"
                    "構造として読めない")
            if not (0 <= value[0] <= 65535
                    and -32768 <= value[1] <= 32767):
                raise ModifyError(
                    TH070,
                    f"{tag}.metrics[{name!r}]={value!r} が"
                    "範囲外 (advance 0..65535、"
                    "lsb -32768..32767) で構造として読めない")
        # compiler95: グリフ順に無い余分な metrics 辞書項目も
        # TH070 とする (保存時に metrics が黙って落ちる)。
        _raise_if_metrics_extra(tag, metrics, set(order))


def _kern_fail(detail: str) -> None:
    raise ModifyError(
        TH070, f"kern テーブルが構造として読めない ({detail})")


def _check_kern_raw(raw: bytes, num_glyphs: int) -> None:
    """生 kern バイト列の構造・参照先を判定する (compiler96)。

    fontTools の展開規則 (Microsoft 形式 version 0、Apple
    形式 version 1.0、単一 format 0 サブテーブルの length
    欄が実長と食い違う既知書体の再計算、未知形式
    サブテーブルのバイト保持) を鏡写しにし、展開・保存で
    未捕捉例外になる切断、存在しない gid へのペア参照、
    重複ペアだけを止める。coverage 予約ビット・
    searchRange 等の参照先と無関係な欄、サブテーブル内の
    余分バイト・末尾バイト、ペアの並び順は既存受理として
    維持する (生バイト保持ではそのまま残り、実体化しても
    ペアの意味は変わらない)。
    """
    if len(raw) < 4:
        _kern_fail(f"長さ {len(raw)}B でヘッダに満たない")
    version16, n_tables = struct.unpack(">HH", raw[:4])
    apple = False
    offset = 4
    if version16 == 1 and len(raw) >= 8:
        # fontTools と同じく Apple 形式として読む。
        fixed, n_tables = struct.unpack(">LL", raw[:8])
        if fixed != 0x00010000:
            _kern_fail(f"Apple 形式の version {fixed:#010x} が不正")
        apple = True
        offset = 8
    elif version16 != 0:
        _kern_fail(f"version {version16} が不正 "
                   "(0 または Apple 形式 1.0 でなければならない)")
    for index in range(n_tables):
        if apple:
            if offset + 6 > len(raw):
                _kern_fail(f"サブテーブル{index} のヘッダが切断")
            length, _coverage, fmt = struct.unpack(
                ">LBB", raw[offset:offset + 6])
            header_len = 8
        else:
            if offset + 6 > len(raw):
                _kern_fail(f"サブテーブル{index} のヘッダが切断")
            sub_version, length, fmt, _coverage = struct.unpack(
                ">HHBB", raw[offset:offset + 6])
            if sub_version != 0:
                _kern_fail(
                    f"サブテーブル{index} の version "
                    f"{sub_version} が不正")
            header_len = 6
        if fmt != 0:
            # 未知形式はバイト保持されるため、長さが読める
            # ことだけを要求する (内容の意味は判定しない)。
            if length < 6 or offset + length > len(raw):
                _kern_fail(
                    f"サブテーブル{index} (形式{fmt}) の長さ "
                    f"{length} がテーブル長に収まらない")
            offset += length
            continue
        body = offset + header_len
        if body + 8 > len(raw):
            _kern_fail(f"サブテーブル{index} のペア表ヘッダが切断")
        n_pairs = struct.unpack(">H", raw[body:body + 2])[0]
        calc_length = header_len + 8 + 6 * n_pairs
        if offset + calc_length > len(raw):
            _kern_fail(
                f"サブテーブル{index} のペア {n_pairs}件が"
                "テーブル長に収まらない")
        if apple or n_tables > 1:
            # 単一 Microsoft 形式 format 0 の length 欄だけは
            # fontTools が実長へ再計算する既知書体があるため
            # 宣言値を問わない。それ以外は次サブテーブルの
            # 位置を決めるため実長以上でなければならない。
            if length < calc_length or offset + length > len(raw):
                _kern_fail(
                    f"サブテーブル{index} の長さ {length} が"
                    f"ペア表の実長 {calc_length} と合わない")
            step = length
        else:
            step = calc_length
        seen = set()
        for pair_index in range(n_pairs):
            pos = body + 8 + 6 * pair_index
            left, right, _value = struct.unpack(
                ">HHh", raw[pos:pos + 6])
            if left >= num_glyphs or right >= num_glyphs:
                _kern_fail(
                    f"サブテーブル{index} のペア "
                    f"gid=({left}, {right}) がグリフ数 "
                    f"{num_glyphs} の範囲外を指す")
            if (left, right) in seen:
                _kern_fail(
                    f"サブテーブル{index} のペア "
                    f"gid=({left}, {right}) が重複する")
            seen.add((left, right))
        offset += step


def _check_kern_materialized(table, order) -> None:
    """実体化済み kern テーブルの構造・参照先を判定する
    (compiler96)。"""
    missing = object()
    version = getattr(table, "version", missing)
    if version is missing:
        _kern_fail("version がない")
    if isinstance(version, bool) \
            or not isinstance(version, (int, float)):
        _kern_fail(f"version={version!r} が読めない")
    if version == 0 and isinstance(version, int):
        apple = False
    elif version == 1.0:
        # int 1 も fontTools の compile は Apple 形式として
        # 書くため、サブテーブル側の apple 整合で判定する。
        apple = True
    else:
        _kern_fail(f"version={version!r} が不正 "
                   "(0 または Apple 形式 1.0 でなければならない)")
    kern_tables = getattr(table, "kernTables", missing)
    if kern_tables is missing \
            or not isinstance(kern_tables, (list, tuple)):
        _kern_fail("kernTables がサブテーブルの列でない")
    if not apple and len(kern_tables) > 0xFFFF:
        _kern_fail(f"サブテーブル {len(kern_tables)}件が"
                   "uint16 欄に収まらない")
    order_set = set(order)
    for index, sub in enumerate(kern_tables):
        fmt = getattr(sub, "format", missing)
        if fmt is missing:
            _kern_fail(f"サブテーブル{index} の format がない")
        if isinstance(fmt, bool) or not isinstance(fmt, int) \
                or not (0 <= fmt <= 0xFF):
            _kern_fail(f"サブテーブル{index} の format="
                       f"{fmt!r} が読めない")
        if fmt != 0:
            # 未知形式は data のバイト保持で意味が定まる。
            # 保存・再読込で同じサブテーブルとして読める
            # 形だけを受理する。
            data = getattr(sub, "data", missing)
            if data is missing \
                    or not isinstance(data, (bytes, bytearray)):
                _kern_fail(f"サブテーブル{index} (形式{fmt}) の"
                           "保持バイト列 data がない")
            if apple:
                if len(data) < 6 \
                        or struct.unpack(">L", data[:4])[0] \
                        != len(data) or data[5] != fmt:
                    _kern_fail(
                        f"サブテーブル{index} (形式{fmt}) の"
                        "保持バイト列の長さ・形式欄が合わない")
            else:
                if len(data) < 6 \
                        or struct.unpack(">HH", data[:4]) \
                        != (0, len(data)) or data[4] != fmt:
                    _kern_fail(
                        f"サブテーブル{index} (形式{fmt}) の"
                        "保持バイト列の長さ・形式欄が合わない")
            continue
        sub_apple = getattr(sub, "apple", missing)
        if not isinstance(sub_apple, bool) or sub_apple != apple:
            _kern_fail(
                f"サブテーブル{index} の apple={sub_apple!r} が"
                f"テーブル version={version!r} と合わず保存時に"
                "別形式として読まれる")
        coverage = getattr(sub, "coverage", missing)
        if coverage is missing:
            _kern_fail(f"サブテーブル{index} の coverage がない")
        if isinstance(coverage, bool) \
                or not isinstance(coverage, int) \
                or not (0 <= coverage <= 0xFF):
            _kern_fail(f"サブテーブル{index} の coverage="
                       f"{coverage!r} が uint8 欄に収まらない")
        if apple:
            tuple_index = getattr(sub, "tupleIndex", missing)
            # None は fontTools が 0 として書く既存受理。
            if tuple_index is missing:
                _kern_fail(
                    f"サブテーブル{index} の tupleIndex がない")
            if tuple_index is not None and (
                    isinstance(tuple_index, bool)
                    or not isinstance(tuple_index, int)
                    or not (0 <= tuple_index <= 0xFFFF)):
                _kern_fail(
                    f"サブテーブル{index} の tupleIndex="
                    f"{tuple_index!r} が uint16 欄に収まらない")
        kern_table = getattr(sub, "kernTable", missing)
        if kern_table is missing \
                or not isinstance(kern_table, dict):
            _kern_fail(f"サブテーブル{index} の kernTable が"
                       "辞書でない")
        if len(kern_table) > 0xFFFF:
            _kern_fail(
                f"サブテーブル{index} のペア "
                f"{len(kern_table)}件が uint16 欄に収まらず"
                "保存時に切り捨てられる")
        if not apple and len(kern_tables) > 1 \
                and 14 + 6 * len(kern_table) > 0xFFFF:
            _kern_fail(
                f"サブテーブル{index} の長さが uint16 欄に"
                "収まらず次サブテーブルの位置が定まらない")
        for pair, value in kern_table.items():
            if not isinstance(pair, tuple) or len(pair) != 2 \
                    or not all(isinstance(name, str)
                               for name in pair):
                _kern_fail(
                    f"サブテーブル{index} のペア {pair!r} が"
                    "グリフ名の対でない")
            for name in pair:
                if name not in order_set:
                    _kern_fail(
                        f"サブテーブル{index} のペア {pair!r} が"
                        f"グリフ順に無い {name!r} を指し保存時に"
                        "未捕捉例外となるか別グリフへ化ける")
            if isinstance(value, bool) \
                    or not isinstance(value, int) \
                    or not (-32768 <= value <= 32767):
                _kern_fail(
                    f"サブテーブル{index} のペア {pair!r} の値 "
                    f"{value!r} が int16 欄に収まらない")


def _check_kern_table(font: TTFont) -> None:
    """kern テーブルの構造・参照先不正を TH070 で止める
    (compiler96)。

    残FAIL「必須テーブル内容の構造不正全般の残り」の候補
    実測で、保持テーブル kern は未判定だった。実測
    (是正前): 実体化済み format 0 ペアがグリフ順に無い名
    ('EXTRA' 等) を指す構築形・reader 残存形は
    plan_bases・make_plan・apply_modify・
    generate_payload・program_from_source の全入口を
    受理し、保存時に未捕捉 KeyError となった
    ('glyph00003' は存在しない gid のまま出力、
    'glyph00002' は別名の A へ黙って化けた)。値の
    int16 範囲外・bool/float、ペア形不正、coverage・
    version・kernTables・kernTable の形不正、Apple 形式と
    サブテーブルの apple 不整合も未捕捉例外か別形式として
    読まれる壊れた出力となった。生 kern でも gid が
    グリフ数以上のペアは全入口を素通りして存在しない
    グリフを指す出力となり、切断・nPairs/nTables の
    宣言不一致は再読込で未捕捉例外となる壊れた出力
    だった。ペアの参照先は他のテーブルから一意に
    定まらず、落とせばカーニング実体が消えるため、
    cmap 参照先 (compiler80)・余分な glyf/metrics 項目
    (compiler93/95) と同形に既存コード TH070 (新規診断
    なし) で部分変更前に止める。

    判定は open_input・plan_bases・make_plan・
    apply_modify (modify_file は open_input 経由)・
    generate_payload・program_from_source の全入口で、
    glyphOrder 検査の後 (順が証明済み) に行う。
    未実体化の lazy 入力は kern を実体化せず生バイト列
    だけを見る。未知形式サブテーブル (Apple 形式2 等) の
    バイト保持、Apple 形式1.0・tupleIndex None、coverage
    予約ビット、searchRange 等の無関係な欄、生形式の
    余分・末尾バイトとペア並び順、単一 Microsoft 形式
    format 0 の length 宣言ずれ (fontTools が再計算する
    既知書体)、グリフ順が証明できない stub 形 (既存
    TH070 判定へ委譲)、extract_outline・cap_height_ref
    の対象限定受理は維持する。正常入力バイトは不変で
    ある。
    """
    tables = getattr(font, "tables", None)
    table = None
    explicit = False
    if isinstance(tables, dict) and "kern" in tables:
        table = tables["kern"]
        explicit = True
    elif isinstance(font, dict) and "kern" in font:
        table = font["kern"]    # stub 辞書形
        explicit = True
    if explicit and table is None:
        _kern_fail("テーブル実体が None である")
    if not explicit:
        try:
            present = "kern" in font
        except Exception:
            present = False
        if not present:
            return
        _table, raw = _table_state(font, "kern")
        if raw is None:
            _kern_fail("テーブルが読めない")
        order = _kern_order(font)
        if order is None:
            return        # 順が証明できない形は既存判定へ
        _check_kern_raw(raw, len(order))
        return
    order = _kern_order(font)
    if order is None:
        return            # 順が証明できない形は既存判定へ
    # 生バイト列保持は DefaultTable そのものの場合だけである
    # (kern クラスへ data 属性を置いた形は compile が
    # version/kernTables を読むため生保持にならない)。
    from fontTools.ttLib.tables.DefaultTable import DefaultTable
    data = getattr(table, "__dict__", {}).get("data") \
        if type(table) is DefaultTable else None
    if data is not None:
        # DefaultTable 等の生バイト列保持形。
        if not isinstance(data, (bytes, bytearray)):
            _kern_fail("保持バイト列 data がバイト列でない")
        _check_kern_raw(bytes(data), len(order))
        return
    _check_kern_materialized(table, order)


def _kern_order(font):
    """証明済みグリフ順 (証明できなければ None)。"""
    missing = object()
    order = getattr(font, "glyphOrder", missing)
    if order is missing:
        try:
            order = font.getGlyphOrder()
        except Exception:
            return None
    if not isinstance(order, (list, tuple)) \
            or any(not isinstance(name, str) for name in order):
        return None
    return list(order)


def _gasp_fail(detail: str) -> None:
    raise ModifyError(
        TH070, f"gasp テーブルが構造として読めない ({detail})")


def _check_gasp_raw(raw: bytes) -> None:
    """生 gasp バイト列の構造を判定する (compiler97)。

    fontTools の展開規則 (version 0/1、numRanges 件の
    (rangeMaxPPEM, rangeGaspBehavior) 対がちょうど続く形)
    を鏡写しにし、展開で未捕捉例外になる切断・余分
    バイト・未知 version と、辞書化で先の behavior が
    黙って消える重複 rangeMaxPPEM だけを止める。
    rangeMaxPPEM の並び順 (保存時に整列され内容は
    変わらない)、behavior の予約ビット (uint16 のまま
    保持される)、version と behavior ビットの不整合
    (保存時に behavior から version が再導出され意味は
    保たれる)、rangeMaxPPEM 0、空の範囲列は既存受理
    として維持する。
    """
    if len(raw) < 4:
        _gasp_fail(f"長さ {len(raw)}B でヘッダに満たない")
    version, num_ranges = struct.unpack(">HH", raw[:4])
    if version not in (0, 1):
        _gasp_fail(f"version {version} が不正 "
                   "(0 または 1 でなければならない)")
    if len(raw) != 4 + 4 * num_ranges:
        _gasp_fail(
            f"numRanges {num_ranges}件に対して長さ "
            f"{len(raw)}B が合わない "
            f"(期待 {4 + 4 * num_ranges}B、切断または余分バイト)")
    seen = set()
    for index in range(num_ranges):
        ppem = struct.unpack(
            ">H", raw[4 + 4 * index:6 + 4 * index])[0]
        if ppem in seen:
            _gasp_fail(
                f"rangeMaxPPEM {ppem} が重複し先の "
                "rangeGaspBehavior が黙って消える")
        seen.add(ppem)


def _check_gasp_materialized(table) -> None:
    """実体化済み gasp テーブルの構造を判定する
    (compiler97)。"""
    missing = object()
    version = getattr(table, "version", missing)
    # version 欠落は compile が behavior から再導出する
    # 既存受理 (TTX 展開形等) のため止めない。存在する
    # version が 0/1 でない形は生形式と同一境界とし、
    # 保存時に黙って 0/1 へ正規化されて版の意味が
    # 消えるため止める。numRanges は compile が
    # gaspRange の件数から再導出する冗長欄のため問わない。
    if version is not missing and (
            isinstance(version, bool)
            or not isinstance(version, int)
            or version not in (0, 1)):
        _gasp_fail(f"version={version!r} が不正 "
                   "(0 または 1 でなければならない)")
    gasp_range = getattr(table, "gaspRange", missing)
    if gasp_range is missing or not isinstance(gasp_range, dict):
        _gasp_fail("gaspRange が範囲の辞書でない")
    for ppem, behavior in gasp_range.items():
        if isinstance(ppem, bool) or not isinstance(ppem, int) \
                or not (0 <= ppem <= 0xFFFF):
            _gasp_fail(
                f"rangeMaxPPEM={ppem!r} が uint16 欄に収まらない")
        if isinstance(behavior, bool) \
                or not isinstance(behavior, int) \
                or not (0 <= behavior <= 0xFFFF):
            _gasp_fail(
                f"rangeMaxPPEM {ppem} の rangeGaspBehavior="
                f"{behavior!r} が uint16 欄に収まらない")


def _check_gasp_table(font: TTFont) -> None:
    """gasp テーブルの構造不正を TH070 で止める
    (compiler97)。

    残FAIL「name/OS/2/gasp 等の他保持テーブル内容の
    構造不正」の候補実測で、保持テーブル gasp は
    未判定だった。実測 (是正前): 生 gasp の version 7・
    ヘッダ切断・空テーブル・numRanges 宣言不一致・
    余分バイトは open_input を受理し、modify_file が
    gasp を実体化する段で未捕捉 AssertionError /
    struct.error となった (ファイル経路自体が落ちる)。
    重複 rangeMaxPPEM は辞書化で先の behavior が黙って
    消えた。実体化済み形でも rangeMaxPPEM /
    rangeGaspBehavior の uint16 範囲外・bool/float/
    文字列、gaspRange の欠落・None・list、version 7 等は
    plan_bases・make_plan・apply_modify・
    generate_payload・program_from_source の全入口を
    受理し、保存時に未捕捉例外か version の黙った
    正規化となった。候補比較では、name の重複
    レコードは保持され意味が定まる形、生 name / OS/2 の
    切断・宣言不一致は modify_file でバイト保持され
    入力の破損がそのまま残る形 (実体化形の欄不正は
    保存時例外だがファイル経路は落ちない)、OS/2
    version 9 は版数欄の意味論で閉じると将来版を壊し
    得る形、hhea 他欄の実体化形不正も保存時例外に
    とどまる形だったため、ファイル経路自体で未捕捉
    例外・黙った消失になる gasp を最重クラスとして
    選んだ。欠けた範囲・behavior は他のテーブルから
    一意に定まらず、落とせば gasp 実体が消えるため、
    kern (compiler96) と同形に既存コード TH070 (新規
    診断なし) で部分変更前に止める。gasp=replace の
    明示置換でも、既存内容が読めない入力は同一境界で
    止める (置換内容自体の検証は従来どおり TH073)。

    判定は open_input・plan_bases・make_plan・
    apply_modify (modify_file は open_input 経由)・
    generate_payload・program_from_source の全入口で、
    kern 判定の後に行う。未実体化の lazy 入力は gasp を
    実体化せず生バイト列だけを見る。rangeMaxPPEM の
    並び順・behavior の予約ビット・version と behavior
    の不整合・rangeMaxPPEM 0・空の範囲列、実体化形の
    version 欠落と numRanges の冗長欄、extract_outline・
    cap_height_ref の対象限定受理は維持する。正常入力
    バイトは不変である。
    """
    tables = getattr(font, "tables", None)
    table = None
    explicit = False
    if isinstance(tables, dict) and "gasp" in tables:
        table = tables["gasp"]
        explicit = True
    elif isinstance(font, dict) and "gasp" in font:
        table = font["gasp"]    # stub 辞書形
        explicit = True
    if explicit and table is None:
        _gasp_fail("テーブル実体が None である")
    if not explicit:
        try:
            present = "gasp" in font
        except Exception:
            present = False
        if not present:
            return
        _table, raw = _table_state(font, "gasp")
        if raw is None:
            _gasp_fail("テーブルが読めない")
        _check_gasp_raw(raw)
        return
    # 生バイト列保持は DefaultTable そのものの場合だけである
    # (gasp クラスへ data 属性を置いた形は compile が
    # gaspRange を読むため生保持にならない)。
    from fontTools.ttLib.tables.DefaultTable import DefaultTable
    if type(table) is DefaultTable:
        data = getattr(table, "__dict__", {}).get("data")
        if data is None:
            _gasp_fail("保持バイト列 data がない")
        if not isinstance(data, (bytes, bytearray)):
            _gasp_fail("保持バイト列 data がバイト列でない")
        _check_gasp_raw(bytes(data))
        return
    _check_gasp_materialized(table)


def _name_fail(detail: str) -> None:
    raise ModifyError(
        TH070, f"name テーブルが構造として読めない ({detail})")


def _check_name_raw(raw: bytes) -> None:
    """生 name バイト列の構造を判定する (compiler98)。

    fontTools の展開規則を鏡写しにし、展開で未捕捉例外に
    なるヘッダ切断と、展開時に黙って読み飛ばされる
    レコード (レコード列の切断・文字列範囲がテーブル長を
    超える形)、format 1 の langTag 列の切断・文字列範囲
    超過、未知 format だけを止める。重複レコード・並び順
    逆・stringOffset の隙間やレコード列との重なり・末尾
    バイト (実フォント33件に末尾1B) は、宣言どおりに
    読め内容が定まるため既存受理として維持する。
    レコード0件で stringOffset がテーブル長を超える形も、
    読む文字列が無く空テーブルとして意味が定まるため
    維持する。
    """
    if len(raw) < 6:
        _name_fail(f"長さ {len(raw)}B でヘッダに満たない")
    format_, count, string_offset = struct.unpack(">HHH", raw[:6])
    if format_ not in (0, 1):
        _name_fail(f"format {format_} が不正 "
                   "(0 または 1 でなければならない)")
    records_end = 6 + 12 * count
    if records_end > len(raw):
        _name_fail(
            f"count {count}件に対して長さ {len(raw)}B が合わない "
            "(レコード列が切断し、再読込でレコードが黙って"
            "落ちる)")
    for index in range(count):
        platform_id, _enc, _lang, name_id, length, offset = \
            struct.unpack(
                ">HHHHHH", raw[6 + 12 * index:18 + 12 * index])
        if string_offset + offset + length > len(raw):
            _name_fail(
                f"レコード{index} (platformID={platform_id}, "
                f"nameID={name_id}) の文字列範囲 "
                f"offset={offset} length={length} が "
                f"stringOffset={string_offset} からテーブル長 "
                f"{len(raw)}B を超え、再読込で黙って落ちる")
    if format_ == 1:
        if records_end + 2 > len(raw):
            _name_fail(
                "format 1 の langTagCount が切断し、"
                "langTag 列が読めない")
        lang_tag_count = struct.unpack(
            ">H", raw[records_end:records_end + 2])[0]
        if records_end + 2 + 4 * lang_tag_count > len(raw):
            _name_fail(
                f"langTagCount {lang_tag_count}件に対して長さ "
                f"{len(raw)}B が合わない (langTag 列が切断する)")
        for index in range(lang_tag_count):
            length, offset = struct.unpack(
                ">HH",
                raw[records_end + 2 + 4 * index:
                    records_end + 6 + 4 * index])
            if string_offset + offset + length > len(raw):
                _name_fail(
                    f"langTag{index} の文字列範囲 "
                    f"offset={offset} length={length} が "
                    f"stringOffset={string_offset} からテーブル長 "
                    f"{len(raw)}B を超える")


def _check_name_materialized(table) -> None:
    """実体化済み name テーブルの構造を判定する
    (compiler98)。"""
    missing = object()
    format_ = getattr(table, "format", missing)
    # 実体化済み name に format 欄は無く、compile は常に
    # format 0 で書く。format 1 等を名乗る形は langTag を
    # 保持できず黙って format 0 へ正規化されるため止める
    # (format 0 の明示は出力と一致するため受理する)。
    if format_ is not missing and (
            isinstance(format_, bool)
            or not isinstance(format_, int)
            or format_ != 0):
        _name_fail(
            f"format={format_!r} が不正 (実体化済み name は "
            "format 0 としてのみ保存され、format 1 の "
            "langTag 等は保持できない)")
    names = getattr(table, "names", missing)
    if names is missing:
        return        # compile が空テーブルとして書く既存受理
    if not isinstance(names, list):
        _name_fail("names がレコードのリストでない")
    if 6 + 12 * len(names) > 0xFFFF:
        _name_fail(
            f"レコード {len(names)}件で stringOffset "
            f"{6 + 12 * len(names)} が uint16 欄に収まらない")
    entries = []
    for index, record in enumerate(names):
        fields = {}
        for field in ("platformID", "platEncID", "langID",
                      "nameID"):
            value = getattr(record, field, missing)
            if value is missing:
                _name_fail(f"レコード{index} に {field} がない")
            if isinstance(value, bool) \
                    or not isinstance(value, int) \
                    or not (0 <= value <= 0xFFFF):
                _name_fail(
                    f"レコード{index} の {field}={value!r} が "
                    "uint16 欄に収まらない")
            fields[field] = value
        string = getattr(record, "string", missing)
        if string is missing:
            _name_fail(f"レコード{index} に string がない")
        if isinstance(string, (bytes, bytearray)):
            encoded = bytes(string)
        elif isinstance(string, str):
            # compile は正規 NameRecord.toBytes の符号化規則
            # (getEncoding) で string を符号化する。判定では
            # 対象レコードの toBytes を呼ばず (上書きされて
            # いる形は compiler120 の判定が止める)、同じ規則
            # で直接測る。表せない文字列は保存時に未捕捉
            # 例外となる。
            from fontTools.ttLib.tables._n_a_m_e import (
                getEncoding)
            try:
                encoded = string.encode(getEncoding(
                    fields["platformID"], fields["platEncID"],
                    fields["langID"], "ascii"))
            except Exception as e:
                _name_fail(
                    f"レコード{index} の string が "
                    f"platformID={fields['platformID']} "
                    f"platEncID={fields['platEncID']} の符号化で"
                    f"表せない ({type(e).__name__})")
        else:
            # int は bytes(int) のゼロ列へ黙って化ける等、
            # バイト列でも文字列でもない形は意味が定まらない。
            _name_fail(
                f"レコード{index} の string={string!r} が"
                "バイト列でも文字列でもない")
        if len(encoded) > 0xFFFF:
            _name_fail(
                f"レコード{index} の文字列長 {len(encoded)}B が "
                "uint16 欄に収まらない")
        entries.append((fields["platformID"], fields["platEncID"],
                        fields["langID"], fields["nameID"],
                        encoded, index))
    # compile の整列と文字列重複除去を鏡写しにし、各文字列の
    # 開始 offset が uint16 欄に収まることを確かめる
    # (末尾が 65,535 を超えること自体は欄に書かれないため
    # 受理する。呼出側の names の並びは変えない)。
    entries.sort(key=lambda entry: entry[:5])
    seen = set()
    cursor = 0
    for _plat, _enc, _lang, _name_id, encoded, index in entries:
        if encoded in seen:
            continue
        if cursor > 0xFFFF:
            _name_fail(
                f"レコード{index} の文字列 offset {cursor} が "
                "uint16 欄に収まらない "
                "(重複除去後の累積位置)")
        seen.add(encoded)
        cursor += len(encoded)


def _check_name_table(font: TTFont) -> None:
    """name テーブルの構造不正を TH070 で止める
    (compiler98)。

    残FAIL「name/OS/2 等の他保持テーブル内容の構造不正」
    のうち name を是正する。実測 (是正前): 生 name の
    空・ヘッダ切断・format 2・count 宣言過大・文字列範囲
    がテーブル長を超える形・format 1 の langTag 列切断/
    範囲超過は open_input を受理し modify_file でバイト
    保持されたまま出力され、再読込では未捕捉 struct.error
    となるか該当レコードが黙って落ちた。実体化済み形でも
    names の None・文字列・辞書・tuple、レコードの
    None・辞書、platformID/platEncID/langID/nameID の
    uint16 範囲外・bool/float/文字列・欠落、string の
    None・int (ゼロ列へ化ける)・欠落・符号化で表せない
    文字列・65,535B 超過、レコード件数による
    stringOffset 超過、重複除去後の文字列 offset 超過、
    format 1 等の名乗りは plan_bases・make_plan・
    apply_modify・generate_payload・program_from_source の
    全入口を受理し、保存時に未捕捉例外か黙った正規化と
    なった。欠けたレコード・文字列は他のテーブルから
    一意に定まらず、落とせば名前実体が消えるため、
    kern (compiler96)・gasp (compiler97) と同形に既存
    コード TH070 (新規診断なし) で部分変更前に止める。
    OS/2 は今回対象外とし残FAILとして維持する (生形式の
    切断・宣言不一致のバイト保持、実体化形の欄範囲外・
    型不正)。

    判定は open_input・plan_bases・make_plan・
    apply_modify (modify_file は open_input 経由)・
    generate_payload・program_from_source の全入口で、
    gasp 判定の後に行う。未実体化の lazy 入力は name を
    実体化せず生バイト列だけを見るため、正常な format 1
    (langTag 含む) はバイト保持のまま受理する。重複
    レコード・並び順逆・stringOffset の隙間/重なり・
    末尾バイト・レコード0件・実体化形の names 欠落
    (空テーブル)・format 0 明示・文字列としての string
    (符号化で表せる形)・extract_outline・cap_height_ref
    の対象限定受理は維持する。正常入力バイトは不変で
    ある。
    """
    tables = getattr(font, "tables", None)
    table = None
    explicit = False
    if isinstance(tables, dict) and "name" in tables:
        table = tables["name"]
        explicit = True
    elif isinstance(font, dict) and "name" in font:
        table = font["name"]    # stub 辞書形
        explicit = True
    if explicit and table is None:
        _name_fail("テーブル実体が None である")
    if not explicit:
        try:
            present = "name" in font
        except Exception:
            present = False
        if not present:
            return
        _table, raw = _table_state(font, "name")
        if raw is None:
            _name_fail("テーブルが読めない")
        _check_name_raw(raw)
        return
    # 生バイト列保持は DefaultTable そのものの場合だけである
    # (name クラスへ data 属性を置いた形は compile が
    # names を読むため生保持にならない)。
    from fontTools.ttLib.tables.DefaultTable import DefaultTable
    if type(table) is DefaultTable:
        data = getattr(table, "__dict__", {}).get("data")
        if data is None:
            _name_fail("保持バイト列 data がない")
        if not isinstance(data, (bytes, bytearray)):
            _name_fail("保持バイト列 data がバイト列でない")
        _check_name_raw(bytes(data))
        return
    _check_name_materialized(table)


def _os2_fail(detail: str) -> None:
    raise ModifyError(
        TH070, f"OS/2 テーブルが構造として読めない ({detail})")


# 版数ごとの宣言長 (fontTools の展開規則)。version 0 は
# 78B、1 は ulCodePageRange 2欄を加えて 86B、2〜4 は
# sxHeight 等5欄を加えて 96B、5 は optical size 2欄を
# 加えて 100B である。システムフォントの version 1・
# 86B (11件) は末尾バイトではなく正規長である。
_OS2_LENGTHS = {0: 78, 1: 86, 2: 96, 3: 96, 4: 96, 5: 100}

_OS2_INT16_FIELDS = (
    "xAvgCharWidth",
    "ySubscriptXSize", "ySubscriptYSize",
    "ySubscriptXOffset", "ySubscriptYOffset",
    "ySuperscriptXSize", "ySuperscriptYSize",
    "ySuperscriptXOffset", "ySuperscriptYOffset",
    "yStrikeoutSize", "yStrikeoutPosition", "sFamilyClass",
    "sTypoAscender", "sTypoDescender", "sTypoLineGap",
)
_OS2_UINT16_FIELDS = (
    "usWeightClass", "usWidthClass", "fsType", "fsSelection",
    "usFirstCharIndex", "usLastCharIndex",
    "usWinAscent", "usWinDescent",
)
_OS2_UINT32_FIELDS = (
    "ulUnicodeRange1", "ulUnicodeRange2",
    "ulUnicodeRange3", "ulUnicodeRange4",
)
_OS2_PANOSE_FIELDS = (
    "bFamilyType", "bSerifStyle", "bWeight", "bProportion",
    "bContrast", "bStrokeVariation", "bArmStyle",
    "bLetterForm", "bMidline", "bXHeight",
)


def _check_os2_raw(raw: bytes) -> None:
    """生 OS/2 バイト列の構造を判定する (compiler99)。

    fontTools の展開規則 (版数ごとの宣言長) を鏡写しにし、
    既知版 0〜5 で宣言長に満たない切断と、版数欄自体が
    読めない形だけを止める。宣言長を超える末尾バイトは
    name (compiler98) と同じくバイト保持で内容が定まる
    ため既存受理として維持する。未知版 (6以上) の生形式
    も、将来版の欄構成を現行の意味論で閉じると保持
    出力を壊し得るためバイト保持の既存受理として維持し
    残FAILとする (実体化形は保存できないため止める)。
    """
    if len(raw) < 2:
        _os2_fail(f"長さ {len(raw)}B で version 欄に満たない")
    version = struct.unpack(">H", raw[:2])[0]
    expected = _OS2_LENGTHS.get(version)
    if expected is not None and len(raw) < expected:
        _os2_fail(
            f"version {version} の宣言長 {expected}B に対して"
            f"長さ {len(raw)}B で切断し、再読込で未捕捉例外と"
            "なる")


def _check_os2_materialized(table) -> None:
    """実体化済み OS/2 テーブルの構造を判定する
    (compiler99)。"""
    missing = object()
    version = getattr(table, "version", missing)
    if version is missing:
        _os2_fail("version がない")
    if isinstance(version, bool) or not isinstance(version, int) \
            or version not in _OS2_LENGTHS:
        _os2_fail(
            f"version={version!r} が不正 (実体化済み OS/2 は "
            "0〜5 としてのみ保存でき、未知版・bool・float・"
            "文字列は保存時に未捕捉例外か別版へ黙って化ける)")

    def check_int(field, low, high, kind):
        value = getattr(table, field, missing)
        if value is missing:
            _os2_fail(f"{field} がない")
        if isinstance(value, bool) or not isinstance(value, int) \
                or not (low <= value <= high):
            _os2_fail(
                f"{field}={value!r} が {kind} 欄に収まらない")

    for field in _OS2_INT16_FIELDS:
        check_int(field, -32768, 32767, "int16")
    for field in _OS2_UINT16_FIELDS:
        check_int(field, 0, 0xFFFF, "uint16")
    for field in _OS2_UINT32_FIELDS:
        check_int(field, 0, 0xFFFFFFFF, "uint32")
    if version >= 1:
        for field in ("ulCodePageRange1", "ulCodePageRange2"):
            check_int(field, 0, 0xFFFFFFFF, "uint32")
    if version >= 2:
        for field in ("sxHeight", "sCapHeight"):
            check_int(field, -32768, 32767, "int16")
        for field in ("usDefaultChar", "usBreakChar",
                      "usMaxContext"):
            check_int(field, 0, 0xFFFF, "uint16")
    if version == 5:
        for field in ("usLowerOpticalPointSize",
                      "usUpperOpticalPointSize"):
            value = getattr(table, field, missing)
            if value is missing:
                _os2_fail(f"{field} がない")
            # compile は round(value * 20) を uint16 欄へ書く。
            # bool は 1.0 へ黙って化け、20分の1刻みで表せ
            # ない値は別値へ黙って丸められるため止める
            # (展開形の raw/20 は刻みに一致する)。
            if isinstance(value, bool) \
                    or not isinstance(value, (int, float)):
                _os2_fail(
                    f"{field}={value!r} が数値でない")
            try:
                scaled = value * 20
                rounded = round(scaled)
            except (OverflowError, ValueError):
                _os2_fail(
                    f"{field}={value!r} が uint16 欄に収まらない")
            if not (0 <= rounded <= 0xFFFF) \
                    or abs(scaled - rounded) > 1e-6:
                _os2_fail(
                    f"{field}={value!r} が20分の1刻みの "
                    "uint16 欄で表せない")
    panose = getattr(table, "panose", missing)
    if panose is missing:
        _os2_fail("panose がない")
    for field in _OS2_PANOSE_FIELDS:
        value = getattr(panose, field, missing)
        if value is missing:
            _os2_fail(f"panose.{field} がない")
        if isinstance(value, bool) or not isinstance(value, int) \
                or not (0 <= value <= 0xFF):
            _os2_fail(
                f"panose.{field}={value!r} が uint8 欄に"
                "収まらない")
    vend = getattr(table, "achVendID", missing)
    if vend is missing:
        _os2_fail("achVendID がない")
    if isinstance(vend, (bytes, bytearray)):
        # 非ASCIIの生バイト列は展開形でも bytes のまま残り、
        # 4B ちょうどなら保存・再読込で同じ値になる。
        if len(vend) != 4:
            _os2_fail(
                f"achVendID={bytes(vend)!r} が4バイトでなく"
                "保存時に切り捨て・ゼロ埋めされる")
    elif isinstance(vend, str):
        try:
            encoded = vend.encode("ascii")
        except UnicodeEncodeError:
            _os2_fail(
                f"achVendID={vend!r} が ASCII で表せない")
        if len(encoded) != 4:
            _os2_fail(
                f"achVendID={vend!r} が4文字でなく保存時に"
                "切り捨て・ゼロ埋めされる")
    else:
        _os2_fail(f"achVendID={vend!r} が文字列でも"
                  "バイト列でもない")


def _check_os2_table(font: TTFont) -> None:
    """OS/2 テーブルの構造不正を TH070 で止める
    (compiler99)。

    残FAIL「必須テーブル内容の構造不正全般の残り」のうち
    OS/2 を是正する。実測 (是正前): 生 OS/2 の空・
    version 欄切断・既知版 0〜5 の宣言長未満 (78/86/96/
    100B) は open_input を受理し modify_file でバイト
    保持されたまま出力され、再読込では未捕捉 struct.error
    となった。実体化済み形でも version の欠落・未知版・
    bool (version 1 へ化ける)・float・文字列、各欄の
    int16/uint16/uint32 範囲外・bool/float/文字列・欠落、
    version 5 の optical size 欠落・bool・NaN/inf・
    20分の1刻みで表せない値 (別値へ丸められる)、
    panose の欠落・None・バイト列・欄の uint8 範囲外等、
    achVendID の欠落・型不正・4文字/4バイトでない形
    (切り捨て・ゼロ埋め)・非ASCII文字列は plan_bases・
    make_plan・apply_modify・generate_payload・
    program_from_source の全入口を受理し、保存時に未捕捉
    例外か黙った正規化となった。欠けた欄は他のテーブル
    から一意に定まらず、落とせば OS/2 実体が消えるため、
    kern (compiler96)・gasp (compiler97)・name
    (compiler98) と同形に既存コード TH070 (新規診断
    なし) で部分変更前に止める。OS/2 自体の欠落は必須
    テーブルではないため既存受理として維持する。

    判定は open_input・plan_bases・make_plan・
    apply_modify (modify_file は open_input 経由)・
    generate_payload・program_from_source の全入口で、
    name 判定の後に行う。未実体化の lazy 入力は OS/2 を
    実体化せず生バイト列だけを見る。宣言長を超える末尾
    バイト、未知版 (6以上) の生バイト保持、版数より
    新しい欄の属性が残る実体化形 (version が形式を決め
    余分属性は表に含まれない)、予約ビット・仕様範囲外の
    欄値 (欄幅に収まる形)、achVendID の4バイト列・
    NUL入り4文字、optical size の整数・逆転した上下、
    extract_outline・cap_height_ref の対象限定受理は
    維持する。正常入力バイトは不変である。
    """
    tables = getattr(font, "tables", None)
    table = None
    explicit = False
    if isinstance(tables, dict) and "OS/2" in tables:
        table = tables["OS/2"]
        explicit = True
    elif isinstance(font, dict) and "OS/2" in font:
        table = font["OS/2"]    # stub 辞書形
        explicit = True
    if explicit and table is None:
        _os2_fail("テーブル実体が None である")
    if not explicit:
        try:
            present = "OS/2" in font
        except Exception:
            present = False
        if not present:
            return
        _table, raw = _table_state(font, "OS/2")
        if raw is None:
            _os2_fail("テーブルが読めない")
        _check_os2_raw(raw)
        return
    # 生バイト列保持は DefaultTable そのものの場合だけである
    # (OS/2 クラスへ data 属性を置いた形は compile が欄を
    # 読むため生保持にならない)。
    from fontTools.ttLib.tables.DefaultTable import DefaultTable
    if type(table) is DefaultTable:
        data = getattr(table, "__dict__", {}).get("data")
        if data is None:
            _os2_fail("保持バイト列 data がない")
        if not isinstance(data, (bytes, bytearray)):
            _os2_fail("保持バイト列 data がバイト列でない")
        _check_os2_raw(bytes(data))
        return
    _check_os2_materialized(table)


def _hhea_fail(tag: str, detail: str) -> None:
    raise ModifyError(
        TH070, f"{tag} テーブルが構造として読めない ({detail})")


# hhea/vhea の欄構成 (固定長36B)。tableVersion は hhea が
# 1.0 (0x00010000) のみ、vhea は 1.0 と 1.1 (0x00011000。
# システムフォントの vhea 3件中2件が 1.1) を受理する。
# metricDataFormat は現行形式を表す 0 のみである。予約欄は
# hhea が reserved0〜3、vhea が reserved1〜4 で、非ゼロ値も
# バイト保持で内容が定まるため型範囲内なら受理する。
_HHEA_FIELDS = (
    ("ascent", -32768, 32767, "int16"),
    ("descent", -32768, 32767, "int16"),
    ("lineGap", -32768, 32767, "int16"),
    ("advanceWidthMax", 0, 0xFFFF, "uint16"),
    ("minLeftSideBearing", -32768, 32767, "int16"),
    ("minRightSideBearing", -32768, 32767, "int16"),
    ("xMaxExtent", -32768, 32767, "int16"),
    ("caretSlopeRise", -32768, 32767, "int16"),
    ("caretSlopeRun", -32768, 32767, "int16"),
    ("caretOffset", -32768, 32767, "int16"),
    ("reserved0", -32768, 32767, "int16"),
    ("reserved1", -32768, 32767, "int16"),
    ("reserved2", -32768, 32767, "int16"),
    ("reserved3", -32768, 32767, "int16"),
)
_VHEA_FIELDS = (
    ("ascent", -32768, 32767, "int16"),
    ("descent", -32768, 32767, "int16"),
    ("lineGap", -32768, 32767, "int16"),
    ("advanceHeightMax", 0, 0xFFFF, "uint16"),
    ("minTopSideBearing", -32768, 32767, "int16"),
    ("minBottomSideBearing", -32768, 32767, "int16"),
    ("yMaxExtent", -32768, 32767, "int16"),
    ("caretSlopeRise", -32768, 32767, "int16"),
    ("caretSlopeRun", -32768, 32767, "int16"),
    ("caretOffset", -32768, 32767, "int16"),
    ("reserved1", -32768, 32767, "int16"),
    ("reserved2", -32768, 32767, "int16"),
    ("reserved3", -32768, 32767, "int16"),
    ("reserved4", -32768, 32767, "int16"),
)
_METRICS_HEAD_SPECS = (
    ("hhea", (0x00010000,), _HHEA_FIELDS, "numberOfHMetrics"),
    ("vhea", (0x00010000, 0x00011000), _VHEA_FIELDS,
     "numberOfVMetrics"),
)


def _check_metrics_head_raw(tag: str, versions, raw: bytes) -> None:
    """生 hhea/vhea バイト列の構造を判定する (compiler100)。

    長さ36Bでない形は compiler63 が open_input・
    apply_modify で TH070 としていたが、plan_bases・
    make_plan・generate_payload・program_from_source と
    DefaultTable 保持形では素通りしていた。tableVersion と
    metricDataFormat は欄構成・メトリクス形式を決める欄で
    あり、固定値でない形は現行形式として他欄 (宣言位置・
    集計欄) を解釈する前提が成り立たないため、生形式でも
    実体化形と同じ境界で止める (head/maxp 版数・
    glyphDataFormat の compiler70・71 と同形)。他の生欄は
    欄幅内として読める形のみであり、予約欄の非ゼロ・
    caret 傾き・ascent/descent の符号等の設計値はバイト
    保持で内容が定まるため受理する。numberOfHMetrics /
    numberOfVMetrics の宣言不正は compiler62 の生長からの
    修復・TH070 に委ねる。
    """
    if len(raw) != 36:
        raise ModifyError(
            TH070,
            f"{tag} テーブル長 {len(raw)}B が固定長36Bでなく"
            "構造として読めない")
    version = struct.unpack_from(">L", raw, 0)[0]
    if version not in versions:
        _hhea_fail(
            tag,
            f"tableVersion={version:#010x} が不正 "
            f"({'・'.join(f'{v:#010x}' for v in versions)} "
            "でなければならない)")
    metric_format = struct.unpack_from(">h", raw, 32)[0]
    if metric_format != 0:
        _hhea_fail(
            tag,
            f"metricDataFormat={metric_format} が不正 "
            "(0 でなければならない)")


def _check_metrics_head_materialized(tag, versions, fields,
                                     count_field, table) -> None:
    """実体化済み hhea/vhea テーブルの構造を判定する
    (compiler100)。"""
    missing = object()

    def check_int(field, low, high, kind):
        value = getattr(table, field, missing)
        if value is missing:
            _hhea_fail(tag, f"{field} がない")
        if isinstance(value, bool) or not isinstance(value, int) \
                or not (low <= value <= high):
            _hhea_fail(
                tag, f"{field}={value!r} が {kind} 欄に収まらない")
        return value

    version = getattr(table, "tableVersion", missing)
    if version is missing:
        _hhea_fail(tag, "tableVersion がない")
    if isinstance(version, bool) or not isinstance(version, int) \
            or version not in versions:
        _hhea_fail(
            tag,
            f"tableVersion={version!r} が不正 "
            f"({'・'.join(f'{v:#010x}' for v in versions)} "
            "でなければならない。int 1・float 1.0・bool は "
            "1.0 へ黙って化ける)")
    for field, low, high, kind in fields:
        check_int(field, low, high, kind)
    metric_format = check_int(
        "metricDataFormat", -32768, 32767, "int16")
    if metric_format != 0:
        _hhea_fail(
            tag,
            f"metricDataFormat={metric_format} が不正 "
            "(0 でなければならない)")
    # 宣言値そのものの構造不正 (0・グリフ数超過・hmtx 生長
    # 不足) は compiler62 の修復・TH070 の担当であり、ここ
    # では型と欄幅だけを見る。bool・float・文字列・欠落は
    # hmtx/vmtx が生形式のとき保存時に未捕捉例外か別宣言へ
    # 化け (bool は1)、実体化済みのときも再計算で黙って
    # 上書きされるため、head の再計算欄 (compiler74) と
    # 同じ境界で止める。uint16 範囲内の 0・超過宣言は
    # 修復受理を維持する。
    check_int(count_field, 0, 0xFFFF, "uint16")


def _check_hhea_table(font: TTFont) -> None:
    """hhea/vhea テーブルの構造不正を TH070 で止める
    (compiler100)。

    残FAIL「hhea 他欄の実体化形不正」を、対称な vhea を
    含めて是正する。実測 (是正前): 実体化済み形の
    tableVersion の 0・2.0 版・int 1・float 1.0・bool
    (いずれも 1.0 へ黙って化けるか不正版のまま出力)・
    文字列・欠落、ascent/descent/lineGap・集計4欄・
    caret 3欄・予約4欄の int16/uint16 範囲外・bool
    (1 へ化ける)・float・文字列・欠落、metricDataFormat
    の非ゼロ・型不正・欠落、numberOfHMetrics の bool
    (hmtx 生形式では宣言1として解釈が変わる)・float・
    文字列・欠落・uint16 範囲外、テーブル None・
    DefaultTable の data 欠落/型不正/36Bでない保持形は
    plan_bases・make_plan・apply_modify・
    generate_payload・program_from_source の全入口を
    受理し、保存時に未捕捉例外 (struct.error・
    TypeError・KeyError・AttributeError) か黙った正規化・
    実態修復への紛れ込み・壊れた長さの出力となった。
    集計欄は compiler57 の実態修復や metrics 明示時の
    再計算で上書きされ得るが、計画・生成入口では再計算
    されず素通りするため、head bbox 欄 (compiler74) と
    同じく形の取り違えは止める。生形式でも長さ36Bでない
    形は compiler63 が open_input・apply_modify のみで
    止めており他入口では素通りし、tableVersion・
    metricDataFormat の固定値でない形は全入口でバイト
    保持のまま出力されていた。欠けた欄は他のテーブル
    から一意に定まらず、落とせばメトリクス見出し実体が
    消えるため、kern (compiler96)〜OS/2 (compiler99) と
    同形に既存コード TH070 (新規診断なし) で部分変更前に
    止める。

    判定は open_input・plan_bases・make_plan・
    apply_modify (modify_file は open_input 経由)・
    generate_payload・program_from_source の全入口で、
    OS/2 判定の後に行う。未実体化の lazy 入力は
    hhea/vhea を実体化せず生バイト列だけを見る。
    hhea/vhea 自体の欠落 (本判定では止めず、直後の
    _check_metrics_table_pairs が compiler101 で全入口
    TH070 とする)、予約欄の
    非ゼロ値、caret 傾き・ascent/descent/lineGap の
    符号等の設計値、集計欄の実態を包含しない宣言
    (compiler57 の実態修復)、numberOfHMetrics /
    numberOfVMetrics の uint16 範囲内の宣言不正
    (compiler62 の修復)、vhea 版数 1.1、
    extract_outline・cap_height_ref の対象限定受理は
    維持する。正常入力バイトは不変である (システム
    フォント1,845件は hhea 全件36B・tableVersion 1.0・
    metricDataFormat 0・予約欄全ゼロ、vhea 3件も36B・
    版数1.0/1.1・metricDataFormat 0)。
    """
    for tag, versions, fields, count_field in _METRICS_HEAD_SPECS:
        tables = getattr(font, "tables", None)
        table = None
        explicit = False
        if isinstance(tables, dict) and tag in tables:
            table = tables[tag]
            explicit = True
        elif isinstance(font, dict) and tag in font:
            table = font[tag]    # stub 辞書形
            explicit = True
        if explicit and table is None:
            _hhea_fail(tag, "テーブル実体が None である")
        if not explicit:
            try:
                present = tag in font
            except Exception:
                present = False
            if not present:
                continue
            _table, raw = _table_state(font, tag)
            if raw is None:
                _hhea_fail(tag, "テーブルが読めない")
            _check_metrics_head_raw(tag, versions, raw)
            continue
        # 生バイト列保持は DefaultTable そのものの場合だけ
        # である (hhea/vhea クラスへ data 属性を置いた形は
        # compile が欄を読むため生保持にならない)。
        from fontTools.ttLib.tables.DefaultTable import DefaultTable
        if type(table) is DefaultTable:
            data = getattr(table, "__dict__", {}).get("data")
            if data is None:
                _hhea_fail(tag, "保持バイト列 data がない")
            if not isinstance(data, (bytes, bytearray)):
                _hhea_fail(tag, "保持バイト列 data がバイト列でない")
            _check_metrics_head_raw(tag, versions, bytes(data))
            continue
        _check_metrics_head_materialized(
            tag, versions, fields, count_field, table)


def _check_metrics_table_pairs(font: TTFont) -> None:
    """メトリクステーブル対の欠落を TH070 で止める
    (compiler101)。

    残FAIL「hhea/vhea 自体の欠落・メトリクステーブル対の
    片方欠落を一部の既存入口で受理する形」を是正する。
    実測 (是正前、3グリフ合成フォントの構築形・reader
    残存形・lazy 形): hhea 欠落・hmtx 欠落・hhea/hmtx
    両方欠落は plan_bases・program_from_source を受理し
    (make_plan・apply_modify・generate_payload は必須
    テーブル検査、open_input・modify_file は必須テーブル
    検査で TH070)、vhea のみ・vmtx のみは plan_bases・
    make_plan・generate_payload・program_from_source を
    受理していた (apply_modify・open_input・modify_file
    は _repair_metrics_count の compiler64 対検査で
    TH070)。受理形を保存すると必須テーブル hhea/hmtx を
    欠いた出力や、宣言の指す vmtx の無い出力・宣言元の
    無い vmtx を持つ出力が黙って生成された。仕様は
    Modify 入力に必須テーブル hhea・hmtx を要求しており
    (modify-profile 5.7.1節)、欠落受理の明示はない。
    欠けた側の内容 (宣言値・metrics) は残った側・他の
    テーブルから一意に定まらず修復できないため、
    compiler64/65 と同じ文面・既存コード TH070 (新規
    診断なし) で部分変更前に止める。metrics 指定ソース
    で hmtx 欠落が従来 TH073 (metrics 適用不能) だった
    形も、必須テーブル欠落として TH070 が先に立つ
    (compiler65 の Payload metrics と同方向)。

    判定は _check_hhea_table の直後に open_input・
    plan_bases・make_plan・apply_modify (modify_file は
    open_input 経由)・generate_payload・
    program_from_source の全入口で行う。既存構造診断
    (metrics 余分項目・hhea/vhea 欄不正等) が先に立つ
    優先順は変えない。open_input・make_plan・
    apply_modify では必須テーブル検査が先に立つため
    hhea/hmtx 欠落の文面は従来どおりであり、vhea/vmtx
    片方欠落は従来の _repair_metrics_count 位置より
    前倒しになる (どちらも TH070)。対の有無は実体化・
    生バイト列の可読性によらず証明でき、lazy テーブル
    は実体化しない。両方とも無い vhea/vmtx は垂直
    メトリクスなしの正常形として受理し、両方ある形・
    numberOfHMetrics/numberOfVMetrics の宣言修復
    (compiler62)、extract_outline・cap_height_ref の
    対象限定受理は維持する。正常入力バイトは不変で
    ある (システムフォント1,845件で hhea/hmtx は全件
    両方あり、vhea/vmtx は両方あり3件・両方なし
    1,842件。compiler64/65 実測)。
    """
    def present(tag: str) -> bool:
        tables = getattr(font, "tables", None)
        if isinstance(tables, dict) and tag in tables:
            return True
        if isinstance(font, dict) and tag in font:
            return True
        try:
            return tag in font
        except Exception:
            return False

    if not present("hhea") and not present("hmtx"):
        raise ModifyError(
            TH070,
            "必須テーブル hhea/hmtx が両方ともなく"
            "構造として読めない")
    for head_tag, metrics_tag in (("hhea", "hmtx"),
                                  ("vhea", "vmtx")):
        if present(head_tag) != present(metrics_tag):
            present_tag = head_tag if present(head_tag) \
                else metrics_tag
            missing_tag = metrics_tag if present(head_tag) \
                else head_tag
            raise ModifyError(
                TH070,
                f"{present_tag} テーブルはあるが対の "
                f"{missing_tag} テーブルがなく"
                "構造として読めない")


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
    mismatched = _checksum_mismatches_cached(data)
    if mismatched and not allow_checksum_mismatch:
        raise ModifyError(
            TH070,
            "テーブルチェックサム不一致: "
            + ", ".join(repr(t) for t in mismatched)
            + " (継続には allow_checksum_mismatch の明示許可が必要)")
    # 実署名付き DSIG は非対応 (compiler25)。allow_checksum_mismatch
    # の許可でも継続できない。署名数0のダミーはバイト保持で受理し、
    # 生バイト列を font に付けて make_plan/apply_modify でも同じ
    # 判定ができるようにする (lazy 展開で保持を壊さないため)。
    dsig_raw = _raw_table(data, "DSIG")
    _check_dsig_raw(dsig_raw)
    try:
        font = TTFont(str(path), lazy=True, recalcBBoxes=False,
                      recalcTimestamp=False)  # head.created/modified 保持 (B13)
    except Exception as e:
        raise ModifyError(TH070, f"sfnt 構造が読めない: {e}") from e
    # compiler91: 容器宣言 (flavor・flavorData・sfntVersion) も
    # 全入口共通の判定 (本経路はファイル署名で判定済みのため
    # 通常は無操作)。
    _check_container_declaration(font)
    for tag in UNSUPPORTED_TAGS:
        if tag in font:
            raise ModifyError(TH070, f"{tag.strip()} テーブルを持つフォントは非対応")
    # GDEF の Item Variation Store も fvar 軸なしでは無効で、保持
    # 出力は OTS に拒否される (上記バリエーションテーブルと同根)。
    # lazy フォントの GDEF を展開するとバイト保持 (B04/B14) が
    # 壊れるため、生バイト列のヘッダだけを見る: version 1.3 の
    # ItemVarStore offset32 は先頭14バイト目にある。
    if "GDEF" in font:
        num_tables = struct.unpack(">H", data[4:6])[0]
        for i in range(num_tables):
            entry = 12 + 16 * i
            if data[entry:entry + 4] != b"GDEF":
                continue
            _cs, offset, length = struct.unpack(
                ">III", data[entry + 4:entry + 16])
            raw = data[offset:offset + length]
            if len(raw) >= 18:
                version = struct.unpack(">I", raw[:4])[0]
                var_store_off = struct.unpack(">I", raw[14:18])[0]
                if version >= 0x00010003 and var_store_off:
                    raise ModifyError(
                        TH070,
                        "GDEF Item Variation Store を持つフォントは"
                        "非対応")
            break
    _check_required_tables(font)
    # compiler103: 任意テーブルの実体 None も TH070 とする
    # (本経路は lazy のため通常は無操作)。
    _check_table_entities(font)
    # compiler74: head 他欄の形・範囲と生 head 長の不正も
    # 全入口共通の判定 (head を実体化する後段の検査より先に
    # 行う。本経路でも従来は未捕捉例外・不正値出力だった)。
    _check_head_other_fields(font)
    # compiler75: numGlyphs とグリフ実態 (loca 件数・生 post の
    # グリフ数宣言) の不整合も全入口共通の判定 (グリフ順を
    # 導出する後段より先に行う。本経路でも従来はグリフ消失・
    # 黙った改名・未捕捉例外だった)。
    _check_num_glyphs(font)
    # compiler76: post 形式別内容の切断・構造不正も
    # TH070 とする (グリフ順を導出する段より先に行う)。
    _check_post_content(font)
    # compiler89: 実体化済みでも reader に残る生 post の欄・
    # 形式別内容不整合も TH070 とする (直接 Payload 経路の
    # evasion をソース・生成経路と同一境界で止める)。
    _check_post_raw_reader(font)
    # compiler77: post ヘッダ他欄8欄の形・範囲の不正も
    # TH070 とする (本経路は lazy のため生欄は型範囲内)。
    _check_post_header_fields(font)
    # compiler78: glyphOrder の重複・空名・None と
    # post.glyphOrder 一時属性の形も TH070 とする
    # (グリフ順を導出する段より前に行う)。
    _check_glyph_order(font)
    # compiler67/68: 実体化済み metrics 辞書のグリフ欠落・
    # 値の形・範囲の不正も TH070 (本経路は lazy のため通常は無操作)。
    _check_materialized_metrics(font)
    # compiler96: kern テーブルの構造・参照先不正も TH070
    # (本経路は lazy のため生バイト列だけを見る)。
    _check_kern_table(font)
    # compiler97: gasp テーブルの構造不正も TH070
    # (modify_file の実体化段で未捕捉例外・重複範囲の
    # 黙った消失となる。lazy は生バイト列だけを見る)。
    _check_gasp_table(font)
    # compiler98: name テーブルの構造不正も TH070
    # (生形式は再読込でレコードが黙って落ち、実体化形は
    # 保存時に未捕捉例外・黙った正規化となる。lazy は
    # 生バイト列だけを見る)。
    _check_name_table(font)
    # compiler99: OS/2 テーブルの構造不正も TH070
    # (生形式の切断は再読込で未捕捉例外、実体化形は
    # 保存時に未捕捉例外・黙った正規化となる。lazy は
    # 生バイト列だけを見る)。
    _check_os2_table(font)
    # compiler100: hhea/vhea テーブルの構造不正も TH070
    # (実体化形は保存時に未捕捉例外・黙った正規化となり、
    # 生形式の長さ・版数・metricDataFormat 不正も他入口では
    # 素通りしていた。lazy は生バイト列だけを見る)。
    _check_hhea_table(font)
    # compiler101: hhea/vhea 自体の欠落・メトリクス
    # テーブル対の片方欠落も TH070 とする (従来は一部
    # 入口で受理し、必須テーブル・対を欠いた出力が
    # 黙って生成された)。
    _check_metrics_table_pairs(font)
    # compiler69: unitsPerEm の形・範囲も全入口共通の判定
    # (本経路は従来から範囲外を TH070 としていた)。
    _check_units_per_em(font)
    # compiler70: head 固定値欄 (magicNumber/glyphDataFormat)
    # の不正も全入口共通の判定 (本経路でも従来は素通りし
    # 不正値のまま出力されていた)。
    _check_head_fixed_fields(font)
    # compiler73: maxp 各欄の形・範囲と生 maxp 長の不正も
    # 全入口共通の判定 (版数検査の実体化より先に行う。
    # 本経路でも従来は未捕捉例外となっていた)。
    _check_maxp_fields(font)
    # compiler71: head/maxp 版数欄 (tableVersion) の不正も
    # 全入口共通の判定 (本経路でも従来は素通りし不正値の
    # まま出力、または未捕捉例外となっていた)。
    _check_table_versions(font)
    # compiler72: post 形式欄 (formatType) の不正も全入口共通の
    # 判定 (本経路でも従来は素通りし未捕捉例外となっていた。
    # 生バイト列だけを見て post を実体化しない)。
    _check_post_format(font)
    # compiler62/63/64/65: numberOfHMetrics/numberOfVMetrics が
    # 構造不正な入力は、metrics を読む経路 (ソース metrics 指定・
    # Payload metrics の実体化) が未捕捉例外で落ち、読まない
    # 経路は metrics の読めない出力を黙って生成していた。
    # 生長から一意に定まる宣言はここで修復し、定まらない形と
    # 長さ36Bでない hhea/vhea、片方だけのメトリクステーブル
    # 対、両方とも無い hhea/hmtx は TH070 (ファイル経路では
    # 上の必須テーブル検査が先に TH070 とする)。
    _repair_metrics_count(font)
    # 輪郭数0グリフ埋め込み命令は fontTools 展開で消えるため、生
    # バイト列のうちに捕捉する。解釈できない埋め込みは TH070。
    font._ts_zero_contour_instr = _scan_zero_contour_embedded(data)
    font._ts_dsig_raw = dsig_raw
    # compiler86: 輪郭・点数系 maxp 6欄の実態 (複合の展開後
    # 点数・輪郭数を含む) が uint16 を超える入力は、適用段で
    # 65,535 へ頭打ちにして黙って出力せず TH063 とする
    # (compiler85 の生成系入口と同一判定。構造不正の TH070
    # 群より後に判定し、既存の診断優先順は変えない)。
    # compiler87: 壊れた展開済みグリフと循環・欠落複合も
    # TH070 とする (平坦化実態が定まらない形を計画・適用の
    # 後段へ進ませない。部分変更前に判定する。グリフ順の
    # 導出は post/maxp の生検査より後にする: 導出失敗時の
    # 部分実体化が後段の既存 TH070 診断を壊すため。TH070 群
    # の最後、実態超過 TH063 より先)。
    _check_glyph_structure(font)
    # compiler92/93: glyf.glyphOrder 一時属性の不整合と
    # 余分な glyf 辞書項目も TH070 とする (保存時に輪郭が
    # 化ける・消える・未捕捉例外となる形。構造診断の後、
    # TH063 より先)。
    _check_glyf_glyph_order(font)
    _check_outline_maxp_overflow(font)
    return font


# --- グリフ対応付け (B03) ---------------------------------------------------

# fontTools TTFont.getBestCmap の既定の優先順 (HarfBuzz と同じ)。
_CMAP_PREFERENCES = ((3, 10), (0, 6), (0, 4), (3, 1),
                     (0, 3), (0, 2), (0, 1), (0, 0))


def _best_unicode_cmap(font):
    """最良の Unicode cmap 辞書。無ければ None (compiler107)。

    対象限定入口 (generate.cap_height_ref・resolve_glyph の
    unicode 指定・source._name_to_cp) と
    program_from_source (compiler118。影のない
    DefaultTable 生バイト列形 cmap で font.getBestCmap()
    が未捕捉 AttributeError となっていた) が結果の決定に
    必要な
    cmap 実体構造だけを、既存コード TH070 (新規診断なし。
    全入口の _check_cmap_references と同境界・ほぼ同文面) で
    止める。実測 (是正前): cmap.tables が None・str・int・
    [None] の形は getBestCmap() が未捕捉 TypeError/
    AttributeError、tables={}・選択されるサブテーブルの
    cmap=None/[] 等の falsy な非辞書・platformID/platEncID
    が文字列/None の形は Unicode cmap 不在として黙って
    フォールバック (cap_height_ref の head.yMax) や
    TH071 へ落ち、cmap 実体 None は reader 残存形で生
    バイト列から黙って復活して受理され、cmap 欠落・
    cmap 実体が str/int/list/dict の形・選択サブテーブル
    の未展開 data 破損・lazy 生 cmap の記録破損は未捕捉
    例外となった (実体化の有無で結果が変わる形を含む。
    compiler104・106 と同境界)。

    要求するのは、cmap の存在・実体 None でないこと、
    サブテーブル列であること、最良サブテーブルの選択を
    証明する全サブテーブルの platformID/platEncID
    (uint16 の整数。読めない形は優先 Unicode サブ
    テーブルを隠し得る)、選択されたサブテーブルの cmap
    が辞書であることだけである。結果に不要なものは
    既存受理を維持する: 空のサブテーブル列・Mac/symbol・
    形式14のみ等の Unicode cmap 不在 (None を返す。
    compiler85・86 の境界)、選択されないサブテーブル
    (低優先・Mac・形式14) の cmap 内容の欠落・None・
    破損、対象外コードの参照先・キー形、形式・版数・
    language 等の選択と無関係な欄、tables の tuple 形。
    DefaultTable の生バイト列形 (全入口が受理する構築形)
    は展開して読み、読めなければ TH070 とする。lazy
    未実体化は通常どおり実体化して読むが、明示的に
    置かれた実体 None は復活させずに止める。正常入力の
    生成バイトは不変である。
    """
    tables = getattr(font, "tables", None)
    if isinstance(tables, dict) and "cmap" in tables \
            and tables["cmap"] is None \
            and not isinstance(font, dict):
        raise ModifyError(
            TH070,
            "必須テーブル cmap の実体が None で"
            "構造として読めない")
    try:
        present = "cmap" in font
    except Exception:
        # tables だけを持つ stub 形は tables の有無で見る
        present = isinstance(tables, dict) and "cmap" in tables
    if not present:
        raise ModifyError(TH070, "必須テーブル cmap がない")
    if isinstance(tables, dict) and tables.get("cmap") is not None:
        table = tables["cmap"]
    elif isinstance(font, dict):
        table = font.get("cmap")
        if table is None:
            raise ModifyError(
                TH070, "cmap テーブルが構造として読めない")
    else:
        try:
            table = font["cmap"]    # lazy 未実体化を実体化する
        except Exception as e:
            raise ModifyError(
                TH070,
                "cmap テーブルが読めず構造として読めない") from e
        if table is None:
            raise ModifyError(
                TH070,
                "必須テーブル cmap の実体が None で"
                "構造として読めない")
    table_dict = getattr(table, "__dict__", None)
    if not isinstance(table_dict, dict):
        raise ModifyError(
            TH070, "cmap テーブルが構造として読めない")
    if isinstance(table, table__c_m_a_p) \
            or "tables" in table_dict:
        subtables = table_dict.get("tables")
        if not isinstance(subtables, (list, tuple)):
            raise ModifyError(
                TH070,
                "cmap.tables が列でなく構造として読めない")
    else:
        raw = table_dict.get("data")
        if not isinstance(raw, (bytes, bytearray)):
            raise ModifyError(
                TH070,
                "cmap テーブルがサブテーブル列でも生バイト列"
                "でもなく構造として読めない")
        decompiled = table__c_m_a_p()
        try:
            decompiled.decompile(bytes(raw), font)
        except Exception as e:
            raise ModifyError(
                TH070,
                "cmap テーブルが読めず構造として読めない") from e
        subtables = decompiled.__dict__.get("tables")
        if not isinstance(subtables, (list, tuple)):
            raise ModifyError(
                TH070,
                "cmap.tables が列でなく構造として読めない")
    # 選択の証明には全サブテーブルの platform 欄が要る
    # (読めないサブテーブルが優先 Unicode 形を隠し得る)。
    candidates = []
    missing = object()
    for index, subtable in enumerate(subtables):
        key = []
        for field in ("platformID", "platEncID"):
            try:
                value = getattr(subtable, field)
            except Exception:
                value = missing
            if isinstance(value, bool) \
                    or not isinstance(value, int) \
                    or not (0 <= value <= 0xFFFF):
                raise ModifyError(
                    TH070,
                    f"cmap サブテーブル{index} の {field}="
                    f"{'なし' if value is missing else repr(value)}"
                    " が不正で構造として読めない")
            key.append(value)
        candidates.append((tuple(key), index, subtable))
    for preference in _CMAP_PREFERENCES:
        for key, index, subtable in candidates:
            if key != preference:
                continue
            try:
                cmap = getattr(subtable, "cmap")
            except Exception as e:
                raise ModifyError(
                    TH070,
                    f"cmap サブテーブル{index} の cmap が辞書で"
                    "なく構造として読めない") from e
            if not isinstance(cmap, dict):
                raise ModifyError(
                    TH070,
                    f"cmap サブテーブル{index} の cmap が辞書で"
                    "なく構造として読めない")
            return cmap
    return None


def _derived_glyph_order(font):
    """導出したグリフ順。導出不能は未捕捉例外でなく TH070
    (compiler108。generate._derived_glyph_order・
    source._resolve_gid と同一境界・同一文面)。

    対象限定入口 (resolve_glyph・glyph_point_count) は
    gid の分母と対象名の決定にグリフ順が要る。lazy 形で
    maxp が欠落した形等は導出が未捕捉 KeyError となり、
    glyphOrder 自体が文字列・None・非文字列要素の列の形は
    glyph_point_count が文字列添字で別グリフの点数を黙って
    受理していた (実測)。順の長さと maxp.numGlyphs の
    不一致自体は対象限定入口では分母を順長とする既存境界
    を維持し、ここでは判定しない。"""
    try:
        order = font.getGlyphOrder()
    except Exception as e:
        raise ModifyError(
            TH070,
            f"glyphOrder を導出できず構造として読めない: {e}"
        ) from e
    if not isinstance(order, (list, tuple)) \
            or any(not isinstance(name, str) for name in order):
        raise ModifyError(
            TH070,
            "glyphOrder がグリフ名の列でなく構造として読めない")
    return order


def _glyph_contour_count_bad(glyph):
    """輪郭数-2以下 (var複合・未定義) の値。無ければ None。

    判定は compiler84・generate._glyph_contour_count_bad と
    同形で、未展開 data 先頭と numberOfContours 属性の
    どちらかが -2以下なら止める。非整数の属性形は
    extract_outline の既存受理を維持するため見ない。"""
    data = getattr(glyph, "data", None)
    if isinstance(data, (bytes, bytearray)) and len(data) >= 2:
        count = struct.unpack_from(">h", data, 0)[0]
        if count <= -2:
            return count
    value = getattr(glyph, "numberOfContours", None)
    if isinstance(value, int) and not isinstance(value, bool) \
            and value <= -2:
        return value
    return None


def _check_one_glyph_contours(gid, name, glyph) -> None:
    """対象グリフの輪郭数-2以下を TH070 とする
    (generate._check_one_glyph_contours と同一文面)。"""
    bad = _glyph_contour_count_bad(glyph)
    if bad is not None:
        where = f"gid={gid} の" if isinstance(gid, int) \
            and gid >= 0 else ""
        raise ModifyError(
            TH070,
            f"{where}グリフ {name!r} の輪郭数 {bad} が "
            "-2以下 (var複合・未定義) で対象外であり"
            "構造として読めない")


def resolve_glyph(font: TTFont, gid=None, name=None, unicode_cp=None) -> int:
    """gid・name・unicode の併記一致を確かめて gid を返す (B03)。

    Unicode cmap を持たない形 (空 cmap・Mac/symbol 等の
    非Unicodeサブテーブルのみ) は、cmap バイト保持と
    gid/name 指定の Modify では正当な入力であり
    (仕様5.7.1.1 は cmap テーブルの存在のみを要求し、
    5.7.5.1 は cmap をバイト列保持とする)、全入口を
    TH070 で止めるとその保持まで壊れる (compiler85
    系統A実測)。一方 unicode 指定は未収録符号位置と
    同じく TH071 とする (仕様5.7.3-4)。是正前は
    getBestCmap() が None を返し未捕捉 AttributeError
    となっていた。

    compiler105: 非整数 (bool/float/str 等) の gid は
    従来 bool/float がそのまま戻り値として受理され
    (True・1.0 が返る)、str は比較で未捕捉 TypeError
    となった。範囲外・負と合わせて仕様5.7.3-5 の既存
    コード TH071 (新規診断なし。generate.extract_outline
    ・config.glyphs の gid 判定と同形) とする。正常入力
    の生成バイトは不変である。

    compiler107: unicode 指定で結果の決定に必要な cmap
    実体構造 (cmap.tables=None・tables={}・選択サブ
    テーブルの cmap=None・platform 欄不正・cmap 欠落・
    実体 None の reader からの黙った復活・対象コードの
    参照先欠落等) は _best_unicode_cmap の境界で既存
    コード TH070 とし、Unicode cmap 不在・未収録符号
    位置の TH071 とは区別する。gid/name のみの指定は
    cmap を要求せず既存受理を維持する (グリフ順導出が
    cmap を要する形で導出できない場合は TH070)。
    非整数・範囲外の unicode_cp も gid と同形に TH071
    とする (従来 float は受理され、str は未捕捉
    ValueError となった)。正常入力の生成バイトは
    不変である。
    """
    order = _derived_glyph_order(font)
    found: dict[str, int] = {}
    if gid is not None:
        if isinstance(gid, bool) or not isinstance(gid, int) \
                or not (0 <= gid < len(order)):
            raise ModifyError(TH071, f"gid={gid!r} が範囲外")
        found["gid"] = gid
    if name is not None:
        hits = [i for i, n in enumerate(order) if n == name]
        if not hits:
            raise ModifyError(TH071, f"グリフ名 {name!r} がない")
        if len(hits) > 1:
            raise ModifyError(TH072, f"グリフ名 {name!r} が曖昧 ({len(hits)} 件)")
        found["name"] = hits[0]
    if unicode_cp is not None:
        if isinstance(unicode_cp, bool) \
                or not isinstance(unicode_cp, int) \
                or not (0 <= unicode_cp <= 0x10FFFF):
            raise ModifyError(
                TH071, f"unicode_cp={unicode_cp!r} が範囲外")
        cmap = _best_unicode_cmap(font)
        if cmap is None:
            raise ModifyError(
                TH071,
                f"Unicode cmap を持たず U+{unicode_cp:04X} が "
                "cmap にない")
        if unicode_cp not in cmap:
            raise ModifyError(TH071, f"U+{unicode_cp:04X} が cmap にない")
        gname = cmap[unicode_cp]
        if not isinstance(gname, str) or gname not in order:
            raise ModifyError(
                TH070,
                f"cmap の参照先グリフ名 {gname!r} "
                f"(コード {unicode_cp:#x}) が glyphOrder になく"
                "構造として読めない")
        found["unicode"] = order.index(gname)
    if not found:
        raise ModifyError(TH071, "グリフ指定が空")
    values = set(found.values())
    if len(values) > 1:
        raise ModifyError(TH072, f"グリフ指定が不一致: {found}")
    return values.pop()


def glyph_point_count(font: TTFont, gid: int) -> int:
    """実頂点数。Phantom Points (末尾4点) を含めない (B07)。

    compiler105: 範囲外・負・非整数 (bool/float/str/None 等)
    の gid は、従来未捕捉 IndexError/TypeError や負添字に
    よる末尾グリフの点数の黙った受理となったため、
    extract_outline・resolve_glyph と同じ既存コード
    TH071 (仕様5.7.3-5、新規診断なし) とする。

    compiler106: 結果の決定に必要な glyf の欠落・実体 None
    (対象グリフの辞書欠落・実体 None を含む) は、従来
    未捕捉 KeyError となり、reader が残る実体 None 形では
    生バイト列から黙って復活して受理された (実体化の有無
    で結果が変わる。compiler104 の extract_outline・
    cap_height_ref と同形の対象限定入口)。欠けた点数は
    他のテーブルから一意に定まらず 0 点へ黙って倒さない
    ため、全入口の必須テーブル判定と同一文面の既存コード
    TH070 (新規診断なし) で、実体化で None が置き換わる
    前に止める。診断優先順は extract_outline と同じく
    glyf TH070 が gid TH071 より先である。結果に不要な
    テーブル (cmap・maxp・head・post 等) の欠落・実体
    None と WOFF 読込形・lazy 未実体化の既存受理は
    維持する。正常入力の生成バイトは不変で
    ある。

    compiler108: 対象グリフの輪郭数-2以下 (属性形は
    従来点数を黙って受理し、未展開 data 形は展開で
    未捕捉 IndexError/ValueError となった。extract_outline・
    cap_height_ref・全入口は既に TH070)、グリフ順の導出
    不能 (lazy 形の maxp 欠落で未捕捉 KeyError、文字列の
    glyphOrder で別グリフの点数を黙って受理) と、対象
    グリフの展開不能 (lazy/WOFF 形で展開に要る head・
    loca 欠落、グリフ実体が str/int 等、切断・破損 data)
    も、結果の決定に必要な構造として既存コード TH070
    (新規診断なし。extract_outline・cap_height_ref と
    同境界・輪郭数とグリフ順は同一文面) で止める。
    対象外グリフの輪郭数-2以下、複合グリフの 0 点
    (構成先欠落を含む)、空グリフの 0 点、非整数の
    numberOfContours 属性、順長と maxp.numGlyphs の
    不一致、結果に不要なテーブルの欠落・実体 None
    (展開済み形の head・loca・maxp 欠落を含む) の
    既存受理は維持する。診断優先順は glyf 欠落 TH070、
    グリフ順 TH070、gid TH071、対象グリフ TH070 の順で
    extract_outline と同じである。正常入力の生成バイトは
    不変である。"""
    # compiler106: glyf の欠落・実体 None を、グリフ順導出・
    # 実体化による復活より前に止める (generate._require_table
    # と同一境界・同一文面。診断型は本モジュールの
    # ModifyError)。
    tables = getattr(font, "tables", None)
    if isinstance(tables, dict) and "glyf" in tables \
            and tables["glyf"] is None \
            and not isinstance(font, dict):
        raise ModifyError(
            TH070,
            "必須テーブル glyf の実体が None で"
            "構造として読めない")
    try:
        present = "glyf" in font
    except Exception:
        # tables だけを持つ stub 形は tables の有無で見る
        present = isinstance(tables, dict) and "glyf" in tables
    if not present:
        raise ModifyError(TH070, "必須テーブル glyf がない")
    order = _derived_glyph_order(font)
    if isinstance(gid, bool) or not isinstance(gid, int) \
            or not (0 <= gid < len(order)):
        raise ModifyError(TH071, f"gid={gid!r} が範囲外")
    name = order[gid]
    try:
        glyf_table = font["glyf"]    # lazy 未実体化を実体化する
    except Exception as e:
        raise ModifyError(
            TH070,
            f"グリフ {name!r} を展開できず構造として"
            f"読めない: {e}") from e
    glyphs = getattr(glyf_table, "glyphs", None)
    glyph = glyphs.get(name) if isinstance(glyphs, dict) else None
    if glyph is None:
        raise ModifyError(
            TH070,
            f"glyf にグリフ {name!r} がなく構造として読めない")
    _check_one_glyph_contours(gid, name, glyph)
    try:
        glyph = glyf_table[name]    # 未展開グリフを展開する
        if glyph.isComposite():
            return 0  # 複合グリフ自体は直接輪郭を持たない
        coords, _end_pts, _flags = glyph.getCoordinates(glyf_table)
        return len(coords)
    except ModifyError:
        raise
    except Exception as e:
        raise ModifyError(
            TH070,
            f"グリフ {name!r} を展開できず構造として"
            f"読めない: {e}") from e


_OUTLINE_MAXP_FIELDS = (
    "maxPoints", "maxContours", "maxCompositePoints",
    "maxCompositeContours", "maxComponentElements",
    "maxComponentDepth")


def _outline_maxp_actual(font: TTFont,
                         stop_at_overflow: bool = False):
    """輪郭・点数系 maxp 6欄の実態要求量と最初の超過 (compiler56/86)。

    戻り値は ((maxPoints, maxContours, maxCompositePoints,
    maxCompositeContours, maxComponentElements,
    maxComponentDepth), 超過 (グリフ名, 欄名) | None) で、
    要求量の各欄は 65,536 で飽和させる (ちょうど 65,535 と
    超過を区別するため。適用段の宣言修復用
    _outline_maxp_requirements は 65,535 で頭打ちに戻す)。
    stop_at_overflow=True では最初の超過で打ち切るため
    要求量は途中までの値になる (判定専用)。

    仕様5.7.8節は輪郭不変のため既存値保持とし、既存値が
    実態より小さい破損フォントでは実態へ合わせてよいと
    定めるが、従来は合わせていなかったため、宣言0の入力が
    実態8点2輪郭のまま受理・生成されていた (実測は
    test_compiler56_k05)。compiler48〜55 の宣言修復と同形に、
    出力側で既存値と実態の大きい方を書くための実態側である。
    実態が 65,535 を超える形は uint16 欄へ書けないため、
    compiler85 で生成系入口が、compiler86 で直接 Payload
    経路 (open_input / plan_bases / make_plan / apply_modify)
    が既存コード TH063 で止める (_check_outline_maxp_overflow)。

    実態は生 glyf のヘッダ・endPts 末尾・コンポーネント列
    だけから数え、座標は展開しない (CJK 全量でも支配項に
    しない)。展開済みグリフ (生データ無し) は
    endPts/coordinates・components から数える。複合の点数・
    輪郭数はコンポーネント再帰の平坦化合計 (メモ化 DAG
    計数で菱形複合でも指数展開しない)、深さは単純・空を0
    として複合で1を足す (fontTools maxp.recalc と同一定義。
    DejaVuSans の宣言と完全一致をテストで固定)。循環・欠落
    コンポーネント・切断形・var 複合 (輪郭数 -2 以下) の
    平坦化は証明できないためそのグリフ分を数えない (直接の
    コンポーネント個数 maxComponentElements だけは循環・
    欠落でも数える。残FAIL)。形が壊れて数えられない
    展開済みグリフ (非整数の輪郭数・読めない endPts 等) も
    推測せず数えない。
    """
    if "glyf" not in font:
        return (0, 0, 0, 0, 0, 0), None
    order = font.getGlyphOrder()
    glyphs = font["glyf"].glyphs
    # base: name -> (kind, points, contours, components|None)
    # kind は simple / composite / empty / unknown。
    base_cache: dict = {}
    # compiler133 系統C: 正確型 dict の取得は局所束縛する
    # (それ以外は従来どおり呼出ごとに hasattr で判定する)。
    base_glyphs_get = glyphs.get if type(glyphs) is dict else None

    def base(name):
        info = base_cache.get(name)
        if info is not None:
            return info
        glyph = base_glyphs_get(name) \
            if base_glyphs_get is not None else (
                glyphs.get(name) if hasattr(glyphs, "get")
                else None)
        info = ("unknown", 0, 0, None)
        if glyph is not None:
            raw = glyph.__dict__.get("data") \
                if type(glyph) is Glyph \
                or hasattr(glyph, "__dict__") else None
            if raw is not None:
                if isinstance(raw, (bytes, bytearray)):
                    if not raw:
                        info = ("empty", 0, 0, None)
                    elif len(raw) >= 10:
                        n_contours = struct.unpack_from(
                            ">h", raw, 0)[0]
                        if n_contours > 0:
                            if 10 + 2 * n_contours <= len(raw):
                                # 点数は endPts 末尾+1 だけで
                                # 定まるため全 endPts は読まない。
                                last = struct.unpack_from(
                                    ">H", raw,
                                    10 + 2 * (n_contours - 1))[0]
                                info = ("simple", last + 1,
                                        n_contours, None)
                        elif n_contours == 0:
                            info = ("empty", 0, 0, None)
                        elif n_contours == -1:
                            comps = []
                            pos = 10
                            ok = True
                            while True:
                                if pos + 4 > len(raw):
                                    ok = False
                                    break
                                flags, gid = struct.unpack_from(
                                    ">HH", raw, pos)
                                pos += 4
                                if gid >= len(order):
                                    ok = False
                                    break
                                comps.append(order[gid])
                                pos += 4 if flags & 0x0001 else 2
                                if flags & 0x0008:  # WE_HAVE_A_SCALE
                                    pos += 2
                                elif flags & 0x0040:  # X_AND_Y_SCALE
                                    pos += 4
                                elif flags & 0x0080:  # TWO_BY_TWO
                                    pos += 8
                                if pos > len(raw):
                                    ok = False
                                    break
                                if not flags & 0x0020:  # MORE_COMPONENTS
                                    break
                            if ok:
                                info = ("composite", 0, 0,
                                        tuple(comps))
                        # n_contours < -1 (var 複合) は unknown のまま。
            else:
                n_contours = getattr(glyph, "numberOfContours", 0)
                if isinstance(n_contours, int) \
                        and not isinstance(n_contours, bool):
                    if n_contours > 0:
                        end_pts = getattr(
                            glyph, "endPtsOfContours", None)
                        coords = getattr(glyph, "coordinates", None)
                        points = 0
                        if end_pts:
                            try:
                                last = end_pts[-1]
                            except Exception:
                                last = None
                            if isinstance(last, int) \
                                    and not isinstance(last, bool):
                                points = max(points, last + 1)
                        if coords is not None:
                            try:
                                points = max(points, len(coords))
                            except Exception:
                                pass
                        if points or end_pts or coords is not None:
                            info = ("simple", points,
                                    n_contours, None)
                    elif n_contours == 0:
                        info = ("empty", 0, 0, None)
                    elif n_contours == -1:
                        comps = getattr(glyph, "components", None)
                        if comps is not None:
                            try:
                                # 名前が読めない要素は欠落として
                                # 平坦化だけを証明不能にし、要素数
                                # 自体は数える。
                                names = tuple(
                                    c.glyphName
                                    if isinstance(
                                        getattr(c, "glyphName", None),
                                        str) else None
                                    for c in comps)
                            except Exception:
                                names = None
                            if names is not None:
                                info = ("composite", 0, 0, names)
        base_cache[name] = info
        return info

    # flat: name -> (points, contours, depth) | None (証明不能)。
    # 合計は 65,536 で頭打ちし、菱形複合の指数的膨張でも
    # 巨大整数を作らない。
    flat: dict = {}

    def flatten(root):
        if root in flat:
            return flat[root]
        kind, points, contours, comps = base(root)
        if kind != "composite":
            flat[root] = (points, contours, 0) \
                if kind in ("simple", "empty") else None
            return flat[root]
        # frame: [name, comps, 次index, points合計, contours合計,
        #         コンポーネント深さ最大]
        stack = [[root, comps, 0, 0, 0, 0]]
        path = {root}
        while stack:
            frame = stack[-1]
            name, fcomps, idx = frame[0], frame[1], frame[2]
            if idx >= len(fcomps):
                result = (frame[3], frame[4],
                          min(65536, frame[5] + 1))
                flat[name] = result
                stack.pop()
                path.discard(name)
                if stack:
                    parent = stack[-1]
                    parent[3] = min(65536, parent[3] + result[0])
                    parent[4] = min(65536, parent[4] + result[1])
                    parent[5] = max(parent[5], result[2])
                continue
            frame[2] = idx + 1
            comp = fcomps[idx]
            if comp in flat:
                sub = flat[comp]
            elif comp in path:
                sub = None          # 循環: 依存する全 frame が証明不能
            else:
                ckind, cpoints, ccontours, ccomps = base(comp)
                if ckind in ("simple", "empty"):
                    sub = (cpoints, ccontours, 0)
                    flat[comp] = sub
                elif ckind == "composite":
                    stack.append([comp, ccomps, 0, 0, 0, 0])
                    path.add(comp)
                    continue
                else:
                    sub = None
                    flat[comp] = None
            if sub is None:
                for f in stack:
                    flat[f[0]] = None
                return None
            frame[3] = min(65536, frame[3] + sub[0])
            frame[4] = min(65536, frame[4] + sub[1])
            frame[5] = max(frame[5], sub[2])
        return flat[root]

    req0 = req1 = req2 = req3 = req4 = req5 = 0
    overflow = None
    # compiler131 系統C (性能、結果不変): 6欄の更新・超過判定を
    # 展開し、base の保持命中は呼出なしで読む。超過欄の優先順と
    # stop_at_overflow 時の途中までの req は従来どおりである。
    # compiler133 系統C: 単純・空・不明の生グリフはその場で
    # 数える (情報の保持は従来どおり行い、後段の複合参照でも
    # 同じ情報を使う。保持済みの情報がある場合はそれを優先
    # する)。
    glyphs_get = glyphs.get if type(glyphs) is dict else None
    fields = _OUTLINE_MAXP_FIELDS
    # compiler133 系統C: グリフと保持情報の取得は zip+map で
    # 遅延化する (保持は反復時点の内容を読むため従来と同一)。
    if glyphs_get is not None and type(order) in (list, tuple):
        pairs = zip(order, map(glyphs_get, order),
                    map(base_cache.get, order))
    else:
        pairs = ((name, None, base_cache.get(name))
                 for name in order)
    for name, glyph, info in pairs:
        if info is None:
            glyph_dict = getattr(glyph, "__dict__", None) \
                if glyph is not None else None
            raw = glyph_dict.get("data") \
                if type(glyph_dict) is dict else None
            if type(raw) is bytes:
                if len(raw) < 10:
                    base_cache[name] = (
                        "empty" if not raw else "unknown",
                        0, 0, None)
                    continue    # 空・不明は数えない
                n_contours = (raw[0] << 8) | raw[1]
                if n_contours == 0:
                    base_cache[name] = ("empty", 0, 0, None)
                    continue
                if n_contours < 32768:
                    if 10 + 2 * n_contours > len(raw):
                        base_cache[name] = (
                            "unknown", 0, 0, None)
                        continue    # 切断形は不明として数えない
                    points = ((raw[8 + 2 * n_contours] << 8)
                              | raw[9 + 2 * n_contours]) + 1
                    base_cache[name] = (
                        "simple", points, n_contours, None)
                    if points > req0:
                        req0 = min(65536, points)
                    if overflow is None and points > 65535:
                        overflow = (name, fields[0])
                        if stop_at_overflow:
                            return (req0, req1, req2, req3,
                                    req4, req5), overflow
                    if n_contours > req1:
                        req1 = min(65536, n_contours)
                    if overflow is None and n_contours > 65535:
                        overflow = (name, fields[1])
                        if stop_at_overflow:
                            return (req0, req1, req2, req3,
                                    req4, req5), overflow
                    continue
            info = base(name)
        kind, points, contours, comps = info
        if kind == "simple":
            if points > req0:
                req0 = min(65536, points)
            if overflow is None and points > 65535:
                overflow = (name, fields[0])
                if stop_at_overflow:
                    return (req0, req1, req2, req3,
                            req4, req5), overflow
            if contours > req1:
                req1 = min(65536, contours)
            if overflow is None and contours > 65535:
                overflow = (name, fields[1])
                if stop_at_overflow:
                    return (req0, req1, req2, req3,
                            req4, req5), overflow
        elif kind == "composite":
            # compiler133 系統C: 構成先が単純・空・不明だけの
            # 複合は平坦化スタックを作らず直接数える (深さは
            # 1、合計の飽和・不明時の None は flatten と同一。
            # 複合の構成先を含む形は従来の flatten へ戻す)。
            if name in flat:
                result = flat[name]
            else:
                direct_points = direct_contours = 0
                result = None
                for comp in comps:
                    ckind, cpoints, ccontours, _ccomps = base(comp)
                    if ckind == "simple" or ckind == "empty":
                        direct_points = min(
                            65536, direct_points + cpoints)
                        direct_contours = min(
                            65536, direct_contours + ccontours)
                    elif ckind == "composite":
                        result = flatten(name)
                        break
                    else:
                        flat[name] = None
                        break
                else:
                    result = (direct_points, direct_contours, 1)
                    flat[name] = result
            value = result[0] if result else 0
            if value > req2:
                req2 = min(65536, value)
            if overflow is None and value > 65535:
                overflow = (name, fields[2])
                if stop_at_overflow:
                    return (req0, req1, req2, req3,
                            req4, req5), overflow
            value = result[1] if result else 0
            if value > req3:
                req3 = min(65536, value)
            if overflow is None and value > 65535:
                overflow = (name, fields[3])
                if stop_at_overflow:
                    return (req0, req1, req2, req3,
                            req4, req5), overflow
            value = len(comps)
            if value > req4:
                req4 = min(65536, value)
            if overflow is None and value > 65535:
                overflow = (name, fields[4])
                if stop_at_overflow:
                    return (req0, req1, req2, req3,
                            req4, req5), overflow
            value = result[2] if result else 0
            if value > req5:
                req5 = min(65536, value)
            if overflow is None and value > 65535:
                overflow = (name, fields[5])
                if stop_at_overflow:
                    return (req0, req1, req2, req3,
                            req4, req5), overflow
    return (req0, req1, req2, req3, req4, req5), overflow


def _outline_maxp_requirements(font: TTFont) -> tuple[int, ...]:
    """適用段の宣言修復用の実態要求量 (compiler56)。

    _outline_maxp_actual と同一定義で、各欄 65,535 で頭打ち
    にする。超過形は入口判定 (_check_outline_maxp_overflow、
    compiler86) が TH063 で止めるため、修復段へは通常到達
    しないが、頭打ち自体は防御として残す。
    """
    req, _overflow = _outline_maxp_actual(font)
    return tuple(min(65535, v) for v in req)


def _check_outline_maxp_overflow(font: TTFont) -> None:
    """輪郭・点数系 maxp 6欄の実態超過を TH063 で止める (compiler86)。

    maxPoints / maxContours / maxCompositePoints /
    maxCompositeContours / maxComponentElements /
    maxComponentDepth はいずれも uint16 欄であり、実態が
    65,535 を超える形 (例: 30,000点の単純グリフ3個を合成した
    展開後90,000点の複合グリフ、65,536点の単純グリフ) は
    出力 maxp へ実態を書けない。compiler85 で Standalone と
    Modify 生成系入口 (generate_payload /
    program_from_source) は TH063 となったが、直接 Payload
    経路 (open_input / plan_bases / make_plan / apply_modify /
    modify_file) は判定を通らず、適用段の実態修復
    (compiler56) が 65,535 で頭打ちにした maxp で受理・出力
    されていた。仕様5.2節はこの超過を TH063
    BinaryFieldOverflow と定めるため、既存コード TH063
    (新規診断なし) で全入口共通に止める。

    実態の数え方は実態修復・生成系判定と同一定義
    (_outline_maxp_actual。生 glyf のヘッダ・endPts 末尾・
    コンポーネント列だけから数え座標は展開しない。展開済み
    は endPts/coordinates・components。複合は飽和加算の
    メモ化 DAG 平坦化合計、深さは単純・空を0として複合で1を
    足す) で、ちょうど 65,535 は受理する。空グリフは0点
    0輪郭である。循環・欠落コンポーネント・切断形・var
    複合 (輪郭数-2以下) の平坦化は証明できないためその
    グリフ分を数えない (直接のコンポーネント個数だけは
    数える。残FAIL)。glyf 自体が無い形は必須テーブル検査
    (TH070) の範囲であり、ここでは止めない。実態が
    65,535 以下の正常入力では何もせず、生成バイトは不変
    である。
    """
    _req, overflow = _outline_maxp_actual(
        font, stop_at_overflow=True)
    if overflow is not None:
        name, field_name = overflow
        raise ModifyError(
            TH063,
            f"グリフ {name!r} の実態 {field_name} が "
            "uint16 上限 65535 を超える")


def _table_state(font: TTFont, tag: str):
    """(実体化済みテーブル|None, 生バイト列|None) を返す。

    生バイト列は lazy テーブルを展開せず reader から読む
    (_check_dsig_font と同方式)。hmtx は実体化すると再コンパイルで
    バイトが変わる書体がある (実測: システムフォント1,844件中
    DejaVuSansMono系4件で2バイト短縮) ため、宣言修復が不要な
    正常入力では hhea/hmtx を実体化しないための読み取り専用経路。
    """
    tables = getattr(font, "tables", {}) or {}
    if tables.get(tag) is not None:
        return tables[tag], None
    reader = getattr(font, "reader", None)
    entry = getattr(reader, "tables", {}).get(tag) \
        if reader is not None else None
    if entry is None:
        return None, None
    try:
        pos = reader.file.tell()
        try:
            reader.file.seek(entry.offset)
            raw = reader.file.read(entry.length)
        finally:
            reader.file.seek(pos)
    except Exception:
        return None, None
    return None, raw if len(raw) == entry.length else None


def _repair_metrics_count(font: TTFont) -> int:
    """numberOfHMetrics / numberOfVMetrics の構造不正修復
    (compiler62)。修復した宣言数を返す。

    hhea.numberOfHMetrics が 0・グリフ数超過・hmtx 生長不足の
    入力は、整列のみでは metrics の読めない出力のまま受理され
    (実測: numberOfHMetrics=0/99/3 (生長不足) の出力は
    fontTools で hmtx を読むと IndexError / TTLibError)、
    metrics 明示時は未捕捉の IndexError / TTLibError で落ちて
    いた。vhea.numberOfVMetrics / vmtx も同形である。
    compiler57 の hhea 4欄修復はこの宣言が証明できない形を
    数えず残FAILとしていたが、宣言自体が構造として読めない
    形は安全側でない既存受理である。

    メトリクステーブルの生長がちょうど
    4*cand + 2*(numGlyphs-cand) (1<=cand<=numGlyphs) の形では、
    生長と整合する宣言は cand のみであり一意に定まるため、
    宣言を cand へ修復する (実フォントでは生長はこの形に
    一致する。システムフォント1,845件で生長=厳密長が全件)。
    宣言が構造的に有効な形 (生長が余分な末尾バイトを持つ形
    を含む) は不変で、hhea/hmtx も実体化しない。宣言が
    不正で生長から一意に定まらない形 (切断・奇数長・過長) は
    構造として読めない入力として TH070 で止める (仕様5.7.1節
    の loca 切断・glyf 切断と同扱い)。メトリクスが実体化済み
    の形は保存時の再コンパイルが宣言を再計算するため触れない。

    compiler63: hhea/vhea 自体の長さが固定長36Bでない形
    (切断・過長) も同じく止める。実測 (是正前): チェックサム
    まで整合させた hhea 20B/35B/0B・vhea 20B/0B と、挿入で
    作った hhea/vhea 40B はそのまま受理・生成され、出力の
    当該テーブルは fontTools で読むと struct.error
    (unpack requires a buffer of 36 bytes) となった。欠けた
    欄 (ascender 等) や余分バイトの意味は生長から一意に
    定まらないため修復せず、構造として読めない入力として
    TH070 とする (新規診断コードなし)。実体化済みの
    hhea/vhea は保存時に36Bへ再コンパイルされるため触れず、
    生バイト列が読めない形 (reader 無し等) は証明できない
    ため残FAILとする。システムフォント1,845件で hhea は
    全件36B、vhea を持つ3件も全件36Bである。

    compiler64: 片方だけのメトリクステーブル対
    (hhea/hmtx・vhea/vmtx のどちらか一方のみ) も同じく
    止める。実測 (是正前): vmtx のみの入力は整列のみで
    受理・生成され、出力 vmtx は fontTools で読むと
    TTLibError (not enough 'vmtx' table data) となった
    (numberOfVMetrics の宣言元 vhea が無いため解釈できない)。
    vhea のみは垂直メトリクス欠落のまま受理され、宣言が
    指す vmtx が出力に無かった。hhea/hmtx の片方欠落は
    ファイル経路では必須テーブル検査 (TH070) で止まって
    いたが、open_input を経ない直接 TTFont では apply_modify
    を素通りしていた。欠けた側の内容 (宣言値・metrics) は
    残った側から一意に定まらないため修復せず、構造として
    読めない入力として TH070 とする (新規診断コードなし)。
    対の有無は実体化・生バイト列の可読性によらず証明できる
    ため、実体化済み・生バイト列が読めない形でも止める。
    システムフォント1,845件で片方だけの対は0件
    (hhea/hmtx は全件両方あり、vhea/vmtx は両方あり3件・
    両方なし1,842件) であり、正常入力は不変である。
    compiler65: 両方とも無い hhea/hmtx も同じく止める。
    実測 (是正前): ファイル経路では必須テーブル検査で TH070
    だったが、open_input を経ない直接 TTFont では
    apply_modify を素通りし、必須テーブル hhea/hmtx を
    欠いたままの出力が黙って生成された (出力に hmtx が
    無く metrics を読めない)。hhea/hmtx は必須テーブル
    (REQUIRED_TABLES) であり、欠けた宣言値・metrics は
    他のテーブルから一意に定まらないため修復せず、構造と
    して読めない入力として TH070 とする (新規診断コード
    なし)。対の有無は実体化・生バイト列の可読性によらず
    証明できる。両方とも無い vhea/vmtx は垂直メトリクス
    なしの正常形として不変であり、システムフォント
    1,845件で hhea/hmtx は全件両方あるため正常入力は
    不変である。他の必須テーブル (head/maxp/cmap/glyf/
    loca/post) の直接 TTFont 検証は compiler66 で
    _check_required_tables として全入口へ入れた
    (本関数の stub 単体では従来どおり hhea/hmtx 対のみ)。
    """
    # 両方とも無い hhea/hmtx は必須テーブル欠落として TH070
    # (compiler65。vhea/vmtx の両方なしは正常)。対の片方だけ
    # が存在する形も、宣言・metrics の解釈が定まらないため
    # TH070 (compiler64)。長さ・宣言の検査より先に判定する
    # (いずれも TH070)。判定本体は compiler101 で
    # _check_metrics_table_pairs へ共通化し、全入口で
    # _check_hhea_table の直後にも行う。
    _check_metrics_table_pairs(font)
    # 長さ検査はグリフ数に依存しない (対の有無は上で判定済み)。
    for head_tag in ("hhea", "vhea"):
        if head_tag not in font:
            continue
        _head, head_raw = _table_state(font, head_tag)
        if head_raw is not None and len(head_raw) != 36:
            raise ModifyError(
                TH070,
                f"{head_tag} テーブル長 {len(head_raw)}B が"
                "固定長36Bでなく構造として読めない")
    repaired = 0
    try:
        num_glyphs = len(font.getGlyphOrder())
    except Exception:
        return 0
    if num_glyphs <= 0:
        return 0
    for head_tag, metrics_tag, attr in (
            ("hhea", "hmtx", "numberOfHMetrics"),
            ("vhea", "vmtx", "numberOfVMetrics")):
        if head_tag not in font or metrics_tag not in font:
            continue
        head, head_raw = _table_state(font, head_tag)
        metrics, metrics_raw = _table_state(font, metrics_tag)
        if metrics is not None or metrics_raw is None:
            continue        # 実体化済みは保存時に再計算される
        if head is not None:
            declared = getattr(head, attr, None)
        elif head_raw is not None:
            # 長さ36Bは上の検査で保証される。
            declared = struct.unpack_from(">H", head_raw, 34)[0]
        else:
            continue        # 生バイト列が読めない形は残FAIL
        if not isinstance(declared, int):
            continue
        if 1 <= declared <= num_glyphs and len(metrics_raw) >= \
                4 * declared + 2 * (num_glyphs - declared):
            continue        # 構造的に有効 (末尾余分は保持)
        cand = len(metrics_raw) // 2 - num_glyphs \
            if len(metrics_raw) % 2 == 0 else None
        if cand is None or not 1 <= cand <= num_glyphs:
            raise ModifyError(
                TH070,
                f"{head_tag}.{attr}={declared} に対して "
                f"{metrics_tag} テーブル長 {len(metrics_raw)}B "
                f"(numGlyphs={num_glyphs}) が構造として読めない")
        if head is None:
            head = font[head_tag]
        setattr(head, attr, cand)
        repaired += 1
    return repaired


def _hmtx_metrics(font: TTFont, order: list):
    """グリフ順の (advance, lsb) 列。証明できなければ None。

    実体化済み hmtx は metrics 辞書、未実体化は生バイト列と
    hhea.numberOfHMetrics から読む (末尾グリフは最後の advance を
    共有し lsb のみを持つ)。numberOfHMetrics が 0・グリフ数超過・
    生バイト列不足の形は compiler62 で宣言修復または TH070 と
    なるため、ここに残るのは生バイト列が読めない形等の
    証明不能形のみで、
    その場合は数えず残FAILとする。
    """
    hmtx, raw = _table_state(font, "hmtx")
    if hmtx is not None:
        metrics = getattr(hmtx, "metrics", None)
        if not isinstance(metrics, dict) \
                or any(name not in metrics for name in order):
            return None
        try:
            return [(int(metrics[name][0]), int(metrics[name][1]))
                    for name in order]
        except Exception:
            return None
    if raw is None or not order:
        return None
    hhea, hhea_raw = _table_state(font, "hhea")
    if hhea is not None:
        num_h = getattr(hhea, "numberOfHMetrics", None)
    elif hhea_raw is not None and len(hhea_raw) >= 36:
        num_h = struct.unpack_from(">H", hhea_raw, 34)[0]
    else:
        return None
    if not isinstance(num_h, int) or not 1 <= num_h <= len(order):
        return None
    if len(raw) < 4 * num_h + 2 * (len(order) - num_h):
        return None
    out = [struct.unpack_from(">Hh", raw, 4 * i) for i in range(num_h)]
    last_advance = out[-1][0]
    pos = 4 * num_h
    for _ in range(len(order) - num_h):
        out.append((last_advance,
                    struct.unpack_from(">h", raw, pos)[0]))
        pos += 2
    return out


def _metrics_requirements(font: TTFont) -> tuple:
    """head バウンディングボックス・hhea 4欄の実態要求量 (compiler57)。

    (head_bbox|None, advanceWidthMax|None, minLeftSideBearing|None,
    minRightSideBearing|None, xMaxExtent|None) の順。仕様5.7.8節は
    「head のバウンディングボックス、hhea、OS/2 のメトリクス系
    フィールド: 輪郭・メトリクス不変のため保持する」と定めるが、
    宣言が実態を包含しない破損入力 (head 全0、advanceWidthMax=1、
    minLeftSideBearing/minRightSideBearing が実態最小値より大きい、
    xMaxExtent が実態最大値より小さい) でもそのまま保持・出力
    されていた (実測は test_compiler57_k05)。compiler56 の輪郭・
    点数系 maxp 修復と同形に、宣言を包含方向へだけ広げるための
    実態側である。広げる方向は head bbox の拡大・
    advanceWidthMax/xMaxExtent の引上げ・
    minLeftSideBearing/minRightSideBearing の引下げのみで、
    宣言が実態を包含する正常入力では何も変わらない。

    実態はグリフヘッダの bbox (生 glyf は先頭10バイト、展開済みは
    xMin 等の属性。出力でも recalcBBoxes=False でヘッダが保持
    されるため、宣言が包含すべきは保存されるヘッダである) と
    hmtx の advance/lsb から数え、座標は展開しない。輪郭数0
    グリフは fontTools hhea.recalc と同じく対象外とする。
    hhea.ascender/descender・OS/2 の sTypo*/usWin* は設計上の
    行メトリクスで bbox を包含しない書体が実在するため
    (システムフォント1,844件中 usWinAscent が yMax 未満468件・
    usWinDescent が -yMin 未満560件) 対象外とする。切断した
    グリフヘッダ (1〜9バイト)・bbox 属性の無い展開済みグリフ・
    証明できない hmtx (生バイト列が読めない形等。
    numberOfHMetrics 不正自体は compiler62 で修復または TH070、
    hhea 長不正は compiler63 で TH070) は数えず残FAILと
    する。minRightSideBearing/xMaxExtent の実態が int16 範囲外の
    形は欄へ書けないため頭打ちとし超過分は残る。
    """
    if "glyf" not in font:
        return (None, None, None, None, None)
    order = font.getGlyphOrder()
    glyphs = font["glyf"].glyphs
    metrics = _hmtx_metrics(font, order)
    bbox = None
    min_lsb = min_rsb = x_extent = None
    for i, name in enumerate(order):
        glyph = glyphs.get(name)
        if glyph is None:
            continue
        raw = glyph.__dict__.get("data")
        if raw is not None:
            if len(raw) < 10:
                continue        # 空グリフ・切断ヘッダは数えない
            n_contours, x_min, y_min, x_max, y_max = \
                struct.unpack_from(">hhhhh", raw, 0)
        else:
            n_contours = getattr(glyph, "numberOfContours", 0)
            x_min = getattr(glyph, "xMin", None)
            y_min = getattr(glyph, "yMin", None)
            x_max = getattr(glyph, "xMax", None)
            y_max = getattr(glyph, "yMax", None)
            if None in (x_min, y_min, x_max, y_max):
                continue
        if n_contours == 0:
            continue
        if bbox is None:
            bbox = [x_min, y_min, x_max, y_max]
        else:
            bbox[0] = min(bbox[0], x_min)
            bbox[1] = min(bbox[1], y_min)
            bbox[2] = max(bbox[2], x_max)
            bbox[3] = max(bbox[3], y_max)
        if metrics is not None:
            advance, lsb = metrics[i]
            width = x_max - x_min
            rsb = advance - lsb - width
            extent = lsb + width
            min_lsb = lsb if min_lsb is None else min(min_lsb, lsb)
            min_rsb = rsb if min_rsb is None else min(min_rsb, rsb)
            x_extent = extent if x_extent is None \
                else max(x_extent, extent)
    advance_max = max((adv for adv, _lsb in metrics), default=None) \
        if metrics is not None else None
    return (tuple(bbox) if bbox is not None else None,
            advance_max, min_lsb, min_rsb, x_extent)


def _hhea_declared(font: TTFont):
    """hhea 4欄の現在値。実体化せずに読めなければ None。"""
    hhea, raw = _table_state(font, "hhea")
    if hhea is not None:
        try:
            return (int(hhea.advanceWidthMax),
                    int(hhea.minLeftSideBearing),
                    int(hhea.minRightSideBearing),
                    int(hhea.xMaxExtent))
        except Exception:
            return None
    if raw is not None and len(raw) >= 18:
        return struct.unpack_from(">Hhhh", raw, 10)
    return None


def _tight_simple_bbox(glyph):
    """単純グリフの曲線タイト bbox (Fraction 4つ組) か None。

    オンカーブ点・暗黙中点と2次ベジェ極値だけから数える。
    オフカーブ制御点そのものは曲線上の点ではないため含めない
    (制御点 bbox まで広げると、タイト bbox を宣言する正常書体
    ―実測 Sazanami Gothic の3,297グリフ― のヘッダを軒並み
    広げてしまう)。座標が整数でない・endPts/flags が座標数と
    合わない形は証明できないため None を返す。
    """
    coords = getattr(glyph, "coordinates", None)
    flags = getattr(glyph, "flags", None)
    ends = getattr(glyph, "endPtsOfContours", None)
    if coords is None or flags is None or not ends:
        return None
    try:
        n = len(coords)
        if len(flags) < n or ends[-1] != n - 1 or ends[0] < 0 \
                or any(ends[i] >= ends[i + 1]
                       for i in range(len(ends) - 1)):
            return None
        raw_a = getattr(coords, "_a", None)
        if raw_a is not None and len(raw_a) == 2 * n:
            xs = raw_a[0::2]
            ys = raw_a[1::2]
        else:
            xs = [c[0] for c in coords]
            ys = [c[1] for c in coords]
    except Exception:
        return None
    # オンカーブ側 bbox は2倍整数で追い、極値候補だけ Fraction。
    # CJK 全量でも支配項にしないため、点列は作らず直接走査する。
    inf = 1 << 62
    mnx2 = mny2 = inf
    mxx2 = mxy2 = -inf
    mnx = mny = mxx = mxy = None    # 極値由来の Fraction 候補

    def quad(curx, cury, ctrlx, ctrly, x2, y2):
        # 極値 (a*c - b*b) / (2*(a - 2b + c)) (2倍座標)。
        # 制御点が現在の実態を超える場合だけ厳密計算する
        # (極値は制御点と端点の間にあるため、それ以外は
        # 現在の最小/最大を更新し得ない)。
        nonlocal mnx, mny, mxx, mxy
        if ctrlx < curx and ctrlx < x2:
            if ctrlx < mnx2 and (mnx is None or ctrlx < 2 * mnx):
                v = Fraction(curx * x2 - ctrlx * ctrlx,
                             2 * (curx - 2 * ctrlx + x2))
                if mnx is None or v < mnx:
                    mnx = v
        elif ctrlx > curx and ctrlx > x2:
            if ctrlx > mxx2 and (mxx is None or ctrlx > 2 * mxx):
                v = Fraction(curx * x2 - ctrlx * ctrlx,
                             2 * (curx - 2 * ctrlx + x2))
                if mxx is None or v > mxx:
                    mxx = v
        if ctrly < cury and ctrly < y2:
            if ctrly < mny2 and (mny is None or ctrly < 2 * mny):
                v = Fraction(cury * y2 - ctrly * ctrly,
                             2 * (cury - 2 * ctrly + y2))
                if mny is None or v < mny:
                    mny = v
        elif ctrly > cury and ctrly > y2:
            if ctrly > mxy2 and (mxy is None or ctrly > 2 * mxy):
                v = Fraction(cury * y2 - ctrly * ctrly,
                             2 * (cury - 2 * ctrly + y2))
                if mxy is None or v > mxy:
                    mxy = v

    start = 0
    for end in ends:
        if flags[start] & 1:
            close = start
            seq = range(start + 1, end + 1)
        elif flags[end] & 1:
            close = end
            seq = range(start, end)
        else:
            close = -1      # 暗黙中点で閉じる
            seq = range(start, end + 1)
        if close >= 0:
            xf, yf = xs[close], ys[close]
            curx, cury = int(xf) * 2, int(yf) * 2
            if curx != xf * 2 or cury != yf * 2:
                return None
        else:
            xf, yf = xs[start], ys[start]
            xl, yl = xs[end], ys[end]
            curx, cury = int(xf) + int(xl), int(yf) + int(yl)
            if curx != xf + xl or cury != yf + yl:
                return None
        startx, starty = curx, cury
        if curx < mnx2:
            mnx2 = curx
        if cury < mny2:
            mny2 = cury
        if curx > mxx2:
            mxx2 = curx
        if cury > mxy2:
            mxy2 = cury
        ctrlx = None
        ctrly = 0
        for i in seq:
            xf, yf = xs[i], ys[i]
            x2, y2 = int(xf) * 2, int(yf) * 2
            if x2 != xf * 2 or y2 != yf * 2:
                return None
            if flags[i] & 1:
                if ctrlx is not None:
                    quad(curx, cury, ctrlx, ctrly, x2, y2)
                    ctrlx = None
                if x2 < mnx2:
                    mnx2 = x2
                if y2 < mny2:
                    mny2 = y2
                if x2 > mxx2:
                    mxx2 = x2
                if y2 > mxy2:
                    mxy2 = y2
                curx, cury = x2, y2
            elif ctrlx is None:
                ctrlx, ctrly = x2, y2
            else:
                midx = (ctrlx + x2) // 2
                midy = (ctrly + y2) // 2
                quad(curx, cury, ctrlx, ctrly, midx, midy)
                if midx < mnx2:
                    mnx2 = midx
                if midy < mny2:
                    mny2 = midy
                if midx > mxx2:
                    mxx2 = midx
                if midy > mxy2:
                    mxy2 = midy
                curx, cury = midx, midy
                ctrlx, ctrly = x2, y2
        if ctrlx is not None:
            quad(curx, cury, ctrlx, ctrly, startx, starty)
        start = end + 1
    if mnx2 == inf:
        return None
    lo_x = Fraction(mnx2, 2)
    lo_y = Fraction(mny2, 2)
    hi_x = Fraction(mxx2, 2)
    hi_y = Fraction(mxy2, 2)
    if mnx is not None and mnx < lo_x:
        lo_x = mnx
    if mny is not None and mny < lo_y:
        lo_y = mny
    if mxx is not None and mxx > hi_x:
        hi_x = mxx
    if mxy is not None and mxy > hi_y:
        hi_y = mxy
    return (lo_x, lo_y, hi_x, hi_y)


def _tight_bbox_points(points, flags, ends):
    """平坦化した点列の曲線タイト bbox (Fraction 4つ組) か None。

    compiler59: アンカー点指定・2x2 変換の複合は、コンポーネント
    のタイト bbox の変換では実態を数えられない (回転・剪断では
    bbox の隅の変換は過大で、タイト宣言の正常書体を広げてしまう。
    アンカーはオフセット自体が点座標で決まる)。平坦化した
    オン/オフカーブ点列から _tight_simple_bbox と同じ定義
    (オンカーブ点・暗黙中点・2次ベジェ極値、制御点そのものは
    含めない) で数える。points は (Fraction, Fraction) の列。
    """
    n = len(points)
    if not n or not ends or len(flags) < n or ends[-1] != n - 1 \
            or ends[0] < 0 or any(ends[i] >= ends[i + 1]
                                  for i in range(len(ends) - 1)):
        return None
    lo = [None, None]
    hi = [None, None]

    def include(p):
        for axis in (0, 1):
            v = p[axis]
            if lo[axis] is None or v < lo[axis]:
                lo[axis] = v
            if hi[axis] is None or v > hi[axis]:
                hi[axis] = v

    def quad(p0, pc, p1):
        for axis in (0, 1):
            a, b, c = p0[axis], pc[axis], p1[axis]
            if b < min(a, c) or b > max(a, c):
                v = (a * c - b * b) / (a - 2 * b + c)
                if v < lo[axis]:
                    lo[axis] = v
                if v > hi[axis]:
                    hi[axis] = v

    start = 0
    for end in ends:
        if flags[start] & 1:
            close = start
            seq = range(start + 1, end + 1)
        elif flags[end] & 1:
            close = end
            seq = range(start, end)
        else:
            close = -1      # 暗黙中点で閉じる
            seq = range(start, end + 1)
        if close >= 0:
            cur = points[close]
        else:
            cur = ((points[start][0] + points[end][0]) / 2,
                   (points[start][1] + points[end][1]) / 2)
        first = cur
        include(cur)
        ctrl = None
        for i in seq:
            p = points[i]
            if flags[i] & 1:
                if ctrl is not None:
                    quad(cur, ctrl, p)
                    ctrl = None
                include(p)
                cur = p
            elif ctrl is None:
                ctrl = p
            else:
                mid = ((ctrl[0] + p[0]) / 2, (ctrl[1] + p[1]) / 2)
                quad(cur, ctrl, mid)
                include(mid)
                cur = mid
                ctrl = p
        if ctrl is not None:
            quad(cur, ctrl, first)
        start = end + 1
    if lo[0] is None:
        return None
    return (lo[0], lo[1], hi[0], hi[1])


def _repair_glyph_header_bboxes(font: TTFont) -> int:
    """グリフヘッダ bbox が座標実態より小さい破損入力の修復
    (compiler58、compiler59 でアンカー・2x2 へ拡大)。
    修復したグリフ数を返す。

    compiler57 は head/hhea 宣言をグリフヘッダ bbox 基準で
    広げたが、ヘッダ自体が座標より小さい形 (実測: 座標
    (100,0,900,1400) にヘッダ (400,400,600,1000) の単純・
    複合グリフが整列のみで受理・生成され、出力ヘッダも
    破損したままだった) は残っていた。ヘッダを信じて
    クリップ・確保する消費者では輪郭が欠け得る。

    実態は曲線タイト bbox (_tight_simple_bbox) で数え、
    複合はコンポーネントのタイト bbox をオフセット・軸平行
    スケールで変換して合成する。compiler59 で、アンカー点
    指定・2x2 変換 (回転・剪断) を直接含む複合は点列を
    平坦化して _tight_bbox_points で数えるようにした
    (実測: 2x2 回転で実態 (-700,50,0,450) の複合も、
    アンカーで合成実態 (100,0,900,1400) の複合も、ヘッダ
    (400,400,600,1000) のまま受理・生成されていた)。
    平坦化は fontTools getCoordinates と同じ解釈を取る
    (アンカーは変換後に firstPt と secondPt の差だけ移動、
    2x2 の行列は x' = x*t00 + y*t10、y' = x*t01 + y*t11)。
    先行点の無いアンカー・範囲外の点番号 (ファントム点
    含む)・循環・欠落・var 複合・切断形・平坦化点数が
    上限を超える形は証明できないためそのグリフ分を数えず
    残FAILとする (空コンポーネントは無視)。
    スケール時のオフセットは SCALED_COMPONENT_OFFSET
    (0x0800) ならスケール後、UNSCALED (0x1000)・無指定
    ならスケール前として fontTools getCoordinates と同じ
    解釈を取る (両指定は証明不能)。

    広げるのはタイト実態がヘッダを1以上超える辺だけとし、
    floor/ceil まで広げる。タイト bbox の整数丸め (内向き
    丸めを含む) では差は1未満に収まるため (実測 Sazanami
    Gothic 最大0.843、DejaVuSans/Mono・Liberation・Noto
    は差0以下)、丸めの範囲の正常書体はバイト不変である。
    制御点 bbox まで広げることはしない (タイト宣言の正常
    書体を広げてしまうため)。実態が int16 範囲外の形は
    頭打ちとし超過分は残る。診断・誤拒否の追加は無い。

    apply_modify の maxSize 走査で全グリフ展開済みの時点で
    呼ぶ前提だが、生データのままのグリフは輪郭数0以外を
    展開して読む (輪郭数0は埋め込み命令保持を壊さないため
    展開せず対象外とする)。
    """
    if "glyf" not in font:
        return 0
    order = font.getGlyphOrder()
    glyf = font["glyf"]
    glyphs = glyf.glyphs
    empty = object()
    memo: dict = {}

    def expanded(name):
        glyph = glyphs.get(name)
        if glyph is None:
            return None
        if getattr(glyph, "numberOfContours", None) is None:
            raw = glyph.__dict__.get("data")
            if raw is None or len(raw) < 10:
                return None
            if struct.unpack_from(">h", raw, 0)[0] == 0:
                return glyph    # 輪郭数0は展開しない (対象外)
            try:
                glyph = _expand_glyph(glyf, name)
            except Exception:
                return None
        return glyph

    kinds: dict = {}

    def classify(name):
        """(種別, glyph)。種別は simple/composite/empty/unknown。"""
        if name in kinds:
            return kinds[name]
        glyph = expanded(name)
        if glyph is None:
            result = ("unknown", None)
        else:
            n = getattr(glyph, "numberOfContours", None)
            if n is None:
                result = ("unknown", None)
            elif n > 0:
                result = ("simple", glyph)
            elif n == 0:
                result = ("empty", glyph)
            elif n == -1 and getattr(glyph, "components",
                                     None) is not None:
                result = ("composite", glyph)
            else:
                result = ("unknown", glyph)  # var 複合 (-2 以下) 等
        kinds[name] = result
        return result

    # compiler59: アンカー・2x2 を直接含む複合だけ点列を
    # 平坦化する。通常の複合は従来どおり bbox 合成のみで、
    # 平坦化の費用を全グリフへ持ち込まない。平坦化結果は
    # グリフ単位でメモ化し、点数上限を超える形 (DAG の指数
    # 展開等) は証明不能として数えない。
    flat_memo: dict = {}
    flat_cap = 262144

    def direct_complex(glyph):
        """直接のアンカー・2x2 コンポーネントを含むか。"""
        for comp in glyph.components:
            if hasattr(comp, "firstPt"):
                return True
            transform = getattr(comp, "transform", None)
            if transform is not None:
                try:
                    if transform[0][1] or transform[1][0]:
                        return True
                except Exception:
                    return True     # 壊れた行列は平坦化側で落とす
        return False

    def flatten(name, path):
        """(points, flags, ends) | None。points は Fraction 対。"""
        if name in flat_memo:
            return flat_memo[name]
        kind, glyph = classify(name)
        result = None
        if kind == "empty":
            result = ([], [], [])
        elif kind == "simple":
            try:
                coords = glyph.coordinates
                flags = glyph.flags
                ends = list(glyph.endPtsOfContours)
                points = []
                for x, y in coords:
                    if int(x) != x or int(y) != y:
                        raise ValueError
                    points.append((Fraction(int(x)), Fraction(int(y))))
                if len(flags) < len(points) or not ends \
                        or ends[-1] != len(points) - 1:
                    raise ValueError
                result = (points, list(flags), ends)
            except Exception:
                result = None
        elif kind == "composite":
            points, flags, ends = [], [], []
            path.add(name)
            try:
                for comp in glyph.components:
                    comp_name = getattr(comp, "glyphName", None)
                    if comp_name is None or comp_name in path:
                        raise ValueError    # 欠落・循環
                    sub = flatten(comp_name, path)
                    if sub is None:
                        raise ValueError
                    sub_points, sub_flags, sub_ends = sub
                    transform = getattr(comp, "transform", None)
                    matrix = None
                    if transform is not None:
                        (t00, t01), (t10, t11) = transform
                        matrix = (Fraction(t00), Fraction(t01),
                                  Fraction(t10), Fraction(t11))

                    def apply(p, matrix=matrix):
                        if matrix is None:
                            return p
                        return (p[0] * matrix[0] + p[1] * matrix[2],
                                p[0] * matrix[1] + p[1] * matrix[3])

                    if hasattr(comp, "firstPt"):
                        first = comp.firstPt
                        second = getattr(comp, "secondPt", None)
                        if not isinstance(first, int) \
                                or isinstance(first, bool) \
                                or not isinstance(second, int) \
                                or isinstance(second, bool) \
                                or not 0 <= first < len(points) \
                                or not 0 <= second < len(sub_points):
                            raise ValueError
                        moved = [apply(p) for p in sub_points]
                        dx = points[first][0] - moved[second][0]
                        dy = points[first][1] - moved[second][1]
                        moved = [(x + dx, y + dy) for x, y in moved]
                    else:
                        ox, oy = comp.x, comp.y
                        if int(ox) != ox or int(oy) != oy:
                            raise ValueError
                        ox, oy = Fraction(int(ox)), Fraction(int(oy))
                        comp_flags = getattr(comp, "flags", 0)
                        if matrix is not None and comp_flags & 0x0800 \
                                and comp_flags & 0x1000:
                            raise ValueError
                        if matrix is not None and comp_flags & 0x0800:
                            moved = [apply((x + ox, y + oy))
                                     for x, y in sub_points]
                        else:
                            moved = [(x + ox, y + oy)
                                     for x, y in
                                     (apply(p) for p in sub_points)]
                    if len(points) + len(moved) > flat_cap:
                        raise ValueError
                    offset = len(points)
                    ends.extend(e + offset for e in sub_ends)
                    points.extend(moved)
                    flags.extend(sub_flags)
                result = (points, flags, ends)
            except RecursionError:
                path.discard(name)
                raise
            except Exception:
                result = None
            path.discard(name)
        flat_memo[name] = result
        return result

    def complex_tight(name):
        """アンカー・2x2 複合のタイト bbox | empty | None。"""
        try:
            flat = flatten(name, set())
        except RecursionError:
            return None
        if flat is None:
            return None
        points, flags, ends = flat
        if not points:
            return empty
        return _tight_bbox_points(points, flags, ends)

    def component_box(comp, sub):
        """コンポーネント変換後のタイト bbox。証明不能は None。"""
        if sub is empty:
            return empty
        if sub is None:
            return None
        if hasattr(comp, "firstPt"):
            return None             # アンカー点指定
        try:
            ox, oy = comp.x, comp.y
            if int(ox) != ox or int(oy) != oy:
                return None
            ox, oy = int(ox), int(oy)
            transform = getattr(comp, "transform", None)
            if transform is None:
                return (sub[0] + ox, sub[1] + oy,
                        sub[2] + ox, sub[3] + oy)
            else:
                (sx, s01), (s10, sy) = transform
                if s01 or s10:
                    return None     # 2x2 変換 (回転・剪断)
                sx, sy = Fraction(sx), Fraction(sy)
                flags = getattr(comp, "flags", 0)
                if flags & 0x0800 and flags & 0x1000:
                    return None
                scaled = bool(flags & 0x0800)
        except Exception:
            return None
        if scaled:
            xs = (sx * (sub[0] + ox), sx * (sub[2] + ox))
            ys = (sy * (sub[1] + oy), sy * (sub[3] + oy))
        else:
            xs = (sx * sub[0] + ox, sx * sub[2] + ox)
            ys = (sy * sub[1] + oy, sy * sub[3] + oy)
        return (min(xs), min(ys), max(xs), max(ys))

    def resolve(root):
        """タイト bbox | empty | None (証明不能)。"""
        if root in memo:
            return memo[root]
        kind, glyph = classify(root)
        if kind == "simple":
            memo[root] = _tight_simple_bbox(glyph)
            return memo[root]
        if kind == "empty":
            memo[root] = empty
            return empty
        if kind != "composite":
            memo[root] = None
            return None
        if direct_complex(glyph):
            memo[root] = complex_tight(root)
            return memo[root]
        # frame: [name, components, 次index, boxes, 親からの comp]
        stack = [[root, list(glyph.components), 0, [], None]]
        path = {root}
        while stack:
            frame = stack[-1]
            name, comps, idx = frame[0], frame[1], frame[2]
            if idx >= len(comps):
                boxes = frame[3]
                if not boxes:
                    result = empty
                else:
                    result = list(boxes[0])
                    for b in boxes[1:]:
                        if b[0] < result[0]:
                            result[0] = b[0]
                        if b[1] < result[1]:
                            result[1] = b[1]
                        if b[2] > result[2]:
                            result[2] = b[2]
                        if b[3] > result[3]:
                            result[3] = b[3]
                    result = tuple(result)
                memo[name] = result
                via = frame[4]
                stack.pop()
                path.discard(name)
                if via is not None:
                    box = component_box(via, result)
                    if box is None:
                        for f in stack:
                            memo[f[0]] = None
                        return None
                    if box is not empty:
                        stack[-1][3].append(box)
                continue
            frame[2] = idx + 1
            comp = comps[idx]
            comp_name = getattr(comp, "glyphName", None)
            if comp_name is None or comp_name in path:
                for f in stack:
                    memo[f[0]] = None
                return None         # 欠落・循環
            if comp_name in memo:
                box = component_box(comp, memo[comp_name])
                if box is None:
                    for f in stack:
                        memo[f[0]] = None
                    return None
                if box is not empty:
                    frame[3].append(box)
                continue
            ckind, cglyph = classify(comp_name)
            if ckind == "simple":
                memo[comp_name] = _tight_simple_bbox(cglyph)
            elif ckind == "empty":
                memo[comp_name] = empty
            elif ckind == "composite" and direct_complex(cglyph):
                memo[comp_name] = complex_tight(comp_name)
            elif ckind == "composite":
                stack.append([comp_name, list(cglyph.components),
                              0, [], comp])
                path.add(comp_name)
                continue
            else:
                memo[comp_name] = None
            box = component_box(comp, memo[comp_name])
            if box is None:
                for f in stack:
                    memo[f[0]] = None
                return None
            if box is not empty:
                frame[3].append(box)
        return memo[root]

    # 複合から参照される単純グリフは親の実態計算に正確な
    # タイト bbox が要る。参照されない単純グリフは、ヘッダが
    # 制御点 bbox を包含すればタイト実態も包含するため
    # 詳細計算を省く (CJK 全量で支配項にしない)。
    referenced = set()
    # compiler132 系統C: 分類結果を順序と対で保持し、後段の
    # classify 再呼出 (辞書引き) を省く。
    classified = []
    for name in order:
        kind, glyph = classify(name)
        classified.append((kind, glyph))
        if kind == "composite":
            referenced.update(
                getattr(c, "glyphName", None) for c in glyph.components)

    repaired = 0
    for name, (kind, glyph) in zip(order, classified):
        if kind not in ("simple", "composite"):
            continue
        try:
            header = [glyph.xMin, glyph.yMin, glyph.xMax, glyph.yMax]
        except AttributeError:
            continue
        if not (type(header[0]) is int and type(header[1]) is int
                and type(header[2]) is int
                and type(header[3]) is int) \
                and any(int(v) != v for v in header):
            continue
        if kind == "simple" and name not in referenced:
            coords = getattr(glyph, "coordinates", None)
            raw_a = getattr(coords, "_a", None)
            if raw_a is not None and len(raw_a) >= 2:
                # compiler132: x/y スライスは各1回だけ作る。
                xs = raw_a[0::2]
                ys = raw_a[1::2]
                if header[0] <= min(xs) \
                        and header[1] <= min(ys) \
                        and header[2] >= max(xs) \
                        and header[3] >= max(ys):
                    continue
        tight = resolve(name)
        if tight is None or tight is empty:
            continue
        widened = list(header)
        if header[0] - tight[0] >= 1:
            widened[0] = max(-32768, math.floor(tight[0]))
        if header[1] - tight[1] >= 1:
            widened[1] = max(-32768, math.floor(tight[1]))
        if tight[2] - header[2] >= 1:
            widened[2] = min(32767, math.ceil(tight[2]))
        if tight[3] - header[3] >= 1:
            widened[3] = min(32767, math.ceil(tight[3]))
        if widened != header:
            (glyph.xMin, glyph.yMin,
             glyph.xMax, glyph.yMax) = widened
            repaired += 1
    return repaired


# --- 定数畳み込み (compiler52/53 共用) --------------------------------------
#
# compiler53: 定数スタック模擬が2箇所 (保持 FDEF ID 証明
# _scan_fdef_ids と保持コード定数資源走査 _scan_constant_resources)
# にあり、畳み込み範囲が食い違っていた (資源走査は ADD/SUB/MAX/MIN・
# ABS/NEG のみで、exact MUL/DIV・FLOOR/CEILING・比較/論理・NOT 由来の
# Storage/CVT 添字・Zone 0 点番号・SZP/SLOOP/SRP 値・IDEF opcode を
# 証明できず宣言不足のまま素通しした。実測は test_compiler53_k05)。
# 規則の乖離自体が根本原因のため、畳み込みをここへ一本化し両走査で
# 共用する。MUL/DIV は 26.6 固定小数で数学的に exact な場合だけ畳み
# (compiler30 の規則と同一)、ADD/SUB の int32 溢れ・CEILING 溢れ域は
# 未知化する。ODD/EVEN・ROUND/NROUND は丸め状態・エンジン補償に
# 依存するため畳まない。

_BINARY_FOLD_OPS = frozenset(
    (0x50, 0x51, 0x52, 0x53, 0x54, 0x55, 0x5A, 0x5B,
     0x60, 0x61, 0x62, 0x63, 0x8B, 0x8C))
_UNARY_FOLD_OPS = frozenset((0x5C, 0x64, 0x65, 0x66, 0x67))


def _fold_binary(op: int, c: int | None, a: int | None) -> int | None:
    """二項演算の定数畳み込み。c が深い側、a が頂上。証明できなければ
    None (未知)。_BINARY_FOLD_OPS 以外では呼ばない。"""
    if a is None or c is None:
        return None
    if op == 0x63:                              # MUL: (c * a) / 64
        prod = c * a
        if prod % 64 == 0 and abs(prod) <= 2**31 - 1:
            return prod // 64
        return None
    if op == 0x62:                              # DIV: (c * 64) / a
        if a and (c * 64) % a == 0 and abs(c * 64) <= 2**31 - 1:
            return (c * 64) // a
        return None
    if op in (0x60, 0x61):                      # ADD / SUB
        value = c + a if op == 0x60 else c - a
        return value if -2**31 <= value < 2**31 else None
    return {0x50: int(c < a), 0x51: int(c <= a),   # LT/LEQ/GT/GEQ
            0x52: int(c > a), 0x53: int(c >= a),
            0x54: int(c == a), 0x55: int(c != a),  # EQ/NEQ
            0x5A: int(bool(c) and bool(a)),       # AND
            0x5B: int(bool(c) or bool(a)),        # OR
            0x8B: max(c, a), 0x8C: min(c, a)}[op]  # MAX/MIN


def _fold_unary(op: int, a: int | None) -> int | None:
    """単項演算の定数畳み込み。証明できなければ None。
    _UNARY_FOLD_OPS 以外では呼ばない。"""
    if a is None:
        return None
    if op == 0x5C:                              # NOT
        return int(not a)
    if op in (0x64, 0x65):                      # ABS / NEG
        return None if a == -2**31 else (abs(a) if op == 0x64 else -a)
    if op == 0x66:                              # FLOOR (26.6)
        return (a >> 6) << 6
    ceil = -((-a >> 6) << 6)                    # CEILING (26.6)
    return ceil if ceil <= 2**31 - 1 else None


# --- 証明区間 (compiler54) --------------------------------------------------
#
# compiler54: 保持コードの2走査 (_scan_fdef_ids と
# _scan_constant_resources) は定数 exact のみを追跡していたため、
# 上界だけ証明できる添字・点番号 (両枝不一致の合流 100/99、
# ODD/EVEN 結果 [0,1]、MIN(MPPEM,100)、MIN(ROUND[..],100) の
# クランプ、非 exact MUL/DIV の商範囲) や、単点へ潰れる区間
# (MAX(MIN(MPPEM,100),100) 等の SZP/SLOOP/SRP/IDEF opcode/
# FDEF ID/デルタ個数) が要求量・確定値へ反映されず、宣言不足・
# 割当ベース衝突・全面停止のまま受理されていた (実測は
# test_compiler54_k05)。生成側 asm/raw 解析は compiler41-45 で
# 証明区間 [lo, hi] (端が None は未証明) を持ち、保持側だけが
# exact のみだった規則乖離が根本原因である。本弾は両走査の
# スタック要素を区間とし (exact は単点区間)、資源要求量は
# 証明済み上界 hi で数え、ID/opcode/個数等の確定が要る箇所は
# 単点区間だけを確定とする。区間規則は生成側と同一
# (storage_plan._ml_interval_fixed の複写。modify_proto は
# storage_plan へ依存しないため複写し、一致は
# test_compiler54_k05 が照合する。ABS/NEG の -2^31 単点だけは
# _fold_unary に合わせて複写元より厳しく未証明とする)。
# ODD/EVEN は [0,1]、列内 setter で証明できた平坦丸めモード
# 下で同点でなければ単点。ROUND/NROUND 自体はエンジン補償が
# 固定されないため未証明のままで、クランプで上界が証明できる
# 場合だけ要求量へ入る。MPPEM の下界 0 (仕様7.3.4節1項) は
# 呼出側が与え、MPS/GETINFO/GC/MD/RS/RCVT は未証明のまま。
# 入口スタック・入口状態は仮定しない。

_UNKNOWN_IV = (None, None)
# 区間を更新する単項演算 (ODD/EVEN を含む)。ROUND/NROUND
# (0x68..0x6F) は結果未証明として別に扱う。
_UNARY_INTERVAL_OPS = _UNARY_FOLD_OPS | frozenset((0x56, 0x57))


def _iv_exact(iv) -> int | None:
    """単点区間の正確値。単点でなければ None。"""
    lo, hi = iv
    return lo if lo is not None and lo == hi else None


def _iv_union(a, b):
    """分岐合流の区間和集合。未証明端は未証明のまま。"""
    lo = min(a[0], b[0]) if a[0] is not None and b[0] is not None \
        else None
    hi = max(a[1], b[1]) if a[1] is not None and b[1] is not None \
        else None
    return (lo, hi)


def _cond_possible(iv):
    """条件区間の真偽可能性 (can_true, can_false) (compiler55)。
    単点0だけが真を排除し、0を含み得る区間だけが偽を許す。"""
    lo, hi = iv
    can_true = not (lo == 0 and hi == 0)
    can_false = (lo is None or lo <= 0) and (hi is None or hi >= 0)
    return can_true, can_false


def _wrap32(v):
    return ((v + 2 ** 31) % 2 ** 32) - 2 ** 31


# tsc._ROUND_MODES / tsc._round_value の複写 (compiler31)。
_ROUND_MODES = {0x18: 'RTG', 0x19: 'RTHG', 0x3D: 'RTDG',
                   0x7C: 'RUTG', 0x7D: 'RDTG', 0x7A: 'ROFF'}


def _round_value(mode, v):
    """tsc._round_value の複写: 平坦な丸めモードでの丸め値、
    モード未知・同点 (tie) では None。"""
    if mode == 'RTG':
        if v % 64 == 32: return None
        r = ((v + 32) // 64) * 64
    elif mode == 'RTHG':
        if v % 64 == 0: return None
        r = (v // 64) * 64 + 32
    elif mode == 'RTDG':
        if v % 32 == 16: return None
        r = ((v + 16) // 32) * 32
    elif mode == 'RUTG':
        r = -((-v) // 64) * 64
    elif mode == 'RDTG':
        r = (v // 64) * 64
    elif mode == 'ROFF':
        r = v
    else:
        return None
    return _wrap32(r)


def _interval_fixed(b, x, y=None, round_mode=None):
    """Proven interval (lo, hi) of one raw result
    (compiler42; either end may be None = unproven).

    x is the operand interval (lo, hi); for a binary op
    y is the top-of-stack operand and x the one below
    it.  This extends the compiler41 upper-bound stack
    with lower bounds, so a value clamped on both sides
    (MAX(MIN(v, 5), 0) and the like) keeps a proven
    interval through ABS/NEG/ADD/SUB/MUL/DIV, and an
    interval that collapses to one point
    (MAX(MIN(v, 2), 2), MUL by 0, AND with 0, a
    comparison the intervals decide, ...) proves the
    exact value even though the operand is dynamic --
    including a ROUND/NROUND or SROUND-ODD result
    clamped to a single point, whose own value stays
    unproven.  Only rules that hold for every operand
    value, signed-32-bit wrap included, are used: an
    ADD/SUB interval needs the whole sum/difference
    range inside int32 (otherwise wrap can carry the
    result past either end), apart from the one-sided
    constant-sign rules of compiler41 and their lower
    mirrors; ABS/NEG prove nothing when the operand
    may be -2**31 (its negation wraps); MUL/DIV need
    an intermediate product inside int32, and the
    result is bracketed by floor/ceil of the exact
    F26Dot6 quotient range, so no rounding
    convention (nearest, truncating, floor or
    ceiling) can leave the interval.  compiler44:
    an ADD/SUB end proven on both operands, a MUL
    end attained at a corner of proven operand ends,
    and a DIV with a proven-sign divisor (the
    dividend interval itself proven) also prove
    their end when only the other end is unproven:
    the unproven end is read as the int32 extreme
    it cannot pass for the wrap/intermediate check
    only, and that implicit extreme is never itself
    claimed as an end (MPPEM itself still has no
    upper bound; the DIV far corner quotient has
    absolute value below 1 by the intermediate
    bound, so the end it determines is only the
    -1/0/1 sign end).
    ROUND/NROUND prove no interval (engine
    compensation is not fixed); the one proven
    measurement bound, MPPEM >= 0 (spec 7.3.4 item 1),
    is supplied by the caller for the 0-pop MPPEM
    result.  MPS/GETINFO/GC/MD/RS/RCVT and DEPTH (entry
    depth is not assumed in the retained scans) stay
    unproven.
    tsc._interval_fixed の複写 (compiler42)。
    fullpath._asm_interval と同一規則。"""
    name = {0x50: 'LT', 0x51: 'LTEQ', 0x52: 'GT',
            0x53: 'GTEQ', 0x54: 'EQ', 0x55: 'NEQ',
            0x56: 'ODD', 0x57: 'EVEN', 0x5A: 'AND',
            0x5B: 'OR', 0x5C: 'NOT', 0x60: 'ADD',
            0x61: 'SUB', 0x62: 'DIV', 0x63: 'MUL',
            0x64: 'ABS', 0x65: 'NEG', 0x66: 'FLOOR',
            0x67: 'CEILING', 0x8B: 'MAX',
            0x8C: 'MIN'}.get(b)
    if name is None:
        return (None, None)
    xlo, xhi = x
    wrap = _wrap32
    single = lambda iv: iv[0] is not None and iv[0] == iv[1]
    nonzero = lambda iv: (iv[0] is not None and iv[0] > 0) \
        or (iv[1] is not None and iv[1] < 0)
    if y is None:
        if name in ('ODD', 'EVEN'):
            if single(x):
                rv = _round_value(
                    round_mode, xlo)
                if rv is not None:
                    odd = (rv >> 6) & 1
                    v = int(odd if name == 'ODD'
                            else not odd)
                    return (v, v)
            return (0, 1)
        if name == 'NOT':
            if single(x) and xlo == 0:
                return (1, 1)
            if nonzero(x):
                return (0, 0)
            return (0, 1)
        if name == 'ABS':
            if single(x):
                if xlo == -2 ** 31:
                    # compiler54: wrap か飽和か固定されないため
                    # _fold_unary と同じく証明しない (複写元より厳しい)。
                    return (None, None)
                v = wrap(abs(xlo))
                return (v, v)
            if xlo is not None and xlo >= 0:
                return (xlo, xhi)
            if xlo is not None and xlo > -2 ** 31:
                if xhi is not None and xhi <= 0:
                    return (-xhi, -xlo)
                if xhi is not None:
                    return (0, max(-xlo, xhi))
                return (0, None)
            return (None, None)
        if name == 'NEG':
            if single(x):
                if xlo == -2 ** 31:
                    return (None, None)  # ABS と同じく証明しない
                v = wrap(-xlo)
                return (v, v)
            if xlo is not None and xlo > -2 ** 31:
                return (-xhi if xhi is not None else None,
                        -xlo)
            return (None, None)
        if name == 'FLOOR':
            # compiler43: upper end floor64(xhi), so
            # FLOOR of [64, 127] is the single point 64.
            return ((xlo >> 6) << 6
                    if xlo is not None else None,
                    (xhi >> 6) << 6
                    if xhi is not None else None)
        if name == 'CEILING':
            # compiler43: ceil64 of both ends (CEILING
            # of [65, 128] is 128), only when no input
            # can overflow int32 (ceil64(2**31 - 1) is
            # 2**31; wrap vs saturate is not fixed, so
            # a possibly-overflowing interval proves
            # neither end).
            if xhi is None or -((-xhi >> 6) << 6) \
                    > 2 ** 31 - 1:
                return (None, None)
            return (-((-xlo >> 6) << 6)
                    if xlo is not None else None,
                    -((-xhi >> 6) << 6))
        return (None, None)
    ylo, yhi = y
    if name == 'MIN':
        his = [v for v in (xhi, yhi) if v is not None]
        return (min(xlo, ylo)
                if xlo is not None and ylo is not None
                else None,
                min(his) if his else None)
    if name == 'MAX':
        los = [v for v in (xlo, ylo) if v is not None]
        return (max(los) if los else None,
                max(xhi, yhi)
                if xhi is not None and yhi is not None
                else None)
    if name == 'ADD':
        # compiler44: a proven end on each operand
        # (xhi and yhi, or xlo and ylo) proves that
        # end of the sum when the whole sum range,
        # with an unproven end read as the int32
        # extreme it cannot pass, stays inside
        # int32, so no wrap can carry the result
        # past the claimed end.  The implicit
        # extreme itself is never claimed.  The
        # former rule needed both intervals or a
        # single constant operand, so e.g.
        # MIN(MPPEM, 5) + MIN(MPS, 0) (<= 5) had
        # no upper bound and its MAX(..., 0) Zone 0
        # point was counted as zero twilight.  The
        # single-constant rules are kept and merged
        # so no formerly proven end is lost.
        lo = hi = None
        if xlo is not None and ylo is not None \
                and xlo + ylo >= -2 ** 31 \
                and (xhi if xhi is not None
                     else 2 ** 31 - 1) \
                + (yhi if yhi is not None
                   else 2 ** 31 - 1) <= 2 ** 31 - 1:
            lo = xlo + ylo
        if xhi is not None and yhi is not None \
                and xhi + yhi <= 2 ** 31 - 1 \
                and (xlo if xlo is not None
                     else -2 ** 31) \
                + (ylo if ylo is not None
                   else -2 ** 31) >= -2 ** 31:
            hi = xhi + yhi
        for civ, oiv in ((x, y), (y, x)):
            if single(civ):
                c = civ[0]
                if c >= 0 and oiv[1] is not None \
                        and oiv[1] + c <= 2 ** 31 - 1:
                    v = oiv[1] + c
                    hi = v if hi is None else min(hi, v)
                if c <= 0 and oiv[0] is not None \
                        and oiv[0] + c >= -2 ** 31:
                    v = oiv[0] + c
                    lo = v if lo is None else max(lo, v)
        return (lo, hi)
    if name == 'SUB':
        # compiler44: as for ADD, xhi - ylo (or
        # xlo - yhi) is proven when both ends are
        # proven and the whole difference range,
        # unproven ends read as int32 extremes,
        # stays inside int32.  The former rule
        # needed both intervals or a single
        # subtrahend, so 5 - MPPEM (<= 5, since
        # MPPEM >= 0) had no upper bound and its
        # MAX(..., 0) Zone 0 point was counted as
        # zero twilight, and MAX(5 - MPPEM, 5)
        # did not collapse to the single point 5.
        # The single-subtrahend rules are kept and
        # merged so no formerly proven end is lost.
        lo = hi = None
        if xlo is not None and yhi is not None \
                and xlo - yhi >= -2 ** 31 \
                and (xhi if xhi is not None
                     else 2 ** 31 - 1) \
                - (ylo if ylo is not None
                   else -2 ** 31) <= 2 ** 31 - 1:
            lo = xlo - yhi
        if xhi is not None and ylo is not None \
                and xhi - ylo <= 2 ** 31 - 1 \
                and (xlo if xlo is not None
                     else -2 ** 31) \
                - (yhi if yhi is not None
                   else 2 ** 31 - 1) >= -2 ** 31:
            hi = xhi - ylo
        if single(y):
            c = ylo
            if c <= 0 and xhi is not None \
                    and xhi - c <= 2 ** 31 - 1:
                v = xhi - c
                hi = v if hi is None else min(hi, v)
            if c >= 0 and xlo is not None \
                    and xlo - c >= -2 ** 31:
                v = xlo - c
                lo = v if lo is None else max(lo, v)
        return (lo, hi)
    if name in ('LT', 'LTEQ', 'GT', 'GTEQ', 'EQ', 'NEQ'):
        if name == 'LT':
            t = xhi is not None and ylo is not None \
                and xhi < ylo
            f = xlo is not None and yhi is not None \
                and xlo >= yhi
        elif name == 'LTEQ':
            t = xhi is not None and ylo is not None \
                and xhi <= ylo
            f = xlo is not None and yhi is not None \
                and xlo > yhi
        elif name == 'GT':
            t = xlo is not None and yhi is not None \
                and xlo > yhi
            f = xhi is not None and ylo is not None \
                and xhi <= ylo
        elif name == 'GTEQ':
            t = xlo is not None and yhi is not None \
                and xlo >= yhi
            f = xhi is not None and ylo is not None \
                and xhi < ylo
        elif name == 'EQ':
            t = single(x) and single(y) and xlo == ylo
            f = (xhi is not None and ylo is not None
                 and xhi < ylo) \
                or (yhi is not None and xlo is not None
                    and yhi < xlo)
        else:
            t = (xhi is not None and ylo is not None
                 and xhi < ylo) \
                or (yhi is not None and xlo is not None
                    and yhi < xlo)
            f = single(x) and single(y) and xlo == ylo
        if t:
            return (1, 1)
        if f:
            return (0, 0)
        return (0, 1)
    if name == 'AND':
        if (single(x) and xlo == 0) \
                or (single(y) and ylo == 0):
            return (0, 0)
        if nonzero(x) and nonzero(y):
            return (1, 1)
        return (0, 1)
    if name == 'OR':
        if nonzero(x) or nonzero(y):
            return (1, 1)
        if single(x) and xlo == 0 \
                and single(y) and ylo == 0:
            return (0, 0)
        return (0, 1)
    if name == 'MUL':
        if (single(x) and xlo == 0) \
                or (single(y) and ylo == 0):
            return (0, 0)
        # compiler44: the product range is taken
        # over the operand rectangles with an
        # unproven end read as the int32 extreme
        # it cannot pass, for the intermediate
        # product check; an end of the result is
        # claimed only when the extreme product
        # is attained at a corner whose both
        # coordinates are proven operand ends, so
        # the implicit extreme's magnitude is
        # never claimed (MIN(MPPEM, 1) * MPPEM
        # proves lo = 0 but no upper bound, and
        # its MIN(..., 5) ABS Zone 0 point is now
        # counted; formerly both intervals had to
        # be proven and it counted as zero).
        xs = [(xlo, True) if xlo is not None
              else (-2 ** 31, False),
              (xhi, True) if xhi is not None
              else (2 ** 31 - 1, False)]
        ys = [(ylo, True) if ylo is not None
              else (-2 ** 31, False),
              (yhi, True) if yhi is not None
              else (2 ** 31 - 1, False)]
        corners = [(a * b, pa and pb)
                   for a, pa in xs for b, pb in ys]
        pmin = min(p for p, _pr in corners)
        pmax = max(p for p, _pr in corners)
        if abs(pmin) <= 2 ** 31 - 1 \
                and abs(pmax) <= 2 ** 31 - 1:
            lo = pmin // 64 if any(
                p == pmin and pr
                for p, pr in corners) else None
            hi = -((-pmax) // 64) if any(
                p == pmax and pr
                for p, pr in corners) else None
            return (lo, hi)
        return (None, None)
    if name == 'DIV':
        if single(x) and xlo == 0 and nonzero(y):
            return (0, 0)
        # compiler44: the divisor needs only a
        # proven sign (ylo > 0 or yhi < 0); its
        # unproven far end is read as the int32
        # extreme it cannot pass for the quotient
        # range.  That far corner quotient has
        # absolute value below 1 (the numerator
        # is below 2**31 in absolute value by
        # the intermediate bound), so the end it
        # determines is only the -1/0/1 sign end,
        # never the implicit extreme's magnitude.
        # The dividend interval itself must still
        # be proven on both ends (an unproven end
        # could overflow x * 64).  Formerly both
        # intervals had to be proven, so e.g.
        # MIN(MPPEM, 5) / MAX(MPPEM, 1) (<= 320)
        # had no upper bound and its Zone 0
        # point was counted as zero twilight.
        if xlo is not None and xhi is not None \
                and ((ylo is not None and ylo > 0)
                     or (yhi is not None
                         and yhi < 0)) \
                and xlo >= -(2 ** 31 - 1) // 64 \
                and xhi <= (2 ** 31 - 1) // 64:
            # Exact quotient range of (x * 64) / y over
            # the corners, as (num, den) with den > 0.
            corners = []
            for a in (xlo * 64, xhi * 64):
                for b in (ylo if ylo is not None
                          else -2 ** 31,
                          yhi if yhi is not None
                          else 2 ** 31 - 1):
                    corners.append((a, b) if b > 0
                                   else (-a, -b))
            lo = min(n // d for n, d in corners)
            hi = max(-((-n) // d) for n, d in corners)
            if all(n % d == 0 for n, d in corners) \
                    and len({n // d
                             for n, d in corners}) == 1:
                v = corners[0][0] // corners[0][1]
                return (v, v)
            return (lo, hi)
        return (None, None)
    return (None, None)


# --- 既存 FDEF 最大ID -------------------------------------------------------
#
# compiler52: 保持 FDEF ID の証明範囲拡大。従来は既存 fpgm の最大IDを
# PUSH だけを模擬する粗い走査で数え (ADD/SWAP/POP/MPPEM 等を無視する
# ため、50+50 の FDEF ID 100 を 50 と数え、SWAP 後の ID 100 を 1 と
# 数え、動的 ID の下に残った定数を ID と誤認した)、保持 prep/グリフの
# FDEF は直前 PUSH の最終オペランドでなければ証明不能としていた。
# そのため計算で決まる ID 100 の保持 FDEF が maxFunctionDefs・
# BaseFDEF に反映されず宣言不足・新規関数との衝突があり得て、新規
# 関数を足す場合は衝突しない形でも TH073 になっていた (実測)。
# ここでは定数スタック模擬で証明できる ID だけを確定とする。入口
# スタックは仮定せず未知とし、呼出・ジャンプ・再定義 opcode の実行・
# 分岐合流で証明が切れる形、動的・範囲外 ID は証明不能として残す
# (残FAIL)。FDEF/IDEF 本体は入口未知の新セグメントとして走査し、
# 定義自体は外側スタックを変えない。ジャンプは本体セグメント内なら
# ID 証明に影響しないが、同一セグメントでジャンプ以後の FDEF は
# 着地位置が確定しないため証明不能とする。

def _scan_fdef_ids_uncached(bc: bytes, blocked_ops=frozenset(),
                            blocked_all: bool = False):
    """命令列内の FDEF ID を定数スタック模擬で証明する。

    戻り値は (ids, error, idef_defined_ops, idef_dynamic)。ids は
    証明できた ID (0..65534) の一覧で、証明できない FDEF があっても
    証明済み分は返す (宣言修復に使う)。error は証明できない FDEF・
    対応しない ENDF・閉じていない FDEF/IDEF・切断 PUSH・復号が
    確定しない IDEF 以後の FDEF がある場合の理由 (無ければ None)。
    blocked_ops は他コンポーネント/Payload の IDEF で再定義され得る
    opcode で、その実行はスタックを未知化する (PUSH 系/IDEF 自体や
    IF/ELSE/EIF/ENDF の再定義は復号・構造が確定しないため、FDEF
    バイトを含む命令列では証明不能とする。FDEF 自体の再定義では
    0x2C は定義ではないため ID は生じない)。idef_defined_ops は
    定数 opcode の IDEF 定義集合、idef_dynamic は動的 opcode の
    IDEF・PUSH 系/IDEF 自体の再定義の有無で、呼出側が他命令列の
    証明を止めるために使う。固定スタック効果表 _CONST_EFFECT は
    compiler50 の定数資源走査と共用する (後方で定義、呼出時参照)。
    compiler54: スタック要素は証明区間とし、単点へ潰れる区間
    (クランプ・ODD/EVEN・分岐合流等) の ID/opcode/個数も確定と
    する。非単点区間の ID は上界が証明できても確定とはせず
    証明不能のまま残す (衝突判定の誤拒否を増やさない)。
    compiler55: 単点オフセットの前方ジャンプは着地で状態を
    合流 (条件ジャンプ) / 置換 (JMPR・証明済み条件で跳ぶ側
    だけ) し、証明済み条件で跳ばないジャンプと証明済み条件の
    IF は到達不能枝を合流から外す。後方・非単点・範囲外
    オフセット、構造 (FDEF/IDEF/IF 対応) を跨ぐ着地は従来
    どおり証明不能とする。
    """
    ids: list[int] = []
    defined: set[int] = set()
    idef_dynamic = False
    error: str | None = None

    def fail(msg: str) -> None:
        nonlocal error
        if error is None:
            error = msg

    if 0x2C not in bc and 0x89 not in bc:
        return ids, None, frozenset(), False
    push_ops = {0x40, 0x41} | set(range(0xB0, 0xC0))
    if blocked_all or blocked_ops & (push_ops | {0x89}):
        if 0x2C in bc:
            fail("他コンポーネントの IDEF で復号が確定しないため"
                 "FDEF ID を証明できない")
        return ids, error, frozenset(), True
    structural = blocked_ops & {0x1B, 0x58, 0x59, 0x2D}
    if structural and 0x2C in bc \
            and any(op in bc for op in structural):
        fail("他コンポーネントの IDEF で構造 opcode が再定義され"
             "得るため FDEF ID を証明できない")
        return ids, error, frozenset(), False

    stack: list[tuple] = []                     # 証明区間の列
    # FDEF/IDEF 本体へ入る前の (stack, IF フレーム, jump_seen,
    # 丸めモード) 退避。
    saved: list[tuple] = []
    # IF フレーム: [入口 stack, then 出口 stack, 入口 jump,
    # then jump, 入口丸め, then 丸め]。
    if_frames: list[list] = []
    jump_seen = False
    round_mode: str | None = None               # 入口は仮定しない
    # compiler55: 前方ジャンプ合流待ち。target pc -> [(排他か,
    # stack, 丸め, defined, saved, if_frames, jump_seen,
    # idef_dynamic)]。排他 (JMPR・証明済み条件で跳ぶ側だけ) は
    # 着地で状態を置き換え、条件ジャンプは fallthrough と合流する。
    pending: dict[int, list[tuple]] = {}

    def unreachable() -> bool:
        return any(e[0] for es in pending.values() for e in es)

    def pad(n: int) -> None:
        if len(stack) < n:
            stack[:0] = [_UNKNOWN_IV] * (n - len(stack))

    i = 0
    while i < len(bc):
        if pending:
            for t in [t for t in pending if t < i]:
                del pending[t]      # 境界でない着地は残FAIL
            for entry in pending.pop(i, []):
                (excl, p_stack, p_round, p_defined, p_saved,
                 p_frames, p_jump, p_dyn) = entry
                if excl:
                    stack = list(p_stack)
                    round_mode = p_round
                    defined = set(p_defined)
                    saved = list(p_saved)
                    if_frames = list(p_frames)
                    jump_seen = p_jump
                    idef_dynamic = p_dyn
                elif len(saved) != len(p_saved) \
                        or len(if_frames) != len(p_frames) \
                        or defined != p_defined:
                    stack = []
                    round_mode = None
                    jump_seen = True
                else:
                    stack = [_iv_union(a, b) for a, b
                             in zip(p_stack, stack)] \
                        if len(p_stack) == len(stack) else []
                    round_mode = p_round \
                        if p_round == round_mode else None
                    jump_seen = jump_seen or p_jump
        op = bc[i]
        i += 1
        if op in defined or op in blocked_ops:
            # 再定義され得る opcode の実行は効果不明。PUSH 系は
            # IDEF 時点で打ち切るため通常ここへ来ないが念のため。
            if op in push_ops:
                if 0x2C in bc[i:]:
                    fail("PUSH 系再定義以後の FDEF ID を証明できない")
                break
            stack = []
            round_mode = None
            continue
        if 0xB0 <= op <= 0xB7:                  # PUSHB[n]
            n = op - 0xAF
            if i + n > len(bc):
                fail("PUSHB オペランドが切断している")
                break
            stack.extend((v, v) for v in bc[i:i + n])
            i += n
            continue
        if 0xB8 <= op <= 0xBF:                  # PUSHW[n]
            n = op - 0xB7
            if i + 2 * n > len(bc):
                fail("PUSHW オペランドが切断している")
                break
            for k in range(n):
                v = struct.unpack(
                    ">h", bc[i + 2 * k:i + 2 * k + 2])[0]
                stack.append((v, v))
            i += 2 * n
            continue
        if op in (0x40, 0x41):                  # NPUSHB / NPUSHW
            if i >= len(bc):
                fail("NPUSH の要素数が切断している")
                break
            n = bc[i]
            i += 1
            size = n if op == 0x40 else 2 * n
            if i + size > len(bc):
                fail("NPUSH オペランドが切断している")
                break
            if op == 0x40:
                stack.extend((v, v) for v in bc[i:i + n])
            else:
                for k in range(n):
                    v = struct.unpack(
                        ">h", bc[i + 2 * k:i + 2 * k + 2])[0]
                    stack.append((v, v))
            i += size
            continue
        if op == 0x89:                          # IDEF
            pad(1)
            opcode = _iv_exact(stack.pop())
            if opcode is None:
                idef_dynamic = True
                if 0x2C in bc[i:]:
                    fail("動的 IDEF 以後の FDEF ID を証明できない")
                break
            defined.add(opcode)
            if opcode in push_ops or opcode == 0x89:
                idef_dynamic = True
                if 0x2C in bc[i:]:
                    fail("PUSH 系/IDEF 再定義以後の FDEF ID を"
                         "証明できない")
                break
            if opcode in (0x1B, 0x58, 0x59, 0x2D):
                # 構造 opcode の再定義以後は分岐・本体終端の
                # 対応が確定しないため保守的に証明不能とする。
                if 0x2C in bc[i:]:
                    fail("構造 opcode 再定義以後の FDEF ID を"
                         "証明できない")
                    break
            saved.append((stack, if_frames, jump_seen, round_mode))
            stack = []
            if_frames = []
            jump_seen = False
            round_mode = None
            continue
        if op == 0x2C:                          # FDEF
            pad(1)
            fid = _iv_exact(stack.pop())
            if unreachable():
                pass                # 跳び越された定義は実行されない
            elif jump_seen:
                fail("ジャンプ以後の FDEF ID を証明できない")
            elif fid is None:
                fail("FDEF ID を証明できない (動的 ID 等)")
            elif not 0 <= fid <= 65534:
                fail(f"FDEF ID {fid} が範囲外で証明できない")
            else:
                ids.append(fid)
            saved.append((stack, if_frames, jump_seen, round_mode))
            stack = []
            if_frames = []
            jump_seen = False
            round_mode = None
            continue
        if op == 0x2D:                          # ENDF
            if saved:
                stack, if_frames, jump_seen, round_mode = saved.pop()
            else:
                fail("対応する FDEF/IDEF のない ENDF がある")
                stack = []
                if_frames = []
                round_mode = None
            continue
        if op == 0x58:                          # IF
            pad(1)
            can_t, can_f = _cond_possible(stack.pop())
            if_frames.append([list(stack), None, jump_seen, None,
                              round_mode, None, can_t, can_f])
            continue
        if op == 0x1B:                          # ELSE
            if if_frames and if_frames[-1][1] is None:
                if_frames[-1][1] = list(stack)
                if_frames[-1][3] = jump_seen
                if_frames[-1][5] = round_mode
                stack = list(if_frames[-1][0])
                jump_seen = if_frames[-1][2]
                round_mode = if_frames[-1][4]
            else:
                stack = []
                round_mode = None
            continue
        if op == 0x59:                          # EIF: 区間和集合で合流
            if if_frames:
                (entry, then_exit, entry_jump, then_jump,
                 entry_round, then_round, can_t, can_f) = \
                    if_frames.pop()
                if not can_t and then_exit is None:
                    # compiler55: 証明済み偽・ELSE無しは入口状態。
                    stack = list(entry)
                    jump_seen = entry_jump
                    round_mode = entry_round
                elif not can_f and then_exit is not None:
                    # 証明済み真は then 出口だけ (else は到達不能)。
                    stack = list(then_exit)
                    jump_seen = bool(then_jump)
                    round_mode = then_round
                elif can_t and can_f:
                    then_stack = then_exit if then_exit is not None \
                        else entry
                    then_j = then_jump if then_exit is not None \
                        else entry_jump
                    then_r = then_round if then_exit is not None \
                        else entry_round
                    jump_seen = jump_seen or bool(then_j)
                    round_mode = then_r \
                        if then_r == round_mode else None
                    if len(then_stack) == len(stack):
                        stack = [_iv_union(a, b)
                                 for a, b in zip(then_stack, stack)]
                    else:
                        stack = []
                # 残り (証明済み真・ELSE無し / 証明済み偽・ELSE有り)
                # は現在状態が唯一の出口なのでそのまま。
            else:
                stack = []
                round_mode = None
            continue
        if op in (0x1C, 0x78, 0x79):            # JMPR/JROT/JROF
            # compiler55: 単点オフセットの前方ジャンプは着地で
            # 状態を合流 (条件) / 置換 (JMPR・証明済み条件) し、
            # 証明済み条件で跳ばない場合は状態を保つ。オフセット
            # はジャンプ命令自体の pc 相対 (stackpeak と同一規約)。
            # 後方・非単点・範囲外オフセットは従来どおり未知化する。
            pc = i - 1
            if op == 0x1C:
                pad(1)
                off = _iv_exact(stack.pop())
                take, fall = True, False
            else:
                pad(2)
                cond = stack.pop()
                off = _iv_exact(stack.pop())
                can_t, can_f = _cond_possible(cond)
                take = can_t if op == 0x78 else can_f
                fall = can_f if op == 0x78 else can_t
            if not take:
                continue            # 証明済み fallthrough
            target = pc + off if off is not None else None
            if target is not None and pc < target <= len(bc) \
                    and not unreachable() \
                    and (fall or not pending):
                pending.setdefault(target, []).append(
                    (not fall, list(stack), round_mode,
                     frozenset(defined), list(saved),
                     list(if_frames), jump_seen, idef_dynamic))
                if not fall:
                    stack = []
                    round_mode = None
                    jump_seen = True
                continue
            jump_seen = True
            stack = []
            round_mode = None
            continue
        if op in (0x2A, 0x2B, 0x91):            # LOOPCALL/CALL/GETVARIATION
            stack = []
            round_mode = None
            continue
        if op in _BINARY_FOLD_OPS:
            # 二項演算の区間更新 (compiler54。exact は単点区間と
            # して _fold_binary と一致し、非 exact MUL/DIV 等は
            # 商範囲の区間になる。資源走査と共用)。
            pad(2)
            a = stack.pop()
            c = stack.pop()
            stack.append(_interval_fixed(op, c, a))
            continue
        if op in _UNARY_INTERVAL_OPS:
            # NOT/ABS/NEG/FLOOR/CEILING・ODD/EVEN の区間更新。
            pad(1)
            stack.append(_interval_fixed(
                op, stack.pop(), round_mode=round_mode))
            continue
        if 0x68 <= op <= 0x6F:                  # ROUND/NROUND: 未証明
            pad(1)
            stack[-1] = _UNKNOWN_IV
            continue
        if op == 0x20:                          # DUP
            pad(1)
            stack.append(stack[-1])
            continue
        if op == 0x21:                          # POP
            pad(1)
            stack.pop()
            continue
        if op == 0x22:                          # CLEAR
            stack = []
            continue
        if op == 0x23:                          # SWAP
            pad(2)
            stack[-1], stack[-2] = stack[-2], stack[-1]
            continue
        if op == 0x24:                          # DEPTH
            stack.append(_UNKNOWN_IV)
            continue
        if op == 0x25:                          # CINDEX
            pad(1)
            klo, khi = stack[-1]
            if klo is not None and khi is not None \
                    and 1 <= klo <= khi < len(stack):
                # 候補全ての区間和集合 (単点 k は従来どおり)。
                cand = stack[-1 - klo]
                for k in range(klo + 1, khi + 1):
                    cand = _iv_union(cand, stack[-1 - k])
                stack[-1] = cand
            else:
                stack[-1] = _UNKNOWN_IV
            continue
        if op == 0x26:                          # MINDEX
            pad(1)
            k = _iv_exact(stack.pop())
            if k is not None and 1 <= k <= len(stack):
                stack.append(stack.pop(len(stack) - k))
            else:
                stack = []
            continue
        if op == 0x8A:                          # ROLL
            pad(3)
            stack[-3], stack[-2], stack[-1] = \
                stack[-2], stack[-1], stack[-3]
            continue
        if op in (0x5D, 0x71, 0x72, 0x73, 0x74, 0x75):
            # DELTAP/DELTAC: 頂上が件数 k、その下に k 組。
            pad(1)
            k = _iv_exact(stack[-1])
            if k is None or k < 0 or len(stack) < 2 * k + 1:
                stack = []
            else:
                del stack[len(stack) - (2 * k + 1):]
            continue
        if op in (0x32, 0x33, 0x38, 0x39, 0x3C, 0x80):
            # loop 点群 (SHP/SHPIX/IP/ALIGNRP/FLIPPT): 個数が
            # 入口 loop に依存し得るためスタックを未知化する。
            stack = []
            continue
        effect = _CONST_EFFECT.get(op)
        if effect is None:
            # 予約・未知 opcode: 1 バイトとして読み飛ばし未知化。
            stack = []
            round_mode = None
            continue
        pops, pushes = effect
        pad(pops)
        if pops:
            del stack[len(stack) - pops:]
        if op in _ROUND_MODES:
            round_mode = _ROUND_MODES[op]
        elif op in (0x76, 0x77):                # SROUND/S45ROUND
            round_mode = None
        # MPPEM は下界 0 のみ証明できる (仕様7.3.4節1項)。
        stack.extend([(0, None)] if op == 0x4B
                     else [_UNKNOWN_IV] * pushes)
    if saved:
        fail("FDEF/IDEF が ENDF で閉じていない")
    return ids, error, frozenset(defined), idef_dynamic


# compiler130 系統C (性能、結果不変): 保持コード走査は命令列の
# 内容と blocked 条件だけで決まる純粋な判定であり、Modify
# 全量では入口 (plan_bases・make_plan・apply_modify・生成) ごとに
# 同じ保持チャンクを繰り返し走査していた (DejaVu 保持チャンク
# 約1,100件の定数資源走査1回約0.09秒)。内容アドレスで結果を
# 保持し、内容が変われば鍵が変わるため陳腐化はない
# (_checksum_mismatches_cached・_GLYPH_RAW_OK_CACHE と同趣旨)。
# 鍵にできない型 (bytes でない命令列等) は従来どおり直接走査
# する。ids は呼出側の変更に備えて毎回複製を返す。上限は
# FIFO で、大きな命令列は保持しない。
_SCAN_FDEF_IDS_CACHE: dict = {}
_SCAN_CONSTANT_RESOURCES_CACHE: dict = {}
_SCAN_CACHE_LIMIT = 16384
_SCAN_CACHE_MAX_BC = 65536


def _scan_fdef_ids(bc: bytes, blocked_ops=frozenset(),
                   blocked_all: bool = False):
    """_scan_fdef_ids_uncached の内容アドレス保持版 (compiler130)。

    戻り値は従来と同一である。"""
    if type(bc) is not bytes or type(blocked_ops) is not frozenset \
            or type(blocked_all) is not bool \
            or len(bc) > _SCAN_CACHE_MAX_BC:
        return _scan_fdef_ids_uncached(bc, blocked_ops, blocked_all)
    key = (bc, blocked_ops, blocked_all)
    hit = _SCAN_FDEF_IDS_CACHE.get(key)
    if hit is not None:
        ids, error, defined, dynamic = hit
        return list(ids), error, defined, dynamic
    ids, error, defined, dynamic = _scan_fdef_ids_uncached(
        bc, blocked_ops, blocked_all)
    if len(_SCAN_FDEF_IDS_CACHE) >= _SCAN_CACHE_LIMIT:
        _SCAN_FDEF_IDS_CACHE.pop(next(iter(_SCAN_FDEF_IDS_CACHE)))
    _SCAN_FDEF_IDS_CACHE[key] = (tuple(ids), error, defined, dynamic)
    return ids, error, defined, dynamic


def existing_max_fdef(font: TTFont) -> int:
    """既存 fpgm 内 FDEF の証明できる最大ID。なければ -1。

    compiler52: 定数スタック模擬 (_scan_fdef_ids) で証明できる ID
    だけを数える。証明できない FDEF (動的 ID 等) は数えず、その分
    BaseFDEF・maxFunctionDefs が実態より小さい可能性は残FAILと
    する (keep-append で新規関数を足す場合は _collect_orphan_
    references が TH073 で止める)。他コンポーネントの IDEF は
    fpgm 実行後に定義されるため既存 fpgm の ID 証明には影響しない。
    """
    if "fpgm" not in font:
        return -1
    ids, _error, _defined, _dynamic = _scan_fdef_ids(
        font["fpgm"].program.getBytecode())
    return max(ids, default=-1)


# compiler131 系統C (性能、結果不変): 生命令列の位置は生データの
# 内容だけで決まるため、内容を鍵に保持する (入口ごとに同じ保持
# グリフを繰り返し辿っていた)。鍵にできない形 (bytes でない生
# データ) は従来どおり直接読む。上限 16,384 件で全消去する。
_RAW_GLYPH_INSTR_CACHE: dict[bytes, bytes | None] = {}
_STRUCT_H = struct.Struct(">h")
_STRUCT_U16 = struct.Struct(">H")
_STRUCT_GLYPH_HEADER = struct.Struct(">hhhhh")


def _raw_glyph_instructions(glyph):
    """未展開グリフの生データから既存命令列だけを読む。

    compiler8 CJK性能: 保持命令の走査は従来、全グリフを
    glyf[name] で展開して座標まで復号していた (CJK全量では
    13,584グリフ分を生成時と書出時の2回)。命令列の位置は
    生形式から決まるため、fontTools の decompileCoordinates /
    decompileComponents が program へ入れるバイト列と同一の
    スライスを展開なしで返す。生データが無い (展開済み・合成
    グリフ) 場合や、fontTools の符号付き instructionLength 解釈
    と食い違い得る形・切断形では None を返し、呼び出し側が
    従来の展開経路へ落とす (結果・診断は不変)。
    輪郭数0グリフの埋め込み命令は _embedded_zero_contour が
    別途担うため、ここでは従来の展開経路と同じく空を返す。
    WE_HAVE_INSTRUCTIONS フラグ自体は返さない: fontTools の
    GlyphComponent.decompile は展開時に同フラグを component.flags
    から剥がすため、従来の展開経路では「フラグのみ・命令列空」の
    複合グリフは保持命令として数えられていなかった。生フラグを
    数えると結果が変わる (test_modify の stripped フォントで検出)。
    プログラム的に組まれた (生データの無い) グリフのフラグ判定は
    従来どおり展開経路側に残る。
    """
    raw = glyph.__dict__.get("data") if glyph is not None else None
    if raw is None:
        return None
    if not raw:
        return b""
    if len(raw) < 10:
        return None
    if type(raw) is bytes:
        cached = _RAW_GLYPH_INSTR_CACHE.get(raw, _RAW_MISSING)
        if cached is not _RAW_MISSING:
            return cached
        result = _raw_glyph_instructions_uncached(raw)
        if len(_RAW_GLYPH_INSTR_CACHE) >= 16384:
            _RAW_GLYPH_INSTR_CACHE.clear()
        _RAW_GLYPH_INSTR_CACHE[raw] = result
        return result
    return _raw_glyph_instructions_uncached(raw)


_RAW_MISSING = object()


def _raw_glyph_instructions_uncached(raw):
    n_contours = _STRUCT_H.unpack_from(raw, 0)[0]
    if n_contours > 0:
        pos = 10 + 2 * n_contours
        if pos + 2 > len(raw):
            return None
        instr_len = _STRUCT_H.unpack_from(raw, pos)[0]
        if instr_len < 0:
            return None
        return raw[pos + 2:pos + 2 + instr_len]
    if n_contours == 0:
        return b""
    if n_contours < -1:
        return None  # var composite 等は展開経路へ
    # 複合: コンポーネント列を辿って命令列の開始位置を求める
    # (fontTools GlyphComponent.decompile の読み進めと同一)。
    pos = 10
    have_instructions = False
    more = True
    while more:
        if pos + 4 > len(raw):
            return None
        flags = _STRUCT_U16.unpack_from(raw, pos)[0]
        pos += 4
        pos += 4 if flags & 0x0001 else 2   # ARG_1_AND_2_ARE_WORDS
        if flags & 0x0008:                  # WE_HAVE_A_SCALE
            pos += 2
        elif flags & 0x0040:                # WE_HAVE_AN_X_AND_Y_SCALE
            pos += 4
        elif flags & 0x0080:                # WE_HAVE_A_TWO_BY_TWO
            pos += 8
        if pos > len(raw):
            return None
        have_instructions = have_instructions or bool(flags & 0x0100)
        more = bool(flags & 0x0020)         # MORE_COMPONENTS
    if not have_instructions:
        return b""
    if pos + 2 > len(raw):
        return None
    instr_len = _STRUCT_H.unpack_from(raw, pos)[0]
    if instr_len < 0:
        return None
    return raw[pos + 2:pos + 2 + instr_len]


# --- compiler9: 単純グリフの高速展開・再コンパイル (結果不変) ----------
#
# Modify 全量の残支配項は、apply_modify の maxSize 走査による
# 全グリフ展開と、保存時の fontTools 全グリフ再コンパイルである
# (Sazanami 13,584グリフで展開約1.6秒 + 保存約2.1秒CPU。
# reports/compiler9-save-perf.md)。生 glyf をそのまま保持すれば
# 速いが出力バイト列が変わる (再コンパイル結果と異なるグリフが
# 11,396/13,525件、compiler8) ため採用しない。代わりに、
# 命令列を持たない単純グリフに限り、展開後の状態
# (coordinates / flags / endPtsOfContours / program / ヘッダ) と
# 再コンパイル結果が fontTools の Glyph.expand /
# Glyph.compileCoordinates と同一になる高速経路を使う。
# 複合・var複合・輪郭数0・命令あり・切断形・フラグ過剰形は
# すべて従来経路へ落とし、結果・診断・例外は不変とする。
# 唯一の差は、末尾に4バイト以上の余分なデータを持つグリフで
# fontTools が出す "too much glyph data" 警告ログを高速経路では
# 出さないこと (出力バイト列はどちらも余分を落とす)。

_FLAG_KEEP_TABLE = bytes(i & 0xC1 for i in range(256))  # keepFlags
# フラグ -> 座標デルタの struct 書式文字 (x: short=B, same=無し,
# それ以外=h。y も同様)。translate 後に \0 を除去する。
_X_FMT_TABLE = bytes(0x42 if i & 0x02 else 0x68 if not i & 0x10 else 0
                     for i in range(256))
_Y_FMT_TABLE = bytes(0x42 if i & 0x04 else 0x68 if not i & 0x20 else 0
                     for i in range(256))


_END_PTS_STRUCTS: dict[int, struct.Struct] = {}


def _end_pts_struct(count: int) -> struct.Struct:
    # endPts 用 Struct の保持 (compiler131、結果不変)。
    cached = _END_PTS_STRUCTS.get(count)
    if cached is None:
        if len(_END_PTS_STRUCTS) >= 1024:
            _END_PTS_STRUCTS.clear()
        cached = struct.Struct(f">{count}H")
        _END_PTS_STRUCTS[count] = cached
    return cached


def _fast_compiled_digest(coords, flags, end_pts,
                          packed_end_pts=None) -> bytes:
    # compiler132 系統C (性能、結果不変): 展開時に作った再コンパイル
    # 結果を、座標・フラグ・endPts の内容ダイジェストと対で保持する
    # ための鍵。保存時に同じダイジェストなら内容は展開時と同一で
    # あり、保持したバイト列は点ループの結果と一致する。少しでも
    # 変わればダイジェストが変わり従来の点ループへ戻る。
    digest = hashlib.sha256(memoryview(coords))
    digest.update(flags)
    digest.update(packed_end_pts if packed_end_pts is not None
                  else _end_pts_struct(len(end_pts)).pack(*end_pts))
    return digest.digest()


def _fast_expand_simple_glyph(glyph) -> bool:
    """命令なし単純グリフを fontTools expand と同一状態へ展開する。

    対象外・解釈不能な形では何も変更せず False を返し、呼び出し側
    が従来の glyf[name] 展開へ落とす。成功時は
    glyph._ts_fast_expanded を立て、保存時の高速コンパイル対象に
    する (modify_file が compileCoordinates を差し替える)。
    compiler132 系統C: 展開の点ループでデルタが既に定まるため、
    貪欲符号化の再コンパイル結果も同じループで作り、内容
    ダイジェストと対で保持する (保存時の点ループ再実行を省く。
    内容が変われば _fast_compile_coordinates が従来ループへ戻す
    ため出力バイト列は不変である)。
    """
    raw = glyph.__dict__.get("data")
    if not raw or len(raw) < 12:
        return False
    n_contours, x_min, y_min, x_max, y_max = \
        _STRUCT_GLYPH_HEADER.unpack_from(raw, 0)
    if n_contours <= 0:
        return False
    pos = 10 + 2 * n_contours
    if pos + 2 > len(raw):
        return False
    end_pts = list(_end_pts_struct(n_contours).unpack_from(
        raw, 10))
    # 命令ありは program の再符号化 (getBytecode) の同一性を
    # 別途証明しないため従来経路へ。符号付きで負になる長さ
    # (32,768以上) も fontTools の解釈に委ねる。
    if raw[pos] or raw[pos + 1]:
        return False
    pos += 2
    n_coords = end_pts[-1] + 1
    flags = bytearray()
    flags_append = flags.append
    remaining = n_coords
    try:
        while remaining > 0:
            flag = raw[pos]
            pos += 1
            if flag & 0x08:  # flagRepeat
                repeat = raw[pos] + 1
                pos += 1
                flags += _SINGLE_BYTES[flag] * repeat
                remaining -= repeat
            else:
                flags_append(flag)
                remaining -= 1
    except IndexError:
        return False
    if remaining != 0:
        return False  # フラグ過剰 (従来経路の assert 診断へ)
    flags_bytes = bytes(flags)
    x_fmt = b">" + flags_bytes.translate(_X_FMT_TABLE).replace(b"\0", b"")
    y_fmt = b">" + flags_bytes.translate(_Y_FMT_TABLE).replace(b"\0", b"")
    # compiler133 系統C: 書式は B (1B) と h (2B) だけであり、
    # 長さは文字数-1 + h の件数で定まる (calcsize と同値)。
    x_len = len(x_fmt) - 1 + x_fmt.count(0x68)
    y_len = len(y_fmt) - 1 + y_fmt.count(0x68)
    if pos + x_len + y_len > len(raw):
        return False  # 切断形 (従来経路の例外へ)
    x_vals = struct.unpack_from(x_fmt, raw, pos)
    y_vals = struct.unpack_from(y_fmt, raw, pos + x_len)
    # fontTools decompileCoordinates と同一: 符号付け -> 絶対座標化。
    # compiler132: 同じデルタから貪欲符号化 (compileDeltasGreedy と
    # 同一規則。展開後フラグは flag & 0xC1) の再コンパイル結果も
    # 作る。デルタは短形式 ±255・same 0・int16 のいずれかであり、
    # 絶対座標は整数のまま float64 で正確に表せる範囲に収まる
    # (点数・デルタとも uint16/int16 由来) ため、保存時の
    # floor(座標 + 0.5) の差分と一致する。
    coords = array("d", bytes(16 * n_coords))
    x_index = y_index = 0
    abs_x = abs_y = 0
    coord_index = 0
    compressed_flags = bytearray()
    compressed_xs = bytearray()
    compressed_ys = bytearray()
    compressed_flags_append = compressed_flags.append
    compressed_xs_append = compressed_xs.append
    compressed_ys_append = compressed_ys.append
    pack_h = _STRUCT_H.pack
    last_flag = None
    repeat = 0
    # compiler133 系統C (性能、結果不変): 入力符号化の種別で
    # 分岐する。短形式のデルタは絶対値がそのまま符号化バイトで
    # あり (0 のときだけ same へ寄る)、same はデルタ0である
    # ため、貪欲符号化の範囲判定は int16 入力の場合だけ要る。
    # 絶対座標・出力フラグ・符号化バイト列は従来ループと同一。
    for flag in flags:
        out_flag = flag & 0xC1
        if flag & 0x02:        # flagXShort
            v = x_vals[x_index]
            x_index += 1
            if v:
                out_flag |= 0x02
                compressed_xs_append(v)
                if flag & 0x10:
                    out_flag |= 0x10
                    abs_x += v
                else:
                    abs_x -= v
            else:
                out_flag |= 0x10
        elif flag & 0x10:      # flagXsame
            out_flag |= 0x10
        else:                  # int16 デルタ
            dx = x_vals[x_index]
            x_index += 1
            abs_x += dx
            if dx == 0:
                out_flag |= 0x10
            elif -255 <= dx <= 255:
                out_flag |= 0x02
                if dx > 0:
                    out_flag |= 0x10
                    compressed_xs_append(dx)
                else:
                    compressed_xs_append(-dx)
            else:
                compressed_xs += pack_h(dx)
        if flag & 0x04:        # flagYShort
            v = y_vals[y_index]
            y_index += 1
            if v:
                out_flag |= 0x04
                compressed_ys_append(v)
                if flag & 0x20:
                    out_flag |= 0x20
                    abs_y += v
                else:
                    abs_y -= v
            else:
                out_flag |= 0x20
        elif flag & 0x20:      # flagYsame
            out_flag |= 0x20
        else:
            dy = y_vals[y_index]
            y_index += 1
            abs_y += dy
            if dy == 0:
                out_flag |= 0x20
            elif -255 <= dy <= 255:
                out_flag |= 0x04
                if dy > 0:
                    out_flag |= 0x20
                    compressed_ys_append(dy)
                else:
                    compressed_ys_append(-dy)
            else:
                compressed_ys += pack_h(dy)
        coords[coord_index] = abs_x
        coords[coord_index + 1] = abs_y
        coord_index += 2
        if out_flag == last_flag and repeat != 255:
            repeat += 1
            if repeat == 1:
                compressed_flags_append(out_flag)
            else:
                compressed_flags[-2] = out_flag | 0x08
                compressed_flags[-1] = repeat
        else:
            repeat = 0
            compressed_flags_append(out_flag)
        last_flag = out_flag
    expanded_flags = bytearray(
        flags_bytes.translate(_FLAG_KEEP_TABLE))
    packed_end_pts = _end_pts_struct(n_contours).pack(*end_pts)
    compiled = (packed_end_pts
                + b"\0\0"  # instructionLength = 0
                + bytes(compressed_flags)
                + bytes(compressed_xs)
                + bytes(compressed_ys))
    # ここまで成功してから初めて glyph を変更する。
    glyph.numberOfContours = n_contours
    glyph.xMin = x_min
    glyph.yMin = y_min
    glyph.xMax = x_max
    glyph.yMax = y_max
    glyph.endPtsOfContours = end_pts
    program = ttProgram.Program()
    program.fromBytecode(b"")
    glyph.program = program
    coordinates = GlyphCoordinates()
    coordinates._a = coords
    glyph.coordinates = coordinates
    glyph.flags = expanded_flags
    del glyph.data
    glyph._ts_fast_expanded = True
    glyph._ts_fast_compiled = (
        _fast_compiled_digest(coords, expanded_flags, end_pts,
                              packed_end_pts),
        compiled)
    return True


def _stock_compile_coordinates(glyph, optimizeSize=True, extended=True):
    """fontTools 版差を吸収して stock compileCoordinates を呼ぶ。

    4.46 は引数なし、4.69.1 は optimizeSize/extended キーワード。
    旧版に無い指定は旧版の既定意味論しか存在しないため落とす。
    """
    try:
        return Glyph.compileCoordinates(
            glyph, optimizeSize=optimizeSize, extended=extended)
    except TypeError as exc:
        if 'unexpected keyword' not in str(exc):
            raise
        return Glyph.compileCoordinates(glyph)


def _fast_compile_coordinates(glyph, *, optimizeSize=True,
                              extended=True) -> bytes:
    """Glyph.compileCoordinates と同一バイト列を返す高速版。

    高速経路は貪欲符号化 (optimizeSize=True) のみ。速度優先
    (optimizeSize=False) と、非拡張表での cubic フラグ
    (stock が診断する) は stock へ委譲する (第八弾、
    fontTools 4.69.1 署名互換)。

    対象は _fast_expand_simple_glyph で展開した命令なし単純
    グリフのみ (modify_file がインスタンスへ差し替える)。
    前提が崩れていたら従来実装へ落とす。座標の丸めは
    fontTools の toInt (otRound = floor(v + 0.5)) と同一で、
    デルタ符号化は compileDeltasGreedy の貪欲規則そのもの。
    """
    program = getattr(glyph, "program", None)
    coordinates = getattr(glyph, "coordinates", None)
    flags = getattr(glyph, "flags", None)
    end_pts = getattr(glyph, "endPtsOfContours", None)
    if (not optimizeSize
            or (not extended and isinstance(flags, (bytes, bytearray))
                and flags and max(flags) >= 0x80)
            or program is None or program.getBytecode()
            or not isinstance(coordinates, GlyphCoordinates)
            or not isinstance(flags, (bytes, bytearray))
            or len(flags) != len(coordinates)
            or not end_pts
            or any(not 0 <= e <= 0xFFFF for e in end_pts)):
        return _stock_compile_coordinates(glyph, optimizeSize, extended)
    coords = coordinates._a
    # compiler132 系統C (性能、結果不変): 展開時に作った再コンパイル
    # 結果が、現在の座標・フラグ・endPts の内容ダイジェストと一致
    # する場合だけ保持結果を返す。座標の書換え・フラグ/endPts の
    # 差し替え・型の変化はダイジェスト不一致か下の型条件で外れ、
    # 従来の点ループ (壊れた形の IndexError 等も含む) へ戻る。
    cached = getattr(glyph, "_ts_fast_compiled", None)
    if (type(cached) is tuple and len(cached) == 2
            and type(cached[0]) is bytes
            and type(cached[1]) is bytes
            and type(coords) is array and coords.typecode == "d"
            and len(coords) == 2 * len(flags)):
        try:
            digest = _fast_compiled_digest(coords, flags, end_pts)
        except Exception:
            digest = None
        if digest == cached[0]:
            return cached[1]
    compressed_flags = bytearray()
    compressed_xs = bytearray()
    compressed_ys = bytearray()
    compressed_flags_append = compressed_flags.append
    compressed_xs_append = compressed_xs.append
    compressed_ys_append = compressed_ys.append
    last_flag = None
    repeat = 0
    prev_x = prev_y = 0
    floor = math.floor
    pack_h = _STRUCT_H.pack
    # compiler130 系統C (性能、結果不変): 座標列は (x, y) の交互
    # 配列であるため、添字計算なしに zip で対として読む。座標列が
    # 点数に対して短い壊れた形では従来の添字読み (IndexError) を
    # 保ち、長い形では従来どおり余分を読まない。
    if len(coords) >= 2 * len(flags):
        coords_iter = iter(coords)
        points = zip(flags, coords_iter, coords_iter)
    else:
        points = ((flag, coords[2 * i], coords[2 * i + 1])
                  for i, flag in enumerate(flags))
    for flag, raw_x, raw_y in points:
        x = floor(raw_x + 0.5)
        y = floor(raw_y + 0.5)
        dx = x - prev_x
        dy = y - prev_y
        prev_x = x
        prev_y = y
        if dx == 0:
            flag |= 0x10
        elif -255 <= dx <= 255:
            flag |= 0x02
            if dx > 0:
                flag |= 0x10
                compressed_xs_append(dx)
            else:
                compressed_xs_append(-dx)
        else:
            compressed_xs += pack_h(dx)
        if dy == 0:
            flag |= 0x20
        elif -255 <= dy <= 255:
            flag |= 0x04
            if dy > 0:
                flag |= 0x20
                compressed_ys_append(dy)
            else:
                compressed_ys_append(-dy)
        else:
            compressed_ys += pack_h(dy)
        if flag == last_flag and repeat != 255:
            repeat += 1
            if repeat == 1:
                compressed_flags_append(flag)
            else:
                compressed_flags[-2] = flag | 0x08
                compressed_flags[-1] = repeat
        else:
            repeat = 0
            compressed_flags_append(flag)
        last_flag = flag
    return (_end_pts_struct(len(end_pts)).pack(*end_pts)
            + b"\0\0"  # instructionLength = 0
            + bytes(compressed_flags)
            + bytes(compressed_xs)
            + bytes(compressed_ys))


def _expand_glyph(glyf, name):
    """glyf[name] と同一の展開済みグリフを返す (高速経路優先)。"""
    glyph = glyf.glyphs[name]
    if _fast_expand_simple_glyph(glyph):
        return glyph
    return glyf[name]


def _install_fast_glyph_compile(font: TTFont) -> int:
    """高速展開したグリフへ高速 compileCoordinates を差し替える。

    splice (命令長32,768以上) や輪郭数0保持のようなインスタンス
    上書きが既にあるグリフには触らない。差し替えた件数を返す。
    """
    if "glyf" not in font:
        return 0
    installed = 0
    for glyph in font["glyf"].glyphs.values():
        if (getattr(glyph, "_ts_fast_expanded", False)
                and "compile" not in glyph.__dict__
                and "compileCoordinates" not in glyph.__dict__):
            glyph.compileCoordinates = types.MethodType(
                _fast_compile_coordinates, glyph)
            installed += 1
    return installed


def has_existing_instructions(font: TTFont, exclude_gids: set[int]) -> bool:
    """対象外グリフまたは prep に既存命令が残るか (孤立参照の保守的判定)。"""
    # 輪郭数0グリフ埋め込み命令も保持される既存命令であり、旧
    # FDEF/CVT を参照し得るため孤立参照判定に含める (round6)。
    if any(gid not in exclude_gids
           for gid in _embedded_zero_contour(font)):
        return True
    order = font.getGlyphOrder()
    glyf = font["glyf"]
    for gid, name in enumerate(order):
        if gid in exclude_gids:
            continue
        raw_bc = _raw_glyph_instructions(glyf.glyphs.get(name))
        if raw_bc is not None:
            if raw_bc:
                return True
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


# --- Replace 時の孤立参照の静的証明 (B08、仕様5.7.6.1) ---------------------
#
# 従来は「保持される既存命令があれば一律 TH073」だったが、仕様は
# 静的走査で参照の無さを証明できれば受理してよいと定める。証明の
# 範囲は次に限る (それ以外は従来どおり TH073 で止める):
#
# - 保持コード = 出力に残る既存命令列の全部。すなわち keep /
#   keep-append の fpgm・prep (keep-append の対象グリフでは旧命令列が
#   前置として残る)、glyph_instr=replace の非対象グリフ、keep /
#   keep-append の全グリフ、輪郭数0グリフ埋め込み命令。
# - fpgm 置換時: 保持コードに CALL/LOOPCALL (旧 FDEF 参照) が無いこと。
#   保持コード内の FDEF も、新 FDEF 番号 (0 起点) と衝突・上書きし得る
#   ため証明不能とする (保持される fpgm 自身の FDEF は対象外。
#   fpgm が保持される場合は fpgm 置換ではない)。
# - cvt 置換時: 保持コードに CVT 参照命令 (RCVT/WCVTP/WCVTF/MIAP/
#   MIRP/DELTAC1-3) が無いこと。保持される fpgm 本体内の CVT 参照も
#   含む (従来判定はこれを見ていなかった)。
# - Storage 割当が 0 へ戻る場合 (fpgm/prep/glyph_instr が全て replace
#   で BaseStorage=0、かつ既存 maxStorage>0 か新規割当・stab がある):
#   保持コードに WS/RS が無いこと。旧スロットは新規割当と重なり、
#   maxStorage も縮み得るためである。
# - 証明不能として常に止めるもの: IDEF (opcode 再定義で以後の意味が
#   変わる)、DEBUG/GETVARIATION、予約 opcode、切断した PUSH
#   オペランド、対応しない FDEF/ENDF、WE_HAVE_INSTRUCTIONS フラグ
#   だけあって命令列が読めない複合グリフ。
#
# PUSH オペランドは実デコードして読み飛ばすため、オペランド値が
# CALL 等の opcode 値と一致しても参照とはみなさない。逆に分岐の
# 到達可能性は解析しない: 到達不能コード内の参照でも止める
# (保守的)。prep 置換に伴う Graphics State・初期化副作用への依存
# (旧 prep が設定した丸め/DELTA ベース等) は孤立参照ではなく
# replace 指定自体の意味論であり、本証明の範囲外である。

_FDEF_REF_OPS = {0x2A, 0x2B}                    # LOOPCALL, CALL
_CVT_REF_OPS = ({0x3E, 0x3F,                     # MIAP[0/1]
                 0x44, 0x45,                     # WCVTP, RCVT
                 0x70,                           # WCVTF
                 0x73, 0x74, 0x75}               # DELTAC1-3
                | set(range(0xE0, 0x100)))       # MIRP[flags]
_STORAGE_REF_OPS = {0x42, 0x43}                  # WS, RS
# IDEF/DEBUG/GETVARIATION と予約 opcode (stackpeak の opcode 表と一致)。
_UNPROVABLE_OPS = ({0x28, 0x4F, 0x7B, 0x83, 0x84, 0x89, 0x8F, 0x90, 0x91}
                   | set(range(0x92, 0xB0)))
_OP_NAMES = {0x2A: "LOOPCALL", 0x2B: "CALL", 0x2C: "FDEF", 0x2D: "ENDF",
             0x3E: "MIAP", 0x3F: "MIAP", 0x42: "WS", 0x43: "RS",
             0x44: "WCVTP", 0x45: "RCVT", 0x70: "WCVTF",
             0x73: "DELTAC1", 0x74: "DELTAC2", 0x75: "DELTAC3",
             0x89: "IDEF", 0x4F: "DEBUG", 0x91: "GETVARIATION"}


def _scan_retained_chunk(label: str, bc: bytes, *, is_fpgm: bool,
                         fpgm_replaced: bool, cvt_replaced: bool,
                         storage_reset: bool) -> list[tuple[str, str]]:
    """保持命令列1つを走査し、(カテゴリ, 理由) の一覧を返す。

    カテゴリは "fpgm" / "cvt" / "storage" / "unprovable" で、
    カテゴリごとに最初の理由だけを残す (compiler7: 参照グリフの
    全件列挙のため、最初の1件で打ち切らない)。ただし証明不能
    opcode (IDEF 等) 以後は命令の意味自体が確定しないため、その
    命令列の走査はそこで止める。除去可否の判定には影響しない
    (グリフ命令列ごと除去すれば全て消える)。
    """
    reasons: list[tuple[str, str]] = []
    seen: set[str] = set()

    def add(category: str, reason: str) -> None:
        if category not in seen:
            seen.add(category)
            reasons.append((category, reason))

    i = 0
    fdef_depth = 0
    while i < len(bc):
        op = bc[i]
        i += 1
        # PUSH 系はオペランドを読み飛ばす (切断は証明不能)。
        if 0xB0 <= op <= 0xB7:                    # PUSHB[n]
            n = op - 0xAF
            if i + n > len(bc):
                add("unprovable",
                    f"{label}: PUSHB オペランドが切断している")
                return reasons
            i += n
            continue
        if 0xB8 <= op <= 0xBF:                    # PUSHW[n]
            n = op - 0xB7
            if i + 2 * n > len(bc):
                add("unprovable",
                    f"{label}: PUSHW オペランドが切断している")
                return reasons
            i += 2 * n
            continue
        if op in (0x40, 0x41):                    # NPUSHB / NPUSHW
            if i >= len(bc):
                add("unprovable",
                    f"{label}: NPUSH の要素数が切断している")
                return reasons
            n = bc[i] * (1 if op == 0x40 else 2)
            i += 1
            if i + n > len(bc):
                add("unprovable",
                    f"{label}: NPUSH オペランドが切断している")
                return reasons
            i += n
            continue
        if op in _UNPROVABLE_OPS:
            name = _OP_NAMES.get(op, f"予約 opcode 0x{op:02X}")
            add("unprovable",
                f"{label}: {name} を含むため参照の無さを証明できない")
            return reasons
        if op == 0x2C:                            # FDEF
            # 保持 prep/glyph 内 FDEF の衝突判定は ID 範囲証明
            # (_retained_fdef_ids) が別途行う。ここでは対応だけ見る。
            fdef_depth += 1
            continue
        if op == 0x2D:                            # ENDF
            if fdef_depth == 0:
                add("unprovable",
                    f"{label}: 対応する FDEF のない ENDF がある")
            else:
                fdef_depth -= 1
            continue
        if fpgm_replaced and op in _FDEF_REF_OPS:
            add("fpgm",
                f"{label}: {_OP_NAMES[op]} が置換される旧 fpgm の"
                "関数を参照し得る")
        if cvt_replaced and op in _CVT_REF_OPS:
            name = "MIRP" if op >= 0xE0 else _OP_NAMES[op]
            add("cvt",
                f"{label}: {name} が置換される旧 cvt を参照し得る")
        if storage_reset and op in _STORAGE_REF_OPS:
            add("storage",
                f"{label}: {_OP_NAMES[op]} が割当の戻る Storage を"
                "参照し得る")
    if fdef_depth:
        add("unprovable", f"{label}: FDEF が ENDF で閉じていない")
    return reasons

def _retained_fdef_ids(label: str, bc: bytes, blocked_ops=frozenset(),
                       blocked_all: bool = False):
    """保持命令列内の FDEF ID を証明可能な範囲で抽出する。

    戻り値 (ids, error)。compiler52: 定数スタック模擬
    (_scan_fdef_ids) で証明できる ID を確定とする (直前 PUSH の
    最終オペランドに限らず、定数演算・スタック操作・両枝一致の
    分岐合流で決まる ID を含む)。証明できない FDEF があれば
    error を返しつつ証明済み ids も返す。FDEF バイトが無ければ
    ([], None)。blocked_ops/blocked_all は実行順序上先に定義
    され得る他コンポーネント/Payload の IDEF 再定義である。
    compiler4: 従来は fpgm=keep-append で保持 FDEF が無検査の
    まま新規関数範囲と衝突し得た (無言上書き)。
    """
    if 0x2C not in bc:
        return [], None
    ids, error, _defined, _dynamic = _scan_fdef_ids(
        bc, blocked_ops, blocked_all)
    return ids, f"{label}: {error}" if error is not None else None


def _retained_chunks(font: TTFont, modes: dict[str, str],
                     targets: set[int]):
    """出力に残る既存命令列を (label, bytecode, is_fpgm, gid, name)
    で列挙する。fpgm/prep は gid/name とも None。

    命令列が読めないのに保持される形 (WE_HAVE_INSTRUCTIONS フラグのみ)
    は bytecode=None として証明不能に倒す。
    """
    if modes["fpgm"] != "replace" and "fpgm" in font:
        bc = font["fpgm"].program.getBytecode()
        if bc:
            yield ("fpgm", bc, True, None, None)
    if modes["prep"] != "replace" and "prep" in font:
        bc = font["prep"].program.getBytecode()
        if bc:
            yield ("prep", bc, False, None, None)
    order = font.getGlyphOrder()
    glyf = font["glyf"]
    embedded = _embedded_zero_contour(font)
    for gid, name in enumerate(order):
        if modes["glyph_instr"] == "replace" and gid in targets:
            continue  # 対象グリフの旧命令は破棄される
        if gid in embedded:
            yield (f"glyph {name!r} (gid={gid}, 輪郭数0埋め込み)",
                   embedded[gid][12:], False, gid, name)
            continue
        raw_bc = _raw_glyph_instructions(glyf.glyphs.get(name))
        if raw_bc is not None:
            if raw_bc:
                yield (f"glyph {name!r} (gid={gid})", raw_bc,
                       False, gid, name)
            continue
        glyph = glyf[name]
        bc = glyph.program.getBytecode() \
            if hasattr(glyph, "program") else b""
        if bc:
            yield (f"glyph {name!r} (gid={gid})", bc, False, gid, name)
        elif glyph.isComposite() and glyph.components and any(
                c.flags & 0x0100 for c in glyph.components):
            yield (f"glyph {name!r} (gid={gid})", None, False, gid, name)


def _collect_orphan_references(font: TTFont, plan: "Plan",
                               payload: Payload):
    """孤立参照・FDEF 衝突の原因保持コードを全件列挙する (compiler7)。

    戻り値 (references, fdef_maxima):
    - references: 原因保持コードごとの dict
      {kind: "glyph"|"prep"|"fpgm", gid, name, label,
       categories: ["fpgm"|"cvt"|"storage"|"fdef"|"unprovable"],
       reasons: [str], removable: bool}。
      removable は glyph_instr=replace のグリフであり、空操作
      対象として追加すればその命令列ごと除去できる場合のみ True。
      保持 prep/fpgm や keep/keep-append のグリフは除去では
      解消できないため False。
    - fdef_maxima: [(gid|None, 確定最大FDEF ID)]。自動除去された
      グリフ分を maxFunctionDefs 算定から外すために使う。

    判定範囲は従来の _check_orphan_references と同一であり、
    最初の1件で止めず全件集める点だけが違う。参照の無い保持
    グリフは列挙しない (誤除去防止)。到達可能性は解析しない。
    """
    modes = plan.modes
    fpgm_replaced = modes["fpgm"] == "replace"
    cvt_replaced = modes["cvt"] == "replace"
    # Storage 割当が 0 へ戻るのは fpgm/prep/glyph_instr が全て
    # replace の場合だけである (plan_bases)。既存 maxStorage=0 の
    # keep-append で BaseStorage=0 なのは「戻る」のではなく元々 0 で
    # あり、従来どおり検査対象にしない。
    storage_reset = (
        all(modes[c] == "replace"
            for c in ("fpgm", "prep", "glyph_instr"))
        and (font["maxp"].maxStorage > 0 or payload.new_storage > 0
             or payload.uses_stab))
    scan_active = fpgm_replaced or cvt_replaced or storage_reset
    targets = set(payload.glyph_instr.keys())
    # 保持 prep/glyph 内 FDEF の衝突ガード (compiler4): 新規関数
    # 範囲 [lo, lo+new_functions) と重なる確定ID、または証明不能
    # FDEF (new_functions>0、fpgm 置換時は新規関数が無くても) は
    # 原因として列挙する。範囲外の確定IDは受理し、maxFunctionDefs
    # へ反映する。証明済み ID は証明不能 FDEF が混ざっても宣言
    # 修復用に fdef_maxima へ残す (compiler52)。
    # compiler52: 既存 fpgm 自身も、keep-append で新規関数を足す
    # 場合は証明不能 FDEF があると BaseFDEF が実態より小さく
    # 新規関数と衝突し得るため原因として列挙する (従来は粗い
    # 最大ID走査の値を無検査で使っていた)。新規関数が無い場合の
    # 証明不能分は宣言不足のまま残FAILとする。
    # 他コンポーネント/Payload の IDEF 再定義は実行順序で遮断する:
    # prep は保持/生成 fpgm の IDEF、グリフは保持/生成の全
    # コンポーネント (自身の IDEF は命令列内順序で処理するため
    # 除く) の IDEF が先に定義され得る。保持 fpgm 自身は他
    # コンポーネントより先に実行されるため遮断しない。
    lo = plan.base_fdef if modes["fpgm"] == "keep-append" else 0
    hi = lo + payload.new_functions
    references: list[dict] = []
    fdef_maxima: list[tuple[int | None, int]] = []
    chunks = list(_retained_chunks(font, modes, targets))
    chunk_idef: list[tuple[frozenset, bool]] = []
    for _label, bc, _is_fpgm, _gid, _name in chunks:
        if bc is not None and 0x89 in bc:
            _i, _e, defined, dynamic = _scan_fdef_ids(bc)
            chunk_idef.append((defined, dynamic))
        else:
            chunk_idef.append((frozenset(), False))
    payload_idef: dict[str, tuple[set, bool]] = {
        "fpgm": (set(), False), "prep": (set(), False),
        "glyph": (set(), False)}
    payload_chunks = []
    if modes["fpgm"] != "keep" and payload.fpgm:
        payload_chunks.append(("fpgm", payload.fpgm))
    if modes["prep"] != "keep" and payload.prep:
        payload_chunks.append(("prep", payload.prep))
    if modes["glyph_instr"] != "keep":
        payload_chunks.extend(
            ("glyph", bc) for bc in payload.glyph_instr.values() if bc)
    for kind, bc in payload_chunks:
        if 0x89 not in bc:
            continue
        _i, _e, defined, dynamic = _scan_fdef_ids(bc)
        payload_idef[kind][0].update(defined)
        payload_idef[kind] = (payload_idef[kind][0],
                              payload_idef[kind][1] or dynamic)
    retained_fpgm_idef = next(
        (chunk_idef[n] for n, c in enumerate(chunks) if c[2]),
        (frozenset(), False))
    # compiler130 系統C (性能、結果不変): グリフごとの blocked
    # (他チャンクの IDEF 定義の和集合) を全チャンク走査で作ると
    # チャンク数の二乗になる (DejaVu は保持チャンク約1,100件で
    # Modify 全量の約1割)。opcode ごとの定義チャンク数を数えて
    # おけば、他チャンクの和集合は「2件以上が定義する opcode」
    # と「自チャンク以外だけが定義する opcode」の集合として
    # 同じものが得られる (opcode は高々256種)。動的 IDEF の有無も
    # 件数から同じく決まる。あわせて FDEF バイト (0x2C) の無い
    # 命令列では _retained_fdef_ids が blocked を読まずに
    # ([], None) を返すため、その場合は blocked を作らない。
    # 判定結果・列挙順・文面は不変である。
    idef_counts: dict[int, int] = {}
    idef_dynamic_count = 0
    for defined, dynamic in chunk_idef:
        for op in defined:
            idef_counts[op] = idef_counts.get(op, 0) + 1
        if dynamic:
            idef_dynamic_count += 1
    payload_blocked = (payload_idef["fpgm"][0]
                       | payload_idef["prep"][0]
                       | payload_idef["glyph"][0])
    payload_dynamic = (payload_idef["fpgm"][1]
                       or payload_idef["prep"][1]
                       or payload_idef["glyph"][1])
    for chunk_index, (label, bc, is_fpgm, gid, name) in \
            enumerate(chunks):
        found: list[tuple[str, str]] = []
        if bc is not None and is_fpgm:
            if modes["fpgm"] == "keep-append" \
                    and payload.new_functions > 0:
                _ids, error = _retained_fdef_ids(label, bc)
                if error is not None:
                    found.append(
                        ("fdef", "保持 fpgm の FDEF ID 衝突を"
                                 "証明できない: " + error))
        elif bc is not None:
            if gid is None:                     # prep
                blocked = set(retained_fpgm_idef[0]) \
                    | payload_idef["fpgm"][0]
                blocked_all = retained_fpgm_idef[1] \
                    or payload_idef["fpgm"][1]
            else:                               # glyph
                own_defined, own_dynamic = chunk_idef[chunk_index]
                if 0x2C in bc:
                    # compiler130: 上記の件数から他チャンクの
                    # 和集合と動的 IDEF の有無を同じ値で得る。
                    blocked = {
                        op for op, count in idef_counts.items()
                        if count > 1 or op not in own_defined}
                    blocked |= payload_blocked
                    blocked_all = payload_dynamic or (
                        idef_dynamic_count
                        - (1 if own_dynamic else 0)) > 0
                else:
                    # FDEF バイトが無ければ blocked は読まれない
                    # (_retained_fdef_ids の早期復帰)。
                    blocked = set()
                    blocked_all = False
            ids, error = _retained_fdef_ids(
                label, bc, frozenset(blocked), blocked_all)
            if ids:
                fdef_maxima.append((gid, max(ids)))
            if error is not None:
                if payload.new_functions > 0 or fpgm_replaced:
                    found.append(
                        ("fdef", "保持 FDEF の衝突を証明できない: "
                                 + error))
            colliding = [fid for fid in ids if lo <= fid < hi]
            if colliding:
                found.append(
                    ("fdef",
                     f"保持 FDEF が新規関数範囲と衝突する: {label}: "
                     f"FDEF ID {colliding[0]} が [{lo}, {hi}) 内 "
                     "(対象に含めて除去するか、関数追加をやめること)"))
        if scan_active:
            if bc is None:
                found.append(
                    ("unprovable",
                     f"{label}: WE_HAVE_INSTRUCTIONS があるが"
                     "命令列が読めないため証明できない"))
            else:
                found.extend(_scan_retained_chunk(
                    label, bc, is_fpgm=is_fpgm,
                    fpgm_replaced=fpgm_replaced,
                    cvt_replaced=cvt_replaced,
                    storage_reset=storage_reset))
        if not found:
            continue
        kind = "fpgm" if is_fpgm else ("prep" if gid is None
                                       else "glyph")
        references.append({
            "kind": kind,
            "gid": gid,
            "name": name,
            "label": label,
            "categories": [c for c, _r in found],
            "reasons": [r for _c, r in found],
            "removable": kind == "glyph"
                         and modes["glyph_instr"] == "replace",
        })
    return references, fdef_maxima


def list_orphan_references(font: TTFont, config: ModifyConfig,
                           payload: Payload | None = None) -> list[dict]:
    """Replace 時の孤立参照原因を全件列挙する公開 API (compiler7)。

    payload 省略時は対象グリフなし・新規資源なしとして列挙する
    (Storage 割当リセット判定は既存 maxStorage のみで決まる)。
    実際の生成では対象・新規関数数等で結果が変わるため、正確な
    列挙は生成時の payload を渡すか、TH073 の references 属性 /
    CLI --list-references を使うこと。フォントは変更しない。
    """
    if payload is None:
        payload = Payload()
    plan = plan_bases(font, config, payload.uses_stab)
    references, _maxima = _collect_orphan_references(font, plan, payload)
    return references


def glyphs_config_snippet(gids) -> str:
    """[[modify.glyphs]] へ貼れる対象指定スニペット (gid 指定)。"""
    lines: list[str] = []
    for gid in sorted(set(gids)):
        lines.append("[[modify.glyphs]]")
        lines.append(f"gid = {gid}")
    return "\n".join(lines)


def _check_orphan_references(font: TTFont, plan: "Plan",
                             payload: Payload,
                             auto_remove: bool = False) -> None:
    """Replace 時の孤立参照を静的証明し、証明できなければ TH073。

    原因保持コードは全件列挙し、TH073 の references 属性へ付ける
    (compiler7)。auto_remove (明示オプトイン) の場合に限り、
    原因が全て除去可能な参照グリフであるときにそれらを空操作
    対象として payload へ自動追加し、payload.auto_removed_gids
    へ記録する。解消できない原因 (保持 prep/fpgm、keep 系の
    グリフ等) が混ざる場合は部分除去せず TH073 で止める。
    参照命令自体の書き換えは行わない。
    """
    references, fdef_maxima = _collect_orphan_references(
        font, plan, payload)
    if references:
        removable = [r["gid"] for r in references if r["removable"]]
        unfixable = [r for r in references if not r["removable"]]
        if auto_remove and not unfixable:
            for gid in removable:
                payload.glyph_instr.setdefault(gid, b"")
            payload.auto_removed_gids = sorted(
                set(payload.auto_removed_gids) | set(removable))
        else:
            first = references[0]["reasons"][0]
            glyph_refs = [r for r in references if r["kind"] == "glyph"]
            detail = f"全{len(references)}件"
            if glyph_refs:
                detail += f"、参照グリフ{len(glyph_refs)}件"
            others = [r["kind"] for r in references
                      if r["kind"] != "glyph"]
            if others:
                detail += "、保持" + "/".join(sorted(set(others)))
            hint = (" (参照する全グリフを対象に含めるか、"
                    "Keep+Append を使うこと)")
            if auto_remove and unfixable:
                hint = (" (自動除去では解消できない保持コードが"
                        "含まれるため自動除去は行っていない。"
                        "参照する全グリフを対象に含めるか、"
                        "Keep+Append を使うこと)")
            raise ModifyError(
                TH073,
                "Replace 時の孤立参照を証明できない: " + first
                + f" ({detail})" + hint,
                references=references,
                target_gids=sorted(payload.glyph_instr.keys()))
    removed = set(payload.auto_removed_gids)
    payload.retained_max_fdef = max(
        [fid for gid, fid in fdef_maxima if gid not in removed],
        default=-1)

# --- 保持コードの定数資源要求 (compiler50) ---------------------------------
#
# 資源計上の対称性監査の続き。compiler48 maxZones・49 fpgm=keep の
# maxFunctionDefs と同形に、保持コードの実使用が宣言値を超える破損
# 入力が素通しされていた (実測: RS[100] を含む保持 prep に
# maxStorage=1、RCVT[100] に cvt 1件/テーブル無し、IDEF 1件に
# maxInstructionDefs=0、ピーク50の保持 prep に maxStackElements=1
# のいずれも受理・生成され、宣言が実態より小さいまま出力された)。
# Storage/CVT は宣言だけでなく割当ベース (BaseStorage/BaseCVT) も
# 宣言値から決まるため、新規割当が保持スロット/エントリへ重なり
# 得た。ここでは定数添字で証明できる範囲だけを数え、ベースと宣言
# を実態まで上げる。宣言が実態以上の正常入力では何も変わらない
# (生成バイト不変)。動的添字・負添字・65,535以上の定数添字、
# 警告付きスタックピークは証明できないため残FAILとする。
#
# compiler51: 保持 Zone 0 点 (maxTwilightPoints) も同形だった
# (実測: SZP2=0 + GC 点100 を含む保持 prep/glyph/fpgm に
# maxTwilightPoints=0・maxZones=1 でも受理・生成され宣言は
# 0/1 のままだった)。保持命令列内で明示 SZP* により該当
# Zone レジスタが 0 と証明でき、点番号 (直接ポップ引数・
# 定数 loop の点群・DELTAP・追跡中 RP 間接参照) が非負定数
# の場合だけを数えて出力宣言を実態まで上げる。入口 ZP/RP/
# loop は仮定せず未知とし、呼出・ジャンプ・分岐合流で証明が
# 切れる形、動的点番号、他コンポーネント/Payload の IDEF で
# 再定義され得る opcode は数えない (残FAIL)。宣言が実態以上
# の正常入力では不変で、診断追加は無い。
#
# compiler53: この走査の定数畳み込みが FDEF ID 証明
# (_scan_fdef_ids、compiler52) より狭く (ADD/SUB/MAX/MIN・
# ABS/NEG のみ)、分岐合流でも stack を捨てていたため、exact
# MUL/DIV・FLOOR/CEILING・比較/論理・NOT 由来、両枝一致・
# 分岐前 PUSH 由来の Storage/CVT 添字・Zone 0 点番号が宣言へ
# 反映されず素通しした (実測: PUSH 100,64; MUL; RS の保持
# prep に maxStorage=1、両枝 PUSH 100 の RS に同宣言1、
# MUL 由来 RCVT[100] に cvt 1件、SZP2=0+MUL 由来 GC 点100 に
# maxTwilightPoints=0 のいずれも受理・生成され宣言不足のまま
# だった)。畳み込みを _fold_binary/_fold_unary へ一本化して
# 両走査で共用し、分岐合流は状態に加えて stack も両枝一致分
# だけ保持する。SZP/SLOOP/SRP 値と IDEF opcode も同じ畳み込み
# で証明できるようになる (IDEF opcode が確定すれば他命令列の
# Zone 0 計上は全面停止でなく当該 opcode の遮断だけになる)。
# 非 exact MUL/DIV・ODD/EVEN・ROUND/NROUND・動的値・両枝
# 不一致・深さ不一致合流は従来どおり数えない (残FAIL)。
#
# compiler54: 生成側 asm/raw 解析 (compiler41-45) が証明区間
# [lo, hi] を持つのに保持側だけが exact のみだったため、上界
# だけ証明できる添字・点番号 (両枝不一致 100/99 の合流、
# ODD/EVEN [0,1]、MIN(MPPEM,100)、MIN(ROUND[..],100) 等の
# クランプ、非 exact MUL/DIV の商範囲) と単点区間の
# SZP/SLOOP/SRP/IDEF opcode が宣言へ反映されず素通しした
# (実測: いずれも要求量0)。スタック要素を証明区間とし
# (規則は _interval_fixed、FDEF ID 証明と共用)、要求量は
# 証明済み上界で数える。ZP は明示 SZP* で証明できる可能集合
# ({0}・{1}・{0,1})、RP/loop は証明済み有限上界を追跡し、
# 分岐合流は可能集合の和集合・上界の最大とする (片枝のみの
# SZP2=0 や両枝 0/1 でも Zone 0 参照を数える。入口・呼出・
# ジャンプ越しの状態は従来どおり数えない)。loop 消費命令の
# 後は loop=1 へ戻ることが証明できるため、未知 loop の消費
# 後でも次の点群を数える。ROUND/NROUND 自体・上界の証明
# できない動的値・深さ不一致合流は従来どおり数えない。

# 定数資源走査の対象 opcode が命令列に現れるかの高速ゲート。
# MIRP (0xE0..0xFF) は最大バイトで見る。
_RESOURCE_OPS = (0x42, 0x43,                    # WS, RS
                 0x3E, 0x3F, 0x44, 0x45, 0x70,  # MIAP, WCVTP, RCVT, WCVTF
                 0x73, 0x74, 0x75,              # DELTAC1-3
                 0x13, 0x14, 0x15, 0x16,        # SZP0/1/2, SZPS (Zone 0)
                 0x89)                          # IDEF

# 固定スタック効果 (pops, pushes)。特殊命令 (PUSH 系・分岐・呼出・
# loop 系・CLEAR/DUP/SWAP/ROLL/CINDEX/MINDEX/DEPTH・FDEF/IDEF・
# DELTA 系) は走査側で個別処理し、ここには入れない。
_CONST_EFFECT: dict[int, tuple[int, int]] = {}
for _op in (0x06, 0x07, 0x08, 0x09, 0x0A, 0x0B, 0x27, 0x3A, 0x3B,
            0x48, 0x81, 0x82, 0x86, 0x87, 0x8E):
    _CONST_EFFECT[_op] = (2, 0)
_CONST_EFFECT[0x0F] = (5, 0)                    # ISECT
for _op in (0x10, 0x11, 0x12, 0x13, 0x14, 0x15, 0x16, 0x17, 0x1A,
            0x1D, 0x1E, 0x1F, 0x21, 0x29, 0x2E, 0x2F, 0x34, 0x35,
            0x36, 0x37, 0x5E, 0x5F, 0x76, 0x77, 0x7E, 0x7F, 0x85,
            0x8D):
    _CONST_EFFECT[_op] = (1, 0)
for _op in (0x00, 0x01, 0x02, 0x03, 0x04, 0x05, 0x0E, 0x18, 0x19,
            0x30, 0x31, 0x3D, 0x4D, 0x4E, 0x7A, 0x7C, 0x7D):
    _CONST_EFFECT[_op] = (0, 0)
for _op in (0x46, 0x47, 0x88):                  # GC, GETINFO
    _CONST_EFFECT[_op] = (1, 1)
for _op in (0x49, 0x4A):                        # MD
    _CONST_EFFECT[_op] = (2, 1)
for _op in (0x4B, 0x4C):                        # MPPEM, MPS
    _CONST_EFFECT[_op] = (0, 1)
for _op in (0x0C, 0x0D):                        # GPV, GFV
    _CONST_EFFECT[_op] = (0, 2)
for _op in range(0xC0, 0xE0):                   # MDRP
    _CONST_EFFECT[_op] = (1, 0)
# 二項・単項演算は定数畳み込み対象を除き (pops, 1) で未知化する。
for _op in (0x50, 0x51, 0x52, 0x53, 0x54, 0x55, 0x5A, 0x5B,
            0x62, 0x63):
    _CONST_EFFECT[_op] = (2, 1)
for _op in (0x56, 0x57, 0x5C, 0x66, 0x67, 0x68, 0x69, 0x6A, 0x6B,
            0x6C, 0x6D, 0x6E, 0x6F):
    _CONST_EFFECT[_op] = (1, 1)

# 資源参照 opcode -> 添字のスタック位置 (頂上から数えた負添字)。
_STORAGE_INDEX_POS = {0x42: -2, 0x43: -1}       # WS, RS
_CVT_INDEX_POS = {0x3E: -1, 0x3F: -1,          # MIAP[0/1] ([point, cvt])
                  0x44: -2, 0x70: -2,          # WCVTP, WCVTF ([index, value])
                  0x45: -1}                    # RCVT
_DELTA_CVT_OPS = {0x73, 0x74, 0x75}             # DELTAC1-3
_DELTA_POINT_OPS = {0x5D, 0x71, 0x72}           # DELTAP1-3
_LOOP_OPS = {0x32, 0x33, 0x38, 0x39, 0x3C, 0x80}  # SHP/SHPIX/IP/ALIGNRP/FLIPPT
# 直接点参照 opcode -> ((頂上からのスタック位置, Zone レジスタ), ...)。
# 対応は仕様5.2節3項 (compiler40 の生成側表と同一)。MIAP/MIRP は
# CVT 参照分岐、DELTAP・loop 点群・FLIPRGON/OFF は個別処理する。
_POINT_ZONE_OPS: dict[int, tuple[tuple[int, int], ...]] = {
    0x0F: ((-1, 0), (-2, 0), (-3, 1), (-4, 1), (-5, 2)),  # ISECT
    0x27: ((-1, 0), (-2, 1)),                  # ALIGNPTS
    0x29: ((-1, 0),),                          # UTP
    0x2E: ((-1, 0),), 0x2F: ((-1, 0),),        # MDAP
    0x3A: ((-2, 1),), 0x3B: ((-2, 1),),        # MSIRP
    0x46: ((-1, 2),), 0x47: ((-1, 2),),        # GC
    0x48: ((-2, 2),),                          # SCFS
    0x49: ((-1, 1), (-2, 0)),                  # MD
    0x4A: ((-1, 1), (-2, 0)),
    0x86: ((-1, 2), (-2, 1)),                  # SDPVTL
    0x87: ((-1, 2), (-2, 1)),
}
for _op in (0x06, 0x07, 0x08, 0x09):           # SPVTL / SFVTL
    _POINT_ZONE_OPS[_op] = ((-1, 2), (-2, 1))
for _op in range(0xC0, 0xE0):                   # MDRP
    _POINT_ZONE_OPS[_op] = ((-1, 1),)
# 意味が確定しない opcode は走査を止める (そこまでの要求は数える)。
_CONST_STOP_OPS = ({0x28, 0x4F, 0x7B, 0x83, 0x84, 0x8F, 0x90}
                   | set(range(0x92, 0xB0)))


def _scan_constant_resources_uncached(
        bc: bytes, twilight_blocked_ops=frozenset(),
        twilight_blocked_all: bool = False,
) -> tuple[int, int, int, int, frozenset, bool]:
    """命令列の資源要求。

    戻り値は (storage_req, cvt_req, idef_count, twilight_req,
    idef_defined_ops, idef_dynamic)。証明区間スタックを模擬し、
    WS/RS・CVT 参照・MIRP・DELTAC の添字上界と IDEF の個数を
    数える (compiler50/54)。あわせて ZP0/1/2 の可能集合・
    RP0/1/2・loop の証明済み上界・平坦丸めモードを追跡し、
    明示 SZP* で Zone レジスタが 0 になり得ると証明でき
    点番号上界が証明できる Zone 0 参照だけを twilight_req へ
    数える (compiler51/54。入口状態は仮定せず未知。呼出・
    ジャンプ・再定義 opcode の実行で証明が切れた状態は
    未知化し、分岐合流は可能集合の和集合・上界の最大とする。
    FDEF/IDEF 本体は入口未知の新セグメントとして走査し、
    定義自体は外側状態を変えない)。証明できない形 (上界の
    証明できない動的添字/点番号、未知化したスタック、予約
    opcode 以後、他コンポーネント等の IDEF で再定義され得る
    opcode) は数えずに落とす (過小側のみ)。要求量は上界+1 を
    65,535 で頭打ちとする (それ以上は uint16 宣言では賄えず
    残FAIL)。
    idef_defined_ops は定数 opcode の IDEF 定義集合、
    idef_dynamic は動的 opcode の IDEF・PUSH 系/IDEF 自体の
    再定義・走査打ち切り後に残る IDEF の有無で、呼出側が
    他命令列の Zone 0 計上を止めるために使う。
    compiler53: 定数畳み込みは FDEF ID 証明と共用の
    _fold_binary/_fold_unary (exact MUL/DIV・FLOOR/CEILING・
    比較/論理・NOT を含む) で、分岐合流では状態に加えて
    stack も両枝一致分だけ保持する。
    compiler54: スタック要素は証明区間 (_interval_fixed、
    FDEF ID 証明と共用) で、分岐合流は区間和集合、状態は
    ZP 可能集合の和集合と RP/loop 上界の最大で合流する。
    compiler55: 単点オフセットの前方ジャンプは着地で状態を
    合流 (条件ジャンプ) / 置換 (JMPR・証明済み条件で跳ぶ側
    だけ) し、証明済み条件で跳ばないジャンプと証明済み条件の
    IF は到達不能枝を合流から外す。後方・非単点・範囲外
    オフセット、構造を跨ぐ着地は従来どおり数えない。
    """
    if not bc or (max(bc) < 0xE0
                  and not any(op in bc for op in _RESOURCE_OPS)):
        return (0, 0, 0, 0, frozenset(), False)
    storage_req = cvt_req = idef_count = twilight_req = 0
    stack: list[tuple] = []                     # 証明区間の列
    # FDEF/IDEF 本体へ入る前の (stack, 状態, IF フレーム) 退避。
    saved: list[tuple] = []
    defined: set[int] = set()
    idef_dynamic = False
    # 証明状態 (compiler54)。入口は仮定せず未知とする。
    # zp は明示 SZP* で証明できる可能集合 (空集合は未知・
    # 0/1 のどちらとも証明できない状態で、Zone 0 計上しない)。
    # rp_hi/loop_hi は証明済み有限上界の最大 (None は数えられる
    # 上界が無い状態)。要求量は最大値の計上なので、片枝でだけ
    # 証明できる上界も合流後に残してよい。
    zp: list[frozenset] = [frozenset()] * 3
    rp_hi: list[int | None] = [None, None, None]
    loop_hi: int | None = None
    round_mode: str | None = None
    # IF フレーム: [入口状態, then 出口状態 (ELSE 前は None),
    # 入口 stack, then 出口 stack (ELSE 前は None)]。
    # compiler53: 状態だけでなく stack も両枝合流する (従来は
    # ELSE/EIF で stack を捨てていたため、両枝で同じ添字・点番号を
    # 積む形や分岐前に積んだ添字を分岐後に使う形を数えられず
    # 宣言不足のまま素通しした。FDEF ID 証明の合流と同形)。
    # compiler54: 合流は区間和集合・ZP 可能集合の和集合・
    # RP/loop 上界の最大とする。
    if_frames: list[list] = []
    # 動的 IDEF 以後は標準 opcode の意味が証明できないため
    # Zone 0 計上を止める (Storage/CVT 計上は従来どおり)。
    twilight_dead = twilight_blocked_all
    # compiler55: 前方ジャンプ合流待ち (FDEF ID 証明と同形)。
    # target pc -> [(排他か, stack, 状態, defined, twilight_dead,
    # idef_dynamic, saved, if_frames)]。
    pending: dict[int, list[tuple]] = {}

    def unreachable() -> bool:
        return any(e[0] for es in pending.values() for e in es)

    def record(req: int, iv) -> int:
        hi = iv[1]
        if hi is not None and hi >= 0:
            return min(65535, max(req, hi + 1))
        return req

    def pad(n: int) -> None:
        if len(stack) < n:
            stack[:0] = [_UNKNOWN_IV] * (n - len(stack))

    def snapshot():
        return (list(zp), list(rp_hi), loop_hi, round_mode)

    def restore(snap) -> None:
        nonlocal loop_hi, round_mode
        zp[:] = snap[0]
        rp_hi[:] = snap[1]
        loop_hi = snap[2]
        round_mode = snap[3]

    def invalidate() -> None:
        nonlocal loop_hi, round_mode
        zp[:] = [frozenset()] * 3
        rp_hi[:] = [None, None, None]
        loop_hi = None
        round_mode = None

    def count_point(zone: int, iv) -> None:
        nonlocal twilight_req
        if 0 in zp[zone]:
            twilight_req = record(twilight_req, iv)

    def count_rp(zone: int, index: int) -> None:
        if rp_hi[index] is not None:
            count_point(zone, (None, rp_hi[index]))

    def zp_possible(iv) -> frozenset:
        # 区間が [0, 1] 内に収まる場合だけ可能集合を証明する。
        # 未知・範囲外を含む値は未知 (空集合) とし計上しない。
        lo, hi = iv
        if lo is not None and hi is not None and 0 <= lo and hi <= 1:
            return frozenset(v for v in (0, 1) if lo <= v <= hi)
        return frozenset()

    i = 0
    while i < len(bc):
        if pending:
            for t in [t for t in pending if t < i]:
                del pending[t]      # 境界でない着地は残FAIL
            for entry in pending.pop(i, []):
                (excl, p_stack, p_snap, p_defined, p_dead,
                 p_dyn, p_saved, p_frames) = entry
                if excl:
                    stack = list(p_stack)
                    restore(p_snap)
                    defined = set(p_defined)
                    twilight_dead = p_dead
                    idef_dynamic = p_dyn
                    saved = list(p_saved)
                    if_frames = list(p_frames)
                elif len(saved) != len(p_saved) \
                        or len(if_frames) != len(p_frames) \
                        or defined != p_defined \
                        or twilight_dead != p_dead:
                    stack.clear()
                    invalidate()
                else:
                    cur = snapshot()
                    for q in range(3):
                        zp[q] = p_snap[0][q] | cur[0][q]
                        his = [v for v in (p_snap[1][q], cur[1][q])
                               if v is not None]
                        rp_hi[q] = max(his) if his else None
                    his = [v for v in (p_snap[2], cur[2])
                           if v is not None]
                    loop_hi = max(his) if his else None
                    round_mode = p_snap[3] \
                        if p_snap[3] == cur[3] else None
                    stack = [_iv_union(a, b) for a, b
                             in zip(p_stack, stack)] \
                        if len(p_stack) == len(stack) else []
        op = bc[i]
        i += 1
        if 0xB0 <= op <= 0xB7:                  # PUSHB[n]
            n = op - 0xAF
            if i + n > len(bc):
                idef_dynamic = idef_dynamic or 0x89 in bc[i:]
                break
            stack.extend((v, v) for v in bc[i:i + n])
            i += n
            continue
        if 0xB8 <= op <= 0xBF:                  # PUSHW[n]
            n = op - 0xB7
            if i + 2 * n > len(bc):
                idef_dynamic = idef_dynamic or 0x89 in bc[i:]
                break
            for k in range(n):
                v = struct.unpack(
                    ">h", bc[i + 2 * k:i + 2 * k + 2])[0]
                stack.append((v, v))
            i += 2 * n
            continue
        if op in (0x40, 0x41):                  # NPUSHB / NPUSHW
            if i >= len(bc):
                break
            n = bc[i]
            i += 1
            size = n if op == 0x40 else 2 * n
            if i + size > len(bc):
                idef_dynamic = idef_dynamic or 0x89 in bc[i:]
                break
            if op == 0x40:
                stack.extend((v, v) for v in bc[i:i + n])
            else:
                for k in range(n):
                    v = struct.unpack(
                        ">h", bc[i + 2 * k:i + 2 * k + 2])[0]
                    stack.append((v, v))
            i += size
            continue
        # 他コンポーネント等の IDEF で再定義され得る opcode は
        # 標準の意味を証明できないため Zone 0 計上・状態更新を
        # せず状態を未知化する (Storage/CVT 計上は従来どおり)。
        blocked = twilight_dead or op in twilight_blocked_ops
        if op in defined:
            # 同一命令列内で IDEF 再定義された opcode は効果不明。
            stack.clear()
            invalidate()
            continue
        if op in _CONST_STOP_OPS:
            idef_dynamic = idef_dynamic or 0x89 in bc[i:]
            break
        if op == 0x89:                          # IDEF
            idef_count += 1
            pad(1)
            opcode = _iv_exact(stack.pop())
            if opcode is None:
                idef_dynamic = True
                twilight_dead = True
            elif opcode in (0x40, 0x41, 0x89) \
                    or 0xB0 <= opcode <= 0xBF:
                # PUSH 系・IDEF 自体の再定義は以後の復号が
                # 確定しないため走査を止める。
                idef_dynamic = True
                break
            else:
                defined.add(opcode)
            saved.append((stack, snapshot(), if_frames))
            stack = []
            if_frames = []
            invalidate()
            continue
        if op == 0x2C:                          # FDEF
            pad(1)
            stack.pop()
            saved.append((stack, snapshot(), if_frames))
            stack = []
            if_frames = []
            invalidate()
            continue
        if op == 0x2D:                          # ENDF
            if saved:
                stack, snap, if_frames = saved.pop()
                restore(snap)
            else:
                stack = []
                if_frames = []
                invalidate()
            continue
        if op in _STORAGE_INDEX_POS:
            pos = _STORAGE_INDEX_POS[op]
            pad(-pos)
            storage_req = record(storage_req, stack[pos])
            pops, pushes = (2, 0) if op == 0x42 else (1, 1)
            del stack[len(stack) - pops:]
            stack.extend([_UNKNOWN_IV] * pushes)
            if blocked:
                invalidate()
            continue
        if op in _CVT_INDEX_POS or op >= 0xE0:  # CVT 参照 / MIRP ([point, cvt])
            pos = _CVT_INDEX_POS.get(op, -1)
            pad(-pos)
            cvt_req = record(cvt_req, stack[pos])
            if not blocked and (op in (0x3E, 0x3F) or op >= 0xE0):
                # MIAP 点は ZP0、MIRP 点は ZP1 (どちらも第2ポップ)。
                # MIRP/MSIRP/MDRP は RP0 を ZP0 で間接参照する。
                pad(2)
                point = stack[-2]
                if op >= 0xE0:                  # MIRP
                    count_point(1, point)
                    count_rp(0, 0)
                    rp_hi[1] = rp_hi[0]
                    rp_hi[2] = point[1]
                    if op & 0x10:
                        rp_hi[0] = point[1]
                else:                           # MIAP
                    count_point(0, point)
                    rp_hi[0] = rp_hi[1] = point[1]
            pops, pushes = (1, 1) if op == 0x45 else (2, 0)
            del stack[len(stack) - pops:]
            stack.extend([_UNKNOWN_IV] * pushes)
            if blocked:
                invalidate()
            continue
        if op in _DELTA_CVT_OPS or op in _DELTA_POINT_OPS:
            # 頂上が件数 k、その下に (引数, 添字) が k 組
            # (compiler46 の DELTAC 順序と同一)。
            pad(1)
            k = _iv_exact(stack[-1])
            if k is None or k < 0 or len(stack) < 2 * k + 1:
                stack.clear()
                invalidate()
                continue
            if op in _DELTA_CVT_OPS:
                for j in range(k):
                    cvt_req = record(cvt_req, stack[-2 - 2 * j])
            elif not blocked:
                # DELTAP の pt_i は ZP0 直接参照 (仕様5.2節3項)。
                for j in range(k):
                    count_point(0, stack[-2 - 2 * j])
            del stack[len(stack) - (2 * k + 1):]
            if blocked:
                invalidate()
            continue
        if op in _BINARY_FOLD_OPS:
            # 二項演算の区間更新 (compiler54。exact は単点区間と
            # して従来の畳み込みと一致し、非 exact MUL/DIV・
            # クランプ・分岐合流由来の上界も保持する)。
            pad(2)
            b, a = stack.pop(), stack.pop()
            stack.append(_interval_fixed(op, a, b))
            if blocked:
                invalidate()
            continue
        if op in _UNARY_INTERVAL_OPS:
            # NOT/ABS/NEG/FLOOR/CEILING・ODD/EVEN の区間更新。
            pad(1)
            stack.append(_interval_fixed(
                op, stack.pop(), round_mode=round_mode))
            if blocked:
                invalidate()
            continue
        if 0x68 <= op <= 0x6F:                  # ROUND/NROUND: 未証明
            pad(1)
            stack[-1] = _UNKNOWN_IV
            if blocked:
                invalidate()
            continue
        if op == 0x20:                          # DUP
            pad(1)
            stack.append(stack[-1])
            if blocked:
                invalidate()
            continue
        if op == 0x22:                          # CLEAR
            stack.clear()
            if blocked:
                invalidate()
            continue
        if op == 0x23:                          # SWAP
            pad(2)
            stack[-1], stack[-2] = stack[-2], stack[-1]
            if blocked:
                invalidate()
            continue
        if op == 0x24:                          # DEPTH
            stack.append(_UNKNOWN_IV)
            if blocked:
                invalidate()
            continue
        if op == 0x25:                          # CINDEX
            pad(1)
            klo, khi = stack[-1]
            if klo is not None and khi is not None \
                    and 1 <= klo <= khi < len(stack):
                cand = stack[-1 - klo]
                for k in range(klo + 1, khi + 1):
                    cand = _iv_union(cand, stack[-1 - k])
                stack[-1] = cand
            else:
                stack[-1] = _UNKNOWN_IV
            if blocked:
                invalidate()
            continue
        if op == 0x26:                          # MINDEX
            pad(1)
            k = _iv_exact(stack.pop())
            if k is not None and 1 <= k <= len(stack):
                stack.append(stack.pop(len(stack) - k))
            else:
                stack.clear()
            if blocked:
                invalidate()
            continue
        if op == 0x8A:                          # ROLL
            pad(3)
            stack[-3], stack[-2], stack[-1] = \
                stack[-2], stack[-1], stack[-3]
            if blocked:
                invalidate()
            continue
        if op == 0x58:                          # IF (cond を pop)
            pad(1)
            can_t, can_f = _cond_possible(stack.pop())
            if blocked:
                invalidate()
            else:
                if_frames.append([snapshot(), None, list(stack),
                                  None, can_t, can_f])
            continue
        if op == 0x1B:                          # ELSE
            if not blocked and if_frames \
                    and if_frames[-1][1] is None:
                if_frames[-1][1] = snapshot()
                if_frames[-1][3] = list(stack)
                restore(if_frames[-1][0])
                stack = list(if_frames[-1][2])
            else:
                stack.clear()
                invalidate()
            continue
        if op == 0x59:                          # EIF: 区間・可能集合で合流
            if not blocked and if_frames:
                (entry, then_exit, entry_stack, then_stack,
                 can_t, can_f) = if_frames.pop()
                if not can_t and then_exit is None:
                    # compiler55: 証明済み偽・ELSE無しは入口状態。
                    restore(entry)
                    stack = list(entry_stack)
                    continue
                if not can_f and then_exit is not None:
                    # 証明済み真は then 出口だけ (else は到達不能)。
                    restore(then_exit)
                    stack = list(then_stack)
                    continue
                if not (can_t and can_f):
                    # 証明済み真・ELSE無し / 証明済み偽・ELSE有りは
                    # 現在状態が唯一の出口。
                    continue
                then_snap = then_exit if then_exit is not None \
                    else entry
                then_stk = then_stack if then_stack is not None \
                    else entry_stack
                else_snap = snapshot()
                for q in range(3):
                    zp[q] = then_snap[0][q] | else_snap[0][q]
                    his = [v for v in (then_snap[1][q],
                                       else_snap[1][q])
                           if v is not None]
                    rp_hi[q] = max(his) if his else None
                his = [v for v in (then_snap[2], else_snap[2])
                       if v is not None]
                loop_hi = max(his) if his else None
                round_mode = then_snap[3] \
                    if then_snap[3] == else_snap[3] else None
                # 深さが両枝で一致する場合だけ要素ごとに区間
                # 和集合で合流し、一致しない場合は深さ自体が
                # 未知として捨てる (以後の PUSH 分だけが証明
                # できる)。
                stack = [_iv_union(a, b)
                         for a, b in zip(then_stk, stack)] \
                    if len(then_stk) == len(stack) else []
            else:
                stack.clear()
                invalidate()
            continue
        if op in _LOOP_OPS:
            # loop 点群は ZP2 (SHP/IP/SHPIX)・ZP1 (ALIGNRP)・
            # ZP0 (FLIPPT)。証明済み loop 上界がある場合だけ
            # 点群 (頂上から上界個) と RP 間接参照を数える。
            # 消費後は loop=1 へ戻るため、未知 loop の消費後
            # でも次の点群は数えられる (compiler54。入口 loop
            # 自体は仮定しない)。スタックは従来どおり未知化する。
            if blocked:
                invalidate()
            else:
                if loop_hi is not None and loop_hi >= 1:
                    if op == 0x33:              # SHP[1]: RP1 in ZP0
                        count_rp(0, 1)
                    elif op == 0x32:            # SHP[0]: RP2 in ZP1
                        count_rp(1, 2)
                    elif op == 0x39:            # IP: 両方
                        count_rp(0, 1)
                        count_rp(1, 2)
                    elif op == 0x3C:            # ALIGNRP: RP0 in ZP0
                        count_rp(0, 0)
                    zone = 1 if op == 0x3C else 0 if op == 0x80 else 2
                    extra = 1 if op == 0x38 else 0  # SHPIX 変位が頂上
                    # 追跡できている点だけが数えられる (不足分は
                    # 入口由来で未知)。上界が大きくても走査量は
                    # 追跡長で抑える。
                    avail = max(0, len(stack) - extra)
                    for j in range(min(loop_hi, avail)):
                        count_point(zone, stack[-1 - extra - j])
                loop_hi = 1
            stack.clear()
            continue
        if op in (0x1C, 0x78, 0x79):
            # compiler55: 単点オフセットの前方ジャンプは着地で
            # 状態を合流 (条件) / 置換 (JMPR・証明済み条件) し、
            # 証明済み条件で跳ばない場合は状態を保つ。オフセット
            # はジャンプ命令自体の pc 相対 (stackpeak と同一規約)。
            # 後方・非単点・範囲外・再定義され得るジャンプは
            # 従来どおり未知化する。跳び越された区間の資源計上は
            # 従来どおり線形走査分を残す (安全側の過大計上)。
            pc = i - 1
            if blocked:
                stack.clear()
                invalidate()
                continue
            if op == 0x1C:
                pad(1)
                off = _iv_exact(stack.pop())
                take, fall = True, False
            else:
                pad(2)
                cond = stack.pop()
                off = _iv_exact(stack.pop())
                can_t, can_f = _cond_possible(cond)
                take = can_t if op == 0x78 else can_f
                fall = can_f if op == 0x78 else can_t
            if not take:
                continue            # 証明済み fallthrough
            target = pc + off if off is not None else None
            if target is not None and pc < target <= len(bc) \
                    and not unreachable() \
                    and (fall or not pending):
                pending.setdefault(target, []).append(
                    (not fall, list(stack), snapshot(),
                     frozenset(defined), twilight_dead,
                     idef_dynamic, list(saved), list(if_frames)))
                if not fall:
                    stack.clear()
                    invalidate()
                continue
            stack.clear()
            invalidate()
            continue
        if op in (0x2A, 0x2B, 0x91):
            # 呼出・GETVARIATION は深度も値も状態も確定しない
            # ため未知化する (要求は数えない)。
            stack.clear()
            invalidate()
            continue
        effect = _CONST_EFFECT.get(op)
        if effect is None:
            idef_dynamic = idef_dynamic or 0x89 in bc[i:]
            break
        pops, pushes = effect
        pad(pops)
        if blocked:
            invalidate()
        elif op in (0x10, 0x11, 0x12):          # SRP0/1/2 (代入のみ)
            rp_hi[op - 0x10] = stack[-1][1]
        elif op in (0x13, 0x14, 0x15):          # SZP0/1/2
            zp[op - 0x13] = zp_possible(stack[-1])
        elif op == 0x16:                        # SZPS
            poss = zp_possible(stack[-1])
            zp[:] = [poss, poss, poss]
        elif op == 0x17:                        # SLOOP
            hi = stack[-1][1]
            loop_hi = hi if hi is not None and hi >= 1 else None
        elif op in (0x81, 0x82):                # FLIPRGON/OFF (ZP0 範囲)
            lo_iv, hi_iv = stack[-2], stack[-1]
            if hi_iv[1] is not None and lo_iv[0] is not None \
                    and lo_iv[0] <= hi_iv[1]:
                count_point(0, hi_iv)
        elif op in (0x34, 0x35, 0x36, 0x37):    # SHC/SHZ: RP 間接のみ
            if op & 1:
                count_rp(0, 1)
            else:
                count_rp(1, 2)
        else:
            for pos, zone in _POINT_ZONE_OPS.get(op, ()):
                count_point(zone, stack[pos])
            if op in (0x2E, 0x2F):              # MDAP: RP0=RP1=点
                rp_hi[0] = rp_hi[1] = stack[-1][1]
            elif 0xC0 <= op <= 0xDF or op in (0x3A, 0x3B):
                # MDRP/MSIRP: RP0 を ZP0 で間接参照後、
                # RP1=旧RP0・RP2=点 (MDRP ビット4/MSIRP[1] で
                # RP0=点も更新)。
                count_rp(0, 0)
                point = stack[-1] if op >= 0xC0 else stack[-2]
                rp_hi[1] = rp_hi[0]
                rp_hi[2] = point[1]
                if (op >= 0xC0 and op & 0x10) or op == 0x3B:
                    rp_hi[0] = point[1]
        if not blocked:
            if op in _ROUND_MODES:
                round_mode = _ROUND_MODES[op]
            elif op in (0x76, 0x77):            # SROUND/S45ROUND
                round_mode = None
        if pops:
            del stack[len(stack) - pops:]
        # MPPEM は下界 0 のみ証明できる (仕様7.3.4節1項)。
        stack.extend([(0, None)] if op == 0x4B
                     else [_UNKNOWN_IV] * pushes)
    return (storage_req, cvt_req, idef_count, twilight_req,
            frozenset(defined), idef_dynamic)


def _scan_constant_resources(
        bc: bytes, twilight_blocked_ops=frozenset(),
        twilight_blocked_all: bool = False,
) -> tuple[int, int, int, int, frozenset, bool]:
    """_scan_constant_resources_uncached の内容アドレス保持版
    (compiler130)。戻り値は従来と同一である (不変値のみ)。"""
    if type(bc) is not bytes \
            or type(twilight_blocked_ops) is not frozenset \
            or type(twilight_blocked_all) is not bool \
            or len(bc) > _SCAN_CACHE_MAX_BC:
        return _scan_constant_resources_uncached(
            bc, twilight_blocked_ops, twilight_blocked_all)
    key = (bc, twilight_blocked_ops, twilight_blocked_all)
    hit = _SCAN_CONSTANT_RESOURCES_CACHE.get(key)
    if hit is not None:
        return hit
    result = _scan_constant_resources_uncached(
        bc, twilight_blocked_ops, twilight_blocked_all)
    if len(_SCAN_CONSTANT_RESOURCES_CACHE) >= _SCAN_CACHE_LIMIT:
        _SCAN_CONSTANT_RESOURCES_CACHE.pop(
            next(iter(_SCAN_CONSTANT_RESOURCES_CACHE)))
    _SCAN_CONSTANT_RESOURCES_CACHE[key] = result
    return result


def _retained_resource_requirements(
        font: TTFont, modes: dict[str, str],
        targets: set[int] | None = None,
        stack_declared: int | None = None,
        extra_idef_chunks=()) -> tuple[int, int, int, int, int]:
    """保持コードの要求量。

    戻り値は (storage_req, cvt_req, idef_count, peak_req,
    twilight_req)。targets=None は計画段用で、
    glyph_instr=replace の対象が未確定なため全グリフを保持
    候補として保守的に数える (宣言が実態以上の正常入力では
    ベース・宣言とも不変)。peak_req は stack_declared を
    渡した場合のみ、命令長が宣言を超える保持命令列について
    警告なし stackpeak の頂上ピークで数える (関数本体ピークと
    呼出深度の合成は含まない下界。警告付き・無界は数えない)。
    twilight_req は保持命令列内で ZP が 0 になり得ると証明
    でき点番号上界が証明できる Zone 0 参照だけを数える
    (compiler51/54)。保持コード
    または extra_idef_chunks (適用される Payload 命令列) の
    IDEF で再定義され得る opcode は標準の意味を証明できない
    ため Zone 0 計上から外し、動的 IDEF・PUSH 系再定義が
    あれば計上自体を止める (使用箇所の復号は残FAIL)。
    """
    chunks = list(_retained_chunks(
        font, modes, targets if targets is not None else set()))
    blocked_ops: set[int] = set()
    blocked_all = False
    idef_sources = [bc for _l, bc, _f, _g, _n in chunks if bc]
    idef_sources += [bc for bc in extra_idef_chunks if bc]
    if any(0x89 in bc for bc in idef_sources):
        for bc in idef_sources:
            if 0x89 not in bc:
                continue
            _s, _c, _i, _t, defined, dynamic = \
                _scan_constant_resources(bc)
            blocked_ops |= defined
            blocked_all = blocked_all or dynamic
        if blocked_ops & ({0x40, 0x41, 0x89}
                          | set(range(0xB0, 0xC0))):
            # PUSH 系・IDEF 自体の再定義は復号自体が確定しない。
            blocked_all = True
    storage_req = cvt_req = idef_count = peak_req = 0
    twilight_req = 0
    for _label, bc, _is_fpgm, _gid, _name in chunks:
        if bc is None:
            continue
        s_req, c_req, i_count, t_req, _d, _dyn = \
            _scan_constant_resources(
                bc, frozenset(blocked_ops), blocked_all)
        storage_req = max(storage_req, s_req)
        cvt_req = max(cvt_req, c_req)
        idef_count += i_count
        twilight_req = max(twilight_req, t_req)
        if stack_declared is not None and len(bc) > stack_declared:
            hit = existing_exit_residual(bc)
            if hit is not None:
                peak_req = max(peak_req, hit[0])
    return (storage_req, cvt_req, idef_count, peak_req,
            twilight_req)

# --- 計画 (B10, B12) --------------------------------------------------------

def plan_bases(font: TTFont, config: ModifyConfig,
               uses_stab: bool) -> Plan:
    """資源量に依らないベース確定 (モード検証・BaseFDEF/BaseCVT/
    BaseStorage・stab スロット)。生成側が Storage 割当計画を
    BaseStorage オフセット付きで作るために、生成前に呼ぶ。"""
    # compiler91: flavor・sfntVersion 等の容器宣言不整合は
    # 非対応容器の出力・未捕捉例外になるため冒頭で TH070。
    _check_container_declaration(font)
    modes = {c: config.component_mode(c)
             for c in ("fpgm", "prep", "cvt", "glyph_instr", "gasp")}
    for c, m in modes.items():
        allowed = ("keep", "replace") if c == "gasp" else ("keep", "replace", "keep-append")
        if m not in allowed:
            raise ModifyError(TH073, f"{c} のモード {m!r} は不正")
    # compiler102: 必須テーブルの実体 None も TH070 とする
    # (従来は hmtx の None が全入口を受理し保存時に未捕捉
    # 例外となった。実体化で None が置き換わる前に捕捉する。
    # 欠落を含む全判定は対判定の直後で行う)。
    _check_required_tables(font, entities_only=True)
    # compiler103: 任意テーブルの実体 None も TH070 とする
    # (従来は GSUB 等が全入口を受理し保存時に未捕捉例外、
    # prep 等は構築形で未捕捉 KeyError・reader 残存形で
    # 黙って復活した。実体化前に捕捉する)。
    _check_table_entities(font)
    # compiler74: head 他欄の形・範囲の不正も TH070 とする
    # (head を実体化する unitsPerEm 検査より先に行う)。
    _check_head_other_fields(font)
    # compiler75: numGlyphs とグリフ実態の不整合も TH070 とする
    # (グリフ順を導出する段より先に行う)。
    _check_num_glyphs(font)
    # compiler76: post 形式別内容の切断・構造不正も
    # TH070 とする (グリフ順を導出する段より先に行う)。
    _check_post_content(font)
    # compiler89: 実体化済みでも reader に残る生 post の欄・
    # 形式別内容不整合も TH070 とする (直接 Payload 経路の
    # evasion をソース・生成経路と同一境界で止める)。
    _check_post_raw_reader(font)
    # compiler77: post ヘッダ他欄8欄の形・範囲の不正も
    # TH070 とする (グリフ順を導出する段より先に行う)。
    _check_post_header_fields(font)
    # compiler78: glyphOrder の重複・空名・None と
    # post.glyphOrder 一時属性の形も TH070 とする
    # (グリフ順を導出する段より前に行う)。
    _check_glyph_order(font)
    # compiler95: グリフ順に無い余分な metrics 辞書項目も
    # TH070 とする (従来は本経路に判定が無く、保存時に
    # 黙って消えていた。欠落・値不正は Payload metrics
    # 補完の対象になり得るため make_plan 側で判定する)。
    _check_metrics_extra_items(font)
    # compiler96: kern テーブルの構造・参照先不正も TH070
    # (保存時に未捕捉例外・存在しないグリフ参照となる)。
    _check_kern_table(font)
    # compiler97: gasp テーブルの構造不正も TH070
    # (modify_file の実体化段で未捕捉例外・重複範囲の
    # 黙った消失となる。lazy は生バイト列だけを見る)。
    _check_gasp_table(font)
    # compiler98: name テーブルの構造不正も TH070
    # (生形式は再読込でレコードが黙って落ち、実体化形は
    # 保存時に未捕捉例外・黙った正規化となる。lazy は
    # 生バイト列だけを見る)。
    _check_name_table(font)
    # compiler99: OS/2 テーブルの構造不正も TH070
    # (生形式の切断は再読込で未捕捉例外、実体化形は
    # 保存時に未捕捉例外・黙った正規化となる。lazy は
    # 生バイト列だけを見る)。
    _check_os2_table(font)
    # compiler100: hhea/vhea テーブルの構造不正も TH070
    # (実体化形は保存時に未捕捉例外・黙った正規化となり、
    # 生形式の長さ・版数・metricDataFormat 不正も他入口では
    # 素通りしていた。lazy は生バイト列だけを見る)。
    _check_hhea_table(font)
    # compiler101: hhea/vhea 自体の欠落・メトリクス
    # テーブル対の片方欠落も TH070 とする (従来は一部
    # 入口で受理し、必須テーブル・対を欠いた出力が
    # 黙って生成された)。
    _check_metrics_table_pairs(font)
    # compiler102: 必須テーブル全般の欠落も TH070 とする
    # (従来は cmap 欠落を本経路が受理し、cmap を欠いた
    # 出力が黙って生成された。既存構造診断・対判定の
    # 優先順は変えない)。
    _check_required_tables(font)
    # compiler69: generate_payload 経由の直接 TTFont でも
    # head.unitsPerEm の形・範囲の不正を TH070 とする
    # (従来は Plan.upem へそのまま入り生成を素通りした)。
    upem = _check_units_per_em(font)
    # compiler70: head 固定値欄の不正も TH070 とする。
    _check_head_fixed_fields(font)
    # compiler73: maxp 各欄の形・範囲の不正も TH070 とする
    # (版数検査の実体化より先に行う)。
    _check_maxp_fields(font)
    # compiler71: head/maxp 版数欄の不正も TH070 とする。
    _check_table_versions(font)
    # compiler72: post 形式欄の不正も TH070 とする。
    _check_post_format(font)
    # compiler86: 輪郭・点数系 maxp 6欄の実態超過も TH063 と
    # する (生成側が生成前に呼ぶ本経路でも、頭打ち maxp の
    # 出力へ進ませない。make_plan は本関数経由でも判定する)。
    # compiler87: 壊れた展開済みグリフと循環・欠落複合も
    # TH070 とする (平坦化実態が定まらない形を計画・適用の
    # 後段へ進ませない。部分変更前に判定する。グリフ順の
    # 導出は post/maxp の生検査より後にする: 導出失敗時の
    # 部分実体化が後段の既存 TH070 診断を壊すため。TH070 群
    # の最後、実態超過 TH063 より先)。
    _check_glyph_structure(font)
    # compiler92/93: glyf.glyphOrder 一時属性の不整合と
    # 余分な glyf 辞書項目も TH070 とする (保存時に輪郭が
    # 化ける・消える・未捕捉例外となる形。構造診断の後、
    # TH063 より先)。
    _check_glyf_glyph_order(font)
    _check_outline_maxp_overflow(font)

    # コンポーネント混在: ベースはコンポーネントごとに決める。
    # Storage は保持される既存命令 (fpgm/prep/glyph のいずれか keep 系)
    # が使う可能性があるため、その場合は既存 maxStorage の後ろから。
    # compiler50: 宣言が保持コードの定数添字実使用より小さい破損
    # 入力では、宣言値の後ろから割り当てると保持スロット/エントリ
    # へ重なるため、ベースは実使用要求量まで上げる (仕様5.7節の
    # BaseStorage「既存コードが使用し得るスロット範囲の直後」の
    # 前提を実態で満たす。宣言が実態以上なら従来どおり不変)。
    retained_storage_req, retained_cvt_req, _idef, _peak, _tw = \
        _retained_resource_requirements(font, modes)
    base_fdef = existing_max_fdef(font) + 1 if modes["fpgm"] == "keep-append" else 0
    base_cvt = max(len(font["cvt "].values) if "cvt " in font else 0,
                   retained_cvt_req) \
        if modes["cvt"] == "keep-append" else 0
    kept_code = any(modes[c] != "replace" for c in ("fpgm", "prep", "glyph_instr"))
    base_storage = max(font["maxp"].maxStorage, retained_storage_req) \
        if kept_code else 0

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

    return Plan(upem=upem, base_fdef=base_fdef,
                base_cvt=base_cvt, base_storage=base_storage,
                stab_slot=stab_slot, modes=modes)


def _check_zero_contour_glyph_instr(font: TTFont, mode: str,
                                    payload: Payload) -> None:
    """輪郭数0の単純グリフへの直接 Payload 命令を TH069 で止める。

    生 glyf 形式には輪郭数0グリフの命令列の置き場自体はあるが
    (入力側の既存埋め込み命令は保持する。_parse_zero_contour_raw)、
    True# 生成分は仕様5.3節の空白グリフ副作用禁止により出力せず
    (BytecodeLen_g = 0)、fontTools も numberOfContours == 0 の
    グリフを空バイト列で compile するため、追加分は黙って消える。
    これは仕様5.3節の空白グリフ副作用禁止 (TH069) と同じ条件であり、
    生成経路 (generate.extract_outline) も同じコードで止まる。
    TH073 (ModifyProfileConflict) はモード競合・孤立参照等の
    プロファイル競合用であり、ここでは使わない。

    判定は「適用されれば消える実効追加長」で行う:
    - replace: Payload 命令列自体。空列は BytecodeLen_g = 0
      そのもので副作用がないため受理する。
    - keep-append: 非空 Payload には GS 初期化列 (42B) が
      追加される。空 Payload は空操作対象として GS 初期化も
      付けず無操作にするため実効追加長 0 で受理する
      ([[modify.glyphs]] の宣言なし指定)。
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
        effective_len = added_len if mode == "replace" or not added_len \
            else len(GS_INIT) + added_len
        if effective_len:
            raise ModifyError(
                TH069,
                f"輪郭数0のグリフ {order[gid]!r} (gid={gid}) へは"
                f"True# 命令列を追加できない (glyph_instr={mode}、"
                f"実効追加長 {effective_len}B は出力されず黙って消える)。"
                "有輪郭グリフか prep へ移すか、対象指定を取り除くこと")


def make_plan(font: TTFont, config: ModifyConfig, payload: Payload) -> Plan:
    # compiler91: 容器宣言不整合も入力受付と同じく TH070。
    _check_container_declaration(font)
    # compiler103: 任意テーブルの実体 None も TH070 とする
    # (DSIG の None は直後の DSIG 判定で未捕捉 KeyError と
    # なっていたため、その前に捕捉する。必須テーブルの
    # 実体 None は他入口と同じく先に判定する)。
    _check_required_tables(font, entities_only=True)
    _check_table_entities(font)
    # 実署名 DSIG は入力受付 (open_input) と同じく TH070。直接
    # TTFont を渡す経路でも無効署名を保持出力しない (compiler25)。
    _check_dsig_font(font)
    # compiler66: 必須テーブル全般の欠落も入力受付と同じく
    # TH070。直接 TTFont の cmap/post 欠落は必須テーブルを
    # 欠いた出力を黙って生成し、head/maxp/glyf/loca 欠落は
    # 本関数内で未捕捉 KeyError となっていた。
    _check_required_tables(font)
    # compiler74: head 他欄の形・範囲の不正も入力受付と
    # 同じく TH070。計画を素通りし、適用の bbox 修復段や
    # 保存時に未捕捉例外・黙った正規化となっていた
    # (head を実体化する後段の検査より先に行う)。
    _check_head_other_fields(font)
    # compiler75: numGlyphs とグリフ実態の不整合も入力受付と
    # 同じく TH070。グリフ消失・黙った改名・未捕捉例外と
    # なっていた (グリフ順を導出する metrics 検査より先に
    # 行う)。
    _check_num_glyphs(font)
    # compiler76: post 形式別内容の切断・構造不正も
    # TH070 とする (グリフ順を導出する段より先に行う)。
    _check_post_content(font)
    # compiler89: 実体化済みでも reader に残る生 post の欄・
    # 形式別内容不整合も TH070 とする (直接 Payload 経路の
    # evasion をソース・生成経路と同一境界で止める)。
    _check_post_raw_reader(font)
    # compiler77: post ヘッダ他欄8欄の形・範囲の不正も
    # TH070 とする (グリフ順を導出する段より先に行う)。
    _check_post_header_fields(font)
    # compiler78: glyphOrder の重複・空名・None と
    # post.glyphOrder 一時属性の形も TH070 とする
    # (グリフ順を導出する段より前に行う)。
    _check_glyph_order(font)
    # compiler67/68: 実体化済み metrics 辞書のグリフ欠落・
    # 値の形・範囲の不正も TH070 (Payload metrics が欠けた gid を
    # 補う形・不正値を上書きする形は従来どおり受理)。
    _check_materialized_metrics(font, payload.metrics)
    # compiler96: kern テーブルの構造・参照先不正も入力受付と
    # 同じく TH070 (部分変更前に止める)。
    _check_kern_table(font)
    # compiler97: gasp テーブルの構造不正も TH070
    # (modify_file の実体化段で未捕捉例外・重複範囲の
    # 黙った消失となる。lazy は生バイト列だけを見る)。
    _check_gasp_table(font)
    # compiler98: name テーブルの構造不正も TH070
    # (生形式は再読込でレコードが黙って落ち、実体化形は
    # 保存時に未捕捉例外・黙った正規化となる。lazy は
    # 生バイト列だけを見る)。
    _check_name_table(font)
    # compiler99: OS/2 テーブルの構造不正も TH070
    # (生形式の切断は再読込で未捕捉例外、実体化形は
    # 保存時に未捕捉例外・黙った正規化となる。lazy は
    # 生バイト列だけを見る)。
    _check_os2_table(font)
    # compiler100: hhea/vhea テーブルの構造不正も TH070
    # (実体化形は保存時に未捕捉例外・黙った正規化となり、
    # 生形式の長さ・版数・metricDataFormat 不正も他入口では
    # 素通りしていた。lazy は生バイト列だけを見る)。
    _check_hhea_table(font)
    # compiler101: hhea/vhea 自体の欠落・メトリクス
    # テーブル対の片方欠落も TH070 とする (従来は一部
    # 入口で受理し、必須テーブル・対を欠いた出力が
    # 黙って生成された)。
    _check_metrics_table_pairs(font)
    # compiler69: head.unitsPerEm の形・範囲の不正も入力受付と
    # 同じく TH070。直接 TTFont の範囲外は範囲外のまま出力され、
    # 非整数・属性欠落は保存時・計画段で未捕捉例外となっていた。
    _check_units_per_em(font)
    # compiler70: head 固定値欄の不正も入力受付と同じく
    # TH070。不正値のまま出力され、非整数・属性欠落は
    # 保存時に未捕捉例外となっていた。
    _check_head_fixed_fields(font)
    # compiler73: maxp 各欄の形・範囲の不正も入力受付と
    # 同じく TH070。計画を素通りし、適用の再計算段や
    # 保存時に未捕捉例外・黙った正規化となっていた。
    _check_maxp_fields(font)
    # compiler71: head/maxp 版数欄の不正も入力受付と同じく
    # TH070。不正値のまま出力され、非数値・属性欠落や
    # maxp 0.5 は未捕捉例外となっていた。
    _check_table_versions(font)
    # compiler72: post 形式欄の不正も入力受付と同じく TH070。
    # 計画・適用を素通りし保存時に未捕捉例外となっていた。
    _check_post_format(font)
    # compiler86: 輪郭・点数系 maxp 6欄の実態超過も入力受付と
    # 同じく TH063。直接 Payload 経路では従来、適用段の実態
    # 修復が 65,535 で頭打ちにした maxp で受理されていた。
    # 入力自体の二進欄超過として Payload 側の TH069 より先に
    # 判定する (plan_bases でも同じ判定を行う)。
    # compiler87: 壊れた展開済みグリフと循環・欠落複合も
    # TH070 とする (平坦化実態が定まらない形を計画・適用の
    # 後段へ進ませない。部分変更前に判定する。グリフ順の
    # 導出は post/maxp の生検査より後にする: 導出失敗時の
    # 部分実体化が後段の既存 TH070 診断を壊すため。TH070 群
    # の最後、実態超過 TH063 より先)。
    _check_glyph_structure(font)
    # compiler92/93: glyf.glyphOrder 一時属性の不整合と
    # 余分な glyf 辞書項目も TH070 とする (保存時に輪郭が
    # 化ける・消える・未捕捉例外となる形。構造診断の後、
    # TH063 より先)。
    _check_glyf_glyph_order(font)
    _check_outline_maxp_overflow(font)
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
        embedded = _embedded_zero_contour(font).get(gid)
        if embedded is not None:
            # fontTools 展開で消えた輪郭数0埋め込み命令の既存長。
            existing_len = max(existing_len, len(embedded) - 12)
        check_instr_len(f"glyph gid={gid}", modes["glyph_instr"],
                        existing_len, len(payload.glyph_instr[gid]),
                        gs_len=len(GS_INIT))

    # Replace 時の孤立参照 (B08/仕様5.7.6.1): 保持コードを実デコード
    # して置換対象への参照が無いことを証明できた範囲だけ受理し、
    # 証明できない場合は原因全件を列挙して TH073 で止める。
    # auto_remove_referencing_glyphs 明示オプトイン時のみ、除去
    # 可能な参照グリフを空操作対象として自動追加する (compiler7)。
    _check_orphan_references(
        font, plan, payload,
        auto_remove=config.auto_remove_referencing_glyphs)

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

        # compiler113: 内部設置の影として判定に認めさせる。
        compile_components._ts_internal_glyph_compile = \
            _INTERNAL_GLYPH_COMPILE
        glyph.compileComponents = compile_components
    else:
        orig_compile = glyph.compileCoordinates

        def compile_coordinates(glyph=glyph, holder=holder,
                                orig=orig_compile, **kwargs):
            saved = glyph.program
            glyph.program = ttProgram.Program()
            glyph.program.fromBytecode(b"")
            try:
                try:
                    raw = orig(**kwargs)
                except TypeError as exc:
                    if 'unexpected keyword' not in str(exc):
                        raise
                    raw = orig()
            finally:
                glyph.program = saved
            prog = holder["bytecode"]
            head = 2 * glyph.numberOfContours
            return (raw[:head] + struct.pack(">H", len(prog))
                    + prog + raw[head + 2:])

        # compiler113: 内部設置の影として判定に認めさせる。
        compile_coordinates._ts_internal_glyph_compile = \
            _INTERNAL_GLYPH_COMPILE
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
    # compiler96: format 0 サブテーブルが無い kern (未知形式
    # のみ・空) では従来、明示 kerning が kern テーブルへ
    # 反映されず黙って消えていた。テーブル version に合う
    # format 0 サブテーブルを追加して反映する (既存の未知
    # 形式サブテーブルはバイト保持のまま残す)。
    kern_sub = None
    for sub in font["kern"].kernTables:
        if getattr(sub, "format", 0) == 0:
            kern_sub = sub
            break
    if kern_sub is None:
        from fontTools.ttLib.tables._k_e_r_n import (
            KernTable_format_0)
        apple = font["kern"].version == 1.0
        kern_sub = KernTable_format_0(apple)
        kern_sub.version = 0
        kern_sub.coverage = 1
        kern_sub.tupleIndex = 0 if apple else None
        kern_sub.kernTable = {}
        font["kern"].kernTables = [
            *font["kern"].kernTables, kern_sub]
    for left, right, value in norm:
        kern_sub.kernTable[(left, right)] = value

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


def _install_zero_contour_preservation(glyph, raw: bytes) -> None:
    """輪郭数0埋め込み命令を出力 glyf へそのまま保存させる。

    fontTools の Glyph.compile は numberOfContours == 0 で空バイト列を
    返すため、捕捉した正規化生データ (ヘッダ + instructionLength +
    命令列) を返す compile へ差し替える。program 属性も併せて付け、
    既存命令としての可視性 (孤立参照・maxSize 算定) を保つ。
    """
    glyph._ts_zero_contour_raw = raw
    prog = ttProgram.Program()
    prog.fromBytecode(raw[12:])
    glyph.program = prog

    def compile_preserved(glyfTable=None, recalcBBoxes=True,
                          boundsDone=None, raw=raw, **_kwargs):
        return raw

    # compiler113: 内部設置の影として判定に認めさせる。
    compile_preserved._ts_internal_glyph_compile = \
        _INTERNAL_GLYPH_COMPILE
    glyph.compile = compile_preserved


def _remove_zero_contour_preservation(glyph) -> None:
    if hasattr(glyph, "_ts_zero_contour_raw"):
        del glyph._ts_zero_contour_raw
    if "compile" in glyph.__dict__:
        del glyph.__dict__["compile"]


def apply_modify(font: TTFont, config: ModifyConfig, payload: Payload,
                 plan: Plan) -> None:
    """font を破壊的に変更する (入力ファイル自体は開き直しで保護される)。"""
    # compiler91: make_plan 後・make_plan を経ない直接呼び出し
    # でも容器宣言不整合を部分変更前に TH070 とする。
    _check_container_declaration(font)
    modes = plan.modes

    # make_plan を経ない直接呼び出しでも、実署名 DSIG を保持出力
    # せず (TH070、compiler25)、輪郭数0グリフへの命令を黙って
    # 落とさない (TH069)。変更を始める前に判定し、部分変更を
    # 残さない。keep の対象指定競合 (TH073) も同じ理由で先に判定する。
    # compiler103: 任意テーブルの実体 None も部分変更前に
    # TH070 とする (DSIG の None は DSIG 判定で未捕捉
    # KeyError となっていたため、その前に捕捉する。必須
    # テーブルの実体 None は他入口と同じく先に判定する)。
    _check_required_tables(font, entities_only=True)
    _check_table_entities(font)
    _check_dsig_font(font)
    # compiler66: make_plan 後・make_plan を経ない直接呼び出し
    # でも必須テーブル欠落を部分変更前に TH070 とする。
    _check_required_tables(font)
    # compiler74: make_plan 後・make_plan を経ない直接呼び出し
    # でも head 他欄の形・範囲の不正を部分変更前に TH070 と
    # する (head を実体化する後段の検査より先に行う)。
    _check_head_other_fields(font)
    # compiler75: make_plan 後・make_plan を経ない直接呼び出し
    # でも numGlyphs とグリフ実態の不整合を部分変更前に
    # TH070 とする。
    _check_num_glyphs(font)
    # compiler76: post 形式別内容の切断・構造不正も
    # TH070 とする (グリフ順を導出する段より先に行う)。
    _check_post_content(font)
    # compiler89: 実体化済みでも reader に残る生 post の欄・
    # 形式別内容不整合も TH070 とする (直接 Payload 経路の
    # evasion をソース・生成経路と同一境界で止める)。
    _check_post_raw_reader(font)
    # compiler77: make_plan 後・make_plan を経ない直接呼び出し
    # でも post ヘッダ他欄8欄の形・範囲の不正を部分変更前に
    # TH070 とする。
    _check_post_header_fields(font)
    # compiler78: glyphOrder の重複・空名・None と
    # post.glyphOrder 一時属性の形も TH070 とする
    # (グリフ順を導出する段より前に行う)。
    _check_glyph_order(font)
    # compiler67/68: make_plan 後・make_plan を経ない直接呼び出し
    # でも実体化済み metrics 辞書のグリフ欠落・値不正を部分変更前に
    # TH070 とする (Payload metrics の補完・上書き分は従来どおり受理)。
    _check_materialized_metrics(font, payload.metrics)
    # compiler96: make_plan 後・make_plan を経ない直接呼び出しでも
    # kern テーブルの構造・参照先不正を部分変更前に TH070 とする。
    _check_kern_table(font)
    # compiler97: gasp テーブルの構造不正も TH070
    # (modify_file の実体化段で未捕捉例外・重複範囲の
    # 黙った消失となる。lazy は生バイト列だけを見る)。
    _check_gasp_table(font)
    # compiler98: name テーブルの構造不正も TH070
    # (生形式は再読込でレコードが黙って落ち、実体化形は
    # 保存時に未捕捉例外・黙った正規化となる。lazy は
    # 生バイト列だけを見る)。
    _check_name_table(font)
    # compiler99: OS/2 テーブルの構造不正も TH070
    # (生形式の切断は再読込で未捕捉例外、実体化形は
    # 保存時に未捕捉例外・黙った正規化となる。lazy は
    # 生バイト列だけを見る)。
    _check_os2_table(font)
    # compiler100: hhea/vhea テーブルの構造不正も TH070
    # (実体化形は保存時に未捕捉例外・黙った正規化となり、
    # 生形式の長さ・版数・metricDataFormat 不正も他入口では
    # 素通りしていた。lazy は生バイト列だけを見る)。
    _check_hhea_table(font)
    # compiler101: hhea/vhea 自体の欠落・メトリクス
    # テーブル対の片方欠落も TH070 とする (従来は一部
    # 入口で受理し、必須テーブル・対を欠いた出力が
    # 黙って生成された)。
    _check_metrics_table_pairs(font)
    # compiler69: make_plan 後・make_plan を経ない直接呼び出し
    # でも head.unitsPerEm の形・範囲の不正を部分変更前に
    # TH070 とする。
    _check_units_per_em(font)
    # compiler70: make_plan 後・make_plan を経ない直接呼び出し
    # でも head 固定値欄の不正を部分変更前に TH070 とする。
    _check_head_fixed_fields(font)
    # compiler73: make_plan 後・make_plan を経ない直接呼び出し
    # でも maxp 各欄の形・範囲の不正を部分変更前に TH070 とする。
    _check_maxp_fields(font)
    # compiler71: make_plan 後・make_plan を経ない直接呼び出し
    # でも head/maxp 版数欄の不正を部分変更前に TH070 とする。
    _check_table_versions(font)
    # compiler72: make_plan 後・make_plan を経ない直接呼び出し
    # でも post 形式欄の不正を部分変更前に TH070 とする。
    _check_post_format(font)
    # compiler86: make_plan 後・make_plan を経ない直接呼び出し
    # でも輪郭・点数系 maxp 6欄の実態超過を部分変更前に
    # TH063 とする (計画後にグリフを差し替えた形も止める)。
    # compiler87: 壊れた展開済みグリフと循環・欠落複合も
    # TH070 とする (平坦化実態が定まらない形を計画・適用の
    # 後段へ進ませない。部分変更前に判定する。グリフ順の
    # 導出は post/maxp の生検査より後にする: 導出失敗時の
    # 部分実体化が後段の既存 TH070 診断を壊すため。TH070 群
    # の最後、実態超過 TH063 より先)。
    _check_glyph_structure(font)
    # compiler92/93: glyf.glyphOrder 一時属性の不整合と
    # 余分な glyf 辞書項目も TH070 とする (保存時に輪郭が
    # 化ける・消える・未捕捉例外となる形。構造診断の後、
    # TH063 より先)。
    _check_glyf_glyph_order(font)
    _check_outline_maxp_overflow(font)
    # compiler62/63/64/65: open_input を経ない直接 TTFont でも、
    # 構造不正な numberOfHMetrics/numberOfVMetrics を修復または
    # TH070 とし、長さ36Bでない hhea/vhea、片方だけの
    # メトリクステーブル対、両方とも無い hhea/hmtx を TH070
    # として、metrics の読めない出力を黙って生成しない (冪等)。
    _repair_metrics_count(font)
    _check_zero_contour_glyph_instr(font, modes["glyph_instr"], payload)
    if modes["glyph_instr"] == "keep" and any(payload.glyph_instr.values()):
        raise ModifyError(TH073, "glyph_instr=keep で対象グリフ命令が与えられた")
    # compiler49: fpgm/prep/cvt/gasp の keep も対象指定との競合として
    # TH073 で止める。従来は glyph_instr=keep だけが競合判定され、
    # 他コンポーネントは生成分を黙って捨てていた。生成グリフ命令は
    # 捨てられた FDEF への CALL (BaseFDEF=0 のため既存関数0との
    # 衝突または存在しない関数への呼出)、捨てられた CVT エントリ
    # への MIRP (BaseCVT=0 のため既存エントリの誤参照または範囲外)、
    # 捨てられた prep 初期化で書かれるはずの大域スロット読出しを
    # 含み得るため、受理・生成は安全側でない (実測: fpgm=keep で
    # 関数1件のソースが fpgm テーブル無し・maxFunctionDefs=0 の
    # まま CALL を含むグリフ命令で出力されていた)。生成分が空の
    # keep (既存内容の保持のみ) は従来どおり受理する。
    if modes["fpgm"] == "keep" and (payload.fpgm
                                    or payload.new_functions > 0):
        raise ModifyError(
            TH073, "fpgm=keep で生成 FDEF 群が与えられた"
            " (keep-append か replace を使うこと)")
    if modes["prep"] == "keep" and payload.prep:
        raise ModifyError(
            TH073, "prep=keep で生成 prep 命令列が与えられた"
            " (keep-append か replace を使うこと)")
    if modes["cvt"] == "keep" and payload.cvt:
        raise ModifyError(
            TH073, "cvt=keep で生成 CVT エントリが与えられた"
            " (keep-append か replace を使うこと)")
    if modes["gasp"] == "keep" and payload.gasp is not None:
        raise ModifyError(
            TH073, "gasp=keep で置換内容が与えられた"
            " (gasp=replace を使うこと)")

    # compiler50: 変更前の保持コードから定数資源要求を数える。
    # 宣言 (maxStorage/cvt 件数/maxInstructionDefs/maxStackElements)
    # が保持実使用より小さい破損入力では、出力宣言と cvt 件数を
    # 実態まで上げる (ベース側の整合は plan_bases)。Payload 側の
    # Storage/CVT 添字は呼出側の資源申告 (new_storage/payload.cvt)
    # の範囲であり数えないが、IDEF は申告フィールドが無いため
    # 適用される Payload 分も数える。宣言が実態以上なら不変。
    # compiler51: 保持 Zone 0 点 (maxTwilightPoints) も同じく
    # 証明できる範囲だけ数える。適用される Payload の IDEF で
    # 再定義され得る opcode は保持側の計上から外すため、
    # Payload 命令列を IDEF 収集源として渡す。
    _payload_chunks = []
    if modes["fpgm"] != "keep" and payload.fpgm:
        _payload_chunks.append(payload.fpgm)
    if modes["prep"] != "keep" and payload.prep:
        _payload_chunks.append(payload.prep)
    if modes["glyph_instr"] != "keep":
        _payload_chunks.extend(
            bc for bc in payload.glyph_instr.values() if bc)
    (retained_storage_req, retained_cvt_req, retained_idef_count,
     retained_peak_req, retained_twilight_req) = \
        _retained_resource_requirements(
            font, modes, targets=set(payload.glyph_instr),
            stack_declared=font["maxp"].maxStackElements,
            extra_idef_chunks=_payload_chunks)
    payload_idef_count = 0
    for _mode, _bc in ((modes["fpgm"], payload.fpgm),
                       (modes["prep"], payload.prep)):
        if _mode != "keep" and _bc:
            payload_idef_count += _scan_constant_resources(_bc)[2]
    if modes["glyph_instr"] != "keep":
        for _bc in payload.glyph_instr.values():
            if _bc:
                payload_idef_count += _scan_constant_resources(_bc)[2]

    # Existing-part residual composition for maxStackElements
    # (K06 round9): Keep+Append added parts run on the depth
    # the existing part leaves (+ GS_INIT push).  The direct
    # Payload path does not know per-chunk peaks, so it
    # composes payload.max_stack (an upper bound) on each
    # certified residual; generate.py composes per chunk and
    # sets max_stack_composed to skip this.
    composed_max_stack = payload.max_stack
    if not payload.max_stack_composed:
        def _compose(old_code):
            nonlocal composed_max_stack
            hit = existing_exit_residual(old_code)
            if hit is not None:
                _ex_peak, residual = hit
                composed_max_stack = max(
                    composed_max_stack,
                    residual + max(1, payload.max_stack))
        if modes["prep"] == "keep-append" and payload.prep \
                and "prep" in font:
            _compose(font["prep"].program.getBytecode())
        if modes["fpgm"] == "keep-append" and payload.fpgm \
                and "fpgm" in font:
            _compose(font["fpgm"].program.getBytecode())
        if modes["glyph_instr"] == "keep-append":
            _order = font.getGlyphOrder()
            for _gid in payload.glyph_instr:
                if 0 <= _gid < len(_order):
                    _g = font["glyf"][_order[_gid]]
                    if hasattr(_g, "program"):
                        _compose(_g.program.getBytecode())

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
        # compiler50: BaseCVT は保持定数参照の実使用まで上がり得る
        # ため、新規エントリは BaseCVT 位置へ置く (不足分は 0 で
        # パディング。BaseCVT == 既存件数の正常入力では従来どおり)。
        existing_values = list(font["cvt "].values) \
            if "cvt " in font else []
        if len(existing_values) < plan.base_cvt:
            existing_values += [0] * (plan.base_cvt
                                      - len(existing_values))
        if "cvt " not in font:
            from fontTools.ttLib.tables._c_v_t import table__c_v_t
            font["cvt "] = table__c_v_t()
        font["cvt "].values = array(
            'h', existing_values + list(payload.cvt))
    if modes["cvt"] != "replace" and retained_cvt_req:
        # compiler50: 保持定数 CVT 参照が既存件数を超える破損入力
        # では、範囲外参照のまま出力せず 0 エントリで賄う
        # (compiler46 の生成側パディングと同形。cvt=replace では
        # 保持 CVT 参照自体が孤立参照として TH073 で止まる)。
        current = list(font["cvt "].values) if "cvt " in font else []
        if len(current) < retained_cvt_req:
            if "cvt " not in font:
                from fontTools.ttLib.tables._c_v_t import table__c_v_t
                font["cvt "] = table__c_v_t()
            font["cvt "].values = array(
                'h', current + [0] * (retained_cvt_req - len(current)))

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
        if not instr and modes["glyph_instr"] != "replace":
            # 空操作対象: keep-append では GS 初期化も付けず無操作、
            # keep とも矛盾しない。replace では下で空列に置換する
            # (既存命令の明示除去)。
            continue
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

    # 入力側の輪郭数0埋め込み命令の保持 (round6): 対象指定がなければ
    # 既存命令としてそのまま保存する。Replace で対象に明示された
    # 場合 (空列のみ受理され、非空は TH069) は明示削除として保持
    # しない。Keep+Append 対象は TH069、Keep 対象は TH073 で先に止まる。
    for gid, raw in _embedded_zero_contour(font).items():
        if not (0 <= gid < len(order)):
            continue
        glyph = glyf[order[gid]]
        if modes["glyph_instr"] == "replace" \
                and gid in payload.glyph_instr:
            _remove_zero_contour_preservation(glyph)
            continue
        _install_zero_contour_preservation(glyph, raw)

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
                g = _expand_glyph(glyf, n)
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
                                   plan.base_fdef + payload.new_functions,
                                   payload.retained_max_fdef + 1)
    elif modes["fpgm"] == "replace":
        maxp.maxFunctionDefs = max(payload.new_functions,
                                   payload.retained_max_fdef + 1)
    else:  # keep
        # compiler49: keep では従来 maxFunctionDefs を素通しして
        # いたため、既存値が実態より小さい入力 (例: FDEF ID 5 が
        # あるのに maxFunctionDefs=1) がそのまま出力され、仕様
        # 5.7.8節「出力される FDEF 総数以上」に反していた。
        # keep-append は BaseFDEF (=既存最大ID+1) 経由で実態を
        # 含み、replace は新規分と保持確定分で数えるため、欠けて
        # いたのは keep 分岐だけである。既存 fpgm の最大IDと保持
        # prep/グリフの確定最大ID (retained_max_fdef) まで上げる。
        # 既存値が実態以上なら不変 (正常入力の生成バイト不変)。
        maxp.maxFunctionDefs = max(maxp.maxFunctionDefs,
                                   existing_max_fdef(font) + 1,
                                   payload.retained_max_fdef + 1)
    if plan.base_storage:
        maxp.maxStorage = max(maxp.maxStorage,
                              plan.base_storage + payload.new_storage)
    else:
        maxp.maxStorage = payload.new_storage
    # compiler50: 保持定数 Storage 参照・警告なし保持ピーク・
    # IDEF 実数が宣言を超える破損入力では宣言を実態まで上げる
    # (全 replace で BaseStorage=0 の場合も保持非対象グリフ分を
    # 賄う。宣言が実態以上なら不変で正常入力のバイトは変わらない)。
    maxp.maxStorage = max(maxp.maxStorage, retained_storage_req)
    maxp.maxStackElements = max(maxp.maxStackElements,
                                composed_max_stack, retained_peak_req)
    maxp.maxInstructionDefs = max(
        maxp.maxInstructionDefs,
        retained_idef_count + payload_idef_count)
    # compiler51: 保持コードの証明できる Zone 0 要求も含める
    # (従来は既存宣言と生成要求量の大きい方だけで、保持
    # SZP2=0 + GC 点100 に宣言0/1 の破損入力が素通しされた。
    # 結果が正になれば下の maxZones 連動で 2 になる。宣言が
    # 実態以上なら不変)。
    maxp.maxTwilightPoints = max(maxp.maxTwilightPoints,
                                 payload.max_twilight,
                                 retained_twilight_req)
    # maxZones は maxTwilightPoints と連動する (仕様5.2節の式:
    # twilight>0 なら2、0なら1。5.7.8節は生成要求量と既存値の
    # 大きい方)。従来は既存値を素通ししていたため、maxZones=1
    # の入力へ Zone 0 要求101点を足すと maxTwilightPoints=101
    # なのに maxZones=1 のまま出力され、VM が twilight zone を
    # 確保しないまま Zone 0 を参照し得た (compiler48。Zone 0 点
    # compiler40・CVT compiler46・maxFunctionDefs compiler47 と
    # 同形の計上済み資源の出力欠落)。結果の twilight が正なら
    # 2、0なら既存値を1..2へ正規化する (2の安全側過剰は残し、
    # 正常な入力の生成バイトは変えない。0や3以上は仕様の
    # 「常に1または2」に合わせて直す)。
    if maxp.maxTwilightPoints > 0:
        maxp.maxZones = 2
    else:
        maxp.maxZones = min(2, max(1, maxp.maxZones))
    # maxSizeOfInstructions: 全グリフ命令列の最大長 (仕様5.2節の式、
    # OpenType の "Maximum byte count for glyph instructions")。
    # prep / fpgm は算入しない (round6 裁定。maxStackElements が
    # fpgm/prep/グリフを通算するのと対照的であり、実フォントでも
    # グリフ最大と一致する)。輪郭数0グリフは、保持されて実際に
    # 保存される入力埋め込み命令だけを数え、保存されない手作業の
    # program は数えない (数えると maxSize が膨らむ)。
    max_instr = 0
    for name in order:
        # compiler9: 全グリフ展開は保存時の再コンパイルと対で
        # 支配項のため、命令なし単純グリフは同一状態になる
        # 高速展開を使う (対象外は従来展開。結果不変)。
        g = _expand_glyph(glyf, name)
        if hasattr(g, "program") and (
                g.numberOfContours != 0
                or hasattr(g, "_ts_zero_contour_raw")):
            max_instr = max(max_instr, len(g.program.getBytecode()))
    maxp.maxSizeOfInstructions = max_instr
    # compiler56: 輪郭・点数系6欄も実態まで上げる (仕様5.7.8節
    # 「既存値が実態より小さい破損フォントでは実態へ合わせて
    # よい」)。従来は既存値保持のみで、宣言0の入力が実態
    # 8点2輪郭のまま出力されていた。既存値が実態以上なら
    # 不変で正常入力のバイトは変わらない。循環・欠落・切断・
    # var 複合の平坦化は数えず残FAILとする。65,535 超過分は
    # compiler86 で入口判定が TH063 とするため、ここへは通常
    # 到達しない (修復側の頭打ちは防御として残す)。
    (outline_points, outline_contours, outline_comp_points,
     outline_comp_contours, outline_comp_elements,
     outline_comp_depth) = _outline_maxp_requirements(font)
    maxp.maxPoints = max(maxp.maxPoints, outline_points)
    maxp.maxContours = max(maxp.maxContours, outline_contours)
    maxp.maxCompositePoints = max(maxp.maxCompositePoints,
                                  outline_comp_points)
    maxp.maxCompositeContours = max(maxp.maxCompositeContours,
                                    outline_comp_contours)
    maxp.maxComponentElements = max(maxp.maxComponentElements,
                                    outline_comp_elements)
    maxp.maxComponentDepth = max(maxp.maxComponentDepth,
                                 outline_comp_depth)
    # compiler58: グリフヘッダ bbox 自体が座標実態より小さい
    # 破損入力では、まずヘッダを曲線タイト実態まで広げる
    # (compiler57 の head/hhea 修復はヘッダ基準のため、先に
    # 直さないと宣言も破損ヘッダ基準のままになる)。タイト
    # bbox の整数丸め範囲 (差1未満) の正常書体は不変で、
    # アンカー・2x2・循環・欠落・var 複合は数えず残FAIL。
    _repair_glyph_header_bboxes(font)
    # compiler57: head バウンディングボックスと hhea 4欄
    # (advanceWidthMax/minLeftSideBearing/minRightSideBearing/
    # xMaxExtent) も実態を包含する方向へだけ広げる (仕様5.7.8節は
    # 保持と定めるが、宣言が実態を包含しない破損入力の保持は
    # compiler56 の輪郭・点数系と同形の安全側でない既存受理で
    # ある)。宣言が実態を包含する正常入力では何も変わらず、
    # hhea/hmtx も実体化しない (実体化すると再コンパイルで
    # バイトが変わる書体がある)。metrics 明示時は上の分岐が
    # 実態値を書いているため広げても不変である。診断追加は無い。
    (head_bbox, advance_max, min_lsb, min_rsb,
     x_extent) = _metrics_requirements(font)
    if head_bbox is not None and "head" in font:
        head = font["head"]
        head.xMin = min(head.xMin, head_bbox[0])
        head.yMin = min(head.yMin, head_bbox[1])
        head.xMax = max(head.xMax, head_bbox[2])
        head.yMax = max(head.yMax, head_bbox[3])
    declared = _hhea_declared(font)
    if declared is not None:
        widened = (
            declared[0] if advance_max is None
            else max(declared[0], advance_max),
            declared[1] if min_lsb is None
            else min(declared[1], min_lsb),
            declared[2] if min_rsb is None
            else min(declared[2], max(-32768, min_rsb)),
            declared[3] if x_extent is None
            else max(declared[3], min(32767, x_extent)),
        )
        if widened != declared:
            hhea = font["hhea"]
            (hhea.advanceWidthMax, hhea.minLeftSideBearing,
             hhea.minRightSideBearing,
             hhea.xMaxExtent) = widened
    # compiler83: 生 glyf が読めない構築形では、適用で
    # グリフ長が変わっても loca.locations は旧実態のまま
    # 残り、compiler83 の区間判定が適用後の再計画・
    # 再適用を誤って止める。保存時に glyf compile が
    # loca を実態へ書き換えるのと同じ同期をここで行い、
    # indexToLocFormat も保存時の選択 (全偶数かつ
    # 0x20000 未満で短形式) へ合わせる。reader のある
    # 通常形では生 glyf が判定基準のため触れず、保存
    # バイトは従来と不変である。
    if _glyf_raw_source(font)[0] is None:
        locations = _constructed_loca_locations(font, len(order))
        if locations is not None and "loca" in font:
            font["loca"].locations = locations
            if "head" in font:
                font["head"].indexToLocFormat = (
                    0 if locations[-1] < 0x20000 and all(
                        value % 2 == 0 for value in locations)
                    else 1)


# --- 原子的出力 (B15) -------------------------------------------------------

def _save_font_preserving_table_order(font: TTFont, path) -> bool:
    """font.save(reorderTables=False) と同一バイト列を1パスで書く。

    compiler9: fontTools の save(reorderTables=False) は、まず
    依存順で全テーブルを書き、次に reorderFontTables で元の
    テーブル順へ並べ替えてもう一度書くため、全テーブルの
    チェックサム計算とコピーが2回走る (Sazanami では再配置
    パスだけで約0.10秒CPU)。ここではテーブルデータを依存順に
    コンパイル (loca が glyf コンパイル後の locations を使う等の
    副作用順序は _writeTable と同一) してから、元のテーブル順
    (新規テーブルは sortedTagList の規則) で SFNTWriter へ
    1回だけ書く。writer・チェックサム・checkSumAdjustment は
    fontTools のものを使うため、最終バイト列は従来と同一になる
    (テストで SHA-256 照合)。前提が崩れる場合 (flavor あり・
    reader なし・recalcTimestamp・依存閉包がタグ集合と不一致・
    fontTools 内部 API 不在) は何も書かず False を返し、呼び出し
    側が従来の font.save へ落とす。
    """
    if font.reader is None or font.flavor or font.recalcTimestamp:
        return False
    try:
        from fontTools.ttLib import getTableClass
        from fontTools.ttLib.sfnt import SFNTWriter
        from fontTools.ttLib.ttFont import sortedTagList
    except Exception:
        return False
    tags = [tag for tag in font.keys() if tag != "GlyphOrder"]
    # 依存閉包がタグ集合と一致するか、コンパイル前に確認する。
    # 存在しない依存先 (glyf の fvar 等) は _writeTable と同様に
    # 済みとして扱い、コンパイル対象には入れない。
    closure: list[str] = []
    done: set[str] = set()

    def walk(tag):
        if tag in done:
            return
        for master in getTableClass(tag).dependencies:
            if master not in done:
                if master in font:
                    walk(master)
                else:
                    done.add(master)
        done.add(tag)
        closure.append(tag)

    for tag in tags:
        walk(tag)
    if set(closure) != set(tags):
        return False
    data: dict[str, bytes] = {}
    for tag in closure:
        data[tag] = font.getTableData(tag)
    with open(path, "wb") as stream:
        writer = SFNTWriter(stream, len(tags), font.sfntVersion,
                            font.flavor, font.flavorData)
        for tag in sortedTagList(tags, list(font.reader.keys())):
            writer[tag] = data[tag]
        writer.close()
    return True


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
        # compiler9: 高速展開したグリフの再コンパイルと、
        # テーブル順保持保存の1パス化 (どちらも出力バイト不変)。
        # recalcTimestamp=False: head.created/modified を保持 (B13)
        _install_fast_glyph_compile(font)
        if not _save_font_preserving_table_order(font, tmp):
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
