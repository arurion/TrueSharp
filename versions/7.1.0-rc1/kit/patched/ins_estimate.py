#!/usr/bin/env python3
"""総命令数合算推定 (F5 / K06, compiler178 C系統).

FreeType TT_RunIns の総命令数上限 (1,000,000) は実行単位
(fpgm トップレベル / prep / 各グリフ) ごとに課される。グリフ
同士・prep・fpgm を跨いだ合計に上限は課されないため、本推定は
実行単位ごとに合算し、フォント全体では最悪単位を報告する
(全グリフを1回ずつ実行した場合の合計は参考値として別に持ち、
上限とは比較しない)。

計数規則は ftruncnt INSCNT 実測 (compiler178) で確認した:
PUSHB/NPUSHB 等の複数値 push は1命令、IF のスキップ側と
FDEF 本体 (定義時) は数えず、CALL は本体+ENDF、LOOPCALL は
1+回数*(本体+ENDF)、SLOOP 付き命令も1命令である。

推定は区間 [lo, hi] と点推定 known を返す:
- lo: 分岐の安い側・ループ1回分までの既知分。前方ジャンプの
  スキップ分は lo に入れない。ただしループ0回で済む経路や
  stab 係数誤差までは織り込まないため、厳密な下界ではない。
- hi: 分岐の高い側 (ppem・ホスト時刻等の最悪側)。後方
  ジャンプ (ループ反復回数が実行時依存)、未知 fid の CALL、
  動的回数の LOOPCALL、再帰呼出、未定義 opcode、切れた push
  がある場合は hi=None (上限不明) とし、unknown に理由を残す。
- known: 分岐平均 (then/else の平均、ELSE 無しは実行/不実行の
  平均) の点推定。hi は到達不能な分岐組合せまで数える上限で
  算術ヘルパでは実測の数倍〜十数倍になるため、警告判定は
  known が上限を超えた場合に行い、hi は区間として報告する。
  known が上限以下でも完走保証にはならない (分岐の最悪側・
  ループ反復・stab 係数誤差で超え得る)。

stab select=All 断片は実行命令数が頂点数に比例し静的走査では
16倍アンロール1回分しか数えられないため、呼出側が固定係数式
(stab_all_estimate, 仕様5.6.2節3項) の値へ置換して合算する。
RandomSinglePoint 断片は頂点数に比例しないため静的推定で足りる。

上限 1,000,000 は OpenType 規格ではなく FreeType 実装上限で
ある。検証範囲: FreeType 2.12.1 (仕様5.5.2節注記の実測、
ftrun2121 / ftruncnt INSCNT) および compiler178 時点の
システム FreeType 2.13.2 での上限到達確認。他ラスタライザの
同一挙動は主張しない。
"""
from __future__ import annotations

__all__ = [
    "INS_CAP",
    "FREETYPE_VERIFIED",
    "HELPER_KNOWN_COSTS",
    "lerp32_known_cost",
    "decode_instructions",
    "extract_functions",
    "estimate_code",
    "combine_estimates",
    "point_estimate",
    "aggregate_report",
]

#: FreeType TT_RunIns 総命令数上限 (実行単位ごと)。
INS_CAP = 1_000_000

#: 上限を実測した FreeType の範囲。これ以外は主張しない。
FREETYPE_VERIFIED = (
    "FreeType 2.12.1 (spec 5.5.2 measured, ftrun2121/ftruncnt "
    "INSCNT) and 2.13.2 (compiler178 cap-reach check); other "
    "rasterizers not claimed")

#: コンパイラ生成ヘルパ1呼出の known 点推定 (本体+ENDF)。
#: 分岐平均では除算系ヘルパを大きく過小推定するため (高速パスが
#: lo 側にあり実引数では通常遅い側を通る)、ftruncnt INSCNT
#: 実測 (compiler178、代表引数での最大標本) を使う。引数依存の
#: 残差は誤差帯として残る。lerp32 は k 依存のため表に入れず
#: lerp32_known_cost を呼出側が stab interval で与える。
HELPER_KNOWN_COSTS = {
    "tdiv_pos": 1360,
    "signed_tdiv": 1450,
    "signed_mod": 1470,
    "schrage": 1360,
    "bitop": 2510,
    "shl": 410,
    "ashr": 1450,
    "ashr_spec": 1490,
    "shl5": 290,
    "cast_px": 2610,
    "cast_funits": 1340,
}


