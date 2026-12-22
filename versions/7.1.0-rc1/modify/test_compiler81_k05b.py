#!/usr/bin/env python3
"""compiler81: K05 残FAIL修正 (系統B)。

対象は compiler80 統合報告の残FAIL「ゾーン1の点番号の
値域」のうち直接参照である。点参照のゾーンレジスタが
1 (グリフゾーン) と証明できる場合、有効な点番号は
[0, 輪郭頂点数 + phantom 4点) で、prep ではグリフが
読み込まれていないためゾーン1の点はなく、ゾーン未知
では両ゾーンで有効でなければならない。従来はゾーン0
側 (compiler77 直接・78 RP間接) だけが検査され、
4頂点グリフ (RECT 既定、有効点0〜7) での定数8・100・
-1、無界 MPPEM、下界未証明 MIN(MPS,7)、上界8、区間
[-1,7]、GC/RCVT 由来、IF合流0/8、BYTE 経由、
MDAP/SHP/FLIPPT/DELTAP の点100、ゾーン未知の点8、
prep のゾーン1点0・ゾーン未知点0、到達可能関数の
同形等が診断なく受理・出力されていた (実測。Modify
ソース経路でも H (12頂点+phantom、有効点0〜15) の
点16・100が受理された)。

是正は compiler74/77/78/79/80 の区間証明境界を
ゾーン1の直接点参照へ広げるものである。asm 解析が
直接点参照の証明区間と証明済みゾーンを記録し、資源
フェーズが到達可能な実行文脈 (グリフ自体・prep・
関数を推移的に呼ぶ全入口文脈) ごとの点数に対して、
区間が有効範囲内と証明できる参照だけを通す。証明
できない参照は既存のインデックス範囲外診断 TH025
で止める (新規診断コードなし。点数判定は資源
フェーズで行い、静的禁止 WS/RS の TH116 が優先し、
同一ブロックでは位置・コード順で TH025 が TH105/
TH108/TH109 に優先する)。死関数の asm は出力され
ないため従来どおり診断しない。スタック効果が確定
しないブロックは従来どおり TH115 が先に立つ。
Modify ソース経路も同じ解析を通り、入力グリフの
点数で TH025 となる。正常入力の生成バイトは不変で、
是正前実測ハッシュで固定する。

残FAIL: RP間接参照のゾーン1点番号 (入口RP未知・
負・無界の RP をゾーン1で使う形は従来どおり受理
され、本スイートで境界として固定する。ゾーン0側の
直接→RP の順序を踏襲し次弾以降)、空・複合グリフの
展開後点数 (この段では確定せず、実際は幾何・
プロファイルフェーズの TH069/TH071 が先に立つ)、
保持命令列側の輪郭番号・twilight 頭打ち・保持側
ゾーン番号、直接 Payload の点番号、ABS(MPS) の
ように実行時は範囲内でも区間証明できない形の
安全側過剰拒否、入口スタック・呼出・ジャンプ越しの
状態など compiler80 残FAILのうち本弾で触れていない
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
    # --- 是正前の受理形: 証明できないゾーン1直接点 ---
    # いずれも是正前は codes=[] で出力されていた (実測)。
    # グリフ "A" は RECT 既定の4頂点+phantom 4点で
    # 有効点は0〜7、ZP 既定は1。
    for name, asm in [
            ('点8 (phantom超過)', 'PUSHB[0] 8; GC[0]; POP[];'),
            ('点100', 'PUSHB[0] 100; GC[0]; POP[];'),
            ('点-1', 'PUSHB[0] 1; NEG[]; GC[0]; POP[];'),
            ('点MPPEM 無界', 'MPPEM[]; GC[0]; POP[];'),
            ('点MIN(MPS,7) 下界未証明',
             'MPS[]; PUSHB[0] 7; MIN[]; GC[0]; POP[];'),
            ('点MIN(MPPEM,8) 上界8',
             'MPPEM[]; PUSHB[0] 8; MIN[]; GC[0]; POP[];'),
            ('点区間[-1,7]',
             'MPPEM[]; PUSHB[0] 8; MIN[]; '
             'PUSHB[0] 1; SUB[]; GC[0]; POP[];'),
            ('点GC由来', 'PUSHB[0] 0; GC[0]; GC[0]; POP[];'),
            ('点RCVT由来',
             'PUSHB[0] 0; RCVT[]; GC[0]; POP[];'),
            ('点ABS(MPS) MIN7 区間証明不能 (過剰拒否)',
             'MPS[]; ABS[]; PUSHB[0] 7; MIN[]; '
             'GC[0]; POP[];'),
            ('IF合流 点0/8',
             'PUSHB[0] 1; IF[]; PUSHB[0] 0; ELSE[]; '
             'PUSHB[0] 8; EIF[]; GC[0]; POP[];'),
            ('IF片枝のみ 点8',
             'PUSHB[0] 1; IF[]; PUSHB[0] 8; GC[0]; '
             'POP[]; EIF[];'),
            ('BYTE 点8', 'PUSHB[0] 8; BYTE 0x46; POP[];'),
            ('MDAP 点100', 'PUSHB[0] 100; MDAP[0];'),
            ('SHP 点100 (ZP2=1)', 'PUSHB[0] 100; SHP[1];'),
            ('FLIPPT 点100 (ZP0=1)',
             'PUSHB[0] 100; FLIPPT[];'),
            ('DELTAP 点100 (ZP0=1)',
             'PUSHB[0] 0; PUSHB[0] 100; PUSHB[0] 1; '
             'DELTAP1[];'),
            ('IP 点100', 'PUSHB[0] 100; IP[];'),
            ('ゾーン未知 点8',
             'MPPEM[]; PUSHB[0] 1; MIN[]; SZP2[]; '
             'PUSHB[0] 8; GC[0]; POP[];'),
    ]:
        expect_th025(f'証明不能: {name} -> TH025',
                     glyph_asm(asm))
    expect_th025('証明不能: prep ゾーン未知 点0 -> TH025',
                 prep_asm('MPPEM[]; PUSHB[0] 1; MIN[]; '
                          'SZP2[]; PUSHB[0] 0; GC[0]; POP[];'))

    # --- 文脈: prep / 到達可能関数 / 言語制御 / 複数ブロック ---
    expect_th025('文脈: prep ゾーン1 点0 -> TH025',
                 prep_asm('PUSHB[0] 0; GC[0]; POP[];'))
    expect_th025('文脈: 到達可能関数 点8 -> TH025',
                 fn_asm('PUSHB[0] 8; GC[0]; POP[];', 'glyph'))
    expect_th025('文脈: prep呼出関数 点0 -> TH025',
                 fn_asm('PUSHB[0] 0; GC[0]; POP[];', 'prep'))
    expect_th025('文脈: prep+グリフ両呼出関数 点0 -> TH025',
                 fn_asm('PUSHB[0] 0; GC[0]; POP[];', 'both'))
    expect_th025('文脈: 推移到達 (prep経由) 点0 -> TH025',
                 fullpath.compile_source(
                     'fpgm { fn f() { unsafe(AllowStackGlitch) '
                     '{ asm { PUSHB[0] 0; GC[0]; POP[]; } } } '
                     'fn h() { f(); } } '
                     f'prep {{ h(); }} glyph("A") '
                     f'{{ {ALIGN} }}'))
    expect_th025('文脈: 言語 if 内 点8 -> TH025',
                 fullpath.compile_source(
                     'glyph("A") { compute { if (true) { '
                     'unsafe(AllowStackGlitch) { asm { '
                     'PUSHB[0] 8; GC[0]; POP[]; } } } } '
                     f'{ALIGN} }}'))
    expect_th025('文脈: while 内 点8 -> TH025',
                 fullpath.compile_source(
                     'glyph("A") { compute { var i: int = 0; '
                     'while (i < 1) { unsafe(AllowStackGlitch) '
                     '{ asm { PUSHB[0] 8; GC[0]; POP[]; } } '
                     'i = i + 1; } } '
                     f'{ALIGN} }}'))
    expect_th025('文脈: 第2ブロックの点8 -> TH025',
                 fullpath.compile_source(
                     'glyph("A") { unsafe(AllowStackGlitch) '
                     '{ asm { PUSHB[0] 0; GC[0]; POP[]; } } '
                     'unsafe(AllowStackGlitch) { asm { '
                     'PUSHB[0] 8; GC[0]; POP[]; '
                     f'}} }} {ALIGN} }}'))
    # 死関数の asm は出力されないため従来どおり無診断で、
    # 生成バイトは Align のみと一致する。
    r = fn_asm('PUSHB[0] 100; GC[0]; POP[];', 'dead')
    got = hashlib.sha256(r.font_bytes or b'').hexdigest()
    check('文脈: 死関数の点100は無診断・バイト不変',
          r.codes == [] and got.startswith('9d2643200f39f2b7'),
          f"({r.codes}, {got[:12]}…)")

    # --- 正常形と境界: 有効範囲内と証明できる形は従来どおり ---
    expect_ok('正常: 点7 (phantom pp4)',
              glyph_asm('PUSHB[0] 7; GC[0]; POP[];'))
    expect_ok('正常: 点0', glyph_asm('PUSHB[0] 0; GC[0]; POP[];'))
    expect_ok('正常: 点MIN(MPPEM,7)',
              glyph_asm('MPPEM[]; PUSHB[0] 7; MIN[]; '
                        'GC[0]; POP[];'))
    expect_ok('正常: 点クランプ[0,7]',
              glyph_asm('MPS[]; PUSHB[0] 0; MAX[]; '
                        'PUSHB[0] 7; MIN[]; GC[0]; POP[];'))
    expect_ok('正常: 点比較結果 [0,1]',
              glyph_asm('MPPEM[]; PUSHB[0] 3; EQ[]; '
                        'GC[0]; POP[];'))
    expect_ok('正常: 点IF合流 0/7',
              glyph_asm('PUSHB[0] 1; IF[]; '
                        'PUSHB[0] 0; ELSE[]; PUSHB[0] 7; '
                        'EIF[]; GC[0]; POP[];'))
    # ゾーン未知でも点7は両ゾーンで有効。
    expect_ok('正常: ゾーン未知 点7',
              glyph_asm('MPPEM[]; PUSHB[0] 1; MIN[]; SZP2[]; '
                        'PUSHB[0] 7; GC[0]; POP[];'))
    expect_ok('正常: ZP2=0 点100 (twilight計上)',
              glyph_asm('PUSHB[0] 0; SZP2[]; '
                        'PUSHB[0] 100; GC[0]; POP[];'))
    expect_ok('正常: prep ZP2=0 点0',
              prep_asm('PUSHB[0] 0; SZP2[]; '
                       'PUSHB[0] 0; GC[0]; POP[];'))
    expect_ok('正常: グリフ呼出関数 点7',
              fn_asm('PUSHB[0] 7; GC[0]; POP[];', 'glyph'))
    expect_ok('正常: prep呼出関数 ZP2=0 点0',
              fn_asm('PUSHB[0] 0; SZP2[]; '
                     'PUSHB[0] 0; GC[0]; POP[];', 'prep'))
    expect_ok('正常: DELTAP 点7 (ZP0=1)',
              glyph_asm('PUSHB[0] 0; PUSHB[0] 7; '
                        'PUSHB[0] 1; DELTAP1[];'))
    # RP間接参照のゾーン1点は本弾の対象外だったが、
    # compiler82 で設定済みRPは TH025 になった。
    expect_th025('境界: RP間接 SRP2=8 SHP[0] は compiler82 で TH025',
                 glyph_asm('PUSHB[0] 8; SRP2[]; '
                           'PUSHB[0] 0; SHP[0];'))
    expect_ok('境界: RP間接 入口RP2未知 SHP[0] は従来どおり',
              glyph_asm('PUSHB[0] 0; SHP[0];'))

    # --- 優先順位: TH115 / TH116 は従来どおり ---
    for name, asm, want in [
            ('漏れブロック点8は TH115 維持',
             'PUSHB[0] 8; GC[0];', ['TH115']),
            ('入口不足 GC は TH115 維持',
             'GC[0]; POP[];', ['TH115']),
            ('CALL 含みブロックは TH115 維持',
             'PUSHB[0] 0; CALL[]; '
             'PUSHB[0] 8; GC[0]; POP[];', ['TH115']),
            ('静的禁止 RS は TH116 優先',
             'PUSHB[0] 100; RS[]; POP[]; '
             'PUSHB[0] 8; GC[0]; POP[];', ['TH116']),
            ('CVT添字未証明と点8は TH025 (同一ブロック)',
             'PUSHB[0] 8; GC[0]; POP[]; PUSHB[0] 1; '
             'NEG[]; RCVT[]; POP[];', ['TH025']),
            ('輪郭1と点8は TH025 (同一ブロック)',
             'PUSHB[0] 0; SRP1[]; PUSHB[0] 1; SHC[1]; '
             'PUSHB[0] 8; GC[0]; POP[];', ['TH025']),
    ]:
        r = glyph_asm(asm)
        check(f'優先: {name}', r.codes == want, f"({r.codes})")

    # --- Modify ソース経路: 入力グリフの点数で TH025 ---
    # H は12頂点+phantom 4点で有効点0〜15。
    # 既存 maxTwilightPoints=16 は不変。
    for name, src, want in [
            ('H 点16',
             'glyph("H") { unsafe(AllowStackGlitch) '
             '{ asm { PUSHB[0] 16; GC[0]; POP[]; } } '
             + MALIGN + ' }', 'TH025'),
            ('H 点100',
             'glyph("H") { unsafe(AllowStackGlitch) '
             '{ asm { PUSHB[0] 100; GC[0]; POP[]; } } '
             + MALIGN + ' }', 'TH025'),
            ('prep ゾーン1 点0',
             'prep { unsafe(AllowStackGlitch) { asm { '
             'PUSHB[0] 0; GC[0]; POP[]; } } } '
             'glyph("H") { ' + MALIGN + ' }', 'TH025'),
            ('グリフ呼出関数 点16',
             'fpgm { fn f() { unsafe(AllowStackGlitch) '
             '{ asm { PUSHB[0] 16; GC[0]; POP[]; } } } } '
             'glyph("H") { compute { f(); } ' + MALIGN + ' }',
             'TH025'),
            ('H 点15 は受理',
             'glyph("H") { unsafe(AllowStackGlitch) '
             '{ asm { PUSHB[0] 15; GC[0]; POP[]; } } '
             + MALIGN + ' }', None),
            ('prep ZP2=0 点0 は受理',
             'prep { unsafe(AllowStackGlitch) { asm { '
             'PUSHB[0] 0; SZP2[]; '
             'PUSHB[0] 0; GC[0]; POP[]; } } } '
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
            ('グリフ点7',
             f'glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 7; GC[0]; POP[]; }} }} '
             f'{ALIGN} }}', 'bba62d6fd94f6604'),
            ('グリフ点0',
             f'glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 0; GC[0]; POP[]; }} }} '
             f'{ALIGN} }}', '392b4dee0ea65c6e'),
            ('点MIN(MPPEM,7)',
             f'glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ MPPEM[]; PUSHB[0] 7; MIN[]; '
             f'GC[0]; POP[]; }} }} {ALIGN} }}',
             '9e16862aee3a5e1d'),
            ('点クランプ[0,7]',
             f'glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ MPS[]; PUSHB[0] 0; MAX[]; '
             f'PUSHB[0] 7; MIN[]; GC[0]; POP[]; }} }} '
             f'{ALIGN} }}', '962de6b164ccfd38'),
            ('ゾーン未知 点7',
             f'glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ MPPEM[]; PUSHB[0] 1; MIN[]; '
             f'SZP2[]; PUSHB[0] 7; GC[0]; POP[]; }} }} '
             f'{ALIGN} }}', 'db939d1d30ccefd4'),
            ('prep ZP2=0 点0',
             'prep { unsafe(AllowStackGlitch) { asm { '
             'PUSHB[0] 0; SZP2[]; '
             'PUSHB[0] 0; GC[0]; POP[]; } } } '
             f'glyph("A") {{ {ALIGN} }}',
             '458896111fdc3a3b'),
            ('グリフ呼出関数 点7',
             'fpgm { fn f() { unsafe(AllowStackGlitch) '
             '{ asm { PUSHB[0] 7; GC[0]; POP[]; } } } } '
             f'glyph("A") {{ compute {{ f(); }} {ALIGN} }}',
             '8706a08848e72da7'),
            ('Alignのみ', f'glyph("A") {{ {ALIGN} }}',
             '9d2643200f39f2b7'),
    ]:
        r = fullpath.compile_source(src)
        got = hashlib.sha256(r.font_bytes or b'').hexdigest()
        check(f'font_bytes: {name}不変',
              r.codes == [] and got.startswith(prefix),
              f"({r.codes}, {got[:12]}…)")
    for name, asm, prefix in [
            ('Modify H 点15',
             'PUSHB[0] 15; GC[0]; POP[];',
             'b9b5d41514fd951c'),
            ('Modify H 点MIN(MPPEM,15)',
             'MPPEM[]; PUSHB[0] 15; MIN[]; GC[0]; POP[];',
             'b94c95b14100ac3c'),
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
