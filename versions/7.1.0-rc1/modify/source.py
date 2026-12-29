#!/usr/bin/env python3
"""True# ソース -> Modify Program 連携。

fullpath.Compiler で字句・名前解決・型検査・幾何診断を通し
(実フォント輪郭を渡す)、致命的診断があればそのコードで止める。
その上で対応構文を generate.Program へ変換する:

- tokens val -> 追加 CVT (ConstrainTo(Tokens.X) の相対索引)
- fpgm fn -> tsc 形式関数 (fullpath のスカラー文変換を再利用)
- glyph: VerticalPair/HorizontalBar AlignToGrid、Width/Height
  ConstrainTo(Tokens.X)、Baseline/CapHeight AlignToGrid/Shift、
  Phase 3 Shift の定数・動的変位式 (直接・別名、条件付き含む。
  scalar 文ストリームの dyn_shift として Phase 2 後・IP 前に生成)、
  when (ppem) の EdgeRef/PointRef ShiftX/ShiftY (MatchRange 全形式・
  先勝ち・複数区間、警告 TH203/206/235/237 伝播)、
  stab ブロック (interval/select/stepping/default/exceptions/inject)
- 別名セレクタ: val 別名・別名の別名・型注釈・アップキャスト
  (StemPair) 経由の AlignToGrid/ConstrainTo/Shift/Touch/
  InterpolateBetween/when/stab 例外、および TokenRef 別名の
  ConstrainTo 引数。fullpath の幾何型付け環境 (終端チェーン・
  軸・由来を保持) を正として直接チェーンと同一 op へ落とす
- prep 本体・トップレベル compute・tape 宣言 -> prep スカラー生成
- glyph compute / 素のスカラー文 / asm -> グリフ命令内スカラー生成
  (asm は再配置不能な絶対参照命令 CALL/WS/RS/WCVTP/WCVTF/RCVT/
  FDEF/ENDF/IDEF/LOOPCALL/BYTE を TH073 で止める。ただし静的確定
  WS/RS が TH116 条件 (予約0・既存スロット範囲等、判定可能範囲)
  なら TH116 を優先し、fullpath 検証の TH116 も TH073 に潰さない。
  それ以外は接続)
- Touch -> MDAP[0] アンカー、InterpolateBetween -> Phase5 IP
- metrics -> 明示指定グリフの hmtx (advance/lsb) 上書き + hhea 再計算
- kerning -> kern テーブル + GPOS kern フィーチャ先頭 PairPos format1
- compose -> 既存複合構造と完全一致する場合のみ無操作として受理。
  構造変更 (不一致・単純グリフへの compose) は保持規則と衝突するため
  TH073 で止める。

未対応構文は黙って落とさず TH073 で止める (変換数と出現数の
照合を含む)。型検査の網羅性は未証明 (fullpath の参照モデル範囲、
reports/k05-4.md)。
スカラー AST は型注釈付きで出す (K05 round4): decl/lit/tape の
末尾型注釈、関数の param_types/return_type、top_tapes の要素型を
fullpath の型環境から伝播し、generate._validate_program が
ソース検証後も単位整合を再検査できるようにする。注釈は検証後に
除去されるため生成バイト列は従来と同一である。素の int リテラル
0 はゼロ多相のため注釈しない。
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_KIT = _HERE.parent / "kit" / "patched"
for _p in (str(_HERE), str(_KIT)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import generate as gen  # noqa: E402
import modify_proto as mp  # noqa: E402
import storage_plan as splan  # noqa: E402
import fullpath  # noqa: E402

WARNING_PREFIX = "TH2"  # TH2xx は警告 (TH203/206/235/237 等)
_SCALAR_TYPES = ('int', 'bool', 'funits', 'px', 'frames')


class _LazyFontContours(dict):
    """glyph名 -> [[(x,y,on),...]] (fullpath 形式) の遅延マップ。

    値は従来の全グリフ展開と同一 (複合・輪郭数0は空) だが、展開は
    アクセスされたグリフだけに行う (compiler8 CJK性能)。CJK全量
    フォントでは宣言グリフが数件でも全13,584グリフの座標展開が
    Modify の支配項になっていた。所属判定 (in) はグリフ順序と
    文字エイリアスだけで答え、展開を起こさない。items()/values()
    は従来どおり全件を実体化して返す (意味論は不変)。
    """

    def __init__(self, font):
        super().__init__()
        self._font = font
        self._order = list(font.getGlyphOrder())
        self._known = set(self._order)
        self._aliases = {}   # 文字リテラル名 -> post名 (未展開)
        self._cache = {}     # post名 (または明示代入名) -> 輪郭

    def _materialize(self, name):
        real = self._aliases.get(name, name)
        hit = self._cache.get(real)
        if hit is not None:
            return hit
        glyf = self._font["glyf"]
        g = glyf[real]
        if g.isComposite() or g.numberOfContours == 0:
            contours = []
        else:
            coords, end_pts, flags = g.getCoordinates(glyf)
            contours, start = [], 0
            for end in end_pts:
                contours.append([(int(coords[i][0]), int(coords[i][1]),
                                  int(flags[i]) & 1)
                                 for i in range(start, end + 1)])
                start = end + 1
        self._cache[real] = contours
        return contours

    def add_alias(self, alias, real):
        """文字名エイリアスを展開せず登録する (既存名は上書きしない)。"""
        if alias not in self and real in self._known:
            self._aliases[alias] = real

    def __contains__(self, name):
        return (name in self._cache or name in self._aliases
                or name in self._known)

    def __getitem__(self, name):
        if name in self._cache:
            return self._cache[name]
        if name not in self:
            raise KeyError(name)
        return self._materialize(name)

    def get(self, name, default=None):
        return self[name] if name in self else default

    def __setitem__(self, name, value):
        self._cache[name] = value

    def __iter__(self):
        seen = set(self._order)
        names = list(self._order)
        for name in list(self._aliases) + list(self._cache):
            if name not in seen:
                seen.add(name)
                names.append(name)
        return iter(names)

    def __len__(self):
        return len(list(self.__iter__()))

    def keys(self):
        return dict.fromkeys(self.__iter__()).keys()

    def items(self):
        return [(name, self[name]) for name in self.__iter__()]

    def values(self):
        return [self[name] for name in self.__iter__()]

    def __repr__(self):
        return (f"_LazyFontContours(known={len(self._known)}, "
                f"aliases={len(self._aliases)}, "
                f"materialized={len(self._cache)})")


def _font_contours(font):
    """glyph名 -> [[(x,y,on),...]] (fullpath 形式)。複合は空。

    遅延マップを返す (値は従来の全展開と同一、展開はアクセス時)。
    """
    return _LazyFontContours(font)


def _name_to_cp(font, name):
    # compiler86: Unicode cmap を持たない形 (空 cmap・
    # Mac/symbol 等の非Unicodeサブテーブルのみ・形式14
    # のみ) は空の Unicode 辞書形と同一に空辞書として
    # 扱う (一律停止しない。保持経路と gid/name 指定は
    # 正当な既存受理で、unicode 指定の TH071 は
    # resolve_glyph 側で判定する)。
    # compiler107: 逆引きの決定に必要な cmap 実体構造
    # (cmap.tables=None・tables={}・選択サブテーブルの
    # cmap=None・platform 欄不正・cmap 欠落・実体 None
    # の復活等) は未捕捉例外や単文字フォールバックへの
    # 黙った落下でなく、_best_unicode_cmap の境界で
    # 既存コード TH070 とする。逆引きは全項目を走査する
    # ため、一致が無く参照先が文字列でない項目があると
    # 不在を証明できず (壊れた項目が対象名だった可能性を
    # 排除できない) TH070 とする。一致した項目のキーが
    # 符号位置として読めない形も TH070 とする。一致が
    # 読める形では対象外項目の破損は既存受理を維持する。
    try:
        cmap = mp._best_unicode_cmap(font) or {}
    except mp.ModifyError as e:
        raise gen.GenerateError(e.code, e.message) from None
    broken = None
    for cp, gname in cmap.items():
        if not isinstance(gname, str):
            if broken is None:
                broken = (cp, gname)
            continue
        if gname == name:
            if isinstance(cp, bool) or not isinstance(cp, int) \
                    or not (0 <= cp <= 0x10FFFF):
                raise gen.GenerateError(
                    mp.TH070,
                    f"cmap のキー {cp!r} が不正で構造として"
                    "読めない")
            return cp
    if broken is not None:
        raise gen.GenerateError(
            mp.TH070,
            f"cmap の参照先グリフ名 {broken[1]!r} "
            f"(コード {broken[0]!r}) が glyphOrder になく"
            "構造として読めない")
    if len(name) == 1:
        return ord(name)
    raise gen.GenerateError(mp.TH071, f"グリフ名 {name!r} に対応する Unicode がない")


def _px_value(comp, text, when=False):
    """定数 px 式 (リテラル・定数演算・cast・Tokens.const) の raw 値。
    when 変位の動的式は TH044、型違いは TH104 (fullpath 検証と一致)。
    通常 Shift はここを通らない (dyn_shift が動的式を生成する)。"""
    lexed = fullpath.refparser.lex(text.strip().encode())
    if lexed.errors:
        raise gen.GenerateError(lexed.errors[0].code,
                                f"変位式 {text!r} が不正")
    v, ty, is_const, err = comp._const_eval(lexed.tokens)
    if err:
        raise gen.GenerateError(err, f"変位式 {text!r} が不正")
    if not is_const:
        if when:
            raise gen.GenerateError(
                'TH044', f"when 変位式 {text!r} は定数 px でなければならない")
        raise gen.GenerateError(mp.TH073,
                                f"変位式 {text!r} の動的形式は未対応")
    if ty != 'px':
        raise gen.GenerateError('TH104',
                                f"変位式 {text!r} は px 型でなければならない")
    return v


_ASM_UNSAFE = {'CALL', 'LOOPCALL', 'FDEF', 'ENDF', 'IDEF', 'WS', 'RS',
               'WCVTP', 'WCVTF', 'RCVT', 'BYTE'}


def _asm_static_th116(src: str, base_storage=None):
    """asm 内で静的確定する WS/RS の TH116 条件を判定可能範囲で見る。

    予約スロット0・負スロット・既存スロット [0, BaseStorage) は
    割当によらず TH116 であるため、再配置不能 TH073 より優先する。
    総量・shadow・フレーム等の配置依存条件はここでは判定せず
    (fullpath 検証の TH116 は呼び出し側で優先する)、定数追跡
    できないスロットも対象にしない。

    compiler45: 畳み込みは exact な場合のみとし (従来は非 exact
    MUL/DIV を切り捨て、ADD/SUB/NEG/ABS を wrap なしで畳んで
    いたため、丸め次第で既存範囲を出るスロットを TH116 と
    誤判定し得た)、証明区間も併せて追跡する。区間の全値が
    禁止範囲 (上端 <= 0、または上端 < BaseStorage) に入る
    スロットは TH116 として優先する (例: MUL(12, 12) の
    区間 [2, 3] は BaseStorage > 3 なら全値が既存スロット)。
    単点個数の loop/デルタ消費と添字も区間で解決する。
    """
    def check(kind, slot, iv=(None, None)):
        hi = iv[1] if iv else None
        if isinstance(slot, int) and (slot == 0 or slot < 0 or (
                base_storage is not None and slot < base_storage)):
            raise gen.GenerateError(
                mp.TH116,
                f"asm {kind}[] スロット {slot} は予約/既存スロットへの"
                f"{'書込み' if kind == 'WS' else '読込み'}")
        # 区間単点スロットは compiler42 の裁定どおり動的
        # 分類のまま (ガードで安全) なので TH116 化しない。
        # 非単点区間の全値が禁止範囲にある場合だけ優先する。
        if hi is not None and iv[0] != hi and (hi <= 0 or (
                base_storage is not None and hi < base_storage)):
            raise gen.GenerateError(
                mp.TH116,
                f"asm {kind}[] スロット区間上端 {hi} は"
                f"予約/既存スロットへの"
                f"{'書込み' if kind == 'WS' else '読込み'}")

    binops = {'ADD': 0x60, 'SUB': 0x61, 'DIV': 0x62, 'MUL': 0x63,
              'EQ': 0x54, 'NEQ': 0x55, 'LT': 0x50, 'LTEQ': 0x51,
              'GT': 0x52, 'GTEQ': 0x53, 'AND': 0x5A, 'OR': 0x5B,
              'MIN': 0x8C, 'MAX': 0x8B}
    unops = {'NOT': 0x5C, 'ABS': 0x64, 'NEG': 0x65,
             'FLOOR': 0x66, 'CEILING': 0x67,
             'ODD': 0x56, 'EVEN': 0x57}
    round_setters = {'RTG': 'RTG', 'RTHG': 'RTHG', 'RTDG': 'RTDG',
                     'RUTG': 'RUTG', 'RDTG': 'RDTG', 'ROFF': 'ROFF'}
    unknown_iv = (None, None)
    for m in re.finditer(r'\basm\s*\{([^{}]*)\}', src):
        stack: list = []
        ivals: list = []
        loop_const = 1
        round_mode = None

        def pop_iv(n=1):
            vals, ivs = [], []
            for _ in range(n):
                vals.append(stack.pop() if stack else None)
                ivs.append(ivals.pop() if ivals else unknown_iv)
            return vals, ivs

        def effval(v, iv):
            if isinstance(v, int):
                return v
            return iv[0] if iv[0] is not None \
                and iv[0] == iv[1] else None

        for stmt in m.group(1).split(';'):
            stmt = stmt.strip()
            if not stmt:
                continue
            head = re.match(
                r'([A-Za-z]+)(?:\[[^\]]*\])?\s*(.*)$', stmt, re.S)
            if not head:
                stack = []
                ivals = []
                continue
            name, arg_text = head.group(1).upper(), head.group(2)
            args = []
            for tok in re.split(r'[,\s]+', arg_text.strip()):
                if not tok:
                    continue
                try:
                    args.append(int(tok, 0))
                except ValueError:
                    args.append(None)
            if name in ('PUSHB', 'PUSHW'):
                stack.extend(args)
                ivals.extend((a, a) if isinstance(a, int)
                             else unknown_iv for a in args)
            elif name in ('NPUSHB', 'NPUSHW'):
                vals = args[1:] if args and isinstance(args[0], int) \
                    and len(args) == args[0] + 1 else args
                stack.extend(vals)
                ivals.extend((a, a) if isinstance(a, int)
                             else unknown_iv for a in vals)
            elif name == 'BYTE':
                if all(isinstance(a, int) and 0 <= a <= 255
                       for a in args):
                    for kind, slot in splan.analyze_raw_access(
                            bytes(args)):
                        check(kind, slot)
                stack = []
                ivals = []
            elif name == 'WS':
                check('WS', stack[-2] if len(stack) >= 2 else None,
                      ivals[-2] if len(ivals) >= 2 else unknown_iv)
                stack = stack[:-2]
                ivals = ivals[:-2]
            elif name == 'RS':
                check('RS', stack[-1] if stack else None,
                      ivals[-1] if ivals else unknown_iv)
                stack = stack[:-1] + [None]
                ivals = ivals[:-1] + [unknown_iv]
            elif name in binops:
                vals, ivs = pop_iv(2)
                result = splan._ml_fold_fixed(
                    binops[name], vals, round_mode)
                stack.append(result)
                ivals.append(
                    (result, result) if isinstance(result, int)
                    else splan._ml_interval_fixed(
                        binops[name], ivs[1], ivs[0],
                        round_mode=round_mode))
            elif name in unops:
                vals, ivs = pop_iv(1)
                result = splan._ml_fold_fixed(
                    unops[name], vals, round_mode)
                stack.append(result)
                ivals.append(
                    (result, result) if isinstance(result, int)
                    else splan._ml_interval_fixed(
                        unops[name], ivs[0],
                        round_mode=round_mode))
            elif name == 'DUP':
                stack.append(stack[-1] if stack else None)
                ivals.append(ivals[-1] if ivals else unknown_iv)
            elif name == 'POP':
                stack = stack[:-1]
                ivals = ivals[:-1]
            elif name == 'SWAP':
                if len(stack) >= 2:
                    stack[-1], stack[-2] = stack[-2], stack[-1]
                    ivals[-1], ivals[-2] = ivals[-2], ivals[-1]
                else:
                    stack = [None, None]
                    ivals = [unknown_iv] * 2
            elif name == 'ROLL':
                vals, ivs = pop_iv(3)
                stack.extend([vals[1], vals[0], vals[2]])
                ivals.extend([ivs[1], ivs[0], ivs[2]])
            elif name == 'CINDEX':
                vals, ivs = pop_iv(1)
                idx = effval(vals[0], ivs[0])
                if isinstance(idx, int) and 1 <= idx <= len(stack):
                    stack.append(stack[-idx])
                    ivals.append(ivals[-idx])
                else:
                    stack.append(None)
                    ivals.append(unknown_iv)
            elif name == 'MINDEX':
                vals, ivs = pop_iv(1)
                idx = effval(vals[0], ivs[0])
                if isinstance(idx, int) and 1 <= idx <= len(stack):
                    stack.append(stack.pop(-idx))
                    ivals.append(ivals.pop(-idx))
                else:
                    stack = [None] * len(stack)
                    ivals = [unknown_iv] * len(stack)
            elif name == 'CLEAR':
                stack = []
                ivals = []
            elif name == 'DEPTH':
                stack.append(len(stack))
                ivals.append((len(stack), len(stack)))
            elif name == 'MPPEM':
                stack.append(None)
                ivals.append((0, None))
            elif name == 'MPS':
                stack.append(None)
                ivals.append(unknown_iv)
            elif name == 'SLOOP':
                vals, ivs = pop_iv(1)
                v = effval(vals[0], ivs[0])
                loop_const = v if isinstance(v, int) and v >= 1 \
                    else None
            elif name in ('SHP', 'IP', 'ALIGNRP', 'FLIPPT',
                          'SHPIX'):
                if loop_const is None:
                    stack = []
                    ivals = []
                else:
                    pop_iv(loop_const
                           + (1 if name == 'SHPIX' else 0))
                loop_const = 1
            elif name.startswith(('DELTAP', 'DELTAC')):
                vals, ivs = pop_iv(1)
                v = effval(vals[0], ivs[0])
                if isinstance(v, int) and v >= 0:
                    pop_iv(2 * v)
                else:
                    stack = []
                    ivals = []
            elif name == 'IF':
                pop_iv(1)
            elif name in ('ELSE', 'EIF'):
                stack = [None] * len(stack)
                ivals = [unknown_iv] * len(stack)
            elif name == 'CALL':
                stack = stack[:-1] + [None]
                ivals = ivals[:-1] + [unknown_iv]
            elif name == 'LOOPCALL':
                stack = stack[:-2] + [None]
                ivals = ivals[:-2] + [unknown_iv]
            elif name in round_setters:
                round_mode = round_setters[name]
            elif name in ('SROUND', 'S45ROUND'):
                pop_iv(1)
                round_mode = None
            elif name.startswith(('SVTCA', 'SPVTCA', 'SFVTCA')) \
                    or name in ('FLIPON', 'FLIPOFF', 'IUP'):
                pass
            else:
                # 効果不明の命令以降は定数追跡を捨てる (誤判定回避)。
                stack = []
                ivals = []


def _check_asm_relocatable(src: str, base_storage=None):
    """asm 内の絶対参照命令は基底再配置できないため個別に止める。

    静的確定 WS/RS の TH116 条件 (判定可能範囲) は TH073 より
    優先する。CALL 等の絶対参照は TH073 のままである。"""
    _asm_static_th116(src, base_storage)
    for m in re.finditer(r'\basm\s*\{([^{}]*)\}', src):
        for stmt in m.group(1).split(';'):
            stmt = stmt.strip()
            if not stmt:
                continue
            name = re.split(r'[\[\s]', stmt, 1)[0].upper()
            if name in _ASM_UNSAFE:
                raise gen.GenerateError(
                    mp.TH073,
                    f"asm {name} は絶対参照のため Modify 再配置不能 "
                    "(関数呼出・変数・Tokens 経由で書くこと)")


def _resolve_gid(font, name):
    # compiler107: グリフ順導出が cmap 等の構造不正で
    # できない形は未捕捉例外でなく TH070 とする
    # (resolve_glyph・generate._derived_glyph_order と
    # 同境界)。順が読める形では cmap を要求しない。
    try:
        order = font.getGlyphOrder()
    except Exception as e:
        raise gen.GenerateError(
            mp.TH070,
            f"glyphOrder を導出できず構造として読めない: {e}"
        ) from e
    if name == '.notdef':
        return 0
    if name in order:
        return order.index(name)
    return mp.resolve_glyph(font, unicode_cp=_name_to_cp(font, name))


def _glyph_name_of(font, name):
    return font.getGlyphOrder()[_resolve_gid(font, name)]


# 幾何チェーン (直接セレクタ / 別名) の共通形。空白除去形で照合する。
_CHAIN_HEAD = (r'VerticalPair\.\w+|HorizontalBar\.\w+'
               r'|Contour\[\d+\]\.Extremes\.\w+|Baseline|CapHeight'
               r'|raw_pt\(\d+\)|[A-Za-z_]\w*')
_CHAIN_MEMBERS = r'(?:\.(?:Outer|Inner|Left|Right|Top|Bottom|Width|Height))*'
_CHAIN_RE = re.compile(r'(' + _CHAIN_HEAD + r')(' + _CHAIN_MEMBERS + r')')
_GEO_CALL_RE = re.compile(
    r'(' + _CHAIN_HEAD + r')(' + _CHAIN_MEMBERS + r')'
    r'\.(AlignToGrid|ConstrainTo|InterpolateBetween|Touch'
    r'|ShiftX|ShiftY|Shift)\(')
_GEO_METHOD_RE = re.compile(
    r'\.(?:AlignToGrid|ConstrainTo|InterpolateBetween|Touch'
    r'|ShiftX|ShiftY|Shift)\(')


def _matchrange_value(text):
    """MatchRange IntLiteral の値。0x.. は16進、先行ゼロ付き
    10進 (016, 09) は10進として読む。Python の int(text, 0) は
    先行ゼロで ValueError になるため使わない (K06)。"""
    if text[:2] in ('0x', '0X'):
        return int(text, 16)
    return int(text, 10)


_PAREN_RECEIVER_RE = re.compile(
    r'\(((' + _CHAIN_HEAD + r')' + _CHAIN_MEMBERS + r')\)(?=[.)])')


def _strip_paren_receivers(action):
    """when アクション内の括弧レシーバ (chain).ShiftX(...) /
    (chain).Outer.ShiftX(...) / ((chain)).ShiftX(...) を素の
    チェーンへ落とす (K06: Phase 3 と同様に受理する。fullpath
    検証側も同じ形を受理し生成する)。引数側の括弧
    (cast<px>(...) 等) はチェーン形でないため触らない。"""
    while True:
        stripped = _PAREN_RECEIVER_RE.sub(r'\1', action)
        if stripped == action:
            return action
        action = stripped


def _alias_objects(comp, gi, contours):
    """fullpath 幾何型付け環境 -> (別名名 -> 解決済みオブジェクト,
    TokenRef 別名名 -> トークン名)。別名の別名・注釈・アップキャスト
    でも終端チェーン (head+members)・軸・由来が保持されるため、
    直接チェーンと同一オブジェクトになる (3.6.1 由来メタデータ規則)。
    解決できない別名 (複合・空白グリフ等) は None を入れ、使用時に
    TH004 で止める (未使用の宣言だけで落とさない)。"""
    aliases, token_aliases = {}, {}
    env = comp.geo_envs[gi] if gi < len(comp.geo_envs) else {}
    if gi < len(comp.token_envs):
        token_aliases.update(comp.token_envs[gi])
    for aname, h in env.items():
        if h['kind'] == 'token':
            token_aliases[aname] = h['token']
            continue
        if not h.get('head'):
            continue
        try:
            obj = comp._geo_object(
                contours, h['head'],
                ''.join('.' + x for x in h['members']), aliases)
        except Exception:  # noqa: BLE001 - 使用時に TH004 で止める
            obj = None
        if obj is not None:
            obj = dict(obj)
            obj['axis'] = h['axis'] if h['axis'] else obj.get('axis')
            obj['origin'] = h['origin']
            obj['static'] = h['static']
            obj['concrete'] = h['concrete']
            obj['canon_head'] = h['head']
            obj['canon_members'] = tuple(h['members'])
        aliases[aname] = obj
    return aliases, token_aliases


def _resolve_chain(comp, contours, chain, aliases=None):
    """チェーン文字列 (直接 / 別名) -> 解決済みオブジェクト。
    canon_head/canon_members は終端チェーン (別名を展開した形)。"""
    aliases = aliases or {}
    m = _CHAIN_RE.fullmatch(chain.replace(' ', ''))
    if not m:
        raise gen.GenerateError(mp.TH073, f"セレクタ {chain!r} は未対応")
    head, members = m.group(1), m.group(2)
    member_list = [x for x in members.split('.') if x]
    try:
        obj = comp._geo_object(contours, head, members, aliases)
    except Exception as e:  # noqa: BLE001 - stage4 Diag 等を診断へ写す
        code = getattr(e, 'code', None)
        if code:
            raise gen.GenerateError(code, f"セレクタ解決失敗: {chain}") from e
        raise gen.GenerateError('TH004', f"セレクタ未定義: {chain}") from e
    if obj is None:
        raise gen.GenerateError('TH004', f"セレクタ未定義: {chain}")
    obj = dict(obj)
    if head in aliases and aliases[head] is not None:
        base = aliases[head]
        obj['canon_head'] = base.get('canon_head', head)
        obj['canon_members'] = tuple(base.get('canon_members', ())) + tuple(
            x for x in member_list if x not in ('Width', 'Height'))
        if base.get('axis') and not obj.get('axis'):
            obj['axis'] = base['axis']
    else:
        obj['canon_head'] = head
        obj['canon_members'] = tuple(
            x for x in member_list if x not in ('Width', 'Height'))
    obj['width'] = bool(obj.get('width')) or \
        'Width' in member_list or 'Height' in member_list
    return obj


def _matching_paren(text, open_idx):
    """text[open_idx]=='(' に対応する ')' の位置。無ければ None。"""
    depth = 0
    for j in range(open_idx, len(text)):
        if text[j] == '(':
            depth += 1
        elif text[j] == ')':
            depth -= 1
            if depth == 0:
                return j
    return None


def _split_top_level(arg):
    parts, depth, start = [], 0, 0
    for j, ch in enumerate(arg):
        if ch in '([':
            depth += 1
        elif ch in ')]':
            depth -= 1
        elif ch == ',' and depth == 0:
            parts.append(arg[start:j])
            start = j + 1
    parts.append(arg[start:])
    return [p.strip() for p in parts]


def _prep_payload_nonempty(src: str) -> bool:
    """True# prep 生成分が空でないとソースから証明できるか。

    keep-append では生成分が空だと GS_INIT も出ず、保持された
    既存 prep の出口 GS がそのままグリフ入口になる
    (compiler38)。生成 prep の材料は大域 tape 初期化・
    prep/compute 本体・トップレベル decl・shadow 保存
    (大域宣言が前提) だけなので、トップレベルの
    prep/compute 非空本体と var/val/tape 宣言の有無で
    保守的に判定する (証明できなければ False)。
    """
    try:
        toks = fullpath.refparser.lex(src.encode()).tokens
    except Exception:  # noqa: BLE001 - 証明不能は保守側
        return False
    depth = 0
    for i, t in enumerate(toks):
        if t.text == '{':
            depth += 1
        elif t.text == '}':
            depth = max(0, depth - 1)
        elif depth == 0 and t.text in ('var', 'val', 'tape'):
            return True
        elif depth == 0 and t.text in ('prep', 'compute'):
            # 本体が非空 (次の '{' の直後が '}' でない) 場合のみ。
            j = i + 1
            if j < len(toks) and toks[j].text == '{' \
                    and j + 1 < len(toks) \
                    and toks[j + 1].text != '}':
                return True
    return False


def _entry_states(config, src: str) -> dict:
    """文脈ごとの入口 GS 証明 (compiler38)。

    fn は生成 FDEF の入口 RestoreDefaultGS で常に証明できる。
    prep は replace (VM 初期 GS) と keep-append (追加部先頭の
    GS_INIT) で証明でき、keep では生成分が出ないため証明
    できない。glyph は keep-append (追加部先頭の GS_INIT)、
    replace かつ prep replace (VM 初期 GS から True# prep を
    経て、直接 asm があれば prep 末尾復元で戻る)、replace
    かつ prep keep-append で生成 prep が空でない場合
    (GS_INIT + True# prep + 末尾復元) に証明できる。保持
    された既存 prep の出口は証明できないため、prep keep
    や生成分空の keep-append の上では glyph 入口は未知
    (loop/ZP/丸めとも) とする。config 省略は既定
    keep-append として扱う。
    """
    cfg = config if config is not None else mp.ModifyConfig()
    prep_mode = cfg.component_mode('prep')
    glyph_mode = cfg.component_mode('glyph_instr')
    glyph = glyph_mode == 'keep-append' or (
        glyph_mode == 'replace' and (
            prep_mode == 'replace' or (
                prep_mode == 'keep-append'
                and _prep_payload_nonempty(src))))
    return {'glyph': glyph,
            'prep': prep_mode in ('replace', 'keep-append'),
            'fn': True,
            # 入口スタック深度の証明 (compiler84)。GS 証明とは
            # 別で、keep-append の保持部は GS_INIT の下に任意の
            # 残余を残し得るため DEPTH の正確値は証明できない。
            # replace の prep/グリフは VM 初期の空スタックから
            # 始まる。fn は呼出側の式オペランドが下に残るため
            # 常に証明できない。
            'depth': {'glyph': glyph_mode == 'replace',
                      'prep': prep_mode == 'replace',
                      'fn': False}}


def program_from_source(font, src: str, config=None) -> gen.Program:
    # compiler91: flavor・sfntVersion 等の容器宣言不整合は
    # 非対応容器の出力・未捕捉例外になるため TH070 とする。
    mp._check_container_declaration(font)
    # compiler102: 必須テーブルの実体 None も TH070 とする
    # (従来は hmtx の None が全入口を受理し保存時に未捕捉
    # 例外、glyf の None は本経路で未捕捉 KeyError となった。
    # 実体化で None が置き換わる前に捕捉する。欠落を含む
    # 全判定は対判定の直後で行う)。
    mp._check_required_tables(font, entities_only=True)
    # compiler103: 任意テーブルの実体 None も TH070 とする
    # (従来は GSUB・DSIG 等が本経路を受理し、保存時に
    # 未捕捉例外となった。実体化で None が置き換わる前に
    # 捕捉する)。
    mp._check_table_entities(font)
    # compiler74: 直接 TTFont の head 他欄の形・範囲の不正も
    # 同様に TH070 とする (head を実体化する unitsPerEm
    # 検査より先に行う)。
    mp._check_head_other_fields(font)
    # compiler75: 直接 TTFont の numGlyphs とグリフ実態の
    # 不整合も同様に TH070 とする (グリフ順を導出する段より
    # 先に行う)。
    mp._check_num_glyphs(font)
    # compiler76: post 形式別内容の切断・構造不正も
    # 同様に TH070 とする (グリフ順を導出する段より
    # 先に行う)。
    mp._check_post_content(font)
    # compiler77: post ヘッダ他欄8欄の形・範囲の不正も
    # 同様に TH070 とする (グリフ順を導出する段より
    # 先に行う)。
    mp._check_post_header_fields(font)
    # compiler78: glyphOrder の重複・空名・None と
    # post.glyphOrder 一時属性の形も同様に TH070 とする
    # (グリフ順を導出する段より前に行う)。
    mp._check_glyph_order(font)
    # compiler69: 直接 TTFont の head.unitsPerEm 形・範囲の
    # 不正は、セレクタ帯域・解像度変換へ入る前に TH070 とする
    # (従来は範囲外が素通りし、非整数は未捕捉例外となった。
    # modify_source 経路は open_input で既に判定済み)。
    mp._check_units_per_em(font)
    # compiler70: head 固定値欄の不正も同様に TH070 とする。
    mp._check_head_fixed_fields(font)
    # compiler73: maxp 各欄の形・範囲の不正も同様に TH070 とする。
    mp._check_maxp_fields(font)
    # compiler71: head/maxp 版数欄の不正も同様に TH070 とする。
    mp._check_table_versions(font)
    # compiler72: post 形式欄の不正も同様に TH070 とする。
    mp._check_post_format(font)
    # compiler87・88: post 実体化後も reader に残る生 post の
    # numGlyphs 宣言・形式別内容不整合と、導出後のグリフ順で証明できる
    # 輪郭数-2以下は TH070 とする (generate_payload と
    # 同一判定。順未証明形の未捕捉例外・受理を止める。
    # 構築形・形式変換形のうち宣言形式で表せない形は
    # compiler90・94 で _check_post_content が TH070 とし、
    # 実体化済み属性が正常形と一致する形だけ残FAIL)。
    gen._check_post_num_glyphs_raw(font)
    gen._check_derived_glyph_contours(font)
    # compiler92/93: glyf.glyphOrder 一時属性の不整合と
    # 余分な glyf 辞書項目も TH070 とする (保存時に輪郭が
    # 化ける・消える・未捕捉例外となる形。構造診断の後)。
    mp._check_glyf_glyph_order(font)
    # compiler95: グリフ順に無い余分な metrics 辞書項目も
    # TH070 とする (従来は本経路に判定が無く、保存時に
    # 黙って消えていた。欠落・値不正は source metrics
    # 補完の対象になり得るため make_plan 側で判定する)。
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
    # 本経路で全欠落形を受理していた)。
    mp._check_metrics_table_pairs(font)
    # compiler102: 必須テーブル全般の欠落も TH070 とする
    # (従来は cmap・glyf 欠落が本経路で未捕捉 KeyError と
    # なった。既存構造診断・対判定の優先順は変えない)。
    mp._check_required_tables(font)
    # compiler85: 輪郭・点数系 maxp 6欄の実態 (複合の展開後
    # 点数・輪郭数を含む) が uint16 を超える入力は TH063 と
    # する (generate_payload と同一判定。ソース変換単体でも
    # 頭打ち出力へ進ませない)。
    gen._check_outline_maxp_overflow(font)
    contours = _font_contours(font)
    # Absolute asm CALL/LOOPCALL targets are not standalone helper
    # IDs under Modify (existing FDEFs + BaseFDEF offset); treat their
    # stack effect as unknown here and let _check_asm_relocatable
    # reject them with TH073 in the profile phase.
    # Modify では kerning/metrics/compose のグリフ名はソース宣言
    # だけでなく入力フォント内グリフ (post名 + cmap文字) で解決
    # する (仕様5.7.3)。どちらにも無い名前だけ TH033/TH042/TH028。
    # compiler86: Unicode cmap が無い形の None は空辞書と
    # 同一に扱う (_name_to_cp と同じ境界。cmap 文字の
    # 既知集合・エイリアスが空になるだけで、post 名での
    # 解決と保持経路の既存受理は維持する)。
    # compiler118: 影のない DefaultTable 生バイト列形 cmap
    # (他入口・対象限定入口が受理する構築形) は
    # font.getBestCmap() が未捕捉 AttributeError となって
    # いた。_name_to_cp・cap_height_ref と同じ
    # _best_unicode_cmap で読み、生バイト列は複製を展開
    # して既知グリフ・文字別名を決める (元の実体は置き
    # 換えず保存内容は生バイト列のまま)。優先順は
    # getBestCmap と同一であり、実体化済み形の結果・
    # 正常入力バイトは不変である。本経路は全入口であり
    # cmap 実体構造は _check_glyph_order 経由の
    # _check_cmap_references で判定済みのため、ここで
    # 新たに止まる形はない (compiler107)。
    cmap = mp._best_unicode_cmap(font) or {}
    known = set(font.getGlyphOrder())
    known |= {chr(cp) for cp in cmap}
    # 文字リテラル宣言 glyph("À") を cmap 経由で post 名グリフへ
    # 解決する (compiler4 実フォント棚卸し: 従来は post 名と偶然
    # 一致する文字しか通らなかった)。post 名が優先で、文字名が
    # 既存グリフ名と衝突する場合は別名を作らない。エイリアス登録
    # 自体は輪郭を展開しない (compiler8: cmap 全件の展開回避)。
    for cp, gname in cmap.items():
        contours.add_alias(chr(cp), gname)
    comp = fullpath.Compiler(
        src, contours, asm_call_unknown=True,
        known_glyph_names=known,
        selector_band=(config.selector_band
                       if config is not None
                       and config.selector_band is not None
                       else mp.selector_band(
                           font["head"].unitsPerEm)),
        cap_ref=gen.cap_height_ref(font),
        entry_states=_entry_states(config, src))
    result = comp.compile()
    fatal = [d for d in result.diagnostics
             if not d.code.startswith(WARNING_PREFIX)]
    # fullpath 検証が TH116 を出したら TH073 に潰さず優先する。
    th116 = [d for d in fatal if d.code == mp.TH116]
    if th116:
        d = th116[0]
        raise gen.GenerateError(
            mp.TH116, f"ソース診断 TH116 (pos={d.pos})")
    # 既存スロット範囲は config から判定できる場合のみ使う
    # (保持される既存命令がある場合は既存 maxStorage が BaseStorage)。
    base_storage = None
    if config is not None:
        kept_code = any(config.component_mode(c) != "replace"
                        for c in ("fpgm", "prep", "glyph_instr"))
        # compiler50: plan_bases と同一に、保持定数 Storage 参照の
        # 実使用が宣言を超える破損入力ではベースを実態まで上げる
        # (TH116 の既存スロット範囲判定を割当ベースと一致させる)。
        modes = {c: config.component_mode(c)
                 for c in ("fpgm", "prep", "cvt", "glyph_instr", "gasp")}
        retained_req = mp._retained_resource_requirements(
            font, modes)[0] if kept_code else 0
        base_storage = max(font["maxp"].maxStorage, retained_req) \
            if kept_code else 0
    try:
        _check_asm_relocatable(src, base_storage)
    except gen.GenerateError as e:
        # 静的確定 WS/RS の TH116 条件は再配置不能 TH073 より優先。
        # TH073 の場合は他の致命診断があればそちらを優先する。
        if e.code == mp.TH116 or not fatal:
            raise
    if fatal:
        d = fatal[0]
        # 複合/輪郭数0グリフへの幾何操作は TH004 ではなく
        # TH032/TH069 が仕様の約束である (compiler4 実フォント
        # 棚卸し: _font_contours が空輪郭に写すため TH004 が
        # 先行していた)。宣言グリフの実体で振り替える。
        # Contour[i] on a composite also surfaces as TH108 (the
        # composite has no direct contours); spec 5.7.5.2 requires
        # TH032 for any geometric operation on a composite glyph.
        if d.code in ('TH004', 'TH108') \
                and getattr(d, 'glyph', None) is not None \
                and d.glyph < len(comp.glyphs):
            gname = comp.glyphs[d.glyph][0]
            try:
                real = _glyph_name_of(font, gname)
                glyph = font['glyf'][real]
            except Exception:
                glyph = None
            if glyph is not None and glyph.isComposite():
                raise gen.GenerateError(
                    'TH032',
                    f"複合グリフ {real!r} への幾何操作は不可 "
                    "(コンポーネント側グリフへ指定すること)")
            if glyph is not None and glyph.numberOfContours == 0 \
                    and d.code == 'TH004':
                raise gen.GenerateError(
                    mp.TH069,
                    f"輪郭数0グリフ {real!r} への幾何操作は不可")
        # compiler178 F2: keep the core diagnostic detail
        # (TH068 exact counterpart) across the Modify
        # collapse so the CLI names the same counterpart as
        # the standalone route; message/code/pos unchanged.
        _err = gen.GenerateError(
            d.code, f"ソース診断 {d.code} (pos={d.pos})")
        _err.detail = getattr(d, "detail", None)
        raise _err

    # prep 本体 + トップレベル compute -> prep スカラー文 (型注釈付き)
    prep_stmts = []
    for label, toks in comp.entries:
        if label in ('prep', 'compute') and toks:
            prep_stmts += comp._scalar_stmts(toks, context='prep',
                                             typed=True)

    # metrics: 明示指定分のみ。未指定項目は既存 hmtx を保持する
    metrics = {}
    if comp.metrics_raw:
        if 'hmtx' not in font:
            raise gen.GenerateError(mp.TH073, "hmtx がないため metrics 適用不能")
        hmtx = font['hmtx']
        for gname, props in comp.metrics_raw.items():
            gid = _resolve_gid(font, gname)
            real_name = font.getGlyphOrder()[gid]
            ex_adv, ex_lsb = hmtx.metrics[real_name]
            vals = result.metrics.get(gname, {})
            glyph = font['glyf'][real_name]
            width = (glyph.xMax - glyph.xMin) \
                if hasattr(glyph, 'xMin') and hasattr(glyph, 'xMax') else 0
            if 'advance' in props:
                advance = int(vals['advance'])
            elif 'lsb' in props and 'rsb' in props:
                advance = int(vals['lsb']) + width + int(vals['rsb'])
            elif 'rsb' in props:
                advance = ex_lsb + width + int(vals['rsb'])
            else:
                advance = ex_adv
            if 'lsb' in props:
                lsb = int(vals['lsb'])
            elif 'advance' in props and 'rsb' in props:
                lsb = advance - width - int(vals['rsb'])
            else:
                lsb = ex_lsb
            if not (0 <= advance <= 65535 and -32768 <= lsb <= 32767):
                raise gen.GenerateError(
                    mp.TH073, f"metrics {gname!r} が範囲外: "
                              f"advance={advance} lsb={lsb}")
            metrics[gid] = (advance, lsb)

    # kerning: (左gid, 右gid, 値)
    kerning = [(_resolve_gid(font, left), _resolve_gid(font, right),
                int(value)) for left, right, value in result.kerning]

    # tokens val -> CVT
    cvt, token_index = [], {}
    for name in comp.token_order:
        d = comp.token_defs[name]
        if d['kind'] == 'val':
            token_index[name] = len(cvt)
            cvt.append(int(d['value']))

    # fpgm 関数: 到達可能なものだけを出力・割当対象にする
    # (Dead 関数は FDEF 出力・Storage 計画のどちらにも含めない。
    # 仕様 §5.2 Dead関数と資源診断)。診断は fullpath 側で済んでいる。
    reachable = set(result.resource.get('reachable', []))
    functions = {}
    for name, fn in comp.fns.items():
        if name not in reachable:
            continue
        env = dict(zip(fn.params, comp.fn_param_types.get(name, [])))
        # 型シグネチャも伝播する (K05 round4)。戻り型注釈が無い
        # 関数は void。スカラーでない型名は fullpath 診断済み
        # (致命診断で先に止まる) のため不明 (None) として落とす。
        ptypes = comp.fn_param_types.get(name, [])
        ret = comp.fn_ret.get(name)
        fn_dict = {"params": list(fn.params),
                   "param_types": [
                       ptypes[i] if i < len(ptypes)
                       and ptypes[i] in _SCALAR_TYPES else None
                       for i in range(len(fn.params))],
                   "body": comp._scalar_stmts(
                       fn.body, env=env, context='fn', typed=True)}
        # 直接 asm を含むソース関数は入口/出口復元を出す
        # (仕様5.5.3節8項、compiler38)。
        if any(t.text == 'asm' for t in fn.body):
            fn_dict["asm_restore"] = True
        if ret is None:
            fn_dict["return_type"] = 'void'
        elif ret in _SCALAR_TYPES:
            fn_dict["return_type"] = ret
        functions[name] = fn_dict

    glyphs = []
    for gi, (gname, body_toks, _decl, _pos) in enumerate(comp.glyphs):
        # グリフ本体テキストはトークン位置から復元する代わりに
        # body_toks のテキスト連結で判定する (文字列リテラルは保持)
        body_text = ' '.join(t.text for t in body_toks)
        gcontours = contours.get(gname, [])
        aliases, token_aliases = _alias_objects(comp, gi, gcontours)
        ops = []
        # compose: 既存複合構造と完全一致すれば無操作、不一致は TH073
        compose_stmts = re.findall(
            r'"([^"]+)"\s*@\s*\(\s*(-?\d+)\s*(?:\.\s*funits)?\s*,'
            r'\s*(-?\d+)\s*(?:\.\s*funits)?\s*\)', body_text)
        if compose_stmts and re.search(r'\bcompose\b', body_text):
            gid0 = _resolve_gid(font, gname)
            real_name = font.getGlyphOrder()[gid0]
            glyph0 = font['glyf'][real_name]
            want = [(_glyph_name_of(font, n), int(x), int(y))
                    for n, x, y in compose_stmts]
            if not glyph0.isComposite():
                raise gen.GenerateError(
                    mp.TH073,
                    f"glyph {gname!r} は単純グリフであり compose による"
                    "構造変更は Modify 保持規則と衝突する")
            have = [(c.glyphName, int(c.x), int(c.y))
                    for c in glyph0.components]
            if want != have:
                raise gen.GenerateError(
                    mp.TH073,
                    f"glyph {gname!r} の compose {want} が既存複合構造 "
                    f"{have} と一致しない (構造変更は未対応)")
            body_text = re.sub(
                r'compose\s*\(.*\)\s*;?',
                ' ', body_text)
            if not re.search(r'\b(AlignToGrid|ConstrainTo|Shift|Touch|'
                             r'InterpolateBetween|compute|asm|stab|when)\b',
                             body_text):
                continue  # 一致 compose のみ: 無操作で受理
        # compute / asm / 素のスカラー文。Phase 3 Shift は定数・
        # 動的を問わず scalar 文ストリームが担う (仕様5.3(3)、
        # C10): fullpath の ('shift', recv, method, arg, pos) を
        # その位置の別名束縛で解決し、解決済み点集合の
        # ('dyn_shift', pts, axis, arg, direct_asm) へ変換する。
        # 条件付き (if/while/for/compute 内) でも位置がそのまま
        # 実行条件になる。下の幾何 op 変換では Shift を数える
        # だけで op 化しない (二重生成防止)。
        _binding_objs = comp._binding_objs(gi, gcontours) \
            if gcontours else []
        _direct_asm = any(t.text == 'asm' for t in body_toks)
        _shift_count = [0]
        def _conv_shift(stmts):
            out = []
            for st in stmts:
                if isinstance(st, tuple) and st and st[0] == 'shift':
                    _shift_count[0] += 1
                    _tag, recv, method, arg_ast, _pos = st
                    obj = comp._shift_obj(gi, gcontours,
                                          _binding_objs, st)
                    if obj is None or not obj.get('pts'):
                        raise gen.GenerateError(
                            mp.TH073,
                            f"Shift 対象 {recv!r} を解決できない")
                    if method == 'ShiftX':
                        axis = 0
                    elif method == 'ShiftY':
                        axis = 1
                    elif obj.get('axis') == 'X':
                        axis = 0
                    elif obj.get('axis') == 'Y':
                        axis = 1
                    else:
                        raise gen.GenerateError(
                            mp.TH073,
                            f"Shift 対象 {recv!r} は固有軸が無い")
                    out.append(('dyn_shift', tuple(obj['pts']),
                                axis, arg_ast, _direct_asm))
                    continue
                if isinstance(st, tuple):
                    st = tuple(_conv_shift(x) if isinstance(x, list)
                               else x for x in st)
                out.append(st)
            return out
        scalar_stmts = _conv_shift(comp._scalar_stmts(
            body_toks, context='glyph', typed=True,
            unsafe=(gi < len(comp.glyph_unsafe)
                    and comp.glyph_unsafe[gi])))
        # when ブロックを先に抜き出す (別名チェーンも同じ経路)
        when_spans = []
        for m in re.finditer(r'when\s*\(\s*ppem\s*\)\s*\{', body_text):
            depth, j = 0, m.end() - 1
            while j < len(body_text):
                depth += (body_text[j] == '{') - (body_text[j] == '}')
                j += 1
                if depth == 0:
                    break
            inner = body_text[m.end():j - 1]
            when_spans.append((m.start(), j))
            converted = 0
            # MatchRange 全形式 (in A..B / < <= > >= == N、16進可) を
            # 有効 ppem 域 1..65535 へ切り取り、先勝ちで差し引く
            # (仕様5.4)。空・完全影蔽アームは op を出さず、TH235 は
            # fullpath 警告の伝播で報告する。
            compact_inner = inner.replace(' ', '')
            _int = r'(0[xX][0-9a-fA-F]+|\d+)'
            arm_re = re.compile(
                r'(?:in' + _int + r'\.\.' + _int +
                r'|(<|<=|>|>=|==)' + _int + r')'
                r'=>(\{[^}]*\}|[^;,}]+)[;,]?')
            consumed = []
            for arm in arm_re.finditer(compact_inner):
                # 先行ゼロは10進、0x.. は16進 (K06)
                if arm.group(1) is not None:
                    lo = max(_matchrange_value(arm.group(1)), 1)
                    hi = min(_matchrange_value(arm.group(2)), 65535)
                    raw = [(lo, hi)] if lo <= hi else []
                else:
                    o = arm.group(3)
                    n = _matchrange_value(arm.group(4))
                    raw = {'<': [(1, min(n - 1, 65535))] if n > 1 else [],
                           '<=': [(1, min(n, 65535))] if n >= 1 else [],
                           '>': [(n + 1, 65535)] if n < 65535 else [],
                           '>=': [(max(n, 1), 65535)]
                           if n <= 65535 else [],
                           '==': [(n, n)] if 1 <= n <= 65535 else []}[o]
                effective = list(raw)
                for clo, chi in consumed:
                    nxt = []
                    for elo, ehi in effective:
                        if chi < elo or clo > ehi:
                            nxt.append((elo, ehi))
                            continue
                        if elo < clo:
                            nxt.append((elo, clo - 1))
                        if chi < ehi:
                            nxt.append((chi + 1, ehi))
                    effective = nxt
                consumed += raw
                # 括弧レシーバは素のチェーンと同一 op へ (K06)
                action = _strip_paren_receivers(arm.group(5))
                pos = 0
                while True:
                    gm = _GEO_CALL_RE.search(action, pos)
                    if not gm:
                        break
                    chain = gm.group(1) + gm.group(2)
                    method = gm.group(3)
                    if method not in ('Shift', 'ShiftX', 'ShiftY'):
                        break
                    open_idx = gm.end() - 1
                    close_idx = _matching_paren(action, open_idx)
                    if close_idx is None:
                        raise gen.GenerateError(
                            mp.TH073, f"glyph {gname!r} の when 幾何操作 "
                                      f"{chain}.{method} の括弧が閉じていない")
                    arg = action[open_idx + 1:close_idx]
                    pos = close_idx + 1
                    disp = _px_value(comp, arg, when=True)
                    obj = _resolve_chain(comp, gcontours, chain, aliases)
                    if method == 'ShiftX':
                        axis = 0
                    elif method == 'ShiftY':
                        axis = 1
                    elif obj.get('axis') in ('X', 'Y'):
                        axis = 0 if obj['axis'] == 'X' else 1
                    else:
                        raise gen.GenerateError(
                            mp.TH073,
                            f"glyph {gname!r} の when Shift は固有軸が無い")
                    converted += 1
                    if not effective:
                        continue
                    # K04-2: verified constituents pass through;
                    # generation must not re-extract by name.
                    # K06 round7: one action = one when_pts op
                    # carrying the point set, so generation does
                    # not have to guess operation boundaries by
                    # bundling consecutive same-condition
                    # single-point when ops (which conflated
                    # separate PointRef actions with one EdgeRef
                    # action and skewed warning multiplicity).
                    if obj['pts']:
                        ops.append(('when_pts', list(obj['pts']),
                                    axis, list(effective), disp))
            # 未変換の when 内幾何操作 (区間形式違い・Shift 以外等) は
            # 黙って落とさず TH073 で止める
            if len(_GEO_METHOD_RE.findall(inner.replace(' ', ''))) \
                    != converted:
                raise gen.GenerateError(
                    mp.TH073, f"glyph {gname!r} に未対応形式の when "
                              "幾何操作が残る")
        rest = body_text
        for a, b in reversed(when_spans):
            rest = rest[:a] + ' ' + rest[b:]
        # stab ブロックは comp.stab_info から取るので rest から除く
        rest = re.sub(r'stab\s*\{.*?\}\s*\}', ' ', rest, flags=re.S)
        # 幾何メソッド呼び出しを出現順に変換する。直接チェーンと
        # 別名チェーンは _resolve_chain で同一オブジェクトへ落とす。
        compact = rest.replace(' ', '')
        converted = 0
        geo_shift_count = 0
        pos = 0
        while True:
            m = _GEO_CALL_RE.search(compact, pos)
            if not m:
                break
            chain = m.group(1) + m.group(2)
            method = m.group(3)
            open_idx = m.end() - 1
            close_idx = _matching_paren(compact, open_idx)
            if close_idx is None:
                raise gen.GenerateError(
                    mp.TH073, f"glyph {gname!r} の幾何操作 {chain}."
                              f"{method} の括弧が閉じていない")
            arg = compact[open_idx + 1:close_idx]
            pos = close_idx + 1
            # 別名でも直接でもない未知の識別子レシーバは変換しない
            # (fullpath の TH004/TH014 が先に止めるはず。残れば下の
            # 出現数照合で TH073 になる)
            head = m.group(1)
            if '.' not in head and '(' not in head and \
                    head not in ('Baseline', 'CapHeight') and \
                    head not in aliases:
                continue
            obj = _resolve_chain(comp, gcontours, chain, aliases)
            converted += 1
            ax = 0 if obj.get('axis') == 'X' else \
                1 if obj.get('axis') == 'Y' else None
            if method == 'AlignToGrid':
                if arg:
                    raise gen.GenerateError(
                        mp.TH073, f"AlignToGrid 引数 {arg!r} は未対応")
                if obj['canon_head'] in ('Baseline', 'CapHeight') and \
                        not obj['canon_members']:
                    ops.append(('align_pts', list(obj['pts']), 1))
                elif obj['kind'] == 'pair':
                    ops.append(('align_pair',
                                list(obj['outer']['pts']),
                                list(obj['inner']['pts']), ax))
                elif obj['kind'] == 'edge':
                    ops.append(('align_pts', list(obj['pts']), ax))
                else:  # point: 固有軸のみ、軸なし (raw_pt) は両軸
                    for a in ([ax] if ax is not None else [0, 1]):
                        ops.append(('align_pts', list(obj['pts']), a))
            elif method == 'ConstrainTo':
                if obj['kind'] != 'pair' or not obj.get('width'):
                    raise gen.GenerateError(
                        mp.TH073, f"ConstrainTo 対象 {chain!r} は "
                                  "StemPair.Width/Height のみ対応")
                dim = 'Width' if obj.get('axis') == 'X' else 'Height'
                a = arg.strip()
                while a.startswith('(') and a.endswith(')'):
                    a = a[1:-1].strip()
                tm = re.fullmatch(r'Tokens\.(\w+)', a)
                if tm:
                    tok_name = tm.group(1)
                elif a in token_aliases:
                    tok_name = token_aliases[a]
                else:
                    raise gen.GenerateError(
                        mp.TH073, f"ConstrainTo 引数 {arg!r} は "
                                  "Tokens.val / TokenRef 別名のみ対応")
                if tok_name not in token_index:
                    raise gen.GenerateError(
                        mp.TH073, f"ConstrainTo 引数 {arg!r} は "
                                  "Tokens.val のみ対応")
                ops.append(('constrain_pts',
                            list(obj['outer']['pts']),
                            list(obj['inner']['pts']), ax,
                            token_index[tok_name]))
            elif method in ('Shift', 'ShiftX', 'ShiftY'):
                # Phase 3 Shift (定数・動的とも) は scalar 文
                # ストリームの dyn_shift が生成する。ここでは
                # 出現数照合のため数えるだけ (converted 済み)。
                geo_shift_count += 1
            elif method == 'Touch':
                if arg:
                    raise gen.GenerateError(
                        mp.TH073, f"Touch 引数 {arg!r} は未対応")
                if obj['kind'] == 'pair':
                    ops.append(('touch_pts',
                                list(obj['outer']['pts']), ax))
                    ops.append(('touch_pts',
                                list(obj['inner']['pts']), ax))
                elif obj['kind'] == 'edge':
                    ops.append(('touch_pts', list(obj['pts']), ax))
                else:  # point: 固有軸のみ、軸なしは両軸
                    for a in ([ax] if ax is not None else [0, 1]):
                        ops.append(('touch_pts', list(obj['pts']), a))
            elif method == 'InterpolateBetween':
                parts = _split_top_level(arg)
                if len(parts) != 2:
                    raise gen.GenerateError(
                        mp.TH073, f"InterpolateBetween 引数 {arg!r} は"
                                  "参照2点のみ対応")
                refs = [_resolve_chain(comp, gcontours, p, aliases)
                        for p in parts]
                ops.append(('interp', obj['rep'], refs[0]['rep'],
                            refs[1]['rep'], ax if ax is not None else 0))
        # 未変換の幾何メソッドが残っていないか出現数で照合する
        if len(_GEO_METHOD_RE.findall(compact)) != converted:
            raise gen.GenerateError(
                mp.TH073, f"glyph {gname!r} に未対応の幾何操作が残る")
        # Shift 出現数と dyn_shift 変換数の一致 (黙った落下・
        # 二重生成の防止)。when 内 Shift は両方から除かれる。
        if geo_shift_count != _shift_count[0]:
            raise gen.GenerateError(
                mp.TH073,
                f"glyph {gname!r} の Shift 出現数 {geo_shift_count} と "
                f"dyn_shift 変換数 {_shift_count[0]} が一致しない")
        stab = None
        info = comp.stab_info.get(gname)
        if info:
            exceptions = []
            for lhs, val in info.get('exceptions', []):
                obj = _resolve_chain(comp, gcontours, lhs, aliases)
                if obj['kind'] not in ('edge', 'point'):
                    # 5.6.2: 例外左辺は EdgeRef/PointRef のみ
                    raise gen.GenerateError(
                        'TH014', f"stab exceptions 左辺 {lhs!r} は "
                                 "EdgeRef/PointRef のみ対応")
                mask = None
                if obj.get('axis') == 'X':
                    mask = 0
                elif obj.get('axis') == 'Y':
                    mask = 1
                exceptions.append((list(obj['pts']), int(val), mask))
            stab = {
                'interval': int(info.get('interval', 0)),
                'select': info.get('select', 'All'),
                'stepping': info.get('stepping', 'Discrete'),
                'default': int(info.get('default', 0)),
                'exceptions': exceptions,
                'inject': bool(info.get('inject', False)),
            }
        # unsafe(IgnoreDof) は宣言単位で DoF 検証 (TH002) を免除する
        # (仕様5.3)。fullpath 側の診断免除と生成側の輪郭別 DoF 判定を
        # 一致させるため、フラグを GlyphProgram へ伝播する。多輪郭
        # CJK グリフでは全輪郭アンカーか本免除が必須になる。
        _flags = comp.glyph_flags[gi] \
            if gi < len(getattr(comp, 'glyph_flags', [])) else set()
        glyphs.append(gen.GlyphProgram(
            unicode_cp=_name_to_cp(font, gname), ops=ops, stab=stab,
            scalar_stmts=scalar_stmts,
            # Phase 3 直接 asm があれば Phase 3 末尾復元を出す
            # (仕様5.3節3項(ii)、compiler39)。_direct_asm は
            # dyn_shift の SZPS/SLOOP 前置判定と同一の検出。
            asm_restore=_direct_asm,
            ignore_dof='IgnoreDof' in _flags))
    # 大域 tape の要素型 (K05 round4: top_tape_decls の elem)
    _top_elem = {}
    for _decl in getattr(comp, 'top_tape_decls', ()):
        if len(_decl) >= 4 and _decl[3] in _SCALAR_TYPES:
            _top_elem.setdefault(_decl[0], _decl[3])
    top_tapes = [(name, n, _top_elem[name]) if name in _top_elem
                 else (name, n) for name, n in comp.top_tapes]
    # [[modify.glyphs]] (仕様5.7.2/5.7.3): 非空時は対象リスト。
    # ソース宣言は部分集合でなければ TH073。宣言の無い指定は
    # 空操作対象として追加する (replace=命令除去の明示指定、
    # keep-append=無操作)。重複指定は除去する (5.7.3-6)。
    if config is not None and getattr(config, 'glyphs', None):
        order = font.getGlyphOrder()
        wanted: list[int] = []
        for spec_g in config.glyphs:
            gid = mp.resolve_glyph(
                font, gid=spec_g.get('gid'), name=spec_g.get('name'),
                unicode_cp=spec_g.get('unicode'))
            if gid not in wanted:
                wanted.append(gid)
        declared = {}
        for gp in glyphs:
            declared[mp.resolve_glyph(font, unicode_cp=gp.unicode_cp)] = gp
        extra_declared = [g for g in declared if g not in wanted]
        if extra_declared:
            raise gen.GenerateError(
                mp.TH073,
                "ソース宣言グリフ "
                + ", ".join(f"{order[g]!r}(gid={g})"
                            for g in extra_declared)
                + " が [[modify.glyphs]] 対象リストに無い")
        for gid in wanted:
            if gid not in declared:
                glyphs.append(gen.GlyphProgram(gid=gid))
    return gen.Program(
        glyphs=glyphs, cvt=cvt, functions=functions,
        prep_stmts=prep_stmts, top_tapes=top_tapes,
        # prep/compute に直接 asm があれば prep 末尾復元
        # (仕様5.5.4節、compiler38)。
        prep_asm_restore=any(
            t.text == 'asm'
            for label, toks in comp.entries
            if label in ('prep', 'compute') for t in toks),
        # Zone 0 要求点数 (仕様3.2.2/5.2、compiler40):
        # fullpath 解析値を Payload へ伝播し、適用段が既存
        # maxTwilightPoints との大きい方を書く (5.7.8)。
        # 従来は伝播が無く既存値のままだった。
        max_twilight=result.resource.get('twilight', 0),
        metrics=metrics, kerning=kerning,
        warnings=[d.code for d in result.diagnostics
                  if d.code.startswith(WARNING_PREFIX)])

def modify_source(input_path, output_path, config, src: str):
    """ソース文字列から生成・書き出しまでの一貫経路。"""
    font = mp.open_input(
        input_path, allow_checksum_mismatch=config.allow_checksum_mismatch)
    # program_from_source が実際に読むテーブルだけ実体化する。
    # hmtx (metrics 指定時のみ) 等は fontTools の lazy 展開で
    # アクセス時に同じオブジェクトが得られるため、無条件の
    # GPOS/kern/hmtx/hhea 実体化は CJK全量では無駄になる
    # (compiler8)。この font インスタンスは保存されない。
    for tag in ("head", "maxp", "glyf", "cmap"):
        if tag in font:
            _ = font[tag]
    program = program_from_source(font, src, config)
    return gen.modify_generated(input_path, output_path, config, program)
