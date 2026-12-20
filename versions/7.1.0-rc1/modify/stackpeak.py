#!/usr/bin/env python3
"""TrueType バイトコードの静的スタックピーク上限推定 (CFG 抽象解釈)。

既存 generate.static_stack_peak の線形走査近似を置き換えるための
独立モジュール。generate.py は編集せず、親が統合する前提で
互換 API `static_stack_peak(code, fid_peak=None) -> int` を保つ。

方式:
  1. バイトコードを decode する (PUSHB/PUSHW/NPUSHB/NPUSHW の
     オペランド込み。途中で切れた push は警告付きで部分扱い)。
  2. FDEF/IDEF 本体を親プログラムから分離し、領域 (region) ごとに
     解析する。本体は引数数が不明なため、入口深度 0 からの
     相対ピークとして報告する (引数分は呼出側の fid_peak 表で
     算入する規約。戻り値の max をそのまま絶対 maxStack と
     みなせるのは、トップレベル領域のみ、または本体相対ピークに
     引数分を上乗せした場合に限る)。
  3. 領域ごとに CFG を作り、抽象状態
       (深度区間 [lo, hi], 既知のスタック内容 (定数/不明),
        loop 変数区間)
     を worklist で不動点まで伝播する。合流は区間 hull で取るため
     IF/ELSE/EIF の分岐が深度中立でなくても過小評価しない。
  4. ジャンプ (JMPR/JROT/JROF) は、オフセットが定数として
     追跡できれば対象 pc へ辺を張る。オフセットはジャンプ命令
     自体のアドレス相対 (tsc 生成列の規約: target = pc + offset)。
     オフセット不明なら領域内全命令への辺として保守的に扱い、
     警告を残す。領域外・命令境界でない対象も警告を残し、
     その経路はそこで終了扱いとする (警告がある場合、ピークは
     その経路について保証されない。呼出側は FAIL として扱うこと)。
  5. loop 変数を使う命令 (SHP/IP/ALIGNRP/FLIPPT は loop 個、
     SHPIX は loop+1 個 pop) は SLOOP で設定された定数を追跡し、
     不明なら区間 [0, ∞) として pop 数の下限 0 で深度上限を
     計算する (保守的)。使用後は loop=1 に戻る。
     DELTAP/DELTAC は loop 変数を使わない: スタック頂上の件数
     オペランド k を含め 2k+1 個 pop する (arg/pt の k 組 + 件数)。
     k が定数追跡できればその個数を、できなければ pop 区間
     [1, ∞) として深度上限を保守的に計算し、loop 変数は
     変更しない。
  6. CALL は fid_peak 表で内部ピークを加算する。規約は既存実装と
     同じ: fid を pop した後の深度 (引数を含む) に fid_peak[fid]
     を足した値をピーク候補とする。表の値は int (ピークのみ、
     引数数不明) か CallInfo / (peak, nargs[, nresults]) を受ける。
     引数数が分かれば深度遷移は「fid+引数を pop し結果を push」
     となり、ループ内の呼出でも深度が幽霊的に増えない。
     引数数不明の int 形式では既存互換で「fid のみ pop し結果
     1 個を push」(引数が残る保守的扱い) とし、警告を残す。
     表に無い fid・定数でない fid は unknown_call_peak
     (既定 16、既存互換) を加算し、警告を残す。
  7. 未知命令 (未定義 opcode) は保守的に「0 pop / 1 push」で
     fallthrough させ、警告を残す。IDEF で定義された opcode は
     内部ピーク unknown_call_peak・深度中立と仮定し、警告を残す。
     GETVARIATION (push 数が軸数依存) も同様に 1 push 仮定+警告。
  8. 深度が際限なく増える経路 (スタック非中立な後方ジャンプ等)
     は widening で hi=∞ とし、unbounded として報告する。
     int API はその場合 UNBOUNDED_PEAK を返す (申告上限との
     比較で必ず超過になる値)。

定数畳み込みは ADD/SUB・比較・論理・NEG/ABS/NOT・
MIN/MAX・FLOOR/CEILING と、数学的 exact な MUL/DIV のみ行う
(ジャンプオフセット・fid・SLOOP 数の解決用。compiler31:
非 exact MUL/DIV・ODD/EVEN・ROUND/NROUND は丸め依存のため
畳み込まない)。compiler45 でスタック上位の証明区間も
追跡し、単点・有界の loop/デルタ個数、単点ジャンプ
オフセット・fid、区間で確定する条件の片枝だけを
伝播する (区間規則は asm/raw 解析と同一、MPPEM >= 0
含む。丸めモードは追跡しないため ODD/EVEN は (0, 1)、
ROUND/NROUND は未証明のまま)。それ以外の生成値は
不明として扱う。

注意 (主張範囲): 本推定は上記の仮定の下での上限であり、実機
(FreeType 等) の実測や仕様適合の証明ではない。警告が残る場合は
上限保証が崩れる箇所があることを意味する。
"""
from __future__ import annotations

import struct
from dataclasses import dataclass, field

__all__ = [
    "UNBOUNDED_PEAK",
    "CallInfo",
    "Instruction",
    "RegionReport",
    "StackPeakReport",
    "analyze_stack_peak",
    "decode_instructions",
    "static_stack_peak",
]

#: unbounded のとき int API が返す番兵値。maxStackElements (uint16)
#: の範囲を大きく超えるため、上限比較では必ず超過になる。
UNBOUNDED_PEAK = 1 << 30

_INF = float("inf")
_MAX_TRACKED_VALS = 2048

# opcode -> 名前。フラグ付き命令は末尾数字で区別する (vtlib 互換)。
_OP_NAMES: dict[int, str] = {}


def _name(base: int, name: str, count: int = 1) -> None:
    for i in range(count):
        _OP_NAMES[base + i] = name if count == 1 else f"{name}{i}"


