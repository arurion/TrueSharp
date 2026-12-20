#!/usr/bin/env python3
"""compiler31: K05 残FAIL縮小 (系統A)。

compiler30 残FAILのうち、安全性を弱めず縮小できる範囲を
是正した。

- 介在文経由の loop 持ち越し (tsc.may_leak_fns /
  storage_plan 複写): トップレベル raw 文の間に loop 不変と
  証明できるスカラー文 (decl/assign/tape 書込み/expr-pop
  と、その上の制御構造。ユーザー呼出・raw・幾何 shift・
  未知ノードを含まない) が介在しても、証明済み出口 loop
  を次 raw 文の入口へ持ち越す。生成スカラー列と共有
  ヘルパは SLOOP/SZP/loop 消費命令を発行しないためである。
  ユーザー呼出は被呼出出口 loop が任意であり得る (単体/
  Modify 生成には関数出口 GS 復元が無い) ため連鎖を切る。
  関数入口 loop=1 は仮定しない。
- ODD/EVEN 由来個数の定数解決 (tsc / storage_plan /
  fullpath): ODD/EVEN は round_state で丸めてから偶奇判定
  する。列内 setter で証明できた平坦モード (RTG/RTHG/
  RTDG/RUTG/RDTG/ROFF) の下で、丸め同点でない定数だけ
  畳み込む。入口モードは仮定せず、SROUND/S45ROUND 下と
  同点は未知のまま。ROUND/NROUND はエンジン補償量が
  命令セット文面で固定されないため、証明済みモード下
  でも畳み込まない。
- fullpath asm ブロック間状態の合流判定: if/else 両枝
  出口・else 無し if の skip 経路との合流を成分ごとに
  判定し、一致する成分だけ持ち越す。while/for は出口が
  入口と完全一致する不動点の場合のみ持ち越す。あわせて
  else 入口の汚染を是正した (従来は then 枝先頭の Shift /
  asm 関数呼出によるリセットが else 入口へ漏れ、証明済み
  loop=2 下の else SHP 1点形を受理し均衡な2点形を
  TH115 にしていた安全側でない食い違い)。
- 補助解析の定数畳み込み統一: generate._raw_may_write /
  storage_plan.analyze_raw_access / stackpeak の非 exact
  MUL/DIV 切り捨て畳み込みと、generate (LSB 判定) /
  stackpeak (整数部判定) の ODD/EVEN 畳み込みは、どの
  丸めモードとも一致せず WS[] スロット・最終値・ピーク
  個数を取り違え得たため、exact のみ畳み込む / 未知へ
  統一した (stackpeak の MUL は >>6 欠落も是正)。

生成バイト: 分類が変わる形 (介在 decl 均衡・ODD 均衡
関数を二項右辺で呼ぶ形) では保護列が外れて payload が
変わるのが是正そのものである。分類不変形 (連続 raw・
CLEAR・均衡 PUSH/POP) は compiler30 の payload ハッシュ
と一致する (実測)。

残FAIL (本テストでは固定しない): 入口 loop に依存する
単独 raw・動的個数・非 exact MUL/DIV・入口/SROUND 下/
同点の ODD/EVEN・ROUND/NROUND 由来個数、asm ブロックを
含まない制御構造を挟んだ合流・else-if 連鎖の合流・
ブロックを跨いだ丸めモード、動的点番号の Zone 0 計上。
tz_* と注釈なし素通りは現裁定どおり FAIL 維持。
失敗は FAIL 明示・非0終了。
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import generate as gen            # noqa: E402
import modify_proto as mp         # noqa: E402
import stackpeak                  # noqa: E402
import storage_plan as splan      # noqa: E402
import tsc                        # noqa: E402
import fullpath                   # noqa: E402
import test_compiler26_k05 as t26  # noqa: E402

FONT = t26.FONT
RESULTS: list[tuple[str, bool, str]] = []
OPS = [("align", ("stem", "Leftmost")),
       ("align", ("edge", "Baseline"))]
ALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid();')


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def prog(body):
    return gen.Program(
        functions={"cf": {"params": ["a"],
                          "body": body + [("return",
                                            ("lit", 128))]}},
        glyphs=[gen.GlyphProgram(
            0x48, ops=list(OPS),
            scalar_stmts=[("decl", "y",
                           ("bin", "+", ("lit", 64),
                            ("call", "cf", [("lit", 1)])))])])


def codes(src):
    return fullpath.compile_source(src).codes


def glyph(asm):
    return codes(f'glyph("A") {{ unsafe(AllowStackGlitch) '
                 f'{{ {asm} }} {ALIGN} }}')


def odd_raw(setter, value, opcode=0x56, extra=1):
    """setter; PUSH value; ODD/EVEN; PUSH extra; ADD; SLOOP;
    SHP (extra+result) 点。均衡なら非 MayLeak。"""
    push = bytes([0xB8]) + value.to_bytes(2, 'big', signed=True)
    pts = extra + 1  # result=1 の形を既定とする
    return (setter + push + bytes([opcode, 0xB0, extra, 0x60,
                                   0x17, 0xB0 + pts - 1])
            + bytes(range(pts)) + bytes([0x33]))


def main() -> int:
    # --- 介在文経由の loop 持ち越し ---
    sloop2 = ("raw", bytes([0xB0, 2, 0x17]))
    shp2 = ("raw", bytes([0xB1, 0, 1, 0x33]))
    shp1 = ("raw", bytes([0xB0, 0, 0x33]))
    bal_raw = ("raw", bytes([0xB0, 2, 0x17, 0xB1, 0, 1, 0x33]))
    for name, body, want in [
            ('decl介在均衡',
             [sloop2, ("decl", "x", ("lit", 1)), shp2],
             frozenset()),
            ('decl介在深度不足',
             [sloop2, ("decl", "x", ("lit", 1)), shp1],
             frozenset({'f'})),
            ('assign介在均衡',
             [sloop2, ("assign", "x", ("bin", "+", ("var", "a"),
                                         ("lit", 1))), shp2],
             frozenset()),
            ('binopヘルパ介在均衡',
             [sloop2, ("decl", "x", ("bin", "/", ("lit", 8),
                                     ("lit", 2))), shp2],
             frozenset()),
            ('cast介在均衡',
             [sloop2, ("decl", "x", ("cast", "cinp",
                                     ("lit", 128))), shp2],
             frozenset()),
            ('hcall既知ヘルパ介在均衡',
             [sloop2, ("exprpop", ("hcall", "signed_tdiv",
                                   [("lit", 8), ("lit", 2)])),
              shp2], frozenset()),
            ('if介在均衡',
             [sloop2, ("if", ("lit", 1),
                       [("decl", "x", ("lit", 1))],
                       [("decl", "x", ("lit", 2))]), shp2],
             frozenset()),
            ('while介在均衡',
             [sloop2, ("while", ("lit", 0),
                       [("decl", "x", ("lit", 1))]), shp2],
             frozenset()),
            ('ユーザー呼出介在で切断',
             [sloop2, ("decl", "x", ("call", "g",
                                     [("lit", 1)])), shp2],
             frozenset({'f'})),
            ('入れ子raw介在で切断',
             [sloop2, ("if", ("lit", 1), [bal_raw], []), shp2],
             frozenset({'f'})),
            ('shift介在で切断',
             [sloop2, ("shift", "Baseline", "ShiftY",
                       ("lit", 32)), shp2],
             frozenset({'f'})),
            ('dyn_shift介在で切断',
             [sloop2, ("dyn_shift", [0], 1, ("lit", 32)), shp2],
             frozenset({'f'})),
            ('return介在で切断',
             [sloop2, ("return", ("lit", 1)), shp2],
             frozenset({'f'})),
            ('未知文介在で切断',
             [sloop2, ("mystery", ("lit", 1)), shp2],
             frozenset({'f'})),
            ('hcall未知ヘルパで切断',
             [sloop2, ("exprpop", ("hcall", "nope",
                                   [("lit", 1)])), shp2],
             frozenset({'f'})),
            ('先頭raw入口未知維持', [shp1], frozenset({'f'}))]:
        fns = {'f': {'body': body},
               'g': {'body': [("return", ("lit", 1))]}}
        check(f"may_leak_fns: {name}",
              tsc.may_leak_fns(fns) == want
              and splan.may_leak_fns(fns) == want)

    # --- ODD/EVEN 定数解決 (raw 分類、tsc / storage_plan) ---
    RTG, RTHG, RTDG = bytes([0x18]), bytes([0x19]), bytes([0x3D])
    RUTG, RDTG, ROFF = bytes([0x7C]), bytes([0x7D]), bytes([0x7A])
    non_leak = {
        # RTG: 192 -> 3.0 odd=1, +1 = SLOOP 2
        'RTG_ODD': odd_raw(RTG, 192),
        # RTG: 128 -> 2.0 even, EVEN=1
        'RTG_EVEN': odd_raw(RTG, 128, opcode=0x57),
        # ROFF: 100 >> 6 = 1 odd (RTG なら 128 で even)
        'ROFF_ODD': odd_raw(ROFF, 100),
        # RTHG: 10 -> 32, >>6 = 0 even, EVEN=1
        'RTHG_EVEN': odd_raw(RTHG, 10, opcode=0x57),
        # RTDG: 50 -> 64 odd
        'RTDG_ODD': odd_raw(RTDG, 50),
        # RUTG: 10 -> 64 odd / RDTG: 10 -> 0 even
        'RUTG_ODD': odd_raw(RUTG, 10),
        'RDTG_EVEN': odd_raw(RDTG, 10, opcode=0x57),
        # 分岐両枝で同じモードへ合流
        'IF両枝RTG': (bytes([0xB0, 1, 0x58]) + RTG
                      + bytes([0x1B]) + RTG + bytes([0x59])
                      + odd_raw(b'', 192)),
        # setter 後段でモード上書き
        'ROFF後RTG': odd_raw(ROFF + RTG, 192),
    }
    leak = {
        'setter無し': odd_raw(b'', 192),
        'RTG同点32': odd_raw(RTG, 32),
        'RTHG同点64': odd_raw(RTHG, 64),
        'RTDG同点16': odd_raw(RTDG, 16),
        # SROUND 後はモード未知
        'SROUND後': odd_raw(bytes([0xB0, 0x40, 0x76]), 192),
        'S45ROUND後': odd_raw(bytes([0xB0, 0x40, 0x77]), 192),
        # 分岐合流でモード不一致 (RTG even / ROFF odd)
        'IF枝モード不一致': (bytes([0xB0, 1, 0x58]) + RTG
                             + bytes([0x1B]) + ROFF
                             + bytes([0x59])
                             + odd_raw(b'', 100)),
        # ROUND/NROUND は証明済みモード下でも未知
        # (RTG; PUSH 2; ROUND[0]; DELTAP1: 個数0なら均衡)
        'ROUND未知': bytes([0x18, 0xB0, 2, 0x68, 0x5D]),
        'NROUND未知': bytes([0x18, 0xB0, 2, 0x6C, 0x5D]),
        'ROUND黒未知': bytes([0x18, 0xB0, 2, 0x69, 0x5D]),
    }
    for name, raw in non_leak.items():
        check(f"非MayLeak: {name}",
              not tsc.raw_may_leak(raw)
              and not splan._raw_may_leak(raw))
    for name, raw in leak.items():
        check(f"MayLeak維持: {name}",
              tsc.raw_may_leak(raw)
              and splan._raw_may_leak(raw))
    # 畳み込み値そのもの (同点・モード未知は None)
    check("畳み込み: ODD値",
          tsc._fold_fixed(0x56, [192], 'RTG') == 1
          and tsc._fold_fixed(0x56, [100], 'RTG') == 0
          and tsc._fold_fixed(0x56, [100], 'ROFF') == 1
          and tsc._fold_fixed(0x57, [10], 'RTHG') == 1
          and tsc._fold_fixed(0x56, [32], 'RTG') is None
          and tsc._fold_fixed(0x56, [192], None) is None
          and splan._ml_fold_fixed(0x56, [192], 'RTG') == 1
          and fullpath.Compiler._asm_round_value('RTG', -100)
          == -128)

    # --- 生成バイト (変化形と不変形) ---
    for name, body, digest in [
            ('decl介在均衡',
             [sloop2, ("decl", "x", ("lit", 1)), shp2],
             'ba07fcd8285041f761ae95b3013d1c69acef6a3ffe962986'
             '81c64776b051b571'),
            # compiler45 追随: stackpeak が区間を持つように
            # なり、ODD 由来個数区間 [1,2] の SHP pop 区間を
            # 解決してピーク推定が下がったため、payload の
            # max_stack 合成値が下がった (実測 5)。raw バイト
            # 列自体と分類は不変で、期待緩和ではない。
            ('ODD均衡', [("raw", non_leak['RTG_ODD'])],
             '1f51b3e6dcb89f809eb0ded227b12cba75ff602165e6900'
             '1b3cd9dc0877e1c32'),
            # 以下は compiler30 ハッシュと一致 (分類不変)
            ('連続raw不変', [sloop2, shp2],
             '1d96be848ab3adde091d4c57ce9fa4016afa4b35a20dfaf'
             '27471d8fa0026b0cc'),
            ('CLEAR不変', [("raw", bytes([0x22]))],
             '466787481957df27ae4d1007dd6e57a4c00100f167380dd'
             'ef08f8d3ffe14fb50'),
            ('均衡PUSH/POP不変', [("raw", bytes([0xB0, 1, 0x21]))],
             '2428a9df59e722a4757bfc18f2d300a88f94b1c58b33ada'
             '41ad64549346ef948')]:
        try:
            payload = gen.generate_payload(
                FONT, mp.ModifyConfig(), prog(body)).payload
            got = hashlib.sha256(
                repr(payload).encode()).hexdigest()
            check(f"payload: {name}", got == digest,
                  f"({got[:12]}…)")
        except Exception as e:  # noqa: BLE001
            check(f"payload: {name}", False,
                  f"(例外 {type(e).__name__}: {e})")

    # --- ソース経路 asm: ODD/EVEN ---
    for name, asm, want in [
            ('RTG_ODD受理',
             'asm { RTG[]; PUSHW[0] 192; ODD[]; PUSHB[0] 1; '
             'ADD[]; SLOOP[]; PUSHB[1] 0, 1; SHP[1]; }', []),
            # compiler38 で期待変更: 入口 RTG が生成経路で
            # 証明できるため setter 無しでも均衡形を受理する。
            # 旧期待 TH115 は入口丸め未証明を固定していた。
            ('setter無しODD_入口RTG受理',
             'asm { PUSHW[0] 192; ODD[]; PUSHB[0] 1; ADD[]; '
             'SLOOP[]; PUSHB[1] 0, 1; SHP[1]; }', []),
            ('RTG同点ODD_TH115',
             'asm { RTG[]; PUSHB[0] 32; ODD[]; PUSHB[0] 1; '
             'ADD[]; SLOOP[]; PUSHB[1] 0, 1; SHP[1]; }',
             ['TH115']),
            ('BYTE_RTG_ODD受理',
             'asm { BYTE 0x18, 0xB8, 0, 192, 0x56, 0xB0, 1, '
             '0x60, 0x17, 0xB1, 0, 1, 0x33; }', []),
            ('ROUND_TH115維持',
             'asm { RTG[]; PUSHB[0] 2; ROUND[0]; DELTAP1[]; }',
             ['TH115'])]:
        check(f"ソースasm: {name}", glyph(asm) == want,
              f"({glyph(asm)})")

    # --- ソース経路 asm: 合流判定と else 入口 ---
    def wrap(inner):
        return f'unsafe(AllowStackGlitch) {{ asm {{ {inner} }} }}'
    for name, src, want in [
            ('ifelse両枝SLOOP2合流SHP2受理',
             f'glyph("A") {{ compute {{ var cnt: int = 1; '
             f'if (cnt == 1) {{ {wrap("PUSHB[0] 2; SLOOP[];")} }} '
             f'else {{ {wrap("PUSHB[0] 2; SLOOP[];")} }} }} '
             f'{wrap("PUSHB[1] 0, 1; SHP[1];")} {ALIGN} }}', []),
            ('ifelse両枝SLOOP2合流SHP1_TH115',
             f'glyph("A") {{ compute {{ var cnt: int = 1; '
             f'if (cnt == 1) {{ {wrap("PUSHB[0] 2; SLOOP[];")} }} '
             f'else {{ {wrap("PUSHB[0] 2; SLOOP[];")} }} }} '
             f'{wrap("PUSHB[0] 0; SHP[1];")} {ALIGN} }}',
             ['TH115']),
            ('ifelse枝不一致合流TH115',
             f'glyph("A") {{ compute {{ var cnt: int = 1; '
             f'if (cnt == 1) {{ {wrap("PUSHB[0] 2; SLOOP[];")} }} '
             f'else {{ {wrap("PUSHB[0] 0; SHP[1];")} }} }} '
             f'{wrap("PUSHB[1] 0, 1; SHP[1];")} {ALIGN} }}',
             ['TH115']),
            ('if無else不変合流SHP1受理',
             f'glyph("A") {{ compute {{ var cnt: int = 1; '
             f'if (cnt == 1) {{ {wrap("PUSHB[1] 3, 64; SHPIX[];")} '
             f'}} }} {wrap("PUSHB[0] 0; SHP[1];")} {ALIGN} }}', []),
            ('if無else変化合流TH115',
             f'glyph("A") {{ compute {{ var cnt: int = 1; '
             f'if (cnt == 1) {{ {wrap("PUSHB[0] 2; SLOOP[];")} }} '
             f'}} {wrap("PUSHB[0] 0; SHP[1];")} {ALIGN} }}',
             ['TH115']),
            ('else無asm_Shift合流受理',
             f'glyph("A") {{ compute {{ var cnt: int = 1; '
             f'if (cnt == 1) {{ {wrap("PUSHB[1] 3, 64; SHPIX[];")} '
             f'}} else {{ Baseline.ShiftY(0.5.px); }} }} '
             f'{wrap("PUSHB[0] 0; SHP[1];")} {ALIGN} }}', []),
            ('else無asm_Shift不一致TH115',
             f'glyph("A") {{ compute {{ var cnt: int = 1; '
             f'if (cnt == 1) {{ {wrap("PUSHB[0] 2; SLOOP[];")} }} '
             f'else {{ Baseline.ShiftY(0.5.px); }} }} '
             f'{wrap("PUSHB[0] 0; SHP[1];")} {ALIGN} }}',
             ['TH115']),
            ('then無asm_Shift_else_asm合流受理',
             f'glyph("A") {{ {wrap("PUSHB[0] 2; SLOOP[];")} '
             f'compute {{ var cnt: int = 1; '
             f'if (cnt == 1) {{ Baseline.ShiftY(0.5.px); }} '
             f'else {{ {wrap("PUSHB[1] 0, 1; SHP[1];")} }} }} '
             f'{wrap("PUSHB[0] 0; SHP[1];")} {ALIGN} }}', []),
            ('else入口汚染是正SHP2受理',
             f'glyph("A") {{ {wrap("PUSHB[0] 2; SLOOP[];")} '
             f'compute {{ var cnt: int = 1; '
             f'if (cnt == 1) {{ Baseline.ShiftY(0.5.px); '
             f'{wrap("PUSHB[0] 0; SHP[1];")} }} '
             f'else {{ {wrap("PUSHB[1] 0, 1; SHP[1];")} }} }} '
             f'{ALIGN} }}', []),
            ('else入口汚染是正SHP1_TH115',
             f'glyph("A") {{ {wrap("PUSHB[0] 2; SLOOP[];")} '
             f'compute {{ var cnt: int = 1; '
             f'if (cnt == 1) {{ Baseline.ShiftY(0.5.px); '
             f'{wrap("PUSHB[0] 0; SHP[1];")} }} '
             f'else {{ {wrap("PUSHB[0] 0; SHP[1];")} }} }} '
             f'{ALIGN} }}', ['TH115']),
            ('while不動点合流SHP1受理',
             f'glyph("A") {{ compute {{ var cnt: int = 1; '
             f'while (cnt < 3) {{ '
             f'{wrap("PUSHB[1] 0, 64; SHPIX[];")} '
             f'cnt = cnt + 1; }} }} '
             f'{wrap("PUSHB[0] 0; SHP[1];")} {ALIGN} }}', []),
            ('while非不動点合流TH115',
             f'glyph("A") {{ compute {{ var cnt: int = 1; '
             f'while (cnt < 3) {{ {wrap("PUSHB[0] 2; SLOOP[];")} '
             f'cnt = cnt + 1; }} }} '
             f'{wrap("PUSHB[1] 0, 1; SHP[1];")} {ALIGN} }}',
             ['TH115']),
            ('asm無し制御介在TH115維持',
             f'glyph("A") {{ {wrap("PUSHB[0] 2; SLOOP[];")} '
             f'compute {{ var cnt: int = 1; '
             f'if (cnt == 1) {{ Baseline.ShiftY(0.5.px); }} }} '
             f'{wrap("PUSHB[1] 0, 1; SHP[1];")} {ALIGN} }}',
             ['TH115'])]:
        check(f"合流: {name}", codes(src) == want,
              f"({codes(src)})")

    # ZP 合流: 両枝 SZP2=0 なら twilight 計上、片枝のみでも
    # ZP 未知として計上する (安全側)。
    for name, src in [
            ('ZP両枝0合流計上',
             f'glyph("A") {{ compute {{ var cnt: int = 1; '
             f'if (cnt == 1) {{ {wrap("PUSHB[0] 0; SZP2[];")} }} '
             f'else {{ {wrap("PUSHB[0] 0; SZP2[];")} }} }} '
             f'{wrap("PUSHB[0] 5; SHP[1];")} {ALIGN} }}'),
            ('ZP片枝0合流計上',
             f'glyph("A") {{ compute {{ var cnt: int = 1; '
             f'if (cnt == 1) {{ {wrap("PUSHB[0] 0; SZP2[];")} }} '
             f'else {{ {wrap("PUSHB[1] 3, 64; SHPIX[];")} }} }} '
             f'{wrap("PUSHB[0] 5; SHP[1];")} {ALIGN} }}')]:
        r = fullpath.compile_source(src)
        check(f"twilight: {name}",
              r.codes == [] and r.resource.get('twilight') == 6,
              f"({r.codes}, {r.resource.get('twilight')})")

    # --- 補助解析の畳み込み統一 ---
    check("stackpeak畳み込み",
          stackpeak._fold_binary(0x63, 2, 64) == 2
          and stackpeak._fold_binary(0x63, 12, 12) is None
          and stackpeak._fold_binary(0x62, 2, 64) == 2
          and stackpeak._fold_binary(0x62, 3, 128) is None
          and stackpeak._fold_unary(0x56, 192) is None
          and stackpeak._fold_unary(0x57, 192) is None)
    # WS[] スロット: 非 exact MUL 由来は未知、exact は確定。
    ws_nonexact = bytes([0xB1, 12, 12, 0x63,
                         0xB8, 0, 192, 0x56, 0x42])
    ws_exact = bytes([0xB1, 2, 64, 0x63,
                      0xB8, 0, 192, 0x56, 0x42])
    check("analyze_raw_accessスロット",
          splan.analyze_raw_access(ws_nonexact) == [('WS', None)]
          and splan.analyze_raw_access(ws_exact) == [('WS', 2)])
    # generate 型付き may-write: ODD 由来スロットは動的扱い、
    # 書込み値型 bool は証明できる。
    mw = gen._raw_may_write(ws_exact)
    check("generate_may_writeスロット",
          mw is not None and mw[0] == frozenset({'bool'})
          and mw[1] == frozenset({2}),
          f"({mw})")
    odd_slot = bytes([0xB8, 0, 192, 0x56,
                      0xB8, 0, 192, 0x56, 0x42])
    mw2 = gen._raw_may_write(odd_slot)
    check("generate_may_write_ODDスロット動的",
          mw2 is not None and mw2[1] == frozenset({None}),
          f"({mw2})")

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
