#!/usr/bin/env python3
"""compiler73 系統B: 残FAIL縮小 (生成側 CVT 添字)。

課題は compiler72 残FAIL「負の定数 CVT 添字と上界の証明
できない動的 CVT 添字 (生成側)」。実測 (是正前): 相対
CVT 索引 (rcvt 式・constrain・prep_call) は既に TH073 で
範囲検査されていたが、raw 命令列の絶対 CVT 添字は未検査
だった。直接 Program API の ('raw', bytes) で
PUSHW -1; RCVT、PUSHB 100; RCVT (cvt 無し)、MPPEM; RCVT、
有界でも出力件数を超える RCVT[0,5] (cvt 無し)、
WCVTP/WCVTF/MIAP/MIRP/DELTAC の負・範囲外・動的添字が
prep/グリフ/関数文脈で診断なく受理され、cvt テーブルが
無い/足りないまま範囲外 CVT 参照命令列が出力された。
Modify ソース経路でも、再配置不能として止まる
RCVT/WCVTP/WCVTF と違い MIAP/MIRP/DELTAC は asm に書け、
負・範囲外・動的添字が cvt テーブル無しの出力へ素通り
した (安全側でない既存受理)。

是正は、storage_plan の区間解析 (analyze_raw_cvt) で raw
CVT 添字区間を求め、生成段で出力 CVT 件数 (keep-append:
BaseCVT+生成分、replace: 生成分、keep: 既存と保持実使用
要求量の大きい方) の範囲 [0, 件数) に収まると証明できる
参照だけを通し、証明できない参照を既存コード TH073 で
止めることである (新規診断コードなし。パディング計上は
直接 API raw が出力指定そのものである従来裁定と cvt=keep
競合を壊すため採らない)。範囲内と証明できる正常入力の
生成バイトは不変である。

残FAIL: 区間解析で証明できない形は一律 TH073 になるため、
RS[] 由来・動的 CINDEX/MINDEX 由来・証明済み条件で到達
しない枝の CVT 添字・個数単点確定しない DELTAC 等、
実行時は範囲内でも証明できない形は受理されない
(安全側の過剰拒否)。入口スタックに依存する raw、
後方ジャンプ越しの状態、直接 Payload の CVT 添字
(呼出側申告の範囲)、Standalone asm の負・無界 CVT 添字
(fullpath 側、compiler46 の残FAIL) は本弾の範囲外で
残る。UNINTEGRATED 3件は FAIL 維持。失敗は FAIL 明示・
非0終了。
"""
from __future__ import annotations

import hashlib
import sys
import tempfile
from array import array
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import fullfont  # noqa: E402
import fullpath  # noqa: E402
import generate as gen  # noqa: E402
import modify_proto as mp  # noqa: E402
import source as srcmod  # noqa: E402
import storage_plan as splan  # noqa: E402
from fontTools.ttLib import TTFont, newTable  # noqa: E402
from fontTools.ttLib.tables import ttProgram  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
ALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid();')
MALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
          'Baseline.AlignToGrid();')
SHP1 = ('unsafe(AllowStackGlitch) { asm { PUSHB[0] 0; '
        'SHP[1]; } }')
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def pushb(*vs):
    return bytes([0xB0 + len(vs) - 1]) + bytes(vs)


def pushw(v):
    return bytes([0xB8]) + int(v).to_bytes(2, 'big', signed=True)


RCVT = bytes([0x45, 0x21])          # RCVT POP
BOUNDED5 = bytes([0x4B, 0xB0, 5, 0x8C, 0xB0, 0, 0x8B])  # [0,5]


def build_font(td, cvt=None, prep_bc=None):
    path = str(Path(td) / 'base.ttf')
    rect = [[(100, 0), (100, 1400), (900, 1400), (900, 0)]]
    fullfont.make(path, [('H', 0x48, rect), ('A', 0x41, rect)],
                  [1000, 1000], lsbs=[100, 100])
    font = TTFont(path, recalcBBoxes=False)
    if cvt is not None:
        t = newTable('cvt ')
        t.values = array('h', cvt)
        font['cvt '] = t
    if prep_bc is not None:
        t = newTable('prep')
        pr = ttProgram.Program()
        pr.fromBytecode(prep_bc)
        t.program = pr
        font['prep'] = t
    return font


