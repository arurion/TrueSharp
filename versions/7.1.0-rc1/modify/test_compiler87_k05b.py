#!/usr/bin/env python3
"""compiler87: K05 残FAIL修正 (系統B)。

compiler86 残FAILの2クラスを是正する。第一に、形の壊れた
展開済みグリフ (非整数・bool・None・欠落の
numberOfContours、名前の読めない・欠落したコンポーネント、
endPts/coordinates/flags の型・件数不整合等) は計画段を
受理し apply_modify 後段か保存時に未捕捉例外になるか、
輪郭・座標・コンポーネントが黙って落ちた壊れた出力に
なっていた。第二に、循環複合グリフと欠落コンポーネント・
範囲外 gid の複合は平坦化できず maxp・bbox 実態を証明
できないまま全入口で受理・出力されていた。

是正は modify_proto.py の _check_glyph_structure で、
生データ形 (ヘッダ・endPts 単調増加・消費長・コンポーネント
参照 gid・scale フラグ排他) と展開済み形 (輪郭数の型、
bbox int16、単純形の endPts/coordinates/flags 整合、
複合形の参照名実在・flags・xy/アンカー排他・transform
範囲、使われない属性の非空、program の可読性) を検証し、
参照グラフの循環を検出して、既存コード TH070 (新規診断
なし) で全直接入口 (open_input / plan_bases / make_plan /
apply_modify / modify_file) 共通に部分変更前に止めること
である。診断優先順は TH070 > TH063 (要素数65,536の
循環・欠落形も TH070)。正常入力バイトは不変
(compiler86 のハッシュで固定)。

残FAIL: 予約フラグビット・scale 0 等の保持される形
(アンカー点番号の実在範囲は compiler88、グリフ順に
無い余分な glyf 辞書項目は compiler93 で TH070 として
是正)。
失敗は FAIL 明示・非0終了。
"""
from __future__ import annotations

import hashlib
import struct
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import fullfont  # noqa: E402
import modify_proto as mp  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402
from fontTools.ttLib.tables._g_l_y_f import (  # noqa: E402
    Glyph, GlyphComponent, GlyphCoordinates)
from fontTools.ttLib.tables.ttProgram import Program as TTProgram  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def composite(names, flags=0x0002):
    g = Glyph()
    g.numberOfContours = -1
    g.xMin, g.yMin, g.xMax, g.yMax = 100, 0, 900, 1400
    g.components = []
    for n in names:
        c = GlyphComponent()
        c.glyphName = n
        c.x = 0
        c.y = 0
        c.flags = flags
        g.components.append(c)
    return g


def simple(nc=1, ends=None, coords=None, flags=None):
    g = Glyph()
    g.numberOfContours = nc
    g.xMin, g.yMin, g.xMax, g.yMax = 100, 0, 500, 700
    g.endPtsOfContours = [3] if ends is None else ends
    g.coordinates = GlyphCoordinates(
        [(100, 0), (100, 700), (500, 700), (500, 0)]) \
        if coords is None else coords
    g.flags = bytearray([1, 1, 1, 1]) if flags is None else flags
    g.program = TTProgram()
    return g


def empty_glyph():
    g = Glyph()
    g.numberOfContours = 0
    g.xMin = g.yMin = g.xMax = g.yMax = 0
    return g


def raw_glyph(data, nc):
    g = Glyph()
    g.data = data
    g.numberOfContours = nc
    return g


def build(path, glyphs):
    rect = [[(100, 0), (100, 1400), (900, 1400), (900, 0)]]
    tri = [[(100, 0), (500, 1400), (900, 0)]]
    fullfont.make(path, [('H', 0x48, rect), ('A', 0x41, tri),
                         ('B', 0x42, tri), ('C', 0x43, tri),
                         ('D', 0x44, tri)], [1000] * 5)
    f = TTFont(path, recalcBBoxes=False, recalcTimestamp=False)
    f['head'].created = 0
    f['head'].modified = 0
    for n, g in glyphs.items():
        f['glyf'][n] = g
    f.save(path)


def manual_plan():
    return mp.Plan(
        upem=1000, base_fdef=0, base_cvt=0, base_storage=0,
        stab_slot=None,
        modes={c: 'keep-append'
               for c in ('fpgm', 'prep', 'cvt', 'glyph_instr')}
        | {'gasp': 'keep'})


