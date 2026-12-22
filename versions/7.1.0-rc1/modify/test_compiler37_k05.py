#!/usr/bin/env python3
"""compiler37: K05 残FAIL縮小 (系統A)。

compiler36 残FAILのうち、第一 asm ブロック前の呼出に
よる RTG 証明を実装した。

- 従来は文脈 (glyph/prep/fn) の第一 asm ブロック入口が
  常に INIT (loop=1/ZP=[1,1,1]/丸め未知) で、直前に
  直接 asm 関数呼出があっても丸め成分を捨てていたため、
  均衡な ODD/EVEN 形もリーク形も一律 TH115 だった
  (実測)。呼出先出口の RestoreDefaultGS は RTG を
  再発行する (仕様 5.5.3 節 8 項) のに、である。
- compiler36 でフェーズ実行順序のモデルが入ったため、
  文脈ごとの実行順序が証明できる。glyph Phase 3・
  prep・fn 本体のスカラー列はソース順に asm ブロックと
  インターリーブして実行され、幾何文は Phase 2、
  when/stab は Phase 4/7、compose は構造宣言で、
  いずれも Phase 3 の丸め状態を乱さない。本弾は第一
  ブロック入口の丸め成分だけを、後続ブロックと同じ
  ギャップ遷移 (出口種類別合流・短絡・ヘッダ区別・
  when/stab/compose 恒等遷移) を INIT から評価した
  証明済み成分に替えた。loop/ZP は従来どおり INIT。
  文脈入口の丸めモード自体は仮定しない (呼出なし・
  Shift のみの第一ブロック ODD は TH115 のまま)。
- 条件付き・短絡右辺・ループ本体のみ・for update
  のみの呼出、証明できない推移呼出 (may 合流)、
  別文脈 (別グリフ・prep) の呼出、return 後など
  ギャップモデルが到達しないブロックは従来どおり
  丸め未知で TH115 を維持する。違法配置・定数式位置
  の呼出は配置/型診断が残り受理にはならない。

生成バイト: fullpath 側は診断・出口状態の変化のみで
生成列は変えない。分類変化形 (TH115 から受理化) は
生成が通るのが是正そのもので、分類不変形 (呼出後
SHP 1点・呼出なし SHP 1点・RTG ブロック後 ODD・
呼出後 when 挟み SHP 1点) は compiler36 時点の
font_bytes ハッシュと一致する (実測・固定)。
tsc / storage_plan は触れていない (raw 列の入口丸めは
従来どおり未知として MayLeakAsm 側に倒れ、保護列・
ピーク計上は安全側のまま)。

残FAIL (本テストでは固定しない): 入口 loop/入口丸め
依存の単独ブロック、SROUND 下/同点 ODD・EVEN、
ROUND/NROUND、非 exact MUL/DIV、証明不能推移呼出の
may 合流、到達不能入れ子ブロック入口証明、動的点
番号 Zone 0 計上、型証明不能 WS[]、保持上限超過。
tz_* と注釈なし素通りは現裁定どおり FAIL 維持
(tz_* はゼロ多相・存在量化で最終値型を一意化できず、
注釈なし素通りは後方互換のため既定受理で
strict_types オプトインのみ必須化)。
失敗は FAIL 明示・非0終了。
"""
from __future__ import annotations

import hashlib
import sys
import tempfile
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


def all_codes(src):
    return [d.code for d in
            fullpath.compile_source(src).all_diagnostics]


def wrap(inner):
    return f'unsafe(AllowStackGlitch) {{ asm {{ {inner} }} }}'


SHP1 = wrap("PUSHB[0] 0; SHP[1];")
# RTG 下では 100/64=1.5625 の丸め 2 が偶数で ODD=0、
# loop=1 で SHP 1点と均衡。ROFF 下では ODD=1 で
# loop=2 となり SHP 1点がリークする。
ODD = wrap("PUSHB[0] 100; ODD[]; PUSHB[0] 1; ADD[]; "
           "SLOOP[]; PUSHB[0] 0; SHP[1];")
# compiler81/82: prep にはゾーン1の点がないため、prep 内の
# ODD は SHP の点 (ZP2=0) と RP1 (ZP0=0) を twilight に置く。
ODD_PREP = wrap("PUSHB[0] 0; SZP2[]; PUSHB[0] 0; SZP0[]; "
                "PUSHB[0] 100; ODD[]; "
                "PUSHB[0] 1; ADD[]; SLOOP[]; PUSHB[0] 0; "
                "SHP[1];")
EVEN = wrap("PUSHB[0] 100; EVEN[]; SLOOP[]; "
            "PUSHB[0] 0; SHP[1];")
