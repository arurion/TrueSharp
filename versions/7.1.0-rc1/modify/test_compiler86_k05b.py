#!/usr/bin/env python3
"""compiler86: K05 残FAIL修正 (系統B)。

compiler85 で Standalone と Modify 生成系入口
(generate_payload / program_from_source) は、輪郭・点数系
maxp 6欄 (maxPoints / maxContours / maxCompositePoints /
maxCompositeContours / maxComponentElements /
maxComponentDepth) の実態が 65,535 を超える形を既存コード
TH063 で止めるようになったが、直接 Payload 経路
(open_input / plan_bases / make_plan / apply_modify /
modify_file) は判定を通らず、展開後90,000点・65,536点
単純グリフ等が適用段の実態修復 (compiler56) の 65,535
頭打ち maxp で受理・出力されていた (compiler85 残FAIL)。

是正は modify_proto.py 側で、実態修復・生成系判定と同一
定義の飽和計数 (65,536 で飽和、メモ化 DAG 平坦化) を
_check_outline_maxp_overflow として全直接入口で判定し、
65,535 超過を既存コード TH063 (新規診断なし) とすること
である。ちょうど 65,535 は受理し、正常入力バイトは不変
(決定的入力のハッシュで固定。是正前相当として判定を
無効化した出力とも一致を実測済み)。構造不正 TH070 が
TH063 より先、TH063 が Payload 側 TH069・競合 TH073 より
先に判定される。計画後にグリフを差し替えた形も
apply_modify 冒頭で部分変更前に止める。

残FAIL: 循環・欠落コンポーネント・切断形・var 複合
(輪郭数-2以下) の平坦化は証明できないため数えない
(直接のコンポーネント個数だけは数え、65,536要素は
循環・欠落でも TH063)。深さ65,535超はグリフ数上限の
内側では到達できず、計数ロジック単体 (stub) でのみ
実測する。形の壊れた展開済みグリフ (非整数の輪郭数・
名前の読めないコンポーネント等) は推測せず数えず、
apply_modify 後段の既存未捕捉例外は本弾の範囲外である。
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


def many_contours(nc: int):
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
    # 決定的な入力にするため head の時刻を固定する。
    f = TTFont(path, recalcBBoxes=False, recalcTimestamp=False)
    f['head'].created = 0
    f['head'].modified = 0
    for n, g in glyphs.items():
        f['glyf'][n] = g
    if zero_decl:
        for k in mp._OUTLINE_MAXP_FIELDS:
            setattr(f['maxp'], k, 0)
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
    (手組み Plan) / modify_file の5入口を測る。
    want=None は全入口受理、want='TH063' は全入口 TH063 で
    modify_file が出力を作らないことも見る。"""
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


def constructed_routes(name, mutate, want,
                       routes=('plan_bases', 'make_plan',
                               'apply_modify')):
    """保存できない展開済み構築形を直接 TTFont で測る。"""
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build(base, {})
        codes = {}
        for label in routes:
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


class StubGlyph:
    pass


class StubGlyf:
    def __init__(self, glyphs):
        self.glyphs = glyphs


class StubFont(dict):
    def __init__(self, order, glyphs):
        super().__init__(glyf=StubGlyf(glyphs))
        self._order = order

    def getGlyphOrder(self):
        return self._order


def stub_check(name, order, glyphs, want_field):
    try:
        mp._check_outline_maxp_overflow(StubFont(order, glyphs))
        code, msg = None, ''
    except Exception as e:  # noqa: BLE001
        code = getattr(e, 'code', type(e).__name__)
        msg = str(e)
    if want_field is None:
        check(name, code is None, f"({code})")
    else:
        check(name, code == 'TH063' and want_field in msg,
              f"({code}, {msg})")


def stub_composite(*names):
    g = StubGlyph()
    g.numberOfContours = -1
    g.components = []
    for n in names:
        c = StubGlyph()
        c.glyphName = n
        g.components.append(c)
    return g


def stub_raw(raw):
    g = StubGlyph()
    g.data = raw
    return g