def direct_routes(name, glyphs, want, hash_prefix=None,
                  payload=None):
    """open_input / plan_bases / make_plan / apply_modify
    (手組み Plan) / modify_file の5入口を測る。"""
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build(base, glyphs)
        before = hashlib.sha256(Path(base).read_bytes()).hexdigest()
        codes = {}
        for label, fn in [
                ('open_input', lambda: mp.open_input(base)),
                ('plan_bases', lambda: mp.plan_bases(
                    TTFont(base, lazy=True, recalcBBoxes=False),
                    mp.ModifyConfig(), False)),
                ('make_plan', lambda: mp.make_plan(
                    TTFont(base, lazy=True, recalcBBoxes=False),
                    mp.ModifyConfig(), payload or mp.Payload())),
                ('apply_modify', lambda: mp.apply_modify(
                    TTFont(base, lazy=True, recalcBBoxes=False),
                    mp.ModifyConfig(), payload or mp.Payload(),
                    manual_plan())),
                ('modify_file', lambda: mp.modify_file(
                    base, out, mp.ModifyConfig(),
                    payload or mp.Payload()))]:
            try:
                fn()
                codes[label] = None
            except Exception as e:  # noqa: BLE001
                codes[label] = getattr(e, 'code', type(e).__name__)
        if want is None:
            ok = all(v is None for v in codes.values())
            detail = f"({codes})"
            if hash_prefix:
                got = hashlib.sha256(
                    Path(out).read_bytes()).hexdigest()
                ok = ok and got.startswith(hash_prefix)
                detail += f" hash={got[:12]}…"
            check(name, ok, detail)
        else:
            check(name,
                  all(v == want for v in codes.values())
                  and not Path(out).exists()
                  and hashlib.sha256(
                      Path(base).read_bytes()).hexdigest() == before,
                  f"({codes}, out={Path(out).exists()})")


def constructed_routes(name, mutate, want):
    """保存できない展開済み構築形を直接 TTFont で測る
    (plan_bases / make_plan / apply_modify)。"""
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build(base, {})
        codes = {}
        for label in ('plan_bases', 'make_plan', 'apply_modify'):
            font = TTFont(base, lazy=True, recalcBBoxes=False)
            mutate(font)
            try:
                if label == 'plan_bases':
                    mp.plan_bases(font, mp.ModifyConfig(), False)
                elif label == 'make_plan':
                    mp.make_plan(font, mp.ModifyConfig(),
                                 mp.Payload())
                else:
                    mp.apply_modify(font, mp.ModifyConfig(),
                                    mp.Payload(), manual_plan())
                codes[label] = None
            except Exception as e:  # noqa: BLE001
                codes[label] = getattr(e, 'code', type(e).__name__)
        check(name, all(v == want for v in codes.values()),
              f"({codes})")


def set_glyph(name, glyph):
    return lambda f: f['glyf'].__setitem__(name, glyph)


