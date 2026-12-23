#!/usr/bin/env python3
"""compiler88: K05 残FAIL修正 (系統B)。

compiler87 残FAILのうち、アンカー点番号の実在範囲と
予約フラグビット・scale 0 等の保持される形を中心に
実測し、安全側でない既存受理を是正する。

是正前実測: 先行点の無いアンカー・firstPt が先行
コンポーネントの平坦化点数以上 (ファントム点相当の
同値含む)・secondPt が参照先の平坦化点数以上・空
コンポーネントへのアンカーは全入口受理・出力され、
出力の getCoordinates は IndexError、ヘッダ bbox
実態修復も証明不能で破損ヘッダのままだった。
SCALED/UNSCALED 両立て (xy 形で transform あり) は
受理・保持され getCoordinates は AssertionError、
bbox 実態は証明不能だった。展開済み単純形 flags の
符号化ビット 0x3e は fontTools 展開では生じず、保存
時に座標が黙って壊れるか未捕捉 IndexError になった。

是正は modify_proto.py の _check_glyph_structure で、
アンカー点番号を平坦化点数 (DAG メモ化・65,536
頭打ち、ファントム点は含まない) と照合し、効く形の
SCALED/UNSCALED 両立てと展開済み flags 符号化
ビットを、既存コード TH070 (新規診断なし) で全直接
入口 (open_input / plan_bases / make_plan /
apply_modify / modify_file) 共通に部分変更前に止める
ことである。診断優先順は TH070 > TH063・TH069。

一方、意味が定まり実態証明を壊さない保持形は既存
受理を維持する: scale 0 (一様・x のみ・y のみ。
x スケール0は NotoSansCanadianAboriginal-Light 等
実在3件)・特異な 2x2・負スケール、予約フラグビット
(複合 0xe000 は保存時に落ちて意味が保たれ、点
0xc0 は保持され無視されて座標は壊れない)、
OVERLAP/NON_OVERLAPPING 両立て、USE_MY_METRICS
複数 (DejaVu 実在2件)、アンカーへの
ROUND_XY_TO_GRID、効かない形の SCALED/UNSCALED
両立て。システムフォント実測 (glyf 1,844件・
1,830,636グリフ・複合要素1,160,574件・単純点
52,933,281点): アンカー使用0件・予約ビット0件・
両立て0件で、誤拒否の根拠は無い。正常入力バイトは
不変 (compiler87 のハッシュで固定)。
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
# x スケール0 (transform [[0,0],[0,1]]) を含む実在フォント。
NOTO_XSCALE0 = ('/usr/share/fonts/truetype/noto/'
                'NotoSansCanadianAboriginal-Light.ttf')


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def composite(specs):
    """specs: (name, dict) の列。dict は flags/xy/anchor/
    transform を持つ。"""
    g = Glyph()
    g.numberOfContours = -1
    g.xMin, g.yMin, g.xMax, g.yMax = 100, 0, 900, 1400
    g.components = []
    for name, spec in specs:
        c = GlyphComponent()
        c.glyphName = name
        c.flags = spec.get('flags', 0x0002)
        if 'anchor' in spec:
            c.firstPt, c.secondPt = spec['anchor']
        else:
            c.x, c.y = spec.get('xy', (0, 0))
        if 'transform' in spec:
            c.transform = spec['transform']
        g.components.append(c)
    return g


def xy(name, **kw):
    return (name, kw)


def anchor(name, first, second, **kw):
    kw.setdefault('flags', 0)
    kw['anchor'] = (first, second)
    return (name, kw)


def simple(flags=None):
    g = Glyph()
    g.numberOfContours = 1
    g.xMin, g.yMin, g.xMax, g.yMax = 100, 0, 500, 700
    g.endPtsOfContours = [3]
    g.coordinates = GlyphCoordinates(
        [(100, 0), (100, 700), (500, 700), (500, 0)])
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
    # グリフ順は .notdef(8点) H(4点) A/B/C/D(3点)。
    # --- 実ファイル形: アンカー範囲外は全入口 TH070 ---
    direct_routes(
        '先行点の無いアンカーは全直接入口 TH070・出力なし',
        {'B': composite([anchor('A', 0, 0)])}, 'TH070')
    direct_routes(
        'firstPt=先行平坦化点数 (ファントム相当) は TH070',
        {'B': composite([xy('A'), anchor('A', 3, 1)])}, 'TH070')
    direct_routes(
        'firstPt=99 範囲外は TH070',
        {'B': composite([xy('A'), anchor('A', 99, 1)])}, 'TH070')
    direct_routes(
        'secondPt=参照先平坦化点数 (ファントム相当) は TH070',
        {'B': composite([xy('A'), anchor('A', 2, 3)])}, 'TH070')
    direct_routes(
        'secondPt=99 範囲外は TH070',
        {'B': composite([xy('A'), anchor('A', 2, 99)])}, 'TH070')
    direct_routes(
        '空コンポーネントへのアンカーは TH070',
        {'C': empty_glyph(),
         'B': composite([xy('A'), anchor('C', 0, 0)])}, 'TH070')
    direct_routes(
        '空コンポーネント先行で点が無いアンカーは TH070',
        {'C': empty_glyph(),
         'B': composite([xy('C'), anchor('A', 0, 0)])}, 'TH070')
    direct_routes(
        '入れ子複合 secondPt=平坦化点数6 は TH070',
        {'C': composite([xy('A'), xy('A')]),
         'B': composite([xy('A'), anchor('C', 2, 6)])}, 'TH070')
    direct_routes(
        '生アンカー secondPt 範囲外は TH070',
        {'B': raw_glyph(
            hdr(-1) + struct.pack('>HHbb', 0x0022, 2, 0, 0)
            + struct.pack('>HHbb', 0, 2, 2, 3), -1)}, 'TH070')
    direct_routes(
        '生アンカー firstPt 範囲外 (words形) は TH070',
        {'B': raw_glyph(
            hdr(-1) + struct.pack('>HHbb', 0x0022, 2, 0, 0)
            + struct.pack('>HHHH', 0x0001, 2, 3, 1), -1)}, 'TH070')
    direct_routes(
        'SCALED/UNSCALED 両立て (xy+transform) は TH070',
        {'B': composite([xy('A', flags=0x1802,
                            transform=((0.5, 0), (0, 0.5)))])},
        'TH070')
    direct_routes(
        '生 SCALED/UNSCALED 両立ては TH070',
        {'B': raw_glyph(
            hdr(-1) + struct.pack('>HHbbh', 0x180a, 2, 10, 0,
                                  0x2000), -1)}, 'TH070')

    # --- 実ファイル形: 正常アンカー・保持形は受理 ---
    direct_routes(
        '正常形 空Payloadは全入口受理・バイト不変',
        {}, None, hash_prefix='c3195a2fe4364187')
    direct_routes(
        '正常アンカー (first=2, second=1) は受理',
        {'B': composite([xy('A'), anchor('A', 2, 1)])}, None)
    direct_routes(
        '入れ子複合への正常アンカー (second=5) は受理',
        {'C': composite([xy('A'), xy('A')]),
         'B': composite([xy('A'), anchor('C', 2, 5)])}, None)
    direct_routes(
        '空コンポーネント先行の正常アンカーは受理',
        {'C': empty_glyph(),
         'B': composite([xy('C'), xy('A'), anchor('A', 0, 0)])},
        None)
    direct_routes(
        'scale 0 一様は保持として受理',
        {'B': composite([xy('A', flags=0x000a,
                            transform=((0, 0), (0, 0)))])}, None)
    direct_routes(
        'x スケール0のみは保持として受理 (実在形)',
        {'B': composite([xy('A', flags=0x0042,
                            transform=((0, 0), (0, 0.5)))])}, None)
    direct_routes(
        'y スケール0のみは保持として受理',
        {'B': composite([xy('A', flags=0x0042,
                            transform=((0.5, 0), (0, 0)))])}, None)
    direct_routes(
        '特異な 2x2 (det=0) は保持として受理',
        {'B': composite([xy('A', flags=0x0082,
                            transform=((0.5, 0.5),
                                       (0.5, 0.5)))])}, None)
    direct_routes(
        '負スケールは受理',
        {'B': composite([xy('A', flags=0x000a,
                            transform=((-1, 0), (0, -1)))])}, None)
    direct_routes(
        '複合予約フラグビット 0xe000 は受理',
        {'B': raw_glyph(
            hdr(-1) + struct.pack('>HHbb', 0xe002, 2, 0, 0), -1)},
        None)
    direct_routes(
        '点予約フラグビット 0xc0 (生) は受理',
        {'B': raw_glyph(
            hdr(1) + struct.pack('>HH', 3, 0)
            + bytes([0xc1, 1, 1, 1])
            + struct.pack('>hhhhhhhh', 100, 0, 400, 0,
                          0, 700, 0, -700), 1)}, None)
    direct_routes(
        'OVERLAP/NON_OVERLAPPING 両立ては保持として受理',
        {'B': composite([xy('A', flags=0x0412)])}, None)
    direct_routes(
        'USE_MY_METRICS 複数は受理 (実在形)',
        {'B': composite([xy('A', flags=0x0202),
                         xy('A', flags=0x0202)])}, None)
    direct_routes(
        '効かない SCALED/UNSCALED 両立て (transform無し) は受理',
        {'B': composite([xy('A', flags=0x1802)])}, None)
    direct_routes(
        '効かない SCALED/UNSCALED 両立て (アンカー形) は受理',
        {'B': composite([xy('A'),
                         anchor('A', 2, 1, flags=0x1808,
                                transform=((0.5, 0),
                                           (0, 0.5)))])}, None)
    direct_routes(
        'アンカー+ROUND_XY_TO_GRID は受理',
        {'B': composite([xy('A'),
                         anchor('A', 2, 1, flags=0x0004)])}, None)
    direct_routes(
        'アンカー+scale 0 は受理',
        {'B': composite([xy('A'),
                         anchor('A', 2, 1, flags=0x0008,
                                transform=((0, 0),
                                           (0, 0)))])}, None)

    with tempfile.TemporaryDirectory() as td:
        out = str(Path(td) / 'o.ttf')
        mp.modify_file(DEJAVU, out, mp.ModifyConfig(), mp.Payload())
        got = hashlib.sha256(Path(out).read_bytes()).hexdigest()
        check('DejaVuSans 空Payload出力バイト不変',
              got.startswith('652b1e806056e81e'), f"({got[:12]}…)")
    with tempfile.TemporaryDirectory() as td:
        out = str(Path(td) / 'o.ttf')
        try:
            mp.modify_file(NOTO_XSCALE0, out, mp.ModifyConfig(),
                           mp.Payload())
            code = None
        except Exception as e:  # noqa: BLE001
            code = getattr(e, 'code', type(e).__name__)
        check('x スケール0実在フォントは誤拒否しない',
              code is None and Path(out).exists(), f"({code})")

    # --- 展開済み構築形 ---
    constructed_routes(
        '展開済みアンカー範囲外は TH070',
        set_glyph('B', composite([xy('A'), anchor('A', 3, 1)])),
        'TH070')
    constructed_routes(
        '展開済み SCALED/UNSCALED 両立ては TH070',
        set_glyph('B', composite(
            [xy('A', flags=0x1802,
                transform=((0.5, 0), (0, 0.5)))])),
        'TH070')
    for bit in (0x02, 0x04, 0x08, 0x10, 0x20):
        constructed_routes(
            f'展開済み flags 符号化ビット {bit:#04x} は TH070',
            set_glyph('B', simple(flags=[1 | bit] * 4)), 'TH070')
    constructed_routes(
        '展開済み flags 予約ビット 0xc1 は受理',
        set_glyph('B', simple(flags=[0xc1, 1, 1, 1])), None)
    constructed_routes(
        '展開済み正常アンカーは受理',
        set_glyph('B', composite([xy('A'), anchor('A', 2, 1)])),
        None)
    constructed_routes(
        '展開済み scale 0 は受理',
        set_glyph('B', composite(
            [xy('A', flags=0x000a, transform=((0, 0), (0, 0)))])),
        None)

    # --- 診断優先順と計画後差し替え ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build(base, {'B': composite([anchor('A', 0, 0)]),
                     'C': empty_glyph()})
        # 輪郭数0グリフ C (gid=4) への命令は通常 TH069 だが、
        # 入力自体のアンカー範囲外 TH070 が先に判定される。
        try:
            mp.make_plan(
                TTFont(base, lazy=True, recalcBBoxes=False),
                mp.ModifyConfig(),
                mp.Payload(glyph_instr={4: b'\xb0\x00\x2c'}))
            code = None
        except Exception as e:  # noqa: BLE001
            code = getattr(e, 'code', type(e).__name__)
        check('アンカー範囲外+輪郭数0命令は TH070 が TH069 より先',
              code == 'TH070', f"({code})")

    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build(base, {})
        font = mp.open_input(base)
        payload = mp.Payload(glyph_instr={1: b'\xb0\x00\x2c'},
                             max_stack=1)
        plan = mp.make_plan(font, mp.ModifyConfig(), payload)
        maxp_before = font['maxp'].maxPoints
        font['glyf']['B'] = composite([anchor('A', 0, 0)])
        try:
            mp.apply_modify(font, mp.ModifyConfig(), payload, plan)
            code = None
        except Exception as e:  # noqa: BLE001
            code = getattr(e, 'code', type(e).__name__)
        h_prog = font['glyf']['H'].program.getBytecode() \
            if hasattr(font['glyf']['H'], 'program') else b''
        check('計画後差し替えアンカー範囲外は apply で TH070・'
              '部分変更なし',
              code == 'TH070'
              and font['maxp'].maxPoints == maxp_before
              and h_prog == b'',
              f"({code}, maxPoints={font['maxp'].maxPoints}, "
              f"Hprog={h_prog!r})")

    # DAG 指数展開でも平坦化点数は頭打ちで数え、アンカー
    # 判定自体は通る (実態超過 TH063 が後段で立つことで
    # TH070 でないことを確認する)。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        tri = [[(100, 0), (500, 1400), (900, 0)]]
        names = [f'G{i}' for i in range(24)]
        fullfont.make(base,
                      [(n, 0x41 + i, tri)
                       for i, n in enumerate(names)],
                      [1000] * len(names))
        f = TTFont(base, recalcBBoxes=False, recalcTimestamp=False)
        for i in range(1, 23):
            f['glyf'][names[i]] = composite(
                [xy(names[i - 1]), xy(names[i - 1])])
        f['glyf'][names[23]] = composite(
            [xy(names[22]), anchor(names[22], 65535, 0)])
        f.save(base)
        try:
            mp.make_plan(TTFont(base, lazy=True,
                                recalcBBoxes=False),
                         mp.ModifyConfig(), mp.Payload())
            code = None
        except Exception as e:  # noqa: BLE001
            code = getattr(e, 'code', type(e).__name__)
        check('DAG指数展開のアンカーは頭打ち計上で TH070 に'
              'ならず TH063',
              code == 'TH063', f"({code})")

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
