#!/usr/bin/env python3
"""compiler74: K05 残FAIL縮小 (系統B)。

対象は compiler46 / compiler73 系統B 残FAIL
「Standalone asm の負・無界 CVT 添字」である。
compiler46 は定数・有界動的添字の要求量まで cvt
テーブルを 0 パディングしたが、負の定数添字と
上界の証明できない動的添字は計上できず、診断なく
受理されて範囲外 CVT 参照命令列が出力されていた
(cvt テーブル自体が無いフォントでも codes=[])。
さらに下界を見ていなかったため、MIN(MPS, 5) や
5 - MPPEM のような「上界はあるが負になり得る」
添字も 6 件へパディングされたうえで受理され、
実行時の負値では範囲外参照のままだった。

是正は compiler73 系統B (Modify 生成側 raw) の
区間証明方式を Standalone asm へ踏襲したもので
ある。asm 抽象解析 (_asm_analyze) の区間
[下界, 上界] で、添字が 0 以上かつ有限上界と
証明できる参照だけを通し (要求量は従来どおり
上界+1 件をパディング、65,535 で頭打ち)、証明
できない参照 (負定数・下界が負/未証明・上界
未証明) は既存の CVT 確保診断 TH105 で止める
(新規診断コードなし)。到達可能な prep / グリフ /
関数の asm が対象で、死関数の asm は出力されない
ため従来どおり計上も診断もしない。スタック効果が
確定しないブロックは従来どおり TH115 が先に立ち、
静的禁止 WS/RS は TH116 が優先する。Modify
ソース経路は絶対 CVT 参照を従来どおり TH073 で
止める (本是正は asm_call_unknown 経路に触れない)。

正常入力 (証明できる添字・asm 無し・死関数) の
生成バイトは不変で、ハッシュで固定する。旧期待の
変更は、compiler46 テストが残FAILとして固定して
いた負・無界の受理 2 件のみであり、これは本弾で
閉じる対象そのものである (同テストを TH105 へ
更新した)。それ以外の旧期待変更はない。

残FAIL: 上界が 65,534 を超える有界動的添字の
頭打ち分 (65,535 件までしか確保できず、実行時
超過は未定義動作のまま。compiler46 の裁定を維持)
[compiler75 追記: この頭打ち受理は閉じ、TH105 と
なった。test_compiler75_k05b.py]、
ABS(MPS) のように実行時はほぼ非負でも区間証明
できない形・到達しない枝の添字などの安全側過剰
拒否、Zone 0 点の負・無界、入口スタック・呼出・
ジャンプ越しの状態など compiler73 残FAILのうち
本弾で触れていないもの。ガード挿入は行わない。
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


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def cvt_of(r):
    if not r.font_bytes:
        return None
    f = TTFont(io.BytesIO(r.font_bytes))
    return list(f['cvt '].values) if 'cvt ' in f else None


def glyph_asm(asm: str, extra: str = ''):
    return fullpath.compile_source(
        f'{extra} glyph("A") {{ unsafe(AllowStackGlitch) '
        f'{{ asm {{ {asm} }} }} {ALIGN} }}')


def expect_th105(name, r):
    check(name, r.codes == ['TH105'] and not r.font_bytes,
          f"({r.codes}, asm_cvt={r.resource.get('asm_cvt')})")


def expect_cvt_len(name, r, want_len):
    cvt = cvt_of(r)
    got = len(cvt) if cvt is not None else None
    check(name, r.codes == [] and got == want_len
          and r.resource.get('asm_cvt') == (want_len or 0),
          f"({r.codes}, cvt_len={got}, "
          f"asm_cvt={r.resource.get('asm_cvt')})")


def main() -> int:
    # --- 是正前の受理形: 負・無界・下界未証明 (グリフ) ---
    # いずれも是正前は codes=[] で、cvt テーブル無し
    # (下界未証明の2形は6件パディング付き) のまま
    # 範囲外参照命令列が出力されていた。
    for name, asm in [
            ('負定数 RCVT[-1]',
             'PUSHB[0] 1; NEG[]; RCVT[]; POP[];'),
            ('無界 MPPEM RCVT', 'MPPEM[]; RCVT[]; POP[];'),
            ('下界0・無界 MAX(MPPEM,0) RCVT',
             'MPPEM[]; PUSHB[0] 0; MAX[]; RCVT[]; POP[];'),
            ('下界未証明 MIN(MPS,5) RCVT',
             'MPS[]; PUSHB[0] 5; MIN[]; RCVT[]; POP[];'),
            ('下界未証明 5-MPPEM RCVT',
             'PUSHB[0] 5; MPPEM[]; SUB[]; RCVT[]; POP[];'),
            ('区間[-1,無界] MPPEM-1 RCVT',
             'MPPEM[]; PUSHB[0] 1; SUB[]; RCVT[]; POP[];'),
            ('区間[-1,4] MIN(MPPEM,5)-1 RCVT',
             'MPPEM[]; PUSHB[0] 5; MIN[]; PUSHB[0] 1; '
             'SUB[]; RCVT[]; POP[];'),
            ('負 WCVTP',
             'PUSHB[0] 1; NEG[]; PUSHB[0] 64; WCVTP[];'),
            ('無界 WCVTF',
             'MPPEM[]; PUSHB[0] 64; WCVTF[];'),
            ('負 MIAP',
             'PUSHB[0] 0; PUSHB[0] 1; NEG[]; MIAP[0];'),
            ('無界 MIRP', 'PUSHB[0] 5; MPPEM[]; MIRP[0];'),
            ('負 DELTAC1',
             'PUSHB[0] 0; PUSHB[0] 1; NEG[]; PUSHB[0] 1; '
             'DELTAC1[];'),
            ('無界 DELTAC1',
             'PUSHB[0] 0; MPPEM[]; PUSHB[0] 1; DELTAC1[];'),
            ('DELTAC2 第2ペア負',
             'PUSHB[0] 0; PUSHB[0] 2; PUSHB[0] 1; '
             'PUSHB[0] 1; NEG[]; PUSHB[0] 2; DELTAC2[];'),
            ('BYTE 負 RCVT',
             'BYTE 0xB8, 0, 255, 0x65, 0x45, 0x21;'),
            ('GC 由来添字', 'PUSHB[0] 5; GC[0]; RCVT[]; POP[];'),
            ('RCVT 結果由来添字',
             'PUSHB[0] 0; RCVT[]; RCVT[]; POP[];'),
            ('動的 RS 由来添字',
             'MPPEM[]; RS[]; RCVT[]; POP[];'),
            ('ABS(MPS) は区間証明不能 (過剰拒否)',
             'MPS[]; ABS[]; PUSHB[0] 5; MIN[]; RCVT[]; POP[];'),
            ('asm IF 片枝の負 RCVT',
             'PUSHB[0] 1; IF[]; PUSHB[0] 1; NEG[]; RCVT[]; '
             'POP[]; ELSE[]; PUSHB[0] 0; RCVT[]; POP[]; EIF[];'),
            ('IF 合流 [-1,2] RCVT',
             'PUSHB[0] 1; IF[]; PUSHB[0] 1; NEG[]; ELSE[]; '
             'PUSHB[0] 2; EIF[]; RCVT[]; POP[];'),
            ('IF 合流 [0,無界] RCVT',
             'PUSHB[0] 1; IF[]; MPPEM[]; ELSE[]; PUSHB[0] 2; '
             'EIF[]; RCVT[]; POP[];'),
            ('CINDEX 由来の負添字',
             'PUSHB[1] 1, 1; NEG[]; SWAP[]; CINDEX[]; '
             'RCVT[]; POP[]; POP[];'),
    ]:
        expect_th105(f'証明不能: {name} -> TH105', glyph_asm(asm))

    # --- 文脈: prep / 到達可能関数 / 言語制御 / 複数ブロック ---
    expect_th105('文脈: prep 負 RCVT -> TH105',
                 fullpath.compile_source(
                     'prep { unsafe(AllowStackGlitch) { asm { '
                     'PUSHB[0] 1; NEG[]; RCVT[]; POP[]; } } } '
                     f'glyph("A") {{ {ALIGN} }}'))
    expect_th105('文脈: 到達可能関数 無界 RCVT -> TH105',
                 fullpath.compile_source(
                     'fpgm { fn f() { unsafe(AllowStackGlitch) '
                     '{ asm { MPPEM[]; RCVT[]; POP[]; } } } } '
                     f'glyph("A") {{ compute {{ f(); }} {ALIGN} }}'))
    expect_th105('文脈: 推移到達関数 負 RCVT -> TH105',
                 fullpath.compile_source(
                     'fpgm { fn f() { unsafe(AllowStackGlitch) '
                     '{ asm { PUSHB[0] 1; NEG[]; RCVT[]; POP[]; '
                     '} } } fn g() { f(); } } '
                     f'glyph("A") {{ compute {{ g(); }} {ALIGN} }}'))
    expect_th105('文脈: prep 到達関数 無界 RCVT -> TH105',
                 fullpath.compile_source(
                     'fpgm { fn f() { unsafe(AllowStackGlitch) '
                     '{ asm { MPPEM[]; RCVT[]; POP[]; } } } } '
                     f'prep {{ f(); }} glyph("A") {{ {ALIGN} }}'))
    expect_th105('文脈: 言語 if 内 負 RCVT -> TH105',
                 fullpath.compile_source(
                     'glyph("A") { compute { if (true) { '
                     'unsafe(AllowStackGlitch) { asm { '
                     'PUSHB[0] 1; NEG[]; RCVT[]; POP[]; } } } } '
                     f'{ALIGN} }}'))
    expect_th105('文脈: while 内 負 RCVT -> TH105',
                 fullpath.compile_source(
                     'glyph("A") { compute { var i: int = 0; '
                     'while (i < 1) { unsafe(AllowStackGlitch) '
                     '{ asm { PUSHB[0] 1; NEG[]; RCVT[]; POP[]; '
                     '} } i = i + 1; } } '
                     f'{ALIGN} }}'))
    expect_th105('文脈: 第2ブロックの無界 RCVT -> TH105',
                 fullpath.compile_source(
                     'glyph("A") { unsafe(AllowStackGlitch) '
                     '{ asm { PUSHB[0] 0; RCVT[]; POP[]; } } '
                     'unsafe(AllowStackGlitch) { asm { '
                     f'MPPEM[]; RCVT[]; POP[]; }} }} {ALIGN} }}'))
    # 死関数の asm は出力されないため従来どおり無診断・
    # 無計上で、生成バイトは Align のみと一致する。
    r = fullpath.compile_source(
        'fpgm { fn f() { unsafe(AllowStackGlitch) { asm { '
        'PUSHB[0] 1; NEG[]; RCVT[]; POP[]; } } } } '
        f'glyph("A") {{ {ALIGN} }}')
    got = hashlib.sha256(r.font_bytes or b'').hexdigest()
    check('文脈: 死関数の負 RCVT は無診断・バイト不変',
          r.codes == [] and cvt_of(r) is None
          and r.resource.get('asm_cvt') == 0
          and got.startswith('9d2643200f39f2b7'),
          f"({r.codes}, asm_cvt={r.resource.get('asm_cvt')}, "
          f"{got[:12]}…)")

    # --- 正常形: 証明できる添字は従来どおり受理・パディング ---
    expect_cvt_len('正常: RCVT[0]',
                   glyph_asm('PUSHB[0] 0; RCVT[]; POP[];'), 1)
    expect_cvt_len('正常: RCVT[100]',
                   glyph_asm('PUSHB[0] 100; RCVT[]; POP[];'), 101)
    expect_cvt_len('正常: 有界[0,5] MIN(MPPEM,5)',
                   glyph_asm('MPPEM[]; PUSHB[0] 5; MIN[]; '
                             'RCVT[]; POP[];'), 6)
    expect_cvt_len('正常: クランプ[0,5] MIN(MAX(MPS,0),5)',
                   glyph_asm('MPS[]; PUSHB[0] 0; MAX[]; '
                             'PUSHB[0] 5; MIN[]; RCVT[]; POP[];'),
                   6)
    expect_cvt_len('正常: 比較結果[0,1]',
                   glyph_asm('MPPEM[]; PUSHB[0] 5; LT[]; '
                             'RCVT[]; POP[];'), 2)
    expect_cvt_len('正常: IF 合流[1,2]',
                   glyph_asm('PUSHB[0] 1; IF[]; PUSHB[0] 1; '
                             'ELSE[]; PUSHB[0] 2; EIF[]; '
                             'RCVT[]; POP[];'), 3)
    r = glyph_asm('PUSHB[0] 0; DELTAC1[];')
    check('正常: DELTAC 個数0 (参照なし・cvt無し)',
          r.codes == [] and cvt_of(r) is None
          and r.resource.get('asm_cvt') == 0,
          f"({r.codes}, asm_cvt={r.resource.get('asm_cvt')})")
    expect_cvt_len('正常: DELTAC 有界ペア',
                   glyph_asm('PUSHB[0] 0; MPPEM[]; PUSHB[0] 5; '
                             'MIN[]; PUSHB[0] 1; DELTAC1[];'), 6)
    r = glyph_asm('PUSHB[0] 0; RCVT[]; POP[];',
                  'tokens { val X = 100.funits; }')
    check('正常: tokens 範囲内はパディングなし',
          r.codes == [] and cvt_of(r) == [100],
          f"({r.codes}, {cvt_of(r)})")
    r = glyph_asm('PUSHB[0] 1; RCVT[]; POP[];',
                  'tokens { val X = 100.funits; }')
    check('正常: tokens 超過分のみ0でパディング',
          r.codes == [] and cvt_of(r) == [100, 0],
          f"({r.codes}, {cvt_of(r)})")
    # compiler75 で頭打ち残FAILを閉じた: 上界 65,534 超の
    # 有界動的添字は TH105 (65,535 件までしか確保できず
    # 実行時超過が範囲外参照になるため。詳細は
    # test_compiler75_k05b.py)。旧期待 (頭打ち受理) の
    # 変更はこの1件のみ。
    expect_th105('上界超過の有界動的添字はTH105 (compiler75)',
                 glyph_asm('MPPEM[]; PUSHW[0] 32767; '
                           'PUSHW[0] 32767; ADD[]; PUSHB[0] 10; '
                           'ADD[]; MIN[]; RCVT[]; POP[];'))
    expect_cvt_len('境界: 定数添字65534は65535件で受理',
                   glyph_asm('PUSHW[0] 32767; PUSHW[0] 32767; '
                             'ADD[]; RCVT[]; POP[];'), 65535)
    expect_th105('境界: 定数添字65535は従来どおりTH105',
                 glyph_asm('PUSHW[0] 32767; PUSHW[0] 32767; '
                           'ADD[]; PUSHB[0] 1; ADD[]; RCVT[]; '
                           'POP[];'))

    # --- 優先順位: TH115 / TH116 は従来どおり先に立つ ---
    r = glyph_asm('RCVT[]; POP[];')
    check('優先: 入口不足 RCVT は TH115 維持',
          r.codes == ['TH115'], f"({r.codes})")
    r = glyph_asm('PUSHB[0] 0; CALL[]; PUSHB[0] 1; NEG[]; '
                  'RCVT[]; POP[];')
    check('優先: CALL 含みブロックは TH115 維持',
          r.codes == ['TH115'], f"({r.codes})")
    r = glyph_asm('PUSHB[0] 0; MPPEM[]; PUSHB[0] 1; MPPEM[]; '
                  'DELTAC1[];')
    check('優先: DELTAC 個数動的は TH115 維持',
          r.codes == ['TH115'], f"({r.codes})")
    r = glyph_asm('PUSHB[0] 100; RS[]; RCVT[]; POP[];')
    check('優先: 静的禁止 RS は TH116 優先',
          r.codes == ['TH116'], f"({r.codes})")

    # --- Modify ソース経路: TH073 維持 (TH105 化しない) ---
    for name, asm in [
            ('RCVT[100]', 'PUSHB[0] 100; RCVT[]; POP[];'),
            ('負 MIAP', 'PUSHB[0] 0; PUSHB[0] 1; NEG[]; MIAP[0];'),
            ('無界 MIRP', 'PUSHB[0] 5; MPPEM[]; MIRP[0];'),
    ]:
        try:
            with tempfile.TemporaryDirectory() as td:
                srcmod.modify_source(
                    DEJAVU, str(Path(td) / 'o.ttf'),
                    mp.ModifyConfig(),
                    'glyph("H") { unsafe(AllowStackGlitch) '
                    f'{{ asm {{ {asm} }} }} {MALIGN} }}')
            code = None
        except Exception as e:  # noqa: BLE001
            code = getattr(e, 'code', None)
        check(f'Modify実経路: {name} は TH073 維持',
              code == 'TH073', f"({code})")

    # --- 分類不変形のハッシュ一致 (是正前実測・compiler40/41) ---
    for name, src, prefix in [
            ('Standalone単独SHP1',
             f'glyph("A") {{ {SHP1} {ALIGN} }}',
             'a3b67c187929913b'),
            ('Standalone Alignのみ',
             f'glyph("A") {{ {ALIGN} }}',
             '9d2643200f39f2b7'),
            ('RCVT[0]',
             'glyph("A") { unsafe(AllowStackGlitch) { asm { '
             f'PUSHB[0] 0; RCVT[]; POP[]; }} }} {ALIGN} }}',
             '9320a952cb3b1b75'),
            ('有界[0,5] RCVT',
             'glyph("A") { unsafe(AllowStackGlitch) { asm { '
             'MPPEM[]; PUSHB[0] 5; MIN[]; RCVT[]; POP[]; '
             f'}} }} {ALIGN} }}',
             'ae549e13ed5a8a6f'),
            ('クランプ[0,5] RCVT',
             'glyph("A") { unsafe(AllowStackGlitch) { asm { '
             'MPS[]; PUSHB[0] 0; MAX[]; PUSHB[0] 5; MIN[]; '
             f'RCVT[]; POP[]; }} }} {ALIGN} }}',
             '70f467b7ba6b6ec5'),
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
