#!/usr/bin/env python3
"""compiler36: K05 残FAIL縮小 (系統A)。

compiler35 残FAILのうち、when/stab/compose 合流を
実装した。

- 従来は文レベル asm 解析のギャップモデル
  (_asm_seq_exits) が when/stab/compose 文を未モデル
  構造として全出口を未知化していたため、証明済み
  loop=2 のブロックと均衡な SHP 2点ブロックの間に
  when/stab/compose がテキスト上挟まるだけで、均衡形
  もリーク形 (SHP 1点) も一律 TH115 だった (実測)。
- しかし合法配置の when は Phase 4 (被補間点では
  Phase 5 Post-IP)、stab は Phase 7 で実行され、
  Phase 3 の全 asm ブロックと Phase 3 出口の
  RestoreDefaultGS より後である (仕様 5.3)。compose
  はグリフ構造の宣言で、当該グリフの命令列には
  何も出さない。生成側のスカラー列も三者を場所に
  よらず読み飛ばすため、挟まれた raw ブロック同士は
  生成列では既に隣接している。したがって Phase 3 の
  loop/ZP/丸め状態に対する三者の遷移は恒等であり、
  本弾はその恒等遷移をモデルへ入れた。入口 loop=1・
  入口丸めモードの仮定はしていない。
- 違法配置 (compute/control 内 when=TH056、prep/fn 内
  when/stab=TH022、複合グリフ内 when=TH032、
  compute 内 stab=TH046、AllowCorruptor 無し
  stab=TH047、グリフ外 compose 等=TH001) は配置診断
  が残り、恒等遷移で受理にはならない。違法配置でも
  Phase 3 列には生成されないため、均衡形の余分な
  TH115 だけが消え、リーク形の TH115 は残る。
  解析不能なスパン・stray else・asm ブロック自体が
  when/stab 内にある形は従来どおり未知化する。

生成バイト: fullpath 側は診断・twilight 計上の変化
のみで生成列は変えない。分類変化形 (TH115 から
受理化) は生成が通るのが是正そのもので、分類不変形
(phase 文なし・when が第一ブロック前/全 asm 後・
stab が全 asm 後) は compiler35 時点の font_bytes
ハッシュと一致する (実測・固定)。
tsc / storage_plan は触れていない (raw 文列では
phase 文は元々現れず、連続 raw の持ち越しと一致)。

残FAIL (本テストでは固定しない): SROUND 追跡、
入口 loop/入口丸め依存 (第一ブロック前の呼出による
RTG 証明含む)、証明不能推移呼出の may 合流、
ROUND/NROUND 由来個数、動的点番号 Zone 0 計上、
到達不能な入れ子ブロックの入口証明。tz_* と
注釈なし素通りは現裁定どおり FAIL 維持。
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


S2 = wrap("PUSHB[0] 2; SLOOP[];")
SHP2 = wrap("PUSHB[1] 0, 1; SHP[1];")
SHP1 = wrap("PUSHB[0] 0; SHP[1];")
CONS2 = wrap("PUSHB[1] 0, 1; SHP[1]; PUSHB[0] 2; SLOOP[];")
RTG = wrap("RTG[];")
ROFF = wrap("ROFF[];")
ODD = wrap("PUSHB[0] 100; ODD[]; PUSHB[0] 1; ADD[]; "
           "SLOOP[]; PUSHB[0] 0; SHP[1];")
WHEN = ('when (ppem) { in 9..12 => '
        'Baseline.ShiftY(0.5.px); }')
STAB = ('stab { interval = 10.frames; select = All; '
        'stepping = Discrete; '
        'displacement { default = 0.5.px; } }')
COMP = 'compose("B" @(0.funits, 0.funits));'
FB = ('unsafe(AllowStackGlitch) { asm '
      '{ PUSHB[0] 0; SZPS[]; } }')
F = f'fn f() -> int {{ {FB} return 1; }} '


def glyph(mid, block=SHP2, pre=S2, tail=ALIGN):
    return f'glyph("A") {{ {pre} {mid} {block} {tail} }}'


def main() -> int:
    # --- 恒等遷移の証明: 受理化 ---
    for name, src in [
            ('when間均衡', glyph(WHEN)),
            ('stab間均衡',
             f'unsafe(AllowCorruptor) {glyph(STAB)}'),
            ('compose間均衡',
             f'glyph("A") {{ {S2} {COMP} {SHP2} }} '
             f'glyph("B") {{ {ALIGN} }}'),
            ('unsafe_when間均衡',
             glyph(f'unsafe {{ {WHEN} }}')),
            ('unsafe_stab間均衡',
             glyph(f'unsafe(AllowCorruptor) {{ {STAB} }}')),
            ('when_stab間均衡',
             f'unsafe(AllowCorruptor) '
             f'{glyph(WHEN + " " + STAB)}'),
            ('when複数間均衡',
             glyph(WHEN + ' when (ppem) { in 20..24 => '
                   'Baseline.ShiftY(1.px); }')),
            ('RTG_when_ODD均衡', glyph(WHEN, block=ODD,
                                       pre=RTG)),
            # compiler38: 入口 RTG 証明で setter 無しでも均衡。
            ('入口ODD_when後',
             f'glyph("A") {{ {WHEN} {ODD} {ALIGN} }}'),
            ('compute_asm_when_compute_asm',
             f'glyph("A") {{ compute {{ {S2} }} {WHEN} '
             f'compute {{ {SHP2} }} {ALIGN} }}'),
            ('when後単一ループCONS2',
             f'glyph("A") {{ {S2} {WHEN} compute '
             f'{{ var a: int = 1; while (a < 3) '
             f'{{ {CONS2} a = a + 1; }} }} {ALIGN} }}'),
            ('when後入れ子ループCONS2',
             f'glyph("A") {{ {S2} {WHEN} compute '
             f'{{ var a: int = 1; while (a < 3) '
             f'{{ var b: int = 1; while (b < 3) '
             f'{{ {CONS2} b = b + 1; }} a = a + 1; }} }} '
             f'{ALIGN} }}'),
            ('Shift_when_SHP1',
             glyph('Baseline.ShiftY(0.5.px); ' + WHEN,
                   block=SHP1)),
            ('呼出_when_SHP1',
             f'fpgm {{ {F} }} glyph("A") {{ {S2} compute '
             f'{{ var y: int = f(); }} {WHEN} {SHP1} '
             f'{ALIGN} }}'),
            ('when_呼出_SHP1',
             f'fpgm {{ {F} }} glyph("A") {{ {S2} {WHEN} '
             f'compute {{ var y: int = f(); }} {SHP1} '
             f'{ALIGN} }}')]:
        check(f"恒等遷移: {name}", codes(src) == [],
              f"({codes(src)})")

    # --- リーク形・合流未知: TH115 維持 ---
    for name, src in [
            ('when間リーク', glyph(WHEN, block=SHP1)),
            ('stab間リーク',
             f'unsafe(AllowCorruptor) '
             f'{glyph(STAB, block=SHP1)}'),
            ('compose間リーク',
             f'glyph("A") {{ {S2} {COMP} {SHP1} }} '
             f'glyph("B") {{ {ALIGN} }}'),
            ('ROFF_when_ODDリーク',
             glyph(WHEN, block=ODD, pre=ROFF)),
            ('条件付きS2_when_SHP2',
             f'glyph("A") {{ compute {{ var a: int = 1; '
             f'if (a == 1) {{ {S2} }} }} {WHEN} {SHP2} '
             f'{ALIGN} }}'),
            ('条件付きS2_when_SHP1',
             f'glyph("A") {{ compute {{ var a: int = 1; '
             f'if (a == 1) {{ {S2} }} }} {WHEN} {SHP1} '
             f'{ALIGN} }}'),
            # 入口 loop=1 証明下では SHP 2点はリーク。
            # compiler38 で入口丸め RTG も証明できるように
            # なったため、入口 ODD 均衡形は受理へ移した
            # (恒等遷移側の RTG_when_ODD均衡と同分類)。
            ('入口SHP2_when後',
             f'glyph("A") {{ {WHEN} {SHP2} {ALIGN} }}'),
            # SROUND で未知化した丸めは when を挟んでも
            # 復活しない。
            ('SROUND_when_ODD',
             f'glyph("A") {{ {RTG} '
             f'{wrap("PUSHB[0] 0; SROUND[];")} {WHEN} '
             f'{ODD} {ALIGN} }}')]:
        check(f"TH115維持: {name}", codes(src) == ['TH115'],
              f"({codes(src)})")

    # --- 違法配置: 配置診断が残り受理にならない ---
    # 均衡形では余分な TH115 だけが消え、リーク形では
    # TH115 も残る (all_diagnostics で確認)。
    for name, src, want, want_all_has in [
            ('compute内when均衡',
             glyph(f'compute {{ {WHEN} }}'),
             ['TH056'], False),
            ('compute内whenリーク',
             glyph(f'compute {{ {WHEN} }}', block=SHP1),
             ['TH056'], True),
            ('ループ内when均衡',
             f'glyph("A") {{ compute {{ var a: int = 1; '
             f'while (a < 3) {{ {SHP1} {WHEN} '
             f'a = a + 1; }} }} {ALIGN} }}',
             ['TH056'], False),
            ('ループ内whenリーク',
             f'glyph("A") {{ compute {{ var a: int = 1; '
             f'while (a < 3) {{ {SHP2} {WHEN} '
             f'a = a + 1; }} }} {ALIGN} }}',
             ['TH056'], True),
            ('fn内when均衡',
             f'fpgm {{ fn f() -> int {{ {S2} {WHEN} '
             f'{SHP2} return 1; }} }} glyph("A") '
             f'{{ compute {{ var y: int = f(); }} '
             f'{ALIGN} }}',
             ['TH022'], False),
            ('prep内when均衡',
             f'prep {{ {S2} {WHEN} {SHP2} }} '
             f'glyph("A") {{ {ALIGN} }}',
             ['TH022'], False),
            ('複合when均衡',
             f'glyph("A") {{ {S2} {COMP} {WHEN} {SHP2} }} '
             f'glyph("B") {{ {ALIGN} }}',
             ['TH032'], False),
            ('stabフラグ無し均衡', glyph(STAB),
             ['TH047'], False),
            ('when内asm',
             f'glyph("A") {{ when (ppem) '
             f'{{ in 9..12 => {{ {SHP1} }} }} {ALIGN} }}',
             ['TH001'], False)]:
        got_all = all_codes(src)
        check(f"違法配置: {name}",
              codes(src) == want
              and ('TH115' in got_all) == want_all_has,
              f"({codes(src)}, all={got_all})")

    # --- twilight: ZP 成分の保持と安全側計上 ---
    for name, src, want_twilight in [
            ('ZP2_0_when_point5計上6',
             glyph(WHEN, block=wrap("PUSHB[0] 5; SHP[1];"),
                   pre=wrap("PUSHB[0] 0; SZP2[];")), 6),
            ('ZP2_0_stab_point5計上6',
             f'unsafe(AllowCorruptor) '
             + glyph(STAB,
                     block=wrap("PUSHB[0] 5; SHP[1];"),
                     pre=wrap("PUSHB[0] 0; SZP2[];")), 6),
            ('ZP1_when_point5計上なし',
             glyph(WHEN, block=wrap("PUSHB[0] 5; SHP[1];"),
                   pre=wrap("PUSHB[0] 1; SZP2[];")), 0)]:
        r = fullpath.compile_source(src)
        check(f"twilight: {name}",
              r.codes == []
              and r.resource.get('twilight') == want_twilight,
              f"({r.codes}, {r.resource.get('twilight')})")

    # --- Modify ソース経路でも同じ分類 ---
    import modify_proto as mp  # noqa: E402
    import source as srcmod  # noqa: E402
    dejavu = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    mal = ('VerticalPair.Leftmost.AlignToGrid(); '
           'Baseline.AlignToGrid();')
    with tempfile.TemporaryDirectory() as td:
        for name, block, want_ok in [
                ('Modify_when間均衡', SHP2, True),
                ('Modify_when間リーク', SHP1, False)]:
            text = (f'glyph("H") {{ {S2} {WHEN} {block} '
                    f'{mal} }}')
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
            # 以下3件は compiler35 時点 TH115 (生成なし)
            # から受理化し生成が通る是正そのもの。
            ('when間均衡', glyph(WHEN), '4c8eaa1428e224af'),
            ('stab間均衡',
             f'unsafe(AllowCorruptor) {glyph(STAB)}',
             'c8f7a8bdb7f6ddf3'),
            # compose間均衡のピンは compiler131 系統E で
            # 追随した: 旧ピンは compose グリフが単純な
            # プレースホルダ矩形として出力される仕様違反形
            # (5.5.6) を固定していた。新出力は複合レコード
            # (成分 B@(0,0)、命令列保持) であることを統合
            # 担当が読み戻して確認済み。期待の緩和ではない。
            ('compose間均衡',
             f'glyph("A") {{ {S2} {COMP} {SHP2} }} '
             f'glyph("B") {{ {ALIGN} }}',
             '1875dabb7d6dc44f'),
            # 以下4件は分類不変で compiler35 時点ハッシュ
            # と一致する (when が第一ブロック前と全 asm
            # 後で同一ハッシュなのは Phase 順序の裏付け)。
            ('phase文なし不変',
             f'glyph("A") {{ {S2} {SHP2} {ALIGN} }}',
             'e5ade0b7d8ad0b2c'),
            ('when第一ブロック前不変',
             f'glyph("A") {{ {WHEN} {SHP1} {ALIGN} }}',
             '8d34eceb541efad0'),
            ('when全asm後不変',
             f'glyph("A") {{ {SHP1} {WHEN} {ALIGN} }}',
             '8d34eceb541efad0'),
            ('stab全asm後不変',
             f'unsafe(AllowCorruptor) glyph("A") '
             f'{{ {SHP1} {STAB} {ALIGN} }}',
             'cc63a76de7bd4a50')]:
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
