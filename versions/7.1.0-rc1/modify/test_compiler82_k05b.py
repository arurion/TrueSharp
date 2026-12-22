#!/usr/bin/env python3
"""compiler82: K05 残FAIL修正 (系統B)。

対象は compiler81 統合報告の残FAIL候補のうち
「RP間接参照のゾーン1点番号」である。候補3件を実測
比較した: 空・複合グリフの展開後点数は現行でも
TH069 が先に立ち安全側でない受理はなく (過剰拒否)、
保持命令列側の輪郭番号は Modify が入力フォント既存
命令列を保持する形で編集範囲 (fullpath系) の外に
あるのに対し、RP間接参照は Standalone の新規生成
でも、ゾーンレジスタが1 (グリフゾーン) と証明できる
参照で RP が有効点 [0, 輪郭頂点数 + phantom 4点) 内
と証明できなくても診断なく受理・出力されていた。
4頂点グリフ (RECT 既定、有効点0〜7) で SRP2=8・100・
-1・無界 MPPEM・下界未証明 MIN(MPS,7)・上界8・
区間[-1,7]・GC/RCVT由来・IF合流0/8・片枝のみの
SRP 後 SHP[0]、SRP0=100 の MDRP、SRP2=100 の
IP/SHC[0]/SHZ[0]、ゾーン未知の SRP2=8、twilight
点100 の MDAP で RP0=100 としてからゾーンを1へ
戻した ALIGNRP、prep のゾーン1 RP 点0 (直接点は
twilight へ逃がして切り分け)、到達可能関数の同形等
が全て受理されていた (実測。Modifyソース経路でも
H (12頂点+phantom、有効点0〜15) の SRP2=16 が
受理された)。プログラムが設定していない入口RP
未知の SHP[0]/SHP[1]/IP/ALIGNRP/MDRP も受理されて
いたが、グリフ入口RPは通常、生成側フェーズが設定
した当該グリフの有効点か初期値0であり、区間証明
ではどちらか証明できない。入口RPまで一律に診断
すると正規形の SHP/MDRP asm が大量に過剰拒否になる
(実測で k05系回帰の数百件が該当) ため、本弾は
プログラム内で設定されたRP (SRP/MDAP/MDRP等の
点オペランド区間とその合流) に境界を置き、入口RP
は残FAILとして境界固定する。先行 prep の
SRP2=100 で入口RPを実際に汚染できる形もその残FAIL
に含まれる (入口状態のモデル化が要る)。

是正は compiler78 (Zone 0 の RP間接) と compiler81
(ゾーン1の直接点) の区間証明境界をゾーン1の RP
間接参照へ広げるものである。asm 解析の zone0_ref が
直接参照と同じ記録を RP間接参照 (SHP/IP/ALIGNRP の
RP0/RP1/RP2、MDRP/MIRP/MSIRP の RP0、SHC/SHZ の
RP1/RP2。RP成分の証明区間を伴う) についても行い、
資源フェーズが到達可能な実行文脈 (グリフ自体・prep・
関数を推移的に呼ぶ全入口文脈) ごとの点数に対して、
区間が有効範囲内と証明できる参照だけを通す。証明
できない参照は既存のインデックス範囲外診断 TH025
で止める (新規診断コードなし。RP成分は設定済みで
両端未証明の形を入口値と区別する。ゾーン未知で
Zone 0 側の TH109 と重なる場合は同一ブロックの
位置・コード順で TH025 が先に立つ。静的禁止 WS/RS
の TH116 が優先し、スタック効果が確定しない
ブロックは従来どおり TH115 が先に立つ)。死関数の
asm は出力されないため従来どおり診断しない。
関数入口 RP=0・prep 入口 RP=0 の証明は維持する
(prep 文脈では RP=0 でもゾーン1点はないため
TH025)。プログラムが設定していない入口RP未知は
ゾーン1では診断せず残FAILとし、ゾーン0では
従来どおり TH109 の対象である (compiler78)。
Modifyソース経路も同じ解析を通り、入力グリフの
点数で TH025 となる。正常入力の生成バイトは不変で、
是正前実測ハッシュで固定する。

残FAIL: 入口RP未知のゾーン1参照 (先行 prep の
SRP・保持命令列による汚染を含む。入口状態を
モデル化して証明する形は未実施)、空・複合グリフの
展開後点数 (この段では
確定せず、実際は TH069/TH071 が先に立つ)、保持
命令列側の輪郭番号・twilight 頭打ち・保持側ゾーン
番号、直接 Payload の点番号、ABS(MPS) のように
実行時は範囲内でも区間証明できない形の安全側
過剰拒否、入口スタック・呼出・ジャンプ越しの状態
など compiler81 残FAILのうち本弾で触れていない
もの。ガード挿入は行わない。失敗は FAIL 明示・
非0終了。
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


def glyph_asm(asm: str):
    return fullpath.compile_source(
        f'glyph("A") {{ unsafe(AllowStackGlitch) '
        f'{{ asm {{ {asm} }} }} {ALIGN} }}')


def prep_asm(asm: str):
    return fullpath.compile_source(
        'prep { unsafe(AllowStackGlitch) { asm { '
        + asm + ' } } } '
        f'glyph("A") {{ {ALIGN} }}')


def fn_asm(asm: str, call: str):
    head = ('fpgm { fn f() { unsafe(AllowStackGlitch) '
            '{ asm { ' + asm + ' } } } } ')
    if call == 'glyph':
        return fullpath.compile_source(
            head + f'glyph("A") {{ compute {{ f(); }} '
            f'{ALIGN} }}')
    if call == 'prep':
        return fullpath.compile_source(
            head + f'prep {{ f(); }} glyph("A") '
            f'{{ {ALIGN} }}')
    if call == 'both':
        return fullpath.compile_source(
            head + 'prep { f(); } '
            f'glyph("A") {{ compute {{ f(); }} '
            f'{ALIGN} }}')
    return fullpath.compile_source(
        head + f'glyph("A") {{ {ALIGN} }}')


def expect_th025(name, r):
    check(name, r.codes == ['TH025'] and not r.font_bytes,
          f"({r.codes})")


def expect_ok(name, r):
    check(name, r.codes == [] and bool(r.font_bytes),
          f"({r.codes})")


def main() -> int:
    # --- 是正前の受理形: 証明できないゾーン1 RP間接点 ---
    # いずれも是正前は codes=[] で出力されていた (実測)。
    # グリフ "A" は RECT 既定の4頂点+phantom 4点で
    # 有効点は0〜7、ZP 既定は1。SHP[0] は RP2 を ZP1 で、
    # SHP[1] は RP1 を ZP0 で、ALIGNRP/MDRP は RP0 を
    # ZP0 で、SHC[0]/SHZ[0] は RP2 を ZP1 で参照する。
    for name, asm in [
            ('SRP2=8 SHP[0] (phantom超過)',
             'PUSHB[0] 8; SRP2[]; PUSHB[0] 0; SHP[0];'),
            ('SRP2=100 SHP[0]',
             'PUSHB[0] 100; SRP2[]; PUSHB[0] 0; SHP[0];'),
            ('SRP2=-1 SHP[0]',
             'PUSHB[0] 1; NEG[]; SRP2[]; '
             'PUSHB[0] 0; SHP[0];'),
            ('SRP2=MPPEM 無界 SHP[0]',
             'MPPEM[]; SRP2[]; PUSHB[0] 0; SHP[0];'),
            ('SRP2=MIN(MPS,7) 下界未証明 SHP[0]',
             'MPS[]; PUSHB[0] 7; MIN[]; SRP2[]; '
             'PUSHB[0] 0; SHP[0];'),
            ('SRP2=MIN(MPPEM,8) 上界8 SHP[0]',
             'MPPEM[]; PUSHB[0] 8; MIN[]; SRP2[]; '
             'PUSHB[0] 0; SHP[0];'),
            ('SRP2 区間[-1,7] SHP[0]',
             'MPPEM[]; PUSHB[0] 8; MIN[]; '
             'PUSHB[0] 1; SUB[]; SRP2[]; '
             'PUSHB[0] 0; SHP[0];'),
            ('SRP2 GC由来 SHP[0]',
             'PUSHB[0] 0; GC[0]; SRP2[]; '
             'PUSHB[0] 0; SHP[0];'),
            ('SRP2 RCVT由来 SHP[0]',
             'PUSHB[0] 0; RCVT[]; SRP2[]; '
             'PUSHB[0] 0; SHP[0];'),
            ('SRP2 ABS(MPS) MIN7 区間証明不能 (過剰拒否)',
             'MPS[]; ABS[]; PUSHB[0] 7; MIN[]; SRP2[]; '
             'PUSHB[0] 0; SHP[0];'),
            ('IF合流 SRP2 0/8 SHP[0]',
             'PUSHB[0] 1; IF[]; PUSHB[0] 0; ELSE[]; '
             'PUSHB[0] 8; EIF[]; SRP2[]; '
             'PUSHB[0] 0; SHP[0];'),
            ('IF片枝のみ SRP2=8 SHP[0] (入口と合流)',
             'PUSHB[0] 1; IF[]; PUSHB[0] 8; SRP2[]; '
             'EIF[]; PUSHB[0] 0; SHP[0];'),
            ('BYTE SHP[0] SRP2=100',
             'PUSHB[0] 100; SRP2[]; PUSHB[0] 0; '
             'BYTE 0x32;'),
            ('SRP0=100 MDRP 点0',
             'PUSHB[0] 100; SRP0[]; PUSHB[0] 0; MDRP[0];'),
            ('SRP2=100 IP',
             'PUSHB[0] 100; SRP2[]; PUSHB[0] 0; IP[];'),
            ('SRP2=100 SHC[0] 輪郭0',
             'PUSHB[0] 100; SRP2[]; PUSHB[0] 0; SHC[0];'),
            ('SRP2=100 SHZ[0] ゾーン1',
             'PUSHB[0] 100; SRP2[]; PUSHB[0] 1; SHZ[0];'),
            ('SRP1=100 SHC[1] 輪郭0',
             'PUSHB[0] 100; SRP1[]; PUSHB[0] 0; SHC[1];'),
            ('ゾーン未知 SRP2=8 SHP[0]',
             'MPPEM[]; PUSHB[0] 1; MIN[]; SZP1[]; '
             'PUSHB[0] 8; SRP2[]; PUSHB[0] 0; SHP[0];'),
            ('twilight MDAP点100でRP0=100後 ZP0=1 ALIGNRP',
             'PUSHB[0] 0; SZP0[]; PUSHB[0] 100; MDAP[0]; '
             'PUSHB[0] 1; SZP0[]; PUSHB[0] 0; ALIGNRP[];'),
    ]:
        expect_th025(f'証明不能: {name} -> TH025',
                     glyph_asm(asm))
    # 入口RP未知は本弾の対象外 (残FAIL境界)。グリフ
    # 入口RPは通常は生成側が設定した有効点か初期値0で、
    # 先行 prep の SRP2=100 で汚染できる形も含め、
    # 入口状態のモデル化なしには証明も診断もしない。
    # ゾーン未知では Zone 0 側の従来どおり TH109。
    for name, asm in [
            ('入口RP2未知 SHP[0]', 'PUSHB[0] 0; SHP[0];'),
            ('入口RP1未知 SHP[1]', 'PUSHB[0] 0; SHP[1];'),
            ('入口RP未知 IP', 'PUSHB[0] 0; IP[];'),
            ('入口RP0未知 ALIGNRP',
             'PUSHB[0] 0; ALIGNRP[];'),
            ('入口RP0未知 MDRP 点7',
             'PUSHB[0] 7; MDRP[0];'),
    ]:
        expect_ok(f'境界: {name} は従来どおり (残FAIL)',
                  glyph_asm(asm))
    r = glyph_asm('MPPEM[]; PUSHB[0] 1; MIN[]; SZP1[]; '
                  'PUSHB[0] 0; SHP[0];')
    check('境界: ゾーン未知 入口RP2未知は TH109 維持',
          r.codes == ['TH109'], f"({r.codes})")
    expect_ok('境界: prep SRP2=100 後グリフ入口 SHP[0] (残FAIL)',
              fullpath.compile_source(
                  'prep { unsafe(AllowStackGlitch) '
                  '{ asm { PUSHB[0] 100; SRP2[]; } } } '
                  'glyph("A") { unsafe(AllowStackGlitch) '
                  '{ asm { PUSHB[0] 0; SHP[0]; } } '
                  f'{ALIGN} }}'))

    # --- 文脈: prep / 到達可能関数 / 言語制御 / 複数ブロック ---
    # prep では直接点を ZP2=0 の twilight へ逃がし、
    # RP2 (ZP1=1) のゾーン1参照だけを切り分ける。
    expect_th025('文脈: prep ZP2=0 SRP2=0 SHP[0] -> TH025',
                 prep_asm('PUSHB[0] 0; SZP2[]; '
                          'PUSHB[0] 0; SRP2[]; '
                          'PUSHB[0] 0; SHP[0];'))
    expect_th025('文脈: prep ZP2=0 入口RP2=0 SHP[0] -> TH025',
                 prep_asm('PUSHB[0] 0; SZP2[]; '
                          'PUSHB[0] 0; SHP[0];'))
    expect_th025('文脈: 到達可能関数 SRP2=8 SHP[0] -> TH025',
                 fn_asm('PUSHB[0] 8; SRP2[]; '
                        'PUSHB[0] 0; SHP[0];', 'glyph'))
    expect_th025('文脈: prep呼出関数 RPゾーン1 -> TH025',
                 fn_asm('PUSHB[0] 0; SZP2[]; '
                        'PUSHB[0] 0; SRP2[]; '
                        'PUSHB[0] 0; SHP[0];', 'prep'))
    expect_th025('文脈: prep+グリフ両呼出関数 RP -> TH025',
                 fn_asm('PUSHB[0] 0; SZP2[]; '
                        'PUSHB[0] 0; SRP2[]; '
                        'PUSHB[0] 0; SHP[0];', 'both'))
    expect_th025('文脈: 推移到達 (prep経由) RP -> TH025',
                 fullpath.compile_source(
                     'fpgm { fn f() { unsafe(AllowStackGlitch) '
                     '{ asm { PUSHB[0] 0; SZP2[]; '
                     'PUSHB[0] 0; SRP2[]; '
                     'PUSHB[0] 0; SHP[0]; } } } '
                     'fn h() { f(); } } '
                     f'prep {{ h(); }} glyph("A") '
                     f'{{ {ALIGN} }}'))
    expect_th025('文脈: 言語 if 内 SRP2=8 SHP[0] -> TH025',
                 fullpath.compile_source(
                     'glyph("A") { compute { if (true) { '
                     'unsafe(AllowStackGlitch) { asm { '
                     'PUSHB[0] 8; SRP2[]; '
                     'PUSHB[0] 0; SHP[0]; } } } } '
                     f'{ALIGN} }}'))
    expect_th025('文脈: while 内 SRP2=8 SHP[0] -> TH025',
                 fullpath.compile_source(
                     'glyph("A") { compute { var i: int = 0; '
                     'while (i < 1) { unsafe(AllowStackGlitch) '
                     '{ asm { PUSHB[0] 8; SRP2[]; '
                     'PUSHB[0] 0; SHP[0]; } } '
                     'i = i + 1; } } '
                     f'{ALIGN} }}'))
    expect_th025('文脈: 第2ブロックの SRP2=8 SHP[0] -> TH025',
                 fullpath.compile_source(
                     'glyph("A") { unsafe(AllowStackGlitch) '
                     '{ asm { PUSHB[0] 7; SRP2[]; '
                     'PUSHB[0] 0; SHP[0]; } } '
                     'unsafe(AllowStackGlitch) { asm { '
                     'PUSHB[0] 8; SRP2[]; '
                     'PUSHB[0] 0; SHP[0]; '
                     f'}} }} {ALIGN} }}'))
    expect_th025('文脈: ブロック跨ぎ SRP2=8 後 SHP[0] -> TH025',
                 fullpath.compile_source(
                     'glyph("A") { unsafe(AllowStackGlitch) '
                     '{ asm { PUSHB[0] 8; SRP2[]; } } '
                     'unsafe(AllowStackGlitch) { asm { '
                     'PUSHB[0] 0; SHP[0]; '
                     f'}} }} {ALIGN} }}'))
    # 死関数の asm は出力されないため従来どおり無診断で、
    # 生成バイトは Align のみと一致する。
    r = fn_asm('PUSHB[0] 100; SRP2[]; PUSHB[0] 0; SHP[0];',
               'dead')
    got = hashlib.sha256(r.font_bytes or b'').hexdigest()
    check('文脈: 死関数の SRP2=100 SHP[0] は無診断・バイト不変',
          r.codes == [] and got.startswith('9d2643200f39f2b7'),
          f"({r.codes}, {got[:12]}…)")

    # --- 正常形と境界: 有効範囲内と証明できる形は従来どおり ---
    expect_ok('正常: SRP2=7 SHP[0] (phantom pp4)',
              glyph_asm('PUSHB[0] 7; SRP2[]; '
                        'PUSHB[0] 0; SHP[0];'))
    expect_ok('正常: SRP2=MIN(MPPEM,7) SHP[0]',
              glyph_asm('MPPEM[]; PUSHB[0] 7; MIN[]; '
                        'SRP2[]; PUSHB[0] 0; SHP[0];'))
    expect_ok('正常: SRP2 クランプ[0,7] SHP[0]',
              glyph_asm('MPS[]; PUSHB[0] 0; MAX[]; '
                        'PUSHB[0] 7; MIN[]; SRP2[]; '
                        'PUSHB[0] 0; SHP[0];'))
    # 片枝のみ SRP2=7 は入口分岐 (有効点) と設定分岐
    # (7) のどちらも有効範囲内。
    expect_ok('正常: IF片枝のみ SRP2=7 SHP[0]',
              glyph_asm('PUSHB[0] 1; IF[]; '
                        'PUSHB[0] 7; SRP2[]; EIF[]; '
                        'PUSHB[0] 0; SHP[0];'))
    expect_ok('正常: SRP2 IF合流 0/7 SHP[0]',
              glyph_asm('PUSHB[0] 1; IF[]; '
                        'PUSHB[0] 0; ELSE[]; PUSHB[0] 7; '
                        'EIF[]; SRP2[]; PUSHB[0] 0; SHP[0];'))
    # ゾーン未知でも RP=7 は両ゾーンで有効。
    expect_ok('正常: ゾーン未知 SRP2=7 SHP[0]',
              glyph_asm('MPPEM[]; PUSHB[0] 1; MIN[]; '
                        'SZP1[]; PUSHB[0] 7; SRP2[]; '
                        'PUSHB[0] 0; SHP[0];'))
    expect_ok('正常: ZP1=0 SRP2=100 SHP[0] (twilight計上)',
              glyph_asm('PUSHB[0] 0; SZP1[]; '
                        'PUSHB[0] 100; SRP2[]; '
                        'PUSHB[0] 0; SHP[0];'))
    expect_ok('正常: SRP0=7 ALIGNRP',
              glyph_asm('PUSHB[0] 7; SRP0[]; '
                        'PUSHB[0] 0; ALIGNRP[];'))
    expect_ok('正常: SRP1=7 SHP[1]',
              glyph_asm('PUSHB[0] 7; SRP1[]; '
                        'PUSHB[0] 0; SHP[1];'))
    expect_ok('正常: SRP2=7 SHC[0]',
              glyph_asm('PUSHB[0] 7; SRP2[]; '
                        'PUSHB[0] 0; SHC[0];'))
    expect_ok('正常: SRP0=7 MDRP 点0',
              glyph_asm('PUSHB[0] 7; SRP0[]; '
                        'PUSHB[0] 0; MDRP[0];'))
    expect_ok('正常: SRP0=0 MDRP点7後 SHP[0] (RP2=7)',
              glyph_asm('PUSHB[0] 0; SRP0[]; '
                        'PUSHB[0] 7; MDRP[0]; '
                        'PUSHB[0] 0; SHP[0];'))
    expect_ok('正常: ブロック跨ぎ SRP2=7 後 SHP[0]',
              fullpath.compile_source(
                  'glyph("A") { unsafe(AllowStackGlitch) '
                  '{ asm { PUSHB[0] 7; SRP2[]; } } '
                  'unsafe(AllowStackGlitch) { asm { '
                  'PUSHB[0] 0; SHP[0]; '
                  f'}} }} {ALIGN} }}'))
    # 関数入口 RP=0 は証明済み (RestoreDefaultGS) で、
    # グリフ呼出では有効範囲内。
    expect_ok('正常: グリフ呼出関数 入口RP2=0 SHP[0]',
              fn_asm('PUSHB[0] 0; SHP[0];', 'glyph'))
    expect_ok('正常: グリフ呼出関数 SRP2=7 SHP[0]',
              fn_asm('PUSHB[0] 7; SRP2[]; '
                     'PUSHB[0] 0; SHP[0];', 'glyph'))
    expect_ok('正常: prep ZP1=0 ZP2=0 入口RP SHP[0]',
              prep_asm('PUSHB[0] 0; SZP1[]; '
                       'PUSHB[0] 0; SZP2[]; '
                       'PUSHB[0] 0; SHP[0];'))

    # --- 優先順位: TH115 / TH116 は従来どおり ---
    for name, asm, want in [
            ('漏れブロック SRP2=8 SHP は TH115 維持',
             'PUSHB[0] 8; SRP2[]; PUSHB[0] 0; SHP[0]; '
             'PUSHB[0] 1;', ['TH115']),
            ('入口不足 SHP[0] は TH115 維持',
             'SHP[0];', ['TH115']),
            ('loop未知 SHP[0] は TH115 維持',
             'MPPEM[]; SLOOP[]; PUSHB[0] 0; SHP[0];',
             ['TH115']),
            ('CALL 含みブロックは TH115 維持',
             'PUSHB[0] 0; CALL[]; PUSHB[0] 8; SRP2[]; '
             'PUSHB[0] 0; SHP[0];', ['TH115']),
            ('静的禁止 RS は TH116 優先',
             'PUSHB[0] 100; RS[]; POP[]; '
             'PUSHB[0] 8; SRP2[]; PUSHB[0] 0; SHP[0];',
             ['TH116']),
            ('CVT添字未証明と RP8 は TH025 (同一ブロック)',
             'PUSHB[0] 8; SRP2[]; PUSHB[0] 0; SHP[0]; '
             'PUSHB[0] 1; NEG[]; RCVT[]; POP[];',
             ['TH025']),
            ('輪郭1と RP100 は TH025 (同一ブロック)',
             'PUSHB[0] 100; SRP2[]; PUSHB[0] 1; SHC[0];',
             ['TH025']),
    ]:
        r = glyph_asm(asm)
        check(f'優先: {name}', r.codes == want, f"({r.codes})")

    # --- Modify ソース経路: 入力グリフの点数で TH025 ---
    # H は12頂点+phantom 4点で有効点0〜15。
    # 既存 maxTwilightPoints=16 は不変。
    for name, src, want in [
            ('H SRP2=16 SHP[0]',
             'glyph("H") { unsafe(AllowStackGlitch) '
             '{ asm { PUSHB[0] 16; SRP2[]; '
             'PUSHB[0] 0; SHP[0]; } } '
             + MALIGN + ' }', 'TH025'),
            ('H 入口RP2未知 SHP[0] は従来どおり (残FAIL)',
             'glyph("H") { unsafe(AllowStackGlitch) '
             '{ asm { PUSHB[0] 0; SHP[0]; } } '
             + MALIGN + ' }', None),
            ('prep RPゾーン1 点0',
             'prep { unsafe(AllowStackGlitch) { asm { '
             'PUSHB[0] 0; SZP2[]; PUSHB[0] 0; SRP2[]; '
             'PUSHB[0] 0; SHP[0]; } } } '
             'glyph("H") { ' + MALIGN + ' }', 'TH025'),
            ('グリフ呼出関数 SRP2=16 SHP[0]',
             'fpgm { fn f() { unsafe(AllowStackGlitch) '
             '{ asm { PUSHB[0] 16; SRP2[]; '
             'PUSHB[0] 0; SHP[0]; } } } } '
             'glyph("H") { compute { f(); } ' + MALIGN + ' }',
             'TH025'),
            ('H SRP2=15 SHP[0] は受理',
             'glyph("H") { unsafe(AllowStackGlitch) '
             '{ asm { PUSHB[0] 15; SRP2[]; '
             'PUSHB[0] 0; SHP[0]; } } '
             + MALIGN + ' }', None),
            ('H SRP2=MIN(MPPEM,15) SHP[0] は受理',
             'glyph("H") { unsafe(AllowStackGlitch) '
             '{ asm { MPPEM[]; PUSHB[0] 15; MIN[]; '
             'SRP2[]; PUSHB[0] 0; SHP[0]; } } '
             + MALIGN + ' }', None),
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
            ('SRP2=7 SHP[0]',
             f'glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 7; SRP2[]; '
             f'PUSHB[0] 0; SHP[0]; }} }} {ALIGN} }}',
             'adfead25e63a17d2'),
            ('SRP2=MIN(MPPEM,7) SHP[0]',
             f'glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ MPPEM[]; PUSHB[0] 7; MIN[]; '
             f'SRP2[]; PUSHB[0] 0; SHP[0]; }} }} '
             f'{ALIGN} }}', '4401d0396ebc3e99'),
            ('SRP2 クランプ[0,7] SHP[0]',
             f'glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ MPS[]; PUSHB[0] 0; MAX[]; '
             f'PUSHB[0] 7; MIN[]; SRP2[]; '
             f'PUSHB[0] 0; SHP[0]; }} }} {ALIGN} }}',
             'ca518acfa325bc35'),
            ('SRP0=7 ALIGNRP',
             f'glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 7; SRP0[]; '
             f'PUSHB[0] 0; ALIGNRP[]; }} }} {ALIGN} }}',
             'abd7d315ca290c9d'),
            ('SRP1=7 SHP[1]',
             f'glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 7; SRP1[]; '
             f'PUSHB[0] 0; SHP[1]; }} }} {ALIGN} }}',
             'f99873ca6acf8904'),
            ('SRP2=7 SHC[0]',
             f'glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 7; SRP2[]; '
             f'PUSHB[0] 0; SHC[0]; }} }} {ALIGN} }}',
             'd0321a59e9076523'),
            ('ZP1=0 SRP2=100 SHP[0] twilight',
             f'glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 0; SZP1[]; '
             f'PUSHB[0] 100; SRP2[]; '
             f'PUSHB[0] 0; SHP[0]; }} }} {ALIGN} }}',
             'e7093b96c02f20f2'),
            ('グリフ呼出関数 SRP2=7 SHP[0]',
             'fpgm { fn f() { unsafe(AllowStackGlitch) '
             '{ asm { PUSHB[0] 7; SRP2[]; '
             'PUSHB[0] 0; SHP[0]; } } } } '
             f'glyph("A") {{ compute {{ f(); }} {ALIGN} }}',
             '96638d5332702866'),
            ('Alignのみ', f'glyph("A") {{ {ALIGN} }}',
             '9d2643200f39f2b7'),
    ]:
        r = fullpath.compile_source(src)
        got = hashlib.sha256(r.font_bytes or b'').hexdigest()
        check(f'font_bytes: {name}不変',
              r.codes == [] and got.startswith(prefix),
              f"({r.codes}, {got[:12]}…)")
    for name, asm, prefix in [
            ('Modify H SRP2=15 SHP[0]',
             'PUSHB[0] 15; SRP2[]; PUSHB[0] 0; SHP[0];',
             'ebf8f20cf734e52a'),
            ('Modify H SRP2=MIN(MPPEM,15) SHP[0]',
             'MPPEM[]; PUSHB[0] 15; MIN[]; SRP2[]; '
             'PUSHB[0] 0; SHP[0];',
             '0adbe7498ff27001'),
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