def lerp32_known_cost(k: int) -> int:
    """lerp32 1呼出の known 点推定 (本体+ENDF)。

    stab 固定係数式の lerp 項 (仕様5.6.2節3項) と同じ式。
    実測: k=10 で約1,830、k=10^9+7 で約19,800 (compiler178)。
    """
    import math
    k = max(1, int(k))
    bl = max(1, k.bit_length())
    lg = math.log2(k)
    cost = 700 + 300 * bl
    if lg > 25:
        cost += round(2050 * max(0.0, lg - 25.5)
                      + 900 * (lg - int(lg)))
    return cost


# opcode 定数 (TrueType 命令表)
_IF = 0x58
_ELSE = 0x1B
_EIF = 0x59
_JMPR = 0x1C
_JROT = 0x78
_JROF = 0x79
_CALL = 0x2B
_LOOPCALL = 0x2A
_FDEF = 0x2C
_IDEF = 0x89
_ENDF = 0x2D
_NPUSHB = 0x40
_NPUSHW = 0x41

# 未定義 opcode (IDEF で定義され得るものを含む)。実行されれば
# 本体分が不明なため unknown として扱う。
_UNDEFINED = ({0x28, 0x7B, 0x83, 0x84, 0x8F, 0x90}
              | set(range(0x92, 0xB0)))


def decode_instructions(code: bytes):
    """[(pc, opcode, operands tuple, size)] と切断有無を返す。

    operands は push 系のみ値の tuple、それ以外は空 tuple。
    末尾で切れた push は size を残り全部として1件にし、
    truncated=True を返す。
    """
    out = []
    i, n = 0, len(code)
    truncated = False
    while i < n:
        opc = code[i]
        if 0xB0 <= opc <= 0xB7:            # PUSHB[n]
            cnt = opc - 0xB0 + 1
            vals = tuple(code[i + 1:i + 1 + cnt])
            size = 1 + cnt
            if len(vals) < cnt:
                truncated = True
                size = n - i
            out.append((i, opc, vals, size))
            i += size
        elif 0xB8 <= opc <= 0xBF:          # PUSHW[n]
            cnt = opc - 0xB8 + 1
            vals = tuple(
                int.from_bytes(code[i + 1 + 2 * j:i + 3 + 2 * j],
                               "big", signed=True)
                for j in range(cnt)
                if i + 3 + 2 * j <= n)
            size = 1 + 2 * cnt
            if len(vals) < cnt:
                truncated = True
                size = n - i
            out.append((i, opc, vals, size))
            i += size
        elif opc == _NPUSHB:
            if i + 1 >= n:
                truncated = True
                out.append((i, opc, (), n - i))
                break
            cnt = code[i + 1]
            vals = tuple(code[i + 2:i + 2 + cnt])
            size = 2 + cnt
            if len(vals) < cnt:
                truncated = True
                size = n - i
            out.append((i, opc, vals, size))
            i += size
        elif opc == _NPUSHW:
            if i + 1 >= n:
                truncated = True
                out.append((i, opc, (), n - i))
                break
            cnt = code[i + 1]
            vals = tuple(
                int.from_bytes(code[i + 2 + 2 * j:i + 4 + 2 * j],
                               "big", signed=True)
                for j in range(cnt)
                if i + 4 + 2 * j <= n)
            size = 2 + 2 * cnt
            if len(vals) < cnt:
                truncated = True
                size = n - i
            out.append((i, opc, vals, size))
            i += size
        else:
            out.append((i, opc, (), 1))
            i += 1
    return out, truncated


def _is_push(opc):
    return opc in (_NPUSHB, _NPUSHW) or 0xB0 <= opc <= 0xBF


