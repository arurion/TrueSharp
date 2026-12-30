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

定数境界ループ (compiler179): 初期値・境界・刻みがすべて定数で、
反復変数 (Storage スロット) への書込みが刻み1件だけと証明できる
後方ジャンプループは、反復回数を静的に求めて本体推定をその
回数分合算する (hi も有限になる)。証明できないループは従来どおり
hi=None + unknown='loop-backjump' であり、known は1回分である。

警告判定用の risk 推定 known_risk (compiler179): known に、実測で
危険側 (過小) と分かった成分への補正だけを加えた値である。
stab All Continuous 断片は固定係数式の +1% (大 k 実測比 0.994)、
RandomSinglePoint Continuous 断片は分岐平均で半分に数えた
lerp32 呼出の残り半分 (大 k 実測比 0.743) を呼出側が加える。
それ以外の成分は known と同値であり、一律の安全係数は掛けない
(Discrete 系は実測で安全側のため、境界近傍の誤警告を増やさない)。
known_risk が上限を超えた実行単位は合算警告 TH239 の対象であり、
stab All 断片単独の超過は従来どおり TH238 である (TH238 の意味は
断片単独のまま変えない)。known_risk 以下でも完走保証ではない。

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
    "ESTIMATE_SATURATION",
    "STAB_ALL_CONTINUOUS_RISK_FACTOR",
    "rsp_continuous_risk_extra",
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

#: 推定値の飽和上限。定数境界ループの入れ子乗算で桁数が爆発
#: しないための頭打ちであり、上限判定 (1,000,000) には影響しない。
ESTIMATE_SATURATION = 10 ** 15

#: stab All Continuous 断片の risk 補正係数 (compiler178 実測:
#: k=10^9+7 で推定/実測 0.994。+1% で危険側を覆う)。
STAB_ALL_CONTINUOUS_RISK_FACTOR = 1.01


def rsp_continuous_risk_extra(interval: int) -> int:
    """RandomSinglePoint Continuous 断片の risk 補正分。

    静的推定の分岐平均は、実際には毎回実行される lerp32 呼出
    4件を実効2件分に数えるため、大 k で推定/実測 0.743 まで
    過小になる (compiler178 実測、compiler179 再測でも同傾向)。
    残り2件分を risk 推定へ加える。k が小さい間は known 自体が
    安全側 (実測比 1.35〜1.53) であり、この補正で誤警告が
    増えるのは上限近傍の数%帯だけである。
    """
    return 2 * lerp32_known_cost(interval)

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
_WS = 0x42
_RS = 0x43
_LT, _LTEQ, _GT, _GTEQ, _EQ, _NEQ = 0x50, 0x51, 0x52, 0x53, 0x54, 0x55
_ADD, _SUB = 0x60, 0x61
_CMP_SWAP = {_LT: _GT, _GT: _LT, _LTEQ: _GTEQ, _GTEQ: _LTEQ,
             _EQ: _EQ, _NEQ: _NEQ}
