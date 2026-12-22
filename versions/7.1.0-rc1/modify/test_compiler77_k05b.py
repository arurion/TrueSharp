#!/usr/bin/env python3
"""compiler77: K05 残FAIL縮小 (系統B)。

対象は compiler76 系統B 残FAIL「Zone 0 点 (twilight)
の負・無界・上界の証明できない動的点番号」のうち
直接参照である。compiler41 は上界が証明できる動的
点番号をその上界で twilight 計上し、compiler76 は
上界 65,534 超の頭打ちを TH109 化したが、負の定数点
と上界の証明できない動的点 (MPPEM そのもの等) は
計上 0 のまま診断なく受理され、さらに下界を見て
いなかったため MIN(MPS, 5) や 5 - MPPEM のような
「上界はあるが負になり得る」点も上界+1 点を確保
したうえで受理され、実行時の負値・確保外の値では
範囲外 Zone 0 アクセスのままだった。

是正は compiler74 系統B (Standalone asm の負・無界
CVT 添字) の区間証明方式を Zone 0 直接参照へ踏襲
したものである。asm 抽象解析 (_asm_analyze) の区間
[下界, 上界] で、点が [0, 65,534] 内と証明できる
直接参照だけを通し (要求量は従来どおり上界+1 点、
上界 65,534 超は compiler76 のとおり要求量経由で
TH109)、証明できない直接参照 (負定数・下界が負/
未証明・上界未証明) は既存の twilight 確保診断
TH109 で止める (新規診断コードなし)。到達可能な
prep / グリフ / 関数の asm が対象で、死関数の asm は
出力されないため従来どおり計上も診断もしない。
スタック効果が確定しないブロックは従来どおり
TH115 が先に立ち、静的禁止 WS/RS は TH116 が優先
する (上界 65,534 超の要求量経由 TH109 は compiler76
の優先順位を維持する)。Modify ソース経路も同じ解析
を通り、定数点・上界超過と同様に TH109 で止まる
(CVT 側の TH073 とは異なり twilight 要求は Modify
でも生成側の確保量である)。

RP 間接参照 (SHP[1] の RP1 等) は対象外で残FAILの
ままである。RP 成分は上界しか持たないため、未知 RP
(glyph 入口等)・無界/下界未証明の SRP 由来 RP は
従来どおり計上できないか上界のみで計上される。
保持命令列 (modify_proto 側) の twilight 頭打ちにも
触れていない。

compiler78 追記: 上記 RP 間接参照の残FAILは閉じ、
TH109 となった (本ファイルの残FAIL維持固定3件を
更新。詳細は test_compiler78_k05b.py)。

正常入力 (証明できる点・ZP=1・asm 無し・死関数) の
生成バイトは不変で、ハッシュで固定する。旧期待の
変更は、残FAILとして固定されていた負・無界・下界
未証明の直接参照の受理のみであり、これは本弾で
閉じる対象そのものである (該当テストを TH109 へ
更新し、理由を明記した)。緩和はしていない。

残FAIL: RP 間接参照の未知・負・無界・下界未証明、
保持命令列の twilight 要求 65,535 頭打ち、直接
Payload の Zone 0 参照 (呼出側申告の範囲)、ABS(MPS)
のように実行時はほぼ非負でも区間証明できない形・
未知ゾーンで実行時ゾーンが 1 の形などの安全側過剰
拒否、入口スタック・呼出・ジャンプ越しの状態など
compiler76 残FAILのうち本弾で触れていないもの。
ガード挿入は行わない。失敗は FAIL 明示・非0終了。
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
# 定数 65534 / 65535 の構築 (PUSHW は int16 まで)。
C65534 = 'PUSHW[0] 32767; PUSHW[0] 32767; ADD[];'
C65535 = C65534 + ' PUSHB[0] 1; ADD[];'
NEG_GC = ('PUSHB[0] 0; SZP2[]; PUSHB[0] 1; NEG[]; '
          'GC[0]; POP[];')
UNB_GC = 'PUSHB[0] 0; SZP2[]; MPPEM[]; GC[0]; POP[];'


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
    # --- 是正前の受理形: 負・無界・下界未証明の直接参照 ---
    # いずれも是正前は codes=[] で、計上 0 (下界未証明の
    # 有界形は上界+1 点計上) のまま範囲外参照命令列が
    # 出力されていた (実測)。
    for name, asm in [
            ('負定数点 GC ZP2=0', NEG_GC),
            ('無界 MPPEM GC ZP2=0', UNB_GC),
            ('下界未証明 MIN(MPS,5) GC',
             'PUSHB[0] 0; SZP2[]; MPS[]; PUSHB[0] 5; MIN[]; '
             'GC[0]; POP[];'),
            ('下界0・無界 MAX(MPPEM,0) GC',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHB[0] 0; MAX[]; '
             'GC[0]; POP[];'),
            ('下界未証明 5-MPPEM GC',
             'PUSHB[0] 0; SZP2[]; PUSHB[0] 5; MPPEM[]; SUB[]; '
             'GC[0]; POP[];'),
            ('区間[-1,無界] MPPEM-1 GC',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHB[0] 1; SUB[]; '
             'GC[0]; POP[];'),
            ('区間[-1,4] MIN(MPPEM,5)-1 GC',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHB[0] 5; MIN[]; '
             'PUSHB[0] 1; SUB[]; GC[0]; POP[];'),
            ('負上界 MIN(MPPEM,-1) GC',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHB[0] 1; NEG[]; '
             'MIN[]; GC[0]; POP[];'),
            ('無界 MDAP ZP0=0',
             'PUSHB[0] 0; SZP0[]; MPPEM[]; MDAP[0];'),
            ('負 MIAP ZP0=0',
             'PUSHB[0] 0; SZP0[]; PUSHB[0] 1; NEG[]; '
             'PUSHB[0] 0; MIAP[0];'),
            ('無界 SHP ZP2=0',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; SHP[1];'),
            ('無界 SHPIX ZP2=0',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHB[0] 64; '
             'SHPIX[];'),
            ('無界 FLIPPT ZP0=0',
             'PUSHB[0] 0; SZP0[]; MPPEM[]; FLIPPT[];'),
            ('無界 DELTAP1 ZP0=0',
             'PUSHB[0] 0; SZP0[]; PUSHB[0] 1; MPPEM[]; '
             'PUSHB[0] 1; DELTAP1[];'),
            ('無界 SCFS ZP2=0',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHB[0] 64; '
             'SCFS[];'),
            ('負 FLIPRGON ZP0=0',
             'PUSHB[0] 0; SZP0[]; PUSHB[0] 0; PUSHB[0] 1; '
             'NEG[]; FLIPRGON[];'),
            ('GC 由来点 GC ZP2=0',
             'PUSHB[0] 5; GC[0]; PUSHB[0] 0; SZP2[]; GC[0]; '
             'POP[];'),
            ('RCVT 由来点 GC ZP2=0',
             'PUSHB[0] 0; RCVT[]; PUSHB[0] 0; SZP2[]; GC[0]; '
             'POP[];'),
            ('動的 RS 由来点 GC ZP2=0',
             'MPPEM[]; RS[]; PUSHB[0] 0; SZP2[]; GC[0]; '
             'POP[];'),
            ('ABS(MPS) は区間証明不能 (過剰拒否)',
             'PUSHB[0] 0; SZP2[]; MPS[]; ABS[]; PUSHB[0] 5; '
             'MIN[]; GC[0]; POP[];'),
            ('asm IF 片枝の負 GC',
             'PUSHB[0] 0; SZP2[]; PUSHB[0] 1; IF[]; '
             'PUSHB[0] 1; NEG[]; GC[0]; POP[]; ELSE[]; '
             'PUSHB[0] 0; GC[0]; POP[]; EIF[];'),
            ('IF 合流 [-1,2] GC',
             'PUSHB[0] 0; SZP2[]; PUSHB[0] 1; IF[]; '
             'PUSHB[0] 1; NEG[]; ELSE[]; PUSHB[0] 2; EIF[]; '
             'GC[0]; POP[];'),
            ('IF 合流 [0,無界] GC',
             'PUSHB[0] 0; SZP2[]; PUSHB[0] 1; IF[]; MPPEM[]; '
             'ELSE[]; PUSHB[0] 2; EIF[]; GC[0]; POP[];'),
            ('CINDEX 由来の負点 GC',
             'PUSHB[0] 0; SZP2[]; PUSHB[1] 1, 1; NEG[]; '
             'SWAP[]; CINDEX[]; GC[0]; POP[]; POP[];'),
    ]:
        expect_th109(f'証明不能: {name} -> TH109',
                     glyph_asm(asm))

    # --- 文脈: prep / 到達可能関数 / 言語制御 / 複数ブロック ---
    expect_th109('文脈: prep 負 GC -> TH109',
                 fullpath.compile_source(
                     'prep { unsafe(AllowStackGlitch) { asm { '
                     f'{NEG_GC} }} }} }} '
                     f'glyph("A") {{ {ALIGN} }}'))
    expect_th109('文脈: 到達可能関数 無界 GC -> TH109',
                 fullpath.compile_source(
                     'fpgm { fn f() { unsafe(AllowStackGlitch) '
                     f'{{ asm {{ {UNB_GC} }} }} }} }} '
                     f'glyph("A") {{ compute {{ f(); }} '
                     f'{ALIGN} }}'))
    expect_th109('文脈: 推移到達関数 負 GC -> TH109',
                 fullpath.compile_source(
                     'fpgm { fn f() { unsafe(AllowStackGlitch) '
                     f'{{ asm {{ {NEG_GC} }} }} }} '
                     'fn g() { f(); } } '
                     f'glyph("A") {{ compute {{ g(); }} '
                     f'{ALIGN} }}'))
    expect_th109('文脈: prep 到達関数 無界 GC -> TH109',
                 fullpath.compile_source(
                     'fpgm { fn f() { unsafe(AllowStackGlitch) '
                     f'{{ asm {{ {UNB_GC} }} }} }} }} '
                     f'prep {{ f(); }} glyph("A") {{ {ALIGN} }}'))
    expect_th109('文脈: 言語 if 内 負 GC -> TH109',
                 fullpath.compile_source(
                     'glyph("A") { compute { if (true) { '
                     'unsafe(AllowStackGlitch) { asm { '
                     f'{NEG_GC} }} }} }} }} '
                     f'{ALIGN} }}'))
    expect_th109('文脈: while 内 無界 GC -> TH109',
                 fullpath.compile_source(
                     'glyph("A") { compute { var i: int = 0; '
                     'while (i < 1) { unsafe(AllowStackGlitch) '
                     f'{{ asm {{ {UNB_GC} }} }} '
                     'i = i + 1; } } '
                     f'{ALIGN} }}'))
    expect_th109('文脈: 第2ブロックの無界 GC -> TH109',
                 fullpath.compile_source(
                     'glyph("A") { unsafe(AllowStackGlitch) '
                     '{ asm { PUSHB[0] 0; SZP2[]; PUSHB[0] 0; '
                     'GC[0]; POP[]; } } '
                     'unsafe(AllowStackGlitch) { asm { '
                     f'{UNB_GC} }} }} '
                     f'{ALIGN} }}'))
    # 死関数の asm は出力されないため従来どおり無診断・
    # 無計上で、生成バイトは Align のみと一致する。
    r = fullpath.compile_source(
        'fpgm { fn f() { unsafe(AllowStackGlitch) { asm { '
        f'{NEG_GC} }} }} }} }} '
        f'glyph("A") {{ {ALIGN} }}')
    got = hashlib.sha256(r.font_bytes or b'').hexdigest()
    check('文脈: 死関数の負 GC は無診断・バイト不変',
          r.codes == [] and r.resource.get('twilight') == 0
          and got.startswith('9d2643200f39f2b7'),
          f"({r.codes}, twilight={r.resource.get('twilight')}, "
          f"{got[:12]}…)")

    # --- 正常形と境界: 証明できる点は従来どおり受理 ---
    expect_twilight('正常: 有界[0,5] MIN(MPPEM,5) GC',
                    glyph_asm('PUSHB[0] 0; SZP2[]; MPPEM[]; '
                              'PUSHB[0] 5; MIN[]; GC[0]; '
                              'POP[];'),
                    6)
    expect_twilight('正常: クランプ[0,5] GC',
                    glyph_asm('PUSHB[0] 0; SZP2[]; MPS[]; '
                              'PUSHB[0] 0; MAX[]; PUSHB[0] 5; '
                              'MIN[]; GC[0]; POP[];'),
                    6)
    expect_twilight('正常: 定数点0 GC',
                    glyph_asm('PUSHB[0] 0; SZP2[]; PUSHB[0] 0; '
                              'GC[0]; POP[];'),
                    1)
    expect_twilight('境界: 区間[0,65534] は65535点で受理',
                    glyph_asm(f'PUSHB[0] 0; SZP2[]; MPPEM[]; '
                              f'{C65534} MIN[]; GC[0]; POP[];'),
                    65535)
    expect_twilight('境界: 定数点65534は65535点で受理',
                    glyph_asm(f'PUSHB[0] 0; SZP2[]; {C65534} '
                              'GC[0]; POP[];'),
                    65535)
    expect_th109('境界: 定数点65535は従来どおりTH109',
                 glyph_asm(f'PUSHB[0] 0; SZP2[]; {C65535} '
                           'GC[0]; POP[];'))
    # compiler81: ゾーン1直接点の値域未証明は TH025
    # (旧期待は残FAIL固定の非計上受理。ゾーン未知の
    # 無界点も両ゾーンで証明できず TH025 が先に立つ)。
    for _name, _asm in [
            ('ZP=1 無界 GC', 'MPPEM[]; GC[0]; POP[];'),
            ('ZP=1 負定数点 GC',
             'PUSHB[0] 1; NEG[]; GC[0]; POP[];'),
            ('未知ゾーン無界 GC',
             'MPPEM[]; PUSHB[0] 1; MIN[]; SZP2[]; MPPEM[]; '
             'GC[0]; POP[];')]:
        check(f'compiler81: {_name} は TH025',
              glyph_asm(_asm).codes == ['TH025'])
    # compiler78: RP 間接参照の残FAILは閉じ TH109
    # (旧期待は残FAIL維持固定。下界未証明形の上界計上6は
    # 要求量として維持)。
    expect_th109('compiler78: glyph入口 RP1未知 SHP[1]',
                 glyph_asm('PUSHB[0] 0; SZP0[]; PUSHB[0] 0; '
                           'SHP[1];'))
    expect_th109('compiler78: 無界 SRP1 後 SHP[1]',
                 glyph_asm('MPPEM[]; SRP1[]; PUSHB[0] 0; '
                           'SZP0[]; PUSHB[0] 0; SHP[1];'))
    r = glyph_asm('MPS[]; PUSHB[0] 5; MIN[]; SRP1[]; '
                  'PUSHB[0] 0; SZP0[]; PUSHB[0] 0; SHP[1];')
    check('compiler78: 下界未証明 SRP1 後 SHP[1] は TH109',
          r.codes == ['TH109'] and not r.font_bytes
          and r.resource.get('twilight') == 6,
          f"({r.codes}, twilight={r.resource.get('twilight')})")

    # --- 優先順位: TH115 / TH116 は従来どおり先に立つ ---
    for name, asm, want in [
            ('入口不足 GC は TH115 維持',
             'PUSHB[0] 0; SZP2[]; GC[0]; POP[];', ['TH115']),
            ('CALL 含みブロックは TH115 維持',
             f'PUSHB[0] 0; CALL[]; {UNB_GC}', ['TH115']),
            ('漏れブロックは TH115 維持',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; GC[0];',
             ['TH115']),
            ('静的禁止 RS は TH116 優先',
             f'PUSHB[0] 100; RS[]; POP[]; {UNB_GC}',
             ['TH116']),
            # 上界超過は要求量経由で compiler76 のとおり
            # TH115 より先に TH109 が立つ (下界未証明でも)。
            ('下界未証明・上界65535漏れでも TH109 '
             '(compiler76 維持)',
             f'PUSHB[0] 0; SZP2[]; MPS[]; {C65535} MIN[]; '
             'GC[0];', ['TH109']),
    ]:
        r = glyph_asm(asm)
        check(f'優先: {name}',
              r.codes == want, f"({r.codes})")

    # --- Modify ソース経路: 定数点と同様 TH109 ---
    for name, asm, want in [
            ('負定数点 GC', NEG_GC, 'TH109'),
            ('無界 MPPEM GC', UNB_GC, 'TH109'),
            ('下界未証明 MIN(MPS,5) GC',
             'PUSHB[0] 0; SZP2[]; MPS[]; PUSHB[0] 5; MIN[]; '
             'GC[0]; POP[];', 'TH109'),
            ('クランプ[0,65534] GC',
             f'PUSHB[0] 0; SZP2[]; MPS[]; PUSHB[0] 0; MAX[]; '
             f'{C65534} MIN[]; GC[0]; POP[];', None),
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
            check(f'Modify実経路: {name} は65535点で受理',
                  code is None and maxp == 65535,
                  f"({code}, maxp={maxp})")
        else:
            check(f'Modify実経路: {name} は {want}',
                  code == want, f"({code})")

    # --- 分類不変形のハッシュ一致 (是正前実測・compiler76) ---
    for name, src, prefix in [
            ('Standalone単独SHP1',
             f'glyph("A") {{ {SHP1} {ALIGN} }}',
             'a3b67c187929913b'),
            ('Standalone Alignのみ',
             f'glyph("A") {{ {ALIGN} }}',
             '9d2643200f39f2b7'),
            ('区間[0,65534] GC',
             'glyph("A") { unsafe(AllowStackGlitch) { asm { '
             f'PUSHB[0] 0; SZP2[]; MPPEM[]; {C65534} MIN[]; '
             f'GC[0]; POP[]; }} }} {ALIGN} }}',
             '485e7f3eef938019'),
            ('定数65534 GC',
             'glyph("A") { unsafe(AllowStackGlitch) { asm { '
             f'PUSHB[0] 0; SZP2[]; {C65534} GC[0]; POP[]; '
             f'}} }} {ALIGN} }}',
             '72829b93f49d0562'),
            ('有界[0,5] GC',
             'glyph("A") { unsafe(AllowStackGlitch) { asm { '
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHB[0] 5; '
             f'MIN[]; GC[0]; POP[]; }} }} {ALIGN} }}',
             '53ff8e1e469c6985'),
            ('RP上界65534 SHP',
             'glyph("A") { unsafe(AllowStackGlitch) { asm { '
             f'MPPEM[]; {C65534} MIN[]; SRP1[]; PUSHB[0] 0; '
             f'SZP0[]; PUSHB[0] 0; SHP[1]; }} }} {ALIGN} }}',
             'cca47f8be0e232c2'),
    ]:
        r = fullpath.compile_source(src)
        got = hashlib.sha256(r.font_bytes or b'').hexdigest()
        check(f'font_bytes: {name}不変',
              r.codes == [] and got.startswith(prefix),
              f"({r.codes}, {got[:12]}…)")
    with tempfile.TemporaryDirectory() as td:
        out = str(Path(td) / 'out.ttf')
        srcmod.modify_source(
            DEJAVU, out, mp.ModifyConfig(),
            f'glyph("H") {{ {SHP1} {MALIGN} }}')
        got = hashlib.sha256(Path(out).read_bytes()).hexdigest()
        check('Modify既定SHP1: 出力バイト不変',
              got.startswith('53c105f0ba31503a'),
              f"({got[:12]}…)")

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