def expect_th073(label, prog, config=None, cvt=None, prep_bc=None,
                 *needles):
    with tempfile.TemporaryDirectory() as td:
        font = build_font(td, cvt=cvt, prep_bc=prep_bc)
        before = set(font.keys())
        try:
            gen.generate_payload(font, config or mp.ModifyConfig(),
                                 prog)
            check(label, False, '(受理された)')
        except mp.ModifyError as e:
            check(label, e.code == mp.TH073
                  and all(n in e.message for n in needles)
                  and set(font.keys()) == before,
                  f"({e.code}: {e.message})")
        except Exception as e:  # 未捕捉例外は FAIL として明示
            check(label, False, f'(未捕捉 {type(e).__name__}: {e})')


def expect_ok(label, prog, config=None, cvt=None, prep_bc=None):
    with tempfile.TemporaryDirectory() as td:
        font = build_font(td, cvt=cvt, prep_bc=prep_bc)
        try:
            got = gen.generate_payload(
                font, config or mp.ModifyConfig(), prog)
            check(label, True, f"(base_cvt={got.plan.base_cvt})")
            return got
        except Exception as e:  # noqa: BLE001
            check(label, False,
                  f"(例外 {getattr(e, 'code', type(e).__name__)}: {e})")
            return None


def glyph_raw(raw, **kw):
    return gen.Program(glyphs=[gen.GlyphProgram(
        0x48, ignore_dof=True, scalar_stmts=[('raw', raw)])], **kw)