def main() -> int:
    hdr = lambda nc: struct.pack(  # noqa: E731
        '>hhhhh', nc, 100, 0, 900, 1400)

    # --- 実ファイル形: 循環・欠落・壊れた生形は全入口 TH070 ---
    direct_routes(
        '循環複合 A<->B は全直接入口 TH070・出力なし',
        {'A': composite(['B']), 'B': composite(['A'])}, 'TH070')
    direct_routes(
        '自己循環複合 B->B は全直接入口 TH070',
        {'B': composite(['B'])}, 'TH070')
    direct_routes(
        '循環複合 A->B->C->A は全直接入口 TH070',
        {'A': composite(['B']), 'B': composite(['C']),
         'C': composite(['A'])}, 'TH070')
    direct_routes(
        '範囲外 gid コンポーネントは全直接入口 TH070',
        {'B': raw_glyph(
            hdr(-1) + struct.pack('>HHbb', 0x0002, 9, 0, 0), -1)},
        'TH070')
    direct_routes(
        'endPts 減少の単純グリフは全直接入口 TH070',
        {'B': raw_glyph(
            hdr(2) + struct.pack('>HHH', 3, 1, 0)
            + bytes([1, 1])
            + struct.pack('>hhhh', 100, 400, 0, 700), 2)},
        'TH070')
    direct_routes(
        '空輪郭 (endPts 同値) は境界形として受理',
        {'B': raw_glyph(
            hdr(2) + struct.pack('>HHH', 1, 1, 0)
            + bytes([1, 1])
            + struct.pack('>hhhh', 100, 400, 0, 700), 2)},
        None)
    direct_routes(
        'scale 系フラグ複数立ての複合は全直接入口 TH070',
        {'B': raw_glyph(
            hdr(-1) + struct.pack('>HHbbhh', 0x004a, 1, 0, 0,
                                  0x4000, 0x4000), -1)},
        'TH070')
    # 要素数超過と循環・欠落が重なっても構造不正 TH070 が先。
    direct_routes(
        '要素65536の自己循環は TH063 でなく TH070 が先',
        {'B': composite(['B'] * 65536)}, 'TH070')

    # --- 実ファイル形: 正常・菱形・空・残FAIL形は受理 ---
    direct_routes(
        '正常形 空Payloadは全入口受理・バイト不変',
        {}, None, hash_prefix='c3195a2fe4364187')
    direct_routes(
        '正常形 グリフ命令Payloadは全入口受理・バイト不変',
        {}, None, hash_prefix='6552a90b2b9dfcc1',
        payload=mp.Payload(glyph_instr={1: b'\xb0\x00\x2c'},
                           max_stack=1))
    direct_routes(
        '空コンポーネント複合は全入口受理・バイト不変',
        {'C': empty_glyph(), 'B': composite(['C'] * 3)},
        None, hash_prefix='a02e07ea1146a61a')
    direct_routes(
        '菱形複合は全入口受理',
        {'B': composite(['A', 'A']), 'C': composite(['B', 'B'])},
        None)
    direct_routes(
        'アンカー点番号範囲外は TH070 (compiler88)',
        {'B': raw_glyph(
            hdr(-1) + struct.pack('>HHbb', 0, 1, 0, 99), -1)},
        'TH070')
    direct_routes(
        '予約フラグビット複合は保持として受理',
        {'B': raw_glyph(
            hdr(-1) + struct.pack('>HHbb', 0x4002, 1, 0, 0), -1)},
        None)

    with tempfile.TemporaryDirectory() as td:
        out = str(Path(td) / 'o.ttf')
        mp.modify_file(DEJAVU, out, mp.ModifyConfig(), mp.Payload())
        got = hashlib.sha256(Path(out).read_bytes()).hexdigest()
        check('DejaVuSans 空Payload出力バイト不変',
              got.startswith('652b1e806056e81e'), f"({got[:12]}…)")

    # --- 展開済み構築形: 壊れた形は TH070 ---
    def nc_value(value):
        def mutate(font):
            glyph = font['glyf']['A']
            _ = glyph.numberOfContours
            glyph.numberOfContours = value
        return mutate

    for value in ('x', 1.0, True, None):
        constructed_routes(
            f'展開済み numberOfContours={value!r} は TH070',
            nc_value(value), 'TH070')

    def del_nc(font):
        glyph = font['glyf']['A']
        _ = glyph.numberOfContours
        del glyph.__dict__['numberOfContours']

    constructed_routes('展開済み numberOfContours 欠落は TH070',
                       del_nc, 'TH070')
    constructed_routes('グリフ実体 None は TH070',
                       set_glyph('A', None), 'TH070')
    constructed_routes('グリフ実体 object() は TH070',
                       set_glyph('A', object()), 'TH070')
    constructed_routes(
        '輪郭数-1で components 欠落は TH070',
        nc_value(-1), 'TH070')
    constructed_routes(
        '単純 endPts 文字列は TH070',
        set_glyph('A', simple(ends='x')), 'TH070')
    constructed_routes(
        '単純 endPts 件数違い (nc2・ends1件) は TH070',
        set_glyph('A', simple(nc=2, ends=[3])), 'TH070')
    constructed_routes(
        '単純 endPts 減少は TH070',
        set_glyph('A', simple(nc=2, ends=[3, 1])), 'TH070')
    constructed_routes(
        '単純 coordinates 件数違いは TH070',
        set_glyph('A', simple(
            coords=GlyphCoordinates([(100, 0)] * 3))), 'TH070')
    constructed_routes(
        '単純 coordinates が list は TH070',
        set_glyph('A', simple(coords=[(100, 0)] * 4)), 'TH070')
    constructed_routes(
        '単純 coordinates NaN は TH070',
        set_glyph('A', simple(coords=GlyphCoordinates(
            [(float('nan'), 0)] * 4))), 'TH070')
    constructed_routes(
        '単純 coordinates デルタ int16 超過は TH070',
        set_glyph('A', simple(coords=GlyphCoordinates(
            [(40000, 0), (100, 700), (500, 700), (500, 0)]))),
        'TH070')
    constructed_routes(
        '単純 flags 件数違いは TH070',
        set_glyph('A', simple(flags=bytearray([1]))), 'TH070')
    constructed_routes(
        '単純 flags 値256は TH070',
        set_glyph('A', simple(flags=[256] * 4)), 'TH070')
    constructed_routes(
        'bbox 非整数は TH070',
        set_glyph('A', _with(simple(), 'xMin', 'x')), 'TH070')
    constructed_routes(
        'bbox int16 範囲外は TH070',
        set_glyph('A', _with(simple(), 'xMin', 40000)), 'TH070')
    constructed_routes(
        'program が文字列は TH070',
        set_glyph('A', _with(simple(), 'program', 'x')), 'TH070')
    constructed_routes(
        '輪郭数0に座標が付いた形は TH070',
        set_glyph('A', simple(nc=0)), 'TH070')
    constructed_routes(
        '単純に components が付いた形は TH070',
        set_glyph('A', _with(
            simple(), 'components', composite(['B']).components)),
        'TH070')

    def comp_with(mutate_comp):
        glyph = composite(['A'])
        mutate_comp(glyph.components[0])
        return set_glyph('B', glyph)

    constructed_routes(
        '複合 components=None は TH070',
        set_glyph('B', _with(composite(['A']), 'components', None)),
        'TH070')
    constructed_routes(
        '複合 components 空列は TH070',
        set_glyph('B', composite([])), 'TH070')
    constructed_routes(
        '複合 components 要素 None は TH070',
        set_glyph('B', _with(composite(['A']), 'components',
                             [None])), 'TH070')
    constructed_routes(
        'コンポーネント名が list は TH070',
        set_glyph('B', composite([['x']])), 'TH070')
    constructed_routes(
        'コンポーネント名が欠落名 ZZZ は TH070',
        set_glyph('B', composite(['ZZZ'])), 'TH070')
    constructed_routes(
        'コンポーネント名 None は TH070',
        comp_with(lambda c: setattr(c, 'glyphName', None)),
        'TH070')
    constructed_routes(
        'コンポーネント flags 非整数は TH070',
        comp_with(lambda c: setattr(c, 'flags', 'x')), 'TH070')
    constructed_routes(
        'コンポーネント flags uint16 超過は TH070',
        comp_with(lambda c: setattr(c, 'flags', 0x10002)),
        'TH070')
    constructed_routes(
        'コンポーネント x 非数は TH070',
        comp_with(lambda c: setattr(c, 'x', 'x')), 'TH070')
    constructed_routes(
        'コンポーネント x int16 超過は TH070',
        comp_with(lambda c: setattr(c, 'x', 40000)), 'TH070')
    constructed_routes(
        'コンポーネント xy とアンカー併存は TH070',
        comp_with(lambda c: (setattr(c, 'firstPt', 0),
                             setattr(c, 'secondPt', 1))),
        'TH070')
    constructed_routes(
        'コンポーネント xy もアンカーも無しは TH070',
        comp_with(lambda c: (delattr(c, 'x'), delattr(c, 'y'))),
        'TH070')
    constructed_routes(
        'scale フラグのみで transform 無しは TH070',
        set_glyph('B', composite(['A'], flags=0x000a)), 'TH070')
    constructed_routes(
        'transform 型不正は TH070',
        comp_with(lambda c: setattr(c, 'transform', 'x')),
        'TH070')
    constructed_routes(
        'transform F2DOT14 範囲外は TH070',
        comp_with(lambda c: setattr(
            c, 'transform', ((100, 0), (0, 1)))), 'TH070')
    constructed_routes(
        '展開済み循環複合は TH070',
        lambda f: (f['glyf'].__setitem__('A', composite(['B'])),
                   f['glyf'].__setitem__('B', composite(['A']))),
        'TH070')
    constructed_routes(
        '要素65536の欠落コンポーネントは TH070 が TH063 より先',
        set_glyph('B', composite(['ZZZ'] * 65536)), 'TH070')
    constructed_routes(
        '生データ切断複合は TH070',
        set_glyph('B', raw_glyph(
            hdr(-1) + b'\x00\x02\x00', -1)), 'TH070')
    constructed_routes(
        '生データと展開済み座標の併存は TH070',
        set_glyph('B', _with(
            raw_glyph(hdr(1) + struct.pack('>HH', 0, 0)
                      + bytes([1]) + struct.pack('>hh', 100, 0), 1),
            'coordinates', GlyphCoordinates([(0, 0)]))),
        'TH070')

    # --- 展開済み構築形: 正常・正規化で定まる形は受理 ---
    constructed_routes(
        'float 座標は受理 (保存時丸め)',
        set_glyph('A', simple(coords=GlyphCoordinates(
            [(100.5, 0), (100, 700), (500, 700), (500, 0)]))),
        None)
    constructed_routes(
        'tuple endPts・list flags は受理',
        set_glyph('A', simple(ends=(3,), flags=[1] * 4)), None)
    constructed_routes(
        'transform のみで scale フラグ無しは受理',
        comp_with(lambda c: setattr(
            c, 'transform', ((0.5, 0), (0, 0.5)))), None)
    constructed_routes(
        'アンカー形コンポーネントは受理',
        set_glyph('B', _anchor_composite()), None)
    constructed_routes(
        '輪郭数0・bbox 欠落は受理',
        set_glyph('A', Glyph()), None)
    constructed_routes(
        '生データと一致する輪郭数属性の併存は受理',
        set_glyph('B', raw_glyph(
            hdr(1) + struct.pack('>HH', 0, 0) + bytes([1])
            + struct.pack('>hh', 100, 0), 1)), None)

    # --- 診断優先順と計画後差し替え ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build(base, {'A': composite(['B']),
                     'B': composite(['A']),
                     'C': empty_glyph()})
        # 輪郭数0グリフ C (gid=4) への命令は通常 TH069 だが、
        # 入力自体の循環 TH070 が先に判定される。
        try:
            mp.make_plan(
                TTFont(base, lazy=True, recalcBBoxes=False),
                mp.ModifyConfig(),
                mp.Payload(glyph_instr={4: b'\xb0\x00\x2c'}))
            code = None
        except Exception as e:  # noqa: BLE001
            code = getattr(e, 'code', type(e).__name__)
        check('循環+輪郭数0命令は TH070 が TH069 より先',
              code == 'TH070', f"({code})")

    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build(base, {})
        font = mp.open_input(base)
        payload = mp.Payload(glyph_instr={1: b'\xb0\x00\x2c'},
                             max_stack=1)
        plan = mp.make_plan(font, mp.ModifyConfig(), payload)
        maxp_before = font['maxp'].maxPoints
        font['glyf']['A'] = composite(['B'])
        font['glyf']['B'] = composite(['A'])
        try:
            mp.apply_modify(font, mp.ModifyConfig(), payload, plan)
            code = None
        except Exception as e:  # noqa: BLE001
            code = getattr(e, 'code', type(e).__name__)
        h_prog = font['glyf']['H'].program.getBytecode() \
            if hasattr(font['glyf']['H'], 'program') else b''
        check('計画後差し替え循環は apply で TH070・部分変更なし',
              code == 'TH070'
              and font['maxp'].maxPoints == maxp_before
              and h_prog == b'',
              f"({code}, maxPoints={font['maxp'].maxPoints}, "
              f"Hprog={h_prog!r})")

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


def _with(glyph, attr, value):
    setattr(glyph, attr, value)
    return glyph


def _anchor_composite():
    # 先行コンポーネント A (3点) の点2へ A の点1を合わせる
    # 正常アンカー (compiler88 で範囲外は TH070)。
    glyph = composite(['A', 'A'])
    comp = glyph.components[1]
    comp.flags = 0
    del comp.x
    del comp.y
    comp.firstPt = 2
    comp.secondPt = 1
    return glyph


if __name__ == "__main__":
    raise SystemExit(main())
