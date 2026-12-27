#!/usr/bin/env python3
"""compiler85: K05 残FAIL修正 (系統B)。

候補は compiler84 残FAILの「空・複合グリフの展開後点数」。
点参照証明そのものは安全側であった: 空グリフの asm/compute
は TH069、複合グリフ (実輪郭あり) の asm 点参照は展開後
点数がこの段で確定しないため TH025、輪郭参照は TH108 で
止まり、安全側でない受理は無かった (過剰拒否)。

安全側でない既存受理は点数上限・maxp 計上側にあった。
輪郭・点数系 maxp 6欄 (maxPoints / maxContours /
maxCompositePoints / maxCompositeContours /
maxComponentElements / maxComponentDepth) は uint16 欄で、
仕様5.2節は実態が 65,535 を超える形 (例: 30,000点×3合成の
展開後90,000点) を TH063 BinaryFieldOverflow と定めるが、
実測では次が全て診断なく受理されていた:

- Standalone: 30,000点グリフ3個を compose した展開後
  90,000点の複合グリフ、入れ子複合の展開後120,000点、
  65,536点の単純グリフ (従来 TH111)、65,536輪郭の単純
  グリフ、展開後90,000輪郭の複合グリフ。合成 maxp は
  実態を覆っていなかった (複合系欄は0のまま)。
- Modify: 展開後90,000点・90,000輪郭の複合グリフ、
  65,536点の単純グリフ、65,536要素の複合グリフを持つ
  入力フォントが modify_source / generate_payload /
  program_from_source で受理され、適用段の実態修復
  (compiler56) が 65,535 で頭打ちにした maxp で出力
  されていた。

是正は、展開後点数・輪郭数・要素数・深さを飽和加算
(65,536で頭打ち) のメモ化 DAG 計数で数え、65,535 を
超えたら既存コード TH063 (新規診断なし) で止めること
である。fullpath (Standalone 宣言グリフ + compose グラフ)、
generate.generate_payload (入力フォント実態)、
source.program_from_source (同一判定を前倒し) に入れた。
空グリフは0点0輪郭、展開後ちょうど65,535点/輪郭・
65,535要素は従来どおり受理し、正常入力バイトは不変
(是正前実測ハッシュで固定)。循環 (TH026)・欠落
コンポーネント (TH028) の既存診断は変えていない。

直接 Payload 経路 (open_input / make_plan / apply_modify /
plan_bases) は当初 modify_proto.py の範囲で本検査を通らず
頭打ち maxp で受理されていたが、compiler86 で同じ飽和
計数を TH063 とし是正済みである (本テストの直接 Payload
期待も TH063 へ更新。詳細は test_compiler86_k05b)。
循環・欠落・切断・var 複合の平坦化は証明できないため
数えない。複合グリフの asm 点参照を展開後点数で証明
して通す形は compiler89 で実施され、有効参照は受理される
ようになった (本テストの旧残FAIL期待2件も受理へ追随。
過剰拒否の解消であり期待緩和ではない。範囲外参照の
TH025/TH108 は test_compiler89_residual_b で固定)。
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
import generate as gen  # noqa: E402
import modify_proto as mp  # noqa: E402
import source as srcmod  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402
from fontTools.ttLib.tables._g_l_y_f import (  # noqa: E402
    Glyph, GlyphComponent, GlyphCoordinates)
from fontTools.ttLib.tables.ttProgram import Program as TTProgram  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
ALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid();')
MALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
          'Baseline.AlignToGrid();')
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
RECT = [[(100, 0, 1), (500, 0, 1), (500, 700, 1), (100, 700, 1)]]


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def big(n: int):
    return [[(100 + (i % 400), (i // 400) * 10 % 700, 1)
             for i in range(n)]]


def standalone(name, src, contours, want, prefix=None):
    r = fullpath.compile_source(src, contours)
    got = hashlib.sha256(r.font_bytes or b'').hexdigest()
    if want:
        check(name, r.codes == want and not r.font_bytes,
              f"({r.codes})")
    elif prefix:
        check(name, r.codes == [] and got.startswith(prefix),
              f"({r.codes}, {got[:12]}…)")
    else:
        check(name, r.codes == [] and bool(r.font_bytes),
              f"({r.codes})")
    return r


def composite(names):
    g = Glyph()
    g.numberOfContours = -1
    g.xMin, g.yMin, g.xMax, g.yMax = 100, 0, 900, 1400
    g.components = []
    for n in names:
        c = GlyphComponent()
        c.glyphName = n
        c.x = 0
        c.y = 0
        c.flags = 0x0002
        g.components.append(c)
    return g


def simple_pts(n: int):
    g = Glyph()
    g.numberOfContours = 1
    g.xMin, g.yMin, g.xMax, g.yMax = 100, 0, 500, 700
    g.endPtsOfContours = [n - 1]
    g.coordinates = GlyphCoordinates(
        [(100 + (i % 400), (i // 400) * 10 % 700)
         for i in range(n)])
    g.flags = bytearray([1] * n)
    g.program = TTProgram()
    return g


def simple_many_contours(nc: int):
    # 1点だけを nc 輪郭で共有する形: 点数1・輪郭数 nc。
    g = Glyph()
    g.numberOfContours = nc
    g.xMin, g.yMin, g.xMax, g.yMax = 100, 0, 500, 700
    g.endPtsOfContours = [0] * nc
    g.coordinates = GlyphCoordinates([(100, 0)])
    g.flags = bytearray([1])
    g.program = TTProgram()
    return g


def empty_glyph():
    g = Glyph()
    g.numberOfContours = 0
    g.xMin = g.yMin = g.xMax = g.yMax = 0
    return g


def build(path, glyphs, zero_decl=False):
    rect = [[(100, 0), (100, 1400), (900, 1400), (900, 0)]]
    tri = [[(100, 0), (500, 1400), (900, 0)]]
    fullfont.make(path, [('H', 0x48, rect), ('A', 0x41, tri),
                         ('B', 0x42, tri), ('C', 0x43, tri),
                         ('D', 0x44, tri)], [1000] * 5)
    f = TTFont(path, recalcBBoxes=False)
    for n, g in glyphs.items():
        f['glyf'][n] = g
    if zero_decl:
        for k in ('maxPoints', 'maxContours', 'maxCompositePoints',
                  'maxCompositeContours', 'maxComponentElements',
                  'maxComponentDepth'):
            setattr(f['maxp'], k, 0)
    f.save(path)


def modify_routes(name, glyphs, want, zero_decl=False):
    """generate / program_from_source / modify_source の3入口と、
    直接 Payload を測る。want=None は全入口受理。"""
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build(base, glyphs, zero_decl=zero_decl)
        codes = {}
        for label, fn in [
                ('generate_payload',
                 lambda: gen.generate_payload(
                     mp.open_input(base), mp.ModifyConfig(),
                     gen.Program())),
                ('program_from_source',
                 lambda: srcmod.program_from_source(
                     mp.open_input(base),
                     f'glyph("H") {{ {MALIGN} }}',
                     mp.ModifyConfig())),
                ('modify_source',
                 lambda: srcmod.modify_source(
                     base, str(Path(td) / 'o.ttf'),
                     mp.ModifyConfig(),
                     f'glyph("H") {{ {MALIGN} }}')),
                ('direct_payload',
                 lambda: mp.modify_file(
                     base, str(Path(td) / 'd.ttf'),
                     mp.ModifyConfig(), mp.Payload()))]:
            try:
                fn()
                codes[label] = None
            except Exception as e:  # noqa: BLE001
                codes[label] = getattr(e, 'code', type(e).__name__)
        if want is None:
            check(name, all(v is None for v in codes.values()),
                  f"({codes})")
        else:
            check(name,
                  codes['generate_payload'] == want
                  and codes['program_from_source'] == want
                  and codes['modify_source'] == want,
                  f"({codes})")
            # 直接 Payload も compiler86 で TH063 (旧残FAIL境界)。
            check(f'{name}・直接Payloadも TH063',
                  codes['direct_payload'] == want,
                  f"({codes['direct_payload']})")
        return base, codes


def main() -> int:
    # --- Standalone: 展開後点数・輪郭数の上限 (是正前は受理) ---
    standalone(
        'Standalone 展開後90000点 (30000x3) は TH063',
        'unsafe(IgnoreDof) glyph("A") { } glyph("B") { '
        'compose("A" @(0,0)); compose("A" @(0,0)); '
        'compose("A" @(0,0)); compute { var x: int = 1; } }',
        {'A': big(30000), 'B': []}, ['TH063'])
    standalone(
        'Standalone 展開後65538点 (21846x3) は TH063',
        'unsafe(IgnoreDof) glyph("A") { } glyph("B") { '
        'compose("A" @(0,0)); compose("A" @(0,0)); '
        'compose("A" @(0,0)); compute { var x: int = 1; } }',
        {'A': big(21846), 'B': []}, ['TH063'])
    standalone(
        'Standalone 入れ子複合 展開後120000点は TH063',
        'unsafe(IgnoreDof) glyph("A") { } '
        'glyph("C") { compose("A" @(0,0)); compose("A" @(0,0)); } '
        'glyph("D") { compose("C" @(0,0)); compose("C" @(0,0)); '
        'compute { var x: int = 1; } }',
        {'A': big(30000), 'C': [], 'D': []}, ['TH063'])
    standalone(
        'Standalone 展開後90000輪郭は TH063',
        'unsafe(IgnoreDof) glyph("A") { } glyph("B") { '
        'compose("A" @(0,0)); compose("A" @(0,0)); '
        'compose("A" @(0,0)); compute { var x: int = 1; } }',
        {'A': [[(100, 0, 1)] for _ in range(30000)], 'B': []},
        ['TH063'])
    standalone(
        'Standalone 単純65536点は TH063 (従来 TH111)',
        'unsafe(IgnoreDof) glyph("A") { }',
        {'A': big(65536)}, ['TH063'])
    standalone(
        'Standalone 単純65536輪郭は TH063',
        'unsafe(IgnoreDof) glyph("A") { }',
        {'A': [[(100, 0, 1)] for _ in range(65536)]}, ['TH063'])

    # --- Standalone: 境界内・空・正常形は不変 ---
    # 複合2件のハッシュは compiler131 系統E で追随した: 従来は
    # compose が単純グリフとして合成され maxp 複合欄も0だった
    # (仕様5.5.6違反)。現在は3成分の Composite レコードで
    # maxCompositePoints=65535 / 空成分は0、compute 命令も
    # WE_HAVE_INSTRUCTIONS で保持される。
    standalone(
        'Standalone 展開後65535点 (21845x3) は受理・バイト不変',
        'unsafe(IgnoreDof) glyph("A") { } glyph("B") { '
        'compose("A" @(0,0)); compose("A" @(0,0)); '
        'compose("A" @(0,0)); compute { var x: int = 1; } }',
        {'A': big(21845), 'B': []}, None,
        prefix='5389530b136f6920')
    r = standalone(
        'Standalone 単純65535点は受理',
        'unsafe(IgnoreDof) glyph("A") { }',
        {'A': big(65535)}, None)
    max_points = TTFont(io.BytesIO(r.font_bytes))[
        'maxp'].maxPoints if r.font_bytes else None
    check('Standalone 単純65535点 maxp.maxPoints=65535',
          max_points == 65535, f"({max_points})")
    standalone(
        'Standalone 空コンポーネント複合は受理・バイト不変',
        'unsafe(IgnoreDof) glyph("A") { } glyph("C") { } '
        'glyph("B") { compose("C" @(0,0)); compose("C" @(0,0)); '
        'compose("C" @(0,0)); compute { var x: int = 1; } }',
        {'A': RECT, 'C': [], 'B': []}, None,
        prefix='f7b7c4dfbd17d3bd')
    standalone(
        'Standalone 空グリフのみは受理',
        'glyph("C") { }', {'C': []}, None)
    standalone(
        'Standalone Alignのみ正常形バイト不変',
        f'glyph("A") {{ {ALIGN} }}', None, None,
        prefix='9d2643200f39f2b7')

    # --- Standalone: 既存診断の境界は不変 ---
    standalone(
        'Standalone compose循環は TH026 のまま',
        'glyph("A") { compose("B" @(0,0)); } '
        'glyph("B") { compose("A" @(0,0)); }',
        {'A': [], 'B': []}, ['TH026'])
    standalone(
        'Standalone 欠落コンポーネントは TH028 のまま',
        'glyph("B") { compose("ZZZ" @(0,0)); '
        'compute { var x: int = 1; } }',
        {'B': []}, ['TH028'])
    standalone(
        'Standalone 複合 asm 点参照は受理 (compiler89 展開後証明)',
        f'glyph("A") {{ {ALIGN} }} glyph("B") {{ '
        'compose("A" @(0,0)); unsafe(AllowStackGlitch) '
        '{ asm { PUSHB[0] 0; MDAP[0]; } } }',
        {'A': RECT, 'B': []}, None)
    standalone(
        'Standalone 複合 asm 輪郭参照は受理 (compiler89 展開後証明)',
        f'glyph("A") {{ {ALIGN} }} glyph("B") {{ '
        'compose("A" @(0,0)); unsafe(AllowStackGlitch) '
        '{ asm { PUSHB[0] 0; SHC[0]; } } }',
        {'A': RECT, 'B': []}, None)
    standalone(
        'Standalone 空 asm 点参照は TH069 のまま',
        f'glyph("A") {{ {ALIGN} }} glyph("C") {{ '
        'unsafe(AllowStackGlitch) '
        '{ asm { PUSHB[0] 0; MDAP[0]; } } }',
        {'A': RECT, 'C': []}, ['TH069'])

    # --- Modify: 展開後上限 (是正前は頭打ち maxp で受理) ---
    modify_routes(
        'Modify 展開後90000点 (30000x3) は TH063',
        {'A': simple_pts(30000), 'B': composite(['A'] * 3)},
        'TH063')
    modify_routes(
        'Modify 入れ子複合 展開後120000点は TH063',
        {'A': simple_pts(30000), 'C': composite(['A'] * 2),
         'D': composite(['C'] * 2)},
        'TH063')
    modify_routes(
        'Modify 単純65536点は TH063',
        {'A': simple_pts(65536)}, 'TH063')
    modify_routes(
        'Modify 要素65536 (空コンポーネント) は TH063',
        {'C': empty_glyph(), 'B': composite(['C'] * 65536)},
        'TH063')
    modify_routes(
        'Modify 展開後90000輪郭は TH063',
        {'A': simple_many_contours(30000),
         'B': composite(['A'] * 3)},
        'TH063')

    # --- Modify: 境界内・空・証明不能は従来どおり ---
    modify_routes(
        'Modify 展開後65535点 (21845x3) は全入口受理',
        {'A': simple_pts(21845), 'B': composite(['A'] * 3)},
        None)
    modify_routes(
        'Modify 要素65535 (空コンポーネント) は全入口受理',
        {'C': empty_glyph(), 'B': composite(['C'] * 65535)},
        None)
    modify_routes(
        'Modify 展開後65535輪郭は全入口受理',
        {'A': simple_many_contours(21845),
         'B': composite(['A'] * 3)},
        None)
    modify_routes(
        'Modify 空コンポーネント複合は全入口受理',
        {'C': empty_glyph(), 'B': composite(['C'] * 3)},
        None)
    modify_routes(
        'Modify 循環複合は全入口 TH070 (compiler87)',
        {'A': composite(['B']), 'B': composite(['A'])},
        'TH070')

    # 境界ちょうどは宣言0から実態65535へ修復される (頭打ち
    # ではなく正確な計上)。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build(base, {'A': simple_pts(21845),
                     'B': composite(['A'] * 3)}, zero_decl=True)
        srcmod.modify_source(base, out, mp.ModifyConfig(),
                             f'glyph("H") {{ {MALIGN} }}')
        m = TTFont(out)['maxp']
        check('Modify 展開後65535点 宣言0->maxCompositePoints '
              '65535へ正確に修復',
              m.maxCompositePoints == 65535
              and m.maxPoints == 21845,
              f"({m.maxPoints}, {m.maxCompositePoints})")

    # 実フォント正常入力はバイト不変 (compiler83/84/85A と一致)。
    with tempfile.TemporaryDirectory() as td:
        out = str(Path(td) / 'o.ttf')
        srcmod.modify_source(DEJAVU, out, mp.ModifyConfig(),
                             f'glyph("H") {{ {MALIGN} }}')
        got = hashlib.sha256(Path(out).read_bytes()).hexdigest()
        check('Modify DejaVuSans Align 出力バイト不変',
              got.startswith('a44655de8212ebc8'), f"({got[:12]}…)")

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
