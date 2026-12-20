#!/usr/bin/env python3
"""compiler49: K05 残FAIL縮小 (系統A)。

資源計上の対称性監査をコンポーネントモードの keep 分岐へ
広げ、安全側でない既存受理2形を発見し是正した。

(1) fpgm/prep/cvt/gasp の keep が生成分を黙って捨てていた。
glyph_instr=keep だけが対象指定との競合として TH073 だった
のに、他コンポーネントは keep でも生成 Payload を素通しで
破棄していた。実測 (是正前): fpgm=keep で関数1件のソースが
fpgm テーブル無し・maxFunctionDefs=0 のまま、存在しない
関数0への CALL を含むグリフ命令で受理・生成された
(BaseFDEF=0 のため既存関数0があれば衝突もする)。
cvt=keep で tokens の ConstrainTo が cvt テーブル無しのまま
MIRP を出し (BaseCVT=0 のため既存エントリ誤参照または
範囲外)、prep=keep で大域初期化が捨てられグリフが未初期化
スロットを読んだ。是正は glyph_instr=keep と同形に、生成分
が非空の keep を TH073 とすることである。生成分が空の keep
(既存内容の保持のみ、glyph 整列のみ等) は従来どおり受理
する。

(2) fpgm=keep で maxFunctionDefs が素通しだった。keep-append
は BaseFDEF (既存最大ID+1) 経由で実態を含み、replace は
新規分と保持確定分で数えるのに、keep 分岐だけ再計算が
無く、FDEF ID 5 があるのに maxFunctionDefs=1 の入力が
そのまま出力され仕様5.7.8節「出力される FDEF 総数以上」に
反していた。是正は既存 fpgm の最大ID+1 と保持 prep/グリフ
の確定最大ID+1 まで上げることである。既存値が実態以上なら
不変。

生成バイト変化は、(1) 従来受理されていた keep 競合形が
TH073 になる診断変化のみ (生成バイト自体は不変)、
(2) fpgm=keep で既存 maxFunctionDefs が実態より小さい形の
maxp.maxFunctionDefs (とチェックサム) のみに限る。
分類不変形は compiler40/41 のハッシュ一致で固定する。

残FAIL: 負・無界の CVT 添字、直接 API raw CVT 参照、
CVT 規範の本文明記、MPS/GETINFO/GC/MD/RS/RCVT 由来と
MPPEM そのものの動的点番号、証明できない RP 間接参照、
単独 raw 入口依存・入口未証明経路、SROUND 下/同点
ODD・EVEN、ROUND/NROUND 個数、tz_* 最終値、注釈なし
素通り (意図的維持)、型証明不能 WS[]、保持上限超過、
maxZones 要求0でも2 (Standalone) と maxFunctionDefs
下限80の安全側過剰、輪郭・点数系フィールドが実態より
小さい破損入力の保持 (仕様5.7.8で保持可・実態合わせは
任意)、証明できない保持 FDEF ID (動的 ID 等) の
maxFunctionDefs 反映。失敗は FAIL 明示・非0終了。
"""
from __future__ import annotations

import hashlib
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import fullfont  # noqa: E402
import fullpath  # noqa: E402
import modify_proto as mp  # noqa: E402
import source as srcmod  # noqa: E402
from fontTools.ttLib import TTFont, newTable  # noqa: E402
from fontTools.ttLib.tables import ttProgram  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
ALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid();')
MALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
          'Baseline.AlignToGrid();')
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
SHP1 = ('unsafe(AllowStackGlitch) { asm { PUSHB[0] 0; '
        'SHP[1]; } }')
FN_SRC = ('fpgm { fn f0() -> int { return 1; } } '
          f'glyph("H") {{ compute {{ val x = f0(); }} {MALIGN} }}')
PREP_SRC = ('prep { var q: int = 1; } '
            f'glyph("H") {{ compute {{ val x = q; }} {MALIGN} }}')
CVT_SRC = ('tokens { val W = 240.funits; } '
           'glyph("H") { VerticalPair.Leftmost.Width.'
           f'ConstrainTo(Tokens.W); Baseline.AlignToGrid(); }}')
GLYPH_SRC = f'glyph("H") {{ {MALIGN} }}'


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def build_base(path, declared_fdefs=None, fpgm_bc=None,
               prep_bc=None, glyph_bc=None):
    fullfont.make(path, [('H', 0x48,
                          [[(100, 0), (100, 1400),
                            (900, 1400), (900, 0)]])], [1000])
    f = TTFont(path)
    for tag, bc in (('fpgm', fpgm_bc), ('prep', prep_bc)):
        if bc is not None:
            t = newTable(tag)
            pr = ttProgram.Program()
            pr.fromBytecode(bc)
            t.program = pr
            f[tag] = t
    if glyph_bc is not None:
        pr = ttProgram.Program()
        pr.fromBytecode(glyph_bc)
        f['glyf']['H'].program = pr
    if declared_fdefs is not None:
        f['maxp'].maxFunctionDefs = declared_fdefs
    f.save(path)


def modify_src(src, modes, **build_kw):
    """(ok, detail, out_font_or_None)。"""
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build_base(base, **build_kw)
        try:
            srcmod.modify_source(
                base, out, mp.ModifyConfig(components=modes), src)
        except Exception as e:  # noqa: BLE001
            return False, f"{getattr(e, 'code', type(e).__name__)}: {e}", None
        return True, '', TTFont(out)


def expect_th073(name, src, modes):
    ok, detail, _f = modify_src(src, modes)
    check(name, not ok and detail.startswith('TH073'),
          f"({detail})")


