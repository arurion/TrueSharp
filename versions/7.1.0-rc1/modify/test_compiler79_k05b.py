#!/usr/bin/env python3
"""compiler79: K05 残FAIL修正 (系統B)。

対象は CVT/twilight 規範の実装側の穴のうち、ゾーン番号
オペランド (SZP0/SZP1/SZP2/SZPS がポップするゾーン番号と
SHZ がポップするシフト対象ゾーン番号) の値域未証明である。
ゾーンは 0 (twilight) と 1 (グリフ) のみで、SZP* の
それ以外の値は命令セット上エラーだが、従来は証明できない
オペランドを追跡 ZP レジスタの未知化として扱うだけで、
定数 2・-1、無界 MPPEM、下界未証明 MIN(MPS,1)、区間
[-1,0]、GC/RCVT 由来の SZP* と、ゾーン 2・-1・MPPEM の
SHZ が診断なく受理・出力されていた (実測。後続参照を
twilight 計上しても、ゾーン選択自体の実行時エラーは
覆えない。Modify ソース経路でも同形が受理された)。

是正は compiler74/77/78 の区間証明境界をゾーン番号へ
広げるものである。区間 [0,1] 内と証明できるオペランド
(定数 0/1、MIN(MPPEM,1)、クランプ、比較結果、IF 合流
0/1) は従来どおり受理し、値自体が証明できなければ
ZP レジスタは未知のまま後続参照を twilight 計上する。
証明できないオペランドは既存のゾーン/twilight 診断
TH109 で止める (新規診断コードなし)。到達可能な
prep / グリフ / 関数の asm が対象で、死関数の asm は
出力されないため従来どおり診断しない。スタック効果が
確定しないブロックは従来どおり TH115 が先に立ち、
静的禁止 WS/RS は TH116、CVT 添字未証明は TH105 が
優先する。Modify ソース経路も同じ解析を通り TH109 で
止まる。SHC の輪郭番号はゾーン番号ではないため本弾の
対象外 (残FAIL)。正常入力の生成バイトは不変で、
是正前実測ハッシュで固定する。旧期待の変更は、残FAIL
として固定されていた証明できないゾーン番号の受理のみ
であり、これは本弾で閉じる対象そのものである。緩和は
していない。modify/modify_proto.py 系 (系統A) と仕様
本文には触れていない。

残FAIL: SHC 輪郭番号の値域、保持命令列 (Modify 既存
命令列) の twilight 要求 65,535 頭打ちと保持側ゾーン
番号、直接 Payload のゾーン番号 (呼出側申告の範囲)、
ABS(MPS) のように実行時は範囲内でも区間証明できない
形の安全側過剰拒否、入口スタック・呼出・ジャンプ越し
の状態など compiler78 残FAILのうち本弾で触れていない
もの。ガード挿入は行わない。失敗は FAIL 明示・非0終了。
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
    # --- 是正前の受理形: 証明できないゾーン番号 ---
    # いずれも是正前は codes=[] で出力されていた (実測)。
    for name, asm in [
            ('SZP0=2', 'PUSHB[0] 2; SZP0[];'),
            ('SZP1=-1', 'PUSHB[0] 1; NEG[]; SZP1[];'),
            ('SZP2=MPPEM 後 SHP[1] 点5',
             'MPPEM[]; SZP2[]; PUSHB[0] 5; SHP[1];'),
            ('SZPS=2', 'PUSHB[0] 2; SZPS[];'),
            ('SZPS=-1', 'PUSHB[0] 1; NEG[]; SZPS[];'),
            ('SZP0=MIN(MPS,1) 下界未証明',
             'MPS[]; PUSHB[0] 1; MIN[]; SZP0[];'),
            ('SZP0=区間[-1,0]',
             'MPPEM[]; PUSHB[0] 1; MIN[]; PUSHB[0] 1; '
             'SUB[]; SZP0[];'),
            ('SZP0=MAX(MPPEM,0) 下界0・無界',
             'MPPEM[]; PUSHB[0] 0; MAX[]; SZP0[];'),
            ('SZP0=MIN(MPPEM,2) 上界2',
             'MPPEM[]; PUSHB[0] 2; MIN[]; SZP0[];'),
            ('SZP0=GC由来', 'PUSHB[0] 0; GC[0]; SZP0[];'),
            ('SZP0=RCVT由来', 'PUSHB[0] 0; RCVT[]; SZP0[];'),
            ('SZP0=ABS(MPS) 区間証明不能 (過剰拒否)',
             'MPS[]; ABS[]; PUSHB[0] 1; MIN[]; SZP0[];'),
            ('IF合流 SZP0=0/2',
             'PUSHB[0] 1; IF[]; PUSHB[0] 0; ELSE[]; '
             'PUSHB[0] 2; EIF[]; SZP0[];'),
            ('IF片枝のみ SZP0=2',
             'PUSHB[0] 1; IF[]; PUSHB[0] 2; SZP0[]; EIF[];'),
            ('BYTE SZP0=2', 'PUSHB[0] 2; BYTE 0x13;'),
            ('BYTE SZPS=2', 'PUSHB[0] 2; BYTE 0x16;'),
            ('SHZ[1] ゾーン2 RP1=0',
             'PUSHB[0] 0; SRP1[]; PUSHB[0] 2; SHZ[1];'),
            ('SHZ[1] ゾーン-1',
             'PUSHB[0] 0; SRP1[]; PUSHB[0] 1; NEG[]; '
             'SHZ[1];'),
            ('SHZ[1] ゾーンMPPEM',
             'PUSHB[0] 0; SRP1[]; MPPEM[]; SHZ[1];'),
            ('SHZ[0] ゾーン2 RP2=0',
             'PUSHB[0] 0; SRP2[]; PUSHB[0] 2; SHZ[0];'),
            ('SHZ[1] ゾーンMIN(MPS,1) 下界未証明',
             'PUSHB[0] 0; SRP1[]; MPS[]; PUSHB[0] 1; '
             'MIN[]; SHZ[1];'),
            ('BYTE SHZ[1] ゾーン2',
             'PUSHB[0] 0; SRP1[]; PUSHB[0] 2; BYTE 0x37;'),
            ('SHZ[1] ゾーン2 かつ入口RP1未知 ZP0=0',
             'PUSHB[0] 0; SZP0[]; PUSHB[0] 2; SHZ[1];'),
    ]:
        expect_th109(f'証明不能: {name} -> TH109',
                     glyph_asm(asm))

    # --- 文脈: prep / 到達可能関数 / 言語制御 / 複数ブロック ---
    expect_th109('文脈: prep SZP0=2 -> TH109',
                 fullpath.compile_source(
                     'prep { unsafe(AllowStackGlitch) { asm { '
                     'PUSHB[0] 2; SZP0[]; } } } '
                     f'glyph("A") {{ {ALIGN} }}'))
    expect_th109('文脈: prep SHZゾーン2 -> TH109',
                 fullpath.compile_source(
                     'prep { unsafe(AllowStackGlitch) { asm { '
                     # compiler82: RP1 は twilight (ZP0=0) に
                     # 置き、ゾーン番号2の TH109 を切り分ける。
                     'PUSHB[0] 0; SZP0[]; PUSHB[0] 0; SRP1[]; '
                     'PUSHB[0] 2; SHZ[1]; '
                     '} } } '
                     f'glyph("A") {{ {ALIGN} }}'))
    expect_th109('文脈: 到達可能関数 SZP0=2 -> TH109',
                 fullpath.compile_source(
                     'fpgm { fn f() { unsafe(AllowStackGlitch) '
                     '{ asm { PUSHB[0] 2; SZP0[]; } } } } '
                     f'glyph("A") {{ compute {{ f(); }} '
                     f'{ALIGN} }}'))
    expect_th109('文脈: 推移到達関数 SHZゾーン2 -> TH109',
                 fullpath.compile_source(
                     'fpgm { fn f() { unsafe(AllowStackGlitch) '
                     '{ asm { PUSHB[0] 0; SRP1[]; PUSHB[0] 2; '
                     'SHZ[1]; } } } fn g() { f(); } } '
                     f'glyph("A") {{ compute {{ g(); }} '
                     f'{ALIGN} }}'))
    expect_th109('文脈: 言語 if 内 SZP0=2 -> TH109',
                 fullpath.compile_source(
                     'glyph("A") { compute { if (true) { '
                     'unsafe(AllowStackGlitch) { asm { '
                     'PUSHB[0] 2; SZP0[]; } } } } '
                     f'{ALIGN} }}'))
    expect_th109('文脈: while 内 SZP0=2 -> TH109',
                 fullpath.compile_source(
                     'glyph("A") { compute { var i: int = 0; '
                     'while (i < 1) { unsafe(AllowStackGlitch) '
                     '{ asm { PUSHB[0] 2; SZP0[]; } } '
                     'i = i + 1; } } '
                     f'{ALIGN} }}'))
    expect_th109('文脈: 第2ブロックの SHZゾーン2 -> TH109',
                 fullpath.compile_source(
                     'glyph("A") { unsafe(AllowStackGlitch) '
                     '{ asm { PUSHB[0] 0; SZP0[]; } } '
                     'unsafe(AllowStackGlitch) { asm { '
                     'PUSHB[0] 0; SRP1[]; PUSHB[0] 2; SHZ[1]; '
                     f'}} }} {ALIGN} }}'))
    # 死関数の asm は出力されないため従来どおり無診断で、
    # 生成バイトは Align のみと一致する。
    r = fullpath.compile_source(
        'fpgm { fn f() { unsafe(AllowStackGlitch) { asm { '
        'PUSHB[0] 2; SZP0[]; } } } } '
        f'glyph("A") {{ {ALIGN} }}')
    got = hashlib.sha256(r.font_bytes or b'').hexdigest()
    check('文脈: 死関数の SZP0=2 は無診断・バイト不変',
          r.codes == [] and r.resource.get('twilight') == 0
          and got.startswith('9d2643200f39f2b7'),
          f"({r.codes}, twilight={r.resource.get('twilight')}, "
          f"{got[:12]}…)")

    # --- 正常形と境界: [0,1] 証明できる形は従来どおり ---
    expect_twilight('正常: SZP2=0 SHP点5 は6点計上',
                    glyph_asm('PUSHB[0] 0; SZP2[]; '
                              'PUSHB[0] 5; SHP[1];'), 6)
    expect_twilight('正常: SZPS=1 は非計上',
                    glyph_asm('PUSHB[0] 1; SZPS[];'), 0)
    expect_twilight('正常: SZP0=0 / SZP1=1',
                    glyph_asm('PUSHB[0] 0; SZP0[]; '
                              'PUSHB[0] 1; SZP1[];'), 0)
    # 値自体は未知でも [0,1] 証明できれば受理し、後続
    # 参照は未知ゾーンとして twilight 計上を維持する。
    expect_twilight('正常: SZP2=MIN(MPPEM,1) GC点5 は6点',
                    glyph_asm('MPPEM[]; PUSHB[0] 1; MIN[]; '
                              'SZP2[]; PUSHB[0] 5; GC[0]; '
                              'POP[];'), 6)
    expect_twilight('正常: SZP0=クランプ[0,1]',
                    glyph_asm('MPS[]; PUSHB[0] 0; MAX[]; '
                              'PUSHB[0] 1; MIN[]; SZP0[];'), 0)
    expect_twilight('正常: SZP0=比較結果 [0,1]',
                    glyph_asm('MPPEM[]; PUSHB[0] 3; EQ[]; '
                              'SZP0[];'), 0)
    expect_twilight('正常: SZP0=IF合流 0/1',
                    glyph_asm('PUSHB[0] 1; IF[]; PUSHB[0] 0; '
                              'ELSE[]; PUSHB[0] 1; EIF[]; '
                              'SZP0[];'), 0)
    expect_twilight('正常: SZP0=単点区間1',
                    glyph_asm('MPPEM[]; PUSHB[0] 1; MIN[]; '
                              'PUSHB[0] 1; MAX[]; SZP0[];'), 0)
    expect_twilight('正常: SHZ[1] ゾーン0 RP1=0',
                    glyph_asm('PUSHB[0] 0; SRP1[]; '
                              'PUSHB[0] 0; SHZ[1];'), 0)
    expect_twilight('正常: SHZ[1] ゾーン1 RP1=0',
                    glyph_asm('PUSHB[0] 0; SRP1[]; '
                              'PUSHB[0] 1; SHZ[1];'), 0)
    expect_twilight('正常: SHZ[0] ゾーン1 RP2=0',
                    glyph_asm('PUSHB[0] 0; SRP2[]; '
                              'PUSHB[0] 1; SHZ[0];'), 0)
    expect_twilight('正常: SHZ ゾーンMIN(MPPEM,1)',
                    glyph_asm('PUSHB[0] 0; SRP1[]; MPPEM[]; '
                              'PUSHB[0] 1; MIN[]; SHZ[1];'), 0)
    expect_twilight('正常: SHZ ゾーンクランプ[0,1]',
                    glyph_asm('PUSHB[0] 0; SRP1[]; MPS[]; '
                              'PUSHB[0] 0; MAX[]; PUSHB[0] 1; '
                              'MIN[]; SHZ[1];'), 0)
    # SHC の輪郭番号は本弾の対象外だった残FAILで、
    # compiler80 で TH108 として閉じた (旧期待の追随)。
    r = glyph_asm('PUSHB[0] 0; SRP1[]; PUSHB[0] 100; SHC[1];')
    check('境界: SHC輪郭100は compiler80 で TH108',
          r.codes == ['TH108'] and not r.font_bytes,
          f"({r.codes})")

    # --- 優先順位: TH115 / TH116 / TH105 は従来どおり ---
    for name, asm, want in [
            ('漏れブロック SZP0=2 は TH115 維持',
             'PUSHB[0] 2; SZP0[]; PUSHB[0] 0;', ['TH115']),
            ('入口不足 SZP0 は TH115 維持',
             'SZP0[];', ['TH115']),
            ('CALL 含みブロックは TH115 維持',
             'PUSHB[0] 0; CALL[]; PUSHB[0] 2; SZP0[];',
             ['TH115']),
            ('静的禁止 RS は TH116 優先',
             'PUSHB[0] 100; RS[]; POP[]; PUSHB[0] 2; '
             'SZP0[];', ['TH116']),
            ('CVT添字未証明は TH105 優先',
             'PUSHB[0] 2; SZP0[]; PUSHB[0] 1; NEG[]; '
             'RCVT[]; POP[];', ['TH105']),
            ('twilight超過とゾーン未証明は TH109',
             'PUSHB[0] 0; SZP2[]; PUSHW[0] 32767; '
             'PUSHW[0] 32767; ADD[]; PUSHB[0] 1; ADD[]; '
             'GC[0]; POP[]; PUSHB[0] 2; SZP0[];',
             ['TH109']),
    ]:
        r = glyph_asm(asm)
        check(f'優先: {name}', r.codes == want, f"({r.codes})")

    # --- Modify ソース経路: 直接参照と同様 TH109 ---
    for name, asm, want in [
            ('SZP0=2', 'PUSHB[0] 2; SZP0[];', 'TH109'),
            ('SZP2=MPPEM', 'MPPEM[]; SZP2[];', 'TH109'),
            ('SHZゾーン2',
             'PUSHB[0] 0; SRP1[]; PUSHB[0] 2; SHZ[1];',
             'TH109'),
            ('SZP0=MIN(MPPEM,1) は受理',
             'MPPEM[]; PUSHB[0] 1; MIN[]; SZP0[];', None),
            ('SHZゾーン1 は受理',
             'PUSHB[0] 0; SRP1[]; PUSHB[0] 1; SHZ[1];',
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
            check(f'Modify実経路: {name}・宣言不変',
                  code is None and maxp == 16,
                  f"({code}, maxp={maxp})")
        else:
            check(f'Modify実経路: {name} は {want}',
                  code == want, f"({code})")

    # --- 分類不変形のハッシュ一致 (是正前実測) ---
    for name, asm, prefix in [
            ('SZP2=0 SHP5',
             'PUSHB[0] 0; SZP2[]; PUSHB[0] 5; SHP[1];',
             '44285c2f35da3029'),
            ('SZPS=1', 'PUSHB[0] 1; SZPS[];',
             'cb876cdc3748bae7'),
            ('SZP2=MIN(MPPEM,1) GC5',
             'MPPEM[]; PUSHB[0] 1; MIN[]; SZP2[]; '
             'PUSHB[0] 5; GC[0]; POP[];',
             'd17439367915bebd'),
            ('SZP0=クランプ[0,1]',
             'MPS[]; PUSHB[0] 0; MAX[]; PUSHB[0] 1; '
             'MIN[]; SZP0[];', '3700dbf4614dcfc9'),
            ('SZP0=比較結果',
             'MPPEM[]; PUSHB[0] 3; EQ[]; SZP0[];',
             'd6d90f3e6a9523c0'),
            ('SZP0=IF合流0/1',
             'PUSHB[0] 1; IF[]; PUSHB[0] 0; ELSE[]; '
             'PUSHB[0] 1; EIF[]; SZP0[];',
             '47bb0c59094f2912'),
            ('SHZゾーン0',
             'PUSHB[0] 0; SRP1[]; PUSHB[0] 0; SHZ[1];',
             '82b1b0ebc3591c9f'),
            ('SHZゾーン1',
             'PUSHB[0] 0; SRP1[]; PUSHB[0] 1; SHZ[1];',
             '93d7197fd0b8617b'),
            ('SHZゾーンMIN(MPPEM,1)',
             'PUSHB[0] 0; SRP1[]; MPPEM[]; PUSHB[0] 1; '
             'MIN[]; SHZ[1];', '6cd0517b19d5410f'),
    ]:
        r = glyph_asm(asm)
        got = hashlib.sha256(r.font_bytes or b'').hexdigest()
        check(f'font_bytes: {name}不変',
              r.codes == [] and got.startswith(prefix),
              f"({r.codes}, {got[:12]}…)")
    r = fullpath.compile_source(f'glyph("A") {{ {ALIGN} }}')
    got = hashlib.sha256(r.font_bytes or b'').hexdigest()
    check('font_bytes: Alignのみ不変',
          r.codes == [] and got.startswith('9d2643200f39f2b7'),
          f"({r.codes}, {got[:12]}…)")
    for name, asm, prefix in [
            ('Modify SZP0=MIN(MPPEM,1)',
             'MPPEM[]; PUSHB[0] 1; MIN[]; SZP0[];',
             '1c2dd0822a66c079'),
            ('Modify SHZゾーン1',
             'PUSHB[0] 0; SRP1[]; PUSHB[0] 1; SHZ[1];',
             '692e76004f6f641a'),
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