FB = wrap("PUSHB[0] 0; SZPS[];")
F = f'fn f() -> int {{ {FB} return 1; }} '
G = 'fn g() -> int { return f(); } '
GM = ('fn g() -> int { var a: int = 1; '
      'if (a == 1) { return f(); } return 2; } ')
CALL = 'compute { var y: int = f(); } '
WHEN = ('when (ppem) { in 9..12 => '
        'Baseline.ShiftY(0.5.px); }')
STAB = ('stab { interval = 10.frames; select = All; '
        'stepping = Discrete; '
        'displacement { default = 0.5.px; } }')


def glyph(mid, block=ODD, tail=ALIGN):
    return f'fpgm {{ {F} }} glyph("A") {{ {mid} {block} {tail} }}'


def main() -> int:
    # --- 第一ブロック前呼出の RTG 証明: 受理化 ---
    for name, src in [
            ('直接呼出_ODD', glyph(CALL)),
            ('裸呼出_ODD', glyph('f();')),
            ('推移呼出_ODD',
             f'fpgm {{ {F} {G} }} glyph("A") '
             f'{{ compute {{ var y: int = g(); }} '
             f'{ODD} {ALIGN} }}'),
            ('直接呼出_EVEN', glyph(CALL, block=EVEN)),
            ('両枝呼出_ODD',
             glyph('compute { var a: int = 1; '
                   'if (a == 1) { var y: int = f(); } '
                   'else { var y: int = f(); } }')),
            ('if内呼出_ODD',
             glyph('compute { var a: int = 1; '
                   f'if (a == 1) {{ var y: int = f(); '
                   f'{ODD} }} }}', block='')),
            ('else内呼出_ODD',
             glyph('compute { var a: int = 1; '
                   'if (a == 1) { var y: int = 2; } '
                   f'else {{ var y: int = f(); {ODD} }} }}',
                   block='')),
            ('呼出後if内_ODD',
             glyph(CALL + ' compute { var a: int = 1; '
                   f'if (a == 1) {{ {ODD} }} }}', block='')),
            ('条件呼出後_ODD',
             glyph('compute { var a: int = 1; '
                   'if (f() == 1) { a = 2; } }')),
            ('短絡左辺呼出_ODD',
             glyph('compute { var b: bool = '
                   'f() == 1 && true; }')),
            ('引数内呼出_ODD',
             f'fpgm {{ {F} fn p(x: int) -> int '
             f'{{ return x + 1; }} }} glyph("A") '
             f'{{ compute {{ var y: int = p(f()); }} '
             f'{ODD} {ALIGN} }}'),
            ('while内呼出_ODD',
             glyph('compute { var a: int = 1; '
                   f'while (a < 3) {{ var y: int = f(); '
                   f'{ODD} a = a + 1; }} }}', block='')),
            ('呼出後while内_ODD',
             glyph(CALL + ' compute { var a: int = 1; '
                   f'while (a < 3) {{ {ODD} '
                   f'a = a + 1; }} }}', block='')),
            ('while条件呼出後_ODD',
             glyph('compute { var a: int = 1; '
                   'while (f() < 0) { a = 2; } }')),
            ('for_init呼出_ODD',
             glyph('compute { var a: int = 1; '
                   f'for (a = f(); a < 3; a = a + 1) '
                   f'{{ {ODD} }} }}', block='')),
            ('入れ子呼出後_ODD',
             glyph('compute { var a: int = 1; '
                   'while (a < 3) { var y: int = f(); '
                   'var b: int = 1; while (b < 3) '
                   f'{{ {ODD} b = b + 1; }} '
                   'a = a + 1; } }', block='')),
            ('fn内呼出_ODD',
             f'fpgm {{ {F} fn h() -> int '
             f'{{ var y: int = f(); {ODD} return y; }} }} '
             f'glyph("A") {{ compute '
             f'{{ var z: int = h(); }} {ALIGN} }}'),
            ('prep内呼出_ODD',
             f'fpgm {{ {F} }} prep '
             f'{{ var y: int = f(); {ODD_PREP} }} '
             f'glyph("A") {{ {ALIGN} }}'),
            ('呼出_SHP1_ODD第二',
             glyph(CALL + ' ' + SHP1)),
            ('呼出_Shift_ODD',
             glyph(CALL + ' Baseline.ShiftY(0.5.px);')),
            ('呼出_when_ODD', glyph(CALL + ' ' + WHEN)),
            ('呼出_stab_ODD',
             f'fpgm {{ {F} }} unsafe(AllowCorruptor) '
             f'glyph("A") {{ {CALL} {STAB} {ODD} '
             f'{ALIGN} }}'),
            ('呼出先ROFFでも出口RTG',
             f'fpgm {{ fn f() -> int '
             f'{{ {wrap("ROFF[];")} return 1; }} }} '
             f'glyph("A") {{ {CALL} {ODD} {ALIGN} }}')]:
        check(f"RTG証明: {name}", codes(src) == [],
              f"({codes(src)})")

    # --- 証明できない形: TH115 維持 ---
    # compiler38 で期待変更: 入口 RTG が生成経路で証明
    # できるようになったため、呼出なし・Shiftのみ・may/
    # 純粋/条件付き呼出後・ループ内/後・別グリフ・prep
    # 呼出等の均衡形は受理へ移った (入口証明の詳細は
    # test_compiler38_k05)。return 後と ROFF/SROUND
    # 上書きは TH115 のまま。
    accepted38 = {
        '呼出なし_ODD', 'Shiftのみ_ODD', 'may推移呼出_ODD',
        '純粋呼出_ODD', '条件付き呼出後_ODD',
        'then呼出_else_ODD', '短絡右辺呼出_ODD',
        'while_ODD後呼出', 'while本体内呼出後_ODD',
        'for_update呼出_ODD本体', 'for_update呼出後_ODD',
        '入れ子_ODD後外側呼出', '別グリフ呼出_ODD',
        'prep呼出_glyph_ODD'}
    for name, src in [
            ('呼出なし_ODD',
             f'glyph("A") {{ {ODD} {ALIGN} }}'),
            ('Shiftのみ_ODD',
             f'glyph("A") {{ Baseline.ShiftY(0.5.px); '
             f'{ODD} {ALIGN} }}'),
            ('may推移呼出_ODD',
             f'fpgm {{ {F} {GM} }} glyph("A") '
             f'{{ compute {{ var y: int = g(); }} '
             f'{ODD} {ALIGN} }}'),
            ('純粋呼出_ODD',
             'fpgm { fn p() -> int { return 1; } } '
             f'glyph("A") {{ compute '
             f'{{ var y: int = p(); }} {ODD} {ALIGN} }}'),
            ('条件付き呼出後_ODD',
             glyph('compute { var a: int = 1; '
                   'if (a == 1) { var y: int = f(); } }')),
            ('then呼出_else_ODD',
             glyph('compute { var a: int = 1; '
                   'if (a == 1) { var y: int = f(); } '
                   f'else {{ {ODD} }} }}', block='')),
            ('短絡右辺呼出_ODD',
             glyph('compute { var a: int = 1; '
                   'var b: bool = a == 1 && f() == 1; }')),
            ('while_ODD後呼出',
             glyph('compute { var a: int = 1; '
                   f'while (a < 3) {{ {ODD} '
                   'var y: int = f(); a = a + 1; } }',
                   block='')),
            ('while本体内呼出後_ODD',
             glyph('compute { var a: int = 1; '
                   'while (a < 3) { var y: int = f(); '
                   'a = a + 1; } }')),
            ('for_update呼出_ODD本体',
             glyph('compute { var a: int = 1; '
                   f'for (a = 1; a < 3; a = f()) '
                   f'{{ {ODD} }} }}', block='')),
            ('for_update呼出後_ODD',
             glyph('compute { var a: int = 1; '
                   'for (a = 1; a < 3; a = f()) '
                   '{ a = a + 1; } }')),
            ('入れ子_ODD後外側呼出',
             glyph('compute { var a: int = 1; '
                   'while (a < 3) { var b: int = 1; '
                   f'while (b < 3) {{ {ODD} b = b + 1; }} '
                   'var y: int = f(); a = a + 1; } }',
                   block='')),
            ('return後_ODD',
             f'fpgm {{ fn h() -> int '
             f'{{ return 1; {ODD} }} }} glyph("A") '
             f'{{ compute {{ var z: int = h(); }} '
             f'{ALIGN} }}'),
            ('return後呼出_ODD',
             f'fpgm {{ {F} fn h() -> int '
             f'{{ return 1; var y: int = f(); '
             f'{ODD} }} }} glyph("A") {{ compute '
             f'{{ var z: int = h(); }} {ALIGN} }}'),
            ('別グリフ呼出_ODD',
             f'fpgm {{ {F} }} glyph("A") {{ {CALL} '
             f'{ALIGN} }} glyph("B") {{ {ODD} {ALIGN} }}'),
            ('prep呼出_glyph_ODD',
             f'fpgm {{ {F} }} prep '
             f'{{ var y: int = f(); }} glyph("A") '
             f'{{ {ODD} {ALIGN} }}'),
            # 呼出で RTG が証明できても、後続ブロックが
            # ROFF/SROUND で上書きすれば従来どおり。
            ('呼出_ROFF_ODDリーク',
             glyph(CALL + ' ' + wrap("ROFF[];"))),
            ('呼出_SROUND_ODD',
             glyph(CALL + ' '
                   + wrap("PUSHB[0] 64; SROUND[];")))]:
        want = [] if name in accepted38 else ['TH115']
        check(f"TH115維持/入口証明: {name}",
              codes(src) == want, f"({codes(src)})")

    # --- 違法配置・定数式位置: 診断が残り受理にならない ---
    for name, src, want in [
            ('when腕内呼出',
             f'fpgm {{ {F} }} glyph("A") '
             f'{{ when (ppem) {{ in 9..12 => '
             f'Baseline.ShiftY(cast<px>(f())); }} '
             f'{ODD} {ALIGN} }}', ['TH044']),
            ('tape長呼出',
             f'fpgm {{ {F} }} glyph("A") '
             f'{{ tape<int, f()> t; {ODD} {ALIGN} }}',
             ['TH044']),
            ('幾何添字呼出',
             f'fpgm {{ {F} }} glyph("A") '
             f'{{ Contour.Point[f()].AlignToGrid(); '
             f'{ODD} {ALIGN} }}', ['TH014']),
            ('compute内when呼出後',
             f'fpgm {{ {F} }} glyph("A") {{ compute '
             f'{{ var y: int = f(); {WHEN} }} '
             f'{ODD} {ALIGN} }}', ['TH056'])]:
        check(f"違法配置: {name}", codes(src) == want,
              f"({codes(src)}, all={all_codes(src)})")

    # --- Modify ソース経路でも同じ分類 ---
    import modify_proto as mp  # noqa: E402
    import source as srcmod  # noqa: E402
    dejavu = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    mal = ('VerticalPair.Leftmost.AlignToGrid(); '
           'Baseline.AlignToGrid();')
    with tempfile.TemporaryDirectory() as td:
        for name, text, want_ok in [
                ('Modify_呼出_ODD',
                 f'fpgm {{ {F} }} glyph("H") '
                 f'{{ {CALL} {ODD} {mal} }}', True),
                # compiler38: 既定 keep-append の GS_INIT で
                # 入口 RTG が証明でき受理へ移った。
                ('Modify_呼出なし_ODD',
                 f'glyph("H") {{ {ODD} {mal} }}', True),
                ('Modify_条件付き呼出_ODD',
                 f'fpgm {{ {F} }} glyph("H") {{ compute '
                 f'{{ var a: int = 1; if (a == 1) '
                 f'{{ var y: int = f(); }} }} '
                 f'{ODD} {mal} }}', True)]:
            try:
                srcmod.modify_source(
                    dejavu, str(Path(td) / 'out.ttf'),
                    mp.ModifyConfig(), text)
                ok, detail = True, ''
            except Exception as e:  # noqa: BLE001
                ok, detail = False, f'{type(e).__name__}: {e}'
            check(name, ok == want_ok
                  and (want_ok or 'TH115' in detail),
                  f'({detail})')

    # --- 生成バイト (変化形と不変形) ---
    for name, src, digest in [
            # 以下4件は compiler36 時点 TH115 (生成なし)
            # から受理化し生成が通る是正そのもの。
            ('呼出_ODD', glyph(CALL), '4ee2b58cd02eb713'),
            ('推移呼出_ODD',
             f'fpgm {{ {F} {G} }} glyph("A") '
             f'{{ compute {{ var y: int = g(); }} '
             f'{ODD} {ALIGN} }}', '0ea53a37be64596f'),
            ('prep呼出_ODD',
             f'fpgm {{ {F} }} prep '
             f'{{ var y: int = f(); {ODD_PREP} }} '
             f'glyph("A") {{ {ALIGN} }}',
             '066f122168d8e96d'),
            ('fn呼出_ODD',
             f'fpgm {{ {F} fn h() -> int '
             f'{{ var y: int = f(); {ODD} return y; }} }} '
             f'glyph("A") {{ compute '
             f'{{ var z: int = h(); }} {ALIGN} }}',
             '17edf716c12b0d9f'),
            # 以下4件は分類不変で compiler36 時点ハッシュ
            # と一致する。
            ('呼出_SHP1不変', glyph(CALL, block=SHP1),
             '50628dbfc8951d43'),
            ('呼出なし_SHP1不変',
             f'glyph("A") {{ {SHP1} {ALIGN} }}',
             'a3b67c187929913b'),
            ('RTGブロック_ODD不変',
             f'glyph("A") {{ {wrap("RTG[];")} {ODD} '
             f'{ALIGN} }}', '41a41b935054fbc0'),
            ('呼出_when_SHP1不変',
             glyph(CALL + ' ' + WHEN, block=SHP1),
             '7b1b1c0ae0c81e99')]:
        r = fullpath.compile_source(src)
        got = hashlib.sha256(r.font_bytes or b'').hexdigest()
        check(f"font_bytes: {name}",
              r.codes == [] and got.startswith(digest),
              f"({r.codes}, {got[:12]}…)")

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