_name(0x00, "SVTCA", 2)
_name(0x02, "SPVTCA", 2)
_name(0x04, "SFVTCA", 2)
_name(0x06, "SPVTL", 2)
_name(0x08, "SFVTL", 2)
_name(0x0A, "SPVFS")
_name(0x0B, "SFVFS")
_name(0x0C, "GPV")
_name(0x0D, "GFV")
_name(0x0E, "SFVTPV")
_name(0x0F, "ISECT")
_name(0x10, "SRP0")
_name(0x11, "SRP1")
_name(0x12, "SRP2")
_name(0x13, "SZP0")
_name(0x14, "SZP1")
_name(0x15, "SZP2")
_name(0x16, "SZPS")
_name(0x17, "SLOOP")
_name(0x18, "RTG")
_name(0x19, "RTHG")
_name(0x1A, "SMD")
_name(0x1B, "ELSE")
_name(0x1C, "JMPR")
_name(0x1D, "SCVTCI")
_name(0x1E, "SSWCI")
_name(0x1F, "SSW")
_name(0x20, "DUP")
_name(0x21, "POP")
_name(0x22, "CLEAR")
_name(0x23, "SWAP")
_name(0x24, "DEPTH")
_name(0x25, "CINDEX")
_name(0x26, "MINDEX")
_name(0x27, "ALIGNPTS")
# 0x28 は未定義
_name(0x29, "UTP")
_name(0x2A, "LOOPCALL")
_name(0x2B, "CALL")
_name(0x2C, "FDEF")
_name(0x2D, "ENDF")
_name(0x2E, "MDAP", 2)
_name(0x30, "IUP", 2)
_name(0x32, "SHP", 2)
_name(0x34, "SHC", 2)
_name(0x36, "SHZ", 2)
_name(0x38, "SHPIX")
_name(0x39, "IP")
_name(0x3A, "MSIRP", 2)
_name(0x3C, "ALIGNRP")
_name(0x3D, "RTDG")
_name(0x3E, "MIAP", 2)
_name(0x40, "NPUSHB")
_name(0x41, "NPUSHW")
_name(0x42, "WS")
_name(0x43, "RS")
_name(0x44, "WCVTP")
_name(0x45, "RCVT")
_name(0x46, "GC", 2)
_name(0x48, "SCFS")
_name(0x49, "MD", 2)
_name(0x4B, "MPPEM")
_name(0x4C, "MPS")
_name(0x4D, "FLIPON")
_name(0x4E, "FLIPOFF")
_name(0x4F, "DEBUG")
_name(0x50, "LT")
_name(0x51, "LTEQ")
_name(0x52, "GT")
_name(0x53, "GTEQ")
_name(0x54, "EQ")
_name(0x55, "NEQ")
_name(0x56, "ODD")
_name(0x57, "EVEN")
_name(0x58, "IF")
_name(0x59, "EIF")
_name(0x5A, "AND")
_name(0x5B, "OR")
_name(0x5C, "NOT")
_name(0x5D, "DELTAP1")
_name(0x5E, "SDB")
_name(0x5F, "SDS")
_name(0x60, "ADD")
_name(0x61, "SUB")
_name(0x62, "DIV")
_name(0x63, "MUL")
_name(0x64, "ABS")
_name(0x65, "NEG")
_name(0x66, "FLOOR")
_name(0x67, "CEILING")
_name(0x68, "ROUND", 4)
_name(0x6C, "NROUND", 4)
_name(0x70, "WCVTF")
_name(0x71, "DELTAP2")
_name(0x72, "DELTAP3")
_name(0x73, "DELTAC1")
_name(0x74, "DELTAC2")
_name(0x75, "DELTAC3")
_name(0x76, "SROUND")
_name(0x77, "S45ROUND")
_name(0x78, "JROT")
_name(0x79, "JROF")
_name(0x7A, "ROFF")
# 0x7B は未定義
_name(0x7C, "RUTG")
_name(0x7D, "RDTG")
_name(0x7E, "SANGW")
_name(0x7F, "AA")
_name(0x80, "FLIPPT")
_name(0x81, "FLIPRGON")
_name(0x82, "FLIPRGOFF")
# 0x83, 0x84 は未定義
_name(0x85, "SCANCTRL")
_name(0x86, "SDPVTL", 2)
_name(0x88, "GETINFO")
_name(0x89, "IDEF")
_name(0x8A, "ROLL")
_name(0x8B, "MAX")
_name(0x8C, "MIN")
_name(0x8D, "SCANTYPE")
_name(0x8E, "INSTCTRL")
# 0x8F, 0x90 は未定義
_name(0x91, "GETVARIATION")
# 0x92..0xAF は未定義
_name(0xB0, "PUSHB")
_name(0xB8, "PUSHW")
for _i in range(0xB1, 0xB8):
    _OP_NAMES[_i] = "PUSHB"
for _i in range(0xB9, 0xC0):
    _OP_NAMES[_i] = "PUSHW"
for _i in range(0xC0, 0xE0):
    _OP_NAMES[_i] = "MDRP"
for _i in range(0xE0, 0x100):
    _OP_NAMES[_i] = "MIRP"

# 汎用命令の (pops, pushes)。特殊命令 (push 系・分岐・CALL・
# loop 系・CLEAR・DUP/SWAP/ROLL/CINDEX/MINDEX/DEPTH 等) は
# transfer 側で個別処理する。
_BINARY = {
    0x50, 0x51, 0x52, 0x53, 0x54, 0x55, 0x5A, 0x5B,
    0x60, 0x61, 0x62, 0x63, 0x8B, 0x8C,
}
_UNARY = {
    0x56, 0x57, 0x5C, 0x64, 0x65, 0x66, 0x67,
    0x68, 0x69, 0x6A, 0x6B, 0x6C, 0x6D, 0x6E, 0x6F,
}
_EFFECT: dict[int, tuple[int, int]] = {}
for _op in _BINARY:
    _EFFECT[_op] = (2, 1)
for _op in _UNARY:
    _EFFECT[_op] = (1, 1)
for _op in (
    0x06, 0x07, 0x08, 0x09, 0x0A, 0x0B,      # SPVTL/SFVTL/SPVFS/SFVFS
    0x27,                                     # ALIGNPTS
    0x34, 0x35, 0x36, 0x37,                   # SHC/SHZ (1 pop)
    0x3A, 0x3B, 0x3E, 0x3F,                   # MSIRP/MIAP
    0x42, 0x44, 0x48, 0x70,                   # WS/WCVTP/SCFS/WCVTF
    0x81, 0x82,                               # FLIPRGON/FLIPRGOFF
    0x86, 0x87,                               # SDPVTL
    0x8E,                                     # INSTCTRL (2 pop)
):
    _EFFECT[_op] = (2, 0) if _op not in (0x34, 0x35, 0x36, 0x37) else (1, 0)
_EFFECT[0x0F] = (5, 0)                        # ISECT
for _op in (
    0x10, 0x11, 0x12, 0x13, 0x14, 0x15, 0x16,  # SRP/SZP/SZPS
    0x1A, 0x1D, 0x1E, 0x1F,                    # SMD/SCVTCI/SSWCI/SSW
    0x21, 0x29,                                # POP/UTP
    0x2E, 0x2F,                                # MDAP
    0x4F,                                      # DEBUG
    0x5E, 0x5F,                                # SDB/SDS
    0x76, 0x77,                                # SROUND/S45ROUND
    0x7E, 0x7F,                                # SANGW/AA
    0x85, 0x8D,                                # SCANCTRL/SCANTYPE
):
    _EFFECT[_op] = (1, 0)
for _op in (
    0x00, 0x01, 0x02, 0x03, 0x04, 0x05, 0x0E,  # SVTCA/SPVTCA/SFVTCA/SFVTPV
    0x18, 0x19, 0x1B, 0x30, 0x31, 0x3D,        # RTG/RTHG/ELSE/IUP/RTDG
    0x4D, 0x4E, 0x59, 0x7A, 0x7C, 0x7D,        # FLIPON/OFF/EIF/ROFF/RUTG/RDTG
):
    _EFFECT[_op] = (0, 0)
for _op in (0x43, 0x45, 0x46, 0x47, 0x88):     # RS/RCVT/GC/GETINFO
    _EFFECT[_op] = (1, 1)
