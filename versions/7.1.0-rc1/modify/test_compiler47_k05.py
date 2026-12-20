#!/usr/bin/env python3
"""compiler47: K05 残FAIL縮小 (系統A)。

残FAIL候補の実測で、資源計上の対称性から安全側で
ない既存受理として「maxFunctionDefs の出力欠落」を
発見した。仕様5.2節の式は
maxFunctionDefs = Count(ReachableUserFunctions)
+ Count(ReferencedCompilerHelpers) で、資源段は
その function_count を算定し TH110 (>65,535) の
判定にも使うのに、Standalone の maxp 出力は
80 固定だった。到達可能関数81件のプログラムが
codes=[] で受理・生成され、fpgm には FDEF が
81件出るのに maxp.maxFunctionDefs=80 だった
(100件・200件でも80)。Zone 0 点 (compiler40) と
CVT 添字 (compiler46) と同形の「計上はあるが
出力が欠ける」過少計上で、VM が超過分の関数
定義を拒否・誤割当し得る。

是正は max(80, function_count) を書くことである。
80 の下限は maxZones=2・maxStackElements の
下限32と同種の安全側過剰として残し、80件以下
の形は生成バイト不変とする (仕様式との差は
過剰方向のみ)。Modify ソース経路は従来から
max(既存値, BaseFDEF+新規関数数) を書いており
変更しない (実経路で確認する)。直接 Program API
は payload.new_functions 経由で同じ Modify 側の
算定に乗るため変更しない。

生成バイト変化は、function_count が80を超える
形の maxp.maxFunctionDefs (とチェックサム) のみ
に限る。分類不変形は compiler40/41 のハッシュ
一致で固定する。

あわせて compiler46 で残した「CVT パディング+
TH105 の規範は変更履歴45が唯一の記述で本文
明記は次弾以降の判断」を検討した。仕様編集は
変更履歴追記のみという本弾の制約 (系統Bが生成表
再生成で追随する) の下では本文条項の新設は
MUST 数と K08 生成表へ影響するため行わず、
変更履歴46でその判断を明記して残す。

残FAIL: 負・無界の CVT 添字、直接 API raw CVT
参照、CVT 規範の本文明記、MPS/GETINFO/GC/MD/
RS/RCVT 由来と MPPEM そのものの動的点番号、
証明できない RP 間接参照、単独 raw 入口依存、
SROUND 下/同点 ODD・EVEN、ROUND/NROUND 個数、
tz_* 最終値、注釈なし素通り (意図的維持)、
型証明不能 WS[]、保持上限超過、maxZones 要求
0 でも2 と maxFunctionDefs 下限80の安全側過剰。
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
import fullfont  # noqa: E402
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


def fdefs_of(r):
    """(maxp.maxFunctionDefs, fpgm 内の実 FDEF 数)。"""
    if not r.font_bytes:
        return None, None
    f = TTFont(io.BytesIO(r.font_bytes))
    actual = 0
    if 'fpgm' in f:
        actual = sum(1 for a in f['fpgm'].program.getAssembly()
                     if a.strip().startswith('FDEF'))
    return f['maxp'].maxFunctionDefs, actual


def fns_source(n, extra_compute=''):
    fns = ' '.join(f'fn f{i}() -> int {{ return 1; }}'
                   for i in range(n))
    calls = ' + '.join(f'f{i}()' for i in range(n)) or '1'
    return (f'fpgm {{ {fns} }} glyph("A") {{ compute '
            f'{{ val x = {calls}; {extra_compute} }} {ALIGN} }}')


def expect_fdefs(name, r, want_count, want_maxp):
    maxp, actual = fdefs_of(r)
    check(name, r.codes == [] and maxp == want_maxp
          and actual == want_count
          and r.resource.get('function_count') == want_count,
          f"({r.codes}, maxp={maxp}, actual={actual}, "
          f"fc={r.resource.get('function_count')})")


def main() -> int:
    # --- 下限80以下: 従来どおり80 (安全側過剰、バイト不変) ---
    for n in (0, 1, 79, 80):
        expect_fdefs(f'関数{n}件: maxpは下限80',
                     fullpath.compile_source(fns_source(n)), n, 80)

    # --- 80超過: 是正前は maxp=80 のまま受理されていた ---
    for n in (81, 100, 200):
        expect_fdefs(f'関数{n}件: maxp={n}',
                     fullpath.compile_source(fns_source(n)), n, n)

    # --- helper 込みの function_count で数える ---
    # 除算は signed_tdiv + tdiv_pos の2 helper を参照する。
    expect_fdefs('関数78件+除算helper2件=80: 下限80',
                 fullpath.compile_source(
                     fns_source(78, 'val y = 100 / 3;')), 80, 80)
    expect_fdefs('関数79件+除算helper2件=81: maxp=81',
                 fullpath.compile_source(
                     fns_source(79, 'val y = 100 / 3;')), 81, 81)
    expect_fdefs('関数100件+除算helper2件=102: maxp=102',
                 fullpath.compile_source(
                     fns_source(100, 'val y = 100 / 3;')), 102, 102)

    # --- 到達可能性: 死関数は数えず、推移・prep 到達は数える ---
    fns = ' '.join(f'fn f{i}() -> int {{ return 1; }}'
                   for i in range(100))
    r = fullpath.compile_source(
        f'fpgm {{ {fns} }} glyph("A") {{ compute '
        f'{{ val x = f0(); }} {ALIGN} }}')
    expect_fdefs('死関数99件+到達1件: 実FDEF1・maxp下限80', r, 1, 80)
    leaves = ' '.join(f'fn f{i}() -> int {{ return 1; }}'
                      for i in range(80))
    calls = ' + '.join(f'f{i}()' for i in range(80))
    r = fullpath.compile_source(
        f'fpgm {{ {leaves} fn top() -> int '
        f'{{ return {calls}; }} }} glyph("A") {{ compute '
        f'{{ val x = top(); }} {ALIGN} }}')
    expect_fdefs('推移到達81件 (top+葉80): maxp=81', r, 81, 81)
    fns = ' '.join(f'fn f{i}() -> int {{ return 1; }}'
                   for i in range(81))
    calls = ' + '.join(f'f{i}()' for i in range(81))
    r = fullpath.compile_source(
        f'fpgm {{ {fns} }} prep {{ val x = {calls}; }} '
        f'glyph("A") {{ {ALIGN} }}')
    expect_fdefs('prep到達81件: maxp=81', r, 81, 81)

    # --- Modify 実経路: 従来から正しく書く (変更なしの確認) ---
    # 入力は maxFunctionDefs=0 の小フォントとし、新規関数数
    # の伝播を見る (81件でも maxp=81・実FDEF81 を別途実測
    # したが、Modify 解析が関数数に対して急激に重くなる
    # ためスイート内は40件に留める)。
    fns = ' '.join(f'fn f{i}() -> int {{ return 1; }}'
                   for i in range(40))
    calls = ' + '.join(f'f{i}()' for i in range(40))
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        fullfont.make(base, [('H', 0x48,
                              [[(100, 0), (100, 1400),
                                (900, 1400), (900, 0)]])], [1000])
        srcmod.modify_source(
            base, out, mp.ModifyConfig(),
            f'fpgm {{ {fns} }} glyph("H") {{ compute '
            f'{{ val x = {calls}; }} {MALIGN} }}')
        f = TTFont(out)
        actual = sum(1 for a in f['fpgm'].program.getAssembly()
                     if a.strip().startswith('FDEF')) \
            if 'fpgm' in f else 0
        check('Modify実経路: 関数40件でmaxp>=実FDEF数',
              f['maxp'].maxFunctionDefs >= actual == 40,
              f"(maxp={f['maxp'].maxFunctionDefs}, "
              f"actual={actual})")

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
