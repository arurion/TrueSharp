#!/usr/bin/env python3
"""compiler34: K05 残FAIL縮小 (系統A)。

compiler33 残FAILのうち、ユーザー呼出介在・推移呼出の
常時リセット証明を実装した。

- 従来は直接 asm 関数だけが常時 GS リセットで、推移的に
  asm 関数へ到達し得る関数は全て「リセットしたかも
  しれない」(may) として入口状態とリセット状態を合流
  させていたため、`g() { return f(); }` のように全経路で
  直接 asm 関数 f を呼ぶ形でも、証明済み loop=2 の下で
  均衡な SHP 1点形・RTG 形 ODD を TH115 にしていた。
- 本弾は may 関数の本体を出口種類別ギャップモデルで
  未知・代替 (loop=2/ZP=0/ROFF)・リセットの3入口状態
  から評価し、成分 (loop/ZP0-2/丸め) ごとに「全戻り経路
  で定数」「全戻り経路で入口保持 (恒等)」「may 合流」の
  いずれかを証明する。証明できない成分 (when/stab/
  compose・解析不能構造・条件付き呼出・短絡右辺・
  ループ本体/update のみの呼出等) は従来の may 合流の
  まま残し、呼出側状態を従来より広げも狭めもしない。
  したがって条件付き推移呼出では呼出側 loop=1 の受理
  ガード形がそのまま通り (誤拒否を増やさない)、
  loop=2 下の両形 TH115・短絡右辺の TH115 も維持される。
- 証明は推移的に閉じる (h -> g -> f の2段、引数内呼出、
  while 条件・ループ本体 prefix の呼出にも適用)。
  return 後の到達不能な asm 呼出だけを持つ関数は恒等と
  証明され、証明済み loop=2 が保持される。

生成バイト: fullpath 側は診断・twilight 計上の変化のみ
で生成列は変えない。分類変化形 (TH115 から受理化) は
生成が通るのが是正そのもので、分類不変形 (条件付き
推移呼出の受理ガード・純粋関数・scalar while・
twilight 計上のみ 6->0 へ精緻化する形) は compiler33
時点の font_bytes ハッシュと一致する (実測・固定)。
tsc / storage_plan は触れていない。

残FAIL (本テストでは固定しない): 入口 loop/入口丸め
依存 (第一ブロック前の呼出による RTG 証明含む)、
動的個数、非 exact MUL/DIV、SROUND 下/同点 ODD・EVEN、
ROUND/NROUND、when/stab/compose 合流、入れ子ループ内
asm の反復不変性、動的点番号 Zone 0 計上、証明不能な
推移呼出 (再帰経由の常時リセット等)。tz_* と注釈なし
素通りは現裁定どおり FAIL 維持。失敗は FAIL 明示・
非0終了。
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
ODD100 = wrap("PUSHB[0] 100; ODD[]; PUSHB[0] 1; ADD[]; "
              "SLOOP[]; PUSHB[1] 0, 1; SHP[1];")
ODD100_RTG = wrap("PUSHB[0] 100; ODD[]; PUSHB[0] 1; ADD[]; "
                  "SLOOP[]; PUSHB[0] 0; SHP[1];")
FB = 'unsafe(AllowStackGlitch) { asm { PUSHB[0] 0; SZPS[]; } }'
F = f'fn f() -> int {{ {FB} return 1; }} '


def gfn(body, decl='fn g() -> int'):
    return f'fpgm {{ {F} {decl} {{ {body} }} }} '


def glyph(mid, pre=S2, post=SHP1):
    return (f'glyph("A") {{ {pre} compute {{ {mid} }} '
            f'{post} {ALIGN} }}')


# 全経路で f を呼ぶ g (常時リセット証明対象) と、
# 条件付きでしか呼ばない g (may 維持対象)。
G_ALWAYS = gfn('return f();')
G_COND = gfn('if (c == 1) { return f(); } return 2;',
             'fn g(c: int) -> int')


def main() -> int:
    # --- 常時リセット証明: 受理化とリーク形 TH115 ---
    for name, src, want in [
            ('g常時_SHP1受理',
             G_ALWAYS + glyph('var y: int = g();'), []),
            ('g常時_SHP2リークTH115',
             G_ALWAYS + glyph('var y: int = g();',
                              post=SHP2), ['TH115']),
            ('g両枝return_f_SHP1受理',
             gfn('if (c == 1) { return f(); } '
                 'else { return f(); }',
                 'fn g(c: int) -> int')
             + glyph('var y: int = g(1);'), []),
            ('g_elseif全枝f_SHP1受理',
             gfn('if (c == 1) { return f(); } '
                 'else if (c == 2) { return f(); } '
                 'else { return f(); }',
                 'fn g(c: int) -> int')
             + glyph('var y: int = g(1);'), []),
            ('g_for_init_f_SHP1受理',
             gfn('var c: int = 0; for (c = f(); c < 3; '
                 'c = c + 1) { c = c + 1; } return c;')
             + glyph('var y: int = g();'), []),
            ('g_while条件f_break_SHP1受理',
             gfn('var c: int = 1; while (f() == 1) '
                 '{ if (c == 2) { break; } c = c + 1; } '
                 'return c;')
             + glyph('var y: int = g();'), []),
            ('g_and左辺f_SHP1受理',
             gfn('return f() == 1 && c == 1;',
                 'fn g(c: int) -> bool')
             + glyph('var y: bool = g(1);'), []),
            ('g_void_f_SHP1受理',
             f'fpgm {{ {F} fn g() {{ var y: int = f(); }} }} '
             + glyph('g();'), []),
            ('h引数内g_SHP1受理',
             f'fpgm {{ {F} fn g() -> int {{ return f(); }} '
             f'fn h(a: int) -> int {{ return a; }} }} '
             + glyph('var y: int = h(g());'), []),
            ('推移2段h_SHP1受理',
             f'fpgm {{ {F} fn g() -> int {{ return f(); }} '
             f'fn h() -> int {{ return g(); }} }} '
             + glyph('var y: int = h();'), []),
            ('推移2段h_SHP2リークTH115',
             f'fpgm {{ {F} fn g() -> int {{ return f(); }} '
             f'fn h() -> int {{ return g(); }} }} '
             + glyph('var y: int = h();', post=SHP2),
             ['TH115']),
            ('逆順定義推移2段_SHP1受理',
             f'fpgm {{ fn h() -> int {{ return g(); }} '
             f'fn g() -> int {{ return f(); }} {F} }} '
             + glyph('var y: int = h();'), []),
            # 常時呼出の後の条件付き呼出は、保持でも
            # リセットでもリセット状態のままである。
            ('常時呼出後条件付き呼出_SHP1受理',
             f'fpgm {{ {F} fn q(c: int) -> int '
             f'{{ if (c == 1) {{ return f(); }} return 2; }} '
             f'fn g() -> int {{ var a: int = f(); '
             f'var b: int = q(1); return b; }} }} '
             + glyph('var y: int = g();'), []),
            ('while条件g_SHP1受理',
             G_ALWAYS + f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 1; while (g() == 1) '
             f'{{ cnt = cnt + 1; }} }} {SHP1} {ALIGN} }}',
             []),
            ('while条件g_SHP2リークTH115',
             G_ALWAYS + f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 1; while (g() == 1) '
             f'{{ cnt = cnt + 1; }} }} {SHP2} {ALIGN} }}',
             ['TH115']),
            # 毎反復 g が入口 loop=1 へ戻すため、出口
            # loop=2 のブロックでも反復不変性が立つ。
            ('ループprefix_g_SHP1_SLOOP2受理',
             G_ALWAYS + f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 1; while (cnt < 3) '
             f'{{ var y: int = g(); '
             f'{wrap("PUSHB[0] 0; SHP[1]; PUSHB[0] 2; SLOOP[];")} '
             f'cnt = cnt + 1; }} }} {ALIGN} }}', []),
            ('ROFF_g常時_ODD_RTG形受理',
             G_ALWAYS + glyph('var y: int = g();',
                              pre=wrap("ROFF[];"),
                              post=ODD100_RTG), []),
            ('ROFF_g常時_ODD_ROFF形TH115',
             G_ALWAYS + glyph('var y: int = g();',
                              pre=wrap("ROFF[];"),
                              post=ODD100), ['TH115'])]:
        check(f"常時証明: {name}", codes(src) == want,
              f"({codes(src)})")

    # --- may 維持: 安全側と受理ガード (誤拒否を増やさない) ---
    for name, src, want in [
            ('g条件付き_loop2_SHP1_TH115維持',
             G_COND + glyph('var y: int = g(1);'),
             ['TH115']),
            ('g条件付き_loop2_SHP2_TH115維持',
             G_COND + glyph('var y: int = g(1);',
                            post=SHP2), ['TH115']),
            # 呼出側 loop=1 では may 合流でも 1 が保たれる
            # 既存受理形。証明精緻化で落としてはいけない。
            ('g条件付き_loop1_SHP1受理ガード',
             G_COND + glyph('var y: int = g(1);', pre=''),
             []),
            ('g条件付き_loop1_SHP2リークTH115',
             G_COND + glyph('var y: int = g(1);', pre='',
                            post=SHP2), ['TH115']),
            ('g_elseif_else無し_SHP1_TH115維持',
             gfn('if (c == 1) { return f(); } '
                 'else if (c == 2) { return f(); } return 3;',
                 'fn g(c: int) -> int')
             + glyph('var y: int = g(1);'), ['TH115']),
            ('g短絡右辺f_SHP1_TH115維持',
             gfn('return c == 1 && f() == 1;',
                 'fn g(c: int) -> bool')
             + glyph('var y: bool = g(1);'), ['TH115']),
            ('g_while本体f_SHP1_TH115維持',
             gfn('var c: int = 1; while (c < 3) '
                 '{ var y: int = f(); c = c + 1; } '
                 'return c;')
             + glyph('var y: int = g();'), ['TH115']),
            ('g_for_updateのみf_SHP1_TH115維持',
             gfn('var c: int = 0; for (c = 0; c < 3; '
                 'c = f()) { c = c + 1; } return c;')
             + glyph('var y: int = g();'), ['TH115']),
            ('g_for_updateのみf_SHP2_TH115維持',
             gfn('var c: int = 0; for (c = 0; c < 3; '
                 'c = f()) { c = c + 1; } return c;')
             + glyph('var y: int = g();', post=SHP2),
             ['TH115']),
            ('g早期return_void_SHP1_TH115維持',
             f'fpgm {{ {F} fn g(c: int) '
             f'{{ if (c == 1) {{ return; }} '
             f'var y: int = f(); }} }} '
             + glyph('g(1);'), ['TH115']),
            ('推移2段h条件付き_SHP1_TH115維持',
             f'fpgm {{ {F} fn g() -> int {{ return f(); }} '
             f'fn h(c: int) -> int '
             f'{{ if (c == 1) {{ return g(); }} return 2; }} '
             f'}} ' + glyph('var y: int = h(1);'),
             ['TH115']),
            # 呼出側短絡右辺の常時証明 g も非評価があり得る
            # ため may 合流になる (compiler33 是正の維持)。
            ('呼出側短絡右辺g_SHP1_TH115維持',
             G_ALWAYS + glyph(
                 'var cnt: int = 1; '
                 'var y: bool = cnt == 1 && g() == 1;'),
             ['TH115']),
            ('ROFF_g条件付き_ODD_RTG形TH115維持',
             G_COND + glyph('var y: int = g(1);',
                            pre=wrap("ROFF[];"),
                            post=ODD100_RTG), ['TH115']),
            ('ROFF_g条件付き_ODD_ROFF形TH115維持',
             G_COND + glyph('var y: int = g(1);',
                            pre=wrap("ROFF[];"),
                            post=ODD100), ['TH115'])]:
        check(f"may維持: {name}", codes(src) == want,
              f"({codes(src)})")

    # --- 恒等証明と純粋関数ガード ---
    for name, src, want in [
            ('g到達不能f_SHP2受理',
             gfn('return 1; var y: int = f();')
             + glyph('var y: int = g();', post=SHP2), []),
            ('g到達不能f_SHP1リークTH115',
             gfn('return 1; var y: int = f();')
             + glyph('var y: int = g();'), ['TH115']),
            ('純粋g_SHP2受理ガード',
             'fpgm { fn g() -> int { return 1; } } '
             + glyph('var y: int = g();', post=SHP2), []),
            ('純粋g_SHP1リークTH115',
             'fpgm { fn g() -> int { return 1; } } '
             + glyph('var y: int = g();'), ['TH115'])]:
        check(f"恒等: {name}", codes(src) == want,
              f"({codes(src)})")

    # --- twilight: ZP 成分の証明と may 安全側計上 ---
    for name, src, want_twilight in [
            ('ZP2_0_g常時計上なし',
             G_ALWAYS + f'glyph("A") '
             f'{{ {wrap("PUSHB[0] 0; SZP2[];")} compute '
             f'{{ var y: int = g(); }} '
             f'{wrap("PUSHB[0] 5; SHP[1];")} {ALIGN} }}', 0),
            ('ZP2_0_g条件付き安全側計上',
             G_COND + f'glyph("A") '
             f'{{ {wrap("PUSHB[0] 0; SZP2[];")} compute '
             f'{{ var y: int = g(1); }} '
             f'{wrap("PUSHB[0] 5; SHP[1];")} {ALIGN} }}', 6)]:
        r = fullpath.compile_source(src)
        check(f"twilight: {name}",
              r.codes == []
              and r.resource.get('twilight') == want_twilight,
              f"({r.codes}, {r.resource.get('twilight')})")

    # --- 生成バイト (変化形と不変形) ---
    for name, src, want_codes, digest in [
            # 以下2件は compiler33 時点 TH115 (生成なし)
            # から受理化し生成が通る是正そのもの。
            ('g常時_SHP1',
             G_ALWAYS + glyph('var y: int = g();'), [],
             '7627f8894bd8f9f1'),
            ('while条件g_SHP1',
             G_ALWAYS + f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 1; while (g() == 1) '
             f'{{ cnt = cnt + 1; }} }} {SHP1} {ALIGN} }}',
             [], '0ebcc973435a9eef'),
            # 以下4件は分類不変で compiler33 時点ハッシュと
            # 一致する (twilight 形は計上 6->0 の精緻化のみ
            # で font_bytes 自体も一致する)。
            ('g条件付き_loop1_SHP1不変',
             G_COND + glyph('var y: int = g(1);', pre=''),
             [], 'ccd2fe34285c09bd'),
            ('純粋g_SHP2不変',
             'fpgm { fn g() -> int { return 1; } } '
             + glyph('var y: int = g();', post=SHP2), [],
             '3bfd97d5bf521011'),
            ('scalar_while_SHP2不変',
             f'glyph("A") {{ {S2} compute '
             f'{{ var cnt: int = 1; while (cnt < 3) '
             f'{{ cnt = cnt + 1; }} }} {SHP2} {ALIGN} }}',
             [], '4b6b7f6d0ce8ebb2'),
            ('twilight_g常時不変',
             G_ALWAYS + f'glyph("A") '
             f'{{ {wrap("PUSHB[0] 0; SZP2[];")} compute '
             f'{{ var y: int = g(); }} '
             f'{wrap("PUSHB[0] 5; SHP[1];")} {ALIGN} }}',
             [], '002400c57b11ad4a')]:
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
