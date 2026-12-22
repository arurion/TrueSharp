#!/usr/bin/env python3
"""compiler76: K05 残FAIL縮小 (系統B)。

対象は compiler41 / compiler75 系統B 残FAIL
「Zone 0 点 (twilight) の上界 65,534 超の頭打ち」
である。compiler41 は上界が証明できる動的点番号を
その上界で twilight 計上したが、上界が 65,534 を
超える場合は 65,535 点で頭打ち・無診断だったため、
MIN(MPPEM, 65535) のような Zone 0 点が 65,535 点
(点 0..65,534) の maxTwilightPoints 付きで受理
され、実行時に上界側の値 (65,535) を取れば確保
されていない Zone 0 点への範囲外アクセスのまま
だった。定数点 65,535 以上は従来から TH109 で
あり、動的形だけが頭打ちで素通りしていた。
compiler75 は CVT 添字側の同型頭打ちを TH105 化
したが、Zone 0 側は別残FAILとして維持していた。

是正は kit/patched/fullpath.py の asm 抽象解析
(zone0_ref) のみである。上界のみの要求を頭打ち
せず上界+1 のまま計上し、定数点と同じ経路で
resource_stage が到達可能な prep / グリフ / 関数
について既存の twilight 確保診断 TH109 で止める
(新規診断コードなし)。死関数の asm は出力され
ないため従来どおり計上も診断もしない。診断優先
順位は定数点の既存規律どおりで、TH116 が TH109
に優先し、TH109 は同一ブロックの TH115 より先に
立つ (CVT 側の TH115 ゲートとは異なる既存規律)。
Modify ソース経路も同じ解析を通るため、定数点と
同様に TH109 で止まる (CVT 側の TH073 とは異なり
twilight 要求は Modify でも生成側の確保量である)。
未知ゾーン (ZP が 0 か証明できない) の有界点は
従来どおり安全側に計上するため、上界超過形は
TH109 になる (実行時ゾーンが 1 なら過剰拒否)。

正常入力 (上界 65,534 以下の証明できる点・ZP=1・
asm 無し・死関数) の生成バイトは不変で、ハッシュ
で固定する。旧期待の変更は、compiler41 テストが
残FAILとして固定していた頭打ち受理 1件のみであり、
これは本弾で閉じる対象そのものである (同テストを
TH109 へ更新し、理由を明記した)。それ以外の旧
期待変更はない。緩和はしていない。

残FAIL: Zone 0 点の負・無界・上界の証明できない
動的点番号 (MPPEM そのもの、MPS/GETINFO/GC/MD/
RS/RCVT 由来等) [compiler77 追記: 直接参照分は閉じ
TH109 となった。本ファイルの残FAIL固定2件を更新]、
証明できない RP 間接参照、
保持命令列 (modify_proto 側) の twilight 要求
65,535 頭打ち、直接 Payload の Zone 0 参照
(呼出側申告の範囲)、入口スタック・呼出・ジャンプ
越しの状態など compiler75 残FAILのうち本弾で
触れていないもの。ガード挿入は行わない。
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
SHP1 = ('unsafe(AllowStackGlitch) { asm { PUSHB[0] 0; '
        'SHP[1]; } }')
# 定数 65534 / 65535 の構築 (PUSHW は int16 まで)。
C65534 = 'PUSHW[0] 32767; PUSHW[0] 32767; ADD[];'
C65535 = C65534 + ' PUSHB[0] 1; ADD[];'
# 区間 [0, 65535] の有界動的点番号。
DYN65535 = f'MPPEM[]; {C65535} MIN[];'
GC_DYN = f'PUSHB[0] 0; SZP2[]; {DYN65535} GC[0]; POP[];'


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
    # --- 是正前の受理形: 上界 65,534 超の有界動的点 ---
    # いずれも是正前は codes=[] で、65,535 点へ頭打ち
    # 計上されたまま受理され、実行時に上界側の値を
    # 取れば範囲外アクセスだった (実測)。
    for name, asm in [
            ('区間[0,65535] MIN(MPPEM,65535) GC ZP2=0',
             GC_DYN),
            ('区間[0,70000] GC (compiler41 頭打ち形)',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHW[0] 32767; '
             'PUSHW[0] 32767; ADD[]; PUSHW[0] 4466; ADD[]; '
             'MIN[]; GC[0]; POP[];'),
            ('クランプ[0,65535] MIN(MAX(MPS,0),65535) GC',
             f'PUSHB[0] 0; SZP2[]; MPS[]; PUSHB[0] 0; MAX[]; '
             f'{C65535} MIN[]; GC[0]; POP[];'),
            ('下界未証明 MIN(MPS,65535) GC',
             f'PUSHB[0] 0; SZP2[]; MPS[]; {C65535} MIN[]; '
             'GC[0]; POP[];'),
            ('有界同士の和[0,80000] GC',
             'PUSHB[0] 0; SZP2[]; MPPEM[]; PUSHW[0] 32767; '
             'PUSHW[0] 7233; ADD[]; MIN[]; MPPEM[]; '
             'PUSHW[0] 32767; PUSHW[0] 7233; ADD[]; MIN[]; '
             'ADD[]; GC[0]; POP[];'),
            ('区間[65535,65540] GC',
             'PUSHB[0] 0; SZP2[]; MPS[]; PUSHW[0] 32767; '
             f'PUSHW[0] 32773; ADD[]; MIN[]; {C65535} MAX[]; '
             'GC[0]; POP[];'),
            ('区間[0,65535] MDAP ZP0=0',
             f'PUSHB[0] 0; SZP0[]; {DYN65535} MDAP[0];'),
            ('区間[0,65535] MIAP ZP0=0',
             f'PUSHB[0] 0; SZP0[]; {DYN65535} PUSHB[0] 0; '
             'MIAP[0];'),
            ('区間[0,65535] SHP ZP2=0',
             f'PUSHB[0] 0; SZP2[]; {DYN65535} SHP[1];'),
            ('区間[0,65535] SHPIX ZP2=0',
             f'PUSHB[0] 0; SZP2[]; {DYN65535} PUSHB[0] 64; '
             'SHPIX[];'),
            ('区間[0,65535] FLIPPT ZP0=0',
             f'PUSHB[0] 0; SZP0[]; {DYN65535} FLIPPT[];'),
            ('区間[0,65535] DELTAP1 ZP0=0',
             f'PUSHB[0] 0; SZP0[]; PUSHB[0] 1; {DYN65535} '
             'PUSHB[0] 1; DELTAP1[];'),
            ('RP上界65535 SRP1後のSHP[1] ZP0=0',
             f'{DYN65535} SRP1[]; PUSHB[0] 0; SZP0[]; '
             'PUSHB[0] 0; SHP[1];'),
            ('RP上界65535 ALIGNRP SZPS=0',
             f'{DYN65535} SRP0[]; PUSHB[0] 0; SZPS[]; '
             'PUSHB[0] 0; ALIGNRP[];'),
            ('未知ゾーン区間[0,65535] GC',
             f'MPPEM[]; PUSHB[0] 1; MIN[]; SZP2[]; '
             f'{DYN65535} GC[0]; POP[];'),
            ('asm IF 片枝の区間[0,65535] GC',
             f'PUSHB[0] 0; SZP2[]; PUSHB[0] 1; IF[]; '
             f'{DYN65535} GC[0]; POP[]; ELSE[]; PUSHB[0] 0; '
             'GC[0]; POP[]; EIF[];'),
            ('IF 合流 [0,65535] GC',
             f'PUSHB[0] 0; SZP2[]; PUSHB[0] 1; IF[]; '
             f'{DYN65535} ELSE[]; PUSHB[0] 2; EIF[]; '
             'GC[0]; POP[];'),
    ]:
        expect_th109(f'上界超過: {name} -> TH109',
                     glyph_asm(asm))
    # 定数 65534 の要求 (65,535 点) と併存しても、
    # 動的側の超過は TH109 になる (頭打ちに紛れない)。
    r = glyph_asm(f'PUSHB[0] 0; SZP2[]; {C65534} GC[0]; '
                  f'POP[]; {DYN65535} GC[0]; POP[];')
    check('上界超過: 定数65534と併存しても TH109',
          r.codes == ['TH109'] and not r.font_bytes
          and r.resource.get('twilight') == 65536,
          f"({r.codes}, twilight={r.resource.get('twilight')})")

    # --- 文脈: prep / 到達可能関数 / 言語制御 / 複数ブロック ---
    expect_th109('文脈: prep 区間[0,65535] GC -> TH109',
                 fullpath.compile_source(
                     'prep { unsafe(AllowStackGlitch) { asm { '
                     f'{GC_DYN} }} }} }} '
                     f'glyph("A") {{ {ALIGN} }}'))
    expect_th109('文脈: 到達可能関数 区間[0,65535] GC '
                 '-> TH109',
                 fullpath.compile_source(
                     'fpgm { fn f() { unsafe(AllowStackGlitch) '
                     f'{{ asm {{ {GC_DYN} }} }} }} }} '
                     f'glyph("A") {{ compute {{ f(); }} '
                     f'{ALIGN} }}'))
    expect_th109('文脈: 推移到達関数 区間[0,65535] GC '
                 '-> TH109',
                 fullpath.compile_source(
                     'fpgm { fn f() { unsafe(AllowStackGlitch) '
                     f'{{ asm {{ {GC_DYN} }} }} }} '
                     'fn g() { f(); } } '
                     f'glyph("A") {{ compute {{ g(); }} '
                     f'{ALIGN} }}'))
    expect_th109('文脈: prep 到達関数 区間[0,65535] GC '
                 '-> TH109',
                 fullpath.compile_source(
                     'fpgm { fn f() { unsafe(AllowStackGlitch) '
                     f'{{ asm {{ {GC_DYN} }} }} }} }} '
                     f'prep {{ f(); }} glyph("A") {{ {ALIGN} }}'))
    expect_th109('文脈: 言語 if 内 区間[0,65535] GC '
                 '-> TH109',
                 fullpath.compile_source(
                     'glyph("A") { compute { if (true) { '
                     'unsafe(AllowStackGlitch) { asm { '
                     f'{GC_DYN} }} }} }} }} '
                     f'{ALIGN} }}'))
    expect_th109('文脈: while 内 区間[0,65535] GC '
                 '-> TH109',
                 fullpath.compile_source(
                     'glyph("A") { compute { var i: int = 0; '
                     'while (i < 1) { unsafe(AllowStackGlitch) '
                     f'{{ asm {{ {GC_DYN} }} }} '
                     'i = i + 1; } } '
                     f'{ALIGN} }}'))
    expect_th109('文脈: 第2ブロックの区間[0,65535] GC '
                 '-> TH109',
                 fullpath.compile_source(
                     'glyph("A") { unsafe(AllowStackGlitch) '
                     '{ asm { PUSHB[0] 0; SZP2[]; PUSHB[0] 0; '
                     'GC[0]; POP[]; } } '
                     'unsafe(AllowStackGlitch) { asm { '
                     f'{GC_DYN} }} }} '
                     f'{ALIGN} }}'))
    # 死関数の asm は出力されないため従来どおり無診断・
    # 無計上で、生成バイトは Align のみと一致する。
    r = fullpath.compile_source(
        'fpgm { fn f() { unsafe(AllowStackGlitch) { asm { '
        f'{GC_DYN} }} }} }} }} '
        f'glyph("A") {{ {ALIGN} }}')
    got = hashlib.sha256(r.font_bytes or b'').hexdigest()
    check('文脈: 死関数の区間[0,65535] GC は無診断・'
          'バイト不変',
          r.codes == [] and r.resource.get('twilight') == 0
          and got.startswith('9d2643200f39f2b7'),
          f"({r.codes}, twilight={r.resource.get('twilight')}, "
          f"{got[:12]}…)")

    # --- 正常形と境界: 上界 65,534 以下は従来どおり受理 ---
    expect_twilight('境界: 区間[0,65534] MIN(MPPEM,65534) '
                    'は65535点で受理',
                    glyph_asm(f'PUSHB[0] 0; SZP2[]; MPPEM[]; '
                              f'{C65534} MIN[]; GC[0]; POP[];'),
                    65535)
    expect_twilight('境界: クランプ[0,65534] は65535点で受理',
                    glyph_asm(f'PUSHB[0] 0; SZP2[]; MPS[]; '
                              f'PUSHB[0] 0; MAX[]; {C65534} '
                              'MIN[]; GC[0]; POP[];'),
                    65535)
    expect_twilight('境界: 定数点65534は65535点で受理',
                    glyph_asm(f'PUSHB[0] 0; SZP2[]; {C65534} '
                              'GC[0]; POP[];'),
                    65535)
    expect_twilight('境界: RP上界65534は65535点で受理',
                    glyph_asm(f'MPPEM[]; {C65534} MIN[]; '
                              'SRP1[]; PUSHB[0] 0; SZP0[]; '
                              'PUSHB[0] 0; SHP[1];'),
                    65535)
    expect_th109('境界: 定数点65535は従来どおりTH109',
                 glyph_asm(f'PUSHB[0] 0; SZP2[]; {C65535} '
                           'GC[0]; POP[];'))
    expect_th109('境界: 区間単点65535は従来どおりTH109',
                 glyph_asm(f'PUSHB[0] 0; SZP2[]; MPS[]; '
                           f'{C65535} MIN[]; {C65535} MAX[]; '
                           'GC[0]; POP[];'))
    expect_twilight('正常: 有界[0,5] MIN(MPPEM,5) GC',
                    glyph_asm('PUSHB[0] 0; SZP2[]; MPPEM[]; '
                              'PUSHB[0] 5; MIN[]; GC[0]; '
                              'POP[];'),
                    6)
    expect_twilight('正常: ZP=1 区間[0,65535] GC は非計上',
                    glyph_asm(f'{DYN65535} GC[0]; POP[];'), 0)
    # 負・無界は本弾の対象外だったが、compiler77 で
    # 直接参照分を閉じ TH109 とした (旧期待の変更は
    # この2件のみ。詳細は test_compiler77_k05b.py)。
    expect_th109('compiler77: 負定数点 GC は TH109',
                 glyph_asm('PUSHB[0] 0; SZP2[]; PUSHB[0] 1; '
                           'NEG[]; GC[0]; POP[];'))
    expect_th109('compiler77: 無界 MPPEM GC は TH109',
                 glyph_asm('PUSHB[0] 0; SZP2[]; MPPEM[]; '
                           'GC[0]; POP[];'))

    # --- 優先順位: 定数点の既存規律どおり ---
    # TH109 は同一ブロックの TH115 (入口不足・絶対CALL・
    # 漏れ) より先に立ち、静的禁止 RS の TH116 が
    # TH109 に優先する。
    for name, asm, want in [
            ('入口不足でも TH109 (定数点と同規律)',
             f'{GC_DYN} POP[];', ['TH109']),
            ('CALL 含みブロックでも TH109 (定数点と同規律)',
             f'PUSHB[0] 0; CALL[]; {GC_DYN}', ['TH109']),
            ('漏れブロックでも TH109 (定数点と同規律)',
             f'PUSHB[0] 0; SZP2[]; {DYN65535} GC[0];',
             ['TH109']),
            ('静的禁止 RS は TH116 優先',
             f'PUSHB[0] 100; RS[]; POP[]; {GC_DYN}',
             ['TH116']),
    ]:
        r = glyph_asm(asm)
        check(f'優先: {name}',
              r.codes == want, f"({r.codes})")

    # --- Modify ソース経路: 定数点と同様 TH109 ---
    for name, asm, want in [
            ('区間[0,65535] GC', GC_DYN, 'TH109'),
            ('区間[0,65534] GC',
             f'PUSHB[0] 0; SZP2[]; MPPEM[]; {C65534} '
             'MIN[]; GC[0]; POP[];', None),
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

    # --- 分類不変形のハッシュ一致 (是正前実測) ---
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
            ('ZP=1 区間[0,65535] GC',
             'glyph("A") { unsafe(AllowStackGlitch) { asm { '
             f'{DYN65535} GC[0]; POP[]; }} }} {ALIGN} }}',
             'ff198c7ab2ff42f4'),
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