def main() -> int:
    # --- (1) keep 競合: 是正前は生成分を捨てて受理されていた ---
    expect_th073('ソース fpgm=keep + 関数 -> TH073',
                 FN_SRC, {'fpgm': 'keep'})
    expect_th073('ソース prep=keep + 大域初期化 -> TH073',
                 PREP_SRC, {'prep': 'keep'})
    expect_th073('ソース cvt=keep + tokens -> TH073',
                 CVT_SRC, {'cvt': 'keep'})

    # keep-append の同形は従来どおり受理され生成分が出る。
    ok, detail, f = modify_src(FN_SRC, {'fpgm': 'keep-append'})
    check('ソース fpgm=keep-append + 関数 -> fpgm/maxp反映',
          ok and 'fpgm' in f and f['maxp'].maxFunctionDefs >= 1,
          f"({detail})")
    ok, detail, f = modify_src(PREP_SRC, {'prep': 'keep-append'})
    check('ソース prep=keep-append + 大域初期化 -> prep反映',
          ok and 'prep' in f
          and len(f['prep'].program.getBytecode()) > 0,
          f"({detail})")
    ok, detail, f = modify_src(CVT_SRC, {'cvt': 'keep-append'})
    check('ソース cvt=keep-append + tokens -> cvt反映',
          ok and 'cvt ' in f and list(f['cvt '].values) == [240],
          f"({detail})")

    # 生成分が空の keep (保持のみ) は誤拒否しない。
    for comp in ('fpgm', 'prep', 'cvt'):
        ok, detail, _f = modify_src(GLYPH_SRC, {comp: 'keep'})
        check(f'ソース {comp}=keep + 整列のみ -> 受理', ok,
              f"({detail})")

    # --- (1) 直接 Payload API の keep 競合 ---
    def payload_case(name, modes, payload, want_ok):
        with tempfile.TemporaryDirectory() as td:
            base = str(Path(td) / 'base.ttf')
            out = str(Path(td) / 'o.ttf')
            build_base(base)
            try:
                mp.modify_file(base, out,
                               mp.ModifyConfig(components=modes),
                               payload)
                ok, detail = True, ''
            except Exception as e:  # noqa: BLE001
                ok = False
                detail = f"{getattr(e, 'code', type(e).__name__)}: {e}"
            check(name, ok == want_ok
                  and (want_ok or detail.startswith('TH073')),
                  f"({detail})")

    payload_case('Payload fpgm=keep + fpgm列 -> TH073',
                 {'fpgm': 'keep'},
                 mp.Payload(fpgm=bytes([0xB0, 0, 0x2C, 0x2D]),
                            new_functions=1), False)
    payload_case('Payload fpgm=keep + new_functionsのみ -> TH073',
                 {'fpgm': 'keep'}, mp.Payload(new_functions=1), False)
    payload_case('Payload prep=keep + prep列 -> TH073',
                 {'prep': 'keep'}, mp.Payload(prep=bytes([0x01])),
                 False)
    payload_case('Payload cvt=keep + cvt -> TH073',
                 {'cvt': 'keep'}, mp.Payload(cvt=[240]), False)
    payload_case('Payload gasp=keep(既定) + gasp内容 -> TH073',
                 {}, mp.Payload(gasp=[(0xFFFF, 0x000F)]), False)
    payload_case('Payload gasp=replace + gasp内容 -> 受理',
                 {'gasp': 'replace'},
                 mp.Payload(gasp=[(0xFFFF, 0x000F)]), True)
    payload_case('Payload 全keep + 空 -> 受理',
                 {'fpgm': 'keep', 'prep': 'keep', 'cvt': 'keep'},
                 mp.Payload(), True)

    # --- (2) fpgm=keep の maxFunctionDefs 実態反映 ---
    fdef5 = bytes([0xB0, 5, 0x2C, 0x2D])  # PUSHB 5; FDEF; ENDF
    for declared, want in ((1, 6), (6, 6), (10, 10)):
        ok, detail, f = modify_src(
            GLYPH_SRC, {'fpgm': 'keep'},
            declared_fdefs=declared, fpgm_bc=fdef5)
        got = f['maxp'].maxFunctionDefs if ok else None
        check(f'fpgm=keep 宣言{declared}/実ID5 -> maxp={want}',
              ok and got == want, f"({detail}, got={got})")
    ok, detail, f = modify_src(GLYPH_SRC, {'fpgm': 'keep'},
                               declared_fdefs=0)
    check('fpgm=keep FDEF無し宣言0 -> maxp=0',
          ok and f['maxp'].maxFunctionDefs == 0, f"({detail})")
    # 保持 prep 内の確定 FDEF ID も反映する。
    ok, detail, f = modify_src(
        GLYPH_SRC, {'fpgm': 'keep'}, declared_fdefs=1,
        prep_bc=bytes([0xB0, 7, 0x2C, 0x2D]))
    got = f['maxp'].maxFunctionDefs if ok else None
    check('fpgm=keep 保持prep FDEF ID7/宣言1 -> maxp=8',
          ok and got == 8, f"({detail}, got={got})")
    # 保持グリフ内の確定 FDEF ID も反映する。
    ok, detail, f = modify_src(
        GLYPH_SRC, {'fpgm': 'keep'}, declared_fdefs=1,
        glyph_bc=bytes([0xB0, 3, 0x2C, 0x2D]))
    got = f['maxp'].maxFunctionDefs if ok else None
    check('fpgm=keep 保持glyph FDEF ID3/宣言1 -> maxp=4',
          ok and got == 4, f"({detail}, got={got})")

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
    r = fullpath.compile_source(
        'glyph("A") { unsafe(AllowStackGlitch) { asm { '
        f'PUSHB[0] 5; GC[0]; POP[]; }} }} {ALIGN} }}')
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
