#!/usr/bin/env python3
"""Modify Profile の正規 Storage 単一割当計画 (仕様ドラフト §5.2 / §5.7.7)。

Standalone 側 fullpath.Compiler._allocation_plan と同じ領域順を、
BaseStorage オフセット付きで Modify 生成経路へ適用する:

  既存 [0, BaseStorage)          (保持。新規割当は踏まない)
  予約                            (BaseStorage==0 のときだけ新規1。
                                   BaseStorage>0 では既存スロット0が
                                   予約を兼ね、二重に確保しない)
  stab ホスト時間 (relocate 時)   (割当範囲先頭の専用1。§5.7.7.4(4))
  prep 大域変数
  prep scratch (呼出引数 spill) + shadow (下記 S の要素数ぶん)
  大域 tape
  グリフ共有エフェメラル          (全グリフ最大へ重ねる。各グリフ内は
                                   ローカル -> scratch -> shift 一時 ->
                                   stab 変数/フィールド -> tape)
  統一フレーム空間                (ユーザー関数 + 参照ヘルパ。呼出元
                                   連鎖の最長路で干渉割当し、同時に
                                   生きるフレームは重ならない)

生成側 (generate._generate) はこの計画だけを消費する。計画外の
スロット要求は黙って拡張せず診断で止める。TH101 / TH113 の境界判定は
呼び出し側が plan.standalone_total / plan.total_storage で行う:

  standalone_total > 65535  -> TH101 (プログラム自体が上限超過)
  total_storage    > 65535  -> TH113 (オフセット配置で上限超過)

shadow 対象 S は同一性で決める。大域集合 G は prep スカラーと大域
tape 全要素であり、必須集合 L はグリフ文脈 (グリフ scalar AST と
グリフ到達可能関数。prep のみ到達・prep_call のみ到達は除く。
直接 API の未到達関数は出力指定のためグリフ文脈に含む) の
言語レベル大域書込み (tape 定数添字は当該要素、動的添字は全要素)
と未知 raw WS[] (G 全体) の和集合である。asm が無くても対象になる。
既知 raw WS[] は割当によって G の同一性へ写る場合に S へ入るため、
shadow サイズ s を |L| から |G| まで昇順に探索する不動点規則で
決める: 各 s の割当で既知 raw WS[]/RS[] を分類し、
R(s) = L ∪ (既知 WS[] の G 同一性) とする。|R(s)| <= s で WS[]
禁止 (予約0・stab ホスト・shadow・他フレーム・scratch・文脈非所有・
既存スロット [0, BaseStorage)・範囲外) が無く、既知 RS[] が
[BaseStorage, 総量) 内 (予約0を除く) にある最小の s を採用し、
S は R(s) を含む辞書式最小の補完とする。有効な s が無ければ
|R(s)| <= s の最小 s で走査順最初の禁止を TH116 とする。
保存・復元生成は generate._generate が plan.shadow_targets /
plan.restore_glyphs を消費して行う (prep 末で保存、復元対象
グリフ = G を読む/書く・未知 WS[]/RS[] を含むグリフの先頭で復元)。
未知 WS[]/RS[] は生成時ガード (仕様 5.5.1、kit/patched/ws_guard.py)
で安全側に定義される: 許可区間 (G + 文脈所有非 scratch) 外への
WS[] 着地は no-op、範囲外 RS[] は 0 を返す。ガードを迂回し得る
raw 制御命令 (CALL/LOOPCALL/FDEF/IDEF/ENDF/ジャンプ/DEBUG/
GETVARIATION/未知 opcode/切断 push) は TH073 で止める
(静的禁止 WS[]/RS[] の TH116 が優先)。
"""
from __future__ import annotations

from dataclasses import dataclass, field

TH019 = "TH019"  # RecursiveCall
TH073 = "TH073"  # ModifyProfileConflict (計画不能な入力の停止)
TH116 = "TH116"  # StorageWriteViolation (予約/shadow/他フレーム/範囲外等)

# Modify stab 生成 (_stab_code) の確保量。K06 round2 統合で
# Continuous select=All も並行RNG生成 (D_s / D_{s+1} を頂点ごとに
# 同時進行) へ置換し、フィールドテープ 4P を廃止したため、
# stepping/select/P によらず一律20スロット (仕様5.6.2節8項、
# Standalone と同一)。固定部16は変数+spill の内部上限であり、
# 生成実使用が確保以下であることは generate._stab_code が照合する。
STAB_FIXED_SLOTS = 16
STAB_ALLOC_MIN = 20


def stab_alloc(stepping, npts: int) -> int:
    """stab 領域の確保量 (stepping/P によらず一律20)。"""
    return STAB_ALLOC_MIN

_BIN_HELPER = {'/': 'signed_tdiv', '%': 'signed_mod',
               '&': 'bitop', '|': 'bitop', '^': 'bitop',
               '<<': 'shl5', '>>': 'ashr_spec'}


class PlanError(Exception):
    """割当計画を作れない入力。code は診断コード。"""

    def __init__(self, code: str, message: str):
        super().__init__(f"{code}: {message}")
        self.code = code
        self.message = message


def _walk(node):
    if isinstance(node, tuple):
        yield node
        for x in node[1:]:
            yield from _walk(x)
    elif isinstance(node, list):
        for x in node:
            yield from _walk(x)


# --- MayLeakAsm 導出 (round11) -------------------------------------
# build_plan の may_leak_fns 省略時に functions から導出するための
# 複写。表と判定は tsc._RAW_FIXED / tsc.raw_may_leak /
# tsc.may_leak_fns と同一に保つこと (storage_plan は kit へ依存
# しないため複写する。scratch_demand の複写と同じ扱いで、
# 一致は test_k06_round11.py が tsc 側と照合する)。
_MAY_LEAK_FIXED = {}
def _ml_fx(codes, pops, pushes):
    for c in codes: _MAY_LEAK_FIXED[c] = (pops, pushes)
_ml_fx(range(0x00, 0x06), 0, 0)          # SVTCA/SPVTCA/SFVTCA
_ml_fx(range(0x06, 0x0C), 2, 0)          # SPVTL/SFVTL/SPVFS/SFVFS
_ml_fx((0x0C, 0x0D), 0, 2)               # GPV/GFV
_ml_fx((0x0E,), 0, 0)                    # SFVTPV
_ml_fx((0x0F,), 5, 0)                    # ISECT
_ml_fx(range(0x10, 0x18), 1, 0)          # SRP0-2/SZP0-2/SZPS/SLOOP
_ml_fx((0x18, 0x19), 0, 0)               # RTG/RTHG
_ml_fx((0x1A,), 1, 0)                    # SMD
_ml_fx(range(0x1D, 0x20), 1, 0)          # SCVTCI/SSWCI/SSW
_ml_fx((0x20,), 1, 2)                    # DUP
_ml_fx((0x21,), 1, 0)                    # POP
_ml_fx((0x23,), 2, 2)                    # SWAP
_ml_fx((0x24,), 0, 1)                    # DEPTH
_ml_fx((0x25,), 1, 1)                    # CINDEX
_ml_fx((0x26,), 2, 1)                    # MINDEX
_ml_fx((0x27,), 2, 0)                    # ALIGNPTS
_ml_fx((0x29,), 1, 0)                    # UTP
_ml_fx((0x2E, 0x2F), 1, 0)               # MDAP
_ml_fx((0x30, 0x31), 0, 0)               # IUP
_ml_fx(range(0x34, 0x38), 1, 0)          # SHC/SHZ (固定、loop非消費)
_ml_fx((0x3A, 0x3B), 2, 0)               # MSIRP
_ml_fx((0x3D,), 0, 0)                    # RTDG
_ml_fx((0x3E, 0x3F), 2, 0)               # MIAP
_ml_fx((0x42,), 2, 0)                    # WS
_ml_fx((0x43,), 1, 1)                    # RS
_ml_fx((0x44,), 2, 0)                    # WCVTP
_ml_fx((0x45,), 1, 1)                    # RCVT
_ml_fx((0x46, 0x47), 1, 1)               # GC
_ml_fx((0x48,), 2, 0)                    # SCFS
_ml_fx((0x49, 0x4A), 2, 1)               # MD
_ml_fx((0x4B, 0x4C), 0, 1)               # MPPEM/MPS
_ml_fx((0x4D, 0x4E), 0, 0)               # FLIPON/FLIPOFF
_ml_fx(range(0x50, 0x58), 2, 1)          # LT..EVEN (ODD/EVEN 1,1 below)
_MAY_LEAK_FIXED[0x56] = _MAY_LEAK_FIXED[0x57] = (1, 1)
_ml_fx((0x5A, 0x5B), 2, 1)               # AND/OR
_ml_fx((0x5C,), 1, 1)                    # NOT
_ml_fx((0x5E, 0x5F), 1, 0)               # SDB/SDS
_ml_fx(range(0x60, 0x64), 2, 1)          # ADD/SUB/DIV/MUL
_ml_fx(range(0x64, 0x68), 1, 1)          # ABS/NEG/FLOOR/CEILING
_ml_fx(range(0x68, 0x70), 1, 1)          # ROUND/NROUND
_ml_fx((0x70,), 2, 0)                    # WCVTF
_ml_fx((0x76, 0x77), 1, 0)               # SROUND/S45ROUND
_ml_fx((0x7A, 0x7C, 0x7D), 0, 0)         # ROFF/RUTG/RDTG
_ml_fx((0x7E, 0x7F), 1, 0)               # SANGW/AA
_ml_fx((0x81, 0x82), 2, 0)               # FLIPRGON/FLIPRGOFF
_ml_fx((0x85,), 1, 0)                    # SCANCTRL
_ml_fx((0x86, 0x87), 2, 0)               # SDPVTL
_ml_fx((0x88,), 1, 1)                    # GETINFO
_ml_fx((0x8A,), 3, 3)                    # ROLL
_ml_fx((0x8B, 0x8C), 2, 1)               # MAX/MIN
_ml_fx((0x8D,), 1, 0)                    # SCANTYPE
_ml_fx((0x8E,), 2, 0)                    # INSTCTRL
_ml_fx(range(0xC0, 0xE0), 1, 0)          # MDRP
_ml_fx(range(0xE0, 0x100), 2, 0)         # MIRP
# CLEAR・CALL/LOOPCALL・FDEF/ENDF/IDEF・JMPR/JROT/JROF・
# DEBUG/GETVARIATION・予約/未知 opcode は表に無く MayLeakAsm
# (保守的。CLEAR は受理されるリセット形、それ以外は各
# プロファイルで TH115/TH073 診断対象)。動的 pop の loop/
# デルタ系 (SHP/SHPIX/IP/ALIGNRP/FLIPPT・DELTAP/DELTAC) も
# 固定表には無いが、同一 raw 列内で pop 個数が定数確定する
# 場合は _raw_may_leak 自身が解決する (compiler29。仕様 5.1
# E09 の定数 loop/デルタ解決)。SHC/SHZ は輪郭/ゾーン番号
# 1個の固定効果で loop 消費命令ではない (compiler28/29)。