def extract_functions(fpgm_code: bytes) -> dict:
    """fpgm バイトコードから {fid: 本体バイトコード} を取り出す。

    fid は FDEF 直前の単一値 push から読む。読めない定義は
    飛ばす (呼出側では未知 fid として unknown になる)。
    同一 fid の再定義は後の定義が勝つ (FreeType の挙動)。
    """
    instrs, _trunc = decode_instructions(fpgm_code)
    funcs = {}
    i = 0
    while i < len(instrs):
        pc, opc, _vals, size = instrs[i]
        if opc in (_FDEF, _IDEF):
            fid = None
            if i > 0 and _is_push(instrs[i - 1][1]) \
                    and len(instrs[i - 1][2]) == 1:
                fid = instrs[i - 1][2][0]
            depth = 1
            j = i + 1
            while j < len(instrs) and depth:
                if instrs[j][1] in (_FDEF, _IDEF):
                    depth += 1
                elif instrs[j][1] == _ENDF:
                    depth -= 1
                j += 1
            if fid is not None and depth == 0:
                body_start = pc + size
                body_end = instrs[j - 1][0]  # ENDF の pc
                funcs[fid] = fpgm_code[body_start:body_end]
            i = j
        else:
            i += 1
    return funcs


def _empty():
    return {"lo": 0, "hi": 0, "known": 0, "unknown": [],
            "static": 0}


def _add_unknown(est, reason):
    if reason not in est["unknown"]:
        est["unknown"].append(reason)


def _merge_into(acc, est):
    acc["lo"] += est["lo"]
    acc["known"] += est["known"]
    acc["hi"] = None if acc["hi"] is None or est["hi"] is None \
        else acc["hi"] + est["hi"]
    acc["static"] += est["static"]
    for r in est["unknown"]:
        _add_unknown(acc, r)


def _finish(est):
    # known は分岐平均の点推定 (下記 _parse_block)。hi は分岐
    # 最悪側の上限だが、算術ヘルパのビット判定 IF では到達不能
    # な組合せまで数えて大きく過大になるため、警告判定には
    # known を使い、hi は区間として報告に残す。
    return est


def estimate_code(code: bytes, functions: dict | None = None,
                  _call_stack: tuple = (), _cache: dict | None = None,
                  function_known: dict | None = None) -> dict:
    """バイトコード1実行単位分の実行命令数推定。

    functions は extract_functions の {fid: 本体}。CALL /
    定数回数 LOOPCALL は本体を展開して数える。
    """
    instrs, truncated = decode_instructions(code)
    # _cache は同一 functions 対応表に対する本体推定の共有用
    # (fid -> est)。対応表が違う呼出では共有してはならない。
    est = _estimate_range(instrs, 0, len(instrs), functions or {},
                          _call_stack,
                          {} if _cache is None else _cache,
                          function_known or {})
    if truncated:
        est["hi"] = None
        _add_unknown(est, "truncated-push")
        _finish(est)
    return est


def _estimate_range(instrs, start, end, functions, call_stack, cache,
                    function_known):
    """instrs[start:end] の推定。ELSE/EIF/ENDF で止まる場合は
    (est, 次の index, 終端 opcode or None) を内部で使うため、
    ここでは終端まで消費した前提の est のみ返す公開形にせず、
    _parse_block を使う。"""
    est, _next, _term = _parse_block(instrs, start, end, functions,
                                     call_stack, cache, function_known)
    return _finish(est)


