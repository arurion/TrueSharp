#!/usr/bin/env python3
"""compiler33: K05 残FAIL縮小 (系統A)。

compiler32 残FAILのうち、gap 内 break/continue/return の
合流と、リセットを含む while/for ヘッダのモデル化を
実装した。あわせて調査で見つけた安全側でない食い違い
3件を是正した。

- gap 合流: トークン列の出口を fallthrough / break /
  continue / return に分け、枝・ループごとに種類別に
  合流する。break 脱出状態はループ出口へ、continue は
  update 経由でヘッダへ、return は合流へ入らない。
- ヘッダ: while cond はヘッダ到達ごとと出口で再評価
  されるため、cond 内の常時リセット呼出は出口状態を
  固定する。for は init 1回・cond ヘッダ/出口・update
  は本体 fallthrough/continue 後だけ、と区別する
  (update のみのリセットは0回反復の入口状態と合流)。
- 是正1 (短絡): `cnt == 1 && f() == 1` の右辺 asm 呼出は
  短絡で非評価があり得るのに、従来の線形走査は常時
  リセットとみなし、証明済み loop=2 の下で残留する
  SHP 1点形を受理し均衡な2点形を TH115 にしていた
  (実測)。短絡右辺のリセットは実行前状態と合流させる。
- 是正2 (for update 入口): 本体内 asm ブロックの入口
  状態に for ヘッダ全体を線形走査していたため、update
  の asm 呼出が初回本体前に実行されたことになり、
  loop=2 の下の SHP 1点形を受理していた (実測)。入口は
  init+cond のみを跨ぐ。
- 是正3 (反復不変性): ループ本体内ブロックの固定点
  判定がブロック自身の出口と入口の一致だけだったため、
  ブロック後の Shift・asm 呼出・別 asm ブロック・for
  update が反復間で状態を変える形 (CONS2 の後に Shift)
  を受理していた (実測)。残りの反復 (suffix・update・
  cond・prefix) を合成した次反復入口と合流させ、安定
  するまで再解析する。

生成バイト: fullpath 側は診断・twilight 計上の変化のみ
で、分類不変形の font_bytes ハッシュは compiler32
時点と一致する (実測・固定)。分類変化形は受理化で
生成が通り、是正形は TH115 化で生成が止まるのが是正
そのものである。tsc / storage_plan は触れていない。

残FAIL (本テストでは固定しない): 入口 loop/入口丸め
依存、ユーザー呼出介在 (推移呼出の常時リセット未証明
含む)、動的個数、非 exact MUL/DIV、SROUND 下/同点
ODD・EVEN、ROUND/NROUND、when/stab/compose 合流、
入れ子ループ内 asm の反復不変性 (未知化の保守側)、
動的点番号 Zone 0 計上。tz_* と注釈なし素通りは現裁定
どおり FAIL 維持。失敗は FAIL 明示・非0終了。
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import fullpath  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
ALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid();')


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def codes(src):
    return fullpath.compile_source(src).codes


def wrap(inner):
    return f'unsafe(AllowStackGlitch) {{ asm {{ {inner} }} }}'


S2 = wrap("PUSHB[0] 2; SLOOP[];")
SHP2 = wrap("PUSHB[1] 0, 1; SHP[1];")
SHP1 = wrap("PUSHB[0] 0; SHP[1];")
# 入口 loop=2 を消費して loop=2 へ戻す均衡形。
CONS2 = wrap("PUSHB[1] 0, 1; SHP[1]; PUSHB[0] 2; SLOOP[];")
ODD100 = wrap("PUSHB[0] 100; ODD[]; PUSHB[0] 1; ADD[]; "
              "SLOOP[]; PUSHB[1] 0, 1; SHP[1];")
ODD100_RTG = wrap("PUSHB[0] 100; ODD[]; PUSHB[0] 1; ADD[]; "
                  "SLOOP[]; PUSHB[0] 0; SHP[1];")
FB = 'unsafe(AllowStackGlitch) { asm { PUSHB[0] 0; SZPS[]; } }'
F = f'fpgm {{ fn f() -> int {{ {FB} return 1; }} }} '
FH = (f'fpgm {{ fn f() -> int {{ {FB} return 1; }} '
      f'fn h(a: bool, b: int) -> int {{ return b; }} }} ')
G = (f'fpgm {{ fn f() -> int {{ {FB} return 1; }} '
     f'fn g() -> int {{ return f(); }} }} ')


def main() -> int:
    # --- gap 内 break / continue / return の合流 ---
    for name, src, want in [
            ('break_scalar_SHP2受理',
             f'glyph("A") {{ {S2} compute {{ var cnt: int = 1; '
             f'while (cnt < 3) {{ break; }} }} {SHP2} '
             f'{ALIGN} }}', []),
            ('break_scalar_SHP1リークTH115',
             f'glyph("A") {{ {S2} compute {{ var cnt: int = 1; '
             f'while (cnt < 3) {{ break; }} }} {SHP1} '
             f'{ALIGN} }}', ['TH115']),
            ('continue_scalar_SHP2受理',
             f'glyph("A") {{ {S2} compute {{ var cnt: int = 1; '
             f'while (cnt < 3) {{ cnt = cnt + 1; '
             f'if (cnt == 2) {{ continue; }} }} }} {SHP2} '
             f'{ALIGN} }}', []),
            ('break_Shift両形TH115',
             f'glyph("A") {{ {S2} compute {{ var cnt: int = 1; '
             f'while (cnt < 3) {{ Baseline.ShiftY(0.5.px); '
             f'break; }} }} {SHP1} {ALIGN} }}', ['TH115']),
            ('return_if_fn_SHP2受理',
             'fpgm { fn g(c: int) -> int { ' + S2 +
             ' if (c == 1) { return 2; } ' + SHP2 +
             ' return 1; } } glyph("A") { ' + ALIGN + ' }', []),
            ('return_if_fn_SHP1リークTH115',
             'fpgm { fn g(c: int) -> int { ' + S2 +
             ' if (c == 1) { return 2; } ' + SHP1 +
             ' return 1; } } glyph("A") { ' + ALIGN + ' }',
             ['TH115']),
            ('return枝合流_SHP2受理',
             'fpgm { fn g(c: int) -> int { ' + S2 +
             ' if (c == 1) { return 2; } else '
             '{ var x: int = 3; } ' + SHP2 +
             ' return 1; } } glyph("A") { ' + ALIGN + ' }', []),
            # then 枝は SLOOP 2 のまま return するため合流に
            # 入らず、else 枝の loop=1 で SHP 1点が均衡。
            ('then_asm_return_else合流_SHP1受理',
             'fpgm { fn g(c: int) -> int { if (c == 1) { ' +
             S2 + ' return 2; } else { var x: int = 3; } ' +
             SHP1 + ' return 1; } } glyph("A") { ' + ALIGN +
             ' }', []),
            ('break_if_prefix_CONS2受理',
             f'glyph("A") {{ {S2} compute {{ var cnt: int = 1; '
             f'while (cnt < 3) {{ if (cnt == 2) {{ break; }} '
             f'{CONS2} cnt = cnt + 1; }} }} {ALIGN} }}', []),
            # prefix の continue 経路は Shift 後 loop=1 で次
            # 反復へ入るため CONS2 の入口 loop=2 は不変でない。
            ('prefix_continue_Shift_CONS2_TH115',
             f'glyph("A") {{ {S2} compute {{ var cnt: int = 1; '
             f'while (cnt < 3) {{ if (cnt == 2) '
             f'{{ Baseline.ShiftY(0.5.px); continue; }} '
             f'{CONS2} cnt = cnt + 1; }} }} {ALIGN} }}',
             ['TH115'])]:
        check(f"gap合流: {name}", codes(src) == want,
              f"({codes(src)})")

    # --- while/for ヘッダのリセットモデル ---
    for name, src, want in [
            ('while_cond_asm_SHP1受理',
             F + f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 1; while (f() == 1) '
             f'{{ cnt = cnt + 1; }} }} {SHP1} {ALIGN} }}', []),
            ('while_cond_asm_SHP2リークTH115',
             F + f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 1; while (f() == 1) '
             f'{{ cnt = cnt + 1; }} }} {SHP2} {ALIGN} }}',
             ['TH115']),
            ('while_cond_and左辺asm_SHP1受理',
             F + f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 1; while (f() == 1 && '
             f'cnt < 3) {{ cnt = cnt + 1; }} }} {SHP1} '
             f'{ALIGN} }}', []),
            ('while_cond_and右辺asm両形TH115',
             F + f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 1; while (cnt < 3 && '
             f'f() == 1) {{ cnt = cnt + 1; }} }} {SHP1} '
             f'{ALIGN} }}', ['TH115']),
            ('for_init_asm_SHP1受理',
             F + f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 0; for (cnt = f(); cnt < 3; '
             f'cnt = cnt + 1) {{ cnt = cnt + 1; }} }} {SHP1} '
             f'{ALIGN} }}', []),
            ('for_decl_init_asm_SHP1受理',
             F + f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 0; for (var i: int = f(); '
             f'i < 3; i = i + 1) {{ cnt = cnt + 1; }} }} '
             f'{SHP1} {ALIGN} }}', []),
            ('for_cond_asm_SHP1受理',
             F + f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 0; for (cnt = 0; f() == 1; '
             f'cnt = cnt + 1) {{ cnt = cnt + 1; }} }} {SHP1} '
             f'{ALIGN} }}', []),
            # update のみのリセットは0回反復 (loop=2) と
            # 合流するため両形とも保守側。
            ('for_update_asm_SHP1_TH115',
             F + f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 0; for (cnt = 0; cnt < 3; '
             f'cnt = f()) {{ cnt = cnt + 1; }} }} {SHP1} '
             f'{ALIGN} }}', ['TH115']),
            ('for_update_asm_SHP2_TH115',
             F + f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 0; for (cnt = 0; cnt < 3; '
             f'cnt = f()) {{ cnt = cnt + 1; }} }} {SHP2} '
             f'{ALIGN} }}', ['TH115']),
            ('for空cond_break_SHP1受理',
             F + f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 0; for (cnt = f(); ; '
             f'cnt = cnt + 1) {{ if (cnt == 2) {{ break; }} '
             f'cnt = cnt + 1; }} }} {SHP1} {ALIGN} }}', []),
            # compiler34: g は全経路で f を呼ぶため常時
            # リセットが証明でき、条件出口で固定される。
            ('while_cond_推移常時呼出_SHP1受理',
             G + f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 1; while (g() == 1) '
             f'{{ cnt = cnt + 1; }} }} {SHP1} {ALIGN} }}',
             []),
            ('for_update_may呼出_SHP2_TH115保守',
             G + f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 0; for (cnt = 0; cnt < 3; '
             f'cnt = g()) {{ cnt = cnt + 1; }} }} {SHP2} '
             f'{ALIGN} }}', ['TH115']),
            # asm 本体を含むループの出口: cond 再評価が
            # 本体の SLOOP 2 を上書きしてリセットする。
            ('asm本体while_cond_asm出口_SHP1受理',
             F + f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 1; while (f() == 1) '
             f'{{ {S2} cnt = cnt + 1; }} }} {SHP1} '
             f'{ALIGN} }}', []),
            ('asm本体break_scalar出口_SHP2受理',
             f'glyph("A") {{ {S2} compute {{ var cnt: int = 1; '
             f'while (cnt < 3) {{ {CONS2} if (cnt == 2) '
             f'{{ break; }} cnt = cnt + 1; }} }} {SHP2} '
             f'{ALIGN} }}', []),
            ('asm本体break_Shift出口両形TH115',
             f'glyph("A") {{ {S2} compute {{ var cnt: int = 1; '
             f'while (cnt < 3) {{ {CONS2} if (cnt == 2) '
             f'{{ Baseline.ShiftY(0.5.px); break; }} '
             f'cnt = cnt + 1; }} }} {SHP2} {ALIGN} }}',
             ['TH115']),
            ('asm本体continue_Shift出口_SHP2_TH115',
             f'glyph("A") {{ {S2} compute {{ var cnt: int = 1; '
             f'while (cnt < 3) {{ {CONS2} if (cnt == 2) '
             f'{{ Baseline.ShiftY(0.5.px); continue; }} '
             f'cnt = cnt + 1; }} }} {SHP2} {ALIGN} }}',
             ['TH115']),
            # cond の常時リセットは丸めモードも RTG へ戻す。
            ('ROFF_while_cond_asm_ODD_RTG受理',
             F + f'glyph("A") {{ {wrap("ROFF[];")} compute '
             f'{{ var cnt: int = 1; while (f() == 1) '
             f'{{ cnt = cnt + 1; }} }} {ODD100_RTG} '
             f'{ALIGN} }}', []),
            ('ROFF_while_cond_asm_ODD_ROFF形TH115',
             F + f'glyph("A") {{ {wrap("ROFF[];")} compute '
             f'{{ var cnt: int = 1; while (f() == 1) '
             f'{{ cnt = cnt + 1; }} }} {ODD100} {ALIGN} }}',
             ['TH115'])]:
        check(f"ヘッダ: {name}", codes(src) == want,
              f"({codes(src)})")

    # --- 短絡右辺リセットの是正 ---
    for name, src, want in [
            ('decl_and右辺asm_SHP1_TH115是正',
             F + f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 1; var y: bool = cnt == 1 '
             f'&& f() == 1; }} {SHP1} {ALIGN} }}', ['TH115']),
            ('decl_and右辺asm_SHP2_TH115保守',
             F + f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 1; var y: bool = cnt == 1 '
             f'&& f() == 1; }} {SHP2} {ALIGN} }}', ['TH115']),
            ('decl_or右辺asm_SHP1_TH115是正',
             F + f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 1; var y: bool = cnt == 1 '
             f'|| f() == 1; }} {SHP1} {ALIGN} }}', ['TH115']),
            ('decl_and左辺asm_SHP1受理',
             F + f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 1; var y: bool = f() == 1 '
             f'&& cnt == 1; }} {SHP1} {ALIGN} }}', []),
            ('decl_and左辺asm_SHP2リークTH115',
             F + f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 1; var y: bool = f() == 1 '
             f'&& cnt == 1; }} {SHP2} {ALIGN} }}', ['TH115']),
            ('if_cond_and右辺asm_SHP1_TH115是正',
             F + f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 1; if (cnt == 1 && '
             f'f() == 1) {{ cnt = 2; }} else {{ cnt = 3; }} '
             f'}} {SHP1} {ALIGN} }}', ['TH115']),
            # 第2引数は短絡の外なので常時評価される。
            ('引数comma後asm_SHP1受理',
             FH + f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 1; var y: int = '
             f'h(cnt == 1 && f() == 1, f()); }} {SHP1} '
             f'{ALIGN} }}', [])]:
        check(f"短絡: {name}", codes(src) == want,
              f"({codes(src)})")

    # --- for update 入口・反復不変性の是正 ---
    for name, src, want in [
            ('本体for_update_asm_SHP1_TH115是正',
             F + f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 0; for (cnt = 0; cnt < 3; '
             f'cnt = f()) {{ {SHP1} cnt = cnt + 1; }} }} '
             f'{ALIGN} }}', ['TH115']),
            ('本体for_update_asm_SHP2_TH115保守',
             F + f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 0; for (cnt = 0; cnt < 3; '
             f'cnt = f()) {{ {SHP2} cnt = cnt + 1; }} }} '
             f'{ALIGN} }}', ['TH115']),
            ('本体while_cond_asm_SHP1受理維持',
             F + f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 1; while (f() == 1) '
             f'{{ {SHP1} cnt = cnt + 1; }} }} {ALIGN} }}', []),
            ('本体for_init_asm_SHP1受理維持',
             F + f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 0; for (cnt = f(); cnt < 3; '
             f'cnt = cnt + 1) {{ {SHP1} cnt = cnt + 1; }} }} '
             f'{ALIGN} }}', []),
            ('本体Shift後CONS2_TH115是正',
             f'glyph("A") {{ {S2} compute {{ var cnt: int = 1; '
             f'while (cnt < 3) {{ {CONS2} '
             f'Baseline.ShiftY(0.5.px); cnt = cnt + 1; }} }} '
             f'{ALIGN} }}', ['TH115']),
            ('本体asm呼出後CONS2_TH115是正',
             F + f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 1; while (cnt < 3) '
             f'{{ {CONS2} cnt = f(); }} }} {ALIGN} }}',
             ['TH115']),
            ('本体別asm後CONS2_TH115是正',
             f'glyph("A") {{ {S2} compute {{ var cnt: int = 1; '
             f'while (cnt < 3) {{ {CONS2} '
             f'{wrap("PUSHB[0] 1; SLOOP[];")} '
             f'cnt = cnt + 1; }} }} {ALIGN} }}', ['TH115']),
            ('本体for_update_CONS2_TH115是正',
             F + f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 0; for (cnt = 0; cnt < 3; '
             f'cnt = f()) {{ {CONS2} cnt = cnt + 1; }} }} '
             f'{ALIGN} }}', ['TH115']),
            # Shift が毎反復ブロック前にリセットする形は
            # 入口 loop=1 が不変で受理 (出口 loop=2 でも可)。
            ('本体Shift前SHP1_SLOOP2受理',
             f'glyph("A") {{ {S2} compute {{ var cnt: int = 1; '
             f'while (cnt < 3) {{ Baseline.ShiftY(0.5.px); '
             f'{wrap("PUSHB[0] 0; SHP[1]; PUSHB[0] 2; SLOOP[];")} '
             f'cnt = cnt + 1; }} }} {ALIGN} }}', []),
            ('本体scalar_CONS2受理維持',
             f'glyph("A") {{ {S2} compute {{ var cnt: int = 1; '
             f'while (cnt < 3) {{ {CONS2} cnt = cnt + 1; }} }} '
             f'{ALIGN} }}', []),
            ('本体if内CONS2受理',
             f'glyph("A") {{ {S2} compute {{ var cnt: int = 1; '
             f'while (cnt < 3) {{ if (cnt == 2) {{ {CONS2} }} '
             f'cnt = cnt + 1; }} }} {ALIGN} }}', []),
            ('本体else内CONS2受理',
             f'glyph("A") {{ {S2} compute {{ var cnt: int = 1; '
             f'while (cnt < 3) {{ if (cnt == 2) {{ cnt = 5; }} '
             f'else {{ {CONS2} }} cnt = cnt + 1; }} }} '
             f'{ALIGN} }}', []),
            ('本体2ブロックSHP1受理維持',
             f'glyph("A") {{ compute {{ var cnt: int = 1; '
             f'while (cnt < 3) {{ {SHP1} {SHP1} '
             f'cnt = cnt + 1; }} }} {ALIGN} }}', []),
            # compiler35 追随: 入れ子ループ内 asm の反復
            # 不変性が証明できるようになったため、入口
            # loop=2 を消費して loop=2 へ戻す均衡形は
            # 受理化する (従来は未知化で TH115)。
            ('入れ子ループCONS2受理',
             f'glyph("A") {{ {S2} compute {{ var cnt: int = 1; '
             f'while (cnt < 3) {{ while (cnt < 2) {{ {CONS2} '
             f'cnt = cnt + 1; }} cnt = cnt + 1; }} }} '
             f'{ALIGN} }}', [])]:
        check(f"不変性: {name}", codes(src) == want,
              f"({codes(src)})")

    # ZP 不変性: Shift 後では ZP2=0 が次反復へ保たれない
    # ため未知として安全側計上する (計上自体は維持)。
    r = fullpath.compile_source(
        f'glyph("A") {{ {wrap("PUSHB[0] 0; SZP2[];")} compute '
        f'{{ var cnt: int = 1; while (cnt < 3) '
        f'{{ {wrap("PUSHB[0] 5; SHP[1];")} '
        f'Baseline.ShiftY(0.5.px); cnt = cnt + 1; }} }} '
        f'{ALIGN} }}')
    check("twilight: ZP0ループShift後安全側計上",
          r.codes == [] and r.resource.get('twilight') == 6,
          f"({r.codes}, {r.resource.get('twilight')})")

    # --- 生成バイト (変化形と不変形) ---
    for name, src, want_codes, digest in [
            # 以下2件は compiler32 時点 TH115 (生成なし)
            # から受理化し生成が通る是正そのもの。
            ('break_scalar_SHP2',
             f'glyph("A") {{ {S2} compute {{ var cnt: int = 1; '
             f'while (cnt < 3) {{ break; }} }} {SHP2} '
             f'{ALIGN} }}', [],
             '7c87cd959c7e8a98'),
            ('while_cond_asm_SHP1',
             F + f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 1; while (f() == 1) '
             f'{{ cnt = cnt + 1; }} }} {SHP1} {ALIGN} }}', [],
             '06a41a9d2c193f0d'),
            # 以下2件は compiler32 時点受理から TH115 化し
            # 生成が止まる是正そのもの (font_bytes 空)。
            ('短絡右辺asm_SHP1',
             F + f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 1; var y: bool = cnt == 1 '
             f'&& f() == 1; }} {SHP1} {ALIGN} }}', ['TH115'],
             'e3b0c44298fc1c14'),
            ('本体for_update_asm_SHP1',
             F + f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 0; for (cnt = 0; cnt < 3; '
             f'cnt = f()) {{ {SHP1} cnt = cnt + 1; }} }} '
             f'{ALIGN} }}', ['TH115'],
             'e3b0c44298fc1c14'),
            # 以下2件は分類不変で compiler32 時点ハッシュと
            # 一致する。
            ('scalar_while_SHP2不変',
             f'glyph("A") {{ {S2} compute {{ var cnt: int = 1; '
             f'while (cnt < 3) {{ cnt = cnt + 1; }} }} {SHP2} '
             f'{ALIGN} }}', [],
             '4b6b7f6d0ce8ebb2'),
            ('単独SHP1不変',
             f'glyph("A") {{ {SHP1} {ALIGN} }}', [],
             'a3b67c187929913b')]:
        r = fullpath.compile_source(src)
        got = hashlib.sha256(r.font_bytes or b'').hexdigest()
        check(f"font_bytes: {name}",
              r.codes == want_codes
              and got.startswith(digest),
              f"({r.codes}, {got[:12]}…)")

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
