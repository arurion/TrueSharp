#!/usr/bin/env python3
"""compiler80: K05 残FAIL修正 (系統B)。

対象は compiler79 統合報告の残FAIL「SHC 輪郭番号の
値域」である。SHC は ZP2 の指すゾーンの輪郭番号を
ポップする。twilight ゾーンの点は単一の輪郭0をなし、
グリフゾーンでは [0, 輪郭数) が有効で、prep では
ゾーン1に輪郭がない。従来は輪郭番号を全く検査して
おらず、1輪郭グリフ (RECT 既定) での定数1・100・-1、
無界 MPPEM、下界未証明 MIN(MPS,0)、区間[-1,0]、
GC/RCVT 由来、IF合流0/1、BYTE 経由、ZP2=0 での
輪郭1、prep での ZP2=1 輪郭0、prep から呼ばれる
関数の輪郭0等が診断なく受理・出力されていた (実測。
Modify ソース経路でも H (1輪郭) の輪郭1が受理された)。

是正は compiler74/77/78/79 の区間証明境界を SHC の
輪郭番号へ広げるものである。asm 解析が輪郭番号の
証明区間と証明済み ZP2 を記録し、資源フェーズが
到達可能な実行文脈 (グリフ自体・prep・関数を推移的に
呼ぶ全入口文脈) ごとの輪郭数に対して、区間が有効範囲
内と証明できる参照だけを通す。証明できない参照は
既存の輪郭インデックス診断 TH108 で止める (新規診断
コードなし)。死関数の asm は出力されないため従来
どおり診断しない。スタック効果が確定しないブロックは
従来どおり TH115 が先に立ち、静的禁止 WS/RS は TH116、
CVT 添字未証明は TH105 が優先する (同一ブロックでは
資源フェーズ内の位置・コード順)。Modify ソース経路も
同じ解析を通り、入力グリフの輪郭数で TH108 となる。
正常入力の生成バイトは不変で、是正前実測ハッシュで
固定する。旧期待の変更は、残FAILとして固定されて
いた SHC 輪郭100の受理 (compiler79) と、RP 未知の
意図を保つため輪郭5を0へ置き換えた1件 (compiler40)
のみであり、緩和はしていない。modify/modify_proto.py
系 (系統A) と仕様本文には触れていない。

残FAIL: 空・複合グリフの展開後輪郭数はこの段では
確定せず (Modify は両方とも直接輪郭なしに写す)、
グリフゾーンの SHC は証明不能として TH108 になるが、
実際は幾何・プロファイルフェーズの TH069/TH071 が
先に立つ。保持命令列 (Modify 既存命令列) 側の輪郭
番号・twilight 頭打ち・保持側ゾーン番号、直接
Payload の輪郭番号 (呼出側申告の範囲)、ゾーン1の
点番号の値域、ABS(MPS) のように実行時は範囲内でも
区間証明できない形の安全側過剰拒否、入口スタック・
呼出・ジャンプ越しの状態など compiler79 残FAILの
うち本弾で触れていないもの。ガード挿入は行わない。
失敗は FAIL 明示・非0終了。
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
RP1 = 'PUSHB[0] 0; SRP1[]; '
# compiler82: prep文脈では RP1 も twilight (ZP0=0) に置き、
# 輪郭番号の TH108 を切り分ける。
RP1_PREP = 'PUSHB[0] 0; SZP0[]; ' + RP1


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def glyph_asm(asm: str):
    return fullpath.compile_source(
        f'glyph("A") {{ unsafe(AllowStackGlitch) '
        f'{{ asm {{ {asm} }} }} {ALIGN} }}')


def expect_th108(name, r):
    check(name, r.codes == ['TH108'] and not r.font_bytes,
          f"({r.codes})")


def expect_ok(name, r):
    check(name, r.codes == [] and bool(r.font_bytes),
          f"({r.codes})")


def main() -> int:
    # --- 是正前の受理形: 証明できない輪郭番号 ---
    # いずれも是正前は codes=[] で出力されていた (実測)。
    # グリフ "A" は RECT 既定の1輪郭で、ZP2 既定は1。
    for name, asm in [
            ('輪郭1 (輪郭数超過)', RP1 + 'PUSHB[0] 1; SHC[1];'),
            ('輪郭100', RP1 + 'PUSHB[0] 100; SHC[1];'),
            ('輪郭-1', RP1 + 'PUSHB[0] 1; NEG[]; SHC[1];'),
            ('輪郭MPPEM 無界', RP1 + 'MPPEM[]; SHC[1];'),
            ('輪郭MIN(MPS,0) 下界未証明',
             RP1 + 'MPS[]; PUSHB[0] 0; MIN[]; SHC[1];'),
            ('輪郭MIN(MPPEM,1) 上界1',
             RP1 + 'MPPEM[]; PUSHB[0] 1; MIN[]; SHC[1];'),
            ('輪郭区間[-1,0]',
             RP1 + 'MPPEM[]; PUSHB[0] 1; MIN[]; '
             'PUSHB[0] 1; SUB[]; SHC[1];'),
            ('輪郭GC由来', RP1 + 'PUSHB[0] 0; GC[0]; SHC[1];'),
            ('輪郭RCVT由来',
             RP1 + 'PUSHB[0] 0; RCVT[]; SHC[1];'),
            ('輪郭比較結果 [0,1]',
             RP1 + 'MPPEM[]; PUSHB[0] 3; EQ[]; SHC[1];'),
            ('輪郭ABS(MPS) 区間証明不能 (過剰拒否)',
             RP1 + 'MPS[]; ABS[]; PUSHB[0] 0; MIN[]; SHC[1];'),
            ('IF合流 輪郭0/1',
             RP1 + 'PUSHB[0] 1; IF[]; PUSHB[0] 0; ELSE[]; '
             'PUSHB[0] 1; EIF[]; SHC[1];'),
            ('IF片枝のみ 輪郭1',
             RP1 + 'PUSHB[0] 1; IF[]; PUSHB[0] 1; SHC[1]; '
             'EIF[];'),
            ('BYTE 輪郭1', RP1 + 'PUSHB[0] 1; BYTE 0x35;'),
            ('SHC[0] 輪郭1 RP2=0',
             'PUSHB[0] 0; SRP2[]; PUSHB[0] 1; SHC[0];'),
            ('ZP2=0 輪郭1 (twilightは輪郭0のみ)',
             'PUSHB[0] 0; SZP2[]; ' + RP1 +
             'PUSHB[0] 1; SHC[1];'),
            ('ZP2未知 輪郭1',
             'MPPEM[]; PUSHB[0] 1; MIN[]; SZP2[]; ' + RP1 +
             'PUSHB[0] 1; SHC[1];'),
    ]:
        expect_th108(f'証明不能: {name} -> TH108',
                     glyph_asm(asm))

    # --- 文脈: prep / 到達可能関数 / 言語制御 / 複数ブロック ---
    expect_th108('文脈: prep ZP2=1 輪郭0 -> TH108',
                 fullpath.compile_source(
                     'prep { unsafe(AllowStackGlitch) { asm { '
                     + RP1_PREP + 'PUSHB[0] 0; SHC[1]; } } } '
                     f'glyph("A") {{ {ALIGN} }}'))
    expect_th108('文脈: prep ZP2=0 輪郭1 -> TH108',
                 fullpath.compile_source(
                     'prep { unsafe(AllowStackGlitch) { asm { '
                     'PUSHB[0] 0; SZP2[]; ' + RP1_PREP +
                     'PUSHB[0] 1; SHC[1]; } } } '
                     f'glyph("A") {{ {ALIGN} }}'))
    expect_th108('文脈: 到達可能関数 輪郭1 -> TH108',
                 fullpath.compile_source(
                     'fpgm { fn f() { unsafe(AllowStackGlitch) '
                     '{ asm { ' + RP1 +
                     'PUSHB[0] 1; SHC[1]; } } } } '
                     f'glyph("A") {{ compute {{ f(); }} '
                     f'{ALIGN} }}'))
    expect_th108('文脈: prep呼出関数 輪郭0 -> TH108',
                 fullpath.compile_source(
                     'fpgm { fn f() { unsafe(AllowStackGlitch) '
                     '{ asm { ' + RP1_PREP +
                     'PUSHB[0] 0; SHC[1]; } } } } '
                     f'prep {{ f(); }} glyph("A") {{ {ALIGN} }}'))
    expect_th108('文脈: prep+グリフ両呼出関数 輪郭0 -> TH108',
                 fullpath.compile_source(
                     'fpgm { fn f() { unsafe(AllowStackGlitch) '
                     '{ asm { ' + RP1_PREP +
                     'PUSHB[0] 0; SHC[1]; } } } } '
                     'prep { f(); } '
                     f'glyph("A") {{ compute {{ f(); }} '
                     f'{ALIGN} }}'))
    expect_th108('文脈: 推移到達 (prep経由) 輪郭0 -> TH108',
                 fullpath.compile_source(
                     'fpgm { fn f() { unsafe(AllowStackGlitch) '
                     '{ asm { ' + RP1_PREP +
                     'PUSHB[0] 0; SHC[1]; } } } '
                     'fn h() { f(); } } '
                     f'prep {{ h(); }} glyph("A") {{ {ALIGN} }}'))
    expect_th108('文脈: 言語 if 内 輪郭1 -> TH108',
                 fullpath.compile_source(
                     'glyph("A") { compute { if (true) { '
                     'unsafe(AllowStackGlitch) { asm { '
                     + RP1 + 'PUSHB[0] 1; SHC[1]; } } } } '
                     f'{ALIGN} }}'))
    expect_th108('文脈: while 内 輪郭1 -> TH108',
                 fullpath.compile_source(
                     'glyph("A") { compute { var i: int = 0; '
                     'while (i < 1) { unsafe(AllowStackGlitch) '
                     '{ asm { ' + RP1 +
                     'PUSHB[0] 1; SHC[1]; } } '
                     'i = i + 1; } } '
                     f'{ALIGN} }}'))
    expect_th108('文脈: 第2ブロックの輪郭1 -> TH108',
                 fullpath.compile_source(
                     'glyph("A") { unsafe(AllowStackGlitch) '
                     '{ asm { ' + RP1 +
                     'PUSHB[0] 0; SHC[1]; } } '
                     'unsafe(AllowStackGlitch) { asm { '
                     + RP1 + 'PUSHB[0] 1; SHC[1]; '
                     f'}} }} {ALIGN} }}'))
    # 死関数の asm は出力されないため従来どおり無診断で、
    # 生成バイトは Align のみと一致する。
    r = fullpath.compile_source(
        'fpgm { fn f() { unsafe(AllowStackGlitch) { asm { '
        + RP1 + 'PUSHB[0] 100; SHC[1]; } } } } '
        f'glyph("A") {{ {ALIGN} }}')
    got = hashlib.sha256(r.font_bytes or b'').hexdigest()
    check('文脈: 死関数の輪郭100は無診断・バイト不変',
          r.codes == [] and got.startswith('9d2643200f39f2b7'),
          f"({r.codes}, {got[:12]}…)")

    # --- 正常形と境界: 有効範囲内と証明できる形は従来どおり ---
    expect_ok('正常: グリフ輪郭0',
              glyph_asm(RP1 + 'PUSHB[0] 0; SHC[1];'))
    expect_ok('正常: ZP2=0 輪郭0 (twilight全点)',
              glyph_asm('PUSHB[0] 0; SZP2[]; ' + RP1 +
                        'PUSHB[0] 0; SHC[1];'))
    expect_ok('正常: 輪郭MIN(MPPEM,0) 単点0',
              glyph_asm(RP1 + 'MPPEM[]; PUSHB[0] 0; MIN[]; '
                        'SHC[1];'))
    expect_ok('正常: 輪郭クランプ[0,0]',
              glyph_asm(RP1 + 'MPS[]; PUSHB[0] 0; MAX[]; '
                        'PUSHB[0] 0; MIN[]; SHC[1];'))
    expect_ok('正常: 輪郭IF合流 0/0',
              glyph_asm(RP1 + 'PUSHB[0] 1; IF[]; '
                        'PUSHB[0] 0; ELSE[]; PUSHB[0] 0; '
                        'EIF[]; SHC[1];'))
    # ZP2 が未知でも輪郭0は両ゾーンで有効 (1輪郭グリフ)。
    expect_ok('正常: ZP2未知 輪郭0',
              glyph_asm('MPPEM[]; PUSHB[0] 1; MIN[]; SZP2[]; '
                        + RP1 + 'PUSHB[0] 0; SHC[1];'))
    expect_ok('正常: prep ZP2=0 輪郭0',
              fullpath.compile_source(
                  'prep { unsafe(AllowStackGlitch) { asm { '
                  'PUSHB[0] 0; SZP2[]; ' + RP1_PREP +
                  'PUSHB[0] 0; SHC[1]; } } } '
                  f'glyph("A") {{ {ALIGN} }}'))
    expect_ok('正常: グリフ呼出関数 輪郭0',
              fullpath.compile_source(
                  'fpgm { fn f() { unsafe(AllowStackGlitch) '
                  '{ asm { ' + RP1 +
                  'PUSHB[0] 0; SHC[1]; } } } } '
                  f'glyph("A") {{ compute {{ f(); }} '
                  f'{ALIGN} }}'))
    expect_ok('正常: prep呼出関数 ZP2=0 輪郭0',
              fullpath.compile_source(
                  'fpgm { fn f() { unsafe(AllowStackGlitch) '
                  '{ asm { PUSHB[0] 0; SZP2[]; ' + RP1_PREP +
                  'PUSHB[0] 0; SHC[1]; } } } } '
                  f'prep {{ f(); }} glyph("A") {{ {ALIGN} }}'))
    # 第1ブロックで設定した ZP2=0 が第2ブロックへ伝わる。
    expect_ok('正常: ブロック間 ZP2=0 輪郭0',
              fullpath.compile_source(
                  'glyph("A") { unsafe(AllowStackGlitch) '
                  '{ asm { PUSHB[0] 0; SZP2[]; } } '
                  'unsafe(AllowStackGlitch) { asm { '
                  + RP1 + 'PUSHB[0] 0; SHC[1]; '
                  f'}} }} {ALIGN} }}'))
    # SHZ のゾーン番号1は輪郭番号ではなく従来どおり。
    expect_ok('境界: SHZゾーン1は従来どおり',
              glyph_asm(RP1 + 'PUSHB[0] 1; SHZ[1];'))

    # --- 優先順位: TH115 / TH116 / TH105 は従来どおり ---
    for name, asm, want in [
            ('漏れブロック輪郭1は TH115 維持',
             RP1 + 'PUSHB[0] 1; SHC[1]; PUSHB[0] 0;',
             ['TH115']),
            ('入口不足 SHC は TH115 維持',
             'SHC[1];', ['TH115']),
            ('CALL 含みブロックは TH115 維持',
             'PUSHB[0] 0; CALL[]; ' + RP1 +
             'PUSHB[0] 1; SHC[1];', ['TH115']),
            ('静的禁止 RS は TH116 優先',
             'PUSHB[0] 100; RS[]; POP[]; ' + RP1 +
             'PUSHB[0] 1; SHC[1];', ['TH116']),
            ('CVT添字未証明は TH105 優先',
             RP1 + 'PUSHB[0] 1; SHC[1]; PUSHB[0] 1; '
             'NEG[]; RCVT[]; POP[];', ['TH105']),
            ('RP未知と輪郭5は TH108 (同一ブロック)',
             'PUSHB[0] 0; SZP0[]; PUSHB[0] 5; SHC[1];',
             ['TH108']),
    ]:
        r = glyph_asm(asm)
        check(f'優先: {name}', r.codes == want, f"({r.codes})")

    # --- Modify ソース経路: 入力グリフの輪郭数で TH108 ---
    # H は1輪郭。既存 maxTwilightPoints=16 は不変。
    for name, src, want in [
            ('H 輪郭1',
             'glyph("H") { unsafe(AllowStackGlitch) '
             '{ asm { ' + RP1 + 'PUSHB[0] 1; SHC[1]; } } '
             + MALIGN + ' }', 'TH108'),
            ('H 輪郭MPPEM',
             'glyph("H") { unsafe(AllowStackGlitch) '
             '{ asm { ' + RP1 + 'MPPEM[]; SHC[1]; } } '
             + MALIGN + ' }', 'TH108'),
            ('prep ZP2=1 輪郭0',
             'prep { unsafe(AllowStackGlitch) { asm { '
             + RP1_PREP + 'PUSHB[0] 0; SHC[1]; } } } '
             'glyph("H") { ' + MALIGN + ' }', 'TH108'),
            ('グリフ呼出関数 輪郭1',
             'fpgm { fn f() { unsafe(AllowStackGlitch) '
             '{ asm { ' + RP1 + 'PUSHB[0] 1; SHC[1]; } } } } '
             'glyph("H") { compute { f(); } ' + MALIGN + ' }',
             'TH108'),
            ('H 輪郭0 は受理',
             'glyph("H") { unsafe(AllowStackGlitch) '
             '{ asm { ' + RP1 + 'PUSHB[0] 0; SHC[1]; } } '
             + MALIGN + ' }', None),
            ('prep ZP2=0 輪郭0 は受理',
             'prep { unsafe(AllowStackGlitch) { asm { '
             'PUSHB[0] 0; SZP2[]; ' + RP1_PREP +
             'PUSHB[0] 0; SHC[1]; } } } '
             'glyph("H") { ' + MALIGN + ' }', None),
    ]:
        code = None
        maxp = None
        try:
            with tempfile.TemporaryDirectory() as td:
                out = str(Path(td) / 'o.ttf')
                srcmod.modify_source(
                    DEJAVU, out, mp.ModifyConfig(), src)
                maxp = TTFont(out)['maxp'].maxTwilightPoints
        except Exception as e:  # noqa: BLE001
            code = getattr(e, 'code', None)
        if want is None:
            check(f'Modify実経路: {name}・宣言不変',
                  code is None and maxp == 16,
                  f"({code}, maxp={maxp})")
        else:
            check(f'Modify実経路: {name} は {want}',
                  code == want, f"({code})")

    # --- 分類不変形のハッシュ一致 (是正前実測) ---
    for name, src, prefix in [
            ('グリフ輪郭0',
             f'glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ {RP1}PUSHB[0] 0; SHC[1]; }} }} '
             f'{ALIGN} }}', '8921992591c883c7'),
            ('グリフ ZP2=0 輪郭0',
             f'glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 0; SZP2[]; {RP1}'
             f'PUSHB[0] 0; SHC[1]; }} }} {ALIGN} }}',
             'c16ed844f74d6f8a'),
            ('輪郭MIN(MPPEM,0)',
             f'glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ {RP1}MPPEM[]; PUSHB[0] 0; MIN[]; '
             f'SHC[1]; }} }} {ALIGN} }}',
             'a78ab1b4375e5bbe'),
            ('輪郭クランプ[0,0]',
             f'glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ {RP1}MPS[]; PUSHB[0] 0; MAX[]; '
             f'PUSHB[0] 0; MIN[]; SHC[1]; }} }} {ALIGN} }}',
             '9e25dfaa52ee7f52'),
            ('prep ZP2=0 輪郭0',
             'prep { unsafe(AllowStackGlitch) { asm { '
             'PUSHB[0] 0; SZP2[]; ' + RP1_PREP +
             'PUSHB[0] 0; SHC[1]; } } } '
             f'glyph("A") {{ {ALIGN} }}',
             '513403c7bfce6099'),
            ('グリフ呼出関数 輪郭0',
             'fpgm { fn f() { unsafe(AllowStackGlitch) '
             '{ asm { ' + RP1 + 'PUSHB[0] 0; SHC[1]; } } } } '
             f'glyph("A") {{ compute {{ f(); }} {ALIGN} }}',
             '3ed89c916ffcc73d'),
            ('prep呼出関数 ZP2=0 輪郭0',
             'fpgm { fn f() { unsafe(AllowStackGlitch) '
             '{ asm { PUSHB[0] 0; SZP2[]; ' + RP1_PREP +
             'PUSHB[0] 0; SHC[1]; } } } } '
             f'prep {{ f(); }} glyph("A") {{ {ALIGN} }}',
             '35d20914b4c8825b'),
            ('Alignのみ', f'glyph("A") {{ {ALIGN} }}',
             '9d2643200f39f2b7'),
    ]:
        r = fullpath.compile_source(src)
        got = hashlib.sha256(r.font_bytes or b'').hexdigest()
        check(f'font_bytes: {name}不変',
              r.codes == [] and got.startswith(prefix),
              f"({r.codes}, {got[:12]}…)")
    for name, asm, prefix in [
            ('Modify H 輪郭0',
             RP1 + 'PUSHB[0] 0; SHC[1];',
             '6cbd5eedfa0c55e7'),
            ('Modify H ZP2=0 輪郭0',
             'PUSHB[0] 0; SZP2[]; ' + RP1 +
             'PUSHB[0] 0; SHC[1];', 'b7a74f36f2a3fd9d'),
    ]:
        with tempfile.TemporaryDirectory() as td:
            out = str(Path(td) / 'out.ttf')
            srcmod.modify_source(
                DEJAVU, out, mp.ModifyConfig(),
                'glyph("H") { unsafe(AllowStackGlitch) '
                f'{{ asm {{ {asm} }} }} {MALIGN} }}')
            got = hashlib.sha256(
                Path(out).read_bytes()).hexdigest()
            check(f'{name}: 出力バイト不変',
                  got.startswith(prefix), f"({got[:12]}…)")

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