for _op in (0x49, 0x4A):                       # MD
    _EFFECT[_op] = (2, 1)
for _op in (0x4B, 0x4C):                       # MPPEM/MPS
    _EFFECT[_op] = (0, 1)
for _op in (0x0C, 0x0D):                       # GPV/GFV
    _EFFECT[_op] = (0, 2)
for _op in range(0xC0, 0xE0):                  # MDRP
    _EFFECT[_op] = (1, 0)
for _op in range(0xE0, 0x100):                 # MIRP
    _EFFECT[_op] = (2, 0)

_LOOP_POPS = {          # opcode -> loop に対する pop 数の係数と定数項
    0x32: (1, 0), 0x33: (1, 0),   # SHP
    0x38: (1, 1),                 # SHPIX (点 loop 個 + 変位 1 個)
    0x39: (1, 0),                 # IP
    0x3C: (1, 0),                 # ALIGNRP
    0x80: (1, 0),                 # FLIPPT
}

# DELTAP/DELTAC は loop 変数ではなく頂上の件数オペランド k で
# pop 数が決まる (2k+1 個)。_transfer で個別処理する。
_DELTA_OPS = {0x5D, 0x71, 0x72, 0x73, 0x74, 0x75}


@dataclass(frozen=True)
class CallInfo:
    """fid_peak 表の値の詳細形。

    peak: fid を pop した後の深度に加算する内部ピーク上限
          (既存 HELPER_PEAK と同じ規約。引数は深度に含まれる)。
    nargs: 呼出が消費する引数数。不明なら None (保守的扱い)。
    nresults: 呼出が残す結果数 (既定 1)。
    """
    peak: int
    nargs: int | None = None
    nresults: int = 1


@dataclass(frozen=True)
class Instruction:
    pc: int
    opcode: int
    name: str
    operands: tuple[int, ...] = ()   # push 系の値。MDRP/MIRP はフラグ
    size: int = 1

    @property
    def end(self) -> int:
        return self.pc + self.size


@dataclass
class RegionReport:
    """1 領域 (トップレベル、または FDEF/IDEF 本体) の解析結果。

    kind='fdef'/'idef' の peak は本体入口深度 0 からの相対値で、
    引数分を含まない。exit_depth / min_depth も入口相対
    (負値は入口より下、すなわち引数消費を意味する)。
    区間の端が None の場合は無限 (+∞ / -∞)。
    """
    kind: str                      # 'top' | 'fdef' | 'idef'
    fid: int | None                # FDEF 番号 / IDEF opcode。不明は None
    start_pc: int
    end_pc: int
    peak: int | None               # unbounded なら None
    unbounded: bool = False
    exit_depth: tuple[int | None, int | None] | None = None
    min_depth: int | None = None
    warnings: tuple[str, ...] = ()


@dataclass
class StackPeakReport:
    """analyze_stack_peak の詳細結果。

    peak は全領域 peak の最大。FDEF 本体分は入口相対である点に
    注意 (RegionReport 参照)。warnings が空でない場合、その箇所
    については上限保証が崩れる (呼出側で FAIL 扱い推奨)。
    """
    peak: int | None               # unbounded なら None
    unbounded: bool
    regions: tuple[RegionReport, ...]
    warnings: tuple[str, ...] = ()
    unknown_opcodes: tuple[int, ...] = ()
    unknown_calls: tuple[int | None, ...] = ()

    @property
    def peak_or_sentinel(self) -> int:
        return UNBOUNDED_PEAK if self.peak is None else self.peak


