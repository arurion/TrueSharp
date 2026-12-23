#!/usr/bin/env python3
"""compiler32: K05 残FAIL縮小 (系統A)。

compiler31 残FAILのうち、誤拒否・安全側でない受理を生まず
縮小できる範囲を是正した。

- ブロック跨ぎ丸めモード追跡 (fullpath): asm 状態へ round
  成分を追加し、前ブロックで setter 証明できた平坦モード
  (RTG/RTHG/RTDG/RUTG/RDTG/ROFF) を次ブロック入口へ
  持ち越す。文脈入口モードは仮定しない (setter 無し第一
  ブロックの ODD は TH115 のまま)。Shift リセット列は
  SZPS/SLOOP のみで丸めモードを戻さないため、Shift 介在
  でも round は持ち越す。直接 asm 関数呼出は入口/出口
  RestoreDefaultGS が RTG を再発行するため round=RTG へ
  リセットする。SROUND/S45ROUND はモード未知へ戻す。
  SROUND の period/phase/threshold 追跡は残す。
- raw 文間丸めモード持ち越し (tsc / storage_plan 複写):
  証明済み出口 loop と同じ連鎖 (連続 raw・loop/丸め不変な
  介在スカラー文) で出口丸めモードも持ち越す。ユーザー
  呼出・幾何 shift 介在は連鎖を切る。
- asm ブロックを含まない制御構造を挟んだ合流・else-if
  連鎖の合流 (fullpath): ギャップ内トークンの条件付き
  遷移を両枝分評価して成分ごと合流する。if/else・
  else-if・else 無し skip 経路、入れ子、while/for
  (入口と本体出口の合流。各成分の遷移が「自身・定数・
  未知」のいずれかであるため、入口と1回通過で一致した
  成分は不動点)。while/for ヘッダ内の Shift・asm 関数
  呼出、when/stab/compose、return/break/continue を含む
  ギャップは未知のまま残す。
- 安全側でない食い違いの是正: 推移的 asm 関数呼出介在。
  従来は直接 asm 関数呼出だけを GS リセットとみなし、
  asm 関数を呼ぶ通常関数 g() 介在では証明済み loop=2 が
  保持されたことになり、実行時は g 経由の出口復元で
  loop=1 のため残留する SHP 2点形を受理し均衡な1点形を
  TH115 にしていた (実測)。asm 関数へ推移的に到達し得る
  関数の呼出は「リセットしたかもしれない」として入口
  状態とリセット状態を合流させる (条件付き呼出でも
  安全側)。両形とも TH115 になるのが正しい保守側である。

生成バイト: 分類が変わる形 (raw 跨ぎ ROFF+ODD 均衡関数を
二項右辺で呼ぶ形) では保護列が外れて payload が変わるのが
是正そのものである。分類不変形 (SROUND 跨ぎ・単独 ODD) は
compiler31 時点の payload ハッシュと一致する (実測)。
fullpath 側は診断・twilight 計上の変化のみで生成列は
変えない。

残FAIL (本テストでは固定しない): 入口 loop/入口丸め
モード依存、動的個数、非 exact MUL/DIV、SROUND 下・同点
ODD/EVEN、ROUND/NROUND、when/stab/compose 合流、
リセットを含む while/for ヘッダ、gap 内 break/return、
動的点番号 Zone 0 計上。tz_* と注釈なし素通りは現裁定
どおり FAIL 維持。失敗は FAIL 明示・非0終了。

compiler78 追記: else-if 全枝 asm 後 SHP2 形は、else-if
枝 asm の入口状態が未モデルで合流後 ZP が未知になり、
未知ゾーン・未知 RP の間接参照として TH109 となった
(本ファイルの該当固定1件を更新。loop=2 の合流証明と
SHP1 リーク形の TH115 は維持)。
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import generate as gen            # noqa: E402
import modify_proto as mp         # noqa: E402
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


def wrap(inner):
    return f'unsafe(AllowStackGlitch) {{ asm {{ {inner} }} }}'


S2 = wrap("PUSHB[0] 2; SLOOP[];")
SHP2 = wrap("PUSHB[1] 0, 1; SHP[1];")
SHP1 = wrap("PUSHB[0] 0; SHP[1];")
# ROFF 下 ODD(100)=1、+1 で SLOOP 2、SHP 2点が均衡。
ODD100 = wrap("PUSHB[0] 100; ODD[]; PUSHB[0] 1; ADD[]; "
              "SLOOP[]; PUSHB[1] 0, 1; SHP[1];")
# RTG 下 ODD(100)=0、+1 で SLOOP 1、SHP 1点が均衡。
ODD100_RTG = wrap("PUSHB[0] 100; ODD[]; PUSHB[0] 1; ADD[]; "
                  "SLOOP[]; PUSHB[0] 0; SHP[1];")
FB = 'unsafe(AllowStackGlitch) { asm { PUSHB[0] 0; SZPS[]; } }'
F = f'fpgm {{ fn f() -> int {{ {FB} return 1; }} }} '
G = (f'fpgm {{ fn f() -> int {{ {FB} return 1; }} '
     f'fn g() -> int {{ return f(); }} }} ')
H = (f'fpgm {{ fn f() -> int {{ {FB} return 1; }} '
     f'fn g() -> int {{ return f(); }} '
     f'fn h() -> int {{ return g(); }} }} ')


def main() -> int:
    # --- raw 文間丸めモード持ち越し (tsc / storage_plan) ---
    roff = ("raw", bytes([0x7A]))
    rtg = ("raw", bytes([0x18]))
    sround = ("raw", bytes([0xB0, 0x40, 0x76]))
    odd = ("raw", bytes([0xB0, 100, 0x56, 0xB0, 1, 0x60,
                         0x17, 0xB1, 0, 1, 0x33]))
    odd_rtg = ("raw", bytes([0xB0, 100, 0x56, 0xB0, 1, 0x60,
                             0x17, 0xB0, 0, 0x33]))
    # raw 内 IF 両枝 ROFF / ROFF+RTG 不一致
    if_roff = ("raw", bytes([0xB0, 1, 0x58, 0x7A, 0x1B,
                             0x7A, 0x59]))
    if_mix = ("raw", bytes([0xB0, 1, 0x58, 0x7A, 0x1B,
                            0x18, 0x59]))
    for name, body, want in [
            ('連続ROFF_ODD均衡', [roff, odd], frozenset()),
            ('decl介在ROFF_ODD均衡',
             [roff, ("decl", "x", ("lit", 1)), odd],
             frozenset()),
            ('if介在ROFF_ODD均衡',
             [roff, ("if", ("lit", 1),
                     [("decl", "x", ("lit", 1))],
                     [("decl", "x", ("lit", 2))]), odd],
             frozenset()),
            ('ROFF後RTG上書き_ODD_RTG均衡',
             [roff, rtg, odd_rtg], frozenset()),
            ('IF両枝ROFF_ODD均衡', [if_roff, odd], frozenset()),
            ('単独ODD_setter無し維持', [odd], frozenset({'f'})),
            ('SROUND跨ぎ未知維持',
             [roff, sround, odd], frozenset({'f'})),
            ('IF枝モード不一致維持',
             [if_mix, odd], frozenset({'f'})),
            ('ユーザー呼出介在で切断',
             [roff, ("decl", "x", ("call", "g",
                                   [("lit", 1)])), odd],
             frozenset({'f'})),
            ('shift介在で切断',
             [roff, ("shift", "Baseline", "ShiftY",
                     ("lit", 32)), odd], frozenset({'f'})),
            ('ROFF下RTG均衡形はリーク',
             [roff, odd_rtg], frozenset({'f'}))]:
        fns = {'f': {'body': body},
               'g': {'body': [("return", ("lit", 1))]}}
        check(f"may_leak_fns round: {name}",
              tsc.may_leak_fns(fns) == want
              and splan.may_leak_fns(fns) == want)

    # --- 生成バイト (変化形と不変形) ---
    for name, body, digest in [
            # 以下2件は compiler31 時点ハッシュから変化
            # (保護列が外れる是正そのもの)。
            # compiler45 追随: 4件とも stackpeak の区間追跡で
            # ODD 由来個数区間 [1,2] の SHP pop 区間を解決し
            # ピーク推定が下がったため payload の max_stack
            # 合成値が下がった (均衡形は実測 5、MayLeak 形は
            # 実測 3)。raw バイト列と分類は不変で、期待緩和
            # ではない。
            ('raw跨ぎROFF_ODD均衡', [roff, odd],
             'ca93a772b3b76155cd09e88beff63115ee6757252b6cdd7'
             '304943a2f98873c0d'),
            ('raw跨ぎROFF_decl_ODD均衡',
             [roff, ("decl", "x", ("lit", 1)), odd],
             '9e9900053ac7ed0f1949ffe38ed171cf7a204eacb9f6f96'
             'b7e0986b19c7b5878'),
            # 以下2件は分類不変 (max_stack 合成値のみ変化)。
            ('SROUND跨ぎ不変', [sround, odd],
             '57f40a0c3884332925e847985b7d99a9b0bb0acf50fb0b6'
             'bc1f18ae3bc421ab7'),
            ('単独ODD不変', [odd],
             '479909f9cddd34a9d8b554ea35eceaeeb2653cccb99891f'
             '89f00bcfc19a03407')]:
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

    # --- ソース経路 asm: ブロック跨ぎ丸めモード ---
    for name, src, want in [
            ('ROFF跨ぎODD均衡受理',
             f'glyph("A") {{ {wrap("ROFF[];")} {ODD100} '
             f'{ALIGN} }}', []),
            ('ROFF跨ぎRTG均衡形TH115',
             f'glyph("A") {{ {wrap("ROFF[];")} {ODD100_RTG} '
             f'{ALIGN} }}', ['TH115']),
            ('setter無し第一ブロックTH115維持',
             f'glyph("A") {{ {ODD100} {ALIGN} }}', ['TH115']),
            ('ROFF_Shift介在ODD均衡受理',
             f'glyph("A") {{ {wrap("ROFF[];")} '
             f'Baseline.ShiftY(0.5.px); {ODD100} {ALIGN} }}',
             []),
            ('ROFF_幾何介在ODD均衡受理',
             f'glyph("A") {{ {wrap("ROFF[];")} {ALIGN} '
             f'{ODD100} }}', []),
            ('ROFF_制御介在scalar受理',
             f'glyph("A") {{ {wrap("ROFF[];")} compute '
             f'{{ var cnt: int = 1; if (cnt == 1) '
             f'{{ cnt = 2; }} else {{ cnt = 3; }} }} '
             f'{ODD100} {ALIGN} }}', []),
            ('ROFF_制御介在両枝Shift受理',
             f'glyph("A") {{ {wrap("ROFF[];")} compute '
             f'{{ var cnt: int = 1; if (cnt == 1) '
             f'{{ Baseline.ShiftY(0.5.px); }} else '
             f'{{ Baseline.ShiftY(0.5.px); }} }} '
             f'{ODD100} {ALIGN} }}', []),
            ('round合流両枝ROFF受理',
             f'glyph("A") {{ compute {{ var cnt: int = 1; '
             f'if (cnt == 1) {{ {wrap("ROFF[];")} }} else '
             f'{{ {wrap("ROFF[];")} }} }} {ODD100} '
             f'{ALIGN} }}', []),
            ('round合流枝不一致TH115',
             f'glyph("A") {{ compute {{ var cnt: int = 1; '
             f'if (cnt == 1) {{ {wrap("ROFF[];")} }} else '
             f'{{ {wrap("RTG[];")} }} }} {ODD100} '
             f'{ALIGN} }}', ['TH115']),
            ('SROUND跨ぎTH115維持',
             f'glyph("A") {{ {wrap("ROFF[];")} '
             f'{wrap("PUSHB[0] 64; SROUND[];")} {ODD100} '
             f'{ALIGN} }}', ['TH115']),
            ('fn内round跨ぎ受理',
             'fpgm { fn f() -> int { '
             'unsafe(AllowStackGlitch) { asm { ROFF[]; } '
             'asm { PUSHB[0] 100; ODD[]; PUSHB[0] 1; ADD[]; '
             'SLOOP[]; PUSHB[1] 0, 1; SHP[1]; } } '
             'return 1; } } glyph("A") { ' + ALIGN + ' }', []),
            # compiler81/82: prep の SHP 点 (ZP2=0) と
            # RP1 (ZP0=0) は twilight。
            ('prep内round跨ぎ受理',
             'prep { unsafe(AllowStackGlitch) { '
             'asm { ROFF[]; } '
             'asm { PUSHB[0] 0; SZP2[]; PUSHB[0] 0; '
             'SZP0[]; PUSHB[0] 100; ODD[]; '
             'PUSHB[0] 1; ADD[]; '
             'SLOOP[]; PUSHB[1] 0, 1; SHP[1]; } } } '
             'glyph("A") { ' + ALIGN + ' }', []),
            # 直接 asm 呼出は RestoreDefaultGS で round=RTG。
            ('ROFF_直接asm呼出_RTG均衡受理',
             F + f'glyph("A") {{ {wrap("ROFF[];")} compute '
             f'{{ var y: int = f(); }} {ODD100_RTG} '
             f'{ALIGN} }}', []),
            ('ROFF_直接asm呼出_ROFF均衡形TH115',
             F + f'glyph("A") {{ {wrap("ROFF[];")} compute '
             f'{{ var y: int = f(); }} {ODD100} {ALIGN} }}',
             ['TH115'])]:
        check(f"round跨ぎ: {name}", codes(src) == want,
              f"({codes(src)})")

    # --- ソース経路 asm: asm無し制御介在・else-if合流 ---
    for name, src, want in [
            ('if介在scalar_SHP2受理',
             f'glyph("A") {{ {S2} compute {{ var cnt: int = 1; '
             f'if (cnt == 1) {{ cnt = 2; }} }} {SHP2} '
             f'{ALIGN} }}', []),
            ('if介在scalar_SHP1リークTH115',
             f'glyph("A") {{ {S2} compute {{ var cnt: int = 1; '
             f'if (cnt == 1) {{ cnt = 2; }} }} {SHP1} '
             f'{ALIGN} }}', ['TH115']),
            ('両枝Shift介在_SHP1受理',
             f'glyph("A") {{ {S2} compute {{ var cnt: int = 1; '
             f'if (cnt == 1) {{ Baseline.ShiftY(0.5.px); }} '
             f'else {{ Baseline.ShiftY(0.5.px); }} }} {SHP1} '
             f'{ALIGN} }}', []),
            ('片枝Shift介在_SHP1_TH115',
             f'glyph("A") {{ {S2} compute {{ var cnt: int = 1; '
             f'if (cnt == 1) {{ Baseline.ShiftY(0.5.px); }} }} '
             f'{SHP1} {ALIGN} }}', ['TH115']),
            ('片枝Shift介在_SHP2_TH115',
             f'glyph("A") {{ {S2} compute {{ var cnt: int = 1; '
             f'if (cnt == 1) {{ Baseline.ShiftY(0.5.px); }} }} '
             f'{SHP2} {ALIGN} }}', ['TH115']),
            ('while介在scalar_SHP2受理',
             f'glyph("A") {{ {S2} compute {{ var cnt: int = 1; '
             f'while (cnt < 3) {{ cnt = cnt + 1; }} }} {SHP2} '
             f'{ALIGN} }}', []),
            ('while介在Shift_SHP1_TH115維持',
             f'glyph("A") {{ {S2} compute {{ var cnt: int = 1; '
             f'while (cnt < 3) {{ Baseline.ShiftY(0.5.px); '
             f'cnt = cnt + 1; }} }} {SHP1} {ALIGN} }}',
             ['TH115']),
            ('for介在scalar_SHP2受理',
             f'glyph("A") {{ {S2} compute {{ var cnt: int = 0; '
             f'for (var i: int = 0; i < 3; i = i + 1) '
             f'{{ cnt = cnt + 1; }} }} {SHP2} {ALIGN} }}', []),
            ('入れ子if介在scalar_SHP2受理',
             f'glyph("A") {{ {S2} compute {{ var cnt: int = 1; '
             f'if (cnt == 1) {{ if (cnt == 2) {{ cnt = 3; }} '
             f'else {{ cnt = 4; }} }} else {{ cnt = 5; }} }} '
             f'{SHP2} {ALIGN} }}', []),
            ('elseif無asm全枝Shift_SHP1受理',
             f'glyph("A") {{ {S2} compute {{ var cnt: int = 1; '
             f'if (cnt == 1) {{ Baseline.ShiftY(0.5.px); }} '
             f'else if (cnt == 2) '
             f'{{ Baseline.ShiftY(0.5.px); }} else '
             f'{{ Baseline.ShiftY(0.5.px); }} }} {SHP1} '
             f'{ALIGN} }}', []),
            ('elseif無asm片枝scalar_SHP1_TH115',
             f'glyph("A") {{ {S2} compute {{ var cnt: int = 1; '
             f'if (cnt == 1) {{ Baseline.ShiftY(0.5.px); }} '
             f'else if (cnt == 2) {{ cnt = 3; }} else '
             f'{{ Baseline.ShiftY(0.5.px); }} }} {SHP1} '
             f'{ALIGN} }}', ['TH115']),
            ('両枝asm呼出介在_SHP1受理',
             F + f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 1; if (cnt == 1) '
             f'{{ cnt = f(); }} else {{ cnt = f(); }} }} '
             f'{SHP1} {ALIGN} }}', []),
            ('片枝asm呼出介在_SHP1_TH115',
             F + f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 1; if (cnt == 1) '
             f'{{ cnt = f(); }} else {{ cnt = 2; }} }} '
             f'{SHP1} {ALIGN} }}', ['TH115']),
            # compiler33: while cond は出口でも再評価され
            # asm 呼出が常時リセットするため受理化 (旧期待
            # TH115 はヘッダ未モデル化の保守側だった)。
            ('whileヘッダasm呼出受理',
             F + f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 1; while (f() == 1) '
             f'{{ cnt = cnt + 1; }} }} {SHP1} {ALIGN} }}',
             []),
            # compiler33: gap 内 break の脱出状態を合流する
            # ため scalar break では loop=2 が保たれ受理化
            # (旧期待 TH115 は break 未モデル化の保守側)。
            ('gap内break_scalar受理',
             f'glyph("A") {{ {S2} compute {{ var cnt: int = 1; '
             f'while (cnt < 3) {{ break; }} }} {SHP2} '
             f'{ALIGN} }}', []),
            # compiler78 追記更新 (compiler93): else-if 枝
            # asm の入口未モデルで合流後 ZP 未知・RP 未知の
            # ため TH109 だった形は、compiler93 の入口状態
            # 連鎖モデルで全腕を辿って合流するようになり
            # 受理になる (閉じた対象そのもの、期待緩和では
            # ない。SHP1 リーク・枝不一致の TH115 は維持)。
            ('elseif_asm全枝SLOOP2_SHP2_受理',
             f'glyph("A") {{ compute {{ var cnt: int = 1; '
             f'if (cnt == 1) {{ {S2} }} else if (cnt == 2) '
             f'{{ {S2} }} else {{ {S2} }} }} {SHP2} '
             f'{ALIGN} }}', []),
            ('elseif_asm全枝SLOOP2_SHP1リークTH115',
             f'glyph("A") {{ compute {{ var cnt: int = 1; '
             f'if (cnt == 1) {{ {S2} }} else if (cnt == 2) '
             f'{{ {S2} }} else {{ {S2} }} }} {SHP1} '
             f'{ALIGN} }}', ['TH115']),
            ('elseif_asm枝不一致_SHP2_TH115',
             f'glyph("A") {{ compute {{ var cnt: int = 1; '
             f'if (cnt == 1) {{ {S2} }} else if (cnt == 2) '
             f'{{ {SHP1} }} else {{ {S2} }} }} {SHP2} '
             f'{ALIGN} }}', ['TH115'])]:
        check(f"制御合流: {name}", codes(src) == want,
              f"({codes(src)})")

    # ZP 合流 (twilight): scalar 介在では SZP2=0 が持ち越し
    # 計上、両枝 Shift では ZP リセットで計上なし、片枝
    # Shift では ZP 未知として安全側計上。
    for name, src, want_twilight in [
            ('ZP0_制御介在scalar計上',
             f'glyph("A") {{ {wrap("PUSHB[0] 0; SZP2[];")} '
             f'compute {{ var cnt: int = 1; if (cnt == 1) '
             f'{{ cnt = 2; }} else {{ cnt = 3; }} }} '
             f'{wrap("PUSHB[0] 5; SHP[1];")} {ALIGN} }}', 6),
            ('ZP0_両枝Shift計上なし',
             f'glyph("A") {{ {wrap("PUSHB[0] 0; SZP2[];")} '
             f'compute {{ var cnt: int = 1; if (cnt == 1) '
             f'{{ Baseline.ShiftY(0.5.px); }} else '
             f'{{ Baseline.ShiftY(0.5.px); }} }} '
             f'{wrap("PUSHB[0] 5; SHP[1];")} {ALIGN} }}', 0),
            ('ZP0_片枝Shift安全側計上',
             f'glyph("A") {{ {wrap("PUSHB[0] 0; SZP2[];")} '
             f'compute {{ var cnt: int = 1; if (cnt == 1) '
             f'{{ Baseline.ShiftY(0.5.px); }} else '
             f'{{ cnt = 3; }} }} '
             f'{wrap("PUSHB[0] 5; SHP[1];")} {ALIGN} }}', 6)]:
        r = fullpath.compile_source(src)
        check(f"twilight: {name}",
              r.codes == []
              and r.resource.get('twilight') == want_twilight,
              f"({r.codes}, {r.resource.get('twilight')})")

    # --- 推移的 asm 関数呼出介在 (安全側是正) ---
    for name, src, want in [
            ('推移呼出_SHP2リーク形TH115',
             G + f'glyph("A") {{ {S2} compute '
             f'{{ var y: int = g(); }} {SHP2} {ALIGN} }}',
             ['TH115']),
            # compiler34: g は全経路で f を呼ぶため常時
            # リセットが証明でき、均衡形は受理化する。
            ('推移呼出_SHP1均衡形受理',
             G + f'glyph("A") {{ {S2} compute '
             f'{{ var y: int = g(); }} {SHP1} {ALIGN} }}',
             []),
            ('推移2段呼出_SHP2_TH115',
             H + f'glyph("A") {{ {S2} compute '
             f'{{ var y: int = h(); }} {SHP2} {ALIGN} }}',
             ['TH115']),
            ('直接呼出_SHP1受理維持',
             F + f'glyph("A") {{ {S2} compute '
             f'{{ var y: int = f(); }} {SHP1} {ALIGN} }}', []),
            # compiler34: 同上、丸めも RTG へ常時戻る。
            ('ROFF_推移呼出_RTG形受理',
             G + f'glyph("A") {{ {wrap("ROFF[];")} compute '
             f'{{ var y: int = g(); }} {ODD100_RTG} '
             f'{ALIGN} }}', []),
            ('ROFF_推移呼出_ROFF形TH115保守',
             G + f'glyph("A") {{ {wrap("ROFF[];")} compute '
             f'{{ var y: int = g(); }} {ODD100} {ALIGN} }}',
             ['TH115'])]:
        check(f"推移呼出: {name}", codes(src) == want,
              f"({codes(src)})")

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
