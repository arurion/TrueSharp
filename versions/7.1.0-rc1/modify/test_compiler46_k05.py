#!/usr/bin/env python3
"""compiler46: K05 残FAIL縮小 (系統A)。

残FAILのうち安全側でない既存受理として、asm の
CVT 参照 (RCVT/WCVTP/WCVTF/MIAP/MIRP/DELTAC) の
計上漏れを選定した。是正前は cvt テーブルへ
tokens の登録分しか出力されず、定数
RCVT[100] が tokens 無し (cvt テーブル自体が無い
フォント) でも受理・生成され、VM が範囲外の
CVT を読み書きし得た。Zone 0 点は compiler40/41
で maxTwilightPoints へ計上されるのに、CVT
添字だけが確保も診断もされなかった。

是正は Zone 0 計上と同形である。asm 抽象解析が
CVT 添字参照を集め、定数 (区間単点を含む) 添字は
添字+1 件、有界動的添字は上界+1 件 (65,535 で
頭打ち、診断なし) を要求量とし、prep/グリフ/
到達可能関数の要求量の最大まで cvt テーブルを
0 エントリでパディングする (tokens の添字・値は
不変)。定数添字 65,535 以上は要求量が 65,535 件を
超えるため TH105 (tokens 超過と同じ資源診断)。
負の定数添字と上界の証明できない動的添字は
計上できず残FAIL (Zone 0 の負・無界と同扱い)。
[compiler74 追記: この残FAILは閉じ、証明できない
添字は TH105 となった。test_compiler74_k05b.py]
[compiler75 追記: 上界 65,534 超の有界動的添字の
頭打ち受理も閉じ、TH105 となった (65,535 件まで
しか確保できず実行時超過が範囲外参照になるため。
定数 65,535 以上と同扱い)。test_compiler75_k05b.py]
Modify ソース経路は絶対 CVT 参照を従来どおり
TH073 で止め (既存 BaseCVT は本プログラムの
割当ではないため計上しない)、直接 Program API
の raw は出力指定そのものなのでパディングしない
(compiler40 の max_twilight と同裁定)。

生成バイト変化は、asm CVT 要求が tokens 件数を
超える形の cvt テーブル (0 パディング分と
チェックサム) のみに限る。分類不変形は
compiler40/41 のハッシュ一致で固定する。

残FAIL: 負・無界の CVT 添字、MPS/GETINFO/GC/MD/
RS/RCVT 由来と MPPEM そのものの動的点番号、
暗黙極値依存端、巻き戻り・中間積溢れ排除不能
ADD/SUB/MUL、被除数未証明 DIV・符号未証明除数、
証明できない RP 間接参照、上界 65534 超頭打ち、
単独 raw 入口依存・入口未証明経路、SROUND 下/
同点 ODD・EVEN、ROUND/NROUND 個数、tz_* 最終値、
注釈なし素通り (意図的維持)、型証明不能 WS[]、
保持上限超過、maxZones 要求 0 でも 2 の過剰。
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


def expect_cvt_len(name, r, want_len):
    cvt = cvt_of(r)
    got = len(cvt) if cvt is not None else None
    check(name, r.codes == [] and got == want_len
          and r.resource.get('asm_cvt') == (want_len or 0)
          and r.resource.get('cvt_count') == (want_len or 0),
          f"({r.codes}, cvt_len={got}, "
          f"asm_cvt={r.resource.get('asm_cvt')})")


def main() -> int:
    # --- 定数 CVT 添字: 全参照命令で計上・パディング ---
    # 是正前はいずれも cvt テーブル無しで受理されていた。
    for name, asm, want in [
            ('RCVT[100]', 'PUSHB[0] 100; RCVT[]; POP[];', 101),
            ('WCVTP[100]',
             'PUSHB[0] 100; PUSHB[0] 64; WCVTP[];', 101),
            ('WCVTF[7]', 'PUSHB[0] 7; PUSHB[0] 64; WCVTF[];', 8),
            ('MIAP cvt100',
             'PUSHB[0] 0; PUSHB[0] 100; MIAP[0];', 101),
            ('MIRP cvt9', 'PUSHB[0] 5; PUSHB[0] 9; MIRP[0];', 10),
            ('DELTAC1 cvt100',
             'PUSHB[0] 0; PUSHB[0] 100; PUSHB[0] 1; '
             'DELTAC1[];', 101),
            ('DELTAC2 cvt3',
             'PUSHB[0] 0; PUSHB[0] 3; PUSHB[0] 1; '
             'DELTAC2[];', 4),
            ('BYTE RCVT[100]', 'BYTE 0xB0, 100, 0x45, 0x21;',
             101),
            ('CINDEX 由来添字100',
             'PUSHB[1] 100, 1; CINDEX[]; RCVT[]; POP[]; '
             'POP[];', 101),
    ]:
        expect_cvt_len(f'定数添字: {name}', glyph_asm(asm), want)

    # パディングは 0 エントリ (スケーリング後も 0)。
    r = glyph_asm('PUSHB[0] 2; RCVT[]; POP[];')
    check('パディング値は全て0', cvt_of(r) == [0, 0, 0],
          f"({cvt_of(r)})")

    # MIAP は Zone 0 点と CVT 添字の両方を計上する。
    r = glyph_asm('PUSHB[0] 0; SZP0[]; PUSHB[0] 5; '
                  'PUSHB[0] 100; MIAP[0];')
    f = TTFont(io.BytesIO(r.font_bytes)) if r.font_bytes else None
    check('MIAP: twilight6 と cvt101 の両計上',
          r.codes == [] and f is not None
          and f['maxp'].maxTwilightPoints == 6
          and len(cvt_of(r) or []) == 101,
          f"({r.codes}, twilight={r.resource.get('twilight')}, "
          f"asm_cvt={r.resource.get('asm_cvt')})")

    # --- 文脈: prep / 到達可能関数 / 言語 if / asm IF ---
    r = fullpath.compile_source(
        'prep { unsafe(AllowStackGlitch) { asm { '
        'PUSHB[0] 100; RCVT[]; POP[]; } } } '
        f'glyph("A") {{ {ALIGN} }}')
    expect_cvt_len('文脈: prep asm', r, 101)
    r = fullpath.compile_source(
        'fpgm { fn f() { unsafe(AllowStackGlitch) { asm { '
        'PUSHB[0] 100; RCVT[]; POP[]; } } } } '
        f'glyph("A") {{ compute {{ f(); }} {ALIGN} }}')
    expect_cvt_len('文脈: 到達可能関数 asm', r, 101)
    r = fullpath.compile_source(
        'fpgm { fn f() { unsafe(AllowStackGlitch) { asm { '
        'PUSHB[0] 100; RCVT[]; POP[]; } } } } '
        f'glyph("A") {{ {ALIGN} }}')
    check('文脈: 死関数の asm は計上しない',
          r.codes == [] and cvt_of(r) is None
          and r.resource.get('asm_cvt') == 0,
          f"({r.codes}, asm_cvt={r.resource.get('asm_cvt')})")
    r = fullpath.compile_source(
        'glyph("A") { compute { if (true) { '
        'unsafe(AllowStackGlitch) { asm { '
        'PUSHB[0] 100; RCVT[]; POP[]; } } } } '
        f'{ALIGN} }}')
    expect_cvt_len('文脈: 言語 if 内 asm', r, 101)
    r = glyph_asm('PUSHB[0] 1; IF[]; PUSHB[0] 5; RCVT[]; '
                  'POP[]; ELSE[]; PUSHB[0] 9; RCVT[]; POP[]; '
                  'EIF[];')
    expect_cvt_len('文脈: asm IF 両枝の最大', r, 10)

    # --- tokens との関係: 添字・値は不変、超過分のみ pad ---
    r = glyph_asm('PUSHB[0] 0; RCVT[]; POP[];',
                  'tokens { val X = 100.funits; }')
    check('tokens範囲内の添字はパディングなし',
          r.codes == [] and cvt_of(r) == [100],
          f"({r.codes}, {cvt_of(r)})")
    r = glyph_asm('PUSHB[0] 1; RCVT[]; POP[];',
                  'tokens { val X = 100.funits; }')
    check('tokens超過分のみ0でパディング',
          r.codes == [] and cvt_of(r) == [100, 0],
          f"({r.codes}, {cvt_of(r)})")

    # --- 動的添字: 有界は計上、単点は正確、無界・負は残FAIL ---
    r = glyph_asm('MPPEM[]; PUSHB[0] 5; MIN[]; PUSHB[0] 0; '
                  'MAX[]; RCVT[]; POP[];')
    expect_cvt_len('有界動的添字[0,5]', r, 6)
    r = glyph_asm('MPPEM[]; PUSHB[0] 5; MIN[]; PUSHB[0] 5; '
                  'MAX[]; RCVT[]; POP[];')
    expect_cvt_len('区間単点添字5', r, 6)
    # compiler74 で残FAILを閉じた: 負・無界添字は
    # 区間証明できないため TH105 (詳細は
    # test_compiler74_k05b.py)。本テストの旧期待
    # (計上なしで受理) の変更はこの2件のみ。
    r = glyph_asm('MPPEM[]; RCVT[]; POP[];')
    check('無界動的添字はTH105 (compiler74)',
          r.codes == ['TH105'] and not r.font_bytes
          and r.resource.get('asm_cvt') == 0,
          f"({r.codes}, asm_cvt={r.resource.get('asm_cvt')})")
    r = glyph_asm('PUSHB[0] 1; NEG[]; RCVT[]; POP[];')
    check('負の定数添字はTH105 (compiler74)',
          r.codes == ['TH105'] and not r.font_bytes
          and r.resource.get('asm_cvt') == 0,
          f"({r.codes}, asm_cvt={r.resource.get('asm_cvt')})")
    # compiler75 で頭打ち残FAILを閉じた: 上界 65,534 超の
    # 有界動的添字は 65,535 件までしか確保できず実行時
    # 超過が範囲外参照になるため TH105 (定数 65,535
    # 以上と同扱い。詳細は test_compiler75_k05b.py)。
    # 旧期待 (頭打ち受理) の変更はこの1件のみ。
    r = glyph_asm('MPPEM[]; PUSHW[0] 32767; PUSHW[0] 32767; '
                  'ADD[]; PUSHB[0] 10; ADD[]; MIN[]; RCVT[]; '
                  'POP[];')
    check('上界超過の有界動的添字はTH105 (compiler75)',
          r.codes == ['TH105'] and not r.font_bytes
          and r.resource.get('asm_cvt') == 0,
          f"({r.codes}, asm_cvt={r.resource.get('asm_cvt')})")

    # --- 上限: 定数添字 65534 は受理、65535 は TH105 ---
    r = glyph_asm('PUSHW[0] 32767; PUSHW[0] 32767; ADD[]; '
                  'RCVT[]; POP[];')
    expect_cvt_len('定数添字65534は65535件で受理', r, 65535)
    r = glyph_asm('PUSHW[0] 32767; PUSHW[0] 32767; ADD[]; '
                  'PUSHB[0] 1; ADD[]; RCVT[]; POP[];')
    check('定数添字65535はTH105',
          r.codes == ['TH105']
          and r.resource.get('asm_cvt') == 65536,
          f"({r.codes}, asm_cvt={r.resource.get('asm_cvt')})")

    # --- Modify ソース経路: TH073 維持 (計上しない) ---
    try:
        with tempfile.TemporaryDirectory() as td:
            srcmod.modify_source(
                DEJAVU, str(Path(td) / 'o.ttf'),
                mp.ModifyConfig(),
                'glyph("H") { unsafe(AllowStackGlitch) { asm { '
                'PUSHB[0] 100; RCVT[]; POP[]; } } '
                + MALIGN + ' }')
        modify_code = None
    except Exception as e:  # noqa: BLE001
        modify_code = getattr(e, 'code', None)
    check('Modify実経路: RCVT は TH073 維持',
          modify_code == 'TH073', f"({modify_code})")

    # --- 分類不変形のハッシュ一致 (compiler40/41 ピン) ---
    r = fullpath.compile_source(f'glyph("A") {{ {SHP1} {ALIGN} }}')
    got = hashlib.sha256(r.font_bytes or b'').hexdigest()
    check('font_bytes: Standalone単独SHP1不変',
          r.codes == [] and got.startswith('a3b67c187929913b'),
          f"({r.codes}, {got[:12]}…)")
    r = fullpath.compile_source(f'glyph("A") {{ {ALIGN} }}')
    got = hashlib.sha256(r.font_bytes or b'').hexdigest()
    check('font_bytes: Standalone Alignのみ不変',
          r.codes == [] and got.startswith('9d2643200f39f2b7'),
          f"({r.codes}, {got[:12]}…)")
    r = glyph_asm('PUSHB[0] 5; GC[0]; POP[];')
    got = hashlib.sha256(r.font_bytes or b'').hexdigest()
    check('font_bytes: ZP=1 GC不変',
          r.codes == [] and got.startswith('51dd492be1a4b661'),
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
