#!/usr/bin/env python3
"""compiler38: K05 残FAIL縮小 (系統A)。

入口 loop/入口丸め依存の単独ブロックを、生成経路ごとに
入口 GS 証明を分けて是正した。

- Standalone は全文脈 (glyph/prep/fn) で入口
  loop=1/ZP=[1,1,1]/round=RTG が証明できる (VM 初期 GS、
  prep 末尾 RestoreDefaultGS、直接 asm 関数の入口復元。
  仕様5.2初期状態)。従来は丸め成分だけ未知で、単独
  ODD/EVEN 均衡形を一律 TH115 にしていた。
- Modify はコンポーネントモードで証明範囲が変わる。
  fn 入口は生成 FDEF の入口復元、prep 入口は replace
  (VM 初期 GS) / keep-append (GS_INIT)、glyph 入口は
  keep-append (GS_INIT) / replace over 証明済み prep
  出口で証明できる。保持既存 prep の出口は証明できず、
  その上の glyph 入口は loop/ZP/丸めとも未知である。
  従来は loop/ZP を無条件に INIT としていたため、
  prep keep + glyph replace の単独 SHP 1点形を受理して
  いた (保持 prep が loop=2 を残せば実行時リークする
  安全側でない受理)。本弾で TH115 へ是正した。
- あわせて Modify 生成のソース直接 asm 関数入口/出口と
  prep 末尾に RestoreDefaultGS が出ていなかった欠落を
  是正した (仕様5.5.3節8項・5.5.4節)。従来は呼出先
  asm の ROFF/SLOOP が呼出元へ漏れる形を、出口復元を
  前提とする解析が受理していた。直接 Program API の
  raw 関数/prep は出力指定そのもの (呼出側 GS を使う
  場合がある) なので復元を足さず、従来バイトのまま。
- tsc raw 列の入口は従来どおり未知 (入口復元のない
  生成経路と共有するため)。単独 raw は MayLeakAsm の
  まま安全側に倒れる。

生成バイト: 分類不変形 (単独 SHP 1点・RTG ブロック後
ODD・Modify 既定 SHP 1点) は compiler37 時点ハッシュと
一致する。変化は受理化そのものと、Modify 直接 asm
関数/prep への復元列42バイト挿入のみである。

残FAIL (本テストでは固定しない): SROUND 下/同点
ODD・EVEN、ROUND/NROUND、非 exact MUL/DIV、証明不能
推移呼出の may 合流、到達不能入れ子ブロック入口証明、
動的点番号 Zone 0 計上、型証明不能 WS[]、保持上限
超過、単独 raw の入口依存。tz_* と注釈なし素通りは
現裁定どおり FAIL 維持。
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
import modify_proto as mp  # noqa: E402
import source as srcmod  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
ALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid();')
MALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
          'Baseline.AlignToGrid();')
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def codes(src):
    return fullpath.compile_source(src).codes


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
ROFF = wrap("ROFF[];")
F = f'fn f() -> int {{ {ROFF} return 1; }} '
GM = ('fn g() -> int { var a: int = 1; '
      'if (a == 1) { return f(); } return 2; } ')
WHEN = ('when (ppem) { in 9..12 => '
        'Baseline.ShiftY(0.5.px); }')


def modify(src, modes=None):
    cfg = mp.ModifyConfig(components=modes or {})
    with tempfile.TemporaryDirectory() as td:
        out = str(Path(td) / 'out.ttf')
        try:
            srcmod.modify_source(DEJAVU, out, cfg, src)
        except Exception as e:  # noqa: BLE001
            return False, f'{type(e).__name__}: {e}', None
        return True, '', TTFont(out)


def main() -> int:
    # --- Standalone: 入口 RTG 証明で受理化 ---
    for name, src in [
            ('glyph単独ODD', f'glyph("A") {{ {ODD} {ALIGN} }}'),
            ('glyph単独EVEN',
             f'glyph("A") {{ {EVEN} {ALIGN} }}'),
            ('prep単独ODD',
             f'prep {{ {ODD_PREP} }} glyph("A") {{ {ALIGN} }}'),
            ('fn単独ODD',
             f'fpgm {{ fn h() -> int {{ {ODD} return 1; }} }} '
             f'glyph("A") {{ compute {{ var z: int = h(); }} '
             f'{ALIGN} }}'),
            ('ShiftのみODD',
             f'glyph("A") {{ Baseline.ShiftY(0.5.px); '
             f'{ODD} {ALIGN} }}'),
            ('条件付き呼出後ODD',
             f'fpgm {{ {F} }} glyph("A") {{ compute '
             f'{{ var a: int = 1; '
             f'if (a == 1) {{ var y: int = f(); }} }} '
             f'{ODD} {ALIGN} }}'),
            ('may推移呼出後ODD',
             f'fpgm {{ {F} {GM} }} glyph("A") {{ compute '
             f'{{ var y: int = g(); }} {ODD} {ALIGN} }}'),
            ('純粋呼出後ODD',
             'fpgm { fn p() -> int { return 1; } } '
             f'glyph("A") {{ compute '
             f'{{ var y: int = p(); }} {ODD} {ALIGN} }}'),
            ('else内ODD',
             f'glyph("A") {{ compute {{ var a: int = 1; '
             f'if (a == 1) {{ var y: int = 2; }} '
             f'else {{ {ODD} }} }} {ALIGN} }}'),
            ('while本体内ODD',
             f'glyph("A") {{ compute {{ var a: int = 1; '
             f'while (a < 3) {{ {ODD} a = a + 1; }} }} '
             f'{ALIGN} }}'),
            ('when後ODD',
             f'glyph("A") {{ {WHEN} {ODD} {ALIGN} }}'),
            ('別グリフODD',
             f'glyph("A") {{ {ALIGN} }} '
             f'glyph("B") {{ {ODD} {ALIGN} }}'),
            ('prepROFF後glyphODD',
             f'prep {{ {ROFF} }} glyph("A") '
             f'{{ {ODD} {ALIGN} }}'),
            ('呼出先ROFFでも出口RTG',
             f'fpgm {{ {F} }} glyph("A") {{ compute '
             f'{{ var y: int = f(); }} {ODD} {ALIGN} }}')]:
        check(f"入口証明: {name}", codes(src) == [],
              f"({codes(src)})")

    # --- Standalone: 証明できない形は TH115 維持 ---
    for name, src in [
            ('return後ODD',
             f'fpgm {{ fn h() -> int '
             f'{{ return 1; {ODD} }} }} glyph("A") '
             f'{{ compute {{ var z: int = h(); }} '
             f'{ALIGN} }}'),
            ('ROFFブロック後ODDリーク',
             f'glyph("A") {{ {ROFF} {ODD} {ALIGN} }}'),
            ('SROUNDブロック後ODD',
             f'glyph("A") '
             f'{{ {wrap("PUSHB[0] 64; SROUND[];")} '
             f'{ODD} {ALIGN} }}'),
            ('RTG同点ODD',
             f'glyph("A") {{ {wrap("PUSHB[0] 32; ODD[]; PUSHB[0] 1; ADD[]; SLOOP[]; PUSHB[0] 0; SHP[1];")} {ALIGN} }}'),
            ('while内ODD後ROFF',
             f'glyph("A") {{ compute {{ var a: int = 1; '
             f'while (a < 3) {{ {ODD} {ROFF} '
             f'a = a + 1; }} }} {ALIGN} }}')]:
        check(f"TH115維持: {name}", codes(src) == ['TH115'],
              f"({codes(src)})")

    # --- Modify: モード別入口証明 ---
    glyph_odd = f'glyph("H") {{ {ODD} {MALIGN} }}'
    glyph_shp = f'glyph("H") {{ {SHP1} {MALIGN} }}'
    prep_odd = f'prep {{ {ODD_PREP} }} glyph("H") {{ {MALIGN} }}'
    fn_odd = (f'fpgm {{ fn h() -> int {{ {ODD} return 1; }} }} '
              f'glyph("H") {{ compute {{ var z: int = h(); }} '
              f'{MALIGN} }}')
    for name, src, modes, want_ok in [
            ('既定glyphODD', glyph_odd, {}, True),
            ('既定glyphSHP1', glyph_shp, {}, True),
            ('既定prepODD', prep_odd, {}, True),
            ('既定fnODD', fn_odd, {}, True),
            # 保持既存 prep の出口は証明できない。
            ('prepKeep_glyphReplace_ODD', glyph_odd,
             {'prep': 'keep', 'glyph_instr': 'replace'}, False),
            ('prepKeep_glyphReplace_SHP1', glyph_shp,
             {'prep': 'keep', 'glyph_instr': 'replace'}, False),
            ('prepKeep_fnODD', fn_odd,
             {'prep': 'keep', 'glyph_instr': 'replace'}, True),
            ('prepKeep_prepODD', prep_odd,
             {'prep': 'keep'}, False),
            # glyph replace のみ: 生成 prep が空なら GS_INIT が
            # 出ず既存 prep 出口が残るため証明できない。
            ('glyphReplaceのみODD', glyph_odd,
             {'glyph_instr': 'replace'}, False),
            ('glyphReplaceのみSHP1', glyph_shp,
             {'glyph_instr': 'replace'}, False),
            # ソース prep があれば GS_INIT + True# prep 経由で
            # 証明できる。
            ('glyphReplace_prep宣言ありODD',
             f'prep {{ var q: int = 1; }} {glyph_odd}',
             {'glyph_instr': 'replace'}, True),
            ('prepReplace_glyphReplace_ODD', glyph_odd,
             {'prep': 'replace', 'glyph_instr': 'replace'},
             True),
            ('prepReplace_glyphReplace_SHP1', glyph_shp,
             {'prep': 'replace', 'glyph_instr': 'replace'},
             True),
            # 未知入口でも Shift は loop/ZP のみ証明し、
            # 直接 asm 呼出は全成分を証明する。条件付き呼出は
            # 未知入口と合流して証明できない。未知入口Shift後
            # SHP1はcompiler83で入口RP未知のゾーン1間接参照
            # としてTH025拒否へ是正された (本弾対象の期待追随、
            # 緩和ではない)。
            ('未知入口Shift後SHP1',
             f'glyph("H") {{ Baseline.ShiftY(0.5.px); '
             f'{SHP1} {MALIGN} }}',
             {'prep': 'keep', 'glyph_instr': 'replace'}, False),
            ('未知入口Shift後ODD',
             f'glyph("H") {{ Baseline.ShiftY(0.5.px); '
             f'{ODD} {MALIGN} }}',
             {'prep': 'keep', 'glyph_instr': 'replace'}, False),
            ('未知入口直接呼出後ODD',
             f'fpgm {{ {F} }} glyph("H") {{ compute '
             f'{{ var y: int = f(); }} {ODD} {MALIGN} }}',
             {'prep': 'keep', 'glyph_instr': 'replace'}, True),
            ('未知入口条件付き呼出後ODD',
             f'fpgm {{ {F} }} glyph("H") {{ compute '
             f'{{ var a: int = 1; '
             f'if (a == 1) {{ var y: int = f(); }} }} '
             f'{ODD} {MALIGN} }}',
             {'prep': 'keep', 'glyph_instr': 'replace'}, False),
            ('呼出先ROFFでも出口RTG',
             f'fpgm {{ {F} }} glyph("H") {{ compute '
             f'{{ var y: int = f(); }} {ODD} {MALIGN} }}',
             {}, True),
            ('prepROFF後glyphODD',
             f'prep {{ {ROFF} }} glyph("H") '
             f'{{ {ODD} {MALIGN} }}',
             {'glyph_instr': 'replace'}, True)]:
        ok, detail, _font = modify(src, modes)
        check(f"Modify: {name}",
              ok == want_ok
              and (want_ok or 'TH115' in detail
                   or (name == '未知入口Shift後SHP1'
                       and 'TH025' in detail)),
              f"({detail})")

    # --- Modify 生成: 復元列の挿入 ---
    ok, detail, font = modify(
        f'fpgm {{ {F} }} glyph("H") {{ compute '
        f'{{ var y: int = f(); }} {ODD} {MALIGN} }}')
    bc = font['fpgm'].program.getBytecode() if ok else b''
    check("Modify生成: asm関数入口/出口復元",
          ok and bc.count(mp.GS_INIT) == 2,
          f"({detail}, count={bc.count(mp.GS_INIT)})")
    ok, detail, font = modify(
        f'prep {{ {ROFF} }} glyph("H") {{ {MALIGN} }}',
        {'prep': 'replace'})
    bc = font['prep'].program.getBytecode() if ok else b''
    check("Modify生成: prep末尾復元",
          ok and bc == bytes([0x7A]) + mp.GS_INIT,
          f"({detail}, len={len(bc)})")

    # --- 生成バイト (変化形と不変形) ---
    for name, src, digest in [
            # 以下3件は compiler37 時点 TH115 (生成なし)
            # から受理化し生成が通る是正そのもの。
            ('単独ODD', f'glyph("A") {{ {ODD} {ALIGN} }}',
             '05ce03fc56a0bc1f'),
            ('prep単独ODD',
             f'prep {{ {ODD_PREP} }} glyph("A") {{ {ALIGN} }}',
             '17c3a792aba6047c'),
            ('fn単独ODD',
             f'fpgm {{ fn h() -> int {{ {ODD} return 1; }} }} '
             f'glyph("A") {{ compute {{ var z: int = h(); }} '
             f'{ALIGN} }}', 'a58d196f6648b121'),
            # 以下2件は分類不変で compiler37 時点ハッシュと
            # 一致する。
            ('単独SHP1不変', f'glyph("A") {{ {SHP1} {ALIGN} }}',
             'a3b67c187929913b'),
            ('RTGブロックODD不変',
             f'glyph("A") {{ {wrap("RTG[];")} {ODD} '
             f'{ALIGN} }}', '41a41b935054fbc0')]:
        r = fullpath.compile_source(src)
        got = hashlib.sha256(r.font_bytes or b'').hexdigest()
        check(f"font_bytes: {name}",
              r.codes == [] and got.startswith(digest),
              f"({r.codes}, {got[:12]}…)")
    ok, detail, font = modify(glyph_shp)
    bc = font['glyf']['H'].program.getBytecode() if ok else b''
    got = hashlib.sha256(bc).hexdigest()
    # compiler39 追随: SHP1 は Phase 3 直接 asm グリフのため、
    # Phase 3 末尾 RestoreDefaultGS 42バイト挿入 (仕様5.3節
    # 3項(ii) の欠落是正) で命令列が変わる。分類は不変。
    check("Modify生成: 既定SHP1命令列 (compiler39復元挿入後)",
          ok and got.startswith('36355e63d8f19f02'),
          f"({detail}, {got[:12]}…)")

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