_CMP_NEGATE = {_LT: _GTEQ, _GTEQ: _LT, _LTEQ: _GT, _GT: _LTEQ,
               _EQ: _NEQ, _NEQ: _EQ}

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

    fid は FDEF 直前の定数 push 列の最上位から読む (実フォントの
    PUSHB[n] で fid 列を積んで FDEF を並べる形を含む。compiler179)。
    読めない定義は飛ばす (呼出側では未知 fid として unknown に
    なる)。同一 fid の再定義は後の定義が勝つ (FreeType の挙動)。
    """
    instrs, _trunc = decode_instructions(fpgm_code)
    funcs = {}
    push_stack: list[int] = []
    i = 0
    while i < len(instrs):
        pc, opc, _vals, size = instrs[i]
        if _is_push(opc):
            push_stack.extend(_vals)
            i += 1
            continue
        if opc in (_FDEF, _IDEF):
            fid = push_stack.pop() if push_stack else None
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
            # 定数でない命令はスタック内容を証明できなくする。
            push_stack = []
            i += 1
    return funcs


def _empty():
    return {"lo": 0, "hi": 0, "known": 0, "known_risk": 0,
            "unknown": [], "static": 0}


def _add_unknown(est, reason):
    if reason not in est["unknown"]:
        est["unknown"].append(reason)


def _merge_into(acc, est):
    acc["lo"] += est["lo"]
    acc["known"] += est["known"]
    acc["known_risk"] += est.get("known_risk", est["known"])
    acc["hi"] = None if acc["hi"] is None or est["hi"] is None \
        else acc["hi"] + est["hi"]
    acc["static"] += est["static"]
    for r in est["unknown"]:
        _add_unknown(acc, r)


def _finish(est):
    # known は分岐平均の点推定 (下記 _parse_block)。hi は分岐
    # 最悪側の上限だが、算術ヘルパのビット判定 IF では到達不能
    # な組合せまで数えて大きく過大になるため、警告判定には
    # known_risk (known + 実測で危険側の成分の補正) を使い、
    # hi は区間として報告に残す。
    for key in ("lo", "known", "known_risk"):
        if est[key] > ESTIMATE_SATURATION:
            est[key] = ESTIMATE_SATURATION
    if est["hi"] is not None and est["hi"] > ESTIMATE_SATURATION:
        est["hi"] = ESTIMATE_SATURATION
    if est["known_risk"] < est["known"]:
        est["known_risk"] = est["known"]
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


def _single_push(instr):
    return instr[2][0] if _is_push(instr[1]) and len(instr[2]) == 1 \
        else None


def _loop_trips(init, bound, cmp_op, step):
    """継続条件 cmp(i, bound) の反復回数。証明不能・無限は None。"""
    if step == 0:
        return None
    def holds(v):
        return {_LT: v < bound, _LTEQ: v <= bound, _GT: v > bound,
                _GTEQ: v >= bound, _EQ: v == bound,
                _NEQ: v != bound}[cmp_op]
    if not holds(init):
        return 0
    if cmp_op == _EQ:
        return 1
    if cmp_op == _NEQ:
        diff = bound - init
        if diff % step == 0 and diff // step > 0:
            return diff // step
        return None
    if step > 0:
        if cmp_op == _LT:
            return -(-(bound - init) // step)
        if cmp_op == _LTEQ:
            return (bound - init) // step + 1
        return None  # GT/GTEQ で刻み正は止まらない
    if cmp_op == _GT:
        return -(-(init - bound) // -step)
    if cmp_op == _GTEQ:
        return (init - bound) // -step + 1
    return None


def _body_writes_slot(instrs, start, end, slot, functions,
                      depth=0, seen=()):
    """本体 [start, end) が反復スロットへ刻み以外で書く可能性。

    保守的な形照合であり、疑わしければ True (定数境界として
    扱わず上限不明へ倒す)。刻み形そのものは呼出側で除く。
    """
    k = start
    while k < end:
        opc = instrs[k][1]
        if opc == _WS:
            # 直前8命令内に「push slot の後に RS が続かない」
            # 形があれば、その WS はスロット書込みの疑い。
            window = range(max(start, k - 8), k)
            if not any(_is_push(instrs[m][1]) for m in window):
                return True  # スロットが定数 push で証明できない
            for m in window:
                if _single_push(instrs[m]) == slot and \
                        instrs[m + 1][1] != _RS:
                    return True
        elif opc in (_CALL, _LOOPCALL):
            # fid は直前の定数 push 列の最上位。既知関数の呼出は
            # 反復スロットを書かないと仮定する (コンパイラ生成
            # ヘルパは割当スロットが分離している。既存フォントの
            # 関数では仮定が崩れ得るため、呼出側が hi を上限不明
            # にして理由を残す)。未知 fid は証明できない。
            fid = None
            m = k - 1
            while m >= start and _is_push(instrs[m][1]):
                if fid is None and instrs[m][2]:
                    fid = instrs[m][2][-1]
                m -= 1
            if fid is None or fid not in functions:
                return True
        k += 1
    return False


def _match_constant_loop(instrs, i, end, functions, call_stack,
                         cache, function_known):
    """定数境界ループ形なら (est, 次 index)、でなければ None。

    形 (コンパイラ生成の for/while と同形):
      push exit_off; push slot; RS; 定数式 bound; CMP; JROF/JROT
      本体 (刻み push slot; push slot; RS; push step; ADD/SUB; WS
      をちょうど1件含む)
      push back_off; JMPR   (head へ戻る)
    初期値は head 直前の push slot; push init; WS (間に書込み・
    呼出・ジャンプを挟まない範囲で遡る)。証明できない形は
    None を返し、通常の上限不明推定へ倒す。
    """
    if i + 6 > end:
        return None
    exit_off = _single_push(instrs[i])
    if exit_off is None:
        return None
    slot = bound = cmp_op = jump_at = None
    # push slot; RS; 定数式 / 定数式; push slot; RS の2形。
    # 定数式は push と四則演算だけの列 (大きな境界は 26.6
    # 固定小数点の MUL 列で生成される)。
    def const_expr(start):
        stack = []
        k = start
        while k < end and k - start <= 32:
            opc = instrs[k][1]
            if _is_push(opc):
                stack.extend(instrs[k][2])
            elif opc in (_ADD, _SUB, 0x62, 0x63) and len(stack) >= 2:
                b, a = stack.pop(), stack.pop()
                if opc == _ADD:
                    stack.append(a + b)
                elif opc == _SUB:
                    stack.append(a - b)
                elif opc == 0x63:  # MUL: (a*b)/64、割り切れる形のみ
                    if (a * b) % 64:
                        return None
                    stack.append(a * b // 64)
                else:  # DIV: (a*64)/b、割り切れる形のみ
                    if b == 0 or (a * 64) % b:
                        return None
                    stack.append(a * 64 // b)
            elif opc in (0x64, 0x65) and stack:  # ABS / NEG
                stack.append(abs(stack.pop()) if opc == 0x64
                             else -stack.pop())
            else:
                break
            k += 1
        if len(stack) == 1 and k < end:
            return stack[0], k
        return None

    if i + 2 < end and instrs[i + 2][1] == _RS \
            and _single_push(instrs[i + 1]) is not None:
        slot = _single_push(instrs[i + 1])
        parsed = const_expr(i + 3)
        if parsed is not None:
            bound, cmp_at = parsed
            cmp_op = instrs[cmp_at][1]
            jump_at = cmp_at + 1
    else:
        parsed = const_expr(i + 1)
        if parsed is not None:
            bound, rs_at = parsed
            if rs_at + 2 < end and instrs[rs_at + 1][1] == _RS \
                    and _single_push(instrs[rs_at]) is not None:
                slot = _single_push(instrs[rs_at])
                cmp_op = _CMP_SWAP.get(instrs[rs_at + 2][1])
                jump_at = rs_at + 3
    if slot is None or bound is None or cmp_op not in _CMP_SWAP \
            or jump_at is None or jump_at >= end:
        return None
    jump_op = instrs[jump_at][1]
    if jump_op not in (_JROF, _JROT):
        return None
    if jump_op == _JROT:
        cmp_op = _CMP_NEGATE[cmp_op]
    head_pc = instrs[i][0]
    exit_pc = instrs[jump_at][0] + exit_off
    # 後方 JMPR (head へ戻る) を探す。複数あれば continue 等の
    # 疑いで保守的に諦める。
    backs = []
    for j in range(jump_at + 2, end):
        if instrs[j][1] == _JMPR:
            off = _single_push(instrs[j - 1])
            if off is not None and instrs[j][0] + off == head_pc:
                backs.append(j)
    if len(backs) != 1:
        return None
    j = backs[0]
    after_pc = instrs[j + 1][0] if j + 1 < len(instrs) else \
        instrs[j][0] + instrs[j][3]
    if exit_pc != after_pc:
        return None
    # 初期値: 直前の push slot; push init; WS を遡って探す。
    init = None
    for k in range(i - 1, max(-1, i - 129), -1):
        opc = instrs[k][1]
        if opc == _WS:
            if k >= 2 and _single_push(instrs[k - 2]) is not None \
                    and _single_push(instrs[k - 1]) is not None:
                if _single_push(instrs[k - 2]) == slot:
                    init = _single_push(instrs[k - 1])
                    break
                continue  # 他スロットへの定数書込みは跨いでよい
            break
        if opc in (_JMPR, _JROT, _JROF, _CALL, _LOOPCALL, _IF,
                   _ELSE, _EIF, _FDEF, _IDEF, _ENDF):
            break
    if init is None:
        return None
    # 刻み形をちょうど1件探す。
    body_start, body_end = jump_at + 1, j - 1  # push back_off の手前
    steps = []
    for k in range(body_start, body_end - 5):
        if _single_push(instrs[k]) == slot \
                and _single_push(instrs[k + 1]) == slot \
                and instrs[k + 2][1] == _RS \
                and _single_push(instrs[k + 3]) is not None \
                and instrs[k + 4][1] in (_ADD, _SUB) \
                and instrs[k + 5][1] == _WS:
            v = _single_push(instrs[k + 3])
            steps.append((k, v if instrs[k + 4][1] == _ADD else -v))
    if len(steps) != 1:
        return None
    step_at, step = steps[0]
    trips = _loop_trips(init, bound, cmp_op, step)
    if trips is None:
        return None
    # 刻み以外のスロット書込み・呼出越し書込みの疑いを除く。
    for seg_start, seg_end in ((body_start, step_at),
                               (step_at + 6, body_end)):
        if _body_writes_slot(instrs, seg_start, seg_end, slot,
                             functions):
            return None
    body, _next, term = _parse_block(
        instrs, body_start, body_end, functions, call_stack, cache,
        function_known)
    if term is not None or any(
            r in body["unknown"] for r in
            ("loop-backjump", "dynamic-jump", "jump-target-unknown",
             "unbalanced-if", "unbalanced-fdef")):
        return None
    head_cost = jump_at - i + 1
    est = _empty()
    est["lo"] = head_cost * (trips + 1) + trips * (body["lo"] + 2)
    est["known"] = head_cost * (trips + 1) \
        + trips * (body["known"] + 2)
    est["known_risk"] = head_cost * (trips + 1) + trips * (
        max(body["known_risk"], body["known"]) + 2)
    has_call = any(instrs[k][1] in (_CALL, _LOOPCALL)
                   for k in range(body_start, body_end))
    est["hi"] = None if body["hi"] is None or has_call else \
        head_cost * (trips + 1) + trips * (body["hi"] + 2)
    if has_call:
        _add_unknown(est, "loop-call-slot-assumption")
    est["static"] = head_cost + body["static"] + 2
    for r in body["unknown"]:
        _add_unknown(est, r)
    return _finish(est), j + 1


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
        if _is_push(opc):
            loop = _match_constant_loop(
                instrs, i, end, functions, call_stack, cache,
                function_known)
            if loop is not None:
                loop_est, i = loop
                _merge_into(acc, loop_est)
                recent_pushes = []
                continue
        acc["static"] += 1
        if _is_push(opc):
            acc["lo"] += 1
            acc["known"] += 1
            if acc["hi"] is not None:
                acc["hi"] += 1
            # 多値 push の末尾が CALL の fid / LOOPCALL の
            # (回数, fid) になる実フォント形を含む (compiler179)。
            recent_pushes.extend(vals)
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


def point_estimate(value: int, unknown=(), risk_extra: int = 0,
                   risk_factor: float = 1.0) -> dict:
    """固定係数式など点推定値を推定 dict 形にする。

    risk_extra / risk_factor は known_risk への補正 (実測で
    危険側の成分のみ。モジュール冒頭の説明参照)。
    """
    value = int(value)
    risk = round(value * risk_factor) + int(risk_extra)
    est = {"lo": value, "hi": value, "known": value,
           "known_risk": max(value, risk),
           "unknown": list(unknown), "static": 0}
    return _finish(est)


def combine_estimates(*ests) -> dict:
    acc = _empty()
    for est in ests:
        if est:
            _merge_into(acc, est)
    return _finish(acc)


def aggregate_report(units: dict) -> dict:
    """実行単位 dict {名前: est} から合算報告を作る。

    units のキーは 'fpgm' / 'prep' / 'glyph:<名前>' 等。
    worst は known 最大の単位、over_cap_units は known が上限を
    超えた単位名、risk_over_cap_units は known_risk (危険側補正
    込み) が上限を超えた単位名で合算警告 TH239 の対象、
    unknown_units は hi が上限不明の単位名。all_glyphs_once は
    グリフ単位 known の合計 (参考値。上限は単位ごとのため
    比較しない)。
    """
    worst_name, worst_known, worst_risk = None, -1, 0
    over, risk_over, unknown_units = [], [], []
    glyph_total = 0
    for name, est in units.items():
        risk = est.get("known_risk", est["known"])
        if est["known"] > worst_known:
            worst_name, worst_known, worst_risk = \
                name, est["known"], risk
        if est["known"] > INS_CAP:
            over.append(name)
        if risk > INS_CAP:
            risk_over.append(name)
        if est["hi"] is None:
            unknown_units.append(name)
        if name.startswith("glyph:"):
            glyph_total += est["known"]
    return {
        "cap": INS_CAP,
        "freetype_verified": FREETYPE_VERIFIED,
        "units": units,
        "worst_unit": worst_name,
        "worst_known": worst_known if worst_name else 0,
        "worst_known_risk": worst_risk if worst_name else 0,
        "over_cap_units": over,
        "risk_over_cap_units": risk_over,
        "unknown_units": unknown_units,
        "all_glyphs_once_known": glyph_total,
        "completion_guaranteed": False,
    }
