#!/usr/bin/env python3
"""compiler40: K05 残FAIL縮小 (系統A)。

Zone 0 (twilight) 計上・出力の欠落を是正した。残FAIL
「動的点番号 Zone 0 計上」の調査で、動的でない定数点番号
でも計上・出力が欠けている安全側でない既存受理が見つかった。

仕様 5.2節3項は Zone 0 直接参照 (ZP0: MDAP/MIAP/DELTAP/
FLIPPT/FLIPRGON/FLIPRGOFF/UTP/ALIGNPTS 第1ポップ/MD 第2
ポップ/ISECT 線分B、ZP1: MDRP/MIRP/MSIRP/ALIGNRP/ALIGNPTS
第2ポップ/MD 第1ポップ/SPVTL・SFVTL・SDPVTL 第2ポップ/
ISECT 線分A、ZP2: SHP/SHPIX/IP/GC/SCFS/SPVTL・SFVTL・
SDPVTL 第1ポップ/ISECT 移動点) と RP0/RP1/RP2 間接参照
(MDRP/MIRP/MSIRP/ALIGNRP の RP0、SHP[1]/SHC[1]/SHZ[1]/IP
の RP1、SHP[0]/SHC[0]/SHZ[0]/IP の RP2) の算入を規定し、
3.2.2節・5.2節は maxTwilightPoints への出力と 65,535 超過
の TH109 を、5.7.8節は Modify で既存値との大きい方を書く
ことを規定する。

是正前の実測: GC/SCFS/FLIPRGON/ALIGNPTS/MD/DELTAP/SPVTL/
ISECT の定数 Zone 0 点5は twilight 計上 0、ALIGNRP (ZP1)
・FLIPPT (ZP0) は一律 ZP2 扱いで計上 0 (逆に SZP2=0 では
過剰計上)、RP 間接参照は全て計上 0。さらに計上できていた
SHP 点5でも Standalone の maxp.maxTwilightPoints は 0
(fullfont 硬直)、Modify は解析値が Payload へ伝播せず
既存値 (DejaVu 16) のままで、点100の GC でも 16 だった。
Zone 0 点が確保されず実行時に範囲外アクセスになる。

是正: fullpath の asm 解析へ仕様表どおりの直接参照・RP
間接参照・RP 更新 (SRP 代入、MDAP/MIAP の RP0=RP1、
MDRP/MIRP/MSIRP の RP1=旧RP0・RP2=点・フラグ条件の RP0)
を入れ、ブロック間状態へ RP 成分を追加した (入口 RP は
Phase 1/2 幾何が設定し得るため仮定せず未知、
RestoreDefaultGS 後は SRP0/1/2=0 で証明、Shift は RP
不変)。命令フラグ (SHP[0/1]・SHC/SHZ・MDRP/MIRP bit4・
MSIRP[1]、BYTE 復号含む) を解析へ渡す。Standalone は
解析値を maxp へ書き、Modify ソース経路は Program.
max_twilight 経由で Payload へ伝播する。直接 Program API
は出力指定そのものなので既定 0 のまま、明示指定時のみ
反映する (不正値は TH073)。

生成バイト変化は、Zone 0 要求が正になる形の maxp.
maxTwilightPoints (とチェックサム) のみ。分類不変形
(Zone 0 参照なし・ZP=1 の GC・Modify 既定 SHP1) は
ハッシュ一致で固定する。TH109 境界は点 65,534 (要求
65,535) 受理・点 65,535 (要求 65,536) TH109。

残FAIL: 動的点番号 (MPPEM 由来等) と証明できない RP
間接参照 (入口 RP・片枝のみ SRP の合流等) の Zone 0
計上は未確定のまま (仕様 7.2節9項の未定義動作範囲)。
入口依存の単独 raw、入口未証明経路の単独ブロック、
SROUND下/同点 ODD・EVEN、ROUND/NROUND 由来個数、非 exact
MUL/DIV、証明不能推移呼出 may 合流、到達不能入れ子
ブロック入口証明、型証明不能 WS[]、保持上限超過。
tz_* と注釈なし素通りは現裁定どおり FAIL 維持。
maxZones は twilight=0 でも 2 のまま (仕様式の 1 に対する
安全側過剰で、分類不変バイトを変えないため残す)。
失敗は FAIL 明示・非0終了。

compiler77 追記: 上記残FAILのうち直接参照の動的点番号
(MPPEM 由来 GC) は閉じ、TH109 となった (本ファイルの
残FAIL固定1件を更新。RP 間接参照は残FAILのまま)。
compiler78 追記: RP 間接参照の未知・片枝合流も閉じ、
TH109 となった (本ファイルの該当固定4件を更新:
入口 RP1 未知の SHC[1]、初回 MDRP/MSIRP 自体が入口
RP0 未知を参照する形、IF 片枝のみ SRP1=5)。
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
import generate as gen  # noqa: E402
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


def main() -> int:
    # --- 直接参照: 仕様 5.2節3項の表どおり計上・出力 ---
    # 是正前は SHP/MDAP/UTP 以外すべて計上 0、maxp は常に 0。
    for name, asm in [
            ('SHP ZP2=0 点5',
             'PUSHB[0] 0; SZP2[]; PUSHB[0] 5; SHP[1];'),
            ('GC ZP2=0 点5',
             'PUSHB[0] 0; SZP2[]; PUSHB[0] 5; GC[0]; POP[];'),
            ('SCFS ZP2=0 点5',
             'PUSHB[0] 0; SZP2[]; PUSHB[0] 5; PUSHB[0] 64; '
             'SCFS[];'),
            ('SHPIX ZP2=0 点5',
             'PUSHB[0] 0; SZP2[]; PUSHB[0] 5; PUSHB[0] 64; '
             'SHPIX[];'),
            ('MDAP ZP0=0 点5',
             'PUSHB[0] 0; SZP0[]; PUSHB[0] 5; MDAP[0];'),
            ('MIAP ZP0=0 点5',
             'PUSHB[0] 0; SZP0[]; PUSHB[0] 5; PUSHB[0] 0; '
             'MIAP[0];'),
            ('UTP ZP0=0 点5',
             'PUSHB[0] 0; SZP0[]; PUSHB[0] 5; UTP[];'),
            ('FLIPPT ZP0=0 点5',
             'PUSHB[0] 0; SZP0[]; PUSHB[0] 5; FLIPPT[];'),
            ('FLIPRGON ZP0=0 3..5',
             'PUSHB[0] 0; SZP0[]; PUSHB[1] 3, 5; FLIPRGON[];'),
            ('FLIPRGOFF ZP0=0 3..5',
             'PUSHB[0] 0; SZP0[]; PUSHB[1] 3, 5; FLIPRGOFF[];'),
            ('DELTAP1 ZP0=0 点5',
             'PUSHB[0] 0; SZP0[]; PUSHB[2] 0, 5, 1; '
             'DELTAP1[];'),
            ('ALIGNPTS ZP0=0 第1ポップ5',
             'PUSHB[0] 0; SZP0[]; PUSHB[1] 0, 5; ALIGNPTS[];'),
            ('ALIGNPTS ZP1=0 第2ポップ5',
             'PUSHB[0] 0; SZP1[]; PUSHB[1] 5, 0; ALIGNPTS[];'),
            ('MD ZP1=0 第1ポップ5',
             'PUSHB[0] 0; SZP1[]; PUSHB[1] 0, 5; MD[0]; POP[];'),
            ('MD ZP0=0 第2ポップ5',
             'PUSHB[0] 0; SZP0[]; PUSHB[1] 5, 0; MD[0]; POP[];'),
            ('MDRP ZP1=0 点5',
             'PUSHB[0] 0; SZP1[]; PUSHB[0] 5; MDRP[0];'),
            ('MIRP ZP1=0 点5',
             'PUSHB[0] 0; SZP1[]; PUSHB[0] 5; PUSHB[0] 0; '
             'MIRP[0];'),
            ('MSIRP ZP1=0 点5',
             'PUSHB[0] 0; SZP1[]; PUSHB[0] 5; PUSHB[0] 64; '
             'MSIRP[0];'),
            ('ALIGNRP ZP1=0 点5',
             'PUSHB[0] 0; SZP1[]; PUSHB[0] 5; ALIGNRP[];'),
            ('SPVTL ZP2=0 第1ポップ5',
             'PUSHB[0] 0; SZP2[]; PUSHB[1] 0, 5; SPVTL[0];'),
            ('SPVTL ZP1=0 第2ポップ5',
             'PUSHB[0] 0; SZP1[]; PUSHB[1] 5, 0; SPVTL[0];'),
            ('SFVTL ZP2=0 第1ポップ5',
             'PUSHB[0] 0; SZP2[]; PUSHB[1] 0, 5; SFVTL[0];'),
            ('SDPVTL ZP1=0 第2ポップ5',
             'PUSHB[0] 0; SZP1[]; PUSHB[1] 5, 0; SDPVTL[0];'),
            ('ISECT ZP2=0 移動点5',
             'PUSHB[0] 0; SZP2[]; PUSHB[4] 5, 0, 0, 0, 0; '
             'ISECT[];'),
            ('ISECT ZP1=0 線分A点5',
             'PUSHB[0] 0; SZP1[]; PUSHB[4] 0, 5, 0, 0, 0; '
             'ISECT[];'),
            ('ISECT ZP0=0 線分B点5',
             'PUSHB[0] 0; SZP0[]; PUSHB[4] 0, 0, 0, 0, 5; '
             'ISECT[];'),
            ('BYTE GC ZP2=0 点5',
             'PUSHB[0] 0; SZP2[]; BYTE 0xb0, 5, 0x46, 0x21;'),
    ]:
        expect_twilight(f"直接参照: {name}", asm, 6)

    # ZP=1 では計上しない (過剰計上の是正含む)。
    for name, asm in [
            ('GC ZP2=1 点5', 'PUSHB[0] 5; GC[0]; POP[];'),
            ('ALIGNRP ZP2=0/ZP1=1 点5',
             'PUSHB[0] 0; SZP2[]; PUSHB[0] 5; ALIGNRP[];'),
            ('FLIPPT ZP2=0/ZP0=1 点5',
             'PUSHB[0] 0; SZP2[]; PUSHB[0] 5; FLIPPT[];'),
            ('DELTAC1 ZP0=0 CVT5は点でない',
             'PUSHB[0] 0; SZP0[]; PUSHB[2] 0, 5, 1; '
             'DELTAC1[];'),
    ]:
        expect_twilight(f"非計上: {name}", asm, 0)
    # compiler78: SHC[1] の輪郭番号は点でないが、ZP0=0 の
    # RP1 間接参照は入口 RP1 未知のため TH109 (旧期待
    # 非計上受理は未知 RP 間接参照の残FAIL)。輪郭番号は
    # compiler80 の TH108 境界に触れない 0 とする (旧形の
    # 輪郭5はそちらが先に立つ)。
    r, _maxp = probe('PUSHB[0] 0; SZP0[]; PUSHB[0] 0; SHC[1];')
    check("compiler78: SHC[1] 入口RP1未知は TH109",
          r.codes == ['TH109'] and not r.font_bytes,
          f"({r.codes}, resource={r.resource.get('twilight')})")

    # --- RP 間接参照と RP 更新 ---
    for name, asm, want in [
            ('SHP[1] RP1=5 ZP0=0',
             'PUSHB[0] 5; SRP1[]; PUSHB[0] 0; SZP0[]; '
             'PUSHB[0] 0; SHP[1];', 6),
            ('SHP[0] は RP1 を読まない',
             'PUSHB[0] 5; SRP1[]; PUSHB[0] 0; SZP0[]; '
             'PUSHB[0] 0; SHP[0];', 0),
            ('SHP[0] RP2=5 ZP1=0',
             'PUSHB[0] 5; SRP2[]; PUSHB[0] 0; SZP1[]; '
             'PUSHB[0] 0; SHP[0];', 6),
            ('IP RP1=5/RP2=7',
             'PUSHB[0] 5; SRP1[]; PUSHB[0] 7; SRP2[]; '
             'PUSHB[0] 0; SZPS[]; PUSHB[0] 0; IP[];', 8),
            ('MDRP RP0=5 ZP0=0',
             'PUSHB[0] 5; SRP0[]; PUSHB[0] 0; SZP0[]; '
             'PUSHB[0] 0; MDRP[0];', 6),
            ('ALIGNRP RP0=5 ZP0=0',
             'PUSHB[0] 5; SRP0[]; PUSHB[0] 0; SZP0[]; '
             'PUSHB[0] 0; ALIGNRP[];', 6),
            ('SHC[1] RP1=5 ZP0=0',
             'PUSHB[0] 5; SRP1[]; PUSHB[0] 0; SZP0[]; '
             'PUSHB[0] 0; SHC[1];', 6),
            ('SHZ[0] RP2=5 ZP1=0',
             'PUSHB[0] 5; SRP2[]; PUSHB[0] 0; SZP1[]; '
             'PUSHB[0] 0; SHZ[0];', 6),
            ('MDAP が RP1=5 を設定',
             'PUSHB[0] 0; SZP0[]; PUSHB[0] 5; MDAP[0]; '
             'PUSHB[0] 0; SHP[1];', 6),
            ('MDRP[0] は RP0=7 を保持',
             'PUSHB[0] 7; SRP0[]; PUSHB[0] 0; SZP0[]; '
             'PUSHB[0] 5; MDRP[0]; PUSHB[0] 0; MDRP[0];', 8),
            ('BYTE SHP[1] RP1=5 ZP0=0',
             'PUSHB[0] 5; SRP1[]; PUSHB[0] 0; SZP0[]; '
             'BYTE 0xb0, 0, 0x33;', 6),
            ('IF 両枝 SRP1=5 は合流後も証明',
             'PUSHB[0] 1; IF[]; PUSHB[0] 5; SRP1[]; ELSE[]; '
             'PUSHB[0] 5; SRP1[]; EIF[]; PUSHB[0] 0; SZP0[]; '
             'PUSHB[0] 0; SHP[1];', 6),
    ]:
        expect_twilight(f"RP間接: {name}", asm, want)
    # compiler78: 初回 MDRP/MSIRP 自体が ZP0=0 で入口 RP0
    # 未知を参照する形と、IF 片枝のみ SRP1=5 の合流未知は
    # TH109 (旧期待受理は未知 RP 間接参照の残FAIL。
    # 上界計上値6は要求量として維持)。
    for name, asm, want_tw in [
            ('MDRP[16] 初回RP0未知',
             'PUSHB[0] 0; SZP0[]; PUSHB[0] 5; MDRP[16]; '
             'PUSHB[0] 0; MDRP[0];', 6),
            ('MSIRP[1] 初回RP0未知',
             'PUSHB[0] 0; SZP0[]; PUSHB[0] 5; PUSHB[0] 64; '
             'MSIRP[1]; PUSHB[0] 0; MDRP[0];', 6),
            # compiler82: 入口分岐と合流しても設定分岐の
            # 上界5は保持され、要求量6のまま TH109。
            ('IF 片枝のみ SRP1=5',
             'PUSHB[0] 1; IF[]; PUSHB[0] 5; SRP1[]; EIF[]; '
             'PUSHB[0] 0; SZP0[]; PUSHB[0] 0; SHP[1];', 6),
    ]:
        r, _maxp = probe(asm)
        check(f"compiler78: {name} は TH109",
              r.codes == ['TH109'] and not r.font_bytes
              and r.resource.get('twilight') == want_tw,
              f"({r.codes}, resource={r.resource.get('twilight')})")
    # compiler77 で直接参照の動的点番号残FAILを閉じた:
    # 上界の証明できない Zone 0 直接参照は計上 0 で受理
    # されず TH109 になる (旧期待の変更はこの1件のみ。
    # 詳細は test_compiler77_k05b.py)。
    r, _maxp = probe(
        'PUSHB[0] 0; SZP2[]; MPPEM[]; GC[0]; POP[];')
    check("compiler77: 動的点番号 GC は TH109",
          r.codes == ['TH109'] and not r.font_bytes,
          f"({r.codes}, resource={r.resource.get('twilight')})")

    # ブロック跨ぎ RP 持ち越し (compiler40 で状態へ追加)。
    r = fullpath.compile_source(
        'glyph("A") { unsafe(AllowStackGlitch) '
        '{ asm { PUSHB[0] 5; SRP1[]; } } '
        'unsafe(AllowStackGlitch) '
        '{ asm { PUSHB[0] 0; SZP0[]; PUSHB[0] 0; SHP[1]; } } '
        + ALIGN + ' }')
    check("RP間接: ブロック跨ぎ RP1=5",
          r.codes == [] and r.resource.get('twilight') == 6,
          f"({r.codes}, {r.resource.get('twilight')})")
    # 直接 asm 関数呼出の出口復元で RP=0 が証明できる。
    r = fullpath.compile_source(
        'fpgm { fn f() -> int { unsafe(AllowStackGlitch) '
        '{ asm { ROFF[]; } } return 1; } } '
        'glyph("A") { compute { var y: int = f(); } '
        'unsafe(AllowStackGlitch) '
        '{ asm { PUSHB[0] 0; SZP0[]; PUSHB[0] 0; SHP[1]; } } '
        + ALIGN + ' }')
    check("RP間接: 呼出出口復元で RP1=0",
          r.codes == [] and r.resource.get('twilight') == 1,
          f"({r.codes}, {r.resource.get('twilight')})")

    # --- 文脈: prep / 到達可能関数 / Dead 関数 ---
    r = fullpath.compile_source(
        'prep { unsafe(AllowStackGlitch) { asm { PUSHB[0] 0; '
        'SZP2[]; PUSHB[0] 9; GC[0]; POP[]; } } } '
        f'glyph("A") {{ {ALIGN} }}')
    check("文脈: prep GC 点9",
          r.codes == [] and r.resource.get('twilight') == 10,
          f"({r.codes}, {r.resource.get('twilight')})")
    fn_src = (
        'fpgm { fn f() -> int { unsafe(AllowStackGlitch) '
        '{ asm { PUSHB[0] 0; SZP2[]; PUSHB[0] 9; GC[0]; '
        'POP[]; } } return 1; } } ')
    r = fullpath.compile_source(
        fn_src + 'glyph("A") { compute { var y: int = f(); } '
        + ALIGN + ' }')
    maxp = TTFont(io.BytesIO(r.font_bytes))[
        'maxp'].maxTwilightPoints if r.font_bytes else None
    check("文脈: 到達可能関数 GC 点9",
          r.codes == [] and r.resource.get('twilight') == 10
          and maxp == 10,
          f"({r.codes}, {r.resource.get('twilight')}, {maxp})")
    r = fullpath.compile_source(
        fn_src + f'glyph("A") {{ {ALIGN} }}')
    check("文脈: Dead関数 GC 点9は除外",
          r.codes == [] and r.resource.get('twilight') == 0,
          f"({r.codes}, {r.resource.get('twilight')})")

    # --- TH109 境界 ---
    r, maxp = probe(
        'PUSHB[0] 0; SZP2[]; PUSHW[0] 65534; GC[0]; POP[];')
    check("TH109境界: 点65534は要求65535で受理",
          r.codes == [] and maxp == 65535,
          f"({r.codes}, maxp={maxp})")
    r, _maxp = probe(
        'PUSHB[0] 0; SZP2[]; PUSHW[0] 32767; PUSHW[0] 32767; '
        'ADD[]; PUSHB[0] 1; ADD[]; GC[0]; POP[];')
    check("TH109境界: 点65535は要求65536でTH109",
          r.codes == ['TH109'], f"({r.codes})")

    # --- Modify ソース経路: 既存値との大きい方 ---
    with tempfile.TemporaryDirectory() as td:
        out = str(Path(td) / 'out.ttf')
        srcmod.modify_source(
            DEJAVU, out, mp.ModifyConfig(),
            'glyph("H") { unsafe(AllowStackGlitch) '
            '{ asm { PUSHB[0] 0; SZP2[]; PUSHB[0] 100; GC[0]; '
            'POP[]; } } ' + MALIGN + ' }')
        got = TTFont(out)['maxp'].maxTwilightPoints
        check("Modify: GC点100で maxTwilightPoints=101",
              got == 101, f"({got}, 既存16)")
        out = str(Path(td) / 'out2.ttf')
        srcmod.modify_source(
            DEJAVU, out, mp.ModifyConfig(),
            'glyph("H") { unsafe(AllowStackGlitch) '
            '{ asm { PUSHB[0] 0; SZP2[]; PUSHB[0] 5; GC[0]; '
            'POP[]; } } ' + MALIGN + ' }')
        got = TTFont(out)['maxp'].maxTwilightPoints
        check("Modify: 要求6<既存16では既存値を保持",
              got == 16, f"({got})")

    # --- 直接 Program API: 既定 0、明示指定のみ反映 ---
    font_in = mp.open_input(DEJAVU)
    for value, want_ok in [(0, True), (100, True),
                           (65535, True), (65536, False),
                           (-1, False), (True, False)]:
        try:
            g = gen.generate_payload(
                font_in, mp.ModifyConfig(),
                gen.Program(
                    glyphs=[gen.GlyphProgram(
                        unicode_cp=0x48, ignore_dof=True)],
                    max_twilight=value))
            ok = g.payload.max_twilight == value
            detail = f"payload={g.payload.max_twilight}"
        except Exception as e:  # noqa: BLE001
            ok = not want_ok and 'TH073' in str(e)
            detail = str(e)
        check(f"直接API max_twilight={value!r}", ok,
              f"({detail})")

    # --- 分類不変形のハッシュ一致 ---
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
