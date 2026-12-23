#!/usr/bin/env python3
"""compiler84 系統A: 残FAIL縮小。

候補の実体化済み post の numGlyphs 欄不整合は安全側で
ない受理として閉じられないことを実測した。形式2.0 の
大きい側 (post numGlyphs=4・99、追加索引・追加名付き
含む) は実体化で欄・余分索引・追加名の情報自体が失われ
post.glyphOrder・extraNames・mapping が正常形と一致し、
形式4.0 の長さ違い (索引2件・4件・0件) も実体化後は
glyphNNNNN 名の正常な無名グリフと区別できない。
形式2.0 の小さい側 (1・2) は既存 TH070、0 は実体化
自体が fontTools の未捕捉 ValueError で入口へ到達
しない。キャッシュ済み glyphOrder と残存
post.glyphOrder の件数違いは compiler78 が保存で
使われず出力不変として既存受理と明示した形である。
このため同じ modify_proto 系残FAILから輪郭数-2以下を
選んだ。Unicode cmap を持たない形は modify_file の
保持が正当であり、source 経路の未捕捉例外は入口別の
名前解決の扱いであって modify_proto の全入口停止では
正当な保持まで壊すため選ばなかった。

実測 (是正前): 生 glyf の H ヘッダ輪郭数を -2・-3・
-4・-32768 にしたファイルは open_input を素通りし
modify_file・直接 make_plan・program_from_source が
未捕捉 IndexError/struct.error となった。正規の
var複合 (輪郭数-2、軸数0の部品2件で区間ちょうど) も
modify_file は保持したが modify_source は未捕捉
NotImplementedError であった。直接 TTFont で展開済み
グリフ・未展開 data・属性だけの輪郭数-2・-3 は
make_plan・plan_bases・generate_payload を素通りし、
保存時に未捕捉 AttributeError か輪郭数-3 のままの
不正出力、区間が縮む黙った正規化となった。

是正は、輪郭数-2以下 (-2 var複合は可変フォントの
構造で fvar・バリエーションテーブルと同様に対象外、
-3以下は未定義) を既存コード TH070 (新規診断なし) で
全入口 (open_input・make_plan・apply_modify・
plan_bases・generate_payload・program_from_source)
共通に部分変更前に止めることである。判定は生 glyf
区間ヘッダと、実体化済み glyf でグリフ順が証明できる
範囲のグリフ実体 (numberOfContours 属性・未展開 data
先頭) である。空グリフ・輪郭数0・単純・複合 (-1)・
lazy 正常入力は既存受理のまま、正常入力バイトは
不変である (余分な glyf 辞書項目は当時既存受理
だったが compiler93 で TH070 となり、下の期待も
追随した)。旧期待追随は test_compiler82_k05a の stub
var複合受理1件のみで、期待緩和ではない。

残FAIL: 実体化済み post での numGlyphs 欄不整合
(正常形と区別できない形。compiler89 で reader 残存形は
直接 Payload 経路でも TH070 となり、旧境界期待4件を
計上強化方向へ追随した。reader が無い構築形は残FAIL)、
Unicode cmap を持たない
形、グリフ順が証明できない実体化済み形の輪郭数、
パディング配分の範囲内で境界をずらした形、区間が
偶然有効な別グリフとして読める形、必須テーブル内容
の構造不正全般の残り、後方ジャンプ越し保持状態、
上界証明不能な動的添字/点番号、非単点 FDEF ID、
CVT 規範の本文明記、注釈なし素通り (意図的維持)、
UNINTEGRATED 3件。失敗は FAIL 明示・非0終了。
"""
from __future__ import annotations

import hashlib
import struct
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import fullfont  # noqa: E402
import generate as gen  # noqa: E402
import modify_proto as mp  # noqa: E402
import source as srcmod  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
MALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
          'Baseline.AlignToGrid();')
GLYPH_SRC = f'glyph("A") {{ {MALIGN} }}'
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
DEJAVU_MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
NOTO_BI = '/usr/share/fonts/truetype/noto/NotoSans-BoldItalic.ttf'
LIBERATION_SERIF = ('/usr/share/fonts/truetype/liberation/'
                    'LiberationSerif-Regular.ttf')
SAZANAMI = (Path(__file__).resolve().parents[4]
            / 'projects/github-review/OpenSyobonAction'
            / 'res/sazanami-gothic.ttf')
