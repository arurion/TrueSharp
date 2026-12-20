#!/usr/bin/env python3
"""compiler35: K05 残FAIL縮小 (系統A)。

compiler34 残FAILのうち、入れ子ループ内 asm の反復
不変性を実装した。

- 従来は単一ループだけが prefix/suffix・for update・
  cond を合成して次反復入口を証明し、入れ子ループでは
  入口を未知化していたため、均衡形 (loop=1 の SHP 1点、
  証明済み loop=2 を消費して loop=2 へ戻す形、RTG 下の
  ODD 形) もリーク形も一律 TH115 だった (実測)。
- 本弾は最外ループ全体を記録済み head 状態から出口
  種類別モデル (_asm_seq_exits / _asm_loop_exits) で
  評価し、対象ブロック入口の全反復合流を捕捉する。
  最外ループの外側は文脈実行ごとに高々1回しか実行
  されないため、ブロックへの到達はすべて最外ループ
  実行内で生成される。内側 head・外側 suffix/prefix・
  break/continue/return・for update・cond 再評価・
  分岐合流・短絡 may リセット・別 asm ブロック・
  Shift・asm 関数呼出は既存モデルがそのまま合成する。
  対象ブロックは呼出側の現在の合流入口で証明した出口
  状態で継続し、呼出側が捕捉入口を合流して安定する
  まで再解析するため、判定は出口と合流入口が一致する
  不動点でのみ行われる。
- 最外ループ内の未モデル構造 (when/stab/compose・
  解析不能・head 未記録・モデルが到達しないブロック)
  は従来どおり未知化する。条件付きリセット・suffix
  での状態変更・外側 suffix での変更等、反復間で入口
  が変わり得る形は両形 TH115 のまま維持し、誤拒否を
  増やさない (単一ループ・自己完結ブロック・scalar
  形の受理ガードと生成バイト不変で固定)。

生成バイト: fullpath 側は診断・twilight 計上の変化のみ
で生成列は変えない。分類変化形 (TH115 から受理化) は
生成が通るのが是正そのもので、分類不変形 (単一ループ
SHP 1点・自己完結入れ子ブロック・scalar while) は
compiler34 時点の font_bytes ハッシュと一致する
(実測・固定。自己完結形は twilight 計上 1->0 の精緻化
のみで font_bytes 自体も一致する)。
tsc / storage_plan は触れていない。

残FAIL (本テストでは固定しない): when/stab/compose
合流、SROUND 追跡、入口 loop/入口丸め依存、証明不能
推移呼出の may 合流、ROUND/NROUND 由来個数、動的点
番号 Zone 0 計上、到達不能な入れ子ブロックの入口
証明 (未知化のまま)。tz_* と注釈なし素通りは現裁定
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
S1 = wrap("PUSHB[0] 1; SLOOP[];")
SHP1 = wrap("PUSHB[0] 0; SHP[1];")
SHP2 = wrap("PUSHB[1] 0, 1; SHP[1];")
# 入口 loop=2 を消費して loop=2 へ戻す均衡形。
CONS2 = wrap("PUSHB[1] 0, 1; SHP[1]; PUSHB[0] 2; SLOOP[];")
ODD_RTG = wrap("PUSHB[0] 100; ODD[]; PUSHB[0] 1; ADD[]; "
               "SLOOP[]; PUSHB[0] 0; SHP[1];")
FB = 'unsafe(AllowStackGlitch) { asm { PUSHB[0] 0; SZPS[]; } }'
F = f'fn f() -> int {{ {FB} return 1; }} '


def nested(block, pre='', inner_pre='', inner_post='',
           outer_post=''):
    return (f'glyph("A") {{ {pre} compute {{ var a: int = 1; '
            f'while (a < 3) {{ var b: int = 1; '
            f'while (b < 3) {{ {inner_pre} {block} '
            f'{inner_post} b = b + 1; }} {outer_post} '
            f'a = a + 1; }} }} {ALIGN} }}')


def main() -> int:
    # --- 反復不変性の証明: 受理化 ---
    for name, src in [
            ('SHP1受理', nested(SHP1)),
            ('preS2_CONS2受理', nested(CONS2, pre=S2)),
            ('preS2_SHP2_suffixS2受理',
             nested(SHP2, pre=S2, inner_post=S2)),
            ('prefixS1_suffixS2_SHP1受理',
             nested(SHP1, inner_pre=S1, inner_post=S2)),
            ('preS2_outerpostS2_innerpreS1_SHP1受理',
             nested(SHP1, pre=S2, outer_post=S2,
                    inner_pre=S1)),
            ('blockSHP1S2_suffixS1受理',
             nested(wrap("PUSHB[0] 0; SHP[1]; "
                         "PUSHB[0] 2; SLOOP[];"),
                    inner_post=S1)),
            ('三重ループSHP1受理',
             f'glyph("A") {{ compute {{ var a: int = 1; '
             f'while (a < 3) {{ var b: int = 1; '
             f'while (b < 3) {{ var c: int = 1; '
             f'while (c < 3) {{ {SHP1} c = c + 1; }} '
             f'b = b + 1; }} a = a + 1; }} }} {ALIGN} }}'),
            ('入れ子for_SHP1受理',
             f'glyph("A") {{ compute '
             f'{{ for (var a: int = 0; a < 3; a = a + 1) '
             f'{{ for (var b: int = 0; b < 3; b = b + 1) '
             f'{{ {SHP1} }} }} }} {ALIGN} }}'),
            ('if内SHP1受理',
             nested(f'if (b == 1) {{ {SHP1} }}')),
            ('else内SHP1受理',
             nested(f'if (b == 1) {{ b = b + 1; }} '
                    f'else {{ {SHP1} }}')),
            ('elseif内SHP1受理',
             nested(f'if (b == 1) {{ b = b + 1; }} '
                    f'else if (b == 2) {{ {SHP1} }} '
                    f'else {{ b = b + 1; }}')),
            ('break後SHP1受理',
             nested(SHP1, inner_post='break;')),
            ('RTG_ODD形受理',
             nested(ODD_RTG, pre=wrap("RTG[];"))),
            ('fn内SHP1受理',
             f'fpgm {{ fn f() -> int {{ var a: int = 1; '
             f'while (a < 3) {{ var b: int = 1; '
             f'while (b < 3) {{ {SHP1} b = b + 1; }} '
             f'a = a + 1; }} return 1; }} }} '
             f'glyph("A") {{ compute {{ var y: int = f(); }} '
             f'{ALIGN} }}'),
            ('内側cond_f_SHP1受理',
             f'fpgm {{ {F} }} glyph("A") {{ {S2} compute '
             f'{{ var a: int = 1; while (a < 3) '
             f'{{ var b: int = 1; while (f() == 1) '
             f'{{ {SHP1} b = b + 1; '
             f'if (b == 3) {{ break; }} }} '
             f'a = a + 1; }} }} {ALIGN} }}'),
            ('外側cond_f_SHP1受理',
             f'fpgm {{ {F} }} glyph("A") {{ {S2} compute '
             f'{{ var a: int = 1; while (f() == 1) '
             f'{{ var b: int = 1; while (b < 3) '
             f'{{ {SHP1} b = b + 1; }} a = a + 1; '
             f'if (a == 3) {{ break; }} }} }} {ALIGN} }}'),
            ('suffix_f_SHP1受理',
             f'fpgm {{ {F} }} '
             + nested(SHP1, inner_post='var z: int = f();')),
            ('prefix_f_preS2_SHP1受理',
             f'fpgm {{ {F} }} '
             + nested(SHP1, pre=S2,
                      inner_pre='var z: int = f();')),
            ('prefix_Shift_preS2_SHP1受理',
             nested(SHP1, pre=S2,
                    inner_pre='Baseline.ShiftY(0.5.px);')),
            ('2ブロック目SHP2受理',
             nested(SHP2, inner_pre=S2)),
            ('ifが外側を包む_preS2_CONS2受理',
             f'glyph("A") {{ {S2} compute {{ var a: int = 1; '
             f'if (a == 1) {{ while (a < 3) '
             f'{{ var b: int = 1; while (b < 3) '
             f'{{ {CONS2} b = b + 1; }} a = a + 1; }} }} }} '
             f'{ALIGN} }}'),
            ('連続する入れ子ループSHP1受理',
             f'glyph("A") {{ compute {{ var a: int = 1; '
             f'while (a < 3) {{ var b: int = 1; '
             f'while (b < 3) {{ {SHP1} b = b + 1; }} '
             f'a = a + 1; }} var c: int = 1; '
             f'while (c < 3) {{ var d: int = 1; '
             f'while (d < 3) {{ {SHP1} d = d + 1; }} '
             f'c = c + 1; }} }} {ALIGN} }}')]:
        check(f"不変性証明: {name}", codes(src) == [],
              f"({codes(src)})")

    # --- リーク形・反復間変化: TH115 維持 ---
    for name, src in [
            ('SHP2リーク', nested(SHP2)),
            ('preS2_SHP1リーク', nested(SHP1, pre=S2)),
            # SHP は loop を消費するため、戻さなければ
            # 2反復目から入口 loop=1 になる。
            ('preS2_SHP2戻し無し', nested(SHP2, pre=S2)),
            ('suffixS2_SHP1', nested(SHP1, inner_post=S2)),
            ('suffixS2_SHP2', nested(SHP2, inner_post=S2)),
            ('blockSHP1S2戻し無し',
             nested(wrap("PUSHB[0] 0; SHP[1]; "
                         "PUSHB[0] 2; SLOOP[];"))),
            ('outerpostS2_SHP1',
             nested(SHP1, outer_post=S2)),
            ('outerpostS2_SHP2',
             nested(SHP2, outer_post=S2)),
            ('break_outerpostS2_SHP1',
             nested(SHP1, inner_post='break;',
                    outer_post=S2)),
            ('条件付きsuffixS2_SHP1',
             nested(SHP1,
                    inner_post=f'if (b == 1) {{ {S2} }}')),
            ('条件付きsuffixS2_SHP2',
             nested(SHP2,
                    inner_post=f'if (b == 1) {{ {S2} }}')),
            ('条件付きprefixS1_preS2_SHP1',
             nested(SHP1, pre=S2,
                    inner_pre=f'if (b == 1) {{ {S1} }}')),
            ('条件付きprefixS1_preS2_SHP2',
             nested(SHP2, pre=S2,
                    inner_pre=f'if (b == 1) {{ {S1} }}')),
            ('ODD_suffixROFF',
             nested(ODD_RTG, pre=wrap("RTG[];"),
                    inner_post=wrap("ROFF[];"))),
            ('suffix_Shift_CONS2',
             nested(CONS2, pre=S2,
                    inner_post='Baseline.ShiftY(0.5.px);')),
            ('短絡右辺suffix_f_preS2_SHP2',
             f'fpgm {{ {F} }} '
             + nested(SHP2, pre=S2,
                      inner_post='var z: bool = '
                                 'b == 1 && f() == 1;')),
            ('suffix_f_preS2_SHP2',
             f'fpgm {{ {F} }} '
             + nested(SHP2, pre=S2,
                      inner_post='var z: int = f();')),
            ('2ブロック目SHP1リーク',
             nested(SHP1, inner_pre=S2)),
            # 到達不能ブロックは入口証明の対象外のまま
            # (未知化、保守側)。
            ('break後到達不能SHP1',
             nested(SHP1, inner_pre='break;'))]:
        check(f"TH115維持: {name}", codes(src) == ['TH115'],
              f"({codes(src)})")

    # --- twilight: ZP 成分の証明と安全側計上 ---
    for name, src, want_twilight in [
            ('ZP2_0_point5計上6',
             nested(wrap("PUSHB[0] 5; SHP[1];"),
                    pre=wrap("PUSHB[0] 0; SZP2[];")), 6),
            ('ZP1_point5計上なし',
             nested(wrap("PUSHB[0] 5; SHP[1];")), 0),
            # suffix で ZP2=0 になるため2反復目以降は
            # Zone 0 参照があり得る。入口 ZP2 未知として
            # 安全側に計上する。
            ('suffix_ZP2_0安全側計上',
             nested(wrap("PUSHB[0] 5; SHP[1];"),
                    inner_post=wrap("PUSHB[0] 0; SZP2[];")), 6),
            ('prefix_SZPS1_suffix_ZP2_0計上なし',
             nested(wrap("PUSHB[0] 5; SHP[1];"),
                    inner_pre=wrap("PUSHB[0] 1; SZPS[];"),
                    inner_post=wrap("PUSHB[0] 0; SZP2[];")), 0),
            # 自己完結形は compiler34 時点も受理だが
            # 入口 ZP 未知で twilight 1 を計上していた。
            # 入口 ZP=[1,1,1] の証明で計上なしになる。
            ('自己完結計上精緻化',
             nested(wrap("PUSHB[0] 1; SLOOP[]; "
                         "PUSHB[0] 0; SHP[1];")), 0)]:
        r = fullpath.compile_source(src)
        check(f"twilight: {name}",
              r.codes == []
              and r.resource.get('twilight') == want_twilight,
              f"({r.codes}, {r.resource.get('twilight')})")

    # --- 生成バイト (変化形と不変形) ---
    for name, src, want_codes, digest in [
            # 以下3件は compiler34 時点 TH115 (生成なし)
            # から受理化し生成が通る是正そのもの。
            ('入れ子SHP1', nested(SHP1), [],
             '6085fed9e1d09db7'),
            ('preS2_CONS2', nested(CONS2, pre=S2), [],
             'd329a09550abd276'),
            # compiler40: twilight 要求6が maxp.
            # maxTwilightPoints へ出るようになった是正その
            # ものでハッシュが変わる (旧 e15822ebd9e7ad8c は
            # maxp が 0 のままだった)。
            ('ZP2_0_point5',
             nested(wrap("PUSHB[0] 5; SHP[1];"),
                    pre=wrap("PUSHB[0] 0; SZP2[];")), [],
             '11109fb6518a2034'),
            # 以下3件は分類不変で compiler34 時点ハッシュと
            # 一致する (自己完結形は twilight 計上 1->0 の
            # 精緻化のみで font_bytes 自体も一致する)。
            ('単一ループSHP1不変',
             f'glyph("A") {{ compute {{ var a: int = 1; '
             f'while (a < 3) {{ {SHP1} a = a + 1; }} }} '
             f'{ALIGN} }}', [], '7b2b841df9fc1400'),
            ('自己完結入れ子不変',
             nested(wrap("PUSHB[0] 1; SLOOP[]; "
                         "PUSHB[0] 0; SHP[1];")), [],
             'd3ebcc2a690e4f35'),
            ('scalar_while_SHP2不変',
             f'glyph("A") {{ {S2} compute {{ var a: int = 1; '
             f'while (a < 3) {{ a = a + 1; }} }} {SHP2} '
             f'{ALIGN} }}', [], '4b6b7f6d0ce8ebb2')]:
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