def _parse_block(instrs, i, end, functions, call_stack, cache,
                 function_known):
    """ELSE/EIF/ENDF または end までを数え (est, index, term)。"""
    acc = _empty()
    # 直近の単一値 push の値列 (CALL fid / LOOPCALL 回数・fid /
    # ジャンプオフセットの解決用)。push 以外で消す。
    recent_pushes = []
    while i < end:
        pc, opc, vals, size = instrs[i]
        if opc in (_ELSE, _EIF, _ENDF):
            return acc, i, opc
        acc["static"] += 1
        if _is_push(opc):
            acc["lo"] += 1
            acc["known"] += 1
            if acc["hi"] is not None:
                acc["hi"] += 1
            if len(vals) == 1:
                recent_pushes.append(vals[0])
            else:
                recent_pushes = []
            i += 1
            continue
        if opc == _IF:
            then_est, j, term = _parse_block(
                instrs, i + 1, end, functions, call_stack, cache,
                function_known)
            else_est = _empty()
            has_else = term == _ELSE
            if has_else:
                else_est, j, term = _parse_block(
                    instrs, j + 1, end, functions, call_stack, cache,
                    function_known)
            # IF 自体1。EIF は then 実行時と ELSE 経由時のみ
            # 数え、ELSE 無しで飛ばした場合は数えない
            # (ftruncnt 実測: false+else=push+IF+else+1、
            #  false のみ=push+IF)。条件 push は既に数えた。
            acc["lo"] += 1 + min(then_est["lo"] + 1,
                                 else_est["lo"] + 1 if has_else
                                 else 0)
            if acc["hi"] is not None:
                if then_est["hi"] is None or else_est["hi"] is None:
                    acc["hi"] = None
                else:
                    acc["hi"] += 1 + max(
                        then_est["hi"] + 1,
                        else_est["hi"] + 1 if has_else else 0)
            acc["known"] += 1 + round(
                (then_est["known"] + 1
                 + (else_est["known"] + 1 if has_else else 0)) / 2)
            acc["static"] += then_est["static"] + else_est["static"]
            for r in then_est["unknown"] + else_est["unknown"]:
                _add_unknown(acc, r)
            if term != _EIF:
                acc["hi"] = None
                _add_unknown(acc, "unbalanced-if")
                i = j
            else:
                i = j + 1
            recent_pushes = []
            continue
        if opc in (_FDEF, _IDEF):
            # 定義時は本体をスキップし FDEF 自体だけ数える。
            depth = 1
            j = i + 1
            while j < end and depth:
                if instrs[j][1] in (_FDEF, _IDEF):
                    depth += 1
                elif instrs[j][1] == _ENDF:
                    depth -= 1
                j += 1
            acc["lo"] += 1
            acc["known"] += 1
            if acc["hi"] is not None:
                acc["hi"] += 1
            acc["static"] += (j - i - 1)
            if depth:
                acc["hi"] = None
                _add_unknown(acc, "unbalanced-fdef")
            i = j
            recent_pushes = []
            continue
        if opc in (_JMPR, _JROT, _JROF):
            offset = recent_pushes[-1] if recent_pushes else None
            acc["lo"] += 1
            acc["known"] += 1
            if acc["hi"] is not None:
                acc["hi"] += 1
            if offset is None:
                acc["hi"] = None
                _add_unknown(acc, "dynamic-jump")
                i += 1
            else:
                target_pc = pc + offset
                # 対象 index を探す (命令境界でなければ不明)
                tgt = None
                for k in range(len(instrs)):
                    if instrs[k][0] == target_pc:
                        tgt = k
                        break
                    if instrs[k][0] > target_pc:
                        break
                if tgt is None:
                    acc["hi"] = None
                    _add_unknown(acc, "jump-target-unknown")
                    i += 1
                elif tgt <= i:
                    # 後方ジャンプ: 反復回数は実行時依存。
                    # 本体は列として1回分だけ数え済み。
                    acc["hi"] = None
                    _add_unknown(acc, "loop-backjump")
                    i += 1
                elif opc == _JMPR:
                    # 無条件前方: 飛ばす分は実行されない。
                    acc["static"] += tgt - i - 1
                    i = tgt
                else:
                    # 条件前方: 飛ばす分は分岐の高い側だけに入る。
                    skipped, _j, _t = _parse_block(
                        instrs, i + 1, tgt, functions, call_stack, cache,
                        function_known)
                    acc["known"] += round(skipped["known"] / 2)
                    if acc["hi"] is not None:
                        acc["hi"] = None if skipped["hi"] is None \
                            else acc["hi"] + skipped["hi"]
                    acc["static"] += skipped["static"]
                    for r in skipped["unknown"]:
                        _add_unknown(acc, r)
                    i = tgt
            recent_pushes = []
            continue
        if opc == _CALL:
            fid = recent_pushes[-1] if recent_pushes else None
            _count_call(acc, fid, 1, functions, call_stack, cache,
                        function_known)
            i += 1
            recent_pushes = []
            continue
        if opc == _LOOPCALL:
            if len(recent_pushes) >= 2:
                count, fid = recent_pushes[-2], recent_pushes[-1]
                if count < 0:
                    acc["lo"] += 1
                    acc["known"] += 1
                    acc["hi"] = None
                    _add_unknown(acc, "loopcall-negative-count")
                else:
                    _count_call(acc, fid, count, functions,
                                call_stack, cache, function_known)
            else:
                acc["lo"] += 1
                acc["known"] += 1
                acc["hi"] = None
                _add_unknown(acc, "loopcall-dynamic")
            i += 1
            recent_pushes = []
            continue
        # 通常命令: 1命令。未定義 opcode は本体不明。
        acc["lo"] += 1
        acc["known"] += 1
        if acc["hi"] is not None:
            acc["hi"] += 1
        if opc in _UNDEFINED:
            acc["hi"] = None
            _add_unknown(acc, "undefined-opcode")
        elif opc == 0x91:  # GETVARIATION: 軸数依存だが1命令
            _add_unknown(acc, "getvariation")
        i += 1
        recent_pushes = []
    return acc, i, None


