#!/usr/bin/env python3
"""True# 生成器 -> Modify Profile 連携経路。

従来 modify_proto.Payload は「オフセット適用済みバイト列の手渡し」だった。
本モジュールはその前段を担う:

1. 実フォントから対象グリフ輪郭を抽出する (複合=TH032、輪郭なし=TH069。
   曲線輪郭は on/off-curve フラグ付きで抽出し、曲線極値セレクタ
   ('curve_align', 輪郭番号, 'Top'|'Bottom'|'Left'|'Right') を受ける)。
2. modify_proto.plan_bases で BaseFDEF/BaseCVT/BaseStorage を確定する。
3. storage_plan.build_plan で BaseStorage オフセット付き正規 Storage
   単一割当計画 (予約/prep大域/scratch+shadow/大域tape/グリフ共有
   エフェメラル/統一フレーム) を作り、TH101 (プログラム自体の超過) と
   TH113 (オフセット総量の超過) を境界判定する。
4. 生成器 (geo.py + tsc.py + vthelpers.py) は計画だけを消費して
   FDEF番号・CVT索引・Storageスロットへオフセットを生成時に織り込む。
   計画外スロット要求・計画範囲外の実使用・申告 (計画) と実生成
   (new_storage / 使用スロット集合) の食い違いは TH073 で止める。
   共有ヘルパは使用式から到達可能なものだけを再配置して生成する。
5. modify_proto.modify_file で原子的に書き出す。

対応モード: Keep+Append、全コンポーネント Replace、コンポーネント
混在 (ベースはコンポーネントごと。孤立参照が証明できない場合は
make_plan が TH073 で止める)。

MIRP cut-in (仕様ドラフト 5.7.7.5): Keep+Append の生成 ConstrainTo は
MIRP[0x00] (round=0, minimum_distance=0) を使う。既存ヒント実行後の
座標に対して生成 CVT 距離が cvt_cut_in フォールバックで黙って
無視されるのを防ぐためである。AlignToGrid (MDAP/MDRP) は通常フラグ。
Replace では既存ヒントが無いため通常フラグ MIRP[0x1D] を使う。

第3段で対応: True# ソース連携 (source.py、fullpath 検証付き対応構文
サブセット)、stab 本体 (Discrete/Continuous All/RandomSinglePoint
Discrete、例外・glitch)、非2048 UPEM 一般化 cast、when EdgeRef・
複数区間、混在モード、CFG 抽象解釈による max_stack 推定
(stackpeak.py)。
ソース連携第2段: compute/prep 本体/asm (再配置不能命令を除く)/
Touch/InterpolateBetween/metrics/kerning/compose 一致無操作を接続。
shadow 保存・復元: 大域集合 G (prep スカラー + 大域 tape 全要素) の
うち計画が同一性・不動点規則で決めた S を prep 末で保存し、
復元対象グリフ (G を読む/書く・未知 WS[]/RS[] を含むグリフ) の
生成列先頭 (Keep+Append では GS 初期化列の直後、Phase 1 相当の前)
で S 全要素を復元する。asm が無くてもグリフ文脈の言語レベル
大域書込みは対象になる。直接 Program API の asm 生バイト列
WS[]/RS[] 定数スロットは計画段で分類し、予約0・stab ホスト・
shadow・他フレーム・scratch・文脈非所有・既存スロット・範囲外は
TH116 とする。未知 WS[] は G 全体をバックアップする。
未対応 (FAIL として明記): フル型推論、曲線ステム抽出の全面規範化、
stab Continuous+RandomSinglePoint、compose 構造変更、asm リーク
厳密解析。動的 WS[]/RS[] は生成時ガードで安全側に定義済み
(仕様 5.5.1: 許可区間外 WS[] は no-op、範囲外 RS[] は 0)。
"""
from __future__ import annotations

