#!/usr/bin/env python3
"""compiler41: K05 残FAIL縮小 (系統A)。

残FAIL「動的点番号と証明できない RP 間接参照の Zone 0
計上」のうち、証明可能な部分集合を是正した。

仕様 3.2.2節3項(b)・5.2節3項は Zone 0 算入を「Zone
レジスタが定数 0 かつ非負の定数ポイント番号」の場合に
定め、動的な点番号の超過は 7.2節9項の未定義動作とする。
是正前の実測では、上界が証明できる動的点番号でも計上 0
で受理されていた: MIN(MPPEM, 5) を Zone 0 点とする GC、
比較・ODD・AND の結果 (0/1) を点とする形、IF 両枝で
5/7 の点番号・RP1、MIN クランプ値を SRP1 した後の
SHP[1] はいずれも twilight 計上 0 で、実行時に点 5 等へ
着地すると確保されていない Zone 0 点への範囲外アクセス
になる。あわせて prep 入口 (VM 初期 GS、Modify
keep-append では GS_INIT) と直接 asm 関数の入口
(RestoreDefaultGS) は仕様 5.2節の初期状態どおり
RP0/RP1/RP2 = 0 が証明できるのに、入口 RP は文脈によらず
未知とされていたため、prep/fn 入口の SHP[1] (ZP0=0) も
計上 0 だった。glyph 入口は Phase 1/2 幾何が MDAP/
MDRP/MIRP で RP を設定し得るため未知のままである。

是正: asm 抽象解析へ定数スタックと平行な上界スタックを
追加し (MIN/MAX・比較・AND/OR/NOT/ODD/EVEN・符号条件
付き ADD/SUB・MUL 0・FLOOR/CEILING・IF 合流の最大値・
DUP/SWAP/ROLL/CINDEX/MINDEX の伝播)、RP 成分を定数 /
('le', 上界) / 未知の3値にしてブロック間・言語 if 合流・
関数要約 (may 合流含む) へ配線した。Zone 0 計上は定数
点に加え上界でも数える。上界のみの要求は 65,535 で
頭打ちとし TH109 にしない (TH109 は静的確定した定数
要求に対する診断で、動的超過は 7.2節9項の未定義動作
範囲のため、拒否は新たな誤拒否になる)。上界はループ/
デルタ回数・WS スロット・Zone レジスタの証明には使わ
ない (有界 SLOOP/DELTAP は従来どおり TH115、有界 WS
スロットは動的スロットのまま、SZP の有界値は未知
ゾーンとして安全側に計上する)。入口状態は文脈別にし、
証明できる prep/fn 入口は RP=(0,0,0)、glyph 入口は
RP 未知のままである。入口状態の仮定は増えていない。

生成バイト変化は、上界/入口 RP で Zone 0 要求が正に
なる形の maxp.maxTwilightPoints (とチェックサム) のみ。
分類不変形 (単独 SHP1・Align のみ・ZP=1 の GC・Modify
既定 SHP1) は compiler40 のハッシュ一致で固定する。

残FAIL: 上界の証明できない動的点番号 (MPPEM そのもの、
ABS・負定数 ADD の巻き戻り形・片方無界の MAX 等) と
証明できない RP 間接参照 (glyph 入口 RP、glyph の
片枝のみ SRP 合流等) の Zone 0 計上、上界が 65,534 を
超える形の頭打ち分、入口依存の単独 raw、入口未証明
経路の単独ブロック、SROUND下/同点 ODD・EVEN (個数)、
ROUND/NROUND 由来個数、非 exact MUL/DIV、証明不能
推移呼出 may 合流、到達不能入れ子ブロック入口証明、
型証明不能 WS[]、保持上限超過。tz_* と注釈なし素通り
は現裁定どおり FAIL 維持。失敗は FAIL 明示・非0終了。

compiler76 追記: 上記残FAILのうち「上界が 65,534 を
超える形の頭打ち分」は閉じ、TH109 となった (本
ファイルの頭打ち固定1件を更新)。
compiler77 追記: 上記残FAILのうち直接参照の負・無界・
下界未証明 (負上界・無界 MPPEM・MAX 片方無界・
MIN(MPPEM,5)-1 の負側) は閉じ、TH109 となった (本
ファイルの該当固定4件を更新。RP 間接参照は残FAIL)。
compiler78 追記: RP 間接参照の未知・片枝合流も閉じ、
TH109 となった (本ファイルの該当固定3件を更新:
glyph 入口 RP1 未知、glyph 片枝のみ SRP1=5、Modify
glyph 入口 RP1 未知)。
"""
from __future__ import annotations