_ML_LOOP_POPS = {0x32: 0, 0x33: 0, 0x38: 1, 0x39: 0, 0x3C: 0,
              0x80: 0}   # opcode -> extra pops beyond loop
_ML_DELTA_OPS = {0x5D, 0x71, 0x72, 0x73, 0x74, 0x75}


def _ml_wrap32(v):
    return ((v + 2 ** 31) % 2 ** 32) - 2 ** 31


# tsc._ROUND_MODES / tsc._round_value の複写 (compiler31)。
_ML_ROUND_MODES = {0x18: 'RTG', 0x19: 'RTHG', 0x3D: 'RTDG',
                   0x7C: 'RUTG', 0x7D: 'RDTG', 0x7A: 'ROFF'}


def _ml_round_value(mode, v):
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
    return _ml_wrap32(r)


def _ml_fold_fixed(b, vals, round_mode=None):
    """Exact constant fold for count determination, or None.

    vals are popped top-first.  Only operations whose VM result
    is exact integer arithmetic are folded.  MUL/DIV fold only
    when the mathematical result is exact ((c*a) divisible by
    64, resp. (c*64) divisible by a) and the intermediate
    product fits in signed 32 bits, so the implementation-
    defined F26Dot6 rounding cannot change the value
    (compiler30; tsc._fold_fixed の複写)。ODD/EVEN は列内
    setter で証明できた平坦モード (RTG/RTHG/RTDG/RUTG/
    RDTG/ROFF) の下で同点でない場合のみ畳み込む
    (compiler31)。非 exact な MUL/DIV・モード未証明/
    SROUND/S45ROUND 下/同点の ODD/EVEN・エンジン補償量が
    固定されない ROUND/NROUND 由来の個数は未知のまま
    MayLeakAsm。
    """
    if any(v is None for v in vals):
        return None
    if len(vals) == 2:
        a, c = vals          # a = top, c = below it
        if b == 0x63:                    # MUL: (c * a) / 64
            p = c * a
            if p % 64 == 0 and abs(p) <= 2 ** 31 - 1:
                return p // 64
            return None
        if b == 0x62:                    # DIV: (c * 64) / a
            if a and (c * 64) % a == 0 \
                    and abs(c * 64) <= 2 ** 31 - 1:
                return (c * 64) // a
            return None
        r = {0x50: int(c < a), 0x51: int(c <= a),
             0x52: int(c > a), 0x53: int(c >= a),
             0x54: int(c == a), 0x55: int(c != a),
             0x5A: int(bool(c) and bool(a)),
             0x5B: int(bool(c) or bool(a)),
             0x60: _ml_wrap32(c + a), 0x61: _ml_wrap32(c - a),
             0x8B: max(c, a), 0x8C: min(c, a)}.get(b)
        return r
    if len(vals) == 1:
        a = vals[0]
        if b in (0x56, 0x57):            # ODD / EVEN
            r = _ml_round_value(round_mode, a)
            if r is None:
                return None
            odd = (r >> 6) & 1
            return int(odd if b == 0x56 else not odd)
        # compiler43: CEILING near int32 max would be
        # 2**31 (outside the stack range; wrap vs
        # saturate is not fixed), so it does not fold.
        return {0x5C: int(not a), 0x64: _ml_wrap32(abs(a)),
                0x65: _ml_wrap32(-a), 0x66: (a >> 6) << 6,
                0x67: -((-a >> 6) << 6)
                if -((-a >> 6) << 6) <= 2 ** 31 - 1
                else None}.get(b)
    return None