def main() -> int:
    # --- 実ファイル形: 超過は全直接入口 TH063 ---
    direct_routes(
        '展開後90000点 (30000x3) は全直接入口 TH063',
        {'A': simple_pts(30000), 'B': composite(['A'] * 3)},
        'TH063')
    direct_routes(
        '展開後65538点 (21846x3) は全直接入口 TH063',
        {'A': simple_pts(21846), 'B': composite(['A'] * 3)},
        'TH063')
    direct_routes(
        '入れ子複合 展開後120000点は全直接入口 TH063',
        {'A': simple_pts(30000), 'C': composite(['A'] * 2),
         'D': composite(['C'] * 2)},
        'TH063')
    direct_routes(
        '単純65536点は全直接入口 TH063',
        {'A': simple_pts(65536)}, 'TH063')
    direct_routes(
        '展開後90000輪郭は全直接入口 TH063',
        {'A': many_contours(30000), 'B': composite(['A'] * 3)},
        'TH063')
    direct_routes(
        '展開後65538輪郭 (21846x3) は全直接入口 TH063',
        {'A': many_contours(21846), 'B': composite(['A'] * 3)},
        'TH063')
    direct_routes(
        '要素65536 (空コンポーネント) は全直接入口 TH063',
        {'C': empty_glyph(), 'B': composite(['C'] * 65536)},
        'TH063')
    direct_routes(
        '要素65536 (自己循環) は TH070 が TH063 より先 (compiler87)',
        {'B': composite(['B'] * 65536)}, 'TH070')

    # --- 実ファイル形: 境界ちょうど・空・循環・正常は受理 ---
    direct_routes(
        '展開後65535点 (21845x3) は全入口受理・バイト不変',
        {'A': simple_pts(21845), 'B': composite(['A'] * 3)},
        None, hash_prefix='49c3998c2a7299da')
    direct_routes(
        '単純65535点は全入口受理・バイト不変',
        {'A': simple_pts(65535)}, None,
        hash_prefix='d87fd1b06b469bcd')
    direct_routes(
        '要素65535 (空コンポーネント) は全入口受理・バイト不変',
        {'C': empty_glyph(), 'B': composite(['C'] * 65535)},
        None, hash_prefix='1954bb87f5f5732b')
    direct_routes(
        '展開後65535輪郭は全入口受理・バイト不変',
        {'A': many_contours(21845), 'B': composite(['A'] * 3)},
        None, hash_prefix='6e669f8a6fbb0d0c')
    direct_routes(
        '空コンポーネント複合は全入口受理・バイト不変',
        {'C': empty_glyph(), 'B': composite(['C'] * 3)},
        None, hash_prefix='a02e07ea1146a61a')
    direct_routes(
        '循環複合は全入口 TH070 (compiler87)',
        {'A': composite(['B']), 'B': composite(['A'])},
        'TH070')
    direct_routes(
        '正常形 空Payloadは全入口受理・バイト不変',
        {}, None, hash_prefix='c3195a2fe4364187')
    direct_routes(
        '正常形 グリフ命令Payloadは全入口受理・バイト不変',
        {}, None, hash_prefix='6552a90b2b9dfcc1',
        payload=mp.Payload(glyph_instr={1: b'\xb0\x00\x2c'},
                           max_stack=1))

    # 境界ちょうどは宣言0から実態65535へ正確に修復される
    # (直接 Payload でも頭打ちではなく正確な計上)。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build(base, {'A': simple_pts(21845),
                     'B': composite(['A'] * 3)}, zero_decl=True)
        mp.modify_file(base, out, mp.ModifyConfig(), mp.Payload())
        m = TTFont(out)['maxp']
        check('展開後65535点 宣言0->maxCompositePoints 65535へ修復',
              m.maxCompositePoints == 65535
              and m.maxPoints == 21845,
              f"({m.maxPoints}, {m.maxCompositePoints})")

    # 実フォント正常入力はバイト不変 (是正前実測と一致)。
    with tempfile.TemporaryDirectory() as td:
        out = str(Path(td) / 'o.ttf')
        mp.modify_file(DEJAVU, out, mp.ModifyConfig(), mp.Payload())
        got = hashlib.sha256(Path(out).read_bytes()).hexdigest()
        check('DejaVuSans 空Payload出力バイト不変',
              got.startswith('652b1e806056e81e'), f"({got[:12]}…)")

    # --- 展開済み構築形 (保存できない形も直接 TTFont で止める) ---
    def set_glyph(name, glyph):
        return lambda f: f['glyf'].__setitem__(name, glyph)

    constructed_routes(
        '展開済み単純65536輪郭は TH063',
        set_glyph('A', many_contours(65536)), 'TH063')
    constructed_routes(
        '展開済み単純65535輪郭は受理',
        set_glyph('A', many_contours(65535)), None)

    def coords_glyph(n):
        # compiler87: endPts と座標件数が食い違う形は構造不正
        # TH070 のため、境界形は endPts を座標件数へ合わせる。
        g = simple_pts(4)
        g.endPtsOfContours = [n - 1]
        g.coordinates = GlyphCoordinates([(100, 0)] * n)
        g.flags = bytearray([1] * n)
        return g

    constructed_routes(
        '展開済み座標65536点は TH063',
        set_glyph('A', coords_glyph(65536)), 'TH063')
    constructed_routes(
        '展開済み座標65535点は受理',
        set_glyph('A', coords_glyph(65535)), None)
    constructed_routes(
        '展開済み欠落コンポーネント65536要素は TH070 (compiler87)',
        set_glyph('B', composite(['ZZZ'] * 65536)), 'TH070')
    constructed_routes(
        '展開済み欠落コンポーネント3要素は TH070 (compiler87)',
        set_glyph('B', composite(['ZZZ'] * 3)), 'TH070')
    constructed_routes(
        '展開済み名前が読めないコンポーネント65536要素は TH070 (compiler87)',
        set_glyph('B', composite([['x']] * 65536)), 'TH070')
    # 名前が読めない小要素・非整数輪郭数は compiler87 で
    # 構造不正 TH070 として全入口で止める。
    constructed_routes(
        '展開済み名前が読めないコンポーネント3要素は TH070 (compiler87)',
        set_glyph('B', composite([['x']] * 3)), 'TH070')

    def bad_contours(font):
        g = Glyph()
        g.numberOfContours = 'x'
        font['glyf']['A'] = g

    constructed_routes(
        '展開済み非整数 numberOfContours は TH070 (compiler87)',
        bad_contours, 'TH070')

    # --- 診断優先順: TH070 > TH063 > TH069 / TH073 ---
    def overflow_upem(font):
        font['glyf']['A'] = coords_glyph(65536)
        font['head'].unitsPerEm = 0

    constructed_routes(
        '超過+unitsPerEm不正は TH070 が先',
        overflow_upem, 'TH070')

    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build(base, {'A': simple_pts(65536), 'C': empty_glyph()})
        # 輪郭数0グリフ C (gid=4) への命令は通常 TH069 だが、
        # 入力自体の TH063 が先に判定される。
        try:
            mp.make_plan(
                TTFont(base, lazy=True, recalcBBoxes=False),
                mp.ModifyConfig(),
                mp.Payload(glyph_instr={4: b'\xb0\x00\x2c'}))
            code = None
        except Exception as e:  # noqa: BLE001
            code = getattr(e, 'code', type(e).__name__)
        check('超過+輪郭数0命令は TH063 が TH069 より先',
              code == 'TH063', f"({code})")
        # glyph_instr=keep の競合 TH073 よりも TH063 が先。
        plan = manual_plan()
        plan.modes['glyph_instr'] = 'keep'
        try:
            mp.apply_modify(
                TTFont(base, lazy=True, recalcBBoxes=False),
                mp.ModifyConfig(),
                mp.Payload(glyph_instr={1: b'\xb0\x00\x2c'}), plan)
            code = None
        except Exception as e:  # noqa: BLE001
            code = getattr(e, 'code', type(e).__name__)
        check('超過+keep競合は TH063 が TH073 より先',
              code == 'TH063', f"({code})")

    # --- 計画後の差し替えも apply 冒頭で部分変更前に止める ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build(base, {})
        font = mp.open_input(base)
        payload = mp.Payload(glyph_instr={1: b'\xb0\x00\x2c'},
                             max_stack=1)
        plan = mp.make_plan(font, mp.ModifyConfig(), payload)
        maxp_before = font['maxp'].maxPoints
        font['glyf']['A'] = simple_pts(65536)
        try:
            mp.apply_modify(font, mp.ModifyConfig(), payload, plan)
            code = None
        except Exception as e:  # noqa: BLE001
            code = getattr(e, 'code', type(e).__name__)
        h_prog = font['glyf']['H'].program.getBytecode() \
            if hasattr(font['glyf']['H'], 'program') else b''
        check('計画後差し替え超過は apply で TH063・部分変更なし',
              code == 'TH063'
              and font['maxp'].maxPoints == maxp_before
              and h_prog == b'',
              f"({code}, maxPoints={font['maxp'].maxPoints}, "
              f"Hprog={h_prog!r})")

    # --- 計数ロジック単体 (stub): 6欄の欄名・深さ・菱形・証明不能 ---
    raw_simple = lambda end: stub_raw(  # noqa: E731
        struct.pack('>hhhhh', 1, 0, 0, 0, 0)
        + struct.pack('>H', end))
    stub_check('stub 単純65536点は maxPoints TH063',
               ['S'], {'S': raw_simple(65535)}, 'maxPoints')
    stub_check('stub 単純65535点は受理',
               ['S'], {'S': raw_simple(65534)}, None)
    stub_check('stub var複合 (輪郭数-2) は数えず受理 (残FAIL)',
               ['S'],
               {'S': stub_raw(struct.pack('>hhhhh', -2, 0, 0, 0, 0))},
               None)
    stub_check('stub 切断複合は数えず受理 (残FAIL)',
               ['S'],
               {'S': stub_raw(struct.pack('>hhhhh', -1, 0, 0, 0, 0)
                              + b'\x00\x02')},
               None)

    # 深さ: グリフ数上限の内側では到達できないため stub で測る。
    for depth, want in ((65535, None), (65536, 'maxComponentDepth')):
        order = [f'c{i}' for i in range(depth)] + ['S']
        glyphs = {f'c{i}': stub_composite(
            f'c{i + 1}' if i + 1 < depth else 'S')
            for i in range(depth)}
        glyphs['S'] = raw_simple(0)
        stub_check(f'stub 深さ{depth}は'
                   + ('受理' if want is None else ' TH063'),
                   order, glyphs, want)

    # 菱形複合: メモ化計数で指数展開せず、2^16点で TH063。
    for d, want in ((15, None), (16, 'maxCompositePoints')):
        order = [f'd{i}' for i in range(d)] + ['S']
        glyphs = {f'd{i}': stub_composite(
            f'd{i + 1}' if i + 1 < d else 'S',
            f'd{i + 1}' if i + 1 < d else 'S')
            for i in range(d)}
        glyphs['S'] = raw_simple(0)
        stub_check(f'stub 菱形{d}段 (展開後{2 ** d}点) は'
                   + ('受理' if want is None else ' TH063'),
                   order, glyphs, want)

    stub_check('stub 要素65536は maxComponentElements TH063',
               ['B', 'S'],
               {'B': stub_composite(*(['S'] * 65536)),
                'S': stub_raw(b'')},
               'maxComponentElements')
    many_raw = stub_raw(
        struct.pack('>hhhhh', 30000, 0, 0, 0, 0)
        + struct.pack('>30000H', *([0] * 30000)))
    stub_check('stub 展開後90000輪郭は maxCompositeContours TH063',
               ['B', 'A'],
               {'B': stub_composite('A', 'A', 'A'), 'A': many_raw},
               'maxCompositeContours')
    contours_stub = StubGlyph()
    contours_stub.numberOfContours = 65536
    contours_stub.endPtsOfContours = [0]
    contours_stub.coordinates = [(100, 0)]
    stub_check('stub 展開済み65536輪郭は maxContours TH063',
               ['S'], {'S': contours_stub}, 'maxContours')

    # 飽和実態と修復用頭打ちの区別。
    order = ['d0', 'S']
    glyphs = {'d0': stub_composite('S', 'S'), 'S': raw_simple(0)}
    actual, overflow = mp._outline_maxp_actual(
        StubFont(order, glyphs))
    check('実態計数 小複合は (1,1,2,2,2,1)・超過なし',
          actual == (1, 1, 2, 2, 2, 1) and overflow is None,
          f"({actual}, {overflow})")

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