import hashlib
import io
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
SHP1 = ('unsafe(AllowStackGlitch) { asm { PUSHB[0] 0; '
        'SHP[1]; } }')
F_FN = ('fn f() -> int { unsafe(AllowStackGlitch) '
        '{ asm { ROFF[]; } } return 1; } ')


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def probe(asm: str):
    r = fullpath.compile_source(
        f'glyph("A") {{ unsafe(AllowStackGlitch) '
        f'{{ asm {{ {asm} }} }} {ALIGN} }}')
    maxp = None
    if r.font_bytes:
        maxp = TTFont(io.BytesIO(r.font_bytes))[
            'maxp'].maxTwilightPoints
    return r, maxp


def expect_twilight(name: str, asm: str, want: int) -> None:
    r, maxp = probe(asm)
    check(name,
          r.codes == [] and r.resource.get('twilight') == want
          and maxp == want,
          f"({r.codes}, resource={r.resource.get('twilight')}, "
          f"maxp={maxp})")


def expect_src(name: str, src: str, want: int) -> None:
    r = fullpath.compile_source(src)
    check(name,
          r.codes == [] and r.resource.get('twilight') == want,
          f"({r.codes}, resource={r.resource.get('twilight')})")


def main() -> int:
    # --- 上界が証明できる動的点番号 (是正前は全て計上 0) ---
    for name, asm, want in [
            ('MINクランプ GC 点<=5',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHB[0] 5; MIN[]; '
             'GC[0]; POP[];', 6),
            ('MAX/MINクランプ GC 点<=5',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHB[0] 0; MAX[]; '
             'PUSHB[0] 5; MIN[]; GC[0]; POP[];', 6),
            ('EQ結果 GC 点<=1',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHB[0] 3; EQ[]; '
             'GC[0]; POP[];', 2),
            ('ODD結果 GC 点<=1',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; ODD[]; GC[0]; '
             'POP[];', 2),
            ('AND結果 GC 点<=1',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHB[0] 1; AND[]; '
             'GC[0]; POP[];', 2),
            ('NOT結果 GC 点<=1',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; NOT[]; GC[0]; '
             'POP[];', 2),
            ('MUL 0 GC 点=0',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHB[0] 0; MUL[]; '
             'GC[0]; POP[];', 1),
            ('有界+2 ADD GC 点<=7',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHB[0] 5; MIN[]; '
             'PUSHB[0] 2; ADD[]; GC[0]; POP[];', 8),
            ('有界-(-2) SUB GC 点<=7',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHB[0] 5; MIN[]; '
             'PUSHB[0] 2; NEG[]; SUB[]; GC[0]; POP[];', 8),
            ('MAX両有界 GC 点<=9',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHB[0] 5; MIN[]; '
             'MPPEM[]; PUSHB[0] 9; MIN[]; MAX[]; GC[0]; '
             'POP[];', 10),
            ('FLOOR有界 GC 点<=320',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHW[0] 320; '
             'MIN[]; FLOOR[]; GC[0]; POP[];', 321),
            ('DUP有界 GC',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHB[0] 5; MIN[]; '
             'DUP[]; GC[0]; POP[]; GC[0]; POP[];', 6),
            ('CINDEX有界 GC',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHB[0] 5; MIN[]; '
             'PUSHB[0] 1; CINDEX[]; GC[0]; POP[]; POP[];', 6),
            ('MINDEX有界 GC',
             'PUSHB[0] 0; SZP2[]; PUSHB[0] 9; MPPEM[]; '
             'PUSHB[0] 5; MIN[]; PUSHB[0] 1; MINDEX[]; '
             'GC[0]; POP[]; POP[];', 6),
            ('IF合流 点5/7 GC',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; IF[]; PUSHB[0] 5; '
             'ELSE[]; PUSHB[0] 7; EIF[]; GC[0]; POP[];', 8),
            ('FLIPRGON有界上限',
             'PUSHB[0] 0; SZP0[]; PUSHB[0] 3; MPPEM[]; '
             'PUSHB[0] 5; MIN[]; FLIPRGON[];', 6),
            ('DELTAP有界pt',
             'PUSHB[0] 0; SZP0[]; PUSHB[0] 1; MPPEM[]; '
             'PUSHB[0] 5; MIN[]; PUSHB[0] 1; DELTAP1[];', 6),
            ('SHP有界点 ZP2=0',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHB[0] 5; MIN[]; '
             'SHP[1];', 6),
            ('SWAP有界 GC',
             'PUSHB[0] 0; SZP2[]; PUSHB[0] 9; MPPEM[]; '
             'PUSHB[0] 5; MIN[]; SWAP[]; POP[]; GC[0]; '
             'POP[];', 6),
            # compiler43 追随: CEILING上界は xhi+63 でなく
            # ceil64(xhi) へ厳密化 (320 -> 点<=320)。
            ('CEILING有界 GC 点<=320',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHW[0] 320; '
             'MIN[]; CEILING[]; GC[0]; POP[];', 321),
            ('SHPIX有界点 ZP2=0',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHB[0] 5; MIN[]; '
             'PUSHB[0] 64; SHPIX[];', 6),
            ('BYTE MIN有界 GC',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHB[0] 5; '
             'BYTE 0x8c, 0x46, 0x21;', 6),
            # 未知ゾーン (有界 SZP 値はゾーン証明に使わない)
            # でも安全側に計上する。
            ('未知ゾーン有界 GC',
             'MPPEM[]; PUSHB[0] 1; MIN[]; SZP2[]; MPPEM[]; '
             'PUSHB[0] 5; MIN[]; GC[0]; POP[];', 6),
    ]:
        expect_twilight(f"有界点: {name}", asm, want)

    # --- RP 上界の伝播 ---
    for name, asm, want in [
            ('SRP1有界 SHP[1]',
             'MPPEM[]; PUSHB[0] 5; MIN[]; SRP1[]; '
             'PUSHB[0] 0; SZP0[]; PUSHB[0] 0; SHP[1];', 6),
            ('IF合流 RP1=5/7 SHP[1]',
             'MPPEM[]; IF[]; PUSHB[0] 5; SRP1[]; ELSE[]; '
             'PUSHB[0] 7; SRP1[]; EIF[]; PUSHB[0] 0; SZP0[]; '
             'PUSHB[0] 0; SHP[1];', 8),
            ('MDAP有界点 RP1設定',
             'PUSHB[0] 0; SZP0[]; MPPEM[]; PUSHB[0] 5; MIN[]; '
             'MDAP[0]; PUSHB[0] 0; SHP[1];', 6),
    ]:
        expect_twilight(f"RP上界: {name}", asm, want)
    expect_twilight(
        "RP上界: ALIGNRP有界点+RP0上界",
        'MPPEM[]; PUSHB[0] 7; MIN[]; SRP0[]; PUSHB[0] 0; '
        'SZPS[]; MPPEM[]; PUSHB[0] 5; MIN[]; ALIGNRP[];', 8)
    expect_src(
        "RP上界: ブロック跨ぎ SRP1有界",
        'glyph("A") { unsafe(AllowStackGlitch) { asm { '
        'MPPEM[]; PUSHB[0] 5; MIN[]; SRP1[]; } } '
        'unsafe(AllowStackGlitch) { asm { PUSHB[0] 0; SZP0[]; '
        'PUSHB[0] 0; SHP[1]; } } ' + ALIGN + ' }', 6)
    expect_src(
        "RP上界: 言語if合流 RP1=5/7",
        'glyph("A") { compute { var c: int = 1; '
        'if (c == 1) { unsafe(AllowStackGlitch) '
        '{ asm { PUSHB[0] 5; SRP1[]; } } } '
        'else { unsafe(AllowStackGlitch) '
        '{ asm { PUSHB[0] 7; SRP1[]; } } } } '
        'unsafe(AllowStackGlitch) { asm { PUSHB[0] 0; SZP0[]; '
        'PUSHB[0] 0; SHP[1]; } } ' + ALIGN + ' }', 8)
    # 条件付き may 呼出は RP 上界 5 を保持し、常時リセット
    # 証明のある呼出は RP1=0 に確定する。
    pre = ('unsafe(AllowStackGlitch) { asm { PUSHB[0] 5; '
           'SRP1[]; } } ')
    post = ('unsafe(AllowStackGlitch) { asm { PUSHB[0] 0; '
            'SZP0[]; PUSHB[0] 0; SHP[1]; } } ')
    expect_src(
        "RP上界: 条件付きmay呼出後も上界5",
        f'fpgm {{ {F_FN} fn g(c: int) -> int '
        '{ if (c == 1) { return f(); } return 2; } } '
        f'glyph("A") {{ {pre} compute '
        f'{{ var z: int = g(1); }} {post} {ALIGN} }}', 6)
    expect_src(
        "RP上界: 常時リセット呼出後はRP1=0",
        f'fpgm {{ {F_FN} fn g() -> int {{ return f(); }} }} '
        f'glyph("A") {{ {pre} compute '
        f'{{ var z: int = g(); }} {post} {ALIGN} }}', 1)

    # --- 入口 RP 証明 (prep/fn は 0、glyph は未知) ---
    expect_src(
        "入口RP: prep入口 RP1=0",
        'prep { unsafe(AllowStackGlitch) { asm { PUSHB[0] 0; '
        'SZP0[]; PUSHB[0] 0; SZP2[]; PUSHB[0] 0; SHP[1]; } } } '
        f'glyph("A") {{ {ALIGN} }}', 1)
    expect_src(
        "入口RP: fn入口 RP1=0",
        'fpgm { fn f() -> int { unsafe(AllowStackGlitch) '
        '{ asm { PUSHB[0] 0; SZP0[]; PUSHB[0] 0; SHP[1]; } } '
        'return 1; } } glyph("A") { compute '
        f'{{ var y: int = f(); }} {ALIGN} }}', 1)
    expect_src(
        "入口RP: prep片枝SRP1=5は上界5",
        'prep { unsafe(AllowStackGlitch) { asm { MPPEM[]; '
        'IF[]; PUSHB[0] 5; SRP1[]; EIF[]; PUSHB[0] 0; SZP0[]; '
        'PUSHB[0] 0; SZP2[]; PUSHB[0] 0; SHP[1]; } } } '
        f'glyph("A") {{ {ALIGN} }}', 6)
    # compiler78: 未知 RP 間接参照は TH109 (旧期待受理は
    # 残FAIL固定)。
    for name, asm in [
            ('glyph入口 RP1未知',
             'PUSHB[0] 0; SZP0[]; PUSHB[0] 0; SHP[1];'),
            ('glyph片枝のみSRP1=5',
             'MPPEM[]; IF[]; PUSHB[0] 5; SRP1[]; EIF[]; '
             'PUSHB[0] 0; SZP0[]; PUSHB[0] 0; SHP[1];'),
    ]:
        r, _maxp = probe(asm)
        check(f"compiler78: {name} は TH109",
              r.codes == ['TH109'] and not r.font_bytes,
              f"({r.codes}, resource={r.resource.get('twilight')})")

    # --- 非計上・残FAIL・上界の非証明範囲 ---
    for name, asm, want in [
            ('ZP=1有界 GCは非計上',
             'MPPEM[]; PUSHB[0] 5; MIN[]; GC[0]; POP[];', 0),
            # compiler43 追随: MPPEM>=0 のため両形とも
            # 計上される (旧期待 0 は安全側でない既存受理。
            # 下界なし残FAILは MPS 版で compiler43 が固定)。
            ('compiler43: MIN(MPPEM,5) ABSは計上',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHB[0] 5; MIN[]; '
             'ABS[]; GC[0]; POP[];', 6),
    ]:
        expect_twilight(f"非計上/残FAIL: {name}", asm, want)
    # compiler77 で直接参照の負・無界・下界未証明残FAILを
    # 閉じた: 区間が [0, 65,534] 内と証明できない Zone 0
    # 直接参照は TH109 になる (旧期待の変更はこの4件のみ。
    # MIN(MPPEM,5)-1 は上界計上 5 点のまま下界 -1 で
    # TH109。詳細は test_compiler77_k05b.py)。
    for name, asm, want in [
            ('負上界 MIN(x,-1) GC',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHB[0] 1; NEG[]; '
             'MIN[]; GC[0]; POP[];', 0),
            ('無界MPPEM GC',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; GC[0]; POP[];', 0),
            ('MIN(MPPEM,5)-1 GC (下界-1)',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHB[0] 5; MIN[]; '
             'PUSHB[0] 1; NEG[]; ADD[]; GC[0]; POP[];', 5),
            ('MAX片方無界 GC',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHB[0] 5; MIN[]; '
             'MPPEM[]; MAX[]; GC[0]; POP[];', 0),
    ]:
        r, _maxp = probe(asm)
        check(f"compiler77: {name} は TH109",
              r.codes == ['TH109'] and not r.font_bytes
              and r.resource.get('twilight') == want,
              f"({r.codes}, resource={r.resource.get('twilight')})")

    # compiler76 で頭打ち残FAILを閉じた: 上界 65,534 超の
    # 有界動的 Zone 0 点は 65,535 点で頭打ち受理されず
    # TH109 になる (旧期待の変更はこの1件のみ。詳細は
    # test_compiler76_k05b.py)。
    r, _maxp = probe(
        'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHW[0] 32767; '
        'PUSHW[0] 32767; ADD[]; PUSHW[0] 4466; ADD[]; '
        'MIN[]; GC[0]; POP[];')
    check("compiler76: 上界70000 GC は TH109",
          r.codes == ['TH109'] and not r.font_bytes,
          f"({r.codes}, resource={r.resource.get('twilight')})")

    # 上界は回数・スロットを証明しない。
    r, _maxp = probe(
        'MPPEM[]; PUSHB[0] 2; MIN[]; SLOOP[]; '
        'PUSHB[1] 0, 0; SHP[1];')
    check("上界非証明: 有界SLOOPはTH115維持",
          r.codes == ['TH115'], f"({r.codes})")
    r, _maxp = probe(
        'PUSHB[0] 0; SZP0[]; PUSHB[2] 0, 5, 1; MPPEM[]; '
        'PUSHB[0] 1; MIN[]; DELTAP1[];')
    check("上界非証明: 有界DELTAP回数はTH115維持",
          r.codes == ['TH115'], f"({r.codes})")
    r, _maxp = probe(
        'MPPEM[]; PUSHB[0] 5; MIN[]; PUSHB[0] 0; WS[];')
    check("上界非証明: 有界WSスロットは動的のまま",
          r.codes == []
          and r.resource.get('asm_ws_dynamic') == 1,
          f"({r.codes}, {r.resource.get('asm_ws_dynamic')})")

    # --- Modify ソース経路 ---
    font_in = mp.open_input(DEJAVU)
    prog = srcmod.program_from_source(
        font_in,
        'prep { unsafe(AllowStackGlitch) { asm { PUSHB[0] 0; '
        'SZP0[]; PUSHB[0] 0; SZP2[]; PUSHB[0] 0; SHP[1]; } } } '
        f'glyph("H") {{ {MALIGN} }}', mp.ModifyConfig())
    check("Modify: prep入口RP1=0で要求1",
          prog.max_twilight == 1, f"({prog.max_twilight})")
    # compiler78: Modify でも glyph 入口 RP1 未知は TH109
    # (旧期待 要求0受理は残FAIL固定)。
    code = None
    try:
        srcmod.program_from_source(
            font_in,
            'glyph("H") { unsafe(AllowStackGlitch) { asm { '
            'PUSHB[0] 0; SZP0[]; PUSHB[0] 0; SHP[1]; } } '
            f'{MALIGN} }}', mp.ModifyConfig())
    except Exception as e:  # noqa: BLE001
        code = getattr(e, 'code', None)
    check("compiler78: Modify glyph入口RP1未知は TH109",
          code == 'TH109', f"({code})")
    with tempfile.TemporaryDirectory() as td:
        out = str(Path(td) / 'out.ttf')
        srcmod.modify_source(
            DEJAVU, out, mp.ModifyConfig(),
            'glyph("H") { unsafe(AllowStackGlitch) { asm { '
            'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHB[0] 100; '
            'MIN[]; GC[0]; POP[]; } } ' + MALIGN + ' }')
        got = TTFont(out)['maxp'].maxTwilightPoints
        check("Modify: 有界GC点<=100で maxTwilightPoints=101",
              got == 101, f"({got}, 既存16)")

    # --- 分類不変形のハッシュ一致 (compiler40 ピン) ---
    r = fullpath.compile_source(f'glyph("A") {{ {SHP1} {ALIGN} }}')
    got = hashlib.sha256(r.font_bytes or b'').hexdigest()
    check("font_bytes: Standalone単独SHP1不変",
          r.codes == [] and got.startswith('a3b67c187929913b'),
          f"({r.codes}, {got[:12]}…)")
    r = fullpath.compile_source(f'glyph("A") {{ {ALIGN} }}')
    got = hashlib.sha256(r.font_bytes or b'').hexdigest()
    check("font_bytes: Standalone Alignのみ不変",
          r.codes == [] and got.startswith('9d2643200f39f2b7'),
          f"({r.codes}, {got[:12]}…)")
    r, _maxp = probe('PUSHB[0] 5; GC[0]; POP[];')
    got = hashlib.sha256(r.font_bytes or b'').hexdigest()
    check("font_bytes: ZP=1 GC不変",
          r.codes == [] and got.startswith('51dd492be1a4b661'),
          f"({r.codes}, {got[:12]}…)")
    with tempfile.TemporaryDirectory() as td:
        out = str(Path(td) / 'out.ttf')
        srcmod.modify_source(
            DEJAVU, out, mp.ModifyConfig(),
            f'glyph("H") {{ {SHP1} {MALIGN} }}')
        got = hashlib.sha256(Path(out).read_bytes()).hexdigest()
        check("Modify既定SHP1: 出力バイト不変",
              got.startswith('53c105f0ba31503a'),
              f"({got[:12]}…)")

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