def decode_instructions(
        code: bytes) -> tuple[list[Instruction], tuple[str, ...]]:
    """バイトコードを命令列へ decode する。切れた push は警告付き。"""
    code = bytes(code)
    instrs: list[Instruction] = []
    warnings: list[str] = []
    i = 0
    n = len(code)
    while i < n:
        pc = i
        b = code[i]
        i += 1
        if 0xB0 <= b <= 0xB7 or b == 0x40:          # PUSHB / NPUSHB
            if b == 0x40:
                if i >= n:
                    warnings.append(f"truncated_npushb@{pc}")
                    instrs.append(Instruction(pc, b, "NPUSHB", (), 1))
                    break
                cnt = code[i]
                i += 1
            else:
                cnt = b - 0xAF
            avail = min(cnt, n - i)
            if avail < cnt:
                warnings.append(f"truncated_push@{pc}")
            vals = tuple(code[i:i + avail])
            i += avail
            instrs.append(Instruction(
                pc, b, _OP_NAMES[b], vals, i - pc))
            continue
        if 0xB8 <= b <= 0xBF or b == 0x41:          # PUSHW / NPUSHW
            if b == 0x41:
                if i >= n:
                    warnings.append(f"truncated_npushw@{pc}")
                    instrs.append(Instruction(pc, b, "NPUSHW", (), 1))
                    break
                cnt = code[i]
                i += 1
            else:
                cnt = b - 0xB7
            avail = min(cnt, (n - i) // 2)
            if avail < cnt:
                warnings.append(f"truncated_push@{pc}")
            vals = tuple(
                struct.unpack_from(">h", code, i + 2 * k)[0]
                for k in range(avail))
            i += 2 * avail
            if avail < cnt:
                i = n
            instrs.append(Instruction(
                pc, b, _OP_NAMES[b], vals, i - pc))
            continue
        name = _OP_NAMES.get(b, f"UNKNOWN_{b:02X}")
        operands: tuple[int, ...] = ()
        if 0xC0 <= b <= 0xFF:                       # MDRP / MIRP フラグ
            operands = (b & 0x1F,)
        instrs.append(Instruction(pc, b, name, operands, 1))
    return instrs, tuple(warnings)


# --- 抽象状態 ---------------------------------------------------------------

_TOPS_LEN = 4
_MAX_TOP_SET = 8


@dataclass
class _State:
    lo: float = 0            # 深度下限 (-inf 可)
    hi: float = 0            # 深度上限 (+inf 可)
    vals: tuple | None = ()  # 既知スタック内容 (定数 int / 不明 None)
    base: int = 0            # vals の下にある相対深度 (入口消費で負)
    loop_lo: int = 1
    loop_hi: float = 1       # +inf 可
    # スタック上位 _TOPS_LEN 個の可能な定数値集合 (None=不明)。
    # 分岐合流で vals が失われても SLOOP 数・ジャンプオフセット・
    # fid の候補集合を保持するための抽象化。
    tops: tuple = (None,) * _TOPS_LEN
    # compiler45: スタック上位 _TOPS_LEN 個の証明区間
    # ((lo, hi)、端 None=未証明)。定数集合で表せない
    # クランプ形 (MAX(MIN(MPPEM, 2), 2) 等) の単点個数・
    # 有界個数・条件の真偽確定を保持するための抽象化で、
    # 区間規則は asm/raw 解析と同一 (_interval_fixed)。
    top_ivals: tuple = ((None, None),) * _TOPS_LEN

    def copy(self) -> "_State":
        return _State(self.lo, self.hi, self.vals, self.base,
                      self.loop_lo, self.loop_hi, self.tops,
                      self.top_ivals)


def _merge(a: _State | None, b: _State) -> _State:
    if a is None:
        return b.copy()
    out = a.copy()
    out.lo = min(a.lo, b.lo)
    out.hi = max(a.hi, b.hi)
    out.loop_lo = min(a.loop_lo, b.loop_lo)
    out.loop_hi = max(a.loop_hi, b.loop_hi)
    if not (a.vals is not None and a.vals == b.vals and a.base == b.base):
        out.vals = None
    tops = []
    for x, y in zip(a.tops, b.tops):
        if x is None or y is None:
            tops.append(None)
        else:
            union = x | y
            tops.append(union if len(union) <= _MAX_TOP_SET else None)
    out.tops = tuple(tops)
    ivals = []
    for x, y in zip(a.top_ivals, b.top_ivals):
        ivals.append((
            min(x[0], y[0]) if x[0] is not None
            and y[0] is not None else None,
            max(x[1], y[1]) if x[1] is not None
            and y[1] is not None else None))
    out.top_ivals = tuple(ivals)
    return out


def _same(a: _State | None, b: _State) -> bool:
    return (a is not None and a.lo == b.lo and a.hi == b.hi
            and a.vals == b.vals and a.base == b.base
            and a.loop_lo == b.loop_lo and a.loop_hi == b.loop_hi
            and a.tops == b.tops
            and a.top_ivals == b.top_ivals)


def _top_set(state: _State, depth_from_top: int = 0):
    """スタック上位の可能な定数値集合。不明は None。"""
    if depth_from_top < len(state.tops) \
            and state.tops[depth_from_top] is not None:
        return state.tops[depth_from_top]
    if state.vals is not None and depth_from_top < len(state.vals):
        v = state.vals[-1 - depth_from_top]
        if v is not None:
            return frozenset([v])
    return None


def _top(state: _State, depth_from_top: int = 0):
    """スタック上位の定数値 (一意な場合のみ)。不明・複数候補は None。"""
    s = _top_set(state, depth_from_top)
    if s is not None and len(s) == 1:
        return next(iter(s))
    return None


def _top_ival(state: _State, depth_from_top: int = 0):
    """スタック上位の証明区間 (lo, hi)。端 None は未証明。"""
    if depth_from_top < len(state.top_ivals):
        iv = state.top_ivals[depth_from_top]
        if iv != (None, None):
            return iv
    v = _top(state, depth_from_top)
    return (v, v) if v is not None else (None, None)


def _top_value(state: _State, depth_from_top: int = 0):
    """一意に確定する値。定数集合か単点区間 (compiler45)。"""
    v = _top(state, depth_from_top)
    if v is not None:
        return v
    lo, hi = _top_ival(state, depth_from_top)
    return lo if lo is not None and lo == hi else None


def _cond_possible(state: _State, depth_from_top: int = 0):
    """(真になり得るか, 偽になり得るか)。区間で確定すれば片側だけ。"""
    s = _top_set(state, depth_from_top)
    if s is not None:
        return any(c != 0 for c in s), 0 in s
    lo, hi = _top_ival(state, depth_from_top)
    if lo is not None and lo == hi:
        return lo != 0, lo == 0
    if (lo is not None and lo > 0) or (hi is not None and hi < 0):
        return True, False
    return True, True


def _apply(state: _State, pops_min: float, pops_max: float,
           produced: list, *, loop: tuple | None = None,
           force_unknown_vals: bool = False,
           produced_ivals: list | None = None) -> _State:
    """pops 区間と生成値列を適用した後継状態を返す。

    produced の要素は int (定数) / frozenset (候補集合) / None (不明)。
    produced_ivals は produced と同順の証明区間列 (省略時は
    定数・候補集合から導出する)。
    """
    out = state.copy()
    out.lo = state.lo - pops_max + len(produced)
    out.hi = state.hi - pops_min + len(produced)
    if pops_min == pops_max:
        pops = int(pops_min)
        tops = list(state.tops[pops:]) + [None] * min(pops, _TOPS_LEN)
        for v in produced:
            if isinstance(v, frozenset):
                entry = v if len(v) <= _MAX_TOP_SET else None
            elif v is None:
                entry = None
            else:
                entry = frozenset([v])
            tops = [entry] + tops[:_TOPS_LEN - 1]
        out.tops = tuple(tops[:_TOPS_LEN])
        ivals = list(state.top_ivals[pops:]) \
            + [(None, None)] * min(pops, _TOPS_LEN)
        for j, v in enumerate(produced):
            if produced_ivals is not None:
                entry_iv = produced_ivals[j]
            elif isinstance(v, frozenset) and v:
                entry_iv = (min(v), max(v))
            elif isinstance(v, int):
                entry_iv = (v, v)
            else:
                entry_iv = (None, None)
            ivals = [entry_iv] + ivals[:_TOPS_LEN - 1]
        out.top_ivals = tuple(ivals[:_TOPS_LEN])
    else:
        out.tops = (None,) * _TOPS_LEN
        out.top_ivals = ((None, None),) * _TOPS_LEN
    if (not force_unknown_vals and pops_min == pops_max
            and state.vals is not None):
        pops = int(pops_min)
        vals = state.vals
        base = state.base
        if pops <= len(vals):
            vals = vals[:len(vals) - pops] if pops else vals
        else:
            base -= pops - len(vals)
            vals = ()
        vals = vals + tuple(
            v if isinstance(v, int) else None for v in produced)
        if len(vals) > _MAX_TRACKED_VALS:
            out.vals = None
        else:
            out.vals = vals
            out.base = base
    else:
        out.vals = None
    if loop is not None:
        out.loop_lo, out.loop_hi = loop
    return out


def _wrap32(v: int) -> int:
    v &= 0xFFFFFFFF
    return v - 0x100000000 if v >= 0x80000000 else v


def _fold_binary(opcode: int, a, b):
    if a is None or b is None:
        return None
    if opcode == 0x60:
        return _wrap32(a + b)
    if opcode == 0x61:
        return _wrap32(a - b)
    if opcode == 0x63:                      # MUL: 26.6 固定小数
        # compiler31: 数学的 exact かつ中間積32bit内の場合
        # のみ畳み込む (compiler30 の MayLeak 側と統一)。
        # 従来は >>6 が無く a*b そのものを返していた。
        prod = a * b
        if prod % 64 == 0 and abs(prod) <= 2 ** 31 - 1:
            return prod // 64
        return None
    if opcode == 0x62:                      # DIV: 26.6 固定小数
        if b and (a * 64) % b == 0 \
                and abs(a * 64) <= 2 ** 31 - 1:
            return (a * 64) // b
        return None
    if opcode == 0x50:
        return int(a < b)
    if opcode == 0x51:
        return int(a <= b)
    if opcode == 0x52:
        return int(a > b)
    if opcode == 0x53:
        return int(a >= b)
    if opcode == 0x54:
        return int(a == b)
    if opcode == 0x55:
        return int(a != b)
    if opcode == 0x5A:
        return int(bool(a) and bool(b))
    if opcode == 0x5B:
        return int(bool(a) or bool(b))
    if opcode == 0x8B:
        return max(a, b)
    if opcode == 0x8C:
        return min(a, b)
    return None


def _fold_unary(opcode: int, a):
    if a is None:
        return None
    if opcode == 0x65:
        return _wrap32(-a)
    if opcode == 0x64:
        return _wrap32(abs(a))
    if opcode == 0x5C:
        return int(not a)
    if opcode in (0x56, 0x57):
        # compiler31: ODD/EVEN は round_state で丸めてから
        # 偶奇判定するため未知とする (従来の整数部判定は
        # ROFF 下でしか一致しなかった)。
        return None
    if opcode == 0x66:                      # FLOOR (64 単位)
        return a & ~63
    if opcode == 0x67:                      # CEILING
        # compiler43: near int32 max the result would be
        # 2**31 (outside the stack range); unknown there.
        v = -((-a) & ~63)
        return v if v <= 2 ** 31 - 1 else None
    return None                        # ROUND/NROUND は状態依存


def _fold_binary_set(opcode: int, a_set, b_set):
    if a_set is None or b_set is None:
        return None
    out = set()
    for a in a_set:
        for b in b_set:
            v = _fold_binary(opcode, a, b)
            if v is None:
                return None
            out.add(v)
            if len(out) > _MAX_TOP_SET:
                return None
    return frozenset(out)


def _fold_unary_set(opcode: int, a_set):
    if a_set is None:
        return None
    out = set()
    for a in a_set:
        v = _fold_unary(opcode, a)
        if v is None:
            return None
        out.add(v)
        if len(out) > _MAX_TOP_SET:
            return None
    return frozenset(out)


# compiler45: 区間規則の複写 (tsc._interval_fixed と同一規則。
# stackpeak は独立モジュールとして保つため複写し、一致は
# test_compiler45_k05 のランダム区間で照合する)。
_ROUND_MODES = {0x18: 'RTG', 0x19: 'RTHG', 0x3D: 'RTDG',
                0x7C: 'RUTG', 0x7D: 'RDTG', 0x7A: 'ROFF'}


def _round_value(mode, v):
    """Round F26Dot6 v under a plain round mode, or None.

    None when the mode is unknown (entry state, SROUND /
    S45ROUND) or v is an exact tie between two grid values
    (RTG: v mod 64 == 32, RTHG: v mod 64 == 0, RTDG:
    v mod 32 == 16): the tie direction is not fixed by the
    instruction-set prose, so a tie count stays unknown
    rather than assuming one VM's convention.  Non-tie
    nearest-grid results and the directed modes (RUTG
    ceiling, RDTG floor, ROFF identity) are mathematically
    unique.  The result wraps to signed 32 bits like every
    stack value.
    """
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
    result, and raw DEPTH carries the lower bound of
    the net stack length (compiler43).  MPS/GETINFO/
    GC/MD/RS/RCVT stay unproven.
    compiler45: this copy carries the same rules
    for the auxiliary analyses (ws_guard /
    stackpeak); fullpath._asm_interval, tsc and
    the storage_plan copy carry them for asm /
    raw columns.  The copies are checked for
    equality on random intervals in
    test_compiler45_k05."""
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


# --- 領域分割 ---------------------------------------------------------------

@dataclass
class _Region:
    kind: str
    fid: int | None
    instrs: list = field(default_factory=list)
    start_pc: int = 0
    end_pc: int = 0
    parent_def_pc: int | None = None   # 親領域中の FDEF/IDEF の pc
    after_endf_pc: int = 0             # 親が次に実行する pc
    warnings: list = field(default_factory=list)


def _split_regions(instrs: list[Instruction],
                   code_len: int) -> list[_Region]:
    top = _Region("top", None, start_pc=0, end_pc=code_len)
    regions = [top]
    stack = [top]
    prev_in_region: dict[int, Instruction | None] = {id(top): None}
    for ins in instrs:
        cur = stack[-1]
        if ins.opcode in (0x2C, 0x89):              # FDEF / IDEF
            cur.instrs.append(ins)
            prev = prev_in_region.get(id(cur))
            fid = None
            if (prev is not None and prev.end == ins.pc
                    and (prev.opcode in (0x40, 0x41)
                         or 0xB0 <= prev.opcode <= 0xBF)
                    and len(prev.operands) == 1):
                fid = prev.operands[0]
            child = _Region(
                "fdef" if ins.opcode == 0x2C else "idef", fid,
                start_pc=ins.end, end_pc=code_len,
                parent_def_pc=ins.pc, after_endf_pc=code_len)
            regions.append(child)
            stack.append(child)
            prev_in_region[id(child)] = None
            prev_in_region[id(cur)] = ins
        elif ins.opcode == 0x2D:                    # ENDF
            if len(stack) > 1:
                child = stack.pop()
                child.instrs.append(ins)
                child.end_pc = ins.end
                child.after_endf_pc = ins.end
                prev_in_region[id(stack[-1])] = ins
            else:
                cur.warnings.append(f"stray_endf@{ins.pc}")
                cur.instrs.append(ins)
                prev_in_region[id(cur)] = ins
        else:
            cur.instrs.append(ins)
            prev_in_region[id(cur)] = ins
    while len(stack) > 1:
        child = stack.pop()
        child.warnings.append(f"unclosed_{child.kind}@{child.start_pc}")
        child.end_pc = code_len
        child.after_endf_pc = code_len
    return regions


def _match_if(region: _Region):
    """IF/ELSE/EIF 対応表を作る。戻り値: (false_target, else_target)
    いずれも命令 index -> 後継 index (len(instrs) は領域出口)。"""
    n = len(region.instrs)
    false_target: dict[int, int] = {}
    else_target: dict[int, int] = {}
    frames: list[list] = []      # [if_idx, else_idx|None]
    depth_at_def = []
    for idx, ins in enumerate(region.instrs):
        if ins.opcode == 0x58:                      # IF
            frames.append([idx, None])
        elif ins.opcode == 0x1B:                    # ELSE
            if frames and frames[-1][1] is None:
                frames[-1][1] = idx
            else:
                region.warnings.append(f"unmatched_else@{ins.pc}")
        elif ins.opcode == 0x59:                    # EIF
            if frames:
                if_idx, else_idx = frames.pop()
                false_target[if_idx] = (
                    else_idx + 1 if else_idx is not None else idx + 1)
                if else_idx is not None:
                    else_target[else_idx] = idx + 1
            else:
                region.warnings.append(f"unmatched_eif@{ins.pc}")
        elif ins.opcode in (0x2C, 0x89) and frames:
            depth_at_def.append(ins.pc)
    for if_idx, else_idx in frames:
        region.warnings.append(
            f"unclosed_if@{region.instrs[if_idx].pc}")
        false_target[if_idx] = (
            else_idx + 1 if else_idx is not None else n)
        if else_idx is not None:
            else_target[else_idx] = n
    for pc in depth_at_def:
        region.warnings.append(f"fdef_inside_if@{pc}")
    return false_target, else_target


# --- 領域解析 ---------------------------------------------------------------

class _Analyzer:
    def __init__(self, regions, fid_peak, unknown_call_peak,
                 widen_after, idef_opcodes):
        self.regions = regions
        self.fid_peak = fid_peak          # fid -> CallInfo
        self.unknown_call_peak = unknown_call_peak
        self.widen_after = widen_after
        self.idef_opcodes = idef_opcodes
        self.unknown_opcodes: set[int] = set()
        self.unknown_calls: set = set()
        # pc -> (region, index) 全体表 (ジャンプ対象の検証用)
        self.pc_owner: dict[int, tuple[_Region, int]] = {}
        for region in regions:
            for idx, ins in enumerate(region.instrs):
                self.pc_owner[ins.pc] = (region, idx)
        self.def_child = {
            r.parent_def_pc: r for r in regions
            if r.parent_def_pc is not None}

    def _call_info(self, fid_set, pc, warnings):
        """fid 候補集合から (内部ピーク上限, nargs, nresults) を返す。

        候補が複数ある場合はピーク最大を取り、署名が全候補で
        一致する場合のみ nargs を確定する。不明候補が混ざれば
        unknown_call_peak と署名不明として扱う。
        """
        if fid_set is None:
            self.unknown_calls.add(None)
            warnings.add(f"unknown_call_fid=None@{pc}")
            return CallInfo(self.unknown_call_peak, None, 1)
        infos = []
        for fid in sorted(fid_set):
            if fid in self.fid_peak:
                infos.append(self.fid_peak[fid])
            else:
                self.unknown_calls.add(fid)
                warnings.add(f"unknown_call_fid={fid}@{pc}")
                infos.append(CallInfo(self.unknown_call_peak, None, 1))
        peak = max(i.peak for i in infos)
        if all(i.nargs is not None for i in infos) \
                and len({(i.nargs, i.nresults) for i in infos}) == 1:
            return CallInfo(peak, infos[0].nargs, infos[0].nresults)
        return CallInfo(peak, None, 1)

    def _jump_successors(self, region, ins, offset_set, state, warnings):
        """ジャンプ先 index のリスト。len(instrs) は出口。"""
        n = len(region.instrs)
        if offset_set is None:
            warnings.add(f"unknown_jump_offset@{ins.pc}")
            return list(range(n + 1))
        succs: list[int] = []
        for offset in sorted(offset_set):
            for s in self._jump_one(region, ins, offset, warnings):
                if s not in succs:
                    succs.append(s)
        return succs

    def _jump_one(self, region, ins, offset, warnings):
        n = len(region.instrs)
        target = ins.pc + offset
        if target == region.end_pc:
            return [n]
        owner = self.pc_owner.get(target)
        if owner is not None and owner[0] is region:
            return [owner[1]]
        if owner is not None:
            warnings.add(f"cross_region_jump@{ins.pc}->{target}")
        elif target < 0 or target > region.end_pc:
            warnings.add(f"jump_out_of_range@{ins.pc}->{target}")
        else:
            warnings.add(f"jump_not_on_boundary@{ins.pc}->{target}")
        return [n]      # その経路は終了扱い (警告で保証外を明示)

    def _transfer(self, region, idx, state, false_target, else_target,
                  warnings):
        """(後継 [(index, state)], ピーク候補) を返す。出口は index=len。"""
        ins = region.instrs[idx]
        op = ins.opcode
        n = len(region.instrs)
        nxt = idx + 1
        peak = state.hi

        def one(st, succ=nxt, pk=None):
            return [(succ, st)], max(peak, st.hi if pk is None else pk)

        # push 系
        if 0xB0 <= op <= 0xBF or op in (0x40, 0x41):
            return one(_apply(state, 0, 0, list(ins.operands)))
        # FDEF/IDEF: 本体を飛ばして ENDF の次へ
        if op in (0x2C, 0x89):
            child = self.def_child.get(ins.pc)
            after = child.after_endf_pc if child else ins.end
            owner = self.pc_owner.get(after)
            succ = owner[1] if owner and owner[0] is region else n
            return one(_apply(state, 1, 1, []), succ)
        if op == 0x2D:                              # ENDF
            if region.kind in ("fdef", "idef"):
                return one(state.copy(), n)
            return one(state.copy())
        if op == 0x58:                              # IF
            # compiler45: 区間で真偽が確定すれば片枝だけ。
            can_true, can_false = _cond_possible(state)
            st = _apply(state, 1, 1, [])
            succs = []
            if can_true:
                succs.append((nxt, st))
            if can_false:
                succs.append((false_target.get(idx, n), st.copy()))
            return succs, max(peak, st.hi)
        if op == 0x1B:                              # ELSE
            return one(state.copy(), else_target.get(idx, nxt))
        if op == 0x1C:                              # JMPR
            offset = _top_set(state)
            if offset is None:
                v = _top_value(state)
                offset = frozenset([v]) if v is not None else None
            st = _apply(state, 1, 1, [])
            return ([(s, st.copy()) for s in self._jump_successors(
                region, ins, offset, state, warnings)],
                max(peak, st.hi))
        if op in (0x78, 0x79):                      # JROT / JROF
            can_true, can_false = _cond_possible(state)
            offset = _top_set(state, 1)
            if offset is None:
                v = _top_value(state, 1)
                offset = frozenset([v]) if v is not None else None
            st = _apply(state, 2, 2, [])
            if op == 0x78:                         # JROT: 非0で跳ぶ
                take, fall = can_true, can_false
            else:                                   # JROF: 0で跳ぶ
                take, fall = can_false, can_true
            succs = []
            if fall:
                succs.append((nxt, st))
            if take:
                succs += [(s, st.copy()) for s in
                          self._jump_successors(
                              region, ins, offset, state, warnings)]
            return succs, max(peak, st.hi)
        if op == 0x17:                              # SLOOP
            v_set = _top_set(state)
            if v_set is not None:
                if min(v_set) < 0:
                    warnings.add(f"negative_sloop@{ins.pc}")
                    loop = (0, max(max(v_set), 0))
                else:
                    loop = (min(v_set), max(v_set))
            else:
                # compiler45: 有界区間は loop 区間そのもの。
                lo, hi = _top_ival(state)
                if lo is not None and lo < 0:
                    warnings.add(f"negative_sloop@{ins.pc}")
                loop = (max(lo, 0) if lo is not None else 0,
                        hi if hi is not None and hi >= 0 else
                        _INF if hi is None else 0)
            return one(_apply(state, 1, 1, [], loop=loop))
        if op in _LOOP_POPS:
            coef, const = _LOOP_POPS[op]
            pmin = coef * state.loop_lo + const
            pmax = (coef * state.loop_hi + const
                    if state.loop_hi != _INF else _INF)
            return one(_apply(state, pmin, pmax, [], loop=(1, 1)))
        if op in _DELTA_OPS:
            # 件数オペランド k (頂上) + (arg, pt/cvt) k 組を pop。
            # loop 変数は消費もリセットもされない。
            k_set = _top_set(state)
            if k_set is not None:
                if min(k_set) < 0:
                    warnings.add(f"negative_delta_count@{ins.pc}")
                    return one(_apply(state, 1, _INF, []))
                return one(_apply(state, 2 * min(k_set) + 1,
                                  2 * max(k_set) + 1, []))
            # compiler45: 有界区間 [lo, hi] (lo >= 0) は
            # pop 区間 [2lo+1, 2hi+1]。
            lo, hi = _top_ival(state)
            if lo is not None and lo < 0:
                warnings.add(f"negative_delta_count@{ins.pc}")
                return one(_apply(state, 1, _INF, []))
            if lo is not None and hi is not None:
                return one(_apply(state, 2 * lo + 1,
                                  2 * hi + 1, []))
            # k 不明: 件数自体の 1 個だけを下限とし、上限は
            # 無限として深度上限側を保守的に保つ。
            return one(_apply(state, 1, _INF, []))
        if op == 0x22:                              # CLEAR
            st = state.copy()
            st.tops = (None,) * _TOPS_LEN
            st.top_ivals = ((None, None),) * _TOPS_LEN
            if region.kind == "top":
                st.lo = st.hi = 0
                st.vals = ()
                st.base = 0
            else:
                # 入口深度 (引数+呼出側) が不明なため相対深度は
                # (-inf, 0]。上限側のみがピークに効く。
                st.lo = -_INF
                st.hi = 0
                st.vals = None
            return one(st)
        if op == 0x20:                              # DUP
            return one(_apply(
                state, 1, 1, [_top_set(state), _top_set(state)],
                produced_ivals=[_top_ival(state),
                                _top_ival(state)]))
        if op == 0x23:                              # SWAP
            return one(_apply(
                state, 2, 2, [_top_set(state), _top_set(state, 1)],
                produced_ivals=[_top_ival(state),
                                _top_ival(state, 1)]))
        if op == 0x8A:                              # ROLL
            return one(_apply(
                state, 3, 3, [_top_set(state, 1),
                              _top_set(state),
                              _top_set(state, 2)],
                produced_ivals=[_top_ival(state, 1),
                                _top_ival(state),
                                _top_ival(state, 2)]))
        if op == 0x25:                              # CINDEX
            k_set = _top_set(state)
            if k_set is None:
                v = _top_value(state)
                k_set = frozenset([v]) if v is not None else None
            copied = None
            copied_iv = (None, None)
            if k_set is not None and all(k >= 1 for k in k_set):
                parts = [_top_set(state, k) for k in k_set]
                if all(part is not None for part in parts):
                    union = frozenset().union(*parts)
                    copied = union if len(union) <= _MAX_TOP_SET else None
                ivs = [_top_ival(state, k) for k in k_set]
                copied_iv = (
                    min(iv[0] for iv in ivs)
                    if all(iv[0] is not None for iv in ivs)
                    else None,
                    max(iv[1] for iv in ivs)
                    if all(iv[1] is not None for iv in ivs)
                    else None)
            return one(_apply(state, 1, 1, [copied],
                              produced_ivals=[copied_iv]))
        if op == 0x26:                              # MINDEX (net -1)
            k = _top_value(state)
            if (k is not None and k >= 1 and state.vals is not None
                    and k < len(state.vals)):
                vals = list(state.vals[:-1])
                moved = vals.pop(len(vals) - k)
                vals.append(moved)
                st = _apply(state, 1, 1, [])
                st.vals = tuple(vals)
                st.base = state.base
                return one(st)
            st = _apply(state, 1, 1, [], force_unknown_vals=True)
            st.tops = (None,) * _TOPS_LEN
            st.top_ivals = ((None, None),) * _TOPS_LEN
            if k is not None and k >= 1:
                # 頂上は移動した要素そのもの。
                st.top_ivals = (_top_ival(state, k),) \
                    + st.top_ivals[1:]
            return one(st)
        if op == 0x24:                              # DEPTH
            v = None
            if region.kind == "top" and state.lo == state.hi \
                    and state.lo != _INF:
                v = int(state.lo)
            # compiler45: 深度区間そのものが値の区間
            # (呼出側深度は非負なので下限は 0 で切る)。
            iv = (max(0, int(state.lo))
                  if state.lo != -_INF else 0,
                  int(state.hi) if state.hi != _INF else None)
            return one(_apply(state, 0, 0, [v],
                              produced_ivals=[iv]))
        if op == 0x2B:                              # CALL
            fid = _top_value(state)
            fid_set = _top_set(state)
            if fid_set is None and fid is not None:
                fid_set = frozenset([fid])
            info = self._call_info(fid_set, ins.pc, warnings)
            cand = state.hi - 1 + info.peak
            if info.nargs is None:
                warnings.add(f"call_signature_unknown fid={fid}@{ins.pc}")
                st = _apply(state, 1, 1, [None] * info.nresults)
            else:
                st = _apply(state, 1 + info.nargs, 1 + info.nargs,
                            [None] * info.nresults)
            return one(st, pk=max(peak, cand, st.hi))
        if op == 0x2A:                              # LOOPCALL
            # 規約: ... count fid LOOPCALL (top が fid)。
            fid = _top_value(state)
            count = _top_value(state, 1)
            fid_set = _top_set(state)
            if fid_set is None and fid is not None:
                fid_set = frozenset([fid])
            info = self._call_info(fid_set, ins.pc, warnings)
            cand = state.hi - 2 + info.peak
            if info.nargs is None:
                warnings.add(
                    f"loopcall_signature_unknown fid={fid}@{ins.pc}")
                st = _apply(state, 2, 2, [])
                st.vals = None
                st.tops = (None,) * _TOPS_LEN
                st.top_ivals = ((None, None),) * _TOPS_LEN
            else:
                net = info.nresults - info.nargs
                st = _apply(state, 2, 2, [])
                st.vals = None
                st.tops = (None,) * _TOPS_LEN
                st.top_ivals = ((None, None),) * _TOPS_LEN
                if net > 0:
                    if count is None:
                        warnings.add(
                            f"loopcall_unbounded_growth@{ins.pc}")
                        st.hi = _INF
                        st.vals = None
                    else:
                        st.lo += count * net
                        st.hi += count * net
                        st.vals = None
                elif net < 0:
                    if count is None:
                        st.lo = -_INF
                        st.vals = None
                    else:
                        st.lo += count * net
                        st.hi += count * net
                        st.vals = None
            return one(st, pk=max(peak, cand, st.hi))
        if op == 0x91:                              # GETVARIATION
            warnings.add(f"getvariation_push_count_unknown@{ins.pc}")
            return one(_apply(state, 0, 0, [None]),
                       pk=max(peak, state.hi + self.unknown_call_peak))
        if op in _EFFECT:
            pops, pushes = _EFFECT[op]
            produced_ivals = None
            if op in _BINARY:
                produced = [_fold_binary_set(op, _top_set(state, 1),
                                             _top_set(state))]
                produced_ivals = [_interval_fixed(
                    op, _top_ival(state, 1), _top_ival(state))]
            elif op in _UNARY:
                produced = [_fold_unary_set(op, _top_set(state))]
                # 丸めモードは追跡しないため ODD/EVEN は
                # (0, 1)、ROUND/NROUND は未証明のまま。
                produced_ivals = [_interval_fixed(
                    op, _top_ival(state))]
            elif op == 0x4B:                       # MPPEM >= 0
                produced = [None]
                produced_ivals = [(0, None)]
            else:
                produced = [None] * pushes
            return one(_apply(state, pops, pops, produced,
                              produced_ivals=produced_ivals))
        # 未知命令 / IDEF 定義命令: 保守的扱い + 警告
        if op in self.idef_opcodes:
            warnings.add(f"idef_opcode_effect_unknown "
                         f"op=0x{op:02X}@{ins.pc}")
            st = state.copy()
            st.vals = None
            st.tops = (None,) * _TOPS_LEN
            st.top_ivals = ((None, None),) * _TOPS_LEN
            return one(st,
                       pk=max(peak, state.hi + self.unknown_call_peak))
        self.unknown_opcodes.add(op)
        warnings.add(f"unknown_opcode 0x{op:02X}@{ins.pc}")
        return one(_apply(state, 0, 0, [None]))

    def analyze_region(self, region: _Region) -> RegionReport:
        false_target, else_target = _match_if(region)
        warnings: set[str] = set(region.warnings)
        n = len(region.instrs)
        states: list[_State | None] = [None] * (n + 1)
        increases: list[int] = [0] * (n + 1)
        ival_increases: list[int] = [0] * (n + 1)
        peak = 0.0
        min_depth = 0.0
        if n == 0:
            return RegionReport(region.kind, region.fid,
                                region.start_pc, region.end_pc, 0,
                                False, (0, 0), 0,
                                tuple(sorted(warnings)))
        states[0] = _State()
        worklist = [0]
        in_queue = {0}
        while worklist:
            idx = worklist.pop()
            in_queue.discard(idx)
            state = states[idx]
            if state is None or idx >= n:
                continue
            min_depth = min(min_depth, state.lo)
            succs, cand = self._transfer(
                region, idx, state, false_target, else_target, warnings)
            peak = max(peak, cand)
            for succ, st in succs:
                min_depth = min(min_depth, st.lo)
                merged = _merge(states[succ], st)
                if _same(states[succ], merged):
                    continue
                old = states[succ]
                if old is not None and (merged.hi > old.hi
                                        or merged.lo < old.lo
                                        or merged.loop_hi > old.loop_hi):
                    increases[succ] += 1
                    if increases[succ] > self.widen_after:
                        # widening: 際限ない増減は無限へ倒す。
                        if merged.hi > old.hi:
                            merged.hi = _INF
                        if merged.lo < old.lo:
                            merged.lo = -_INF
                        if merged.loop_hi > old.loop_hi:
                            merged.loop_hi = _INF
                        if merged.hi == _INF or merged.lo == -_INF:
                            merged.vals = None
                if old is not None \
                        and merged.top_ivals != old.top_ivals:
                    # compiler45: 区間 hull は後方ジャンプで
                    # 際限なく広がり得る (増分ループ) ため、
                    # widen_after 回を超えて動き続ける端は
                    # 未証明へ倒して不動点停止を保つ。
                    ival_increases[succ] += 1
                    if ival_increases[succ] > self.widen_after:
                        widened = []
                        for (mlo, mhi), (olo, ohi) in zip(
                                merged.top_ivals, old.top_ivals):
                            if olo is not None and mlo is not None \
                                    and mlo < olo:
                                mlo = None
                            if ohi is not None and mhi is not None \
                                    and mhi > ohi:
                                mhi = None
                            widened.append((mlo, mhi))
                        merged.top_ivals = tuple(widened)
                if _same(states[succ], merged):
                    continue
                states[succ] = merged
                if succ < n and succ not in in_queue:
                    worklist.append(succ)
                    in_queue.add(succ)
        exit_state = states[n]
        unbounded = peak == _INF
        exit_depth = None
        if exit_state is not None:
            exit_depth = (
                None if exit_state.lo == -_INF else int(exit_state.lo),
                None if exit_state.hi == _INF else int(exit_state.hi))
        return RegionReport(
            kind=region.kind, fid=region.fid,
            start_pc=region.start_pc, end_pc=region.end_pc,
            peak=None if unbounded else int(peak),
            unbounded=unbounded,
            exit_depth=exit_depth,
            min_depth=None if min_depth == -_INF else int(min_depth),
            warnings=tuple(sorted(warnings)))


def _normalize_fid_peak(fid_peak) -> dict[int, CallInfo]:
    out: dict[int, CallInfo] = {}
    for fid, value in (fid_peak or {}).items():
        if isinstance(value, CallInfo):
            out[fid] = value
        elif isinstance(value, (tuple, list)):
            peak = value[0]
            nargs = value[1] if len(value) > 1 else None
            nresults = value[2] if len(value) > 2 else 1
            out[fid] = CallInfo(int(peak), nargs, int(nresults))
        else:
            out[fid] = CallInfo(int(value), None, 1)
    return out


def analyze_stack_peak(code: bytes, fid_peak=None, *,
                       unknown_call_peak: int = 16,
                       widen_after: int = 32) -> StackPeakReport:
    """詳細付き静的スタックピーク推定。

    fid_peak: fid -> int | CallInfo | (peak, nargs[, nresults])。
    戻り値の warnings が空でない場合、その箇所の上限は保証されない。
    """
    instrs, decode_warnings = decode_instructions(code)
    regions = _split_regions(instrs, len(code))
    idef_opcodes = {r.fid for r in regions
                    if r.kind == "idef" and r.fid is not None}
    analyzer = _Analyzer(regions, _normalize_fid_peak(fid_peak),
                         unknown_call_peak, widen_after, idef_opcodes)
    reports = tuple(analyzer.analyze_region(r) for r in regions)
    unbounded = any(r.unbounded for r in reports)
    peak = None if unbounded else max(
        (r.peak or 0 for r in reports), default=0)
    warnings = set(decode_warnings)
    for r in reports:
        warnings.update(r.warnings)
    return StackPeakReport(
        peak=peak, unbounded=unbounded, regions=reports,
        warnings=tuple(sorted(warnings)),
        unknown_opcodes=tuple(sorted(analyzer.unknown_opcodes)),
        unknown_calls=tuple(sorted(
            analyzer.unknown_calls,
            key=lambda v: (v is None, v))))


def static_stack_peak(code: bytes, fid_peak=None, *,
                      unknown_call_peak: int = 16) -> int:
    """既存 generate.static_stack_peak 互換 API。

    unbounded の場合は UNBOUNDED_PEAK を返す。警告の有無まで
    必要な呼出側は analyze_stack_peak を使うこと。
    """
    return analyze_stack_peak(
        code, fid_peak,
        unknown_call_peak=unknown_call_peak).peak_or_sentinel
