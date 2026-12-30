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
サブセット)、stab 本体 (Discrete/Continuous × All/RandomSinglePoint、
例外の振幅・軸マスク・glitch)、非2048 UPEM 一般化 cast、when EdgeRef・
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
raw の絶対 CVT 添字 (RCVT/WCVTP/WCVTF/MIAP/MIRP/DELTAC)
は区間解析で出力 CVT 範囲内と証明できるものだけを通し、
負・範囲外・上界証明不能な動的添字は TH073 とする
(compiler73。相対索引 rcvt/constrain/prep_call は従来どおり
_validate_program が検査する)。
未対応 (FAIL として明記): 直接 Program API はソース型検査を通らない
(reports/k05-4.md。ただし Program 全体の型・値域・整合は
_validate_program で検証し TH073 等で止める。スカラーの単位型は
任意の型注釈 (decl/lit/tape/top_tapes の末尾要素、関数の
param_types/return_type) と型が確定するノードからの推論の範囲で
検査する (round3 K05)。ソース経路 (source.py) は型注釈付き AST
を出すため、その Program は下流でも単位整合を再検査される
(round4 K05)。ただし直接 API で注釈も確定アンカーも無い単位
不一致は依然として素通りするため、ソース型検査の代替ではない)、
曲線ステム抽出の全面規範化、compose 構造変更、asm リーク
厳密解析。動的 WS[]/RS[] は生成時ガードで安全側に定義済み
(仕様 5.5.1: 許可区間外 WS[] は no-op、範囲外 RS[] は 0)。
"""
from __future__ import annotations

import struct
import sys
from dataclasses import dataclass, field, replace as _dc_replace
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
import extraction as _ex  # noqa: E402  (K04 single extraction API)
import tsc  # noqa: E402
import ws_guard  # noqa: E402
import ins_estimate as _ins  # noqa: E402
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
    constrain / constrain_pts の cvt 索引は Program.cvt への
    相対索引で書く。ソース経路 (source.py) は検証済み構成頂点を
    解決済み形式 ('align_pair'/'constrain_pts'/'align_pts'/
    'touch_pts'/'when_pts' 点集合) で渡し、生成段で名前再抽出しない
    (K04-2)。名前形式は直接API互換として残し、生成段で単一
    抽出API (extraction.py) により1回だけ解決する。
    追加形式:
      ('shift', ('edge',name)|('pt',ci,which), axis, dx26.6)
      ('shift_pts', pts, axis, dx26.6)  # 解決済み点集合 (別名等)
      ('align_pts', pts, axis)           # geo 側 MDAP[1] アンカー
      ('curve_align', contour_index, 'Top'|'Bottom'|'Left'|'Right')
      ('when', point_index, axis, ppem_lo, ppem_hi, disp26.6)
      ('when', point_index, axis, [(lo,hi),...], disp26.6)
      ('when_pts', pts, axis, [(lo,hi),...], disp26.6)
      ('when_edge', edge_name, [(lo,hi),...], disp26.6)
        # 同一操作内の重複区間は合併 (TH203)、空区間は TH235 で
        # DoF 非算入。axis は 0=X / 1=Y 以外 TH073。1操作は
        # when (単頂点) / when_pts (解決済み点集合、ソース経路の
        # EdgeRef/PointRef 1アクション) / when_edge のいずれかで
        # 明示され、生成段は連続する同条件 when 列を束ねない
        # (K06 round7: 束ね推定では別々の PointRef 操作と
        # EdgeRef 点展開を区別できず警告多重度がずれ得た)。
        # 多頂点は正規形 (DELTAP 127ペアバッチ /
        # s_tmp 事前格納+254頂点 SHPIX バッチ、仕様5.4(5)) で
        # 生成する。警告は操作ごとに多重度を保持する。
    """
    # 対象指定は unicode_cp / gid / name のいずれか (併記時は全て
    # 同一 gid を指さなければならない、仕様5.7.3-2 TH072)。
    # 従来形式 unicode_cp のみもそのまま有効。
    unicode_cp: int | None = None
    ops: list = field(default_factory=list)
    ignore_dof: bool = False
    # stab 本体: dict(interval, select, stepping, default, exceptions,
    # inject)。exceptions は [(pts, disp26.6, axis_mask|None)] 先勝ちで、
    # axis_mask は None/0/1。interval は必須の正整数 ({} は TH053)。
    stab: dict | None = None
    # compute/asm tsc AST。Phase 3 動的変位は scalar 文
    # ('dyn_shift', pts_tuple, axis, arg_ast[, direct_asm]) として
    # 文ストリーム内の位置 (条件付き含む) で生成する (C10)
    scalar_stmts: list = field(default_factory=list)
    # ソース経路グリフに Phase 3 直接 asm があるとき True:
    # Phase 3 末尾 (Phase 4 開始直前) へ RestoreDefaultGS を
    # 出す (仕様5.3節3項(ii)、compiler39)。直接 API の raw は
    # 出力指定そのものなので既定 False (呼出側 GS を使う raw
    # グリフを書き換えない。compiler38 の関数/prep 裁定と同形)。
    asm_restore: bool = False
    gid: int | None = None
    name: str | None = None


def _resolve_gp(font, gp) -> int:
    return mp.resolve_glyph(font, gid=gp.gid, name=gp.name,
                            unicode_cp=gp.unicode_cp)


@dataclass
class Program:
    """直接 Program API (出力指定)。スカラー AST の単位型注釈は任意で、
    付けた範囲と推論可能な範囲だけ _validate_program が検査する
    (round3 K05。注釈なし従来形式はそのまま受理し、生成バイト列も
    不変)。注釈形式:
      ('decl', 名前, 式[, 型]) / ('lit', 値[, 型]) /
      ('tape', 名前, 長さ[, 要素型])、top_tapes の (名前, 長さ[, 要素型])、
      functions の dict(params, body[, param_types][, return_type])
    型は 'int'/'bool'/'funits'/'px'/'frames' (return_type のみ
    'void' 可、param_types の要素と return_type は None=不明 可)。
    ソース経路 (source.program_from_source) はこれらの注釈を
    fullpath の型環境から伝播して付ける (round4 K05。素の int
    リテラル 0 はゼロ多相のため注釈しない)。
    注釈は検証後に除去したコピーで生成するため、下流の計画・生成段は
    従来形式だけを見る。呼出側 Program は変更しない。

    strict_types=True (compiler8、明示オプトイン) では注釈を必須化
    する: 全 decl・非ゼロ lit・tape/top_tapes 要素型・関数の
    param_types (None 不可) と return_type が揃わない Program と、
    単位を検査できない raw 文を含む Program は TH104 で止まる。
    ゼロ多相の lit 0 だけは無注釈を許す (型が文脈で決まり不一致を
    生まない)。これにより「注釈もアンカーも無い単位不一致の素通り」
    は strict 指定時に限り閉じる。既定 False では従来どおり受理し
    (残FAIL)、生成バイト列は strict の有無で変わらない。ソース経路
    の型注釈付き AST はこの必須形を満たす。"""
    glyphs: list[GlyphProgram] = field(default_factory=list)
    cvt: list[int] = field(default_factory=list)      # 追加 CVT 値 (funits)
    functions: dict = field(default_factory=dict)     # tsc 形式 name->dict(params, body[, param_types, return_type])
    # prep 生成: (関数名, 引数リスト, 結果を書く相対CVT索引 or None)
    prep_call: tuple[str, list[int], int | None] | None = None
    max_stack: int = 256         # 申告上限 (仕様上限)。静的推定が超えたら TH073
    uses_stab: bool = False
    # stab 最小形: (point_index, axis, disp26.6)。ホストスロットが
    # 非0のとき IUP 後に変位する。本体 (RNG/lerp) は未実装。
    stab_shift: tuple[int, int, int] | None = None
    prep_stmts: list = field(default_factory=list)   # prep 本体 tsc AST
    # ソース経路 prep に直接 asm があるとき True: prep 末尾へ
    # RestoreDefaultGS を出す (仕様5.5.4節、compiler38)。
    # 直接 API の raw は出力指定そのものなので既定 False
    # (呼出側 GS を使う raw 関数/prep を書き換えない)。
    prep_asm_restore: bool = False
    # 生成コードの Zone 0 (twilight) 要求点数 (仕様3.2.2/5.2、
    # compiler40)。ソース経路は fullpath の解析値
    # (resource['twilight']) を入れる。直接 API の raw は出力
    # 指定そのものなので既定 0 で、raw が Zone 0 を使う場合は
    # 呼出側が明示する。Payload.max_twilight へそのまま渡り、
    # 適用段が既存 maxTwilightPoints との大きい方を書く
    # (仕様5.7.8)。
    max_twilight: int = 0
    top_tapes: list = field(default_factory=list)    # [(名前, 長さ[, 要素型])]
    metrics: dict = field(default_factory=dict)      # gid -> (advance, lsb)
    kerning: list = field(default_factory=list)      # [(左gid, 右gid, 値)]
    warnings: list = field(default_factory=list)     # ソース検証段の警告
    strict_types: bool = False   # True で型注釈必須化 (compiler8)


@dataclass
class Generated:
    payload: mp.Payload
    plan: mp.Plan
    glyph_gids: dict[int, int]     # unicode -> gid (unicode指定分のみ)
    target_gids: list[int] = field(default_factory=list)  # 全対象gid
    # auto_remove_referencing_glyphs 明示オプトインで自動除去対象に
    # なった参照グリフ gid (compiler7。通常は空)
    auto_removed_gids: list[int] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    helpers: list[str] = field(default_factory=list)
    static_stack_peak: int = 0
    # 生成が消費した正規 Storage 単一割当計画 (申告)。実生成の
    # new_storage / 使用スロット集合と照合済み。
    # F5 総命令数合算推定 (実行単位ごと)。ins_estimate.
    # aggregate_report 形式。完走保証ではない。全グリフ分の
    # 報告 dict で巨大になるため repr には含めない
    # (生成バイト・Payload は不変。compiler178統合)。
    instruction_estimate: dict = field(default_factory=dict,
                                       repr=False)
    storage_plan: _splan.StoragePlan | None = None
    used_slots: frozenset = frozenset()  # 実生成が参照したスロット集合


# --- 輪郭抽出 (曲線対応) -----------------------------------------------------

def _check_post_num_glyphs_raw(font) -> None:
    """reader に残る生 post の宣言・内容不整合を TH070 とする
    (compiler87、compiler88 で内容まで拡張、compiler89 で
    判定本体を modify_proto._check_post_raw_reader へ移し
    直接 Payload 経路と同一境界にした)。

    実測・境界の詳細は modify_proto._check_post_raw_reader の
    docstring 参照。ここでは生成段の診断型 GenerateError へ
    寄せるため委譲だけを行う (コード・文面は同一、既存
    TH070・新規診断なし)。reader が無い構築形、実体化後に
    formatType 自体を変えた形、WOFF 等の flavor 形、生 post が
    読めない形は本判定では証明できないため判定しない
    (flavor・sfntVersion の容器宣言自体は compiler91 で
    Modify 全入口が TH070 とし、extract_outline・
    cap_height_ref の WOFF 既存受理だけが残る)。
    正常入力の生成バイトは不変で、post を実体化しない。
    """
    try:
        mp._check_post_raw_reader(font)
    except mp.ModifyError as e:
        raise GenerateError(e.code, e.message) from None


def _require_table(font, tag: str) -> None:
    """対象限定入口が結果の決定に必要なテーブルの欠落・
    実体 None を TH070 とする (compiler104)。

    extract_outline・cap_height_ref は対象限定入口であり、
    結果に不要なテーブルの欠落・実体 None は既存受理を
    維持する (extract_outline の cmap 欠落、cap_height_ref
    で H の輪郭が読める場合の head 欠落、任意テーブルの
    実体 None、WOFF 読込形)。一方、結果の決定に必要な
    テーブル (extract_outline の glyf、cap_height_ref の
    cmap と、H が写る場合の glyf、head.yMax フォール
    バック時の head) が欠落・実体 None の形は、従来
    未捕捉 KeyError となり、reader が残る実体 None 形では
    生バイト列から黙って復活して受理された (実体化の
    有無で結果が変わる。compiler102・103 と同境界)。
    欠けた内容は他のテーブルから一意に定まらず、H 不在・
    空輪郭へのフォールバックで黙って隠さないため、全入口
    の必須テーブル判定と同一文面の既存コード TH070
    (新規診断なし) で、実体化で None が置き換わる前に
    止める。lazy 未実体化 (reader に項目がある形) は
    実体化せず受理し、stub 辞書形 (値 None が存在を表す
    形) は既存境界を維持する。正常入力の生成バイトは
    不変である。
    """
    tables = getattr(font, "tables", None)
    if isinstance(tables, dict) and tag in tables \
            and tables[tag] is None \
            and not isinstance(font, dict):
        raise GenerateError(
            mp.TH070,
            f"必須テーブル {tag} の実体が None で"
            "構造として読めない")
    try:
        present = tag in font
    except Exception:
        # tables だけを持つ stub 形は tables の有無で見る
        present = isinstance(tables, dict) and tag in tables
    if not present:
        raise GenerateError(
            mp.TH070, f"必須テーブル {tag} がない")


def _glyph_contour_count_bad(glyph):
    """輪郭数-2以下 (var複合・未定義) の値。無ければ None。

    判定本体は modify_proto._glyph_contour_count_bad
    (compiler84 と同形。compiler108 で glyph_point_count と
    同一境界にするため一本化した)。"""
    return mp._glyph_contour_count_bad(glyph)


def _check_one_glyph_contours(gid, name, glyph) -> None:
    bad = _glyph_contour_count_bad(glyph)
    if bad is not None:
        where = f"gid={gid} の" if isinstance(gid, int) \
            and gid >= 0 else ""
        raise GenerateError(
            mp.TH070,
            f"{where}グリフ {name!r} の輪郭数 {bad} が "
            "-2以下 (var複合・未定義) で対象外であり"
            "構造として読めない")


def _derived_glyph_order(font):
    """導出したグリフ順。導出不能は未捕捉例外でなく TH070。"""
    try:
        order = font.getGlyphOrder()
    except Exception as e:
        raise GenerateError(
            mp.TH070,
            f"glyphOrder を導出できず構造として読めない: {e}"
        ) from e
    if not isinstance(order, (list, tuple)) \
            or any(not isinstance(name, str) for name in order):
        raise GenerateError(
            mp.TH070,
            "glyphOrder がグリフ名の列でなく構造として読めない")
    return order


def _check_derived_glyph_contours(font) -> None:
    """導出後のグリフ順で輪郭数-2以下を TH070 とする
    (compiler87)。

    compiler84 は実体化済み glyf でグリフ順が証明できる
    範囲 (キャッシュ・glyf/post 一時属性) だけを判定し、
    順が証明できない実体化済み形は残FAILだった。実測では
    post 形式3.0 で font/glyf の順を消し post.glyphOrder
    =None (形式3.0 の正常な一時状態) とした形で、
    program_from_source が輪郭数-2の H で未捕捉
    NotImplementedError、-3の A・属性だけ-2の H では
    受理となり、extract_outline・cap_height_ref も
    未捕捉例外だった (generate_payload は計画段の再判定で
    TH070 になっていた)。ソース・生成経路はこの後
    getGlyphOrder() で順を必ず導出するため、導出後の順で
    全グリフを判定すれば区別できる。余分な glyf 辞書項目
    (順に無い名) の輪郭数は対象外だが、項目自体は
    compiler93 で _check_glyf_glyph_order が TH070 とし、
    空・輪郭数0・単純・複合 (-1) は既存受理のままである。
    導出順のグリフが辞書に無い形も同じく TH070 とする
    (compiler75 の欠落判定と同形。余分項目で件数を
    合わせた形の未捕捉 KeyError を防ぐ)。正常入力の
    生成バイトは不変である。
    """
    try:
        if "glyf" not in font:
            return
    except Exception:
        return
    order = _derived_glyph_order(font)
    glyphs = getattr(font["glyf"], "glyphs", None)
    if not isinstance(glyphs, dict):
        raise GenerateError(
            mp.TH070, "glyf.glyphs が辞書でなく構造として読めない")
    for gid, name in enumerate(order):
        glyph = glyphs.get(name)
        if glyph is None:
            raise GenerateError(
                mp.TH070,
                f"glyf にグリフ {name!r} がなく構造として読めない")
        _check_one_glyph_contours(gid, name, glyph)


def extract_outline(font, gid: int):
    """(contours, flags) を返す。contours は座標列、flags は輪郭別 on-curve。

    compiler87・88: 生 post の numGlyphs・形式別内容不整合と、対象グリフの
    輪郭数-2以下・辞書欠落は未捕捉例外でなく TH070 とする
    (全グリフの判定は生成・ソース入口の
    _check_derived_glyph_contours が担当する)。
    compiler104: 結果に必要な glyf の欠落・実体 None も
    未捕捉 KeyError・reader からの黙った復活でなく TH070
    とする。cmap 等の不要テーブルの欠落・実体 None と
    WOFF 読込形の既存受理は維持する。
    compiler105: 範囲外・負・非整数 (bool/float/str/None 等)
    の gid も、未捕捉 IndexError/TypeError や負添字による
    末尾グリフの黙った受理でなく、仕様5.7.3-5 の既存
    コード TH071 (GlyphMappingNotFound。新規診断なし。
    resolve_glyph・config.glyphs の gid 範囲外判定と同形)
    とする。範囲の分母は索引に使う導出グリフ順の長さで
    あり (resolve_glyph と同一)、maxp 欠落・実体 None の
    既存受理は維持する。診断優先順は生 post・glyf 欠落
    TH070 が先で、グリフ順導出後に gid を判定する。
    正常入力の生成バイトは不変である。
    compiler108: 対象グリフの展開不能 (lazy/WOFF 形で
    展開に要る head・loca 欠落、グリフ実体が str/int 等、
    切断・破損 data) も未捕捉 KeyError/AttributeError/
    struct.error でなく既存コード TH070 (新規診断なし。
    glyph_point_count・cap_height_ref と同境界・同一文面)
    とする。複合の TH032・空輪郭の TH069 と、展開済み形の
    head・loca・maxp 欠落等の既存受理は維持する。"""
    _check_post_num_glyphs_raw(font)
    _require_table(font, "glyf")
    order = _derived_glyph_order(font)
    if not _is_int(gid) or not (0 <= gid < len(order)):
        raise GenerateError(mp.TH071, f"gid={gid!r} が範囲外")
    name = order[gid]
    try:
        glyf_table = font["glyf"]    # lazy 未実体化を実体化する
    except Exception as e:
        raise GenerateError(
            mp.TH070,
            f"グリフ {name!r} を展開できず構造として"
            f"読めない: {e}") from e
    glyphs = getattr(glyf_table, "glyphs", None)
    glyph = glyphs.get(name) if isinstance(glyphs, dict) else None
    if glyph is None:
        raise GenerateError(
            mp.TH070,
            f"glyf にグリフ {name!r} がなく構造として読めない")
    _check_one_glyph_contours(gid, name, glyph)
    try:
        glyph = glyf_table[name]    # 未展開グリフを展開する
        is_composite = glyph.isComposite()
    except Exception as e:
        raise GenerateError(
            mp.TH070,
            f"グリフ {name!r} を展開できず構造として"
            f"読めない: {e}") from e
    if is_composite:
        raise GenerateError(
            TH032, f"複合グリフ {name!r} への幾何操作は非対応 "
                   "(構成グリフ側へヒントを付けること)")
    try:
        coords, end_pts, flags = glyph.getCoordinates(glyf_table)
    except Exception as e:
        raise GenerateError(
            mp.TH070,
            f"グリフ {name!r} を展開できず構造として"
            f"読めない: {e}") from e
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


def _check_outline_maxp_overflow(font) -> None:
    """輪郭・点数系 maxp 6欄の実態が uint16 に収まらない入力を
    TH063 で止める (compiler85)。

    maxPoints / maxContours / maxCompositePoints /
    maxCompositeContours / maxComponentElements /
    maxComponentDepth はいずれも uint16 欄であり、実態が
    65,535 を超える形 (例: 30,000点の単純グリフ3個を合成した
    展開後90,000点の複合グリフ、65,536点の単純グリフ) は
    出力 maxp へ実態を書けない。従来は適用段の実態修復
    (compiler56) が 65,535 で頭打ちにして受理・出力していた
    ため、宣言が実態を覆わないフォントが黙って出ていた。
    仕様5.2節はこの超過を TH063 BinaryFieldOverflow と定める
    ため、既存コード TH063 (新規診断なし) で生成前に止める。

    実態の数え方は適用段の実態修復と同一定義 (生 glyf の
    ヘッダ・endPts・コンポーネント列だけから数え座標は展開
    しない。展開済みは endPts/coordinates・components。複合は
    平坦化合計、深さは単純・空を0として複合で1を足す) で、
    合計は 65,536 で飽和させる。空グリフは0点0輪郭である。
    循環・欠落コンポーネント・切断形・var 複合 (輪郭数-2以下)
    の平坦化は証明できないためそのグリフ分を数えない
    (直接のコンポーネント個数だけは数える。残FAIL)。
    実態が 65,535 以下の正常入力では何もせず、生成バイトは
    不変である。直接 Payload 経路 (apply_modify) は
    modify_proto 側の範囲で本検査を通らない (残FAIL)。
    """
    if "glyf" not in font:
        return
    order = font.getGlyphOrder()
    glyphs = font["glyf"].glyphs
    cap = 65536
    base_cache: dict[str, tuple] = {}
    base_glyphs_get = glyphs.get if type(glyphs) is dict else None

    def base(name):
        info = base_cache.get(name)
        if info is not None:
            return info
        glyph = base_glyphs_get(name) \
            if base_glyphs_get is not None else glyphs.get(name)
        info = ("unknown", 0, 0, None)
        if glyph is not None:
            raw = glyph.__dict__.get("data")
            if raw is not None:
                if not raw:
                    info = ("empty", 0, 0, None)
                elif len(raw) >= 10:
                    n_contours = struct.unpack_from(">h", raw, 0)[0]
                    if n_contours > 0:
                        if 10 + 2 * n_contours <= len(raw):
                            # compiler131: 点数は endPts 末尾
                            # +1 だけで定まる (全読は不要)。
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
                            if flags & 0x0008:    # WE_HAVE_A_SCALE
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
                            info = ("composite", 0, 0, tuple(comps))
            else:
                n_contours = getattr(glyph, "numberOfContours", 0)
                if isinstance(n_contours, int) \
                        and not isinstance(n_contours, bool):
                    if n_contours > 0:
                        end_pts = getattr(
                            glyph, "endPtsOfContours", None)
                        coords = getattr(glyph, "coordinates", None)
                        points = max(
                            end_pts[-1] + 1 if end_pts else 0,
                            len(coords) if coords is not None else 0)
                        if points or end_pts or coords is not None:
                            info = ("simple", points, n_contours, None)
                    elif n_contours == 0:
                        info = ("empty", 0, 0, None)
                    elif n_contours == -1:
                        comps = getattr(glyph, "components", None)
                        if comps is not None and all(
                                hasattr(c, "glyphName")
                                for c in comps):
                            info = ("composite", 0, 0,
                                    tuple(c.glyphName
                                          for c in comps))
        base_cache[name] = info
        return info

    flat: dict[str, tuple | None] = {}

    def flatten(root):
        if root in flat:
            return flat[root]
        kind, points, contours, comps = base(root)
        if kind != "composite":
            flat[root] = (points, contours, 0) \
                if kind in ("simple", "empty") else None
            return flat[root]
        stack = [[root, comps, 0, 0, 0, 0]]
        path = {root}
        while stack:
            frame = stack[-1]
            name, fcomps, idx = frame[0], frame[1], frame[2]
            if idx >= len(fcomps):
                result = (frame[3], frame[4],
                          min(cap, frame[5] + 1))
                flat[name] = result
                stack.pop()
                path.discard(name)
                if stack:
                    parent = stack[-1]
                    parent[3] = min(cap, parent[3] + result[0])
                    parent[4] = min(cap, parent[4] + result[1])
                    parent[5] = max(parent[5], result[2])
                continue
            frame[2] = idx + 1
            comp = fcomps[idx]
            if comp in flat:
                sub = flat[comp]
            elif comp in path:
                sub = None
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
            frame[3] = min(cap, frame[3] + sub[0])
            frame[4] = min(cap, frame[4] + sub[1])
            frame[5] = max(frame[5], sub[2])
        return flat[root]

    # compiler131 系統C (性能、結果不変): 超過判定を展開し、
    # base の保持命中は呼出なしで読む。欄の優先順は従来どおり。
    # compiler133 系統C: 単純・空・不明の生グリフはその場で
    # 判定する (情報の保持は従来どおり行い、後段の複合参照
    # でも同じ情報を使う。保持済みの情報がある場合はそれを
    # 優先する)。
    glyphs_get = glyphs.get if type(glyphs) is dict else None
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
                    if points > 65535:
                        raise GenerateError(
                            "TH063",
                            f"グリフ {name!r} の実態 maxPoints が "
                            "uint16 上限 65535 を超える")
                    if n_contours > 65535:
                        raise GenerateError(
                            "TH063",
                            f"グリフ {name!r} の実態 maxContours が "
                            "uint16 上限 65535 を超える")
                    continue
            info = base(name)
        kind, points, contours, comps = info
        if kind == "simple":
            if points > 65535:
                raise GenerateError(
                    "TH063",
                    f"グリフ {name!r} の実態 maxPoints が "
                    "uint16 上限 65535 を超える")
            if contours > 65535:
                raise GenerateError(
                    "TH063",
                    f"グリフ {name!r} の実態 maxContours が "
                    "uint16 上限 65535 を超える")
            continue
        elif kind == "composite":
            # compiler133 系統C: modify_proto 側と同形の直接計算
            # (構成先が複合を含む形は従来の flatten へ戻す)。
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
            values = (("maxCompositePoints",
                       result[0] if result else 0),
                      ("maxCompositeContours",
                       result[1] if result else 0),
                      ("maxComponentElements", len(comps)),
                      ("maxComponentDepth",
                       result[2] if result else 0))
        else:
            continue
        for field_name, value in values:
            if value > 65535:
                raise GenerateError(
                    "TH063",
                    f"グリフ {name!r} の実態 {field_name} が "
                    "uint16 上限 65535 を超える")


def cap_height_ref(font):
    """CapHeight reference y0 (spec 6.1, K04): expanded ymax of the
    'H' (U+0048) glyph when it has contours (composite expanded),
    else head.yMax.  Shared by generation here and, via
    source.py, by fullpath verification, so both use one band
    centre."""
    # compiler87・88: 生 post の numGlyphs・形式別内容不整合と H の
    # 輪郭数-2以下・辞書欠落は、フォールバックで黙って
    # 隠さず TH070 とする (extract_outline と同境界)。
    # compiler104: 結果に必要な cmap (H の有無の決定) と、
    # H が写る場合の glyf、フォールバック時の head の
    # 欠落・実体 None も未捕捉 KeyError・reader からの
    # 黙った復活でなく TH070 とする。不要な場合 (H 不在時の
    # glyf、H の輪郭が読める場合の head) の欠落・実体 None
    # と WOFF 読込形の既存受理は維持する。
    _check_post_num_glyphs_raw(font)
    _require_table(font, "cmap")
    # compiler86: Unicode cmap を持たない形 (空 cmap・
    # Mac/symbol・形式14のみ) では H 不在として扱い、
    # 仕様5.7.4.2 の head.yMax フォールバックへ落とす
    # (gid/name 指定の幾何opsは正当な既存受理であり、
    # 一律停止しない)。
    # compiler107: H の有無の決定に必要な cmap 実体構造
    # (cmap.tables=None・tables={}・選択サブテーブルの
    # cmap=None・platform 欄不正等) は、未捕捉例外や
    # H 不在フォールバックへの黙った落下でなく、
    # _best_unicode_cmap の境界で既存コード TH070 と
    # する。選択されないサブテーブルや対象外コードの
    # 破損など結果に不要なものの既存受理は維持する。
    # compiler108: H の展開不能 (lazy/WOFF 形で展開に要る
    # head・loca 欠落、グリフ実体が str/int 等、切断・破損
    # data、複合の構成先欠落) も未捕捉例外や head.yMax
    # フォールバックへの黙った落下でなく既存コード TH070
    # (extract_outline・glyph_point_count と同境界・同一
    # 文面) とする。H 不在・空輪郭のフォールバックと
    # 展開済み形の head・loca・maxp 欠落は維持する。
    try:
        cmap = mp._best_unicode_cmap(font) or {}
    except mp.ModifyError as e:
        raise GenerateError(e.code, e.message) from None
    name = cmap.get(0x48)
    if 0x48 in cmap and not isinstance(name, str):
        raise GenerateError(
            mp.TH070,
            f"cmap の参照先グリフ名 {name!r} (コード 0x48) が "
            "glyphOrder になく構造として読めない")
    if name is not None:
        _require_table(font, "glyf")
        try:
            glyf_table = font["glyf"]    # lazy 未実体化を実体化する
        except Exception as e:
            raise GenerateError(
                mp.TH070,
                f"グリフ {name!r} を展開できず構造として"
                f"読めない: {e}") from e
        glyphs = getattr(glyf_table, "glyphs", None)
        g = glyphs.get(name) if isinstance(glyphs, dict) else None
        if g is None:
            raise GenerateError(
                mp.TH070,
                f"glyf にグリフ {name!r} がなく構造として読めない")
        # gid はキャッシュ済み順で証明できる場合だけ付け、
        # 本判定のためにグリフ順を新たに導出しない。
        order = getattr(font, "glyphOrder", None)
        _check_one_glyph_contours(
            order.index(name)
            if isinstance(order, (list, tuple))
            and name in order else -1, name, g)
        try:
            g = glyf_table[name]    # 未展開グリフを展開する
            coords, _end, _flags = g.getCoordinates(glyf_table)
            if len(coords):
                return max(int(y) for _x, y in coords)
        except GenerateError:
            raise
        except Exception as e:
            raise GenerateError(
                mp.TH070,
                f"グリフ {name!r} を展開できず構造として"
                f"読めない: {e}") from e
    _require_table(font, "head")
    return int(font["head"].yMax)


# --- 曲線極値 ----------------------------------------------------------------
# 単一API化 (K04 round2 統合, 仕様3.6.1節12項): 正規実装は
# kit/patched/extraction.curve_extreme のみ。本関数は Modify 直接APIの
# (座標列, flags列, starts) 形式を抽出APIの (x, y, on) 形式へ写して
# 委譲するだけであり、極値意味論をここで再実装しない。旧コピーとの
# 意図的差異 (平坦極値辺の全体union、implied結合点の構成頂点化、
# 全off-curve真輪郭、空輪郭TH004、未知方向TH014) は正規API側の
# 仕様どおりであり、生成 (curve_align) も同じ結果を使う。

def curve_extreme(contours, contour_flags, starts, ci, which):
    """曲線極値の (構成頂点リスト, 極値 Fraction) を返す。

    extraction.curve_extreme への委譲。同値タイで構成頂点が
    分かれる場合は TH067、空輪郭 TH004、範囲外 TH108、
    未知方向 TH014。形の不正 (ci非整数・flags/starts不整合) は
    直接API検証として TH073。"""
    if not _is_int(ci):
        raise GenerateError(
            mp.TH073, f"曲線極値 輪郭 {ci!r} は整数でなければならない")
    if len(contour_flags) != len(contours) or len(starts) != len(contours):
        raise GenerateError(mp.TH073, "曲線極値 contours/flags/starts 長不一致")
    converted = []
    base = 0
    for contour, flags, start in zip(contours, contour_flags, starts):
        if len(flags) != len(contour) or start != base:
            raise GenerateError(
                mp.TH073, "曲線極値 flags/starts が輪郭列と不整合")
        converted.append([(xy[0], xy[1], 1 if f else 0)
                          for xy, f in zip(contour, flags)])
        base += len(contour)
    try:
        return _ex.curve_extreme(converted, ci, which)
    except _ex.ExtractionError as e:
        raise GenerateError(e.code, e.msg) from e


# --- 直接 Program API の形検証 -------------------------------------------------
#
# ソース経路は fullpath/source 側で検証済みの形だけを渡すが、直接
# Program API は型検査を通らない (reports/k05-4.md)。ここでは
# when 区間・軸と stab 辞書について、黙って誤生成したり
# KeyError/TypeError で落ちたりする形を TH073 等の診断へ倒す。

def _is_int(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def _check_axis(axis, what: str) -> int:
    if not _is_int(axis) or axis not in (0, 1):
        raise GenerateError(
            mp.TH073, f"{what} の軸 {axis!r} は 0 (X) または 1 (Y) "
                      "でなければならない")
    return axis


def _check_int32(v, what: str) -> int:
    if not _is_int(v) or not (-2147483648 <= v <= 2147483647):
        raise GenerateError(
            mp.TH073, f"{what} {v!r} は 32 ビット整数でなければならない")
    return v


_STAB_KEYS = frozenset(
    ('interval', 'select', 'stepping', 'default', 'exceptions', 'inject'))


def _validate_stab(info) -> dict:
    """stab 辞書の形を検証してそのまま返す (呼出側は変更しない)。

    stab={} のような空辞書は「stab なし」として黙って落とさず、
    interval 必須 (仕様5.6.2-1) として TH053 で止める。interval
    非整数・mask 不正等の形の誤りは TH073、interval<=0 は
    TH052 とする。"""
    if not isinstance(info, dict):
        raise GenerateError(
            mp.TH073, f"stab {info!r} は辞書でなければならない")
    unknown = sorted(set(info) - _STAB_KEYS, key=repr)
    if unknown:
        raise GenerateError(
            mp.TH073, f"stab の未知プロパティ {unknown!r}")
    if 'interval' not in info:
        raise GenerateError(
            'TH053', "stab interval は必須である (仕様5.6.2-1)")
    k = info['interval']
    if not _is_int(k):
        raise GenerateError(
            mp.TH073, f"stab interval {k!r} は整数でなければならない")
    if k < 1 or k > 2147483647:
        raise GenerateError(
            'TH052', f"stab interval {k} は 1..2147483647 でなければならない")
    select = info.get('select', 'All')
    stepping = info.get('stepping', 'Discrete')
    if select not in ('All', 'RandomSinglePoint') \
            or stepping not in ('Discrete', 'Continuous'):
        raise GenerateError(
            mp.TH073, f"stab select/stepping が不正: {select!r}/{stepping!r}")
    _check_int32(info.get('default', 0), "stab default")
    if 'inject' in info and not isinstance(info['inject'], bool):
        raise GenerateError(
            mp.TH073, f"stab inject {info['inject']!r} は bool でなければならない")
    exceptions = info.get('exceptions', [])
    if not isinstance(exceptions, (list, tuple)):
        raise GenerateError(
            mp.TH073, f"stab exceptions {exceptions!r} はリストでなければならない")
    for exc in exceptions:
        if not isinstance(exc, (list, tuple)) or len(exc) != 3:
            raise GenerateError(
                mp.TH073, f"stab 例外 {exc!r} は (pts, disp, mask) でなければならない")
        pts, disp, mask = exc
        if not isinstance(pts, (list, tuple)) or not pts \
                or not all(_is_int(pt) for pt in pts):
            raise GenerateError(
                mp.TH073, f"stab 例外点 {pts!r} は空でない整数リストでなければならない")
        if len(set(pts)) != len(pts):
            raise GenerateError(
                mp.TH073, f"stab 例外点 {pts!r} に重複がある")
        _check_int32(disp, "stab 例外変位")
        if mask is not None and (not _is_int(mask) or mask not in (0, 1)):
            raise GenerateError(
                mp.TH073, f"stab 例外 mask {mask!r} は None/0/1 でなければならない")
    return info


def _validate_stab_shift(stab_shift) -> None:
    if stab_shift is None:
        return
    if not isinstance(stab_shift, (list, tuple)) or len(stab_shift) != 3:
        raise GenerateError(
            mp.TH073, f"stab_shift {stab_shift!r} は (pt, axis, disp) でなければならない")
    pt, axis, disp = stab_shift
    if not _is_int(pt) or pt < 0:
        raise GenerateError(mp.TH073, f"stab_shift 点 {pt!r} は非負整数でなければならない")
    _check_axis(axis, "stab_shift")
    _check_int32(disp, "stab_shift 変位")


def _merge_when_intervals(intervals, what: str = "when"):
    """when 区間列を有効 ppem 域 1..65535 へ切り取り、重複・隣接を
    合併した互いに素な区間列と、空区間があったか・重複があったかを
    返す。同一操作内の重複区間は二重変位にせず合併する (診断は
    呼出側で TH203/TH235 として出す)。"""
    if not isinstance(intervals, (list, tuple)):
        raise GenerateError(
            mp.TH073, f"{what} 区間 {intervals!r} は区間リストでなければならない")
    clipped = []
    had_empty = not intervals
    for iv in intervals:
        if not isinstance(iv, (list, tuple)) or len(iv) != 2 \
                or not _is_int(iv[0]) or not _is_int(iv[1]):
            raise GenerateError(
                mp.TH073, f"{what} 区間 {iv!r} は整数対でなければならない")
        lo, hi = max(iv[0], 1), min(iv[1], 65535)
        if lo > hi:
            had_empty = True
            continue
        clipped.append((lo, hi))
    clipped.sort()
    merged: list[tuple[int, int]] = []
    had_overlap = False
    for lo, hi in clipped:
        if merged and lo <= merged[-1][1]:
            had_overlap = True
            merged[-1] = (merged[-1][0], max(merged[-1][1], hi))
        elif merged and lo == merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], hi)
        else:
            merged.append((lo, hi))
    return merged, had_empty, had_overlap



# --- 直接 Program API の型・整合検証 (K05 残) ---------------------------------
#
# ソース経路 (source.py) は fullpath の型検査を通した形だけを渡すが、
# 直接 Program API はその検査を通らない。従来は when 区間・軸と stab
# 辞書・stab_host_time の形だけを検証していたため、それ以外の不正な
# 入力は (a) 黙って誤生成する、(b) TypeError/KeyError/IndexError 等の
# 生例外で落ちる、(c) 誤った診断コードになる、のいずれかだった。
# ここでは Program 全体 (グリフ/ops/CVT/関数/prep_call/tape/metrics/
# kerning/warnings/max_stack とスカラー AST) の型・値域・整合
# (呼出引数数、戻り値の有無と使用文脈、宣言前参照、tape 宣言位置、
# rcvt 索引、重複グリフ等) を計画段の前に検証し、GenerateError の
# 診断 (原則 TH073、仕様に固有コードがあるものはそのコード) へ倒す。
#
# スカラーの単位型 (round3 K05): AST 拡張は後方互換に可能と判定した。
# 束縛位置への任意注釈 (decl/lit/tape/top_tapes の末尾要素、関数の
# param_types/return_type。Program の docstring 参照) を受け付け、
# 注釈と「型が確定するノード」(cast2 の対象型、rcvt=px、ppem=int、
# 比較・論理=bool、旧 cast 形式の結果型) から仕様3.4の演算表で
# 推論できる範囲を検査する (原則 TH104、比較 TH023/TH038、
# 単項 TH024、条件 TH107、return TH017、未知型名 TH051)。
# 型不明 (None) はワイルドカードとして素通りさせる: 注釈なし lit は
# int と決め付けない (従来形式の直接 API 入力では単位リテラル等も
# 素の lit であり得るため、int 決め付けは正当な Program を誤って
# 弾く)。ソース経路は round4 で型注釈付き AST を出すようになった
# (fullpath _scalar_stmts(typed=True) が decl/lit/tape 注釈を、
# source.py が関数シグネチャと top_tapes 要素型を伝播する。素の
# int リテラル 0 はゼロ多相のため注釈しない) ため、ソース由来
# Program の単位不一致はこの検証でも捕まる。round6 で素通り範囲を
# 縮小した: 確定文脈での使用によるスロット型の絞り込み、分岐・
# ループ内で確定した型の分岐前スロットへの合流 (影束縛は除く)、
# tcompound 要素型の絞り込み、hcall 共有ヘルパの型規則、
# 未注釈シグネチャの本体確定分推論 (仮引数の確定文脈使用と確定
# return 型。呼出側からは推論しないため単位多相関数は多相のまま)。
# round7 でさらに縮小した: 値コピー (decl/assign/twrite の右辺が
# var/tread/その単項マイナス) の等式追跡 (使用による絞り込みだけを
# 伝播し、再代入・再宣言・raw・大域を書き得る呼出・tz_* の
# Storage 書込みで epoch を切るため、逐次再利用は誤って弾かない)、
# tz_* カーソルの int->int 型規則。
# round8 で等式追跡を型保存式へ広げた: 結果型が背後スロット型と
# 常に一致する式 (加減算の両辺、剰余の左辺、int アンカーとの
# 乗除算の相手辺、mod_mul_div/lerp32/signed_mod 等) の等式、
# 加減算・比較の両辺同士の等式、tcompound 加減算の要素と値の
# 等式、確定文脈の期待型の型保存式への伝播。あわせて関数
# シグネチャの関係推論 (戻り型と一致する仮引数、本体内で型が
# 等しくなる仮引数同士) を本体から推論し、呼出引数同士・
# 戻り値と引数の等式を呼出側へ伝播する (呼出側の型からは
# 推論しないため単位多相関数は多相のまま)。
# round9 で型保存でない乗除剰余の選言制約 (結果・オペランドの
# 型可能性集合を遅延制約として保持し、後から確定した型で剪定
# して一意に定まるスロットを絞り込む) と、大域スロットを介する
# 文脈跨ぎ等式の安全範囲 (大域を書かない関数の戻り値・仮引数・
# 大域同士の関係、無条件の最終大域書込みと仮引数の関係、
# prep 外で書かれない大域同士の prep 等式・制約の伝播) を入れた。
# round10 で入れ子の型保存でない式の結果を一時型変数で結ぶ
# 制約連鎖、乗除剰余制約の仮引数・戻り値・大域への射影による
# 選言シグネチャ (未知書込み raw/tz_* 本体と書込み大域端点は除く)、
# if/else 全経路で同じ仮引数・大域由来値を書く条件付き大域
# 書込みの関係を入れた。
# round11 で生値境界 prep_call へ、明示注釈を種として関係・
# 大域関係・選言シグネチャで一意に定まる端点型だけを伝播する
# ようにした (注釈の無い端点への推論型の持込みはしない)。
# round12 で、注釈を全て剥離した複写への再推論との差分により
# 「注釈が無ければ確定しなかった」仮引数・戻り型 (本体内の
# 局所 decl/lit 注釈や被呼出側注釈を種とする分を含む) も
# prep_call 境界へ適用するようにした。注釈なしでも確定する
# 使用推論型 (bool 使用・cast 戻り・ビット演算 int 等) は
# 差分に出ないため従来どおり適用しない。
# compiler8 で、全経路で最終値が定まる大域書込み (算術値・
# 枝違い・定数条件の片枝) と全経路で返る戻り値 (複数 return
# の値違い) を、最終値端点を含む可能性集合の和集合として
# 呼出側へ伝播するようにした。prep_call 境界へは注釈剪定で
# 初めて一意化した端点型だけを伝播し、cast 結果等の本体
# 推論は漏らさない。compiler10 で片枝のみ・書込み前 return・
# ループ内書込み・上書きを挟む書込みも呼出前大域端点を含む
# 最終値代替の和集合として伝播し、compiler11 で到達定義により
# 再代入・分岐内・ループ内局所、仮引数再代入、中間大域/tape
# 経由、代替端点3〜4つ、ループ条件式呼出、raw/tz 本体で
# 上書き後に確定する書込みまで広げた。compiler23 で、WS[]
# を含まず呼出・ジャンプ・再定義・未知 opcode・IF/ELSE/EIF
# 不整合も含まない raw は Storage スロットを書かないと証明
# できるため未知書込みとして扱わず、等式・最終値・選言
# シグネチャ・到達定義の追跡を切らないようにした。compiler25
# で、WS[] 書込み値の型由来とスタック効果が証明できる raw を
# 型付き may-write 代替 (入力代替・従来定義との和集合) として
# 最終値・到達定義で弱めて追跡するようにした (既知スロットの
# 論理同一性は割当計画依存のため決め付けない。書込み値の型が
# 証明できない raw・tz_* が最終値として残る経路は残FAIL)。
# compiler26 で型由来の証明範囲を広げた: GC[]/MD[] = px、
# 同単位同士の除算 = int、分岐合流で枝ごとに型が違う値の
# 型集合和集合、同じ raw 内で全経路書込み済みの既知スロット
# への RS[] 由来、候補全てが型証明できる動的 CINDEX/MINDEX。
# tz_* は書込み値 0 がゼロ多相で自由型のため代替にしても
# 制約を作れず、注釈なし素通りは後方互換のため既定を変えず、
# ともに残FAILとして維持する (理由は reports/compiler26-
# residual.md)。
# ただし直接 API で注釈も確定アンカーも無い単位不一致 (素の lit
# 同士、未知書込みで上書きされ得る最終値等、上記の
# 安全範囲外の経由、raw asm 内の単位そのもの、生値境界
# prep_call の注釈アンカー無し推論型) は依然として素通りする
# (残FAIL)。必須注釈化は従来形式の直接 API 入力を壊すため採らない。
# 注釈は検証後に除去したコピーで生成するので、計画・生成段と
# 生成バイト列は従来と同一である。

_SCALAR_TYPES = frozenset(('int', 'bool', 'funits', 'px', 'frames'))
# 仕様3.5 cast 表 (恒等変換は別途許容)。ity=None は従来形式
# (px/funits への変換として生成段が振り分ける) のみ許容する。
_CAST2_ALLOWED = frozenset((
    ('px', 'funits'), ('funits', 'px'), ('px', 'int'), ('int', 'px'),
    ('int', 'funits'), ('int', 'frames'), ('funits', 'int'),
    ('frames', 'int'), ('int', 'bool'), ('bool', 'int')))
_BIN_OPS = frozenset(('+', '-', '*', '/', '%', '<', '<=', '>', '>=',
                      '==', '!=', '&', '|', '^', '<<', '>>'))
_COMPOUND_OPS = frozenset(('+', '-', '*', '/', '%', '&', '|', '^',
                           '<<', '>>'))
# hcall 共有ヘルパの引数数 (vthelpers.fns の args、tz_* はカーソル1引数)
_HCALL_ARITY = {n: len(H.fns[n][0].args) for n in HELPER_DEPS
                if not n.startswith('tz_')}
_HCALL_ARITY.update({f'tz_{j}': 1 for j in range(12)})


def _bad(msg, code=None):
    raise GenerateError(code or mp.TH073, msg)


_UNIT_TYPES = frozenset(('funits', 'px', 'frames'))
_NUMERIC_TYPES = frozenset(('int', 'funits', 'px', 'frames'))
_COMPARE_OPS = frozenset(('<', '<=', '>', '>=', '==', '!='))
# 旧 cast 形式 (tsc) の (入力型, 結果型)。仕様3.5 の対応組合せ。
_CAST_LEGACY_TYPES = {'cpx': ('funits', 'px'), 'cfu': ('px', 'funits'),
                      'cpxi': ('int', 'px'), 'cinp': ('px', 'int')}


def _check_type_ann(v, what, allow_void=False):
    """型注釈を検証して型名または None (不明) を返す。

    未知の型名は TH051 (仕様3.5)、型名でない値は形式不正 TH073。"""
    if v is None:
        return None
    if not isinstance(v, str):
        _bad(f"{what} 型注釈 {v!r} は型名文字列でなければならない")
    if v in _SCALAR_TYPES or (allow_void and v == 'void'):
        return v
    _bad(f"{what} 型注釈 {v!r} が未知の型である", code='TH051')


def _expect_type(actual, expected, what, code='TH104'):
    """確定した型同士の不一致だけを診断する (不明は素通り)。"""
    if actual is not None and expected is not None and actual != expected:
        _bad(f"{what} の型 {actual} が期待型 {expected} と一致しない",
             code=code)


def _bin_type(op, lt, rt, what):
    """仕様3.4 演算表による結果型。不明オペランドは、正当な補完で
    結果型が一意に定まる場合だけその型を返し、そうでなければ None。
    確定した型同士で表にない組合せは診断する (比較 TH023/TH038、
    それ以外 TH104)。"""
    if op in _COMPARE_OPS:
        if lt is not None and rt is not None and lt != rt:
            if (lt in _UNIT_TYPES and rt == 'int') or \
                    (rt in _UNIT_TYPES and lt == 'int'):
                # ゼロ多相形でない int 式と単位型の比較 (仕様3.4)。
                # 注釈なし lit 0 は型不明なのでここへ来ない。
                _bad(f"{what} 単位型と int 式の比較は認可されていない "
                     f"({lt} {op} {rt})", code='TH038')
            _bad(f"{what} 比較の型が一致しない ({lt} {op} {rt})",
                 code='TH023')
        if op not in ('==', '!=') and (lt == 'bool' or rt == 'bool'):
            # 相手が型不明でも、正当な補完は bool 同士しかなく
            # bool の順序比較自体が認可されていない (round6)。
            _bad(f"{what} bool の順序比較は認可されていない ({op})",
                 code='TH023')
        return 'bool'
    if op in ('&', '|', '^', '<<', '>>'):
        for t in (lt, rt):
            if t is not None and t != 'int':
                _bad(f"{what} ビット演算・シフトは int のみ "
                     f"({lt} {op} {rt})", code='TH104')
        return 'int'
    # 算術 + - * / %: bool への適用は相手が不明でも確定違反。
    if lt == 'bool' or rt == 'bool':
        _bad(f"{what} bool への算術演算は認可されていない "
             f"({lt} {op} {rt})", code='TH104')
    if op in ('+', '-'):
        if lt is not None and rt is not None and lt != rt:
            _bad(f"{what} 加減算の型が一致しない ({lt} {op} {rt})",
                 code='TH104')
        return lt if lt is not None else rt
    if op == '*':
        if lt in _UNIT_TYPES and rt in _UNIT_TYPES:
            _bad(f"{what} 単位型同士の乗算は認可されていない "
                 f"({lt} * {rt})", code='TH104')
        if lt in _UNIT_TYPES or rt in _UNIT_TYPES:
            return lt if lt in _UNIT_TYPES else rt
        if lt == 'int' and rt == 'int':
            return 'int'
        return None
    if op == '/':
        if lt is not None and rt is not None:
            if lt in _UNIT_TYPES and rt == lt:
                return 'int'
            if lt in _UNIT_TYPES and rt == 'int':
                return lt
            if lt == 'int' and rt == 'int':
                return 'int'
            _bad(f"{what} 除算の型組合せが認可されていない "
                 f"({lt} / {rt})", code='TH104')
        if rt in _UNIT_TYPES or lt == 'int':
            return 'int'    # 正当な補完は同単位同士/int同士のみ
        return None
    # op == '%'
    if lt is not None and rt is not None:
        if lt in _UNIT_TYPES and rt in (lt, 'int'):
            return lt
        if lt == 'int' and rt == 'int':
            return 'int'
        _bad(f"{what} 剰余の型組合せが認可されていない "
             f"({lt} % {rt})", code='TH104')
    if lt in _UNIT_TYPES:
        return lt
    if rt in _UNIT_TYPES:
        return rt
    if lt == 'int':
        return 'int'
    return None


def _is_seq(v) -> bool:
    return isinstance(v, (list, tuple))


def _check_seq(v, what):
    if not _is_seq(v):
        _bad(f"{what} {v!r} はリストでなければならない")
    return v


def _check_name(v, what):
    if not isinstance(v, str) or not v:
        _bad(f"{what} {v!r} は空でない文字列でなければならない")
    return v


def _check_pts(v, what):
    _check_seq(v, what)
    if not v:
        _bad(f"{what} は空でない点リストでなければならない")
    for pt in v:
        if not _is_int(pt) or pt < 0:
            _bad(f"{what} の点 {pt!r} は非負整数でなければならない")
    if len(set(v)) != len(v):
        _bad(f"{what} {list(v)!r} に重複点がある")
    return list(v)


def _check_rel_cvt(v, cvt_len, what):
    if not _is_int(v) or not (0 <= v < cvt_len):
        _bad(f"{what} の相対CVT索引 {v!r} が範囲外 "
             f"(cvt {cvt_len} 件)")


def _check_no_extra_attrs(obj, fields, what):
    try:
        attrs = vars(obj)
    except TypeError:
        _bad(f"{what} {obj!r} の形式が不正")
    extra = sorted(set(attrs) - set(fields), key=repr)
    if extra:
        _bad(f"{what} の未知フィールド {extra!r}")
    missing = [f for f in fields if f not in attrs]
    if missing:
        _bad(f"{what} のフィールド {missing!r} が欠落している")


def _validate_op(o, cvt_len, what):
    if not _is_seq(o) or not o or not isinstance(o[0], str):
        _bad(f"{what} 操作 {o!r} の形式が不正")
    kind = o[0]
    if kind in ('when', 'when_pts', 'when_edge'):
        _parse_when_op(o)          # 区間・軸・変位の形 (既存検証)
        if kind == 'when':
            if not _is_int(o[1]) or o[1] < 0:
                _bad(f"{what} when 点 {o[1]!r} は非負整数でなければならない")
        elif kind == 'when_pts':
            _check_pts(o[1], f"{what} when_pts")
        else:
            _check_name(o[1], f"{what} when_edge エッジ名")
        return
    if kind == 'constrain':
        if len(o) != 4:
            _bad(f"{what} constrain 操作 {o!r} の形式が不正")
        _check_name(o[1], f"{what} constrain セレクタ名")
        want_dim = {'Leftmost': 'Width', 'Rightmost': 'Width',
                    'Middle': 'Height'}.get(o[1])
        if want_dim is not None and o[2] != want_dim:
            _bad(f"{what} constrain {o[1]!r} の次元 {o[2]!r} は "
                 f"{want_dim!r} でなければならない")
        if want_dim is None and o[2] not in ('Width', 'Height'):
            _bad(f"{what} constrain 次元 {o[2]!r} が不正")
        _check_rel_cvt(o[3], cvt_len, f"{what} constrain")
        return
    if kind == 'constrain_pts':
        if len(o) != 5:
            _bad(f"{what} constrain_pts 操作 {o!r} の形式が不正")
        outer = _check_pts(o[1], f"{what} constrain_pts outer")
        inner = _check_pts(o[2], f"{what} constrain_pts inner")
        if set(outer) & set(inner):
            _bad(f"{what} constrain_pts の outer/inner が重なる: {o!r}")
        _check_axis(o[3], f"{what} constrain_pts")
        _check_rel_cvt(o[4], cvt_len, f"{what} constrain_pts")
        return
    if kind == 'align_pair':
        if len(o) != 4:
            _bad(f"{what} align_pair 操作 {o!r} の形式が不正")
        outer = _check_pts(o[1], f"{what} align_pair outer")
        inner = _check_pts(o[2], f"{what} align_pair inner")
        if set(outer) & set(inner):
            _bad(f"{what} align_pair の outer/inner が重なる: {o!r}")
        _check_axis(o[3], f"{what} align_pair")
        return
    if kind in ('align_pts', 'touch_pts', 'shift_pts'):
        if len(o) != (4 if kind == 'shift_pts' else 3):
            _bad(f"{what} {kind} 操作 {o!r} の形式が不正")
        _check_pts(o[1], f"{what} {kind}")
        _check_axis(o[2], f"{what} {kind}")
        if kind == 'shift_pts':
            _check_int32(o[3], f"{what} shift_pts 変位")
        return
    if kind == 'interp':
        if len(o) != 5:
            _bad(f"{what} interp 操作 {o!r} の形式が不正")
        for pt in o[1:4]:
            if not _is_int(pt) or pt < 0:
                _bad(f"{what} interp 点 {pt!r} は非負整数でなければならない")
        if len({o[1], o[2], o[3]}) != 3:
            _bad(f"{what} interp の対象点と参照点が重なる: {o!r}")
        _check_axis(o[4], f"{what} interp")
        return
    if kind == 'curve_align':
        if len(o) != 3:
            _bad(f"{what} curve_align 操作 {o!r} の形式が不正")
        if not _is_int(o[1]) or o[1] < 0:
            _bad(f"{what} curve_align 輪郭 {o[1]!r} は非負整数でなければならない")
        if o[2] not in ('Top', 'Bottom', 'Left', 'Right'):
            _bad(f"{what} curve_align 方向 {o[2]!r} が不正")
        return
    if kind in ('align', 'shift'):
        if len(o) != (2 if kind == 'align' else 4):
            _bad(f"{what} {kind} 操作 {o!r} の形式が不正")
        tgt = o[1]
        if not _is_seq(tgt) or not tgt or not isinstance(tgt[0], str):
            _bad(f"{what} {kind} 対象 {tgt!r} の形式が不正")
        allowed = ('stem', 'stem_outer', 'edge', 'pt', 'raw') \
            if kind == 'align' else ('edge', 'pt')
        if tgt[0] not in allowed:
            _bad(f"{what} {kind} 対象 {tgt!r} が不正")
        if tgt[0] in ('stem', 'stem_outer', 'edge'):
            if len(tgt) != 2:
                _bad(f"{what} {kind} 対象 {tgt!r} の形式が不正")
            _check_name(tgt[1], f"{what} {kind} セレクタ名")
        elif tgt[0] == 'pt':
            if len(tgt) != 3:
                _bad(f"{what} {kind} 対象 {tgt!r} の形式が不正")
            if not _is_int(tgt[1]) or tgt[1] < 0:
                _bad(f"{what} {kind} 輪郭 {tgt[1]!r} は非負整数でなければならない")
            if tgt[2] not in ('Top', 'Bottom', 'Left', 'Right'):
                _bad(f"{what} {kind} 方向 {tgt[2]!r} が不正")
        else:                                   # raw
            if len(tgt) != 2 or not _is_int(tgt[1]) or tgt[1] < 0:
                _bad(f"{what} align raw 点 {tgt!r} は非負整数でなければならない")
        if kind == 'shift':
            _check_axis(o[2], f"{what} shift")
            _check_int32(o[3], f"{what} shift 変位")
        return
    _bad(f"{what} 未知の操作 {kind!r}")


def _collect_decl_names(stmts, out):
    """文リスト中の decl 名を (入れ子含め) 集める。形の検証は別途。"""
    if not _is_seq(stmts):
        return
    for st in stmts:
        if not _is_seq(st) or not st:
            continue
        if st[0] == 'decl' and len(st) >= 2 and isinstance(st[1], str):
            out.add(st[1])
        elif st[0] == 'if' and len(st) >= 4:
            _collect_decl_names(st[2], out)
            _collect_decl_names(st[3], out)
        elif st[0] == 'while' and len(st) >= 3:
            _collect_decl_names(st[2], out)
        elif st[0] == 'for' and len(st) >= 5:
            _collect_decl_names([st[1]], out)
            _collect_decl_names(st[4], out)


def _collect_decl_type_anns(stmts, var_out, tape_out):
    """prep 文中の decl/tape 型注釈を (入れ子含め) 先読みする。

    大域は宣言順によらず関数・グリフから可視であり、prep 内の
    前方参照も従来受理されてきたため、注釈だけは先に型環境へ入れる
    (推論で確定する型は prep 検証の走査順で入る)。形・注釈値の
    検証は別途 _validate_stmts が行うため、ここでは正しい型名の
    注釈だけを拾う。同一名の競合は検証走査側で診断する。"""
    if not _is_seq(stmts):
        return
    for st in stmts:
        if not _is_seq(st) or not st:
            continue
        if st[0] == 'decl' and len(st) == 4 \
                and isinstance(st[1], str) and isinstance(st[3], str) \
                and st[3] in _SCALAR_TYPES:
            var_out.setdefault(st[1], st[3])
        elif st[0] == 'tape' and len(st) == 4 \
                and isinstance(st[1], str) and isinstance(st[3], str) \
                and st[3] in _SCALAR_TYPES:
            tape_out.setdefault(st[1], st[3])
        elif st[0] == 'if' and len(st) >= 4:
            _collect_decl_type_anns(st[2], var_out, tape_out)
            _collect_decl_type_anns(st[3], var_out, tape_out)
        elif st[0] == 'while' and len(st) >= 3:
            _collect_decl_type_anns(st[2], var_out, tape_out)
        elif st[0] == 'for' and len(st) >= 5:
            _collect_decl_type_anns([st[1]], var_out, tape_out)
            _collect_decl_type_anns(st[4], var_out, tape_out)


def _scan_return_kinds(stmts, kinds):
    if not _is_seq(stmts):
        return
    for st in stmts:
        if not _is_seq(st) or not st:
            continue
        if st[0] == 'return':
            kinds.add('value')
        elif st[0] == 'returnvoid':
            kinds.add('void')
        elif st[0] == 'if' and len(st) >= 4:
            _scan_return_kinds(st[2], kinds)
            _scan_return_kinds(st[3], kinds)
        elif st[0] == 'while' and len(st) >= 3:
            _scan_return_kinds(st[2], kinds)
        elif st[0] == 'for' and len(st) >= 5:
            _scan_return_kinds(st[4], kinds)


def _definitely_returns_value(stmts) -> bool:
    """文リストが全経路で値 return するか (形は検証済み前提)。"""
    for st in stmts:
        if st[0] == 'return':
            return True
        if st[0] == 'if' and st[3] is not None \
                and _definitely_returns_value(st[2]) \
                and _definitely_returns_value(st[3]):
            return True
    return False


def _var_key(ctx, name):
    """変数スロットの同一性キー (env, 名前, 束縛トークン)。"""
    if name in ctx.types:
        return ('local', name, ctx.binding.get(name))
    if name in ctx.globals or ctx.kind == 'prep':
        return ('global', name, None)
    return ('local', name, ctx.binding.get(name))


def _tape_key(ctx, name):
    if name in ctx.tape_types:
        return ('tape', name, ctx.tape_binding.get(name))
    return ('gtape', name, None)


def _bump_epoch(ctx):
    """式結果一時変数の再利用キャッシュを無効化する (round10)。

    同一 AST ノードオブジェクトの再出現でも、再代入・再宣言・
    分岐合流・呼出等でスロット epoch が変われば別の一時変数を
    作らなければならない。"""
    ctx._epoch = getattr(ctx, '_epoch', 0) + 1


def _key_current(ctx, key) -> bool:
    """キーが現在の束縛を指すか (影束縛・再宣言で stale になる)。"""
    env, name, token = key
    if env == 'expr':
        # 入れ子式・呼出結果の一時型変数 (round10)。歴史的な
        # 式結果の型であり、束縛の影・再宣言では stale にならない
        # (背後スロット側の epoch 切断で制約自体が落ちる)。
        return True
    if env == 'local':
        return name in ctx.types and ctx.binding.get(name) is token
    if env == 'tape':
        return name in ctx.tape_types \
            and ctx.tape_binding.get(name) is token
    if env == 'global':
        return name in ctx.globals or ctx.kind == 'prep'
    return name in ctx.global_tapes


def _bump_origin(ctx):
    """仮引数由来ラベルの変更を制約評価キャッシュへ知らせる
    (compiler22)。param_origin・param_tainted を書き換える
    箇所は全てここを通す。"""
    ctx._origin_version = getattr(ctx, '_origin_version', 0) + 1


def _break_alias(ctx, key):
    """スロットの再代入・再宣言でコピー等式の epoch を切る。

    round9 の遅延算術制約も、値の epoch が切れたスロットを含む
    ものは落とす (逐次再利用を誤って弾かないため)。"""
    for nb in ctx.alias.pop(key, ()):
        ctx.alias.get(nb, set()).discard(key)
    ctx.param_origin.pop(key, None)
    _bump_origin(ctx)
    ctx.constraints = [c for c in ctx.constraints if key not in c[1]]
    _bump_epoch(ctx)


def _break_global_alias(ctx):
    """大域を書き得る呼出の後、大域端点の等式を切る (round7)。

    呼出先は大域変数・大域 tape を書き換え得るため、呼出前の
    コピー値と呼出後の大域値は同一とは限らない。局所同士の
    等式と局所の仮引数由来は呼出の影響を受けない。"""
    for key in [k for k in ctx.alias if k[0] in ('global', 'gtape')]:
        _break_alias(ctx, key)
    for key in [k for k in ctx.param_origin
                if k[0] in ('global', 'gtape')]:
        ctx.param_origin.pop(key, None)
    _bump_origin(ctx)
    ctx.constraints = [c for c in ctx.constraints
                       if not any(k[0] in ('global', 'gtape')
                                  for k in c[1])]
    _bump_epoch(ctx)


def _break_all_alias(ctx):
    """raw asm・tz_* のように任意スロットを書き得る操作の後。"""
    ctx.alias.clear()
    ctx.param_origin.clear()
    _bump_origin(ctx)
    ctx.constraints = []
    _bump_epoch(ctx)


def _slot_type(ctx, key):
    # compiler21: 呼出ごとに表の辞書を組み立てない。
    env, name, _token = key
    if env == 'local':
        return ctx.types.get(name)
    if env == 'global':
        return ctx.global_types.get(name)
    if env == 'tape':
        return ctx.tape_types.get(name)
    if env == 'gtape':
        return ctx.global_tape_types.get(name)
    if env == 'expr':
        return ctx.expr_types.get(name)
    raise KeyError(env)


def _origin_labels(ctx, key):
    """スロット値の型が一致する仮引数名の集合 (round7/8)。

    仮引数スロット自体は代入汚染前だけ自身をラベルとし、
    param_origin はコピー・型保存式・等式で引き継がれた分。"""
    labels = set(ctx.param_origin.get(key, ()))
    if key[0] == 'local' and key[2] is not None \
            and ctx.param_tokens.get(key[1]) is key[2] \
            and key[1] not in ctx.param_tainted:
        labels.add(key[1])
    return labels


def _link_alias(ctx, dest, src):
    """型等式を張り、仮引数由来を双方へ引き継ぐ (round7/8)。

    双方の型が既に確定して食い違えば TH104 (呼出引数同士の
    等式のように、リンク時点で初めて競合が見える場合がある)。
    仮引数由来は対称に合併するが、仮引数スロット自身の名前は
    自身の origin に入れない (代入汚染後の使用を呼出側の型と
    誤って推論しないため。汚染前の自身は _origin_labels が
    暗黙に加える)。"""
    if dest == src:
        return
    dest_ty, src_ty = _slot_type(ctx, dest), _slot_type(ctx, src)
    if dest_ty is not None and src_ty is not None \
            and dest_ty != src_ty:
        _bad(f"型等式で結ばれるスロットの型が一致しない "
             f"({dest[1]!r}: {dest_ty} と {src[1]!r}: {src_ty})",
             code='TH104')
    ctx.alias.setdefault(dest, set()).add(src)
    ctx.alias.setdefault(src, set()).add(dest)
    labels = _origin_labels(ctx, dest) | _origin_labels(ctx, src)
    if len(labels) >= 2:
        ctx.param_eq_seen.add(frozenset(labels))
    for key in (dest, src):
        own = {key[1]} if key[0] == 'local' and key[2] is not None \
            and ctx.param_tokens.get(key[1]) is key[2] else set()
        rest = labels - own
        if rest:
            ctx.param_origin[key] = rest
        else:
            ctx.param_origin.pop(key, None)
    _bump_origin(ctx)
    # 一端の型が既に確定していれば他端もその型である
    # (呼出結果と引数の等式のように、右辺型だけでは dest が
    # 型付けされない場合がある。round8)。
    if dest_ty is not None and src_ty is None:
        _refine_slot(ctx, src, dest_ty, "型等式")
    elif src_ty is not None and dest_ty is None:
        _refine_slot(ctx, dest, src_ty, "型等式")


def _link_sources(ctx, keys):
    """スロットキー集合を型等式で全て結ぶ。"""
    keys = [k for k in dict.fromkeys(keys) if _key_current(ctx, k)]
    for other in keys[1:]:
        _link_alias(ctx, keys[0], other)


def _anchor_type(ctx, node):
    """副作用なしに分かる式の確定型 (型保存判定用、round8)。

    検証済み式に対してだけ使う近似であり、分からなければ None。
    int アンカー (ppem・int 注釈 lit・int 確定スロット等) の
    判定にだけ使うため、網羅は要らない。"""
    if not isinstance(node, tuple) or not node:
        return None
    kind = node[0]
    if kind == 'lit' and len(node) == 3:
        return node[2] if node[2] in _SCALAR_TYPES else None
    if kind == 'var' and len(node) == 2:
        return ctx.var_type(node[1])
    if kind == 'tread' and len(node) in (3, 4):
        return ctx.tape_type(node[1])
    if kind == 'ppem' and len(node) == 1:
        return 'int'
    if kind == 'rcvt' and len(node) == 2:
        return 'px'
    if kind == 'cast' and len(node) == 3:
        pair = _CAST_LEGACY_TYPES.get(node[1])
        return pair[1] if pair else None
    if kind == 'cast2' and len(node) in (3, 4):
        return node[1] if node[1] in _SCALAR_TYPES else None
    if kind == 'un' and len(node) == 3:
        return 'bool' if node[1] == '!' else _anchor_type(ctx, node[2])
    if kind in ('and', 'or') and len(node) == 3:
        return 'bool'
    if kind == 'bin' and len(node) == 4:
        if node[1] in _COMPARE_OPS:
            return 'bool'
        if node[1] in ('&', '|', '^', '<<', '>>'):
            return 'int'
        if node[1] in ('+', '-'):
            lt = _anchor_type(ctx, node[2])
            return lt if lt is not None else _anchor_type(ctx, node[3])
    if kind == 'call' and len(node) == 3:
        return ctx.fn_return_types.get(node[1])
    if kind == 'hcall' and len(node) == 3 \
            and isinstance(node[2], list):
        fixed = _HCALL_FIXED.get(node[1]) \
            if '_HCALL_FIXED' in globals() else None
        if fixed is not None:
            return fixed[1]
        if node[1] in ('mod_mul_div', 'signed_mod') and node[2]:
            return _anchor_type(ctx, node[2][0])
        if node[1] == 'lerp32' and len(node[2]) >= 2:
            return _anchor_type(ctx, node[2][0]) \
                or _anchor_type(ctx, node[2][1])
        if node[1] in ('signed_tdiv', 'tdiv_pos') \
                and len(node[2]) >= 2:
            lt = _anchor_type(ctx, node[2][0])
            rt = _anchor_type(ctx, node[2][1])
            if rt in _UNIT_TYPES or lt == 'int':
                return 'int'
            if lt in _UNIT_TYPES and rt == 'int':
                return lt
    return None


def _type_source_keys(ctx, node):
    """結果型が背後スロット型と常に一致する式の元キー集合。

    round7 の値コピー (var/tread/単項マイナス) に加え、round8 で
    型保存式へ広げた: 加減算は両辺、剰余は左辺 (単位%単位・
    単位%int・int%int のいずれも結果は左辺型)、乗算は相手が
    int アンカーの場合の辺、除算は右辺が int アンカーの場合の
    左辺、hcall mod_mul_div/lerp32/signed_mod は結果と同型の
    引数、ユーザー呼出は戻り型と一致すると推論された仮引数
    (fn_return_rel) に対応する実引数。型保存でない式
    (未知同士の乗算・除算、比較・論理・cast 等の結果型確定式)
    は空集合であり、等式は張らない (残FAIL)。"""
    if not isinstance(node, tuple) or not node:
        return set()
    kind = node[0]
    if kind == 'var' and len(node) == 2:
        return {_var_key(ctx, node[1])}
    if kind == 'tread' and len(node) in (3, 4):
        return {_tape_key(ctx, node[1])}
    if kind == 'un' and len(node) == 3 and node[1] == '-':
        return _type_source_keys(ctx, node[2])
    if kind == 'bin' and len(node) == 4:
        op, left, right = node[1], node[2], node[3]
        if op in ('+', '-'):
            return _type_source_keys(ctx, left) \
                | _type_source_keys(ctx, right)
        if op == '%':
            return _type_source_keys(ctx, left)
        if op == '*':
            if _anchor_type(ctx, right) == 'int':
                return _type_source_keys(ctx, left)
            if _anchor_type(ctx, left) == 'int':
                return _type_source_keys(ctx, right)
        if op == '/' and _anchor_type(ctx, right) == 'int':
            return _type_source_keys(ctx, left)
        return set()
    if kind == 'hcall' and len(node) == 3 \
            and isinstance(node[2], list):
        args = node[2]
        if node[1] in ('mod_mul_div', 'signed_mod') and args:
            return _type_source_keys(ctx, args[0])
        if node[1] == 'lerp32' and len(args) >= 2:
            return _type_source_keys(ctx, args[0]) \
                | _type_source_keys(ctx, args[1])
        if node[1] in ('signed_tdiv', 'tdiv_pos') \
                and len(args) >= 2 \
                and _anchor_type(ctx, args[1]) == 'int':
            return _type_source_keys(ctx, args[0])
        return set()
    if kind == 'call' and len(node) == 3 \
            and isinstance(node[2], list):
        rel = ctx.fn_return_rel.get(node[1]) or ()
        keys = set()
        for i in rel:
            if i < len(node[2]):
                keys |= _type_source_keys(ctx, node[2][i])
        # round9: 大域を書かない関数が大域スロット由来の値を
        # 返す場合、戻り値の型はその大域スロット型と一致する。
        keys |= set(ctx.fn_return_global.get(node[1]) or ())
        return keys
    return set()


class _AstCtx:
    """スカラー AST 検証の文脈。declared/tapes は走査順に増える。

    型環境 (round3 K05): types は当該文脈の局所束縛 (仮引数・decl)
    の型、tape_types は局所 tape の要素型で、値 None は型不明。
    global_types/global_tape_types は大域スロットの型で、文脈間で
    共有する (大域 decl と同名のグリフ/関数内 decl・代入は計画意味論
    どおり大域スロットへの書込みであり、その型で検査する)。
    分岐 (branch) では型環境を複写するが、round6 から分岐前に
    存在したスロットについて分岐内で確定した型 (代入・書込み・
    確定文脈での使用による絞り込み) は分岐外へ合流させる
    (同一スロットへの異型の確定は分岐を跨いでも不一致)。
    分岐内 decl の影束縛への確定は束縛トークンで区別し、
    外側の同名スロットへは合流させない。"""

    def __init__(self, *, kind, what, functions, fn_returns, cvt_len,
                 globals_declared, global_tapes, declared=(), tapes=(),
                 types=None, tape_types=None, global_types=None,
                 global_tape_types=None, fn_param_types=None,
                 fn_return_types=None, return_type=None,
                 binding=None, tape_binding=None, refined=None,
                 param_tokens=None, param_use=None, param_tainted=None,
                 collect_returns=None, alias=None, param_origin=None,
                 fn_param_eq=None, fn_return_rel=None,
                 fn_writes=None,
                 param_eq_seen=None, constraints=None,
                 fn_return_global=None, fn_param_global=None,
                 fn_global_eq=None, fn_sig_constraints=None,
                 expr_types=None, epoch=0, expr_cache=None,
                 next_expr_id=0, ann_global_types=None,
                 ann_global_tape_types=None):
        self.kind = kind                # 'prep' | 'glyph' | 'fn'
        self.what = what
        self.functions = functions      # name -> params list
        self.fn_returns = fn_returns    # name -> 'value' | 'void' | 'mixed'
        self.cvt_len = cvt_len
        self.globals = globals_declared
        self.global_tapes = global_tapes
        self.declared = set(declared)
        self.tapes = set(tapes)
        self.types = dict(types) if types else {}
        self.tape_types = dict(tape_types) if tape_types else {}
        self.global_types = global_types if global_types is not None \
            else {}
        self.global_tape_types = global_tape_types \
            if global_tape_types is not None else {}
        # 明示注釈の大域型 (compiler11: 呼出前スナップショットへ
        # 継いでよいのは注釈と当該文脈で確定した型だけであり、
        # 被呼出側書込みで後から確定したスロット型は呼出前値の
        # 型証拠にならない)。
        self.ann_global_types = dict(ann_global_types) \
            if ann_global_types is not None \
            else dict(self.global_types)
        self.ann_global_tape_types = dict(ann_global_tape_types) \
            if ann_global_tape_types is not None \
            else dict(self.global_tape_types)
        # 関数シグネチャ: 注釈に加え、round6 から本体で確定する
        # 未注釈シグネチャ (仮引数の確定文脈での使用・確定した
        # return 型) も推論して固定する。呼出側の型からは推論
        # しないため、恒等関数等の単位多相な関数は多相のまま。
        self.fn_param_types = fn_param_types or {}
        self.fn_return_types = fn_return_types or {}
        # 関係シグネチャ (round8): fn_param_eq は本体で型が等しく
        # なる仮引数添字のグループ、fn_return_rel は戻り型と
        # 一致する仮引数添字。いずれも本体から推論し、呼出側の
        # 型からは推論しない。
        self.fn_param_eq = fn_param_eq or {}
        self.fn_return_rel = fn_return_rel or {}
        # 大域関係シグネチャ (round9): fn_return_global は戻り型と
        # 一致する大域スロットキー、fn_param_global は仮引数添字と
        # 型が一致する大域スロットキー、fn_global_eq は呼出で
        # 型等式が成立する大域スロットキー同士のグループ。
        # いずれも大域を書かない関数 (無条件最終書込みの仮引数
        # 関係を除く) について本体から推論する。
        self.fn_return_global = fn_return_global or {}
        self.fn_param_global = fn_param_global or {}
        self.fn_global_eq = fn_global_eq or {}
        # 選言シグネチャ (round10): 本体の遅延制約を仮引数・
        # 戻り値・大域端点へ射影した型可能性集合。
        self.fn_sig_constraints = fn_sig_constraints or {}
        # 関数ごとの推移的大域書込み集合 (compiler10:
        # 呼出前スナップショットの再接続判定用)。
        self.fn_writes = fn_writes or {}
        # 入れ子式・呼出結果の一時型変数 (round10)。
        self.expr_types = dict(expr_types) if expr_types else {}
        self._epoch = epoch
        self._expr_cache = dict(expr_cache) if expr_cache else {}
        self._next_expr_id = next_expr_id
        self.return_type = return_type  # 検証中関数の注釈/推論戻り型
        # 束縛トークン: 局所 decl の影束縛と外側スロットを区別する。
        self.binding = dict(binding) if binding else {}
        self.tape_binding = dict(tape_binding) if tape_binding else {}
        # この文脈で新たに確定した型 {(env, 名前): (型, トークン)}。
        # 分岐合流 (merge_branch) が分岐前スロット分だけ外へ運ぶ。
        self.refined = dict(refined) if refined else {}
        # 仮引数シグネチャ推論用: 仮引数束縛トークン、確定文脈で
        # 使用された型、代入で汚染された仮引数 (以後の使用は
        # 呼出側の値とは限らないため推論に使わない)。
        self.param_tokens = param_tokens or {}
        self.param_use = dict(param_use) if param_use else {}
        self.param_tainted = set(param_tainted) if param_tainted \
            else set()
        # return 型の収集先 (関数文脈のみ。分岐と共有する)。
        self.collect_returns = collect_returns
        # 値コピー等式 (round7): スロットキー (env, 名前, 束縛
        # トークン) 同士の対称リンク。コピー元・先のどちらかが
        # 再代入・再宣言されれば epoch が切れてリンクは消える。
        # param_origin はコピー値が仮引数由来であることの記録で、
        # 仮引数自体が上書きされてもコピー先の使用型から
        # シグネチャ推論できるようにする。
        self.alias = {k: set(v) for k, v in alias.items()} \
            if alias else {}
        self.param_origin = {k: set(v)
                             for k, v in param_origin.items()} \
            if param_origin else {}
        # 本体で一度でも型等式で結ばれた仮引数名グループ
        # (round8)。後で epoch が切れてもシグネチャ制約として
        # 残るため、リンク時点に記録する。
        self.param_eq_seen = set(param_eq_seen) if param_eq_seen \
            else set()
        # 遅延算術制約 (round9): [id, vars tuple, possibilities
        # list[tuple]]。乗除剰余の型可能性集合を保持し、スロット
        # 型が確定するたびに剪定する。epoch 切断で落とす。
        self.constraints = [[c[0], tuple(c[1]),
                             [tuple(p) for p in c[2]]]
                            for c in constraints] if constraints \
            else []
        self._next_constraint_id = \
            max((c[0] for c in self.constraints), default=-1) + 1
        self._evaluating_constraints = False
        # compiler22: 制約評価の不変スキップ用。入力 (変数・
        # 可能性列・現在束縛か・スロット型・由来版数) が前回
        # 評価時と同一の制約は再処理しても結果が変わらない
        # (剪定済み可能性・一意型の絞込・仮引数等式記録は
        # いずれも冪等) ため飛ばす。分岐では空から始める。
        self._constraint_eval_cache = {}
        self._origin_version = 0
        # 種付け制約中の式結果一時変数と新規一時変数が衝突しない
        # よう採番を進める (round10 prep 制約の文脈跨ぎ伝播)。
        seeded_expr = [k[1] for c in self.constraints
                       for k in c[1] if k[0] == 'expr']
        if seeded_expr:
            self._next_expr_id = max(self._next_expr_id,
                                     max(seeded_expr) + 1)
            for expr_id in seeded_expr:
                self.expr_types.setdefault(expr_id, None)

    def branch(self):
        other = _AstCtx(kind=self.kind, what=self.what,
                        functions=self.functions,
                        fn_returns=self.fn_returns, cvt_len=self.cvt_len,
                        globals_declared=self.globals,
                        global_tapes=self.global_tapes,
                        declared=self.declared, tapes=self.tapes,
                        types=self.types, tape_types=self.tape_types,
                        global_types=dict(self.global_types),
                        global_tape_types=dict(self.global_tape_types),
                        fn_param_types=self.fn_param_types,
                        fn_return_types=self.fn_return_types,
                        return_type=self.return_type,
                        binding=self.binding,
                        tape_binding=self.tape_binding,
                        param_tokens=self.param_tokens,
                        param_use=self.param_use,
                        param_tainted=self.param_tainted,
                        collect_returns=self.collect_returns,
                        alias=self.alias,
                        param_origin=self.param_origin,
                        fn_param_eq=self.fn_param_eq,
                        fn_return_rel=self.fn_return_rel,
                        param_eq_seen=self.param_eq_seen,
                        constraints=self.constraints,
                        fn_return_global=self.fn_return_global,
                        fn_param_global=self.fn_param_global,
                        fn_global_eq=self.fn_global_eq,
                        fn_sig_constraints=self.fn_sig_constraints,
                        fn_writes=self.fn_writes,
                        expr_types=self.expr_types,
                        ann_global_types=self.ann_global_types,
                        ann_global_tape_types=
                        self.ann_global_tape_types,
                        epoch=self._epoch,
                        expr_cache=self._expr_cache,
                        next_expr_id=self._next_expr_id)
        other._next_constraint_id = max(other._next_constraint_id,
                                        self._next_constraint_id)
        return other

    def merge_branch(self, other, what):
        """分岐内で確定した型を分岐外へ合流させる (round6)。

        分岐前に存在した同一束縛スロットへの確定だけを運ぶ。
        分岐内 decl の影束縛 (トークン不一致) や分岐内で生まれた
        スロットは運ばない。合流先で既に別の型が確定していれば
        分岐を跨いだ不一致として TH104。仮引数の代入汚染も
        合流させる (分岐後の使用は呼出側の値とは限らない)。"""
        envs = {'local': (self.types, self.binding),
                'global': (self.global_types, None),
                'tape': (self.tape_types, self.tape_binding),
                'gtape': (self.global_tape_types, None),
                'expr': (self.expr_types, None)}
        for (env, name), (ty, token) in other.refined.items():
            table, bindings = envs[env]
            if bindings is not None:
                if bindings.get(name) is not token:
                    continue
            elif env == 'global' and name not in self.globals \
                    and self.kind != 'prep':
                continue
            elif env == 'gtape' and name not in self.global_tapes:
                continue
            cur = table.get(name)
            if cur is not None and cur != ty:
                _bad(f"{what} 分岐内で確定した型 {ty} が分岐外の"
                     f"確定型 {cur} と一致しない ({name!r})",
                     code='TH104')
            if cur is None:
                table[name] = ty
                self.refined[(env, name)] = (ty, token)
        for name, ty in other.param_use.items():
            cur = self.param_use.get(name)
            if cur is not None and cur != ty:
                _bad(f"{what} 仮引数 {name!r} の使用型が分岐を跨いで"
                     f"一致しない ({cur} と {ty})", code='TH104')
            self.param_use[name] = ty
        self.param_tainted |= other.param_tainted
        _bump_origin(self)
        # 分岐内で生まれたコピー等式・仮引数由来も、両端が分岐前
        # から存在した同一束縛スロットの場合だけ外へ合流させる
        # (分岐内影束縛はトークン不一致で合流しない。round7)。
        for key, neighbors in other.alias.items():
            if not _key_current(self, key):
                continue
            for nb in neighbors:
                if _key_current(self, nb):
                    self.alias.setdefault(key, set()).add(nb)
                    self.alias.setdefault(nb, set()).add(key)
        for key, params in other.param_origin.items():
            if _key_current(self, key):
                self.param_origin.setdefault(key, set()).update(params)
        # 分岐内で成立した仮引数等式もシグネチャ制約として残る。
        self.param_eq_seen |= other.param_eq_seen
        # 分岐内で生まれた遅延算術制約も、変数が全て分岐前から
        # 存在した同一束縛の場合だけ外へ合流させる (round9)。
        have = {c[0] for c in self.constraints}
        for c in other.constraints:
            if c[0] not in have and all(_key_current(self, k)
                                        for k in c[1]):
                self.constraints.append(
                    [c[0], c[1], [tuple(p) for p in c[2]]])
        self._next_constraint_id = max(self._next_constraint_id,
                                       other._next_constraint_id)
        self._next_expr_id = max(self._next_expr_id,
                                 other._next_expr_id)
        # 分岐内の再代入等でスロット epoch が変わり得るため、
        # 分岐前の式結果キャッシュは合流後に再利用しない。
        _bump_epoch(self)
        _evaluate_constraints(self, what)

    def var_type(self, name):
        if name in self.types:
            return self.types[name]
        return self.global_types.get(name)

    def tape_type(self, name):
        if name in self.tape_types:
            return self.tape_types[name]
        return self.global_tape_types.get(name)

    def check_var_name(self, name, what):
        _check_name(name, what)
        if name in self.functions:
            _bad(f"{what} {name!r} は関数名であり変数として使えない")
        if name in self.tapes or name in self.global_tapes:
            _bad(f"{what} {name!r} は tape 名であり変数として使えない")

    def check_declared(self, name, what):
        self.check_var_name(name, what)
        if name not in self.declared and name not in self.globals:
            _bad(f"{what} {name!r} は未宣言である "
                 "(decl が先に必要)")


def _refine_slot(ctx: _AstCtx, key, ty, what, code='TH104',
                 by_use=True, _visited=None):
    """確定文脈で使われたスロットの型を絞り込む (round6/7)。

    型不明スロットは ty で型付けし、以後の不一致を診断する。
    既に別の型が確定していれば code で診断する。使用による
    絞り込み (by_use) は値コピー等式の相手スロットへも伝播し
    (コピー値の型が確定するため)、仮引数由来のコピー先の使用は
    シグネチャ推論へ記録する。再代入による型付けは by_use=False
    で呼ばれ伝播しない (新しい値の型はコピー元の型ではない)。
    仮引数束縛自体への使用 (代入汚染前) も推論へ記録する。"""
    if ty is None:
        return
    env, name, token = key
    table = {'local': ctx.types, 'global': ctx.global_types,
             'tape': ctx.tape_types,
             'gtape': ctx.global_tape_types,
             'expr': ctx.expr_types}[env]
    cur = table.get(name)
    if cur is not None and cur != ty:
        _bad(f"{what} の型 {cur} が期待型 {ty} と一致しない",
             code=code)
    if cur is None:
        table[name] = ty
        ctx.refined[(env, name)] = (ty, token)
    if not by_use:
        return
    if env == 'local' and token is not None \
            and ctx.param_tokens.get(name) is token \
            and name not in ctx.param_tainted:
        prev = ctx.param_use.get(name)
        if prev is not None and prev != ty:
            _bad(f"{what} 仮引数 {name!r} の使用型が一致しない "
                 f"({prev} と {ty})", code='TH104')
        ctx.param_use[name] = ty
    for pname in ctx.param_origin.get(key, ()):
        prev = ctx.param_use.get(pname)
        if prev is not None and prev != ty:
            _bad(f"{what} 仮引数 {pname!r} の使用型が一致しない "
                 f"({prev} と {ty})", code='TH104')
        ctx.param_use[pname] = ty
    visited = set(_visited) if _visited else set()
    visited.add(key)
    for nb in list(ctx.alias.get(key, ())):
        if nb not in visited and _key_current(ctx, nb):
            _refine_slot(ctx, nb, ty, what, code=code,
                         _visited=visited)
    # 確定した型で遅延算術制約を剪定する (round9)。制約評価中の
    # 再入は外側の反復が拾う。
    if _visited is None:
        _evaluate_constraints(ctx, what)


def _refine_var(ctx: _AstCtx, name, ty, what, code='TH104',
                by_use=True):
    _refine_slot(ctx, _var_key(ctx, name), ty, what, code=code,
                 by_use=by_use)


def _refine_tape(ctx: _AstCtx, name, ty, what, code='TH104',
                 by_use=True):
    """確定文脈で使われた tape 要素型を絞り込む (round6)。"""
    _refine_slot(ctx, _tape_key(ctx, name), ty, what, code=code,
                 by_use=by_use)


def _arith_result(op, lt, rt):
    """乗除剰余の結果型。不認可の組合せは None (診断しない版)。"""
    if op == '*':
        if lt == 'int' and rt == 'int':
            return 'int'
        if lt in _UNIT_TYPES and rt == 'int':
            return lt
        if lt == 'int' and rt in _UNIT_TYPES:
            return rt
        return None
    if op == '/':
        if lt == 'int' and rt == 'int':
            return 'int'
        if lt in _UNIT_TYPES and rt == lt:
            return 'int'
        if lt in _UNIT_TYPES and rt == 'int':
            return lt
        return None
    # '%'
    if lt == 'int' and rt == 'int':
        return 'int'
    if lt in _UNIT_TYPES and rt in (lt, 'int'):
        return lt
    return None


def _evaluate_constraints(ctx: _AstCtx, what):
    """遅延算術制約を現在のスロット型で剪定し、一意に定まる
    スロット型を絞り込む (round9)。

    可能性が尽きれば TH104。制約の全可能性で型が一致する
    仮引数ラベル同士はシグネチャ制約として記録する
    (例: x=p/q かつ x が int 文脈では p と q の型が一致する)。"""
    if ctx._evaluating_constraints or not ctx.constraints:
        return
    ctx._evaluating_constraints = True
    try:
        cache = getattr(ctx, '_constraint_eval_cache', None)
        if cache is None:
            cache = ctx._constraint_eval_cache = {}
        while True:
            changed = False
            kept = []
            for cid, vars_, poss in ctx.constraints:
                if not all(_key_current(ctx, k) for k in vars_):
                    cache.pop(cid, None)
                    continue        # stale な束縛は落とす
                slot_tys = tuple(_slot_type(ctx, k) for k in vars_)
                # compiler22: 入力が前回評価時と同一なら再処理
                # は冪等 (剪定・一意型絞込・等式記録とも結果
                # 不変) なので飛ばす。可能性列は同一オブジェクト
                # かで見る (列は置換のみで in-place 変更しない)。
                seen = cache.get(cid)
                if seen is not None and seen[0] is vars_ \
                        and seen[1] is poss \
                        and seen[2] == slot_tys \
                        and seen[3] == getattr(
                            ctx, '_origin_version', 0):
                    kept.append([cid, vars_, poss])
                    continue
                known = [(i, ty) for i, ty in enumerate(slot_tys)
                         if ty is not None]
                if known:
                    poss = [p for p in poss
                            if all(p[i] == ty for i, ty in known)]
                if not poss:
                    _bad(f"{what} 乗除剰余の型可能性が尽きた "
                         f"({[k[1] if k[0] != 'expr' else '式結果' for k in vars_]})",
                         code='TH104')
                kept.append([cid, vars_, poss])
                # compiler20: 列単位で処理する (変数対ごとの
                # 全可能性走査は端点数の多い射影制約で
                # 変数数^2×可能性数になるため)。列が完全一致
                # する変数対だけが全可能性で型一致する。
                # compiler22: 同一列はまとめて判定し、由来
                # ラベルは同列変数が2つ以上ある列についてだけ
                # 集める (単独列は等式対を作らないため)。
                columns = list(zip(*poss)) if vars_ else []
                by_column: dict = {}
                for i, column in enumerate(columns):
                    by_column.setdefault(column, []).append(i)
                unique_ty = {}
                for column in by_column:
                    types = set(column)
                    unique_ty[column] = next(iter(types)) \
                        if len(types) == 1 else None
                for i, key in enumerate(vars_):
                    ty = unique_ty[columns[i]]
                    if ty is not None and slot_tys[i] is None:
                        _refine_slot(ctx, key, ty, what)
                        changed = True
                labels: dict = {}
                for column, group in by_column.items():
                    if len(group) < 2:
                        continue
                    for i in group:
                        lab = _origin_labels(ctx, vars_[i])
                        if lab:
                            labels[i] = lab
                    idx = [i for i in group if i in labels]
                    for x in range(len(idx)):
                        for y in range(x + 1, len(idx)):
                            for a in labels[idx[x]]:
                                for b in labels[idx[y]]:
                                    if a != b:
                                        ctx.param_eq_seen.add(
                                            frozenset((a, b)))
                cache[cid] = (vars_, poss, slot_tys,
                              getattr(ctx, '_origin_version', 0))
            ctx.constraints = kept
            if not changed:
                break
    finally:
        ctx._evaluating_constraints = False


def _add_arith_constraint(ctx: _AstCtx, op, left_node, right_node,
                          what, dest_keys=(), fixed_result=None,
                          code='TH104', left_keys=None,
                          right_keys=None, left_known=False,
                          right_known=False):
    """乗除剰余の型可能性集合を遅延制約として登録する (round9)。

    変数はオペランドの型保存由来スロットと dest スロット。
    オペランド式自体の確定型 (リテラル注釈・cast 等) と確定
    文脈の結果型は可能性の絞り込みに使う。可能性が最初から
    無ければ code で診断する (bool 文脈の算術結果等)。"""
    if left_keys is None:
        left_keys = _expr_result_keys(ctx, left_node, what)
    if right_keys is None:
        right_keys = _expr_result_keys(ctx, right_node, what)
    left_keys = [k for k in dict.fromkeys(left_keys)
                 if _key_current(ctx, k)]
    right_keys = [k for k in dict.fromkeys(right_keys)
                  if _key_current(ctx, k)]
    dest_keys = [k for k in dict.fromkeys(dest_keys)
                 if _key_current(ctx, k)]
    if left_known is False:
        left_known = _anchor_type(ctx, left_node) \
            if left_node is not None else None
    if right_known is False:
        right_known = _anchor_type(ctx, right_node) \
            if right_node is not None else None
    vars_ = tuple(dict.fromkeys(left_keys + right_keys + dest_keys))
    poss = []
    for lt in ('int', 'funits', 'px', 'frames'):
        if left_known is not None and lt != left_known:
            continue
        for rt in ('int', 'funits', 'px', 'frames'):
            if right_known is not None and rt != right_known:
                continue
            result = _arith_result(op, lt, rt)
            if result is None:
                continue
            if fixed_result is not None and result != fixed_result:
                continue
            assign = {}
            ok = True
            for keys, ty in ((left_keys, lt), (right_keys, rt),
                             (dest_keys, result)):
                for k in keys:
                    if assign.setdefault(k, ty) != ty:
                        ok = False
            if ok:
                poss.append(tuple(assign[k] for k in vars_))
    poss = list(dict.fromkeys(poss))
    if not poss:
        _bad(f"{what} 乗除剰余の型組合せが認可されていない",
             code=code)
    _add_general_constraint(ctx, vars_, poss, what, code=code)


def _add_general_constraint(ctx: _AstCtx, vars_, poss, what,
                            code='TH104'):
    """型可能性集合の遅延制約を登録する (round9/10)。

    vars_ はスロットキーまたは式結果一時変数キー、poss は
    vars_ と同順の型タプル列。可能性が無ければ code で診断し、
    変数が無ければ何もしない (存在量化された端点のみの場合)。"""
    vars_ = tuple(dict.fromkeys(
        k for k in vars_ if _key_current(ctx, k)))
    poss = list(dict.fromkeys(tuple(p) for p in poss))
    if not poss:
        _bad(f"{what} 型可能性が尽きた", code=code)
    if not vars_:
        return
    # 同一変数・同一可能性集合の重複登録は避ける (入れ子式の
    # 検証・dest 結び付け・文脈絞込で同じ制約が繰り返し現れる)。
    poss_set = None
    for _cid, cvars, cposs in ctx.constraints:
        if cvars != vars_:
            continue
        if poss_set is None:
            poss_set = frozenset(poss)
        if frozenset(cposs) == poss_set:
            _evaluate_constraints(ctx, what)
            return
    ctx.constraints.append(
        [ctx._next_constraint_id, vars_, poss])
    ctx._next_constraint_id += 1
    _evaluate_constraints(ctx, what)


_HCALL_ARITH = {'signed_tdiv': '/', 'tdiv_pos': '/',
                'signed_mod': '%'}


def _arith_spec(ctx: _AstCtx, node, what="式"):
    """式が乗除剰余なら (op, 左ノード, 右ノード, 左キー, 右キー)。

    dest の epoch 切断前にオペランドキーを捕捉するために使う
    (再宣言では右辺の旧束縛と dest の新束縛が別スロット)。
    オペランドが入れ子の型保存でない式・選言シグネチャ呼出の
    場合は、その結果一時変数キーを含む (round10)。"""
    if not isinstance(node, tuple) or not node:
        return None
    if node[0] == 'bin' and len(node) == 4 \
            and node[1] in ('*', '/', '%'):
        return (node[1], node[2], node[3],
                _expr_result_keys(ctx, node[2], what),
                _expr_result_keys(ctx, node[3], what),
                _anchor_type(ctx, node[2]),
                _anchor_type(ctx, node[3]))
    if node[0] == 'hcall' and len(node) == 3 \
            and node[1] in _HCALL_ARITH \
            and isinstance(node[2], list) and len(node[2]) == 2:
        return (_HCALL_ARITH[node[1]], node[2][0], node[2][1],
                _expr_result_keys(ctx, node[2][0], what),
                _expr_result_keys(ctx, node[2][1], what),
                _anchor_type(ctx, node[2][0]),
                _anchor_type(ctx, node[2][1]))
    return None


def _new_expr_key(ctx: _AstCtx):
    key = ('expr', ctx._next_expr_id, None)
    ctx.expr_types[ctx._next_expr_id] = None
    ctx._next_expr_id += 1
    return key


def _is_union_poss(poss) -> bool:
    """代替和集合形式の選言制約か (compiler17)。

    最終値選言は代替 part の和集合であり、端点全体への
    展開 (使われない端点の自由展開) は互いに素な枝が多い
    形で可能性数が爆発する。射影上限を超える横断集合が
    要る場合は、展開せず代替 part 列のまま
    ``('union', 最終値端点, 代替 part 列)`` として保持する。
    各代替 part はその代替の可能性集合の上位集合であり、
    和集合も最終値関係の上位集合であるため、誤拒否しない
    方向の近似のままである。消費側 (呼出側適用・シグネチャ
    代入・prep_call 注釈剪定) は代替ごとに処理し、全体を
    展開しない。"""
    return isinstance(poss, tuple) and len(poss) == 3 \
        and poss[0] == 'union'


def _union_constraint_projected(endpoints, poss, var_endpoints,
                                known, cap=16384):
    """和集合形式制約を呼出側変数へ射影した可能性列。

    戻り値は (保持する変数位置列, 可能性列)。確定型による
    剪定は代替 part に現れる端点と最終値端点についてだけ
    行う (代替に現れない端点はその代替では自由であり、
    確定型で代替を落とさない)。保持変数が多く自由展開が
    上限を超える場合は、最終値・呼出前大域以外の変数を
    落として弱める (射影は上位集合への弱化であり、確定型
    による剪定自体は落とした変数についても効く)。"""
    _tag, dst_ep, parts = poss
    ep_index = {ep: i for i, ep in enumerate(endpoints)}
    dst_i = ep_index[dst_ep]
    # 代替ごとに確定型と両立する行を残す。
    alt_rows = []
    for alt_eps, alt_poss in parts:
        alt_idx = [ep_index[ep] for ep in alt_eps]
        rows = []
        for row in alt_poss:
            if dst_i in known and row[-1] != known[dst_i]:
                continue
            if any(ei in known and row[j] != known[ei]
                   for j, ei in enumerate(alt_idx)):
                continue
            values = {ei: row[j]
                      for j, ei in enumerate(alt_idx)}
            values[dst_i] = row[-1]
            rows.append(values)
        alt_rows.append(rows)
    if not any(alt_rows):
        return list(range(len(var_endpoints))), []

    # compiler20: 代替ごとの被覆端点集合は保持端点の削減で
    # 変わらないため先に求める (見積りは削減のたびに走る)。
    alt_covered = [set(rows[0]) if rows else set()
                   for rows in alt_rows]

    def estimate(kept_eps):
        total = 0
        for rows, covered in zip(alt_rows, alt_covered):
            if not rows:
                continue
            free = len(kept_eps) - len(kept_eps & covered)
            total += len(rows) * 5 ** free
            if total > cap:
                return total
        return total

    kept_pos = list(range(len(var_endpoints)))
    while True:
        kept_eps = {var_endpoints[i] for i in kept_pos}
        if estimate(kept_eps) <= cap:
            break
        droppable = [i for i in kept_pos
                     if endpoints[var_endpoints[i]][0]
                     not in ('return', 'preglobal')
                     and var_endpoints[i] != dst_i]
        if not droppable:
            # 最終値・呼出前大域だけなら行数は高々25件で
            # 見積り超過は重複分だけであるためそのまま進む。
            break
        kept_pos.remove(droppable[-1])
    from itertools import product
    projected: set = set()
    kept_var_eps = [var_endpoints[i] for i in kept_pos]
    for rows in alt_rows:
        for values in rows:
            # 保持位置ごとに、代替行で定まる型か全型かを
            # 選択肢として直積を取る (従来の自由展開と同値)。
            choices = [(values[ei],) if ei in values
                       else _ALL_TYPES for ei in kept_var_eps]
            projected.update(product(*choices))
    return kept_pos, sorted(projected)


def _apply_sig_constraints(ctx: _AstCtx, name, args, arg_tys,
                           return_key, what, pre_snapshots=None):
    """選言シグネチャ制約を呼出側へ適用する (round10)。

    端点は仮引数・戻り値・大域スロット・呼出前大域スロット
    (compiler10: 片枝・ループ内等の条件付き書込みで最終値が
    呼出前値か書込み値かの選言になる場合)。実引数の背後
    スロット (入れ子式なら結果一時変数)・戻り値一時変数・
    大域スロット・呼出前スナップショット一時変数を変数とし、
    確定型で可能性を剪定する。変数の無い端点は存在量化する
    (結果破棄時の戻り値等)。呼出前スナップショットが無い
    適用 (結果一時変数経由の再適用) では呼出前値との関係を
    主張できないため、その制約は適用しない (主適用は
    _validate_call_args が呼出前状態で捕捉して行う)。"""
    if pre_snapshots is None:
        cache = getattr(ctx, '_pre_snapshots_by_args', None)
        if cache is not None and isinstance(args, list):
            hit = cache.get(id(args))
            if hit is not None and hit[0] is args:
                pre_snapshots = hit[1]
    for endpoints, poss in ctx.fn_sig_constraints.get(name) or ():
        if any(ep[0] == 'preglobal'
               and (pre_snapshots is None
                    or ep[1] not in pre_snapshots)
               for ep in endpoints):
            continue
        var_endpoints = []
        vars_ = []
        known = {}
        for ei, endpoint in enumerate(endpoints):
            if endpoint[0] == 'param':
                i = endpoint[1]
                if i >= len(args):
                    continue
                keys = _expr_result_keys(ctx, args[i], what)
                ty = arg_tys[i] if arg_tys is not None \
                    and i < len(arg_tys) else None
                if ty is None:
                    ty = _anchor_type(ctx, args[i])
            elif endpoint[0] == 'return':
                keys = {return_key} if return_key is not None \
                    else set()
                ty = ctx.fn_return_types.get(name)
            elif endpoint[0] == 'preglobal':
                snap = pre_snapshots[endpoint[1]]
                keys = {snap}
                ty = _slot_type(ctx, snap)
            else:                       # global
                gkey = endpoint[1]
                keys = {gkey} if _key_current(ctx, gkey) else set()
                ty = _slot_type(ctx, gkey)
            if ty is not None:
                known[ei] = ty
            for key in keys:
                if _key_current(ctx, key) and key not in vars_:
                    vars_.append(key)
                    var_endpoints.append(ei)
        if _is_union_poss(poss):
            kept_pos, projected = _union_constraint_projected(
                endpoints, poss, var_endpoints, known)
            vars_ = [vars_[i] for i in kept_pos]
        else:
            projected = []
            for poss_tuple in poss:
                if any(poss_tuple[ei] != ty
                       for ei, ty in known.items()):
                    continue
                projected.append(tuple(poss_tuple[ei]
                                       for ei in var_endpoints))
        if not projected:
            _bad(f"{what} 関数 {name!r} の型可能性が尽きた",
                 code='TH104')
        _add_general_constraint(ctx, vars_, projected, what)


def _expr_result_keys(ctx: _AstCtx, node, what="式"):
    """式結果の型と一致するキー集合 (round10)。

    型保存式は背後スロットキーそのもの。型保存でない乗除剰余と
    選言シグネチャを持つ呼出は、結果一時変数を作って制約で
    結び、そのキーを返す。加減算・単項マイナス・結果と同型の
    hcall 引数は内側の結果キーを引き継ぐ。同一ノード・同一
    epoch の再出現はキャッシュした一時変数を再利用する
    (epoch が変われば作り直す)。"""
    if not isinstance(node, tuple) or not node:
        return set()
    src = _type_source_keys(ctx, node)
    kind = node[0]
    if kind == 'un' and len(node) == 3 and node[1] == '-':
        return src | _expr_result_keys(ctx, node[2], what)
    if kind == 'bin' and len(node) == 4 and node[1] in ('+', '-'):
        return src | _expr_result_keys(ctx, node[2], what) \
            | _expr_result_keys(ctx, node[3], what)
    if kind == 'hcall' and len(node) == 3 \
            and isinstance(node[2], list):
        if node[1] in ('mod_mul_div', 'signed_mod') and node[2]:
            return src | _expr_result_keys(ctx, node[2][0], what)
        if node[1] == 'lerp32' and len(node[2]) >= 2:
            return src | _expr_result_keys(ctx, node[2][0], what) \
                | _expr_result_keys(ctx, node[2][1], what)
    if kind == 'call' and len(node) == 3 \
            and isinstance(node[2], list):
        # 戻り型と一致する仮引数に対応する実引数が入れ子式なら、
        # その結果一時変数も戻り値型と一致する (round10)。
        for i in ctx.fn_return_rel.get(node[1]) or ():
            if i < len(node[2]):
                src |= _expr_result_keys(ctx, node[2][i], what)
    spec = _arith_spec(ctx, node, what)
    is_call = kind == 'call' and len(node) == 3 \
        and isinstance(node[2], list) \
        and ctx.fn_sig_constraints.get(node[1])
    if spec is None and not is_call:
        return src
    if src and spec is not None:
        # int アンカーとの乗除算・剰余左辺等、結果型が背後
        # スロット型と一致する場合は一時変数は要らない。
        return src
    cache_key = id(node)
    cached = ctx._expr_cache.get(cache_key)
    if cached is not None and cached[0] is node \
            and cached[1] == ctx._epoch:
        return src | {cached[2]}
    tmp = _new_expr_key(ctx)
    ctx._expr_cache[cache_key] = (node, ctx._epoch, tmp)
    if spec is not None:
        op, left, right, lk, rk, lknown, rknown = spec
        _add_arith_constraint(ctx, op, left, right, what,
                              dest_keys={tmp}, left_keys=lk,
                              right_keys=rk, left_known=lknown,
                              right_known=rknown)
    else:
        _apply_sig_constraints(
            ctx, node[1], node[2],
            [_anchor_type(ctx, arg) for arg in node[2]], tmp, what)
    return src | {tmp}


def _dest_arith_constraint(ctx: _AstCtx, spec, dest_key, what):
    if spec is not None:
        op, left, right, lk, rk, lknown, rknown = spec
        _add_arith_constraint(ctx, op, left, right, what,
                              dest_keys={dest_key},
                              left_keys=lk, right_keys=rk,
                              left_known=lknown, right_known=rknown)


def _refine_expr(ctx: _AstCtx, node, ty, what, code='TH104'):
    """期待型 ty の文脈にある型保存式の背後スロット型を絞り込む。

    round7 までは変数/tape 読出し/その単項マイナスのみだったが、
    round8 で _type_source_keys の型保存式全般 (y+0、剰余左辺、
    戻り型が引数と一致する呼出等) へ広げた。round9 で型保存で
    ない乗除剰余は結果型固定の遅延制約として登録し、算術結果
    の bool 文脈は確定違反として診断する。round10 で入れ子式・
    選言シグネチャ呼出の結果一時変数も絞り込む。"""
    if ty is None:
        return
    spec = _arith_spec(ctx, node, what)
    if spec is not None:
        op, left, right, lk, rk, lknown, rknown = spec
        _add_arith_constraint(ctx, op, left, right, what,
                              fixed_result=ty, code=code,
                              left_keys=lk, right_keys=rk,
                              left_known=lknown, right_known=rknown)
        return
    if ty == 'bool' and isinstance(node, tuple) and node and (
            (node[0] == 'bin' and len(node) == 4
             and node[1] in ('+', '-'))
            or (node[0] == 'un' and len(node) == 3
                and node[1] == '-')
            or (node[0] == 'hcall' and node[1] in
                ('mod_mul_div', 'lerp32'))):
        _bad(f"{what} 算術式の結果は bool ではない", code=code)
    for key in _expr_result_keys(ctx, node, what):
        if _key_current(ctx, key):
            _refine_slot(ctx, key, ty, what, code=code)


def _expect_expr(ctx: _AstCtx, node, actual, expected, what,
                 code='TH104'):
    """_expect_type に加え、期待型が確定していれば背後の
    スロット型も絞り込む (round6)。"""
    _expect_type(actual, expected, what, code=code)
    _refine_expr(ctx, node, expected, what, code=code)


def _bin_constraints(op, lt, rt):
    """二項演算で相手の確定型から一意に定まるオペランド必須型。

    (左必須型|None, 右必須型|None) を返す。必須型が定まらない
    組合せ (単位×int の int 側など) は None のまま素通りさせる。
    確定同士の違反は _bin_type が診断済みの前提。"""
    if op in _COMPARE_OPS or op in ('+', '-'):
        return rt, lt
    if op in ('&', '|', '^', '<<', '>>'):
        return 'int', 'int'
    if op == '*':
        return ('int' if rt in _UNIT_TYPES else None,
                'int' if lt in _UNIT_TYPES else None)
    # '/' '%': 単位÷単位=int、単位÷int=単位、int÷int=int 等。
    # 右が単位なら左は同単位、左が int なら右は int に限る。
    return (rt if rt in _UNIT_TYPES else None,
            'int' if lt == 'int' else None)


def _constrain_bin(ctx: _AstCtx, op, left, lt, right, rt, what):
    """二項演算のオペランド背後スロットを必須型で絞り込む。"""
    need_l, need_r = _bin_constraints(op, lt, rt)
    _refine_expr(ctx, left, need_l, what)
    _refine_expr(ctx, right, need_r, what)


def _validate_call_args(name, args, ctx: _AstCtx, what):
    """呼出引数の形・個数と、注釈仮引数型との整合を検証する。"""
    if not isinstance(args, list):
        _bad(f"{what} call 引数 {args!r} はリストでなければならない")
    if len(args) != len(ctx.functions[name]):
        _bad(f"{what} 関数 {name!r} の引数数が合わない "
             f"({len(args)} != {len(ctx.functions[name])})")
    param_types = ctx.fn_param_types.get(name) or ()
    arg_tys = []
    for i, arg in enumerate(args):
        arg_ty = _validate_expr(arg, ctx, what)
        arg_tys.append(arg_ty)
        if i < len(param_types):
            _expect_expr(ctx, arg, arg_ty, param_types[i],
                         f"{what} 関数 {name!r} 第{i + 1}引数")
    # 関係シグネチャ (round8): 本体で型が等しくなる仮引数同士・
    # 戻り型と一致する仮引数同士は、実引数の背後スロット同士も
    # 型等式で結ぶ。実引数自体の確定型 (リテラル等) が食い違えば
    # TH104、単一に確定すれば相手引数の背後スロットも絞り込む。
    # 戻り型が確定していれば、その仮引数に対応する実引数も
    # 戻り型で絞り込む (本体推論と同値の伝播)。
    def apply_group(group):
        keys = set()
        known = set()
        for i in group:
            if i < len(args):
                keys |= _expr_result_keys(ctx, args[i], what)
                if arg_tys[i] is not None:
                    known.add(arg_tys[i])
        if len(known) > 1:
            _bad(f"{what} 関数 {name!r} の型が等しくなければならない"
                 f"引数同士の型が一致しない ({sorted(known)})",
                 code='TH104')
        _link_sources(ctx, keys)
        if known:
            only = next(iter(known))
            for i in group:
                if i < len(args):
                    _refine_expr(ctx, args[i], only,
                                 f"{what} 関数 {name!r} 引数等式")

    # compiler10: 条件付き大域書込みの選言制約は呼出前値を
    # 端点に持つため、epoch 切断の前に呼出前スナップショット
    # 一時変数を捕捉する。スナップショットは呼出前の等式成分
    # (コピー先局所等) と仮引数由来・確定型を引き継ぐが、
    # 大域スロット自体の型は固定しない (呼出で大域値の型が
    # 変わる形を誤って弾かないため)。呼出前大域を含む遅延
    # 制約もスナップショットへ移して epoch 切断で失わない。
    pre_snapshots: dict = {}
    snapshot_components: dict = {}

    def snapshot(gkey):
        if gkey in pre_snapshots:
            return pre_snapshots[gkey]
        tmp = _new_expr_key(ctx)
        pre_snapshots[gkey] = tmp
        component = {gkey}
        stack = [gkey]
        while stack:
            cur = stack.pop()
            for nb in ctx.alias.get(cur, ()):
                if nb not in component and _key_current(ctx, nb):
                    component.add(nb)
                    stack.append(nb)
        snapshot_components[gkey] = component
        origins: set = set()
        for key in component:
            origins |= _origin_labels(ctx, key)
            if key[0] == 'global':
                ty = ctx.ann_global_types.get(key[1])
                if ty is None and ('global', key[1]) in ctx.refined:
                    ty = _slot_type(ctx, key)
            elif key[0] == 'gtape':
                ty = ctx.ann_global_tape_types.get(key[1])
                if ty is None and ('gtape', key[1]) in ctx.refined:
                    ty = _slot_type(ctx, key)
            else:
                ty = _slot_type(ctx, key)
            if ty is not None and ctx.expr_types.get(tmp[1]) is None:
                ctx.expr_types[tmp[1]] = ty
            if key[0] not in ('global', 'gtape'):
                ctx.alias.setdefault(tmp, set()).add(key)
                ctx.alias.setdefault(key, set()).add(tmp)
        if origins:
            ctx.param_origin[tmp] = set(origins)
            _bump_origin(ctx)
        return tmp

    for endpoints, _poss in ctx.fn_sig_constraints.get(name) or ():
        for ep in endpoints:
            if ep[0] == 'preglobal' and _key_current(ctx, ep[1]):
                snapshot(ep[1])
    if pre_snapshots:
        transferred = []
        for _cid, vars_, poss in ctx.constraints:
            if not any(k in pre_snapshots for k in vars_):
                continue
            new_vars = tuple(
                snapshot(k) if k[0] in ('global', 'gtape') else k
                for k in vars_)
            transferred.append([ctx._next_constraint_id, new_vars,
                                [tuple(p) for p in poss]])
            ctx._next_constraint_id += 1
        ctx.constraints.extend(transferred)
        cache = getattr(ctx, '_pre_snapshots_by_args', None)
        if cache is None:
            cache = ctx._pre_snapshots_by_args = {}
        if isinstance(args, list):
            cache[id(args)] = (args, dict(pre_snapshots))
    # 呼出先は大域を書き換え得るため、呼出前の大域端点等式・
    # 制約はここで epoch を切る (round7)。関係シグネチャの
    # 等式は呼出後の値についての等式なので、切断の後に張る
    # (round9: 従来は呼出後に一律切断していたため、大域を
    # 実引数とする等式も消えていた)。
    _break_global_alias(ctx)
    # 呼出で書かれない大域との呼出前等式は、呼出後もその大域
    # 値が呼出前値と一致するためスナップショットへ再接続する
    # (prep の大域コピー x=g 等)。書かれる大域とは再接続しない。
    callee_writes = ctx.fn_writes.get(name, set())
    if 'ALL' not in callee_writes:
        for gkey, tmp in pre_snapshots.items():
            for key in snapshot_components.get(gkey, ()):
                if key != gkey and key[0] in ('global', 'gtape') \
                        and key not in callee_writes \
                        and _key_current(ctx, key):
                    ctx.alias.setdefault(tmp, set()).add(key)
                    ctx.alias.setdefault(key, set()).add(tmp)
    for group in ctx.fn_param_eq.get(name) or ():
        apply_group(group)
    rel = ctx.fn_return_rel.get(name) or ()
    if rel:
        apply_group(rel)
    if rel or ctx.fn_return_global.get(name):
        _refine_expr(ctx, ('call', name, args),
                     ctx.fn_return_types.get(name),
                     f"{what} 関数 {name!r} 戻り値")
    # 大域関係シグネチャ (round9): 仮引数と大域スロット、大域
    # スロット同士の型等式を呼出側へ張る。
    for i, gkey in ctx.fn_param_global.get(name) or ():
        if i < len(args) and _key_current(ctx, gkey):
            _link_sources(ctx, _expr_result_keys(ctx, args[i], what)
                          | {gkey})
            if arg_tys[i] is not None:
                _refine_slot(ctx, gkey, arg_tys[i],
                             f"{what} 関数 {name!r} 大域関係")
            gty = _slot_type(ctx, gkey)
            if gty is not None:
                _refine_expr(ctx, args[i], gty,
                             f"{what} 関数 {name!r} 大域関係")
    for group in ctx.fn_global_eq.get(name) or ():
        _link_sources(ctx, set(group))
    # 選言シグネチャ (round10): 結果破棄時も仮引数・大域端点の
    # 可能性を検査する (戻り値端点は存在量化し、確定戻り型が
    # あればそれで剪定する)。結果を使う文脈では dest・文脈側が
    # 結果一時変数付きで再適用する。
    _apply_sig_constraints(ctx, name, args, arg_tys, None, what,
                           pre_snapshots=pre_snapshots)


# hcall 共有ヘルパの型規則 (round6)。ヘルパは仕様7.3 の型付き
# 演算の実装であり、名前から入出力型が確定するものはアンカーと
# して検査する。tz_* は tape ゼロ初期化のカーソル (Storage
# スロット索引) を受けて進めたカーソルを返すため int->int で
# 確定する (round7。ソース経路は hcall tz_* を出さず、内部の
# tape 初期化列だけが使うため、正当なカーソルは常に int)。
_HCALL_FIXED = {
    'cast_px': (('funits', 'int'), 'px'),
    'cast_funits': (('px', 'int'), 'funits'),
    'bitop': (('int', 'int', 'int'), 'int'),
    'shl5': (('int', 'int'), 'int'),
    'ashr_spec': (('int', 'int'), 'int'),
    'schrage': (('int',), 'int'),
}
_HCALL_FIXED.update({f'tz_{j}': (('int',), 'int') for j in range(12)})
_HCALL_BIN = {'signed_tdiv': '/', 'tdiv_pos': '/',
              'signed_mod': '%'}


def _hcall_type(name, args, arg_tys, ctx: _AstCtx, what):
    """hcall の引数型を検査し結果型を返す (不明なら None)。"""
    if name in _HCALL_FIXED:
        want, result_ty = _HCALL_FIXED[name]
        for i, (arg, arg_ty, want_ty) in enumerate(
                zip(args, arg_tys, want)):
            _expect_expr(ctx, arg, arg_ty, want_ty,
                         f"{what} hcall {name!r} 第{i + 1}引数")
        return result_ty
    if name in _HCALL_BIN:
        op = _HCALL_BIN[name]
        result_ty = _bin_type(op, arg_tys[0], arg_tys[1],
                              f"{what} hcall {name!r}")
        _constrain_bin(ctx, op, args[0], arg_tys[0],
                       args[1], arg_tys[1], what)
        return result_ty
    if name == 'mod_mul_div':
        # a*w/k の商。w/k は int、結果は a と同型 (bool は不可)。
        if arg_tys[0] == 'bool':
            _bad(f"{what} hcall 'mod_mul_div' 第1引数は bool で"
                 "あってはならない", code='TH104')
        for i in (1, 2):
            _expect_expr(ctx, args[i], arg_tys[i], 'int',
                         f"{what} hcall 'mod_mul_div' 第{i + 1}引数")
        return arg_tys[0]
    if name == 'lerp32':
        # D0/D1 は同型、r/k は int、結果は D と同型 (bool は不可)。
        if 'bool' in arg_tys[:2]:
            _bad(f"{what} hcall 'lerp32' の D0/D1 は bool で"
                 "あってはならない", code='TH104')
        _expect_type(arg_tys[0], arg_tys[1],
                     f"{what} hcall 'lerp32' D0/D1")
        _refine_expr(ctx, args[0], arg_tys[1], what)
        _refine_expr(ctx, args[1], arg_tys[0], what)
        _link_sources(ctx, _expr_result_keys(ctx, args[0], what)
                      | _expr_result_keys(ctx, args[1], what))
        for i in (2, 3):
            _expect_expr(ctx, args[i], arg_tys[i], 'int',
                         f"{what} hcall 'lerp32' 第{i + 1}引数")
        return arg_tys[0] if arg_tys[0] is not None else arg_tys[1]
    return None         # 未知ヘルパは呼出側で診断済み (到達しない)


def _validate_expr(e, ctx: _AstCtx, what):
    """式の形を検証し、確定する型 (不明なら None) を返す。"""
    if not isinstance(e, tuple) or not e or not isinstance(e[0], str):
        _bad(f"{what} 式 {e!r} の形式が不正")
    kind = e[0]
    if kind == 'lit':
        if len(e) not in (2, 3):
            _bad(f"{what} lit 式 {e!r} の形式が不正")
        _check_int32(e[1], f"{what} lit")
        if len(e) == 3:
            ty = _check_type_ann(e[2], f"{what} lit")
            if ty == 'bool' and e[1] not in (0, 1):
                _bad(f"{what} bool リテラル値 {e[1]} は 0/1 でなければ"
                     "ならない", code='TH104')
            return ty
        return None     # 注釈なし lit は型不明 (int と決め付けない)
    elif kind == 'var':
        if len(e) != 2:
            _bad(f"{what} var 式 {e!r} の形式が不正")
        ctx.check_declared(e[1], f"{what} var")
        return ctx.var_type(e[1])
    elif kind == 'un':
        if len(e) != 3 or e[1] not in ('-', '!'):
            _bad(f"{what} un 式 {e!r} の形式が不正 "
                 "(演算子は '-' または '!')")
        operand_ty = _validate_expr(e[2], ctx, what)
        if e[1] == '!':
            if operand_ty is not None and operand_ty != 'bool':
                _bad(f"{what} '!' は bool のみに適用できる "
                     f"({operand_ty})", code='TH024')
            _refine_expr(ctx, e[2], 'bool', what, code='TH024')
            return 'bool'
        if operand_ty == 'bool':
            _bad(f"{what} 単項 '-' は bool に適用できない",
                 code='TH024')
        return operand_ty
    elif kind == 'bin':
        if len(e) != 4 or e[1] not in _BIN_OPS:
            _bad(f"{what} bin 式 {e!r} の形式が不正")
        lt = _validate_expr(e[2], ctx, what)
        rt = _validate_expr(e[3], ctx, what)
        result_ty = _bin_type(e[1], lt, rt, f"{what} bin {e[1]!r}")
        _constrain_bin(ctx, e[1], e[2], lt, e[3], rt, what)
        if e[1] in ('+', '-') or e[1] in _COMPARE_OPS:
            # 加減算・比較は両辺の型が一致しなければならないため、
            # 背後スロット同士に型等式を張る (round8)。双方とも
            # 型不明でも、後の確定文脈使用が相手へ伝播する。
            # 入れ子式・呼出は結果一時変数で結ぶ (round10)。
            _link_sources(ctx, _expr_result_keys(ctx, e[2], what)
                          | _expr_result_keys(ctx, e[3], what))
        elif e[1] in ('*', '/', '%'):
            # 型保存でない乗除剰余はオペランド型の可能性集合を
            # 遅延制約として残す (round9)。結果スロット・確定
            # 文脈との結び付けは dest・文脈側で別途登録する。
            # オペランドが入れ子式なら結果一時変数で連鎖する
            # (round10)。
            _add_arith_constraint(ctx, e[1], e[2], e[3], what)
        return result_ty
    elif kind in ('and', 'or'):
        if len(e) != 3:
            _bad(f"{what} {kind} 式 {e!r} の形式が不正")
        for side in (e[1], e[2]):
            side_ty = _validate_expr(side, ctx, what)
            if side_ty is not None and side_ty != 'bool':
                _bad(f"{what} '{kind}' のオペランドは bool でなければ"
                     f"ならない ({side_ty})", code='TH104')
            _refine_expr(ctx, side, 'bool', what)
        return 'bool'
    elif kind == 'call':
        if len(e) != 3:
            _bad(f"{what} call 式 {e!r} の形式が不正")
        _check_name(e[1], f"{what} call 関数名")
        if e[1] not in ctx.functions:
            _bad(f"{what} 呼出先関数 {e[1]!r} が未定義")
        if ctx.fn_returns.get(e[1]) == 'void':
            _bad(f"{what} 戻り値のない関数 {e[1]!r} を値として使っている")
        # 大域 epoch 切断は _validate_call_args 内で関係等式を
        # 張る前に行う (round9)。
        _validate_call_args(e[1], e[2], ctx, what)
        return ctx.fn_return_types.get(e[1])
    elif kind == 'hcall':
        if len(e) != 3:
            _bad(f"{what} hcall 式 {e!r} の形式が不正")
        if e[1] not in _HCALL_ARITY:
            _bad(f"{what} hcall ヘルパ {e[1]!r} が未知")
        if not isinstance(e[2], list):
            _bad(f"{what} hcall 引数 {e[2]!r} はリストでなければならない")
        if len(e[2]) != _HCALL_ARITY[e[1]]:
            _bad(f"{what} hcall {e[1]!r} の引数数が合わない "
                 f"({len(e[2])} != {_HCALL_ARITY[e[1]]})")
        arg_tys = [_validate_expr(arg, ctx, what) for arg in e[2]]
        result_ty = _hcall_type(e[1], e[2], arg_tys, ctx, what)
        if e[1] in _HCALL_ARITH:
            _add_arith_constraint(ctx, _HCALL_ARITH[e[1]],
                                  e[2][0], e[2][1], what)
        if e[1].startswith('tz_'):
            # tz_* はカーソル先 Storage を 0 で書き換えるため、
            # 既存コピー等式は epoch が切れる (round7)。
            _break_all_alias(ctx)
        return result_ty
    elif kind == 'tread':
        if len(e) not in (3, 4):
            _bad(f"{what} tread 式 {e!r} の形式が不正")
        _check_name(e[1], f"{what} tread tape名")
        if e[1] not in ctx.tapes and e[1] not in ctx.global_tapes:
            _bad(f"{what} tape {e[1]!r} は未宣言である")
        if len(e) == 4 and not isinstance(e[3], bool):
            _bad(f"{what} tread unsafe フラグ {e[3]!r} は bool でなければならない")
        _expect_expr(ctx, e[2], _validate_expr(e[2], ctx, what),
                     'int', f"{what} tread {e[1]!r} 添字")
        return ctx.tape_type(e[1])
    elif kind == 'cast':
        if len(e) != 3 or e[1] not in _CAST_LEGACY_TYPES:
            _bad(f"{what} cast 式 {e!r} の形式が不正")
        in_ty, out_ty = _CAST_LEGACY_TYPES[e[1]]
        _expect_expr(ctx, e[2], _validate_expr(e[2], ctx, what),
                     in_ty, f"{what} cast {e[1]!r} 入力")
        return out_ty
    elif kind == 'cast2':
        if len(e) not in (3, 4):
            _bad(f"{what} cast2 式 {e!r} の形式が不正")
        target, ity = e[1], (e[3] if len(e) == 4 else None)
        if not isinstance(target, str) or target not in _SCALAR_TYPES:
            _bad(f"{what} cast 対象型 {target!r} が未知", code='TH051')
        if ity is not None:
            if not isinstance(ity, str) or ity not in _SCALAR_TYPES:
                _bad(f"{what} cast 入力型 {ity!r} が未知", code='TH051')
            if ity != target and (target, ity) not in _CAST2_ALLOWED:
                _bad(f"{what} cast<{target}>({ity}) は認可されていない",
                     code='TH104')
        elif target not in ('px', 'funits'):
            _bad(f"{what} cast2 {e!r} は入力型 (第4要素) が必要")
        inner_ty = _validate_expr(e[2], ctx, what)
        # ity 明示時はその型、従来形式 (ity 省略) は生成段の振分け
        # どおり px 変換=funits 入力 / funits 変換=px 入力として見る。
        _expect_expr(ctx, e[2], inner_ty,
                     ity if ity is not None else
                     ('funits' if target == 'px' else 'px'),
                     f"{what} cast<{target}> 入力")
        return target
    elif kind == 'ppem':
        if len(e) != 1:
            _bad(f"{what} ppem 式 {e!r} の形式が不正")
        return 'int'
    elif kind == 'rcvt':
        if len(e) != 2:
            _bad(f"{what} rcvt 式 {e!r} の形式が不正")
        _check_rel_cvt(e[1], ctx.cvt_len, f"{what} rcvt")
        return 'px'     # Tokens.val の実行時評価 (仕様3.2.1-3)
    else:
        _bad(f"{what} 未知の式 {kind!r}")


def _check_condition(ctx, node, ty, what):
    if ty is not None and ty != 'bool':
        _bad(f"{what} 条件式は bool でなければならない ({ty})",
             code='TH107')
    _refine_expr(ctx, node, 'bool', what, code='TH107')


def _bind_decl_type(ctx: _AstCtx, name, ty, what):
    """decl の型を束縛する。大域と同名のグリフ/関数内 decl
    (計画意味論では大域スロットへの書込み) は大域型と整合を取り、
    それ以外の decl は新しい束縛として型を置き換える (兄弟
    ブロックの同名再宣言が平坦化された AST でも誤って競合しない
    ため。prep 内の兄弟ブロック decl も平坦化されて順に現れる
    ため、prep decl の再宣言も置き換えとする (K05 round4:
    型注釈付きソース AST の prep 兄弟再宣言を誤って弾かない)。
    型不明 (ty=None) の prep 再宣言は既存の大域型を消さない。"""
    if ctx.kind != 'prep' and name in ctx.globals \
            and name not in ctx.types:
        _expect_type(ty, ctx.global_types.get(name),
                     f"{what} 大域変数 {name!r} の宣言")
        if ty is not None and ctx.global_types.get(name) is None:
            ctx.global_types[name] = ty
            ctx.refined[('global', name)] = (ty, None)
    elif ctx.kind == 'prep':
        if ty is not None:
            if ctx.global_types.get(name) is None:
                ctx.refined[('global', name)] = (ty, None)
            ctx.global_types[name] = ty
    else:
        # 新しい局所束縛。束縛トークンを更新し、分岐内影束縛への
        # 確定が外側スロットへ合流しないようにする (round6)。
        ctx.types[name] = ty
        ctx.binding[name] = object()


def _assign_var_type(ctx: _AstCtx, name, ty, what):
    """assign の型整合。型不明のスロットは確定した右辺型で型付けし、
    以後の不一致を診断する (分岐内での確定は merge_branch で
    分岐前スロットへ合流する。round6)。"""
    if name in ctx.types:
        _expect_type(ty, ctx.types[name], f"{what} 変数 {name!r} への代入")
        if ctx.types[name] is None and ty is not None:
            ctx.types[name] = ty
            ctx.refined[('local', name)] = (ty, ctx.binding.get(name))
        if ctx.param_tokens.get(name) is ctx.binding.get(name) \
                and ctx.binding.get(name) is not None:
            # 代入後の仮引数は呼出側の値とは限らない。
            ctx.param_tainted.add(name)
            _bump_origin(ctx)
    elif name in ctx.globals or ctx.kind == 'prep':
        _expect_type(ty, ctx.global_types.get(name),
                     f"{what} 大域変数 {name!r} への代入")
        if ty is not None and ctx.global_types.get(name) is None:
            ctx.global_types[name] = ty
            ctx.refined[('global', name)] = (ty, None)
    else:
        ctx.types[name] = ty
        if ty is not None:
            ctx.refined[('local', name)] = (ty, ctx.binding.get(name))


def _validate_stmts(stmts, ctx: _AstCtx, what, loop_depth=0, top=True):
    if not isinstance(stmts, list):
        _bad(f"{what} {stmts!r} は文リストでなければならない")
    for st in stmts:
        if not isinstance(st, tuple) or not st \
                or not isinstance(st[0], str):
            _bad(f"{what} 文 {st!r} の形式が不正")
        kind = st[0]
        if kind in ('decl', 'assign'):
            if kind == 'decl':
                if len(st) not in (3, 4):
                    _bad(f"{what} decl 文 {st!r} の形式が不正")
                ctx.check_var_name(st[1], f"{what} decl")
                ann = _check_type_ann(st[3], f"{what} decl {st[1]!r}") \
                    if len(st) == 4 else None
                init_ty = _validate_expr(st[2], ctx, what)
                _expect_expr(ctx, st[2], init_ty, ann,
                             f"{what} 変数 {st[1]!r} の初期化")
                src_keys = _expr_result_keys(ctx, st[2], what)
                spec = _arith_spec(ctx, st[2], what)
                # 再宣言・大域書込みは旧 epoch の等式を切る
                # (兄弟再宣言の逐次再利用を誤って弾かない。round7)。
                _break_alias(ctx, _var_key(ctx, st[1]))
                _bind_decl_type(ctx, st[1],
                                ann if ann is not None else init_ty, what)
                ctx.declared.add(st[1])
                dest_key = _var_key(ctx, st[1])
                _link_sources(ctx, {dest_key} | src_keys)
                _dest_arith_constraint(ctx, spec, dest_key, what)
            else:
                if len(st) != 3:
                    _bad(f"{what} assign 文 {st!r} の形式が不正")
                ctx.check_declared(st[1], f"{what} assign")
                rhs_ty = _validate_expr(st[2], ctx, what)
                # 既知スロット型は右辺背後スロットも絞り込む。
                _refine_expr(ctx, st[2], ctx.var_type(st[1]), what)
                src_keys = _expr_result_keys(ctx, st[2], what)
                spec = _arith_spec(ctx, st[2], what)
                dest_key = _var_key(ctx, st[1])
                if src_keys != {dest_key}:
                    # 再代入で旧 epoch を切り、型保存式なら新等式を
                    # 張る。自己代入・自己型保存式 (x=x+0) のみは
                    # epoch を保つ (round7/8)。
                    _break_alias(ctx, dest_key)
                    _assign_var_type(ctx, st[1], rhs_ty, what)
                    _link_sources(ctx, {dest_key} | src_keys)
                else:
                    _assign_var_type(ctx, st[1], rhs_ty, what)
                _dest_arith_constraint(ctx, spec, dest_key, what)
        elif kind in ('twrite', 'tcompound'):
            want = (4, 5) if kind == 'twrite' else (5, 6)
            if len(st) not in want:
                _bad(f"{what} {kind} 文 {st!r} の形式が不正")
            _check_name(st[1], f"{what} {kind} tape名")
            if st[1] not in ctx.tapes and st[1] not in ctx.global_tapes:
                _bad(f"{what} tape {st[1]!r} は未宣言である")
            if kind == 'tcompound' and st[3] not in _COMPOUND_OPS:
                _bad(f"{what} tcompound 演算子 {st[3]!r} が不正")
            unsafe_at = 4 if kind == 'twrite' else 5
            if len(st) > unsafe_at and not isinstance(st[unsafe_at], bool):
                _bad(f"{what} {kind} unsafe フラグ {st[unsafe_at]!r} は "
                     "bool でなければならない")
            _expect_expr(ctx, st[2],
                         _validate_expr(st[2], ctx, what), 'int',
                         f"{what} {kind} {st[1]!r} 添字")
            val_node = st[3] if kind == 'twrite' else st[4]
            val_ty = _validate_expr(val_node, ctx, what)
            elem_ty = ctx.tape_type(st[1])
            if kind == 'twrite':
                _expect_expr(ctx, val_node, val_ty, elem_ty,
                             f"{what} tape {st[1]!r} 要素への代入")
                src_keys = _expr_result_keys(ctx, val_node, what)
                spec = _arith_spec(ctx, val_node, what)
                dest_key = _tape_key(ctx, st[1])
                if src_keys != {dest_key}:
                    # 書込みは要素 epoch を切り替える: 書込み型付けは
                    # 旧コピー先へ伝播させず (逐次再利用ガード)、
                    # 型保存式の書込みなら新等式を張る (round7/8)。
                    _break_alias(ctx, dest_key)
                    if elem_ty is None and val_ty is not None:
                        # 型不明 tape は確定した書込み型で要素型付け
                        _refine_tape(ctx, st[1], val_ty, what,
                                     by_use=False)
                    _link_sources(ctx, {dest_key} | src_keys)
                elif elem_ty is None and val_ty is not None:
                    _refine_tape(ctx, st[1], val_ty, what,
                                 by_use=False)
                _dest_arith_constraint(ctx, spec, dest_key, what)
            else:
                # 複合代入: 結果型が要素型と一致しなければならない
                # (仕様3.8)。要素型不明時も、演算の必須型から
                # 要素型が一意に定まる場合は絞り込む (round6)。
                result_ty = _bin_type(st[3], elem_ty, val_ty,
                                      f"{what} tcompound {st[3]!r}")
                _expect_type(result_ty, elem_ty,
                             f"{what} tape {st[1]!r} 複合代入の結果")
                _constrain_bin(ctx, st[3],
                               ('tread', st[1], ('lit', 0)), elem_ty,
                               val_node, val_ty, what)
                if elem_ty is None and result_ty is not None:
                    # 格納される結果型も要素型でなければならない。
                    # *=単位・/=単位は、オペランド必須型と結果型が
                    # 食い違うためここで TH104 になる (round6 復旧)。
                    _refine_tape(ctx, st[1], result_ty, what)
                if st[3] in ('+', '-'):
                    # 加減算の複合代入は要素型と値の型が一致する
                    # ため型等式を張る (round8)。
                    _link_sources(
                        ctx, {_tape_key(ctx, st[1])}
                        | _expr_result_keys(ctx, val_node, what))
                elif st[3] in ('*', '/', '%'):
                    # 乗除剰余の複合代入は要素・値・結果 (=要素)
                    # の遅延制約を張る (round9)。
                    _add_arith_constraint(
                        ctx, st[3], ('tread', st[1], ('lit', 0)),
                        val_node, what,
                        dest_keys={_tape_key(ctx, st[1])},
                        left_keys={_tape_key(ctx, st[1])},
                        left_known=elem_ty)
        elif kind == 'tape':
            if len(st) not in (3, 4):
                _bad(f"{what} tape 文 {st!r} の形式が不正")
            _check_name(st[1], f"{what} tape名")
            if ctx.kind == 'fn' or not top:
                _bad(f"{what} tape {st[1]!r} の宣言位置が不正 "
                     "(prep/グリフ直下のみ)", code='TH045')
            if not _is_int(st[2]) or not (1 <= st[2] <= 65534):
                _bad(f"{what} tape {st[1]!r} の長さ {st[2]!r} が範囲外")
            if ctx.kind == 'glyph' and st[1] in ctx.global_tapes:
                _bad(f"{what} tape {st[1]!r} が大域 tape と同名で再宣言されている")
            if st[1] in ctx.functions:
                _bad(f"{what} tape名 {st[1]!r} が関数名と重なる")
            ann = _check_type_ann(st[3], f"{what} tape {st[1]!r} 要素型") \
                if len(st) == 4 else None
            if ctx.kind == 'prep':
                # 大域 tape: top_tapes 側注釈・再宣言注釈と競合させない。
                # 注釈確定は既存コピー先へも伝播する (round7)。
                if ann is not None:
                    _refine_tape(ctx, st[1], ann,
                                 f"{what} 大域 tape {st[1]!r} の宣言")
            else:
                # グリフ tape は宣言出現ごとに別割当 (仕様3.3)。
                # 同名再宣言は新しい要素型束縛として置き換え、
                # 旧 epoch のコピー等式は切る (round7)。
                _break_alias(ctx, _tape_key(ctx, st[1]))
                ctx.tape_types[st[1]] = ann
                ctx.tape_binding[st[1]] = object()
            ctx.tapes.add(st[1])
        elif kind == 'if':
            if len(st) != 4:
                _bad(f"{what} if 文 {st!r} の形式が不正")
            _check_condition(ctx, st[1],
                             _validate_expr(st[1], ctx, what),
                             f"{what} if")
            then_ctx = ctx.branch()
            _validate_stmts(st[2], then_ctx, what,
                            loop_depth=loop_depth, top=False)
            ctx.merge_branch(then_ctx, what)
            if st[3] is not None:
                else_ctx = ctx.branch()
                _validate_stmts(st[3], else_ctx, what,
                                loop_depth=loop_depth, top=False)
                ctx.merge_branch(else_ctx, what)
        elif kind == 'while':
            if len(st) != 3:
                _bad(f"{what} while 文 {st!r} の形式が不正")
            _check_condition(ctx, st[1],
                             _validate_expr(st[1], ctx, what),
                             f"{what} while")
            body_ctx = ctx.branch()
            _validate_stmts(st[2], body_ctx, what,
                            loop_depth=loop_depth + 1, top=False)
            ctx.merge_branch(body_ctx, what)
        elif kind == 'for':
            if len(st) != 5:
                _bad(f"{what} for 文 {st!r} の形式が不正")
            _validate_stmts([st[1]], ctx, what, loop_depth=0, top=False)
            _check_condition(ctx, st[2],
                             _validate_expr(st[2], ctx, what),
                             f"{what} for")
            body_ctx = ctx.branch()
            _validate_stmts(st[4], body_ctx, what,
                            loop_depth=loop_depth + 1, top=False)
            ctx.merge_branch(body_ctx, what)
            step_ctx = ctx.branch()
            _validate_stmts([st[3]], step_ctx, what,
                            loop_depth=0, top=False)
            ctx.merge_branch(step_ctx, what)
        elif kind in ('break', 'continue'):
            if len(st) != 1:
                _bad(f"{what} {kind} 文 {st!r} の形式が不正")
            if loop_depth == 0:
                _bad(f"{what} {kind} がループの外にある")
        elif kind == 'return':
            if len(st) != 2:
                _bad(f"{what} return 文 {st!r} の形式が不正")
            if ctx.kind != 'fn':
                _bad(f"{what} return は関数内でのみ使える")
            ret_ty = _validate_expr(st[1], ctx, what)
            if ctx.collect_returns is not None:
                # 戻り型と一致する仮引数由来 (関係シグネチャ推論
                # round8)。型保存式の背後スロットの由来を集める。
                origins = set()
                globals_ = set()
                result_keys = _expr_result_keys(ctx, st[1], what)
                for key in result_keys:
                    if _key_current(ctx, key):
                        origins |= _origin_labels(ctx, key)
                        # 大域由来 (round9): 背後スロット自身と
                        # 等式で結ばれた大域スロット。
                        stack, seen = [key], {key}
                        while stack:
                            cur = stack.pop()
                            if cur[0] in ('global', 'gtape'):
                                globals_.add(cur)
                            for nb in ctx.alias.get(cur, ()):
                                if nb not in seen \
                                        and _key_current(ctx, nb):
                                    seen.add(nb)
                                    stack.append(nb)
                ctx.collect_returns.append(
                    (ret_ty, frozenset(origins),
                     frozenset(globals_),
                     frozenset(result_keys)))
            _expect_expr(ctx, st[1], ret_ty, ctx.return_type,
                         f"{what} return", code='TH017')
        elif kind == 'returnvoid':
            if len(st) != 1:
                _bad(f"{what} returnvoid 文 {st!r} の形式が不正")
            if ctx.kind != 'fn':
                _bad(f"{what} returnvoid は関数内でのみ使える")
        elif kind == 'raw':
            if len(st) != 2 or not isinstance(st[1], (bytes, bytearray)):
                _bad(f"{what} raw 文 {st!r} は bytes でなければならない")
            # raw 内の単位自体は検査対象外のまま (残FAIL) だが、
            # 未知書込み raw は任意スロットを書き得るため
            # コピー等式・仮引数由来は epoch を切る。これが
            # 無いと raw 後の使用絞込がコピー先へ誤って伝播
            # し得る (round7 安全範囲)。WS[] 無しと証明できる
            # raw はスロットを書かないため切らない
            # (compiler23)。
            if _is_unknown_raw(st):
                _break_all_alias(ctx)
        elif kind == 'exprpop':
            if len(st) != 2:
                _bad(f"{what} exprpop 文 {st!r} の形式が不正")
            expr = st[1]
            if isinstance(expr, tuple) and len(expr) == 3 \
                    and expr[0] == 'call' \
                    and isinstance(expr[1], str) \
                    and expr[1] in ctx.functions:
                # 戻り値の破棄が目的の呼出: void 関数も許容する
                _validate_call_args(expr[1], expr[2], ctx, what)
            else:
                _validate_expr(expr, ctx, what)
        elif kind == 'dyn_shift':
            if len(st) not in (4, 5):
                _bad(f"{what} dyn_shift 文 {st!r} の形式が不正")
            if ctx.kind != 'glyph':
                _bad(f"{what} dyn_shift はグリフ内でのみ使える")
            _check_pts(st[1], f"{what} dyn_shift")
            _check_axis(st[2], f"{what} dyn_shift")
            if len(st) == 5 and not isinstance(st[4], bool):
                _bad(f"{what} dyn_shift direct_asm フラグ {st[4]!r} は "
                     "bool でなければならない")
            _expect_expr(ctx, st[3],
                         _validate_expr(st[3], ctx, what), 'px',
                         f"{what} dyn_shift 変位")
        else:
            _bad(f"{what} 未知の文 {kind!r}")


def _validate_config(config):
    if not isinstance(config, mp.ModifyConfig):
        _bad(f"config {config!r} は ModifyConfig でなければならない")
    _check_no_extra_attrs(
        config,
        ('mode', 'components', 'stab_host_time',
         'allow_checksum_mismatch', 'selector_band', 'glyphs',
         'auto_remove_referencing_glyphs'),
        "config")
    if not isinstance(config.components, dict):
        _bad(f"config.components {config.components!r} は辞書でなければならない")
    unknown = sorted(set(config.components)
                     - {'fpgm', 'prep', 'cvt', 'glyph_instr', 'gasp'},
                     key=repr)
    if unknown:
        _bad(f"config.components の未知キー {unknown!r}")
    if not isinstance(config.allow_checksum_mismatch, bool):
        _bad("config.allow_checksum_mismatch は bool でなければならない")
    if not isinstance(config.auto_remove_referencing_glyphs, bool):
        _bad("config.auto_remove_referencing_glyphs は bool で"
             "なければならない")
    if config.selector_band is not None and (
            not _is_int(config.selector_band) or config.selector_band < 0):
        _bad(f"selector_band {config.selector_band!r} は非負整数でなければならない")
    if not isinstance(config.glyphs, (list, tuple)):
        _bad("config.glyphs はリストでなければならない")
    for i, g in enumerate(config.glyphs):
        if not isinstance(g, dict) or not g or \
                set(g) - {'unicode', 'name', 'gid'}:
            _bad(f"config.glyphs[{i}] {g!r} は unicode/name/gid の"
                 "いずれかを含む dict でなければならない")
        if 'unicode' in g and (not _is_int(g['unicode']) or
                               not (0 <= g['unicode'] <= 0x10FFFF) or
                               0xD800 <= g['unicode'] <= 0xDFFF):
            _bad(f"config.glyphs[{i}].unicode {g['unicode']!r} が範囲外",
                 code=mp.TH071)
        if 'gid' in g and (not _is_int(g['gid']) or g['gid'] < 0):
            _bad(f"config.glyphs[{i}].gid {g['gid']!r} が範囲外",
                 code=mp.TH071)
        if 'name' in g and (not isinstance(g['name'], str)
                            or not g['name']):
            _bad(f"config.glyphs[{i}].name {g['name']!r} は"
                 "非空文字列でなければならない")
    if config.stab_host_time not in ("forbid", "relocate"):
        _bad(f"stab_host_time {config.stab_host_time!r} は "
             "'forbid' または 'relocate' でなければならない")


_RAW_NO_WRITE_CACHE: dict = {}


def _raw_no_storage_write(code) -> bool:
    """raw が Storage スロットを一切書かないと証明できるか。

    compiler23: 従来 raw は一律「任意スロットの未知書込み」
    として最終値・等式・選言シグネチャの追跡を切っていた。
    しかし WS[] を含まず、呼出・ジャンプ・FDEF/IDEF・未知
    opcode・切断 push・IF 不整合といった生成時ガード迂回
    命令も含まない raw (空・SVTCA 等) は、Storage スロット
    を書かず次文へ落ちることが証明できる (CVT・点・図形
    状態・スタックへの作用はスロットの単位型を変えない)。
    その raw は未知書込みとして扱わない。ELSE が IF と
    対応しない形は、実行が対応 EIF まで後続生成列を飛ばし
    得るため証明対象から外す。WS[] を1つでも含む raw・
    迂回命令を含む raw・形式不正な raw は従来どおり未知
    書込みである (意図的受理の残FAILはその範囲に残る)。
    """
    if not isinstance(code, (bytes, bytearray)):
        return False
    code = bytes(code)
    hit = _RAW_NO_WRITE_CACHE.get(code)
    if hit is not None:
        return hit
    result = _raw_no_storage_write_uncached(code)
    if len(_RAW_NO_WRITE_CACHE) >= 1024:
        _RAW_NO_WRITE_CACHE.clear()
    _RAW_NO_WRITE_CACHE[code] = result
    return result


def _raw_no_storage_write_uncached(code: bytes) -> bool:
    if _splan.raw_bypass_reason(code) is not None:
        return False
    # IF/ELSE/EIF の対応を厳密に見る (raw_bypass_reason は
    # ELSE 単独を検出しない)。push オペランドは読み飛ばす。
    depth: list = []          # 各 IF について ELSE 済みか
    i = 0
    while i < len(code):
        opc = code[i]
        i += 1
        if 0xB0 <= opc <= 0xB7:
            i += opc - 0xAF
        elif 0xB8 <= opc <= 0xBF:
            i += 2 * (opc - 0xB7)
        elif opc in (0x40, 0x41):
            if i >= len(code):
                return False
            n = code[i]
            i += 1 + (1 if opc == 0x40 else 2) * n
        elif opc == 0x58:                    # IF
            depth.append(False)
        elif opc == 0x1B:                    # ELSE
            if not depth or depth[-1]:
                return False
            depth[-1] = True
        elif opc == 0x59:                    # EIF
            if not depth:
                return False
            depth.pop()
        if i > len(code):
            return False
    if depth:
        return False
    return all(kind != 'WS'
               for kind, _slot in _splan.analyze_raw_access(code))


def _is_unknown_raw(node) -> bool:
    """未知書込みとして扱う raw 文か (compiler23)。"""
    return isinstance(node, tuple) and len(node) >= 2 \
        and node[0] == 'raw' \
        and not _raw_no_storage_write(node[1])


# compiler25: WS[] 入り raw の型付き may-write 代替。
# 型検証は割当計画より前であり、既知 WS[] スロットの絶対番号が
# どの論理スロット (大域・仮引数・局所・tape 要素) に対応するかは
# BaseStorage・shadow サイズ・フレーム割当に依存して型検証時点
# では決まらない。スロット同一性を決め付ける追跡は誤拒否になる
# ため採らない。代わりに、書込み値の型由来が証明できる raw は
# 「任意のスロットをその型の値で書き得る (書かないこともある)」
# may-write として弱めて追跡する: 最終値代替では入力代替と
# ('fixed', 型) 代替の和集合、到達定義では従来定義と raw 書込み
# 定義の和集合とする。動的スロット WS[] も生成時ガードで許可
# 区間外が no-op になるため同じ may-write 代替で sound である。
# 条件分岐内の WS[] も may-write の和集合に含まれる。
# compiler26 で証明範囲を広げた: 抽象値を型集合とし
# (分岐合流の和集合)、GC[]/MD[] を px、同単位同士の除算を
# int、同じ raw 内で全経路書込み済みの既知スロットへの
# RS[] をその書込み型、候補全てが型証明できる動的
# CINDEX/MINDEX を候補型の和集合として追跡する。compiler27 で
# GETINFO = int を加えた: 計画段 (storage_plan._RAW_EFFECT) と
# ガード生成 (ws_guard._EFFECT) の固定効果表が VM 意味論
# (1 pop/1 push) と食い違う (0 pop/1 push) 誤りを是正したため、
# 計画段 TH116・ガード分類・型診断が同じスタックモデルで
# 一致する (是正前は正当形の誤 TH116 と、既存スロットへの
# 無ガード書込みを受理する形があった)。GPV/GFV (F2Dot14
# 成分) はスカラー型に
# 対応が無いため対象外である。書込み値の
# 型が証明できない WS[] (定数・上記以外の RS[] 由来等。定数 0
# はゼロ多相で自由型になるため含む)・スタック効果が証明
# できない形 (入口
# スタックへの underflow、分岐合流の深度不一致、loop 個数依存
# 命令、迂回命令、IF/ELSE/EIF 不整合) は従来どおり未知書込みで
# ある。常時 TH116 になる既知スロット (0 以下・65535 超) への
# WS[] と範囲外既知 RS[] は、計画段の TH116 を型診断で前倒し
# しないため追跡対象から外す。等式 epoch・大域書込み集合
# ('ALL')・選言シグネチャ射影の除外は従来どおり保守的に保つ。
_RAW_MAY_WRITE_CACHE: dict = {}

# 特殊処理しない固定スタック効果 opcode -> (pops, pushes)。
# stackpeak._EFFECT と同じ値である (SLOOP・loop 個数依存
# 命令・DELTAP/DELTAC は compiler45 で単点個数を解決する
# ため含めず、個別処理する)。
_RAW_FIXED_EFFECT = {}
for _op in (list(range(0x06, 0x0C)) + [0x27, 0x3A, 0x3B, 0x3E,
            0x3F, 0x44, 0x48, 0x70, 0x81, 0x82, 0x86, 0x87, 0x8E]
            + list(range(0xE0, 0x100))):
    _RAW_FIXED_EFFECT[_op] = (2, 0)
_RAW_FIXED_EFFECT[0x0F] = (5, 0)                    # ISECT
for _op in (list(range(0x10, 0x18))
            + [0x1A, 0x1D, 0x1E, 0x1F, 0x21, 0x29, 0x2E, 0x2F,
               0x34, 0x35, 0x36, 0x37, 0x5E, 0x5F, 0x76, 0x77,
               0x7E, 0x7F, 0x85, 0x8D]
            + list(range(0xC0, 0xE0))):
    _RAW_FIXED_EFFECT[_op] = (1, 0)
for _op in (list(range(0x00, 0x06))
            + [0x0E, 0x18, 0x19, 0x30, 0x31, 0x3D, 0x4D, 0x4E,
               0x7A, 0x7C, 0x7D]):
    _RAW_FIXED_EFFECT[_op] = (0, 0)
for _op in (0x46, 0x47, 0x88):                      # GC/GETINFO
    _RAW_FIXED_EFFECT[_op] = (1, 1)
for _op in (0x49, 0x4A):                            # MD
    _RAW_FIXED_EFFECT[_op] = (2, 1)
for _op in (0x0C, 0x0D):                            # GPV/GFV
    _RAW_FIXED_EFFECT[_op] = (0, 2)
del _op


def _raw_may_write(code):
    """raw の型付き may-write (書込み値型集合, スロット集合)。

    追跡できない場合は None。スロット集合の要素は既知スロット
    番号、動的スロットは None である。WS[] が無ければ型集合は
    空である (compiler23 の書込み無し判定が優先する)。
    """
    if not isinstance(code, (bytes, bytearray)):
        return None
    code = bytes(code)
    hit = _RAW_MAY_WRITE_CACHE.get(code, False)
    if hit is not False:
        return hit
    result = _raw_may_write_uncached(code)
    if len(_RAW_MAY_WRITE_CACHE) >= 1024:
        _RAW_MAY_WRITE_CACHE.clear()
    _RAW_MAY_WRITE_CACHE[code] = result
    return result


def _raw_may_write_uncached(code: bytes):
    if _splan.raw_bypass_reason(code) is not None:
        return None
    # 抽象値は (定数値|None, 型集合|None, 証明区間)。型集合
    # None は型不明 (自由型) であり、frozenset は「その集合の
    # いずれか」と証明できる値である (compiler26 で単一型から
    # 型集合へ拡張: 分岐合流で型が枝ごとに違う値も和集合として
    # 保持する)。compiler45 で証明区間も持ち、単点へ潰れる
    # 区間の loop/デルタ個数・添字を asm/raw 解析と同一規則で
    # 解決する (従来は loop 個数依存命令で追跡対象外だった)。
    # スロット自体は定数でのみ確定し、区間単点スロットは
    # compiler42 の裁定どおり動的のままである。
    unknown_iv = (None, None)
    unknown = (None, None, unknown_iv)

    def effval(v):
        if v[0] is not None:
            return v[0]
        lo, hi = v[2]
        return lo if lo is not None and lo == hi else None

    def wrap(v):
        v &= 0xFFFFFFFF
        return v - 0x100000000 if v >= 0x80000000 else v

    def single_type(opc, a, b, ta, tb):
        # 二項演算1組合せの結果型。証明できなければ None。
        if opc in (0x50, 0x51, 0x52, 0x53, 0x54, 0x55,
                   0x5A, 0x5B):                    # 比較・論理
            return 'bool'
        if opc in (0x60, 0x61, 0x8B, 0x8C):
            # 加減算・MIN/MAX: 同型同士、または型付き値と定数。
            if ta is not None and ta == tb and ta != 'bool':
                return ta
            if ta not in (None, 'bool') and b[0] is not None:
                return ta
            if tb not in (None, 'bool') and a[0] is not None:
                return tb
            return None
        if opc == 0x63:
            # 乗算: int 型または定数のスカラー倍だけ型を保つ。
            if tb not in (None, 'bool') and (
                    ta == 'int' or a[0] is not None):
                return tb
            if ta not in (None, 'bool') and (
                    tb == 'int' or b[0] is not None):
                return ta
            return None
        # 除算: int 型または定数の除数は型を保ち、同単位同士は
        # int になる (仕様3.4 の除算表。compiler26)。
        if ta not in (None, 'bool') and (
                tb == 'int' or b[0] is not None):
            return ta
        if ta is not None and ta == tb and ta in (
                'funits', 'px', 'frames'):
            return 'int'
        return None

    def combine_type(opc, a, b):
        # 型集合の全組合せで結果型が証明できる場合だけ和集合を
        # 返す。1組合せでも証明できなければ型不明とする
        # (枝相関は追跡しないため安全側に倒れる)。
        tas = a[1] if a[1] is not None else (None,)
        tbs = b[1] if b[1] is not None else (None,)
        out = set()
        for ta in tas:
            for tb in tbs:
                ty = single_type(opc, a, b, ta, tb)
                if ty is None:
                    return None
                out.add(ty)
        return frozenset(out)

    stack: list = []
    # 入口 loop は未証明 (前段 raw が設定し得る) ため未知から
    # 始める。列内 SLOOP で単点証明できた場合だけ解決する。
    loop_const = None
    round_mode = None
    # [IF入口スタック, then終了|None, IF入口既知スロット,
    #  then終了既知スロット|None, IF入口 (loop, round),
    #  then終了 (loop, round)|None]
    frames: list = []
    # この raw 内で全経路書込み済みと証明できる既知スロット
    # 番号 -> 書込み値型集合 (compiler26)。絶対番号同士の
    # 同一性は割当計画に依らないため、後続 RS[] の型由来に
    # 使える。動的スロット WS[] は任意スロットを書き得るため
    # 全て消し、条件分岐の合流では両枝に残るものだけを
    # 型集合の和集合で残す。
    known: dict = {}
    types: set = set()
    slots: set = set()
    i = 0

    def pops(n):
        if len(stack) < n:
            return None
        vals = stack[len(stack) - n:] if n else []
        del stack[len(stack) - n:]
        return vals

    while i < len(code):
        opc = code[i]
        i += 1
        if 0xB0 <= opc <= 0xB7:                    # PUSHB[n]
            n = opc - 0xAF
            if i + n > len(code):
                return None
            stack.extend((v, None, (v, v))
                             for v in code[i:i + n])
            i += n
        elif 0xB8 <= opc <= 0xBF:                  # PUSHW[n]
            n = opc - 0xB7
            if i + 2 * n > len(code):
                return None
            for k in range(n):
                v = int.from_bytes(
                    code[i + 2 * k:i + 2 * k + 2], 'big',
                    signed=True)
                stack.append((v, None, (v, v)))
            i += 2 * n
        elif opc in (0x40, 0x41):                  # NPUSHB/NPUSHW
            if i >= len(code):
                return None
            n = code[i]
            i += 1
            w = 1 if opc == 0x40 else 2
            if i + w * n > len(code):
                return None
            for k in range(n):
                v = code[i + k] if w == 1 else int.from_bytes(
                    code[i + 2 * k:i + 2 * k + 2], 'big',
                    signed=True)
                stack.append((v, None))
            i += w * n
        elif opc == 0x58:                          # IF
            if pops(1) is None:
                return None
            frames.append([list(stack), None, dict(known), None,
                           (loop_const, round_mode), None])
        elif opc == 0x1B:                          # ELSE
            if not frames or frames[-1][1] is not None:
                return None
            frames[-1][1] = list(stack)
            frames[-1][3] = dict(known)
            frames[-1][5] = (loop_const, round_mode)
            stack = list(frames[-1][0])
            known = dict(frames[-1][2])
            loop_const, round_mode = frames[-1][4]
        elif opc == 0x59:                          # EIF
            if not frames:
                return None
            entry, then, entry_known, then_known, \
                entry_state, then_state = frames.pop()
            other = then if then is not None else entry
            other_known = then_known if then_known is not None \
                else entry_known
            other_state = then_state if then_state is not None \
                else entry_state
            if len(other) != len(stack):
                return None
            stack = [(a[0] if a[0] == b[0] else None,
                      None if a[1] is None or b[1] is None
                      else a[1] | b[1],
                      (min(a[2][0], b[2][0])
                       if a[2][0] is not None
                       and b[2][0] is not None else None,
                       max(a[2][1], b[2][1])
                       if a[2][1] is not None
                       and b[2][1] is not None else None))
                     for a, b in zip(other, stack)]
            loop_const = other_state[0] \
                if other_state[0] == loop_const else None
            round_mode = other_state[1] \
                if other_state[1] == round_mode else None
            known = {slot: other_known[slot] | known[slot]
                     for slot in other_known.keys() & known.keys()}
        elif opc == 0x42:                          # WS[]
            vals = pops(2)
            if vals is None:
                return None
            slot, value = vals
            if value[1] is None:
                return None     # 書込み値の型が証明できない
            if slot[0] is not None and not 1 <= slot[0] <= 65535:
                return None     # 常時 TH116 の前倒し回避
            types |= value[1]
            slots.add(slot[0])
            if slot[0] is not None:
                known[slot[0]] = value[1]
            else:
                known.clear()   # 動的書込みは既知スロットを壊す
        elif opc == 0x43:                          # RS[]
            vals = pops(1)
            if vals is None:
                return None
            if vals[0][0] is not None \
                    and not 0 <= vals[0][0] <= 65535:
                return None
            # 同じ raw 内で全経路書込み済みの既知スロットだけ
            # 型由来が証明できる (compiler26)。それ以外は不明。
            stack.append((None, known.get(vals[0][0])
                          if vals[0][0] is not None else None,
                          unknown_iv))
        elif opc == 0x45:                          # RCVT[] = px
            if pops(1) is None:
                return None
            stack.append((None, frozenset({'px'}), unknown_iv))
        elif opc in (0x46, 0x47):                  # GC[] = px
            # 座標は原位置・現在位置とも F26Dot6 の px 空間
            # (compiler26)。
            if pops(1) is None:
                return None
            stack.append((None, frozenset({'px'}), unknown_iv))
        elif opc in (0x49, 0x4A):                  # MD[] = px
            # 距離は原距離・現在距離とも F26Dot6 の px 空間
            # (compiler26)。
            if pops(2) is None:
                return None
            stack.append((None, frozenset({'px'}), unknown_iv))
        elif opc in (0x4B, 0x4C):                  # MPPEM/MPS = int
            # MPPEM >= 0 (仕様7.3.4節1項)。MPS は下界の明記なし。
            stack.append((None, frozenset({'int'}),
                          (0, None) if opc == 0x4B else unknown_iv))
        elif opc == 0x88:                          # GETINFO = int
            # selector を pop し情報ビット列を push する
            # (compiler27。計画段・ガード表の是正と同時)。
            if pops(1) is None:
                return None
            stack.append((None, frozenset({'int'}), unknown_iv))
        elif opc == 0x20:                          # DUP
            if not stack:
                return None
            stack.append(stack[-1])
        elif opc == 0x22:                          # CLEAR
            stack = []
        elif opc == 0x23:                          # SWAP
            if len(stack) < 2:
                return None
            stack[-1], stack[-2] = stack[-2], stack[-1]
        elif opc == 0x24:                          # DEPTH = int
            stack.append((len(stack), frozenset({'int'}),
                          (len(stack), len(stack))))
        elif opc == 0x25:                          # CINDEX
            vals = pops(1)
            if vals is None:
                return None
            idx = effval(vals[0])
            if idx is not None and 1 <= idx <= len(stack):
                stack.append(stack[-idx])
            elif idx is None and stack and all(
                    v[1] is not None for v in stack):
                # 動的添字でも候補全てが型証明できれば結果は
                # その和集合である (compiler26。範囲外添字は
                # VM エラーであり正当な実行では起きない)。
                consts = {v[0] for v in stack}
                stack.append((
                    consts.pop() if len(consts) == 1 else None,
                    frozenset().union(*(v[1] for v in stack)),
                    (min(v[2][0] for v in stack)
                     if all(v[2][0] is not None for v in stack)
                     else None,
                     max(v[2][1] for v in stack)
                     if all(v[2][1] is not None for v in stack)
                     else None)))
            else:
                stack.append(unknown)
        elif opc == 0x26:                          # MINDEX
            vals = pops(1)
            if vals is None:
                return None
            idx = effval(vals[0])
            if idx is not None and 1 <= idx <= len(stack):
                stack.append(stack.pop(-idx))
            elif idx is None and stack and all(
                    v[1] is not None for v in stack):
                # 動的添字の並べ替えでも各位置は候補型の
                # 和集合に収まる (compiler26)。
                consts = {v[0] for v in stack}
                merged = (consts.pop() if len(consts) == 1
                          else None,
                          frozenset().union(
                              *(v[1] for v in stack)),
                          (min(v[2][0] for v in stack)
                           if all(v[2][0] is not None
                                  for v in stack) else None,
                           max(v[2][1] for v in stack)
                           if all(v[2][1] is not None
                                  for v in stack) else None))
                stack = [merged] * len(stack)
            else:
                stack = [unknown] * len(stack)
        elif opc == 0x8A:                          # ROLL
            if len(stack) < 3:
                return None
            stack[-3], stack[-2], stack[-1] = \
                stack[-2], stack[-1], stack[-3]
        elif opc in (0x50, 0x51, 0x52, 0x53, 0x54, 0x55,
                     0x5A, 0x5B, 0x60, 0x61, 0x62, 0x63,
                     0x8B, 0x8C):                  # 二項演算
            vals = pops(2)
            if vals is None:
                return None
            a, b = vals
            const = None
            if a[0] is not None and b[0] is not None:
                if opc == 0x60:
                    const = wrap(a[0] + b[0])
                elif opc == 0x61:
                    const = wrap(a[0] - b[0])
                elif opc == 0x63:
                    # compiler31: MUL/DIV は数学的 exact かつ
                    # 中間積32bit内の場合のみ定数とする
                    # (compiler30 の MayLeak 側と統一)。従来の
                    # 切り捨て畳み込みは非 exact 値を確定扱い
                    # し、WS[] スロット/最終値の取り違えに
                    # なり得た。
                    prod = a[0] * b[0]
                    const = prod // 64 if prod % 64 == 0 \
                        and abs(prod) <= 2 ** 31 - 1 else None
                elif opc == 0x62:
                    const = (a[0] * 64) // b[0] if b[0] \
                        and (a[0] * 64) % b[0] == 0 \
                        and abs(a[0] * 64) <= 2 ** 31 - 1 \
                        else None
                elif opc == 0x8B:
                    const = max(a[0], b[0])
                elif opc == 0x8C:
                    const = min(a[0], b[0])
                elif opc in (0x50, 0x51, 0x52, 0x53, 0x54,
                             0x55):
                    const = int({0x50: a[0] < b[0],
                                 0x51: a[0] <= b[0],
                                 0x52: a[0] > b[0],
                                 0x53: a[0] >= b[0],
                                 0x54: a[0] == b[0],
                                 0x55: a[0] != b[0]}[opc])
                else:
                    const = int(bool(a[0]) and bool(b[0])) \
                        if opc == 0x5A else \
                        int(bool(a[0]) or bool(b[0]))
            ty = combine_type(opc, a, b)
            result_iv = (const, const) if const is not None \
                else _splan._ml_interval_fixed(
                    opc, a[2], b[2], round_mode=round_mode)
            if const is not None and a[1] is None \
                    and b[1] is None and opc not in (
                        0x50, 0x51, 0x52, 0x53, 0x54, 0x55,
                        0x5A, 0x5B):
                ty = None       # 定数同士の算術結果は型不明の定数
            stack.append((const, ty, result_iv))
        elif opc in (0x56, 0x57, 0x5C, 0x64, 0x65, 0x66, 0x67,
                     0x68, 0x69, 0x6A, 0x6B, 0x6C, 0x6D, 0x6E,
                     0x6F):                        # 単項演算
            vals = pops(1)
            if vals is None:
                return None
            v = vals[0]
            const = None
            if v[0] is not None:
                # compiler31: ODD/EVEN は round_state で丸めて
                # から偶奇判定するため、定数は未知とする
                # (型 bool は下で証明できる)。従来の LSB 判定
                # はどの丸めモードとも一致しなかった。
                # ROUND/NROUND も従来どおり未知。
                if opc in (0x56, 0x57):
                    # compiler45: 列内 setter で証明できた
                    # 平坦モード下の非同点だけ畳み込む。
                    const = _splan._ml_fold_fixed(
                        opc, [v[0]], round_mode)
                elif opc == 0x5C:
                    const = int(not v[0])
                elif opc == 0x64:
                    const = wrap(abs(v[0]))
                elif opc == 0x65:
                    const = wrap(-v[0])
                elif opc == 0x66:
                    const = (v[0] // 64) * 64
                elif opc == 0x67:
                    # compiler43: near int32 max CEILING
                    # would be 2**31 (outside the stack
                    # range); const stays unknown there.
                    c = -((-v[0]) // 64) * 64
                    const = c if c <= 2 ** 31 - 1 else None
            if opc in (0x56, 0x57, 0x5C):
                ty = frozenset({'bool'})
            else:
                ty = v[1] if v[1] is not None \
                    and 'bool' not in v[1] else None
            if const is not None and v[1] is None \
                    and opc not in (0x56, 0x57, 0x5C):
                ty = None
            result_iv = (const, const) if const is not None \
                else _splan._ml_interval_fixed(
                    opc, v[2], round_mode=round_mode)
            stack.append((const, ty, result_iv))
        elif opc == 0x17:                          # SLOOP
            vals = pops(1)
            if vals is None:
                return None
            v = effval(vals[0])
            loop_const = v if isinstance(v, int) and v >= 1 \
                else None
        elif opc in (0x32, 0x33, 0x38, 0x39, 0x3C, 0x80):
            # SHP/IP/ALIGNRP/FLIPPT/SHPIX: 単点 loop 個数を
            # 解決できた場合だけ追跡を続ける (compiler45)。
            if loop_const is None:
                return None
            if pops(loop_const + (1 if opc == 0x38 else 0)) \
                    is None:
                return None
            loop_const = 1
        elif opc in (0x5D, 0x71, 0x72, 0x73, 0x74, 0x75):
            vals = pops(1)                         # DELTAP/C
            if vals is None:
                return None
            v = effval(vals[0])
            if not isinstance(v, int) or v < 0 \
                    or pops(2 * v) is None:
                return None
        elif opc in _RAW_FIXED_EFFECT:
            npop, npush = _RAW_FIXED_EFFECT[opc]
            if pops(npop) is None:
                return None
            if opc in _splan._ML_ROUND_MODES:
                round_mode = _splan._ML_ROUND_MODES[opc]
            elif opc in (0x76, 0x77):              # SROUND/S45ROUND
                round_mode = None
            stack.extend([unknown] * npush)
        else:
            return None         # loop 個数依存命令等
    if frames:
        return None
    return frozenset(types), frozenset(slots)


def _scan_global_writes(node, globals_declared, global_tapes,
                        writes, calls):
    """AST 中の大域書込みキーと呼出先を集める (round9、保守的)。

    局所影束縛と同名の大域への書込みも大域書込みとして数える
    (関係推論を見送る方向にだけ倒れる)。未知書込み raw・
    tz_* は任意スロットを書き得るため 'ALL' を入れる
    (WS[] 無しと証明できる raw は入れない。compiler23)。"""
    if isinstance(node, tuple):
        if node and isinstance(node[0], str):
            kind = node[0]
            if kind in ('assign', 'decl') and len(node) >= 2 \
                    and isinstance(node[1], str) \
                    and node[1] in globals_declared:
                writes.add(('global', node[1], None))
            elif kind in ('twrite', 'tcompound') and len(node) >= 2 \
                    and isinstance(node[1], str) \
                    and node[1] in global_tapes:
                writes.add(('gtape', node[1], None))
            elif kind == 'raw' and _is_unknown_raw(node):
                writes.add('ALL')
            elif kind == 'call' and len(node) >= 2 \
                    and isinstance(node[1], str):
                calls.add(node[1])
            elif kind == 'hcall' and len(node) >= 2 \
                    and isinstance(node[1], str) \
                    and node[1].startswith('tz_'):
                writes.add('ALL')
        for x in node:
            _scan_global_writes(x, globals_declared, global_tapes,
                                writes, calls)
    elif isinstance(node, list):
        for x in node:
            _scan_global_writes(x, globals_declared, global_tapes,
                                writes, calls)


def _fn_write_sets(program, globals_declared, global_tapes):
    """関数ごとの推移的大域書込みキー集合 (round9)。"""
    direct, call_graph = {}, {}
    for name, fn in program.functions.items():
        writes, calls = set(), set()
        _scan_global_writes(fn.get('body') if isinstance(fn, dict)
                            else None,
                            globals_declared, global_tapes,
                            writes, calls)
        direct[name] = writes
        call_graph[name] = calls
    result = {name: set(w) for name, w in direct.items()}
    changed = True
    while changed:
        changed = False
        for name, callees in call_graph.items():
            for callee in callees:
                add = result.get(callee, set()) - result[name]
                if add:
                    result[name] |= add
                    changed = True
    return result


def _outside_global_writes(program, globals_declared, global_tapes,
                           fn_writes):
    """prep 外 (グリフ・prep_call) で書かれ得る大域キー集合。"""
    writes, calls = set(), set()
    for gp in program.glyphs:
        _scan_global_writes(getattr(gp, 'scalar_stmts', None),
                            globals_declared, global_tapes,
                            writes, calls)
    for callee in calls:
        writes |= fn_writes.get(callee, set())
    if program.prep_call is not None and _is_seq(program.prep_call) \
            and len(program.prep_call) >= 1:
        writes |= fn_writes.get(program.prep_call[0], set())
    return writes


# compiler22: AST ノード単位の構造判定キャッシュ。ノードは
# 検証中に in-place 変更されない前提で、同一オブジェクトの
# 再走査を避ける (式結果キャッシュと同じ id 方式で、参照を
# 保持して id 再利用を防ぐ)。上限を超えたら丸ごと捨てる。
_CONTAINS_RETURN_CACHE: dict = {}
_MAY_WRITE_CACHE: dict = {}


def _contains_return(node) -> bool:
    if isinstance(node, (tuple, list)):
        hit = _CONTAINS_RETURN_CACHE.get(id(node))
        if hit is not None and hit[0] is node:
            return hit[1]
        if isinstance(node, tuple):
            result = bool(node) and node[0] in (
                'return', 'returnvoid') or any(
                    _contains_return(x) for x in node)
        else:
            result = any(_contains_return(x) for x in node)
        if len(_CONTAINS_RETURN_CACHE) >= 20000:
            _CONTAINS_RETURN_CACHE.clear()
        _CONTAINS_RETURN_CACHE[id(node)] = (node, result)
        return result
    return False


def _contains_raw_tz(node) -> bool:
    """未知書込み raw・tz_* を含むか (compiler23 で WS[] 無し
    と証明できる raw は含めない)。"""
    if isinstance(node, tuple):
        if node and (_is_unknown_raw(node) or (
                node[0] == 'hcall' and len(node) >= 2
                and isinstance(node[1], str)
                and node[1].startswith('tz_'))):
            return True
        return any(_contains_raw_tz(x) for x in node)
    if isinstance(node, list):
        return any(_contains_raw_tz(x) for x in node)
    return False


def _may_write_key(node, gkey, fn_writes, globals_declared,
                   global_tapes) -> bool:
    # compiler22: 同一ノード・同一大域集合・同一書込み集合に
    # 対する再走査を避ける。大域集合は内容で鍵に含め、
    # fn_writes は参照保持で同一性を確認する (構築後は
    # 変更されない)。
    cache_key = None
    if isinstance(node, (tuple, list)):
        cache_key = (id(node), gkey, id(fn_writes),
                     frozenset(globals_declared),
                     frozenset(global_tapes))
        hit = _MAY_WRITE_CACHE.get(cache_key)
        if hit is not None and hit[0] is node \
                and hit[1] is fn_writes:
            return hit[2]
    writes, calls = set(), set()
    _scan_global_writes(node, globals_declared, global_tapes,
                        writes, calls)
    result = 'ALL' in writes or gkey in writes or any(
        'ALL' in fn_writes.get(c, set())
        or gkey in fn_writes.get(c, set()) for c in calls)
    if cache_key is not None:
        if len(_MAY_WRITE_CACHE) >= 20000:
            _MAY_WRITE_CACHE.clear()
        _MAY_WRITE_CACHE[cache_key] = (node, fn_writes, result)
    return result


def _direct_write_value(st, gkey):
    """文が当該大域への直接書込みなら値ノード、でなければ None。"""
    if not isinstance(st, tuple) or len(st) < 3:
        return None
    if gkey[0] == 'global' and st[0] in ('assign', 'decl') \
            and st[1] == gkey[1]:
        return st[2]
    if gkey[0] == 'gtape' and st[0] == 'twrite' \
            and len(st) >= 4 and st[1] == gkey[1]:
        return st[3]
    if gkey[0] == 'gtape' and st[0] == 'tcompound' \
            and len(st) >= 5 and st[1] == gkey[1]:
        return st[4]
    return None


def _all_paths_write_ok(body, gkey, value_ok, fn_writes,
                        globals_declared, global_tapes) -> bool:
    """全実行経路で最終大域書込みが value_ok の値か (round10)。

    状態は bad (未書込み・他値書込み・上書きされ得る) / good
    (直近書込みが対象値) / returned_good / returned_bad。
    if/else の両枝で書く形は good になり、片枝のみ・書込み後
    上書き・書込み前 return・ループ内書込み (0回経路) は
    good にならない。無条件最終書込み (round9) もこの判定に
    含まれる。"""
    if not isinstance(body, list):
        return False

    def process_stmts(stmts, states):
        for st in stmts if isinstance(stmts, list) else []:
            nxt = set()
            for state in states:
                nxt |= process_stmt(st, state)
            states = nxt
            if not states:
                break
        return states

    def process_stmt(st, state):
        if state in ('returned_good', 'returned_bad'):
            return {state}      # return 後の文は到達不能
        if not isinstance(st, tuple) or not st:
            return {'bad'}
        value = _direct_write_value(st, gkey)
        if value is not None and st[0] == 'tcompound' \
                and st[3] not in ('+', '-'):
            # 乗除剰余等の複合代入は要素型と値型が一致しない
            # (gt *= p の p は int で要素は px であり得る)。
            return {'bad'}
        if value is not None:
            # 値式自体が当該大域を書き得る呼出を含む場合は、
            # 書込み値の型関係を主張しない (保守的)。
            if _may_write_key(value, gkey, fn_writes,
                              globals_declared, global_tapes):
                return {'bad'}
            return {'good'} if value_ok(value) else {'bad'}
        if st[0] == 'if' and len(st) == 4:
            base = 'bad' if _may_write_key(
                st[1], gkey, fn_writes, globals_declared,
                global_tapes) else state
            then_states = process_stmts(st[2], {base})
            else_states = process_stmts(st[3], {base}) \
                if st[3] is not None else {base}
            return then_states | else_states
        if st[0] in ('return', 'returnvoid'):
            return {'returned_good' if state == 'good'
                    else 'returned_bad'}
        if _may_write_key(st, gkey, fn_writes, globals_declared,
                          global_tapes) or _contains_return(st):
            return {'bad'}
        return {state}

    states = process_stmts(body, {'bad'})
    return bool(states) and states <= {'good', 'returned_good'}


def _value_has_param_origin(ctx, value, pname) -> bool:
    origins = set()
    for key in _type_source_keys(ctx, value):
        if _key_current(ctx, key):
            origins |= _origin_labels(ctx, key)
    return pname in origins


def _value_has_global_origin(ctx, value, src_key) -> bool:
    for key in _type_source_keys(ctx, value):
        if not _key_current(ctx, key):
            continue
        stack, seen = [key], {key}
        while stack:
            cur = stack.pop()
            if cur == src_key:
                return True
            for nb in ctx.alias.get(cur, ()):
                if nb not in seen and _key_current(ctx, nb):
                    seen.add(nb)
                    stack.append(nb)
    return False


def _value_part_equals_endpoint(ctx, value, endpoint, index,
                                writable, sig, forbidden, dst_gkey,
                                assign_counts, defs) -> bool:
    """値式の型が端点型と常に一致するか (到達定義で判定)。

    compiler11: 本体検証後の由来ラベルは書込み後の再代入で
    汚染され得るため (x=p; g=x; x=q で g=q と誤る)、到達定義
    がある場合は書込み値の part が端点との等式そのものかで
    判定する。"""
    if defs is None:
        return False
    defs['budget'] = [20000]
    part = _expr_type_possibilities(
        ctx, value, index, writable, sig=sig,
        forbidden=forbidden, dst_gkey=dst_gkey,
        assign_counts=assign_counts, defs=defs)
    return part is not None and part[0] == (endpoint,) \
        and set(part[1]) == {(ty, ty) for ty in _ALL_TYPES}


def _param_write_ok(body, pname, gkey, ctx, fn_writes,
                    globals_declared, global_tapes,
                    index=None, writable=None, sig=None,
                    forbidden=frozenset(), assign_counts=None,
                    defs=None) -> bool:
    """仮引数由来値の全経路最終大域書込みか (round9/10)。

    無条件最終書込みに加え、if/else 全経路で同じ仮引数由来値を
    書く形も、呼出後の大域型と仮引数型の一致を主張できる。
    片枝のみの条件付き書込み・書込み後の上書き・書込み前
    return は対象外 (残FAIL)。"""
    if defs is not None and index is not None \
            and pname in index:
        return _all_paths_write_ok(
            body, gkey,
            lambda value: _value_part_equals_endpoint(
                ctx, value, ('param', index[pname]), index,
                writable, sig, forbidden, gkey, assign_counts,
                defs),
            fn_writes, globals_declared, global_tapes)
    return _all_paths_write_ok(
        body, gkey,
        lambda value: _value_has_param_origin(ctx, value, pname),
        fn_writes, globals_declared, global_tapes)


# compiler8/10 (K05): 大域書込み・戻り値の最終値選言制約。
# round10 までは「同じ仮引数・大域由来値を全経路で書く」等式
# だけを伝播し、算術値 (g=p*q) や枝違いの値 (g=p / g=q)、
# 複数 return の値違いは未追跡だった。compiler8 で全経路で
# 最終値が定まる場合を、compiler10 で片枝のみ・書込み前
# return・ループ内書込み (最終値が呼出前値か書込み値か)・
# 上書きを挟む書込み・推移的呼出・局所算術結果経由まで、
# 経路ごとの最終値代替の和集合として呼出側へ伝播する。
# 呼出前値は呼出前大域端点 ('preglobal', 大域キー) として
# 区別し、呼出側では epoch 切断前のスナップショット一時変数
# へ結ぶ。最終値が追跡できない経路が残れば制約を作らない。
_ALL_TYPES = ('int', 'bool', 'funits', 'px', 'frames')


def _const_bool(node):
    """条件式が構文的に定数 bool なら True/False、でなければ None。"""
    if isinstance(node, tuple) and len(node) == 3 \
            and node[0] == 'lit' and node[2] == 'bool' \
            and node[1] in (0, 1):
        return bool(node[1])
    return None


def _alt_depth(alt):
    if alt[0] in ('compound', 'call', 'callret', 'val_in'):
        return 1 + _alt_depth(alt[-1])
    if alt[0] == 'fix':
        # compiler12: 不動点代替は深さ2として扱い、後続の
        # 変換適用で capped がテンプレート集合へ吸収する。
        return 2
    return 0


def _reads_key(node, gkey) -> bool:
    """式が当該大域スロット自体を読むか (自己参照書込み判定)。"""
    kind = 'var' if gkey[0] == 'global' else 'tread'
    if isinstance(node, tuple):
        if len(node) >= 2 and node[0] == kind and node[1] == gkey[1]:
            return True
        return any(_reads_key(x, gkey) for x in node)
    if isinstance(node, list):
        return any(_reads_key(x, gkey) for x in node)
    return False


def _call_node(node):
    """式がユーザー呼出そのものなら (関数名, 引数列)、でなければ None。"""
    if isinstance(node, tuple) and len(node) == 3 \
            and node[0] == 'call' and isinstance(node[1], str) \
            and isinstance(node[2], list):
        return node[1], node[2]
    return None


def _sig_has_endpoint(sig_constraints, callee, endpoint) -> bool:
    return any(endpoint in endpoints
               for endpoints, _poss
               in (sig_constraints or {}).get(callee) or ())


def _sig_uses_preglobal(sig_constraints, callee, result_ep,
                        gkey) -> bool:
    """result_ep を含む被呼出側制約が呼出前大域値に依存するか。"""
    return any(result_ep in endpoints
               and ('preglobal', gkey) in endpoints
               for endpoints, _poss
               in (sig_constraints or {}).get(callee) or ())


def _final_write_alternatives(body, gkey, params, fn_writes,
                              globals_declared, global_tapes,
                              sig_constraints, forbidden):
    """呼出後の大域最終値の代替集合 (compiler10)。

    戻り値は (代替タプル, id->ノード辞書) で、代替は
    ('old',) 呼出前値 / ('val', 値id) / ('val_in', 値id, 入力代替)
    自己参照値 / ('fixed', 型) 注釈確定 / ('compound', 演算,
    値id, 入力代替) tape 複合代入 / ('call', 関数名, 引数列id,
    入力代替) 推移的書込み。compiler12 では入れ子上限を超える
    代替を未知へ潰さず、変換テンプレート集合の閉包である
    ('fix', テンプレート集合, 基礎代替) へ弱める: 自己参照
    書込み・tape 複合代入・推移的呼出のループ繰り返しは、
    基礎代替とテンプレート適用の有限回反復の和集合として
    追跡する (実際の反復回数より広い弱い選言であり、
    誤拒否しない方向の近似)。最終値が追跡できない経路
    (未知書込み・raw・追跡不能な呼出等) が残る場合と、
    書込み代替が無い場合 (呼出前値のみ) は None を返す。
    片枝のみ・書込み前 return・ループ内書込みは呼出前値代替を
    残し、枝違い・上書きは経路ごとの最終代替を残す。未知代替は
    後続の無条件書込みで上書きされれば消える。"""
    if not isinstance(body, list) or gkey[1] in params:
        return None
    nodes: dict = {}

    def reg(node):
        nodes[id(node)] = node
        return id(node)

    def may_write(node):
        return _may_write_key(node, gkey, fn_writes,
                              globals_declared, global_tapes)

    def capped(alt):
        """入れ子上限超過を不動点代替へ弱める (compiler12)。

        代替の変換鎖 (外側から内側) をテンプレートとし、基礎
        代替からその有限回適用で届く値全体の閉包を表す。
        基礎が既に不動点代替なら、鎖をテンプレート集合へ
        加える: 鎖(閉包) は閉包(旧テンプレート∪{鎖}) に
        含まれるため弱める方向であり、同じ変換の再適用では
        集合が増えずループ解析が停止する。直線状の自己参照
        書込み列でも閉包は実際の最終値を含む弱い選言になる。
        """
        if _alt_depth(alt) <= 2:
            return alt
        chain = []
        cur = alt
        while cur[0] in ('compound', 'call', 'callret',
                         'val_in'):
            chain.append(cur[:-1])
            cur = cur[-1]
        template = tuple(chain)
        if cur[0] == 'fix':
            return ('fix', cur[1] | {template}, cur[2])
        return ('fix', frozenset({template}), cur)

    def call_alt(node, incoming, result=False):
        """呼出による最終値代替。追跡できなければ ('unknown',)。"""
        found = _call_node(node)
        if found is None:
            return ('unknown',)
        callee, args = found
        if callee in forbidden:
            return ('unknown',)
        if any(may_write(arg) for arg in args):
            return ('unknown',)
        if result:
            if not _sig_has_endpoint(sig_constraints, callee,
                                     ('return',)):
                return ('unknown',)
            # compiler11: 被呼出側制約が呼出前大域値に依存しない
            # 場合、入力代替は結果に影響しないため正規化する。
            # ループ条件式の呼出等で代替項が際限なく入れ子化して
            # 不動点に届かない形を閉じる。
            if not _sig_uses_preglobal(sig_constraints, callee,
                                       ('return',), gkey):
                incoming = ('old',)
            return capped(('callret', callee, reg(args), incoming))
        if not may_write(node):
            return incoming
        if not _sig_has_endpoint(sig_constraints, callee,
                                 ('global', gkey)):
            return ('unknown',)
        if not _sig_uses_preglobal(sig_constraints, callee,
                                   ('global', gkey), gkey):
            incoming = ('old',)
        return capped(('call', callee, reg(args), incoming))

    def expr_effect(node, incoming):
        """式評価の副作用で大域がどうなるか (値自体は捨てる)。"""
        if _call_node(node) is not None:
            return call_alt(node, incoming)
        if may_write(node):
            return ('unknown',)
        return incoming

    def write_alt(st, value, incoming):
        if st[0] == 'tcompound':
            if may_write(value):
                return ('unknown',)
            return capped(('compound', st[3], reg(value), incoming))
        if _call_node(value) is not None:
            # g = f(...) は呼出中の書込みを戻り値で上書きする。
            return call_alt(value, incoming, result=True)
        if may_write(value):
            return ('unknown',)
        if st[0] == 'decl' and len(st) == 4 \
                and st[3] in _SCALAR_TYPES:
            return ('fixed', st[3])
        if _reads_key(value, gkey):
            return capped(('val_in', reg(value), incoming))
        return ('val', reg(value))

    def process_stmts(stmts, states):
        """文列を処理し {信号: 代替集合} を返す。

        信号は normal / break / continue / return。"""
        out: dict = {'normal': set(states)}
        for st in stmts if isinstance(stmts, list) else []:
            nxt: dict = {sig: set(v) for sig, v in out.items()
                         if sig != 'normal'}
            for state in out.get('normal', ()):
                for sig, alts in process_stmt(st, state).items():
                    nxt.setdefault(sig, set()).update(alts)
            out = {sig: v for sig, v in nxt.items() if v}
            if 'normal' not in out:
                break
        return out

    def process_loop(cond, loop_body, step, states):
        const = _const_bool(cond)
        if const is False:
            # 条件は1回だけ評価される。
            return {'normal': {expr_effect(cond, s) for s in states}}
        head = set(states)
        exits: set = set()
        returns: set = set()
        for _ in range(64):
            entry = {expr_effect(cond, s) for s in head}
            if const is not True:
                exits |= entry
            result = process_stmts(loop_body, entry)
            exits |= result.get('break', set())
            returns |= result.get('return', set())
            again = result.get('normal', set()) \
                | result.get('continue', set())
            if step is not None and again:
                stepped = process_stmts([step], again)
                returns |= stepped.get('return', set())
                again = stepped.get('normal', set())
            if again <= head:
                break
            head |= again
            if len(head) > 64:
                return {'normal': {('unknown',)},
                        'return': returns}
        else:
            return {'normal': {('unknown',)}, 'return': returns}
        out = {}
        if exits:
            out['normal'] = exits
        if returns:
            out['return'] = returns
        return out or {'normal': {('unknown',)}}

    def process_stmt(st, state):
        if not isinstance(st, tuple) or not st:
            return {'normal': {('unknown',)}}
        value = _direct_write_value(st, gkey)
        if value is not None:
            if st[0] == 'twrite' and may_write(st[2]) \
                    and _reads_key(value, gkey):
                return {'normal': {('unknown',)}}
            return {'normal': {write_alt(st, value, state)}}
        kind = st[0]
        if kind == 'if' and len(st) == 4:
            base = expr_effect(st[1], state)
            const = _const_bool(st[1])
            if const is True:
                return process_stmts(st[2], {base})
            if const is False:
                return process_stmts(st[3], {base}) \
                    if st[3] is not None else {'normal': {base}}
            out: dict = {}
            for branch in (st[2], st[3]):
                result = process_stmts(branch, {base}) \
                    if branch is not None else {'normal': {base}}
                for sig, alts in result.items():
                    out.setdefault(sig, set()).update(alts)
            return out
        if kind == 'while' and len(st) == 3:
            return process_loop(st[1], st[2], None, {state})
        if kind == 'for' and len(st) == 5:
            init = process_stmts([st[1]], {state})
            out = {sig: set(v) for sig, v in init.items()
                   if sig != 'normal'}
            if init.get('normal'):
                result = process_loop(st[2], st[4], st[3],
                                      init['normal'])
                for sig, alts in result.items():
                    out.setdefault(sig, set()).update(alts)
            return out
        if kind in ('break', 'continue'):
            return {kind: {state}}
        if kind in ('return', 'returnvoid'):
            if kind == 'return' and len(st) == 2:
                return {'return': {expr_effect(st[1], state)}}
            return {'return': {state}}
        if kind == 'exprpop' and len(st) == 2:
            return {'normal': {expr_effect(st[1], state)}}
        if kind in ('decl', 'assign') and len(st) >= 3:
            return {'normal': {expr_effect(st[2], state)}}
        if kind in ('twrite', 'tcompound') and len(st) >= 4:
            # 当該大域 tape 以外への書込み。添字・値の副作用だけ見る。
            alt = expr_effect(st[2], state)
            val = st[3] if kind == 'twrite' else st[4]
            return {'normal': {expr_effect(val, alt)}}
        if kind == 'raw' and not _is_unknown_raw(st):
            # WS[] 無しと証明できる raw は最終値を変えない
            # (compiler23)。
            return {'normal': {state}}
        if kind == 'raw' and len(st) >= 2:
            # 書込み値の型由来が証明できる raw は、入力代替と
            # 型付き書込み代替の和集合として弱めて追跡する
            # (compiler25。スロット同一性は決め付けない)。
            may = _raw_may_write(st[1])
            if may is not None and may[0]:
                return {'normal': {state} | {
                    ('fixed', ty) for ty in may[0]}}
        if kind == 'raw' or may_write(st) or _contains_return(st):
            return {'normal': {('unknown',)}}
        return {'normal': {state}}

    result = process_stmts(body, {('old',)})
    alts: set = set()
    for sig in ('normal', 'return'):
        alts |= result.get(sig, set())
    if not alts or ('unknown',) in alts or alts == {('old',)}:
        return None
    return tuple(sorted(alts, key=repr)), nodes


def _return_alternatives(body, sig_constraints, forbidden):
    """全経路で返る値の代替集合 (compiler10)。

    代替は ('val', 値id) / ('callret', 関数名, 引数列id,
    ('old',))。落下経路・returnvoid・追跡不能な戻り値が
    あれば None。ループ内 return とループ後の return、
    片枝 return と合流後の return の値違いも代替として残す。"""
    if not isinstance(body, list) or not body:
        return None
    nodes: dict = {}

    def reg(node):
        nodes[id(node)] = node
        return id(node)

    def return_alt(value):
        found = _call_node(value)
        if found is not None:
            callee, args = found
            if callee in forbidden or not _sig_has_endpoint(
                    sig_constraints, callee, ('return',)):
                return ('unknown',)
            return ('callret', callee, reg(args), ('old',))
        return ('val', reg(value))

    def process_stmts(stmts, normal):
        """(通常落下するか, {信号: 代替集合}) を返す。"""
        out: dict = {}
        alive = normal
        for st in stmts if isinstance(stmts, list) else []:
            if not alive:
                break
            alive, result = process_stmt(st)
            for sig, alts in result.items():
                out.setdefault(sig, set()).update(alts)
        return alive, out

    def process_loop(cond, loop_body, step):
        const = _const_bool(cond)
        if const is False:
            return True, {}
        out: dict = {}
        for _ in range(64):
            alive, result = process_stmts(loop_body, True)
            for sig in ('return',):
                if result.get(sig):
                    out.setdefault(sig, set()).update(result[sig])
            broke = bool(result.get('break'))
            again = alive or bool(result.get('continue'))
            if step is not None and again:
                step_alive, step_result = process_stmts([step], True)
                if step_result.get('return'):
                    out.setdefault('return', set()).update(
                        step_result['return'])
                again = step_alive
            if broke:
                return True, out
            if const is True and not again:
                return False, out
            # ループ本体の戻り代替は反復で増えない (同じ文の値)。
            return const is not True, out
        return True, {'return': {('unknown',)}}

    def process_stmt(st):
        if not isinstance(st, tuple) or not st:
            return True, {'return': {('unknown',)}}
        kind = st[0]
        if kind == 'return' and len(st) == 2:
            return False, {'return': {return_alt(st[1])}}
        if kind == 'returnvoid':
            return False, {'return': {('unknown',)}}
        if kind == 'if' and len(st) == 4:
            const = _const_bool(st[1])
            if const is True:
                return process_stmts(st[2], True)
            if const is False:
                return process_stmts(st[3], True) \
                    if st[3] is not None else (True, {})
            out: dict = {}
            alive = False
            for branch in (st[2], st[3]):
                branch_alive, result = process_stmts(branch, True) \
                    if branch is not None else (True, {})
                alive = alive or branch_alive
                for sig, alts in result.items():
                    out.setdefault(sig, set()).update(alts)
            return alive, out
        if kind == 'while' and len(st) == 3:
            return process_loop(st[1], st[2], None)
        if kind == 'for' and len(st) == 5:
            alive, out = process_stmts([st[1]], True)
            if not alive:
                return False, out
            loop_alive, loop_out = process_loop(st[2], st[4], st[3])
            for sig, alts in loop_out.items():
                out.setdefault(sig, set()).update(alts)
            return loop_alive, out
        if kind in ('break', 'continue'):
            return False, {kind: {('val', reg(st))}}
        if _contains_return(st):
            return True, {'return': {('unknown',)}}
        return True, {}

    alive, result = process_stmts(body, True)
    alts = result.get('return', set())
    if alive or not alts or ('unknown',) in alts:
        return None
    return tuple(sorted(alts, key=repr)), nodes


def _free_part():
    """端点と無関係に任意の型であり得る part (弱める方向)。"""
    return (), tuple((ty,) for ty in _ALL_TYPES)


# compiler18: 代替和集合形式の保持上限。保持・消費とも代替
# ごとの処理であり、作業量は代替数・総可能性数と
# 端点数×代替数に比例する (端点全体への展開は消費側で
# 可能性数上限により別途打ち切る)。そのため端点数だけは
# 指数的爆発の要因にならず、16 から 32 へ広げても
# 代替64・総可能性16,384の上限が作業量を抑える。
# compiler20: 消費側のうち端点数に比例しない作業
# (最終値射影の自明判定・構築、遅延制約評価の変数対走査、
# 呼出側射影の見積り・自由展開) を意味論不変で抑えた上で
# 端点上限を 64 へ広げる。代替64・総可能性16,384は不変で、
# 端点×代替は高々4,096、射影制約は最大6端点・可能性
# 16,384件に抑えられる。
# compiler21: 上限だけを128へ広げると最終値射影の部分集合
# 列挙が組合せ的に増え (互いに素63枝ガード単発約71秒)、
# 実用を超える。作業量見積りの早期打ち切り・非自明部分
# 集合の当り集合生成・被覆貪欲の利得配分を意味論不変で
# 入れた上で端点・代替上限を128へ広げる (総可能性
# 16,384は不変。端点×代替は高々16,384、射影制約は最大
# 6端点・可能性16,384件のまま)。
# compiler22: 遅延制約評価の不変スキップ・同一列まとめと
# 大域書込み走査キャッシュを意味論不変で入れた上で端点・
# 代替上限を256へ広げる (総可能性16,384は不変。端点×代替
# は高々65,536、射影制約は最大6端点・可能性16,384件の
# まま。大きな形の推論時間は秒単位であり性能保証なし)。
_UNION_MAX_EPS = 256
_UNION_MAX_ALTS = 256
_UNION_MAX_POSS = 16384


def _is_union_part(part) -> bool:
    """代替和集合形式の part か (compiler17)。

    ``(端点列, ('union', 代替 part 列))`` の形で、代替
    part の和集合を端点全体へ展開せず保持する。各代替は
    その代替の可能性集合の上位集合であり、和集合も元の
    可能性集合の上位集合であるため、誤拒否しない方向の
    近似のままである。互いに素な枝が多く、射影すると
    横断集合を落として自明化する和集合で使う。"""
    return part is not None and isinstance(part[1], tuple) \
        and len(part[1]) == 2 and part[1][0] == 'union'


def _is_free_part(part) -> bool:
    if _is_union_part(part):
        return any(_is_free_part(alt) for alt in part[1][1])
    return part is not None and not part[0] \
        and len(part[1]) >= len(_ALL_TYPES)


def _part_result_types(part):
    """part の結果型集合 (和集合形式は代替ごとに集める)。"""
    if _is_union_part(part):
        types: set = set()
        for alt in part[1][1]:
            types.update(_part_result_types(alt))
        return types
    return {p[-1] for p in part[1]}


def _part_filtered(part, required):
    """結果型が required の行だけに絞った part。

    和集合形式は代替ごとに絞る (空になった代替は落ちる)。
    可能性が空の場合は空 part を返す。"""
    if _is_union_part(part):
        alts = []
        for alt in part[1][1]:
            kept = _part_filtered(alt, required)
            if kept[1]:
                alts.append(kept)
        if not alts:
            return (), ()
        if len(alts) == 1:
            return alts[0]
        return part[0], ('union', tuple(alts))
    kept = tuple(p for p in part[1] if p[-1] == required)
    return part[0], kept


def _endpoint_order_key(ep):
    """端点の正規順序 (仮引数・戻り値・呼出前大域・大域)。

    compiler13: 集合反復順や代替 id の割当てで射影候補の
    選択が揺れないよう、端点列はこの順序へ揃える。"""
    if ep[0] == 'param':
        return (0, ep[1], '')
    if ep[0] == 'return':
        return (1, 0, '')
    if ep[0] == 'preglobal':
        return (2, 0, str(ep[1]))
    if ep[0] == 'global':
        return (3, 0, str(ep[1]))
    return (4, 0, repr(ep))


# compiler13 (K05): 上限超過選言の射影弱化。可能性集合が
# 端点数・可能性数・作業量の上限を超える場合、自由 part や
# None へ潰して関係を全て捨てる代わりに、端点部分集合への
# 射影 (落とした端点は自由) へ弱める。射影は元の可能性集合
# の上位集合であり、後続の結合・和集合・シグネチャ代入でも
# 上位集合のまま伝播するため、誤拒否しない方向の近似である。
# 残す端点は、各代替 part へ少なくとも1つ触れる被覆と、
# part を丸ごと残す候補とを比べ、射影後の可能性密度
# (可能性数 / 全組合せ数) が最小のものを選ぶ。
def _materialize_part(part, cap=16384):
    """和集合形式 part を端点全体の可能性列へ展開する。

    展開行数が cap を超える場合は None (展開しない)。"""
    if not _is_union_part(part):
        return part
    from itertools import product
    eps = part[0]
    poss: set = set()
    for alt_eps, alt_poss in part[1][1]:
        present = [(eps.index(ep), i)
                   for i, ep in enumerate(alt_eps)]
        free_pos = [i for i, ep in enumerate(eps)
                    if ep not in alt_eps]
        for p in alt_poss:
            row = [None] * (len(eps) + 1)
            row[-1] = p[-1]
            for i, j in present:
                row[i] = p[j]
            for free in product(_ALL_TYPES,
                                repeat=len(free_pos)):
                for i, ty in zip(free_pos, free):
                    row[i] = ty
                poss.add(tuple(row))
                if len(poss) > cap:
                    return None
    if not poss:
        return (), ()
    if len(poss) >= 5 ** (len(eps) + 1):
        return _free_part()
    return eps, tuple(sorted(poss))


def _project_part(part, keep):
    """part を keep 端点へ射影する (落とした端点は自由)。"""
    eps, poss = part
    keep_set = set(keep)
    idx = [i for i, ep in enumerate(eps) if ep in keep_set]
    if len(idx) == len(eps):
        return part
    if _is_union_part(part):
        # 代替ごとに射影し、展開できる範囲では通常 part へ
        # 戻す (射影先が小さい消費側は行列を前提とする)。
        alts = [_project_part(alt, keep) for alt in poss[1]]
        alts = [alt for alt in alts if alt[1]]
        if not alts:
            return (), ()
        projected = (tuple(eps[i] for i in idx),
                     ('union', tuple(alts)))
        materialized = _materialize_part(projected)
        return materialized if materialized is not None \
            else projected
    if not idx:
        return (), tuple(sorted({(p[-1],) for p in poss}))
    from operator import itemgetter
    getter = itemgetter(*idx, len(eps))
    return tuple(eps[i] for i in idx), \
        tuple(sorted({getter(p) for p in poss}))


def _part_density(part) -> float:
    if not part[1]:
        return 0.0
    if _is_union_part(part):
        # 代替ごとの展開密度の和 (重なり分だけ過大な見積り)。
        return min(1.0, sum(_part_density(alt)
                            for alt in part[1][1]))
    return len(part[1]) / 5 ** (len(part[0]) + 1)


def _projected_union(parts, keep):
    """parts の和集合を keep 端点へ射影した part。

    各 part を先に射影してから自由端点を展開するため、元の
    和集合を構築せずに済む。自明 (全組合せ) なら自由 part。"""
    from itertools import product
    keep = tuple(keep)
    limit = 5 ** (len(keep) + 1)
    poss: set = set()
    seen: set = set()
    for part in parts:
        if not part[1]:
            continue
        proj = _project_part(part, keep)
        if proj in seen:
            continue
        seen.add(proj)
        present = [(keep.index(ep), i)
                   for i, ep in enumerate(proj[0])]
        free_pos = [i for i, ep in enumerate(keep)
                    if ep not in proj[0]]
        free_assigns = list(product(_ALL_TYPES,
                                     repeat=len(free_pos)))
        for p in proj[1]:
            row = [None] * (len(keep) + 1)
            row[-1] = p[-1]
            for i, j in present:
                row[i] = p[j]
            for free in free_assigns:
                for i, ty in zip(free_pos, free):
                    row[i] = ty
                poss.add(tuple(row))
                if len(poss) >= limit:
                    return _free_part()
    if not poss:
        return (), ()
    if len(poss) >= limit:
        return _free_part()
    return keep, tuple(sorted(poss))


def _keep_candidates(parts, eps, max_keep):
    """残す端点部分集合の候補列 (被覆貪欲・頻度・part 丸ごと)。

    被覆貪欲は、まだ触れていない part へ触れる端点を、
    part を完成させる端点より優先する: 代替ごとに少なく
    とも1端点を残す横断集合は、共通端点が無い枝違いでも
    結果型を制限し得るためである。"""
    eps = list(eps)
    max_keep = min(max_keep, len(eps))
    if max_keep <= 0:
        return [()]
    weights = [1.0 - _part_density(part) if part[1] else 0.0
               for part in parts]
    freq = {ep: 0.0 for ep in eps}
    for (part_eps, _poss), w in zip(parts, weights):
        for ep in part_eps:
            if ep in freq:
                freq[ep] += w / max(1, len(part_eps))
    order = {ep: i for i, ep in enumerate(eps)}
    # compiler20: part 端点集合は候補生成中不変のため先に
    # 求める (端点×part の内側で集合を組み直さない)。
    part_ep_sets = [set(part_eps) for part_eps, _poss in parts]

    def coverage_greedy(seed=()):
        keep = list(dict.fromkeys(
            ep for ep in seed if ep in freq))[:max_keep]
        while len(keep) < max_keep:
            keep_set = set(keep)
            # compiler21: 利得は part ごとに係数が決まるため、
            # 端点×part の走査ではなく part の端点へ配る。
            # 端点ごとの加算順は part 順のままであり、利得の
            # 値・同点時の選択は従来と同一である。係数は、
            # 未被覆 part へ触れる場合が w、part を完成させる
            # 場合 (被覆数が端点数-1) が 0.5w、それ以外が
            # 0.25w である。
            gains: dict = {}
            for part_eps, w in zip(part_ep_sets, weights):
                if not w or not part_eps:
                    continue
                hit = len(keep_set & part_eps)
                if not hit:
                    coeff = w
                elif hit == len(part_eps) - 1:
                    coeff = 0.5 * w
                else:
                    coeff = 0.25 * w
                for ep in part_eps:
                    if ep not in keep_set:
                        gains[ep] = gains.get(ep, 0.0) + coeff
            best = None
            best_key = None
            for ep in eps:
                if ep in keep_set:
                    continue
                key = (gains.get(ep, 0.0), freq[ep],
                       -order[ep])
                if best_key is None or key > best_key:
                    best, best_key = ep, key
            keep.append(best)
        return tuple(ep for ep in eps if ep in set(keep))

    candidates: list = []

    def add(keep):
        keep = tuple(ep for ep in eps if ep in set(keep))
        if keep and keep not in candidates:
            candidates.append(keep)

    add(coverage_greedy())
    add(tuple(sorted(eps,
                     key=lambda ep: (-freq[ep], order[ep])
                     )[:max_keep]))
    for part_eps, _poss in parts:
        if len(candidates) >= 14:
            break
        add(coverage_greedy(part_eps[:max_keep]))
    return candidates


_PROJECTED_UNION_CACHE: dict = {}


def _best_projected_union(parts, eps, max_keep=5):
    """上限超過した和集合の射影弱化 (密度最小の候補)。

    推論ラウンドを跨いで同じ part 群が再評価されるため、
    結果を小さなキャッシュへ保持する (part は不変タプル)。"""
    parts = [p for p in parts if p[1]]
    if not parts:
        return (), ()
    if len(eps) <= max_keep:
        return _projected_union(parts, tuple(eps))
    cache_key = (tuple(parts), tuple(eps), max_keep)
    hit = _PROJECTED_UNION_CACHE.get(cache_key)
    if hit is not None:
        return hit
    candidates = _keep_candidates(parts, eps, max_keep)
    total_poss = sum(len(p[1]) for p in parts)
    # 候補評価は射影後の展開行数が支配的であり、part 数と
    # 保持端点数から見積もって評価候補数を絞る (被覆貪欲と
    # 頻度候補は常に対象に残す)。
    expand_est = len(parts) * 5 ** (max_keep + 1)
    if total_poss > 30000 or len(parts) > 24 \
            or expand_est > 90000:
        candidates = candidates[:3]
    elif total_poss > 8000 or expand_est > 45000:
        candidates = candidates[:6]
    best = None
    best_key = None
    for keep in candidates:
        part = _projected_union(parts, keep)
        if _is_free_part(part):
            continue
        key = (_part_density(part), -len(part[0]))
        if best_key is None or key < best_key:
            best, best_key = part, key
    result = best if best is not None else _free_part()
    if len(_PROJECTED_UNION_CACHE) >= 128:
        _PROJECTED_UNION_CACHE.clear()
    _PROJECTED_UNION_CACHE[cache_key] = result
    return result


def _combine_poss_inner(parts, result_fn, work_cap=600000,
                        result_eq=False):
    """結合の本体。共有端点でハッシュ結合し作業量を抑える。

    result_eq の場合は部分結果型が全て一致する組合せだけを
    残す (結果一致結合の途中剪定であり、最終結果は同じ)。"""
    all_eps = sorted(
        {ep for part_eps, _poss in parts for ep in part_eps},
        key=_endpoint_order_key)
    eps: list = []
    assigns = [((), ())]
    work = 0
    for part_eps, part_poss in parts:
        shared_old = [eps.index(ep) for ep in part_eps
                      if ep in eps]
        shared_new = [i for i, ep in enumerate(part_eps)
                      if ep in eps]
        groups: dict = {}
        for poss in part_poss:
            key = tuple(poss[j] for j in shared_new)
            groups.setdefault(key, []).append(poss)
        new_eps = [ep for ep in all_eps
                   if ep in eps or ep in part_eps]
        old_pos = [new_eps.index(ep) for ep in eps]
        part_pos = [new_eps.index(ep) for ep in part_eps]
        nxt = []
        seen: set = set()
        for vals, results in assigns:
            key = tuple(vals[i] for i in shared_old)
            for poss in groups.get(key, ()):
                work += 1
                if work > work_cap:
                    return None
                if result_eq and results \
                        and poss[-1] != results[0]:
                    continue
                row = [None] * len(new_eps)
                for i, ty in zip(old_pos, vals):
                    row[i] = ty
                for i, ty in zip(part_pos, poss):
                    row[i] = ty
                new_results = results + (poss[-1],)
                dedup_key = (tuple(row), new_results)
                if dedup_key in seen:
                    continue
                seen.add(dedup_key)
                nxt.append(dedup_key)
                # compiler12: 代替端点5つの part (可能性
                # 10,505件) まで扱うため上限を広げる代わり、
                # 結合途中で早期に打ち切って作業量を抑える。
                if len(nxt) > 16384:
                    return None
        assigns = nxt
        eps = new_eps
        if not assigns:
            break
    poss = set()
    for vals, results in assigns:
        result = result_fn(results)
        if result is None:
            continue
        poss.add(vals + (result,))
    # 可能性が空の場合は上限超過 (None) と区別する: その
    # 代替・可能性タプルは端点型のどの割当てでも起こらない
    # ため、和集合・シグネチャ代入では単に落ちる。
    return tuple(eps), tuple(sorted(poss))


def _combine_poss(parts, result_fn, result_eq=False):
    """部分式の可能性集合を結合する。

    parts は (端点列, 可能性列) の列で、可能性は端点型に
    部分結果型を末尾へ付けたタプル。result_fn は部分結果型の
    タプルから全体結果型 (不認可なら None) を返す。戻り値は
    (端点列, 可能性列) で可能性の末尾が全体結果型。端点が
    重なる部分同士は型が一致する組合せだけを残す。
    compiler13: 可能性数・作業量の上限を超える場合は None
    へ潰さず、入力 part を端点部分集合へ射影してから結合
    した弱い part を返す (射影は上位集合への弱化であり、
    結合後も元の結合結果の射影の上位集合になる)。
    compiler17: 和集合形式 part は代替ごとに分配して結合し、
    結果の和集合を取る (代替の組合せ数が上限を超える場合は
    射影弱化へ倒す)。"""
    if any(_is_union_part(p) for p in parts):
        from itertools import product
        choices = [p[1][1] if _is_union_part(p) else (p,)
                   for p in parts]
        combos = 1
        for choice in choices:
            combos *= len(choice)
        if combos <= 128:
            results = [_combine_poss(list(combo), result_fn,
                                     result_eq=result_eq)
                       for combo in product(*choices)]
            return _union_parts(results)
        parts = [_best_projected_union(list(p[1][1]),
                                       list(p[0]))
                 if _is_union_part(p) else p for p in parts]
    eps = sorted(
        {ep for part_eps, _poss in parts for ep in part_eps},
        key=_endpoint_order_key)
    if not eps:
        return _free_part()
    total_poss = sum(len(p[1]) for p in parts)
    # 大きな多 part 結合 (選言制約列の連言等) は厳密結合を
    # 試す前に射影弱化へ倒す: 厳密結合は上限超過で捨てられ
    # ることが多く、その作業が支配的になるためである。
    if len(parts) < 3 or (len(eps) <= 6
                          and total_poss <= 12000):
        part = _combine_poss_inner(parts, result_fn,
                                   result_eq=result_eq)
        if part is not None:
            return part
    for max_keep in (5, 4, 3, 2, 1):
        if max_keep >= len(eps):
            continue
        candidates = _keep_candidates(parts, eps, max_keep)
        if total_poss > 8000:
            candidates = candidates[:2]
        else:
            candidates = candidates[:6]
        best = None
        best_key = None
        for keep in candidates:
            combined = _combine_poss_inner(
                [_project_part(p, keep) for p in parts],
                result_fn, work_cap=250000,
                result_eq=result_eq)
            if combined is None or _is_free_part(combined):
                continue
            key = (_part_density(combined), -len(combined[0]))
            if best_key is None or key < best_key:
                best, best_key = combined, key
        if best is not None:
            return best
    return _free_part()


def _union_parts(parts):
    """part 群の和集合 (代替のいずれか)。

    自由 part を含む和集合は端点と無関係に任意型になるため
    自由 part へ潰す。可能性が空の part (起こらない代替・
    不動点反復の底) は和集合から落ちる。compiler13:
    端点数・可能性数・作業量の上限を超える場合は自由 part
    へ潰さず、端点部分集合への射影和集合へ弱める。
    compiler17: 代替 part の総可能性数・端点数が上限内なら
    射影せず和集合形式のまま保持する (互いに素な枝の
    横断集合を落とさない)。上限を超える場合は従来の
    射影弱化へ倒す。"""
    parts = [p for p in parts if p is not None and p[1]]
    if not parts:
        return (), ()
    if any(_is_free_part(p) for p in parts):
        return _free_part()
    # 和集合形式の入力は代替へ平坦化する (入れ子にしない)。
    flat = []
    for part in parts:
        if _is_union_part(part):
            flat.extend(part[1][1])
        else:
            flat.append(part)
    uniq = []
    for part in flat:
        if part[1] and part not in uniq:
            uniq.append(part)
    if not uniq:
        return (), ()
    uniq.sort(key=lambda part: (part[0], part[1]))
    eps = sorted(
        {ep for part_eps, _poss in uniq for ep in part_eps},
        key=_endpoint_order_key)

    def overflow():
        if len(eps) <= _UNION_MAX_EPS \
                and len(uniq) <= _UNION_MAX_ALTS \
                and sum(len(p[1]) for p in uniq) \
                <= _UNION_MAX_POSS:
            return tuple(eps), ('union', tuple(uniq))
        return _best_projected_union(uniq, eps)

    if len(eps) > 7:
        return overflow()
    work = 0
    for part_eps, part_poss in uniq:
        work += len(part_poss) * 5 ** (len(eps) - len(part_eps))
        if work > 200000:
            return overflow()
    from itertools import product
    poss: set = set()
    for part_eps, part_poss in uniq:
        present = [(eps.index(ep), i)
                   for i, ep in enumerate(part_eps)]
        free_pos = [i for i, ep in enumerate(eps)
                    if ep not in part_eps]
        if not free_pos and [i for i, _j in present] == \
                list(range(len(eps))):
            poss.update(part_poss)
            if len(poss) > 16384:
                return overflow()
            continue
        free_assigns = list(product(_ALL_TYPES,
                                     repeat=len(free_pos)))
        for p in part_poss:
            row = [None] * (len(eps) + 1)
            row[-1] = p[-1]
            for i, j in present:
                row[i] = p[j]
            for free in free_assigns:
                for i, ty in zip(free_pos, free):
                    row[i] = ty
                poss.add(tuple(row))
                if len(poss) > 16384:
                    return overflow()
    if not poss or len(poss) >= 5 ** (len(eps) + 1):
        return _free_part()
    return tuple(eps), tuple(sorted(poss))


def _alts_part(alts):
    """代替端点のいずれかと結果型が一致する part (compiler11)。

    代替が3〜5つの枝違いコピー等も、選ばれなかった端点を
    自由として追跡する (compiler12 で5つまで。可能性は
    10,505件で上限内)。compiler18: 6〜32個は端点全体へ
    展開せず、各代替端点との対角 part の和集合形式として
    保持する (展開した可能性集合と等しく、選ばれなかった
    端点は代替ごとに自由である)。compiler20 で64個まで、
    compiler21 で128個まで、compiler22 で256個まで広げ、
    257個以上は None。"""
    alts = sorted(set(alts), key=repr)
    if not alts or len(alts) > _UNION_MAX_EPS:
        return None
    if len(alts) > 5:
        diag = tuple((ty, ty) for ty in _ALL_TYPES)
        return tuple(alts), ('union', tuple(
            ((ep,), diag) for ep in alts))
    if len(alts) == 1:
        return (tuple(alts),
                tuple((ty, ty) for ty in _ALL_TYPES))
    poss = set()
    for alt in alts:
        others = [ep for ep in alts if ep != alt]
        free_assigns = [()]
        for _ep in others:
            free_assigns = [a + (ty,) for a in free_assigns
                            for ty in _ALL_TYPES]
        for ty in _ALL_TYPES:
            for free in free_assigns:
                assign = dict(zip(others, free))
                assign[alt] = ty
                poss.add(tuple(assign[ep] for ep in alts)
                         + (ty,))
    return tuple(alts), tuple(sorted(poss))


def _expr_type_possibilities(ctx, node, index, writable,
                             sig=None, forbidden=frozenset(),
                             dst_gkey=None, self_part=None,
                             assign_counts=None, depth=0,
                             defs=None, def_active=frozenset()):
    """式の型可能性 part。到達定義モードでは追跡不能な部分式を
    自由 part として弱め、残りの関係だけを保持する。"""
    part = _expr_type_possibilities_inner(
        ctx, node, index, writable, sig=sig, forbidden=forbidden,
        dst_gkey=dst_gkey, self_part=self_part,
        assign_counts=assign_counts, depth=depth, defs=defs,
        def_active=def_active)
    if part is None and defs is not None:
        return _free_part()
    return part


def _expr_type_possibilities_inner(ctx, node, index, writable,
                             sig=None, forbidden=frozenset(),
                             dst_gkey=None, self_part=None,
                             assign_counts=None, depth=0,
                             defs=None, def_active=frozenset()):
    """式の結果型と仮引数・書かない大域端点の可能性集合。

    戻り値は (端点列, 可能性列) で可能性の末尾が結果型。
    追跡できない式 (未知局所・注釈なし lit 等) は None を返し、
    制約自体を作らない (残FAIL)。ユーザー呼出は選言シグネチャの
    戻り値制約があれば実引数へ代入して追跡する (compiler10。
    再帰呼出は forbidden で除く)。単一代入の局所算術結果
    (x=p*q; g=x) は本体の遅延制約を射影して追跡する。
    compiler11 では到達定義 (defs) がある場合、読出し位置へ
    到達し得る代入右辺の和集合を優先する: 再代入・分岐内・
    ループ内の局所代入、仮引数再代入、中間大域・tape 経由も
    読出し時点の定義だけを見るため、書込み後の再代入や
    分岐合流後の epoch と混同しない。到達定義が自由 part
    になる場合だけ従来の等式成分・遅延制約射影へ戻る
    (未知書込み raw/tz 本体では epoch が保証できないため戻らない)。
    変数・tape 読出し
    の端点は、値コピー等式で結ばれた仮引数ラベルと書かない
    大域スロットの「いずれか」として扱う: 枝違いコピー
    (x=p / x=q) では最終値型はどちらか一方であり、等式として
    扱うより弱いが誤拒否しない。スロットの確定型そのものは
    使わない (再代入・分岐合流後の型を呼出前型と混同しない)。"""
    if not isinstance(node, tuple) or not node:
        return None

    def rec(child):
        return _expr_type_possibilities(
            ctx, child, index, writable, sig=sig,
            forbidden=forbidden, dst_gkey=dst_gkey,
            self_part=self_part, assign_counts=assign_counts,
            depth=depth, defs=defs, def_active=def_active)

    kind = node[0]
    if kind == 'lit':
        if len(node) == 3 and node[2] in _SCALAR_TYPES:
            return (), ((node[2],),)
        return None
    if kind == 'ppem':
        return (), (('int',),)
    if kind == 'rcvt':
        return (), (('px',),)
    if kind in ('var', 'tread') and len(node) >= 2 \
            and isinstance(node[1], str):
        key = _var_key(ctx, node[1]) if kind == 'var' \
            else _tape_key(ctx, node[1])
        if dst_gkey is not None and key == dst_gkey \
                and self_part is not None:
            # 自己参照書込み (g=g+p 等) の現在値は入力代替。
            return self_part
        if defs is not None:
            def_part = _def_read_part(
                ctx, node, defs, index, writable, sig, forbidden,
                dst_gkey, self_part, assign_counts, depth,
                def_active)
            if def_part is not None \
                    and not _is_free_part(def_part):
                return def_part
            if defs.get('raw_tz'):
                # 未知書込み raw/tz 本体では本体検証後の等式
                # 成分・スロット型が読出し時点の値を表す保証が
                # ないため、到達定義
                # で追えない読出しは自由 part に留める。
                return _free_part()
        if not _key_current(ctx, key):
            return None
        alts = [('param', index[pname])
                for pname in _origin_labels(ctx, key)
                if pname in index]
        # 等式成分内の書かない大域スロットも代替端点になる。
        stack, seen = [key], {key}
        while stack:
            cur = stack.pop()
            if cur[0] in ('global', 'gtape') \
                    and not writable(cur):
                ep = ('global', cur)
                if ep not in alts:
                    alts.append(ep)
            for nb in ctx.alias.get(cur, ()):
                if nb not in seen and _key_current(ctx, nb):
                    seen.add(nb)
                    stack.append(nb)
        # 代替端点が複数ある場合、選ばれなかった側は自由
        # (枝違いコピーで使われなかった側の型は最終値に
        # 影響しない)。compiler11 で3〜4つまで広げた。
        base = _alts_part(alts) if alts else None
        # compiler10: 単一代入の局所算術結果 (x=p*q; g=x) は
        # 本体の遅延制約から射影する。再代入がある局所は
        # 制約の epoch と書込み時点がずれるため対象外
        # (compiler11 の到達定義が上位で処理する)。
        local = _local_constraint_part(
            ctx, key, index, writable, assign_counts, depth) \
            if assign_counts is not None else None
        if base is not None and local is not None:
            return _combine_poss(
                [base, local],
                lambda r: r[0] if r[0] == r[1] else None)
        if local is not None or base is not None:
            return local if local is not None else base
        # 単一代入以下の局所・tape の確定スロット型 (注釈等)。
        if key[0] in ('local', 'tape') and assign_counts is not None \
                and assign_counts.get(key[1], (0, 0))[0] <= 1 \
                and assign_counts.get(key[1], (0, 0))[0] \
                == assign_counts.get(key[1], (0, 0))[1]:
            ty = _slot_type(ctx, key)
            if ty is not None:
                return (), ((ty,),)
        return None
    if kind == 'un' and len(node) == 3:
        inner = rec(node[2])
        if inner is None:
            return None
        if node[1] == '!':
            return _combine_poss(
                [inner],
                lambda r: 'bool' if r[0] == 'bool' else None)
        return _combine_poss(
            [inner],
            lambda r: r[0] if r[0] != 'bool' else None)
    if kind in ('and', 'or') and len(node) == 3:
        parts = [rec(node[i])
                 for i in (1, 2)]
        if any(p is None for p in parts):
            return None
        return _combine_poss(
            parts,
            lambda r: 'bool' if r == ('bool', 'bool') else None)
    if kind == 'bin' and len(node) == 4:
        parts = [rec(node[i])
                 for i in (2, 3)]
        if any(p is None for p in parts):
            return None
        op = node[1]
        if op in ('+', '-'):
            return _combine_poss(
                parts,
                lambda r: r[0] if r[0] == r[1]
                and r[0] != 'bool' else None)
        if op in _COMPARE_OPS:
            return _combine_poss(
                parts,
                lambda r: 'bool' if r[0] == r[1] else None)
        if op in ('&', '|', '^', '<<', '>>'):
            return _combine_poss(
                parts,
                lambda r: 'int' if r == ('int', 'int') else None)
        if op in ('*', '/', '%'):
            return _combine_poss(
                parts, lambda r: _arith_result(op, r[0], r[1]))
        return None
    if kind == 'cast' and len(node) == 3 \
            and node[1] in _CAST_LEGACY_TYPES:
        in_ty, out_ty = _CAST_LEGACY_TYPES[node[1]]
        inner = rec(node[2])
        if inner is None:
            return (), ((out_ty,),)
        return _combine_poss(
            [inner],
            lambda r: out_ty if r[0] == in_ty else None)
    if kind == 'cast2' and len(node) in (3, 4) \
            and node[1] in _SCALAR_TYPES:
        target = node[1]
        ity = node[3] if len(node) == 4 else \
            ('funits' if target == 'px' else 'px')
        inner = rec(node[2])
        if inner is None:
            return (), ((target,),)
        return _combine_poss(
            [inner],
            lambda r: target if r[0] == ity else None)
    if kind == 'hcall' and len(node) == 3 \
            and isinstance(node[2], list):
        name, args = node[1], node[2]
        if name in _HCALL_ARITH and len(args) == 2:
            parts = [rec(a)
                     for a in args]
            if any(p is None for p in parts):
                return None
            op = _HCALL_ARITH[name]
            return _combine_poss(
                parts, lambda r: _arith_result(op, r[0], r[1]))
        if name == 'mod_mul_div' and len(args) == 3:
            parts = [rec(a)
                     for a in args]
            if any(p is None for p in parts):
                return None
            return _combine_poss(
                parts,
                lambda r: r[0] if r[0] != 'bool'
                and r[1:] == ('int', 'int') else None)
        if name == 'lerp32' and len(args) == 4:
            parts = [rec(a)
                     for a in args]
            if any(p is None for p in parts):
                return None
            return _combine_poss(
                parts,
                lambda r: r[0] if r[0] == r[1]
                and r[0] != 'bool'
                and r[2:] == ('int', 'int') else None)
        return None
    if kind == 'call' and sig is not None and depth < 3:
        found = _call_node(node)
        if found is not None and found[0] not in forbidden:
            return _sig_part(
                ctx, found[0], found[1], ('return',), index,
                writable, sig, forbidden, dst_gkey, self_part,
                assign_counts, depth, defs=defs,
                def_active=def_active)
    return None


def _endpoint_alts_part(ctx, key, index, writable):
    """スロット値の代替端点 part (存在量化は自由 part)。"""
    alts = [('param', index[pname])
            for pname in _origin_labels(ctx, key)
            if pname in index]
    stack, seen = [key], {key}
    while stack:
        cur = stack.pop()
        if cur[0] in ('global', 'gtape') and not writable(cur):
            ep = ('global', cur)
            if ep not in alts:
                alts.append(ep)
        for nb in ctx.alias.get(cur, ()):
            if nb not in seen and _key_current(ctx, nb):
                seen.add(nb)
                stack.append(nb)
    part = _alts_part(alts)
    return part if part is not None else _free_part()


_JOIN_PARTS_CACHE: dict = {}


def _join_parts(parts):
    """全 part の結果型が一致する結合。

    推論ラウンドを跨いで同じ part 群が再結合されるため、
    結果を小さなキャッシュへ保持する。"""
    if not parts:
        return None
    if len(parts) == 1:
        return parts[0]
    cache_key = tuple(parts)
    hit = _JOIN_PARTS_CACHE.get(cache_key)
    if hit is not None:
        return hit
    result = _combine_poss(
        parts, lambda r: r[0] if len(set(r)) == 1 else None,
        result_eq=True)
    if len(_JOIN_PARTS_CACHE) >= 32:
        _JOIN_PARTS_CACHE.clear()
    _JOIN_PARTS_CACHE[cache_key] = result
    return result


def _joined_part(joined, eps, cap=16384):
    """結合済み行集合 {(割当て項目列, 結果型)} を part へ。

    compiler13: 展開後の可能性数が上限を超える場合は None
    へ潰さず、割当てに頻出する端点部分集合へ射影してから
    展開する (落とした端点は自由になる弱化)。"""
    from itertools import product
    eps = tuple(eps)
    scores = {ep: 0 for ep in eps}
    for items, _result in joined:
        for ep, _ty in items:
            if ep in scores:
                scores[ep] += 1
    ranked = sorted(eps, key=lambda ep: -scores[ep])
    keep_sizes = []
    if len(eps) <= 7:
        keep_sizes.append(len(eps))
    keep_sizes += [k for k in (5, 4, 3, 2, 1, 0)
                   if k < len(eps)]
    for max_keep in keep_sizes:
        keep_set = set(ranked[:max_keep])
        keep = tuple(ep for ep in eps if ep in keep_set)
        poss: set = set()
        overflow = False
        free_cache: dict = {}
        for items, result in joined:
            assign = {ep: ty for ep, ty in items
                      if ep in keep_set}
            free_pos = tuple(
                i for i, ep in enumerate(keep)
                if ep not in assign)
            free_assigns = free_cache.get(free_pos)
            if free_assigns is None:
                free_assigns = free_cache[free_pos] = list(
                    product(_ALL_TYPES, repeat=len(free_pos)))
            row = [assign.get(ep) for ep in keep] + [result]
            for free in free_assigns:
                for i, ty in zip(free_pos, free):
                    row[i] = ty
                poss.add(tuple(row))
                if len(poss) > cap:
                    overflow = True
                    break
            if overflow:
                break
        if overflow:
            continue
        if not poss:
            return (), ()
        if len(poss) >= 5 ** (len(keep) + 1):
            return _free_part()
        return keep, tuple(sorted(poss))
    return _free_part()



def _join_simple_endpoint_parts(endpoint_parts, poss, result_i):
    """端点 part が単純な場合の関係結合 (compiler13)。

    各端点 part の端点が最大1つの場合、制約行ごとに
    _combine_poss を呼ぶ代わりに、要求型ごとの選択肢を
    直接結合する。戻り値は (joined, eps) で、複雑な part
    がある場合は None (従来経路へ戻す)。"""
    if any(len(part_eps) > 1 or _is_union_part(part)
           for part in endpoint_parts
           for part_eps in (part[0],)):
        return None
    options = []
    eps: list = []
    for part_eps, part_poss in endpoint_parts:
        by_req: dict = {}
        for row in part_poss:
            by_req.setdefault(row[-1], [])
            choice = row[0] if part_eps else None
            if choice not in by_req[row[-1]]:
                by_req[row[-1]].append(choice)
        ep = part_eps[0] if part_eps else None
        if ep is not None and ep not in eps:
            eps.append(ep)
        options.append((ep, by_req))
    joined: set = set()
    for row in poss:
        assigns = [{}]
        for (ep, by_req), required in zip(options, row):
            choices = by_req.get(required)
            if not choices:
                assigns = []
                break
            if ep is None:
                continue
            nxt = []
            for assign in assigns:
                for ty in choices:
                    if assign.get(ep, ty) != ty:
                        continue
                    nxt.append({**assign, ep: ty})
            assigns = nxt
            if not assigns:
                break
        for assign in assigns:
            joined.add((tuple(sorted(assign.items())),
                        row[result_i]))
    return joined, eps


def _local_constraint_part(ctx, key, index, writable,
                           assign_counts, depth):
    """単一代入局所の遅延制約射影 (compiler10: x=p*q; g=x)。

    本体検証後に残る遅延制約のうち当該スロットを含むものを、
    仮引数・書かない大域端点へ射影する。再代入のある局所は
    制約 epoch と書込み時点がずれ得るため対象外とし、端点の
    無い変数は存在量化する (弱める方向のみ)。"""
    if depth >= 3 or key[0] not in ('local', 'tape') \
            or assign_counts.get(key[1], (0, 0)) != (1, 1):
        return None
    # 等式成分内の局所・一時変数を含む制約も射影できる
    # (x=f(p); g=x の呼出結果一時変数等)。大域スロットは
    # 呼出前後の epoch が混ざるため対象にしない。
    targets = {key}
    stack = [key]
    while stack:
        cur = stack.pop()
        for nb in ctx.alias.get(cur, ()):
            if nb not in targets and nb[0] in (
                    'local', 'tape', 'expr') \
                    and _key_current(ctx, nb):
                targets.add(nb)
                stack.append(nb)
    parts = []
    for _cid, vars_, poss in ctx.constraints:
        if not targets.intersection(vars_):
            continue
        var_parts = [
            ((), tuple((ty,) for ty in _ALL_TYPES))
            if var in targets else
            _endpoint_alts_part(ctx, var, index, writable)
            for var in vars_]
        key_i = next(i for i, var in enumerate(vars_)
                     if var in targets)
        if len(poss) > 2048:
            # compiler13: 大きな遅延制約は対象変数と端点へ
            # 結び付く変数だけへ射影してから処理する
            # (落とした変数は存在量化する弱化)。
            keep_idx = [key_i] + [
                i for i in range(len(vars_))
                if i != key_i
                and not _is_free_part(var_parts[i])][:4]
            if len(keep_idx) < len(vars_):
                poss = sorted({
                    tuple(row[i] for i in keep_idx)
                    for row in poss})
                vars_ = tuple(vars_[i] for i in keep_idx)
                var_parts = [var_parts[i] for i in keep_idx]
                key_i = keep_idx.index(key_i)
        simple = _join_simple_endpoint_parts(
            var_parts, poss, key_i)
        if simple is not None:
            joined, eps = simple
            if joined:
                parts.append(_joined_part(joined, eps))
            continue
        eps: list = []
        joined: set = set()
        for poss_tuple in poss:
            filtered = []
            for part, required in zip(var_parts, poss_tuple):
                kept_part = _part_filtered(part, required)
                if not kept_part[1]:
                    filtered = None
                    break
                filtered.append(kept_part)
            if filtered is None:
                continue
            combined = _combine_poss(
                filtered,
                lambda _r, ty=poss_tuple[key_i]: ty)
            if combined is not None:
                combined = _materialize_part(combined)
            if combined is None:
                # 展開上限超過は局所射影自体を諦める (弱化)。
                return None
            for ep in combined[0]:
                if ep not in eps:
                    eps.append(ep)
            for p in combined[1]:
                assign = dict(zip(combined[0], p))
                joined.add((tuple(sorted(assign.items())), p[-1]))
        if not joined:
            continue
        parts.append(_joined_part(joined, eps))
    if not parts:
        return None
    return _join_parts(parts)


_SIG_SUBST_CACHE: dict = {}


def _sig_part(ctx, callee, args, result_ep, index, writable, sig,
              forbidden, dst_gkey, incoming_part, assign_counts,
              depth, defs=None, def_active=frozenset()):
    """被呼出側選言シグネチャへ実引数等を代入した part。

    result_ep は最終値に対応する端点 (('return',) または
    ('global', 大域キー))。仮引数端点は実引数式の可能性へ、
    呼出前大域端点は入力代替 part へ、書かない大域端点は
    そのまま、追跡できない端点は存在量化へ置き換える。"""
    constraints = [(eps, poss) for eps, poss
                   in (sig or {}).get(callee) or ()
                   if result_ep in eps]
    if not constraints or depth >= 3:
        return None
    if any(_is_union_poss(poss) for _eps, poss in constraints):
        # compiler17: 和集合形式は最終値関係そのものであり、
        # 射影制約との結合は上限超過時の射影弱化で横断集合
        # を落とし得る。他制約を落とすのは弱める方向であり、
        # 和集合形式だけを代入して推移的呼出へ伝播する。
        constraints = [(eps, poss) for eps, poss in constraints
                       if _is_union_poss(poss)]
    def constraint_part(endpoints, poss):
        """単一制約へ実引数等を代入した part。

        追跡できない場合は None、可能性が空の場合は空 part。"""
        endpoint_parts = []
        for ep in endpoints:
            if ep == result_ep:
                endpoint_parts.append(
                    ((), tuple((ty,) for ty in _ALL_TYPES)))
            elif ep[0] == 'param':
                part = None
                if ep[1] < len(args):
                    part = _expr_type_possibilities(
                        ctx, args[ep[1]], index, writable, sig=sig,
                        forbidden=forbidden, dst_gkey=dst_gkey,
                        self_part=incoming_part,
                        assign_counts=assign_counts,
                        depth=depth + 1, defs=defs,
                        def_active=def_active)
                endpoint_parts.append(
                    part if part is not None else
                    ((), tuple((ty,) for ty in _ALL_TYPES)))
            elif ep[0] == 'preglobal' and ep[1] == dst_gkey \
                    and incoming_part is not None:
                endpoint_parts.append(incoming_part)
            elif ep[0] in ('global', 'preglobal') \
                    and not writable(ep[1]):
                endpoint_parts.append(
                    ((('global', ep[1]),),
                     tuple((ty, ty) for ty in _ALL_TYPES)))
            else:
                # 書込み大域の呼出後値・呼出前値等、最終値と
                # 関係を主張できない端点は存在量化する。
                endpoint_parts.append(
                    ((), tuple((ty,) for ty in _ALL_TYPES)))
        if len(poss) > 16384:
            # compiler13: 大きな被呼出側制約は最終値端点と
            # 実引数等へ結び付く端点だけへ射影してから代入
            # する (落とした端点は存在量化する弱化)。
            keep_idx = [endpoints.index(result_ep)] + [
                i for i, ep in enumerate(endpoints)
                if ep != result_ep
                and not _is_free_part(endpoint_parts[i])][:5]
            if len(keep_idx) < len(endpoints):
                poss = sorted({
                    tuple(row[i] for i in keep_idx)
                    for row in poss})
                endpoints = tuple(
                    endpoints[i] for i in keep_idx)
                endpoint_parts = [
                    endpoint_parts[i] for i in keep_idx]
        result_i = endpoints.index(result_ep)
        subst_key = (endpoints, poss, tuple(endpoint_parts),
                     result_ep)
        subst_hit = _SIG_SUBST_CACHE.get(subst_key)
        if subst_hit is not None:
            if not subst_hit[1]:
                return (), ()
            return subst_hit
        simple = _join_simple_endpoint_parts(
            endpoint_parts, poss, result_i)
        if simple is not None:
            joined, eps = simple
            if not joined:
                return (), ()
            subst_part = _joined_part(joined, eps)
            if len(_SIG_SUBST_CACHE) >= 64:
                _SIG_SUBST_CACHE.clear()
            _SIG_SUBST_CACHE[subst_key] = subst_part
            return subst_part
        eps: list = []
        joined: set = set()
        filtered_cache: dict = {}
        for poss_tuple in poss:
            filtered = []
            for part_i, (part, required) in enumerate(
                    zip(endpoint_parts, poss_tuple)):
                cache_key = (part_i, required)
                kept_part = filtered_cache.get(cache_key)
                if kept_part is None:
                    kept_part = _part_filtered(part, required)
                    filtered_cache[cache_key] = kept_part
                if not kept_part[1]:
                    filtered = None
                    break
                filtered.append(kept_part)
            if filtered is None:
                continue
            combined = _combine_poss(
                filtered,
                lambda _r, ty=poss_tuple[result_i]: ty)
            if combined is not None:
                combined = _materialize_part(combined)
            if combined is None:
                return None
            for ep in combined[0]:
                if ep not in eps:
                    eps.append(ep)
            for p in combined[1]:
                assign = dict(zip(combined[0], p))
                joined.add((tuple(sorted(assign.items())), p[-1]))
            if len(joined) > 16384:
                return None
        if not joined:
            # 実引数 part が空 (不動点反復の底・起こらない
            # 代替) なら結果も空であり、和集合では落ちる。
            return (), ()
        subst_part = _joined_part(joined, eps)
        if len(_SIG_SUBST_CACHE) >= 64:
            _SIG_SUBST_CACHE.clear()
        _SIG_SUBST_CACHE[subst_key] = subst_part
        return subst_part

    parts = []
    for endpoints, poss in constraints:
        if _is_union_poss(poss):
            # compiler17: 和集合形式は代替ごとに代入して
            # 結果 part の和集合を取る (代替を落とすと
            # 狭める方向になるため、追跡できない代替が
            # あれば全体を追跡不能とする)。
            alt_parts = []
            for alt_eps, alt_poss in poss[2]:
                sub = constraint_part(
                    tuple(alt_eps) + (result_ep,), alt_poss)
                if sub is None:
                    return None
                if sub[1]:
                    alt_parts.append(sub)
            if not alt_parts:
                return (), ()
            parts.append(_union_parts(alt_parts))
            continue
        part = constraint_part(endpoints, poss)
        if part is None:
            return None
        if not part[1]:
            return (), ()
        parts.append(part)
    return _join_parts(parts)

def _assign_counts(body):
    """本体中の名前ごとの (代入回数, 直下代入回数)。

    局所算術射影は、単一代入かつ本体直下の代入だけを対象に
    する (分岐・ループ内だけの代入は書込み時点と制約 epoch
    がずれ得るため対象外)。"""
    counts: dict = {}

    def walk(node, top):
        if isinstance(node, tuple):
            if len(node) >= 2 and node[0] in (
                    'decl', 'assign', 'twrite', 'tcompound') \
                    and isinstance(node[1], str):
                total, top_count = counts.get(node[1], (0, 0))
                counts[node[1]] = (total + 1,
                                   top_count + (1 if top else 0))
            for x in node:
                walk(x, False)
        elif isinstance(node, list):
            for x in node:
                walk(x, top)

    if isinstance(body, list):
        for st in body:
            walk(st, True)
    return counts


class _DefsAbort(Exception):
    pass


def _lit_index(node):
    """tape 添字が整数リテラルならその値、でなければ None。"""
    if isinstance(node, tuple) and len(node) in (2, 3) \
            and node[0] == 'lit' and isinstance(node[1], int) \
            and not isinstance(node[1], bool) \
            and (len(node) == 2 or node[2] == 'int'):
        return node[1]
    return None


def _reaching_defs(body, params, globals_declared, global_tapes,
                   fn_writes):
    """読出し位置ごとの到達定義 (compiler11)。

    各 var/tread 読出しについて、その位置へ到達し得る代入
    (初期値・代入文・呼出による大域書込み・未知書込み) の
    集合を求める。再代入・分岐内代入・ループ内代入・仮引数
    再代入・中間大域/tape 経由を、読出し時点の定義だけで
    評価できるようにするための解析であり、生成には使わない。
    未知書込み raw/tz_* は任意スロットの未知書込み、呼出は
    書込み大域/大域 tape の未知または呼出定義として扱う
    (局所・仮引数は呼出で変わらないという既存モデルに従う)。
    同一文内の呼出が書き得る大域の読出しには、評価順序に
    よらず未知定義も加える。形式不正・予算超過では None を
    返し、従来経路へ戻す。"""
    if not isinstance(body, list):
        return None
    params = tuple(params or ())
    globals_declared = set(globals_declared or ())
    global_tapes = set(global_tapes or ())
    fn_writes = fn_writes or {}
    tracked: set = set()
    stmt_count = [0]

    def scan_tracked(node):
        if isinstance(node, tuple):
            if node and isinstance(node[0], str):
                kind = node[0]
                if kind in ('var', 'decl', 'assign') \
                        and len(node) >= 2 \
                        and isinstance(node[1], str):
                    tracked.add(('var', node[1]))
                    if kind in ('decl', 'assign'):
                        stmt_count[0] += 1
                elif kind in ('tread', 'twrite', 'tcompound') \
                        and len(node) >= 3 \
                        and isinstance(node[1], str):
                    idx = _lit_index(node[2])
                    if idx is not None and node[1] in global_tapes:
                        tracked.add(('tape', node[1], idx))
                    else:
                        tracked.add(('tape_any', node[1]))
                    if kind != 'tread':
                        stmt_count[0] += 1
                elif kind in ('if', 'while', 'for', 'return',
                              'returnvoid', 'break', 'continue',
                              'raw', 'exprpop', 'tape'):
                    stmt_count[0] += 1
            for x in node:
                scan_tracked(x)
        elif isinstance(node, list):
            for x in node:
                scan_tracked(x)

    try:
        scan_tracked(body)
        sites: dict = {}
        reads: dict = {}
        budget = [20000 + 100 * stmt_count[0]]

        def read_key(node):
            if node[0] == 'var':
                return ('var', node[1])
            idx = _lit_index(node[2]) if len(node) >= 3 else None
            if idx is not None and node[1] in global_tapes:
                return ('tape', node[1], idx)
            return ('tape_any', node[1])

        def merge_states(states):
            out: dict = {}
            for state in states:
                for key, defs_set in state.items():
                    out[key] = out.get(key, frozenset()) | defs_set
            return out

        def expr_scan(exprs):
            """式群の読出し・呼出・tz と、呼出が書き得る状態キー。"""
            found_reads: list = []
            calls: list = []
            has_tz = [False]

            def walk(node):
                if isinstance(node, tuple):
                    if node and isinstance(node[0], str):
                        if node[0] in ('var', 'tread') \
                                and len(node) >= 2 \
                                and isinstance(node[1], str):
                            found_reads.append(node)
                        elif node[0] == 'call' and len(node) == 3 \
                                and isinstance(node[1], str) \
                                and isinstance(node[2], list):
                            calls.append(node)
                        elif node[0] == 'hcall' and len(node) >= 2 \
                                and isinstance(node[1], str) \
                                and node[1].startswith('tz_'):
                            has_tz[0] = True
                    for x in node:
                        walk(x)
                elif isinstance(node, list):
                    for x in node:
                        walk(x)

            for expr in exprs:
                walk(expr)
            written: dict = {}
            for call in calls:
                writes = fn_writes.get(call[1], set())
                keys = set()
                if 'ALL' in writes:
                    keys = {k for k in tracked
                            if (k[0] == 'var'
                                and k[1] in globals_declared
                                and k[1] not in params)
                            or k[0] in ('tape', 'tape_any')}
                else:
                    for gkey in writes:
                        if gkey[0] == 'global':
                            keys.add(('var', gkey[1]))
                        elif gkey[0] == 'gtape':
                            keys |= {k for k in tracked
                                     if k[0] in ('tape', 'tape_any')
                                     and k[1] == gkey[1]}
                for key in keys & tracked:
                    written.setdefault(key, {})[id(call)] = call
            return found_reads, calls, has_tz[0], written

        def record_reads(scan, state):
            found_reads, _calls, has_tz, written = scan
            for node in found_reads:
                key = read_key(node)
                defs_set = set(state.get(
                    key, frozenset({('init', key)})))
                if has_tz or key in written:
                    defs_set.add(('unknown', key))
                entry = reads.get(id(node))
                if entry is None or entry[0] is not node:
                    reads[id(node)] = [node, key, defs_set]
                else:
                    entry[2] |= defs_set

        def apply_effects(scan, state):
            _reads, _calls, has_tz, written = scan
            out = dict(state)
            if has_tz:
                for key in tracked:
                    out[key] = frozenset({('unknown', key)})
                return out
            for key, call_map in written.items():
                if len(call_map) == 1:
                    call = next(iter(call_map.values()))
                    if key[0] == 'var':
                        dst_gkey = ('global', key[1], None)
                    elif key[0] == 'tape':
                        dst_gkey = ('gtape', key[1], None)
                    else:
                        out[key] = frozenset({('unknown', key)})
                        continue
                    site_id = ('calldef', id(call), key)
                    site = sites.get(site_id)
                    if site is None:
                        site = sites[site_id] = {
                            'kind': 'call', 'callee': call[1],
                            'args': call[2], 'dst_gkey': dst_gkey,
                            'prev': set()}
                    site['prev'] |= set(state.get(
                        key, frozenset({('init', key)})))
                    out[key] = frozenset({site_id})
                else:
                    out[key] = frozenset({('unknown', key)})
            return out

        def eval_exprs(exprs, state):
            scan = expr_scan(exprs)
            record_reads(scan, state)
            return apply_effects(scan, state), scan

        def process_stmts(stmts, state):
            out: dict = {'normal': state}
            for st in stmts if isinstance(stmts, list) else []:
                if 'normal' not in out:
                    break
                nxt = {sig: s for sig, s in out.items()
                       if sig != 'normal'}
                for sig, s in process_stmt(
                        st, out['normal']).items():
                    nxt[sig] = merge_states(
                        [nxt[sig], s]) if sig in nxt else s
                out = nxt
            return out

        def process_loop(cond, loop_body, step, state):
            const = _const_bool(cond)
            if const is False:
                exit_state, _scan = eval_exprs([cond], state)
                return {'normal': exit_state}
            head = state
            breaks: list = []
            returns: list = []
            exit_state = None
            for _ in range(1000):
                cond_state, _scan = eval_exprs([cond], head)
                if const is not True:
                    exit_state = cond_state
                result = process_stmts(loop_body, cond_state)
                if 'break' in result:
                    breaks.append(result['break'])
                if 'return' in result:
                    returns.append(result['return'])
                back = [result[sig] for sig in ('normal', 'continue')
                        if sig in result]
                if step is not None and back:
                    stepped = process_stmts(
                        [step], merge_states(back))
                    if 'return' in stepped:
                        returns.append(stepped['return'])
                    back = [stepped[sig]
                            for sig in ('normal', 'break', 'continue')
                            if sig in stepped]
                if not back:
                    break
                new_head = merge_states([head] + back)
                if new_head == head:
                    break
                head = new_head
            else:
                raise _DefsAbort()
            out: dict = {}
            normal = breaks + ([exit_state]
                               if exit_state is not None else [])
            if normal:
                out['normal'] = merge_states(normal)
            if returns:
                out['return'] = merge_states(returns)
            return out or {'normal': {k: frozenset(
                {('unknown', k)}) for k in tracked}}

        def process_stmt(st, state):
            budget[0] -= 1
            if budget[0] < 0:
                raise _DefsAbort()
            if not isinstance(st, tuple) or not st \
                    or not isinstance(st[0], str):
                return {'normal': {k: frozenset(
                    {('unknown', k)}) for k in tracked}}
            kind = st[0]
            if kind in ('decl', 'assign') and len(st) >= 3 \
                    and isinstance(st[1], str):
                out, _scan = eval_exprs([st[2]], state)
                key = ('var', st[1])
                site_id = ('site', id(st))
                sites[site_id] = {
                    'kind': 'scalar', 'value': st[2],
                    'ann': st[3] if kind == 'decl' and len(st) == 4
                    and st[3] in _SCALAR_TYPES else None}
                out = dict(out)
                out[key] = frozenset({site_id})
                return {'normal': out}
            if kind in ('twrite', 'tcompound') and len(st) >= 4 \
                    and isinstance(st[1], str):
                value = st[3] if kind == 'twrite' else st[4] \
                    if len(st) >= 5 else None
                if value is None:
                    return {'normal': state}
                out, scan = eval_exprs([st[2], value], state)
                out = dict(out)
                idx = _lit_index(st[2])
                if idx is not None and st[1] in global_tapes:
                    key = ('tape', st[1], idx)
                    site_id = ('site', id(st))
                    site = sites.get(site_id)
                    if site is None:
                        site = sites[site_id] = {
                            'kind': kind, 'value': value,
                            'op': st[3] if kind == 'tcompound'
                            else None, 'prev': set()}
                    if kind == 'tcompound':
                        prev = set(out.get(
                            key, frozenset({('init', key)})))
                        if scan[2] or key in scan[3]:
                            prev.add(('unknown', key))
                        site['prev'] |= prev
                    out[key] = frozenset({site_id})
                else:
                    for key in tracked:
                        if key[0] in ('tape', 'tape_any') \
                                and key[1] == st[1]:
                            out[key] = frozenset(
                                {('unknown', key)})
                return {'normal': out}
            if kind == 'if' and len(st) == 4:
                base, _scan = eval_exprs([st[1]], state)
                const = _const_bool(st[1])
                if const is True:
                    return process_stmts(st[2], base)
                if const is False:
                    return process_stmts(st[3], base) \
                        if st[3] is not None else {'normal': base}
                out: dict = {}
                for branch in (st[2], st[3]):
                    result = process_stmts(branch, base) \
                        if branch is not None else {'normal': base}
                    for sig, s in result.items():
                        out[sig] = merge_states(
                            [out[sig], s]) if sig in out else s
                return out
            if kind == 'while' and len(st) == 3:
                return process_loop(st[1], st[2], None, state)
            if kind == 'for' and len(st) == 5:
                init = process_stmts([st[1]], state)
                out = {sig: s for sig, s in init.items()
                       if sig != 'normal'}
                if 'normal' in init:
                    result = process_loop(
                        st[2], st[4], st[3], init['normal'])
                    for sig, s in result.items():
                        out[sig] = merge_states(
                            [out[sig], s]) if sig in out else s
                return out
            if kind in ('break', 'continue', 'returnvoid'):
                return {kind if kind != 'returnvoid' else 'return':
                        state}
            if kind == 'return' and len(st) == 2:
                out, _scan = eval_exprs([st[1]], state)
                return {'return': out}
            if kind == 'exprpop' and len(st) == 2:
                out, _scan = eval_exprs([st[1]], state)
                return {'normal': out}
            if kind == 'raw':
                if not _is_unknown_raw(st):
                    # WS[] 無しと証明できる raw は到達定義を
                    # 変えない (compiler23)。
                    return {'normal': state}
                may = _raw_may_write(st[1]) if len(st) >= 2 \
                    else None
                if may is not None and may[0]:
                    # 型付き may-write (compiler25): 従来定義と
                    # raw 書込み定義の和集合として弱める。
                    return {'normal': {
                        k: state.get(
                            k, frozenset({('init', k)}))
                        | {('rawdef', k, may[0])}
                        for k in tracked}}
                return {'normal': {k: frozenset(
                    {('unknown', k)}) for k in tracked}}
            # tape 宣言・未知文等: 安全側に全て未知とする。
            return {'normal': {k: frozenset(
                {('unknown', k)}) for k in tracked}}

        initial = {key: frozenset({('init', key)})
                   for key in tracked}
        process_stmts(body, initial)
        return {'reads': reads, 'sites': sites, 'params': params,
                'globals': globals_declared,
                'global_tapes': global_tapes,
                'raw_tz': _contains_raw_tz(body),
                'budget': [0]}
    except Exception:
        return None


def _def_read_part(ctx, node, defs, index, writable, sig,
                   forbidden, dst_gkey, self_part, assign_counts,
                   depth, def_active):
    """読出し位置の到達定義の和集合 part (compiler11)。

    compiler12: 同一推論ラウンド内の再評価 (仮引数関係判定・
    最終値制約等) で大きな可能性集合の和集合を繰り返さない
    よう、循環反復中でない最上位読出しだけをキャッシュする。
    キャッシュは推論ラウンドごとに消去される。"""
    entry = defs.get('reads', {}).get(id(node))
    if entry is None or entry[0] is not node:
        return None
    cache = defs.setdefault('read_cache', {})
    cache_key = (id(node), dst_gkey, depth, forbidden,
                 self_part, id(sig))
    use_cache = not def_active and not defs.get('cycle_approx')
    if use_cache and cache_key in cache:
        return cache[cache_key]
    part = _union_parts([
        _def_alt_part(ctx, alt, defs, index, writable, sig,
                      forbidden, dst_gkey, self_part,
                      assign_counts, depth, def_active)
        for alt in sorted(entry[2], key=repr)])
    if use_cache and not defs.get('cycle_approx'):
        cache[cache_key] = part
    return part


def _def_alt_part(ctx, alt, defs, index, writable, sig, forbidden,
                  dst_gkey, self_part, assign_counts, depth,
                  def_active):
    """到達定義1件の part。追跡不能は自由 part (弱める方向)。"""
    if alt[0] == 'unknown':
        return _free_part()
    if alt[0] == 'rawdef':
        # 型付き may-write raw の書込み定義 (compiler25)。
        return (), tuple((ty,) for ty in sorted(alt[2]))
    if alt[0] == 'init':
        key = alt[1]
        if key[0] == 'var':
            name = key[1]
            if name in defs['params']:
                if name in index:
                    ep = ('param', index[name])
                    return (ep,), tuple(
                        (ty, ty) for ty in _ALL_TYPES)
                return _free_part()
            if name in defs['globals']:
                gkey = ('global', name, None)
                ep = ('preglobal', gkey) if writable(gkey) \
                    else ('global', gkey)
                return (ep,), tuple(
                    (ty, ty) for ty in _ALL_TYPES)
            return _free_part()
        if key[0] == 'tape':
            gkey = ('gtape', key[1], None)
            ep = ('preglobal', gkey) if writable(gkey) \
                else ('global', gkey)
            return (ep,), tuple((ty, ty) for ty in _ALL_TYPES)
        return _free_part()
    site = defs.get('sites', {}).get(alt)
    if site is None or len(def_active) >= 16:
        return _free_part()
    if alt in def_active:
        # compiler12: 循環する定義 (ループ内自己参照等) は、
        # 反復中の近似 part を返す。反復外では自由 part。
        hits = defs.setdefault('cycle_hits', {})
        hits[alt] = hits.get(alt, 0) + 1
        return defs.setdefault('cycle_approx', {}).get(
            alt, _free_part())

    def eval_site():
        budget = defs.setdefault('budget', [0])
        budget[0] -= 1
        if budget[0] < 0:
            return _free_part()
        active = def_active | {alt}

        def expr_part(value):
            return _expr_type_possibilities(
                ctx, value, index, writable, sig=sig,
                forbidden=forbidden, dst_gkey=dst_gkey,
                self_part=self_part, assign_counts=assign_counts,
                depth=depth, defs=defs, def_active=active)

        def prev_part():
            prev = site.get('prev', ())
            if not prev:
                return _free_part()
            return _union_parts([
                _def_alt_part(ctx, p, defs, index, writable, sig,
                              forbidden, dst_gkey, self_part,
                              assign_counts, depth, active)
                for p in sorted(prev, key=repr)])

        if site['kind'] in ('scalar', 'twrite'):
            part = expr_part(site['value'])
            ann = site.get('ann')
            if ann is not None:
                fixed = (), ((ann,),)
                joined = _join_parts([fixed, part]) \
                    if part is not None else None
                return joined if joined is not None \
                    and joined[1] else fixed
            return part if part is not None else _free_part()
        if site['kind'] == 'tcompound':
            incoming = prev_part()
            operand = expr_part(site['value'])
            op = site['op']
            if op in ('+', '-'):
                part = _combine_poss(
                    [incoming, operand],
                    lambda r: r[0] if r[0] == r[1]
                    and r[0] != 'bool' else None)
            elif op in ('*', '/', '%'):
                part = _combine_poss(
                    [incoming, operand],
                    lambda r: _arith_result(op, r[0], r[1]))
            elif op in ('&', '|', '^', '<<', '>>'):
                part = _combine_poss(
                    [incoming, operand],
                    lambda r: 'int' if r == ('int', 'int')
                    else None)
            else:
                part = None
            return part if part is not None else _free_part()
        if site['kind'] == 'call':
            if site['callee'] in forbidden or sig is None:
                return _free_part()
            part = _sig_part(
                ctx, site['callee'], site['args'],
                ('global', site['dst_gkey']), index, writable,
                sig, forbidden, site['dst_gkey'], prev_part(),
                assign_counts, depth, defs=defs,
                def_active=active)
            return part if part is not None else _free_part()
        return _free_part()

    hits = defs.setdefault('cycle_hits', {})
    hits_before = hits.get(alt, 0)
    part = eval_site()
    if hits.get(alt, 0) == hits_before:
        return part
    # compiler12: 定義が自分自身へ循環する場合 (中間大域・
    # tape・局所のループ内自己参照書込み等) は、空の可能性
    # 集合を底として単調反復し、不動点 part を求める。各反復
    # は実際の有限回反復で届く可能性の和集合であり、不動点は
    # 全反復回数を覆う。収束しない・自由 part へ潰れる場合
    # は、循環を自由 part として評価した初回結果へ戻す
    # (どちらも弱める方向であり誤拒否しない)。
    approx_map = defs.setdefault('cycle_approx', {})
    approx: tuple = ((), ())
    for _ in range(24):
        approx_map[alt] = approx
        iterated = eval_site()
        if iterated is None or _is_free_part(iterated):
            approx = _free_part()
            break
        merged = _union_parts([approx, iterated])
        if merged == approx:
            break
        approx = merged
        if _is_free_part(approx):
            break
    else:
        approx = _free_part()
    approx_map.pop(alt, None)
    if approx[1] and not _is_free_part(approx):
        return approx
    return part


_FINAL_SELECTED_CACHE: dict = {}


def _final_value_constraints(ctx, alternatives, nodes, dst_ep, index,
                             writable, sig, forbidden,
                             assign_counts, defs=None):
    """最終値代替集合から選言制約の列を作る (compiler12)。

    dst_ep は最終値の端点 (大域キー端点または ('return',))。
    各代替の可能性の和集合を取り、その代替で使われない端点は
    自由とする。追跡できない代替が1つでもあれば空列
    (制約を作らない)。到達定義モードでは追跡不能な代替は
    自由 part として和集合を自明化するため、同じく空列になる。

    端点数が6以下で可能性が上限内なら従来どおり単一制約を
    返す。端点7つ以上・可能性超過の場合は、最終値端点を含む
    端点部分集合への射影制約の列を返す。各射影は元の選言の
    弱化であり、その連言も弱化であるため誤拒否しない
    (代替端点5つ以上の算術書込み等を部分的に追跡する)。
    compiler13: 全部分集合の構築が作業量上限を超える場合は
    部分集合を小さくする代わりに、最大6端点の部分集合を
    代替 part の被覆で順位付けし、構築予算内で密度の小さい
    射影制約を選んで返す (代替6つ以上の条件書込み等)。
    compiler17: 射影制約のどれもが代替 part の少なくとも
    1つと端点を共有しない場合は、代替 part 列を展開せず
    和集合形式の制約を追加する (互いに素な枝の横断集合が
    射影上限を超える形。総可能性数・端点数の上限内のみ)。

    不動点代替 ('fix', テンプレート集合, 基礎代替) は、基礎
    part からテンプレート変換の適用と和集合を単調反復して
    評価する。未知書込みを入力とする代替は、入力型を自由
    part として評価する: 型が入力に依らず確定する後続書込み
    (cast・lerp32 等) は未知書込みの後でも追跡できる。
    """
    dst_gkey = dst_ep[1] if dst_ep[0] == 'global' else None
    memo: dict = {}
    if defs is not None:
        defs['budget'] = [20000]

    def expr_part(node, self_part):
        return _expr_type_possibilities(
            ctx, node, index, writable, sig=sig,
            forbidden=forbidden, dst_gkey=dst_gkey,
            self_part=self_part, assign_counts=assign_counts,
            defs=defs)

    def incoming_part(alt):
        """入力代替の part。未知書込みは自由 part とする。"""
        if alt == ('unknown',):
            return _free_part()
        return alt_part(alt)

    def apply_descriptor(desc, part):
        """変換1段 (代替の鎖の要素) を part へ適用する。"""
        if part is None:
            return None
        kind = desc[0]
        if kind == 'val_in':
            return expr_part(nodes[desc[1]], part)
        if kind == 'compound':
            operand = expr_part(nodes[desc[2]], part)
            if operand is None:
                return None
            if desc[1] in ('+', '-'):
                return _combine_poss(
                    [part, operand],
                    lambda r: r[0] if r[0] == r[1]
                    and r[0] != 'bool' else None)
            return _combine_poss(
                [part, operand],
                lambda r: _arith_result(desc[1], r[0], r[1]))
        if kind in ('call', 'callret'):
            result_ep = ('global', dst_gkey) \
                if kind == 'call' else ('return',)
            return _sig_part(
                ctx, desc[1], nodes[desc[2]], result_ep, index,
                writable, sig, forbidden, dst_gkey, part,
                assign_counts, 0, defs=defs)
        return None

    def alt_part(alt):
        if alt in memo:
            return memo[alt]
        memo[alt] = None      # 循環防止 (代替は木構造だが念のため)
        kind = alt[0]
        if kind == 'old':
            part = ((('preglobal', dst_gkey),),
                    tuple((ty, ty) for ty in _ALL_TYPES)) \
                if dst_gkey is not None else None
        elif kind == 'fixed':
            part = (), ((alt[1],),)
        elif kind == 'val':
            part = expr_part(nodes[alt[1]], None)
        elif kind == 'val_in':
            incoming = incoming_part(alt[2])
            part = expr_part(nodes[alt[1]], incoming) \
                if incoming is not None else None
        elif kind == 'compound':
            incoming = incoming_part(alt[3])
            part = apply_descriptor(alt[:-1], incoming) \
                if incoming is not None else None
        elif kind in ('call', 'callret'):
            incoming = incoming_part(alt[3]) \
                if dst_gkey is not None else None
            if dst_gkey is not None and incoming is None \
                    and alt[3] != ('old',):
                part = None
            else:
                part = apply_descriptor(alt[:-1], incoming)
        elif kind == 'fix':
            part = incoming_part(alt[2])
            if part is not None and not _is_free_part(part):
                # 基礎 part からテンプレート適用の閉包を単調
                # 反復する。可能性集合は有限であり、収束
                # しない場合は自由 part へ倒す。
                for _ in range(64):
                    grown = [part]
                    for template in sorted(alt[1], key=repr):
                        applied = part
                        for desc in reversed(template):
                            applied = apply_descriptor(
                                desc, applied)
                            if applied is None:
                                break
                        if applied is None:
                            grown = None
                            break
                        grown.append(applied)
                    if grown is None:
                        part = None
                        break
                    merged = _union_parts(grown)
                    if merged == part:
                        break
                    part = merged
                    if _is_free_part(part):
                        break
                else:
                    part = _free_part()
        else:
            part = None
        memo[alt] = part
        return part

    parts = []
    eps: list = []
    for alt in alternatives:
        part = alt_part(alt)
        if part is None:
            return []
        if not part[1]:
            continue        # 起こらない代替は和集合から落ちる
        # compiler17: 和集合形式 part は代替へ平坦化する
        # (最終値代替の和集合と等しい)。
        alts = part[1][1] if _is_union_part(part) else (part,)
        for sub in alts:
            if not sub[1]:
                continue
            parts.append(sub)
            for ep in sub[0]:
                if ep not in eps:
                    eps.append(ep)
    if not parts or dst_ep in eps:
        return []
    if any(_is_free_part(part) for part in parts):
        return []       # 自由代替を含む和集合は自明
    parts.sort(key=lambda part: (part[0], part[1]))
    eps = sorted(eps, key=_endpoint_order_key)
    eps.append(dst_ep)

    def with_union(constraints):
        """射影列で代替を覆い切れない場合に和集合形式を足す。

        compiler17: 射影制約のどれもが、少なくとも1つの
        代替 part と端点を共有しない (その代替が射影では
        自由展開され最終値を制限しない) 場合は、代替 part
        列を展開せず和集合形式の制約として追加する。互いに
        素な枝が多く横断集合が射影上限 (最大6端点) を超える
        条件書込み・戻り値がこれに当たる。代替 part の総
        可能性数と端点数に上限を置き、超える場合は従来の
        射影列だけへ倒す (弱化のまま)。"""
        for endpoints, _poss in constraints:
            chosen = set(endpoints) - {dst_ep}
            if all(not part_eps
                   or chosen.intersection(part_eps)
                   for part_eps, _p in parts):
                return constraints
        if len(eps) > _UNION_MAX_EPS \
                or len(parts) > _UNION_MAX_ALTS \
                or sum(len(p[1]) for p in parts) \
                > _UNION_MAX_POSS:
            return constraints
        union = (tuple(eps), ('union', dst_ep, tuple(parts)))
        if union in constraints:
            return constraints
        return list(constraints) + [union]

    def build(subset, poss_cap):
        """端点部分集合への射影制約。自明・超過なら None。"""
        from itertools import product
        poss = set()
        for part_eps, part_poss in parts:
            present = [(i, part_eps.index(ep))
                       for i, ep in enumerate(subset[:-1])
                       if ep in part_eps]
            free_pos = [i for i, ep in enumerate(subset[:-1])
                        if ep not in part_eps]
            # 先に射影して重複を落としてから自由端点を展開する。
            from operator import itemgetter
            getter = itemgetter(
                *[j for _i, j in present], len(part_eps))
            bases = set(map(getter, part_poss))
            if not present:
                bases = {(base,) for base in bases}
            if not free_pos:
                # present は部分集合順のため base がそのまま行になる。
                poss.update(bases)
                if len(poss) > poss_cap:
                    return None
                continue
            # compiler20: 位置ごとに、射影行で定まる型か
            # 全型かを選択肢として直積を取る (従来の自由
            # 展開と同値。上限超過は base ごとに判定する)。
            present_pos = [i for i, _j in present]
            for base in bases:
                choices: list = [_ALL_TYPES] * len(subset)
                for i, ty in zip(present_pos, base):
                    choices[i] = (ty,)
                choices[-1] = (base[-1],)
                poss.update(product(*choices))
                if len(poss) > poss_cap:
                    return None
        if not poss or len(poss) >= 5 ** len(subset):
            return None
        # 端点順は既存選言シグネチャと同じ正規形へ揃える
        # (仮引数・戻り値・呼出前大域・大域)。
        order = sorted(
            range(len(subset)),
            key=lambda i: (0, subset[i][1])
            if subset[i][0] == 'param'
            else (1, 0) if subset[i][0] == 'return'
            else (2, str(subset[i][1]))
            if subset[i][0] == 'preglobal'
            else (3, str(subset[i][1])))
        endpoints = tuple(subset[i] for i in order)
        if order == list(range(len(subset))):
            projected = tuple(sorted(poss))
        else:
            projected = tuple(sorted(
                {tuple(p[i] for i in order) for p in poss}))
        return endpoints, projected

    if len(eps) <= 6:
        full = build(eps, 16384)
        if full is not None:
            return [full]
    # 端点7つ以上・可能性超過: 最終値端点を含む最大5端点の
    # 部分集合への射影列へ弱める。呼出前大域端点がある場合は
    # それを含む部分集合と含まない部分集合の双方を取る。
    others = eps[:-1]
    pre = [ep for ep in others if ep[0] == 'preglobal']
    rest = [ep for ep in others if ep[0] != 'preglobal']
    total_poss = sum(len(part_poss) for _e, part_poss in parts)
    part_result_types = [
        {p[-1] for p in part_poss} for _e, part_poss in parts]
    # compiler20: 自明判定・順位付けで繰り返し使う part
    # 端点集合と、全型に及ぶ代替の端点集合を先に求める。
    # 部分集合の列挙数は端点数に対して組合せ的に増える
    # ため、自明判定は全型代替が無い形では即座に偽とする。
    part_ep_sets = [set(part_eps) for part_eps, _p in parts]
    trivial_ep_sets = [
        ep_set for ep_set, result_types
        in zip(part_ep_sets, part_result_types)
        if len(result_types) >= len(_ALL_TYPES)]

    def subsets_iter(extra):
        """dst + (pre) + extra 個の他端点の部分集合列。

        compiler21: 列挙数は端点数に対して組合せ的に増える
        (端点96個では C(96,4) が300万件を超える) ため、
        作業量見積りでは全列挙せず遅延生成する。生成順は
        従来の subsets と同一である。"""
        from itertools import combinations
        if pre:
            for combo in combinations(rest, extra):
                yield list(combo) + pre + [dst_ep]
            for combo in combinations(rest, extra + 1):
                yield list(combo) + [dst_ep]
        else:
            for combo in combinations(rest, extra + 1):
                yield list(combo) + [dst_ep]

    def subsets(extra):
        return list(subsets_iter(extra))

    def trivial_subset(subset):
        # 部分集合の端点をどれも含まず結果型が全型に及ぶ
        # 代替がある射影は自明になるため構築しない
        # (呼出前値代替を含む部分集合で呼出前端点を
        # 含まないもの等)。
        if not trivial_ep_sets:
            return False
        chosen = set(subset[:-1])
        return any(not ep_set & chosen
                   for ep_set in trivial_ep_sets)

    def nontrivial_subsets(extra, limit):
        """非自明な部分集合を最大 limit 件まで厳密に集める。

        compiler21: 非自明部分集合は、全ての自明代替端点集合
        へ少なくとも1つ触れる当り集合である (枝違いコピー
        では単点集合が代替数だけあり、4端点では当たり得ない
        ため全部分集合が自明になる)。全列挙して捨てる代わり
        に、互いに素な自明集合の数による剪定と最小集合への
        分岐で当り集合だけを生成する。集めた件数が limit 未満
        なら全件であり、従来の列挙順へ並べ直す。limit 件に
        達した場合は作業量上限超過が確定するため、内訳は
        使われない。探索予算を超えた場合は None を返し、
        呼出側は従来の全列挙へ戻る (意味論は不変)。"""
        from itertools import combinations
        rest_index = {ep: i for i, ep in enumerate(rest)}
        rest_set = set(rest)
        groups = []
        if pre:
            groups.append((0, tuple(pre), extra))
        groups.append((1, (), extra + 1))
        seen: set = set()
        out: list = []
        budget = [6000]

        class _Budget(Exception):
            pass

        def collect(fixed, k, group_idx):
            fixed_set = set(fixed)
            uncovered = [ep_set & rest_set
                         for ep_set in trivial_ep_sets
                         if not ep_set & fixed_set]
            if any(not ep_set for ep_set in uncovered):
                return

            def rec(uncovered, chosen):
                budget[0] -= 1
                if budget[0] < 0:
                    raise _Budget
                if len(out) >= limit:
                    return
                if not uncovered:
                    chosen_set = set(chosen)
                    remaining = [ep for ep in rest
                                 if ep not in chosen_set]
                    for comp in combinations(
                            remaining, k - len(chosen)):
                        budget[0] -= 1
                        if budget[0] < 0:
                            raise _Budget
                        combo = tuple(sorted(
                            chosen + comp,
                            key=lambda ep: rest_index[ep]))
                        key = (group_idx, combo)
                        if key not in seen:
                            seen.add(key)
                            out.append((group_idx, combo,
                                        fixed))
                            if len(out) >= limit:
                                return
                    return
                if len(chosen) >= k:
                    return
                chosen_set = set(chosen)
                avail = [ep_set - chosen_set
                         for ep_set in uncovered]
                if any(not ep_set for ep_set in avail):
                    return
                # 互いに素な自明集合はそれぞれ別の端点を
                # 要求するため、残り枠を超えれば当り得ない。
                picked: set = set()
                disjoint = 0
                for ep_set in sorted(avail, key=len):
                    if not ep_set & picked:
                        picked |= ep_set
                        disjoint += 1
                        if disjoint > k - len(chosen):
                            return
                smallest = min(avail, key=len)
                for ep in sorted(
                        smallest,
                        key=lambda ep: rest_index[ep]):
                    rec([ep_set for ep_set in uncovered
                         if ep not in ep_set],
                        chosen + (ep,))
                    if len(out) >= limit:
                        return

            rec(uncovered, ())

        try:
            for group_idx, fixed, k in groups:
                if k + len(fixed) + 1 > 5 or k > len(rest):
                    continue
                collect(fixed, k, group_idx)
                if len(out) >= limit:
                    break
        except _Budget:
            return None
        out.sort(key=lambda item: (
            item[0],
            tuple(rest_index[ep] for ep in item[1])))
        return [list(combo) + list(fixed) + [dst_ep]
                for _group, combo, fixed in out]

    def subset_score(subset):
        """代替 part の被覆による部分集合の順位付け。"""
        chosen = set(subset[:-1])
        score = 0.0
        for (part_eps, _poss), ep_set, result_types in zip(
                parts, part_ep_sets, part_result_types):
            inter = len(chosen & ep_set)
            if part_eps and inter == len(part_eps):
                score += 2.0
            elif inter:
                score += inter / len(part_eps)
            elif len(result_types) < len(_ALL_TYPES):
                score += 0.1
        return round(score, 9)

    def selected_constraints():
        """最大6端点の射影制約を予算内で選ぶ (compiler13)。


        全部分集合を構築する作業量が上限を超える形では、
        部分集合を小さくすると代替の横断集合を落として
        自明化する場合があるため、被覆順位の高い最大6端点
        部分集合から構築し、可能性密度の小さい制約を
        連言として返す。各射影は元の選言の弱化である。
        推論ラウンドを跨ぐ再構築を避けるため、part 群と
        最終値端点をキーに結果をキャッシュする。"""
        cache_key = (tuple(parts), dst_ep)
        hit = _FINAL_SELECTED_CACHE.get(cache_key)
        if hit is not None:
            return list(hit)
        candidates: list = []
        seen: set = set()

        def add_candidate(subset):
            key = frozenset(subset)
            if len(subset) <= 6 and key not in seen \
                    and not trivial_subset(subset):
                seen.add(key)
                candidates.append(subset)

        if len(rest) <= 10:
            for extra in (4, 3):
                for subset in subsets(extra):
                    add_candidate(subset)
        else:
            for keep_size, with_pre in (
                    (4, True), (5, False), (3, True),
                    (4, False)):
                for keep in _keep_candidates(
                        parts, rest, keep_size)[:8]:
                    add_candidate(
                        list(keep)
                        + (pre if with_pre and pre else [])
                        + [dst_ep])
        candidates.sort(
            key=lambda subset: (-subset_score(subset),
                                -len(subset)))
        built_list = []
        scan = 0
        for subset in candidates[:6]:
            scan += total_poss + 5 ** len(subset)
            if scan > 350000 and built_list:
                break
            built = build(subset, 16384)
            if built is not None and built not in built_list:
                built_list.append(built)
        built_list.sort(
            key=lambda c: len(c[1]) / 5 ** len(c[0]))
        selected = []
        rows = 0
        for built in built_list:
            if selected and (len(selected) >= 3
                             or rows + len(built[1]) > 24576):
                continue
            selected.append(built)
            rows += len(built[1])
        if len(_FINAL_SELECTED_CACHE) >= 32:
            _FINAL_SELECTED_CACHE.clear()
        _FINAL_SELECTED_CACHE[cache_key] = tuple(selected)
        return selected

    # 作業量見積り: 部分集合数 × (可能性走査 + 射影行数)。
    # 上限内なら最大5端点の全部分集合を従来どおり返し、
    # 超える場合は最大6端点の選択射影へ切り替える。
    for extra in (3, 2, 1, 0):
        # compiler21: 部分集合数と最大長は列挙の途中でも
        # 単調に増えるだけであるため、作業量見積りが上限を
        # 超えた時点で列挙を打ち切ってよい (最終的な見積りも
        # 必ず上限を超え、従来と同じ分岐へ進む)。上限内に
        # 収まる場合は全列挙して従来どおり構築する。
        subs = None
        if trivial_ep_sets:
            # 部分集合長は2以上であるため、この件数に達すれ
            # ば作業量見積りは必ず上限を超える。
            limit = 600000 // (max(total_poss, 1)
                               + 10 * 5 ** 2) + 1
            subs = nontrivial_subsets(extra, limit)
        max_len = 0
        work_exceeded = False
        if subs is not None:
            max_len = max((len(subset) for subset in subs),
                          default=0)
        else:
            subs = []
            for subset in subsets_iter(extra):
                if len(subset) > 5 or trivial_subset(subset):
                    continue
                subs.append(subset)
                max_len = max(max_len, len(subset))
                if len(subs) * (max(total_poss, 1)
                                + 10 * 5 ** max_len) > 600000:
                    work_exceeded = True
                    break
        if not subs:
            continue
        work = len(subs) * (
            max(total_poss, 1) + 10 * 5 ** max_len)
        if work_exceeded or work > 600000:
            if extra == 3:
                selected = selected_constraints()
                if selected:
                    return with_union(selected)
            continue
        constraints = []
        for subset in subs:
            built = build(subset, 4096)
            if built is not None and built not in constraints:
                constraints.append(built)
        if constraints:
            return with_union(constraints)
    return with_union(selected_constraints())



def _seeded_alias(pairs, writes):
    alias: dict = {}
    if 'ALL' in writes:
        return alias
    for a, b in pairs:
        if a in writes or b in writes:
            continue
        alias.setdefault(a, set()).add(b)
        alias.setdefault(b, set()).add(a)
    return alias


def _seeded_constraints(constraints, writes):
    if 'ALL' in writes:
        return []
    return [c for c in constraints
            if not any(k in writes for k in c[1])]


def _infer_fn_signatures(program, fn_params, fn_returns,
                         ann_param_types, ann_return_types,
                         fn_return_ann, cvt_len, globals_declared,
                         global_tapes, global_types,
                         global_tape_types, fn_writes=None,
                         seed_alias=(), seed_constraints=()):
    """未注釈関数シグネチャの本体確定分を推論する (round6/8)。

    仮引数は代入汚染前に確定文脈で使用された型、戻り型は確定した
    return 型が単一の場合だけを固定する。round8 で関係分も推論
    する: 戻り型と一致する仮引数 (return 式の型保存由来) と、
    本体内で型等式で結ばれた仮引数同士のグループ。注釈・推論
    済み戻り型は return 文脈として本体へ適用し、戻り型と一致
    する仮引数の型もそこから確定する。呼出側の型からは推論
    しない (恒等関数・単位多相な加算関数は多相のまま受理する)。
    本体検証は大域型環境の複写で行い、エラーは捨てる: 本診断は
    従来順序 (prep→関数→グリフ) の本検証で出すため、推論の
    前倒しで診断順序を変えない。相互呼出の伝播のため安定する
    まで反復する (上限は関数数+2 回)。"""
    inferred_param = {name: [None] * len(params)
                      for name, params in fn_params.items()}
    inferred_return: dict = {}
    inferred_param_eq: dict = {}
    inferred_return_rel: dict = {}
    inferred_return_global: dict = {}
    inferred_param_global: dict = {}
    inferred_global_eq: dict = {}
    inferred_sig: dict = {}
    return_conflict: set = set()
    fn_writes = fn_writes or {}
    # compiler10: 推移的書込み・呼出結果の代入では、自己・相互
    # 再帰の被呼出側シグネチャを使うと循環論証になるため、
    # 当該関数へ到達できる被呼出側を除外する。
    call_graph: dict = {}
    for fname, fdef in program.functions.items():
        _writes, calls = set(), set()
        _scan_global_writes(
            fdef.get('body') if isinstance(fdef, dict) else None,
            globals_declared, global_tapes, _writes, calls)
        call_graph[fname] = calls

    def forbidden_callees(fname):
        forbidden = set()
        for callee in call_graph:
            stack, seen = [callee], set()
            while stack:
                cur = stack.pop()
                if cur == fname:
                    forbidden.add(callee)
                    break
                if cur not in seen:
                    seen.add(cur)
                    stack.extend(call_graph.get(cur, ()))
        return frozenset(forbidden)

    forbidden_by_fn = {fname: forbidden_callees(fname)
                       for fname in call_graph}
    # compiler11: 到達定義は本体だけから決まるため推論反復の
    # 外で一度だけ求める。
    defs_by_fn = {
        fname: _reaching_defs(
            fdef.get('body') if isinstance(fdef, dict) else None,
            fn_params.get(fname, ()), globals_declared,
            global_tapes, fn_writes)
        for fname, fdef in program.functions.items()}

    def effective():
        eff_param = {}
        for name, params in fn_params.items():
            ann = ann_param_types.get(name) or [None] * len(params)
            eff_param[name] = [a if a is not None else i
                               for a, i in zip(ann,
                                               inferred_param[name])]
        eff_return = dict(inferred_return)
        eff_return.update(ann_return_types)
        return eff_param, eff_return, dict(inferred_param_eq), \
            dict(inferred_return_rel), \
            dict(inferred_return_global), \
            dict(inferred_param_global), dict(inferred_global_eq), \
            dict(inferred_sig)

    for _round in range(len(fn_params) + 2):
        eff_param, eff_return, eff_eq, eff_rel, eff_rglob, \
            eff_pglob, eff_geq, eff_sig = effective()
        changed = False
        for name, fn in program.functions.items():
            if fn_returns[name] == 'mixed':
                continue
            params = fn_params[name]
            tokens = {pname: object() for pname in params}
            collect: list = []
            ctx = _AstCtx(kind='fn', what=f"関数 {name!r}",
                          functions=fn_params, fn_returns=fn_returns,
                          cvt_len=cvt_len,
                          globals_declared=globals_declared,
                          global_tapes=global_tapes,
                          declared=params,
                          types=dict(zip(params, eff_param[name])),
                          binding=tokens,
                          global_types=dict(global_types),
                          global_tape_types=dict(global_tape_types),
                          fn_param_types=eff_param,
                          fn_return_types=eff_return,
                          return_type=eff_return.get(name),
                          param_tokens=tokens,
                          collect_returns=collect,
                          fn_param_eq=eff_eq,
                          fn_return_rel=eff_rel,
                          alias=_seeded_alias(
                              seed_alias,
                              fn_writes.get(name, set())),
                          constraints=_seeded_constraints(
                              seed_constraints,
                              fn_writes.get(name, set())),
                          fn_return_global=eff_rglob,
                          fn_param_global=eff_pglob,
                          fn_global_eq=eff_geq,
                          fn_sig_constraints=eff_sig,
                          fn_writes=fn_writes)
            try:
                for pname in params:
                    ctx.check_var_name(pname, f"関数 {name!r} 引数名")
                _validate_stmts(fn['body'], ctx, f"関数 {name!r}")
            except Exception:
                continue    # 本診断は本検証で従来順序に出す
            ann = ann_param_types.get(name) or [None] * len(params)
            for i, pname in enumerate(params):
                use_ty = ctx.param_use.get(pname)
                if ann[i] is None and use_ty is not None \
                        and inferred_param[name][i] is None:
                    inferred_param[name][i] = use_ty
                    changed = True
            if name not in fn_return_ann \
                    and name not in return_conflict:
                determined = {t for t, _o, _g, _k in collect
                              if t is not None}
                if len(determined) > 1:
                    return_conflict.add(name)
                    if inferred_return.pop(name, None) is not None:
                        changed = True
                elif len(determined) == 1:
                    only = next(iter(determined))
                    if inferred_return.get(name) != only:
                        inferred_return[name] = only
                        changed = True
            # 関係シグネチャ (round8): return 由来の仮引数は
            # 戻り型と一致し、本体の型等式で結ばれたスロット
            # 群の仮引数ラベル同士も型が等しい。代入汚染した
            # 仮引数スロット自体はラベルにならない
            # (_origin_labels) ため、上書き後の使用からは
            # 誤って関係を作らない。
            index = {pname: i for i, pname in enumerate(params)}
            rel = frozenset(index[p] for _t, origins, _g, _k in collect
                            for p in origins if p in index)
            if rel and inferred_return_rel.get(name) != rel:
                inferred_return_rel[name] = rel
                changed = True
            seen: set = set()
            groups = [frozenset(index[p] for p in group
                                 if p in index)
                      for group in ctx.param_eq_seen]
            components = []
            nodes = set(ctx.alias) | set(ctx.param_origin)
            for node in nodes:
                if node in seen:
                    continue
                stack, component = [node], []
                seen.add(node)
                while stack:
                    cur = stack.pop()
                    component.append(cur)
                    for nb in ctx.alias.get(cur, ()):
                        if nb not in seen:
                            seen.add(nb)
                            stack.append(nb)
                labels = set()
                for key in component:
                    labels |= _origin_labels(ctx, key)
                components.append((component, labels))
                group = frozenset(index[p] for p in labels
                                  if p in index)
                if len(group) >= 2:
                    groups.append(group)
            if len(rel) >= 2:
                groups.append(rel)
            # 重なるグループは併合して正規形にする。
            merged: list = []
            for group in groups:
                rest = []
                for kept in merged:
                    if kept & group:
                        group = group | kept
                    else:
                        rest.append(kept)
                rest.append(group)
                merged = rest
            eq = tuple(sorted(merged, key=lambda g: sorted(g)))
            if eq and inferred_param_eq.get(name) != eq:
                inferred_param_eq[name] = eq
                changed = True
            # 大域関係シグネチャ (round9): 大域を書かない関数の
            # 戻り値・仮引数・大域同士の型等式と、無条件最終
            # 書込みで大域へ入る仮引数由来値の型等式。等式の
            # 出所は等式成分と、全可能性で型が一致する遅延
            # 制約の変数対。条件付き書込み・書込み後の上書き・
            # raw/呼出で epoch が切れた関係は作らない。
            writes = fn_writes.get(name, set())

            def writable(gkey):
                return 'ALL' in writes or gkey in writes

            assign_counts = _assign_counts(fn['body'])
            forbidden = forbidden_by_fn.get(name, frozenset())
            defs = defs_by_fn.get(name)
            if defs is not None:
                # 到達定義 part キャッシュは文脈・シグネチャが
                # 変わる推論ラウンドを跨がない。
                defs['read_cache'] = {}
                defs['cycle_hits'] = {}
                defs['cycle_approx'] = {}

            rglob = frozenset(
                g for _t, _o, gs, _k in collect for g in gs
                if not writable(g))
            if rglob and inferred_return_global.get(name) != rglob:
                inferred_return_global[name] = rglob
                changed = True
            pglob: set = set()
            geq_groups: list = []

            def note_pair(labels_a, globals_a, labels_b, globals_b):
                for p in labels_a:
                    for g in globals_b:
                        if p in index and (
                                not writable(g)
                                or _param_write_ok(
                                    fn['body'], p, g, ctx,
                                    fn_writes, globals_declared,
                                    global_tapes, index=index,
                                    writable=writable, sig=eff_sig,
                                    forbidden=forbidden,
                                    assign_counts=assign_counts,
                                    defs=defs)):
                            pglob.add((index[p], g))
                for p in labels_b:
                    for g in globals_a:
                        if p in index and (
                                not writable(g)
                                or _param_write_ok(
                                    fn['body'], p, g, ctx,
                                    fn_writes, globals_declared,
                                    global_tapes, index=index,
                                    writable=writable, sig=eff_sig,
                                    forbidden=forbidden,
                                    assign_counts=assign_counts,
                                    defs=defs)):
                            pglob.add((index[p], g))
                ga = {g for g in globals_a if not writable(g)}
                gb = {g for g in globals_b if not writable(g)}
                if ga and gb and ga | gb != ga and ga | gb != gb:
                    geq_groups.append(frozenset(ga | gb))
                elif len(ga | gb) >= 2 and ga and gb:
                    geq_groups.append(frozenset(ga | gb))

            for component, labels in components:
                globals_ = {k for k in component
                            if k[0] in ('global', 'gtape')}
                note_pair(labels, globals_, labels, globals_)
            for _cid, vars_, poss in ctx.constraints:
                vlabels = [_origin_labels(ctx, k) for k in vars_]
                vglobals = [{k} if k[0] in ('global', 'gtape')
                            else set() for k in vars_]
                for i in range(len(vars_)):
                    for j in range(i + 1, len(vars_)):
                        if all(p[i] == p[j] for p in poss):
                            note_pair(vlabels[i], vglobals[i],
                                      vlabels[j], vglobals[j])
            # 全経路条件付き大域書込みの直接走査 (round10):
            # if/else 全経路で同じ仮引数・大域由来値を書く形は、
            # 等式成分が呼出等で切れていても関係を主張できる。
            # 片枝のみ・上書き・書込み前 return は対象外。
            all_gkeys = [('global', n, None)
                         for n in sorted(globals_declared)] + \
                [('gtape', n, None) for n in sorted(global_tapes)]
            for dst in all_gkeys:
                if not writable(dst):
                    continue
                for pname, i in index.items():
                    if _param_write_ok(
                            fn['body'], pname, dst, ctx,
                            fn_writes, globals_declared,
                            global_tapes, index=index,
                            writable=writable, sig=eff_sig,
                            forbidden=forbidden,
                            assign_counts=assign_counts,
                            defs=defs):
                        pglob.add((i, dst))
                for src in all_gkeys:
                    if src == dst or writable(src):
                        continue
                    if _all_paths_write_ok(
                            fn['body'], dst,
                            lambda value, src=src, dst=dst:
                            _value_part_equals_endpoint(
                                ctx, value, ('global', src),
                                index, writable, eff_sig,
                                forbidden, dst, assign_counts,
                                defs)
                            if defs is not None else
                            _value_has_global_origin(
                                ctx, value, src),
                            fn_writes, globals_declared,
                            global_tapes):
                        geq_groups.append(frozenset((dst, src)))
            pglob_t = tuple(sorted(pglob))
            if pglob_t and inferred_param_global.get(name) != pglob_t:
                inferred_param_global[name] = pglob_t
                changed = True
            merged_g: list = []
            for group in geq_groups:
                rest = []
                for kept in merged_g:
                    if kept & group:
                        group = group | kept
                    else:
                        rest.append(kept)
                rest.append(group)
                merged_g = rest
            geq = tuple(sorted(merged_g,
                               key=lambda g: sorted(g)))
            if geq and inferred_global_eq.get(name) != geq:
                inferred_global_eq[name] = geq
                changed = True
            # 選言シグネチャ (round10): 本体の遅延制約を仮引数・
            # 戻り値 (単一 return の場合)・書かない大域の端点へ
            # 射影する。内部スロット・一時変数は存在量化する。
            # 未知書込み raw/tz_* 本体は任意スロット書込みの
            # epoch が保証できないため抽出しない (残FAIL)。
            # 書込み大域
            # 端点も epoch 混同を避けて射影から外す。
            sig_constraints = []
            if not _contains_raw_tz(fn['body']):
                # compiler12: 戻り値端点への射影は、戻り値スロット
                # の型が本体中の遅延制約の epoch と一致する場合
                # に限る。再代入・分岐内代入のある局所 (枝違い
                # 算術結果等) では各枝の制約を戻り型と連言化
                # すると誤拒否するため外し、最終値代替の選言
                # 制約側で追跡する。書込み大域・再代入仮引数も
                # 同様に外す。
                def return_key_ok(key):
                    if key[0] == 'expr':
                        return True
                    if key[0] in ('global', 'gtape'):
                        return not writable(key)
                    counts = assign_counts.get(key[1], (0, 0))
                    if key[1] in params:
                        return counts[0] == 0
                    return counts in ((0, 0), (1, 1))

                return_keys = {key for key in collect[0][3]
                               if return_key_ok(key)} \
                    if len(collect) == 1 else set()
                for _cid, vars_, poss in ctx.constraints:
                    endpoint_lists = []
                    for key in vars_:
                        eps = [('param', index[pname])
                               for pname in _origin_labels(ctx, key)
                               if pname in index]
                        if key[0] in ('global', 'gtape') \
                                and not writable(key):
                            eps.append(('global', key))
                        if key in return_keys:
                            eps.append(('return',))
                        endpoint_lists.append(eps)
                    endpoints = sorted(
                        {ep for eps in endpoint_lists for ep in eps},
                        key=lambda ep: (0, ep[1]) if ep[0] == 'param'
                        else (1, 0) if ep[0] == 'return'
                        else (2, str(ep[1])))
                    if not endpoints or all(
                            ep[0] == 'global' for ep in endpoints):
                        continue
                    projected = set()
                    for poss_tuple in poss:
                        assign = {}
                        for eps, ty in zip(endpoint_lists,
                                           poss_tuple):
                            for ep in eps:
                                assign[ep] = ty
                        projected.add(tuple(assign[ep]
                                            for ep in endpoints))
                    if len(projected) >= 5 ** len(endpoints):
                        continue    # 自明な制約
                    sig_constraints.append(
                        (tuple(endpoints),
                         tuple(sorted(projected))))
            # compiler8/10/11/12: 大域書込みの最終値代替 (全経路
            # 必須書込み・算術値・枝違いに加え、片枝のみ・
            # 書込み前 return・ループ内・上書きを挟む形・
            # 推移的呼出・局所算術結果経由) と戻り値代替
            # (複数 return・ループ内 return 等) を、最終値
            # 端点と呼出前大域端点を含む選言制約として
            # 追加する。追跡できない経路が残る場合は
            # 制約を作らない (意図的受理として残る)。
            # 未知書込み raw/tz 本体でも、到達定義で明示した
            # 上で上書き後の確定書込みだけは抽出する
            # (遅延制約射影は従来どおり抽出しない)。
            for dst in all_gkeys:
                if not writable(dst):
                    continue
                found = _final_write_alternatives(
                    fn['body'], dst, params, fn_writes,
                    globals_declared, global_tapes, eff_sig,
                    forbidden)
                if found is None:
                    continue
                alternatives, nodes = found
                sig_constraints.extend(_final_value_constraints(
                    ctx, alternatives, nodes, ('global', dst),
                    index, writable, eff_sig, forbidden,
                    assign_counts, defs=defs_by_fn.get(name)))
            found = _return_alternatives(fn['body'], eff_sig,
                                         forbidden)
            if found is not None:
                alternatives, nodes = found
                sig_constraints.extend(_final_value_constraints(
                    ctx, alternatives, nodes, ('return',),
                    index, writable, eff_sig, forbidden,
                    assign_counts, defs=defs_by_fn.get(name)))
            # 可能性列の repr によるソートは大きな制約で高価な
            # ため、構築順を保った重複除去だけを行う。
            sig_constraints = tuple(dict.fromkeys(sig_constraints))
            if sig_constraints:
                if inferred_sig.get(name) != sig_constraints:
                    inferred_sig[name] = sig_constraints
                    changed = True
            elif name in inferred_sig:
                del inferred_sig[name]
                changed = True
        if not changed:
            break
    return effective()


def _prep_call_anchored_types(name, ann_param_types, ann_return_types,
                              ann_global_types, ann_global_tape_types,
                              fn_param_eq, fn_return_rel,
                              fn_param_global, fn_return_global,
                              fn_global_eq, fn_sig_constraints):
    """prep_call 境界へ適用してよい「注釈アンカー確定型」を返す。

    生値境界の従来契約 (本体推論型は適用しない) は維持し、
    明示注釈 (仮引数・戻り型・大域 decl/tape 要素型) を種として、
    関係シグネチャの型等式 (仮引数同士・戻り値と仮引数・仮引数/
    戻り値と大域・大域同士) と選言シグネチャの可能性集合で
    一意に定まる端点型だけを伝播する (round11)。注釈の無い
    関数・大域からは型を持ち込まないため、恒等関数の生値・
    int/px 戻り値の CVT 格納・bool 使用仮引数への生値2等の
    従来形式は従来どおり受理する。戻り値は端点
    ('param', i) / ('return',) / 大域キー -> 型 の辞書。
    """
    parent: dict = {}
    root_type: dict = {}

    def find(ep):
        parent.setdefault(ep, ep)
        root = ep
        while parent[root] != root:
            root = parent[root]
        while parent[ep] != root:
            parent[ep], ep = root, parent[ep]
        return root

    def set_type(ep, ty):
        root = find(ep)
        old = root_type.get(root)
        if old is not None and old != ty:
            _bad(f"prep_call 関数 {name!r} の注釈確定型が一致しない "
                 f"({old} と {ty})", code='TH104')
        if old is None:
            root_type[root] = ty
            return True
        return False

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra == rb:
            return False
        parent[rb] = ra
        ty = root_type.pop(rb, None)
        if ty is not None:
            set_type(ra, ty)
        return True

    # 種: 明示注釈のみ
    for i, ty in enumerate(ann_param_types.get(name) or ()):
        if ty is not None:
            set_type(('param', i), ty)
    if ann_return_types.get(name) is not None:
        set_type(('return',), ann_return_types[name])
    for gname, ty in ann_global_types.items():
        if ty is not None:
            set_type(('global', gname, None), ty)
            # compiler10: 呼出前大域端点も同じ注釈を種とする。
            set_type(('preglobal', ('global', gname, None)), ty)
    for gname, ty in ann_global_tape_types.items():
        if ty is not None:
            set_type(('gtape', gname, None), ty)
            set_type(('preglobal', ('gtape', gname, None)), ty)
    # 型等式 (関係・大域関係シグネチャ)
    for group in fn_param_eq.get(name) or ():
        eps = [('param', i) for i in sorted(group)]
        for ep in eps[1:]:
            union(eps[0], ep)
    for i in fn_return_rel.get(name) or ():
        union(('return',), ('param', i))
    for i, gkey in fn_param_global.get(name) or ():
        union(('param', i), gkey)
    for gkey in fn_return_global.get(name) or ():
        union(('return',), gkey)
    for group in fn_global_eq.get(name) or ():
        eps = sorted(group, key=repr)
        for ep in eps[1:]:
            union(eps[0], ep)
    # 選言シグネチャ: 注釈確定型と両立する可能性だけに剪定し、
    # 全可能性で一致する端点型だけを確定する (決め付けない)。
    def map_ep(ep):
        return ep[1] if ep[0] == 'global' else ep

    sig = []
    for endpoints, poss in fn_sig_constraints.get(name) or ():
        eps = [map_ep(ep) for ep in endpoints]
        if _is_union_poss(poss):
            # compiler17: 和集合形式は代替 part の端点も
            # 同じ写像で揃え、展開せず代替ごとに剪定する。
            poss = ('union', map_ep(poss[1]), tuple(
                (tuple(map_ep(ep) for ep in alt_eps), alt_poss)
                for alt_eps, alt_poss in poss[2]))
        sig.append((eps, poss))

    def type_sets(eps, poss):
        """(剪定後の端点型集合列, 剪定前の同列, 残行の有無)。"""
        kept_sets = [set() for _ in eps]
        orig_sets = [set() for _ in eps]
        any_kept = False
        if _is_union_poss(poss):
            _tag, dst_ep, parts = poss
            for alt_eps, alt_poss in parts:
                for row in alt_poss:
                    values = dict(zip(alt_eps, row))
                    values[dst_ep] = row[-1]
                    for j, ep in enumerate(eps):
                        if ep in values:
                            orig_sets[j].add(values[ep])
                        else:
                            # 代替に現れない端点は自由である。
                            orig_sets[j].update(_ALL_TYPES)
                    if any(root_type.get(find(ep)) not in
                           (None, ty)
                           for ep, ty in values.items()):
                        continue
                    any_kept = True
                    for j, ep in enumerate(eps):
                        if ep in values:
                            kept_sets[j].add(values[ep])
                        else:
                            kept_sets[j].update(_ALL_TYPES)
            return kept_sets, orig_sets, any_kept
        for p in poss:
            for j, ty in enumerate(p):
                orig_sets[j].add(ty)
            if all(root_type.get(find(ep)) in (None, ty)
                   for ep, ty in zip(eps, p)):
                any_kept = True
                for j, ty in enumerate(p):
                    kept_sets[j].add(ty)
        return kept_sets, orig_sets, any_kept

    changed = True
    while changed:
        changed = False
        for eps, poss in sig:
            # 注釈アンカーに触れていない制約は伝播させない:
            # 全可能性で一致する端点型 (ビット演算戻り int 等)
            # は本体推論であり、生値境界へ適用すると従来形式
            # (test_integration2 の calc) を壊す。
            if not any(find(ep) in root_type for ep in eps):
                continue
            kept_sets, orig_sets, any_kept = type_sets(eps, poss)
            if not any_kept:
                _bad(f"prep_call 関数 {name!r} の注釈確定型が本体の"
                     "型可能性と両立しない", code='TH104')
            for j, ep in enumerate(eps):
                tys = kept_sets[j]
                # compiler8: 注釈剪定の前から一意だった端点型
                # (cast 結果・ビット演算戻り int 等) は注釈に
                # 依存しない本体推論であり、制約が注釈アンカーに
                # 触れていても生値境界へは伝播させない。注釈
                # (または注釈依存で確定した端点) による剪定で
                # 初めて一意になった型だけを確定する。
                if len(tys) == 1 and len(orig_sets[j]) > 1:
                    changed |= set_type(ep, next(iter(tys)))
    return {ep: root_type[find(ep)] for ep in list(parent)
            if find(ep) in root_type}


def _prep_call_annotation_dependent_types(
        program, name, fn_params, fn_returns, cvt_len,
        globals_declared, global_tapes, global_types,
        global_tape_types, fn_writes, seed_alias, seed_constraints,
        eff_param_types, eff_return_types):
    """注釈依存で確定した prep_call 端点型 (round12)。

    全注釈 (decl/lit/tape 末尾要素・param_types/return_type・
    top_tapes 要素型) を剥離した複写へ同じ大域型環境・同じ
    prep 種でシグネチャ推論を再実行し、注釈あり推論
    (eff_param_types / eff_return_types) では確定するが
    剥離推論では確定しない (または異なる) 仮引数・戻り型を
    注釈依存として返す。本体内の局所 decl/lit 注釈や被呼出側
    注釈を種とする確定もこれで拾う。注釈なしでも確定する
    使用推論型 (bool 使用仮引数・cast 戻り px・ビット演算
    戻り int 等) は差分に出ないため、生値境界の従来契約
    (本体推論型は適用しない) を壊さない。大域型環境と prep
    種は両推論で共有するため、大域 decl/tape 注釈や prep
    経由の確定は差分には出ず、round11 の注釈アンカー伝播が
    担当する (二重に数えない)。"""
    stripped = _normalized_program(program)
    bare_param, bare_return, *_rest = _infer_fn_signatures(
        stripped, fn_params, fn_returns, {}, {}, {}, cvt_len,
        globals_declared, global_tapes, global_types,
        global_tape_types, fn_writes=fn_writes,
        seed_alias=seed_alias, seed_constraints=seed_constraints)
    out = {}
    bare_params = bare_param.get(name) or []
    for i, ty in enumerate(eff_param_types.get(name) or ()):
        if ty is not None and (i >= len(bare_params)
                               or bare_params[i] != ty):
            out[('param', i)] = ty
    ret = eff_return_types.get(name)
    if ret is not None and bare_return.get(name) != ret:
        out[('return',)] = ret
    # 差分で拾えない分: 局所 bool 注釈は cast/条件等の使用推論
    # でも確定するため剥離推論でも bool になり差分に出ない。
    # 本体冒頭の無条件な単純文列で、仮引数 (またはその値コピー)
    # を初期化式とする decl 注釈は仮引数型の明示主張として
    # 直接種付ける。制御文・raw・仮引数への代入で走査を止める
    # ため、再代入後の値への注釈を仮引数へ誤って結ばない。
    params = fn_params.get(name) or []
    copies = {pname: i for i, pname in enumerate(params)}
    body = program.functions.get(name, {}).get('body') \
        if isinstance(program.functions.get(name), dict) else None
    for st in body or []:
        if not isinstance(st, tuple) or not st:
            break
        if st[0] == 'decl' and len(st) in (3, 4) \
                and isinstance(st[1], str):
            src = st[2][1] if isinstance(st[2], tuple) \
                and len(st[2]) == 2 and st[2][0] == 'var' else None
            if len(st) == 4 and src in copies \
                    and isinstance(st[3], str) \
                    and st[3] in _SCALAR_TYPES:
                ep = ('param', copies[src])
                if ep in out and out[ep] != st[3]:
                    _bad(f"prep_call 関数 {name!r} の注釈確定型が"
                         f"一致しない ({out[ep]} と {st[3]})",
                         code='TH104')
                out[ep] = st[3]
            if src in copies:
                copies[st[1]] = copies[src]
            else:
                copies.pop(st[1], None)
        elif st[0] == 'assign' and len(st) == 3 \
                and isinstance(st[1], str):
            if st[1] in params:
                break
            src = st[2][1] if isinstance(st[2], tuple) \
                and len(st[2]) == 2 and st[2][0] == 'var' else None
            if src in copies:
                copies[st[1]] = copies[src]
            else:
                copies.pop(st[1], None)
        elif st[0] in ('twrite', 'tcompound', 'expr'):
            continue
        else:
            break
    return out


def _strict_type_scan(program):
    """strict_types=True の注釈必須化走査 (compiler8)。

    _validate_program の通常検証 (形・注釈値・推論検査) を通過した
    Program に対してだけ呼ぶ。欠けている注釈は TH104 とする:
    decl の型、非ゼロ lit の型 (lit 0 はゼロ多相で免除)、
    tape/top_tapes の要素型、関数の param_types 全要素と
    return_type、cast2 の入力型。単位を検査できない raw /
    raw_rs も TH104 とする。これで注釈もアンカーも無い単位
    不一致は、少なくとも「注釈が無い」こと自体で止まる。"""
    def missing(what):
        _bad(f"strict_types: {what} に型注釈が無い", code='TH104')

    def walk(node, where):
        if isinstance(node, list):
            for x in node:
                walk(x, where)
            return
        if not isinstance(node, tuple) or not node:
            return
        kind = node[0]
        if kind == 'decl' and len(node) in (3, 4):
            if len(node) == 3 or node[3] is None:
                missing(f"{where} decl {node[1]!r}")
        elif kind == 'lit' and len(node) in (2, 3):
            if node[1] != 0 and (len(node) == 2 or node[2] is None):
                missing(f"{where} lit {node[1]!r}")
        elif kind == 'tape' and len(node) in (3, 4):
            if len(node) == 3 or node[3] is None:
                missing(f"{where} tape {node[1]!r} 要素型")
        elif kind == 'cast2' and len(node) in (3, 4):
            if len(node) == 3 or node[3] is None:
                missing(f"{where} cast2 入力型")
        elif kind in ('raw', 'raw_rs'):
            _bad(f"strict_types: {where} {kind} は単位を検査"
                 "できないため使えない", code='TH104')
        for x in node[1:]:
            walk(x, where)

    walk(program.prep_stmts, "prep_stmts")
    for name, fn in program.functions.items():
        params = fn.get('params') or []
        param_types = fn.get('param_types')
        if param_types is None or len(param_types) != len(params) \
                or any(t is None for t in param_types):
            missing(f"関数 {name!r} param_types")
        if fn.get('return_type') is None:
            missing(f"関数 {name!r} return_type")
        walk(fn.get('body') or [], f"関数 {name!r}")
    for entry in program.top_tapes:
        if len(entry) == 2 or entry[2] is None:
            missing(f"top_tapes {entry[0]!r} 要素型")
    for gi, gp in enumerate(program.glyphs):
        walk(gp.scalar_stmts, f"glyphs[{gi}] scalar_stmts")


def _validate_program(program, num_glyphs):
    """直接 Program API 入力の型・整合検証。計画段より前に呼ぶ。"""
    if not isinstance(program, Program):
        _bad(f"program {program!r} は generate.Program でなければならない")
    _check_no_extra_attrs(
        program,
        ('glyphs', 'cvt', 'functions', 'prep_call', 'max_stack',
         'uses_stab', 'stab_shift', 'prep_stmts', 'top_tapes',
         'metrics', 'kerning', 'warnings', 'strict_types',
         'prep_asm_restore', 'max_twilight'),
        "program")
    if not _is_int(program.max_stack) \
            or not (1 <= program.max_stack <= 256):
        _bad(f"max_stack {program.max_stack!r} は 1..256 の整数でなければならない")
    if not isinstance(program.uses_stab, bool):
        _bad(f"uses_stab {program.uses_stab!r} は bool でなければならない")
    if not isinstance(program.strict_types, bool):
        _bad(f"strict_types {program.strict_types!r} は bool でなければならない")
    if not isinstance(program.prep_asm_restore, bool):
        _bad(f"prep_asm_restore {program.prep_asm_restore!r} は bool でなければならない")
    if not _is_int(program.max_twilight) \
            or not (0 <= program.max_twilight <= 65535):
        _bad(f"max_twilight {program.max_twilight!r} は "
             "0..65535 の整数でなければならない")
    _check_seq(program.cvt, "cvt")
    for v in program.cvt:
        if not _is_int(v):
            _bad(f"cvt 値 {v!r} は整数でなければならない")
        if not (-32768 <= v <= 32767):
            _bad(f"cvt 値 {v} は int16 範囲外である", code='TH063')
    cvt_len = len(program.cvt)
    _check_seq(program.warnings, "warnings")
    for w in program.warnings:
        if not isinstance(w, str) or len(w) != 5 \
                or not w.startswith('TH2') or not w[3:].isdigit():
            _bad(f"warnings 要素 {w!r} は TH2xx 警告コードでなければならない")
    # metrics / kerning (適用段 modify_proto と同じコード・値域)
    if not isinstance(program.metrics, dict):
        _bad(f"metrics {program.metrics!r} は辞書でなければならない")
    for gid, val in program.metrics.items():
        if not _is_int(gid):
            _bad(f"metrics gid {gid!r} は整数でなければならない")
        if not (0 <= gid < num_glyphs):
            _bad(f"metrics の gid={gid} が範囲外", code=mp.TH071)
        if not _is_seq(val) or len(val) != 2 \
                or not all(_is_int(x) for x in val):
            _bad(f"metrics[{gid}] {val!r} は (advance, lsb) 整数対でなければならない")
        if not (0 <= val[0] <= 65535 and -32768 <= val[1] <= 32767):
            _bad(f"metrics 値が範囲外: advance={val[0]} lsb={val[1]}")
    _check_seq(program.kerning, "kerning")
    seen_pairs = set()
    for pair in program.kerning:
        if not _is_seq(pair) or len(pair) != 3 \
                or not all(_is_int(x) for x in pair):
            _bad(f"kerning 要素 {pair!r} は (左gid, 右gid, 値) 整数三つ組でなければならない")
        lgid, rgid, value = pair
        if not (0 <= lgid < num_glyphs and 0 <= rgid < num_glyphs):
            _bad(f"kerning の gid が範囲外: {lgid},{rgid}", code=mp.TH071)
        if not (-32768 <= value <= 32767):
            _bad(f"kerning 値が範囲外: {value}")
        if (lgid, rgid) in seen_pairs:
            _bad(f"kerning ペア ({lgid}, {rgid}) が重複している")
        seen_pairs.add((lgid, rgid))
    # top_tapes: (名前, 長さ[, 要素型])
    _check_seq(program.top_tapes, "top_tapes")
    top_tape_names = set()
    global_tape_types: dict = {}
    for entry in program.top_tapes:
        if not _is_seq(entry) or len(entry) not in (2, 3):
            _bad(f"top_tapes 要素 {entry!r} は (名前, 長さ[, 要素型]) "
                 "でなければならない")
        _check_name(entry[0], "top_tapes 名前")
        if not _is_int(entry[1]) or not (1 <= entry[1] <= 65534):
            _bad(f"tape {entry[0]!r} の長さ {entry[1]!r} が範囲外")
        if len(entry) == 3:
            ann = _check_type_ann(entry[2],
                                  f"top_tapes {entry[0]!r} 要素型")
            _expect_type(ann, global_tape_types.get(entry[0]),
                         f"大域 tape {entry[0]!r} の宣言")
            if ann is not None:
                global_tape_types[entry[0]] = ann
        top_tape_names.add(entry[0])
    # functions の形
    if not isinstance(program.functions, dict):
        _bad(f"functions {program.functions!r} は辞書でなければならない")
    fn_params = {}
    fn_param_types: dict = {}
    fn_return_types: dict = {}      # 注釈戻り型 (スカラーのみ)
    fn_return_ann: dict = {}        # 注釈戻り型 ('void' 含む)
    for name, fn in program.functions.items():
        _check_name(name, "関数名")
        if name in HELPER_DEPS:
            _bad(f"関数名 {name!r} は共有ヘルパ名と重なる")
        if name in ('main', 'global') or (
                name.startswith('glyph:')
                and name[len('glyph:'):].isdigit()):
            _bad(f"関数名 {name!r} は内部スコープ名と重なる")
        if not isinstance(fn, dict):
            _bad(f"関数 {name!r} の定義 {fn!r} は辞書でなければならない")
        unknown = sorted(set(fn) - {'params', 'body', 'param_types',
                                    'return_type', 'asm_restore'},
                         key=repr)
        if unknown:
            _bad(f"関数 {name!r} の未知キー {unknown!r}")
        if 'params' not in fn or 'body' not in fn:
            _bad(f"関数 {name!r} には params と body が必要である")
        _check_seq(fn['params'], f"関数 {name!r} params")
        _check_seq(fn['body'], f"関数 {name!r} body")
        params = list(fn['params'])
        for p in params:
            _check_name(p, f"関数 {name!r} 引数名")
        if len(set(params)) != len(params):
            _bad(f"関数 {name!r} の引数名が重複している: {params!r}")
        fn_params[name] = params
        if 'asm_restore' in fn \
                and not isinstance(fn['asm_restore'], bool):
            _bad(f"関数 {name!r} asm_restore {fn['asm_restore']!r} は bool でなければならない")
        if 'param_types' in fn:
            _check_seq(fn['param_types'], f"関数 {name!r} param_types")
            if len(fn['param_types']) != len(params):
                _bad(f"関数 {name!r} param_types の長さが params と"
                     f"合わない ({len(fn['param_types'])} != "
                     f"{len(params)})")
            fn_param_types[name] = [
                _check_type_ann(t, f"関数 {name!r} 引数 {p!r}")
                for p, t in zip(params, fn['param_types'])]
        if 'return_type' in fn:
            ret_ty = _check_type_ann(fn['return_type'],
                                     f"関数 {name!r} 戻り型",
                                     allow_void=True)
            if ret_ty is not None:
                fn_return_ann[name] = ret_ty
                if ret_ty != 'void':
                    fn_return_types[name] = ret_ty
    # 大域宣言 (prep decl) と大域 tape
    _check_seq(program.prep_stmts, "prep_stmts")
    globals_declared: set = set()
    _collect_decl_names(program.prep_stmts, globals_declared)
    global_tapes = set(top_tape_names)
    for st in program.prep_stmts:
        if _is_seq(st) and len(st) in (3, 4) and st[0] == 'tape' \
                and isinstance(st[1], str):
            global_tapes.add(st[1])
    # 大域型環境: prep decl/tape の注釈を先読みし、推論で確定する
    # 型は検証走査順に加わる。関数・グリフ文脈と共有する。
    global_types: dict = {}
    _collect_decl_type_anns(program.prep_stmts, global_types,
                            global_tape_types)
    # prep_call 注釈アンカーの種 (推論・検証で確定した型が混ざる
    # 前の、明示注釈だけの写し。round11)
    ann_global_types = dict(global_types)
    ann_global_tape_types = dict(global_tape_types)
    for name in global_tapes:
        if name in fn_params:
            _bad(f"tape名 {name!r} が関数名と重なる")
    fn_returns = {}
    for name, fn in program.functions.items():
        kinds: set = set()
        _scan_return_kinds(fn['body'], kinds)
        fn_returns[name] = ('mixed' if kinds == {'value', 'void'}
                            else 'value' if kinds == {'value'} else 'void')
    # 注釈戻り型と本体の return 形の整合 (仕様3.7 TH021)
    for name, ann in fn_return_ann.items():
        if (ann == 'void') != (fn_returns[name] == 'void'):
            _bad(f"関数 {name!r} の注釈戻り型 {ann} が本体の return 形"
                 f" ({fn_returns[name]}) と一致しない", code='TH021')
    # 未注釈シグネチャの本体確定分を推論し、注釈と合わせて
    # 全文脈の呼出・return 検査に使う (round6)。prep_call の
    # 生値境界検査は明示注釈を種とする確定分だけに適用する
    # ため注釈を別に保持する (round11)。
    ann_param_types = dict(fn_param_types)
    ann_return_types = dict(fn_return_types)
    fn_writes = _fn_write_sets(program, globals_declared,
                               global_tapes)
    fn_param_types, fn_return_types, fn_param_eq, fn_return_rel, \
        fn_return_global, fn_param_global, fn_global_eq, \
        fn_sig_constraints = \
        _infer_fn_signatures(
        program, fn_params, fn_returns, fn_param_types,
        fn_return_types, fn_return_ann, cvt_len, globals_declared,
        global_tapes, global_types, global_tape_types,
        fn_writes=fn_writes)
    # prep / 関数 AST
    prep_ctx = _AstCtx(kind='prep', what='prep_stmts',
                       functions=fn_params, fn_returns=fn_returns,
                       cvt_len=cvt_len,
                       globals_declared=globals_declared,
                       global_tapes=global_tapes,
                       tapes=top_tape_names,
                       global_types=global_types,
                       global_tape_types=global_tape_types,
                       fn_param_types=fn_param_types,
                       fn_return_types=fn_return_types,
                       fn_param_eq=fn_param_eq,
                       fn_return_rel=fn_return_rel,
                       fn_return_global=fn_return_global,
                       fn_param_global=fn_param_global,
                       fn_global_eq=fn_global_eq,
                      fn_sig_constraints=fn_sig_constraints,
                      fn_writes=fn_writes,
                      ann_global_types=ann_global_types,
                      ann_global_tape_types=ann_global_tape_types)
    _validate_stmts(program.prep_stmts, prep_ctx, "prep_stmts")
    # prep 等式・制約の文脈跨ぎ伝播 (round9): prep 外で書かれ
    # ない大域同士の等式・制約だけを関数・グリフ文脈へ種付け
    # する。書かれる大域を含むものは epoch 順序が文脈跨ぎでは
    # 保証できないため伝播しない (残FAIL)。種付け後に再推論し、
    # prep で確定した大域型・等式もシグネチャ推論へ反映する。
    outside_writes = _outside_global_writes(
        program, globals_declared, global_tapes, fn_writes)
    seed_alias = []
    if 'ALL' not in outside_writes:
        for a, neighbors in prep_ctx.alias.items():
            if a[0] not in ('global', 'gtape') \
                    or a in outside_writes:
                continue
            for b in neighbors:
                if b[0] in ('global', 'gtape') \
                        and b not in outside_writes \
                        and str(a) < str(b):
                    seed_alias.append((a, b))
    seed_constraints = _seeded_constraints(prep_ctx.constraints,
                                           outside_writes)
    seed_constraints = [c for c in seed_constraints
                        if all(k[0] in ('global', 'gtape', 'expr')
                               for k in c[1])]
    fn_param_types, fn_return_types, fn_param_eq, fn_return_rel, \
        fn_return_global, fn_param_global, fn_global_eq, \
        fn_sig_constraints = \
        _infer_fn_signatures(
        program, fn_params, fn_returns, ann_param_types,
        ann_return_types, fn_return_ann, cvt_len,
        globals_declared, global_tapes, global_types,
        global_tape_types, fn_writes=fn_writes,
        seed_alias=seed_alias, seed_constraints=seed_constraints)
    for name, fn in program.functions.items():
        what = f"関数 {name!r}"
        if fn_returns[name] == 'mixed':
            _bad(f"{what} に値 return と returnvoid が混在している")
        param_types = fn_param_types.get(name) or \
            [None] * len(fn_params[name])
        tokens = {pname: object() for pname in fn_params[name]}
        collect: list = []
        ctx = _AstCtx(kind='fn', what=what, functions=fn_params,
                      fn_returns=fn_returns, cvt_len=cvt_len,
                      globals_declared=globals_declared,
                      global_tapes=global_tapes,
                      declared=fn_params[name],
                      types=dict(zip(fn_params[name], param_types)),
                      binding=tokens,
                      global_types=global_types,
                      global_tape_types=global_tape_types,
                      fn_param_types=fn_param_types,
                      fn_return_types=fn_return_types,
                      return_type=fn_return_types.get(name),
                      param_tokens=tokens, collect_returns=collect,
                      fn_param_eq=fn_param_eq,
                      fn_return_rel=fn_return_rel,
                      alias=_seeded_alias(
                          seed_alias, fn_writes.get(name, set())),
                      constraints=_seeded_constraints(
                          seed_constraints,
                          fn_writes.get(name, set())),
                      fn_return_global=fn_return_global,
                      fn_param_global=fn_param_global,
                      fn_global_eq=fn_global_eq,
                      fn_sig_constraints=fn_sig_constraints,
                      fn_writes=fn_writes,
                      ann_global_types=ann_global_types,
                      ann_global_tape_types=ann_global_tape_types)
        for p in fn_params[name]:
            ctx.check_var_name(p, f"{what} 引数名")
        _validate_stmts(fn['body'], ctx, what)
        determined = {t for t, _o, _g, _k in collect if t is not None}
        if len(determined) > 1 and name not in fn_return_ann:
            # 推論で単一化できなかった確定 return 型同士の競合。
            _bad(f"{what} の return 型が一致しない "
                 f"({sorted(determined)})", code='TH017')
        if fn_returns[name] == 'value' \
                and not _definitely_returns_value(fn['body']):
            _bad(f"{what} は値 return する経路と落下する経路が混在している")
    # prep_call
    if program.prep_call is not None:
        pc = program.prep_call
        if not _is_seq(pc) or len(pc) != 3:
            _bad(f"prep_call {pc!r} は (関数名, 引数リスト, 相対CVT索引|None) "
                 "でなければならない")
        _check_name(pc[0], "prep_call 関数名")
        if pc[0] not in fn_params:
            _bad(f"prep_call の関数 {pc[0]!r} が未定義")
        _check_seq(pc[1], "prep_call 引数")
        if len(pc[1]) != len(fn_params[pc[0]]):
            _bad(f"prep_call 関数 {pc[0]!r} の引数数が合わない "
                 f"({len(pc[1])} != {len(fn_params[pc[0]])})")
        for arg in pc[1]:
            _check_int32(arg, "prep_call 引数")
        # prep_call は生値境界である: 引数は型なし int32 生値、
        # 戻り値は CVT スロットへの数値格納であり、従来形式では
        # int 計算結果や cast_px の px 数値をそのまま格納する
        # 正当な Program が存在する (test_integration2/3)。
        # 本体推論で確定した型をここへ適用すると後方互換を壊す
        # ため、prep_call の入出力型検査は明示注釈分だけに限る
        # (注釈 bool 仮引数の生値は 0/1、注釈戻り型は CVT 格納
        # の funits と照合。round3 からの契約)。round11 で、
        # 明示注釈を種として関係・大域関係・選言シグネチャで
        # 一意に定まる端点型までは伝播するようになった
        # (_prep_call_anchored_types)。round12 で、注釈剥離
        # 推論との差分で「注釈が無ければ確定しなかった」端点型
        # (局所 decl/lit・被呼出側注釈を種とする分) も加えた
        # (_prep_call_annotation_dependent_types)。注釈なし
        # でも確定する使用推論型を持ち込むことは依然しない
        # (残FAIL)。
        anchored = _prep_call_anchored_types(
            pc[0], ann_param_types, ann_return_types,
            ann_global_types, ann_global_tape_types,
            fn_param_eq, fn_return_rel, fn_param_global,
            fn_return_global, fn_global_eq, fn_sig_constraints)
        for ep, ty in _prep_call_annotation_dependent_types(
                program, pc[0], fn_params, fn_returns, cvt_len,
                globals_declared, global_tapes, global_types,
                global_tape_types, fn_writes, seed_alias,
                seed_constraints, fn_param_types,
                fn_return_types).items():
            old = anchored.get(ep)
            if old is not None and old != ty:
                _bad(f"prep_call 関数 {pc[0]!r} の注釈確定型が"
                     f"一致しない ({old} と {ty})", code='TH104')
            anchored[ep] = ty
        for i, arg in enumerate(pc[1]):
            if anchored.get(('param', i)) == 'bool' \
                    and arg not in (0, 1):
                _bad(f"prep_call 関数 {pc[0]!r} 第{i + 1}引数 {arg} は "
                     "bool 生値 0/1 でなければならない", code='TH104')
        if pc[2] is not None:
            _check_rel_cvt(pc[2], cvt_len, "prep_call")
            if fn_returns[pc[0]] == 'void':
                _bad(f"prep_call 関数 {pc[0]!r} は戻り値がないため "
                     "CVT へ書けない")
            _expect_type(anchored.get(('return',)), 'funits',
                         f"prep_call 関数 {pc[0]!r} の戻り値")
    # glyphs
    _check_seq(program.glyphs, "glyphs")
    seen_cps = set()
    for gi, gp in enumerate(program.glyphs):
        what = f"glyphs[{gi}]"
        if not isinstance(gp, GlyphProgram):
            _bad(f"{what} {gp!r} は GlyphProgram でなければならない")
        _check_no_extra_attrs(
            gp, ('unicode_cp', 'ops', 'ignore_dof', 'stab',
                 'scalar_stmts', 'asm_restore', 'gid', 'name'), what)
        if gp.unicode_cp is None and gp.gid is None and gp.name is None:
            _bad(f"{what} 対象指定 (unicode_cp/gid/name) が空",
                 code=mp.TH071)
        if gp.unicode_cp is not None:
            if not _is_int(gp.unicode_cp):
                _bad(f"{what} unicode_cp {gp.unicode_cp!r} は整数でなければならない")
            if not (0 <= gp.unicode_cp <= 0x10FFFF) \
                    or 0xD800 <= gp.unicode_cp <= 0xDFFF:
                _bad(f"{what} unicode_cp {gp.unicode_cp} が範囲外",
                     code=mp.TH071)
            if gp.unicode_cp in seen_cps:
                _bad(f"{what} unicode_cp U+{gp.unicode_cp:04X} が重複している "
                     "(後のグリフが前の生成を上書きする)")
            seen_cps.add(gp.unicode_cp)
        if gp.gid is not None and (not _is_int(gp.gid) or gp.gid < 0):
            _bad(f"{what} gid {gp.gid!r} が範囲外", code=mp.TH071)
        if gp.name is not None and (not isinstance(gp.name, str)
                                    or not gp.name):
            _bad(f"{what} name {gp.name!r} は非空文字列でなければならない")
        if not isinstance(gp.ignore_dof, bool):
            _bad(f"{what} ignore_dof {gp.ignore_dof!r} は bool でなければならない")
        if not isinstance(gp.asm_restore, bool):
            _bad(f"{what} asm_restore {gp.asm_restore!r} は bool でなければならない")
        _check_seq(gp.ops, f"{what} ops")
        for oi, o in enumerate(gp.ops):
            _validate_op(o, cvt_len, f"{what} ops[{oi}]")
        if gp.stab is not None:
            _validate_stab(gp.stab)
        _check_seq(gp.scalar_stmts, f"{what} scalar_stmts")
        ctx = _AstCtx(kind='glyph', what=f"{what} scalar_stmts",
                      functions=fn_params, fn_returns=fn_returns,
                      cvt_len=cvt_len,
                      globals_declared=globals_declared,
                      global_tapes=global_tapes,
                      global_types=global_types,
                      global_tape_types=global_tape_types,
                      fn_param_types=fn_param_types,
                      fn_return_types=fn_return_types,
                      fn_param_eq=fn_param_eq,
                      fn_return_rel=fn_return_rel,
                      alias=_seeded_alias(seed_alias, set()),
                      constraints=_seeded_constraints(
                          seed_constraints, set()),
                      fn_return_global=fn_return_global,
                      fn_param_global=fn_param_global,
                      fn_global_eq=fn_global_eq,
                      fn_sig_constraints=fn_sig_constraints,
                      fn_writes=fn_writes,
                      ann_global_types=ann_global_types,
                      ann_global_tape_types=ann_global_tape_types)
        _validate_stmts(gp.scalar_stmts, ctx, f"{what} scalar_stmts")
    _validate_stab_shift(program.stab_shift)
    if program.stab_shift is not None and not program.glyphs:
        _bad("stab_shift の適用先グリフがない")
    if program.strict_types:
        _strict_type_scan(program)


def _strip_type_annotations(node):
    """検証済み AST から型注釈末尾要素を取り除いた複写を返す。

    decl/lit/tape の第4/第3要素注釈だけを落とし、それ以外は形を
    保って再帰複写する。計画・生成段は従来形式だけを見るため、
    注釈の有無で生成バイト列は変わらない。"""
    if isinstance(node, tuple):
        if len(node) == 4 and node[0] == 'decl':
            return ('decl', node[1], _strip_type_annotations(node[2]))
        if len(node) == 3 and node[0] == 'lit':
            return ('lit', node[1])
        if len(node) == 4 and node[0] == 'tape':
            return ('tape', node[1], node[2])
        return tuple(_strip_type_annotations(x) for x in node)
    if isinstance(node, list):
        return [_strip_type_annotations(x) for x in node]
    return node


def _normalized_program(program: Program) -> Program:
    """型注釈を除去した Program 複写 (呼出側は変更しない)。"""
    return _dc_replace(
        program,
        glyphs=[_dc_replace(
            gp, scalar_stmts=_strip_type_annotations(gp.scalar_stmts))
            for gp in program.glyphs],
        functions={name: {'params': list(fn['params']),
                          'body': _strip_type_annotations(fn['body']),
                          **({'asm_restore': True}
                             if fn.get('asm_restore') else {})}
                   for name, fn in program.functions.items()},
        prep_stmts=_strip_type_annotations(program.prep_stmts),
        top_tapes=[(entry[0], entry[1]) for entry in program.top_tapes])


# --- when 生成 ---------------------------------------------------------------

def when_code(pt: int, axis: int, lo: int, hi: int, disp: int):
    """帯域内 9..56 は DELTAP、帯域外は MPPEM+SHPIX へ昇格 (C08)。
    区間は有効 ppem 域 1..65535 へ切り取り、空区間は TH235、
    ゼロ変位は命令も TH206/TH237 も出さない (仕様 5.4)。
    警告をコード順で返す。"""
    if not _is_int(pt) or pt < 0:
        raise GenerateError(mp.TH073, f"when 点 {pt!r} は非負整数でなければならない")
    _check_axis(axis, "when")
    if not _is_int(lo) or not _is_int(hi):
        raise GenerateError(
            mp.TH073, f"when 区間 ({lo!r}, {hi!r}) は整数対でなければならない")
    _check_int32(disp, "when 変位")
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


def _when_bands(merged, disp):
    """実効区間列を (昇格か, 帯域内区間列, 帯域外/昇格区間列) へ
    分ける (仕様5.4(5)。fullpath _when_bands と同一分割)。"""
    promoted = disp % 8 != 0 or abs(disp) > 64
    if promoted:
        return True, [], list(merged)
    in_band = [(max(lo, 9), min(hi, 56)) for lo, hi in merged
               if max(lo, 9) <= min(hi, 56)]
    out_band = []
    for lo, hi in merged:
        if lo < 9:
            out_band.append((lo, min(hi, 8)))
        if hi > 56:
            out_band.append((max(lo, 57), hi))
    return False, in_band, out_band


def _when_shpix_needed(npts: int, merged, disp) -> bool:
    """多頂点 when の昇格/帯域外 SHPIX が s_tmp を要するか。"""
    if disp == 0 or not merged or npts <= 1:
        return False
    return bool(_when_bands(merged, disp)[2])


def when_code_pts(pts, axis: int, intervals, disp: int, s_tmp=None):
    """1操作分の when 正規形 (仕様5.4(5)、K06 Modify)。

    intervals は実効区間列 (合併済みでなくてもよい。空区間成分の
    TH235 は呼出側が操作ごとに1回出すため、ここでは実効集合が
    空の場合のみ TH235 を返す)。単頂点は従来形 (when_code の
    区間ごとの列、警告は操作ごとに1回へ集約)。多頂点は帯域内を
    DELTAP 最大127 (arg, pt) ペアバッチ (帯域ごと、件数末尾)、
    昇格/帯域外を計画スロット s_tmp への事前格納 + 最大254頂点
    SLOOP バッチ (RS 読み出し) とする。s_tmp が計画に無い
    (None) 多頂点 SHPIX は逐次割当へ逃がさず TH073。
    戻り値: (bytecode, 警告コード順, s_tmp 使用有無)。"""
    pts = list(pts)
    for pt in pts:
        if not _is_int(pt) or pt < 0:
            raise GenerateError(
                mp.TH073, f"when 点 {pt!r} は非負整数でなければならない")
    _check_axis(axis, "when")
    _check_int32(disp, "when 変位")
    merged, _had_empty, _had_overlap = _merge_when_intervals(intervals)
    if not merged:
        return b'', ['TH235'], False
    if disp == 0 or not pts:
        return b'', [], False
    if len(pts) == 1:
        code, warnings = b'', []
        for lo, hi in merged:
            chunk, warn = when_code(pts[0], axis, lo, hi, disp)
            code += chunk
            warnings.extend(warn)
        return code, sorted(set(warnings)), False
    promoted, in_band, out_band = _when_bands(merged, disp)
    warnings = []
    if any(lo < 9 or hi > 56 for lo, hi in merged):
        warnings.append('TH206')
    if promoted:
        warnings.append('TH237')
    code = op('SVTCA0') if axis == 1 else op('SVTCA1')
    pairs_by_band: list[list[tuple[int, int]]] = [[], [], []]
    steps = disp // 8
    mag = 7 + steps if steps > 0 else 8 + steps
    for lo, hi in in_band:
        for ppem in range(lo, hi + 1):
            band = 0 if ppem <= 24 else 1 if ppem <= 40 else 2
            arg = ((ppem - (9 + 16 * band)) << 4) | mag
            pairs_by_band[band] += [(arg, pt) for pt in pts]
    for band, pairs in enumerate(pairs_by_band):
        for i in range(0, len(pairs), 127):
            chunk = pairs[i:i + 127]
            code += b''.join(P(arg) + PC32(pt) for arg, pt in chunk) \
                + P(len(chunk)) + bytes([[0x5D, 0x71, 0x72][band]])
    used_s_tmp = False
    if out_band:
        if not _is_int(s_tmp) or s_tmp < 0:
            raise GenerateError(
                mp.TH073,
                "多頂点 when SHPIX の s_tmp が計画に無い "
                f"(s_tmp={s_tmp!r})")
        used_s_tmp = True
        body = PC32(s_tmp) + PC32(disp) + op('WS') \
            + _batch_shpix(pts, s_tmp)
        if out_band == [(1, 65535)]:
            code += body
        else:
            conds = []
            for lo, hi in out_band:
                cond = op('MPPEM') + PC32(lo) + bytes([0x53])  # GTEQ
                if hi < 65535:
                    cond += op('MPPEM') + PC32(hi) + bytes([0x51]) \
                        + op('AND')                              # LTEQ
                conds.append(cond)
            cond = conds[0]
            for c in conds[1:]:
                cond += c + op('OR')
            code += cond + op('IF') + body + op('EIF')
    return code, sorted(warnings), used_s_tmp


def _parse_when_op(o):
    """when / when_pts / when_edge 操作を正規化する。when 系
    以外は None。

    戻り値: (種別, 点・点リストまたはエッジ名, 軸または None,
    生区間タプル, 合併区間列, 空区間有無, 重複区間有無, 変位)。
    形式不正は TH073 (軸・変位の形もここで検証する)。"""
    if not isinstance(o, (list, tuple)) or not o \
            or o[0] not in ("when", "when_pts", "when_edge"):
        return None
    if o[0] == "when" and len(o) == 5:
        _, pt, ax, intervals, disp = o
    elif o[0] == "when" and len(o) == 6:
        _, pt, ax, lo, hi, disp = o
        intervals = [(lo, hi)]
    elif o[0] == "when_pts" and len(o) == 5:
        _, pt, ax, intervals, disp = o
        pt = _check_pts(pt, "when_pts")
    elif o[0] == "when_edge" and len(o) == 4:
        _, pt, intervals, disp = o
        ax = None
    else:
        raise GenerateError(mp.TH073, f"when 操作 {o!r} の形式が不正")
    if ax is not None:
        _check_axis(ax, "when")
    _check_int32(disp, "when 変位")
    if isinstance(intervals, tuple) and len(intervals) == 2 \
            and all(_is_int(v) for v in intervals):
        intervals = [intervals]
    merged, had_empty, had_overlap = _merge_when_intervals(intervals)
    raw = tuple((iv[0], iv[1]) for iv in intervals)
    return o[0], pt, ax, raw, merged, had_empty, had_overlap, disp


def _when_op_pts(parsed):
    """_parse_when_op の結果から対象点リストを返す
    (when は単点、when_pts は点集合そのもの)。操作境界は
    op 自体が持ち、連続する同条件 when 列を束ねる推定は
    しない (K06 round7: 別々の PointRef 操作と EdgeRef
    1アクションを区別し、警告多重度・s_tmp 確保・生成形を
    操作単位で厳密に保つ)。"""
    return list(parsed[1]) if parsed[0] == "when_pts" \
        else [parsed[1]]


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
    asm_fns = frozenset()  # 入口/出口復元を出すユーザー関数名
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

    def _scratch_pool(self, scope):
        # MayLeakAsm オペランド保護 spill も呼出引数 spill と
        # 同じ計画プール・_scratch_depth 規律から取る (round10)。
        if self.plan is None:
            return None
        return self.plan.scratch_pools.get(scope, (0, 0))

    def _scratch_overflow(self, scope):
        raise GenerateError(
            mp.TH073, f"計画 scratch プール不足: scope={scope!r}")

    def _note_spill(self, slot):
        if self.used_slots is not None:
            self.used_slots.add(slot)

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
            # MayLeak ユーザー呼出引数が先行引数の後にある手組み
            # 直接 API 形は全引数 spill/再読込列で保護する
            # (tsc.Comp._hcall_code、round11)。内部 hcall は不変。
            return self._hcall_code(H.FID[e[1]], e[2], scope)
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
            return [self._tape_write(
                st, scope, base,
                self._clamp(n, len(st) > 4 and st[4]))]
        if k == 'tcompound':
            # E07 順序 + 5.5.1 MayLeakAsm s_addr/s_old 退避列
            # (tsc.Comp._tape_compound)。
            base, n = self._tape(scope, st[1])
            return [self._tape_compound(
                st, scope, base,
                self._clamp(n, len(st) > 5 and st[5]))]
        if k == 'dyn_shift':
            # Phase 3 動的変位 (仕様5.3(3)、C10): 解決済み点集合
            # へ変位式を単回評価して SHPIX。定数・動的・直接・
            # 別名を同一形で扱い、文脈 (条件付き含む) は scalar
            # 文ストリームの位置がそのまま決める。単点は
            # SVTCA; pt; dx; SHPIX、多点は dx を計画 s_tmp へ
            # 退避してから最大254点 SLOOP バッチ。dx が MayLeakAsm
            # 関数呼出を含む場合は dx を先に評価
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
                       and node[1] in self.may_leak_fns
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

    def compile_fn(self, name):
        # ソース経路の直接 asm 関数 (asm_restore) は入口
        # (引数格納後) と出口 (共有 __ret__ ラベル) に
        # RestoreDefaultGS を挿入する (仕様5.5.3節8項、
        # compiler38)。従来 Modify 生成はこれを出しておらず、
        # 呼出先 asm が変えた loop/ZP/丸めが呼出元へ漏れる
        # 形を fullpath 解析 (出口復元前提) が受理していた。
        # 直接 API の raw 関数は出力指定そのもの (呼出側 GS
        # を使う場合がある) なので復元を足さない。復元列は
        # 各即値を1要素ずつ消費するため呼出元残余・戻り値の
        # 上でも深度中立 (+1 ピーク)。
        if name not in self.asm_fns:
            return super().compile_fn(name)
        f = self.fns[name]
        sc = name
        code = b''
        for p in f['params']:
            code += tsc.PCS(self.slot(sc, p)) + op('SWAP') \
                + op('WS')
        items = [mp.GS_INIT] + self.B(f['body'], sc, None) \
            + [('label', '__ret__'), mp.GS_INIT]
        body = self.assemble(items)
        return tsc.PCS(self.fid[name]) + op('FDEF') + code \
            + body + op('ENDF')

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
        elif len(node) >= 2 and node[0] == 'hcall' \
                and node[1] in HELPER_DEPS:
            found.add(node[1])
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
# 現行の静的ピーク推定は stackpeak.py が担い、本表は参照されていない
# (compiler28 全数監査で INSTCTRL (1,0)->(2,0)・MINDEX (1,1)->(2,1)
# の食い違いだけ是正。ALIGNRP/SHPIX/IP/SHP は loop=1 の名目値)。
_STACK_EFFECT = {}
for _op in ('ADD', 'SUB', 'MUL', 'DIV', 'EQ', 'NEQ', 'LT', 'LTEQ', 'GT',
            'GTEQ', 'AND', 'OR', 'MIN', 'MAX'):
    _STACK_EFFECT[_op] = (2, 1)
for _op in ('NEG', 'ABS', 'NOT', 'FLOOR', 'CEILING', 'ROUND0', 'NROUND0'):
    _STACK_EFFECT[_op] = (1, 1)
for _op in ('POP', 'SRP0', 'SRP1', 'SRP2', 'SZPS', 'SLOOP', 'SMD', 'SCVTCI',
            'SSWCI', 'SSW', 'SDB', 'SDS', 'SCANCTRL', 'SCANTYPE',
            'MDAP0', 'MDAP1', 'UTP'):
    _STACK_EFFECT[_op] = (1, 0)
_STACK_EFFECT.update({
    'DUP': (1, 2), 'SWAP': (2, 2), 'CINDEX': (1, 1), 'MINDEX': (2, 1),
    'INSTCTRL': (2, 0),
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

# --- stab 本体 (Discrete/Continuous × All/RandomSinglePoint) ----------------

# FreeType TT_RunIns 総命令数上限 (仕様5.6.2(3) TH238)。
STAB_ALL_INS_CAP = 1_000_000

def stab_all_estimate(points, stepping, interval, default_amp,
                      exc_intervals=()):
    """select=All stab断片単独の推定実行命令数 (TH238判定用)。

    係数は仕様5.6.2(3)で固定された Standalone 正規生成の値と
    同一であり、Modify 生成も K06 round3 で同じ16倍アンロール
    ループ＋共有ヘルパ (schrage/signed_mod/lerp32) 形へ揃えた
    ため、両プロファイルで同じ推定式を使う。Modify 実コストは
    reports/round3-k06.md の INSCNT 実測で係数を検証し、
    round7 で振幅依存 (軸コストは bitlenあたり約8、2^27超は
    加速して低下) と例外選択
    (単点区間6・範囲区間11/区間/点。旧一律20は多区間で
    約10%過大) を再検証・是正した
    (fullpath.stab_all_estimate と同値であることは
    test_k06_round3.py で照合する)。lerp 項は round8 で
    連続 log 形 (2050*max(0, log2(k)-25.5) +
    900*frac(log2(k))) へ是正した: 旧 bitlen 段差は
    k=2^25 で跳ぶが実測は連続で、中域 k で最大約15%
    過大・高仮数部で過小だった。round8 格子実測
    (k=m*2^e, e=20..30, m={1,1.25,1.5,1.75,1.99},
    r_t={k/3,0.4k,k/2} の最悪標本) で lerp 項の
    推定/実測比は 0.87..1.23 から 0.96..1.10 へ縮小
    したが、未標本 r_t での数%の見逃しは残り得る。
    ホスト時刻最悪ケースは r_t~k/2 ではなく
    r_t=k/3..0.45k 付近である (round8 実測)。compiler8 で
    偶奇生成を signed_mod(u,2) 長除算からビット落とし＋
    tdiv_pos 高速パス半分へ替え、軸コストを |amp|=32 で
    3650 -> 2700、振幅0/巨大で 2450 -> 1520 へ再当てはめ
    した (Standalone 実測完走 Discrete 138 -> 184 点等。
    reports/compiler8-unintegrated.md)。
    exc_intervals は
    (lo, hi, amp, mask) の列で mask は None/0(X)/1(Y)。
    推定式自体は stab 断片単独で、既存ヒント・整列・when・
    compute・IUP は含まないが、警告判定と報告では実行単位
    ごとの合算推定 (_instruction_estimate、compiler178) へ
    加える。無警告は完走保証ではなく、途中打ち切りは保証外
    である (仕様5.6.2(3)・7.2(2) で明文化した制限であり、
    UNINTEGRATED 項目ではない)。"""
    def axis_cost(amp):
        if amp == 0 or abs(amp) >= 2147483647:
            return 1520
        bl = abs(amp).bit_length()
        return (2700 - 8 * (bl - 6)
                - 52 * max(0, bl - 27) ** 2)
    continuous = stepping == 'Continuous' and interval >= 2
    fields = 2 if continuous else 1
    lerp = 0
    if continuous:
        import math
        bl = max(1, int(interval).bit_length())
        lg = math.log2(max(1, int(interval)))
        lerp = 700 + 300 * bl
        if lg > 25:
            lerp += round(2050 * max(0.0, lg - 25.5)
                          + 900 * (lg - int(lg)))
    def point_cost(ax, ay):
        return fields * (axis_cost(ax) + axis_cost(ay)) \
            + (2 * lerp if continuous else 0)
    base_pt = point_cost(default_amp, default_amp)
    exc_sel = sum(6 if lo == hi else 11
                  for lo, hi, _amp, _mask in exc_intervals)
    total = 5600 * fields + points * (base_pt + exc_sel)
    for lo, hi, amp, mask in exc_intervals:
        ax = amp if mask in (None, 0) else 0
        ay = amp if mask in (None, 1) else 0
        total += (hi - lo + 1) * (point_cost(ax, ay) - base_pt)
    return total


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

    仕様5.6.2: RandomSinglePoint でも選択点について exceptions の
    振幅・軸マスクを適用する (default は例外に合致しない場合のみ)。
    Continuous は変位場 D_s と D_{s+1} の補間で、選択点がステップ
    間で移動した場合は旧選択点 (D_s->0) と新選択点 (0->D_{s+1})
    の両点を補間する。k=1 では r_t=0 で D=D_s のため次ステップを
    計算しない (t=2^31-1 でも s+1 を作らない)。"""
    info = _validate_stab(gp.stab)
    k = info['interval']
    select = info.get('select', 'All')
    stepping = info.get('stepping', 'Discrete')
    default = info.get('default', 0)
    amps = [(default, None)] * npts
    seen = set(); warnings = []; exc_pts = []
    for pts, disp, mask in info.get('exceptions', []):
        for pt in pts:
            if not (0 <= pt < npts):
                raise GenerateError(mp.TH073, f"stab 例外点 {pt} が範囲外")
            if pt in seen:
                warnings.append('TH203'); continue
            seen.add(pt); exc_pts.append(pt); amps[pt] = (disp, mask)
    if npts == 0:
        # 防御のみ: 輪郭数0グリフへの生成は extract_outline が
        # TH069 で止めるため到達しない。P=0 の stab 意味論は
        # 存在しない (K06 round7 死に条項整理)。
        return b'', warnings, None
    required = ['signed_tdiv', 'signed_mod', 'bitop', 'schrage']
    if stepping == 'Continuous' and k >= 2:
        required.append('lerp32')
    missing = [n for n in required if n not in fid_map]
    if missing:
        raise GenerateError(
            mp.TH073, f"stab 生成に必要なヘルパが計画に無い: {missing}")
    def V(n): return ('var', n)
    def L(v): return ('lit', v)
    def B(o, a, b): return ('bin', o, a, b)
    comp = tsc.Comp({})
    comp.next = slot_base
    comp.fid = dict(fid_map)
    scope = 'stab'
    items = []
    # 例外区間 (defaultと異なる (振幅,マスク) の連続run)。select=All
    # のループ内選択と TH238 推定の双方で使う。例外宣言数にのみ
    # 依存し、頂点数には依存しない。
    exc = []
    for pt in range(npts):
        if amps[pt] == (default, None):
            continue
        if exc and exc[-1][1] == pt - 1 and exc[-1][2:] == list(amps[pt]):
            exc[-1][1] = pt
        else:
            exc.append([pt, pt, amps[pt][0], amps[pt][1]])
    # TH238 (仕様5.6.2(3)): select=All の実行命令数は意味論上
    # O(P) で、推定が FreeType 上限を超える場合は警告する
    # (致命ではない。直接 Program API でも送出する。致命診断が
    # ある場合は例外で生成自体が止まるため警告は残らない)。
    stab_est = None
    if select == 'All':
        stab_est = stab_all_estimate(
            npts, stepping, k, default,
            [tuple(e) for e in exc])
        if stab_est > STAB_ALL_INS_CAP:
            warnings.append('TH238')
    # 固定部16スロット内: 基本12 + select=All の軸振幅選択3
    # (__ax/__ay/__aa)。Continuous select=All は並行RNGの
    # 次ステップ状態 __x1 を追加してちょうど16
    # (K06 round2 統合: フィールドテープ4P廃止、確保一律20。
    # round3: select=All を16倍アンロールループ化)。
    _vars = ['__t', '__s', '__r', '__x', '__u', '__dx', '__dy', '__pt',
             '__d0', '__pt0', '__dx0', '__dy0', '__ax', '__ay', '__aa']
    if stepping == 'Continuous' and k >= 2 and select == 'All':
        _vars.append('__x1')
    for var in _vars:
        items += comp.S(('decl', var, L(0)), scope, None)
    # ホスト時間読み出し (relocate 時は専用スロット)
    tslot = comp.slot(scope, '__t')
    items.append(PC32(stab_slot) + op('RS') + PC32(tslot) + op('SWAP') + op('WS'))
    items += comp.S(('assign', '__s', B('/', V('__t'), L(k))), scope, None)
    items += comp.S(('assign', '__r', B('%', V('__t'), L(k))), scope, None)
    items += comp.S(('if', B('<', V('__r'), L(0)),
                     [('assign', '__s', B('-', V('__s'), L(1))),
                      ('assign', '__r', B('+', V('__r'), L(k)))], None), scope, None)
    def advance(var='__x'):
        # Schrage RNG 進行は共有ヘルパ呼出 (仕様5.6.2(3))。
        # 旧 Modify 生成は算術を頂点ごとにインライン展開しており、
        # 約1,068B/点・約9,650命令/点 (Discrete) で P>=31 から
        # glyph命令長32,767B超の未捕捉例外、P>=62 で TH111 と
        # なり、総命令数上限より先にコード量で死んでいた
        # (reports/round3-k06.md 実測)。
        # tsc.Comp は hcall 式を持たないため生バイトで呼ぶ
        # (fullpath 側の hcall 展開と同形: 引数→FID→CALL)。
        return [PC32(comp.slot(scope, var)) + comp.E(V(var), scope)
                + PC32(fid_map['schrage']) + op('CALL') + op('WS')]
    def seed(step_expr, var='__x'):
        e = B('+', B('%', B('&', B('^', step_expr, L(gid * 32749)),
                            L(2147483647)), L(2147483646)), L(1))
        return comp.S(('assign', var, e), scope, None)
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
    # 軸ごとに非ゼロ変位があり得るか (SHPIX 省略判定。乱数消費は
    # 振幅・省略の有無によらず仕様どおり常に行う)。
    possible = [default != 0 or any(
        amps[pt][0] != 0 and amps[pt][1] in (None, axis)
        for pt in exc_pts) for axis in (0, 1)]

    def rsp_field(step_expr):
        """RandomSinglePoint の1ステップ分: __pt/__dx/__dy を確定する。

        X1 で選択点、X2/X3 を両軸の乱数として必ず消費する
        (仕様5.6.2-3)。振幅は選択点が例外に合致すればその値と
        軸マスク、しなければ default (マスクなし) を使う
        (仕様5.6.2-4、先勝ちは amps 構築時に解決済み)。"""
        out = seed(step_expr) + advance()  # X1 warmup = 選択用
        out += comp.S(('assign', '__pt', B('%', V('__x'), L(npts))),
                      scope, None)
        for axis in (0, 1):
            out += advance()
            out += comp.S(('assign', '__u', V('__x')), scope, None)
            var = '__dx' if axis == 0 else '__dy'
            out += comp.S(('assign', var, disp_expr(default)), scope, None)
            for pt in exc_pts:
                d, mask = amps[pt]
                e = disp_expr(d) if mask in (None, axis) else L(0)
                out += comp.S(
                    ('if', B('==', V('__pt'), L(pt)),
                     [('assign', var, e)], None), scope, None)
        return out

    def rsp_shpix():
        out = []
        for axis, axis_op in ((0, 'SVTCA1'), (1, 'SVTCA0')):
            if possible[axis]:
                var = '__dx' if axis == 0 else '__dy'
                out.append(op(axis_op) + comp.E(V('__pt'), scope)
                           + comp.E(V(var), scope) + op('SHPIX'))
        return out

    def lerp_shpix(axis_op, pt_expr, d0_expr, d1_expr):
        # lerp32(D0, D1, r_t, k): 引数を順に積み、頂上=最後の引数 (k)
        return (op(axis_op) + comp.E(pt_expr, scope)
                + comp.E(d0_expr, scope) + comp.E(d1_expr, scope)
                + comp.E(V('__r'), scope) + PC32(k)
                + PC32(fid_map['lerp32']) + op('CALL') + op('SHPIX'))

    def disp_assign(dst, uvar, ampvar):
        # 動的振幅形 (fullpath._stab_fragment と同形): 巨大振幅
        # (|amp|>=2^31-1、-2^31 の否定が負へ回る場合含む) では
        # 剰余を省略し u-1、通常は (u-1) mod (|amp|+1)。符号は
        # u 偶奇と amp 符号で反転する。論理 or を使い、bitop
        # ヘルパを頂点ごとに呼ばない (K06 round2)。
        out = []
        out += comp.S(('assign', '__aa', V(ampvar)), scope, None)
        out += comp.S(('if', B('<', V('__aa'), L(0)),
                       [('assign', '__aa', ('un', '-', V('__aa')))],
                       None), scope, None)
        out += comp.S(
            ('if', ('or', B('<', V('__aa'), L(0)),
                    B('>=', V('__aa'), L(2147483647))),
             [('assign', dst, B('-', V(uvar), L(1)))],
             [('assign', dst,
               B('%', B('-', V(uvar), L(1)),
                 B('+', V('__aa'), L(1))))]),
            scope, None)
        # u 偶奇は signed_mod(u, 2) で取らない: u > 33,554,431
        # (RNG 状態のほぼ全て) で tdiv_pos の31段長除算になり、
        # 軸・フィールドあたり3回の長除算の1つを占めていた。
        # ビット30..25を比較・減算で落とす (__aa は |amp| の
        # 使用後で空き) と __aa = u mod 2^25 <= 33,554,431 と
        # なり、偶奇は u と一致し、半分は tdiv_pos の DIV
        # 高速パスで取れる。u in [1, 2^31-2] の全てで厳密、
        # 意味論不変 (fullpath._stab_fragment と同形、
        # compiler8)。
        out += comp.S(('assign', '__aa', V(uvar)), scope, None)
        for _bit in range(30, 24, -1):
            out += comp.S(
                ('if', B('>=', V('__aa'), L(1 << _bit)),
                 [('assign', '__aa',
                   B('-', V('__aa'), L(1 << _bit)))], None),
                scope, None)
        out += comp.S(
            ('if', B('==',
                     B('-', V('__aa'),
                       B('*', L(2),
                         B('/', V('__aa'), L(2)))),
                     L(1)),
             [('assign', dst, ('un', '-', V(dst)))], None),
            scope, None)
        out += comp.S(('if', B('<', V(ampvar), L(0)),
                       [('assign', dst, ('un', '-', V(dst)))], None),
                      scope, None)
        return out

    def all_loop():
        """select=All: 16倍アンロールループ (仕様5.6.2(3))。

        コード量・Storage は P によらず O(1) (例外区間数には
        依存する)。実行命令数は意味論上 O(P) のままで、上限
        超過は TH238 警告で示す。Continuous k>=2 は並行RNG
        (__x=D_s、__x1=D_{s+1}) で乱数消費順 (頂点順に X,Y)
        を両フィールドで保つ。k=1 / Discrete は1フィールドで
        次ステップを作らない (t=2^31-1 でも溢れない)。"""
        continuous = stepping == 'Continuous' and k >= 2
        out = seed(V('__s')) + advance()          # X1 warmup
        if continuous:
            out += seed(B('+', V('__s'), L(1)), '__x1') \
                + advance('__x1')
        def point_items():
            o = []
            o += comp.S(('assign', '__ax', L(default)), scope, None)
            o += comp.S(('assign', '__ay', L(default)), scope, None)
            for elo, ehi, eval_, emask in exc:
                cond = B('==', V('__pt'), L(elo)) if elo == ehi else \
                    ('and', B('>=', V('__pt'), L(elo)),
                     B('<=', V('__pt'), L(ehi)))
                body = [('assign', '__ax',
                         L(eval_ if emask in (None, 0) else 0)),
                        ('assign', '__ay',
                         L(eval_ if emask in (None, 1) else 0))]
                o += comp.S(('if', cond, body, None), scope, None)
            for axis, axis_op in ((0, 'SVTCA1'), (1, 'SVTCA0')):
                ampvar = '__ax' if axis == 0 else '__ay'
                o += advance()
                o += disp_assign('__d0', '__x', ampvar)
                if continuous:
                    o += advance('__x1')
                    # __dx を D_{s+1} 変位の一時置きに再利用する
                    o += disp_assign('__dx', '__x1', ampvar)
                    o.append(
                        comp.E(B('==', V('__r'), L(0)), scope)
                        + op('IF')
                        + b''.join(comp.S(
                            ('assign', '__dy', V('__d0')),
                            scope, None))
                        + op('ELSE')
                        + (PC32(comp.slot(scope, '__dy'))
                           + comp.E(V('__d0'), scope)
                           + comp.E(V('__dx'), scope)
                           + comp.E(V('__r'), scope) + PC32(k)
                           + PC32(fid_map['lerp32']) + op('CALL')
                           + op('WS'))
                        + op('EIF'))
                else:
                    o += comp.S(('assign', '__dy', V('__d0')),
                                scope, None)
                o.append(op(axis_op) + comp.E(V('__pt'), scope)
                         + comp.E(V('__dy'), scope) + op('SHPIX'))
            o += comp.S(('assign', '__pt',
                         B('+', V('__pt'), L(1))), scope, None)
            return o
        out += comp.S(('assign', '__pt', L(0)), scope, None)
        ls, le = comp.newlab('stabS'), comp.newlab('stabE')
        out += [('label', ls),
                ('jrof', le, comp.E(B('<', V('__pt'), L(npts)),
                                    scope))]
        for _j in range(16):
            # 端数ガード: P を超えた頂点は乱数を消費しない
            out.append(comp.E(B('<', V('__pt'), L(npts)), scope)
                       + op('IF'))
            out += point_items()
            out.append(op('EIF'))
        out += [('jmp', ls), ('label', le)]
        return out

    if select == 'All':
        items += all_loop()
        if comp.next > tape_base:
            raise GenerateError(mp.TH073, "stab 変数確保が固定部を超える")
    elif stepping == 'Discrete' or k == 1:
        # Continuous でも k=1 は r_t=0 で D=D_s。次ステップ s+1 は
        # 計算しない (仕様5.6.2-3: t=2^31-1 でも溢れない)。
        items += rsp_field(V('__s')) + rsp_shpix()
    elif select == 'RandomSinglePoint':
        # D_s は旧選択点のみ、D_{s+1} は新選択点のみ非ゼロ。
        # 同一点ならその点を、移動していれば両点を 0 との間で
        # 補間する (仕様5.6.2-5 の全頂点統一式の等価形)。
        items += rsp_field(V('__s'))
        for dst, src in (('__pt0', '__pt'), ('__dx0', '__dx'),
                         ('__dy0', '__dy')):
            items += comp.S(('assign', dst, V(src)), scope, None)
        items += rsp_field(B('+', V('__s'), L(1)))
        if comp.next > tape_base:
            raise GenerateError(mp.TH073, "stab 変数確保が固定部を超える")
        items.append(comp.E(B('==', V('__pt0'), V('__pt')), scope)
                     + op('IF'))
        for axis, axis_op in ((0, 'SVTCA1'), (1, 'SVTCA0')):
            if possible[axis]:
                var = '__dx' if axis == 0 else '__dy'
                items.append(lerp_shpix(axis_op, V('__pt'),
                                        V(var + '0'), V(var)))
        items.append(op('ELSE'))
        for axis, axis_op in ((0, 'SVTCA1'), (1, 'SVTCA0')):
            if possible[axis]:
                var = '__dx' if axis == 0 else '__dy'
                items.append(lerp_shpix(axis_op, V('__pt0'),
                                        V(var + '0'), L(0)))
                items.append(lerp_shpix(axis_op, V('__pt'),
                                        L(0), V(var)))
        items.append(op('EIF'))
    if info.get('inject'):
        pg = (gid * 32749) % npts
        delta = ((gid % 7) + 1) * (1 if gid % 2 == 0 else -1)
        items.append(op('SVTCA0' if gid % 2 == 0 else 'SVTCA1')
                     + PC32(pg) + PC32(delta) + op('SHPIX'))
    # 生成実使用 (comp.next まで) が計画確保量以下であることを照合する。
    # 確保量は stepping/P によらず一律20 (storage_plan.stab_alloc)。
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
    return code, warnings, stab_est


# --- 生成本体 ----------------------------------------------------------------

def _batch_shpix(pts, slot):
    code = b''
    for i in range(0, len(pts), 254):
        ch = pts[i:i + 254]
        code += (P(len(ch)) + op('SLOOP')
                 + b''.join(PC32(p) for p in ch)
                 + PC32(slot) + op('RS') + op('SHPIX'))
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
        if gp.stab is not None:
            stab_extra.update(('signed_tdiv', 'signed_mod', 'bitop',
                               'schrage'))
            if gp.stab.get('stepping') == 'Continuous':
                stab_extra.add('lerp32')
    if stab_extra:
        helpers = needed_helpers({**scan_src, '__stab__': {
            'params': [], 'body': [('return', ('bin', '/', ('lit', 1),
            ('bin', '%', ('bin', '&', ('bin', '^', ('lit', 1), ('lit', 2)),
             ('lit', 3)), ('lit', 4))))]}})
        if stab_extra - set(helpers):
            order = []

            def _visit(n):
                for d in HELPER_DEPS[n]:
                    _visit(d)
                if n not in order:
                    order.append(n)

            for n in helpers + sorted(stab_extra):
                _visit(n)
            helpers = order
    # tz ゼロ初期化階層 (仕様3.3): 大域 tape (top/prep) とグリフ
    # tape のうち最長 N>16 の必要段 tz_0..tz_k のみを参照する。
    # fn 内 tape は初期化列を持たない (宣言自体が TH045) ため数えない。
    tape_lengths = [entry[1] for entry in program.top_tapes]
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


def _glyph_needs_shift(gp: GlyphProgram, font=None,
                       selector_band=None) -> bool:
    if any(isinstance(o, (list, tuple)) and o
           and ((o[0] == 'shift' and len(o) > 1
                 and isinstance(o[1], (list, tuple)) and o[1]
                 and o[1][0] == 'edge')
                or o[0] == 'shift_pts') for o in gp.ops):
        return True
    # 多点 dyn_shift は変位単回評価の s_tmp が要る
    if any(isinstance(node, tuple) and len(node) >= 2
           and node[0] == 'dyn_shift' and len(node[1]) > 1
           for node in _walk_ast(gp.scalar_stmts)):
        return True
    # 多頂点 when の昇格/帯域外 SHPIX は計画 s_tmp (既存 shift
    # スロットと共用) が要る (仕様5.4(5))。純帯域内 DELTAP・
    # 単頂点・ゼロ変位・空区間は確保しない。形式不正の when は
    # ここでは確保せず、生成段の診断へ委ねる。
    i = 0
    while i < len(gp.ops):
        o = gp.ops[i]
        if not isinstance(o, (list, tuple)) or not o \
                or o[0] not in ("when", "when_pts", "when_edge"):
            i += 1
            continue
        try:
            parsed = _parse_when_op(o)
            i += 1
            # when/when_pts は点数が op 自体から決まる (束ね推定
            # なし)。when_edge のみ抽出して決める。
            npts = None if o[0] == "when_edge" \
                else len(_when_op_pts(parsed))
        except GenerateError:
            i += 1
            continue
        _kind, target, _ax, _raw, merged, _empty, _overlap, disp = parsed
        if not _when_shpix_needed(2, merged, disp):
            continue            # 昇格/帯域外でなければ s_tmp 不要
        if npts is not None:
            if npts > 1:
                return True
            continue
        # when_edge: 構成頂点が2つ以上なら確保。抽出できない
        # 場合は安全側に確保し、本来の診断は生成段で出す。
        if font is None:
            return True
        try:
            gid = _resolve_gp(font, gp)
            contours, contour_flags = extract_outline(font, gid)
            flagged = [[(x, y, contour_flags[ci][k])
                        for k, (x, y) in enumerate(c)]
                       for ci, c in enumerate(contours)]
            g = geo.Glyph(flagged, capH=cap_height_ref(font))
            upem = font["head"].unitsPerEm
            g.band = (mp.selector_band(upem) if selector_band is None
                      else selector_band)
            if len(g.sel_edge(target)['pts']) > 1:
                return True
        except Exception:  # noqa: BLE001 - 診断は生成段が本来の形で出す
            return True
    return False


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
              splan: _splan.StoragePlan, helpers: list[str],
              selector_band: int | None = None):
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
    user_fn_codes: list[bytes] = []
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
            if f.get('asm_restore'))
        # 保護列トリガはガード変換前の本体から求める。
        comp.may_leak_fns = tsc.may_leak_fns(program.functions)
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
                user_fn_codes = [comp.compile_fn(n)
                                 for n in program.functions]
                user_fpgm = b''.join(user_fn_codes)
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
                code = b''.join(PC32(a) for a in reversed(args))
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
            # ソース経路 prep に直接 asm があれば prep 末尾に
            # RestoreDefaultGS を出す (仕様5.5.4節、compiler38)。
            # 従来 Modify 生成はこれを出しておらず、prep asm が
            # 変えた loop/ZP/丸めがグリフ入口へ漏れていた。
            # shadow 保存の後 (Standalone と同順序)。直接 API
            # の raw prep は出力指定そのものなので足さない。
            if program.prep_asm_restore:
                prep_items.append(mp.GS_INIT)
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
    # F5: gid -> [(kind, bytes|int)] 生成部品列。kind='code' は
    # バイトコード静的推定、'stab_all' は固定係数式の点推定。
    ins_parts: dict[int, list] = {}
    gids: dict[int, int] = {}
    warnings: list[str] = list(program.warnings)
    for gi, gp in enumerate(program.glyphs):
        gid = _resolve_gp(font, gp)
        if gid in glyph_instr:
            raise GenerateError(
                mp.TH073,
                f"glyphs[{gi}] は gid={gid} へ写り、"
                "前のグリフ生成を上書きする")
        if gp.unicode_cp is not None:
            gids[gp.unicode_cp] = gid
        if not gp.ops and not gp.scalar_stmts and gp.stab is None \
                and program.stab_shift is None \
                and not gp.asm_restore:
            # 空操作対象 ([[modify.glyphs]] の宣言なし指定等):
            # 幾何拘束が無いので DoF 判定対象にしない。生成列は
            # 空 (replace では既存命令の明示除去、keep-append では
            # 無操作)。shadow 復元対象なら復元列だけは出す。
            code = b''
            if splan.shadow_targets and gi in splan.restore_glyphs:
                code = _shadow_restore_code(splan)
                for gslot, shadow in splan.shadow_targets:
                    used_slots.update((gslot, shadow))
            glyph_instr[gid] = code
            ins_parts[gid] = [('code', code)] if code else []
            continue
        contours, contour_flags = extract_outline(font, gid)
        starts = []
        acc = 0
        for c in contours:
            starts.append(acc)
            acc += len(c)
        # K04: extraction must see on/off-curve flags (dropping
        # them made every vertex on-curve and material judgment
        # ran on the control-point chord polygon, spec 3.6.1-5
        # MUST NOT), the CapHeight reference, and the UPEM band.
        flagged = [[(x, y, contour_flags[ci][k])
                    for k, (x, y) in enumerate(c)]
                   for ci, c in enumerate(contours)]
        g = geo.Glyph(flagged, capH=cap_height_ref(font))
        if selector_band is not None and (not isinstance(
                selector_band, int) or isinstance(selector_band, bool)
                or selector_band < 0):
            raise GenerateError(
                mp.TH073, f"selector_band {selector_band!r} は非負整数でなければならない")
        g.band = (mp.selector_band(upem) if selector_band is None
                  else selector_band)
        geo_ops = []
        extra = b''          # IUP 前へ挿入する生成列 (shift/curve/when)
        touched = {0: set(), 1: set()}
        # when の重複変位検出 (仕様5.4: 別ブロック/同一アーム内の
        # 同一点・同軸・重複区間・非ゼロ変位は TH203 + 加算適用。
        # 同一操作内の重複区間は合併して二重変位にしない)。
        when_seen: list[tuple[int, int, list]] = []
        shift_slot = splan.shift_slots.get(gi)
        oi = 0
        while oi < len(gp.ops):
            o = gp.ops[oi]
            oi += 1
            if o[0] == "constrain":
                _, sname, dim, rel_cvt = o
                if not (0 <= rel_cvt < len(program.cvt)):
                    raise GenerateError(
                        mp.TH073, f"constrain の相対CVT索引 {rel_cvt} が範囲外")
                geo_ops.append(("constrain", sname, dim, base_cvt + rel_cvt))
            elif o[0] == "constrain_pts":
                _, outer_pts, inner_pts, ax, rel_cvt = o
                _check_axis(ax, "constrain_pts")
                if not (0 <= rel_cvt < len(program.cvt)):
                    raise GenerateError(
                        mp.TH073, f"constrain の相対CVT索引 {rel_cvt} が範囲外")
                for pt in list(outer_pts) + list(inner_pts):
                    if not (0 <= pt < acc):
                        raise GenerateError(
                            mp.TH073, f"constrain 点 {pt} が範囲外")
                geo_ops.append(("constrain_pts", list(outer_pts),
                                list(inner_pts), ax,
                                base_cvt + rel_cvt))
            elif o[0] == "shift":
                _, tgt, ax, dx = o
                _check_axis(ax, "shift")
                _check_int32(dx, "shift 変位")
                extra += op('SVTCA0') if ax == 1 else op('SVTCA1')
                if tgt[0] == 'edge':
                    try:
                        e = g.sel_edge(tgt[1])
                    except geo.Undef as ex:
                        raise GenerateError(getattr(ex,'code',TH004), f"セレクタ未定義: {ex}") from ex
                    pts = e['pts']
                    extra += P(shift_slot) + PC32(dx) + op('WS')
                    extra += _batch_shpix(pts, shift_slot)
                    used_slots.add(shift_slot)
                    touched[ax].update(pts)
                elif tgt[0] == 'pt':
                    try:
                        p = g.extreme(tgt[1], tgt[2])
                    except geo.Undef as ex:
                        raise GenerateError(
                            getattr(ex, 'code', TH004),
                            f"セレクタ未定義: {ex}") from ex
                    extra += PC32(p) + PC32(dx) + op('SHPIX')
                    touched[ax].add(p)
                else:
                    raise GenerateError(mp.TH073, f"shift 対象 {tgt!r} が不正")
            elif o[0] == "shift_pts":
                # 解決済み点集合への Shift (別名 EdgeRef/PointRef 等)。
                # s_tmp は計画エフェメラル内の確保スロットで、既存
                # Storage を踏まない。
                _, pts, ax, dx = o
                _check_axis(ax, "shift_pts")
                _check_int32(dx, "shift 変位")
                for pt in pts:
                    if not _is_int(pt) or not (0 <= pt < acc):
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
            elif o[0] in ("when", "when_pts", "when_edge"):
                # 1操作単位で生成する: when_edge は構成頂点集合、
                # when_pts は解決済み点集合 (ソース経路の
                # EdgeRef/PointRef 1アクション)、when は単頂点。
                # 連続する同条件 when 列は束ねない (K06 round7)。
                # 警告は操作ごとに1回
                # (TH203/206/235/237 の多重度保持)。
                if o[0] in ("when", "when_pts"):
                    parsed = _parse_when_op(o)
                    pts = _when_op_pts(parsed)
                    _kind, _target, ax, _raw, merged, had_empty, \
                        had_overlap, disp = parsed
                else:
                    _kind, ename, _ax, _raw, merged, had_empty, \
                        had_overlap, disp = _parse_when_op(o)
                    try:
                        e = g.sel_edge(ename)
                    except geo.Undef as ex:
                        raise GenerateError(getattr(ex,'code',TH004), f"セレクタ未定義: {ex}") from ex
                    ax, pts = e['axis'], list(e['pts'])
                _check_axis(ax, "when")
                if had_empty:
                    warnings.append('TH235')
                if had_overlap and disp != 0:
                    warnings.append('TH203')
                for pt in pts:
                    if not _is_int(pt) or not (0 <= pt < acc):
                        raise GenerateError(mp.TH073, f"when 点 {pt} が範囲外")
                if disp != 0 and merged and any(
                        pt == spt and ax == sax and any(
                            lo <= shi and slo <= hi
                            for lo, hi in merged
                            for slo, shi in smerged)
                        for pt in pts
                        for spt, sax, smerged in when_seen):
                    warnings.append('TH203')
                if merged:
                    code, warn, used_s_tmp = when_code_pts(
                        pts, ax, merged, disp, s_tmp=shift_slot)
                    extra += code
                    warnings.extend(warn)
                    if used_s_tmp:
                        # 計画スロットのみ使用。範囲照合は生成後の
                        # check_slots (計画外は TH073/TH116)。
                        used_slots.add(shift_slot)
                    if disp != 0:
                        when_seen.extend(
                            (pt, ax, merged) for pt in pts)
                    # 空区間 (実効 ppem 集合なし) は DoF に算入しない。
                    touched[ax].update(pts)
            else:
                # 解決済み op の点範囲検証 (名前形式は compile_geo
                # が単一抽出APIで解決するため対象外)
                _pts = []
                if o[0] == "align" and o[1][0] == "raw":
                    _pts = [o[1][1]]
                elif o[0] == "align_pair":
                    _pts = list(o[1]) + list(o[2])
                    _check_axis(o[3], "align_pair")
                elif o[0] in ("align_pts", "touch_pts"):
                    _pts = list(o[1])
                    _check_axis(o[2], o[0])
                elif o[0] == "interp":
                    _pts = [o[1], o[2], o[3]]
                    _check_axis(o[4], "interp")
                for pt in _pts:
                    if not _is_int(pt) or not (0 <= pt < acc):
                        raise GenerateError(
                            mp.TH073, f"{o[0]} 点 {pt} が範囲外")
                geo_ops.append(o)
        for node in _walk_ast(gp.scalar_stmts):
            if isinstance(node, tuple) and len(node) >= 3 \
                    and node[0] == 'dyn_shift':
                _check_axis(node[2], "dyn_shift")
                for pt in node[1]:
                    if not _is_int(pt) or not (0 <= pt < acc):
                        raise GenerateError(
                            mp.TH073, f"dyn_shift 点 {pt} が範囲外")
                touched[node[2]].update(node[1])
        try:
            # MIRP cut-in 仕様 (5.7.7.5): Keep+Append は MIRP[0x00]、
            # Replace は通常フラグ。AlignToGrid は通常フラグのまま。
            # scalar 文ストリームは Phase 3 として Phase 2 後・
            # Phase 5 IP 前へ置く (仕様5.3(3)。when/curve の
            # extra は従来どおり IUP 前)。Phase 3 に直接 asm が
            # あるソースグリフ (asm_restore) は Phase 3 完了直後
            # (Phase 4 開始直前) に RestoreDefaultGS 42バイトを
            # 出し、asm が変えた loop/ZP/丸め/delta_base 等を
            # when (Phase 4)・IP (Phase 5)・IUP (Phase 6)・
            # stab (Phase 7) へ漏らさない (仕様5.3節3項(ii)、
            # compiler39)。深度中立 (+1 ピーク) で、長さ・
            # ピークは生成列そのものから算定されるため
            # TH111/TH113・maxStackElements へ自動で算入される。
            # 直接 API の raw グリフは既定 asm_restore=False で
            # 従来バイトのまま (出力指定そのもの)。
            phase3 = glyph_scalar.get(gi, b'')
            if gp.asm_restore:
                phase3 += mp.GS_INIT
            code, geo_touched = geo.compile_geo(
                g, geo_ops, preserve=False, ignore_dof=True,
                constrain_flags=0x00 if keep_append else None,
                phase3=phase3)
        except geo.DoF as e:
            raise GenerateError(TH002, f"DoF 未解決: {e}") from e
        except geo.Undef as e:
            raise GenerateError(getattr(e, 'code', TH004),
                                f"セレクタ未定義: {e}") from e
        except geo.Ambiguous as e:
            raise GenerateError(
                TH067, f"セレクタ抽出が曖昧: {e}") from e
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
        _parts = [('code', code)]
        if gp.stab is not None:
            fid_map = {n: base_fdef + i for i, n in enumerate(helpers)}
            scode, swarn, stab_est = _stab_code(
                gp, gid, acc, stab_slot if stab_slot is not None else 0,
                splan.stab_bases[gi], splan.stab_allocs[gi], fid_map)
            _parts.append(('stab_all', stab_est)
                          if stab_est is not None
                          else ('code', scode))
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
            shift_code = (op('SVTCA0') if ax == 1 else op('SVTCA1'))
            shift_code += P(slot) + op('RS') + op('IF')
            shift_code += P(pt) + PC32(disp) + op('SHPIX')
            shift_code += op('EIF')
            code += shift_code
            _parts.append(('code', shift_code))
            used_slots.add(slot)
        glyph_instr[gid] = code
        ins_parts[gid] = _parts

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
    # User-function CALL peak: the function's own CFG peak
    # (entry-relative), composed at the call site by
    # stackpeak, iterated to a fixpoint over the call graph
    # (K06 round8).  The old flat 16 understated any body
    # peaking above 16 (e.g. a >> expression at 64) when
    # called on a nonempty stack, and overstated small
    # bodies.  A call cycle (source route: TH019; direct
    # API) grows every iteration and is capped at 257 so
    # the declared-limit check below stops it as TH073.
    fn_items = list(program.functions.items())
    for i, (fname, fdef) in enumerate(fn_items):
        fid_peak[base_fdef + len(helpers) + i] = (
            0, len(fdef.get('params', [])), 1)
    for _round in range(len(fn_items) + 2):
        changed = False
        for i, (fname, fdef) in enumerate(fn_items):
            fid = base_fdef + len(helpers) + i
            if i >= len(user_fn_codes):
                continue
            pk = min(static_stack_peak(user_fn_codes[i],
                                       fid_peak), 257)
            if pk > fid_peak[fid][0]:
                fid_peak[fid] = (pk, fid_peak[fid][1], 1)
                changed = True
        if not changed:
            break
    else:
        for i in range(len(fn_items)):
            fid = base_fdef + len(helpers) + i
            if fid_peak[fid][0] < 257:
                # Still growing after len+2 rounds: a call
                # cycle, not a DAG chain.
                fid_peak[fid] = (257, fid_peak[fid][1], 1)
    peak = 0
    chunk_peaks = {'prep': 0, 'fpgm': 0, 'glyph': {}}
    if prep:
        chunk_peaks['prep'] = static_stack_peak(prep, fid_peak)
    if user_fpgm:
        chunk_peaks['fpgm'] = static_stack_peak(user_fpgm, fid_peak)
    for _gid, _chunk in glyph_instr.items():
        if _chunk:
            chunk_peaks['glyph'][_gid] = static_stack_peak(
                _chunk, fid_peak)
    peak = max([chunk_peaks['prep'], chunk_peaks['fpgm']]
               + list(chunk_peaks['glyph'].values()) + [0])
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
        or any(gp.stab is not None for gp in program.glyphs),
        max_stack=max(peak, 1),
        max_twilight=program.max_twilight,
        metrics=dict(program.metrics),
        kerning=list(program.kerning),
    )
    # 警告多重度は操作ごとに保持し、コード順で安定に並べる
    # (仕様5.4: TH206/TH203 等は操作ごとに発行)。ただし
    # program.warnings (ソース検証段 = fullpath 診断の伝播) と
    # 生成段が同一警告を再導出する分は二重計上しない: コード
    # ごとに検証段の件数を上限として生成段分を相殺する
    # (多重集合の最大合流)。検証段に無い生成段警告・件数が
    # 上回る分はそのまま残る。
    from collections import Counter
    pre_warnings = list(program.warnings)
    remaining = Counter(pre_warnings)
    excess = []
    for w in warnings[len(pre_warnings):]:
        if remaining[w] > 0:
            remaining[w] -= 1
        else:
            excess.append(w)
    return payload, gids, sorted(pre_warnings + excess), helpers, \
        peak, used_slots, chunk_peaks, ins_parts


def _check_raw_cvt_refs(font, config, program, modes, bases):
    """raw 命令列の絶対 CVT 添字が出力 CVT 範囲内と証明できるか。

    compiler73: 相対 CVT 索引 (rcvt 式・constrain・prep_call)
    は従来どおり _validate_program が範囲検査するが、raw
    (直接 Program API の ('raw', bytes) と、Modify ソース
    経路 asm のうち再配置不能として止まらない
    MIAP/MIRP/DELTAC) の絶対 CVT 添字は未検査だった。
    負の定数添字・出力 CVT 件数以上の定数添字・上界/下界の
    証明できない動的添字が診断なく受理され、cvt テーブルが
    無い/足りないフォントへ範囲外 CVT 参照命令列が出力
    されていた (安全側でない既存受理)。

    ここでは storage_plan の区間解析で添字区間が
    [0, 出力CVT件数) に収まると証明できる参照だけを通し、
    証明できない参照は既存コード TH073 で止める (新規診断
    コードなし。パディングで計上する形は、直接 API raw が
    出力指定そのものである従来裁定と cvt=keep の競合を
    壊すため採らない)。出力 CVT 件数はモードで決まる:
    keep-append は BaseCVT (既存件数と保持実使用要求量の
    大きい方) + 生成エントリ数、replace は生成エントリ数、
    keep は既存件数と保持実使用要求量 (適用段のパディング
    と同じ対象グリフ除外) の大きい方である。正常入力
    (範囲内と証明できる参照のみ) の生成バイトは不変である。
    """
    refs = _splan.collect_raw_cvt(
        program.prep_stmts,
        [gp.scalar_stmts for gp in program.glyphs],
        program.functions)
    if not refs:
        return
    mode = modes["cvt"]
    if mode == "keep-append":
        total = bases.base_cvt + len(program.cvt)
    elif mode == "replace":
        total = len(program.cvt)
    else:                                   # keep
        # 未実体化 lazy 入力では cvt を実体化せず生長から数える。
        _cvt_table, _cvt_raw = mp._table_state(font, "cvt ")
        if _cvt_table is not None:
            total = len(getattr(_cvt_table, "values", None) or [])
        elif _cvt_raw is not None:
            total = len(_cvt_raw) // 2
        else:
            total = 0
        targets = set()
        for gp in program.glyphs:
            try:
                targets.add(_resolve_gp(font, gp))
            except Exception:               # 解決不能は後段の診断に任せる
                targets = None
                break
        if targets is not None:
            full_modes = {c: config.component_mode(c) for c in
                          ("fpgm", "prep", "cvt", "glyph_instr",
                           "gasp")}
            retained = mp._retained_resource_requirements(
                font, full_modes, targets=targets)[1]
            total = max(total, retained)
    for ref in refs:
        lo, hi = ref['interval']
        if lo is not None and hi is not None \
                and 0 <= lo and hi < total:
            continue
        if ref['context'] == 'prep':
            where = "prep_stmts"
        elif ref['context'] == 'glyph':
            where = f"glyphs[{ref['glyph_index']}] scalar_stmts"
        else:
            where = f"関数 {ref['fn_name']!r}"
        lo_s = "-inf" if lo is None else str(lo)
        hi_s = "+inf" if hi is None else str(hi)
        raise GenerateError(
            mp.TH073,
            f"{where} raw {ref['name']}[] の CVT 添字区間 "
            f"[{lo_s}, {hi_s}] が出力 CVT {total} 件の範囲内 "
            f"[0, {total}) と証明できない "
            "(負・範囲外・上界証明不能な動的 CVT 添字は使えない)")


def _instruction_estimate(font, modes, payload, ins_parts,
                          program, helpers, base_fdef):
    """F5 総命令数合算推定 (Modify)。

    実行単位 (fpgm トップレベル / prep / 各グリフ) ごとに、
    モードに応じて既存命令 (keep / keep-append の保持分と
    GS_INIT) と生成分を合算する。対象外グリフも単位ごとに
    推定し最悪単位を報告する (グリフ同士の合計には上限は
    課されない)。stab select=All 断片は固定係数式の点推定、
    それ以外はバイトコード静的推定 (ins_estimate)。
    戻り値: (aggregate_report, TH238 が必要な対象グリフ数,
    TH239 が必要な実行単位数)。TH238 は stab All 断片単独の
    超過 (従来の意味のまま)、TH239 は合算 risk 推定の超過で
    あり、TH238 のグリフは二重に数えない (compiler179)。
    完走保証ではない。
    """
    def existing_table(tag):
        try:
            if tag in font:
                return font[tag].program.getBytecode()
        except Exception:
            return b''
        return b''

    order = font.getGlyphOrder()
    glyf = font["glyf"]

    def existing_glyph(gid):
        try:
            if 0 <= gid < len(order):
                g = glyf[order[gid]]
                if hasattr(g, "program"):
                    return g.program.getBytecode()
        except Exception:
            return b''
        return b''

    functions = {}
    if modes["fpgm"] != "replace":
        functions.update(_ins.extract_functions(
            existing_table("fpgm")))
    if modes["fpgm"] != "keep":
        functions.update(_ins.extract_functions(payload.fpgm))
    base_fk = {base_fdef + i: _ins.HELPER_KNOWN_COSTS[n]
               for i, n in enumerate(helpers)
               if n in _ins.HELPER_KNOWN_COSTS}
    cache = {}

    def est_code(code, fk=None):
        if not code:
            return _ins.point_estimate(0)
        return _ins.estimate_code(code, functions, _cache=cache,
                                  function_known=fk or base_fk)

    def est_parts(parts, fk, info=None):
        ests = []
        for kind, val in parts:
            if kind == "stab_all":
                continuous = bool(info) and \
                    info.get("stepping") == "Continuous" and \
                    (info.get("interval") or 1) >= 2
                ests.append(_ins.point_estimate(
                    val, unknown=("stab-coefficient-fit",),
                    risk_factor=(
                        _ins.STAB_ALL_CONTINUOUS_RISK_FACTOR
                        if continuous else 1.0)))
            elif val:
                ests.append(est_code(val, fk))
        return _ins.combine_estimates(*ests)

    units = {}
    # fpgm トップレベル単位 (FDEF 本体は定義時スキップ)
    fpgm_code = b""
    if modes["fpgm"] != "replace":
        fpgm_code += existing_table("fpgm")
    if modes["fpgm"] != "keep":
        fpgm_code += payload.fpgm
    units["fpgm"] = est_code(fpgm_code)
    # prep 単位
    if modes["prep"] == "replace":
        units["prep"] = est_code(payload.prep)
    elif modes["prep"] == "keep-append" and payload.prep:
        units["prep"] = _ins.combine_estimates(
            est_code(existing_table("prep")),
            est_code(mp.GS_INIT),
            est_code(payload.prep))
    else:  # keep / 生成分なし keep-append
        units["prep"] = est_code(existing_table("prep"))
    # stab interval (lerp32 known 用) を gid へ対応付ける
    stab_interval = {}
    for gp in program.glyphs:
        if gp.stab is not None:
            try:
                stab_interval[_resolve_gp(font, gp)] = gp.stab
            except Exception:
                pass
    th238_needed = 0
    th239_needed = 0
    for unit_name in ("fpgm", "prep"):
        if units[unit_name]["known_risk"] > _ins.INS_CAP:
            th239_needed += 1
    target_gids = set(payload.glyph_instr)
    for gid, parts in ins_parts.items():
        fk = dict(base_fk)
        info = stab_interval.get(gid) or {}
        if info.get("stepping") == "Continuous" \
                and (info.get("interval") or 1) >= 2 \
                and "lerp32" in helpers:
            fk[base_fdef + helpers.index("lerp32")] = \
                _ins.lerp32_known_cost(info["interval"])
        generated = est_parts(parts, fk, stab_interval.get(gid))
        has_stab_all = any(k == "stab_all" for k, _v in parts)
        if has_stab_all:
            generated["stab_fragment_known"] = next(
                v for k, v in parts if k == "stab_all")
        mode = modes["glyph_instr"]
        if mode == "replace":
            unit = generated
        elif mode == "keep-append" and payload.glyph_instr.get(gid):
            unit = _ins.combine_estimates(
                est_code(existing_glyph(gid), fk),
                est_code(mp.GS_INIT, fk),
                generated)
            if has_stab_all:
                unit["stab_fragment_known"] = \
                    generated["stab_fragment_known"]
        else:  # keep / 生成分なし keep-append: 既存のみ実行
            unit = est_code(existing_glyph(gid), fk)
            if has_stab_all:
                unit["stab_fragment_known"] = \
                    generated["stab_fragment_known"]
        info = stab_interval.get(gid) or {}
        if info.get("select") == "RandomSinglePoint" and \
                info.get("stepping") == "Continuous" and \
                (info.get("interval") or 1) >= 2:
            unit["known_risk"] += _ins.rsp_continuous_risk_extra(
                info["interval"])
        name = order[gid] if 0 <= gid < len(order) else str(gid)
        units[f"glyph:{name}"] = unit
        fragment_over = has_stab_all and \
            unit.get("stab_fragment_known", 0) > _ins.INS_CAP
        if fragment_over:
            th238_needed += 1
        elif unit["known_risk"] > _ins.INS_CAP:
            th239_needed += 1
    # 対象外グリフ (既存命令がそのまま実行される単位)
    for gid, name in enumerate(order):
        if gid in target_gids or f"glyph:{name}" in units:
            continue
        code = existing_glyph(gid)
        if code:
            units[f"glyph:{name}"] = est_code(code)
            if units[f"glyph:{name}"]["known_risk"] > _ins.INS_CAP:
                th239_needed += 1
    return _ins.aggregate_report(units), th238_needed, th239_needed


def generate_payload(font, config: mp.ModifyConfig,
                     program: Program) -> Generated:
    """ベース確定 -> Storage 単一割当計画 -> TH101/TH113 境界判定 ->
    計画消費生成 -> 申告と実生成の照合、までを行う。

    直接 Program API の型・整合検証 (_validate_program) を計画段より
    前に行い、不正入力を黙って誤生成したり生例外で落としたりせず
    GenerateError の診断へ倒す。循環参照・過深い AST の
    RecursionError も TH073 とする。"""
    try:
        return _generate_payload_inner(font, config, program)
    except RecursionError:
        raise GenerateError(
            mp.TH073, "program の入れ子が深すぎるか循環参照がある") from None


def _generate_payload_inner(font, config: mp.ModifyConfig,
                            program: Program) -> Generated:
    if not isinstance(font, mp.TTFont):
        raise GenerateError(
            mp.TH073, f"font {font!r} は TTFont でなければならない")
    _validate_config(config)
    # compiler91: flavor・sfntVersion 等の容器宣言不整合は
    # 非対応容器の出力・未捕捉例外になるため TH070 とする
    # (extract_outline・cap_height_ref の WOFF 既存受理は
    # 対象外で維持する)。
    mp._check_container_declaration(font)
    # compiler102: 必須テーブルの実体 None も TH070 とする
    # (従来は hmtx の None が全入口を受理し保存時に未捕捉
    # 例外、glyf の None は本経路で未捕捉 KeyError となった。
    # 実体化で None が置き換わる前に捕捉する。欠落を含む
    # 全判定は対判定の直後で行う)。
    mp._check_required_tables(font, entities_only=True)
    # compiler103: 任意テーブルの実体 None も TH070 とする
    # (従来は GSUB 等が受理され保存時に未捕捉例外、prep・
    # DSIG 等は本経路で未捕捉 KeyError となった。実体化で
    # None が置き換わる前に捕捉する)。
    mp._check_table_entities(font)
    # compiler75 (統合): numGlyphs の形不正・実態不整合は
    # getGlyphOrder より前に TH070 とする (従来は形不正だけ
    # 未捕捉例外が残っていた)。
    mp._check_num_glyphs(font)
    # compiler76: post 形式別内容の切断・構造不正も
    # getGlyphOrder より前に TH070 とする (形式欄自体も
    # 同じく先に判定する)。
    mp._check_post_format(font)
    mp._check_post_content(font)
    # compiler77: post ヘッダ他欄8欄の形・範囲の不正も
    # getGlyphOrder より前に TH070 とする。
    mp._check_post_header_fields(font)
    # compiler78: glyphOrder の重複・空名・None と
    # post.glyphOrder 一時属性の形も getGlyphOrder より
    # 前に TH070 とする。
    mp._check_glyph_order(font)
    # compiler87・88: post 実体化後も reader に残る生 post の
    # numGlyphs 宣言・形式別内容不整合と、導出後のグリフ順で証明できる
    # 輪郭数-2以下は TH070 とする (実体化・順未証明の形で
    # 結果が変わる evasion を止める。構築形・形式変換形の
    # うち宣言形式で表せない形は compiler90・94 で
    # _check_post_content が TH070 とし、実体化済み属性が
    # 正常形と一致する形だけ残FAIL)。
    _check_post_num_glyphs_raw(font)
    _check_derived_glyph_contours(font)
    # compiler92/93: glyf.glyphOrder 一時属性の不整合と
    # 余分な glyf 辞書項目も TH070 とする (保存時に輪郭が
    # 化ける・消える・未捕捉例外となる形。構造診断の後)。
    mp._check_glyf_glyph_order(font)
    # compiler95: グリフ順に無い余分な metrics 辞書項目も
    # TH070 とする (保存時に黙って消えていた。欠落・値
    # 不正は metrics 補完の対象になり得るため make_plan
    # 側で判定する)。
    mp._check_metrics_extra_items(font)
    # compiler96: kern テーブルの構造・参照先不正も TH070 とする
    # (保存時に未捕捉例外・存在しないグリフ参照となる)。
    mp._check_kern_table(font)
    # compiler97: gasp テーブルの構造不正も TH070 とする
    # (保存時に未捕捉例外・重複範囲の黙った消失となる)。
    mp._check_gasp_table(font)
    # compiler98: name テーブルの構造不正も TH070 とする
    # (再読込でのレコード消失・保存時未捕捉例外となる)。
    mp._check_name_table(font)
    # compiler99: OS/2 テーブルの構造不正も TH070 とする
    # (切断の再読込例外・保存時未捕捉例外となる)。
    mp._check_os2_table(font)
    # compiler100: hhea/vhea テーブルの構造不正も TH070 とする
    # (実体化形の保存時未捕捉例外・黙った正規化となる)。
    mp._check_hhea_table(font)
    # compiler101: hhea/vhea 自体の欠落・メトリクス
    # テーブル対の片方欠落も TH070 とする (従来は
    # vhea/vmtx 片方欠落を本経路でも受理していた)。
    mp._check_metrics_table_pairs(font)
    # compiler102: 必須テーブル全般の欠落も TH070 とする
    # (既存構造診断・対判定の優先順は変えない)。
    mp._check_required_tables(font)
    # compiler85: 輪郭・点数系 maxp 6欄の実態 (複合の展開後
    # 点数・輪郭数を含む) が uint16 を超える入力は、適用段で
    # 65,535 へ頭打ちにして黙って出力せず TH063 で止める。
    _check_outline_maxp_overflow(font)
    _validate_program(program, len(font.getGlyphOrder()))
    # 型注釈は検証専用。以後は注釈を除去した複写で計画・生成し、
    # 下流と生成バイト列を従来形式と同一に保つ (呼出側は不変)。
    program = _normalized_program(program)
    modes = {c: config.component_mode(c)
             for c in ("fpgm", "prep", "cvt", "glyph_instr")}
    # 混在モード: MIRP cut-in 回避は既存グリフ命令が残る場合に必要。
    keep_append = modes["glyph_instr"] == "keep-append"
    uses_stab = (program.uses_stab or program.stab_shift is not None
                 or any(gp.stab is not None for gp in program.glyphs))
    bases = mp.plan_bases(font, config, uses_stab)
    # stab ホストスロット確保: relocate 時は割当範囲先頭に1つ確保する。
    # BaseStorage=0 では予約スロット0を使うため確保しない。
    stab_reserve = 1 if (uses_stab and bases.base_storage > 0
                         and bases.stab_slot == bases.base_storage) else 0
    helpers = _program_helpers(program)
    glyph_plan_inputs = []
    for gp in program.glyphs:
        npts = 0
        if gp.stab is not None:
            gid0 = _resolve_gp(font, gp)
            c0, _f0 = extract_outline(font, gid0)
            npts = sum(len(c) for c in c0)
        glyph_plan_inputs.append({
            'scalar_stmts': gp.scalar_stmts, 'stab': gp.stab,
            'npts': npts,
            'needs_shift': _glyph_needs_shift(
                gp, font, selector_band=config.selector_band)})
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
                            if program.prep_call else None),
            may_leak_fns=tsc.may_leak_fns(program.functions))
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
    # compiler73: raw 絶対 CVT 添字の範囲証明 (計画段の
    # TH116/迂回 TH073 と TH101/TH113 の後、生成の前)。
    _check_raw_cvt_refs(font, config, program, modes, bases)
    (payload, gids, warnings, helpers, peak, used_slots,
     chunk_peaks, ins_parts) = _generate(
        font, program, bases.base_fdef, bases.base_cvt,
        keep_append=keep_append, stab_slot=bases.stab_slot,
        splan=splan, helpers=helpers,
        selector_band=config.selector_band)
    # Existing-part residual composition (K06 round9):
    # Keep+Append added chunks run on the stack depth the
    # existing part leaves, with the GS_INIT push (+1) in
    # between (prep/glyph).  Only warning-free CFG analyses
    # of the existing part are composed (see
    # modify_proto.existing_exit_residual); an existing part
    # with unknown CALL signatures keeps the old max-merge
    # and remains a documented residual FAIL.  The composed
    # peak is what maxStackElements must cover, and it is
    # checked against the declared limit like the added
    # peak in _generate.
    def _compose_existing(old_code, added_peak, gs_init):
        nonlocal peak
        hit = mp.existing_exit_residual(old_code)
        if hit is None:
            return
        _ex_peak, residual = hit
        # The existing peak itself stays on the existing
        # maxStackElements side of the max-merge (spec
        # 5.7.7); only the residual composition is a new
        # requirement of the generated part.
        peak = max(peak, residual + max(added_peak,
                                        1 if gs_init else 0))
    if modes["prep"] == "keep-append" and payload.prep \
            and "prep" in font:
        _compose_existing(font["prep"].program.getBytecode(),
                          chunk_peaks['prep'], True)
    if modes["fpgm"] == "keep-append" and payload.fpgm \
            and "fpgm" in font:
        _compose_existing(font["fpgm"].program.getBytecode(),
                          chunk_peaks['fpgm'], False)
    if modes["glyph_instr"] == "keep-append":
        _order = font.getGlyphOrder()
        for _gid, _added in chunk_peaks['glyph'].items():
            if 0 <= _gid < len(_order):
                _g = font["glyf"][_order[_gid]]
                if hasattr(_g, "program"):
                    _compose_existing(
                        _g.program.getBytecode(), _added, True)
    if peak > program.max_stack:
        raise GenerateError(
            mp.TH073,
            f"既存部残余合成後の静的スタックピーク推定 {peak} が"
            f"申告上限 {program.max_stack} を超える")
    payload.max_stack = max(payload.max_stack, peak, 1)
    payload.max_stack_composed = True
    # 申告 (計画) と実生成の一致。計画外実使用は _generate 内で照合済み。
    if payload.new_storage != splan.new_storage:
        raise GenerateError(
            mp.TH073, "資源申告と実生成が食い違う "
                      f"(申告 st={splan.new_storage}, "
                      f"実 st={payload.new_storage})")
    # F5: 合算推定の警告 (compiler179)。TH238 は stab All
    # 断片単独の超過のまま (既存警告と重複させない)、合算
    # risk 推定の超過は新規 TH239 を実行単位ごとに1件出す。
    # いずれも警告のみで出力は生成する。
    ins_report, th238_needed, th239_needed = _instruction_estimate(
        font, modes, payload, ins_parts, program, helpers,
        bases.base_fdef)
    missing = th238_needed - warnings.count('TH238')
    if missing > 0:
        warnings = warnings + ['TH238'] * missing
    if th239_needed:
        warnings = warnings + ['TH239'] * th239_needed
    warnings = sorted(warnings)
    plan = mp.make_plan(font, config, payload)
    if (plan.base_fdef, plan.base_cvt, plan.base_storage, plan.stab_slot) \
            != (bases.base_fdef, bases.base_cvt, bases.base_storage,
                bases.stab_slot):
        raise GenerateError(mp.TH073, "生成時計画と書出時計画のベースが食い違う")
    return Generated(payload=payload, plan=plan, glyph_gids=gids,
                     target_gids=sorted(payload.glyph_instr),
                     auto_removed_gids=list(payload.auto_removed_gids),
                     warnings=warnings, helpers=helpers,
                     instruction_estimate=ins_report,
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