def _count_call(acc, fid, count, functions, call_stack, cache,
                function_known):
    """CALL/LOOPCALL 1件分を acc へ加える (呼出命令自体1含む)。"""
    acc["lo"] += 1
    acc["known"] += 1
    if acc["hi"] is not None:
        acc["hi"] += 1
    if fid is None or fid not in functions:
        acc["hi"] = None
        _add_unknown(acc, "unknown-call")
        return
    if fid in call_stack:
        acc["hi"] = None
        _add_unknown(acc, "recursive-call")
        return
    if fid in cache and not call_stack:
        body = cache[fid]
    else:
        body = estimate_code(functions[fid], functions,
                             call_stack + (fid,), cache,
                             function_known)
        if not call_stack:
            cache[fid] = body
    # 本体 + ENDF を count 回。
    acc["lo"] += count * (body["lo"] + 1)
    if fid in function_known:
        acc["known"] += count * function_known[fid]
    else:
        acc["known"] += count * (body["known"] + 1)
    if acc["hi"] is not None:
        acc["hi"] = None if body["hi"] is None \
            else acc["hi"] + count * (body["hi"] + 1)
    acc["static"] += body["static"]
    for r in body["unknown"]:
        _add_unknown(acc, r)


def point_estimate(value: int, unknown=()) -> dict:
    """固定係数式など点推定値を推定 dict 形にする。"""
    est = {"lo": int(value), "hi": int(value), "known": int(value),
           "unknown": list(unknown), "static": 0}
    return est


def combine_estimates(*ests) -> dict:
    acc = _empty()
    for est in ests:
        if est:
            _merge_into(acc, est)
    return _finish(acc)


def aggregate_report(units: dict) -> dict:
    """実行単位 dict {名前: est} から合算報告を作る。

    units のキーは 'fpgm' / 'prep' / 'glyph:<名前>' 等。
    worst は known 最大の単位、over_cap は known が上限を
    超えた単位名、all_glyphs_once はグリフ単位 known の合計
    (参考値。上限は単位ごとのため比較しない)。
    """
    worst_name, worst_known = None, -1
    over = []
    glyph_total = 0
    for name, est in units.items():
        if est["known"] > worst_known:
            worst_name, worst_known = name, est["known"]
        if est["known"] > INS_CAP:
            over.append(name)
        if name.startswith("glyph:"):
            glyph_total += est["known"]
    return {
        "cap": INS_CAP,
        "freetype_verified": FREETYPE_VERIFIED,
        "units": units,
        "worst_unit": worst_name,
        "worst_known": worst_known if worst_name else 0,
        "over_cap_units": over,
        "all_glyphs_once_known": glyph_total,
        "completion_guaranteed": False,
    }
