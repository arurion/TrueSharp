#!/usr/bin/env python3
"""compiler78: K05 残FAIL修正 (系統B)。

対象は compiler77 系統B 残FAIL「Zone 0 点の RP 間接参照の
未知・負・無界・下界未証明」である。compiler77 は直接参照
を区間 [0, 65,534] の証明で止めたが、RP 成分は上界しか
持たなかったため、RP 経由の間接参照
(SHP/IP/ALIGNRP/MDRP/MIRP/MSIRP/SHC/SHZ) は証明できなく
ても診断なく受理されていた (実測: glyph 入口 RP1 未知の
SHP[1]・負/無界 SRP1 後 SHP[1] は twilight 計上 0、
下界未証明 MIN(MPS,5) SRP1 後は上界+1=6 点計上のまま
受理され、実行時の負値・確保外の値では範囲外 Zone 0
アクセスのままだった。Modify ソース経路でも同形が受理
された)。

是正は RP 成分へ証明区間 [下界, 上界] を持たせるもので
ある (compiler41 の上界計上・compiler42 の区間・
compiler77 の直接参照境界の踏襲)。SRP/MDAP/MIAP/
MDRP/MIRP/MSIRP の点オペランド区間を RP へ保存し、
合流 (asm IF・言語 if/else・ループ・条件付き may 呼出の
復元との合流・MDRP/MIRP flag 未知の RP0) は区間包
(小さい方の下界・大きい方の上界、各端は両側で証明
できる場合のみ) を取る。間接参照は直接参照と同じ
zone0_ref を通し、区間 [0, 65,534] 内と証明できる RP
だけを通す (要求量は従来どおり上界+1 点、上界 65,534 超
は compiler76 のとおり要求量経由で TH109)。証明できない
RP (未知入口・片枝のみ SRP の合流・負・無界・下界未証明)
は既存の twilight 確保診断 TH109 で止める (新規診断
コードなし)。到達可能な prep / グリフ / 関数の asm が
対象で、死関数の asm は出力されないため従来どおり計上も
診断もしない。スタック効果が確定しないブロックは従来
どおり TH115 が先に立ち、静的禁止 WS/RS は TH116 が優先
する (上界 65,534 超の要求量経由 TH109 は compiler76 の
優先順位を維持する)。Modify ソース経路も同じ解析を通り、
直接参照と同様に TH109 で止まる。

証明できる参照の既存受理は維持する: MIN クランプ
[0,5]・クランプ [0,5]・定数・IF 合流 5/7・prep/fn 入口
RP=0・prep 片枝 SRP の合流 [0,5]・条件付き may 呼出後の
[0,5] 保持・常時復元呼出後の RP=0・未知ゾーンでも証明
できる RP は従来どおり計上・受理され、ZP=1 (Zone 0 で
ないことが証明できる) の負・無界 RP は従来どおり非計上
で受理される。未知ゾーンの証明できない RP は直接参照と
同様に安全側で TH109 になる (実行時ゾーンが 1 なら過剰
拒否)。正常入力の生成バイトは不変で、是正前実測
ハッシュで固定する。旧期待の変更は、残FAILとして固定
されていた証明できない RP 間接参照の受理のみであり、
これは本弾で閉じる対象そのものである (該当テストを
TH109 へ更新し、理由を明記した)。緩和はしていない。
modify/modify_proto.py 系 (系統A) と仕様本文には触れて
いない。

残FAIL: 保持命令列 (Modify 既存命令列) の twilight
要求 65,535 頭打ち、直接 Payload の Zone 0 参照
(呼出側申告の範囲)、ABS(MPS) のように実行時はほぼ
非負でも区間証明できない形を SRP 経由で参照する形・
未知ゾーンで実行時ゾーンが 1 の形などの安全側過剰拒否、
入口スタック・呼出・ジャンプ越しの状態など compiler77
残FAILのうち本弾で触れていないもの。ガード挿入は行わ
ない。失敗は FAIL 明示・非0終了。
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
# RP1 を ZP0=0 で参照する形 (点 0 の直接参照は ZP2=1)。
REF = 'PUSHB[0] 0; SZP0[]; PUSHB[0] 0; SHP[1];'
# compiler81: prep にはゾーン1の点がないため、prep 内の
# REF は SHP の点を twilight (ZP2=0) に置く。
REF_PREP = 'PUSHB[0] 0; SZP2[]; ' + REF
NEG_SRP = 'PUSHB[0] 1; NEG[]; SRP1[]; ' + REF
UNB_SRP = 'MPPEM[]; SRP1[]; ' + REF
# 定数 65534 / 65535 の構築 (PUSHW は int16 まで)。
C65534 = 'PUSHW[0] 32767; PUSHW[0] 32767; ADD[];'
C65535 = C65534 + ' PUSHB[0] 1; ADD[];'
F_FN = ('fn f() -> int { unsafe(AllowStackGlitch) '
        '{ asm { ROFF[]; } } return 1; } ')


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def glyph_asm(asm: str):
    return fullpath.compile_source(
        f'glyph("A") {{ unsafe(AllowStackGlitch) '
        f'{{ asm {{ {asm} }} }} {ALIGN} }}')


def expect_th109(name, r):
    check(name, r.codes == ['TH109'] and not r.font_bytes,
          f"({r.codes}, twilight={r.resource.get('twilight')})")


def expect_twilight(name, r, want):
    maxp = None
    if r.font_bytes:
        maxp = TTFont(io.BytesIO(r.font_bytes))[
            'maxp'].maxTwilightPoints
    check(name,
          r.codes == [] and r.resource.get('twilight') == want
          and maxp == want,
          f"({r.codes}, twilight={r.resource.get('twilight')}, "
          f"maxp={maxp})")


def main() -> int:
    # --- 是正前の受理形: 未知・負・無界・下界未証明の RP ---
    # いずれも是正前は codes=[] で、計上 0 (下界未証明の
    # 有界形は上界+1 点計上) のまま範囲外参照命令列が
    # 出力されていた (実測)。
    for name, asm in [
            ('glyph入口 RP1未知 SHP[1] ZP0=0', REF),
            ('glyph入口 RP0未知 ALIGNRP ZP0=0',
             'PUSHB[0] 0; SZP0[]; PUSHB[0] 0; ALIGNRP[];'),
            ('glyph入口 RP未知 IP SZPS=0',
             'PUSHB[0] 0; SZPS[]; PUSHB[0] 0; IP[];'),
            ('glyph入口 RP0未知 MDRP ZP0=0',
             'PUSHB[0] 0; SZP0[]; PUSHB[0] 0; MDRP[0];'),
            ('glyph入口 RP1未知 SHC[1] ZP0=0',
             'PUSHB[0] 0; SZP0[]; PUSHB[0] 0; SHC[1];'),
            ('glyph入口 RP1未知 SHZ[1] ZP0=0',
             'PUSHB[0] 0; SZP0[]; PUSHB[0] 0; SHZ[1];'),
            ('glyph入口 RP2未知 SHP[0] ZP1=0',
             'PUSHB[0] 0; SZP1[]; PUSHB[0] 0; SHP[0];'),
            ('BYTE SHP[1] 入口 RP1未知',
             'PUSHB[0] 0; SZP0[]; PUSHB[0] 0; BYTE 0x33;'),
            ('負 SRP1=-1 後 SHP[1]', NEG_SRP),
            ('無界 SRP1=MPPEM 後 SHP[1]', UNB_SRP),
            ('下界未証明 SRP1=MIN(MPS,5) 後 SHP[1]',
             'MPS[]; PUSHB[0] 5; MIN[]; SRP1[]; ' + REF),
            ('区間[-1,4] SRP1 後 SHP[1]',
             'MPPEM[]; PUSHB[0] 5; MIN[]; PUSHB[0] 1; SUB[]; '
             'SRP1[]; ' + REF),
            ('負上界 SRP1=MIN(MPPEM,-1) 後 SHP[1]',
             'MPPEM[]; PUSHB[0] 1; NEG[]; MIN[]; SRP1[]; '
             + REF),
            ('下界0・無界 SRP1=MAX(MPPEM,0) 後 SHP[1]',
             'MPPEM[]; PUSHB[0] 0; MAX[]; SRP1[]; ' + REF),
            ('IF 片枝のみ SRP1=5 (入口未知と合流)',
             'PUSHB[0] 1; IF[]; PUSHB[0] 5; SRP1[]; EIF[]; '
             + REF),
            ('IF 合流 SRP1=5/-1',
             'PUSHB[0] 1; IF[]; PUSHB[0] 5; ELSE[]; '
             'PUSHB[0] 1; NEG[]; EIF[]; SRP1[]; ' + REF),
            ('IF 合流 SRP1=5/MPPEM',
             'PUSHB[0] 1; IF[]; PUSHB[0] 5; ELSE[]; MPPEM[]; '
             'EIF[]; SRP1[]; ' + REF),
            ('未知ゾーン 入口 RP1未知 SHP[1]',
             'MPPEM[]; PUSHB[0] 1; MIN[]; SZP0[]; '
             'PUSHB[0] 0; SHP[1];'),
            ('GC 由来 SRP1 後 SHP[1]',
             'PUSHB[0] 5; GC[0]; SRP1[]; ' + REF),
            ('RCVT 由来 SRP1 後 SHP[1]',
             'PUSHB[0] 0; RCVT[]; SRP1[]; ' + REF),
            ('ABS(MPS) は区間証明不能 (過剰拒否)',
             'MPS[]; ABS[]; PUSHB[0] 5; MIN[]; SRP1[]; '
             + REF),
            ('MDAP 負点で RP 更新後 SHP[1]',
             'PUSHB[0] 0; SZP0[]; PUSHB[0] 1; NEG[]; MDAP[0]; ' + REF),
            ('MDAP 無界点で RP 更新後 SHP[1]',
             'PUSHB[0] 0; SZP0[]; MPPEM[]; MDAP[0]; ' + REF),
            ('MIAP 負点で RP 更新後 SHP[1]',
             'PUSHB[0] 0; SZP0[]; PUSHB[0] 1; NEG[]; PUSHB[0] 0; MIAP[0]; '
             + REF),
            ('MDRP 負点 RP2 後 SHP[0] ZP1=0',
             'PUSHB[0] 0; SZP1[]; PUSHB[0] 1; NEG[]; MDRP[0]; PUSHB[0] 0; '
             'SZP1[]; PUSHB[0] 0; SHP[0];'),
            ('MSIRP 負点 RP2 後 SHP[0] ZP1=0',
             'PUSHB[0] 0; SZP1[]; PUSHB[0] 1; NEG[]; PUSHB[0] 64; MSIRP[0]; '
             'PUSHB[0] 0; SZP1[]; PUSHB[0] 0; SHP[0];'),
            ('MDRP flag0 点5でも RP0 入口未知 ALIGNRP',
             'PUSHB[0] 5; MDRP[0]; PUSHB[0] 0; SZP0[]; '
             'PUSHB[0] 0; ALIGNRP[];'),
    ]:
        expect_th109(f'証明不能: {name} -> TH109',
                     glyph_asm(asm))
    # compiler82: ゾーン未知・負RPは同一ブロックで
    # TH025 が TH109 に優先する。
    r = glyph_asm('PUSHB[0] 1; NEG[]; SRP1[]; MPPEM[]; '
                  'PUSHB[0] 1; MIN[]; SZP0[]; '
                  'PUSHB[0] 0; SHP[1];')
    check('証明不能: 未知ゾーン 負 RP1 SHP[1] -> TH025',
          r.codes == ['TH025'] and not r.font_bytes,
          f"({r.codes})")

    # --- 文脈: prep / 到達可能関数 / 言語制御 / 複数ブロック ---
    expect_th109('文脈: prep 負 SRP 後 SHP -> TH109',
                 fullpath.compile_source(
                     'prep { unsafe(AllowStackGlitch) { asm { '
                     f'PUSHB[0] 1; NEG[]; SRP1[]; {REF_PREP} '
                     '} } } '
                     f'glyph("A") {{ {ALIGN} }}'))
    expect_th109('文脈: prep 無界 SRP 後 SHP -> TH109',
                 fullpath.compile_source(
                     'prep { unsafe(AllowStackGlitch) { asm { '
                     f'MPPEM[]; SRP1[]; {REF_PREP} }} }} }} '
                     f'glyph("A") {{ {ALIGN} }}'))
    expect_th109('文脈: 到達可能関数 負 RP -> TH109',
                 fullpath.compile_source(
                     'fpgm { fn f() { unsafe(AllowStackGlitch) '
                     f'{{ asm {{ {NEG_SRP} }} }} }} }} '
                     f'glyph("A") {{ compute {{ f(); }} '
                     f'{ALIGN} }}'))
    expect_th109('文脈: 推移到達関数 無界 RP -> TH109',
                 fullpath.compile_source(
                     'fpgm { fn f() { unsafe(AllowStackGlitch) '
                     f'{{ asm {{ {UNB_SRP} }} }} }} '
                     'fn g() { f(); } } '
                     f'glyph("A") {{ compute {{ g(); }} '
                     f'{ALIGN} }}'))
    expect_th109('文脈: 言語 if 片枝のみ SRP1=5 後参照',
                 fullpath.compile_source(
                     'glyph("A") { compute { if (true) { '
                     'unsafe(AllowStackGlitch) { asm { '
                     'PUSHB[0] 5; SRP1[]; } } } } '
                     'unsafe(AllowStackGlitch) { asm { '
                     f'{REF} }} }} {ALIGN} }}'))
    expect_th109('文脈: while 内 入口 RP 未知参照',
                 fullpath.compile_source(
                     'glyph("A") { compute { var i: int = 0; '
                     'while (i < 1) { unsafe(AllowStackGlitch) '
                     f'{{ asm {{ {REF} }} }} '
                     'i = i + 1; } } '
                     f'{ALIGN} }}'))
    expect_th109('文脈: 第2ブロックの負 RP -> TH109',
                 fullpath.compile_source(
                     'glyph("A") { unsafe(AllowStackGlitch) '
                     '{ asm { PUSHB[0] 5; SRP1[]; '
                     f'{REF} }} }} '
                     'unsafe(AllowStackGlitch) { asm { '
                     f'{NEG_SRP} }} }} '
                     f'{ALIGN} }}'))
    # 死関数の asm は出力されないため従来どおり無診断・
    # 無計上で、生成バイトは Align のみと一致する。
    r = fullpath.compile_source(
        'fpgm { fn f() { unsafe(AllowStackGlitch) { asm { '
        f'{NEG_SRP} }} }} }} }} '
        f'glyph("A") {{ {ALIGN} }}')
    got = hashlib.sha256(r.font_bytes or b'').hexdigest()
    check('文脈: 死関数の負 RP は無診断・バイト不変',
          r.codes == [] and r.resource.get('twilight') == 0
          and got.startswith('9d2643200f39f2b7'),
          f"({r.codes}, twilight={r.resource.get('twilight')}, "
          f"{got[:12]}…)")

    # --- 正常形と境界: 証明できる RP は従来どおり受理 ---
    expect_twilight('正常: SRP1=[0,5] MIN(MPPEM,5) 後 SHP',
                    glyph_asm('MPPEM[]; PUSHB[0] 5; MIN[]; '
                              'SRP1[]; ' + REF),
                    6)
    expect_twilight('正常: SRP1=クランプ[0,5] 後 SHP',
                    glyph_asm('MPS[]; PUSHB[0] 0; MAX[]; '
                              'PUSHB[0] 5; MIN[]; SRP1[]; '
                              + REF),
                    6)
    expect_twilight('正常: SRP1=定数5 後 SHP',
                    glyph_asm('PUSHB[0] 5; SRP1[]; ' + REF), 6)
    expect_twilight('正常: IF 合流 SRP1=5/7 後 SHP',
                    glyph_asm('PUSHB[0] 1; IF[]; PUSHB[0] 5; '
                              'ELSE[]; PUSHB[0] 7; EIF[]; '
                              'SRP1[]; ' + REF),
                    8)
    expect_twilight('正常: IF 両枝 SRP1=5/7 後 SHP',
                    glyph_asm('PUSHB[0] 1; IF[]; PUSHB[0] 5; '
                              'SRP1[]; ELSE[]; PUSHB[0] 7; '
                              'SRP1[]; EIF[]; ' + REF),
                    8)
    expect_twilight('正常: prep 入口 RP1=0 SHP',
                    fullpath.compile_source(
                        'prep { unsafe(AllowStackGlitch) '
                        f'{{ asm {{ {REF_PREP} }} }} }} '
                        f'glyph("A") {{ {ALIGN} }}'),
                    1)
    expect_twilight('正常: fn 入口 RP1=0 SHP',
                    fullpath.compile_source(
                        'fpgm { fn f() { unsafe(AllowStackGlitch) '
                        f'{{ asm {{ {REF} }} }} }} }} '
                        'glyph("A") { compute { f(); } '
                        f'{ALIGN} }}'),
                    1)
    # prep 入口 RP1=0 との合流は [0,5] で証明できる。
    expect_twilight('正常: prep 片枝 SRP1=5 は合流[0,5]',
                    fullpath.compile_source(
                        'prep { unsafe(AllowStackGlitch) '
                        '{ asm { PUSHB[0] 1; IF[]; PUSHB[0] 5; '
                        f'SRP1[]; EIF[]; {REF_PREP} }} }} }} '
                        f'glyph("A") {{ {ALIGN} }}'),
                    6)
    expect_twilight('正常: ブロック跨ぎ SRP1=[0,5] 後 SHP',
                    fullpath.compile_source(
                        'glyph("A") { unsafe(AllowStackGlitch) '
                        '{ asm { MPPEM[]; PUSHB[0] 5; MIN[]; '
                        'SRP1[]; } } '
                        'unsafe(AllowStackGlitch) { asm { '
                        f'{REF} }} }} {ALIGN} }}'),
                    6)
    expect_twilight('正常: 言語 if 両枝 SRP1=5/7 後 SHP',
                    fullpath.compile_source(
                        'glyph("A") { compute { '
                        'if (true) { unsafe(AllowStackGlitch) '
                        '{ asm { PUSHB[0] 5; SRP1[]; } } } '
                        'else { unsafe(AllowStackGlitch) '
                        '{ asm { PUSHB[0] 7; SRP1[]; } } } } '
                        'unsafe(AllowStackGlitch) { asm { '
                        f'{REF} }} }} {ALIGN} }}'),
                    8)
    # 条件付き may 呼出は復元 0 との合流で [0,5] を保持し、
    # 常時復元呼出は RP1=0 に確定する (compiler41 の上界
    # 保持を下界込みで維持)。
    pre = ('unsafe(AllowStackGlitch) { asm { MPPEM[]; '
           'PUSHB[0] 5; MIN[]; SRP1[]; } } ')
    post = ('unsafe(AllowStackGlitch) { asm { ' + REF
            + ' } } ')
    expect_twilight(
        '正常: 条件付き may 呼出後も RP1=[0,5]',
        fullpath.compile_source(
            f'fpgm {{ {F_FN} fn g(c: int) -> int '
            '{ if (c == 1) { return f(); } return 2; } } '
            f'glyph("A") {{ {pre} compute '
            f'{{ var z: int = g(1); }} {post} {ALIGN} }}'),
        6)
    expect_twilight(
        '正常: 常時復元呼出後は RP1=0',
        fullpath.compile_source(
            f'fpgm {{ {F_FN} fn g() -> int {{ return f(); }} }} '
            f'glyph("A") {{ {pre} compute '
            f'{{ var z: int = g(); }} {post} {ALIGN} }}'),
        1)
    expect_twilight('正常: MDRP 点5 RP2 後 SHP[0]',
                    glyph_asm('PUSHB[0] 5; MDRP[0]; '
                              'PUSHB[0] 0; SZP1[]; '
                              'PUSHB[0] 0; SHP[0];'),
                    6)
    expect_twilight('正常: MIRP 点[0,5] RP2 後 SHP[0]',
                    glyph_asm('MPPEM[]; PUSHB[0] 5; MIN[]; '
                              'PUSHB[0] 0; MIRP[0]; '
                              'PUSHB[0] 0; SZP1[]; '
                              'PUSHB[0] 0; SHP[0];'),
                    6)
    expect_twilight('正常: MDRP[16] 点5 RP0 後 ALIGNRP',
                    glyph_asm('PUSHB[0] 5; MDRP[16]; '
                              'PUSHB[0] 0; SZP0[]; '
                              'PUSHB[0] 0; ALIGNRP[];'),
                    6)
    expect_twilight('正常: SRP0=[0,5] MDRP 参照 ZP0=0',
                    glyph_asm('MPPEM[]; PUSHB[0] 5; MIN[]; '
                              'SRP0[]; PUSHB[0] 0; SZP0[]; '
                              'PUSHB[0] 0; MDRP[0];'),
                    6)
    expect_twilight('正常: 未知ゾーンでも証明 RP1=5 は計上',
                    glyph_asm('PUSHB[0] 5; SRP1[]; MPPEM[]; '
                              'PUSHB[0] 1; MIN[]; SZP0[]; '
                              'PUSHB[0] 0; SHP[1];'),
                    6)
    # compiler82: ZP=1 の負・無界RPはゾーン1点番号と
    # して TH025 (旧期待は非計上で受理の残FAIL固定)。
    for name, asm in [
            ('ZP=1 負 RP SHP',
             'PUSHB[0] 1; NEG[]; SRP1[]; PUSHB[0] 0; SHP[1];'),
            ('ZP=1 無界 RP SHP',
             'MPPEM[]; SRP1[]; PUSHB[0] 0; SHP[1];')]:
        r = glyph_asm(asm)
        check(f'証明不能: {name} -> TH025',
              r.codes == ['TH025'] and not r.font_bytes,
              f"({r.codes})")
    expect_twilight('境界: SRP1=[0,65534] は65535点で受理',
                    glyph_asm(f'MPPEM[]; {C65534} MIN[]; '
                              'SRP1[]; ' + REF),
                    65535)
    expect_th109('境界: SRP1=[0,65535] は従来どおりTH109',
                 glyph_asm(f'MPPEM[]; {C65535} MIN[]; '
                           'SRP1[]; ' + REF))
    expect_th109('境界: 下界未証明・上界65535 SRP1 はTH109',
                 glyph_asm(f'MPS[]; {C65535} MIN[]; '
                           'SRP1[]; ' + REF))

    # --- 優先順位: TH115 / TH116 は従来どおり先に立つ ---
    for name, asm, want in [
            ('漏れブロック負 RP は TH115 維持',
             NEG_SRP + ' PUSHB[0] 0;', ['TH115']),
            ('入口不足 SHP は TH115 維持',
             'PUSHB[0] 0; SZP0[]; SHP[1];', ['TH115']),
            ('CALL 含みブロックは TH115 維持',
             'PUSHB[0] 0; CALL[]; ' + NEG_SRP, ['TH115']),
            ('loop 未知 SHP は TH115 維持',
             'MPPEM[]; SLOOP[]; ' + REF, ['TH115']),
            ('静的禁止 RS は TH116 優先',
             'PUSHB[0] 100; RS[]; POP[]; ' + UNB_SRP,
             ['TH116']),
            # 上界超過は要求量経由で compiler76 のとおり
            # TH115 より先に TH109 が立つ (下界未証明でも)。
            ('下界未証明・上界65535漏れでも TH109 '
             '(compiler76 維持)',
             f'MPS[]; {C65535} MIN[]; SRP1[]; {REF} '
             'PUSHB[0] 0;', ['TH109']),
    ]:
        r = glyph_asm(asm)
        check(f'優先: {name}',
              r.codes == want, f"({r.codes})")

    # --- Modify ソース経路: 直接参照と同様 TH109 ---
    for name, asm, want in [
            ('glyph入口 RP1未知 SHP', REF, 'TH109'),
            ('負 SRP 後 SHP', NEG_SRP, 'TH109'),
            ('無界 SRP 後 SHP', UNB_SRP, 'TH109'),
            ('下界未証明 SRP 後 SHP',
             'MPS[]; PUSHB[0] 5; MIN[]; SRP1[]; ' + REF,
             'TH109'),
            ('証明 SRP1=[0,5] 後 SHP',
             'MPPEM[]; PUSHB[0] 5; MIN[]; SRP1[]; ' + REF,
             None),
    ]:
        code = None
        maxp = None
        try:
            with tempfile.TemporaryDirectory() as td:
                out = str(Path(td) / 'o.ttf')
                srcmod.modify_source(
                    DEJAVU, out, mp.ModifyConfig(),
                    'glyph("H") { unsafe(AllowStackGlitch) '
                    f'{{ asm {{ {asm} }} }} {MALIGN} }}')
                maxp = TTFont(out)['maxp'].maxTwilightPoints
        except Exception as e:  # noqa: BLE001
            code = getattr(e, 'code', None)
        if want is None:
            # 既存 maxTwilightPoints=16 が要求 6 点を上回る
            # ため宣言は既存値のまま (是正前実測ハッシュは
            # 下の分類不変形で固定する)。
            check(f'Modify実経路: {name} は受理・宣言不変',
                  code is None and maxp == 16,
                  f"({code}, maxp={maxp})")
        else:
            check(f'Modify実経路: {name} は {want}',
                  code == want, f"({code})")

    # --- 分類不変形のハッシュ一致 (是正前実測) ---
    for name, src, prefix in [
            ('Standalone単独SHP1',
             f'glyph("A") {{ {SHP1} {ALIGN} }}',
             'a3b67c187929913b'),
            ('Standalone Alignのみ',
             f'glyph("A") {{ {ALIGN} }}',
             '9d2643200f39f2b7'),
            ('SRP1=[0,5] SHP',
             'glyph("A") { unsafe(AllowStackGlitch) { asm { '
             'MPPEM[]; PUSHB[0] 5; MIN[]; SRP1[]; '
             f'{REF} }} }} {ALIGN} }}',
             '7d1760180096358f'),
            ('SRP1=クランプ[0,5] SHP',
             'glyph("A") { unsafe(AllowStackGlitch) { asm { '
             'MPS[]; PUSHB[0] 0; MAX[]; PUSHB[0] 5; MIN[]; '
             f'SRP1[]; {REF} }} }} {ALIGN} }}',
             '4a7a6347aec713cf'),
            ('SRP1=定数5 SHP',
             'glyph("A") { unsafe(AllowStackGlitch) { asm { '
             f'PUSHB[0] 5; SRP1[]; {REF} }} }} {ALIGN} }}',
             'e1580801bf21a42d'),
            ('IF合流 SRP1=5/7 SHP',
             'glyph("A") { unsafe(AllowStackGlitch) { asm { '
             'PUSHB[0] 1; IF[]; PUSHB[0] 5; ELSE[]; '
             'PUSHB[0] 7; EIF[]; SRP1[]; '
             f'{REF} }} }} {ALIGN} }}',
             '82316e935f176dab'),
            ('RP上界65534 SHP',
             'glyph("A") { unsafe(AllowStackGlitch) { asm { '
             f'MPPEM[]; {C65534} MIN[]; SRP1[]; {REF} '
             f'}} }} {ALIGN} }}',
             'cca47f8be0e232c2'),
            ('prep入口 RP1=0 SHP',
             'prep { unsafe(AllowStackGlitch) { asm { '
             f'{REF_PREP} }} }} }} glyph("A") {{ {ALIGN} }}',
             '134317684b0393da'),
            # compiler82: ZP=1負RPは TH025 になったため、
            # 有効範囲内の SRP1=7 形へ置換 (意図保持)。
            ('ZP=1 SRP1=7 SHP',
             'glyph("A") { unsafe(AllowStackGlitch) { asm { '
             'PUSHB[0] 7; SRP1[]; PUSHB[0] 0; '
             f'SHP[1]; }} }} {ALIGN} }}',
             'f99873ca6acf8904'),
            ('MDRP点5 RP2 SHP[0]',
             'glyph("A") { unsafe(AllowStackGlitch) { asm { '
             'PUSHB[0] 5; MDRP[0]; PUSHB[0] 0; SZP1[]; '
             f'PUSHB[0] 0; SHP[0]; }} }} {ALIGN} }}',
             '00060a27539705f2'),
    ]:
        r = fullpath.compile_source(src)
        got = hashlib.sha256(r.font_bytes or b'').hexdigest()
        check(f'font_bytes: {name}不変',
              r.codes == [] and got.startswith(prefix),
              f"({r.codes}, {got[:12]}…)")
    for name, asm, prefix in [
            ('Modify既定SHP1', 'PUSHB[0] 0; SHP[1];',
             '53c105f0ba31503a'),
            ('Modify証明 SRP1=[0,5] SHP',
             'MPPEM[]; PUSHB[0] 5; MIN[]; SRP1[]; ' + REF,
             '79b7850dffc5f130'),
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
                  got.startswith(prefix),
                  f"({got[:12]}…)")

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