RECT = [[(100, 0), (100, 1400), (900, 1400), (900, 0)]]
LOCA = [0, 40, 66, 92]


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def build_base(path, glyphs=None):
    if glyphs is None:
        glyphs = [('H', 0x48, RECT), ('A', 0x41, RECT)]
    fullfont.make(path, glyphs, [1000, 1000], lsbs=[100, 100])


def expect_th070(label, fn, *needles):
    try:
        fn()
        check(label, False, '(受理された)')
    except mp.ModifyError as e:
        check(label, e.code == mp.TH070
              and all(n in e.message for n in needles),
              f"({e.code}: {e.message})")
    except Exception as e:  # 未捕捉例外は FAIL として明示
        check(label, False, f'(未捕捉 {type(e).__name__}: {e})')


def rebuild_sfnt(data: bytes, replace) -> bytes:
    """テーブル差し替えで sfnt を組み直す (チェックサム整合)。"""
    num_tables = struct.unpack('>H', data[4:6])[0]
    order, tables = [], {}
    for i in range(num_tables):
        entry = 12 + 16 * i
        tag = data[entry:entry + 4].decode('latin-1')
        _cs, offset, length = struct.unpack(
            '>III', data[entry + 4:entry + 16])
        order.append(tag)
        tables[tag] = bytearray(data[offset:offset + length])
    for tag, fn in replace.items():
        tables[tag] = bytearray(fn(bytes(tables[tag])))
    out = bytearray(data[:12]) + bytearray(16 * num_tables)
    offsets = {}
    for tag in order:
        while len(out) % 4:
            out += b'\0'
        offsets[tag] = len(out)
        out += tables[tag]
    for i, tag in enumerate(order):
        entry = 12 + 16 * i
        out[entry:entry + 4] = tag.encode('latin-1')
        checksum = mp._table_checksum(
            bytes(out), tag, offsets[tag], len(tables[tag]))
        struct.pack_into('>III', out, entry + 4, checksum,
                         offsets[tag], len(tables[tag]))
    return bytes(out)


def patched_font(td, replace):
    base = str(Path(td) / 'base.ttf')
    build_base(base)
    path = str(Path(td) / 'in.ttf')
    Path(path).write_bytes(
        rebuild_sfnt(Path(base).read_bytes(), replace))
    return path


def constructed(td):
    """reader の無い構築形 (全テーブル実体化済み)。"""
    base = str(Path(td) / 'base.ttf')
    build_base(base)
    font = TTFont(base, recalcBBoxes=False)
    _order = font.getGlyphOrder()
    for tag in list(font.keys()):
        _table = font[tag]
    font.reader = None
    return font


def full_roundtrip(td, font):
    cfg, payload = mp.ModifyConfig(), mp.Payload()
    plan = mp.make_plan(font, cfg, payload)
    mp.apply_modify(font, cfg, payload, plan)
    out = str(Path(td) / 'o.ttf')
    font.save(out)
    return TTFont(out, recalcBBoxes=False)


def contours(font):
    return [(name, font['glyf'][name].numberOfContours)
            for name in font.getGlyphOrder()]