def _ml_interval_fixed(b, x, y=None, round_mode=None):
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
    wrap = _ml_wrap32
    single = lambda iv: iv[0] is not None and iv[0] == iv[1]
    nonzero = lambda iv: (iv[0] is not None and iv[0] > 0) \
        or (iv[1] is not None and iv[1] < 0)
    if y is None:
        if name in ('ODD', 'EVEN'):
            if single(x):
                rv = _ml_round_value(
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


def _raw_may_leak_state(code, entry_loop=None,
                        entry_round=None):
    """tsc._raw_may_leak_state の複写 (上記同期注記参照)。

    (may_leak, exit_loop) を返す。定数スタック (int または未知
    None) と loop レジスタの抽象解釈。入口 loop は、呼出側が
    証明した場合 (compiler30: 同一関数本体内で直前に連続する
    raw 文の証明済み出口 loop) のみ確定とし、それ以外は未知
    とする (生成列・呼出を挟んだ先行 raw や関数入口の値は
    任意であり得るため。関数入口 loop=1 は仮定しない)。
    loop 消費命令は個数が全経路で定数 >= 1 と証明できた場合
    だけ解決し (区間が単点へ潰れる形を含む、compiler42)、
    消費後 loop は 1。デルタ個数は列内定数
    n >= 0 のみ (単点区間を含む)。CINDEX/MINDEX は定数・範囲内添字の場合だけ
    自己完結とし、動的・範囲外添字は呼出元スタックを読み/
    動かし得るため MayLeakAsm とする (仕様 E09)。均衡かつ
    自己完結 (最終深度 0、列自身の push 未満を pop しない、
    分岐深度一致) と証明できないものは全て MayLeakAsm。
    exit_loop は may_leak が False の場合のみ意味を持つ。
    """
    if not isinstance(code, (bytes, bytearray)):
        return True, None, None
    stack = []       # int constants or None, bottom..top
    # Proven interval per stack element (compiler42):
    # a two-sided clamp keeps its interval and an
    # interval collapsed to one point proves the exact
    # loop/delta count or CINDEX/MINDEX index even
    # for a dynamic operand (MAX(MIN(v, 2), 2), MUL
    # by 0, AND with 0, a comparison the intervals
    # decide, a ROUND/SROUND-ODD result clamped to
    # one point).  The constant stack itself is
    # unchanged.
    ivals = []
    def effval(v, iv):
        if isinstance(v, int):
            return v
        return iv[0] if iv[0] is not None \
            and iv[0] == iv[1] else None
    loop = entry_loop if isinstance(entry_loop, int) \
        and entry_loop >= 1 else None
    # 列内 setter または前列から証明できた丸めモード
    # (compiler31/32、tsc._raw_may_leak_state 複写)。
    # 関数入口モードは仮定しない。
    round_mode = entry_round \
        if entry_round in _ML_ROUND_MODES.values() else None
    # frames: [entry_stack, entry_loop, entry_round,
    #          then_stack|None, then_loop, then_round,
    #          entry_ivals, then_ivals|None]
    frames = []
    i, n = 0, len(code)
    while i < n:
        b = code[i]; i += 1
        if 0xB0 <= b <= 0xB7:
            k = b - 0xB0 + 1
            if i + k > n: return True, None, None
            stack.extend(code[i:i + k])
            ivals.extend((v, v) for v in code[i:i + k])
            i += k
        elif 0xB8 <= b <= 0xBF:
            k = b - 0xB8 + 1
            if i + 2 * k > n: return True, None, None
            for j in range(k):
                v = int.from_bytes(
                    code[i + 2 * j:i + 2 * j + 2], 'big',
                    signed=True)
                stack.append(v); ivals.append((v, v))
            i += 2 * k
        elif b in (0x40, 0x41):
            if i >= n: return True, None, None
            k = code[i]; i += 1
            w = 1 if b == 0x40 else 2
            if i + w * k > n: return True, None, None
            for j in range(k):
                v = code[i + j] if w == 1 else \
                    int.from_bytes(
                        code[i + 2 * j:i + 2 * j + 2],
                        'big', signed=True)
                stack.append(v); ivals.append((v, v))
            i += w * k
        elif b == 0x58:                    # IF
            if not stack: return True, None, None
            stack.pop(); ivals.pop()
            frames.append([list(stack), loop, round_mode,
                           None, None, None,
                           list(ivals), None])
        elif b == 0x1B:                    # ELSE
            if not frames or frames[-1][3] is not None: return True, None, None
            frames[-1][3] = list(stack); frames[-1][4] = loop
            frames[-1][5] = round_mode
            frames[-1][7] = list(ivals)
            stack = list(frames[-1][0]); loop = frames[-1][1]
            round_mode = frames[-1][2]
            ivals = list(frames[-1][6])
        elif b == 0x59:                    # EIF
            if not frames: return True, None, None
            entry, entry_loop, entry_round, then, then_loop, \
                then_round, entry_iv, then_iv = frames.pop()
            other = then if then is not None else entry
            other_loop = then_loop if then is not None \
                else entry_loop
            other_round = then_round if then is not None \
                else entry_round
            other_iv = then_iv if then is not None \
                else entry_iv
            if len(other) != len(stack): return True, None, None
            stack = [x if x == y else None
                     for x, y in zip(other, stack)]
            ivals = [(min(a[0], c[0])
                      if a[0] is not None and c[0] is not None
                      else None,
                      max(a[1], c[1])
                      if a[1] is not None and c[1] is not None
                      else None)
                     for a, c in zip(other_iv, ivals)]
            loop = other_loop if other_loop == loop else None
            round_mode = other_round \
                if other_round == round_mode else None
        elif b == 0x17:                    # SLOOP
            if not stack: return True, None, None
            v = effval(stack.pop(), ivals.pop())
            loop = v if isinstance(v, int) and v >= 1 else None
        elif b in _ML_LOOP_POPS:
            if loop is None: return True, None, None
            pops = loop + _ML_LOOP_POPS[b]
            if len(stack) < pops: return True, None, None
            del stack[len(stack) - pops:]
            del ivals[len(ivals) - pops:]
            loop = 1
        elif b in _ML_DELTA_OPS:
            if not stack: return True, None, None
            v = effval(stack.pop(), ivals.pop())
            if not isinstance(v, int) or v < 0 \
                    or len(stack) < 2 * v:
                return True, None, None
            del stack[len(stack) - 2 * v:]
            del ivals[len(ivals) - 2 * v:]
        elif b == 0x20:                    # DUP
            if not stack: return True, None, None
            stack.append(stack[-1]); ivals.append(ivals[-1])
        elif b == 0x23:                    # SWAP
            if len(stack) < 2: return True, None, None
            stack[-1], stack[-2] = stack[-2], stack[-1]
            ivals[-1], ivals[-2] = ivals[-2], ivals[-1]
        elif b == 0x24:                    # DEPTH (caller depth)
            # compiler43: caller depth unknown but
            # non-negative, so DEPTH >= net stack length
            # before this push; upper end unproven.
            ivals.append((len(stack), None))
            stack.append(None)
        elif b in (0x25, 0x26):            # CINDEX / MINDEX
            if not stack: return True, None, None
            idx = effval(stack.pop(), ivals.pop())
            if not isinstance(idx, int) \
                    or not 1 <= idx <= len(stack):
                return True, None, None
            if b == 0x25:
                stack.append(stack[-idx])
                ivals.append(ivals[-idx])
            else:
                stack.append(stack.pop(-idx))
                ivals.append(ivals.pop(-idx))
        elif b == 0x8A:                    # ROLL
            if len(stack) < 3: return True, None, None
            a, c, d = stack.pop(), stack.pop(), stack.pop()
            ia, ic, idd = ivals.pop(), ivals.pop(), ivals.pop()
            stack.extend([c, a, d])
            ivals.extend([ic, ia, idd])
        elif b in _MAY_LEAK_FIXED:
            pops, pushes = _MAY_LEAK_FIXED[b]
            if len(stack) < pops: return True, None, None
            vals = [stack.pop() for _ in range(pops)]
            op_ivals = [ivals.pop() for _ in range(pops)]
            result = _ml_fold_fixed(b, vals, round_mode) \
                if pushes == 1 else None
            if pushes == 1 and isinstance(result, int):
                result_iv = (result, result)
            elif pushes == 1 and pops == 1:
                result_iv = _ml_interval_fixed(
                    b, op_ivals[0], round_mode=round_mode)
            elif pushes == 1 and pops == 2:
                result_iv = _ml_interval_fixed(
                    b, op_ivals[1], op_ivals[0],
                    round_mode=round_mode)
            elif pushes == 1 and b == 0x4B:   # MPPEM
                # compiler43: spec 7.3.4 item 1 states
                # ppem = MPPEM[] >= 0; MPS stays unproven.
                result_iv = (0, None)
            else:
                result_iv = (None, None)
            if b in _ML_ROUND_MODES:
                round_mode = _ML_ROUND_MODES[b]
            elif b in (0x76, 0x77):        # SROUND / S45ROUND
                round_mode = None
            stack.extend([result] * pushes)
            ivals.extend([result_iv] * pushes)
        else:
            return True, None, None
    return bool(frames) or bool(stack), loop, \
        round_mode




def _raw_may_leak(code) -> bool:
    """入口 loop 未知での MayLeak 判定 (tsc.raw_may_leak 複写)。"""
    return _raw_may_leak_state(code)[0]


# tsc._stmt_preserves_loop の複写 (compiler31)。共有ヘルパ名は
# vthelpers.fns のキー (kit へ依存しないため列挙で複写する。
# ヘルパ追加時は tsc 側と同時にここへ足すこと。足し忘れは
# 連鎖切断 = 保守側にだけ倒れる)。
_ML_LOOP_PRESERVING_STMTS = frozenset(
    ('decl', 'assign', 'twrite', 'tcompound', 'exprpop',
     'if', 'while', 'for'))
_ML_LOOP_PRESERVING_NODES = frozenset(
    ('decl', 'assign', 'twrite', 'tcompound', 'exprpop',
     'if', 'while', 'for', 'break', 'continue', 'return',
     'returnvoid', 'lit', 'var', 'un', 'bin', 'and', 'or',
     'tread', 'cast', 'cast2', 'ppem', 'rcvt', 'hcall'))
_ML_HELPERS = frozenset(
    ('tdiv_pos', 'signed_tdiv', 'signed_mod', 'mod_mul_div',
     'lerp32', 'schrage', 'bitop', 'shl', 'ashr', 'cast_px',
     'cast_funits', 'ashr_spec', 'shl5'))


def _ml_stmt_preserves_loop(st) -> bool:
    """tsc._stmt_preserves_loop の複写: loop レジスタを
    変えないことが証明できるスカラー文か。"""
    if not isinstance(st, tuple) or not st \
            or st[0] not in _ML_LOOP_PRESERVING_STMTS:
        return False
    for node in _walk(st):
        if not node or node[0] not in _ML_LOOP_PRESERVING_NODES:
            return False
        if node[0] == 'hcall':
            name = node[1] if len(node) >= 2 else None
            if name not in _ML_HELPERS and not (
                    isinstance(name, str)
                    and name.startswith('tz_')
                    and name[3:].isdigit()):
                return False
    return True


def _derive_may_leak_fns(functions) -> frozenset:
    """MayLeakAsm 関数集合 (tsc.may_leak_fns の複写、推移閉包)。

    functions: 名前 -> {'body': [...]} または本体リスト自体。
    build_plan は may_leak_fns 省略時 (None) にこれで導出し、
    明示集合が渡された場合も導出集合との和集合を取るため、
    空集合・誤った集合を渡しても保護 spill が計上漏れに
    ならない (round11 省略時導出、round12 和集合化。明示集合の
    余分な名前は過大計上方向にだけ残る)。
    公開名は may_leak_fns (build_plan の同名引数と衝突しない
    よう内部名を分ける)。"""
    direct, calls = set(), {}
    for name, fn in (functions or {}).items():
        body = fn.get('body') if isinstance(fn, dict) else fn
        calls[name] = set()
        # compiler30/31/32 (tsc.may_leak_fns 複写): トップ
        # レベル raw 文の間では証明済み出口 loop と出口
        # 丸めモードを次文の入口へ持ち越す。loop/丸め不変
        # と証明できる介在スカラー文
        # (_ml_stmt_preserves_loop) は連鎖を切らない。その他
        # の介在文・入れ子 raw で連鎖は切れ、入口 loop・
        # 入口丸めモードは未知に戻る。関数入口 loop=1・
        # 入口丸めモードは仮定しない。
        judged = set()
        if isinstance(body, list):
            entry_loop = None
            entry_round = None
            for st in body:
                if isinstance(st, tuple) and len(st) >= 2 \
                        and st[0] == 'raw':
                    leak, exit_loop, exit_round = \
                        _raw_may_leak_state(
                            st[1], entry_loop, entry_round)
                    judged.add(id(st))
                    if leak:
                        direct.add(name)
                        entry_loop = None
                        entry_round = None
                    else:
                        entry_loop = exit_loop
                        entry_round = exit_round
                elif not _ml_stmt_preserves_loop(st):
                    entry_loop = None
                    entry_round = None
        for node in _walk(body or []):
            if not node or id(node) in judged:
                continue
            if node[0] == 'raw' and len(node) >= 2 \
                    and _raw_may_leak(node[1]):
                direct.add(name)
            elif node[0] == 'call' and len(node) >= 2:
                calls[name].add(node[1])
    out = set(direct)
    changed = True
    while changed:
        changed = False
        for name, callees in calls.items():
            if name not in out and callees & out:
                out.add(name); changed = True
    return frozenset(out)


may_leak_fns = _derive_may_leak_fns


def _expr_may_leak(node, may_fns) -> bool:
    # may_fns=None は集合不明 (関数定義なしの単体呼出、round12):
    # 全ユーザー呼出を保守的に MayLeakAsm とみなす (過大計上側)。
    # 明示集合 (空集合含む) は呼出側の主張としてそのまま使う。
    if may_fns is None:
        return any(n and n[0] == 'call' and len(n) >= 2
                   for n in _walk(node))
    if not may_fns:
        return False
    return any(n and n[0] == 'call' and len(n) >= 2
               and n[1] in may_fns for n in _walk(node))


def scratch_demand(node, may_fns=None, functions=None) -> int:
    """同時に生きる spill スロット数の最大値。

    tsc.scratch_demand / fullpath.Compiler._scratch_demand と
    同一式。呼出引数 spill (引数 i の評価中は先行 i 本、最後の
    引数の評価中は len-1 本が生存) に加え、MayLeakAsm オペランド
    保護 spill (二項 s_lhs、tape 書込み s_addr、tape 複合代入
    s_addr+s_old / idx のみ MayLeakAsm 時 s_addr。仕様5.2 need()、
    round10) と、先行引数の後に MayLeakAsm 引数がある手組み
    hcall の全引数 spill (引数 i の評価中は先行 i 本が生存し、
    再読込まで全 len 本を保持。round11) を数える。may_fns は
    MayLeakAsm 関数集合。省略 (None、round12) 時は、functions=
    があれば関数定義から正確に導出し (明示 may_fns と併用時は
    和集合で計上漏れを防ぐ)、無ければ全ユーザー呼出を保守的に
    MayLeakAsm とみなす上限値を返す (正確値ではない)。
    functions なしの明示集合はそのまま使う。
    """
    if functions is not None:
        derived = _derive_may_leak_fns(functions)
        may_fns = derived if may_fns is None \
            else derived | frozenset(may_fns)
    if isinstance(node, list):
        return max([scratch_demand(x, may_fns) for x in node] + [0])
    if not isinstance(node, tuple) or not node:
        return 0
    k = node[0]
    if k == 'call' and len(node) >= 3:
        args = node[2]
        return max([min(i, len(args) - 1)
                    + scratch_demand(a, may_fns)
                    for i, a in enumerate(args)] + [0])
    if k == 'hcall' and len(node) >= 3 and isinstance(node[2], list):
        args = node[2]
        if len(args) >= 2 and any(_expr_may_leak(a, may_fns)
                                  for a in args[1:]):
            return max([len(args)] + [i + scratch_demand(a, may_fns)
                                      for i, a in enumerate(args)])
        return max([scratch_demand(a, may_fns) for a in args] + [0])
    if k == 'bin' and len(node) >= 4:
        return max(scratch_demand(node[2], may_fns),
                   (1 if _expr_may_leak(node[3], may_fns) else 0)
                   + scratch_demand(node[3], may_fns))
    if k == 'twrite' and len(node) >= 4:
        return max(scratch_demand(node[2], may_fns),
                   (1 if _expr_may_leak(node[3], may_fns) else 0)
                   + scratch_demand(node[3], may_fns))
    if k == 'tcompound' and len(node) >= 5:
        live = 2 if _expr_may_leak(node[4], may_fns) else \
            1 if _expr_may_leak(node[2], may_fns) else 0
        return max(scratch_demand(node[2], may_fns),
                   live + scratch_demand(node[4], may_fns))
    return max([scratch_demand(x, may_fns) for x in node[1:]] + [0])


def context_info(stmts, may_fns=None, functions=None) -> dict:
    """1文脈 (prep / グリフ / 関数) の名前・tape・呼出・ヘルパ・asm。

    may_fns 省略時の scratch 計上は scratch_demand と同じ
    (functions= で正確に導出、無ければ保守的上限。round12)。"""
    names, tapes, helpers, calls = [], [], set(), []
    has_asm = False
    for node in _walk(stmts or []):
        if not node:
            continue
        k = node[0]
        if k in ('decl', 'assign', 'var') and len(node) >= 2:
            if isinstance(node[1], str) and node[1] not in names:
                names.append(node[1])
        elif k == 'tape' and len(node) >= 3:
            # 非共有割当 (仕様3.3): 宣言出現ごとに長さを合算する。
            # ソース経路では兄弟 compute の同名 tape は name#occ へ
            # 改名済みで別同一性になり、直接 API の同名重複宣言も
            # 併合せず総和を確保する (長さ違いも同様)。
            tapes.append((node[1], int(node[2])))
        elif k == 'raw':
            has_asm = True
        elif k == 'bin' and len(node) >= 2 and node[1] in _BIN_HELPER:
            helpers.add(_BIN_HELPER[node[1]])
        elif k == 'tcompound' and len(node) >= 4 and node[3] in _BIN_HELPER:
            helpers.add(_BIN_HELPER[node[3]])
        elif k == 'cast' and len(node) >= 2:
            if node[1] == 'cpx':
                helpers.add('cast_px')
            elif node[1] == 'cfu':
                helpers.add('cast_funits')
            elif node[1] == 'cinp':
                helpers.add('signed_tdiv')
        elif k == 'cast2' and len(node) >= 2:
            ity = node[3] if len(node) > 3 else None
            if (node[1], ity) == ('px', 'funits') or \
                    (ity is None and node[1] == 'px'):
                helpers.add('cast_px')
            elif (node[1], ity) == ('funits', 'px') or \
                    (ity is None and node[1] == 'funits'):
                helpers.add('cast_funits')
            elif (node[1], ity) == ('int', 'px'):
                helpers.add('signed_tdiv')
        elif k == 'hcall' and len(node) >= 2:
            helpers.add(node[1])
        elif k == 'call' and len(node) >= 2:
            calls.append(node[1])
    return dict(names=names, tapes=tapes, helpers=helpers, calls=calls,
                scratch=scratch_demand(stmts or [], may_fns,
                                       functions=functions),
                has_asm=has_asm)


@dataclass
class StoragePlan:
    base_storage: int
    new_storage: int                 # BaseStorage 以降の新規スロット数
    total_storage: int               # base_storage + new_storage
    standalone_total: int            # BaseStorage=0 相当の総量 (TH101 用)
    regions: dict = field(default_factory=dict)   # 名前 -> (開始, サイズ)
    slot_map: dict = field(default_factory=dict)  # (scope, 名前) -> slot
    tape_map: dict = field(default_factory=dict)  # (scope, 名前) -> (base, n)
    # scope -> [(名前, base, n)] 宣言出現順の全 tape 割当。
    # 同名重複 (直接 API) でも各出現を初期化できるよう保持する。
    tape_allocs: dict = field(default_factory=dict)
    helpers: list = field(default_factory=list)  # tz_* 含む全ヘルパ
    tz_helpers: list = field(default_factory=list)
    scratch_pools: dict = field(default_factory=dict)  # scope -> (base, size)
    prep_globals: list = field(default_factory=list)
    shadow_base: int | None = None
    shadow_size: int = 0
    # [(大域スロット, shadow スロット)] 保存・復元生成の対象 S。
    # 大域スロット昇順 (= G 同一性順)。S が空なら shadow 確保なし。
    shadow_targets: list = field(default_factory=list)
    # G の同一性列: ('scalar', 名前) / ('tape', 名前, 添字)。
    # global_slots は同一性順の大域スロット列。
    global_identities: list = field(default_factory=list)
    global_slots: list = field(default_factory=list)
    # 必須集合 L と採用した S の同一性番号 (昇順)。
    mandatory_shadow: list = field(default_factory=list)
    shadow_identities: list = field(default_factory=list)
    # 復元対象グリフ集合 R (glyph index 昇順)。G を読む/書く、
    # 未知 WS[]/RS[] を含むグリフ。S が空なら復元列は出さない。
    restore_glyphs: list = field(default_factory=list)
    has_asm: bool = False
    glyph_ephemeral: int = 0
    glyph_sizes: dict = field(default_factory=dict)    # glyph index -> size
    shift_slots: dict = field(default_factory=dict)    # glyph index -> slot
    stab_bases: dict = field(default_factory=dict)     # glyph index -> base
    stab_allocs: dict = field(default_factory=dict)    # glyph index -> size
    helper_bases: dict = field(default_factory=dict)   # helper -> base
    frame_base: int = 0
    frame_size: int = 0
    frame_offsets: dict = field(default_factory=dict)  # ('fn'|'helper', 名前) -> offset
    # E03 生成時ガードの許可区間: {'prep': [(lo,hi)...],
    # 'glyph': [グリフ毎], 'fn': {名前: [...]}}。最大連続区間・昇順。
    ws_guard_intervals: dict = field(default_factory=dict)

    def region_sizes(self) -> dict:
        return {k: v[1] for k, v in self.regions.items()}


def _check_tape(name, length):
    if not (0 < length <= 65534):
        raise PlanError(TH073, f"tape {name!r} の長さ {length} が範囲外")


def _const_index(node):
    """tape 添字の定数値。定数でなければ None。"""
    if not isinstance(node, tuple) or not node:
        return None
    if node[0] == 'lit' and len(node) >= 2 \
            and isinstance(node[1], int):
        return node[1]
    if node[0] == 'un' and len(node) >= 3 and node[1] == '-':
        v = _const_index(node[2])
        return -v if v is not None else None
    if node[0] == 'bin' and len(node) >= 4:
        a, b = _const_index(node[2]), _const_index(node[3])
        if a is None or b is None:
            return None
        try:
            return {'+': a + b, '-': a - b, '*': a * b}.get(node[1])
        except Exception:  # noqa: BLE001
            return None
    return None


def _language_global_access(stmts, shadow_names, scalar_ids, tape_ids):
    """言語レベル大域アクセス (書込み同一性集合, 読むか)。

    shadow_names は当該文脈のローカル/パラメータ名 (大域名を隠す)。
    tape 定数添字書込みは生成時のクランプ先要素、動的添字は全要素。
    呼出先関数の内部は含めない (到達可能性で別途合算する)。"""
    writes: set = set()
    reads = False

    def tape_write_ids(name, index_node):
        start, length = tape_ids[name]
        idx = _const_index(index_node)
        if idx is None:
            return range(start, start + length)
        return [start + max(0, min(length - 1, idx))]

    def walk(node):
        nonlocal reads
        if isinstance(node, list):
            for x in node:
                walk(x)
            return
        if not isinstance(node, tuple) or not node:
            return
        k = node[0]
        if k in ('decl', 'assign') and len(node) >= 3:
            if node[1] in scalar_ids and node[1] not in shadow_names:
                writes.add(scalar_ids[node[1]])
            walk(node[2])
            return
        if k == 'var' and len(node) >= 2:
            if node[1] in scalar_ids and node[1] not in shadow_names:
                reads = True
            return
        if k in ('twrite', 'tcompound') and len(node) >= 4:
            if node[1] in tape_ids:
                writes.update(tape_write_ids(node[1], node[2]))
                if k == 'tcompound':
                    reads = True
            for x in node[2:]:
                walk(x)
            return
        if k == 'tread' and len(node) >= 3:
            if node[1] in tape_ids:
                reads = True
            walk(node[2])
            return
        if k == 'raw':
            return  # raw WS[]/RS[] は別途分類する
        for x in node[1:]:
            walk(x)

    walk(stmts or [])
    return writes, reads


def build_plan(*, base_storage: int, prep_stmts, top_tapes, glyphs,
               functions, helpers, helper_sizes, helper_deps,
               stab_reserve: int = 0, prep_call_name=None,
               root_helpers=(), may_leak_fns=None) -> StoragePlan:
    """単一割当計画を作る。

    glyphs: [{'scalar_stmts', 'stab' (dict|None), 'npts', 'needs_shift'}]
    functions: {名前: {'params': [...], 'body': [...]}}
      ここに渡された関数はすべて出力対象とする (ソース経路では
      到達可能な関数だけが渡される。直接 Program API では宣言自体が
      出力指定である)。ただしフレームは干渉割当で共有され得る。
    helpers: 依存閉包済み・依存順のヘルパ名リスト。
    root_helpers: prep/グリフ文脈の外 (stab 本体等) から呼ばれるヘルパ。
    may_leak_fns: MayLeakAsm 関数集合。省略 (None) 時は
      functions から導出して保護 spill を計上する (round11。
      従来の既定空集合では直接呼出側の渡し忘れで計上漏れに
      なっていた)。明示集合も導出集合との和集合を取る
      (round12): functions が手元にある以上、空集合・誤った
      集合の主張で計上漏れにはしない。明示集合の余分な名前は
      過大計上方向にだけ残る。
    """
    derived_may_leak = _derive_may_leak_fns(functions)
    may_leak_fns = derived_may_leak if may_leak_fns is None \
        else derived_may_leak | frozenset(may_leak_fns)
    if base_storage < 0:
        raise PlanError(TH073, f"BaseStorage {base_storage} が不正")
    if stab_reserve not in (0, 1):
        raise PlanError(TH073, f"stab_reserve {stab_reserve} が不正")
    if stab_reserve and base_storage == 0:
        # BaseStorage=0 では stab は予約スロット0を使う。別途確保しない。
        raise PlanError(TH073, "BaseStorage=0 で stab relocate 確保は不要")

    prep_info = context_info(prep_stmts, may_leak_fns)
    prep_globals = list(prep_info['names'])
    glyph_infos = [context_info(g.get('scalar_stmts'), may_leak_fns)
                   for g in glyphs]
    fn_infos = {n: context_info(f.get('body'), may_leak_fns)
                for n, f in functions.items()}

    # 呼出先の存在と再帰 (TH019) を計画段で止める
    all_calls = list(prep_info['calls']) + \
        [c for info in glyph_infos for c in info['calls']] + \
        [c for info in fn_infos.values() for c in info['calls']]
    if prep_call_name is not None:
        all_calls.append(prep_call_name)
    for c in all_calls:
        if c not in functions:
            raise PlanError(TH073, f"呼出先関数 {c!r} が未定義")
    visiting, done = set(), set()

    def visit_fn(n, path):
        if n in done:
            return
        if n in visiting:
            raise PlanError(
                TH019, "再帰呼出は禁止: " + " -> ".join(path + [n]))
        visiting.add(n)
        for c in fn_infos[n]['calls']:
            visit_fn(c, path + [n])
        visiting.discard(n)
        done.add(n)

    for n in functions:
        visit_fn(n, [])

    has_asm = prep_info['has_asm'] or \
        any(i['has_asm'] for i in glyph_infos) or \
        any(i['has_asm'] for i in fn_infos.values())

    # 大域 tape: top_tapes + prep 内 tape (同名は長さ一致を要求)
    global_tapes = []
    for name, length in list(top_tapes or []) + prep_info['tapes']:
        length = int(length)
        _check_tape(name, length)
        existing = dict(global_tapes).get(name)
        if existing is None:
            global_tapes.append((name, length))
        elif existing != length:
            raise PlanError(TH073, f"tape {name!r} の長さ宣言が一致しない")
    global_tape_names = {n for n, _ in global_tapes}
    for info in glyph_infos + list(fn_infos.values()):
        for name, length in info['tapes']:
            _check_tape(name, length)
            if name in global_tape_names:
                raise PlanError(
                    TH073, f"tape {name!r} が大域 tape と同名で再宣言されている")

    # --- フレームサイズと干渉オフセット ---
    frame_size_of = {}
    for n, f in functions.items():
        params = list(f.get('params', []))
        locals_ = [x for x in fn_infos[n]['names']
                   if x not in params and x not in prep_globals]
        frame_size_of[('fn', n)] = (
            len(params) + len(locals_) + fn_infos[n]['scratch']
            + sum(l for _t, l in fn_infos[n]['tapes']))
    for h in helpers:
        if h not in helper_sizes:
            raise PlanError(TH073, f"ヘルパ {h!r} のフレームサイズが不明")
        frame_size_of[('helper', h)] = int(helper_sizes[h])
    callers = {k: set() for k in frame_size_of}

    def add_edges(caller, info):
        # caller=None はルート文脈 (prep/グリフ): フレームを持たない
        if caller is None:
            return
        for c in info['calls']:
            callers[('fn', c)].add(caller)
        for h in info['helpers']:
            if ('helper', h) in callers:
                callers[('helper', h)].add(caller)

    for n in functions:
        add_edges(('fn', n), fn_infos[n])
    for h in helpers:
        for d in helper_deps.get(h, ()):
            if ('helper', d) in callers:
                callers[('helper', d)].add(('helper', h))
    offsets = {}

    def offset(k):
        if k not in offsets:
            offsets[k] = max([offset(c) + frame_size_of[c]
                              for c in callers[k]] + [0])
        return offsets[k]

    for k in frame_size_of:
        offset(k)
    frame_size = max([offsets[k] + frame_size_of[k]
                      for k in frame_size_of] + [0])

    # --- グリフ/関数レイアウト (shadow サイズに依らない相対配置) ---
    glyph_layouts = []
    glyph_eph = 0
    for g, info in zip(glyphs, glyph_infos):
        locals_ = [x for x in info['names'] if x not in prep_globals]
        at = len(locals_)
        layout = {'locals': locals_, 'scratch_off': at,
                  'scratch': info['scratch'], 'shift_off': None,
                  'stab_off': None, 'stab_alloc': 0, 'tapes': []}
        at += info['scratch']
        if g.get('needs_shift'):
            layout['shift_off'] = at
            at += 1
        if g.get('stab'):
            layout['stab_off'] = at
            layout['stab_alloc'] = stab_alloc(
                g['stab'].get('stepping'), int(g.get('npts', 0)))
            at += layout['stab_alloc']
        for name, length in info['tapes']:
            layout['tapes'].append((name, at, length))
            at += length
        layout['size'] = at
        glyph_layouts.append(layout)
        glyph_eph = max(glyph_eph, at)
    fn_layouts = {}
    for n, f in functions.items():
        params = list(f.get('params', []))
        locals_ = [x for x in fn_infos[n]['names']
                   if x not in params and x not in prep_globals]
        fn_layouts[n] = {
            'params': params, 'locals': locals_,
            'scratch_off': offsets[('fn', n)] + len(params) + len(locals_),
            'scratch': fn_infos[n]['scratch'],
            'frame_off': offsets[('fn', n)],
            'frame_size': frame_size_of[('fn', n)]}

    # --- 大域集合 G と必須集合 L ---
    global_identities = [('scalar', name) for name in prep_globals]
    scalar_ids = {name: i for i, name in enumerate(prep_globals)}
    tape_ids = {}
    for name, length in global_tapes:
        tape_ids[name] = (len(global_identities), length)
        global_identities.extend(
            ('tape', name, i) for i in range(length))
    n_global = len(global_identities)

    def reachable_from(roots):
        seen, stack = set(), list(roots)
        while stack:
            n = stack.pop()
            if n in seen or n not in functions:
                continue
            seen.add(n)
            stack.extend(fn_infos[n]['calls'])
        return seen

    # prep のみ到達 (prep_call のみ到達を含む) は S を拡大しない。
    # 直接 API の関数宣言は出力指定であり、prep のみ到達の場合を
    # 除きグリフ文脈として扱う (未到達関数も出力対象のため含む。
    # ソース経路では到達可能な関数だけが渡される)。
    glyph_reachable = [reachable_from(info['calls'])
                       for info in glyph_infos]
    prep_roots = list(prep_info['calls'])
    if prep_call_name is not None:
        prep_roots.append(prep_call_name)
    prep_reachable = reachable_from(prep_roots)
    glyph_reachable_all = set().union(*glyph_reachable) \
        if glyph_reachable else set()
    unreachable_roots = [n for n in functions
                         if n not in prep_reachable
                         and n not in glyph_reachable_all]
    glyph_context_fns = reachable_from(
        list(glyph_reachable_all) + unreachable_roots)

    fn_access = {}
    for n in functions:
        shadow_names = set(fn_layouts[n]['params']) \
            | set(fn_layouts[n]['locals'])
        fn_access[n] = _language_global_access(
            functions[n].get('body'), shadow_names, scalar_ids, tape_ids)
    glyph_access = []
    for info, g in zip(glyph_infos, glyphs):
        shadow_names = {x for x in info['names']
                        if x not in prep_globals}
        glyph_access.append(_language_global_access(
            g.get('scalar_stmts'), shadow_names, scalar_ids, tape_ids))

    mandatory: set = set()
    restore: set = set()
    for n in glyph_context_fns:
        mandatory.update(fn_access[n][0])
    for gi, (writes, reads) in enumerate(glyph_access):
        mandatory.update(writes)
        if writes or reads:
            restore.add(gi)
        for n in glyph_reachable[gi]:
            fn_writes, fn_reads = fn_access[n]
            if fn_writes or fn_reads:
                restore.add(gi)

    # raw WS[]/RS[] (走査順: prep -> グリフ -> 関数宣言順)
    raw_accesses = collect_raw_access(
        prep_stmts, [g.get('scalar_stmts') for g in glyphs], functions)

    def access_glyph_context(acc):
        return acc['context'] == 'glyph' or (
            acc['context'] == 'fn'
            and acc['fn_name'] in glyph_context_fns)

    for acc in raw_accesses:
        if acc['slot'] is not None or not access_glyph_context(acc):
            continue
        # 未知 WS[] は G 全体が必須、未知 RS[] は復元対象の材料。
        if acc['kind'] == 'WS':
            mandatory.update(range(n_global))
        if acc['context'] == 'glyph':
            restore.add(acc['glyph_index'])
        else:
            for gi in range(len(glyphs)):
                if acc['fn_name'] in glyph_reachable[gi]:
                    restore.add(gi)

    # --- shadow サイズの不動点探索 ---
    reserved = 1 if base_storage == 0 else 0
    globals_base = base_storage + reserved + stab_reserve
    prep_scratch_base = globals_base + len(prep_globals)
    shadow_base = prep_scratch_base + prep_info['scratch']
    global_tape_total = sum(l for _t, l in global_tapes)

    def layout_for(s):
        tape_base = shadow_base + s
        glyph_base = tape_base + global_tape_total
        frame_base = glyph_base + glyph_eph
        return tape_base, glyph_base, frame_base, frame_base + frame_size

    def global_identity_of(slot, tape_base):
        if globals_base <= slot < globals_base + len(prep_globals):
            return slot - globals_base
        if tape_base <= slot < tape_base + global_tape_total:
            return len(prep_globals) + (slot - tape_base)
        return None

    def ws_prohibition(acc, s, tape_base, glyph_base, frame_base, total):
        """既知 WS[] の禁止理由。許可なら None。"""
        slot = acc['slot']
        if slot == 0:
            return "予約スロット0"
        if slot < 0 or slot >= total:
            return "割当範囲外"
        if slot < base_storage:
            return "既存スロット"
        if stab_reserve and slot == base_storage + reserved:
            return "stab ホスト時間スロット"
        if shadow_base <= slot < shadow_base + s:
            return "shadow スロット"
        if prep_scratch_base <= slot < shadow_base:
            return "scratch"
        if global_identity_of(slot, tape_base) is not None:
            return None
        if glyph_base <= slot < glyph_base + glyph_eph:
            if acc['context'] != 'glyph':
                return "文脈非所有領域 (グリフ共有エフェメラル)"
            layout = glyph_layouts[acc['glyph_index']]
            off = slot - glyph_base
            if layout['scratch_off'] <= off < \
                    layout['scratch_off'] + layout['scratch']:
                return "scratch"
            if layout['shift_off'] is not None \
                    and off == layout['shift_off']:
                return "scratch (shift 一時)"
            if layout['stab_off'] is not None and layout['stab_off'] \
                    <= off < layout['stab_off'] + layout['stab_alloc']:
                return "scratch (stab)"
            return None
        if frame_base <= slot < total:
            if acc['context'] == 'fn':
                layout = fn_layouts[acc['fn_name']]
                if frame_base + layout['frame_off'] <= slot < \
                        frame_base + layout['frame_off'] \
                        + layout['frame_size']:
                    if frame_base + layout['scratch_off'] <= slot < \
                            frame_base + layout['scratch_off'] \
                            + layout['scratch']:
                        return "scratch"
                    return None
            return "他フレーム"
        return "文脈非所有領域"

    def rs_prohibition(acc, total):
        # 直接APIの生バイト列は最終座標: 既知RSは[0,total)内なら
        # 予約0・既存スロット含め区分問わず許可（仕様5.5.1）。
        # ソース経路の絶対RSはsource.py側で別途TH116/TH073判定。
        slot = acc['slot']
        if slot < 0 or slot >= total:
            return "割当範囲外"
        return None

    chosen_s = None
    chosen_required: set = set()
    fallback = None  # (|R|<=s の最小 s, 走査順最初の禁止 (acc, 理由))
    for s in range(len(mandatory), n_global + 1):
        tape_base, glyph_base, frame_base, total = layout_for(s)
        extra_required: set = set()
        first_prohibition = None
        for acc in raw_accesses:
            if acc['slot'] is None:
                continue
            if acc['kind'] == 'WS':
                if access_glyph_context(acc):
                    ident = global_identity_of(acc['slot'], tape_base)
                    if ident is not None and ident not in mandatory:
                        extra_required.add(ident)
                reason = ws_prohibition(
                    acc, s, tape_base, glyph_base, frame_base, total)
            else:
                reason = rs_prohibition(acc, total)
            if reason is not None and first_prohibition is None:
                first_prohibition = (acc, reason)
        if len(mandatory) + len(extra_required) <= s:
            if first_prohibition is None:
                chosen_s = s
                chosen_required = set(mandatory) | extra_required
                break
            if fallback is None:
                fallback = (s, first_prohibition)
    if chosen_s is None:
        # s=|G| では |R|<=s が必ず成り立つため fallback は存在する。
        s, (acc, reason) = fallback
        raise PlanError(
            TH116,
            f"asm {acc['kind']}[] スロット {acc['slot']} は{reason}への"
            f"{'書込み' if acc['kind'] == 'WS' else '読込み'} "
            f"(文脈={acc['context']} 関数={acc['fn_name']} "
            f"shadow サイズ s={s} 計画範囲 "
            f"[{base_storage}, {layout_for(s)[3]}))")
    # S は R(s) を含む辞書式最小の補完 (小さい同一性から埋める)。
    shadow_identities = set(chosen_required)
    for ident in range(n_global):
        if len(shadow_identities) >= chosen_s:
            break
        shadow_identities.add(ident)
    shadow_identities = sorted(shadow_identities)

    # 復元対象: 既知 WS[]/RS[] が最終割当で G を指すグリフも含む。
    tape_base, _gb, _fb, _total = layout_for(chosen_s)
    for acc in raw_accesses:
        if acc['slot'] is None \
                or global_identity_of(acc['slot'], tape_base) is None:
            continue
        if acc['context'] == 'glyph':
            restore.add(acc['glyph_index'])
        elif acc['context'] == 'fn':
            for gi in range(len(glyphs)):
                if acc['fn_name'] in glyph_reachable[gi]:
                    restore.add(gi)

    # --- 領域割当 ---
    plan = StoragePlan(base_storage=base_storage, new_storage=0,
                       total_storage=base_storage, standalone_total=0)
    plan.prep_globals = prep_globals
    cur = base_storage

    def region(name, size):
        nonlocal cur
        plan.regions[name] = (cur, size)
        cur += size
        return cur - size

    region('reserved', reserved)
    region('stab_host', stab_reserve)
    globals_base = region('prep_globals', len(prep_globals))
    for i, name in enumerate(prep_globals):
        plan.slot_map[('main', name)] = globals_base + i
    prep_scratch_base = region('prep_scratch', prep_info['scratch'])
    plan.scratch_pools['main'] = (prep_scratch_base, prep_info['scratch'])
    shadow_base = region('shadow', chosen_s)
    plan.shadow_base = shadow_base if chosen_s else None
    plan.shadow_size = chosen_s
    plan.has_asm = has_asm
    plan.global_identities = global_identities
    plan.mandatory_shadow = sorted(mandatory)
    plan.shadow_identities = shadow_identities
    plan.restore_glyphs = sorted(restore)
    plan.helpers = list(helpers)
    plan.tz_helpers = [h for h in helpers if h.startswith('tz_')]
    tape_base = region('global_tape', global_tape_total)
    at = tape_base
    for name, length in global_tapes:
        plan.tape_map[('global', name)] = (at, length)
        plan.tape_allocs.setdefault('global', []).append(
            (name, at, length))
        at += length
    # 同一性順の大域スロット (スカラー -> 大域 tape 要素) と
    # shadow 対応 (S の同一性昇順 = 大域スロット昇順)。
    plan.global_slots = (
        [globals_base + i for i in range(len(prep_globals))]
        + [tape_base + i for i in range(global_tape_total)])
    plan.shadow_targets = [
        (plan.global_slots[ident], shadow_base + pos)
        for pos, ident in enumerate(shadow_identities)]

    glyph_base = cur
    for gi, layout in enumerate(glyph_layouts):
        scope = f'glyph:{gi}'
        for i, x in enumerate(layout['locals']):
            plan.slot_map[(scope, x)] = glyph_base + i
        plan.scratch_pools[scope] = (
            glyph_base + layout['scratch_off'], layout['scratch'])
        if layout['shift_off'] is not None:
            plan.shift_slots[gi] = glyph_base + layout['shift_off']
        if layout['stab_off'] is not None:
            plan.stab_bases[gi] = glyph_base + layout['stab_off']
            plan.stab_allocs[gi] = layout['stab_alloc']
        for name, off, length in layout['tapes']:
            plan.tape_map[(scope, name)] = (glyph_base + off, length)
            plan.tape_allocs.setdefault(scope, []).append(
                (name, glyph_base + off, length))
        plan.glyph_sizes[gi] = layout['size']
    region('glyph_ephemeral', glyph_eph)
    plan.glyph_ephemeral = glyph_eph

    frame_base = region('frame', frame_size)
    plan.frame_base = frame_base
    plan.frame_size = frame_size
    plan.frame_offsets = dict(offsets)
    for n, f in functions.items():
        params = list(f.get('params', []))
        at = frame_base + offsets[('fn', n)]
        for x in params:
            plan.slot_map[(n, x)] = at
            at += 1
        for x in fn_infos[n]['names']:
            if x not in params and x not in prep_globals:
                plan.slot_map[(n, x)] = at
                at += 1
        plan.scratch_pools[n] = (at, fn_infos[n]['scratch'])
        at += fn_infos[n]['scratch']
        for name, length in fn_infos[n]['tapes']:
            plan.tape_map[(n, name)] = (at, length)
            plan.tape_allocs.setdefault(n, []).append(
                (name, at, length))
            at += length
    for h in helpers:
        plan.helper_bases[h] = frame_base + offsets[('helper', h)]

    # E03: ガード迂回 raw の拒否。静的禁止 WS[]/RS[] は上の
    # 不動点探索で TH116 として先に止まっているため、ここへ来る
    # 場合は TH073 が正しい診断になる。
    for ctx_stmts in ([prep_stmts]
                      + [g.get('scalar_stmts') for g in glyphs]
                      + [f.get('body') for f in functions.values()]):
        for node in _walk(ctx_stmts or []):
            if len(node) >= 2 and node[0] == 'raw' and isinstance(
                    node[1], (bytes, bytearray)):
                reason = raw_bypass_reason(bytes(node[1]))
                if reason is not None:
                    raise PlanError(TH073, reason)
    # E03 ガード許可区間: ws_prohibition が許可する既知 WS[]
    # スロット集合と一致させる (G + 文脈所有非 scratch)。
    def _merge(intervals):
        out = []
        for lo, hi in sorted(intervals):
            if hi <= lo:
                continue
            if out and lo <= out[-1][1]:
                out[-1] = (out[-1][0], max(out[-1][1], hi))
            else:
                out.append((lo, hi))
        return out

    def _minus(intervals, holes):
        out = list(intervals)
        for hlo, hhi in holes:
            nxt = []
            for lo, hi in out:
                if hhi <= lo or hlo >= hi:
                    nxt.append((lo, hi))
                else:
                    if lo < hlo:
                        nxt.append((lo, hlo))
                    if hhi < hi:
                        nxt.append((hhi, hi))
            out = nxt
        return out

    g_intervals = []
    if prep_globals:
        g_intervals.append((globals_base,
                            globals_base + len(prep_globals)))
    if global_tape_total:
        g_intervals.append((tape_base, tape_base + global_tape_total))
    glyph_intervals = []
    for layout in glyph_layouts:
        holes = [(glyph_base + layout['scratch_off'],
                  glyph_base + layout['scratch_off']
                  + layout['scratch'])]
        if layout['shift_off'] is not None:
            holes.append((glyph_base + layout['shift_off'],
                          glyph_base + layout['shift_off'] + 1))
        if layout['stab_off'] is not None:
            holes.append((glyph_base + layout['stab_off'],
                          glyph_base + layout['stab_off']
                          + layout['stab_alloc']))
        glyph_intervals.append(_merge(
            g_intervals + _minus(
                [(glyph_base, glyph_base + glyph_eph)], holes)))
    fn_intervals = {}
    for n in functions:
        layout = fn_layouts[n]
        lo = frame_base + layout['frame_off']
        holes = [(frame_base + layout['scratch_off'],
                  frame_base + layout['scratch_off']
                  + layout['scratch'])]
        fn_intervals[n] = _merge(g_intervals + _minus(
            [(lo, lo + layout['frame_size'])], holes))
    plan.ws_guard_intervals = {
        'prep': _merge(g_intervals), 'glyph': glyph_intervals,
        'fn': fn_intervals}
    plan.new_storage = cur - base_storage
    plan.total_storage = cur
    # BaseStorage=0 相当: 予約1が増え、relocate ホスト確保は消える
    plan.standalone_total = plan.new_storage \
        + (1 if base_storage > 0 else 0) - stab_reserve
    return plan


# --- asm 生バイト列の WS[] 書込み解析 -----------------------------------
# 直接 Program API の ('raw', bytes) 文脈用。ソース経路の asm WS/RS は
# 再配置不能として TH073 で止まる (source._check_asm_relocatable) ため、
# ここへ来るのは直接 API の生バイト列だけである。

# opcode -> (pops, pushes)。push 系・分岐・呼出・loop 系は個別処理。
_RAW_EFFECT = {}
# (2,1): 二項演算・MD・SCFS は (2,0) の SCFS を後で上書きする
for _op in (0x60, 0x61, 0x62, 0x63, 0x54, 0x55, 0x50, 0x51, 0x52, 0x53,
            0x5A, 0x5B, 0x8B, 0x8C, 0x49, 0x4A):
    _RAW_EFFECT[_op] = (2, 1)
# (2,0): MSIRP/WCVTP/WCVTF/FLIPRG/SPVTL/SFVTL/SPVFS/SFVFS/
# MIAP/SDPVTL/ALIGNPTS 等。compiler28 で VM 意味論と食い違う
# 旧値 (GPV/GFV (2,0)、RUTG/RDTG (2,0)、SDPVTL (1,0) 等) を
# 全数監査して是正した (_MAY_LEAK_FIXED・ws_guard._EFFECT・
# generate._RAW_FIXED_EFFECT・stackpeak と一致)。SHPIX は
# loop+1 pop のため固定表に入れず個別処理する。
for _op in (0x27, 0x3A, 0x3B, 0x44, 0x70, 0x48, 0x06, 0x07, 0x08,
            0x09, 0x0A, 0x0B, 0x3E, 0x3F, 0x81, 0x82, 0x86, 0x87,
            0x8E):
    _RAW_EFFECT[_op] = (2, 0)
_RAW_EFFECT.update({
    0x21: (1, 0), 0x43: (1, 1), 0x45: (1, 1), 0x4B: (0, 1),
    0x4C: (0, 1), 0x46: (1, 1), 0x47: (1, 1),
    0x88: (1, 1),   # GETINFO: selector を pop し結果を push
                    # (compiler27 で (0, 1) の誤りを是正。
                    # _MAY_LEAK_FIXED・ws_guard._EFFECT と一致)
    0x56: (1, 1), 0x57: (1, 1), 0x5C: (1, 1), 0x64: (1, 1),
    0x65: (1, 1), 0x66: (1, 1), 0x67: (1, 1),
    0x10: (1, 0), 0x11: (1, 0), 0x12: (1, 0), 0x13: (1, 0),
    0x14: (1, 0), 0x15: (1, 0), 0x16: (1, 0), 0x1A: (1, 0),
    0x1D: (1, 0), 0x1E: (1, 0), 0x1F: (1, 0),
    0x2E: (1, 0), 0x2F: (1, 0), 0x29: (1, 0),
    0x34: (1, 0), 0x35: (1, 0), 0x36: (1, 0), 0x37: (1, 0),
    0x5E: (1, 0), 0x5F: (1, 0), 0x76: (1, 0), 0x77: (1, 0),
    0x7E: (1, 0), 0x7F: (1, 0), 0x85: (1, 0), 0x8D: (1, 0),
    # GPV/GFV はベクトル成分2個を push、ISECT は5個を pop。
    0x0C: (0, 2), 0x0D: (0, 2), 0x0F: (5, 0),
    # SFVTPV/ROFF/RUTG/RDTG はスタックを触らない。
    0x00: (0, 0), 0x01: (0, 0), 0x02: (0, 0), 0x03: (0, 0),
    0x04: (0, 0), 0x05: (0, 0), 0x0E: (0, 0), 0x18: (0, 0),
    0x19: (0, 0), 0x30: (0, 0), 0x31: (0, 0), 0x3D: (0, 0),
    0x4D: (0, 0), 0x4E: (0, 0), 0x7A: (0, 0), 0x7C: (0, 0),
    0x7D: (0, 0),
    # 予約 opcode 0x7B/0x83/0x84/0x8F と DEBUG 0x4F は表に
    # 載せない (compiler28。予約は raw_bypass_reason が未知/
    # 予約として止め、DEBUG は _RAW_REJECT が止める)。
})
for _op in range(0xC0, 0xE0):      # MDRP[flag]
    _RAW_EFFECT[_op] = (1, 0)
for _op in range(0xE0, 0x100):     # MIRP[flag]
    _RAW_EFFECT[_op] = (2, 0)
for _op in (0x68, 0x69, 0x6A, 0x6B, 0x6C, 0x6D, 0x6E, 0x6F):
    _RAW_EFFECT[_op] = (1, 1)


_RAW_REJECT = {
    0x2A: 'LOOPCALL', 0x2B: 'CALL', 0x2C: 'FDEF', 0x2D: 'ENDF',
    0x89: 'IDEF', 0x1C: 'JMPR', 0x78: 'JROT', 0x79: 'JROF',
    0x4F: 'DEBUG', 0x91: 'GETVARIATION',
}
# SHC/SHZ (0x34-0x37) は輪郭/ゾーン番号1個だけを pop する
# 固定効果であり loop 個数には依存しない (compiler28 で
# _RAW_EFFECT へ移した)。SHPIX (0x38) は loop+1 pop。
_RAW_SPECIAL = {0x58, 0x1B, 0x59, 0x20, 0x22, 0x23, 0x24, 0x25,
                0x26, 0x8A, 0x17, 0x32, 0x33, 0x38, 0x39, 0x3C,
                0x80, 0x5D, 0x71, 0x72, 0x73, 0x74, 0x75, 0x42,
                0x43}


def raw_bypass_reason(code: bytes):
    """E03 ガードを迂回し得る raw 命令があれば理由文字列、無ければ None。

    CALL/LOOPCALL (呼出先が任意スロットを書き得る)、FDEF/IDEF/ENDF
    (本体の文脈が包含文脈と異なる・opcode 再定義)、相対ジャンプ
    (ガード挿入でオフセットも壊れる)、DEBUG/GETVARIATION、未知/
    予約 opcode、切断 push、IF 不整合を検出する。push オペランド
    中のバイトは命令として数えない。"""
    i = 0
    depth = 0
    while i < len(code):
        opc = code[i]
        i += 1
        if opc in _RAW_REJECT:
            return (f"raw {_RAW_REJECT[opc]}[] は生成時ガードを"
                    "迂回し得るため Modify 直接 API では使えない")
        if 0xB0 <= opc <= 0xB7:
            n = opc - 0xAF
            if i + n > len(code):
                return "raw PUSHB オペランドが切断している"
            i += n
        elif 0xB8 <= opc <= 0xBF:
            n = opc - 0xB7
            if i + 2 * n > len(code):
                return "raw PUSHW オペランドが切断している"
            i += 2 * n
        elif opc in (0x40, 0x41):
            if i >= len(code):
                return "raw NPUSH オペランドが切断している"
            n = code[i]
            i += 1 + (1 if opc == 0x40 else 2) * n
            if i > len(code):
                return "raw NPUSH オペランドが切断している"
        elif opc == 0x58:
            depth += 1
        elif opc == 0x59:
            depth -= 1
            if depth < 0:
                return "raw EIF が IF と対応していない"
        elif opc in _RAW_SPECIAL or opc in _RAW_EFFECT:
            continue
        else:
            return (f"raw 未知/予約 opcode 0x{opc:02X} は生成時"
                    "ガードで安全に扱えない")
    if depth:
        return "raw IF が EIF と対応していない"
    return None


def _analyze_raw_access(code: bytes, cvt_refs=None) -> list:
    """生バイト列中の WS[]/RS[] アクセス列 [(種別, スロット)] を返す。

    cvt_refs にリストを渡すと、同じ走査で CVT 添字参照
    (命令名, 証明区間 (lo, hi)) もそこへ集める (compiler73。
    lo/hi の None はその端が証明できないことを表す)。対象は
    RCVT (添字は第1ポップ)、WCVTP/WCVTF (スタック
    [添字, 値] で添字は第2ポップ)、MIAP/MIRP (スタック
    [点, cvt] で添字は第1ポップ)、DELTAC1..3 (ペア
    (arg, cvt) の cvt 側。個数が単点確定しない場合は
    証明不能として1件記録する)。呼出・ジャンプ・
    FDEF/IDEF・切断 push・未知 opcode は、CVT 参照を
    含み得る/復号できないため証明不能として記録する
    (生成経路では raw_bypass_reason が先に TH073 で止める)。

    定数確定スロットは int、動的・不明 (MPPEM/RS 由来、未知呼出、
    FDEF 本体、復号不能) は None。未知呼出・FDEF 本体は未知 WS[] と
    未知 RS[] の両方として記録する。定数スタック追跡 + ADD/SUB 等の
    定数畳み込み、IF/ELSE 合流、SLOOP/DELTAP 個数解決を含む。
    文としての raw は空スタック開始を前提とする。

    compiler45: 定数スタックと平行に証明区間スタックを持ち、
    単点へ潰れる区間の loop/デルタ個数・CINDEX/MINDEX 添字を
    asm/raw 解析・生成時ガード (ws_guard) と同じ規則で解決する
    (従来は個数が未知化して追跡が切れ、消費者より下の定数
    スロットが動的分類のままガード対象になっていた)。
    スロット自体は定数スタックでのみ確定し、区間単点
    スロットは compiler42 の裁定どおり動的のままである。
    個数が未知のままの消費者は追跡スタックごと捨て、後続の
    CINDEX/DEPTH が消費済み要素を複製・計測しないようにする。
    入口 loop=1・入口深度=追跡長の前提は従来どおりで、
    入口依存 raw は残FAILである。
    """
    writes: list = []
    stack: list = []
    ivals: list = []
    loop_const = 1
    round_mode = None
    depth_unknown = False
    branches: list = []   # (入口状態, then終了状態|None)
    i = 0
    unknown_iv = (None, None)

    def pop(n=1):
        vals = []
        for _ in range(n):
            vals.append(stack.pop() if stack else None)
            if ivals:
                ivals.pop()
        return vals

    def pop_iv(n=1):
        vals, ivs = [], []
        for _ in range(n):
            vals.append(stack.pop() if stack else None)
            ivs.append(ivals.pop() if ivals else unknown_iv)
        return vals, ivs

    def effval(v, iv):
        if isinstance(v, int):
            return v
        return iv[0] if iv[0] is not None and iv[0] == iv[1] \
            else None

    def lose_tracking():
        nonlocal stack, ivals, depth_unknown
        stack = []
        ivals = []
        depth_unknown = True

    def record_cvt(name, iv):
        if cvt_refs is not None:
            cvt_refs.append((name, iv))

    while i < len(code):
        opc = code[i]
        i += 1
        if 0xB0 <= opc <= 0xB7:                    # PUSHB[n]
            n = opc - 0xAF
            if i + n > len(code):
                writes.extend([('WS', None), ('RS', None)])
                record_cvt('不明命令', unknown_iv); break
            stack.extend(code[i:i + n])
            ivals.extend((v, v) for v in code[i:i + n])
            i += n
        elif 0xB8 <= opc <= 0xBF:                  # PUSHW[n]
            n = opc - 0xB7
            if i + 2 * n > len(code):
                writes.extend([('WS', None), ('RS', None)])
                record_cvt('不明命令', unknown_iv); break
            for k in range(n):
                v = int.from_bytes(
                    code[i + 2 * k:i + 2 * k + 2], 'big',
                    signed=True)
                stack.append(v)
                ivals.append((v, v))
            i += 2 * n
        elif opc in (0x40, 0x41):                  # NPUSHB / NPUSHW
            if i >= len(code):
                writes.extend([('WS', None), ('RS', None)])
                record_cvt('不明命令', unknown_iv); break
            n = code[i]; i += 1
            w = 1 if opc == 0x40 else 2
            if i + w * n > len(code):
                writes.extend([('WS', None), ('RS', None)])
                record_cvt('不明命令', unknown_iv); break
            for k in range(n):
                v = code[i + k] if w == 1 else int.from_bytes(
                    code[i + 2 * k:i + 2 * k + 2], 'big',
                    signed=True)
                stack.append(v)
                ivals.append((v, v))
            i += w * n
        elif opc in (0x2C, 0x89):                  # FDEF / IDEF: 本体不明
            writes.extend([('WS', None), ('RS', None)])
            record_cvt('FDEF/IDEF', unknown_iv)
            pop(1)
            depth = 1
            while i < len(code) and depth:
                if code[i] in (0x2C, 0x89):
                    depth += 1
                elif code[i] == 0x2D:
                    depth -= 1
                i += 1
        elif opc == 0x58:                          # IF
            pop(1)
            branches.append(((list(stack), list(ivals),
                              loop_const, round_mode,
                              depth_unknown), None))
        elif opc == 0x1B:                          # ELSE
            if branches:
                entry, _then = branches[-1]
                branches[-1] = (entry, (list(stack), list(ivals),
                                        loop_const, round_mode,
                                        depth_unknown))
                stack, ivals = list(entry[0]), list(entry[1])
                loop_const, round_mode = entry[2], entry[3]
                depth_unknown = entry[4]
            else:
                lose_tracking()
        elif opc == 0x59:                          # EIF
            if branches:
                entry, then = branches.pop()
                other = then if then is not None else entry
                o_stack, o_ivals, o_loop, o_round, o_depth = other
                if len(o_stack) != len(stack):
                    depth_unknown = True
                    stack = [None] * max(len(o_stack), len(stack))
                    ivals = [unknown_iv] * len(stack)
                else:
                    stack = [a if a == b else None
                             for a, b in zip(o_stack, stack)]
                    ivals = [(min(a[0], c[0])
                              if a[0] is not None
                              and c[0] is not None else None,
                              max(a[1], c[1])
                              if a[1] is not None
                              and c[1] is not None else None)
                             for a, c in zip(o_ivals, ivals)]
                loop_const = o_loop if o_loop == loop_const \
                    else None
                round_mode = o_round if o_round == round_mode \
                    else None
                depth_unknown = depth_unknown or o_depth
            else:
                stack = [None] * len(stack)
                ivals = [unknown_iv] * len(stack)
        elif opc in (0x2A, 0x2B):                  # LOOPCALL / CALL
            writes.extend([('WS', None), ('RS', None)])
            record_cvt('CALL', unknown_iv)
            pop(2 if opc == 0x2A else 1)
            stack = [None]
            ivals = [unknown_iv]
            depth_unknown = True
        elif opc in (0x1C, 0x78, 0x79):            # JMPR / JROT / JROF
            record_cvt('ジャンプ', unknown_iv)
            pop(1 if opc == 0x1C else 2)
            stack = [None] * len(stack)
            ivals = [unknown_iv] * len(stack)
            depth_unknown = True
        elif opc == 0x20:                          # DUP
            stack.append(stack[-1] if stack else None)
            ivals.append(ivals[-1] if ivals else unknown_iv)
        elif opc == 0x22:                          # CLEAR
            stack = []
            ivals = []
            depth_unknown = False
        elif opc == 0x23:                          # SWAP
            if len(stack) >= 2:
                stack[-1], stack[-2] = stack[-2], stack[-1]
                ivals[-1], ivals[-2] = ivals[-2], ivals[-1]
            else:
                stack = [None] * 2
                ivals = [unknown_iv] * 2
                depth_unknown = True
        elif opc == 0x24:                          # DEPTH
            if depth_unknown:
                stack.append(None)
                ivals.append((0, None))
            else:
                stack.append(len(stack))
                ivals.append((len(stack), len(stack)))
        elif opc == 0x25:                          # CINDEX
            vals, ivs = pop_iv(1)
            idx = effval(vals[0], ivs[0])
            if isinstance(idx, int) and 1 <= idx <= len(stack):
                stack.append(stack[-idx])
                ivals.append(ivals[-idx])
            else:
                stack.append(None)
                ivals.append(unknown_iv)
        elif opc == 0x26:                          # MINDEX
            vals, ivs = pop_iv(1)
            idx = effval(vals[0], ivs[0])
            if isinstance(idx, int) and 1 <= idx <= len(stack):
                stack.append(stack.pop(-idx))
                ivals.append(ivals.pop(-idx))
            else:
                stack = [None] * len(stack)
                ivals = [unknown_iv] * len(stack)
        elif opc == 0x8A:                          # ROLL
            vals, ivs = pop_iv(3)
            a, b, c = vals
            stack.extend([b, a, c])
            ivals.extend([ivs[1], ivs[0], ivs[2]])
        elif opc == 0x17:                          # SLOOP
            vals, ivs = pop_iv(1)
            v = effval(vals[0], ivs[0])
            loop_const = v if isinstance(v, int) and v >= 1 \
                else None
        elif opc in (0x32, 0x33, 0x38, 0x39, 0x3C, 0x80):
            # SHP/IP/ALIGNRP/FLIPPT 系: loop_const 個を消費。
            # SHPIX は変位1個を加えた loop_const+1 個 (compiler28。
            # 旧実装は固定 (2, 0) で loop!=1 の分類がずれていた)。
            if loop_const is None:
                lose_tracking()
            else:
                pop(loop_const + (1 if opc == 0x38 else 0))
            loop_const = 1
        elif opc in (0x5D, 0x71, 0x72, 0x73, 0x74, 0x75):
            vals, ivs = pop_iv(1)                  # DELTAP/C
            v = effval(vals[0], ivs[0])
            if isinstance(v, int) and v >= 0:
                _pair_vals, pair_ivs = pop_iv(2 * v)
                if opc in (0x73, 0x74, 0x75):
                    # DELTAC ペアは (arg, cvt) の順に push され、
                    # ポップ順は cvt, arg, cvt, arg ... である。
                    for iv in pair_ivs[0::2]:
                        record_cvt('DELTAC', iv)
            else:
                if opc in (0x73, 0x74, 0x75):
                    # 個数が単点確定しない DELTAC は、どの
                    # スタック要素が cvt 添字か証明できない。
                    record_cvt('DELTAC', unknown_iv)
                lose_tracking()
        elif opc == 0x42:                          # WS: [..., slot, value]
            _value, slot = pop(2)
            writes.append(('WS', slot))
        elif opc == 0x43:                          # RS: [..., slot] -> value
            slot = pop(1)[0]
            writes.append(('RS', slot))
            stack.append(None)
            ivals.append(unknown_iv)
        else:
            eff = _RAW_EFFECT.get(opc)
            if eff is None:
                record_cvt('不明命令', unknown_iv)
                stack = [None] * len(stack)
                ivals = [unknown_iv] * len(stack)
                continue
            pops, pushes = eff
            vals, ivs = pop_iv(pops)
            if opc == 0x45:                        # RCVT
                record_cvt('RCVT', ivs[0])
            elif opc in (0x44, 0x70):              # WCVTP/WCVTF
                record_cvt('WCVTP' if opc == 0x44 else 'WCVTF',
                           ivs[1])
            elif opc in (0x3E, 0x3F):              # MIAP
                record_cvt('MIAP', ivs[0])
            elif opc >= 0xE0:                      # MIRP
                record_cvt('MIRP', ivs[0])
            # compiler31: MUL/DIV は数学的 exact かつ中間積
            # 32bit内の場合のみ畳み込む (_ml_fold_fixed)。
            # ODD/EVEN は列内 setter で証明できた平坦モード
            # 下の非同点のみ。ROUND/NROUND は畳み込まない。
            result = _ml_fold_fixed(opc, vals, round_mode) \
                if pushes == 1 else None
            if pushes == 1 and isinstance(result, int):
                result_iv = (result, result)
            elif pushes == 1 and pops == 1:
                result_iv = _ml_interval_fixed(
                    opc, ivs[0], round_mode=round_mode)
            elif pushes == 1 and pops == 2:
                result_iv = _ml_interval_fixed(
                    opc, ivs[1], ivs[0], round_mode=round_mode)
            elif pushes == 1 and opc == 0x4B:      # MPPEM >= 0
                result_iv = (0, None)
            else:
                result_iv = unknown_iv
            if opc in _ML_ROUND_MODES:
                round_mode = _ML_ROUND_MODES[opc]
            elif opc in (0x76, 0x77):              # SROUND/S45ROUND
                round_mode = None
            stack.extend([result] * pushes)
            ivals.extend([result_iv] * pushes)
    return writes


def analyze_raw_access(code: bytes) -> list:
    """生バイト列中の WS[]/RS[] アクセス列 (_analyze_raw_access)。"""
    return _analyze_raw_access(code)


def analyze_raw_cvt(code: bytes) -> list:
    """生バイト列中の CVT 添字参照列 [(命令名, 証明区間)] を返す。

    区間 (lo, hi) の端が None の場合はその端が証明できない
    (負・範囲外になり得る) ことを表す (compiler73)。"""
    refs: list = []
    _analyze_raw_access(code, refs)
    return refs


def analyze_raw_ws(code: bytes) -> list:
    """生バイト列中の WS[] 書込みスロット列 (analyze_raw_access の射影)。"""
    return [slot for kind, slot in analyze_raw_access(code)
            if kind == 'WS']


def collect_raw_access(prep_stmts, glyph_stmts_list, functions) -> list:
    """AST 中の ('raw', bytes) から raw アクセス列を走査順に返す。

    各要素は dict(context='prep'|'glyph'|'fn', glyph_index, fn_name,
    kind='WS'|'RS', slot)。スロット None は動的・不明。走査順は
    prep -> グリフ (index 順) -> 関数 (宣言順) で、各 AST 内は
    出現順である。"""
    out = []

    def walk(node, ctx, glyph_index, fn_name):
        if isinstance(node, tuple):
            if len(node) >= 2 and node[0] == 'raw' \
                    and isinstance(node[1], (bytes, bytearray)):
                for kind, slot in analyze_raw_access(bytes(node[1])):
                    out.append({'context': ctx,
                                'glyph_index': glyph_index,
                                'fn_name': fn_name,
                                'kind': kind, 'slot': slot})
                return
            for x in node[1:]:
                walk(x, ctx, glyph_index, fn_name)
        elif isinstance(node, list):
            for x in node:
                walk(x, ctx, glyph_index, fn_name)

    walk(prep_stmts or [], 'prep', None, None)
    for gi, stmts in enumerate(glyph_stmts_list or []):
        walk(stmts or [], 'glyph', gi, None)
    for name, f in (functions or {}).items():
        walk(f.get('body') or [], 'fn', None, name)
    return out


def collect_raw_ws(prep_stmts, glyph_stmts_list, functions) -> list:
    """AST 中の ('raw', bytes) から (文脈, 関数名|None, スロット) 列。

    WS[] のみ。文脈は 'prep' / 'glyph' / 'fn'。
    スロット None は動的・不明。"""
    return [(acc['context'], acc['fn_name'], acc['slot'])
            for acc in collect_raw_access(
                prep_stmts, glyph_stmts_list, functions)
            if acc['kind'] == 'WS']


def collect_raw_cvt(prep_stmts, glyph_stmts_list, functions) -> list:
    """AST 中の ('raw', bytes) から raw CVT 添字参照列を返す。

    各要素は dict(context='prep'|'glyph'|'fn', glyph_index,
    fn_name, name, interval)。走査順は collect_raw_access と
    同じく prep -> グリフ (index 順) -> 関数 (宣言順) である
    (compiler73)。"""
    out = []

    def walk(node, ctx, glyph_index, fn_name):
        if isinstance(node, tuple):
            if len(node) >= 2 and node[0] == 'raw' \
                    and isinstance(node[1], (bytes, bytearray)):
                for name, iv in analyze_raw_cvt(bytes(node[1])):
                    out.append({'context': ctx,
                                'glyph_index': glyph_index,
                                'fn_name': fn_name,
                                'name': name, 'interval': iv})
                return
            for x in node[1:]:
                walk(x, ctx, glyph_index, fn_name)
        elif isinstance(node, list):
            for x in node:
                walk(x, ctx, glyph_index, fn_name)

    walk(prep_stmts or [], 'prep', None, None)
    for gi, stmts in enumerate(glyph_stmts_list or []):
        walk(stmts or [], 'glyph', gi, None)
    for name, f in (functions or {}).items():
        walk(f.get('body') or [], 'fn', None, name)
    return out
