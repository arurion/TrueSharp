#!/usr/bin/env python3
"""compiler75: K05 残FAIL縮小 (系統B)。

対象は compiler46 / compiler74 系統B 残FAIL
「上界が 65,534 を超える有界動的 CVT 添字の
頭打ち」である。compiler46 は定数・有界動的
添字の要求量まで cvt テーブルを 0 パディング
したが、有界動的添字の上界が 65,534 を超える
場合は 65,535 件で頭打ち・無診断だったため、
MIN(MPPEM, 65535) のような添字が 65,535 件
(添字 0..65,534) の cvt テーブル付きで受理
され、実行時に上界側の値 (65,535) を取れば
範囲外 CVT 参照のままだった。定数添字 65,535
以上は従来から TH105 であり、動的形だけが
頭打ちで素通りしていた。compiler74 は負・
無界・下界未証明を TH105 化したが、この頭打ち
分は残FAILとして維持していた。

是正は kit/patched/fullpath.py の asm 抽象解析
(cvt_ref) のみである。添字区間が [0, 65,534] に
収まると証明できる参照だけを通し (要求量は
従来どおり上界+1 件のパディング)、上界が
65,534 を超える有界動的添字は証明できない形と
同じ記録経路で、到達可能な prep / グリフ /
関数について既存の CVT 確保診断 TH105 で止める
(新規診断コードなし)。死関数の asm は出力
されないため従来どおり計上も診断もしない。
スタック効果が確定しないブロックは従来どおり
TH115 が先に立ち、静的禁止 WS/RS は TH116 が
優先する。Modify ソース経路は絶対 CVT 参照を
従来どおり TH073 で止める (asm_call_unknown
経路には触れない)。Zone 0 点 (twilight) の
上界頭打ちは別残FAILとして維持する。

正常入力 (上界 65,534 以下の証明できる添字・
asm 無し・死関数) の生成バイトは不変で、
ハッシュで固定する。旧期待の変更は、
compiler46 / compiler74 テストが残FAILとして
固定していた頭打ち受理 各1件のみであり、これは
本弾で閉じる対象そのものである (両テストを
TH105 へ更新し、理由を明記した)。それ以外の
旧期待変更はない。緩和はしていない。

残FAIL: Zone 0 点の上界 65,534 超の頭打ち・
負・無界、ABS(MPS) のように実行時はほぼ非負
でも区間証明できない形・到達しない枝の添字
などの安全側過剰拒否、入口スタック・呼出・
ジャンプ越しの状態、CVT 規範の本文明記など
compiler74 残FAILのうち本弾で触れていない
もの。ガード挿入は行わない。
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
# 区間 [0, 65535] の有界動的添字。
DYN65535 = f'MPPEM[]; {C65535} MIN[];'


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
    # --- 是正前の受理形: 上界 65,534 超の有界動的添字 ---
    # いずれも是正前は codes=[] で、65,535 件へ頭打ち
    # パディングされたまま受理され、実行時に上界側の
    # 値を取れば範囲外参照だった (実測)。
    for name, asm in [
            ('区間[0,65535] MIN(MPPEM,65535) RCVT',
             f'{DYN65535} RCVT[]; POP[];'),
            ('区間[0,65544] RCVT (compiler74 頭打ち形)',
             'MPPEM[]; PUSHW[0] 32767; PUSHW[0] 32767; '
             'ADD[]; PUSHB[0] 10; ADD[]; MIN[]; RCVT[]; '
             'POP[];'),
            ('クランプ[0,65535] MIN(MAX(MPS,0),65535) RCVT',
             f'MPS[]; PUSHB[0] 0; MAX[]; {C65535} MIN[]; '
             'RCVT[]; POP[];'),
            ('有界同士の和[0,80000] RCVT',
             'MPPEM[]; PUSHW[0] 32767; PUSHW[0] 7233; '
             'ADD[]; MIN[]; MPPEM[]; PUSHW[0] 32767; '
             'PUSHW[0] 7233; ADD[]; MIN[]; ADD[]; '
             'RCVT[]; POP[];'),
            ('区間[65535,65540] RCVT',
             'MPS[]; PUSHW[0] 32767; PUSHW[0] 32773; '
             f'ADD[]; MIN[]; {C65535} MAX[]; RCVT[]; POP[];'),
            ('区間[0,65535] WCVTP',
             f'{DYN65535} PUSHB[0] 64; WCVTP[];'),
            ('区間[0,65535] WCVTF',
             f'{DYN65535} PUSHB[0] 64; WCVTF[];'),
            ('区間[0,65535] MIAP',
             f'PUSHB[0] 0; {DYN65535} MIAP[0];'),
            ('区間[0,65535] MIRP',
             f'PUSHB[0] 0; {DYN65535} MIRP[0];'),
            ('区間[0,65535] DELTAC1',
             f'PUSHB[0] 0; {DYN65535} PUSHB[0] 1; DELTAC1[];'),
            ('DELTAC2 第2ペア区間[0,65535]',
             f'PUSHB[0] 0; PUSHB[0] 0; PUSHB[0] 0; '
             f'{DYN65535} PUSHB[0] 2; DELTAC2[];'),
            ('asm IF 片枝の区間[0,65535] RCVT',
             f'PUSHB[0] 1; IF[]; {DYN65535} RCVT[]; POP[]; '
             'ELSE[]; PUSHB[0] 0; RCVT[]; POP[]; EIF[];'),
            ('IF 合流 [0,65535] RCVT',
             f'PUSHB[0] 1; IF[]; {DYN65535} ELSE[]; '
             'PUSHB[0] 2; EIF[]; RCVT[]; POP[];'),
    ]:
        expect_th105(f'上界超過: {name} -> TH105',
                     glyph_asm(asm))
    # tokens があっても確保上限は同じで、頭打ちでは
    # 覆えない。
    expect_th105('上界超過: tokens あり区間[0,65535] RCVT '
                 '-> TH105',
                 glyph_asm(f'{DYN65535} RCVT[]; POP[];',
                           'tokens { val X = 100.funits; }'))
    # 定数 65534 の要求 (65,535 件) と併存しても、
    # 動的側の超過は TH105 になる (頭打ちに紛れない)。
    r = glyph_asm(f'{C65534} RCVT[]; POP[]; '
                  f'{DYN65535} RCVT[]; POP[];')
    check('上界超過: 定数65534と併存しても TH105',
          r.codes == ['TH105'] and not r.font_bytes
          and r.resource.get('asm_cvt') == 65535,
          f"({r.codes}, asm_cvt={r.resource.get('asm_cvt')})")

    # --- 文脈: prep / 到達可能関数 / 言語制御 / 複数ブロック ---
    expect_th105('文脈: prep 区間[0,65535] RCVT -> TH105',
                 fullpath.compile_source(
                     'prep { unsafe(AllowStackGlitch) { asm { '
                     f'{DYN65535} RCVT[]; POP[]; }} }} }} '
                     f'glyph("A") {{ {ALIGN} }}'))
    expect_th105('文脈: 到達可能関数 区間[0,65535] RCVT '
                 '-> TH105',
                 fullpath.compile_source(
                     'fpgm { fn f() { unsafe(AllowStackGlitch) '
                     f'{{ asm {{ {DYN65535} RCVT[]; POP[]; '
                     '} } } } '
                     f'glyph("A") {{ compute {{ f(); }} '
                     f'{ALIGN} }}'))
    expect_th105('文脈: 推移到達関数 区間[0,65535] RCVT '
                 '-> TH105',
                 fullpath.compile_source(
                     'fpgm { fn f() { unsafe(AllowStackGlitch) '
                     f'{{ asm {{ {DYN65535} RCVT[]; POP[]; '
                     '} } } fn g() { f(); } } '
                     f'glyph("A") {{ compute {{ g(); }} '
                     f'{ALIGN} }}'))
    expect_th105('文脈: prep 到達関数 区間[0,65535] RCVT '
                 '-> TH105',
                 fullpath.compile_source(
                     'fpgm { fn f() { unsafe(AllowStackGlitch) '
                     f'{{ asm {{ {DYN65535} RCVT[]; POP[]; '
                     '} } } } '
                     f'prep {{ f(); }} glyph("A") {{ {ALIGN} }}'))
    expect_th105('文脈: 言語 if 内 区間[0,65535] RCVT '
                 '-> TH105',
                 fullpath.compile_source(
                     'glyph("A") { compute { if (true) { '
                     'unsafe(AllowStackGlitch) { asm { '
                     f'{DYN65535} RCVT[]; POP[]; }} }} }} }} '
                     f'{ALIGN} }}'))
    expect_th105('文脈: while 内 区間[0,65535] RCVT '
                 '-> TH105',
                 fullpath.compile_source(
                     'glyph("A") { compute { var i: int = 0; '
                     'while (i < 1) { unsafe(AllowStackGlitch) '
                     f'{{ asm {{ {DYN65535} RCVT[]; POP[]; '
                     '} } i = i + 1; } } '
                     f'{ALIGN} }}'))
    expect_th105('文脈: 第2ブロックの区間[0,65535] RCVT '
                 '-> TH105',
                 fullpath.compile_source(
                     'glyph("A") { unsafe(AllowStackGlitch) '
                     '{ asm { PUSHB[0] 0; RCVT[]; POP[]; } } '
                     'unsafe(AllowStackGlitch) { asm { '
                     f'{DYN65535} RCVT[]; POP[]; }} }} '
                     f'{ALIGN} }}'))
    # 死関数の asm は出力されないため従来どおり無診断・
    # 無計上で、生成バイトは Align のみと一致する。
    r = fullpath.compile_source(
        'fpgm { fn f() { unsafe(AllowStackGlitch) { asm { '
        f'{DYN65535} RCVT[]; POP[]; }} }} }} }} '
        f'glyph("A") {{ {ALIGN} }}')
    got = hashlib.sha256(r.font_bytes or b'').hexdigest()
    check('文脈: 死関数の区間[0,65535] RCVT は無診断・'
          'バイト不変',
          r.codes == [] and cvt_of(r) is None
          and r.resource.get('asm_cvt') == 0
          and got.startswith('9d2643200f39f2b7'),
          f"({r.codes}, asm_cvt={r.resource.get('asm_cvt')}, "
          f"{got[:12]}…)")

    # --- 正常形と境界: 上界 65,534 以下は従来どおり受理 ---
    expect_cvt_len('境界: 区間[0,65534] MIN(MPPEM,65534) '
                   'は65535件で受理',
                   glyph_asm(f'MPPEM[]; {C65534} MIN[]; '
                             'RCVT[]; POP[];'), 65535)
    expect_cvt_len('境界: クランプ[0,65534] は65535件で受理',
                   glyph_asm(f'MPS[]; PUSHB[0] 0; MAX[]; '
                             f'{C65534} MIN[]; RCVT[]; POP[];'),
                   65535)
    expect_cvt_len('境界: 定数添字65534は65535件で受理',
                   glyph_asm(f'{C65534} RCVT[]; POP[];'),
                   65535)
    expect_th105('境界: 定数添字65535は従来どおりTH105',
                 glyph_asm(f'{C65535} RCVT[]; POP[];'))
    expect_th105('境界: 区間単点65535は従来どおりTH105',
                 glyph_asm(f'MPS[]; {C65535} MIN[]; '
                           f'{C65535} MAX[]; RCVT[]; POP[];'))
    expect_cvt_len('正常: RCVT[0]',
                   glyph_asm('PUSHB[0] 0; RCVT[]; POP[];'), 1)
    expect_cvt_len('正常: 有界[0,5] MIN(MPPEM,5)',
                   glyph_asm('MPPEM[]; PUSHB[0] 5; MIN[]; '
                             'RCVT[]; POP[];'), 6)
    expect_cvt_len('正常: DELTAC 有界ペア[0,5]',
                   glyph_asm('PUSHB[0] 0; MPPEM[]; PUSHB[0] 5; '
                             'MIN[]; PUSHB[0] 1; DELTAC1[];'), 6)
    r = glyph_asm('PUSHB[0] 0; RCVT[]; POP[];',
                  'tokens { val X = 100.funits; }')
    check('正常: tokens 範囲内はパディングなし',
          r.codes == [] and cvt_of(r) == [100],
          f"({r.codes}, {cvt_of(r)})")

    # --- 優先順位: TH115 / TH116 は従来どおり先に立つ ---
    r = glyph_asm('RCVT[]; POP[];')
    check('優先: 入口不足 RCVT は TH115 維持',
          r.codes == ['TH115'], f"({r.codes})")
    r = glyph_asm(f'PUSHB[0] 0; CALL[]; {DYN65535} '
                  'RCVT[]; POP[];')
    check('優先: CALL 含みブロックは TH115 維持',
          r.codes == ['TH115'], f"({r.codes})")
    r = glyph_asm('PUSHB[0] 0; MPPEM[]; PUSHB[0] 1; MPPEM[]; '
                  'DELTAC1[];')
    check('優先: DELTAC 個数動的は TH115 維持',
          r.codes == ['TH115'], f"({r.codes})")
    r = glyph_asm(f'PUSHB[0] 100; RS[]; POP[]; {DYN65535} '
                  'RCVT[]; POP[];')
    check('優先: 静的禁止 RS は TH116 優先',
          r.codes == ['TH116'], f"({r.codes})")

    # --- Modify ソース経路: TH073 維持 (TH105 化しない) ---
    for name, asm in [
            ('区間[0,65535] RCVT', f'{DYN65535} RCVT[]; POP[];'),
            ('区間[0,65535] MIAP',
             f'PUSHB[0] 0; {DYN65535} MIAP[0];'),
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

    # --- 分類不変形のハッシュ一致 (是正前実測) ---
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
            ('区間[0,65534] RCVT',
             'glyph("A") { unsafe(AllowStackGlitch) { asm { '
             f'MPPEM[]; {C65534} MIN[]; RCVT[]; POP[]; '
             f'}} }} {ALIGN} }}',
             '3372fbc1b86282d6'),
            ('定数65534 RCVT',
             'glyph("A") { unsafe(AllowStackGlitch) { asm { '
             f'{C65534} RCVT[]; POP[]; }} }} {ALIGN} }}',
             'e983abefd095a5b7'),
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