def main() -> int:
    # --- 区間解析単体 (analyze_raw_cvt) ---
    unit = [
        ('RCVT定数-1', pushw(-1) + RCVT, [('RCVT', (-1, -1))]),
        ('RCVT有界[0,5]', BOUNDED5 + RCVT, [('RCVT', (0, 5))]),
        ('RCVT無界MPPEM', bytes([0x4B]) + RCVT,
         [('RCVT', (0, None))]),
        ('WCVTP添字は第2ポップ', pushb(3, 64) + bytes([0x44]),
         [('WCVTP', (3, 3))]),
        ('WCVTF添字は第2ポップ', pushw(-2) + pushb(64)
         + bytes([0x70]), [('WCVTF', (-2, -2))]),
        ('MIAP添字は第1ポップ', pushb(0, 100) + bytes([0x3E]),
         [('MIAP', (100, 100))]),
        ('MIRP添字は第1ポップ', pushb(0, 9) + bytes([0xE0]),
         [('MIRP', (9, 9))]),
        ('DELTAC 2ペア', pushb(0, 3, 0, 7, 2) + bytes([0x73]),
         [('DELTAC', (7, 7)), ('DELTAC', (3, 3))]),
        ('DELTAC個数0は参照なし', pushb(0) + bytes([0x73]), []),
        ('DELTAC個数不明は証明不能',
         pushb(0, 3) + bytes([0x4B, 0x73]),
         [('DELTAC', (None, None))]),
        ('IF両枝合流[0,1]',
         pushb(1) + bytes([0x58]) + pushb(0) + bytes([0x1B])
         + pushb(1) + bytes([0x59]) + RCVT,
         [('RCVT', (0, 1))]),
        ('CINDEX定数由来-1',
         pushw(-1) + pushb(1) + bytes([0x25]) + RCVT,
         [('RCVT', (-1, -1))]),
        ('入口不足RCVTは証明不能', RCVT, [('RCVT', (None, None))]),
        ('CVT参照なし', pushb(1, 2) + bytes([0x60, 0x21]), []),
    ]
    for name, code, want in unit:
        got = splan.analyze_raw_cvt(code)
        check(f'区間解析: {name}', got == want, f"({got})")
    # WS/RS 解析は従来どおり (射影不変)。
    check('区間解析: WS/RS射影不変',
          splan.analyze_raw_access(pushb(1, 2) + bytes([0x42]))
          == [('WS', 1)]
          and splan.analyze_raw_ws(pushb(1, 2) + bytes([0x42]))
          == [1])

    # --- 是正前の受理形: prep/グリフ/関数の負・範囲外・動的 ---
    # いずれも cvt テーブル無し (出力0件) で TH073。
    expect_th073('prep 負RCVT -> TH073',
                 gen.Program(prep_stmts=[('raw', pushw(-1) + RCVT)]),
                 None, None, None, 'RCVT', '[-1, -1]')
    expect_th073('prep 範囲外RCVT100 -> TH073',
                 gen.Program(prep_stmts=[('raw', pushb(100) + RCVT)]),
                 None, None, None, 'RCVT', '[100, 100]')
    expect_th073('prep 無界動的MPPEM RCVT -> TH073',
                 gen.Program(prep_stmts=[('raw', bytes([0x4B]) + RCVT)]),
                 None, None, None, 'RCVT', '+inf')
    expect_th073('prep 有界[0,5]でも出力0件 -> TH073',
                 gen.Program(prep_stmts=[('raw', BOUNDED5 + RCVT)]),
                 None, None, None, 'RCVT', '[0, 5]')
    expect_th073('prep 下界証明不能MPS上限5 RCVT -> TH073',
                 gen.Program(prep_stmts=[('raw', bytes(
                     [0x4C, 0xB0, 5, 0x8C]) + RCVT)]),
                 None, None, None, 'RCVT', '-inf')
    expect_th073('glyph 負WCVTP -> TH073',
                 glyph_raw(pushw(-1) + pushb(64) + bytes([0x44])),
                 None, None, None, 'WCVTP')
    expect_th073('glyph 範囲外MIAP100 -> TH073',
                 glyph_raw(pushb(0, 100) + bytes([0x3E])),
                 None, None, None, 'MIAP')
    expect_th073('glyph 範囲外MIRP100 -> TH073',
                 glyph_raw(pushb(0, 100) + bytes([0xE0])),
                 None, None, None, 'MIRP')
    expect_th073('glyph 負DELTAC -> TH073',
                 glyph_raw(pushb(0) + pushw(-1) + pushb(1)
                           + bytes([0x73])),
                 None, None, None, 'DELTAC')
    expect_th073('glyph 動的DELTAC添字 -> TH073',
                 glyph_raw(pushb(0) + bytes([0x4B]) + pushb(1)
                           + bytes([0x73])),
                 None, None, None, 'DELTAC')
    expect_th073('glyph DELTAC個数不明 -> TH073',
                 glyph_raw(pushb(0, 3) + bytes([0x4B, 0x73])),
                 None, None, None, 'DELTAC')
    expect_th073('glyph 入口不足RCVT -> TH073',
                 glyph_raw(RCVT), None, None, None, 'RCVT')
    expect_th073('関数 範囲外WCVTF100 (死関数でも出力) -> TH073',
                 gen.Program(functions={'f': {
                     'params': [],
                     'body': [('raw', pushb(100, 64) + bytes([0x70])),
                              ('returnvoid',)]}}),
                 None, None, None, 'WCVTF')
    expect_th073('言語if内 raw 負RCVT -> TH073',
                 gen.Program(prep_stmts=[(
                     'if', ('lit', 1, 'bool'),
                     [('raw', pushw(-1) + RCVT)], [])]),
                 None, None, None, 'RCVT')
    expect_th073('asm IF片枝の負RCVT -> TH073',
                 gen.Program(prep_stmts=[('raw',
                     pushb(1) + bytes([0x58]) + pushb(0) + RCVT
                     + bytes([0x1B]) + pushw(-1) + RCVT
                     + bytes([0x59]))]),
                 None, [7], None, 'RCVT')

    # --- Modify ソース経路 asm MIAP/MIRP/DELTAC (是正前素通り) ---
    for asm in ('PUSHB[0] 0; PUSHW[0] -1; MIAP[0];',
                'PUSHB[0] 0; PUSHB[0] 100; MIRP[0];',
                'PUSHB[0] 0; MPPEM[]; PUSHB[0] 1; DELTAC1[];'):
        with tempfile.TemporaryDirectory() as td:
            base = str(Path(td) / 'base.ttf')
            rect = [[(100, 0), (100, 1400), (900, 1400), (900, 0)]]
            fullfont.make(base, [('H', 0x48, rect)], [1000],
                          lsbs=[100])
            src = (f'glyph("H") {{ unsafe(AllowStackGlitch) '
                   f'{{ asm {{ {asm} }} }} {MALIGN} }}')
            try:
                srcmod.modify_source(base, str(Path(td) / 'o.ttf'),
                                     mp.ModifyConfig(), src)
                check(f'ソース asm {asm} -> TH073', False,
                      '(受理された)')
            except mp.ModifyError as e:
                check(f'ソース asm {asm} -> TH073',
                      e.code == mp.TH073 and 'CVT' in e.message,
                      f"({e.code}: {e.message})")
            except Exception as e:  # noqa: BLE001
                check(f'ソース asm {asm} -> TH073', False,
                      f'(未捕捉 {type(e).__name__}: {e})')

    # --- 正常形は受理・バイト不変 ---
    got = expect_ok('既存cvt1件でRCVT0受理',
                    gen.Program(prep_stmts=[('raw', pushb(0) + RCVT)]),
                    cvt=[7])
    check('既存cvt1件でRCVT0のprepバイト不変',
          got is not None and got.payload.prep == pushb(0) + RCVT
          and got.payload.cvt == [],
          f"({got.payload.prep.hex() if got else None})")
    expect_ok('生成cvt6件で有界[0,5] RCVT受理',
              gen.Program(cvt=[0] * 6,
                          prep_stmts=[('raw', BOUNDED5 + RCVT)]))
    expect_th073('生成cvt5件で有界[0,5] RCVT -> TH073',
                 gen.Program(cvt=[0] * 5,
                             prep_stmts=[('raw', BOUNDED5 + RCVT)]),
                 None, None, None, 'RCVT', '出力 CVT 5 件')
    # keep-append: 出力は BaseCVT(既存2) + 生成1 = 3件。
    expect_ok('keep-append 添字2 (生成分) 受理',
              gen.Program(cvt=[200],
                          prep_stmts=[('raw', pushb(2) + RCVT)]),
              cvt=[7, 8])
    expect_th073('keep-append 添字3 (出力3件の範囲外) -> TH073',
                 gen.Program(cvt=[200],
                             prep_stmts=[('raw', pushb(3) + RCVT)]),
                 None, [7, 8], None, '出力 CVT 3 件')
    # replace: 出力は生成分のみ。
    replace = mp.ModifyConfig(mode='replace')
    expect_ok('replace 生成2件で添字1受理',
              gen.Program(cvt=[10, 20],
                          prep_stmts=[('raw', pushb(1) + RCVT)]),
              config=replace, cvt=[7, 8, 9])
    expect_th073('replace 生成2件で添字2 -> TH073',
                 gen.Program(cvt=[10, 20],
                             prep_stmts=[('raw', pushb(2) + RCVT)]),
                 replace, [7, 8, 9], None, '出力 CVT 2 件')
    # keep: 出力は既存分 (保持実使用でパディングされる分含む)。
    keep_cvt = mp.ModifyConfig(components={'cvt': 'keep'})
    expect_ok('cvt=keep 既存1件で添字0受理',
              gen.Program(prep_stmts=[('raw', pushb(0) + RCVT)]),
              config=keep_cvt, cvt=[7])
    expect_th073('cvt=keep 既存1件で添字1 -> TH073',
                 gen.Program(prep_stmts=[('raw', pushb(1) + RCVT)]),
                 keep_cvt, [7], None, '出力 CVT 1 件')
    # 保持prep RCVT[2] のパディングで出力3件になる形は、
    # 生成raw添字2も範囲内と証明できる。
    expect_ok('cvt=keep 保持RCVT[2]パディング込みで添字2受理',
              gen.Program(prep_stmts=[('raw', pushb(2) + RCVT)]),
              config=keep_cvt, cvt=[7],
              prep_bc=pushb(2) + RCVT)
    expect_th073('cvt=keep 保持パディング込みでも添字3 -> TH073',
                 gen.Program(prep_stmts=[('raw', pushb(3) + RCVT)]),
                 keep_cvt, [7], pushb(2) + RCVT, '出力 CVT 3 件')
    # DELTAC 個数0・範囲内ペアは受理。
    expect_ok('DELTAC個数0受理',
              glyph_raw(pushb(0) + bytes([0x73])))
    expect_ok('DELTAC範囲内ペア受理 (既存3件)',
              glyph_raw(pushb(0, 2, 1) + bytes([0x73])),
              cvt=[7, 8, 9])

    # --- 相対索引は従来どおり TH073 (証拠) ---
    expect_th073('相対rcvt負 -> TH073 (従来)',
                 gen.Program(cvt=[100], prep_stmts=[
                     ('decl', 'x', ('rcvt', -1))]),
                 None, None, None, '相対CVT索引')
    expect_th073('相対rcvt範囲外 -> TH073 (従来)',
                 gen.Program(cvt=[100], prep_stmts=[
                     ('decl', 'x', ('rcvt', 1))]),
                 None, None, None, '相対CVT索引')
    expect_th073('constrain相対索引負 -> TH073 (従来)',
                 gen.Program(cvt=[100], glyphs=[gen.GlyphProgram(
                     0x48, ops=[('constrain_pts', [0], [1], 0, -1)])]),
                 None, None, None, '相対CVT索引')

    # --- 既存診断の優先: 静的禁止WSは TH116 のまま ---
    with tempfile.TemporaryDirectory() as td:
        font = build_font(td)
        prog = gen.Program(prep_stmts=[('raw',
            pushb(0, 1) + bytes([0x42]) + pushw(-1) + RCVT)])
        try:
            gen.generate_payload(font, mp.ModifyConfig(), prog)
            check('禁止WS+負CVTはTH116優先', False, '(受理された)')
        except mp.ModifyError as e:
            check('禁止WS+負CVTはTH116優先', e.code == mp.TH116,
                  f"({e.code}: {e.message})")

    # --- 分類不変形ハッシュ (compiler40/41 ピン) ---
    r = fullpath.compile_source(f'glyph("A") {{ {SHP1} {ALIGN} }}')
    got_hash = hashlib.sha256(r.font_bytes or b'').hexdigest()
    check('font_bytes: Standalone単独SHP1不変',
          r.codes == [] and got_hash.startswith('a3b67c187929913b'),
          f"({r.codes}, {got_hash[:12]}…)")
    r = fullpath.compile_source(f'glyph("A") {{ {ALIGN} }}')
    got_hash = hashlib.sha256(r.font_bytes or b'').hexdigest()
    check('font_bytes: Standalone Alignのみ不変',
          r.codes == [] and got_hash.startswith('9d2643200f39f2b7'),
          f"({r.codes}, {got_hash[:12]}…)")
    with tempfile.TemporaryDirectory() as td:
        out = str(Path(td) / 'out.ttf')
        srcmod.modify_source(DEJAVU, out, mp.ModifyConfig(),
                             f'glyph("H") {{ {SHP1} {MALIGN} }}')
        got_hash = hashlib.sha256(Path(out).read_bytes()).hexdigest()
        check('Modify既定SHP1: 出力バイト不変',
              got_hash.startswith('53c105f0ba31503a'),
              f"({got_hash[:12]}…)")

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == '__main__':
    raise SystemExit(main())