import struct
import sys
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_KIT = _HERE.parent / "kit" / "patched"
for _p in (str(_HERE), str(_KIT)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import modify_proto as mp  # noqa: E402
import storage_plan as _splan  # noqa: E402
import stackpeak as _stackpeak  # noqa: E402
import geo  # noqa: E402
import tsc  # noqa: E402
import ws_guard  # noqa: E402
import vthelpers as H  # noqa: E402
from vtlib import P, PC32, op  # noqa: E402

TH002 = "TH002"  # UnresolvedDoF
TH004 = "TH004"  # UndefinedSelector (参照チェッカ側の割当)
TH032 = "TH032"  # CompositeGlyphGeometry
TH067 = "TH067"  # AmbiguousSelectorExtraction
TH069 = "TH069"  # EmptyGlyphSideEffectDisallowed
TH101 = "TH101"  # StorageOverflow

# 共有ヘルパ依存 (vthelpers.fns の ('call', ...) 参照から確定)。
HELPER_DEPS = {
    "tdiv_pos": (),
    "signed_tdiv": ("tdiv_pos",),
    "signed_mod": ("tdiv_pos",),
    "mod_mul_div": ("tdiv_pos",),
    "lerp32": ("signed_tdiv", "mod_mul_div"),
    "schrage": ("tdiv_pos",),
    "bitop": (),
    "shl5": (),
    "ashr_spec": (),
    "cast_px": ("signed_tdiv", "mod_mul_div"),
    "cast_funits": ("signed_tdiv", "mod_mul_div"),
}
# 呼出側から見た内部ピーク上限 (仕様ドラフト 5.2 表 / helper-size-audit 実測の安全側)。
HELPER_PEAK = {
    "tdiv_pos": 6, "signed_tdiv": 6, "signed_mod": 7, "mod_mul_div": 7,
    "lerp32": 8, "schrage": 6, "bitop": 5, "shl5": 4, "ashr_spec": 64,
    "cast_px": 7, "cast_funits": 6,
}
# tz_0..tz_11 ゼロ初期化階層 (仕様3.3): funcStorage 0、
# カーソル上追加ピーク +2 (入口 d=0 で総深度3)、深度 k+1。
for _j in range(12):
    HELPER_DEPS[f"tz_{_j}"] = (f"tz_{_j - 1}",) if _j else ()
    HELPER_PEAK[f"tz_{_j}"] = 2


class GenerateError(mp.ModifyError):
    """生成段の診断。ModifyError と同じ形で code を持つ。"""


@dataclass
class GlyphProgram:
    """1グリフ分の幾何操作。ops は geo.compile_geo の形式だが、
    constrain の cvt 索引は Program.cvt への相対索引で書く。
    追加形式:
      ('shift', ('edge',name)|('pt',ci,which), axis, dx26.6)
      ('shift_pts', pts, axis, dx26.6)  # 解決済み点集合 (別名等)
      ('align_pts', pts, axis)           # geo 側 MDAP[1] アンカー
      ('curve_align', contour_index, 'Top'|'Bottom'|'Left'|'Right')
      ('when', point_index, axis, ppem_lo, ppem_hi, disp26.6)
    """
    unicode_cp: int
    ops: list = field(default_factory=list)
    ignore_dof: bool = False
    # stab 本体: dict(interval, select, stepping, default, exceptions,
    # inject)。exceptions は [(pts, disp26.6, axis_mask|None)] 先勝ち。
    stab: dict | None = None
    # compute/asm tsc AST。Phase 3 動的変位は scalar 文
    # ('dyn_shift', pts_tuple, axis, arg_ast[, direct_asm]) として
    # 文ストリーム内の位置 (条件付き含む) で生成する (C10)
    scalar_stmts: list = field(default_factory=list)


@dataclass
class Program:
    glyphs: list[GlyphProgram] = field(default_factory=list)
    cvt: list[int] = field(default_factory=list)      # 追加 CVT 値 (funits)
    functions: dict = field(default_factory=dict)     # tsc 形式 name->dict(params, body)
    # prep 生成: (関数名, 引数リスト, 結果を書く相対CVT索引 or None)
    prep_call: tuple[str, list[int], int | None] | None = None
    max_stack: int = 256         # 申告上限 (仕様上限)。静的推定が超えたら TH073
    uses_stab: bool = False
    # stab 最小形: (point_index, axis, disp26.6)。ホストスロットが
    # 非0のとき IUP 後に変位する。本体 (RNG/lerp) は未実装。
    stab_shift: tuple[int, int, int] | None = None
    prep_stmts: list = field(default_factory=list)   # prep 本体 tsc AST
    top_tapes: list = field(default_factory=list)    # [(名前, 長さ)]
    metrics: dict = field(default_factory=dict)      # gid -> (advance, lsb)
    kerning: list = field(default_factory=list)      # [(左gid, 右gid, 値)]
    warnings: list = field(default_factory=list)     # ソース検証段の警告


@dataclass
class Generated:
    payload: mp.Payload
    plan: mp.Plan
    glyph_gids: dict[int, int]     # unicode -> gid
    warnings: list[str] = field(default_factory=list)
    helpers: list[str] = field(default_factory=list)
    static_stack_peak: int = 0
    # 生成が消費した正規 Storage 単一割当計画 (申告)。実生成の
    # new_storage / 使用スロット集合と照合済み。
    storage_plan: _splan.StoragePlan | None = None
    used_slots: frozenset = frozenset()  # 実生成が参照したスロット集合


# --- 輪郭抽出 (曲線対応) -----------------------------------------------------

def extract_outline(font, gid: int):
    """(contours, flags) を返す。contours は座標列、flags は輪郭別 on-curve。"""
    name = font.getGlyphOrder()[gid]
    glyph = font["glyf"][name]
    if glyph.isComposite():
        raise GenerateError(
            TH032, f"複合グリフ {name!r} への幾何操作は非対応 "
                   "(構成グリフ側へヒントを付けること)")
    coords, end_pts, flags = glyph.getCoordinates(font["glyf"])
    if len(coords) == 0:
        raise GenerateError(TH069, f"輪郭数0のグリフ {name!r} へは生成できない")
    contours: list[list[tuple[int, int]]] = []
    contour_flags: list[list[int]] = []
    start = 0
    for end in end_pts:
        contours.append([tuple(coords[i]) for i in range(start, end + 1)])
        contour_flags.append([int(flags[i]) & 1 for i in range(start, end + 1)])
        start = end + 1
    return contours, contour_flags


def extract_contours(font, gid: int) -> list[list[tuple[int, int]]]:
    return extract_outline(font, gid)[0]


class _Glyph(geo.Glyph):
    """Baseline/CapHeight 帯域を UPEM 比例にする geo.Glyph 派生。"""
    band = 20

    def sel_edge(s, name):
        if name == 'Baseline':
            E = [e for e in s.edges if e['axis'] == 1 and e['ink'][1] == 1
                 and -s.band <= e['coord'] <= s.band]
        else:
            E = [e for e in s.edges if e['axis'] == 1 and e['ink'][1] == -1
                 and s.capH - s.band <= e['coord'] <= s.capH + s.band]
        if not E:
            raise geo.Undef(name)
        pts = sorted({p for e in E for p in e['pts']})
        return dict(axis=1, pts=pts, coord=E[0]['coord'])


# --- 曲線極値 ----------------------------------------------------------------

def _curve_segments(contour, flags, start_index):
    """(kind, [(global_index|None, (x,y)), ...]) のセグメント列。
    implied on-curve 点は global_index=None。"""
    pts = [(start_index + i, contour[i], flags[i]) for i in range(len(contour))]
    n = len(pts)
    start = next((i for i, p in enumerate(pts) if p[2]), 0)
    pts = pts[start:] + pts[:start]
    segs = []
    cur = pts[0]
    i = 1
    while i <= n:
        p = pts[i % n]
        if p[2]:
            segs.append(('line', [(cur[0], cur[1]), (p[0], p[1])]))
            cur = p
            i += 1
        else:
            nxt = pts[(i + 1) % n]
            if nxt[2]:
                segs.append(('quad', [(cur[0], cur[1]), (p[0], p[1]),
                                      (nxt[0], nxt[1])]))
                cur = nxt
                i += 2
            else:
                implied = (None, ((p[1][0] + nxt[1][0]) / 2,
                                  (p[1][1] + nxt[1][1]) / 2))
                segs.append(('quad', [(cur[0], cur[1]), (p[0], p[1]), implied]))
                cur = (None, implied[1], 1)
                i += 1
    return segs


def curve_extreme(contours, contour_flags, starts, ci, which):
    """曲線極値の (構成頂点リスト, 極値 Fraction) を返す。
    同値タイで構成頂点が分かれる場合は TH067。"""
    if not (0 <= ci < len(contours)):
        raise GenerateError(TH004, f"輪郭 {ci} が範囲外")
    axis = 1 if which in ('Top', 'Bottom') else 0
    sign = 1 if which in ('Top', 'Right') else -1
    candidates = []  # (signed extremum, constituents, value)
    for kind, seg in _curve_segments(contours[ci], contour_flags[ci], starts[ci]):
        cand = []
        if kind == 'line':
            for idx, xy in seg:
                if idx is not None:
                    cand.append((Fraction(xy[axis]), frozenset([idx])))
        else:
            (i0, p0), (i1, p1), (i2, p2) = seg
            a, b, c = (Fraction(p[axis]).limit_denominator(2)
                       for p in (p0, p1, p2))
            den = a - 2 * b + c
            interior = None
            if den != 0:
                t = (a - b) / den
                if 0 < t < 1:
                    interior = (1 - t) ** 2 * a + 2 * (1 - t) * t * b + t ** 2 * c
            if interior is not None:
                constituents = frozenset(
                    i for i in (i0, i1, i2) if i is not None)
                cand.append((interior, constituents))
            else:
                for idx, xy in seg[::2]:
                    if idx is not None:
                        cand.append((Fraction(xy[axis]), frozenset([idx])))
        for value, constituents in cand:
            candidates.append((sign * value, constituents, value))
    if not candidates:
        raise GenerateError(TH004, f"曲線極値 {which} が抽出できない")
    max_key = max(c[0] for c in candidates)
    winners = [c for c in candidates if c[0] == max_key]
    best = winners[0]
    for _key, constituents, _value in winners[1:]:
        if constituents == best[1]:
            continue
        if best[1] & constituents:
            best = (max_key, best[1] | constituents, best[2])
        else:
            raise GenerateError(
                TH067, f"曲線極値 {which} が同値タイで曖昧 "
                       f"({sorted(best[1])} vs {sorted(constituents)})")
    return sorted(best[1]), best[2]


# --- when 生成 ---------------------------------------------------------------

def when_code(pt: int, axis: int, lo: int, hi: int, disp: int):
    """帯域内 9..56 は DELTAP、帯域外は MPPEM+SHPIX へ昇格 (C08)。
    区間は有効 ppem 域 1..65535 へ切り取り、空区間は TH235、
    ゼロ変位は命令も TH206/TH237 も出さない (仕様 5.4)。
    警告をコード順で返す。"""
    lo, hi = max(lo, 1), min(hi, 65535)
    if lo > hi:
        return b'', ['TH235']
    if disp == 0:
        return b'', []
    warnings = []
    in_band = [p for p in range(lo, hi + 1) if 9 <= p <= 56]
    out_band = [p for p in range(lo, hi + 1) if p < 9 or p > 56]
    if out_band:
        warnings.append('TH206')
    if disp % 8 != 0 or abs(disp) > 64:
        warnings.append('TH237')
        in_band, out_band = [], list(range(lo, hi + 1))
    code = op('SVTCA0') if axis == 1 else op('SVTCA1')
    for p in in_band:
        band = 0 if p <= 24 else 1 if p <= 40 else 2
        base = 9 + 16 * band
        steps = disp // 8
        mag = 7 + steps if steps > 0 else 8 + steps
        arg = ((p - base) << 4) | mag
        code += P(arg) + PC32(pt) + P(1) + bytes([[0x5D, 0x71, 0x72][band]])
    if out_band:
        olo, ohi = min(out_band), max(out_band)
        cond = (op('MPPEM') + PC32(olo) + bytes([0x53])
                + op('MPPEM') + PC32(ohi)
                + bytes([0x51]) + op('AND'))
        if in_band:
            cond += (op('MPPEM') + P(9) + bytes([0x50]) + op('MPPEM')
                     + P(56) + bytes([0x52]) + op('OR') + op('AND'))
        code += cond + op('IF') + PC32(pt) + PC32(disp) + op('SHPIX') \
            + op('EIF')
    return code, sorted(warnings)



def _walk_ast(node):
    if isinstance(node, tuple):
        yield node
        for x in node[1:]:
            yield from _walk_ast(x)
    elif isinstance(node, list):
        for x in node:
            yield from _walk_ast(x)


class _GenComp(tsc.Comp):
    """fullpath のスカラー AST 形式 (cast2/rcvt/ppem/hcall/raw 等) を
    Modify の基底 (FID/Storage/CVT オフセット) で生成するコンパイラ。

    Storage スロットは storage_plan の単一割当計画だけから取る。
    計画外の名前・tape・scratch 要求は逐次割当へ逃がさず TH073 で
    止める (申告と実生成の一致を構造的に保つ)。実使用スロットは
    used_slots へ記録し、生成後に計画範囲と照合する。
    """

    cvt_base = 0
    plan = None            # _splan.StoragePlan
    used_slots = None      # set[int]
    asm_fns = frozenset()  # 直接 asm を含むユーザー関数名
    shift_slots = {}       # scope 'glyph:<i>' -> s_tmp スロット

    def slot(self, scope, name):
        if self.plan is not None:
            for key in ((scope, name), ('main', name)):
                if key in self.plan.slot_map:
                    slot = self.plan.slot_map[key]
                    self.used_slots.add(slot)
                    return slot
            raise GenerateError(
                mp.TH073, f"計画外スロット要求: scope={scope!r} name={name!r}")
        return super().slot(scope, name)

    def _tape(self, scope, name):
        if self.plan is not None:
            # 直接 API の同名重複宣言は出現順に解決する: 現在の
            # 出現番号 (tape 文マーカーで進む) の割当を返す。
            alloc_scope = 'global' if scope == 'main' else scope
            allocs = [a for a in self.plan.tape_allocs.get(
                alloc_scope, []) if a[0] == name]
            if allocs:
                occ = getattr(self, '_tape_occ', {}).get(
                    (scope, name), 0)
                _name, base, n = allocs[min(occ, len(allocs) - 1)]
                self.used_slots.update(range(base, base + n))
                return base, n
            for key in ((scope, name), ('global', name)):
                if key in self.plan.tape_map:
                    base, n = self.plan.tape_map[key]
                    self.used_slots.update(range(base, base + n))
                    return base, n
            raise GenerateError(
                mp.TH073, f"計画外 tape 要求: scope={scope!r} name={name!r}")
        return self.tapes[name]

    @staticmethod
    def _clamp(n, unsafe):
        # Safe 正規クランプ列 (仕様3.3)。字句的 unsafe 内では
        # 省略する (clamped_idx = idx、範囲外は7.2(6)未定義)。
        if unsafe:
            return b''
        from vtlib import pushb
        return pushb([0]) + op('MAX') + tsc.PCS(n - 1) + op('MIN')

    def E(self, e, scope):
        k = e[0]
        if k == 'tread':
            base, n = self._tape(scope, e[1])
            return self.E(e[2], scope) + self._clamp(
                n, len(e) > 3 and e[3]) + tsc.PCS(base) + op('ADD') \
                + op('RS')
        if k == 'call' and self.plan is not None:
            # 左->右評価 + 引数 spill は文脈の計画 scratch プールから
            # スタック規律で取る (fullpath _FullComp と同一方式)。
            name, args = e[1], e[2]
            if len(args) <= 1:
                return b''.join(self.E(a, scope) for a in args) \
                    + tsc.PCS(self.fid[name]) + op('CALL')
            base, size = self.plan.scratch_pools.get(scope, (0, 0))
            depth = getattr(self, '_scratch_depth', None)
            if depth is None:
                depth = self._scratch_depth = {}
            d0 = depth.get(scope, 0)
            if d0 + len(args) - 1 > size:
                raise GenerateError(
                    mp.TH073, f"計画 scratch プール不足: scope={scope!r}")
            scratch, code = [], b''
            for a in args[:-1]:
                depth[scope] = d0 + len(scratch)
                slot = base + d0 + len(scratch)
                scratch.append(slot)
                self.used_slots.add(slot)
                code += self.E(a, scope) + tsc.PCS(slot) \
                    + op('SWAP') + op('WS')
            depth[scope] = d0 + len(scratch)
            code += self.E(args[-1], scope)
            depth[scope] = d0
            for slot in reversed(scratch):
                code += tsc.PCS(slot) + op('RS')
            return code + tsc.PCS(self.fid[name]) + op('CALL')
        if k == 'hcall':
            return self.E(e[2][0], scope) + self.E(e[2][1], scope) \
                + b''.join(self.E(a, scope) for a in e[2][2:]) \
                + tsc.PCS(H.FID[e[1]]) + op('CALL')
        if k == 'ppem':
            return op('MPPEM')
        if k == 'rcvt':
            return tsc.PCS(self.cvt_base + e[1]) + op('RCVT')
        if k == 'cast2':
            # ('cast2', target, inner, inner_type): 仕様3.5表で振り分ける
            target, inner = e[1], e[2]
            ity = e[3] if len(e) > 3 else None
            if (target, ity) == ('px', 'funits') or \
                    (ity is None and target == 'px'):
                return super().E(('cast', 'cpx', inner), scope)
            if (target, ity) == ('funits', 'px') or \
                    (ity is None and target == 'funits'):
                return super().E(('cast', 'cfu', inner), scope)
            if (target, ity) == ('px', 'int'):
                return super().E(('cast', 'cpxi', inner), scope)
            if (target, ity) == ('int', 'px'):
                return super().E(('cast', 'cinp', inner), scope)
            if (target, ity) == ('bool', 'int'):
                from vtlib import pushb
                return self.E(inner, scope) + op('DUP') + op('IF') \
                    + op('POP') + pushb([1]) + op('ELSE') \
                    + pushb([0]) + op('EIF')
            return self.E(inner, scope)   # identity / reinterpretation
        return super().E(e, scope)

    def S(self, st, scope, retvar):
        k = st[0]
        if k == 'twrite':
            base, n = self._tape(scope, st[1])
            addr = self.E(st[2], scope) + self._clamp(
                n, len(st) > 4 and st[4]) + tsc.PCS(base) + op('ADD')
            return [addr + self.E(st[3], scope) + op('WS')]
        if k == 'tcompound':
            # E07: index once -> old read -> rhs -> combine -> store.
            base, n = self._tape(scope, st[1])
            addr = self.E(st[2], scope) + self._clamp(
                n, len(st) > 5 and st[5]) + tsc.PCS(base) + op('ADD')
            o = st[3]
            if o in ('+', '-'):
                tail = op('ADD' if o == '+' else 'SUB')
            elif o == '*':
                tail = self.mul_stack()
            elif o in ('/', '%'):
                # zero-divisor guard inside the helper only (5.5.7)
                fn = 'signed_tdiv' if o == '/' else 'signed_mod'
                tail = tsc.PCS(H.FID[fn]) + op('CALL')
            elif o in ('&', '|', '^'):
                tail = tsc.PCS({'&': 0, '|': 1, '^': 2}[o]) \
                    + tsc.PCS(H.FID['bitop']) + op('CALL')
            elif o == '<<':
                tail = op('DUP') + pushb([0]) + op('LTEQ') + op('IF') \
                    + op('POP') + op('ELSE') + op('DUP') + pushb([32]) \
                    + op('GTEQ') + op('IF') + op('POP') + op('POP') \
                    + pushb([0]) + op('ELSE') + tsc.PCS(H.FID['shl5']) \
                    + op('CALL') + op('EIF') + op('EIF')
            elif o == '>>':
                tail = op('DUP') + pushb([0]) + op('LTEQ') + op('IF') \
                    + op('POP') + op('ELSE') + op('DUP') + pushb([32]) \
                    + op('GTEQ') + op('IF') + op('POP') + pushb([0]) \
                    + op('LT') + op('NEG') + op('ELSE') \
                    + tsc.PCS(H.FID['ashr_spec']) + op('CALL') \
                    + op('EIF') + op('EIF')
            else:
                raise ValueError(o)
            return [addr + op('DUP') + op('RS') + self.E(st[4], scope)
                    + tail + op('WS')]
        if k == 'dyn_shift':
            # Phase 3 動的変位 (仕様5.3(3)、C10): 解決済み点集合
            # へ変位式を単回評価して SHPIX。定数・動的・直接・
            # 別名を同一形で扱い、文脈 (条件付き含む) は scalar
            # 文ストリームの位置がそのまま決める。単点は
            # SVTCA; pt; dx; SHPIX、多点は dx を計画 s_tmp へ
            # 退避してから最大254点 SLOOP バッチ。dx が直接 asm
            # 関数呼出を含む (MayLeakAsm) 場合は dx を先に評価
            # して SWAP で守る。グリフ直接 asm あり時は SZPS/
            # SLOOP リセットを変位直前へ入れる。
            _tag, pts, ax, arg = st[:4]
            direct_asm = len(st) > 4 and bool(st[4])
            pts = list(pts)
            if not pts:
                return [self.E(arg, scope) + op('POP')]
            svtca = op('SVTCA0') if ax == 1 else op('SVTCA1')
            reset = (P(1) + op('SZPS') + P(1)
                     + op('SLOOP')) if direct_asm else b''
            leak = any(isinstance(node, tuple) and node
                       and node[0] == 'call'
                       and node[1] in self.asm_fns
                       for node in _walk_ast(arg))
            if len(pts) == 1:
                if leak:
                    return [self.E(arg, scope) + svtca + reset
                            + PC32(pts[0]) + op('SWAP')
                            + op('SHPIX')]
                return [svtca + reset + PC32(pts[0])
                        + self.E(arg, scope) + op('SHPIX')]
            slot = self.shift_slots.get(scope)
            if slot is None:
                raise GenerateError(
                    mp.TH073,
                    f"dyn_shift の s_tmp が計画に無い: scope={scope!r}")
            self.used_slots.add(slot)
            if leak:
                code = self.E(arg, scope) + P(slot) + op('SWAP') \
                    + op('WS')
            else:
                code = P(slot) + self.E(arg, scope) + op('WS')
            code += svtca + reset + _batch_shpix(pts, slot)
            return [code]
        if k == 'raw':
            return [st[1]]
        if k == 'exprpop':
            return [self.E(st[1], scope) + op('POP')]
        if k == 'returnvoid':
            return [('jmp', '__ret__')]
        if k == 'tape':
            # 出現マーカー: 同名重複宣言の解決先を次の出現へ進める
            # (割当・初期化自体は _generate 側で一括生成済み)。
            seen = getattr(self, '_tape_seen', None)
            if seen is None:
                seen = self._tape_seen = {}
                self._tape_occ = {}
            key = (scope, st[1])
            self._tape_occ[key] = seen.get(key, 0)
            seen[key] = seen.get(key, 0) + 1
            return []
        return super().S(st, scope, retvar)

    tz_fid = None          # {段 j: FID}、_generate が計画から設定

    def tape_init_items(self, scope, name, alloc=None):
        """tape 領域を正規列で 0 初期化する (仕様3.3)。

        N<=16 はインライン直線展開、N>16 は tz_0..tz_k 階層
        (0 バックジャンプ。後方ジャンプ・ループは使わないため
        大 N でもラスタライザ後方ジャンプ上限に当たらない)。
        alloc=(base, n) を渡すと同名重複宣言の各出現を個別に
        初期化する。tz FID は BaseFDEF オフセット込みの計画値。"""
        from vtlib import pushb
        if alloc is not None:
            base, n = alloc
            self.used_slots.update(range(base, base + n))
        else:
            base, n = self._tape(scope, name)
        if n <= 16:
            return [b''.join(tsc.PCS(base + i) + pushb([0]) + op('WS')
                             for i in range(n))]
        if not self.tz_fid:
            raise GenerateError(
                mp.TH073, "tz ヘルパが計画に無いのに大 tape 初期化が要求された")
        code = tsc.PCS(base)
        q = n // 16
        for j in range(12):
            if (q >> j) & 1:
                if j not in self.tz_fid:
                    raise GenerateError(
                        mp.TH073, f"tz_{j} が計画に無い")
                code += tsc.PCS(self.tz_fid[j]) + op('CALL')
        code += (op('DUP') + pushb([0]) + op('WS') + pushb([1])
                 + op('ADD')) * (n % 16) + op('POP')
        return [code]


def _collect_tapes(stmts, out):
    for st in stmts or []:
        if isinstance(st, tuple):
            if st and st[0] == 'tape' and len(st) >= 3:
                out.append((st[1], st[2]))
            for x in st[1:]:
                if isinstance(x, list):
                    _collect_tapes(x, out)


# --- 共有ヘルパ再配置 --------------------------------------------------------

def _scan_helpers(node, found: set):
    if isinstance(node, tuple):
        if len(node) >= 4 and node[0] == 'tcompound':
            o = node[3]
            if o in ('/', '%'):
                found.add('signed_tdiv' if o == '/' else 'signed_mod')
            elif o in ('&', '|', '^'):
                found.add('bitop')
            elif o == '<<':
                found.add('shl5')
            elif o == '>>':
                found.add('ashr_spec')
        elif len(node) >= 2 and node[0] == 'bin':
            o = node[1]
            if o in ('/', '%'):
                found.add('signed_tdiv' if o == '/' else 'signed_mod')
            elif o in ('&', '|', '^'):
                found.add('bitop')
            elif o == '<<':
                found.add('shl5')
            elif o == '>>':
                found.add('ashr_spec')
        elif len(node) >= 2 and node[0] == 'cast':
            if node[1] == 'cinp':
                found.add('signed_tdiv')
            elif node[1] == 'cpx':
                found.add('cast_px')
            elif node[1] == 'cfu':
                found.add('cast_funits')
        elif len(node) >= 2 and node[0] == 'cast2':
            ity = node[3] if len(node) > 3 else None
            if (node[1], ity) == ('px', 'funits') or \
                    (ity is None and node[1] == 'px'):
                found.add('cast_px')
            elif (node[1], ity) == ('funits', 'px') or \
                    (ity is None and node[1] == 'funits'):
                found.add('cast_funits')
            elif (node[1], ity) == ('int', 'px'):
                found.add('signed_tdiv')
        for x in node:
            _scan_helpers(x, found)
    elif isinstance(node, list):
        for x in node:
            _scan_helpers(x, found)
    elif isinstance(node, dict):
        for x in node.values():
            _scan_helpers(x, found)


def needed_helpers(functions: dict) -> list[str]:
    found: set = set()
    _scan_helpers(functions, found)
    # 依存閉包を依存順 (葉から) に並べる
    order: list[str] = []

    def visit(name):
        for dep in HELPER_DEPS[name]:
            visit(dep)
        if name not in order:
            order.append(name)

    for name in sorted(found):
        visit(name)
    return order


def _relocate_body(node, mmd_rem_slot):
    if isinstance(node, tuple):
        if len(node) == 2 and node[0] == 'raw_rs':
            return ('raw_rs', mmd_rem_slot)
        return tuple(_relocate_body(x, mmd_rem_slot) for x in node)
    if isinstance(node, list):
        return [_relocate_body(x, mmd_rem_slot) for x in node]
    return node


def _cast_bodies(upem):
    # 非2048一般化: round(f*ppem*64/upem) / round(px*upem/(64*ppem))。
    # 商・剰余分解 + mod_mul_div で中間積を避け、出力は飽和させる
    # (仕様3.5.1: 動的溢れは対象型の最小/最大へ飽和)。
    # px: 結果 = q*ppem*64 + t (|t|<=ppem*64)。Bpos=floor(HI/(64*ppem)),
    #     Bneg=floor(2^31/(64*ppem)) とし、q がその外なら飽和、境界では
    #     M=q*ppem*64 (|M|<=2^31) と t の和だけを検査する。
    # fu: 結果 = q*upem + t (|t|<=upem)。境界は upem 既知の定数。
    HI, LO = 2147483647, -2147483648
    px_body = [
        ('if', ('le', 'ppem', 0), [('set', 'res', 0)], [
            ('set', 'q', ('call', 'signed_tdiv', 'f', upem)),
            ('set', 'r', ('sub', 'f', ('mulE', 'q', upem))),
            ('set', 'sgn', 1),
            ('if', ('lt', 'r', 0), [('set', 'sgn', -1), ('set', 'r', ('neg', 'r'))]),
            ('set', 't', ('call', 'mod_mul_div', 'r', ('mulE', 'ppem', 64), upem)),
            ('set', 'rem', ('raw_rs', None)),
            ('if', ('ge', ('add', 'rem', 'rem'), upem), [('set', 't', ('add', 't', 1))]),
            ('if', ('lt', 'sgn', 0), [('set', 't', ('neg', 't'))]),
            # rem/sgn/r はここから作業用に再利用
            ('set', 'rem', ('call', 'signed_tdiv',
                            ('call', 'signed_tdiv', HI, 'ppem'), 64)),
            ('set', 'sgn', ('call', 'signed_tdiv', 33554432, 'ppem')),
            ('if', ('gt', 'q', 'rem'), [('set', 'res', HI)],
             [('if', ('lt', 'q', ('neg', 'sgn')), [('set', 'res', LO)],
               [('set', 'r', ('mulE', ('mulE', 'q', 'ppem'), 64)),
                ('if', ('and', ('gt', 't', 0),
                        ('gt', 'r', ('sub', HI, 't'))),
                 [('set', 'res', HI)],
                 [('if', ('and', ('lt', 't', 0),
                         ('lt', 'r', ('sub', LO, 't'))),
                   [('set', 'res', LO)],
                   [('set', 'res', ('add', 'r', 't'))])])])]),
        ])]
    bpos, bneg = HI // upem, 2147483648 // upem
    fu_body = [
        ('if', ('le', 'ppem', 0), [('set', 'res', 0)], [
            ('set', 'den', ('mulE', 'ppem', 64)),
            ('set', 'q', ('call', 'signed_tdiv', 'px', 'den')),
            ('set', 'r', ('sub', 'px', ('mulE', 'q', 'den'))),
            ('set', 'sgn', 1),
            ('if', ('lt', 'r', 0), [('set', 'sgn', -1), ('set', 'r', ('neg', 'r'))]),
            ('set', 't', ('call', 'mod_mul_div', 'r', upem, 'den')),
            ('set', 'rem', ('raw_rs', None)),
            ('if', ('ge', ('add', 'rem', 'rem'), 'den'), [('set', 't', ('add', 't', 1))]),
            ('if', ('lt', 'sgn', 0), [('set', 't', ('neg', 't'))]),
            ('if', ('gt', 'q', bpos), [('set', 'res', HI)],
             [('if', ('lt', 'q', -bneg), [('set', 'res', LO)],
               [('set', 'r', ('mulE', 'q', upem)),
                ('if', ('and', ('gt', 't', 0),
                        ('gt', 'r', ('sub', HI, 't'))),
                 [('set', 'res', HI)],
                 [('if', ('and', ('lt', 't', 0),
                         ('lt', 'r', ('sub', LO, 't'))),
                   [('set', 'res', LO)],
                   [('set', 'res', ('add', 'r', 't'))])])])]),
        ])]
    return {
        'cast_px': (['f', 'ppem'], ['res', 'q', 'r', 'sgn', 't', 'rem'], px_body),
        'cast_funits': (['px', 'ppem'], ['res', 'q', 'r', 'sgn', 't', 'rem', 'den'], fu_body),
    }


def helper_frame_size(name, upem=2048):
    """ヘルパのフレームサイズ (計画の frame_size_of 用)。"""
    if name.startswith('tz_'):
        return 0        # funcStorage 0 (仕様3.3)
    if upem != 2048 and name in ('cast_px', 'cast_funits'):
        args, locals_, _body = _cast_bodies(upem)[name]
        return len(args) + len(locals_)
    return H.fns[name][0].nslots


def build_helpers(names, base_fdef, helper_bases, upem=2048):
    """ヘルパ FDEF 群を計画フレーム位置へ再配置して生成する。
    helper_bases は storage_plan が干渉割当で決めた絶対スロット。
    戻り値: (bytecode, fid_map)"""
    fid_map = {n: base_fdef + i for i, n in enumerate(names)}
    cast_defs = _cast_bodies(upem) if upem != 2048 else {}
    slot_base = dict(helper_bases)
    mmd_rem = None
    if 'mod_mul_div' in names:
        orig = H.fns['mod_mul_div'][0]
        mmd_rem = slot_base['mod_mul_div'] + (
            orig.slot['s_mmd_rem'] - min(orig.slot.values()))
    # H.FID is process-global; serialize relocation (D03/E01 race).
    H.RELOC_LOCK.acquire()
    old_fid = dict(H.FID)
    try:
        H.FID.update(fid_map)
        code = b''
        for n in names:
            if n.startswith('tz_'):
                # tz_j: カーソルを引数・戻り値とする階層ヘルパ。
                # FID は BaseFDEF オフセット込み計画値で、段間
                # 呼出もその FID を使う (連続とは限らない)。
                j = int(n[3:])
                if j == 0:
                    from vtlib import pushb
                    body = (op('DUP') + pushb([0]) + op('WS')
                            + pushb([1]) + op('ADD')) * 16
                else:
                    prev = fid_map[f'tz_{j - 1}']
                    body = (tsc.PCS(prev) + op('CALL')) * 2
                code += tsc.PCS(fid_map[n]) + op('FDEF') + body \
                    + op('ENDF')
                continue
            if n in cast_defs:
                args, locals_, body = cast_defs[n]
                fn = object.__new__(H.Fn)
                fn.name = n; fn.fid = fid_map[n]; fn.args = list(args)
                fn.slot = {k: slot_base[n] + i
                           for i, k in enumerate(args + locals_)}
                fn.nslots = len(args) + len(locals_)
                body2 = _relocate_body(body, mmd_rem)
                chunk, _sz = fn.define(body2, 'res')
                code += chunk
                continue
            orig, body, ret = H.fns[n]
            fn = object.__new__(H.Fn)
            fn.name = n
            fn.fid = fid_map[n]
            fn.args = list(orig.args)
            offset = slot_base[n] - min(orig.slot.values())
            fn.slot = {k: v + offset for k, v in orig.slot.items()}
            fn.nslots = orig.nslots
            body2 = _relocate_body(body, mmd_rem)
            chunk, _sz = fn.define(body2, ret)
            code += chunk
    finally:
        H.FID.clear()
        H.FID.update(old_fid)
        H.RELOC_LOCK.release()
    return code, fid_map


# --- 静的スタックピーク推定 --------------------------------------------------

# opcode -> (pops, pushes)。生成列に現れるもの中心。未知は保守的に (0,1)。
_STACK_EFFECT = {}
for _op in ('ADD', 'SUB', 'MUL', 'DIV', 'EQ', 'NEQ', 'LT', 'LTEQ', 'GT',
            'GTEQ', 'AND', 'OR', 'MIN', 'MAX'):
    _STACK_EFFECT[_op] = (2, 1)
for _op in ('NEG', 'ABS', 'NOT', 'FLOOR', 'CEILING', 'ROUND0', 'NROUND0'):
    _STACK_EFFECT[_op] = (1, 1)
for _op in ('POP', 'SRP0', 'SRP1', 'SRP2', 'SZPS', 'SLOOP', 'SMD', 'SCVTCI',
            'SSWCI', 'SSW', 'SDB', 'SDS', 'SCANCTRL', 'SCANTYPE', 'INSTCTRL',
            'MDAP0', 'MDAP1', 'UTP'):
    _STACK_EFFECT[_op] = (1, 0)
_STACK_EFFECT.update({
    'DUP': (1, 2), 'SWAP': (2, 2), 'CINDEX': (1, 1), 'MINDEX': (1, 1),
    'RS': (1, 1), 'WS': (2, 0), 'WCVTF': (2, 0), 'WCVTP': (2, 0),
    'RCVT': (1, 1), 'MPPEM': (0, 1), 'MPS': (0, 1), 'DEPTH': (0, 1),
    'GC0': (1, 1), 'GC1': (1, 1), 'SCFS': (2, 0), 'MD0': (2, 1), 'MD1': (2, 1),
    'ALIGNRP': (1, 0), 'SHPIX': (2, 0), 'IP': (1, 0), 'SHP0': (1, 0),
    'SHP1': (1, 0), 'IF': (1, 0), 'JROT': (2, 0), 'JROF': (2, 0),
    'JMPR': (1, 0), 'LOOPCALL': (2, 0), 'CLEAR': (0, 0),
})
_OPNAME = {}
try:
    from vtlib import OP as _OP
    _OPNAME = {v: k for k, v in _OP.items()}
except Exception:  # noqa: BLE001
    pass


def static_stack_peak(code: bytes, fid_peak: dict | None = None) -> int:
    """CFG 抽象解釈による静的スタックピーク上限推定 (stackpeak.py)。
    CALL は fid_peak 表値で加算し、IF/ELSE 合流・ジャンプ・SLOOP を
    扱う。unbounded の場合は大きなセンチネルを返し、申告上限超過
    として TH073 で止まる。"""
    return _stackpeak.static_stack_peak(code, fid_peak or {})

# --- stab 本体 (Discrete / Continuous All / RandomSinglePoint Discrete) -----

def _stab_code(gp, gid, npts, stab_slot, slot_base, slot_alloc, fid_map):
    # tsc 式生成は H.FID を参照するため、生成全体で再配置値を有効にする
    # H.FID is process-global; serialize relocation (D03/E01 race).
    H.RELOC_LOCK.acquire()
    old_fid = dict(H.FID)
    try:
        H.FID.update(fid_map)
        return _stab_code_inner(gp, gid, npts, stab_slot, slot_base,
                                slot_alloc, fid_map)
    finally:
        H.FID.clear(); H.FID.update(old_fid)


def _stab_code_inner(gp, gid, npts, stab_slot, slot_base, slot_alloc, fid_map):
    """Phase7 stab 生成。戻り値 (bytecode, warnings)。
    Continuous+RandomSinglePoint は未実装として TH073 で止める。"""
    info = gp.stab or {}
    k = int(info.get('interval', 0))
    if k < 1:
        raise GenerateError('TH052', f"stab interval {k} は正でなければならない")
    select = info.get('select', 'All')
    stepping = info.get('stepping', 'Discrete')
    if select not in ('All', 'RandomSinglePoint') or stepping not in ('Discrete', 'Continuous'):
        raise GenerateError(mp.TH073, f"stab select/stepping が不正: {select}/{stepping}")
    if stepping == 'Continuous' and select != 'All':
        raise GenerateError(mp.TH073, "stab Continuous+RandomSinglePoint は未実装")
    if npts == 0:
        return b'', []
    default = int(info.get('default', 0))
    amps = [(default, None)] * npts
    seen = set(); warnings = []
    for pts, disp, mask in info.get('exceptions', []):
        for pt in pts:
            if not (0 <= pt < npts):
                raise GenerateError(mp.TH073, f"stab 例外点 {pt} が範囲外")
            if pt in seen:
                warnings.append('TH203'); continue
            seen.add(pt); amps[pt] = (int(disp), mask)
    def V(n): return ('var', n)
    def L(v): return ('lit', v)
    def B(o, a, b): return ('bin', o, a, b)
    comp = tsc.Comp({})
    comp.next = slot_base
    comp.fid = dict(fid_map)
    scope = 'stab'
    items = []
    for var in ('__t', '__s', '__r', '__x', '__u', '__dx', '__dy', '__pt', '__d0'):
        items += comp.S(('decl', var, L(0)), scope, None)
    # ホスト時間読み出し (relocate 時は専用スロット)
    tslot = comp.slot(scope, '__t')
    items.append(PC32(stab_slot) + op('RS') + PC32(tslot) + op('SWAP') + op('WS'))
    items += comp.S(('assign', '__s', B('/', V('__t'), L(k))), scope, None)
    items += comp.S(('assign', '__r', B('%', V('__t'), L(k))), scope, None)
    items += comp.S(('if', B('<', V('__r'), L(0)),
                     [('assign', '__s', B('-', V('__s'), L(1))),
                      ('assign', '__r', B('+', V('__r'), L(k)))], None), scope, None)
    def advance():
        out = []
        for st in [('assign', '__x', B('-', B('*', L(16807), B('%', V('__x'), L(127773))),
                                        B('*', L(2836), B('/', V('__x'), L(127773))))),
                   ('if', B('<', V('__x'), L(0)),
                    [('assign', '__x', B('+', V('__x'), L(2147483647)))], None)]:
            out += comp.S(st, scope, None)
        return out
    def seed(step_expr):
        e = B('+', B('%', B('&', B('^', step_expr, L(gid * 32749)),
                            L(2147483647)), L(2147483646)), L(1))
        return comp.S(('assign', '__x', e), scope, None)
    def disp_expr(d):
        if d == 0:
            return L(0)
        if abs(d) < 2147483647:
            mag = B('%', B('-', V('__u'), L(1)), L(abs(d) + 1))
        else:
            mag = B('-', V('__u'), L(1))
        sign = B('-', L(1), B('*', L(2), B('%', V('__u'), L(2))))
        return B('*', L(1 if d > 0 else -1), B('*', sign, mag))
    tape_base = slot_base + _splan.STAB_FIXED_SLOTS
    def field(step_expr, store_tape):
        out = seed(step_expr) + advance()  # X1 warmup
        if select == 'RandomSinglePoint':
            out += comp.S(('assign', '__pt', B('%', V('__x'), L(npts))), scope, None)
            for axis_op in ('SVTCA1', 'SVTCA0'):
                out += advance()
                out += comp.S(('assign', '__u', V('__x')), scope, None)
                if default:
                    out.append(op(axis_op) + comp.E(V('__pt'), scope)
                               + comp.E(disp_expr(default), scope) + op('SHPIX'))
            return out
        for pt in range(npts):
            d, mask = amps[pt]
            for axis, axis_op in ((0, 'SVTCA1'), (1, 'SVTCA0')):
                out += advance()
                out += comp.S(('assign', '__u', V('__x')), scope, None)
                var = '__dx' if axis == 0 else '__dy'
                e = disp_expr(d) if (mask is None or mask == axis) else L(0)
                out += comp.S(('assign', var, e), scope, None)
            if store_tape is not None:
                base = tape_base + store_tape * 2 * npts + 2 * pt
                for j, var in enumerate(('__dx', '__dy')):
                    out.append(PC32(base + j) + comp.E(V(var), scope) + op('WS'))
            else:
                for axis_op, var in (('SVTCA1', '__dx'), ('SVTCA0', '__dy')):
                    out.append(op(axis_op) + PC32(pt) + comp.E(V(var), scope)
                               + op('SHPIX'))
        return out
    if stepping == 'Discrete':
        items += field(V('__s'), None)
    else:
        items += field(V('__s'), 0)
        items += field(B('+', V('__s'), L(1)), 1)
        if comp.next > tape_base:
            raise GenerateError(mp.TH073, "stab 変数確保が固定部を超える")
        comp.next = max(comp.next, tape_base + 4 * npts)
        # r_t==0 のとき lerp32(D0,D1,0,k)=D0 になる前提 (ヘルパ意味論)
        for pt in range(npts):
            for axis, axis_op in ((0, 'SVTCA1'), (1, 'SVTCA0')):
                b0 = tape_base + 2 * pt + axis
                b1 = tape_base + 2 * npts + 2 * pt + axis
                # 呼出規約: 引数を順に積み、頂上=最後の引数 (k)
                call = (PC32(b0) + op('RS') + PC32(b1) + op('RS')
                        + comp.E(V('__r'), scope) + PC32(k)
                        + PC32(fid_map['lerp32']) + op('CALL'))
                items.append(op(axis_op) + PC32(pt) + call + op('SHPIX'))
    if info.get('inject'):
        pg = (gid * 32749) % npts
        delta = ((gid % 7) + 1) * (1 if gid % 2 == 0 else -1)
        items.append(op('SVTCA0' if gid % 2 == 0 else 'SVTCA1')
                     + PC32(pg) + PC32(delta) + op('SHPIX'))
    # 生成実使用 (comp.next まで) が計画確保量以下であることを照合する。
    # 確保量は Continuous max(20,16+4P)・他20 (storage_plan.stab_alloc)。
    if comp.next > slot_base + slot_alloc:
        raise GenerateError(mp.TH073, "stab スロット確保が不足")
    # H.FID is process-global; serialize relocation (D03/E01 race).
    H.RELOC_LOCK.acquire()
    old_fid = dict(H.FID)
    try:
        H.FID.update(fid_map)
        code = comp.assemble(items)
    finally:
        H.FID.clear(); H.FID.update(old_fid)
    return code, warnings


# --- 生成本体 ----------------------------------------------------------------

def _batch_shpix(pts, slot):
    code = b''
    for i in range(0, len(pts), 254):
        ch = pts[i:i + 254]
        code += (P(len(ch)) + op('SLOOP')
                 + b''.join(PC32(p) for p in ch)
                 + P(slot) + op('RS') + op('SHPIX'))
    return code


def _program_helpers(program: Program) -> list[str]:
    """使用式から到達可能な共有ヘルパ (依存閉包・依存順)。"""
    scan_src = dict(program.functions)
    if program.prep_stmts:
        scan_src['__prep__'] = {'params': [], 'body': program.prep_stmts}
    for i, gp in enumerate(program.glyphs):
        if gp.scalar_stmts:
            scan_src[f'__glyph{i}__'] = {'params': [],
                                         'body': gp.scalar_stmts}
    helpers = needed_helpers(scan_src)
    # stab 本体が使うヘルパも依存閉包へ入れる
    stab_extra = set()
    for gp in program.glyphs:
        if gp.stab:
            stab_extra.update(('signed_tdiv', 'signed_mod', 'bitop'))
            if gp.stab.get('stepping') == 'Continuous':
                stab_extra.add('lerp32')
    if stab_extra:
        helpers = needed_helpers({**scan_src, '__stab__': {
            'params': [], 'body': [('return', ('bin', '/', ('lit', 1),
            ('bin', '%', ('bin', '&', ('bin', '^', ('lit', 1), ('lit', 2)),
             ('lit', 3)), ('lit', 4))))]}})
        if 'lerp32' in stab_extra and 'lerp32' not in helpers:
            order = []

            def _visit(n):
                for d in HELPER_DEPS[n]:
                    _visit(d)
                if n not in order:
                    order.append(n)

            for n in helpers + ['lerp32']:
                _visit(n)
            helpers = order
    # tz ゼロ初期化階層 (仕様3.3): 大域 tape (top/prep) とグリフ
    # tape のうち最長 N>16 の必要段 tz_0..tz_k のみを参照する。
    # fn 内 tape は初期化列を持たない (宣言自体が TH045) ため数えない。
    tape_lengths = [n for _name, n in program.top_tapes]
    for stmts in [program.prep_stmts] + [gp.scalar_stmts
                                         for gp in program.glyphs]:
        decls: list = []
        _collect_tapes(stmts, decls)
        tape_lengths += [n for _name, n in decls]
    tz_k = max(((n // 16).bit_length() - 1
                for n in tape_lengths if n > 16), default=None)
    if tz_k is not None:
        helpers = helpers + [f'tz_{j}' for j in range(tz_k + 1)]
    return helpers


def _glyph_needs_shift(gp: GlyphProgram) -> bool:
    if any((o[0] == 'shift' and o[1][0] == 'edge')
           or o[0] == 'shift_pts' for o in gp.ops):
        return True
    # 多点 dyn_shift は変位単回評価の s_tmp が要る
    return any(isinstance(node, tuple) and len(node) >= 2
               and node[0] == 'dyn_shift' and len(node[1]) > 1
               for node in _walk_ast(gp.scalar_stmts))


def scan_storage_slots(code: bytes) -> set[int]:
    """生成バイトコード中の定数確定 WS[]/RS[] スロット即値を集める。

    線形走査 + 定数畳み込み (PushConst32 の ADD 形式含む) の保守的
    近似で、確定できないスロット (tape 動的アドレス等) は含めない。
    既存スロット非踏みの実生成照合に使う。
    """
    slots: set[int] = set()
    stack: list = []
    i = 0
    while i < len(code):
        opc = code[i]
        i += 1
        if 0xB0 <= opc <= 0xB7:            # PUSHB[n]
            n = opc - 0xAF
            stack.extend(code[i:i + n])
            i += n
        elif 0xB8 <= opc <= 0xBF:          # PUSHW[n]
            n = opc - 0xB7
            for k in range(n):
                stack.append(struct.unpack(
                    ">h", code[i + 2 * k:i + 2 * k + 2])[0])
            i += 2 * n
        elif opc == 0x40:                  # NPUSHB
            n = code[i]
            i += 1
            stack.extend(code[i:i + n])
            i += n
        elif opc == 0x41:                  # NPUSHW
            n = code[i]
            i += 1
            for k in range(n):
                stack.append(struct.unpack(
                    ">h", code[i + 2 * k:i + 2 * k + 2])[0])
            i += 2 * n
        elif opc in (0x60, 0x61):          # ADD / SUB
            b = stack.pop() if stack else None
            a = stack.pop() if stack else None
            if a is not None and b is not None:
                stack.append(a + b if opc == 0x60 else a - b)
            else:
                stack.append(None)
        elif opc == 0x20:                  # DUP
            stack.append(stack[-1] if stack else None)
        elif opc == 0x21:                  # POP
            if stack:
                stack.pop()
        elif opc == 0x23:                  # SWAP
            if len(stack) >= 2:
                stack[-1], stack[-2] = stack[-2], stack[-1]
            else:
                stack.clear()
        elif opc == 0x42:                  # WS: [..., slot, value]
            if stack:
                stack.pop()
            slot = stack.pop() if stack else None
            if slot is not None:
                slots.add(slot)
        elif opc == 0x43:                  # RS: [..., slot] -> value
            slot = stack.pop() if stack else None
            if slot is not None:
                slots.add(slot)
            stack.append(None)
        elif opc == 0x45:                  # RCVT
            if stack:
                stack.pop()
            stack.append(None)
        elif opc == 0x4B:                  # MPPEM
            stack.append(None)
        else:
            # 効果不明の命令・分岐・呼出では定数追跡を捨てる (誤検出回避)
            stack.clear()
    return slots


def _shadow_save_code(splan: _splan.StoragePlan) -> bytes:
    """prep 末保存列: shadow <- S の大域スロット昇順 (仕様 5.5.1)。"""
    return b''.join(tsc.PCS(shadow) + tsc.PCS(gslot)
                    + op('RS') + op('WS')
                    for gslot, shadow in splan.shadow_targets)


def _shadow_restore_code(splan: _splan.StoragePlan) -> bytes:
    """復元対象グリフ先頭復元列: S の大域 <- shadow (仕様 5.5.1)。
    Keep+Append では既存命令 -> GS 初期化列 -> 本列 -> 生成列の順に
    なるため、既存命令による大域破壊からも生成列を守る。復元対象外
    グリフ・生成指定なしグリフの破壊は、次に復元対象グリフが
    描かれる時点で復元される。部分復元最適化はしない。"""
    return b''.join(tsc.PCS(gslot) + tsc.PCS(shadow)
                    + op('RS') + op('WS')
                    for gslot, shadow in splan.shadow_targets)


def _generate(font, program: Program, base_fdef: int, base_cvt: int,
              *, keep_append: bool, stab_slot: int | None,
              splan: _splan.StoragePlan, helpers: list[str]):
    """正規 Storage 単一割当計画 (splan) を消費して生成する。

    戻り値: (payload, gids, warnings, helpers, peak, used_slots)。
    used_slots は実生成が参照したスロット集合で、計画範囲
    [BaseStorage, BaseStorage+new_storage) の外へ出れば止める
    (既存スロット・予約0は TH116、それ以外は TH073。生成コード
    自身の計画内スロットと stab ホストスロットは対象外)。
    raw WS[]/RS[] の TH116 分類は計画段 (storage_plan.build_plan)
    で済んでいる。
    """
    upem = font["head"].unitsPerEm
    used_slots: set[int] = set()

    # 1. 共有ヘルパ (計画フレーム位置へ再配置) + ユーザー関数 +
    #    prep/compute スカラー生成 (計画スロットのみ消費)
    helper_code = b''
    fid_peak: dict[int, int] = {}
    fid_map: dict[str, int] = {}
    if helpers:
        helper_code, fid_map = build_helpers(
            helpers, base_fdef, splan.helper_bases, upem=upem)
        # tz は引数1 (カーソル)・戻り値1 (カーソル+16*2^j)
        fid_peak = {fid_map[n]: (HELPER_PEAK[n],
                                 1 if n.startswith('tz_')
                                 else len(H.fns[n][0].args), 1)
                    for n in helpers}
        for n in helpers:
            base = splan.helper_bases[n]
            used_slots.update(range(base, base + helper_frame_size(n, upem)))

    fpgm = helper_code
    user_fpgm = b''
    prep = b''
    glyph_scalar: dict[int, bytes] = {}
    has_scalar = bool(program.functions or program.prep_stmts
                      or program.top_tapes or program.prep_call
                      or any(gp.scalar_stmts for gp in program.glyphs))
    if has_scalar:
        # E03 生成時ガード: 動的 WS[]/RS[] を文脈別許可区間で
        # 包む。呼出側 Program は変更しない (コピーへ適用)。
        guard = splan.ws_guard_intervals or {
            'prep': [], 'glyph': [], 'fn': {}}
        try:
            guarded_functions = {
                n: dict(f, body=ws_guard.guard_stmts(
                    f.get('body'), guard['fn'].get(n, guard['prep']),
                    splan.total_storage)[0])
                for n, f in program.functions.items()}
            guarded_prep = ws_guard.guard_stmts(
                program.prep_stmts, guard['prep'],
                splan.total_storage)[0]
            guarded_glyph = [
                ws_guard.guard_stmts(
                    gp.scalar_stmts,
                    guard['glyph'][i]
                    if i < len(guard['glyph']) else guard['prep'],
                    splan.total_storage)[0]
                for i, gp in enumerate(program.glyphs)]
        except ws_guard.GuardError as e:
            raise GenerateError(mp.TH073, str(e)) from e
        comp = _GenComp(guarded_functions)
        comp.fid = {n: base_fdef + len(helpers) + i
                    for i, n in enumerate(program.functions)}
        comp.plan = splan
        comp.used_slots = used_slots
        comp.cvt_base = base_cvt
        comp.shift_slots = {f'glyph:{i}': slot for i, slot
                            in splan.shift_slots.items()}
        comp.asm_fns = frozenset(
            n for n, f in program.functions.items()
            if any(isinstance(node, tuple) and node
                   and node[0] == 'raw'
                   for node in _walk_ast(f.get('body'))))
        comp.tz_fid = {int(n[3:]): fid_map[n] for n in helpers
                       if n.startswith('tz_')}
        glyph_tapes: dict[int, list] = {}
        for i, gp in enumerate(program.glyphs):
            decls: list = []
            _collect_tapes(gp.scalar_stmts, decls)
            glyph_tapes[i] = decls
        old_fid = dict(H.FID)
        try:
            H.FID.update({n: base_fdef + i for i, n in enumerate(helpers)})
            if program.functions:
                user_fpgm = b''.join(comp.compile_fn(n)
                                     for n in program.functions)
                fpgm += user_fpgm
            # prep: 大域 tape 初期化 (出現ごと・tz階層) -> prep 本体
            prep_items: list = []
            for name, base, n in splan.tape_allocs.get('global', []):
                prep_items += comp.tape_init_items(
                    'global', name, alloc=(base, n))
            if program.prep_stmts:
                prep_items += comp.B(guarded_prep, 'main', None)
                prep_items.append(('label', '__ret__'))
            if program.prep_call is not None:
                fname, args, rel_cvt = program.prep_call
                if fname not in program.functions:
                    raise GenerateError(
                        mp.TH073, f"prep_call の関数 {fname!r} が未定義")
                code = b''.join(P(a) for a in reversed(args))
                code += P(comp.fid[fname]) + op("CALL")
                if rel_cvt is not None:
                    if not (0 <= rel_cvt < len(program.cvt)):
                        raise GenerateError(
                            mp.TH073,
                            f"prep_call の相対CVT索引 {rel_cvt} が範囲外")
                    code += P(base_cvt + rel_cvt) + op("SWAP") + op("WCVTF")
                else:
                    code += op("POP")
                prep_items.append(code)
            # shadow 保存: prep 本体・prep_call の後 (prep 末) で
            # S の確定値を shadow へ退避する。
            if splan.shadow_targets:
                prep_items.append(_shadow_save_code(splan))
                for gslot, shadow in splan.shadow_targets:
                    used_slots.update((gslot, shadow))
            prep = comp.assemble(prep_items) if prep_items else b''
            # グリフ compute/asm: tape 初期化 + 本体 (IUP 前へ挿入)
            for i, gp in enumerate(program.glyphs):
                if not gp.scalar_stmts and not glyph_tapes[i]:
                    continue
                items: list = []
                # 兄弟 compute 同名 tape も出現ごとに非共有 base を
                # 個別にゼロ初期化する (仕様3.3)
                for name, base, n in splan.tape_allocs.get(
                        f'glyph:{i}', []):
                    items += comp.tape_init_items(
                        f'glyph:{i}', name, alloc=(base, n))
                items += comp.B(guarded_glyph[i], f'glyph:{i}', None)
                items.append(('label', '__ret__'))
                glyph_scalar[i] = comp.assemble(items)
        finally:
            H.FID.clear()
            H.FID.update(old_fid)

    # 2. グリフ生成 (shift 一時・stab 領域は計画のエフェメラル内)
    glyph_instr: dict[int, bytes] = {}
    gids: dict[int, int] = {}
    warnings: list[str] = list(program.warnings)
    for gi, gp in enumerate(program.glyphs):
        gid = mp.resolve_glyph(font, unicode_cp=gp.unicode_cp)
        gids[gp.unicode_cp] = gid
        contours, contour_flags = extract_outline(font, gid)
        starts = []
        acc = 0
        for c in contours:
            starts.append(acc)
            acc += len(c)
        g = _Glyph(contours)
        g.band = mp.selector_band(upem)
        geo_ops = []
        extra = b''          # IUP 前へ挿入する生成列 (shift/curve/when)
        touched = {0: set(), 1: set()}
        shift_slot = splan.shift_slots.get(gi)
        for o in gp.ops:
            if o[0] == "constrain":
                _, sname, dim, rel_cvt = o
                if not (0 <= rel_cvt < len(program.cvt)):
                    raise GenerateError(
                        mp.TH073, f"constrain の相対CVT索引 {rel_cvt} が範囲外")
                geo_ops.append(("constrain", sname, dim, base_cvt + rel_cvt))
            elif o[0] == "shift":
                _, tgt, ax, dx = o
                extra += op('SVTCA0') if ax == 1 else op('SVTCA1')
                if tgt[0] == 'edge':
                    try:
                        e = g.sel_edge(tgt[1])
                    except geo.Undef as ex:
                        raise GenerateError(TH004, f"セレクタ未定義: {ex}") from ex
                    pts = e['pts']
                    extra += P(shift_slot) + PC32(dx) + op('WS')
                    extra += _batch_shpix(pts, shift_slot)
                    used_slots.add(shift_slot)
                    touched[ax].update(pts)
                elif tgt[0] == 'pt':
                    p = g.extreme(tgt[1], tgt[2])
                    extra += PC32(p) + PC32(dx) + op('SHPIX')
                    touched[ax].add(p)
                else:
                    raise GenerateError(mp.TH073, f"shift 対象 {tgt!r} が不正")
            elif o[0] == "shift_pts":
                # 解決済み点集合への Shift (別名 EdgeRef/PointRef 等)。
                # s_tmp は計画エフェメラル内の確保スロットで、既存
                # Storage を踏まない。
                _, pts, ax, dx = o
                for pt in pts:
                    if not (0 <= pt < acc):
                        raise GenerateError(
                            mp.TH073, f"shift 点 {pt} が範囲外")
                extra += op('SVTCA0') if ax == 1 else op('SVTCA1')
                extra += P(shift_slot) + PC32(dx) + op('WS')
                extra += _batch_shpix(pts, shift_slot)
                used_slots.add(shift_slot)
                touched[ax].update(pts)
            elif o[0] == "curve_align":
                _, ci, which = o
                constituents, _val = curve_extreme(
                    contours, contour_flags, starts, ci, which)
                ax = 1 if which in ('Top', 'Bottom') else 0
                rep = min(constituents)
                extra += op('SVTCA0') if ax == 1 else op('SVTCA1')
                extra += P(rep) + op('MDAP1')
                followers = [p for p in constituents if p != rep]
                if followers:
                    extra += (P(len(followers)) + op('SLOOP')
                              + b''.join(P(p) for p in followers) + op('SHP1'))
                touched[ax].update(constituents)
            elif o[0] in ("when", "when_edge"):
                if o[0] == "when" and isinstance(o[3], (list, tuple)):
                    _, pt, ax, intervals, disp = o
                    pts = [pt]
                elif o[0] == "when":
                    _, pt, ax, lo, hi, disp = o
                    intervals, pts = [(lo, hi)], [pt]
                else:
                    _, ename, intervals, disp = o
                    try:
                        e = g.sel_edge(ename)
                    except geo.Undef as ex:
                        raise GenerateError(TH004, f"セレクタ未定義: {ex}") from ex
                    ax, pts = e['axis'], e['pts']
                for pt in pts:
                    if not (0 <= pt < acc):
                        raise GenerateError(mp.TH073, f"when 点 {pt} が範囲外")
                    for lo, hi in intervals:
                        code, warn = when_code(pt, ax, lo, hi, disp)
                        extra += code
                        warnings.extend(warn)
                touched[ax].update(pts)
            else:
                geo_ops.append(o)
        for node in _walk_ast(gp.scalar_stmts):
            if isinstance(node, tuple) and len(node) >= 3 \
                    and node[0] == 'dyn_shift':
                for pt in node[1]:
                    if not (0 <= pt < acc):
                        raise GenerateError(
                            mp.TH073, f"dyn_shift 点 {pt} が範囲外")
                touched[node[2]].update(node[1])
        try:
            # MIRP cut-in 仕様 (5.7.7.5): Keep+Append は MIRP[0x00]、
            # Replace は通常フラグ。AlignToGrid は通常フラグのまま。
            # scalar 文ストリームは Phase 3 として Phase 2 後・
            # Phase 5 IP 前へ置く (仕様5.3(3)。when/curve の
            # extra は従来どおり IUP 前)
            code, geo_touched = geo.compile_geo(
                g, geo_ops, preserve=False, ignore_dof=True,
                constrain_flags=0x00 if keep_append else None,
                phase3=glyph_scalar.get(gi, b''))
        except geo.DoF as e:
            raise GenerateError(TH002, f"DoF 未解決: {e}") from e
        except geo.Undef as e:
            raise GenerateError(TH004, f"セレクタ未定義: {e}") from e
        for ax in (0, 1):
            touched[ax].update(geo_touched[ax])
        if not gp.ignore_dof:
            for ci, c in enumerate(contours):
                idx = set(range(starts[ci], starts[ci] + len(c)))
                for ax in (0, 1):
                    if not (idx & touched[ax]):
                        raise GenerateError(
                            TH002, f"DoF 未解決: 輪郭{ci} {'XY'[ax]}軸")
        # geo 列末尾の IUP0/IUP1 の前へ extra (when/curve) を挿入
        assert code.endswith(op('IUP0') + op('IUP1'))
        code = code[:-2] + extra + op('IUP0') + op('IUP1')
        # shadow 復元は復元対象グリフ R の生成列先頭 (Keep+Append
        # では既存命令 + GS 初期化列の直後、Phase 1 相当の前) で
        # S 全要素を prep 確定値へ戻す。R 外のグリフには出さない。
        if splan.shadow_targets and gi in splan.restore_glyphs:
            code = _shadow_restore_code(splan) + code
            for gslot, shadow in splan.shadow_targets:
                used_slots.update((gslot, shadow))
        if gp.stab:
            fid_map = {n: base_fdef + i for i, n in enumerate(helpers)}
            scode, swarn = _stab_code(
                gp, gid, acc, stab_slot if stab_slot is not None else 0,
                splan.stab_bases[gi], splan.stab_allocs[gi], fid_map)
            code += scode
            warnings.extend(swarn)
            used_slots.update(range(splan.stab_bases[gi],
                                    splan.stab_bases[gi]
                                    + splan.stab_allocs[gi]))
            if stab_slot is not None:
                used_slots.add(stab_slot)
        if program.stab_shift is not None:
            pt, ax, disp = program.stab_shift
            if not (0 <= pt < acc):
                raise GenerateError(mp.TH073, f"stab 点 {pt} が範囲外")
            slot = stab_slot if stab_slot is not None else 0
            code += (op('SVTCA0') if ax == 1 else op('SVTCA1'))
            code += P(slot) + op('RS') + op('IF')
            code += P(pt) + PC32(disp) + op('SHPIX')
            code += op('EIF')
            used_slots.add(slot)
        glyph_instr[gid] = code

    # 申告 (計画) と実生成の照合: 実使用スロットが計画範囲の外へ
    # 出ていないこと。既存スロット [0, BaseStorage) と予約0への
    # 参照は TH116 (生成コード自身の計画内スロットと stab ホスト
    # スロットは対象外)、総量以上の計画外参照は TH073 とする。
    lo, hi = splan.base_storage, splan.total_storage

    def check_slots(slots, what):
        existing = sorted(
            s for s in slots
            if s != stab_slot and (0 <= s < lo or s == 0))
        if existing:
            raise GenerateError(
                _splan.TH116,
                f"{what}が既存/予約スロットを参照: {existing[:8]} "
                f"(計画範囲 [{lo}, {hi}))")
        outside = sorted(s for s in slots if not (lo <= s < hi))
        if outside:
            raise GenerateError(
                mp.TH073, f"{what}が計画範囲外スロットを参照: "
                          f"{outside[:8]} (計画範囲 [{lo}, {hi}))")

    check_slots(used_slots, "実生成")
    scanned: set[int] = set()
    for chunk in [fpgm, prep, *glyph_instr.values()]:
        scanned |= scan_storage_slots(chunk)
    check_slots(scanned, "生成バイトコード")
    used_slots |= scanned

    # ヘルパ本体は走査せず HELPER_PEAK 表値で CALL 時に算入する
    # (ashr_spec のスタック対方式は線形走査では過大推定になる)。
    for i, (fname, fdef) in enumerate(program.functions.items()):
        fid_peak[base_fdef + len(helpers) + i] = (
            16, len(fdef.get('params', [])), 1)
    peak = 0
    for chunk in [prep, user_fpgm, *glyph_instr.values()]:
        if chunk:
            peak = max(peak, static_stack_peak(chunk, fid_peak))
    if peak > program.max_stack:
        raise GenerateError(
            mp.TH073, f"静的スタックピーク推定 {peak} が申告上限 "
                      f"{program.max_stack} を超える")
    payload = mp.Payload(
        fpgm=fpgm, prep=prep, cvt=list(program.cvt),
        glyph_instr=glyph_instr,
        new_functions=len(helpers) + len(program.functions),
        new_storage=splan.new_storage,
        uses_stab=program.uses_stab or program.stab_shift is not None
        or any(gp.stab for gp in program.glyphs),
        max_stack=max(peak, 1),
        metrics=dict(program.metrics),
        kerning=list(program.kerning),
    )
    return payload, gids, sorted(set(warnings)), helpers, peak, used_slots


def generate_payload(font, config: mp.ModifyConfig,
                     program: Program) -> Generated:
    """ベース確定 -> Storage 単一割当計画 -> TH101/TH113 境界判定 ->
    計画消費生成 -> 申告と実生成の照合、までを行う。"""
    modes = {c: config.component_mode(c)
             for c in ("fpgm", "prep", "cvt", "glyph_instr")}
    # 混在モード: MIRP cut-in 回避は既存グリフ命令が残る場合に必要。
    keep_append = modes["glyph_instr"] == "keep-append"
    uses_stab = (program.uses_stab or program.stab_shift is not None
                 or any(gp.stab for gp in program.glyphs))
    bases = mp.plan_bases(font, config, uses_stab)
    # stab ホストスロット確保: relocate 時は割当範囲先頭に1つ確保する。
    # BaseStorage=0 では予約スロット0を使うため確保しない。
    stab_reserve = 1 if (uses_stab and bases.base_storage > 0
                         and bases.stab_slot == bases.base_storage) else 0
    helpers = _program_helpers(program)
    glyph_plan_inputs = []
    for gp in program.glyphs:
        npts = 0
        if gp.stab:
            gid0 = mp.resolve_glyph(font, unicode_cp=gp.unicode_cp)
            c0, _f0 = extract_outline(font, gid0)
            npts = sum(len(c) for c in c0)
        glyph_plan_inputs.append({
            'scalar_stmts': gp.scalar_stmts, 'stab': gp.stab,
            'npts': npts, 'needs_shift': _glyph_needs_shift(gp)})
    try:
        splan = _splan.build_plan(
            base_storage=bases.base_storage,
            prep_stmts=program.prep_stmts,
            top_tapes=program.top_tapes,
            glyphs=glyph_plan_inputs,
            functions=program.functions,
            helpers=helpers,
            helper_sizes={n: helper_frame_size(n, bases.upem)
                          for n in helpers},
            helper_deps=HELPER_DEPS,
            stab_reserve=stab_reserve,
            prep_call_name=(program.prep_call[0]
                            if program.prep_call else None))
    except _splan.PlanError as e:
        raise GenerateError(e.code, e.message) from e
    if splan.shadow_targets and modes["prep"] == "keep":
        # prep=keep では生成 prep (大域初期化 + shadow 保存) が
        # 書出されず、復元列が未保存 shadow を大域へ書いてしまう。
        raise GenerateError(
            mp.TH073, "shadow 保存・復元には prep の生成 "
                      "(keep-append/replace) が必要である")
    # TH101 / TH113 境界: プログラム自体 (BaseStorage=0 相当) の超過は
    # TH101、オフセット配置でのみ超過する場合は TH113 (仕様 §5.2(6) /
    # §5.7.7.2)。どちらも総量 65535 ちょうどは受理する。
    if splan.standalone_total > 65535:
        raise GenerateError(
            TH101, f"Storage 総量 {splan.standalone_total} が 65535 を超える "
                   f"(BaseStorage={splan.base_storage} 込み総量 "
                   f"{splan.total_storage})")
    if splan.total_storage > 65535:
        raise GenerateError(
            mp.TH113, f"オフセット配置後 Storage 総量 "
                      f"{splan.total_storage} が 65535 を超える "
                      f"(BaseStorage={splan.base_storage}, "
                      f"新規={splan.new_storage})")
    payload, gids, warnings, helpers, peak, used_slots = _generate(
        font, program, bases.base_fdef, bases.base_cvt,
        keep_append=keep_append, stab_slot=bases.stab_slot,
        splan=splan, helpers=helpers)
    # 申告 (計画) と実生成の一致。計画外実使用は _generate 内で照合済み。
    if payload.new_storage != splan.new_storage:
        raise GenerateError(
            mp.TH073, "資源申告と実生成が食い違う "
                      f"(申告 st={splan.new_storage}, "
                      f"実 st={payload.new_storage})")
    plan = mp.make_plan(font, config, payload)
    if (plan.base_fdef, plan.base_cvt, plan.base_storage, plan.stab_slot) \
            != (bases.base_fdef, bases.base_cvt, bases.base_storage,
                bases.stab_slot):
        raise GenerateError(mp.TH073, "生成時計画と書出時計画のベースが食い違う")
    return Generated(payload=payload, plan=plan, glyph_gids=gids,
                     warnings=warnings, helpers=helpers,
                     static_stack_peak=peak, storage_plan=splan,
                     used_slots=frozenset(used_slots))


def modify_generated(input_path, output_path, config: mp.ModifyConfig,
                     program: Program) -> Generated:
    """生成から書き出しまでの一貫経路。Payload の手渡しは介在しない。"""
    font = mp.open_input(
        input_path,
        allow_checksum_mismatch=config.allow_checksum_mismatch)
    for tag in ("head", "maxp", "glyf", "cmap", "fpgm", "prep", "cvt "):
        if tag in font:
            _ = font[tag]
    generated = generate_payload(font, config, program)
    plan = mp.modify_file(input_path, output_path, config, generated.payload)
    if (plan.base_fdef, plan.base_cvt, plan.base_storage) != (
            generated.plan.base_fdef, generated.plan.base_cvt,
            generated.plan.base_storage):
        raise GenerateError(mp.TH073, "生成時計画と書出時計画のベースが食い違う")
    generated.plan = plan
    return generated