def main() -> int:
    # --- 候補境界: 実体化済み post numGlyphs 欄不整合 ---
    # 大きい側は実体化済み属性では正常形と区別できないが、
    # compiler89 で reader 残存形は生 post 判定で止まる。
    for label, post_num, indices, extra in (
            ('4', 4, [0, 43, 36, 37], b''),
            ('99', 99, [0, 43, 36] + [37] * 96, b''),
            ('4+追加名', 4, [0, 43, 36, 258], b'\x01X')):
        with tempfile.TemporaryDirectory() as td:
            path = patched_font(td, {'post': lambda raw:
                raw[:32] + struct.pack('>H', post_num)
                + b''.join(struct.pack('>H', i) for i in indices)
                + extra})
            font = TTFont(path, recalcBBoxes=False)
            post = font['post']
            materialized = (list(post.glyphOrder),
                            list(post.extraNames),
                            dict(post.mapping))
            # compiler89: reader 残存形は生 post で区別できる
            # ため直接入口も TH070 (旧境界期待の計上強化追随。
            # 実体化済み属性だけでは正常形と一致する点は不変)。
            try:
                mp.make_plan(font, mp.ModifyConfig(),
                             mp.Payload())
                rejected = False
            except mp.ModifyError as e:
                rejected = e.code == mp.TH070 \
                    and 'post.numGlyphs=' in e.message
            check(f'候補 post numGlyphs={label} 実体化後 '
                  '-> reader残存形は TH070 (compiler89)',
                  materialized == (['.notdef', 'H', 'A'], [], {})
                  and rejected)
    # 小さい側の形式2.0 は既存 TH070。
    with tempfile.TemporaryDirectory() as td:
        path = patched_font(td, {'post': lambda raw:
            raw[:32] + struct.pack('>HHH', 2, 0, 43)})
        font = TTFont(path, recalcBBoxes=False)
        _post = font['post']
        expect_th070('候補 post numGlyphs=2 実体化後 '
                     '-> 既存 TH070',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'post.mapping')
    # 形式4.0 の長さ違いも実体化済み属性では無名グリフと
    # 区別不能だが、reader 残存形は compiler89 で止まる。
    with tempfile.TemporaryDirectory() as td:
        path = patched_font(td, {'post': lambda raw:
            struct.pack('>I', 0x00040000) + raw[4:32]
            + struct.pack('>HH', 0xFFFF, 0x48)})
        font = TTFont(path, recalcBBoxes=False)
        _post = font['post']
        order = font.getGlyphOrder()
        # compiler89: reader 残存形は生 post 長で区別できる
        # ため直接入口も TH070 (旧境界期待の計上強化追随)。
        try:
            mp.make_plan(font, mp.ModifyConfig(), mp.Payload())
            rejected = False
        except mp.ModifyError as e:
            rejected = e.code == mp.TH070 \
                and '形式4.0' in e.message
        check('候補 post形式4.0 索引2件 実体化後 '
              '-> reader残存形は TH070 (compiler89)',
              order == ['glyph00000', 'H', 'glyph00002']
              and rejected)

    # --- 生 glyf 輪郭数-2以下 ---
    for nc in (-2, -3, -4, -32768):
        with tempfile.TemporaryDirectory() as td:
            def repl(raw, nc=nc):
                raw = bytearray(raw)
                struct.pack_into('>h', raw, 40, nc)
                return bytes(raw)
            path = patched_font(td, {'glyf': repl})
            expect_th070(f'生 輪郭数{nc} -> open_input TH070',
                         lambda path=path: mp.open_input(path),
                         'gid=1', f'輪郭数 {nc}', '-2以下')
            out = str(Path(td) / 'out.ttf')
            expect_th070(f'生 輪郭数{nc} -> modify_file TH070',
                         lambda path=path, out=out:
                         mp.modify_file(path, out,
                                        mp.ModifyConfig(),
                                        mp.Payload()),
                         '-2以下')
            check(f'生 輪郭数{nc} modify_file 出力なし',
                  not Path(out).exists())
    # 正規の var複合 (軸数0の部品2件、区間ちょうど) も
    # 対象外として全入口 TH070。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        glyf = mp.table_bytes(base, 'glyf')
        new_glyf = (glyf[:40]
                    + struct.pack('>hhhhh', -2, 100, 0, 900, 1400)
                    + struct.pack('>HBH', 0, 0, 2) * 2
                    + glyf[66:])
        path = patched_font(td, {
            'glyf': lambda raw: new_glyf,
            'loca': lambda raw: struct.pack('>HHHH', 0, 20, 30, 43)})
        out = str(Path(td) / 'out.ttf')
        expect_th070('正規 var複合 -> open_input TH070',
                     lambda: mp.open_input(path), '輪郭数 -2')
        expect_th070('正規 var複合 -> modify_file TH070',
                     lambda: mp.modify_file(
                         path, out, mp.ModifyConfig(), mp.Payload()),
                     '輪郭数 -2')
        expect_th070('正規 var複合 -> modify_source TH070',
                     lambda: srcmod.modify_source(
                         path, out, mp.ModifyConfig(), GLYPH_SRC),
                     '輪郭数 -2')

    # --- 直接 TTFont (reader 残存・構築形) ---
    for label, mutate in (
            ('展開済み', lambda g, f: (
                g.expand(f['glyf']),
                setattr(g, 'numberOfContours', -2))),
            ('未展開data', lambda g, f: setattr(
                g, 'data',
                struct.pack('>h', -3) + g.data[2:])),
            ('属性のみ', lambda g, f: setattr(
                g, 'numberOfContours', -3))):
        with tempfile.TemporaryDirectory() as td:
            base = str(Path(td) / 'base.ttf')
            build_base(base)
            font = TTFont(base, recalcBBoxes=False)
            _order = font.getGlyphOrder()
            mutate(font['glyf'].glyphs['H'], font)
            expect_th070(f'直接 {label} 輪郭数-2以下 '
                         '-> make_plan TH070',
                         lambda font=font: mp.make_plan(
                             font, mp.ModifyConfig(), mp.Payload()),
                         "グリフ 'H'", '-2以下')
    with tempfile.TemporaryDirectory() as td:
        font = constructed(td)
        glyph = font['glyf'].glyphs['H']
        glyph.expand(font['glyf'])
        glyph.numberOfContours = -2
        expect_th070('構築形 輪郭数-2 -> plan_bases TH070',
                     lambda: mp.plan_bases(
                         font, mp.ModifyConfig(), False),
                     '-2以下')
        expect_th070('構築形 輪郭数-2 '
                     '-> generate_payload TH070',
                     lambda: gen.generate_payload(
                         font, mp.ModifyConfig(), gen.Program()),
                     '-2以下')
        expect_th070('構築形 輪郭数-2 '
                     '-> program_from_source TH070',
                     lambda: srcmod.program_from_source(
                         font, GLYPH_SRC),
                     '-2以下')
    # make_plan 後破壊・make_plan 迂回でも部分変更前に止める。
    with tempfile.TemporaryDirectory() as td:
        font = constructed(td)
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(font, cfg, payload)
        glyph = font['glyf'].glyphs['H']
        glyph.expand(font['glyf'])
        glyph.numberOfContours = -3
        before = set(font.keys())
        expect_th070('make_plan後 輪郭数-3 '
                     '-> apply_modify TH070',
                     lambda: mp.apply_modify(
                         font, cfg, payload, plan),
                     '-2以下')
        check('make_plan後破壊でテーブル集合不変',
              set(font.keys()) == before)
    with tempfile.TemporaryDirectory() as td:
        good = constructed(td)
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(good, cfg, payload)
        font = constructed(td)
        font['glyf'].glyphs['A'].numberOfContours = -2
        before = set(font.keys())
        expect_th070('make_plan迂回 輪郭数-2 '
                     '-> apply_modify TH070',
                     lambda: mp.apply_modify(
                         font, cfg, payload, plan),
                     '-2以下')
        check('make_plan迂回でテーブル集合不変',
              set(font.keys()) == before)

    # --- stub 単体 ---
    def stub_font(glyf_table, locations):
        return {
            'head': SimpleNamespace(indexToLocFormat=1),
            'maxp': SimpleNamespace(numGlyphs=3),
            'loca': SimpleNamespace(locations=list(locations)),
            'glyf': glyf_table,
        }

    header = lambda nc: struct.pack('>hhhhh', nc, 0, 0, 100, 100)
    for nc in (-2, -3):
        expect_th070(f'stub 生 輪郭数{nc} -> TH070',
                     lambda nc=nc: mp._check_num_glyphs(stub_font(
                         SimpleNamespace(
                             data=header(nc) + b'\x01' * 20),
                         [0, 30, 30, 30])),
                     f'輪郭数 {nc}', '-2以下')
    expect_th070('stub 実体 輪郭数-2 -> TH070',
                 lambda: mp._check_num_glyphs(stub_font(
                     SimpleNamespace(
                         glyphOrder=['.notdef', 'H', 'A'],
                         glyphs={
                             '.notdef': SimpleNamespace(
                                 numberOfContours=2),
                             'H': SimpleNamespace(
                                 numberOfContours=-2),
                             'A': SimpleNamespace(
                                 numberOfContours=1)}),
                     LOCA)),
                 "グリフ 'H'", '-2以下')
    check('stub 順未導出 輪郭数-2 -> 受理 (残FAIL境界)',
          mp._check_num_glyphs(stub_font(
              SimpleNamespace(glyphs={
                  '.notdef': SimpleNamespace(
                      numberOfContours=2),
                  'H': SimpleNamespace(numberOfContours=-2),
                  'A': SimpleNamespace(numberOfContours=1)}),
              [0, 0, 0, 0])) is None)

    # --- 既存受理は従来どおり ---
    with tempfile.TemporaryDirectory() as td:
        got = full_roundtrip(td, constructed(td))
        check('構築形 正常 -> 受理・保持',
              list(got['loca'].locations) == LOCA
              and contours(got) == [('.notdef', 2), ('H', 1),
                                    ('A', 1)])
    with tempfile.TemporaryDirectory() as td:
        # 複合 (-1) は対象外ではない。
        from fontTools.ttLib.tables._g_l_y_f import (
            Glyph, GlyphComponent)
        font = constructed(td)
        comp = Glyph()
        comp.numberOfContours = -1
        comp.xMin, comp.yMin = 100, 0
        comp.xMax, comp.yMax = 900, 1400
        component = GlyphComponent()
        component.glyphName = 'H'
        component.x, component.y = 0, 0
        component.flags = 0x0004 | 0x0002
        comp.components = [component]
        font['glyf'].glyphs['A'] = comp
        font['loca'].locations = [0, 40, 66, 82]
        got = full_roundtrip(td, font)
        check('構築形 複合 (-1) -> 受理・保持',
              contours(got) == [('.notdef', 2), ('H', 1),
                                ('A', -1)])
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base, [('H', 0x48, RECT), ('A', 0x41, [])])
        font = TTFont(base, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        for tag in list(font.keys()):
            _table = font[tag]
        font.reader = None
        got = full_roundtrip(td, font)
        check('構築形 輪郭数0 -> 受理・保持',
              contours(got)[2] == ('A', 0))
    with tempfile.TemporaryDirectory() as td:
        font = constructed(td)
        extra = SimpleNamespace(numberOfContours=-2)
        font['glyf'].glyphs['extra'] = extra
        expect_th070('余分な glyf 辞書項目 (輪郭数-2) '
                     '-> TH070 (compiler93)',
                     lambda: full_roundtrip(td, font),
                     'glyf.glyphs', "'extra'")
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, lazy=True, recalcBBoxes=False)
        mp._check_num_glyphs(font)
        check('lazy 検査で head・maxp・loca・glyf・post・hmtx '
              '実体化なし',
              all(font.tables.get(tag) is None
                  for tag in ('head', 'maxp', 'loca', 'glyf',
                              'post', 'hmtx')))
        got = full_roundtrip(td, font)
        check('lazy 正常入力 -> 受理・輪郭保持',
              contours(got) == [('.notdef', 2), ('H', 1),
                                ('A', 1)])
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build_base(base)
        srcmod.modify_source(base, out, mp.ModifyConfig(),
                             GLYPH_SRC)
        check('正常入力 modify_source -> 受理',
              contours(TTFont(out)) == [('.notdef', 2), ('H', 1),
                                        ('A', 1)])

    # --- 実フォント (生経路の誤拒否なし) ---
    for label, path in (('DejaVuSans', DEJAVU),
                        ('DejaVuSansMono', DEJAVU_MONO),
                        ('NotoSans-BoldItalic', NOTO_BI),
                        ('LiberationSerif', LIBERATION_SERIF),
                        ('Sazanami', str(SAZANAMI))):
        if not Path(path).is_file():
            check(f'{label} 輪郭数検査 '
                  '(ファイル無しのため対象外)', True)
            continue
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        mp._check_num_glyphs(font)
        unmaterialized = all(
            font.tables.get(tag) is None
            for tag in ('head', 'maxp', 'loca', 'glyf', 'post',
                        'hmtx'))
        num = font['maxp'].numGlyphs
        check(f'{label} 輪郭数正常・実体化なし',
              unmaterialized and num >= 1
              and len(font.getGlyphOrder()) == num,
              f'(numGlyphs={num})')
    if Path(LIBERATION_SERIF).is_file():
        font = TTFont(LIBERATION_SERIF, recalcBBoxes=False)
        order = font.getGlyphOrder()
        loca = list(font['loca'].locations)
        for tag in list(font.keys()):
            _table = font[tag]
        for name in order:
            _coords = font['glyf'][name].getCoordinates(
                font['glyf'])
        font.reader = None
        font['loca'].locations = loca
        check('LiberationSerif 展開済み構築形 -> 受理',
              mp._check_num_glyphs(font) is None,
              f'(numGlyphs={len(order)})')

    # --- 生成バイト不変 (正常入力) ---
    hashes = []
    for _ in range(2):
        with tempfile.TemporaryDirectory() as td:
            out = str(Path(td) / 'out.ttf')
            srcmod.modify_source(
                DEJAVU, out, mp.ModifyConfig(),
                f'glyph("H") {{ {MALIGN} }}')
            hashes.append(hashlib.sha256(
                Path(out).read_bytes()).hexdigest())
    check('Modify Align: 出力バイト再現一致',
          hashes[0] == hashes[1], f"({hashes[0][:12]}…)")

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
